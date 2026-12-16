<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 2 Getting Started · fetched 2026-11-19 -->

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

