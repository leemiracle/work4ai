# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pyproject.toml](pyproject.toml)
- [resources/discord.png](resources/discord.png)
- [resources/flow.png](resources/flow.png)
- [resources/flow_en.png](resources/flow_en.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)
- [uv.lock](uv.lock)

</details>



Pixelle-Video is an AI-powered video generation platform that automates the entire video creation pipeline from text input to final video output. Given a topic or script, the system generates narration scripts, synthesizes speech, creates visual media (images or videos), and assembles these components into a complete video with optional background music.

This document provides a comprehensive overview of the system architecture, core components, and design patterns. For installation instructions, see [Getting Started](#2). For detailed component documentation, see [Architecture](#3) and [Core Components](#5).

## System Purpose and Capabilities

Pixelle-Video automates the complete video production pipeline from text or user assets to final video output:

| Stage | Capability | Implementation |
|-------|-----------|----------------|
| **Script Generation** | AI-generated narration based on topic or asset analysis | LLM services (OpenAI, Qwen, DeepSeek, Ollama) |
| **Visual Generation** | AI-generated images or videos, or user-provided assets | ComfyUI workflows (local or cloud) |
| **Audio Synthesis** | Text-to-speech with optional voice cloning | Edge-TTS (local), ComfyUI TTS workflows |
| **Frame Composition** | HTML-based frame rendering with dynamic content | Jinja2 templates + headless Chromium (Playwright) |
| **Video Assembly** | Multi-track video composition with BGM | FFmpeg processing pipeline |

The system provides several specialized generation pipelines:
- **StandardPipeline** - Topic/script to video (most common).
- **AssetBasedPipeline** - User photos/videos with AI-generated script and voiceover.
- **MotionTransferPipeline** - Upload reference video and image to transfer motion.
- **DigitalHumanPipeline** - Generate talking head videos.

**Sources:** [README.md:19-24](), [README_EN.md:17-22](), [README_EN.md:35-37](), [pyproject.toml:1-30]()

## Architecture Overview

The following diagram maps the system's high-level architecture to key code entities:

```mermaid
graph TB
    subgraph UserInterfaces["User Interfaces"]
        WebUI["Streamlit Web UI<br/>web/app.py<br/>Port 8501"]
        API["FastAPI REST API<br/>api/app.py<br/>Port 8000"]
        CLI["CLI Tools<br/>pixelle_video/cli.py"]
    end
    
    subgraph CoreOrchestration["Core Orchestration Layer"]
        Core["PixelleVideoCore<br/>pixelle_video/core.py"]
        PipelineRegistry["Pipeline Registry<br/>standard/asset_based/etc."]
    end
    
    subgraph VideoGenPipelines["Video Generation Pipelines"]
        Standard["StandardPipeline<br/>pixelle_video/pipelines/standard.py"]
        AssetBased["AssetBasedPipeline<br/>pixelle_video/pipelines/asset_based.py"]
        LinearBase["LinearVideoPipeline<br/>pixelle_video/pipelines/linear.py"]
    end
    
    subgraph AIServiceLayer["AI Service Layer"]
        LLM["LLMService<br/>pixelle_video/services/llm.py"]
        TTS["TTSService<br/>pixelle_video/services/tts.py"]
        Media["MediaService<br/>pixelle_video/services/media.py"]
        HTMLGen["HTMLFrameGenerator<br/>pixelle_video/services/frame_html.py"]
    end
    
    subgraph CompositionLayer["Composition Layer"]
        FrameProc["FrameProcessor<br/>pixelle_video/core/frame_processor.py"]
        VideoSvc["VideoService<br/>pixelle_video/services/video.py"]
    end
    
    subgraph ExternalServices["External AI Services"]
        ComfyUI["ComfyUI<br/>Self-hosted/RunningHub"]
        LLMProviders["LLM Providers<br/>OpenAI/Qwen/DeepSeek/Ollama"]
        EdgeTTS["Microsoft Edge TTS<br/>Local synthesis"]
    end
    
    WebUI --> Core
    API --> Core
    CLI --> Core
    
    Core --> PipelineRegistry
    PipelineRegistry --> Standard
    PipelineRegistry --> AssetBased
    
    Standard -- inherits --> LinearBase
    AssetBased -- inherits --> LinearBase
    
    LinearBase --> LLM
    LinearBase --> TTS
    LinearBase --> Media
    LinearBase --> FrameProc
    
    FrameProc --> HTMLGen
    FrameProc --> VideoSvc
    
    LLM --> LLMProviders
    TTS --> EdgeTTS
    TTS --> ComfyUI
    Media --> ComfyUI
    
    HTMLGen --> Playwright["Playwright Chromium"]
```

The architecture follows a layered design:

1.  **User Interfaces**: Three access methods including a Streamlit Web UI, FastAPI REST API, and a CLI defined in `pyproject.toml` as `pixelle-video` [pyproject.toml:39-41]().
2.  **Core Orchestration**: `PixelleVideoCore` acts as the central service coordinator [pixelle_video/core.py:1-20]().
3.  **Pipeline Layer**: Implements generation logic. `LinearVideoPipeline` provides the base orchestration [pixelle_video/pipelines/linear.py:1-50]().
4.  **AI Services**: Specialized services for LLM interactions, TTS (including Edge-TTS and ComfyUI-based cloning), and Media generation [pixelle_video/services/tts.py:1-50](), [pixelle_video/services/media.py:1-50]().
5.  **Composition**: `FrameProcessor` handles the per-frame lifecycle [pixelle_video/core/frame_processor.py:1-50](), while `HTMLFrameGenerator` uses Playwright to render frames from HTML templates [pixelle_video/services/frame_html.py:39-57]().

**Sources:** [pyproject.toml:39-41](), [pixelle_video/services/frame_html.py:39-57](), [README_EN.md:62-71]()

## Video Generation Pipelines

Pixelle-Video utilizes modular pipelines to handle different creation workflows.

### StandardPipeline Workflow

The `StandardPipeline` is the primary entry point for topic-to-video generation. It follows a structured sequence:

```mermaid
flowchart TD
    Input["User Topic/Script"] --> ScriptGen["Script Generation<br/>LLMService"]
    ScriptGen --> PromptGen["Visual Prompt Generation<br/>LLMService"]
    PromptGen --> FrameLoop["Frame-by-Frame Processing<br/>FrameProcessor"]
    
    subgraph FrameProc["FrameProcessor.process_frame"]
        direction TB
        TTS["Audio Synthesis<br/>TTSService"] --> Media["Media Generation<br/>MediaService"]
        Media --> Render["HTML Rendering<br/>HTMLFrameGenerator"]
        Render --> Segment["Segment Encoding<br/>FFmpeg"]
    end
    
    FrameLoop --> FrameProc
    FrameProc --> Concat["Concatenation & BGM<br/>VideoService"]
    Concat --> Output["Final Video File"]
```

**Key optimizations:**
*   **Static Templates**: If a template is marked as static, media generation is skipped to save resources [README_EN.md:57-59]().
*   **Batching**: LLM prompt generation and certain media tasks are batched for efficiency.
*   **Parallelism**: Support for parallel processing via RunningHub for cloud-based generation [README_EN.md:45-46]().

### State Management

The `Storyboard` object serves as the central state container for a generation task. It tracks:
*   **Config**: Settings for LLM, TTS, and Media services.
*   **Frames**: A list of `StoryboardFrame` objects containing narration, generated prompts, and paths to intermediate assets (audio, images, video segments).
*   **Progress**: Task status and completion metadata.

**Sources:** [README_EN.md:62-71](), [pixelle_video/services/frame_html.py:173-194]()

## Core Components

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Orchestrator** | Entry point for all generation tasks | `PixelleVideoCore` |
| **HTML Renderer** | Converts HTML templates to images via Playwright | `HTMLFrameGenerator` |
| **Audio Engine** | Handles local Edge-TTS or ComfyUI voice cloning | `TTSService` |
| **Media Engine** | Interfaces with ComfyUI for Image/Video generation | `MediaService` |
| **Compositor** | Uses FFmpeg to merge audio, video, and BGM | `VideoService` |
| **Workflow Base** | Executes ComfyUI JSON workflows | `ComfyBaseService` |

**Sources:** [pixelle_video/services/frame_html.py:39-74](), [pyproject.toml:11-30]()

## HTML Template System

The `HTMLFrameGenerator` is a standout feature, allowing users to design video layouts using web technologies.

*   **Playwright Integration**: Uses headless Chromium to render HTML [pixelle_video/services/frame_html.py:44-57]().
*   **Parameter DSL**: Templates support a custom syntax `{{param:type=default}}` which is automatically parsed to create UI controls in the Web UI [pixelle_video/services/frame_html.py:173-194]().
*   **Media Meta Tags**: Templates can specify required media dimensions via `<meta name="template:media-width">` [pixelle_video/services/frame_html.py:123-155]().

**Sources:** [pixelle_video/services/frame_html.py:123-194]()

## Technology Stack

*   **Core**: Python 3.11+ [pyproject.toml:9]()
*   **UI**: Streamlit [pyproject.toml:21]()
*   **API**: FastAPI & Uvicorn [pyproject.toml:23-24]()
*   **Media**: FFmpeg (via `ffmpeg-python` and `moviepy`) [pyproject.toml:18, 28]()
*   **Browser**: Playwright (Chromium) [pyproject.toml:29]()
*   **AI Integration**: OpenAI SDK, ComfyKit [pyproject.toml:22, 26]()

**Sources:** [pyproject.toml:1-30]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/en/getting-started/installation.md](docs/en/getting-started/installation.md)
- [docs/en/getting-started/quick-start.md](docs/en/getting-started/quick-start.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/getting-started/installation.md](docs/zh/getting-started/installation.md)
- [docs/zh/getting-started/quick-start.md](docs/zh/getting-started/quick-start.md)
- [docs/zh/index.md](docs/zh/index.md)
- [packaging/windows/README.md](packaging/windows/README.md)
- [resources/discord.png](resources/discord.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)

</details>



This page provides an overview of deployment options and the basic workflow for getting Pixelle-Video up and running. For detailed installation instructions, see [Installation](#2.1). For a complete walkthrough of creating your first video, see [Quick Start Guide](#2.2). For in-depth configuration information, see [Configuration Basics](#2.3).

## Overview

Pixelle-Video is an AI-powered short video engine that automates script writing, image/video generation, voice synthesis, and video composition [README.md:1-26](). It supports three deployment methods, each suited for different user needs and technical expertise levels:

| Deployment Method | Best For | Prerequisites |
|------------------|----------|---------------|
| **Windows Portable Package** | End users, zero-configuration setup | Windows 10/11 [README.md:182-194]() |
| **Docker Deployment** | Production environments, multi-service orchestration | Docker, Docker Compose [README.md:231-233]() |
| **Source Installation** | Development, customization, macOS/Linux | Python 3.10+, uv, ffmpeg [docs/en/getting-started/installation.md:9-14]() |

All deployment methods provide access to the same core interfaces: the Streamlit-based Web UI [web/app.py:1-50](), the REST API, and CLI tools.

**Sources:** [README.md:1-26](), [README.md:182-233](), [docs/en/getting-started/installation.md:9-14]()

## System Requirements

### Common Requirements (All Deployments)

- **External AI Services:** At minimum, an LLM API key (OpenAI, Qwen, DeepSeek, or local Ollama) [docs/en/index.md:62-70]().
- **ComfyUI (Optional):** Required for AI image/video generation.
  - Self-hosted ComfyUI instance (default `http://127.0.0.1:8188`) [docs/en/getting-started/installation.md:123]().
  - **RunningHub** API key for cloud-based generation [README.md:38-40]().
- **FFmpeg:** Required for video processing and composition [README.md:210-226]().

### Windows Portable Package

- Windows 10 or later.
- No Python installation required (embedded runtime included) [packaging/windows/README.md:43]().
- No FFmpeg installation required (bundled in `tools/`) [packaging/windows/README.md:44]().

### Source Installation

- **Python:** 3.10 or higher [docs/en/getting-started/installation.md:11]().
- **Package Manager:** `uv` is highly recommended for faster and more reliable dependency management [docs/en/getting-started/installation.md:52-55]().
- **GPU (Optional):** NVIDIA GPU with 6GB+ VRAM recommended for local ComfyUI [docs/en/getting-started/installation.md:17]().

**Sources:** [README.md:210-226](), [docs/en/index.md:62-70](), [docs/en/getting-started/installation.md:9-17](), [packaging/windows/README.md:43-44]()

## Deployment Architecture

```mermaid
graph TB
    subgraph "Deployment Options"
        WinPkg["Windows Portable<br/>start.bat"]
        Docker["Docker Compose<br/>docker-compose.yml"]
        Source["Source Install<br/>uv run streamlit"]
    end
    
    subgraph "Application Layer"
        WebUI["Streamlit Web UI<br/>web/app.py<br/>Port 8501"]
        API["FastAPI REST API<br/>api/app.py"]
    end
    
    subgraph "Core Orchestration"
        Core["PixelleVideoCore<br/>pixelle_video/core.py"]
    end
    
    subgraph "External Services"
        LLM["LLM Services<br/>GPT/Qwen/DeepSeek"]
        Comfy["ComfyUI/RunningHub<br/>Image/Video Generation"]
        TTS["TTS Engines<br/>Edge-TTS/Index-TTS"]
    end
    
    WinPkg --> WebUI
    Docker --> WebUI
    Docker --> API
    Source --> WebUI
    
    WebUI --> Core
    API --> Core
    
    Core --> LLM
    Core --> Comfy
    Core --> TTS
```

**Diagram:** Relationship between deployment methods, application interfaces, and the core orchestration layer.

**Sources:** [README.md:63-71](), [docs/en/getting-started/installation.md:88-93](), [packaging/windows/README.md:48-50]()

## Quick Start Paths

### Path 1: Windows One-Click (Fastest)

1. Download the latest release from [GitHub Releases](https://github.com/AIDC-AI/Pixelle-Video/releases/latest) [README.md:186]().
2. Extract the ZIP archive.
3. Double-click `start.bat` to launch [README.md:189]().
4. Browser automatically opens to `http://localhost:8501`.
5. Configure LLM API in the Web UI's "⚙️ System Configuration" section [docs/zh/getting-started/quick-start.md:30-37]().

**Sources:** [README.md:186-189](), [docs/zh/getting-started/quick-start.md:30-37]()

### Path 2: Source Installation (Cross-Platform)

```bash
# Clone repository
git clone https://github.com/AIDC-AI/Pixelle-Video.git
cd Pixelle-Video

# Install dependencies and run (using uv)
uv sync
uv run streamlit run web/app.py
```

**Sources:** [docs/en/getting-started/installation.md:45-63](), [docs/en/getting-started/installation.md:88-89]()

## First Video Generation Workflow

The generation process follows a modular pipeline from input to final composition.

```mermaid
flowchart LR
    Topic["Topic Input<br/>web/app.py"] --> Script["Script Generation<br/>LLM Service"]
    Script --> Planning["Media Planning<br/>Frame Layout"]
    Planning --> Generation["Media Generation<br/>ComfyUI/RunningHub"]
    Generation --> Voice["Voice Synthesis<br/>TTS Service"]
    Voice --> Compose["Video Composition<br/>FFmpeg"]
    Compose --> Result["final.mp4<br/>output/task_id/"]
```

**Diagram:** High-level video generation pipeline from user input to final asset.

**Sources:** [README.md:63-71](), [README_EN.md:62-70](), [docs/zh/getting-started/quick-start.md:79-84]()

## Essential Configuration

Before generating your first video, you must configure the following in the Web UI or via environment variables:

### LLM Configuration (Required)
The LLM generates video scripts and prompts.
- **Provider:** OpenAI, DashScope (Qwen), DeepSeek, or Ollama [README.md:59]().
- **Settings:** `api_key`, `base_url`, and `model` name [docs/zh/getting-started/quick-start.md:32]().

### Image/Video Generation (Required for AI Content)
- **Local:** Set up a local **ComfyUI** instance [docs/en/getting-started/installation.md:102-123]().
- **Cloud:** Provide a **RunningHub** API Key for serverless execution [README.md:38-40]().

**Sources:** [README.md:38-59](), [docs/en/getting-started/installation.md:102-123](), [docs/zh/getting-started/quick-start.md:30-37]()

## Output Structure

All generated assets are stored in the `output/` directory, organized by task ID [docs/zh/getting-started/quick-start.md:101]().
- `output/{task_id}/final.mp4`: The finished video.
- `output/{task_id}/frames/`: Individual rendered frames.
- `output/{task_id}/audio/`: Synthesized narration and BGM.

**Sources:** [README.md:43](), [docs/zh/getting-started/quick-start.md:101]()

## Next Steps

- **Installation:** See [Installation](#2.1) for detailed setup of Docker and local ComfyUI.
- **Your First Video:** Follow the [Quick Start Guide](#2.2) to generate a video in 3 minutes.
- **Configuration:** Explore [Configuration Basics](#2.3) for advanced service settings.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreate.sh](.devcontainer/postCreate.sh)
- [.devcontainer/postStart.sh](.devcontainer/postStart.sh)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [docs/en/getting-started/installation.md](docs/en/getting-started/installation.md)
- [docs/en/getting-started/quick-start.md](docs/en/getting-started/quick-start.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/getting-started/installation.md](docs/zh/getting-started/installation.md)
- [docs/zh/getting-started/quick-start.md](docs/zh/getting-started/quick-start.md)
- [docs/zh/index.md](docs/zh/index.md)
- [packaging/windows/README.md](packaging/windows/README.md)
- [packaging/windows/build.py](packaging/windows/build.py)
- [packaging/windows/requirements.txt](packaging/windows/requirements.txt)
- [packaging/windows/templates/README.txt](packaging/windows/templates/README.txt)
- [packaging/windows/templates/start.bat](packaging/windows/templates/start.bat)

</details>



This page covers all installation methods for Pixelle-Video: Docker deployment, Windows portable package, and source installation. Each method is suitable for different use cases and platforms.

For configuration after installation, see [Configuration Basics](#2.3). For your first video generation, see [Quick Start Guide](#2.2).

---

## Overview

Pixelle-Video supports three installation approaches:

| Method | Best For | Platforms | Prerequisites |
|--------|----------|-----------|---------------|
| **Docker** | Production deployment, consistent environments | All platforms with Docker | Docker 20.10+, Docker Compose |
| **Windows Portable** | Windows users, zero-setup | Windows 10/11 (64-bit) | None (all bundled) |
| **Source** | Development, customization, macOS/Linux | All platforms | Python 3.11+, uv or pip |

---

## System Requirements

### Minimum Requirements

| Component | Specification |
|-----------|---------------|
| **Operating System** | Windows 10/11, macOS 10.14+, Linux (Ubuntu 20.04+, etc.) |
| **Python** | 3.11 or higher (not required for Docker/Windows portable) |
| **Memory** | 4GB RAM minimum (8GB recommended) |
| **Storage** | 5GB free space minimum |
| **Network** | Internet connection for LLM/TTS/image generation APIs |

### Optional Requirements

| Component | Specification | Purpose |
|-----------|---------------|---------|
| **GPU** | NVIDIA GPU with 6GB+ VRAM | Local ComfyUI image/video generation |
| **FFmpeg** | 4.0+ (auto-installed in Docker/Windows) | Video processing |
| **Chromium** | Latest (auto-installed via Playwright) | HTML frame rendering |

Sources: [Dockerfile:2-5](), [Dockerfile:24-28](), [packaging/windows/templates/README.txt:64-70]()

---

## Installation Method 1: Docker Deployment

Docker provides the most consistent deployment experience. The system uses two containers: `pixelle-video-api` (FastAPI backend) and `pixelle-video-web` (Streamlit frontend).

### Docker Installation Architecture

```mermaid
graph TB
    subgraph "Host_System"
        ConfigFile["config.yaml<br/>Shared volume"]
        DataDir["data/<br/>Custom resources"]
        OutputDir["output/<br/>Generated videos"]
    end
    
    subgraph "Docker_Network_pixelle_network"
        subgraph "API_Container_pixelle_video_api"
            APIProcess[".venv/bin/python api/app.py<br/>--host 0.0.0.0 --port 8000"]
            APIHealth["/health endpoint<br/>curl -f http://localhost:8000/health"]
        end
        
        subgraph "Web_Container_pixelle_video_web"
            WebProcess[".venv/bin/streamlit run web/app.py<br/>--server.port 8501 --server.address 0.0.0.0"]
            WebHealth["/_stcore/health endpoint<br/>curl -f http://localhost:8501/_stcore/health"]
        end
    end
    
    subgraph "Dockerfile_Build_Process"
        Base["FROM python:3.11-slim"]
        AptInstall["RUN apt-get install<br/>curl ffmpeg fonts-noto-cjk"]
        UVInstall["RUN curl astral.sh/uv/install.sh | sh<br/>OR pip install uv (if USE_CN_MIRROR=true)"]
        PlaywrightInstall["RUN playwright install --with-deps chromium"]
        UVSync["RUN uv pip install -e .<br/>-i mirror_url (if USE_CN_MIRROR=true)"]
        CopyCode["COPY api/ web/ pixelle_video/<br/>templates/ workflows/ bgm/"]
    end
    
    ConfigFile -."/app/config.yaml".-> APIProcess
    ConfigFile -."/app/config.yaml".-> WebProcess
    DataDir -."/app/data/".-> APIProcess
    DataDir -."/app/data/".-> WebProcess
    OutputDir -."/app/output/".-> APIProcess
    OutputDir -."/app/output/".-> WebProcess
    
    Base --> AptInstall
    AptInstall --> UVInstall
    UVInstall --> UVSync
    UVSync --> PlaywrightInstall
    PlaywrightInstall --> CopyCode
```

Sources: [docker-compose.yml:36-119](), [Dockerfile:4-65]()

### Step 1: Clone Repository

```bash
git clone https://github.com/AIDC-AI/Pixelle-Video.git
cd Pixelle-Video
```

### Step 2: Build and Start Services

The `docker-start.sh` script automates the initialization of `config.yaml` from `config.example.yaml` and handles Docker mount quirks.

```bash
# Automated start
bash docker-start.sh

# Manual deployment for users in China (uses mirrors)
USE_CN_MIRROR=true docker-compose up -d
```

Sources: [docker-start.sh:1-59](), [docker-compose.yml:1-10]()

### Docker Build Arguments

| Argument | Default | Purpose |
|----------|---------|---------|
| `USE_CN_MIRROR` | `false` | Enable China mirrors for apt, PyPI, and uv installation |

When `USE_CN_MIRROR=true`:
- Debian sources: `sed -i 's|deb.debian.org|mirrors.aliyun.com|g' /etc/apt/sources.list.d/debian.sources`
- PyPI index: `https://pypi.tuna.tsinghua.edu.cn/simple`
- uv installation: Uses `pip install uv` from mirror instead of the official script.

Sources: [Dockerfile:13-18, 33-37, 50-51]()

### Docker Volume Mounts

The `data/` directory is mapped to persist user-generated content and overrides.
- `data/bgm/` - Custom background music
- `data/templates/` - Custom HTML templates
- `data/workflows/` - Custom ComfyUI workflows

Sources: [docker-compose.yml:55-58, 95-99](), [docker-start.sh:73-77]()

---

## Installation Method 2: Windows Portable Package

The Windows portable package bundles a Python 3.11 embedded runtime and FFmpeg, requiring no system-wide installations.

### Windows Package Structure

```mermaid
graph TB
    subgraph "Pixelle_Video_Portable_Root"
        subgraph "python_runtime"
            PyEmbed["python311/<br/>python.exe<br/>python311._pth"]
        end
        
        subgraph "tools_dir"
            FFmpegBin["ffmpeg/bin/<br/>ffmpeg.exe"]
        end
        
        subgraph "Application_Source"
            AppCode["Pixelle-Video/<br/>api/ app.py<br/>web/ app.py<br/>pixelle_video/"]
        end
        
        Launchers["start.bat (Launcher)<br/>README.txt"]
        Persistence["data/ (Resources)<br/>output/ (Videos)"]
    end
    
    LauncherNode["start.bat"] -- "Sets PATH to" --> PyEmbed
    LauncherNode -- "Sets PATH to" --> FFmpegBin
    LauncherNode -- "Runs" --> StreamlitNode["python.exe -m streamlit run web/app.py"]
```

Sources: [packaging/windows/templates/start.bat:10-33](), [packaging/windows/templates/README.txt:54-62]()

### Step 1: Extraction
1. Download the latest ZIP from [Releases](https://github.com/AIDC-AI/Pixelle-Video/releases).
2. Extract to a folder (avoid paths with spaces if possible).

### Step 2: Launching
Double-click `start.bat`. This script:
1. Sets `PYTHON_HOME` to the internal `python\python311` directory [packaging/windows/templates/start.bat:11]().
2. Adds internal `ffmpeg` to the system `PATH` [packaging/windows/templates/start.bat:12]().
3. Sets `PYTHONPATH` and `PIXELLE_VIDEO_ROOT` to the project root [packaging/windows/templates/start.bat:19-22]().
4. Executes the Streamlit Web UI [packaging/windows/templates/start.bat:33]().

---

## Installation Method 3: Source Installation

Recommended for developers and Linux/macOS users.

### Step 1: Clone and Dependencies

```bash
git clone https://github.com/AIDC-AI/Pixelle-Video.git
cd Pixelle-Video

# Install uv package manager
pip install uv

# Create venv and install dependencies
uv sync --frozen
```

Sources: [.devcontainer/postCreate.sh:46-52]()

### Step 2: Install Rendering Engine
Pixelle-Video uses Playwright (Chromium) to render HTML templates into video frames.

```bash
uv run playwright install --with-deps chromium
```

Sources: [.devcontainer/postCreate.sh:54-56](), [Dockerfile:55]()

### Step 3: System Tools
Ensure `ffmpeg` and CJK fonts are installed for video processing and subtitle rendering.

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg fonts-noto-cjk
```

Sources: [Dockerfile:24-28](), [.devcontainer/postCreate.sh:28-35]()

### Step 4: Run
Start the Web UI:
```bash
uv run streamlit run web/app.py
```

---

## Technical Mapping: Natural Language to Code Entities

The following diagram maps high-level installation concepts to the specific code entities and files responsible for implementation.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        CNMirror["China Mirror Support"]
        Portability["Windows Portability"]
        Rendering["HTML Frame Rendering"]
        Dependency["Dependency Management"]
    end

    subgraph "Code Entity Space"
        DockerfileArg["Dockerfile: ARG USE_CN_MIRROR"]
        StartBat["packaging/windows/templates/start.bat"]
        PlaywrightCmd["playwright install chromium"]
        UvLock["uv.lock / pyproject.toml"]
        DockerInit["docker-compose.yml: init service"]
    end

    CNMirror --> DockerfileArg
    Portability --> StartBat
    Rendering --> PlaywrightCmd
    Dependency --> UvLock
    Dependency --> DockerInit
```

Sources: [Dockerfile:8](), [docker-compose.yml:15](), [packaging/windows/templates/start.bat:1](), [uv.lock]()

### Implementation Details: Path Resolution

To ensure consistent behavior across Windows Portable, Docker, and Source installs, the system relies on `PIXELLE_VIDEO_ROOT`.

| Deployment | Path Strategy | Implementation Site |
|------------|---------------|---------------------|
| **Windows** | Environment Variable | `set "PIXELLE_VIDEO_ROOT=%PROJECT_ROOT%"` in `start.bat` [packaging/windows/templates/start.bat:22]() |
| **Docker** | Working Directory | `WORKDIR /app` in `Dockerfile` [Dockerfile:11]() |
| **DevContainer** | Post-Create script | `cd /workspaces/Pixelle-Video` in `postCreate.sh` [.devcontainer/postCreate.sh:6]() |

---

## Troubleshooting Installation

### Common Issues

| Symptom | Cause | Resolution |
|---------|-------|------------|
| `config.yaml` is a directory | Docker mount error | Run `docker-start.sh` or manually `rm -rf config.yaml` [docker-start.sh:11-14]() |
| "Python not found" (Windows) | Corrupted extraction | Re-extract ZIP; ensure `python/` folder exists [packaging/windows/templates/README.txt:76-77]() |
| Port 8501 already in use | Multiple instances | Streamlit will auto-increment to next port (8502+) [packaging/windows/templates/README.txt:82-83]() |
| Missing Chinese characters | Missing fonts | Install `fonts-noto-cjk` or `fontconfig` [.devcontainer/postCreate.sh:28-35]() |

Sources: [packaging/windows/templates/README.txt:73-87](), [docker-start.sh:10-15]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/getting-started/installation.md](docs/en/getting-started/installation.md)
- [docs/en/getting-started/quick-start.md](docs/en/getting-started/quick-start.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/getting-started/installation.md](docs/zh/getting-started/installation.md)
- [docs/zh/getting-started/quick-start.md](docs/zh/getting-started/quick-start.md)
- [docs/zh/index.md](docs/zh/index.md)
- [packaging/windows/README.md](packaging/windows/README.md)
- [pixelle_video/pipelines/linear.py](pixelle_video/pipelines/linear.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [web/app.py](web/app.py)
- [web/components/faq.py](web/components/faq.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)
- [web/pipelines/base.py](web/pipelines/base.py)
- [web/pipelines/standard.py](web/pipelines/standard.py)

</details>



This guide walks you through generating your first video with Pixelle-Video. It covers the essential steps from launching the web interface to previewing your generated video, with references to the underlying code implementation.

**Scope**: This page focuses on the basic workflow for first-time users. For detailed installation instructions, see [Installation](#2.1). For in-depth configuration options, see [Configuration Basics](#2.3). For understanding the complete video generation pipeline, see [Video Generation Pipelines](#3.3).

---

## Prerequisites

Before generating your first video, you need:

1.  **Pixelle-Video installed** via one of these methods:
    *   Windows portable package (recommended for Windows users) [docs/en/getting-started/installation.md:22-38]()
    *   Source installation with `uv` (macOS/Linux) [docs/en/getting-started/installation.md:41-63]()
    *   Docker deployment (production environments)

2.  **LLM API credentials** from at least one provider:
    *   **Qwen** (recommended, low cost): API key from DashScope [docs/en/index.md:67-67]()
    *   **OpenAI GPT-4o**: API key from OpenAI
    *   **DeepSeek**: API key from DeepSeek
    *   **Ollama** (free, local): Install from Ollama [docs/en/index.md:66-66]()

3.  **ComfyUI access** (optional, for image/video generation):
    *   **RunningHub Cloud** (no setup): API key from RunningHub [docs/en/index.md:68-68]()
    *   **Local ComfyUI** (free): Running at `http://127.0.0.1:8188` [docs/en/getting-started/installation.md:123-123]()

**Cost-Free Option**: You can generate videos without ComfyUI costs by using static templates (`static_*.html`), which render text-only frames without AI-generated media [web/i18n/locales/en_US.json:90-93]().

---

## Starting the Web Interface

### Windows Portable Package

Download and extract the latest release from GitHub, then double-click `start.bat` [docs/en/getting-started/installation.md:28-31]().

```bash
# Windows: Double-click this file
start.bat
```

The batch file sets up the embedded environment and launches the Streamlit interface. The build process for this package is managed by the Windows Package Builder [packaging/windows/README.md:56-85]().

### From Source Installation

For macOS, Linux, or developers:

```bash
# Using uv
uv run streamlit run web/app.py
```

The main entry point `web/app.py` initializes the Streamlit multi-page application using `st.navigation` [web/app.py:40-62]().

**Sources**: [web/app.py:13-62](), [docs/en/getting-started/installation.md:88-95](), [packaging/windows/README.md:48-50]()

### Web Interface Architecture

```mermaid
graph TD
    Launcher["start.bat or<br/>uv run streamlit"]
    Streamlit["streamlit run<br/>web/app.py"]
    PageConfig["st.set_page_config()<br/>page_title, layout"]
    Navigation["st.navigation()<br/>Home, History"]
    
    HomePage["pages/1_🎬_Home.py"]
    HistoryPage["pages/2_📚_History.py"]
    
    I18n["web.i18n.get_language()<br/>locale files"]
    Locales["web/i18n/locales/<br/>zh_CN.json<br/>en_US.json"]
    
    Launcher --> Streamlit
    Streamlit --> PageConfig
    PageConfig --> Navigation
    Navigation --> HomePage
    Navigation --> HistoryPage
    
    HomePage --> I18n
    I18n --> Locales
```

**Diagram: Web Interface Startup Sequence**

The entry point `web/app.py` configures the page and sets up navigation [web/app.py:32-62](). Internationalization is loaded based on the user's language preference from the locale JSON files [web/i18n/locales/en_US.json:1-4]().

**Sources**: [web/app.py:32-62](), [web/i18n/locales/en_US.json:1-10]()

---

## First Video Generation Workflow

### User Journey Overview

```mermaid
flowchart TD
    Start([Launch Web UI])
    Config{System<br/>Configured?}
    SetupLLM["Configure LLM<br/>(API Key, Model)"]
    SetupMedia["Configure Media<br/>(ComfyUI/RunningHub)"]
    SaveConfig["Save Configuration"]
    
    InputMode{Input<br/>Mode?}
    TopicInput["Enter Topic<br/>(AI Creation)"]
    ScriptInput["Enter Script<br/>(Custom Script)"]
    
    ConfigTTS["Select Voice<br/>(Edge-TTS/Workflow)"]
    ConfigTemplate["Select Template<br/>(Static/Image/Video)"]
    ConfigBGM["Select BGM<br/>(Optional)"]
    
    Generate["Click Generate Button"]
    Processing["StandardPipeline.generate()"]
    Output([Video Preview])
    
    Start --> Config
    Config -->|No| SetupLLM
    SetupLLM --> SetupMedia
    SetupMedia --> SaveConfig
    SaveConfig --> Config
    Config -->|Yes| InputMode
    
    InputMode -->|mode.generate| TopicInput
    InputMode -->|mode.fixed| ScriptInput
    
    TopicInput --> ConfigTTS
    ScriptInput --> ConfigTTS
    
    ConfigTTS --> ConfigTemplate
    ConfigTemplate --> ConfigBGM
    
    ConfigBGM --> Generate
    Generate --> Processing
    Processing --> Output
```

**Diagram: Step-by-Step User Journey**

The standard workflow is implemented in `web/pipelines/standard.py`, which uses a 3-column layout to organize these steps [web/pipelines/standard.py:47-49]().

**Sources**: [web/pipelines/standard.py:31-85](), [web/i18n/locales/en_US.json:14-19]()

---

## Step 1: Content Input

The left column of the UI handles the core video parameters [web/pipelines/standard.py:54-63]().

### Processing Mode Selection

Users choose between AI generation and manual scripting [web/i18n/locales/en_US.json:16-17]():

| Mode | Description | Use Case |
| :--- | :--- | :--- |
| `mode.generate` | AI writes narrations from a topic | Rapid creation from a single idea |
| `mode.fixed` | Use a provided script exactly | Pre-written content or specific scripts |

### Parameters

*   **Topic/Content**: The subject for AI generation or the raw text for manual mode [web/i18n/locales/en_US.json:20-35]().
*   **Split Strategy**: Defines how the text is divided into video segments (By Paragraph, Line, or Sentence) [web/i18n/locales/en_US.json:28-32]().
*   **BGM**: Selection of background music and volume adjustment [web/i18n/locales/en_US.json:126-129]().

**Sources**: [web/i18n/locales/en_US.json:14-38](), [web/pipelines/standard.py:54-63]()

---

## Step 2: Style & Voice Configuration

The middle column focuses on the aesthetic and auditory style of the video [web/pipelines/standard.py:67-69]().

### Voice Selection (TTS)

Users can select from professional male or energetic female voices [web/i18n/locales/en_US.json:39-43](). The system supports voice previews to test the sound before generation [web/i18n/locales/en_US.json:44-46]().

### Template Selection

Templates control the visual layout and whether AI media is generated [web/i18n/locales/en_US.json:86-87]():

| Prefix | Type | AI Media | Description |
| :--- | :--- | :--- | :--- |
| `static_` | Static | No | Uses built-in styles/images [web/i18n/locales/en_US.json:90-93]() |
| `image_` | Image | Yes | Generates illustrations per frame [web/i18n/locales/en_US.json:91-94]() |
| `video_` | Video | Yes | Generates video clips per frame [web/i18n/locales/en_US.json:92-95]() |

Template sizes (e.g., `1080x1920`) are parsed from the directory structure [pixelle_video/utils/template_util.py:33-52]().

**Sources**: [web/i18n/locales/en_US.json:39-53](), [web/i18n/locales/en_US.json:78-95](), [pixelle_video/utils/template_util.py:33-52]()

---

## Step 3: Generation & Output

The right column triggers the `StandardPipelineUI` and displays results [web/pipelines/standard.py:73-84]().

### Execution Sequence

```mermaid
sequenceDiagram
    participant UI as "web/pipelines/standard.py"
    participant Core as "PixelleVideoCore"
    participant Pipeline as "LinearVideoPipeline"
    participant LLM as "LLMService"
    participant TTS as "TTSService"
    participant Media as "MediaService"
    participant Video as "VideoService"

    UI->>Core: generate_video(params)
    Core->>Pipeline: execute()
    
    Pipeline->>LLM: generate_script(topic)
    LLM-->>Pipeline: narrations[]
    
    loop For each narration
        Pipeline->>TTS: synthesize(text)
        TTS-->>Pipeline: audio_path
        
        opt Template is image/video
            Pipeline->>Media: generate_media(prompt)
            Media-->>Pipeline: media_path
        end
    end
    
    Pipeline->>Video: concatenate(segments, bgm)
    Video-->>Pipeline: final_video.mp4
    
    Pipeline-->>UI: result_path
    UI->>UI: render_output_preview()
```

**Diagram: Pipeline Generation Flow**

When the "Generate Video" button is clicked [web/i18n/locales/en_US.json:134-134](), the system follows a linear progression:
1.  **Script Generation**: LLM creates narrations [web/i18n/locales/en_US.json:151-152]().
2.  **Asset Production**: TTS generates audio, and ComfyUI (if configured) generates images/videos [web/i18n/locales/en_US.json:154-155]().
3.  **Compositing**: Frames are rendered via HTML templates and merged into video segments.
4.  **Final Assembly**: FFmpeg concatenates segments and adds the selected BGM [web/i18n/locales/en_US.json:158-159]().

### Preview

Once complete, the video is available for playback in the browser, and the file is saved to the `output/` directory [web/i18n/locales/en_US.json:141-143]().

**Sources**: [web/pipelines/standard.py:73-84](), [web/i18n/locales/en_US.json:134-159](), [web/i18n/locales/en_US.json:141-144]()

---

# Page: Configuration Basics

# Configuration Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.yaml](config.example.yaml)
- [docs/en/development/architecture.md](docs/en/development/architecture.md)
- [docs/en/getting-started/configuration.md](docs/en/getting-started/configuration.md)
- [docs/en/reference/api-overview.md](docs/en/reference/api-overview.md)
- [docs/en/reference/config-schema.md](docs/en/reference/config-schema.md)
- [docs/en/user-guide/web-ui.md](docs/en/user-guide/web-ui.md)
- [docs/en/user-guide/workflows.md](docs/en/user-guide/workflows.md)
- [docs/zh/getting-started/configuration.md](docs/zh/getting-started/configuration.md)
- [docs/zh/reference/api-overview.md](docs/zh/reference/api-overview.md)
- [docs/zh/reference/config-schema.md](docs/zh/reference/config-schema.md)
- [docs/zh/user-guide/web-ui.md](docs/zh/user-guide/web-ui.md)
- [docs/zh/user-guide/workflows.md](docs/zh/user-guide/workflows.md)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This page covers the essential configuration parameters needed to start using Pixelle-Video, including LLM setup, ComfyUI connection settings, and basic template configuration. This is a prerequisite for generating your first video.

---

## Configuration File Location

Pixelle-Video uses a single YAML configuration file named `config.yaml` located in the project root directory.

**Initial Setup:**
1. Copy `config.example.yaml` to `config.yaml` [config.example.yaml:2-3]().
2. Fill in your API keys and service URLs.
3. The system validates configuration on startup via the `ConfigManager` [pixelle_video/config/manager.py:44-55]().

**Security Note:** The `config.yaml` file contains sensitive API keys and should never be committed to Git [config.example.yaml:3-3]().

Sources: [config.example.yaml:1-68](), [pixelle_video/config/manager.py:33-46]()

---

## Configuration Structure Overview

The configuration is organized into sections managed by Pydantic models in `pixelle_video/config/schema.py`.

### Configuration Entity Mapping
The following diagram bridges the YAML configuration keys to the internal Python classes and data flow.

```mermaid
graph TD
    subgraph "Natural Language Space (config.yaml)"
        YAML["config.yaml"]
        LLM_SEC["llm: section"]
        COMFY_SEC["comfyui: section"]
        TEMP_SEC["template: section"]
    end

    subgraph "Code Entity Space (Python Classes)"
        MANAGER["ConfigManager (Singleton)"]
        ROOT_MODEL["PixelleVideoConfig"]
        LLM_MODEL["LLMConfig"]
        COMFY_MODEL["ComfyUIConfig"]
        TEMP_MODEL["TemplateConfig"]
    end

    YAML --> MANAGER
    MANAGER -- "holds" --> ROOT_MODEL
    
    LLM_SEC -- "maps to" --> LLM_MODEL
    COMFY_SEC -- "maps to" --> COMFY_MODEL
    TEMP_SEC -- "maps to" --> TEMP_MODEL

    ROOT_MODEL -- "contains" --> LLM_MODEL
    ROOT_MODEL -- "contains" --> COMFY_MODEL
    ROOT_MODEL -- "contains" --> TEMP_MODEL

    MANAGER -- "provides" --> GET_LLM["get_llm_config()"]
    MANAGER -- "provides" --> GET_COMFY["get_comfyui_config()"]
```
Sources: [pixelle_video/config/schema.py:22-112](), [pixelle_video/config/manager.py:25-46]()

---

## LLM Configuration (Required)

The LLM configuration is **mandatory** for generating video scripts and scene descriptions. Pixelle-Video supports any OpenAI-compatible API [config.example.yaml:8-8]().

### Configuration Fields
- `api_key`: Your API key for the LLM provider [pixelle_video/config/schema.py:24-24]().
- `base_url`: The API service address (e.g., `https://api.openai.com/v1`) [pixelle_video/config/schema.py:25-25]().
- `model`: The specific model name (e.g., `gpt-4o`, `qwen-max`) [pixelle_video/config/schema.py:26-26]().

### Connection Testing
The system provides utility functions to verify LLM connectivity:
- `fetch_available_models`: Calls the standard `/v1/models` endpoint to retrieve available model IDs [pixelle_video/utils/llm_util.py:24-70]().
- `test_llm_connection`: Returns a success status and model count, handling common HTTP errors like 401 (Unauthorized) or 404 (Not Found) [pixelle_video/utils/llm_util.py:73-107]().

Sources: [pixelle_video/config/schema.py:22-27](), [pixelle_video/utils/llm_util.py:1-108](), [config.example.yaml:9-18]()

---

## ComfyUI and Media Configuration

ComfyUI settings govern how images, videos, and high-quality TTS are generated. The configuration supports both local self-hosted instances and the RunningHub cloud service [config.example.yaml:21-27]().

### Service Connection Flow
The `ConfigManager` exposes these settings to the service layer to route generation tasks.

```mermaid
graph LR
    subgraph "Config Entities"
        C_URL["comfyui_url"]
        RH_KEY["runninghub_api_key"]
        RH_LIMIT["runninghub_concurrent_limit"]
    end

    subgraph "Execution Logic"
        ROUTER["Workflow Execution Router"]
        SELF_HOST["Local ComfyUI Server"]
        RUNNINGHUB["RunningHub Cloud API"]
    end

    C_URL -- "Used by" --> SELF_HOST
    RH_KEY -- "Used by" --> RUNNINGHUB
    RH_LIMIT -- "Throttles" --> RUNNINGHUB

    ROUTER -- "routes to" --> SELF_HOST
    ROUTER -- "routes to" --> RUNNINGHUB
```

### Key Parameters
| Parameter | Description | Default / Example |
|-----------|-------------|-------------------|
| `comfyui_url` | URL for local ComfyUI instance [pixelle_video/config/schema.py:73-73]() | `http://127.0.0.1:8188` |
| `runninghub_api_key` | API Key for cloud-based generation [pixelle_video/config/schema.py:75-75]() | `""` |
| `runninghub_instance_type`| Set to `"plus"` for 48GB VRAM machines [pixelle_video/config/schema.py:77-77]() | `None` |
| `image.default_workflow` | Default JSON workflow for images [pixelle_video/config/schema.py:55-55]() | `runninghub/image_flux.json` |
| `video.default_workflow` | Default JSON workflow for videos [pixelle_video/config/schema.py:64-64]() | `runninghub/video_wan2.1_fusionx.json` |

Sources: [pixelle_video/config/schema.py:71-81](), [config.example.yaml:20-52](), [docs/en/reference/config-schema.md:47-77]()

---

## TTS Configuration

The system supports two TTS inference modes defined in `TTSSubConfig` [pixelle_video/config/schema.py:40-44]():

1.  **Local (Edge TTS):** Uses `TTSLocalConfig`. Configurable parameters include `voice` (e.g., `zh-CN-YunjianNeural`) and `speed` (0.5 to 2.0) [pixelle_video/config/schema.py:29-33]().
2.  **ComfyUI:** Uses `TTSComfyUIConfig`. Relies on a `default_workflow` path to generate audio via a ComfyUI node graph [pixelle_video/config/schema.py:35-38]().

Sources: [pixelle_video/config/schema.py:29-51](), [config.example.yaml:30-31]()

---

## Template Configuration

The `TemplateConfig` class defines the default visual layout for the video [pixelle_video/config/schema.py:83-89]().

- `default_template`: Specifies the relative path to the HTML template (e.g., `1080x1920/image_default.html`) [pixelle_video/config/schema.py:85-88]().
- **Validation:** During initialization, `ConfigManager` calls `_validate_template`, which uses `resolve_template_path` to ensure the file exists on disk [pixelle_video/config/manager.py:57-69]().

Sources: [pixelle_video/config/schema.py:83-89](), [pixelle_video/config/manager.py:57-69](), [config.example.yaml:53-67]()

---

## Management and Persistence

The `ConfigManager` class implements a singleton pattern to provide unified access to settings across the Web UI and API [pixelle_video/config/manager.py:25-31]().

- **Updating:** Use `update(updates: dict)` to perform a deep merge of new settings into the current configuration [pixelle_video/config/manager.py:80-99]().
- **Saving:** Use `save()` to persist the current `PixelleVideoConfig` state back to the `config.yaml` file [pixelle_video/config/manager.py:76-78]().
- **Hot Reload:** The `reload()` method allows the application to refresh settings from disk without a restart [pixelle_video/config/manager.py:71-74]().

Sources: [pixelle_video/config/manager.py:1-172](), [pixelle_video/config/schema.py:91-112]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/dependencies.py](api/dependencies.py)
- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)

</details>



This document provides a comprehensive overview of Pixelle-Video's system architecture, including its layered design, core components, and key design patterns. It covers the overall structure at a high level, establishing the foundation for understanding how the system works.

For detailed information about specific subsystems:
- **System layers and service interactions**: See [System Architecture Overview](#3.1)
- **Individual service implementations**: See [Core Services](#3.2)
- **Video generation workflow**: See [Video Generation Pipelines](#3.3)
- **Data structures and models**: See [Data Models](#3.4)

---

## Architectural Overview

Pixelle-Video is built on a **three-layer architecture** with clear separation of concerns:

1. **User Interface Layer**: Multiple entry points (Web UI, REST API, CLI)
2. **Core Orchestration Layer**: Central service coordinator and pipeline registry
3. **Service & Integration Layer**: Specialized services and external AI adapters

The system follows the **service-oriented architecture** pattern, where `PixelleVideoCore` (in [pixelle_video/service.py:41-72]()) acts as a central service facade coordinating specialized services for LLM, TTS, media generation, and video processing.

### System Architecture Overview

**Three-Layer Architecture with Service Facade Pattern**

```mermaid
graph TB
    subgraph UserInterfaces["User Interface Layer"]
        WebUI["Streamlit Web UI<br/>web/app.py"]
        API["FastAPI REST API<br/>api/app.py"]
        CLI["CLI Tools<br/>pvideo command"]
    end
    
    subgraph CoreOrchestration["Core Orchestration Layer"]
        Core["PixelleVideoCore<br/>pixelle_video/service.py:41-183<br/>Singleton Facade"]
        PipelineRegistry["Pipeline Registry<br/>self.pipelines: dict"]
        ComfyKit["ComfyKit Instance<br/>Shared, lazy-initialized"]
    end
    
    subgraph VideoGeneration["Video Generation Pipelines"]
        StandardPipe["StandardPipeline<br/>pipelines/standard.py:55-74<br/>Linear Workflow"]
        AssetBasedPipe["AssetBasedPipeline<br/>pipelines/asset_based.py<br/>Media-centric"]
        LinearBase["LinearVideoPipeline<br/>pipelines/linear.py<br/>Template Method"]
    end
    
    subgraph AIServices["AI Service Layer"]
        LLMSvc["LLMService<br/>services/llm_service.py<br/>Text Generation"]
        TTSSvc["TTSService<br/>services/tts_service.py:30-48<br/>Local/ComfyUI Modes"]
        MediaSvc["MediaService<br/>services/media.py<br/>Image/Video Gen"]
        AnalysisSvc["AnalysisService<br/>services/video_analysis.py"]
    end
    
    subgraph CompositionLayer["Composition Layer"]
        FrameProc["FrameProcessor<br/>services/frame_processor.py<br/>Orchestration"]
        HTMLGen["HTMLFrameGenerator<br/>services/frame_html.py<br/>Jinja2 Rendering"]
        VideoSvc["VideoService<br/>services/video.py<br/>FFmpeg Ops"]
    end
    
    subgraph ExternalServices["External AI Services"]
        ComfyUI["ComfyUI Server<br/>Self-hosted API"]
        RunningHub["RunningHub API<br/>Cloud ComfyUI"]
        LLMProviders["LLM Providers<br/>OpenAI/Qwen/DeepSeek"]
        EdgeTTS["Edge TTS<br/>Local Synthesis"]
    end
    
    subgraph ResourceManagement["Resource Management"]
        Templates["Template System<br/>templates/ + data/templates/"]
        Workflows["ComfyUI Workflows<br/>workflows/ + data/workflows/"]
        Config["Configuration<br/>config.yaml"]
    end
    
    WebUI --> Core
    API --> Core
    CLI --> Core
    
    Core --> PipelineRegistry
    Core --> ComfyKit
    Core --> Config
    
    PipelineRegistry --> StandardPipe
    PipelineRegistry --> AssetBasedPipe
    StandardPipe --> LinearBase
    AssetBasedPipe --> LinearBase
    
    Core --> LLMSvc
    Core --> TTSSvc
    Core --> MediaSvc
    Core --> AnalysisSvc
    
    StandardPipe --> FrameProc
    AssetBasedPipe --> FrameProc
    FrameProc --> HTMLGen
    FrameProc --> VideoSvc
    
    LLMSvc --> LLMProviders
    TTSSvc --> EdgeTTS
    TTSSvc --> ComfyKit
    MediaSvc --> ComfyKit
    AnalysisSvc --> ComfyKit
    
    ComfyKit --> ComfyUI
    ComfyKit --> RunningHub
    
    HTMLGen --> Templates
    FrameProc --> Workflows
    VideoSvc --> Templates
```

**Sources**: [pixelle_video/service.py:41-102](), [pixelle_video/pipelines/standard.py:55-74](), [pixelle_video/services/__init__.py:13-27](), [api/dependencies.py:23-44]()

---

## Core Components and Code Mapping

The following diagram bridges architectural concepts to actual code entities, showing class names and instance management:

### Core Service Facade: PixelleVideoCore

**Service Lifecycle and Instance Management**

```mermaid
graph TB
    subgraph CoreClass["PixelleVideoCore Class"]
        Constructor["__init__()<br/>service.py:74-102<br/>Init registry & config"]
        Initialize["initialize()<br/>service.py:179-183<br/>Init sub-services"]
        GetComfyKit["_get_or_create_comfykit()<br/>service.py:144-177<br/>Lazy init + config hash"]
        
        ServiceProps["Service Properties<br/>llm, tts, media, video,<br/>frame_processor, history"]
        PipelineDict["pipelines: dict<br/>{'standard', 'custom', 'asset_based'}"]
    end
    
    subgraph ServiceInstances["Service Instances"]
        LLMInstance["LLMService<br/>services/llm_service.py"]
        TTSInstance["TTSService<br/>services/tts_service.py:30-48"]
        MediaInstance["MediaService<br/>services/media.py"]
        VideoInstance["VideoService<br/>services/video.py"]
        FrameInstance["FrameProcessor<br/>services/frame_processor.py"]
        HistoryInstance["HistoryManager<br/>services/history_manager.py"]
    end
    
    subgraph PipelineInstances["Pipeline Instances"]
        StdPipeInstance["StandardPipeline<br/>pipelines/standard.py:55-74"]
        CustomPipeInstance["CustomPipeline<br/>pipelines/custom.py:39-79"]
        LinearBaseClass["LinearVideoPipeline<br/>pipelines/linear.py"]
    end
    
    subgraph SharedResources["Shared Resources"]
        ComfyKitShared["ComfyKit instance<br/>service.py:86-87<br/>Config hot-reload support"]
        Persistence["PersistenceService<br/>services/persistence.py:28-58"]
    end
    
    Constructor --> Initialize
    Initialize --> ServiceProps
    Initialize --> PipelineDict
    
    ServiceProps --> LLMInstance
    ServiceProps --> TTSInstance
    ServiceProps --> MediaInstance
    ServiceProps --> VideoInstance
    ServiceProps --> FrameInstance
    ServiceProps --> HistoryInstance
    
    PipelineDict --> StdPipeInstance
    PipelineDict --> CustomPipeInstance
    StdPipeInstance --> LinearBaseClass
    CustomPipeInstance --> LinearBaseClass
    
    GetComfyKit --> ComfyKitShared
    TTSInstance --> ComfyKitShared
    MediaInstance --> ComfyKitShared
    
    Initialize --> Persistence
```

**Sources**: [pixelle_video/service.py:41-183](), [pixelle_video/services/tts_service.py:30-63](), [pixelle_video/services/comfy_base_service.py:32-68](), [pixelle_video/pipelines/custom.py:39-79]()

---

## Service Architecture and External Integration

The service layer implements an abstraction for ComfyUI-based workflows via `ComfyBaseService`, allowing the system to switch between local servers and cloud providers like RunningHub.

### Service Layer and ComfyUI Integration

**ComfyBaseService: Workflow Resolution and Execution**

```mermaid
graph TB
    subgraph ServiceFacade["PixelleVideoCore Facade"]
        Core["PixelleVideoCore<br/>service.py:41-72"]
        SharedKit["_comfykit: ComfyKit<br/>service.py:144-177"]
    end
    
    subgraph ServiceImpls["Service Implementations"]
        TTSSvc["TTSService<br/>tts_service.py:65-113<br/>Local Edge TTS vs ComfyUI"]
        MediaSvc["MediaService<br/>media.py<br/>Image/Video generation"]
    end
    
    subgraph ComfyBase["ComfyBaseService Base Class"]
        ScanMethod["_scan_workflows()<br/>comfy_base_service.py:70-125<br/>Scans resource dirs"]
        ResolveMethod["_resolve_workflow()<br/>comfy_base_service.py:186-228<br/>Matches workflow keys"]
        ListMethod["list_workflows()<br/>comfy_base_service.py:268-289<br/>Public registry API"]
    end
    
    subgraph ExternalEndpoints["External Service Endpoints"]
        LocalComfy["Self-hosted ComfyUI<br/>comfyui_url config"]
        CloudComfy["RunningHub API<br/>runninghub_api_key config"]
        EdgeTTSAPI["Edge TTS<br/>Local local_tts synthesis"]
    end
    
    Core --> SharedKit
    TTSSvc --> ComfyBase
    MediaSvc --> ComfyBase
    
    ComfyBase --> ScanMethod
    ComfyBase --> ResolveMethod
    
    TTSSvc --> SharedKit
    MediaSvc --> SharedKit
    TTSSvc --> EdgeTTSAPI
    
    SharedKit --> LocalComfy
    SharedKit --> CloudComfy
```

**Sources**: [pixelle_video/services/comfy_base_service.py:32-185](), [pixelle_video/services/tts_service.py:114-140](), [pixelle_video/service.py:104-128]()

---

## StandardPipeline Data Flow

The `StandardPipeline` uses a template method pattern to execute a structured video generation lifecycle.

### StandardPipeline 8-Step Lifecycle

**From Topic/Script to Final Video**

```mermaid
flowchart TD
    Input["User Input<br/>text, mode, template"]
    
    Call["StandardPipeline.__call__()<br/>pipelines/standard.py"]
    
    Setup["Step 1: setup_environment()<br/>standard.py:78-105<br/>Create task directory"]
    
    GenContent["Step 2: generate_content()<br/>standard.py:106-130<br/>Topic vs Fixed mode"]
    
    Title["Step 3: determine_title()<br/>standard.py:131-153<br/>LLM Title Gen"]
    
    PlanVisuals["Step 4: plan_visuals()<br/>standard.py:154-229<br/>Detect template requirements"]
    
    subgraph VisualLogic["Conditional Media Gen"]
        TypeCheck{Template type?}
        Static["Static → Skip Media Gen<br/>⚡ Fast & Cheap"]
        MediaReq["Image/Video → Generate Prompts"]
    end
    
    InitSB["Step 5: initialize_storyboard()<br/>standard.py:231-293<br/>Build Storyboard model"]
    
    ProduceAssets["Step 6: produce_assets()<br/>standard.py:295-340<br/>Frame Processor Loop"]
    
    PostProd["Step 7: post_production()<br/>standard.py:342-364<br/>FFmpeg Concat + BGM"]
    
    Finalize["Step 8: finalize()<br/>standard.py:366-382<br/>Save Metadata & Results"]
    
    Input --> Call
    Call --> Setup
    Setup --> GenContent
    GenContent --> Title
    Title --> PlanVisuals
    PlanVisuals --> TypeCheck
    TypeCheck --> Static
    TypeCheck --> MediaReq
    Static --> InitSB
    MediaReq --> InitSB
    InitSB --> ProduceAssets
    ProduceAssets --> PostProd
    PostProd --> Finalize
```

**Sources**: [pixelle_video/pipelines/standard.py:78-382](), [pixelle_video/pipelines/linear.py:21-29]()

---

## Resource and Persistence Management

Pixelle-Video manages persistent state and resources using a convention-based filesystem structure.

### Persistence and Directory Structure

The `PersistenceService` manages task metadata and storyboard serialization to the `output/` directory.

```mermaid
graph LR
    subgraph TaskDir["Task Directory (output/{task_id}/)"]
        Meta["metadata.json<br/>Status, Input, Result"]
        Story["storyboard.json<br/>Frames & Prompts"]
        Video["final.mp4<br/>Generated Video"]
        Frames["frames/<br/>Segments & Media"]
    end
    
    Svc["PersistenceService<br/>services/persistence.py:28-58"]
    Core["PixelleVideoCore"]
    
    Core --> Svc
    Svc --> Meta
    Svc --> Story
```

**Sources**: [pixelle_video/services/persistence.py:28-58](), [pixelle_video/service.py:95]()

---

## Design Patterns

The architecture employs several key design patterns for extensibility:

### 1. Service Facade Pattern
`PixelleVideoCore` provides a unified interface to all services, managing initialization and lazy resource creation.
**Implementation**: [pixelle_video/service.py:41-72]()

### 2. Template Method Pattern
`LinearVideoPipeline` defines the skeleton of the video generation algorithm, allowing subclasses like `StandardPipeline` to redefine certain steps without changing the algorithm's structure.
**Implementation**: [pixelle_video/pipelines/linear.py:29-50]()

### 3. Adapter Pattern
`ComfyBaseService` acts as an adapter for different ComfyUI backends (Self-hosted vs RunningHub), providing a consistent internal API regardless of the provider.
**Implementation**: [pixelle_video/services/comfy_base_service.py:32-42]()

### 4. Singleton-like Global Instance
The `pixelle_video` instance is initialized once and shared across the application via dependency injection in the API and direct import in the Web UI.
**Implementation**: [pixelle_video/__init__.py:46-51](), [api/dependencies.py:27-44]()

---

## Summary

The Pixelle-Video architecture achieves modularity by separating the orchestration of video generation (Pipelines) from the atomic capabilities (Services). This allows for rapid development of new video styles by simply implementing a new Pipeline that utilizes existing Services.

**Key Files**:
- Core Orchestrator: [pixelle_video/service.py]()
- Base Service: [pixelle_video/services/comfy_base_service.py]()
- Base Pipeline: [pixelle_video/pipelines/linear.py]()
- Data Models: [pixelle_video/models/storyboard.py]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [resources/discord.png](resources/discord.png)
- [resources/flow.png](resources/flow.png)
- [resources/flow_en.png](resources/flow_en.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)

</details>



## Purpose and Scope

This page describes the high-level architecture of Pixelle-Video, including the three-layer system design, component relationships, and data flow patterns. It provides a conceptual foundation for understanding how the system orchestrates AI services to generate videos from text input.

For detailed information about specific components:
- Core service implementations → see [Core Services](#3.2)
- Video generation workflows → see [Video Generation Pipelines](#3.3)
- Data structure definitions → see [Data Models](#3.4)
- User interface details → see [User Interfaces](#4)

---

## Three-Layer Architecture

Pixelle-Video implements a three-layer architecture that separates user-facing interfaces from core orchestration logic and external service integration.

```mermaid
graph TB
    subgraph InterfaceLayer["Interface Layer"]
        WebUI["Streamlit Web UI<br/>(web/app.py)<br/>Port 8501"]
        RestAPI["FastAPI REST API<br/>(api/app.py)<br/>Port 8000"]
        CLI["CLI Tools<br/>(pixelle_video/cli.py)"]
    end
    
    subgraph CoreLayer["Core Orchestration Layer"]
        Core["PixelleVideoCore<br/>(pixelle_video/service.py)"]
        PipelineRegistry["Pipeline Registry"]
        StandardPipeline["StandardPipeline<br/>(pixelle_video/pipelines/standard.py)"]
        AssetBasedPipeline["AssetBasedPipeline<br/>(pixelle_video/pipelines/asset_based.py)"]
        CustomPipeline["CustomPipeline<br/>(pixelle_video/pipelines/custom.py)"]
    end
    
    subgraph ServiceLayer["Service Layer"]
        LLMService["LLMService<br/>(pixelle_video/services/llm_service.py)"]
        TTSService["TTSService<br/>(pixelle_video/services/tts_service.py)"]
        MediaService["MediaService<br/>(pixelle_video/services/media.py)"]
        ImageAnalysisService["ImageAnalysisService<br/>(pixelle_video/services/image_analysis.py)"]
        VideoAnalysisService["VideoAnalysisService<br/>(pixelle_video/services/video_analysis.py)"]
        FrameProcessor["FrameProcessor<br/>(pixelle_video/services/frame_processor.py)"]
        VideoService["VideoService<br/>(pixelle_video/services/video.py)"]
        PersistenceService["PersistenceService<br/>(pixelle_video/services/persistence.py)"]
        HistoryManager["HistoryManager<br/>(pixelle_video/services/history_manager.py)"]
    end
    
    subgraph ExternalServices["External Services"]
        ComfyUI["ComfyUI<br/>(selfhost/runninghub)"]
        LLMProviders["LLM Providers<br/>(OpenAI/Qwen/DeepSeek/Ollama)"]
        EdgeTTS["Microsoft Edge TTS"]
    end
    
    WebUI --> Core
    RestAPI --> Core
    CLI --> Core
    
    Core --> PipelineRegistry
    PipelineRegistry --> StandardPipeline
    PipelineRegistry --> AssetBasedPipeline
    PipelineRegistry --> CustomPipeline
    
    Core --> LLMService
    Core --> TTSService
    Core --> MediaService
    Core --> ImageAnalysisService
    Core --> VideoAnalysisService
    Core --> FrameProcessor
    Core --> VideoService
    Core --> PersistenceService
    Core --> HistoryManager
    
    StandardPipeline --> LLMService
    StandardPipeline --> TTSService
    StandardPipeline --> MediaService
    StandardPipeline --> FrameProcessor
    
    TTSService --> EdgeTTS
    TTSService --> ComfyUI
    MediaService --> ComfyUI
    ImageAnalysisService --> ComfyUI
    VideoAnalysisService --> ComfyUI
    
    LLMService --> LLMProviders
    
    FrameProcessor --> VideoService
    
    style Core fill:#e1f5ff
    style WebUI fill:#c8e6c9
    style RestAPI fill:#c8e6c9
    style ComfyUI fill:#ffccbc
```
Sources: [README.md:1-416](), [pixelle_video/service.py:1-200](), [pixelle_video/pipelines/standard.py:1-74](), [pixelle_video/pipelines/custom.py:1-80](), [pixelle_video/services/__init__.py:1-51](), [pixelle_video/services/persistence.py:1-73]()

**Architecture Layers:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Interface Layer** | User interaction and request handling | `web/app.py`, `api/app.py`, `pixelle_video/cli.py` |
| **Core Orchestration** | Pipeline management and service coordination | `PixelleVideoCore`, pipeline implementations |
| **Service Layer** | AI service abstraction and external integration | `TTSService`, `MediaService`, `LLMService`, `PersistenceService`, `HistoryManager`, `FrameProcessor`, `VideoService`, `ImageAnalysisService`, `VideoAnalysisService` |

Sources: [README.md:1-416](), [pixelle_video/service.py:1-200]() (inferred from diagrams)

---

## Interface Layer: Entry Points

The system provides three independent interfaces that all converge on the same `PixelleVideoCore` orchestrator, ensuring consistent behavior regardless of entry point.

```mermaid
graph LR
    Browser["Web Browser"] --> StreamlitUI["Streamlit Web UI<br/>web/app.py<br/>get_pixelle_video()"]
    HTTPClient["HTTP Client"] --> FastAPIServer["FastAPI Server<br/>api/app.py<br/>get_pixelle_video()"]
    Terminal["Terminal"] --> CLICommands["CLI Commands<br/>pixelle-video / pvideo"]
    
    StreamlitUI --> SessionState["st.session_state<br/>Per-session core instance"]
    FastAPIServer --> GlobalInstance["Global singleton<br/>_pixelle_video_instance"]
    CLICommands --> DirectInit["Direct initialization<br/>One-shot execution"]
    
    SessionState --> CoreInstance["PixelleVideoCore"]
    GlobalInstance --> CoreInstance
    DirectInit --> CoreInstance
    
    style CoreInstance fill:#e1f5ff
```

**Interface Initialization Patterns:**

| Interface | Entry Point | Instance Management | Hot-Reload |
|-----------|-------------|---------------------|------------|
| **Web UI** | `web/app.py` | Per-session (`st.session_state`) | Config hash tracking |
| **REST API** | `api/app.py` | Global singleton | Manual restart required |
| **CLI** | `pixelle_video/cli.py` | One-shot initialization | N/A (process per invocation) |

### Web UI Session Management

The Web UI creates a `PixelleVideoCore` instance per user session with automatic configuration hot-reload:

[web/state/session.py:42-88]()

Key behaviors:
- Detects config changes via MD5 hash comparison
- Cleans up old instances before creating new ones
- Caches instance in `st.session_state.pixelle_video`

### REST API Dependency Injection

The REST API uses a global singleton pattern with FastAPI dependency injection:

[api/dependencies.py:26-44]()

The singleton is initialized once and shared across all requests for efficiency.

### CLI Direct Access

CLI tools create a fresh `PixelleVideoCore` instance for each command execution, then clean up on completion.

Sources: [web/state/session.py:42-88](), [api/dependencies.py:26-44](), [README.md:160-234]()

---

## Core Orchestration Layer

The `PixelleVideoCore` class serves as the central orchestrator, managing service lifecycle, configuration, and pipeline execution.

```mermaid
graph TB
    Core["PixelleVideoCore<br/>(pixelle_video/service.py)"]
    
    Config["Configuration<br/>(config.yaml)"]
    ComfyKit["ComfyKit Instance<br/>(shared, lazy-init)"]
    
    Services["Core Services"]
    LLM["llm: LLMService"]
    TTS["tts: TTSService"]
    Media["media: MediaService"]
    ImageAnalysis["img_analysis: ImageAnalysisService"]
    VideoAnalysis["vid_analysis: VideoAnalysisService"]
    FrameProc["frame_processor: FrameProcessor"]
    VideoProc["video: VideoService"]
    Persistence["persistence: PersistenceService"]
    History["history: HistoryManager"]
    
    Pipelines["Pipeline Registry"]
    Standard["standard: StandardPipeline"]
    AssetBased["asset_based: AssetBasedPipeline"]
    Custom["custom: CustomPipeline"]
    
    Core --> Config
    Core --> ComfyKit
    Core --> Services
    Core --> Pipelines
    
    Services --> LLM
    Services --> TTS
    Services --> Media
    Services --> ImageAnalysis
    Services --> VideoAnalysis
    Services --> FrameProc
    Services --> VideoProc
    Services --> Persistence
    Services --> History
    
    Pipelines --> Standard
    Pipelines --> AssetBased
    Pipelines --> Custom
    
    TTS -.->|shared reference| ComfyKit
    Media -.->|shared reference| ComfyKit
    ImageAnalysis -.->|shared reference| ComfyKit
    VideoAnalysis -.->|shared reference| ComfyKit
    
    style Core fill:#e1f5ff
    style ComfyKit fill:#fff4e1
```
Sources: [pixelle_video/service.py:41-103]()

### Key Design Patterns

**1. Shared ComfyKit Instance**

All ComfyUI-based services share a single `ComfyKit` instance managed by `PixelleVideoCore`. This enables:
- Connection pooling to ComfyUI servers
- Unified configuration management
- Hot-reload capability when config changes

The ComfyKit instance is lazily initialized on first use:

```python
# Pattern used in services (tts_service.py:230-243, media.py:229-243)
kit = await self.core._get_or_create_comfykit()
result = await kit.execute(workflow_input, workflow_params)
```
Sources: [pixelle_video/service.py:144-177]()

**2. Service Inheritance Hierarchy**

All ComfyUI-based services inherit from `ComfyBaseService`, which provides:
- Workflow scanning from `workflows/` directory
- Workflow resolution (name → full configuration)
- Default workflow configuration management

[pixelle_video/services/comfy_base_service.py:32-314]()

**3. Configuration Hot-Reload**

The system detects configuration changes and recreates affected components:
- Web UI: Checks config hash on each request [web/state/session.py:56-68]()
- ComfyKit: Recreated when ComfyUI config changes [pixelle_video/service.py:160-175]()
- Services: Reference new ComfyKit instance automatically

Sources: [pixelle_video/services/comfy_base_service.py:32-314](), [web/state/session.py:42-88](), [pixelle_video/services/tts_service.py:1-319](), [pixelle_video/services/media.py:1-288]()

---

## Service Layer Architecture

The service layer abstracts AI capabilities behind uniform interfaces, supporting multiple backends for each service type.

```mermaid
graph TB
    subgraph Services["Service Implementations"]
        LLMSvc["LLMService<br/>(pixelle_video/services/llm_service.py)"]
        TTSSvc["TTSService<br/>(pixelle_video/services/tts_service.py)"]
        MediaSvc["MediaService<br/>(pixelle_video/services/media.py)"]
        ImageAnalysisSvc["ImageAnalysisService<br/>(pixelle_video/services/image_analysis.py)"]
        VideoAnalysisSvc["VideoAnalysisService<br/>(pixelle_video/services/video_analysis.py)"]
        FrameProcessorSvc["FrameProcessor<br/>(pixelle_video/services/frame_processor.py)"]
        VideoSvc["VideoService<br/>(pixelle_video/services/video.py)"]
        PersistenceSvc["PersistenceService<br/>(pixelle_video/services/persistence.py)"]
        HistoryManagerSvc["HistoryManager<br/>(pixelle_video/services/history_manager.py)"]
    end
    
    subgraph BaseClass["Base Service Class"]
        ComfyBase["ComfyBaseService<br/>(pixelle_video/services/comfy_base_service.py)"]
        Methods["- _scan_workflows()<br/>- _resolve_workflow()<br/>- list_workflows()<br/>- available property"]
    end
    
    subgraph WorkflowSystem["Workflow Management"]
        Scanner["Workflow Scanner"]
        Resolver["Workflow Resolver"]
        SelfHost["workflows/selfhost/*.json"]
        RunningHub["workflows/runninghub/*.json"]
    end
    
    subgraph Backends["External Backends"]
        ComfyLocal["ComfyUI Selfhost<br/>http://127.0.0.1:8188"]
        ComfyCloud["RunningHub Cloud<br/>cloud.runninghub.ai"]
        EdgeTTSLocal["Microsoft Edge TTS<br/>Local synthesis"]
        LLMAPIs["LLM APIs<br/>OpenAI/Qwen/DeepSeek/Ollama"]
    end
    
    TTSSvc --> ComfyBase
    MediaSvc --> ComfyBase
    ImageAnalysisSvc --> ComfyBase
    VideoAnalysisSvc --> ComfyBase
    
    ComfyBase --> Methods
    ComfyBase --> Scanner
    ComfyBase --> Resolver
    
    Scanner --> SelfHost
    Scanner --> RunningHub
    
    TTSSvc -->|local mode| EdgeTTSLocal
    TTSSvc -->|comfyui mode| ComfyLocal
    TTSSvc -->|comfyui mode| ComfyCloud
    
    MediaSvc --> ComfyLocal
    MediaSvc --> ComfyCloud
    
    ImageAnalysisSvc --> ComfyLocal
    ImageAnalysisSvc --> ComfyCloud
    
    VideoAnalysisSvc --> ComfyLocal
    VideoAnalysisSvc --> ComfyCloud
    
    LLMSvc --> LLMAPIs
    
    style ComfyBase fill:#fff4e1
```
Sources: [pixelle_video/service.py:27-38](), [pixelle_video/services/__init__.py:1-51]()

### ComfyBaseService: Common Workflow Logic

`ComfyBaseService` provides shared functionality for services that execute ComfyUI workflows:

| Method | Purpose | Returns |
|--------|---------|---------|
| `_scan_workflows()` | Discover workflow files from `workflows/` directory | `List[Dict]` with workflow metadata |
| `_resolve_workflow()` | Map workflow name to full configuration | `Dict` with path, source, workflow_id |
| `list_workflows()` | Public API for workflow discovery | `List[Dict]` with all available workflows |
| `available` | Property for quick workflow name listing | `List[str]` of workflow keys |

[pixelle_video/services/comfy_base_service.py:70-228]()

### Workflow Resolution Process

```mermaid
sequenceDiagram
    participant Service as "TTSService / MediaService"
    participant Base as "ComfyBaseService"
    participant FS as "File System"
    participant Kit as "ComfyKit"
    
    Service->>Base: _resolve_workflow("runninghub/tts_edge.json")
    Base->>FS: Scan workflows/ directory
    FS-->>Base: List of JSON files
    Base->>FS: Read workflow file
    FS-->>Base: Workflow content + metadata
    Base-->>Service: workflow_info dict
    
    Note over Service: workflow_info contains:<br/>- name: "tts_edge.json"<br/>- source: "runninghub"<br/>- path: full file path<br/>- workflow_id: "123456"
    
    Service->>Kit: execute(workflow_id, params)
    Kit-->>Service: ExecuteResult
```

### TTS Service: Dual-Mode Operation

`TTSService` supports two execution modes configured via `config.yaml`:

[pixelle_video/services/tts_service.py:114-139]()

**Mode Selection Logic:**

```python
# Determine mode: parameter > config > default
mode = inference_mode or self.config.get("inference_mode", "local")

if mode == "local":
    return await self._call_local_tts(...)  # Uses Edge TTS
else:  # comfyui
    return await self._call_comfyui_workflow(...)  # Uses ComfyKit
```
Sources: [pixelle_video/services/tts_service.py:114-139]()

### Media Service: Unified Image/Video Generation

`MediaService` handles both image and video generation through a single interface, with output type determined by workflow:

[pixelle_video/services/media.py:110-288]()

The service uses the `media_type` parameter to determine which output to extract from ComfyKit results:

```python
if media_type == "video":
    video_url = result.videos[0]
    return MediaResult(media_type="video", url=video_url)
else:  # image
    image_url = result.images[0]
    return MediaResult(media_type="image", url=image_url)
```
Sources: [pixelle_video/services/media.py:250-255]()

### Persistence Service: Task and Storyboard Management

The `PersistenceService` is responsible for saving and loading task metadata and storyboard data to the filesystem. It uses a structured directory approach within the `output/` folder.

```mermaid
graph TD
    PersistenceSvc["PersistenceService<br/>(pixelle_video/services/persistence.py)"]
    OutputDirectory["output/"]
    TaskDirectory["output/{task_id}/"]
    MetadataFile["metadata.json"]
    StoryboardFile["storyboard.json"]
    FinalVideoFile["final.mp4"]
    FramesDirectory["frames/"]

    PersistenceSvc --> OutputDirectory
    OutputDirectory --> TaskDirectory
    TaskDirectory --> MetadataFile
    TaskDirectory --> StoryboardFile
    TaskDirectory --> FinalVideoFile
    TaskDirectory --> FramesDirectory

    subgraph MetadataFileContent["metadata.json"]
        MetadataContent["{<br/>  \"task_id\": \"...\",<br/>  \"created_at\": \"...\",<br/>  \"status\": \"...\",<br/>  \"input\": {...},<br/>  \"result\": {...},<br/>  \"config\": {...}<br/>}"]
    end

    subgraph StoryboardFileContent["storyboard.json"]
        StoryboardContent["{<br/>  \"title\": \"...\",<br/>  \"frames\": [...],<br/>  \"config\": {...}<br/>}"]
    end

    MetadataFile --> MetadataContent
    StoryboardFile --> StoryboardContent
```
The `PersistenceService` manages the creation of task-specific directories [pixelle_video/services/persistence.py:112-113]() and saves `metadata.json` [pixelle_video/services/persistence.py:126-127]() and `storyboard.json` [pixelle_video/services/persistence.py:211-212]() files. It also maintains an internal index for faster task listing [pixelle_video/services/persistence.py:71-72]().

Sources: [pixelle_video/services/comfy_base_service.py:32-314](), [pixelle_video/services/tts_service.py:1-319](), [pixelle_video/services/media.py:1-288](), [pixelle_video/services/persistence.py:1-212]()

---

## Data Flow Through the System

The following diagram illustrates how a video generation request flows through all three architectural layers:

```mermaid
sequenceDiagram
    participant UI as "User Interface<br/>(Web/API/CLI)"
    participant Core as "PixelleVideoCore"
    participant Pipeline as "StandardPipeline<br/>(pixelle_video/pipelines/standard.py)"
    participant LLM as "LLMService"
    participant TTS as "TTSService"
    participant Media as "MediaService"
    participant Frame as "FrameProcessor"
    participant Video as "VideoService"
    participant Persistence as "PersistenceService"
    participant ComfyKit as "ComfyKit"
    participant External as "External Services"
    
    UI->>Core: generate_video(topic, params)
    Core->>Pipeline: run(topic, params)
    
    Note over Pipeline: Phase 0: Setup Environment
    Pipeline->>Persistence: create_task_output_dir()
    Persistence-->>Pipeline: task_id, task_dir
    Pipeline->>Persistence: save_task_metadata(task_id, status="pending")
    
    Note over Pipeline: Phase 1: Content Generation
    Pipeline->>LLM: generate_narrations(topic)
    LLM->>External: OpenAI/Qwen API
    External-->>LLM: narration texts
    LLM-->>Pipeline: List[str]
    Pipeline->>LLM: generate_title(topic)
    LLM-->>Pipeline: video_title
    Pipeline->>LLM: generate_image_prompts(narrations)
    LLM-->>Pipeline: List[image_prompt]
    
    Note over Pipeline: Phase 2: Asset Production
    loop For each frame
        Pipeline->>TTS: __call__(text)
        TTS->>ComfyKit: execute(workflow, {text})
        ComfyKit->>External: ComfyUI/Edge TTS
        External-->>ComfyKit: audio file
        ComfyKit-->>TTS: audio_path
        TTS-->>Pipeline: audio_path
        
        Pipeline->>Media: __call__(prompt)
        Media->>ComfyKit: execute(workflow, {prompt})
        ComfyKit->>External: ComfyUI
        External-->>ComfyKit: image/video
        ComfyKit-->>Media: MediaResult
        Media-->>Pipeline: MediaResult
        
        Pipeline->>Frame: process_frame(frame_data, media_path, audio_path)
        Frame->>Video: create_segment(frame, audio)
        Video-->>Frame: segment.mp4
        Frame-->>Pipeline: segment_path
    end
    
    Note over Pipeline: Phase 3: Post-Production
    Pipeline->>Video: concatenate_segments(segment_paths)
    Video-->>Pipeline: combined.mp4
    Pipeline->>Video: add_bgm(combined.mp4, bgm_path)
    Video-->>Pipeline: final.mp4
    
    Pipeline->>Persistence: save_storyboard(task_id, storyboard)
    Pipeline->>Persistence: update_task_status(task_id, status="completed")
    
    Pipeline-->>Core: VideoGenerationResult
    Core-->>UI: result (video path + metadata)
```
Sources: [README.md:66-74](), [pixelle_video/services/tts_service.py:65-139](), [pixelle_video/services/media.py:110-288](), [pixelle_video/pipelines/standard.py:78-300](), [pixelle_video/services/persistence.py:90-134]()

### Request Flow Characteristics

| Phase | Services Used | Parallelization | Caching |
|-------|---------------|-----------------|---------|
| Content Generation | LLM | No (sequential prompts) | No |
| Asset Production | TTS, Media, Frame | Per-frame (future) | No |
| Post-Production | Video | No | No |

**Current Implementation:** All operations execute sequentially. Frame-by-frame processing is a natural boundary for future parallel execution.

**Configuration Propagation:** Config changes propagate immediately:
1. Web UI: Next request uses new config hash
2. Services: Reference shared ComfyKit which reflects latest config
3. Workflows: Re-scanned on service initialization

Sources: [README.md:66-74](), [pixelle_video/services/tts_service.py:65-139](), [pixelle_video/services/media.py:110-288]()

---

## Component Responsibilities

The following table summarizes the responsibilities of each major component in the architecture:

| Component | File Path | Primary Responsibilities |
|-----------|-----------|-------------------------|
| **PixelleVideoCore** | `pixelle_video/service.py` | - Service lifecycle management<br/>- Pipeline registry<br/>- ComfyKit instance management<br/>- Configuration coordination |
| **ComfyBaseService** | `pixelle_video/services/comfy_base_service.py` | - Workflow discovery and scanning<br/>- Workflow resolution<br/>- Default workflow management<br/>- Base class for ComfyUI services |
| **TTSService** | `pixelle_video/services/tts_service.py` | - Text-to-speech generation<br/>- Dual-mode operation (local/ComfyUI)<br/>- Audio file output |
| **MediaService** | `pixelle_video/services/media.py` | - Image/video generation<br/>- Unified workflow execution<br/>- MediaResult output |
| **LLMService** | `pixelle_video/services/llm_service.py` | - Script generation<br/>- Title generation<br/>- Prompt generation |
| **ImageAnalysisService** | `pixelle_video/services/image_analysis.py` | - Image analysis using ComfyUI workflows |
| **VideoAnalysisService** | `pixelle_video/services/video_analysis.py` | - Video analysis using ComfyUI workflows |
| **FrameProcessor** | `pixelle_video/services/frame_processor.py` | - Frame-by-frame orchestration<br/>- TTS → Media → Compose → Segment pipeline |
| **VideoService** | `pixelle_video/services/video.py` | - FFmpeg operations<br/>- Segment concatenation<br/>- BGM mixing<br/>- Final video assembly |
| **PersistenceService** | `pixelle_video/services/persistence.py` | - Saving/loading task metadata<br/>- Saving/loading storyboards<br/>- Managing task output directories |
| **HistoryManager** | `pixelle_video/services/history_manager.py` | - Business logic for managing task history (uses PersistenceService) |
| **StandardPipeline** | `pixelle_video/pipelines/standard.py` | - Default video generation workflow<br/>- Generates narrations, images, and composes video from topic/script |
| **AssetBasedPipeline** | `pixelle_video/pipelines/asset_based.py` | - Video generation from user-provided assets (images/videos) |
| **CustomPipeline** | `pixelle_video/pipelines/custom.py` | - Template for custom video generation workflows |

Sources: [pixelle_video/service.py:27-38](), [pixelle_video/services/__init__.py:1-51](), [pixelle_video/pipelines/standard.py:1-74](), [pixelle_video/pipelines/custom.py:1-80]()

---

## Design Principles

The architecture implements several key design principles:

### 1. Separation of Concerns

- **Interfaces**: Handle user interaction and request/response formatting
- **Core**: Orchestrates workflows and manages service lifecycle
- **Services**: Encapsulate external API integration and AI capabilities

### 2. Dependency Injection

Services receive their dependencies through constructor injection:

```python
class TTSService(ComfyBaseService):
    def __init__(self, config: dict, core=None):
        super().__init__(config, service_name="tts", core=core)
        self.core = core  # Reference to PixelleVideoCore
```
Sources: [pixelle_video/services/tts_service.py:54-62]()

This enables:
- Testing with mock dependencies
- Shared resource management (ComfyKit instance)
- Configuration hot-reload

### 3. Plugin Architecture

New pipelines can be added by:
1. Implementing the pipeline interface
2. Registering in `PixelleVideoCore.pipelines` [pixelle_video/service.py:99]()
3. No changes to existing code required

New workflows can be added by:
1. Placing JSON file in `workflows/selfhost/` or `workflows/runninghub/`
2. Following naming convention (`tts_*.json`, `image_*.json`, `video_*.json`)
3. Automatic discovery via `ComfyBaseService._scan_workflows()`

### 4. Configuration-Driven Behavior

All external service connections are configured via `config.yaml`:
- LLM providers and API keys
- ComfyUI URLs and RunningHub keys
- Default workflows for each service type
- TTS inference mode (local vs. ComfyUI)

This allows deployment flexibility without code changes.

Sources: [pixelle_video/services/comfy_base_service.py:48-69](), [pixelle_video/services/tts_service.py:54-62](), [README.md:241-268]()

---

## Summary

Pixelle-Video's three-layer architecture provides:

- **Flexibility**: Multiple interfaces (Web, API, CLI) with consistent behavior
- **Extensibility**: Plugin architecture for pipelines and workflows
- **Efficiency**: Shared resource management (singleton ComfyKit, connection pooling)
- **Maintainability**: Clear separation of concerns and dependency injection
- **Configurability**: External service integration via configuration files

The architecture supports both local and cloud-based AI services, enabling deployment scenarios ranging from fully local (Ollama + local ComfyUI) to fully cloud-based (OpenAI + RunningHub).

For implementation details of specific components, see:
- Service implementations → [Core Services](#3.2)
- Pipeline workflows → [Video Generation Pipelines](#3.3)
- Data structures → [Data Models](#3.4)

---

# Page: Core Services

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [api/dependencies.py](api/dependencies.py)
- [pixelle_video/llm_presets.py](pixelle_video/llm_presets.py)
- [pixelle_video/models/media.py](pixelle_video/models/media.py)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)
- [pixelle_video/services/llm_service.py](pixelle_video/services/llm_service.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)

</details>



This document details the core service layer that provides atomic capabilities for video generation. These services abstract external AI providers (LLM, TTS, ComfyUI) and internal processing (video, frames) behind unified interfaces.

---

## Overview

The core service layer consists of multiple services managed by the `PixelleVideoCore` facade:

| Service | Responsibility | File Path |
|---------|---------------|-----------|
| **LLMService** | Text generation via LLM providers (OpenAI, Qwen, DeepSeek, Ollama) | [pixelle_video/services/llm_service.py:31-31]() |
| **TTSService** | Text-to-speech via ComfyUI workflows or local Edge-TTS | [pixelle_video/services/tts_service.py:30-30]() |
| **MediaService** | Unified image and video generation via ComfyUI workflows | [pixelle_video/services/media.py:44-44]() |
| **VideoService** | Video processing operations (concatenation, audio merging, overlays) | [pixelle_video/services/video.py:25-25]() |
| **FrameProcessor** | Frame-level orchestration (audio, media, composition, segments) | [pixelle_video/services/frame_processor.py:32-32]() |
| **PersistenceService** | Task metadata and storyboard persistence | [pixelle_video/services/persistence.py:23-23]() |
| **HistoryManager** | History management business logic | [pixelle_video/services/history_manager.py:22-22]() |

All services are accessed through a single entry point: `PixelleVideoCore`, which provides service lifecycle management, shared resource management (`ComfyKit` instance), and dependency injection.

**Key Architecture Principles:**
- **Shared ComfyKit Instance**: All ComfyUI-based services share a single lazily-initialized `ComfyKit` instance managed by `PixelleVideoCore` [pixelle_video/service.py:144-177]().
- **Configuration Hot-Reload**: The shared `ComfyKit` instance is automatically recreated when ComfyUI configuration changes by comparing configuration hashes [pixelle_video/service.py:160-175]().
- **Service Independence**: Services are designed to be callable independently or composed via pipelines like `StandardPipeline` [pixelle_video/pipelines/standard.py:55-55]().

**Sources:** [pixelle_video/service.py:13-72](), [pixelle_video/services/__init__.py:1-51](), [pixelle_video/services/frame_processor.py:13-21]()

---

## Service Architecture

### Service Hierarchy and Resource Sharing

The following diagram shows the service class hierarchy and their association with specific code entities:

```mermaid
graph TB
    subgraph "Service Facade [pixelle_video/service.py]"
        Core["PixelleVideoCore"]
        SharedKit["_comfykit: ComfyKit"]
        Core --> SharedKit
    end
    
    subgraph "Direct Services"
        LLM["LLMService<br/>services/llm_service.py"]
        Video["VideoService<br/>services/video.py"]
    end
    
    subgraph "ComfyUI-Based Services"
        ComfyBase["ComfyBaseService<br/>services/comfy_base_service.py"]
        TTS["TTSService<br/>services/tts_service.py"]
        Media["MediaService<br/>services/media.py"]
    end
    
    subgraph "Orchestration"
        FrameProc["FrameProcessor<br/>services/frame_processor.py"]
    end
    
    subgraph "External Dependencies"
        OpenAI["openai SDK"]
        ComfyKitLib["comfykit library"]
        EdgeTTS["edge_tts"]
        FFmpeg["FFmpeg"]
    end
    
    Core --> LLM
    Core --> TTS
    Core --> Media
    Core --> Video
    Core --> FrameProc
    
    TTS --"inherits"--> ComfyBase
    Media --"inherits"--> ComfyBase
    
    TTS --"uses"--> SharedKit
    Media --"uses"--> SharedKit
    
    FrameProc --"calls"--> TTS
    FrameProc --"calls"--> Media
    FrameProc --"calls"--> Video
    
    LLM --> OpenAI
    SharedKit --> ComfyKitLib
    TTS --> EdgeTTS
    Video --> FFmpeg
```

**Key Resource Management:**
- **Shared ComfyKit**: Services call `core._get_or_create_comfykit()` to access the shared instance [pixelle_video/services/tts_service.py:243-243](), [pixelle_video/services/media.py:231-231]().
- **Lazy Initialization**: `_comfykit` is `None` until the first media or TTS request triggers its creation [pixelle_video/service.py:86-86]().
- **Config Detection**: `_compute_comfykit_config_hash` ensures the backend connection is updated if the user changes the ComfyUI URL or API keys [pixelle_video/service.py:130-142]().

**Sources:** [pixelle_video/service.py:41-177](), [pixelle_video/services/comfy_base_service.py:32-69](), [pixelle_video/services/tts_service.py:30-62]()

---

## PixelleVideoCore - Service Facade

`PixelleVideoCore` is the main entry point that initializes and provides unified access to all services. It implements the facade pattern to simplify service management.

### Initialization and ComfyKit Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application/API"
    participant Core as "PixelleVideoCore"
    participant Config as "ConfigManager"
    participant Services as "Services"
    participant Kit as "ComfyKit"
    
    App->>Core: await initialize()
    Core->>Config: Get config.yaml
    Core->>Services: Create LLM, TTS, Media, Video, FrameProcessor
    Note over Core: ComfyKit is NOT created yet
    
    rect rgb(240, 240, 240)
        Note over App,Kit: First TTS or Media Call
        App->>Core: await tts("Hello")
        Core->>Services: TTSService.__call__
        Services->>Core: await _get_or_create_comfykit()
        Core->>Kit: New ComfyKit(url, api_key)
        Core-->>Services: return kit instance
        Services->>Kit: execute(workflow)
    end
```

### Key Implementation Details

**Service Initialization** [pixelle_video/service.py:180-205]():
The `initialize()` method instantiates all core services and registers the default pipelines: `StandardPipeline`, `CustomPipeline`, and `AssetBasedPipeline`.

**Global Instance** [pixelle_video/service.py:228-228]():
The module exports a global singleton `pixelle_video` that is used throughout the application, including FastAPI dependency injection [api/dependencies.py:30-44]().

**Sources:** [pixelle_video/service.py:74-228](), [api/dependencies.py:23-44]()

---

## LLMService

`LLMService` provides text generation capabilities through multiple LLM providers using the OpenAI-compatible SDK.

### Supported Providers
The service uses presets defined in `LLM_PRESETS` [pixelle_video/llm_presets.py:22-60](), including:
- **OpenAI**: GPT-4o, GPT-3.5-Turbo
- **Alibaba Qwen**: qwen-max, qwen-plus
- **DeepSeek**: deepseek-chat
- **Ollama**: Local inference (e.g., llama3.2) [pixelle_video/llm_presets.py:48-53]()

### Structured Output
A key feature is `response_type` support [pixelle_video/services/llm_service.py:126-126](). By passing a Pydantic `BaseModel`, the service uses `beta.chat.completions.parse` (or JSON mode fallback) to return a validated object instead of a raw string [pixelle_video/services/llm_service.py:175-185]().

**Sources:** [pixelle_video/services/llm_service.py:31-200](), [pixelle_video/llm_presets.py:22-60]()

---

## TTSService

`TTSService` generates speech audio from text using either local Edge-TTS or ComfyUI workflows. It extends `ComfyBaseService` to leverage workflow management capabilities [pixelle_video/services/tts_service.py:30-30]().

### Dual Inference Modes
- **local**: Uses `edge_tts` for fast, free inference without external GPU dependencies [pixelle_video/services/tts_service.py:141-195]().
- **comfyui**: Executes a ComfyUI workflow (e.g., for high-quality voice cloning or specific models) [pixelle_video/services/tts_service.py:197-240]().

### Usage Pattern
```python
# Local Edge-TTS
audio_path = await pixelle_video.tts(
    text="Hello world", 
    inference_mode="local", 
    voice="zh-CN-YunjianNeural"
)
```
**Sources:** [pixelle_video/services/tts_service.py:65-140](), [pixelle_video/services/comfy_base_service.py:32-42]()

---

## MediaService

`MediaService` provides unified image and video generation using ComfyUI workflows [pixelle_video/services/media.py:44-44]().

### Unified Interface
It handles both `image` and `video` types via a single `__call__` method [pixelle_video/services/media.py:110-154]().
- **Image**: Uses workflows with the `image_` prefix (e.g., `image_flux.json`).
- **Video**: Uses workflows with the `video_` prefix (e.g., `video_wan2.1.json`).

### Duration Sync
For video generation, it passes the `duration` parameter (typically derived from TTS audio length) to the ComfyUI workflow to ensure the generated video segment matches the narration perfectly [pixelle_video/services/media.py:208-212]().

**Sources:** [pixelle_video/services/media.py:68-108](), [pixelle_video/models/media.py:21-41]()

---

## FrameProcessor

`FrameProcessor` is the primary orchestrator for single-frame generation. It is called by pipelines to turn a narration and prompt into a video segment [pixelle_video/services/frame_processor.py:32-32]().

### Processing Steps
The `__call__` method executes a 4-step pipeline [pixelle_video/services/frame_processor.py:52-70]():
1. **Step 1: Audio**: Calls `_step_generate_audio` (TTS) [pixelle_video/services/frame_processor.py:151-190]().
2. **Step 2: Media**: Calls `_step_generate_media` (Image/Video) [pixelle_video/services/frame_processor.py:192-234]().
3. **Step 3: Compose**: Calls `_step_compose_frame` (HTML rendering) [pixelle_video/services/frame_processor.py:236-271]().
4. **Step 4: Segment**: Calls `_step_create_video_segment` (FFmpeg merge) [pixelle_video/services/frame_processor.py:273-305]().

### Data Flow (Code Entities)
The following diagram maps the Natural Language steps to the specific code functions involved:

```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["1. Generate Speech"]
        S2["2. Generate Visuals"]
        S3["3. Render Subtitles"]
        S4["4. Create Segment"]
    end
    
    subgraph "Code Entity Space [services/frame_processor.py]"
        F1["_step_generate_audio()"]
        F2["_step_generate_media()"]
        F3["_step_compose_frame()"]
        F4["_step_create_video_segment()"]
    end
    
    S1 --> F1
    S2 --> F2
    S3 --> F3
    S4 --> F4
    
    F1 --"calls"--> TTSService["TTSService.__call__"]
    F2 --"calls"--> MediaService["MediaService.__call__"]
    F3 --"calls"--> HTMLGen["HTMLFrameGenerator.render_frame"]
    F4 --"calls"--> VideoService["VideoService.add_audio_overlay"]
```

**Sources:** [pixelle_video/services/frame_processor.py:35-145](), [pixelle_video/services/video.py:25-35]()

---

## ComfyBaseService

`ComfyBaseService` is the abstract base class for any service relying on ComfyUI workflows [pixelle_video/services/comfy_base_service.py:32-32]().

### Workflow Resolution
It provides logic to scan the `workflows/` directory and match requested workflows against available JSON files [pixelle_video/services/comfy_base_service.py:70-125](). It supports two sources:
- **selfhost**: Standard local ComfyUI instance [pixelle_video/services/comfy_base_service.py:80-83]().
- **runninghub**: Cloud-based execution via RunningHub API [pixelle_video/services/comfy_base_service.py:86-91]().

**Sources:** [pixelle_video/services/comfy_base_service.py:48-69](), [pixelle_video/services/comfy_base_service.py:127-164]()

---

# Page: Video Generation Pipelines

# Video Generation Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/pipelines/asset_based.py](pixelle_video/pipelines/asset_based.py)
- [pixelle_video/pipelines/base.py](pixelle_video/pipelines/base.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/prompts/video_generation.py](pixelle_video/prompts/video_generation.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video_analysis.py](pixelle_video/services/video_analysis.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)
- [pixelle_video/utils/content_generators.py](pixelle_video/utils/content_generators.py)
- [templates/1080x1920/asset_default.html](templates/1080x1920/asset_default.html)
- [workflows/runninghub/video_understanding.json](workflows/runninghub/video_understanding.json)
- [workflows/selfhost/analyse_image.json](workflows/selfhost/analyse_image.json)
- [workflows/selfhost/analyse_video.json](workflows/selfhost/analyse_video.json)

</details>



## Purpose and Scope

This document describes the video generation pipeline system in Pixelle-Video, including the base pipeline architecture, the `StandardPipeline` workflow (topic-to-video), and the `AssetBasedPipeline` workflow (user-assets-to-video). The system is built on a modular architecture that separates content generation, visual planning, and asset production.

---

## Pipeline Architecture

### Base Class: LinearVideoPipeline

All video generation pipelines inherit from `LinearVideoPipeline`, which implements the Template Method pattern to enforce a consistent 8-step lifecycle. This pattern allows pipelines to customize individual steps while maintaining a predictable execution flow.

**Lifecycle Steps:**
1. **setup_environment** - Create task directory and initialize context.
2. **generate_content** - Generate or process script/narrations.
3. **determine_title** - Set or generate video title.
4. **plan_visuals** - Generate image/video prompts or plan asset usage.
5. **initialize_storyboard** - Create `Storyboard` and `StoryboardFrame` objects.
6. **produce_assets** - Generate audio, media, render frames, and create segments.
7. **post_production** - Concatenate segments and add BGM.
8. **finalize** - Create result object and persist metadata.

```mermaid
graph TB
    Base["LinearVideoPipeline<br/>(Abstract Base Class)<br/>pixelle_video/pipelines/linear.py"]
    
    Standard["StandardPipeline<br/>pixelle_video/pipelines/standard.py:55"]
    Asset["AssetBasedPipeline<br/>pixelle_video/pipelines/asset_based.py:67"]
    Custom["CustomPipeline<br/>pixelle_video/pipelines/custom.py:39"]
    
    Base -->|"inherits"| Standard
    Base -->|"inherits"| Asset
    Base -->|"inherits"| Custom
    
    Context["PipelineContext<br/>(shared state)<br/>pixelle_video/pipelines/linear.py"]
    
    Standard -.->|"uses"| Context
    Asset -.->|"uses"| Context
    Custom -.->|"uses"| Context
    
    Base -->|"defines lifecycle"| Steps
    
    Steps["8-Step Lifecycle:<br/>1. setup_environment<br/>2. generate_content<br/>3. determine_title<br/>4. plan_visuals<br/>5. initialize_storyboard<br/>6. produce_assets<br/>7. post_production<br/>8. finalize"]
    
    Standard -->|"implements"| Steps
    Asset -->|"implements"| Steps
```

**Sources:** [pixelle_video/pipelines/linear.py:21-21](), [pixelle_video/pipelines/standard.py:55-76](), [pixelle_video/pipelines/asset_based.py:67-72](), [pixelle_video/pipelines/custom.py:39-41]()

### PipelineContext

`PipelineContext` is a shared state object passed through all lifecycle steps. Each pipeline stores temporary data and results in this context to maintain state across the asynchronous workflow [pixelle_video/pipelines/linear.py:21-21]().

**Key Context Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `input_text` | `str` | Original input (topic or script) |
| `params` | `dict` | Pipeline parameters from user |
| `task_id` | `str` | Unique task identifier [pixelle_video/pipelines/standard.py:88-88]() |
| `task_dir` | `Path` | Task output directory [pixelle_video/pipelines/standard.py:89-89]() |
| `title` | `str` | Video title (determined or generated) [pixelle_video/pipelines/standard.py:143-143]() |
| `narrations` | `List[str]` | List of narration texts [pixelle_video/pipelines/standard.py:116-116]() |
| `image_prompts` | `List[str]` | Image generation prompts [pixelle_video/pipelines/standard.py:186-186]() |
| `storyboard` | `Storyboard` | Complete storyboard with frames |
| `final_video_path` | `str` | Path to final video file [pixelle_video/pipelines/standard.py:103-103]() |
| `result` | `VideoGenerationResult` | Final result object |

**Sources:** [pixelle_video/pipelines/linear.py:21-21](), [pixelle_video/pipelines/standard.py:78-106](), [pixelle_video/pipelines/standard.py:108-130]()

### Pipeline Registration

Pipelines are registered in the `PixelleVideoCore` service layer during initialization. Each pipeline is identified by a string key in the `self.pipelines` dictionary [pixelle_video/service.py:99-99]().

```mermaid
graph LR
    Core["PixelleVideoCore<br/>pixelle_video/service.py:41"]
    
    Init["initialize()<br/>service.py:179-215"]
    Registry["self.pipelines = {}<br/>service.py:99"]
    
    Standard["StandardPipeline(self)<br/>service.py:204"]
    Asset["AssetBasedPipeline(self)<br/>service.py:206"]
    Custom["CustomPipeline(self)<br/>service.py:205"]
    
    Core --> Init
    Init --> Registry
    
    Registry -->|"'standard'"| Standard
    Registry -->|"'asset_based'"| Asset
    Registry -->|"'custom'"| Custom
    
    Wrapper["generate_video wrapper<br/>service.py:243-289"]
    Init --> Wrapper
    
    Wrapper -.->|"routes to"| Registry
```

**Sources:** [pixelle_video/service.py:99-102](), [pixelle_video/service.py:202-208]()

---

## StandardPipeline

The `StandardPipeline` is the default workflow for generating videos from a topic or fixed script. It manages the full lifecycle from LLM content generation to final video concatenation [pixelle_video/pipelines/standard.py:16-19]().

### Supported Modes

| Mode | Input | Narration Generation | Use Case |
|------|-------|---------------------|----------|
| `generate` | Topic string | LLM generates N narrations via `generate_narrations_from_topic` | User provides topic, AI creates full content [pixelle_video/pipelines/standard.py:114-123]() |
| `fixed` | Complete script | Split via `split_narration_script` | User provides full script, no rewriting [pixelle_video/pipelines/standard.py:124-128]() |

**Sources:** [pixelle_video/pipelines/standard.py:71-74](), [pixelle_video/pipelines/standard.py:108-130](), [pixelle_video/utils/content_generators.py:95-150]()

### StandardPipeline Workflow Diagram

```mermaid
flowchart TD
    Input["Input: text + params<br/>mode: generate|fixed"]
    
    Setup["1. setup_environment()<br/>standard.py:78-105<br/>Create task_dir + task_id"]
    
    Content{{"2. generate_content()<br/>standard.py:106-130"}}
    
    GenMode["mode=generate:<br/>LLM generates narrations<br/>content_generators.py:95"]
    FixedMode["mode=fixed:<br/>Split script<br/>content_generators.py:209"]
    
    Title["3. determine_title()<br/>standard.py:131-153<br/>generate_title()"]
    
    Visuals{{"4. plan_visuals()<br/>standard.py:154-229"}}
    
    TemplateCheck{"Template Type?<br/>get_template_type()"}
    
    Static["static_*.html:<br/>Skip prompt generation"]
    Media["image_*.html or video_*.html:<br/>Generate prompts<br/>standard.py:186"]
    
    Storyboard["5. initialize_storyboard()<br/>standard.py:231-293"]
    
    Produce["6. produce_assets()<br/>standard.py:295-404<br/>FrameProcessor orchestration"]
    
    PostProd["7. post_production()<br/>standard.py:406-435<br/>VideoService.concat_videos"]
    
    Final["8. finalize()<br/>standard.py:437-461<br/>Persist metadata"]
    
    Input --> Setup
    Setup --> Content
    
    Content --> GenMode
    Content --> FixedMode
    
    GenMode --> Title
    FixedMode --> Title
    
    Title --> Visuals
    Visuals --> TemplateCheck
    
    TemplateCheck -->|"static"| Static
    TemplateCheck -->|"image/video"| Media
    
    Static --> Storyboard
    Media --> Storyboard
    
    Storyboard --> Produce
    Produce --> PostProd
    PostProd --> Final
```

**Sources:** [pixelle_video/pipelines/standard.py:55-461](), [pixelle_video/utils/template_util.py:48-48](), [pixelle_video/utils/content_generators.py:27-47]()

### Template Type Optimization

`StandardPipeline` detects template requirements to skip media generation when using static templates, significantly reducing cost and time [pixelle_video/pipelines/standard.py:163-170]().

- **Static Templates:** Skip image/video prompt generation and ComfyUI calls [pixelle_video/pipelines/standard.py:167-169]().
- **Media Templates:** Trigger `generate_image_prompts` and media production [pixelle_video/pipelines/standard.py:186-193]().

**Sources:** [pixelle_video/pipelines/standard.py:156-172](), [pixelle_video/utils/template_util.py:48-48]()

---

## AssetBasedPipeline

The `AssetBasedPipeline` generates marketing videos from user-provided images or videos rather than AI-generated media [pixelle_video/pipelines/asset_based.py:16-17]().

### Asset Analysis Phase

Before generating content, the pipeline analyzes each uploaded asset to build an `asset_index` containing textual descriptions [pixelle_video/pipelines/asset_based.py:161-170]().

- **Image Analysis:** Uses `ImageAnalysisService` with the `analyse_image` workflow [pixelle_video/pipelines/asset_based.py:207-211]().
- **Video Analysis:** Uses `VideoAnalysisService` with the `analyse_video` workflow [pixelle_video/pipelines/asset_based.py:221-225]().

**Sources:** [pixelle_video/pipelines/asset_based.py:161-276](), [pixelle_video/services/image_analysis.py:28-30](), [pixelle_video/services/video_analysis.py:28-30](), [workflows/selfhost/analyse_image.json:1-10](), [workflows/selfhost/analyse_video.json:1-17]()

### Structured Script Generation

The pipeline uses a specialized LLM prompt to match user assets to a generated script [pixelle_video/pipelines/asset_based.py:299-310](). The LLM returns a structured `VideoScript` object containing `SceneScript` elements [pixelle_video/pipelines/asset_based.py:54-65]().

```mermaid
graph TD
    UserAssets["User Assets<br/>(images/videos)"]
    Analysis["Asset Analysis<br/>(QwenVL Descriptions)"]
    Intent["User Intent<br/>(e.g., 'Promote Sale')"]
    
    LLM["LLM Script Generation<br/>asset_based.py:322-347"]
    
    Script["VideoScript (Pydantic)<br/>asset_based.py:62"]
    
    Scene1["Scene 1:<br/>Asset: img1.jpg<br/>Narrations: [...]"]
    Scene2["Scene 2:<br/>Asset: vid1.mp4<br/>Narrations: [...]"]
    
    UserAssets --> Analysis
    Analysis --> LLM
    Intent --> LLM
    LLM --> Script
    Script --> Scene1
    Script --> Scene2
```

**Sources:** [pixelle_video/pipelines/asset_based.py:54-65](), [pixelle_video/pipelines/asset_based.py:299-389]()

### Multi-Narration Audio Handling

Unlike the `StandardPipeline`, the `AssetBasedPipeline` supports multiple narration sentences per scene. These are generated as separate TTS files and concatenated using `FFmpeg` before being passed to the `FrameProcessor` [pixelle_video/pipelines/asset_based.py:576-635]().

**Sources:** [pixelle_video/pipelines/asset_based.py:576-635](), [pixelle_video/services/video.py:32-32]()

---

## Pipeline Comparison

| Feature | StandardPipeline | AssetBasedPipeline |
|---------|------------------|-------------------|
| **Primary Goal** | Generate video from text topic | Generate video from user media |
| **Media Source** | AI Generated (Stable Diffusion/Video) | User Uploaded Assets |
| **Analysis** | None (Text-to-Image) | Multimodal (Image/Video Understanding) |
| **Scripting** | Single narration per frame | Multiple narrations per scene |
| **Core Class** | `StandardPipeline` [pixelle_video/pipelines/standard.py:55]() | `AssetBasedPipeline` [pixelle_video/pipelines/asset_based.py:67]() |

**Sources:** [pixelle_video/pipelines/standard.py:13-19](), [pixelle_video/pipelines/asset_based.py:13-33]()

---

## Invocation and Routing

Pipelines are invoked through the `PixelleVideoCore.generate_video` method, which acts as a router [pixelle_video/service.py:243-243]().

```mermaid
graph LR
    API["API / Web UI Call<br/>pixelle_video.generate_video()"]
    
    Router["Core Router<br/>service.py:269"]
    
    Standard["StandardPipeline<br/>pipelines['standard']"]
    Asset["AssetBasedPipeline<br/>pipelines['asset_based']"]
    
    API --> Router
    Router -->|pipeline='standard'| Standard
    Router -->|pipeline='asset_based'| Asset
```

**Sources:** [pixelle_video/service.py:243-289](), [pixelle_video/service.py:98-102]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/models/media.py](pixelle_video/models/media.py)
- [pixelle_video/models/progress.py](pixelle_video/models/progress.py)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)

</details>



This page documents the core data models used throughout Pixelle-Video. These models define the structure of video generation configurations, intermediate processing states, and final outputs. Understanding these models is essential for working with the video generation pipeline.

For information about configuration parameters (distinct from runtime data models), see [Configuration Schema](). For API request/response schemas, see [REST API Reference]().

---

## Overview

Pixelle-Video uses **dataclass-based models** (from Python's `dataclasses` module) for storyboard-related structures and **Pydantic models** (from `pydantic` library) for service outputs and API schemas. The core models fall into three categories:

1. **Storyboard Models**: Define the structure and configuration of video generation pipelines.
2. **Media Models**: Represent outputs from media generation services.
3. **Progress Models**: Track real-time progress during video generation.

All models are primarily located in the `pixelle_video/models/` directory.

**Sources**: [pixelle_video/models/storyboard.py:1-144](), [pixelle_video/models/media.py:1-62](), [pixelle_video/models/progress.py:1-64]()

---

## Model Hierarchy

The following diagram bridges the Natural Language concepts to the Code Entity space by mapping system components to specific Pydantic and Dataclass entities.

**Diagram: System Concepts to Code Entities**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Intent / Topic"]
        VideoPlan["Video Plan / Script"]
        GenerationState["Generation State"]
        FinalOutput["Final Video File"]
    end

    subgraph "Code Entity Space"
        direction TB
        InputConfig["StoryboardConfig"]
        Metadata["ContentMetadata"]
        Frame["StoryboardFrame"]
        Container["Storyboard"]
        Result["VideoGenerationResult"]
        MediaObj["MediaResult"]
    end

    UserIntent -->|"configured by"| InputConfig
    UserIntent -->|"described by"| Metadata
    VideoPlan -->|"realized as list of"| Frame
    GenerationState -->|"managed by"| Container
    FinalOutput -->|"returned as"| Result
    
    Container -->|"references"| InputConfig
    Container -->|"contains"| Frame
    Frame -->|"links to"| MediaObj
    Result -->|"wraps"| Container
```
**Sources**: [pixelle_video/models/storyboard.py:22-143](), [pixelle_video/models/media.py:21-61]()

---

## Storyboard Models

The storyboard models form the core data structures for video generation pipelines. They track configuration, execution state, and outputs throughout the generation process.

### StoryboardConfig

`StoryboardConfig` defines all configuration parameters for video generation. It is passed to pipeline methods and controls every aspect of the generation process, from TTS mode to template selection.

**Location**: [pixelle_video/models/storyboard.py:23-55]()

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `media_width` | `int` | **required** | Width of generated media (image/video) in pixels. |
| `media_height` | `int` | **required** | Height of generated media (image/video) in pixels. |
| `task_id` | `Optional[str]` | `None` | Unique task identifier for file isolation. |
| `n_storyboard` | `int` | `5` | Number of frames in the storyboard. |
| `min_narration_words` | `int` | `5` | Minimum word count for narration text per frame. |
| `max_narration_words` | `int` | `20` | Maximum word count for narration text per frame. |
| `video_fps` | `int` | `30` | Frame rate for final video output. |
| `tts_inference_mode` | `str` | `"local"` | TTS mode: `"local"` (Edge TTS) or `"comfyui"` (workflow). |
| `voice_id` | `Optional[str]` | `None` | Voice ID for Edge TTS or workflow-specific ID. |
| `tts_workflow` | `Optional[str]` | `None` | Filename of the TTS workflow (for ComfyUI mode). |
| `tts_speed` | `Optional[float]` | `None` | Speech speed multiplier (0.5-2.0). |
| `ref_audio` | `Optional[str]` | `None` | Reference audio path for voice cloning. |
| `media_workflow` | `Optional[str]` | `None` | Media generation workflow filename. |
| `frame_template` | `str` | `"1080x1920/default.html"` | Path to the HTML template used for composition. |
| `template_params` | `Optional[Dict]` | `None` | Custom template parameters (e.g., colors). |

**Sources**: [pixelle_video/models/storyboard.py:23-55]()

---

### StoryboardFrame

`StoryboardFrame` represents a single scene. It tracks both the planned content and the physical paths to generated resources.

**Location**: [pixelle_video/models/storyboard.py:58-79]()

| Field | Type | Description |
|-------|------|-------------|
| `index` | `int` | Zero-based frame index. |
| `narration` | `str` | The spoken text for this frame. |
| `image_prompt` | `str` | Prompt used for media generation (can be None for static frames). |
| `audio_path` | `Optional[str]` | Path to the generated narration audio file. |
| `media_type` | `Optional[str]` | `"image"`, `"video"`, or `None`. |
| `image_path` | `Optional[str]` | Path to raw generated image. |
| `video_path` | `Optional[str]` | Path to raw generated video (before composition). |
| `composed_image_path` | `Optional[str]` | Path to the HTML-rendered frame with overlays. |
| `video_segment_path` | `Optional[str]` | Path to the final video segment for this frame. |
| `duration` | `float` | Duration in seconds (usually synced to TTS length). |

**Frame Processing Logic**
The `FrameProcessor` orchestrates the population of these fields in a specific order:
1. **TTS**: `_step_generate_audio` fills `audio_path` and `duration` [pixelle_video/services/frame_processor.py:151-195]().
2. **Media**: `_step_generate_media` fills `image_path` or `video_path` [pixelle_video/services/frame_processor.py:197-266]().
3. **Compose**: `_step_compose_frame` fills `composed_image_path` [pixelle_video/services/frame_processor.py:268-334]().
4. **Segment**: `_step_create_video_segment` fills `video_segment_path` [pixelle_video/services/frame_processor.py:336-396]().

**Sources**: [pixelle_video/models/storyboard.py:58-79](), [pixelle_video/services/frame_processor.py:44-149]()

---

### Storyboard

`Storyboard` is the top-level container for a video project.

**Location**: [pixelle_video/models/storyboard.py:94-133]()

| Field/Property | Type | Description |
|----------------|------|-------------|
| `title` | `str` | Video title. |
| `config` | `StoryboardConfig` | The configuration used for this storyboard. |
| `frames` | `List[StoryboardFrame]` | The collection of frames. |
| `final_video_path` | `Optional[str]` | Path to the final concatenated MP4. |
| `is_completed` | `bool` | Property: returns True if all frames have `video_segment_path`. |
| `progress` | `float` | Property: completion ratio (0.0 to 1.0). |

**Sources**: [pixelle_video/models/storyboard.py:94-133]()

---

## Media and Progress Models

### MediaResult (Pydantic)
This model represents the raw output from a ComfyUI workflow execution.

**Location**: [pixelle_video/models/media.py:21-61]()

*   `media_type`: Literal `"image"` or `"video"`.
*   `url`: The location of the generated file.
*   `duration`: Optional float for video length.

**Sources**: [pixelle_video/models/media.py:21-61]()

### ProgressEvent (Dataclass)
Used to send updates from the core services to the UI layer.

**Location**: [pixelle_video/models/progress.py:24-64]()

*   `event_type`: String ID (e.g., `"frame_step"`, `"generating_narrations"`).
*   `progress`: Float between 0.0 and 1.0.
*   `frame_current` / `frame_total`: Optional context for batch operations.
*   `action`: Specific sub-step (e.g., `"audio"`, `"image"`, `"compose"`, `"video"`).

**Sources**: [pixelle_video/models/progress.py:24-64]()

---

## Persistence and Data Flow

The `PersistenceService` handles the serialization of these models to the filesystem.

**Diagram: Data Persistence Flow**
```mermaid
graph LR
    subgraph "Memory"
        SObj["Storyboard Object"]
        ConfigObj["StoryboardConfig"]
    end

    subgraph "Filesystem (Task Directory)"
        MetaFile["metadata.json"]
        StoryFile["storyboard.json"]
    end

    SObj -->|"PersistenceService.save_storyboard"| StoryFile
    ConfigObj -->|"PersistenceService.save_task_metadata"| MetaFile
    
    StoryFile -->|"PersistenceService.load_storyboard"| SObj
    MetaFile -->|"PersistenceService.load_task_metadata"| ConfigObj
```

The task directory structure is organized as follows:
*   `metadata.json`: Stores task status, input parameters, and config [pixelle_video/services/persistence.py:35]().
*   `storyboard.json`: Stores the full `Storyboard` state including frame paths [pixelle_video/services/persistence.py:36]().
*   `frames/`: Directory containing all intermediate `.mp3`, `.png`, and `.mp4` segments [pixelle_video/services/persistence.py:38-41]().

**Sources**: [pixelle_video/services/persistence.py:28-136](), [pixelle_video/services/persistence.py:200-220]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app.py](api/app.py)
- [api/routers/__init__.py](api/routers/__init__.py)
- [api/routers/files.py](api/routers/files.py)
- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/resources.py](api/schemas/resources.py)
- [api/schemas/tts.py](api/schemas/tts.py)
- [api/schemas/video.py](api/schemas/video.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [web/app.py](web/app.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Pixelle-Video's three user-facing interfaces: the Streamlit Web UI, FastAPI REST API, and CLI tools. Each interface provides access to the same core video generation capabilities through different interaction patterns optimized for different use cases.

For detailed information about the underlying pipeline architecture, see [Video Generation Pipelines](#3.3). For API endpoint reference documentation, see [REST API Reference](#8.2). For configuration details, see [Configuration Management](#5.1).

---

## Interface Architecture Overview

Pixelle-Video provides three distinct interfaces that all converge on the `PixelleVideoCore` orchestration layer:

### Interface Overview Diagram

```mermaid
graph TB
    subgraph "User Access Points"
        Browser["Web Browser<br/>http://localhost:8501"]
        HTTPClient["HTTP Client<br/>curl, Postman, SDK"]
        Terminal["Terminal<br/>Command Line"]
    end
    
    subgraph "Interface Layer"
        WebUI["Streamlit Web UI<br/>web/app.py<br/>Multi-page app"]
        FastAPI["FastAPI REST API<br/>api/app.py<br/>OpenAPI docs"]
        CLI["CLI Tools<br/>pixelle-video/pvideo"]
    end
    
    subgraph "Request Processing"
        WebState["st.session_state<br/>Per-session PixelleVideoCore<br/>Config hot-reload"]
        APIRouters["API Routers<br/>health, llm, tts, image<br/>video, tasks, resources"]
        CLIParser["Argument Parser<br/>Pipeline selection"]
    end
    
    subgraph "Core Orchestration"
        CoreWeb["PixelleVideoCore<br/>Per-session instance"]
        CoreAPI["PixelleVideoCore<br/>Singleton instance"]
        CoreCLI["PixelleVideoCore<br/>Per-command instance"]
    end
    
    subgraph "Shared Services"
        ComfyKit["ComfyKit<br/>Shared instance"]
        LLMService["LLMService"]
        TTSService["TTSService"]
        MediaService["MediaService"]
    end
    
    Browser --> WebUI
    HTTPClient --> FastAPI
    Terminal --> CLI
    
    WebUI --> WebState
    FastAPI --> APIRouters
    CLI --> CLIParser
    
    WebState --> CoreWeb
    APIRouters --> CoreAPI
    CLIParser --> CoreCLI
    
    CoreWeb --> ComfyKit
    CoreAPI --> ComfyKit
    CoreCLI --> ComfyKit
    
    CoreWeb --> LLMService
    CoreWeb --> TTSService
    CoreWeb --> MediaService
    
    CoreAPI --> LLMService
    CoreAPI --> TTSService
    CoreAPI --> MediaService
    
    CoreCLI --> LLMService
    CoreCLI --> TTSService
    CoreCLI --> MediaService
```

**Sources:** [web/app.py:1-63](), [api/app.py:1-191]()

### Interface Characteristics

| Feature | Web UI | REST API | CLI |
|---------|--------|----------|-----|
| **Entry Point** | `web/app.py` | `api/app.py` | `pixelle-video/pvideo` |
| **Framework** | Streamlit | FastAPI | argparse |
| **Port** | 8501 | 8000 | N/A |
| **Core Instance** | Per-session | Singleton | Per-command |
| **Use Case** | Interactive creation | Integration/automation | Scripting/batch |
| **Authentication** | None | Optional | None |
| **Progress Updates** | Reactive components | SSE/Polling | stdout |
| **Documentation** | Built-in UI | OpenAPI/Swagger | `--help` |

**Sources:** [web/app.py:32-37](), [api/app.py:82-109]()

---

## Web UI (Streamlit)

The Streamlit Web UI provides an interactive, visual interface for video generation with real-time configuration and preview capabilities. For comprehensive details, see [Web UI](#4.1).

### Web UI Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        AppPy["web/app.py<br/>st.set_page_config()"]
    end
    
    subgraph "Navigation System"
        StNav["st.navigation()<br/>Multi-page app"]
        HomePage["pages/1_🎬_Home.py<br/>Default page"]
        HistoryPage["pages/2_📚_History.py<br/>Task history"]
    end
    
    subgraph "Session Management"
        SessionState["st.session_state<br/>Per-user state"]
        Language["language<br/>i18n selection"]
        ConfigCache["config_cache<br/>Hot-reload detection"]
        CoreInstance["pixelle_video_core<br/>Lazy-initialized"]
    end
    
    subgraph "Home Page Components"
        PipelineSelector["Pipeline Selector<br/>quick_create/custom_media"]
        ConfigSidebar["Configuration Sidebar<br/>LLM, ComfyUI, TTS"]
        InputArea["Input Area<br/>Topic/Script/Assets"]
        GenerateBtn["Generate Button<br/>Triggers pipeline"]
        ProgressUI["Progress Display<br/>Real-time updates"]
        VideoPreview["Video Preview<br/>Player + metadata"]
    end
    
    subgraph "History Page Components"
        TaskFilter["Filter Controls<br/>Status, sort, pagination"]
        TaskCards["Task Cards<br/>Grid view"]
        TaskDetail["Detail Modal<br/>Storyboard view"]
        Actions["Actions<br/>Download, duplicate, delete"]
    end
    
    subgraph "I18n System"
        LocaleFiles["i18n/locales/<br/>en_US.json, zh_CN.json"]
        Translator["Translation Helper<br/>Key lookup"]
    end
    
    AppPy --> StNav
    StNav --> HomePage
    StNav --> HistoryPage
    
    HomePage --> SessionState
    HistoryPage --> SessionState
    
    SessionState --> Language
    SessionState --> ConfigCache
    SessionState --> CoreInstance
    
    HomePage --> PipelineSelector
    HomePage --> ConfigSidebar
    HomePage --> InputArea
    HomePage --> GenerateBtn
    HomePage --> ProgressUI
    HomePage --> VideoPreview
    
    HistoryPage --> TaskFilter
    HistoryPage --> TaskCards
    HistoryPage --> TaskDetail
    HistoryPage --> Actions
    
    Language --> LocaleFiles
    LocaleFiles --> Translator
    Translator --> HomePage
    Translator --> HistoryPage
```

**Sources:** [web/app.py:40-59](), [web/i18n/locales/en_US.json:1-388](), [web/i18n/locales/zh_CN.json:1-388]()

### Key Features

#### Multi-Page Navigation

The Web UI uses Streamlit's `st.navigation()` to define multiple pages:

- **Home Page** (`1_🎬_Home.py`): Primary video generation interface
- **History Page** (`2_📚_History.py`): Task browsing and management

```python
# web/app.py:43-57
home_page = st.Page(
    "pages/1_🎬_Home.py",
    title="Home",
    icon="🎬",
    default=True
)

history_page = st.Page(
    "pages/2_📚_History.py",
    title="History",
    icon="📚"
)

pg = st.navigation([home_page, history_page])
pg.run()
```

**Sources:** [web/app.py:43-57]()

#### Pipeline Selection

The Web UI supports two video generation modes, configurable via the UI.
For details on these pipelines, see [Video Generation Pipelines](#3.3).

Translation keys show the UI labels:
- `pipeline.quick_create.name`: "Quick Create" [web/i18n/locales/en_US.json:343]()
- `pipeline.quick_create.description`: "Input an idea, AI completes the entire video for you" [web/i18n/locales/en_US.json:344]()
- `pipeline.custom_media.name`: "Custom Media" [web/i18n/locales/en_US.json:345]()
- `pipeline.custom_media.description`: "Use your own photos/videos, AI adds narration and voiceover" [web/i18n/locales/en_US.json:346]()

**Sources:** [web/i18n/locales/en_US.json:343-346]()

#### Configuration Interface

The Web UI provides interactive configuration for various aspects of video generation. For details, see [Web UI](#4.1).

| Section | Translation Keys | Purpose |
|---------|-----------------|---------|
| **LLM Settings** | `settings.llm.*` | API key, base URL, model selection |
| **ComfyUI** | `settings.comfyui.*` | Local/cloud service configuration |
| **TTS** | `tts.*` | Voice selection, workflow, speed, mode |
| **Media Generation** | `style.*`, `image.*`, `video.*` | Workflow selection, prompt prefix |
| **Template** | `template.*` | Size, type (static/image/video) |
| **BGM** | `bgm.*` | Background music selection, volume |

**Sources:** [web/i18n/locales/en_US.json:173-239]()

#### Batch Generation Mode

The Web UI includes a batch generation feature for creating multiple videos. For details, see [Web UI](#4.1).

```
batch.mode_label: "🔢 Batch Generation Mode"
batch.topics_label: "Batch Topics (one per line)"
batch.generate_button: "🚀 Batch Generate {count} Videos"
```

**Sources:** [web/i18n/locales/en_US.json:300-343]()

#### Internationalization (i18n)

The Web UI supports multiple languages through JSON locale files.

**Locale File Structure:**
```json
{
  "language_name": "English",
  "t": {
    "app.title": "⚡ Pixelle-Video - AI Auto Short Video Engine",
    "section.content_input": "📝 Video Script",
    "btn.generate": "🎬 Generate Video",
    ...
  }
}
```

Supported languages:
- `en_US.json`: English [web/i18n/locales/en_US.json:1-10]()
- `zh_CN.json`: Simplified Chinese [web/i18n/locales/zh_CN.json:1-10]()

**Sources:** [web/i18n/locales/en_US.json:1-10](), [web/i18n/locales/zh_CN.json:1-10]()

#### Session State Management

The Web UI uses `st.session_state` for:

1. **Language selection**: User-selected language persisted across navigation
2. **Configuration cache**: Tracks config file modifications for hot-reload
3. **PixelleVideoCore instance**: Lazy-initialized per-session core with service sharing
4. **Form state**: Preserves user inputs during navigation

**Sources:** [web/app.py:1-63]()

#### Progress Updates

The Web UI displays real-time progress using Streamlit's reactive components.

```
progress.generating_title: "Generating title..."
progress.generating_narrations: "Generating narrations..."
progress.frame_step: "Frame {current}/{total} - Step {step}/4: {action}"
progress.step_audio: "Generating audio"
progress.step_image: "Generating image"
progress.step_compose: "Composing frame"
progress.concatenating: "Concatenating video..."
```

**Sources:** [web/i18n/locales/en_US.json:145-161]()

### History Management

The History page provides comprehensive task browsing. For details, see [Web UI](#4.1).

**Sources:** [web/i18n/locales/en_US.json:243-299]()

---

## REST API (FastAPI)

The REST API provides programmatic access to all video generation capabilities through OpenAPI-compliant HTTP endpoints. For comprehensive details, see [REST API](#4.2).

### API Architecture

```mermaid
graph TB
    subgraph "FastAPI Application"
        AppModule["api/app.py<br/>FastAPI() instance"]
        Lifespan["lifespan()<br/>Startup/shutdown"]
        CORSMiddleware["CORSMiddleware<br/>Cross-origin support"]
    end
    
    subgraph "Router Modules"
        HealthRouter["api/routers/health.py<br/>GET /health"]
        LLMRouter["api/routers/llm.py<br/>/api/llm/*"]
        TTSRouter["api/routers/tts.py<br/>/api/tts/*"]
        ImageRouter["api/routers/image.py<br/>/api/image/*"]
        ContentRouter["api/routers/content.py<br/>/api/content/*"]
        VideoRouter["api/routers/video.py<br/>/api/video/*"]
        TasksRouter["api/routers/tasks.py<br/>/api/tasks/*"]
        FilesRouter["api/routers/files.py<br/>/api/files/*"]
        ResourcesRouter["api/routers/resources.py<br/>/api/resources/*"]
        FrameRouter["api/routers/frame.py<br/>/api/frame/*"]
    end
    
    subgraph "Dependencies"
        PixelleVideoDep["get_pixelle_video()<br/>Singleton core"]
        TaskManager["task_manager<br/>Background task queue"]
    end
    
    subgraph "Schema Modules"
        TTSSchemas["api/schemas/tts.py<br/>Request/Response models"]
        FrameSchemas["api/schemas/frame.py<br/>FrameRenderRequest"]
        ResourceSchemas["api/schemas/resources.py<br/>WorkflowInfo, TemplateInfo"]
    end
    
    AppModule --> Lifespan
    AppModule --> CORSMiddleware
    
    AppModule --> HealthRouter
    AppModule --> LLMRouter
    AppModule --> TTSRouter
    AppModule --> ImageRouter
    AppModule --> ContentRouter
    AppModule --> VideoRouter
    AppModule --> TasksRouter
    AppModule --> FilesRouter
    AppModule --> ResourcesRouter
    AppModule --> FrameRouter
    
    LLMRouter --> PixelleVideoDep
    TTSRouter --> PixelleVideoDep
    ImageRouter --> PixelleVideoDep
    ContentRouter --> PixelleVideoDep
    VideoRouter --> PixelleVideoDep
    
    TasksRouter --> TaskManager
    VideoRouter --> TaskManager
    
    TTSRouter --> TTSSchemas
    FrameRouter --> FrameSchemas
    ResourcesRouter --> ResourceSchemas
```

**Sources:** [api/app.py:1-191](), [api/routers/__init__.py:1-40]()

### Endpoint Categories

#### 1. Health Check

**Endpoint:** `GET /health`

No prefix, provides system status information.

**Sources:** [api/app.py:124](), [api/routers/__init__.py:17]()

#### 2. LLM Service

**Prefix:** `/api/llm`

Endpoints for large language model operations:
- Content generation
- Title generation
- Prompt generation

**Sources:** [api/app.py:127](), [api/routers/__init__.py:18]()

#### 3. TTS Service

**Prefix:** `/api/tts`

Text-to-speech synthesis endpoints.

**Example Request Schema:**
```json
{
  "text": "Hello, welcome to Pixelle-Video!",
  "workflow": "runninghub/tts_edge.json",
  "ref_audio": null
}
```
**Sources:** [api/schemas/tts.py:21-45]()

**Example Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "audio_path": "output/abc123/audio_0.wav",
  "duration": 3.5
}
```
**Sources:** [api/schemas/tts.py:48-53]()

**Sources:** [api/app.py:128](), [api/schemas/tts.py:21-53]()

#### 4. Image Service

**Prefix:** `/api/image`

AI image generation endpoints using ComfyUI workflows.

**Sources:** [api/app.py:129](), [api/routers/__init__.py:20]()

#### 5. Content Service

**Prefix:** `/api/content`

Automated content generation:
- Narration generation from topics
- Script splitting
- Image prompt generation

**Sources:** [api/app.py:130](), [api/routers/__init__.py:21]()

#### 6. Video Service

**Prefix:** `/api/video`

End-to-end video generation with two modes:

**Synchronous Mode:** `/api/video/generate/sync`
- For small videos (< 30s)
- Blocks until completion
- Returns video result immediately

**Asynchronous Mode:** `/api/video/generate/async`
- For large videos
- Returns task ID immediately
- Poll `/api/tasks/{task_id}` for status

The request body for both synchronous and asynchronous video generation is defined by the `VideoGenerateRequest` schema [api/schemas/video.py:21-85]().

**Sources:** [api/app.py:95-102](), [api/app.py:131](), [api/schemas/video.py:21-85]()

#### 7. Tasks Service

**Prefix:** `/api/tasks`

Background task management:
- Task status queries
- Task listing/filtering
- Task cancellation
- History retrieval

**Sources:** [api/app.py:132](), [api/routers/__init__.py:23]()

#### 8. Files Service

**Prefix:** `/api/files`

File serving for generated content and resources.

**Allowed Directories:**
- `output/` - Generated videos, images, audio
- `workflows/` - ComfyUI workflow JSON files
- `templates/` - HTML templates
- `bgm/` - Background music
- `data/bgm/` - Custom background music
- `data/templates/` - Custom templates
- `resources/` - Other resources

**Example Endpoint:** `GET /api/files/output/abc123/final.mp4`

**Sources:** [api/routers/files.py:27-128]()

#### 9. Resources Service

**Prefix:** `/api/resources`

Resource discovery endpoints:

| Endpoint | Purpose | Response Model |
|----------|---------|----------------|
| `GET /resources/workflows/tts` | List TTS workflows | `WorkflowListResponse` |
| `GET /resources/workflows/media` | List image/video workflows | `WorkflowListResponse` |
| `GET /resources/templates` | List HTML templates | `TemplateListResponse` |
| `GET /resources/bgm` | List background music | `BGMListResponse` |

**WorkflowInfo Schema:**
```python
class WorkflowInfo(BaseModel):
    name: str              # Filename
    display_name: str      # With source info
    source: str            # "runninghub" or "selfhost"
    path: str              # Full path
    key: str               # source/name
    workflow_id: Optional[str]  # RunningHub ID
```
**Sources:** [api/schemas/resources.py:21-30]()

**TemplateInfo Schema:**
```python
class TemplateInfo(BaseModel):
    name: str              # Filename
    display_name: str
    size: str              # "1080x1920"
    width: int
    height: int
    orientation: str       # "portrait"/"landscape"/"square"
    path: str              # "1080x1920/default.html"
    key: str
```
**Sources:** [api/schemas/resources.py:43-53]()

**Sources:** [api/routers/resources.py:38-269](), [api/schemas/resources.py:21-69]()

#### 10. Frame Service

**Prefix:** `/api/frame`

Template preview and frame rendering.

**Endpoint:** `POST /api/frame/render`

**Request Schema:**
```python
class FrameRenderRequest(BaseModel):
    template: str              # "1080x1920/default.html"
    title: Optional[str]
    text: str
    image: Optional[str]       # Path or URL
```
**Sources:** [api/schemas/frame.py:21-39]()

**Response Schema:**
```python
class FrameRenderResponse(BaseModel):
    success: bool = True
    message: str = "Success"
    frame_path: str            # Generated PNG path
    width: int
    height: int
```
**Sources:** [api/schemas/frame.py:42-49]()

**Implementation Flow:**
1. Resolve template path using `resolve_template_path()` [pixelle_video/utils/template_util.py:163]()
2. Parse template size using `parse_template_size()` [pixelle_video/utils/template_util.py:33]()
3. Create `HTMLFrameGenerator` instance [pixelle_video/services/frame_html.py:28]()
4. Call `generate_frame()` with parameters [pixelle_video/services/frame_html.py:100]()
5. Return generated frame path and dimensions

**Sources:** [api/routers/frame.py:28-84](), [api/schemas/frame.py:21-49]()

### API Configuration

The API uses `api/config.py` for configuration:

```python
class APIConfig:
    api_prefix: str = "/api"
    docs_url: str = "/docs"
    redoc_url: str = "/redoc"
    openapi_url: str = "/openapi.json"
    cors_enabled: bool = True
    cors_origins: List[str] = ["*"]
```

**Sources:** [api/app.py:41]()

### Lifecycle Management

The API uses FastAPI's `lifespan` context manager for startup/shutdown:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting Pixelle-Video API...")
    await task_manager.start()
    logger.info("✅ Pixelle-Video API started successfully\n")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Pixelle-Video API...")
    await task_manager.stop()
    await shutdown_pixelle_video()
    logger.info("✅ Pixelle-Video API shutdown complete")
```

**Sources:** [api/app.py:60-78]()

### CORS Support

The API includes CORS middleware for cross-origin requests:

```python
if api_config.cors_enabled:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=api_config.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
```

**Sources:** [api/app.py:112-120]()

### OpenAPI Documentation

The API provides interactive documentation at:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`
- **OpenAPI JSON:** `http://localhost:8000/openapi.json`

**Sources:** [api/app.py:105-107](), [api/app.py:172-179]()

---

## CLI Tools

The CLI provides command-line access to video generation pipelines for scripting and automation. For comprehensive details, see [CLI Tools](#4.3).

### CLI Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        PVideo["pixelle-video/pvideo<br/>Command dispatcher"]
    end
    
    subgraph "Command Parser"
        ArgParser["argparse.ArgumentParser<br/>Command-line parsing"]
        Subparsers["Subparsers<br/>Pipeline selection"]
    end
    
    subgraph "Pipeline Commands"
        Standard["standard<br/>Topic/script to video"]
        AssetBased["asset-based<br/>User media to video"]
        Custom["custom<br/>Advanced workflows"]
    end
    
    subgraph "Core Integration"
        CoreInstance["PixelleVideoCore()<br/>Per-command instance"]
        PipelineRegistry["PipelineRegistry<br/>Pipeline lookup"]
    end
    
    subgraph "Output"
        Stdout["stdout<br/>Progress updates"]
        VideoFile["Video file<br/>output/task_id/final.mp4"]
    end
    
    PVideo --> ArgParser
    ArgParser --> Subparsers
    
    Subparsers --> Standard
    Subparsers --> AssetBased
    Subparsers --> Custom
    
    Standard --> CoreInstance
    AssetBased --> CoreInstance
    Custom --> CoreInstance
    
    CoreInstance --> PipelineRegistry
    
    Standard --> Stdout
    Standard --> VideoFile
    
    AssetBased --> Stdout
    AssetBased --> VideoFile
```

### CLI Features

1. **Direct pipeline execution**: No server required
2. **Scripting support**: Exit codes and stdout parsing
3. **Configuration override**: Command-line arguments override config.yaml
4. **Progress to stdout**: Real-time progress updates printed to console
5. **Batch processing**: Loop over multiple inputs in shell scripts

---

## Interface Comparison and Use Cases

### When to Use Each Interface

#### Web UI
**Best for:**
- Interactive video creation
- Experimenting with templates and workflows
- Previewing configurations before generation
- Browsing and managing video history
- Non-technical users

**Advantages:**
- Visual feedback
- Real-time configuration validation
- No coding required
- Built-in preview and playback

**Limitations:**
- Requires browser
- Single-user sessions
- Manual operation

**Sources:** [web/app.py:1-63]()

#### REST API
**Best for:**
- Application integration
- Automated workflows
- Multi-user systems
- Remote video generation
- Custom UI development

**Advantages:**
- Language-agnostic
- Asynchronous task support
- Scalable (singleton core)
- Standard HTTP/JSON
- OpenAPI documentation

**Limitations:**
- Requires API client
- Network overhead
- No built-in UI

**Sources:** [api/app.py:1-191]()

#### CLI
**Best for:**
- Shell scripting
- Batch processing
- CI/CD pipelines
- Server-side automation
- Quick one-off generations

**Advantages:**
- No server required
- Scriptable
- Direct execution
- Standard streams (stdin/stdout)

**Limitations:**
- No interactive features
- Limited progress visibility
- No UI

### Feature Matrix

| Feature | Web UI | REST API | CLI |
|---------|--------|----------|-----|
| **Interactive Configuration** | ✅ | ❌ | ❌ |
| **Template Preview** | ✅ | ✅ (via `/api/frame/render`) | ❌ |
| **Workflow Discovery** | ✅ | ✅ (via `/api/resources/*`) | ❌ |
| **History Browsing** | ✅ | ✅ (via `/api/tasks/*`) | ❌ |
| **Batch Generation** | ✅ | ✅ (via async endpoints) | ✅ (shell loops) |
| **Real-time Progress** | ✅ | ⚠️ (polling/SSE) | ⚠️ (stdout) |
| **Video Preview** | ✅ | ❌ (download only) | ❌ |
| **Multi-language UI** | ✅ | ❌ | ❌ |
| **Programmatic Access** | ❌ | ✅ | ✅ |
| **Remote Access** | ✅ | ✅ | ❌ |
| **Authentication** | ❌ | Optional | ❌ |
| **API Documentation** | Built-in UI | OpenAPI/Swagger | `--help` |

**Sources:** [web/app.py:1-63](), [api/app.py:1-191]()

---

## Starting the Interfaces

### Web UI

**Windows:**
```batch
start_web.bat
```

**Linux/macOS:**
```bash
./start_web.sh
```

**Manual:**
```bash
uv run streamlit run web/app.py
```

The Web UI will be available at `http://localhost:8501`.

**Sources:** [web/app.py:1-63]()

### REST API

**Start command:**
```bash
uv run python api/app.py
```

**With custom settings:**
```bash
uv run python api/app.py --host 0.0.0.0 --port 8080 --reload
```

**Command-line arguments:**
- `--host`: Host to bind to (default: `0.0.0.0`)
- `--port`: Port to bind to (default: `8000`)
- `--reload`: Enable auto-reload for development

The API will be available at `http://localhost:8000`.

**Sources:** [api/app.py:160-190]()

### CLI

**Usage:**
```bash
pixelle-video standard --topic "How to build passive income" --n-scenes 5
pixelle-video asset-based --assets image1.jpg image2.jpg --intent "Promote product"
```

---

## Data Flow Across Interfaces

### Request Processing Flow

```mermaid
graph LR
    subgraph "User Input"
        WebForm["Web Form<br/>Streamlit widgets"]
        HTTPRequest["HTTP Request<br/>JSON payload"]
        CLIArgs["CLI Arguments<br/>argparse"]
    end
    
    subgraph "Interface Layer"
        WebHandler["Web Handler<br/>Button callback"]
        APIHandler["API Handler<br/>FastAPI route"]
        CLIHandler["CLI Handler<br/>Command function"]
    end
    
    subgraph "Core Processing"
        Core["PixelleVideoCore<br/>Unified orchestration"]
        Pipeline["VideoPipeline<br/>StandardPipeline/AssetBasedPipeline"]
    end
    
    subgraph "Output Generation"
        TaskDir["Task Directory<br/>output/task_id/"]
        FinalVideo["final.mp4"]
        Metadata["metadata.json"]
    end
    
    subgraph "Response Delivery"
        WebUI["Streamlit UI<br/>Video player + info"]
        APIResponse["JSON Response<br/>VideoGenerationResult"]
        CLIOutput["stdout<br/>File path"]
    end
    
    WebForm --> WebHandler
    HTTPRequest --> APIHandler
    CLIArgs --> CLIHandler
    
    WebHandler --> Core
    APIHandler --> Core
    CLIHandler --> Core
    
    Core --> Pipeline
    Pipeline --> TaskDir
    
    TaskDir --> FinalVideo
    TaskDir --> Metadata
    
    FinalVideo --> WebUI
    FinalVideo --> APIResponse
    FinalVideo --> CLIOutput
```

**Sources:** [web/app.py:1-63](), [api/app.py:1-191]()

### Progress Update Flow

```mermaid
graph LR
    subgraph "Pipeline Execution"
        Pipeline["StandardPipeline<br/>execute()"]
        ProgressCallback["progress_callback()<br/>ProgressEvent"]
    end
    
    subgraph "Interface Handlers"
        WebProgress["Web UI Handler<br/>st.progress() + st.status()"]
        APIProgress["API Handler<br/>task_manager.update()"]
        CLIProgress["CLI Handler<br/>print() to stdout"]
    end
    
    subgraph "User Display"
        Browser["Browser Display<br/>Progress bar + status"]
        PollingClient["API Client<br/>GET /api/tasks/id"]
        Terminal["Terminal Output<br/>Text stream"]
    end
    
    Pipeline --> ProgressCallback
    
    ProgressCallback --> WebProgress
    ProgressCallback --> APIProgress
    ProgressCallback --> CLIProgress
    
    WebProgress --> Browser
    APIProgress --> PollingClient
    CLIProgress --> Terminal
```

---

## Summary

Pixelle-Video provides three complementary interfaces optimized for different use cases:

1. **Web UI**: Interactive, visual interface for content creators
2. **REST API**: Programmatic access for integrations and automation
3. **CLI**: Direct execution for scripting and batch processing

All interfaces share the same core architecture and capabilities, ensuring consistent behavior while optimizing for their specific interaction patterns. The choice of interface depends on the user's technical expertise, integration requirements, and workflow preferences.

For detailed API endpoint documentation, see [REST API Reference](#8.2). For deployment instructions, see [Deployment](#6).

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/linear.py](pixelle_video/pipelines/linear.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [pixelle_video/utils/tts_util.py](pixelle_video/utils/tts_util.py)
- [templates/1080x1920/static_default.html](templates/1080x1920/static_default.html)
- [web/__init__.py](web/__init__.py)
- [web/app.py](web/app.py)
- [web/components/__init__.py](web/components/__init__.py)
- [web/components/content_input.py](web/components/content_input.py)
- [web/components/digital_tts_config.py](web/components/digital_tts_config.py)
- [web/components/faq.py](web/components/faq.py)
- [web/components/header.py](web/components/header.py)
- [web/components/output_preview.py](web/components/output_preview.py)
- [web/components/style_config.py](web/components/style_config.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)
- [web/pages/__init__.py](web/pages/__init__.py)
- [web/pipelines/__init__.py](web/pipelines/__init__.py)
- [web/pipelines/asset_based.py](web/pipelines/asset_based.py)
- [web/pipelines/base.py](web/pipelines/base.py)
- [web/pipelines/standard.py](web/pipelines/standard.py)
- [web/state/__init__.py](web/state/__init__.py)
- [web/state/session.py](web/state/session.py)
- [web/utils/batch_manager.py](web/utils/batch_manager.py)
- [web/utils/streamlit_helpers.py](web/utils/streamlit_helpers.py)
- [workflows/runninghub/digital_combination.json](workflows/runninghub/digital_combination.json)
- [workflows/runninghub/digital_customize.json](workflows/runninghub/digital_customize.json)
- [workflows/runninghub/digital_image.json](workflows/runninghub/digital_image.json)

</details>



## Purpose and Scope

The Web UI is the primary user interface for Pixelle-Video, implemented as a Streamlit multi-page application. It provides a graphical interface for various video generation pipelines, configuration management, and historical task review. The application is designed with a responsive three-column layout and full internationalization support.

This document covers the implementation details of the Streamlit interface, including component structure, data flow between the UI and `PixelleVideoCore`, and the multi-page navigation system.

---

## Overview

The Web UI serves as the orchestration layer between user inputs and the core generation services. It features:

- **Multi-page Navigation**: Separate views for generation (`Home`) and task management (`History`).
- **Pipeline Extensibility**: A registry-based system that dynamically loads different generation workflows (Standard, Asset-Based, Digital Human, etc.).
- **Real-time Feedback**: Integrated progress tracking using asynchronous callbacks and Streamlit status containers.
- **Resource Management**: Dynamic scanning and previewing of local resources like BGM, templates, and workflows.

**Sources:** [web/app.py:13-18](), [web/app.py:40-59]()

---

## Architecture

```mermaid
graph TB
    subgraph "Streamlit Entry (web/app.py)"
        Main["main()"]
        Nav["st.navigation"]
    end
    
    subgraph "Pages (web/pages/)"
        HomePage["1_🎬_Home.py<br/>(Main Generator)"]
        HistoryPage["2_📚_History.py<br/>(Task Gallery)"]
    end
    
    subgraph "Pipeline UI Registry (web/pipelines/)"
        BaseUI["PipelineUI Base Class"]
        StdUI["StandardPipelineUI"]
        AssetUI["AssetBasedPipelineUI"]
        DigiUI["DigitalHumanPipelineUI"]
        Reg["get_all_pipeline_uis()"]
    end
    
    subgraph "UI Components (web/components/)"
        StyleCfg["style_config.py"]
        OutPrev["output_preview.py"]
        FAQ["faq.py"]
    end
    
    subgraph "Core Integration"
        PVC["PixelleVideoCore"]
        AsyncH["async_helpers.py"]
    end

    Main --> Nav
    Nav --> HomePage
    Nav --> HistoryPage
    
    HomePage --> Reg
    Reg --> StdUI
    Reg --> AssetUI
    
    HomePage --> StyleCfg
    HomePage --> OutPrev
    HomePage --> FAQ
    
    OutPrev --> AsyncH
    AsyncH --> PVC
```

**Diagram: Web UI Component Architecture**

The application uses `st.navigation` to define its structure, allowing for a clean separation between the generation interface and the history view. The generation logic is further modularized into `PipelineUI` implementations.

**Sources:** [web/app.py:40-59](), [web/pipelines/__init__.py:19-32](), [web/pipelines/base.py:1-50]()

---

## Navigation and Pages

The application is structured as a multi-page app using `st.Page` objects.

| Page | File Path | Icon | Description |
| :--- | :--- | :--- | :--- |
| **Home** | `web/pages/1_🎬_Home.py` | 🎬 | The main generation interface where users select pipelines and configure parameters. |
| **History** | `web/pages/2_📚_History.py` | 📚 | A gallery view of previously generated videos and task metadata. |

**Sources:** [web/app.py:43-58]()

---

## Generation Pipelines (UI Layer)

Pixelle-Video supports multiple generation workflows, each defined as a `PipelineUI` subclass. These classes manage the specific input fields and layout for different generation modes.

### Standard Pipeline
The default workflow for generating videos from text topics or custom scripts. It uses LLM to generate narrations and image/video prompts.

### Asset-Based Pipeline
Allows users to upload their own media (images or videos) to be used as the visual foundation for the generated video.

**Implementation Example (AssetBasedPipelineUI):**
- **Asset Input**: Uses `st.file_uploader` to accept images/videos, saving them to `temp/assets_{session_id}`. [web/pipelines/asset_based.py:96-116]()
- **Layout**: Inherits a three-column structure:
    - **Left**: Asset Upload & Video Info. [web/pipelines/asset_based.py:59-62]()
    - **Middle**: Video Configuration (Duration, TTS, Template). [web/pipelines/asset_based.py:67-68]()
    - **Right**: Output Preview & Generation. [web/pipelines/asset_based.py:73-82]()

**Sources:** [web/pipelines/asset_based.py:36-52](), [web/pipelines/asset_based.py:84-159]()

---

## Core UI Components

### TTS and Style Configuration
The `render_style_config` function handles the complex logic of switching between TTS modes and media workflows.

- **TTS Modes**: Supports `local` (Edge TTS) and `comfyui` (Workflow-based). [web/components/style_config.py:47-54]()
- **Local Mode**: Provides voice selection from `EDGE_TTS_VOICES` and a speed slider. [web/components/style_config.py:65-116]()
- **ComfyUI Mode**: Dynamically lists workflows from `pixelle_video.tts.list_workflows()` and supports reference audio for voice cloning. [web/components/style_config.py:125-163]()
- **Self-Host Warning**: Uses `check_and_warn_selfhost_workflow` to trigger a JavaScript alert if a user selects a local ComfyUI workflow, reminding them to ensure their local server is running. [web/components/style_config.py:155](), [web/utils/streamlit_helpers.py:38-56]()

**Sources:** [web/components/style_config.py:29-178](), [web/utils/streamlit_helpers.py:59-96]()

### Output Preview and Progress
The `render_output_preview` component manages the final stage of the generation process.

- **Asynchronous Execution**: Uses `run_async` to call `pixelle_video.generate_video` without blocking the Streamlit UI thread. [web/components/output_preview.py:158]()
- **Progress Updates**: Implements an `update_progress` callback that translates `ProgressEvent` objects into user-facing status text and progress bar increments. [web/components/output_preview.py:94-124]()

**Sources:** [web/components/output_preview.py:30-41](), [web/components/output_preview.py:128-158]()

---

## Internationalization (i18n)

The Web UI uses a JSON-based localization system. Translations are managed through the `tr()` function.

```mermaid
graph LR
    subgraph "Locale Files"
        ZH["zh_CN.json"]
        EN["en_US.json"]
    end
    
    subgraph "Translation Logic"
        TR["tr(key, **kwargs)"]
        LANG["get_language()"]
    end
    
    UI["Streamlit Component"] --> TR
    TR --> ZH
    TR --> EN
    LANG --> UI
```

**Diagram: Translation Data Flow**

- **Locale Loading**: Locales are loaded from `web/i18n/locales/`. [web/components/faq.py:27-46]()
- **Dynamic Content**: Supports placeholder substitution, e.g., `tr("status.video_generated", path=result.video_path)`. [web/i18n/locales/zh_CN.json:143]()

**Sources:** [web/i18n/locales/zh_CN.json:1-13](), [web/i18n/locales/en_US.json:1-13]()

---

## Template and Resource Management

The UI interacts with the file system to provide a list of available templates and BGM.

- **Template Sizing**: The UI parses dimensions (e.g., `1080x1920`) from the template directory structure using `parse_template_size`. [pixelle_video/utils/template_util.py:33-52]()
- **Template Grouping**: Templates are grouped by orientation (Portrait, Landscape, Square) for the selector. [pixelle_video/utils/template_util.py:173-188]()
- **BGM Scanning**: Scans the `bgm/` directory for audio files (`.mp3`, `.wav`, etc.) to populate the background music selector. [web/i18n/locales/zh_CN.json:133]()

**Sources:** [pixelle_video/utils/template_util.py:91-118](), [pixelle_video/utils/template_util.py:121-142]()

---

## Support and FAQ

The Web UI includes an integrated FAQ component that parses markdown documentation from the project root and renders it within the Streamlit sidebar.

- **Dynamic Loading**: Loads `docs/FAQ_CN.md` or `docs/FAQ.md` based on the current UI language. [web/components/faq.py:27-59]()
- **Markdown Parsing**: Uses regex to split the markdown file into collapsible sections based on `###` headings. [web/components/faq.py:61-102]()

**Sources:** [web/components/faq.py:105-145]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app.py](api/app.py)
- [api/config.py](api/config.py)
- [api/routers/__init__.py](api/routers/__init__.py)
- [api/routers/content.py](api/routers/content.py)
- [api/routers/files.py](api/routers/files.py)
- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/health.py](api/routers/health.py)
- [api/routers/image.py](api/routers/image.py)
- [api/routers/llm.py](api/routers/llm.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/tasks.py](api/routers/tasks.py)
- [api/routers/tts.py](api/routers/tts.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/resources.py](api/schemas/resources.py)
- [api/schemas/tts.py](api/schemas/tts.py)
- [api/schemas/video.py](api/schemas/video.py)
- [docs/en/development/architecture.md](docs/en/development/architecture.md)
- [docs/en/getting-started/configuration.md](docs/en/getting-started/configuration.md)
- [docs/en/reference/api-overview.md](docs/en/reference/api-overview.md)
- [docs/en/user-guide/web-ui.md](docs/en/user-guide/web-ui.md)
- [docs/zh/getting-started/configuration.md](docs/zh/getting-started/configuration.md)
- [docs/zh/reference/api-overview.md](docs/zh/reference/api-overview.md)
- [docs/zh/user-guide/web-ui.md](docs/zh/user-guide/web-ui.md)

</details>



## Purpose and Scope

The REST API provides programmatic access to Pixelle-Video's video generation capabilities via HTTP endpoints. This document covers the FastAPI-based REST API implementation, including endpoint organization, request/response schemas, synchronous and asynchronous processing patterns, and task management.

For information about the Web UI interface, see [Web UI](#4.1). For CLI tools, see [CLI Tools](#4.3). For detailed API endpoint reference, see [REST API Reference](#8.2).

**Sources:** [api/app.py:1-191](), [api/routers/__init__.py:1-40]()

---

## API Architecture

The REST API is built on **FastAPI** and follows a modular router-based architecture. The main application is defined in [api/app.py:82-109]() and includes multiple feature-specific routers.

### Application Structure

```mermaid
graph TB
    subgraph "FastAPI Application"
        App["FastAPI app<br/>(api/app.py)"]
        Lifespan["lifespan()<br/>Startup/Shutdown"]
        CORS["CORSMiddleware"]
    end
    
    subgraph "API Routers (api/routers/)"
        HealthRouter["health_router<br/>/health"]
        LLMRouter["llm_router<br/>/api/llm"]
        TTSRouter["tts_router<br/>/api/tts"]
        ImageRouter["image_router<br/>/api/image"]
        ContentRouter["content_router<br/>/api/content"]
        VideoRouter["video_router<br/>/api/video"]
        TasksRouter["tasks_router<br/>/api/tasks"]
        FilesRouter["files_router<br/>/api/files"]
        ResourcesRouter["resources_router<br/>/api/resources"]
        FrameRouter["frame_router<br/>/api/frame"]
    end
    
    subgraph "Dependency Injection"
        PixelleVideoDep["PixelleVideoDep<br/>get_pixelle_video()"]
        TaskManager["task_manager<br/>TaskManager"]
    end
    
    subgraph "Core Service"
        PixelleVideoCore["PixelleVideoCore<br/>Unified service facade"]
    end
    
    App --> Lifespan
    App --> CORS
    App --> HealthRouter
    App --> LLMRouter
    App --> TTSRouter
    App --> ImageRouter
    App --> ContentRouter
    App --> VideoRouter
    App --> TasksRouter
    App --> FilesRouter
    App --> ResourcesRouter
    App --> FrameRouter
    
    VideoRouter -.depends on.-> PixelleVideoDep
    TasksRouter -.depends on.-> TaskManager
    ImageRouter -.depends on.-> PixelleVideoDep
    
    PixelleVideoDep --> PixelleVideoCore
```

**Sources:** [api/app.py:81-136](), [api/routers/__init__.py:13-39](), [api/dependencies.py]()

### Server Configuration

The API server runs on port **8000** by default and supports the following configuration options:

| Configuration | Default | Description |
|--------------|---------|-------------|
| Host | `0.0.0.0` | Bind address |
| Port | `8000` | Server port |
| API Prefix | `/api` | Prefix for all API routes |
| CORS | Enabled | Cross-Origin Resource Sharing |
| Docs URL | `/docs` | Swagger UI endpoint |
| ReDoc URL | `/redoc` | ReDoc documentation |

The server is started using `uvicorn` as shown in [api/app.py:161-190]().

**Sources:** [api/app.py:161-190](), [api/config.py]()

---

## API Endpoints Overview

The API organizes endpoints into logical groups based on functionality:

### Endpoint Categories

```mermaid
graph LR
    subgraph "Health & Info"
        Health["/health<br/>GET"]
        Root["/<br/>GET"]
    end
    
    subgraph "Video Generation"
        VideoSync["/api/video/generate/sync<br/>POST"]
        VideoAsync["/api/video/generate/async<br/>POST"]
    end
    
    subgraph "Task Management"
        TaskList["/api/tasks<br/>GET"]
        TaskStatus["/api/tasks/{task_id}<br/>GET"]
        TaskCancel["/api/tasks/{task_id}/cancel<br/>POST"]
    end
    
    subgraph "File Serving"
        GetFile["/api/files/{file_path}<br/>GET"]
    end
    
    subgraph "Resource Discovery"
        ListTTSWorkflows["/api/resources/workflows/tts<br/>GET"]
        ListMediaWorkflows["/api/resources/workflows/media<br/>GET"]
        ListTemplates["/api/resources/templates<br/>GET"]
        ListBGM["/api/resources/bgm<br/>GET"]
    end
    
    subgraph "Basic Services"
        LLMChat["/api/llm/chat<br/>POST"]
        TTSSynth["/api/tts/synthesize<br/>POST"]
        ImageGen["/api/image/generate<br/>POST"]
        ContentNarr["/api/content/narration<br/>POST"]
        FrameRender["/api/frame/render<br/>POST"]
    end
```

**Sources:** [api/app.py:122-136](), [api/routers/__init__.py:13-39]()

### Endpoint Mapping to Code

| Endpoint Pattern | Router File | Handler Function |
|-----------------|-------------|------------------|
| `/health` | `health.py` | `health_check()` |
| `/api/video/generate/sync` | `video.py` | `generate_video_sync()` |
| `/api/video/generate/async` | `video.py` | `generate_video_async()` |
| `/api/tasks` | `tasks.py` | `list_tasks()` |
| `/api/tasks/{task_id}` | `tasks.py` | `get_task_status()` |
| `/api/files/{file_path:path}` | `files.py` | `get_file()` |
| `/api/resources/workflows/tts` | `resources.py` | `list_tts_workflows()` |
| `/api/resources/workflows/media` | `resources.py` | `list_media_workflows()` |
| `/api/resources/templates` | `resources.py` | `list_templates()` |
| `/api/tts/synthesize` | `tts.py` | `tts_synthesize()` |
| `/api/image/generate` | `image.py` | `image_generate()` |
| `/api/frame/render` | `frame.py` | `render_frame()` |
| `/api/frame/template/params` | `frame.py` | `get_template_params()` |

**Sources:** [api/routers/video.py:31-214](), [api/routers/tasks.py](), [api/routers/files.py:24-128](), [api/routers/resources.py:35-241](), [api/routers/frame.py:86-161]()

---

## Video Generation Endpoints

The video generation API provides both synchronous and asynchronous processing modes to accommodate different video sizes and use cases.

### Synchronous Video Generation

**Endpoint:** `POST /api/video/generate/sync`

Generates video synchronously, blocking until completion. Suitable for small videos (< 30 seconds).

```mermaid
sequenceDiagram
    participant Client
    participant VideoRouter as "/api/video/generate/sync<br/>(video.py:88-176)"
    participant HTMLFrameGen as "HTMLFrameGenerator<br/>(frame_html.py)"
    participant PixelleVideoCore as "PixelleVideoCore"
    participant Pipeline as "StandardPipeline"
    
    Client->>VideoRouter: "POST VideoGenerateRequest"
    VideoRouter->>HTMLFrameGen: "get_media_size()"
    HTMLFrameGen-->>VideoRouter: "media_width, media_height"
    
    VideoRouter->>PixelleVideoCore: "generate_video(**params)"
    PixelleVideoCore->>Pipeline: "execute()"
    
    Note over Pipeline: "Generates script, media, audio"
    
    Pipeline-->>PixelleVideoCore: "VideoGenerationResult"
    PixelleVideoCore-->>VideoRouter: "result"
    
    VideoRouter->>VideoRouter: "path_to_url(result.video_path)"
    VideoRouter-->>Client: "VideoGenerateResponse<br/>{video_url, duration, file_size}"
```

**Request Schema:** [api/schemas/video.py:21-88]()

**Response Schema:** [api/schemas/video.py:102-109]()

Key request parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | string | Source text for generation |
| `mode` | `"generate"` \| `"fixed"` | Processing mode |
| `n_scenes` | integer (1-20) | Number of scenes |
| `frame_template` | string | Template path (e.g., `"1080x1920/default.html"`) |
| `tts_workflow` | string | TTS workflow key |
| `media_workflow` | string | Custom media workflow (image or video) |
| `template_params` | dict | Custom template parameters (e.g., accent_color) |
| `bgm_path` | string | Background music path |

**Sources:** [api/routers/video.py:88-176](), [api/schemas/video.py:21-88]()

### Asynchronous Video Generation

**Endpoint:** `POST /api/video/generate/async`

Creates a background task for video generation and returns immediately with a `task_id`. Recommended for large videos.

```mermaid
sequenceDiagram
    participant Client
    participant VideoRouter as "/api/video/generate/async<br/>(video.py:178-214)"
    participant TaskManager as "task_manager<br/>(TaskManager)"
    participant BackgroundTask as "Background Task"
    participant PixelleVideoCore as "PixelleVideoCore"
    
    Client->>VideoRouter: "POST VideoGenerateRequest"
    VideoRouter->>TaskManager: "create_task(TaskType.VIDEO_GENERATION)"
    TaskManager-->>VideoRouter: "Task(task_id, status='pending')"
    
    VideoRouter->>TaskManager: "execute_task(task_id, generate_coro)"
    TaskManager->>BackgroundTask: "Start async execution"
    VideoRouter-->>Client: "VideoGenerateAsyncResponse<br/>{task_id}"
    
    Note over Client: "Poll /api/tasks/{task_id}"
    
    BackgroundTask->>PixelleVideoCore: "generate_video(**params)"
    PixelleVideoCore-->>BackgroundTask: "VideoGenerationResult"
    BackgroundTask->>TaskManager: "Update task status='completed'"
    
    Client->>TaskManager: "GET /api/tasks/{task_id}"
    TaskManager-->>Client: "TaskStatusResponse<br/>{status, result}"
```

**Workflow:**
1. Submit video generation request to `/api/video/generate/async`
2. Receive `task_id` in response
3. Poll `/api/tasks/{task_id}` to check status
4. When status is `"completed"`, retrieve video URL from result

**Sources:** [api/routers/video.py:178-214](), [api/tasks.py]()

---

## Task Management System

The task management system enables asynchronous processing with progress tracking and task lifecycle management.

### Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> pending: "create_task()"
    pending --> running: "execute_task()"
    running --> completed: "Success"
    running --> failed: "Exception"
    running --> cancelled: "cancel_task()"
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
    
    note right of pending
        Task created
        Ready for execution
    end note
    
    note right of running
        Task executing
        Progress updates
    end note
    
    note right of completed
        Result available
        Video URL in result
    end note
```

### Task Management Endpoints

**List All Tasks:** `GET /api/tasks`

Returns list of all tasks with their current status.

**Get Task Status:** `GET /api/tasks/{task_id}`

Returns detailed status and result for a specific task.

**Cancel Task:** `POST /api/tasks/{task_id}/cancel`

Cancels a running task.

**Sources:** [api/routers/tasks.py](), [api/tasks.py]()

---

## File Serving

The file serving endpoint provides access to generated files and resource files.

### File Access Endpoint

**Endpoint:** `GET /api/files/{file_path:path}`

Serves files from allowed directories with proper media type headers. The `path_to_url` utility function in [api/routers/video.py:34-85]() handles the conversion of absolute local paths to public URLs.

**Allowed Directories:**

| Directory | Description | Example Path |
|-----------|-------------|--------------|
| `output/` | Generated videos, images, audio | `output/abc123/final.mp4` |
| `workflows/` | ComfyUI workflow JSON files | `workflows/runninghub/image_flux.json` |
| `templates/` | HTML templates | `templates/1080x1920/default.html` |
| `bgm/` | Default background music | `bgm/default.mp3` |
| `data/bgm/` | Custom background music | `data/bgm/custom.mp3` |
| `data/templates/` | Custom templates | `data/templates/1080x1920/custom.html` |
| `resources/` | Other resources | `resources/example.png` |

**Sources:** [api/routers/files.py:27-128](), [api/routers/video.py:34-85]()

---

## Resource Discovery Endpoints

Resource discovery endpoints enable clients to query available workflows, templates, and background music.

### Workflow Discovery

**List TTS Workflows:** `GET /api/resources/workflows/tts`

Returns available TTS workflows from both RunningHub and self-hosted sources. Filters for files starting with `tts_`.

**List Media Workflows:** `GET /api/resources/workflows/media`

Returns available media generation workflows (both image and video).

**Sources:** [api/routers/resources.py:38-120](), [api/schemas/resources.py:21-36]()

### Template Discovery

**Endpoint:** `GET /api/resources/templates`

Returns available HTML templates grouped by size and orientation. Uses `get_all_templates_with_info()` from [pixelle_video/utils/template_util.py:33]().

**Sources:** [api/routers/resources.py:148-197](), [api/schemas/resources.py:38-54]()

### Background Music Discovery

**Endpoint:** `GET /api/resources/bgm`

Returns available background music files merged from both default (`bgm/`) and custom (`data/bgm/`) directories.

**Sources:** [api/routers/resources.py:199-241](), [api/schemas/resources.py:57-69]()

---

## Service Integration Endpoints

The API exposes individual service capabilities for fine-grained control.

### TTS Service

**Endpoint:** `POST /api/tts/synthesize`

Synthesizes speech from text using configured TTS workflow. Uses `get_audio_duration()` from [pixelle_video/utils/tts_util.py:22]() for response metadata.

**Request Schema:** [api/schemas/tts.py:21-41]()

**Response Schema:** [api/schemas/tts.py:44-53]()

**Sources:** [api/routers/tts.py:27-94]()

### Image Generation

**Endpoint:** `POST /api/image/generate`

Generates image from text prompt. Internally calls `pixelle_video.media()` for execution.

**Sources:** [api/routers/image.py:26-70]()

### Frame Rendering and Inspection

**Render Frame:** `POST /api/frame/render`

Renders a single frame using an HTML template. Uses `HTMLFrameGenerator.generate_frame()` from [pixelle_video/services/frame_html.py:22]().

**Get Template Parameters:** `GET /api/frame/template/params`

Inspects an HTML template to find custom parameters defined using the `{{param_name:type=default}}` syntax. This is crucial for discovering what keys to pass in the `template_params` dictionary of a video generation request.

**Sources:** [api/routers/frame.py:28-161](), [api/schemas/frame.py:51-69]()

---

## Request/Response Schemas

All request and response schemas are defined using **Pydantic** models for automatic validation and documentation.

### Schema Organization

```mermaid
graph TB
    subgraph "api/schemas/"
        VideoSchemas["video.py<br/>VideoGenerateRequest<br/>VideoGenerateResponse"]
        TTSSchemas["tts.py<br/>TTSSynthesizeRequest<br/>TTSSynthesizeResponse"]
        ImageSchemas["image.py<br/>ImageGenerateRequest<br/>ImageGenerateResponse"]
        FrameSchemas["frame.py<br/>FrameRenderRequest<br/>TemplateParamsResponse"]
        ResourceSchemas["resources.py<br/>WorkflowInfo<br/>TemplateListResponse"]
    end
    
    subgraph "Core Dependencies"
        FastAPI["FastAPI<br/>Request/Response validation"]
        Pydantic["Pydantic<br/>BaseModel"]
    end
    
    VideoSchemas -.uses.-> Pydantic
    FrameSchemas -.uses.-> Pydantic
```

**Sources:** [api/schemas/video.py](), [api/schemas/frame.py](), [api/schemas/tts.py]()

---

## Error Handling

The API uses FastAPI's exception handling with HTTP status codes.

### Common Error Codes

| Status Code | Description | Example Scenario |
|------------|-------------|------------------|
| 400 | Bad Request | Using video workflow in image endpoint |
| 404 | Not Found | Template or file not found |
| 422 | Unprocessable Entity | Validation error (e.g., `n_scenes` > 20) |
| 500 | Internal Server Error | Service execution failure |

**Sources:** [api/routers/video.py:173-175](), [api/routers/frame.py:156-160](), [api/routers/image.py:55-59]()

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/__init__.py](api/__init__.py)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pyproject.toml](pyproject.toml)
- [start_web.bat](start_web.bat)
- [start_web.sh](start_web.sh)
- [uv.lock](uv.lock)

</details>



This document describes the command-line interface (CLI) tools provided by Pixelle-Video for generating videos from the terminal. For information about the graphical interface, see [Web UI](#4.1). For programmatic access, see [REST API](#4.2).

## Overview

Pixelle-Video provides two CLI commands for command-line video generation:
- `pixelle-video` - Primary CLI command [pyproject.toml:40-40]()
- `pvideo` - Shorter alias for convenience [pyproject.toml:41-41]()

Both commands are registered as entry points and provide direct access to the video generation pipeline without requiring the Web UI or API server. The CLI is particularly useful for:
- Batch processing and automation
- Integration with shell scripts and CI/CD pipelines
- Development and testing workflows
- Server environments without a GUI

**Sources:** [pyproject.toml:39-42]()

---

## Command Registration

### Entry Point Definition

The CLI commands are registered in the project configuration as Python entry points using the `hatchling` build system [pyproject.toml:43-45]():

| Command | Module Path | Function |
|---------|------------|----------|
| `pixelle-video` | `pixelle_video.cli` | `main` |
| `pvideo` | `pixelle_video.cli` | `main` |

Both commands invoke the same entry point function `pixelle_video.cli:main`, making `pvideo` a convenient shorthand alias.

**Installation Methods:**

When installed via any of these methods, the CLI commands become available system-wide:

```bash
# Method 1: Install from source with uv
uv sync
uv run pixelle-video --help

# Method 2: Install as package
pip install -e .
pixelle-video --help

# Method 3: Use without installation (via uv)
uv run pixelle-video --help
```

**Sources:** [pyproject.toml:1-45]()

---

## CLI Architecture

### Command Execution Flow

The CLI acts as a wrapper around the `PixelleVideoCore` service facade.

```mermaid
flowchart TD
    User["User invokes CLI<br/>$ pixelle-video generate"]
    
    Entry["Entry Point<br/>pixelle_video.cli:main"]
    
    ParseArgs["Argument Parser<br/>Parse command & options"]
    
    InitCore["Initialize PixelleVideoCore<br/>Load config.yaml"]
    
    SelectPipeline["Select Pipeline<br/>StandardPipeline/AssetBasedPipeline"]
    
    Execute["Execute Pipeline<br/>Generate video"]
    
    Output["Output Result<br/>Print video path"]
    
    User --> Entry
    Entry --> ParseArgs
    ParseArgs --> InitCore
    InitCore --> SelectPipeline
    SelectPipeline --> Execute
    Execute --> Output
    
    subgraph "Core Services"
        Core["PixelleVideoCore"]
        LLM["LLMService"]
        TTS["TTSService"]
        Media["MediaService"]
        Video["VideoService"]
        
        Core --> LLM
        Core --> TTS
        Core --> Media
        Core --> Video
    end
    
    InitCore --> Core
    Execute --> Core
```

**Sources:** [pyproject.toml:39-42](), [pixelle_video/services/frame_html.py:39-74]()

---

### Service Integration

The CLI integrates with the same core service layer used by the Web UI and REST API. For example, the `HTMLFrameGenerator` handles the rendering of templates via Playwright [pixelle_video/services/frame_html.py:44-54]().

```mermaid
graph TB
    CLI["CLI Commands<br/>pixelle-video/pvideo"]
    WebUI["Streamlit Web UI<br/>web/app.py"]
    API["FastAPI REST API<br/>api/app.py"]
    
    Core["PixelleVideoCore<br/>Unified Service Facade"]
    
    LLM["LLMService<br/>Text Generation"]
    TTS["TTSService<br/>Audio Generation"]
    Media["MediaService<br/>Image/Video Generation"]
    Video["VideoService<br/>Video Processing"]
    FrameProc["FrameProcessor<br/>Frame Assembly"]
    HTMLGen["HTMLFrameGenerator<br/>Playwright Rendering"]
    
    Pipeline["Pipeline Layer"]
    Standard["StandardPipeline"]
    Asset["AssetBasedPipeline"]
    
    CLI --> Core
    WebUI --> Core
    API --> Core
    
    Core --> LLM
    Core --> TTS
    Core --> Media
    Core --> Video
    Core --> FrameProc
    FrameProc --> HTMLGen
    
    Core --> Pipeline
    Pipeline --> Standard
    Pipeline --> Asset
```

**Sources:** [pixelle_video/services/frame_html.py:13-54](), [pyproject.toml:39-42]()

---

## Shell Scripts

### Web UI Launcher Scripts

Convenience scripts are provided for quickly starting the Streamlit Web UI. These scripts use `uv run` to manage the environment [start_web.sh:8-8](), [start_web.bat:7-7]().

**Unix/Linux/macOS (`start_web.sh`):**

```bash
#!/bin/bash
# Start Pixelle-Video Web UI

echo "🚀 Starting Pixelle-Video Web UI..."
echo ""

# Start Streamlit
uv run streamlit run web/app.py
```

**Windows (`start_web.bat`):**

The Windows batch script includes additional error handling to guide users toward the "One-Click Package" if the source environment is not set up [start_web.bat:9-39]().

```batch
@echo off
chcp 65001 >nul 2>&1
echo 🚀 Starting Pixelle-Video Web UI...
uv run streamlit run web/app.py
```

**Usage:**

| Platform | Command |
|----------|---------|
| Unix/Linux/macOS | `./start_web.sh` |
| Windows | `start_web.bat` |

**Sources:** [start_web.sh:1-10](), [start_web.bat:1-43]()

---

## CLI vs Other Interfaces

### Feature Matrix

| Feature | CLI | Web UI | REST API |
|---------|-----|--------|----------|
| **Interface** | Terminal | Browser | HTTP |
| **Complexity** | Low | Low | Medium |
| **Automation** | ✅ Excellent | ❌ Limited | ✅ Excellent |
| **Interactivity** | ❌ Limited | ✅ Excellent | ⚠️ Manual |
| **Visual Preview** | ❌ No | ✅ Yes | ❌ No |
| **Environment** | Shell/Python | Streamlit | FastAPI |

**Sources:** [pyproject.toml:21-24](), [start_web.sh:1-10](), [api/__init__.py:13-17]()

---

## Core Service Integration

### Service Initialization Pattern

The CLI follows the same initialization pattern as other interfaces. It must ensure that system dependencies, such as `fontconfig` for HTML rendering on Linux, are present [pixelle_video/services/frame_html.py:76-110]().

```mermaid
sequenceDiagram
    participant CLI as CLI Command
    participant Core as PixelleVideoCore
    participant HTML as HTMLFrameGenerator
    participant PW as Playwright (Headless)
    
    CLI->>Core: Create instance
    Core->>HTML: Initialize with template
    HTML->>HTML: _check_linux_dependencies()
    Note over HTML: Check for fontconfig/fonts
    
    CLI->>Core: Execute pipeline
    Core->>HTML: generate_frame(data)
    HTML->>PW: Render HTML to Image
    PW-->>HTML: Frame Buffer
    HTML-->>Core: frame_path
    Core-->>CLI: VideoGenerationResult
```

**Sources:** [pixelle_video/services/frame_html.py:39-74](), [pixelle_video/services/frame_html.py:76-110]()

---

## Configuration

### CLI Environment Variables

The CLI respects environment variables for configuration overrides, especially for sensitive credentials or system paths:

| Variable | Purpose |
|----------|---------|
| `OPENAI_API_KEY` | OpenAI API authentication |
| `CONFIG_PATH` | Custom config file path |
| `PLAYWRIGHT_BROWSERS_PATH` | Custom path for Playwright binaries |

The `HTMLFrameGenerator` specifically warns if Linux dependencies like `fonts-liberation` or `fonts-noto-cjk` are missing during initialization [pixelle_video/services/frame_html.py:18-26]().

**Sources:** [pixelle_video/services/frame_html.py:18-26](), [pixelle_video/services/frame_html.py:76-110]()

---

## Development Workflow

### Using CLI for Development

The CLI is useful for testing template parameter parsing. The `HTMLFrameGenerator.parse_template_parameters` method allows developers to inspect which variables (e.g., `{{title}}`, `{{text}}`) are required by a specific HTML template [pixelle_video/services/frame_html.py:173-195]().

```bash
# Example: Inspecting template parameters (Developer usage)
# This logic is used internally by the CLI to validate inputs
```

### Batch Processing Example

The CLI enables shell-based batch processing:

```bash
#!/bin/bash
# Batch generate videos from topics file using the pvideo alias

while IFS= read -r topic; do
  echo "Processing: $topic"
  pvideo generate "$topic"
done < topics.txt
```

**Sources:** [pyproject.toml:39-42](), [pixelle_video/services/frame_html.py:173-195]()

---

## Related Documentation

For more information on related topics:

- **Web UI Details** - See [Web UI](#4.1) for browser-based interface
- **REST API** - See [REST API](#4.2) for programmatic access
- **Configuration** - See [Configuration Management](#5.1) for setup details
- **HTML Templates** - See [HTML Frame Generation](#5.5) for template DSL details [pixelle_video/services/frame_html.py:173-195]()

**Sources:** [pyproject.toml:39-42](), [start_web.sh:1-10](), [api/__init__.py:13-17]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/models/media.py](pixelle_video/models/media.py)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)
- [pixelle_video/utils/os_util.py](pixelle_video/utils/os_util.py)

</details>



This document provides a comprehensive overview of the key subsystems that power Pixelle-Video's video generation capabilities. These components form the business logic layer between user interfaces and external AI services.

For high-level architecture patterns, see [Architecture](#3). For extending or customizing these components, see [Developer Guide](#7). For deployment-specific considerations, see [Deployment](#6).

---

## Overview

The core components of Pixelle-Video are organized into major subsystems managed by `PixelleVideoCore` [pixelle_video/service.py:41-72]().

| Component | Purpose | Primary Files |
|-----------|---------|---------------|
| Configuration Management | Centralized configuration with validation and hot-reload | `pixelle_video/config/` |
| Template System | HTML-based video frame layouts and resolution | `templates/`, `pixelle_video/utils/template_util.py` |
| ComfyUI Workflow System | ComfyUI workflow resolution and execution routing | `workflows/`, `pixelle_video/services/comfy_base_service.py` |
| Frame Processing | Orchestration of TTS → Media → Compose → Segment | `pixelle_video/services/frame_processor.py` |
| HTML Frame Generation | Convert HTML templates to video frames via Chromium | `pixelle_video/services/htmlframe_generator.py` |
| Video Processing | FFmpeg operations for concatenation and BGM | `pixelle_video/services/video.py` |
| Resource Management | Path resolution and task directory isolation | `pixelle_video/utils/os_util.py` |

These components work together in a pipeline architecture, where each component has a well-defined responsibility and communicates through standardized data models like `Storyboard` and `StoryboardFrame` [pixelle_video/models/storyboard.py:58-134]().

Sources: [pixelle_video/service.py:41-72](), [pixelle_video/services/__init__.py:1-51]()

---

## Component Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        config_manager["config_manager<br/>(singleton)"]
        config_yaml["config.yaml"]
        config_manager -->|"loads"| config_yaml
    end
    
    subgraph "Resource Management"
        os_util["os_util.py<br/>get_resource_path()"]
        task_dir["output/{task_id}/<br/>frames/"]
        
        templates_dir["templates/"]
        workflows_dir["workflows/"]
        os_util -->|"manages"| task_dir
    end
    
    subgraph "Service Layer (PixelleVideoCore)"
        PixelleVideoCore["PixelleVideoCore"]
        ComfyBaseService["ComfyBaseService<br/>_scan_workflows()"]
        VideoService["VideoService<br/>concat_videos()"]
        FrameProcessor["FrameProcessor<br/>__call__()"]
        
        PixelleVideoCore -->|"manages"| ComfyBaseService
        PixelleVideoCore -->|"manages"| VideoService
        PixelleVideoCore -->|"manages"| FrameProcessor
    end
    
    subgraph "Processing Pipeline"
        StandardPipeline["StandardPipeline"]
        AssetBasedPipeline["AssetBasedPipeline"]
        
        StandardPipeline -->|"orchestrates"| FrameProcessor
        FrameProcessor -->|"uses"| VideoService
    end
    
    config_manager -.->|"provides settings"| PixelleVideoCore
    os_util -.->|"resolves paths"| PixelleVideoCore
```

**Figure 1: Core Component Architecture with Code Entities**

This diagram shows how the major components interact. The `PixelleVideoCore` class serves as the central registry for services [pixelle_video/service.py:89-99](), while specialized pipelines like `StandardPipeline` orchestrate the high-level workflow [pixelle_video/pipelines/standard.py:55-74]().

Sources: [pixelle_video/service.py:41-102](), [pixelle_video/pipelines/standard.py:55-74](), [pixelle_video/services/frame_processor.py:32-51]()

---

## Configuration Management

The configuration system provides centralized, validated settings management. It supports hot-reloading by checking configuration hashes before initializing external clients like `ComfyKit` [pixelle_video/service.py:144-177]().

For details, see [Configuration Management](#5.1).

### Key Features
- **Validation**: Uses Pydantic for schema enforcement.
- **Hot Reload**: `PixelleVideoCore` detects changes in `config.yaml` and recreates service instances if the configuration hash changes [pixelle_video/service.py:157-175]().
- **Environment Overrides**: Supports overriding YAML settings via environment variables.

Sources: [pixelle_video/service.py:104-177](), [pixelle_video/config/config_manager.py]()

---

## Template System

The template system defines video frame layouts using HTML/CSS with Jinja2 variable substitution. Templates are organized by video dimensions and media requirements [pixelle_video/models/storyboard.py:52-54]().

For details, see [Template System](#5.2).

### Template Types
Templates follow a naming convention that determines their media requirements [pixelle_video/pipelines/standard.py:159-161]():
- `static_`: No AI media; text rendering only.
- `image_`: Requires AI-generated images.
- `video_`: Requires AI-generated video clips.

Sources: [pixelle_video/pipelines/standard.py:154-170](), [pixelle_video/utils/template_util.py:48]()

---

## ComfyUI Workflow System

The workflow system manages JSON workflow definitions for AI generation tasks. It supports execution routing between local self-hosted instances and RunningHub cloud APIs [pixelle_video/service.py:114-128]().

For details, see [ComfyUI Workflow System](#5.3).

### ComfyBaseService
The `ComfyBaseService` provides a base for `TTSService` and `MediaService`, handling workflow discovery and execution via `ComfyKit` [pixelle_video/services/media.py:29-66]().

Sources: [pixelle_video/service.py:144-177](), [pixelle_video/services/media.py:68-108]()

---

## Frame Processing

The `FrameProcessor` is the primary orchestrator for individual scene generation. It manages the sequential execution of asset generation and composition [pixelle_video/services/frame_processor.py:32-70]().

For details, see [Frame Processing](#5.4).

```mermaid
graph LR
    subgraph "FrameProcessor.__call__"
        Step1["Step 1: TTS<br/>_step_generate_audio()"]
        Step2["Step 2: Media<br/>_step_generate_media()"]
        Step3["Step 3: Compose<br/>_step_compose_frame()"]
        Step4["Step 4: Segment<br/>_step_create_video_segment()"]
        
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
    end
```

**Figure 2: Frame Processing Pipeline Stages**

Sources: [pixelle_video/services/frame_processor.py:81-145]()

---

## HTML Frame Generation

HTML frame generation converts HTML templates into video frame images using headless Chromium. This component allows for rich typography and complex layouts that are difficult to achieve with standard video filters.

For details, see [HTML Frame Generation](#5.5).

### Rendering Logic
1. **Jinja2 Rendering**: Injects `narration`, `title`, and `media_path` into the HTML template.
2. **Chromium Rendering**: Captures the rendered HTML as a high-resolution PNG.
3. **Sizing**: Dimensions are extracted from the template path (e.g., `1080x1920`) [pixelle_video/models/storyboard.py:53]().

Sources: [pixelle_video/services/frame_processor.py:129](), [pixelle_video/models/storyboard.py:27-28]()

---

## Video Processing

The `VideoService` handles final assembly using FFmpeg. It is responsible for concatenating segments and applying global audio tracks [pixelle_video/services/video.py:64-101]().

For details, see [Video Processing](#5.6).

### Key Operations
- **Concatenation**: Merges individual segment `.mp4` files into a single video [pixelle_video/services/video.py:103-141]().
- **BGM Mixing**: Adds background music with configurable volume and looping [pixelle_video/services/video.py:108-110]().
- **Format Conversion**: Handles image-to-video conversion for static frames [pixelle_video/services/video.py:96-100]().

Sources: [pixelle_video/services/video.py:103-179]()

---

## Resource and Path Management

The system uses a strict directory structure for task isolation and resource resolution [pixelle_video/utils/os_util.py:219-254]().

For details, see [Resource and Path Management](#5.7).

### Task Isolation
Every generation task is assigned a unique `task_id` [pixelle_video/utils/os_util.py:202-216](). All intermediate assets (audio, frames, segments) are stored in `output/{task_id}/frames/` [pixelle_video/utils/os_util.py:223-232]().

Sources: [pixelle_video/utils/os_util.py:202-254](), [pixelle_video/services/persistence.py:32-41]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.yaml](config.example.yaml)
- [docs/en/reference/config-schema.md](docs/en/reference/config-schema.md)
- [docs/en/user-guide/workflows.md](docs/en/user-guide/workflows.md)
- [docs/zh/reference/config-schema.md](docs/zh/reference/config-schema.md)
- [docs/zh/user-guide/workflows.md](docs/zh/user-guide/workflows.md)
- [pixelle_video/config/__init__.py](pixelle_video/config/__init__.py)
- [pixelle_video/config/loader.py](pixelle_video/config/loader.py)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This document describes the configuration management system in Pixelle-Video, including the schema definition, validation, persistence, and runtime access patterns. The configuration system provides type-safe access to all application settings through a singleton manager backed by Pydantic models.

For information about specific configuration values and their meanings, see the Configuration Schema Reference (page 8.1). For deployment-specific configuration considerations, see Production Considerations (page 6.4).

---

## System Architecture

The configuration management system follows a layered architecture with clear separation between schema definition, persistence, and runtime access.

```mermaid
graph TB
    subgraph "Application Layer"
        WebUI["web/components/settings.py<br/>Streamlit UI Components"]
        API["api/dependencies.py<br/>FastAPI Dependency Injection"]
        Core["PixelleVideoCore<br/>Service Orchestrator"]
    end
    
    subgraph "Configuration Access Layer"
        ConfigManager["ConfigManager<br/>pixelle_video/config/manager.py<br/>Singleton Instance"]
    end
    
    subgraph "Schema Layer"
        PixelleVideoConfig["PixelleVideoConfig<br/>pixelle_video/config/schema.py"]
        LLMConfig["LLMConfig"]
        ComfyUIConfig["ComfyUIConfig"]
        TTSSubConfig["TTSSubConfig"]
        ImageSubConfig["ImageSubConfig"]
        VideoSubConfig["VideoSubConfig"]
        TemplateConfig["TemplateConfig"]
        
        PixelleVideoConfig --> LLMConfig
        PixelleVideoConfig --> ComfyUIConfig
        PixelleVideoConfig --> TemplateConfig
        ComfyUIConfig --> TTSSubConfig
        ComfyUIConfig --> ImageSubConfig
        ComfyUIConfig --> VideoSubConfig
    end
    
    subgraph "Persistence Layer"
        Loader["pixelle_video/config/loader.py<br/>load_config_dict<br/>save_config_dict"]
        ConfigYAML["config.yaml<br/>YAML File"]
    end
    
    WebUI --> ConfigManager
    API --> ConfigManager
    Core --> ConfigManager
    
    ConfigManager --> PixelleVideoConfig
    ConfigManager --> Loader
    Loader --> ConfigYAML
```

**Sources:** [pixelle_video/config/schema.py:22-113](), [pixelle_video/config/manager.py:25-171](), [pixelle_video/config/__init__.py:13-50](), [pixelle_video/config/loader.py:23-64]()

---

## Configuration Schema

The configuration schema is defined using Pydantic models in `pixelle_video/config/schema.py`, providing automatic validation, type checking, and default values.

### Schema Hierarchy

```mermaid
graph TB
    subgraph "Root Configuration Model"
        PVC["PixelleVideoConfig<br/>schema.py:91-113"]
    end
    
    subgraph "Top-Level Components"
        LLM["LLMConfig<br/>schema.py:22-27<br/>api_key, base_url, model"]
        COMFY["ComfyUIConfig<br/>schema.py:71-80<br/>comfyui_url, runninghub_api_key"]
        TMPL["TemplateConfig<br/>schema.py:83-89<br/>default_template"]
    end
    
    subgraph "ComfyUI Sub-Components"
        TTS["TTSSubConfig<br/>schema.py:40-51<br/>inference_mode"]
        IMG["ImageSubConfig<br/>schema.py:53-60<br/>default_workflow, prompt_prefix"]
        VID["VideoSubConfig<br/>schema.py:62-69<br/>default_workflow, prompt_prefix"]
    end
    
    subgraph "TTS Sub-Components"
        TTSLOCAL["TTSLocalConfig<br/>schema.py:29-33<br/>voice, speed"]
        TTSCOMFY["TTSComfyUIConfig<br/>schema.py:35-38<br/>default_workflow"]
    end
    
    PVC --> LLM
    PVC --> COMFY
    PVC --> TMPL
    
    COMFY --> TTS
    COMFY --> IMG
    COMFY --> VID
    
    TTS --> TTSLOCAL
    TTS --> TTSCOMFY
```

**Sources:** [pixelle_video/config/schema.py:22-113]()

### Key Configuration Models

| Model | Purpose | Key Fields |
|-------|---------|------------|
| `PixelleVideoConfig` | Root configuration container | `project_name`, `llm`, `comfyui`, `template` |
| `LLMConfig` | LLM provider settings | `api_key`, `base_url`, `model` |
| `ComfyUIConfig` | ComfyUI integration settings | `comfyui_url`, `runninghub_api_key`, `runninghub_instance_type`, `tts`, `image`, `video` |
| `TTSSubConfig` | TTS-specific configuration | `inference_mode`, `local`, `comfyui` |
| `ImageSubConfig` | Image generation settings | `default_workflow`, `prompt_prefix` |
| `VideoSubConfig` | Video generation settings | `default_workflow`, `prompt_prefix` |
| `TemplateConfig` | Template system settings | `default_template` |

**Sources:** [pixelle_video/config/schema.py:22-113]()

---

## Configuration Manager

The `ConfigManager` class implements the singleton pattern to provide global access to configuration with automatic validation and persistence.

### ConfigManager Implementation

```mermaid
graph LR
    subgraph "Singleton Pattern"
        CM1["ConfigManager Instance 1<br/>config/manager.py:25-171"]
        CM2["ConfigManager Instance 2"]
        CM3["ConfigManager Instance N"]
        
        Singleton["Single Shared Instance<br/>_instance class variable"]
        
        CM1 -.-> Singleton
        CM2 -.-> Singleton
        CM3 -.-> Singleton
    end
    
    subgraph "Core Methods"
        Load["_load()<br/>Load from YAML"]
        Reload["reload()<br/>Refresh from file"]
        Save["save()<br/>Persist to YAML"]
        Update["update(dict)<br/>Deep merge updates"]
        Validate["validate()<br/>Check required fields"]
    end
    
    subgraph "Accessor Methods"
        GetLLM["get_llm_config()<br/>Returns dict"]
        SetLLM["set_llm_config()<br/>Update LLM settings"]
        GetComfy["get_comfyui_config()<br/>Returns dict"]
        SetComfy["set_comfyui_config()<br/>Update ComfyUI settings"]
    end
    
    Singleton --> Load
    Singleton --> Reload
    Singleton --> Save
    Singleton --> Update
    Singleton --> Validate
    
    Singleton --> GetLLM
    Singleton --> SetLLM
    Singleton --> GetComfy
    Singleton --> SetComfy
```

**Sources:** [pixelle_video/config/manager.py:25-171]()

### Global Configuration Instance

The configuration manager is instantiated as a global singleton in `pixelle_video/config/__init__.py`:

```python
# Global singleton instance
config_manager = ConfigManager()
```

This singleton is imported throughout the application to ensure consistent state.

**Sources:** [pixelle_video/config/__init__.py:37](), [web/components/settings.py:21]()

---

## Configuration Lifecycle

The configuration system follows a well-defined lifecycle from file loading through validation to runtime updates.

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    Initialize --> LoadFile: ConfigManager.__init__()
    LoadFile --> ParseYAML: load_config_dict()
    ParseYAML --> ValidateSchema: PixelleVideoConfig(**data)
    ValidateSchema --> ValidateTemplate: _validate_template()
    ValidateTemplate --> Ready: Config loaded
    
    Ready --> Access: get(), get_llm_config(), etc.
    Access --> Ready
    
    Ready --> Update: update(dict)
    Update --> DeepMerge: deep_merge()
    DeepMerge --> ValidateSchema
    
    Ready --> Reload: reload()
    Reload --> LoadFile
    
    Ready --> Persist: save()
    Persist --> WriteYAML: save_config_dict()
    WriteYAML --> Ready
    
    Ready --> Validate: validate()
    Validate --> CheckRequired: is_llm_configured()
    CheckRequired --> Ready
```

**Sources:** [pixelle_video/config/manager.py:38-78]()

### Initialization Sequence

The configuration manager initializes on first access:

1. **File Loading** - `_load()` method calls `load_config_dict()` to read `config.yaml` [pixelle_video/config/manager.py:47-49]()
2. **Schema Validation** - Data is passed to `PixelleVideoConfig(**data)` for Pydantic validation [pixelle_video/config/manager.py:50]()
3. **Template Validation** - `_validate_template()` verifies the configured template exists using `resolve_template_path` [pixelle_video/config/manager.py:53-64]()
4. **Ready State** - Configuration is available for application use [pixelle_video/config/manager.py:45]()

**Sources:** [pixelle_video/config/manager.py:38-78]()

---

## Configuration Access Patterns

The application accesses configuration through multiple patterns depending on the use case.

### Direct Property Access

Type-safe access to configuration properties through Pydantic models:

```python
# Access nested configuration
api_key = config_manager.config.llm.api_key
base_url = config_manager.config.llm.base_url
comfyui_url = config_manager.config.comfyui.comfyui_url
```

**Sources:** [pixelle_video/config/manager.py:44](), [pixelle_video/config/__init__.py:22]()

### Dictionary-Style Access

Backward-compatible dictionary access for generic lookups:

```python
# Get configuration section as dict
llm_config = config_manager.get("llm", default={})
```

**Sources:** [pixelle_video/config/manager.py:101-103]()

### Specialized Accessor Methods

High-level methods that return commonly used configuration sections as flat dictionaries:

```python
# Get LLM configuration as dict
llm = config_manager.get_llm_config()
# Returns: {"api_key": "...", "base_url": "...", "model": "..."}

# Get ComfyUI configuration as dict
comfyui = config_manager.get_comfyui_config()
```

**Sources:** [pixelle_video/config/manager.py:109-146]()

---

## Environment Variable Overrides

While `config.yaml` is the primary source of truth, the system is designed to allow environment variable overrides in specific contexts, such as the `ComfyBaseService` which checks for `COMFYUI_BASE_URL` and `RUNNINGHUB_API_KEY`.

### Configuration Priority Order

Configuration values are typically resolved using the following priority:

1. **Function Parameters**: Explicit overrides passed to service methods.
2. **Environment Variables**: OS-level variables (e.g., `COMFYUI_BASE_URL`).
3. **config.yaml**: Persistent settings managed by `ConfigManager`.
4. **Hardcoded Defaults**: Values defined in `pixelle_video/config/schema.py`.

**Sources:** [pixelle_video/config/schema.py:22-89](), [pixelle_video/config/loader.py:35-38]()

---

## Configuration Hot-Reload

The configuration system supports hot-reload, particularly in the Web UI. When settings are updated and saved via the UI, the `ConfigManager` instance is updated, and the underlying YAML file is rewritten.

### Web UI Implementation

The Web UI provides an "Advanced Settings" component that renders the current configuration and allows for real-time updates and testing.

```mermaid
sequenceDiagram
    participant UI as "web/components/settings.py"
    participant CM as "ConfigManager"
    participant LLMUtil as "pixelle_video/utils/llm_util.py"
    participant File as "config.yaml"
    
    UI->>CM: get_llm_config()
    CM-->>UI: Current LLM Settings
    
    Note over UI: User clicks "Test Connection"
    UI->>LLMUtil: test_llm_connection(api_key, base_url)
    LLMUtil-->>UI: Success/Failure
    
    Note over UI: User clicks "Save"
    UI->>CM: set_llm_config(...)
    UI->>CM: set_comfyui_config(...)
    UI->>CM: save()
    CM->>File: save_config_dict()
    
    Note over UI: System Reruns
    UI->>CM: reload()
```

**Sources:** [web/components/settings.py:24-155](), [pixelle_video/config/manager.py:71-78](), [pixelle_video/utils/llm_util.py:73-107]()

### LLM Connection Testing

Before saving, the UI uses `test_llm_connection` from `pixelle_video/utils/llm_util.py` to verify that the provided `api_key` and `base_url` can reach an OpenAI-compatible `/v1/models` endpoint.

**Sources:** [pixelle_video/utils/llm_util.py:24-70](), [web/components/settings.py:154-155]()

---

## Configuration Updates and Persistence

The configuration system supports runtime updates with automatic validation and persistence.

### Update Mechanism

The `update()` method performs a deep merge of configuration changes to ensure nested values are correctly updated without wiping sibling keys.

```python
# Deep merge implementation in manager.py
def deep_merge(base: dict, updates: dict) -> dict:
    for key, value in updates.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            deep_merge(base[key], value)
        else:
            base[key] = value
    return base
```

**Sources:** [pixelle_video/config/manager.py:80-100]()

### Save Operations

Configuration changes are persisted to `config.yaml` using `save_config_dict` which utilizes `yaml.dump` with `allow_unicode=True`.

**Sources:** [pixelle_video/config/manager.py:76-78](), [pixelle_video/config/loader.py:50-64]()

---

## Default Values and Validation

The configuration system defines sensible defaults and enforces validation rules through Pydantic.

### Default Configuration Values

| Configuration Path | Default Value | Validation Rules |
|-------------------|---------------|------------------|
| `llm.api_key` | `""` | String |
| `llm.base_url` | `""` | String |
| `llm.model` | `""` | String |
| `comfyui.comfyui_url` | `"http://127.0.0.1:8188"` | String |
| `comfyui.runninghub_concurrent_limit` | `1` | Integer (1-10) |
| `comfyui.tts.inference_mode` | `"local"` | String |
| `comfyui.tts.local.speed` | `1.2` | Float (0.5-2.0) |
| `template.default_template` | `"1080x1920/default.html"` | Must exist on disk |

**Sources:** [pixelle_video/config/schema.py:22-113](), [config.example.yaml:5-67]()

### Validation Methods

The `PixelleVideoConfig` class provides logic to check if essential services are configured:

```python
def is_llm_configured(self) -> bool:
    """Check if LLM is properly configured"""
    return bool(
        self.llm.api_key and self.llm.api_key.strip() and
        self.llm.base_url and self.llm.base_url.strip() and
        self.llm.model and self.llm.model.strip()
    )
```

**Sources:** [pixelle_video/config/schema.py:98-108]()

---

## Summary

The Pixelle-Video configuration management system provides:

- **Type-Safe Access**: Pydantic models ensure type safety and validation [pixelle_video/config/schema.py:22-113]()
- **Singleton Pattern**: Global configuration access through `config_manager` [pixelle_video/config/__init__.py:37]()
- **Hierarchical Structure**: Nested configuration models for different subsystems (LLM, ComfyUI, Templates) [pixelle_video/config/schema.py:91-96]()
- **Persistence**: YAML-based storage with atomic save operations [pixelle_video/config/loader.py:50-64]()
- **UI Integration**: Streamlit components for interactive configuration and testing [web/components/settings.py:24-155]()

**Sources:** [pixelle_video/config/schema.py:1-113](), [pixelle_video/config/manager.py:1-171](), [pixelle_video/config/loader.py:1-64]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user-guide/templates.md](docs/en/user-guide/templates.md)
- [docs/images/1080x1920/image_simple_line_drawing.jpg](docs/images/1080x1920/image_simple_line_drawing.jpg)
- [docs/images/1080x1920/image_simple_line_drawing_en.jpg](docs/images/1080x1920/image_simple_line_drawing_en.jpg)
- [docs/images/1920x1080/image_film.jpg](docs/images/1920x1080/image_film.jpg)
- [docs/images/1920x1080/image_film_en.jpg](docs/images/1920x1080/image_film_en.jpg)
- [docs/zh/user-guide/templates.md](docs/zh/user-guide/templates.md)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [templates/1080x1080/image_minimal_framed.html](templates/1080x1080/image_minimal_framed.html)
- [templates/1080x1920/image_blur_card.html](templates/1080x1920/image_blur_card.html)
- [templates/1080x1920/image_book.html](templates/1080x1920/image_book.html)
- [templates/1080x1920/image_cartoon.html](templates/1080x1920/image_cartoon.html)
- [templates/1080x1920/image_default.html](templates/1080x1920/image_default.html)
- [templates/1080x1920/image_elegant.html](templates/1080x1920/image_elegant.html)
- [templates/1080x1920/image_excerpt.html](templates/1080x1920/image_excerpt.html)
- [templates/1080x1920/image_fashion_vintage.html](templates/1080x1920/image_fashion_vintage.html)
- [templates/1080x1920/image_healing.html](templates/1080x1920/image_healing.html)
- [templates/1080x1920/image_health_preservation.html](templates/1080x1920/image_health_preservation.html)
- [templates/1080x1920/image_life_insights.html](templates/1080x1920/image_life_insights.html)
- [templates/1080x1920/image_life_insights_light.html](templates/1080x1920/image_life_insights_light.html)
- [templates/1080x1920/image_long_text.html](templates/1080x1920/image_long_text.html)
- [templates/1080x1920/image_psychology_card.html](templates/1080x1920/image_psychology_card.html)
- [templates/1080x1920/image_satirical_cartoon.html](templates/1080x1920/image_satirical_cartoon.html)
- [templates/1080x1920/image_simple_line_drawing.html](templates/1080x1920/image_simple_line_drawing.html)
- [templates/1080x1920/video_healing.html](templates/1080x1920/video_healing.html)
- [templates/1920x1080/image_book.html](templates/1920x1080/image_book.html)
- [templates/1920x1080/image_film.html](templates/1920x1080/image_film.html)
- [templates/1920x1080/image_full.html](templates/1920x1080/image_full.html)
- [web/app.py](web/app.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)

</details>



The Template System provides HTML-based visual layouts for video frames in Pixelle-Video. Templates define how narration text, titles, and AI-generated media are arranged and styled in each video frame. The system supports multiple aspect ratios, automatic type detection, and extensibility through custom templates.

This document covers template organization, structure, and usage. For information about the frame rendering process that uses these templates, see [HTML Frame Generation](5.5). For details on the complete frame processing pipeline, see [Frame Processing](5.4).

---

## Template Organization

### Directory Structure

Templates are organized in a two-tier directory structure based on video dimensions. The system utilizes a resource resolution mechanism that merges built-in templates with user-provided custom templates.

```
templates/
├── 1080x1920/          # Portrait (9:16) - TikTok, Instagram Stories
│   ├── static_*.html   # Static style templates
│   ├── image_*.html    # Image generation templates
│   └── video_*.html    # Video generation templates
├── 1920x1080/          # Landscape (16:9) - YouTube, Bilibili
│   └── image_*.html
└── 1080x1080/          # Square (1:1) - Instagram Feed
    └── image_*.html
```

The system also supports custom template directories at `data/templates/` with identical structure, which take precedence over default templates.

**Template Resolution Priority Diagram**

```mermaid
graph TB
    subgraph "Template_Resolution_Priority"
        Custom["data/templates/<br/>Custom Templates<br/>(User-provided)"]
        Default["templates/<br/>Default Templates<br/>(Built-in)"]
        Custom -->|"Priority 1"| Result["Resolved Template Path"]
        Default -->|"Priority 2"| Result
    end
    
    subgraph "Size_Directories"
        Result --> Portrait["1080x1920/<br/>Portrait/Vertical"]
        Result --> Landscape["1920x1080/<br/>Landscape/Horizontal"]
        Result --> Square["1080x1080/<br/>Square"]
    end
    
    subgraph "Template_Files_by_Type"
        Portrait --> Static["static_*.html<br/>No AI media"]
        Portrait --> Image["image_*.html<br/>AI images"]
        Portrait --> Video["video_*.html<br/>AI videos"]
    end
```

**Sources:** [pixelle_video/utils/template_util.py:102-118](), [pixelle_video/utils/template_util.py:162-171](), [docs/zh/user-guide/templates.md:304-316]()

### Template Discovery and Resolution

The system scans both default and custom directories to build a unified template catalog. Functions in `template_util.py` manage the lifecycle of finding and parsing these resources.

| Function | Purpose | Example |
|----------|---------|---------|
| `list_available_sizes()` | List all aspect ratios | `['1080x1920', '1920x1080', '1080x1080']` |
| `list_templates_for_size(size)` | List templates for a size | `['static_default.html', 'image_modern.html']` |
| `get_template_full_path(size, name)` | Resolve template path | `'templates/1080x1920/image_default.html'` |
| `parse_template_size(path)` | Extract dimensions from path | `(1080, 1920)` |

**Path Resolution Logic:**

```mermaid
flowchart TD
    Input["Template Input String"]
    
    Input --> Check1{Input is None?}
    Check1 -->|Yes| Default["Use default:<br/>1080x1920/image_default.html"]
    Check1 -->|No| Check2{Contains '/'?}
    
    Check2 -->|No| JustName["Template name only<br/>e.g., 'modern.html'"]
    JustName --> UseDefaultSize["Assume size:<br/>1080x1920"]
    
    Check2 -->|Yes| Check3{Starts with<br/>'templates/' or<br/>'data/templates/'?}
    
    Check3 -->|Yes| Legacy["Legacy full path<br/>Extract size and name"]
    Check3 -->|No| Modern["Modern format<br/>'SIZE/name.html'"]
    
    Legacy --> Parse["Parse size from<br/>path components"]
    Modern --> Parse
    UseDefaultSize --> Parse
    Default --> Parse
    
    Parse --> Search["get_resource_path()<br/>Search custom first,<br/>then default"]
    
    Search --> Found{Found?}
    Found -->|Yes| Return["Return full path"]
    Found -->|No| Error["FileNotFoundError<br/>with available options"]
```

**Sources:** [pixelle_video/utils/template_util.py:33-89](), [pixelle_video/utils/template_util.py:121-171](), [pixelle_video/utils/os_util.py:23-28]()

---

## Template Types and Naming Convention

Templates follow a strict naming convention that determines their behavior and media requirements. This allows the orchestration layer to decide whether to invoke expensive AI generation services.

### Type Prefix System

| Prefix | Type | Media Generation | Use Case |
|--------|------|------------------|----------|
| `static_*.html` | Static | None | Text-only frames, fast generation, zero AI cost |
| `image_*.html` | Image | AI-generated images | Illustrated content, visual storytelling |
| `video_*.html` | Video | AI-generated videos | Dynamic backgrounds, enhanced engagement |

**Type Detection Algorithm:**

```mermaid
flowchart LR
    Input["Template Filename<br/>(e.g., 'image_default.html')"]
    
    Input --> Extract["Extract filename<br/>from path"]
    Extract --> Check1{Starts with<br/>'static_'?}
    
    Check1 -->|Yes| Static["Type: 'static'<br/>No media generation"]
    Check1 -->|No| Check2{Starts with<br/>'video_'?}
    
    Check2 -->|Yes| Video["Type: 'video'<br/>Generate AI video"]
    Check2 -->|No| Check3{Starts with<br/>'image_'?}
    
    Check3 -->|Yes| Image["Type: 'image'<br/>Generate AI image"]
    Check3 -->|No| Fallback["Warning: No prefix<br/>Default to 'image'"]
    
    Fallback --> Image
```

**Sources:** [pixelle_video/utils/template_util.py:403-427](), [docs/en/user-guide/templates.md:285-303]()

---

## Template Structure

### HTML Skeleton and Variables

Templates are standard HTML5 documents rendered using the Jinja2 engine. They support standard variables and a custom Parameter DSL for user-defined fields.

**Core Variable Set:**

| Variable | Description | Example Site |
|----------|-------------|--------------|
| `{{title}}` | Video title | `[templates/1080x1920/image_book.html:107]()` |
| `{{text}}` | Narration text | `[templates/1080x1920/image_book.html:115]()` |
| `{{image}}` | Media asset path | `[templates/1080x1920/image_book.html:24]()` |

**Parameter DSL Syntax:** `{{param_name=default_value}}`

Templates can define custom parameters that the Web UI automatically detects and presents to the user.
*   **Example:** `{{author=@Pixelle.AI}}` in `[templates/1080x1920/image_book.html:116]()`.
*   **Example:** `{{subtitle=作者}}` in `[templates/1080x1920/image_book.html:108]()`.

### Metadata Configuration

Templates use `<meta>` tags to communicate design constraints to the generation pipeline, specifically for AI media dimensions.

| Meta Tag | Purpose | Example |
|----------|---------|---------|
| `template:media-width` | Target width for AI generation | `[templates/1080x1920/image_book.html:5]()` |
| `template:media-height` | Target height for AI generation | `[templates/1080x1920/image_book.html:6]()` |

**Sources:** [templates/1080x1920/image_book.html:1-119](), [templates/1920x1080/image_film.html:181-213]()

---

## UI Integration and Display

The system provides structured metadata for the Streamlit Web UI to handle localization and visual selection.

### Template Display Models

The `TemplateDisplayInfo` class provides computed properties used for filtering and sorting in the UI.

```mermaid
classDiagram
    class TemplateDisplayInfo {
        +str name
        +str size
        +int width
        +int height
        +Literal orientation
        +bool is_standard
    }
    
    class TemplateInfo {
        +str template_path
        +TemplateDisplayInfo display_info
    }
    
    TemplateInfo --> TemplateDisplayInfo
```

**Field Computation Logic:**
*   **Orientation:** Derived from width/height ratio (portrait, landscape, or square).
*   **Standard Flag:** Identifies common resolutions like 1080x1920.

**Sources:** [pixelle_video/utils/template_util.py:173-195](), [pixelle_video/utils/template_util.py:197-247]()

### Localization Support

Template types and help text are localized in `zh_CN.json` and `en_US.json`.

| Key | Chinese | English |
|-----|---------|---------|
| `template.type.static` | 📄 静态样式 | 📄 Static Style |
| `template.type.image` | 🖼️ 生成插图 | 🖼️ Generate Images |
| `template.type.video` | 🎬 生成视频 | 🎬 Generate Videos |

**Sources:** [web/i18n/locales/zh_CN.json:89-95](), [web/i18n/locales/en_US.json:89-95]()

---

## Custom Template Development

Developers can create custom templates by following the standard structure.

**Development Workflow Diagram**

```mermaid
flowchart TD
    Start["Choose starting template<br/>(e.g., image_default.html)"]
    
    Start --> Copy["Copy to data/templates/<br/>WIDTHxHEIGHT/ directory"]
    
    Copy --> EditHTML["Modify HTML structure<br/>and CSS styles"]
    
    EditHTML --> DefineVars["Add Jinja2 variables:<br/>{{title}}, {{text}}, {{image}}"]
    
    DefineVars --> AddParams["Define custom parameters:<br/>{{param_name=default}}"]
    
    AddParams --> SetMeta["Set AI media dimensions:<br/>meta name='template:media-width'"]
    
    SetMeta --> Preview["Test in Web UI<br/>Template Selection section"]
```

**Sources:** [docs/zh/user-guide/templates.md:320-371](), [docs/en/user-guide/templates.md:322-373]()

---

# Page: ComfyUI Workflow System

# ComfyUI Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.yaml](config.example.yaml)
- [docs/en/reference/config-schema.md](docs/en/reference/config-schema.md)
- [docs/en/user-guide/workflows.md](docs/en/user-guide/workflows.md)
- [docs/zh/reference/config-schema.md](docs/zh/reference/config-schema.md)
- [docs/zh/user-guide/workflows.md](docs/zh/user-guide/workflows.md)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/services/image_analysis.py](pixelle_video/services/image_analysis.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [pixelle_video/utils/workflow_util.py](pixelle_video/utils/workflow_util.py)
- [web/components/settings.py](web/components/settings.py)
- [workflows/runninghub/analyse_image.json](workflows/runninghub/analyse_image.json)
- [workflows/runninghub/image_Z-image.json](workflows/runninghub/image_Z-image.json)
- [workflows/selfhost/image_flux.json](workflows/selfhost/image_flux.json)
- [workflows/selfhost/tts_edge.json](workflows/selfhost/tts_edge.json)

</details>



## Purpose and Scope

The ComfyUI Workflow System provides a unified abstraction layer for executing AI media generation workflows through ComfyUI. It handles workflow resolution, execution routing across multiple backends (self-hosted ComfyUI servers and RunningHub cloud API), and workflow management. This system enables services like TTS, Image, and Video generation to use standardized workflow files without managing backend-specific logic.

---

## Architecture Overview

The workflow system consists of three layers: workflow management (scanning and resolution), execution routing (backend selection), and service integration.

**Diagram: ComfyUI Workflow System Architecture**

```mermaid
graph TB
    subgraph Services["Service Layer"]
        TTS["TTSService<br/>tts_*.json"]
        Media["MediaService<br/>image_*.json + video_*.json"]
    end
    
    subgraph WorkflowMgmt["Workflow Management Layer"]
        Scanner["_scan_workflows()<br/>Discovers workflow files"]
        Resolver["_resolve_workflow()<br/>key → workflow_info dict"]
        Parser["_parse_workflow_file()<br/>Extracts metadata"]
    end
    
    subgraph FileSystem["Workflow Files"]
        Selfhost["workflows/selfhost/<br/>Raw ComfyUI JSON"]
        Runninghub["workflows/runninghub/<br/>Wrapper with workflow_id"]
        Custom["data/workflows/<br/>User custom workflows"]
    end
    
    subgraph Execution["Execution Routing"]
        ComfyKit["ComfyKit Instance<br/>Shared, lazy-initialized"]
        SelfhostBackend["Self-hosted ComfyUI<br/>comfyui_url"]
        RunninghubBackend["RunningHub API<br/>runninghub_api_key"]
    end
    
    TTS --> Resolver
    Media --> Resolver
    
    Resolver --> Scanner
    Scanner --> Parser
    
    Parser --> Selfhost
    Parser --> Runninghub
    Parser --> Custom
    
    Resolver --> ComfyKit
    
    ComfyKit -->|"source=selfhost"| SelfhostBackend
    ComfyKit -->|"source=runninghub"| RunninghubBackend
```

Sources: [pixelle_video/config/schema.py:71-80](), [pixelle_video/config/manager.py:127-146]()

---

## ComfyBaseService Class

All workflow-based services inherit from `ComfyBaseService`, which provides common workflow management functionality. Subclasses define service-specific configuration through class attributes.

**Class Attributes:**

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `WORKFLOW_PREFIX` | Filename prefix for filtering | `"tts_"`, `"image_"`, `"video_"` |
| `DEFAULT_WORKFLOW` | Fallback workflow (now unused) | `None` |
| `WORKFLOWS_DIR` | Base directory for workflows | `"workflows"` |

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `_scan_workflows()` | Discover all matching workflow files | `List[Dict[str, Any]]` |
| `_resolve_workflow(workflow)` | Map workflow key to metadata | `Dict[str, Any]` |
| `_parse_workflow_file(path, source)` | Extract workflow metadata from JSON | `Dict[str, Any]` |
| `list_workflows()` | Public API for listing workflows | `List[Dict[str, Any]]` |
| `available` | Get workflow keys only | `List[str]` |

---

## Workflow Organization

Workflows are organized in a hierarchical directory structure with source-based routing.

**Directory Structure:**

```
workflows/                      # Default workflows (version-controlled)
├── selfhost/                   # Self-hosted ComfyUI workflows
│   ├── image_flux.json         # Raw ComfyUI API JSON
│   ├── video_wan2.1_fusionx.json
│   └── tts_edge.json
└── runninghub/                 # RunningHub cloud workflows
    ├── image_flux.json         # Wrapper with workflow_id
    ├── video_wan2.1_fusionx.json
    └── image_Z-image.json      # Simple ID reference
```

**Workflow Key Format:**

Workflows are referenced using the format: `{source}/{filename}`

- `selfhost/image_flux.json` → Uses local ComfyUI at `comfyui_url` [pixelle_video/config/schema.py:73]()
- `runninghub/image_flux.json` → Uses RunningHub API with `runninghub_api_key` [pixelle_video/config/schema.py:75]()

**Custom Workflow Override:**

The system merges workflows from both `workflows/` and `data/workflows/`. Files in `data/workflows/` override same-named files in `workflows/`, allowing users to customize without modifying version-controlled files.

Sources: [config.example.yaml:30-52](), [workflows/selfhost/image_flux.json:1-177](), [workflows/runninghub/image_Z-image.json:1-5]()

---

## Workflow Resolution Process

Workflow resolution transforms a workflow key into a structured metadata dictionary containing execution parameters.

**Diagram: Workflow Resolution Flow**

```mermaid
flowchart TD
    Start["Service calls<br/>_resolve_workflow(key)"]
    CheckKey{"workflow key<br/>provided?"}
    GetDefault["Get default_workflow<br/>from config"]
    Scan["_scan_workflows()<br/>Scan all sources"]
    Match["Find matching<br/>workflow by key"]
    Found{"Match found?"}
    Return["Return workflow_info dict"]
    Error["Raise ValueError<br/>with available list"]
    
    Start --> CheckKey
    CheckKey -->|"None"| GetDefault
    CheckKey -->|"provided"| Scan
    GetDefault --> Scan
    Scan --> Match
    Match --> Found
    Found -->|"Yes"| Return
    Found -->|"No"| Error
```

**Resolution Priority:**

1. Explicit workflow parameter (if provided during call)
2. `default_workflow` from service configuration (e.g., `comfyui.image.default_workflow`) [pixelle_video/config/schema.py:55]()
3. Error if neither available

Sources: [pixelle_video/config/schema.py:35-80](), [config.example.yaml:31-48]()

---

## Workflow File Formats

The system supports two workflow file formats, automatically distinguished by source directory.

**Format 1: Raw ComfyUI Workflow (Selfhost)**

Used for `selfhost/` workflows. Contains the complete ComfyUI workflow JSON as exported from ComfyUI (API Format). It uses `$variable.value` syntax in titles for parameter injection.

```json
{
  "41": {
    "inputs": { "value": 1024 },
    "class_type": "easy int",
    "_meta": { "title": "$width.value" }
  },
  "46": {
    "inputs": { "value": "..." },
    "class_type": "PrimitiveStringMultiline",
    "_meta": { "title": "$prompt.value!" }
  }
}
```
Sources: [workflows/selfhost/image_flux.json:102-145](), [workflows/selfhost/tts_edge.json:23-31]()

**Format 2: Wrapper Format (RunningHub)**

Used for `runninghub/` workflows. Contains a `workflow_id` for cloud execution.

```json
{
  "source": "runninghub",
  "workflow_id": "1995319131513794562"
}
```
Sources: [workflows/runninghub/image_Z-image.json:1-5]()

---

## Execution Routing

Execution routing determines which backend executes a workflow based on its source directory and configuration.

**Diagram: Execution Routing Decision Tree**

```mermaid
flowchart TD
    Start["workflow_info from<br/>_resolve_workflow()"]
    CheckSource{"workflow_info['source']<br/>== 'runninghub'?"}
    CheckID{"Has workflow_id<br/>field?"}
    UseID["workflow_input =<br/>workflow_info['workflow_id']"]
    UsePath["workflow_input =<br/>workflow_info['path']"]
    Execute["kit.execute(workflow_input, params)"]
    Backend["ComfyKit routes to backend"]
    RHBackend["RunningHub API<br/>runninghub_api_key"]
    SHBackend["Self-hosted ComfyUI<br/>comfyui_url"]
    
    Start --> CheckSource
    CheckSource -->|"Yes"| CheckID
    CheckSource -->|"No"| UsePath
    CheckID -->|"Yes"| UseID
    CheckID -->|"No"| UsePath
    UseID --> Execute
    UsePath --> Execute
    Execute --> Backend
    Backend -->|"workflow_id"| RHBackend
    Backend -->|"file path"| SHBackend
```

**Backend Configuration:**

| Workflow Source | Backend | Configuration Key |
|-----------------|---------|-------------------|
| `runninghub` | RunningHub | `runninghub_api_key` [pixelle_video/config/schema.py:75]() |
| `selfhost` | Local Server | `comfyui_url` [pixelle_video/config/schema.py:73]() |

The `runninghub_instance_type` can be set to `"plus"` to request 48GB VRAM instances for demanding workflows. [pixelle_video/config/schema.py:77]()

---

## Configuration Management

Workflow settings are managed via the `ConfigManager` singleton, which provides a unified interface for the Web UI and internal services.

**Workflow Configuration Schema:**

| Config Path | Type | Default | Description |
|-------------|------|---------|-------------|
| `comfyui.tts.default_workflow` | `str` | `selfhost/tts_edge.json` | Default TTS workflow [config.example.yaml:31]() |
| `comfyui.image.default_workflow` | `str` | `runninghub/image_flux.json` | Default image workflow [config.example.yaml:38]() |
| `comfyui.video.default_workflow` | `str` | `runninghub/video_wan2.1_fusionx.json` | Default video workflow [config.example.yaml:48]() |
| `comfyui.image.prompt_prefix` | `str` | `"Minimalist... style"` | Prefix for image prompts [pixelle_video/config/schema.py:56]() |

**Web UI Integration:**

The Web UI allows hot-reloading and updating these settings through `render_advanced_settings` in `web/components/settings.py`. It uses `config_manager.get_comfyui_config()` to populate the UI and `config_manager.set_comfyui_config()` to save changes.

Sources: [pixelle_video/config/manager.py:127-172](), [web/components/settings.py:24-155](), [pixelle_video/config/schema.py:53-80]()

---

# Page: Frame Processing

# Frame Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/models/media.py](pixelle_video/models/media.py)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)

</details>



## Purpose and Scope

This document describes the `FrameProcessor` orchestration system, which processes individual storyboard frames through a complete four-step pipeline: TTS audio generation → media generation (conditional) → HTML frame composition → video segment creation. The `FrameProcessor` coordinates calls to multiple services and manages the sequential transformation of a `StoryboardFrame` data structure from initial narration text to a final video segment file.

For detailed information about HTML template rendering and Chromium-based screenshot generation, see [HTML Frame Generation](5.5). For FFmpeg video operations and segment concatenation, see [Video Processing](5.6). For ComfyUI workflow resolution and execution routing, see [ComfyUI Workflow System](5.3).

## Overview

The `FrameProcessor` class at [pixelle_video/services/frame_processor.py:32-150]() serves as the central orchestrator for frame-level video generation. It receives a `StoryboardFrame` object containing narration text and an optional image prompt, then executes a pipeline that produces a complete video segment (image + audio synchronized as MP4).

**Key Responsibilities:**
- Coordinate sequential service calls (TTS → Media → Compose → Segment) [pixelle_video/services/frame_processor.py:56-59]()
- Manage conditional logic for static/image/video template types [pixelle_video/services/frame_processor.py:75-117]()
- Synchronize video duration with TTS audio duration [pixelle_video/services/frame_processor.py:19-21]()
- Update `StoryboardFrame` state with generated file paths [pixelle_video/services/frame_processor.py:68-70]()
- Report progress through callback interface [pixelle_video/services/frame_processor.py:84-140]()
- Handle media downloads from ComfyUI endpoints [pixelle_video/services/frame_processor.py:415-434]()

**Key Design Pattern:**
The processor implements a **TTS-driven duration model** where the audio duration from TTS determines the target duration for video generation, ensuring perfect synchronization without post-processing padding or trimming [pixelle_video/services/frame_processor.py:19-21]().

Sources: [pixelle_video/services/frame_processor.py:1-447]()

## The FrameProcessor Class

### Initialization and Dependencies

```python
class FrameProcessor:
    def __init__(self, pixelle_video_core):
        self.core = pixelle_video_core
```

The processor receives a `PixelleVideoCore` instance and delegates all service calls through it [pixelle_video/services/frame_processor.py:35-42](). This architecture enables:
- Shared `ComfyKit` instance across all frames [pixelle_video/service.py:144-177]()
- Centralized configuration and API key management [pixelle_video/service.py:111-128]()
- Service lifecycle managed by the core layer [pixelle_video/service.py:179-218]()

**Diagram: FrameProcessor Service Integration**

```mermaid
graph TB
    Pipeline["StandardPipeline<br/>standard.py"]
    FrameProcessor["FrameProcessor<br/>frame_processor.py"]
    Core["PixelleVideoCore<br/>service.py"]
    
    subgraph "Delegated Services"
        TTS["TTSService<br/>core.tts"]
        Media["MediaService<br/>core.media"]
        HTMLGen["HTMLFrameGenerator<br/>frame_html.py"]
        VideoSvc["VideoService<br/>video.py"]
    end
    
    subgraph "External Systems"
        EdgeTTS["Edge TTS<br/>Local synthesis"]
        ComfyUI["ComfyUI<br/>workflows"]
        FFmpeg["FFmpeg<br/>video operations"]
    end
    
    Pipeline -->|"__call__"| FrameProcessor
    FrameProcessor -->|"core.tts()"| Core
    FrameProcessor -->|"core.media()"| Core
    FrameProcessor -->|"generate_frame()"| HTMLGen
    FrameProcessor -->|"create_video_from_image()"| VideoSvc
    
    Core --> TTS
    Core --> Media
    
    TTS -->|"local mode"| EdgeTTS
    TTS -->|"comfyui mode"| ComfyUI
    Media --> ComfyUI
    VideoSvc --> FFmpeg
```

Sources: [pixelle_video/services/frame_processor.py:32-42](), [pixelle_video/service.py:89-102]()

## Four-Step Processing Pipeline

### Pipeline Entry Point

The main processing method `__call__()` at [pixelle_video/services/frame_processor.py:44-150]() executes the four-step pipeline:

```python
async def __call__(
    frame: StoryboardFrame,
    storyboard: 'Storyboard',
    config: StoryboardConfig,
    total_frames: int = 1,
    progress_callback: Optional[Callable[[ProgressEvent], None]] = None
) -> StoryboardFrame
```

**Input Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `frame` | `StoryboardFrame` | Frame to process (contains narration, image_prompt) [pixelle_video/models/storyboard.py:58-62]() |
| `storyboard` | `Storyboard` | Parent storyboard (provides title, metadata) [pixelle_video/models/storyboard.py:94-101]() |
| `config` | `StoryboardConfig` | Configuration (TTS, media workflow, template) [pixelle_video/models/storyboard.py:23-55]() |
| `total_frames` | `int` | Total frame count for progress calculation [pixelle_video/services/frame_processor.py:49]() |
| `progress_callback` | `Callable` | Optional progress reporting function [pixelle_video/services/frame_processor.py:50]() |

**Output:**
Returns the same `StoryboardFrame` object with all path fields populated: `audio_path`, `image_path`/`video_path`, `composed_image_path`, and `video_segment_path` [pixelle_video/services/frame_processor.py:68-70]().

**Diagram: Four-Step Frame Processing Pipeline**

```mermaid
sequenceDiagram
    participant Pipe as "Pipeline"
    participant FP as "FrameProcessor"
    participant Core as "PixelleVideoCore"
    participant HTML as "HTMLFrameGenerator"
    participant Video as "VideoService"
    
    Pipe->>FP: __call__(frame, storyboard, config)
    
    Note over FP: Step 1: Audio Generation
    FP->>Core: tts(text, mode, workflow, voice)
    Core-->>FP: audio_path
    FP->>FP: _get_audio_duration(audio_path)
    
    Note over FP: Step 2: Media Generation (Conditional)
    alt needs_generation
        FP->>Core: media(prompt, workflow, duration)
        Core-->>FP: MediaResult(url, type)
        FP->>FP: _download_media(url)
    end
    
    Note over FP: Step 3: Frame Composition
    FP->>HTML: generate_frame(title, text, image)
    HTML-->>FP: composed_image_path
    
    Note over FP: Step 4: Segment Creation
    FP->>Video: create_video_from_image() OR merge_audio_video()
    Video-->>FP: video_segment_path
    
    FP-->>Pipe: frame (fully populated)
```

Sources: [pixelle_video/services/frame_processor.py:44-150]()

### Step 1: Audio Generation (TTS)

Method: `_step_generate_audio()` at [pixelle_video/services/frame_processor.py:151-195]()

**Purpose:** Generate narration audio using Text-to-Speech and determine frame duration.

**Processing Logic:**
1. Build TTS parameters based on `tts_inference_mode` ("local" or "comfyui") [pixelle_video/services/frame_processor.py:163-188]().
2. Call `core.tts()` with narration text and parameters [pixelle_video/services/frame_processor.py:191]().
3. Probe the resulting audio file using `ffmpeg.probe()` to extract exact duration [pixelle_video/services/frame_processor.py:408-410]().
4. Store duration in `frame.duration`, which becomes the timing source for the frame [pixelle_video/services/frame_processor.py:412]().

Sources: [pixelle_video/services/frame_processor.py:151-195](), [pixelle_video/services/frame_processor.py:398-413]()

### Step 2: Media Generation (Conditional)

Method: `_step_generate_media()` at [pixelle_video/services/frame_processor.py:197-266]()

**Purpose:** Generate AI media (image or video) if required by template.

**Conditional Execution Logic:**
- `needs_generation`: True if `frame.image_prompt` is provided [pixelle_video/services/frame_processor.py:78]().
- `has_existing_media`: True if `image_path` or `video_path` is already set (Asset-based workflow) [pixelle_video/services/frame_processor.py:77]().
- If neither, media generation is skipped (Static templates) [pixelle_video/services/frame_processor.py:114-117]().

**TTS-Driven Duration:**
For video workflows, the audio duration from Step 1 is passed as the target video duration [pixelle_video/services/frame_processor.py:225-227]().

Sources: [pixelle_video/services/frame_processor.py:197-266](), [pixelle_video/services/frame_processor.py:75-117]()

### Step 3: Frame Composition

Method: `_step_compose_frame()` at [pixelle_video/services/frame_processor.py:268-331]()

**Purpose:** Render HTML template to image, combining media with text overlays.

**Processing Flow:**
1. Resolve template path from `config.frame_template` [pixelle_video/services/frame_processor.py:276-278]().
2. Create `HTMLFrameGenerator` instance [pixelle_video/services/frame_processor.py:302-307]().
3. Call `generator.generate_frame()` with title, narration, and media path [pixelle_video/services/frame_processor.py:317-324]().
4. Result is saved to `frame.composed_image_path` [pixelle_video/services/frame_processor.py:328]().

Sources: [pixelle_video/services/frame_processor.py:268-331]()

### Step 4: Video Segment Creation

Method: `_step_create_video_segment()` at [pixelle_video/services/frame_processor.py:333-396]()

**Purpose:** Create final MP4 segment by combining composed frame with audio.

**Branching Logic:**
- **Video Media**: Uses `VideoService.overlay_image_on_video()` to put the HTML overlay on the AI video, then `merge_audio_video()` to add the TTS narration [pixelle_video/services/frame_processor.py:349-377]().
- **Image Media/Static**: Uses `VideoService.create_video_from_image()` to create a video from the static composed frame and TTS audio [pixelle_video/services/frame_processor.py:379-389]().

Sources: [pixelle_video/services/frame_processor.py:333-396]()

## Data Flow and State Transitions

The `StoryboardFrame` progresses through several states during processing.

**Diagram: StoryboardFrame State Transitions**

```mermaid
stateDiagram-v2
    [*] --> Initial: Created by Pipeline
    Initial: narration: str<br/>image_prompt: str
    
    Initial --> AfterTTS: Step 1: TTS
    AfterTTS: + audio_path: str<br/>+ duration: float
    
    AfterTTS --> AfterMedia: Step 2: Media
    AfterMedia: + media_type: str<br/>+ image_path | video_path
    
    AfterMedia --> AfterCompose: Step 3: Compose
    AfterCompose: + composed_image_path: str
    
    AfterCompose --> Complete: Step 4: Segment
    Complete: + video_segment_path: str
    
    Complete --> [*]
```

Sources: [pixelle_video/models/storyboard.py:58-78](), [pixelle_video/services/frame_processor.py:44-149]()

## Progress Tracking

The processor reports progress via `ProgressEvent` at [pixelle_video/services/frame_processor.py:84-140]().

| Step | Action | Progress (with media) | Progress (static) |
|------|--------|-----------------------|-------------------|
| 1 | `audio` | 0.00 | 0.00 |
| 2 | `media` | 0.25 | N/A |
| 3 | `compose` | 0.50 | 0.33 |
| 4 | `video` | 0.75 | 0.67 |

Sources: [pixelle_video/services/frame_processor.py:84-140](), [pixelle_video/models/progress.py:1-40]() (implied)

## Integration Points

The `FrameProcessor` acts as the primary glue between the pipeline and the atomic services.

**Diagram: Component Integration Map**

```mermaid
graph TB
    subgraph "Pipelines"
        Standard["StandardPipeline<br/>standard.py"]
        Asset["AssetBasedPipeline<br/>asset_based.py"]
    end
    
    subgraph "Orchestrator"
        FP["FrameProcessor<br/>frame_processor.py"]
    end
    
    subgraph "Services"
        Core["PixelleVideoCore<br/>service.py"]
        HTML["HTMLFrameGenerator<br/>frame_html.py"]
        Video["VideoService<br/>video.py"]
    end
    
    Standard --> FP
    Asset --> FP
    
    FP --> Core
    FP --> HTML
    FP --> Video
```

Sources: [pixelle_video/services/frame_processor.py:32-447](), [pixelle_video/service.py:94](), [pixelle_video/pipelines/standard.py:214-221]() (implied)

---

# Page: HTML Frame Generation

# HTML Frame Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user-guide/templates.md](docs/en/user-guide/templates.md)
- [docs/zh/user-guide/templates.md](docs/zh/user-guide/templates.md)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pyproject.toml](pyproject.toml)
- [templates/1080x1920/image_excerpt.html](templates/1080x1920/image_excerpt.html)
- [templates/1080x1920/image_health_preservation.html](templates/1080x1920/image_health_preservation.html)
- [templates/1080x1920/image_life_insights_light.html](templates/1080x1920/image_life_insights_light.html)
- [templates/1920x1080/image_book.html](templates/1920x1080/image_book.html)
- [uv.lock](uv.lock)

</details>



The HTML Frame Generation system renders HTML templates into frame images using Chromium-based screenshot functionality. This component bridges the gap between styled HTML templates and the PNG images required for video composition. It provides variable substitution, custom parameter support via a DSL, and template metadata parsing to enable flexible, user-customizable video frame designs.

For information about the broader frame processing pipeline (TTS → Media → Compose → Segment), see [Frame Processing](#5.4). For details on template organization and naming conventions, see [Template System](#5.2).

---

## Overview

The `HTMLFrameGenerator` class ([pixelle_video/services/frame_html.py:39-532]()) is the central component responsible for:

- Loading HTML template files with embedded CSS ([pixelle_video/services/frame_html.py:111-121]()).
- Parsing custom template parameters using DSL syntax: `{{param:type=default}}` ([pixelle_video/services/frame_html.py:173-242]()).
- Extracting template metadata from `<meta>` tags (media dimensions) ([pixelle_video/services/frame_html.py:123-154]()).
- Performing variable substitution with a custom replacement engine ([pixelle_video/services/frame_html.py:289-328]()).
- Converting local image paths to `file://` URLs for Chromium compatibility ([pixelle_video/services/frame_html.py:452-465]()).
- Rendering HTML to PNG images using the `playwright` library for reliable headless browser rendering ([pixelle_video/services/frame_html.py:16-26](), [pixelle_video/services/frame_html.py:428-532]()).
- Applying workarounds for Chromium screenshot cropping bugs ([pixelle_video/services/frame_html.py:56-61]()).

The generator is invoked by `FrameProcessor` during the "Compose Frame" step of the video generation pipeline ([pixelle_video/services/frame_processor.py:268-331]()).

**Sources:** [pixelle_video/services/frame_html.py:39-532](), [pixelle_video/services/frame_processor.py:268-331]()

---

## Architecture

### Component Relationships

```mermaid
graph TB
    subgraph "Frame Processing Pipeline"
        FP["FrameProcessor<br/>frame_processor.py"]
    end
    
    subgraph "HTML Frame Generation"
        HFG["HTMLFrameGenerator<br/>frame_html.py:39"]
        PW["Playwright<br/>playwright library"]
        Chrome["Chromium<br/>Headless browser"]
    end
    
    subgraph "Template System"
        Templates["Template Files<br/>templates/{size}/{name}.html"]
        TUtil["template_util.py<br/>resolve_template_path()"]
        TSizeParser["parse_template_size()"]
    end
    
    subgraph "Output"
        PNG["Frame PNG Image<br/>output/{task_id}/frames/"]
    end
    
    FP -->|"_compose_frame_html()"| HFG
    FP -->|"resolve_template_path()"| TUtil
    
    TUtil -->|"returns path"| Templates
    
    HFG -->|"_load_template()"| Templates
    HFG -->|"parse_template_size()"| TSizeParser
    HFG -->|"_get_browser()"| PW
    HFG -->|"generate_frame()"| PW
    
    PW -->|"screenshot()"| Chrome
    Chrome -->|"PNG file"| PNG
    
    HFG -->|"crop workaround"| PNG
```

**Diagram: HTML Frame Generation Architecture**

The `FrameProcessor` calls `HTMLFrameGenerator.generate_frame()` to compose frames ([pixelle_video/services/frame_processor.py:321-331]()). The generator loads templates, parses metadata, performs variable substitution, and delegates PNG rendering to `Playwright`, which manages Chromium in headless mode ([pixelle_video/services/frame_html.py:428-532]()).

**Sources:** [pixelle_video/services/frame_processor.py:290-331](), [pixelle_video/services/frame_html.py:39-74](), [pixelle_video/services/frame_html.py:428-532]()

---

## Rendering Pipeline

### HTML to Image Flow

```mermaid
flowchart TD
    Start["generate_frame() called"] --> LoadTemplate["Load Template<br/>_load_template()"]
    
    LoadTemplate --> ParseSize["Parse Size<br/>parse_template_size()"]
    ParseSize --> ParseMeta["Parse Meta Tags<br/>_parse_media_size_from_meta()"]
    
    ParseMeta --> ConvertPath["Convert Image Path<br/>Local → file:// URL"]
    ConvertPath --> BuildContext["Build Context Dict<br/>title, text, image, ext"]
    
    BuildContext --> ReplaceParams["Replace Parameters<br/>_replace_parameters()"]
    
    ReplaceParams --> EnsureBrowser["Ensure Browser<br/>_get_browser()"]
    
    EnsureBrowser --> Screenshot["New Page & Screenshot<br/>page.screenshot()"]
    
    Screenshot --> CropWorkaround["Crop Image<br/>Remove CHROMIUM_HEIGHT_OFFSET"]
    
    CropWorkaround --> Output["Return PNG Path"]
    
    style ReplaceParams fill:#f9f9f9
    style Screenshot fill:#f9f9f9
    style CropWorkaround fill:#f9f9f9
```

**Diagram: HTML Frame Rendering Pipeline**

The rendering pipeline involves template loading, metadata parsing, variable substitution, and Chromium screenshot capture ([pixelle_video/services/frame_html.py:428-532]()). A post-processing crop step compensates for a Chromium bug where screenshots are incorrectly sized at the bottom ([pixelle_video/services/frame_html.py:56-61]()).

**Sources:** [pixelle_video/services/frame_html.py:428-532](), [pixelle_video/services/frame_html.py:56-61]()

---

## Template Variable System

### Variable Substitution

The generator supports standard variables and custom parameters:

| Variable Type | Syntax | Description | Auto-Injected |
|--------------|---------|-------------|---------------|
| **Standard** | `{{title}}` | Video title | Yes |
| **Standard** | `{{text}}` | Frame narration text | Yes |
| **Standard** | `{{image}}` | Image/video path | Yes |
| **Standard** | `{{index}}` | Frame index (1-based) | Yes |
| **Custom** | `{{param:type=default}}` | User-defined parameter | No |

Standard variables are automatically populated from the storyboard context ([pixelle_video/services/frame_processor.py:306-329]()). Custom parameters use the DSL syntax.

**Variable Population Code:**

```python
# From frame_processor.py:306-329
context = {
    "title": storyboard.title,
    "text": frame.narration,
    "image": media_path,
}

ext = {
    "index": frame.index + 1,
}

if config.template_params:
    ext.update(config.template_params)

context.update(ext)
```

**Sources:** [pixelle_video/services/frame_html.py:467-480](), [pixelle_video/services/frame_processor.py:306-329]()

---

## Parameter DSL

### Syntax and Semantics

The generator implements a custom Domain-Specific Language (DSL) for template parameters ([pixelle_video/services/frame_html.py:173-194]()):

```
{{param_name:type=default_value}}
```

| Component | Description | Optional | Example |
|-----------|-------------|----------|---------|
| `param_name` | Variable name (starts with letter/underscore) | No | `author`, `accent_color` |
| `type` | Data type (`text`, `number`, `color`, `bool`) | Yes (default: `text`) | `:color`, `:bool` |
| `default_value` | Default value if not provided | Yes | `=Pixelle.AI`, `=#ff0000` |

### Supported Types

```mermaid
graph LR
    DSL["DSL Parameter<br/>{{param:type=default}}"]
    
    DSL --> Text["text<br/>String value"]
    DSL --> Number["number<br/>int or float"]
    DSL --> Color["color<br/>Hex color code"]
    DSL --> Bool["bool<br/>true/false"]
    
    Text --> TextDefault["Default: empty string"]
    Number --> NumberDefault["Default: 0"]
    Color --> ColorDefault["Default: #000000"]
    Bool --> BoolDefault["Default: false"]
```

**Parsing Implementation:**

The DSL parser uses regex pattern matching ([pixelle_video/services/frame_html.py:203-242]()):

```python
# Pattern: \{\{([a-zA-Z_][a-zA-Z0-9_]*)(?::([a-z]+))?(?:=([^}]+))?\}\}
```

**Example Template Usage:**

```html
<!-- From templates/1080x1920/image_excerpt.html:135-138 -->
<div class="author">——{{author=Pixelle.AI}}</div>
<div class="signature">{{signature=@Pixelle.AI}}</div>
```

**Sources:** [pixelle_video/services/frame_html.py:173-242](), [templates/1080x1920/image_excerpt.html:135-138]()

---

## Template Metadata

### Meta Tag Specifications

Templates embed configuration metadata in HTML `<meta>` tags ([pixelle_video/services/frame_html.py:123-154]()):

```html
<meta name="template:media-width" content="1024">
<meta name="template:media-height" content="1024">
<meta name="viewport" content="width=1080, height=1920">
```

| Meta Tag | Purpose | Parsed By | Default |
|----------|---------|-----------|---------|
| `template:media-width` | AI-generated media width | `_parse_media_size_from_meta()` | 1024 |
| `template:media-height` | AI-generated media height | `_parse_media_size_from_meta()` | 1024 |

The `get_media_size()` method ([pixelle_video/services/frame_html.py:156-171]()) extracts these dimensions for configuring ComfyUI workflows.

**Sources:** [pixelle_video/services/frame_html.py:123-171](), [templates/1080x1920/image_excerpt.html:6-7]()

---

## Chromium Integration

### Playwright Browser Management

The generator uses `playwright` for browser lifecycle management ([pixelle_video/services/frame_html.py:244-287]()).

```mermaid
graph TD
    Start["_get_browser()"] --> PlaywrightCheck{"_playwright exists?"}
    
    PlaywrightCheck -->|No| InitPW["async_playwright().start()"]
    PlaywrightCheck -->|Yes| BrowserCheck{"_browser exists?"}
    
    InitPW --> BrowserCheck
    
    BrowserCheck -->|No| Launch["playwright.chromium.launch()"]
    BrowserCheck -->|Yes| Return["Return _browser"]
    
    Launch --> Return
```

**Browser Flags:**

The generator launches Chromium with specific flags for headless environments ([pixelle_video/services/frame_html.py:270-276]()):
- `--no-sandbox`
- `--disable-setuid-sandbox`
- `--disable-dev-shm-usage`
- `--disable-gpu`

**Sources:** [pixelle_video/services/frame_html.py:244-287]()

---

## Chromium Screenshot Bug Workaround

### The Problem

Chromium has a known behavior where screenshots can be cropped at the bottom. The system defines a constant offset to compensate ([pixelle_video/services/frame_html.py:56-61]()).

### The Solution

The generator renders a larger canvas and then crops back to the target size ([pixelle_video/services/frame_html.py:482-532]()):

```python
# Constant definition (frame_html.py:61)
CHROMIUM_HEIGHT_OFFSET = 87

# Set viewport size with offset (frame_html.py:492)
await page.set_viewport_size({
    "width": self.width, 
    "height": self.height + self.CHROMIUM_HEIGHT_OFFSET
})

# Crop final image (frame_html.py:522-524)
with Image.open(output_path) as img:
    cropped_img = img.crop((0, 0, self.width, self.height))
    cropped_img.save(output_path)
```

**Sources:** [pixelle_video/services/frame_html.py:56-61](), [pixelle_video/services/frame_html.py:482-532]()

---

## Linux Dependencies

### Runtime Verification

The generator verifies the existence of `fontconfig` and system fonts on Linux environments to ensure text renders correctly ([pixelle_video/services/frame_html.py:76-109]()).

```python
# From frame_html.py:84-101
result = subprocess.run(['fc-list'], capture_output=True, timeout=2)
if result.returncode != 0:
    logger.warning("fontconfig not found or not working properly.")
elif not result.stdout:
    logger.warning("No fonts detected by fontconfig.")
```

**Required Packages:**
- `fontconfig`
- `fonts-liberation`
- `fonts-noto-cjk`

**Sources:** [pixelle_video/services/frame_html.py:18-26](), [pixelle_video/services/frame_html.py:76-109]()

---

## Template Size Resolution

Template dimensions are extracted from the directory structure of the template file path ([pixelle_video/services/frame_html.py:70]()).

```mermaid
flowchart LR
    Path["templates/1080x1920/default.html"] --> Parse["parse_template_size()"]
    Parse --> Extract["Extract '1080x1920'"]
    Extract --> Return["Return (1080, 1920)"]
    Return --> Init["self.width, self.height"]
```

**Sources:** [pixelle_video/services/frame_html.py:69-70](), [pixelle_video/utils/template_util.py:36]()

---

## Image Path Conversion

To ensure Chromium can load local assets, paths are converted to absolute `file://` URIs ([pixelle_video/services/frame_html.py:452-465]()).

```python
# From frame_html.py:452-465
if image and not image.startswith(('http://', 'https://', 'data:', 'file://')):
    image_path = Path(image)
    if not image_path.is_absolute():
        image_path = Path.cwd() / image
    
    if image_path.exists():
        image = image_path.as_uri()
```

**Sources:** [pixelle_video/services/frame_html.py:452-465]()

---

## Parameter Parsing and Replacement

The generator uses a two-phase processing approach for parameters:

1.  **Discovery**: `parse_template_parameters()` scans the HTML for DSL placeholders and returns a schema for UI generation ([pixelle_video/services/frame_html.py:181-242]()).
2.  **Substitution**: `_replace_parameters()` replaces placeholders with actual values or defaults before rendering ([pixelle_video/services/frame_html.py:289-328]()).

**Preset Parameters**: The system reserves `title`, `text`, `image`, and `index`, which cannot be used as custom DSL parameter names ([pixelle_video/services/frame_html.py:204]()).

**Sources:** [pixelle_video/services/frame_html.py:181-328]()

---

# Page: Video Processing

# Video Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bgm/default.mp3](bgm/default.mp3)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)
- [pixelle_video/utils/os_util.py](pixelle_video/utils/os_util.py)

</details>



## Purpose and Scope

This document covers the video processing subsystem in Pixelle-Video, which handles all FFmpeg-based video operations including concatenation, audio merging, background music addition, and video composition. The `VideoService` class provides a high-level interface for common video processing tasks required during the final assembly of generated videos.

For information about frame-level rendering (HTML to image), see [HTML Frame Generation](#5.5). For the orchestration of TTS → Media → Compose → Segment operations, see [Frame Processing](#5.4). For resource path management, see [Resource and Path Management](#5.7).

## VideoService Architecture

The `VideoService` class ([pixelle_video/services/video.py:64-891]()) serves as the central video compositor, providing methods for common video processing operations. It is instantiated by pipelines during the post-production phase after individual frame segments have been generated.

```mermaid
graph TB
    subgraph "Pipeline Post-Production"
        FrameProcessor["FrameProcessor<br/>Generates frame segments"]
        VideoService["VideoService<br/>Final assembly"]
    end
    
    subgraph "VideoService Operations"
        Concat["concat_videos()<br/>Merge segments"]
        Merge["merge_audio_video()<br/>Audio synchronization"]
        BGM["add_bgm()<br/>Background music"]
        ImgToVid["create_video_from_image()<br/>Static frame conversion"]
        Overlay["overlay_image_on_video()<br/>HTML overlay composition"]
    end
    
    subgraph "FFmpeg Layer"
        FFmpegPython["ffmpeg-python library"]
        FFmpegBinary["FFmpeg binary<br/>System executable"]
    end
    
    subgraph "Resource Management"
        TaskPaths["get_task_frame_path()<br/>get_task_final_video_path()"]
        BGMPaths["get_resource_path('bgm', ...)<br/>_resolve_bgm_path()"]
    end
    
    FrameProcessor -->|"Segment files"| VideoService
    
    VideoService --> Concat
    VideoService --> Merge
    VideoService --> BGM
    VideoService --> ImgToVid
    VideoService --> Overlay
    
    Concat --> FFmpegPython
    Merge --> FFmpegPython
    BGM --> FFmpegPython
    ImgToVid --> FFmpegPython
    Overlay --> FFmpegPython
    
    FFmpegPython --> FFmpegBinary
    
    VideoService --> TaskPaths
    VideoService --> BGMPaths
    
    TaskPaths --> OutputFiles["output/{task_id}/frames/<br/>output/{task_id}/final.mp4"]
    BGMPaths --> BGMFiles["bgm/*.mp3<br/>data/bgm/*.mp3"]
```

**Sources:** [pixelle_video/services/video.py:64-891](), [pixelle_video/utils/os_util.py:200-326]()

## Core Video Operations

The `VideoService` provides five primary operations, each designed for a specific video processing task:

| Method | Purpose | Input | Output | Re-encodes Video |
|--------|---------|-------|--------|------------------|
| `concat_videos()` | Merge multiple video segments | List of MP4 files | Single MP4 | Only if using filter method |
| `merge_audio_video()` | Combine video with audio track | Video + audio files | MP4 with synced audio | Yes (for duration adjustment) |
| `add_bgm()` | Mix background music with video audio | Video + BGM file | MP4 with mixed audio | No (stream copy video) |
| `create_video_from_image()` | Convert static image to video | Image + audio | MP4 with image duration = audio | Yes |
| `overlay_image_on_video()` | Composite transparent image over video | Video + overlay image | MP4 with overlay | Yes |

**Sources:** [pixelle_video/services/video.py:103-891]()

### Video Concatenation

The `concat_videos()` method ([pixelle_video/services/video.py:103-178]()) supports two concatenation strategies:

```mermaid
graph LR
    subgraph "Demuxer Method (Fast)"
        Input1["Video files<br/>(identical format)"]
        Filelist["Temporary filelist.txt"]
        Concat1["ffmpeg -f concat -safe 0<br/>-i filelist.txt -c copy output.mp4"]
        Output1["Output video<br/>(no re-encoding)"]
        
        Input1 --> Filelist
        Filelist --> Concat1
        Concat1 --> Output1
    end
    
    subgraph "Filter Method (Compatible)"
        Input2["Video files<br/>(different formats)"]
        FilterComplex["filter_complex:<br/>[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]"]
        Concat2["ffmpeg with concat filter<br/>(re-encodes)"]
        Output2["Output video<br/>(standardized format)"]
        
        Input2 --> FilterComplex
        FilterComplex --> Concat2
        Concat2 --> Output2
    end
```

#### Demuxer Method (Fast)

The demuxer method ([pixelle_video/services/video.py:180-217]()) uses FFmpeg's concat demuxer, which performs stream copy without re-encoding:

- **Requirements**: All videos must have identical resolution, codec, framerate, and audio format
- **Performance**: Very fast (no encoding overhead)
- **Use case**: Concatenating segments from the same rendering pipeline
- **FFmpeg command**: `ffmpeg -f concat -safe 0 -i filelist.txt -c copy output.mp4`

#### Filter Method (Compatible)

The filter method ([pixelle_video/services/video.py:219-264]()) uses FFmpeg's concat filter with re-encoding:

- **Requirements**: None (handles any video format)
- **Performance**: Slower (requires full re-encoding)
- **Use case**: Merging videos from different sources
- **FFmpeg command**: `ffmpeg -i v1.mp4 -i v2.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" output.mp4`

**Sources:** [pixelle_video/services/video.py:103-264]()

### Audio/Video Merging with Duration Intelligence

The `merge_audio_video()` method ([pixelle_video/services/video.py:311-521]()) provides intelligent duration adjustment to prevent common synchronization issues:

```mermaid
flowchart TD
    Start["merge_audio_video()<br/>video, audio, output"]
    
    GetDurations["Get durations:<br/>video_duration = _get_video_duration()<br/>audio_duration = _get_audio_duration()"]
    
    AutoAdjust{auto_adjust_duration<br/>enabled?}
    
    Compare{Compare<br/>durations}
    
    VideoShorter["video < audio<br/>(Avoid black screen)"]
    VideoLonger["video > audio + tolerance<br/>(Trim excess)"]
    VideoAcceptable["0 <= diff <= tolerance<br/>(Keep as-is)"]
    
    Pad["_pad_video_to_duration()<br/>Extend video to match audio"]
    Trim["_trim_video_to_duration()<br/>Cut video to audio length"]
    NoAdjust["No adjustment needed"]
    
    CheckAudio{Video has<br/>audio stream?}
    
    AddAudio["Add audio track<br/>(silent video)"]
    ReplaceAudio{replace_audio<br/>= True?}
    
    Replace["Replace original audio<br/>(use new audio only)"]
    Mix["Mix audio tracks<br/>amix filter"]
    
    Output["Output video<br/>with synchronized audio"]
    
    Start --> GetDurations
    GetDurations --> AutoAdjust
    
    AutoAdjust -->|Yes| Compare
    AutoAdjust -->|No| CheckAudio
    
    Compare --> VideoShorter
    Compare --> VideoLonger
    Compare --> VideoAcceptable
    
    VideoShorter --> Pad
    VideoLonger --> Trim
    VideoAcceptable --> NoAdjust
    
    Pad --> CheckAudio
    Trim --> CheckAudio
    NoAdjust --> CheckAudio
    
    CheckAudio -->|No audio| AddAudio
    CheckAudio -->|Has audio| ReplaceAudio
    
    ReplaceAudio -->|Yes| Replace
    ReplaceAudio -->|No| Mix
    
    AddAudio --> Output
    Replace --> Output
    Mix --> Output
```

#### Duration Adjustment Logic

The method implements three adjustment strategies ([pixelle_video/services/video.py:372-392]()):

1. **Video shorter than audio** (`diff < 0`):
   - **Action**: Pad video to match audio duration
   - **Reason**: Prevents black screen at end
   - **Methods**: `_pad_video_to_duration()` using "freeze" (clone last frame) or "black" (add black frames)

2. **Video significantly longer** (`diff > duration_tolerance`):
   - **Action**: Trim video to match audio duration
   - **Reason**: Removes unnecessary silent video
   - **Default tolerance**: 0.3 seconds
   - **Method**: `_trim_video_to_duration()`

3. **Video slightly longer** (`0 <= diff <= duration_tolerance`):
   - **Action**: Keep as-is
   - **Reason**: Small differences are acceptable
   - **Result**: Video plays fully, slight silence at end

#### Audio Stream Handling

The method automatically detects whether the input video has an audio stream ([pixelle_video/services/video.py:399-469]()):

- **Silent video** (`has_audio_stream() == False`): Adds audio track regardless of `replace_audio` setting
- **Video with audio** + `replace_audio=True`: Removes original audio, uses only new audio
- **Video with audio** + `replace_audio=False`: Mixes both audio tracks using FFmpeg's `amix` filter with configurable volume levels

**Sources:** [pixelle_video/services/video.py:311-521](), [pixelle_video/services/video.py:266-309](), [pixelle_video/services/video.py:892-934]()

## Image to Video Conversion

The `create_video_from_image()` method ([pixelle_video/services/video.py:609-682]()) generates video segments from static images and audio, which is used for frames that don't require animated media:

```mermaid
graph LR
    subgraph "Input"
        Image["Static image<br/>(PNG/JPG)"]
        Audio["Audio narration<br/>(MP3)"]
    end
    
    subgraph "Processing"
        Probe["ffmpeg.probe(audio)<br/>Get audio duration"]
        Loop["Image input with loop=1<br/>(infinite loop)"]
        Combine["Combine with -t flag<br/>(exact duration match)"]
    end
    
    subgraph "Output"
        Video["Video segment<br/>(duration = audio duration)"]
    end
    
    Image --> Loop
    Audio --> Probe
    Probe --> Combine
    Loop --> Combine
    Combine --> Video
```

**Key parameters** ([pixelle_video/services/video.py:609-642]()):
- `image`: Path to static image file
- `audio`: Path to audio file
- `output`: Output video path
- `fps`: Frames per second (default: 30)

**FFmpeg command structure**:
```
ffmpeg -loop 1 -framerate 30 -i image.png -i audio.mp3 -t {audio_duration} \
  -vcodec libx264 -acodec aac -pix_fmt yuv420p -preset medium -crf 23 -b:v 2M output.mp4
```

The `-t` parameter ensures the video duration exactly matches the audio duration, preventing issues where the image might display for too long or too short ([pixelle_video/services/video.py:664]()).

**Sources:** [pixelle_video/services/video.py:609-682]()

## Background Music Integration

The `add_bgm()` method ([pixelle_video/services/video.py:684-768]()) mixes background music with the video's original audio:

```mermaid
flowchart TD
    Input["add_bgm()<br/>video, bgm, output"]
    
    Resolve["_resolve_bgm_path(bgm)<br/>Path resolution"]
    
    ResolveDetail{BGM path type?}
    
    DirectPath["Direct file path<br/>(exists on filesystem)"]
    ResourceName["Filename only<br/>(e.g., 'default.mp3')"]
    
    SearchCustom["Check data/bgm/<br/>(custom override)"]
    SearchDefault["Check bgm/<br/>(default)"]
    
    Loop{loop parameter?}
    
    InfiniteLoop["stream_loop=-1<br/>(repeat until video ends)"]
    Once["stream_loop=0<br/>(play once)"]
    
    Volume["Apply volume filter<br/>volume={bgm_volume}"]
    
    FadeIn{fade_in > 0?}
    
    ApplyFade["afade filter<br/>type='in', duration=fade_in"]
    NoFade["No fade effect"]
    
    Mix["amix filter<br/>inputs=2, duration='first'<br/>Mix original + BGM"]
    
    Output["Output video<br/>vcodec=copy (no re-encode)<br/>acodec=aac"]
    
    Input --> Resolve
    Resolve --> ResolveDetail
    
    ResolveDetail --> DirectPath
    ResolveDetail --> ResourceName
    
    ResourceName --> SearchCustom
    SearchCustom --> SearchDefault
    
    DirectPath --> Loop
    SearchDefault --> Loop
    
    Loop -->|True| InfiniteLoop
    Loop -->|False| Once
    
    InfiniteLoop --> Volume
    Once --> Volume
    
    Volume --> FadeIn
    
    FadeIn -->|Yes| ApplyFade
    FadeIn -->|No| NoFade
    
    ApplyFade --> Mix
    NoFade --> Mix
    
    Mix --> Output
```

### BGM Path Resolution

The `_resolve_bgm_path()` method ([pixelle_video/services/video.py:828-872]()) implements a cascading search strategy:

1. **Direct path check**: If `bgm_path` exists as an absolute or relative path, use it directly
2. **Custom resource check**: Look in `data/bgm/{bgm_path}` (user overrides)
3. **Default resource check**: Look in `bgm/{bgm_path}` (bundled BGM)

**Example usage patterns**:
```python
# Use bundled BGM by filename
service.add_bgm("video.mp4", "default.mp3", "output.mp4")

# Use custom BGM from data directory
service.add_bgm("video.mp4", "custom_music.mp3", "output.mp4")  # Searches data/bgm/

# Use absolute path
service.add_bgm("video.mp4", "/path/to/music.mp3", "output.mp4")
```

### BGM Listing

The `_list_available_bgm()` method ([pixelle_video/services/video.py:874-890]()) merges BGM files from both locations:
- Calls `list_resource_files("bgm")` to get merged list
- Filters to audio extensions: `.mp3`, `.wav`, `.ogg`, `.flac`, `.m4a`, `.aac`
- Returns sorted list for user selection interfaces

**Sources:** [pixelle_video/services/video.py:684-890](), [pixelle_video/utils/os_util.py:330-426]()

## Video Overlay Composition

The `overlay_image_on_video()` method ([pixelle_video/services/video.py:523-607]()) composites a transparent image on top of a video, used when combining AI-generated video backgrounds with HTML-rendered text overlays:

```mermaid
graph TB
    subgraph "Inputs"
        BaseVideo["Base video<br/>(AI-generated)"]
        OverlayImage["Overlay image<br/>(HTML rendered with transparency)"]
    end
    
    subgraph "Scaling Strategy"
        ScaleMode{scale_mode parameter}
        
        Contain["'contain':<br/>Scale video to fit within overlay<br/>(letterbox/pillarbox)"]
        Cover["'cover':<br/>Scale video to fill overlay<br/>(may crop edges)"]
        Stretch["'stretch':<br/>Force exact dimensions<br/>(may distort)"]
        
        ScaleMode --> Contain
        ScaleMode --> Cover
        ScaleMode --> Stretch
    end
    
    subgraph "FFmpeg Filters"
        ContainFilter["scale + pad:<br/>force_original_aspect_ratio=decrease<br/>pad to center"]
        CoverFilter["scale + crop:<br/>force_original_aspect_ratio=increase<br/>crop to fit"]
        StretchFilter["scale:<br/>exact dimensions<br/>(ignores aspect ratio)"]
        
        Contain --> ContainFilter
        Cover --> CoverFilter
        Stretch --> StretchFilter
    end
    
    subgraph "Composition"
        Overlay["ffmpeg.overlay()<br/>Composite overlay on scaled video"]
    end
    
    subgraph "Output"
        ComposedVideo["Final video<br/>(video size = overlay size)"]
    end
    
    BaseVideo --> ScaleMode
    OverlayImage --> ScaleMode
    
    ContainFilter --> Overlay
    CoverFilter --> Overlay
    StretchFilter --> Overlay
    
    Overlay --> ComposedVideo
```

**Scaling modes** ([pixelle_video/services/video.py:569-586]()):

| Mode | Behavior | Use Case | Aspect Ratio Preserved |
|------|----------|----------|------------------------|
| `contain` | Scale video to fit within overlay dimensions, add letterbox/pillarbox if needed | When you want to show entire video without cropping | Yes |
| `cover` | Scale video to fill overlay dimensions, crop edges if needed | When you want no borders, prefer full coverage | Yes |
| `stretch` | Force video to exact overlay dimensions | When exact size match is required | No |

**Sources:** [pixelle_video/services/video.py:523-607]()

## FFmpeg Integration

### Initialization and Validation

The `VideoService` checks for FFmpeg availability on module import ([pixelle_video/services/video.py:44-61]()):

```python
def check_ffmpeg() -> None:
    """Check if FFmpeg is installed on the system"""
    if not shutil.which("ffmpeg"):
        raise RuntimeError(
            "FFmpeg not found. Please install it:\n"
            "  macOS: brew install ffmpeg\n"
            "  Ubuntu/Debian: apt-get install ffmpeg\n"
            "  Windows: https://ffmpeg.org/download.html"
        )

check_ffmpeg()  # Executed on import
```

This ensures that FFmpeg is available before any video operations are attempted, providing clear installation instructions if it's missing.

### FFmpeg-Python Library

The service uses the `ffmpeg-python` library ([pixelle_video/services/video.py:34]()), which provides a Pythonic interface to FFmpeg:

**Advantages of ffmpeg-python**:
- Type-safe Python API for FFmpeg operations
- Automatic command construction
- Stream chaining and filtering
- Error handling with captured stderr

**Example pattern** from `create_video_from_image()` ([pixelle_video/services/video.py:651-675]()):
```python
input_image = ffmpeg.input(image, loop=1, framerate=fps)
input_audio = ffmpeg.input(audio)

(
    ffmpeg
    .output(
        input_image,
        input_audio,
        output,
        t=audio_duration,
        vcodec='libx264',
        acodec='aac',
        # ... additional parameters
    )
    .overwrite_output()
    .run(capture_stdout=True, capture_stderr=True)
)
```

### Error Handling

All FFmpeg operations wrap execution in try-except blocks to capture and report errors ([pixelle_video/services/video.py:211-214](), [pixelle_video/services/video.py:466-469]()):

```python
except ffmpeg.Error as e:
    error_msg = e.stderr.decode() if e.stderr else str(e)
    logger.error(f"FFmpeg error: {error_msg}")
    raise RuntimeError(f"Failed to ...: {error_msg}")
```

This provides:
- Captured stderr output from FFmpeg
- Decoded error messages
- Re-raised as RuntimeError with context
- Logged errors for debugging

**Sources:** [pixelle_video/services/video.py:44-61](), [pixelle_video/services/video.py:34]()

## Video Duration Management

The `VideoService` provides utility methods for querying and adjusting video duration:

### Duration Probing

Two methods probe file duration using FFmpeg's probe functionality:

**`_get_video_duration()`** ([pixelle_video/services/video.py:266-274]()):
```python
def _get_video_duration(self, video: str) -> float:
    try:
        probe = ffmpeg.probe(video)
        duration = float(probe['format']['duration'])
        return duration
    except Exception as e:
        logger.warning(f"Failed to get video duration: {e}")
        return 0.0
```

**`_get_audio_duration()`** ([pixelle_video/services/video.py:276-289]()):
```python
def _get_audio_duration(self, audio: str) -> float:
    try:
        probe = ffmpeg.probe(audio)
        duration = float(probe['format']['duration'])
        return duration
    except Exception as e:
        # Fallback: estimate based on file size
        file_size = os.path.getsize(audio)
        estimated_duration = file_size / 2000  # Assume ~16kbps MP3
        return max(1.0, estimated_duration)
```

Note the fallback estimation in `_get_audio_duration()` using file size heuristics (assumes ~16kbps MP3 encoding).

### Duration Adjustment Operations

Two complementary methods handle duration mismatches:

**`_pad_video_to_duration()`** ([pixelle_video/services/video.py:936-980]()):
- Extends video to target duration
- Strategies: "freeze" (clone last frame) or "loop" (repeat video)
- Prevents black screen when audio is longer than video
- Returns path to padded temporary video file

**`_trim_video_to_duration()`** ([pixelle_video/services/video.py:982-1019]()):
- Cuts video to target duration using `-t` parameter
- Removes excess silent video when video is longer than audio
- Returns path to trimmed temporary video file

Both methods use `_get_unique_temp_path()` ([pixelle_video/services/video.py:808-826]()) to generate unique temporary file paths with UUID prefixes, preventing conflicts in concurrent operations:

```python
def _get_unique_temp_path(self, prefix: str, original_filename: str) -> str:
    unique_id = uuid.uuid4().hex[:8]
    return get_temp_path(f"{prefix}_{unique_id}_{original_filename}")
```

**Sources:** [pixelle_video/services/video.py:266-289](), [pixelle_video/services/video.py:808-826](), [pixelle_video/services/video.py:936-1019]()

## Integration with Pipeline Post-Production

The `VideoService` is used by pipelines during post-production to assemble final videos:

```mermaid
sequenceDiagram
    participant Pipeline
    participant FrameProcessor
    participant VideoService
    participant TaskDir as "output/{task_id}/"
    
    Note over Pipeline: Frame processing complete
    
    Pipeline->>FrameProcessor: get_segment_paths()
    FrameProcessor-->>Pipeline: ["frames/01_segment.mp4",<br/>"frames/02_segment.mp4", ...]
    
    Pipeline->>VideoService: concat_videos(segments, final_no_bgm.mp4)
    VideoService->>TaskDir: Read segment files
    VideoService->>VideoService: _concat_demuxer() or _concat_filter()
    VideoService->>TaskDir: Write concatenated video
    VideoService-->>Pipeline: final_no_bgm.mp4
    
    alt BGM requested
        Pipeline->>VideoService: add_bgm(final_no_bgm.mp4, bgm_path, final.mp4)
        VideoService->>VideoService: _resolve_bgm_path()
        VideoService->>VideoService: Mix audio with amix filter
        VideoService->>TaskDir: Write final.mp4
        VideoService-->>Pipeline: final.mp4
        Pipeline->>TaskDir: Delete final_no_bgm.mp4
    end
    
    Pipeline->>Pipeline: update_metadata()
    Pipeline-->>Pipeline: Video generation complete
```

**Typical pipeline usage pattern** in post-production:

1. **Collect segment paths**: Get all `frames/XX_segment.mp4` files
2. **Concatenate**: Use `concat_videos()` with demuxer method (fast, no re-encode)
3. **Add BGM** (optional): Use `add_bgm()` to mix background music
4. **Finalize**: Copy to output location, update metadata

**Example from StandardPipeline** (conceptual):
```python
# Post-production phase
segment_paths = [
    get_task_frame_path(task_id, i, "segment") 
    for i in range(len(storyboard.frames))
]

video_service = VideoService()

# Concatenate segments
temp_video = get_task_path(task_id, "temp_no_bgm.mp4")
video_service.concat_videos(segment_paths, temp_video, method="demuxer")

# Add BGM if configured
if storyboard.config.bgm:
    final_video = get_task_final_video_path(task_id)
    video_service.add_bgm(
        temp_video, 
        storyboard.config.bgm, 
        final_video,
        bgm_volume=storyboard.config.bgm_volume
    )
    os.unlink(temp_video)  # Clean up temp file
```

**Sources:** [pixelle_video/services/video.py:103-178](), [pixelle_video/utils/os_util.py:278-308]()

## Video Codec Settings

The `VideoService` uses consistent codec settings across operations to ensure compatibility and quality:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `vcodec` | `libx264` | H.264 video codec (universal compatibility) |
| `acodec` | `aac` | AAC audio codec (universal compatibility) |
| `pix_fmt` | `yuv420p` | Pixel format (ensures browser compatibility) |
| `preset` | `medium` | Encoding speed/quality tradeoff |
| `crf` | `23` | Constant Rate Factor (quality level, lower = better) |
| `audio_bitrate` | `192k` | Audio bitrate (high quality) |
| `b:v` | `2M` | Video bitrate (used in some methods) |

**Notes**:
- Stream copy (`vcodec='copy'`) is used when possible to avoid re-encoding (e.g., BGM addition)
- Re-encoding is required for duration adjustments, overlays, and image-to-video conversion
- The `preset='medium'` balances encoding speed with file size
- `crf=23` is considered "visually lossless" for most content

**Sources:** [pixelle_video/services/video.py:456-459](), [pixelle_video/services/video.py:593-597](), [pixelle_video/services/video.py:666-671]()

## Temporary File Management

Video processing operations that modify video (padding, trimming, black frame generation) create temporary files to avoid overwriting inputs:

```mermaid
graph TB
    subgraph "Temporary File Strategy"
        Operation["Video operation<br/>(pad/trim/adjust)"]
        
        GetUnique["_get_unique_temp_path()<br/>prefix + UUID + filename"]
        
        TempDir["temp/ directory<br/>(auto-created)"]
        
        Process["Perform FFmpeg operation<br/>on input → temp file"]
        
        Return["Return temp file path<br/>to caller"]
        
        Cleanup["Caller responsible<br/>for cleanup"]
    end
    
    subgraph "Example: Trim Operation"
        Trim["_trim_video_to_duration()"]
        TrimPath["temp/trimmed_a3f2d8c1_video.mp4"]
        MergeUsage["merge_audio_video()<br/>uses trimmed file"]
        Delete["Cleanup temp file"]
    end
    
    Operation --> GetUnique
    GetUnique --> TempDir
    TempDir --> Process
    Process --> Return
    Return --> Cleanup
    
    Trim --> TrimPath
    TrimPath --> MergeUsage
    MergeUsage --> Delete
```

**Temporary file naming** ([pixelle_video/services/video.py:808-826]()):
```
temp/{prefix}_{uuid}_{original_filename}

Examples:
- temp/trimmed_a3f2d8c1_video.mp4
- temp/padded_7b9e4f22_video.mp4
- temp/black_pad_c1d8e9f3_frame.mp4
```

**UUID usage**: 8-character hex UUID prevents conflicts when multiple operations run concurrently on the same input file.

**Cleanup responsibility**: Methods that create temporary files return the path but don't delete it. The calling code must handle cleanup:
```python
# Example cleanup pattern
trimmed_video = self._trim_video_to_duration(video, target_duration)
try:
    # Use trimmed_video for further processing
    self.merge_audio_video(trimmed_video, audio, output)
finally:
    if os.path.exists(trimmed_video):
        os.unlink(trimmed_video)
```

**Sources:** [pixelle_video/services/video.py:808-826](), [pixelle_video/services/video.py:892-1019](), [pixelle_video/utils/os_util.py:82-105]()

## Error Handling and Diagnostics

### FFmpeg Error Capture

All video operations capture FFmpeg stderr output for diagnostic purposes:

```python
try:
    (
        ffmpeg
        .output(...)
        .run(capture_stdout=True, capture_stderr=True)
    )
except ffmpeg.Error as e:
    error_msg = e.stderr.decode() if e.stderr else str(e)
    logger.error(f"FFmpeg error: {error_msg}")
    raise RuntimeError(f"Operation failed: {error_msg}")
```

The captured stderr contains:
- FFmpeg version and configuration
- Input file information
- Encoding progress
- Error messages with timestamps
- Warnings about codec compatibility

### Common Error Scenarios

| Error Type | Cause | Solution |
|------------|-------|----------|
| `RuntimeError: FFmpeg not found` | FFmpeg not installed or not in PATH | Install FFmpeg (see [pixelle_video/services/video.py:44-57]()) |
| `RuntimeError: Failed to concatenate videos` | Format mismatch in demuxer mode | Use `method="filter"` instead |
| `FileNotFoundError: BGM file not found` | Invalid BGM path | Check available BGM with `_list_available_bgm()` |
| `RuntimeError: Failed to probe video` | Corrupted or invalid video file | Verify input file with `ffmpeg -i file.mp4` |
| `RuntimeError: Failed to merge audio and video` | Audio/video encoding issue | Check FFmpeg stderr output in logs |

### Logging and Debugging

The service uses `loguru` logger ([pixelle_video/services/video.py:35]()) for diagnostic output:

**Log levels used**:
- `logger.info()`: Operation start/completion, parameter values
- `logger.debug()`: Detailed information (durations, file paths, FFmpeg commands)
- `logger.success()`: Successful completion of operations
- `logger.warning()`: Non-fatal issues (probe failures, fallback behavior)
- `logger.error()`: Fatal errors before raising exceptions

**Example log output**:
```
[INFO] Concatenating 3 videos using demuxer method
[DEBUG] Created filelist: /tmp/tmpxyz.txt
[SUCCESS] Videos concatenated successfully: output/task_id/final.mp4
```

**Sources:** [pixelle_video/services/video.py:44-61](), [pixelle_video/services/video.py:211-214](), [pixelle_video/services/video.py:35]()

---

# Page: Resource and Path Management

# Resource and Path Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/video.py](api/schemas/video.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)
- [pixelle_video/utils/os_util.py](pixelle_video/utils/os_util.py)

</details>



## Purpose and Scope

This document describes the resource and path management system in Pixelle-Video, which provides reliable path resolution across different deployment scenarios (development, Docker, Windows portable). The system handles:

- **Root path resolution** using the `PIXELLE_VIDEO_ROOT` environment variable.
- **Task directory organization** for video generation outputs and persistence.
- **Resource file resolution** with custom override support (BGM, templates, workflows).
- **Path utility functions** for consistent file access and conversion to URLs.

For template-specific path resolution and metadata, see [Template System](#5.2). For workflow resolution, see [ComfyUI Workflow System](#5.3).

Sources: [pixelle_video/utils/os_util.py:1-494](), [pixelle_video/services/persistence.py:1-58]()

---

## Root Path Resolution System

### Environment Variable: `PIXELLE_VIDEO_ROOT`

The entire path management system depends on the `PIXELLE_VIDEO_ROOT` environment variable, which must point to the project root directory [pixelle_video/utils/os_util.py:27-44](). This is critical for reliable operation across all deployment modes.

**Deployment-Specific Setup:**

| Deployment Mode | How `PIXELLE_VIDEO_ROOT` is Set |
|-----------------|----------------------------------|
| **Windows Portable** | Set by `start.bat` before launching: `set "PIXELLE_VIDEO_ROOT=%PROJECT_ROOT%"` |
| **Docker** | Set in Dockerfile or docker-compose: `ENV PIXELLE_VIDEO_ROOT=/app` |
| **Development** | Typically not set; falls back to `Path.cwd()` [pixelle_video/utils/os_util.py:44-44]() |

### Root Path Resolution Flow

The system checks for the environment variable first, validating its existence on the filesystem before falling back to the current working directory.

```mermaid
graph TB
    Call["get_pixelle_video_root_path()"]
    CheckEnv{"PIXELLE_VIDEO_ROOT<br/>environment variable<br/>exists?"}
    ValidPath{"Path exists<br/>on filesystem?"}
    UseEnv["Return resolved<br/>environment path"]
    UseCwd["Return Path.cwd()<br/>(fallback)"]
    
    Call --> CheckEnv
    CheckEnv -->|Yes| ValidPath
    CheckEnv -->|No| UseCwd
    ValidPath -->|Yes| UseEnv
    ValidPath -->|No| UseCwd
    
    UseEnv --> Example1["Example:<br/>/app/Pixelle-Video<br/>(Docker)"]
    UseCwd --> Example2["Example:<br/>/home/user/projects/pixelle-video<br/>(Development)"]
```

### Path Utility Functions

All path utilities build on top of `get_pixelle_video_root_path()` and ensure target directories exist where necessary [pixelle_video/utils/os_util.py:47-59]().

| Function | Purpose | Example Return Value |
|----------|---------|---------------------|
| `get_root_path(*paths)` | Join paths relative to root [pixelle_video/utils/os_util.py:62-80]() | `/app/Pixelle-Video/templates/1080x1920/default.html` |
| `get_temp_path(*paths)` | Get temp directory paths (ensures existence) [pixelle_video/utils/os_util.py:82-106]() | `/app/Pixelle-Video/temp/audio.mp3` |
| `get_data_path(*paths)` | Get data directory paths (ensures existence) [pixelle_video/utils/os_util.py:108-132]() | `/app/Pixelle-Video/data/bgm/happy.mp3` |
| `get_output_path(*paths)` | Get output directory paths (ensures existence) [pixelle_video/utils/os_util.py:134-158]() | `/app/Pixelle-Video/output/20251028_143052_ab3d/` |

Sources: [pixelle_video/utils/os_util.py:27-158]()

---

## Task Directory Management

### Task ID Generation

Each video generation task receives a unique task ID with format: `{timestamp}_{random_hex}` [pixelle_video/utils/os_util.py:202-217]().

```python
def create_task_id() -> str:
    """Format: {timestamp}_{random_hex} (Example: 20251028_143052_ab3d)"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    random_suffix = f"{random.randint(0, 0xFFFF):04x}"
    return f"{timestamp}_{random_suffix}"
```

### Task Directory Structure

Each task gets an isolated directory under `output/{task_id}/` [pixelle_video/utils/os_util.py:219-255](). The `PersistenceService` manages structured JSON data within these directories [pixelle_video/services/persistence.py:32-41]().

```mermaid
graph TB
    subgraph "output/20251028_143052_ab3d/"
        Final["final.mp4<br/>(Final video)"]
        Metadata["metadata.json<br/>(Task history & status)"]
        Storyboard["storyboard.json<br/>(Frame data & prompts)"]
        FramesDir["frames/<br/>(Intermediate assets)"]
    end
    
    subgraph "frames/"
        F1["01_audio.mp3"]
        F2["01_image.png"]
        F3["01_composed.png"]
        F4["01_segment.mp4"]
        More["..."]
    end
    
    FramesDir --> F1
    FramesDir --> F2
    FramesDir --> F3
    FramesDir --> F4
    FramesDir --> More
```

### Frame File Naming Convention

Frame files use 1-based indexing for human readability [pixelle_video/utils/os_util.py:277-302]():

| File Type | Extension | Pattern | Example |
|-----------|-----------|---------|---------|
| **Audio (TTS)** | `.mp3` | `{index:02d}_audio.mp3` | `01_audio.mp3` |
| **AI Media** | `.png`/`.mp4`| `{index:02d}_image.png` | `01_image.png` |
| **Composed Frame** | `.png` | `{index:02d}_composed.png` | `01_composed.png` |
| **Video Segment** | `.mp4` | `{index:02d}_segment.mp4` | `01_segment.mp4` |

Sources: [pixelle_video/utils/os_util.py:200-326](), [pixelle_video/services/persistence.py:28-85]()

---

## Resource Resolution System

### Custom Override Mechanism

Pixelle-Video supports a two-tier resource system where user customizations in the `data/` directory take precedence over system defaults [pixelle_video/utils/os_util.py:328-361]().

**Search Priority:**
1. **`data/{resource_type}/*`** (custom overrides)
2. **`{resource_type}/*`** (system defaults)

```mermaid
graph LR
    Request["get_resource_path('bgm', 'happy.mp3')"]
    CheckCustom{"File exists in<br/>data/bgm/happy.mp3?"}
    CheckDefault{"File exists in<br/>bgm/happy.mp3?"}
    ReturnCustom["Return:<br/>data/bgm/happy.mp3"]
    ReturnDefault["Return:<br/>bgm/happy.mp3"]
    Error["Raise:<br/>FileNotFoundError"]
    
    Request --> CheckCustom
    CheckCustom -->|Yes| ReturnCustom
    CheckCustom -->|No| CheckDefault
    CheckDefault -->|Yes| ReturnDefault
    CheckDefault -->|No| Error
```

### Resource Types and Listing

The system handles three primary resource types [pixelle_video/utils/os_util.py:364-411]():

| Resource Type | Default Location | Custom Location | Purpose |
|---------------|------------------|-----------------|---------|
| **`bgm`** | `bgm/` | `data/bgm/` | Audio files for background music |
| **`templates`** | `templates/` | `data/templates/` | HTML frame templates |
| **`workflows`** | `workflows/` | `data/workflows/` | ComfyUI workflow JSON files |

The `list_resource_files` function merges files from both locations, ensuring that if a filename exists in both, the custom version is the only one returned [pixelle_video/utils/os_util.py:413-455]().

Sources: [pixelle_video/utils/os_util.py:328-493](), [api/routers/resources.py:32-34]()

---

## URL Conversion and API Access

For the REST API to provide accessible links to generated files, the system converts local filesystem paths into URLs using the `path_to_url` utility [api/routers/video.py:34-85]().

```python
def path_to_url(request: Request, file_path: str) -> str:
    """
    Converts absolute/relative output paths to API URLs.
    Example: output/20251205_233630/final.mp4 
             -> http://host:8000/api/files/20251205_233630/final.mp4
    """
    # ... logic to extract relative path after 'output' ...
    base_url = str(request.base_url).rstrip('/')
    return f"{base_url}/api/files/{file_path}"
```

This ensures that clients (Web UI, mobile apps) can stream the generated video directly from the `VideoGenerateResponse` [api/schemas/video.py:102-109]().

Sources: [api/routers/video.py:34-85](), [api/schemas/video.py:102-109]()

---

## Integration with Video Generation Pipeline

### Path Usage Flow in StandardPipeline

The `StandardPipeline` orchestrates asset creation across these managed directories [pixelle_video/pipelines/standard.py:78-105]().

```mermaid
graph TB
    Start["StandardPipeline.setup_environment()"]
    CreateDir["create_task_output_dir()"]
    TaskDir["Task Dir: output/{task_id}/"]
    
    Produce["produce_assets() Loop"]
    subgraph "FrameProcessor Orchestration"
        FP["FrameProcessor()"]
        TTS["TTS Output -> 01_audio.mp3"]
        Media["Media Output -> 01_image.png"]
        HTML["HTML Render -> 01_composed.png"]
        Seg["FFmpeg Segment -> 01_segment.mp4"]
    end
    
    Post["post_production()"]
    Concat["VideoService.concat_videos()"]
    BGM["get_resource_path('bgm', ...)"]
    
    Final["finalize()"]
    Persist["PersistenceService.save_task_metadata()"]
    
    Start --> CreateDir --> TaskDir --> Produce
    Produce --> FP
    FP --> TTS --> Media --> HTML --> Seg
    Produce --> Post
    Post --> Concat
    Concat --> BGM
    Post --> Final
    Final --> Persist
```

### Code Entity Mapping

| Code Entity | Role in Path Management | File Reference |
|-------------|-------------------------|----------------|
| `create_task_output_dir` | Creates the physical task folder structure | [pixelle_video/utils/os_util.py:219-255]() |
| `get_task_frame_path` | Generates paths for intermediate assets (audio, image, etc.) | [pixelle_video/utils/os_util.py:277-302]() |
| `PersistenceService` | Manages `metadata.json` and `storyboard.json` within task dirs | [pixelle_video/services/persistence.py:28-58]() |
| `VideoService` | Resolves BGM paths and performs concatenation | [pixelle_video/services/video.py:103-111]() |
| `path_to_url` | Converts filesystem results to reachable API endpoints | [api/routers/video.py:34-85]() |

Sources: [pixelle_video/pipelines/standard.py:78-435](), [pixelle_video/utils/os_util.py:219-302](), [pixelle_video/services/persistence.py:28-58]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreate.sh](.devcontainer/postCreate.sh)
- [.devcontainer/postStart.sh](.devcontainer/postStart.sh)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)

</details>



This document provides an overview of deployment strategies for Pixelle-Video, covering the three primary deployment methods and their common infrastructure requirements. Pixelle-Video supports flexible deployment across development and production environments through Docker containerization, Windows portable packages, and source installation.

For detailed step-by-step instructions for each deployment method, see:
- Docker deployment: [Docker Deployment](#6.1)
- Windows portable package: [Windows Portable Package](#6.2)
- Source installation: [Source Installation](#6.3)
- Production best practices: [Production Considerations](#6.4)

For configuration details, see [Configuration Basics](#2.3) and [Configuration Management](#5.1).

---

## Deployment Methods Overview

Pixelle-Video provides three deployment strategies optimized for different use cases:

| Method | Best For | Isolation | Setup Complexity | Platform Support |
|--------|----------|-----------|------------------|------------------|
| **Docker** | Production, multi-service, cloud | Complete (containers) | Medium | Linux, macOS, Windows |
| **Windows Portable** | End users, zero-config | Process-level | Minimal (one-click) | Windows 10/11 64-bit |
| **Source Installation** | Development, customization | Virtual environment | High (manual deps) | Linux, macOS, Windows |

### Docker Deployment

Docker deployment provides complete isolation through containerization, running separate API and Web UI services with shared volumes for configuration and output.

**Key characteristics:**
- Multi-service architecture with separate API (`pixelle-video-api`) and Web (`pixelle-video-web`) containers [docker-compose.yml:36-37](), [docker-compose.yml:76-77]()
- Shared volumes for `config.yaml`, `data/`, and `output/` directories [docker-compose.yml:49-56](), [docker-compose.yml:91-98]()
- Health checks and automatic restart policies [docker-compose.yml:61-67](), [docker-compose.yml:105-111]()
- Support for China mirrors via `USE_CN_MIRROR` build argument [Dockerfile:8](), [docker-compose.yml:40-42]()

**Entry point:** [docker-compose.yml:1-122]()

### Windows Portable Package

Windows portable package provides zero-configuration deployment with embedded Python runtime, FFmpeg binaries, and launcher scripts. Users simply extract and run `start.bat`.

**Key characteristics:**
- Embedded Python 3.11 runtime with pre-installed dependencies [packaging/windows/config/build_config.yaml:10-12]()
- Portable FFmpeg binaries in `tools/ffmpeg/bin/` [packaging/windows/config/build_config.yaml:17-19]()
- Single-click launcher via `start.bat`
- Automatic port selection for multiple instances
- `PIXELLE_VIDEO_ROOT` environment variable automatically set

**Build process:** [packaging/windows/build.py:1-691]()

### Source Installation

Source installation provides maximum flexibility for development and customization, using `uv` package manager for dependency management.

**Key characteristics:**
- Manual dependency installation using `uv sync` [devcontainer/postCreate.sh:52]()
- Direct access to source code for modification
- Hot-reload support for development
- Manual FFmpeg and Chromium installation required [devcontainer/postCreate.sh:29](), [devcontainer/postCreate.sh:56]()

**Entry points:** [start_web.bat:1-42](), [start_web.sh:1-10]()

Sources: [Dockerfile:1-84](), [docker-compose.yml:1-122](), [packaging/windows/build.py:50-98](), [packaging/windows/templates/start.bat:1-43](), [start_web.bat:1-42](), [devcontainer/postCreate.sh:29](), [devcontainer/postCreate.sh:52](), [devcontainer/postCreate.sh:56]()

---

## Deployment Architecture

```mermaid
graph TB
    subgraph Docker["Docker Deployment"]
        DockerCompose["docker-compose.yml<br/>Multi-service orchestration"]
        Dockerfile["Dockerfile<br/>python:3.11-slim base"]
        
        DockerCompose --> APIContainer["pixelle-video-api<br/>Port 8000<br/>FastAPI"]
        DockerCompose --> WebContainer["pixelle-video-web<br/>Port 8501<br/>Streamlit"]
        
        APIContainer --> SharedVolumes["Shared Volumes"]
        WebContainer --> SharedVolumes
        
        SharedVolumes --> ConfigYaml["config.yaml<br/>Configuration"]
        SharedVolumes --> DataDir["data/<br/>Custom resources"]
        SharedVolumes --> OutputDir["output/<br/>Generated videos"]
    end
    
    subgraph Windows["Windows Portable Package"]
        BuildScript["packaging/windows/build.py<br/>Package builder"]
        
        BuildScript --> PythonEmbed["python/python311/<br/>Embedded Python 3.11"]
        BuildScript --> FFmpegPortable["tools/ffmpeg/bin/<br/>Portable FFmpeg"]
        BuildScript --> AppCode["Pixelle-Video/<br/>Application code"]
        
        StartBat["start.bat<br/>Launcher script"] --> SetEnv["Set PIXELLE_VIDEO_ROOT<br/>Set PATH for Python+FFmpeg"]
        SetEnv --> LaunchStreamlit["python.exe -m streamlit run"]
    end
    
    subgraph Source["Source Installation"]
        UVSync["uv sync<br/>Install dependencies"]
        
        StartWebBat["start_web.bat or<br/>start_web.sh"]
        
        StartWebBat --> UVRun["uv run streamlit run<br/>web/app.py"]
        
        ManualFFmpeg["System FFmpeg<br/>apt/brew/chocolatey"]
        ManualChrome["System Chromium<br/>For html2image"]
    end
    
    subgraph Common["Common Infrastructure"]
        RootPath["PIXELLE_VIDEO_ROOT<br/>Environment variable"]
        ResourceSystem["Resource Resolution<br/>data/* overrides defaults"]
        ConfigManagement["Configuration<br/>config.yaml hot-reload"]
        
        RootPath --> OSUtil["pixelle_video/utils/os_util.py<br/>get_pixelle_video_root_path()"]
        OSUtil --> ResourceSystem
    end
    
    Docker --> Common
    Windows --> Common
    Source --> Common
    
    style DockerCompose fill:#f9f9f9
    style StartBat fill:#f9f9f9
    style UVSync fill:#f9f9f9
    style RootPath fill:#fff3cd
```

**Deployment Method Characteristics**

This diagram illustrates the three deployment methods and their shared infrastructure:

- **Docker**: Uses containerized services defined in `docker-compose.yml`, with volumes mounting `config.yaml`, `data/`, and `output/` directories [docker-compose.yml:49-56](), [docker-compose.yml:91-98]()
- **Windows Portable**: Built by `build.py`, bundles embedded Python and FFmpeg, sets `PIXELLE_VIDEO_ROOT` in `start.bat` [packaging/windows/build.py:603-659](), [packaging/windows/templates/start.bat:22]()
- **Source**: Uses `uv` for dependency management, requires manual system dependency installation [devcontainer/postCreate.sh:52]()

All methods converge on common infrastructure: the `PIXELLE_VIDEO_ROOT` environment variable for path resolution, resource override system (`data/*` takes precedence over defaults), and configuration hot-reload.

Sources: [docker-compose.yml:1-122](), [Dockerfile:1-84](), [packaging/windows/templates/start.bat:1-43](), [pixelle_video/utils/os_util.py:27-44](), [pixelle_video/utils/os_util.py:330-377](), [packaging/windows/build.py:603-659](), [devcontainer/postCreate.sh:52]()

---

## Critical Environment Variable: PIXELLE_VIDEO_ROOT

The `PIXELLE_VIDEO_ROOT` environment variable is **critical** for reliable path resolution across all deployment methods. It defines the project root directory and is used by all path utilities.

### How It Works

```mermaid
graph LR
    subgraph "Path Resolution Flow"
        AppCode["Application Code<br/>Requests resource path"]
        
        GetRootPath["get_pixelle_video_root_path()<br/>os_util.py:27-44"]
        
        CheckEnv{"PIXELLE_VIDEO_ROOT<br/>environment variable<br/>set?"}
        
        UseEnv["Use env var path<br/>Reliable, explicit"]
        UseCwd["Fallback to cwd()<br/>Development only"]
        
        ResolveResource["get_resource_path()<br/>os_util.py:330-377"]
        
        CheckCustom{"Resource exists in<br/>data/*?"}
        
        UseCustom["Use custom resource<br/>data/resource"]
        UseDefault["Use default resource<br/>resource/"]
        
        AppCode --> GetRootPath
        GetRootPath --> CheckEnv
        CheckEnv -->|Yes| UseEnv
        CheckEnv -->|No| UseCwd
        UseEnv --> ResolveResource
        UseCwd --> ResolveResource
        
        ResolveResource --> CheckCustom
        CheckCustom -->|Yes| UseCustom
        CheckCustom -->|No| UseDefault
    end
    
    style CheckEnv fill:#fff3cd
    style UseEnv fill:#d4edda
    style UseCwd fill:#f8d7da
```

**Path Resolution Architecture**

The `PIXELLE_VIDEO_ROOT` environment variable determines the base path for all resource resolution. When set (recommended for all deployments), it provides reliable, explicit path resolution. When not set, the system falls back to `cwd()` which only works reliably in development environments.

Resources are then resolved with a two-tier priority system: custom resources in `data/*` override default resources in the root directory.

Sources: [pixelle_video/utils/os_util.py:27-44](), [pixelle_video/utils/os_util.py:330-377]()

### Environment Variable Configuration by Deployment Method

| Deployment Method | How PIXELLE_VIDEO_ROOT is Set | Configuration File |
|-------------------|--------------------------------|-------------------|
| **Docker** | Automatically set via container `WORKDIR=/app` | [Dockerfile:11]() |
| **Windows Portable** | Set by `start.bat` to `%~dp0Pixelle-Video` | [packaging/windows/templates/start.bat:22]() |
| **Source Installation** | Must be manually exported or set in shell profile | User responsibility |

### Code Implementation

The path resolution system is implemented in `os_util.py`:

**Primary function:**
```python
def get_pixelle_video_root_path() -> str:
    """Get Pixelle-Video root path using environment variable"""
    env_root = os.environ.get("PIXELLE_VIDEO_ROOT")
    if env_root and Path(env_root).exists():
        return str(Path(env_root).resolve())
    return str(Path.cwd())  # Fallback for development
```

**Usage in resource resolution:**
```python
def get_resource_path(resource_type: Literal["bgm", "templates", "workflows"], 
                     *paths: str) -> str:
    """Get resource path with custom override support
    
    Priority: data/{resource_type}/*paths > {resource_type}/*paths
    """
    custom_path = get_data_path(resource_type, *paths)  # Uses PIXELLE_VIDEO_ROOT
    default_path = get_root_path(resource_type, *paths)  # Uses PIXELLE_VIDEO_ROOT
    
    if os.path.exists(custom_path):
        return custom_path
    if os.path.exists(default_path):
        return default_path
    raise FileNotFoundError(...)
```

Sources: [pixelle_video/utils/os_util.py:27-44](), [pixelle_video/utils/os_util.py:330-377](), [Dockerfile:11](), [packaging/windows/templates/start.bat:22]()

---

## Resource Override System

Pixelle-Video implements a two-tier resource resolution system that allows custom resources to override defaults without modifying the core installation.

### Resource Priority

```
Priority 1 (Highest): data/{resource_type}/*
Priority 2 (Default):  {resource_type}/*
```

This enables users to:
- Add custom background music without modifying `bgm/`
- Create custom templates without modifying `templates/`
- Define custom workflows without modifying `workflows/`

### Resource Types and Locations

| Resource Type | Default Location | Custom Override Location | Purpose |
|---------------|------------------|--------------------------|---------|
| `bgm` | `bgm/*.mp3` | `data/bgm/*.mp3` | Background music files |
| `templates` | `templates/{size}/*.html` | `data/templates/{size}/*.html` | HTML frame templates |
| `workflows` | `workflows/{target}/*.json` | `data/workflows/{target}/*.json` | ComfyUI workflow definitions |

### Docker Volume Mounting

In Docker deployments, the `data/` directory is mounted as a volume, persisting custom resources across container restarts:

```yaml
volumes:
  - ./config.yaml:/app/config.yaml
  - ./data:/app/data
  - ./output:/app/output
```

Default resources (`bgm/`, `templates/`, `workflows/`) are baked into the Docker image, while custom resources in `data/` override them at runtime.

Sources: [docker-compose.yml:49-56](), [docker-compose.yml:91-98](), [pixelle_video/utils/os_util.py:330-377](), [pixelle_video/utils/os_util.py:380-427]()

---

## System Dependencies

All deployment methods require the following system dependencies:

### Required Dependencies

| Dependency | Purpose | Installation Method |
|------------|---------|---------------------|
| **Python 3.11+** | Application runtime | Docker: included in image<br/>Windows: embedded in package<br/>Source: manual install |
| **FFmpeg** | Video/audio processing | Docker: `apt-get install ffmpeg`<br/>Windows: bundled in `tools/ffmpeg/bin/`<br/>Source: system package manager |
| **Chromium** | HTML rendering (html2image) | Docker: `playwright install --with-deps chromium`<br/>Windows: uses system Chrome<br/>Source: `uv run playwright install --with-deps chromium` |
| **CJK Fonts** | Chinese/Japanese/Korean text | Docker: `fonts-noto-cjk`<br/>Windows/Source: system fonts |

### Docker System Dependencies

The Dockerfile installs all required system dependencies:

```dockerfile
# Install system dependencies
# - curl: for health checks and downloads
# - ffmpeg: for video/audio processing
# - fonts-noto-cjk: for CJK character support
RUN apt-get update && apt-get install -y \
    curl \
    ffmpeg \
    fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/*
```
Chromium is installed via `playwright install --with-deps chromium` later in the Dockerfile [Dockerfile:54]().

Sources: [Dockerfile:24-28](), [Dockerfile:54]()

### Windows Portable Dependencies

The Windows package builder (`build.py`) downloads and bundles Python and FFmpeg:

**Python embedded distribution:**
- Version: 3.11.9 [packaging/windows/config/build_config.yaml:10]()
- Source: `python.org/ftp/python/` or China mirror [packaging/windows/config/build_config.yaml:11-12]()
- Extracted to: `python/python311/`

**FFmpeg portable:**
- Version: 6.1.1 [packaging/windows/config/build_config.yaml:17]()
- Source: BtbN/FFmpeg-Builds GitHub releases [packaging/windows/config/build_config.yaml:18-19]()
- Extracted to: `tools/ffmpeg/bin/`

The `start.bat` launcher sets the PATH to include both:

```batch
set "PYTHON_HOME=%~dp0python\python311"
set "PATH=%PYTHON_HOME%;%PYTHON_HOME%\Scripts;%~dp0tools\ffmpeg\bin;%PATH%"
```

Sources: [packaging/windows/config/build_config.yaml:9-28](), [packaging/windows/templates/start.bat:10-12](), [packaging/windows/build.py:232-267]()

---

## Configuration Management

All deployment methods share the same configuration system based on `config.yaml`:

### Configuration File Structure

```yaml
llm:
  provider: "openai"
  api_key: "${OPENAI_API_KEY}"
  base_url: "https://api.openai.com/v1"
  model: "gpt-4o"

comfyui:
  selfhost:
    base_url: "http://127.0.0.1:8188"
  runninghub:
    api_key: "${RUNNINGHUB_API_KEY}"
    base_url: "https://cloud.runninghub.ai"

tts:
  method: "edge"  # or "comfyui"
```

### Configuration by Deployment Method

**Docker:**
- Config mounted as volume: `./config.yaml:/app/config.yaml` [docker-compose.yml:49]()
- Edit on host, changes reflected in container immediately
- Web UI can save configuration changes back to mounted file

**Windows Portable:**
- Config located in `Pixelle-Video/config.yaml`
- Created from `config.example.yaml` on first run [docker-start.sh:17-20]()
- Web UI provides configuration interface

**Source Installation:**
- Config in project root: `config.yaml`
- Copy from `config.example.yaml`: `cp config.example.yaml config.yaml`
- Hot-reload supported in Web UI

### Environment Variable Overrides

Configuration values support environment variable substitution using `${VAR_NAME}` syntax:

```yaml
llm:
  api_key: "${OPENAI_API_KEY}"  # Reads from environment
```

This enables:
- Secrets management via environment variables
- Different configurations per deployment environment
- Docker secrets integration

Sources: [docker-compose.yml:49](), [docker-compose.yml:91](), [docker-start.sh:17-20]()

---

## Deployment Decision Guide

```mermaid
graph TD
    Start["Choose Deployment Method"]
    
    Start --> Q1{"Development or<br/>Production?"}
    
    Q1 -->|Development| Q2{"Need to modify<br/>source code?"}
    Q1 -->|Production| Q3{"What platform?"}
    
    Q2 -->|Yes| SourceDev["Source Installation<br/>uv sync + manual deps<br/>Hot-reload enabled"]
    Q2 -->|No| DockerDev["Docker<br/>Fast setup<br/>Isolated environment"]
    
    Q3 -->|"Linux/macOS/Cloud"| DockerProd["Docker Deployment<br/>Multi-service<br/>Auto-restart<br/>Health checks"]
    Q3 -->|"Windows Desktop"| Q4{"Technical user?"}
    
    Q4 -->|"Yes (developer)"| DockerWin["Docker on Windows<br/>or Source Installation"]
    Q4 -->|"No (end user)"| WindowsPortable["Windows Portable<br/>One-click start<br/>Zero config"]
    
    SourceDev --> Setup1["Setup:<br/>1. uv sync<br/>2. Install FFmpeg<br/>3. Install Chromium<br/>4. cp config.example.yaml config.yaml<br/>5. uv run streamlit run web/app.py"]
    
    DockerDev --> Setup2["Setup:<br/>1. cp config.example.yaml config.yaml<br/>2. docker-compose up -d"]
    
    DockerProd --> Setup3["Setup:<br/>1. Configure config.yaml<br/>2. docker-compose up -d<br/>3. Configure reverse proxy<br/>4. Setup monitoring"]
    
    WindowsPortable --> Setup4["Setup:<br/>1. Extract ZIP<br/>2. Double-click start.bat<br/>3. Configure in Web UI"]
    
    DockerWin --> Setup5["Setup:<br/>Docker: docker-compose up -d<br/>Source: uv sync + start"]
    
    style Start fill:#f9f9f9
    style SourceDev fill:#e3f2fd
    style DockerDev fill:#e3f2fd
    style DockerProd fill:#e8f5e9
    style WindowsPortable fill:#fff3e0
    style DockerWin fill:#f3e5f5
```

**Deployment Decision Tree**

This decision tree helps select the appropriate deployment method based on use case, technical expertise, and platform requirements. Development scenarios benefit from source installation for hot-reload or Docker for isolation. Production deployments on servers should use Docker for reliability, while Windows end users should use the portable package for simplicity.

Sources: [docker-compose.yml:1-122](), [packaging/windows/templates/README.txt:1-104](), [start_web.bat:1-42]()

---

## Port Management and Multi-Instance Support

### Default Ports

| Service | Default Port | Override Method |
|---------|--------------|-----------------|
| Web UI (Streamlit) | 8501 | `--server.port` flag or `STREAMLIT_SERVER_PORT` env var [docker-compose.yml:84-85]() |
| API (FastAPI) | 8000 | `--port` flag in startup command [docker-compose.yml:43]() |

### Multi-Instance Support

**Streamlit automatic port selection:**
Streamlit automatically selects the next available port if 8501 is occupied, enabling multiple instances to run simultaneously:

```
First instance:  http://localhost:8501
Second instance: http://localhost:8502
Third instance:  http://localhost:8503
```

This is particularly useful for:
- Running multiple video generation tasks in parallel
- Testing different configurations
- Multi-user scenarios on same machine

**Docker port mapping:**
Docker deployments can map different host ports to avoid conflicts:

```yaml
services:
  web:
    ports:
      - "8501:8501"  # Change left side to use different host port
  api:
    ports:
      - "8000:8000"  # Change left side to use different host port
```

Sources: [docker-compose.yml:45](), [docker-compose.yml:87]()

---

## Health Checks and Monitoring

### Docker Health Checks

Both API and Web services implement health checks in Docker deployments:

**API health check:**
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 10s
```

**Web UI health check:**
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 15s
```

### Restart Policies

Docker services are configured with `restart: unless-stopped`, ensuring:
- Automatic recovery from crashes
- Services start on system boot
- Manual stops are respected

### Log Management

Docker logs are configured with rotation to prevent disk space issues:

```yaml
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

This retains the last 3 log files of up to 10MB each, for a maximum of 30MB per service.

Sources: [docker-compose.yml:61-72](), [docker-compose.yml:105-116]()

---

## Build System for Windows Portable Package

The Windows portable package is built using an automated Python script that downloads dependencies, prepares the environment, and creates a self-contained distribution.

### Build Process Overview

```mermaid
graph TB
    Start["python build.py<br/>--cn-mirror optional"]
    
    Config["Load build_config.yaml<br/>Package metadata<br/>Python/FFmpeg versions"]
    
    Start --> Config
    
    subgraph "Download Phase"
        DownloadPython["Download Python 3.11<br/>Embedded distribution<br/>From python.org or mirror"]
        DownloadFFmpeg["Download FFmpeg<br/>Portable build<br/>From BtbN/FFmpeg-Builds"]
        
        Config --> DownloadPython
        Config --> DownloadFFmpeg
    end
    
    subgraph "Extract Phase"
        ExtractPython["Extract to<br/>build/python/python311/"]
        ExtractFFmpeg["Extract to<br/>build/tools/ffmpeg/bin/"]
        
        DownloadPython --> ExtractPython
        DownloadFFmpeg --> ExtractFFmpeg
    end
    
    subgraph "Prepare Phase"
        EnableSite["Modify python311._pth<br/>Uncomment 'import site'"]
        InstallPip["Install pip<br/>get-pip.py"]
        InstallDeps["Install dependencies<br/>uv pip install -e ."]
        
        ExtractPython --> EnableSite
        EnableSite --> InstallPip
        InstallPip --> InstallDeps
    end
    
    subgraph "Copy Phase"
        CopyProject["Copy project files<br/>to build/Pixelle-Video/<br/>Exclude: .git, venv, output, etc"]
        CopyTemplates["Generate launcher scripts<br/>start.bat, README.txt<br/>Replace {VERSION} placeholders"]
        CreateDirs["Create empty dirs<br/>data/, output/"]
        
        InstallDeps --> CopyProject
        CopyProject --> CopyTemplates
        CopyTemplates --> CreateDirs
    end
    
    subgraph "Package Phase"
        CreateZip["Create ZIP archive<br/>Package-vX.X.X-win64.zip"]
        GenerateSHA["Generate SHA256 checksum<br/>*.zip.sha256"]
        
        CreateDirs --> CreateZip
        CreateZip --> GenerateSHA
    end
    
    GenerateSHA --> Done["Build Complete<br/>Output: dist/windows/"]
    
    style Start fill:#f9f9f9
    style Config fill:#fff3cd
    style Done fill:#d4edda
```

**Windows Package Build Pipeline**

The build script (`packaging/windows/build.py`) orchestrates the complete package creation process:

1. **Download Phase**: Fetches Python embedded distribution and FFmpeg portable binaries, with optional China mirror support [packaging/windows/config/build_config.yaml:11-12](), [packaging/windows/config/build_config.yaml:18-19]()
2. **Extract Phase**: Extracts archives to standard locations within the build directory
3. **Prepare Phase**: Configures Python environment by enabling site-packages and installing project dependencies
4. **Copy Phase**: Copies project files while excluding development artifacts, generates launcher scripts from templates [packaging/windows/config/build_config.yaml:30-57]()
5. **Package Phase**: Creates compressed ZIP archive with SHA256 checksum for integrity verification [packaging/windows/config/build_config.yaml:64-66]()

The resulting package is completely self-contained, requiring no additional installations on the target Windows system.

Sources: [packaging/windows/build.py:603-659](), [packaging/windows/config/build_config.yaml:1-86]()

### Build Configuration

The build process is controlled by `build_config.yaml`:

**Key configuration sections:**

```yaml
python:
  version: "3.11.9"
  download_url: "https://www.python.org/ftp/python/..."
  mirror_url: "https://mirrors.huaweicloud.com/python/..."

ffmpeg:
  version: "6.1.1"
  download_url: "https://github.com/BtbN/FFmpeg-Builds/..."

build:
  exclude_patterns:
    - ".git"
    - "__pycache__"
    - "output/*"
    - "config.yaml"  # User-specific, not included
  use_uv: true
  pre_install_deps: true
  create_zip: true

mirrors:
  use_cn_mirror: false  # Override with --cn-mirror flag
  pypi_mirror: "https://pypi.tuna.tsinghua.edu.cn/simple"
```

Sources: [packaging/windows/config/build_config.yaml:1-86]()

### Cross-Platform Build Support

The build script supports building Windows packages on non-Windows systems (Linux/macOS):

**Cross-platform strategy:**
- Cannot execute `python.exe` on non-Windows hosts
- Uses system Python 3.11+ to install dependencies to target directory
- Installs packages using `pip install --target` pointing to embedded Python's `site-packages`

**Python version finder:**
The script searches for suitable Python 3.11+ in common locations:

```python
def _find_suitable_python(self) -> Optional[str]:
    candidates = [
        '/opt/homebrew/bin/python3',       # Homebrew
        '/usr/local/bin/python3',          # Manual install
        shutil.which('python3.11'),
        shutil.which('python3.12'),
        # ... additional candidates
    ]
    # Test each for version >= 3.11 and pip availability
```

Sources: [packaging/windows/build.py:153-214](), [packaging/windows/build.py:401-467]()

---

## Migration Between Deployment Methods

Migrating between deployment methods requires transferring configuration and custom resources:

### What to Migrate

| Resource | Location | Contents |
|----------|----------|----------|
| **Configuration** | `config.yaml` | LLM/TTS/ComfyUI settings, API keys |
| **Custom Resources** | `data/bgm/`, `data/templates/`, `data/workflows/` | User-added resources |
| **Generated Videos** | `output/` | Previous video generation results |

### Migration Paths

**Docker → Windows Portable:**
1. Copy `config.yaml` from Docker volume mount to Windows package `Pixelle-Video/config.yaml`
2. Copy `data/` directory contents to Windows package `data/`
3. Optionally copy `output/` for video history

**Windows Portable → Docker:**
1. Create `docker-compose.yml` and `Dockerfile` in deployment directory
2. Copy `Pixelle-Video/config.yaml` to Docker mount location
3. Copy `data/` to Docker mount location
4. Run `docker-compose up -d`

**Source → Docker:**
1. Ensure `config.yaml` exists in project root
2. Ensure `data/` and `output/` directories exist
3. Run `docker-compose up -d` (volumes mount from project root)

Sources: [docker-compose.yml:49-56](), [docker-compose.yml:91-98]()

---

## Next Steps

For detailed deployment instructions:

- **Docker Deployment**: See [Docker Deployment](#6.1) for step-by-step Docker setup, volume configuration, and multi-service orchestration
- **Windows Portable Package**: See [Windows Portable Package](#6.2) for download, extraction, and first-run configuration
- **Source Installation**: See [Source Installation](#6.3) for `uv` setup, dependency installation, and development environment configuration
- **Production Considerations**: See [Production Considerations](#6.4) for scaling, monitoring, security, and optimization strategies

For configuration details, refer to:
- **Configuration Basics**: [Configuration Basics](#2.3) for initial setup and API key configuration
- **Configuration Management**: [Configuration Management](#5.1) for advanced configuration, hot-reload, and environment variables

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)

</details>



This page documents the Docker-based deployment architecture for Pixelle-Video. It covers the containerized service configuration, volume management, networking, health checks, and deployment procedures using Docker Compose. For alternative deployment methods, see [Windows Portable Package](#6.2) and [Source Installation](#6.3).

## Overview

Pixelle-Video provides a Docker Compose-based deployment that runs two containerized services: a FastAPI backend (`api`) and a Streamlit frontend (`web`). Both services are built from a single multi-purpose image defined in `Dockerfile`, with different startup commands specified in `docker-compose.yml`. The deployment uses shared volumes for configuration persistence, custom resources, and generated video output.

**Sources:** [docker-compose.yml:1-122](), [Dockerfile:1-77]()

## Deployment Architecture

```mermaid
graph TB
    subgraph "Host System"
        ConfigFile["config.yaml<br/>(read-write mount)"]
        DataDir["data/ directory<br/>(custom resources)"]
        OutputDir["output/ directory<br/>(generated videos)"]
        
        subgraph "Docker Network: pixelle-network"
            APIContainer["Container: pixelle-video-api<br/>Image: pixelle-video<br/>Port: 8000<br/>Command: python api/app.py"]
            WebContainer["Container: pixelle-video-web<br/>Image: pixelle-video<br/>Port: 8501<br/>Command: streamlit run web/app.py"]
        end
    end
    
    subgraph "External Services"
        ComfyUI["Local ComfyUI<br/>(optional)"]
        CloudServices["Cloud APIs<br/>(LLM, RunningHub)"]
    end
    
    ConfigFile -->|"Mount to /app/config.yaml"| APIContainer
    ConfigFile -->|"Mount to /app/config.yaml"| WebContainer
    DataDir -->|"Mount to /app/data"| APIContainer
    DataDir -->|"Mount to /app/data"| WebContainer
    OutputDir -->|"Mount to /app/output"| APIContainer
    OutputDir -->|"Mount to /app/output"| WebContainer
    
    APIContainer -->|"localhost:8000"| Host["Host: localhost:8000"]
    WebContainer -->|"localhost:8501"| Host2["Host: localhost:8501"]
    
    APIContainer -.->|"HTTP requests"| ComfyUI
    WebContainer -.->|"HTTP requests"| CloudServices
```

The architecture uses a bridge network (`pixelle-network`) for inter-container communication. Both containers mount the same `config.yaml` file with read-write permissions, allowing the Web UI to save configuration changes that the API can subsequently read.

**Sources:** [docker-compose.yml:36-122](), [Dockerfile:70-73]()

## Docker Image Structure

```mermaid
graph TB
    BaseImage["Base Image<br/>python:3.11-slim"]
    
    subgraph "System Layer"
        AptPackages["System Dependencies<br/>curl, ffmpeg, fonts-noto-cjk"]
        UVInstaller["UV Package Manager<br/>Installed via pip or curl"]
    end
    
    subgraph "Application Layer"
        PyDeps["Python Dependencies<br/>Installed via uv pip install -e ."]
        PlaywrightDeps["Playwright Chromium<br/>Installed via playwright install"]
        AppCode["Application Code<br/>pixelle_video/, api/, web/"]
        Resources["Default Resources<br/>bgm/, templates/, workflows/"]
        Directories["Empty Directories<br/>/app/output, /app/data, /app/temp"]
    end
    
    subgraph "Environment"
        ExposedPorts["EXPOSE 8000 8501"]
    end
    
    BaseImage --> AptPackages
    AptPackages --> UVInstaller
    UVInstaller --> PyDeps
    PyDeps --> PlaywrightDeps
    PlaywrightDeps --> AppCode
    AppCode --> Resources
    Resources --> Directories
    Directories --> ExposedPorts
```

The `Dockerfile` builds a single multi-purpose image in several stages:

1. **System Dependencies** ([Dockerfile:20-28]()): Installs `curl` (for health checks), `ffmpeg` (video processing), and `fonts-noto-cjk` (CJK character support in rendered frames).

2. **Package Manager** ([Dockerfile:30-39]()): Installs the `uv` package manager. For China-based builds, it uses a pip mirror; otherwise, it uses the official installer script.

3. **Python Dependencies** ([Dockerfile:41-55]()): Copies `pyproject.toml`, `uv.lock`, and the `pixelle_video` core package. It uses `uv pip install -e .` to install the package in editable mode within the container's virtual environment.

4. **Headless Browser** ([Dockerfile:55]()): Executes `playwright install --with-deps chromium` to ensure the Chromium browser is available for HTML frame rendering.

5. **Application Code** ([Dockerfile:57-65]()): Copies the API layer (`api/`), Web UI (`web/`), and default resources (`bgm/`, `templates/`, `workflows/`, `resources/`).

6. **Runtime Configuration** ([Dockerfile:67-76]()): Creates `output/`, `data/`, and `temp/` directories and exposes ports 8000 and 8501.

**Sources:** [Dockerfile:1-77]()

### Build Arguments and Mirror Support

The image supports build-time configuration for package mirrors, critical for deployments in regions with restricted internet access:

| Build Argument | Default | Purpose |
|----------------|---------|---------|
| `USE_CN_MIRROR` | `false` | Enables China-based mirrors for apt and PyPI |

When `USE_CN_MIRROR=true`:
- Debian apt sources are rewritten to use `mirrors.aliyun.com` ([Dockerfile:15-18]())
- UV is installed via pip from the Tsinghua mirror ([Dockerfile:33-34]())
- Python dependencies are installed using the Tsinghua PyPI mirror ([Dockerfile:50-51]())

**Sources:** [Dockerfile:6-18](), [Dockerfile:33-51](), [docker-compose.yml:40-41]()

## Service Configuration

### Init Service

The `init` service ([docker-compose.yml:15-33]()) is a transient container that ensures `config.yaml` exists on the host before the main services start. This prevents Docker from creating a directory named `config.yaml` when mounting a non-existent file.

**Sources:** [docker-compose.yml:15-33]()

### API Service

The `api` service provides the FastAPI backend ([docker-compose.yml:36-74]()):

**Configuration:**
- **Container name:** `pixelle-video-api`
- **Command:** `.venv/bin/python api/app.py --host 0.0.0.0 --port 8000`
- **Port mapping:** `8000:8000`
- **Health Check:** Calls `http://localhost:8000/health` every 30 seconds ([docker-compose.yml:62-67]()).

**Sources:** [docker-compose.yml:36-74]()

### Web Service

The `web` service provides the Streamlit frontend ([docker-compose.yml:77-118]()):

**Configuration:**
- **Container name:** `pixelle-video-web`
- **Command:** `.venv/bin/streamlit run web/app.py --server.port 8501 --server.address 0.0.0.0`
- **Port mapping:** `8501:8501`
- **Health Check:** Calls `http://localhost:8501/_stcore/health` every 30 seconds ([docker-compose.yml:106-111]()).

**Sources:** [docker-compose.yml:77-118]()

## Volume Management

Both services mount three volumes for data persistence:

| Volume | Host Path | Container Path | Purpose |
|--------|-----------|----------------|---------|
| **Config** | `./config.yaml` | `/app/config.yaml` | Persistence for LLM/Service settings ([docker-compose.yml:52]()) |
| **Data** | `./data` | `/app/data` | Stores user data and custom resources ([docker-compose.yml:55]()) |
| **Output** | `./output` | `/app/output` | Stores generated video files ([docker-compose.yml:56]()) |

### Resource Overriding

The `data/` directory allows users to provide custom resources without modifying the Docker image. Files placed in `data/bgm/`, `data/templates/`, or `data/workflows/` will override the default resources baked into the image ([docker-compose.yml:57-58]()).

**Sources:** [docker-compose.yml:49-58](), [docker-compose.yml:90-99]()

## Quick Start Process

The `docker-start.sh` script automates the deployment process:

1. **Config Validation** ([docker-start.sh:10-35]()): Removes directory-type `config.yaml` (Docker mount artifacts) and initializes a new one from `config.example.yaml` if missing.
2. **Docker Compose Detection** ([docker-start.sh:37-52]()): Checks for `docker-compose` or `docker compose` availability.
3. **Deployment** ([docker-start.sh:54-59]()): Builds the image and starts services in detached mode.
4. **Service URLs** ([docker-start.sh:65-72]()): Displays the Web UI (`:8501`) and API (`:8000`) access points.

**Sources:** [docker-start.sh:1-84]()

## Common Operations

### Viewing Logs
Logs are configured with rotation (max 10MB, 3 files) ([docker-compose.yml:68-72]()).
```bash
docker-compose logs -f
```

### Rebuilding with Mirror
To build using China mirrors:
```bash
USE_CN_MIRROR=true docker-compose up -d --build
```

### Stopping Services
```bash
docker-compose down
```

**Sources:** [docker-compose.yml:68-72](), [docker-start.sh:79-82]()

## Build Context Optimization

The `.dockerignore` file ensures that heavy local directories like `.venv/`, `.git/`, and existing `output/` or `temp/` files are not sent to the Docker daemon during build ([.dockerignore:13-51]()).

**Sources:** [.dockerignore:1-71]()

---

# Page: Windows Portable Package

# Windows Portable Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [packaging/windows/build.py](packaging/windows/build.py)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [packaging/windows/requirements.txt](packaging/windows/requirements.txt)
- [packaging/windows/templates/README.txt](packaging/windows/templates/README.txt)
- [packaging/windows/templates/start.bat](packaging/windows/templates/start.bat)

</details>



This document describes the Windows Portable Package deployment option for Pixelle-Video. The Windows Portable Package is a self-contained, zero-configuration distribution that bundles Python runtime, FFmpeg binaries, and all dependencies into a single ZIP archive. It is designed for end-users who want a one-click installation without managing Python environments or system dependencies.

For Docker-based deployment, see [Docker Deployment](#6.1). For development setup from source, see [Source Installation](#6.3).

---

## Package Architecture

The Windows Portable Package consists of four main components bundled together in a directory structure that enables standalone execution.

```mermaid
graph TB
    subgraph Package["Windows Portable Package Structure"]
        Launcher["start.bat<br/>Launcher Script"]
        PythonEmbed["python/python311/<br/>Embedded Python 3.11"]
        FFmpegBin["tools/ffmpeg/bin/<br/>FFmpeg Portable"]
        AppCode["Pixelle-Video/<br/>Application Code"]
        UserData["data/<br/>User Resources"]
        Output["output/<br/>Generated Videos"]
    end
    
    subgraph Runtime["Runtime Environment Setup"]
        EnvVars["Environment Variables<br/>PIXELLE_VIDEO_ROOT<br/>PYTHON_HOME<br/>PATH"]
        PathRes["get_pixelle_video_root_path()<br/>os_util.py:27-44"]
    end
    
    subgraph Execution["Execution Flow"]
        WebUI["streamlit run web/app.py<br/>Web Interface"]
        Core["PixelleVideoCore<br/>Service Orchestration"]
        FFmpegCalls["VideoService<br/>FFmpeg Operations"]
    end
    
    Launcher -->|"Sets up"| EnvVars
    EnvVars -->|"Configures"| PathRes
    PythonEmbed -->|"Runs"| WebUI
    FFmpegBin -->|"Used by"| FFmpegCalls
    AppCode -->|"Contains"| WebUI
    AppCode -->|"Contains"| Core
    
    Launcher -->|"Adds to PATH"| PythonEmbed
    Launcher -->|"Adds to PATH"| FFmpegBin
    Launcher -->|"Sets PIXELLE_VIDEO_ROOT"| AppCode
    
    PathRes -->|"Resolves paths in"| AppCode
    WebUI --> Core
    Core --> FFmpegCalls
    
    UserData -.->|"Custom resources"| Core
    Output -.->|"Writes to"| Core
```

Sources:
- [packaging/windows/templates/start.bat:1-44]()
- [pixelle_video/utils/os_util.py:27-44]()
- [pixelle_video/services/video.py:44-61]()

---

## Directory Structure

The package follows a standardized directory layout that separates runtime components, application code, and user data.

| Directory | Description | Source |
|-----------|-------------|--------|
| `python/python311/` | Python 3.11 embedded distribution (40-50MB compressed). Includes modified `python311._pth` with `import site` enabled. | Build script |
| `python/python311/Lib/site-packages/` | Pre-installed Python dependencies (Streamlit, FastAPI, FFmpeg-python, etc.). | Dependency installer |
| `tools/ffmpeg/bin/` | FFmpeg portable binaries (`ffmpeg.exe`, `ffprobe.exe`). Used for video processing operations. | FFmpeg download |
| `Pixelle-Video/` | Complete application codebase including `pixelle_video/`, `web/`, `api/`, `templates/`, `workflows/`, `bgm/`. | Project files |
| `Pixelle-Video/config.yaml` | Configuration file created/modified by Web UI. Contains LLM API keys, ComfyUI settings, etc. | User configuration |
| `data/` | User-customizable resources. Supports custom templates, workflows, and background music with override priority. | Empty on first run |
| `output/` | Generated video output directory. Organized by task ID as `output/{task_id}/`. | Created on demand |
| `start.bat` | Main launcher script. Sets environment variables and starts Streamlit Web UI. | Template |
| `README.txt` | End-user documentation with quick start guide. | Template |

Sources:
- [packaging/windows/templates/start.bat:10-23]()
- [packaging/windows/build.py:469-521]()
- [pixelle_video/utils/os_util.py:330-377]()

---

## Usage for End Users

### Initial Launch

1. Extract the ZIP archive to any directory (e.g., `C:\Pixelle-Video\`)
2. Double-click `start.bat`
3. Browser opens automatically to `http://localhost:8501`
4. Configure API keys in the Web UI Settings section

The launcher automatically:
- Detects available ports (default 8501, increments if busy)
- Sets `PIXELLE_VIDEO_ROOT` to ensure correct path resolution
- Adds Python and FFmpeg to `PATH` for the session
- Supports multiple concurrent instances on different ports

Sources:
- [packaging/windows/templates/README.txt:13-19]()
- [packaging/windows/templates/start.bat:24-33]()

### Configuration

Configuration is managed entirely through the Web UI Settings section. The Web UI provides form fields for:

| Setting | Purpose | Environment Variable Override |
|---------|---------|------------------------------|
| LLM API Key | Authentication for LLM providers (OpenAI, Qwen, DeepSeek) | `OPENAI_API_KEY` |
| LLM Base URL | API endpoint URL | `OPENAI_BASE_URL` |
| LLM Model | Model identifier (e.g., `gpt-4o`, `qwen-max`) | - |
| ComfyUI URL | Self-hosted ComfyUI endpoint | `COMFYUI_BASE_URL` |
| RunningHub API Key | Cloud ComfyUI service authentication | `RUNNINGHUB_API_KEY` |

Saved configuration is written to `Pixelle-Video/config.yaml`. Manual editing is supported but not recommended.

Sources:
- [packaging/windows/templates/README.txt:35-52]()

---

## Launcher Mechanism

The `start.bat` script performs environment initialization before launching the application.

```mermaid
flowchart TD
    Start["start.bat<br/>Execution Start"] --> SetVars["Set Environment Variables<br/>PYTHON_HOME=%~dp0python\python311<br/>PATH=Python;FFmpeg;%PATH%<br/>PROJECT_ROOT=%~dp0Pixelle-Video<br/>PIXELLE_VIDEO_ROOT=PROJECT_ROOT"]
    
    SetVars --> ChangeDir["cd /d %PROJECT_ROOT%<br/>Change to project directory"]
    
    ChangeDir --> SetPythonPath["set PYTHONPATH=%PROJECT_ROOT%<br/>Enable module imports"]
    
    SetPythonPath --> Launch["Execute:<br/>%PYTHON_HOME%\python.exe<br/>-m streamlit run web\app.py"]
    
    Launch --> StreamlitInit["Streamlit Initialization<br/>Auto-select port 8501+<br/>Open browser"]
    
    StreamlitInit --> WebUIStart["web/app.py loads<br/>Streamlit session begins"]
    
    WebUIStart --> CoreInit["Initialize PixelleVideoCore<br/>Read config.yaml<br/>Setup services"]
    
    CoreInit --> PathResolution["Path Resolution Check<br/>os_util.get_pixelle_video_root_path()<br/>Returns PIXELLE_VIDEO_ROOT value"]
    
    PathResolution --> Ready["Web UI Ready<br/>localhost:8501"]
    
    Launch -->|"errorlevel 1"| Error["Error Handler<br/>Display troubleshooting message<br/>pause"]
    
    style Start fill:#f9f9f9
    style SetVars fill:#f9f9f9
    style Launch fill:#f9f9f9
    style Ready fill:#f9f9f9
```

Sources:
- [packaging/windows/templates/start.bat:10-42]()
- [pixelle_video/utils/os_util.py:27-44]()

### Critical Environment Variables

**`PIXELLE_VIDEO_ROOT`** is the most critical environment variable for portable package operation. It is consumed by `get_pixelle_video_root_path()`:

```python
# pixelle_video/utils/os_util.py:27-44
def get_pixelle_video_root_path() -> str:
    env_root = os.environ.get("PIXELLE_VIDEO_ROOT")
    if env_root and Path(env_root).exists():
        return str(Path(env_root).resolve())
    return str(Path.cwd())
```

All resource paths are resolved relative to this root via helper functions:
- `get_root_path(*paths)` - Project root paths [pixelle_video/utils/os_util.py:62-79]()
- `get_temp_path(*paths)` - Temporary files [pixelle_video/utils/os_util.py:82-105]()
- `get_data_path(*paths)` - User data [pixelle_video/utils/os_util.py:108-131]()
- `get_output_path(*paths)` - Generated videos [pixelle_video/utils/os_util.py:134-157]()
- `get_resource_path(resource_type, *paths)` - Templates/workflows/BGM [pixelle_video/utils/os_util.py:330-377]()

Sources:
- [pixelle_video/utils/os_util.py:27-79]()
- [pixelle_video/utils/os_util.py:330-377]()
- [packaging/windows/templates/start.bat:20-22]()

---

## Build Process

The Windows package is built using `packaging/windows/build.py`, which automates dependency download, extraction, installation, and packaging.

```mermaid
flowchart TD
    Start["python build.py<br/>--cn-mirror (optional)"] --> LoadConfig["Load build_config.yaml<br/>Python/FFmpeg versions<br/>Exclude patterns"]
    
    LoadConfig --> ReadVersion["Read version from<br/>pyproject.toml"]
    
    ReadVersion --> Cache{"Check cache/<br/>Downloads exist?"}
    
    Cache -->|"No"| DownloadPython["Download Python 3.11 Embedded<br/>python.org or mirror<br/>~15MB ZIP"]
    Cache -->|"No"| DownloadFFmpeg["Download FFmpeg Portable<br/>ffmpeg.org or mirror<br/>~90MB ZIP"]
    Cache -->|"Yes"| Extract
    
    DownloadPython --> Extract["Extract to dist/windows/<br/>package-name/python/python311/"]
    DownloadFFmpeg --> ExtractFFmpeg["Extract to dist/windows/<br/>package-name/tools/ffmpeg/bin/"]
    
    Extract --> ModifyPTH["Modify python311._pth<br/>Uncomment 'import site'<br/>Enable site-packages"]
    
    ModifyPTH --> InstallDeps{"OS == Windows?"}
    
    InstallDeps -->|"Yes"| InstallLocal["python.exe -m pip install<br/>Install to Lib/site-packages/"]
    InstallDeps -->|"No"| CrossPlatform["Find system Python 3.11+<br/>pip install --target site-packages/"]
    
    InstallLocal --> CopyProject
    CrossPlatform --> CopyProject["Copy project files<br/>Exclude: .git, packaging,<br/>.venv, __pycache__, *.pyc"]
    
    CopyProject --> GenScripts["Generate launcher scripts<br/>start.bat, README.txt<br/>Replace {VERSION}, {BUILD_DATE}"]
    
    GenScripts --> CreateDirs["Create empty directories<br/>data/, output/"]
    
    CreateDirs --> Zip["Create ZIP with compression<br/>Calculate SHA256 checksum"]
    
    Zip --> Done["Package ready:<br/>dist/windows/package-name.zip<br/>dist/windows/package-name.zip.sha256"]
    
    ExtractFFmpeg --> CopyProject
```

Sources:
- [packaging/windows/build.py:50-659]()
- [packaging/windows/build.py:269-308]()
- [packaging/windows/build.py:310-361]()
- [packaging/windows/build.py:363-467]()

### Build Configuration

Build behavior is controlled by `packaging/windows/config/build_config.yaml`:

```yaml
python:
  version: "3.11.9"
  download_url: "https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip"
  mirror_url: "https://mirrors.huaweicloud.com/python/3.11.9/python-3.11.9-embed-amd64.zip"

ffmpeg:
  version: "6.1.1"
  download_url: "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
  mirror_url: "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"

build:
  exclude_patterns:
    - ".git"
    - ".github"
    - "__pycache__"
    - "*.pyc"
    - ".pytest_cache"
    - ".ruff_cache"
    - "*.log"
    - ".DS_Store"
    - "output/*"
    - "temp/*"
    - "plans/*"
    - "repositories/*"
    - "docs/en/*"
    - "docs/zh/*"
    - "docs/gallery/*"
    - "docs/stylesheets/*"
    - "test_*.py"
    - ".venv"
    - "venv"
    - "node_modules"
    - "uv.lock"
    - "config.yaml"
    - "config.yaml.bak"
    - "*.yaml.bak"
    - ".env"
  create_empty_dirs:
    - "data"
    - "output"
  create_zip: true
  zip_compression: "deflate"

mirrors:
  use_cn_mirror: false
  pypi_mirror: "https://pypi.tuna.tsinghua.edu.cn/simple"
```

The `--cn-mirror` flag enables faster downloads in China by using mirror URLs.

Sources:
- [packaging/windows/config/build_config.yaml:1-85]()
- [packaging/windows/build.py:53-65]()
- [packaging/windows/build.py:232-267]()

### Cross-Platform Build Support

The build script supports building Windows packages on non-Windows systems (macOS, Linux) by using the system Python to install dependencies:

```python
# packaging/windows/build.py:402-467
# Cross-platform build: use system Python to install dependencies
python_cmd = self._find_suitable_python()  # Finds Python 3.11+
cmd = [
    python_cmd, "-m", "pip", "install",
    "--target", str(site_packages),
    "--no-user",
    "--no-warn-script-location"
]
```

The `_find_suitable_python()` method searches for Python 3.11+ in common locations, skipping virtual environments.

Sources:
- [packaging/windows/build.py:153-214]()
- [packaging/windows/build.py:402-467]()

---

## FFmpeg Integration

The portable package includes FFmpeg binaries that are automatically added to `PATH` by the launcher. The `VideoService` class depends on FFmpeg availability:

```python
# pixelle_video/services/video.py:44-61
def check_ffmpeg() -> None:
    if not shutil.which("ffmpeg"):
        raise RuntimeError(
            "FFmpeg not found. Please install it:\n"
            "  Windows: https://ffmpeg.org/download.html"
        )

check_ffmpeg()  # Executed on module import
```

The portable package bypasses this check by ensuring `tools/ffmpeg/bin/` is in `PATH` before Python starts.

**FFmpeg Operations Used:**
- Video concatenation via demuxer or filter [pixelle_video/services/video.py:180-261]()
- Audio-video merging with duration adjustment [pixelle_video/services/video.py:311-521]()
- Image-to-video conversion for storyboard frames [pixelle_video/services/video.py:609-682]()
- Background music mixing [pixelle_video/services/video.py:684-768]()

Sources:
- [pixelle_video/services/video.py:44-61]()
- [packaging/windows/templates/start.bat:12]()

---

## Development vs Portable Launcher Comparison

The repository includes a development launcher (`start_web.bat`) that differs from the portable package launcher:

| Aspect | Development (`start_web.bat`) | Portable (`start.bat`) |
|--------|-------------------------------|------------------------|
| Python Source | Expects `uv` package manager | Embedded Python at `python/python311/` |
| Dependencies | Runs `uv run` which installs on-demand | Pre-installed in `Lib/site-packages/` |
| FFmpeg | User must install separately | Bundled in `tools/ffmpeg/bin/` |
| PATH Setup | Uses system PATH | Modifies PATH for session |
| Error Handling | Detailed developer instructions | End-user troubleshooting guide |
| PIXELLE_VIDEO_ROOT | Not set (uses cwd fallback) | Explicitly set to project root |

**Development Launcher Flow:**
```batch
# start_web.bat:7
uv run streamlit run web/app.py
```

If `uv` is not installed, displays instructions for developers vs end-users [start_web.bat:15-38]().

Sources:
- [start_web.bat:1-43]()
- [packaging/windows/templates/start.bat:1-44]()

---

## Resource Path Resolution

The portable package uses a two-tier resource resolution system that checks custom user resources before default bundled resources.

```mermaid
flowchart LR
    Request["get_resource_path('templates',<br/>'1080x1920', 'default.html')"] --> Custom["Check:<br/>data/templates/1080x1920/default.html"]
    
    Custom -->|"Exists"| ReturnCustom["Return custom path<br/>User override active"]
    Custom -->|"Not exists"| Default["Check:<br/>templates/1080x1920/default.html"]
    
    Default -->|"Exists"| ReturnDefault["Return default path<br/>Bundled resource"]
    Default -->|"Not exists"| Error["Raise FileNotFoundError<br/>List both searched paths"]
    
    ReturnCustom --> Usage["Template loaded<br/>Used in frame generation"]
    ReturnDefault --> Usage
```

**Supported Resource Types:**
- `"bgm"` - Background music files (`.mp3`, `.wav`, `.ogg`, `.flac`)
- `"templates"` - HTML frame templates (organized by aspect ratio)
- `"workflows"` - ComfyUI workflow JSON files (organized by provider)

**Resource Functions:**
- `get_resource_path(resource_type, *paths)` - Resolve with override priority [pixelle_video/utils/os_util.py:330-377]()
- `list_resource_files(resource_type, subdir)` - Merge default and custom [pixelle_video/utils/os_util.py:380-426]()
- `list_resource_dirs(resource_type)` - List subdirectories [pixelle_video/utils/os_util.py:429-468]()
- `resource_exists(resource_type, *paths)` - Check existence [pixelle_video/utils/os_util.py:471-492]()

**Example Usage in VideoService:**
```python
# pixelle_video/services/video.py:828-872
def _resolve_bgm_path(self, bgm_path: str) -> str:
    if os.path.exists(bgm_path):  # Direct path
        return os.path.abspath(bgm_path)
    if resource_exists("bgm", bgm_path):  # Resource system
        return get_resource_path("bgm", bgm_path)
    raise FileNotFoundError(...)
```

Sources:
- [pixelle_video/utils/os_util.py:330-492]()
- [pixelle_video/services/video.py:828-872]()

---

## Task Output Structure

Generated videos are organized in task-specific directories with unique IDs:

```
output/
├── 20251028_143052_ab3d/
│   ├── frames/
│   │   ├── 01_audio.mp3      # TTS output
│   │   ├── 01_image.png      # Generated media (if image template)
│   │   ├── 01_composed.png   # HTML frame render
│   │   ├── 01_segment.mp4    # Frame video segment
│   │   ├── 02_audio.mp3
│   │   └── ...
│   ├── final.mp4             # Concatenated output
│   └── metadata.json         # Task parameters
└── 20251028_144521_c89f/
    └── ...
```

**Task ID Format:** `{YYYYMMDD}_{HHMMSS}_{random_hex}`

The 4-digit hex suffix provides 65,536 combinations per second, reducing collision probability to < 0.0001%.

**Path Helper Functions:**
- `create_task_id()` - Generate unique ID [pixelle_video/utils/os_util.py:202-216]()
- `create_task_output_dir(task_id)` - Initialize directory structure [pixelle_video/utils/os_util.py:219-254]()
- `get_task_frame_path(task_id, frame_index, file_type)` - Frame file paths [pixelle_video/utils/os_util.py:278-308]()
- `get_task_final_video_path(task_id)` - Final output path [pixelle_video/utils/os_util.py:311-325]()

Sources:
- [pixelle_video/utils/os_util.py:202-325]()
- [packaging/windows/templates/README.txt:61]()

---

## Troubleshooting

### Port Already in Use

**Symptom:** Browser doesn't open after launching `start.bat`

**Cause:** Another Streamlit instance is using port 8501

**Solution:** Streamlit automatically increments to the next available port (8502, 8503, etc.). Check the console output for the actual port number. Multiple instances can run simultaneously.

Sources:
- [packaging/windows/templates/README.txt:83]()

### Python Not Found

**Symptom:** Error message "python.exe is not recognized"

**Cause:** Corrupted or incomplete extraction

**Solution:**
1. Verify `python/python311/python.exe` exists in package directory
2. Re-extract the entire ZIP archive (do not move individual folders)
3. Ensure no files were blocked by Windows (Right-click ZIP → Properties → Unblock)

Sources:
- [packaging/windows/templates/README.txt:77-78]()
- [packaging/windows/templates/start.bat:11]()

### Module Not Found Errors

**Symptom:** `ModuleNotFoundError: No module named 'streamlit'` or similar

**Cause:** Incomplete package or moved files

**Solution:**
1. Check `python/python311/Lib/site-packages/` contains dependencies
2. Verify `python311._pth` contains `import site` (not commented)
3. Re-download and extract the complete package

The build process ensures dependencies are pre-installed [packaging/windows/build.py:363-467]().

Sources:
- [packaging/windows/templates/README.txt:85-86]()
- [packaging/windows/build.py:310-361]()

### FFmpeg Not Found

**Symptom:** Video generation fails with "FFmpeg not found"

**Cause:** FFmpeg binaries missing or PATH not set

**Solution:**
1. Verify `tools/ffmpeg/bin/ffmpeg.exe` exists
2. Launch using `start.bat` (not by running Python directly)
3. Check console output for PATH configuration

The launcher adds FFmpeg to PATH [packaging/windows/templates/start.bat:12]() before starting Python.

Sources:
- [packaging/windows/templates/start.bat:12]()
- [pixelle_video/services/video.py:44-61]()

### Configuration Not Saved

**Symptom:** Settings reset after restarting

**Cause:** Insufficient write permissions or incorrect working directory

**Solution:**
1. Ensure the package directory is writable (not in Program Files)
2. Check that `Pixelle-Video/config.yaml` is created after saving settings
3. Run as administrator if necessary (though typically not required)

Sources:
- [packaging/windows/templates/README.txt:49]()

---

## Package Size Optimization

The final package size is typically 150-200MB compressed (500-600MB uncompressed), consisting of:

| Component | Compressed Size | Notes |
|-----------|-----------------|-------|
| Python 3.11 Embedded | ~15MB | Minimal distribution without docs/tests |
| Site Packages | ~80MB | Streamlit, FastAPI, Pillow, ffmpeg-python, etc. |
| FFmpeg Binaries | ~90MB | Full build with all codecs |
| Application Code | ~5MB | Python source, templates, workflows |
| Launcher/Docs | <1MB | Batch scripts, README |

The build script uses ZIP deflate compression by default. Alternative compression methods can be configured in `build_config.yaml`:

```yaml
build:
  zip_compression: "deflate"  # Options: deflate, bzip2, lzma
```

LZMA provides better compression (~30% smaller) but slower extraction times.

Sources:
- [packaging/windows/build.py:563-601]()

---

# Page: Source Installation

# Source Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreate.sh](.devcontainer/postCreate.sh)
- [.devcontainer/postStart.sh](.devcontainer/postStart.sh)
- [docs/en/getting-started/installation.md](docs/en/getting-started/installation.md)
- [docs/en/getting-started/quick-start.md](docs/en/getting-started/quick-start.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/getting-started/installation.md](docs/zh/getting-started/installation.md)
- [docs/zh/getting-started/quick-start.md](docs/zh/getting-started/quick-start.md)
- [docs/zh/index.md](docs/zh/index.md)
- [packaging/windows/README.md](packaging/windows/README.md)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents how to install Pixelle-Video from source code using the `uv` package manager. This method is recommended for macOS/Linux users and developers who need to customize or extend the codebase.

For pre-packaged deployment options, see [Docker Deployment](#6.1) or [Windows Portable Package](#6.2). For production deployment considerations, see [Production Considerations](#6.4).

---

## Prerequisites

Source installation requires three core dependencies: Python 3.11+, the `uv` package manager, and FFmpeg for video processing. System-level dependencies vary by platform.

### Required Software

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Runtime environment |
| uv | Latest | Fast Python package manager |
| FFmpeg | 6.0+ | Video/audio processing |
| Chromium/Chrome | Any recent | HTML rendering (Playwright) |

Sources: [docs/en/getting-started/installation.md:9-13]()

### Installing uv

The `uv` package manager provides fast dependency resolution and virtual environment management. Installation varies by platform:

**macOS / Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Verification:**
```bash
uv --version
```

Sources: [docs/en/getting-started/installation.md:58-63]()

### Installing FFmpeg

FFmpeg handles all video encoding, audio mixing, and format conversion operations within Pixelle-Video.

**macOS (Homebrew):**
```bash
brew install ffmpeg
```

**Ubuntu / Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
1. Download from https://ffmpeg.org/download.html
2. Extract to a directory (e.g., `C:\ffmpeg`)
3. Add `C:\ffmpeg\bin` to system PATH

**Verification:**
```bash
ffmpeg -version
```

Sources: [packaging/windows/README.md:188-192]()

### Installing System Dependencies

Beyond Python and FFmpeg, certain system libraries are required for HTML rendering and font support, as Pixelle-Video uses Playwright for headless browser rendering.

#### Linux (Debian/Ubuntu)

```bash
sudo apt update
sudo apt install -y --no-install-recommends \
  ffmpeg \
  fontconfig \
  fonts-liberation \
  fonts-noto-cjk \
  wget \
  xdg-utils \
  ca-certificates
```
The `fontconfig`, `fonts-liberation`, and `fonts-noto-cjk` packages are crucial for correct font rendering in generated HTML frames, especially for CJK characters. Playwright's Chromium browser will be installed separately by `uv run playwright install --with-deps chromium`.

Sources: [.devcontainer/postCreate.sh:28-35](), [pixelle_video/services/frame_html.py:18-24]()

#### macOS

macOS typically has sufficient font support. Playwright will handle browser installation.

#### Windows

Windows requires no additional system packages beyond FFmpeg. Playwright will install its browser engine automatically.

---

## Installation Flow

```mermaid
graph TB
    Start["User Machine"] --> CheckUV{"uv installed?"}
    CheckUV -->|No| InstallUV["Install uv<br/>via curl/powershell"]
    CheckUV -->|Yes| CheckFFmpeg{"FFmpeg installed?"}
    InstallUV --> CheckFFmpeg
    
    CheckFFmpeg -->|No| InstallFFmpeg["Install FFmpeg<br/>brew/apt/manual"]
    CheckFFmpeg -->|Yes| Clone["git clone repository"]
    InstallFFmpeg --> Clone
    
    Clone --> CDRepo["cd Pixelle-Video"]
    CDRepo --> UVSync["uv sync<br/>Creates .venv<br/>Installs dependencies"]
    UVSync --> PlaywrightInstall["uv run playwright install --with-deps chromium"]
    
    PlaywrightInstall --> CreateConfig["cp config.example.yaml<br/>config.yaml"]
    CreateConfig --> EditConfig["Edit config.yaml<br/>Set LLM API keys<br/>Set ComfyUI URLs"]
    
    EditConfig --> VerifyInstall["uv run python -c<br/>'import pixelle_video'"]
    VerifyInstall --> Ready["Ready to run services"]
    
    Ready --> WebUI["uv run streamlit run<br/>web/app.py"]
    Ready --> API["uv run python<br/>api/app.py"]
    Ready --> CLI["uv run pixelle-video<br/>--help"]
    
    style UVSync fill:#f9f,stroke:#333,stroke-width:2px
    style PlaywrightInstall fill:#f9f,stroke:#333,stroke-width:2px
    style Ready fill:#9f9,stroke:#333,stroke-width:2px
```

**Diagram: Source Installation Workflow**

This diagram shows the complete installation process from prerequisite checking through service launch. The `uv sync` command is the critical step that creates the `.venv` virtual environment and installs all dependencies defined in [pyproject.toml](). An additional step for Playwright browser installation is included.

Sources: [docs/en/getting-started/installation.md:40-95](), [.devcontainer/postCreate.sh:52-56]()

---

## Step-by-Step Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/AIDC-AI/Pixelle-Video.git
cd Pixelle-Video
```

The repository structure after cloning:

```
Pixelle-Video/
├── api/                 # FastAPI REST API
├── web/                 # Streamlit Web UI
├── pixelle_video/       # Core library
├── bgm/                 # Background music files
├── templates/           # HTML frame templates
├── workflows/           # ComfyUI workflow JSONs
├── pyproject.toml       # Project metadata & dependencies
├── uv.lock             # Locked dependency versions
├── config.example.yaml  # Configuration template
└── start_web.sh        # Launch script (Unix)
```

Sources: [docs/en/getting-started/installation.md:45-48]()

### Step 2: Install Python Dependencies

The `uv sync` command reads [pyproject.toml:11-30]() and [uv.lock:1-2000]() to create a deterministic virtual environment:

```bash
uv sync
```

This command:
1. Creates `.venv/` directory with isolated Python environment.
2. Installs all dependencies from [uv.lock:1-2000]().
3. Installs the `pixelle_video` package in editable mode.
4. Configures console scripts (e.g., `pixelle-video` CLI).

**What gets installed:**

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| Web Framework | `streamlit`, `fastapi`, `uvicorn` | User interfaces |
| AI Services | `openai`, `fastmcp` | LLM integration, ComfyUI orchestration |
| Media Processing | `playwright`, `moviepy`, `ffmpeg-python` | HTML rendering, video editing |
| ComfyUI Client | `comfykit` | Workflow execution |
| Utilities | `pyyaml`, `httpx`, `loguru` | Configuration, HTTP, logging |

Sources: [docs/en/getting-started/installation.md:56-63](), [pyproject.toml:11-30]()

### Step 3: Install Playwright Browser

Pixelle-Video uses Playwright for rendering HTML templates into images. Install the necessary browser:

```bash
uv run playwright install --with-deps chromium
```
This command downloads and configures Chromium for Playwright to use.

Sources: [.devcontainer/postCreate.sh:55-56]()

### Step 4: Configure Application

Copy the example configuration and edit it:

```bash
cp config.example.yaml config.yaml
```

**Minimum required configuration:**

```yaml
llm:
  base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
  api_key: "YOUR_API_KEY"  # Required
  model: "qwen-max"

comfyui:
  selfhost:
    base_url: "http://127.0.0.1:8188"  # Local ComfyUI
  runninghub:
    api_key: ""  # Optional: Cloud ComfyUI
```

Configuration is loaded by `PixelleVideoCore` at startup. For full configuration schema, see [Configuration Schema](#8.1).

Sources: [docs/en/getting-started/quick-start.md:29-36]()

### Step 5: Verify Installation

Test that the installation is working:

```bash
# Verify Python package is importable
uv run python -c "import pixelle_video; print('✓ Core package loaded')"

# Check CLI is available
uv run pixelle-video --help

# Verify FFmpeg is accessible
ffmpeg -version
```

Expected output should show no import errors and display version information for both the package and FFmpeg.

Sources: [docs/en/getting-started/installation.md:88-93]()

---

## Running Services

### Web UI (Streamlit)

The Streamlit web interface is the primary user-facing application. Launch it with:

```bash
uv run streamlit run web/app.py
```

Or use the provided convenience script:

```bash
# Unix
./start_web.sh

# Windows
start_web.bat
```

**Expected Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.x:8501
```

The browser should automatically open to `http://localhost:8501`. The web UI initializes a per-session `PixelleVideoCore` instance defined in [web/app.py]().

**Port Configuration:**

Default port is 8501. To change it:

```bash
uv run streamlit run web/app.py --server.port 8502
```

Sources: [docs/en/getting-started/quick-start.md:18-23]()

### API Server (FastAPI)

The REST API runs as a separate service for programmatic access:

```bash
uv run python api/app.py
```

**Default Configuration:**
- Host: `127.0.0.1` (localhost only)
- Port: `8000`
- Docs: `http://localhost:8000/docs` (OpenAPI/Swagger)
- Health check: `http://localhost:8000/health`

**Custom Host/Port:**

```bash
uv run python api/app.py --host 0.0.0.0 --port 8080
```

The API uses a singleton `PixelleVideoCore` instance shared across all requests for efficiency. API endpoints are organized in [api/app.py]() with route modules in `api/routers/`.

### CLI Tools

The command-line interface provides direct access to video generation pipelines:

```bash
# Show available commands
uv run pixelle-video --help

# Generate video from topic
uv run pixelle-video standard --topic "History of AI"

# Generate with custom script
uv run pixelle-video standard --script "Your script here"
```

The `pixelle-video` command is registered as a console script in [pyproject.toml:40-41]() and implemented in the `pixelle_video` package.

---

## Service Launch Matrix

```mermaid
graph LR
    subgraph "Launch Methods"
        UVRun["uv run ..."]
        Scripts["start_web.sh<br/>start_web.bat"]
        Direct["python ..."]
    end
    
    subgraph "Services"
        WebUI["web/app.py<br/>Streamlit<br/>Port 8501"]
        API["api/app.py<br/>FastAPI<br/>Port 8000"]
        CLI["pixelle-video<br/>Console script"]
    end
    
    subgraph "Core Initialization"
        CoreSingleton["PixelleVideoCore<br/>(API: singleton)<br/>(Web: per-session)<br/>(CLI: per-run)"]
    end
    
    UVRun --> WebUI
    UVRun --> API
    UVRun --> CLI
    Scripts --> WebUI
    Direct -.->|"Not recommended"| WebUI
    Direct -.->|"Not recommended"| API
    
    WebUI --> CoreSingleton
    API --> CoreSingleton
    CLI --> CoreSingleton
    
    style CoreSingleton fill:#f9f,stroke:#333,stroke-width:2px
    style UVRun fill:#9f9,stroke:#333,stroke-width:2px
```

**Diagram: Service Launch Paths and Core Initialization**

Each service type initializes `PixelleVideoCore` differently: the API uses a singleton pattern for efficiency, the Web UI creates per-session instances for isolation, and CLI creates per-run instances. All services must run within the `uv` virtual environment to access installed dependencies.

---

## Platform-Specific Considerations

### macOS

**Recommended Setup:**
1. Use Homebrew for system dependencies: `brew install ffmpeg`
2. Playwright will install Chromium automatically.

**Common Issue - Playwright Browser Installation:**

If Playwright fails to install Chromium, ensure you have sufficient disk space and network connectivity. Manual installation is generally not required.

### Linux

**Recommended Setup:**
1. Use system package manager for `ffmpeg`, `fontconfig`, `fonts-liberation`, `fonts-noto-cjk`.
2. Playwright will install Chromium.
3. Headless servers: Playwright's Chromium works without X11 (uses headless mode).

**Docker Integration:**

The `.devcontainer/postCreate.sh` script provides a reference for all required packages on Debian-based systems:
- `fontconfig`, `fonts-liberation`, `fonts-noto-cjk` for HTML rendering.
- `ffmpeg` for video processing.
- Playwright's Chromium is installed separately.

Sources: [.devcontainer/postCreate.sh:28-35]()

**Systemd Service (Optional):**

For running as a background service:

```ini
[Unit]
Description=Pixelle-Video API
After=network.target

[Service]
Type=simple
User=pixelle
WorkingDirectory=/opt/Pixelle-Video
ExecStart=/opt/Pixelle-Video/.venv/bin/python api/app.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

### Windows

**Recommended Setup:**
1. Install FFmpeg manually and add to PATH.
2. Use PowerShell or Command Prompt (not Git Bash for `uv` commands).
3. Windows Defender may require exclusions for `.venv` directory.

**Path Handling:**

Windows path separators are handled automatically by `pathlib.Path` used throughout the codebase. Configuration file paths use forward slashes which work on Windows.

**Performance Note:**

Windows filesystem is slower than Unix for Python package operations. Initial `uv sync` may take 2-3x longer than on macOS/Linux.

Sources: [packaging/windows/README.md:1-216]()

---

## Development Environment Setup

### Installing Development Dependencies

For developers who need testing, linting, and documentation tools:

```bash
# Install with dev dependencies
uv sync --dev

# This installs additional packages like:
# - pytest (testing)
# - ruff (linting/formatting)
# - pytest-asyncio (async testing)
```

Development dependencies are defined in [pyproject.toml:32-37]() under `[project.optional-dependencies.dev]`.

Sources: [pyproject.toml:32-37]()

### Project Structure for Development

```
pixelle_video/              # Core package (importable)
├── core/                   # PixelleVideoCore orchestration
├── services/               # AI service integrations
├── pipelines/              # Video generation pipelines
├── models/                 # Pydantic data models
├── resources/              # Resource management
└── utils/                  # Utility functions

api/                        # FastAPI application
├── app.py                  # Main FastAPI app
└── routers/                # API route modules

web/                        # Streamlit application
├── app.py                  # Main Streamlit app
├── components/             # Reusable UI components
└── i18n/                   # Internationalization
```

### Running with Hot Reload

**Web UI Hot Reload:**

Streamlit automatically reloads on file changes:

```bash
uv run streamlit run web/app.py
# Edit files in web/ or pixelle_video/
# Browser auto-refreshes on save
```

**API Hot Reload:**

FastAPI with Uvicorn supports hot reload:

```bash
uv run uvicorn api.app:app --reload --host 127.0.0.1 --port 8000
# Edit files in api/ or pixelle_video/
# Server auto-restarts on save
```

**CLI Development:**

Since the package is installed in editable mode (via `uv sync`), changes to `pixelle_video/` are immediately reflected:

```bash
# Edit pixelle_video/pipelines/standard.py
uv run pixelle-video standard --topic "Test"
# Uses updated code immediately
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=pixelle_video

# Run specific test file
uv run pytest tests/test_core.py
```
The `pytest` configuration is defined in [pyproject.toml:55-57]().

Sources: [pyproject.toml:55-57]()

---

## Environment Variables

Source installations can override configuration via environment variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `PIXELLE_VIDEO_ROOT` | Override project root path | `/opt/pixelle-video` |
| `COMFYUI_BASE_URL` | ComfyUI endpoint | `http://192.168.1.100:8188` |
| `RUNNINGHUB_API_KEY` | RunningHub API key | `rh_xxxxx` |
| `STREAMLIT_SERVER_PORT` | Streamlit server port | `8501` |
| `STREAMLIT_SERVER_ADDRESS` | Streamlit server address | `0.0.0.0` |
| `UV_LINK_MODE` | uv link mode (e.g., `copy`) | `copy` |

**Setting Environment Variables:**

```bash
# Unix/macOS
export COMFYUI_BASE_URL="http://192.168.1.100:8188"
uv run streamlit run web/app.py

# Windows (PowerShell)
$env:COMFYUI_BASE_URL="http://192.168.1.100:8188"
uv run streamlit run web/app.py
```

Environment variables take precedence over `config.yaml` values. For complete environment variable reference, see [Environment Variables](#8.5).

Sources: [.devcontainer/postStart.sh:8-12]()

---

## Dependency Resolution

```mermaid
graph TB
    subgraph "Source Installation"
        Pyproject["pyproject.toml<br/>[project]<br/>[project.dependencies]<br/>[project.optional-dependencies.dev]"]
        UVLock["uv.lock<br/>Locked versions<br/>Platform-specific wheels"]
        UVSync["uv sync<br/>Command"]
    end
    
    subgraph "Virtual Environment"
        VenvDir[".venv/<br/>Isolated Python<br/>Installed packages"]
        SitePackages[".venv/lib/python3.11/<br/>site-packages/<br/>streamlit, fastapi, etc."]
        Scripts[".venv/bin/<br/>pixelle-video<br/>streamlit<br/>python"]
    end
    
    subgraph "Package Installation"
        EditableInstall["pixelle_video/<br/>Installed in editable mode<br/>Changes immediately active"]
    end
    
    Pyproject --> UVSync
    UVLock --> UVSync
    UVSync --> VenvDir
    VenvDir --> SitePackages
    VenvDir --> Scripts
    UVSync --> EditableInstall
    
    EditableInstall -.->|"Symlinked"| SitePackages
    
    style UVSync fill:#9f9,stroke:#333,stroke-width:2px
    style EditableInstall fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: Dependency Resolution and Virtual Environment Structure**

The `uv sync` command resolves dependencies from [pyproject.toml]() using the locked versions in [uv.lock](). The `pixelle_video` package is installed in editable mode, meaning changes to source files are immediately reflected without reinstalling.

Sources: [pyproject.toml:1-57](), [uv.lock:1-2000]()

---

## Troubleshooting Source Installation

### Issue: `uv: command not found`

**Cause:** The `uv` installation directory is not in PATH.

**Solution:**

```bash
# macOS/Linux: Add to ~/.bashrc or ~/.zshrc
export PATH="$HOME/.local/bin:$PATH"
source ~/.bashrc

# Windows: Add %USERPROFILE%\.local\bin to system PATH
```

### Issue: `ImportError: No module named 'pixelle_video'`

**Cause:** Running Python outside the virtual environment.

**Solution:**

Always use `uv run` prefix:
```bash
# Wrong
python web/app.py

# Correct
uv run python web/app.py
```

Or activate the virtual environment:
```bash
source .venv/bin/activate  # Unix
.venv\Scripts\activate     # Windows
python web/app.py
```

### Issue: `FFmpeg not found` error during video generation

**Cause:** FFmpeg not installed or not in PATH.

**Solution:**

```bash
# Verify FFmpeg is accessible
ffmpeg -version

# If not found, install it (see Prerequisites section)
# Then verify again
```

### Issue: Playwright browser not found or fails to launch

**Cause:** Playwright's Chromium browser was not installed correctly or system dependencies are missing.

**Solution:**

1. **Re-install Playwright browser:**
   ```bash
   uv run playwright install --with-deps chromium
   ```
2. **Check Linux system dependencies:** Ensure `fontconfig`, `fonts-liberation`, `fonts-noto-cjk` are installed.
   ```bash
   sudo apt-get install -y fontconfig fonts-liberation fonts-noto-cjk
   ```
   The `HTMLFrameGenerator` class includes a check for `fontconfig` and logs warnings if it's missing or not working. [pixelle_video/services/frame_html.py:77-109]()

Sources: [pixelle_video/services/frame_html.py:18-24](), [pixelle_video/services/frame_html.py:77-109]()

### Issue: Slow dependency installation on Windows

**Cause:** Windows filesystem I/O is slower than Unix systems.

**Solution:**

1. **Use SSD:** Ensure `.venv` is on an SSD, not HDD.
2. **Windows Defender Exclusion:** Add project directory to Defender exclusions.
3. **Use WSL2:** For development, consider using Windows Subsystem for Linux.

```powershell
# Add Defender exclusion (PowerShell as Administrator)
Add-MpPreference -ExclusionPath "C:\path\to\Pixelle-Video\.venv"
```

### Issue: Port 8501 already in use

**Cause:** Previous Streamlit process still running or another service using the port.

**Solution:**

```bash
# Kill process on port 8501
# macOS/Linux
lsof -ti:8501 | xargs kill -9

# Windows
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# Or use a different port
uv run streamlit run web/app.py --server.port 8502
```

### Issue: Configuration not loading

**Cause:** `config.yaml` not in project root or has syntax errors.

**Solution:**

```bash
# Verify file exists
ls -la config.yaml

# Validate YAML syntax
uv run python -c "import yaml; yaml.safe_load(open('config.yaml'))"

# Check for common YAML errors:
# - Tab characters (use spaces)
# - Incorrect indentation
# - Missing quotes around special characters
```

For comprehensive troubleshooting, see [Installation Issues](#9.1) and [Configuration Issues](#9.2).

---

## Comparison with Other Installation Methods

| Aspect | Source Installation | Docker | Windows Portable |
|--------|-------------------|--------|------------------|
| **Setup Time** | ~10-15 minutes | ~20-30 minutes (image build) | ~2 minutes |
| **Prerequisites** | Python, uv, FFmpeg | Docker only | None |
| **Customization** | Full access to code | Requires rebuild | Limited |
| **Hot Reload** | ✓ Yes | ✓ Yes (with volumes) | ✗ No |
| **Platform** | macOS, Linux, Windows | macOS, Linux, Windows | Windows only |
| **Disk Space** | ~2 GB | ~5 GB (image + volumes) | ~3 GB |
| **Best For** | Development, customization | Production, isolation | End-users (Windows) |
| **Updates** | `git pull` + `uv sync` | Rebuild image | Download new release |

**When to use Source Installation:**
- Developing custom pipelines or templates.
- Debugging issues or contributing code.
- Running on non-Docker environments.
- Need maximum performance (no container overhead).

**When NOT to use Source Installation:**
- Deploying to production (use [Docker Deployment](#6.1)).
- Quick testing for end-users (use [Windows Portable Package](#6.2)).
- Managing multiple instances (use Docker orchestration).

Sources: [docs/en/getting-started/installation.md:21-38]()

---

## Next Steps

After completing source installation:

1. **Configure Services:** Edit `config.yaml` to set up LLM API keys and ComfyUI endpoints ([Configuration Basics](#2.3)).
2. **Generate First Video:** Follow the [Quick Start Guide](#2.2) to create a test video.
3. **Explore Templates:** Review available templates in `templates/` ([Template System](#5.2)).
4. **Learn Development:** See [Developer Guide](#7) for extending Pixelle-Video.

For production deployment, consider migrating to [Docker Deployment](#6.1) with proper monitoring and scaling strategies covered in [Production Considerations](#6.4).

---

**Sources:**
- [.devcontainer/postCreate.sh:28-35]()
- [.devcontainer/postCreate.sh:55-56]()
- [.devcontainer/postStart.sh:8-12]()
- [docs/en/getting-started/installation.md:9-13]()
- [docs/en/getting-started/installation.md:21-38]()
- [docs/en/getting-started/installation.md:45-48]()
- [docs/en/getting-started/installation.md:58-63]()
- [docs/en/getting-started/installation.md:88-93]()
- [docs/en/getting-started/quick-start.md:18-23]()
- [docs/en/getting-started/quick-start.md:29-36]()
- [packaging/windows/README.md:1-216]()
- [packaging/windows/README.md:188-192]()
- [pixelle_video/services/frame_html.py:18-24]()
- [pixelle_video/services/frame_html.py:77-109]()
- [pyproject.toml:1-57]()
- [pyproject.toml:11-30]()
- [pyproject.toml:32-37]()
- [pyproject.toml:40-41]()
- [pyproject.toml:55-57]()
- [uv.lock:1-2000]()

---

# Page: Production Considerations

# Production Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [config.example.yaml](config.example.yaml)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This document covers best practices for deploying and operating Pixelle-Video in production environments. Topics include resource management, scaling strategies, monitoring, security, and cost optimization. For basic deployment instructions, see [Docker Deployment](#6.1), [Windows Portable Package](#6.2), or [Source Installation](#6.3). For performance tuning specific to video generation workflows, see [Performance Optimization](#9.4).

---

## Architecture for Production

### Service Separation

Pixelle-Video provides two primary services that can be deployed independently or together:

| Service | Purpose | Default Port | Singleton Pattern |
|---------|---------|--------------|-------------------|
| **API Service** | REST API endpoints, stateless request handling | 8000 | Yes - single `PixelleVideoCore` instance |
| **Web UI** | Streamlit interface, per-session state | 8501 | No - one `PixelleVideoCore` per user session |

```mermaid
graph TB
    subgraph "Production Deployment"
        LB["Load Balancer<br/>(nginx/traefik)"]
        
        subgraph "API Tier - Stateless"
            API1["API Instance 1<br/>:8000<br/>Singleton Core"]
            API2["API Instance 2<br/>:8000<br/>Singleton Core"]
            API3["API Instance N<br/>:8000<br/>Singleton Core"]
        end
        
        subgraph "Web UI Tier - Stateful"
            WEB1["Web UI Instance 1<br/>:8501<br/>Per-session Core"]
            WEB2["Web UI Instance 2<br/>:8501<br/>Per-session Core"]
        end
        
        subgraph "Shared Resources"
            ConfigVol["config.yaml<br/>Mounted Volume"]
            DataVol["data/<br/>Custom Resources"]
            OutputVol["output/<br/>Generated Videos"]
        end
        
        subgraph "External Services"
            ComfyLocal["Self-hosted ComfyUI<br/>127.0.0.1:8188"]
            ComfyCloud["RunningHub Cloud<br/>cloud.runninghub.ai"]
            LLMAPIs["LLM APIs<br/>OpenAI/Qwen/DeepSeek"]
        end
    end
    
    LB --> API1
    LB --> API2
    LB --> API3
    LB --> WEB1
    LB --> WEB2
    
    API1 --> ConfigVol
    API2 --> ConfigVol
    API3 --> ConfigVol
    WEB1 --> ConfigVol
    WEB2 --> ConfigVol
    
    API1 --> DataVol
    API2 --> DataVol
    WEB1 --> DataVol
    
    API1 --> OutputVol
    API2 --> OutputVol
    WEB1 --> OutputVol
    
    API1 --> ComfyLocal
    API1 --> ComfyCloud
    API1 --> LLMAPIs
    WEB1 --> ComfyLocal
    WEB1 --> ComfyCloud
    WEB1 --> LLMAPIs
```

**Key architectural decisions:**

1. **API Service** uses a singleton `PixelleVideoCore` instance ([api/dependencies.py:26-54]()) for efficiency across all requests
2. **Web UI** creates one `PixelleVideoCore` per user session ([web/state/session.py:42-88]()) with automatic cleanup on config changes
3. **ComfyKit** instances are shared within each core instance and lazily initialized ([pixelle_video/services/comfy_base_service.py:68]())

Sources: [docker-compose.yml:1-96](), [api/dependencies.py:26-54](), [web/state/session.py:42-88]()

---

## Resource Management

### ComfyKit Instance Lifecycle

The system manages expensive ComfyKit connections through a shared instance pattern:

```mermaid
sequenceDiagram
    participant Request
    participant Core as "PixelleVideoCore"
    participant Service as "Media/TTS Service"
    participant Kit as "ComfyKit Instance"
    participant ComfyUI
    
    Request->>Core: initialize()
    Note over Core: _comfykit = None<br/>Lazy initialization
    
    Request->>Service: generate_media()
    Service->>Core: _get_or_create_comfykit()
    
    alt ComfyKit not initialized
        Core->>Core: Read config hash
        Core->>Kit: new ComfyKit(config)
        Core->>Core: Cache instance + hash
    else ComfyKit exists
        Core->>Core: Check config hash
        alt Config changed
            Core->>Kit: Close old instance
            Core->>Kit: new ComfyKit(new_config)
            Core->>Core: Update cache + hash
        else Config unchanged
            Note over Core: Reuse cached instance
        end
    end
    
    Core-->>Service: ComfyKit instance
    Service->>Kit: execute(workflow, params)
    Kit->>ComfyUI: API call
    ComfyUI-->>Kit: Result
    Kit-->>Service: ExecuteResult
    Service-->>Request: Generated media
```

**Configuration Hot-Reload:**
- ComfyKit instances are recreated when `comfyui` config section changes ([web/state/session.py:58-74]())
- Config hash comparison uses MD5 of serialized ComfyUI config only
- Old instances are cleaned up before creating new ones

**Memory Implications:**
- **API Service**: Single shared ComfyKit instance across all requests
- **Web UI**: One ComfyKit per active user session
- **Cleanup**: Automatic on session end (Web UI) or application shutdown (API)

Sources: [web/state/session.py:42-88](), [pixelle_video/services/comfy_base_service.py:68]()

### Disk Space Management

| Directory | Purpose | Growth Pattern | Cleanup Strategy |
|-----------|---------|----------------|------------------|
| `output/` | Generated videos, segments, frames | Linear with tasks | Manual archival required |
| `data/users/` | User-specific data (Web UI) | Per-user files | Implement user quotas |
| `temp/` | Temporary processing files | Transient | Auto-cleanup (not implemented) |
| `.venv/` | Python dependencies | Fixed after install | N/A |

**Output Directory Structure:**
```
output/
├── {task_id}/              # One per generation task
│   ├── final.mp4          # Final concatenated video
│   ├── final_with_bgm.mp4 # Video with background music
│   ├── metadata.json      # Task metadata
│   ├── frames/            # Intermediate per-frame files
│   │   ├── 0_audio.mp3
│   │   ├── 0_media.png
│   │   ├── 0_frame.png
│   │   └── 0_segment.mp4
│   └── storyboard.json    # Generation parameters
```

**Production disk management:**

1. **Implement retention policies:**
   ```bash
   # Example: Delete task directories older than 30 days
   find output/ -type d -mtime +30 -exec rm -rf {} +
   ```

2. **Archive completed tasks:**
   - Move `final.mp4` and `metadata.json` to long-term storage
   - Delete intermediate `frames/` directory

3. **Monitor disk usage:**
   ```bash
   # Alert when output/ exceeds threshold
   du -sh output/ | awk '{if ($1+0 > 100) print "WARNING: output/ exceeds 100GB"}'
   ```

Sources: [pixelle_video/utils/os_util.py]() (path management), [docker-compose.yml:24-32, 62-71]()

### Memory Optimization

**Container Resource Limits (Docker):**

```yaml
# docker-compose.yml - Add to each service
services:
  api:
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2.0'
        reservations:
          memory: 2G
          cpus: '1.0'
```

**FFmpeg Process Management:**
- Each video segment creation spawns an FFmpeg subprocess ([pixelle_video/services/video_service.py]())
- Segments are processed sequentially by default (no parallel FFmpeg)
- Consider implementing queue-based processing for high concurrency

Sources: [docker-compose.yml:12-96](), [Dockerfile:1-84]()

---

## Scaling Strategies

### Horizontal Scaling

```mermaid
graph TB
    subgraph "Scaling Pattern"
        Client["Clients"]
        
        subgraph "Load Balancer"
            LB["nginx/traefik<br/>Round-robin or least-conn"]
        end
        
        subgraph "API Replicas - Stateless"
            API1["api-1<br/>Singleton Core"]
            API2["api-2<br/>Singleton Core"]
            API3["api-N<br/>Singleton Core"]
        end
        
        subgraph "Web UI Replicas - Session Affinity"
            WEB1["web-1<br/>Per-session Core"]
            WEB2["web-2<br/>Per-session Core"]
        end
        
        subgraph "Shared Backend"
            FS["Shared Filesystem<br/>NFS/S3"]
            ComfyCluster["ComfyUI Cluster<br/>or RunningHub"]
        end
    end
    
    Client --> LB
    LB --> API1
    LB --> API2
    LB --> API3
    LB -->|Sticky sessions| WEB1
    LB -->|Sticky sessions| WEB2
    
    API1 --> FS
    API2 --> FS
    API3 --> FS
    WEB1 --> FS
    WEB2 --> FS
    
    API1 --> ComfyCluster
    API2 --> ComfyCluster
    WEB1 --> ComfyCluster
```

**Docker Compose Scaling:**

```bash
# Scale API service to 3 replicas
docker-compose up -d --scale api=3

# Scale Web UI with session affinity
docker-compose up -d --scale web=2
```

**Requirements for horizontal scaling:**

1. **Shared Filesystem:** Mount `config.yaml`, `data/`, `output/` as network volumes
2. **Session Affinity:** Web UI requires sticky sessions (same user → same instance)
3. **ComfyUI Backend:** Use RunningHub or deploy ComfyUI cluster separately
4. **No In-Memory State:** All state persists in filesystem or external services

**Load Balancer Configuration Example (nginx):**

```nginx
upstream pixelle_api {
    least_conn;  # Route to instance with fewest connections
    server api-1:8000;
    server api-2:8000;
    server api-3:8000;
}

upstream pixelle_web {
    ip_hash;  # Session affinity by client IP
    server web-1:8501;
    server web-2:8501;
}

server {
    location /api/ {
        proxy_pass http://pixelle_api;
    }
    
    location / {
        proxy_pass http://pixelle_web;
    }
}
```

Sources: [docker-compose.yml:12-96](), [api/dependencies.py:26-54]()

### Vertical Scaling

**When to scale vertically:**
- High memory usage from concurrent ComfyUI workflow executions
- FFmpeg video processing bottlenecks
- Large template rendering (Chromium)

**Recommended specifications by workload:**

| Workload | CPU | Memory | Disk |
|----------|-----|--------|------|
| Development | 2 cores | 4GB | 50GB |
| Light Production (< 10 concurrent users) | 4 cores | 8GB | 200GB |
| Medium Production (10-50 users) | 8 cores | 16GB | 500GB |
| Heavy Production (50+ users) | 16+ cores | 32GB+ | 1TB+ |

Sources: [Dockerfile:20-31]() (system dependencies)

---

## Monitoring and Observability

### Health Check Endpoints

Both services provide built-in health checks:

**API Service:**
```bash
# Health check endpoint
GET http://localhost:8000/health

# Returns: {"status": "ok"}
```

**Web UI:**
```bash
# Streamlit health check
GET http://localhost:8501/_stcore/health

# Returns: 200 OK if healthy
```

**Docker Compose Health Checks:**

The [docker-compose.yml:37-42, 78-83]() defines automatic health monitoring:

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 10s
```

Sources: [docker-compose.yml:37-42, 78-83]()

### Logging Configuration

**Log Management:**

The system uses `loguru` for structured logging. Configure log levels via environment:

```yaml
# docker-compose.yml
environment:
  - LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
```

**Log Rotation (Docker):**

```yaml
# docker-compose.yml
logging:
  driver: "json-file"
  options:
    max-size: "10m"   # Rotate after 10MB
    max-file: "3"     # Keep 3 rotated files
```

**Production logging recommendations:**

1. **Centralized Logging:**
   ```yaml
   # Use fluentd or promtail driver
   logging:
     driver: "fluentd"
     options:
       fluentd-address: "logging-server:24224"
       tag: "pixelle-video.{{.Name}}"
   ```

2. **Log Aggregation:**
   - Send logs to ELK stack (Elasticsearch, Logstash, Kibana)
   - Use Loki + Grafana for lightweight alternative
   - Configure CloudWatch Logs for AWS deployments

3. **Critical Log Patterns to Monitor:**
   - `ERROR` level logs from services
   - `ComfyUI connection failed` - backend unavailable
   - `Workflow 'X' not found` - missing workflow files
   - `No default workflow configured` - configuration issue

Sources: [docker-compose.yml:43-47, 84-88]()

### Metrics Collection

**Key metrics to track:**

```mermaid
graph LR
    subgraph "Application Metrics"
        A1["Video Generation<br/>Completion Rate"]
        A2["Average Generation<br/>Time per Frame"]
        A3["Workflow Execution<br/>Success Rate"]
        A4["ComfyKit Instance<br/>Recreation Frequency"]
    end
    
    subgraph "Resource Metrics"
        R1["CPU Usage<br/>per Service"]
        R2["Memory Usage<br/>per Service"]
        R3["Disk I/O<br/>output/ directory"]
        R4["Network I/O<br/>ComfyUI backend"]
    end
    
    subgraph "External Service Metrics"
        E1["LLM API<br/>Response Time"]
        E2["ComfyUI<br/>Queue Length"]
        E3["TTS Service<br/>Latency"]
        E4["Media Generation<br/>Failure Rate"]
    end
```

**Prometheus Metrics Example (implement custom):**

```python
# Add to api/app.py or web/app.py
from prometheus_client import Counter, Histogram

video_generation_total = Counter(
    'pixelle_video_generations_total',
    'Total video generations',
    ['status', 'template_type']
)

video_generation_duration = Histogram(
    'pixelle_video_generation_seconds',
    'Video generation duration',
    buckets=[10, 30, 60, 120, 300, 600]
)
```

Sources: [docker-compose.yml:43-47, 84-88]()

---

## Security Considerations

### API Key Management

**Configuration Security:**

```mermaid
graph TB
    subgraph "Insecure - Never Use"
        I1["config.yaml with<br/>plaintext API keys<br/>committed to Git"]
    end
    
    subgraph "Better - Volume Mounting"
        B1["config.yaml<br/>on host machine"]
        B2["Mount as volume<br/>chmod 600"]
        B3["Container reads<br/>at runtime"]
        
        B1 --> B2
        B2 --> B3
    end
    
    subgraph "Best - Environment Variables"
        E1["Secrets Manager<br/>Vault/AWS Secrets"]
        E2["Environment Variables<br/>Injected at runtime"]
        E3["Override config.yaml<br/>values"]
        
        E1 --> E2
        E2 --> E3
    end
    
    style I1 fill:#ffcccc
    style E1 fill:#ccffcc
```

**Environment Variable Override Pattern:**

The system supports environment variable overrides for sensitive values. The `ConfigManager` ([pixelle_video/config/manager.py:25-172]()) loads configuration from `config.yaml` and can be updated programmatically. For Docker deployments, environment variables can be passed directly to override values in `config.yaml`.

```yaml
# docker-compose.yml - Production pattern
services:
  api:
    environment:
      - COMFYUI_BASE_URL=${COMFYUI_BASE_URL}
      - RUNNINGHUB_API_KEY=${RUNNINGHUB_API_KEY}
      # Read from .env file or secrets manager
    env_file:
      - .env.production  # Not committed to Git
```

**Priority order** ([pixelle_video/config/schema.py:98-108](), [pixelle_video/config/manager.py:109-113]()):
1. Function parameter
2. Global config (`config.yaml`)
3. Environment variable
4. Default value

Sources: [pixelle_video/config/manager.py:25-172](), [config.example.yaml:1-66](), [pixelle_video/config/schema.py:98-108]()

### Network Isolation

**Docker Network Segmentation:**

```yaml
# Production network configuration
services:
  api:
    networks:
      - frontend
      - backend
  
  web:
    networks:
      - frontend
  
  comfyui:
    networks:
      - backend
    # Not exposed to internet

networks:
  frontend:
    driver: bridge
  backend:
    driver: bridge
    internal: true  # No external access
```

**Firewall Rules (iptables example):**

```bash
# Allow only necessary ports
iptables -A INPUT -p tcp --dport 8000 -j ACCEPT  # API
iptables -A INPUT -p tcp --dport 8501 -j ACCEPT  # Web UI
iptables -A INPUT -p tcp --dport 8188 -j DROP    # Block external ComfyUI access
```

Sources: [docker-compose.yml:92-94]()

### Input Validation

**Critical validation points:**

1. **LLM Prompt Injection:** The system passes user input directly to LLM services. Implement content filtering:
   ```python
   # Add to pipeline before LLM calls
   from pixelle_video.utils import content_filter
   
   def validate_topic(topic: str) -> str:
       if len(topic) > 1000:
           raise ValueError("Topic too long")
       if content_filter.is_malicious(topic):
           raise ValueError("Invalid content")
       return topic
   ```

2. **Template File Path Traversal:** Template selection should be restricted:
   - Validate template paths are within `templates/` directory
   - No `..` or absolute paths allowed

3. **Workflow File Injection:** Workflow selection uses validated keys ([pixelle_video/config/schema.py:37-69]()):
   - Only scanned workflow files are available
   - Direct file paths should be rejected in production

Sources: [pixelle_video/config/schema.py:37-69]()

### File Permissions

**Docker Volume Permissions:**

```yaml
# Ensure proper ownership
services:
  api:
    user: "1000:1000"  # Non-root user
    volumes:
      - ./config.yaml:/app/config.yaml:ro  # Read-only
      - ./output:/app/output:rw            # Read-write
```

**Host Filesystem Security:**

```bash
# Restrict config file permissions
chmod 600 config.yaml
chown app-user:app-user config.yaml

# Output directory permissions
chmod 750 output/
chown -R app-user:app-user output/
```

Sources: [Dockerfile:1-84](), [docker-compose.yml:24-32]()

---

## Configuration Management

### Configuration Hot-Reload

The system supports configuration hot-reload with automatic ComfyKit recreation:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant Session as "SessionState"
    participant Core as "PixelleVideoCore"
    participant Kit as "ComfyKit"
    
    User->>WebUI: Change ComfyUI config
    WebUI->>WebUI: Save to config.yaml
    WebUI->>WebUI: Trigger rerun
    
    WebUI->>Session: get_pixelle_video()
    Session->>Session: Compute config hash
    
    alt Config changed
        Session->>Core: cleanup() old instance
        Core->>Kit: Close connections
        Session->>Core: new PixelleVideoCore()
        Core->>Core: _comfykit = None
        Session->>Session: Cache new instance + hash
    else Config unchanged
        Session->>Session: Return cached instance
    end
    
    Session-->>WebUI: PixelleVideoCore instance
```

**Implementation details:**
- MD5 hash computed from ComfyUI config section only ([web/components/settings.py:27-30]())
- Old `PixelleVideoCore` instance cleaned up before creating new one
- ComfyKit lazily initialized on first use with new config

**API Service Configuration Updates:**

The API service requires restart for config changes:

```bash
# Docker: Restart API service
docker-compose restart api

# Kubernetes: Rolling update
kubectl rollout restart deployment/pixelle-video-api
```

Sources: [web/state/session.py:42-88](), [web/components/settings.py:27-30]()

### Configuration Versioning

**Best practice: Track configuration changes in Git:**

```bash
# Separate repo for configuration (excludes secrets)
configs/
├── environments/
│   ├── development.yaml
│   ├── staging.yaml
│   └── production.yaml
├── templates/
│   └── config.template.yaml  # Template with placeholder variables
└── scripts/
    └── generate-config.sh     # Injects secrets from env vars
```

**Config generation script example:**

```bash
#!/bin/bash
# generate-config.sh - Inject secrets into template

envsubst < config.template.yaml > config.yaml

# Variables replaced from environment:
# - ${LLM_API_KEY}
# - ${COMFYUI_BASE_URL}
# - ${RUNNINGHUB_API_KEY}
```

Sources: [config.example.yaml:1-66]()

### Environment-Specific Configuration

**Configuration hierarchy:**

1. **Base configuration:** [config.example.yaml:1-66]()
2. **Environment overrides:** Docker env vars, `.env` files
3. **Runtime overrides:** Function parameters in code

**Example multi-environment setup:**

```yaml
# docker-compose.production.yml
services:
  api:
    environment:
      - ENV=production
      - LOG_LEVEL=INFO
      - COMFYUI_BASE_URL=${COMFYUI_PRODUCTION_URL}
    volumes:
      - ./config.production.yaml:/app/config.yaml:ro
```

Sources: [docker-compose.yml:34-36, 72-76]()

---

## Backup and Disaster Recovery

### Data Persistence Strategy

```mermaid
graph TB
    subgraph "Critical Data"
        C1["config.yaml<br/>System Configuration"]
        C2["data/workflows/<br/>Custom Workflows"]
        C3["data/templates/<br/>Custom Templates"]
    end
    
    subgraph "Generated Content"
        G1["output/*/metadata.json<br/>Task History"]
        G2["output/*/final.mp4<br/>Generated Videos"]
    end
    
    subgraph "Transient Data - No Backup"
        T1["output/*/frames/<br/>Intermediate Files"]
        T2["temp/<br/>Processing Files"]
    end
    
    subgraph "Backup Destinations"
        B1["Git Repository<br/>Config + Workflows"]
        B2["S3/Object Storage<br/>Videos + Metadata"]
        B3["Database<br/>Task History Optional"]
    end
    
    C1 --> B1
    C2 --> B1
    C3 --> B1
    
    G1 --> B2
    G2 --> B2
    
    G1 -.-> B3
```

**Backup Frequency Recommendations:**

| Data Type | Backup Frequency | Retention |
|-----------|------------------|-----------|
| `config.yaml` | On every change | Forever (Git) |
| `data/workflows/` | Daily | Forever (Git) |
| `output/*/final.mp4` | Hourly | 90 days |
| `output/*/metadata.json` | Hourly | 1 year |

**Automated Backup Script:**

```bash
#!/bin/bash
# backup-outputs.sh - Run via cron hourly

DATE=$(date +%Y%m%d_%H%M%S)

# Sync new videos to S3
aws s3 sync output/ s3://pixelle-video-backups/$DATE/output/ \
    --exclude "*/frames/*" \
    --exclude "temp/*"

# Compress and upload metadata
tar czf metadata_$DATE.tar.gz output/*/metadata.json
aws s3 cp metadata_$DATE.tar.gz s3://pixelle-video-backups/metadata/

# Cleanup local files older than 7 days
find output/ -type d -mtime +7 -exec rm -rf {} +
```

Sources: [docker-compose.yml:24-32, 62-71]()

### Disaster Recovery Plan

**Recovery Time Objective (RTO): < 30 minutes**

1. **Deploy fresh instance:**
   ```bash
   docker-compose -f docker-compose.production.yml up -d
   ```

2. **Restore configuration:**
   ```bash
   git clone https://github.com/company/pixelle-config.git
   cp pixelle-config/production.yaml config.yaml
   ```

3. **Restore custom resources:**
   ```bash
   aws s3 sync s3://pixelle-video-backups/latest/data/ data/
   ```

4. **Verify services:**
   ```bash
   curl http://localhost:8000/health
   curl http://localhost:8501/_stcore/health
   ```

**Recovery Point Objective (RPO): < 1 hour**
- Hourly backups ensure minimal data loss
- Real-time replication for critical scenarios (use S3 cross-region replication)

Sources: [docker-compose.yml:1-96](), [docker-start.sh:1-85]()

---

## Cost Optimization

### Backend Selection Strategy

```mermaid
graph TB
    subgraph "Cost vs Performance"
        A["Free Tier<br/>Edge TTS + Static Templates"]
        B["Low Cost<br/>RunningHub + Image Templates"]
        C["Medium Cost<br/>Self-hosted ComfyUI + All Templates"]
        D["High Cost<br/>Premium APIs + Video Templates"]
    end
    
    subgraph "Decision Factors"
        F1["Expected Volume<br/>Videos/day"]
        F2["Media Quality<br/>Requirements"]
        F3["Setup Complexity<br/>Tolerance"]
        F4["Infrastructure<br/>Budget"]
    end
    
    A -->|"0-100 videos/day<br/>Basic quality"| F1
    B -->|"100-1000 videos/day<br/>Good quality"| F1
    C -->|"1000+ videos/day<br/>High quality"| F1
    D -->|"Enterprise<br/>Premium quality"| F1
    
    F1 --> F2
    F2 --> F3
    F3 --> F4
```

**Cost Breakdown by Template Type:**

| Template Type | TTS Cost | Media Cost | Total per Video |
|---------------|----------|------------|-----------------|
| `static_*.html` | Edge TTS (Free) | None | $0.00 |
| `image_*.html` | Edge TTS (Free) | RunningHub (~$0.02/image) | ~$0.20 (10 frames) |
| `video_*.html` | Edge TTS (Free) | RunningHub (~$0.05/video) | ~$0.50 (10 frames) |

**LLM API Cost Optimization:**

```python
# Use cheaper models for simple tasks
config = {
    "llm": {
        # Content generation: Use premium model
        "api_key": os.getenv("OPENAI_API_KEY"),
        "model": "gpt-4o",  # ~$0.005/1K tokens
        
        # Title generation: Use cheaper model
        "title_model": "gpt-3.5-turbo",  # ~$0.001/1K tokens
        
        # Local fallback for development
        "base_url": "http://localhost:11434/v1",  # Ollama (free)
    }
}
```

Sources: [config.example.yaml:7-18]()

### Workflow Caching

**Implement ComfyUI workflow result caching:**

```python
# Add to media service
import hashlib
import json

class CachedMediaService:
    def __init__(self, redis_client):
        self.cache = redis_client
        self.ttl = 86400  # 24 hours
    
    async def get_or_generate(self, prompt: str, workflow: str):
        # Generate cache key from prompt + workflow
        cache_key = hashlib.sha256(
            f"{prompt}:{workflow}".encode()
        ).hexdigest()
        
        # Check cache
        cached = await self.cache.get(cache_key)
        if cached:
            logger.info(f"Cache hit for prompt: {prompt[:50]}...")
            return json.loads(cached)
        
        # Generate and cache
        result = await super().generate(prompt, workflow)
        await self.cache.setex(cache_key, self.ttl, json.dumps(result))
        return result
```

**Benefits:**
- Reduces duplicate API calls for identical prompts
- Saves ComfyUI compute time
- Improves response time for repeated requests

Sources: [pixelle_video/services/media.py:110-287]()

### Template Selection Optimization

**Choose templates based on use case:**

```python
# Optimization decision tree
def select_optimal_template(budget: str, quality: str):
    if budget == "minimal":
        return "1080x1920/static_simple.html"  # $0 per video
    
    elif budget == "low" and quality == "acceptable":
        return "1080x1920/image_default.html"  # ~$0.20 per video
    
    elif budget == "medium":
        return "1920x1080/image_film.html"     # ~$0.30 per video
    
    else:  # High budget, high quality
        return "1920x1080/video_default.html"  # ~$0.50 per video
```

Sources: [config.example.yaml:52-65]()

---

## Performance Tuning

### ComfyUI Backend Optimization

**Self-hosted ComfyUI Performance:**

1. **GPU Selection:**
   - Minimum: NVIDIA RTX 3060 (12GB VRAM) for image workflows
   - Recommended: NVIDIA RTX 4090 (24GB VRAM) for video workflows
   - Production: NVIDIA A100 (40GB/80GB VRAM) for high throughput

2. **ComfyUI Configuration:**
   ```yaml
   # ComfyUI command-line args
   python main.py \
     --listen 0.0.0.0 \
     --port 8188 \
     --preview-method auto \
     --disable-smart-memory  # Disable for consistent performance
   ```

3. **Workflow Optimization:**
   - Use smaller sampling steps for faster generation (trade quality)
   - Reduce output resolution for quicker processing
   - Batch multiple prompts when possible

**Connection Pooling:**

The system reuses ComfyKit connections ([pixelle_video/config/schema.py:71-81]()). Ensure ComfyUI backend can handle concurrent requests:

```python
# ComfyUI backend tuning
max_concurrent_workflows = 4  # Based on GPU VRAM
workflow_timeout = 600  # 10 minutes per workflow
```

Sources: [config.example.yaml:20-49](), [pixelle_video/config/schema.py:71-81]()

### FFmpeg Optimization

**Hardware Acceleration:**

```python
# Modify VideoService to use hardware encoding
ffmpeg_cmd = [
    "ffmpeg",
    "-hwaccel", "cuda",  # NVIDIA GPU acceleration
    # or "videotoolbox" for macOS
    # or "qsv" for Intel Quick Sync
    "-i", "input.mp4",
    "-c:v", "h264_nvenc",  # Hardware encoder
    "-preset", "fast",
    "output.mp4"
]
```

**Parallel Segment Processing:**

Modify frame processor to support parallel FFmpeg operations:

```python
import asyncio

async def process_frames_parallel(frames, max_workers=4):
    semaphore = asyncio.Semaphore(max_workers)
    
    async def process_with_limit(frame):
        async with semaphore:
            return await process_frame(frame)
    
    tasks = [process_with_limit(f) for f in frames]
    return await asyncio.gather(*tasks)
```

**Encoding Presets:**

| Preset | Speed | Quality | Use Case |
|--------|-------|---------|----------|
| `ultrafast` | Fastest | Lowest | Real-time preview |
| `fast` | Fast | Good | Production default |
| `medium` | Moderate | Better | High-quality output |
| `slow` | Slow | Best | Archival quality |

Sources: [Dockerfile:26]() (FFmpeg installation)

### Database for Task History

**Optional: Replace JSON files with database for scalability:**

```python
# Add PostgreSQL for task metadata
import asyncpg

class TaskRepository:
    def __init__(self, db_url):
        self.pool = None
    
    async def save_task(self, task_id: str, metadata: dict):
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO tasks (id, status, created_at, metadata)
                VALUES ($1, $2, NOW(), $3)
                """,
                task_id, metadata["status"], json.dumps(metadata)
            )
    
    async def get_tasks(self, limit=100):
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM tasks ORDER BY created_at DESC LIMIT $1",
                limit
            )
            return [dict(row) for row in rows]
```

**Benefits over JSON files:**
- Efficient querying and pagination
- Better concurrent access handling
- Enable analytics and reporting
- Reduce filesystem I/O

Sources: [pixelle_video/models/]() (data models)

---

## Production Checklist

### Pre-Deployment

- [ ] Configure all API keys in `config.yaml` or environment variables
- [ ] Set up shared filesystem for multi-instance deployments
- [ ] Configure ComfyUI backend (self-hosted or RunningHub)
- [ ] Test video generation end-to-end
- [ ] Set up log aggregation (ELK, Loki, or CloudWatch)
- [ ] Configure health check monitoring
- [ ] Implement backup automation
- [ ] Set up SSL/TLS certificates for HTTPS
- [ ] Configure firewall rules
- [ ] Document disaster recovery procedures

### Post-Deployment

- [ ] Monitor health check endpoints
- [ ] Track disk space usage (`output/` directory)
- [ ] Monitor ComfyKit connection failures
- [ ] Review error logs daily
- [ ] Test backup restoration quarterly
- [ ] Update dependencies monthly
- [ ] Review and rotate API keys quarterly
- [ ] Conduct load testing before traffic spikes
- [ ] Implement rate limiting for public API
- [ ] Set up cost tracking for external services

Sources: [docker-compose.yml:37-42, 78-83]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/dependencies.py](api/dependencies.py)
- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)

</details>



This document provides guidance for developers who want to extend or customize Pixelle-Video. It covers the system's extension points, core abstractions, and development workflows.

**Scope**: This page focuses on architectural understanding and extension mechanisms. For specific topics, see:
- Project file organization → [Project Structure](#7.1)
- Creating custom video generation workflows → [Creating Custom Pipelines](#7.2)
- Designing HTML frame templates → [Creating Custom Templates](#7.3)
- Integrating ComfyUI workflows → [Creating Custom ComfyUI Workflows](#7.4)
- Adding new AI service providers → [Service Integration](#7.5)
- Development environment setup → [Testing and Development Workflow](#7.6)

---

## Key Extension Points

Pixelle-Video provides four primary extension mechanisms:

| Extension Point | Base Class/Interface | Primary Use Case | Complexity |
|-----------------|---------------------|------------------|------------|
| **Pipelines** | `BasePipeline` | Custom video generation workflows | Medium |
| **Templates** | HTML + Jinja2 | Custom frame layouts and styles | Low |
| **Workflows** | ComfyUI JSON | Custom media generation models | Medium |
| **Services** | `ComfyBaseService` | New AI provider integrations | High |

Sources: [pixelle_video/pipelines/base.py:20-33](), [pixelle_video/services/comfy_base_service.py:32-47]()

---

## Developer Architecture Overview

### System Layers from Developer Perspective

```mermaid
graph TB
    subgraph "Extension Points"
        CustomPipe["CustomPipeline<br/>(Inherit BasePipeline)"]
        CustomTemplate["HTML Template<br/>(Jinja2 + Meta Tags)"]
        CustomWorkflow["ComfyUI Workflow<br/>(JSON Configuration)"]
        CustomService["Custom Service<br/>(Inherit ComfyBaseService)"]
    end
    
    subgraph "Core Framework"
        PixelleVideoCore["PixelleVideoCore<br/>service.py"]
        BasePipeline["BasePipeline<br/>pipelines/base.py"]
        
        subgraph "Services"
            LLMService["LLMService<br/>services/llm_service.py"]
            TTSService["TTSService<br/>services/tts_service.py"]
            MediaService["MediaService<br/>services/media.py"]
            VideoService["VideoService<br/>services/video.py"]
            FrameProcessor["FrameProcessor<br/>services/frame_processor.py"]
        end
        
        subgraph "Data Models"
            Storyboard["Storyboard<br/>models/storyboard.py"]
            StoryboardFrame["StoryboardFrame"]
            StoryboardConfig["StoryboardConfig"]
        end
        
        subgraph "Utilities"
            ContentGen["content_generators.py<br/>Pure Functions"]
            TemplateUtil["template_util.py<br/>Template Resolution"]
            OSUtil["os_util.py<br/>Path Management"]
        end
    end
    
    subgraph "Configuration"
        ConfigManager["ConfigManager<br/>config.py<br/>Singleton Pattern"]
        ConfigYAML["config.yaml<br/>User Settings"]
    end
    
    CustomPipe --> BasePipeline
    CustomService --> MediaService
    
    PixelleVideoCore --> LLMService
    PixelleVideoCore --> TTSService
    PixelleVideoCore --> MediaService
    PixelleVideoCore --> VideoService
    PixelleVideoCore --> FrameProcessor
    PixelleVideoCore --> BasePipeline
    
    BasePipeline --> LLMService
    BasePipeline --> TTSService
    BasePipeline --> MediaService
    BasePipeline --> VideoService
    
    FrameProcessor --> Storyboard
    FrameProcessor --> StoryboardFrame
    
    BasePipeline --> ContentGen
    FrameProcessor --> TemplateUtil
    FrameProcessor --> CustomTemplate
    
    MediaService --> CustomWorkflow
    
    ConfigManager --> ConfigYAML
    LLMService --> ConfigManager
    TTSService --> ConfigManager
    MediaService --> ConfigManager
```

**Key Observations**:
- `PixelleVideoCore` [pixelle_video/service.py]() is a singleton service container with lazy initialization.
- `BasePipeline` [pixelle_video/pipelines/base.py]() defines the `__call__(text, **kwargs)` interface.
- Services are dependency-injected via `self.core` in pipeline constructors.
- `Storyboard`, `StoryboardFrame`, `StoryboardConfig` [pixelle_video/models/storyboard.py]() use Pydantic for validation.
- `ComfyKit` [comfykit package]() is lazily initialized per-core instance with hot-reload on config changes.
- Utilities in `pixelle_video/utils/` are pure functions (no state).

Sources: [pixelle_video/service.py](), [pixelle_video/pipelines/base.py](), [pixelle_video/models/storyboard.py](), [pixelle_video/utils/content_generators.py]()

---

## Core Abstractions

### PixelleVideoCore - Service Container

The `PixelleVideoCore` class [pixelle_video/service.py]() is the central service container:

```mermaid
graph LR
    Init["await core.initialize()"]
    Core["PixelleVideoCore<br/>service.py"]
    
    Init --> Core
    
    Core --> LLM["self.llm<br/>LLMService"]
    Core --> TTS["self.tts<br/>TTSService"]
    Core --> Media["self.media<br/>MediaService"]
    Core --> Video["self.video<br/>VideoService"]
    Core --> FrameProc["self.frame_processor<br/>FrameProcessor"]
    Core --> Kit["self._comfykit<br/>ComfyKit (lazy)"]
    Core --> Pipelines["self.pipelines<br/>Dict[str, BasePipeline]"]
```

**Key Methods**:
- `async initialize()` - Initializes services and creates pipeline instances.
- `async generate_video(text, pipeline, **kwargs)` - Entry point, delegates to `self.pipelines[pipeline]`.
- `async _get_or_create_comfykit()` - Lazy `ComfyKit` initialization with config hot-reload.
- `async cleanup()` - Closes `ComfyKit` connections.

**Pipeline Registration**:
Pipelines are instantiated in `initialize()` [pixelle_video/service.py:100-103]():
```python
self.pipelines = {
    "standard": StandardPipeline(self),
    "asset_based": AssetBasedPipeline(self),
}
```

**Dynamic Extension**:
```python
from my_module import MyPipeline
pixelle_video.pipelines["my_pipeline"] = MyPipeline(pixelle_video)
```

Sources: [pixelle_video/service.py](), [pixelle_video/pipelines/standard.py](), [pixelle_video/pipelines/asset_based.py]()

---

### BasePipeline - Workflow Abstraction

`BasePipeline` [pixelle_video/pipelines/base.py]() defines the abstract interface for video generation workflows:

```mermaid
classDiagram
    class BasePipeline {
        <<abstract>>
        +core PixelleVideoCore
        +llm LLMService
        +tts TTSService
        +media MediaService
        +video VideoService
        +__call__(text, **kwargs) VideoGenerationResult
        #_report_progress(callback, event_type, progress, data)
    }
    
    class StandardPipeline {
        +__call__(text, mode, title, n_scenes, frame_template, ...)
        -_check_template_media_type(frame_template) str
    }
    
    class AssetBasedPipeline {
        +__call__(text, mode, assets, ...)
        -_analyze_assets(assets) List[str]
        -_match_narrations_to_assets(narrations, descriptions) List
    }
    
    BasePipeline <|-- StandardPipeline
    BasePipeline <|-- AssetBasedPipeline
```

**Abstract Contract**:
- Must implement `async __call__(self, text: str, **kwargs) -> VideoGenerationResult`.
- Services available via properties: `self.llm`, `self.tts`, `self.media`, `self.video`.
- Use `self._report_progress(callback, event_type, progress, data)` for progress updates.

**Minimal Implementation**:
```python
from pixelle_video.pipelines.base import BasePipeline
from pixelle_video.models.storyboard import VideoGenerationResult

class MinimalPipeline(BasePipeline):
    async def __call__(self, text: str, **kwargs):
        # 1. Generate audio
        audio_path = await self.tts(text)
        
        # 2. Create video from audio
        video_path = await self.video.create_video_from_audio(audio_path)
        
        # 3. Return result
        return VideoGenerationResult(
            video_path=video_path,
            duration=get_duration(audio_path)
        )
```

Sources: [pixelle_video/pipelines/base.py](), [pixelle_video/pipelines/standard.py](), [pixelle_video/pipelines/asset_based.py]()

---

### Data Models - State Management

The system uses Pydantic models for type-safe state management:

```mermaid
graph TB
    SB["Storyboard"]
    Config["StoryboardConfig"]
    Frame["StoryboardFrame"]
    Metadata["ContentMetadata"]
    
    SB --> Config
    SB --> Frame
    SB --> Metadata
    
    Config -.describes.-> Frame
    
    subgraph "StoryboardConfig Fields"
        TaskID["task_id: str"]
        NStory["n_storyboard: int"]
        VoiceID["voice_id: str"]
        ImageW["image_width: int"]
        ImageH["image_height: int"]
        Template["frame_template: str"]
    end
    
    subgraph "StoryboardFrame Fields"
        Index["index: int"]
        Narration["narration: str"]
        ImagePrompt["image_prompt: str"]
        AudioPath["audio_path: str"]
        ImagePath["image_path: str"]
        VideoPath["video_segment_path: str"]
        Duration["duration: float"]
    end
```

**Key Models**:

| Model | File | Purpose |
|-------|------|---------|
| `Storyboard` | `models/storyboard.py` | Root container for entire video state |
| `StoryboardConfig` | `models/storyboard.py` | Generation parameters |
| `StoryboardFrame` | `models/storyboard.py` | Individual scene state |
| `VideoGenerationResult` | `models/storyboard.py` | Final output metadata |
| `ProgressEvent` | `models/progress.py` | Real-time progress updates |

**State Flow**:
1. Pipeline creates `StoryboardConfig` with parameters.
2. Pipeline creates `Storyboard` with config.
3. Pipeline creates `StoryboardFrame` objects for each scene.
4. `FrameProcessor` enriches frames with generated assets.
5. Pipeline returns `VideoGenerationResult` with final video path.

Sources: [pixelle_video/models/storyboard.py]()

---

## Service Architecture

### Service Hierarchy

```mermaid
graph TB
    subgraph "Service Layer"
        LLM["LLMService<br/>Direct OpenAI SDK"]
        TTS["TTSService<br/>Edge-TTS + ComfyKit"]
        Media["MediaService<br/>ComfyKit"]
        Video["VideoService<br/>FFmpeg"]
        FrameProc["FrameProcessor<br/>Orchestrator"]
    end
    
    subgraph "Base Abstractions"
        ComfyBase["ComfyBaseService<br/>Base for ComfyUI services"]
    end
    
    subgraph "External Dependencies"
        OpenAI["OpenAI API"]
        EdgeTTS["Microsoft Edge TTS"]
        ComfyUI["ComfyUI API"]
        FFmpeg["FFmpeg CLI"]
    end
    
    TTS --> ComfyBase
    Media --> ComfyBase
    
    LLM --> OpenAI
    TTS --> EdgeTTS
    TTS --> ComfyUI
    Media --> ComfyUI
    Video --> FFmpeg
```

**Service Responsibilities**:

| Service | File | Primary Responsibility | Key Methods | External Dependency |
|---------|------|------------------------|-------------|---------------------|
| `LLMService` | [pixelle_video/services/llm_service.py]() | Text generation | `__call__(prompt, **kwargs)` | OpenAI SDK |
| `TTSService` | [pixelle_video/services/tts_service.py]() | Text-to-speech | `__call__(text, workflow, **kwargs)` | Edge-TTS / ComfyUI |
| `MediaService` | [pixelle_video/services/media.py]() | Image/video generation | `__call__(prompt, media_type, **kwargs)` | ComfyUI |
| `VideoService` | [pixelle_video/services/video.py]() | Video processing | `concat_videos()`, `add_background_music()` | FFmpeg |
| `FrameProcessor` | [pixelle_video/services/frame_processor.py]() | Frame orchestration | `__call__(storyboard, config)` | All services |
| `HTMLFrameGenerator` | [pixelle_video/services/frame_html.py]() | HTML rendering | `render_frame(template, context)` | html2image |

**Service Call Pattern**:
All services implement `async __call__()` for uniform invocation:

```python
# LLM: Generate text
narrations = await self.llm(
    prompt="Generate 5 narrations about cats",
    temperature=0.7,
    max_tokens=500
)

# TTS: Generate audio
audio_path = await self.tts(
    text="Hello world",
    workflow="selfhost/tts_edge.json",
    voice="zh-CN-YunjianNeural"
)

# Media: Generate image
result = await self.media(
    prompt="A beautiful cat",
    media_type="image",
    width=1024,
    height=1024
)

# Media: Generate video
result = await self.media(
    prompt="A cat running",
    media_type="video",
    width=1024,
    height=1024,
    duration=5.0
)
```

Sources: [pixelle_video/services/llm_service.py](), [pixelle_video/services/tts_service.py](), [pixelle_video/services/media.py](), [pixelle_video/services/video.py](), [pixelle_video/services/frame_processor.py]()

---

## Configuration System

### Configuration Resolution

```mermaid
graph LR
    YAML["config.yaml<br/>(root directory)"]
    Env["Environment Variables<br/>COMFYUI_BASE_URL<br/>RUNNINGHUB_API_KEY"]
    
    Loader["ConfigManager.load()<br/>config.py"]
    
    Schema["ConfigSchema<br/>(Pydantic BaseModel)"]
    
    Singleton["config_manager<br/>(module-level singleton)"]
    
    YAML --> Loader
    Env --> Loader
    
    Loader --> Schema
    Schema --> Singleton
    
    Core["PixelleVideoCore"]
    Services["LLMService<br/>TTSService<br/>MediaService"]
    
    Singleton --> Core
    Singleton --> Services
```

**Configuration Priority** (highest to lowest):
1. `config.yaml` in project root.
2. Environment variables (e.g., `COMFYUI_BASE_URL`, `RUNNINGHUB_API_KEY`).
3. Default values in `ConfigSchema` [pixelle_video/config.py]().

**Access Pattern**:
```python
from pixelle_video.config import config_manager

# Get full config object (Pydantic model)
config = config_manager.config

# Convert to dict
config_dict = config.to_dict()

# Access nested values with type safety
llm_provider = config.llm.provider  # Type: str
comfyui_url = config.comfyui.comfyui_url  # Type: str
```

**Key Configuration Sections**:

| Section | Key | Purpose |
|---------|-----|---------|
| `llm` | `provider`, `api_key`, `model` | LLM provider settings |
| `comfyui` | `comfyui_url`, `runninghub_api_key` | ComfyUI connection settings |
| `comfyui.tts` | `inference_mode`, `default_workflow` | TTS configuration |
| `comfyui.image` | `default_workflow` | Image generation settings |
| `template` | `default_template` | Default frame template |
| `video` | `bgm_volume`, `fps` | Video processing parameters |

**Environment Variable Overrides**:
- `COMFYUI_BASE_URL` → `config.comfyui.comfyui_url`
- `RUNNINGHUB_API_KEY` → `config.comfyui.runninghub_api_key`
- `PIXELLE_VIDEO_ROOT` → Used by resource path resolution [pixelle_video/utils/os_util.py]()

Sources: [pixelle_video/config.py](), [config.example.yaml](), [pixelle_video/utils/os_util.py]()

---

## Pipeline Execution Flow

### Standard Pipeline Code Path

```mermaid
flowchart TD
    Start["StandardPipeline.__call__()<br/>standard.py"]
    
    CheckMode{"mode parameter"}
    
    GenTitle["generate_title()<br/>content_generators.py"]
    
    GenNarr["generate_narrations_from_topic()<br/>content_generators.py<br/>Uses LLMService"]
    SplitScript["split_narration_script()<br/>content_generators.py<br/>Regex-based splitting"]
    
    CheckTemplate{"get_template_type()<br/>template_util.py"}
    
    GenImgPrompt["generate_image_prompts()<br/>content_generators.py<br/>Batched LLM calls (10/batch)"]
    GenVidPrompt["generate_video_prompts()<br/>content_generators.py<br/>Batched LLM calls (10/batch)"]
    SkipPrompt["No media generation<br/>(static template)"]
    
    CreateStoryboard["Create Storyboard<br/>Initialize StoryboardConfig<br/>Create StoryboardFrame list"]
    
    LoopStart["for frame in frames:"]
    
    FrameProc["await frame_processor(<br/>  frame,<br/>  template_path,<br/>  media_type<br/>)<br/>frame_processor.py"]
    
    FrameProcSub["1. TTS (TTSService)<br/>2. Media (MediaService)<br/>3. Render HTML (HTMLFrameGenerator)<br/>4. Create segment (VideoService)"]
    
    FrameProc --> FrameProcSub
    
    Concat["video.concat_videos(<br/>  [f.video_segment_path for f in frames]<br/>)<br/>Uses FFmpeg"]
    
    CheckBGM{"add_bgm?"}
    
    AddBGM["video.add_background_music(<br/>  final_video, bgm_path<br/>)"]
    
    Result["VideoGenerationResult(<br/>  video_path,<br/>  storyboard,<br/>  duration<br/>)"]
    
    Start --> CheckMode
    
    CheckMode -->|"'generate'"| GenNarr
    CheckMode -->|"'fixed'"| SplitScript
    
    GenNarr --> GenTitle
    SplitScript --> GenTitle
    
    GenTitle --> CheckTemplate
    
    CheckTemplate -->|"'image'"| GenImgPrompt
    CheckTemplate -->|"'video'"| GenVidPrompt
    CheckTemplate -->|"'static'"| SkipPrompt
    
    GenImgPrompt --> CreateStoryboard
    GenVidPrompt --> CreateStoryboard
    SkipPrompt --> CreateStoryboard
    
    CreateStoryboard --> LoopStart
    
    LoopStart --> FrameProc
    
    FrameProcSub --> LoopStart
    
    LoopStart -->|"all frames done"| Concat
    
    Concat --> CheckBGM
    
    CheckBGM -->|"True"| AddBGM
    CheckBGM -->|"False"| Result
    
    AddBGM --> Result
```

**Critical Decision Points**:
1. **Mode Selection** (`generate` vs `fixed`): Calls `generate_narrations_from_topic()` or `split_narration_script()`.
2. **Template Type Detection**: Calls `get_template_type(template_name)` → returns `"static"`, `"image"`, or `"video"`.
3. **Prompt Generation Strategy**: Batches of 10 for efficiency when calling LLM.
4. **Frame Processing**: Sequential `await` for each frame (not parallel).

**Code Flow Mapping**:
- Pipeline coordination: [pixelle_video/pipelines/standard.py]()
- Content generation functions: [pixelle_video/utils/content_generators.py]()
- Template type detection: [pixelle_video/utils/template_util.py]()
- Frame-level processing: [pixelle_video/services/frame_processor.py]()
- Video assembly: [pixelle_video/services/video.py]()

Sources: [pixelle_video/pipelines/standard.py](), [pixelle_video/services/frame_processor.py](), [pixelle_video/utils/content_generators.py](), [pixelle_video/utils/template_util.py](), [pixelle_video/services/video.py]()

---

## Template System Architecture

### Template Resolution and Media Type Detection

```mermaid
graph TB
    TemplateReq["Template Name<br/>e.g., '1080x1920/image_default.html'"]
    
    GetResPath["get_resource_path(<br/>  'templates',<br/>  template_name<br/>)<br/>os_util.py"]
    
    CheckCustom{"File exists in<br/>data/templates/?"}
    
    DefaultPath["templates/{template}"]
    CustomPath["data/templates/{template}"]
    
    HTMLGen["HTMLFrameGenerator<br/>frame_html.py"]
    
    ParseMeta["parse_template()<br/>Reads <meta> tags<br/>video-width<br/>video-height<br/>media-width<br/>media-height"]
    
    TypeDetect["get_template_type(<br/>  template_name<br/>)<br/>template_util.py"]
    
    TypeResult["Returns:<br/>'static'<br/>'image'<br/>'video'"]
    
    TemplateReq --> GetResPath
    
    GetResPath --> CheckCustom
    
    CheckCustom -->|"Yes"| CustomPath
    CheckCustom -->|"No"| DefaultPath
    
    CustomPath --> HTMLGen
    DefaultPath --> HTMLGen
    
    HTMLGen --> ParseMeta
    
    TemplateReq --> TypeDetect
    TypeDetect --> TypeResult
```

**Template Naming Convention**:
Templates must follow the prefix-based naming pattern:
- `static_*.html`: Pure HTML/CSS, no AI media generation.
- `image_*.html`: Requires AI-generated image via `MediaService`.
- `video_*.html`: Requires AI-generated video via `MediaService`.

**Template Meta Tag Schema**:
```html
<!-- Video frame dimensions -->
<meta name="video-width" content="1080">
<meta name="video-height" content="1920">

<!-- Optional: specify different AI media dimensions -->
<meta name="media-width" content="1024">
<meta name="media-height" content="1024">
```

**Resolution Code Path**:
```python
# In pipelines/standard.py or frame_processor.py
from pixelle_video.utils.os_util import get_resource_path
from pixelle_video.utils.template_util import get_template_type

# Resolve path: data/templates/ > templates/
template_path = get_resource_path("templates", "1080x1920/image_default.html")

# Detect type from filename prefix
media_type = get_template_type("image_default.html")  # Returns "image"
```

**Type Detection Logic** [pixelle_video/utils/template_util.py:20-28]():
```python
def get_template_type(template_name: str) -> str:
    if template_name.startswith("static_"):
        return "static"
    elif template_name.startswith("image_"):
        return "image"
    elif template_name.startswith("video_"):
        return "video"
    else:
        return "static"  # Default fallback
```

Sources: [pixelle_video/utils/template_util.py](), [pixelle_video/utils/os_util.py](), [pixelle_video/services/frame_html.py]()

---

## ComfyUI Workflow Integration

### Workflow Resolution Path

```mermaid
graph TB
    WorkflowReq["Workflow Key<br/>e.g., 'selfhost/image_flux.json'"]
    
    GetDefault["_get_default_workflow()<br/>From config.comfyui.{service}.default_workflow"]
    
    ScanWF["_scan_workflows()<br/>Scans workflows/ and data/workflows/"]
    
    ResolveWF["_resolve_workflow(workflow_key)<br/>Returns workflow_info dict<br/>ComfyBaseService"]
    
    WorkflowInfo["workflow_info = {<br/>  'name': 'image_flux.json',<br/>  'source': 'selfhost',<br/>  'path': '/abs/path/to/workflow',<br/>  'key': 'selfhost/image_flux.json',<br/>  'workflow_id': '123' (optional)<br/>}"]
    
    CheckSource{"source ==<br/>'runninghub'?"}
    
    UseWorkflowID["Use workflow_info['workflow_id']<br/>for RunningHub API"]
    UseFilePath["Use workflow_info['path']<br/>for local ComfyUI"]
    
    GetKit["await core._get_or_create_comfykit()<br/>Lazy init + hot-reload"]
    
    Execute["await kit.execute(<br/>  workflow,<br/>  params<br/>)"]
    
    WorkflowReq --> ScanWF
    ScanWF --> ResolveWF
    ResolveWF --> WorkflowInfo
    
    WorkflowInfo --> CheckSource
    
    CheckSource -->|"Yes"| UseWorkflowID
    CheckSource -->|"No"| UseFilePath
    
    UseWorkflowID --> GetKit
    UseFilePath --> GetKit
    
    GetKit --> Execute
```

**Workflow Directory Structure**:
```
workflows/
├── selfhost/              # For self-hosted ComfyUI
│   ├── tts_edge.json
│   ├── image_flux.json
│   └── video_wan2.1.json
└── runninghub/            # For RunningHub cloud
    ├── image_flux.json    # Contains {"workflow_id": "123456", ...}
    └── video_fusionx.json

data/                   # User custom overrides (gitignored)
└── workflows/          # Custom workflows (same structure as workflows/)
    ├── selfhost/
    └── runninghub/
```

**Workflow Resolution Code** [pixelle_video/services/comfy_base_service.py:70-126]():

1. **Scan workflows** (`_scan_workflows()`):
   - Calls `list_resource_dirs("workflows")` to get all source directories.
   - For each source, calls `list_resource_files("workflows", source)` to get JSON files.
   - Filters by `WORKFLOW_PREFIX` (e.g., `"tts_"` for TTS service).
   - Parses each JSON to extract metadata (workflow_id for RunningHub).

2. **Resolve workflow** (`_resolve_workflow(workflow_key)`):
   - Looks up workflow by key (e.g., `"selfhost/image_flux.json"`).
   - Returns workflow info dict with path, source, and optional workflow_id.

3. **Execute workflow**:
```python
# In TTSService or MediaService
workflow_info = self._resolve_workflow(workflow)

# Get shared ComfyKit instance from core
kit = await self.core._get_or_create_comfykit()

# Route based on source
if workflow_info["source"] == "runninghub":
    result = await kit.execute(
        workflow_info["workflow_id"],  # RunningHub workflow ID
        params
    )
else:
    result = await kit.execute(
        workflow_info["path"],  # Local file path
        params
    )
```

**ComfyKit Instance Management** [pixelle_video/service.py:120-136]():
- `ComfyKit` is lazily initialized in `PixelleVideoCore._get_or_create_comfykit()`.
- Configuration is hot-reloaded: if config changes, old instance is closed and new one created.
- Instance is shared across all services for connection pooling.

Sources: [pixelle_video/services/comfy_base_service.py](), [pixelle_video/service.py](), [pixelle_video/services/tts_service.py](), [pixelle_video/services/media.py]()

---

## Development Workflow Essentials

### Entry Points and Development Commands

The project defines CLI entry points in [pyproject.toml]():

```toml
[project.scripts]
pixelle-video = "pixelle_video.cli:main"
pvideo = "pixelle_video.cli:main"
```

**CLI Implementation**: [pixelle_video/cli.py]() - Command-line interface with pipeline selection.

**Development Commands**:

| Task | Command | Notes |
|------|---------|-------|
| Install dependencies | `uv sync` | Install production dependencies |
| Install with dev tools | `uv sync --extra dev` | Add pytest, ruff |
| Run CLI | `uv run pixelle-video --help` | Entry point: [pixelle_video/cli.py]() |
| Run web UI | `uv run streamlit run web/app.py` | Port 8501, entry: [web/app.py]() |
| Run API server | `uv run python api/app.py` | Port 8000, entry: [api/app.py]() |
| Run tests | `uv run pytest` | Test directory: [tests/]() |
| Lint code | `uv run ruff check .` | Config: [pyproject.toml]() |
| Format code | `uv run ruff format .` | Auto-fix style issues |

**Package Structure**:
```
pixelle-video/
├── pyproject.toml          # Package metadata and entry points
├── uv.lock                 # Locked dependencies
├── pixelle_video/          # Main package
│   └── cli.py              # CLI entry point
├── web/
│   └── app.py              # Web UI entry point
├── api/
│   └── app.py              # API entry point
└── tests/                  # Test suite
```

**Environment Setup**:
```bash
# Clone repository
git clone https://github.com/AIDC-AI/Pixelle-Video.git
cd Pixelle-Video

# Install dependencies
uv sync --extra dev

# Copy example config
cp config.example.yaml config.yaml

# Edit config (add API keys)
vim config.yaml
```

Sources: [pyproject.toml](), [pixelle_video/cli.py](), [web/app.py](), [api/app.py]()

---

### Dependency Management

**Core Dependencies** [pyproject.toml]():

| Category | Package | Version | Purpose | Key Usage |
|----------|---------|---------|---------|-----------|
| **LLM** | `openai` | `>=2.6.0` | OpenAI SDK | [pixelle_video/services/llm_service.py]() |
| **TTS** | `edge-tts` | `==7.2.1` | Microsoft Edge TTS | [pixelle_video/utils/tts_util.py]() |
| **Media** | `comfykit` | `>=0.1.11` | ComfyUI workflows | [pixelle_video/services/media.py](), [pixelle_video/services/tts_service.py]() |
| **Video** | `ffmpeg-python` | `>=0.2.0` | FFmpeg wrapper | [pixelle_video/services/video.py]() |
| **Templates** | `html2image` | `>=2.0.7` | HTML rendering | [pixelle_video/services/frame_html.py]() |
| **Web UI** | `streamlit` | `>=1.40.0` | Web interface | [web/app.py]() |
| **REST API** | `fastapi` | `>=0.115.0` | API framework | [api/app.py]() |
| **Data** | `pydantic` | `>=2.0.0` | Validation | [pixelle_video/models/storyboard.py]() |
| **HTTP** | `httpx` | `>=0.28.1` | Async HTTP client | Various services |
| **Logging** | `loguru` | `>=0.7.0` | Structured logging | All modules |

**Development Dependencies**:
```toml
[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",           # Testing framework
    "pytest-asyncio>=0.23.0",  # Async test support
    "ruff>=0.6.0",             # Linter and formatter
]
```

**External System Requirements**:
- **FFmpeg**: Must be installed and in PATH for video processing.
- **Chromium**: Required by html2image for HTML rendering (auto-installed on first run).
- **Python**: 3.11 or higher (specified in `requires-python`).

Sources: [pyproject.toml](), [README.md]()

---

### Project Structure Quick Reference

**Core Package Structure**:
```
pixelle_video/
├── __init__.py         # Package exports
├── cli.py              # CLI entry point: main()
├── config.py           # ConfigManager singleton
├── service.py          # PixelleVideoCore
├── tts_voices.py       # Edge TTS voice mappings
│
├── models/             # Pydantic data models
│   ├── __init__.py
│   ├── storyboard.py   # Storyboard, StoryboardFrame, StoryboardConfig
│   ├── progress.py     # ProgressEvent
│   └── media.py        # MediaResult
│
├── pipelines/          # Video generation workflows
│   ├── __init__.py
│   ├── base.py         # BasePipeline (abstract)
│   ├── standard.py     # StandardPipeline (main workflow)
│   └── asset_based.py  # AssetBasedPipeline (user assets)
│
├── services/           # AI and processing services
│   ├── __init__.py
│   ├── comfy_base_service.py  # Base class for ComfyUI services
│   ├── llm_service.py         # LLMService (OpenAI SDK)
│   ├── tts_service.py         # TTSService (Edge-TTS + ComfyUI)
│   ├── media.py               # MediaService (image/video via ComfyUI)
│   ├── video.py               # VideoService (FFmpeg operations)
│   ├── frame_processor.py     # FrameProcessor (per-frame orchestration)
│   └── frame_html.py          # HTMLFrameGenerator (HTML rendering)
│
├── utils/              # Pure utility functions
│   ├── __init__.py
│   ├── content_generators.py  # LLM-based content generation
│   ├── template_util.py       # Template resolution and type detection
│   ├── tts_util.py            # Edge TTS helpers
│   └── os_util.py             # Path resolution and resource management
│
└── prompts/            # LLM prompt templates
    └── *.json          # Structured prompts for narration, title, etc.
```

**Resource Directories**:
```
templates/              # Built-in HTML templates
├── 1080x1920/         # Vertical (TikTok, Instagram Stories)
│   ├── static_*.html
│   ├── image_*.html
│   └── video_*.html
└── 1920x1080/         # Horizontal (YouTube)

workflows/              # Built-in ComfyUI workflows
├── selfhost/          # For local ComfyUI
│   ├── tts_*.json
│   ├── image_*.json
│   └── video_*.json
└── runninghub/        # For RunningHub cloud
    └── *.json

data/                   # User custom overrides (gitignored)
├── templates/         # Custom templates (overrides templates/)
├── workflows/         # Custom workflows (overrides workflows/)
└── bgm/               # Custom background music

output/                 # Generated videos (gitignored)
└── {task_id}/         # Per-task output directory
    ├── frames/        # Intermediate frame files
    ├── final.mp4      # Final video
    └── metadata.json  # Generation metadata
```

**Interface Entry Points**:
```
web/                    # Streamlit web UI
├── app.py             # Main entry: st.run
├── i18n.py            # Internationalization
└── state/
    └── session.py     # Session state management

api/                    # FastAPI REST API
├── app.py             # Main entry: uvicorn
├── dependencies.py    # Dependency injection
└── routers/           # API route handlers
    ├── llm.py
    ├── tts.py
    ├── image.py
    └── video.py
```

**Configuration Files**:
```
config.yaml            # User configuration (gitignored)
config.example.yaml    # Example configuration
pyproject.toml         # Package metadata, dependencies, entry points
uv.lock                # Locked dependencies
```

For detailed explanation of each component, see [Project Structure](#7.1).

Sources: Repository directory structure, [pixelle_video/__init__.py](), [web/app.py](), [api/app.py]()

---

## Quick Start for Extension

### Adding a Custom Pipeline

**1. Create Pipeline Class** (inherit from `BasePipeline`):
```python
# my_pipeline.py
from pixelle_video.pipelines.base import BasePipeline
from pixelle_video.models.storyboard import VideoGenerationResult
from typing import Optional, Callable

class MyPipeline(BasePipeline):
    """Custom pipeline that processes text in a unique way"""
    
    async def __call__(
        self,
        text: str,
        n_scenes: int = 5,
        progress_callback: Optional[Callable] = None,
        **kwargs
    ) -> VideoGenerationResult:
        # Report progress
        self._report_progress(progress_callback, "processing_input", 0.1)
        
        # Your custom content processing
        narrations = self._split_text_custom(text, n_scenes)
        
        # Process each scene
        audio_paths = []
        for i, narration in enumerate(narrations):
            # Generate audio using inherited TTS service
            audio = await self.tts(narration)
            audio_paths.append(audio)
            
            # Report progress
            progress = 0.1 + (i + 1) / len(narrations) * 0.8
            self._report_progress(progress_callback, "generating_audio", progress)
        
        # Concatenate audio files
        final_video = await self.video.create_video_from_audio_list(audio_paths)
        
        # Report completion
        self._report_progress(progress_callback, "completed", 1.0)
        
        return VideoGenerationResult(
            video_path=final_video,
            duration=sum(get_duration(a) for a in audio_paths)
        )
    
    def _split_text_custom(self, text: str, n: int) -> list[str]:
        # Your custom splitting logic
        words = text.split()
        chunk_size = len(words) // n
        return [' '.join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
```

**2. Register Pipeline** (in your application code):
```python
from pixelle_video.service import PixelleVideoCore
from my_pipeline import MyPipeline

# Initialize core
core = PixelleVideoCore()
await core.initialize()

# Register custom pipeline
core.pipelines["my_pipeline"] = MyPipeline(core)

# Use it
result = await core.generate_video(
    text="Your content here",
    pipeline="my_pipeline",
    n_scenes=7
)
```

**3. Alternative: Modify service.py** (if you want it built-in):
Edit [pixelle_video/service.py:100-103]() `initialize()` method:
```python
async def initialize(self):
    # ... existing initialization ...
    
    # Register custom pipeline
    from my_pipeline import MyPipeline
    self.pipelines["my_pipeline"] = MyPipeline(self)
```

**Key Concepts**:
- Inherit from `BasePipeline` [pixelle_video/pipelines/base.py]().
- Implement `async __call__(text, **kwargs) -> VideoGenerationResult`.
- Access services via `self.llm`, `self.tts`, `self.media`, `self.video`.
- Use `self._report_progress(callback, event_type, progress)` for progress updates.
- Return `VideoGenerationResult` from `models/storyboard.py`.

For detailed pipeline development, see [Creating Custom Pipelines](#7.2).

Sources: [pixelle_video/pipelines/base.py](), [pixelle_video/pipelines/standard.py](), [pixelle_video/service.py]()

---

### Adding a Custom Template

**1. Create HTML Template File**:

Place in `data/templates/1080x1920/image_my_template.html`:
```html
<!DOCTYPE html>
<html>
<head>
    <!-- Required meta tags for frame dimensions -->
    <meta name="video-width" content="1080">
    <meta name="video-height" content="1920">
    
    <!-- Optional: specify different AI media dimensions -->
    <meta name="media-width" content="1024">
    <meta name="media-height" content="1024">
    
    <style>
        body {
            margin: 0;
            width: 1080px;
            height: 1920px;
            overflow: hidden;
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        
        .container {
            width: 100%;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            padding: 60px;
            box-sizing: border-box;
        }
        
        .media {
            width: 900px;
            height: 900px;
            border-radius: 20px;
            object-fit: cover;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        
        .text {
            margin-top: 40px;
            font-size: 48px;
            color: white;
            text-align: center;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- AI-generated image will be inserted here -->
        <img class="media" src="{{ image }}" alt="Generated Image">
        
        <!-- Narration text -->
        <div class="text">{{ text }}</div>
    </div>
</body>
</html>
```

**2. Use Template in Pipeline**:
```python
result = await pixelle_video.generate_video(
    text="Your content",
    pipeline="standard",
    mode="generate",
    frame_template="1080x1920/image_my_template.html"
)
```

**Template Naming Requirements**:
- **Prefix**: Must start with `static_`, `image_`, or `video_` to indicate media type.
- **Location**: Place in `data/templates/{aspect_ratio}/` for custom templates.
- **Fallback**: System templates in `templates/{aspect_ratio}/` are used if custom not found.

**Template Context Variables** (available in Jinja2):
- `{{ title }}` - Video title (string).
- `{{ text }}` - Current frame narration text (string).
- `{{ image }}` - Path to AI-generated image (string, for image templates).
- `{{ video }}` - Path to AI-generated video (string, for video templates).
- Custom parameters defined in template (see [Creating Custom Templates](#7.3)).

**Meta Tag Reference**:
- `video-width`, `video-height`: Output frame dimensions.
- `media-width`, `media-height`: AI media generation dimensions (optional).
- Parsed by `HTMLFrameGenerator` [pixelle_video/services/frame_html.py]().

For detailed template development, see [Creating Custom Templates](#7.3).

Sources: [templates/](), [pixelle_video/services/frame_html.py](), [pixelle_video/utils/template_util.py]()

---

## Next Steps

- **[Project Structure](#7.1)**: Understand file organization.
- **[Creating Custom Pipelines](#7.2)**: Build custom workflows.
- **[Creating Custom Templates](#7.3)**: Design frame layouts.
- **[Creating Custom ComfyUI Workflows](#7.4)**: Integrate AI models.
- **[Service Integration](#7.5)**: Add new AI providers.
- **[Testing and Development Workflow](#7.6)**: Development best practices.

For architectural deep dives, see [Architecture](#3).

For deployment strategies, see [Deployment](#6).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)
- [pyproject.toml](pyproject.toml)
- [resources/discord.png](resources/discord.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive overview of the Pixelle-Video codebase organization, covering the directory layout, module structure, and key files. This information is essential for developers who want to extend or customize the system.

For information about creating custom components, see [Creating Custom Pipelines](#7.2), [Creating Custom Templates](#7.3), and [Creating Custom ComfyUI Workflows](#7.4). For deployment-specific file organization, see [Docker Deployment](#6.1) and [Windows Portable Package](#6.2).

---

## Root Directory Structure

The project follows a clear separation between application code, resources, user data, and generated outputs.

### Directory Organization Diagram

```mermaid
graph TB
    Root["Repository Root"]

    Root --> PkgDir["pixelle_video/<br/>(Main Package)"]
    Root --> WebDir["web/<br/>(Streamlit UI)"]
    Root --> APIDir["api/<br/>(FastAPI Server)"]

    Root --> Templates["templates/<br/>(Default HTML Templates)"]
    Root --> Workflows["workflows/<br/>(Default ComfyUI Workflows)"]
    Root --> BGM["bgm/<br/>(Default Background Music)"]

    Root --> DataDir["data/<br/>(User Custom Resources)"]
    Root --> OutputDir["output/<br/>(Generated Videos)"]
    Root --> TempDir["temp/<br/>(Temporary Files)"]

    Root --> ConfigFiles["Configuration Files"]
    Root --> DocsDir["docs/<br/>(Documentation)"]
    Root --> GithubDir[".github/<br/>(CI/CD Workflows)"]

    ConfigFiles --> PyProject["pyproject.toml"]
    ConfigFiles --> UVLock["uv.lock"]
    ConfigFiles --> ConfigYAML["config.yaml"]
    ConfigFiles --> GitIgnore[".gitignore"]

    DataDir --> DataTemplates["data/templates/"]
    DataDir --> DataWorkflows["data/workflows/"]
    DataDir --> DataBGM["data/bgm/"]

    OutputDir --> TaskDirs["Task Directories<br/>{task_id}/"]

    TempDir --> TempFiles["Temporary Processing Files"]
```

**Sources:** [.gitignore:1-76](), [pyproject.toml:1-58]()

### Key Directory Purposes

| Directory | Purpose | Gitignored | Notes |
|-----------|---------|------------|-------|
| `pixelle_video/` | Main Python package | No | Core application code |
| `web/` | Streamlit web UI | No | Primary user interface |
| `api/` | FastAPI REST API server | No | Programmatic access |
| `templates/` | Default HTML templates | No | Shipped with package |
| `workflows/` | Default ComfyUI workflows | No | Shipped with package |
| `bgm/` | Default background music | No | Shipped with package |
| `data/` | User custom resources | Yes | Custom overrides |
| `output/` | Generated video outputs | Yes | Task-based organization |
| `temp/` | Temporary processing files | Yes | Automatically cleaned |
| `docs/` | Documentation source | No | MkDocs materials |
| `.github/` | CI/CD workflows | No | GitHub Actions |

**Sources:** [.gitignore:42-69]()

---

## Package Structure (pixelle_video/)

The main package is organized into logical modules following a service-oriented architecture.

### Package Module Hierarchy

```mermaid
graph TB
    PkgRoot["pixelle_video/"]

    PkgRoot --> Services["services/<br/>(Service Layer)"]
    PkgRoot --> Pipelines["pipelines/<br/>(Video Generation Pipelines)"]
    PkgRoot --> Models["models/<br/>(Data Models)"]
    PkgRoot --> Utils["utils/<br/>(Utility Modules)"]
    PkgRoot --> CliModule["cli.py<br/>(CLI Entry Point)"]
    PkgRoot --> ServiceModule["service.py<br/>(PixelleVideoCore)"]

    Services --> BaseService["comfy_base_service.py<br/>ComfyBaseService"]
    Services --> LLMSvc["llm.py<br/>LLMService"]
    Services --> TTSSvc["tts_service.py<br/>TTSService"]
    Services --> MediaSvc["media.py<br/>MediaService"]
    Services --> VideoSvc["video.py<br/>VideoService"]
    Services --> AnalysisSvc["image_analysis.py<br/>ImageAnalysisService<br/>video_analysis.py<br/>VideoAnalysisService"]
    Services --> FrameProcSvc["frame_processor.py<br/>FrameProcessor"]
    Services --> HTMLGenSvc["frame_html.py<br/>HTMLFrameGenerator"]

    BaseService -.->|"inherits"| TTSSvc
    BaseService -.->|"inherits"| MediaSvc
    BaseService -.->|"inherits"| AnalysisSvc

    Pipelines --> BasePipeline["base.py<br/>BasePipeline<br/>linear.py<br/>LinearVideoPipeline"]
    Pipelines --> StandardPipeline["standard.py<br/>StandardPipeline"]
    Pipelines --> AssetPipeline["asset_based.py<br/>AssetBasedPipeline"]
    Pipelines --> CustomPipeline["custom.py<br/>CustomPipeline"]

    Models --> ConfigModel["config.py<br/>ConfigManager"]
    Models --> StoryboardModel["storyboard.py<br/>Storyboard<br/>StoryboardFrame<br/>StoryboardConfig"]
    Models --> ProgressModel["progress.py<br/>ProgressEvent"]
    Models --> ResultModel["result.py<br/>VideoGenerationResult"]
    Models --> MediaModel["media.py<br/>MediaResult"]

    Utils --> OSUtil["os_util.py<br/>Path Management"]
    Utils --> TemplateUtil["template_util.py<br/>Template Resolution"]
    Utils --> ContentGen["content_generators.py<br/>Content Helpers"]
    Utils --> TTSUtil["tts_util.py<br/>edge_tts()"]
```

**Sources:** [pixelle_video/services/comfy_base_service.py:32-314](), [pixelle_video/services/media.py:29-288](), [pixelle_video/services/tts_service.py:30-319](), [pixelle_video/pipelines/__init__.py:20-33]()

### Core Modules Description

| Module Path | Primary Classes/Functions | Purpose |
|-------------|--------------------------|---------|
| `cli.py` | `main()` | Entry point for `pixelle-video` and `pvideo` commands |
| `service.py` | `PixelleVideoCore` | Unified service facade, orchestration layer |
| **Service Layer** | | |
| `services/comfy_base_service.py` | `ComfyBaseService` | Base class for ComfyUI workflow services |
| `services/llm.py` | `LLMService` | LLM integration (OpenAI, Qwen, DeepSeek, Ollama) |
| `services/tts_service.py` | `TTSService` | Text-to-speech (Edge-TTS via `edge_tts()`, ComfyUI workflows) |
| `services/media.py` | `MediaService` | Image/video generation via ComfyUI workflows |
| `services/image_analysis.py` | `ImageAnalysisService` | Image content analysis via ComfyUI |
| `services/video_analysis.py` | `VideoAnalysisService` | Video content analysis via ComfyUI |
| `services/video.py` | `VideoService` | FFmpeg video processing and composition |
| `services/frame_processor.py` | `FrameProcessor` | Frame-level processing orchestration (TTS→Media→Compose→Segment) |
| `services/frame_html.py` | `HTMLFrameGenerator` | HTML template rendering to images via Playwright |
| **Pipeline Layer** | | |
| `pipelines/base.py` | `BasePipeline`, `LinearVideoPipeline` | Abstract base classes for video generation pipelines |
| `pipelines/standard.py` | `StandardPipeline` | Standard topic/script-to-video workflow |
| `pipelines/asset_based.py` | `AssetBasedPipeline` | User asset-based video generation |
| `pipelines/custom.py` | `CustomPipeline` | Custom script-based workflow |
| **Data Models** | | |
| `models/config.py` | `ConfigManager`, `ConfigSchema` | Configuration management with Pydantic validation |
| `models/storyboard.py` | `Storyboard`, `StoryboardFrame`, `StoryboardConfig` | Video generation state management |
| `models/progress.py` | `ProgressEvent` | Real-time progress tracking events |
| `models/result.py` | `VideoGenerationResult` | Final output wrapper with metadata |
| `models/media.py` | `MediaResult` | Media generation result (image or video) |
| **Utilities** | | |
| `utils/os_util.py` | Path utilities (`get_root_path()`, `create_task_id()`, etc.) | File system operations and resource resolution |
| `utils/template_util.py` | Template utilities | Template discovery and metadata parsing |
| `utils/content_generators.py` | Content helpers | LLM prompt generation helpers |
| `utils/tts_util.py` | `edge_tts()` | Local Edge TTS synthesis function |

**Sources:** [pyproject.toml:38-40](), [pixelle_video/services/comfy_base_service.py:32-314](), [pixelle_video/services/media.py:29-288](), [pixelle_video/services/tts_service.py:30-319](), [pixelle_video/models/media.py:21-73](), [pixelle_video/pipelines/__init__.py:20-33](), [pixelle_video/services/frame_html.py:39-54]()

---

## User Interface Structure

The system provides three user interfaces, each in its own top-level directory. Each interface manages `PixelleVideoCore` instances differently based on their deployment context.

### Core Instance Management Patterns

| Interface | Instance Strategy | Location | Rationale |
|-----------|------------------|----------|-----------|
| **Web UI** | Per-session instance with config hot-reload | `web/state/session.py::get_pixelle_video()` | Isolates user sessions, enables real-time config updates |
| **REST API** | Global singleton | `api/dependencies.py::get_pixelle_video()` | Shared resources across requests, efficient for stateless operations |
| **CLI** | Direct instantiation per command | `pixelle_video/cli.py::main()` | One-off execution, no caching needed |

**Sources:** [web/state/session.py:42-89](), [api/dependencies.py:26-49]()

### UI Components Diagram

```mermaid
graph TB
    UIs["User Interfaces"]

    UIs --> WebUI["web/"]
    UIs --> APIUI["api/"]
    UIs --> CLI["CLI<br/>(pixelle_video/cli.py)"]

    WebUI --> AppPy["app.py<br/>Streamlit Entry Point"]
    WebUI --> WebState["state/session.py<br/>init_session_state()<br/>get_pixelle_video()"]
    WebUI --> WebComponents["components/<br/>UI Components"]
    WebUI --> WebPages["pages/<br/>Multi-page App"]
    WebUI --> WebI18n["i18n/<br/>Internationalization"]

    APIUI --> APIAppPy["app.py<br/>FastAPI Application"]
    APIUI --> APIDeps["dependencies.py<br/>get_pixelle_video()"]
    APIUI --> APIRoutes["routes/<br/>API Endpoints"]
    APIUI --> APISchemas["schemas/<br/>Request/Response Models"]

    CLI --> CLICommands["CLI Commands<br/>(main() entry point)"]

    WebState --> CoreInstance["PixelleVideoCore<br/>(per-session instance)"]
    APIDeps --> CoreSingleton["PixelleVideoCore<br/>(global singleton)"]
    CLICommands --> CoreDirect["PixelleVideoCore<br/>(direct instantiation)"]
```

**Sources:** [pyproject.toml:38-40](), [web/state/session.py:42-89](), [api/dependencies.py:26-49]()

### Entry Point Configuration

The package defines two CLI entry points in `pyproject.toml`:

```toml
[project.scripts]
pixelle-video = "pixelle_video.cli:main"
pvideo = "pixelle_video.cli:main"
```

Both commands map to the same `main()` function, with `pvideo` serving as a shorter alias for convenience.

**Sources:** [pyproject.toml:38-40]()

### Web UI Session State Management

The Streamlit web UI uses session-based instance caching with automatic config change detection:

```python
# From web/state/session.py:42-89
def get_pixelle_video():
    """
    Get initialized Pixelle-Video instance with proper caching and cleanup.
    Uses st.session_state to cache the instance per user session.
    ComfyKit is lazily initialized and automatically recreated on config changes.
    """
    # Compute config hash for change detection
    config_hash = hashlib.md5(json.dumps(comfyui_config, sort_keys=True).encode()).hexdigest()

    # Check if we need to create or recreate core instance
    if 'pixelle_video' not in st.session_state or \
       st.session_state.get('pixelle_video_config_hash') != config_hash:
        # Cleanup old instance and create new one
        pixelle_video = PixelleVideoCore()
        await pixelle_video.initialize()
        st.session_state.pixelle_video = pixelle_video
        st.session_state.pixelle_video_config_hash = config_hash
```

This pattern enables:
- **Isolation**: Each user session has its own `PixelleVideoCore` instance
- **Hot Reload**: Config changes trigger automatic instance recreation
- **Resource Cleanup**: Old instances are properly cleaned up before replacement

**Sources:** [web/state/session.py:42-89]()

### API Global Singleton Pattern

The FastAPI REST API uses a global singleton for efficiency:

```python
# From api/dependencies.py:26-49
_pixelle_video_instance: PixelleVideoCore = None

async def get_pixelle_video() -> PixelleVideoCore:
    global _pixelle_video_instance

    if _pixelle_video_instance is None:
        _pixelle_video_instance = PixelleVideoCore()
        await _pixelle_video_instance.initialize()

    return _pixelle_video_instance
```

This pattern enables:
- **Resource Sharing**: All API requests share the same `ComfyKit` instance
- **Efficiency**: No overhead from per-request initialization
- **Stateless Operations**: Suitable for REST API semantics

**Sources:** [api/dependencies.py:26-49]()

---

## Resource Directory System

Resources follow a two-tier override system: default resources in the repository root, and custom overrides in `data/`.

### Resource Override Architecture

```mermaid
graph LR
    Request["get_resource_path()<br/>Request"]

    Resolver["Resource Resolution<br/>(os_util.py:312-359)"]
    Request --> Resolver

    CheckCustom{"Exists in<br/>data/?"}
    Resolver --> CheckCustom
    CheckCustom -->|"Yes"| CustomPath["data/{resource_type}/{path}<br/>(Custom - Priority 1)"]
    CheckCustom -->|"No"| CheckDefault{"Exists in<br/>root?"}

    CheckDefault -->|"Yes"| DefaultPath["{resource_type}/{path}<br/>(Default - Priority 2)"]
    CheckDefault -->|"No"| NotFound["FileNotFoundError"]

    CustomPath --> Return["Return Path String"]
    DefaultPath --> Return
```

**Sources:** [pixelle_video/utils/os_util.py:312-359]()

### Resource Types and Locations

| Resource Type | Default Location | Custom Override Location | File Types |
|--------------|------------------|-------------------------|------------|
| HTML Templates | `templates/{resolution}/` | `data/templates/{resolution}/` | `.html` |
| ComfyUI Workflows | `workflows/{deployment}/` | `data/workflows/{deployment}/` | `.json` |
| Background Music | `bgm/` | `data/bgm/` | `.mp3`, `.wav`, `.ogg` |

**Sources:** [pixelle_video/utils/os_util.py:312-475]()

### Template Directory Structure

```
templates/
├── 1080x1920/           # Vertical format (portrait)
│   ├── static_*.html    # Text-only templates
│   ├── image_*.html     # Image + text templates
│   └── video_*.html     # Video + text templates
├── 1920x1080/           # Horizontal format (landscape)
└── 1080x1080/           # Square format

data/templates/          # Custom override (same structure)
```

**Sources:** [pixelle_video/utils/os_util.py:312-359]()

### Workflow Directory Structure

```
workflows/
├── selfhost/            # Local ComfyUI workflows
│   ├── tts_*.json       # TTS workflows (Edge-TTS, Index-TTS, etc.)
│   ├── image_*.json     # Image generation workflows (FLUX, SD, etc.)
│   └── video_*.json     # Video generation workflows (WAN 2.1, etc.)
└── runninghub/          # Cloud API workflows (RunningHub)
    ├── tts_*.json       # Cloud TTS workflows
    ├── image_*.json     # Cloud image workflows
    └── video_*.json     # Cloud video workflows

data/workflows/          # Custom override (same structure)
```

Workflow files are discovered via `ComfyBaseService._scan_workflows()` which:
- Scans both `selfhost/` and `runninghub/` subdirectories
- Filters by prefix (`tts_`, `image_`, `video_`)
- Merges custom overrides from `data/workflows/`
- Returns structured workflow info with `workflow_id` for RunningHub workflows

**Sources:** [pixelle_video/utils/os_util.py:312-359](), [pixelle_video/services/comfy_base_service.py:70-125]()

### Resource Utility Functions

The `os_util.py` module provides functions for resource management with automatic custom/default merging:

| Function | Purpose | Example Usage |
|----------|---------|---------------|
| `get_resource_path(resource_type, *paths)` | Resolve resource path (custom > default) | `get_resource_path("templates", "1080x1920", "image_default.html")` |
| `list_resource_files(resource_type, subdir)` | List all resource files (merged from both locations) | `list_resource_files("workflows", "selfhost")` |
| `list_resource_dirs(resource_type)` | List subdirectories (merged) | `list_resource_dirs("templates")` |
| `resource_exists(resource_type, *paths)` | Check existence in either location | `resource_exists("bgm", "default.mp3")` |

These functions are used by `ComfyBaseService._scan_workflows()` to discover ComfyUI workflows and by template resolution logic to find HTML templates.

**Sources:** [pixelle_video/utils/os_util.py:312-475](), [pixelle_video/services/comfy_base_service.py:70-125]()

---

## Output Directory Organization

The `output/` directory uses a task-based organizational structure to isolate each video generation job.

### Task Directory Structure

```mermaid
graph TB
    OutputRoot["output/"]

    OutputRoot --> Task1["20251028_143052_ab3d/<br/>(Task Directory)"]
    OutputRoot --> Task2["20251028_144210_f2a1/<br/>(Task Directory)"]
    OutputRoot --> TaskN["..."]

    Task1 --> FinalVideo["final.mp4<br/>(Final Output)"]
    Task1 --> FramesDir["frames/<br/>(Intermediate Files)"]
    Task1 --> MetaJSON["metadata.json<br/>(Optional)"]

    FramesDir --> Frame01["01_audio.mp3<br/>01_image.png<br/>01_composed.png<br/>01_segment.mp4"]
    FramesDir --> Frame02["02_audio.mp3<br/>02_image.png<br/>02_composed.png<br/>02_segment.mp4"]
    FramesDir --> FrameNN["..."]
```

**Sources:** [pixelle_video/utils/os_util.py:201-236]()

### Task ID Format

Task IDs are generated using the `create_task_id()` function:

```
Format: {timestamp}_{random_hex}
Example: 20251028_143052_ab3d
         └─ 20251028_143052: YYYYMMDD_HHMMSS
         └─ ab3d: 4-digit hex (collision prevention)
```

Collision probability is less than 0.0001% (65,536 combinations per second).

**Sources:** [pixelle_video/utils/os_util.py:184-198]()

### Task Path Utilities

The `os_util.py` module provides task-specific path functions:

| Function | Purpose | Example Output |
|----------|---------|----------------|
| `create_task_output_dir(task_id)` | Create task directory structure | `(task_dir, task_id)` tuple |
| `get_task_path(task_id, *paths)` | Get path within task dir | `.../output/{task_id}/final.mp4` |
| `get_task_frame_path(task_id, idx, type)` | Get frame file path | `.../frames/01_audio.mp3` |
| `get_task_final_video_path(task_id)` | Get final video path | `.../output/{task_id}/final.mp4` |

**Sources:** [pixelle_video/utils/os_util.py:201-308]()

---

## Configuration Files

The project uses multiple configuration files for different aspects of the system. Configuration is managed through `ConfigManager` with Pydantic validation and supports environment variable overrides.

### Configuration File Hierarchy

```mermaid
graph TB
    ConfigFiles["Configuration Files"]

    ConfigFiles --> PyProject["pyproject.toml<br/>(Package Metadata)"]
    ConfigFiles --> UVLock["uv.lock<br/>(Dependency Lock)"]
    ConfigFiles --> ConfigYAML["config.yaml<br/>(Runtime Config)"]
    ConfigFiles --> GitIgnore[".gitignore<br/>(Git Exclusions)"]
    ConfigFiles --> EnvVars["Environment Variables<br/>(PIXELLE_VIDEO_ROOT)"]

    PyProject --> PkgName["Package Name: pixelle-video"]
    PyProject --> Version["Version: 0.1.15"]
    PyProject --> Dependencies["Dependencies List"]
    PyProject --> Scripts["CLI Entry Points"]

    ConfigYAML --> LLMConfig["LLM Configuration"]
    ConfigYAML --> TTSConfig["TTS Configuration"]
    ConfigYAML --> ComfyConfig["ComfyUI Configuration"]
    ConfigYAML --> VideoConfig["Video Settings"]

    EnvVars --> RootPath["Project Root Resolution"]
```

**Sources:** [pyproject.toml:1-58](), [pixelle_video/utils/os_util.py:27-44]()

### pyproject.toml Structure

The `pyproject.toml` file defines the package structure:

| Section | Purpose |
|---------|---------|
| `[project]` | Package metadata (name, version, description, authors) |
| `[project.dependencies]` | Runtime dependencies |
| `[project.optional-dependencies]` | Development dependencies (`dev`) |
| `[project.scripts]` | CLI entry points (`pixelle-video`, `pvideo`) |
| `[build-system]` | Build backend configuration (hatchling) |
| `[tool.ruff]` | Code linting configuration |
| `[tool.pytest.ini_options]` | Test runner configuration |

**Sources:** [pyproject.toml:1-58]()

### Key Dependencies

Core dependencies defined in `pyproject.toml`:

| Dependency | Version Constraint | Purpose |
|-----------|-------------------|---------|
| `fastmcp` | `>=2.0.0` | MCP protocol support |
| `pydantic` | `>=2.0.0` | Configuration validation and data models |
| `loguru` | `>=0.7.0` | Structured logging |
| `pyyaml` | `>=6.0.0` | YAML configuration parsing |
| `edge-tts` | `==7.2.7` | Local text-to-speech via Microsoft Edge |
| `ffmpeg-python` | `>=0.2.0` | Video processing wrapper for FFmpeg |
| `playwright` | `>=1.58.0` | HTML template rendering via Chromium (headless browser) |
| `streamlit` | `>=1.40.0` | Web UI framework |
| `openai` | `>=2.6.0` | OpenAI-compatible API client (supports multiple providers) |
| `fastapi` | `>=0.115.0` | REST API framework |
| `uvicorn[standard]` | `>=0.32.0` | ASGI server for FastAPI |
| `comfykit` | `>=0.1.12` | ComfyUI workflow execution library |
| `beautifulsoup4` | `>=4.14.2` | HTML parsing for template metadata |
| `httpx` | `>=0.28.1` | Async HTTP client |
| `pillow` | `>=10.0.0,<12` | Image processing |
| `certifi` | `>=2025.10.5` | SSL certificate bundle |
| `moviepy` | `==1.0.3` | Video editing functions |

**Sources:** [pyproject.toml:11-30]()

### Environment Variables

The system uses `PIXELLE_VIDEO_ROOT` to determine the project root:

```python
# In os_util.py
def get_pixelle_video_root_path() -> str:
    env_root = os.environ.get("PIXELLE_VIDEO_ROOT")
    if env_root and Path(env_root).exists():
        return str(Path(env_root).resolve())
    return str(Path.cwd())  # Fallback
```

This ensures reliable path resolution in development, Docker, and portable deployments.

**Sources:** [pixelle_video/utils/os_util.py:27-44]()

---

## Path Management System

The `os_util.py` module provides a comprehensive path management API for reliable cross-platform file access.

### Path Utility Function Map

```mermaid
graph TB
    PathUtils["Path Utilities<br/>(os_util.py)"]

    PathUtils --> RootPaths["Root-Relative Paths"]
    PathUtils --> ResourcePaths["Resource Paths"]
    PathUtils --> TaskPaths["Task Paths"]
    PathUtils --> FileOps["File Operations"]

    RootPaths --> GetRoot["get_pixelle_video_root_path()<br/>ensure_pixelle_video_root_path()"]
    RootPaths --> GetRootPath["get_root_path(*paths)"]
    RootPaths --> GetTempPath["get_temp_path(*paths)"]
    RootPaths --> GetDataPath["get_data_path(*paths)"]
    RootPaths --> GetOutputPath["get_output_path(*paths)"]

    ResourcePaths --> GetResourcePath["get_resource_path(type, *paths)"]
    ResourcePaths --> ListResourceFiles["list_resource_files(type, subdir)"]
    ResourcePaths --> ListResourceDirs["list_resource_dirs(type)"]
    ResourcePaths --> ResourceExists["resource_exists(type, *paths)"]

    TaskPaths --> CreateTaskID["create_task_id()"]
    TaskPaths --> CreateTaskDir["create_task_output_dir(task_id)"]
    TaskPaths --> GetTaskPath["get_task_path(task_id, *paths)"]
    TaskPaths --> GetFramePath["get_task_frame_path(task_id, idx, type)"]
    TaskPaths --> GetFinalPath["get_task_final_video_path(task_id)"]

    FileOps --> SaveBytes["save_bytes_to_file(data, path)"]
    FileOps --> EnsureDir["ensure_dir(path)"]
```

**Sources:** [pixelle_video/utils/os_util.py:1-476]()

### Path Function Categories

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Root Paths** | `get_root_path()`, `get_temp_path()`, `get_data_path()`, `get_output_path()` | Standard directory access |
| **Resource Paths** | `get_resource_path()`, `list_resource_files()`, `list_resource_dirs()`, `resource_exists()` | Resource file management with custom overrides |
| **Task Paths** | `create_task_id()`, `create_task_output_dir()`, `get_task_path()`, `get_task_frame_path()`, `get_task_final_video_path()` | Task-isolated output management |
| **File Operations** | `save_bytes_to_file()`, `ensure_dir()` | Low-level file operations |

**Sources:** [pixelle_video/utils/os_util.py:62-308]()

---

## Documentation Structure

The documentation uses MkDocs with Material theme for rich formatting and navigation.

### Documentation File Organization

```
docs/                    # Documentation source
├── index.md            # Homepage
├── getting-started/    # Getting Started section
├── architecture/       # Architecture section
├── components/         # Components section
├── deployment/         # Deployment section
├── reference/          # API reference
└── assets/             # Images, diagrams

mkdocs.yml              # MkDocs configuration
requirements-docs.txt   # Documentation dependencies
.github/workflows/docs.yml  # Auto-deploy workflow
```

**Sources:** [.github/workflows/docs.yml:1-45](), [requirements-docs.txt:1-7]()

### Documentation Dependencies

The documentation build requires:

- `mkdocs-material>=9.6.0` - Material theme
- `mkdocs-git-revision-date-localized-plugin>=1.5.0` - Git revision dates
- `mkdocs-static-i18n>=1.2.0` - Internationalization support

**Sources:** [requirements-docs.txt:4-6]()

### Documentation Deployment

Documentation is automatically deployed to GitHub Pages via GitHub Actions:

```yaml
# Trigger on docs changes or manual dispatch
on:
  push:
    branches: [main]
    paths: ['docs/**', 'mkdocs.yml', '.github/workflows/docs.yml']
  workflow_dispatch:
```

**Sources:** [.github/workflows/docs.yml:3-11]()

---

## Temporary Files Management

The `temp/` directory stores transient files during video generation. These files are automatically cleaned up.

### Temporary File Usage Patterns

| Phase | Files Created | Cleanup Strategy |
|-------|---------------|------------------|
| Audio Generation | `*.mp3` files | Kept for debugging, manual cleanup |
| Image Generation | `*.png` files | Kept for debugging, manual cleanup |
| Frame Composition | Composed frames | Moved to task `frames/` directory |
| Video Concatenation | File lists | Deleted immediately after use |

The entire `temp/` directory is gitignored and can be safely deleted at any time.

**Sources:** [.gitignore:60-63]()

---

## Gitignore Configuration

The `.gitignore` file defines what should not be tracked in version control.

### Gitignored Categories

| Category | Patterns | Reason |
|----------|----------|--------|
| **Python Build** | `__pycache__/`, `*.pyc`, `build/`, `dist/`, `*.egg-info/` | Generated during development |
| **Virtual Environments** | `venv/`, `env/`, `.venv/` | Developer-specific |
| **IDEs** | `.vscode/`, `.idea/`, `*.swp` | Editor-specific |
| **Configuration** | `config.yaml`, `.env` | Contains sensitive data |
| **User Data** | `data/`, `output/` | User-generated content |
| **Temporary** | `temp/`, `tmp/`, `.cache/` | Transient files |
| **Documentation Build** | `site/` | MkDocs output |

**Sources:** [.gitignore:1-76]()

---

## Import Path Examples

For developers working with the codebase, here are common import patterns:

### Service Layer Imports

```python
from pixelle_video.services.video import VideoService
from pixelle_video.services.llm import LLMService
from pixelle_video.services.tts_service import TTSService
from pixelle_video.services.frame_processor import FrameProcessor
```

### Model Imports

```python
from pixelle_video.models.storyboard import Storyboard, StoryboardFrame
from pixelle_video.models.config import ConfigManager
from pixelle_video.models.progress import ProgressEvent
from pixelle_video.models.result import VideoGenerationResult
```

### Pipeline Imports

```python
from pixelle_video.pipelines.standard import StandardPipeline
from pixelle_video.pipelines.custom import CustomPipeline
```

### Utility Imports

```python
from pixelle_video.utils.os_util import (
    get_root_path,
    get_resource_path,
    create_task_output_dir,
    get_task_frame_path
)
from pixelle_video.utils.template_util import (
    resolve_template_path,
    parse_template_size,
    get_template_type
)
```

### Core Facade Import

```python
from pixelle_video.service import PixelleVideoCore

# Initialize core service
core = PixelleVideoCore()
```

**Sources:** [pixelle_video/services/video.py:33-40](), [pixelle_video/utils/os_util.py:20-24](), [pixelle_video/__init__.py:46]()

---

# Page: Creating Custom Pipelines

# Creating Custom Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/__init__.py](pixelle_video/__init__.py)
- [pixelle_video/pipelines/__init__.py](pixelle_video/pipelines/__init__.py)
- [pixelle_video/pipelines/base.py](pixelle_video/pipelines/base.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/linear.py](pixelle_video/pipelines/linear.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/prompts/video_generation.py](pixelle_video/prompts/video_generation.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/utils/__init__.py](pixelle_video/utils/__init__.py)
- [pixelle_video/utils/content_generators.py](pixelle_video/utils/content_generators.py)
- [web/components/faq.py](web/components/faq.py)
- [web/pipelines/base.py](web/pipelines/base.py)
- [web/pipelines/standard.py](web/pipelines/standard.py)

</details>



This document explains how to create custom video generation pipelines by extending the `LinearVideoPipeline` base class. Custom pipelines enable specialized video generation workflows beyond the built-in `StandardPipeline` and `AssetBasedPipeline`.

**Scope**: This page covers pipeline architecture, lifecycle methods, and implementation patterns. For template customization, see [Creating Custom Templates](#7.3). For ComfyUI workflow integration, see [Creating Custom ComfyUI Workflows](#7.4).

---

## Pipeline Architecture

Pixelle-Video uses the **Template Method Pattern** to structure video generation pipelines. All pipelines inherit from `LinearVideoPipeline`, which defines an 8-step lifecycle that subclasses can override.

### Pipeline System Overview

```mermaid
graph TB
    subgraph "PixelleVideoCore Service Layer"
        Core["PixelleVideoCore<br/>pixelle_video/service.py"]
        Registry["Pipeline Registry<br/>self.pipelines = {}"]
    end
    
    subgraph "Pipeline Base Class"
        BasePipeline["BasePipeline<br/>pixelle_video/pipelines/base.py"]
        LinearBase["LinearVideoPipeline<br/>pixelle_video/pipelines/linear.py<br/>Template Method Pattern"]
        Context["PipelineContext<br/>Carries state through lifecycle"]
    end
    
    subgraph "Built-in Pipelines"
        Standard["StandardPipeline<br/>pixelle_video/pipelines/standard.py<br/>Topic/Script → Video"]
        AssetBased["AssetBasedPipeline<br/>pixelle_video/pipelines/asset_based.py<br/>User Assets → Video"]
        Custom["CustomPipeline<br/>pixelle_video/pipelines/custom.py<br/>Advanced workflows"]
    end
    
    subgraph "8-Step Lifecycle"
        Step1["1. setup_environment()<br/>Create task directory"]
        Step2["2. generate_content()<br/>Generate/process script"]
        Step3["3. determine_title()<br/>Set video title"]
        Step4["4. plan_visuals()<br/>Generate prompts"]
        Step5["5. initialize_storyboard()<br/>Create Storyboard object"]
        Step6["6. produce_assets()<br/>Generate audio/media/frames"]
        Step7["7. post_production()<br/>Concatenate & add BGM"]
        Step8["8. finalize()<br/>Return result"]
    end
    
    Core --> Registry
    Registry --> Standard
    Registry --> AssetBased
    Registry --> Custom
    
    BasePipeline <|-- LinearBase : extends
    LinearBase <|-- Standard : extends
    LinearBase <|-- AssetBased : extends
    BasePipeline <|-- Custom : extends
    
    LinearBase --> Context
    LinearBase --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Step8
```
Sources: [pixelle_video/service.py:98-209](), [pixelle_video/pipelines/standard.py:57-76](), [pixelle_video/pipelines/asset_based.py:67-155](), [pixelle_video/pipelines/base.py:28-52](), [pixelle_video/pipelines/linear.py:29-40]()

---

## LinearVideoPipeline Base Class

The `LinearVideoPipeline` class provides the foundation for all video generation pipelines. It defines the execution flow and provides utility methods for progress reporting.

### Key Components

| Component | Description | Location |
|-----------|-------------|----------|
| **BasePipeline** | Abstract base class defining the `__call__` method and `_report_progress` utility. | [pixelle_video/pipelines/base.py:28-117]() |
| **Lifecycle Methods** | 8 abstract methods that define the pipeline stages | Must be implemented by subclasses |
| **PipelineContext** | State container that flows through all lifecycle methods | Created by `__call__()` method |
| **Progress Reporting** | `_report_progress()` helper for user feedback | Provided by base class |
| **Exception Handling** | `handle_exception()` for error management | Can be overridden |

### Base Class Structure

```mermaid
classDiagram
    class BasePipeline {
        +core: PixelleVideoCore
        +llm: LLMService
        +tts: TTSService
        +media: MediaService
        +__init__(pixelle_video_core)
        +__call__(text, progress_callback, **kwargs) VideoGenerationResult
        #_report_progress(callback, event_type, progress, **kwargs)
    }

    class LinearVideoPipeline {
        +__call__(text, progress_callback, **kwargs) PipelineContext
        +setup_environment(ctx)
        +generate_content(ctx)
        +determine_title(ctx)
        +plan_visuals(ctx)
        +initialize_storyboard(ctx)
        +produce_assets(ctx)
        +post_production(ctx)
        +finalize(ctx) VideoGenerationResult
        +handle_exception(ctx, exception)
    }
    
    class PipelineContext {
        +input_text: str
        +params: dict
        +progress_callback: callable
        +task_id: str
        +task_dir: Path
        +title: str
        +narrations: List[str]
        +image_prompts: List[str]
        +config: StoryboardConfig
        +storyboard: Storyboard
        +final_video_path: str
        +result: VideoGenerationResult
    }
    
    class StandardPipeline {
        +setup_environment(ctx)
        +generate_content(ctx)
        +determine_title(ctx)
        +plan_visuals(ctx)
        +initialize_storyboard(ctx)
        +produce_assets(ctx)
        +post_production(ctx)
        +finalize(ctx)
    }
    
    class AssetBasedPipeline {
        +asset_index: dict
        +setup_environment(ctx)
        +generate_content(ctx)
        +plan_visuals(ctx)
        +initialize_storyboard(ctx)
        +produce_assets(ctx)
        +post_production(ctx)
    }

    class CustomPipeline {
        +__call__(text, custom_param_example, tts_inference_mode, voice_id, tts_voice, tts_workflow, tts_speed, ref_audio, media_workflow, frame_template, video_fps, output_path, bgm_path, bgm_volume, progress_callback) VideoGenerationResult
    }
    
    BasePipeline <|-- LinearVideoPipeline : extends
    LinearVideoPipeline --> PipelineContext : creates and passes
    LinearVideoPipeline <|-- StandardPipeline : extends
    LinearVideoPipeline <|-- AssetBasedPipeline : extends
    BasePipeline <|-- CustomPipeline : extends
```
Sources: [pixelle_video/pipelines/standard.py:57-76](), [pixelle_video/pipelines/asset_based.py:67-83](), [pixelle_video/pipelines/base.py:28-117](), [pixelle_video/pipelines/linear.py:29-40](), [pixelle_video/pipelines/custom.py:39-129]()

---

## Lifecycle Methods

Each lifecycle method serves a specific purpose in the video generation workflow. All methods receive a `PipelineContext` object and should update it with their results.

### 1. setup_environment(ctx)

**Purpose**: Initialize the execution environment and create the task directory.

**Responsibilities**:
- Generate unique `task_id`
- Create isolated task directory in `output/{task_id}/`
- Set `ctx.task_dir` and `ctx.final_video_path`
- Log initialization information

**StandardPipeline Implementation**:
```python
# Creates task directory and sets output path
task_dir, task_id = create_task_output_dir()
ctx.task_id = task_id
ctx.task_dir = task_dir
ctx.final_video_path = get_task_final_video_path(task_id)
```
Sources: [pixelle_video/pipelines/standard.py:80-106](), [pixelle_video/pipelines/asset_based.py:161-276]()

---

### 2. generate_content(ctx)

**Purpose**: Generate or process the video script/narrations.

**Responsibilities**:
- Parse input text based on mode/pipeline type
- Generate narrations using LLM (topic mode)
- Split existing script into segments (fixed mode)
- Store narrations in `ctx.narrations`

**StandardPipeline Implementation**:
```python
if mode == "generate":
    # AI generates narrations from topic
    ctx.narrations = await generate_narrations_from_topic(
        self.llm, topic=text, n_scenes=n_scenes
    )
else:  # fixed mode
    # Split user-provided script
    ctx.narrations = await split_narration_script(text, split_mode)
```
Sources: [pixelle_video/pipelines/standard.py:108-131](), [pixelle_video/pipelines/asset_based.py:299-389]()

---

### 3. determine_title(ctx)

**Purpose**: Set or generate the video title.

**Responsibilities**:
- Use user-provided title if available
- Generate title using LLM if not provided
- Store title in `ctx.title`

**StandardPipeline Implementation**:
```python
if title:
    ctx.title = title  # User-specified
else:
    # Auto-generate or use LLM
    ctx.title = await generate_title(self.llm, text, strategy="auto")
```
Sources: [pixelle_video/pipelines/standard.py:133-154](), [pixelle_video/pipelines/asset_based.py:278-297]()

---

### 4. plan_visuals(ctx)

**Purpose**: Generate visual prompts or plan media requirements.

**Responsibilities**:
- Detect template type (static/image/video)
- Generate image/video prompts for each narration (if required)
- Store prompts in `ctx.image_prompts`
- Skip prompt generation for static templates (optimization)

**StandardPipeline Template Type Detection**:
```python
template_type = get_template_type(template_name)

if template_type in ["image", "video"]:
    # Generate prompts with LLM
    ctx.image_prompts = await generate_image_prompts(
        self.llm, narrations=ctx.narrations
    )
else:  # static
    # Skip prompt generation entirely
    ctx.image_prompts = [None] * len(ctx.narrations)
```
Sources: [pixelle_video/pipelines/standard.py:156-229](), [pixelle_video/pipelines/asset_based.py:391-426]()

---

### 5. initialize_storyboard(ctx)

**Purpose**: Create the `Storyboard` and `StoryboardFrame` objects.

**Responsibilities**:
- Create `StoryboardConfig` with all generation parameters
- Create `Storyboard` object with title and config
- Create `StoryboardFrame` for each narration
- Set frame properties (narration, image_prompt, index)

**Data Structure**:
```python
ctx.config = StoryboardConfig(
    task_id=ctx.task_id,
    n_storyboard=len(ctx.narrations),
    voice_id=voice_id,
    tts_workflow=tts_workflow,
    frame_template=frame_template,
    # ... other parameters
)

ctx.storyboard = Storyboard(
    title=ctx.title,
    config=ctx.config,
    frames=[],  # Populated below
    created_at=datetime.now()
)

# Create frames
for i, (narration, prompt) in enumerate(zip(ctx.narrations, ctx.image_prompts)):
    frame = StoryboardFrame(
        index=i,
        narration=narration,
        image_prompt=prompt,
        created_at=datetime.now()
    )
    ctx.storyboard.frames.append(frame)
```
Sources: [pixelle_video/pipelines/standard.py:231-293](), [pixelle_video/pipelines/asset_based.py:428-532]()

---

### 6. produce_assets(ctx)

**Purpose**: Generate all audio, media, and video segments (core processing).

**Responsibilities**:
- For each frame in storyboard:
  - Generate TTS audio
  - Generate image/video (if required)
  - Render HTML template to image
  - Compose final video segment
- Update frame with paths and duration
- Update `storyboard.total_duration`

**StandardPipeline Frame Processing**:
```python
for i, frame in enumerate(storyboard.frames):
    # Process frame using FrameProcessor
    processed_frame = await self.core.frame_processor(
        frame=frame,
        storyboard=storyboard,
        config=config,
        total_frames=len(storyboard.frames),
        progress_callback=frame_progress_callback
    )
    storyboard.total_duration += processed_frame.duration
```

**Parallel Processing Support**:
```python
# StandardPipeline supports parallel execution for RunningHub workflows
if is_runninghub and RUNNING_HUB_PARALLEL_LIMIT > 1:
    semaphore = asyncio.Semaphore(RUNNING_HUB_PARALLEL_LIMIT)
    tasks = [process_frame_with_semaphore(i, frame) 
             for i, frame in enumerate(storyboard.frames)]
    results = await asyncio.gather(*tasks)
```
Sources: [pixelle_video/pipelines/standard.py:295-404](), [pixelle_video/pipelines/asset_based.py:534-713]()

---

### 7. post_production(ctx)

**Purpose**: Concatenate video segments and add background music.

**Responsibilities**:
- Concatenate all frame video segments
- Add BGM if specified (with volume control and looping)
- Save final video to `ctx.final_video_path`
- Copy to user-specified output path if provided
- Set `storyboard.completed_at`

**Implementation**:
```python
segment_paths = [frame.video_segment_path for frame in storyboard.frames]

video_service = VideoService()
final_video_path = video_service.concat_videos(
    videos=segment_paths,
    output=ctx.final_video_path,
    bgm_path=ctx.params.get("bgm_path"),
    bgm_volume=ctx.params.get("bgm_volume", 0.2),
    bgm_mode=ctx.params.get("bgm_mode", "loop")
)

storyboard.final_video_path = final_video_path
storyboard.completed_at = datetime.now()
```
Sources: [pixelle_video/pipelines/standard.py:406-435](), [pixelle_video/pipelines/asset_based.py:715-792]()

---

### 8. finalize(ctx)

**Purpose**: Create result object and persist metadata.

**Responsibilities**:
- Create `VideoGenerationResult` object
- Calculate file size and duration
- Persist task metadata to `output/{task_id}/metadata.json`
- Persist storyboard to `output/{task_id}/storyboard.json`
- Report 100% progress
- Return result

**Implementation**:
```python
video_path_obj = Path(ctx.final_video_path)
file_size = video_path_obj.stat().st_size

result = VideoGenerationResult(
    video_path=ctx.final_video_path,
    storyboard=ctx.storyboard,
    duration=ctx.storyboard.total_duration,
    file_size=file_size
)

# Persist metadata
await self._persist_task_data(ctx)

return result
```
Sources: [pixelle_video/pipelines/standard.py:437-461](), [pixelle_video/pipelines/asset_based.py:794-846]()

---

## PipelineContext Object

The `PipelineContext` object carries state through all lifecycle methods. Each method reads from and writes to this context.

### Context Flow Diagram

```mermaid
graph LR
    subgraph "Input"
        In["__call__()<br/>text='topic'<br/>params={}"]
    end
    
    subgraph "Context Initialization"
        Ctx["PipelineContext<br/>input_text<br/>params<br/>progress_callback"]
    end
    
    subgraph "Lifecycle Stages"
        S1["setup_environment<br/>→ task_id<br/>→ task_dir<br/>→ final_video_path"]
        S2["generate_content<br/>→ narrations"]
        S3["determine_title<br/>→ title"]
        S4["plan_visuals<br/>→ image_prompts"]
        S5["initialize_storyboard<br/>→ config<br/>→ storyboard"]
        S6["produce_assets<br/>→ storyboard.frames<br/>→ total_duration"]
        S7["post_production<br/>→ final_video_path<br/>→ completed_at"]
        S8["finalize<br/>→ result"]
    end
    
    subgraph "Output"
        Out["VideoGenerationResult<br/>video_path<br/>storyboard<br/>duration<br/>file_size"]
    end
    
    In --> Ctx
    Ctx --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> S7
    S7 --> S8
    S8 --> Out
```

### Context Attributes

| Attribute | Type | Set By | Used By | Description |
|-----------|------|--------|---------|-------------|
| `input_text` | `str` | `__call__()` | All methods | Original input text |
| `params` | `dict` | `__call__()` | All methods | Generation parameters |
| `progress_callback` | `callable` | `__call__()` | All methods | Progress reporting function |
| `task_id` | `str` | `setup_environment` | All methods | Unique task identifier |
| `task_dir` | `Path` | `setup_environment` | All methods | Task output directory |
| `title` | `str` | `determine_title` | `initialize_storyboard`, `finalize` | Video title |
| `narrations` | `List[str]` | `generate_content` | `plan_visuals`, `initialize_storyboard` | Frame narrations |
| `image_prompts` | `List[str]` | `plan_visuals` | `initialize_storyboard` | Media generation prompts |
| `config` | `StoryboardConfig` | `initialize_storyboard` | `produce_assets` | Generation configuration |
| `storyboard` | `Storyboard` | `initialize_storyboard` | `produce_assets`, `post_production`, `finalize` | Complete storyboard |
| `final_video_path` | `str` | `setup_environment`, `post_production` | `finalize` | Final video path |
| `result` | `VideoGenerationResult` | `finalize` | Return value | Generation result |
Sources: [pixelle_video/pipelines/standard.py:80-461](), [pixelle_video/pipelines/asset_based.py:96-846]()

---

## Creating a Custom Pipeline

Follow these steps to implement a custom video generation pipeline.

### Step 1: Create Pipeline File

Create a new file in `pixelle_video/pipelines/` for your custom pipeline:

```
pixelle_video/pipelines/your_pipeline.py
```

### Step 2: Define Pipeline Class

```python
from pixelle_video.pipelines.linear import LinearVideoPipeline, PipelineContext
from pixelle_video.models.storyboard import VideoGenerationResult

class YourCustomPipeline(LinearVideoPipeline):
    """
    Custom pipeline for [describe your use case]
    
    Workflow:
    1. [Step 1 description]
    2. [Step 2 description]
    ...
    """
    
    def __init__(self, core):
        super().__init__(core)
        # Initialize custom attributes
        self.custom_state = {}
```

### Step 3: Implement Lifecycle Methods

Override the methods you need to customize. You can call `super()` to use the base implementation, or provide completely custom logic.

#### Minimal Implementation Example

```python
async def setup_environment(self, ctx: PipelineContext):
    """Custom initialization"""
    # Standard task directory creation
    from pixelle_video.utils.os_util import create_task_output_dir, get_task_final_video_path
    
    task_dir, task_id = create_task_output_dir()
    ctx.task_id = task_id
    ctx.task_dir = task_dir
    ctx.final_video_path = get_task_final_video_path(task_id)
    
    # Your custom initialization
    self.custom_state = {"your_data": "here"}

async def generate_content(self, ctx: PipelineContext):
    """Custom content generation"""
    # Your custom logic to populate ctx.narrations
    ctx.narrations = ["Scene 1", "Scene 2", "Scene 3"]

async def determine_title(self, ctx: PipelineContext):
    """Custom title logic"""
    ctx.title = "Generated Title"

async def plan_visuals(self, ctx: PipelineContext):
    """Custom visual planning"""
    # Generate prompts or set to None for static templates
    ctx.image_prompts = [f"prompt for {n}" for n in ctx.narrations]

async def initialize_storyboard(self, ctx: PipelineContext):
    """Create storyboard structure"""
    from pixelle_video.models.storyboard import Storyboard, StoryboardFrame, StoryboardConfig
    from datetime import datetime
    
    ctx.config = StoryboardConfig(
        task_id=ctx.task_id,
        n_storyboard=len(ctx.narrations),
        voice_id=ctx.params.get("voice_id", "zh-CN-YunjianNeural"),
        frame_template=ctx.params.get("frame_template", "1080x1920/image_default.html")
    )
    
    ctx.storyboard = Storyboard(
        title=ctx.title,
        config=ctx.config,
        created_at=datetime.now()
    )
    
    for i, (narration, prompt) in enumerate(zip(ctx.narrations, ctx.image_prompts)):
        frame = StoryboardFrame(
            index=i,
            narration=narration,
            image_prompt=prompt,
            created_at=datetime.now()
        )
        ctx.storyboard.frames.append(frame)

async def produce_assets(self, ctx: PipelineContext):
    """Generate frame assets"""
    # Use FrameProcessor for standard frame generation
    for i, frame in enumerate(ctx.storyboard.frames):
        processed_frame = await self.core.frame_processor(
            frame=frame,
            storyboard=ctx.storyboard,
            config=ctx.config,
            total_frames=len(ctx.storyboard.frames)
        )
        ctx.storyboard.total_duration += processed_frame.duration

async def post_production(self, ctx: PipelineContext):
    """Concatenate and finalize"""
    from pixelle_video.services.video import VideoService
    
    segment_paths = [f.video_segment_path for f in ctx.storyboard.frames]
    video_service = VideoService()
    
    final_path = video_service.concat_videos(
        videos=segment_paths,
        output=ctx.final_video_path,
        bgm_path=ctx.params.get("bgm_path"),
        bgm_volume=ctx.params.get("bgm_volume", 0.2)
    )
    
    ctx.storyboard.final_video_path = final_path

async def finalize(self, ctx: PipelineContext) -> VideoGenerationResult:
    """Create result object"""
    from pathlib import Path
    
    video_path_obj = Path(ctx.final_video_path)
    
    result = VideoGenerationResult(
        video_path=ctx.final_video_path,
        storyboard=ctx.storyboard,
        duration=ctx.storyboard.total_duration,
        file_size=video_path_obj.stat().st_size
    )
    
    self._report_progress(ctx.progress_callback, "completed", 1.0)
    return result
```

### Step 4: Implement Custom __call__ Method (Optional)

If your pipeline has specialized input parameters, override `__call__()`. Note that `CustomPipeline` in the codebase directly inherits from `BasePipeline` and implements its own `__call__` method, bypassing `LinearVideoPipeline`'s structured flow. This is an option for highly specialized pipelines that don't fit the linear 8-step model.

```python
async def __call__(
    self,
    text: str,
    custom_param: str = "default",
    another_param: int = 10,
    progress_callback: Optional[Callable] = None,
    **kwargs
) -> VideoGenerationResult:
    """
    Execute custom pipeline
    
    Args:
        text: Input text
        custom_param: Your custom parameter
        another_param: Another custom parameter
        progress_callback: Progress callback function
        **kwargs: Additional parameters
    
    Returns:
        VideoGenerationResult
    """
    # Create context with your parameters
    ctx = PipelineContext(
        input_text=text,
        params={
            "custom_param": custom_param,
            "another_param": another_param,
            **kwargs
        },
        progress_callback=progress_callback
    )
    
    try:
        # Execute lifecycle
        await self.setup_environment(ctx)
        await self.generate_content(ctx)
        await self.determine_title(ctx)
        await self.plan_visuals(ctx)
        await self.initialize_storyboard(ctx)
        await self.produce_assets(ctx)
        await self.post_production(ctx)
        return await self.finalize(ctx)
    except Exception as e:
        await self.handle_exception(ctx, e)
        raise
```
Sources: [pixelle_video/pipelines/standard.py:57-516](), [pixelle_video/pipelines/asset_based.py:67-846](), [pixelle_video/pipelines/custom.py:81-129]()

---

## Pipeline Registration

After creating your pipeline, register it in `PixelleVideoCore` to make it accessible.

### Registration Process

```mermaid
graph TB
    subgraph "1. Import Pipeline"
        Import["from pixelle_video.pipelines.your_pipeline import YourCustomPipeline"]
    end
    
    subgraph "2. Register in PixelleVideoCore.initialize()"
        Register["self.pipelines = {<br/>  'standard': StandardPipeline(self),<br/>  'asset_based': AssetBasedPipeline(self),<br/>  'custom': CustomPipeline(self),<br/>  'your_pipeline': YourCustomPipeline(self)<br/>}"]
    end
    
    subgraph "3. Access via Core"
        Access["pixelle_video.generate_video(<br/>  text='input',<br/>  pipeline='your_pipeline'<br/>)"]
    end
    
    Import --> Register
    Register --> Access
```

### Modify service.py

Edit [pixelle_video/service.py:198-209]():

```python
# Add import at top of file
from pixelle_video.pipelines.your_pipeline import YourCustomPipeline # Assuming your_pipeline.py exists

# In PixelleVideoCore.initialize() method
async def initialize(self):
    # ... existing code ...
    
    # 2. Register video generation pipelines
    self.pipelines = {
        "standard": StandardPipeline(self),
        "custom": CustomPipeline(self),
        "asset_based": AssetBasedPipeline(self),
        "your_pipeline": YourCustomPipeline(self),  # Add your pipeline
    }
    logger.info(f"📹 Registered pipelines: {', '.join(self.pipelines.keys())}")
```

### Usage

```python
from pixelle_video import pixelle_video

await pixelle_video.initialize()

# Use your custom pipeline
result = await pixelle_video.generate_video(
    text="Your input text",
    pipeline="your_pipeline",  # Select your pipeline
    custom_param="value",
    another_param=42
)

print(f"Video generated: {result.video_path}")
```
Sources: [pixelle_video/service.py:98-209](), [pixelle_video/service.py:243-289](), [pixelle_video/__init__.py:35-44]()

---

## Advanced Patterns

### Pattern 1: Conditional Media Generation

Skip expensive media generation based on template type:

```python
async def plan_visuals(self, ctx: PipelineContext):
    """Skip media generation for static templates"""
    from pixelle_video.utils.template_util import get_template_type
    
    template_name = Path(ctx.params.get("frame_template", "")).name
    template_type = get_template_type(template_name)
    
    if template_type == "static":
        # No media generation needed
        ctx.image_prompts = [None] * len(ctx.narrations)
        logger.info("Static template - skipping media generation")
    else:
        # Generate prompts for image/video templates
        ctx.image_prompts = await self._generate_prompts(ctx)
```
Sources: [pixelle_video/pipelines/standard.py:156-229]()

---

### Pattern 2: Parallel Frame Processing

Process frames in parallel for RunningHub workflows:

```python
async def produce_assets(self, ctx: PipelineContext):
    """Process frames in parallel"""
    import asyncio
    
    # Check if using cloud workflows
    is_runninghub = ctx.config.media_workflow.startswith("runninghub/")
    
    if is_runninghub:
        semaphore = asyncio.Semaphore(3)  # Max 3 concurrent
        
        async def process_with_limit(frame):
            async with semaphore:
                return await self.core.frame_processor(frame, ...)
        
        tasks = [process_with_limit(f) for f in ctx.storyboard.frames]
        results = await asyncio.gather(*tasks)
    else:
        # Serial processing for local workflows
        for frame in ctx.storyboard.frames:
            await self.core.frame_processor(frame, ...)
```
Sources: [pixelle_video/pipelines/standard.py:295-363]()

---

### Pattern 3: Structured LLM Output

Use Pydantic models for structured LLM responses:

```python
from pydantic import BaseModel, Field
from typing import List

class SceneDescription(BaseModel):
    scene_number: int
    narration: str
    visual_description: str
    duration: int

class VideoScript(BaseModel):
    scenes: List[SceneDescription]

async def generate_content(self, ctx: PipelineContext):
    """Generate structured script with LLM"""
    prompt = f"Create a video script about: {ctx.input_text}"
    
    # LLM returns structured output
    script: VideoScript = await self.core.llm(
        prompt=prompt,
        response_type=VideoScript,
        temperature=0.8
    )
    
    # Extract narrations
    ctx.narrations = [s.narration for s in script.scenes]
    ctx.custom_data = script  # Store full script for later use
```
Sources: [pixelle_video/pipelines/asset_based.py:52-65](), [pixelle_video/pipelines/asset_based.py:299-349]()

---

### Pattern 4: Custom Progress Events

Report detailed progress to users:

```python
async def produce_assets(self, ctx: PipelineContext):
    """Report detailed progress during frame processing"""
    total_frames = len(ctx.storyboard.frames)
    
    for i, frame in enumerate(ctx.storyboard.frames):
        # Report frame start
        self._report_progress(
            ctx.progress_callback,
            "processing_frame",
            progress=0.3 + (i / total_frames) * 0.5,
            frame_current=i+1,
            frame_total=total_frames
        )
        
        # Process frame...
        
        # Report completion
        logger.info(f"✅ Frame {i+1}/{total_frames} completed")
```
Sources: [pixelle_video/pipelines/standard.py:333-341](), [pixelle_video/pipelines/standard.py:387-394]()

---

### Pattern 5: Asset Pre-Analysis

Analyze user-provided assets before generation:

```python
async def setup_environment(self, ctx: PipelineContext):
    """Analyze uploaded assets"""
    from pathlib import Path
    
    # Standard setup
    task_dir, task_id = create_task_output_dir()
    ctx.task_id = task_id
    ctx.task_dir = task_dir
    
    # Analyze assets
    assets = ctx.params.get("assets", [])
    ctx.asset_metadata = {}
    
    for asset_path in assets:
        if Path(asset_path).suffix in ['.jpg', '.png', '.jpeg']:
            # Analyze image
            description = await self.core.image_analysis(
                asset_path,
                source="runninghub"
            )
            ctx.asset_metadata[asset_path] = {
                "type": "image",
                "description": description
            }
        elif Path(asset_path).suffix in ['.mp4', '.mov', '.avi']:
            # Analyze video
            description = await self.core.video_analysis(
                asset_path,
                source="runninghub"
            )
            ctx.asset_metadata[asset_path] = {
                "type": "video",
                "description": description
            }
```
Sources: [pixelle_video/pipelines/asset_based.py:161-276]()

---

## Testing Your Pipeline

### Basic Test

```python
import asyncio
from pixelle_video import pixelle_video

async def test_custom_pipeline():
    await pixelle_video.initialize()
    
    result = await pixelle_video.generate_video(
        text="Test input",
        pipeline="your_pipeline",
        custom_param="test_value"
    )
    
    print(f"✅ Video generated: {result.video_path}")
    print(f"   Duration: {result.duration:.2f}s")
    print(f"   Frames: {len(result.storyboard.frames)}")
    
    await pixelle_video.cleanup()

if __name__ == "__main__":
    asyncio.run(test_custom_pipeline())
```

### Progress Monitoring Test

```python
from pixelle_video.models.progress import ProgressEvent

def progress_callback(event: ProgressEvent):
    print(f"[{event.progress*100:.1f}%] {event.event_type}")
    if event.frame_current:
        print(f"  Frame {event.frame_current}/{event.frame_total}")

result = await pixelle_video.generate_video(
    text="Test input",
    pipeline="your_pipeline",
    progress_callback=progress_callback
)
```
Sources: [pixelle_video/pipelines/standard.py:333-401](), [pixelle_video/models/progress.py:1-50]()

---

## Common Customization Scenarios

| Scenario | Methods to Override | Key Techniques |
|----------|---------------------|----------------|
| **Custom script format** | `generate_content()` | Parse custom format, populate `ctx.narrations` |
| **Different LLM prompts** | `plan_visuals()` | Use custom prompt templates, structured output |
| **Asset-based generation** | `setup_environment()`, `generate_content()`, `plan_visuals()` | Analyze assets, match to scenes |
| **Custom template logic** | `initialize_storyboard()`, `produce_assets()` | Set template parameters, custom rendering |
| **Multi-stage processing** | `produce_assets()` | Break into sub-steps, report progress |
| **External API integration** | Any method | Call external services, handle responses |
| **Custom output formats** | `post_production()`, `finalize()` | Generate multiple outputs, custom metadata |
Sources: [pixelle_video/pipelines/standard.py:57-516](), [pixelle_video/pipelines/asset_based.py:67-846]()

---

## Summary

**Key Takeaways**:

1.  **Inherit from `LinearVideoPipeline`** - Template Method Pattern provides structure. For highly custom workflows, you can directly inherit from `BasePipeline` and implement your own `__call__` method, as seen in `CustomPipeline`.
2.  **Override lifecycle methods** - Only customize what you need.
3.  **Use `PipelineContext`** - State flows through all methods.
4.  **Register in `PixelleVideoCore`** - Make pipeline accessible system-wide.
5.  **Report progress** - Use `_report_progress()` for user feedback.
6.  **Leverage services** - Access `self.core.llm`, `self.core.tts`, `self.core.media`, etc.
7.  **Handle errors gracefully** - Override `handle_exception()` for custom error handling.

**Next Steps**:
- For template customization: see [Creating Custom Templates](#7.3)
- For workflow integration: see [Creating Custom ComfyUI Workflows](#7.4)
- For service integration: see [Service Integration](#7.5)
Sources: [pixelle_video/pipelines/standard.py:1-516](), [pixelle_video/pipelines/asset_based.py:1-846](), [pixelle_video/service.py:41-301](), [pixelle_video/pipelines/custom.py:39-129]()

---

# Page: Creating Custom Templates

# Creating Custom Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user-guide/templates.md](docs/en/user-guide/templates.md)
- [docs/images/1080x1920/image_simple_line_drawing.jpg](docs/images/1080x1920/image_simple_line_drawing.jpg)
- [docs/images/1080x1920/image_simple_line_drawing_en.jpg](docs/images/1080x1920/image_simple_line_drawing_en.jpg)
- [docs/zh/user-guide/templates.md](docs/zh/user-guide/templates.md)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pyproject.toml](pyproject.toml)
- [templates/1080x1920/image_excerpt.html](templates/1080x1920/image_excerpt.html)
- [templates/1080x1920/image_health_preservation.html](templates/1080x1920/image_health_preservation.html)
- [templates/1080x1920/image_life_insights_light.html](templates/1080x1920/image_life_insights_light.html)
- [templates/1080x1920/image_satirical_cartoon.html](templates/1080x1920/image_satirical_cartoon.html)
- [templates/1080x1920/image_simple_line_drawing.html](templates/1080x1920/image_simple_line_drawing.html)
- [templates/1920x1080/image_book.html](templates/1920x1080/image_book.html)
- [uv.lock](uv.lock)

</details>



This document provides a technical guide for developers to create custom HTML templates for video frame generation in Pixelle-Video. Templates define the visual layout, styling, and content presentation for individual video frames. For general template usage and configuration, see [Template System](#5.2).

**Scope**: This page covers template file structure, meta tag configuration, Jinja2 variable system, parameter DSL syntax, template type detection, and the rendering pipeline. For information about creating entire custom video generation workflows, see [Creating Custom Pipelines](#7.2). For ComfyUI workflow integration, see [Creating Custom ComfyUI Workflows](#7.4).

---

## Template System Organization

Templates are HTML files organized by aspect ratio in the `templates/` directory. The system uses filename prefixes to automatically detect template types and route them to appropriate processing pipelines.

### Directory Structure

```
templates/
├── 1080x1920/          # Portrait (TikTok, Instagram Stories)
│   ├── static_*.html   # Text-only templates, no AI media
│   ├── image_*.html    # Templates with AI-generated images
│   └── video_*.html    # Templates with AI-generated videos
├── 1920x1080/          # Landscape (YouTube, Bilibili)
│   ├── static_*.html
│   ├── image_*.html
│   └── video_*.html
└── 1080x1080/          # Square (Instagram Feed)
    ├── static_*.html
    ├── image_*.html
    └── video_*.html
```

### Template Type Detection

| Filename Prefix | Template Type | Media Generation | Use Case |
|----------------|---------------|------------------|----------|
| `static_*.html` | Static | None | Fast generation, low cost, text-only |
| `image_*.html` | Image | ComfyUI image workflow | Visual backgrounds, AI-generated imagery |
| `video_*.html` | Video | ComfyUI video workflow | Dynamic backgrounds, motion content |

The `HTMLFrameGenerator` class detects template type by parsing the filename prefix in [pixelle_video/services/frame_html.py:106-113]().

Sources: [docs/en/user-guide/templates.md:283-318](), [templates/]()

---

## Template File Structure

A template is a standard HTML5 document with embedded Jinja2 variables and custom meta tags for configuration.

### Basic Template Anatomy

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="template:media-width" content="1024">
    <meta name="template:media-height" content="1024">
    <meta name="viewport" content="width=1080, height=1920">
    <title>Template Name</title>
    <style>
        body {
            width: 1080px;
            height: 1920px;
            margin: 0;
            /* Template-specific styles */
        }
    </style>
</head>
<body>
    <img class="image" src="{{image}}" alt="{{title}}" />
    <div class="content">
        <h1>{{title}}</h1>
        <p>{{text}}</p>
    </div>
</body>
</html>
```

### Meta Tag Configuration

The system parses special `<meta>` tags to extract template configuration:

| Meta Tag Name | Purpose | Default Value | Template Type |
|--------------|---------|---------------|---------------|
| `template:media-width` | Width of AI-generated media | Extracted from body width | image, video |
| `template:media-height` | Height of AI-generated media | Extracted from body height | image, video |
| `template:video-width` | Final video frame width | 1080 (portrait) | all |
| `template:video-height` | Final video frame height | 1920 (portrait) | all |

Meta tags are parsed in [pixelle_video/services/frame_html.py:134-155]() by the `_parse_media_size_from_meta` method of `HTMLFrameGenerator`.

Sources: [templates/1080x1920/image_excerpt.html:6-9](), [pixelle_video/services/frame_html.py:134-155]()

---

## Template Variables and Parameter DSL

### Core Jinja2 Variables

Templates have access to the following variables during rendering:

| Variable | Type | Description | Example |
|----------|------|-------------|---------|
| `{{title}}` | string | Video title | "Introduction to AI" |
| `{{text}}` | string | Current frame narration text | "Artificial intelligence is..." |
| `{{image}}` | string | Path to AI-generated image (if applicable) | "output/task123/frames/frame_0.png" |

These variables are populated in [pixelle_video/services/frame_html.py:200-256]().

### Parameter DSL Syntax

Templates support a custom parameter DSL for user-configurable values with defaults. This allows template designers to expose customizable properties directly within the HTML.

**Syntax**: `{{parameter_name=default_value}}`

**Examples**:
```html
<div class="author">{{author=Pixelle.AI}}</div>
<div class="signature">{{signature=@Pixelle.AI}}</div>
<div class="footer">{{footer_text=Learn More}}</div>
<div class="color" style="color: {{text_color=#333333}}">Content</div>
```

**Parameter Resolution Flow**:
1. User provides custom values via `StoryboardFrame.custom_params` dictionary.
2. If not provided, the DSL default value is used.
3. If no default is specified in the DSL, the parameter is left as-is (which typically results in an empty string if not explicitly set).

The parameter parser uses regex pattern `r'\{\{(\w+)=([^}]+)\}\}'` within the `parse_template_parameters` method of `HTMLFrameGenerator` [pixelle_video/services/frame_html.py:173-194]().

Sources: [templates/1080x1920/image_excerpt.html:135-138](), [pixelle_video/services/frame_html.py:173-194]()

---

## Template Processing Pipeline

### Template Rendering Flow Diagram

```mermaid
flowchart TD
    Template["Template File<br/>(templates/1080x1920/image_example.html)"]
    Select["TemplateUtil.get_template_path()<br/>Select by type + size"]
    
    Parse["HTMLFrameGenerator.get_template_info()<br/>Parse meta tags"]
    MetaData["Extract:<br/>video_width, video_height<br/>media_width, media_height"]
    TypeDetect["Detect type from filename:<br/>static/image/video"]
    ParamParse["Parse parameter DSL:<br/>{{param:type=default}}"]
    
    Context["Build Render Context"]
    CoreVars["Core variables:<br/>title, text, image"]
    CustomParams["Custom parameters:<br/>from StoryboardFrame.custom_params"]
    MediaPath["Media paths:<br/>AI-generated image/video"]
    
    Jinja["Jinja2.render()<br/>Variable substitution"]
    HTML["Rendered HTML string"]
    
    Screenshot["Html2Image.screenshot()<br/>Chromium headless"]
    Crop["Crop workaround:<br/>Remove 87px offset"]
    Output["Frame PNG file<br/>(output/task/frames/frame_0.png)"]
    
    Template --> Select
    Select --> Parse
    Parse --> MetaData
    Parse --> TypeDetect
    Parse --> ParamParse
    
    MetaData --> Context
    CoreVars --> Context
    CustomParams --> Context
    MediaPath --> Context
    ParamParse --> Context
    
    Context --> Jinja
    Jinja --> HTML
    HTML --> Screenshot
    Screenshot --> Crop
    Crop --> Output
    
    style Parse fill:#f9f9f9
    style Jinja fill:#f9f9f9
    style Screenshot fill:#f9f9f9
```

**Key Processing Classes**:
- `HTMLFrameGenerator` [pixelle_video/services/frame_html.py](): Main template processor.
- `TemplateUtil` [pixelle_video/utils/template_util.py](): Template selection and path resolution.
- `playwright` (dependency from `pyproject.toml` [pyproject.toml:29]()): Used by `HTMLFrameGenerator` for headless browser rendering.

Sources: [pixelle_video/services/frame_html.py](), [pixelle_video/utils/template_util.py](), [pyproject.toml:29]()

---

## Template Type Implementation Details

### Static Templates

Static templates render pure HTML/CSS without any AI-generated media. They are the fastest and most cost-effective option.

**Characteristics**:
- Filename: `static_*.html`
- No `{{image}}` variable usage.
- No media generation workflow invoked.
- Pure CSS styling for visual effects.

**Example Structure**:
```html
<body>
    <div class="background-gradient">
        <div class="text-container">
            <h1>{{title}}</h1>
            <p class="narration">{{text}}</p>
        </div>
    </div>
</body>
```

### Image Templates

Image templates use AI-generated images as backgrounds or visual elements.

**Characteristics**:
- Filename: `image_*.html`
- Uses `{{image}}` variable for media path.
- Requires `template:media-width` and `template:media-height` meta tags.
- Invokes ComfyUI image generation workflow.
- Image dimensions can differ from video dimensions (e.g., 1024x1024 image for 1080x1920 video).

**Example Structure** (from [templates/1080x1920/image_excerpt.html:40-47]()):
```html
<img class="image" src="{{image}}" alt="{{title}}" />
<div class="content">
    <div class="excerpt">{{text}}</div>
</div>
```

**Media Dimension Extraction**: The system extracts media dimensions from meta tags using `_parse_media_size_from_meta` in [pixelle_video/services/frame_html.py:134-155]().

### Video Templates

Video templates use AI-generated video clips as backgrounds.

**Characteristics**:
- Filename: `video_*.html`
- Uses `{{image}}` variable (receives video file path).
- Requires video duration matching audio duration.
- Invokes ComfyUI video generation workflow with duration parameter.
- Typically rendered as overlay composition in post-processing.

**Processing Difference**: Video templates receive the TTS audio duration to ensure synchronization, passed in [pixelle_video/services/frame_processor.py:119-148]().

Sources: [pixelle_video/services/frame_html.py:106-113](), [templates/1080x1920/image_excerpt.html:40-47](), [pixelle_video/services/frame_processor.py:119-148]()

---

## Creating a Custom Template: Step-by-Step Guide

### Step 1: Choose Base Template and Aspect Ratio

Select an existing template similar to your desired output:

```bash
# List available templates
ls templates/1080x1920/
ls templates/1920x1080/
ls templates/1080x1080/
```

Copy a base template:

```bash
cp templates/1080x1920/image_default.html templates/1080x1920/image_mycustom.html
```

### Step 2: Configure Template Meta Tags

Set the template dimensions and media requirements. The `viewport` meta tag should match the `body` dimensions.

```html
<head>
    <meta charset="UTF-8">
    <!-- Media dimensions for AI generation -->
    <meta name="template:media-width" content="1024">
    <meta name="template:media-height" content="1024">
    <!-- Video frame dimensions -->
    <meta name="viewport" content="width=1080, height=1920">
    <title>My Custom Template - 1080x1920</title>
```

### Step 3: Design HTML Structure

Create your layout using standard HTML/CSS:

```html
<style>
    body {
        width: 1080px;
        height: 1920px;
        margin: 0;
        position: relative;
        background: #1a1a1a;
    }
    
    .background-image {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
        z-index: 0;
    }
    
    .overlay {
        position: absolute;
        inset: 0;
        background: linear-gradient(to bottom, 
            rgba(0,0,0,0.3) 0%, 
            rgba(0,0,0,0.7) 100%);
        z-index: 1;
    }
    
    .content-wrapper {
        position: relative;
        z-index: 2;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        height: 100%;
        padding: 100px 80px;
    }
    
    .title {
        font-size: 64px;
        font-weight: bold;
        color: white;
        text-align: center;
        margin-bottom: 40px;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
    }
    
    .text {
        font-size: 48px;
        line-height: 1.8;
        color: white;
        text-align: center;
        text-shadow: 1px 1px 3px rgba(0,0,0,0.5);
    }
</style>
```

### Step 4: Insert Jinja2 Variables

Add template variables for dynamic content:

```html
<body>
    <!-- For image templates only -->
    <img class="background-image" src="{{image}}" alt="Background" />
    
    <div class="overlay"></div>
    
    <div class="content-wrapper">
        <div class="title">{{title}}</div>
        <div class="text">{{text}}</div>
    </div>
</body>
```

### Step 5: Add Custom Parameters (Optional)

Define user-configurable parameters with defaults using the DSL:

```html
<div class="author">{{author=Pixelle.AI}}</div>
<div class="watermark" style="color: {{watermark_color=#ffffff}};">
    {{watermark_text=@MyChannel}}
</div>
<footer style="background: {{footer_bg=#000000aa}};">
    {{footer_content=Subscribe for more}}
</footer>
```

**Using Custom Parameters**: Users provide values via `custom_params` dictionary in `StoryboardFrame`:

```python
from pixelle_video.types import StoryboardFrame

frame = StoryboardFrame(
    text="Sample narration",
    custom_params={
        "author": "John Doe",
        "watermark_color": "#ff6600",
        "watermark_text": "@JohnDoeChannel",
        "footer_bg": "#333333dd"
    }
)
```

### Step 6: Test Template Rendering

Use the `HTMLFrameGenerator` directly for testing:

```python
from pixelle_video.services.frame_html import HTMLFrameGenerator
from pixelle_video.types import StoryboardFrame
from pixelle_video.utils.template_util import get_template_path

# Initialize generator with a dummy template path for info extraction
# The actual template path will be resolved by get_template_info
generator = HTMLFrameGenerator(template_path=get_template_path("image_mycustom", "1080x1920"))

# Get template info
info = generator.get_template_info(template_name="image_mycustom", template_size="1080x1920")
print(f"Video dimensions: {info['video_width']}x{info['video_height']}")
print(f"Media dimensions: {info['media_width']}x{info['media_height']}")
print(f"Template type: {info['template_type']}")
print(f"Custom params: {info['custom_params']}")

# Render test frame
frame = StoryboardFrame(
    text="This is a test narration for my custom template.",
    image="path/to/test/image.png",  # For image templates
    custom_params={"author": "Test User"}
)

output_path = await generator.generate_frame( # Note: generate_frame is async
    title="Test Video Title",
    frame=frame,
    template_name="image_mycustom",
    template_size="1080x1920",
    output_dir="test_output"
)
print(f"Frame rendered: {output_path}")
```

### Step 7: Integrate with Pipeline

Use the template in video generation:

```python
from pixelle_video.core import PixelleVideoCore
from pixelle_video.types import StoryboardConfig

core = PixelleVideoCore()

config = StoryboardConfig(
    template_name="image_mycustom",
    template_size="1080x1920",
    content_mode="custom",
    # ... other config
)

result = await core.generate_standard_video(
    title="My Video",
    script=["Scene 1 narration", "Scene 2 narration"],
    config=config
)
```

Sources: [pixelle_video/services/frame_html.py](), [pixelle_video/types/storyboard.py]()

---

## Template Processing Code Mapping

### Code Entity Relationships Diagram

```mermaid
graph TB
    subgraph "Template Selection"
        TemplateUtil["TemplateUtil<br/>(pixelle_video/utils/template_util.py)"]
        GetPath["get_template_path(name, size)<br/>Returns: Path"]
        ListTemplates["list_available_templates()<br/>Returns: Dict[size, List[name]]"]
        
        TemplateUtil --> GetPath
        TemplateUtil --> ListTemplates
    end
    
    subgraph "Template Processing"
        HTMLGen["HTMLFrameGenerator<br/>(pixelle_video/services/frame_html.py)"]
        GetInfo["get_template_info(name, size)<br/>Returns: TemplateInfo dict"]
        GenFrame["generate_frame(title, frame, ...)<br/>Returns: str (png path)"]
        ParseMeta["_parse_media_size_from_meta(html)<br/>Extracts width/height"]
        ParseParams["parse_template_parameters(html)<br/>Regex: {{param:type=default}}"]
        
        HTMLGen --> GetInfo
        HTMLGen --> GenFrame
        GenFrame --> ParseMeta
        GenFrame --> ParseParams
    end
    
    subgraph "Data Models"
        StoryboardFrame["StoryboardFrame<br/>(pixelle_video/types/storyboard.py)"]
        FrameText["text: str"]
        FrameImage["image: Optional[str]"]
        FrameCustom["custom_params: Dict[str, Any]"]
        
        StoryboardFrame --> FrameText
        StoryboardFrame --> FrameImage
        StoryboardFrame --> FrameCustom
    end
    
    subgraph "Rendering Engine"
        Playwright["Playwright<br/>(dependency)"]
        Screenshot["page.screenshot(path, clip)<br/>Chromium headless"]
        CropWorkaround["Crop 87px offset<br/>(HTMLFrameGenerator.generate_frame:240)"]
        
        Playwright --> Screenshot
        Screenshot --> CropWorkaround
    end
    
    GetPath --> HTMLGen
    FrameCustom --> ParseParams
    ParseParams --> GenFrame
    GenFrame --> Playwright
    
    style HTMLGen fill:#f9f9f9
    style StoryboardFrame fill:#f9f9f9
```

### Key Class Methods

**`HTMLFrameGenerator`** [pixelle_video/services/frame_html.py]():

| Method | Purpose | Key Code Lines |
|--------|---------|----------------|
| `get_template_info()` | Extract template metadata | [pixelle_video/services/frame_html.py:168-194]() |
| `generate_frame()` | Render template to PNG | [pixelle_video/services/frame_html.py:200-256]() |
| `_parse_media_size_from_meta()` | Parse `<meta>` tag configuration | [pixelle_video/services/frame_html.py:134-155]() |
| `parse_template_parameters()` | Extract DSL parameters | [pixelle_video/services/frame_html.py:173-194]() |
| `_detect_template_type()` | Detect from filename prefix | [pixelle_video/services/frame_html.py:106-113]() |

**`TemplateUtil`** [pixelle_video/utils/template_util.py]():

| Method | Purpose |
|--------|---------|
| `get_template_path()` | Resolve template file path |
| `list_available_templates()` | Enumerate all templates by size |
| `validate_template_name()` | Check if template exists |

Sources: [pixelle_video/services/frame_html.py](), [pixelle_video/utils/template_util.py](), [pixelle_video/types/storyboard.py]()

---

## Advanced Template Features

### Multi-Language Support

Templates can dynamically adapt to different languages by using conditional logic:

```html
<style>
    .text {
        font-family: 'Noto Sans', sans-serif;
    }
    
    /* Chinese-specific styling */
    .text:lang(zh) {
        font-family: 'Noto Sans SC', 'SimHei', sans-serif;
        letter-spacing: 0.05em;
    }
    
    /* English-specific styling */
    .text:lang(en) {
        font-family: 'Helvetica', 'Arial', sans-serif;
        letter-spacing: 0.02em;
    }
</style>

<div class="text" lang="{{language=en}}">{{text}}</div>
```

### Dynamic Layout Based on Content Length

Use CSS to adapt layout for varying text lengths:

```css
.text {
    font-size: clamp(32px, 5vw, 56px);
    line-height: 1.6;
    max-height: 80vh;
    overflow: hidden;
    text-overflow: ellipsis;
}

.text.short {
    font-size: 64px;
}

.text.long {
    font-size: 36px;
    line-height: 1.4;
}
```

### Background Media Positioning

For image/video templates, control media display:

```css
.background-media {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    
    /* Fit strategies */
    object-fit: cover;        /* Fill frame, crop if needed */
    object-fit: contain;      /* Fit within frame, may have bars */
    object-fit: fill;         /* Stretch to fill */
    
    /* Positioning */
    object-position: center;
    object-position: top;
    object-position: 50% 30%; /* Custom positioning */
}
```

### Text Overlay Effects

Enhance readability over dynamic backgrounds:

```css
.text-overlay {
    position: relative;
    z-index: 2;
    
    /* Shadow for contrast */
    text-shadow: 
        2px 2px 4px rgba(0,0,0,0.8),
        -1px -1px 2px rgba(0,0,0,0.5);
    
    /* Background blur box */
    background: rgba(0,0,0,0.5);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    padding: 20px 40px;
    border-radius: 10px;
}
```

Sources: [templates/1080x1920/image_excerpt.html]()

---

## Template Validation and Testing

### Validation Checklist

Before using a custom template in production:

| Check | Validation Method | Expected Result |
|-------|------------------|-----------------|
| **Dimensions** | Verify `body` width/height matches aspect ratio | Must be exact (e.g., 1080x1920) |
| **Meta tags** | Check `template:media-width/height` presence | Required for image/video templates |
| **Variable syntax** | Test all `{{var}}` references | No Jinja2 errors during render |
| **Parameter defaults** | Verify DSL `{{param=default}}` parsing | Fallback values work correctly |
| **Rendering** | Generate test frame with HTMLFrameGenerator | PNG output with correct dimensions |
| **Media integration** | Test with actual AI-generated media | Media displays correctly |
| **Text overflow** | Test with long text content | No text cutoff or overlap |
| **Special characters** | Test with unicode, emojis, symbols | Characters render correctly |

### Automated Testing Script

```python
import asyncio
from pathlib import Path
from pixelle_video.services.frame_html import HTMLFrameGenerator
from pixelle_video.types import StoryboardFrame
from pixelle_video.utils.template_util import get_template_path

async def validate_template(template_name: str, template_size: str):
    """Validate a custom template"""
    # Initialize generator with a dummy template path for info extraction
    generator = HTMLFrameGenerator(template_path=get_template_path(template_name, template_size))
    
    # 1. Check template info extraction
    try:
        info = generator.get_template_info(template_name, template_size)
        print(f"✓ Template info: {info}")
    except Exception as e:
        print(f"✗ Failed to get template info: {e}")
        return False
    
    # 2. Test rendering with minimal data
    test_frame = StoryboardFrame(
        text="This is a test narration with some sample content.",
        image="test_image.png" if info['template_type'] != 'static' else None
    )
    
    try:
        output = await generator.generate_frame( # Await the async method
            title="Test Title",
            frame=test_frame,
            template_name=template_name,
            template_size=template_size,
            output_dir="test_output"
        )
        print(f"✓ Frame rendered: {output}")
        
        # Verify file exists
        if not Path(output).exists():
            print(f"✗ Output file not found: {output}")
            return False
            
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        return False
    
    # 3. Test with custom parameters
    if info['custom_params']:
        test_params = {param: f"test_{param}" for param in info['custom_params']}
        test_frame.custom_params = test_params
        
        try:
            output2 = await generator.generate_frame( # Await the async method
                title="Test Title",
                frame=test_frame,
                template_name=template_name,
                template_size=template_size,
                output_dir="test_output"
            )
            print(f"✓ Custom params rendering: {output2}")
        except Exception as e:
            print(f"✗ Custom params failed: {e}")
            return False
    
    print(f"✓ Template '{template_name}' validation passed")
    return True

# Run validation
# asyncio.run(validate_template("image_mycustom", "1080x1920"))
```

Sources: [pixelle_video/services/frame_html.py]()

---

## Best Practices and Common Pitfalls

### Best Practices

1.  **Fixed Dimensions**: Always use absolute pixel values for `width` and `height`, never percentages or viewport units.
    ```css
    /* ✓ Good */
    body { width: 1080px; height: 1920px; }
    
    /* ✗ Bad */
    body { width: 100vw; height: 100vh; }
    ```

2.  **Z-Index Management**: Layer elements explicitly to ensure correct stacking.
    ```css
    .background { z-index: 0; }
    .overlay { z-index: 1; }
    .content { z-index: 2; }
    ```

3.  **Font Loading**: Use system fonts or include web fonts inline to avoid loading delays.
    ```html
    <link href="https://fonts.googleapis.com/css2?family=Noto+Sans" rel="stylesheet">
    ```

4.  **Text Readability**: Always ensure sufficient contrast between text and background.
    ```css
    .text {
        color: white;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.8);
    }
    ```

5.  **Parameter Naming**: Use descriptive parameter names with snake_case convention.
    ```html
    {{background_color=#ffffff}}
    {{footer_text=Subscribe}}
    ```

### Common Pitfalls

| Issue | Symptom | Solution |
|-------|---------|----------|
| **87px Crop Bug** | Top of frame cut off | Template processor auto-adds 87px, no action needed |
| **Viewport Mismatch** | Wrong dimensions in output | Ensure `viewport` meta tag matches `body` size |
| **Missing Image Variable** | Blank background in image templates | Include `<img src="{{image}}">` element |
| **Overflow Text** | Text cut off or overlapping | Use `overflow: hidden` or dynamic font sizing |
| **Async Font Loading** | Different fonts in frames | Preload fonts or use system fonts |
| **Special Characters** | Broken rendering | Test with unicode content, ensure UTF-8 charset |
| **Parameter Not Applied** | Default value always used | Check parameter name matches in `custom_params` dict |

### Chromium Rendering Quirks

The template renderer uses Playwright with Chromium headless mode. Be aware of:

1.  **Screenshot Offset**: A 87px workaround is applied automatically in `HTMLFrameGenerator.generate_frame` [pixelle_video/services/frame_html.py:240]().
2.  **Font Rendering**: System fonts may render differently than in browser.
3.  **Animation**: CSS animations are captured as static frames.
4.  **External Resources**: Network requests may timeout; use inline styles/fonts when possible.

Sources: [pixelle_video/services/frame_html.py:240](), [docs/en/user-guide/templates.md:377-410]()

---

## Template Examples by Use Case

### Minimal Static Template

For fast, cost-effective text-only generation:

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=1080, height=1920">
    <style>
        body {
            width: 1080px;
            height: 1920px;
            margin: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .text {
            font-size: 48px;
            color: white;
            text-align: center;
            padding: 60px;
            line-height: 1.8;
        }
    </style>
</head>
<body>
    <div class="text">{{text}}</div>
</body>
</html>
```

### Image Template with Overlay

For AI-generated image backgrounds:

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="template:media-width" content="1024">
    <meta name="template:media-height" content="1024">
    <meta name="viewport" content="width=1080, height=1920">
    <style>
        body {
            width: 1080px;
            height: 1920px;
            margin: 0;
            position: relative;
        }
        .bg-image {
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            object-fit: cover;
            z-index: 0;
        }
        .gradient-overlay {
            position: absolute;
            inset: 0;
            background: linear-gradient(to bottom, transparent 0%, rgba(0,0,0,0.8) 70%);
            z-index: 1;
        }
        .content {
            position: absolute;
            bottom: 200px;
            left: 80px;
            right: 80px;
            z-index: 2;
        }
        .title {
            font-size: 64px;
            color: white;
            margin-bottom: 30px;
        }
        .text {
            font-size: 44px;
            color: white;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <img class="bg-image" src="{{image}}" alt="">
    <div class="gradient-overlay"></div>
    <div class="content">
        <div class="title">{{title}}</div>
        <div class="text">{{text}}</div>
    </div>
</body>
</html>
```

### Video Template Structure

For dynamic video backgrounds (processed differently in pipeline):

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="template:media-width" content="1080">
    <meta name="template:media-height" content="1920">
    <meta name="viewport" content="width=1080, height=1920">
    <style>
        body {
            width: 1080px;
            height: 1920px;
            margin: 0;
            background: black;
            display: flex;
            align-items: flex-end;
            padding-bottom: 150px;
        }
        .text-box {
            width: 100%;
            background: rgba(0,0,0,0.7);
            padding: 40px 80px;
            text-align: center;
        }
        .text {
            font-size: 48px;
            color: white;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <!-- Video is composited in post-processing, not rendered in HTML -->
    <div class="text-box">
        <div class="text">{{text}}</div>
    </div>
</body>
</html>
```

**Note**: For video templates, the `{{image}}` variable receives a video file path, but the HTML is typically rendered as a transparent overlay that gets composited with the video in [pixelle_video/services/video_service.py]().

Sources: [templates/1080x1920/](), [pixelle_video/services/video_service.py]()

---

## Integration with Pipeline System

Custom templates are automatically discovered and available in all pipelines:

```python
from pixelle_video.core import PixelleVideoCore
from pixelle_video.types import StoryboardConfig, StoryboardFrame

core = PixelleVideoCore()

# Template is auto-discovered from templates/ directory
config = StoryboardConfig(
    template_name="image_mycustom",  # Your custom template
    template_size="1080x1920",
    content_mode="custom"
)

# Use in StandardPipeline
result = await core.generate_standard_video(
    title="My Video",
    script=["Scene 1", "Scene 2"],
    config=config
)

# Or use in AssetBasedPipeline with custom params
frames = [
    StoryboardFrame(
        text="Scene with custom branding",
        custom_params={
            "watermark_text": "@MyBrand",
            "footer_bg": "#ff0000"
        }
    )
]

result = await core.generate_asset_based_video(
    title="Branded Video",
    user_assets=["asset1.jpg", "asset2.mp4"],
    config=config
)
```

Template selection and validation occurs in [pixelle_video/pipeline/standard_pipeline.py:120-145]() during the storyboard initialization phase.

Sources: [pixelle_video/core/pixelle_video_core.py](), [pixelle_video/pipeline/standard_pipeline.py:120-145]()

---

# Page: Creating Custom ComfyUI Workflows

# Creating Custom ComfyUI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/config-schema.md](docs/en/reference/config-schema.md)
- [docs/en/user-guide/workflows.md](docs/en/user-guide/workflows.md)
- [docs/zh/reference/config-schema.md](docs/zh/reference/config-schema.md)
- [docs/zh/user-guide/workflows.md](docs/zh/user-guide/workflows.md)
- [pixelle_video/services/image_analysis.py](pixelle_video/services/image_analysis.py)
- [pixelle_video/utils/workflow_util.py](pixelle_video/utils/workflow_util.py)
- [workflows/runninghub/analyse_image.json](workflows/runninghub/analyse_image.json)
- [workflows/runninghub/image_Z-image.json](workflows/runninghub/image_Z-image.json)
- [workflows/selfhost/image_flux.json](workflows/selfhost/image_flux.json)
- [workflows/selfhost/tts_edge.json](workflows/selfhost/tts_edge.json)

</details>



This guide explains how to design, export, and integrate custom ComfyUI workflows into Pixelle-Video. Custom workflows allow you to leverage specialized AI models, custom node combinations, or alternative parameters for text-to-speech, image generation, and video generation tasks.

For information about the workflow management system itself, see [ComfyUI Workflow System](#5.3). For creating custom HTML templates, see [Creating Custom Templates](#7.3).

---

## Workflow System Overview

Pixelle-Video uses ComfyUI workflows as a flexible abstraction layer for AI generation tasks. Workflows are JSON files that define node graphs which can be executed locally (selfhost) or via cloud APIs (runninghub).

### Workflow Types

| Type | Prefix | Purpose | Default Workflows |
|------|--------|---------|-------------------|
| **TTS** | `tts_` | Text-to-speech audio generation | `selfhost/tts_edge.json` |
| **Image** | `image_` | Static image generation for backgrounds | `selfhost/image_flux.json`, `runninghub/image_Z-image.json` |
| **Video** | `video_` | Dynamic video generation for backgrounds | `runninghub/video_wan2.1_fusionx.json` |

### Directory Structure

```
workflows/
├── selfhost/          # Local ComfyUI workflows
│   ├── tts_edge.json
│   └── image_flux.json
└── runninghub/        # Cloud API workflows (RunningHub)
    ├── image_Z-image.json
    └── video_wan2.1_fusionx.json

data/workflows/        # Custom overrides (user-provided)
├── selfhost/
└── runninghub/
```

Sources: [workflows/selfhost/image_flux.json:1-177](), [workflows/selfhost/tts_edge.json:1-78](), [workflows/runninghub/image_Z-image.json:1-4]()

---

## Workflow Loading Process

The following diagram shows how `ComfyBaseService` discovers and loads workflows from the filesystem:

```mermaid
flowchart TD
    Start["ComfyBaseService._scan_workflows()"] --> GetDirs["list_resource_dirs('workflows')"]
    GetDirs --> MergeDirs["Merge directories from:<br/>workflows/ and data/workflows/"]
    
    MergeDirs --> IterDirs["For each source directory<br/>(selfhost, runninghub)"]
    IterDirs --> ListFiles["list_resource_files('workflows', source)"]
    
    ListFiles --> FilterPrefix["Filter by WORKFLOW_PREFIX<br/>(tts_, image_, video_)"]
    FilterPrefix --> CheckExtension["Filter by .json extension"]
    
    CheckExtension --> GetPath["get_resource_path()<br/>Resolves custom > default"]
    GetPath --> ParseFile["_parse_workflow_file()"]
    
    ParseFile --> CheckWrapper{"Is wrapper format?<br/>(has 'source' key)"}
    CheckWrapper -->|Yes| ExtractMeta["Extract workflow_id<br/>for RunningHub"]
    CheckWrapper -->|No| BuildInfo["Build workflow info"]
    ExtractMeta --> BuildInfo
    
    BuildInfo --> AddToList["Add to workflows list:<br/>{name, display_name, source,<br/>path, key, workflow_id?}"]
    AddToList --> MoreFiles{"More files?"}
    
    MoreFiles -->|Yes| CheckExtension
    MoreFiles -->|No| SortList["Sort by key<br/>(source/filename)"]
    SortList --> Return["Return List[Dict]"]
    
    Return --> Usage["Used by:<br/>list_workflows()<br/>_resolve_workflow()"]
```

Sources: [pixelle_video/services/image_analysis.py:53-55](), [pixelle_video/services/image_analysis.py:122-123]()

---

## Workflow JSON Structure

### Node Graph Format

ComfyUI workflows are JSON files where each key is a node ID and each value defines the node's type, inputs, and metadata:

```json
{
  "node_id": {
    "inputs": {
      "parameter_name": ["source_node_id", output_index],
      "parameter_name": literal_value
    },
    "class_type": "NodeClassName",
    "_meta": {
      "title": "Display Name"
    }
  }
}
```

### Parameter Variables

Pixelle-Video injects dynamic values into workflows using special placeholder nodes. The system identifies parameters by node titles prefixed with `$` and suffixed with `.value` or `.value!`:

| Pattern | Meaning | Example |
|---------|---------|---------|
| `$param.value` | Optional parameter | `$width.value` |
| `$param.value!` | Required parameter | `$prompt.value!` |

**Example from TTS workflow:**

```json
{
  "3": {
    "inputs": {
      "value": "床前明月光，疑是地上霜。"
    },
    "class_type": "PrimitiveStringMultiline",
    "_meta": {
      "title": "$text.value!"
    }
  }
}
```

Sources: [workflows/selfhost/tts_edge.json:23-31](), [workflows/selfhost/image_flux.json:137-145]()

---

## Workflow Type Requirements

### TTS Workflows

Required parameters that Pixelle-Video will inject:

| Parameter | Type | Purpose | Node Class |
|-----------|------|---------|------------|
| `text` | string | Narration text | `PrimitiveStringMultiline` |
| `voice` | string | Voice identifier | `PrimitiveStringMultiline` |
| `speed` | float | Speech rate (0.5-2.0) | `easy float` |

**Output requirement:** Must save audio file using `SaveAudioMP3` or equivalent node.

**Example structure:**

```mermaid
graph LR
    TextNode["$text.value!<br/>PrimitiveStringMultiline"] --> TTSNode["EdgeTTS<br/>or TTS Engine"]
    VoiceNode["$voice.value<br/>PrimitiveStringMultiline"] --> TTSNode
    SpeedNode["$speed.value<br/>easy float"] --> TTSNode
    TTSNode --> SaveNode["SaveAudioMP3<br/>Output: audio file"]
```

Sources: [workflows/selfhost/tts_edge.json:1-78](), [docs/zh/user-guide/workflows.md:15-23]()

### Image Workflows

Required parameters that Pixelle-Video will inject:

| Parameter | Type | Purpose | Node Class |
|-----------|------|---------|------------|
| `prompt` | string | Image description | `PrimitiveStringMultiline` |
| `width` | int | Image width (pixels) | `easy int` |
| `height` | int | Image height (pixels) | `easy int` |

**Output requirement:** Must save image using `SaveImage` node.

**Example structure:**

```mermaid
graph TB
    PromptNode["$prompt.value!<br/>PrimitiveStringMultiline"] --> CLIPNode["CLIPTextEncode"]
    WidthNode["$width.value<br/>easy int"] --> LatentNode["EmptyLatentImage"]
    HeightNode["$height.value<br/>easy int"] --> LatentNode
    
    CLIPNode --> CondNode["FluxGuidance<br/>or Conditioning"]
    ModelNode["UNETLoader<br/>Load Model"] --> SamplerNode["KSampler"]
    CondNode --> SamplerNode
    LatentNode --> SamplerNode
    
    SamplerNode --> VAENode["VAEDecode"]
    VAENode --> SaveNode["SaveImage<br/>Output: image file"]
```

Sources: [workflows/selfhost/image_flux.json:1-177]()

### Video Workflows

Required parameters that Pixelle-Video will inject:

| Parameter | Type | Purpose | Node Class |
|-----------|------|---------|------------|
| `prompt` | string | Video description | `PrimitiveStringMultiline` |
| `width` | int | Video width (pixels) | `easy int` |
| `height` | int | Video height (pixels) | `easy int` |

**Output requirement:** Must save video using `VHS_VideoCombine` or equivalent video saving node.

Sources: [docs/zh/user-guide/workflows.md:33-54](), [docs/en/user-guide/workflows.md:34-53]()

---

## Creating a Custom Workflow: Step-by-Step

### Step 1: Design in ComfyUI

1. **Open ComfyUI** in your browser (typically `http://127.0.0.1:8188`)
2. **Build your node graph** using ComfyUI's visual editor
3. **Identify parameters** that should be configurable per-scene
4. **Replace literal values** with special placeholder nodes:
   - For text: Use `PrimitiveStringMultiline` node
   - For numbers: Use `easy int` or `easy float` node
5. **Set node titles** following the `$parameter.value!` convention

**Example:** To make prompt configurable:
- Add a `PrimitiveStringMultiline` node
- Set its title to `$prompt.value!`
- Connect it to your CLIP text encoder
- Set a default value for testing

### Step 2: Export Workflow JSON

1. In ComfyUI, click **"Save (API Format)"** button
2. This exports the workflow as JSON (not the regular save format)
3. The JSON contains only node definitions without UI positions

**Verification:** The exported JSON should look like:
```json
{
  "1": {
    "inputs": { ... },
    "class_type": "...",
    "_meta": { "title": "..." }
  },
  "2": { ... }
}
```

### Step 3: Name and Place the File

Follow the naming convention based on workflow type:

| Type | Prefix | Example Filename |
|------|--------|------------------|
| TTS | `tts_` | `tts_custom_voice.json` |
| Image | `image_` | `image_custom_style.json` |
| Video | `video_` | `video_custom_model.json` |

Place the file in the appropriate directory:

- **For local ComfyUI:** `data/workflows/selfhost/`
- **For RunningHub cloud:** `data/workflows/runninghub/`

Sources: [pixelle_video/utils/workflow_util.py:37-57]()

### Step 4: Configure as Default (Optional)

To use your workflow as the default, edit `config.yaml`:

```yaml
comfyui:
  image:
    default_workflow: "selfhost/image_custom_style.json"
  
  video:
    default_workflow: "selfhost/video_custom_model.json"
  
  tts:
    default_workflow: "selfhost/tts_custom_voice.json"
```

Sources: [docs/zh/reference/config-schema.md:20-30](), [docs/en/reference/config-schema.md:20-30]()

---

## RunningHub Cloud Workflows

For workflows deployed on RunningHub, use a wrapper format that references the cloud workflow ID:

```json
{
  "source": "runninghub",
  "workflow_id": "123456",
  "description": "Custom video generation workflow",
  "parameters": {
    "prompt": "required",
    "width": 1024,
    "height": 1024
  }
}
```

The `ComfyBaseService` detects wrapper format by checking for the `"source"` key and extracts the `workflow_id` for API calls.

Sources: [workflows/runninghub/image_Z-image.json:1-4]()

---

## Workflow Resolution Flow

This diagram shows how a workflow key is resolved to actual workflow info at runtime:

```mermaid
flowchart TD
    Request["Service method called<br/>(e.g., generate_image)"] --> CheckParam{"workflow parameter<br/>provided?"}
    
    CheckParam -->|No| GetDefault["_get_default_workflow()<br/>Read from config"]
    CheckParam -->|Yes| UseParam["Use provided workflow key"]
    GetDefault --> ResolveWorkflow
    UseParam --> ResolveWorkflow["_resolve_workflow(workflow)"]
    
    ResolveWorkflow --> ScanWorkflows["_scan_workflows()<br/>Scan all available workflows"]
    ScanWorkflows --> FindMatch{"Find workflow<br/>with matching key?"}
    
    FindMatch -->|Yes| ReturnInfo["Return workflow info:<br/>{name, source, path,<br/>key, workflow_id?}"]
    FindMatch -->|No| Error["ValueError:<br/>Workflow not found"]
    
    ReturnInfo --> PrepareKit["_prepare_comfykit_config()<br/>Build ComfyKit config"]
    PrepareKit --> Execute["ComfyKit.execute_workflow()<br/>Run the workflow"]
    
    Error --> ShowAvailable["List available workflows<br/>in error message"]
```

Sources: [pixelle_video/services/image_analysis.py:116-123](), [pixelle_video/services/image_analysis.py:137-149]()

---

## Testing Custom Workflows

### Local Testing in ComfyUI

1. **Test the workflow** directly in ComfyUI before exporting
2. **Verify all nodes** execute without errors
3. **Check output files** are saved correctly
4. **Note any custom nodes** required (document dependencies)

### Testing in Pixelle-Video

Create a minimal test script:

```python
from pixelle_video.core import PixelleVideoCore
from pixelle_video.config import config_manager

# Initialize
config = config_manager.get_config()
core = PixelleVideoCore(config)

# Test image workflow
result = core.media_service.generate_image(
    prompt="Test prompt",
    width=1024,
    height=1024,
    workflow="selfhost/image_custom_style.json"  # Your workflow
)
print(f"Generated: {result}")
```

### Verify Workflow Discovery

Check that your workflow is detected:

```python
from pixelle_video.services.image_analysis import ImageAnalysisService

# Assuming config and core are initialized
image_analysis_service = ImageAnalysisService(config, core)
workflows = image_analysis_service.list_workflows()
print("Available workflows:")
for wf in workflows:
    print(f"  {wf['key']} - {wf['display_name']}")
```

Sources: [pixelle_video/services/image_analysis.py:28-65]()

---

## Common Workflow Patterns

### Pattern 1: Simple Parameter Injection

Use when you need to pass single values directly to nodes:

```json
{
  "prompt_node": {
    "inputs": {
      "value": "Default prompt"
    },
    "class_type": "PrimitiveStringMultiline",
    "_meta": {
      "title": "$prompt.value!"
    }
  }
}
```

### Pattern 2: Dimension Control

Use for controlling output dimensions:

```json
{
  "width_node": {
    "inputs": {
      "value": 1024
    },
    "class_type": "easy int",
    "_meta": {
      "title": "$width.value"
    }
  },
  "latent_node": {
    "inputs": {
      "width": ["width_node", 0],
      "height": ["height_node", 0],
      "batch_size": 1
    },
    "class_type": "EmptyLatentImage"
  }
}
```

### Pattern 3: Model Loading

Separate model loading from generation for clarity:

```json
{
  "model_loader": {
    "inputs": {
      "unet_name": "flux1-dev.safetensors",
      "weight_dtype": "default"
    },
    "class_type": "UNETLoader",
    "_meta": {
      "title": "Load Diffusion Model"
    }
  },
  "sampler": {
    "inputs": {
      "model": ["model_loader", 0],
      ...
    },
    "class_type": "KSampler"
  }
}
```

Sources: [workflows/selfhost/image_flux.json:102-136](), [workflows/selfhost/image_flux.json:158-177]()

---

## Deployment and Custom Overrides

### Custom Override System

Pixelle-Video uses a layered resource resolution system:

1. **Default workflows:** Bundled in `workflows/` (or Docker image)
2. **Custom workflows:** User-provided in `data/workflows/`
3. **Resolution priority:** Custom > Default

The `get_resource_path()` utility handles this precedence automatically.

### Docker Deployment

In Docker, custom workflows are mounted via volume:

```yaml
services:
  api:
    volumes:
      - ./data:/app/data  # Custom workflows in data/workflows/
```

### Windows Portable Package

For Windows portable distribution:

1. Place custom workflows in `data/workflows/selfhost/` or `data/workflows/runninghub/`
2. The launcher script automatically detects and uses them
3. No rebuild required

---

## Workflow Parameter Reference

### Common Parameters Across All Types

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `prompt` | Generation prompt/text | string | Yes (image/video) |
| `text` | TTS narration text | string | Yes (TTS) |
| `width` | Output width in pixels | int | Yes (image/video) |
| `height` | Output height in pixels | int | Yes (image/video) |
| `voice` | TTS voice identifier | string | Yes (TTS) |
| `speed` | TTS speech rate | float | No (TTS) |

### Model-Specific Parameters

Additional parameters vary by model and node implementation:

- **FLUX models:** `guidance`, `steps`, `cfg`, `sampler_name`, `scheduler`
- **Stable Diffusion:** `steps`, `cfg`, `sampler_name`, `scheduler`, `seed`
- **Video models:** `frame_count`, `fps`, `motion_strength`

Refer to ComfyUI node documentation for specific model parameters.

---

## Troubleshooting

### Workflow Not Found

**Error:** `ValueError: Workflow 'selfhost/my_workflow.json' not found`

**Solutions:**
1. Verify filename matches exactly (case-sensitive)
2. Check file is in correct directory: `data/workflows/selfhost/` or `data/workflows/runninghub/`
3. Verify prefix matches type: `tts_`, `image_`, or `video_`
4. Check file extension is `.json`
5. List available workflows: `service.list_workflows()`

Sources: [pixelle_video/services/image_analysis.py:116-123]()

### Parameter Not Injected

**Problem:** Workflow runs but uses default values

**Solutions:**
1. Verify node title uses exact format: `$param.value!` or `$param.value`
2. Check title has no extra spaces
3. Ensure node class type is correct (`PrimitiveStringMultiline`, `easy int`, etc.)
4. Test parameter names match what your code passes

### ComfyUI Execution Fails

**Problem:** Workflow fails during execution

**Solutions:**
1. Test workflow directly in ComfyUI first
2. Check all required custom nodes are installed
3. Verify model files are in correct paths
4. Check ComfyUI URL is accessible: `config.comfyui.comfyui_url`
5. Review ComfyKit logs for detailed error messages

Sources: [pixelle_video/services/image_analysis.py:137-149]()

---

## Best Practices

### Design Principles

1. **Minimize required parameters:** Only mark truly essential parameters with `!`
2. **Provide sensible defaults:** Set default values that work for common cases
3. **Document dependencies:** List any custom nodes or models required
4. **Test thoroughly:** Verify workflow in ComfyUI before integrating
5. **Version control:** Keep workflow files in version control

### Performance Optimization

1. **Cache models:** Use shared model loaders for multiple nodes
2. **Optimize dimensions:** Use reasonable resolutions (avoid oversized outputs)
3. **Limit batch sizes:** Use `batch_size: 1` unless specifically needed
4. **Profile workflows:** Test generation time before deploying

### Naming Conventions

1. **Use descriptive names:** `image_product_photo.json` vs `image1.json`
2. **Include model info:** `image_flux_schnell.json` (fast variant)
3. **Specify purpose:** `tts_voice_clone.json`, `video_pan_zoom.json`
4. **Maintain consistency:** Follow existing naming patterns

---

## Example: Creating a Custom Image Workflow

This complete example demonstrates creating a simplified image workflow:

### 1. ComfyUI Design

Build a minimal FLUX workflow with these nodes:
- `PrimitiveStringMultiline` for prompt (title: `$prompt.value!`)
- `easy int` for width (title: `$width.value`)
- `easy int` for height (title: `$height.value`)
- `DualCLIPLoader` for CLIP models
- `UNETLoader` for diffusion model
- `KSampler` for generation
- `VAEDecode` for latent decoding
- `SaveImage` for output

### 2. Export and Save

Save as API format, name it `image_minimal_flux.json`, place in `data/workflows/selfhost/`

### 3. Update Configuration

Edit `config.yaml`:

```yaml
comfyui:
  image:
    default_workflow: "selfhost/image_minimal_flux.json"
    prompt_prefix: "High quality, detailed"
```

### 4. Test Integration

Use in Web UI or via API:

```python
result = media_service.generate_image(
    prompt="A serene mountain landscape",
    width=1024,
    height=1024,
    workflow="selfhost/image_minimal_flux.json"
)
```

### 5. Verify Output

Check that:
- Image is generated in temp directory
- Dimensions match request
- Prompt is correctly applied
- Generation completes without errors

Sources: [workflows/selfhost/image_flux.json:1-177](), [pixelle_video/services/image_analysis.py:28-65]()

---

## Summary

Custom ComfyUI workflows enable you to:
- Use specialized AI models
- Implement custom generation logic
- Optimize for specific use cases
- Integrate proprietary models

Key files and classes:
- `ImageAnalysisService` [pixelle_video/services/image_analysis.py:28-65]()
- `resolve_workflow_path()` [pixelle_video/utils/workflow_util.py:31-57]()
- Workflow directories: `workflows/selfhost/`, `workflows/runninghub/`, `data/workflows/`

Follow the naming conventions, parameter patterns, and testing procedures outlined in this guide to successfully integrate custom workflows into your Pixelle-Video installation.

---

# Page: Service Integration

# Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [api/dependencies.py](api/dependencies.py)
- [pixelle_video/llm_presets.py](pixelle_video/llm_presets.py)
- [pixelle_video/models/media.py](pixelle_video/models/media.py)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)
- [pixelle_video/services/llm_service.py](pixelle_video/services/llm_service.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)

</details>



This page provides guidance for developers who want to integrate new AI services into Pixelle-Video or modify existing service adapters. It covers the service adapter pattern, base classes, configuration integration, and service registration in the `PixelleVideoCore`.

For information about using existing services, see [Core Services](#3.2). For configuration management details, see [Configuration Management](#5.1).

## Overview

Pixelle-Video uses an **adapter pattern** architecture to abstract external AI service providers. This design enables:

- **Runtime provider selection** based on configuration
- **Flexible provider switching** without code changes
- **Consistent service interfaces** across different providers
- **Hybrid deployment strategies** mixing local and cloud services

The service integration layer sits between the application layer (Web UI, API) and external providers, with `PixelleVideoCore` acting as the service facade.

Sources: [pixelle_video/service.py:13-187](), [pixelle_video/services/__init__.py:1-46]()

## Service Integration Architecture

### High-Level Service Flow

```mermaid
graph TB
    subgraph "Application Layer"
        WebUI["Streamlit Web UI<br/>web/app.py"]
        API["FastAPI API<br/>api/app.py"]
        Pipeline["Pipeline<br/>StandardPipeline/CustomPipeline"]
    end
    
    subgraph "Service Facade"
        Core["PixelleVideoCore<br/>pixelle_video/service.py"]
    end
    
    subgraph "Service Adapters"
        LLMSvc["LLMService<br/>pixelle_video/services/llm_service.py"]
        TTSSvc["TTSService<br/>pixelle_video/services/tts_service.py"]
        MediaSvc["MediaService<br/>pixelle_video/services/media.py"]
        VideoSvc["VideoService<br/>pixelle_video/services/video.py"]
    end
    
    subgraph "Base Infrastructure"
        ComfyBase["ComfyBaseService<br/>pixelle_video/services/comfy_base_service.py"]
        ConfigMgr["ConfigManager<br/>pixelle_video/config/manager.py"]
    end
    
    subgraph "External Providers"
        OpenAI["OpenAI API"]
        EdgeTTS["Edge TTS"]
        ComfyUI["ComfyUI Server"]
        RunningHub["RunningHub API"]
    end
    
    WebUI --> Core
    API --> Core
    Pipeline --> Core
    
    Core --> LLMSvc
    Core --> TTSSvc
    Core --> MediaSvc
    Core --> VideoSvc
    
    TTSSvc --> ComfyBase
    MediaSvc --> ComfyBase
    
    LLMSvc --> ConfigMgr
    TTSSvc --> ConfigMgr
    MediaSvc --> ConfigMgr
    
    LLMSvc --> OpenAI
    TTSSvc --> EdgeTTS
    TTSSvc --> ComfyUI
    MediaSvc --> ComfyUI
    MediaSvc --> RunningHub
```
**Service Initialization and Registration Flow**

Sources: [pixelle_video/service.py:66-124](), [pixelle_video/services/comfy_base_service.py:32-65]()

### Service Types

Pixelle-Video supports two primary service integration patterns:

| Service Type | Base Class | Configuration Source | Examples |
|-------------|------------|---------------------|----------|
| **ComfyUI-Based** | `ComfyBaseService` | `config["comfyui"][service_name]` | `TTSService`, `MediaService` |
| **Standalone** | None (direct implementation) | `config[service_name]` | `LLMService`, `VideoService` |

Sources: [pixelle_video/services/comfy_base_service.py:32-46](), [pixelle_video/services/__init__.py:13-45]()

## Service Adapter Pattern

### ComfyBaseService Architecture

```mermaid
graph TB
    subgraph "ComfyBaseService Base Class"
        Init["__init__<br/>config, service_name"]
        ScanWF["_scan_workflows<br/>Discover workflow files"]
        ParseWF["_parse_workflow_file<br/>Extract metadata"]
        ResolveWF["_resolve_workflow<br/>Match workflow key"]
        PrepareConfig["_prepare_comfykit_config<br/>Build ComfyKit config"]
        ListWF["list_workflows<br/>Public API"]
        Available["available property<br/>List workflow keys"]
    end
    
    subgraph "Subclass Implementation"
        TTSSvc["TTSService<br/>pixelle_video/services/tts_service.py"]
        MediaSvc["MediaService<br/>pixelle_video/services/media.py"]
        CustomSvc["Your Custom Service"]
    end
    
    subgraph "Resources"
        WorkflowFiles["workflows/source/*.json<br/>data/workflows/source/*.json"]
    end
    
    subgraph "External Integration"
        ComfyKit["ComfyKit Library"]
        LocalComfy["Local ComfyUI<br/>http://127.0.0.1:8188"]
        CloudAPI["RunningHub API"]
    end
    
    Init --> ScanWF
    ScanWF --> ParseWF
    ResolveWF --> ScanWF
    ResolveWF --> PrepareConfig
    PrepareConfig --> ComfyKit
    
    TTSSvc -.inherits.-> Init
    MediaSvc -.inherits.-> Init
    CustomSvc -.inherits.-> Init
    
    ScanWF --> WorkflowFiles
    
    ComfyKit --> LocalComfy
    ComfyKit --> CloudAPI
```
**ComfyBaseService provides workflow management and ComfyKit integration**

Sources: [pixelle_video/services/comfy_base_service.py:32-310]()

### Key Base Class Methods

The `ComfyBaseService` base class provides the following infrastructure:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(config, service_name)` | Initialize service with configuration | `None` |
| `_scan_workflows()` | Discover workflow files from `workflows/` and `data/workflows/` | `List[Dict[str, Any]]` |
| `_parse_workflow_file(file_path, source)` | Extract metadata from workflow JSON | `Dict[str, Any]` |
| `_resolve_workflow(workflow)` | Resolve workflow key to workflow info | `Dict[str, Any]` |
| `_prepare_comfykit_config(...)` | Build ComfyKit configuration dict | `Dict[str, Any]` |
| `list_workflows()` | List all available workflows with metadata | `List[Dict[str, Any]]` |
| `available` (property) | List available workflow keys | `List[str]` |

Sources: [pixelle_video/services/comfy_base_service.py:48-309]()

## Integrating a ComfyUI-Based Service

### Step 1: Define Service Class

Create a new service class that inherits from `ComfyBaseService`:

```python
# pixelle_video/services/my_service.py
from pixelle_video.services.comfy_base_service import ComfyBaseService

class MyService(ComfyBaseService):
    """
    My custom ComfyUI-based service
    """
    
    # Define workflow prefix for filtering
    WORKFLOW_PREFIX = "my_service_"
    
    # Define default workflow filename
    DEFAULT_WORKFLOW = "my_service_default.json"
    
    def __init__(self, config: dict):
        """Initialize service"""
        super().__init__(config, service_name="my_service")
    
    async def process(self, input_data: str, workflow: str = None, **kwargs):
        """
        Process input using ComfyUI workflow
        
        Args:
            input_data: Input data to process
            workflow: Workflow key (optional, uses default if not specified)
            **kwargs: Additional parameters
            
        Returns:
            Processing result
        """
        # 1. Resolve workflow
        workflow_info = self._resolve_workflow(workflow)
        
        # 2. Prepare ComfyKit configuration
        kit_config = self._prepare_comfykit_config()
        
        # 3. Execute workflow using ComfyKit
        from comfykit import ComfyKit
        kit = ComfyKit(**kit_config)
        
        result = await kit.run_workflow(
            workflow_path=workflow_info["path"],
            input_data=input_data,
            **kwargs
        )
        
        return result
```
**Workflow Resolution and Execution Pattern**

Sources: [pixelle_video/services/comfy_base_service.py:183-263]()

### Step 2: Create Workflow Files

Create workflow JSON files with the defined prefix:

```
workflows/
  selfhost/
    my_service_default.json    # Local ComfyUI workflow
  runninghub/
    my_service_default.json    # RunningHub workflow
```

Workflow file format depends on the source:

**Local ComfyUI Workflow (selfhost):**
```json
{
  "nodes": [...],
  "connections": [...]
}
```

**RunningHub Workflow (runninghub):**
```json
{
  "source": "runninghub",
  "workflow_id": "123456",
  "params": {...}
}
```

Sources: [pixelle_video/services/comfy_base_service.py:123-160]()

### Step 3: Add Configuration Schema

Update the configuration schema to include your service:

```python
# pixelle_video/config/schema.py

class MyServiceSubConfig(BaseModel):
    """My service-specific configuration"""
    default_workflow: Optional[str] = Field(
        default=None, 
        description="Default workflow for my service"
    )
    # Add service-specific settings
    custom_param: str = Field(
        default="default_value",
        description="Custom parameter"
    )

class ComfyUIConfig(BaseModel):
    """ComfyUI configuration"""
    comfyui_url: str = Field(default="http://127.0.0.1:8188")
    runninghub_api_key: Optional[str] = Field(default=None)
    tts: TTSSubConfig = Field(default_factory=TTSSubConfig)
    image: ImageSubConfig = Field(default_factory=ImageSubConfig)
    video: VideoSubConfig = Field(default_factory=VideoSubConfig)
    # Add your service config
    my_service: MyServiceSubConfig = Field(default_factory=MyServiceSubConfig)
```

Sources: [pixelle_video/config/schema.py:22-110]()

### Step 4: Update Configuration File

Add configuration section to `config.yaml`:

```yaml
comfyui:
  comfyui_url: http://127.0.0.1:8188
  runninghub_api_key: ""
  
  # Add your service configuration
  my_service:
    default_workflow: selfhost/my_service_default.json
    custom_param: "my_value"
```

Sources: [config.example.yaml:20-49]()

### Step 5: Register Service in PixelleVideoCore

Add service initialization in `PixelleVideoCore.initialize()`:

```python
# pixelle_video/service.py

from pixelle_video.services.my_service import MyService

class PixelleVideoCore:
    def __init__(self, config_path: str = "config.yaml"):
        # ...
        self.my_service: Optional[MyService] = None
    
    async def initialize(self):
        # ...existing services...
        self.my_service = MyService(self.config)
        logger.info("✅ My Service initialized")
```

Sources: [pixelle_video/service.py:90-123]()

### Step 6: Export Service

Export the service from the services module:

```python
# pixelle_video/services/__init__.py

from pixelle_video.services.my_service import MyService

__all__ = [
    # ...existing exports...
    "MyService",
]
```

Sources: [pixelle_video/services/__init__.py:27-45]()

## Integrating Non-ComfyUI Services

For services that don't use ComfyUI workflows (like LLM services), implement a standalone service class:

### Example: LLM-Style Service

```python
# pixelle_video/services/my_llm_service.py
from openai import AsyncOpenAI
from loguru import logger

class MyLLMService:
    """
    Custom LLM service using OpenAI SDK
    """
    
    def __init__(self, config: dict):
        """
        Initialize LLM service
        
        Args:
            config: Full application config dict
        """
        self.config = config.get("my_llm", {})
        
        # Initialize OpenAI client
        self.client = AsyncOpenAI(
            api_key=self.config.get("api_key"),
            base_url=self.config.get("base_url"),
        )
        self.model = self.config.get("model")
    
    async def __call__(self, prompt: str, **kwargs) -> str:
        """
        Generate text from prompt
        
        Args:
            prompt: Input prompt
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
            
        Returns:
            Generated text
        """
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            **kwargs
        )
        
        return response.choices[0].message.content
    
    @property
    def active(self) -> str:
        """Get active model name"""
        return f"{self.model} ({self.config.get('base_url')})"
```
**Standalone Service Pattern with Direct API Integration**

Sources: [pixelle_video/services/llm_service.py:28-200]()

### Configuration Integration for Standalone Services

1. **Add configuration schema:**

```python
# pixelle_video/config/schema.py

class MyLLMConfig(BaseModel):
    """My LLM configuration"""
    api_key: str = Field(default="", description="API Key")
    base_url: str = Field(default="", description="API Base URL")
    model: str = Field(default="", description="Model Name")

class PixelleVideoConfig(BaseModel):
    """Pixelle-Video main configuration"""
    project_name: str = Field(default="Pixelle-Video")
    llm: LLMConfig = Field(default_factory=LLMConfig)
    comfyui: ComfyUIConfig = Field(default_factory=ComfyUIConfig)
    template: TemplateConfig = Field(default_factory=TemplateConfig)
    # Add your LLM config
    my_llm: MyLLMConfig = Field(default_factory=MyLLMConfig)
```

2. **Add to config.yaml:**

```yaml
my_llm:
  api_key: "your-api-key"
  base_url: "https://api.example.com/v1"
  model: "my-model"
```

Sources: [pixelle_video/config/schema.py:88-110]()

## Configuration Management Integration

### Accessing Configuration

Services receive configuration through the `config` dict parameter:

```mermaid
graph LR
    ConfigYAML["config.yaml"]
    ConfigManager["ConfigManager<br/>pixelle_video/config/manager.py"]
    ConfigSchema["PixelleVideoConfig<br/>pixelle_video/config/schema.py"]
    Core["PixelleVideoCore<br/>pixelle_video/service.py"]
    Service["Service Instance"]
    
    ConfigYAML --> ConfigManager
    ConfigManager --> ConfigSchema
    ConfigSchema --> Core
    Core --> Service
```
**Configuration flows from YAML through validation to services**

Sources: [pixelle_video/config/manager.py:25-108]()

### Configuration Access Patterns

Services access configuration in two ways:

**1. Service-Specific Configuration:**
```python
# For ComfyUI-based services
class MyService(ComfyBaseService):
    def __init__(self, config: dict):
        # Access: config["comfyui"]["my_service"]
        super().__init__(config, service_name="my_service")
        self.config  # Service-specific config
        self.global_config  # Global ComfyUI config
```

**2. Standalone Service Configuration:**
```python
# For standalone services
class MyService:
    def __init__(self, config: dict):
        # Access: config["my_service"]
        self.config = config.get("my_service", {})
```

Sources: [pixelle_video/services/comfy_base_service.py:48-64]()

### Configuration Priority

Configuration values are resolved with the following priority (highest to lowest):

| Priority | Source | Usage |
|----------|--------|-------|
| 1 | Method parameter | Runtime override: `service.process(comfyui_url="...")` |
| 2 | Service-specific config | `config["comfyui"]["my_service"]["param"]` |
| 3 | Global config | `config["comfyui"]["comfyui_url"]` |
| 4 | Environment variable | `os.getenv("PARAM")` |
| 5 | Default value | Hardcoded in service |

Example implementation:

```python
def _prepare_comfykit_config(
    self,
    comfyui_url: Optional[str] = None,
    runninghub_api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Prepare ComfyKit configuration with priority resolution"""
    kit_config = {}
    
    # Priority: param > global config > env > default
    final_comfyui_url = (
        comfyui_url 
        or self.global_config.get("comfyui_url")
        or os.getenv("COMFYUI_BASE_URL")
        or "http://127.0.0.1:8188"
    )
    kit_config["comfyui_url"] = final_comfyui_url
    
    return kit_config
```

Sources: [pixelle_video/services/comfy_base_service.py:226-262]()

## Workflow Management

### Workflow Discovery

The `ComfyBaseService` automatically discovers workflows from multiple locations:

```mermaid
graph TB
    subgraph "Workflow Sources"
        Default["Default Workflows<br/>workflows/source/*.json"]
        Custom["Custom Workflows<br/>data/workflows/source/*.json"]
    end
    
    subgraph "Discovery Process"
        ListDirs["list_resource_dirs<br/>pixelle_video/utils/os_util.py"]
        ListFiles["list_resource_files<br/>pixelle_video/utils/os_util.py"]
        FilterFiles["Filter by WORKFLOW_PREFIX<br/>my_service_*.json"]
        ParseMeta["Parse workflow metadata"]
    end
    
    subgraph "Workflow Info"
        Info["name: my_service_default.json<br/>source: selfhost<br/>key: selfhost/my_service_default.json<br/>path: workflows/selfhost/my_service_default.json"]
    end
    
    Default --> ListDirs
    Custom --> ListDirs
    ListDirs --> ListFiles
    ListFiles --> FilterFiles
    FilterFiles --> ParseMeta
    ParseMeta --> Info
```
**Workflow discovery merges default and custom workflows with custom taking precedence**

Sources: [pixelle_video/services/comfy_base_service.py:66-121]()

### Workflow Resolution Process

```python
# Example workflow resolution
workflow_info = self._resolve_workflow("selfhost/my_service_default.json")

# Returns:
{
    "name": "my_service_default.json",
    "display_name": "my_service_default.json - Selfhost",
    "source": "selfhost",
    "path": "/app/workflows/selfhost/my_service_default.json",
    "key": "selfhost/my_service_default.json"
}
```

The workflow info dict contains:

| Field | Description | Example |
|-------|-------------|---------|
| `name` | Workflow filename | `"image_flux.json"` |
| `display_name` | Human-readable name | `"image_flux.json - Selfhost"` |
| `source` | Source directory | `"selfhost"` or `"runninghub"` |
| `path` | Absolute file path | `"/app/workflows/selfhost/image_flux.json"` |
| `key` | Unique workflow key | `"selfhost/image_flux.json"` |
| `workflow_id` | RunningHub workflow ID (optional) | `"123456"` |

Sources: [pixelle_video/services/comfy_base_service.py:183-224]()

## Service Lifecycle in PixelleVideoCore

### Service Initialization Flow

```mermaid
sequenceDiagram
    participant App as "Application<br/>web/app.py"
    participant Core as "PixelleVideoCore<br/>pixelle_video/service.py"
    participant ConfigMgr as "ConfigManager<br/>pixelle_video/config/manager.py"
    participant Service as "Service Instance"
    
    App->>Core: initialize()
    
    Core->>ConfigMgr: config_manager.config
    ConfigMgr-->>Core: PixelleVideoConfig
    
    Core->>Core: Convert to dict
    
    Core->>Service: MyService(config_dict)
    Service->>Service: Extract service config
    Service->>Service: Initialize client
    Service-->>Core: Service instance
    
    Core->>Core: self.my_service = instance
    Core-->>App: Initialized
```
**Service initialization sequence with configuration flow**

Sources: [pixelle_video/service.py:90-123]()

### Service Access Patterns

Services can be accessed in three ways:

**1. Direct Access (Recommended):**
```python
# From pipeline or application code
result = await pixelle_video.my_service.process(input_data)
```

**2. Through BasePipeline Convenience Properties:**
```python
class MyPipeline(BasePipeline):
    async def __call__(self, text: str, **kwargs):
        # Quick access to services
        llm_result = await self.llm(prompt)
        tts_result = await self.tts(text)
        media_result = await self.media.generate(prompt)
```

**3. Through Core Instance:**
```python
# From pipelines (self.core is PixelleVideoCore)
result = await self.core.my_service.process(input_data)
```

Sources: [pixelle_video/pipelines/base.py:54-71](), [pixelle_video/service.py:66-87]()

## Docker Integration

### Service Configuration in Docker

Docker deployments share configuration via volume mounts:

```mermaid
graph TB
    subgraph "Host System"
        ConfigFile["config.yaml<br/>Mounted Volume"]
        DataDir["data/<br/>Custom Resources"]
    end
    
    subgraph "API Container"
        APIApp["api/app.py"]
        APICore["PixelleVideoCore"]
        APIServices["Service Instances"]
    end
    
    subgraph "Web Container"
        WebApp["web/app.py"]
        WebCore["PixelleVideoCore"]
        WebServices["Service Instances"]
    end
    
    ConfigFile --> APICore
    ConfigFile --> WebCore
    DataDir --> APIServices
    DataDir --> WebServices
    
    APICore --> APIServices
    WebCore --> WebServices
```
**Both containers share the same configuration file and custom resources**

Key considerations:

1. **Shared Configuration:** Both API and Web containers mount the same `config.yaml` file
2. **ComfyUI URL:** Use `host.docker.internal:8188` (Mac/Windows) or host IP (Linux) for local ComfyUI
3. **Custom Workflows:** Place in `data/workflows/` to override defaults
4. **Service Health:** API container includes health check at `/health` endpoint

Sources: [docker-compose.yml:15-96](), [Dockerfile:1-90]()

### Environment Variables for Services

Services can read configuration from environment variables with fallback to config file:

```python
# Example: ComfyUI URL resolution
final_comfyui_url = (
    comfyui_url  # Method parameter
    or self.global_config.get("comfyui_url")  # Config file
    or os.getenv("COMFYUI_BASE_URL")  # Environment variable
    or "http://127.0.0.1:8188"  # Default
)
```

Supported environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `COMFYUI_BASE_URL` | Local ComfyUI server URL | `http://127.0.0.1:8188` |
| `RUNNINGHUB_API_KEY` | RunningHub API key | None |

Sources: [pixelle_video/services/comfy_base_service.py:226-262]()

## Testing Service Integration

### Testing Workflow Discovery

```python
# Test workflow discovery
service = MyService(config)
workflows = service.list_workflows()

print(f"Found {len(workflows)} workflows:")
for wf in workflows:
    print(f"  - {wf['key']}: {wf['display_name']}")

# Test workflow resolution
workflow_info = service._resolve_workflow("selfhost/my_service_default.json")
print(f"Resolved: {workflow_info}")
```

### Testing Configuration Priority

```python
# Test configuration priority
kit_config = service._prepare_comfykit_config(
    comfyui_url="http://override:8188"
)
print(f"Final URL: {kit_config['comfyui_url']}")
# Should use override URL
```

### Testing Service Initialization

```python
# Test service initialization
from pixelle_video import pixelle_video

async def test_service():
    await pixelle_video.initialize()
    
    # Check service availability
    assert pixelle_video.my_service is not None
    print(f"Service available: {pixelle_video.my_service.available}")
    
    # Test service call
    result = await pixelle_video.my_service.process("test input")
    print(f"Result: {result}")
```

Sources: [pixelle_video/services/comfy_base_service.py:264-309]()

## Service Integration Checklist

Use this checklist when integrating a new service:

- [ ] **Define Service Class**
  - [ ] Inherit from `ComfyBaseService` (for ComfyUI) or implement standalone
  - [ ] Set `WORKFLOW_PREFIX` and `DEFAULT_WORKFLOW` (if ComfyUI-based)
  - [ ] Implement service methods (`__call__`, `process`, etc.)

- [ ] **Create Workflow Files** (if ComfyUI-based)
  - [ ] Create `workflows/selfhost/prefix_name.json`
  - [ ] Create `workflows/runninghub/prefix_name.json`
  - [ ] Test workflows in ComfyUI

- [ ] **Add Configuration Schema**
  - [ ] Create Pydantic model in `config/schema.py`
  - [ ] Add to `ComfyUIConfig` or `PixelleVideoConfig`
  - [ ] Add example to `config.example.yaml`

- [ ] **Register in PixelleVideoCore**
  - [ ] Add property in `__init__`
  - [ ] Initialize in `initialize()`
  - [ ] Add convenience access in `BasePipeline` (optional)

- [ ] **Export Service**
  - [ ] Add to `services/__init__.py`
  - [ ] Update `__all__` list

- [ ] **Test Integration**
  - [ ] Test workflow discovery
  - [ ] Test configuration loading
  - [ ] Test service initialization
  - [ ] Test service execution

- [ ] **Documentation**
  - [ ] Update wiki if needed
  - [ ] Add usage examples
  - [ ] Document configuration options

Sources: All sections above

---

# Page: Testing and Development Workflow

# Testing and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreate.sh](.devcontainer/postCreate.sh)
- [.devcontainer/postStart.sh](.devcontainer/postStart.sh)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/en/development/contributing.md](docs/en/development/contributing.md)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/en/gallery/index.md](docs/en/gallery/index.md)
- [docs/en/troubleshooting.md](docs/en/troubleshooting.md)
- [docs/zh/development/contributing.md](docs/zh/development/contributing.md)
- [docs/zh/faq.md](docs/zh/faq.md)
- [docs/zh/gallery/index.md](docs/zh/gallery/index.md)
- [requirements-docs.txt](requirements-docs.txt)

</details>



This document describes the development workflow for contributors to Pixelle-Video, including environment setup, testing procedures, code quality tools, and debugging strategies. It covers the practical aspects of developing, testing, and troubleshooting code changes.

For information about creating custom components, see [Creating Custom Pipelines](#7.2), [Creating Custom Templates](#7.3), and [Creating Custom ComfyUI Workflows](#7.4). For production deployment considerations, see [Production Considerations](#6.4).

## Development Environment Setup

Pixelle-Video uses `uv` for dependency management and supports Python 3.11+. Development can be done either natively with source installation or using Docker containers.

### Option 1: Native Development Setup

```bash
# Clone the repository
git clone https://github.com/AIDC-AI/Pixelle-Video.git
cd Pixelle-Video

# Install dependencies (automatically creates .venv/)
uv sync

# Verify installation
uv run python -c "import pixelle_video; print(pixelle_video.__version__)"
```

The development dependencies are defined in [pyproject.toml:31-36]() and include:
- `pytest>=8.0.0` - Testing framework
- `pytest-asyncio>=0.23.0` - Async test support  
- `ruff>=0.6.0` - Linting and formatting

**System Requirements:**
- Python 3.11+ (project uses `requires-python = ">=3.11"`)
- FFmpeg (for video processing)
- Chromium/Chrome (for HTML frame rendering via html2image)
- CJK fonts (for Chinese/Japanese/Korean text rendering)

### Option 2: Docker Development Setup

Docker provides an isolated environment with all system dependencies pre-configured. This is particularly useful for ensuring a consistent development environment across different machines and avoiding local dependency conflicts.

```bash
# Clone repository
git clone https://github.com/AIDC-AI/Pixelle-Video.git
cd Pixelle-Video

# Create config file
cp config.example.yaml config.yaml
# Edit config.yaml with your API keys

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Access running container for debugging
docker exec -it pixelle-video-web bash
```

The Docker setup includes:
- Base image: `python:3.11-slim` [Dockerfile:4]()
- System dependencies: ffmpeg, chromium, fonts-noto-cjk [Dockerfile:25-31]()
- Build argument `USE_CN_MIRROR` for China users [Dockerfile:8]()
- Separate API and Web services with health checks [docker-compose.yml:12-90]()

Alternatively, a Dev Container setup is provided for VS Code users, which automates the environment setup:

```json
// .devcontainer/devcontainer.json
{
  "name": "Pixelle-Video Codespace",
  "image": "mcr.microsoft.com/devcontainers/python:1-3.11",
  "forwardPorts": [8501],
  "postCreateCommand": ".devcontainer/postCreate.sh",
  "postStartCommand": ".devcontainer/postStart.sh",
  "remoteUser": "vscode"
}
```
The `postCreateCommand` executes `.devcontainer/postCreate.sh` [.devcontainer/devcontainer.json:5](), which installs system dependencies like `ffmpeg`, `fontconfig`, `fonts-liberation`, `fonts-noto-cjk`, and Python dependencies using `uv sync` [.devcontainer/postCreate.sh:28-52](). It also installs the Playwright Chromium browser for HTML template rendering [.devcontainer/postCreate.sh:55-56]().

The `postStartCommand` executes `.devcontainer/postStart.sh` [.devcontainer/devcontainer.json:6](), which launches the Pixelle-Video Web UI in the background [.devcontainer/postStart.sh:14-15]().

### Directory Structure for Development

```
pixelle-video/
├── pixelle_video/         # Core package source
│   ├── core/             # PixelleVideoCore, ComfyKit
│   ├── models/           # Pydantic data models
│   ├── services/         # LLMService, TTSService, MediaService
│   ├── pipelines/        # StandardPipeline, AssetBasedPipeline
│   └── utils/            # Helper utilities
├── web/                  # Streamlit Web UI (app.py)
│   └── components/       # UI component modules
├── api/                  # FastAPI REST API (app.py)
├── tests/                # Test suite (pytest)
├── templates/            # HTML frame templates
├── workflows/            # ComfyUI workflow JSON files
├── bgm/                  # Background music files
├── temp/                 # Runtime temp files (gitignored)
├── output/               # Generated videos (gitignored)
└── data/                 # Custom user resources (gitignored)
```

Files and directories excluded from version control are defined in [.gitignore:1-76](). Key exclusions:
- `config.yaml` - Contains sensitive API keys [.gitignore:58-59]()
- `temp/`, `output/`, `test_outputs/` - Generated content [.gitignore:47-49]()
- `data/` - Custom user resources [.gitignore:53-55]()
- `.venv/`, `venv/` - Virtual environments [.gitignore:12-16]()

Sources: [pyproject.toml:1-58](), [Dockerfile:1-84](), [docker-compose.yml:1-96](), [.gitignore:1-76](), [.devcontainer/devcontainer.json:1-8](), [.devcontainer/postCreate.sh:1-59](), [.devcontainer/postStart.sh:1-45]()

## Development Workflow Overview

```mermaid
flowchart TD
    Start["Developer Makes Changes"] --> LocalTest["Local Testing"]
    LocalTest --> Lint["Code Quality Check<br/>(ruff)"]
    Lint --> ManualTest["Manual Testing"]
    ManualTest --> Decision{"Tests Pass?"}
    Decision -->|No| Debug["Debug & Fix"]
    Debug --> LocalTest
    Decision -->|Yes| Commit["Commit Changes"]
    Commit --> Push["Push to Repository"]
    
    subgraph "Local Development Cycle"
        LocalTest
        Lint
        ManualTest
        Debug
    end
    
    subgraph "Code Quality Tools"
        RuffCheck["ruff check<br/>Linting"]
        RuffFormat["ruff format<br/>Formatting"]
        Lint --> RuffCheck
        Lint --> RuffFormat
    end
    
    subgraph "Testing Levels"
        UnitTests["Unit Tests<br/>pytest tests/"]
        IntegrationTests["Integration Tests<br/>Full Pipeline Tests"]
        LocalTest --> UnitTests
        LocalTest --> IntegrationTests
    end
    
    Push --> CI["CI/CD Pipeline<br/>(if configured)"]
```

Sources: [pyproject.toml:46-52](), [.gitignore:51-57]()

## Running Tests

### Test Configuration

The test suite is configured via pytest settings in [pyproject.toml:54-56]():
- **Asyncio mode**: `auto` - Automatically detects and runs async tests
- **Test paths**: `tests/` directory
- Test files must match the pattern `test_*.py`

### Executing Tests

```bash
# Run all tests
uv run pytest

# Run tests with verbose output
uv run pytest -v

# Run specific test file
uv run pytest tests/test_specific_feature.py

# Run tests matching pattern
uv run pytest -k "test_llm"

# Run tests with coverage (if pytest-cov installed)
uv run pytest --cov=pixelle_video --cov-report=html
```

### Test Organization

```mermaid
graph TB
    TestSuite["Test Suite<br/>tests/"]
    
    subgraph "Test Categories"
        UnitTests["Unit Tests<br/>Individual Components"]
        ServiceTests["Service Tests<br/>LLM, TTS, Media Services"]
        PipelineTests["Pipeline Tests<br/>End-to-End Workflows"]
        UtilTests["Utility Tests<br/>Helper Functions"]
    end
    
    TestSuite --> UnitTests
    TestSuite --> ServiceTests
    TestSuite --> PipelineTests
    TestSuite --> UtilTests
    
    subgraph "Test Artifacts"
        TestOutputs["test_outputs/<br/>Generated Files"]
        TempFiles["temp/<br/>Runtime Data"]
        Logs["*.log Files"]
    end
    
    PipelineTests -.generates.-> TestOutputs
    ServiceTests -.generates.-> TempFiles
    AllTests["All Tests"] -.generate.-> Logs
    
    UnitTests --> AllTests
    ServiceTests --> AllTests
    PipelineTests --> AllTests
    UtilTests --> AllTests
```

Test outputs are automatically cleaned up and excluded from version control via [.gitignore:51-57]().

Sources: [pyproject.toml:54-56](), [.gitignore:51-57]()

## Code Quality and Linting

### Ruff Configuration

Pixelle-Video uses Ruff for both linting and formatting. Configuration is defined in [pyproject.toml:46-52]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | 100 | Maximum line length |
| `target-version` | py311 | Python version compatibility |
| `select` | E, F, I | Error, pyflakes, import rules |
| `ignore` | E501 | Ignore line-too-long (handled by formatter) |

### Running Code Quality Checks

```bash
# Check code for linting issues
uv run ruff check .

# Auto-fix linting issues where possible
uv run ruff check --fix .

# Format code
uv run ruff format .

# Check specific directory
uv run ruff check pixelle_video/

# Show all violations including ignored ones
uv run ruff check --show-fixes .
```

### Pre-Commit Workflow

```mermaid
flowchart LR
    Edit["Edit Code Files"] --> Format["ruff format<br/>Auto-format Code"]
    Format --> Check["ruff check<br/>Lint Code"]
    Check --> Decision{"Issues Found?"}
    Decision -->|Yes| Fix["ruff check --fix<br/>Auto-fix Issues"]
    Fix --> Manual["Manual Review<br/>Remaining Issues"]
    Manual --> Edit
    Decision -->|No| Test["Run Tests<br/>uv run pytest"]
    Test --> Commit["git commit"]
    
    style Check fill:#fff,stroke:#333
    style Test fill:#fff,stroke:#333
    style Commit fill:#fff,stroke:#333
```

Sources: [pyproject.toml:46-52]()

## Development Servers

### Starting the Web UI (Streamlit)

The Web UI can be started for development and testing:

```bash
# Using convenience script (Unix/Linux/macOS)
./start_web.sh

# Using convenience script (Windows)
start_web.bat

# Direct command
uv run streamlit run web/app.py

# With custom port
uv run streamlit run web/app.py --server.port 8502
```

The Web UI starts on port 8501 by default. The startup scripts are defined in:
- [start_web.sh:1-9]() - Unix/Linux/macOS launcher
- [start_web.bat:1-42]() - Windows launcher with error handling for missing `uv`

**Web UI Entry Point:** [web/app.py]()

### Starting the API Server (FastAPI)

```bash
# Start FastAPI server with auto-reload
uv run uvicorn api.app:app --reload --port 8000

# With custom host (accessible from other machines)
uv run uvicorn api.app:app --reload --host 0.0.0.0 --port 8000

# Using the API app's built-in CLI
uv run python api/app.py --host 0.0.0.0 --port 8000
```

The `--reload` flag enables auto-reloading when code changes are detected, essential for development.

**API Entry Point:** [api/app.py]()

**API Documentation:** Once running, visit:
- Interactive docs: `http://localhost:8000/docs` (Swagger UI)
- Alternative docs: `http://localhost:8000/redoc` (ReDoc)
- Health check: `http://localhost:8000/health`

### Docker Development Servers

When using Docker Compose, both services start automatically:

```bash
# Start both Web and API services
docker-compose up -d

# View Web UI logs
docker-compose logs -f web

# View API logs
docker-compose logs -f api

# Restart specific service after code changes
docker-compose restart web
```

Service configuration in [docker-compose.yml:12-90]():
- **API service**: Port 8000, command defined at line 21
- **Web service**: Port 8501, command defined at line 59
- Both have health checks and auto-restart policies

Sources: [start_web.sh:1-9](), [start_web.bat:1-42](), [docker-compose.yml:12-90](), [api/__init__.py:1-18]()

## Development Testing Workflow

```mermaid
flowchart TD
    Start["Code Change"] --> Type{"Change Type"}
    
    Type -->|"Service Logic"| ServiceTest["Test Service in Isolation"]
    Type -->|"Pipeline Logic"| PipelineTest["Test Pipeline Flow"]
    Type -->|"UI/API"| InterfaceTest["Test UI/API Endpoint"]
    Type -->|"Utility"| UtilTest["Test Utility Function"]
    
    ServiceTest --> MockExternal["Mock External APIs<br/>(ComfyUI, LLM, TTS)"]
    PipelineTest --> UseTestConfig["Use Test Config<br/>config.yaml"]
    InterfaceTest --> RunLocally["Start Dev Server<br/>uv run streamlit/uvicorn"]
    UtilTest --> UnitTest["Write Unit Tests"]
    
    MockExternal --> Verify
    UseTestConfig --> Verify
    RunLocally --> Verify
    UnitTest --> Verify
    
    Verify{"Verification"}
    Verify --> CheckOutputs["Check Output Files<br/>test_outputs/"]
    Verify --> CheckLogs["Review Logs<br/>*.log files"]
    Verify --> VerifyData["Validate Data Models<br/>Storyboard, Frames"]
    
    CheckOutputs --> Pass{"Pass?"}
    CheckLogs --> Pass
    VerifyData --> Pass
    
    Pass -->|No| Debug["Debug"]
    Pass -->|Yes| Done["Complete"]
```

Sources: [.gitignore:51-57]()

## Debugging Strategies

### Logging and Debug Output

Pixelle-Video uses `loguru` for logging. Common debugging approaches:

```python
from loguru import logger

# Add debug logging to investigate issues
logger.debug(f"Processing frame {frame_index} with config: {frame_config}")

# Log service calls
logger.info(f"Calling LLM service with prompt length: {len(prompt)}")

# Log errors with context
try:
    result = await service.process()
except Exception as e:
    logger.exception(f"Failed to process: {e}")
```

Log files are excluded from version control via [.gitignore:48-49]().

### Debugging Workflow Issues

```mermaid
flowchart TB
    Issue["Issue Detected"] --> Category{"Issue Category"}
    
    Category -->|"Generation Fails"| CheckConfig["Check config.yaml<br/>Validate Settings"]
    Category -->|"Service Error"| CheckService["Check Service Logs<br/>API Credentials"]
    Category -->|"Output Wrong"| CheckTemplate["Check Template<br/>Check Workflow"]
    Category -->|"Performance"| CheckResource["Check Resources<br/>temp/, output/"]
    
    CheckConfig --> ConfigFiles["Review Config Files"]
    CheckService --> ServiceLogs["Review Service Responses"]
    CheckTemplate --> ResourceFiles["Review Template/Workflow"]
    CheckResource --> CleanTemp["Clean temp/ Directory"]
    
    ConfigFiles --> TraceExecution
    ServiceLogs --> TraceExecution
    ResourceFiles --> TraceExecution
    CleanTemp --> TraceExecution
    
    TraceExecution["Add Debug Logging<br/>logger.debug()"]
    TraceExecution --> ReRun["Re-run with Logging"]
    ReRun --> Analyze["Analyze Logs"]
    Analyze --> Fix["Apply Fix"]
```

### Common Debug Locations

| Issue Type | Files to Check | Debug Approach |
|------------|----------------|----------------|
| Configuration | `config.yaml`, `pixelle_video/models/config_schema.py` | Validate schema, check defaults |
| Service Failures | Service classes in `pixelle_video/services/` | Add logging, mock external calls |
| Pipeline Errors | Pipeline classes in `pixelle_video/pipelines/` | Check frame processing, state transitions |
| Template Issues | `templates/*.html`, `pixelle_video/services/html_frame_generator.py` | Inspect rendered HTML, check Jinja2 variables |
| Workflow Issues | `workflows/*.json`, `pixelle_video/services/comfy_base.py` | Validate JSON, test workflow resolution |

Sources: [.gitignore:48-49](), [.gitignore:60-63]()

## Working with Temporary Files

### Temporary File Structure

```mermaid
graph TB
    TempRoot["temp/ Directory"]
    
    subgraph "Task Directories"
        TaskDir["temp/task_{uuid}/"]
        FramesDir["frames/"]
        TaskDir --> FramesDir
    end
    
    subgraph "Frame Assets"
        AudioFiles["audio_{index}.mp3<br/>TTS Output"]
        ImageFiles["image_{index}.png<br/>Generated Images"]
        VideoSegs["segment_{index}.mp4<br/>Video Segments"]
    end
    
    TempRoot --> TaskDir
    FramesDir --> AudioFiles
    FramesDir --> ImageFiles
    FramesDir --> VideoSegs
    
    subgraph "Development Notes"
        GitIgnore[".gitignore<br/>temp/ excluded"]
        Cleanup["Cleanup After Testing<br/>Prevents Disk Bloat"]
    end
    
    TempRoot -.ignored by.-> GitIgnore
    TaskDir -.manual.-> Cleanup
```

During development, temporary files accumulate in `temp/`. These are excluded from version control via [.gitignore:60-63](). Clean them periodically:

```bash
# Remove all temp files
rm -rf temp/*

# Remove specific task directory
rm -rf temp/task_<uuid>

# Clean test outputs
rm -rf test_outputs/*
```

Sources: [.gitignore:60-63](), [.gitignore:51-57]()

## Testing Different Components

### Testing Service Integrations

When testing service adapters, mock external API calls to avoid costs and rate limits:

```python
# Example test pattern for service testing
import pytest
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_llm_service():
    """Test LLM service with mocked API."""
    with patch('openai.AsyncOpenAI') as mock_client:
        # Setup mock
        mock_client.return_value.chat.completions.create = AsyncMock(
            return_value={"choices": [{"message": {"content": "test"}}]}
        )
        
        # Test service
        from pixelle_video.services.llm_service import LLMService
        service = LLMService()
        result = await service.generate_completion("test prompt")
        
        assert result is not None
```

### Testing Pipeline Execution

For pipeline tests, use a minimal configuration:

```python
# Example pipeline test pattern
@pytest.mark.asyncio
async def test_standard_pipeline():
    """Test standard pipeline with test config."""
    from pixelle_video.pipelines.standard import StandardPipeline
    from pixelle_video.models.config_schema import StoryboardConfig
    
    # Create test config
    config = StoryboardConfig(
        topic="Test Topic",
        num_scenes=2,
        # ... minimal config
    )
    
    pipeline = StandardPipeline()
    result = await pipeline.generate(config)
    
    assert result.success
    assert len(result.storyboard.frames) == 2
```

Sources: [pyproject.toml:54-56]()

## Development Best Practices

### Code Organization Principles

| Principle | Description | Example |
|-----------|-------------|---------|
| Separation of Concerns | Keep services, models, and pipelines separate | Services in `services/`, models in `models/` |
| Type Hints | Use Pydantic models and type annotations | All data models extend `BaseModel` |
| Async/Await | Use async for I/O operations | Service calls use `async def` |
| Configuration-Driven | Externalize settings to config | Read from `config.yaml` via `ConfigManager` |
| Error Handling | Use proper exception handling | Wrap external calls in try/except |

### Testing Best Practices

1. **Isolate External Dependencies**: Mock ComfyUI, LLM, TTS services
2. **Use Test Configurations**: Create minimal configs for faster tests
3. **Clean Up After Tests**: Remove generated files in teardown
4. **Test Edge Cases**: Empty inputs, missing configs, API failures
5. **Async Test Support**: Use `@pytest.mark.asyncio` for async tests

### Git Workflow

Files to never commit (enforced by [.gitignore:1-76]()):
- `config.yaml` - Contains API keys and sensitive data
- `temp/`, `output/` - Generated content
- `test_outputs/` - Test artifacts
- `*.log` - Log files
- `data/` - Custom user resources

Sources: [.gitignore:1-76](), [pyproject.toml:54-56]()

## Contribution Guidelines

### Code Style Standards

All code contributions must follow these standards:

1. **Python Version**: Python 3.11+ [pyproject.toml:8]()
2. **Line Length**: Maximum 100 characters [pyproject.toml:47]()
3. **Linting**: Must pass `ruff check` without errors
4. **Formatting**: Use `ruff format` for code formatting
5. **Type Hints**: Use type annotations for function signatures
6. **Docstrings**: Document all public functions and classes

### Contribution Workflow

```mermaid
flowchart TD
    Fork["Fork Repository"] --> Clone["Clone Fork Locally"]
    Clone --> Branch["Create Feature Branch<br/>git checkout -b feature/my-feature"]
    Branch --> Develop["Make Code Changes"]
    
    Develop --> Format["Run ruff format"]
    Format --> Lint["Run ruff check --fix"]
    Lint --> Test["Run pytest"]
    
    Test --> Pass{"All Pass?"}
    Pass -->|No| Debug["Debug Issues"]
    Debug --> Develop
    
    Pass -->|Yes| Commit["Commit Changes<br/>git commit -m 'feat: description'"]
    Commit --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
    
    style Format fill:#f9f,stroke:#333
    style Lint fill:#f9f,stroke:#333
    style Test fill:#f9f,stroke:#333
```

### Commit Message Convention

Follow conventional commit format:

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `refactor:` - Code refactoring
- `test:` - Test additions or modifications
- `chore:` - Maintenance tasks

Example:
```bash
git commit -m "feat: add support for custom TTS models"
git commit -m "fix: resolve ComfyUI workflow resolution issue"
git commit -m "docs: update template customization guide"
```

### Pre-Commit Checklist

Before submitting a pull request:

- [ ] Code passes `ruff check .` without errors
- [ ] Code formatted with `ruff format .`
- [ ] All tests pass with `uv run pytest`
- [ ] New features include tests
- [ ] Documentation updated if needed
- [ ] No sensitive data in commits (API keys, passwords)
- [ ] `config.yaml` not committed (use `config.example.yaml`)

### Documentation Updates

When adding features that affect user-facing functionality:

1. Update relevant wiki pages (this documentation)
2. Update FAQ files if applicable: [docs/en/faq.md](), [docs/zh/faq.md]()
3. Add examples to [README.md]() or [README_EN.md]()
4. Update API documentation in docstrings

Documentation is auto-deployed via GitHub Actions when merged to `main` [docs.yml:1-46]().

Sources: [pyproject.toml:46-52](), [.gitignore:58-59](), [docs/en/faq.md:1-88](), [docs/zh/faq.md:1-88](), [.github/workflows/docs.yml:1-46]()

## CI/CD Integration

### Automated Documentation Deployment

Documentation is automatically built and deployed using MkDocs Material. The CI/CD pipeline ensures that documentation stays synchronized with code changes.

**Deployment Trigger Paths:**
- Documentation source changes (`docs/**`) [docs.yml:8]()
- `mkdocs.yml` changes [docs.yml:9]()
- `.github/workflows/docs.yml` changes [docs.yml:10]()
- Pushes to `main` branch [docs.yml:6]()
- Manual trigger via `workflow_dispatch` [docs.yml:11]()

**Build Environment:**
- Python 3.12 [docs.yml:28]()
- MkDocs Material theme [requirements-docs.txt:4]()
- Pip dependency caching for faster builds [docs.yml:30-36]()
- Deploys to GitHub Pages using `mkdocs gh-deploy --force` [docs.yml:43]()

Sources: [requirements-docs.txt:1-7](), [.github/workflows/docs.yml:1-46]()

## Troubleshooting Development Issues

### Common Development Problems

| Problem | Cause | Solution |
|---------|-------|----------|
| Import errors | Incorrect Python path | Use `uv run` to execute commands |
| Dependency conflicts | Outdated lockfile | Run `uv sync` to update dependencies |
| Tests fail inconsistently | Shared state between tests | Ensure proper test isolation, clean `temp/` |
| Linting errors | Code style violations | Run `ruff check --fix` and `ruff format` |
| Streamlit crashes | Port already in use | Kill process on port 8501 or use different port |
| API server issues | Config not loaded | Ensure `config.yaml` exists with valid settings |
| Missing system deps | FFmpeg/Chromium not installed | Install via package manager or use Docker |
| Docker mount issues | `config.yaml` is directory | Remove directory, create file [docker-start.sh:10-14]() |
| Windows script fails | `uv` not installed | Follow error message instructions [start_web.bat:9-40]() |

### Docker-Specific Issues

```mermaid
flowchart TD
    Issue["Docker Issue"] --> Type{"Issue Type"}
    
    Type -->|"Service Won't Start"| CheckLogs["Check Container Logs<br/>docker-compose logs -f"]
    Type -->|"Mount Issues"| CheckVolumes["Check Volume Mounts<br/>docker-compose.yml:24-31"]
    Type -->|"Network Issues"| CheckPorts["Check Port Bindings<br/>8000, 8501"]
    Type -->|"Build Fails"| CheckMirrors["Try China Mirrors<br/>USE_CN_MIRROR=true"]
    
    CheckLogs --> Health["Check Health Status<br/>docker-compose ps"]
    CheckVolumes --> Recreate["Recreate Containers<br/>docker-compose up --force-recreate"]
    CheckPorts --> KillProcess["Kill Conflicting Process<br/>lsof -i :8501"]
    CheckMirrors --> RebuildImage["Rebuild Image<br/>docker-compose build --no-cache"]
    
    Health --> Resolve
    Recreate --> Resolve
    KillProcess --> Resolve
    RebuildImage --> Resolve
    
    Resolve["Issue Resolved"]
```

### Environment Reset

If the development environment becomes corrupted:

```bash
# Native Development Reset
rm -rf .venv/
rm -rf ~/.cache/uv/
uv sync
uv run pytest --version
uv run streamlit --version

# Docker Development Reset
docker-compose down -v  # Remove containers and volumes
docker system prune -a  # Clean up unused images
docker-compose build --no-cache  # Rebuild from scratch
docker-compose up -d
```

### Windows-Specific Issues

The Windows startup script [start_web.bat:9-40]() provides helpful error messages when `uv` is not installed:

```batch
if errorlevel 1 (
    echo [ERROR] Failed to Start
    echo Please download the ONE-CLICK PACKAGE from:
    echo https://github.com/AIDC-AI/Pixelle-Video/releases
    echo.
    echo For Developers:
    echo   1. Install uv: https://docs.astral.sh/uv/
    echo   2. Run: uv sync
)
```

Sources: [pyproject.toml:1-58](), [.gitignore:60-63](), [docker-start.sh:10-14](), [start_web.bat:9-40](), [docker-compose.yml:24-31]()

## Performance Profiling

### Profiling Video Generation

To identify performance bottlenecks:

```python
import time
from loguru import logger

# Add timing to pipeline stages
start_time = time.time()
await frame_processor.process_frame(frame)
elapsed = time.time() - start_time
logger.debug(f"Frame processing took {elapsed:.2f}s")
```

### Memory Monitoring

Monitor memory usage during development:

```bash
# Monitor Python process memory
ps aux | grep streamlit
ps aux | grep uvicorn

# Use memory profiler (if installed)
uv run python -m memory_profiler script.py
```

Sources: [pyproject.toml:54-56]()

This testing and development workflow provides the foundation for contributing to Pixelle-Video. For extending functionality, see the component-specific developer guides: [Creating Custom Pipelines](#7.2), [Creating Custom Templates](#7.3), [Creating Custom ComfyUI Workflows](#7.4), and [Service Integration](#7.5).

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/video.py](api/schemas/video.py)
- [config.example.yaml](config.example.yaml)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This page provides an overview of the comprehensive reference documentation for Pixelle-Video. The reference documentation is organized into five main areas covering configuration schemas, REST APIs, data models, utility functions, and environment variables. Use this page as a starting point to locate specific technical specifications, API contracts, and data structure definitions.

For implementation guides and tutorials, see [Getting Started](#2) and [Developer Guide](#7). For architectural concepts, see [Architecture](#3).

## Purpose and Scope

The Reference section serves as the authoritative technical specification for all programmatic interfaces, data structures, and configuration options in Pixelle-Video. This documentation is intended for:

- **API Consumers**: REST API endpoint specifications with request/response schemas
- **Configuration Administrators**: Complete configuration option reference with validation rules
- **Extension Developers**: Data model schemas and utility function APIs
- **System Integrators**: Environment variable reference and runtime configuration

Each subsection focuses on a specific aspect of the system:

| Section | Coverage | Primary Use Case |
|---------|----------|------------------|
| [Configuration Schema](#8.1) | `config.yaml` options, Pydantic models, validation rules | Configure LLM, ComfyUI, templates, and defaults |
| [REST API Reference](#8.2) | All `/api/*` endpoints with request/response schemas | Build integrations, call services programmatically |
| [Data Model Reference](#8.3) | `Storyboard`, `StoryboardFrame`, `VideoGenerationResult` classes | Understand data structures, extend pipelines |
| [Utility Functions Reference](#8.4) | Helper modules: `os_util`, `template_util`, `content_generators`, `tts_util`, `llm_util` | Use utility functions in custom code |
| [Environment Variables](#8.5) | Runtime configuration via environment | Deploy in containers, CI/CD, production |

## Reference Documentation Structure

The following diagram shows how reference documentation is organized and the relationships between different specification areas:

**Diagram: Reference Documentation Organization**

```mermaid
graph TB
    subgraph "Configuration Reference"
        ConfigSchema["Config Schema<br/>pixelle_video/config/schema.py"]
        ConfigExample["Example Config<br/>config.example.yaml"]
        ConfigManager["Config Manager API<br/>pixelle_video/config/manager.py"]
    end
    
    subgraph "API Reference"
        APIApp["FastAPI App<br/>api/app.py"]
        APIRouters["API Routers<br/>api/routers/*.py"]
        APISchemas["Request/Response Schemas<br/>api/schemas/*.py"]
    end
    
    subgraph "Data Model Reference"
        StoryboardModels["Storyboard Models<br/>pixelle_video/models/storyboard.py"]
        ProgressModels["Progress Models<br/>pixelle_video/models/progress.py"]
        ConfigModels["Config Models<br/>pixelle_video/config/schema.py"]
    end
    
    subgraph "Utility Reference"
        OSUtil["OS Utilities<br/>pixelle_video/utils/os_util.py"]
        TemplateUtil["Template Utilities<br/>pixelle_video/utils/template_util.py"]
        ContentGen["Content Generators<br/>pixelle_video/utils/content_generators.py"]
        LLMUtil["LLM Utilities<br/>pixelle_video/utils/llm_util.py"]
    end
    
    subgraph "Environment Reference"
        EnvVars["Environment Variables<br/>Runtime Configuration"]
    end
    
    ConfigSchema -.example.-> ConfigExample
    ConfigSchema -.used by.-> ConfigManager
    
    APIApp --> APIRouters
    APIRouters --> APISchemas
    APISchemas -.uses.-> StoryboardModels
    APISchemas -.uses.-> ConfigModels
    
    APIRouters -.uses.-> OSUtil
    APIRouters -.uses.-> TemplateUtil
    APIRouters -.uses.-> LLMUtil
    
    EnvVars -.overrides.-> ConfigManager
```

**Sources:**
- [pixelle_video/config/schema.py:1-111]()
- [config.example.yaml:1-66]()
- [pixelle_video/config/manager.py:1-159]()
- [api/schemas/video.py:1-117]()
- [api/schemas/frame.py:1-69]()
- [api/routers/video.py:1-186]()
- [api/routers/frame.py:1-161]()
- [api/routers/resources.py:1-230]()
- [pixelle_video/utils/llm_util.py:1-107]()

## Quick Reference: Common Tasks

This table maps common development tasks to the relevant reference sections:

| Task | Reference Section | Key Files |
|------|------------------|-----------|
| Configure LLM provider | [Configuration Schema](#8.1) | `config.yaml` → `llm.*` |
| Configure ComfyUI workflows | [Configuration Schema](#8.1) | `config.yaml` → `comfyui.*` |
| Call video generation API | [REST API Reference](#8.2) | `POST /api/video/generate/async` |
| Understand storyboard structure | [Data Model Reference](#8.3) | `Storyboard`, `StoryboardFrame` classes |
| Find available templates | [Utility Functions Reference](#8.4) | `template_util.get_all_templates_with_info()` |
| Override config in Docker | [Environment Variables](#8.5) | `PIXELLE_*` environment variables |
| List available workflows | [REST API Reference](#8.2) | `GET /api/resources/workflows/*` |
| Parse template dimensions | [Utility Functions Reference](#8.4) | `template_util.parse_template_size()` |
| Test LLM connection | [Utility Functions Reference](#8.4) | `llm_util.test_llm_connection()` |

## Configuration to Code Mapping

The following diagram shows how configuration in `config.yaml` maps to Python code entities:

**Diagram: Configuration Schema to Code Entity Mapping**

```mermaid
graph LR
    subgraph "config.yaml Structure"
        YAMLRoot["config.yaml"]
        YAMLLLM["llm:<br/>api_key, base_url, model"]
        YAMLComfy["comfyui:<br/>comfyui_url, runninghub_api_key"]
        YAMLTTS["comfyui.tts:<br/>inference_mode, local, comfyui"]
        YAMLImage["comfyui.image:<br/>default_workflow, prompt_prefix"]
        YAMLVideo["comfyui.video:<br/>default_workflow, prompt_prefix"]
        YAMLTemplate["template:<br/>default_template"]
        
        YAMLRoot --> YAMLLLM
        YAMLRoot --> YAMLComfy
        YAMLComfy --> YAMLTTS
        YAMLComfy --> YAMLImage
        YAMLComfy --> YAMLVideo
        YAMLRoot --> YAMLTemplate
    end
    
    subgraph "Pydantic Schema Classes"
        PydanticConfig["PixelleVideoConfig<br/>pixelle_video/config/schema.py:91-111"]
        PydanticLLM["LLMConfig<br/>pixelle_video/config/schema.py:22-27"]
        PydanticComfy["ComfyUIConfig<br/>pixelle_video/config/schema.py:71-80"]
        PydanticTTS["TTSSubConfig<br/>pixelle_video/config/schema.py:40-51"]
        PydanticTTSLocal["TTSLocalConfig<br/>pixelle_video/config/schema.py:29-34"]
        PydanticTTSComfy["TTSComfyUIConfig<br/>pixelle_video/config/schema.py:36-39"]
        PydanticImage["ImageSubConfig<br/>pixelle_video/config/schema.py:53-60"]
        PydanticVideo["VideoSubConfig<br/>pixelle_video/config/schema.py:62-69"]
        PydanticTemplate["TemplateConfig<br/>pixelle_video/config/schema.py:83-89"]
        
        PydanticConfig --> PydanticLLM
        PydanticConfig --> PydanticComfy
        PydanticComfy --> PydanticTTS
        PydanticTTS --> PydanticTTSLocal
        PydanticTTS --> PydanticTTSComfy
        PydanticComfy --> PydanticImage
        PydanticComfy --> PydanticVideo
        PydanticConfig --> PydanticTemplate
    end
    
    subgraph "Runtime Access"
        ConfigMgr["ConfigManager<br/>pixelle_video/config/manager.py:25-172"]
        CoreService["PixelleVideoCore<br/>pixelle_video/core.py"]
    end
    
    YAMLLLM -.parsed as.-> PydanticLLM
    YAMLComfy -.parsed as.-> PydanticComfy
    YAMLTTS -.parsed as.-> PydanticTTS
    YAMLImage -.parsed as.-> PydanticImage
    YAMLVideo -.parsed as.-> PydanticVideo
    YAMLTemplate -.parsed as.-> PydanticTemplate
    
    PydanticConfig -.managed by.-> ConfigMgr
    ConfigMgr -.used by.-> CoreService
```

**Sources:**
- [pixelle_video/config/schema.py:22-111]()
- [pixelle_video/config/manager.py:25-172]()
- [config.example.yaml:1-66]()

## REST API Organization

The FastAPI application exposes services through a structured router system:

**Diagram: API Router to Module Mapping**

```mermaid
graph TB
    subgraph "FastAPI Application"
        AppRoot["FastAPI app<br/>api/app.py:82-109"]
    end
    
    subgraph "API Routers - Basic Services"
        HealthRouter["/health<br/>api/routers/health.py"]
        LLMRouter["/api/llm<br/>api/routers/llm.py"]
        TTSRouter["/api/tts<br/>api/routers/tts.py"]
        ImageRouter["/api/image<br/>api/routers/image.py"]
    end
    
    subgraph "API Routers - Video Generation"
        ContentRouter["/api/content<br/>api/routers/content.py"]
        VideoRouter["/api/video<br/>api/routers/video.py"]
        FrameRouter["/api/frame<br/>api/routers/frame.py"]
        TasksRouter["/api/tasks<br/>api/routers/tasks.py"]
    end
    
    subgraph "API Routers - Resources"
        FilesRouter["/api/files<br/>api/routers/files.py"]
        ResourcesRouter["/api/resources<br/>api/routers/resources.py"]
    end
    
    subgraph "Request/Response Schemas"
        VideoGenerateRequest["VideoGenerateRequest<br/>api/schemas/video.py:20-86"]
        VideoGenerateResponse["VideoGenerateResponse<br/>api/schemas/video.py:102-109"]
        FrameRenderRequest["FrameRenderRequest<br/>api/schemas/frame.py:20-38"]
        TemplateParamsResponse["TemplateParamsResponse<br/>api/schemas/frame.py:59-68"]
        WorkflowListResponse["WorkflowListResponse<br/>api/schemas/resources.py:36-39"]
        TemplateListResponse["TemplateListResponse<br/>api/schemas/resources.py:58-61"]
    end
    
    AppRoot --> HealthRouter
    AppRoot --> LLMRouter
    AppRoot --> TTSRouter
    AppRoot --> ImageRouter
    AppRoot --> ContentRouter
    AppRoot --> VideoRouter
    AppRoot --> FrameRouter
    AppRoot --> TasksRouter
    AppRoot --> FilesRouter
    AppRoot --> ResourcesRouter
    
    VideoRouter -.uses.-> VideoGenerateRequest
    VideoRouter -.uses.-> VideoGenerateResponse
    FrameRouter -.uses.-> FrameRenderRequest
    FrameRouter -.uses.-> TemplateParamsResponse
    ResourcesRouter -.uses.-> WorkflowListResponse
    ResourcesRouter -.uses.-> TemplateListResponse
```

**Sources:**
- [api/routers/video.py:1-186]()
- [api/routers/frame.py:1-161]()
- [api/routers/resources.py:1-230]()
- [api/schemas/video.py:20-117]()
- [api/schemas/frame.py:20-69]()
- [api/schemas/resources.py:36-61]()

## Data Model Hierarchy

The core data structures follow a hierarchical design pattern:

**Diagram: Core Data Model Relationships**

```mermaid
graph TB
    subgraph "Video Generation Result"
        VGResult["VideoGenerationResult<br/>pixelle_video/models/storyboard.py:134-141"]
    end
    
    subgraph "Storyboard Container"
        SB["Storyboard<br/>pixelle_video/models/storyboard.py:92-131"]
        SBConfig["StoryboardConfig<br/>pixelle_video/models/storyboard.py:23-53"]
        ContentMeta["ContentMetadata<br/>pixelle_video/models/storyboard.py:80-89"]
    end
    
    subgraph "Frame Level Data"
        SBFrame["StoryboardFrame<br/>pixelle_video/models/storyboard.py:56-77"]
    end
    
    subgraph "File Paths in Frame"
        AudioPath["audio_path"]
        MediaType["media_type: 'image' | 'video'"]
        ImagePath["image_path"]
        VideoPath["video_path"]
        ComposedPath["composed_image_path"]
        SegmentPath["video_segment_path"]
    end
    
    VGResult -->|"contains"| SB
    VGResult -->|"references"| FinalVideo["final_video_path"]
    
    SB -->|"contains 1"| SBConfig
    SB -->|"contains 0-1"| ContentMeta
    SB -->|"contains N"| SBFrame
    
    SBFrame --> AudioPath
    SBFrame --> MediaType
    SBFrame --> ImagePath
    SBFrame --> VideoPath
    SBFrame --> ComposedPath
    SBFrame --> SegmentPath
    
    SBConfig -.configures.-> TaskID["task_id"]
    SBConfig -.configures.-> VideoFPS["video_fps"]
    SBConfig -.configures.-> TTSMode["tts_inference_mode"]
    SBConfig -.configures.-> FrameTemplate["frame_template"]
```

**Sources:**
- [pixelle_video/models/storyboard.py:23-141]()

## Common Configuration Patterns

Quick reference for frequently used configuration patterns:

### LLM Provider Configuration

```yaml
# OpenAI
llm:
  api_key: "sk-..."
  base_url: "https://api.openai.com/v1"
  model: "gpt-4o"

# Qwen (Alibaba)
llm:
  api_key: "sk-..."
  base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
  model: "qwen-max"

# Local Ollama
llm:
  api_key: "ollama"
  base_url: "http://localhost:11434/v1"
  model: "llama3.2"
```

**Sources:**
- [config.example.yaml:9-18]()
- [pixelle_video/config/schema.py:22-27]()

### ComfyUI Deployment Configuration

```yaml
# Local ComfyUI
comfyui:
  comfyui_url: "http://127.0.0.1:8188"
  image:
    default_workflow: "selfhost/image_flux.json"
  video:
    default_workflow: "selfhost/video_wan2.1.json"

# Cloud RunningHub
comfyui:
  runninghub_api_key: "rh_..."
  image:
    default_workflow: "runninghub/image_flux.json"
  video:
    default_workflow: "runninghub/video_wan2.1_fusionx.json"
```

**Sources:**
- [config.example.yaml:20-49]()
- [pixelle_video/config/schema.py:71-80]()

### TTS Mode Configuration

```yaml
# Local Edge TTS (free)
comfyui:
  tts:
    inference_mode: "local"
    local:
      voice: "zh-CN-YunjianNeural"
      speed: 1.2

# ComfyUI TTS (voice cloning)
comfyui:
  tts:
    inference_mode: "comfyui"
    default_workflow: "selfhost/tts_index.json"
```

**Sources:**
- [config.example.yaml:27-29]()
- [pixelle_video/config/schema.py:29-51]()

## API Endpoint Categories

REST API endpoints are organized by functional area:

| Category | Endpoints | Description |
|----------|-----------|-------------|
| **Health** | `GET /health` | Service health check |
| **LLM** | `POST /api/llm/chat` | Direct LLM completion |
| **TTS** | `POST /api/tts/synthesize` | Text-to-speech synthesis |
| **Image** | `POST /api/image/generate` | AI image generation |
| **Content** | `POST /api/content/narration`<br/>`POST /api/content/image-prompts` | LLM-powered content generation |
| **Video** | `POST /api/video/generate/sync`<br/>`POST /api/video/generate/async` | End-to-end video generation |
| **Frame** | `POST /api/frame/render`<br/>`GET /api/frame/template/params` | Single frame rendering and template parameter discovery |
| **Tasks** | `GET /api/tasks/{task_id}`<br/>`GET /api/tasks/{task_id}/status` | Async task management |
| **Files** | `GET /api/files/{path}` | Static file serving |
| **Resources** | `GET /api/resources/workflows/*`<br/>`GET /api/resources/templates`<br/>`GET /api/resources/bgm` | Resource discovery |

**Sources:**
- [api/routers/video.py:88-186]()
- [api/routers/frame.py:28-161]()
- [api/routers/resources.py:38-230]()

## Configuration Manager API Methods

The `ConfigManager` singleton provides runtime configuration access:

| Method | Purpose | Example |
|--------|---------|---------|
| `config_manager.config` | Access typed config | `config_manager.config.llm.api_key` |
| `config_manager.update(dict)` | Update configuration | `config_manager.update({"llm": {"api_key": "new"}})` |
| `config_manager.save()` | Persist to `config.yaml` | `config_manager.save()` |
| `config_manager.reload()` | Reload from file | `config_manager.reload()` |
| `config_manager.validate()` | Check completeness | `if config_manager.validate(): ...` |
| `config_manager.get_llm_config()` | Get LLM config dict | Returns `{"api_key": ..., "base_url": ..., "model": ...}` |
| `config_manager.set_llm_config()` | Set LLM config | `set_llm_config(api_key, base_url, model)` |
| `config_manager.get_comfyui_config()` | Get ComfyUI config dict | Returns nested dict with tts/image/video configs |
| `config_manager.set_comfyui_config()` | Set ComfyUI global config | `set_comfyui_config(comfyui_url=..., runninghub_api_key=...)` |

**Sources:**
- [pixelle_video/config/manager.py:25-172]()
- [pixelle_video/config/manager.py:101-107]()
- [pixelle_video/config/manager.py:109-126]()
- [pixelle_video/config/manager.py:128-145]()
- [pixelle_video/config/manager.py:147-172]()
- [web/components/settings.py:21-22]()

## Utility Function Categories

Utility modules provide helper functions organized by purpose:

**Diagram: Utility Module Organization**

```mermaid
graph LR
    subgraph "Path & File Utilities"
        OSUtil["os_util.py"]
        GetRoot["get_root_path()"]
        GetData["get_data_path()"]
        GetOutput["get_output_path()"]
        ListRes["list_resource_files()"]
        
        OSUtil --> GetRoot
        OSUtil --> GetData
        OSUtil --> GetOutput
        OSUtil --> ListRes
    end
    
    subgraph "Template Utilities"
        TemplateUtil["template_util.py"]
        ParseSize["parse_template_size()"]
        GetType["get_template_type()"]
        ResolvePath["resolve_template_path()"]
        GetAll["get_all_templates_with_info()"]
        
        TemplateUtil --> ParseSize
        TemplateUtil --> GetType
        TemplateUtil --> ResolvePath
        TemplateUtil --> GetAll
    end
    
    subgraph "Content Generators"
        ContentGen["content_generators.py"]
        GenNarration["generate_narration()"]
        GenImagePrompts["generate_image_prompts()"]
        GenVideoPrompts["generate_video_prompts()"]
        
        ContentGen --> GenNarration
        ContentGen --> GenImagePrompts
        ContentGen --> GenVideoPrompts
    end

    subgraph "LLM Utilities"
        LLMUtil["llm_util.py"]
        FetchModels["fetch_available_models()"]
        TestLLMConn["test_llm_connection()"]

        LLMUtil --> FetchModels
        LLMUtil --> TestLLMConn
    end
```

**Sources:**
- [pixelle_video/utils/os_util.py]() (referenced in [api/routers/resources.py:32]())
- [pixelle_video/utils/template_util.py]() (referenced in [api/routers/frame.py:23]())
- [pixelle_video/utils/content_generators.py]() (referenced in system)
- [pixelle_video/utils/llm_util.py:1-107]()

## StoryboardFrame Field Reference

Complete field reference for `StoryboardFrame` showing data flow:

| Field | Type | Purpose | Set During Phase |
|-------|------|---------|------------------|
| `index` | `int` | Frame sequence number | Narration generation |
| `narration` | `str` | Text to speak | Narration generation |
| `image_prompt` | `str` | Media generation prompt | Prompt generation |
| `audio_path` | `Optional[str]` | Generated audio file | TTS synthesis |
| `media_type` | `Optional[str]` | `"image"` or `"video"` or `None` | Media generation |
| `image_path` | `Optional[str]` | Original image file | Image generation |
| `video_path` | `Optional[str]` | Original video file | Video generation |
| `composed_image_path` | `Optional[str]` | Frame with subtitles | Frame composition |
| `video_segment_path` | `Optional[str]` | Final segment file | Segment creation |
| `duration` | `float` | Segment duration (seconds) | From audio/video |
| `created_at` | `datetime` | Creation timestamp | Auto-set |

**Sources:**
- [pixelle_video/models/storyboard.py:56-77]()

## Navigation to Detailed References

For detailed specifications of each reference area, see:

- **[Configuration Schema](#8.1)** - Complete `config.yaml` reference with all options, defaults, and validation rules
- **[REST API Reference](#8.2)** - All endpoints with request/response schemas and examples
- **[Data Model Reference](#8.3)** - Complete Pydantic model specifications
- **[Utility Functions Reference](#8.4)** - Helper function APIs and usage patterns
- **[Environment Variables](#8.5)** - Runtime environment configuration

For implementation guides using these references, see [Developer Guide](#7).

---

# Page: Configuration Schema

# Configuration Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.yaml](config.example.yaml)
- [docs/en/reference/config-schema.md](docs/en/reference/config-schema.md)
- [docs/en/user-guide/workflows.md](docs/en/user-guide/workflows.md)
- [docs/zh/reference/config-schema.md](docs/zh/reference/config-schema.md)
- [docs/zh/user-guide/workflows.md](docs/zh/user-guide/workflows.md)
- [pixelle_video/config/loader.py](pixelle_video/config/loader.py)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This page provides complete reference documentation for Pixelle-Video's configuration schema, including all available options, default values, validation rules, and Pydantic model structure. For instructions on basic configuration setup, see [Configuration Basics](#2.3). For runtime configuration management implementation details, see [Configuration Management](#5.1).

## Configuration File Location

Configuration is stored in `config.yaml` at the project root. A template is provided at [config.example.yaml:1-66]().

**Sources:** [config.example.yaml:1-66]()

---

## Schema Architecture

The configuration system uses Pydantic models for type-safe validation and structured data access. The schema is defined in [pixelle_video/config/schema.py:1-111]().

### Schema Class Hierarchy

```mermaid
graph TB
    PixelleVideoConfig["PixelleVideoConfig<br/>(Root)"]
    
    LLMConfig["LLMConfig"]
    ComfyUIConfig["ComfyUIConfig"]
    TemplateConfig["TemplateConfig"]
    
    TTSSubConfig["TTSSubConfig"]
    ImageSubConfig["ImageSubConfig"]
    VideoSubConfig["VideoSubConfig"]
    
    TTSLocalConfig["TTSLocalConfig"]
    TTSComfyUIConfig["TTSComfyUIConfig"]
    
    PixelleVideoConfig --> LLMConfig
    PixelleVideoConfig --> ComfyUIConfig
    PixelleVideoConfig --> TemplateConfig
    
    ComfyUIConfig --> TTSSubConfig
    ComfyUIConfig --> ImageSubConfig
    ComfyUIConfig --> VideoSubConfig
    
    TTSSubConfig --> TTSLocalConfig
    TTSSubConfig --> TTSComfyUIConfig
    
    class PixelleVideoConfig root
    classDef root fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [pixelle_video/config/schema.py:22-110]()

---

## Top-Level Schema: PixelleVideoConfig

The root configuration model defined at [pixelle_video/config/schema.py:88-110]().

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `project_name` | `str` | `"Pixelle-Video"` | Project identifier |
| `llm` | `LLMConfig` | `LLMConfig()` | LLM configuration object |
| `comfyui` | `ComfyUIConfig` | `ComfyUIConfig()` | ComfyUI configuration object |
| `template` | `TemplateConfig` | `TemplateConfig()` | Template configuration object |

### Methods

- `is_llm_configured() -> bool`: Check if LLM has valid `api_key`, `base_url`, and `model` [pixelle_video/config/schema.py:98-104]()
- `validate_required() -> bool`: Validate required configuration (currently same as `is_llm_configured()`) [pixelle_video/config/schema.py:106-108]()
- `to_dict() -> dict`: Convert to dictionary using `model_dump()` [pixelle_video/config/schema.py:110-112]()

**YAML Example:**

```yaml
project_name: Pixelle-Video

llm:
  # ... LLM configuration

comfyui:
  # ... ComfyUI configuration

template:
  # ... Template configuration
```

**Sources:** [pixelle_video/config/schema.py:88-112](), [config.example.yaml:5]()

---

## LLM Configuration: LLMConfig

Defines the Large Language Model provider configuration at [pixelle_video/config/schema.py:22-26]().

### Fields

| Field | Type | Default | Validation | Description |
|-------|------|---------|------------|-------------|
| `api_key` | `str` | `""` | - | LLM API Key (required for operation) |
| `base_url` | `str` | `""` | - | LLM API Base URL endpoint |
| `model` | `str` | `""` | - | LLM Model identifier |

### Common Presets

The following presets are documented in [config.example.yaml:14-18]():

| Provider | base_url | model | Notes |
|----------|----------|-------|-------|
| Qwen Max | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-max` | Alibaba Cloud |
| OpenAI GPT-4o | `https://api.openai.com/v1` | `gpt-4o` | OpenAI official |
| DeepSeek | `https://api.deepseek.com` | `deepseek-chat` | DeepSeek AI |
| Ollama (Local) | `http://localhost:11434/v1` | `llama3.2` | Local inference |

**YAML Example:**

```yaml
llm:
  api_key: "sk-xxxxxxxxxxxxx"
  base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
  model: "qwen-max"
```

**Sources:** [pixelle_video/config/schema.py:22-26](), [config.example.yaml:9-18]()

---

## ComfyUI Configuration: ComfyUIConfig

Global ComfyUI settings and service-specific sub-configurations at [pixelle_video/config/schema.py:71-80]().

### Global Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `comfyui_url` | `str` | `"http://127.0.0.1:8188"` | Local/self-hosted ComfyUI server URL |
| `comfyui_api_key` | `Optional[str]` | `None` | ComfyUI API key (optional, for Comfy Platform) |
| `runninghub_api_key` | `Optional[str]` | `None` | RunningHub cloud API key (optional) |
| `runninghub_concurrent_limit` | `int` | `1` | RunningHub concurrent execution limit (1-10) |
| `runninghub_instance_type` | `Optional[str]` | `None` | RunningHub instance type (e.g., `"plus"` for 48GB VRAM) |
| `tts` | `TTSSubConfig` | `TTSSubConfig()` | TTS-specific configuration |
| `image` | `ImageSubConfig` | `ImageSubConfig()` | Image generation configuration |
| `video` | `VideoSubConfig` | `VideoSubConfig()` | Video generation configuration |

### Docker Network Configuration

For Docker deployments, `comfyui_url` requires special handling as documented in [config.example.yaml:23-24]():

- **Mac/Windows**: Use `host.docker.internal:8188`
- **Linux**: Use host machine IP address (e.g., `http://192.168.1.x:8188`)

**YAML Example:**

```yaml
comfyui:
  comfyui_url: http://127.0.0.1:8188
  comfyui_api_key: ""
  runninghub_api_key: "rh_xxxxxxxxxxxxx"
  runninghub_concurrent_limit: 1
  runninghub_instance_type: "plus"
  
  tts:
    # ... TTS configuration
  
  image:
    # ... Image configuration
  
  video:
    # ... Video configuration
```

**Sources:** [pixelle_video/config/schema.py:71-80](), [config.example.yaml:21-49]()

---

## TTS Sub-Configuration: TTSSubConfig

Text-to-Speech configuration under `comfyui.tts` at [pixelle_video/config/schema.py:40-50]().

### Configuration Hierarchy

```mermaid
graph LR
    TTSSubConfig["TTSSubConfig"]
    TTSLocalConfig["TTSLocalConfig<br/>(Edge TTS)"]
    TTSComfyUIConfig["TTSComfyUIConfig<br/>(ComfyUI Workflows)"]
    
    TTSSubConfig -->|local| TTSLocalConfig
    TTSSubConfig -->|comfyui| TTSComfyUIConfig
    
    TTSLocalConfig -->|"voice"| VoiceID["voice: str<br/>default: zh-CN-YunjianNeural"]
    TTSLocalConfig -->|"speed"| Speed["speed: float<br/>range: 0.5-2.0<br/>default: 1.2"]
    
    TTSComfyUIConfig -->|"default_workflow"| Workflow["default_workflow: Optional[str]<br/>default: None"]
```

### TTSSubConfig Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `inference_mode` | `str` | `"local"` | Inference mode: `"local"` or `"comfyui"` |
| `local` | `TTSLocalConfig` | `TTSLocalConfig()` | Local TTS (Edge TTS) settings |
| `comfyui` | `TTSComfyUIConfig` | `TTSComfyUIConfig()` | ComfyUI TTS workflow settings |

### TTSLocalConfig Fields (Edge TTS)

Defined at [pixelle_video/config/schema.py:29-32]().

| Field | Type | Default | Validation | Description |
|-------|------|---------|------------|-------------|
| `voice` | `str` | `"zh-CN-YunjianNeural"` | - | Edge TTS voice ID |
| `speed` | `float` | `1.2` | `ge=0.5, le=2.0` | Speech speed multiplier (0.5-2.0) |

**Available Voices:**

Voice IDs are defined in the codebase and displayed in Web UI localization files [web/i18n/locales/zh_CN.json:217-230]() and [web/i18n/locales/en_US.json:217-230](). Examples:

- `zh-CN-YunjianNeural` (Male, Professional)
- `zh-CN-XiaoxiaoNeural` (Female, Gentle)
- `en-US-AriaNeural` (Female, Natural)
- `en-US-GuyNeural` (Male, Standard)

### TTSComfyUIConfig Fields

Defined at [pixelle_video/config/schema.py:35-37]().

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `default_workflow` | `Optional[str]` | `None` | Default TTS workflow path (e.g., `"selfhost/tts_edge.json"`) |

**YAML Example:**

```yaml
comfyui:
  tts:
    inference_mode: local
    local:
      voice: zh-CN-YunjianNeural
      speed: 1.2
    comfyui:
      default_workflow: selfhost/tts_edge.json
```

**Alternative (ComfyUI mode):**

```yaml
comfyui:
  tts:
    inference_mode: comfyui
    comfyui:
      default_workflow: selfhost/tts_index.json
```

**Sources:** [pixelle_video/config/schema.py:29-50](), [config.example.yaml:28-29]()

---

## Image Sub-Configuration: ImageSubConfig

Image generation configuration under `comfyui.image` at [pixelle_video/config/schema.py:53-59]().

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `default_workflow` | `Optional[str]` | `None` | Default image workflow path (required for image generation) |
| `prompt_prefix` | `str` | `"Minimalist black-and-white matchstick figure style illustration, clean lines, simple sketch style"` | Text prepended to all image prompts |

### Workflow Options

As documented in [config.example.yaml:34-35]():

- **Cloud (Recommended)**: `"runninghub/image_flux.json"` - No local setup required
- **Self-hosted**: `"selfhost/image_flux.json"` - Requires local ComfyUI with FLUX models
- **Custom**: Any workflow in `workflows/selfhost/` or `workflows/runninghub/`

### Prompt Prefix Behavior

The `prompt_prefix` is automatically prepended to all AI-generated image prompts by the pipeline. This allows global style control across all generated images without modifying individual prompts.

**YAML Example:**

```yaml
comfyui:
  image:
    default_workflow: runninghub/image_flux.json
    prompt_prefix: "Minimalist black-and-white matchstick figure style illustration, clean lines, simple sketch style"
```

**Sources:** [pixelle_video/config/schema.py:53-59](), [config.example.yaml:32-39]()

---

## Video Sub-Configuration: VideoSubConfig

Video generation configuration under `comfyui.video` at [pixelle_video/config/schema.py:62-68]().

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `default_workflow` | `Optional[str]` | `None` | Default video workflow path (required for video generation) |
| `prompt_prefix` | `str` | `"Minimalist black-and-white matchstick figure style illustration, clean lines, simple sketch style"` | Text prepended to all video prompts |

### Workflow Options

As documented in [config.example.yaml:44-45]():

- **Cloud (Recommended)**: `"runninghub/video_wan2.1_fusionx.json"` - No local setup required
- **Self-hosted**: `"selfhost/video_wan2.1_fusionx.json"` - Requires local ComfyUI with video generation nodes
- **Custom**: Any workflow in `workflows/selfhost/` or `workflows/runninghub/`

### Prompt Prefix Behavior

Similar to image generation, the `prompt_prefix` is prepended to all video generation prompts for consistent style control.

**YAML Example:**

```yaml
comfyui:
  video:
    default_workflow: runninghub/video_wan2.1_fusionx.json
    prompt_prefix: "Minimalist black-and-white matchstick figure style illustration, clean lines, simple sketch style"
```

**Sources:** [pixelle_video/config/schema.py:62-68](), [config.example.yaml:42-49]()

---

## Template Configuration: TemplateConfig

Template system configuration at [pixelle_video/config/schema.py:80-85]().

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `default_template` | `str` | `"1080x1920/default.html"` | Default frame template path |

### Template Path Format

Templates use the format `{size}/{template_name}.html`:

- **Size**: Directory name in `WIDTHxHEIGHT` format (e.g., `1080x1920`)
- **Template Name**: HTML filename with type prefix

### Template Types

Template naming convention from [pixelle_video/utils/template_util.py:389-427]():

- **`static_*.html`**: Static templates (no AI media required)
- **`image_*.html`**: Image generation templates
- **`video_*.html`**: Video generation templates

### Available Sizes

Standard sizes as documented in [config.example.yaml:61-63]():

- `1080x1920` - Portrait (TikTok, Instagram Stories)
- `1920x1080` - Landscape (YouTube, Bilibili)
- `1080x1080` - Square (Instagram Posts)

**YAML Example:**

```yaml
template:
  default_template: "1080x1920/image_default.html"
```

**Sources:** [pixelle_video/config/schema.py:80-85](), [config.example.yaml:52-65](), [pixelle_video/utils/template_util.py:389-427]()

---

## Configuration Loading and Validation

### ConfigManager Singleton

The configuration system uses a singleton pattern implemented in [pixelle_video/config/manager.py:25-172]().

```mermaid
graph TB
    ConfigManager["ConfigManager<br/>(Singleton)"]
    
    Loader["load_config_dict()<br/>loader.py"]
    Schema["PixelleVideoConfig<br/>(Pydantic)"]
    Saver["save_config_dict()<br/>loader.py"]
    
    YAMLFile["config.yaml"]
    
    ConfigManager -->|"__init__"| Loader
    Loader -->|"reads"| YAMLFile
    Loader -->|"returns dict"| ConfigManager
    ConfigManager -->|"validates"| Schema
    Schema -->|"stores as"| ConfigObj["self.config"]
    
    ConfigManager -->|"save()"| Saver
    Saver -->|"writes"| YAMLFile
    
    WebUI["web/components/settings.py"] -->|"imports"| GlobalInstance["config_manager<br/>(global)"]
    API["api/app.py"] -->|"imports"| GlobalInstance
    Services["Core Services"] -->|"imports"| GlobalInstance
    
    GlobalInstance -.is instance of.-> ConfigManager
```

**Sources:** [pixelle_video/config/manager.py:25-172](), [pixelle_video/config/loader.py:23-47]()

### Loading Process

1. **File Read**: YAML file loaded by `load_config_dict()` at [pixelle_video/config/loader.py:23-47]()
2. **Pydantic Validation**: Dict converted to `PixelleVideoConfig` with type checking [pixelle_video/config/manager.py:48-50]()
3. **Template Validation**: Default template path checked for existence [pixelle_video/config/manager.py:57-69]()

### Validation Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `validate()` | `bool` | Check if configuration is complete (LLM configured) |
| `is_llm_configured()` | `bool` | Check if LLM has all required fields |
| `validate_required()` | `bool` | Same as `is_llm_configured()` (backward compatibility) |

**Example Usage:**

```python
from pixelle_video.config import config_manager

# Check if configured
if not config_manager.validate():
    raise ValueError("LLM not configured")

# Access configuration (type-safe)
api_key = config_manager.config.llm.api_key
base_url = config_manager.config.llm.base_url
```

**Sources:** [pixelle_video/config/manager.py:25-172](), [pixelle_video/config/schema.py:98-108]()

---

## ConfigManager API Reference

### Initialization

```python
ConfigManager(config_path: str = "config.yaml")
```

Singleton instance created at module import [pixelle_video/config/__init__.py:37]().

### Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `reload()` | - | `None` | Reload configuration from file [pixelle_video/config/manager.py:71-73]() |
| `save()` | - | `None` | Save current configuration to file [pixelle_video/config/manager.py:75-77]() |
| `update()` | `updates: dict` | `None` | Deep merge updates into config [pixelle_video/config/manager.py:80-99]() |
| `get()` | `key: str, default: Any` | `Any` | Dict-like access (backward compatibility) [pixelle_video/config/manager.py:101-103]() |
| `validate()` | - | `bool` | Validate configuration completeness [pixelle_video/config/manager.py:105-107]() |
| `get_llm_config()` | - | `dict` | Get LLM config as dictionary [pixelle_video/config/manager.py:109-114]() |
| `set_llm_config()` | `api_key, base_url, model` | `None` | Update LLM configuration [pixelle_video/config/manager.py:116-124]() |
| `get_comfyui_config()` | - | `dict` | Get ComfyUI config as dictionary [pixelle_video/config/manager.py:126-146]() |
| `set_comfyui_config()` | `comfyui_url, comfyui_api_key, runninghub_api_key, runninghub_concurrent_limit, runninghub_instance_type` | `None` | Update ComfyUI global settings [pixelle_video/config/manager.py:148-172]() |

### Deep Merge Behavior

The `update()` method performs deep merging of dictionaries [pixelle_video/config/manager.py:90-96](). Example:

```python
# Update only API key, preserve other LLM settings
config_manager.update({
    "llm": {
        "api_key": "new-key"
    }
})
```

**Sources:** [pixelle_video/config/manager.py:25-172]()

---

## Complete Default Configuration

Below is the complete default configuration with all fields populated with their default values:

```yaml
project_name: Pixelle-Video

llm:
  api_key: ""
  base_url: ""
  model: ""

comfyui:
  comfyui_url: http://127.0.0.1:8188
  comfyui_api_key: null
  runninghub_api_key: null
  runninghub_concurrent_limit: 1
  runninghub_instance_type: null
  
  tts:
    inference_mode: local
    local:
      voice: zh-CN-YunjianNeural
      speed: 1.2
    comfyui:
      default_workflow: null
  
  image:
    default_workflow: null
    prompt_prefix: "Minimalist black-and-white matchstick figure style illustration, clean lines, simple sketch style"
  
  video:
    default_workflow: null
    prompt_prefix: "Minimalist black-and-white matchstick figure style illustration, clean lines, simple sketch style"

template:
  default_template: "1080x1920/default.html"
```

**Sources:** [pixelle_video/config/schema.py:22-110]()

---

## Field Validation Rules Summary

| Field Path | Type | Constraints | Required |
|------------|------|-------------|----------|
| `llm.api_key` | `str` | - | Yes (for operation) |
| `llm.base_url` | `str` | - | Yes (for operation) |
| `llm.model` | `str` | - | Yes (for operation) |
| `comfyui.comfyui_url` | `str` | - | No (has default) |
| `comfyui.comfyui_api_key` | `Optional[str]` | - | No |
| `comfyui.runninghub_api_key` | `Optional[str]` | - | No |
| `comfyui.runninghub_concurrent_limit` | `int` | `1 <= limit <= 10` | No (has default) |
| `comfyui.runninghub_instance_type` | `Optional[str]` | - | No |
| `comfyui.tts.inference_mode` | `str` | Must be `"local"` or `"comfyui"` | No (has default) |
| `comfyui.tts.local.voice` | `str` | - | No (has default) |
| `comfyui.tts.local.speed` | `float` | `0.5 <= speed <= 2.0` | No (has default) |
| `comfyui.tts.comfyui.default_workflow` | `Optional[str]` | - | No |
| `comfyui.image.default_workflow` | `Optional[str]` | - | No (but needed for image templates) |
| `comfyui.image.prompt_prefix` | `str` | - | No (has default) |
| `comfyui.video.default_workflow` | `Optional[str]` | - | No (but needed for video templates) |
| `comfyui.video.prompt_prefix` | `str` | - | No (has default) |
| `template.default_template` | `str` | Must be valid template path | No (has default) |

**Sources:** [pixelle_video/config/schema.py:22-110]()

---

## Backward Compatibility

### Template Path Migration

The system handles backward compatibility for template paths [pixelle_video/utils/template_util.py:365-376]():

- **Old Format**: `"1080x1920/default.html"`
- **New Format**: `"1080x1920/image_default.html"`

Migration is automatic with logging when old template name `default.html` is detected.

### Workflow Path Compatibility

The `TTSSubConfig` maintains top-level `default_workflow` property for backward compatibility [pixelle_video/config/schema.py:47-50]():

```python
@property
def default_workflow(self) -> Optional[str]:
    """Get default workflow (for backward compatibility)"""
    return self.comfyui.default_workflow
```

**Sources:** [pixelle_video/config/schema.py:47-50](), [pixelle_video/utils/template_util.py:365-376]()

---

## Web UI Configuration Interface

The Web UI provides a graphical interface for configuration management at [web/components/settings.py:24-314](). Key UI features:

### LLM Quick Select Presets

Predefined LLM configurations with auto-fill [web/components/settings.py:41-97]():

- Preset detection based on `base_url` and `model` [web/components/settings.py:51-54]()
- API key persistence when switching presets [web/components/settings.py:79-85]()
- Direct links to API key registration pages [web/components/settings.py:90-92]()

### ComfyUI Connection Testing

Real-time connection validation [web/components/settings.py:251-260]():

```python
response = requests.get(f"{comfyui_url}/system_stats", timeout=5)
```

### Configuration Persistence

Save and reset operations [web/components/settings.py:286-313]():

- `Save Configuration`: Updates `config_manager` and writes to file
- `Reset to Default`: Recreates `PixelleVideoConfig()` with all defaults

**Sources:** [web/components/settings.py:24-314]()

---

## Configuration in Different Contexts

### Web UI Access

```python
from pixelle_video.config import config_manager

# Read current config
llm_config = config_manager.get_llm_config()

# Update and save
config_manager.set_llm_config(api_key, base_url, model)
config_manager.save()
```

### Service Layer Access

```python
from pixelle_video.config import config_manager

# Direct Pydantic model access
api_key = config_manager.config.llm.api_key
prompt_prefix = config_manager.config.comfyui.image.prompt_prefix
```

### CLI Access

Configuration is automatically loaded when any module imports `config_manager`.

**Sources:** [pixelle_video/config/__init__.py:36-50](), [pixelle_video/config/manager.py:101-172]()

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app.py](api/app.py)
- [api/routers/__init__.py](api/routers/__init__.py)
- [api/routers/content.py](api/routers/content.py)
- [api/routers/files.py](api/routers/files.py)
- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/health.py](api/routers/health.py)
- [api/routers/image.py](api/routers/image.py)
- [api/routers/llm.py](api/routers/llm.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/tts.py](api/routers/tts.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/base.py](api/schemas/base.py)
- [api/schemas/content.py](api/schemas/content.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/image.py](api/schemas/image.py)
- [api/schemas/llm.py](api/schemas/llm.py)
- [api/schemas/resources.py](api/schemas/resources.py)
- [api/schemas/tts.py](api/schemas/tts.py)
- [api/schemas/video.py](api/schemas/video.py)

</details>



This document provides a complete reference for the Pixelle-Video REST API. The API is implemented using FastAPI and provides programmatic access to all video generation capabilities, including LLM text generation, TTS synthesis, image generation, video composition, and resource management. The API supports both synchronous and asynchronous video generation workflows with task tracking.

For information about the Web UI, see [Web UI](#4.1). For CLI tools, see [CLI Tools](#4.3). For configuration options that affect API behavior, see [Configuration Schema](#8.1).

## API Overview

The Pixelle-Video API is defined in [api/app.py]() and follows a modular router-based architecture. The API server runs on port 8000 by default and provides both synchronous and asynchronous endpoints for video generation workflows.

**Base Configuration:**

| Property | Default Value | Description |
|----------|---------------|-------------|
| Host | `0.0.0.0` | Bind address |
| Port | `8000` | HTTP port |
| API Prefix | `/api` | Base path for all API endpoints |
| Docs URL | `/docs` | Interactive Swagger UI documentation |
| ReDoc URL | `/redoc` | Alternative API documentation |
| OpenAPI URL | `/openapi.json` | OpenAPI schema endpoint |

**CORS Configuration:**

The API includes CORS middleware support configured in [api/app.py:112-120]() to enable cross-origin requests. This is controlled by the `api_config` object and can be enabled/disabled via environment variables or configuration files.

Sources: [api/app.py:82-109](), [api/app.py:112-120]()

## API Architecture

The following diagram shows the router organization and how they map to service endpoints:

```mermaid
graph TB
    subgraph "FastAPI Application (api/app.py)"
        App["FastAPI app<br/>lifespan manager"]
        Middleware["CORSMiddleware"]
    end
    
    subgraph "Routers (api/routers/)"
        HealthRouter["health_router<br/>/health"]
        LLMRouter["llm_router<br/>/api/llm"]
        TTSRouter["tts_router<br/>/api/tts"]
        ImageRouter["image_router<br/>/api/image"]
        ContentRouter["content_router<br/>/api/content"]
        VideoRouter["video_router<br/>/api/video"]
        TasksRouter["tasks_router<br/>/api/tasks"]
        FilesRouter["files_router<br/>/api/files"]
        ResourcesRouter["resources_router<br/>/api/resources"]
        FrameRouter["frame_router<br/>/api/frame"]
    end
    
    subgraph "Schemas (api/schemas/)"
        VideoSchemas["video.py<br/>VideoGenerateRequest<br/>VideoGenerateResponse"]
        TTSSchemas["tts.py<br/>TTSSynthesizeRequest<br/>TTSSynthesizeResponse"]
        FrameSchemas["frame.py<br/>FrameRenderRequest<br/>FrameRenderResponse"]
        ResourceSchemas["resources.py<br/>WorkflowInfo<br/>TemplateInfo<br/>BGMInfo"]
    end
    
    subgraph "Dependencies (api/dependencies.py)"
        PixelleVideoDep["PixelleVideoDep<br/>Dependency injection"]
        TaskMgr["task_manager<br/>TaskManager instance"]
    end
    
    subgraph "Core Services (pixelle_video/)"
        CoreService["PixelleVideoCore"]
        LLMService["LLM Service"]
        TTSService["TTS Service"]
        MediaService["Media Service"]
        VideoService["Video Service"]
        FrameService["HTMLFrameGenerator"]
    end
    
    App --> Middleware
    App --> HealthRouter
    App --> LLMRouter
    App --> TTSRouter
    App --> ImageRouter
    App --> ContentRouter
    App --> VideoRouter
    App --> TasksRouter
    App --> FilesRouter
    App --> ResourcesRouter
    App --> FrameRouter
    
    VideoRouter --> VideoSchemas
    TTSRouter --> TTSSchemas
    FrameRouter --> FrameSchemas
    ResourcesRouter --> ResourceSchemas
    
    LLMRouter --> PixelleVideoDep
    TTSRouter --> PixelleVideoDep
    ImageRouter --> PixelleVideoDep
    ContentRouter --> PixelleVideoDep
    VideoRouter --> PixelleVideoDep
    VideoRouter --> TaskMgr
    FrameRouter --> PixelleVideoDep
    ResourcesRouter --> PixelleVideoDep
    
    PixelleVideoDep --> CoreService
    CoreService --> LLMService
    CoreService --> TTSService
    CoreService --> MediaService
    CoreService --> VideoService
    FrameRouter --> FrameService
```

Sources: [api/app.py:46-57](), [api/routers/__init__.py:17-39](), [api/app.py:122-136]()

## Endpoint Categories

The API is organized into the following functional categories:

| Category | Router | Prefix | Description |
|----------|--------|--------|-------------|
| Health Check | `health_router` | `/health` | Service health and status |
| LLM Service | `llm_router` | `/api/llm` | Large language model operations |
| TTS Service | `tts_router` | `/api/tts` | Text-to-speech synthesis |
| Image Generation | `image_router` | `/api/image` | AI image generation |
| Content Generation | `content_router` | `/api/content` | Automated narration generation |
| Video Generation | `video_router` | `/api/video` | End-to-end video generation |
| Task Management | `tasks_router` | `/api/tasks` | Async task tracking |
| File Access | `files_router` | `/api/files` | Static file serving |
| Resource Discovery | `resources_router` | `/api/resources` | List workflows/templates/BGM |
| Frame Rendering | `frame_router` | `/api/frame` | HTML frame composition |

Sources: [api/app.py:138-157]()

## Video Generation Endpoints

The video generation endpoints are the primary API interface for creating videos. They support both synchronous and asynchronous workflows.

### POST `/api/video/generate/sync`

Generates video synchronously, blocking until completion. Suitable for small videos (< 30 seconds).

**Request Schema (`VideoGenerateRequest`):**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `text` | `string` | Yes | - | Source text for video generation |
| `mode` | `"generate" \| "fixed"` | No | `"generate"` | Processing mode: AI generates narrations or uses text as-is |
| `title` | `string` | No | `null` | Video title (auto-generated if not provided) |
| `n_scenes` | `integer` | No | `5` | Number of scenes (1-20, generate mode only) |
| `tts_workflow` | `string` | No | `null` | TTS workflow key (e.g., "runninghub/tts_edge.json") |
| `ref_audio` | `string` | No | `null` | Reference audio path for voice cloning |
| `voice_id` | `string` | No | `null` | (Deprecated) TTS voice ID |
| `min_narration_words` | `integer` | No | `5` | Min narration words (1-100) |
| `max_narration_words` | `integer` | No | `20` | Max narration words (1-200) |
| `min_image_prompt_words` | `integer` | No | `30` | Min image prompt words (10-100) |
| `max_image_prompt_words` | `integer` | No | `60` | Max image prompt words (10-200) |
| `media_workflow` | `string` | No | `null` | Custom media workflow (image or video) |
| `video_fps` | `integer` | No | `30` | Video FPS (15-60) |
| `frame_template` | `string` | No | `null` | HTML template path (e.g., "1080x1920/default.html") |
| `template_params` | `object` | No | `null` | Custom template parameters (e.g., `{'accent_color': '#ff0000'}`) |
| `prompt_prefix` | `string` | No | `null` | Image style prefix |
| `bgm_path` | `string` | No | `null` | Background music path |
| `bgm_volume` | `float` | No | `0.3` | BGM volume (0.0-1.0) |

**Response Schema (`VideoGenerateResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message ("Success") |
| `video_url` | `string` | URL to access generated video |
| `duration` | `float` | Video duration in seconds |
| `file_size` | `integer` | File size in bytes |

**Example Request:**

```json
{
  "text": "Atomic Habits teaches us that small changes compound over time to produce remarkable results.",
  "mode": "generate",
  "n_scenes": 5,
  "frame_template": "1080x1920/image_default.html",
  "template_params": {
      "accent_color": "#3498db",
      "background": "https://example.com/custom-bg.jpg"
  },
  "title": "The Power of Atomic Habits"
}
```

**Example Response:**

```json
{
  "success": true,
  "message": "Success",
  "video_url": "http://localhost:8000/api/files/abc123.mp4",
  "duration": 24.5,
  "file_size": 5242880
}
```

Sources: [api/routers/video.py:88-176](), [api/schemas/video.py:21-99]()

### POST `/api/video/generate/async`

Generates video asynchronously by creating a background task. Returns immediately with a task ID for tracking progress.

**Request Schema:** Same as `/api/video/generate/sync` (see `VideoGenerateRequest` above)

**Response Schema (`VideoGenerateAsyncResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message ("Task created successfully") |
| `task_id` | `string` | Task ID for tracking progress |

**Workflow:**

```mermaid
sequenceDiagram
    participant Client
    participant VideoRouter as "VideoRouter<br/>/api/video"
    participant TaskManager as "TaskManager<br/>task_manager"
    participant CoreService as "PixelleVideoCore"
    
    Client->>VideoRouter: "POST /api/video/generate/async"
    VideoRouter->>TaskManager: "create_task(VIDEO_GENERATION)"
    TaskManager-->>VideoRouter: "task_id"
    VideoRouter-->>Client: "{ task_id }"
    
    VideoRouter->>TaskManager: "execute_task(task_id, coro_func)"
    TaskManager->>CoreService: "generate_video()"
    
    loop "Poll Status"
        Client->>TasksRouter: "GET /api/tasks/{task_id}"
        TasksRouter->>TaskManager: "get_task(task_id)"
        TaskManager-->>TasksRouter: "task status"
        TasksRouter-->>Client: "{ status, progress }"
    end
    
    CoreService-->>TaskManager: "VideoGenerationResult"
    TaskManager->>TaskManager: "update task status=completed"
    
    Client->>TasksRouter: "GET /api/tasks/{task_id}"
    TasksRouter-->>Client: "{ status: 'completed', result }"
```

**Example Request:**

```json
{
  "text": "Reading builds new neural pathways in the brain.",
  "mode": "generate",
  "n_scenes": 3,
  "frame_template": "1080x1920/modern.html"
}
```

**Example Response:**

```json
{
  "success": true,
  "message": "Task created successfully",
  "task_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

Sources: [api/routers/video.py:178-214](), [api/schemas/video.py:111-116](), [api/tasks.py]()

## TTS Endpoints

### POST `/api/tts/synthesize`

Synthesizes speech from text using configured TTS service.

**Request Schema (`TTSSynthesizeRequest`):**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `text` | `string` | Yes | - | Text to synthesize |
| `workflow` | `string` | No | `null` | TTS workflow key (e.g., "runninghub/tts_edge.json") |
| `ref_audio` | `string` | No | `null` | Reference audio path for voice cloning |
| `voice_id` | `string` | No | `null` | (Deprecated) Voice ID |

**Response Schema (`TTSSynthesizeResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message |
| `audio_path` | `string` | Path to generated audio file |
| `duration` | `float` | Audio duration in seconds |

**Example Request:**

```json
{
  "text": "Hello, welcome to Pixelle-Video!",
  "workflow": "runninghub/tts_edge.json"
}
```

Sources: [api/routers/tts.py:27-93](), [api/schemas/tts.py:21-45]()

## Image Generation Endpoints

### POST `/api/image/generate`

Generates image from text prompt using ComfyUI workflows.

**Request Schema (`ImageGenerateRequest`):**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `prompt` | `string` | Yes | - | Image description/prompt |
| `width` | `integer` | No | `1024` | Image width (512-2048) |
| `height` | `integer` | No | `1024` | Image height (512-2048) |
| `workflow` | `string` | No | `null` | Custom workflow filename |

**Response Schema (`ImageGenerateResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message |
| `image_path` | `string` | Path to generated image |

**Note:** This endpoint only supports image workflows. For video workflows, use the media endpoint or video generation endpoint.

Sources: [api/routers/image.py:26-70]()

## Content Generation Endpoints

These endpoints leverage the LLM service to generate various content types.

### POST `/api/content/narration`

Generates narrations from a given text.

**Request Schema (`NarrationGenerateRequest`):**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `text` | `string` | Yes | - | Source text |
| `n_scenes` | `integer` | No | `5` | Number of narrations to generate |
| `min_words` | `integer` | No | `5` | Minimum words per narration |
| `max_words` | `integer` | No | `20` | Maximum words per narration |

**Response Schema (`NarrationGenerateResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message |
| `narrations` | `array<string>` | List of generated narration strings |

Sources: [api/routers/content.py:40-75]()

### POST `/api/content/image-prompt`

Generates image prompts from a list of narrations.

**Request Schema (`ImagePromptGenerateRequest`):**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `narrations` | `array<string>` | Yes | - | List of narration texts |
| `min_words` | `integer` | No | `30` | Minimum words per prompt |
| `max_words` | `integer` | No | `60` | Maximum words per prompt |

**Response Schema (`ImagePromptGenerateResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message |
| `image_prompts` | `array<string>` | List of generated image prompts |

Sources: [api/routers/content.py:78-112]()

### POST `/api/content/title`

Generates a video title from a given text.

**Request Schema (`TitleGenerateRequest`):**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `text` | `string` | Yes | - | Source text |
| `style` | `string` | No | `null` | Optional title style hint |

**Response Schema (`TitleGenerateResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message |
| `title` | `string` | Generated title |

Sources: [api/routers/content.py:115-146]()

## LLM Endpoints

### POST `/api/llm/chat`

Interacts with the configured LLM to generate text responses.

**Request Schema (`LLMChatRequest`):**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `prompt` | `string` | Yes | - | User prompt/question |
| `temperature` | `float` | No | `0.7` | Creativity level (0.0-2.0, lower = more deterministic) |
| `max_tokens` | `integer` | No | `500` | Maximum response length |

**Response Schema (`LLMChatResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message |
| `content` | `string` | Generated text response |
| `tokens_used` | `integer \| null` | Number of tokens used (if available) |

Sources: [api/routers/llm.py:26-59]()

## Frame Rendering Endpoints

### POST `/api/frame/render`

Renders a single frame image from HTML template with variable substitution.

**Request Schema (`FrameRenderRequest`):**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `template` | `string` | Yes | - | Template key (e.g., "1080x1920/default.html") |
| `title` | `string` | No | `null` | Frame title (optional) |
| `text` | `string` | Yes | - | Frame text content |
| `image` | `string` | No | `null` | Image path or URL |

**Response Schema (`FrameRenderResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message |
| `frame_path` | `string` | Path to generated frame image |
| `width` | `integer` | Frame width in pixels |
| `height` | `integer` | Frame height in pixels |

**Example Request:**

```json
{
  "template": "1080x1920/default.html",
  "title": "Sample Title",
  "text": "This is a sample text for the frame.",
  "image": "resources/example.png"
}
```

The frame rendering process uses the `HTMLFrameGenerator` service [pixelle_video/services/frame_html.py:39-534]() to:
1. Resolve template path and parse dimensions
2. Load HTML template
3. Substitute Jinja2 variables (title, text, image, custom parameters)
4. Render HTML to image using headless Chromium
5. Crop image to remove Chromium rendering artifacts

Sources: [api/routers/frame.py:28-85](), [api/schemas/frame.py:21-49]()

### GET `/api/frame/template/params`

Retrieves custom parameters defined within a specific HTML template.

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `template` | `string` | Yes | Template path (e.g., '1080x1920/image_default.html') |

**Response Schema (`TemplateParamsResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | `boolean` | Always `true` on success |
| `message` | `string` | Status message |
| `template` | `string` | Template path |
| `media_width` | `integer` | Media width from template meta tags |
| `media_height` | `integer` | Media height from template meta tags |
| `params` | `object` | Dictionary of custom parameters, where key is parameter name and value is `TemplateParamConfig` |

**`TemplateParamConfig` Schema:**

| Field | Type | Description |
|-------|------|-------------|
| `type` | `string` | Parameter type: 'text', 'number', 'color', 'bool' |
| `default` | `any` | Default value |
| `label` | `string` | Display label for the parameter |

**Example Response:**

```json
{
    "template": "1080x1920/image_default.html",
    "media_width": 1080,
    "media_height": 1440,
    "params": {
        "accent_color": {
            "type": "color",
            "default": "#ff0000",
            "label": "accent_color"
        },
        "background": {
            "type": "text", 
            "default": "https://example.com/bg.jpg",
            "label": "background"
        }
    }
}
```

Sources: [api/routers/frame.py:88-161](), [api/schemas/frame.py:51-69]()

## Task Management Endpoints

### GET `/api/tasks/{task_id}`

Retrieves status and progress of an asynchronous task.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `task_id` | `string` | UUID of the task |

**Response Schema:**

| Field | Type | Description |
|-------|------|-------------|
| `task_id` | `string` | Task UUID |
| `task_type` | `string` | Task type (e.g., "VIDEO_GENERATION") |
| `status` | `string` | Status: "pending", "running", "completed", "failed" |
| `progress` | `float` | Progress percentage (0.0-1.0) |
| `created_at` | `string` | ISO 8601 timestamp |
| `started_at` | `string` | ISO 8601 timestamp (null if not started) |
| `completed_at` | `string` | ISO 8601 timestamp (null if not completed) |
| `result` | `object` | Task result (only present when status="completed") |
| `error` | `string` | Error message (only present when status="failed") |

**Task Lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> pending: "create_task()"
    pending --> running: "execute_task()"
    running --> completed: "success"
    running --> failed: "exception"
    completed --> [*]
    failed --> [*]
    
    note right of running
        Progress updates can occur
        during this state via
        progress_callback
    end note
```

Sources: [api/tasks.py]()

## Resource Discovery Endpoints

These endpoints allow clients to discover available workflows, templates, and BGM files dynamically.

### GET `/api/resources/workflows/tts`

Lists available TTS workflows from both RunningHub and self-hosted sources.

**Response Schema (`WorkflowListResponse`):**

```json
{
  "success": true,
  "message": "Success",
  "workflows": [
    {
      "name": "tts_edge.json",
      "display_name": "tts_edge.json - Runninghub",
      "source": "runninghub",
      "path": "workflows/runninghub/tts_edge.json",
      "key": "runninghub/tts_edge.json",
      "workflow_id": "123456"
    }
  ]
}
```

Sources: [api/routers/resources.py:38-77]()

### GET `/api/resources/workflows/media`

Lists available media workflows (both image and video) from both RunningHub and self-hosted sources.

**Response Schema (`WorkflowListResponse`):**

```json
{
  "success": true,
  "message": "Success",
  "workflows": [
    {
      "name": "image_flux.json",
      "display_name": "image_flux.json - Runninghub",
      "source": "runninghub",
      "path": "workflows/runninghub/image_flux.json",
      "key": "runninghub/image_flux.json",
      "workflow_id": "123456"
    },
    {
      "name": "video_wan2.1.json",
      "display_name": "video_wan2.1.json - Runninghub",
      "source": "runninghub",
      "path": "workflows/runninghub/video_wan2.1.json",
      "key": "runninghub/video_wan2.1.json",
      "workflow_id": "123457"
    }
  ]
}
```

Sources: [api/routers/resources.py:79-121]()

### GET `/api/resources/workflows/image`

Lists available image generation workflows. This endpoint is deprecated; use `/api/resources/workflows/media` instead.

**Response Schema:** Same structure as TTS workflows list, but filtered to workflows with filenames starting with "image_".

Sources: [api/routers/resources.py:124-146]()

### GET `/api/resources/templates`

Lists available HTML templates grouped by size.

**Response Schema (`TemplateListResponse`):**

```json
{
  "success": true,
  "message": "Success",
  "templates": [
    {
      "name": "default.html",
      "display_name": "default.html",
      "size": "1080x1920",
      "width": 1080,
      "height": 1920,
      "orientation": "portrait",
      "path": "templates/1080x1920/default.html",
      "key": "1080x1920/default.html"
    }
  ]
}
```

Sources: [api/routers/resources.py:149-196]()

### GET `/api/resources/bgm`

Lists available background music files from both default and custom directories.

**Response Schema (`BGMListResponse`):**

```json
{
  "success": true,
  "message": "Success",
  "bgm_files": [
    {
      "name": "default.mp3",
      "path": "bgm/default.mp3",
      "source": "default"
    },
    {
      "name": "happy.mp3",
      "path": "data/bgm/happy.mp3",
      "source": "custom"
    }
  ]
}
```

Sources: [api/routers/resources.py:199-241](), [api/schemas/resources.py:21-69]()

## File Access Endpoints

### GET `/api/files/{file_path:path}`

Serves static files from allowed directories with security restrictions.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `file_path` | `string` | File path relative to allowed directories |

**Allowed Directories:**

| Directory | Purpose |
|-----------|---------|
| `output/` | Generated files (videos, images, audio) |
| `workflows/` | ComfyUI workflow files |
| `templates/` | HTML templates |
| `bgm/` | Default background music |
| `data/bgm/` | Custom background music |
| `data/templates/` | Custom templates |
| `resources/` | Other resources (images, fonts, etc.) |

**Example URLs:**

- `/api/files/abc123.mp4` → Serves `output/abc123.mp4`
- `/api/files/templates/1080x1920/default.html` → Serves `templates/1080x1920/default.html`
- `/api/files/bgm/default.mp3` → Serves `bgm/default.mp3`

**Response:**
- Content-Type: Determined by file extension
- Content-Disposition: `inline` (for browser preview)

**Security Features:**
- Path traversal protection (validates paths are within allowed directories)
- Only serves files from explicitly allowed directories
- Returns 403 for unauthorized access attempts
- Returns 404 for missing files

Sources: [api/routers/files.py:27-128]()

## Request/Response Flow

The following diagram illustrates how a typical video generation request flows through the API layers:

```mermaid
graph TB
    subgraph "Client Layer"
        HTTPClient["HTTP Client<br/>(curl, Postman, SDK)"]
    end
    
    subgraph "API Layer (FastAPI)"
        VideoRouter["video_router<br/>POST /api/video/generate/sync"]
        Schema["VideoGenerateRequest<br/>Pydantic validation"]
        Dep["PixelleVideoDep<br/>Dependency injection"]
    end
    
    subgraph "Service Layer"
        Core["PixelleVideoCore.generate_video()"]
        Pipeline["StandardPipeline<br/>or CustomPipeline"]
    end
    
    subgraph "Processing Layer"
        LLM["LLM Service<br/>generate narrations"]
        TTS["TTS Service<br/>synthesize audio"]
        Media["Media Service<br/>generate images"]
        Frame["HTMLFrameGenerator<br/>compose frames"]
        Video["Video Service<br/>concatenate segments"]
    end
    
    subgraph "Data Layer"
        Storyboard["Storyboard<br/>state tracking"]
        Files["output/ directory<br/>generated files"]
    end
    
    HTTPClient -->|"POST JSON"| VideoRouter
    VideoRouter --> Schema
    Schema -->|"validated request"| VideoRouter
    VideoRouter --> Dep
    Dep -->|"get instance"| Core
    VideoRouter -->|"await generate_video()"| Core
    
    Core --> Pipeline
    Pipeline --> LLM
    Pipeline --> TTS
    Pipeline --> Media
    Pipeline --> Frame
    Pipeline --> Video
    
    LLM --> Storyboard
    TTS --> Storyboard
    Media --> Storyboard
    Frame --> Storyboard
    Video --> Storyboard
    
    Video --> Files
    
    Core -->|"VideoGenerationResult"| VideoRouter
    VideoRouter -->|"VideoGenerateResponse"| HTTPClient
```

Sources: [api/routers/video.py:88-176](), [api/dependencies.py]()

## Error Handling

All API endpoints follow a consistent error response format:

**Error Response Schema:**

```json
{
  "detail": "Error message describing what went wrong"
}
```

**HTTP Status Codes:**

| Code | Description | Common Causes |
|------|-------------|---------------|
| `400` | Bad Request | Invalid request parameters, validation errors |
| `403` | Forbidden | File access denied, unauthorized directory access |
| `404` | Not Found | File not found, task not found, endpoint not found |
| `500` | Internal Server Error | Service errors, processing failures, unexpected exceptions |

**Example Error Responses:**

```json
// 400 Bad Request
{
  "detail": "Video workflow used. Please use /media/generate endpoint for video generation."
}

// 404 Not Found
{
  "detail": "File not found: abc123.mp4"
}

// 500 Internal Server Error
{
  "detail": "Failed to render HTML template: Chromium not found"
}
```

Error handling is implemented in individual routers using FastAPI's `HTTPException` [api/routers/video.py:173-175]() and Python's exception handling mechanisms. All exceptions are logged using `loguru.logger` before being converted to HTTP error responses.

Sources: [api/routers/video.py:173-175](), [api/routers/files.py:123-127](), [api/routers/frame.py:82-84]()

## Schema Definitions

### VideoGenerateRequest

Complete schema for video generation requests defined in [api/schemas/video.py:21-99]():

| Field | Type | Constraints | Default | Description |
|-------|------|-------------|---------|-------------|
| `text` | `string` | Required | - | Source text for video generation |
| `mode` | `"generate" \| "fixed"` | - | `"generate"` | AI generates narrations or uses text as-is |
| `title` | `string \| null` | - | `null` | Video title (auto-generated if null) |
| `n_scenes` | `integer` | 1 ≤ n ≤ 20 | `5` | Number of scenes (generate mode only) |
| `tts_workflow` | `string \| null` | - | `null` | TTS workflow key |
| `ref_audio` | `string \| null` | - | `null` | Reference audio path for voice cloning |
| `voice_id` | `string \| null` | Deprecated | `null` | Legacy TTS voice ID |
| `min_narration_words` | `integer` | 1 ≤ n ≤ 100 | `5` | Min narration words |
| `max_narration_words` | `integer` | 1 ≤ n ≤ 200 | `20` | Max narration words |
| `min_image_prompt_words` | `integer` | 10 ≤ n ≤ 100 | `30` | Min image prompt words |
| `max_image_prompt_words` | `integer` | 10 ≤ n ≤ 200 | `60` | Max image prompt words |
| `media_workflow` | `string \| null` | - | `null` | Custom media workflow (image or video) |
| `video_fps` | `integer` | 15 ≤ n ≤ 60 | `30` | Video FPS |
| `frame_template` | `string \| null` | - | `null` | HTML template path (e.g., "1080x1920/default.html") |
| `template_params` | `object \| null` | - | `null` | Custom template parameters |
| `prompt_prefix` | `string \| null` | - | `null` | Image style prefix |
| `bgm_path` | `string \| null` | - | `null` | Background music path |
| `bgm_volume` | `float` | 0.0 ≤ n ≤ 1.0 | `0.3` | BGM volume |

### WorkflowInfo

Schema for workflow information defined in [api/schemas/resources.py:21-28]():

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Workflow filename (e.g., "tts_edge.json") |
| `display_name` | `string` | Display name with source info |
| `source` | `string` | Source: "runninghub" or "selfhost" |
| `path` | `string` | Full path to workflow file |
| `key` | `string` | Workflow key (source/name) |
| `workflow_id` | `string \| null` | RunningHub workflow ID (if applicable) |

### TemplateInfo

Schema for template information defined in [api/schemas/resources.py:38-48]():

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Template filename |
| `display_name` | `string` | Display name |
| `size` | `string` | Size string (e.g., "1080x1920") |
| `width` | `integer` | Width in pixels |
| `height` | `integer` | Height in pixels |
| `orientation` | `string` | "portrait", "landscape", or "square" |
| `path` | `string` | Full path to template file |
| `key` | `string` | Template key (size/name) |

Sources: [api/schemas/video.py:21-99](), [api/schemas/resources.py:21-69]()

## API Usage Examples

### Example 1: Simple Video Generation (Synchronous)

```bash
curl -X POST "http://localhost:8000/api/video/generate/sync" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Artificial intelligence is transforming how we work and live.",
    "mode": "generate",
    "n_scenes": 3,
    "title": "AI Revolution",
    "frame_template": "1080x1920/image_default.html"
  }'
```

### Example 2: Video Generation with Custom Settings (Asynchronous)

```bash
# Step 1: Submit video generation request
curl -X POST "http://localhost:8000/api/video/generate/async" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "The power of compound interest over decades.",
    "mode": "generate",
    "n_scenes": 5,
    "frame_template": "1080x1920/modern.html",
    "tts_workflow": "runninghub/tts_edge.json",
    "bgm_path": "bgm/default.mp3",
    "bgm_volume": 0.2
  }'

# Response: {"task_id": "550e8400-e29b-41d4-a716-446655440000"}

# Step 2: Poll task status
curl "http://localhost:8000/api/tasks/550e8400-e29b-41d4-a716-446655440000"

# Step 3: Download video when completed
curl "http://localhost:8000/api/files/abc123.mp4" -o video.mp4
```

### Example 3: List Available Resources

```bash
# List TTS workflows
curl "http://localhost:8000/api/resources/workflows/tts"

# List media workflows (includes image and video)
curl "http://localhost:8000/api/resources/workflows/media"

# List templates
curl "http://localhost:8000/api/resources/templates"

# List BGM files
curl "http://localhost:8000/api/resources/bgm"
```

### Example 4: Render Single Frame

```bash
curl -X POST "http://localhost:8000/api/frame/render" \
  -H "Content-Type: application/json" \
  -d '{
    "template": "1080x1920/default.html",
    "title": "Chapter 1",
    "text": "Once upon a time in a digital world...",
    "image": "resources/example.png"
  }'
```

### Example 5: Get Template Parameters

```bash
curl "http://localhost:8000/api/frame/template/params?template=1080x1920/image_default.html"
```

Sources: [api/routers/video.py](), [api/routers/resources.py](), [api/routers/frame.py]()

## Best Practices

### 1. Asynchronous Generation for Long Videos

For videos with more than 5 scenes or expected duration > 30 seconds, always use the `/api/video/generate/async` endpoint to avoid HTTP timeouts. Poll the task status endpoint every 2-5 seconds to check progress.

### 2. Resource Discovery

Before making generation requests, call the resource discovery endpoints to:
- List available TTS workflows and select appropriate voice
- List available templates and choose desired video dimensions
- Verify custom workflows are properly loaded

### 3. Error Handling

Implement retry logic with exponential backoff for 500 errors, as these may be transient failures from external AI services (ComfyUI, LLM providers). For 400 errors, validate request parameters before retrying.

### 4. File Management

Generated files are stored in the `output/` directory and should be cleaned up by the client after download. The API does not automatically delete old files.

### 5. Task Lifecycle Management

For async tasks, implement timeout logic to handle cases where tasks may get stuck. Recommended timeout: 5 minutes for small videos, 30 minutes for large videos.

Sources: [api/routers/video.py:88-176](), [api/routers/video.py:178-214]()

## API Server Configuration

The API server can be started with custom configuration:

```bash
# Default configuration (0.0.0.0:8000)
uv run python api/app.py

# Custom host and port
uv run python api/app.py --host 127.0.0.1 --port 8080

# Enable auto-reload for development
uv run python api/app.py --reload
```

The server configuration is defined in [api/app.py:160-190]() and supports the following command-line arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--host` | `0.0.0.0` | Host to bind to |
| `--port` | `8000` | Port to bind to |
| `--reload` | `false` | Enable auto-reload (development only) |

For production deployment, see [Docker Deployment](#6.1) and [Production Considerations](#6.4).

Sources: [api/app.py:160-191]()

---

# Page: Data Model Reference

# Data Model Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/tasks/models.py](api/tasks/models.py)
- [pixelle_video/models/media.py](pixelle_video/models/media.py)
- [pixelle_video/models/progress.py](pixelle_video/models/progress.py)
- [pixelle_video/models/storyboard.py](pixelle_video/models/storyboard.py)
- [pixelle_video/services/frame_processor.py](pixelle_video/services/frame_processor.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)

</details>



This page provides comprehensive reference documentation for all data models and schemas used throughout the Pixelle-Video system. These models form the type-safe foundation for configuration management, state tracking, and API communication.

**Purpose**: Document all Pydantic models, dataclasses, and schemas used for data validation, serialization, and API contracts. This includes configuration models, storyboard/video generation models, and API request/response schemas.

**Scope**: This page covers data structure definitions only. For configuration management behavior, see [Configuration Management](#5.1). For video generation workflows that use these models, see [Video Generation Pipelines](#3.3). For API endpoint documentation, see [REST API Reference](#8.2).

---

## Data Model Architecture

The Pixelle-Video data models are organized into three primary categories:

1. **Configuration Models**: Type-safe configuration schema with validation
2. **Generation Models**: State tracking for video generation workflows
3. **API Schemas**: Request/response contracts for REST API endpoints

**Model Architecture Diagram**

```mermaid
graph TB
    subgraph "Configuration Models"
        PixelleVideoConfig["PixelleVideoConfig"]
        LLMConfig["LLMConfig"]
        ComfyUIConfig["ComfyUIConfig"]
        TTSSubConfig["TTSSubConfig"]
        ImageSubConfig["ImageSubConfig"]
        VideoSubConfig["VideoSubConfig"]
        TemplateConfig["TemplateConfig"]
        
        PixelleVideoConfig --> LLMConfig
        PixelleVideoConfig --> ComfyUIConfig
        PixelleVideoConfig --> TemplateConfig
        ComfyUIConfig --> TTSSubConfig
        ComfyUIConfig --> ImageSubConfig
        ComfyUIConfig --> VideoSubConfig
    end
    
    subgraph "Generation Models"
        Storyboard["Storyboard"]
        StoryboardConfig["StoryboardConfig"]
        StoryboardFrame["StoryboardFrame"]
        ContentMetadata["ContentMetadata"]
        VideoGenerationResult["VideoGenerationResult"]
        MediaResult["MediaResult"]
        ProgressEvent["ProgressEvent"]
        
        Storyboard --> StoryboardConfig
        Storyboard --> StoryboardFrame
        Storyboard --> ContentMetadata
        VideoGenerationResult --> Storyboard
    end
    
    subgraph "API Request Schemas"
        TTSSynthesizeRequest["TTSSynthesizeRequest"]
        ImageGenerateRequest["ImageGenerateRequest"]
        FrameRenderRequest["FrameRenderRequest"]
        Task["Task"]
        TaskProgress["TaskProgress"]
    end
    
    subgraph "API Response Schemas"
        TTSSynthesizeResponse["TTSSynthesizeResponse"]
        ImageGenerateResponse["ImageGenerateResponse"]
        FrameRenderResponse["FrameRenderResponse"]
        WorkflowListResponse["WorkflowListResponse"]
        TemplateListResponse["TemplateListResponse"]
        Task["Task"]
    end
    
    subgraph "Unified Service Layer"
        CoreService["PixelleVideoCore"]
    end
    
    CoreService -.reads.-> PixelleVideoConfig
    CoreService -.creates.-> Storyboard
    CoreService -.accepts.-> TTSSynthesizeRequest
    CoreService -.returns.-> VideoGenerationResult
    CoreService -.uses.-> MediaResult
    CoreService -.emits.-> ProgressEvent
    CoreService -.manages.-> Task
```

**Sources**: [pixelle_video/config/schema.py:1-111](), [pixelle_video/models/storyboard.py:1-142](), [pixelle_video/models/media.py:1-61](), [pixelle_video/models/progress.py:1-64](), [api/tasks/models.py:1-71](), [api/schemas/tts.py:1-54](), [api/schemas/image.py](), [api/schemas/frame.py:1-50]()

---

## Configuration Models

Configuration models provide type-safe access to system configuration with Pydantic validation. All configuration models are defined in [pixelle_video/config/schema.py:1-111]().

### PixelleVideoConfig

Root configuration model that encapsulates all system settings.

**Location**: [pixelle_video/config/schema.py:88-110]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `project_name` | `str` | `"Pixelle-Video"` | Project name identifier |
| `llm` | `LLMConfig` | `LLMConfig()` | LLM configuration |
| `comfyui` | `ComfyUIConfig` | `ComfyUIConfig()` | ComfyUI configuration |
| `template` | `TemplateConfig` | `TemplateConfig()` | Template configuration |

**Methods**:

- `is_llm_configured() -> bool`: Check if LLM is properly configured (all fields non-empty)
- `validate_required() -> bool`: Validate required configuration completeness
- `to_dict() -> dict`: Convert to dictionary for backward compatibility

**Usage Example**:

```python
from pixelle_video.config import config_manager

# Access configuration
config = config_manager.config
if config.is_llm_configured():
    api_key = config.llm.api_key
```

**Sources**: [pixelle_video/config/schema.py:88-110]()

---

### LLMConfig

Configuration for Large Language Model API access.

**Location**: [pixelle_video/config/schema.py:22-27]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `api_key` | `str` | `""` | LLM API Key |
| `base_url` | `str` | `""` | LLM API Base URL |
| `model` | `str` | `""` | LLM Model Name |

**Supported Providers**:

| Provider | base_url | model |
|----------|----------|-------|
| Qwen Max | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-max` |
| OpenAI GPT-4o | `https://api.openai.com/v1` | `gpt-4o` |
| DeepSeek | `https://api.deepseek.com` | `deepseek-chat` |
| Ollama (Local) | `http://localhost:11434/v1` | `llama3.2` |

**Sources**: [pixelle_video/config/schema.py:22-27]()

---

### ComfyUIConfig

Configuration for ComfyUI integration, including global settings and service-specific configurations.

**Location**: [pixelle_video/config/schema.py:71-78]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `comfyui_url` | `str` | `"http://127.0.0.1:8188"` | ComfyUI Server URL |
| `runninghub_api_key` | `Optional[str]` | `None` | RunningHub API Key (optional) |
| `tts` | `TTSSubConfig` | `TTSSubConfig()` | TTS-specific configuration |
| `image` | `ImageSubConfig` | `ImageSubConfig()` | Image-specific configuration |
| `video` | `VideoSubConfig` | `VideoSubConfig()` | Video-specific configuration |

**Docker Note**: When running in Docker, `comfyui_url` should use `host.docker.internal:8188` (Mac/Windows) or host IP address (Linux).

**Sources**: [pixelle_video/config/schema.py:71-78]()

---

### TTSSubConfig

TTS-specific configuration supporting both local Edge TTS and ComfyUI workflows.

**Location**: [pixelle_video/config/schema.py:40-51]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `inference_mode` | `str` | `"local"` | TTS inference mode: `"local"` or `"comfyui"` |
| `local` | `TTSLocalConfig` | `TTSLocalConfig()` | Local TTS (Edge TTS) configuration |
| `comfyui` | `TTSComfyUIConfig` | `TTSComfyUIConfig()` | ComfyUI TTS configuration |

**Properties**:

- `default_workflow`: Read-only property for backward compatibility, delegates to `comfyui.default_workflow`

**Sub-Models**:

#### TTSLocalConfig

Local Edge TTS configuration.

**Location**: [pixelle_video/config/schema.py:29-33]()

| Field | Type | Default | Constraints | Description |
|-------|------|---------|-------------|-------------|
| `voice` | `str` | `"zh-CN-YunjianNeural"` | - | Edge TTS voice ID |
| `speed` | `float` | `1.2` | `0.5 <= x <= 2.0` | Speech speed multiplier |

#### TTSComfyUIConfig

ComfyUI TTS configuration.

**Location**: [pixelle_video/config/schema.py:35-38]()

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `default_workflow` | `Optional[str]` | `None` | Default TTS workflow (optional) |

**Sources**: [pixelle_video/config/schema.py:29-51]()

---

### ImageSubConfig

Image generation configuration.

**Location**: [pixelle_video/config/schema.py:53-60]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `default_workflow` | `Optional[str]` | `None` | Default image workflow (required, no fallback) |
| `prompt_prefix` | `str` | `"Minimalist black-and-white matchstick figure style illustration, clean lines, simple sketch style"` | Prompt prefix prepended to all image generation prompts |

**Workflow Options**:
- `runninghub/image_flux.json` (recommended, no local setup)
- `selfhost/image_flux.json` (requires local ComfyUI)

**Sources**: [pixelle_video/config/schema.py:53-60]()

---

### VideoSubConfig

Video generation configuration.

**Location**: [pixelle_video/config/schema.py:62-69]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `default_workflow` | `Optional[str]` | `None` | Default video workflow (required, no fallback) |
| `prompt_prefix` | `str` | `"Minimalist black-and-white matchstick figure style illustration, clean lines, simple sketch style"` | Prompt prefix prepended to all video generation prompts |

**Workflow Options**:
- `runninghub/video_wan2.1_fusionx.json` (recommended, no local setup)
- `selfhost/video_wan2.1_fusionx.json` (requires local ComfyUI)

**Sources**: [pixelle_video/config/schema.py:62-69]()

---

### TemplateConfig

Template system configuration.

**Location**: [pixelle_video/config/schema.py:80-86]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `default_template` | `str` | `"1080x1920/default.html"` | Default frame template path |

**Template Naming Convention**:
- `static_*.html`: Static style templates (no AI-generated media)
- `image_*.html`: Templates requiring AI-generated images
- `video_*.html`: Templates requiring AI-generated videos

**Sources**: [pixelle_video/config/schema.py:80-86]()

---

### Configuration Model Relationships

**Configuration Hierarchy Diagram**

```mermaid
graph TB
    subgraph "Root Configuration"
        PVC["PixelleVideoConfig<br/>config.yaml"]
    end
    
    subgraph "LLM Configuration"
        LLM["LLMConfig<br/>api_key, base_url, model"]
    end
    
    subgraph "ComfyUI Configuration Tree"
        CUI["ComfyUIConfig<br/>comfyui_url<br/>runninghub_api_key"]
        
        TTS["TTSSubConfig<br/>inference_mode"]
        TTSLocal["TTSLocalConfig<br/>voice, speed"]
        TTSComfy["TTSComfyUIConfig<br/>default_workflow"]
        
        IMG["ImageSubConfig<br/>default_workflow<br/>prompt_prefix"]
        
        VID["VideoSubConfig<br/>default_workflow<br/>prompt_prefix"]
        
        CUI --> TTS
        TTS --> TTSLocal
        TTS --> TTSComfy
        CUI --> IMG
        CUI --> VID
    end
    
    subgraph "Template Configuration"
        TMPL["TemplateConfig<br/>default_template"]
    end
    
    PVC --> LLM
    PVC --> CUI
    PVC --> TMPL
    
    subgraph "Configuration Manager"
        CM["ConfigManager<br/>Singleton"]
        CM -.loads.-> PVC
        CM -.validates.-> LLM
        CM -.validates.-> TMPL
    end
```

**Sources**: [pixelle_video/config/schema.py:1-111]()

---

## Generation Models

Generation models track the state of video generation workflows. These models use Python dataclasses for simplicity and are defined in [pixelle_video/models/storyboard.py:1-142](), [pixelle_video/models/media.py:1-61](), and [pixelle_video/models/progress.py:1-64]().

### Storyboard

Complete storyboard representing the entire video generation project.

**Location**: [pixelle_video/models/storyboard.py:92-131]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `title` | `str` | - | Video title |
| `config` | `StoryboardConfig` | - | Configuration parameters |
| `frames` | `List[StoryboardFrame]` | `[]` | List of storyboard frames |
| `content_metadata` | `Optional[ContentMetadata]` | `None` | Content metadata (optional) |
| `final_video_path` | `Optional[str]` | `None` | Path to final video |
| `total_duration` | `float` | `0.0` | Total video duration (seconds) |
| `created_at` | `Optional[datetime]` | `datetime.now()` | Creation timestamp |
| `completed_at` | `Optional[datetime]` | `None` | Completion timestamp |

**Properties**:

- `is_completed -> bool`: Check if all frames have `video_segment_path` set [pixelle_video/models/storyboard.py:117-122]()
- `progress -> float`: Return processing progress (0.0-1.0) based on completed frames [pixelle_video/models/storyboard.py:124-131]()

**Usage Pattern**:

```python
storyboard = Storyboard(
    title="My Video",
    config=StoryboardConfig(media_width=1920, media_height=1080, n_storyboard=5)
)

# Add frames during generation
storyboard.frames.append(StoryboardFrame(...))

# Check progress
if storyboard.is_completed:
    print(f"Video complete: {storyboard.final_video_path}")
```

**Sources**: [pixelle_video/models/storyboard.py:92-131]()

---

### StoryboardConfig

Configuration parameters for storyboard generation.

**Location**: [pixelle_video/models/storyboard.py:23-53]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `media_width` | `int` | - | Media width (image or video, required) |
| `media_height` | `int` | - | Media height (image or video, required) |
| `task_id` | `Optional[str]` | `None` | Task ID for file isolation (auto-generated if None) |
| `n_storyboard` | `int` | `5` | Number of storyboard frames |
| `min_narration_words` | `int` | `5` | Min narration word count |
| `max_narration_words` | `int` | `20` | Max narration word count |
| `min_image_prompt_words` | `int` | `30` | Min image prompt word count |
| `max_image_prompt_words` | `int` | `60` | Max image prompt word count |
| `video_fps` | `int` | `30` | Frame rate |
| `tts_inference_mode` | `str` | `"local"` | TTS inference mode: `"local"` or `"comfyui"` |
| `voice_id` | `Optional[str]` | `None` | Voice ID (Edge TTS voice or workflow-specific) |
| `tts_workflow` | `Optional[str]` | `None` | TTS workflow filename (None = use default) |
| `tts_speed` | `Optional[float]` | `None` | TTS speed multiplier (0.5-2.0) |
| `ref_audio` | `Optional[str]` | `None` | Reference audio for voice cloning (ComfyUI only) |
| `media_workflow` | `Optional[str]` | `None` | Media workflow filename (image or video, None = use default) |
| `frame_template` | `str` | `"1080x1920/default.html"` | Template path with size |
| `template_params` | `Optional[Dict[str, Any]]` | `None` | Custom template parameters |

**Note**: `media_width` and `media_height` are required fields for `StoryboardConfig` [pixelle_video/models/storyboard.py:26-27]().

**Sources**: [pixelle_video/models/storyboard.py:23-53]()

---

### StoryboardFrame

Single frame in the storyboard representing one scene.

**Location**: [pixelle_video/models/storyboard.py:56-77]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `index` | `int` | - | Frame index (0-based) |
| `narration` | `str` | - | Narration text |
| `image_prompt` | `str` | - | Image generation prompt (can be None for text-only or video) |
| `audio_path` | `Optional[str]` | `None` | Audio file path |
| `media_type` | `Optional[str]` | `None` | Media type: `"image"` or `"video"` (None if no media) |
| `image_path` | `Optional[str]` | `None` | Original image path (for image type) |
| `video_path` | `Optional[str]` | `None` | Original video path (for video type, before composition) |
| `composed_image_path` | `Optional[str]` | `None` | Composed image path (with subtitles, for image type) |
| `video_segment_path` | `Optional[str]` | `None` | Final video segment path |
| `duration` | `float` | `0.0` | Frame duration (seconds, from audio or video) |
| `created_at` | `Optional[datetime]` | `datetime.now()` | Creation timestamp |

**Processing Stages**:

1. Generate `audio_path` (TTS) [pixelle_video/services/frame_processor.py:91-92]()
2. Generate `image_path` or `video_path` (Media Service) [pixelle_video/services/frame_processor.py:107-113]()
3. Generate `composed_image_path` (HTML Frame Generator) [pixelle_video/services/frame_processor.py:129-130]()
4. Generate `video_segment_path` (FFmpeg) [pixelle_video/services/frame_processor.py:141-142]()

**Sources**: [pixelle_video/models/storyboard.py:56-77](), [pixelle_video/services/frame_processor.py:56-142]()

---

### ContentMetadata

Optional metadata for content-based video generation.

**Location**: [pixelle_video/models/storyboard.py:80-89]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `title` | `str` | - | Content title |
| `author` | `Optional[str]` | `None` | Author/creator |
| `subtitle` | `Optional[str]` | `None` | Subtitle |
| `genre` | `Optional[str]` | `None` | Genre/category |
| `summary` | `Optional[str]` | `None` | Content summary |
| `publication_year` | `Optional[str]` | `None` | Publication year |
| `cover_url` | `Optional[str]` | `None` | Cover/thumbnail image URL |

**Use Case**: When generating videos about books, articles, or other content, this metadata enriches the LLM context for better narration generation.

**Sources**: [pixelle_video/models/storyboard.py:80-89]()

---

### VideoGenerationResult

Final result of video generation containing all metadata.

**Location**: [pixelle_video/models/storyboard.py:134-141]()

**Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `video_path` | `str` | - | Final video path |
| `storyboard` | `Storyboard` | - | Complete storyboard |
| `duration` | `float` | - | Total duration (seconds) |
| `file_size` | `int` | - | File size (bytes) |
| `created_at` | `datetime` | `datetime.now()` | Creation timestamp |

**Sources**: [pixelle_video/models/storyboard.py:134-141]()

---

### MediaResult

Result of media generation (image or video) from ComfyUI workflows.

**Location**: [pixelle_video/models/media.py:21-61]()

**Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `media_type` | `Literal["image", "video"]` | Type of generated media |
| `url` | `str` | URL or path to the generated media |
| `duration` | `Optional[float]` | Duration in seconds (only for video) |

**Properties**:

- `is_image -> bool`: Checks if `media_type` is "image" [pixelle_video/models/media.py:53-55]()
- `is_video -> bool`: Checks if `media_type` is "video" [pixelle_video/models/media.py:57-59]()

**Usage**: Returned by `MediaService` after executing a ComfyUI workflow [pixelle_video/services/media.py:129-130]().

**Sources**: [pixelle_video/models/media.py:21-61](), [pixelle_video/services/media.py:110-130]()

---

### ProgressEvent

Structured progress event for video generation, used for UI updates.

**Location**: [pixelle_video/models/progress.py:24-64]()

**Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `event_type` | `str` | Type of event (e.g., `"generating_narrations"`, `"frame_step"`, `"concatenating"`) |
| `progress` | `float` | Progress value from 0.0 to 1.0 |
| `frame_current` | `Optional[int]` | Current frame number (1-based, optional) |
| `frame_total` | `Optional[int]` | Total number of frames (optional) |
| `step` | `Optional[int]` | Current step within frame (1-4, optional) |
| `action` | `Optional[str]` | Action being performed (e.g., `"audio"`, `"image"`, `"compose"`, `"video"`, optional) |
| `extra_info` | `Optional[str]` | Additional information (e.g., batch progress) |

**Validation**: `progress` must be between 0.0 and 1.0 [pixelle_video/models/progress.py:60-64]().

**Usage**: Emitted by `FrameProcessor` and other services to report progress [pixelle_video/services/frame_processor.py:85-92]().

**Sources**: [pixelle_video/models/progress.py:24-64](), [pixelle_video/services/frame_processor.py:28-30]()

---

### Generation Model Relationships

**Storyboard State Machine Diagram**

```mermaid
stateDiagram-v2
    [*] --> StoryboardCreated: Create Storyboard with StoryboardConfig
    
    StoryboardCreated --> FramesGenerated: Add StoryboardFrame objects
    
    FramesGenerated --> AudioGeneration: For each frame
    AudioGeneration --> MediaGeneration: Set audio_path
    MediaGeneration --> FrameComposition: Set image_path or video_path
    FrameComposition --> SegmentCreation: Set composed_image_path
    SegmentCreation --> FramesGenerated: Set video_segment_path
    
    FramesGenerated --> VideoConcatenation: All frames complete
    VideoConcatenation --> VideoGenerated: Set final_video_path
    
    VideoGenerated --> [*]: Return VideoGenerationResult
    
    note right of StoryboardCreated
        Storyboard.progress = 0.0
        Storyboard.is_completed = False
    end note
    
    note right of VideoGenerated
        Storyboard.progress = 1.0
        Storyboard.is_completed = True
    end note
```

**Sources**: [pixelle_video/models/storyboard.py:1-142]()

---

## API Schemas

API schemas define request and response contracts for REST API endpoints. These models use Pydantic for validation and automatic OpenAPI documentation.

### Task Management Schemas

These models are used for tracking asynchronous video generation tasks via the REST API.

#### TaskStatus

Enum for task status.

**Location**: [api/tasks/models.py:23-30]()

| Value | Description |
|-------|-------------|
| `"pending"` | Task is queued |
| `"running"` | Task is currently executing |
| `"completed"` | Task finished successfully |
| `"failed"` | Task failed |
| `"cancelled"` | Task was cancelled |

#### TaskType

Enum for task type.

**Location**: [api/tasks/models.py:33-36]()

| Value | Description |
|-------|-------------|
| `"video_generation"` | A video generation task |

#### TaskProgress

Progress information for a task.

**Location**: [api/tasks/models.py:39-44]()

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `current` | `int` | `0` | Current progress value |
| `total` | `int` | `0` | Total progress value |
| `percentage` | `float` | `0.0` | Percentage completed (0.0-1.0) |
| `message` | `str` | `""` | Current status message |

#### Task

Main model for representing an asynchronous task.

**Location**: [api/tasks/models.py:47-71]()

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `task_id` | `str` | - | Unique identifier for the task |
| `task_type` | `TaskType` | - | Type of task |
| `status` | `TaskStatus` | `TaskStatus.PENDING` | Current status of the task |
| `progress` | `Optional[TaskProgress]` | `None` | Detailed progress information |
| `result` | `Optional[Any]` | `None` | Result of the task (e.g., `VideoGenerationResult` for video tasks) |
| `error` | `Optional[str]` | `None` | Error message if task failed |
| `created_at` | `datetime` | `datetime.now()` | Timestamp when task was created |
| `started_at` | `Optional[datetime]` | `None` | Timestamp when task started |
| `completed_at` | `Optional[datetime]` | `None` | Timestamp when task completed |
| `request_params` | `Optional[dict]` | `None` | Parameters used to create the task |

**Sources**: [api/tasks/models.py:1-71]()

---

### TTS API Schemas

#### TTSSynthesizeRequest

**Location**: [api/schemas/tts.py:21-44]()

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | `str` | Yes | Text to synthesize |
| `workflow` | `Optional[str]` | No | TTS workflow key (e.g., `"runninghub/tts_edge.json"`) |
| `ref_audio` | `Optional[str]` | No | Reference audio path for voice cloning |
| `voice_id` | `Optional[str]` | No | Voice ID (deprecated, use workflow instead) |

**Example**:
```json
{
  "text": "Hello, welcome to Pixelle-Video!",
  "workflow": "runninghub/tts_edge.json",
  "ref_audio": null
}
```

#### TTSSynthesizeResponse

**Location**: [api/schemas/tts.py:47-53]()

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Always `True` for successful responses |
| `message` | `str` | Always `"Success"` |
| `audio_path` | `str` | Path to generated audio file |
| `duration` | `float` | Audio duration in seconds |

**Sources**: [api/schemas/tts.py:1-54]()

---

### Image API Schemas

#### ImageGenerateRequest

**Location**: [api/schemas/image.py]()

| Field | Type | Required | Default | Constraints | Description |
|-------|------|----------|---------|-------------|-------------|
| `prompt` | `str` | Yes | - | - | Image description/prompt |
| `width` | `int` | No | `1024` | 512-2048 | Image width |
| `height` | `int` | No | `1024` | 512-2048 | Image height |
| `workflow` | `Optional[str]` | No | `None` | - | Optional custom workflow filename |

#### ImageGenerateResponse

**Location**: [api/schemas/image.py]()

| Field | Type | Description |
|-------|------|-------------|
| `image_path` | `str` | Path to generated image file |

**Note**: This endpoint only accepts image workflows. Video workflows return an error.

**Sources**: [api/schemas/image.py]()

---

### Frame Rendering Schemas

#### FrameRenderRequest

**Location**: [api/schemas/frame.py:21-40]()

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `template` | `str` | Yes | Template key (e.g., `"1080x1920/default.html"`) or just filename |
| `title` | `Optional[str]` | No | Frame title (optional) |
| `text` | `str` | Yes | Frame text content |
| `image` | `str` | Yes | Image path or URL |

**Example**:
```json
{
  "template": "1080x1920/default.html",
  "title": "Sample Title",
  "text": "This is a sample text for the frame.",
  "image": "resources/example.png"
}
```

#### FrameRenderResponse

**Location**: [api/schemas/frame.py:42-49]()

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Always `True` for successful responses |
| `message` | `str` | Always `"Success"` |
| `frame_path` | `str` | Path to generated frame image |
| `width` | `int` | Frame width in pixels |
| `height` | `int` | Frame height in pixels |

**Sources**: [api/schemas/frame.py:1-50]()

---

### Resource Discovery Schemas

#### WorkflowInfo

**Location**: [api/schemas/resources.py:21-29]()

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Workflow filename |
| `display_name` | `str` | Display name with source info |
| `source` | `str` | Source (`"runninghub"` or `"selfhost"`) |
| `path` | `str` | Full path to workflow file |
| `key` | `str` | Workflow key (source/name) |
| `workflow_id` | `Optional[str]` | RunningHub workflow ID (if applicable) |

#### WorkflowListResponse

**Location**: [api/schemas/resources.py:31-36]()

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Always `True` |
| `message` | `str` | Always `"Success"` |
| `workflows` | `List[WorkflowInfo]` | List of available workflows |

**Sources**: [api/schemas/resources.py:1-70]()

---

#### TemplateInfo

**Location**: [api/schemas/resources.py:38-48]()

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Template filename |
| `display_name` | `str` | Display name |
| `size` | `str` | Size (e.g., `"1080x1920"`) |
| `width` | `int` | Width in pixels |
| `height` | `int` | Height in pixels |
| `orientation` | `str` | Orientation (`"portrait"`, `"landscape"`, `"square"`) |
| `path` | `str` | Full path to template file |
| `key` | `str` | Template key (size/name) |

#### TemplateListResponse

**Location**: [api/schemas/resources.py:50-55]()

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Always `True` |
| `message` | `str` | Always `"Success"` |
| `templates` | `List[TemplateInfo]` | List of available templates |

**Sources**: [api/schemas/resources.py:38-55]()

---

#### BGMInfo

**Location**: [api/schemas/resources.py:57-62]()

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | BGM filename |
| `path` | `str` | Full path to BGM file |
| `source` | `str` | Source (`"default"` or `"custom"`) |

#### BGMListResponse

**Location**: [api/schemas/resources.py:64-69]()

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Always `True` |
| `message` | `str` | Always `"Success"` |
| `bgm_files` | `List[BGMInfo]` | List of available BGM files |

**Supported Audio Formats**: mp3, wav, flac, m4a, aac, ogg

**Sources**: [api/schemas/resources.py:57-69]()

---

## Data Model Usage Patterns

### Configuration Access Pattern

```mermaid
graph LR
    App["Application Code"]
    CM["ConfigManager<br/>Singleton"]
    PVC["PixelleVideoConfig<br/>In-Memory"]
    YAML["config.yaml<br/>File"]
    
    App -->|"config_manager.config"| CM
    CM -->|reads| PVC
    CM -->|"load/save"| YAML
    PVC -->|nested access| LLM["LLMConfig"]
    PVC -->|nested access| CUI["ComfyUIConfig"]
    
    App -->|"config_manager.update(dict)"| CM
    App -->|"config_manager.save()"| CM
```

**Usage**:
```python
from pixelle_video.config import config_manager

# Read configuration
api_key = config_manager.config.llm.api_key
workflow = config_manager.config.comfyui.image.default_workflow

# Update configuration
config_manager.update({"llm": {"api_key": "new-key"}})
config_manager.save()

# Validate
if config_manager.validate():
    print("Configuration is valid")
```

**Sources**: [pixelle_video/config/schema.py:1-111]()

---

### Storyboard Generation Pattern

**Storyboard Processing Flow**

```mermaid
sequenceDiagram
    participant Pipeline as BasePipeline
    participant SB as Storyboard
    participant Frame as StoryboardFrame
    participant TTS as TTS Service
    participant Media as Media Service
    participant HTML as HTMLFrameGenerator
    participant FFmpeg as FFmpeg
    
    Pipeline->>SB: Create Storyboard
    Note over SB: config=StoryboardConfig<br/>frames=[]
    
    loop For each scene
        Pipeline->>Frame: Create StoryboardFrame
        Note over Frame: narration<br/>image_prompt
        
        Pipeline->>TTS: Generate audio
        TTS-->>Frame: audio_path
        
        Pipeline->>Media: Generate media
        Media-->>Frame: image_path or video_path
        
        Pipeline->>HTML: Compose frame
        HTML-->>Frame: composed_image_path
        
        Pipeline->>FFmpeg: Create segment
        FFmpeg-->>Frame: video_segment_path
        
        SB->>SB: Add frame
    end
    
    Pipeline->>FFmpeg: Concatenate segments
    FFmpeg-->>SB: final_video_path
    
    Pipeline->>Pipeline: Return VideoGenerationResult
```

**Sources**: [pixelle_video/models/storyboard.py:92-141]()

---

### API Request/Response Pattern

**REST API Data Flow**

```mermaid
graph TB
    Client["Client Application"]
    
    subgraph "FastAPI Application"
        Router["API Router"]
        Schema["Request Schema<br/>Pydantic Validation"]
        Service["Core Service"]
        Response["Response Schema"]
    end
    
    Client -->|"POST JSON"| Router
    Router --> Schema
    Schema -.validates.-> Service
    Service --> Response
    Response -->|"JSON"| Client
    
    Schema -.invalid.-> Error["HTTPException<br/>422 Validation Error"]
    Error -.->|"JSON"| Client
```

**Example Flow** (TTS endpoint):

1. Client sends: `{"text": "Hello", "workflow": "runninghub/tts_edge.json"}`
2. FastAPI validates against `TTSSynthesizeRequest`
3. Service generates audio
4. Response formatted as `TTSSynthesizeResponse`
5. Client receives: `{"success": true, "audio_path": "temp/abc123.mp3", "duration": 2.5}`

**Sources**: [api/schemas/tts.py:21-53]()

---

## Model Validation and Constraints

### Pydantic Validation Features

All configuration and API schemas use Pydantic for automatic validation:

| Feature | Example | Description |
|---------|---------|-------------|
| Type validation | `speed: float` | Ensures field is correct type |
| Range constraints | `ge=0.5, le=2.0` | Numeric range validation |
| Optional fields | `Optional[str] = None` | Nullable fields |
| Default values | `default="local"` | Automatic defaults |
| Field descriptions | `Field(description="...")` | OpenAPI documentation |
| Custom validation | `is_llm_configured()` | Business logic validation |

**Example Validation Error**:

```python
# Invalid speed value
# This example is conceptual as PixelleVideoConfig is not directly instantiated
# but loaded via ConfigManager.
# If a direct instantiation were to happen, Pydantic would raise ValidationError.
# config = PixelleVideoConfig(
#     comfyui=ComfyUIConfig(
#         tts=TTSSubConfig(
#             local=TTSLocalConfig(speed=3.0)  # Error: must be <= 2.0
#         )
#     )
# )
# Raises: ValidationError
```

**Sources**: [pixelle_video/config/schema.py:1-111]()

---

### Required vs Optional Fields

**Configuration Fields**:

| Model | Required Fields | Optional Fields |
|-------|----------------|-----------------|
| `LLMConfig` | All (api_key, base_url, model) | None |
| `ComfyUIConfig` | comfyui_url | runninghub_api_key |
| `ImageSubConfig` | default_workflow | prompt_prefix (has default) |
| `VideoSubConfig` | default_workflow | prompt_prefix (has default) |

**Storyboard Fields**:

| Model | Required Fields | Optional Fields |
|-------|----------------|-----------------|
| `StoryboardConfig` | media_width, media_height | task_id, n_storyboard, voice_id, ref_audio, etc. |
| `StoryboardFrame` | index, narration, image_prompt | All resource paths |
| `ContentMetadata` | title | All other fields |

**Sources**: [pixelle_video/config/schema.py:22-86](), [pixelle_video/models/storyboard.py:23-89]()

---

## Best Practices

### Configuration Management

1. **Use ConfigManager singleton**: Never instantiate `PixelleVideoConfig` directly
   ```python
   from pixelle_video.config import config_manager
   config = config_manager.config  # ✓ Correct
   ```

2. **Update with validation**: Use `update()` method to ensure validation
   ```python
   config_manager.update({"llm": {"api_key": "new-key"}})  # ✓ Validates
   config_manager.save()  # Persist to file
   ```

3. **Check configuration**: Always validate before critical operations
   ```python
   if not config_manager.validate():
       raise RuntimeError("LLM not configured")
   ```

**Sources**: [pixelle_video/config/schema.py:1-111]()

---

### Storyboard Handling

1. **Initialize with StoryboardConfig**: Always provide explicit configuration
   ```python
   config = StoryboardConfig(
       media_width=1920,
       media_height=1080,
       n_storyboard=5,
       frame_template="1080x1920/modern.html"
   )
   storyboard = Storyboard(title="My Video", config=config)
   ```

2. **Track progress**: Use built-in properties for monitoring
   ```python
   progress = storyboard.progress  # 0.0 to 1.0
   if storyboard.is_completed:
       print(f"Video ready: {storyboard.final_video_path}")
   ```

3. **Incremental updates**: Update frames as resources are generated
   ```python
   frame = storyboard.frames[0]
   frame.audio_path = "temp/audio.mp3"
   frame.image_path = "temp/image.png"
   # ... continue processing
   ```

**Sources**: [pixelle_video/models/storyboard.py:92-131]()

---

### API Schema Design

1. **Use Pydantic BaseModel**: All API schemas inherit from `BaseModel`
   ```python
   from pydantic import BaseModel, Field
   
   class MyRequest(BaseModel):
       text: str = Field(..., description="Input text")
   ```

2. **Provide examples**: Include `json_schema_extra` for API documentation
   ```python
   class Config:
       json_schema_extra = {
           "example": {"text": "Hello world"}
       }
   ```

3. **Consistent response format**: All responses include `success` and `message`
   ```python
   class MyResponse(BaseModel):
       success: bool = True
       message: str = "Success"
       data: str
   ```

**Sources**: [api/schemas/tts.py:21-53](), [api/schemas/frame.py:21-49]()

---

## Related Pages

- [Configuration Management](#5.1) - Runtime configuration behavior
- [Data Models](#3.4) - High-level data model overview
- [REST API Reference](#8.2) - Complete API endpoint documentation
- [Configuration Schema](#8.1) - Detailed config.yaml reference

---

# Page: Utility Functions Reference

# Utility Functions Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/base.py](pixelle_video/pipelines/base.py)
- [pixelle_video/prompts/video_generation.py](pixelle_video/prompts/video_generation.py)
- [pixelle_video/services/video.py](pixelle_video/services/video.py)
- [pixelle_video/utils/content_generators.py](pixelle_video/utils/content_generators.py)
- [pixelle_video/utils/os_util.py](pixelle_video/utils/os_util.py)
- [pixelle_video/utils/prompt_helper.py](pixelle_video/utils/prompt_helper.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [pixelle_video/utils/tts_util.py](pixelle_video/utils/tts_util.py)
- [templates/1080x1920/static_default.html](templates/1080x1920/static_default.html)
- [web/app.py](web/app.py)
- [web/components/content_input.py](web/components/content_input.py)
- [web/components/output_preview.py](web/components/output_preview.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)
- [web/utils/batch_manager.py](web/utils/batch_manager.py)

</details>



This page documents the utility function modules in Pixelle-Video. These modules provide pure, stateless helper functions used throughout the codebase for common tasks including path management, LLM-based content generation, template handling, and TTS operations.

**Scope**: This page covers utility modules in `pixelle_video/utils/`. For service layer functionality that maintains state, see [Core Services](#3.2). For pipeline-specific logic, see [Video Generation Pipelines](#3.3).

**Key Modules**:
- `os_util`: Path resolution and resource management
- `content_generators`: LLM-based content generation
- `template_util`: Template discovery and metadata parsing
- `tts_util`: Edge TTS utilities (legacy)

---

## Utility Module Organization

The utility modules follow a functional programming style, providing stateless helper functions that can be imported and used anywhere in the codebase.

```mermaid
graph TB
    subgraph "Utility Modules"
        OSUtil["os_util.py<br/>Path & Resource Management"]
        ContentGen["content_generators.py<br/>LLM Content Generation"]
        TemplateUtil["template_util.py<br/>Template Management"]
        TTSUtil["tts_util.py<br/>Edge TTS (Legacy)"]
    end
    
    subgraph "Core Components"
        Pipelines["Video Pipelines<br/>StandardPipeline<br/>AssetBasedPipeline"]
        Services["Services<br/>VideoService<br/>HTMLFrameGenerator"]
        WebUI["Web UI<br/>Streamlit Pages"]
    end
    
    subgraph "External Dependencies"
        LLM["LLM Service"]
        FileSystem["File System<br/>templates/<br/>bgm/<br/>workflows/<br/>output/"]
    end
    
    Pipelines --> OSUtil
    Pipelines --> ContentGen
    Services --> OSUtil
    Services --> TemplateUtil
    WebUI --> OSUtil
    WebUI --> TemplateUtil
    
    ContentGen --> LLM
    OSUtil --> FileSystem
    TemplateUtil --> FileSystem
    
    style OSUtil fill:#e1f5ff
    style ContentGen fill:#fff4e1
    style TemplateUtil fill:#f3e5f5
    style TTSUtil fill:#d3d3d3
```

**Module Characteristics**:

| Module | Purpose | State | Primary Users |
|--------|---------|-------|---------------|
| `os_util` | Path resolution, task directory management | Stateless | All components |
| `content_generators` | LLM-based generation (titles, narrations, prompts) | Stateless | Pipelines |
| `template_util` | Template discovery, size parsing, metadata | Stateless | Services, Web UI |
| `tts_util` | Edge TTS operations with retry logic | Stateless | Legacy (not currently used) |

Sources: [pixelle_video/utils/os_util.py:1-520](), [pixelle_video/utils/content_generators.py:1-507](), [pixelle_video/utils/template_util.py:1-496](), [pixelle_video/utils/tts_util.py:1-349]()

---

## Path and Resource Management (`os_util`)

The `os_util` module provides a unified API for path resolution and resource management. It implements a two-tier resource hierarchy supporting both default resources (bundled) and custom user resources (in `data/` directory).

### Path Resolution Hierarchy

```mermaid
graph TB
    RootPath["PIXELLE_VIDEO_ROOT<br/>Environment Variable"]
    
    subgraph "Base Paths"
        Root["get_pixelle_video_root_path()"]
        Temp["get_temp_path()"]
        Data["get_data_path()"]
        Output["get_output_path()"]
    end
    
    subgraph "Resource Paths (Two-Tier)"
        ResourceAPI["get_resource_path(type, *paths)"]
        CustomFirst["Priority 1:<br/>data/{type}/*paths"]
        DefaultFallback["Priority 2:<br/>{type}/*paths"]
    end
    
    subgraph "Task Paths"
        TaskDir["create_task_output_dir()"]
        TaskID["Task ID:<br/>20251028_143052_ab3d"]
        TaskFiles["output/{task_id}/<br/>├── final.mp4<br/>└── frames/"]
    end
    
    RootPath --> Root
    Root --> Temp
    Root --> Data
    Root --> Output
    
    Root --> ResourceAPI
    ResourceAPI --> CustomFirst
    CustomFirst -->|"if not found"| DefaultFallback
    
    Output --> TaskDir
    TaskDir --> TaskID
    TaskID --> TaskFiles
    
    style RootPath fill:#fff4e1
    style ResourceAPI fill:#e1f5ff
    style TaskDir fill:#f3e5f5
```

Sources: [pixelle_video/utils/os_util.py:27-80](), [pixelle_video/utils/os_util.py:328-378](), [pixelle_video/utils/os_util.py:200-326]()

### Core Path Functions

#### Root and Base Paths

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_pixelle_video_root_path()` | Get project root from `PIXELLE_VIDEO_ROOT` env var | Absolute path to project root |
| `get_root_path(*paths)` | Get path relative to project root | Absolute path |
| `get_temp_path(*paths)` | Get path in temp directory (creates if needed) | Absolute path to temp/ |
| `get_data_path(*paths)` | Get path in data directory (creates if needed) | Absolute path to data/ |
| `get_output_path(*paths)` | Get path in output directory (creates if needed) | Absolute path to output/ |

**Example Usage**:
```python
# Get project root
root = get_pixelle_video_root_path()  # "/path/to/project"

# Get temp file path
audio_path = get_temp_path("audio", "tts.mp3")  # "/path/to/project/temp/audio/tts.mp3"

# Get data directory
data_dir = get_data_path()  # "/path/to/project/data"
```

Sources: [pixelle_video/utils/os_util.py:27-158]()

#### Resource Management (Two-Tier)

The resource management functions implement a priority system: custom resources in `data/` take precedence over default bundled resources.

| Function | Purpose | Search Order |
|----------|---------|--------------|
| `get_resource_path(type, *paths)` | Get resource file path | 1. `data/{type}/*paths`<br/>2. `{type}/*paths` |
| `list_resource_files(type, subdir)` | List files (merged) | Custom + Default (deduped) |
| `list_resource_dirs(type)` | List subdirectories (merged) | Custom + Default (deduped) |
| `resource_exists(type, *paths)` | Check if resource exists | Either location |

**Supported Resource Types**:
- `"bgm"`: Background music files
- `"templates"`: HTML frame templates
- `"workflows"`: ComfyUI workflow JSON files

**Example Usage**:
```python
# Get template (searches data/templates/ first, then templates/)
template_path = get_resource_path("templates", "1080x1920", "default.html")

# List all BGM files (merged from both locations)
bgm_files = list_resource_files("bgm")  # ["custom.mp3", "default.mp3"]

# Check if workflow exists
if resource_exists("workflows", "selfhost", "image_flux.json"):
    workflow_path = get_resource_path("workflows", "selfhost", "image_flux.json")
```

Sources: [pixelle_video/utils/os_util.py:328-469]()

### Task Directory Management

Task directories provide isolated workspaces for each video generation task, preventing file collisions and enabling concurrent generation.

```mermaid
graph TB
    CreateTask["create_task_output_dir()"]
    
    subgraph "Task Directory Structure"
        TaskRoot["output/{task_id}/"]
        FinalVideo["final.mp4"]
        FramesDir["frames/"]
        
        subgraph "Frame Files"
            Audio["01_audio.mp3<br/>02_audio.mp3"]
            Image["01_image.png<br/>02_image.png"]
            Composed["01_composed.png<br/>02_composed.png"]
            Segment["01_segment.mp4<br/>02_segment.mp4"]
        end
        
        Metadata["metadata.json"]
    end
    
    CreateTask --> TaskRoot
    TaskRoot --> FinalVideo
    TaskRoot --> FramesDir
    TaskRoot --> Metadata
    FramesDir --> Audio
    FramesDir --> Image
    FramesDir --> Composed
    FramesDir --> Segment
    
    style CreateTask fill:#e1f5ff
    style TaskRoot fill:#fff4e1
```

**Task Functions**:

| Function | Purpose | Returns |
|----------|---------|---------|
| `create_task_id()` | Generate unique task ID | `"20251028_143052_ab3d"` |
| `create_task_output_dir(task_id=None)` | Create task directory structure | `(task_dir, task_id)` tuple |
| `get_task_path(task_id, *paths)` | Get path within task directory | Absolute path |
| `get_task_frame_path(task_id, index, type)` | Get frame file path | Path to frame file |
| `get_task_final_video_path(task_id)` | Get final video path | Path to `final.mp4` |

**Task ID Format**: `{timestamp}_{random_hex}`
- Timestamp: `YYYYMMDD_HHMMSS`
- Random suffix: 4-digit hex (0000-ffff)
- Collision probability: < 0.0001% per second

**Example Usage**:
```python
# Create task directory
task_dir, task_id = create_task_output_dir()
# task_dir = "/path/to/project/output/20251028_143052_ab3d"
# task_id = "20251028_143052_ab3d"

# Get frame file paths
audio_path = get_task_frame_path(task_id, 0, "audio")
# "/path/to/project/output/20251028_143052_ab3d/frames/01_audio.mp3"

image_path = get_task_frame_path(task_id, 0, "image")
# "/path/to/project/output/20251028_143052_ab3d/frames/01_image.png"

# Get final video path
final_video = get_task_final_video_path(task_id)
# "/path/to/project/output/20251028_143052_ab3d/final.mp4"
```

Sources: [pixelle_video/utils/os_util.py:200-326]()

---

## Content Generation Utilities (`content_generators`)

The `content_generators` module provides pure functions for LLM-based content generation. These functions are used by pipelines to generate titles, narrations, and visual prompts.

### Content Generation Flow

```mermaid
graph TB
    subgraph "Input Processing"
        TopicInput["User Topic"]
        ScriptInput["Fixed Script"]
    end
    
    subgraph "Title Generation"
        GenTitle["generate_title()<br/>Strategy: auto/direct/llm"]
        TitlePrompt["build_title_generation_prompt()"]
        TitleResult["Generated Title<br/>Max 15 chars"]
    end
    
    subgraph "Narration Generation"
        GenNarrations["generate_narrations_from_topic()<br/>n_scenes, min/max words"]
        SplitScript["split_narration_script()<br/>mode: paragraph/line/sentence"]
        NarrationsResult["List[str] Narrations"]
    end
    
    subgraph "Visual Prompt Generation"
        GenImagePrompts["generate_image_prompts()<br/>Batched by 10"]
        GenVideoPrompts["generate_video_prompts()<br/>Batched by 10"]
        ImagePromptsResult["List[str] Image Prompts"]
        VideoPromptsResult["List[str] Video Prompts"]
    end
    
    subgraph "LLM Service"
        LLMCall["LLM Service<br/>JSON structured output"]
        ParseJSON["_parse_json()<br/>Extract from markdown"]
    end
    
    TopicInput --> GenTitle
    TopicInput --> GenNarrations
    ScriptInput --> GenTitle
    ScriptInput --> SplitScript
    
    GenTitle --> TitlePrompt
    TitlePrompt --> LLMCall
    LLMCall --> TitleResult
    
    GenNarrations --> LLMCall
    SplitScript --> NarrationsResult
    LLMCall --> ParseJSON
    ParseJSON --> NarrationsResult
    
    NarrationsResult --> GenImagePrompts
    NarrationsResult --> GenVideoPrompts
    GenImagePrompts --> LLMCall
    GenVideoPrompts --> LLMCall
    LLMCall --> ImagePromptsResult
    LLMCall --> VideoPromptsResult
    
    style GenTitle fill:#e1f5ff
    style GenNarrations fill:#fff4e1
    style GenImagePrompts fill:#f3e5f5
    style LLMCall fill:#ffccbc
```

Sources: [pixelle_video/utils/content_generators.py:27-462]()

### Title Generation

**Function**: `generate_title(llm_service, content, strategy, max_length)` [pixelle_video/utils/content_generators.py:27-93]()

Generates a video title from user content using different strategies.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm_service` | Service | Required | LLM service instance |
| `content` | str | Required | Source content (topic or script) |
| `strategy` | Literal | `"auto"` | `"auto"`, `"direct"`, or `"llm"` |
| `max_length` | int | `15` | Maximum title length in characters |

**Strategies**:
- `"auto"`: Use content directly if ≤15 chars, otherwise use LLM
- `"direct"`: Truncate content to max_length
- `"llm"`: Always use LLM to generate title

**Example Usage**:
```python
# Auto strategy (short content)
title = await generate_title(llm, "AI Video", strategy="auto")
# Returns: "AI Video"

# Auto strategy (long content, uses LLM)
title = await generate_title(llm, "How to build an AI-powered video generation system", strategy="auto")
# Returns: "Build AI Videos" (LLM-generated, ≤15 chars)

# Direct strategy (truncation)
title = await generate_title(llm, "Very long title here", strategy="direct", max_length=10)
# Returns: "Very long " (truncated)
```

Sources: [pixelle_video/utils/content_generators.py:27-93]()

### Narration Generation

#### From Topic (AI Mode)

**Function**: `generate_narrations_from_topic(llm_service, topic, n_scenes, min_words, max_words)` [pixelle_video/utils/content_generators.py:95-151]()

Generates narrations from a topic using LLM.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm_service` | Service | Required | LLM service instance |
| `topic` | str | Required | Video topic/theme |
| `n_scenes` | int | `5` | Number of narrations to generate |
| `min_words` | int | `5` | Minimum words per narration |
| `max_words` | int | `20` | Maximum words per narration |

**Returns**: `List[str]` - Exactly `n_scenes` narration texts

**Example Usage**:
```python
narrations = await generate_narrations_from_topic(
    llm,
    topic="How to increase passive income",
    n_scenes=5,
    min_words=5,
    max_words=20
)
# Returns: [
#   "Passive income creates financial freedom without active work.",
#   "Real estate rental properties generate steady monthly returns.",
#   "Dividend-paying stocks provide regular investment income.",
#   "Digital products like ebooks sell repeatedly online.",
#   "Start small and scale your passive income streams."
# ]
```

Sources: [pixelle_video/utils/content_generators.py:95-151]()

#### From Script (Fixed Mode)

**Function**: `split_narration_script(script, split_mode)` [pixelle_video/utils/content_generators.py:209-267]()

Splits a user-provided script into narration segments.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `script` | str | Required | User-provided narration script |
| `split_mode` | Literal | `"paragraph"` | `"paragraph"`, `"line"`, or `"sentence"` |

**Split Modes**:
- `"paragraph"`: Split by double newline (`\n\n`), preserves single newlines within paragraphs
- `"line"`: Split by single newline (`\n`), each line becomes a segment
- `"sentence"`: Split by sentence-ending punctuation (`。.!?！？`)

**Example Usage**:
```python
script = """Hello everyone, today I'll share three tips.

First tip is focus training, meditate daily.

Second tip is active recall, review immediately."""

# Paragraph mode
segments = await split_narration_script(script, split_mode="paragraph")
# Returns: [
#   "Hello everyone, today I'll share three tips.",
#   "First tip is focus training, meditate daily.",
#   "Second tip is active recall, review immediately."
# ]

# Line mode (splits on every \n)
segments = await split_narration_script(script, split_mode="line")
# Returns same result in this case

# Sentence mode (splits on . ! ? punctuation)
script2 = "Welcome! Today we learn. Are you ready?"
segments = await split_narration_script(script2, split_mode="sentence")
# Returns: ["Welcome!", "Today we learn.", "Are you ready?"]
```

Sources: [pixelle_video/utils/content_generators.py:209-267]()

### Visual Prompt Generation

Both image and video prompt generation use batched LLM calls with retry logic to handle rate limits and ensure reliability.

#### Image Prompts

**Function**: `generate_image_prompts(llm_service, narrations, min_words, max_words, batch_size, max_retries, progress_callback)` [pixelle_video/utils/content_generators.py:269-370]()

Generates image prompts from narrations using batched LLM calls.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm_service` | Service | Required | LLM service instance |
| `narrations` | List[str] | Required | List of narration texts |
| `min_words` | int | `30` | Minimum words per prompt |
| `max_words` | int | `60` | Maximum words per prompt |
| `batch_size` | int | `10` | Narrations per LLM call |
| `max_retries` | int | `3` | Retry attempts per batch |
| `progress_callback` | callable | None | `callback(completed, total, message)` |

**Returns**: `List[str]` - Base image prompts (without prefix applied)

**Batching Strategy**:
- Splits narrations into batches of 10
- Processes each batch with retry logic
- Reports progress via callback
- Validates batch result count matches input count

**Example Usage**:
```python
narrations = [
    "AI transforms content creation",
    "Videos become accessible to everyone",
    # ... more narrations
]

def progress(completed, total, msg):
    print(f"Progress: {completed}/{total} - {msg}")

prompts = await generate_image_prompts(
    llm,
    narrations=narrations,
    min_words=30,
    max_words=60,
    progress_callback=progress
)
# Returns: [
#   "A futuristic digital workspace with AI holographic interfaces...",
#   "People of diverse backgrounds creating videos on various devices...",
#   # ... more prompts
# ]
```

Sources: [pixelle_video/utils/content_generators.py:269-370]()

#### Video Prompts

**Function**: `generate_video_prompts(llm_service, narrations, min_words, max_words, batch_size, max_retries, progress_callback)` [pixelle_video/utils/content_generators.py:372-462]()

Generates video prompts from narrations. API identical to `generate_image_prompts()` but uses video-specific prompt templates.

**Key Difference**: Video prompts describe motion and temporal elements suitable for video generation models.

Sources: [pixelle_video/utils/content_generators.py:372-462]()

### JSON Parsing

**Function**: `_parse_json(text)` [pixelle_video/utils/content_generators.py:464-507]()

Parses JSON from LLM responses, with fallback to extract JSON from markdown code blocks.

**Handling**:
1. Try direct JSON parse
2. If fails, search for JSON in markdown code blocks
3. Remove code fences and parse
4. Raise `JSONDecodeError` if no valid JSON found

**Example**:
```python
# Direct JSON
result = _parse_json('{"key": "value"}')
# Returns: {"key": "value"}

# JSON in markdown
result = _parse_json('''```json
{"key": "value"}
```''')
# Returns: {"key": "value"}
```

Sources: [pixelle_video/utils/content_generators.py:464-507]()

---

## Template Utilities (`template_util`)

The `template_util` module provides functions for template discovery, size parsing, and metadata extraction. It supports the template system's organization by aspect ratio and type.

### Template Discovery Flow

```mermaid
graph TB
    subgraph "Template Organization"
        TemplateRoot["templates/ and data/templates/<br/>Two-tier resource system"]
        SizeDirs["Size Directories<br/>1080x1920/<br/>1920x1080/<br/>1080x1080/"]
        TemplateFiles["Template Files<br/>static_*.html<br/>image_*.html<br/>video_*.html"]
    end
    
    subgraph "Discovery Functions"
        ListSizes["list_available_sizes()<br/>Returns: ['1080x1920', ...]"]
        ListTemplates["list_templates_for_size(size)<br/>Returns: ['default.html', ...]"]
        GetFullPath["get_template_full_path(size, name)<br/>Searches custom first"]
    end
    
    subgraph "Metadata Extraction"
        ParseSize["parse_template_size(path)<br/>Returns: (width, height)"]
        FormatInfo["format_template_display_info(name, size)<br/>Returns: TemplateDisplayInfo"]
        GroupBySizeType["get_templates_grouped_by_size_and_type(type)<br/>Filters by static/image/video"]
    end
    
    subgraph "Data Models"
        DisplayInfo["TemplateDisplayInfo<br/>name, size, width, height<br/>orientation, is_standard"]
        TemplateInfo["TemplateInfo<br/>template_path<br/>display_info"]
    end
    
    TemplateRoot --> SizeDirs
    SizeDirs --> TemplateFiles
    
    TemplateFiles --> ListSizes
    TemplateFiles --> ListTemplates
    ListTemplates --> GetFullPath
    
    GetFullPath --> ParseSize
    GetFullPath --> FormatInfo
    FormatInfo --> DisplayInfo
    DisplayInfo --> TemplateInfo
    
    TemplateInfo --> GroupBySizeType
    
    style ListSizes fill:#e1f5ff
    style ParseSize fill:#fff4e1
    style DisplayInfo fill:#f3e5f5
```

Sources: [pixelle_video/utils/template_util.py:33-495]()

### Size Parsing and Path Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `parse_template_size(template_path)` [pixelle_video/utils/template_util.py:33-89]() | Extract video dimensions from path | `(width, height)` tuple |
| `list_available_sizes()` [pixelle_video/utils/template_util.py:91-118]() | List all available size directories | `["1080x1920", "1920x1080", ...]` |
| `list_templates_for_size(size)` [pixelle_video/utils/template_util.py:120-142]() | List templates for specific size | `["default.html", "modern.html", ...]` |
| `get_template_full_path(size, template_name)` [pixelle_video/utils/template_util.py:144-171]() | Get full path (custom > default) | Absolute path string |
| `resolve_template_path(template_path)` [pixelle_video/utils/template_util.py:340-357]() | Resolve relative to absolute path | Absolute path string |

**Example Usage**:
```python
# Parse size from template path
width, height = parse_template_size("1080x1920/image_default.html")
# Returns: (1080, 1920)

# List available sizes
sizes = list_available_sizes()
# Returns: ["1080x1080", "1080x1920", "1920x1080"]

# List templates for size
templates = list_templates_for_size("1080x1920")
# Returns: ["static_default.html", "image_default.html", "video_default.html", ...]

# Get full path (searches data/templates/ first, then templates/)
path = get_template_full_path("1080x1920", "image_default.html")
# Returns: "templates/1080x1920/image_default.html" or "data/templates/1080x1920/image_default.html"
```

Sources: [pixelle_video/utils/template_util.py:33-171]()

### Template Type Detection

**Function**: `get_template_type(template_name)` [pixelle_video/utils/template_util.py:359-387]()

Detects template type from filename prefix.

**Type Detection Rules**:
- `static_*.html` → `"static"` (no AI-generated media)
- `image_*.html` → `"image"` (AI-generated images)
- `video_*.html` → `"video"` (AI-generated videos)
- Other patterns → `"static"` (fallback)

**Example Usage**:
```python
type1 = get_template_type("static_default.html")  # Returns: "static"
type2 = get_template_type("image_modern.html")    # Returns: "image"
type3 = get_template_type("video_default.html")   # Returns: "video"
type4 = get_template_type("default.html")         # Returns: "static" (fallback)
```

Sources: [pixelle_video/utils/template_util.py:359-387]()

### Template Metadata Models

**TemplateDisplayInfo**: Display information for UI layer [pixelle_video/utils/template_util.py:173-196]()

| Field | Type | Description |
|-------|------|-------------|
| `name` | str | Template name (with .html extension) |
| `size` | str | Size string like "1080x1920" |
| `width` | int | Width in pixels |
| `height` | int | Height in pixels |
| `orientation` | Literal | "portrait", "landscape", or "square" |
| `is_standard` | bool | True only for standard sizes (1080x1920, 1920x1080, 1080x1080) |

**TemplateInfo**: Complete template information [pixelle_video/utils/template_util.py:199-204]()

| Field | Type | Description |
|-------|------|-------------|
| `template_path` | str | Relative path like "1080x1920/default.html" |
| `display_info` | TemplateDisplayInfo | Display metadata |

**Example Usage**:
```python
# Format display info
info = format_template_display_info("image_default.html", "1080x1920")
# Returns: TemplateDisplayInfo(
#     name="image_default.html",
#     size="1080x1920",
#     width=1080,
#     height=1920,
#     orientation="portrait",
#     is_standard=True
# )

# Get all templates with info
templates = get_all_templates_with_info()
for t in templates:
    print(f"{t.display_info.name} - {t.display_info.orientation}")
    print(f"  Path: {t.template_path}")
```

Sources: [pixelle_video/utils/template_util.py:173-278]()

### Grouped Template Discovery

**Function**: `get_templates_grouped_by_size_and_type(template_type)` [pixelle_video/utils/template_util.py:389-495]()

Gets templates filtered by type and grouped by size, with intelligent sorting.

| Parameter | Type | Description |
|-----------|------|-------------|
| `template_type` | Literal | `"static"`, `"image"`, or `"video"` |

**Returns**: `dict[str, List[TemplateInfo]]` - Size → templates mapping

**Sorting Order**:
1. Size groups: portrait > landscape > square
2. Within group: Templates with preview images first
3. Alphabetical by name

**Example Usage**:
```python
# Get image templates grouped by size
grouped = get_templates_grouped_by_size_and_type("image")
# Returns: {
#     "1080x1920": [TemplateInfo(...), TemplateInfo(...), ...],
#     "1920x1080": [TemplateInfo(...), ...],
#     "1080x1080": [...]
# }

# Iterate over groups
for size, templates in grouped.items():
    print(f"Size: {size}")
    for t in templates:
        print(f"  - {t.display_info.name}")
```

Sources: [pixelle_video/utils/template_util.py:389-495]()

---

## TTS Utilities (`tts_util`)

The `tts_util` module provides Edge TTS operations with retry logic and rate limiting. **Note**: This module is currently not used in production (TTS service uses ComfyUI workflows), but is kept for potential future use.

### Edge TTS Architecture

```mermaid
graph TB
    subgraph "TTS Function"
        EdgeTTS["edge_tts(text, voice, rate, ...)<br/>Returns: bytes (MP3)"]
        RateLimit["Rate Limiting<br/>0.5s delay + jitter<br/>Max 3 concurrent"]
        Retry["Retry Logic<br/>Max 5 attempts<br/>Exponential backoff"]
    end
    
    subgraph "Microsoft Edge TTS Service"
        EdgeAPI["Microsoft Edge TTS API<br/>Free, no API key required"]
        Voices["400+ voices<br/>100+ languages"]
    end
    
    subgraph "SSL/Network"
        SSLContext["SSL Context<br/>Uses certifi bundle"]
        WSConnection["WebSocket Connection"]
    end
    
    subgraph "Voice Discovery"
        ListVoices["list_voices(locale=None)<br/>Returns: List[str]"]
        VoiceFilter["Filter by locale<br/>e.g., zh-CN, en-US"]
    end
    
    EdgeTTS --> RateLimit
    RateLimit --> Retry
    Retry --> SSLContext
    SSLContext --> WSConnection
    WSConnection --> EdgeAPI
    EdgeAPI --> Voices
    
    ListVoices --> EdgeAPI
    ListVoices --> VoiceFilter
    
    style EdgeTTS fill:#e1f5ff
    style EdgeAPI fill:#ffccbc
    style Retry fill:#fff4e1
```

Sources: [pixelle_video/utils/tts_util.py:1-349]()

### Core TTS Function

**Function**: `edge_tts(text, voice, rate, volume, pitch, output_path, retry_count, retry_base_delay)` [pixelle_video/utils/tts_util.py:65-225]()

Converts text to speech using Microsoft Edge TTS.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str | Required | Text to synthesize |
| `voice` | str | `"zh-CN-YunjianNeural"` | Voice ID |
| `rate` | str | `"+0%"` | Speech rate (e.g., "+50%", "-20%") |
| `volume` | str | `"+0%"` | Volume (e.g., "+50%", "-20%") |
| `pitch` | str | `"+0Hz"` | Pitch (e.g., "+10Hz", "-5Hz") |
| `output_path` | str | None | Optional file save path |
| `retry_count` | int | `5` | Max retry attempts |
| `retry_base_delay` | float | `1.0` | Base delay for exponential backoff |

**Returns**: `bytes` - Audio data in MP3 format

**Retry Mechanism**:
- Exponential backoff: `delay = base * (2^attempt) + jitter`
- Max delay: 10 seconds
- Retries on: 401 errors, NoAudioReceived, network errors
- Does not retry on: other exceptions

**Rate Limiting**:
- Pre-request delay: 0.5s + random jitter (0-0.3s)
- Max concurrent requests: 3 (semaphore-based)

**Popular Voices**:

| Language | Voice ID | Gender | Description |
|----------|----------|--------|-------------|
| Chinese | `zh-CN-YunjianNeural` | Male | Professional (default) |
| Chinese | `zh-CN-XiaoxiaoNeural` | Female | Gentle |
| Chinese | `zh-CN-YunxiNeural` | Male | Magnetic |
| English | `en-US-JennyNeural` | Female | Warm |
| English | `en-US-GuyNeural` | Male | Standard |
| English | `en-GB-SoniaNeural` | Female | British |

**Example Usage**:
```python
# Basic synthesis
audio_bytes = await edge_tts(
    text="Hello, this is a test.",
    voice="en-US-JennyNeural",
    rate="+20%"
)

# Save to file
audio_bytes = await edge_tts(
    text="你好，世界！",
    voice="zh-CN-YunjianNeural",
    output_path="output.mp3"
)

# Custom retry configuration
audio_bytes = await edge_tts(
    text="Test with custom retry",
    retry_count=3,
    retry_base_delay=2.0
)
```

Sources: [pixelle_video/utils/tts_util.py:65-225]()

### Voice Discovery

**Function**: `list_voices(locale=None, retry_count=5, retry_base_delay=1.0)` [pixelle_video/utils/tts_util.py:253-348]()

Lists available Edge TTS voices with optional locale filtering.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `locale` | str | None | Optional locale filter (e.g., "zh-CN", "en-US") |
| `retry_count` | int | `5` | Max retry attempts |
| `retry_base_delay` | float | `1.0` | Base delay for exponential backoff |

**Returns**: `List[str]` - List of voice IDs (ShortName format)

**Example Usage**:
```python
# List all voices
all_voices = await list_voices()
# Returns: ["zh-CN-YunjianNeural", "zh-CN-XiaoxiaoNeural", "en-US-JennyNeural", ...]

# List Chinese voices only
chinese_voices = await list_voices(locale="zh-CN")
# Returns: ["zh-CN-YunjianNeural", "zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", ...]

# List English voices only
english_voices = await list_voices(locale="en-US")
# Returns: ["en-US-JennyNeural", "en-US-GuyNeural", "en-US-AriaNeural", ...]
```

Sources: [pixelle_video/utils/tts_util.py:253-348]()

### Audio Duration Helper

**Function**: `get_audio_duration(audio_path)` [pixelle_video/utils/tts_util.py:227-251]()

Gets audio file duration in seconds using ffmpeg-python.

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio_path` | str | Path to audio file |

**Returns**: `float` - Duration in seconds

**Fallback**: If ffmpeg fails, estimates duration based on file size (rough approximation).

**Example Usage**:
```python
duration = get_audio_duration("audio.mp3")
# Returns: 3.45 (seconds)
```

Sources: [pixelle_video/utils/tts_util.py:227-251]()

---

## Usage Patterns

### Pattern 1: Pipeline Content Generation

`StandardPipeline` uses content generators for its content generation lifecycle steps.

```python
from pixelle_video.utils.content_generators import (
    generate_title,
    generate_narrations_from_topic,
    split_narration_script,
    generate_image_prompts
)

# Step 1: Generate or determine title
if title:
    ctx.title = title
else:
    ctx.title = await generate_title(self.llm, text, strategy="auto")

# Step 2: Generate or split narrations
if mode == "generate":
    ctx.narrations = await generate_narrations_from_topic(
        self.llm, topic=text, n_scenes=n_scenes
    )
else:  # fixed
    ctx.narrations = await split_narration_script(text, split_mode="paragraph")

# Step 3: Generate image prompts (if needed)
if template_requires_media:
    ctx.image_prompts = await generate_image_prompts(
        self.llm, narrations=ctx.narrations
    )
```

Sources: [pixelle_video/pipelines/base.py:133-230]()

### Pattern 2: Task Directory Management

Pipelines use `os_util` for isolated task workspaces.

```python
from pixelle_video.utils.os_util import (
    create_task_output_dir,
    get_task_frame_path,
    get_task_final_video_path
)

# Create task directory
task_dir, task_id = create_task_output_dir()
ctx.task_id = task_id
ctx.task_dir = task_dir

# Generate frame assets
for i, frame in enumerate(storyboard.frames):
    # Get frame file paths
    audio_path = get_task_frame_path(task_id, i, "audio")
    image_path = get_task_frame_path(task_id, i, "image")
    composed_path = get_task_frame_path(task_id, i, "composed")
    segment_path = get_task_frame_path(task_id, i, "segment")
    
    # Generate assets...
    frame.audio_path = audio_path
    frame.image_path = image_path
    frame.composed_path = composed_path
    frame.video_segment_path = segment_path

# Get final video path
final_video_path = get_task_final_video_path(task_id)
```

Sources: [pixelle_video/pipelines/base.py:88-106]()

### Pattern 3: Resource Loading

Web UI and services use `os_util` for resource management.

```python
from pixelle_video.utils.os_util import (
    list_resource_files,
    get_resource_path,
    resource_exists
)

# List BGM files (merged from bgm/ and data/bgm/)
bgm_files = list_resource_files("bgm")
audio_files = [f for f in bgm_files if f.endswith(('.mp3', '.wav', '.flac'))]

# Get resource path (custom > default)
if resource_exists("bgm", selected_bgm):
    bgm_path = get_resource_path("bgm", selected_bgm)
    
# Get template path
template_path = get_resource_path("templates", "1080x1920", "static_default.html")

# Get workflow path
workflow_path = get_resource_path("workflows", "selfhost", "image_flux.json")
```

Sources: [web/components/content_input.py:202-256](), [pixelle_video/services/video.py:37-41](), [templates/1080x1920/static_default.html:1-1]()

### Pattern 4: Template Discovery and Selection

Web UI uses `template_util` for template gallery.

```python
from pixelle_video.utils.template_util import (
    get_templates_grouped_by_size_and_type,
    parse_template_size,
    get_template_type
)

# Get templates filtered by type
grouped_templates = get_templates_grouped_by_size_and_type("image")

# Iterate over groups
for size, templates in grouped_templates.items():
    print(f"Size: {size}")
    for template in templates:
        # Display template info
        print(f"{template.display_info.name}")
        print(f"  Size: {template.display_info.width}x{template.display_info.height}")
        print(f"  Orientation: {template.display_info.orientation}")
        print(f"  Type: {get_template_type(template.display_info.name)}")

# Parse selected template
video_width, video_height = parse_template_size(selected_template)
```

Sources: [web/i18n/locales/zh_CN.json:78-113](), [web/i18n/locales/en_US.json:78-113]()

### Pattern 5: Batched Prompt Generation with Progress

Pipelines use batched generation with progress reporting.

```python
from pixelle_video.utils.content_generators import generate_image_prompts

# Define progress callback
def image_prompt_progress(completed: int, total: int, message: str):
    batch_progress = completed / total if total > 0 else 0
    overall_progress = 0.15 + (batch_progress * 0.15)
    self._report_progress(
        ctx.progress_callback,
        "generating_image_prompts",
        overall_progress,
        extra_info=message
    )

# Generate with batching and progress
base_image_prompts = await generate_image_prompts(
    self.llm,
    narrations=ctx.narrations,
    min_words=30,
    max_words=60,
    batch_size=10,
    max_retries=3,
    progress_callback=image_prompt_progress
)
```

Sources: [web/components/output_preview.py:97-124](), [pixelle_video/prompts/video_generation.py:1-134]()

---

## Summary

The utility modules provide foundational functions used throughout Pixelle-Video:

**os_util**: 
- Two-tier resource management (custom > default)
- Isolated task directory structure
- Path resolution from `PIXELLE_VIDEO_ROOT`

**content_generators**:
- LLM-based title generation with multiple strategies
- Narration generation (AI) and splitting (fixed)
- Batched image/video prompt generation with retry

**template_util**:
- Template discovery and type detection
- Size parsing from directory structure
- Metadata models for UI layer

**tts_util**:
- Edge TTS with retry and rate limiting (legacy)
- Voice discovery with locale filtering
- Audio duration calculation

All modules follow functional programming principles, providing stateless, reusable helper functions that can be imported anywhere in the codebase.

Sources: [pixelle_video/utils/os_util.py:1-520](), [pixelle_video/utils/content_generators.py:1-507](), [pixelle_video/utils/template_util.py:1-496](), [pixelle_video/utils/tts_util.py:1-349]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreate.sh](.devcontainer/postCreate.sh)
- [.devcontainer/postStart.sh](.devcontainer/postStart.sh)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [config.example.yaml](config.example.yaml)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This document provides a complete reference for all environment variables used by Pixelle-Video across different deployment scenarios. Environment variables provide runtime configuration that can override settings in `config.yaml` and control system behavior without modifying files.

For core configuration file structure, see [Configuration Schema](#8.1). For deployment-specific setup instructions, see [Docker Deployment](#6.1), [Windows Portable Package](#6.2), and [Source Installation](#6.3).

---

## Environment Variable Resolution Flow

The following diagram illustrates how environment variables are resolved and applied across the system:

```mermaid
flowchart TD
    Start["System Startup"]
    
    Start --> CheckRoot{"PIXELLE_VIDEO_ROOT<br/>set?"}
    
    CheckRoot -->|"Yes"| UseRoot["Use PIXELLE_VIDEO_ROOT<br/>as base directory"]
    CheckRoot -->|"No"| DetectRoot["Detect root from<br/>script location"]
    
    UseRoot --> LoadConfig
    DetectRoot --> LoadConfig
    
    LoadConfig["Load config.yaml<br/>from root directory"]
    
    LoadConfig --> CheckOverrides{"Environment variable<br/>overrides present?"}
    
    CheckOverrides -->|"Yes"| ApplyOverrides["Apply environment<br/>variable overrides:<br/>COMFYUI_BASE_URL<br/>RUNNINGHUB_API_KEY<br/>LLM_API_KEY, etc."]
    CheckOverrides -->|"No"| UseConfigOnly["Use config.yaml<br/>values only"]
    
    ApplyOverrides --> CheckBrowser
    UseConfigOnly --> CheckBrowser
    
    CheckBrowser{"BROWSER_EXECUTABLE_PATH<br/>or CHROME_BIN set?"}
    
    CheckBrowser -->|"Yes"| UseBrowserPath["Use specified<br/>browser path"]
    CheckBrowser -->|"No"| DetectBrowser["Auto-detect system<br/>browser"]
    
    UseBrowserPath --> CheckStreamlit
    DetectBrowser --> CheckStreamlit
    
    CheckStreamlit{"Streamlit<br/>environment?"}
    
    CheckStreamlit -->|"Yes"| ApplyStreamlit["Apply Streamlit variables:<br/>STREAMLIT_SERVER_PORT<br/>STREAMLIT_SERVER_ADDRESS<br/>STREAMLIT_BROWSER_GATHER_USAGE_STATS"]
    CheckStreamlit -->|"No"| InitServices
    
    ApplyStreamlit --> InitServices
    
    InitServices["Initialize<br/>PixelleVideoCore<br/>with merged config"]
    
    InitServices --> Ready["System Ready"]
    
    style Start fill:#f9f9f9
    style LoadConfig fill:#f9f9f9
    style InitServices fill:#f9f9f9
    style Ready fill:#f9f9f9
```

Sources: [Dockerfile:70-74](), [docker-compose.yml:43-44](), [docker-compose.yml:80-81]()

---

## Core Application Environment Variables

### PIXELLE_VIDEO_ROOT

**Purpose:** Defines the base directory for all application resources, including templates, workflows, BGM files, and configuration.

**Type:** Path (string)

**Default:** Auto-detected from script location

**Usage:**
- **Windows Portable:** Set by `start.bat` launcher to the package directory
- **Docker:** Set to `/app` by working directory configuration [Dockerfile:11]()
- **Development:** Usually not set; auto-detection uses repository root

**Example:**
```bash
# Linux/macOS
export PIXELLE_VIDEO_ROOT=/opt/pixelle-video

# Windows (Command Prompt)
set PIXELLE_VIDEO_ROOT=C:\Pixelle-Video

# Windows (PowerShell)
$env:PIXELLE_VIDEO_ROOT="C:\Pixelle-Video"
```

### Configuration Override Variables

These environment variables override corresponding values in `config.yaml`, providing dynamic configuration without modifying files. The `ConfigManager` class handles loading and merging these configurations [pixelle_video/config/manager.py:48-50]().

| Environment Variable | Config Path | Purpose | Example Value |
|---------------------|-------------|---------|---------------|
| `COMFYUI_BASE_URL` | `comfyui.comfyui_url` | ComfyUI server URL | `http://127.0.0.1:8188` |
| `RUNNINGHUB_API_KEY` | `comfyui.runninghub_api_key` | RunningHub cloud API key | `rh_xxxxxxxxxxxx` |
| `LLM_API_KEY` | `llm.api_key` | LLM service API key | `sk-xxxxxxxxxxxx` |
| `LLM_BASE_URL` | `llm.base_url` | LLM API endpoint | `https://api.openai.com/v1` |
| `LLM_MODEL` | `llm.model` | LLM model identifier | `gpt-4o` |

**Precedence:** Environment variables take priority over `config.yaml` values.

Sources: [pixelle_video/config/schema.py:21-96](), [config.example.yaml:9-66]()

---

## Rendering Environment Variables

### BROWSER_EXECUTABLE_PATH

**Purpose:** Specifies the path to the Chromium/Chrome executable used by `html2image` for rendering HTML templates to images.

**Type:** Path (string)

**Default:** System-dependent auto-detection

**Required By:** `HTMLFrameGenerator` for template rendering

**Platform-Specific Values:**

| Platform | Typical Path |
|----------|--------------|
| Linux (Chromium) | `/usr/bin/chromium` |
| Linux (Chrome) | `/usr/bin/google-chrome` |
| macOS | `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` |
| Windows | `C:\Program Files\Google\Chrome\Application\chrome.exe` |

### CHROME_BIN

**Purpose:** Alternative environment variable for specifying Chrome/Chromium path. Used as fallback if `BROWSER_EXECUTABLE_PATH` is not set.

**Type:** Path (string)

**Default:** System-dependent auto-detection

```mermaid
flowchart LR
    HTMLGen["HTMLFrameGenerator<br/>initialization"]
    
    HTMLGen --> CheckBrowser{"BROWSER_EXECUTABLE_PATH<br/>set?"}
    
    CheckBrowser -->|"Yes"| UsePath["Use BROWSER_EXECUTABLE_PATH"]
    CheckBrowser -->|"No"| CheckChrome{"CHROME_BIN<br/>set?"}
    
    CheckChrome -->|"Yes"| UseChrome["Use CHROME_BIN"]
    CheckChrome -->|"No"| AutoDetect["Auto-detect from:<br/>1. System Chrome<br/>2. System Chromium<br/>3. Bundled Chromium"]
    
    UsePath --> InitHtml2Image["Initialize Html2Image<br/>with specified browser"]
    UseChrome --> InitHtml2Image
    AutoDetect --> InitHtml2Image
    
    InitHtml2Image --> Ready["Ready to render<br/>templates"]
```

Sources: [Dockerfile:56]()

---

## Streamlit-Specific Environment Variables

These variables control the Streamlit Web UI behavior when running in web interface mode.

### STREAMLIT_SERVER_PORT

**Purpose:** TCP port for Streamlit server to listen on

**Type:** Integer

**Default:** `8501`

**Usage:** Overrides `--server.port` command-line argument [docker-compose.yml:84]()

### STREAMLIT_SERVER_ADDRESS

**Purpose:** Network address for Streamlit server to bind to

**Type:** String (IP address or hostname)

**Default:** `localhost`

**Common Values:**
- `0.0.0.0` - Listen on all interfaces (Docker, production) [docker-compose.yml:84]()
- `localhost` - Listen only on loopback (development)

### STREAMLIT_BROWSER_GATHER_USAGE_STATS

**Purpose:** Controls whether Streamlit collects anonymous usage statistics

**Type:** Boolean (`true`/`false`)

**Default:** `true`

**Recommended:** `false` for production deployments [docker-compose.yml:104]()

Sources: [docker-compose.yml:102-104](), [.devcontainer/postStart.sh:8-11]()

---

## Docker Deployment Environment Variables

### Container Runtime Variables

These environment variables are set in the Docker Compose configuration and affect container behavior:

```mermaid
graph TB
    subgraph "Docker Compose Configuration"
        ComposeFile["docker-compose.yml"]
        
        ComposeFile --> APIEnv["API Service<br/>Environment"]
        ComposeFile --> WebEnv["Web Service<br/>Environment"]
    end
    
    subgraph "API Service Variables"
        APIEnv --> TZ_API["TZ=Asia/Shanghai<br/>(Timezone)"]
    end
    
    subgraph "Web Service Variables"
        WebEnv --> TZ_WEB["TZ=Asia/Shanghai<br/>(Timezone)"]
        WebEnv --> ST_PORT["STREAMLIT_SERVER_PORT=8501"]
        WebEnv --> ST_ADDR["STREAMLIT_SERVER_ADDRESS=0.0.0.0"]
        WebEnv --> ST_STATS["STREAMLIT_BROWSER_GATHER_USAGE_STATS=false"]
    end
    
    subgraph "Volume Mounts"
        ConfigMount["config.yaml → /app/config.yaml"]
        DataMount["data/ → /app/data"]
        OutputMount["output/ → /app/output"]
    end
    
    APIEnv -.-> ConfigMount
    WebEnv -.-> ConfigMount
    APIEnv -.-> DataMount
    WebEnv -.-> DataMount
    APIEnv -.-> OutputMount
    WebEnv -.-> OutputMount
```

### TZ (Timezone)

**Purpose:** Sets the container timezone for log timestamps and scheduled operations

**Type:** String (IANA timezone identifier)

**Default:** System timezone

**Example Values:**
- `Asia/Shanghai` [docker-compose.yml:60](), [docker-compose.yml:100]()
- `America/New_York`
- `Europe/London`
- `UTC`

### Docker Network Configuration

Containers communicate using the `pixelle-network` bridge network defined in [docker-compose.yml:120-122](). Services can reference each other by service name (`api`, `web`).

Sources: [docker-compose.yml:60](), [docker-compose.yml:100-104](), [docker-compose.yml:120-122]()

---

## Build-Time Environment Variables

These variables affect the Docker image build process and Windows package creation.

### USE_CN_MIRROR

**Purpose:** Enables use of China-based mirrors for faster downloads in mainland China

**Type:** Boolean (`true`/`false`)

**Default:** `false` [Dockerfile:8]()

**Scope:** Docker build and Windows packaging

**Effects:**
- **Debian APT:** Switches to `mirrors.aliyun.com` [Dockerfile:15-18]()
- **Python pip:** Uses Tsinghua mirror (`https://pypi.tuna.tsinghua.edu.cn/simple`) [Dockerfile:33-34]()
- **uv installation:** Uses pip from mirror instead of official installer [Dockerfile:33-34]()

**Usage:**
```bash
# Docker build with China mirrors
USE_CN_MIRROR=true docker-compose build

# Docker build without mirrors (international)
docker-compose build
```

### UV_HTTP_TIMEOUT

**Purpose:** Timeout for `uv` package manager HTTP operations during installation

**Type:** Integer (seconds)

**Default:** 300 (5 minutes)

**Usage:** Set in Dockerfile during dependency installation [Dockerfile:49]()

Sources: [Dockerfile:8](), [Dockerfile:15-18](), [Dockerfile:33-34](), [Dockerfile:49](), [docker-compose.yml:40-41](), [docker-compose.yml:78-79]()

---

## Environment Variable Precedence

The following table shows the order of precedence for configuration resolution (highest to lowest):

| Priority | Source | Example | Scope |
|----------|--------|---------|-------|
| 1 | Command-line arguments | `--host 0.0.0.0` | Current execution only |
| 2 | Environment variables | `COMFYUI_BASE_URL=...` | Process lifetime |
| 3 | `config.yaml` | `comfyui.comfyui_url: ...` | Application default |
| 4 | Built-in defaults | Hardcoded in source | Fallback |

```mermaid
flowchart TD
    Request["Configuration Value<br/>Requested"]
    
    Request --> CheckCLI{"Command-line<br/>argument provided?"}
    
    CheckCLI -->|"Yes"| UseCLI["Use CLI argument<br/>(Highest priority)"]
    CheckCLI -->|"No"| CheckEnv
    
    CheckEnv{"Environment<br/>variable set?"}
    
    CheckEnv -->|"Yes"| UseEnv["Use environment variable<br/>(Second priority)"]
    CheckEnv -->|"No"| CheckConfig
    
    CheckConfig{"Value in<br/>config.yaml?"}
    
    CheckConfig -->|"Yes"| UseConfig["Use config.yaml value<br/>(Third priority)"]
    CheckConfig -->|"No"| UseDefault["Use built-in default<br/>(Lowest priority)"]
    
    UseCLI --> Return["Return value"]
    UseEnv --> Return
    UseConfig --> Return
    UseDefault --> Return
```

Sources: [pixelle_video/config/manager.py:48-50]()

---

## Platform-Specific Considerations

### Windows Portable Package

The Windows portable package uses a launcher script that sets critical environment variables:

| Variable | Set By | Value |
|----------|--------|-------|
| `PIXELLE_VIDEO_ROOT` | `start.bat` | Package directory path |
| `PATH` | `start.bat` | Includes `tools\ffmpeg\bin` |

The launcher detects the installation directory and configures paths automatically, requiring no user intervention.

### Docker Containers

Docker deployments use environment variables extensively for:
- **Service Configuration:** Port bindings, network addresses
- **Volume Paths:** Shared data between host and container
- **Build Optimization:** Mirror selection for faster builds

**ComfyUI Connection from Docker:**

When connecting to self-hosted ComfyUI from Docker containers:
- **macOS/Windows:** Use `host.docker.internal:8188`
- **Linux:** Use host machine IP address (e.g., `192.168.1.100:8188`)

**Example `config.yaml` for Docker:**
```yaml
comfyui:
  # macOS/Windows
  comfyui_url: http://host.docker.internal:8188
  
  # Linux (replace with actual host IP)
  # comfyui_url: http://192.168.1.100:8188
```

### Development Environment

Development setups typically use minimal environment variables:
- `PIXELLE_VIDEO_ROOT` - Not set (auto-detected)
- Browser paths - Auto-detected from system
- Configuration - Read from `config.yaml` in repository root

Sources: [docker-compose.yml:49-57](), [docker-compose.yml:86-94](), [docker-start.sh:10-35]()

---

## Usage Examples

### Example 1: Override ComfyUI URL for Development

```bash
# Temporarily use a different ComfyUI instance
export COMFYUI_BASE_URL=http://localhost:8188
uv run streamlit run web/app.py
```

### Example 2: Docker Deployment with Custom Timezone

```yaml
# docker-compose.override.yml
services:
  api:
    environment:
      - TZ=Europe/Paris
      - COMFYUI_BASE_URL=http://192.168.1.50:8188
  
  web:
    environment:
      - TZ=Europe/Paris
```

### Example 3: Windows Portable with Custom Browser

```batch
rem Set custom Chrome path
set BROWSER_EXECUTABLE_PATH=C:\Tools\chrome-portable\chrome.exe

rem Launch application
start.bat
```

### Example 4: CI/CD Pipeline Configuration

```yaml
# GitHub Actions example
env:
  COMFYUI_BASE_URL: ${{ secrets.COMFYUI_URL }}
  RUNNINGHUB_API_KEY: ${{ secrets.RUNNINGHUB_KEY }}
  LLM_API_KEY: ${{ secrets.LLM_KEY }}
  STREAMLIT_BROWSER_GATHER_USAGE_STATS: false
```

### Example 5: Docker Build for China Region

```bash
# Build with China mirrors for faster dependency installation
USE_CN_MIRROR=true docker-compose build

# Start services
docker-compose up -d
```

Sources: [docker-compose.yml:1-122](), [Dockerfile:1-77]()

---

## Environment Variables by Deployment Type

| Variable | Docker | Windows | Development | Required |
|----------|--------|---------|-------------|----------|
| `PIXELLE_VIDEO_ROOT` | ✓ (implicit) | ✓ (auto-set) | Optional | No |
| `BROWSER_EXECUTABLE_PATH` | ✓ | Optional | Optional | No |
| `CHROME_BIN` | ✓ | Optional | Optional | No |
| `COMFYUI_BASE_URL` | Optional | Optional | Optional | For selfhost workflows |
| `RUNNINGHUB_API_KEY` | Optional | Optional | Optional | For runninghub workflows |
| `LLM_API_KEY` | Optional | Optional | Optional | For LLM features |
| `LLM_BASE_URL` | Optional | Optional | Optional | For LLM features |
| `LLM_MODEL` | Optional | Optional | Optional | For LLM features |
| `STREAMLIT_SERVER_PORT` | ✓ | Optional | Optional | No |
| `STREAMLIT_SERVER_ADDRESS` | ✓ | Optional | Optional | No |
| `STREAMLIT_BROWSER_GATHER_USAGE_STATS` | ✓ | Optional | Optional | No |
| `TZ` | ✓ | N/A | N/A | No |
| `USE_CN_MIRROR` | Build-time | Build-time | N/A | No |
| `UV_HTTP_TIMEOUT` | Build-time | N/A | N/A | No |

✓ = Commonly used in this deployment type

Sources: [Dockerfile:1-77](), [docker-compose.yml:1-122](), [pixelle_video/config/schema.py:21-96]()

---

## Security Considerations

### Sensitive Variables

The following environment variables contain sensitive data and should be protected:

- `RUNNINGHUB_API_KEY` - Cloud service API key
- `LLM_API_KEY` - Language model API key
- Any API keys in override variables

**Best Practices:**

1. **Never commit** `.env` files containing secrets to version control
2. **Use secret management** systems in production (Docker secrets, Kubernetes secrets, HashiCorp Vault)
3. **Rotate keys** regularly
4. **Restrict access** to configuration files and environment variable settings
5. **Use read-only mounts** for configuration in Docker when possible

### File Exclusions

The following files are excluded from version control and Docker images to prevent secret leakage:

- `.env`
- `config.yaml` [.dockerignore:58]()
- `config.yaml.bak` [.dockerignore:59]()

Sources: [.dockerignore:58-59]()

---

## Troubleshooting

### Common Issues

**Issue:** Browser not found for HTML rendering

**Solution:** Set `BROWSER_EXECUTABLE_PATH` or `CHROME_BIN` explicitly:
```bash
export BROWSER_EXECUTABLE_PATH=/usr/bin/chromium
```

**Issue:** ComfyUI connection fails from Docker

**Solution:** Use `host.docker.internal` instead of `localhost`:
```yaml
comfyui:
  comfyui_url: http://host.docker.internal:8188
```

**Issue:** Configuration changes not taking effect

**Solution:** Check environment variable precedence; environment variables override `config.yaml`. Unset the variable or restart the service.

**Issue:** Windows package can't find resources

**Solution:** Ensure `start.bat` is used for launch, which sets `PIXELLE_VIDEO_ROOT` correctly. Do not run Python scripts directly.

Sources: [web/components/settings.py:47-97](), [pixelle_video/utils/llm_util.py:88-107]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/FAQ_CN.md](docs/FAQ_CN.md)
- [docs/en/development/contributing.md](docs/en/development/contributing.md)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/en/gallery/index.md](docs/en/gallery/index.md)
- [docs/en/troubleshooting.md](docs/en/troubleshooting.md)
- [docs/zh/development/contributing.md](docs/zh/development/contributing.md)
- [docs/zh/faq.md](docs/zh/faq.md)
- [docs/zh/gallery/index.md](docs/zh/gallery/index.md)
- [docs/zh/troubleshooting.md](docs/zh/troubleshooting.md)

</details>



This page provides diagnostic procedures and solutions for common issues encountered when installing, configuring, and using Pixelle-Video. For configuration basics and initial setup, see [Configuration Basics](#2.3). For detailed subsystem architecture that may help diagnose issues, see [Architecture](#3).

## Problem Categories

Pixelle-Video issues typically fall into four categories:

1.  **Installation Issues** - Problems during Docker, Windows portable, or source installation
2.  **Configuration Issues** - LLM, ComfyUI, or service connection problems
3.  **Video Generation Issues** - Failures during the generation pipeline
4.  **Performance Issues** - Slow generation or resource exhaustion

---

## Installation Issues

This section covers common problems encountered during the installation of Pixelle-Video, including dependency issues, missing executables, and platform-specific setup challenges. For details, see [Installation Issues](#9.1).

### Dependency Installation Failed

If you encounter issues with dependency installation, especially when using `uv`, you can try cleaning the cache and reinstalling.

```bash
# Clean cache
uv cache clean

# Reinstall
uv sync
```
Sources: [docs/en/troubleshooting.md:9-17](), [docs/zh/troubleshooting.md:9-17]()

### Missing Chrome Executable

If you see an error message like "Could not find a Chrome executable...", it means that the system lacks the Chrome browser core, which is required for features dependent on browser rendering.

**Solution**: Download and install Google Chrome browser.
Sources: [docs/FAQ.md:47-50](), [docs/FAQ_CN.md:49-52]()

---

## Configuration Issues

This section addresses problems related to configuring external services like LLMs and ComfyUI, as well as general invalid settings. For details, see [Configuration Issues](#9.2).

### ComfyUI Connection Failed

If Pixelle-Video cannot connect to ComfyUI, check the following:

1.  **ComfyUI Status**: Ensure your ComfyUI instance is running.
2.  **URL Configuration**: Verify that the `comfyui_url` in your `config.yaml` or environment variables is correct (e.g., `http://127.0.0.1:8188`).
3.  **Network/Firewall**: Check for network connectivity issues or firewall blocks.
4.  **Test Connection**: Use the "Test Connection" button in the Web UI or manually access the ComfyUI address in a browser.
Sources: [docs/en/faq.md:70-75](), [docs/zh/faq.md:69-75](), [docs/en/troubleshooting.md:23-34](), [docs/zh/troubleshooting.md:23-34]()

### LLM API Call Failed

Problems with LLM API calls often stem from incorrect credentials or network issues.

1.  **API Key**: Verify that your `api_key` is correct and has sufficient balance.
2.  **Base URL**: Ensure the `base_url` for your LLM provider is accurate (no extra spaces or incorrect suffixes).
3.  **Model Name**: Check if the `model_name` is spelled correctly.
4.  **Network Connection**: Confirm your network connection is stable.
Sources: [docs/FAQ.md:40-46](), [docs/FAQ_CN.md:42-48](), [docs/en/faq.md:76-81](), [docs/zh/faq.md:76-81](), [docs/en/troubleshooting.md:36-48](), [docs/zh/troubleshooting.md:36-48]()

---

## Video Generation Issues

This section covers failures that occur during the video generation pipeline, including issues with templates, media generation (images, TTS), and overall pipeline execution. For details, see [Video Generation Issues](#9.3).

### TTS (Text-to-Speech) Errors

The default Edge-TTS service can be unstable due to network fluctuations.

**Solution**:
*   Check your network connection.
*   It is recommended to switch to **ComfyUI TTS** workflows (select workflows with the `tts_` prefix) for higher stability.
Sources: [docs/FAQ.md:34-39](), [docs/FAQ_CN.md:36-41]()

### Video Generation Failed

If video generation fails, consider these common causes:

1.  **Workflow File**: Ensure the ComfyUI workflow file is not corrupted and exists in the expected location.
2.  **Models**: Confirm that ComfyUI has downloaded all required models for the selected workflow.
3.  **Resources**: Check for sufficient disk space and memory on your system.
Sources: [docs/en/troubleshooting.md:53-64](), [docs/zh/troubleshooting.md:53-64]()

### Generated Videos Location

All generated videos are automatically saved in the `output/` folder within the project directory. The interface will display the video duration, file size, number of shots, and a download link upon completion.
Sources: [docs/FAQ.md:51-53](), [docs/FAQ_CN.md:54-56]()

---

## Performance Optimization

This section provides guidance on optimizing video generation speed, managing resource consumption, and tuning Pixelle-Video for different workloads. For details, see [Performance Optimization](#9.4).

### Slow Generation Speed

If video generation is slow, consider these optimization tips:

1.  **ComfyUI Location**: Use a local ComfyUI instance instead of a cloud service for faster processing.
2.  **Scene Count**: Reduce the number of scenes in your video.
3.  **LLM Choice**: Use a faster LLM (e.g., Qianwen or `gpt-3.5-turbo`).
4.  **Network**: Check your network connection for stability.
Sources: [docs/en/troubleshooting.md:82-90](), [docs/zh/troubleshooting.md:82-90]()

### Cost Optimization

The cost of video generation varies based on the services used:

*   **Completely Free**: Using Ollama + Local ComfyUI.
*   **Recommended**: Qianwen + Local ComfyUI is typically very low cost (approx. $0.01-0.05 per video).
*   **Cloud Solution**: OpenAI + RunningHub will incur higher costs.
Sources: [docs/en/faq.md:61-65](), [docs/zh/faq.md:60-64]()

---

## Diagnostic Tools and Logging

### Enable Debug Logging

To get more detailed output for troubleshooting, set the `LOGURU_LEVEL` environment variable to `DEBUG` before running Pixelle-Video.

```bash
export LOGURU_LEVEL=DEBUG
uv run streamlit run web/app.py
```

In Docker, you can set this in your `docker-compose.yml`:

```yaml
services:
  web:
    environment:
      - LOGURU_LEVEL=DEBUG
```

### Inspect Docker Logs

If you are running Pixelle-Video with Docker, you can view the logs for individual services or all services:

```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f web
docker-compose logs -f api

# View last 100 lines
docker-compose logs --tail=100 web
```

### Log Files

Log files are located in the project root directory:
*   `api_server.log` - Logs for the API service.
*   `test_output.log` - Logs from test runs.
Sources: [docs/en/troubleshooting.md:104-108](), [docs/zh/troubleshooting.md:103-107]()

---

## Getting Help

If this troubleshooting guide does not resolve your issue:

1.  **Check Logs**: Enable debug logging and examine output.
2.  **Search Issues**: Look for similar problems in [GitHub Issues](https://github.com/AIDC-AI/Pixelle-Video/issues).
3.  **Create Issue**: Provide:
    *   Error message and stack trace
    *   Deployment method (Docker/Windows/Source)
    *   Configuration (with sensitive keys removed)
    *   Steps to reproduce
4.  **Consult Documentation**: See [full documentation site](https://aidc-ai.github.io/Pixelle-Video).

For architecture and subsystem details that may help diagnose complex issues, see:
*   [System Architecture Overview](#3.1)
*   [Core Services](#3.2)
*   [Video Generation Pipelines](#3.3)

---

# Page: Installation Issues

# Installation Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreate.sh](.devcontainer/postCreate.sh)
- [.devcontainer/postStart.sh](.devcontainer/postStart.sh)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/FAQ_CN.md](docs/FAQ_CN.md)

</details>



This page provides troubleshooting guidance for installation problems across all deployment methods: Docker, Windows portable package, and source installation. This covers dependency installation, system requirements, and environment setup issues.

For issues during video generation after successful installation, see [Video Generation Issues](#9.3). For configuration problems with LLM or ComfyUI services, see [Configuration Issues](#9.2).

---

## Installation Method Decision Flow

Understanding which installation method you're using helps identify the right troubleshooting approach:

```mermaid
flowchart TD
    Start["Installation Problem"] --> Method{Which method?}
    
    Method -->|Docker| DockerCheck["Using docker-compose.yml"]
    Method -->|Windows Package| WinCheck["Using start.bat"]
    Method -->|Source| SourceCheck["Using uv/pip"]
    
    DockerCheck --> DockerIssues["Docker-specific issues:<br/>- Build failures<br/>- Container startup<br/>- Volume mounting"]
    
    WinCheck --> WinIssues["Windows package issues:<br/>- Python not found<br/>- FFmpeg missing<br/>- Module errors"]
    
    SourceCheck --> SourceIssues["Source installation issues:<br/>- Dependency conflicts<br/>- Virtual environment<br/>- System packages"]
    
    DockerIssues --> Solutions["See Docker Issues section"]
    WinIssues --> Solutions
    SourceIssues --> Solutions
```

Sources: [docker-compose.yml:1-100](), [packaging/windows/templates/start.bat:1-43](), [docs/en/getting-started/installation.md:1-135]()

---

## Docker Installation Issues

### Build Failures

Docker build issues typically occur during the image creation phase when `docker-compose build` or `docker-compose up -d` is run.

#### Mirror and Network Issues

**Problem:** Build fails with timeout or "connection refused" errors during dependency download.

**Diagnosis:**
```bash
# Check build logs for download failures
docker-compose build 2>&1 | grep -i "error\|timeout\|refused"
```

**Solution:** The Dockerfile supports China mirrors for faster downloads. Enable by setting environment variable:

```bash
# Use China mirrors (Aliyun)
USE_CN_MIRROR=true docker-compose up -d --build
```

**Build Argument Flow:**

```mermaid
flowchart LR
    EnvVar["USE_CN_MIRROR=true"] --> BuildArg["ARG USE_CN_MIRROR<br/>Dockerfile:8"]
    BuildArg --> AptMirror["sed debian.sources<br/>Dockerfile:16-18"]
    BuildArg --> UvInstall["pip install uv<br/>from tuna mirror<br/>Dockerfile:36-40"]
    BuildArg --> UvSync["uv pip install -e .<br/>with -i flag<br/>Dockerfile:52-57"]
    
    AptMirror --> Packages["ffmpeg, chromium,<br/>fonts-noto-cjk<br/>Dockerfile:25-31"]
    UvInstall --> VenvPath["/root/.local/bin/uv<br/>Dockerfile:41"]
    UvSync --> Venv[".venv virtual env<br/>Dockerfile:52"]
```

The `USE_CN_MIRROR` build argument affects multiple layers:
- APT sources: `sed` command replaces `deb.debian.org` → `mirrors.aliyun.com` [Dockerfile:16-18]()
- Python packages: UV uses `-i https://pypi.tuna.tsinghua.edu.cn/simple/` [Dockerfile:54]()
- UV installer: Installed via pip from Tsinghua mirror [Dockerfile:37]()

**Technical Details:**

| Component | Default Source | China Mirror | Configuration Line |
|-----------|---------------|--------------|-------------------|
| Debian sources | `deb.debian.org` | `mirrors.aliyun.com` | [Dockerfile:16]() |
| Python packages (UV) | `pypi.org` | `pypi.tuna.tsinghua.edu.cn/simple` | [Dockerfile:54]()
| UV installer | `astral.sh` script | pip from tuna mirror | [Dockerfile:37]()

**Docker Compose Integration:**

The build argument is passed from `docker-compose.yml` [docker-compose.yml:18-19]():
```yaml
build:
  args:
    USE_CN_MIRROR: ${USE_CN_MIRROR:-false}
```

This allows setting via environment variable: `USE_CN_MIRROR=true docker-compose up -d`

Sources: [Dockerfile:8-57](), [docker-compose.yml:18-19]()

---

#### Dependency Installation Failures

**Problem:** Build fails during `uv pip install` step with dependency resolution errors.

**Common Error Messages:**
```
error: Failed to download distributions
error: Failed to prepare distributions
error: No solution found when resolving dependencies
```

**Root Causes and Solutions:**

```mermaid
flowchart TD
    DepFailure["uv pip install -e .<br/>Dockerfile:54-57"] --> Check1{Build arg<br/>USE_CN_MIRROR?}
    
    Check1 -->|true| CnPath["Uses tuna mirror<br/>-i pypi.tuna.tsinghua.edu.cn"]
    Check1 -->|false| DefaultPath["Uses default pypi.org"]
    
    CnPath --> Timeout1{UV_HTTP_TIMEOUT<br/>set?}
    DefaultPath --> Timeout2{UV_HTTP_TIMEOUT<br/>set?}
    
    Timeout1 -->|No| Error1["Timeout after 30s<br/>Default timeout"]
    Timeout1 -->|Yes| Success1["Extended timeout:<br/>300 seconds<br/>Dockerfile:51"]
    
    Timeout2 -->|No| Error2["May timeout in<br/>slow networks"]
    Timeout2 -->|Yes| Success2["Extended timeout"]
    
    Error1 --> Fix["Set UV_HTTP_TIMEOUT=300<br/>in RUN command"]
    Error2 --> Fix
```

**Solution:** The Dockerfile sets extended timeout [Dockerfile:51]():

```dockerfile
RUN export UV_HTTP_TIMEOUT=300 && \
    uv venv && \
    if [ "$USE_CN_MIRROR" = "true" ]; then \
        uv pip install -e . -i https://pypi.tuna.tsinghua.edu.cn/simple; \
    else \
        uv pip install -e .; \
    fi
```

**Key Configuration Parameters:**

| Parameter | Purpose | Default | Dockerfile Setting |
|-----------|---------|---------|-------------------|
| `UV_HTTP_TIMEOUT` | Network timeout (seconds) | 30 | 300 [Dockerfile:51]() |
| `-i` flag | PyPI index URL | pypi.org | tuna mirror [Dockerfile:54]() |
| `-e .` | Editable install | N/A | Installs from pyproject.toml [Dockerfile:54]() |

**Dependencies Installed:**

The installation reads from [pyproject.toml]() and installs packages including:
- `streamlit` - Web UI framework
- `fastapi` - REST API framework
- `comfykit` - ComfyUI workflow management
- `html2image` - HTML rendering (requires chromium)
- `openai` - LLM client library

**Manual Fix:** If automatic mirror selection fails:

```bash
# Use different mirror
docker build --build-arg USE_CN_MIRROR=true \
  --build-arg CUSTOM_MIRROR=mirrors.cloud.tencent.com .

# Or rebuild with extended timeout
docker-compose build --build-arg UV_HTTP_TIMEOUT=600
```

Sources: [Dockerfile:46-57](), [pyproject.toml:dependencies]()

---

#### Missing System Dependencies

**Problem:** Build fails with "chromium not found" or "ffmpeg not found" errors during `apt-get install`.

**System Dependencies Flow:**

```mermaid
flowchart TD
    AptUpdate["apt-get update<br/>Dockerfile:25"] --> Install["apt-get install -y<br/>Dockerfile:25"]
    
    Install --> curl["curl<br/>For health checks"]
    Install --> ffmpeg["ffmpeg<br/>For VideoService"]
    Install --> chromium["chromium<br/>For Html2Image"]
    Install --> driver["chromium-driver<br/>For browser automation"]
    Install --> fonts["fonts-noto-cjk<br/>For CJK text rendering"]
    
    ffmpeg --> EnvFFmpeg["Used by:<br/>pixelle_video.services.video_service"]
    chromium --> EnvChrome["BROWSER_EXECUTABLE_PATH<br/>CHROME_BIN<br/>Dockerfile:73-74"]
    fonts --> Templates["Used in:<br/>templates/*.html"]
```

**Affected Components:**

| Package | Used By | Purpose | Dockerfile Line |
|---------|---------|---------|----------------|
| `curl` | Health checks | Docker healthcheck [docker-compose.yml:38]() | [Dockerfile:26]() |
| `ffmpeg` | `VideoService` | Concatenation, audio mixing | [Dockerfile:27]() |
| `chromium` | `Html2Image` | HTML→PNG rendering | [Dockerfile:28]() |
| `chromium-driver` | `Html2Image` | Browser automation | [Dockerfile:29]() |
| `fonts-noto-cjk` | Template rendering | Chinese/Japanese/Korean text | [Dockerfile:30]()

**Environment Variables Set:**

After installation, the Dockerfile sets browser paths [Dockerfile:73-74]():
```dockerfile
ENV BROWSER_EXECUTABLE_PATH=/usr/bin/chromium
ENV CHROME_BIN=/usr/bin/chromium
```

These are used by `html2image` library in `pixelle_video.services.html_frame_generator`.

**Diagnosis:**
```bash
# Check if dependencies installed successfully
docker-compose build 2>&1 | grep "apt-get install"

# Verify inside container
docker-compose run --rm api which ffmpeg
docker-compose run --rm api which chromium
```

**Solution:** The Dockerfile installs these automatically [Dockerfile:25-31](). If build fails:

1. Check Docker network connectivity to Debian mirrors
2. Try with China mirrors: `USE_CN_MIRROR=true docker-compose build`
3. Verify Docker has sufficient disk space (minimum 5GB free)
4. Check mirror availability: `sed` command in [Dockerfile:16-18]()

Sources: [Dockerfile:25-31](), [Dockerfile:73-74](), [docker-compose.yml:38]()

---

### Container Startup Issues

#### Config File Mounting Problems

**Problem:** Container starts but shows "config.yaml not found" or "config.yaml is a directory" error.

**Root Cause:** Docker mount issue where `config.yaml` becomes a directory instead of a file when the file doesn't exist on the host before first run.

**Volume Mount Configuration:**

```mermaid
flowchart TD
    HostConfig["Host: ./config.yaml"] -->|Mount| ContainerPath["/app/config.yaml<br/>docker-compose.yml:27"]
    
    ContainerPath --> Check{File exists<br/>on host?}
    
    Check -->|Yes| Correct["File mounted correctly<br/>Used by get_config()"]
    Check -->|No| Wrong["Docker creates directory<br/>mkdir -p behavior"]
    
    Wrong --> Error["PixelleVideoCore fails:<br/>Can't load config.yaml"]
    Correct --> Core["PixelleVideoCore<br/>loads config successfully"]
    
    Error --> Fix["docker-start.sh:11-14<br/>Detects and removes directory"]
    Fix --> Copy["cp config.example.yaml<br/>config.yaml<br/>docker-start.sh:20"]
```

**Diagnosis:**
```bash
# Check if config.yaml is a directory
ls -la config.yaml
# If output shows "drwxr-xr-x", it's a directory (wrong)
# If output shows "-rw-r--r--", it's a file (correct)

# Check container mount
docker-compose exec api ls -la /app/config.yaml
```

**Affected Code:**

The configuration is loaded by:
- `pixelle_video.core.config.get_config()` - Reads `/app/config.yaml`
- `PixelleVideoCore.__init__()` - Initializes with config dict
- `web/app.py` - Streamlit UI reads config on startup
- `api/app.py` - FastAPI reads config on startup

**Solution:** The `docker-start.sh` script handles this automatically [docker-start.sh:10-35]():

```bash
# Check if config.yaml exists as a directory (Docker mount issue)
if [ -d config.yaml ]; then
    echo "⚠️  config.yaml is a directory (Docker mount issue), removing it..."
    rm -rf config.yaml
fi

# Create from example if not found
if [ ! -f config.yaml ]; then
    echo "⚠️  config.yaml not found, creating from config.example.yaml..."
    if [ -f config.example.yaml ]; then
        cp config.example.yaml config.yaml
        echo "✅ config.yaml created successfully!"
    fi
fi
```

**Manual Fix:**
```bash
# Stop containers
docker-compose down

# Remove incorrect directory
rm -rf config.yaml

# Create config from example
cp config.example.yaml config.yaml

# Edit required settings
nano config.yaml  # Add LLM API keys, etc.

# Start again
docker-compose up -d
```

**Configuration Requirements:**

After fixing the mount, you must configure:
1. `llm.api_key` - For script generation
2. `llm.base_url` - LLM endpoint (OpenAI-compatible)
3. `comfyui.base_url` or `runninghub.api_key` - For media generation

See [Configuration Issues](#9.2) for details.

Sources: [docker-start.sh:10-35](), [docker-compose.yml:27](), [pixelle_video/core/config.py]()

---

#### Volume Permission Issues

**Problem:** Container can't write to `output/` or `data/` directories.

**Error Messages:**
```
PermissionError: [Errno 13] Permission denied: '/app/output/task_xxx/final.mp4'
OSError: [Errno 30] Read-only file system: '/app/data/bgm/custom.mp3'
FileNotFoundError: [Errno 2] No such file or directory: '/app/output'
```

**Volume Mount Structure:**

```mermaid
flowchart LR
    Host["Host filesystem"] -->|mount| Container["/app inside container"]
    
    Host -->|./config.yaml| ContainerConfig["/app/config.yaml<br/>R/W required"]
    Host -->|./data| ContainerData["/app/data<br/>Custom resources"]
    Host -->|./output| ContainerOutput["/app/output<br/>Generated videos"]
    
    ContainerConfig --> Core["PixelleVideoCore<br/>reads/writes config"]
    ContainerData --> Resources["Resource loaders:<br/>bgm/, templates/, workflows/"]
    ContainerOutput --> Pipeline["Pipeline writes:<br/>frames/, final.mp4, metadata.json"]
    
    Core -.->|PermissionError| PermFix["chmod 755 config.yaml"]
    Resources -.->|PermissionError| PermFix2["chmod -R 755 data/"]
    Pipeline -.->|PermissionError| PermFix3["chmod -R 755 output/"]
```

**Affected Services:**

Both services need write access [docker-compose.yml:24-35](), [docker-compose.yml:63-72]():

| Service | Volume | Access Type | Used For |
|---------|--------|-------------|----------|
| `api` | `/app/config.yaml` | Read/Write | Save config changes |
| `api` | `/app/data` | Read | Custom bgm/templates/workflows |
| `api` | `/app/output` | Read/Write | Video generation output |
| `web` | `/app/config.yaml` | Read/Write | UI config updates |
| `web` | `/app/data` | Read | Resource preview |
| `web` | `/app/output` | Read | Video playback |

**Diagnosis:**
```bash
# Check volume ownership inside container
docker-compose exec api ls -la /app/output /app/data /app/config.yaml

# Check host permissions
ls -la config.yaml data/ output/

# Check who owns the process
docker-compose exec api id
```

**Directory Creation:**

The Dockerfile creates empty directories [Dockerfile:70]():
```dockerfile
RUN mkdir -p /app/output /app/data /app/temp
```

But host-mounted volumes override these, so host directories must exist with correct permissions.

**Solution:** Ensure host directories have correct permissions:

```bash
# Create directories if they don't exist
mkdir -p data output temp

# Set permissions (Linux/Mac)
chmod 755 config.yaml data output temp

# Set ownership to current user (Linux)
sudo chown -R $(id -u):$(id -g) config.yaml data output temp

# On macOS, usually no chown needed (user ID matches)
```

**Verification:**
```bash
# Test write access
docker-compose exec api touch /app/output/test.txt
docker-compose exec api rm /app/output/test.txt

# Should succeed without permission errors
```

Sources: [docker-compose.yml:24-35](), [docker-compose.yml:63-72](), [Dockerfile:70]()

---

#### Health Check Failures

**Problem:** Container shows as "unhealthy" in `docker-compose ps` output.

**Health Check Endpoints:**
- API service: `http://localhost:8000/health` [docker-compose.yml:38]()
- Web service: `http://localhost:8501/_stcore/health` [docker-compose.yml:79]()

**Health Check Flow:**

```mermaid
flowchart TD
    Start["Container starts"] --> Grace["start_period: 10s<br/>15s for web"]
    
    Grace --> Check["curl health endpoint<br/>Every 30s"]
    
    Check --> Timeout{Response<br/>within 10s?}
    
    Timeout -->|No| Retry["Increment retry count"]
    Timeout -->|Yes| Status{HTTP status}
    
    Status -->|200 OK| Healthy["Mark healthy"]
    Status -->|Error| Retry
    
    Retry --> Count{Retries < 3?}
    Count -->|Yes| Check
    Count -->|No| Unhealthy["Mark unhealthy<br/>Container flagged in<br/>docker-compose ps"]
    
    Healthy --> Wait["Wait interval: 30s"]
    Wait --> Check
```

**Health Check Configuration Details:**

API Service [docker-compose.yml:37-42]():
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s       # Check every 30 seconds
  timeout: 10s        # Fail if takes >10 seconds
  retries: 3          # Mark unhealthy after 3 failures
  start_period: 10s   # Grace period for API startup
```

Web Service [docker-compose.yml:78-83]():
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 15s   # Longer grace for Streamlit startup
```

**Diagnosis:**
```bash
# Check container health status
docker-compose ps
# Look for "healthy" or "unhealthy" in STATUS column

# View health check logs
docker-compose logs api | grep health
docker-compose logs web | grep health

# Test health endpoints manually
curl -f http://localhost:8000/health
# Should return: {"status": "healthy"}

curl -f http://localhost:8501/_stcore/health
# Should return: OK
```

**Common Causes and Solutions:**

| Symptom | Root Cause | Diagnosis | Solution |
|---------|-----------|-----------|----------|
| API unhealthy | Config invalid | `docker-compose logs api \| head -20` | Fix config.yaml syntax |
| API unhealthy | Port 8000 in use | `netstat -tlnp \| grep 8000` | `lsof -ti:8000 \| xargs kill` |
| Web unhealthy | Port 8501 in use | `netstat -tlnp \| grep 8501` | `lsof -ti:8501 \| xargs kill` |
| Both unhealthy | Out of memory | `docker stats` | Increase Docker memory |
| API unhealthy | LLM config missing | Check logs | Add `llm.api_key` to config |
| API unhealthy | Module import error | `docker-compose logs api` | Rebuild: `docker-compose up -d --build` |

**Dependency Issues:**

The API service health can fail if:
- `curl` not installed (should be in [Dockerfile:26]())
- API app fails to start due to import errors
- Config validation fails in `PixelleVideoCore.__init__()`

**Verification Commands:**
```bash
# Check if curl installed
docker-compose exec api which curl
# Should return: /usr/bin/curl

# Check API startup logs
docker-compose logs api --tail=50

# Check web startup logs
docker-compose logs web --tail=50

# Manual health check from inside container
docker-compose exec api curl -f http://localhost:8000/health
docker-compose exec web curl -f http://localhost:8501/_stcore/health
```

**Fix Unhealthy Containers:**
```bash
# Restart services
docker-compose restart api web

# Rebuild if dependency issue
docker-compose up -d --build

# Check with extended logs
docker-compose logs -f
```

Sources: [docker-compose.yml:37-42](), [docker-compose.yml:78-83](), [Dockerfile:26]()

---

## Windows Portable Package Issues

### Python Environment Issues

#### Python Not Found Error

**Problem:** Running `start.bat` shows "Python not found" or "python.exe is not recognized".

**Error Message:**
```
'python.exe' is not recognized as an internal or external command
```

**Root Cause Flow:**

```mermaid
flowchart TD
    Error["Python Not Found"] --> Check1{python/ folder<br/>exists?}
    
    Check1 -->|No| Cause1["Incomplete extraction:<br/>Archive corrupted or<br/>partial extraction"]
    Check1 -->|Yes| Check2{python311/<br/>subfolder exists?}
    
    Check2 -->|No| Cause2["Wrong extraction path:<br/>Extracted to wrong<br/>directory structure"]
    Check2 -->|Yes| Check3{python.exe<br/>exists?}
    
    Check3 -->|No| Cause3["Antivirus blocked:<br/>EXE files quarantined"]
    Check3 -->|Yes| Cause4["PATH not set:<br/>start.bat not run<br/>from correct location"]
    
    Cause1 --> Fix1["Re-download and<br/>extract completely"]
    Cause2 --> Fix2["Check folder structure:<br/>Must be python/python311/"]
    Cause3 --> Fix3["Add antivirus exception<br/>for package folder"]
    Cause4 --> Fix4["Run start.bat from<br/>package root directory"]
```

**Expected Structure:**
```
Pixelle-Video-vX-win64/
├── python/
│   └── python311/
│       ├── python.exe           ← Must exist
│       ├── python311.dll
│       └── Lib/
├── tools/
├── Pixelle-Video/
└── start.bat
```

**Verification:**
```batch
:: From package root directory
dir python\python311\python.exe
:: Should show file, not "File Not Found"
```

**Solution Checklist:**
1. Verify complete extraction (check ZIP file size matches download)
2. Check antivirus logs for quarantined files
3. Ensure `start.bat` is run from package root
4. Verify PATH setup in [packaging/windows/templates/start.bat:10-12]():

```batch
set "PYTHON_HOME=%~dp0python\python311"
set "PATH=%PYTHON_HOME%;%PYTHON_HOME%\Scripts;%~dp0tools\ffmpeg\bin;%PATH%"
```

Sources: [packaging/windows/templates/start.bat:10-12](), [packaging/windows/templates/README.txt:76-78](), [packaging/windows/build.py:269-284]()

---

#### Module Not Found Errors

**Problem:** Application starts but shows "ModuleNotFoundError" for installed packages.

**Common Error Messages:**
```
ModuleNotFoundError: No module named 'streamlit'
ModuleNotFoundError: No module named 'pixelle_video'
ImportError: cannot import name 'PixelleVideoCore'
```

**Root Cause Mapping:**

```mermaid
graph TB
    ModuleError["Module Not Found"] --> Type1{Error type?}
    
    Type1 -->|streamlit/<br/>fastapi/etc| SitePackages["site-packages<br/>not enabled"]
    Type1 -->|pixelle_video| PYTHONPATH["PYTHONPATH<br/>not set"]
    
    SitePackages --> Check1["Check python311._pth:<br/>'import site' line"]
    PYTHONPATH --> Check2["Check start.bat:<br/>PYTHONPATH variable"]
    
    Check1 --> Fix1["Enable in build:<br/>build.py:310-334"]
    Check2 --> Fix2["Set in start.bat:<br/>Line 19"]
    
    Fix1 --> Verify["Verify: python -c<br/>'import streamlit'"]
    Fix2 --> Verify
```

**Diagnosis:**

1. **Check site-packages enabled:**
```batch
:: From package root
type python\python311\python311._pth
:: Should contain uncommented "import site" line
```

Expected content [packaging/windows/build.py:310-334]():
```
python311.zip
.

# Uncommented import site line
import site
```

2. **Check PYTHONPATH set:**
```batch
:: From package root
python\python311\python.exe -c "import sys; print('\n'.join(sys.path))"
:: Should include Pixelle-Video directory
```

**Solution:**

For **standard library/pip packages** (streamlit, fastapi, etc.):
- These are in `python311\Lib\site-packages\`
- Requires `import site` enabled in `python311._pth`
- This is done during build: [packaging/windows/build.py:314-333]()

For **pixelle_video module**:
- Located in `Pixelle-Video/pixelle_video/`
- Requires `PYTHONPATH` set to project root
- This is done in launcher: [packaging/windows/templates/start.bat:18-19]()

```batch
set "PYTHONPATH=%PROJECT_ROOT%"
```

**Manual Fix if Issues Persist:**

1. **Re-enable site-packages:**
```batch
:: Edit python\python311\python311._pth
:: Uncomment or add: import site
```

2. **Verify installation:**
```batch
python\python311\python.exe -m pip list
:: Should show installed packages
```

3. **Reinstall dependencies (last resort):**
```batch
python\python311\python.exe -m pip install -e Pixelle-Video
```

Sources: [packaging/windows/templates/start.bat:18-22](), [packaging/windows/build.py:310-334](), [packaging/windows/templates/README.txt:85-86]()

---

### FFmpeg Issues

#### FFmpeg Not Found

**Problem:** Video generation fails with "ffmpeg command not found" error.

**Error Message:**
```
FileNotFoundError: [WinError 2] The system cannot find the file specified: 'ffmpeg'
```

**Expected Location:**
```
Pixelle-Video-vX-win64/
└── tools/
    └── ffmpeg/
        └── bin/
            ├── ffmpeg.exe      ← Must exist
            ├── ffprobe.exe
            └── ffplay.exe
```

**Diagnosis:**
```batch
:: Check FFmpeg exists
dir tools\ffmpeg\bin\ffmpeg.exe

:: Check PATH includes FFmpeg
echo %PATH% | findstr /i "ffmpeg"
```

**Solution:**

The `start.bat` adds FFmpeg to PATH automatically [packaging/windows/templates/start.bat:12]():

```batch
set "PATH=%PYTHON_HOME%;%PYTHON_HOME%\Scripts;%~dp0tools\ffmpeg\bin;%PATH%"
```

If FFmpeg is missing:

1. **Check extraction:** FFmpeg should be extracted during build [packaging/windows/build.py:286-308]()
2. **Manual download:** Get from [FFmpeg Builds](https://github.com/BtbN/FFmpeg-Builds/releases)
3. **Extract to:** `tools/ffmpeg/bin/`

Sources: [packaging/windows/templates/start.bat:12](), [packaging/windows/build.py:251-308]()

---

### Build-Related Issues (For Package Creators)

#### Cross-Platform Build Failures

**Problem:** Building Windows package on macOS/Linux fails at dependency installation.

**Error Message:**
```
ERROR: No suitable Python 3.11+ found. Please install Python 3.11+
```

**Root Cause:** The Windows portable package uses Python embedded distribution which can't run on non-Windows systems. The build script needs to install dependencies using system Python with `--target` flag.

**Detection Flow:**

```mermaid
flowchart TD
    Build["build.py running"] --> OSCheck{os.name}
    
    OSCheck -->|nt<br/>Windows| WinPath["Use embedded Python:<br/>python_dir/python.exe"]
    OSCheck -->|posix<br/>Mac/Linux| CrossPath["Use system Python:<br/>_find_suitable_python"]
    
    WinPath --> WinInstall["Direct installation:<br/>python.exe -m pip install"]
    CrossPath --> FindPy["Search for Python 3.11+:<br/>miniforge3, homebrew, etc"]
    
    FindPy --> Found{Found?}
    Found -->|Yes| CrossInstall["Install with --target:<br/>pip install --target site-packages"]
    Found -->|No| Error["RuntimeError:<br/>Python 3.11+ required"]
```

**Solution:** The build script detects cross-platform builds and uses system Python [packaging/windows/build.py:401-467]():

```python
if os.name == 'nt':
    # On Windows, use embedded Python
    python_exe = python_dir / "python.exe"
else:
    # Cross-platform build: use system Python
    python_cmd = self._find_suitable_python()
    if not python_cmd:
        raise RuntimeError("Python 3.11+ required for cross-platform build")
```

**Python Search Locations:** [packaging/windows/build.py:153-214]()
- Conda environments: `/Users/*/miniforge3/bin/python3`
- Homebrew: `/opt/homebrew/bin/python3`
- Manual install: `/usr/local/bin/python3`
- System: `python3.11`, `python3.12`, `python3.13`

**Requirements:**
- System Python 3.11 or higher
- pip installed and working
- Not from project virtual environment (`.venv` excluded)

Sources: [packaging/windows/build.py:153-467]()

---

#### Download Failures During Build

**Problem:** Build script fails downloading Python or FFmpeg archives.

**Error Messages:**
```
Download attempt 1 failed: [SSL: CERTIFICATE_VERIFY_FAILED]
All download attempts failed
```

**Retry Mechanism:** The build script retries downloads with fallback to curl [packaging/windows/build.py:111-150]():

```python
def download_file(self, url: str, output_path: Path, max_retries: int = 3) -> bool:
    for attempt in range(max_retries):
        try:
            # Try with urllib first (with lenient SSL)
            # Falls back to curl if fails
```

**Solutions:**

1. **Enable China mirrors** (if in China):
```bash
python packaging/windows/build.py --cn-mirror
```

2. **Manual download**: If automatic download fails, manually download and place in cache:
```bash
mkdir -p packaging/windows/.cache
# Download Python embedded from python.org
# Place in: packaging/windows/.cache/python-3.11.9-embed-amd64.zip
# Download FFmpeg from GitHub releases
# Place in: packaging/windows/.cache/ffmpeg-6.1.1-win64.zip
```

3. **Custom mirror**: Edit [packaging/windows/config/build_config.yaml:13-21]() to use different URLs.

Sources: [packaging/windows/build.py:111-150](), [packaging/windows/config/build_config.yaml:1-79]()

---

## Source Installation Issues

### Virtual Environment Issues

#### uv sync Failures

**Problem:** Running `uv sync` fails with lock file or dependency resolution errors.

**Common Error Messages:**
```
error: Failed to download distributions
error: No solution found when resolving dependencies
warning: `uv.lock` is out of sync with `pyproject.toml`
```

**Resolution Flow:**

```mermaid
flowchart TD
    UVError["uv sync failure"] --> Type{Error type?}
    
    Type -->|Lock out of sync| Lock["Update lock file:<br/>uv lock --upgrade"]
    Type -->|Download failure| Network["Network/mirror issue:<br/>Check UV_INDEX_URL"]
    Type -->|Dependency conflict| Conflict["Dependency resolution:<br/>Check constraints"]
    
    Lock --> Retry["Retry: uv sync"]
    Network --> Mirror["Try mirror:<br/>UV_INDEX_URL=..."]
    Conflict --> Manual["Check pyproject.toml<br/>dependencies"]
    
    Retry --> Success{Works?}
    Mirror --> Success
    Manual --> Success
    
    Success -->|No| Clean["Clean and retry:<br/>rm -rf .venv uv.lock<br/>uv sync"]
```

**Solutions by Error Type:**

| Error Pattern | Cause | Solution |
|---------------|-------|----------|
| `uv.lock is out of sync` | Lock file stale | `uv lock --upgrade && uv sync` |
| `Failed to download` | Network timeout | Set `UV_HTTP_TIMEOUT=300` |
| `Failed to download` (China) | Firewall/GFW | Use mirror: `UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple` |
| `No solution found` | Dependency conflict | Check `pyproject.toml` constraints |

**Network Configuration:**
```bash
# Set timeout
export UV_HTTP_TIMEOUT=300

# Use China mirror
export UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
export UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple

# Then sync
uv sync
```

**Clean Slate:**
```bash
# Remove virtual environment and lock
rm -rf .venv uv.lock

# Regenerate and sync
uv sync
```

Sources: [Dockerfile:51-65](), [docs/en/getting-started/installation.md:55-63]()

---

#### pip Installation Conflicts

**Problem:** Using pip instead of uv results in dependency conflicts or version mismatches.

**Error Messages:**
```
ERROR: pip's dependency resolver does not currently take into account all the packages that are installed
ERROR: Cannot install pixelle-video because these package versions have incompatible dependencies
```

**Root Cause:** pip's dependency resolver is less sophisticated than uv's, especially with complex dependency trees.

**Recommended Solution:** Use uv instead:

```bash
# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Remove pip-based venv
rm -rf venv

# Install with uv
uv sync
```

**If Must Use pip:** Use with constraints:

```bash
# Create fresh virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Upgrade pip first
pip install --upgrade pip setuptools wheel

# Install in editable mode
pip install -e .
```

Sources: [docs/en/getting-started/installation.md:65-79]()

---

### System Package Dependencies

#### Missing System Libraries

**Problem:** Installation succeeds but runtime fails with "library not found" errors.

**Common Missing Dependencies:**

```mermaid
graph TB
    RuntimeError["Runtime Error:<br/>Library Not Found"] --> Type{Which library?}
    
    Type -->|chromium| Chromium["html2image:<br/>BROWSER_EXECUTABLE_PATH"]
    Type -->|ffmpeg| FFmpeg["video processing:<br/>ffmpeg binary"]
    Type -->|libGL| OpenGL["OpenCV/Pillow:<br/>OpenGL libraries"]
    
    Chromium --> ChromeFix["Install: chromium-browser<br/>or google-chrome"]
    FFmpeg --> FFmpegFix["Install: ffmpeg<br/>system package"]
    OpenGL --> OpenGLFix["Install: libgl1<br/>libglib2.0-0"]
    
    ChromeFix --> SetEnv["Set: BROWSER_EXECUTABLE_PATH"]
    FFmpegFix --> VerifyCmd["Verify: ffmpeg -version"]
    OpenGLFix --> VerifyGL["Verify: import cv2"]
```

**Installation by Platform:**

**Ubuntu/Debian:**
```bash
# Install all required system packages
sudo apt-get update
sudo apt-get install -y \
    ffmpeg \
    chromium-browser \
    chromium-driver \
    fonts-noto-cjk \
    libgl1 \
    libglib2.0-0
```

**macOS:**
```bash
# Using Homebrew
brew install ffmpeg
brew install --cask google-chrome  # or chromium

# Chromium location: /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
```

**CentOS/RHEL:**
```bash
# Enable EPEL repository first
sudo yum install -y epel-release

# Install packages
sudo yum install -y \
    ffmpeg \
    chromium \
    chromium-headless \
    google-noto-sans-cjk-fonts
```

**Environment Variables:**

Set browser path if not auto-detected [Dockerfile:78-80]():

```bash
# Linux
export BROWSER_EXECUTABLE_PATH=/usr/bin/chromium-browser
export CHROME_BIN=/usr/bin/chromium-browser

# macOS
export BROWSER_EXECUTABLE_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

Sources: [Dockerfile:22-33](), [Dockerfile:78-80]()

---

## Verification Procedures

### Post-Installation Verification

After resolving installation issues, verify the installation is working correctly:

#### Component Verification Matrix

| Component | Verification Command | Expected Result | Troubleshooting Page |
|-----------|---------------------|-----------------|---------------------|
| Python Environment | `python --version` | Python 3.10+ | This page |
| Core Package | `python -c "import pixelle_video"` | No error | This page |
| Streamlit | `python -c "import streamlit"` | No error | This page |
| FastAPI | `python -c "import fastapi"` | No error | This page |
| FFmpeg | `ffmpeg -version` | Version info | This page |
| Chromium | `python -c "from html2image import Html2Image"` | No error | This page |
| Config Loading | `python -c "from pixelle_video.core import get_config; print(get_config())"` | Config dict | [Configuration Issues](#9.2) |
| ComfyUI Connection | Via Web UI "Test ComfyUI" | Success message | [Configuration Issues](#9.2) |

#### Full System Test

```bash
# Start web UI
streamlit run web/app.py
# or: uv run streamlit run web/app.py

# Should see:
#   You can now view your Streamlit app in your browser.
#   Local URL: http://localhost:8501
#   Network URL: http://192.168.x.x:8501
```

**Expected Behavior:**
1. Browser opens automatically to `http://localhost:8501`
2. Web UI loads without errors
3. "System Configuration" panel is accessible
4. No red error messages in terminal or UI

**If Issues Persist:** See [Configuration Issues](#9.2) for service-specific problems.

Sources: [docs/en/getting-started/installation.md:83-99](), [docs/en/getting-started/quick-start.md:1-25]()

---

## Common Error Reference

### Quick Error Lookup Table

| Error Message | Installation Method | Root Cause | Section |
|---------------|-------------------|------------|---------|
| `config.yaml is a directory` | Docker | Mount issue | [Config File Mounting](#config-file-mounting-problems) |
| `Python not found` | Windows Package | Incomplete extraction | [Python Not Found](#python-not-found-error) |
| `ModuleNotFoundError: streamlit` | Windows Package | site-packages disabled | [Module Not Found](#module-not-found-errors) |
| `ffmpeg command not found` | Windows Package | FFmpeg not in PATH | [FFmpeg Not Found](#ffmpeg-not-found) |
| `Failed to download distributions` | Docker | Network/mirror issue | [Mirror and Network Issues](#mirror-and-network-issues) |
| `uv.lock is out of sync` | Source | Stale lock file | [uv sync Failures](#uv-sync-failures) |
| `No suitable Python 3.11+ found` | Windows Build | Cross-platform build | [Cross-Platform Build](#cross-platform-build-failures) |
| `CERTIFICATE_VERIFY_FAILED` | Any | SSL/network issue | [Download Failures](#download-failures-during-build) |
| `PermissionError: /app/output` | Docker | Volume permissions | [Volume Permission Issues](#volume-permission-issues) |
| `chromium-browser not found` | Source | Missing system package | [Missing System Libraries](#missing-system-libraries) |
| `Could not find a Chrome executable...` | Any | Chromium not installed or path incorrect | [docs/FAQ.md:47-51]() |

Sources: [docs/FAQ.md:47-51]()

---

## Getting Additional Help

If issues persist after following this guide:

1. **Check logs for detailed error messages:**
   - Docker: `docker-compose logs -f`
   - Windows: Check terminal output from `start.bat`
   - Source: Check terminal output

2. **Collect system information:**
   - OS version: `uname -a` (Linux/Mac) or `ver` (Windows)
   - Python version: `python --version`
   - Docker version: `docker --version`
   - Disk space: `df -h` (Linux/Mac) or `dir` (Windows)

3. **Report issue on GitHub:**
   - [GitHub Issues](https://github.com/AIDC-AI/Pixelle-Video/issues)
   - Include: Error message, system info, steps to reproduce

4. **Related troubleshooting pages:**
   - [Configuration Issues](#9.2) - For service configuration problems
   - [Video Generation Issues](#9.3) - For errors during video creation
   - [Performance Optimization](#9.4) - For slow builds or startup

Sources: [docs/en/index.md:88-93](), [docs/zh/index.md:88-93]()

---

# Page: Configuration Issues

# Configuration Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.yaml](config.example.yaml)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/zh/troubleshooting.md](docs/zh/troubleshooting.md)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



## Purpose and Scope

This page provides troubleshooting guidance for configuration-related problems in Pixelle-Video. It covers issues with the configuration file itself, LLM API connections, ComfyUI integration, and environment variable overrides. For initial configuration setup, see [Configuration Basics](#2.3). For complete configuration reference, see [Configuration Schema](#8.1). For ComfyUI workflow-specific issues, see [Video Generation Issues](#9.3).

Sources: [config.example.yaml:1-66](), [README.md:226-268]()

---

## Configuration Loading Architecture

```mermaid
flowchart TB
    Start["Application Start"] --> EnvCheck["Check PIXELLE_VIDEO_ROOT<br/>environment variable"]
    EnvCheck -->|Set| UseEnv["Use as root directory"]
    EnvCheck -->|Not Set| UseCwd["Use current directory"]
    
    UseEnv --> LoadYaml["Load config.yaml from root"]
    UseCwd --> LoadYaml
    
    LoadYaml -->|File Not Found| CheckExample["Check config.example.yaml"]
    LoadYaml -->|Found| ParseYaml["Parse YAML syntax"]
    
    CheckExample -->|Found| Error1["❌ Error: Copy config.example.yaml<br/>to config.yaml"]
    CheckExample -->|Not Found| Error2["❌ Error: No config file found"]
    
    ParseYaml -->|Invalid YAML| Error3["❌ YAML Syntax Error"]
    ParseYaml -->|Valid| ApplyEnv["Apply environment variable<br/>overrides"]
    
    ApplyEnv --> ValidateConfig["Validate configuration<br/>structure"]
    
    ValidateConfig -->|Missing Required| Error4["❌ Missing required fields"]
    ValidateConfig -->|Invalid Values| Error5["❌ Invalid configuration values"]
    ValidateConfig -->|Valid| InitCore["Initialize PixelleVideoCore"]
    
    InitCore --> LazyInit["Lazy-initialize ComfyKit<br/>on first use"]
    LazyInit --> Ready["✅ Ready"]
    
    Error1 --> End["Exit or Prompt User"]
    Error2 --> End
    Error3 --> End
    Error4 --> End
    Error5 --> End
```

Sources: [config.example.yaml:1-4](), [README.md:226-232]()

---

## Configuration File Problems

### File Not Found Errors

| Error Message | Cause | Solution |
|--------------|-------|----------|
| "config.yaml not found" | No `config.yaml` in root directory | Copy `config.example.yaml` to `config.yaml` |
| "PIXELLE_VIDEO_ROOT not set" | Running from wrong directory in Windows portable | Ensure `start.bat` sets this variable correctly |
| "Permission denied: config.yaml" | File permissions issue | Run `chmod 644 config.yaml` (Linux/Mac) |

**Common Scenario:** After cloning the repository, users forget to create `config.yaml`:

```bash
# Correct setup
cp config.example.yaml config.yaml
# Edit config.yaml with your API keys
```

Sources: [config.example.yaml:1-3](), [README.md:210-232]()

### YAML Syntax Errors

```mermaid
graph TB
    YamlFile["config.yaml file"] --> Parser["YAML Parser"]
    
    Parser -->|"Indentation error"| Indent["❌ Inconsistent spaces/tabs"]
    Parser -->|"Quote mismatch"| Quote["❌ Unmatched quotes in strings"]
    Parser -->|"Colon spacing"| Colon["❌ No space after colon"]
    Parser -->|"Comment error"| Comment["❌ # inside unquoted string"]
    Parser -->|"Valid"| Success["✅ Config loaded"]
    
    Indent --> Fix1["Use consistent 2-space indentation"]
    Quote --> Fix2["Wrap all strings with quotes"]
    Colon --> Fix3["Add space: 'key: value'"]
    Comment --> Fix4["Quote strings containing #"]
```

**Common YAML Mistakes:**

```yaml
# ❌ WRONG - No space after colon
api_key:abc123

# ✅ CORRECT
api_key: "abc123"

# ❌ WRONG - Mixed indentation
llm:
  api_key: "key"
    base_url: "url"  # Extra spaces

# ✅ CORRECT
llm:
  api_key: "key"
  base_url: "url"

# ❌ WRONG - Unquoted string with special chars
prompt_prefix: Text with # comment

# ✅ CORRECT
prompt_prefix: "Text with # comment"
```

Sources: [config.example.yaml:1-66]()

### Missing Required Fields

| Field | Location | Required For | Default Fallback |
|-------|----------|--------------|------------------|
| `llm.api_key` | `config.yaml:10` | Script generation | None - must be set |
| `llm.base_url` | `config.yaml:11` | LLM API calls | None - must be set |
| `llm.model` | `config.yaml:12` | Model selection | None - must be set |
| `comfyui.comfyui_url` | `config.yaml:23` | Selfhost workflows only | `http://127.0.0.1:8188` |
| `comfyui.runninghub_api_key` | `config.yaml:25` | RunningHub workflows only | Empty string |

Sources: [config.example.yaml:9-25]()

---

## LLM Configuration Issues

### Configuration Structure

```mermaid
graph LR
    Config["config.yaml"] --> LLMConfig_Pydantic["LLMConfig (Pydantic Model)"]
    LLMConfig_Pydantic --"maps to"--> LLM_YAML["llm:<br/>- api_key<br/>- base_url<br/>- model"]
    
    LLM_YAML --> Providers["Supported Providers"]
    
    Providers --> Qwen["Qwen Max<br/>dashscope.aliyuncs.com"]
    Providers --> OpenAI["OpenAI<br/>api.openai.com"]
    Providers --> DeepSeek["DeepSeek<br/>api.deepseek.com"]
    Providers --> Ollama["Ollama (Local)<br/>localhost:11434"]
    
    LLM_YAML --> Usage["Used in"]
    Usage --> ScriptGen["Script Generation"]
    Usage --> TitleGen["Title Generation"]
    Usage --> PromptGen["Image/Video Prompt Generation"]

    style LLMConfig_Pydantic fill:#add8e6,stroke:#333,stroke-width:2px
```

The LLM configuration is defined by the `LLMConfig` Pydantic model [pixelle_video/config/schema.py:22-27]() and managed by `ConfigManager.get_llm_config()` and `ConfigManager.set_llm_config()` [pixelle_video/config/manager.py:109-126]().

Sources: [config.example.yaml:9-18](), [pixelle_video/config/schema.py:22-27](), [pixelle_video/config/manager.py:109-126]()

### Invalid API Key Errors

| Symptom | Cause | Diagnosis | Solution |
|---------|-------|-----------|----------|
| "401 Unauthorized" | Wrong or missing API key | Check key format and validity | Regenerate key from provider dashboard |
| "403 Forbidden" | API key lacks permissions | Check account status | Upgrade account or enable required features |
| "Invalid API key format" | Incorrect key structure | Compare with example | Ensure no extra spaces/quotes |
| Script generation fails silently | Empty `api_key` field | Check config file | Add valid API key |

**Testing API Key:**

```bash
# Test Qwen API key
curl -X POST "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen-max","messages":[{"role":"user","content":"Hi"}]}'

# Test OpenAI API key
curl -X POST "https://api.openai.com/v1/chat/completions" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-4o","messages":[{"role":"user","content":"Hi"}]}'
```

Sources: [config.example.yaml:14-17](), [README.md:246-257](), [docs/FAQ.md:41-46]()

### Base URL Configuration Issues

**Common Base URL Problems:**

```mermaid
graph TB
    BaseURL["llm.base_url configuration"] --> Check1{"Includes /v1?"}
    
    Check1 -->|No| Add["/v1 typically required"]
    Check1 -->|Yes| Check2{"Protocol specified?"}
    
    Check2 -->|No| AddProto["Add http:// or https://"]
    Check2 -->|Yes| Check3{"Trailing slash?"}
    
    Check3 -->|Yes| Remove["Remove trailing slash"]
    Check3 -->|No| Valid["✅ Likely correct"]
    
    Add --> Example1["qwen-max:<br/>https://dashscope.aliyuncs.com/compatible-mode/v1"]
    AddProto --> Example2["openai:<br/>https://api.openai.com/v1"]
    Remove --> Example3["deepseek:<br/>https://api.deepseek.com (no /v1 for DS)"]
```

**Correct Base URLs by Provider:**

| Provider | Correct base_url | Common Mistake |
|----------|------------------|----------------|
| Qwen Max | `https://dashscope.aliyuncs.com/compatible-mode/v1` | Missing `/compatible-mode` |
| OpenAI | `https://api.openai.com/v1` | Missing `/v1` |
| DeepSeek | `https://api.deepseek.com` | Adding `/v1` (not needed) |
| Ollama (local) | `http://localhost:11434/v1` | Using `https` for local |

Sources: [config.example.yaml:14-18](), [README.md:246-257](), [docs/FAQ.md:41-46]()

### Model Name Issues

**Model Configuration:**

```yaml
# ❌ WRONG - Model doesn't match provider
llm:
  base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
  model: "gpt-4o"  # This is an OpenAI model!

# ✅ CORRECT
llm:
  base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
  model: "qwen-max"
```

**Model Name Reference:**

| Provider | Valid Models | Case Sensitive? |
|----------|-------------|-----------------|
| Qwen | `qwen-max`, `qwen-plus`, `qwen-turbo` | Yes |
| OpenAI | `gpt-4o`, `gpt-4o-mini`, `gpt-3.5-turbo` | Yes |
| DeepSeek | `deepseek-chat`, `deepseek-coder` | Yes |
| Ollama | Any locally installed model (e.g., `llama3.2`) | Yes |

Sources: [config.example.yaml:14-18](), [docs/FAQ.md:41-46]()

### API Rate Limiting and Quota Issues

**Symptoms:**
- "429 Too Many Requests" errors
- Intermittent failures during video generation
- Slower response times

**Diagnosis Table:**

| Error Code | Meaning | Temporary? | Solution |
|------------|---------|------------|----------|
| 429 | Rate limit exceeded | Yes | Wait and retry; implement exponential backoff |
| 402 | Payment required | No | Add credits to account |
| 403 | Quota exceeded | No | Upgrade plan or wait for quota reset |
| 503 | Service unavailable | Yes | Provider outage; wait or switch provider |

**Solutions:**
1. **Reduce request frequency:** Use static templates when possible (no AI image generation)
2. **Switch to cheaper model:** Use `qwen-turbo` instead of `qwen-max`
3. **Use local Ollama:** No API costs, but requires local GPU

Sources: [README.md:369-376]()

---

## ComfyUI Connection Issues

### ComfyUI URL Configuration

```mermaid
flowchart TB
    ConfigURL["comfyui.comfyui_url in config.yaml"] --> CheckLocal{"Running locally?"}
    
    CheckLocal -->|Yes| LocalSetup["Set to http://127.0.0.1:8188"]
    CheckLocal -->|No| RemoteSetup["Set to ComfyUI server URL"]
    
    LocalSetup --> CheckDocker{"In Docker?"}
    RemoteSetup --> TestConnection["Test with curl"]
    
    CheckDocker -->|No| UseLocalhost["Use http://127.0.0.1:8188"]
    CheckDocker -->|Yes| CheckOS{"Host OS?"}
    
    CheckOS -->|Mac/Win| UseHost["Use http://host.docker.internal:8188"]
    CheckOS -->|Linux| UseIP["Use http://172.17.0.1:8188<br/>or host machine IP"]
    
    UseLocalhost --> Verify["Verify ComfyUI is running"]
    UseHost --> Verify
    UseIP --> Verify
    TestConnection --> Verify
    
    Verify -->|Success| Ready["✅ Connection OK"]
    Verify -->|Fail| Troubleshoot["See troubleshooting below"]
```

The ComfyUI configuration is defined by the `ComfyUIConfig` Pydantic model [pixelle_video/config/schema.py:71-81]() and managed by `ConfigManager.get_comfyui_config()` and `ConfigManager.set_comfyui_config()` [pixelle_video/config/manager.py:128-172]().

Sources: [config.example.yaml:23-24](), [pixelle_video/config/schema.py:71-81](), [pixelle_video/config/manager.py:128-172]()

### Docker Networking Issues

**Problem:** Pixelle-Video running in Docker cannot reach ComfyUI on host machine.

**Solution by Platform:**

| Platform | Correct comfyui_url | Why |
|----------|---------------------|-----|
| Mac | `http://host.docker.internal:8188` | Docker Desktop provides special hostname |
| Windows | `http://host.docker.internal:8188` | Docker Desktop provides special hostname |
| Linux | `http://172.17.0.1:8188` or `http://192.168.x.x:8188` | Must use host IP (no `host.docker.internal`) |

**Finding Host IP on Linux:**

```bash
# Get Docker bridge IP
ip addr show docker0 | grep inet | awk '{print $2}' | cut -d/ -f1

# Or get host machine IP
hostname -I | awk '{print $1}'
```

**Testing from inside Docker container:**

```bash
# Enter running container
docker exec -it pixelle-video-web bash

# Test connection
curl http://host.docker.internal:8188/system_stats
# or
curl http://172.17.0.1:8188/system_stats
```

Sources: [config.example.yaml:24]()

### ComfyUI Not Running

**Diagnostic Steps:**

```mermaid
graph TD
    Start["Cannot connect to ComfyUI"] --> Check1["Check if ComfyUI process is running"]
    
    Check1 -->|Not Running| Start1["Start ComfyUI:<br/>python main.py --listen 0.0.0.0"]
    Check1 -->|Running| Check2["Check port 8188 is open"]
    
    Check2 -->|Closed| Firewall["Check firewall settings"]
    Check2 -->|Open| Check3["Test with curl:<br/>curl http://localhost:8188"]
    
    Check3 -->|Timeout| Network["Network configuration issue"]
    Check3 -->|Connection Refused| Port["Wrong port or ComfyUI<br/>not listening on 0.0.0.0"]
    Check3 -->|Success| ConfigError["Check Pixelle-Video config.yaml"]
    
    Start1 --> Verify["Verify with browser:<br/>http://localhost:8188"]
    Firewall --> Allow["Allow port 8188"]
    Network --> CheckIP["Verify IP address"]
    Port --> Relaunch["Relaunch with --listen 0.0.0.0"]
```

**Verification Commands:**

```bash
# Check if ComfyUI is running (Linux/Mac)
ps aux | grep comfy
lsof -i :8188

# Check if port is accessible
curl http://127.0.0.1:8188/system_stats

# Start ComfyUI with proper network binding
cd /path/to/ComfyUI
python main.py --listen 0.0.0.0 --port 8188
```

**Expected Response:**
```json
{
  "system": {
    "os": "linux",
    "ram_total": 16000000000,
    ...
  }
}
```

Sources: [config.example.yaml:23](), [README.md:259-266](), [docs/zh/troubleshooting.md:21-34]()

### Workflow Not Found Errors

**Error:** "Workflow not found: selfhost/image_flux.json"

**Cause:** Workflow file doesn't exist in the expected location.

**Workflow Resolution Logic:**

```mermaid
graph LR
    Request["Workflow requested:<br/>selfhost/image_flux.json"] --> Scanner["WorkflowScanner"]
    
    Scanner --> CheckPrefix{"Prefix?"}
    
    CheckPrefix -->|selfhost/| SelfHost["Look in workflows/selfhost/"]
    CheckPrefix -->|runninghub/| RunningHub["Look in workflows/runninghub/"]
    CheckPrefix -->|None| Default["Look in workflows/ root"]
    
    SelfHost --> FindFile["Find image_flux.json"]
    RunningHub --> FindFile
    Default --> FindFile
    
    FindFile -->|Found| LoadJSON["Load and parse JSON"]
    FindFile -->|Not Found| Error["❌ Workflow not found"]
    
    LoadJSON -->|Valid| Return["Return workflow config"]
    LoadJSON -->|Invalid JSON| JSONError["❌ JSON parse error"]
```

**Check Workflow Files:**

```bash
# List available workflows
ls -la workflows/selfhost/
ls -la workflows/runninghub/

# Verify JSON syntax
python -m json.tool workflows/selfhost/image_flux.json

# Check file permissions
ls -l workflows/selfhost/image_flux.json
```

**Common Mistakes:**

| Configuration | Wrong | Correct |
|---------------|-------|---------|
| Image workflow | `image_flux.json` | `selfhost/image_flux.json` or `runninghub/image_flux.json` |
| TTS workflow | `tts_edge` | `selfhost/tts_edge.json` |
| Video workflow | `workflows/selfhost/video_wan2.1_fusionx.json` | `selfhost/video_wan2.1_fusionx.json` |

Sources: [config.example.yaml:29-49](), [docs/FAQ.md:1-19]()

---

## RunningHub Integration Issues

### API Key Problems

```mermaid
graph TB
    Config["runninghub_api_key<br/>in config.yaml"] --> CheckEmpty{"Key is empty?"}
    
    CheckEmpty -->|Yes| UseCase{"Need RunningHub?"}
    CheckEmpty -->|No| Validate["Validate key format"]
    
    UseCase -->|Yes| GetKey["Get API key from<br/>cloud.runninghub.ai"]
    UseCase -->|No| UseSelfHost["Use selfhost/ workflows instead"]
    
    Validate -->|Invalid Format| KeyError["❌ API key must be<br/>alphanumeric string"]
    Validate -->|Valid| TestAPI["Test with RunningHub API"]
    
    TestAPI -->|401| InvalidKey["❌ Invalid API key"]
    TestAPI -->|403| NoQuota["❌ No quota/credits"]
    TestAPI -->|200| Success["✅ API key valid"]
    
    GetKey --> AddToConfig["Add to config.yaml:<br/>runninghub_api_key: 'YOUR_KEY'"]
```

**Testing RunningHub API Key:**

```bash
# Test API connectivity (replace YOUR_KEY)
curl -X POST "https://cloud.runninghub.ai/api/v1/workflow/execute" \
  -H "Authorization: Bearer YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workflow":"test"}'

# Expected error (workflow doesn't exist) but key is validated:
# {"error": "Workflow not found"}

# Wrong key returns:
# {"error": "Unauthorized"}
```

Sources: [config.example.yaml:25]()

### Workflow Prefix Mismatch

**Problem:** Using `runninghub/` workflow path without setting API key.

```yaml
# ❌ WRONG - Using RunningHub workflow without API key
comfyui:
  comfyui_url: http://127.0.0.1:8188
  runninghub_api_key: ""  # Empty!
  image:
    default_workflow: runninghub/image_flux.json  # Will fail

# ✅ CORRECT - Either provide key
comfyui:
  runninghub_api_key: "rh_abc123..."
  image:
    default_workflow: runninghub/image_flux.json

# ✅ OR use selfhost
comfyui:
  comfyui_url: http://127.0.0.1:8188
  image:
    default_workflow: selfhost/image_flux.json
```

**Workflow Routing Decision Tree:**

| Workflow Path | Requires | Executes On | Cost |
|---------------|----------|-------------|------|
| `selfhost/image_flux.json` | Local ComfyUI running | Local machine | Free (uses local GPU) |
| `runninghub/image_flux.json` | RunningHub API key | RunningHub cloud | Paid (per-generation) |

Sources: [config.example.yaml:23-25,34-35,44-45]()

---

## Environment Variable Overrides

### Override Precedence

```mermaid
flowchart LR
    Priority1["1. Environment Variables<br/>(Highest Priority)"] --> Priority2["2. config.yaml"] --> Priority3["3. Default Values<br/>(Lowest Priority)"]
    
    Priority1 -.->|Override| ConfigValue["Final Configuration Value"]
    Priority2 -.->|Override| ConfigValue
    Priority3 -.->|Fallback| ConfigValue
```

**Supported Environment Variables:**

| Environment Variable | Overrides | Example |
|---------------------|-----------|---------|
| `COMFYUI_BASE_URL` | `comfyui.comfyui_url` | `export COMFYUI_BASE_URL=http://192.168.1.100:8188` |
| `RUNNINGHUB_API_KEY` | `comfyui.runninghub_api_key` | `export RUNNINGHUB_API_KEY=rh_abc123` |
| `PIXELLE_VIDEO_ROOT` | Root directory for config.yaml lookup | `export PIXELLE_VIDEO_ROOT=/opt/pixelle-video` |

Sources: [config.example.yaml:23-25]()

### Common Override Issues

**Problem 1: Environment variable not being applied**

```bash
# ❌ WRONG - Variable only set in current shell, not inherited
COMFYUI_BASE_URL=http://192.168.1.100:8188
python api/app.py

# ✅ CORRECT - Export variable
export COMFYUI_BASE_URL=http://192.168.1.100:8188
python api/app.py
```

**Problem 2: Docker environment variables**

```yaml
# docker-compose.yml
services:
  api:
    environment:
      # ✅ CORRECT - Environment variable will override config.yaml
      - COMFYUI_BASE_URL=http://host.docker.internal:8188
      - RUNNINGHUB_API_KEY=rh_abc123
```

**Verification:**

```bash
# Check if environment variables are set
echo $COMFYUI_BASE_URL
echo $RUNNINGHUB_API_KEY

# Run Python script to test override
python -c "import os; print(os.getenv('COMFYUI_BASE_URL'))"
```

Sources: [config.example.yaml:24]()

---

## Configuration Hot-Reload Issues

### Hot-Reload Behavior

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Streamlit Web UI"
    participant ConfigManager as "ConfigManager (Singleton)"
    participant ConfigFile as "config.yaml"
    participant PixelleVideoConfig_Pydantic as "PixelleVideoConfig (Pydantic)"
    
    User->>WebUI: Modify settings in UI
    WebUI->>ConfigManager: update(new_settings)
    ConfigManager->>PixelleVideoConfig_Pydantic: Update Pydantic model
    ConfigManager->>ConfigFile: save()
    
    User->>WebUI: Trigger action (e.g., Generate Video)
    WebUI->>ConfigManager: Access config (e.g., config_manager.config.llm.api_key)
    Note over ConfigManager: Uses in-memory Pydantic model
    
    User->>ConfigFile: Manually edit config.yaml
    Note over ConfigManager: ConfigManager does not auto-detect external file changes
    
    User->>WebUI: Restart Web UI (or trigger full reload)
    WebUI->>ConfigManager: __init__() or reload()
    ConfigManager->>ConfigFile: _load()
    ConfigFile-->>ConfigManager: Read latest config.yaml
    ConfigManager->>PixelleVideoConfig_Pydantic: Re-instantiate Pydantic model
```

The `ConfigManager` [pixelle_video/config/manager.py:33-36]() is a singleton that loads the configuration from `config.yaml` into a `PixelleVideoConfig` Pydantic model [pixelle_video/config/schema.py:91-96]() upon initialization [pixelle_video/config/manager.py:47-50](). When the Web UI updates settings, it calls `ConfigManager.update()` [pixelle_video/config/manager.py:80-99]() which modifies the in-memory Pydantic model and then `ConfigManager.save()` [pixelle_video/config/manager.py:76-78]() writes it back to `config.yaml`. Manual changes to `config.yaml` are not automatically detected by the running application; a restart or explicit `ConfigManager.reload()` [pixelle_video/config/manager.py:71-73]() is required.

**Hot-Reload Support by Interface:**

| Interface | Hot-Reload Support | Behavior |
|-----------|-------------------|----------|
| Web UI (Streamlit) | ✅ Yes (via UI save) | Updates in-memory config and saves to file. Manual file changes require UI restart. |
| REST API (FastAPI) | ⚠️ Partial | Requires app restart for most changes to take effect. |
| CLI | ❌ No | Reads config once at startup. |

Sources: [pixelle_video/config/manager.py:33-36](), [pixelle_video/config/manager.py:47-50](), [pixelle_video/config/manager.py:71-73](), [pixelle_video/config/manager.py:76-78](), [pixelle_video/config/manager.py:80-99](), [pixelle_video/config/schema.py:91-96]()

### Cache Issues

**Problem:** Changes to `config.yaml` not taking effect in Web UI.

**Diagnosis:**

```mermaid
graph TD
    Issue["Config changes not applied"] --> Check1{"Modified config.yaml<br/>while app running?"}
    
    Check1 -->|Yes| Check2{"Used 'Save Configuration'<br/>in Web UI?"}
    Check1 -->|No| Manual["Manually edited file?"]
    
    Check2 -->|Yes| Should["Should work<br/>Check for errors"]
    Check2 -->|No| Reload["Click 'Save Configuration'<br/>to trigger reload"]
    
    Manual --> Restart["Restart Web UI:<br/>uv run streamlit run web/app.py"]
    
    Should --> CheckLogs["Check console logs<br/>for configuration errors"]
```

**Solutions:**

1. **Web UI:** Use the built-in configuration panel and click "Save Configuration"
2. **REST API:** Restart the server after editing `config.yaml`
   ```bash
   # Stop API (Ctrl+C)
   # Then restart
   uv run python api/app.py
   ```
3. **CLI:** No hot-reload; restart command
4. **Docker:** Restart containers
   ```bash
   docker-compose restart
   ```

Sources: Inferred from architecture showing Streamlit session state with hot-reload detection

---

## Validation and Testing

### Configuration Testing Workflow

```mermaid
flowchart TB
    Start["Configuration Ready"] --> TestLLM["Test LLM Connection"]
    
    TestLLM --> LLMTest["Generate test script:<br/>Input topic, check output"]
    LLMTest -->|Success| TestComfy["Test ComfyUI Connection"]
    LLMTest -->|Fail| FixLLM["Fix LLM config"]
    
    TestComfy --> ComfyTest["Check /system_stats endpoint"]
    ComfyTest -->|Success| TestWorkflow["Test Workflow Resolution"]
    ComfyTest -->|Fail| FixComfy["Fix ComfyUI URL/status"]
    
    TestWorkflow --> WorkflowTest["Scan available workflows"]
    WorkflowTest -->|Success| TestTTS["Test TTS Generation"]
    WorkflowTest -->|Fail| FixWorkflow["Fix workflow paths"]
    
    TestTTS --> TTSTest["Generate test audio"]
    TTSTest -->|Success| TestTemplate["Test Template Loading"]
    TTSTest -->|Fail| FixTTS["Fix TTS workflow"]
    
    TestTemplate --> TemplateTest["Preview template"]
    TemplateTest -->|Success| Ready["✅ Configuration Valid"]
    TemplateTest -->|Fail| FixTemplate["Fix template path"]
    
    FixLLM --> TestLLM
    FixComfy --> TestComfy
    FixWorkflow --> TestWorkflow
    FixTTS --> TestTTS
    FixTemplate --> TestTemplate
```

Sources: [pixelle_video/config/manager.py:105-107]()

### Using REST API Test Endpoints

**Test LLM Configuration:**

```bash
# Test script generation
curl -X POST http://localhost:8000/llm/generate-scripts \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Test configuration",
    "num_scripts": 1,
    "language": "en"
  }'

# Expected response:
# {"scripts": ["Test script content..."]}

# Error responses indicate configuration issues:
# 401: Invalid API key
# 500: Wrong base_url or network error
```

**Test ComfyUI Connection:**

```bash
# Check if ComfyUI is reachable
curl http://localhost:8188/system_stats

# Via Pixelle-Video API
curl http://localhost:8000/resources/comfyui-status

# Expected response:
# {"status": "online", "version": "..."}
```

**Test Workflow Availability:**

```bash
# List available workflows
curl http://localhost:8000/resources/workflows

# Expected response:
# {
#   "tts": ["selfhost/tts_edge.json", ...],
#   "image": ["selfhost/image_flux.json", "runninghub/image_flux.json", ...],
#   "video": [...]
# }
```

Sources: Inferred from architecture showing REST API routers for these services

### Web UI Configuration Test Panel

**Using the Web UI to test configuration:**

1. **Navigate to "⚙️ System Configuration"** section
2. **LLM Section:**
   - Fill in API key, base URL, model
   - Click **"Test Connection"** button. This calls `llm_util.test_llm_connection()` [web/components/settings.py:160-169]() which attempts to fetch available models [pixelle_video/utils/llm_util.py:88-89]().
   - Should see: ✅ "Connection successful"
3. **Image Section:**
   - For local: Enter ComfyUI URL, click **"Test Connection"**
   - For cloud: Enter RunningHub API key
   - Should see: ✅ "ComfyUI online" or "RunningHub key valid"
4. **TTS Section:**
   - Select workflow from dropdown
   - Enter test text
   - Click **"Preview Voice"**
   - Audio player should appear
5. **Template Section:**
   - Select template
   - Click **"Preview Template"**
   - Rendered frame should display

Sources: [README.md:226-268,299-337](), [web/components/settings.py:160-169](), [pixelle_video/utils/llm_util.py:88-89]()

---

## Common Configuration Patterns and Solutions

### Development vs Production Configurations

| Aspect | Development | Production |
|--------|-------------|------------|
| LLM | Ollama (local, free) | Qwen/OpenAI (cloud, paid) |
| ComfyUI | Local (`http://127.0.0.1:8188`) | RunningHub cloud |
| Image workflows | `selfhost/image_flux.json` | `runninghub/image_flux.json` |
| Video workflows | `selfhost/video_wan2.1_fusionx.json` | `runninghub/video_wan2.1_fusionx.json` |
| Config location | Project root | Mounted volume (Docker) |

Sources: [README.md:369-376]()

### Multiple Environment Configuration Strategy

**Use environment-specific config files:**

```bash
# Development
cp config.dev.yaml config.yaml

# Production
cp config.prod.yaml config.yaml
```

**Or use environment variables to override:**

```bash
# .env.development
export COMFYUI_BASE_URL=http://127.0.0.1:8188
export RUNNINGHUB_API_KEY=""

# .env.production
export COMFYUI_BASE_URL=https://comfyui.example.com
export RUNNINGHUB_API_KEY=rh_prod_key_xyz
```

Sources: [config.example.yaml:1-66]()

### Minimal Working Configuration

**Absolute minimum to start generating videos:**

```yaml
project_name: Pixelle-Video

# Only LLM is strictly required for topic-to-script
llm:
  api_key: "YOUR_QWEN_API_KEY"
  base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
  model: "qwen-max"

# ComfyUI optional if using static templates
comfyui:
  tts:
    inference_mode: "local" # Use local Edge TTS
    # default_workflow: selfhost/tts_edge.json  # Edge TTS is free, no ComfyUI needed
  image:
    default_workflow: runninghub/image_flux.json  # Use cloud (requires key)
  runninghub_api_key: "YOUR_RUNNINGHUB_KEY"

# Use static template to avoid needing image generation
template:
  default_template: "1080x1920/static_simple.html"
```

**This configuration:**
- ✅ Generates scripts with Qwen
- ✅ Generates audio with Edge TTS (free, no setup)
- ✅ Uses static template (no image generation needed)
- ✅ Can generate complete videos with minimal cost

Sources: [config.example.yaml:9-65](), [README.md:369-376](), [pixelle_video/config/schema.py:42-43]()

---

## Troubleshooting Checklist

### Pre-Flight Configuration Checklist

- [ ] `config.yaml` exists in project root
- [ ] YAML syntax is valid (no parsing errors)
- [ ] `llm.api_key` is set and valid
- [ ] `llm.base_url` matches the provider
- [ ] `llm.model` is a valid model name for the provider
- [ ] If using selfhost workflows: ComfyUI is running on `comfyui_url`
- [ ] If using runninghub workflows: `runninghub_api_key` is set
- [ ] Workflow paths use correct prefix (`selfhost/` or `runninghub/`)
- [ ] Template path exists in `templates/` directory
- [ ] All workflow JSON files are valid JSON
- [ ] Firewall allows connections to external APIs
- [ ] Docker networking configured correctly (if applicable)

### Quick Diagnostic Commands

```bash
# 1. Verify config file exists and is readable
cat config.yaml | head -n 20

# 2. Test YAML syntax
python -c "import yaml; yaml.safe_load(open('config.yaml'))"

# 3. Test LLM API connectivity
curl -X POST "$LLM_BASE_URL/chat/completions" \
  -H "Authorization: Bearer $LLM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"'$LLM_MODEL'","messages":[{"role":"user","content":"test"}]}'

# 4. Test ComfyUI connectivity
curl http://127.0.0.1:8188/system_stats

# 5. List available workflows
ls -R workflows/

# 6. Check environment variables
env | grep -E '(COMFYUI|RUNNINGHUB|PIXELLE)'
```

Sources: [config.example.yaml:1-66]()

---

## Related Troubleshooting Pages

- **[Installation Issues](#9.1)** - Dependency installation, FFmpeg, Python environment
- **[Video Generation Issues](#9.3)** - Pipeline failures, template errors, media generation
- **[Performance Optimization](#9.4)** - Speed improvements, cost reduction

For detailed configuration reference, see **[Configuration Schema](#8.1)**.

For initial setup guidance, see **[Configuration Basics](#2.3)**.

Sources: Table of contents structure

---

# Page: Video Generation Issues

# Video Generation Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/FAQ_CN.md](docs/FAQ_CN.md)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)

</details>



This page addresses common problems encountered during video generation, their root causes, and solutions. Video generation involves multiple integrated components (LLM, TTS, ComfyUI, FFmpeg, Chromium), each of which can fail independently. Understanding the generation pipeline and common failure modes enables effective troubleshooting.

For installation-related problems, see [Installation Issues](#9.1). For configuration problems (LLM, ComfyUI setup), see [Configuration Issues](#9.2). For system performance tuning, see [Performance Optimization](#9.4).

---

## Video Generation Pipeline Overview

Understanding where failures occur requires mapping the generation process. The pipeline consists of four major phases, each with distinct failure modes.

**Diagram: Video Generation Pipeline with Failure Points**

```mermaid
flowchart TD
    Start["User Request"] --> Phase1["Phase 1:<br/>Content Generation"]
    
    Phase1 --> Title["LLM: Generate Title"]
    Title --> Narrations["LLM: Generate/Split Narrations"]
    Narrations --> CheckTemplate{"Template Type?"}
    
    CheckTemplate -->|"static_*.html"| SkipPrompts["Skip Media Prompts<br/>(No LLM calls)"]
    CheckTemplate -->|"image_*.html"| GenImagePrompts["LLM: Generate Image Prompts"]
    CheckTemplate -->|"video_*.html"| GenVideoPrompts["LLM: Generate Video Prompts"]
    
    SkipPrompts --> Phase2["Phase 2:<br/>Frame Processing Loop"]
    GenImagePrompts --> Phase2
    GenVideoPrompts --> Phase2
    
    Phase2 --> FrameLoop["For Each Frame"]
    
    FrameLoop --> Step1["Step 1: TTS Audio Generation"]
    Step1 --> Step2Check{"Media Required?"}
    Step2Check -->|Yes| Step2["Step 2: ComfyUI Media Generation"]
    Step2Check -->|No| Step3
    Step2 --> Step3["Step 3: HTML Frame Composition"]
    Step3 --> Step4["Step 4: FFmpeg Video Segment"]
    
    Step4 --> MoreFrames{"More Frames?"}
    MoreFrames -->|Yes| FrameLoop
    MoreFrames -->|No| Phase3["Phase 3:<br/>Video Assembly"]
    
    Phase3 --> Concat["FFmpeg: Concatenate Segments"]
    Concat --> BGMCheck{"BGM Requested?"}
    BGMCheck -->|Yes| AddBGM["FFmpeg: Add Background Music"]
    BGMCheck -->|No| Phase4
    AddBGM --> Phase4["Phase 4:<br/>Finalization"]
    
    Phase4 --> Output["Final Video Output"]
    
    %% Failure annotations
    Title -.->|"F1"| F1["LLM API Failure"]
    Narrations -.->|"F2"| F2["LLM Generation Error"]
    GenImagePrompts -.->|"F3"| F3["Image Prompt Generation Error"]
    GenVideoPrompts -.->|"F3"| F3
    
    Step1 -.->|"F4"| F4["TTS Service Failure"]
    Step2 -.->|"F5"| F5["ComfyUI Connection/Generation Error"]
    Step3 -.->|"F6"| F6["HTML Rendering Failure"]
    Step4 -.->|"F7"| F7["FFmpeg Segment Creation Error"]
    
    Concat -.->|"F8"| F8["Video Concatenation Failure"]
    AddBGM -.->|"F9"| F9["BGM Merge Error"]
    
    style Phase1 fill:#e3f2fd
    style Phase2 fill:#fff3e0
    style Phase3 fill:#f3e5f5
    style Phase4 fill:#e8f5e9
    
    style F1 fill:#ffebee
    style F2 fill:#ffebee
    style F3 fill:#ffebee
    style F4 fill:#ffebee
    style F5 fill:#ffebee
    style F6 fill:#ffebee
    style F7 fill:#ffebee
    style F8 fill:#ffebee
    style F9 fill:#ffebee
```

**Failure Points**:
- **F1-F3**: LLM-related failures (Phase 1)
- **F4-F7**: Frame processing failures (Phase 2)
- **F8-F9**: Video assembly failures (Phase 3)

Sources: [pixelle_video/pipelines/standard.py:174-517](), [pixelle_video/services/frame_processor.py:40-133]()

---

## Template-Related Issues

Template problems are detected early in the pipeline but cause cascading failures. The system uses template meta tags and naming conventions to determine generation behavior.

### Issue: Template Not Found

**Symptom**: `FileNotFoundError: Template not found: <path>`

**Cause**: Template path resolution fails. The system searches in:
1. Custom templates: `data/templates/`
2. Built-in templates: `templates/`

**Code Location**: [pixelle_video/services/frame_html.py:117-127]()

**Solution**:
```bash
# Check template exists
ls templates/1080x1920/default.html

# Or use custom template
mkdir -p data/templates/1080x1920
cp templates/1080x1920/default.html data/templates/1080x1920/custom.html
```

Ensure `frame_template` parameter uses correct path format: `"<size>/<filename>.html"`.

### Issue: Invalid Template Size in Path

**Symptom**: `ValueError: Invalid template size format` or unexpected video dimensions

**Cause**: Template path must include size like `1080x1920/template.html`. Parser extracts dimensions from path.

**Code Location**: [pixelle_video/utils/template_util.py]() (parse_template_size function)

**Expected Format**:
```
templates/1080x1920/default.html  ✓
templates/1920x1080/modern.html   ✓
templates/default.html            ✗ Missing size
templates/1080/default.html       ✗ Invalid format
```

**Solution**: Always use `<width>x<height>/<template>.html` path structure.

### Issue: Missing Media Size Meta Tags

**Symptom**: Warning: `No media size meta tags found in template, using fallback 1024x1024`

**Cause**: Template missing required meta tags for media generation:

```html
<meta name="template:media-width" content="1024">
<meta name="template:media-height" content="1024">
```

**Code Location**: [pixelle_video/services/frame_html.py:129-161]()

**Impact**: AI-generated images/videos may have wrong aspect ratio, causing scaling issues.

**Solution**: Add meta tags to template `<head>`:
```html
<!DOCTYPE html>
<html>
<head>
    <meta name="template:media-width" content="1024">
    <meta name="template:media-height" content="1024">
    <!-- Rest of template -->
</head>
```

### Issue: Template Variable Replacement Errors

**Symptom**: Variables like `{{title}}` appear literally in generated frames

**Cause**: Template syntax errors or missing variable values. The system uses regex-based replacement supporting DSL syntax: `{{param:type=default}}`

**Code Location**: [pixelle_video/services/frame_html.py:290-329]()

**Supported Patterns**:
| Pattern | Type | Default | Example |
|---------|------|---------|---------|
| `{{param}}` | text | empty string | `{{title}}` |
| `{{param=value}}` | text | `value` | `{{author=Unknown}}` |
| `{{param:number=42}}` | number | `42` | `{{font_size:number=16}}` |
| `{{param:color=#fff}}` | color | `#fff` | `{{bg_color:color=#000000}}` |
| `{{param:bool=true}}` | bool | `true` | `{{show_logo:bool=false}}` |

**Reserved Variables** (automatically populated):
- `{{title}}` - Video title
- `{{text}}` - Frame narration
- `{{image}}` - AI-generated image path
- `{{content_title}}`, `{{content_author}}`, `{{content_subtitle}}`, `{{content_genre}}` - Content metadata

**Solution**: Check template syntax matches supported patterns and ensure all custom variables are passed via `template_params`.

Sources: [pixelle_video/services/frame_html.py:181-243](), [pixelle_video/services/frame_html.py:290-329]()

---

## HTML Rendering Issues

HTML frame generation uses headless Chromium via `html2image`. Browser and system dependency issues are common, especially on Linux.

### Issue: Chrome/Chromium Not Found

**Symptom**: 
```
RuntimeError: HTML rendering failed: Chrome executable not found
```

**Cause**: No compatible browser installed or snap browser restrictions.

**Code Location**: [pixelle_video/services/frame_html.py:331-382]()

The system searches for browsers in order:
1. `/usr/bin/google-chrome`
2. `/usr/bin/google-chrome-stable`
3. `/usr/bin/chromium`
4. `/usr/bin/chromium-browser`
5. `/usr/local/bin/chrome`
6. `/usr/local/bin/chromium`

**Snap Browser Problem**: Snap-packaged browsers have AppArmor restrictions preventing file access.

**Solution**:

**Ubuntu/Debian**:
```bash
# Install non-snap Chrome
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo dpkg -i google-chrome-stable_current_amd64.deb
sudo apt-get install -f  # Fix dependencies

# Or install Chromium
sudo apt-get install -y chromium-browser
```

**CentOS/RHEL**:
```bash
sudo yum install -y chromium
```

**Docker**: Ensure Dockerfile includes:
```dockerfile
RUN apt-get update && apt-get install -y \
    chromium-browser \
    chromium-chromedriver
```

### Issue: Font Rendering Errors on Linux

**Symptom**: 
- Boxes/squares instead of text in generated frames
- Warning: `⚠️ fontconfig not found`
- Warning: `⚠️ No fonts detected by fontconfig`

**Cause**: Missing `fontconfig` package or font files. Required for text rendering.

**Code Location**: [pixelle_video/services/frame_html.py:81-115]()

**Solution**:

**Ubuntu/Debian**:
```bash
sudo apt-get install -y fontconfig fonts-liberation fonts-noto-cjk
fc-cache -fv  # Rebuild font cache
fc-list  # Verify fonts are detected
```

**CentOS/RHEL**:
```bash
sudo yum install -y fontconfig liberation-fonts google-noto-cjk-fonts
fc-cache -fv
```

**Verification**:
```bash
# Should list many fonts
fc-list | wc -l

# Check specific font families
fc-list : family | grep -i "liberation"
fc-list : family | grep -i "noto"
```

### Issue: Chromium Screenshot Height Cropping

**Symptom**: Bottom portion of generated frames is cut off

**Cause**: Known Chromium bug (Issue #405165895) crops screenshots at bottom edge.

**Code Location**: [pixelle_video/services/frame_html.py:56-61](), [pixelle_video/services/frame_html.py:411-427](), [pixelle_video/services/frame_html.py:516-526]()

**Workaround**: System automatically adds `CHROMIUM_HEIGHT_OFFSET = 87` pixels during rendering, then crops back to desired size.

**Process**:
```python
# 1. Render with extra height
size=(width, height + CHROMIUM_HEIGHT_OFFSET)

# 2. Crop back to original size
cropped_img = img.crop((0, 0, width, height))
```

**No user action required** - handled automatically. If frames still appear cropped, check system logs for rendering errors.

### Issue: Image Path Not Resolved

**Symptom**: Images don't appear in frames, blank image area

**Cause**: Local image paths must be converted to `file://` URLs for `html2image`.

**Code Location**: [pixelle_video/services/frame_html.py:452-466]()

**Path Conversion Logic**:
```python
# Relative path → absolute → file:// URL
if not image.startswith(('http://', 'https://', 'data:', 'file://')):
    image_path = Path(image)
    if not image_path.is_absolute():
        image_path = Path.cwd() / image
    image = image_path.as_uri()  # file:///absolute/path
```

**Solution**: Ensure image files exist and are accessible. Check logs for:
```
Image file not found: <path>
```

If images are remote URLs (`http://`, `https://`), verify network connectivity and URL validity.

Sources: [pixelle_video/services/frame_html.py:39-533]()

---

## Frame Processing Issues

Frame processing orchestrates TTS, media generation, composition, and segment creation. Failures in any step halt the frame.

**Diagram: Frame Processing Component Dependencies**

```mermaid
graph TB
    subgraph "FrameProcessor"
        FP["FrameProcessor.__call__()"]
    end
    
    subgraph "Step 1: Audio Generation"
        TTS["TTSService"]
        EdgeTTS["Edge-TTS<br/>(local mode)"]
        ComfyTTS["ComfyUI TTS<br/>(comfyui mode)"]
        
        TTS --> EdgeTTS
        TTS --> ComfyTTS
    end
    
    subgraph "Step 2: Media Generation (Conditional)"
        Media["MediaService"]
        ComfyLocal["Local ComfyUI<br/>localhost:8188"]
        RunningHub["RunningHub API"]
        
        Media --> ComfyLocal
        Media --> RunningHub
    end
    
    subgraph "Step 3: Frame Composition"
        HTML["HTMLFrameGenerator"]
        Jinja["Jinja2 Template Engine"]
        Chromium["Headless Chromium"]
        
        HTML --> Jinja
        Jinja --> Chromium
    end
    
    subgraph "Step 4: Video Segment"
        Video["VideoService"]
        FFmpeg1["FFmpeg create_video_from_image"]
        FFmpeg2["FFmpeg overlay_image_on_video"]
        FFmpeg3["FFmpeg merge_audio_video"]
        
        Video --> FFmpeg1
        Video --> FFmpeg2
        Video --> FFmpeg3
    end
    
    FP --> TTS
    FP --> Media
    FP --> HTML
    FP --> Video
    
    TTS -.->|"audio_path"| FP
    Media -.->|"image_path or video_path"| FP
    HTML -.->|"composed_image_path"| FP
    Video -.->|"video_segment_path"| FP
    
    style FP fill:#e3f2fd
    style TTS fill:#fff3e0
    style Media fill:#f3e5f5
    style HTML fill:#e8f5e9
    style Video fill:#fce4ec
```

Sources: [pixelle_video/services/frame_processor.py:40-133]()

### Issue: TTS Audio Generation Failure

**Symptom**:
```
Failed to generate audio: <error>
RuntimeError: TTS service unavailable
```

**Common Causes**:

| Mode | Cause | Solution |
|------|-------|----------|
| `local` | Edge-TTS network error | Check internet connectivity |
| `local` | Invalid voice ID | Use `edge-tts --list-voices` to verify |
| `comfyui` | ComfyUI not running | Start ComfyUI server on port 8188 |
| `comfyui` | Invalid TTS workflow | Check workflow exists in `workflows/` |
| `comfyui` | Missing TTS nodes | Install required ComfyUI custom nodes |

**Code Location**: [pixelle_video/services/frame_processor.py:135-178]()

**Debug Steps**:
```bash
# 1. Test Edge-TTS directly
edge-tts --text "Hello" --voice "zh-CN-YunjianNeural" --write-media test.mp3

# 2. Check ComfyUI TTS workflow
ls workflows/selfhost/tts_edge.json
ls workflows/runninghub/tts_edge.json

# 3. Test ComfyUI connection
curl http://localhost:8188/system_stats
```

**Reference Audio Issues** (`ref_audio`):
- File must exist at specified path
- Supported formats: WAV, MP3, FLAC
- Typically used with ComfyUI TTS workflows for voice cloning

Sources: [docs/FAQ.md:34-39](), [docs/FAQ_CN.md:36-41]()

### Issue: Media Generation Timeout

**Symptom**:
```
httpx.ReadTimeout: Read timeout after 60 seconds
Failed to generate media: timeout
```

**Cause**: Image/video generation exceeds default 60-second timeout. Video generation (especially 5+ seconds) takes longer than image generation.

**Code Location**: [pixelle_video/services/frame_processor.py:180-239]()

**Solution**: Increase timeout in HTTP client configuration:

```python
# In frame_processor.py _download_media() method
timeout = httpx.Timeout(connect=10.0, read=180.0, write=60, pool=60)
```

For video workflows, expect 2-5 minutes per generation depending on:
- Video length (duration)
- Resolution (1024x1024 vs 1280x720)
- Model complexity (FLUX vs SD)
- GPU performance

**ComfyUI-Specific**:
```bash
# Check ComfyUI queue
curl http://localhost:8188/queue

# Monitor ComfyUI logs
tail -f comfyui.log
```

### Issue: Media Type Mismatch

**Symptom**: Template expects video but receives image, or vice versa

**Cause**: Workflow name doesn't match template type. System detects media type by workflow filename prefix.

**Code Location**: [pixelle_video/services/frame_processor.py:186-194]()

**Detection Logic**:
```python
workflow_name = config.image_workflow or ""
is_video_workflow = "video_" in workflow_name.lower()
media_type = "video" if is_video_workflow else "image"
```

**Template/Workflow Compatibility**:

| Template Type | Expected Workflow Prefix | Example Workflow |
|---------------|-------------------------|------------------|
| `static_*.html` | N/A (no workflow) | None |
| `image_*.html` | `image_*` | `image_flux.json` |
| `video_*.html` | `video_*` | `video_wan2.1.json` |

**Solution**: Ensure workflow matches template:
```python
# For video template
frame_template="1080x1920/video_default.html"
image_workflow="video_wan2.1.json"  # Must have video_ prefix

# For image template
frame_template="1080x1920/image_default.html"
image_workflow="image_flux.json"    # Must have image_ prefix
```

Sources: [docs/FAQ.md:14-18](), [docs/FAQ_CN.md:14-19]()

### Issue: Frame Composition Failure

**Symptom**:
```
RuntimeError: HTML rendering failed: <error>
Failed to compose frame: <error>
```

**Cause**: HTML rendering errors (see [HTML Rendering Issues](#html-rendering-issues) section above).

**Code Location**: [pixelle_video/services/frame_processor.py:241-302]()

**Common Causes**:
1. Invalid template syntax
2. Missing browser/fonts
3. Image path not found
4. Template variable errors

**Debug Process**:
```bash
# 1. Check frame composition logs
grep "Composing frame" /path/to/logs

# 2. Verify composed frame output directory
ls temp/<task_id>/frames/

# 3. Test template manually
python -c "
from pixelle_video.services.frame_html import HTMLFrameGenerator
gen = HTMLFrameGenerator('templates/1080x1920/default.html')
import asyncio
asyncio.run(gen.generate_frame(
    title='Test',
    text='Test narration',
    image='test.png',
    output_path='test_frame.png'
))
"
```

### Issue: Video Segment Creation Failure

**Symptom**:
```
FFmpeg error: <error>
Failed to create video segment: <error>
```

**Cause**: FFmpeg errors during segment creation. Different workflows use different FFmpeg operations.

**Code Location**: [pixelle_video/services/frame_processor.py:304-366]()

**Workflows**:

**Image-Based** (most common):
```python
# Creates video from static image + audio
video_service.create_video_from_image(
    image=frame.composed_image_path,
    audio=frame.audio_path,
    output=output_path,
    fps=config.video_fps
)
```

**Video-Based** (for `video_*.html` templates):
```python
# 1. Overlay HTML on video
video_service.overlay_image_on_video(
    video=frame.video_path,
    overlay_image=frame.composed_image_path,
    output=temp_video_with_overlay
)

# 2. Replace audio with narration
video_service.merge_audio_video(
    video=temp_video_with_overlay,
    audio=frame.audio_path,
    output=output_path,
    replace_audio=True
)
```

**Common FFmpeg Errors**:
| Error | Cause | Solution |
|-------|-------|----------|
| `Invalid data found` | Corrupted image/video file | Regenerate media |
| `Output file already exists` | Previous run didn't clean up | Delete temp files |
| `No such file or directory` | Missing input file | Check audio/image paths |
| `Encoder not found` | Missing codec | Install FFmpeg with libx264 |

**Verify FFmpeg**:
```bash
# Check FFmpeg installation
ffmpeg -version

# Required encoders
ffmpeg -encoders | grep -E "(libx264|aac)"

# Test simple operation
ffmpeg -loop 1 -i test.png -i test.mp3 -c:v libx264 -c:a aac -t 5 test.mp4
```

Sources: [pixelle_video/services/frame_processor.py:28-417]()

---

## Pipeline Execution Issues

Pipeline-level issues affect the entire generation process. The `StandardPipeline` orchestrates all phases.

### Issue: LLM API Failures

**Symptom**:
```
Failed to generate title: API key invalid
LLM request failed: rate limit exceeded
```

**Cause**: LLM service errors (OpenAI, Qwen, DeepSeek, etc.)

**Code Location**: [pixelle_video/pipelines/standard.py:176-190]()

**Common Issues**:

| Stage | Function | Error |
|-------|----------|-------|
| Title generation | `generate_title()` | Invalid API key |
| Narration generation | `generate_narrations_from_topic()` | Rate limit |
| Image prompt generation | `generate_image_prompts()` | Context length exceeded |
| Video prompt generation | `generate_video_prompts()` | Model unavailable |

**Debug Steps**:
```bash
# 1. Verify LLM configuration
cat config.yaml | grep -A 10 "llm:"

# 2. Test LLM directly
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# 3. Check quota/rate limits in provider dashboard
```

**Optimization**: Use `static_*.html` templates to skip image prompt generation entirely:
```python
# With static template - no LLM calls for prompts
frame_template="1080x1920/static_simple.html"
# Benefits: ⚡ Faster, 💰 Cheaper, fewer API calls
```

Sources: [docs/FAQ.md:41-46](), [docs/FAQ_CN.md:43-48]()

### Issue: Task Directory Creation Failure

**Symptom**:
```
PermissionError: Cannot create directory: temp/<task_id>
```

**Cause**: Insufficient permissions or disk space.

**Code Location**: [pixelle_video/pipelines/standard.py:193-209]()

**Directory Structure**:
```
output/
└── <task_id>/
    ├── frames/
    │   ├── frame_0_audio.mp3
    │   ├── frame_0_image.png
    │   ├── frame_0_composed.png
    │   └── frame_0_segment.mp4
    └── final.mp4
```

**Solution**:
```bash
# Check permissions
ls -la output/

# Check disk space
df -h

# Fix permissions
chmod 755 output/
mkdir -p output/test_task/frames
```

Sources: [pixelle_video/services/persistence.py:60-76]()

### Issue: Progress Callback Errors

**Symptom**: Generation succeeds but progress updates fail or cause crashes

**Cause**: Exception in `progress_callback` function propagates to main pipeline.

**Code Location**: [pixelle_video/pipelines/standard.py:433-445]()

**Safe Implementation**:
```python
def safe_progress_callback(event: ProgressEvent):
    try:
        # Your progress handling logic
        print(f"Progress: {event.progress:.1%}")
    except Exception as e:
        logger.warning(f"Progress callback error: {e}")
        # Don't propagate exception
```

Sources: [pixelle_video/pipelines/standard.py:64-517]()

---

## Common Error Patterns

### Error: "Template doesn't require images but image workflow specified"

**Not Actually an Error**: The system automatically skips image generation if template is `static_*.html`, even if `image_workflow` is specified.

**Code Location**: [pixelle_video/pipelines/standard.py:279-288](), [pixelle_video/pipelines/standard.py:410-415]()

**Behavior**:
```python
template_media_type = "static"  # Detected from static_*.html
# System automatically sets:
image_prompts = [None] * len(narrations)
# Log: "Skipped media prompt generation (text-only template)"
```

**No action needed** - this is an optimization, not an error.

### Error: "Chromium screenshot is cropped at bottom"

**Expected Behavior**: System automatically compensates for Chromium bug.

**Code Location**: [pixelle_video/services/frame_html.py:56-61](), [pixelle_video/services/frame_html.py:516-526]()

If frames still appear cropped:
1. Check `CHROMIUM_HEIGHT_OFFSET` constant (default: 87px)
2. May need adjustment for different Chromium versions
3. Verify image dimensions match template size exactly

### Error: Media Downloaded but Not Found

**Symptom**: `FileNotFoundError` after successful media generation

**Cause**: Race condition or incorrect path handling.

**Code Location**: [pixelle_video/services/frame_processor.py:385-404]()

**Debug**:
```python
# Check task directory structure
import os
task_id = "your_task_id"
print(os.listdir(f"output/{task_id}/frames/"))

# Verify file exists at reported path
frame_path = "path/from/error"
print(os.path.exists(frame_path))
```

Sources: [pixelle_video/services/frame_processor.py:28-417](), [pixelle_video/pipelines/standard.py:64-547]()

---

## Diagnostic Procedures

### Procedure 1: Isolate Failure Point

Use phase-by-phase testing to identify failure location:

```python
from pixelle_video import pixelle_video
await pixelle_video.initialize()

# Test Phase 1: Content Generation
from pixelle_video.utils.content_generators import generate_narrations_from_topic
narrations = await generate_narrations_from_topic(
    pixelle_video.llm,
    topic="test topic",
    n_scenes=2,
    min_words=10,
    max_words=20
)
print(f"✓ LLM works: {len(narrations)} narrations")

# Test Phase 2a: TTS
audio = await pixelle_video.tts(
    text=narrations[0],
    inference_mode="local",
    output_path="test_audio.mp3"
)
print(f"✓ TTS works: {audio}")

# Test Phase 2b: Media (if needed)
media = await pixelle_video.media(
    prompt="test scene",
    media_type="image",
    width=1024,
    height=1024
)
print(f"✓ Media generation works: {media.url}")

# Test Phase 2c: HTML Rendering
from pixelle_video.services.frame_html import HTMLFrameGenerator
gen = HTMLFrameGenerator("templates/1080x1920/default.html")
frame = await gen.generate_frame(
    title="Test",
    text=narrations[0],
    image="test.png",
    output_path="test_frame.png"
)
print(f"✓ HTML rendering works: {frame}")

# Test Phase 2d: Video Segment Creation
from pixelle_video.services.video import VideoService
vs = VideoService()
segment = vs.create_video_from_image(
    image="test_frame.png",
    audio="test_audio.mp3",
    output="test_segment.mp4"
)
print(f"✓ FFmpeg works: {segment}")
```

Sources: [pixelle_video/service.py:180-220](), [pixelle_video/services/__init__.py:19-24]()

### Procedure 2: Enable Verbose Logging

```python
from loguru import logger
import sys

# Enable debug logging
logger.remove()
logger.add(
    sys.stderr,
    level="DEBUG",
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
)

# Run generation with full logs
result = await pixelle_video.generate_video(
    text="test content",
    frame_template="1080x1920/default.html"
)
```

### Procedure 3: Verify File Artifacts

After failure, check what artifacts were created:

```bash
# List task output
ls -lR output/<task_id>/

# Check frame files
ls -lh output/<task_id>/frames/

# Verify file sizes (detect truncated files)
find output/<task_id>/ -type f -size 0

# Check video integrity
ffprobe output/<task_id>/frames/frame_0_segment.mp4
```

Sources: [pixelle_video/services/persistence.py:30-38]()

### Procedure 4: Test with Minimal Configuration

Use simplest possible configuration to isolate complex interactions:

```python
# Minimal test - no AI media generation
result = await pixelle_video.generate_video(
    text="Line 1\nLine 2\nLine 3",
    mode="fixed",  # No LLM narration generation
    frame_template="1080x1920/static_simple.html",  # No image generation
    bgm_path=None,  # No BGM
    n_scenes=3
)
```

This eliminates:
- LLM API calls
- ComfyUI dependency
- Complex media processing
- Audio mixing

If minimal config succeeds, gradually add complexity to identify problematic component.

Sources: [pixelle_video/services/frame_processor.py:28-417](), [pixelle_video/pipelines/standard.py:64-547](), [pixelle_video/services/frame_html.py:39-533]()

---

## Quick Reference Table

**Common Issues by Symptom**

| Symptom | Most Likely Cause | First Action |
|---------|-------------------|--------------|
| `Template not found` | Invalid template path | Check path format: `size/name.html` |
| `Chrome executable not found` | Browser not installed | Install non-snap Chromium/Chrome |
| Boxes instead of text | Missing fonts on Linux | Install `fontconfig` and fonts |
| Bottom of frame cropped | Expected Chromium behavior | Already compensated automatically |
| `TTS service unavailable` | ComfyUI not running or Edge-TTS network | Check ComfyUI or internet |
| `ReadTimeout` during media gen | Long video generation | Increase timeout or use image workflow |
| `FFmpeg error` | Codec/file issue | Verify FFmpeg installation |
| Blank images in frames | Image path not resolved | Check image file exists |
| LLM API errors | API key/quota issues | Verify config, check provider dashboard |
| Progress callback crashes | Exception in callback | Add try/except to callback |

**Template Type Quick Reference**

| Filename Pattern | Media Required | LLM Prompts Needed | ComfyUI Needed |
|------------------|----------------|--------------------|--------------------|
| `static_*.html` | None | No | No |
| `image_*.html` | Image | Yes | Yes |
| `video_*.html` | Video | Yes | Yes |

Sources: [pixelle_video/services/frame_html.py:39-533](), [pixelle_video/services/frame_processor.py:28-417](), [pixelle_video/pipelines/standard.py:519-546]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [docs/en/development/contributing.md](docs/en/development/contributing.md)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/en/gallery/index.md](docs/en/gallery/index.md)
- [docs/en/troubleshooting.md](docs/en/troubleshooting.md)
- [docs/zh/development/contributing.md](docs/zh/development/contributing.md)
- [docs/zh/faq.md](docs/zh/faq.md)
- [docs/zh/gallery/index.md](docs/zh/gallery/index.md)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)

</details>



This page provides strategies for optimizing Pixelle-Video's video generation speed, reducing API costs, managing system resources efficiently, and tuning configurations for different workloads. Performance optimization affects all stages of the video generation pipeline from initial setup through final video composition.

For troubleshooting pipeline failures and quality issues, see [Video Generation Issues](#9.3). For production deployment best practices, see [Production Considerations](#6.4).

---

## Optimization Strategy Overview

Pixelle-Video's performance can be optimized at multiple levels: deployment configuration, template selection, workflow routing, service caching, and resource management. The largest impact comes from template type selection and workflow routing decisions.

```mermaid
graph TB
    subgraph "Deployment Level"
        Docker["Docker Build<br/>USE_CN_MIRROR<br/>Mirror configuration"]
        UV["uv Package Manager<br/>Fast dependency resolution"]
    end
    
    subgraph "Template Selection"
        Static["static_*.html<br/>No AI generation<br/>⚡ Fastest, 💰 Free"]
        Image["image_*.html<br/>AI image generation<br/>⚡ Medium, 💰 Low cost"]
        Video["video_*.html<br/>AI video generation<br/>⚡ Slowest, 💰 High cost"]
    end
    
    subgraph "Workflow Routing"
        Selfhost["selfhost/*<br/>Local ComfyUI<br/>⚡ Fast, 💰 GPU cost"]
        RunningHub["runninghub/*<br/>Cloud service<br/>⚡ Medium, 💰 API cost"]
    end
    
    subgraph "Service Optimization"
        TTSLocal["TTS local mode<br/>Edge TTS<br/>⚡ Instant, 💰 Free"]
        TTSComfy["TTS comfyui mode<br/>Workflow-based<br/>⚡ Slower, 💰 Cost"]
        ComfyKit["Shared ComfyKit<br/>Lazy init<br/>Config hot-reload"]
    end
    
    subgraph "Resource Management"
        Cache["Resource caching<br/>Path resolution<br/>Workflow scanning"]
        Session["Session state<br/>PixelleVideoCore<br/>Per-user isolation"]
        Singleton["API singleton<br/>Global instance<br/>Shared services"]
    end
    
    Static -->|"Skips"| NoMedia["Frame Processor<br/>No media generation"]
    Image -->|"Requires"| MediaGen["MediaService<br/>Image workflow"]
    Video -->|"Requires"| MediaGenVideo["MediaService<br/>Video workflow"]
    
    Selfhost -->|"Executes on"| LocalGPU["Local GPU<br/>ComfyUI server"]
    RunningHub -->|"Executes on"| CloudAPI["RunningHub API<br/>Cloud GPUs"]
    
    TTSLocal -->|"Uses"| EdgeTTS["edge-tts library<br/>Microsoft service"]
    TTSComfy -->|"Uses"| ComfyKit
    
    ComfyKit -->|"Routes to"| Selfhost
    ComfyKit -->|"Routes to"| RunningHub
    
    style Static fill:#c8e6c9
    style TTSLocal fill:#c8e6c9
    style Selfhost fill:#fff4e1
    style ComfyKit fill:#e1f5ff
```

**Sources**: [Dockerfile:1-84](), [docker-compose.yml:1-122](), [pixelle_video/service.py:1-500](), [pixelle_video/pipelines/standard.py:1-600](), [pixelle_video/pipelines/custom.py:1-17400]()

---

## Template Selection for Speed and Cost

Template type is the single most impactful performance decision. Static templates bypass all AI generation, while video templates require the most expensive processing.

### Template Type Performance Characteristics

| Template Type | Speed | Cost | Use Case | Frame Processing Steps |
|--------------|-------|------|----------|------------------------|
| `static_*.html` | ⚡⚡⚡ Instant | 💰 Free | Text-only presentations, rapid prototyping | TTS → Compose → Segment |
| `image_*.html` | ⚡⚡ Moderate | 💰 Low | Product demos, educational content | TTS → **Media (image)** → Compose → Segment |
| `video_*.html` | ⚡ Slow | 💰💰 High | High-quality marketing, cinematic content | TTS → **Media (video)** → Compose → Segment |

### Template Selection Logic in StandardPipeline

The `StandardPipeline` conditionally generates media prompts based on template type detection. The `plan_visuals` method [pixelle_video/pipelines/standard.py:154-173]() checks the template type using `get_template_type` and skips media generation if the template is static.

```mermaid
flowchart TD
    Start["StandardPipeline.plan_visuals()"]
    
    Detect["get_template_type(frame_template)<br/>(e.g., 'image', 'video', 'static')"]
    
    Start --> Detect
    
    Detect -->|"template_type == 'static'"| Skip["Skip image/video prompt generation<br/>No LLM calls<br/>⚡ 0 seconds<br/>💰 $0"]
    Detect -->|"template_type == 'image'"| ImagePrompt["generate_image_prompts()<br/>LLMService call<br/>⚡ ~2-5 seconds/batch<br/>💰 ~$0.01/video"]
    Detect -->|"template_type == 'video'"| VideoPrompt["generate_image_prompts()<br/>(used for video prompts too)<br/>LLMService call<br/>⚡ ~2-5 seconds/batch<br/>💰 ~$0.01/video"]
    
    Skip --> Storyboard["Storyboard.frames populated<br/>prompt field = None"]
    ImagePrompt --> StoryboardImage["Storyboard.frames populated<br/>prompt field = image prompt"]
    VideoPrompt --> StoryboardVideo["Storyboard.frames populated<br/>prompt field = video prompt"]
    
    Storyboard --> FrameProc["FrameProcessor.process_frame()"]
    StoryboardImage --> FrameProc
    StoryboardVideo --> FrameProc
    
    FrameProc --> MediaCheck{"frame.content.image_prompt or video_prompt?"}
    
    MediaCheck -->|"None"| NoGen["Skip MediaService<br/>⚡ 0 seconds<br/>💰 $0"]
    MediaCheck -->|"image prompt"| ImgGen["MediaService.generate_image()<br/>⚡ ~10-30 seconds<br/>💰 ~$0.02-0.05/image"]
    MediaCheck -->|"video prompt"| VidGen["MediaService.generate_video()<br/>⚡ ~60-180 seconds<br/>💰 ~$0.10-0.30/video"]
    
    style Skip fill:#c8e6c9
    style NoGen fill:#c8e6c9
    style VidGen fill:#ffccbc
```

**Sources**: [pixelle_video/pipelines/standard.py:154-173](), [pixelle_video/pipelines/standard.py:300-310](), [pixelle_video/pipelines/custom.py:51-63]()

### Configuration for Template Selection

Set the default template type in configuration to optimize for your use case:

```yaml
# config.yaml - Fastest/cheapest option
template:
  default_template: "1080x1920/static_simple.html"  # ⚡ Instant, 💰 Free

# config.yaml - Balanced option
template:
  default_template: "1080x1920/default.html"  # ⚡ Moderate, 💰 Low

# config.yaml - High quality option
template:
  default_template: "1920x1080/video_film.html"  # ⚡ Slow, 💰 High
```

**Sources**: [docs/en/faq.md:25-32](), [docs/zh/faq.md:25-32]()

---

## Workflow Selection and Routing

ComfyUI workflow selection determines where and how media generation executes, with significant performance and cost implications.

### Workflow Execution Paths

```mermaid
graph TB
    subgraph "ComfyBaseService Workflow Resolution"
        Resolve["_resolve_workflow(workflow_name)<br/>Returns workflow_info dict"]
        Scan["_scan_workflows()<br/>Scans workflows/ + data/workflows/<br/>Caches results"]
        
        Resolve --> Scan
    end
    
    subgraph "Workflow Info Structure"
        Info["workflow_info = {<br/>  'name': 'image_flux.json',<br/>  'source': 'selfhost' | 'runninghub',<br/>  'path': 'workflows/selfhost/...',<br/>  'key': 'selfhost/image_flux.json',<br/>  'workflow_id': '123456'  # if runninghub<br/>}"]
    end
    
    subgraph "ComfyKit Execution Routing"
        Kit["PixelleVideoCore._get_or_create_comfykit()<br/>Shared instance<br/>Lazy initialization"]
        
        Execute["ComfyKit.execute(workflow_input, params)"]
        
        Kit --> Execute
    end
    
    Resolve --> Info
    Info --> Kit
    
    Execute -->|"source='selfhost'"| LocalExec["ComfyKit Local Backend<br/>HTTP to comfyui_url<br/>http://127.0.0.1:8188"]
    Execute -->|"source='runninghub'"| CloudExec["ComfyKit RunningHub Backend<br/>HTTPS to cloud.runninghub.ai<br/>Requires runninghub_api_key"]
    
    LocalExec --> LocalResult["⚡ Fast (local GPU)<br/>💰 GPU electricity cost<br/>🔧 Requires ComfyUI setup"]
    CloudExec --> CloudResult["⚡ Moderate (network latency)<br/>💰 API usage cost<br/>✅ No setup required"]
    
    style LocalExec fill:#fff4e1
    style CloudExec fill:#e1f5ff
```

**Sources**: [pixelle_video/service.py:179-200](), [pixelle_video/services/__init__.py:29-30]()

### Workflow Configuration Trade-offs

```yaml
# config.yaml - Local ComfyUI (fastest for bulk processing)
comfyui:
  comfyui_url: http://127.0.0.1:8188
  image:
    default_workflow: selfhost/image_flux.json  # ⚡ Fast, 💰 GPU cost, 🔧 Setup required
  video:
    default_workflow: selfhost/video_wan2.1_fusionx.json

# config.yaml - RunningHub Cloud (easiest setup)
comfyui:
  runninghub_api_key: "your-api-key"
  image:
    default_workflow: runninghub/image_flux.json  # ⚡ Moderate, 💰 API cost, ✅ No setup
  video:
    default_workflow: runninghub/video_wan2.1_fusionx.json

# config.yaml - Docker environment (use host.docker.internal)
comfyui:
  comfyui_url: http://host.docker.internal:8188  # Mac/Windows
  # For Linux: use host IP address, e.g., http://192.168.1.100:8188
```

**Sources**: [docker-compose.yml:24-27](), [docs/en/faq.md:33-34](), [docs/zh/faq.md:33-34]()

---

## TTS Mode Selection

TTS (Text-to-Speech) service supports two execution modes with dramatically different performance characteristics. The `TTSService` [pixelle_video/services/tts_service.py:65-196]() handles the routing based on the `inference_mode` parameter.

### TTS Execution Mode Comparison

```mermaid
graph LR
    subgraph "TTSService.__call__()"
        Mode["inference_mode parameter<br/>or config.comfyui.tts.inference_mode"]
    end
    
    Mode -->|"'local'"| Local["_call_local_tts()<br/>edge-tts library<br/>Microsoft Edge TTS API"]
    Mode -->|"'comfyui'"| Comfy["_call_comfyui_workflow()<br/>ComfyKit workflow execution"]
    
    Local --> EdgeAPI["Microsoft Edge TTS<br/>Free, no authentication<br/>⚡ ~1-2 seconds<br/>💰 $0<br/>✅ No setup"]
    
    Comfy --> WorkflowRoute{"workflow source?"}
    
    WorkflowRoute -->|"selfhost"| LocalComfy["Local ComfyUI TTS node<br/>⚡ ~5-10 seconds<br/>💰 GPU cost<br/>🔧 Requires TTS models"]
    WorkflowRoute -->|"runninghub"| CloudComfy["RunningHub TTS API<br/>⚡ ~3-5 seconds<br/>💰 API cost<br/>✅ No setup"]
    
    style Local fill:#c8e6c9
    style EdgeAPI fill:#c8e6c9
```

### TTS Mode Configuration

For maximum performance, use local Edge TTS mode:

```yaml
# config.yaml - Recommended for performance
comfyui:
  tts:
    inference_mode: local  # ⚡ Instant, 💰 Free
    local:
      voice: zh-CN-YunjianNeural
      speed: 1.2

# config.yaml - ComfyUI mode (if you need custom voices)
comfyui:
  tts:
    inference_mode: comfyui
    default_workflow: runninghub/tts_edge.json  # or selfhost/tts_edge.json
```

**Note**: The local Edge TTS mode is functionally identical to the ComfyUI Edge TTS workflow but executes directly without ComfyUI overhead, saving 3-8 seconds per audio file.

**Sources**: [pixelle_video/services/tts_service.py:65-196](), [pixelle_video/pipelines/custom.py:131-152]()

---

## ComfyKit Caching and Lazy Initialization

`PixelleVideoCore` uses a shared `ComfyKit` instance with lazy initialization and configuration hot-reload to minimize overhead. The `_get_or_create_comfykit` method [pixelle_video/service.py:144-177]() handles this logic.

### ComfyKit Instance Management

```mermaid
sequenceDiagram
    participant WebUI as "Streamlit Web UI<br/>web/app.py"
    participant Session as "get_pixelle_video()<br/>web/state/session.py"
    participant Core as "PixelleVideoCore<br/>pixelle_video/service.py"
    participant Kit as "ComfyKit<br/>self._comfykit"
    
    WebUI->>Session: First request
    Session->>Core: Create PixelleVideoCore()
    Note over Core: _comfykit = None<br/>Lazy initialization
    
    Session->>Core: initialize()
    Note over Core: Does NOT create ComfyKit<br/>Deferred until first use
    
    Core-->>Session: Core ready
    Session-->>WebUI: Cached in st.session_state
    
    WebUI->>Core: media("a cat")
    Core->>Core: _get_or_create_comfykit()
    
    alt ComfyKit not initialized
        Core->>Core: _get_comfykit_config()
        Core->>Kit: ComfyKit(**current_config)
        Note over Kit: HTTP client created<br/>Connection pool initialized
        Core->>Core: self._comfykit = kit<br/>self._comfykit_config_hash = hash
    end
    
    Core->>Kit: execute(workflow, params)
    Kit-->>Core: ExecuteResult
    Core-->>WebUI: MediaResult
    
    Note over WebUI,Core: Subsequent requests reuse cached instance
    
    WebUI->>Core: media("a dog")
    Core->>Core: _get_or_create_comfykit()
    
    alt Config unchanged
        Note over Core: Reuse existing ComfyKit<br/>⚡ No overhead
    else Config changed
        Core->>Kit: Close old instance
        Core->>Kit: ComfyKit(**new_config)
        Note over Core: Hot-reload completed<br/>⚡ Minimal disruption
    end
    
    Core->>Kit: execute(workflow, params)
    Kit-->>Core: ExecuteResult
    Core-->>WebUI: MediaResult
```

### Configuration Hash for Hot-Reload Detection

The system computes a hash of the ComfyUI configuration to detect changes:

**Web UI**: Per-session instance with hash tracking
```python
# web/state/session.py (conceptual, actual implementation might differ)
def get_pixelle_video():
    # ...
    comfyui_config = config_dict.get("comfyui", {})
    config_hash = hashlib.md5(json.dumps(comfyui_config, sort_keys=True).encode()).hexdigest()
    
    if st.session_state.get('pixelle_video_config_hash') != config_hash:
        # ... recreate PixelleVideoCore ...
        st.session_state.pixelle_video_config_hash = config_hash
```

**API**: Global singleton (no hot-reload in production)
```python
# api/dependencies.py:26-54
async def get_pixelle_video() -> PixelleVideoCore:
    global _pixelle_video_instance
    if _pixelle_video_instance is None:
        _pixelle_video_instance = PixelleVideoCore()
        await _pixelle_video_instance.initialize()
    return _pixelle_video_instance
```

**Sources**: [pixelle_video/service.py:144-177](), [pixelle_video/service.py:130-141]()

---

## Docker Build Optimization

Docker image builds can be significantly accelerated using mirror configurations, especially for users in China. The `Dockerfile` [Dockerfile:1-84]() includes logic to switch mirrors based on the `USE_CN_MIRROR` build argument.

### Docker Build Mirror Configuration

```mermaid
graph TB
    subgraph "Dockerfile Build Process"
        ARG["ARG USE_CN_MIRROR=false<br/>Build-time variable"]
        
        APT["apt-get update<br/>System packages"]
        UV["Install uv<br/>Package manager"]
        PIP["uv pip install<br/>Python dependencies"]
    end
    
    ARG --> APTCheck{"USE_CN_MIRROR?"}
    
    APTCheck -->|"false"| APTDefault["deb.debian.org<br/>security.debian.org<br/>⚡ Normal (international)<br/>🌍 CDN distributed"]
    APTCheck -->|"true"| APTMirror["mirrors.aliyun.com<br/>⚡ Fast (China)<br/>🇨🇳 Local mirrors"]
    
    ARG --> UVCheck{"USE_CN_MIRROR?"}
    
    UVCheck -->|"false"| UVOfficial["curl astral.sh/uv/install.sh<br/>⚡ Normal<br/>🌍 GitHub CDN"]
    UVCheck -->|"true"| UVPip["pip install uv<br/>-i https://pypi.tuna.tsinghua.edu.cn/simple/<br/>⚡ Fast (China)<br/>🇨🇳 Tsinghua mirror"]
    
    ARG --> PIPCheck{"USE_CN_MIRROR?"}
    
    PIPCheck -->|"false"| PIPDefault["uv pip install -e .<br/>⚡ Normal<br/>🌍 PyPI CDN"]
    PIPCheck -->|"true"| PIPMirror["uv pip install -e .<br/>-i https://pypi.tuna.tsinghua.edu.cn/simple/<br/>⚡ Fast (China)<br/>🇨🇳 Tsinghua mirror"]
    
    APTDefault --> Build["Docker image built"]
    APTMirror --> Build
    UVOfficial --> Build
    UVPip --> Build
    PIPDefault --> Build
    PIPMirror --> Build
    
    style APTMirror fill:#c8e6c9
    style UVPip fill:#c8e6c9
    style PIPMirror fill:#c8e6c9
```

### Using Mirror Configuration

**Default (International)**:
```bash
docker-compose build
# Uses default package sources
# Build time: ~5-10 minutes (depending on network)
```

**China Mirrors** (faster in China):
```bash
USE_CN_MIRROR=true docker-compose build
# Uses Aliyun + Tsinghua mirrors
# Build time: ~2-5 minutes (in China)
```

**Persistent Configuration**:
```bash
# Set environment variable before building
export USE_CN_MIRROR=true
docker-compose build

# Or create .env file
echo "USE_CN_MIRROR=true" > .env
docker-compose build
```

**Sources**: [Dockerfile:6-57](), [docker-compose.yml:16-19](), [docker-start.sh:1-84]()

---

## Resource Path Resolution and Caching

Resource resolution supports custom overrides and implements caching to minimize filesystem operations. The `PersistenceService` [pixelle_video/services/persistence.py:1-23000]() and `ComfyBaseService` [pixelle_video/services/__init__.py:29-30]() are examples of services that interact with resource paths.

### Resource Path Resolution Flow

```mermaid
flowchart TD
    Request["get_resource_path('workflows', 'selfhost', 'image_flux.json')"]
    
    Request --> CustomCheck["Check data/workflows/selfhost/image_flux.json"]
    
    CustomCheck -->|"exists"| CustomPath["Return custom path<br/>⚡ User override<br/>🎨 Customization"]
    CustomCheck -->|"not exists"| DefaultCheck["Check workflows/selfhost/image_flux.json"]
    
    DefaultCheck -->|"exists"| DefaultPath["Return default path<br/>⚡ Built-in resource<br/>📦 Package included"]
    DefaultCheck -->|"not exists"| Error["Raise FileNotFoundError"]
    
    CustomPath --> Cache["Path cached in memory<br/>Subsequent calls instant"]
    DefaultPath --> Cache
    
    subgraph "Workflow Scanning Cache"
        ScanCall["ComfyBaseService._scan_workflows()"]
        ScanCache["_workflows_cache list<br/>Populated on first call"]
        
        ScanCall -->|"First call"| ScanFS["Scan filesystem<br/>list_resource_dirs()<br/>list_resource_files()<br/>⚡ ~10-50ms"]
        ScanCall -->|"Cached"| ScanCache
        
        ScanFS --> ScanCache
    end
    
    style CustomPath fill:#fff4e1
    style DefaultPath fill:#e1f5ff
    style Cache fill:#c8e6c9
```

### Resource Caching Implementation

Resource utilities implement caching at multiple levels:

1. **Path Resolution Cache** (inferred from `os_util.py`):
   - Caches resolved paths to avoid repeated filesystem checks
   - Invalidated on configuration reload

2. **Workflow Scanning Cache**:
```python
# pixelle_video/services/comfy_base_service.py (conceptual)
self._workflows_cache: Optional[List[str]] = None  # Cached workflow list
```

3. **Session State Cache** (Web UI):
```python
# web/state/session.py (conceptual)
# PixelleVideoCore cached in st.session_state
# Persists for entire user session
```

**Sources**: [pixelle_video/services/persistence.py:1-23000](), [pixelle_video/services/__init__.py:29-30]()

---

## Parallel Processing Considerations

While the current implementation processes frames sequentially, understanding parallelization opportunities helps optimize future workflows. The `StandardPipeline` [pixelle_video/pipelines/standard.py:1-600]() processes frames in a loop.

### Current Sequential Processing Model

```mermaid
sequenceDiagram
    participant Pipeline as "StandardPipeline"
    participant FrameProc as "FrameProcessor"
    participant TTS as "TTSService"
    participant Media as "MediaService"
    participant Video as "VideoService"
    
    Note over Pipeline: Sequential frame processing
    
    loop For each frame in storyboard.frames
        Pipeline->>FrameProc: process_frame(frame)
        
        FrameProc->>TTS: Generate audio
        TTS-->>FrameProc: audio_path
        Note over FrameProc: Duration: 1-2s (local)<br/>or 3-5s (comfyui)
        
        alt Frame has prompt (image/video template)
            FrameProc->>Media: Generate media
            Media-->>FrameProc: media_url
            Note over FrameProc: Duration: 10-30s (image)<br/>or 60-180s (video)
        end
        
        FrameProc->>FrameProc: Compose frame
        Note over FrameProc: Duration: 2-5s (html2image)
        
        FrameProc->>Video: Create segment
        Video-->>FrameProc: segment_path
        Note over FrameProc: Duration: 1-3s (ffmpeg)
        
        FrameProc-->>Pipeline: FrameResult
    end
    
    Note over Pipeline: Total time = sum(all frame times)<br/>No parallelization
    
    Pipeline->>Video: Concatenate segments
    Video-->>Pipeline: final_video
```

### Parallelization Opportunities

| Component | Current | Parallelizable | Impact | Complexity |
|-----------|---------|----------------|--------|------------|
| **TTS Generation** | Sequential | ✅ Yes | 🚀 High (N frames in parallel) | 🔧 Low (independent operations) |
| **Media Generation** | Sequential | ✅ Yes | 🚀🚀 Very High (N frames in parallel) | 🔧 Medium (ComfyUI queue management) |
| **Frame Composition** | Sequential | ✅ Yes | 🚀 Medium (html2image is CPU-bound) | 🔧 Low (independent operations) |
| **Segment Creation** | Sequential | ✅ Yes | 🚀 Low (FFmpeg is fast already) | 🔧 Low (independent operations) |
| **Segment Concatenation** | N/A | ❌ No | N/A | Must be sequential |

### Parallel Processing Design Pattern

For custom pipelines requiring parallelization:

```python
# Example parallel TTS generation (not in current codebase)
import asyncio

async def process_tts_parallel(frames: List[StoryboardFrame], tts_service):
    """Generate all TTS audio files in parallel"""
    tasks = [
        tts_service(text=frame.text, output_path=f"output/{frame.index}.mp3")
        for frame in frames
    ]
    # Run all TTS calls concurrently
    audio_paths = await asyncio.gather(*tasks)
    return audio_paths

# Potential speedup: 10 frames × 2s each
# Sequential: 20s total
# Parallel: ~2s total (limited by slowest frame)
```

**Limitations**:
- ComfyUI's internal queue may serialize requests
- RunningHub API may have rate limits
- Resource contention (GPU memory, network bandwidth)

**Sources**: [pixelle_video/pipelines/standard.py:1-600]()

---

## Cost Optimization Strategies

Video generation costs come from three primary sources: LLM API calls, media generation, and TTS (if using paid services).

### Cost Breakdown by Template Type

```mermaid
graph TB
    subgraph "Static Template Video (10 frames)"
        StaticCost["Total: $0.00-0.01<br/>Duration: ~30 seconds"]
        
        StaticLLM["LLM: $0.00<br/>No prompt generation"]
        StaticTTS["TTS: $0.00<br/>Local Edge TTS"]
        StaticMedia["Media: $0.00<br/>No generation"]
        StaticCompose["Compose: $0.00<br/>No API costs"]
        
        StaticCost --> StaticLLM
        StaticCost --> StaticTTS
        StaticCost --> StaticMedia
        StaticCost --> StaticCompose
    end
    
    subgraph "Image Template Video (10 frames)"
        ImageCost["Total: $0.20-0.50<br/>Duration: ~2-5 minutes"]
        
        ImageLLM["LLM: $0.01<br/>1 batch of prompts"]
        ImageTTS["TTS: $0.00<br/>Local Edge TTS"]
        ImageMedia["Media: $0.20-0.50<br/>10 images × $0.02-0.05"]
        ImageCompose["Compose: $0.00<br/>No API costs"]
        
        ImageCost --> ImageLLM
        ImageCost --> ImageTTS
        ImageCost --> ImageMedia
        ImageCost --> ImageCompose
    end
    
    subgraph "Video Template Video (10 frames)"
        VideoCost["Total: $1.00-3.00<br/>Duration: ~10-30 minutes"]
        
        VideoLLM["LLM: $0.01<br/>1 batch of prompts"]
        VideoTTS["TTS: $0.00<br/>Local Edge TTS"]
        VideoMedia["Media: $1.00-3.00<br/>10 videos × $0.10-0.30"]
        VideoCompose["Compose: $0.00<br/>No API costs"]
        
        VideoCost --> VideoLLM
        VideoCost --> VideoTTS
        VideoCost --> VideoMedia
        VideoCost --> VideoCompose
    end
    
    style StaticCost fill:#c8e6c9
    style ImageCost fill:#fff4e1
    style VideoCost fill:#ffccbc
```

### Cost Optimization Techniques

1. **Use Static Templates for Prototyping**
   - Test scripts and layouts without incurring costs
   - Switch to image/video templates only when needed

2. **Optimize LLM Usage**
   - Batch prompt generation (already implemented: 10 frames per call)
   - Use cheaper models for prompt generation (e.g., GPT-3.5 instead of GPT-4)
   - Reduce frame count in storyboard

3. **Choose Appropriate Media Quality**
   - Use lower resolution workflows for drafts
   - Configure `steps` parameter (fewer steps = faster + cheaper)
   - Adjust `cfg` scale (lower = faster + cheaper)

4. **Leverage Free Services**
   - Use local Edge TTS (free, unlimited)
   - Use selfhost ComfyUI (GPU cost only)
   - Cache generated assets for reuse

5. **Minimize Frame Count**
   - Combine related ideas into single frames
   - Use longer narration per frame to reduce total frames

### Cost Configuration Example

```yaml
# config.yaml - Minimum cost configuration
template:
  default_template: "1080x1920/static_simple.html"  # No AI costs

comfyui:
  tts:
    inference_mode: local  # Free TTS
    
  image:
    default_workflow: selfhost/image_flux.json  # GPU cost only
    # Or: runninghub/image_flux.json with lower quality
    
  video:
    # Avoid video templates entirely for cost-sensitive projects
    default_workflow: selfhost/video_wan2.1_fusionx.json

llm:
  model: qwen-max  # Or cheaper alternative like qwen-turbo
```

**Sources**: [docs/en/faq.md:60-64](), [docs/zh/faq.md:60-64]()

---

## Monitoring and Profiling

Understanding where time and resources are spent helps identify optimization opportunities.

### Key Performance Metrics

```mermaid
graph TB
    subgraph "Pipeline Stage Timing"
        Total["Total Pipeline Duration"]
        
        Setup["1. Setup<br/>~100ms<br/>Config loading"]
        Content["2. Content Generation<br/>~2-10s<br/>LLM API calls"]
        Planning["3. Visual Planning<br/>~0-5s<br/>Conditional on template"]
        Assets["4. Asset Production<br/>Varies by template<br/>🔥 Bottleneck"]
        Post["5. Post-Production<br/>~5-30s<br/>FFmpeg operations"]
        
        Total --> Setup
        Total --> Content
        Total --> Planning
        Total --> Assets
        Total --> Post
    end
    
    subgraph "Asset Production Breakdown (per frame)"
        Assets --> TTS["TTS: 1-5s"]
        Assets --> Media["Media: 0-180s<br/>⚠️ Major bottleneck"]
        Assets --> Compose["Compose: 2-5s"]
        Assets --> Segment["Segment: 1-3s"]
    end
    
    subgraph "Media Generation Breakdown"
        Media --> ImgWorkflow["Image workflow<br/>10-30s per frame"]
        Media --> VidWorkflow["Video workflow<br/>60-180s per frame"]
    end
    
    style Assets fill:#ffccbc
    style Media fill:#ffccbc
```

### Logging Performance Data

The system uses `loguru` for structured logging. Monitor these log messages:

**TTS Performance**:
```
🎙️  Using local Edge TTS: voice=zh-CN-YunjianNeural, speed=1.2x
✅ Generated audio (local Edge TTS): output/abc123.mp3
```

**Media Generation Performance**:
```
🎬 Using image workflow: runninghub/image_flux.json
📏 Target video duration: 5.23s (from TTS audio)
✅ Generated image: http://cdn.runninghub.ai/image123.png
```

**Pipeline Stage Timing** (inferred from architecture, e.g., `StandardPipeline` [pixelle_video/pipelines/standard.py:1-600]() logs progress):
```
[StandardPipeline] Step 2/8: Content Generation (2.3s)
[StandardPipeline] Step 3/8: Title Determination (0.5s)
[StandardPipeline] Step 4/8: Visual Planning (4.1s)
[StandardPipeline] Step 6/8: Asset Production (125.7s)
```

### Profiling Tools

For detailed performance analysis:

1. **Python Profiling**:
```python
import cProfile
import pstats

# Profile video generation
profiler = cProfile.Profile()
profiler.enable()

result = await pixelle_video.run_standard_pipeline(...)

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(20)  # Top 20 slowest functions
```

2. **Async Profiling**:
```python
import asyncio
import time

async def profile_async_operation(operation, name):
    start = time.time()
    result = await operation
    elapsed = time.time() - start
    logger.info(f"{name}: {elapsed:.2f}s")
    return result
```

3. **ComfyUI Timing** (from ComfyKit):
- ComfyKit result includes execution time in workflow response
- Check RunningHub dashboard for detailed metrics

**Sources**: [pixelle_video/pipelines/standard.py:1-600]()

---

## Production Performance Tuning

Recommended configurations for different production scenarios.

### Development Environment

Optimized for fast iteration and zero cost:

```yaml
# Development config
template:
  default_template: "1080x1920/static_simple.html"  # Instant testing

comfyui:
  tts:
    inference_mode: local  # No dependencies
    local:
      speed: 2.0  # Faster playback for testing
      
  image:
    default_workflow: runninghub/image_flux.json  # No local setup
    
llm:
  model: qwen-turbo  # Cheaper, faster
```

### Production Environment (Cost-Optimized)

Balance between quality and cost:

```yaml
# Production cost-optimized config
template:
  default_template: "1080x1920/default.html"  # Reasonable quality

comfyui:
  tts:
    inference_mode: local  # Free
    
  image:
    default_workflow: selfhost/image_flux.json  # GPU cost only
    
  video:
    default_workflow: selfhost/video_wan2.1_fusionx.json
    
llm:
  model: qwen-max  # Good quality, reasonable cost
```

### Production Environment (Quality-Optimized)

Maximum quality regardless of cost:

```yaml
# Production quality-optimized config
template:
  default_template: "1920x1080/video_film.html"  # Cinematic quality

comfyui:
  tts:
    inference_mode: comfyui  # High-quality voice models
    default_workflow: selfhost/tts_custom.json
    
  image:
    default_workflow: runninghub/image_flux.json  # Cloud reliability
    
  video:
    default_workflow: runninghub/video_wan2.1_fusionx.json
    prompt_prefix: "Ultra high quality, cinematic, 4K"
    
llm:
  model: gpt-4o  # Best prompt generation
```

### High-Throughput Batch Processing

```yaml
# Batch processing config
# Use with parallel pipeline implementation

comfyui:
  comfyui_url: http://127.0.0.1:8188  # Local for maximum throughput
  
  tts:
    inference_mode: local  # Parallel-friendly
    
  image:
    default_workflow: selfhost/image_flux.json
    
# Deploy multiple ComfyUI instances on different ports for true parallelism
# Configure load balancer: http://localhost:8188,http://localhost:8189,...
```

**Sources**: [docker-compose.yml:1-122]()

---

## Performance Optimization Checklist

Use this checklist to ensure optimal performance:

### Pre-Generation Configuration

- [ ] Choose appropriate template type (static/image/video)
- [ ] Configure TTS mode (local recommended)
- [ ] Select workflow source (selfhost vs runninghub)
- [ ] Set LLM model (balance cost vs quality)
- [ ] Review frame count in storyboard
- [ ] Configure Docker mirrors if building images
- [ ] Verify ComfyUI connectivity (if using selfhost)

### Resource Management

- [ ] Clear output directory periodically
- [ ] Monitor disk space for frame cache
- [ ] Check ComfyUI GPU memory usage
- [ ] Verify network bandwidth for cloud workflows
- [ ] Set up log rotation for long-running deployments

### Cost Control

- [ ] Use static templates for prototyping
- [ ] Enable local TTS for all production workloads
- [ ] Monitor API usage for LLM and media services
- [ ] Cache generated assets when possible
- [ ] Minimize frame count per video

### Performance Monitoring

- [ ] Enable debug logging during optimization
- [ ] Profile slow operations
- [ ] Monitor ComfyUI queue length
- [ ] Track total generation time per video
- [ ] Document baseline performance metrics

**Sources**: All sections above

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [api/dependencies.py](api/dependencies.py)
- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/video.py](api/schemas/video.py)
- [config.example.yaml](config.example.yaml)
- [docs/en/user-guide/templates.md](docs/en/user-guide/templates.md)
- [docs/zh/user-guide/templates.md](docs/zh/user-guide/templates.md)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/config/schema.py](pixelle_video/config/schema.py)
- [pixelle_video/pipelines/custom.py](pixelle_video/pipelines/custom.py)
- [pixelle_video/pipelines/standard.py](pixelle_video/pipelines/standard.py)
- [pixelle_video/service.py](pixelle_video/service.py)
- [pixelle_video/services/__init__.py](pixelle_video/services/__init__.py)
- [pixelle_video/services/comfy_base_service.py](pixelle_video/services/comfy_base_service.py)
- [pixelle_video/services/frame_html.py](pixelle_video/services/frame_html.py)
- [pixelle_video/services/persistence.py](pixelle_video/services/persistence.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [pyproject.toml](pyproject.toml)
- [resources/discord.png](resources/discord.png)
- [resources/webui.png](resources/webui.png)
- [resources/webui_en.png](resources/webui_en.png)
- [resources/wechat.png](resources/wechat.png)
- [templates/1080x1920/image_excerpt.html](templates/1080x1920/image_excerpt.html)
- [templates/1080x1920/image_health_preservation.html](templates/1080x1920/image_health_preservation.html)
- [templates/1080x1920/image_life_insights_light.html](templates/1080x1920/image_life_insights_light.html)
- [templates/1920x1080/image_book.html](templates/1920x1080/image_book.html)
- [uv.lock](uv.lock)
- [web/app.py](web/app.py)
- [web/components/settings.py](web/components/settings.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the Pixelle-Video codebase. It aims to provide an onboarding engineer with a comprehensive understanding of the system's terminology, including pipeline stages, service names, template syntax, workflow types, and configuration keys.

## Core Concepts

### Pixelle-Video
The main application, an AI-powered platform for automated short video generation. It orchestrates various AI services (LLM, TTS, Image/Video generation) and media processing tools (FFmpeg, Chromium) to produce videos from a simple topic or script. [README.md:1-2]()

### Storyboard
A data structure representing the entire video generation plan. It contains a list of `StoryboardFrame` objects, along with global configuration (`StoryboardConfig`) and metadata. [pixelle_video/pipelines/standard.py:32-37]()

### StoryboardFrame
Represents a single scene or segment within a video. Each frame includes its narration text, generated image/video prompt, media paths (audio, image, video), and other frame-specific parameters. [pixelle_video/pipelines/standard.py:32-37]()

### StoryboardConfig
Configuration settings applied to the entire video generation process, such as template choice, BGM, and output path. [pixelle_video/pipelines/standard.py:32-37]()

## Pipeline Terminology

### LinearVideoPipeline
An abstract base class defining the common structure and lifecycle for video generation pipelines using the Template Method Pattern. Concrete pipelines like `StandardPipeline` extend this class. [pixelle_video/pipelines/linear.py:29-30]()

### StandardPipeline
The default video generation pipeline. It takes a topic or a fixed script, generates narrations, image/video prompts, synthesizes audio, generates media, composes frames, and finally concatenates them into a video. [pixelle_video/pipelines/standard.py:55-74]()

#### Pipeline Stages
The `StandardPipeline` executes through several distinct stages:
1.  **`setup_environment`**: Initializes the task directory and determines output paths. [pixelle_video/pipelines/standard.py:78-105]()
2.  **`generate_content`**: Generates narrations from a topic using an LLM or splits a fixed script. [pixelle_video/pipelines/standard.py:107-130]()
3.  **`determine_title`**: Generates or uses a user-provided video title. [pixelle_video/pipelines/standard.py:132-153]()
4.  **`plan_visuals`**: Generates image or video prompts based on narrations and the selected template type. [pixelle_video/pipelines/standard.py:155-180]()
5.  **`process_frames`**: Iterates through each `StoryboardFrame`, performing TTS, media generation (image/video), HTML rendering, and segment creation. [pixelle_video/pipelines/linear.py:170-171]()
6.  **`post_production`**: Concatenates all video segments, adds background music, and applies any final video effects. [pixelle_video/pipelines/linear.py:172-173]()

### PipelineContext
An object passed through the pipeline stages, holding all relevant data and state for the current video generation task, such as input text, narrations, task directory, and progress callback. [pixelle_video/pipelines/linear.py:30]()

## Service Names

### LLM Service
Responsible for interacting with Large Language Models (LLMs) to generate video titles, narrations from topics, and image/video prompts. Configured via `LLMConfig`. [pixelle_video/config/schema.py:22-26]()

### TTS Service
Handles Text-to-Speech synthesis. It can operate in `local` mode (using Edge TTS) or `comfyui` mode (using ComfyUI workflows). Configured via `TTSSubConfig`. [pixelle_video/config/schema.py:40-51]()

### ComfyUI Service
Manages interactions with ComfyUI instances, either self-hosted or via RunningHub. It orchestrates image and video generation workflows. Configured via `ComfyUIConfig`. [pixelle_video/config/schema.py:71-80]()

### HTMLFrameGenerator
A service that renders HTML templates into static image frames using a headless browser (Playwright). It supports variable substitution within templates. [pixelle_video/services/frame_html.py:39-54]()

### VideoService
Utilizes FFmpeg to perform video processing operations such as concatenating video segments, merging audio, adding background music, and applying overlays. [pixelle_video/pipelines/standard.py:50]()

## Template System

### HTML Templates
HTML files that define the visual layout and design of each video frame. They are located in the `templates/` directory, grouped by resolution (e.g., `templates/1080x1920/`). [docs/en/user-guide/templates.md:304-316]()

### Template Naming Convention
Templates are named with a prefix indicating their type: [docs/en/user-guide/templates.md:285-302]()
-   **`static_*.html`**: Static templates that do not require AI-generated media. They render pure text styles. [docs/en/user-guide/templates.md:287-290]()
-   **`image_*.html`**: Image templates that use AI-generated images as backgrounds. They invoke ComfyUI image generation workflows. [docs/en/user-guide/templates.md:292-295]()
-   **`video_*.html`**: Video templates that use AI-generated video clips as backgrounds. They invoke ComfyUI video generation workflows. [docs/en/user-guide/templates.md:297-300]()

### Template Variables (Jinja2 DSL)
HTML templates support Jinja2-like variables for dynamic content: [docs/en/user-guide/templates.md:330-335]()
-   `{{ title }}`: The video title.
-   `{{ text }}`: The narration text for the current frame.
-   `{{ image }}`: The path to the generated image for the current frame (if applicable).

### Custom Template Parameters
Templates can define custom parameters using a specific DSL within comments or meta tags, allowing for dynamic configuration from the UI. The `HTMLFrameGenerator` parses these. [pixelle_video/services/frame_html.py:173-194]()
Example syntax: `{{param:type=default}}`
-   `param`: The name of the parameter.
-   `type`: The data type (e.g., `text`, `number`, `color`, `bool`).
-   `default`: The default value.

## ComfyUI Workflow System

### ComfyUI Workflows
JSON files representing a graph of nodes for image or video generation within ComfyUI. These workflows are executed by the `ComfyUI Service`. [web/i18n/locales/en_US.json:47-51]()

### Workflow Types
-   **Image Workflows**: Used by `image_*.html` templates to generate static images for frames. [web/i18n/locales/en_US.json:47-49]()
-   **Video Workflows**: Used by `video_*.html` templates to generate short video clips for frames. [web/i18n/locales/en_US.json:50-51]()
-   **TTS Workflows**: Used for Text-to-Speech generation when `tts.inference_mode` is set to `comfyui`. [pixelle_video/config/schema.py:40-41]()

### Workflow Execution Routing
Workflows can be executed in two modes:
-   **`selfhost`**: The workflow is executed on a locally running ComfyUI instance. Workflows are placed in `workflows/selfhost/`. [web/i18n/locales/en_US.json:49]()
-   **`runninghub`**: The workflow is sent to a remote ComfyUI instance managed by RunningHub. Workflows are placed in `workflows/runninghub/`. [web/i18n/locales/en_US.json:49]()

## Configuration Keys

### `config.yaml`
The primary configuration file for Pixelle-Video. It defines settings for LLM, ComfyUI, templates, and other services. [pixelle_video/config/schema.py:15-17]()

### `LLMConfig`
-   `api_key`: API key for the LLM service. [pixelle_video/config/schema.py:23]()
-   `base_url`: Base URL for the LLM API endpoint. [pixelle_video/config/schema.py:24]()
-   `model`: The specific LLM model to use (e.g., GPT, Qwen). [pixelle_video/config/schema.py:25]()

### `ComfyUIConfig`
-   `comfyui_url`: URL of the ComfyUI server. [pixelle_video/config/schema.py:73]()
-   `comfyui_api_key`: API key for ComfyUI (optional). [pixelle_video/config/schema.py:74]()
-   `runninghub_api_key`: API key for RunningHub (optional). [pixelle_video/config/schema.py:75]()
-   `runninghub_concurrent_limit`: Maximum concurrent executions on RunningHub. [pixelle_video/config/schema.py:76]()
-   `runninghub_instance_type`: Instance type for RunningHub (e.g., 'plus' for 48GB VRAM). [pixelle_video/config/schema.py:77]()
-   `tts`: Sub-configuration for TTS. [pixelle_video/config/schema.py:78]()
-   `image`: Sub-configuration for image generation. [pixelle_video/config/schema.py:79]()
-   `video`: Sub-configuration for video generation. [pixelle_video/config/schema.py:80]()

### `TTSSubConfig`
-   `inference_mode`: Specifies whether to use `local` (Edge TTS) or `comfyui` for TTS. [pixelle_video/config/schema.py:41]()
-   `local`: Configuration for local Edge TTS (voice, speed). [pixelle_video/config/schema.py:42]()
-   `comfyui`: Configuration for ComfyUI-based TTS (default workflow). [pixelle_video/config/schema.py:43]()

### `ImageSubConfig`
-   `default_workflow`: The default ComfyUI workflow for image generation. [pixelle_video/config/schema.py:55]()
-   `prompt_prefix`: A prefix automatically added to all image generation prompts to control style. [pixelle_video/config/schema.py:56-59]()

### `VideoSubConfig`
-   `default_workflow`: The default ComfyUI workflow for video generation. [pixelle_video/config/schema.py:64]()
-   `prompt_prefix`: A prefix automatically added to all video generation prompts. [pixelle_video/config/schema.py:65-68]()

### `TemplateConfig`
-   `default_template`: The default HTML template to use for video frames. [pixelle_video/config/schema.py:86-89]()

## Workflow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[User Input: Topic/Script] --> B{Video Generation Request}
        B --> C[Desired Visual Style]
        B --> D[Desired Voice]
        B --> E[Desired BGM]
        C --> F[Template Choice]
        C --> G[Image/Video Generation Style]
    end

    subgraph "Code Entity Space"
        subgraph "Configuration & Models"
            CM[config.yaml]
            LLMC(LLMConfig)
            CUC(ComfyUIConfig)
            TTSC(TTSSubConfig)
            ISC(ImageSubConfig)
VSC(VideoSubConfig)
            TC(TemplateConfig)
            SB(Storyboard)
            SBF(StoryboardFrame)
        end

        subgraph "Services"
            LLMS(LLM Service)
            TTSS(TTS Service)
            CUS(ComfyUI Service)
            HFG(HTMLFrameGenerator)
            VS(VideoService)
        end

        subgraph "Pipelines"
            LVP(LinearVideoPipeline)
            SP(StandardPipeline)
        end

        B --> SP
        SP --> LLMS
        SP --> TTSS
        SP --> CUS
        SP --> HFG
        SP --> VS

        CM --> LLMC
        CM --> CUC
        CM --> TC
        CUC --> TTSC
        CUC --> ISC
        CUC --> VSC

        LLMC --> LLMS
        TTSC --> TTSS
        ISC --> CUS
        VSC --> CUS
        TC --> HFG

        SP -- "Generates" --> SB
        SB -- "Contains" --> SBF
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#fcf,stroke:#333,stroke-width:2px
    style D fill:#fcf,stroke:#333,stroke-width:2px
    style E fill:#fcf,stroke:#333,stroke-width:2px
    style F fill:#fcf,stroke:#333,stroke-width:2px
    style G fill:#fcf,stroke:#333,stroke-width:2px

    style CM fill:#afa,stroke:#333,stroke-width:2px
    style LLMC fill:#afa,stroke:#333,stroke-width:2px
    style CUC fill:#afa,stroke:#333,stroke-width:2px
    style TTSC fill:#afa,stroke:#333,stroke-width:2px
    style ISC fill:#afa,stroke:#333,stroke-width:2px
    style VSC fill:#afa,stroke:#333,stroke-width:2px
    style TC fill:#afa,stroke:#333,stroke-width:2px
    style SB fill:#add8e6,stroke:#333,stroke-width:2px
    style SBF fill:#add8e6,stroke:#333,stroke-width:2px

    style LLMS fill:#ffc,stroke:#333,stroke-width:2px
    style TTSS fill:#ffc,stroke:#333,stroke-width:2px
    style CUS fill:#ffc,stroke:#333,stroke-width:2px
    style HFG fill:#ffc,stroke:#333,stroke-width:2px
    style VS fill:#ffc,stroke:#333,stroke-width:2px

    style LVP fill:#e0e0e0,stroke:#333,stroke-width:2px
    style SP fill:#e0e0e0,stroke:#333,stroke-width:2px
```
Sources:
- [README.md:1-2]()
- [pixelle_video/pipelines/standard.py:32-37]()
- [pixelle_video/pipelines/linear.py:29-30]()
- [pixelle_video/pipelines/standard.py:55-74]()
- [pixelle_video/pipelines/standard.py:78-105]()
- [pixelle_video/pipelines/standard.py:107-130]()
- [pixelle_video/pipelines/standard.py:132-153]()
- [pixelle_video/pipelines/standard.py:155-180]()
- [pixelle_video/pipelines/linear.py:170-171]()
- [pixelle_video/pipelines/linear.py:172-173]()
- [pixelle_video/pipelines/linear.py:30]()
- [pixelle_video/config/schema.py:22-26]()
- [pixelle_video/config/schema.py:40-51]()
- [pixelle_video/config/schema.py:71-80]()
- [pixelle_video/services/frame_html.py:39-54]()
- [pixelle_video/pipelines/standard.py:50]()
- [docs/en/user-guide/templates.md:304-316]()
- [docs/en/user-guide/templates.md:285-302]()
- [docs/en/user-guide/templates.md:287-290]()
- [docs/en/user-guide/templates.md:292-295]()
- [docs/en/user-guide/templates.md:297-300]()
- [docs/en/user-guide/templates.md:330-335]()
- [pixelle_video/services/frame_html.py:173-194]()
- [web/i18n/locales/en_US.json:47-51]()
- [web/i18n/locales/en_US.json:47-49]()
- [web/i18n/locales/en_US.json:50-51]()
- [pixelle_video/config/schema.py:40-41]()
- [web/i18n/locales/en_US.json:49]()
- [pixelle_video/config/schema.py:15-17]()
- [pixelle_video/config/schema.py:23]()
- [pixelle_video/config/schema.py:24]()
- [pixelle_video/config/schema.py:25]()
- [pixelle_video/config/schema.py:73]()
- [pixelle_video/config/schema.py:74]()
- [pixelle_video/config/schema.py:75]()
- [pixelle_video/config/schema.py:76]()
- [pixelle_video/config/schema.py:77]()
- [pixelle_video/config/schema.py:78]()
- [pixelle_video/config/schema.py:79]()
- [pixelle_video/config/schema.py:80]()
- [pixelle_video/config/schema.py:41]()
- [pixelle_video/config/schema.py:42]()
- [pixelle_video/config/schema.py:43]()
- [pixelle_video/config/schema.py:55]()
- [pixelle_video/config/schema.py:56-59]()
- [pixelle_video/config/schema.py:64]()
- [pixelle_video/config/schema.py:65-68]()
- [pixelle_video/config/schema.py:86-89]()

## Template Naming and Type Resolution

```mermaid
graph TD
    subgraph "Template File System"
        TDIR["templates/"] --> T1080x1920["templates/1080x1920/"]
        T1080x1920 --> SDEF["static_default.html"]
        T1080x1920 --> IBOOK["image_book.html"]
        T1080x1920 --> VDEF["video_default.html"]
        TDIR --> T1920x1080["templates/1920x1080/"]
        T1920x1080 --> IFILM["image_film.html"]
        TDIR --> T1080x1080["templates/1080x1080/"]
        T1080x1080 --> IMIN["image_minimal_framed.html"]
    end

    subgraph "Code Logic"
        GETT["get_template_type(template_name)"]
        PTN["parse_template_size(template_path)"]
        SP["StandardPipeline.plan_visuals()"]
        HFG["HTMLFrameGenerator.__init__()"]
    end

    SDEF -- "Prefix 'static_'" --> GETT
    IBOOK -- "Prefix 'image_'" --> GETT
    VDEF -- "Prefix 'video_'" --> GETT
    IFILM -- "Prefix 'image_'" --> GETT
    IMIN -- "Prefix 'image_'" --> GETT

    GETT -- "Returns 'static'" --> SP
    GETT -- "Returns 'image'" --> SP
    GETT -- "Returns 'video'" --> SP

    T1080x1920 -- "Path '1080x1920/default.html'" --> PTN
    PTN -- "Returns (1080, 1920)" --> HFG

    SP -- "Checks template_type" --> "Template Requires Media?"
    "Template Requires Media?" -- "Yes (image/video)" --> "Generate Image/Video Prompts"
    "Template Requires Media?" -- "No (static)" --> "Skip Media Generation"

    style SDEF fill:#f9f,stroke:#333,stroke-width:2px
    style IBOOK fill:#f9f,stroke:#333,stroke-width:2px
    style VDEF fill:#f9f,stroke:#333,stroke-width:2px
    style IFILM fill:#f9f,stroke:#333,stroke-width:2px
    style IMIN fill:#f9f,stroke:#333,stroke-width:2px

    style GETT fill:#ccf,stroke:#333,stroke-width:2px
    style PTN fill:#ccf,stroke:#333,stroke-width:2px
    style SP fill:#e0e0e0,stroke:#333,stroke-width:2px
    style HFG fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- [docs/en/user-guide/templates.md:285-302]()
- [pixelle_video/utils/template_util.py]()
- [pixelle_video/services/frame_html.py:69-71]()
- [pixelle_video/pipelines/standard.py:159-161]()
- [templates/1080x1920/image_excerpt.html]()
- [templates/1080x1920/image_life_insights_light.html]()
- [templates/1080x1920/image_health_preservation.html]()
- [templates/1920x1080/image_book.html]()