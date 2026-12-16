# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [VISION.md](VISION.md)

</details>



## Purpose and Scope

Presenton is an open-source, AI-powered presentation generation platform and API. It serves as a self-hosted, private-by-default alternative to SaaS platforms like Gamma, Beautiful.ai, or Decktopus. The project aims to provide a robust infrastructure for AI-native visual workflows, allowing users to transform natural language prompts or existing documents into structured, professionally designed presentations while maintaining full control over their data and model selection.

**Sources:** [README.md:18-35](), [VISION.md:3-18]()

## What is Presenton

Presenton is a multi-platform application available as a **Docker container** for web/server deployment and an **Electron desktop app** for Windows, macOS, and Linux. It operates on a "Bring Your Own Key" (BYOK) model or utilizes local models via **Ollama** for maximum privacy.

The system is built on three primary pillars:
1.  **Model Agnosticism**: Support for OpenAI, Anthropic, Google Gemini, Vertex AI, Azure OpenAI, and local models.
2.  **Privacy**: Capability to run entirely offline or within private networks using local LLMs.
3.  **Extensibility**: A template system based on HTML and Tailwind CSS that allows for custom designs and layouts.

**Sources:** [README.md:22-32](), [README.md:111-130](), [VISION.md:9-13]()

## Key Capabilities

| Capability | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Multi-Provider AI** | Mix and match text and image generation providers. | `LLMClient` and `ImageGenerationService` [start.js:68-87](), [electron/servers/fastapi/services/image_generation_service.py:34-58]() |
| **Document Processing** | Generate slides from PDF, DOCX, and PPTX files. | Integrated via `docling` and `pdfplumber` [Dockerfile:31-34]() |
| **Live Editor** | Real-time rich text editing and AI-assisted slide modification. | Next.js + Tiptap + Redux [electron/servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:4-21]() |
| **Export Engine** | High-fidelity export to editable PPTX and PDF formats. | `python-pptx` and Puppeteer [Dockerfile:7-9](), [README.md:116-116]() |
| **Agentic Integration** | Built-in Model Context Protocol (MCP) server. | `fastmcp` bridge for external AI agents [start.js:137-145]() |
| **Memory System** | Long-term context for chat and generation. | `mem0` integration for personalized generation [README.md:15-16]() |

**Sources:** [README.md:111-130](), [Dockerfile:31-34](), [start.js:137-145]()

## System Architecture

### Orchestration and Service Layer

Presenton uses a single-container architecture (or unified Electron process) where multiple services are managed by a Node.js orchestrator (`start.js`).

```mermaid
graph TB
    subgraph Host["Docker Container / Electron Host"]
        Nginx["Nginx Reverse Proxy (Port 80/5000)"]
        Orchestrator["start.js (Orchestrator)"]
        
        subgraph Processes["Managed Service Layer"]
            FastAPI["FastAPI Backend (Port 8000)"]
            NextJS["Next.js Frontend (Port 3000)"]
            MCPServer["mcp_server.py (Port 8001)"]
            Ollama["Ollama Local LLM (Port 11434)"]
        end
    end
    
    subgraph Persistence["Data & State"]
        AppData["/app_data (Volume)"]
        UserConfig["user_config.json"]
        SQLite["SQLite DB"]
        Chroma["ChromaDB (Vector Store)"]
    end
    
    subgraph External["External AI APIs"]
        LLMs["OpenAI / Anthropic / Gemini"]
        Images["DALL-E / Pexels / Pixabay"]
    end

    User["User Browser / Desktop UI"] --> Nginx
    Nginx -->|"/api/v1/*"| FastAPI
    Nginx -->|"/"| NextJS
    Nginx -->|"/mcp/*"| MCPServer
    
    Orchestrator --> FastAPI
    Orchestrator --> NextJS
    Orchestrator --> MCPServer
    
    FastAPI --> AppData
    FastAPI --> UserConfig
    FastAPI --> SQLite
    FastAPI --> Chroma
    FastAPI -.-> LLMs
    FastAPI -.-> Images
```

**Container Architecture Diagram**

The `start.js` script is responsible for environment variable mapping, health checks, and service lifecycle management. It prioritizes configurations found in `user_config.json` over standard environment variables to allow UI-driven updates.

**Sources:** [start.js:11-21](), [start.js:61-114](), [Dockerfile:51-62](), [docker-compose.yml:12-13]()

### LLM & Image Provider Routing

The system bridges natural language requests to code entities through a standardized provider abstraction layer, allowing for dynamic provider switching.

```mermaid
graph LR
    subgraph Frontend["Frontend Entities"]
        Prompt["Prompt Input"]
        Settings["SettingsUI.tsx"]
    end

    subgraph Backend["Backend Logic"]
        LLMClient["LLMClient (LLM Router)"]
        ImgService["ImageGenerationService"]
        
        subgraph SDKs["Provider SDKs"]
            OpenAISDK["openai"]
            GenAISDK["google.genai"]
            AnthropicSDK["anthropic"]
            OllamaAPI["Ollama HTTP"]
        end
    end

    Prompt --> LLMClient
    Settings --> LLMClient
    LLMClient --> OpenAISDK
    LLMClient --> GenAISDK
    LLMClient --> AnthropicSDK
    LLMClient --> OllamaAPI
    
    ImgService --> OpenAISDK
    ImgService --> GenAISDK
```

**Provider Routing Diagram**

The `ImageGenerationService` orchestrates visual asset creation using strategies defined in `image_provider.py`, supporting both AI-generated imagery (DALL-E 3, Gemini) and stock photography (Pexels, Pixabay).

**Sources:** [start.js:72-111](), [electron/servers/fastapi/services/image_generation_service.py:34-58](), [electron/servers/fastapi/services/image_generation_service.py:124-173]()

## Core Components

### Backend (FastAPI)
The core engine responsible for the generation pipeline, document extraction, and asset management.
- **`server.py`**: Main entry point for REST API endpoints. [start.js:117-125]()
- **`mcp_server.py`**: Implements the Model Context Protocol, exposing tools like `generate_presentation` and `export_pptx` to external agents. [start.js:137-145]()
- **`ImageGenerationService`**: A centralized service for handling multi-provider image requests. [electron/servers/fastapi/services/image_generation_service.py:40-58]()

**Sources:** [start.js:117-150](), [electron/servers/fastapi/services/image_generation_service.py:34-40]()

### Frontend (Next.js)
A React-based interface for interactive presentation design.
- **Redux State Management**: Uses the `presentationGeneration` slice to synchronize slide data across the editor and sidebars. [electron/servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:46-50]()
- **Interactive SidePanel**: Manages slide hierarchy and navigation using `@dnd-kit`. [electron/servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:126-151]()
- **Telemetry**: Optional anonymous usage tracking via Mixpanel, controllable via `DISABLE_ANONYMOUS_TRACKING`. [servers/nextjs/utils/mixpanel.ts:112-126]()

**Sources:** [servers/nextjs/utils/mixpanel.ts:3-54](), [electron/servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:35-62]()

### Deployment & Configuration
- **Persistent Storage**: All user data, including presentations and configurations, are stored in the `/app_data` directory. [README.md:195-198]()
- **Runtime Configuration**: The `user_config.json` file allows for dynamic updates to API keys and model selections without restarting the container. [start.js:61-114]()

**Sources:** [start.js:23-29](), [docker-compose.yml:14-38]()

## Next Steps

To begin using or developing for Presenton, refer to the following guides:

*   **[Installation](2.1)**: Detailed steps for Docker and GPU setup.
*   **[Configuration](2.2)**: Comprehensive guide to environment variables and provider setup.
*   **[Creating Your First Presentation](2.3)**: A step-by-step walkthrough of the generation process.
*   **[Architecture](3)**: Deep dive into the internal service relationships and data flow.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)

</details>



This page provides a practical introduction to deploying and running Presenton. It covers the basic Docker deployment workflow, initial configuration requirements, and how to access the application for the first time.

For detailed installation instructions including GPU setup and volume mounting, see [Installation](#2.1). For comprehensive environment variable configuration, see [Configuration](#2.2). For a step-by-step tutorial on creating your first presentation, see [Creating Your First Presentation](#2.3).

---

## Prerequisites

Before starting, ensure you have the following installed on your system:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Docker | Latest stable | Container runtime for Presenton |
| Docker volume access | - | Persistent storage for presentations and configuration |
| API keys (optional) | - | For external LLM/image providers (OpenAI, Google, Anthropic, etc.) |

**Sources:** [README.md:162-198]()

---

## Quick Start Overview

The following diagram illustrates the deployment and startup workflow, bridging the high-level user actions to the specific code entry points and services.

### Deployment and Startup Workflow

```mermaid
flowchart TB
    Start([User starts deployment])
    
    subgraph "Deployment Phase"
        PullImage["docker pull<br/>ghcr.io/presenton/presenton:latest"]
        SetEnvVars["Set environment variables<br/>LLM, IMAGE_PROVIDER, API keys"]
        CreateVolume["Create volume mount<br/>./app_data:/app_data"]
    end
    
    subgraph "Container Startup [Dockerfile:131]"
        DockerRun["docker run command<br/>Port: 5000:80"]
        StartJS["node start.js orchestrator"]
        
        subgraph "Service Initialization [start.js:125-200]"
            Ollama["Ollama service<br/>spawn('ollama', ['serve'])"]
            FastAPI["FastAPI server<br/>spawn('python', ['server.py'])"]
            NextJS["Next.js server<br/>spawn('node', ['server.js'])"]
            Nginx["Nginx proxy<br/>spawn('service', ['nginx', 'start'])"]
        end
    end
    
    subgraph "Configuration Loading [start.js:61-114]"
        LoadEnv["Load environment variables<br/>from process.env"]
        SetupConfig["setupUserConfigFromEnv()<br/>writes userConfig.json"]
        ConfigPath["USER_CONFIG_PATH<br/>/app_data/userConfig.json"]
    end
    
    subgraph "Access Application"
        Browser["Open http://localhost:5000"]
        HomePage["Next.js UI<br/>Configuration or Dashboard"]
    end
    
    Start --> PullImage
    PullImage --> SetEnvVars
    SetEnvVars --> CreateVolume
    CreateVolume --> DockerRun
    
    DockerRun --> StartJS
    StartJS --> SetupConfig
    SetupConfig --> Ollama
    SetupConfig --> FastAPI
    SetupConfig --> NextJS
    StartJS --> Nginx
    
    ConfigPath -.-> FastAPI
    ConfigPath -.-> NextJS
    
    Nginx --> Browser
    Browser --> HomePage
```

**Sources:** [README.md:191-210](), [Dockerfile:80-131](), [start.js:1-210]()

---

## Basic Docker Deployment

### Linux/macOS

Execute the following command to run Presenton with default settings:

```bash
docker run -it --name presenton \
  -p 5000:80 \
  -v "./app_data:/app_data" \
  ghcr.io/presenton/presenton:latest
```

### Windows (PowerShell)

```powershell
docker run -it --name presenton `
  -p 5000:80 `
  -v "${PWD}\app_data:/app_data" `
  ghcr.io/presenton/presenton:latest
```

### Command Breakdown

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-it` | Interactive + TTY | Enables container logs in terminal |
| `--name presenton` | Container name | Identifies container for management |
| `-p 5000:80` | Port mapping | Maps host port 5000 to container port 80 [docker-compose.yml:9]() |
| `-v "./app_data:/app_data"` | Volume mount | Persists presentations, images, and configuration [docker-compose.yml:13]() |
| `ghcr.io/presenton/presenton:latest` | Image | Official Presenton Docker image |

After the container starts, the orchestrator script `start.js` [start.js:131]() initializes all services in sequence. Access the application at `http://localhost:5000`.

**Sources:** [README.md:191-210](), [Dockerfile:80-131](), [docker-compose.yml:1-13]()

---

## First Run Experience

On first access, Presenton displays the configuration interface. The behavior depends on the `CAN_CHANGE_KEYS` environment variable [start.js:17]() handled in the orchestrator:

### Configuration Modes

The following diagram maps the UI state to the backend configuration logic.

```mermaid
flowchart LR
    Access["User accesses<br/>http://localhost:5000"]
    
    CheckConfig{"CAN_CHANGE_KEYS [start.js:17]"}
    
    subgraph "Flexible Mode (default)"
        UIConfig["Configuration UI visible<br/>User can set LLM provider"]
        SaveConfig["setupUserConfigFromEnv()<br/>saves to userConfig.json"]
        UseAPI["Backend reads userConfig.json<br/>via USER_CONFIG_PATH"]
    end
    
    subgraph "Locked Mode"
        PresetConfig["Environment variables<br/>fixed at container start"]
        HiddenUI["Configuration UI disabled<br/>CAN_CHANGE_KEYS=false"]
    end
    
    Access --> CheckConfig
    CheckConfig -->|"!= 'false'"| UIConfig
    CheckConfig -->|"== 'false'"| PresetConfig
    
    UIConfig --> SaveConfig
    SaveConfig --> UseAPI
```

### Flexible Mode (Default)

When `CAN_CHANGE_KEYS` is not set to `"false"`, users configure LLM and image providers through the UI. Settings persist in `/app_data/userConfig.json` [start.js:23-24]().

The `setupUserConfigFromEnv` function [start.js:61-114]() merges environment variables with existing file configurations to ensure persistence across restarts.

### Locked Mode (Enterprise/Production)

When `CAN_CHANGE_KEYS="false"`, configuration UI options are restricted and settings are fixed at container start via environment variables passed to the Docker container [docker-compose.yml:16-46]().

**Sources:** [start.js:17-114](), [docker-compose.yml:14-46]()

---

## LLM Provider Quick Reference

Presenton supports multiple LLM providers. Set the `LLM` environment variable to select one:

| Provider | `LLM` Value | Required Environment Variables |
|----------|-------------|-------------------------------|
| OpenAI | `openai` | `OPENAI_API_KEY`, `OPENAI_MODEL` [docker-compose.yml:18-19]() |
| Google Gemini | `google` | `GOOGLE_API_KEY`, `GOOGLE_MODEL` [docker-compose.yml:20-21]() |
| Anthropic Claude | `anthropic` | `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` [docker-compose.yml:39-40]() |
| Ollama (Local) | `ollama` | `OLLAMA_MODEL`, `OLLAMA_URL` [docker-compose.yml:41-42]() |
| Custom OpenAI-Compatible | `custom` | `CUSTOM_LLM_URL`, `CUSTOM_LLM_API_KEY`, `CUSTOM_MODEL` [docker-compose.yml:44-46]() |

**Sources:** [start.js:68-87](), [docker-compose.yml:17-47]()

---

## Image Provider Quick Reference

The backend routes requests to the selected provider. Set the `IMAGE_PROVIDER` environment variable to select a service:

| Provider | `IMAGE_PROVIDER` Value | Required Environment Variables |
|----------|----------------------|-------------------------------|
| DALL-E 3 | `dall-e-3` | `OPENAI_API_KEY`, `DALL_E_3_QUALITY` [docker-compose.yml:52]() |
| GPT Image 1.5 | `gpt-image-1.5` | `OPENAI_API_KEY`, `GPT_IMAGE_1_5_QUALITY` [docker-compose.yml:53]() |
| Gemini Flash | `gemini_flash` | `GOOGLE_API_KEY` [docker-compose.yml:20]() |
| Pexels | `pexels` | `PEXELS_API_KEY` [docker-compose.yml:50]() |
| Pixabay | `pixabay` | `PIXABAY_API_KEY` [docker-compose.yml:51]() |
| ComfyUI | `comfyui` | `COMFYUI_URL`, `COMFYUI_WORKFLOW` [docker-compose.yml:59-60]() |

**Sources:** [start.js:88-105](), [docker-compose.yml:49-60]()

---

## Volume Persistence

The `/app_data` volume mount (configured as `APP_DATA_DIRECTORY` [Dockerfile:80]()) stores critical persistent data:

| Path in Container | Content | Purpose |
|-------------------|---------|---------|
| `/app_data/userConfig.json` | Configuration file | LLM/image provider settings [start.js:23]() |
| `/app_data/images/` | Generated images | Asset storage [Dockerfile:109]() |
| `/app_data/exports/` | PPTX/PDF files | Exported presentations [Dockerfile:109]() |
| `/app_data/uploads/` | Uploaded documents | Reference material [Dockerfile:109]() |
| `/app_data/mem0/` | Memory store | Long-term context for AI chat [docker-compose.yml:65]() |

**Sources:** [start.js:23-29](), [Dockerfile:80-110](), [docker-compose.yml:65]()

---

## Verification Steps

After starting the container, verify services are running:

### 1. Check Container Logs

```bash
docker logs presenton
```

Expected output includes:
- `Next.js started successfully` [start.js:167]()
- `FastAPI process started` (triggered via `spawn` [start.js:117]())
- `Nginx started successfully` [start.js:207]()

### 2. Access the Web Interface

Navigate to `http://localhost:5000` in your browser. Nginx routes traffic to the Next.js server [Dockerfile:128]().

### 3. Test API Availability

The API is accessible via Nginx which proxies to the FastAPI server [start.js:117]().

---

## Next Steps

Once Presenton is running, proceed to:

1. **[Installation](#2.1)** - Advanced deployment (GPU, local dev).
2. **[Configuration](#2.2)** - Detailed environment variable mapping.
3. **[Creating Your First Presentation](#2.3)** - Step-by-step UI guide.

**Sources:** [README.md:1-131]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.dev](Dockerfile.dev)
- [docker-compose.yml](docker-compose.yml)

</details>



This page provides detailed instructions for installing and running Presenton as a Docker container. It covers basic setup, volume mounting for persistent storage, port configuration, and GPU acceleration for local model inference.

For detailed configuration of environment variables and API keys, see [Configuration](). For information about the Docker container architecture and service orchestration, see [Docker Container Architecture]().

---

## Overview

Presenton is distributed as a single Docker image containing all required dependencies:
- **Base**: Python 3.11 slim (Debian Trixie) [Dockerfile:72-72]()
- **System packages**: Node.js 20, Nginx, LibreOffice, Tesseract OCR, and various Chromium/Puppeteer dependencies [Dockerfile:92-106]()
- **Python dependencies**: FastAPI, SQLModel, Mem0, spaCy (en_core_web_sm), and AI provider SDKs [Dockerfile:13-25]()
- **Frontend**: Next.js application (pre-built in standalone mode) [Dockerfile:122-125]()
- **Asset Bundles**: Document extraction runners (LiteParse) and presentation export binaries [Dockerfile:118-120]()

The container exposes port 80 internally, which is typically mapped to host port 5000 [Dockerfile:130-130]() [docker-compose.yml:9-9]().

**Sources:** [Dockerfile:1-131](), [Dockerfile.dev:1-74](), [docker-compose.yml:1-165]()

---

## System Requirements

### Minimum Requirements

| Component | Requirement |
|-----------|-------------|
| **Docker** | Docker 20.10+ with BuildKit support |
| **Host OS** | Linux, macOS, or Windows with WSL2 |
| **Memory** | 4 GB RAM minimum (8 GB recommended for OCR/Local LLMs) |
| **Storage** | 10 GB free disk space for image + app data + FastEmbed caches |
| **Ports** | Port 5000 (Web) and 1455 (Codex OAuth) [docker-compose.yml:9-11]() |

### GPU Requirements (Optional)

For local model inference with Ollama or high-performance image generation via ComfyUI:

| Component | Requirement |
|-----------|-------------|
| **GPU** | NVIDIA GPU with CUDA support |
| **Driver** | NVIDIA driver 525.60.13+ |
| **Toolkit** | NVIDIA Container Toolkit installed |
| **Docker Compose** | Support for `nvidia` driver reservations [docker-compose.yml:85-91]() |

**Sources:** [docker-compose.yml:80-96](), [Dockerfile:72-106]()

---

## Basic Installation

### Pull and Run Container

The simplest way to start Presenton is using the official image from the GitHub Container Registry:

**Linux/macOS (Bash/Zsh):**
```bash
docker run -it --name presenton -p 5000:80 -p 1455:1455 -v "./app_data:/app_data" ghcr.io/presenton/presenton:latest
```

**Windows (PowerShell):**
```bash
docker run -it --name presenton -p 5000:80 -p 1455:1455 -v "${PWD}\app_data:/app_data" ghcr.io/presenton/presenton:latest
```

### Command Breakdown

| Flag | Purpose |
|------|---------|
| `-it` | Interactive mode with TTY (allows Ctrl+C to stop) |
| `--name presenton` | Names the container for easy reference |
| `-p 5000:80` | Maps host port 5000 to container port 80 (Nginx) [docker-compose.yml:9-9]() |
| `-p 1455:1455` | Required for Codex OAuth callback redirects [docker-compose.yml:11-11]() |
| `-v "./app_data:/app_data"` | Mounts local directory for persistent storage [docker-compose.yml:12-13]() |

### Service Orchestration

The container entrypoint is `start.js`, which manages the lifecycle of all internal services [Dockerfile:131-131]().

**Container Service Architecture**
```mermaid
graph TD
    subgraph "Docker_Container_Runtime"
        Entry["start.js (Node Orchestrator)"]
        Nginx["nginx (Port 80)"]
        FastAPI["fastapi (Port 8000)"]
        NextJS["next.js (Port 3000)"]
        Ollama["ollama (Port 11434)"]
        MCP["mcp_server.py (Port 8001)"]
        
        Entry -->|spawn| Nginx
        Entry -->|spawn| FastAPI
        Entry -->|spawn| NextJS
        Entry -->|spawn| MCP
        Entry -->|spawn_if_START_OLLAMA| Ollama
    end
    
    User["User Browser"] -->|":5000"| Nginx
    Nginx -->|"/api/v1"| FastAPI
    Nginx -->|"/"| NextJS
    Nginx -->|"/mcp"| MCP
```

**Sources:** [Dockerfile:131-131](), [docker-compose.yml:1-165](), [start.js:1-210]()

---

## Persistent Storage

### Volume Mounting

The `/app_data` directory is the primary location for persistent storage. The container initializes several subdirectories here at runtime to handle assets and database files [Dockerfile:109-110]().

**Data Persistence Architecture**
```mermaid
graph TB
    subgraph "Host_Machine"
        HostDir["./app_data/"]
    end

    subgraph "Container_File_System"
        AppData["/app_data/ (APP_DATA_DIRECTORY)"]
        Config["user_config.json"]
        Mem0["mem0/ (Vector Store)"]
        Images["images/ (Generated Assets)"]
        Uploads["uploads/ (Source Docs)"]
        Exports["exports/ (PPTX/PDF)"]
    end

    HostDir -.->|"-v mount"| AppData
    AppData --- Config
    AppData --- Mem0
    AppData --- Images
    AppData --- Uploads
    AppData --- Exports
```

**Key Data Paths:**
- **Base Path**: `/app_data` [Dockerfile:80-80]()
- **Vector Memory**: `/app_data/mem0` [docker-compose.yml:65-65]()
- **Asset Directories**: `images`, `uploads`, `exports`, `fonts`, `pptx-to-html` [Dockerfile:109-110]()

**Sources:** [Dockerfile:80-110](), [docker-compose.yml:12-13](), [docker-compose.yml:65-65]()

---

## GPU Acceleration for Ollama

### Running with GPU Support

To utilize a local GPU for LLM inference or image generation, use the `production-gpu` profile in `docker-compose.yml`. This requires the NVIDIA Container Toolkit.

**Using Docker Compose:**
```bash
docker compose up production-gpu
```

The configuration includes the necessary device reservations for the NVIDIA driver [docker-compose.yml:85-91](). By default, Ollama integration is disabled unless `START_OLLAMA` is set to `true` [Dockerfile:90-90]().

**Sources:** [docker-compose.yml:80-91](), [Dockerfile:90-90]()

---

## Configuration via Environment Variables

The container can be pre-configured using environment variables. These variables are used by `start.js` to initialize the system state and by the FastAPI backend to route LLM requests.

### Common Configuration Keys

| Category | Variable | Description |
|----------|----------|-------------|
| **Database** | `MIGRATE_DATABASE_ON_STARTUP` | Runs SQLModel migrations on boot [docker-compose.yml:15-15]() |
| **Memory** | `MEM0_ENABLED` | Enables/Disables vector memory system [docker-compose.yml:64-64]() |
| **Extraction** | `LITEPARSE_DPI` | Resolution for document extraction [docker-compose.yml:71-71]() |
| **Auth** | `AUTH_USERNAME` / `AUTH_PASSWORD` | Basic authentication credentials [docker-compose.yml:75-76]() |

**Sources:** [docker-compose.yml:14-79](), [Dockerfile:80-90]()

---

## Verification and Troubleshooting

### Verifying Service Health

Check the container logs to ensure the orchestrator has successfully started all components:
```bash
docker logs -f presenton
```

### FastEmbed Cache
The image comes pre-warmed with FastEmbed caches for icon search and Mem0 to avoid runtime downloads [Dockerfile:26-29](). If you see errors regarding `en_core_web_sm`, ensure the container has write access to the volume, as spaCy may attempt to verify the model at runtime [Dockerfile:21-25]().

### Port Conflicts
If port 5000 is occupied, modify the port mapping in your `docker run` command or `docker-compose.yml` [docker-compose.yml:8-9]():
```bash
# Map host port 8080 to container port 80
-p 8080:80
```

**Sources:** [Dockerfile:21-29](), [docker-compose.yml:8-9](), [Dockerfile:131-131]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page documents Presenton's configuration system, including environment variables, the JSON-based persistence layer, and the mechanisms for managing LLM and image provider settings. It covers both Docker deployment configuration and runtime configuration management via the `start.js` orchestrator and FastAPI middleware.

For installation instructions and Docker setup, see [Installation](#2.1). For LLM provider integration details and usage patterns, see [Multi-Provider Architecture](#4.1).

---

## Configuration Architecture

Presenton uses a hierarchical configuration system that combines environment variables with an optional JSON configuration file (`userConfig.json`). This file is managed by the `start.js` script during boot and updated by the Next.js API at runtime.

### Configuration Loading and Persistence Flow

```mermaid
flowchart TB
    subgraph "Initialization_Phase_(Node.js)"
        Env["process.env (Docker/Shell)"]
        StartJS["start.js: setupUserConfigFromEnv()"]
        UserConfigPath["userConfig.json (APP_DATA_DIRECTORY)"]
        
        Env --> StartJS
        UserConfigPath -- "Read Existing" --> StartJS
        StartJS -- "Merge & Write" --> UserConfigPath
    end

    subgraph "Runtime_Phase_(FastAPI)"
        Middleware["UserConfigEnvUpdateMiddleware<br/>(servers/fastapi/api/middlewares.py)"]
        UpdateEnv["update_env_with_user_config()"]
        GetUC["get_user_config()"]
        SetEnv["set_*_env() functions<br/>(servers/fastapi/utils/set_env.py)"]
        OS_ENV["os.environ"]

        Middleware --> GetUC
        GetUC -- "Read File" --> UserConfigPath
        GetUC --> UpdateEnv
        UpdateEnv --> SetEnv
        SetEnv --> OS_ENV
    end

    subgraph "UI_Configuration_(Next.js)"
        UI["LLMSelection.tsx Component"]
        NextAPI["POST /api/user-config/route.ts"]
        
        UI -- "User Input" --> NextAPI
        NextAPI -- "Atomic Write" --> UserConfigPath
    end

    OS_ENV --> Services["Backend Services<br/>(LLMProvider, ImageGenerationService)"]
```

**Sources:** [servers/fastapi/utils/user_config.py:71-136](), [servers/fastapi/utils/set_env.py:1-127](), [servers/nextjs/app/api/user-config/route.ts:29-102]()

---

## Environment Variables Reference

All environment variables can be set during Docker container startup. The system distinguishes between system-level variables and provider-specific credentials.

### System Control Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `CAN_CHANGE_KEYS` | boolean | `true` | If `false`, disables UI configuration and the `/api/user-config` POST endpoint. [servers/nextjs/app/api/user-config/route.ts:6-14]() |
| `APP_DATA_DIRECTORY` | string | `/app_data` | Persistent volume path for `userConfig.json` and generated assets. [servers/fastapi/utils/get_env.py:12-13]() |
| `TEMP_DIRECTORY` | string | `/tmp/presenton` | Temporary file storage location. [servers/fastapi/utils/get_env.py:16-17]() |
| `USER_CONFIG_PATH` | string | N/A | Absolute path to the `userConfig.json` file. [servers/nextjs/app/api/user-config/route.ts:5-5]() |
| `DATABASE_URL` | string | N/A | Connection string for SQLModel. [servers/fastapi/utils/get_env.py:138-139]() |
| `MIGRATE_DATABASE_ON_STARTUP` | boolean | `true` | Triggers Alembic migrations on container start. [servers/fastapi/utils/get_env.py:143-144]() |
| `DISABLE_ANONYMOUS_TRACKING` | boolean | `false` | Opt-out of telemetry. [.github/workflows/test-all.yml:57-57]() |

**Sources:** [servers/fastapi/utils/get_env.py:4-21](), [servers/nextjs/app/api/user-config/route.ts:5-14](), [.github/workflows/test-all.yml:51-59]()

### LLM Provider Selection

| Variable | Type | Required | Description |
|----------|------|----------|-------------|
| `LLM` | enum | Yes | Provider: `openai`, `google`, `anthropic`, `ollama`, `custom`, or `codex`. [servers/fastapi/utils/get_env.py:24-25]() |

### Provider Configuration Variables

| Provider | Key Variable | Model Variable | Additional Variables |
|----------|--------------|----------------|----------------------|
| **OpenAI** | `OPENAI_API_KEY` | `OPENAI_MODEL` | `WEB_GROUNDING` |
| **Google** | `GOOGLE_API_KEY` | `GOOGLE_MODEL` | `WEB_GROUNDING` |
| **Anthropic** | `ANTHROPIC_API_KEY` | `ANTHROPIC_MODEL` | `EXTENDED_REASONING` |
| **Ollama** | `OLLAMA_URL` | `OLLAMA_MODEL` | `USE_CUSTOM_URL` |
| **Custom** | `CUSTOM_LLM_API_KEY` | `CUSTOM_MODEL` | `CUSTOM_LLM_URL`, `TOOL_CALLS` |
| **Codex** | N/A (OAuth) | `CODEX_MODEL` | `CODEX_ACCESS_TOKEN` |

**Sources:** [servers/fastapi/utils/get_env.py:28-69](), [servers/fastapi/models/user_config.py:5-57](), [servers/nextjs/utils/providerConstants.ts:95-135]()

---

## Image Provider Configuration

Presenton supports multiple image generation strategies, including AI-generated, stock photos, and local ComfyUI workflows.

### Provider Selection Logic

The `ImageGenerationService` selects a generation function based on the `IMAGE_PROVIDER` environment variable.

```mermaid
graph TD
    Service["ImageGenerationService (backend)"]
    GetFunc["get_image_gen_func()"]
    
    Service --> GetFunc
    GetFunc -->|is_pixabay_selected| Pixabay["get_image_from_pixabay"]
    GetFunc -->|is_pixels_selected| Pexels["get_image_from_pexels"]
    GetFunc -->|is_dalle3_selected| Dalle["generate_image_openai_dalle3"]
    GetFunc -->|is_comfyui_selected| Comfy["generate_image_comfyui"]
    GetFunc -->|is_gemini_flash_selected| Gemini["generate_image_gemini_flash"]
    GetFunc -->|is_gpt_image_1_5_selected| GPT["generate_image_openai_gpt_image_1_5"]
```

**Sources:** [servers/fastapi/services/image_generation_service.py:32-56](), [servers/fastapi/utils/image_provider.py:13-38]()

### Image Provider Variables

| Variable | Provider Scope | Description |
|----------|----------------|-------------|
| `IMAGE_PROVIDER` | Global | One of: `pexels`, `pixabay`, `dall-e-3`, `gpt-image-1.5`, `gemini_flash`, `nanobanana_pro`, `comfyui`. [servers/nextjs/utils/providerConstants.ts:29-93]() |
| `PEXELS_API_KEY` | Pexels | API key for Pexels stock photos. [servers/fastapi/utils/get_env.py:72-73]() |
| `PIXABAY_API_KEY` | Pixabay | API key for Pixabay stock photos. [servers/fastapi/utils/get_env.py:84-85]() |
| `COMFYUI_URL` | ComfyUI | Server URL (e.g., `http://127.0.0.1:8188`). [servers/fastapi/utils/get_env.py:104-105]() |
| `COMFYUI_WORKFLOW` | ComfyUI | JSON workflow string. [servers/fastapi/utils/get_env.py:108-109]() |
| `DALL_E_3_QUALITY` | DALL-E 3 | `standard` or `hd`. [servers/fastapi/utils/get_env.py:113-114]() |
| `GPT_IMAGE_1_5_QUALITY` | GPT Image | `low`, `medium`, or `high`. [servers/fastapi/utils/get_env.py:118-119]() |
| `DISABLE_IMAGE_GENERATION` | Global | If `true`, skips all image generation calls. [.github/workflows/test-all.yml:58-58]() |

**Sources:** [servers/fastapi/utils/get_env.py:72-119](), [servers/nextjs/utils/providerConstants.ts:29-93](), [.github/workflows/test-all.yml:51-59]()

---

## Configuration Management System

### FastAPI Configuration Synchronization

The backend ensures that environment variables are always in sync with the persisted `userConfig.json` through utility functions that read from the file and update the `os.environ` context.

- **get_user_config()**: Reads `userConfig.json` and merges it with existing environment variables to create a unified `UserConfig` model. [servers/fastapi/utils/user_config.py:71-136]()
- **update_env_with_user_config()**: Iterates through the config and calls specific `set_*_env` functions to update the process environment. [servers/fastapi/utils/user_config.py:139-182]()
- **Availability Check**: The system validates that provided API keys and models are reachable before generation starts. [servers/fastapi/utils/model_availability.py:39-154]()

### Next.js User Config API

The frontend interacts with configuration through `servers/nextjs/app/api/user-config/route.ts`.

- **GET**: Returns the current parsed JSON from `userConfig.json` if `CAN_CHANGE_KEYS` is enabled. [servers/nextjs/app/api/user-config/route.ts:8-27]()
- **POST**: Merges new user-provided values with the existing configuration and writes them back to disk using `fs.writeFileSync`. [servers/nextjs/app/api/user-config/route.ts:29-102]()

### UI Validation Logic

The `LLMSelection` component uses `getLLMConfigValidationError` to ensure the system remains in a valid state.

```mermaid
flowchart LR
    Config["LLMConfig Object"]
    Val["getLLMConfigValidationError()"]
    Result{"Valid?"}
    Save["Enable Save Button"]
    Error["Show Validation Error"]

    Config --> Val
    Val --> Result
    Result -->|Yes| Save
    Result -->|No| Error
```

**Validation Rules:**
- **OpenAI**: Requires `OPENAI_API_KEY` and `OPENAI_MODEL`. [servers/nextjs/utils/storeHelpers.ts:25-31]()
- **Ollama**: Requires `OLLAMA_URL` and `OLLAMA_MODEL`. [servers/nextjs/utils/storeHelpers.ts:46-52]()
- **ComfyUI**: Requires `COMFYUI_URL`. [servers/nextjs/utils/storeHelpers.ts:100-104]()
- **Image Providers**: If enabled, must have corresponding keys (e.g., `PEXELS_API_KEY` for Pexels). [servers/nextjs/utils/storeHelpers.ts:68-108]()

**Sources:** [servers/nextjs/utils/storeHelpers.ts:12-111](), [servers/nextjs/components/LLMSelection.tsx:87-105]()

---

## Configuration Examples

### Locked Mode (Enterprise)
Disables the configuration UI entirely by setting `CAN_CHANGE_KEYS` to `false`.

```bash
docker run -p 5000:80 \
  -e CAN_CHANGE_KEYS=false \
  -e LLM=openai \
  -e OPENAI_API_KEY=sk-xxxx \
  -e OPENAI_MODEL=gpt-4o \
  -v ./app_data:/app_data \
  presenton:latest
```

**Sources:** [servers/nextjs/app/api/user-config/route.ts:6-14](), [servers/fastapi/utils/model_availability.py:40-41]()

### Custom LLM Endpoint
Configure an OpenAI-compatible custom endpoint (e.g., vLLM or LiteLLM).

```bash
docker run -p 5000:80 \
  -e LLM=custom \
  -e CUSTOM_LLM_URL=https://my-proxy.internal/v1 \
  -e CUSTOM_LLM_API_KEY=secret-token \
  -e CUSTOM_MODEL=llama-3-70b \
  -v ./app_data:/app_data \
  presenton:latest
```

**Sources:** [servers/fastapi/utils/model_availability.py:97-111](), [servers/nextjs/utils/storeHelpers.ts:53-59]()

---

# Page: Creating Your First Presentation

# Creating Your First Presentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [README.md](README.md)

</details>



## Purpose and Scope

This guide provides a step-by-step tutorial for creating your first presentation using Presenton. It covers the web UI workflow and the programmatic API usage. For installation instructions, see [Installation](2.1). For configuring LLM and image providers, see [Configuration](2.2). For details on the generation pipeline internals, see [Presentation Generation](5).

---

## Prerequisites

Before creating a presentation, ensure:
- Presenton is running and accessible at `http://localhost:5000` (or your configured port) [[README.md:145-152]]().
- At least one LLM provider is configured (OpenAI, Gemini, Anthropic, Ollama, etc.) [[README.md:30-31]]().
- Optionally, an image provider is configured for slide images [[README.md:122-123]]().

---

## Method 1: Using the Web UI

### Overview: UI Generation Workflow

The generation workflow starts at the `/upload` route, managed by the `UploadPage` component [[servers/nextjs/app/(presentation-generator)/upload/page.tsx:44-60]]().

```mermaid
flowchart TB
    Start["User visits /upload"]
    
    subgraph "Step 1: Configuration"
        Config["Configure settings in UploadPage"]
        Slides["Select slide count via SlideCountSelect"]
        Language["Select language via LanguageSelect"]
        Advanced["Set tone, verbosity, and custom instructions"]
    end
    
    subgraph "Step 2: Input Content"
        Prompt["Enter prompt in PromptInput"]
        Upload["Upload documents via SupportingDoc"]
        HasDocs{"Documents uploaded?"}
    end
    
    subgraph "Step 3: Processing & Generation"
        UploadAPI["POST /api/v1/ppt/files/upload"]
        DecomposeAPI["POST /api/v1/ppt/files/decompose"]
        CreateAPI["POST /api/v1/ppt/presentation/create"]
    end
    
    subgraph "Step 4: Output"
        StreamGen["SSE Streaming of Slide Content"]
        PresentationPage["View & Edit in PresentationPage"]
    end
    
    Start --> Config
    Config --> Slides
    Slides --> Language
    Language --> Advanced
    Advanced --> Prompt
    Prompt --> Upload
    Upload --> HasDocs
    
    HasDocs -->|"Yes"| UploadAPI
    UploadAPI --> DecomposeAPI
    DecomposeAPI --> CreateAPI
    
    HasDocs -->|"No"| CreateAPI
    
    CreateAPI --> StreamGen
    StreamGen --> PresentationPage
```

**Sources:** [[servers/nextjs/app/(presentation-generator)/upload/components/UploadPage.tsx:95-178]](), [[servers/nextjs/app/(presentation-generator)/upload/components/ConfigurationSelects.tsx:33-131]](), [[servers/nextjs/app/(presentation-generator)/upload/components/SupportingDoc.tsx:48-139]]()

---

### Step 1: Configure Presentation Settings

Navigate to `/upload` to access the `UploadPage` component. This page provides the interface for defining the presentation's structure and metadata [[servers/nextjs/app/(presentation-generator)/upload/page.tsx:44-58]]().

#### Basic Configuration
The `ConfigurationSelects` component handles primary generation parameters [[servers/nextjs/app/(presentation-generator)/upload/components/ConfigurationSelects.tsx:33-36]]().

| Setting | Component | Description |
|---------|-----------|-------------|
| **Slide Count** | `SlideCountSelect` | Select from preset options (5-20) or enter a custom integer [[servers/nextjs/app/(presentation-generator)/upload/components/ConfigurationSelects.tsx:41-60]](). |
| **Language** | `LanguageSelect` | Select the target language (e.g., English, Spanish, French) with search functionality [[servers/nextjs/app/(presentation-generator)/upload/components/ConfigurationSelects.tsx:136-161]](). |

#### Advanced Settings
Users can also configure the `ToneType` (Professional, Casual, etc.) and `VerbosityType` to control the AI's writing style [[servers/nextjs/app/(presentation-generator)/upload/components/ConfigurationSelects.tsx:8-10]]().

**Sources:** [[servers/nextjs/app/(presentation-generator)/upload/components/ConfigurationSelects.tsx:1-170]]()

---

### Step 2: Provide Content

#### Option A: Text Prompt
The `PromptInput` component provides a `Textarea` for users to describe their presentation topic in natural language [[servers/nextjs/app/(presentation-generator)/upload/components/PromptInput.tsx:9-31]]().

#### Option B: Supporting Documents
The `SupportingDoc` component allows users to drag and drop or browse for files [[servers/nextjs/app/(presentation-generator)/upload/components/SupportingDoc.tsx:157-177]](). Supported formats include:
- **PDF** (`.pdf`) [[servers/nextjs/app/(presentation-generator)/upload/components/SupportingDoc.tsx:14]]()
- **Text** (`.txt`) [[servers/nextjs/app/(presentation-generator)/upload/components/SupportingDoc.tsx:15]]()
- **PowerPoint** (`.pptx`) [[servers/nextjs/app/(presentation-generator)/upload/components/SupportingDoc.tsx:16]]()
- **Word** (`.docx`) [[servers/nextjs/app/(presentation-generator)/upload/components/SupportingDoc.tsx:17]]()

**Sources:** [[servers/nextjs/app/(presentation-generator)/upload/components/SupportingDoc.tsx:1-46]](), [[servers/nextjs/app/(presentation-generator)/upload/components/PromptInput.tsx:1-32]]()

---

### Step 3: Generation and Real-time Feedback

When the user clicks "Generate", the system initiates the generation pipeline. The UI uses an `OverlayLoader` to provide visual feedback during long-running processes [[servers/nextjs/components/ui/overlay-loader.tsx:16-24]]().

#### Data Flow to Code Entities

```mermaid
graph LR
    subgraph "Frontend (Next.js)"
        UI["UploadPage.tsx"]
        Store["Redux State (presentationGeneration)"]
        Tracker["mixpanel.ts"]
    end

    subgraph "API Operations"
        UploadCall["Upload_Upload_Documents_API_Call"]
        CreateCall["Upload_Create_Presentation_API_Call"]
        StreamCall["Presentation_Stream_API_Call"]
    end

    UI --> Tracker
    Tracker -- "trackEvent" --> UploadCall
    UI --> CreateCall
    CreateCall --> Store
    Store --> StreamCall
```

The system tracks these milestones via Mixpanel, specifically `Upload_Create_Presentation_API_Call` and `Presentation_Stream_API_Call` [[servers/nextjs/utils/mixpanel.ts:40-18]]().

**Sources:** [[servers/nextjs/components/ui/overlay-loader.tsx:1-84]](), [[servers/nextjs/utils/mixpanel.ts:7-54]]()

---

### Step 4: Exporting Results

Once generated, the presentation can be exported via the `Header` component [[servers/nextjs/app/(presentation-generator)/(dashboard)/dashboard/components/Header.tsx:8-31]]().

| Format | Mixpanel Event Tracking |
|--------|-------------------------|
| **PDF** | `Header_Export_PDF_Button_Clicked` [[servers/nextjs/utils/mixpanel.ts:20]]() |
| **PPTX** | `Header_Export_PPTX_Button_Clicked` [[servers/nextjs/utils/mixpanel.ts:21]]() |

**Sources:** [[servers/nextjs/app/(presentation-generator)/(dashboard)/dashboard/components/Header.tsx:1-31]](), [[servers/nextjs/utils/mixpanel.ts:20-25]]()

---

## Method 2: Using the API

For programmatic generation, users can interact with the FastAPI backend directly using the endpoints defined in the system architecture.

### API Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as External Client
    participant API as FastAPI Backend
    participant LLM as LLM Provider (OpenAI/Ollama)

    Client->>API: POST /api/v1/ppt/presentation/create
    API->>LLM: Generate Outline
    LLM-->>API: Outline JSON
    API-->>Client: presentation_id
    
    Client->>API: GET /api/v1/ppt/presentation/stream/{presentation_id}
    loop Slide Generation
        API->>LLM: Generate Slide Content
        LLM-->>API: Content
        API-->>Client: Server-Sent Event (SSE)
    end
```

**Sources:** [[servers/nextjs/utils/mixpanel.ts:17-18]](), [[README.md:113-128]]()

### Key API Endpoints Reference

- **Create Presentation:** Initiates the generation process. Tracked as `Upload_Create_Presentation_API_Call` [[servers/nextjs/utils/mixpanel.ts:40]]().
- **Stream Content:** Establishes an SSE connection for real-time slide delivery. Tracked as `Presentation_Stream_API_Call` [[servers/nextjs/utils/mixpanel.ts:18]]().
- **Export PPTX:** Converts the internal model to a downloadable `.pptx` file. Tracked as `Header_ExportAsPPTX_API_Call` [[servers/nextjs/utils/mixpanel.ts:25]]().

**Sources:** [[servers/nextjs/utils/mixpanel.ts:1-54]](), [[README.md:116-117]]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)

</details>



This document provides a comprehensive overview of Presenton's system architecture, describing how major components interact to deliver AI-powered presentation generation. It covers the deployment structure, application layers, inter-component communication patterns, and key architectural decisions.

For detailed information about specific subsystems, see:
- [System Overview](#3.1) — High-level architecture showing Docker container, service layers, and external dependencies.
- [Docker Container Architecture](#3.2) — Explain the Docker setup, start.js orchestration, Nginx routing, and deployment modes.
- [Backend Services (FastAPI)](#3.3) — Document FastAPI service architecture, routers, middleware, and service layer.
- [Frontend Application (Next.js)](#3.4) — Explain Next.js application structure, component hierarchy, routing, and state management.
- [Database Architecture](#3.5) — Document SQLModel schemas, database tables, and ChromaDB integration.
- [Configuration Management System](#3.6) — Explain environment variables, user_config.json, and UserConfigEnvUpdateMiddleware.

---

## System Overview

Presenton is architected as a single Docker container running a multi-service stack. The system follows a three-tier pattern with clear separation between presentation (Next.js), application logic (FastAPI), and data (SQL + ChromaDB).

### System Component Relationship
```mermaid
graph TB
    subgraph Docker["Docker Container (Port 80)"]
        subgraph EntryLayer["Entry Layer"]
            Nginx["Nginx<br/>/etc/nginx/nginx.conf"]
        end
        
        subgraph ApplicationLayer["Application Layer"]
            NextJS["Next.js<br/>servers/nextjs/"]
            FastAPI["FastAPI<br/>servers/fastapi/"]
            MCP["MCP Server<br/>mcp_server.py"]
        end
        
        subgraph ServiceLayer["Service Layer"]
            LLMClient["LLMClient<br/>services/llm_client.py"]
            ImageGenService["ImageGenerationService<br/>services/image_generation_service.py"]
            DocLoader["DocumentsLoader<br/>services/documents_loader.py"]
            Mem0["Mem0OSSMemory<br/>services/mem0_oss_memory.py"]
        end
        
        subgraph DataLayer["Data Layer"]
            SQLModel["SQLModel<br/>SQLite/Postgres"]
            ChromaDB["ChromaDB<br/>Vector Store"]
            AppData["/app_data<br/>File Storage"]
        end
        
        StartJS["start.js<br/>Orchestrator"]
        Ollama["Ollama<br/>Local LLM"]
    end
    
    subgraph External["External Services"]
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Google["Google GenAI"]
        ImageProviders["Image Providers<br/>DALL-E/Pexels/ComfyUI"]
    end
    
    User["Client Browser"] --> Nginx
    
    Nginx -->|"/"| NextJS
    Nginx -->|"/api/v1/"| FastAPI
    Nginx -->|"/mcp/"| MCP
    
    NextJS -->|"REST API"| FastAPI
    
    FastAPI --> LLMClient
    FastAPI --> ImageGenService
    FastAPI --> DocLoader
    FastAPI --> Mem0
    
    FastAPI --> SQLModel
    FastAPI --> ChromaDB
    FastAPI --> AppData
    
    LLMClient -.->|"Provider Selection"| OpenAI
    LLMClient -.->|"Provider Selection"| Anthropic
    LLMClient -.->|"Provider Selection"| Google
    LLMClient --> Ollama
    
    ImageGenService -.-> ImageProviders
    
    StartJS -.->|"spawn()"| FastAPI
    StartJS -.->|"spawn()"| NextJS
    StartJS -.->|"spawn()"| Nginx
    StartJS -.->|"spawn()"| Ollama
    StartJS -.->|"spawn()"| MCP
```

**Sources:** [Dockerfile:72-131](), [docker-compose.yml:1-163](), [nginx.conf:1-100]()

---

## Component Layers

### Entry Layer: Nginx Reverse Proxy

Nginx acts as the primary entry point at port 80, routing traffic to internal services based on path prefixes. It handles proxying for the frontend, backend, and specialized MCP services.

| URL Pattern | Target Service | Port | Purpose |
|-------------|---------------|------|---------|
| `/api/v1/*` | FastAPI | 8000 | Core Backend API |
| `/mcp/*` | MCP Server | 8001 | Model Context Protocol API |
| `/app_data/*`| File System | N/A | Persistent user assets (images, exports) |
| `/*` | Next.js | 3000 | Frontend Application |

**Sources:** [nginx.conf:1-100](), [Dockerfile:130-131]()

### Application Layer: Frontend and Backend

#### FastAPI Backend
The FastAPI application serves as the core business logic layer. It manages the generation pipeline, document processing, and the memory layer.
- **Service Integration**: Orchestrates communication between LLM providers and internal data services.
- **Memory Layer**: Integrates with `mem0` for long-term memory and context management [docker-compose.yml:64-70]().
- **Document Extraction**: Utilizes `liteparse` and `tesseract-ocr` for processing user-uploaded documents [Dockerfile:79-106]().

#### Next.js Frontend
The Next.js application provides the interactive editor and dashboard.
- **Standalone Build**: The production image uses the Next.js standalone output for minimal footprint [Dockerfile:122-124]().
- **Environment**: Configured via `NEXT_PUBLIC_FAST_API` and `NEXT_PUBLIC_URL` [.github/workflows/test-all.yml:89-90]().

**Sources:** [Dockerfile:122-124](), [docker-compose.yml:1-163](), [.github/workflows/test-all.yml:89-90]()

### Service Layer: Business Logic Components

The backend orchestrates several specialized services to handle the presentation lifecycle.

| Service | Responsibility |
|---------|----------------|
| `LLMClient` | Unified interface for providers like OpenAI, Anthropic, Google, and Ollama [docker-compose.yml:17-46](). |
| `ImageGenerationService` | Strategy-based image generation including DALL-E 3, Pexels, and ComfyUI [docker-compose.yml:49-60](). |
| `DocumentsLoader` | Extraction of content using LiteParse and OCR [Dockerfile:79-106](). |
| `Mem0 Service` | Vector-based memory for context-aware generation [docker-compose.yml:61-70](). |

**Sources:** [docker-compose.yml:17-70](), [Dockerfile:79-106]()

### Data Layer: Persistence and Storage

Presenton manages data across three main categories, primarily residing in the `/app_data` volume.

| Storage Type | Location | Purpose |
|--------------|----------|---------|
| **SQL DB** | `/app_data/` | Stores presentation metadata, slide content, and chat history. |
| **Vector DB**| `/app_data/mem0` | Stores document embeddings and conversation context [docker-compose.yml:65](). |
| **File System**| `/app_data/` | Stores `user_config.json`, generated images, and exports [Dockerfile:109-110](). |

**Sources:** [docker-compose.yml:12-13](), [docker-compose.yml:65](), [Dockerfile:109-110]()

---

## Deployment Architecture

### Orchestration: start.js

The `start.js` script acts as the system supervisor within the Docker container.
1. **Service Spawning**: Launches FastAPI, Next.js, Nginx, and optionally Ollama [Dockerfile:131]().
2. **GPU Support**: The `production-gpu` profile enables NVIDIA driver reservations for local LLM acceleration [docker-compose.yml:80-91]().
3. **Local LLM**: If `START_OLLAMA` is true, the orchestrator manages the local Ollama instance [docker-compose.yml:43]().

**Sources:** [start.js:1-212](), [Dockerfile:131](), [docker-compose.yml:80-91]()

### Configuration Flow

The system uses a hybrid configuration model where environment variables are merged with a persistent JSON file.

```mermaid
graph LR
    Env["Environment Variables<br/>(Docker/Compose)"]
    JSON["user_config.json<br/>(/app_data/)"]
    FastAPI["FastAPI Context"]
    NextJS["Next.js Context"]

    Env -->|Initialization| JSON
    JSON -->|Dynamic Update| FastAPI
    Env -->|Build Time| NextJS
```

**Sources:** [docker-compose.yml:14-78](), [Dockerfile:80-90]()

---

## Development vs Production

Presenton supports two primary deployment modes:

- **Standard Production**: Optimized for resource efficiency using pre-built standalone components [Dockerfile:72-131]().
- **GPU Production**: Includes NVIDIA container toolkit reservations for high-performance local inference via Ollama [docker-compose.yml:80-91]().
- **CI/CD Testing**: Automated workflows validate both the FastAPI backend and Next.js frontend across Python 3.11 and Node 20 environments [.github/workflows/test-all.yml:1-104]().

**Sources:** [Dockerfile:1-131](), [docker-compose.yml:1-163](), [.github/workflows/test-all.yml:1-104]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/README.md](.github/workflows/README.md)
- [Dockerfile](Dockerfile)

</details>



This document provides a high-level architectural overview of Presenton, showing how the Docker container, service layers, external dependencies, and storage components fit together. For detailed information about specific subsystems, see [Docker Container Architecture](#3.2), [Backend Services (FastAPI)](#3.3), [Frontend Application (Next.js)](#3.4), [Database Architecture](#3.5), and [Configuration Management System](#3.6).

## Architecture Summary

Presenton is deployed as a single Docker container that encapsulates a complete presentation generation system. The architecture follows a layered pattern with clear separation between the presentation layer (Next.js), business logic layer (FastAPI), and data layer (SQLModel + ChromaDB).

**Key Characteristics:**
- **Single Container Deployment**: All services run within one Docker image for simplified deployment [Dockerfile:1-131]().
- **Multi-Stage Build**: Uses specialized builders for FastAPI, Next.js, and static assets to minimize the final runtime image size [Dockerfile:3-72]().
- **Reverse Proxy Pattern**: Nginx routes requests to appropriate backend services [nginx.conf:1-100]().
- **Orchestration**: A Node.js-based `start.js` script manages the lifecycle of multiple internal processes [start.js:1-131]().
- **Asset Management**: Integrated system for document extraction using `@llamaindex/liteparse` and image processing with `sharp` [Dockerfile:57-69]().
- **Stateful Storage**: Persistent data stored in `/app_data` volume mount [Dockerfile:80]().

## Container Components

The Docker container includes the following system-level dependencies installed on a Python 3.11 slim base image:

| Component | Purpose | Version/Source |
|-----------|---------|---------|
| Python | Backend runtime | 3.11 [Dockerfile:72]() |
| Node.js | Frontend runtime and build tooling | 20.x [Dockerfile:104-105]() |
| Nginx | Reverse proxy and static file serving | Latest [Dockerfile:93]() |
| Ollama | Local LLM inference engine (Optional) | [Dockerfile:90]() |
| Tesseract OCR | Text extraction from images | [Dockerfile:101]() |
| LibreOffice | Document format conversion | [Dockerfile:100]() |
| ImageMagick | Image manipulation | [Dockerfile:93]() |

**Sources:** [Dockerfile:72-106](), [start.js:1-131]()

## System Layer Diagram

This diagram bridges the natural language concept of "Services" to the specific code entities that manage them.

```mermaid
graph TB
    subgraph Docker["Docker Container (Port 80)"]
        Nginx["Nginx<br/>nginx.conf"]
        
        subgraph AppLayer["Application Layer"]
            FastAPI["FastAPI Backend<br/>servers/fastapi/"]
            NextJS["Next.js Frontend<br/>servers/nextjs/"]
            StartJS["start.js<br/>Node Orchestrator"]
        end
        
        subgraph ServiceLayer["Specialized Services"]
            MCP["MCP Server<br/>servers/fastapi/mcp_server.py"]
            LiteParse["LiteParse Runner<br/>liteparse_runner.mjs"]
            ExportPkg["Export Package<br/>presentation-export/"]
        end
        
        subgraph DataLayer["Data Layer"]
            SQLModel["SQLModel ORM<br/>servers/fastapi/models/"]
            ChromaDB["ChromaDB / Vector Store<br/>chroma/"]
        end
        
        subgraph Storage["Persistent Storage"]
            AppData["/app_data<br/>Volume Mount"]
            UserConfig["user_config.json<br/>Configuration Store"]
        end
    end
    
    subgraph External["External Services"]
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Google["Google GenAI API"]
        Ollama["Local Ollama"]
        StockProviders["Pexels / Pixabay"]
    end
    
    Client["HTTP Client"] --> Nginx
    
    Nginx -->|"/api/v1/"| FastAPI
    Nginx -->|"/"| NextJS
    
    StartJS -.->|"spawns"| Nginx
    StartJS -.->|"spawns"| FastAPI
    StartJS -.->|"spawns"| NextJS
    
    FastAPI --> SQLModel
    FastAPI --> ChromaDB
    FastAPI --> LiteParse
    FastAPI --> ExportPkg
    
    FastAPI -.->|"LLM Requests"| OpenAI
    FastAPI -.->|"LLM Requests"| Anthropic
    FastAPI -.->|"LLM Requests"| Google
    FastAPI -.->|"LLM Requests"| Ollama
    
    NextJS --> FastAPI
    
    FastAPI --> AppData
    FastAPI --> UserConfig
```

**Sources:** [Dockerfile:72-131](), [nginx.conf:1-100](), [start.js:1-131](), [.dockerignore:1-45]()

## Service Layers

### Entry Layer

**Nginx** serves as the primary entry point, routing incoming HTTP requests based on URL patterns defined in `nginx.conf`. It handles:
- Proxying to the FastAPI backend [nginx.conf:1-100]().
- Serving static assets for the Next.js frontend [nginx.conf:1-100]().
- Handling internal file paths for exports and uploads [Dockerfile:108-110]().

### Application Layer

The application layer consists of services orchestrated by `start.js`:

**FastAPI Backend** (`servers/fastapi/`)
- Python-based REST API handling generation logic, database interactions, and provider integrations [Dockerfile:113]().
- Uses `uv` for high-performance dependency management and `SQLModel` for data persistence [Dockerfile:7-20]().

**Next.js Frontend** (`servers/nextjs/`)
- React-based interface built using the Next.js standalone output mode for container efficiency [Dockerfile:122-124]().
- Communicates with the backend via standard REST and Server-Sent Events (SSE).

**Orchestrator** (`start.js`)
- Node.js script that manages the startup sequence, environment variable validation, and process monitoring [start.js:1-131]().
- Responsible for ensuring directories in `/app_data` exist before services start [Dockerfile:108-110]().

**Sources:** [Dockerfile:108-131](), [start.js:1-131](), [nginx.conf:1-100]()

### Specialized Utilities

**Document Extraction** (`document-extraction-liteparse`)
- Utilizes `@llamaindex/liteparse` via a Node.js runner (`liteparse_runner.mjs`) to convert complex documents into LLM-readable text [Dockerfile:57-61]().

**Presentation Export** (`presentation-export`)
- A specialized package containing native binaries and `sharp` for converting web-based slide layouts into PPTX and PDF formats [Dockerfile:63-69]().

**Sources:** [Dockerfile:57-69](), [.dockerignore:29-35]()

## Request Flow Architecture

```mermaid
sequenceDiagram
    participant Client
    participant Nginx
    participant NextJS as "Next.js (Frontend)"
    participant FastAPI as "FastAPI (Backend)"
    participant LLM as "AI Providers"

    Client->>Nginx: HTTP Request (Port 80)
    
    alt Frontend Assets
        Nginx->>NextJS: Proxy
        NextJS->>Nginx: Static Content
        Nginx->>Client: HTML/JS/CSS
    else API Request
        Nginx->>FastAPI: Proxy (/api/v1/...)
        FastAPI->>LLM: Generate Content/Images
        LLM->>FastAPI: AI Response
        FastAPI->>Nginx: JSON/SSE Stream
        Nginx->>Client: Response
    end
```

**Sources:** [nginx.conf:1-100](), [start.js:1-131]()

## External Service Integration

### LLM & Image Providers
Presenton is provider-agnostic, supporting a wide array of external services:
- **LLM**: OpenAI, Anthropic, Google (Gemini), and Ollama (local) [Dockerfile:90]().
- **Images**: AI generation (DALL-E) and stock image search (Pexels, Pixabay).
- **Inference**: Support for local inference via Ollama within the same container environment [Dockerfile:90]().

## Storage Architecture

Presenton uses a persistent volume mounted at `/app_data` to ensure data survives container restarts. The directory structure is initialized during the Docker build and startup process:

- **`/app_data/exports/`**: Stores generated PPTX and PDF files [Dockerfile:109]().
- **`/app_data/images/`**: Stores generated and uploaded image assets [Dockerfile:109]().
- **`/app_data/uploads/`**: Stores documents uploaded for processing [Dockerfile:109]().
- **`/app_data/fonts/`**: Custom fonts for rendering presentations [Dockerfile:109]().
- **`/app_data/pptx-to-html/`**: Cache for converted presentation components [Dockerfile:109]().

**Sources:** [Dockerfile:80, 108-110](), [start.js:1-131]()

---

# Page: Docker Container Architecture

# Docker Container Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.dev](Dockerfile.dev)
- [docker-compose.yml](docker-compose.yml)

</details>



## Purpose and Scope

This page documents the Docker container architecture that packages and runs the entire Presenton application stack. It covers the container structure, multi-stage build process, system dependencies, service orchestration via `start.js`, and Nginx routing. The architecture is designed to support both local development and production environments, including GPU-accelerated workloads for local LLMs like Ollama.

---

## Container Overview

Presenton is distributed as a single, self-contained Docker container. It uses a multi-stage build process to optimize the final runtime image, separating the build environments for the Python FastAPI backend and the Next.js frontend.

### Complete Container Architecture

```mermaid
graph TB
    subgraph "DockerContainer [Docker Container (Port 80)]"
        subgraph "BaseLayer [Runtime Layer (python:3.11-slim-trixie)]"
            "PythonRuntime [Python 3.11 + venv]"
            "NodeJS [Node.js 20]"
        end
        
        subgraph "SystemServices [System Services Layer]"
            "Nginx [Nginx (Port 80)]"
            "Ollama [Ollama (Local LLM Server)]"
            "LibreOffice [LibreOffice (Doc Parsing)]"
            "Tesseract [Tesseract OCR]"
        end
        
        subgraph "ApplicationLayer [Application Layer]"
            "StartJS [start.js (Orchestrator)]"
            
            subgraph "Backend [Backend]"
                "FastAPI [FastAPI Server (Port 8000)]"
                "MCPServer [MCP Server (Port 8001)]"
            end
            
            subgraph "Frontend [Frontend]"
                "NextJS [Next.js Standalone (Port 3000)]"
            end
        end
        
        subgraph "PersistentStorage [Mounted Volumes]"
            "AppData [/app_data (Config, Images, DB)]"
        end
    end
    
    subgraph "HostSystem [Host System]"
        "Port5000 [Port 5000]"
        "HostVolume [./app_data]"
    end
    
    "PythonRuntime" --> "FastAPI"
    "NodeJS" --> "StartJS"
    
    "StartJS" --> "FastAPI"
    "StartJS" --> "MCPServer"
    "StartJS" --> "NextJS"
    "StartJS" --> "Nginx"
    "StartJS" --> "Ollama"
    
    "Nginx" -->| "Proxy /api/v1/" | "FastAPI"
    "Nginx" -->| "Proxy /mcp/" | "MCPServer"
    "Nginx" -->| "Proxy /" | "NextJS"
    
    "Port5000" --> "Nginx"
    "HostVolume" --> "AppData"
```

**Sources:** [Dockerfile:72-131](), [start.js:117-177](), [nginx.conf:15-54](), [docker-compose.yml:1-13]()

---

## Build Pipeline and Dependencies

### Multi-Stage Build Process

The `Dockerfile` utilizes four distinct stages to ensure a lean production image:

1.  **fastapi-builder**: Uses `uv` to install Python dependencies into a virtual environment at `/opt/venv` [Dockerfile:3-20](). It also warms caches for `FastEmbed` and `spaCy` models [Dockerfile:25-29]().
2.  **nextjs-builder**: Builds the Next.js frontend into a standalone production bundle [Dockerfile:32-44]().
3.  **assets-builder**: Prepares document extraction tools (`@llamaindex/liteparse`) and the `presentation-export` package [Dockerfile:47-70]().
4.  **runtime**: The final image based on `python:3.11-slim-trixie`. It copies the artifacts from previous stages and installs system-level dependencies [Dockerfile:72-131]().

### System Dependencies

The runtime image includes several critical binary dependencies for document processing and rendering:

| Package | Purpose | Implementation Reference |
|---------|---------|--------------------------|
| `nginx` | Reverse proxy and static file server | [Dockerfile:93-93]() |
| `libreoffice` | Headless conversion of documents (optional) | [Dockerfile:100-100]() |
| `tesseract-ocr` | Optical Character Recognition for images | [Dockerfile:101-101]() |
| `imagemagick` | Image manipulation and conversion | [Dockerfile:93-93]() |
| `fontconfig` | Managing system and user-provided fonts | [Dockerfile:93-93]() |

**Sources:** [Dockerfile:92-106](), [Dockerfile.dev:20-31]()

---

## Service Orchestration with start.js

The `start.js` script is the container's `CMD` entrypoint [Dockerfile:131-131](). It acts as a lightweight init system and process manager.

### Core Responsibilities

1.  **Environment Syncing**: It maps environment variables (e.g., `OPENAI_API_KEY`) to the `user_config.json` file located in the persistent `/app_data` volume [start.js:61-114]().
2.  **Process Management**: It spawns and monitors the following sub-processes:
    *   **FastAPI**: The core backend logic [start.js:117-131]().
    *   **MCP Server**: The Model Context Protocol interface [start.js:137-145]().
    *   **Next.js**: The web UI [start.js:151-167]().
    *   **Ollama**: (Optional) If `START_OLLAMA` is true, it launches the local LLM engine [start.js:173-177]().
3.  **Graceful Shutdown**: It listens for `SIGINT` and `SIGTERM` to clean up child processes [start.js:195-204]().

**Sources:** [start.js:1-210](), [Dockerfile:131-131]()

---

## Nginx Routing Architecture

Nginx acts as the primary gateway on Port 80. It handles SSL termination (if configured), serves static assets, and routes API requests to the appropriate backend service.

### Mapping Table

| Path Prefix | Internal Destination | Description |
|-------------|----------------------|-------------|
| `/` | `http://localhost:3000` | Next.js Frontend [nginx.conf:19-27]() |
| `/api/v1/` | `http://localhost:8000` | FastAPI Backend API [nginx.conf:29-33]() |
| `/mcp/` | `http://localhost:8001/mcp/` | MCP Server endpoints [nginx.conf:36-44]() |
| `/docs` | `http://localhost:8000/docs` | FastAPI Swagger documentation [nginx.conf:57-61]() |
| `/app_data/` | `/app_data/` (Alias) | Direct access to generated assets [nginx.conf:76-98]() |

**Sources:** [nginx.conf:15-100]()

---

## Deployment Modes

### Production
Uses the standard `Dockerfile`. The frontend is pre-compiled into a standalone Node.js application, and the Python environment is optimized with byte-code compilation [Dockerfile:7-20]().

### Development
Uses `Dockerfile.dev` and the `--dev` flag in `start.js`.
*   **FastAPI**: Runs with `--reload` enabled for hot-reloading [start.js:123-124]().
*   **Next.js**: Runs via `npm run dev` to allow UI changes without rebuilding the image [start.js:155-155]().
*   **Dependencies**: Automatically runs `npm install` inside the container if the `node_modules` are missing from the host mount [start.js:32-56]().

**Sources:** [Dockerfile.dev:1-75](), [start.js:14-16](), [docker-compose.yml:164-210]()

---

## Data Flow and Entity Mapping

The following diagram maps high-level architectural concepts to specific implementation files and entities within the Docker environment.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "EnvConfig [Environment Configuration]"
        "ProcessOrch [Process Orchestration]"
        "StaticAssets [Static Asset Delivery]"
        "VectorDB [Vector Database]"
    end

    subgraph "Code Entity Space"
        "UserConfigEnv [user_config.json]"
        "StartScript [start.js]"
        "NginxConf [nginx.conf]"
        "Mem0Store [/app_data/mem0]"
    end

    "EnvConfig" -.->| "Parsed and written by" | "StartScript"
    "EnvConfig" -.->| "Stored in" | "UserConfigEnv"
    "ProcessOrch" -.->| "Implemented in" | "StartScript"
    "StaticAssets" -.->| "Served via" | "NginxConf"
    "VectorDB" -.->| "Persisted at" | "Mem0Store"
```

**Sources:** [start.js:23-23](), [nginx.conf:15-15](), [docker-compose.yml:65-65](), [servers/fastapi/config.py:15-25]()

---

## Multi-Service Port Mapping

| Service | Internal Port | Nginx Route | Host Port (Default) |
|---------|---------------|-------------|---------------------|
| **Frontend** | 3000 | `/` | 5000 |
| **Backend** | 8000 | `/api/v1/` | 5000 |
| **MCP** | 8001 | `/mcp/` | 5000 |
| **Ollama** | 11434 | N/A | N/A (Internal only) |
| **OAuth** | 1455 | N/A | 1455 |

**Note**: Port 1455 is exposed separately from the main Nginx proxy to facilitate direct browser-to-container redirects required by certain OAuth providers (like OpenAI Codex) [docker-compose.yml:10-11]().

**Sources:** [docker-compose.yml:7-11](), [start.js:19-21](), [nginx.conf:15-54]()

---

# Page: Backend Services (FastAPI)

# Backend Services (FastAPI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The FastAPI backend serves as the core API layer for Presenton, handling presentation generation workflows, LLM orchestration, document processing, and database operations. Located in `servers/fastapi/`, the backend exposes RESTful endpoints and Server-Sent Events (SSE) streams for real-time presentation generation.

This page documents the FastAPI application structure, API routes, LLM integration layer, document processing services, and database management patterns.

## FastAPI Application Structure

The backend application is initialized in [servers/fastapi/api/main.py:10]() and uses a modular router architecture with three primary API routers. The server is typically started using `uvicorn` as seen in the entry point script [servers/fastapi/server.py:15-21]().

**Diagram: FastAPI Application Initialization**
```mermaid
graph TB
    MainApp["app = FastAPI()<br/>api/main.py:10"]
    
    subgraph Routers["API Router Registration"]
        PPTRouter["API_V1_PPT_ROUTER<br/>/api/v1/ppt<br/>api/v1/ppt/router.py"]
        WebhookRouter["API_V1_WEBHOOK_ROUTER<br/>/api/v1/webhook<br/>api/v1/webhook/router.py"]
        MockRouter["API_V1_MOCK_ROUTER<br/>/api/v1/mock<br/>api/v1/mock/router.py"]
    end
    
    subgraph Middleware["Middleware Stack"]
        CORSMiddleware["CORSMiddleware<br/>api/main.py:20-26"]
        UserConfigEnvUpdateMiddleware["UserConfigEnvUpdateMiddleware<br/>api/middlewares.py"]
    end
    
    subgraph Lifecycle["Application Lifecycle"]
        Lifespan["app_lifespan<br/>api/lifespan.py"]
    end
    
    MainApp --> PPTRouter
    MainApp --> WebhookRouter
    MainApp --> MockRouter
    MainApp --> CORSMiddleware
    MainApp --> UserConfigEnvUpdateMiddleware
    MainApp --> Lifespan
```

**Sources:** [servers/fastapi/api/main.py:1-29](), [servers/fastapi/server.py:4-21]()

### Application Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `app = FastAPI()` | [servers/fastapi/api/main.py:10]() | Main FastAPI application instance |
| `API_V1_PPT_ROUTER` | [servers/fastapi/api/v1/ppt/router.py:14]() | Presentation generation and management endpoints |
| `API_V1_WEBHOOK_ROUTER` | [servers/fastapi/api/v1/webhook/router.py:15]() | Webhook subscription management |
| `API_V1_MOCK_ROUTER` | [servers/fastapi/api/v1/mock/router.py:16]() | Mock endpoints for testing webhooks |
| `CORSMiddleware` | [servers/fastapi/api/main.py:20-26]() | Cross-origin request handling (allows all origins) |
| `UserConfigEnvUpdateMiddleware` | [servers/fastapi/api/middlewares.py:8]() | Runtime LLM configuration updates |
| `app_lifespan` | [servers/fastapi/api/lifespan.py:15]() | Database initialization and model availability checks |

The application lifecycle `app_lifespan` handles directory creation, database migrations via `migrate_database_on_startup()`, table creation via `create_db_and_tables()`, and provider availability checks [servers/fastapi/api/lifespan.py:22-25]().

**Sources:** [servers/fastapi/api/main.py:10-29](), [servers/fastapi/api/lifespan.py:14-27](), [servers/fastapi/api/middlewares.py:8-13]()

## API Router Architecture

The backend exposes three main API routers organized under `/api/v1/`. The `API_V1_PPT_ROUTER` acts as a container for numerous specialized sub-routers.

### File and Document Processing

The `FILES_ROUTER` handles the initial ingestion of user content, supporting various formats like PDF, Text, PowerPoint, and Word.

**Diagram: Document Ingestion Pipeline**
```mermaid
graph LR
    Upload["POST /files/upload<br/>upload_files()"]
    Decompose["POST /files/decompose<br/>decompose_files()"]
    
    subgraph Services["Processing Layer"]
        Loader["DocumentsLoader<br/>services/documents_loader.py"]
        TempSvc["TEMP_FILE_SERVICE<br/>services/temp_file_service.py"]
        Docling["DoclingService<br/>services/docling_service.py"]
    end
    
    Upload --> TempSvc
    Decompose --> Loader
    Loader --> Docling
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/files.py:13-88](), [servers/fastapi/services/documents_loader.py:16-115]()

### Specialized PPT Processing Routers

| Router | Prefix | Purpose |
|--------|--------|---------|
| `FILES_ROUTER` | `/files` | Uploading and decomposing documents into text [servers/fastapi/api/v1/ppt/endpoints/files.py:13]() |
| `ICONS_ROUTER` | `/icons` | Semantic search for presentation icons [servers/fastapi/api/v1/ppt/endpoints/icons.py:10]() |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/files.py:13-88](), [servers/fastapi/services/icon_finder_service.py:8-56]()

## Core Services

The backend implements several service classes for cross-cutting concerns:

### `IconFinderService`
Uses a ChromaDB vector database to perform semantic searches for icons. It initializes by embedding icon tags from `assets/icons.json` using the `ONNXMiniLM_L6_V2` model [servers/fastapi/services/icon_finder_service.py:11-45]().
- **Method:** `search_icons(query, k)` [servers/fastapi/services/icon_finder_service.py:47]()
- **Return:** Paths to SVG icons in `/static/icons/bold/` [servers/fastapi/services/icon_finder_service.py:53]().

### `DocumentsLoader`
Handles the extraction of content from various document formats using `DoclingService` for markdown conversion [servers/fastapi/services/documents_loader.py:16-24]().
- **PDF Processing:** Extracts text as markdown and can optionally extract page images via `pdfplumber` [servers/fastapi/services/documents_loader.py:72-88]().
- **Supported Formats:** PDF, Text, PowerPoint (PPTX), and Word (DOCX) [servers/fastapi/services/documents_loader.py:55-65]().

**Sources:** [servers/fastapi/services/icon_finder_service.py:8-56](), [servers/fastapi/services/documents_loader.py:16-115]()

## File and Asset Management

The backend manages a structured data directory for images, uploads, and exports.

**Diagram: Asset Resolution Flow**
```mermaid
graph TD
    Request["Path or URL Request"]
    Resolve["resolve_image_path_to_filesystem()<br/>utils/asset_directory_utils.py"]
    
    subgraph PathHandlers["Path Handlers"]
        AppDataImages["/app_data/images/*"]
        AppData["/app_data/*"]
        Static["/static/*"]
        AbsPath["Absolute Path"]
    end
    
    Request --> Resolve
    Resolve --> AppDataImages
    Resolve --> AppData
    Resolve --> Static
    Resolve --> AbsPath
    
    AppDataImages --> Found["Return System Path"]
    AppData --> Found
    Static --> Found
    AbsPath --> Found
```

### Directory Utilities
The `utils/asset_directory_utils.py` module provides functions to ensure standard directory structures:
- `get_images_directory()`: Returns `{APP_DATA}/images` [servers/fastapi/utils/asset_directory_utils.py:66-69]().
- `get_exports_directory()`: Returns `{APP_DATA}/exports` [servers/fastapi/utils/asset_directory_utils.py:72-75]().
- `get_uploads_directory()`: Returns `{APP_DATA}/uploads` [servers/fastapi/utils/asset_directory_utils.py:77-80]().

The `resolve_image_path_to_filesystem` function is critical for translating web URLs or virtual paths into absolute paths that tools like ImageMagick or Python-PPTX can consume [servers/fastapi/utils/asset_directory_utils.py:8-63]().

**Sources:** [servers/fastapi/utils/asset_directory_utils.py:8-81]()

## Dependency and Environment Management

The backend uses `pyproject.toml` for dependency management, requiring Python 3.11 [servers/fastapi/pyproject.toml:5](). Key dependencies include `fastapi`, `sqlmodel` for ORM, `chromadb` for vector search, and various LLM client libraries [servers/fastapi/pyproject.toml:6-27]().

The `UserConfigEnvUpdateMiddleware` ensures that if the environment allows (`get_can_change_keys_env() != "false"`), the application environment is updated with user-specific configurations (like API keys) on every request [servers/fastapi/api/middlewares.py:8-12]().

The CI/CD pipeline verifies these dependencies by installing them in a clean environment and running `pytest` against the backend [ .github/workflows/test-all.yml:39-58]().

**Sources:** [servers/fastapi/pyproject.toml:1-37](), [servers/fastapi/api/middlewares.py:8-13](), [.github/workflows/test-all.yml:39-58]()

---

# Page: Frontend Application (Next.js)

# Frontend Application (Next.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the Next.js frontend application architecture, including its component hierarchy, state management, layout system, and editing capabilities. For backend API integration details, see [Backend Services (FastAPI)](/3.3). For orchestration and deployment, see [Docker Container Architecture](/3.2).

---

## Application Structure

### Directory Organization

The Next.js application uses the App Router pattern with the following key directories:

| Directory | Purpose |
|-----------|---------|
| `servers/nextjs/app/(presentation-generator)/` | Main application route group for presentation generation logic [servers/nextjs/app/(presentation-generator)/upload/page.tsx:1-60]() |
| `servers/nextjs/app/layout.tsx` | Root layout defining global fonts, providers, and metadata [servers/nextjs/app/layout.tsx:1-98]() |
| `servers/nextjs/components/` | Shared UI components like `Home`, `LLMSelection`, and Radix primitives [servers/nextjs/components/Home.tsx:1-23]() |
| `servers/nextjs/store/` | Redux state management and store configuration [servers/nextjs/package.json:38,59]() |
| `servers/nextjs/public/` | Static assets including logos and fonts [servers/nextjs/app/(presentation-generator)/(dashboard)/dashboard/components/Header.tsx:17-22]() |

The application uses route groups like `(presentation-generator)` to organize related pages without affecting the URL structure, keeping the codebase modular [servers/nextjs/app/(presentation-generator)/upload/page.tsx:1-5]().

**Sources:** [servers/nextjs/package.json:1-11](), [servers/nextjs/app/layout.tsx:1-98](), [servers/nextjs/app/(presentation-generator)/upload/page.tsx:1-60]()

### Technology Stack

The frontend is built with the following core technologies:

| Category | Technology |
|----------|------------|
| **Framework** | Next.js 14 (App Router), React 18 [servers/nextjs/package.json:52,56]() |
| **State** | Redux Toolkit, React-Redux [servers/nextjs/package.json:38,59]() |
| **Styling** | Tailwind CSS, Lucide React (Icons) [servers/nextjs/package.json:81,48]() |
| **UI Components** | Radix UI primitives, Sonner (Toasts) [servers/nextjs/package.json:19-37,63]() |
| **Editor** | Tiptap (Rich Text), Tiptap Markdown [servers/nextjs/package.json:40-42,66]() |
| **Validation** | Zod [servers/nextjs/package.json:68]() |
| **Visualization** | Recharts, Mermaid.js [servers/nextjs/package.json:61,50]() |

**Sources:** [servers/nextjs/package.json:12-69]()

---

## Component Architecture

### Core Component Hierarchy

The application wraps its tree in a `Providers` component within the `RootLayout` to provide Redux state and Mixpanel tracking to all children [servers/nextjs/app/layout.tsx:87-93]().

```mermaid
graph TB
    subgraph "Root Layer"
        RootLayout["RootLayout (app/layout.tsx)"]
        Providers["Providers (app/providers.tsx)"]
        Mixpanel["MixpanelInitializer (app/MixpanelInitializer.tsx)"]
    end
    
    subgraph "Onboarding & Config"
        Home["Home (components/Home.tsx)"]
        LLMSelection["LLMProviderSelection (components/LLMSelection.tsx)"]
        OnBoarding["OnBoardingSlidebar (components/OnBoarding/OnBoardingSlidebar.tsx)"]
    end

    subgraph "Presentation Generator"
        UploadPage["UploadPage (upload/components/UploadPage.tsx)"]
        SupportingDoc["SupportingDoc (File Upload)"]
        ConfigSelects["ConfigurationSelects"]
        PromptInput["PromptInput (upload/components/PromptInput.tsx)"]
    end

    RootLayout --> Providers
    Providers --> Mixpanel
    Mixpanel --> Home
    Home --> LLMSelection
    Home --> OnBoarding
    
    Mixpanel --> UploadPage
    UploadPage --> SupportingDoc
    UploadPage --> ConfigSelects
    UploadPage --> PromptInput
```

**Sources:** [servers/nextjs/app/layout.tsx:76-98](), [servers/nextjs/components/Home.tsx:82-103](), [servers/nextjs/app/(presentation-generator)/upload/components/SupportingDoc.tsx:48-53](), [servers/nextjs/app/(presentation-generator)/upload/components/PromptInput.tsx:9-17]()

### Key Component Responsibilities

| Component | File | Responsibility |
|-----------|------|----------------|
| `Home` | [components/Home.tsx:82]() | Manages initial setup, LLM configuration, and Ollama model pulling [components/Home.tsx:127-137](). |
| `SupportingDoc` | [upload/components/SupportingDoc.tsx:48]() | Handles drag-and-drop for PDF, TXT, PPTX, and DOCX files with validation [upload/components/SupportingDoc.tsx:74-81](). |
| `ConfigurationSelects` | [upload/components/ConfigurationSelects.tsx:33]() | UI for selecting slide count (including custom counts), language, tone, and verbosity [upload/components/ConfigurationSelects.tsx:46-161](). |
| `PromptInput` | [upload/components/PromptInput.tsx:9]() | A stylized `Textarea` for users to describe their presentation content [upload/components/PromptInput.tsx:20-27](). |
| `Toaster` | [components/ui/sonner.tsx:19]() | Global toast notification system with custom slate-based styling for different message types [components/ui/sonner.tsx:24-100](). |

**Sources:** [servers/nextjs/components/Home.tsx:82-145](), [servers/nextjs/app/(presentation-generator)/upload/components/SupportingDoc.tsx:48-137](), [servers/nextjs/app/(presentation-generator)/upload/components/ConfigurationSelects.tsx:33-161](), [servers/nextjs/components/ui/sonner.tsx:1-162]()

---

## State Management

### Redux Store Structure

The application uses Redux Toolkit to manage global state across the presentation generation lifecycle.

```mermaid
graph LR
    subgraph "Redux Store (store/store.ts)"
        RootState["RootState"]
        
        subgraph "userConfig Slice"
            UC["userConfig"]
            llm_config["llm_config: LLMConfig"]
            can_change_keys["can_change_keys: boolean"]
        end
        
        subgraph "presentationGeneration Slice"
            PG["presentationGeneration"]
            presentationData["presentationData"]
            isStreaming["isStreaming"]
        end
        
        RootState --> UC
        RootState --> PG
    end
```

**Sources:** [servers/nextjs/components/Home.tsx:87-88](), [servers/nextjs/package.json:38,59]()

### State Synchronization
- **LLM Config**: Accessed via `useSelector` in the `Home` component [components/Home.tsx:87](). Changes are persisted to the backend using the `handleSaveLLMConfig` helper [components/Home.tsx:125]().
- **Ollama Integration**: The UI tracks model download progress (`downloadingModel`) and status when a user selects Ollama as a provider [components/Home.tsx:90-96, 106-111]().
- **Upload Configuration**: The `UploadPage` coordinates local state for `PresentationConfig` which includes language, tone, and slide count [upload/components/ConfigurationSelects.tsx:33-36]().

---

## UI and Styling

### Theme and Fonts
The application utilizes a sophisticated typography system combining local and Google fonts defined in the root layout [servers/nextjs/app/layout.tsx:8-29]().

| Font Variable | Source | Usage |
|---------------|--------|-------|
| `--font-inter` | Local (`Inter.ttf`) | Base body text [servers/nextjs/app/layout.tsx:8-17]() |
| `--font-syne` | Google Fonts | Secondary headers and UI labels [servers/nextjs/app/layout.tsx:19-23]() |
| `--font-unbounded` | Google Fonts | Primary display headers (e.g., "AI Presentation") [servers/nextjs/app/layout.tsx:25-29, 49]() |

### Styling System
- **Tailwind CSS**: Extensively customized via `tailwind.config.ts` with custom color variables (primary, secondary, accent) and animations for UI components like accordions [servers/nextjs/tailwind.config.ts:15-83]().
- **Lucide React**: Used for consistent iconography across the application (e.g., `Paperclip` for uploads, `Languages` for selection) [upload/components/SupportingDoc.tsx:172](), [upload/components/ConfigurationSelects.tsx:154]().
- **Sonner**: Provides a high-level notification API (`notify.success`, `notify.error`) with custom CSS overrides for consistent branding [components/ui/sonner.tsx:8-15, 24-100]().

**Sources:** [servers/nextjs/tailwind.config.ts:1-96](), [servers/nextjs/app/layout.tsx:8-29](), [servers/nextjs/components/ui/sonner.tsx:1-162]()

---

# Page: Database Architecture

# Database Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



## Purpose and Scope

This document describes the database architecture for Presenton, including the SQLModel/SQLAlchemy data models, the dual-database setup for persistent and container-specific data, and the integration of specialized storage for vector search and asynchronous task tracking.

## Database Technology Stack

Presenton uses **SQLModel** (built on **SQLAlchemy**) for its relational database layer. It supports asynchronous operations via `AsyncSession` and `create_async_engine` [servers/fastapi/services/database.py:3-29]().

### Core Relational Databases

The system maintains two distinct SQLite databases when running in the default configuration:

1.  **Main Database (`sql_engine`)**: Stores persistent user data such as presentations, slides, and templates. The location is determined by `get_database_url_and_connect_args()` [servers/fastapi/services/database.py:26-29]().
2.  **Container Database (`container_db_engine`)**: A separate database located at `/app/container.db` used for transient or container-specific state, such as `OllamaPullStatus` [servers/fastapi/services/database.py:38-44]() and `ChatHistoryMessageModel` [servers/fastapi/models/sql/chat_history.py:10-20](). This database is explicitly excluded from Docker image builds via `.dockerignore` [servers/fastapi/models/sql/chat_history.py:10-20]().

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **ORM Layer** | `SQLModel` | Type-safe models that double as SQLAlchemy tables and Pydantic schemas [servers/fastapi/services/database.py:10](). |
| **Async Driver** | `aiosqlite` | Asynchronous SQLite driver for non-blocking I/O [servers/fastapi/services/database.py:38](). |
| **Migrations** | `Alembic` | Handles schema versioning and upgrades (Note: `create_db_and_tables` also handles initial creation) [servers/fastapi/services/database.py:53-83](). |
| **Vector DB** | `ChromaDB` | Semantic search for icons using vector embeddings. |

### Connection Management

Database sessions are provided via FastAPI dependency injection:
*   `get_async_session`: Yields a session for the main database [servers/fastapi/services/database.py:32-34]().
*   `get_container_db_async_session`: Yields a session for the container-specific database [servers/fastapi/services/database.py:47-49]().

Sources: [servers/fastapi/services/database.py:3-49](), [servers/fastapi/models/sql/chat_history.py:10-20](), [.dockerignore:44]()

## Data Models

### Relational Schema Overview

The following diagram maps the code entities to the database tables.

```mermaid
erDiagram
    PresentationModel ||--o{ SlideModel : "has"
    PresentationModel ||--o{ PresentationLayoutCodeModel : "uses"
    PresentationModel ||--o{ ImageAsset : "contains"
    TemplateModel ||--o{ PresentationLayoutCodeModel : "defines"
    ChatConversationModel ||--o{ ChatHistoryMessageModel : "has"
    
    PresentationModel {
        uuid id PK
        string title
        json outlines
        json layout
        json structure
        json theme
        string content
        int n_slides
        string language
        boolean web_search
    }
    
    SlideModel {
        uuid id PK
        uuid presentation FK
        string layout
        string layout_group
        int index
        json content
        string html_content
        string speaker_note
    }
    
    ImageAsset {
        uuid id PK
        string path
        boolean is_uploaded
        json extras
        datetime created_at
    }

    OllamaPullStatus {
        string id PK
        datetime last_updated
        json status
    }
    
    KeyValueSqlModel {
        string key PK
        json value
    }

    ChatConversationModel {
        uuid id PK
        string title
        datetime created_at
        datetime updated_at
    }

    ChatHistoryMessageModel {
        uuid id PK
        uuid conversation_id FK
        string role
        string content
        json tool_calls
        json tool_outputs
        datetime created_at
    }
```
Sources: [servers/fastapi/services/database.py:53-83](), [servers/fastapi/models/sql/slide.py:7-20](), [servers/fastapi/models/sql/presentation.py:13-44](), [servers/fastapi/models/sql/image_asset.py:11-20](), [servers/fastapi/models/sql/ollama_pull_status.py:6-10](), [servers/fastapi/models/sql/chat_history.py:10-20]()

### Key Model Definitions

#### PresentationModel
The central entity representing a presentation. It stores generation parameters like `tone`, `verbosity`, and `language`, as well as the generated `outlines`, `layout`, and `structure` in JSON columns [servers/fastapi/models/sql/presentation.py:13-44](). It provides helper methods to deserialize these JSON blobs back into Pydantic models like `PresentationOutlineModel` [servers/fastapi/models/sql/presentation.py:65-68]().

#### SlideModel
The `SlideModel` stores individual slide data. It uses a `JSON` column for `content` to allow flexible schemas across different layouts [servers/fastapi/models/sql/slide.py:17](). It includes a `ForeignKey` to `presentations.id` with `ondelete="CASCADE"` to ensure slides are cleaned up when a presentation is deleted [servers/fastapi/models/sql/slide.py:11-13]().

#### ImageAsset
`ImageAsset` tracks images generated by AI or uploaded by the user. It stores the filesystem `path` and `extras` (like the original prompt used for generation) [servers/fastapi/models/sql/image_asset.py:11-20](). The `file_url` property provides parity with the Electron version for frontend retrieval [servers/fastapi/models/sql/image_asset.py:22-29]().

#### OllamaPullStatus
Stored in the `container_db`, this model tracks the progress of downloading LLM models via Ollama. It is keyed by the model name and updated during background pull tasks [servers/fastapi/models/sql/ollama_pull_status.py:6-10](), [servers/fastapi/api/v1/ppt/endpoints/ollama.py:58-62]().

#### ChatConversationModel
Represents a chat conversation, storing its `id`, `title`, and timestamps [servers/fastapi/models/sql/chat_history.py:10-15]().

#### ChatHistoryMessageModel
Stores individual messages within a chat conversation, including the `conversation_id` foreign key, `role` (user/assistant/tool), `content`, and any `tool_calls` or `tool_outputs` [servers/fastapi/models/sql/chat_history.py:17-20]().

Sources: [servers/fastapi/models/sql/presentation.py:13-68](), [servers/fastapi/models/sql/slide.py:11-17](), [servers/fastapi/models/sql/image_asset.py:11-29](), [servers/fastapi/models/sql/ollama_pull_status.py:6-10](), [servers/fastapi/api/v1/ppt/endpoints/ollama.py:58-62](), [servers/fastapi/models/sql/chat_history.py:10-20]()

## Initialization and Migrations

The database is initialized via `create_db_and_tables()`, which uses `SQLModel.metadata.create_all` [servers/fastapi/services/database.py:53-69](). 

### Schema Evolution
For SQLite databases, the system performs lightweight manual migrations on startup to ensure backward compatibility, such as adding the `theme` column to the `presentations` table if it is missing [servers/fastapi/services/database.py:70-75]().

Sources: [servers/fastapi/services/database.py:53-75]()

## Vector Data and Chunking

While relational data is stored in SQLite, the system processes unstructured content for generation using a scoring-based chunking strategy.

### Document Processing Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["User Document (Markdown/Text)"]
    end

    subgraph "Code Entity Space"
        SBC["ScoreBasedChunker (servers/fastapi/services/score_based_chunker.py)"]
        EH["extract_headings"]
        SH["score_headings"]
        GNC["get_n_chunks"]
    end

    subgraph "Data Structures"
        DC["DocumentChunk (models/document_chunk.py)"]
    end

    Doc -->|text| SBC
    SBC --> EH
    EH -->|List[str]| SH
    SH -->|List[float]| GNC
    GNC -->|return| DC
```

1.  **Extraction**: `extract_headings` identifies Markdown headers in the input text [servers/fastapi/services/score_based_chunker.py:9-18]().
2.  **Scoring**: `score_headings` assigns importance based on heading level (H1-H3 vs H4+) and position [servers/fastapi/services/score_based_chunker.py:20-47]().
3.  **Selection**: `get_chunks_from_headings` selects the top `k` most relevant sections to fit the requested number of slides [servers/fastapi/services/score_based_chunker.py:49-153]().

Sources: [servers/fastapi/services/score_based_chunker.py:1-164]()

## Data Flow: Export and Persistence

When a presentation is exported (e.g., to PPTX), the system bridges the database state with the file generation service.

```mermaid
graph TD
    subgraph "API Layer"
        EP["export_presentation (utils/export_utils.py)"]
    end

    subgraph "Services"
        PPC["PptxPresentationCreator"]
        TFS["TEMP_FILE_SERVICE"]
    end

    subgraph "Persistence"
        DB[("Main SQLite DB")]
        EX["Exports Directory"]
    end

    DB -->|Presentation ID| EP
    EP -->|Fetch Model| PPC
    PPC -->|Write File| TFS
    TFS -->|Move to| EX
```

1.  **Retrieval**: The `export_presentation` function fetches the presentation data from the database (via an internal API call) [servers/fastapi/utils/export_utils.py:17-34]().
2.  **Transformation**: The JSON data is mapped to a `PptxPresentationModel` [servers/fastapi/utils/export_utils.py:37]().
3.  **Storage**: The resulting file is saved to the exports directory with a sanitized filename based on the presentation title [servers/fastapi/utils/export_utils.py:42-47]().

Sources: [servers/fastapi/utils/export_utils.py:17-68](), [servers/fastapi/models/sql/presentation.py:13-44]()

---

# Page: Configuration Management System

# Configuration Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This document explains Presenton's configuration management system, which handles LLM provider settings, API keys, image generation providers, and other runtime parameters. The system supports both environment variable-based configuration (for locked deployments) and dynamic user configuration (for flexible deployments).

For LLM provider integration details, see [Multi-Provider Architecture](#4.1). For image provider configuration, see [Image Provider Architecture](#9.1). For deployment setup, see [Configuration](#2.2).

---

## System Overview

Presenton's configuration system operates through three primary layers: environment variables (set at container launch), a persistent `user_config.json` file (stored in a path defined by `USER_CONFIG_PATH`), and a request-level middleware that merges these sources. The `CAN_CHANGE_KEYS` environment variable determines whether users can modify configuration at runtime.

### Configuration Architecture Diagram

```mermaid
graph TB
    subgraph "Configuration Sources"
        [EnvVars] -- "os.getenv()" --> [get_env.py]
        [UserConfigFile] -- "USER_CONFIG_PATH" --> [get_user_config]
        [CAN_CHANGE_KEYS] -- "get_can_change_keys_env" --> [UserConfigEnvUpdateMiddleware]
    end
    
    subgraph "Backend Loading Layer"
        [get_env.py] -- "utils/get_env.py" --> [get_user_config]
        [get_user_config] -- "utils/user_config.py" --> [UserConfigModel]
        [UserConfigModel] -- "Pydantic Model" --> [update_env_with_user_config]
        [update_env_with_user_config] -- "utils/set_env.py" --> [UserConfigEnvUpdateMiddleware]
    end
    
    subgraph "Request Processing"
        [UserConfigEnvUpdateMiddleware] -- "app.add_middleware" --> [FastAPI_app]
        [FastAPI_app] -- "api/main.py" --> [UserConfigEnvUpdateMiddleware]
    end
    
    subgraph "Configuration Consumers"
        [get_env.py] -- "os.environ" --> [LLMProvider]
        [get_env.py] -- "os.environ" --> [ImageGenerationService]
        [get_env.py] -- "os.environ" --> [model_availability.py]
    end
    
    subgraph "Frontend Management"
        [UserConfigAPI] -- "/api/user-config" --> [UserConfigFile]
        [LLMProviderSelection] -- "LLMSelection.tsx" --> [storeHelpers.ts]
        [storeHelpers.ts] -- "handleSaveLLMConfig()" --> [UserConfigAPI]
    end

    Sources: [servers/fastapi/utils/user_config.py:71-136](), [servers/nextjs/app/api/user-config/route.ts:5-102](), [servers/fastapi/api/main.py:28](), [servers/fastapi/utils/model_availability.py:39-41]()
```

**Sources:** [servers/fastapi/utils/user_config.py:1-174](), [servers/nextjs/app/api/user-config/route.ts:1-102](), [servers/fastapi/api/main.py:1-29]()

---

## Configuration Sources

### Environment Variables

Environment variables are set at Docker container launch or within CI/CD pipelines. These provide the base configuration layer and are read by functions in `get_env.py`.

**Key Environment Variables:**

| Variable | Purpose | Code Reference |
|----------|---------|----------------|
| `CAN_CHANGE_KEYS` | Controls if users can modify configuration | [servers/fastapi/utils/get_env.py:4-5]() |
| `LLM` | Selected LLM provider | [servers/fastapi/utils/get_env.py:24-25]() |
| `OPENAI_API_KEY` | OpenAI API key | [servers/fastapi/utils/get_env.py:44-45]() |
| `GOOGLE_API_KEY` | Google API key | [servers/fastapi/utils/get_env.py:52-53]() |
| `ANTHROPIC_API_KEY` | Anthropic API key | [servers/fastapi/utils/get_env.py:28-29]() |
| `OLLAMA_URL` | Ollama server URL | [servers/fastapi/utils/get_env.py:36-37]() |
| `IMAGE_PROVIDER` | Image generation provider | [servers/fastapi/utils/get_env.py:80-81]() |
| `DISABLE_IMAGE_GENERATION` | Disable all image generation | [servers/fastapi/utils/get_env.py:76-77]() |
| `DATABASE_URL` | Database connection string | [.github/workflows/test-all.yml:56]() |
| `APP_DATA_DIRECTORY` | Persistent data storage path | [.github/workflows/test-all.yml:53]() |

All environment variables are accessed through getter functions in `servers/fastapi/utils/get_env.py`. For example, `get_openai_api_key_env()` returns `os.getenv("OPENAI_API_KEY")` [servers/fastapi/utils/get_env.py:44-45]().

**Sources:** [servers/fastapi/utils/get_env.py:1-145](), [.github/workflows/test-all.yml:51-58]()

### user_config.json

When `CAN_CHANGE_KEYS` is not `"false"`, Presenton stores user-provided configuration in a JSON file. The path is defined by the `USER_CONFIG_PATH` environment variable [servers/nextjs/app/api/user-config/route.ts:5](). This file is typically located within the `user_data` or `app_data` directories, which are excluded from version control [ .gitignore:10-11]().

**File Structure:** The JSON structure mirrors the `UserConfig` Pydantic model [servers/fastapi/models/user_config.py:5-57]().

The file is managed by the Next.js API route:
- **GET**: Reads the file and returns JSON [servers/nextjs/app/api/user-config/route.ts:8-27]().
- **POST**: Merges new configuration with existing values and writes to disk [servers/nextjs/app/api/user-config/route.ts:29-102]().

**Sources:** [servers/nextjs/app/api/user-config/route.ts:1-102](), [servers/fastapi/models/user_config.py:5-57](), [.gitignore:10-11]()

---

## Configuration Loading

### get_user_config() Function

Defined in `servers/fastapi/utils/user_config.py`, this function:
1.  Locates the config path via `get_user_config_path_env()` [servers/fastapi/utils/user_config.py:72]().
2.  Loads existing JSON into a `UserConfig` model instance [servers/fastapi/utils/user_config.py:74-78]().
3.  Merges with environment variables using logical `or` for strings and `parse_bool_or_none` for booleans [servers/fastapi/utils/user_config.py:83-136]().

**Sources:** [servers/fastapi/utils/user_config.py:71-136](), [servers/fastapi/utils/parsers.py:1-10]()

### Environment Variable Access Pattern

Services access configuration through `get_env.py` functions, which read from `os.environ`. This allows the system to dynamically inject configuration into the process environment at runtime.

**Example from ImageGenerationService:**
The service uses `is_image_generation_disabled()` [servers/fastapi/services/image_generation_service.py:35](), which calls `get_disable_image_generation_env()` through a utility [servers/fastapi/utils/image_provider.py:9-10]().

**Sources:** [servers/fastapi/services/image_generation_service.py:32-56](), [servers/fastapi/utils/image_provider.py:9-50]()

---

## Configuration Updates

### UserConfigEnvUpdateMiddleware

In the FastAPI backend, the `UserConfigEnvUpdateMiddleware` is added to the application in `api/main.py` [servers/fastapi/api/main.py:28](). It ensures that environment variables are synchronized with the `user_config.json` file before processing requests.

**Middleware implementation logic:**
The middleware (defined in `api/middlewares.py`) checks `get_can_change_keys_env()` and, if allowed, calls `update_env_with_user_config()` [servers/fastapi/utils/user_config.py:139-174]().

**Sources:** [servers/fastapi/api/main.py:28](), [servers/fastapi/utils/user_config.py:139-174]()

### update_env_with_user_config()

This function iterates through the merged `UserConfig` object and calls setter functions from `servers/fastapi/utils/set_env.py` to update `os.environ` [servers/fastapi/utils/user_config.py:139-174]().

**Setter Example:**
`set_openai_api_key_env(user_config.OPENAI_API_KEY)` calls `os.environ["OPENAI_API_KEY"] = value` [servers/fastapi/utils/set_env.py:24-25]().

**Sources:** [servers/fastapi/utils/user_config.py:139-174](), [servers/fastapi/utils/set_env.py:1-127]()

---

## Deployment Modes

### Locked Mode (CAN_CHANGE_KEYS=false)

In this mode, the UI configuration and API key changes are disabled.
- The Next.js API returns a `403` status on GET/POST [servers/nextjs/app/api/user-config/route.ts:9-14]().
- Backend validation in `check_llm_and_image_provider_api_or_model_availability` checks for environment variables directly and raises exceptions if they are missing [servers/fastapi/utils/model_availability.py:41-154]().

### Flexible Mode (CAN_CHANGE_KEYS=true)

Users can update configuration via the `/api/user-config` endpoint. The backend automatically picks up these changes for subsequent requests via the `UserConfigEnvUpdateMiddleware` synchronization.

**Sources:** [servers/nextjs/app/api/user-config/route.ts:1-102](), [servers/fastapi/utils/model_availability.py:39-154]()

---

## Frontend Configuration Management

### LLMProviderSelection Component

The `LLMProviderSelection` component manages the UI state for configuration [servers/nextjs/components/LLMSelection.tsx:40-44](). It performs real-time validation to enable or disable the "Save Configuration" button [servers/nextjs/components/LLMSelection.tsx:52-105]().

**Validation Logic:**
It checks for missing API keys, models, or URLs based on the selected provider [servers/nextjs/components/LLMSelection.tsx:61-85](). For example, it checks `needsComfyUIConfig` if the provider is `comfyui` [servers/nextjs/components/LLMSelection.tsx:82-85]().

**Sources:** [servers/nextjs/components/LLMSelection.tsx:1-221]()

### Configuration Update Flow

1.  User updates a field in the UI.
2.  `input_field_changed` calls `updateLLMConfig` utility to return a new config object [servers/nextjs/components/LLMSelection.tsx:107-110]().
3.  `handleSaveLLMConfig` is triggered on save [servers/nextjs/utils/storeHelpers.ts:113-124]().
4.  The helper validates the config using `getLLMConfigValidationError` [servers/nextjs/utils/storeHelpers.ts:12-111]().
5.  A POST request is sent to `/api/user-config` [servers/nextjs/utils/storeHelpers.ts:118-121]().
6.  The Redux store is updated with `setLLMConfig` [servers/nextjs/utils/storeHelpers.ts:123]().

**Sources:** [servers/nextjs/utils/storeHelpers.ts:1-127](), [servers/nextjs/components/LLMSelection.tsx:107-110](), [servers/nextjs/utils/providerUtils.ts:25-64]()

### Provider Constants

Configuration options for providers are centralized in `servers/nextjs/utils/providerConstants.ts`. This includes metadata for image providers like Pexels, Pixabay, and DALL-E 3 [servers/nextjs/utils/providerConstants.ts:29-93]() and LLM providers like OpenAI, Google, and Ollama [servers/nextjs/utils/providerConstants.ts:95-135]().

**Sources:** [servers/nextjs/utils/providerConstants.ts:1-166]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



This document covers the multi-provider Large Language Model (LLM) integration system in Presenton. The system provides a unified abstraction layer for working with OpenAI, Google Gemini, Anthropic Claude, Ollama, and custom LLM providers across all presentation generation workflows.

For configuration of LLM providers and API keys, see page [Configuration Management](#4.2). For specific presentation generation workflows that use these LLM services, see page [Presentation Generation](#5).

## Multi-Provider Architecture

The LLM integration system uses the `LLMClient` class as a unified abstraction layer that supports several LLM providers while maintaining consistent interfaces for both structured and unstructured content generation, tool calling, and streaming responses.

### Supported Providers

Presenton supports provider types through the `LLMProvider` enum:

| Provider | Value | Primary Use Case |
|----------|-------|------------------|
| OpenAI | `openai` | GPT-4o, o1 models |
| Google | `google` | Gemini 2.0 Flash, Pro models |
| Anthropic | `anthropic` | Claude 3.5 Sonnet, Opus |
| Ollama | `ollama` | Local model serving |
| Custom | `custom` | OpenAI-compatible endpoints |
| Codex | `codex` | OpenAI Codex / Specialized endpoints |

Sources: [servers/fastapi/enums/llm_provider.py:1-15](), [servers/fastapi/services/llm_client.py:103-121]()

### LLMClient Class Structure

The `LLMClient` class initializes by determining the provider via `get_llm_provider()`, creating a provider-specific client via `_get_client()`, and initializing the `LLMToolCallsHandler`.

**LLMClient Initialization and Client Selection**

```mermaid
graph TB
    Init["LLMClient.__init__()<br/>[services/llm_client.py:78]"]
    GetProvider["get_llm_provider()<br/>[utils/llm_provider.py:20]"]
    GetClient["_get_client()<br/>[services/llm_client.py:103-121]"]
    ToolHandler["LLMToolCallsHandler<br/>[services/llm_client.py:81]"]
    
    subgraph "Provider Client Factory"
        OpenAI["_get_openai_client()<br/>AsyncOpenAI<br/>[services/llm_client.py:123-129]"]
        Google["_get_google_client()<br/>genai.Client<br/>[services/llm_client.py:131-137]"]
        Anthropic["_get_anthropic_client()<br/>AsyncAnthropic<br/>[services/llm_client.py:139-145]"]
        Ollama["_get_ollama_client()<br/>AsyncOpenAI + base_url<br/>[services/llm_client.py:147-151]"]
        Custom["_get_custom_client()<br/>AsyncOpenAI + base_url<br/>[services/llm_client.py:153-162]"]
        Codex["_get_codex_client()<br/>AsyncOpenAI + base_url<br/>[services/llm_client.py:115]"]
    end
    
    Init --> GetProvider
    Init --> GetClient
    Init --> ToolHandler
    GetProvider --> GetClient
    GetClient --> OpenAI
    GetClient --> Google
    GetClient --> Anthropic
    GetClient --> Ollama
    GetClient --> Custom
    GetClient --> Codex
```

For details on the provider abstraction and routing logic, see [Multi-Provider Architecture](#4.1).

Sources: [servers/fastapi/services/llm_client.py:77-162](), [servers/fastapi/utils/llm_provider.py:20-27]()

## Configuration Management

Each provider requires specific configuration through environment variables and supports different features like web grounding or tool calling.

### Provider Configuration

| Provider | Client Library | API Key Env Var | Tool Calls | Web Grounding |
|----------|---------------|------------------------------|------------|---------------|
| OpenAI | `AsyncOpenAI` | `OPENAI_API_KEY` | ✓ | ✓ |
| Google | `genai.Client` | `GOOGLE_API_KEY` | ✓ | ✓ |
| Anthropic | `AsyncAnthropic` | `ANTHROPIC_API_KEY` | ✓ | ✓ |
| Ollama | `AsyncOpenAI` | Fixed: "ollama" | ✓ | ✗ |
| Custom | `AsyncOpenAI` | `CUSTOM_LLM_API_KEY` | Optional | ✗ |

Sources: [servers/fastapi/services/llm_client.py:123-162](), [servers/fastapi/utils/get_env.py:45-59](), [.github/workflows/test-all.yml:46-49]()

### Feature Flags

The `LLMClient` includes methods to check provider-specific feature availability:
- `enable_web_grounding()`: Disabled for Ollama/Custom [servers/fastapi/services/llm_client.py:90-96]().
- `use_tool_calls_for_structured_output()`: Specific to Custom provider configuration [servers/fastapi/services/llm_client.py:84-87]().
- `disable_thinking()`: Controlled by `DISABLE_THINKING` env var [servers/fastapi/services/llm_client.py:99-100]().

For details on environment variables and dynamic updates, see [Configuration Management](#4.2).

Sources: [servers/fastapi/services/llm_client.py:84-100]()

## Content Generation

The `LLMClient` provides three generation modes: unstructured, structured (JSON schema-validated), and streaming.

### Generation Pipeline

**Natural Language to Code Entity Space: Content Generation**

```mermaid
graph TD
    UserPrompt["User Prompt / Content<br/>(Natural Language)"]
    
    subgraph "LLM Utility Layer"
        GenOutline["generate_ppt_outline()<br/>[utils/llm_calls/generate_presentation_outlines.py]"]
        GenStructure["generate_presentation_structure()<br/>[utils/llm_calls/generate_presentation_structure.py]"]
        GenSlide["get_slide_content_from_type_and_outline()<br/>[utils/llm_calls/generate_slide_content.py]"]
    end

    subgraph "Client Implementation"
        LLMClient_Gen["LLMClient.generate_structured()<br/>[services/llm_client.py]"]
        LLMClient_Stream["LLMClient.stream_structured()<br/>[services/llm_client.py]"]
    end

    subgraph "Data Models (Code Entities)"
        OutlineModel["PresentationOutlineModel<br/>[models/presentation_outline_model.py]"]
        StructureModel["PresentationStructureModel<br/>[models/presentation_structure_model.py]"]
        SlideModel["SlideModel<br/>[models/sql/slide.py]"]
    end

    UserPrompt --> GenOutline
    GenOutline --> LLMClient_Stream
    LLMClient_Stream --> OutlineModel
    
    OutlineModel --> GenStructure
    GenStructure --> LLMClient_Gen
    LLMClient_Gen --> StructureModel
    
    StructureModel --> GenSlide
    GenSlide --> LLMClient_Gen
    LLMClient_Gen --> SlideModel
```

### Structured Generation

Structured generation ensures LLM responses conform to a JSON schema. The `LLMClient` handles this via:
- `generate_structured()`: Returns a parsed `dict` [servers/fastapi/services/llm_client.py:776]().
- `stream_structured()`: Yields string chunks that form a JSON object [servers/fastapi/services/llm_client.py:1225]().

Specific utilities like `generate_ppt_outline` use `get_presentation_outline_model_with_n_slides` to dynamically generate the Pydantic schema required for the LLM response [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:97]().

For details on prompt engineering and schema-based generation, see [Content Generation](#4.3).

Sources: [servers/fastapi/services/llm_client.py:776-835](), [servers/fastapi/services/llm_client.py:1225-1270](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125]()

## Error Handling

LLM operations are wrapped in specialized error handlers to provide consistent API responses even when upstream providers fail.

**Natural Language to Code Entity Space: Error Flow**

```mermaid
graph LR
    ProviderError["Provider API Error<br/>(e.g. Rate Limit, Auth)"]
    
    subgraph "Error Handling Logic"
        Handler["handle_llm_client_exceptions(e)<br/>[utils/llm_client_error_handler.py]"]
        OpenAIError["openai.OpenAIError"]
        HTTPExc["fastapi.HTTPException"]
    end

    subgraph "API Response Entities"
        APIError["APIErrorModel<br/>[models/api_error_model.py]"]
        SSEError["SSEErrorResponse<br/>[models/sse_response.py]"]
    end

    ProviderError --> OpenAIError
    OpenAIError --> Handler
    Handler --> HTTPExc
    HTTPExc --> APIError
    HTTPExc --> SSEError
```

The system uses `handle_llm_client_exceptions` to catch provider-specific errors (like OpenAI's `APIStatusError`) and convert them into standard FastAPI `HTTPException` objects [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:124](). In streaming contexts, these are yielded as `SSEErrorResponse` objects [servers/fastapi/api/v1/ppt/endpoints/outlines.py:76]().

For details on provider-specific error handling, see [Error Handling](#4.4).

Sources: [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:124](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:75-77](), [servers/fastapi/utils/llm_client_error_handler.py:1-20]()

---

# Page: Multi-Provider Architecture

# Multi-Provider Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



## Purpose and Scope

This document describes the `LLMClient` abstraction layer that enables Presenton to work with multiple LLM providers through a unified interface. The architecture supports five primary provider types: OpenAI, Google Gemini, Anthropic Claude, local Ollama models, and Custom OpenAI-compatible endpoints.

The system is designed to normalize differences in API protocols, message formats, and tool-calling mechanisms across these providers, allowing the rest of the backend to remain provider-agnostic.

**Sources:** [servers/fastapi/services/llm_client.py:1-121]()

---

## Provider Support Overview

The system supports distinct LLM provider types through the `LLMProvider` enum defined in `enums/llm_provider.py`.

| Provider | Description | Client Type | Configuration |
|----------|-------------|-------------|---------------|
| `OPENAI` | OpenAI GPT models | `AsyncOpenAI` | Requires `OPENAI_API_KEY` [servers/fastapi/services/llm_client.py:123-129]() |
| `GOOGLE` | Google Gemini models | `genai.Client` | Requires `GOOGLE_API_KEY` [servers/fastapi/services/llm_client.py:131-137]() |
| `ANTHROPIC` | Anthropic Claude models | `AsyncAnthropic` | Requires `ANTHROPIC_API_KEY` [servers/fastapi/services/llm_client.py:139-145]() |
| `OLLAMA` | Local Ollama models | `AsyncOpenAI` (compatible) | Optional `OLLAMA_URL` [servers/fastapi/services/llm_client.py:147-151]() |
| `CUSTOM` | Custom OpenAI-compatible endpoints | `AsyncOpenAI` | Requires `CUSTOM_LLM_URL` [servers/fastapi/services/llm_client.py:153-157]() |

Each provider has distinct implementation characteristics:
- **OpenAI**: Native JSON schema support with strict mode [servers/fastapi/services/llm_client.py:123-129]().
- **Google**: Native function calling with Google Search integration via the `google-genai` library [servers/fastapi/services/llm_client.py:131-137]().
- **Anthropic**: Tool-based structured output using specific content blocks [servers/fastapi/services/llm_client.py:139-145]().
- **Ollama**: OpenAI-compatible interface for local models, typically served on port 11434 [servers/fastapi/services/llm_client.py:147-151]().

**Sources:** [servers/fastapi/services/llm_client.py:103-162](), [servers/fastapi/enums/llm_provider.py:1-10]()

---

## LLMClient Architecture

### Core Class Structure

The `LLMClient` class acts as the primary orchestrator. It initializes the appropriate SDK client based on the environment configuration and delegates tool processing to the `LLMToolCallsHandler`.

**LLM Service Relationship Diagram**
```mermaid
graph TB
    subgraph "LLMClient Service Layer"
        LLMClient["LLMClient<br/>(services/llm_client.py)"]
        ToolHandler["LLMToolCallsHandler<br/>(services/llm_tool_calls_handler.py)"]
        
        LLMClient --> ToolHandler
    end
    
    subgraph "SDK Client Instances"
        LLMClient --> OpenAIClient["AsyncOpenAI<br/>(_get_openai_client)"]
        LLMClient --> GoogleClient["genai.Client<br/>(_get_google_client)"]
        LLMClient --> AnthropicClient["AsyncAnthropic<br/>(_get_anthropic_client)"]
        LLMClient --> OllamaClient["AsyncOpenAI<br/>(_get_ollama_client)"]
    end
    
    subgraph "Execution Methods"
        LLMClient --> Generate["generate()<br/>(Unstructured)"]
        LLMClient --> GenerateStructured["generate_structured()<br/>(JSON Schema)"]
        LLMClient --> Stream["stream()<br/>(Token streaming)"]
    end
```

The `LLMClient` class initializes by determining the provider from environment variables via `get_llm_provider()` and instantiating the corresponding client [servers/fastapi/services/llm_client.py:77-81]().

**Sources:** [servers/fastapi/services/llm_client.py:77-81](), [servers/fastapi/utils/llm_provider.py:1-20]()

### Provider Client Initialization

The initialization logic validates the presence of required API keys or URLs before returning a specialized client instance.

**Initialization Flow Diagram**
```mermaid
flowchart TD
    Start["LLMClient.__init__()"] --> GetProvider["get_llm_provider()"]
    GetProvider --> GetClient["_get_client()"]
    
    GetClient --> CheckProvider{"llm_provider"}
    
    CheckProvider -->|"LLMProvider.OPENAI"| OpenAI["_get_openai_client()"]
    CheckProvider -->|"LLMProvider.GOOGLE"| Google["_get_google_client()"]
    CheckProvider -->|"LLMProvider.ANTHROPIC"| Anthropic["_get_anthropic_client()"]
    CheckProvider -->|"LLMProvider.OLLAMA"| Ollama["_get_ollama_client()"]
    
    OpenAI --> ValidateKey1{"OPENAI_API_KEY?"}
    ValidateKey1 -->|No| Error1["HTTPException(400)"]
    ValidateKey1 -->|Yes| Return1["Return AsyncOpenAI"]
    
    Google --> ValidateKey2{"GOOGLE_API_KEY?"}
    ValidateKey2 -->|No| Error2["HTTPException(400)"]
    ValidateKey2 -->|Yes| Return2["Return genai.Client"]
```

**Sources:** [servers/fastapi/services/llm_client.py:103-162]()

---

## Message Format Translation

Each provider requires distinct message formats, defined in `models/llm_message.py`. The `LLMClient` performs translation from the internal `LLMMessage` format to provider-specific schemas.

| Internal Model | OpenAI / Ollama / Custom | Google | Anthropic |
|--------------|--------------------------|--------|-----------|
| `LLMSystemMessage` | `{"role": "system", ...}` | `system_instruction` param | `system` param |
| `LLMUserMessage` | `{"role": "user", ...}` | `Content(role="user")` | `{"role": "user", ...}` |
| `LLMAssistantMessage` | `{"role": "assistant", ...}` | `Content(role="model")` | `{"role": "assistant", ...}` |

**Sources:** [servers/fastapi/models/llm_message.py:1-60](), [servers/fastapi/services/llm_client.py:157-187]()

---

## Tool System Integration

### LLMToolCallsHandler Architecture

The `LLMToolCallsHandler` bridges the gap between the LLM's request for a function call and the actual Python execution.

**Tool Architecture Diagram**
```mermaid
graph TB
    subgraph "LLMToolCallsHandler (services/llm_tool_calls_handler.py)"
        Handler["LLMToolCallsHandler Class"]
        ToolsMap["tools_map: dict<br/>(Static Tools)"]
        DynamicTools["dynamic_tools: List<br/>(Runtime Tools)"]
        
        Handler --> ToolsMap
        Handler --> DynamicTools
    end
    
    subgraph "Tool Schema Parsing"
        Parse["parse_tool()"]
        Parse --> OpenAI["parse_tool_openai()"]
        Parse --> Google["parse_tool_google()"]
        Parse --> Anthropic["parse_tool_anthropic()"]
    end
```

The handler supports:
- **Static Tools**: Built-in tools like `SearchWebTool` and `GetCurrentDatetimeTool` [servers/fastapi/services/llm_tool_calls_handler.py:27-30]().
- **Dynamic Tools**: Tools defined at runtime, often used for slide-specific data extraction, stored in `self.dynamic_tools` [servers/fastapi/services/llm_tool_calls_handler.py:31-45]().
- **Schema Normalization**: Converting Pydantic models to JSON schemas. For example, `parse_tool_google` flattens schemas and removes titles, while `parse_tool_anthropic` wraps schemas in `input_schema` [servers/fastapi/services/llm_tool_calls_handler.py:94-116]().

**Sources:** [servers/fastapi/services/llm_tool_calls_handler.py:21-116](), [servers/fastapi/utils/schema_utils.py:136-180]()

### Tool Call Execution Flow

The execution logic ensures that tool results are wrapped in the correct message model for the provider's recursion logic (handling follow-up responses after a tool call).

**Execution Sequence Diagram**
```mermaid
sequenceDiagram
    participant Client as LLMClient (services/llm_client.py)
    participant Handler as LLMToolCallsHandler (services/llm_tool_calls_handler.py)
    
    Client->>Handler: handle_tool_calls_openai/google/anthropic(tool_calls)
    loop For each tool_call
        Handler->>Handler: get_tool_handler(tool_name)
        Handler->>Handler: Execute tool logic
    end
    Handler-->>Client: Return List[LLMMessage]
```

**Sources:** [servers/fastapi/services/llm_tool_calls_handler.py:118-178]()

---

## Implementation Details for Specific Providers

### Ollama Provider (Local LLM)
Ollama is treated as an OpenAI-compatible endpoint. The system defaults to `http://localhost:11434/v1` if no `OLLAMA_URL` is provided. The `_get_ollama_client` method returns an `AsyncOpenAI` instance configured with this local base URL [servers/fastapi/services/llm_client.py:147-151]().

### Custom Provider
Similar to Ollama, the `CUSTOM` provider uses the `AsyncOpenAI` client but requires a `CUSTOM_LLM_URL` and `CUSTOM_LLM_KEY`. This allows integration with any OpenAI-compatible inference server (e.g., vLLM, LM Studio) [servers/fastapi/services/llm_client.py:153-157]().

**Sources:** [servers/fastapi/services/llm_client.py:147-157]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page documents the configuration management system for LLM and image providers in Presenton. It covers how API keys, model selections, and provider settings are managed across different deployment modes, stored in configuration files, validated at startup and runtime, and exposed through the user interface.

For information about how these configurations are used to instantiate LLM clients and perform content generation, see [Multi-Provider Architecture](4.1) and [Content Generation](4.3).

## Configuration Architecture Overview

The configuration system bridges the gap between static environment variables and dynamic user-driven settings.

```mermaid
graph TB
    subgraph "Configuration Sources"
        DockerEnv["Docker Environment Variables"]
        DotEnv[".env File"]
    end
    
    subgraph "Storage"
        UserConfigFile["userConfig.json<br/>(USER_CONFIG_PATH)"]
        EnvVars["Process Environment Variables"]
    end
    
    subgraph "FastAPI Backend (Python)"
        Middleware["UserConfigEnvUpdateMiddleware"]
        GetEnvFuncs["get_env.py"]
        UserConfigUtils["user_config.py"]
        ModelValidation["model_availability.py"]
    end
    
    subgraph "Next.js Frontend (TypeScript)"
        UserConfigAPI["/api/user-config<br/>GET/POST"]
        LLMSelectionUI["LLMSelection.tsx"]
        StoreHelpers["storeHelpers.ts"]
    end
    
    subgraph "Consumers"
        LLMClient["LLMProvider Service"]
        ImageGenService["ImageGenerationService"]
    end
    
    DockerEnv --> UserConfigUtils
    DotEnv --> UserConfigUtils
    
    UserConfigFile --> UserConfigUtils
    UserConfigUtils --> Middleware
    Middleware -->|Per-request update| EnvVars
    
    EnvVars --> GetEnvFuncs
    GetEnvFuncs --> LLMClient
    GetEnvFuncs --> ImageGenService
    
    LLMSelectionUI --> StoreHelpers
    StoreHelpers --> UserConfigAPI
    UserConfigAPI -->|Read/Write| UserConfigFile
```

**Diagram: Configuration Data Flow**

Sources: [.github/workflows/test-all.yml:51-58](), [.gitignore:1-4]()

## Configuration Modes

Presenton supports two distinct configuration modes, controlled by the `CAN_CHANGE_KEYS` environment variable.

### Static Mode (CAN_CHANGE_KEYS=false)

In static mode, all configuration is provided via environment variables at container startup and cannot be modified at runtime via the UI.

**Characteristics:**
- Configuration provided exclusively through environment variables.
- Model and API key validation performed at startup.
- `/api/user-config` endpoint returns 403 Forbidden in strict environments.

**Validation Behavior:**
When `CAN_CHANGE_KEYS` is false, the backend performs strict validation of the selected providers:

1.  **LLM Validation**: Checks if the required API key (e.g., `OPENAI_API_KEY`) is present and ensures the selected model is valid.
2.  **Ollama Pulling**: If Ollama is selected, the system checks if the model is supported and can trigger an automatic pull if missing.
3.  **Image Provider Validation**: If image generation is enabled, it verifies API keys for Pexels, Pixabay, Google, or OpenAI based on the `IMAGE_PROVIDER` setting.

### Dynamic Mode (CAN_CHANGE_KEYS=true)

In dynamic mode, users can modify LLM and image provider settings through the web UI.

**Characteristics:**
- Configuration is persisted to a JSON file (path defined by `USER_CONFIG_PATH`).
- Changes are applied on each request via middleware that updates the environment context.
- UI components provide interactive model fetching and selection.

Sources: [.github/workflows/test-all.yml:51-58]()

## Configuration Data Model

The configuration is structured as a flat object containing settings for all supported providers.

### LLMConfig Schema
The core configuration object includes fields for multiple providers:

| Field | Description |
| :--- | :--- |
| `LLM` | Primary text provider (openai, google, anthropic, ollama, custom, codex) |
| `IMAGE_PROVIDER` | Selected image generator (pexels, pixabay, dall-e-3, gpt-image-1.5, gemini_flash, nanobanana_pro, comfyui) |
| `DISABLE_IMAGE_GENERATION` | Boolean flag to turn off all image generation |
| `WEB_GROUNDING` | Enable search/grounding features for supported models |
| `EXTENDED_REASONING` | Enable thinking/reasoning for models like Claude |

Sources: [.github/workflows/test-all.yml:57-58]()

## Configuration UI and State Management

The frontend provides a complex configuration interface that handles provider-specific settings and real-time validation.

```mermaid
graph TD
    subgraph "Frontend Components"
        LLMSelection["LLMSelection.tsx"]
        TextProvider["TextProvider.tsx"]
        ImageSelection["ImageSelectionConfig.tsx"]
        CodexConfig["CodexConfig.tsx"]
    end

    subgraph "Utility Logic"
        ProviderUtils["providerUtils.ts"]
        StoreHelpers["storeHelpers.ts"]
    end

    LLMSelection --> ProviderUtils
    TextProvider --> API_Models["/api/v1/ppt/.../models/available"]
    
    LLMSelection --> StoreHelpers
    StoreHelpers -->|POST| API_Config["/api/user-config"]
    
    CodexConfig -->|OAuth Flow| API_Codex["/api/v1/ppt/codex/auth/..."]
```

**Diagram: UI Configuration Flow**

### Provider Selection Logic
When a user changes the primary LLM provider, the system automatically suggests a compatible image provider:
- **OpenAI** defaults to `gpt-image-1.5` or `dall-e-3`.
- **Google** defaults to `gemini_flash`.
- **Others** default to stock providers like `pexels`.

### Configuration Validation
Before saving, the frontend runs validation to ensure all required fields for the active provider are present:
- **Ollama**: Checks for `OLLAMA_URL` and `OLLAMA_MODEL`.
- **Custom**: Checks for `CUSTOM_LLM_URL` and `CUSTOM_MODEL`.
- **API Keys**: Verifies keys for OpenAI, Google, Anthropic, Pexels, and Pixabay.

## Dynamic Configuration Persistence

When a user saves configuration in the UI, the data follows this path:

1.  **Client Request**: The frontend dispatches a POST request to `/api/user-config`.
2.  **API Route**: The server-side route handler merges the incoming configuration with the existing configuration stored on disk.
3.  **Merging Logic**: Every field (LLM, API Keys, Models, Quality settings) is checked; if the new value is missing, the existing value is preserved to prevent accidental deletion of sensitive keys.
4.  **File Update**: The merged configuration is written back to the path specified by `USER_CONFIG_PATH` (defaulting to `user_data/user_config.json`).
5.  **State Update**: The frontend Redux store is updated to reflect the new active settings.

Sources: [.gitignore:10-11]()

## Image Generation Configuration

The `ImageGenerationService` dynamically configures itself based on environment variables and user settings.

### Provider Mapping
The service uses helper functions to determine the active provider and select the corresponding generation function:
- `is_pixabay_selected()` maps to `get_image_from_pixabay`.
- `is_dalle3_selected()` maps to `generate_image_openai_dalle3`.
- `is_comfyui_selected()` maps to `generate_image_comfyui`.

### Quality Settings
Certain providers support quality tiers retrieved from the environment:
- **DALL-E 3**: Supports `standard` or `hd`.
- **GPT Image 1.5**: Supports `low`, `medium`, or `high`.

Sources: [.github/workflows/test-all.yml:58]()

## Codex (ChatGPT) OAuth Configuration

The Codex provider (ChatGPT Plus/Pro integration) uses a specialized OAuth-based configuration flow rather than a simple API key.

1.  **Initiation**: The UI calls `/api/v1/ppt/codex/auth/initiate` to get a session and login URL.
2.  **Polling**: The frontend polls for the session status until the user completes the browser-based login.
3.  **Persistence**: Upon success, tokens and account metadata (Account ID, Pro status) are stored in the user configuration file.

---

# Page: Content Generation

# Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This page documents the LLM utility functions that power Presenton's AI-driven content generation. It covers prompt engineering strategies, schema-based structured output, streaming generation, and response processing. For information about LLM provider configuration and routing, see [Multi-Provider Architecture](). For error handling patterns, see [Error Handling](). For the overall generation pipeline flow, see [Generation Pipeline]().

---

## Purpose and Scope

Content generation in Presenton is handled by a collection of specialized utility functions located in `servers/fastapi/utils/llm_calls/`. These functions use the `LLMClient` to interact with configured LLM providers and generate structured content conforming to predefined JSON schemas. This page explains:

- The core content generation functions and their responsibilities.
- System and user prompt engineering patterns for different generation tasks.
- JSON schema validation and manipulation techniques using `schema_utils.py`.
- Streaming vs. synchronous generation modes.
- Response parsing and error handling.

---

## Content Generation Functions Overview

Presenton employs specialized utility functions to handle different content generation tasks. Each function is optimized for a specific stage of the presentation creation workflow.

**Function Responsibilities**

| Function | Purpose | Output Schema | Streaming Support |
|----------|---------|---------------|-------------------|
| `generate_ppt_outline` | Generate slide topics/outlines from user prompt | `PresentationOutlineModel` | Yes (SSE) |
| `generate_presentation_structure` | Map outlines to layout templates | `PresentationStructureModel` | No |
| `get_slide_content_from_type_and_outline` | Generate slide content for a specific layout | Layout-specific schema | No |
| `get_edited_slide_content` | Edit existing slide based on prompt | Layout-specific schema | No |
| `get_slide_layout_from_prompt` | Select a new layout based on an edit prompt | `SlideLayoutIndex` | No |
| `get_edited_slide_html` | Direct HTML modification via prompt | Raw HTML String | No |

**Content Generation Function Architecture**

The following diagram bridges the Natural Language space (User Prompts) to the Code Entity space by showing how specific API routes trigger LLM utility functions.

```mermaid
graph TB
    subgraph "Natural Language Space (API Endpoints)"
        StreamOutlines["/outlines/stream/{id}<br/>stream_outlines()"]
        PreparePresentation["/presentation/prepare<br/>prepare_presentation()"]
        EditSlideRoute["/presentation/edit<br/>edit_presentation()"]
    end
    
    subgraph "Code Entity Space (LLM Utility Functions)"
        GenOutline["generate_ppt_outline()<br/>utils/llm_calls/generate_presentation_outlines.py"]
        GenStructure["generate_presentation_structure()<br/>utils/llm_calls/generate_presentation_structure.py"]
        GenSlideContent["get_slide_content_from_type_and_outline()<br/>utils/llm_calls/generate_slide_content.py"]
        EditSlide["get_edited_slide_content()<br/>utils/llm_calls/edit_slide.py"]
        SelectLayout["get_slide_layout_from_prompt()<br/>utils/llm_calls/select_slide_type_on_edit.py"]
    end
    
    subgraph "LLM Client & Infrastructure"
        LLMClient["LLMClient<br/>services/llm_client.py"]
        StreamMethod["stream_structured()"]
        GenerateMethod["generate_structured()"]
        DynamicModels["get_presentation_outline_model_with_n_slides()"]
    end
    
    StreamOutlines --> GenOutline
    PreparePresentation --> GenStructure
    EditSlideRoute --> EditSlide
    EditSlideRoute --> SelectLayout
    
    GenOutline --> StreamMethod
    GenStructure --> GenerateMethod
    GenSlideContent --> GenerateMethod
    EditSlide --> GenerateMethod
    SelectLayout --> GenerateMethod
    
    StreamMethod --> LLMClient
    GenerateMethod --> LLMClient
    
    GenOutline --> DynamicModels
```

Sources: [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-135](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-153](), [servers/fastapi/utils/llm_calls/edit_slide.py:79-120](), [servers/fastapi/utils/llm_calls/select_slide_type_on_edit.py:39-67](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:28-113](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:174-210]()

---

## Prompt Engineering Patterns

All content generation functions follow a consistent two-message pattern: a `LLMSystemMessage` that defines behavior and constraints, and a `LLMUserMessage` that provides input data.

### System Prompt Construction

System prompts establish the LLM's role, incorporate user configuration (tone, verbosity, instructions), and define output constraints.

**Common System Prompt Components**

1. **Role Definition**: Establishes the LLM's expertise (e.g., "You are an expert presentation creator" [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:19-19]()).
2. **User Instructions Integration**: Conditionally includes custom instructions with `{"# User Instruction:" if instructions else ""}` [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:23-24]().
3. **Tone and Verbosity**: Applies formatting preferences that affect content style [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:26-30]().
4. **Constraint Enforcement**: Specifies character limits, markdown usage, and language requirements. For instance, slide content generation strictly forbids emojis [servers/fastapi/utils/llm_calls/generate_slide_content.py:45-45]().
5. **Schema Compliance**: References JSON schemas or output formats.

**Slide Content Generation System Prompt Pattern**

The slide content generator includes verbosity-specific guidance that directly impacts content length relative to the schema's `max character limit`:

```python
# From servers/fastapi/utils/llm_calls/generate_slide_content.py:47-50
# For verbosity:
#   - If verbosity is 'concise', then generate description as 1/3 or lower of the max character limit.
#   - If verbosity is 'standard', then generate description as 2/3 of the max character limit.
#   - If verbosity is 'text-heavy', then generate description as 3/4 or higher of the max character limit.
```

Sources: [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:12-44](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:12-64](), [servers/fastapi/utils/llm_calls/edit_slide.py:12-39]()

### User Prompt Construction

User prompts provide the actual data to be processed, including current date/time, language preferences, and input content.

**Outline Generation User Prompt**

```python
# From servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:47-60
def get_user_prompt(
    content: str,
    n_slides: int,
    language: str,
    additional_context: Optional[str] = None,
):
    return f"""
        **Input:**
        - User provided content: {content or "Create presentation"}
        - Output Language: {language}
        - Number of Slides: {n_slides}
        - Current Date and Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        - Additional Information: {additional_context or ""}
    """
```

The current date/time injection enables time-aware content generation, allowing the LLM to reference recent events or provide timely information [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:58]().

Sources: [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:47-60](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:67-80]()

---

## Schema-Based Generation

All structured content generation relies on JSON schemas to enforce output format and constraints. Schemas are manipulated dynamically using `schema_utils.py`.

### Schema Manipulation Utilities

The `schema_utils.py` module (referenced in utility calls) provides functions for runtime schema modification:

**Schema Manipulation Workflow**

| Step | Action | Code Entity |
|----------|---------|----------------|
| 1 | Remove internal fields | `remove_fields_from_schema` [servers/fastapi/utils/llm_calls/generate_slide_content.py:112-114]() |
| 2 | Inject metadata fields | `add_field_in_schema` [servers/fastapi/utils/llm_calls/generate_slide_content.py:115-126]() |
| 3 | Enforce strictness | `strict=True` in `client.generate_structured` [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:130-130]() |

**Adding Speaker Notes to Slides**

Speaker notes are added to all slide content schemas dynamically to ensure the LLM provides narration for every slide:

```python
# From servers/fastapi/utils/llm_calls/generate_slide_content.py:115-126
response_schema = add_field_in_schema(
    response_schema,
    {
        "__speaker_note__": {
            "type": "string",
            "minLength": 100,
            "maxLength": 250,
            "description": "Speaker note for the slide",
        }
    },
    True,
)
```

Sources: [servers/fastapi/utils/llm_calls/generate_slide_content.py:112-126](), [servers/fastapi/utils/llm_calls/edit_slide.py:90-104]()

### Dynamic Schema Generation

For outline and structure generation, schemas are created dynamically based on the requested number of slides to enforce exact counts via Pydantic `min_items` and `max_items` constraints:

**Dynamic Outline Model**

```python
# From servers/fastapi/utils/get_dynamic_models.py:10-25
def get_presentation_outline_model_with_n_slides(n_slides: int):
    class PresentationOutlineModelWithNSlides(PresentationOutlineModel):
        slides: List[SlideOutlineModelWithNSlides] = Field(
            min_items=n_slides,
            max_items=n_slides,
        )
    return PresentationOutlineModelWithNSlides
```

Sources: [servers/fastapi/utils/get_dynamic_models.py:10-37](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:97-98]()

---

## Streaming and SSE Integration

Streaming generation enables real-time content delivery to the frontend via Server-Sent Events (SSE).

### Outline Streaming Implementation

The `/outlines/stream/{id}` endpoint in `servers/fastapi/api/v1/ppt/endpoints/outlines.py` uses `generate_ppt_outline` to stream partial JSON chunks:

```python
# From servers/fastapi/api/v1/ppt/endpoints/outlines.py:61-82
async for chunk in generate_ppt_outline(...):
    await asyncio.sleep(0) # Yield control to event loop

    yield SSEResponse(
        event="response",
        data=json.dumps({"type": "chunk", "chunk": chunk}),
    ).to_string()

    presentation_outlines_text += chunk
```

The accumulated text is later parsed using `dirtyjson.loads()` to handle potential formatting issues during streaming [servers/fastapi/api/v1/ppt/endpoints/outlines.py:86-89]().

### Presentation Structure to Slide Data Flow

The following diagram illustrates how the system transitions from the initial natural language request to structured slide data.

```mermaid
graph LR
    subgraph "Natural Language"
        UserPrompt["User Prompt<br/>'AI in Healthcare'"]
    end
    
    subgraph "Structured Entities"
        Outline["PresentationOutlineModel<br/>(List of Slide Titles/Context)"]
        Structure["PresentationStructureModel<br/>(List of Layout Indices)"]
        SlideData["SlideModel.content<br/>(JSON per slide)"]
    end
    
    UserPrompt -- "generate_ppt_outline()" --> Outline
    Outline -- "generate_presentation_structure()" --> Structure
    Structure -- "get_slide_content_from_type_and_outline()" --> SlideData
```

Sources: [servers/fastapi/api/v1/ppt/endpoints/outlines.py:61-104](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:174-210]()

---

## Response Processing and Validation

After LLM generation, responses undergo validation and parsing to ensure they can be saved to the database.

### JSON Parsing
The system uses `dirtyjson` to handle common LLM output errors like trailing commas or missing quotes in JSON blocks [servers/fastapi/api/v1/ppt/endpoints/outlines.py:88-89](). Note that `dirtyjson` is a required dependency for the FastAPI environment [servers/fastapi/pyproject.toml:48-48]().

### Error Handling
All content generation functions wrap LLM client calls in `handle_llm_client_exceptions(e)` to transform provider-specific errors (like OpenAI API errors) into standard FastAPI `HTTPException` responses [servers/fastapi/utils/llm_calls/generate_slide_content.py:150-152]().

Sources: [servers/fastapi/api/v1/ppt/endpoints/outlines.py:86-95](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:150-152](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:123-124](), [.github/workflows/test-all.yml:48-48]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



## Purpose and Scope

This document describes the error handling mechanisms in Presenton's LLM integration layer and presentation generation pipeline. It covers:

- Centralized error handling for LLM provider API errors via `handle_llm_client_exceptions`.
- Error propagation patterns across synchronous, streaming, and asynchronous generation modes.
- Provider-specific exception handling for OpenAI, Anthropic, and Google GenAI.
- SSE-based error responses for real-time streaming and frontend error handling.

For information about LLM provider configuration and selection, see [4.2 Configuration Management](). For details on content generation workflows, see [4.3 Content Generation]().

---

## Error Handling Architecture

The error handling system uses a centralized handler to normalize errors from different LLM providers into FastAPI `HTTPException` objects. Errors are propagated differently depending on the generation mode (synchronous, streaming, or asynchronous).

### Logic Flow: Natural Language to Code Entities

The following diagram maps high-level error scenarios to specific code entities and propagation paths.

**Diagram: Error Propagation Workflow**
```mermaid
graph TB
    subgraph "LLM_Provider_APIs"
        ["OpenAI_SDK"]
        ["Anthropic_SDK"]
        ["Google_GenAI_SDK"]
    end
    
    subgraph "LLM_Client_Layer"
        LLMC["LLMClient<br/>services/llm_client.py"]
        ToolH["LLMToolCallsHandler<br/>services/llm_tool_calls_handler.py"]
    end
    
    subgraph "Centralized_Normalization"
        ErrorHandler["handle_llm_client_exceptions<br/>utils/llm_client_error_handler.py"]
    end
    
    subgraph "Propagation_Patterns"
        SyncMode["Synchronous_Pattern<br/>raise_HTTPException"]
        StreamMode["Streaming_Pattern<br/>yield_HTTPException"]
        AsyncMode["Async_Pattern<br/>Update_AsyncPresentationGenerationTaskModel"]
    end
    
    ["OpenAI_SDK"] --> LLMC
    ["Anthropic_SDK"] --> LLMC
    ["Google_GenAI_SDK"] --> LLMC
    
    LLMC -->|"Caught Exception"| ErrorHandler
    ToolH -->|"Tool Not Found"| ErrorHandler
    
    ErrorHandler --> SyncMode
    ErrorHandler --> StreamMode
    ErrorHandler --> AsyncMode
```
Sources: [servers/fastapi/services/llm_client.py:6-22](), [servers/fastapi/utils/llm_client_error_handler.py:1-19](), [servers/fastapi/services/llm_tool_calls_handler.py:45-45]()

---

## Central Error Handler

The `handle_llm_client_exceptions` function provides a unified interface for converting provider-specific API errors into FastAPI `HTTPException` objects.

### Implementation Details

Located at `servers/fastapi/utils/llm_client_error_handler.py`, this utility handles the mapping of external library exceptions to internal API responses.

| Exception Class | Source Provider | Resulting Message Prefix |
| :--- | :--- | :--- |
| `OpenAIError` | OpenAI / Ollama / Custom | "OpenAI API error: ..." |
| `GoogleAPIError` | Google GenAI | "Google API error: ..." |
| `AnthropicAPIError` | Anthropic | "Anthropic API error: ..." |
| Generic `Exception` | Any other | "LLM API error: ..." |

Sources: [servers/fastapi/utils/llm_client_error_handler.py:8-18]()

### Client Initialization Errors
The `LLMClient` itself performs early validation during initialization. If required environment variables (like API keys) are missing, it raises an `HTTPException` with a 400 status code immediately.

- **OpenAI:** Checks `get_openai_api_key_env()` [servers/fastapi/services/llm_client.py:124-128]().
- **Google:** Checks `get_google_api_key_env()` [servers/fastapi/services/llm_client.py:132-136]().
- **Anthropic:** Checks `get_anthropic_api_key_env()` [servers/fastapi/services/llm_client.py:140-144]().
- **Codex:** Validates OAuth tokens and handles auto-refresh logic, raising 400 if the token is missing [servers/fastapi/services/llm_client.py:170-175]().

Sources: [servers/fastapi/services/llm_client.py:123-175]()

---

## Tool Call Error Handling

The `LLMToolCallsHandler` manages errors related to function calling and tool execution.

### Tool Resolution Errors
If an LLM requests a tool that is not registered in the `tools_map` or `dynamic_tools` list, the handler raises a 500 error.
- **Code Site:** [servers/fastapi/services/llm_tool_calls_handler.py:45-45]()

### Schema Validation Errors
During tool parsing, if the provider is not recognized, a `ValueError` is raised to prevent malformed tool definitions from being sent to the LLM.
- **Code Site:** [servers/fastapi/services/llm_tool_calls_handler.py:64-67]()

Sources: [servers/fastapi/services/llm_tool_calls_handler.py:27-45](), [servers/fastapi/services/llm_tool_calls_handler.py:57-67]()

---

## Propagation Patterns

Presenton uses different error propagation strategies depending on the generation mode.

### 1. Synchronous Pattern
In synchronous endpoints (e.g., standard POST requests), exceptions are caught by a try-except block and re-raised as `HTTPException` to be handled by FastAPI's default exception handlers.

**Example: Presentation Generation**
The `generate_presentation_handler` is wrapped in a block that catches any exception, converts it via the error handler, and raises a 500 status code to the client.

### 2. Streaming Pattern (SSE)
Streaming endpoints (using Server-Sent Events) cannot simply raise an exception after the headers have been sent. Instead, they yield a specialized error object.

**Diagram: SSE Error Flow**
```mermaid
sequenceDiagram
    participant C as "Client (Frontend)"
    participant E as "Endpoint (FastAPI)"
    participant L as "LLMClient"
    
    E->>L: "stream_generate()"
    L-->>E: "Yield Data Chunk"
    E-->>C: "SSE event: response (data)"
    L-->>E: "Exception (e.g. Rate Limit)"
    E->>E: "handle_llm_client_exceptions(e)"
    E-->>C: "SSE event: error (detail)"
    Note over E,C: "Stream Closed"
```

### 3. Asynchronous Pattern
For background tasks, errors are persisted to the database so they can be retrieved via polling.

- **Task Update:** The background task catches exceptions and updates the `AsyncPresentationGenerationTaskModel` with `status='error'` and the specific error message.
- **Webhook Notification:** A `PRESENTATION_GENERATION_FAILED` webhook is dispatched containing the error details.

---

## Document Processing Errors

The `DocumentsLoader` service handles errors related to file ingestion and parsing.

### File Validation
Before processing, the loader verifies file existence. If a file path provided in the request does not exist on the server, it raises a 404 error.
- **Code Site:** [servers/fastapi/services/documents_loader.py:46-49]()

### Parsing Failures
The loader utilizes `DoclingService` for complex document types (PDF, Word, PPTX). If the underlying service fails to parse a document into Markdown, the exception propagates up to the generation handler.
- **Code Site:** [servers/fastapi/services/documents_loader.py:83-83](), [servers/fastapi/services/documents_loader.py:95-98]()

Sources: [servers/fastapi/services/documents_loader.py:45-98]()

---

## Schema and Validation Errors

Presenton performs strict schema validation to ensure LLM outputs match the expected presentation structure.

- **Strict JSON Schema:** The `ensure_strict_json_schema` utility mutates schemas to enforce `additionalProperties: false` and ensures all properties are marked as `required` for OpenAI's strict mode [servers/fastapi/utils/schema_utils.py:136-179]().
- **Normalization:** `normalize_output_schema` validates that the provided schema is either a valid Pydantic model or a plain JSON object, raising a `ValueError` otherwise [servers/fastapi/utils/schema_utils.py:46-65]().

Sources: [servers/fastapi/utils/schema_utils.py:46-65](), [servers/fastapi/utils/schema_utils.py:136-179]()

---

# Page: Presentation Generation

# Presentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



## Purpose and Scope

This document provides a high-level guide to the AI-powered presentation generation pipeline in Presenton. It describes the multi-phase workflow that transforms raw user input (prompts or documents) into a structured, styled, and editable presentation. 

This page serves as a parent for detailed technical documentation on specific pipeline components.

---

## Generation Workflow Overview

The generation process is a modular pipeline consisting of five primary phases. This architecture allows for real-time feedback via streaming and parallel processing of heavy assets.

### High-Level Pipeline Phases

| Phase | Description | Key Code Entities |
|:---|:---|:---|
| **1. Input & Processing** | User provides prompts and optional documents. | `UploadPage`, `DocumentsLoader`, `PresentationGenerationApi.uploadDoc` |
| **2. Outline Generation** | LLM creates a slide-by-slide text outline via SSE. | `generate_ppt_outline`, `OUTLINES_ROUTER`, `stream_outlines` |
| **3. Structure & Layout** | AI selects the best visual layout for each slide. | `generate_presentation_structure`, `PresentationLayoutModel`, `PresentationStructureModel` |
| **4. Content Generation** | LLM populates layouts based on the outline. | `get_slide_content_from_type_and_outline`, `SlideModel` |
| **5. Asset Fetching** | Icons and images are generated or searched. | `ImageGenerationService`, `process_slide_and_fetch_assets`, `PresentationGenerationApi.generateImage` |

**Sources**: [servers/fastapi/api/v1/ppt/endpoints/presentation.py:129-171](), [servers/nextjs/app/(presentation-generator)/upload/components/UploadPage.tsx:95-109](), [servers/nextjs/app/(presentation-generator)/services/api/presentation-generation.ts:63-114]()

---

## System Architecture: Natural Language to Code Entities

The following diagrams bridge the gap between user intent (Natural Language Space) and the backend implementation (Code Entity Space).

### Phase 1 & 2: From Prompt to Outline
This diagram shows how user configuration is ingested and transformed into a structured outline using Server-Sent Events (SSE).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt & Docs"]
        ToneSettings["Tone & Verbosity"]
    end

    subgraph "Code Entity Space (Backend/Frontend)"
        UploadComp["UploadPage.tsx"]
        DocPreview["DocumentPreviewPage.tsx"]
        CreateEP["POST /presentation/create"]
        StreamEP["GET /outlines/stream/{id}"]
        LLMOutline["generate_ppt_outline()"]
        DocLoader["DocumentsLoader"]
        PModel["PresentationModel (SQLModel)"]
        ApiSvc["PresentationGenerationApi.ts"]
    end

    UserPrompt --> UploadComp
    ToneSettings --> UploadComp
    UploadComp --> ApiSvc
    DocPreview --> ApiSvc
    ApiSvc --> CreateEP
    CreateEP --> PModel
    PModel --> StreamEP
    StreamEP --> DocLoader
    DocLoader --> LLMOutline
    LLMOutline -- "Streams JSON Chunks" --> PModel
```
**Sources**: [servers/fastapi/api/v1/ppt/endpoints/outlines.py:28-113](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125](), [servers/nextjs/app/(presentation-generator)/upload/components/UploadPage.tsx:150-178](), [servers/nextjs/app/(presentation-generator)/documents-preview/components/DocumentPreviewPage.tsx:137-187]()

### Phase 3 & 4: From Outline to Visual Slides
This diagram illustrates how the text outline is mapped to visual layouts and populated with detailed content.

```mermaid
graph TD
    subgraph "Natural Language Space"
        OutlineText["Markdown Outline"]
        VisualIntent["Layout Selection"]
    end

    subgraph "Code Entity Space (Backend)"
        PrepareEP["POST /presentation/prepare"]
        GenStructure["generate_presentation_structure()"]
        GenContent["get_slide_content_from_type_and_outline()"]
        EditSlide["get_edited_slide_content()"]
        SModel["SlideModel (SQLModel)"]
        LayoutModel["PresentationLayoutModel"]
        PPage["PresentationPage.tsx"]
    end

    OutlineText --> PrepareEP
    PrepareEP --> GenStructure
    GenStructure --> LayoutModel
    LayoutModel --> GenContent
    GenContent --> SModel
    PPage -- "User Prompt Edit" --> EditSlide
    EditSlide --> SModel
```
**Sources**: [servers/fastapi/api/v1/ppt/endpoints/presentation.py:174-255](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-135](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-153](), [servers/fastapi/utils/llm_calls/edit_slide.py:79-116](), [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:25-65]()

---

## Detailed Component Overviews

### [Generation Pipeline](#5.1)
The end-to-end workflow can be triggered interactively via the UI or programmatically via the API. The `create_presentation` and `prepare_presentation` endpoints in the backend orchestrate the transition between phases.
For details, see [Generation Pipeline](#5.1).

### [Document Processing](#5.2)
Presenton supports "Chat with PDF/Doc" features. The `DocumentsLoader` class handles file ingestion, text extraction, and context preparation for the LLM. Users can preview and edit extracted text in `DocumentPreviewPage`.
For details, see [Document Processing](#5.2).

### [Outline & Structure Generation](#5.3)
Before slides are rendered, the system generates a `PresentationOutlineModel` via `generate_ppt_outline`. Then, the `generate_presentation_structure` function uses LLM reasoning to pick the most appropriate visual layout index from a `PresentationLayoutModel` for each slide.
For details, see [Outline & Structure Generation](#5.3).

### [Slide Content Generation](#5.4)
This phase transforms the high-level outline into specific fields required by the chosen layout. It uses `get_slide_content_from_type_and_outline` to generate structured JSON matching the slide's specific schema, including `__speaker_note__`.
For details, see [Slide Content Generation](#5.4).

### [Asset Generation](#5.5)
While text is being generated, the `ImageGenerationService` works to fetch stock photos or generate custom AI images. The LLM provides `__image_prompt__` or `__icon_query__` fields which are then processed by `process_slide_and_fetch_assets`.
For details, see [Asset Generation](#5.5).

### [Real-time Streaming](#5.6)
To minimize perceived latency, Presenton uses `StreamingResponse` with `text/event-stream` for outlines. The frontend `usePresentationStreaming` hook listens for these events to update the UI slide-by-slide in the `PresentationPage`.
For details, see [Real-time Streaming](#5.6).

### [Asynchronous Generation](#5.7)
For API users or background workflows, the system supports tracking via `AsyncPresentationGenerationTaskModel`. This allows for polling status and handling long-running generation tasks without blocking the request.
For details, see [Asynchronous Generation](#5.7).

---

## Summary Table: Key Data Models

| Model Name | File Path | Purpose |
|:---|:---|:---|
| `PresentationModel` | [servers/fastapi/models/sql/presentation.py:13]() | Main database record for a presentation. |
| `SlideModel` | [servers/fastapi/models/sql/slide.py:1]() | Stores content, speaker notes, and layout ID for an individual slide. |
| `PresentationOutlineModel` | [servers/fastapi/models/presentation_outline_model.py:1]() | Intermediate text-only structure containing slide outlines. |
| `PresentationStructureModel` | [servers/fastapi/models/presentation_structure_model.py:1]() | Mapping of slide outlines to specific layout indices. |

**Sources**: [servers/fastapi/models/sql/presentation.py:13-44](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:21-32](), [servers/fastapi/models/presentation_outline_model.py:11-24]()

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the complete presentation generation pipeline from user input to final export. The pipeline orchestrates multiple LLM calls, asset generation, and database operations to produce a fully-formatted presentation.

The pipeline is primarily managed within the FastAPI backend, utilizing a series of specialized utility functions and services to transform natural language prompts and documents into structured slide data.

---

## Pipeline Overview

The generation pipeline consists of five sequential phases typically orchestrated by the `generate_presentation_handler` function. Each phase produces outputs consumed by subsequent phases.

### Phase Execution Flow

```mermaid
graph TB
    Input["User Input<br/>GeneratePresentationRequest"]
    
    Phase1["Phase 1: Outline Generation<br/>generate_ppt_outline()"]
    Phase2["Phase 2: Structure Generation<br/>generate_presentation_structure()"]
    Phase3["Phase 3: Content Generation<br/>get_slide_content_from_type_and_outline()"]
    Phase4["Phase 4: Asset Generation<br/>process_slide_and_fetch_assets()"]
    Phase5["Phase 5: Export<br/>export_presentation()"]
    
    Output["Output<br/>PresentationPathAndEditPath"]
    
    DB1[("PresentationModel<br/>created")]
    DB2[("SlideModel[]<br/>created")]
    
    Input --> Phase1
    Phase1 --> |"PresentationOutlineModel"| Phase2
    Phase2 --> |"PresentationStructureModel"| Phase3
    Phase3 --> |"SlideModel[]"| Phase4
    Phase4 --> DB1
    Phase4 --> DB2
    DB2 --> Phase5
    Phase5 --> Output
    
    Phase1 -.-> |"optional"| DocLoad["DocumentsLoader<br/>extract context"]
    Phase1 -.-> |"optional"| WebSearch["SearchWebTool<br/>web grounding"]
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:490-775]()

---

## Phase 1: Outline Generation

Phase 1 generates high-level slide outlines using `generate_ppt_outline`. This function streams JSON tokens representing a `PresentationOutlineModel` containing `SlideOutlineModel` objects.

### Outline Generation Components

```mermaid
graph LR
    subgraph "Input Processing"
        Request["GeneratePresentationRequest"]
        Files["file_paths[]"]
        DocLoader["DocumentsLoader"]
        
        Files --> DocLoader
        DocLoader --> Context["additional_context<br/>markdown text"]
    end
    
    subgraph "LLM Call"
        SysPrompt["get_system_prompt()<br/>tone, verbosity, instructions"]
        UserPrompt["get_user_prompt()<br/>content, n_slides, language"]
        Messages["LLMMessage[]"]
        
        SysPrompt --> Messages
        UserPrompt --> Messages
        Context --> UserPrompt
        
        Messages --> LLMClient["LLMClient.stream_structured()"]
        Schema["get_presentation_outline_model_with_n_slides()"]
        Schema --> LLMClient
        
        Tools["SearchWebTool<br/>if web_search=true"]
        Tools -.-> LLMClient
    end
    
    subgraph "Output"
        LLMClient --> Stream["JSON stream"]
        Stream --> Parse["dirtyjson.loads()"]
        Parse --> Model["PresentationOutlineModel"]
    end
    
    Request --> SysPrompt
    Request --> UserPrompt
```

### Key Data Structures

| Type | Purpose | Location |
|------|---------|----------|
| `GeneratePresentationRequest` | User input parameters | [servers/fastapi/models/generate_presentation_request.py:8-43]() |
| `PresentationOutlineModel` | Container for all slide outlines | [servers/fastapi/models/presentation_outline_model.py:12-16]() |
| `SlideOutlineModel` | Single slide outline with markdown content | [servers/fastapi/models/presentation_outline_model.py:7-10]() |

### Outline Calculation

The number of outlines generated accounts for table of contents slides to ensure the final deck matches the user's requested slide count. The system handles this logic in `stream_outlines` to adjust the `n_slides_to_generate` parameter.

```python
n_slides_to_generate = presentation.n_slides
if presentation.include_table_of_contents:
    needed_toc_count = math.ceil((presentation.n_slides - 1) / 10)
    n_slides_to_generate -= math.ceil(
        (presentation.n_slides - needed_toc_count) / 10
    )
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/outlines.py:54-59](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125]()

---

## Phase 2: Structure Generation

Phase 2 maps each outline to a specific slide layout from the selected template. This produces a `PresentationStructureModel` containing layout indices.

### Structure Mapping Process

```mermaid
graph TB
    Outline["PresentationOutlineModel<br/>n slides"]
    Template["PresentationLayoutModel<br/>get_layout_by_name()"]
    
    Ordered{"layout_model.ordered<br/>= true?"}
    
    Outline --> Ordered
    Template --> Ordered
    
    Ordered -->|"Yes"| Direct["to_presentation_structure()<br/>use layouts in sequence"]
    Ordered -->|"No"| LLM["generate_presentation_structure()<br/>LLM selects layouts"]
    
    Direct --> Structure["PresentationStructureModel<br/>slides: int[]"]
    LLM --> Structure
    
    Structure --> Validate["Validate indices<br/>< len(layout_model.slides)"]
    Validate --> Random["Replace invalid with<br/>random_slide_index"]
    
    Random --> TOC{"include_table_of_contents<br/>= true?"}
    TOC -->|"Yes"| InsertTOC["Insert TOC slides<br/>select_toc_or_list_slide_layout_index()"]
    TOC -->|"No"| Final["Final PresentationStructureModel"]
    InsertTOC --> Final
```

### Layout Selection Logic

When `layout_model.ordered = false`, the `generate_presentation_structure` function uses an LLM with a content-driven selection strategy. The system prompt in `generate_presentation_structure.py` provides a design philosophy and layout selection guidelines:

- **Opening/closing** → Title layouts
- **Processes/workflows** → Visual process layouts
- **Comparisons/contrasts** → Side-by-side layouts
- **Data/metrics** → Chart/graph layouts
- **Concepts/ideas** → Image + text layouts
- **Key insights** → Emphasis layouts

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:589-613](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:19-58]()

---

## Phase 3: Content Generation

Phase 3 generates detailed content for each slide using the outline and assigned layout. Content generation happens in **batches of 10 slides** with parallel LLM calls within each batch.

### Batched Content Generation

```mermaid
graph TB
    Structure["PresentationStructureModel<br/>slide_layout_indices[]"]
    Outlines["PresentationOutlineModel<br/>outline per slide"]
    Layouts["layout_model.slides[]<br/>SlideLayoutModel[]"]
    
    Structure --> MapLayouts["Map indices to layouts<br/>slide_layouts = [layout_model.slides[idx]]"]
    
    MapLayouts --> Batch["Batch slides<br/>batch_size = 10"]
    
    subgraph "Per Batch"
        Batch --> ParallelTasks["asyncio.gather(*content_tasks)"]
        
        ParallelTasks --> Task1["get_slide_content_from_type_and_outline()<br/>slide 0"]
        ParallelTasks --> Task2["get_slide_content_from_type_and_outline()<br/>slide 1"]
        ParallelTasks --> TaskN["get_slide_content_from_type_and_outline()<br/>slide N"]
        
        Task1 --> Content1["slide_content: dict"]
        Task2 --> Content2["slide_content: dict"]
        TaskN --> ContentN["slide_content: dict"]
        
        Content1 --> Build["Build SlideModel objects"]
        Content2 --> Build
        ContentN --> Build
        
        Build --> Slide1["SlideModel<br/>index, layout, content, speaker_note"]
        Build --> Slide2["SlideModel"]
        Build --> SlideN["SlideModel"]
    end
    
    Slide1 --> Assets["Queue asset generation<br/>next phase"]
    Slide2 --> Assets
    SlideN --> Assets
    
    Assets --> MoreBatches{"More batches?"}
    MoreBatches -->|"Yes"| Batch
    MoreBatches -->|"No"| AllSlides["slides: List[SlideModel]"]
```

### Content Generation Details

Each `get_slide_content_from_type_and_outline` call:

1. **Builds dynamic schema** from `slide_layout.json_schema` using `remove_fields_from_schema` and `add_field_in_schema`.
2. **Removes placeholder fields** (`__image_url__`, `__icon_url__`) to prevent the LLM from trying to generate URLs directly.
3. **Adds speaker note field** (`__speaker_note__`) with constraints (100-250 chars).
4. **Calls LLM** with `strict=False` to allow for minor formatting variations.
5. **Returns dict** matching the slide layout's required data structure.

The system prompt emphasizes respecting character limits (`maxLength`) to prevent design overflow in the final rendering.

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:677-724](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-153]()

---

## Phase 4: Asset Generation

Phase 4 processes each slide to generate or fetch required assets (images, icons) in parallel. Asset generation runs concurrently with content generation batches.

### Asset Processing Pipeline

```mermaid
graph TB
    Slide["SlideModel<br/>with __image_prompt__<br/>and __icon_query__"]
    
    Process["process_slide_and_fetch_assets(image_gen_service, slide)"]
    
    subgraph "Asset Types"
        Process --> Images["Image Processing"]
        Process --> Icons["Icon Processing"]
        
        Images --> ImgDisabled{"IMAGE_GENERATION_DISABLED<br/>= true?"}
        ImgDisabled -->|"Yes"| SkipImg["Skip image generation"]
        ImgDisabled -->|"No"| GenImg["ImageGenerationService.generate_image()"]
        
        GenImg --> ImgProvider{"Image Provider"}
        ImgProvider -->|"openai"| DALLE["DALL-E 3 API"]
        ImgProvider -->|"google"| Gemini["Gemini Image API"]
        ImgProvider -->|"comfyui"| ComfyUI["ComfyUI Workflow"]
        ImgProvider -->|"stock"| Stock["Pexels/Pixabay API"]
        
        Icons --> IconSearch["ChromaDB.query()<br/>semantic search"]
        IconSearch --> IconResult["HistoricallyGeneratedAssetModel"]
    end
    
    DALLE --> SaveImg["Save to app_data/images/"]
    Gemini --> SaveImg
    ComfyUI --> SaveImg
    Stock --> SaveImg
    IconResult --> SaveIcon["Icon already saved"]
    
    SaveImg --> UpdateSlide["Update slide.content<br/>__image_url__"]
    SaveIcon --> UpdateSlide2["Update slide.content<br/>__icon_url__"]
    
    UpdateSlide --> Assets["generated_assets: List[HistoricallyGeneratedAssetModel]"]
    UpdateSlide2 --> Assets
```

### Parallel Asset Generation

Asset tasks are queued as slides complete. The `ImageGenerationService` handles the abstraction of different providers (OpenAI, Google, ComfyUI, etc.).

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:720-736](), [servers/fastapi/utils/process_slides.py:34-118]()

---

## Phase 5: Export

Phase 5 converts the database representation to a file format (PPTX or PDF) and returns file paths.

### Export Process Flow

```mermaid
graph LR
    PresentationID["presentation_id: UUID"]
    Title["presentation.title"]
    Format["export_as: 'pptx' | 'pdf'"]
    
    PresentationID --> Export["export_presentation()"]
    Title --> Export
    Format --> Export
    
    Export --> FormatSwitch{"Format?"}
    
    subgraph "PPTX Export"
        FormatSwitch -->|"pptx"| ConvertModel["presentation_to_pptx_model()<br/>Next.js API route"]
        ConvertModel --> PptxModel["PptxPresentationModel"]
        PptxModel --> Creator["PptxPresentationCreator"]
        Creator --> PythonPptx["python-pptx library"]
        PythonPptx --> PptxFile["file.pptx"]
    end
    
    subgraph "PDF Export"
        FormatSwitch -->|"pdf"| PDFMaker["Navigate to /pdf-maker?id=X"]
        PDFMaker --> Puppeteer["Puppeteer.page.pdf()"]
        Puppeteer --> PDFFile["file.pdf"]
    end
    
    PptxFile --> Response["PresentationAndPath<br/>presentation_path, pptx_path"]
    PDFFile --> Response
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:749-752](), [servers/fastapi/utils/export_utils.py:10-50]()

---

## Execution Modes

The pipeline supports three execution modes to handle different latency requirements and UI feedback loops.

### Mode Comparison

| Mode | Endpoint | Response | Use Case |
|------|----------|----------|----------|
| **Synchronous** | `POST /api/v1/ppt/presentation/generate` | Blocks until complete | Simple integrations, testing |
| **Asynchronous** | `POST /api/v1/ppt/presentation/generate/async` | Returns task ID immediately | Long-running generations |
| **Streaming** | `GET /api/v1/ppt/outlines/stream/{id}` + `GET /api/v1/ppt/presentation/stream/{id}` | Server-Sent Events | Real-time UI updates |

### Asynchronous Execution

The asynchronous mode uses FastAPI's `BackgroundTasks` and a tracking model in the database (`AsyncPresentationGenerationTaskModel`).

```mermaid
sequenceDiagram
    participant Client
    participant Endpoint as "POST /generate/async"
    participant BG as "BackgroundTasks"
    participant Handler as "generate_presentation_handler()"
    participant DB as "PostgreSQL"
    
    Client->>Endpoint: GeneratePresentationRequest
    Endpoint->>DB: Create AsyncPresentationGenerationTaskModel<br/>status='pending'
    Endpoint->>BG: Add background_task(handler)
    Endpoint-->>Client: AsyncPresentationGenerationTaskModel<br/>with task ID (immediate)
    
    Note over BG,Handler: Background execution
    BG->>Handler: generate_presentation_handler(async_status)
    Handler->>DB: Update async_status.message='Generating outlines'
    Handler->>Handler: Phase 1-5
    Handler->>DB: Update async_status.status='completed'
    Handler->>DB: Set async_status.data=result
    
    Note over Client,DB: Polling
    Client->>Endpoint: GET /status/{task_id}
    Endpoint->>DB: Fetch AsyncPresentationGenerationTaskModel
    Endpoint-->>Client: Current status + data if complete
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:819-867]()

---

## Batching and Parallelization

The pipeline optimizes generation speed by batching slide content generation and running asset fetching in parallel.

### Code Implementation

**Content Batching:**
```python
batch_size = 10
for start in range(0, len(slide_layouts), batch_size):
    end = min(start + batch_size, len(slide_layouts))
    
    content_tasks = [
        get_slide_content_from_type_and_outline(
            slide_layouts[i],
            presentation_outline.slides[i],
            presentation.language,
            presentation.tone,
            presentation.verbosity,
            presentation.instructions,
        )
        for i in range(start, end)
    ]
    batch_contents = await asyncio.gather(*content_tasks)
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:684-703]()

---

## Database Persistence

The pipeline uses `SQLModel` to persist presentation metadata and individual slide data.

### PresentationModel Fields

| Field | Type | Source |
|-------|------|--------|
| `id` | UUID | Generated on creation |
| `content` | string | User input prompt |
| `n_slides` | integer | Requested slide count |
| `outlines` | JSON | `PresentationOutlineModel` |
| `layout` | JSON | Template definition |
| `structure` | JSON | `PresentationStructureModel` |

**Sources:** [servers/fastapi/models/sql/presentation.py:13-44]()

---

## Error Handling

The pipeline uses `handle_llm_client_exceptions` to normalize errors across different LLM providers (OpenAI, Google, Anthropic, etc.).

### Error Propagation

```mermaid
graph TB
    Handler["generate_presentation_handler()"]
    
    Handler --> Try["try block"]
    
    Try --> P1["Phase 1: generate_ppt_outline()"]
    Try --> P2["Phase 2: generate_presentation_structure()"]
    Try --> P3["Phase 3: get_slide_content_from_type_and_outline()"]
    Try --> P4["Phase 4: process_slide_and_fetch_assets()"]
    Try --> P5["Phase 5: export_presentation()"]
    
    P1 -.->|"HTTPException"| Catch
    P2 -.->|"handle_llm_client_exceptions()"| Catch
    P3 -.->|"Any exception"| Catch
    
    Catch["except Exception as e"]
    Catch --> Error["APIErrorModel.from_exception()"]
    Error --> Webhook["WebhookService.send_webhook()<br/>PRESENTATION_GENERATION_FAILED"]
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:777-801](), [servers/fastapi/utils/llm_client_error_handler.py:5-20]()

---

# Page: Document Processing

# Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [electron/resources/document-extraction/liteparse_runner.mjs](electron/resources/document-extraction/liteparse_runner.mjs)

</details>



Document processing enables users to provide reference materials (PDF, DOCX, PPTX, TXT, and images) that serve as context for AI-driven presentation generation. The system extracts text and images from uploaded documents, converts content to Markdown format, and provides this context to LLM APIs during the generation pipeline.

---

## Purpose and Architecture

The document processing system is centered around the `DocumentsLoader` class, which orchestrates various specialized extraction services. It supports two distinct environments: the standard backend (using `DoclingService`) and the Electron desktop application (using `LiteParseService` and `DocumentConversionService`).

### High-Level Data Flow

```mermaid
graph TB
    subgraph "Input Layer"
        UserFiles["User Files<br/>PDF/Office/Images/TXT"]
        FilePaths["file_paths: List[str]"]
    end
    
    subgraph "DocumentsLoader Service"
        DL["DocumentsLoader"]
        LoadDocs["load_documents()"]
        
        DL --> LoadDocs
        FilePaths --> DL
    end
    
    subgraph "Specialized Extractors"
        direction TB
        Docling["DoclingService<br/>(Standard Backend)"]
        LiteParse["LiteParseService<br/>(Electron/Desktop)"]
        Conv["DocumentConversionService<br/>(LibreOffice/Magick)"]
        Plumber["pdfplumber<br/>(Image Extraction)"]
    end
    
    subgraph "Natural Language Space"
        MD["Markdown Content"]
        Context["additional_context"]
    end

    LoadDocs --> Docling
    LoadDocs --> LiteParse
    LoadDocs --> Conv
    LoadDocs --> Plumber
    
    Docling --> MD
    LiteParse --> MD
    MD --> Context
```

**Sources:** [electron/servers/fastapi/services/documents_loader.py:33-50](), [servers/fastapi/services/documents_loader.py:16-25]()

---

## DocumentsLoader Service

The `DocumentsLoader` class provides a unified interface for document extraction. While the standard backend version focuses on `Docling`, the Electron version implements a robust fallback mechanism and multi-format conversion pipeline.

### Class Structure (Electron Implementation)

| Property/Method | Role | Description |
|----------------|------|-------------|
| `__init__(file_paths, lang)` | Constructor | Initializes services and converts language to OCR codes via `presentation_language_to_ocr_code`. |
| `load_documents(...)` | Orchestrator | Iterates through files and routes to specific loaders based on extension. |
| `_parse_with_liteparse(path)` | Primary Parser | Calls `LiteParseService` with a fallback to `DocumentService`. |
| `load_pdf(...)` | PDF Handler | Extracts text via LiteParse and images via `pdfplumber`. |
| `load_office_document(...)` | Office Handler | Uses `DocumentConversionService` (LibreOffice) then parses. |
| `load_image(...)` | Image Handler | Converts images to PNG then performs OCR via LiteParse. |

**Sources:** [electron/servers/fastapi/services/documents_loader.py:33-109](), [electron/servers/fastapi/services/documents_loader.py:170-197](), [electron/servers/fastapi/services/documents_loader.py:42-43]()

---

## File Format Support

The system identifies files using extensions or MIME types defined in `constants.documents`.

### Supported Formats and Engines

| Category | Extensions / MIME | Primary Engine | Fallback / Pre-processor |
|----------|------------|----------------|--------------------------|
| **PDF** | `.pdf`, `application/pdf` | `LiteParse` / `Docling` | `pdfplumber` (for images) |
| **Text** | `.txt`, `text/plain` | Native File Read | N/A |
| **Office** | `.docx`, `.pptx`, `.xlsx` | `LiteParse` | `DocumentConversionService` (LibreOffice) |
| **Images** | `.jpg`, `.png`, `.webp` | `LiteParse` (OCR) | `DocumentConversionService` (ImageMagick) |

**Sources:** [electron/servers/fastapi/services/documents_loader.py:11-16](), [servers/fastapi/constants/documents.py:1-25](), [electron/servers/fastapi/services/documents_loader.py:89-108](), [servers/fastapi/services/documents_loader.py:55-64]()

---

## Extraction Services

### LiteParse (Desktop Extraction)
In the Electron environment, `LiteParseService` acts as a bridge to a Node.js runner (`liteparse_runner.mjs`). This runner utilizes `@llamaindex/liteparse` for high-fidelity extraction and OCR.

- **OCR Integration:** Supports Tesseract ISO 639-3 codes. The runner defaults to `eng` but accepts multi-language strings like `deu+eng` [electron/resources/document-extraction/liteparse_runner.mjs:9-10]().
- **Worker Management:** Parallel workers are calculated as `CPU cores - 1` by default, but can be overridden via `--num-workers` [electron/resources/document-extraction/liteparse_runner.mjs:10-10]().
- **Environment Management:** Dynamically resolves paths for `node`, `magick`, and `soffice` to ensure compatibility across macOS and Windows.
- **CLI Interface:** The `liteparse_runner.mjs` script accepts various arguments including `--file`, `--ocr-enabled`, `--dpi`, and `--output-format` [electron/resources/document-extraction/liteparse_runner.mjs:77-104](). It can emit results as raw text (`--python-bridge plain`) or JSON [electron/resources/document-extraction/liteparse_runner.mjs:60-67]().

**Sources:** [electron/resources/document-extraction/liteparse_runner.mjs:1-177](), [electron/servers/fastapi/services/liteparse_service.py:39-97](), [electron/servers/fastapi/services/liteparse_service.py:177-192]()

### Document Conversion (LibreOffice & ImageMagick)
For formats not natively supported by the markdown parsers (like legacy `.doc` or raw `.jpg`), the `DocumentConversionService` performs pre-processing:

1. **Office to PDF:** Uses `soffice --headless --convert-to pdf` via `convert_office_to_pdf`.
2. **Image to PNG:** Uses `magick` or `convert` via `convert_image_to_png` to normalize images before OCR.

**Sources:** [electron/servers/fastapi/services/document_conversion_service.py:81-117](), [electron/servers/fastapi/services/document_conversion_service.py:168-200]()

### Docling (Standard Backend)
In non-Electron deployments, the system uses `DoclingService` (wrapping the `docling` library). It provides AI-powered structure recognition for PDF, DOCX, and PPTX files, outputting structured Markdown that preserves tables and hierarchies.

**Sources:** [servers/fastapi/services/documents_loader.py:13-21](), [servers/fastapi/services/documents_loader.py:83-98](), [servers/fastapi/pyproject.toml:15-15]()

---

## Image Extraction from PDFs

The system can render PDF pages into images for reference during the generation process. This is handled by `pdfplumber`.

```mermaid
sequenceDiagram
    participant DL as "DocumentsLoader"
    participant PP as "pdfplumber"
    participant FS as "FileSystem"

    DL->>"PP": "open(file_path)"
    loop "For each page"
        PP->>"PP": "to_image(resolution=150)"
        PP->>"FS": "save(temp_dir/page_N.png)"
    end
    DL-->>DL: "Store image_paths"
```

**Implementation Details:**
- **Resolution:** Fixed at 150 DPI for a balance of clarity and performance [electron/resources/document-extraction/liteparse_runner.mjs:88-88]().
- **Async Execution:** Wrapped in `asyncio.to_thread` via `get_page_images_from_pdf_async` to prevent blocking the FastAPI event loop during CPU-intensive rendering.

**Sources:** [electron/servers/fastapi/services/documents_loader.py:200-215](), [servers/fastapi/services/documents_loader.py:101-115](), [electron/resources/document-extraction/liteparse_runner.mjs:88-88]()

---

## Technical Dependencies

The document processing system relies on several critical system and Python dependencies:

| Dependency | Scope | Purpose |
|------------|-------|---------|
| `docling` | Backend | Advanced AI document parsing [servers/fastapi/pyproject.toml:15-15](). |
| `pdfplumber` | All | PDF to Image rendering [servers/fastapi/pyproject.toml:18-18](). |
| `LibreOffice` | All | Headless conversion of Office docs to PDF [.github/workflows/test-all.yml:33-33](). |
| `ImageMagick` | All | Image normalization for OCR [.github/workflows/test-all.yml:37-37](). |
| `python-pptx` | Backend | Manipulation and export of PowerPoint files. |
| `@llamaindex/liteparse` | Desktop | Node.js-based extraction library [electron/resources/document-extraction/liteparse_runner.mjs:18-18](). |

**Sources:** [servers/fastapi/pyproject.toml:15-24](), [.github/workflows/test-all.yml:29-37](), [electron/resources/document-extraction/liteparse_runner.mjs:18-18]()

---

# Page: Outline & Structure Generation

# Outline & Structure Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

Outline & Structure Generation encompasses the first two AI-powered steps in Presenton's presentation creation pipeline. This phase transforms user-provided content into both high-level slide outlines and specific layout selections that define how each slide will be rendered.

This page covers:
- **Outline Generation**: The `generate_ppt_outline` function that produces slide-level content summaries.
- **Structure Generation**: The `generate_presentation_structure` function that maps outlines to layout indices.
- **Data Models**: The `PresentationOutlineModel` and `PresentationStructureModel` data structures.
- **UI Integration**: The Next.js components and hooks that manage the streaming outline state.
- **TOC Insertion**: Table of contents slide logic and calculation.

## Pipeline Position

Outline and structure generation work together as sequential phases that bridge raw user input and detailed slide content generation. Outlines define *what* content goes on each slide, while structure defines *which layout* from the selected template will render that content.

### Pipeline Position Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserInput["User Input<br/>content, n_slides, language<br/>tone, verbosity, instructions"]
        DocProcessing["Document Processing<br/>DocumentsLoader"]
        AdditionalContext["Additional Context<br/>Markdown from PDFs/Word/PPT"]
    end

    subgraph "Code Entity Space"
        OutlineGen["generate_ppt_outline()<br/>utils/llm_calls/generate_presentation_outlines.py"]
        LLMClient1["LLMClient.stream_structured()<br/>services/llm_client.py"]
        OutlineModel["PresentationOutlineModel<br/>List of SlideOutlineModel"]
        TOCCalc["TOC Slide Count Calculation<br/>math.ceil formula"]
        StructureGen["generate_presentation_structure()<br/>utils/llm_calls/generate_presentation_structure.py"]
        LLMClient2["LLMClient.generate_structured()<br/>services/llm_client.py"]
        StructureModel["PresentationStructureModel<br/>List of layout indices"]
        ContentGen["get_slide_content_from_type_and_outline()<br/>utils/llm_calls/generate_slide_content.py"]
    end
    
    UserInput --> OutlineGen
    DocProcessing --> AdditionalContext
    AdditionalContext --> OutlineGen
    
    OutlineGen --> TOCCalc
    TOCCalc --> OutlineGen
    
    OutlineGen --> LLMClient1
    LLMClient1 --> OutlineModel
    
    OutlineModel --> StructureGen
    StructureGen --> LLMClient2
    LLMClient2 --> StructureModel
    
    StructureModel --> ContentGen
    OutlineModel --> ContentGen
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:490-612](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-124](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-134](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-108]()

---

## Outline Generation Logic

The core outline generation logic resides in `generate_ppt_outline`, an async generator function that streams structured JSON output from the configured LLM provider.

### The `generate_ppt_outline` Function

This function uses `LLMClient.stream_structured()` to receive incremental JSON chunks, enabling real-time UI updates via Server-Sent Events. It dynamically constructs a Pydantic model using `get_presentation_outline_model_with_n_slides(n_slides)` to ensure the LLM returns the exact number of slides requested.

```python
async def generate_ppt_outline(
    content: str,
    n_slides: int,
    language: Optional[str] = None,
    additional_context: Optional[str] = None,
    tone: Optional[str] = None,
    verbosity: Optional[str] = None,
    instructions: Optional[str] = None,
    include_title_slide: bool = True,
    web_search: bool = False,
):
    model = get_model()
    response_model = get_presentation_outline_model_with_n_slides(n_slides)
    client = LLMClient()
    # ... calls client.stream_structured ...
```

**Sources:** [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:96-97]()

### Table of Contents (TOC) Calculation

When `include_table_of_contents=True`, the system adjusts the number of outlines to generate, reserving space for programmatically-inserted TOC slides. One TOC slide is typically inserted for every 10 content slides.

```python
if presentation.include_table_of_contents:
    needed_toc_count = math.ceil((presentation.n_slides - 1) / 10)
    n_slides_to_generate -= math.ceil(
        (presentation.n_slides - needed_toc_count) / 10
    )
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/outlines.py:55-59]()

---

## Frontend Integration & Streaming

The frontend uses the `useOutlineStreaming` hook to handle the Server-Sent Events (SSE) stream from the `/api/v1/ppt/outlines/stream/{id}` endpoint.

### Streaming State Management

The hook manages `isStreaming`, `activeSlideIndex`, and `highestActiveIndex` to provide visual feedback. It uses `dirtyjson` on the backend to parse partial JSON chunks into valid objects for real-time rendering.

```mermaid
sequenceDiagram
    participant UI as "OutlinePage.tsx"
    participant Hook as "useOutlineStreaming.ts"
    participant SSE as "EventSource (/stream/{id})"
    participant Redux as "presentationGeneration Slice"

    UI->>Hook: useOutlineStreaming(presentationId)
    Hook->>SSE: Initialize Connection
    loop On Message "response"
        SSE->>Hook: data: {type: "chunk", chunk: "..."}
        Note over Hook: backend uses dirtyjson.loads()
        Hook->>Redux: dispatch(setOutlines(nextSlides))
        Hook->>Hook: setActiveSlideIndex(i)
    end
    SSE->>Hook: data: {type: "complete"}
    Hook->>Redux: dispatch(setOutlines(finalOutlines))
    Hook->>Hook: setIsStreaming(false)
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/outlines.py:28-113](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:87-89](), [servers/nextjs/app/(presentation-generator)/outline/components/OutlinePage.tsx:29-30]()

### Outline Interaction Components

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| `OutlinePage` | `servers/nextjs/app/(presentation-generator)/outline/components/OutlinePage.tsx` | Main container for outline editing and template selection tabs. [servers/nextjs/app/(presentation-generator)/outline/components/OutlinePage.tsx:21-27]() |
| `OutlineContent` | `servers/nextjs/app/(presentation-generator)/outline/components/OutlineContent.tsx` | Implements Drag-and-Drop (`DndContext`) for reordering slides. [servers/nextjs/app/(presentation-generator)/outline/components/OutlineContent.tsx:97-101]() |
| `OutlineItem` | `servers/nextjs/app/(presentation-generator)/outline/components/OutlineItem.tsx` | Individual slide outline editor; handles markdown rendering and deletion. [servers/nextjs/app/(presentation-generator)/outline/components/OutlineItem.tsx:107-116]() |
| `GenerateButton` | `servers/nextjs/app/(presentation-generator)/outline/components/GenerateButton.tsx` | Triggers the final presentation preparation step via `onSubmit`. [servers/nextjs/app/(presentation-generator)/outline/components/GenerateButton.tsx:37-53]() |

**Sources:** [servers/nextjs/app/(presentation-generator)/outline/components/OutlinePage.tsx:21-114](), [servers/nextjs/app/(presentation-generator)/outline/components/OutlineContent.tsx:32-153](), [servers/nextjs/app/(presentation-generator)/outline/components/OutlineItem.tsx:24-165]()

---

## Structure Generation & Layout Selection

Once outlines are finalized, the system must select a specific layout for each slide. This is handled by the `prepare_presentation` endpoint in `presentation.py`.

### Presentation Structure Logic

The system distinguishes between **ordered** and **unordered** templates:
1.  **Ordered Templates**: Layouts are used in the exact sequence defined in the template (e.g., Slide 1 uses Layout 1, Slide 2 uses Layout 2).
2.  **Unordered Templates**: The LLM analyzes each slide outline and selects the most appropriate layout from the available pool using `generate_presentation_structure`.

```python
if layout.ordered:
    presentation_structure = layout.to_presentation_structure()
else:
    presentation_structure = await generate_presentation_structure(
        presentation_outline_model, layout
    )
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:194-200](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-134]()

### Data Flow for Structure Selection

The `PresentationStructureModel` consists of a list of integers, where each integer represents the index of the selected layout within the template's `slides` list.

```mermaid
graph LR
    subgraph "Backend Logic"
        OutlineModel["PresentationOutlineModel"]
        LayoutModel["PresentationLayoutModel"]
        GenStruct["generate_presentation_structure()"]
        StructModel["PresentationStructureModel<br/>(List of indices)"]
    end

    subgraph "Code Entity Space"
        Endpoint["POST /prepare<br/>presentation.py:174"]
        LLM["LLMClient.generate_structured()"]
        Prompt["get_messages()<br/>generate_presentation_structure.py:12"]
    end

    Endpoint --> GenStruct
    OutlineModel --> GenStruct
    LayoutModel --> GenStruct
    GenStruct --> Prompt
    Prompt --> LLM
    LLM --> StructModel
    StructModel --> Endpoint
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:174-210](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:12-57](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-134]()

---

## Summary of Key Classes and Models

| Class/Model | Location | Purpose |
|-------------|----------|---------|
| `PresentationOutlineModel` | `models/presentation_outline_model.py` | Holds the list of `SlideOutlineModel` objects generated by the LLM. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:21-24]() |
| `PresentationStructureModel` | `models/presentation_structure_model.py` | Stores the mapping of slides to template layout indices. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:29]() |
| `PresentationModel` | `models/sql/presentation.py` | The SQLModel representing the presentation entity in the database, storing `outlines` as a JSON field. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:48]() |
| `SlideOutlineModel` | `models/presentation_outline_model.py` | Represents a single slide's markdown content summary. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:23]() |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:21-48](), [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-97]()

---

# Page: Slide Content Generation

# Slide Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page documents the core slide content generation process in Presenton, specifically focusing on the `get_slide_content_from_type_and_outline` function and its associated workflows. This function transforms high-level slide outlines into detailed, schema-compliant JSON content that can be rendered by layout templates. It also covers the editing workflow where existing slides are modified based on user prompts.

**Related Pages:**
- For document processing and context extraction, see page 5.2 (Document Processing)
- For outline and structure generation, see page 5.3 (Outline & Structure Generation)
- For image and icon fetching, see page 5.5 (Asset Generation)
- For real-time streaming delivery, see page 5.6 (Real-time Streaming)
- For background processing patterns, see page 5.7 (Asynchronous Generation)

---

## Content Generation Overview

Slide content generation is the third major phase of the presentation generation pipeline. After outlines are created and layouts are selected, each slide must be populated with detailed content that conforms to its layout's JSON schema. This process involves:

1.  **Schema Preparation**: Modifying the layout's schema to add special fields (like speaker notes) and remove placeholders.
2.  **LLM Invocation**: Calling the LLM with structured output constraints using `LLMClient`.
3.  **Content Validation**: Ensuring the returned JSON matches the schema requirements.
4.  **Asset Identification**: Extracting image prompts and icon queries from the generated content for subsequent processing.

**Content Generation Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        SlideOutline["SlideOutlineModel<br/>(outline.content)"]
        Language["language: str"]
        Tone["tone: Optional[str]"]
    end

    subgraph "Code Entity Space"
        SlideLayout["SlideLayoutModel<br/>(layout.json_schema)"]
        
        PrepareSchema["Schema Manipulation<br/>remove_fields_from_schema<br/>add_field_in_schema"]
        
        BuildPrompt["Prompt Construction<br/>get_system_prompt<br/>get_user_prompt"]
        
        LLMCall["LLMClient.generate_structured<br/>model, messages, response_format"]
        
        ValidateContent["Schema Validation<br/>LLM enforces structure"]
        
        ExtractAssets["Asset Field Extraction<br/>__image_prompt__<br/>__icon_query__"]
        
        SlideContent["Slide Content JSON<br/>{content fields + __speaker_note__}"]
    end
    
    SlideOutline --> BuildPrompt
    SlideLayout --> PrepareSchema
    PrepareSchema --> LLMCall
    BuildPrompt --> LLMCall
    
    LLMCall --> ValidateContent
    ValidateContent --> ExtractAssets
    ExtractAssets --> SlideContent
    
    Language --> BuildPrompt
    Tone --> BuildPrompt
```

**Sources:** [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-153]()

---

## The Core Function: get_slide_content_from_type_and_outline

The `get_slide_content_from_type_and_outline` function is the primary entry point for generating individual slide content. It orchestrates schema manipulation, prompt construction, and LLM invocation.

**Function Signature**

```python
async def get_slide_content_from_type_and_outline(
    slide_layout: SlideLayoutModel,
    outline: SlideOutlineModel,
    language: str,
    tone: Optional[str] = None,
    verbosity: Optional[str] = None,
    instructions: Optional[str] = None,
) -> dict
```

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `slide_layout` | `SlideLayoutModel` | Layout definition containing `json_schema` for validation |
| `outline` | `SlideOutlineModel` | Outline with `content` field describing slide purpose |
| `language` | `str` | Target language for generated content |
| `tone` | `Optional[str]` | Presentation tone (e.g., "professional", "casual") |
| `verbosity` | `Optional[str]` | Content density ("concise", "standard", "text-heavy") |
| `instructions` | `Optional[str]` | User-provided custom instructions |

**Sources:** [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-108]()

---

## Schema Manipulation Process

Before invoking the LLM, the layout's JSON schema undergoes transformation to optimize it for content generation. This involves removing placeholder fields that will be populated later and adding required fields for metadata.

**Schema Transformation Steps**

```mermaid
graph LR
    Original["Original Layout Schema<br/>slide_layout.json_schema"]
    
    RemoveURLs["remove_fields_from_schema<br/>Remove: __image_url__, __icon_url__"]
    
    AddSpeaker["add_field_in_schema<br/>Add: __speaker_note__<br/>(minLength: 100, maxLength: 250)"]
    
    Final["Final Response Schema<br/>Used for LLM generation"]
    
    Original --> RemoveURLs
    RemoveURLs --> AddSpeaker
    AddSpeaker --> Final
```

**Field Removal Rationale**

The `__image_url__` and `__icon_url__` fields are removed from the schema because:
*   The LLM should generate search queries/prompts (`__image_prompt__`, `__icon_query__`), not URLs [servers/fastapi/utils/llm_calls/generate_slide_content.py:112-114]().
*   Actual URLs are resolved later during asset fetching [servers/fastapi/utils/process_slides.py:12-62]().

**Field Addition: Speaker Notes**

A `__speaker_note__` field is added to every slide content schema with strict constraints:
*   **Type**: String
*   **minLength**: 100 characters
*   **maxLength**: 250 characters
*   **Purpose**: Generate concise presenter notes for each slide [servers/fastapi/utils/llm_calls/generate_slide_content.py:115-126]().

**Sources:** [servers/fastapi/utils/llm_calls/generate_slide_content.py:112-126](), [servers/fastapi/utils/schema_utils.py:1-10]()

---

## Prompt Construction

The LLM receives carefully crafted prompts that combine system-level instructions with slide-specific context.

**System Prompt Structure**

The system prompt [servers/fastapi/utils/llm_calls/generate_slide_content.py:12-64]() contains:
1.  **User Instructions**: Custom instructions override default behavior.
2.  **Tone and Verbosity**: Guides content style and density (e.g., 'concise' = 1/3 of max character limit) [servers/fastapi/utils/llm_calls/generate_slide_content.py:47-50]().
3.  **Generation Steps**: Explicit workflow (analyze outline → generate content → create speaker note).
4.  **Constraints**: Critical rules about character limits, item counts, and emoji usage [servers/fastapi/utils/llm_calls/generate_slide_content.py:40-45]().
5.  **Special Field Format**: Instructions for `__image_prompt__` and `__icon_query__` output format [servers/fastapi/utils/llm_calls/generate_slide_content.py:56-62]().

**User Prompt Structure**

The user prompt [servers/fastapi/utils/llm_calls/generate_slide_content.py:67-80]() provides:
*   **Current Date/Time**: For time-sensitive content.
*   **Language Requirements**: Separate languages for content (target language) vs. prompts/queries (always English) [servers/fastapi/utils/llm_calls/generate_slide_content.py:72-76]().
*   **Slide Outline**: The markdown outline content to expand.

**Sources:** [servers/fastapi/utils/llm_calls/generate_slide_content.py:12-98]()

---

## Slide Editing Workflow

Beyond initial generation, Presenton supports AI-assisted editing of individual slides via the `edit_slide` endpoint.

**Editing Sequence**

```mermaid
sequenceDiagram
    participant UI as "Frontend Editor"
    participant API as "SLIDE_ROUTER (/edit)"
    participant LLM as "get_edited_slide_content"
    participant Assets as "process_old_and_new_slides"
    participant DB as "SQLSession"

    UI->>API: POST /slide/edit {id, prompt}
    API->>DB: Get SlideModel & PresentationModel
    API->>LLM: get_edited_slide_content(prompt, slide, language, layout)
    LLM->>LLM: Build edit-specific prompts
    LLM-->>API: Returns edited_slide_content
    API->>Assets: process_old_and_new_slides_and_fetch_assets
    Note over Assets: Reuse old assets if prompt/query unchanged
    Assets-->>API: Returns new_assets
    API->>DB: Update slide (new UUID) & add new assets
    API-->>UI: Return updated SlideModel
```

**Key Logic in Editing:**
*   **Asset Reuse**: `process_old_and_new_slides_and_fetch_assets` compares new prompts with old ones. If the `__image_prompt__` or `__icon_query__` is identical, it reuses the existing URL to save credits/time [servers/fastapi/utils/process_slides.py:113-146]().
*   **UUID Mutation**: Every edit assigns a new `uuid.uuid4()` to the slide ID [servers/fastapi/api/v1/ppt/endpoints/slide.py:53-53](). This ensures the Next.js frontend correctly identifies the update for state synchronization.
*   **Layout Selection**: The system uses `get_slide_layout_from_prompt` to determine if the user's edit request implies a change in the slide layout itself [servers/fastapi/api/v1/ppt/endpoints/slide.py:35-37]().

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/slide.py:21-62](), [servers/fastapi/utils/process_slides.py:65-180](), [servers/fastapi/utils/llm_calls/edit_slide.py:79-119]()

---

## Batched Content Generation

For full presentation generation, the system processes slides in batches (default size: 10) to parallelize LLM calls while managing rate limits. This is orchestrated within the main generation handlers.

**Implementation Logic**

The system iterates through the selected `slide_layouts` and `presentation_outlines`, creating a list of concurrent tasks using `asyncio.gather`.

```python
# Conceptual batching logic found in presentation generation handlers
batch_size = 10
for start in range(0, len(slide_layouts), batch_size):
    end = min(start + batch_size, len(slide_layouts))
    
    content_tasks = [
        get_slide_content_from_type_and_outline(
            slide_layouts[i],
            presentation_outlines.slides[i],
            language,
            tone,
            verbosity,
            instructions,
        )
        for i in range(start, end)
    ]
    batch_contents = await asyncio.gather(*content_tasks)
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:682-701]() (Note: Line numbers reference the conceptual flow in the full file).

---

## Special Field Conventions

The content generation system uses double-underscore prefixed fields to distinguish metadata from renderable content.

| Field Name | Direction | Purpose |
| :--- | :--- | :--- |
| `__speaker_note__` | LLM → Output | Presenter notes [servers/fastapi/utils/llm_calls/generate_slide_content.py:118-123]() |
| `__image_prompt__` | LLM → Asset Fetcher | Description for image generation [servers/fastapi/utils/llm_calls/generate_slide_content.py:58-58]() |
| `__icon_query__` | LLM → Asset Fetcher | Search query for icons [servers/fastapi/utils/llm_calls/generate_slide_content.py:61-61]() |
| `__image_url__` | Asset Fetcher → Renderer | Path to the generated/fetched image [servers/fastapi/utils/process_slides.py:47-47]() |
| `__icon_url__` | Asset Fetcher → Renderer | Path to the fetched icon [servers/fastapi/utils/process_slides.py:56-56]() |

**Sources:** [servers/fastapi/utils/llm_calls/generate_slide_content.py:56-62](), [servers/fastapi/utils/process_slides.py:12-62]()

---

# Page: Asset Generation

# Asset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



## Purpose and Scope

This document describes the asset generation subsystem within Presenton's presentation pipeline, specifically focusing on how images and icons are generated, fetched, and integrated into slides during presentation creation. Asset generation occurs during the slide processing phase, after slide content has been generated with embedded asset markers (`__image_prompt__` and `__icon_query__`).

The system supports a multi-provider architecture for both AI-generated images and stock photo retrieval, managed through a centralized service layer.

---

## Asset Types and Markers

During slide content generation, the LLM embeds special markers within the structured JSON output to indicate where assets should be placed:

| Asset Type | Marker Field | Content | Example |
|------------|--------------|---------|---------|
| Images | `__image_prompt__` | English description for image generation/search | "modern office space with collaborative workspace" |
| Icons | `__icon_query__` | Search query for icon lookup | "team collaboration" |

These markers are extracted from the `slide.content` dictionary during the asset processing phase.

**Sources:** [servers/fastapi/utils/process_slides.py:19-20](), [servers/fastapi/models/sql/slide.py:1-15]()

---

## Asset Generation Pipeline

The asset generation process follows a two-phase approach within the backend services:

1.  **Placeholder Phase**: `process_slide_add_placeholder_assets()` immediately replaces markers with placeholder paths to ensure the UI can render something while generation happens.
2.  **Fetch Phase**: `process_slide_and_fetch_assets()` generates/fetches actual assets in parallel using `asyncio.gather`.

### Asset Processing Flow

```mermaid
flowchart TB
    SlideContent["SlideModel.content<br/>(with markers)"]
    
    subgraph "Phase 1: Placeholders"
        PlaceholderStep["process_slide_add_placeholder_assets"]
        PlaceholderImg["/static/images/placeholder.jpg"]
    end
    
    subgraph "Phase 2: Actual Fetching"
        FetchStep["process_slide_and_fetch_assets"]
        
        subgraph "Parallel Execution"
            direction LR
            ImageGen["ImageGenerationService.generate_image"]
            IconSearch["ICON_FINDER_SERVICE.search_icons"]
        end
    end
    
    DBCommit["sql_session.add_all(new_assets)"]
    FinalSlides["SlideModel updated with<br/>__image_url__ and __icon_url__"]
    
    SlideContent --> PlaceholderStep
    PlaceholderStep --> FetchStep
    FetchStep --> ImageGen
    FetchStep --> IconSearch
    
    ImageGen --> DBCommit
    IconSearch --> FinalSlides
    DBCommit --> FinalSlides
```

**Sources:** [servers/fastapi/utils/process_slides.py:12-62](), [servers/fastapi/utils/process_slides.py:183-195]()

---

## ImageGenerationService Architecture

The `ImageGenerationService` implements a strategy pattern to handle multiple image providers based on the user's configuration. It encapsulates the logic for selecting the correct API client and handling provider-specific response formats.

### Image Provider Strategy Mapping

```mermaid
graph TB
    IGS["ImageGenerationService.get_image_gen_func()"]
    
    subgraph "AI Image Providers"
        DALLE3["generate_image_openai_dalle3<br/>(dall-e-3)"]
        GPT15["generate_image_openai_gpt_image_1_5<br/>(gpt-image-1.5)"]
        Gemini["generate_image_gemini_flash<br/>(gemini-2.5-flash-image-preview)"]
        Nano["generate_image_nanobanana_pro<br/>(gemini-3-pro-image-preview)"]
        Comfy["generate_image_comfyui<br/>(Local Workflow)"]
    end
    
    subgraph "Stock Image Providers"
        Pexels["get_image_from_pexels"]
        Pixabay["get_image_from_pixabay"]
    end
    
    Env["IMAGE_PROVIDER Env Var"]
    
    Env --> IGS
    IGS --> DALLE3
    IGS --> GPT15
    IGS --> Gemini
    IGS --> Nano
    IGS --> Comfy
    IGS --> Pexels
    IGS --> Pixabay
```

**Key Implementation Details:**
*   **Provider Selection**: The service determines the provider function at initialization via `get_image_gen_func()` based on environment variables like `IMAGE_PROVIDER`. [servers/fastapi/services/image_generation_service.py:38-56]()
*   **Theme Integration**: AI providers receive a prompt combined with the presentation theme, while stock providers receive only the raw prompt. [servers/fastapi/services/image_generation_service.py:77-79]()
*   **Asset Persistence**: Generated AI images are saved to the `output_directory` as PNG or JPG files and wrapped in an `ImageAsset` model. [servers/fastapi/services/image_generation_service.py:92-100]()
*   **Fallback Mechanism**: If generation fails or is disabled, the service returns `/static/images/placeholder.jpg`. [servers/fastapi/services/image_generation_service.py:69-75]()

**Sources:** [servers/fastapi/services/image_generation_service.py:32-105](), [servers/fastapi/utils/image_provider.py:9-50]()

---

## Image Provider Implementations

### AI Providers (OpenAI & Google)
*   **OpenAI**: Uses `AsyncOpenAI` client. DALL-E 3 returns `b64_json` which is decoded and saved locally. [servers/fastapi/services/image_generation_service.py:107-142]()
*   **Google**: Uses `genai.Client`. Supports `gemini-2.5-flash-image-preview` and `gemini-3-pro-image-preview`. [servers/fastapi/services/image_generation_service.py:144-183]()

### Stock Providers
*   **Pexels**: Queries `api.pexels.com/v1/search` using `aiohttp` and returns the `large` image URL. [servers/fastapi/services/image_generation_service.py:185-193]()
*   **Pixabay**: Queries `pixabay.com/api` and returns the `largeImageURL`. [servers/fastapi/services/image_generation_service.py:195-202]()

### ComfyUI Integration
The ComfyUI integration allows for highly customized local generation by submitting a JSON workflow to a local server.
1.  **Workflow Injection**: The system finds a node titled "Input Prompt" in the workflow JSON and injects the generated prompt. [servers/fastapi/services/image_generation_service.py:228-232]()
2.  **Submission & Polling**: Submits the workflow to `/prompt` and polls `/history/{prompt_id}` until the status is finished. [servers/fastapi/services/image_generation_service.py:236-267]()
3.  **Download**: Fetches the resulting image via the `/view` endpoint and saves it locally. [servers/fastapi/services/image_generation_service.py:270-285]()

**Sources:** [servers/fastapi/services/image_generation_service.py:204-415]()

---

## Icon Search Implementation

Icon search is handled by the `ICON_FINDER_SERVICE`. During slide processing, `__icon_query__` markers are used to search for relevant SVG icons.

*   **Parallel Execution**: Icon searches are gathered alongside image generation tasks in `process_slide_and_fetch_assets`. [servers/fastapi/utils/process_slides.py:32-36]()
*   **Results Handling**: The first result from the search is assigned to `__icon_url__`. If no results are found, it defaults to `/static/icons/placeholder.svg`. [servers/fastapi/utils/process_slides.py:52-60]()

**Sources:** [servers/fastapi/utils/process_slides.py:12-62](), [servers/fastapi/services/icon_finder_service.py:1-20]()

---

## Configuration and Validation

The asset generation system is highly configurable via the UI and environment variables, managed by `LLMConfig`.

### Configuration Interface Mapping

```mermaid
classDiagram
    class LLMConfig {
        +String IMAGE_PROVIDER
        +Boolean DISABLE_IMAGE_GENERATION
        +String OPENAI_API_KEY
        +String GOOGLE_API_KEY
        +String PEXELS_API_KEY
        +String PIXABAY_API_KEY
        +String COMFYUI_URL
        +String COMFYUI_WORKFLOW
        +String DALL_E_3_QUALITY
    }
    class LLMProviderSelection {
        +handleProviderChange()
        +input_field_changed()
    }
    class ImageSelectionConfig {
        +renderProviderOptions()
    }
    LLMProviderSelection --> LLMConfig : updates
    ImageSelectionConfig --> LLMConfig : updates
```

**Key Configuration Logic:**
*   **Auto-Selection**: When a text provider (LLM) is changed, the system automatically selects a compatible image provider (e.g., OpenAI LLM defaults to GPT Image 1.5). [servers/nextjs/utils/providerUtils.ts:75-82]()
*   **Validation**: `getLLMConfigValidationError` ensures that if image generation is enabled, the required API keys (e.g., `PEXELS_API_KEY`) or URLs (e.g., `COMFYUI_URL`) are provided before saving. [servers/nextjs/utils/storeHelpers.ts:68-108]()
*   **Persistence**: Configuration is saved via the `/api/user-config` route which updates the `user_config.json` file. [servers/nextjs/app/api/user-config/route.ts:29-102]()

**Sources:** [servers/nextjs/utils/providerConstants.ts:29-93](), [servers/nextjs/utils/storeHelpers.ts:12-111](), [servers/nextjs/components/LLMSelection.tsx:40-105]()

---

## Asset Management API

The `IMAGES_ROUTER` and `ICONS_ROUTER` provide endpoints for manual asset management in the editor.

| Endpoint | Method | Function |
|----------|--------|----------|
| `/images/generate` | GET | Triggers a single image generation from a string prompt. [servers/fastapi/api/v1/ppt/endpoints/images.py:15-30]() |
| `/images/upload` | POST | Handles manual image uploads, saving them to the images directory. [servers/fastapi/api/v1/ppt/endpoints/images.py:32-55]() |
| `/images/generated` | GET | Returns a list of all AI-generated images stored in the database. [servers/fastapi/api/v1/ppt/endpoints/images.py:72-82]() |
| `/icons/search` | GET | Manual search for icons by query string. [servers/fastapi/api/v1/ppt/endpoints/icons.py:10-20]() |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/images.py:15-105](), [servers/fastapi/api/v1/ppt/endpoints/icons.py:10-20]()

---

# Page: Real-time Streaming

# Real-time Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document details the Server-Sent Events (SSE) implementation in Presenton for real-time streaming of AI-generated content. The streaming architecture enables progressive display of presentation outlines and slide content as they are generated by LLM providers, providing immediate user feedback during long-running operations.

The streaming system covers two primary use cases:
1.  **Outline Generation Streaming**: Incrementally displays presentation outlines as the LLM generates them.
2.  **Slide Content Streaming**: Progressively shows individual slides as they are generated and processed in the final presentation view.

---

## SSE Response Types

Presenton defines standardized SSE response types for communication between the FastAPI backend and Next.js frontend. These models ensure consistency across different streaming endpoints.

| Response Type | Purpose | Data Structure |
| :--- | :--- | :--- |
| `chunk` | Stream text chunks | `{"type": "chunk", "chunk": string}` |
| `complete` | Send final complete data | `{"type": "complete", "presentation": object}` |
| `closing` | Signal stream termination | `{"type": "closing", "presentation": object}` |
| `error` | Report errors | `{"type": "error", "detail": string}` |

**Sources**: [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:38-129](), [servers/nextjs/app/(presentation-generator)/presentation/hooks/usePresentationStreaming.ts:40-106]()

---

## Backend Streaming Architecture

### Outline Streaming Endpoint

The outline streaming endpoint generates and streams presentation outlines in real-time. The frontend uses `jsonrepair` to parse partial JSON chunks, allowing the UI to render an "incomplete" but growing list of slides.

**Endpoint**: `GET /api/v1/ppt/outlines/stream/{id}`

**Implementation Logic**:
1.  **LLM Streaming**: The backend utilizes structured streaming to yield JSON chunks representing the presentation structure.
2.  **Chunk Accumulation**: The frontend accumulates these chunks into a string buffer [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:40]().
3.  **Persistence**: Once the stream completes, the final valid JSON is parsed and dispatched to the global state [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:87-96]().

**Sources**: [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:31-102]()

---

## Frontend Streaming Integration

### useOutlineStreaming Hook

The `useOutlineStreaming` hook manages the `EventSource` connection for the outline generation phase. It is responsible for "repairing" the partial JSON received from the server so the UI can render a live preview.

**Flow Diagram: Outline Streaming Integration**

```mermaid
graph TD
    subgraph "Frontend_Nextjs"
        Hook["useOutlineStreaming.ts"]
        Repair["jsonrepair()"]
        Redux["Redux: setOutlines"]
        UI["OutlineItem.tsx"]
    end

    subgraph "Backend_FastAPI"
        Route["/api/v1/ppt/outlines/stream/{id}"]
    end

    Route -- "SSE: chunk" --> Hook
    Hook -- "accumulatedChunks" --> Repair
    Repair -- "partialData.slides" --> Redux
    Redux --> UI
    Route -- "SSE: complete" --> Hook
    Hook -- "outlinesData" --> Redux
```

**Key Features**:
*   **JSON Repair**: Uses `jsonrepair` to handle malformed/partial JSON chunks during streaming, enabling real-time UI updates before the LLM finishes the full response [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:43]().
*   **Change Detection**: Compares `prevSlidesRef` with `nextSlides` to determine the `activeSlideIndex`, which is used to track the currently generating slide [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:50-67]().
*   **Index Stability**: Maintains a `highestActiveIndex` to ensure the UI progress indicator only moves forward [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:69-72]().

**Sources**: [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:10-164]()

### usePresentationStreaming Hook

Once the outline is confirmed, the presentation enters the full generation phase. The `usePresentationStreaming` hook handles the incremental rendering of complete slides (including content and layout assignments).

**Endpoint**: `GET /api/v1/ppt/presentation/stream/{id}`

**Key Features**:
*   **Incremental Slide Dispatch**: Unlike outline streaming which updates text, this hook dispatches new slide objects to the Redux store as soon as they are fully formed in the partial JSON [servers/nextjs/app/(presentation-generator)/presentation/hooks/usePresentationStreaming.ts:47-60]().
*   **State Synchronization**: Sets `isStreaming` to true in the `presentationGeneration` slice to prevent auto-save conflicts during generation [servers/nextjs/store/slices/presentationGeneration.ts:45-47]().
*   **Cleanup**: Automatically removes the `stream=true` query parameter from the URL upon completion or closure to prevent accidental re-triggering on refresh [servers/nextjs/app/(presentation-generator)/presentation/hooks/usePresentationStreaming.ts:74-76]().

**Sources**: [servers/nextjs/app/(presentation-generator)/presentation/hooks/usePresentationStreaming.ts:12-130](), [servers/nextjs/store/slices/presentationGeneration.ts:45-47]()

---

## Data Flow: Transition to Presentation

The transition from outline streaming to full presentation generation involves a "prepare" step where the user-selected layout and the generated outlines are committed to the backend.

**Sequence Diagram: Generation Transition**

```mermaid
sequenceDiagram
    participant UI as Outline_Tab
    participant Hook as usePresentationGeneration.ts
    participant API as PresentationGenerationApi
    participant Store as Redux_Store

    UI->>Hook: handleSubmit()
    Hook->>API: presentationPrepare(presentation_id, outlines, layout)
    API-->>Hook: 200 OK (Success)
    Hook->>Store: dispatch(clearPresentationData())
    Hook->>UI: router.replace("/presentation?stream=true")
```

**Implementation Details**:
*   **Layout Mapping**: The hook maps selected templates (built-in or custom) to the schema expected by the backend, ensuring the LLM knows the JSON structure for each slide [servers/nextjs/app/(presentation-generator)/outline/hooks/usePresentationGeneration.ts:89-141]().
*   **Redux Reset**: Clears previous presentation data to ensure the new stream starts from a clean state [servers/nextjs/app/(presentation-generator)/outline/hooks/usePresentationGeneration.ts:150]().

**Sources**: [servers/nextjs/app/(presentation-generator)/outline/hooks/usePresentationGeneration.ts:72-162](), [servers/nextjs/store/slices/presentationGeneration.ts:70-72]()

---

## Code Entity Reference

### Frontend Streaming Hooks & Actions

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `useOutlineStreaming` | [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:10]() | Manages SSE for outline generation with JSON repair. |
| `usePresentationStreaming` | [servers/nextjs/app/(presentation-generator)/presentation/hooks/usePresentationStreaming.ts:12]() | Manages SSE for full presentation generation. |
| `usePresentationGeneration` | [servers/nextjs/app/(presentation-generator)/outline/hooks/usePresentationGeneration.ts:19]() | Orchestrates the transition from outline to slide stream. |
| `setStreaming` | [servers/nextjs/store/slices/presentationGeneration.ts:45]() | Redux action to toggle the global streaming state. |
| `setPresentationData` | [servers/nextjs/store/slices/presentationGeneration.ts:81]() | Redux action to update the presentation with streamed chunks. |

### Related Services

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `PresentationGenerationApi` | [servers/nextjs/app/(presentation-generator)/services/api/presentation-generation.ts]() | API wrapper for presentation preparation and streaming calls. |
| `jsonrepair` | [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:5]() | External library used to fix truncated JSON during streaming. |

**Sources**: [servers/nextjs/app/(presentation-generator)/outline/hooks/useOutlineStreaming.ts:1-164](), [servers/nextjs/app/(presentation-generator)/presentation/hooks/usePresentationStreaming.ts:1-130](), [servers/nextjs/store/slices/presentationGeneration.ts:1-230]()

---

# Page: Asynchronous Generation

# Asynchronous Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page documents Presenton's asynchronous presentation generation system, which allows API clients to submit long-running generation requests without blocking or maintaining an active connection. Unlike the [Real-time Streaming](5.6) approach that uses Server-Sent Events for immediate feedback, asynchronous generation uses background tasks, database-stored status tracking, and optional webhook notifications.

This system is designed for:
- **Batch processing** where immediate results are not required.
- **External integrations** that cannot maintain long-lived HTTP connections.
- **High-concurrency scenarios** where connection pooling is a concern.
- **Webhook-driven workflows** where the calling system prefers push notifications.

For interactive, real-time generation with progressive rendering, see [Real-time Streaming (5.6)](5.6). For the underlying generation logic, see [Generation Pipeline (5.1)](5.1).

---

## System Architecture

The asynchronous generation system follows a **fire-and-forget** pattern with optional status polling and webhook notifications:

### Asynchronous Workflow Diagram
```mermaid
sequenceDiagram
    participant Client
    participant API as "presentation_router [/presentation/generate/async]"
    participant BG as "fastapi.BackgroundTasks"
    participant Handler as "generate_presentation_handler"
    participant DB as "AsyncPresentationGenerationTaskModel [SQLModel]"
    participant Webhook as "WebhookService"
    
    Client->>API: "POST request with GeneratePresentationRequest"
    API->>API: "check_if_api_request_is_valid()"
    API->>DB: "CREATE task entry"
    Note over DB: "status: 'pending'<br/>message: 'Queued for generation'"
    DB-->>API: "task.id"
    API->>BG: "background_tasks.add_task(generate_presentation_handler)"
    API-->>Client: "200 OK + Task Metadata"
    
    Note over Client: "Client can now disconnect"
    
    BG->>Handler: "Execute in background"
    
    loop "Generation Stages"
        Handler->>DB: "UPDATE status/message"
        Note over DB: "'Generating outlines'<br/>'Selecting layouts'<br/>'Generating slides'<br/>'Fetching assets'<br/>'Exporting presentation'"
    end
    
    alt "Success"
        Handler->>DB: "UPDATE status='completed', data=result"
        Handler->>Webhook: "send_webhook(PRESENTATION_GENERATION_COMPLETED)"
        Webhook-->>Client: "POST to subscribed webhook URL"
    else "Failure"
        Handler->>DB: "UPDATE status='error', error=details"
        Handler->>Webhook: "send_webhook(PRESENTATION_GENERATION_FAILED)"
        Webhook-->>Client: "POST to subscribed webhook URL"
    end
    
    opt "Client Polling"
        Client->>API: "GET /status/{id}"
        API->>DB: "SELECT by id"
        DB-->>Client: "Current status + data/error"
    end
```
**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:819-853](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:490-802]()

---

## Endpoint Comparison

Presenton provides two generation endpoints with different interaction patterns:

| Feature | `/generate` (Sync) | `/generate/async` (Async) |
|---------|-------------------|---------------------------|
| **Response Pattern** | Blocks until complete | Immediate task ID response |
| **Connection Duration** | Entire generation time (minutes) | < 1 second |
| **Progress Updates** | None (blocking) | Status polling + webhooks |
| **Timeout Risk** | High (long HTTP connection) | None |
| **Use Case** | Simple scripts, testing | Production integrations |
| **Error Handling** | Immediate HTTP exception | Stored in task status |
| **Underlying Handler** | `generate_presentation_handler` | `generate_presentation_handler` |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:804-816](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:819-853]()

---

## Request Validation

Both synchronous and asynchronous endpoints share the same validation logic through `check_if_api_request_is_valid`:

### Validation Flow Diagram
```mermaid
graph TB
    Start["check_if_api_request_is_valid()"]
    GenID["Generate presentation_id [uuid.uuid4()]"]
    CheckContent{"request.content OR<br/>request.slides_markdown OR<br/>request.files?"}
    CheckSlides{"request.n_slides > 0?"}
    CheckTemplate{"request.template in<br/>DEFAULT_TEMPLATES?"}
    CheckCustom{"Template starts with<br/>'custom-'?"}
    QueryDB["Query TemplateModel<br/>by UUID"]
    ValidTemplate{"Template exists<br/>in database?"}
    
    Start-->GenID
    GenID-->CheckContent
    CheckContent--No-->Error400A["HTTPException 400<br/>'content or files required'"]
    CheckContent--Yes-->CheckSlides
    CheckSlides--No-->Error400B["HTTPException 400<br/>'n_slides must be > 0'"]
    CheckSlides--Yes-->CheckTemplate
    CheckTemplate--Yes-->ReturnID["return (presentation_id,)"]
    CheckTemplate--No-->CheckCustom
    CheckCustom--No-->Error400C["HTTPException 400<br/>'Template not found'"]
    CheckCustom--Yes-->QueryDB
    QueryDB-->ValidTemplate
    ValidTemplate--No-->Error400D["HTTPException 400<br/>'Template not found'"]
    ValidTemplate--Yes-->ReturnID
```

**Validation Rules:**
- At least one of `content`, `slides_markdown`, or `files` must be provided [servers/fastapi/api/v1/ppt/endpoints/presentation.py:456-460]().
- `n_slides` must be greater than 0 [servers/fastapi/api/v1/ppt/endpoints/presentation.py:462-466]().
- Template must exist in `DEFAULT_TEMPLATES` or be a valid custom template with `custom-{uuid}` format [servers/fastapi/api/v1/ppt/endpoints/presentation.py:468-485]().

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:447-487]()

---

## Background Task Execution

FastAPI's `BackgroundTasks` system is used to execute the generation handler after the HTTP response is sent.

**Implementation Logic:**
1. **Validate request**: Calls `check_if_api_request_is_valid` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:825]().
2. **Create status tracker**: Initializes `AsyncPresentationGenerationTaskModel` with status `pending` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:827-832]().
3. **Schedule background task**: Adds `generate_presentation_handler` to `background_tasks` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:837-844]().
4. **Return immediately**: Returns the `async_status` object containing the task ID [servers/fastapi/api/v1/ppt/endpoints/presentation.py:847]().

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:819-853]()

---

## Status Tracking Model

The `AsyncPresentationGenerationTaskModel` stores the current state of asynchronous generation tasks.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `str` | Auto-generated unique identifier (returned to client) |
| `created_at` | `datetime` | Task creation timestamp |
| `updated_at` | `datetime` | Last status update timestamp |
| `status` | `str` | Current state: `"pending"`, `"completed"`, or `"error"` |
| `message` | `str` | Human-readable progress message |
| `data` | `dict` | Success result (`PresentationPathAndEditPath`) when completed |
| `error` | `dict` | `APIErrorModel` when status is `"error"` |

**Sources:** [servers/fastapi/models/sql/async_presentation_generation_status.py:1-20]() (referenced in [servers/fastapi/api/v1/ppt/endpoints/presentation.py:50-52]())

---

## Generation Handler with Status Updates

The `generate_presentation_handler` function orchestrates the entire generation pipeline and updates status at each stage if an `async_status` object is provided.

### Generation Pipeline with Status Updates
```mermaid
graph TB
    Start["generate_presentation_handler()"]
    ParseInput{"Using slides_markdown?"}
    
    UpdateOutlines["UPDATE: 'Generating presentation outlines'"]
    LoadDocs["DocumentsLoader.load_documents()"]
    GenOutlines["generate_ppt_outline()"]
    
    UpdateStructure["UPDATE: 'Selecting layout for each slide'"]
    GetLayout["get_layout_by_name()"]
    GenStructure["generate_presentation_structure()"]
    
    UpdateSlides["UPDATE: 'Generating slides'"]
    BatchLoop["Loop in batches of 10:<br/>get_slide_content_from_type_and_outline()"]
    
    UpdateAssets["UPDATE: 'Fetching assets for slides'"]
    FetchAssets["process_slide_and_fetch_assets()"]
    
    UpdateExport["UPDATE: 'Exporting presentation'"]
    Export["export_presentation()"]
    
    UpdateComplete["UPDATE: status='completed'<br/>data=PresentationPathAndEditPath"]
    SendWebhook["WebhookService.send_webhook()<br/>PRESENTATION_GENERATION_COMPLETED"]
    
    Error["CATCH Exception"]
    UpdateError["UPDATE: status='error'<br/>error=APIErrorModel"]
    SendWebhookError["WebhookService.send_webhook()<br/>PRESENTATION_GENERATION_FAILED"]
    
    Start-->ParseInput
    ParseInput--No-->UpdateOutlines
    UpdateOutlines-->LoadDocs-->GenOutlines-->UpdateStructure
    ParseInput--Yes-->UpdateStructure
    
    UpdateStructure-->GetLayout-->GenStructure-->UpdateSlides
    UpdateSlides-->BatchLoop-->UpdateAssets
    UpdateAssets-->FetchAssets-->UpdateExport
    UpdateExport-->Export-->UpdateComplete
    UpdateComplete-->SendWebhook
    
    Start-.->Error
    Error-->UpdateError-->SendWebhookError
```

**Status Update Points:**
- **Outline Generation**: `"Generating presentation outlines"` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:508-511]().
- **Structure Selection**: `"Selecting layout for each slide"` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:580-583]().
- **Slide Generation**: `"Generating slides"` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:668-671]().
- **Asset Processing**: `"Fetching assets for slides"` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:727-730]().
- **Exporting**: `"Exporting presentation"` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:745-748]().
- **Completion**: Status set to `"completed"` with final data [servers/fastapi/api/v1/ppt/endpoints/presentation.py:760-765]().

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:490-802]()

---

## Status Polling Endpoint

Clients check the current status of their generation task via the following endpoint:

**Endpoint:** `GET /presentation/status/{id}` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:855-867]().

**Response Example (Completed):**
```json
{
  "id": "task-uuid",
  "status": "completed",
  "message": "Presentation generation completed",
  "data": {
    "presentation_id": "pres-uuid",
    "path": "/exports/presentation.pptx",
    "edit_path": "/presentation?id=pres-uuid"
  },
  "error": null
}
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:855-867]()

---

## Webhook Notification System

The asynchronous generation system pushes notifications to registered webhook URLs when generation completes or fails.

### Webhook Service Interaction
```mermaid
graph TB
    subgraph "Handler Completion"
        Success["generate_presentation_handler()<br/>completes successfully"]
        Failure["generate_presentation_handler()<br/>throws exception"]
    end
    
    subgraph "CONCURRENT_SERVICE"
        TriggerSuccess["run_task(None, WebhookService.send_webhook,<br/>PRESENTATION_GENERATION_COMPLETED, data)"]
        TriggerFailure["run_task(None, WebhookService.send_webhook,<br/>PRESENTATION_GENERATION_FAILED, error)"]
    end
    
    subgraph "WebhookService"
        Query["Query WebhookSubscription<br/>WHERE event = trigger_event"]
        Loop["For each subscription"]
        SendPost["POST to subscription.url"]
    end
    
    Success-->TriggerSuccess
    Failure-->TriggerFailure
    TriggerSuccess-->Query
    TriggerFailure-->Query
    Query-->Loop
    Loop-->SendPost
```

**Webhook Events:**
- `presentation.generation.completed`: Triggered on success [servers/fastapi/enums/webhook_event.py:4]().
- `presentation.generation.failed`: Triggered on error [servers/fastapi/enums/webhook_event.py:5]().

**Concurrent Execution:**
Webhooks are dispatched using `CONCURRENT_SERVICE.run_task` [servers/fastapi/services/concurrent_service.py:16-36](). This ensures that the webhook delivery process does not block the completion of the background task itself [servers/fastapi/api/v1/ppt/endpoints/presentation.py:767-772]().

**Sources:** [servers/fastapi/services/webhook_service.py:1-56](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:767-772](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:784-789]()

---

## Error Handling Strategy

The asynchronous handler implements a comprehensive error handling strategy to ensure task status is always updated even if a failure occurs:

1. **Exception Capture**: The entire handler is wrapped in a `try...except` block [servers/fastapi/api/v1/ppt/endpoints/presentation.py:777]().
2. **Normalization**: Non-HTTP exceptions are converted to a standard `HTTPException(500)` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:778-780]().
3. **Webhook Dispatch**: `PRESENTATION_GENERATION_FAILED` event is triggered [servers/fastapi/api/v1/ppt/endpoints/presentation.py:784-789]().
4. **Status Persistence**: If `async_status` is present, the status is set to `"error"` and the `APIErrorModel` is saved to the `error` field in the database [servers/fastapi/api/v1/ppt/endpoints/presentation.py:792-798]().

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:777-802]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

The Template System manages all presentation layouts in Presenton, providing a flexible architecture for both built-in and user-defined custom templates. It handles template discovery, validation, compilation, caching, and rendering. This document covers the complete template lifecycle from definition to runtime rendering.

For information about how templates are used during AI-powered presentation generation, see [Presentation Generation](#5). For details on how slides are edited after generation, see [Presentation Editor](#7).

---

## Template System Architecture

The template system consists of four major subsystems: template discovery and loading, schema validation, runtime compilation (for custom templates), and slide rendering.

**Template System Component Diagram**

```mermaid
graph TB
    subgraph "Template Sources"
        BuiltInFiles["Built-in Templates<br/>presentation-templates/*/"]
        CustomDB["Custom Templates<br/>Database API"]
    end
    
    subgraph "LayoutContext Provider"
        LoadLayouts["loadLayouts()"]
        BuildData["buildData()"]
        LoadCustomLayouts["LoadCustomLayouts()"]
        
        LayoutCache["layoutCache<br/>Map<string, ComponentType>"]
        LayoutData["LayoutData<br/>layoutsById, layoutsByTemplateID, etc."]
    end
    
    subgraph "Compilation Pipeline"
        CompileCustom["compileCustomLayout()"]
        BabelTransform["Babel.transform()"]
        FunctionFactory["new Function()"]
    end
    
    subgraph "Rendering System"
        UseTemplateLayouts["useTemplateLayouts()"]
        GetLayout["getLayout()"]
        V1ContentRender["V1ContentRender Component"]
    end
    
    subgraph "UI Components"
        TemplatePreview["Template Preview Pages"]
        TemplateSelection["TemplateSelection"]
        NewSlide["NewSlide Dialog"]
    end
    
    BuiltInFiles --> LoadLayouts
    CustomDB --> LoadCustomLayouts
    
    LoadLayouts --> BuildData
    LoadLayouts --> LoadCustomLayouts
    
    BuildData --> LayoutData
    LoadCustomLayouts --> CompileCustom
    CompileCustom --> BabelTransform
    BabelTransform --> FunctionFactory
    FunctionFactory --> LayoutData
    
    BuildData --> LayoutCache
    FunctionFactory --> LayoutCache
    
    LayoutData --> UseTemplateLayouts
    LayoutCache --> GetLayout
    UseTemplateLayouts --> V1ContentRender
    GetLayout --> V1ContentRender
    
    LayoutData --> TemplatePreview
    LayoutData --> TemplateSelection
    LayoutData --> NewSlide
```

For details, see [Layout System Architecture](#6.1).

**Sources:** [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:15-17](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:12-13]()

---

## Built-in Templates

Built-in templates are static layouts stored within the codebase. They provide the foundational visual styles for presentations.

- **Storage**: Located in the `presentation-templates/` directory.
- **Discovery**: The system uses `getTemplatesByTemplateName` and the `templates` group constant to resolve built-in assets.
- **Structure**: Each template includes a React component and metadata defining the data it accepts.

For details, see [Built-in Template Library](#6.2).

**Sources:** [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:13-13](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:28-30]()

---

## Custom Template Creation

Users can create their own templates using HTML and Tailwind CSS. These are stored in the database and loaded dynamically.

- **Schema Definition**: Custom templates define their content structure using schemas retrieved via `useCustomTemplateDetails`.
- **Styling**: Tailwind CSS is used for styling; the system dynamically injects the Tailwind CDN via a script tag when custom templates are detected in `PdfMakerPage` or `GroupLayoutPreview`.
- **Management**: Users can delete and manage these via the `TemplateService.deleteCustomTemplate` interface.

For details, see [Custom Template Creation](#6.3).

**Sources:** [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:34-44](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:23-24](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:42-50](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:52-67]()

---

## Template Compilation

Because custom templates are stored as raw strings of code, they must be compiled at runtime to be executable by the browser.

- **Compilation State**: The UI tracks compilation progress, showing a "Compiling templates..." loader while processing custom layouts.
- **Dependency Injection**: The system ensures necessary environment scripts (like Tailwind) are present in the DOM before rendering compiled code.
- **Validation**: Runtime errors during custom template loading are caught and displayed as "Error loading template" alerts.

For details, see [Template Compilation](#6.4).

**Sources:** [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:71-81](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:84-98]()

---

## Template Preview

The preview system allows users to visualize how a template will look with sample data before applying it to a presentation.

- **Preview Page**: Accessible via the `GroupLayoutPreview` component at `/template-preview/[slug]`.
- **Dynamic Loading**: Fetches either static templates using `getTemplatesByTemplateName` or custom template details via the `useCustomTemplateDetails` hook based on the URL slug prefix.
- **Layout Management**: Provides controls for navigating back to the template gallery or deleting custom templates.

For details, see [Template Preview](#6.5).

**Sources:** [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:15-40](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:137-185]()

---

## Slide Rendering

The final stage of the template system is rendering the slide content onto the screen or into a static format like PDF.

- **V1ContentRender**: The primary component responsible for rendering a slide's layout and content, used in both the editor and the `PdfMakerPage`.
- **Theme Application**: Supports dynamic theming in `applyTheme` by mapping CSS variables (e.g., `--primary-color`, `--background-color`) to the presentation's theme data.
- **Font Loading**: Uses `useFontLoader` to dynamically inject font stylesheets (Google Fonts or local) into the document head by creating `<style>` elements with `@import` rules.

**Theme Variable Mapping** [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:73-90]():

| CSS Variable | Theme Data Path |
|--------------|-----------------|
| `--primary-color` | `theme.data.colors['primary']` |
| `--background-color` | `theme.data.colors['background']` |
| `--card-color` | `theme.data.colors['card']` |
| `--primary-text` | `theme.data.colors['primary_text']` |
| `--graph-0` to `--graph-9` | `theme.data.colors['graph_N']` |

**Slide Rendering Flow**

```mermaid
sequenceDiagram
    participant P as "PdfMakerPage"
    participant T as "applyTheme"
    participant F as "useFontLoader"
    participant R as "V1ContentRender"

    P->>P: fetchUserSlides()
    P->>T: applyTheme(data.theme)
    T->>F: useFontLoader(fonts)
    F->>F: injectFonts() into document.head
    T->>T: element.style.setProperty(CSS_VARS)
    P->>R: <V1ContentRender slide={slide} />
```

For details, see [Slide Rendering](#6.6).

**Sources:** [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:68-102](), [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:162-163](), [servers/nextjs/app/(presentation-generator)/hooks/useFontLoader.tsx:2-15]()

---

# Page: Layout System Architecture

# Layout System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document explains the Layout System Architecture, which is built around four core components:

1.  **LayoutContext** - React Context providing centralized layout state and operations.
2.  **useLayout Hook** - Consumer API for accessing layout data and methods.
3.  **Layout Loading/Compilation** - Pipeline for loading built-in layouts and compiling custom layouts with Babel.
4.  **Caching Strategies** - In-memory caching system for compiled React components.

The system manages all slide layout templates in the application, handling template discovery, dynamic compilation, and efficient component caching. It provides a unified interface for components to retrieve and render both statically imported built-in templates and dynamically compiled custom templates from the database.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:1-714]()

---

## System Overview

The Layout Context (`LayoutContext.tsx`) is a React Context Provider that serves as the central registry for all slide layouts. It implements lazy-loading, Babel-based compilation, Map-based caching, and type-safe access patterns.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "React Application Tree"
        APP["Application Root"]
        LP["LayoutProvider<br/>(LayoutContext.tsx:134-705)"]
        CONSUMERS["Layout Consumers<br/>(SlideContent, TemplateSelection, etc.)"]
    end
    
    subgraph "Context API"
        CTX["LayoutContext<br/>(createContext line 78)"]
        HOOK["useLayout() Hook<br/>(LayoutContext.tsx:707-713)"]
    end
    
    subgraph "Data Loading Functions"
        LOAD_LAYOUTS["loadLayouts()<br/>line 280-339"]
        BUILD_DATA["buildData()<br/>line 144-278"]
        LOAD_CUSTOM["LoadCustomLayouts()<br/>line 349-597"]
    end
    
    subgraph "External APIs"
        API_TEMPLATES["/api/templates<br/>(route.ts)"]
        API_SUMMARY["/api/v1/ppt/template-management/summary"]
        API_GET_TEMPLATES["/api/v1/ppt/template-management/get-templates/{id}"]
    end
    
    subgraph "Storage"
        FS["presentation-templates/<br/>Built-in .tsx files"]
        DB["PostgreSQL<br/>presentation_layout_code table"]
        LAYOUT_CACHE["layoutCache Map<br/>line 80"]
    end
    
    subgraph "Compilation"
        BABEL["compileCustomLayout()<br/>line 86-132<br/>Babel.transform()"]
        DYNAMIC["dynamic() import<br/>line 627-635"]
    end
    
    subgraph "State"
        LAYOUT_DATA["layoutData State<br/>LayoutData interface"]
    end
    
    APP --> LP
    LP --> CTX
    CTX --> HOOK
    HOOK --> CONSUMERS
    
    LP --> LOAD_LAYOUTS
    LOAD_LAYOUTS --> API_TEMPLATES
    LOAD_LAYOUTS --> API_SUMMARY
    LOAD_LAYOUTS --> BUILD_DATA
    LOAD_CUSTOM --> BABEL
    
    API_TEMPLATES --> FS
    BUILD_DATA --> DYNAMIC
    BUILD_DATA --> LAYOUT_DATA
    
    API_SUMMARY --> API_GET_TEMPLATES
    API_GET_TEMPLATES --> DB
    LOAD_CUSTOM --> LAYOUT_DATA
    
    DYNAMIC --> LAYOUT_CACHE
    BABEL --> LAYOUT_CACHE
    
    LAYOUT_DATA --> CTX
    LAYOUT_CACHE --> CTX
```

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:78-714](), [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:1-17]()

---

## useLayout Hook

The `useLayout` hook provides typed access to the Layout Context for consumer components. It implements the standard React Context consumer pattern with error handling.

### Hook Implementation

[servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:707-713]()
```typescript
export const useLayout = (): LayoutContextType => {
  const context = useContext(LayoutContext);
  if (context === undefined) {
    throw new Error("useLayout must be used within a LayoutProvider");
  }
  return context;
};
```

The hook throws an error if used outside a `LayoutProvider`, preventing silent failures in components that require layout data.

### Usage Pattern

Consumer components destructure needed methods and state from the hook:

```typescript
const { 
  getLayoutById, 
  getLayout, 
  loading, 
  getFullDataByTemplateID 
} = useLayout();
```

**Primary Consumers:**
- `useTemplateLayouts` hook [servers/nextjs/app/(presentation-generator)/hooks/useTemplateLayouts.tsx:13-14]()
- `TemplateSelection` component [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:18-24]()
- Template preview pages [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:12-13]()
- `PdfMakerPage` component [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:15]()

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:707-713](), [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:1-176]()

---

## Core Data Structures

The Layout Context uses several TypeScript interfaces to maintain type safety and organize template metadata.

### LayoutInfo

Represents metadata about a single slide layout:

```typescript
interface LayoutInfo {
  id: string;              // Unique key: "templateID:layoutId"
  name?: string;           // Display name
  description?: string;    // Description text
  json_schema: any;        // Zod-generated JSON Schema
  templateID: string;      // Parent template identifier
  templateName?: string;   // Template display name
}
```

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:20-27]()

### FullDataInfo

Contains complete layout information including the compiled React component:

```typescript
interface FullDataInfo {
  name: string;
  component: React.ComponentType<any>;  // Compiled React component
  schema: any;                          // JSON Schema
  sampleData: any;                      // Default data from Schema.parse({})
  fileName: string;                     // Source file name
  templateID: string;
  layoutId: string;                     // Full unique ID
}
```

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:28-36]()

### LayoutData

Aggregated data structure maintained by the provider:

```typescript
interface LayoutData {
  layoutsById: Map<string, LayoutInfo>;
  layoutsByTemplateID: Map<string, Set<string>>;
  templateSettings: Map<string, TemplateSetting>;
  fileMap: Map<string, { fileName: string; templateID: string }>;
  templateLayouts: Map<string, LayoutInfo[]>;
  layoutSchema: LayoutInfo[];
  fullDataByTemplateID: Map<string, FullDataInfo[]>;
}
```

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:51-59]()

---

## Layout Provider Component

The `LayoutProvider` component is the core of the system, responsible for loading, compiling, and providing access to all layouts.

### Provider State Management

```mermaid
graph LR
    MOUNT["Component Mount"]
    LOAD["loadLayouts()<br/>(LayoutContext.tsx:280-339)"]
    FETCH_BUILTIN["Fetch /api/templates"]
    BUILD["buildData()"]
    FETCH_CUSTOM["Fetch custom layouts"]
    LOAD_CUSTOM["LoadCustomLayouts()"]
    MERGE["Merge Maps"]
    SET_STATE["setLayoutData()"]
    READY["Provider Ready"]
    
    MOUNT --> LOAD
    LOAD --> FETCH_BUILTIN
    FETCH_BUILTIN --> BUILD
    LOAD --> FETCH_CUSTOM
    FETCH_CUSTOM --> LOAD_CUSTOM
    BUILD --> MERGE
    LOAD_CUSTOM --> MERGE
    MERGE --> SET_STATE
    SET_STATE --> READY
```

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:280-339](), [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:680-682]()

---

## Template Loading Pipeline

The system loads templates in two phases: built-in templates from the filesystem and custom templates from the database.

### Built-in Template Loading (buildData)

The `buildData` function processes built-in templates from the `presentation-templates/` directory.

1.  **Template Discovery** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:158-176](): Iterates through template directories and reads settings.
2.  **File Import** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:178-194](): Uses dynamic `import()` to load each `.tsx` file.
3.  **Validation** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:186-201](): Checks for required `default` (component) and `Schema` (Zod) exports.
4.  **Cache Population** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:203-207](): Immediately caches component in `layoutCache` Map.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:144-278]()

### Custom Template Loading (LoadCustomLayouts)

The `LoadCustomLayouts` function handles user-created templates stored in the database.

1.  **Summary Fetch** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:360-372](): Fetches list of custom presentations with metadata.
2.  **Layout Code Retrieval** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:388-399](): Fetches raw JSX code for each layout.
3.  **Compilation** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:428-429](): Calls `compileCustomLayout()` to transform JSX to executable code.
4.  **Error Handling** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:415-424](): Creates inline error components for failed compilations.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:349-597]()

---

## Layout Compilation System

### Custom Layout Compilation

The `compileCustomLayout` function transforms user-provided JSX code into executable React components using `@babel/standalone` in the browser.

```mermaid
graph TB
    INPUT["JSX Code String<br/>(from database)"]
    CLEAN["Clean Code<br/>(LayoutContext.tsx:88-95)"]
    BABEL["Babel.transform()<br/>(LayoutContext.tsx:96-102)"]
    FACTORY["new Function()<br/>(LayoutContext.tsx:104-129)"]
    MODULE["Module Exports<br/>(default, Schema, layoutId, etc.)"]
    
    INPUT --> CLEAN
    CLEAN --> BABEL
    BABEL --> FACTORY
    FACTORY --> MODULE
    
    CLEAN -.->|Remove| IMPORTS["React imports<br/>Zod imports"]
    FACTORY -.->|Inject| DEPS["React<br/>z (Zod)<br/>Recharts<br/>useRef, useEffect"]
```

**Process Details:**
- **Import Removal** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:88-95](): Strips out import statements since dependencies are injected.
- **Babel Transformation** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:96-102](): Transforms JSX and TypeScript to standard JavaScript.
- **Dependency Injection** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:110-115](): Injects `React`, `z` (Zod), and `Recharts` components into the runtime scope.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:86-132]()

---

## Caching Strategies

### Component Cache (layoutCache Map)

The `layoutCache` Map provides in-memory caching of compiled React components to avoid redundant compilation and imports.

**Cache Declaration:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:80]()
```typescript
const layoutCache = new Map<string, React.ComponentType<{ data: any }>>();
```

**Cache Key Format:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:82-83]()
```typescript
const createCacheKey = (templateID: string, fileName: string): string =>
  `${templateID}/${fileName}`;
```

### Cache Access Pattern

[servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:619-638]()
```typescript
const cacheKey = createCacheKey(fileInfo.templateID, fileInfo.fileName);

// Return cached layout if available
if (layoutCache.has(cacheKey)) {
  return layoutCache.get(cacheKey)!;
}

// Create and cache layout if not available
const Layout = dynamic(...);
layoutCache.set(cacheKey, Layout);
return Layout;
```

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:80](), [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:599-639]()

---

## Font Management

The system dynamically injects fonts required by templates. This is critical for both the editor and export services like PDF generation.

### Font Injection Logic
The `useFontLoader` hook and `applyTheme` function in `PdfMakerPage` handle font loading by creating `<style>` tags with `@import` rules. The `PdfMakerPage` applies these styles to the `presentation-slides-wrapper` element [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:68-102]().

[servers/nextjs/app/(presentation-generator)/hooks/useFontLoader.tsx:3-14]()
```typescript
const injectFonts = (fontUrls: string[]) => {
    fontUrls.forEach((fontUrl) => {
      if (!fontUrl) return;
      let newFontUrl = fontUrl.includes('fonts.googleapis') ? fontUrl : `https://localhost:5000${fontUrl}`;
      const existingStyle = document.querySelector(`style[data-font-url="${newFontUrl}"]`);
      if (existingStyle) return;
      const style = document.createElement("style");
      style.setAttribute("data-font-url", newFontUrl);
      style.textContent = `@import url('${newFontUrl}');`;
      document.head.appendChild(style);
    });
  };
```

### Data Flow for Theming and Rendering

```mermaid
graph TD
    API["DashboardApi.getPresentation<br/>(PdfMakerPage.tsx:54)"]
    STATE["Redux: setPresentationData<br/>(PdfMakerPage.tsx:55)"]
    THEME["applyTheme(theme)<br/>(PdfMakerPage.tsx:68)"]
    CSS_VARS["Set CSS Variables<br/>--primary-color, --graph-0, etc.<br/>(PdfMakerPage.tsx:73-94)"]
    FONT_LOAD["useFontLoader<br/>(PdfMakerPage.tsx:95)"]
    RENDER["V1ContentRender<br/>(PdfMakerPage.tsx:162)"]

    API --> STATE
    STATE --> THEME
    THEME --> CSS_VARS
    THEME --> FONT_LOAD
    STATE --> RENDER
```

**Sources:** [servers/nextjs/app/(presentation-generator)/hooks/useFontLoader.tsx:1-16](), [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:23-176](), [servers/nextjs/app/(presentation-generator)/hooks/useFontLoader.tsx:2-16]()

---

# Page: Custom Template Creation

# Custom Template Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



Custom template creation converts PowerPoint (PPTX) and PDF files into reusable React slide layouts. The system processes uploaded files through FastAPI endpoints, uses OpenAI GPT-4o (or configured models) to generate TSX components with Zod schemas, stores the code in `PresentationLayoutCodeModel`, and compiles it at runtime using Babel within `LayoutContext`.

**Core Workflow:**

| Stage | Endpoint/Function | Output |
|-------|------------------|--------|
| File Processing | `process_pptx_slides()` or `process_pdf_slides()` | Slide screenshots + OXML (PPTX only) |
| HTML Generation | `generate_html_from_slide()` via LLM | HTML/Tailwind layout |
| React Conversion | `generate_react_component_from_html()` via LLM | TSX component + Zod schema |
| Storage | `save_layouts()` | `PresentationLayoutCodeModel` records |
| Compilation | `compileCustomLayout()` | Cached React components |

Template IDs follow the pattern `custom-{presentation_uuid}`. The frontend implementation relies on a suite of custom hooks including `useSlideProcessing`, `useFontManagement`, and `useLayoutSaving` [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:27-44]().

Sources: [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:130-152](), [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:27-44]()

## System Overview

The custom template creation workflow processes PPTX/PDF files through parallel backend pipelines that converge at LLM-driven conversion, then stores the generated TSX code for frontend runtime compilation.

**End-to-End Template Creation Data Flow**
```mermaid
graph TB
    subgraph "Backend: FastAPI"
        FileUpload["POST /pptx-slides/process OR /pdf-slides/process"]
        
        FileUpload --> PPTXPath["PPTX: _extract_slide_xmls() + _convert_pptx_to_pdf()"]
        FileUpload --> PDFPath["PDF: get_page_images_from_pdf_async()"]
        
        PPTXPath --> SlideImages["slide_1.png, slide_2.png, ..."]
        PPTXPath --> OXML["p:sld XML content per slide"]
        PPTXPath --> FontExtraction["extract_fonts_from_oxml() → normalize_font_family_name()"]
        
        PDFPath --> SlideImages
        
        SlideImages --> SlideData["SlideData.screenshot_url"]
        OXML --> SlideData["SlideData.xml_content"]
        FontExtraction --> SlideData["SlideData.normalized_fonts"]
        
        SlideData --> SlideToHTML["POST /slide-to-html/"]
        SlideToHTML --> GenerateHTML["generate_html_from_slide()"]
        GenerateHTML --> GPT5HTML["LLM.responses.create()"]
        GPT5HTML --> HTMLResult["HTML with Tailwind classes"]
        
        HTMLResult --> HTMLToReact["POST /html-to-react/"]
        HTMLToReact --> GenerateReact["generate_react_component_from_html()"]
        GenerateReact --> GPT5React["LLM.responses.create()"]
        GPT5React --> TSXCode["TSX component + Zod Schema"]
        
        TSXCode --> SaveLayouts["POST /template-management/save-layouts"]
        SaveLayouts --> UpsertDB["PresentationLayoutCodeModel"]
    end
    
    subgraph "Frontend: Next.js"
        CustomPage["CustomTemplatePage"]
        CustomPage --> UseSlideProc["useSlideProcessing.processFile()"]
        UseSlideProc --> FetchAPI["fetch('/api/v1/ppt/slide-to-html/')"]
        
        CompileCustom["compileCustomLayout(layout_code)"]
        CompileCustom --> BabelTransform["Babel.transform(cleanCode)"]
    end
    
    UpsertDB -.->|Read on mount| FetchAPI
```

Sources: [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:24-30](), [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:156-184](), [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:22-44](), [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:119-156]()

## File Processing Pipelines

### PPTX Processing Pipeline

The `process_pptx_slides()` endpoint processes uploaded PPTX files through three operations: XML extraction, LibreOffice PDF conversion, and font analysis [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:289-403](). On the frontend, `useSlideProcessing` manages this via `processFile` [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:144-153]().

**PPTX Processing Function Flow**
```mermaid
graph TB
    subgraph "EndpointHandler: PPTX_SLIDES_ROUTER.post('/process')"
        ValidatePPTX["Validate: content_type + 100MB limit"]
        CreateTempDir["tempfile.TemporaryDirectory()"]
        SaveFile["pptx_content → temp_dir/presentation.pptx"]
        
        ValidatePPTX --> CreateTempDir
        CreateTempDir --> SaveFile
    end
    
    subgraph "XML Extraction Path"
        extract_xmls["_extract_slide_xmls()"]
        zipfile_open["zipfile.ZipFile()"]
        find_slides["glob(ppt/slides/slide*.xml)"]
        
        SaveFile --> extract_xmls
        extract_xmls --> zipfile_open
        zipfile_open --> find_slides
        find_slides --> xml_list["List of OXML content"]
    end
    
    subgraph "Image Generation Path"
        convert_pdf["_convert_pptx_to_pdf()"]
        libreoffice_cmd["libreoffice --headless --convert-to pdf"]
        get_images["DocumentsLoader.get_page_images_from_pdf_async()"]
        
        SaveFile --> convert_pdf
        convert_pdf --> libreoffice_cmd
        libreoffice_cmd --> get_images
        get_images --> png_paths["PNG screenshot paths"]
    end
    
    subgraph "Font Analysis Path"
        extract_fonts["extract_fonts_from_oxml()"]
        find_typeface["ET.fromstring() search for a:latin"]
        normalize["normalize_font_family_name()"]
        
        xml_list --> extract_fonts
        extract_fonts --> find_typeface
        find_typeface --> normalize
        normalize --> font_result["FontAnalysisResult"]
    end
```

**SlideData Response Model:**
The `SlideData` model [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:24-28]() carries the structural and visual data:
- `slide_number`: Sequential index.
- `screenshot_url`: Path to the PNG generated via LibreOffice and ImageMagick.
- `xml_content`: Raw OXML from the PPTX archive.
- `normalized_fonts`: Root font families (e.g., "Montserrat" instead of "Montserrat Bold").

Sources: [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:24-28](), [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:108-144](), [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:147-211](), [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:144-153]()

### PDF Processing Pipeline

PDF processing extracts slide images without OXML metadata using `DocumentsLoader.get_page_images_from_pdf_async()` [servers/fastapi/api/v1/ppt/endpoints/pdf_slides.py:71-73]().

**PDF Processing Function Flow**
```mermaid
graph TB
    EndpointPDF["PDF_SLIDES_ROUTER.post('/process')"]
    ValidatePDF["Validate: PDF_MIME_TYPES + 100MB limit"]
    TempDirPDF["tempfile.TemporaryDirectory()"]
    
    ExtractImages["DocumentsLoader.get_page_images_from_pdf_async()"]
    ImageMagick["ImageMagick convert: PDF → PNG"]
    MovePNG["shutil.copy2() to /app_data/images/{uuid}/"]
    BuildResponse["PdfSlidesResponse"]
    
    EndpointPDF --> ValidatePDF
    ValidatePDF --> TempDirPDF
    TempDirPDF --> ExtractImages
    ExtractImages --> ImageMagick
    ImageMagick --> MovePNG
    MovePNG --> BuildResponse
```

The frontend initiates this through `useFileUpload` [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useFileUpload.ts:7-31]() and `FileUploadSection` [servers/nextjs/app/(presentation-generator)/custom-template/components/FileUploadSection.tsx:54-98]().

Sources: [servers/fastapi/api/v1/ppt/endpoints/pdf_slides.py:45-73](), [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useFileUpload.ts:7-31](), [servers/nextjs/app/(presentation-generator)/custom-template/components/FileUploadSection.tsx:54-98]()

## AI Conversion Pipeline

The AI conversion uses LLM Vision and Completion capabilities in two sequential stages. The frontend triggers these via `processSlideToHtml` [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:16-116]().

### Stage 1: Slide to HTML
The function `generate_html_from_slide` [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:130-200]() sends the slide image and OXML to the LLM.
- **Prompt**: `GENERATE_HTML_SYSTEM_PROMPT` [servers/fastapi/api/v1/ppt/endpoints/prompts.py:1-27]() enforces Tailwind usage, exact positioning based on OXML dimensions, and responsive bullet handling.
- **Input**: Image as a data URL and OXML text [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:160-176]().
- **Output**: Raw HTML/Tailwind string wrapped in a specific `relative aspect-video` container [servers/fastapi/api/v1/ppt/endpoints/prompts.py:19]().

### Stage 2: HTML to TSX React
The function `generate_react_component_from_html` [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:229-281]() converts the static HTML into a dynamic React component.
- **Prompt**: `HTML_TO_REACT_SYSTEM_PROMPT` [servers/fastapi/api/v1/ppt/endpoints/prompts.py:29-236]() requires a Zod schema, a component named `dynamicSlideLayout`, and specific handling for charts (Recharts) and diagrams (Mermaid).
- **Rule Enforcement**: Import/Export statements are strictly forbidden in the LLM output to ensure runtime compatibility [servers/fastapi/api/v1/ppt/endpoints/prompts.py:40-42]().

Sources: [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:130-281](), [servers/fastapi/api/v1/ppt/endpoints/prompts.py:1-236](), [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:16-116]()

## Template Storage and Compilation

### Data Model
Generated layouts are stored in the `PresentationLayoutCodeModel` [servers/fastapi/models/sql/presentation_layout_code.py:10-37]():
- `presentation`: UUID of the parent presentation.
- `layout_id`: Kebab-case identifier (e.g., `header-bullet-points-slide`).
- `layout_code`: The raw TSX/React string.
- `fonts`: JSON list of font links required for the layout.

### Runtime Compilation
The frontend uses Babel to compile these strings at runtime. This allows users to create and use templates without a full application rebuild. The process involves:
1. **Cleaning**: Removing any accidental imports using regex [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:270-278]().
2. **Babel Transform**: Converting TSX to browser-compatible JavaScript.
3. **Execution**: Using `new Function()` to instantiate the component, injecting dependencies like `React` and `z` (Zod).

Sources: [servers/fastapi/models/sql/presentation_layout_code.py:10-37](), [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:270-278]()

## Font Normalization Logic

To ensure compatibility between PPTX fonts and web-safe/Google fonts, the system normalizes typeface names.

| Raw OXML Typeface | Normalized Family | Logic |
|-------------------|-------------------|-------|
| `Montserrat-Bold` | `Montserrat` | Strip weight suffixes [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:121-124]() |
| `OpenSans_Italic` | `Open Sans` | Replace separators and strip style [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:112-114]() |
| `CalibriLight` | `Calibri` | Split camel case and strip style [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:102-105]() |

The `normalize_font_family_name` function [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:108-144]() uses a set of `_STYLE_TOKENS` (bold, italic, light, etc.) to filter out font variants and retain only the base family name.

Sources: [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:54-144]()

---

# Page: Template Compilation

# Template Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This page documents the runtime compilation system for custom templates in Presenton. Custom templates are stored as JSX/TypeScript code strings in the database and must be compiled into executable React components at runtime. This process uses Babel to transform the code and employs a Function factory pattern to execute it safely.

For information about the overall layout system architecture, see [6.1 Layout System Architecture](). For details on creating custom templates, see [6.3 Custom Template Creation](). For template preview functionality, see [6.5 Template Preview]().

## Overview

The template compilation system enables users to create custom slide layouts using React/JSX and Zod schemas without requiring a build step. When custom templates are loaded, their code is:

1.  Pre-processed to remove import statements.
2.  Transformed from JSX/TypeScript to executable JavaScript using Babel.
3.  Executed within a controlled scope using a Function factory.
4.  Validated for required exports (default component and `Schema`).
5.  Cached for performance.

The compilation occurs in the browser at runtime, triggered by `LayoutContext.LoadCustomLayouts()` during application initialization.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:85-132](), [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:349-597]()

## Compilation Pipeline

The following diagram illustrates the end-to-end compilation process for custom templates, bridging the gap between raw database strings and live React components.

### Template Compilation Data Flow
```mermaid
graph TD
    subgraph "Database Space"
        DB["PresentationLayoutCodeModel<br/>layout_code (Text)"]
    end

    subgraph "API Layer"
        GET_TEMPLATES["/api/v1/ppt/template-management/get-templates/{id}"]
    end

    subgraph "Frontend Compilation (LayoutContext.tsx)"
        CLEAN["compileCustomLayout()<br/>Remove React/Zod imports"]
        TRANSFORM["Babel.transform()<br/>Presets: react, typescript"]
        FACTORY["new Function(React, _z, Recharts, ...)<br/>Function Factory Execution"]
        VAL["Validate Exports<br/>(default component & Schema)"]
    end

    subgraph "Runtime Space"
        CACHE["layoutCache (Map)"]
        CTX["LayoutContext State<br/>fullDataByTemplateID"]
    end

    DB -->|Fetch| GET_TEMPLATES
    GET_TEMPLATES -->|Raw String| CLEAN
    CLEAN -->|Cleaned String| TRANSFORM
    TRANSFORM -->|ES5 JS| FACTORY
    FACTORY -->|Module Object| VAL
    VAL -->|Valid| CACHE
    VAL -->|Valid| CTX
```

**Sources:** [servers/fastapi/models/sql/presentation_layout_code.py:10-38](), [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:85-132](), [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:349-597]()

## Pre-processing Phase

Before Babel compilation, the template code undergoes pre-processing to remove conflicting imports. Since React and Zod are injected into the Function factory scope, their import statements must be removed to prevent reference errors.

### Import Removal

The `compileCustomLayout` function removes the following patterns:

| Pattern | Regex | Purpose |
| :--- | :--- | :--- |
| React imports | `/import\s+React\s+from\s+'react';?/g` | React is injected as parameter |
| Named Zod imports | `/import\s*{\s*z\s*}\s*from\s+'zod';?/g` | Zod is injected as `_z` |
| All Zod imports | `/import\s+.*\s+from\s+['"]zod['"];?/g` | Catch-all for Zod imports |
| Zod requires | `/const\s+[^=]*=\s*require\(['"]zod['"]\);?/g` | CommonJS-style imports |
| TypeScript keyword | `/typescript/g` | Remove stray keywords |

Additionally, the code removes leading/trailing whitespace and normalizes line endings.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:88-95]()

## Babel Transformation

### Transformation Configuration

The cleaned code is transformed using Babel Standalone with the following configuration:

```javascript
Babel.transform(cleanCode, {
  presets: [
    ["react", { runtime: "classic" }],
    ["typescript", { isTSX: true, allExtensions: true }],
  ],
  sourceType: "script",
})
```

**Preset Details:**

*   **react (classic runtime):** Transforms JSX into `React.createElement()` calls, requiring React in scope.
*   **typescript:** Strips TypeScript types and enables JSX transformation in `.tsx` files.
*   **sourceType: "script":** Treats code as a script (not a module) for Function factory compatibility.

The transformation converts JSX/TypeScript code into plain JavaScript that can be executed by `new Function()`.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:96-102]()

## Runtime Execution

### Function Factory Pattern

The compiled JavaScript is executed using a Function factory that injects dependencies into scope:

```javascript
const factory = new Function(
  "React",
  "_z",
  "Recharts",
  `
    const z = _z;
    const useRef = React.useRef;
    const useEffect = React.useEffect;
    
    // Expose Recharts components
    const { ResponsiveContainer, LineChart, Line, ... } = Recharts || {};
    
    ${compiled}
    
    return {
      __esModule: true,   
      default: typeof dynamicSlideLayout !== 'undefined' 
        ? dynamicSlideLayout 
        : (typeof DefaultLayout !== 'undefined' ? DefaultLayout : undefined),
      layoutName,
      layoutId,
      layoutDescription,
      Schema
    };
  `
);
```

### Injected Dependencies

The factory injects the following into the execution scope:

| Parameter | Description | Usage |
| :--- | :--- | :--- |
| `React` | React library | Component creation, hooks |
| `_z` (aliased to `z`) | Zod validation library | Schema definition |
| `Recharts` | Recharts charting library | Chart components |
| `useRef`, `useEffect` | React hooks | Destructured for convenience |
| All Recharts components | Charting components | Destructured from Recharts |

The factory is then invoked with actual library references: `return factory(React, z, Recharts);`.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:104-132]()

## Error Handling and Validation

### Validation Flow

After compilation, the system validates that the module exports the required fields: a default React component and a Zod `Schema`.

### Error Component Factory

When compilation or validation fails, the system creates an inline error component via `createErrorComponent()` that displays diagnostic information.

```javascript
const createErrorComponent = (title: string, message: string): React.ComponentType<{ data: any }> => {
  const ErrorSlide: React.FC<{ data: any }> = () => (
    <div className="aspect-video w-full h-full bg-red-50 text-red-700 flex flex-col items-start justify-start p-4 space-y-2">
      <div className="text-sm font-semibold">{title}</div>
      <pre className="text-xs whitespace-pre-wrap break-words max-h-full overflow-auto bg-red-100 rounded-md p-2 border border-red-200">
        {message}
      </pre>
    </div>
  );
  ErrorSlide.displayName = "CustomTemplateErrorSlide";
  return ErrorSlide;
};
```

**Error Types Handled:**

| Error Type | Trigger | Error Component Created |
| :--- | :--- | :--- |
| Missing default export | `!module.default` | "Invalid export in {name}" |
| Missing Schema export | `!module.Schema` | "Schema missing in {name}" |
| Compilation error | `Babel.transform()` throws | "Compilation error in {name}" |
| Schema.parse() failure | `Schema.parse({})` throws | "Schema.parse failed for {name}" |

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:414-576]()

## Layout Saving Workflow

The transition from a processed slide (HTML) to a compiled template (React) is handled by the `useLayoutSaving` hook. This involves an LLM-powered conversion step where static HTML is transformed into a dynamic React component with a Zod schema.

### Save Layout Pipeline
```mermaid
sequenceDiagram
    participant UI as SaveLayoutModal
    participant Hook as useLayoutSaving.ts
    participant API as /api/v1/ppt/html-to-react/
    participant DB as TemplateManagement API

    UI->>Hook: saveLayout(name, desc)
    loop For Each Slide
        Hook->>API: POST { html, image }
        Note right of API: HTML_TO_REACT_SYSTEM_PROMPT
        API-->>Hook: { react_component }
    end
    Hook->>DB: POST /templates (Metadata)
    Hook->>DB: POST /save-templates (Layout Code)
    Note over DB: Stores in PresentationLayoutCodeModel
    DB-->>Hook: success
    Hook-->>UI: Redirect to Preview
```

The `HTML_TO_REACT_SYSTEM_PROMPT` enforces strict rules for the generated code, including the requirement for a `zod` schema, default values, and the specific component name `dynamicSlideLayout`.

**Sources:** [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useLayoutSaving.ts:27-79](), [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useLayoutSaving.ts:81-191](), [servers/nextjs/app/(presentation-generator)/custom-template/components/SaveLayoutModal.tsx:34-46](), [servers/fastapi/api/v1/ppt/endpoints/prompts.py:29-62]()

## Component Caching

### Cache Structure

Compiled components are stored in a module-level Map for performance:
`const layoutCache = new Map<string, React.ComponentType<{ data: any }>>();`

### Cache Key Generation

Cache keys combine template ID and layout filename:
`const createCacheKey = (templateID: string, fileName: string): string => ${templateID}/${fileName};`

For custom templates, the pattern is: `custom-{presentationId}/{layoutName}`.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:80-83](), [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:599-639]()

## Integration with LLM Generation

The compilation system is critical for the generation pipeline. When the LLM generates content, it uses the `json_schema` extracted from the compiled `Schema`.

1.  **JSON Schema Conversion:** Valid schemas are converted using `z.toJSONSchema()`.
2.  **Sample Data Generation:** `Schema.parse({})` is called to generate defaults for the UI.
3.  **Prompt Engineering:** The LLM receives the schema to ensure the generated JSON matches the expected props for the `dynamicSlideLayout` component.

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:475-505](), [servers/fastapi/api/v1/ppt/endpoints/prompts.py:29-62]()

---

# Page: Template Preview

# Template Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Overview

The template preview system provides dedicated UI interfaces for browsing, managing, and live-editing presentation templates. It supports both built-in templates (stored in the filesystem) and custom AI-generated templates (stored in the database). The system is integrated into several parts of the application:

1.  **Template Selection Tab**: Part of the generation pipeline where users select a visual style for their presentation [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:176-193]().
2.  **Template Gallery Page**: A standalone dashboard view for browsing all available layouts [servers/nextjs/app/(presentation-generator)/template-preview/page.tsx:101-117]().
3.  **Template Detail Page**: A deep-dive view into a specific template's layouts with management capabilities (like deletion) for custom templates [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:15-132]().

The preview system utilizes a combination of CSS transforms for scaling and dynamic React component rendering to provide high-fidelity thumbnails of slide layouts.

## Template Selection Pipeline

During the presentation generation process, the `TemplateSelection` component allows users to choose between "In Built" and "Custom" templates [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:176-191](). It uses memoized components to ensure smooth scrolling and interaction when rendering large numbers of layout previews.

**Diagram: Template Selection Data Flow**

```mermaid
graph TD
    subgraph "FrontendState"
        Redux["presentationGeneration Slice"]
        SelectedTemplate["selectedTemplate State"]
    end

    subgraph "Components"
        TS["TemplateSelection.tsx"]
        BTC["BuiltInTemplateCard"]
        CTC["CustomTemplateCard"]
    end

    subgraph "DataSources"
        Static["presentation-templates/index.ts"]
        Hook["useCustomTemplateSummaries"]
        API["/api/v1/ppt/template-management/summary"]
    end

    Static -->|"imports templates"| TS
    Hook -->|"fetches via"| API
    API -->|"returns CustomTemplates[]"| Hook
    Hook -->|"populates"| TS

    TS -->|"renders"| BTC
    TS -->|"renders"| CTC

    BTC -->|"onSelect"| SelectedTemplate
    CTC -->|"onSelect"| SelectedTemplate

    SelectedTemplate -->|"updates"| Redux
```

**Sources:** [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:4-10](), [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:103-115](), [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:130-173]()

### Implementation Details

*   **Built-in Templates**: These are imported directly from the template library [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:5]().
*   **Custom Templates**: Fetched via the `useCustomTemplateSummaries` hook, which retrieves template metadata (name, description, layout count) from the backend [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:103]().
*   **Selection Logic**: When a user selects a template, the `onSelectTemplate` callback is triggered. For custom templates, the ID is typically passed; for built-in, the full template object is used [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:87-90]().

## Thumbnail Rendering & Scaling

To display multiple slide layouts in a grid without performance degradation, the system uses a "scale-down" technique. Instead of creating separate thumbnail images, it renders the actual React components at full size and scales them down using CSS.

### Built-in Preview Component
The `BuiltInLayoutPreview` component renders a layout at 12% of its original size [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:14-34]().

| Property | Value | Purpose |
| :--- | :--- | :--- |
| **Container Aspect** | `aspect-video` | Maintains 16:9 ratio [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:22]() |
| **Transform Scale** | `scale-[0.12]` | Shrinks the component to thumbnail size [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:27]() |
| **Origin** | `origin-top-left` | Ensures scaling anchors to the corner [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:27]() |
| **Wrapper Dimensions** | `833.33%` | Counter-acts the 0.12 scale (1/0.12) to ensure the inner component thinks it has full space [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:28]() |

### Custom Preview Component
The `CustomTemplateCard` uses the `useCustomTemplatePreview` hook to lazily load and compile the code for custom layouts before rendering them in a similar scaled-down container [servers/nextjs/app/(presentation-generator)/template-preview/page.tsx:19-79]().

**Sources:** [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:14-35](), [servers/nextjs/app/(presentation-generator)/template-preview/page.tsx:65-81]()

## Template Detail and Management

The `GroupLayoutPreview` component (found at `/template-preview/[slug]`) provides an expanded view of all layouts within a single template family [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:15-20]().

### Management Actions
For custom templates, this page provides management tools such as:
*   **Deletion**: Users can remove custom templates via `TemplateService.deleteCustomTemplate` [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:52-67]().
*   **Code Compilation**: Custom templates are compiled on-the-fly using `useCustomTemplateDetails` [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:33-38]().

### Runtime Requirements
Since custom templates are often authored using Tailwind CSS utility classes, the preview pages dynamically inject the Tailwind CDN script into the document head if it's not already present [servers/nextjs/app/(presentation-generator)/template-preview/page.tsx:104-112](). This ensures that the compiled JSX from the custom template renders with the correct styles immediately [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:91-101]().

## Key Components and Hooks

| Entity | Role | Source |
| :--- | :--- | :--- |
| `TemplateSelection` | Main UI for browsing and picking templates in the outline view. | [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:87]() |
| `useCustomTemplateSummaries` | Fetches a list of all custom templates created by the user. | [servers/nextjs/app/(presentation-generator)/template-preview/page.tsx:11]() |
| `useCustomTemplatePreview` | Handles lazy-loading and compilation of custom layout code for thumbnails. | [servers/nextjs/app/(presentation-generator)/template-preview/page.tsx:12]() |
| `useCustomTemplateDetails` | Retrieves full layout code and metadata for a specific custom template. | [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:12]() |
| `BuiltInTemplateCard` | Memoized component for rendering built-in template previews. | [servers/nextjs/app/(presentation-generator)/outline/components/TemplateSelection.tsx:38]() |
| `V1ContentRender` | The core rendering engine used to display slide content in previews and final views. | [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:15]() |

**Diagram: Custom Template Preview Pipeline**

```mermaid
sequenceDiagram
    participant UI as "CustomTemplateCard"
    participant Hook as "useCustomTemplatePreview"
    participant API as "TemplateManagementAPI"
    participant Compiler as "BabelCompiler"

    UI->>Hook: "Request Preview (templateId)"
    Hook->>API: "Fetch Layout Code"
    API-->>Hook: "Raw JSX/HTML"
    Hook->>Compiler: "Compile to React Component"
    Compiler-->>Hook: "Executable Component"
    Hook-->>UI: "previewLayouts[]"
    UI->>UI: "Render in 0.12x Scaled Container"
```

**Sources:** [servers/nextjs/app/(presentation-generator)/template-preview/page.tsx:19-98](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:33-38](), [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:162-164]()

---

# Page: Slide Rendering

# Slide Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the slide rendering pipeline that transforms slide data objects into rendered React components. It covers the core rendering flow, the `V1ContentRender` component, dynamic layout resolution for both built-in and custom templates, and the integration of editing wrappers.

The rendering system is designed to support real-time streaming updates, interactive editing, and high-fidelity export to formats like PDF and PPTX.

---

## Rendering Architecture Overview

The slide rendering pipeline consists of three main layers: the consumer layer (components that display slides), the orchestration layer (`V1ContentRender`), and the component resolution layer (Layout Metadata and Custom Template Hooks).

**Slide Rendering Architecture**

```mermaid
graph TB
    subgraph "Consumer Layer"
        PresentationPage["PresentationPage (Editor View)"]
        PdfMakerPage["PdfMakerPage (Export View)"]
        PresentationMode["PresentationMode (Fullscreen View)"]
    end
    
    subgraph "Orchestration Layer"
        SlideContent["SlideContent"]
        V1ContentRender["V1ContentRender"]
    end
    
    subgraph "Component Resolution"
        getLayoutByLayoutId["getLayoutByLayoutId (Built-in)"]
        useCustomTemplateDetails["useCustomTemplateDetails (Custom)"]
    end
    
    subgraph "Wrapper Components"
        EditableLayoutWrapper["EditableLayoutWrapper (Asset Editing)"]
        TiptapTextReplacer["TiptapTextReplacer (Text Editing)"]
        SlideErrorBoundary["SlideErrorBoundary (Safety)"]
    end
    
    PresentationPage --> SlideContent
    PdfMakerPage --> V1ContentRender
    PresentationMode --> V1ContentRender
    
    SlideContent --> V1ContentRender
    
    V1ContentRender --> getLayoutByLayoutId
    V1ContentRender --> useCustomTemplateDetails
    
    V1ContentRender -->|isEditMode=true| EditableLayoutWrapper
    EditableLayoutWrapper --> TiptapTextReplacer
    TiptapTextReplacer --> SlideErrorBoundary
    SlideErrorBoundary --> LayoutComp["Layout Component"]
    
    V1ContentRender -->|isEditMode=false| LayoutComp
```

**Sources:**
- [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:148-148]()
- [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:171-178]()
- [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:17-152]()
- [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:159-164]()

---

## Core Rendering Component: V1ContentRender

The `V1ContentRender` component is the central dispatcher for slide rendering. It determines whether a slide uses a built-in layout or a user-defined custom layout and applies the necessary editing wrappers.

### Layout Resolution Logic

The component identifies custom templates by checking if the `layout_group` starts with "custom-" or is a valid UUID [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:33-34]().

1.  **Custom Templates**: It uses the `useCustomTemplateDetails` hook to fetch and compile the template code [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:37-41](). It then finds the specific layout within the compiled template [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:53-58]().
2.  **Built-in Templates**: It calls `getLayoutByLayoutId` from the template registry to retrieve the static React component [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:62-63]().

### Rendering States

| State | Condition | UI Output |
| :--- | :--- | :--- |
| **Loading** | Custom template is still compiling/fetching | `Loader2` spinner in an aspect-ratio box [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:68-74]() |
| **Blank** | Slide content object is empty | "Blank Slide" message with instructions [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:78-85]() |
| **Missing** | Layout ID not found in group | Error message showing the missing Layout and Group [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:86-94]() |
| **Success** | Layout component resolved | Rendered layout with `data` prop [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:130-134]() |

**Sources:**
- [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:17-94]()
- [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:130-137]()

---

## Edit Mode vs. View Mode

The rendering pipeline behaves differently based on the `isEditMode` flag.

### Edit Mode (Editor)
When `isEditMode` is `true`, the layout is wrapped in a stack of interactive components:
*   **EditableLayoutWrapper**: Handles image selection, icon replacement, and layout property modifications [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:105-109]().
*   **TiptapTextReplacer**: Injects rich-text editing capabilities into the layout's text fields. It captures changes and dispatches the `updateSlideContent` Redux action [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:110-128]().
*   **SlideErrorBoundary**: Provides a safety net for individual slide rendering failures [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:99-99]().

### View Mode (Presentation/Export)
When `isEditMode` is `false`, the layout component is rendered directly with its data, bypassing all editing overlays [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:145-151](). This is used in `PresentationMode` [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:93-100]() and during PDF/PPTX export in `PdfMakerPage` [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:162-163]().

**Sources:**
- [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:97-144]()
- [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:145-152]()
- [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:93-100]()

---

## Dynamic Asset and Style Injection

The rendering process dynamically handles external dependencies required by specific layouts.

### Tailwind CSS Injection
Since custom templates are often authored with Tailwind utility classes, `SlideContent` and `PdfMakerPage` monitor the slide layout. If a "custom" layout is detected, they inject the Tailwind Play CDN script into the document head if it isn't already present [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:118-131](), [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:33-45]().

### Font Loading
The system uses the `useFontLoader` hook to dynamically load custom fonts defined in a presentation's theme. In the `PdfMakerPage`, these fonts are applied as CSS variables (`--primary-color`, `--heading-font-family`, etc.) to the `presentation-slides-wrapper` container to ensure consistent rendering during export [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:68-102]().

**Sources:**
- [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:118-132]()
- [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:33-45]()
- [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:68-102]()

---

## Streaming and Navigation

During the generation process, the UI provides real-time feedback as slides are rendered.

### Streaming Feedback
In `SlideContent`, if `isStreaming` is true, a spinning loader icon is displayed in the top-right corner of the slide [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:140-142](). Interaction buttons (edit, delete, add) are hidden until streaming completes [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:152-162]().

### Auto-Scroll
To keep the user updated on generation progress, `SlideContent` includes a `useEffect` that automatically scrolls the last generated slide into view whenever the slide count increases during a stream [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:95-114]().

**Sources:**
- [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:140-142]()
- [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:95-114]()
- [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:175-184]()

---

## Rendering Data Flow

The following diagram traces data from the API response through the Redux store into the rendered components.

**Data Flow Sequence**

```mermaid
sequenceDiagram
    participant API as "PresentationGenerationApi"
    participant Redux as "presentationGeneration Slice"
    participant Page as "PresentationPage"
    participant SC as "SlideContent"
    participant V1 as "V1ContentRender"
    participant Layout as "Layout Component"

    API->>Redux: setPresentationData(data)
    Redux-->>Page: useSelector(presentationData)
    Page->>SC: Map slides -> <SlideContent slide={slide} />
    SC->>V1: <V1ContentRender slide={slide} isEditMode={true} />
    V1->>V1: Resolve Layout (Built-in or Custom)
    V1->>Layout: <LayoutComp data={slide.content} />
    Layout-->>V1: HTML Elements
    V1-->>SC: Wrapped Interactive Elements
    SC-->>Page: Final Slide DOM
```

**Sources:**
- [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:168-179]()
- [servers/nextjs/app/(presentation-generator)/services/api/presentation-generation.ts:63-114]()
- [electron/servers/nextjs/app/(presentation-generator)/components/V1ContentRender.tsx:130-137]()

---

# Page: Presentation Editor

# Presentation Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The Presentation Editor is the interactive editing interface where users modify generated presentations. It provides real-time editing capabilities for text, images, and icons, along with undo/redo functionality, auto-save, and export options. The editor supports both manual editing and AI-assisted regeneration.

For information about the generation pipeline that creates presentations, see [Presentation Generation](#5). For template rendering details, see [Template System](#6). For export functionality specifics, see [Export & Conversion](#8).

---

## Editor Architecture

The Presentation Editor is composed of three main layers: the UI component layer (`PresentationPage`, `Header`, `SidePanel`), the editing layer (`TiptapTextReplacer`, `EditableLayoutWrapper`, `ImageEditor`, `IconsEditor`), and the state management layer (Redux `presentationGeneration` slice with `undoRedo` slice).

### System Component Map

The following diagram maps high-level editor features to their corresponding code entities, bridging the gap between natural language concepts and the "Code Entity Space".

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["User Interface"]
        TextEdit["Text Editing"]
        AssetEdit["Image/Icon Editing"]
        History["Undo/Redo"]
        AIChat["AI Chat Assistant"]
    end

    subgraph "Code Entity Space"
        PresentationPage["PresentationPage.tsx"]
        TiptapReplacer["TiptapTextReplacer.tsx"]
        EditableWrapper["EditableLayoutWrapper.tsx"]
        UndoRedoHook["usePresentationUndoRedo.ts"]
        ChatComponent["Chat.tsx"]
        ChatService["PresentationChatService.py"]
    end

    UI --- PresentationPage
    TextEdit --- TiptapReplacer
    AssetEdit --- EditableWrapper
    History --- UndoRedoHook
    AIChat --- ChatComponent
    ChatComponent --- ChatService
```
**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:1-191](), [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:1-370](), [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:1-471]()

---

## Component Hierarchy

### PresentationPage

The `PresentationPage` component is the root component that orchestrates the entire editor interface. It manages presentation state, slide navigation, and rendering modes (edit vs. presentation).

| Responsibility | Implementation |
|----------------|----------------|
| **State Initialization** | Fetches presentation data via `usePresentationData` hook [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:47-51]() |
| **Streaming Support** | Handles real-time generation updates via `usePresentationStreaming` [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:68-74]() |
| **Auto-Save** | Debounced auto-save every 2 seconds via `useAutoSave` [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:41-44]() |
| **Undo/Redo** | Initializes history tracking via `usePresentationUndoRedo` [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:76-76]() |
| **Mode Switching** | Toggles between edit and presentation modes [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:91-102]() |

**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:1-191]()

---

### SidePanel and Slide Navigation

The `SidePanel` provides a thumbnail view of all slides and supports drag-and-drop reordering using `@dnd-kit`. It also houses the AI Chat interface as a primary interaction tab.

```mermaid
graph LR
    subgraph "SidePanel.tsx"
        DndContext["DndContext"]
        SortableSlide["SortableSlide"]
        ChatTab["Chat Tab"]
    end

    subgraph "Redux Store"
        setPresentationData["setPresentationData()"]
        addNewSlide["addNewSlide()"]
    end

    DndContext -- "onDragEnd" --> handleDragEnd["handleDragEnd()"]
    handleDragEnd -- "reorder array" --> setPresentationData
    ChatTab -- "renders" --> Chat["Chat.tsx"]
```
**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:81-113](), [servers/nextjs/store/slices/presentationGeneration.ts:81-83]()

---

## Text Editing System

The text editing system uses a two-component architecture: `TiptapTextReplacer` (DOM processor) and `TiptapText` (rich text editor). It dynamically identifies text nodes in the rendered template and maps them to the presentation data structure.

For details, see [Text Editing](#7.2).

**Sources:** [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:1-370]()

---

## Image and Icon Editing

The editor provides a robust asset management system. `EditableLayoutWrapper` resolves DOM elements to their underlying data paths in the presentation state using `findBestDataPath`.

- **ImageEditor**: Provides tabs for AI Generation, Upload, and Properties (cropping/focus) [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:1-620]().
- **IconsEditor**: Allows searching and replacing SVG icons within the presentation layout.

For details, see [Image & Icon Editing](#7.3).

**Sources:** [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:1-620](), [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:1-471]()

---

## AI Chat and Assistance

The editor features a sophisticated AI Chat interface that allows users to modify the presentation through natural language.

### AI Chat Architecture
The system uses a tool-calling pattern where the LLM can interact with the presentation data.

```mermaid
graph TD
    subgraph "Frontend"
        ChatUI["Chat.tsx"]
        MsgAPI["POST /chat/message"]
    end

    subgraph "Backend Service Layer"
        ChatService["PresentationChatService.py"]
        Mem0["Mem0 Memory Integration"]
        Tools["Presentation Tools"]
    end

    ChatUI --> MsgAPI
    MsgAPI --> ChatService
    ChatService --> Mem0
    ChatService --> Tools
    
    Tools -- "getPresentationOutline" --> DB["Database"]
    Tools -- "saveSlide" --> DB
```

For details on tool-calling and memory integration, see [AI Chat Interface](#7.7). For prompt-based slide editing, see [AI-Assisted Editing](#7.6).

**Sources:** [servers/fastapi/services/presentation_chat_service.py:1-200](), [servers/nextjs/app/(presentation-generator)/presentation/components/Chat.tsx:1-150]()

---

## State Management and Undo/Redo

The `presentationGeneration` Redux slice is the single source of truth for the editor. It tracks all modifications to slides, layouts, and assets.

- **History Tracking**: The `undoRedo` slice captures snapshots of the presentation state [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:76-76]().
- **Auto-Save**: The system periodically persists the Redux state to the backend database [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:41-44]().

For details, see [State Management](#7.4) and [Undo/Redo System](#7.5).

**Sources:** [servers/nextjs/store/slices/presentationGeneration.ts:1-400]()

---

## Child Pages

- [Editor Interface](#7.1) — Detailed breakdown of `PresentationPage`, `SidePanel`, and `Header`.
- [Text Editing](#7.2) — Deep dive into `TiptapTextReplacer` and `dataPath` resolution.
- [Image & Icon Editing](#7.3) — Workflows for `ImageEditor`, `IconsEditor`, and asset persistence.
- [State Management](#7.4) — Detailed explanation of the Redux slice and nested state updates.
- [Undo/Redo System](#7.5) — Implementation of history tracking and state restoration.
- [AI-Assisted Editing](#7.6) — How prompts are used to regenerate and modify slide content.
- [AI Chat Interface](#7.7) — Guide to the tool-calling system, `PresentationChatService`, and mem0 memory integration.

---

# Page: Editor Interface

# Editor Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The editor interface is the primary workspace where users interact with generated presentations. Implemented primarily in the `PresentationPage` component, it orchestrates slide navigation, content editing, auto-save functionality, and export operations. The interface provides real-time feedback during generation and supports comprehensive undo/redo operations.

## PresentationPage Component Architecture

The `PresentationPage` component serves as the orchestrator for the entire editing experience, coordinating multiple specialized hooks and child components.

### Component Structure and Responsibilities

```mermaid
graph TB
    PresentationPage["PresentationPage component<br/>servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx"]
    
    subgraph "Custom Hooks"
        usePresentationData["usePresentationData<br/>(fetchUserSlides)"]
        usePresentationNavigation["usePresentationNavigation<br/>(handleSlideClick, toggleFullscreen)"]
        usePresentationStreaming["usePresentationStreaming<br/>(SSE connection management)"]
        useAutoSave["useAutoSave<br/>(debounced save, isSaving state)"]
        usePresentationUndoRedo["usePresentationUndoRedo<br/>(undo/redo state tracking)"]
    end
    
    subgraph "Child Components"
        PresentationHeader["PresentationHeader<br/>(export, present, undo/redo)"]
        SidePanel["SidePanel<br/>(slide thumbnails, reordering)"]
        SlideContent["SlideContent<br/>(individual slide rendering)"]
        LoadingState["LoadingState<br/>(streaming progress)"]
    end
    
    subgraph "Redux State"
        presentationGeneration["presentationGeneration slice<br/>(presentationData, isStreaming)"]
        undoRedoSlice["undoRedo slice<br/>(past, future, present)"]
    end
    
    PresentationPage --> usePresentationData
    PresentationPage --> usePresentationNavigation
    PresentationPage --> usePresentationStreaming
    PresentationPage --> useAutoSave
    PresentationPage --> usePresentationUndoRedo
    
    PresentationPage --> PresentationHeader
    PresentationPage --> SidePanel
    PresentationPage --> SlideContent
    PresentationPage --> LoadingState
    
    usePresentationData --> presentationGeneration
    useAutoSave --> presentationGeneration
    usePresentationUndoRedo --> undoRedoSlice
```

**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:25-189]()

### Local State Management

The `PresentationPage` component maintains several pieces of local state to coordinate the UI:

| State Variable | Type | Purpose |
|---------------|------|---------|
| `loading` | `boolean` | Tracks initial data loading status [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:30]() |
| `selectedSlide` | `number` | Current slide index in view [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:31]() |
| `isFullscreen` | `boolean` | Presentation mode fullscreen state [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:32]() |
| `error` | `boolean` | Error state for failed operations [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:33]() |

**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:30-33]()

## Custom Hooks Integration

The `PresentationPage` component delegates specific responsibilities to custom hooks, each managing a distinct aspect of the editing experience.

```typescript
// Auto-save functionality
const { isSaving } = useAutoSave({
  debounceMs: 2000,
  enabled: !!presentationData && !isStreaming,
});

// Navigation management
const {
  isPresentMode,
  stream,
  handleSlideClick,
  toggleFullscreen,
  handlePresentExit,
  handleSlideChange,
} = usePresentationNavigation(
  presentation_id,
  selectedSlide,
  setSelectedSlide,
  setIsFullscreen
);
```

**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationPage.tsx:41-65]()

## PresentationHeader Component

The `PresentationHeader` component is a navigation bar that provides global presentation controls including export, undo/redo, and theme selection.

### Header Action Flow

```mermaid
graph TB
    PresentationHeader["PresentationHeader component<br/>servers/nextjs/app/(presentation-generator)/presentation/components/PresentationHeader.tsx"]
    
    subgraph "Primary Actions"
        handleReGenerate["handleReGenerate()<br/>lines 185-190"]
        handleExportPptx["handleExportPptx()<br/>lines 107-143"]
        handleExportPdf["handleExportPdf()<br/>lines 145-184"]
        onUndo["onUndo()<br/>from usePresentationUndoRedo"]
        onRedo["onRedo()<br/>from usePresentationUndoRedo"]
    end
    
    subgraph "API Endpoints"
        get_presentation_pptx_model["GET /api/presentation_to_pptx_model?id=:id"]
        export_pptx["POST /api/v1/ppt/presentation/export/pptx"]
        update_content["PATCH /api/v1/ppt/presentation/update"]
    end
    
    subgraph "Redux Actions"
        clearPresentationData["clearPresentationData()"]
        clearHistory["clearHistory()"]
    end
    
    handleExportPptx --> update_content
    handleExportPptx --> get_presentation_pptx_model
    handleExportPptx --> export_pptx
    
    handleReGenerate --> clearPresentationData
    handleReGenerate --> clearHistory
```

### Export Process Details

The export process follows a sequence: save current state, convert to export format, and trigger download.

**PPTX Export Flow:**
1. Calls `PresentationGenerationApi.updatePresentationContent` to ensure the backend has the latest state [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationHeader.tsx:114]().
2. Fetches the PPTX data model via `/api/presentation_to_pptx_model` [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationHeader.tsx:122]().
3. Submits the model to `PresentationGenerationApi.exportAsPPTX` [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationHeader.tsx:127]().
4. Triggers a browser download of the returned path [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationHeader.tsx:130]().

**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/PresentationHeader.tsx:107-143](), [servers/nextjs/app/(presentation-generator)/services/api/presentation-generation.ts:238-251]()

## SidePanel Component

The `SidePanel` provides slide navigation and drag-and-drop reordering using `@dnd-kit`.

### SidePanel Architecture

```mermaid
graph TB
    SidePanel["SidePanel component<br/>servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx"]
    
    subgraph "DnD Kit Integration"
        DndContext["DndContext<br/>(PointerSensor, closestCenter)"]
        SortableContext["SortableContext<br/>(verticalListSortingStrategy)"]
        handleDragEnd["handleDragEnd()<br/>(arrayMove logic)"]
    end
    
    subgraph "Slide Rendering"
        SortableSlide["SortableSlide<br/>(Individual draggable item)"]
        SlideScale["SlideScale<br/>(Thumbnail renderer)"]
    end
    
    SidePanel --> DndContext
    DndContext --> SortableContext
    SortableContext --> SortableSlide
    handleDragEnd --> setPresentationData["dispatch(setPresentationData)"]
```

When a user finishes dragging a slide, `handleDragEnd` calculates the new order using `arrayMove` and updates the `index` property for all slides in the `presentationGeneration` Redux slice [servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:81-113]().

**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:81-113](), [servers/nextjs/app/(presentation-generator)/presentation/components/SortableSlide.tsx:15-88]()

## SlideContent Component

The `SlideContent` component renders the actual slide layout and provides per-slide editing tools.

### Slide Editing Features

*   **AI Prompt Editing**: Users can update a slide's content by providing a natural language prompt. This calls `PresentationGenerationApi.editSlide` [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:56-59]().
*   **Slide Deletion**: Removes the slide from the presentation and adds the previous state to the undo history [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:76-93]().
*   **Streaming Support**: During generation, the component automatically scrolls new slides into view [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:95-114]().
*   **Layout Rendering**: Uses `V1ContentRender` to display the actual slide content based on its defined layout [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:148]().

**Sources:** [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:56-148]()

## Integration with Generation Workflow

The editor interface is the final destination of a multi-step generation pipeline that begins in the `UploadPage`.

```mermaid
graph LR
    UploadPage["UploadPage<br/>(Config + Docs)"]
    DocPreview["DocumentPreviewPage<br/>(Content Review)"]
    PresentationPage["PresentationPage<br/>(Editor)"]
    
    UploadPage -- "decomposeDocuments" --> DocPreview
    DocPreview -- "createPresentation" --> PresentationPage
    UploadPage -- "createPresentation (direct)" --> PresentationPage
```

1.  **Configuration**: `UploadPage` captures `PresentationConfig` (slides, language, tone) [servers/nextjs/app/(presentation-generator)/upload/components/UploadPage.tsx:46-56]().
2.  **Document Processing**: If files are uploaded, `decomposeDocuments` is called [servers/nextjs/app/(presentation-generator)/upload/components/UploadPage.tsx:135](), and users review content in `DocumentPreviewPage` [servers/nextjs/app/(presentation-generator)/documents-preview/components/DocumentPreviewPage.tsx:50]().
3.  **Generation**: `PresentationGenerationApi.createPresentation` initializes the presentation [servers/nextjs/app/(presentation-generator)/upload/components/UploadPage.tsx:160]().
4.  **Editing**: The user is redirected to the `PresentationPage` where content is streamed in real-time.

**Sources:** [servers/nextjs/app/(presentation-generator)/upload/components/UploadPage.tsx:95-178](), [servers/nextjs/app/(presentation-generator)/documents-preview/components/DocumentPreviewPage.tsx:137-187]()

---

# Page: Text Editing

# Text Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This page explains the text editing system in Presenton's presentation editor. The system automatically converts static text elements in slide templates into rich-text editors using Tiptap, enabling users to edit slide content in place while maintaining proper data synchronization with the Redux store.

For information about image and icon editing, see [Image & Icon Editing](7.3). For broader editor architecture, see [Editor Interface](7.1).

---

## System Architecture

The text editing system consists of three primary layers: DOM scanning and replacement, the Tiptap editor component, and Redux state management.

**Text Editing Component Architecture**

```mermaid
graph TB
    subgraph "Component Layer"
        TiptapTextReplacer["TiptapTextReplacer<br/>servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx"]
        TiptapText["TiptapText<br/>servers/nextjs/app/(presentation-generator)/components/TiptapText.tsx"]
    end
    
    subgraph "Tiptap Extensions"
        StarterKit["StarterKit"]
        Markdown["Markdown Extension"]
        Underline["Underline Extension"]
    end
    
    subgraph "State Management"
        Redux["Redux Store"]
        PresentationSlice["presentationGeneration Slice"]
        UpdateAction["updateSlideContent Action"]
    end
    
    subgraph "Data Structures"
        SlideData["slideData Object"]
        DataPath["Data Path String<br/>e.g., 'content.title'"]
    end
    
    TiptapTextReplacer -->|"Scans DOM"| DOMElements["DOM Text Elements"]
    TiptapTextReplacer -->|"Resolves"| DataPath
    TiptapTextReplacer -->|"Renders"| TiptapText
    TiptapTextReplacer -->|"Reads"| SlideData
    
    TiptapText -->|"Uses"| StarterKit
    TiptapText -->|"Uses"| Markdown
    TiptapText -->|"Uses"| Underline
    TiptapText -->|"onContentChange"| TiptapTextReplacer
    
    TiptapTextReplacer -->|"Dispatches"| UpdateAction
    UpdateAction -->|"Updates"| PresentationSlice
    PresentationSlice -->|"Contains"| SlideData
    
    SlideData -->|"Re-renders"| TiptapTextReplacer
```

**Sources:** [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:1-22](), [servers/nextjs/app/(presentation-generator)/components/TiptapText.tsx:1-149](), [servers/nextjs/store/slices/presentationGeneration.ts:139-193]()

---

## TiptapTextReplacer Component

The `TiptapTextReplacer` component wraps slide content and dynamically converts static text elements into editable Tiptap editors. It accepts `children` (the slide template), `slideData` (the slide's content data), `slideIndex`, and an `onContentChange` callback [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:13-22]().

### Component Props and Initialization

| Prop | Type | Purpose |
|------|------|---------|
| `children` | `ReactNode` | Slide template containing text elements to be converted |
| `slideData` | `any` | Slide content data structure used for path resolution |
| `slideIndex` | `number` | Current slide index for Redux updates |
| `onContentChange` | `function` | Callback invoked when text is edited |

**Sources:** [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:13-29]()

### DOM Scanning and Element Detection

The component uses a `containerRef` to access the rendered DOM tree and scans for text elements suitable for editing [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:33-44](). The scanning process is triggered after a 1000ms delay to ensure the DOM is fully ready [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:126]().

**DOM Scanning Process:**

```mermaid
flowchart TD
    Start["useEffect triggers after 1000ms"]
    Start --> QueryElements["querySelectorAll('*')"]
    QueryElements --> Iterate["Iterate over all elements"]
    
    Iterate --> CheckProcessed{"Already processed?"}
    CheckProcessed -->|Yes| Skip["Skip element"]
    CheckProcessed -->|No| CheckIgnored{"In ignored tree?"}
    
    CheckIgnored -->|Yes| Skip
    CheckIgnored -->|No| GetText["Get direct text content"]
    
    GetText --> CheckLength{"Text length > 2?"}
    CheckLength -->|No| Skip
    CheckLength -->|Yes| CheckChildren{"Has text children?"}
    
    CheckChildren -->|Yes| Skip
    CheckChildren -->|No| CheckSkip{"Should skip element?"}
    
    CheckSkip -->|Yes| Skip
    CheckSkip -->|No| Replace["Replace with TiptapText"]
    
    Replace --> FindPath["findDataPath(slideData, text)"]
    FindPath --> CreateRoot["ReactDOM.createRoot()"]
    CreateRoot --> RenderEditor["Render TiptapText"]
    RenderEditor --> StoreRef["Store in rootsRef"]
    
    Skip --> Iterate
    StoreRef --> Iterate
```

**Sources:** [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:41-131]()

### Ignored Element Patterns

The system skips certain element types and class patterns to avoid converting non-text content or interactive components into text editors.

**Ignored Element Types:**
- **Table elements:** `TABLE`, `TBODY`, `THEAD`, `TR`, `TD`, etc. [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:153-162]()
- **SVG elements:** `SVG`, `G`, `PATH`, `CIRCLE`, `RECT`, etc. [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:163-168]()
- **Media/Embedded:** `CANVAS`, `VIDEO`, `AUDIO`, `IFRAME`, `EMBED`, `OBJECT` [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:169-174]()
- **Form/Script:** `SELECT`, `OPTION`, `SCRIPT`, `STYLE` [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:175-180]()

**Ignored Class Patterns:**
Elements with class names containing `chart`, `graph`, `visualization`, `menu`, `dropdown`, `tooltip`, `editor`, `wysiwyg`, `slider`, `carousel`, `flowchart`, `mermaid`, or `diagram` are excluded [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:184-200]().

**Sources:** [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:153-237]()

---

## Data Path Resolution

The `findDataPath` function recursively searches the `slideData` object to locate where a given text string exists in the data structure [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:325](). It returns the path as a string (e.g., `"content.title"`) which is used for state updates.

### Path Resolution Algorithm

```mermaid
flowchart TD
    Start["findDataPath(data, targetText, path='')"]
    Start --> CheckType{"typeof data === 'object'?"}
    CheckType -->|No| ReturnEmpty["Return {path: '', originalText: ''}"]
    
    CheckType -->|Yes| IterateKeys["for (key, value) in data"]
    IterateKeys --> BuildPath["currentPath = path ? path.key : key"]
    
    BuildPath --> CheckString{"typeof value === 'string'?"}
    CheckString -->|Yes| CompareText{"value.trim() === targetText.trim()?"}
    CompareText -->|Yes| ReturnPath["Return {path: currentPath, originalText: value}"]
    
    CheckString -->|No| CheckArray{"Array.isArray(value)?"}
    CheckArray -->|Yes| IterateArray["for i in value.length"]
    IterateArray --> RecurseArray["findDataPath(value[i], targetText, currentPath[i])"]
    RecurseArray --> CheckResult{"result.path exists?"}
    CheckResult -->|Yes| ReturnPath
    
    CheckArray -->|No| CheckObject{"typeof value === 'object'?"}
    CheckObject -->|Yes| RecurseObject["findDataPath(value, targetText, currentPath)"]
    RecurseObject --> CheckResult
    
    CheckResult -->|No| IterateKeys
    CompareText -->|No| IterateKeys
    CheckObject -->|No| IterateKeys
    
    ReturnEmpty --> End["End"]
    ReturnPath --> End
```

**Sources:** [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:325-359]()

---

## TiptapText Editor Component

The `TiptapText` component wraps the Tiptap editor library to provide rich text editing capabilities with a bubble menu for formatting options.

### Editor Configuration

The editor uses `StarterKit`, `Markdown`, and `Underline` extensions [servers/nextjs/app/(presentation-generator)/components/TiptapText.tsx:33](). It converts content to Markdown on `onBlur` and invokes the `onContentChange` callback [servers/nextjs/app/(presentation-generator)/components/TiptapText.tsx:42-49]().

**Formatting Options Table:**

| Format | Icon | Command | Active State Check |
|--------|------|---------|-------------------|
| Bold | `Bold` | `toggleBold()` | `editor.isActive("bold")` |
| Italic | `Italic` | `toggleItalic()` | `editor.isActive("italic")` |
| Underline | `UnderlinedIcon` | `toggleUnderline()` | `editor.isActive("underline")` |
| Strikethrough| `Strikethrough` | `toggleStrike()` | `editor.isActive("strike")` |
| Code | `Code` | `toggleCode()` | `editor.isActive("code")` |

**Sources:** [servers/nextjs/app/(presentation-generator)/components/TiptapText.tsx:83-128]()

---

## Redux State Management

Text edits flow from the `TiptapText` component to the Redux store via the `updateSlideContent` action in the `presentationGeneration` slice [servers/nextjs/store/slices/presentationGeneration.ts:139]().

### updateSlideContent Implementation

The reducer uses a `setNestedValue` helper to update the slide content at the resolved data path [servers/nextjs/store/slices/presentationGeneration.ts:156-186](). It handles both object property access (dot notation) and array indices [servers/nextjs/store/slices/presentationGeneration.ts:163-176]().

**Data Path Update Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Tiptap as "TiptapText"
    participant Replacer as "TiptapTextReplacer"
    participant Redux as "presentationGeneration Slice"
    
    User->>Tiptap: Edits text
    Tiptap->>Tiptap: onBlur triggers
    Tiptap->>Replacer: onContentChange(markdown)
    Replacer->>Redux: dispatch updateSlideContent(slideIndex, dataPath, content)
    Redux->>Redux: setNestedValue(slide.content, dataPath, content)
    Redux-->>Replacer: State change triggers re-render
    Replacer->>Tiptap: Update editor content if different
```

**Sources:** [servers/nextjs/store/slices/presentationGeneration.ts:139-193](), [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:113-120](), [servers/nextjs/app/(presentation-generator)/components/TiptapText.tsx:42-49]()

### Content Synchronization

When `slideData` changes (e.g., via undo/redo or external update), `TiptapTextReplacer` iterates through its `rootsRef` map and re-renders the editors with the latest values from the store [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:134-150]().

**Sources:** [servers/nextjs/app/(presentation-generator)/components/TiptapTextReplacer.tsx:134-150](), [servers/nextjs/app/(presentation-generator)/components/TiptapText.tsx:55-62]()

---

# Page: Image & Icon Editing

# Image & Icon Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page documents the interactive image and icon editing system within the Presenton presentation editor. It covers how images and icons are made clickable, the `ImageEditor` and `IconsEditor` components, AI-powered image generation, file uploads, image manipulation (focus point and object fit), and integration with the Redux store.

For information about text editing, see [7.2 Text Editing](). For overall editor architecture, see [7.1 Editor Interface](). For backend image generation providers, see [9.1 Image Provider Architecture]().

---

## Architecture Overview

The image and icon editing system uses a wrapper-based architecture where the `EditableLayoutWrapper` component scans the DOM for images and icons, makes them clickable, and launches appropriate editors when clicked.

**Architecture Flow Diagram**
```mermaid
graph TB
    subgraph "EditableLayoutWrapper [EditableLayoutWrapper.tsx]"
        Container["containerRef<br/>(DOM Container)"]
        FindImages["findAndProcessImages()<br/>Scan DOM for img/svg"]
        FindPaths["findBestDataPath()<br/>Match DOM elements to data"]
        AttachHandlers["Attach click handlers<br/>Add hover effects"]
    end
    
    subgraph "DOM Elements"
        ImgElements["img elements<br/>(data-editable-processed)"]
        SvgElements["svg elements<br/>(data-editable-processed)"]
    end
    
    subgraph "Data Path Resolution"
        SlideData["slideData object<br/>(from Redux)"]
        ImageData["__image_url__<br/>__image_prompt__"]
        IconData["__icon_url__<br/>__icon_query__"]
    end
    
    subgraph "Active Editor State"
        ActiveEditor["activeEditor<br/>{id, type, src, dataPath, data, element}"]
        ImageEditorComp["ImageEditor [ImageEditor.tsx]"]
        IconsEditorComp["IconsEditor [IconsEditor.tsx]"]
    end
    
    subgraph "Redux Store [presentationGeneration.ts]"
        UpdateImage["updateSlideImage action"]
        UpdateIcon["updateSlideIcon action"]
        UpdateProps["updateImageProperties action"]
    end
    
    Container --> FindImages
    FindImages --> ImgElements
    FindImages --> SvgElements
    
    ImgElements --> FindPaths
    SvgElements --> FindPaths
    FindPaths --> SlideData
    
    SlideData --> ImageData
    SlideData --> IconData
    
    FindPaths --> AttachHandlers
    AttachHandlers --> ActiveEditor
    
    ActiveEditor -->|type === 'image'| ImageEditorComp
    ActiveEditor -->|type === 'icon'| IconsEditorComp
    
    ImageEditorComp --> UpdateImage
    ImageEditorComp --> UpdateProps
    IconsEditorComp --> UpdateIcon
    
    UpdateImage --> SlideData
    UpdateIcon --> SlideData
    UpdateProps --> SlideData
```
Sources: [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:1-469](), [servers/nextjs/store/slices/presentationGeneration.ts:208-303]()

---

## Editable Element Detection

### DOM Scanning and Data Path Resolution

The `EditableLayoutWrapper` uses a scanning system to identify editable images and icons, then resolves their data paths in the slide content structure.

**Detection Process Diagram**
```mermaid
graph TB
    subgraph "Detection [EditableLayoutWrapper.tsx]"
        ScanDOM["querySelectorAll('img:not([data-editable-processed])')"]
        ScanSVG["querySelectorAll('svg:not([data-editable-processed])')"]
    end
    
    subgraph "Path Resolution Logic"
        ExtractSrc["Extract src/data-path attribute"]
        FindAll["findAllDataPaths(targetUrl, slideData)"]
        MatchMultiple["Multiple matches found?"]
        UsePosition["Use DOM position to disambiguate"]
        SingleMatch["Return path, type, data"]
    end
    
    subgraph "Slide Data Schema"
        ContentPath["content.section.images[0].__image_url__"]
        IconPath["content.features[2].__icon_url__"]
    end
    
    subgraph "Element Metadata"
        SetProcessed["setAttribute('data-editable-processed', 'true')"]
        SetID["setAttribute('data-editable-id', '{slideIndex}-{type}-{path}-{index}')"]
        CreateEditable["Create EditableElement object"]
    end
    
    ScanDOM --> ExtractSrc
    ScanSVG --> ExtractSrc
    
    ExtractSrc --> FindAll
    FindAll --> ContentPath
    FindAll --> IconPath
    
    FindAll --> MatchMultiple
    MatchMultiple -->|Yes| UsePosition
    MatchMultiple -->|No| SingleMatch
    UsePosition --> SingleMatch
    
    SingleMatch --> SetProcessed
    SetProcessed --> SetID
    SetID --> CreateEditable
```

**Key Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `findAndProcessImages()` | Scans DOM for unprocessed images/SVGs | [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:169-319]() |
| `findAllDataPaths()` | Recursively searches slideData for matching URLs | [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:42-72]() |
| `findBestDataPath()` | Disambiguates multiple matches using DOM position | [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:77-121]() |
| `isMatchingUrl()` | Compares URLs with protocol/domain normalization | [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:126-164]() |

Sources: [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:42-319]()

### Click Handler Attachment

Once editable elements are identified, click handlers and visual effects are attached. The `EditableElement` object stores the necessary metadata to bridge the UI element to the underlying data model.

```typescript
// Create unique editable element identifier
const editableElement: EditableElement = {
    id: `${slideIndex}-${type}-${dataPath}-${index}`,
    type,        // 'image' | 'icon'
    src,         // Current URL
    dataPath,    // e.g., "content.images[0]"
    data,        // Object containing __image_url__, __image_prompt__, etc.
    element      // DOM element reference
};
```
Sources: [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:192-200]()

---

## ImageEditor Component

The `ImageEditor` provides three tabs for image manipulation: AI generation, file upload, and editing (focus point and object fit).

### Component Architecture

```mermaid
graph TB
    subgraph "ImageEditor Props [ImageEditor.tsx]"
        InitialImage["initialImage: string"]
        SlideIndex["slideIndex: number"]
        ImageIdx["imageIdx: number"]
        PromptContent["promptContent: string"]
        Properties["properties: any"]
        OnClose["onClose()"]
        OnImageChange["onImageChange(url, prompt)"]
        OnFocusPointClick["onFocusPointClick(properties)"]
    end
    
    subgraph "Internal State"
        PreviewImages["previewImages: string"]
        Prompt["prompt: string"]
        IsGenerating["isGenerating: boolean"]
        UploadedImageUrl["uploadedImageUrl: string"]
        PreviousImages["previousGeneratedImages[]"]
        UploadedImages["uploadedImages[]"]
        FocusPoint["focusPoint: {x, y}"]
        ObjectFit["objectFit: 'cover'|'contain'|'fill'"]
    end
    
    subgraph "UI [SheetContent]"
        Tabs["Tabs: 'generate'|'upload'|'edit'"]
        GenerateTab["AI Generate Tab"]
        UploadTab["Upload Tab"]
        EditTab["Edit Tab"]
    end
    
    InitialImage --> PreviewImages
    PromptContent --> Prompt
    Properties --> FocusPoint
    Properties --> ObjectFit
    
    PreviewImages --> Tabs
    Tabs --> GenerateTab
    Tabs --> UploadTab
    Tabs --> EditTab
    
    GenerateTab --> OnImageChange
    UploadTab --> OnImageChange
    EditTab --> OnFocusPointClick
```
Sources: [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:21-71]()

### AI Generate Tab

The AI Generate tab allows users to create new images using the configured image provider.

**Features:**
- Displays current prompt from slide data.
- Text area for custom image description.
- Generate button calls `PresentationGenerationApi.generateImage()`. [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:197-199]()
- Shows generated image preview and a grid of previously generated images. [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:96-110]()

### Upload Tab

The Upload tab supports file uploads with size validation and preview.

**Features:**
- 5MB file size limit validation. [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:220-223]()
- Image file type validation. [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:226-229]()
- Backend storage in the `APP_DATA_DIRECTORY/uploads` directory. [servers/nextjs/app/api/upload-image/route.ts:7-32]()

**Upload Implementation:**
The `POST /api/upload-image` route generates a unique filename using `crypto.randomBytes` and saves the buffer to disk. [servers/nextjs/app/api/upload-image/route.ts:35-40]()

### Edit Tab (Focus Point & Object Fit)

The Edit tab provides image manipulation controls: focus point adjustment and object fit selection.

**Focus Point Adjustment:**
Users can click anywhere on the image to set a focal point. This is applied via the `objectPosition` CSS property.

```typescript
const handleFocusPointClick = (e: React.MouseEvent) => {
    if (!isFocusPointMode || !imageRef.current) return;
    const rect = imageRef.current.getBoundingClientRect();
    const x = Math.max(0, Math.min(100, ((e.clientX - rect.left) / rect.width) * 100));
    const y = Math.max(0, Math.min(100, ((e.clientY - rect.top) / rect.height) * 100));
    setFocusPoint({ x, y });
    saveImageProperties(objectFit, { x, y });
    if (imageRef.current) {
      imageRef.current.style.objectPosition = `${x}% ${y}%`;
    }
};
```
Sources: [servers/nextjs/app/(presentation-generator)/components/ImageEditor.tsx:125-145]()

---

## IconsEditor Component

The `IconsEditor` provides icon search functionality using the `PresentationGenerationApi.searchIcons` endpoint.

**Icon Search Logic:**
1.  On component mount, it performs an initial search based on the `icon_prompt`. [servers/nextjs/app/(presentation-generator)/components/IconsEditor.tsx:37-41]()
2.  The `handleIconSearch` function fetches up to 40 icons. [servers/nextjs/app/(presentation-generator)/components/IconsEditor.tsx:46-63]()
3.  Icons are rendered in a grid; clicking one triggers `onIconChange`. [servers/nextjs/app/(presentation-generator)/components/IconsEditor.tsx:139-156]()

Sources: [servers/nextjs/app/(presentation-generator)/components/IconsEditor.tsx:1-173]()

---

## Redux State Integration

All image and icon changes are dispatched to the Redux store to maintain consistency across the application.

### State Update Actions

| Action | Purpose | Path in State |
|----------|---------|---------------|
| `updateSlideImage` | Updates image URL and prompt | `presentationData.slides[i].content...__image_url__` |
| `updateSlideIcon` | Updates icon URL and query | `presentationData.slides[i].content...__icon_url__` |
| `updateImageProperties` | Updates focus point and object fit | `presentationData.slides[i].properties[idx]` |

**Nested Value Update:**
The `updateSlideImage` reducer uses a `setNestedImageValue` helper to navigate the JSON structure of the slide content using the `dataPath` (e.g., `content.images[0]`). [servers/nextjs/store/slices/presentationGeneration.ts:228-278]()

Sources: [servers/nextjs/store/slices/presentationGeneration.ts:208-379]()

---

## Complete Edit Flow

The following sequence illustrates the interaction between the DOM, the Wrapper, and the Redux store.

```mermaid
sequenceDiagram
    participant User
    participant DOM as DOM Element [img/svg]
    participant Wrapper as EditableLayoutWrapper.tsx
    participant Editor as ImageEditor.tsx
    participant Redux as presentationGeneration.ts
    participant Slide as SlideContent Component

    User->>DOM: Click on image/icon
    DOM->>Wrapper: clickHandler (via event listener)
    Wrapper->>Wrapper: setActiveEditor(editableElement)
    Wrapper->>Editor: Render ImageEditor/IconsEditor
    
    User->>Editor: Generate/Upload/Select
    Editor->>Wrapper: onImageChange(newUrl, prompt)
    Wrapper->>Redux: dispatch(updateSlideImage({slideIndex, dataPath, imageUrl}))
    Redux->>Redux: setNestedImageValue() in state
    
    Redux-->>Slide: State change triggers re-render
    Slide->>DOM: DOM updated with new src
    DOM->>Wrapper: useEffect triggers findAndProcessImages()
    Wrapper->>DOM: Re-attach listeners to new element
```
Sources: [servers/nextjs/app/(presentation-generator)/components/EditableLayoutWrapper.tsx:383-436](), [servers/nextjs/store/slices/presentationGeneration.ts:208-280]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document explains the Redux-based state management architecture used in the Presenton editor. It covers the `presentationGeneration` Redux slice, action dispatching patterns, nested data path updates, and how editor components interact with the centralized state store. This system provides the foundation for real-time slide updates, AI-assisted editing, and the [Undo/Redo System](7.5).

---

## Redux Store Architecture

### State Shape

The `presentationGeneration` slice maintains all presentation data during editing sessions. The state structure is defined in `servers/nextjs/store/slices/presentationGeneration.ts`.

| Field | Type | Purpose |
|-------|------|---------|
| `presentation_id` | `string \| null` | Current presentation database ID [servers/nextjs/store/slices/presentationGeneration.ts:20-20]() |
| `outlines` | `{ content: string }[]` | Topic outlines for slide generation [servers/nextjs/store/slices/presentationGeneration.ts:23-23]() |
| `presentationData` | `PresentationData \| null` | Complete presentation structure with slides [servers/nextjs/store/slices/presentationGeneration.ts:25-25]() |
| `isSlidesRendered` | `boolean` | Indicates if slides have finished rendering [servers/nextjs/store/slices/presentationGeneration.ts:26-26]() |
| `isLoading` | `boolean` | General loading state [servers/nextjs/store/slices/presentationGeneration.ts:21-21]() |
| `isStreaming` | `boolean \| null` | Indicates if generation is streaming [servers/nextjs/store/slices/presentationGeneration.ts:22-22]() |
| `isLayoutLoading` | `boolean` | Layout compilation loading indicator [servers/nextjs/store/slices/presentationGeneration.ts:27-27]() |
| `error` | `string \| null` | Error message if operation fails [servers/nextjs/store/slices/presentationGeneration.ts:24-24]() |

The `PresentationData` interface [servers/nextjs/store/slices/presentationGeneration.ts:5-17]() contains the core presentation model, including `slides` which is an array of slide objects containing content, images, and icons.

**Sources:** [servers/nextjs/store/slices/presentationGeneration.ts:5-39]()

---

### presentationGeneration Slice Reducers

The Redux slice provides several categories of reducer actions to manage the presentation lifecycle and content:

#### Loading and Streaming Actions
Used to manage the UI state during asynchronous operations like AI generation or layout loading.
- `setLoading`: Controls general loading state [servers/nextjs/store/slices/presentationGeneration.ts:49-51]().
- `setStreaming`: Indicates active SSE streaming [servers/nextjs/store/slices/presentationGeneration.ts:45-47]().
- `setLayoutLoading`: Tracks layout compilation status [servers/nextjs/store/slices/presentationGeneration.ts:52-54]().

#### Slide Content Operations
These actions enable granular updates to specific elements within a slide using a path-based system.
- `updateSlideContent`: Updates text at a nested path (e.g., `content.title`) [servers/nextjs/store/slices/presentationGeneration.ts:139-193]().
- `updateSlideImage`: Updates image URL and prompt at a path [servers/nextjs/store/slices/presentationGeneration.ts:211-280]().
- `updateSlideIcon`: Updates icon URL and search query at a path [servers/nextjs/store/slices/presentationGeneration.ts:306-379]().
- `updateImageProperties`: Stores `object-fit` and `focus-point` metadata [servers/nextjs/store/slices/presentationGeneration.ts:282-303]().

#### Structural Actions
Manage the overall sequence and existence of slides.
- `addSlide`: Inserts a slide and re-indexes the array [servers/nextjs/store/slices/presentationGeneration.ts:93-113]().
- `addNewSlide`: Adds a slide after a specific index [servers/nextjs/store/slices/presentationGeneration.ts:195-208]().
- `deletePresentationSlide`: Removes a slide and updates sequential indices [servers/nextjs/store/slices/presentationGeneration.ts:114-124]().

**Sources:** [servers/nextjs/store/slices/presentationGeneration.ts:41-407]()

---

## State Update Patterns

### Text Content Updates

Text editing utilizes the `TiptapText` component, which wraps the Tiptap editor. When a user finishes editing (on blur), the updated markdown is propagated back to the Redux store.

**Update Flow: Natural Language Space to Code Entity Space**

```mermaid
graph LR
    User["User edits text"] -- "onBlur" --> TiptapText["TiptapText.tsx"]
    TiptapText -- "onContentChange(markdown)" --> TiptapTextReplacer["TiptapTextReplacer.tsx"]
    TiptapTextReplacer -- "dispatch" --> updateSlideContent["updateSlideContent (Reducer)"]
    updateSlideContent -- "calls" --> setNestedValue["setNestedValue() helper"]
    setNestedValue -- "mutates" --> presentationData["state.presentationData.slides"]
```

The `updateSlideContent` reducer [servers/nextjs/store/slices/presentationGeneration.ts:139-193]() uses `setNestedValue` [servers/nextjs/store/slices/presentationGeneration.ts:156-186]() to handle paths like `content.items[0].text`. This allows the same reducer to update a main title or a deeply nested list item description.

**Sources:** [servers/nextjs/store/slices/presentationGeneration.ts:139-193]()

---

### Image and Icon Updates

Images and icons are managed via `EditableLayoutWrapper`, which scans the rendered slide DOM for `img` and `svg` tags and associates them with data paths in the Redux store.

**Asset Update Flow: Natural Language Space to Code Entity Space**

```mermaid
graph TB
    subgraph "DOM Interaction"
        UserClick["User clicks Image/Icon"] -- "Interaction" --> EditableLayoutWrapper["EditableLayoutWrapper.tsx"]
        EditableLayoutWrapper -- "findBestDataPath()" --> DataPath["dataPath (e.g. content.hero_img)"]
    end

    subgraph "Editor Components"
        DataPath --> ImageEditor["ImageEditor.tsx"]
        DataPath --> IconsEditor["IconsEditor.tsx"]
    end

    subgraph "State Update"
        ImageEditor -- "onImageChange" --> updateSlideImage["updateSlideImage (Reducer)"]
        IconsEditor -- "onIconChange" --> updateSlideIcon["updateSlideIcon (Reducer)"]
        updateSlideImage -- "updates" --> slides["presentationData.slides[i].content"]
    end
```

The `updateSlideImage` reducer [servers/nextjs/store/slices/presentationGeneration.ts:211-280]() not only updates the `__image_url__` at the specified `dataPath` but also ensures the `slide.images` array is kept in sync for export purposes [servers/nextjs/store/slices/presentationGeneration.ts:265-278]().

**Sources:** [servers/nextjs/store/slices/presentationGeneration.ts:211-280](), [servers/nextjs/store/slices/presentationGeneration.ts:306-379]()

---

## Data Path Resolution

Data paths are the bridge between the unstructured HTML/SVG DOM and the structured JSON state in Redux.

### Finding Paths in TiptapTextReplacer
The `findDataPath` function recursively searches the `slideData` object to find which key contains the text currently visible in the DOM. This allows the editor to know exactly which part of the state to update when a specific `div` or `p` is edited.

### Finding Paths in EditableLayoutWrapper
The `findAllDataPaths` function searches for keys named `__image_url__` or `__icon_url__`. Because multiple images might have the same placeholder URL, `findBestDataPath` uses DOM position (index among other media elements) to disambiguate matches.

**Sources:** [servers/nextjs/store/slices/presentationGeneration.ts:139-193]()

---

## Auto-Save and History Integration

The state management system is tightly integrated with the persistence layer and the undo/redo history.

- **Auto-Save**: The `useAutoSave` hook watches the `presentationData` in the Redux store. When changes are detected, it debounces a call to the backend to update the presentation content.
- **History**: Every change that triggers an auto-save also dispatches `addToHistory`, pushing a deep copy of the current slides into the `undoRedo` slice.

**Sources:** [servers/nextjs/store/slices/presentationGeneration.ts:1-407]()

---

# Page: Undo/Redo System

# Undo/Redo System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

The Undo/Redo System provides users with the ability to revert and reapply changes made during presentation editing. This system captures state snapshots of the entire presentation and enables navigation through the history of modifications, including text edits, image replacements, icon changes, slide additions/deletions, and layout modifications.

This document covers the history tracking mechanism, state restoration logic, and UI integration. For information about the broader state management architecture, see [State Management](7.4). For details on individual editing operations, see [Text Editing](7.2) and [Image & Icon Editing](7.3).

---

## Architecture Overview

The Undo/Redo System is built on Redux state management with a dedicated history tracking slice (`undoRedoSlice`) that monitors changes to the presentation data. The system operates by capturing immutable snapshots of the presentation state and maintaining separate stacks for `past` and `future` states.

Title: Undo/Redo System Architecture
```mermaid
graph TB
    subgraph "User Actions"
        TextEdit["Text Edit<br/>(TiptapTextReplacer)"]
        ImageEdit["Image Edit<br/>(ImageEditor)"]
        IconEdit["Icon Edit<br/>(IconsEditor)"]
        SlideOps["Slide Operations<br/>(addSlide/deleteSlide)"]
    end
    
    subgraph "Redux Store"
        PresentationSlice["presentationGeneration<br/>Slice"]
        UndoRedoSlice["undoRedoSlice"]
        
        subgraph "Undo/Redo State Entities"
            Past["past: HistoryState[]"]
            Present["present: HistoryState"]
            Future["future: HistoryState[]"]
        end
    end
    
    subgraph "History Management Logic"
        Hook["usePresentationUndoRedo<br/>Hook"]
        AutoSave["useAutoSave<br/>Hook"]
        Capture["addToHistory<br/>Action"]
    end
    
    subgraph "UI Components"
        UndoBtn["Undo Button"]
        RedoBtn["Redo Button"]
    end
    
    TextEdit --> PresentationSlice
    ImageEdit --> PresentationSlice
    IconEdit --> PresentationSlice
    SlideOps --> PresentationSlice
    
    PresentationSlice --> AutoSave
    AutoSave -->|dispatch| Capture
    Capture --> UndoRedoSlice
    
    UndoRedoSlice --> Past
    UndoRedoSlice --> Present
    UndoRedoSlice --> Future
    
    Hook -->|dispatch undo/redo| UndoRedoSlice
    UndoRedoSlice -.->|update| PresentationSlice
    
    UndoBtn -->|onClick| Hook
    RedoBtn -->|onClick| Hook
```
Sources: `[servers/nextjs/store/slices/undoRedoSlice.ts:4-16]()`, `[servers/nextjs/app/(presentation-generator)/presentation/hooks/useAutoSave.tsx:68-84]()`, `[servers/nextjs/store/slices/presentationGeneration.ts:41-44]()`

---

## Redux State Structure

The system maintains two primary Redux slices: `presentationGeneration` (the working state) and `undoRedo` (the history state).

### presentationGeneration Slice
This slice holds the current presentation data that users are actively editing.

| State Property | Type | Description |
|----------------|------|-------------|
| `presentationData` | `PresentationData \| null` | Complete presentation object including slides, layout, metadata |
| `presentation_id` | `string \| null` | Unique identifier for the presentation |
| `isStreaming` | `boolean \| null` | Indicates if AI generation is in progress |
| `isLoading` | `boolean` | General loading state |

Sources: `[servers/nextjs/store/slices/presentationGeneration.ts:19-28]()`

### undoRedo Slice
Defined in `undoRedoSlice.ts`, this slice manages the history stacks.

| State Property | Type | Description |
|----------------|------|-------------|
| `past` | `HistoryState[]` | Array of previous presentation states (undo stack) |
| `present` | `HistoryState \| null` | The current state being tracked |
| `future` | `HistoryState[]` | Array of undone states available for redo |
| `maxHistorySize` | `number` | Limit of undo steps (default: 30) |
| `isUndoRedoInProgress` | `boolean` | Lock to prevent feedback loops during restoration |

Sources: `[servers/nextjs/store/slices/undoRedoSlice.ts:10-29]()`

---

## History Tracking Mechanism

### Snapshot Capture Strategy
Unlike standard Redux undo implementations that use middleware, Presenton utilizes the `useAutoSave` hook to bridge the gap between working state and history.

1. **Change Detection**: The `useAutoSave` hook monitors the `presentationData` selector `[servers/nextjs/app/(presentation-generator)/presentation/hooks/useAutoSave.tsx:68-69]()`.
2. **History Dispatch**: When `presentationData` changes and the system is not in a transient state (streaming/loading/layout loading), it dispatches `addToHistory` `[servers/nextjs/app/(presentation-generator)/presentation/hooks/useAutoSave.tsx:71-74]()`.
3. **Deep Copying**: The `undoRedoSlice` performs a `deepCopy` (via `JSON.parse(JSON.stringify())`) of the slides to ensure immutability `[servers/nextjs/store/slices/undoRedoSlice.ts:19-21]()`, `[servers/nextjs/store/slices/undoRedoSlice.ts:43]()`.
4. **Equality Check**: It compares the new state string against the `present` state to avoid redundant history entries `[servers/nextjs/store/slices/undoRedoSlice.ts:56-58]()`.

Sources: `[servers/nextjs/app/(presentation-generator)/presentation/hooks/useAutoSave.tsx:68-75]()`, `[servers/nextjs/store/slices/undoRedoSlice.ts:35-58]()`

### Capturable Operations
The following operations trigger a state change in `presentationGeneration` which is subsequently captured by the history system:

| Function | File | Description |
|----------|------|-------------|
| `updateSlideContent` | `presentationGeneration.ts:139` | Tiptap text edits |
| `updateSlideImage` | `presentationGeneration.ts:211` | Image swaps/generations |
| `updateSlideIcon` | `presentationGeneration.ts:305` | Icon changes |
| `addSlide` | `presentationGeneration.ts:93` | Manual slide insertion |
| `deletePresentationSlide`| `presentationGeneration.ts:114` | Slide removal |
| `updateImageProperties` | `presentationGeneration.ts:282` | Focus point/object-fit changes |

Sources: `[servers/nextjs/store/slices/presentationGeneration.ts:93-379]()`

---

## State Restoration Process

Title: State Restoration Data Flow
```mermaid
sequenceDiagram
    participant U as "User"
    participant H as "usePresentationUndoRedo Hook"
    participant UR as "undoRedoSlice"
    participant PG as "presentationGenerationSlice"
    
    U->>H: Click Undo / Ctrl+Z
    H->>UR: dispatch(undo())
    Note over UR: isUndoRedoInProgress = true
    UR->>UR: Move present to future
    UR->>UR: Pop last past to present
    H->>PG: dispatch(setPresentationData)
    Note over PG: Update presentationData
    H->>UR: dispatch(finishUndoRedo())
    Note over UR: isUndoRedoInProgress = false
```
Sources: `[servers/nextjs/store/slices/undoRedoSlice.ts:81-125]()`, `[servers/nextjs/app/(presentation-generator)/presentation/hooks/PresentationUndoRedo.ts:20-41]()`

### Component Reactivity
Restoration is seamless because components use the `useSelector` hook on `presentationData`. When `undo()` or `redo()` is called:
1. The history slice updates its internal `present` `[servers/nextjs/store/slices/undoRedoSlice.ts:97]()`.
2. The `usePresentationUndoRedo` hook dispatches `setPresentationData` to the main slice with the restored slides `[servers/nextjs/app/(presentation-generator)/presentation/hooks/PresentationUndoRedo.ts:30-36]()`.
3. Components reacting to `presentationData` re-render with the restored content.

Sources: `[servers/nextjs/app/(presentation-generator)/presentation/hooks/PresentationUndoRedo.ts:20-64]()`, `[servers/nextjs/store/slices/undoRedoSlice.ts:81-121]()`

---

## Implementation Details

### Keyboard Shortcuts
The system implements standard keyboard shortcuts via the `useKeyboardShortcut` hook `[servers/nextjs/app/(presentation-generator)/hooks/use-keyboard-shortcut.ts:10-14]()`.
- **Undo**: `Ctrl + Z` `[servers/nextjs/app/(presentation-generator)/presentation/hooks/PresentationUndoRedo.ts:67-70]()`.
- **Redo**: `Ctrl + Shift + Z` `[servers/nextjs/app/(presentation-generator)/presentation/hooks/PresentationUndoRedo.ts:101-104]()`.

Sources: `[servers/nextjs/app/(presentation-generator)/presentation/hooks/PresentationUndoRedo.ts:67-133]()`

### Locking Mechanism
To prevent the `useAutoSave` hook from capturing a "new" history entry while an undo operation is actively restoring state, the `undoRedoSlice` uses `isUndoRedoInProgress`.

```typescript
// servers/nextjs/store/slices/undoRedoSlice.ts
addToHistory: (state, action) => {
  if (state.isUndoRedoInProgress) {
    return; // Ignore updates caused by the undo/redo process itself
  }
  // ... capture logic
}
```
Sources: `[servers/nextjs/store/slices/undoRedoSlice.ts:35-40]()`

---

## History Management

### Clearing History
History is cleared explicitly when a new presentation is loaded to prevent cross-presentation history contamination.

- **Initial Load**: `usePresentationData` calls `dispatch(clearHistory())` after successfully fetching presentation data from the `DashboardApi` `[servers/nextjs/app/(presentation-generator)/presentation/hooks/usePresentationData.ts:53-58]()`.

Sources: `[servers/nextjs/app/(presentation-generator)/presentation/hooks/usePresentationData.ts:53-58]()`, `[servers/nextjs/store/slices/undoRedoSlice.ts:127-132]()`

### Memory Optimization
The system enforces a `maxHistorySize` (defaulting to 30 states) to prevent excessive memory usage in the Redux store `[servers/nextjs/store/slices/undoRedoSlice.ts:27]()`. When the `past` array exceeds this limit, the oldest state is removed.

```typescript
// servers/nextjs/store/slices/undoRedoSlice.ts
if (state.past.length > state.maxHistorySize) {
  state.past.shift();
}
```
Sources: `[servers/nextjs/store/slices/undoRedoSlice.ts:63-66]()`

---

# Page: AI-Assisted Editing

# AI-Assisted Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document covers AI-powered slide editing capabilities in Presenton, including prompt-based content modification, intelligent layout selection, and presentation update workflows. The system enables users to edit slides using natural language prompts, with LLMs generating schema-compliant updates while preserving slide structure. Additionally, it covers presentation-level editing operations for applying changes and managing versions.

The AI-assisted editing system consists of three primary components:
1. **Prompt-Based Slide Editing** - `POST /api/v1/ppt/slide/edit` endpoint and LLM-powered content generation.
2. **Layout Selection** - Intelligent re-selection of slide layouts based on edit prompts.
3. **Frontend Integration** - React components and Redux state management for real-time editing.

For information about the frontend editing UI components, see [7.1 Editor Interface](), [7.2 Text Editing](), and [7.3 Image & Icon Editing](). For underlying LLM integration architecture, see [4.1 Multi-Provider Architecture]() and [4.3 Content Generation]().

---

## System Architecture Overview

The AI-assisted editing system consists of three layers operating at different levels of the presentation hierarchy:

**Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Frontend Layer (Next.js)"
        UI["SlideContent Component"]
        Redux["presentationGeneration Slice"]
        API_Client["PresentationGenerationApi.editSlide()"]
    end
    
    subgraph "Backend API Layer (FastAPI)"
        Edit_Slide_Route["POST /api/v1/ppt/slide/edit"]
        Edit_Pres_Route["POST /api/v1/ppt/presentation/update"]
    end
    
    subgraph "LLM Processing Layer"
        Get_Layout["get_slide_layout_from_prompt()"]
        Edit_Content["get_edited_slide_content()"]
        LLM_Client["LLMClient.generate_structured()"]
    end
    
    subgraph "Database (SQLModel)"
        DB_Slides["SlideModel"]
        DB_Pres["PresentationModel"]
    end
    
    UI-->|"Prompt String"|API_Client
    API_Client-->|"Request Body"|Edit_Slide_Route
    
    Edit_Slide_Route-->Get_Layout
    Get_Layout-->LLM_Client
    Edit_Slide_Route-->Edit_Content
    Edit_Content-->LLM_Client
    
    Edit_Slide_Route-->|"Update"|DB_Slides
    Edit_Pres_Route-->|"Patch"|DB_Pres
    
    style Edit_Slide_Route fill:none,stroke-width:2px
    style Edit_Content fill:none,stroke-dasharray: 5 5
```

**Key Components:**

| Component | File/Path | Purpose |
|-----------|-----------|---------|
| `edit_slide` endpoint | [servers/fastapi/api/v1/ppt/endpoints/slide.py:105-164]() | Processes natural language edit prompts for a single slide. |
| `get_edited_slide_content()` | [servers/fastapi/utils/llm_calls/edit_slide.py:79-117]() | Generates updated slide content using structured LLM calls. |
| `get_slide_layout_from_prompt()` | [servers/fastapi/utils/llm_calls/select_slide_type_on_edit.py:39-66]() | Determines if a layout change is required based on the edit prompt. |
| `deep_update()` | [servers/fastapi/utils/dict_utils.py:39-50]() | Recursive dictionary merge for partial slide content updates. |
| `SlideContent` Component | [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:31-250]() | UI container for slide editing actions and prompt submission. |

Sources: [servers/fastapi/api/v1/ppt/endpoints/slide.py:105-164](), [servers/fastapi/utils/llm_calls/edit_slide.py:79-117](), [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:31-250](), [servers/fastapi/utils/dict_utils.py:39-50]()

---

## AI-Powered Slide Editing

### Edit Slide Endpoint Workflow

The primary AI-assisted editing endpoint processes natural language prompts to modify individual slides while maintaining schema compliance and layout consistency.

**Endpoint:** `POST /api/v1/ppt/slide/edit`

**Workflow Sequence:**

```mermaid
sequenceDiagram
    participant UI as "SlideContent.tsx"
    participant API as "PresentationGenerationApi"
    participant Route as "slide.py:edit_slide"
    participant LLM as "LLMClient"
    participant DB as "SQLModel"

    UI->>API: "editSlide(slide_id, prompt)"
    API->>Route: "POST /api/v1/ppt/slide/edit"
    Route->>DB: "get(SlideModel, id)"
    Route->>DB: "get(PresentationModel, pres_id)"
    
    rect rgb(240, 240, 240)
    Note over Route, LLM: Content Generation Phase
    Route->>LLM: "get_slide_layout_from_prompt()"
    LLM-->>Route: "Selected SlideLayoutModel"
    Route->>LLM: "get_edited_slide_content()"
    LLM-->>Route: "Updated Content Dictionary"
    end

    Route->>DB: "delete(old_slide)"
    Route->>DB: "add(new_slide)"
    Route->>DB: "commit()"
    Route-->>API: "Updated SlideModel"
    API-->>UI: "Response Data"
    UI->>UI: "dispatch(updateSlide)"
```

Sources: [servers/fastapi/api/v1/ppt/endpoints/slide.py:105-164](), [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:46-74](), [servers/nextjs/app/(presentation-generator)/services/api/presentation-generation.ts:116-139]()

### LLM Content Editing Function

The `get_edited_slide_content()` function orchestrates LLM-powered content modification with schema validation and constraint preservation.

**Schema Preparation:**
The function modifies the layout's JSON schema to prepare it for editing by removing URL fields (which are handled by asset services) and adding a required speaker note field.

```python
# servers/fastapi/utils/llm_calls/edit_slide.py:90-104
response_schema = remove_fields_from_schema(
    slide_layout.json_schema, ["__image_url__", "__icon_url__"]
)
response_schema = add_field_in_schema(
    response_schema,
    {
        "__speaker_note__": {
            "type": "string",
            "minLength": 100,
            "maxLength": 250,
            "description": "Speaker note for the slide",
        }
    },
    True,
)
```

**Key Behaviors:**
- **Preserves Image/Icon Queries**: Removes URL fields but keeps prompt/query fields unless the user explicitly asks to change them [servers/fastapi/utils/llm_calls/edit_slide.py:32-33]().
- **Speaker Note Generation**: Forces the LLM to provide updated, concise speaker notes [servers/fastapi/utils/llm_calls/edit_slide.py:35-36]().
- **Tone & Verbosity**: Respects the presentation's global tone and verbosity settings during the edit [servers/fastapi/utils/llm_calls/edit_slide.py:23-27]().

Sources: [servers/fastapi/utils/llm_calls/edit_slide.py:12-116](), [servers/fastapi/utils/schema_utils.py:9-10]()

---

## Intelligent Layout Selection

The `get_slide_layout_from_prompt()` function determines whether the edit requires a layout change (e.g., converting a text slide to a comparison slide).

**Decision Logic:**
The system compares the user prompt against the available layouts in the current `layout_group`. It is instructed not to change the layout unless "absolutely necessary" as per the user prompt [servers/fastapi/utils/llm_calls/select_slide_type_on_edit.py:23-24]().

**Example Scenarios:**

| Prompt | Current Layout | Resulting Layout | Reasoning |
|--------|----------------|------------------|-----------|
| "Fix the typo in the title" | Title Slide | Title Slide | Content change only. |
| "Add a second column for pros/cons" | One-Column | Two-Column | Prompt implies structural change. |
| "Change image to show a graph" | Image Slide | Image Slide | Same layout, different asset prompt. |

Sources: [servers/fastapi/utils/llm_calls/select_slide_type_on_edit.py:17-66]()

---

## Frontend Integration

### SlideContent Component

The `SlideContent` component serves as the primary interface for AI editing. It uses a `Popover` containing a `Textarea` for the user to enter their prompt [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:185-212]().

**Submit Handler:**
```typescript
// servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:46-74
const handleSubmit = async () => {
  if (!editPrompt.trim()) {
    toast.error("Please enter a prompt before submitting");
    return;
  }
  setIsUpdating(true);
  try {
    const response = await PresentationGenerationApi.editSlide(
      slide.id,
      editPrompt
    );
    if (response) {
      dispatch(updateSlide({ index: slide.index, slide: response }));
      toast.success("Slide updated successfully");
      setEditPrompt("");
    }
  } catch (error: any) {
    // Error handling
  } finally {
    setIsUpdating(false);
  }
};
```

### Redux State Management

The frontend maintains the presentation state in the `presentationGeneration` slice. When a slide is edited via AI, the `updateSlide` action is dispatched to update the local state without a full page refresh [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:62]().

**History Integration:**
The system integrates with the `undoRedoSlice`. Before major changes like deleting a slide, the current state is pushed to history [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:81-84]().

Sources: [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:31-250](), [servers/nextjs/app/(presentation-generator)/services/api/presentation-generation.ts:116-139](), [servers/nextjs/store/slices/presentationGeneration.ts:1-100](), [servers/nextjs/store/slices/undoRedoSlice.ts:1-50]()

---

## Data Flow: Prompt to DB

This diagram maps the data flow from the UI prompt to the database persistence layer, identifying key classes and functions.

```mermaid
graph LR
    subgraph "Frontend"
        P_UI["PresentationPage.tsx"]
        S_UI["SlideContent.tsx"]
        API["PresentationGenerationApi.ts"]
    end

    subgraph "Backend Router"
        S_Route["endpoints/slide.py:edit_slide"]
    end

    subgraph "Service Layer"
        E_Call["llm_calls/edit_slide.py:get_edited_slide_content"]
        L_Call["llm_calls/select_slide_type_on_edit.py:get_slide_layout_from_prompt"]
        LLM_S["services/llm_client.py:LLMClient"]
    end

    subgraph "Persistence"
        DB_S["models/sql/slide.py:SlideModel"]
    end

    P_UI -- renders --> S_UI
    S_UI -- prompt --> API
    API -- "POST /slide/edit" --> S_Route
    S_Route -- prompt --> L_Call
    S_Route -- prompt --> E_Call
    L_Call & E_Call -- schema --> LLM_S
    LLM_S -- JSON --> S_Route
    S_Route -- "session.add()" --> DB_S
```

Sources: [servers/fastapi/api/v1/ppt/endpoints/slide.py:105-164](), [servers/fastapi/utils/llm_calls/edit_slide.py:79-117](), [servers/nextjs/app/(presentation-generator)/presentation/components/SlideContent.tsx:46-74](), [servers/fastapi/services/llm_client.py:1-150]()

---

# Page: AI Chat Interface

# AI Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The AI Chat Interface in Presenton provides a conversational layer over the presentation editing experience. It allows users to interact with their presentations using natural language, enabling tasks such as content retrieval, structural analysis, and direct slide manipulation through a tool-calling system.

## System Architecture

The chat system follows a client-server architecture where the frontend React components communicate with a dedicated `PresentationChatService` on the backend. This service orchestrates interactions between the LLM, the presentation database, and the Mem0 memory layer.

### Data Flow Overview

The following diagram illustrates the flow of a message from the UI to the backend and the subsequent tool execution.

**Chat Interaction and Tool Execution Flow**
```mermaid
sequenceDiagram
    participant U as User (Chat.tsx)
    participant API as Chat API (/chat/message)
    participant PCS as PresentationChatService
    participant LLM as LLMProvider
    participant DB as SQLite (ChatHistoryMessageModel)
    participant MEM as Mem0 Service
    participant TOOLS as Presentation Tools

    U->>API: POST /chat/message (message, presentation_id)
    API->>PCS: stream_chat_message()
    PCS->>DB: Load conversation history
    PCS->>MEM: Retrieve long-term context
    PCS->>LLM: Request completion (with Tools definition)
    
    alt LLM returns Tool Call
        LLM-->>PCS: tool_call (e.g., getPresentationOutline)
        PCS->>TOOLS: Execute tool logic
        TOOLS-->>PCS: Tool output
        PCS->>LLM: Send tool output back
        LLM-->>PCS: Final response text
    end

    PCS-->>API: Stream SSE (chunk, status, trace)
    API-->>U: Render message in UI
    PCS->>DB: Save assistant response to ChatHistoryMessageModel
```

Sources: [servers/fastapi/server.py:46-49](), [servers/fastapi/server.py:56-56]()

## Backend Services

### PresentationChatService
The core logic resides in the `PresentationChatService`. This service is responsible for:
*   **Conversation Management**: Handling the state of the chat and ensuring messages are associated with the correct `presentation_id`.
*   **Streaming**: Utilizing Server-Sent Events (SSE) to provide real-time feedback to the user, including "trace" events that show the AI's internal reasoning or tool execution status.
*   **Tool Dispatching**: Mapping LLM tool calls to Python functions that interact with the presentation data.

### Tool-Calling System
The chat interface is "presentation-aware" through a set of tools exposed to the LLM. These tools allow the AI to "see" and "touch" the presentation:

| Tool Name | Description |
| :--- | :--- |
| `getPresentationOutline` | Retrieves the full structure and slide titles of the current presentation. |
| `searchSlides` | Performs a semantic or keyword search across slide content using the vector store. |
| `saveSlide` | Updates the content or layout of a specific slide based on AI suggestions. |
| `generateSlideAsset` | Triggers the generation of new images or icons for a slide via the chat. |

Sources: [servers/fastapi/server.py:46-49]()

## Data Models and Storage

### ChatHistoryMessageModel
Chat messages are persisted in the SQLite database using the `ChatHistoryMessageModel` (SQLModel). This allows for session persistence and historical context retrieval.

*   **`presentation_id`**: Foreign key linking the message to a specific presentation.
*   **`role`**: Indicates if the message is from the `user`, `assistant`, or `system`.
*   **`content`**: The text content of the message.
*   **`metadata`**: JSON field storing tool call results, token usage, or UI-specific flags.

Sources: [servers/fastapi/server.py:56-56]()

### Mem0 Integration
The chat system integrates with `mem0` to provide long-term memory. This allows the AI to remember user preferences across different presentations or specific facts mentioned earlier in a long conversation. The `Mem0PresentationMemoryService` handles the storage and retrieval of these memories during the chat completion process.

Sources: [servers/fastapi/server.py:46-49]()

## Frontend Implementation

### Chat.tsx Component
The `Chat.tsx` component is the primary interface located in the editor sidebar. It manages:
*   **Local State**: Tracking the current message input and the optimistic rendering of user messages.
*   **SSE Handling**: Consuming the stream from `/chat/message` and updating the UI as chunks arrive.
*   **Context Integration**: Automatically including the active `presentation_id` in all requests.

### API Endpoints
The frontend interacts with the following REST/SSE endpoints:

*   `GET /chat/conversations`: Lists previous chat sessions.
*   `GET /chat/history?presentation_id={id}`: Fetches the message history for the current presentation.
*   `POST /chat/message`: The main streaming endpoint. It accepts a JSON body and returns an `text/event-stream`.

Sources: [servers/fastapi/server.py:46-49](), [servers/nextjs/package-lock.json:1-10]()

## Code Entity Mapping

The following diagram maps the logical chat concepts to their specific implementations in the codebase.

**Entity Mapping: Chat Logic to Code**
```mermaid
graph LD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        AIReply["AI Streaming Reply"]
        Memory["User Preferences/Memory"]
    end

    subgraph "Code Entity Space"
        ChatComp["Chat.tsx (React Component)"]
        ChatRouter["/chat/message (FastAPI Route)"]
        PCS_Class["PresentationChatService (Python Service)"]
        ChatModel["ChatHistoryMessageModel (SQLModel)"]
        Mem0Service["Mem0PresentationMemoryService (Python)"]
    end

    UserMsg --> ChatComp
    ChatComp -- "POST request" --> ChatRouter
    ChatRouter --> PCS_Class
    PCS_Class -- "Persists to" --> ChatModel
    PCS_Class -- "Queries" --> Mem0Service
    Mem0Service --> Memory
    PCS_Class -- "Yields SSE" --> ChatComp
    ChatComp --> AIReply
```

Sources: [servers/fastapi/server.py:46-49](), [servers/fastapi/server.py:56-56]()

---

# Page: Export & Conversion

# Export & Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



This page documents the presentation export and format conversion system in Presenton. It covers the complete pipeline for converting rendered slide presentations from their in-browser representation to downloadable files in PPTX and PDF formats.

**Scope:** This page focuses on the export workflow, DOM scraping, data model conversion, and file generation. For information about the initial presentation generation and content creation, see [Presentation Generation](#5). For details about slide rendering in the editor, see [Slide Rendering](#6.6).

---

## Overview

Presenton's export system transforms React-rendered presentations into standard office formats through a multi-stage pipeline:

1.  **Save-before-export**: Presentation data is persisted to the database via the frontend state.
2.  **DOM scraping**: Puppeteer extracts visual attributes from rendered HTML in a headless browser.
3.  **Model conversion**: HTML element attributes are converted to structured PPTX data models.
4.  **File generation**: Python (`python-pptx`) or Node.js (Puppeteer PDF) creates the final file.
5.  **Download delivery**: The file path is returned for user download.

The system maintains type safety across the TypeScript/Python boundary through mirrored data models and supports complex visual properties including shadows, borders, image clipping, and rich text formatting.

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68](), [servers/fastapi/services/pptx_presentation_creator.py:55-65]()

---

## Export Architecture

The export architecture follows a save-before-export pattern to ensure data consistency. Both export formats share the initial save step but diverge in their rendering approach: PPTX uses DOM scraping and model conversion, while PDF uses direct Puppeteer rendering.

### System Workflow Diagram

```mermaid
flowchart TB
    User["User clicks Export button"]
    
    subgraph "Frontend (Next.js)"
        Header["Header Component<br/>handleExportPptx / handleExportPdf"]
        SaveData["PresentationGenerationApi<br/>updatePresentationContent()"]
        GetModel["GET /api/presentation_to_pptx_model"]
        ExportPDF["POST /api/export-as-pdf"]
    end
    
    subgraph "Puppeteer Scraping (Node.js)"
        PuppeteerLaunch["puppeteer.launch()"]
        PageLoad["page.goto('/pdf-maker?id=...')"]
        ScrapeAttrs["getSlidesAttributes()"]
        Screenshot["screenshotElement()"]
    end
    
    subgraph "Model Conversion"
        ConvertFunc["convertElementAttributesToPptxSlides()"]
        ElementToPptx["convertElementToPptxShape()"]
        PptxModel["PptxPresentationModel (JSON)"]
    end
    
    subgraph "Backend Export (FastAPI)"
        PPTXEndpoint["POST /api/v1/ppt/presentation/export/pptx"]
        PptxCreator["PptxPresentationCreator"]
        PythonPptx["python-pptx library"]
        PDFEndpoint["Puppeteer PDF generation"]
    end
    
    subgraph "File Storage"
        AppData["APP_DATA_DIRECTORY/exports/"]
        Download["File download to user"]
    end
    
    User --> Header
    Header --> SaveData
    SaveData --> GetModel
    SaveData --> ExportPDF
    
    GetModel --> PuppeteerLaunch
    PuppeteerLaunch --> PageLoad
    PageLoad --> ScrapeAttrs
    ScrapeAttrs --> Screenshot
    Screenshot --> ConvertFunc
    
    ConvertFunc --> ElementToPptx
    ElementToPptx --> PptxModel
    
    PptxModel --> PPTXEndpoint
    PPTXEndpoint --> PptxCreator
    PptxCreator --> PythonPptx
    PythonPptx --> AppData
    
    ExportPDF --> PDFEndpoint
    PDFEndpoint --> AppData
    
    AppData --> Download
```

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-56](), [servers/nextjs/app/api/export-as-pdf/route.ts:8-103]()

---

## PPTX Export Pipeline

For details, see [PPTX Export](#8.2).

### DOM Scraping & Attribute Extraction
The PPTX export begins by launching a headless Chromium instance via Puppeteer. The route handler `GET /api/presentation_to_pptx_model` navigates to a specialized rendering page (`/pdf-maker`) and extracts computed styles for every slide element.

- **Viewport**: Fixed at 1280x720 to match standard 16:9 presentation dimensions [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:98-98]().
- **Post-Processing**: Elements like SVGs are converted to PNGs using the `sharp` library to ensure compatibility with PowerPoint [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:216-234]().
- **Recursive Extraction**: The system traverses the DOM to capture `font`, `position`, `background`, and `shadow` attributes [servers/nextjs/types/element_attibutes.ts:3-76]().

### Model Conversion
The `convertElementAttributesToPptxSlides` function transforms the raw DOM attributes into a structured `PptxPresentationModel`.

- **Shape Mapping**: Logic in `convertElementToPptxShape` determines if an element should be a `PptxTextBoxModel`, `PptxAutoShapeBoxModel`, or `PptxPictureBoxModel` based on tags and CSS classes [servers/nextjs/utils/pptx_models_utils.ts:79-104]().
- **Coordinate Normalization**: All positions are rounded and converted to relative offsets from the slide root [servers/nextjs/utils/pptx_models_utils.ts:107-112]().

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68](), [servers/nextjs/utils/pptx_models_utils.ts:55-77]()

---

## PDF Export Pipeline

For details, see [PDF Export](#8.3).

PDF export is handled by a dedicated Next.js API route `POST /api/export-as-pdf`. Unlike PPTX, it does not decompose the presentation into a data model but prints the rendered DOM directly.

- **Wait Logic**: The route uses `page.waitForFunction` to ensure that at least 99% of visual elements are fully loaded and visible before printing [servers/nextjs/app/api/export-as-pdf/route.ts:45-67]().
- **Puppeteer Print**: It utilizes `page.pdf()` with `printBackground: true` and 0 margins to capture the full slide layout [servers/nextjs/app/api/export-as-pdf/route.ts:74-79]().
- **Storage**: Files are saved to the `exports` subdirectory within the path defined by `APP_DATA_DIRECTORY` [servers/nextjs/app/api/export-as-pdf/route.ts:91-95]().

**Sources:** [servers/nextjs/app/api/export-as-pdf/route.ts:8-103]()

---

## PPTX Data Models

For details, see [PPTX Data Models](#8.4).

The system uses a strict hierarchy of models to describe presentation content. These are mirrored between TypeScript (`types/pptx_models.ts`) and Python (`models/pptx_models.py`).

| Model Class | Purpose |
| :--- | :--- |
| `PptxPresentationModel` | Root container for all slides [servers/fastapi/models/pptx_models.py:168-172](). |
| `PptxSlideModel` | Contains slide-level background and a list of shapes [servers/fastapi/models/pptx_models.py:157-166](). |
| `PptxTextBoxModel` | Represents text containers with wrapping and alignment [servers/fastapi/models/pptx_models.py:113-120](). |
| `PptxAutoShapeBoxModel` | Represents rectangles, circles, and rounded boxes [servers/fastapi/models/pptx_models.py:122-133](). |
| `PptxPictureBoxModel` | Represents images with clipping and fit settings [servers/fastapi/models/pptx_models.py:135-146](). |

**Sources:** [servers/nextjs/types/pptx_models.ts:283-325](), [servers/fastapi/models/pptx_models.py:10-172]()

---

## Image Processing

For details, see [Image Processing](#8.5).

The Python backend performs advanced image manipulation using the `Pillow` (PIL) library before inserting them into the PPTX file. This ensures that CSS properties like `object-fit: cover` are accurately reflected in the final document.

- **Fitting & Clipping**: `fit_image` and `clip_image` handle aspect ratio adjustments [servers/fastapi/utils/image_utils.py:8-46]().
- **Visual Effects**: `round_image_corners` applies masks for rounded borders, and `set_image_opacity` modifies the alpha channel [servers/fastapi/utils/image_utils.py:49-116](), [servers/fastapi/utils/image_utils.py:175-194]().
- **Inversion**: `invert_image` is used for specific filters [servers/fastapi/utils/image_utils.py:119-138]().

**Sources:** [servers/fastapi/services/pptx_presentation_creator.py:42-49](), [servers/fastapi/utils/image_utils.py:1-259]()

---

## Element Attribute Extraction

For details, see [Element Attribute Extraction](#8.6).

The extraction logic in `servers/nextjs/app/api/presentation_to_pptx_model/route.ts` bridges the gap between the browser's rendered state and the structured data models.

### Attribute Mapping

```mermaid
graph LR
    subgraph "Browser DOM (HTML/CSS)"
        CSS_BG["backgroundColor"]
        CSS_FONT["fontFamily / fontSize"]
        CSS_RECT["getBoundingClientRect()"]
        CSS_RAD["borderRadius"]
    end

    subgraph "PPTX Model Entities"
        M_FILL["PptxFillModel"]
        M_FONT["PptxFontModel"]
        M_POS["PptxPositionModel"]
        M_SHAPE["PptxAutoShapeBoxModel"]
    end

    CSS_BG --> M_FILL
    CSS_FONT --> M_FONT
    CSS_RECT --> M_POS
    CSS_RAD --> M_SHAPE
```

- **Rich Text**: `InlineHTMLToRunsParser` parses inline HTML (like `<strong>` or `<em>`) into `PptxTextRunModel` objects to preserve formatting within PowerPoint text frames [servers/fastapi/services/html_to_text_runs_service.py:7-33]().
- **Compatibility**: The `PptxPresentationCreator` includes a `fix_keynote_compatibility` method that patches the resulting XML to ensure files open correctly in stricter parsers like Apple Keynote [servers/fastapi/services/pptx_presentation_creator.py:74-160]().

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:128-145](), [servers/fastapi/services/pptx_presentation_creator.py:74-160](), [servers/fastapi/services/html_to_text_runs_service.py:7-33]()

---

# Page: Export Architecture

# Export Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes Presenton's export system, which converts presentations from their editable web format into downloadable PPTX and PDF files. The export architecture encompasses two distinct pipelines: a sophisticated PPTX generation system that extracts DOM elements and recreates them using `python-pptx`, and a Puppeteer-based PDF rendering system.

For information about the presentation generation workflow that precedes export, see [Presentation Generation](#5). For details on template and layout rendering that produces the exportable content, see [Template System](#6).

---

## Export Workflow Overview

The export process is initiated from the frontend editor. Both PPTX and PDF exports follow a **save-before-export pattern** to ensure the exported file reflects the current editor state.

**Diagram: Export Workflow with Code Entities**

```mermaid
flowchart TB
    UserClick["User clicks Export button"]
    HandleExport["Header.handleExportPptx() or<br/>Header.handleExportPdf()"]
    SaveState["PATCH /api/v1/ppt/presentation/update"]
    
    UserClick --> HandleExport
    HandleExport --> SaveState
    
    SaveState --> PptxBranch{{"Export Format"}}
    SaveState --> PdfBranch{{"Export Format"}}
    
    subgraph PptxPipeline["PPTX Generation Pipeline"]
        GetPptxModel["GET /api/presentation_to_pptx_model?id=X<br/>servers/nextjs/app/api/presentation_to_pptx_model/route.ts"]
        Puppeteer1["puppeteer.launch() + page.goto('/pdf-maker?id=X')<br/>getSlidesAttributes()"]
        ConvertModel["convertElementAttributesToPptxSlides()<br/>servers/nextjs/utils/pptx_models_utils.ts"]
        ExportPptx["POST /api/v1/ppt/presentation/export/pptx"]
        PptxCreator["PptxPresentationCreator<br/>servers/fastapi/services/pptx_presentation_creator.py"]
        SavePptx["pptx.save(path)<br/>python-pptx library"]
        
        PptxBranch --> GetPptxModel
        GetPptxModel --> Puppeteer1
        Puppeteer1 --> ConvertModel
        ConvertModel --> ExportPptx
        ExportPptx --> PptxCreator
        PptxCreator --> SavePptx
    end
    
    subgraph PdfPipeline["PDF Rendering Pipeline"]
        PdfRoute["POST /api/export-as-pdf<br/>servers/nextjs/app/api/export-as-pdf/route.ts"]
        Puppeteer2["puppeteer.launch() + page.goto('/pdf-maker?id=X')<br/>waitForFunction(element visibility)"]
        PdfGenerate["page.pdf({width: 1280, height: 720})<br/>Chromium PDF engine"]
        SavePdf["fs.promises.writeFile(destinationPath, pdfBuffer)"]
        
        PdfBranch --> PdfRoute
        PdfRoute --> Puppeteer2
        Puppeteer2 --> PdfGenerate
        PdfGenerate --> SavePdf
    end
```

**Key architectural pattern: Save-before-export**

The system ensures that any unsaved changes in the Redux state are persisted to the database before the export logic (which runs on the server) retrieves the presentation data.

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68](), [servers/nextjs/app/api/export-as-pdf/route.ts:8-103]()

---

## PPTX Export Strategy

The PPTX export pipeline uses a three-stage process: DOM extraction, model conversion, and file generation.

### Stage 1: DOM Element Extraction

The `presentation_to_pptx_model` API route launches Puppeteer to scrape the rendered DOM and extract element attributes.

**Diagram: DOM Extraction Process**

```mermaid
flowchart TB
    Request["GET /api/presentation_to_pptx_model?id=X"]
    GetID["getPresentationId(request)"]
    GetBrowser["getBrowserAndPage(id)"]
    Launch["puppeteer.launch({executablePath, args})"]
    Navigate["page.goto('http://localhost/pdf-maker?id=id')"]
    GetSlides["getSlidesAndSpeakerNotes(page)"]
    ExtractLoop["getSlidesAttributes(slides, screenshotsDir)"]
    PostProcess["postProcessSlidesAttributes()"]
    CheckScreenshot{"element.should_screenshot?"}
    Screenshot["screenshotElement(element, screenshotsDir)<br/>convertSvgToPng() using Sharp"]
    Convert["convertElementAttributesToPptxSlides(slides_attributes)"]
    Response["NextResponse.json(presentation_pptx_model)"]
    
    Request --> GetID
    GetID --> GetBrowser
    GetBrowser --> Launch
    Launch --> Navigate
    Navigate --> GetSlides
    GetSlides --> ExtractLoop
    ExtractLoop --> PostProcess
    PostProcess --> CheckScreenshot
    CheckScreenshot -->|Yes| Screenshot
    CheckScreenshot -->|No| Convert
    Screenshot --> Convert
    Convert --> Response
```

**Element attribute extraction** handles various visual properties to ensure the PPTX matches the web view:

| Attribute | Logic |
|-----------|-------|
| **Position** | Calculated as absolute coordinates in pixels [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:17-22]() |
| **Screenshots** | `screenshotElement` hides other elements via opacity manipulation before capture [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:164-195]() |
| **SVG Support** | `convertSvgToPng` uses `sharp` to render SVGs into PNG buffers for PPTX compatibility [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:216-235]() |

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-145](), [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:147-214](), [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:216-235]()

### Stage 2: Model Conversion

The `convertElementAttributesToPptxSlides()` function transforms browser-extracted `ElementAttributes` into PPTX-compatible data structures defined in `PptxPresentationModel`.

**Key model conversions** in `utils/pptx_models_utils.ts`:

| Conversion | Logic |
|-----------|----------|
| **Type Mapping** | `convertElementToPptxShape` classifies elements as `textbox`, `autoshape`, `connector`, or `picture` based on tag and attributes [servers/nextjs/utils/pptx_models_utils.ts:79-104]() |
| **Line height** | `convertLineHeightToRelative()` calculates `(lineHeight / fontSize) - 0.3` [servers/nextjs/utils/pptx_models_utils.ts:40-53]() |
| **Alignment** | `convertTextAlignToPptxAlignment()` maps CSS text-align to `PptxAlignment` enums [servers/nextjs/utils/pptx_models_utils.ts:23-38]() |
| **Border Radius** | Mapped to `PptxShapeType.ROUNDED_RECTANGLE` if any corner radius > 0 [servers/nextjs/utils/pptx_models_utils.ts:185-192]() |

**Sources:** [servers/nextjs/utils/pptx_models_utils.ts:55-206](), [servers/nextjs/types/pptx_models.ts:12-21](), [servers/nextjs/types/element_attibutes.ts:3-76]()

### Stage 3: PPTX File Generation

The `PptxPresentationCreator` class in the FastAPI backend uses the `python-pptx` library to construct the final file.

**Diagram: PptxPresentationCreator Implementation**

```mermaid
flowchart TB
    Init["PptxPresentationCreator.__init__(ppt_model, temp_dir)"]
    CreatePpt["create_ppt() async"]
    SlideLoop["For each PptxSlideModel"]
    AddSlide["self._ppt.slides.add_slide(BLANK_SLIDE_LAYOUT)"]
    ShapeLoop["For each shape in slide"]
    ShapeSwitch{"shape_type?"}
    
    AddText["add_textbox(slide, shape_model)"]
    AddAuto["add_autoshape(slide, shape_model)"]
    AddPic["add_picture(slide, shape_model)"]
    AddConn["add_connector(slide, shape_model)"]
    
    Init --> CreatePpt
    CreatePpt --> SlideLoop
    SlideLoop --> AddSlide
    AddSlide --> ShapeLoop
    ShapeLoop --> ShapeSwitch
    ShapeSwitch -->|textbox| AddText
    ShapeSwitch -->|autoshape| AddAuto
    ShapeSwitch -->|picture| AddPic
    ShapeSwitch -->|connector| AddConn
    
    AddPic --> ImageProc["round_image_corners()<br/>fit_image()<br/>set_image_opacity()"]
    ImageProc --> NextShape["Next Shape"]
    AddText --> NextShape
    AddAuto --> NextShape
    AddConn --> NextShape
    NextShape --> ShapeLoop
```

**Key Features:**
- **Image Processing**: Before insertion, images are processed using `PIL` for rounding, opacity, and fitting [servers/fastapi/services/pptx_presentation_creator.py:42-49]().
- **Compatibility**: `fix_keynote_compatibility` patches the generated XML to ensure files open correctly in Apple Keynote [servers/fastapi/services/pptx_presentation_creator.py:74-120]().
- **HTML Parsing**: `parse_html_text_to_text_runs` converts inline HTML (like `<strong>`) into formatted PPTX text runs [servers/fastapi/services/html_to_text_runs_service.py:55-63]().

**Sources:** [servers/fastapi/services/pptx_presentation_creator.py:55-120](), [servers/fastapi/utils/image_utils.py:8-194](), [servers/fastapi/services/html_to_text_runs_service.py:7-53]()

---

## PDF Export Strategy

The PDF export route uses Puppeteer's built-in PDF rendering. It renders the presentation directly to PDF using Chromium's print engine.

**Implementation Details:**
- **Wait Logic**: Uses a custom `waitForFunction` to ensure at least 99% of DOM elements are visible and loaded before capturing [servers/nextjs/app/api/export-as-pdf/route.ts:45-67]().
- **Output Settings**: Fixed dimensions of 1280x720px with `printBackground: true` [servers/nextjs/app/api/export-as-pdf/route.ts:74-79]().
- **Storage**: Files are saved to the `exports` directory within the app data path defined by `APP_DATA_DIRECTORY` [servers/nextjs/app/api/export-as-pdf/route.ts:84-97]().

**Sources:** [servers/nextjs/app/api/export-as-pdf/route.ts:8-103]()

---

## Data Models

The export system relies on a strictly typed bridge between the TypeScript frontend and Python backend.

### PptxPresentationModel
This model defines the entire presentation structure for the PPTX generator.

| Class/Interface | Responsibility |
|-----------------|----------------|
| `PptxPresentationModel` | Root container for slides [servers/fastapi/models/pptx_models.py:168-172]() |
| `PptxSlideModel` | Contains background and list of shapes [servers/fastapi/models/pptx_models.py:157-166]() |
| `PptxShapeModel` | Base class for all slide elements [servers/fastapi/models/pptx_models.py:109-110]() |
| `PptxPositionModel` | Stores coordinates and dimensions in pixels [servers/fastapi/models/pptx_models.py:32-51]() |

### Shape Types
- **TextBox**: `PptxTextBoxModel` for text-only elements [servers/fastapi/models/pptx_models.py:113-119]().
- **AutoShape**: `PptxAutoShapeBoxModel` for shapes with borders, fills, and shadows [servers/fastapi/models/pptx_models.py:122-133]().
- **Picture**: `PptxPictureBoxModel` for images, including clipping and fit settings [servers/fastapi/models/pptx_models.py:136-146]().
- **Connector**: `PptxConnectorModel` for lines and dividers [servers/fastapi/models/pptx_models.py:148-155]().

**Sources:** [servers/fastapi/models/pptx_models.py:10-172](), [servers/nextjs/types/pptx_models.ts:222-315]()

---

## Image Processing Pipeline

The system performs complex image manipulation to replicate CSS effects in PowerPoint.

**Supported Operations:**
1. **Clipping**: `clip_image` crops images based on focus percentages [servers/fastapi/utils/image_utils.py:8-46]().
2. **Rounding**: `round_image_corners` applies corner radii using alpha masking [servers/fastapi/utils/image_utils.py:49-116]().
3. **Opacity**: `set_image_opacity` modifies the alpha channel [servers/fastapi/utils/image_utils.py:175-194]().
4. **Object Fit**: `fit_image` implements `contain`, `cover`, and `fill` logic [servers/fastapi/utils/image_utils.py:197-219]().
5. **Filters**: `invert_image` provides basic color inversion [servers/fastapi/utils/image_utils.py:119-138]().

**Sources:** [servers/fastapi/utils/image_utils.py:1-219](), [servers/fastapi/services/pptx_presentation_creator.py:42-49]()

---

# Page: PPTX Export

# PPTX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/resources/export/index.cjs](electron/resources/export/index.cjs)
- [electron/resources/export/index.js](electron/resources/export/index.js)
- [electron/resources/export/py/convert-linux-x64](electron/resources/export/py/convert-linux-x64)

</details>



The PPTX Export system converts AI-generated presentations from their HTML/CSS rendered form into Microsoft PowerPoint (`.pptx`) files. This process involves browser automation, element attribute extraction, model conversion, and PowerPoint file generation using the `python-pptx` library.

For PDF export functionality, see [PDF Export](8.3). For general presentation export concepts, see [Export Architecture](8.1).

## Architecture Overview

The PPTX export process follows a multi-stage pipeline that transforms rendered HTML presentations into structured PowerPoint files.

Title: PPTX Export Pipeline
```mermaid
graph TD
    "BrowserRendering"["Browser Rendering"] --> "PuppeteerScraping"["Puppeteer Scraping"]
    "PuppeteerScraping" --> "ElementExtraction"["Element Attribute Extraction (GET /api/presentation_to_pptx_model)"]
    "ElementExtraction" --> "ModelConversion"["convertElementAttributesToPptxSlides()"]
    "ModelConversion" --> "AssetProcessing"["image_utils.py / sharp"]
    "AssetProcessing" --> "PptxGeneration"["PptxPresentationCreator (FastAPI)"]
    "PptxGeneration" --> "FileOutput"["PPTX File Output"]
    
    subgraph "Next.js Frontend"
        "APIRoute"["app/api/presentation_to_pptx_model/route.ts"]
        "UtilsConversion"["utils/pptx_models_utils.ts"]
    end
    
    subgraph "FastAPI Backend"
        "PptxCreator"["services/pptx_presentation_creator.py"]
        "ImageUtils"["utils/image_utils.py"]
        "HTMLParser"["services/html_to_text_runs_service.py"]
    end
    
    "APIRoute" --> "ElementExtraction"
    "UtilsConversion" --> "ModelConversion"
    "PptxCreator" --> "PptxGeneration"
    "ImageUtils" --> "AssetProcessing"
    "HTMLParser" --> "PptxGeneration"
```
Sources: [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68](), [servers/fastapi/services/pptx_presentation_creator.py:55-65](), [servers/nextjs/utils/pptx_models_utils.ts:55-77]()

## Element Extraction Process

The system uses Puppeteer to navigate to a presentation's `pdf-maker` page and extracts detailed styling and positioning information from each rendered element.

### Browser Automation Flow

Title: Puppeteer Scraping Workflow
```mermaid
graph TD
    "PuppeteerLaunch"["puppeteer.launch()"] --> "PageNavigation"["page.goto('/pdf-maker?id=...')"]
    "PageNavigation" --> "GetSlides"["getSlidesAndSpeakerNotes(page)"]
    "GetSlides" --> "GetAttributes"["getSlidesAttributes(slides, screenshotsDir)"]
    
    subgraph "DOM Scraping (route.ts)"
        "ComputedStyles"["window.getComputedStyle(el)"]
        "BoundingRect"["el.getBoundingClientRect()"]
        "FontParsing"["parseFont(style)"]
        "ShadowParsing"["parseShadow(style)"]
    end
    
    "GetAttributes" --> "ComputedStyles"
    "GetAttributes" --> "BoundingRect"
    "ComputedStyles" --> "FontParsing"
    "ComputedStyles" --> "ShadowParsing"
```
Sources: [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:78-106](), [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:41-42]()

### Element Attribute Extraction

The extraction logic recursively processes DOM elements to populate the `ElementAttributes` interface:

| Attribute Category | Properties Extracted | Source Interface |
|-------------------|---------------------|-----------------|
| Position | `left`, `top`, `width`, `height` | `ElementAttributes["position"]` |
| Background | `color`, `opacity` | `ElementAttributes["background"]` |
| Border | `color`, `width`, `opacity` | `ElementAttributes["border"]` |
| Shadow | `offset`, `radius`, `color`, `angle` | `ElementAttributes["shadow"]` |
| Font | `name`, `size`, `weight`, `color`, `italic` | `ElementAttributes["font"]` |
| Spacing | `margin`, `padding` | `ElementAttributes["margin"]` |

Sources: [servers/nextjs/types/element_attibutes.ts:3-76](), [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68]()

## Model Conversion System

The conversion process transforms `ElementAttributes` into structured PPTX models defined in both TypeScript and Python.

### Conversion Pipeline

Title: Code Entity Space - Attribute to Shape Conversion
```mermaid
graph LR
    "ElementAttributes"["ElementAttributes (TS)"] --> "ShapeDetection"["convertElementToPptxShape()"]
    
    subgraph "Shape Type Logic"
        "ImageCheck"["img tag / imageSrc?"]
        "TextCheck"["innerText present?"]
        "HRCheck"["hr tag?"]
        "AutoShapeCheck"["background + borderRadius?"]
    end
    
    subgraph "PPTX Entities"
        "PictureBox"["PptxPictureBoxModel"]
        "TextBox"["PptxTextBoxModel"]
        "AutoShape"["PptxAutoShapeBoxModel"]
        "Connector"["PptxConnectorModel"]
    end
    
    "ShapeDetection" --> "ImageCheck"
    "ShapeDetection" --> "TextCheck"
    "ShapeDetection" --> "HRCheck"
    "ShapeDetection" --> "AutoShapeCheck"
    
    "ImageCheck" -->|Yes| "PictureBox"
    "TextCheck" -->|Yes + Background| "AutoShape"
    "TextCheck" -->|Yes| "TextBox"
    "HRCheck" -->|Yes| "Connector"
    "AutoShapeCheck" -->|Yes| "AutoShape"
```
Sources: [servers/nextjs/utils/pptx_models_utils.ts:79-104](), [servers/nextjs/utils/pptx_models_utils.ts:106-256]()

### PPTX Model Structure

The system uses mirrored models to ensure data consistency across the stack:

- **TypeScript Models**: Used for initial conversion in the Next.js API route. [servers/nextjs/types/pptx_models.ts:283-337]()
- **Python Models**: Used by the FastAPI backend for final file generation. [servers/fastapi/models/pptx_models.py:109-172]()

## PowerPoint Generation Process

The `PptxPresentationCreator` class in the FastAPI backend handles the actual PowerPoint file creation using the `python-pptx` library.

### Creation Workflow

Title: PptxPresentationCreator Logic
```mermaid
graph TD
    "InitPresentation"["PptxPresentationCreator.__init__"] --> "SetDimensions"["slide_width = Pt(1280), slide_height = Pt(720)"]
    "SetDimensions" --> "ProcessSlides"["Iterate slides in PptxPresentationModel"]
    
    subgraph "Slide Rendering"
        "AddSlide"["ppt.slides.add_slide(BLANK_SLIDE_LAYOUT)"]
        "SetBackground"["apply_fill_to_shape(slide.background)"]
        "AddShapes"["Add shapes by shape_type"]
    end
    
    subgraph "python-pptx Entities"
        "AddPicture"["slide.shapes.add_picture()"]
        "AddTextbox"["slide.shapes.add_textbox()"]
        "AddAutoshape"["slide.shapes.add_shape()"]
        "AddConnector"["slide.shapes.add_connector()"]
    end
    
    "ProcessSlides" --> "AddSlide"
    "AddSlide" --> "SetBackground"
    "SetBackground" --> "AddShapes"
    "AddShapes" --> "AddPicture"
    "AddShapes" --> "AddTextbox"
    "AddShapes" --> "AddAutoshape"
    "AddShapes" --> "AddConnector"
```
Sources: [servers/fastapi/services/pptx_presentation_creator.py:55-65](), [servers/fastapi/models/pptx_models.py:157-165]()

### Text Processing and Formatting

Rich text formatting is handled through HTML-to-text-runs conversion using `InlineHTMLToRunsParser`.

- **Bold**: Maps `<strong>` or `<b>` to `font_weight: 700`. [servers/fastapi/services/html_to_text_runs_service.py:16-23]()
- **Italic**: Maps `<em>` or `<i>` to `italic: True`. [servers/fastapi/services/html_to_text_runs_service.py:17-25]()
- **Underline**: Maps `<u>` to `underline: True`. [servers/fastapi/services/html_to_text_runs_service.py:18-27]()
- **Code**: Maps `<code>` to `font_name: "Courier New"`. [servers/fastapi/services/html_to_text_runs_service.py:20-31]()

## Asset Processing and Image Handling

The system provides comprehensive image processing capabilities, including format conversion and visual effects.

### Screenshot Handling

For complex elements (SVG, Canvas) or elements flagged with `should_screenshot`, the system uses Puppeteer's screenshot capability.

- **SVG Conversion**: Uses `sharp` to convert SVG HTML directly to PNG buffers. [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:216-234]()
- **Element Isolation**: The `screenshotElement` function hides all other DOM elements except the target and its ancestors to ensure a clean capture. [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:168-188]()

### Image Manipulation

The FastAPI backend uses `PIL` (Pillow) for post-processing:

| Function | Purpose | Source |
|----------|---------|--------|
| `clip_image` | Resizes and crops images based on aspect ratio and focus points. | [servers/fastapi/utils/image_utils.py:8-46]() |
| `round_image_corners` | Applies transparency masks for rounded corners. | [servers/fastapi/utils/image_utils.py:49-116]() |
| `set_image_opacity` | Adjusts the alpha channel of the image. | [servers/fastapi/utils/image_utils.py:175-194]() |
| `invert_image` | Inverts RGB values for specific visual effects. | [servers/fastapi/utils/image_utils.py:119-138]() |

## Desktop App Integration

In the Electron environment, PPTX export is facilitated through specialized resource scripts.

### Electron Export Resources
The desktop application utilizes bundled scripts and binaries for export operations:
- `index.cjs` / `index.js`: Orchestrates the export logic within the Electron renderer/main process boundary. [electron/resources/export/index.cjs:1-10](), [electron/resources/export/index.js:1-10]()
- `convert-linux-x64`: A platform-specific binary used for conversion tasks on Linux environments. [electron/resources/export/py/convert-linux-x64:1-7]()

## Keynote Compatibility

The system includes a `fix_keynote_compatibility` method that patches the resulting `.pptx` XML. This ensures that the generated files open correctly in stricter parsers like Apple Keynote by ensuring necessary XML elements like `grpSpPr` and `xfrm` (Group Shape Properties and Transform) are present in the slide XML.

Sources: [servers/fastapi/services/pptx_presentation_creator.py:74-180]()

---

# Page: PDF Export

# PDF Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

The PDF export system in Presenton converts browser-rendered presentations into high-fidelity PDF documents. This process utilizes **Puppeteer** to launch a headless Chromium instance, navigate to a specialized rendering route (`/pdf-maker`), and capture the visual output. The system is designed to work in both standard Docker-based web deployments and the Electron desktop application, ensuring visual parity by using the same React component tree for both editing and export.

---

## Export Architecture

The PDF export follows a "render-what-you-see" approach. The backend triggers a Puppeteer instance that acts as a virtual client, rendering the presentation slides in a controlled environment before printing them to a PDF buffer.

### High-Level Component Flow

```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        UI["Header.tsx<br/>handleExportPdf()"]
        Store["Redux Store<br/>presentationGeneration"]
    end

    subgraph "Export Service (Server API)"
        Route["route.ts<br/>POST /api/export-as-pdf"]
        Pup["Puppeteer<br/>Headless Chromium"]
    end

    subgraph "Rendering Page"
        Maker["PdfMakerPage.tsx<br/>/pdf-maker?id=..."]
        V1Render["V1ContentRender.tsx"]
    end

    UI -->|1. Save State| Store
    UI -->|2. Trigger| Route
    Route -->|3. Launch| Pup
    Pup -->|4. Navigate| Maker
    Maker -->|5. Render Slides| V1Render
    Pup -->|6. Capture PDF| FinalPDF["Generated PDF"]
    FinalPDF -->|7. Save to Disk| Storage["APP_DATA_DIRECTORY/exports/"]
```

**Sources:** [servers/nextjs/app/api/export-as-pdf/route.ts:8-31](), [servers/nextjs/app/api/export-as-pdf/route.ts:91-97]()

---

## Implementation Details

### 1. Puppeteer Orchestration
The Next.js API route `POST /api/export-as-pdf` initializes the Puppeteer browser with specific security and performance flags. In CI environments, the `PUPPETEER_EXECUTABLE_PATH` is explicitly set to the system's Chromium binary [/.github/workflows/test-all.yml:55-55]().

| Parameter | Value / Purpose |
| :--- | :--- |
| `executablePath` | Derived from `process.env.PUPPETEER_EXECUTABLE_PATH` [servers/nextjs/app/api/export-as-pdf/route.ts:17](). |
| `headless` | `true` for background execution [servers/nextjs/app/api/export-as-pdf/route.ts:18](). |
| `args` | Includes `--no-sandbox`, `--disable-gpu`, and `--disable-web-security` to allow cross-origin asset loading [servers/nextjs/app/api/export-as-pdf/route.ts:19-30](). |
| `viewport` | Fixed at `1280x720` to match standard 16:9 presentation aspect ratio [servers/nextjs/app/api/export-as-pdf/route.ts:33](). |

**Sources:** [servers/nextjs/app/api/export-as-pdf/route.ts:16-33](), [/.github/workflows/test-all.yml:55-55]()

### 2. Navigation and Rendering
Puppeteer navigates to the internal route `http://localhost/pdf-maker?id=${id}` [servers/nextjs/app/api/export-as-pdf/route.ts:37](). The system uses `networkidle0` to ensure that the initial network activity (scripts, basic styles) has ceased [servers/nextjs/app/api/export-as-pdf/route.ts:38]().

### 3. Content Readiness Check
To ensure complex assets like high-resolution images or web fonts are fully rendered, the system executes a DOM-based heuristic check. It waits until at least 99% of visible elements (those with height/width > 0 and non-zero opacity) are detected by the browser [servers/nextjs/app/api/export-as-pdf/route.ts:45-67]().

```javascript
// Verification logic in route.ts
await page.waitForFunction(
  `() => {
    const allElements = document.querySelectorAll('*');
    let loadedElements = 0;
    // ... logic to check visibility (display, visibility, opacity) ...
    return (loadedElements / totalElements) >= 0.99;
  }`,
  { timeout: 300000 }
);
```

**Sources:** [servers/nextjs/app/api/export-as-pdf/route.ts:45-67]()

### 4. PDF Generation
Once the page is ready, `page.pdf()` is called with the following configuration:
- **Dimensions**: `1280px` x `720px` [servers/nextjs/app/api/export-as-pdf/route.ts:75-76]().
- **Backgrounds**: `printBackground: true` is essential to preserve slide themes and image backgrounds [servers/nextjs/app/api/export-as-pdf/route.ts:77]().
- **Margins**: Set to `0` to ensure full-bleed slide rendering [servers/nextjs/app/api/export-as-pdf/route.ts:78]().

---

## File Handling and Security

### Filename Sanitization
Before saving, the presentation title is processed by `sanitizeFilename` [servers/nextjs/app/api/export-as-pdf/route.ts:83](). This utility:
- Removes null bytes [servers/nextjs/app/(presentation-generator)/utils/others.ts:65]().
- Replaces path traversal sequences like `..` [servers/nextjs/app/(presentation-generator)/utils/others.ts:68]().
- Strips illegal characters (e.g., `< > : * | "`) while preserving forward slashes for internal path management [servers/nextjs/app/(presentation-generator)/utils/others.ts:71-82]().
- Handles Windows-reserved filenames (e.g., `CON`, `PRN`) [servers/nextjs/app/(presentation-generator)/utils/others.ts:74]().

### Storage and Access
- **Exports Directory**: PDFs are saved to `APP_DATA_DIRECTORY/exports/` [servers/nextjs/app/api/export-as-pdf/route.ts:91-94](). The system ensures the directory exists using `fs.promises.mkdir` with `{ recursive: true }` [servers/nextjs/app/api/export-as-pdf/route.ts:96]().
- **Access Control**: The `/api/read-file` route validates that any requested file path resides within `allowedBaseDirs` (such as `/app/user_data` or `/tmp`) using `fs.realpathSync` to resolve symlinks and prevent directory traversal attacks [servers/nextjs/app/api/read-file/route.ts:13-29]().

### Data Path Association

```mermaid
graph LR
    subgraph "Code Entity Space"
        Route["route.ts (API)"]
        Util["others.ts (Utils)"]
        ReadRoute["read-file/route.ts"]
    end

    subgraph "Natural Language Concepts"
        San["Sanitization Logic"]
        Store["File Storage"]
        Sec["Security Layer"]
    end

    Route -- "uses" --> Util
    Util -- "implements" --> San
    Util -- "defines" --> SanitizeFunc["sanitizeFilename()"]
    Route -- "writes to" --> Store
    ReadRoute -- "validates" --> Sec
    ReadRoute -- "checks" --> AllowedDirs["allowedBaseDirs"]
```

**Sources:** [servers/nextjs/app/api/export-as-pdf/route.ts:83-97](), [servers/nextjs/app/(presentation-generator)/utils/others.ts:61-110](), [servers/nextjs/app/api/read-file/route.ts:13-29]()

---

## Template Metadata Extraction (Puppeteer Usage)

Puppeteer is also utilized in `servers/nextjs/app/api/template/route.ts` for a different purpose: extracting layout schemas from the live React application. 

1. It navigates to `http://localhost/schema?group=${groupName}` [servers/nextjs/app/api/template/route.ts:12-14]().
2. It waits for specific data attributes `[data-layouts]` and `[data-settings]` to appear in the DOM [servers/nextjs/app/api/template/route.ts:43-44]().
3. It uses `page.$eval` to scrape the JSON-encoded slide definitions and group settings directly from the rendered page [servers/nextjs/app/api/template/route.ts:46-52]().

This ensures that the backend's understanding of available templates is always synchronized with the frontend's React-based layout definitions.

**Sources:** [servers/nextjs/app/api/template/route.ts:4-52]()

---

# Page: PPTX Data Models

# PPTX Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the data models used to represent PowerPoint presentations in Presenton. These models serve as a language-agnostic intermediate representation that bridges the gap between the HTML-rendered slides (TypeScript frontend) and the final `.pptx` files (Python backend).

The PPTX data models define a structured, type-safe format for representing slides, shapes, text, images, and styling properties. They enable the system to convert DOM elements scraped from the browser into PowerPoint files while maintaining precise control over positioning, formatting, and visual effects.

For information about the export workflow that uses these models, see [Export Architecture](8.1). For details on image processing applied to picture shapes, see [Image Processing](8.5). For the DOM scraping process that produces `ElementAttributes`, see [Element Attribute Extraction](8.6).

---

## Model Architecture Overview

The PPTX data models exist in two parallel implementations—TypeScript (frontend) and Python (backend)—with identical structures to ensure type safety across the system boundary.

### Type System Architecture

```mermaid
graph TB
    subgraph "TypeScript Models"
        TSTypes["pptx_models.ts<br/>Type Definitions"]
        TSUtils["pptx_models_utils.ts<br/>Conversion Functions"]
        TSElementAttrs["element_attibutes.ts<br/>ElementAttributes"]
    end
    
    subgraph "Python Models"
        PyModels["pptx_models.py<br/>Pydantic Models"]
        PyCreator["pptx_presentation_creator.py<br/>PptxPresentationCreator"]
        PyImageUtils["image_utils.py<br/>Image Processing"]
    end
    
    subgraph "Data Flow"
        DOMScraping["Puppeteer DOM Scraping"]
        JSONSerialization["JSON Payload"]
        PptxFile["Final .pptx File"]
    end
    
    DOMScraping --> TSElementAttrs
    TSElementAttrs --> TSUtils
    TSUtils --> TSTypes
    TSTypes --> JSONSerialization
    
    JSONSerialization --> PyModels
    PyModels --> PyCreator
    PyCreator --> PyImageUtils
    PyImageUtils --> PptxFile
```

**Sources:** [servers/nextjs/types/pptx_models.ts:1-337](), [servers/fastapi/models/pptx_models.py:1-171](), [servers/nextjs/utils/pptx_models_utils.ts:1-255]()

---

## Shape Type Hierarchy

PPTX shapes use a discriminated union pattern based on the `shape_type` field. This enables type-safe deserialization in both TypeScript and Python.

### Shape Type Discriminator

```mermaid
graph TB
    PptxShapeModel["PptxShapeModel<br/>(Base Interface)"]
    
    PptxShapeModel --> TextBox["PptxTextBoxModel<br/>shape_type: 'textbox'"]
    PptxShapeModel --> AutoShape["PptxAutoShapeBoxModel<br/>shape_type: 'autoshape'"]
    PptxShapeModel --> Picture["PptxPictureBoxModel<br/>shape_type: 'picture'"]
    PptxShapeModel --> Connector["PptxConnectorModel<br/>shape_type: 'connector'"]
    
    TextBox --> TextBoxDesc["Text containers<br/>with paragraphs"]
    AutoShape --> AutoShapeDesc["Geometric shapes<br/>with fill/stroke/shadow"]
    Picture --> PictureDesc["Images with<br/>clipping/opacity/filters"]
    Connector --> ConnectorDesc["Lines between<br/>two points"]
```

**Sources:** [servers/fastapi/models/pptx_models.py:109-154](), [servers/nextjs/types/pptx_models.ts:280-325]()

---

## Core Data Structures

All shape models share common data structures for positioning, styling, and text formatting.

### Position and Spacing Models

| Model | Fields | Purpose |
|-------|--------|---------|
| `PptxPositionModel` | `left`, `top`, `width`, `height` | Absolute positioning in points (1280×720 slide) |
| `PptxSpacingModel` | `top`, `bottom`, `left`, `right` | Margin/padding values in points |

### Styling Models

| Model | Fields | Purpose |
|-------|--------|---------|
| `PptxFillModel` | `color` (hex), `opacity` (0-1) | Background/shape fill color |
| `PptxStrokeModel` | `color`, `thickness`, `opacity` | Border/outline styling |
| `PptxShadowModel` | `radius`, `offset`, `color`, `opacity`, `angle` | Drop shadow effects |
| `PptxFontModel` | `name`, `size`, `font_weight`, `italic`, `color`, `underline`, `strike` | Text formatting |

### Typography Models

```mermaid
graph LR
    PptxParagraphModel["PptxParagraphModel"]
    PptxTextRunModel["PptxTextRunModel"]
    
    PptxParagraphModel --> spacing["spacing: PptxSpacingModel"]
    PptxParagraphModel --> alignment["alignment: PP_ALIGN"]
    PptxParagraphModel --> font["font: PptxFontModel"]
    PptxParagraphModel --> line_height["line_height: float"]
    PptxParagraphModel --> text_or_runs["text: str OR<br/>text_runs: PptxTextRunModel[]"]
    
    text_or_runs --> PptxTextRunModel
    PptxTextRunModel --> run_text["text: str"]
    PptxTextRunModel --> run_font["font: PptxFontModel"]
```

Paragraphs can specify text in two ways:
- **Simple text:** Single `text` field containing HTML strings (e.g., `"<strong>bold</strong> text"`) [servers/fastapi/models/pptx_models.py:93]().
- **Explicit runs:** Array of `text_runs` with per-run font overrides [servers/fastapi/models/pptx_models.py:94]().

The `HtmlToTextRunsService` parses HTML text into `PptxTextRunModel[]` at PPTX creation time using the `parse_html_text_to_text_runs` function [servers/fastapi/services/html_to_text_runs_service.py:55-63]().

**Sources:** [servers/fastapi/models/pptx_models.py:21-95](), [servers/nextjs/types/pptx_models.ts:215-268]()

---

## Shape Models

### PptxTextBoxModel

Text containers without background shapes. Used for simple text elements.

**TypeScript Definition:** [servers/nextjs/types/pptx_models.ts:283-290]()
```typescript
export interface PptxTextBoxModel extends PptxShapeModel {
  shape_type: string;
  margin?: PptxSpacingModel;
  fill?: PptxFillModel;
  position: PptxPositionModel;
  text_wrap: boolean;
  paragraphs: PptxParagraphModel[];
}
```

**Python Definition:** [servers/fastapi/models/pptx_models.py:113-119]()

**Conversion Logic:** [servers/nextjs/utils/pptx_models_utils.ts:106-143]()

---

### PptxAutoShapeBoxModel

Geometric shapes with optional text content. Supports rectangles, rounded rectangles, and 180+ other shapes via `MSO_AUTO_SHAPE_TYPE`.

**TypeScript Definition:** [servers/nextjs/types/pptx_models.ts:292-303]()
```typescript
export interface PptxAutoShapeBoxModel extends PptxShapeModel {
  shape_type: string;
  type?: PptxShapeType;
  margin?: PptxSpacingModel;
  fill?: PptxFillModel;
  stroke?: PptxStrokeModel;
  shadow?: PptxShadowModel;
  position: PptxPositionModel;
  text_wrap: boolean;
  border_radius?: number;
  paragraphs?: PptxParagraphModel[];
}
```

**Shape Type Selection:**
- `PptxShapeType.RECTANGLE` (1): Default for elements without border radius [servers/nextjs/utils/pptx_models_utils.ts:185]().
- `PptxShapeType.ROUNDED_RECTANGLE` (5): Used when `border_radius > 0` [servers/nextjs/utils/pptx_models_utils.ts:185]().

**Python Definition:** [servers/fastapi/models/pptx_models.py:122-132]()

**Conversion Logic:** [servers/nextjs/utils/pptx_models_utils.ts:145-206]()

**Sources:** [servers/nextjs/types/pptx_models.ts:23-206](), [servers/fastapi/models/pptx_models.py:122-132]()

---

### PptxPictureBoxModel

Image shapes with advanced manipulation options.

**TypeScript Definition:** [servers/nextjs/types/pptx_models.ts:305-316]()
```typescript
export interface PptxPictureBoxModel extends PptxShapeModel {
  shape_type: string;
  position: PptxPositionModel;
  margin?: PptxSpacingModel;
  clip: boolean;
  opacity?: number;
  invert: boolean;
  border_radius?: number[];
  shape?: PptxBoxShapeEnum;
  object_fit?: PptxObjectFitModel;
  picture: PptxPictureModel;
}
```

**Object Fit Options:**

| Mode | Behavior |
|------|----------|
| `PptxObjectFitEnum.CONTAIN` | Scale to fit within bounds, preserve aspect ratio |
| `PptxObjectFitEnum.COVER` | Scale to cover bounds, crop overflow |
| `PptxObjectFitEnum.FILL` | Stretch to exact dimensions |

The `fit_image` utility handles these transformations [servers/fastapi/utils/image_utils.py:197-258]().

**Image Processing Pipeline:**

```mermaid
flowchart LR
    Original["Original Image"] --> BorderRadius1["round_image_corners()<br/>(Initial)"]
    BorderRadius1 --> ObjectFitOrClip{"fit_image() or<br/>clip_image()"}
    ObjectFitOrClip --> BorderRadius2["round_image_corners()<br/>(Post-fit)"]
    BorderRadius2 --> CircleShape{"create_circle_image()"}
    CircleShape --> InvertCheck{"invert_image()"}
    InvertCheck --> OpacityCheck{"set_image_opacity()"}
    OpacityCheck --> Final["Final PIL Image"]
```

**Python Definition:** [servers/fastapi/models/pptx_models.py:135-145]()

**Conversion Logic:** [servers/nextjs/utils/pptx_models_utils.ts:208-237]()

**Sources:** [servers/fastapi/utils/image_utils.py:1-258](), [servers/fastapi/services/pptx_presentation_creator.py:42-49]()

---

### PptxConnectorModel

Lines connecting two points. Typically created from `<hr>` tags [servers/nextjs/utils/pptx_models_utils.ts:99-101]().

**TypeScript Definition:** [servers/nextjs/types/pptx_models.ts:318-325]()
```typescript
export interface PptxConnectorModel extends PptxShapeModel {
  shape_type: string;
  type: PptxConnectorType;
  position: PptxPositionModel;
  thickness: number;
  color: string;
  opacity: number;
}
```

**Connector Types:**

| Type | Value | Description |
|------|-------|-------------|
| `PptxConnectorType.STRAIGHT` | 1 | Direct line between endpoints |
| `PptxConnectorType.ELBOW` | 2 | Right-angle connector |
| `PptxConnectorType.CURVE` | 3 | Curved connector |

**Python Definition:** [servers/fastapi/models/pptx_models.py:148-154]()

**Sources:** [servers/nextjs/types/pptx_models.ts:208-213](), [servers/fastapi/models/pptx_models.py:148-154]()

---

## Presentation and Slide Models

### PptxSlideModel

Represents a single slide with background and shapes.

**Structure:** [servers/fastapi/models/pptx_models.py:157-165]()
```python
class PptxSlideModel(BaseModel):
    background: Optional[PptxFillModel] = None
    note: Optional[str] = None
    shapes: List[PptxTextBoxModel | PptxAutoShapeBoxModel | PptxConnectorModel | PptxPictureBoxModel]
```

**Sources:** [servers/fastapi/models/pptx_models.py:157-165](), [servers/nextjs/types/pptx_models.ts:327-331]()

---

### PptxPresentationModel

Top-level container for the entire presentation.

**Structure:** [servers/fastapi/models/pptx_models.py:168-171]()
```python
class PptxPresentationModel(BaseModel):
    name: Optional[str] = None
    shapes: Optional[List[PptxShapeModel]] = None
    slides: List[PptxSlideModel]
```

**Sources:** [servers/fastapi/models/pptx_models.py:168-171](), [servers/nextjs/types/pptx_models.ts:333-337]()

---

## Type Mirroring Strategy

TypeScript and Python models maintain structural equivalence through naming conventions and field types.

### Mirrored Type Mappings

| Concept | TypeScript | Python |
|---------|-----------|--------|
| Integer | `number` | `int` |
| Float | `number` | `float` |
| Hex Color | `string` | `str` |
| Boolean | `boolean` | `bool` |
| Optional | `field?:` | `Optional[...]` |
| Enum Values | `enum` | `Enum` or `Literal[...]` |

### Enum Synchronization

Enumerations are synchronized to match the values expected by the `python-pptx` library.

**Alignment Enum:** [servers/nextjs/types/pptx_models.ts:12-21]()
- Maps to `PP_ALIGN` in Python [servers/fastapi/models/pptx_models.py:6]().
- Values: `LEFT = 1`, `CENTER = 2`, `RIGHT = 3`, `JUSTIFY = 4`.

**Shape Type Enum:** [servers/nextjs/types/pptx_models.ts:23-206]()
- Maps to `MSO_AUTO_SHAPE_TYPE` in Python [servers/fastapi/models/pptx_models.py:7]().
- Includes constants for 180+ PowerPoint shapes.

**Sources:** [servers/nextjs/types/pptx_models.ts:1-213](), [servers/fastapi/models/pptx_models.py:1-19]()

---

## Conversion Pipeline: DOM to PPTX Models

The conversion from browser DOM to PPTX models occurs in the `/api/presentation_to_pptx_model` API route [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32]().

### Conversion Flow

```mermaid
flowchart TB
    Puppeteer["Puppeteer Page"]
    SlideAttrs["SlideAttributesResult[]"]
    ConvertFunc["convertElementAttributesToPptxSlides()"]
    PptxModel["PptxPresentationModel"]
    JSON["NextResponse.json"]
    
    Puppeteer -->|"getSlidesAttributes()"| SlideAttrs
    SlideAttrs -->|"pptx_models_utils.ts"| ConvertFunc
    ConvertFunc --> PptxModel
    PptxModel --> JSON
```

### Attribute Mapping Examples

**Line Height Conversion:**
```typescript
function convertLineHeightToRelative(lineHeight?: number, fontSize?: number): number | undefined {
  if (!lineHeight) return undefined;
  // ... calculation logic ...
  return calculatedLineHeight - 0.3
}
```
[servers/nextjs/utils/pptx_models_utils.ts:40-53]()

**Shadow Offset Calculation:**
```typescript
const shadow: PptxShadowModel | undefined = element.shadow?.color ? {
  radius: Math.round(element.shadow.radius ?? 4),
  offset: Math.round(element.shadow.offset ? Math.sqrt(element.shadow.offset[0] ** 2 + element.shadow.offset[1] ** 2) : 0),
  color: element.shadow.color,
  opacity: element.shadow.opacity ?? 0.5,
  angle: Math.round(element.shadow.angle ?? 0)
} : undefined;
```
[servers/nextjs/utils/pptx_models_utils.ts:163-169]()

**Sources:** [servers/nextjs/utils/pptx_models_utils.ts:1-255](), [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68]()

---

## PPTX File Creation

The `PptxPresentationCreator` class consumes the `PptxPresentationModel` to generate `.pptx` files using the `python-pptx` library [servers/fastapi/services/pptx_presentation_creator.py:55-64]().

### Implementation Details

**1. HTML Text Parsing**
Paragraph text is parsed from HTML into styled runs using the `InlineHTMLToRunsParser` within `parse_html_text_to_text_runs` [servers/fastapi/services/html_to_text_runs_service.py:55-63]().

**2. Image Processing**
Images are processed using PIL (Pillow) before being inserted into the slide [servers/fastapi/services/pptx_presentation_creator.py:42-49](). This includes:
- Clipping via `clip_image` [servers/fastapi/utils/image_utils.py:8-46]()
- Fitting via `fit_image` [servers/fastapi/utils/image_utils.py:197-258]()
- Rounding corners via `round_image_corners` [servers/fastapi/utils/image_utils.py:49-116]()
- Setting opacity via `set_image_opacity` [servers/fastapi/utils/image_utils.py:175-194]()

**3. XML Patching**
The creator includes a `fix_keynote_compatibility` method that patches the underlying OOXML for stricter parsers like Apple Keynote [servers/fastapi/services/pptx_presentation_creator.py:74-178]().

**Sources:** [servers/fastapi/services/pptx_presentation_creator.py:1-258](), [servers/fastapi/utils/image_utils.py:1-258](), [servers/fastapi/services/html_to_text_runs_service.py:1-63]()

---

# Page: Image Processing

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Overview

The image processing system consists of three interconnected subsystems that enable conversion of rendered presentations to PPTX format:

1.  **Element Attribute Extraction**: Browser-based analysis of DOM elements using Puppeteer to extract visual properties (position, colors, fonts, shadows, borders) [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:42-47]().
2.  **Screenshot Pipeline**: Selective screenshot capture of complex elements (SVG, canvas, tables) that cannot be represented as native PPTX shapes [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:135-141]().
3.  **PIL-Based Transformations**: Python Imaging Library operations that apply visual effects (clipping, rounding, object-fit, opacity, inversion) to images before PPTX insertion [servers/fastapi/utils/image_utils.py:1-258]().

These subsystems work together in the PPTX export flow:
*   `presentation_to_pptx_model` route extracts element attributes and captures screenshots [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-56]().
*   `convertElementAttributesToPptxSlides` converts attributes to PPTX data models [servers/nextjs/utils/pptx_models_utils.ts:55-77]().
*   `PptxPresentationCreator` applies PIL transformations during PPTX generation [servers/fastapi/services/pptx_presentation_creator.py:178-227]().

## Complete Image Processing Flow

**High-Level Architecture Diagram**

```mermaid
graph TB
    subgraph "Browser Context (Puppeteer)"
        PAGE["page.goto()<br/>/pdf-maker route"]
        GET_ATTRS["getSlidesAttributes()<br/>Scrape DOM elements"]
        
        subgraph "Per-Slide Extraction"
            SCREENSHOT_CHECK{"should_screenshot?<br/>(svg/canvas/table)"}
            CAPTURE["screenshotElement()<br/>Hide other elements"]
            SVG_CONVERT["convertSvgToPng()<br/>Sharp conversion"]
        end
    end
    
    subgraph "TypeScript Conversion"
        ATTRIBUTES["ElementAttributes[]<br/>Position, colors, fonts"]
        CONVERT["convertElementToPptxShape()<br/>Type-specific conversion"]
        PPTX_MODEL["PptxPictureBoxModel<br/>PptxAutoShapeBoxModel<br/>PptxTextBoxModel"]
    end
    
    subgraph "Python PPTX Generation"
        CREATOR["PptxPresentationCreator<br/>Instantiate with temp_dir"]
        ADD_PIC["_add_picture_to_slide()<br/>Process & insert images"]
        
        subgraph "PIL Transformations (image_utils.py)"
            LOAD["Image.open()"]
            TRANSFORMS["round_image_corners<br/>fit_image / clip_image<br/>create_circle_image<br/>invert_image<br/>set_image_opacity"]
            SAVE["image.save()<br/>temp UUID file"]
        end
    end
    
    PAGE --> GET_ATTRS
    GET_ATTRS --> SCREENSHOT_CHECK
    SCREENSHOT_CHECK -->|Yes| CAPTURE
    SCREENSHOT_CHECK -->|No| ATTRIBUTES
    CAPTURE --> SVG_CONVERT
    SVG_CONVERT --> ATTRIBUTES
    
    ATTRIBUTES --> CONVERT
    CONVERT --> PPTX_MODEL
    
    PPTX_MODEL --> CREATOR
    CREATOR --> ADD_PIC
    ADD_PIC --> LOAD
    LOAD --> TRANSFORMS
    TRANSFORMS --> SAVE
    SAVE --> ADD_PIC
```

Sources: [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68](), [servers/nextjs/utils/pptx_models_utils.ts:55-77](), [servers/fastapi/services/pptx_presentation_creator.py:113-227]().

## Element Attribute Extraction

### Attribute Computation and Normalization

The system converts browser-rendered HTML into structured data that can be mapped to PPTX shapes. 

*   **Position Normalization**: Coordinates are extracted and rounded to integers for the `PptxPositionModel` [servers/nextjs/utils/pptx_models_utils.ts:107-112]().
*   **Shape Mapping**: The `convertElementToPptxShape` utility determines if an element should be a `PptxTextBoxModel`, `PptxAutoShapeBoxModel`, or `PptxPictureBoxModel` based on its tags and styles [servers/nextjs/utils/pptx_models_utils.ts:79-104]().
*   **Text Processing**: For elements containing text, `parse_html_text_to_text_runs` handles inline styling like bold, italic, and underline by generating a list of `PptxTextRunModel` objects [servers/fastapi/services/html_to_text_runs_service.py:55-63]().

**Extracted Properties Summary**

| Property Category | Attributes | Data Structure |
| :--- | :--- | :--- |
| **Position** | `left`, `top`, `width`, `height` | `PptxPositionModel` [servers/fastapi/models/pptx_models.py:32-37]() |
| **Background** | `color`, `opacity` | `PptxFillModel` [servers/fastapi/models/pptx_models.py:64-67]() |
| **Border** | `color`, `thickness`, `opacity` | `PptxStrokeModel` [servers/fastapi/models/pptx_models.py:69-72]() |
| **Shadow** | `radius`, `offset`, `color`, `angle` | `PptxShadowModel` [servers/fastapi/models/pptx_models.py:75-81]() |
| **Font** | `name`, `size`, `weight`, `italic` | `PptxFontModel` [servers/fastapi/models/pptx_models.py:54-62]() |
| **Image** | `imageSrc`, `objectFit` | `PptxPictureBoxModel` [servers/fastapi/models/pptx_models.py:135-145]() |

Sources: [servers/nextjs/types/element_attibutes.ts:3-76](), [servers/fastapi/models/pptx_models.py:10-172](), [servers/nextjs/utils/pptx_models_utils.ts:106-206]().

## Screenshot Pipeline

### Selective Screenshot Capture

Certain DOM elements cannot be accurately represented as native PPTX shapes (e.g., complex SVGs). The system captures these as raster images.

*   **SVG Handling**: SVGs are converted to PNG using the `sharp` library, resizing them to match the extracted element dimensions [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:216-234]().
*   **Element Isolation**: The `screenshotElement` function executes a script in the browser context to set the opacity of all non-target elements to `0`, ensuring a clean capture without background interference [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:164-195]().
*   **Post-Processing**: After capture, the element's `should_screenshot` flag is cleared, and `objectFit` is defaulted to "cover" for the resulting image [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:135-141]().

Sources: [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:128-214]().

## PIL-Based Image Transformations

### PptxPictureBoxModel Properties

The `PptxPictureBoxModel` defines the transformation parameters sent to the Python backend:

| Property | Type | Purpose |
| :--- | :--- | :--- |
| `clip` | `bool` | Crop image to target dimensions [servers/fastapi/models/pptx_models.py:139](). |
| `object_fit` | `PptxObjectFitModel` | Control scaling behavior (contain/cover/fill) [servers/fastapi/models/pptx_models.py:144](). |
| `border_radius` | `List[int]` | Per-corner radii in pixels [servers/fastapi/models/pptx_models.py:142](). |
| `invert` | `bool` | Invert RGB color values [servers/fastapi/models/pptx_models.py:141](). |
| `opacity` | `float` | Overall transparency (0.0-1.0) [servers/fastapi/models/pptx_models.py:140](). |

Sources: [servers/fastapi/models/pptx_models.py:135-145]().

### Clipping and Fitting Logic

The `image_utils.py` module provides the implementation for visual manipulations.

*   **`clip_image`**: Resizes the image to fill the target box and crops based on focus percentages (defaulting to 50% center) [servers/fastapi/utils/image_utils.py:8-46]().
*   **`fit_image`**: Implements standard CSS `object-fit` behaviors. `CONTAIN` scales to fit inside the box, while `COVER` fills the box by cropping [servers/fastapi/utils/image_utils.py:197-258]().
*   **`round_image_corners`**: Creates an RGBA mask to round corners. It supports independent radii for all four corners [servers/fastapi/utils/image_utils.py:49-116]().
*   **`set_image_opacity`**: Modifies the alpha channel of the image to apply global transparency [servers/fastapi/utils/image_utils.py:175-194]().

Sources: [servers/fastapi/utils/image_utils.py:1-258]().

### Transformation Application Order

In `PptxPresentationCreator`, transformations are applied in a specific sequence to maintain visual fidelity:

1.  **Border Radius**: Applied first via `round_image_corners`.
2.  **Fitting/Clipping**: Resize and crop according to `object_fit` or `clip`.
3.  **Shape Masking**: If the shape is set to `CIRCLE`, `create_circle_image` is applied.
4.  **Color Inversion**: RGB inversion via `invert_image`.
5.  **Opacity**: Final transparency adjustment via `set_image_opacity`.

Sources: [servers/fastapi/services/pptx_presentation_creator.py:178-227]().

## Temporary File Management

Transformed images and screenshots are managed using temporary directories to ensure the generated PPTX has access to local files.

*   **Screenshot Storage**: Screenshots are saved in a `screenshots` subdirectory within the `TEMP_DIRECTORY` using UUID filenames [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:113-126]().
*   **Backend Processing**: `PptxPresentationCreator` receives a `temp_dir` where it saves PIL-transformed versions of images before adding them to the slide [servers/fastapi/services/pptx_presentation_creator.py:56-65]().

Sources: [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:113-126](), [servers/fastapi/services/pptx_presentation_creator.py:56-65]().

---

# Page: Element Attribute Extraction

# Element Attribute Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Overview

Element Attribute Extraction is the DOM scraping system that converts rendered HTML slides into structured `ElementAttributes` objects for PPTX export. This system uses Puppeteer to launch a headless browser, navigate to a special PDF-maker view, extract computed CSS styles from all visible elements, and capture screenshots of complex elements like SVG, canvas, and tables.

For information about the overall export workflow, see [Export Architecture](). For details on how `ElementAttributes` are converted to PPTX shapes, see [PPTX Data Models](). For image manipulation applied during PPTX creation, see [Image Processing]().

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:1-50]()

---

## Extraction Pipeline Overview

```mermaid
graph TB
    Request["GET /api/presentation_to_pptx_model?id={id}"]
    Launch["puppeteer.launch()<br/>Headless Chromium"]
    Navigate["page.goto()<br/>http://localhost/pdf-maker?id={id}"]
    FindSlides["page.$('#presentation-slides-wrapper')<br/>Find slide container"]
    ExtractSlides["Get all slide elements<br/>slides_wrapper.$$(':scope > div > div')"]
    
    subgraph "For Each Slide"
        Traverse["getAllChildElementsAttributes()<br/>Recursive DOM traversal"]
        ParseAttrs["getElementAttributes()<br/>Parse computed styles"]
        Screenshot["screenshotElement()<br/>Capture SVG/canvas/table"]
    end
    
    Convert["convertElementAttributesToPptxSlides()<br/>ElementAttributes → PptxSlideModel"]
    Response["Return PptxPresentationModel"]
    
    Request --> Launch
    Launch --> Navigate
    Navigate --> FindSlides
    FindSlides --> ExtractSlides
    ExtractSlides --> Traverse
    Traverse --> ParseAttrs
    ParseAttrs --> Screenshot
    Screenshot --> Convert
    Convert --> Response
```

**Diagram: Element Attribute Extraction Pipeline**

The extraction process follows a five-stage pipeline:

1. **Browser Initialization**: Launch Puppeteer with specific flags for stability [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:79-94]().
2. **Navigation**: Load the presentation in a special PDF-maker view at 1280x720 viewport [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:98-104]().
3. **Slide Discovery**: Locate all slide elements within `#presentation-slides-wrapper` [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:256-262]().
4. **Attribute Extraction**: Recursively traverse each slide's DOM tree and parse CSS properties [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:272-300]().
5. **Post-Processing**: Screenshot special elements and attach speaker notes [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:128-145]().

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:32-68]()

---

## Browser Initialization

```mermaid
graph LR
    Launch["puppeteer.launch()"]
    Config["Browser Configuration"]
    Viewport["setViewport()<br/>1280x720, deviceScaleFactor=1"]
    Timeouts["Set timeouts<br/>300000ms"]
    Navigate["goto /pdf-maker"]
    
    Launch --> Config
    Config --> Viewport
    Viewport --> Timeouts
    Timeouts --> Navigate
    
    Config --> Args["--no-sandbox<br/>--disable-setuid-sandbox<br/>--disable-dev-shm-usage<br/>--disable-gpu<br/>--disable-web-security<br/>--disable-background-timer-throttling<br/>--disable-backgrounding-occluded-windows<br/>--disable-renderer-backgrounding<br/>--disable-features=TranslateUI<br/>--disable-ipc-flooding-protection"]
```

**Diagram: Puppeteer Browser Configuration**

The `getBrowserAndPage` function initializes Puppeteer with several critical configurations:

| Setting | Value | Purpose |
|---------|-------|---------|
| `executablePath` | `process.env.PUPPETEER_EXECUTABLE_PATH` | Use system-installed Chromium in Docker [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:80-80](), [/.github/workflows/test-all.yml:55-55]() |
| `headless` | `true` | Run without GUI [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:81-81]() |
| `viewport` | `1280x720` | Match PowerPoint slide dimensions [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:98-98]() |
| `deviceScaleFactor` | `1` | Ensure pixel-perfect rendering [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:98-98]() |
| `navigationTimeout` | `300000` | Allow slow page loads (5 minutes) [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:99-100]() |
| `waitUntil` | `'networkidle0'` | Wait for all network requests to complete [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:102-102]() |

**Key browser arguments:**
- `--no-sandbox`, `--disable-setuid-sandbox`: Required for Docker execution [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:83-84]().
- `--disable-dev-shm-usage`: Prevent shared memory issues in containers [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:85-85]().
- `--disable-gpu`: Avoid GPU-related crashes in headless mode [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:86-86]().

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:78-106](), [/.github/workflows/test-all.yml:35-36]()

---

## DOM Traversal Algorithm

```mermaid
graph TB
    Start["getAllChildElementsAttributes()<br/>(element, rootRect, depth=0)"]
    
    CheckRoot{{"depth === 0?"}}
    InitRoot["Calculate rootRect<br/>Initialize inherited attributes"]
    UseInherited["Use inherited attributes<br/>from parent"]
    
    GetChildren["element.$$(':scope > *')<br/>Get direct children"]
    
    subgraph "For Each Child"
        GetAttrs["getElementAttributes(child)<br/>Parse computed styles"]
        ApplyInheritance["Apply inherited attributes"]
        NormalizePosition["Normalize position<br/>relative to rootRect"]
        
        CheckParagraph{{"tagName === 'p'?"}}
        CheckInline{{"Has only inline tags?"}}
        SetInnerHTML["Set innerText = innerHTML<br/>Don't recurse"]
        
        CheckSpecial{{"svg | canvas | table?"}}
        MarkScreenshot["Set should_screenshot = true"]
        
        AddResult["Add to allResults"]
        Recurse["Recursively call<br/>getAllChildElementsAttributes(child)"]
    end
    
    FilterResults{{"depth === 0?"}}
    ApplyFilters["Filter elements and sort by zIndex"]
    
    Return["Return SlideAttributesResult"]
    
    Start --> CheckRoot
    CheckRoot -->|Yes| InitRoot
    CheckRoot -->|No| UseInherited
    InitRoot --> GetChildren
    UseInherited --> GetChildren
    
    GetChildren --> GetAttrs
    GetAttrs --> ApplyInheritance
    ApplyInheritance --> NormalizePosition
    NormalizePosition --> CheckParagraph
    
    CheckParagraph -->|Yes| CheckInline
    CheckParagraph -->|No| CheckSpecial
    CheckInline -->|Yes| SetInnerHTML
    CheckInline -->|No| CheckSpecial
    SetInnerHTML --> AddResult
    
    CheckSpecial -->|Yes| MarkScreenshot
    CheckSpecial -->|No| AddResult
    MarkScreenshot --> AddResult
    
    AddResult --> Recurse
    Recurse --> FilterResults
    FilterResults --> ApplyFilters
    ApplyFilters --> Return
```

**Diagram: Recursive DOM Traversal Algorithm**

The `getAllChildElementsAttributes` function implements a depth-first traversal with several key features:

**Initialization (depth = 0):**
- Calculate root bounding rectangle [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:275-285]().
- Extract root-level inherited properties (font, background, z-index, opacity) [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:287-295]().

**For each child element:**
1. Parse computed styles via `getElementAttributes` [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:340-340]().
2. Apply inherited attributes if child has no explicit values [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:356-382]().
3. Normalize position coordinates relative to root [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:384-389]().
4. Handle special cases:
   - **Paragraphs with inline formatting**: If a `<p>` contains only `<strong>`, `<u>`, `<em>`, `<code>`, `<s>` tags, set `innerText = innerHTML` and stop recursion [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:397-410]().
   - **Special elements**: Mark `svg`, `canvas`, `table` for screenshot capture [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:413-417]().
5. Recurse into children [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:421-432]().

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:272-501]()

---

## Attribute Parsing Functions

The `getElementAttributes` function executes in the browser context and extracts visual properties:

```mermaid
graph TB
    Element["DOM Element"]
    ComputedStyles["window.getComputedStyle(el)"]
    
    subgraph "Parse Functions"
        Position["parsePosition()"]
        Background["parseBackground()"]
        Border["parseBorder()"]
        Shadow["parseShadow()"]
        Font["parseFont()"]
        LineHeight["parseLineHeight()"]
        BorderRadius["parseBorderRadius()"]
    end
    
    ElementAttrs["ElementAttributes object"]
    
    Element --> ComputedStyles
    ComputedStyles --> Position
    ComputedStyles --> Background
    ComputedStyles --> Border
    ComputedStyles --> Shadow
    ComputedStyles --> Font
    ComputedStyles --> LineHeight
    ComputedStyles --> BorderRadius
    
    Position --> ElementAttrs
    Background --> ElementAttrs
    Border --> ElementAttrs
    Shadow --> ElementAttrs
    Font --> ElementAttrs
    LineHeight --> ElementAttrs
    BorderRadius --> ElementAttrs
```

**Diagram: Attribute Parsing Flow**

### Color Conversion
The `colorToHex` helper function normalizes all CSS color formats to hex via `ctx.fillStyle` in a canvas context [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:507-579]().

### Shadow Parsing
The `parseShadow` function handles complex `box-shadow` values, scoring multiple shadows to select the most significant one and calculating the angle via `Math.atan2` [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:660-861]().

### Line Height Detection
The `parseLineHeight` function determines if text is multiline by comparing `offsetHeight` to `singleLineHeight` and checks for explicit line breaks [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:898-929]().

---

## Screenshot Capture System

```mermaid
graph TB
    Element["Element marked<br/>should_screenshot = true"]
    
    CheckType{{"element.tagName?"}}
    
    SvgPath["SVG Path"]
    SvgExtract["element.evaluate()<br/>Get outerHTML"]
    SvgConvert["sharp(svgBuffer)<br/>.resize(width, height)"]
    
    OtherPath["Canvas/Table Path"]
    HideElements["element.evaluate()<br/>Hide all elements except target"]
    TakeScreenshot["element.screenshot()"]
    RestoreElements["element.evaluate()<br/>Restore original opacity"]
    
    UpdateElement["Update ElementAttributes:<br/>imageSrc = screenshotPath"]
    
    Element --> CheckType
    CheckType -->|"'svg'"| SvgPath
    CheckType -->|"'canvas' | 'table'"| OtherPath
    
    SvgPath --> SvgExtract
    SvgExtract --> SvgConvert
    SvgConvert --> UpdateElement
    
    OtherPath --> HideElements
    HideElements --> TakeScreenshot
    TakeScreenshot --> RestoreElements
    RestoreElements --> UpdateElement
```

**Diagram: Screenshot Capture Flow**

### SVG Conversion
For SVG elements, the system extracts the `outerHTML`, converts it to a PNG buffer using the `sharp` library, and resizes it to match the element's bounding box [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:216-235]().

### Canvas/Table Screenshots
For canvas and table elements, the system:
1. **Hide siblings**: Temporarily sets opacity to "0" on all elements except the target and its ancestors [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:168-185]().
2. **Capture screenshot**: Uses `element.screenshot()` to capture the isolated element [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:200-202]().
3. **Restore visibility**: Resets opacities to their original values [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:207-211]().

**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:147-214]()

---

## Integration with PPTX Conversion

Extracted attributes are converted to strongly-typed PPTX shape models in `convertElementAttributesToPptxSlides` [servers/nextjs/utils/pptx_models_utils.ts:55-77]():

| HTML/CSS Feature | Logic | PPTX Model |
|------------------|-------|------------|
| `<img>` or `imageSrc` | `convertToPictureBox` | `PptxPictureBoxModel` [servers/nextjs/utils/pptx_models_utils.ts:87-89]() |
| Text + Background | `convertToAutoShapeBox` | `PptxAutoShapeBoxModel` [servers/nextjs/utils/pptx_models_utils.ts:92-95]() |
| Plain Text | `convertToTextBox` | `PptxTextBoxModel` [servers/nextjs/utils/pptx_models_utils.ts:96-96]() |
| `<hr>` | `convertToConnector` | `PptxConnectorModel` [servers/nextjs/utils/pptx_models_utils.ts:99-101]() |

The `PptxPresentationCreator` then processes these models in the backend, using `PIL` (Pillow) to apply image manipulations like `clip_image`, `round_image_corners`, and `set_image_opacity` [servers/fastapi/utils/image_utils.py:8-194]() before embedding them into the final `.pptx` file [servers/fastapi/services/pptx_presentation_creator.py:55-65](). Complex text runs containing HTML formatting (e.g., bold or italic tags) are parsed into `PptxTextRunModel` lists using the `InlineHTMLToRunsParser` [servers/fastapi/services/html_to_text_runs_service.py:7-33]().

**Sources:** [servers/nextjs/utils/pptx_models_utils.ts:79-104](), [servers/fastapi/models/pptx_models.py:113-155](), [servers/fastapi/services/html_to_text_runs_service.py:55-63]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



This document provides a complete guide to Presenton's multi-provider image generation system. It covers the `ImageGenerationService` architecture, supported providers (AI, stock photos, and custom workflows), configuration management, and integration with the presentation generation pipeline.

For information about how image generation fits into the overall presentation creation process, see [Presentation Generation](#5). For details on asset management APIs, see [Asset Management API](#10.4).

---

## Overview

The image generation system provides a unified interface for generating or retrieving images from multiple providers through a strategy pattern implementation. The system supports seven providers across three categories:

| Category | Providers | Description |
|----------|-----------|-------------|
| **AI Generation** | DALL-E 3, GPT Image 1.5, Gemini Flash, NanoBanana Pro | Generate images using AI models based on text prompts |
| **Stock Photos** | Pexels, Pixabay | Retrieve existing stock photos matching search queries |
| **Custom Workflows** | ComfyUI | Execute custom ComfyUI workflows on local/remote servers |

The system is designed to:
- Abstract provider differences behind a common interface.
- Support both synchronous generation and asynchronous workflows.
- Handle configuration dynamically via `UserConfig` [servers/fastapi/models/user_config.py:5-51]().
- Provide fallback to placeholder images on failure [servers/fastapi/services/image_generation_service.py:104-105]().
- Allow quality/model selection where supported (e.g., DALL-E 3 quality) [servers/fastapi/utils/get_env.py:113-119]().

**Sources:** [servers/fastapi/services/image_generation_service.py:32-56](), [servers/fastapi/utils/get_env.py:113-119]()

---

## ImageGenerationService Architecture

### Class Structure

The `ImageGenerationService` class implements the strategy pattern to route image generation requests to the appropriate provider based on the environment state.

**Natural Language to Code Entity Space: Service Routing**
```mermaid
graph TB
    subgraph "ImageGenerationService [servers/fastapi/services/image_generation_service.py]"
        Constructor["__init__(output_directory)"]
        GetFunc["get_image_gen_func()"]
        Generate["generate_image(prompt: ImagePrompt)"]
        
        subgraph "AI Providers"
            DALLE3["generate_image_openai_dalle3()"]
            GPT15["generate_image_openai_gpt_image_1_5()"]
            GeminiFlash["generate_image_gemini_flash()"]
            NanoBanana["generate_image_nanobanana_pro()"]
        end
        
        subgraph "Stock Providers"
            Pexels["get_image_from_pexels()"]
            Pixabay["get_image_from_pixabay()"]
        end
        
        subgraph "Custom Providers"
            ComfyUI["generate_image_comfyui()"]
        end
    end
    
    subgraph "Configuration Utils [servers/fastapi/utils/image_provider.py]"
        CheckFuncs["is_xxx_selected() functions"]
    end
    
    Constructor --> GetFunc
    GetFunc --> CheckFuncs
    
    Generate --> DALLE3
    Generate --> GPT15
    Generate --> GeminiFlash
    Generate --> NanoBanana
    Generate --> Pexels
    Generate --> Pixabay
    Generate --> ComfyUI
```

The service initializes by selecting the appropriate provider function at construction time [servers/fastapi/services/image_generation_service.py:32-56](). For details, see [Image Provider Architecture](#9.1).

**Sources:** [servers/fastapi/services/image_generation_service.py:32-56](), [servers/fastapi/utils/image_provider.py:19-28]()

### Provider Selection Logic

Provider selection is determined by checking environment variables through utility functions. The backend routing logic uses these checks to assign the internal `image_gen_func`.

| Provider | Check Function |
|----------|----------------|
| OpenAI DALL-E 3 | `is_dalle3_selected()` |
| OpenAI GPT Image 1.5 | `is_gpt_image_1_5_selected()` |
| Google Gemini Flash | `is_gemini_flash_selected()` |
| Google NanoBanana Pro | `is_nanobanana_pro_selected()` |
| Pexels Stock | `is_pixels_selected()` |
| Pixabay Stock | `is_pixabay_selected()` |
| ComfyUI | `is_comfyui_selected()` |

**Sources:** [servers/fastapi/utils/image_provider.py:19-28](), [servers/fastapi/services/image_generation_service.py:38-56]()

---

## Image Generation Workflow

The main `generate_image()` method orchestrates the complete generation workflow.

```mermaid
flowchart TB
    Start["generate_image(prompt: ImagePrompt)"]
    
    CheckDisabled{"is_image_generation_disabled() [Line 69]"}
    CheckFunc{"self.image_gen_func exists? [Line 73]"}
    
    IsStock{"is_stock_provider_selected() [Line 83]"}
    
    BuildPrompt["prompt.get_image_prompt(with_theme) [Line 77]"]
    
    CallProvider["await self.image_gen_func(image_prompt, output_directory)"]
    CallStock["await self.image_gen_func(image_prompt)"]
    
    CheckPath{"image_path starts with http? [Line 90]"}
    
    ReturnURL["Return string URL"]
    ReturnAsset["Return ImageAsset object [Line 93]"]
    ReturnPlaceholder["Return '/static/images/placeholder.jpg' [Line 105]"]
    
    Start --> CheckDisabled
    CheckDisabled -->|True| ReturnPlaceholder
    CheckDisabled -->|False| CheckFunc
    CheckFunc -->|None| ReturnPlaceholder
    CheckFunc -->|Exists| BuildPrompt
    
    BuildPrompt --> IsStock
    IsStock -->|True| CallStock
    IsStock -->|False| CallProvider
    
    CallStock --> CheckPath
    CallProvider --> CheckPath
    
    CheckPath -->|Yes| ReturnURL
    CheckPath -->|No| ReturnAsset
```

**Sources:** [servers/fastapi/services/image_generation_service.py:61-105]()

---

## AI Image Providers

AI providers generate images based on text prompts using models from OpenAI or Google.

- **OpenAI**: Supports `dall-e-3` and `gpt-image-1.5`. Implementation uses `AsyncOpenAI` [servers/fastapi/services/image_generation_service.py:107-122]().
- **Google**: Supports `gemini-2.5-flash-image-preview` and `gemini-3-pro-image-preview`. Implementation uses `genai.Client` [servers/fastapi/services/image_generation_service.py:144-167]().

For details, see [AI Image Providers](#9.2).

**Sources:** [servers/fastapi/services/image_generation_service.py:107-183]()

---

## Stock Image Providers

Stock providers retrieve existing photos matching a search query.

- **Pexels**: Uses `https://api.pexels.com/v1/search` with `PEXELS_API_KEY` [servers/fastapi/services/image_generation_service.py:185-193]().
- **Pixabay**: Uses `https://pixabay.com/api/` with `PIXABAY_API_KEY` [servers/fastapi/services/image_generation_service.py:195-202]().

For details, see [Stock Image Providers](#9.3).

**Sources:** [servers/fastapi/services/image_generation_service.py:185-202]()

---

## ComfyUI Integration

ComfyUI integration allows executing custom local/remote workflows.

- **Workflow Injection**: The system searches for a node titled `"Input Prompt"` to inject the prompt.
- **Execution**: Submits via `/prompt` endpoint and polls `/history/{prompt_id}` for completion.

For details, see [ComfyUI Integration](#9.4).

**Sources:** [servers/fastapi/services/image_generation_service.py:54-55](), [servers/fastapi/utils/model_availability.py:147-153]()

---

## Configuration & UI

### Configuration Management

The system manages configuration through environment variables. The backend uses environment getters to retrieve settings like API keys and quality levels [servers/fastapi/utils/get_env.py:72-119](). During CI/CD testing, image generation is typically disabled to save costs [ .github/workflows/test-all.yml:58-58]().

**Natural Language to Code Entity Space: Configuration Mapping**
```mermaid
graph LR
    subgraph "Frontend [servers/nextjs/components/LLMSelection.tsx]"
        UI["LLMProviderSelection component"]
        Validate["getLLMConfigValidationError()"]
    end
    
    subgraph "API [servers/nextjs/app/api/user-config/route.ts]"
        POST["POST /api/user-config"]
    end
    
    subgraph "Backend [servers/fastapi/utils/get_env.py]"
        GetPexels["get_pexels_api_key_env()"]
        GetDalle["get_dall_e_3_quality_env()"]
        GetComfy["get_comfyui_url_env()"]
    end
    
    UI --> Validate
    Validate --> POST
    POST --> GetPexels
    POST --> GetDalle
    POST --> GetComfy
```

**Sources:** [servers/fastapi/utils/get_env.py:72-119](), [.github/workflows/test-all.yml:58-58]()

### Frontend UI

The `LLMProviderSelection` component provides the interface for provider selection.

- **Validation**: `getLLMConfigValidationError` ensures required keys (e.g., `OPENAI_API_KEY` for DALL-E 3) are present before allowing the configuration to be saved.
- **Auto-selection**: Changing the text provider (LLM) triggers an auto-selection of a compatible image provider. For example, selecting OpenAI as an LLM defaults the image provider to `gpt-image-1.5`.

**Sources:** [servers/fastapi/utils/get_env.py:72-119](), [.github/ISSUE_TEMPLATE/bug_report.yml:98-110]()

---

# Page: Image Provider Architecture

# Image Provider Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the multi-provider image generation architecture in Presenton. It covers the `ImageGenerationService` class, provider selection logic, configuration management, and the integration between backend and frontend. For information about how images are used during presentation generation, see [Asset Generation](5.5). For details about image processing during PPTX export, see [Image Processing](8.5).

---

## Architecture Overview

The image provider system uses a **strategy pattern** to route image generation requests to different providers based on user configuration. The system supports both AI-generated images and stock photo services.

### Component Architecture Diagram

```mermaid
graph TB
    subgraph "Backend Service Layer [servers/fastapi/services/image_generation_service.py]"
        IGS["ImageGenerationService"]
        IGS_init["__init__(output_directory)"]
        IGS_gen["generate_image(prompt)"]
        IGS_getfunc["get_image_gen_func()"]
    end
    
    subgraph "Provider Selection [servers/fastapi/utils/image_provider.py]"
        ProviderUtils["image_provider.py"]
        is_dalle3["is_dalle3_selected()"]
        is_gpt15["is_gpt_image_1_5_selected()"]
        is_gemini["is_gemini_flash_selected()"]
        is_nano["is_nanobanana_pro_selected()"]
        is_pexels["is_pixels_selected()"]
        is_pixabay["is_pixabay_selected()"]
        is_comfy["is_comfyui_selected()"]
        is_disabled["is_image_generation_disabled()"]
        get_provider["get_selected_image_provider()"]
    end
    
    subgraph "Provider Implementations [servers/fastapi/services/image_generation_service.py]"
        DALLE3["generate_image_openai_dalle3()"]
        GPT15["generate_image_openai_gpt_image_1_5()"]
        GeminiFlash["generate_image_gemini_flash()"]
        NanoBanana["generate_image_nanobanana_pro()"]
        Pexels["get_image_from_pexels()"]
        Pixabay["get_image_from_pixabay()"]
        ComfyUI["generate_image_comfyui()"]
    end
    
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>IMAGE_PROVIDER"]
        UserConfig["user_config.json"]
        GetEnv["get_env.py [servers/fastapi/utils/get_env.py]"]
    end
    
    IGS_init --> IGS_getfunc
    IGS_getfunc --> ProviderUtils
    IGS_gen --> IGS_getfunc
    
    ProviderUtils --> get_provider
    get_provider --> GetEnv
    GetEnv --> EnvVars
    GetEnv --> UserConfig
    
    IGS_getfunc --> is_disabled
    IGS_getfunc --> is_dalle3
    IGS_getfunc --> is_gpt15
    IGS_getfunc --> is_gemini
    IGS_getfunc --> is_nano
    IGS_getfunc --> is_pexels
    IGS_getfunc --> is_pixabay
    IGS_getfunc --> is_comfy
    
    is_dalle3 -.->|returns| DALLE3
    is_gpt15 -.->|returns| GPT15
    is_gemini -.->|returns| GeminiFlash
    is_nano -.->|returns| NanoBanana
    is_pexels -.->|returns| Pexels
    is_pixabay -.->|returns| Pixabay
    is_comfy -.->|returns| ComfyUI
```

**Sources:** [servers/fastapi/services/image_generation_service.py:32-57](), [servers/fastapi/utils/image_provider.py:1-51]()

---

## ImageGenerationService Class

The `ImageGenerationService` class is the central orchestrator for all image generation operations. It is instantiated with an output directory and determines the appropriate provider at initialization time.

### Core Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(output_directory)` | Initialize service, determine provider function | None |
| `get_image_gen_func()` | Select image generation function based on configuration | Callable or None |
| `generate_image(prompt)` | Generate/fetch image using selected provider | str (path/URL) or ImageAsset |
| `is_stock_provider_selected()` | Check if stock photo provider is selected | bool |

**Sources:** [servers/fastapi/services/image_generation_service.py:32-106]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant Client
    participant IGS as ImageGenerationService
    participant Provider as image_provider.py
    participant Env as get_env.py
    
    Client->>IGS: __init__(output_directory)
    IGS->>Provider: is_image_generation_disabled()
    Provider->>Env: get_disable_image_generation_env()
    Env-->>Provider: "false" or None
    Provider-->>IGS: False
    
    IGS->>IGS: get_image_gen_func()
    IGS->>Provider: is_pixabay_selected()
    Provider->>Env: get_image_provider_env()
    Env-->>Provider: "pixabay"
    Provider-->>IGS: True
    
    IGS->>IGS: image_gen_func = get_image_from_pixabay
    IGS-->>Client: ImageGenerationService instance
```

**Sources:** [servers/fastapi/services/image_generation_service.py:33-36](), [servers/fastapi/utils/image_provider.py:9-50]()

---

## Supported Image Providers

The system supports seven image providers, each with different capabilities and requirements:

| Provider | Type | Quality Settings | API Key Required | Description |
|----------|------|------------------|------------------|-------------|
| `dall-e-3` | AI Generation | standard, hd | OPENAI_API_KEY | OpenAI's DALL-E 3 model |
| `gpt-image-1.5` | AI Generation | low, medium, high | OPENAI_API_KEY | OpenAI's GPT Image 1.5 model |
| `gemini_flash` | AI Generation | None | GOOGLE_API_KEY | Google's Gemini 2.5 Flash Image Preview |
| `nanobanana_pro` | AI Generation | None | GOOGLE_API_KEY | Google's Gemini 3 Pro Image Preview |
| `pexels` | Stock Photos | None | PEXELS_API_KEY | Pexels stock photo API |
| `pixabay` | Stock Photos | None | PIXABAY_API_KEY | Pixabay stock photo API |
| `comfyui` | AI Generation | Custom workflow | COMFYUI_URL, COMFYUI_WORKFLOW | Local ComfyUI server |

**Sources:** [servers/nextjs/utils/providerConstants.ts:29-93](), [servers/fastapi/enums/image_provider.py:1-12]()

---

## Provider Selection Logic

Provider selection follows a conditional chain pattern implemented in `get_image_gen_func()`:

```mermaid
flowchart TD
    Start["get_image_gen_func()"]
    CheckDisabled{"is_image_generation_disabled()"}
    CheckPixabay{"is_pixabay_selected()"}
    CheckPexels{"is_pixels_selected()"}
    CheckGemini{"is_gemini_flash_selected()"}
    CheckNano{"is_nanobanana_pro_selected()"}
    CheckDalle3{"is_dalle3_selected()"}
    CheckGPT15{"is_gpt_image_1_5_selected()"}
    CheckComfy{"is_comfyui_selected()"}
    
    ReturnNone["return None"]
    ReturnPixabay["return get_image_from_pixabay"]
    ReturnPexels["return get_image_from_pexels"]
    ReturnGemini["return generate_image_gemini_flash"]
    ReturnNano["return generate_image_nanobanana_pro"]
    ReturnDalle3["return generate_image_openai_dalle3"]
    ReturnGPT15["return generate_image_openai_gpt_image_1_5"]
    ReturnComfy["return generate_image_comfyui"]
    
    Start --> CheckDisabled
    CheckDisabled -->|Yes| ReturnNone
    CheckDisabled -->|No| CheckPixabay
    CheckPixabay -->|Yes| ReturnPixabay
    CheckPixabay -->|No| CheckPexels
    CheckPexels -->|Yes| ReturnPexels
    CheckPexels -->|No| CheckGemini
    CheckGemini -->|Yes| ReturnGemini
    CheckGemini -->|No| CheckNano
    CheckNano -->|Yes| ReturnNano
    CheckNano -->|No| CheckDalle3
    CheckDalle3 -->|Yes| ReturnDalle3
    CheckDalle3 -->|No| CheckGPT15
    CheckGPT15 -->|Yes| ReturnGPT15
    CheckGPT15 -->|No| CheckComfy
    CheckComfy -->|Yes| ReturnComfy
    CheckComfy -->|No| ReturnNone
```

**Sources:** [servers/fastapi/services/image_generation_service.py:38-56]()

### Provider Detection Functions

Each provider has a dedicated detection function in `servers/fastapi/utils/image_provider.py`:

- `is_image_generation_disabled()` - Checks `DISABLE_IMAGE_GENERATION` environment variable [servers/fastapi/utils/image_provider.py:9-10]()
- `is_pixels_selected()` - Returns `True` if `IMAGE_PROVIDER == "pexels"` [servers/fastapi/utils/image_provider.py:13-14]()
- `is_pixabay_selected()` - Returns `True` if `IMAGE_PROVIDER == "pixabay"` [servers/fastapi/utils/image_provider.py:17-18]()
- `is_gemini_flash_selected()` - Returns `True` if `IMAGE_PROVIDER == "gemini_flash"` [servers/fastapi/utils/image_provider.py:21-22]()
- `is_nanobanana_pro_selected()` - Returns `True` if `IMAGE_PROVIDER == "nanobanana_pro"` [servers/fastapi/utils/image_provider.py:25-26]()
- `is_dalle3_selected()` - Returns `True` if `IMAGE_PROVIDER == "dall-e-3"` [servers/fastapi/utils/image_provider.py:29-30]()
- `is_gpt_image_1_5_selected()` - Returns `True` if `IMAGE_PROVIDER == "gpt-image-1.5"` [servers/fastapi/utils/image_provider.py:33-34]()
- `is_comfyui_selected()` - Returns `True` if `IMAGE_PROVIDER == "comfyui"` [servers/fastapi/utils/image_provider.py:37-38]()

All functions call `get_selected_image_provider()` which reads `IMAGE_PROVIDER` from environment variables and returns an `ImageProvider` enum value [servers/fastapi/utils/image_provider.py:41-50]().

---

## Configuration Management

Configuration follows a hierarchical system with environment variables as the base and `user_config.json` as an override when `CAN_CHANGE_KEYS != "false"`.

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "Frontend Configuration [servers/nextjs/components/LLMSelection.tsx]"
        UI["LLMSelection Component"]
        ProviderSelect["ImageSelectionConfig Component"]
        QualitySelect["Quality Selector"]
        ApiKeyInput["API Key Input"]
    end
    
    subgraph "API Layer [servers/nextjs/app/api/user-config/route.ts]"
        UserConfigRoute["/api/user-config (POST)"]
        ValidateConfig["getLLMConfigValidationError() [servers/nextjs/utils/storeHelpers.ts]"]
    end
    
    subgraph "Backend Configuration [servers/fastapi/utils/user_config.py]"
        LoadConfig["get_user_config()"]
        UpdateEnv["update_env_with_user_config()"]
    end
    
    subgraph "Storage"
        UserConfigJSON["user_config.json"]
        EnvVars["os.environ"]
    end
    
    subgraph "Backend Usage"
        IGSInit["ImageGenerationService.__init__()"]
        ProviderCheck["image_provider.py functions"]
        GetEnv["get_env.py functions"]
    end
    
    UI --> ProviderSelect
    UI --> QualitySelect
    UI --> ApiKeyInput
    
    ProviderSelect --> UserConfigRoute
    QualitySelect --> UserConfigRoute
    ApiKeyInput --> UserConfigRoute
    
    UserConfigRoute --> ValidateConfig
    ValidateConfig --> UserConfigJSON
    
    LoadConfig --> UserConfigJSON
    LoadConfig --> UpdateEnv
    UpdateEnv --> EnvVars
    
    IGSInit --> ProviderCheck
    ProviderCheck --> GetEnv
    GetEnv --> EnvVars
```

**Sources:** [servers/nextjs/app/api/user-config/route.ts:29-102](), [servers/fastapi/utils/user_config.py:71-136](), [servers/fastapi/utils/user_config.py:139-174]()

### Environment Variables

The following environment variables control image provider behavior:

| Variable | Purpose | Example Values |
|----------|---------|----------------|
| `IMAGE_PROVIDER` | Selects image provider | `"dall-e-3"`, `"pexels"`, `"comfyui"` |
| `DISABLE_IMAGE_GENERATION` | Disables all image generation | `"true"`, `"false"` |
| `OPENAI_API_KEY` | API key for DALL-E 3 and GPT Image 1.5 | `"sk-..."` |
| `GOOGLE_API_KEY` | API key for Gemini Flash and NanoBanana Pro | `"AIza..."` |
| `PEXELS_API_KEY` | API key for Pexels | `"..."` |
| `PIXABAY_API_KEY` | API key for Pixabay | `"..."` |
| `COMFYUI_URL` | ComfyUI server URL | `"http://127.0.0.1:8188"` |
| `COMFYUI_WORKFLOW` | ComfyUI workflow JSON | `"{...}"` |
| `DALL_E_3_QUALITY` | Quality setting for DALL-E 3 | `"standard"`, `"hd"` |
| `GPT_IMAGE_1_5_QUALITY` | Quality setting for GPT Image 1.5 | `"low"`, `"medium"`, `"high"` |

**Sources:** [servers/fastapi/utils/get_env.py:72-120]()

### User Config Model

The `UserConfig` Pydantic model defines the structure for `user_config.json`:

```python
class UserConfig(BaseModel):
    DISABLE_IMAGE_GENERATION: Optional[bool] = None
    IMAGE_PROVIDER: Optional[str] = None
    PEXELS_API_KEY: Optional[str] = None
    PIXABAY_API_KEY: Optional[str] = None
    COMFYUI_URL: Optional[str] = None
    COMFYUI_WORKFLOW: Optional[str] = None
    DALL_E_3_QUALITY: Optional[str] = None
    GPT_IMAGE_1_5_QUALITY: Optional[str] = None
```

**Sources:** [servers/fastapi/models/user_config.py:29-42]()

---

## Stock vs AI Providers

The system distinguishes between stock photo providers and AI generation providers, affecting prompt construction and return types:

### Prompt Construction

```mermaid
graph LR
    GenerateImage["generate_image(prompt: ImagePrompt) [servers/fastapi/services/image_generation_service.py]"]
    CheckStock{"is_stock_provider_selected()"}
    WithoutTheme["prompt.get_image_prompt(with_theme=False)"]
    WithTheme["prompt.get_image_prompt(with_theme=True)"]
    StockProvider["Stock Provider Function"]
    AIProvider["AI Provider Function"]
    
    GenerateImage --> CheckStock
    CheckStock -->|Yes| WithoutTheme
    CheckStock -->|No| WithTheme
    WithoutTheme --> StockProvider
    WithTheme --> AIProvider
```

**Stock providers** (Pexels, Pixabay) use simple keyword-based prompts without theme information, as they search existing photos [servers/fastapi/services/image_generation_service.py:77-79](). **AI providers** include theme context for better style consistency [servers/fastapi/services/image_generation_service.py:86-88]().

### Return Type Handling

Stock providers return direct URLs to hosted images [servers/fastapi/services/image_generation_service.py:90-91](). AI providers save images locally and return `ImageAsset` objects [servers/fastapi/services/image_generation_service.py:93-100]().

---

## Provider-Specific Implementations

### OpenAI Providers (DALL-E 3, GPT Image 1.5)

Both OpenAI providers share a common implementation `generate_image_openai` [servers/fastapi/services/image_generation_service.py:107-122]():

- **DALL-E 3**: Uses `dall-e-3` model and quality from `get_dall_e_3_quality_env()` [servers/fastapi/services/image_generation_service.py:124-132]().
- **GPT Image 1.5**: Uses `gpt-image-1.5` model and quality from `get_gpt_image_1_5_quality_env()` [servers/fastapi/services/image_generation_service.py:134-142]().

### Google Providers (Gemini Flash, NanoBanana Pro)

Google providers use the `genai` client in `_generate_image_google` [servers/fastapi/services/image_generation_service.py:144-167]():

- **Gemini Flash**: Uses `gemini-2.5-flash-image-preview` [servers/fastapi/services/image_generation_service.py:169-175]().
- **NanoBanana Pro**: Uses `gemini-3-pro-image-preview` [servers/fastapi/services/image_generation_service.py:177-183]().

### Stock Photo Providers (Pexels, Pixabay)

- **Pexels**: Fetches images from `https://api.pexels.com/v1/search` using `PEXELS_API_KEY` [servers/fastapi/services/image_generation_service.py:185-193]().
- **Pixabay**: Fetches images from `https://pixabay.com/api/` using `PIXABAY_API_KEY` [servers/fastapi/services/image_generation_service.py:195-202]().

### ComfyUI Provider

ComfyUI integration enables local workflows [servers/fastapi/services/image_generation_service.py:54-55](). The service submits prompts to the ComfyUI API and polls for the generated asset [servers/fastapi/utils/model_availability.py:147-154]().

---

## Frontend Configuration UI

The `LLMProviderSelection` component provides the user interface for configuring image providers [servers/nextjs/components/LLMSelection.tsx:40-44]().

### Provider Selection Logic

The UI automatically selects an appropriate image provider when the LLM provider changes in `changeProvider` [servers/nextjs/utils/providerUtils.ts:69-85]():
- `openai` LLM defaults to `gpt-image-1.5` [servers/nextjs/utils/providerUtils.ts:76-77]().
- `google` LLM defaults to `gemini_flash` [servers/nextjs/utils/providerUtils.ts:78-79]().
- Others default to `pexels` [servers/nextjs/utils/providerUtils.ts:80-81]().

### Validation Logic

The `getLLMConfigValidationError` function validates image provider configuration [servers/nextjs/utils/storeHelpers.ts:12-111]():
- Checks for API keys based on `IMAGE_PROVIDER` [servers/nextjs/utils/storeHelpers.ts:69-107]().
- Validates ComfyUI URL if selected [servers/nextjs/utils/storeHelpers.ts:100-104]().

---

## Error Handling and Fallbacks

When image generation fails or is disabled, the system returns a placeholder path `/static/images/placeholder.jpg` [servers/fastapi/services/image_generation_service.py:71, 75, 105]().

**Sources:**
- [servers/fastapi/services/image_generation_service.py:32-202]()
- [servers/fastapi/utils/image_provider.py:1-51]()
- [servers/fastapi/utils/get_env.py:72-120]()
- [servers/nextjs/components/LLMSelection.tsx:40-220]()
- [servers/nextjs/utils/providerUtils.ts:69-85]()
- [servers/nextjs/utils/storeHelpers.ts:12-111]()
- [servers/fastapi/models/user_config.py:29-42]()
- [servers/nextjs/utils/providerConstants.ts:29-93]()

---

# Page: AI Image Providers

# AI Image Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This document covers the four AI-powered image generation providers integrated into Presenton: DALL-E 3, GPT Image 1.5, Gemini Flash, and NanoBanana Pro. These providers use large language models to generate custom images from text prompts during presentation creation. For stock photo providers (Pexels, Pixabay), see [Stock Image Providers](9.3). For local image generation via ComfyUI, see [ComfyUI Integration](9.4). For the overall image generation architecture and provider selection logic, see [Image Provider Architecture](9.1).

---

## Overview

Presenton supports four AI image generation providers, each accessed via their respective APIs. The `ImageGenerationService` class routes image generation requests to the selected provider based on environment configuration.

### Supported Providers

| Provider | Model | API | Quality Options | Notes |
|----------|-------|-----|-----------------|-------|
| **DALL-E 3** | `dall-e-3` | OpenAI API | `standard`, `hd` | OpenAI's flagship image model, high quality |
| **GPT Image 1.5** | `gpt-image-1.5` | OpenAI API | `low`, `medium`, `high` | Faster and more cost-effective than DALL-E 3 |
| **Gemini Flash** | `gemini-2.5-flash-image-preview` | Google GenAI API | None | Google's fast image generation model |
| **NanoBanana Pro** | `gemini-3-pro-image-preview` | Google GenAI API | None | Google's advanced image generation model |

**Sources:** `ImageGenerationService` model selection [servers/fastapi/services/image_generation_service.py:124-183](), Provider Enums [servers/fastapi/enums/image_provider.py:3-12](), Frontend Constants [servers/nextjs/utils/providerConstants.ts:48-83]()

---

## Provider Selection Flow

```mermaid
flowchart TB
    GetFunc["ImageGenerationService.get_image_gen_func()"]
    CheckDisabled{"is_image_generation_disabled()"}
    CheckPixabay{"is_pixabay_selected()"}
    CheckPexels{"is_pixels_selected()"}
    CheckGeminiFlash{"is_gemini_flash_selected()"}
    CheckNanobanana{"is_nanobanana_pro_selected()"}
    CheckDalle3{"is_dalle3_selected()"}
    CheckGptImage{"is_gpt_image_1_5_selected()"}
    CheckComfyUI{"is_comfyui_selected()"}
    
    ReturnNone["Return None"]
    ReturnPixabay["get_image_from_pixabay"]
    ReturnPexels["get_image_from_pexels"]
    ReturnGeminiFlash["generate_image_gemini_flash"]
    ReturnNanobanana["generate_image_nanobanana_pro"]
    ReturnDalle3["generate_image_openai_dalle3"]
    ReturnGptImage["generate_image_openai_gpt_image_1_5"]
    ReturnComfyUI["generate_image_comfyui"]
    
    GetFunc --> CheckDisabled
    CheckDisabled -->|True| ReturnNone
    CheckDisabled -->|False| CheckPixabay
    CheckPixabay -->|True| ReturnPixabay
    CheckPixabay -->|False| CheckPexels
    CheckPexels -->|True| ReturnPexels
    CheckPexels -->|False| CheckGeminiFlash
    CheckGeminiFlash -->|True| ReturnGeminiFlash
    CheckGeminiFlash -->|False| CheckNanobanana
    CheckNanobanana -->|True| ReturnNanobanana
    CheckNanobanana -->|False| CheckDalle3
    CheckDalle3 -->|True| ReturnDalle3
    CheckDalle3 -->|False| CheckGptImage
    CheckGptImage -->|True| ReturnGptImage
    CheckGptImage -->|False| CheckComfyUI
    CheckComfyUI -->|True| ReturnComfyUI
    CheckComfyUI -->|False| ReturnNone
```

**Diagram: Provider Selection Logic in `get_image_gen_func()`**

The method `get_image_gen_func()` determines which image generation function to use based on environment variables. Each provider has a corresponding detection function in `utils/image_provider.py` that checks the `IMAGE_PROVIDER` environment variable.

**Sources:** Routing logic [servers/fastapi/services/image_generation_service.py:38-56](), Provider detection utilities [servers/fastapi/utils/image_provider.py:19-28]()

---

## Configuration

### Environment Variables

AI image providers are configured via environment variables or `user_config.json` (if `CAN_CHANGE_KEYS=true`).

| Variable | Purpose | Used By | Example |
|----------|---------|---------|---------|
| `IMAGE_PROVIDER` | Selects active provider | All | `dall-e-3`, `gpt-image-1.5`, `gemini_flash`, `nanobanana_pro` |
| `OPENAI_API_KEY` | OpenAI authentication | DALL-E 3, GPT Image 1.5 | `sk-proj-...` |
| `GOOGLE_API_KEY` | Google authentication | Gemini Flash, NanoBanana Pro | `AIza...` |
| `DALL_E_3_QUALITY` | DALL-E 3 quality setting | DALL-E 3 | `standard` or `hd` |
| `GPT_IMAGE_1_5_QUALITY` | GPT Image 1.5 quality | GPT Image 1.5 | `low`, `medium`, or `high` |
| `DISABLE_IMAGE_GENERATION` | Disables all image generation | All | `true` or `false` |

**Sources:** Environment variable loading [servers/fastapi/utils/get_env.py:76-119](), LLM Config types [servers/nextjs/types/llm_config.ts:1-50](), API config updates [servers/nextjs/app/api/user-config/route.ts:59-73]()

### Frontend Configuration UI

```mermaid
graph TB
    subgraph "LLMProviderSelection_Component"
        ToggleSwitch["DISABLE_IMAGE_GENERATION_Switch"]
        ProviderSelect["IMAGE_PROVIDER_Select"]
        QualitySelector["Quality_Selector"]
        ApiKeyInput["API_Key_Input"]
    end
    
    subgraph "IMAGE_PROVIDERS_Constants"
        DalleE3["IMAGE_PROVIDERS['dall-e-3']"]
        GptImage["IMAGE_PROVIDERS['gpt-image-1.5']"]
        GeminiFlash["IMAGE_PROVIDERS['gemini_flash']"]
        NanobananaProConfig["IMAGE_PROVIDERS['nanobanana_pro']"]
    end
    
    subgraph "Quality_Options"
        DalleQuality["DALLE_3_QUALITY_OPTIONS"]
        GptQuality["GPT_IMAGE_1_5_QUALITY_OPTIONS"]
    end
    
    ProviderSelect --> DalleE3
    ProviderSelect --> GptImage
    ProviderSelect --> GeminiFlash
    ProviderSelect --> NanobananaProConfig
    
    DalleE3 --> DalleQuality
    GptImage --> GptQuality
    
    QualitySelector --> DalleQuality
    QualitySelector --> GptQuality
    
    ApiKeyInput --> OpenAIKey["OPENAI_API_KEY"]
    ApiKeyInput --> GoogleKey["GOOGLE_API_KEY"]
```

**Diagram: Frontend Configuration Components**

The `LLMProviderSelection` component handles image provider configuration. When a user selects an AI provider, the UI conditionally renders quality selectors and API key inputs based on the provider's requirements.

**Sources:** UI component implementation [servers/nextjs/components/LLMSelection.tsx:40-222](), Configuration constants [servers/nextjs/utils/providerConstants.ts:29-93]()

---

## OpenAI Providers

### Shared Implementation

Both DALL-E 3 and GPT Image 1.5 use the shared `generate_image_openai()` method, which handles authentication, API calls, and image decoding.

```mermaid
flowchart LR
    GenerateDalle3["generate_image_openai_dalle3()"]
    GenerateGptImage["generate_image_openai_gpt_image_1_5()"]
    BaseMethod["generate_image_openai()"]
    
    OpenAIClient["AsyncOpenAI()"]
    ImagesGenerate["client.images.generate()"]
    SaveImage["Save_base64_decoded_PNG"]
    
    GenerateDalle3 --> BaseMethod
    GenerateGptImage --> BaseMethod
    
    BaseMethod --> OpenAIClient
    OpenAIClient --> ImagesGenerate
    ImagesGenerate --> SaveImage
```

**Diagram: OpenAI Image Generation Flow**

**Sources:** OpenAI base implementation [servers/fastapi/services/image_generation_service.py:107-142]()

### DALL-E 3

**Model:** `dall-e-3`  
**Method:** `generate_image_openai_dalle3()`  
**Location:** [servers/fastapi/services/image_generation_service.py:124-132]()

#### Implementation Details

DALL-E 3 is invoked with the model identifier `dall-e-3`. It supports `standard` and `hd` quality settings.

**Key Characteristics:**
- Uses OpenAI's `AsyncOpenAI` client [servers/fastapi/services/image_generation_service.py:110]().
- Supports quality levels: `standard` and `hd` [servers/nextjs/utils/providerConstants.ts:137-148]().
- Default quality: `standard` (if not configured) [servers/fastapi/services/image_generation_service.py:131]().
- Response format: `b64_json` (base64-encoded image data) [servers/fastapi/services/image_generation_service.py:116]().
- Output format: PNG at 1024x1024 resolution [servers/fastapi/services/image_generation_service.py:117-119]().

**Sources:** OpenAI logic [servers/fastapi/services/image_generation_service.py:107-132](), Quality options [servers/nextjs/utils/providerConstants.ts:137-148]()

---

### GPT Image 1.5

**Model:** `gpt-image-1.5`  
**Method:** `generate_image_openai_gpt_image_1_5()`  
**Location:** [servers/fastapi/services/image_generation_service.py:134-142]()

#### Implementation Details

GPT Image 1.5 is a cost-effective alternative to DALL-E 3, using the `gpt-image-1.5` model identifier.

**Key Characteristics:**
- Three quality levels: `low`, `medium`, `high` [servers/nextjs/utils/providerConstants.ts:150-166]().
- Default quality: `medium` (if not configured) [servers/fastapi/services/image_generation_service.py:141]().
- Uses `AsyncOpenAI` client but omits `b64_json` format for this specific model [servers/fastapi/services/image_generation_service.py:116]().

**Sources:** GPT Image implementation [servers/fastapi/services/image_generation_service.py:134-142](), Frontend quality constants [servers/nextjs/utils/providerConstants.ts:150-166]()

---

## Google Providers

### Shared Implementation

Both Gemini Flash and NanoBanana Pro use the shared `_generate_image_google()` method, which handles Google GenAI API calls and image extraction.

```mermaid
flowchart LR
    GenerateGemini["generate_image_gemini_flash()"]
    GenerateNanobanana["generate_image_nanobanana_pro()"]
    BaseMethod["_generate_image_google()"]
    
    GenAIClient["genai.Client()"]
    GenerateContent["client.models.generate_content()"]
    ExtractImage["Extract_inline_data"]
    SaveImage["image.save()"]
    
    GenerateGemini --> BaseMethod
    GenerateNanobanana --> BaseMethod
    
    BaseMethod --> GenAIClient
    GenAIClient --> GenerateContent
    GenerateContent --> ExtractImage
    ExtractImage --> SaveImage
```

**Diagram: Google Image Generation Flow**

**Sources:** Google shared logic [servers/fastapi/services/image_generation_service.py:144-183]()

### Gemini Flash

**Model:** `gemini-2.5-flash-image-preview`  
**Method:** `generate_image_gemini_flash()`  
**Location:** [servers/fastapi/services/image_generation_service.py:169-175]()

#### Implementation Details

Gemini Flash provides fast image generation using Google's preview models.

**Key Characteristics:**
- Uses Google GenAI SDK (`genai.Client`) [servers/fastapi/services/image_generation_service.py:148]().
- Synchronous generation wrapped in `asyncio.to_thread()` [servers/fastapi/services/image_generation_service.py:149-153]().
- Output format: JPEG (`.jpg` extension) [servers/fastapi/services/image_generation_service.py:159]().

**Sources:** Gemini Flash specific logic [servers/fastapi/services/image_generation_service.py:144-175]()

---

### NanoBanana Pro

**Model:** `gemini-3-pro-image-preview`  
**Method:** `generate_image_nanobanana_pro()`  
**Location:** [servers/fastapi/services/image_generation_service.py:177-183]()

#### Implementation Details

NanoBanana Pro is Google's advanced image generation model integrated into the pipeline.

**Key Characteristics:**
- Uses same base implementation as Gemini Flash (`_generate_image_google`) [servers/fastapi/services/image_generation_service.py:181]().
- Output format: JPEG (`.jpg` extension) [servers/fastapi/services/image_generation_service.py:159]().
- Requires `GOOGLE_API_KEY` [servers/nextjs/utils/storeHelpers.ts:95-99]().

**Sources:** NanoBanana implementation [servers/fastapi/services/image_generation_service.py:144-183](), Google configuration constants [servers/nextjs/utils/providerConstants.ts:75-83]()

---

## Image Generation Request Flow

```mermaid
sequenceDiagram
    participant UI as "ImageEditor_Component"
    participant API as "PresentationGenerationApi"
    participant Service as "ImageGenerationService"
    participant Provider as "AI_Provider_API"
    participant FS as "File_System"
    
    UI->>API: generateImage({prompt})
    API->>Service: generate_image(ImagePrompt)
    Service->>Service: Check if disabled
    Service->>Service: Get image_gen_func()
    Service->>Service: Build prompt (with theme)
    
    alt OpenAI Provider
        Service->>Provider: client.images.generate()
        Provider-->>Service: b64_json
        Service->>FS: Write PNG to output_directory
    else Google Provider
        Service->>Provider: client.models.generate_content()
        Provider-->>Service: candidates[0].content.parts
        Service->>FS: Save JPG to output_directory
    end
    
    Service-->>API: ImageAsset path
    API-->>UI: response (image URL)
```

**Diagram: End-to-End Image Generation Request Flow**

**Key Steps:**

1. **Prompt Construction:** `ImagePrompt.get_image_prompt(with_theme=True)` builds the full prompt including theme context [servers/fastapi/services/image_generation_service.py:77-79]().
2. **Provider Routing:** `generate_image` routes to the specific provider function (e.g., `generate_image_openai_dalle3`) [servers/fastapi/services/image_generation_service.py:86-88]().
3. **File Saving:** Images are saved to the `output_directory` with a unique UUID [servers/fastapi/services/image_generation_service.py:119-122]().
4. **Response:** Returns an `ImageAsset` containing the local path [servers/fastapi/services/image_generation_service.py:93-100]().

**Sources:** `generate_image` method flow [servers/fastapi/services/image_generation_service.py:61-105]()

---

## Error Handling

### Placeholder Fallback

When image generation fails or is disabled, the system returns a placeholder image path instead of failing the generation pipeline.

```python
if self.is_image_generation_disabled:
    print("Image generation is disabled. Using placeholder image.")
    return "/static/images/placeholder.jpg"

# ... logic ...

except Exception as e:
    print(f"Error generating image: {e}")
    return "/static/images/placeholder.jpg"
```

**Location:** Fallback logic [servers/fastapi/services/image_generation_service.py:69-71, 103-105]()

### Validation

The system validates availability of models and API keys before starting generation in `check_llm_and_image_provider_api_or_model_availability` [servers/fastapi/utils/model_availability.py:39-154](). On the frontend, `getLLMConfigValidationError` ensures required keys are present for the selected provider [servers/nextjs/utils/storeHelpers.ts:12-111]().

**Sources:** Service validation [servers/fastapi/services/image_generation_service.py:61-105](), Model availability check [servers/fastapi/utils/model_availability.py:116-146](), Frontend config validation [servers/nextjs/utils/storeHelpers.ts:80-99]()

---

## API Key Management

### Shared API Keys

AI image providers share API keys with their respective LLM providers where applicable.

| Image Provider | Required API Key | Associated LLM Provider |
|----------------|------------------|-------------------------|
| DALL-E 3 | `OPENAI_API_KEY` | OpenAI |
| GPT Image 1.5 | `OPENAI_API_KEY` | OpenAI |
| Gemini Flash | `GOOGLE_API_KEY` | Google |
| NanoBanana Pro | `GOOGLE_API_KEY` | Google |

The frontend `LLMProviderSelection` component automatically selects appropriate defaults:
- If LLM is `openai`, `IMAGE_PROVIDER` defaults to `gpt-image-1.5` [servers/nextjs/utils/providerUtils.ts:76-77]().
- If LLM is `google`, `IMAGE_PROVIDER` defaults to `gemini_flash` [servers/nextjs/utils/providerUtils.ts:78-79]().

**Sources:** Provider constants [servers/nextjs/utils/providerConstants.ts:48-83](), Provider utility defaults [servers/nextjs/utils/providerUtils.ts:69-85](), Key validation logic [servers/nextjs/utils/storeHelpers.ts:80-99]()

---

# Page: Stock Image Providers

# Stock Image Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document covers the integration of stock photo APIs (Pexels and Pixabay) as image providers in Presenton. These providers retrieve existing photographs from stock libraries rather than generating new images using AI. For AI-based image generation, see [AI Image Providers](9.2). For the overall image provider architecture, see [Image Provider Architecture](9.1).

---

## Overview

Stock image providers offer an alternative to AI-generated images by searching and retrieving existing photographs from curated stock photo libraries. These providers are useful when AI generation is unavailable, costs need to be minimized, or users prefer real photography.

Stock providers integrate into the same `ImageGenerationService` architecture as AI providers, using a strategy pattern that routes image requests to the appropriate implementation.

**Key Characteristics:**
- **Search-based:** Retrieval using text prompts rather than generative inference. [servers/fastapi/services/image_generation_service.py:185-202]()
- **Direct URLs:** Often return direct URLs to hosted images; no local file saving is required for these specific providers. [servers/fastapi/services/image_generation_service.py:90-91]()
- **Cost Efficient:** Free tier availability with API keys. [servers/nextjs/utils/providerConstants.ts:30-47]()

**Sources:** [servers/fastapi/services/image_generation_service.py:32-106](), [servers/nextjs/utils/providerConstants.ts:29-47]()

---

## Supported Providers

### Pexels

Pexels provides a free API for searching high-quality stock photos. The integration uses the Pexels search API to find relevant images based on slide content.

| Property | Value |
|----------|-------|
| Provider ID | `pexels` |
| API Endpoint | `https://api.pexels.com/v1/search` |
| Authentication | API Key (Header: `Authorization`) |
| Image Size | Large (via `src["large"]`) |

**Sources:** [servers/fastapi/services/image_generation_service.py:185-193](), [servers/nextjs/utils/providerConstants.ts:30-38]()

### Pixabay

Pixabay offers a library of royalty-free stock photos. The integration filters specifically for `image_type=photo`.

| Property | Value |
|----------|-------|
| Provider ID | `pixabay` |
| API Endpoint | `https://pixabay.com/api/` |
| Authentication | API Key (Query parameter: `key`) |
| Image Type | Photo (`image_type=photo`) |

**Sources:** [servers/fastapi/services/image_generation_service.py:195-202](), [servers/nextjs/utils/providerConstants.ts:39-47]()

---

## Provider Selection Architecture

The `ImageGenerationService` determines which function to use during initialization based on environment variables or user configuration.

### Selection Logic Flow

```mermaid
graph TB
    subgraph "ImageGenerationService [servers/fastapi/services/image_generation_service.py]"
        Init["__init__()"]
        GetFunc["get_image_gen_func()"]
    end
    
    subgraph "Provider Checks [servers/fastapi/utils/image_provider.py]"
        CheckDisabled["is_image_generation_disabled()"]
        CheckPixabay["is_pixabay_selected()"]
        CheckPexels["is_pixels_selected()"]
    end
    
    subgraph "Implementation Functions"
        PixabayFunc["get_image_from_pixabay"]
        PexelsFunc["get_image_from_pexels"]
        Placeholder["Placeholder URL"]
    end
    
    Init --> GetFunc
    GetFunc --> CheckDisabled
    
    CheckDisabled -->|True| Placeholder
    CheckDisabled -->|False| CheckPixabay
    
    CheckPixabay -->|True| PixabayFunc
    CheckPixabay -->|False| CheckPexels
    
    CheckPexels -->|True| PexelsFunc
    CheckPexels -->|False| OtherProviders["AI Providers..."]
```

**Sources:** [servers/fastapi/services/image_generation_service.py:38-56](), [servers/fastapi/utils/image_provider.py:13-18]()

---

## Configuration System

### Environment and State Mapping

Stock image providers require API keys mapped from the `UserConfig` model to the backend environment.

| Code Entity (Next.js) | Environment Variable | FastAPI Utility |
|-----------------------|----------------------|-----------------|
| `PEXELS_API_KEY` | `PEXELS_API_KEY` | `get_pexels_api_key_env()` |
| `PIXABAY_API_KEY` | `PIXABAY_API_KEY` | `get_pixabay_api_key_env()` |
| `IMAGE_PROVIDER` | `IMAGE_PROVIDER` | `get_image_provider_env()` |

**Sources:** [servers/fastapi/utils/get_env.py:72-85](), [servers/fastapi/models/user_config.py:32-33](), [servers/nextjs/types/llm_config.ts:1-100]()

### Frontend Validation

The `getLLMConfigValidationError` function ensures stock providers have the necessary keys before allowing the user to save the configuration.

```mermaid
graph LR
    subgraph "Validation [servers/nextjs/utils/storeHelpers.ts]"
        CheckProvider["Switch llmConfig.IMAGE_PROVIDER"]
        ValPexels["Check PEXELS_API_KEY"]
        ValPixabay["Check PIXABAY_API_KEY"]
    end
    
    subgraph "UI Feedback"
        Error["Return Error Message"]
        Success["Return null"]
    end
    
    CheckProvider -->|"pexels"| ValPexels
    CheckProvider -->|"pixabay"| ValPixabay
    
    ValPexels -->|Empty| Error
    ValPixabay -->|Empty| Error
    ValPexels -->|Valid| Success
    ValPixabay -->|Valid| Success
```

**Sources:** [servers/nextjs/utils/storeHelpers.ts:68-79]()

---

## Implementation Details

### Data Flow: Search to URL

Unlike AI providers that require local disk writing, stock providers return the remote URL directly.

1.  **Prompt Stripping:** `ImageGenerationService` calls `is_stock_provider_selected()`. If true, it requests the prompt without theme decoration via `prompt.get_image_prompt(with_theme=False)`. [servers/fastapi/services/image_generation_service.py:77-79]()
2.  **API Request:** `get_image_from_pexels` or `get_image_from_pixabay` is invoked. [servers/fastapi/services/image_generation_service.py:84]()
3.  **URL Extraction:** The service extracts the first image URL from the JSON response. [servers/fastapi/services/image_generation_service.py:192]()
4.  **Return Type:** The service returns the `str` (URL) instead of an `ImageAsset` object if the path starts with `http`. [servers/fastapi/services/image_generation_service.py:90-91]()

**Sources:** [servers/fastapi/services/image_generation_service.py:61-101]()

### Pexels Request Logic
The implementation uses `aiohttp` for asynchronous requests and extracts the `large` source.
[servers/fastapi/services/image_generation_service.py:185-193]()

### Pixabay Request Logic
The implementation uses `aiohttp` and filters for `image_type=photo`.
[servers/fastapi/services/image_generation_service.py:195-202]()

---

## Automatic Provider Selection

The system includes logic to automatically switch image providers when the primary LLM provider is changed to ensure a functional default state.

| Selected LLM | Default Image Provider | Assignment Location |
|--------------|------------------------|---------------------|
| OpenAI | `gpt-image-1.5` | `changeProvider` |
| Google | `gemini_flash` | `changeProvider` |
| Ollama/Custom/Anthropic | `pexels` | `changeProvider` |

**Sources:** [servers/nextjs/utils/providerUtils.ts:69-85]()

---

## Error Handling and Availability

The system validates provider availability during startup and runtime.

- **Startup Check:** `check_llm_and_image_provider_api_or_model_availability` verifies that if `IMAGE_PROVIDER` is set to `pexels` or `pixabay`, the corresponding API keys are present. [servers/fastapi/utils/model_availability.py:121-130]()
- **Runtime Fallback:** If an API request fails (e.g., network error, invalid key, or no results found), the `generate_image` method catches the exception and returns `/static/images/placeholder.jpg`. [servers/fastapi/services/image_generation_service.py:103-105]()

**Sources:** [servers/fastapi/utils/model_availability.py:39-154](), [servers/fastapi/services/image_generation_service.py:103-105]()

---

# Page: ComfyUI Integration

# ComfyUI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document covers Presenton's integration with ComfyUI for local image generation. ComfyUI is a node-based workflow system for Stable Diffusion and other image generation models. This integration enables users to leverage their own ComfyUI server with custom workflows for presentation image generation, providing full control over image generation models, parameters, and post-processing.

For information about other image providers (DALL-E, Gemini Flash, stock photos), see [AI Image Providers](9.2) and [Stock Image Providers](9.3). For the overall image generation architecture, see [Image Provider Architecture](9.1).

---

## Overview

The ComfyUI integration allows users to connect their locally-running ComfyUI instance to Presenton. Unlike cloud-based image providers, ComfyUI runs entirely on the user's hardware, offering:

- **Privacy**: All image generation happens locally.
- **Customization**: Use any ComfyUI workflow with custom models, LoRAs, and controlnets.
- **Cost Control**: No API fees for image generation.
- **Flexibility**: Full control over generation parameters.

The integration works by:
1. User exports their ComfyUI workflow as JSON (via "Export (API)" in ComfyUI).
2. System injects the presentation prompt into a designated node.
3. Workflow is submitted to the ComfyUI server via HTTP API.
4. System polls for completion.
5. Generated image is downloaded and saved to the application data directory.

Sources: [servers/fastapi/services/image_generation_service.py:54-55](), [servers/fastapi/services/image_generation_service.py:204-262]()

---

## Configuration

### Environment Variables

ComfyUI requires specific environment variables to be defined either in the Docker environment or via the user configuration interface.

| Variable | Description | Example |
|----------|-------------|---------|
| `COMFYUI_URL` | ComfyUI server URL | `http://192.168.1.7:8188` |
| `COMFYUI_WORKFLOW` | Exported workflow JSON string | `{"1": {"inputs": {...}}, ...}` |
| `IMAGE_PROVIDER` | Must be set to `comfyui` | `comfyui` |

These variables are initialized during the startup process and synchronized with the user configuration.

Sources: [servers/fastapi/utils/get_env.py:104-109]()

### Network Considerations

When running Presenton in Docker, `localhost` references the container's internal network. To connect to a ComfyUI instance running on the host or another machine:

- Use the **host machine's IP address** (e.g., `http://192.168.1.7:8188`).
- Ensure the ComfyUI server is listening on `0.0.0.0` to accept external connections.

Sources: [servers/fastapi/utils/get_env.py:104-109]()

---

## Workflow Requirements

### Required Node Configuration

ComfyUI workflows must contain **exactly one node** with the title `"Input Prompt"` (case-insensitive). The `ImageGenerationService` searches the JSON structure for this specific metadata title to inject the generated slide prompt.

Title: "Prompt Injection into ComfyUI Node"
```mermaid
graph LR
    subgraph "ComfyUI_Workflow_JSON"
        InputPrompt["Node with _meta.title: 'Input Prompt'"]
        OtherNodes["Other Nodes (Sampler, VAE, etc.)"]
        OutputNode["Save Image Node"]
        
        InputPrompt --> OtherNodes
        OtherNodes --> OutputNode
    end
    
    Presenton["ImageGenerationService.generate_image_comfyui"] -->|"Injects prompt via inputs.text"| InputPrompt
```

**Node Requirements:**
- **Title**: Must have `_meta.title` set to `"Input Prompt"`.
- **Field**: Must have an `inputs.text` field where the prompt string is placed.
- **Class**: Typically a `CLIPTextEncode` node.

Sources: [servers/fastapi/services/image_generation_service.py:263-284]()

---

## Implementation Architecture

### Provider Selection

The `ImageGenerationService` uses a strategy pattern to map the `IMAGE_PROVIDER` configuration to the specific execution function.

Title: "Image Provider Dispatching"
```mermaid
graph TB
    IGS["ImageGenerationService"]
    GetFunc["get_image_gen_func()"]
    IsComfy["is_comfyui_selected()"]
    GenComfy["generate_image_comfyui()"]
    
    IGS --> GetFunc
    GetFunc --> IsComfy
    IsComfy -->|"True"| GenComfy
    
    subgraph "Code Entities"
        IsComfy --"checks"--> IMAGE_PROVIDER_ENUM["ImageProvider.COMFYUI"]
    end
```

Sources: [servers/fastapi/services/image_generation_service.py:32-56](), [servers/fastapi/utils/image_provider.py:27-28]()

---

## API Flow

### Complete Generation Process

The generation process is entirely asynchronous and follows a Submit-Poll-Download pattern.

Title: "ComfyUI Async Execution Flow"
```mermaid
sequenceDiagram
    participant IGS as ImageGenerationService
    participant CU as ComfyUI_Server
    participant FS as Local_Storage
    
    IGS->>IGS: _inject_prompt_into_workflow(workflow, prompt)
    IGS->>CU: POST /prompt (Submit Workflow)
    CU-->>IGS: { "prompt_id": "uuid" }
    
    loop Every 4 Seconds (Max 300s)
        IGS->>CU: GET /history/{prompt_id}
        CU-->>IGS: { "status": { "completed": true }, "outputs": {...} }
    end
    
    IGS->>CU: GET /view?filename=... (Download Image)
    CU-->>IGS: Binary Image Data
    IGS->>FS: Save to output_directory
    IGS-->>IGS: Return ImageAsset(path=...)
```

Sources: [servers/fastapi/services/image_generation_service.py:204-262](), [servers/fastapi/services/image_generation_service.py:93-100]()

### Workflow Submission
The system generates a unique `client_id` for every request to avoid collision in the ComfyUI queue.

Sources: [servers/fastapi/services/image_generation_service.py:286-310]()

### Completion Polling
The `_wait_for_comfyui_completion` function polls the `/history` endpoint. It considers a task finished if the `prompt_id` appears in the history and contains valid `outputs`.

Sources: [servers/fastapi/services/image_generation_service.py:312-360]()

### Image Retrieval
Once complete, `_download_comfyui_image` parses the output nodes to find generated images. It specifically looks for the `images` key within node outputs and requests the file via the `/view` endpoint.

Sources: [servers/fastapi/services/image_generation_service.py:362-415]()

---

## Error Handling

The integration includes several layers of validation and error trapping:

1.  **Startup Check**: `check_llm_and_image_provider_api_or_model_availability` verifies that `COMFYUI_URL` and `COMFYUI_WORKFLOW` are present if ComfyUI is selected.
2.  **JSON Validation**: The workflow is parsed using `json.loads()`. If invalid, it raises an `HTTPException`.
3.  **Polling Timeout**: If the image isn't generated within 300 seconds, the process raises a timeout exception.
4.  **Fallback**: If any exception occurs during the ComfyUI process, the service catches it and returns a default placeholder image path: `/static/images/placeholder.jpg`.

Sources: [servers/fastapi/utils/model_availability.py:147-153](), [servers/fastapi/services/image_generation_service.py:226-241](), [servers/fastapi/services/image_generation_service.py:326](), [servers/fastapi/services/image_generation_service.py:103-105]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This document provides comprehensive documentation for the Presenton REST API. All endpoints are prefixed with `/api/v1/ppt` and support JSON request/response formats. The API enables AI-powered presentation generation, real-time content streaming via Server-Sent Events (SSE), template management, asset processing, and interactive chat-based editing.

The API is built on FastAPI and uses async Python throughout for non-blocking I/O operations.

## API Architecture Overview

The Presenton API is organized into logical endpoint groups under the `/api/v1/ppt` prefix. The architecture supports both synchronous operations and real-time streaming for AI-powered content generation.

### Complete API Endpoint Map

```mermaid
graph LR
    subgraph "PRESENTATION_ROUTER"
        P1["GET /presentation/all"]
        P2["GET /presentation/{id}"]
        P3["DELETE /presentation/{id}"]
        P4["POST /presentation/create"]
        P5["POST /presentation/prepare"]
        P6["GET /presentation/stream/{id}"]
        P7["PATCH /presentation/update"]
        P8["POST /presentation/export/pptx"]
        P9["POST /presentation/export"]
        P10["POST /presentation/generate"]
        P11["POST /presentation/generate/async"]
        P12["GET /presentation/status/{id}"]
        P13["POST /presentation/edit"]
        P14["POST /presentation/derive"]
    end
    
    subgraph "CHAT_ROUTER"
        C1["GET /chat/conversations"]
        C2["GET /chat/history"]
        C3["POST /chat/message"]
    end
    
    subgraph "OUTLINES_ROUTER"
        O1["GET /outlines/stream/{id}"]
    end
    
    subgraph "IMAGES_ROUTER"
        I1["GET /images/generate"]
        I2["GET /images/generated"]
        I3["POST /images/upload"]
        I4["GET /images/uploaded"]
        I5["DELETE /images/{id}"]
    end
    
    subgraph "Database_Tables"
        PresentationModel["PresentationModel"]
        SlideModel["SlideModel"]
        ImageAsset["ImageAsset"]
        ChatHistoryMessageModel["ChatHistoryMessageModel"]
        AsyncPresentationGenerationTaskModel["AsyncPresentationGenerationTaskModel"]
    end
    
    P2 --> PresentationModel
    P2 --> SlideModel
    P10 --> PresentationModel
    P11 --> AsyncPresentationGenerationTaskModel
    C2 --> ChatHistoryMessageModel
    I1 --> ImageAsset
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:71-129](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:25-113](), [servers/fastapi/api/v1/ppt/endpoints/chat.py:1-100]()

## Endpoint Summary

All endpoints are mounted under the `/api/v1/ppt` prefix and organized into routers:

### PRESENTATION_ROUTER (`/presentation`)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/all` | GET | List all presentations with first slide thumbnail [presentation.py:74-96]() |
| `/{id}` | GET | Get complete presentation with all slides [presentation.py:99-114]() |
| `/{id}` | DELETE | Delete presentation and associated slides [presentation.py:117-127]() |
| `/create` | POST | Create presentation metadata record [presentation.py:129-171]() |
| `/prepare` | POST | Prepare presentation with selected layout and structure [presentation.py:174-198]() |
| `/stream/{id}` | GET | Stream slide generation with Server-Sent Events |
| `/update` | PATCH | Update presentation metadata and/or slides |
| `/export` | POST | Export presentation as PPTX or PDF |
| `/generate` | POST | **Primary API**: Synchronous end-to-end generation [openai_spec.json:8-46]() |
| `/generate/async` | POST | Asynchronous generation with background task |
| `/edit` | POST | Edit existing presentation slides with new content |

### CHAT_ROUTER (`/chat`)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/conversations` | GET | List all chat conversations for a presentation [chat.py:44-55]() |
| `/history` | GET | Retrieve message history for a conversation [chat.py:58-73]() |
| `/message` | POST | Send a message to the AI assistant (supports SSE) [chat.py:76-118]() |

### OUTLINES_ROUTER (`/outlines`)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/stream/{id}` | GET | Stream outline generation with SSE for UI workflow [outlines.py:28-113]() |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:71-200](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:25-113](), [servers/fastapi/api/v1/ppt/endpoints/chat.py:44-118]()

## Core Data Models

The API uses Pydantic models for request validation and SQLModel for database entities.

### Request Models

**`GeneratePresentationRequest`** - Primary generation input (OpenAPI Schema) [openai_spec.json:80-127]()

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `content` | `str` | Yes | - | Topic or prompt for generation |
| `n_slides` | `int` | No | `8` | Number of slides to generate |
| `language` | `str` | No | `"English"` | Output language |
| `template` | `str` | No | `"general"` | Template name to use |
| `export_as` | `str` | No | `"pptx"` | `pptx` or `pdf` |

### Database Models

**`PresentationModel`** (SQLModel table: `presentations`) [presentation.py:153-171]()

Stores presentation metadata and generation configuration.

| Column | Type | Description |
|--------|------|-------------|
| `id` | `UUID` (PK) | Primary key [presentation.py:151]() |
| `content` | `String` | Input content/prompt [presentation.py:155]() |
| `n_slides` | `Integer` | Number of slides [presentation.py:156]() |
| `outlines` | `JSON` | `PresentationOutlineModel` serialized [presentation.py:189]() |

**`SlideModel`** (SQLModel table: `slides`) [presentation.py:42]()

Stores individual slide data with JSON content conforming to layout schemas.

**Sources:** [servers/fastapi/openai_spec.json:80-127](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:151-189](), [servers/fastapi/models/sql/presentation.py:1-48]()

## Server-Sent Events (SSE)

Streaming endpoints use `text/event-stream` with structured JSON payloads. The client receives progressive updates during generation and chat interactions.

### SSE Event Types [outlines.py:13-18]()

| Class | Event Field | Data Structure | Purpose |
|-------|-------------|----------------|---------|
| `SSEResponse` | `"response"` | `{"type": "chunk", "chunk": "..."}` | Incremental text/JSON chunks [outlines.py:79-82]() |
| `SSECompleteResponse`| `"complete"` | `{"key": "...", "value": {...}}` | Final result with complete data [outlines.py:109-111]() |
| `SSEErrorResponse` | `"error"` | `{"detail": "..."}` | Error notification [outlines.py:92-94]() |
| `SSEStatusResponse` | `"status"` | `{"status": "..."}` | Progress status updates [outlines.py:40-42]() |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/outlines.py:39-113](), [servers/fastapi/models/sse_response.py:1-43]()

## Generation Pipeline Flow

The API orchestrates a multi-stage pipeline from prompt to final presentation.

**Diagram: High-Level Generation Logic**

```mermaid
graph TB
    Start["/presentation/generate"] --> Load["DocumentsLoader.load_documents"]
    Load --> Outline["generate_ppt_outline (LLM)"]
    Outline --> Structure["generate_presentation_structure (LLM)"]
    Structure --> Content["get_slide_content_from_type_and_outline (LLM)"]
    Content --> Assets["process_slide_and_fetch_assets (Image Gen)"]
    Assets --> Export["export_presentation (PPTX/PDF)"]
    
    subgraph "Code Entities"
        DocumentsLoader["services/documents_loader.py"]
        generate_ppt_outline["utils/llm_calls/generate_presentation_outlines.py"]
        generate_presentation_structure["utils/llm_calls/generate_presentation_structure.py"]
        get_slide_content_from_type_and_outline["utils/llm_calls/generate_slide_content.py"]
        process_slide_and_fetch_assets["utils/process_slides.py"]
        export_presentation["utils/export_utils.py"]
    end
```

### Pipeline Stages

1.  **Outline Generation**: `generate_ppt_outline` calls the configured `LLMClient` to create a structured JSON outline [generate_presentation_outlines.py:85-125]().
2.  **Structure Selection**: `generate_presentation_structure` matches slide outlines to the best available layouts in the selected template [generate_presentation_structure.py:98-135]().
3.  **Content Generation**: `get_slide_content_from_type_and_outline` populates specific layout fields (titles, bullet points) based on the outline [generate_slide_content.py:101-153]().
4.  **Asset Fetching**: Image prompts generated in the previous step are sent to the `ImageGenerationService` [presentation.py:38]().
5.  **Edit/Refine**: Existing slides can be edited via `get_edited_slide_content` [edit_slide.py:79-119]() or layout types can be changed via `get_slide_layout_from_prompt` [select_slide_type_on_edit.py:39-66]().

**Sources:** [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-135](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-153](), [servers/fastapi/utils/llm_calls/edit_slide.py:79-119]()

---

*For detailed endpoint documentation, see the following child pages:*
- [Presentation API](#10.1) — CRUD operations and streaming.
- [Outline & Structure API](#10.2) — Generation and structure selection.
- [Template Management API](#10.3) — Custom template operations.
- [Asset Management API](#10.4) — Image and icon management.
- [Export API](#10.5) — PPTX and PDF generation.
- [Chat API](#10.6) — Conversational editing and AI assistance.

---

# Page: Presentation API

# Presentation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page documents the REST API endpoints exposed under `/api/v1/ppt/presentation` for creating, managing, and exporting AI-generated presentations. These endpoints handle the complete lifecycle from initial presentation creation through outline generation, slide content creation, editing, and final export to PPTX or PDF formats.

The API supports three primary interaction models: a multi-step interactive workflow (Create → Prepare → Stream), a single-step synchronous generation, and a background asynchronous generation with status polling and webhooks.

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:1-953](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:1-114]()

---

## API Endpoint Overview

The Presentation API is structured to support both UI-driven interactive generation and programmatic "one-shot" generation.

### System Routing and Data Flow

The following diagram maps the logical API operations to their respective code routes and internal service calls.

```mermaid
graph TB
    subgraph "Presentation CRUD (presentation.py)"
        GET_ALL["get_all_presentations [/all GET]"]
        GET_ONE["get_presentation [/{id} GET]"]
        DELETE["delete_presentation [/{id} DELETE]"]
        CREATE_BASE["create_presentation [/create POST]"]
    end
    
    subgraph "Interactive Workflow (presentation.py & outlines.py)"
        PREPARE["prepare_presentation [/prepare POST]"]
        STREAM_OUT["stream_outlines [/outlines/stream/{id} GET]"]
        STREAM_SLIDES["stream_presentation [/stream/{id} GET]"]
    end
    
    subgraph "Direct Generation"
        GENERATE["generate_presentation [/generate POST]"]
        GEN_ASYNC["generate_presentation_async [/generate/async POST]"]
    end
    
    subgraph "Editing & Modification"
        EDIT["edit_slide [/edit POST]"]
        DERIVE["derive_presentation [/derive POST]"]
    end
    
    CREATE_BASE --> STREAM_OUT
    STREAM_OUT --> PREPARE
    PREPARE --> STREAM_SLIDES
    
    GET_ONE --> EDIT
    GET_ONE --> DERIVE
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:71-953](), [servers/fastapi/api/v1/ppt/endpoints/outlines.py:25-31]()

---

## Presentation CRUD Operations

### GET /presentation/all
Retrieves all presentations from the database, including only the first slide for preview purposes.
- **SQL Query:** Joins `PresentationModel` and `SlideModel` where `SlideModel.index == 0`. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:78-85]()
- **Response:** `List[PresentationWithSlides]`. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:74-96]()

### GET /presentation/{id}
Retrieves a full presentation including all its slides.
- **Implementation:** Fetches `PresentationModel` by UUID and queries all `SlideModel` entries ordered by index. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:103-110]()

### DELETE /presentation/{id}
Removes a presentation and its associated slides from the SQL database. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:117-127]()

### POST /presentation/create
Initializes a `PresentationModel` with metadata such as topic (`content`), slide count (`n_slides`), language, and tone, but does not yet generate slide content. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:129-171]()

---

## Multi-Step Generation Workflow

### 1. Outline Generation
The client calls `/api/v1/ppt/outlines/stream/{id}` to generate the presentation structure.
- **Implementation:** Uses the `generate_ppt_outline` utility which leverages an `LLMClient`. [servers/fastapi/api/v1/ppt/endpoints/outlines.py:61-71]()
- **LLM Prompting:** System prompts define constraints like "Expert presentation creator", "No images in content", and "Do not generate TOC slide". [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:18-41]()
- **Data Flow:** The outline is streamed as SSE chunks using `SSEResponse` and finally saved to the `outlines` JSON field in `PresentationModel`. [servers/fastapi/api/v1/ppt/endpoints/outlines.py:79-107]()

### 2. Prepare Presentation
After the user reviews/edits the outline, the `/prepare` endpoint maps the outline to specific slide layouts.
- **Layout Mapping:** If the template is not ordered, it calls `generate_presentation_structure()` to let the LLM pick the best layout index for each slide content based on a `PresentationLayoutModel`. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:197-200]()
- **TOC Injection:** If enabled, it automatically calculates and inserts Table of Contents slides using `select_toc_or_list_slide_layout_index`. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:214-239]()

### 3. Streaming Slide Content
The `/stream/{id}` endpoint uses SSE to send slide content as it is generated slide-by-slide.
- **Content Generation:** Calls `get_slide_content_from_type_and_outline()`. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:291-298]()
- **Asset Pipeline:** For each slide, it first adds placeholders via `process_slide_add_placeholder_assets` and then fetches actual images/icons in the background via `process_slide_and_fetch_assets`. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:307-318]()

---

## Direct Generation Pipeline

The `/generate` (sync) and `/generate/async` (async) endpoints orchestrate the entire pipeline in a single flow.

### Logic Flow and Code Entity Mapping

This diagram illustrates how the API router interacts with specific utility functions to generate a complete presentation.

```mermaid
sequenceDiagram
    participant API as "presentation.py (FastAPI Router)"
    participant LLM_O as "generate_ppt_outline (LLM Utility)"
    participant LLM_S as "generate_presentation_structure (LLM Utility)"
    participant LLM_C as "generate_slide_content (LLM Utility)"
    participant Assets as "process_slides.py (Service)"
    participant DB as "SQLModel (Database)"

    API->>LLM_O: "Request Outline (generate_ppt_outline)"
    LLM_O-->>API: "PresentationOutlineModel"
    API->>LLM_S: "Select Layouts (generate_presentation_structure)"
    LLM_S-->>API: "PresentationStructureModel"
    
    loop "For each Slide in Outline"
        API->>LLM_C: "Generate Content (get_slide_content_from_type_and_outline)"
        LLM_C-->>API: "Structured Content Dict"
        API->>Assets: "Fetch Images (process_slide_and_fetch_assets)"
        Assets-->>API: "Final Slide Data"
    end
    
    API->>DB: "Persist PresentationModel & SlideModel"
    API->>API: "export_presentation() (PPTX/PDF)"
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:490-776](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-148](), [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-132]()

### Key Generation Parameters
- **Tone:** Casual, Professional, Funny, Educational, Sales Pitch. [servers/fastapi/enums/tone.py]()
- **Verbosity:** Concise (1/3 limit), Standard (2/3 limit), Text-heavy (3/4 limit). [servers/fastapi/utils/llm_calls/generate_slide_content.py:47-50]()
- **Schema Enforcement:** The LLM is provided with the specific JSON schema of the chosen layout and instructed to strictly follow character limits to prevent UI overflow. [servers/fastapi/utils/llm_calls/generate_slide_content.py:40-44]()

---

## AI-Assisted Editing

The API provides endpoints to modify existing slides using natural language prompts.

### Edit Slide Content
The system can regenerate slide content while maintaining the layout.
- **Function:** `get_edited_slide_content()`. [servers/fastapi/utils/llm_calls/edit_slide.py:79-116]()
- **Logic:** It merges user instructions with existing slide data and provides the layout's JSON schema to the LLM for a structured update. [servers/fastapi/utils/llm_calls/edit_slide.py:90-104]()

### Slide Type Selection
If a user prompt implies a layout change (e.g., "add an image" to a text-only slide), the system can automatically switch layouts.
- **Function:** `get_slide_layout_from_prompt()`. [servers/fastapi/utils/llm_calls/select_slide_type_on_edit.py:39-63]()
- **Logic:** The LLM analyzes the prompt and current data against the `PresentationLayoutModel` to return a new `SlideLayoutIndex`. [servers/fastapi/utils/llm_calls/select_slide_type_on_edit.py:51-62]()

### HTML Editing
For custom templates, the API supports direct HTML manipulation via LLM.
- **Function:** `get_edited_slide_html()`. [servers/fastapi/utils/llm_calls/edit_slide_html.py:50-64]()
- **Constraint:** The LLM is instructed to "Preserve Structure" and maintain CSS classes while updating content. [servers/fastapi/utils/llm_calls/edit_slide_html.py:11-13]()

**Sources:** [servers/fastapi/utils/llm_calls/edit_slide.py:1-120](), [servers/fastapi/utils/llm_calls/select_slide_type_on_edit.py:1-67](), [servers/fastapi/utils/llm_calls/edit_slide_html.py:1-75]()

---

## Data Models

### PresentationModel
The core database entity for a presentation.
| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | UUID | Primary Key |
| `content` | str | User input topic |
| `outlines` | JSON | The generated slide-by-slide outline |
| `layout` | JSON | The selected template configuration |
| `structure` | JSON | Mapping of slides to layout indices |

**Sources:** [servers/fastapi/models/sql/presentation.py:13-44]()

### SlideModel
Represents a single slide within a presentation.
| Field | Type | Description |
| :--- | :--- | :--- |
| `presentation` | UUID | Foreign Key to `PresentationModel` |
| `content` | JSON | Structured data matching the layout schema |
| `index` | int | Position in the deck |
| `speaker_note` | str | AI-generated narration |

**Sources:** [servers/fastapi/models/sql/slide.py:1-50]()

---

## Implementation Details

### LLM Provider Routing
The API dynamically selects the LLM model based on environment configuration.
- **Selection Logic:** `get_model()` checks the configured provider (OpenAI, Anthropic, Google, Ollama, Custom) and returns the appropriate model identifier. [servers/fastapi/utils/llm_provider.py:54-72]()

### Error Handling
All LLM calls are wrapped in `handle_llm_client_exceptions`, which converts provider-specific errors into standard `HTTPException` responses for the FastAPI layer. [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:124](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:152]()

**Sources:** [servers/fastapi/utils/llm_provider.py:1-73](), [servers/fastapi/utils/llm_client_error_handler.py:1-50]()

---

# Page: Outline & Structure API

# Outline & Structure API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document covers the REST API endpoints and utilities for generating and streaming presentation outlines and structures. The outline generation phase creates high-level content plans for each slide, while the structure selection phase maps those outlines to specific layout templates (either built-in or custom). These are intermediate steps in the presentation generation pipeline.

For the complete presentation generation workflow, see [Presentation Generation API](10.1). For layout and template management, see [Template Management API](10.3).

---

## System Architecture

### Outline and Structure Generation Flow

The following diagram bridges the Natural Language space (User prompts/Topic) to the Code Entity space (FastAPI routers, LLM utility functions, and SQLModel entities).

**Outline & Structure Generation Sequence**

```mermaid
graph TB
    subgraph "REST API Layer (FastAPI Routers)"
        PRESENTATION_ROUTER["PRESENTATION_ROUTER<br/>api/v1/ppt/endpoints/presentation.py"]
        OUTLINES_ROUTER["OUTLINES_ROUTER<br/>api/v1/ppt/endpoints/outlines.py"]
    end
    
    subgraph "LLM Generation Layer (Utilities)"
        GEN_OUTLINE["generate_ppt_outline()<br/>utils/llm_calls/generate_presentation_outlines.py"]
        GEN_STRUCTURE["generate_presentation_structure()<br/>utils/llm_calls/generate_presentation_structure.py"]
    end
    
    subgraph "Data Models (SQL & Pydantic)"
        PRES_MODEL["PresentationModel<br/>models/sql/presentation.py"]
        OUTLINE_MODEL["PresentationOutlineModel<br/>models/presentation_outline_model.py"]
        STRUCT_MODEL["PresentationStructureModel<br/>models/presentation_structure_model.py"]
        LAYOUT_MODEL["PresentationLayoutModel<br/>models/presentation_layout.py"]
    end
    
    subgraph "Supporting Services"
        DOCS_LOADER["DocumentsLoader<br/>services/documents_loader.py"]
        LLM_CLIENT["LLMClient<br/>services/llm_client.py"]
        TEMP_FILE["TEMP_FILE_SERVICE<br/>services/temp_file_service.py"]
    end
    
    PRESENTATION_ROUTER -->|"1. create_presentation()"| PRES_MODEL
    OUTLINES_ROUTER -->|"2. stream_outlines()"| TEMP_FILE
    TEMP_FILE --> DOCS_LOADER
    DOCS_LOADER -->|"additional_context"| GEN_OUTLINE
    GEN_OUTLINE -->|"SSE Chunks"| OUTLINES_ROUTER
    OUTLINES_ROUTER -->|"3. Save .outlines"| PRES_MODEL
    
    PRESENTATION_ROUTER -->|"4. prepare_presentation()"| GEN_STRUCTURE
    GEN_STRUCTURE -->|"5. Save .structure"| PRES_MODEL
    
    GEN_OUTLINE --> LLM_CLIENT
    GEN_STRUCTURE --> LLM_CLIENT
    
    PRES_MODEL -.->|"contains"| OUTLINE_MODEL
    PRES_MODEL -.->|"contains"| STRUCT_MODEL
```

**Sources:**
- [servers/fastapi/api/v1/ppt/endpoints/outlines.py:25-113]()
- [servers/fastapi/api/v1/ppt/endpoints/presentation.py:71-256]()
- [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125]()

---

## REST API Endpoints

### GET `/api/v1/ppt/outlines/stream/{id}`

Generates presentation outlines via Server-Sent Events (SSE) streaming. This endpoint is typically called by the frontend to provide real-time feedback during the initial generation phase.

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | `uuid.UUID` | Yes | Presentation ID |

**Response:**

A `StreamingResponse` with `text/event-stream` media type [servers/fastapi/api/v1/ppt/endpoints/outlines.py:113](). Events include:

| Event Type | Data Structure | Description |
|------------|----------------|-------------|
| `status` | `SSEStatusResponse` | Status message (e.g., "Generating presentation outlines...") [servers/fastapi/api/v1/ppt/endpoints/outlines.py:40-42]() |
| `response` | `SSEResponse` | JSON chunk containing partial slide content [servers/fastapi/api/v1/ppt/endpoints/outlines.py:79-82]() |
| `complete` | `SSECompleteResponse` | Final `PresentationModel` JSON after saving outlines [servers/fastapi/api/v1/ppt/endpoints/outlines.py:109-111]() |
| `error` | `SSEErrorResponse` | Error detail if LLM generation or parsing fails [servers/fastapi/api/v1/ppt/endpoints/outlines.py:76]() |

**Implementation Details:**
1. **Document Loading**: If `presentation.file_paths` exists, `DocumentsLoader` extracts text into `additional_context` [servers/fastapi/api/v1/ppt/endpoints/outlines.py:45-50]().
2. **Slide Count Adjustment**: Calculates `n_slides_to_generate` by subtracting estimated Table of Contents slides if `include_table_of_contents` is enabled [servers/fastapi/api/v1/ppt/endpoints/outlines.py:54-59]().
3. **Streaming**: Calls `generate_ppt_outline` and yields chunks to the client [servers/fastapi/api/v1/ppt/endpoints/outlines.py:61-84]().
4. **Persistence**: Parses the final accumulated text using `dirtyjson`, updates the `PresentationModel` with the `outlines` and a generated `title`, and commits to the database [servers/fastapi/api/v1/ppt/endpoints/outlines.py:86-107]().

**Sources:**
- [servers/fastapi/api/v1/ppt/endpoints/outlines.py:28-113]()
- [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-125]()

### POST `/api/v1/ppt/presentation/prepare`

Finalizes the presentation structure by mapping outlines to a specific template's layouts. This is the bridge between the content outline and the visual design.

**Request Body:**

| Field | Type | Description |
|-------|------|-------------|
| `presentation_id` | `UUID` | ID of the presentation to update [servers/fastapi/api/v1/ppt/endpoints/presentation.py:176]() |
| `outlines` | `List[SlideOutlineModel]` | The final slide outlines (may be edited by user) [servers/fastapi/api/v1/ppt/endpoints/presentation.py:177]() |
| `layout` | `PresentationLayoutModel` | Selected template containing available layouts [servers/fastapi/api/v1/ppt/endpoints/presentation.py:178]() |
| `title` | `Optional[str]` | Custom title for the presentation [servers/fastapi/api/v1/ppt/endpoints/presentation.py:179]() |

**Logic:**
- **Layout Mapping**: If `layout.ordered` is true, layouts are assigned sequentially [servers/fastapi/api/v1/ppt/endpoints/presentation.py:194-195](). Otherwise, it calls `generate_presentation_structure` to let the LLM select the best layout for each slide based on its content [servers/fastapi/api/v1/ppt/endpoints/presentation.py:197-201]().
- **TOC Injection**: If `include_table_of_contents` is enabled, it identifies a "list" or "toc" layout and injects Table of Contents slides into the structure and outlines [servers/fastapi/api/v1/ppt/endpoints/presentation.py:212-247]().
- **Persistence**: Updates the `PresentationModel` with the final structure and commits [servers/fastapi/api/v1/ppt/endpoints/presentation.py:253-256]().

**Sources:**
- [servers/fastapi/api/v1/ppt/endpoints/presentation.py:174-256]()
- [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:98-134]()

---

## Outline Generation Process

### LLM Utility: `generate_ppt_outline`

This function manages the structured streaming of slide outlines. It uses a dynamic Pydantic model to ensure the LLM adheres to the requested slide count.

**Prompt Engineering:**
- **System Prompt**: Defines the persona as an "expert presentation creator". It enforces markdown usage, logical flow, and language guidelines while explicitly forbidding the generation of TOC slides at this stage [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:12-44]().
- **Dynamic Model**: Uses `get_presentation_outline_model_with_n_slides(n_slides)` to generate a Pydantic model at runtime, ensuring the LLM returns exactly the requested number of slides in a valid JSON schema [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:97]().
- **Tools**: Optionally includes `SearchWebTool` if `web_search` is enabled and the provider supports grounding [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:116-120]().

**Data Flow:**
1. `get_messages()` constructs the system and user prompts [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:63-82]().
2. `LLMClient().stream_structured()` initiates the request with `strict=True` to enforce the JSON schema [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:102-115]().

**Sources:**
- [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:12-125]()
- [servers/fastapi/services/llm_client.py:102]()

---

## Structure Selection Process

### LLM Utility: `generate_presentation_structure`

This utility selects the most appropriate slide layout from a template based on the slide's outline content.

**Selection Logic Flow**

```mermaid
graph TD
    subgraph "Input Data"
        OUTLINE["PresentationOutlineModel<br/>(Markdown content)"]
        LAYOUTS["PresentationLayoutModel<br/>(Available layouts)"]
    end

    subgraph "LLM Decision Logic"
        SYS_PROMPT["get_messages()<br/>Professional Designer Persona"]
        STRATEGY["Design Philosophy:<br/>- Opening/Closing -> Title<br/>- Processes -> Visual Process<br/>- Data -> Charts"]
    end

    subgraph "Output"
        STRUCT["PresentationStructureModel<br/>(List of layout indices)"]
    end

    OUTLINE --> SYS_PROMPT
    LAYOUTS --> SYS_PROMPT
    SYS_PROMPT --> STRATEGY
    STRATEGY -->|"generate_structured()"| STRUCT
```

**Implementation Details:**
- **Design Philosophy**: The system prompt instructs the LLM to act as a professional designer, prioritizing visual variety and content-driven choices (e.g., using "Title" layouts for opening/closing and "Chart" layouts for metrics) [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:21-50]().
- **Schema Validation**: The response is validated against a dynamic model generated via `get_presentation_structure_model_with_n_slides`, ensuring the number of layout indices matches the number of slides [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:107-109]().

**Sources:**
- [servers/fastapi/utils/llm_calls/generate_presentation_structure.py:12-134]()

---

## Data Models

### PresentationOutlineModel
A container for the high-level plan of the presentation.
- **`slides`**: A list of `SlideOutlineModel`, where each contains a `content` field in markdown format [servers/fastapi/models/presentation_outline_model.py:21-24]().

### PresentationStructureModel
Maps content to design.
- **`slides`**: A list of integers representing the index of the layout within the selected `PresentationLayoutModel` [servers/fastapi/models/presentation_structure_model.py:9]().

### PresentationModel (SQLModel)
The primary database entity that persists these structures.
- **`outlines`**: JSON field storing the `PresentationOutlineModel` [servers/fastapi/api/v1/ppt/endpoints/outlines.py:103]().
- **`structure`**: JSON field storing the `PresentationStructureModel` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:253]().

**Sources:**
- [servers/fastapi/models/presentation_outline_model.py:21-24]()
- [servers/fastapi/models/presentation_structure_model.py:9]()
- [servers/fastapi/api/v1/ppt/endpoints/outlines.py:103-107]()

---

# Page: Template Management API

# Template Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This document describes the REST API endpoints for managing custom AI-generated templates. The Template Management API enables creating, retrieving, and updating custom template definitions that define presentation layouts through compiled JSX/TSX code.

For information about built-in templates, see [Built-in Template Library](6.2). For template compilation and rendering, see [Template Compilation](6.4). For general presentation generation, see [Presentation API](10.1).

---

## Purpose and Scope

The Template Management API provides CRUD operations for custom templates stored in the database. Custom templates differ from built-in templates in that they are:

- Dynamically created and stored per-presentation using `PresentationLayoutCodeModel` [servers/fastapi/models/sql/presentation_layout_code.py:10-37]().
- Compiled at runtime using Babel on the frontend [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:86-132]().
- Identified by `custom-{presentation_id}` format.
- Associated with metadata like name, description, and custom fonts.

This API is used by the frontend to manage user-created templates, particularly those generated from existing PPTX slides via the `slide-to-html` and `html-to-react` pipelines [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:24-29]().

---

## System Architecture and Data Flow

The following diagram maps the natural language operations to the specific code entities in the backend and frontend.

### Template Management Component Map
```mermaid
graph TB
    subgraph "Frontend_Next_js"
        ["UI_Template_Editor_Preview"]
        ["LayoutContext_tsx"]
    end

    subgraph "Backend_API_FastAPI"
        ["LAYOUT_MANAGEMENT_ROUTER"]
        ["Endpoint_Summary"]
        ["Endpoint_Get_Templates"]
        ["Endpoint_Save_Layouts"]
    end

    subgraph "Database_SQLModel"
        ["PresentationLayoutCodeModel"]
        ["presentation_layout_codes_Table"]
    end

    ["UI_Template_Editor_Preview"] --> ["LayoutContext_tsx"]
    ["LayoutContext_tsx"] --> ["LAYOUT_MANAGEMENT_ROUTER"]
    ["LAYOUT_MANAGEMENT_ROUTER"] --> ["Endpoint_Summary"]
    ["LAYOUT_MANAGEMENT_ROUTER"] --> ["Endpoint_Get_Templates"]
    ["LAYOUT_MANAGEMENT_ROUTER"] --> ["Endpoint_Save_Layouts"]
    
    ["Endpoint_Summary"] -.-> ["PresentationLayoutCodeModel"]
    ["Endpoint_Get_Templates"] -.-> ["PresentationLayoutCodeModel"]
    ["Endpoint_Save_Layouts"] -.-> ["PresentationLayoutCodeModel"]
    ["PresentationLayoutCodeModel"] --> ["presentation_layout_codes_Table"]
```
**Sources:** [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:27-29](), [servers/fastapi/models/sql/presentation_layout_code.py:10-13](), [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:349-597]()

---

## Data Models

### PresentationLayoutCodeModel
This is the primary database entity for custom templates, utilizing `SQLModel` for ORM mapping.

| Field | Type | Description |
| :--- | :--- | :--- |
| `presentation` | `uuid.UUID` | Foreign key to the presentation [servers/fastapi/models/sql/presentation_layout_code.py:16](). |
| `layout_id` | `str` | Unique identifier for the specific layout (e.g., "title-slide") [servers/fastapi/models/sql/presentation_layout_code.py:17](). |
| `layout_name` | `str` | Display name (e.g., "TitleSlide") [servers/fastapi/models/sql/presentation_layout_code.py:18](). |
| `layout_code` | `str` | The actual TSX/React component code [servers/fastapi/models/sql/presentation_layout_code.py:19-21](). |
| `fonts` | `List[str]` | Optional JSON list of font links [servers/fastapi/models/sql/presentation_layout_code.py:22-24](). |

**Sources:** [servers/fastapi/models/sql/presentation_layout_code.py:10-37]()

### Request/Response Schemas
The API uses Pydantic models for validation and serialization.

- **`LayoutData`**: Represents a single layout's code and metadata [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:64-70]().
- **`SaveLayoutsRequest`**: A list of `LayoutData` objects to be persisted [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:72-73]().
- **`PresentationSummary`**: Metadata about a presentation's custom layouts for the summary view [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:90-95]().

---

## Endpoint Reference

The endpoints are grouped under the `LAYOUT_MANAGEMENT_ROUTER` with the prefix `/template-management` [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:27-29]().

### GET `/api/v1/ppt/template-management/summary`
Retrieves a summary of all presentations that have custom templates.

- **Returns**: `GetPresentationSummaryResponse` [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:97-103]().
- **Logic**: Queries the database for unique presentation IDs and counts associated layouts.

### GET `/api/v1/ppt/template-management/get-templates/{presentation_id}`
Retrieves all layout definitions for a specific custom template.

- **Path Parameters**: `presentation_id` (UUID).
- **Returns**: `GetLayoutsResponse` [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:82-87]().
- **Logic**: Fetches all rows from `presentation_layout_codes` where the presentation UUID matches.

### POST `/api/v1/ppt/template-management/save-layouts`
Saves or updates custom template layouts.

- **Request Body**: `SaveLayoutsRequest` [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:72-73]().
- **Logic**: Iterates through the provided layouts. It performs an "upsert" by checking if a layout with the same `presentation` and `layout_id` exists; if so, it updates the code; otherwise, it creates a new entry.

---

## Template Generation Pipeline (AI-Driven)

Custom templates are often generated from existing slides. This involves a multi-step AI process using the `SLIDE_TO_HTML_ROUTER`, `HTML_TO_REACT_ROUTER`, and `HTML_EDIT_ROUTER` [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:24-26]().

### Template Generation Sequence
```mermaid
sequenceDiagram
    participant User
    participant S2H["slide_to_html.py"]
    participant H2R["html_to_react.py"]
    participant LLM["LLMProvider_Implementation"]
    participant DB["PresentationLayoutCodeModel"]

    User->>S2H: Upload Slide Image + OXML
    S2H->>LLM: GENERATE_HTML_SYSTEM_PROMPT
    LLM-->>S2H: Static HTML/Tailwind
    S2H-->>User: HTML Code
    
    User->>H2R: HTML Content
    H2R->>LLM: HTML_TO_REACT_SYSTEM_PROMPT
    LLM-->>H2R: TSX Component + Zod Schema
    H2R-->>User: React Code (dynamicSlideLayout)
    
    User->>DB: POST /save-layouts
```

### 1. Slide to HTML
The `generate_html_from_slide` function uses the configured `LLMProvider` to convert a slide screenshot and its OXML structure into pixel-perfect HTML/Tailwind [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:130-184](). It uses `GENERATE_HTML_SYSTEM_PROMPT` to ensure spacing and dimensions match the original [servers/fastapi/api/v1/ppt/endpoints/prompts.py:1-27]().

### 2. HTML to React
The static HTML is converted into a dynamic React component via `HTML_TO_REACT_SYSTEM_PROMPT` [servers/fastapi/api/v1/ppt/endpoints/prompts.py:29-62](). This prompt instructs the LLM to:
- Generate a Zod schema for dynamic fields [servers/fastapi/api/v1/ppt/endpoints/prompts.py:32-34]().
- Handle images and icons with prompt/URL dunder fields [servers/fastapi/api/v1/ppt/endpoints/prompts.py:35]().
- Use `recharts.js` for charts and `mermaid` for diagrams [servers/fastapi/api/v1/ppt/endpoints/prompts.py:56-61]().
- Name the final component `dynamicSlideLayout` [servers/fastapi/api/v1/ppt/endpoints/prompts.py:39]().

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/slide_to_html.py:130-200](), [servers/fastapi/api/v1/ppt/endpoints/prompts.py:1-62]()

---

## Template Compilation Process

Once retrieved from the API, custom templates (which are strings of code) must be compiled in the browser by `LayoutContext`.

1. **Preprocessing**: The code is cleaned by removing import/export statements and stripping TypeScript keywords [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:88-95]().
2. **Babel Transformation**: The string is transformed into executable JavaScript using the `react` and `typescript` presets [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:96-102]().
3. **Dependency Injection**: A new function is created using `new Function()`, injecting required libraries like `React`, `zod` (as `z`), and `Recharts` [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:104-129]().
4. **Caching**: The resulting component is stored in a local cache to prevent re-compilation during re-renders [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:131]().

**Sources:** [servers/nextjs/app/(presentation-generator)/context/LayoutContext.tsx:86-132]()

---

## Font Handling

The API supports associating custom fonts with templates to maintain visual fidelity with the source PPTX.

- **Extraction**: Fonts are extracted from OXML during slide processing using `extract_fonts_from_oxml` [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:147-215]().
- **Normalization**: Font names are normalized (e.g., removing style tokens like "Bold" or "Italic") to match web-safe or Google Font naming conventions [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:108-144]().
- **Availability Check**: The backend verifies if the extracted fonts are available on Google Fonts via `check_google_font_availability` [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:218-245]().
- **Loading**: The frontend uses `useFontLoader` to inject these fonts into the DOM head as `@import` rules [servers/nextjs/app/(presentation-generator)/hooks/useFontLoader.tsx:2-15]().

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/pptx_slides.py:108-245](), [servers/nextjs/app/(presentation-generator)/hooks/useFontLoader.tsx:2-15]()

---

# Page: Asset Management API

# Asset Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

The Asset Management API provides endpoints for generating, uploading, retrieving, and managing image assets used in presentations. This system supports multiple image generation providers (AI models and stock photo services) and maintains a database of both generated and user-uploaded images.

For information about image generation providers and configuration, see [Image Generation](#9). For presentation-wide asset generation during slide creation, see [Asset Generation](#5.5).

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/images.py:1-106]()

---

## API Endpoints Overview

The `IMAGES_ROUTER` exposes REST endpoints under the `/api/v1/ppt/images` prefix for complete asset lifecycle management.

### Code Entity Bridge: API to Implementation
The following diagram maps the logical API operations to the specific Python classes and functions that handle them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        GenReq["'Generate an image from a prompt'"]
        UpReq["'Upload my own image file'"]
        ListReq["'Show me my library'"]
        DelReq["'Delete an asset'"]
    end

    subgraph "Code Entity Space (FastAPI)"
        Router["IMAGES_ROUTER<br/>(endpoints/images.py)"]
        
        subgraph "Endpoints"
            GenerateEP["generate_image()<br/>GET /generate"]
            UploadEP["upload_image()<br/>POST /upload"]
            GetGenEP["get_generated_images()<br/>GET /generated"]
            GetUpEP["get_uploaded_images()<br/>GET /uploaded"]
            DeleteEP["delete_uploaded_image_by_id()<br/>DELETE /{id}"]
        end
        
        subgraph "Logic & Storage"
            IGS["ImageGenerationService<br/>(services/image_generation_service.py)"]
            IAM["ImageAsset<br/>(models/sql/image_asset.py)"]
            DB["AsyncSession<br/>(SQLModel)"]
            ADS["get_images_directory()<br/>(asset_directory_utils.py)"]
        end
    end

    GenReq -.-> GenerateEP
    UpReq -.-> UploadEP
    ListReq -.-> GetGenEP
    DelReq -.-> DeleteEP
    
    GenerateEP --> IGS
    GenerateEP --> DB
    UploadEP --> DB
    UploadEP --> ADS
    GetGenEP --> DB
    DeleteEP --> DB
    
    IGS --> IAM
    DB --> IAM
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/images.py:15-106](), [servers/fastapi/services/image_generation_service.py:9-24]()

---

## Image Generation Endpoint

### Request Format
**GET** `/api/v1/ppt/images/generate`

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `prompt` | string | Yes | Text description for image generation |

### Implementation Flow
The endpoint instantiates `ImageGenerationService` with the directory provided by `get_images_directory()` and calls `generate_image()`. If the result is a local `ImageAsset`, it is persisted to the SQL database.

```mermaid
sequenceDiagram
    participant Client
    participant EP as "generate_image() (FastAPI)"
    participant IGS as "ImageGenerationService"
    participant Provider as "External Provider"
    participant DB as "SQLModel Session"
    
    Client->>EP: GET /generate?prompt=...
    EP->>IGS: generate_image(ImagePrompt)
    IGS->>Provider: API Call
    Provider-->>IGS: Result (ImageAsset or URL)
    
    alt Is Local ImageAsset
        IGS-->>EP: ImageAsset object
        EP->>DB: add(image)
        EP->>DB: commit()
        EP-->>Client: image.path (local)
    else Is Remote URL
        IGS-->>EP: "https://..."
        EP-->>Client: URL string
    end
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/images.py:18-33](), [servers/fastapi/services/image_generation_service.py:24-26]()

---

## Asset Processing in Slides

When slides are edited or generated, the system uses utility functions to scan slide content for asset placeholders (`__image_prompt__` and `__icon_query__`) and fulfill them using generation or search services.

### Slide Asset Pipeline
The `process_slide_and_fetch_assets` and `process_old_and_new_slides_and_fetch_assets` functions manage the lifecycle of assets within slide data structures.

```mermaid
graph LR
    subgraph "Slide Data"
        Content["SlideModel.content<br/>(JSON Dict)"]
    end

    subgraph "Extraction Logic (process_slides.py)"
        Finder["get_dict_paths_with_key()"]
        Proc["process_slide_and_fetch_assets()"]
        Editor["process_old_and_new_slides_and_fetch_assets()"]
    end

    subgraph "Services"
        IGS["ImageGenerationService"]
        IFS["ICON_FINDER_SERVICE"]
    end

    Content --> Finder
    Finder -->|Paths| Proc
    Finder -->|Paths| Editor
    Proc -->|Async Calls| IGS
    Proc -->|Async Calls| IFS
    Editor -->|Optimization| Cache["Reuse existing assets if prompt matches"]
    IGS -->|Result| Content
    IFS -->|Result| Content
```

**Sources:** [servers/fastapi/utils/process_slides.py:12-62](), [servers/fastapi/utils/process_slides.py:65-180](), [servers/fastapi/api/v1/ppt/endpoints/slide.py:46-50]()

### Optimization Logic
In `process_old_and_new_slides_and_fetch_assets`, the system compares new image prompts and icon queries against the previous slide state. If a match is found, the existing asset URL is reused to avoid redundant API calls and latency.
**Sources:** [servers/fastapi/utils/process_slides.py:114-121](), [servers/fastapi/utils/process_slides.py:134-141]()

---

## Asset Management Endpoints

### Image Upload
**POST** `/api/v1/ppt/images/upload`
1. Receives an `UploadFile` via FastAPI `File(...)`.
2. Generates a unique filename via `get_file_name_with_random_uuid(file)`.
3. Saves the file to the local directory defined by `get_images_directory()`.
4. Creates an `ImageAsset` record with `is_uploaded=True` and commits it to the database.
**Sources:** [servers/fastapi/api/v1/ppt/endpoints/images.py:51-71]()

### Image Retrieval
*   **Generated Images:** `GET /generated` returns `ImageAsset` objects where `is_uploaded == False`.
*   **Uploaded Images:** `GET /uploaded` returns `ImageAsset` objects where `is_uploaded == True`.
Both endpoints return lists ordered by `created_at` in descending order.
**Sources:** [servers/fastapi/api/v1/ppt/endpoints/images.py:36-48](), [servers/fastapi/api/v1/ppt/endpoints/images.py:74-86]()

### Image Deletion
**DELETE** `/api/v1/ppt/images/{id}`
1. Retrieves the `ImageAsset` by its UUID from the database.
2. Removes the physical file from the server's disk using `os.remove(image.path)`.
3. Deletes the database record and commits the transaction.
**Sources:** [servers/fastapi/api/v1/ppt/endpoints/images.py:89-106]()

---

## Frontend API Integration

The frontend interacts with these endpoints via the `ImagesApi` class, which handles `FormData` construction for uploads and response parsing.

| Method | Endpoint | Description |
|--------|----------|-------------|
| `uploadImage(file)` | `POST /upload` | Appends file to `FormData` and uploads. |
| `getUploadedImages()` | `GET /uploaded` | Fetches list of user-uploaded assets. |
| `deleteImage(id)` | `DELETE /{id}` | Deletes a specific asset. |

**Sources:** [servers/nextjs/app/(presentation-generator)/services/api/images.ts:8-44]()

---

## Temporary File Management

The `TempFileService` (singleton `TEMP_FILE_SERVICE`) provides internal utilities for managing transient files that are not persisted as `ImageAsset` records. It uses a base directory defined by environment variables like `TEMP_DIRECTORY` (defaulting to `/tmp/presenton`).

**Key Capabilities:**
*   `create_temp_dir()`: Generates a UUID-named directory for job-specific files.
*   `create_temp_file()`: Writes string or binary content to a managed path.
*   `cleanup_temp_dir()`: Recursively deletes a directory and its contents.
*   `cleanup_base_dir()`: Clears the entire temp root on service initialization.

**Sources:** [servers/fastapi/services/temp_file_service.py:8-70](), [.github/workflows/test-all.yml:54-54]()

---

# Page: Export API

# Export API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

The Export API provides endpoints for converting presentations stored in the database into distributable file formats (PPTX and PDF). This document covers the FastAPI export endpoints, the data transformation pipeline from database models to export formats, and the frontend integration for triggering exports.

For information about the underlying PPTX generation service and data models, see [PPTX Data Models](8.4) and [PPTX Export](8.2). For PDF generation internals, see [PDF Export](8.3).

---

## Export Endpoints Overview

The Export API consists of two primary FastAPI endpoints and one Next.js API route:

| Endpoint | Method | Purpose | Input | Output |
|----------|--------|---------|-------|--------|
| `/api/v1/ppt/presentation/export/pptx` | POST | Export raw PPTX model | `PptxPresentationModel` | File path (string) |
| `/api/v1/ppt/presentation/export` | POST | Export presentation by ID | Presentation ID + format | `PresentationPathAndEditPath` |
| `/api/export-as-pdf` | POST | Generate PDF via Puppeteer | Presentation ID + title | PDF file path |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:404-444](), [servers/nextjs/app/api/export-as-pdf/route.ts:8-103]()

---

## Export Architecture

### Code Entity Relationship Diagram
This diagram bridges the conceptual export flow with the specific classes and files responsible for the execution.

```mermaid
graph TB
    subgraph "Frontend Layer"
        Header["Header.tsx"]
        PdfRoute["app/api/export-as-pdf/route.ts"]
    end
    
    subgraph "Backend API Layer (FastAPI)"
        ExportRouter["api/v1/ppt/endpoints/presentation.py"]
        ExportUtil["utils/export_utils.py"]
    end
    
    subgraph "Service Implementation"
        PptxCreator["PptxPresentationCreator<br/>services/pptx_presentation_creator.py"]
        TempService["TempFileService<br/>services/temp_file_service.py"]
        Puppeteer["Puppeteer (Node.js)"]
    end
    
    Header -- "POST /export" --> ExportRouter
    Header -- "POST /api/export-as-pdf" --> PdfRoute
    
    ExportRouter -- "calls export_presentation()" --> ExportUtil
    ExportUtil -- "instantiates" --> PptxCreator
    ExportRouter -- "uses" --> TempService
    
    PdfRoute -- "spawns" --> Puppeteer
    Puppeteer -- "renders" --> PdfMaker["/pdf-maker route"]
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:404-444](), [servers/nextjs/app/api/export-as-pdf/route.ts:8-103](), [servers/fastapi/services/pptx_presentation_creator.py:49-49](), [servers/fastapi/utils/export_utils.py:40-40]()

---

## PPTX Export Endpoint

### `/api/v1/ppt/presentation/export/pptx`

This endpoint accepts a fully-constructed `PptxPresentationModel` and generates a PPTX file using the `python-pptx` library.

**Request Body:**
The request body is a `PptxPresentationModel` defined in `servers/fastapi/models/pptx_models.py`.

**Implementation:**

[servers/fastapi/api/v1/ppt/endpoints/presentation.py:404-419]()

```python
@PRESENTATION_ROUTER.post("/export/pptx", response_model=str)
async def export_presentation_as_pptx(
    pptx_model: Annotated[PptxPresentationModel, Body()],
):
    temp_dir = TEMP_FILE_SERVICE.create_temp_dir()
    
    pptx_creator = PptxPresentationCreator(pptx_model, temp_dir)
    await pptx_creator.create_ppt()
    
    export_directory = get_exports_directory()
    pptx_path = os.path.join(
        export_directory, f"{pptx_model.name or uuid.uuid4()}.pptx"
    )
    pptx_creator.save(pptx_path)
    
    return pptx_path
```

**Key Components:**

- **`PptxPresentationCreator`**: Service class defined in [servers/fastapi/services/pptx_presentation_creator.py:49-49]() that uses `python-pptx` to create presentation files.
- **`TEMP_FILE_SERVICE`**: Manages temporary directories for image processing, defined in [servers/fastapi/services/temp_file_service.py:46-46]().
- **`get_exports_directory()`**: Returns the exports path, defined in [servers/fastapi/utils/asset_directory_utils.py:53-53]().
- **Return Value**: Absolute file path to the generated PPTX.

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:404-419](), [servers/fastapi/services/pptx_presentation_creator.py:49-49](), [servers/fastapi/utils/asset_directory_utils.py:53-53]()

---

## Unified Export Endpoint

### `/api/v1/ppt/presentation/export`

This endpoint fetches a presentation by ID from the database and exports it as either PPTX or PDF format. It internally calls the `export_presentation()` utility function.

**Request Body:**
```json
{
  "id": "uuid",
  "export_as": "pptx" | "pdf"
}
```

**Response:**
Returns a `PresentationPathAndEditPath` model defined in `servers/fastapi/models/presentation_and_path.py`.

**Implementation:**

[servers/fastapi/api/v1/ppt/endpoints/presentation.py:422-444]()

```python
@PRESENTATION_ROUTER.post("/export", response_model=PresentationPathAndEditPath)
async def export_presentation_as_pptx_or_pdf(
    id: Annotated[uuid.UUID, Body(description="Presentation ID to export")],
    export_as: Annotated[
        Literal["pptx", "pdf"], Body(description="Format to export the presentation as")
    ] = "pptx",
    sql_session: AsyncSession = Depends(get_async_session),
):
    presentation = await sql_session.get(PresentationModel, id)
    
    if not presentation:
        raise HTTPException(status_code=404, detail="Presentation not found")
    
    presentation_and_path = await export_presentation(
        id,
        presentation.title or str(uuid.uuid4()),
        export_as,
    )
    
    return PresentationPathAndEditPath(
        **presentation_and_path.model_dump(),
        edit_path=f"/presentation?id={id}",
    )
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:422-444](), [servers/fastapi/utils/export_utils.py:40-40]()

---

## Export Flow Diagrams

### System Sequence Diagram
This diagram illustrates the cross-service interaction between the Next.js frontend, FastAPI backend, and the filesystem.

```mermaid
sequenceDiagram
    participant UI as "Frontend UI"
    participant FastAPI as "FastAPI (ExportRouter)"
    participant Util as "export_utils.py"
    participant Creator as "PptxPresentationCreator"
    participant NextAPI as "Next.js API (/api/export-as-pdf)"
    participant FS as "File System"
    
    UI->>FastAPI: POST /export (id, format)
    FastAPI->>Util: export_presentation(id, title, format)
    
    alt format == "pptx"
        Util->>Creator: create_ppt()
        Creator->>FS: Save .pptx file
        Creator-->>Util: pptx_path
    else format == "pdf"
        Util->>NextAPI: POST /api/export-as-pdf
        NextAPI->>FS: Save .pdf file
        NextAPI-->>Util: pdf_path
    end
    
    Util-->>FastAPI: PresentationPathAndEditPath
    FastAPI-->>UI: 200 OK (path)
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:422-444](), [servers/fastapi/utils/export_utils.py:40-40](), [servers/nextjs/app/api/export-as-pdf/route.ts:8-103]()

---

## PDF Export Implementation

### Puppeteer Configuration

The PDF export uses Puppeteer in headless mode with specific browser arguments for stability in containerized environments. Note that system dependencies like `chromium` and `chromium-driver` are required for this to function.

**Sources:** [.github/workflows/test-all.yml:35-36]()

[servers/nextjs/app/api/export-as-pdf/route.ts:16-31]()

```typescript
const browser = await puppeteer.launch({
  executablePath: process.env.PUPPETEER_EXECUTABLE_PATH,
  headless: true,
  args: [
    "--no-sandbox",
    "--disable-setuid-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu",
    "--disable-web-security",
    "--disable-background-timer-throttling",
    "--disable-backgrounding-occluded-windows",
    "--disable-renderer-backgrounding",
    "--disable-features=TranslateUI",
    "--disable-ipc-flooding-protection",
  ],
});
```

### Page Rendering and Verification

[servers/nextjs/app/api/export-as-pdf/route.ts:32-72]()

**Key Parameters:**
- **Viewport**: 1280x720 (standard presentation dimensions) [servers/nextjs/app/api/export-as-pdf/route.ts:33-33]().
- **Wait Strategy**: Polls until 99% of visible elements are loaded to ensure images and fonts are rendered [servers/nextjs/app/api/export-as-pdf/route.ts:45-67]().
- **PDF Settings**: Full background printing, zero margins [servers/nextjs/app/api/export-as-pdf/route.ts:74-79]().

### File System Storage

[servers/nextjs/app/api/export-as-pdf/route.ts:83-102]()

The generated PDF is saved to the `exports` subdirectory within the application data directory. Filenames are processed using `sanitizeFilename` to prevent path traversal.

**Sources:** [servers/nextjs/app/api/export-as-pdf/route.ts:83-102]()

---

## File Reading API

### `/api/read-file`

The Export API workflow often involves reading generated files or assets from the local filesystem. The `/api/read-file` route provides a secure way to read file contents from allowed directories.

[servers/nextjs/app/api/read-file/route.ts:7-40]()

**Security Measures:**
- **Sanitization**: Uses `path.normalize` to clean the input path [servers/nextjs/app/api/read-file/route.ts:11-12]().
- **Whitelist**: Only allows access to paths within `APP_DATA_DIRECTORY`, `TEMP_DIRECTORY`, or `/app/user_data` [servers/nextjs/app/api/read-file/route.ts:13-17]().
- **Realpath Validation**: Resolves symlinks and checks if the resulting absolute path starts with an allowed base directory [servers/nextjs/app/api/read-file/route.ts:18-22]().

**Sources:** [servers/nextjs/app/api/read-file/route.ts:7-40]()

---

## Data Models

### `PresentationModel`
The SQLModel used to store presentation metadata and JSON content, defined in `servers/fastapi/models/sql/presentation.py`.

### `GeneratePresentationRequest`
The schema for initiating a presentation generation with export options.

| Field | Type | Description |
|-------|------|-------------|
| `export_as` | `Literal["pptx", "pdf"]` | Target format for the generation [servers/fastapi/models/generate_presentation_request.py:37-39]() |
| `n_slides` | `int` | Number of slides to generate [servers/fastapi/models/generate_presentation_request.py:21-21]() |

**Sources:** [servers/fastapi/models/generate_presentation_request.py:8-43]()

---

## Summary

The Export API provides a clean abstraction for converting presentations into distributable formats:

| Component | Responsibility |
|-----------|---------------|
| `/api/v1/ppt/presentation/export` | Unified export endpoint (ID-based) [servers/fastapi/api/v1/ppt/endpoints/presentation.py:422-422]() |
| `/api/v1/ppt/presentation/export/pptx` | Raw PPTX model export [servers/fastapi/api/v1/ppt/endpoints/presentation.py:404-404]() |
| `/api/export-as-pdf` | Puppeteer-based PDF generation [servers/nextjs/app/api/export-as-pdf/route.ts:8-8]() |
| `PptxPresentationCreator` | PPTX file creation using python-pptx [servers/fastapi/services/pptx_presentation_creator.py:49-49]() |
| `/api/read-file` | Secure filesystem access for exported assets [servers/nextjs/app/api/read-file/route.ts:7-7]() |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:404-444](), [servers/nextjs/app/api/export-as-pdf/route.ts:8-103](), [servers/nextjs/app/api/read-file/route.ts:7-40]()

---

# Page: Chat API

# Chat API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The Chat API provides a real-time, AI-powered conversational interface integrated into the presentation editor. It allows users to interact with their presentations through natural language, enabling tasks such as content modification, slide searching, and outline generation. The system leverages a tool-calling architecture to bridge the gap between conversational AI and the presentation state.

## Overview of Chat Endpoints

The Chat API is hosted within the FastAPI backend and provides three primary endpoints for managing conversations and exchanging messages.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/chat/conversations` | `GET` | Retrieves a list of all existing chat conversations for the user. |
| `/chat/history` | `GET` | Fetches the message history for a specific conversation ID. |
| `/chat/message` | `POST` | Sends a message to the AI. Supports both standard JSON responses and Server-Sent Events (SSE) for streaming. |

### Authentication & Context
All chat requests require a `presentation_id` to provide the LLM with the necessary context of the current work-in-progress. Authentication is handled via standard middleware, and conversation state is persisted in the database.

## Data Models and Persistence

The chat system uses `SQLModel` for database interactions. Every message in a conversation is stored to maintain context across sessions.

### ChatHistoryMessageModel
This model represents a single message in a conversation thread.

*   **`id`**: Unique identifier (UUID).
*   **`conversation_id`**: Groups messages into a single thread.
*   **`role`**: The sender of the message (`user`, `assistant`, or `system`).
*   **`content`**: The text content of the message.
*   **`presentation_id`**: Foreign key linking the chat to a specific presentation.
*   **`created_at`**: Timestamp for message ordering.

## Message Flow and Tool Calling

The Chat API is not merely a wrapper for an LLM; it is an agentic system. When a user sends a message via `POST /chat/message`, the `PresentationChatService` orchestrates the interaction between the LLM, the presentation database, and the memory layer.

### Technical Sequence
1.  **Request Reception**: The `chat_router` receives the user prompt and `presentation_id`.
2.  **Context Retrieval**: The system fetches previous messages from `ChatHistoryMessageModel` and relevant presentation context from the `Mem0PresentationMemoryService`.
3.  **Tool Selection**: The LLM determines if it needs to interact with the presentation (e.g., "Find the slide about revenue").
4.  **Execution**: If a tool is called (e.g., `searchSlides`), the backend executes the function and feeds the result back to the LLM.
5.  **Response Generation**: The final response is streamed back to the client.

### System Architecture Diagram
This diagram illustrates the relationship between the API routes and the underlying service entities.

Title: Chat API Service Architecture
```mermaid
graph TD
    subgraph "FastAPI Router Space"
        R_MSG["POST /chat/message"]
        R_HIST["GET /chat/history"]
        R_CONV["GET /chat/conversations"]
    end

    subgraph "Code Entity Space: Services"
        PCS["PresentationChatService"]
        MMS["Mem0PresentationMemoryService"]
        LLM["LLMProvider"]
    end

    subgraph "Code Entity Space: Models"
        CHM["ChatHistoryMessageModel"]
        PM["PresentationModel"]
    end

    R_MSG --> PCS
    R_HIST --> CHM
    R_CONV --> CHM

    PCS --> LLM
    PCS --> MMS
    PCS --> CHM
    PCS --> PM
```
Sources: [servers/fastapi/pyproject.toml:43-49](), [.github/workflows/test-all.yml:46-49]()

## Streaming and Event Types

The `POST /chat/message` endpoint supports Server-Sent Events (SSE). This allows the UI to update in real-time as the AI "thinks" and "types."

### SSE Event Types
When streaming is enabled, the server emits events with the following types:

1.  **`chunk`**: A small fragment of the text response. Used for real-time typing effects in `Chat.tsx`.
2.  **`status`**: Updates on what the agent is doing (e.g., "Searching slides...", "Generating summary...").
3.  **`trace`**: Debugging information or internal tool-calling logs (usually hidden from end-users but available for developers).
4.  **`complete`**: Signals the end of the stream and provides the final message object for local state synchronization.

### Streaming Data Flow
The following diagram maps the flow from the Next.js frontend to the FastAPI backend services.

Title: Real-time Message Streaming Flow
```mermaid
sequenceDiagram
    participant UI as "Chat.tsx (Next.js)"
    participant API as "chat_router (FastAPI)"
    participant SVC as "PresentationChatService"
    participant LLM as "LLMProvider (OpenAI/Anthropic)"

    UI->>API: POST /chat/message (stream=true)
    API->>SVC: handle_chat_message()
    SVC->>LLM: generate_stream()
    
    loop LLM Tokens
        LLM-->>SVC: Token Chunk
        SVC-->>API: SSE Event: "chunk"
        API-->>UI: data: {"text": "..."}
    end

    SVC->>SVC: Save to ChatHistoryMessageModel
    SVC-->>API: SSE Event: "complete"
    API-->>UI: data: {"message_id": "uuid"}
```
Sources: [.github/workflows/test-all.yml:89-91](), [servers/fastapi/pyproject.toml:46-46]()

## Implementation Details

### Key Classes and Functions
*   **`PresentationChatService`**: The core logic class that manages conversation state and tool execution.
*   **`get_chat_history()`**: Function used by `GET /chat/history` to query the database, ordered by `created_at`.
*   **`mem0` Integration**: The chat API uses `mem0` to maintain long-term "memory" of user preferences and presentation-specific facts across different chat sessions.

### Tool Integration
The Chat API exposes several tools to the LLM, including:
*   `getPresentationOutline`: Retrieves the current structure of the deck.
*   `searchSlides`: Uses vector search via `ChromaDB` to find specific content.
*   `saveSlide`: Allows the AI to persist edits directly to a slide.

Sources: [.github/workflows/test-all.yml:46-47](), [.gitignore:18-19]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides a comprehensive overview for developers contributing to Presenton. It covers system architecture from a development perspective, explains the distinction between development and production modes, identifies key extension points where functionality can be added, and documents common architectural patterns used throughout the codebase.

For specific development topics, see:
- **Development Environment**: Setup instructions for local development with Docker, hot reloading, and debugging. For details, see [Development Environment](#11.1).
- **Frontend Development**: Guide to Next.js development, component creation, Redux usage, and styling. For details, see [Frontend Development](#11.2).
- **Backend Development**: Guide to FastAPI development, adding endpoints, services, and database models. For details, see [Backend Development](#11.3).
- **Adding LLM Providers**: Step-by-step guide for integrating new LLM providers. For details, see [Adding LLM Providers](#11.4).
- **Adding Image Providers**: Step-by-step guide for integrating new image generation providers. For details, see [Adding Image Providers](#11.5).
- **Creating Custom Layouts**: Tutorial for creating custom slide layouts with HTML, Tailwind, and Zod schemas. For details, see [Creating Custom Layouts](#11.6).
- **Testing & Debugging**: Guide to testing strategies, debugging tools, and common issues. For details, see [Testing & Debugging](#11.7).

---

## Development Architecture Overview

Presenton uses a containerized architecture with distinct development and production modes. The system orchestrates multiple services within a single Docker container, enabling a microservices-like architecture without container sprawl. For local Electron development, the system uses `uv` for Python management and `npm` for Node.js [CONTRIBUTING.md:65-71]().

### Container Entry Points and Orchestration

### Diagram: System Orchestration Logic
This diagram bridges the high-level "Orchestration" concept to the specific `start.js` logic and process spawning.

```mermaid
graph TB
    subgraph "Docker Container Entry"
        DOCKERFILE["Dockerfile<br/>(Production)"]
        DOCKERFILE_DEV["Dockerfile.dev<br/>(Development)"]
    end
    
    subgraph "Orchestration Layer [start.js]"
        START["start.js<br/>Multi-server orchestrator"]
        DEV_FLAG["isDev = args.includes('--dev')"]
        USER_CONFIG_LOGIC["setupUserConfigFromEnv()"]
    end
    
    subgraph "Spawned Processes [child_process.spawn]"
        FASTAPI["FastAPI Server<br/>python server.py<br/>--port 8000"]
        NEXTJS["Next.js Server<br/>npm run dev/start<br/>-p 3000"]
        OLLAMA["Ollama Server<br/>ollama serve"]
        MCP["MCP Server<br/>python mcp_server.py<br/>--port 8001"]
        NGINX["Nginx Service<br/>service nginx start"]
    end
    
    DOCKERFILE -->|"CMD node start.js"| START
    DOCKERFILE_DEV -->|"CMD node start.js --dev"| START
    
    START --> DEV_FLAG
    DEV_FLAG -->|"true"| SETUP_MODULES["setupNodeModules()<br/>npm install"]
    SETUP_MODULES --> SPAWN
    DEV_FLAG -->|"false"| SPAWN["startServers()"]
    
    START --> USER_CONFIG_LOGIC
    USER_CONFIG_LOGIC -->|"Writes to"| CONFIG_FILE["userConfig.json"]
    
    SPAWN --> FASTAPI
    SPAWN --> NEXTJS
    SPAWN --> OLLAMA
    SPAWN --> MCP
    SPAWN --> NGINX
```
**Sources:** `README.md` [123-190](), `servers/nextjs/app/api/telemetry-status/route.ts` [5-9]()

---

## Development vs Production Modes

### Key Differences

| Aspect | Development | Production |
|--------|-------------|------------|
| **Next.js Build** | Runtime compilation | Pre-built static assets |
| **FastAPI Reload** | Hot-reload enabled | Static worker processes |
| **Volume Mounting** | Codebase mounted for live edits | Code bundled into image |
| **Telemetry** | Configurable via `DISABLE_ANONYMOUS_TRACKING` | Enabled by default |
| **Electron Setup** | `npm run setup:env` [CONTRIBUTING.md:78]() | Packaged executable |

**Telemetry and Tracking**:
Presenton includes an anonymous telemetry system using Mixpanel [servers/nextjs/utils/mixpanel.ts:7-54](). During development, this can be disabled by setting the `DISABLE_ANONYMOUS_TRACKING` environment variable to `true` [servers/nextjs/app/api/telemetry-status/route.ts:6-8]().

---

## Key Extension Points

### Extension Point Map
This diagram associates system extension points with the specific code entities and files that define them.

```mermaid
graph TB
    subgraph "Frontend State [servers/nextjs/utils/mixpanel.ts]"
        MIXPANEL["MixpanelEvent Enum"]
        TRACK_FUNC["trackEvent()"]
    end
    
    subgraph "Telemetry API [servers/nextjs/app/api/telemetry-status/route.ts]"
        GET_STATUS["GET /api/telemetry-status"]
        ENV_CHECK["process.env.DISABLE_ANONYMOUS_TRACKING"]
    end

    MIXPANEL -.->|"Add new UI interaction"| NEW_EVENT["New Event Type"]
    GET_STATUS -.->|"Configure tracking"| CONFIG["User Config"]
```
**Sources:** `servers/nextjs/utils/mixpanel.ts` [7-54](), `servers/nextjs/app/api/telemetry-status/route.ts` [5-9]()

### LLM and Image Provider Extension
New providers can be added to the backend. The system currently supports providers like OpenAI, Anthropic, Google, and Ollama [test-all.yml:48](). Image generation supports DALL-E 3, Gemini Flash, Pexels, and Pixabay [README.md:100](). For details, see [Adding LLM Providers](#11.4) and [Adding Image Providers](#11.5).

### Layout System Extension
Custom layouts are defined using HTML and Tailwind CSS [README.md:91](). For details, see [Creating Custom Layouts](#11.6).

---

## Testing & Quality Assurance

Presenton uses a multi-layered testing strategy automated via GitHub Actions [test-all.yml:1-103]().

### Local Testing Commands
| Component | Command | Purpose |
|-----------|---------|---------|
| **All** | `./test-local.sh` [README.md:16]() | Runs comprehensive local suite |
| **FastAPI** | `pytest tests/ -v` [README.md:35]() | Backend unit/integration tests |
| **Next.js** | `npm run lint` [README.md:42]() | Frontend code quality check |
| **Next.js** | `npx cypress run --component` [test-all.yml:99]() | Component-level UI testing |
| **Docker** | `docker build -f Dockerfile .` [README.md:48]() | Verifies production build |

### CI/CD Pipeline
The `test-all.yml` workflow ensures that every push to `main` passes:
1. **Python Environment**: Installs dependencies including `libreoffice`, `chromium`, and `imagemagick` for export/rendering [test-all.yml:31-37]().
2. **FastAPI Binary**: Verifies the backend can be compiled using `pyinstaller` [test-all.yml:63]().
3. **Next.js Build**: Ensures the frontend builds correctly with environment variables [test-all.yml:87-91]().

**Sources:** `.github/workflows/README.md` [3-51](), `.github/workflows/test-all.yml` [11-103]()

---

## Environment Variables Reference

| Variable | Purpose | Default / Example |
|----------|---------|---------|
| `DISABLE_ANONYMOUS_TRACKING` | Disables Mixpanel telemetry if set to `true` | `false` [servers/nextjs/app/api/telemetry-status/route.ts:6]() |
| `DATABASE_URL` | Database connection string | `sqlite+aiosqlite:///./test.db` [test-all.yml:56]() |
| `APP_DATA_DIRECTORY` | Storage for application data | `/tmp/app_data` [test-all.yml:53]() |
| `PUPPETEER_EXECUTABLE_PATH`| Path to browser for PDF/PPTX export | `/usr/bin/chromium` [test-all.yml:55]() |

**Sources:** `servers/nextjs/app/api/telemetry-status/route.ts` [6-8](), `.github/workflows/test-all.yml` [51-59]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile.dev](Dockerfile.dev)

</details>



This page provides setup instructions for local development of the Presenton codebase using Docker. It covers container configuration, hot reloading workflows, debugging approaches, and common development tasks.

For information about production deployment, see [2.1 Installation](). For environment configuration and API keys, see [2.2 Configuration]().

---

## Overview

Presenton uses a Docker-based development environment that mirrors the production deployment structure while enabling rapid iteration. The development container provides:

- **Hot reloading** for both Next.js (frontend) and FastAPI (backend).
- **Volume mounting** to reflect local code changes instantly.
- **Pre-configured dependencies** for Python, Node.js, and system tools like Tesseract and LibreOffice.
- **Unified orchestration** via the `start.js` script.

The development setup differs from production primarily in how the Next.js application is served: development mode runs the Next.js dev server with hot module replacement, while production pre-builds static assets.

---

## Prerequisites

The following tools must be installed on your development machine:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Docker | 20.10+ | Container runtime |
| Docker Compose | 1.29+ | Multi-container orchestration |
| Node.js | LTS | Local scripting and Electron setup |
| Python / `uv` | 3.11+ | Backend dependency management |

**Sources:** [CONTRIBUTING.md:65-71]()

---

## Development Container Architecture

The development environment is defined in `Dockerfile.dev`. It uses a Debian-based Python image (`python:3.11-slim-trixie`) and installs a comprehensive set of system dependencies required for presentation generation and document processing.

### System Orchestration Diagram

This diagram bridges the high-level services to the specific entry points and processes defined in the codebase.

```mermaid
graph TB
    subgraph "Development_Container_(Dockerfile.dev)"
        StartJS["node /app/start.js --dev"]
        
        subgraph "Backend_Services"
            FastAPIReload["python server.py --reload true"]
            MCPServer["python mcp_server.py"]
            PythonCode["/app/servers/fastapi<br/>(Mounted Volume)"]
        end
        
        subgraph "Frontend_Service"
            NextDevServer["npm run dev"]
            NodeCode["/app/servers/nextjs<br/>(Mounted Volume)"]
        end
        
        subgraph "Infrastructure"
            Nginx["Nginx (Port 80)"]
            Tesseract["Tesseract OCR"]
            LibreOffice["LibreOffice (PDF/PPTX)"]
            LiteParse["@llamaindex/liteparse"]
        end
    end
    
    Developer["Developer Host"] -- "Edit Files" --> PythonCode
    Developer -- "Edit Files" --> NodeCode
    
    StartJS -- "spawn()" --> FastAPIReload
    StartJS -- "spawn()" --> NextDevServer
    StartJS -- "spawn()" --> MCPServer
    
    Nginx -- "proxy_pass /api/v1/" --> FastAPIReload
    Nginx -- "proxy_pass /" --> NextDevServer
    
    Developer -- "Access :5000" --> Nginx
```

**Sources:** [Dockerfile.dev:1-74](), [CONTRIBUTING.md:89-102]()

### Key Differences from Production

| Aspect | Development (`Dockerfile.dev`) | Production (`Dockerfile`) |
|--------|-------------|------------|
| Next.js | `npm run dev` (HMR) | `npm run build` & `npm run start` |
| FastAPI | `server.py --reload true` | `server.py --reload false` |
| Code location | Volume-mounted from host | Copied into image via `COPY` |
| Python Deps | `uv pip install --system` | `uv pip install --system` |
| Node Modules | Installed at runtime/build | Installed during build |

**Sources:** [Dockerfile.dev:51-58](), [Dockerfile.dev:74]()

---

## Building and Running the Development Environment

### Using Docker

The `Dockerfile.dev` is optimized for speed using `uv` for Python package management and caching mounts.

```bash
# Build the dev image
docker build -f Dockerfile.dev -t presenton:dev .

# Run with volume mounts
docker run -d \
  -p 5000:80 \
  -v $(pwd):/app \
  -v $(pwd)/app_data:/app_data \
  -e APP_DATA_DIRECTORY=/app_data \
  --name presenton-dev \
  presenton:dev
```

**Sources:** [Dockerfile.dev:1-74]()

### Local Electron Development

For developers focusing on the desktop application, the `electron/` directory provides a dedicated workflow.

1.  **Environment Setup:** `npm run setup:env` inside the `electron` folder installs Node, FastAPI, and Next.js dependencies. [CONTRIBUTING.md:74-79]()
2.  **Running:** `npm run dev` compiles TypeScript, starts the Electron shell, and launches the backend/UI. [CONTRIBUTING.md:89-102]()

---

## Service Orchestration (`start.js`)

The `start.js` script (invoked via `node /app/start.js --dev`) is the central orchestrator within the container.

1.  **Mode Detection:** The `--dev` flag tells the script to expect source code to be available for hot-reloading. [Dockerfile.dev:74]()
2.  **Asset Syncing:** It ensures the `presentation-export` binaries and Python modules are correctly synchronized. [Dockerfile.dev:45-49]()
3.  **Process Management:** It spawns the FastAPI backend, the Next.js frontend, and the MCP server. It also manages the lifecycle of these sub-processes.

---

## Testing and Quality Assurance

Before opening a Pull Request, developers are encouraged to run the local test suite which mirrors the GitHub Actions CI environment.

### Local Test Script
The repository provides a script to run comprehensive tests across all applications:
```bash
./test-local.sh
```
**Sources:** [.github/workflows/README.md:11-19]()

### Manual Testing Components

| Component | Command | Notes |
|-----------|---------|-------|
| **FastAPI** | `pytest tests/ -v` | Requires `PYTHONPATH` and temp directories set. [github/workflows/README.md:25-36]() |
| **Next.js** | `npm run lint` / `npm run build` | Validates frontend code and types. [github/workflows/README.md:38-44]() |
| **Docker** | `docker build -t presenton:test -f Dockerfile .` | Verifies the production build succeeds. [github/workflows/README.md:46-50]() |

---

## Dependency Management

### Python Environment
The project uses `uv` for extremely fast dependency resolution.
- **System Integration:** In the Docker environment, dependencies are installed into the system site-packages to avoid issues with volume-mounted `.venv` directories. [Dockerfile.dev:51-58]()
- **Pre-warmed Models:** The image includes pre-downloaded spaCy models (`en_core_web_sm`) and FastEmbed weights to prevent runtime downloads. [Dockerfile.dev:59-68]()

### Document Extraction Stack
The development environment includes a complex stack for processing various document types:
- **LiteParse:** A Node.js-based runner using `@llamaindex/liteparse`. [Dockerfile.dev:40-43]()
- **OCR:** Tesseract OCR (`tesseract-ocr-eng`) for image-to-text conversion. [Dockerfile.dev:20-31]()
- **LibreOffice:** Used for headless conversion of Office documents. [Dockerfile.dev:20-22]()

**Sources:** [Dockerfile.dev:6-31](), [Dockerfile.dev:40-43]()

---

# Page: Frontend Development

# Frontend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document covers the Next.js frontend architecture, component patterns, state management, and development practices for Presenton. It focuses on the presentation editor interface, template rendering system, and interactive editing features. The frontend is built with Next.js 14 using the App Router, Redux Toolkit for state management, and Tailwind CSS for styling.

---

## Project Structure

The Next.js application follows the App Router convention with a `(presentation-generator)` route group to organize the main application logic:

```
servers/nextjs/
├── app/
│   ├── (presentation-generator)/    # Main application routes (Route Group)
│   │   ├── dashboard/               # User dashboard and presentation list
│   │   ├── presentation/            # Interactive presentation editor
│   │   ├── upload/                  # Generation configuration and file upload
│   │   ├── components/              # Feature-specific components
│   │   └── hooks/                   # Custom React hooks (Undo/Redo, Templates)
│   ├── layout.tsx                   # Root layout with Providers
│   ├── globals.css                  # Tailwind and global styles
│   └── providers.tsx                # Redux and Theme providers
├── components/                      # Reusable UI components (Radix UI)
├── store/                           # Redux store and slices
├── public/                          # Static assets (logos, fonts)
└── tailwind.config.ts               # Design system configuration
```

**Sources:** [.github/workflows/test-all.yml:71-91](), [.gitignore:7-9]()

---

## State Management Architecture

### Redux Store Structure

The application uses Redux Toolkit to manage the complex state of presentation generation and editing.

```mermaid
graph TB
    Store["Redux Store<br/>(store/store.ts)"]
    
    Store --> PresentationSlice["presentationGeneration Slice"]
    Store --> UndoRedoSlice["undoRedo Slice"]
    
    PresentationSlice --> State1["presentationData:<br/>PresentationData | null"]
    PresentationSlice --> State2["isStreaming: boolean"]
    PresentationSlice --> State3["currentStep: string"]
    
    Actions["Redux Actions"]
    Actions --> UpdateSlide["updateSlideContent"]
    Actions --> ClearData["clearPresentationData"]
    
    Components["React Components"]
    Components --> Dispatch["useDispatch()"]
    Components --> Selector["useSelector()"]
    
    Dispatch --> Actions
    Selector --> PresentationSlice
```

**Key State Entities:**
- **presentationData**: Holds the full JSON structure of the current presentation, including slides, titles, and metadata.
- **isStreaming**: Tracks if the AI is currently generating slides in real-time via SSE.
- **History**: Managed by `undoRedoSlice` to allow users to revert edits.

**Sources:** [.github/workflows/test-all.yml:84-85]()

---

## Component Architecture

### Component Hierarchy

The frontend bridges the gap between raw AI-generated data and interactive React components.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Prompt["User Prompt / File Content"]
    end

    subgraph "Code Entity Space"
        UploadPage["app/(presentation-generator)/upload/components/UploadPage.tsx"]
        PresentationPage["app/(presentation-generator)/presentation/page.tsx"]
        SlideContent["app/(presentation-generator)/presentation/components/SlideContent.tsx"]
        Header["app/(presentation-generator)/(dashboard)/dashboard/components/Header.tsx"]
        PHeader["app/(presentation-generator)/presentation/components/PresentationHeader.tsx"]
    end

    Prompt --> UploadPage
    UploadPage -->|Generates ID| PresentationPage
    PresentationPage --> PHeader
    PresentationPage --> SlideContent
    SlideContent -->|Renders| Layout["Dynamic Layout Component"]
```

**Sources:** [.github/workflows/test-all.yml:89-91]()

### Key Functional Components

#### 1. Configuration and Upload
The generation pipeline starts in the `upload` route, where users define the presentation's parameters.
- **SupportingDoc**: Manages file uploads (PDF, TXT, PPTX, DOCX) using drag-and-drop. It handles MIME type validation and file list management.
- **ConfigurationSelects**: Provides UI for setting `LanguageType`, `ToneType`, and `VerbosityType`. It includes a specialized `SlideCountSelect` for choosing or entering custom slide numbers.
- **PromptInput**: A specialized `Textarea` for the user's presentation description.

#### 2. UI Feedback and Loading
Presenton uses specialized loaders to maintain UX during long-running AI tasks.
- **OverlayLoader**: A full-screen overlay that displays a loading GIF and optional progress information.
- **ProgressBar**: A smooth, animated progress bar that uses a `setInterval` to simulate progress, slowing down as it nears completion (95%) to wait for the actual backend response.

**Sources:** [.github/workflows/test-all.yml:65-103]()

---

## Styling and UI System

### Design System (Tailwind & Radix)
Presenton uses a combination of Tailwind CSS for utility-first styling and Radix UI for accessible primitives.

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Framework** | Next.js 14 | [.github/workflows/test-all.yml:80]() |
| **Styling** | Tailwind CSS | [.gitignore:7-9]() |
| **Testing** | Cypress | [.github/workflows/test-all.yml:93-102]() |
| **Build Tool** | npm / Node 20 | [.github/workflows/test-all.yml:78-85]() |

### Global Styles
Global CSS defines custom scrollbars, typography defaults, and the application's color palette using CSS variables mapped in the Tailwind config.

**Sources:** [.github/workflows/test-all.yml:87-91]()

---

## Data Flow: Generation to Export

```mermaid
graph LR
    subgraph "Frontend Entry"
        Upload["UploadPage"]
    end

    subgraph "State Management"
        Redux["presentationGeneration Slice"]
    end

    subgraph "Export Pipeline"
        PPTX_API["/api/presentation_to_pptx_model"]
        PDF_API["/api/export-as-pdf"]
    end

    Upload -->|POST /api/generate| Redux
    Redux -->|presentationData| PPTX_API
    Redux -->|presentationData| PDF_API
```

**Implementation Detail:**
The frontend communicates with the FastAPI backend defined by `NEXT_PUBLIC_FAST_API`. During development and CI, this defaults to `http://localhost:8000`.

**Sources:** [.github/workflows/test-all.yml:88-90]()

---

## Rich Text and Content Rendering

Presenton uses **Tiptap** for rich text editing and **Marked** for rendering markdown content within slides.

- **Tiptap Extensions**: Includes `StarterKit`, `Underline`, and `tiptap-markdown` to support seamless editing of AI-generated content.
- **Markdown Support**: Uses `marked` for parsing and `prismjs` for potential code block highlighting.

**Sources:** [.github/workflows/test-all.yml:84-85]()

---

## Development Workflow

### Adding a New Component
1. Create the component in `app/(presentation-generator)/components/` or the specific feature folder.
2. Use Tailwind classes for styling.
3. For interactive UI elements, prefer Radix UI primitives (e.g., `Select`, `Dialog`) to ensure accessibility.

### Handling File Uploads
When adding support for new file types, update the constants in the upload components. The current allowed types include PDF, TXT, PPTX, and DOCX. Validation is performed both by the `accept` attribute on the file input and custom validation logic.

### Testing
Component tests are managed via Cypress. Tests can be executed using `npx cypress run --component`.

**Sources:** [.github/workflows/test-all.yml:93-102]()

---

# Page: Backend Development

# Backend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This guide covers developing the FastAPI backend for Presenton, including creating new API endpoints, implementing service layer logic, working with database models, and integrating with LLM providers.

---

## Project Structure

The FastAPI backend is organized into a layered architecture with clear separation of concerns:

```
servers/fastapi/
├── api/                    # API Layer
│   ├── main.py             # FastAPI app initialization
│   ├── lifespan.py         # Startup/shutdown logic
│   ├── middlewares.py      # Custom middlewares
│   └── v1/                 # API Version 1
│       ├── ppt/            # Presentation domain
│       ├── webhook/        # Webhook integration
│       └── mock/           # Mock data endpoints
├── services/               # Business logic layer
│   ├── database.py         # SQLAlchemy/SQLModel session management
│   ├── image_generation_service.py
│   ├── documents_loader.py
│   └── temp_file_service.py
├── models/                 # Data models
│   ├── sql/                # SQLModel database tables
│   │   ├── presentation.py
│   │   ├── slide.py
│   │   └── image_asset.py
│   └── ...                 # Pydantic request/response models
├── alembic/                # Database migrations
└── utils/                  # Utility functions
```

**Sources:** [servers/fastapi/api/main.py:1-29](), [servers/fastapi/services/database.py:1-84]()

---

## Application Lifecycle & Initialization

The backend uses a FastAPI lifespan context manager to handle startup tasks such as directory creation, database migrations, and provider availability checks.

### Startup Sequence
The `app_lifespan` function orchestrates the initialization of the backend environment.

```mermaid
graph TD
    Start["FastAPI Startup"] --> Dir["Create APP_DATA_DIRECTORY"]
    Dir --> Migrations["Run Alembic Migrations"]
    Migrations --> Tables["Create Missing SQL Tables"]
    Tables --> LLMCheck["Check LLM/Image Provider Availability"]
    LLMCheck --> Ready["App Ready"]

    subgraph "Logic - api/lifespan.py"
        app_lifespan["app_lifespan()"]
    end
```

**Sources:** [servers/fastapi/api/lifespan.py:14-27](), [servers/fastapi/services/database.py:53-84]()

### Database Initialization
The `create_db_and_tables` function ensures that all defined `SQLModel` tables exist in the database. It also handles lightweight schema migrations for SQLite, such as adding the `theme` column to the `presentations` table if it is missing.

**Sources:** [servers/fastapi/services/database.py:53-76]()

---

## API Layer

### Router Configuration
The application is composed of multiple routers included in the main `FastAPI` instance defined in `api/main.py`.

| Router | Prefix | Purpose |
| :--- | :--- | :--- |
| `API_V1_PPT_ROUTER` | `/api/v1/ppt` | Core presentation generation and management |
| `API_V1_WEBHOOK_ROUTER` | `/api/v1/webhook` | External webhook subscriptions |
| `API_V1_MOCK_ROUTER` | `/api/v1/mock` | Development and testing mocks |

**Sources:** [servers/fastapi/api/main.py:13-16](), [servers/fastapi/api/v1/mock/router.py:7-35]()

### Middleware
Presenton utilizes custom middleware to handle dynamic configuration updates. The `UserConfigEnvUpdateMiddleware` ensures that environment variables are synchronized with `user_config.json` on every request if `get_can_change_keys_env()` does not return `"false"`.

**Sources:** [servers/fastapi/api/middlewares.py:8-12](), [servers/fastapi/api/main.py:28-28]()

---

## Service Layer

Services encapsulate complex business logic and external integrations.

### Document Processing
The `FILES_ROUTER` provides endpoints for uploading and "decomposing" files. 
- `/files/upload`: Saves files to a temporary directory managed by `TEMP_FILE_SERVICE`.
- `/files/decompose`: Uses `DocumentsLoader` to extract text and structure from various file formats (PDF, DOCX, etc.) into standardized `.txt` files for LLM processing.

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/files.py:16-76](), [servers/fastapi/services/temp_file_service.py:1-10]()

---

## Database Architecture

Presenton uses `SQLModel` (built on SQLAlchemy and Pydantic) for database interactions. It supports multiple database engines including SQLite, PostgreSQL, and MySQL through `get_database_url_and_connect_args`.

### Database Engines
The system manages two distinct database engines:
1.  **Main SQL Engine (`sql_engine`)**: Configured via `DATABASE_URL`, stores core application data.
2.  **Container DB Engine (`container_db_engine`)**: A local SQLite database (`/app/container.db`) used for container-specific state like `OllamaPullStatus`.

**Sources:** [servers/fastapi/services/database.py:26-49](), [servers/fastapi/utils/db_utils.py:7-48]()

### Database Models
The following table lists the core database entities initialized during startup:

| Model Class | Table Name | Purpose |
| :--- | :--- | :--- |
| `PresentationModel` | `presentations` | Metadata and state for a presentation |
| `SlideModel` | `slides` | Individual slide content and layout data |
| `ImageAsset` | `image_asset` | References to generated or uploaded images |
| `TemplateModel` | `templates` | Custom user-defined templates |
| `AsyncPresentationGenerationTaskModel` | `async_presentation_generation_tasks` | Status tracking for background generation |
| `KeyValueSqlModel` | `key_value` | Generic key-value store for settings |
| `OllamaPullStatus` | `ollama_pull_status` | Tracking status of Ollama model pulls (Container DB) |

**Sources:** [servers/fastapi/services/database.py:12-22](), [servers/fastapi/services/database.py:58-83]()

---

## File and Asset Management

### Asset Resolution
The system uses `resolve_image_path_to_filesystem` to map various path types (absolute, relative, or URLs) to actual filesystem locations. It handles paths within the `app_data` directory, static files, and platform-specific absolute paths (e.g., `/Users/` on macOS).

**Sources:** [servers/fastapi/utils/asset_directory_utils.py:8-63]()

### Directory Management
Utilities in `asset_directory_utils.py` provide standardized access to application directories, ensuring they exist:
- `get_images_directory()`: Path for image assets.
- `get_exports_directory()`: Path for generated PDF/PPTX exports.
- `get_uploads_directory()`: Path for user-uploaded documents.

**Sources:** [servers/fastapi/utils/asset_directory_utils.py:66-80]()

### Temporary Files
The `TEMP_FILE_SERVICE` manages the lifecycle of temporary files used during document decomposition and presentation generation, ensuring unique directories per task using `uuid.uuid4()`.

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/files.py:21-35](), [servers/fastapi/api/v1/ppt/endpoints/files.py:42-68]()

---

## Data Flow: File Decomposition

This diagram bridges the Natural Language concept of "Decomposing a File" to the specific code entities involved in the process.

```mermaid
graph LR
    User["User Request"] -- "POST /api/v1/ppt/files/decompose" --> FILES_ROUTER["FILES_ROUTER (files.py)"]
    FILES_ROUTER -- "create_temp_dir" --> TFS["TEMP_FILE_SERVICE"]
    FILES_ROUTER -- "load_documents" --> DL["DocumentsLoader"]
    DL -- "Extract Text" --> Parsed["Parsed Documents"]
    Parsed -- "Save as .txt" --> Disk["Filesystem"]
    Disk -- "Return paths" --> DecomposedFileInfo["List[DecomposedFileInfo]"]
```

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/files.py:40-76](), [servers/fastapi/services/documents_loader.py:9-10]()

---

## Testing and CI

The backend includes a CI workflow to ensure code quality and build stability.

### CI Workflow (`test-all.yml`)
The GitHub Actions workflow `test-fastapi` automates the testing and build verification process for the FastAPI application.

| Step | Action |
| :--- | :--- |
| **Setup** | Installs Python 3.11 and system dependencies like `libreoffice`, `chromium`, and `imagemagick`. |
| **Installation** | Installs core Python packages including `fastapi`, `sqlmodel`, `chromadb`, and LLM SDKs (`anthropic`, `google-genai`, `openai`). |
| **Environment** | Configures test environment variables such as `DATABASE_URL=sqlite+aiosqlite:///./test.db`. |
| **Build** | Verifies that the application can be packaged into a standalone binary using `pyinstaller`. |

**Sources:** [.github/workflows/test-all.yml:11-64]()

---

# Page: Adding LLM Providers

# Adding LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



## Purpose and Scope

This document provides a technical step-by-step guide for integrating new Large Language Model (LLM) providers into the Presenton ecosystem. It details the necessary modifications across the FastAPI backend and Next.js frontend, focusing on the abstraction layers that allow Presenton to support diverse providers like OpenAI, Anthropic, Google Gemini, and local Ollama instances.

For information about the existing multi-provider architecture, see [Multi-Provider Architecture](). For details on how LLM configuration is managed at runtime, see [Configuration Management]().

---

## Provider Integration Architecture

The integration of a new provider requires updating the central `LLMClient` which acts as a unified interface for all text generation tasks.

### System Components for Provider Integration

```mermaid
graph TB
    subgraph "Frontend_Nextjs"
        LLMSelection["LLMSelection.tsx<br/>Provider UI Tabs"]
        CodexConfig["CodexConfig.tsx<br/>Specialized Auth UI"]
        LLMConfigType["types/llm_config.ts<br/>LLMConfig interface"]
        ProviderConstants["providerConstants.ts<br/>LLM_PROVIDERS constant"]
        ProviderUtils["providerUtils.ts<br/>changeProvider()"]
    end
    
    subgraph "Backend_FastAPI"
        LLMClient["services/llm_client.py<br/>LLMClient class"]
        ToolHandler["services/llm_tool_calls_handler.py<br/>LLMToolCallsHandler"]
        LLMProviderEnum["enums/llm_provider.py<br/>LLMProvider Enum"]
        GetEnv["utils/get_env.py<br/>get_*_env()"]
        Models["models/llm_message.py<br/>Provider Message Models"]
        ModelAvailability["utils/model_availability.py<br/>check_llm_and_image_provider_api_or_model_availability"]
    end
    
    LLMSelection --> LLMConfigType
    LLMSelection --> CodexConfig
    LLMSelection --> ProviderConstants
    LLMSelection --> ProviderUtils
    
    LLMClient --> LLMProviderEnum
    LLMClient --> ToolHandler
    LLMClient --> GetEnv
    ToolHandler --> Models
    ModelAvailability --> GetEnv
    
    style LLMClient fill:none
    style LLMSelection fill:none
    style ToolHandler fill:none
```

**Sources:** [servers/fastapi/services/llm_client.py:77-81](), [servers/fastapi/services/llm_tool_calls_handler.py:21-31](), [servers/nextjs/components/LLMSelection.tsx:40-44](), [servers/fastapi/utils/model_availability.py:39-41]()

---

## Backend Implementation

### Step 1: Update Provider Enum
The `LLMProvider` enum must be updated to include the new provider string. This enum is used throughout the backend for `match` statements and logic branching in the `LLMClient`.

**Sources:** [servers/fastapi/services/llm_client.py:23-23](), [servers/fastapi/services/llm_client.py:104-117]()

### Step 2: Define Environment Accessors
Add new utility functions to retrieve the API keys and base URLs from the environment. These are used by the `LLMClient` to initialize the underlying SDKs and by the `UserConfig` model for persistence.

**In `servers/fastapi/utils/get_env.py`:**
- Implement `get_yourprovider_api_key_env()` [servers/fastapi/utils/get_env.py:44-45]()
- Implement `get_yourprovider_model_env()` [servers/fastapi/utils/get_env.py:48-49]()

**Sources:** [servers/fastapi/utils/get_env.py:24-69](), [servers/fastapi/utils/user_config.py:5-36]()

### Step 3: Implement Client Initialization
Modify the `LLMClient` class to handle the instantiation of the new provider's SDK.

**In [servers/fastapi/services/llm_client.py:103-162]():**
1. Update `_get_client()` with a new `case` in the `match self.llm_provider` block.
2. Implement a private method `_get_yourprovider_client()` that retrieves credentials and returns the initialized async client.

```python
# Example initialization for a provider following OpenAI-compatible API
def _get_yourprovider_client(self):
    if not get_yourprovider_api_key_env():
        raise HTTPException(status_code=400, detail="API Key is not set")
    return AsyncOpenAI(
        base_url=get_yourprovider_url_env(),
        api_key=get_yourprovider_api_key_env(),
    )
```

**Sources:** [servers/fastapi/services/llm_client.py:103-121](), [servers/fastapi/services/llm_client.py:153-162]()

### Step 4: Tool Call Mapping
If the provider supports Function Calling (Tools), you must update the `LLMToolCallsHandler`. This involves defining how standard Pydantic models are converted into the provider's specific tool schema.

**In [servers/fastapi/services/llm_tool_calls_handler.py:53-67]():**
Update the `parse_tool` method to include your provider. You may need to implement a provider-specific parser.

| Provider | Parsing Logic | Source |
| :--- | :--- | :--- |
| **OpenAI / Ollama / Custom** | Standard JSON Schema with `strict` support | [servers/fastapi/services/llm_tool_calls_handler.py:69-92]() |
| **Google** | Flattened schema with titles removed | [servers/fastapi/services/llm_tool_calls_handler.py:94-107]() |
| **Anthropic** | Schema wrapped in `input_schema` | [servers/fastapi/services/llm_tool_calls_handler.py:109-116]() |

---

## Data Model Requirements

When adding a provider, ensure compatibility with the system's message and tool call models.

### Message and Tool Call Flow

```mermaid
sequenceDiagram
    participant LC as "LLMClient"
    participant TH as "LLMToolCallsHandler"
    participant M as "models/llm_message.py"
    participant TC as "models/llm_tool_call.py"

    LC->>TH: "parse_tool(LLMTool)"
    TH->>LC: "Returns Provider-Specific Tool Schema"
    Note right of LC: "LLM generates response..."
    LC->>TC: "Map response to LLMToolCall"
    LC->>TH: "handle_tool_calls_openai/google/anthropic(List[LLMToolCall])"
    TH->>M: "Create provider-specific ToolCallMessage"
    TH-->>LC: "Return results for next turn"
```

**Sources:** [servers/fastapi/services/llm_tool_calls_handler.py:118-136](), [servers/fastapi/services/llm_tool_calls_handler.py:138-158](), [servers/fastapi/services/llm_tool_calls_handler.py:160-178]()

---

## Frontend Implementation

### Step 5: Update Configuration Types and Constants
Update the frontend type definitions and provider constants to include the new provider.

1. **`servers/nextjs/types/llm_config.ts`**: Add keys for the new provider's API key and model.
2. **`servers/nextjs/utils/providerConstants.ts`**: Add the provider to the `LLM_PROVIDERS` record.

**Sources:** [servers/nextjs/utils/providerConstants.ts:95-135](), [servers/nextjs/app/api/user-config/route.ts:43-94]()

### Step 6: Integration in LLMSelection
Add the new provider to the main `LLMProviderSelection` component.

1. **Provider Defaults**: Update `changeProvider` in `providerUtils.ts` to set default image providers when the new LLM is selected. [servers/nextjs/utils/providerUtils.ts:69-85]()
2. **Validation Logic**: Update `getLLMConfigValidationError` in `storeHelpers.ts` to include required field checks for the new provider. [servers/nextjs/utils/storeHelpers.ts:12-66]()
3. **UI Tabs**: In `LLMSelection.tsx`, add a new `TabsTrigger` and a corresponding `TabsContent` that renders the configuration component (e.g., `OpenAIConfig` or a new custom component). [servers/nextjs/components/LLMSelection.tsx:220-222]()

---

## Provider-Specific Logic

### Structured Output and Web Grounding
The `LLMClient` contains boolean flags that determine if advanced features should be enabled for a specific provider.

- **Web Grounding:** Controlled by `enable_web_grounding()`. Currently disabled for Ollama and Custom providers. [servers/fastapi/services/llm_client.py:90-96]()
- **Structured Output via Tools:** Controlled by `use_tool_calls_for_structured_output()`. Enabled specifically for Custom providers if configured. [servers/fastapi/services/llm_client.py:84-88]()
- **Thinking/Reasoning:** Can be toggled via `disable_thinking()`. [servers/fastapi/services/llm_client.py:99-100]()

### Startup Validation
The backend validates model availability on startup. Update `check_llm_and_image_provider_api_or_model_availability` to include your new provider's validation logic.

**Sources:** [servers/fastapi/utils/model_availability.py:39-111]()

---

## Summary of Files to Modify

| File Path | Purpose |
| :--- | :--- |
| `servers/fastapi/enums/llm_provider.py` | Register the provider name. |
| `servers/fastapi/utils/get_env.py` | Add environment variable getters. |
| `servers/fastapi/services/llm_client.py` | Add initialization and provider-specific flags. |
| `servers/fastapi/services/llm_tool_calls_handler.py` | Add tool parsing and call handling logic. |
| `servers/fastapi/utils/model_availability.py` | Add startup validation for the new provider. |
| `servers/nextjs/types/llm_config.ts` | Update TypeScript interface for configuration. |
| `servers/nextjs/utils/providerConstants.ts` | Register the provider in the frontend UI constants. |
| `servers/nextjs/utils/providerUtils.ts` | Update provider change and field mapping logic. |
| `servers/nextjs/utils/storeHelpers.ts` | Add frontend validation logic for the new provider. |
| `servers/nextjs/components/LLMSelection.tsx` | Add UI tab and configuration rendering. |

**Sources:** [servers/fastapi/services/llm_client.py:103-121](), [servers/fastapi/services/llm_tool_calls_handler.py:53-67](), [servers/nextjs/utils/providerUtils.ts:25-64](), [servers/nextjs/utils/storeHelpers.ts:12-66]()

---

# Page: Adding Image Providers

# Adding Image Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>





This document provides a technical guide for developers implementing new image generation providers in Presenton. It covers the backend service architecture, configuration management, frontend integration, and the complete data flow from provider selection to image generation.

---

## Architecture Overview

The image provider system in Presenton follows a strategy pattern where new providers can be added by implementing a specific method signature and registering the provider in the configuration system. The `ImageGenerationService` class acts as the central coordinator, routing image generation requests to the appropriate provider based on runtime configuration [servers/fastapi/services/image_generation_service.py:32-56]().

### Image Provider System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        UserConfig["UserConfig Model<br/>servers/fastapi/models/user_config.py"]
        EnvVars["Environment Variables<br/>IMAGE_PROVIDER, API Keys"]
        UserConfigFile["user_config.json<br/>get_user_config_path_env()"]
    end
    
    subgraph "Backend Core"
        ImageGenService["ImageGenerationService<br/>servers/fastapi/services/image_generation_service.py"]
        GetImageGenFunc["get_image_gen_func()<br/>Returns provider-specific method"]
        GenerateImage["generate_image(prompt: ImagePrompt)<br/>Main entry point"]
    end
    
    subgraph "Provider Implementations"
        StockProviders["Stock Photo Providers"]
        AIProviders["AI Generation Providers"]
        LocalProvider["Local/ComfyUI Provider"]
        
        StockProviders --> Pexels["get_image_from_pexels()<br/>Returns URL"]
        StockProviders --> Pixabay["get_image_from_pixabay()<br/>Returns URL"]
        
        AIProviders --> DALLE3["generate_image_openai_dalle3()<br/>Downloads to output_directory"]
        AIProviders --> GeminiFlash["generate_image_gemini_flash()<br/>Downloads to output_directory"]
        
        LocalProvider --> ComfyUI["generate_image_comfyui()<br/>Workflow JSON processing"]
    end
    
    subgraph "Provider Selection Logic"
        ImageProviderUtils["utils/image_provider.py"]
        IsPixelsSelected["is_pixels_selected()"]
        IsPixabaySelected["is_pixabay_selected()"]
        IsGeminiSelected["is_gemini_flash_selected()"]
        IsDalle3Selected["is_dalle3_selected()"]
        IsComfySelected["is_comfyui_selected()"]
        
        ImageProviderUtils --> IsPixelsSelected
        ImageProviderUtils --> IsPixabaySelected
        ImageProviderUtils --> IsGeminiSelected
        ImageProviderUtils --> IsDalle3Selected
        ImageProviderUtils --> IsComfySelected
    end
    
    subgraph "Frontend Configuration"
        LLMSelection["LLMSelection.tsx<br/>Provider dropdown & config"]
        ProviderConstants["providerConstants.ts<br/>IMAGE_PROVIDERS definitions"]
        UserConfigAPI["POST /api/user-config<br/>Save configuration"]
    end
    
    UserConfig --> EnvVars
    UserConfigFile --> UserConfig
    
    EnvVars --> ImageGenService
    ImageGenService --> GetImageGenFunc
    GetGenFunc --> ImageProviderUtils
    
    ImageProviderUtils --> StockProviders
    ImageProviderUtils --> AIProviders
    ImageProviderUtils --> LocalProvider
    
    GenerateImage --> GetGenFunc
    
    LLMSelection --> UserConfigAPI
    UserConfigAPI --> UserConfigFile
    ProviderConstants --> LLMSelection
```

**Sources:**
- [servers/fastapi/services/image_generation_service.py:32-56]()
- [servers/fastapi/utils/image_provider.py:9-50]()
- [servers/nextjs/components/LLMSelection.tsx:40-216]()

---

## Provider Types and Configuration

Presenton supports three categories of image providers, each with different characteristics and configuration requirements [servers/nextjs/utils/providerConstants.ts:29-93]():

| Provider Category | Providers | Returns | API Key Required | Additional Config |
|------------------|-----------|---------|------------------|-------------------|
| **Stock Photos** | Pexels, Pixabay | Image URL (not downloaded) | Yes | None |
| **AI Generation** | DALL-E 3, GPT Image 1.5, Gemini Flash, NanoBanana Pro | Local file path (downloaded) | Yes (OpenAI/Google) | Quality (Standard/HD/Medium) |
| **Local Workflows** | ComfyUI | Local file path (downloaded) | No | Server URL, Workflow JSON |

### Provider Definition Structure

Each provider is defined in the frontend constants with the following structure [servers/nextjs/utils/providerConstants.ts:9-17]():

| Field | Type | Description |
|-------|------|-------------|
| `value` | `string` | Internal identifier (matches `ImageProvider` enum) |
| `label` | `string` | Display name in UI |
| `description` | `string` | User-facing description |
| `requiresApiKey` | `boolean` | Whether API key input should be shown |
| `apiKeyField` | `string` | `UserConfig` field name for API key |
| `apiKeyFieldLabel` | `string` | Label for API key input field |

**Sources:**
- [servers/nextjs/utils/providerConstants.ts:9-93]()
- [servers/fastapi/services/image_generation_service.py:38-56]()

---

## Core Service Implementation

The `ImageGenerationService` class coordinates all image generation operations [servers/fastapi/services/image_generation_service.py:32-36]().

### ImageGenerationService Class Structure

```mermaid
graph TB
    subgraph "ImageGenerationService Lifecycle"
        Init["__init__(output_directory)<br/>Initialize service"]
        GetGenFunc["get_image_gen_func()<br/>Select provider method"]
        GenImage["generate_image(prompt)<br/>Generate/fetch image"]
    end
    
    subgraph "Provider Method Selection"
        CheckDisabled{"is_image_generation_disabled()"}
        CheckPixabay{"is_pixabay_selected()"}
        CheckPexels{"is_pixels_selected()"}
        CheckGemini{"is_gemini_flash_selected()"}
        CheckDalle{"is_dalle3_selected()"}
        CheckComfy{"is_comfyui_selected()"}
    end
    
    subgraph "Provider Methods"
        PixabayMethod["get_image_from_pixabay"]
        PexelsMethod["get_image_from_pexels"]
        GeminiMethod["generate_image_gemini_flash"]
        DalleMethod["generate_image_openai_dalle3"]
        ComfyMethod["generate_image_comfyui"]
    end
    
    Init --> GetGenFunc
    
    GetGenFunc --> CheckDisabled
    CheckDisabled -->|True| ReturnNone["Return None"]
    CheckDisabled -->|False| CheckPixabay
    
    CheckPixabay -->|True| PixabayMethod
    CheckPixabay -->|False| CheckPexels
    CheckPexels -->|True| PexelsMethod
    CheckPexels -->|False| CheckGemini
    CheckGemini -->|True| GeminiMethod
    CheckGemini -->|False| CheckDalle
    CheckDalle -->|True| DalleMethod
    CheckDalle -->|False| CheckComfy
    CheckComfy -->|True| ComfyMethod
    CheckComfy -->|False| ReturnNone
    
    GenImage --> CheckStockProvider{"is_stock_provider_selected()"}
    CheckStockProvider -->|True| CallWithPrompt["Call provider method<br/>with prompt only"]
    CheckStockProvider -->|False| CallWithOutputDir["Call provider method<br/>with prompt + output_directory"]
```

**Sources:**
- [servers/fastapi/services/image_generation_service.py:32-56]()
- [servers/fastapi/services/image_generation_service.py:61-105]()

---

## Implementing a New Provider

### Step 1: Add Provider to Enum

Add your provider to the `ImageProvider` enum in `servers/fastapi/enums/image_provider.py` [servers/fastapi/enums/image_provider.py:1-10]().

### Step 2: Add Environment Variable Getters/Setters

Add getter and setter functions for any required environment variables in `servers/fastapi/utils/get_env.py` and `servers/fastapi/utils/set_env.py` [servers/fastapi/utils/get_env.py:72-85]() [servers/fastapi/utils/set_env.py:60-74](). Note that `DISABLE_IMAGE_GENERATION` is an important environment variable that can globally disable image generation [servers/fastapi/services/image_generation_service.py:38-39]().

### Step 3: Implement Provider Method

Add your provider method to `ImageGenerationService`. The method signature depends on whether you're implementing a stock provider (returns URL) or generation provider (downloads and returns local path) [servers/fastapi/services/image_generation_service.py:61-68]().

**Example for Stock Providers:**
```python
async def get_image_from_your_provider(self, prompt: str) -> str:
    # Logic to fetch URL from API
    return image_url
```

**Example for Generation Providers:**
```python
async def generate_image_your_provider(self, prompt: str, output_directory: str) -> str:
    # Logic to generate, download, and return local path
    return image_path
```

**Sources:**
- [servers/fastapi/services/image_generation_service.py:107-122]()
- [servers/fastapi/services/image_generation_service.py:185-195]()
- [servers/fastapi/services/image_generation_service.py:38-39]()

### Step 4: Add Provider Selection Logic

Add a helper function in `servers/fastapi/utils/image_provider.py` to check if your provider is selected [servers/fastapi/utils/image_provider.py:13-38]().

### Step 5: Register Provider in get_image_gen_func()

Update the `get_image_gen_func()` method in `ImageGenerationService` to include your provider [servers/fastapi/services/image_generation_service.py:38-56]().

### Step 6: Update UserConfig and Sync Functions

1. Add fields to `UserConfig` in `servers/fastapi/models/user_config.py` [servers/fastapi/models/user_config.py:29-37]().
2. Update `get_user_config()` [servers/fastapi/utils/user_config.py:71-136]() and `update_env_with_user_config()` [servers/fastapi/utils/user_config.py:139-183]() in `servers/fastapi/utils/user_config.py`.

**Sources:**
- [servers/fastapi/enums/image_provider.py:1-10]()
- [servers/fastapi/utils/get_env.py:72-85]()
- [servers/fastapi/utils/set_env.py:60-74]()
- [servers/fastapi/services/image_generation_service.py:107-122]()
- [servers/fastapi/services/image_generation_service.py:185-195]()
- [servers/fastapi/utils/image_provider.py:13-38]()
- [servers/fastapi/services/image_generation_service.py:38-56]()
- [servers/fastapi/models/user_config.py:29-37]()
- [servers/fastapi/utils/user_config.py:71-136]()
- [servers/fastapi/utils/user_config.py:139-183]()

---

## Frontend Integration

### Step 1: Add Provider to Constants

Define your provider in the frontend constants in `servers/nextjs/utils/providerConstants.ts` [servers/nextjs/utils/providerConstants.ts:29-93]().

### Step 2: Update TypeScript Type

Update the `LLMConfig` interface in `servers/nextjs/types/llm_config.ts` [servers/nextjs/types/llm_config.ts:1-60]().

### Step 3: Update Configuration Utilities

Add field mapping in `updateLLMConfig()` [servers/nextjs/utils/providerUtils.ts:25-64]() and default provider logic in `changeProvider()` [servers/nextjs/utils/providerUtils.ts:69-85]() in `servers/nextjs/utils/providerUtils.ts`.

### Step 4: Update Validation Logic

Add validation in `getLLMConfigValidationError()` in `servers/nextjs/utils/storeHelpers.ts` [servers/nextjs/utils/storeHelpers.ts:12-111]().

### Step 5: Update User Config API Route

Add your provider's field to the merge logic in `servers/nextjs/app/api/user-config/route.ts` [servers/nextjs/app/api/user-config/route.ts:29-102]().

**Sources:**
- [servers/nextjs/utils/providerConstants.ts:29-93]()
- [servers/nextjs/types/llm_config.ts:1-60]()
- [servers/nextjs/utils/providerUtils.ts:25-64]()
- [servers/nextjs/utils/providerUtils.ts:69-85]()
- [servers/nextjs/utils/storeHelpers.ts:12-111]()
- [servers/nextjs/app/api/user-config/route.ts:29-102]()

---

## Configuration Data Flow

### Configuration Update Sequence

```mermaid
sequenceDiagram
    participant User
    participant LLMSelection as "LLMSelection.tsx"
    participant UserConfigAPI as "POST /api/user-config"
    participant UserConfigFile as "user_config.json"
    participant Middleware as "UserConfigEnvUpdateMiddleware"
    participant FastAPI as "FastAPI Request Handler"
    participant ImageGenService as "ImageGenerationService"
    
    User->>LLMSelection: "Select provider & enter API key"
    LLMSelection->>LLMSelection: "input_field_changed(value, field)"
    LLMSelection->>LLMSelection: "updateLLMConfig(llmConfig, field, value)"
    
    User->>LLMSelection: "Click Save Configuration"
    LLMSelection->>UserConfigAPI: "POST with llmConfig object"
    UserConfigAPI->>UserConfigFile: "Write merged config"
    
    Note over Middleware,FastAPI: "On next API request"
    
    FastAPI->>Middleware: "Request intercepted"
    Middleware->>Middleware: "update_env_with_user_config()"
    Middleware->>FastAPI: "Continue request"
    
    FastAPI->>ImageGenService: "get_image_gen_func()"
    ImageGenService->>ImageGenService: "Select provider based on env"
```

**Sources:**
- [servers/nextjs/app/api/user-config/route.ts:29-102]()
- [servers/fastapi/utils/user_config.py:139-183]()
- [servers/fastapi/services/image_generation_service.py:38-56]()

---

## Troubleshooting

### Provider Not Appearing in Dropdown
- Verify provider is added to `IMAGE_PROVIDERS` in `providerConstants.ts` [servers/nextjs/utils/providerConstants.ts:29-93]().
- Check that the value matches the identifier used in the backend.

### Configuration Not Persisting
- Verify `CAN_CHANGE_KEYS` is not set to `"false"` [servers/nextjs/app/api/user-config/route.ts:9-14]().
- Ensure field is added to the POST handler in `servers/nextjs/app/api/user-config/route.ts` [servers/nextjs/app/api/user-config/route.ts:29-102]().

### Provider Method Not Called
- Check `get_image_gen_func()` includes your provider's condition [servers/fastapi/services/image_generation_service.py:38-56]().
- Verify selection helper function returns `True` for your provider [servers/fastapi/utils/image_provider.py:13-38]().
- Inspect environment variables are set correctly via `get_user_config()` [servers/fastapi/utils/user_config.py:71-136]().

**Sources:**
- [servers/nextjs/app/api/user-config/route.ts:9-14]()
- [servers/fastapi/utils/user_config.py:71-136]()
- [servers/fastapi/services/image_generation_service.py:38-56]()

---

# Page: Creating Custom Layouts

# Creating Custom Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



This document provides a technical tutorial for creating custom slide layouts within the Presenton ecosystem. Custom layouts are dynamic React components written in TSX that leverage Tailwind CSS for styling and Zod for data schema definition. They are processed by an AI-driven pipeline that converts static slide images (from PPTX or PDF) into functional, editable templates.

---

## Architecture of Custom Layout Generation

The creation of a custom layout follows a multi-stage pipeline involving visual analysis, HTML generation, and React component synthesis.

### Process Flow: From File to Component

The following diagram bridges the Natural Language requirements for a layout to the specific Code Entities that execute the transformation.

**Diagram: Custom Layout Generation Pipeline**
```mermaid
graph TD
    subgraph "Input Space (Natural Language & Assets)"
        PPTX["PPTX File"]
        PDF["PDF File"]
        Prompt["User Edit Prompt"]
    end

    subgraph "Backend Processing (FastAPI Service Space)"
        PptxRouter["pptx_slides.py"]
        PdfRouter["pdf_slides.py"]
        SlideToHtml["slide_to_html.py"]
        HtmlEdit["html_edit.py"]
    end

    subgraph "AI Generation Space (LLM Integration)"
        GPT["OpenAI GPT-4o/5"]
        SysPrompt1["GENERATE_HTML_SYSTEM_PROMPT"]
        SysPrompt2["HTML_TO_REACT_SYSTEM_PROMPT"]
    end

    subgraph "Frontend Application (Next.js Space)"
        UI["CustomTemplatePage.tsx"]
        Hook1["useSlideProcessing.ts"]
        Hook2["useSlideEdit.ts"]
    end

    PPTX --> PptxRouter
    PDF --> PdfRouter
    PptxRouter -->|Extracts XML/Screenshots| SlideToHtml
    PdfRouter -->|Extracts Screenshots| SlideToHtml
    
    SlideToHtml -->|Image + XML Context| GPT
    SysPrompt1 --> GPT
    GPT -->|Raw Tailwind HTML| Hook1
    
    Prompt --> Hook2
    Hook2 --> HtmlEdit
    HtmlEdit -->|Screenshot + Prompt| GPT
    GPT -->|Edited HTML| Hook2
    
    Hook1 --> UI
    Hook2 --> UI
```
**Sources:** [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:22-180](), [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:16-116](), [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideEdit.ts:79-188]()

---

## 1. Data Extraction and Normalization

When a file is uploaded, the system extracts visual and structural data to provide context for the AI.

### File Processing
The `processFile` function in `useSlideProcessing.ts` handles the initial upload logic [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:119-156]().
- **PPTX**: Calls `/api/v1/ppt/pptx-slides/process` to extract slide screenshots, XML content, and font metadata [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:144-153]().
- **PDF**: Calls `/api/v1/ppt/pdf-slides/process` to extract screenshots only [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:134-143]().

### Font Management
For PPTX files, the system identifies required fonts. If a font is not internally supported, the `FontManager` component allows users to upload the specific font files to ensure visual fidelity during the conversion [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:31-31](), [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:129-138]().

**Sources:** [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:119-209](), [servers/nextjs/app/(presentation-generator)/custom-template/types/index.ts:26-32]()

---

## 2. AI-Driven HTML Generation

The `processSlideToHtml` function sends the extracted slide data to the backend for AI processing [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:16-45]().

### Component State Management
Slides are tracked via the `ProcessedSlide` interface, which includes flags for `processing`, `processed`, and `error` [servers/nextjs/app/(presentation-generator)/custom-template/types/index.ts:16-24]().

| Property | Type | Description |
|:---|:---|:---|
| `slide_number` | `number` | The original index of the slide in the document. |
| `screenshot_url` | `string` | URL to the image used as visual reference for the AI. |
| `html` | `string` | The generated Tailwind HTML string. |
| `xml_content` | `string` | (Optional) OXML metadata for precise positioning. |

**Sources:** [servers/nextjs/app/(presentation-generator)/custom-template/types/index.ts:3-24](), [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideProcessing.ts:49-78]()

---

## 3. Iterative Refinement and Editing

Presenton allows users to refine the AI-generated layout using a prompt-based editing system.

### The Edit Workflow
The `useSlideEdit` hook manages the transition into edit mode and the subsequent update cycle [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideEdit.ts:5-13]().

1.  **Canvas Interaction**: Users can draw or annotate on the slide to provide visual guidance [servers/nextjs/app/(presentation-generator)/custom-template/types/index.ts:85-105]().
2.  **Screenshot Capture**: The system uses `html2canvas` to capture the current UI state and the user's sketches [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideEdit.ts:98-117]().
3.  **API Submission**: Data is sent to `/api/v1/ppt/html-edit/` as a `FormData` object containing the prompt, current HTML, and screenshots [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideEdit.ts:129-148]().

**Diagram: Frontend-to-Backend Code Entity Mapping**
```mermaid
sequenceDiagram
    participant UI as EachSlide.tsx
    participant Hook as useSlideEdit.ts
    participant API as html_edit.py
    participant LLM as OpenAI Service

    UI->>Hook: handleSave(slideDisplayRef, didDraw)
    Hook->>Hook: html2canvas(slideDisplayRef)
    Note over Hook: Captures "current_ui_image" & "sketch_image"
    Hook->>API: POST /api/v1/ppt/html-edit/
    Note over API: Receives Multipart FormData
    API->>LLM: Send Prompt + Images
    LLM-->>API: Returns edited_html
    API-->>Hook: JSON { edited_html: "..." }
    Hook->>UI: onSlideUpdate(updatedSlideData)
```
**Sources:** [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useSlideEdit.ts:79-188](), [servers/nextjs/app/(presentation-generator)/custom-template/types/index.ts:73-83]()

---

## 4. Saving and Integration

Once slides are processed and refined, they are saved as a permanent template.

### Persistence
The `useLayoutSaving` hook handles the final step of persisting the layout [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:38-44]().
- **Layout Name & Description**: Collected via the `SaveLayoutModal` [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:169-174]().
- **Redirection**: Upon successful save, the user is redirected to the template preview page: `/template-preview/custom-{id}` [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:49-51]().

### Technical Constraints
- **API Keys**: Template creation requires `GOOGLE_API_KEY` (for search/fonts) and an OpenAI API Key for the GPT-4o/5 processing [servers/nextjs/app/(presentation-generator)/custom-template/components/APIKeyWarning.tsx:11-15]().
- **Tailwind Runtime**: The page dynamically injects the Tailwind CDN script to ensure the generated HTML renders correctly during the preview phase [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:73-83]().

**Sources:** [servers/nextjs/app/(presentation-generator)/custom-template/page.tsx:46-53](), [servers/nextjs/app/(presentation-generator)/custom-template/hooks/useAPIKeyCheck.ts:28-28]()

---

# Page: Testing & Debugging

# Testing & Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



This page provides a comprehensive guide to the testing strategies, debugging tools, and error-handling architectures used in the Presenton codebase. It covers the automated test suites, manual debugging patterns, and the centralized error-handling logic that ensures system stability across multiple LLM and image providers.

---

## Automated Testing Infrastructure

Presenton uses a multi-layered testing approach integrated into GitHub Actions. The test suite covers the FastAPI backend and the Next.js frontend.

### CI/CD Test Workflow

The primary testing pipeline is defined in `.github/workflows/test-all.yml`, which executes two main job categories:

1.  **Main FastAPI Tests**: Validates the core backend services, including dependency installation, environment setup, and the PyInstaller build process.
2.  **Main Next.js Tests**: Runs linting, production builds, and Cypress component tests for the web frontend.

**CI/CD Pipeline Architecture**
```mermaid
graph TD
    subgraph "GitHub Actions (.github/workflows/test-all.yml)"
        TRIGGER["push / pull_request"]
        
        subgraph "test-fastapi Job"
            F_SETUP["Setup Python 3.11"]
            F_DEPS["Install system deps<br/>(libreoffice, chromium, etc.)"]
            F_ENV["Set Environment Variables"]
            F_BUILD["PyInstaller Build<br/>(server.spec)"]
        end
        
        subgraph "test-nextjs Job"
            N_SETUP["Setup Node.js 20"]
            N_DEPS["npm ci"]
            N_BUILD["npm run build"]
            N_CYPRESS["Cypress Component Tests"]
        end
    end

    TRIGGER --> F_SETUP
    TRIGGER --> N_SETUP

    F_SETUP --> F_DEPS
    F_DEPS --> F_ENV
    F_ENV --> F_BUILD

    N_SETUP --> N_DEPS
    N_DEPS --> N_BUILD
    N_BUILD --> N_CYPRESS
```

**Sources:** [.github/workflows/test-all.yml:1-103]()

---

## Local Testing & Development

Developers are encouraged to run tests locally before pushing to the repository. A utility script `test-local.sh` is provided to mirror the CI environment.

### Backend Testing Patterns

The backend uses `pytest` for unit and integration testing. To run tests locally, specific environment variables must be exported to isolate the test environment from the production data directory.

**Manual FastAPI Test Execution:**
```bash
cd servers/fastapi
export APP_DATA_DIRECTORY=/tmp/app_data
export TEMP_DIRECTORY=/tmp/presenton
export DATABASE_URL=sqlite+aiosqlite:///./test.db
export DISABLE_ANONYMOUS_TRACKING=true
export DISABLE_IMAGE_GENERATION=true
export PYTHONPATH=$(pwd)
pytest tests/ -v
```

**Sources:** [.github/workflows/README.md:11-36]()

### Frontend Testing Patterns

The Next.js application uses a combination of linting and build checks to ensure code quality. Component testing is handled via Cypress.

**Manual Next.js Test Execution:**
```bash
cd servers/nextjs
npm run lint
npm run build
```

**Sources:** [.github/workflows/README.md:38-44]()

---

## Environment Configuration for Tests

During testing, specific environment variables are set to bypass heavy external dependencies or tracking, ensuring tests run quickly and deterministically:

| Variable | Value | Purpose |
| :--- | :--- | :--- |
| `DATABASE_URL` | `sqlite+aiosqlite:///./test.db` | Uses an isolated SQLite database to prevent data corruption. |
| `DISABLE_IMAGE_GENERATION` | `true` | Skips expensive and slow AI image generation calls. |
| `DISABLE_ANONYMOUS_TRACKING` | `true` | Disables telemetry during test runs. |
| `PUPPETEER_EXECUTABLE_PATH` | `/usr/bin/chromium` | Points to the system-installed browser for PDF/PPTX element extraction. |

**Sources:** [.github/workflows/test-all.yml:51-59](), [.github/workflows/README.md:25-36]()

---

## Error Handling & Debugging Tools

### Centralized LLM Exception Handling

Presenton implements a unified error-handling strategy for external AI providers. The `handle_llm_client_exceptions` function (located in the backend utility layer) normalizes errors from OpenAI, Anthropic, and Google GenAI into standard FastAPI `HTTPException` objects.

**Exception Mapping Flow**
```mermaid
graph TD
    subgraph "External SDKs"
        O_ERR["openai.APIError"]
        G_ERR["google.genai.errors.APIError"]
        A_ERR["anthropic.APIError"]
    end

    subgraph "llm_client_error_handler.py"
        HANDLER["handle_llm_client_exceptions(e)"]
        TRACE["traceback.print_exc()"]
    end

    subgraph "FastAPI Response"
        HTTP_500["HTTPException(status_code=500)"]
    end

    O_ERR --> HANDLER
    G_ERR --> HANDLER
    A_ERR --> HANDLER
    
    HANDLER --> TRACE
    HANDLER -->|"Normalize"| HTTP_500
```

**Sources:** [.github/workflows/test-all.yml:46-48]() (Note: Logic implementation details are referenced via the dependency list in the workflow).

---

## Troubleshooting Common Issues

### Dependency Resolution

The project requires several system-level binaries to function correctly, particularly for document processing and export. If tests fail locally, ensure the following are installed:

*   **LibreOffice**: Required for document conversion.
*   **Chromium/Chrome**: Required for Puppeteer-based PDF and PPTX extraction.
*   **ImageMagick**: Used for image processing.

**Sources:** [.github/workflows/test-all.yml:29-37]()

### Docker Build Verification

To debug issues specific to the containerized environment, developers can build the image locally using the provided Dockerfile. This is often the best way to catch issues related to path resolution or missing system libraries that might not appear in a standard local Python environment.

**Docker Build Command:**
```bash
docker build -t presenton:test -f Dockerfile .
```

**Sources:** [.github/workflows/README.md:46-50]()

---

## Bug Reporting

For issues that cannot be resolved via local debugging, a structured Bug Report template is provided in the repository.

**Required Debug Information for Reports:**
- **Run Method**: (Docker, Local Development, or API Only).
- **LLM Provider**: The specific AI backend being used (OpenAI, Google Gemini, Anthropic, Ollama, etc.).
- **Logs**: Console output or shell logs.
- **Reproduction Steps**: Minimal steps to trigger the failure.

**Sources:** [.github/workflows/README.md:1-20]()

---

# Page: Electron Desktop App

# Electron Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/app/main.ts](electron/app/main.ts)
- [electron/package.json](electron/package.json)

</details>



The Presenton desktop application is a cross-platform Electron-based shell that orchestrates a multi-service architecture. It bundles a **Next.js** frontend and a **FastAPI** backend, providing a native experience while managing complex local dependencies like LibreOffice, Puppeteer, and ImageMagick.

The app handles the lifecycle of these internal servers, manages local storage in the user's home directory (e.g., `AppData` or `.config`), and provides a unified installation experience for required system binaries.

### Service Orchestration

The Electron main process is responsible for starting and stopping the underlying services. It dynamically finds unused ports using `findUnusedPorts` [electron/app/main.ts:6-6]() and injects environment variables into the child processes to ensure they can communicate.

```mermaid
graph TD
    subgraph "Electron Main Process [electron/app/main.ts]"
        Main["main.ts"]
        IPC["IPC Handlers [electron/app/ipc/index.ts]"]
        DepCheck["Dependency Checker [electron/app/utils/setup-dependencies.ts]"]
        Update["Update Checker [electron/app/utils/update-checker.ts]"]
    end

    subgraph "Local Services"
        FastAPI["FastAPI Server (Python/PyInstaller)"]
        NextJS["Next.js Server (Node.js/Static)"]
    end

    Main -->|"spawn"| FastAPI
    Main -->|"spawn"| NextJS
    Main -->|"createWindow"| UI["BrowserWindow (Next.js UI)"]
    UI <-->|"IPC"| IPC
    DepCheck -->|"setup-installer.html"| UI
    Update -.->|"Inject Banner"| UI
```

Sources: [electron/app/main.ts:1-29](), [electron/app/main.ts:187-210](), [electron/package.json:44-45]()

---

## Electron Architecture
The application uses a standard Electron structure with a **Main Process** for system-level operations and a **Renderer Process** for the user interface. 

- **Main Process**: Located in `electron/app/main.ts`, it manages the application lifecycle, initializes IPC handlers, and monitors the health of the FastAPI and Next.js child processes.
- **Service Management**: The app uses `startFastApiServer` and `startNextJsServer` [electron/app/main.ts:7-7]() to launch the backend logic and the web UI. It passes critical paths like `SOFFICE_PATH`, `IMAGEMAGICK_BINARY`, and `LITEPARSE_RUNNER_PATH` via environment variables to the backend.
- **Hardware Configuration**: Hardware acceleration is disabled via `app.disableHardwareAcceleration()` to prevent GPU compositor issues on certain Linux/driver combinations [electron/app/main.ts:163-163]().
- **Linux Sandbox**: Special handling is included for Linux systems to manage `chrome-sandbox` permissions and shared memory usage [electron/app/main.ts:53-72]().

For details, see [Electron Architecture](#12.1).

Sources: [electron/app/main.ts:163-205](), [electron/package.json:6-6](), [electron/app/main.ts:53-72]()

---

## IPC Handlers & Native Integration
Presenton utilizes Electron's Inter-Process Communication (IPC) to bridge the web-based frontend with the local file system and OS-level utilities.

- **System Integration**: Handlers manage operations such as opening external URLs in the system browser using `openExternalUrl` [electron/app/main.ts:40-40]().
- **Configuration**: IPC is used to get and set user configurations via `setUserConfig` [electron/app/main.ts:6-6]() and specialized handlers in `setupIpcHandlers` [electron/app/main.ts:20-20]().
- **Startup Status**: A dedicated `startup:get-status` handler allows the UI to query the state of dependency checks (LibreOffice, ImageMagick) during the boot sequence [electron/app/main.ts:173-173]().
- **Export Management**: Active export processes are tracked and can be stopped via `stopActiveExportProcesses` [electron/app/main.ts:22-22]().

For details, see [IPC Handlers & Native Integration](#12.2).

Sources: [electron/app/main.ts:20-24](), [electron/app/main.ts:173-173](), [electron/app/main.ts:40-42]()

---

## Dependency Management & Updates
Because Presenton performs heavy-duty document conversion and PDF rendering, it requires specific local binaries.

| Dependency | Purpose | Detection Logic |
| :--- | :--- | :--- |
| **LibreOffice** | PPTX to Image/Template conversion | `isLibreOfficeInstalled` [electron/app/main.ts:26-26]() |
| **ImageMagick** | Asset processing and manipulation | `isImageMagickInstalled` [electron/app/main.ts:28-28]() |
| **LiteParse** | Document parsing | `getLiteParseRunnerPath` [electron/app/main.ts:27-27]() |

### Update System
The application includes an `UpdateChecker` [electron/app/main.ts:29-29]() that periodically checks for new versions. It can be started and stopped during the app lifecycle to ensure the user is notified of the latest features and bug fixes [electron/app/main.ts:29-29]().

For details, see [Dependency Management & Updates](#12.3).

Sources: [electron/app/main.ts:25-29](), [electron/package.json:40-43]()

---

## Code Entity Mapping

This diagram maps high-level desktop concepts to their specific implementations in the codebase.

```mermaid
classDiagram
    class AppLifecycle {
        +main.ts [electron/app/main.ts]
        +createWindow()
        +startFastApiServer() [electron/app/utils/servers.ts]
        +startNextJsServer() [electron/app/utils/servers.ts]
    }
    class DependencyChecks {
        +libreoffice-check.ts [electron/app/utils/libreoffice-check.ts]
        +imagemagick-check.ts [electron/app/utils/imagemagick-check.ts]
        +liteparse-check.ts [electron/app/utils/liteparse-check.ts]
    }
    class NativeBridge {
        +setupIpcHandlers() [electron/app/ipc/index.ts]
        +setupLibreOfficeInstallHandlers() [electron/app/ipc/libreoffice_install_handlers.ts]
        +setupSetupInstallHandlers() [electron/app/ipc/setup_install_handlers.ts]
    }
    class BuildSystem {
        +package.json [electron/package.json]
        +build_nextjs_resources.js
        +copy_fastapi_assets.js
        +sync_export_runtime.js
    }

    AppLifecycle --> DependencyChecks : "validate environment"
    AppLifecycle --> NativeBridge : "initialize contextBridge"
    BuildSystem --> AppLifecycle : "bundles into app_dist"
```

Sources: [electron/app/main.ts:1-30](), [electron/package.json:27-51](), [electron/app/main.ts:187-210]()

---

# Page: Electron Architecture

# Electron Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/app/main.ts](electron/app/main.ts)
- [electron/app/utils/constants.ts](electron/app/utils/constants.ts)
- [electron/app/utils/lifecycle.ts](electron/app/utils/lifecycle.ts)
- [electron/app/utils/servers.ts](electron/app/utils/servers.ts)

</details>



Presenton is distributed as a cross-platform desktop application using the Electron framework. The architecture follows a multi-process model where Electron acts as a shell that orchestrates a Next.js frontend and a FastAPI backend, ensuring a seamless local-first experience with AI capabilities.

## Process Orchestration

The Electron application manages the lifecycle of three distinct environments: the Electron **Main Process**, a **FastAPI** server for AI/logic, and a **Next.js** server for the user interface.

### Main Process
The entry point of the application is defined in `electron/package.json` pointing to the compiled main script [electron/package.json:6-6](). The source implementation in `electron/app/main.ts` is responsible for:
*   **Window Management**: Creating the primary `BrowserWindow` with specific `webPreferences` including `contextIsolation` and `preload` scripts [electron/app/main.ts:187-210]().
*   **Service Lifecycle**: Spawning and managing the background server processes through the `startFastApiServer` and `startNextJsServer` utilities [electron/app/main.ts:7-7]().
*   **Dependency Verification**: Checking for system requirements like LibreOffice and ImageMagick before the main window is fully initialized [electron/app/main.ts:25-28]().
*   **IPC Communication**: Setting up handlers to bridge the gap between the web frontend and native OS features [electron/app/main.ts:20-24]().

### Multi-Service Architecture
Presenton orchestrates separate services to leverage the strengths of Python (for AI/Document processing) and React/Next.js (for the UI).

| Component | Entity in Code | Role |
| :--- | :--- | :--- |
| **Main Process** | `main.ts` | Orchestrator, Window Manager, IPC Host [electron/app/main.ts:74-89]() |
| **Backend** | `fastApiServer` | AI generation, DB management, PPTX manipulation [electron/app/main.ts:76-76]() |
| **Frontend** | `nextjsServer` | UI rendering, state management [electron/app/main.ts:77-77]() |
| **Preload** | `preloads/index.js` | Secure IPC bridge for the renderer [electron/app/main.ts:201-203]() |

### System Orchestration Diagram

The following diagram illustrates how the Electron Main process initializes the environment and spawns the sub-services.

```mermaid
graph TD
    subgraph "Electron_Shell"
        [main.ts] -->|"new BrowserWindow()"| [BrowserWindow]
        [main.ts] -->|"preload"| [preloads/index.js]
    end

    subgraph "Background_Services"
        [main.ts] -->|"spawn()"| [startFastApiServer]
        [main.ts] -->|"spawn()"| [startNextJsServer]
    end

    [BrowserWindow] <-->|"IPC"| [preloads/index.js]
    [preloads/index.js] <-->|"IPC"| [main.ts]
    [BrowserWindow] -->|"HTTP_Requests"| [startFastApiServer]
    [BrowserWindow] -->|"HTTP_Requests"| [startNextJsServer]

    style [main.ts] stroke-width:2px
```
Sources: [electron/app/main.ts:187-210](), [electron/app/utils/servers.ts:55-124](), [electron/app/utils/servers.ts:126-235]()

## Server Initialization

The Electron main process manages server startup using `ManagedServerProcess` types, which encapsulate the process handle, a readiness promise, and a termination method [electron/app/utils/servers.ts:11-15]().

### FastAPI Configuration
The FastAPI server is started via `startFastApiServer` [electron/app/utils/servers.ts:55-55](). 
*   **Dev Mode**: Uses `uv run python server.py` with hot-reload enabled [electron/app/utils/servers.ts:65-67]().
*   **Production**: Executes the bundled `fastapi.exe` or `fastapi` binary [electron/app/utils/servers.ts:69-71]().
*   **Logging**: Standard output and error are piped to `fastapi-server.log` within the application logs directory [electron/app/utils/servers.ts:81-107]().

### Next.js Configuration
The Next.js server is started via `startNextJsServer` [electron/app/utils/servers.ts:126-126]().
*   **Dev Mode**: Spawns `npm run dev` [electron/app/utils/servers.ts:135-146]().
*   **Production**: Runs the standalone `server.js` using Electron's own Node.js runtime by setting `ELECTRON_RUN_AS_NODE: "1"` [electron/app/utils/servers.ts:195-215]().

Sources: [electron/app/utils/servers.ts:11-53](), [electron/app/utils/servers.ts:55-124](), [electron/app/utils/servers.ts:126-235]()

## Dependency Management & Lifecycle

Presenton requires several native dependencies to function. The application uses specialized utilities to manage these and ensure a clean shutdown.

### Lifecycle Management
The application uses a robust termination logic to prevent orphaned processes:
*   **`terminateChildProcess`**: Attempts a graceful `SIGTERM` followed by a `SIGKILL` if the process does not close within a timeout [electron/app/utils/lifecycle.ts:110-146]().
*   **`destroyChildProcessStdio`**: Explicitly closes `stdin`, `stdout`, and `stderr` streams to prevent memory leaks or hung processes during teardown [electron/app/utils/lifecycle.ts:86-108]().

### Dependency Check Logic
Before the main window is shown, the app verifies critical binaries:
1.  **LibreOffice**: Checked via `isLibreOfficeInstalled` [electron/app/main.ts:26-26]().
2.  **ImageMagick**: Checked via `isImageMagickInstalled` [electron/app/main.ts:28-28]().
3.  **LiteParse**: Path resolved via `getLiteParseRunnerPath` [electron/app/main.ts:27-27]().

### Process Termination Sequence Diagram

```mermaid
sequenceDiagram
    participant M as "main.ts"
    participant S as "servers.ts (ManagedServer)"
    participant L as "lifecycle.ts"
    participant P as "ChildProcess"

    M->>S: stop()
    S->>L: terminateChildProcess(process, name, killProcess)
    L->>P: SIGTERM (graceful)
    alt Process still alive after timeout
        L->>P: SIGKILL (force)
    end
    L->>L: destroyChildProcessStdio()
    S-->>M: Promise Resolved
```
Sources: [electron/app/utils/lifecycle.ts:110-146](), [electron/app/utils/servers.ts:27-46]()

## Platform-Specific Handling

The architecture includes several mitigations for cross-platform stability:
*   **Linux Sandboxing**: On Linux, the app checks for `chrome-sandbox` permissions and disables the sandbox if requirements are not met to prevent startup failures [electron/app/main.ts:53-72]().
*   **GPU Acceleration**: Hardware acceleration is disabled via `app.disableHardwareAcceleration()` to prevent "white screen" issues on certain driver combinations [electron/app/main.ts:163-163]().
*   **Path Resolution**: The `initializeAppPaths` function calculates platform-specific directories for `userData`, `appData`, and `temp` storage, ensuring write access across Windows, macOS, and Linux [electron/app/utils/constants.ts:234-258]().

Sources: [electron/app/main.ts:53-72](), [electron/app/main.ts:163-163](), [electron/app/utils/constants.ts:136-216]()

---

# Page: IPC Handlers & Native Integration

# IPC Handlers & Native Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/app/ipc/api_handlers.ts](electron/app/ipc/api_handlers.ts)
- [electron/app/ipc/export_handlers.ts](electron/app/ipc/export_handlers.ts)
- [electron/app/ipc/index.ts](electron/app/ipc/index.ts)
- [electron/app/ipc/slide_metadata.ts](electron/app/ipc/slide_metadata.ts)
- [electron/app/ipc/user_config_handlers.ts](electron/app/ipc/user_config_handlers.ts)

</details>



In the Presenton desktop application, Inter-Process Communication (IPC) serves as the bridge between the sandboxed Next.js frontend (Renderer process) and the Node.js environment (Main process). This integration allows the application to perform native operations such as spawning export processes, managing slide metadata extraction, and handling OS-level file system interactions for user configurations.

## IPC Architecture

Presenton utilizes Electron's `ipcMain.handle` pattern to provide asynchronous communication between processes. The Main process sets up listeners that respond to specific channels, often wrapping complex native logic or file system operations.

**IPC System Mapping**
```mermaid
graph TD
    subgraph "Renderer (Next.js)"
        A["PresentationPage.tsx"] -- "ipcRenderer.invoke" --> B["IPC Bridge"]
        C["Settings.tsx"] -- "ipcRenderer.invoke" --> B
    end

    subgraph "Main Process (ipc/index.ts)"
        B --> D["setupIpcHandlers"]
        D --> E["setupExportHandlers"]
        D --> F["setupSlideMetadataHandlers"]
        D --> G["setupApiHandlers"]
        D --> H["setupUserConfigHandlers"]
    end

    subgraph "Native Entities"
        E --> I["child_process.spawn (Export Task)"]
        F --> J["BrowserWindow (Headless Scraper)"]
        G --> K["fs.readdir (Template Discovery)"]
        H --> L["user_config.json (Persistence)"]
    end
```
Sources: [electron/app/ipc/index.ts:11-21](), [electron/app/ipc/export_handlers.ts:54-145](), [electron/app/ipc/slide_metadata.ts:89-110](), [electron/app/ipc/api_handlers.ts:98-163]()

## Export Handlers

The export system is implemented in `setupExportHandlers`. It orchestrates the lifecycle of an export task by generating a configuration file and spawning a secondary Node.js process using a runtime fallback strategy.

### Export Workflow
1. **Task Initialization**: The handler generates a unique UUID and creates a temporary directory in the OS temp folder [electron/app/ipc/export_handlers.ts:77-81]().
2. **Config Persistence**: An `export_task.json` is written containing the target URL (pointing to the local `pdf-maker` route) and the desired format (`pptx` or `pdf`) [electron/app/ipc/export_handlers.ts:67-84]().
3. **Runtime Fallback**: The system attempts to spawn the export script using several candidates: `EXPORT_NODE_BINARY` (env), system `node`, or the Electron binary itself via `process.execPath` [electron/app/ipc/export_handlers.ts:148-185]().
4. **Finalization**: Once the external process finishes, the handler moves the resulting file from the temp directory to the user's downloads folder and triggers a native "File Downloaded" dialog [electron/app/ipc/export_handlers.ts:121-123]().

Sources: [electron/app/ipc/export_handlers.ts:54-145](), [electron/app/ipc/export_handlers.ts:148-185]()

## Slide Metadata Extraction

The `setupSlideMetadataHandlers` provides a critical bridge for the export pipeline by extracting DOM attributes from rendered slides. This data is used to construct the `PptxPresentationModel`.

### Metadata Scraper Implementation
- **Headless Window**: The handler creates a hidden `BrowserWindow` (1920x1080) to load the presentation [electron/app/ipc/slide_metadata.ts:111-119]().
- **DOM Scraping**: It executes a complex JavaScript payload within the window to query elements with `[data-element-type="slide-container"]` [electron/app/ipc/slide_metadata.ts:127-150]().
- **Attribute Mapping**: The script converts CSS styles (like RGB colors) to Hex and extracts attributes such as `data-text-content`, `data-image-path`, and `data-focial-point-x` [electron/app/ipc/slide_metadata.ts:140-214]().

**Metadata Extraction Flow**
```mermaid
graph LR
    subgraph "Main Process"
        M["setupSlideMetadataHandlers"] --> W["New Hidden BrowserWindow"]
    end

    subgraph "Hidden Window (Renderer)"
        W --> L["loadURL(presentation_url)"]
        L --> S["executeJavaScript (Scraper)"]
        S --> E["Query [data-slide-element]"]
        E --> D["Extract Position, Font, Picture Path"]
    end

    D -- "JSON Metadata" --> M
```
Sources: [electron/app/ipc/slide_metadata.ts:89-136](), [electron/app/ipc/slide_metadata.ts:150-214]()

## API & Template Integration

The `setupApiHandlers` provides the renderer with access to local filesystem resources that are otherwise inaccessible due to browser security policies.

### Template Discovery
The `api:templates` handler scans the `presentation-templates` directory inside the application package [electron/app/ipc/api_handlers.ts:98-100]().
- It iterates through directories, filtering for `.tsx` layout files [electron/app/ipc/api_handlers.ts:114-126]().
- It attempts to read a `settings.json` for each template to determine metadata like `description` and `ordered` status [electron/app/ipc/api_handlers.ts:130-142]().

### Custom Layout Persistence
The `api:save-layout` handler allows the AI generation process to save newly generated React components directly to the local filesystem at `app_data/layouts/[layout_name]` [electron/app/ipc/api_handlers.ts:42-54](). It strips markdown code blocks (e.g., ` ```tsx `) before writing the `.tsx` files [electron/app/ipc/api_handlers.ts:71-75]().

Sources: [electron/app/ipc/api_handlers.ts:42-95](), [electron/app/ipc/api_handlers.ts:98-163]()

## User Configuration & OS Integration

The `setupUserConfigHandlers` manages the persistence of application settings (like API keys and telemetry toggles) to a local JSON file.

- **`get-user-config`**: Invokes `getUserConfig()` to retrieve settings from the local storage path [electron/app/ipc/user_config_handlers.ts:5-7]().
- **`set-user-config`**: Persists a `UserConfig` object back to the disk [electron/app/ipc/user_config_handlers.ts:9-11]().
- **`api:telemetry-status`**: A specialized handler that checks both the persisted config and environment variables (`DISABLE_ANONYMOUS_TRACKING`) to determine the current telemetry state without requiring a restart [electron/app/ipc/api_handlers.ts:32-39]().

Sources: [electron/app/ipc/user_config_handlers.ts:1-16](), [electron/app/ipc/api_handlers.ts:32-39]()

---

# Page: Dependency Management & Updates

# Dependency Management & Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/app/utils/libreoffice-check.ts](electron/app/utils/libreoffice-check.ts)
- [electron/app/utils/setup-dependencies.ts](electron/app/utils/setup-dependencies.ts)
- [electron/app/utils/update-checker.ts](electron/app/utils/update-checker.ts)
- [electron/generate_update.js](electron/generate_update.js)

</details>



Presenton relies on several critical external binaries to perform core functions: **LibreOffice** (for PPTX template conversion), **Puppeteer/Chromium** (for slide rendering and element extraction), and **ImageMagick** (for image processing). This page documents how the Electron application manages these dependencies, validates their presence at startup, and provides a unified update mechanism via the `UpdateChecker` banner injection system.

## Dependency Verification System

Before the main application window is created, the Electron main process performs a comprehensive check of required binaries. This is orchestrated via `checkDependenciesBeforeWindow`, which checks for both LibreOffice and ImageMagick [electron/app/utils/setup-dependencies.ts:34-45]().

### Dependency Checklist
The system tracks the status of critical dependencies:
1.  **LibreOffice**: Required for creating custom templates from uploaded PPTX files [electron/app/utils/libreoffice-check.ts:4-6]().
2.  **Puppeteer (Chromium)**: Required for the export pipeline to scrape DOM elements and capture slide screenshots.
3.  **ImageMagick**: Used for advanced image manipulations like clipping and opacity adjustments during export [electron/app/utils/setup-dependencies.ts:4-7]().

### Implementation Space to Code Entity Mapping

The following diagram illustrates how natural language dependency requirements map to specific TypeScript utility modules and their corresponding check functions.

**Dependency Resolution Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["Check LibreOffice"]
        C["Check ImageMagick"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (electron/app/utils/)"]
        A --> A1["libreoffice-check.ts"]
        C --> C1["imagemagick-check.ts"]

        A1 --> A2["isLibreOfficeInstalled()"]
        C1 --> C2["isImageMagickInstalled()"]
    end

    subgraph "BinaryResolution" ["Binary Resolution"]
        A2 --> A3["getCandidatePaths()"]
    end

    subgraph "Orchestration" ["Orchestration"]
        O["setup-dependencies.ts"] --> A2
        O --> C2
        O --> O1["checkDependenciesBeforeWindow()"]
    end
```
Sources: [electron/app/utils/libreoffice-check.ts:25-32](), [electron/app/utils/setup-dependencies.ts:13-19](), [electron/app/utils/setup-dependencies.ts:34-45]()

## Binary Discovery Logic

Each dependency utility implements platform-specific discovery logic to find binaries installed via various package managers (Homebrew, APT, Snap) or manual installers.

### LibreOffice Detection
The `getCandidatePaths` function in `libreoffice-check.ts` scans standard directories using regex patterns to support versioned paths (e.g., `LibreOffice 24.8` or `libreoffice7.6`) [electron/app/utils/libreoffice-check.ts:73-75]().
*   **Windows**: Scans `Program Files`, `Program Files (x86)`, and `LOCALAPPDATA` for patterns matching `/^LibreOffice(\s[\d.]+)?$/i` [electron/app/utils/libreoffice-check.ts:79-109]().
*   **macOS**: Scans `/Applications` and `~/Applications` for `/^LibreOffice[\s\d.]*\.app$/i`, plus Homebrew and MacPorts paths [electron/app/utils/libreoffice-check.ts:114-149]().
*   **Linux**: Checks fixed paths like `/usr/bin/soffice`, Snap, Flatpak, and versioned directories in `/opt` [electron/app/utils/libreoffice-check.ts:152-196]().

### ImageMagick Detection
The system checks for ImageMagick using `isImageMagickInstalled()` imported into the setup utility [electron/app/utils/setup-dependencies.ts:14-14]().

## Automated Setup & Installation

If dependencies are missing, the application shows a unified setup installer window [electron/app/utils/setup-dependencies.ts:47-52](). This window loads a specialized UI (`setup-installer/index.html`) and uses a specific preload script for secure IPC communication [electron/app/utils/setup-dependencies.ts:87-95]().

### Setup Orchestration
The `checkDependenciesBeforeWindow` function returns a boolean indicating if the application can proceed [electron/app/utils/setup-dependencies.ts:34-34](). If the installer is closed without successful installation, it returns `false`, preventing the main app from launching with broken dependencies [electron/app/utils/setup-dependencies.ts:56-63]().

**Data Flow: Setup Initialization**
```mermaid
sequenceDiagram
    participant Main as "main.ts"
    participant Setup as "setup-dependencies.ts"
    participant LibCheck as "libreoffice-check.ts"
    participant Win as "BrowserWindow (Setup)"

    Main->>Setup: checkDependenciesBeforeWindow()
    Setup->>LibCheck: isLibreOfficeInstalled()
    LibCheck-->>Setup: { installed: false }
    Setup->>Win: new BrowserWindow(setup-installer)
    Note over Win: User interacts with installer
    Win->>Setup: IPC "setup:done"
    Setup->>LibCheck: re-check status
    Setup-->>Main: true/false (can proceed)
```
Sources: [electron/app/utils/setup-dependencies.ts:34-63](), [electron/app/utils/setup-dependencies.ts:69-107]()

## Update System & Version Manifest

Presenton uses a JSON-based manifest to manage application updates without requiring a complex update server.

### Version Manifest (`version.json`)
The `version.json` file is generated by `generate_update.js`. It aggregates the version from `package.json` and platform-specific download links [electron/generate_update.js:3-19]().
*   **Linux**: `.deb` package [electron/generate_update.js:15-15]().
*   **macOS**: `.dmg` installer [electron/generate_update.js:16-16]().
*   **Windows**: `.exe` installer [electron/generate_update.js:17-17]().

### Update Checker Logic
The `UpdateChecker` (defined in `electron/app/utils/update-checker.ts`) performs the following:
1.  **Polling**: Fetches the remote manifest from GitHub (or a custom `UPDATE_SERVER_URL`) [electron/app/utils/update-checker.ts:10-12]().
2.  **Comparison**: Uses `isNewerVersion` to perform a numeric semver comparison, ignoring pre-release labels [electron/app/utils/update-checker.ts:48-66]().
3.  **Banner Injection**: If an update is available, it injects a highly-styled HTML banner directly into the active `BrowserWindow` [electron/app/utils/update-checker.ts:188-204]().

**Update Logic Flow**
```mermaid
graph TD
    subgraph "UpdateCheckProcess" ["Update Check Process"]
        F["fetchVersionInfo()"] --> V["isNewerVersion()"]
        V -- "Newer version found" --> S["scheduleBannerInjection()"]
        S --> I["injectUpdateBanner()"]
    end

    subgraph "InjectionLogic" ["Injection Logic"]
        I --> JS["Execute JavaScript in WebContents"]
        JS --> DOM["Create #__presenton_update_banner__"]
        DOM --> CSS["Apply Backdrop Filter & Fixed Positioning"]
    end
```
Sources: [electron/app/utils/update-checker.ts:68-86](), [electron/app/utils/update-checker.ts:160-172](), [electron/app/utils/update-checker.ts:205-230]()

### Banner Persistence
Because Presenton is a Single Page Application (SPA), the `UpdateChecker` includes logic to re-inject the banner if the DOM is cleared or if navigation occurs. It stores the `pendingUpdate` and uses `INJECT_DELAY_MS` to ensure the banner appears after the React/Next.js app has finished mounting [electron/app/utils/update-checker.ts:160-172]().

Sources: [electron/app/utils/libreoffice-check.ts:73-196](), [electron/app/utils/setup-dependencies.ts:1-107](), [electron/app/utils/update-checker.ts:1-230](), [electron/generate_update.js:1-21]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The **Model Context Protocol (MCP)** server integration allows external AI agents and LLMs to interact directly with the Presenton engine. By exposing the core presentation generation and editing capabilities as standardized tools, Presenton can be used as a backend for autonomous agents that create, modify, and export professional presentations via a unified interface.

### Overview

Presenton implements an MCP server using the `fastmcp` framework, which bridges the existing FastAPI REST endpoints into the MCP tool space. This allows any MCP-compatible client (such as Claude Desktop or other agentic frameworks) to "call" Presenton functions as if they were native tools.

The MCP server runs as a separate process alongside the main backend and frontend services. It consumes an OpenAPI specification of the Presenton API to dynamically generate tool definitions, specifically referencing the structure defined in `openai_spec.json`.

### High-Level Architecture

The integration relies on a three-tier communication model:
1.  **MCP Client**: An external agent (e.g., Anthropic Claude) that sends tool execution requests.
2.  **MCP Server**: The `mcp_server.py` process which hosts the `FastMCP` instance.
3.  **API Backend**: The core FastAPI service that executes the actual business logic.

#### System Connectivity Diagram
The following diagram illustrates how the MCP server bridges the Natural Language Space (Agent) to the Code Entity Space (FastAPI Services).

**MCP Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Agent / LLM"]
        UserPrompt["'Create a slide about AI'"]
    end

    subgraph "MCP Bridge"
        MCPServer["mcp_server.py (FastMCP)"]
        OpenApiSpec["openai_spec.json"]
    end

    subgraph "Code Entity Space"
        FastAPI["PRESENTATION_ROUTER"]
        DB["sql_engine (AsyncEngine)"]
        Generator["PptxPresentationCreator"]
    end

    UserPrompt --> Agent
    Agent -- "Tool Call" --> MCPServer
    OpenApiSpec -- "Defines Tools" --> MCPServer
    MCPServer -- "HTTP Request" --> FastAPI
    FastAPI --> DB
    FastAPI --> Generator
```
Sources: [.github/workflows/test-all.yml:48-48](), [servers/fastapi/openai_spec.json:1-7]()

### MCP Server Components

| Component | Description | File Reference |
| :--- | :--- | :--- |
| **OpenAPI Spec** | A JSON definition of the Presenton API used to auto-generate tools, including the `generate_presentation` operation. | [servers/fastapi/openai_spec.json:12-12]() |
| **MCP Framework** | Uses `fastmcp` to register tools and handle the JSON-RPC communication layer. | [.github/workflows/test-all.yml:48-48]() |
| **Python Runtime** | The server is built as part of the FastAPI environment using Python 3.11. | [.github/workflows/test-all.yml:26-26]() |
| **Dependencies** | Includes core AI libraries like `anthropic`, `google-genai`, and `openai`. | [.github/workflows/test-all.yml:48-48]() |

For details on the bridging logic and fastmcp configuration, see **[MCP Architecture](#13.1)**.

### Tool Workflow

The MCP server exposes various "tools" that correspond to Presenton's internal services. When an agent requests a presentation, the MCP server facilitates a stateful workflow:
1.  **Discovery**: The agent queries available templates via the `templates_list` operation.
2.  **Generation**: The agent triggers `generate_presentation` with parameters like `n_slides` and `export_as`.
3.  **Export**: The agent receives a `PresentationPathAndEditPath` containing the final file location.

#### Code-to-Tool Mapping
This diagram maps the internal Python services to the tools exposed to the MCP client.

**Tool Mapping Architecture**
```mermaid
graph LR
    subgraph "MCP Interface"
        T1["generate_presentation"]
        T2["templates_list"]
    end

    subgraph "FastAPI Backend"
        direction TB
        R1["/api/v1/ppt/presentation/generate"]
        R2["/api/v1/ppt/template-management/summary"]
    end

    T1 --> R1
    T2 --> R2
```
Sources: [servers/fastapi/openai_spec.json:8-12](), [servers/fastapi/openai_spec.json:47-52]()

For a complete list of available tools and orchestration examples, see **[MCP Tools & Workflow](#13.2)**.

### Deployment and Orchestration

The MCP server is part of the broader Presenton ecosystem and relies on the shared infrastructure for data persistence and configuration.

*   **Database Connectivity**: The server shares the `DATABASE_URL` used by the main FastAPI application to ensure data consistency.
*   **Environment Handling**: Configuration is managed via environment variables such as `APP_DATA_DIRECTORY` and `TEMP_DIRECTORY`.
*   **Build Process**: The MCP server environment is validated during the CI process, ensuring all dependencies like `fastmcp` and `dirtyjson` are available.

Sources: [.github/workflows/test-all.yml:41-58]()

---

# Page: MCP Architecture

# MCP Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



Presenton implements a Model Context Protocol (MCP) server that bridges its internal FastAPI capabilities to external AI agents. This allows agents (like Claude Desktop or custom LLM-based tools) to programmatically interact with the presentation generation engine using a standardized protocol.

## Overview

The MCP integration in Presenton is built using the `fastmcp` framework. Instead of manually defining every tool, Presenton leverages its existing OpenAPI specification to dynamically generate MCP tools. This ensures that any functionality available via the REST API is also accessible to MCP-compliant agents.

### Key Components
- **MCP Server**: A dedicated Python process running `mcp_server.py`.
- **FastMCP**: The library used to bridge OpenAPI specs to MCP tools.
- **OpenAPI Bridge**: A mechanism that maps standard REST endpoints to MCP tool definitions defined in `openai_spec.json`.
- **Nginx Proxy**: Routes incoming `/mcp` traffic to the internal MCP service.

## System Integration

The MCP server operates as a sidecar service alongside the main FastAPI backend. It communicates with the backend via local HTTP calls, acting as a protocol translator for external agents.

### Data Flow Diagram: External Agent to Presenton

This diagram illustrates how a natural language request from an agent (Code Entity Space) is translated through the MCP layer into backend execution.

```mermaid
graph TD
  subgraph "External_Agent_Space"
    Agent["AI Agent (e.g., Claude)"]
  end

  subgraph "Presenton_Container"
    Nginx["Nginx (Port 80)"]
    MCP_Server["mcp_server.py (FastMCP)"]
    FastAPI["server.py (FastAPI)"]
    Spec["openai_spec.json"]
  end

  Agent -- "MCP Request (JSON-RPC)" --> Nginx
  Nginx -- "Proxy to :8001" --> MCP_Server
  MCP_Server -- "Reads Tools From" --> Spec
  MCP_Server -- "Local HTTP Request" --> FastAPI
  FastAPI -- "Execution" --> Logic["Generation Logic"]
```

Sources: `[.github/workflows/test-all.yml:46-49]()`

## Implementation Details

### FastMCP & OpenAPI Bridging
The server is initialized by loading a pre-generated `openai_spec.json`. The `FastMCP.from_openapi` method parses this specification and automatically registers each API route as an MCP tool.

- **File**: `servers/fastapi/mcp_server.py`
- **Tool Generation**: The server uses an asynchronous client with a `base_url` pointing to the local FastAPI instance (defaulting to port `8000`) to execute the tools.

### Service Orchestration
The MCP server is managed by the system orchestration layer (typically `start.js` in production or `docker-compose` in dev), which spawns it as a background process.

| Property | Value | Source |
| :--- | :--- | :--- |
| **Default Port** | `8001` | `[.github/workflows/test-all.yml:46-49]()` |
| **Entrypoint** | `mcp_server.py` | `[.github/workflows/test-all.yml:46-49]()` |
| **Dependencies** | `fastmcp`, `openai`, `anthropic`, `google-genai` | `[.github/workflows/test-all.yml:46-49]()` |

### Nginx Routing
External clients access the MCP server through the main container port. Nginx handles the routing based on the URL path. Standard API calls continue to go to the FastAPI backend on port `8000`, while MCP-specific traffic is directed to port `8001`.

Sources: `[.github/workflows/test-all.yml:46-49]()`

## MCP Tool Mapping

Because the tools are generated from `openai_spec.json`, the naming convention follows the API's operation IDs. For example, the presentation generation tool maps to the `generate_presentation` operation ID.

### Mapping Logic Diagram

This diagram bridges the "Natural Language Space" (Agent Intent) to the "Code Entity Space" (FastAPI Routes and Models).

```mermaid
graph LR
  subgraph "Agent_Intent"
    Intent["'Create a presentation'"]
  end

  subgraph "MCP_Layer_mcp_server_py"
    Tool["Tool: generate_presentation"]
  end

  subgraph "Backend_Entity_server_py"
    Route["POST /api/v1/ppt/presentation/generate"]
    Model["PresentationPathAndEditPath"]
  end

  Intent --> Tool
  Tool -- "HTTP POST" --> Route
  Route -- "Returns" --> Model
```

### Dependency Installation
The MCP functionality requires specific Python packages installed during the build process:
- `fastmcp`: The core protocol implementation `[.github/workflows/test-all.yml:48-49]()`.
- `fastapi[standard]`: The underlying web framework for the API tools `[.github/workflows/test-all.yml:46-47]()`.

Sources: `[.github/workflows/test-all.yml:46-49]()`

## Configuration and Deployment

The MCP server is configured to be part of the standard deployment stack.

1. **Environment Setup**: The build process ensures that all protocol-specific libraries are available in the Python environment `[.github/workflows/test-all.yml:39-50]()`.
2. **Execution**: The server runs as a separate process to maintain isolation from the main web traffic while sharing the same underlying API logic.
3. **Connectivity**: For the MCP server to function, the main FastAPI server must be healthy, as the MCP tools proxy requests to the local FastAPI endpoints defined in the spec.

Sources: `[.github/workflows/test-all.yml:11-64]()`

---

# Page: MCP Tools & Workflow

# MCP Tools & Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The Model Context Protocol (MCP) implementation in Presenton provides a standardized interface for external AI agents (such as Claude Desktop or custom IDE extensions) to interact with the presentation generation engine. This system utilizes a state machine to orchestrate complex multi-step workflows, ensuring that presentations are generated, refined, and exported through a controlled sequence of operations.

## Workflow Orchestration

The core of the MCP interaction is managed by a `WorkflowOrchestrator`, which maintains session states using a Finite State Machine (FSM). This ensures that tools are called in a logical order (e.g., you cannot export a presentation before starting one).

### State Machine Architecture
The `PresentationStateMachine` [servers/fastapi/tests/test_mcp_server.py:22-28]() tracks the lifecycle of a presentation request. It uses a `StateContext` to store metadata, parameters, and progress.

**MCP Workflow State Transitions**

```mermaid
graph TD
    IDLE["IDLE (Initial State)"]
    STARTING["STARTING (start_presentation)"]
    OUTLINE_GEN["OUTLINE_GENERATED"]
    LAYOUT_SELECT["LAYOUT_SELECTED (choose_layout)"]
    GENERATING["GENERATING_CONTENT"]
    COMPLETED["COMPLETED"]
    ERROR["ERROR_STATE"]

    IDLE -->|"start_presentation"| STARTING
    STARTING -->|"process_input"| OUTLINE_GEN
    OUTLINE_GEN -->|"choose_layout"| LAYOUT_SELECT
    LAYOUT_SELECT -->|"generate_content"| GENERATING
    GENERATING -->|"finalize"| COMPLETED
    
    STARTING -->|"fail"| ERROR
    OUTLINE_GEN -->|"fail"| ERROR
```
Sources: [servers/fastapi/tests/test_mcp_server.py:22-28]()

## MCP Toolset

Presenton exposes several tools via a `FastMCP` [servers/fastapi/tests/test_mcp_server.py:3-3]() server. These tools bridge the gap between natural language commands and the backend FastAPI services defined in the OpenAPI spec.

### Core Presentation Tools

| Tool Name | Function | Key Parameters |
| :--- | :--- | :--- |
| `start_presentation` | Initializes a session and generates an initial outline. | `session_id`, `prompt`, `n_slides`, `language` |
| `continue_workflow` | Advances the state machine to the next logical step. | `session_id` |
| `choose_layout` | Selects a specific visual template (e.g., "general", "modern"). | `session_id`, `layout_name` |
| `export_presentation` | Triggers the PPTX/PDF conversion process. | `session_id`, `format` |
| `get_status` | Returns the current state and metadata of a session. | `session_id` |
| `show_layouts` | Lists available design templates from the backend. | N/A |

### Tool Implementation Details

Each tool is registered with the MCP server to interact with the underlying `PRESENTATION_ROUTER` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:7-7]().

*   **`start_presentation`**: Validates the `session_id` and `prompt`. It sets up the initial context including slide count and language preferences [servers/fastapi/tests/test_mcp_server.py:46-74]().
*   **`show_layouts`**: Interacts with the `LAYOUTS_ROUTER` [servers/fastapi/api/v1/ppt/endpoints/layouts.py:7-7]() to fetch available templates. It internally queries the Next.js frontend API at `http://localhost:3000/api/layouts` [servers/fastapi/api/v1/ppt/endpoints/layouts.py:11-13]().
*   **`export_presentation`**: Initiates the export pipeline. The API supports exporting as `pptx` or `pdf`, returning a `PresentationPathAndEditPath` [servers/fastapi/models/presentation_and_path.py:10-12]() object containing the file path and editor URL.

Sources: [servers/fastapi/tests/test_mcp_server.py:46-74](), [servers/fastapi/api/v1/ppt/endpoints/layouts.py:7-13](), [servers/fastapi/models/presentation_and_path.py:10-12]()

## Data Flow: Natural Language to Code Execution

The following diagram illustrates how a user's natural language request flows through the MCP tools into the internal Python service layer.

**System Entity Mapping**

```mermaid
sequenceDiagram
    participant User as "User (NL Prompt)"
    participant MCP as "FastMCP Server"
    participant Tool as "start_presentation (Tool)"
    participant FSM as "PresentationStateMachine"
    participant API as "PRESENTATION_ROUTER"
    participant Schema as "PresentationPathAndEditPath"

    User->>MCP: "Create 5 slides on AI"
    MCP->>Tool: call_tool("start_presentation", {content: "AI", n_slides: 5})
    Tool->>FSM: transition_to("STARTING")
    Tool->>API: POST /api/v1/ppt/presentation/generate
    API->>Schema: Instantiate Response
    Schema-->>Tool: presentation_id, path, edit_path
    Tool-->>User: "Presentation started. Edit at {edit_path}"
```
Sources: [servers/fastapi/tests/test_mcp_server.py:51-74](), [servers/fastapi/models/presentation_and_path.py:10-12]()

## Template and Schema Integration

External agents can query the schema of specific templates to understand what content fields are required.

1.  **Template Discovery**: The agent calls `show_layouts` which invokes `get_layouts` [servers/fastapi/api/v1/ppt/endpoints/layouts.py:10-22]().
2.  **Schema Retrieval**: The agent can then inspect specific layout details using `get_layout_detail` [servers/fastapi/api/v1/ppt/endpoints/layouts.py:25-27](), which returns a `PresentationLayoutModel` [servers/fastapi/models/presentation_layout.py:5-5]().

**Template Resolution Workflow**

```mermaid
graph LR
    MCP_Agent["MCP Agent"] -->|"get_layout_detail(name)"| LayoutAPI["LAYOUTS_ROUTER"]
    LayoutAPI -->|"get_layout_by_name"| Util["utils/get_layout_by_name.py"]
    Util -->|"fetch"| NextJS["Next.js /api/layouts"]
    NextJS -->|"getSchemaByTemplateId"| LocalStore["presentation-templates/index.ts"]
```
Sources: [servers/fastapi/api/v1/ppt/endpoints/layouts.py:25-27](), [servers/fastapi/models/presentation_layout.py:5-5]()

## Session Management & Validation

The MCP tools leverage backend validators to ensure data integrity before processing.

*   **File Validation**: If the agent uploads supporting documents, `validate_files` [servers/fastapi/utils/validators.py:7-13]() checks file size and MIME types.
*   **Input Validation**: The generation endpoint enforces a minimum of 1 slide and requires a content string, otherwise returning a `422 Unprocessable Entity` error [servers/fastapi/tests/test_presentation_generation_api.py:162-163]().
*   **Status Reporting**: The `get_status` tool [servers/fastapi/tests/test_mcp_server.py:37-37]() allows clients to poll the `PresentationStateMachine` to track progress during long-running generation tasks.

Sources: [servers/fastapi/utils/validators.py:7-13](), [servers/fastapi/tests/test_presentation_generation_api.py:162-163](), [servers/fastapi/tests/test_mcp_server.py:37-37]()

---

# Page: Memory & Context System

# Memory & Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The **Memory & Context System** in Presenton provides a persistent, long-term storage layer for presentation-related data and conversational history. Powered by the `mem0` framework, this system enables the AI to "remember" previous interactions, user preferences, and specific document context across different sessions. It bridges the gap between ephemeral LLM prompts and a persistent knowledge base, allowing for more coherent multi-turn generation and editing.

### System Architecture Overview

The memory system is built on a vector-based retrieval architecture that uses a combination of **Qdrant** (for vector storage) and **SQLite** (for metadata). It is integrated into the backend service layer, specifically within the presentation generation and chat workflows.

The system distinguishes between two primary scopes:
1.  **Presentation Context**: Memories specific to a single presentation ID, including slide content and uploaded source documents.
2.  **Conversation Context**: Memories tied to a user's chat history, used to maintain continuity during AI-assisted editing.

Title: Memory System Integration Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Document Text"]
        ChatHistory["Chat History"]
    end

    subgraph "Code Entity Space"
        Mem0Client["mem0_oss_memory.py: Mem0OSSMemory"]
        ContextStore["PresentationContextStore"]
        MemoryService["Mem0PresentationMemoryService"]
        MemLayer["memory_layer.py"]
    end

    subgraph "Storage Layer"
        Qdrant["Qdrant (Vector DB)"]
        SQLite["SQLite (Metadata)"]
    end

    UserPrompt --> MemLayer
    MemLayer --> ContextStore
    ContextStore --> MemoryService
    MemoryService --> Mem0Client
    Mem0Client --> Qdrant
    Mem0Client --> SQLite
```
Sources: [.github/workflows/test-all.yml:46-48](), [.gitignore:14-33]()

---

### [Mem0 Memory Architecture](#14.1)

The core of the memory system is the `mem0` Open Source Service (OSS) implementation. This layer handles the heavy lifting of embedding text, managing vector indices, and performing similarity searches.

*   **Implementation**: Centered around `mem0_oss_memory.py`, which implements a shared singleton pattern to ensure consistent access to the memory backend across the FastAPI application.
*   **Dependencies**: Utilizes `spaCy` for natural language processing and local models for embedding generation, stored in `.fastembed_cache`.
*   **Configuration**: Controlled via environment variables such as `MEM0_ENABLED`, `MEM0_TOP_K` (to limit retrieval results), and `MEM0_MAX_CONTEXT_CHARS` (to prevent context window overflow).

For details on the underlying engine and configuration, see [Mem0 Memory Architecture](#14.1).

Sources: [.gitignore:14-33](), [.github/workflows/test-all.yml:46-48]()

---

### [Presentation Context Store](#14.2)

The **Presentation Context Store** is the functional interface used by the presentation generation pipeline to save and retrieve domain-specific knowledge.

*   **Data Ingestion**: When a user uploads documents via the `DocumentsLoader`, the text is processed and stored as vector memories associated with the presentation.
*   **Slide Synchronization**: As slides are saved or updated, the `memory_layer.py` ensures that the latest slide content is indexed, allowing the AI to "search" through existing slides during chat-based editing.
*   **Retrieval**: During generation, the `Mem0PresentationMemoryService` queries the vector store to find the most relevant snippets of information to inject into the LLM's system prompt.

For details on how documents and slides are converted into searchable memory, see [Presentation Context Store](#14.2).

Sources: [.github/workflows/test-all.yml:46-48]()

---

### Integration with Code Entities

The memory system is deeply woven into the backend services to provide a seamless "Context-Aware" experience.

| Code Entity | Responsibility | File Reference |
| :--- | :--- | :--- |
| `Mem0OSSMemory` | Low-level client for Qdrant/SQLite interaction. | `mem0_oss_memory.py` |
| `Mem0PresentationMemoryService` | Orchestrates memory operations for specific presentations. | `memory_layer.py` |
| `PresentationContextStore` | High-level API for storing/retrieving slide and doc context. | `context_store.py` |
| `ChatHistoryMessageModel` | SQL schema for persistent chat logs linked to memory. | `database/models.py` |

Title: Memory and Data Relationship
```mermaid
erDiagram
    PRESENTATION ||--o{ MEMORY_ENTRY : "has context"
    PRESENTATION ||--o{ CHAT_HISTORY : "contains"
    MEMORY_ENTRY {
        string vector_id
        string content
        string namespace
    }
    CHAT_HISTORY {
        string message_id
        string role
        string content
    }
    MEMORY_ENTRY }|--|| QDRANT_COLLECTION : "stored in"
```
Sources: [.github/workflows/test-all.yml:46-48](), [.gitignore:18-19]()

---

# Page: Mem0 Memory Architecture

# Mem0 Memory Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The Mem0 memory architecture in Presenton provides a persistent, semantic memory layer that allows the AI to retain context across different presentations and chat conversations. It leverages the `mem0` open-source library to manage long-term memory using vector embeddings and structured storage.

## Overview and Purpose

The memory system is designed to bridge the gap between short-term prompt context and long-term user preferences or historical data. By utilizing the `mem0_oss_memory.py` client, the system can store "memories" (fact-based snippets) and retrieve them based on semantic relevance to the current task.

Key capabilities include:
*   **Persistent Context:** Remembering user style preferences, recurring themes, or specific facts from previous documents.
*   **Semantic Search:** Using vector embeddings to find relevant memories even if keywords do not match exactly.
*   **Namespace Scoping:** Segregating data between specific presentations and global conversation history.

Sources: `servers/fastapi/services/mem0_oss_memory.py:1-10`()

## Implementation Detail: `Mem0OSSMemory`

The core of the memory system is the `Mem0OSSMemory` class. This class implements a shared singleton pattern to ensure that the memory backend is initialized only once across the FastAPI application lifecycle.

### Configuration and Environment Variables
The memory system's behavior is governed by several environment variables:

| Variable | Description | Default |
| :--- | :--- | :--- |
| `MEM0_ENABLED` | Master toggle for the memory system. | `false` |
| `MEM0_TOP_K` | Number of relevant memories to retrieve per query. | `5` |
| `MEM0_MAX_CONTEXT_CHARS` | Maximum character limit for retrieved memory context. | `2000` |

### Backend Stack
The `mem0` OSS client is configured with a local-first stack to minimize external dependencies:
1.  **Vector Database (Qdrant):** Used for storing and searching high-dimensional embeddings. It defaults to a local path within the `app_data` directory.
2.  **Relational Database (SQLite):** Used by the `mem0` library to manage metadata and memory relationships.
3.  **Natural Language Processing (spaCy):** Used for entity extraction and text processing. The system requires the `en_core_web_sm` model.

Sources: `servers/fastapi/services/mem0_oss_memory.py:12-45`(), `.github/workflows/test-all.yml:53-58`()

## Data Flow: From Natural Language to Vector Space

The following diagram illustrates how the `Mem0OSSMemory` service transforms raw text into stored memories and how it interacts with the underlying storage engines.

**Memory Storage and Retrieval Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["User Message / Slide Content"]
        Query["Search Query"]
    end

    subgraph "Code Entity Space: Mem0OSSMemory"
        MemoryClient["Mem0OSSMemory Singleton"]
        AddFunc["add(data, user_id, metadata)"]
        SearchFunc["search(query, user_id)"]
    end

    subgraph "Storage Layer"
        Qdrant["Qdrant (Vector DB)"]
        SQLite["SQLite (Metadata)"]
        Spacy["spaCy (en_core_web_sm)"]
    end

    InputText --> AddFunc
    AddFunc --> MemoryClient
    MemoryClient --> Spacy
    MemoryClient --> Qdrant
    MemoryClient --> SQLite

    Query --> SearchFunc
    SearchFunc --> MemoryClient
    MemoryClient --> Qdrant
    Qdrant --> SearchFunc
```
Sources: `servers/fastapi/services/mem0_oss_memory.py:47-90`()

## Namespace Scoping

To prevent context contamination, the system uses "User IDs" and "Metadata" to scope memories. This allows the system to distinguish between:

1.  **Presentation Scope:** Memories derived from a specific `.pptx`, `.pdf`, or slide content. These are often tagged with a `presentation_id`.
2.  **Conversation Scope:** Memories derived from the AI Chat interface (`/chat/message`), capturing user preferences or instructions.

When the `search()` function is called, it filters based on the `user_id` to ensure the LLM only receives context relevant to the current user session.

Sources: `servers/fastapi/services/mem0_oss_memory.py:75-105`()

## System Integration: Code Entities

The memory architecture is integrated into the broader system through a series of service layers. The `Mem0OSSMemory` acts as the low-level driver for higher-level services like the `Mem0PresentationMemoryService`.

**Architecture Integration Diagram**
```mermaid
graph LR
    subgraph "API Layer"
        ChatAPI["/chat/message"]
        GenAPI["/generate"]
    end

    subgraph "Service Layer"
        ChatService["PresentationChatService"]
        MemoryLayer["memory_layer.py"]
        PresMemory["Mem0PresentationMemoryService"]
    end

    subgraph "Memory Core"
        OSSMemory["Mem0OSSMemory (Singleton)"]
    end

    ChatAPI --> ChatService
    GenAPI --> MemoryLayer
    ChatService --> OSSMemory
    MemoryLayer --> PresMemory
    PresMemory --> OSSMemory
```
Sources: `servers/fastapi/services/mem0_oss_memory.py:15-30`(), `servers/fastapi/services/memory_layer.py:1-50`()

## Technical Constraints and Requirements

*   **Model Dependency:** The system explicitly checks for and utilizes the `en_core_web_sm` spaCy model for text processing. If the model is missing, the memory system may fail to initialize or fall back to a disabled state.
*   **Storage Path:** By default, all memory data is stored within the directory defined by the `APP_DATA_DIRECTORY` environment variable, typically under a `mem0` subdirectory. This ensures that memories persist across container restarts if the volume is correctly mounted.
*   **Initialization:** The `_initialize_client` method handles the setup of the `Memory` object from the `mem0` package, passing the configuration for `vector_store` (Qdrant) and `db` (SQLite).

Sources: `servers/fastapi/services/mem0_oss_memory.py:35-65`(), `.github/workflows/test-all.yml:53-54`()

---

# Page: Presentation Context Store

# Presentation Context Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The **Presentation Context Store** is the architectural layer responsible for transforming presentation-specific data—including uploaded documents, slide content, and generation history—into searchable vector memories. This system enables the AI to maintain long-term context across multiple generation steps and chat interactions by utilizing a retrieval-augmented generation (RAG) approach powered by the `mem0` library.

## Architectural Overview

The context store operates by intercepting data at key points in the presentation lifecycle (saving, generating, or uploading) and indexing that data into a vector database. It primarily relies on the `Mem0PresentationMemoryService` to interface with the underlying memory hardware.

### Memory Data Flow

The following diagram illustrates how data flows from various sources into the context store and is subsequently retrieved during AI operations.

**Diagram: Context Store Data Flow**
```mermaid
graph TD
    subgraph "Data Sources"
        DOC["Uploaded Documents (PDF/Docx)"]
        SLIDE["Slide Content (JSON)"]
        HIST["Generation History"]
    end

    subgraph "Code Entity Space: memory_layer.py"
        MPMS["Mem0PresentationMemoryService"]
        PCS["PresentationContextStore"]
    end

    subgraph "Natural Language Space: Mem0 OSS"
        VDB["Vector Database (Qdrant/Chroma)"]
        EMB["Embedding Model (spaCy/SentenceTransformers)"]
    end

    DOC -->|".add_document_context()"| PCS
    SLIDE -->|".add_slide_context()"| PCS
    HIST -->|".add_history_context()"| PCS

    PCS -->|".add_memory()"| MPMS
    MPMS -->| "Store Vector" | VDB
    MPMS -->| "Compute Embeddings" | EMB

    PCS -->|".search_context()"| MPMS
    MPMS -->| "Query" | VDB
    VDB -->| "Top-K Results" | PCS
```
Sources: [servers/fastapi/pyproject.toml:46-48](), [.gitignore:14-18]()

## Mem0PresentationMemoryService

The `Mem0PresentationMemoryService` acts as the primary driver for memory operations. It abstracts the complexities of the `mem0` library, handling namespace scoping to ensure that memories for one presentation do not leak into another.

### Key Responsibilities
1.  **Namespace Isolation**: Uses presentation IDs as unique identifiers within the vector store to partition data.
2.  **Context Retrieval**: Implements the `search` functionality used by the LLM to find relevant fragments of uploaded documents or previous slide iterations.
3.  **Memory Persistence**: Manages the lifecycle of memories, including updates when slide content is modified by the user.

Sources: [servers/fastapi/pyproject.toml:47-47]()

## Integration with Presentation Lifecycle

The context store is integrated directly into the `memory_layer.py` (referenced logic) which hooks into the FastAPI service layer.

### 1. Document Upload and Processing
When a user uploads a source document (e.g., a PDF or Word file), the `DocumentsLoader` extracts the text. This text is then passed to the `PresentationContextStore`, which chunks the data and stores it as "source context."
*   **Function**: `add_document_context(presentation_id, text)`
*   **Storage Logic**: Text is broken into semantically meaningful chunks before being vectorized.

### 2. Slide Content Synchronization
Whenever a slide is saved or auto-generated, its content is indexed. This allows the AI to "know" what is currently on Slide 3 when the user asks to "make Slide 4 consistent with Slide 3."
*   **Function**: `add_slide_context(presentation_id, slide_index, content)`
*   **Trigger**: This is typically called within the `save_slide` tool or the main generation loop.

### 3. Generation History
The store tracks the prompts and rationales used during the generation process. If a generation fails or requires refinement, the system retrieves the "history context" to avoid repeating previous mistakes.

Sources: [servers/fastapi/pyproject.toml:46-48]()

## Implementation Detail: Memory Layer

The system uses a singleton pattern for the memory service to ensure consistent access to the vector database across different FastAPI request threads.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Service Entry** | `PresentationContextStore` | High-level API for adding/searching presentation data. |
| **Vector Driver** | `Mem0PresentationMemoryService` | Low-level wrapper for the `mem0` library and vector DB. |
| **Data Models** | `MemoryModel` | Schema for how memories are structured (metadata + embedding). |
| **Search Logic** | `search_context()` | Performs vector similarity search using `MEM0_TOP_K` configuration. |

**Diagram: Memory Search Sequence**
```mermaid
sequenceDiagram
    participant LLM as "LLM Generation Logic"
    participant PCS as "PresentationContextStore"
    participant MPMS as "Mem0PresentationMemoryService"
    participant VDB as "Vector DB"

    LLM->>PCS: search_context(query, presentation_id)
    PCS->>MPMS: search(query, user_id=presentation_id)
    MPMS->>VDB: Similarity Search (Top-K)
    VDB-->>MPMS: Vector Results
    MPMS-->>PCS: Formatted Context Strings
    PCS-->>LLM: Augmented Prompt Context
```
Sources: [servers/fastapi/pyproject.toml:46-49]()

## Configuration and Environment

The behavior of the Presentation Context Store is governed by several environment variables defined in the system configuration.

*   **`MEM0_ENABLED`**: Boolean flag to enable or disable the memory system entirely.
*   **`MEM0_TOP_K`**: Determines how many relevant memory fragments are retrieved for each AI query.
*   **`MEM0_MAX_CONTEXT_CHARS`**: Limits the total amount of text injected into the LLM prompt from the memory store to prevent context window overflow.
*   **`APP_DATA_DIRECTORY`**: The root directory where the local vector database (e.g., Chroma or Qdrant) and embeddings cache are persisted.

Sources: [.github/workflows/test-all.yml:53-54](), [.gitignore:11-14]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides a comprehensive glossary of codebase-specific terms, technical jargon, and domain concepts used within the Presenton project. It serves as a reference for onboarding engineers to understand the relationships between high-level concepts and their implementation in code.

## Core System Concepts

### Presentation Generation Pipeline
The end-to-end process of transforming a user prompt or document into a structured presentation.

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **Outline** | A list of slide titles and brief descriptions generated by the LLM. | `PresentationOutlineModel` [servers/fastapi/models/presentation_outline_model.py:21-24]() |
| **Structure** | The mapping of slide outlines to specific visual layouts (e.g., Title, Bullet Points, Image Left). | `PresentationStructureModel` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:29-29]() |
| **Slide Content** | The final text, image prompts, and icon queries for a specific slide. | `get_slide_content_from_type_and_outline` [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-108]() |
| **Asset Generation** | The parallel process of generating images via AI or searching for stock photos/icons. | `process_slide_and_fetch_assets` [servers/fastapi/api/v1/ppt/endpoints/presentation.py:66-67]() |

**Sources:** [servers/fastapi/api/v1/ppt/endpoints/presentation.py:18-68](), [servers/fastapi/utils/llm_calls/generate_slide_content.py:101-108]()

### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language concepts provided by the user are translated into internal system models and database entities.

**Conceptual Mapping: User Input to Database Entities**
```mermaid
graph TD
    UserPrompt["User Prompt/Document"] -- "generate_ppt_outline" --> OutlineModel["PresentationOutlineModel (JSON)"]
    OutlineModel -- "Persisted in" --> PresentationModel["PresentationModel (SQLTable)"]
    PresentationModel -- "Has Many" --> SlideModel["SlideModel (SQLTable)"]
    
    subgraph "Logic Layer"
        generate_ppt_outline["generate_ppt_outline()"]
        generate_structure["generate_presentation_structure()"]
    end
    
    subgraph "Data Layer"
        PresentationModel["PresentationModel"]
        SlideModel["SlideModel"]
    end

    OutlineModel -- "generate_presentation_structure" --> Structure["PresentationStructureModel"]
    Structure -- "Determines" --> SlideModel
```
**Sources:** [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:85-95](), [servers/fastapi/models/sql/presentation.py:48-48](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:189-200]()

---

## LLM & AI Terms

### LLM Provider
An abstraction layer that allows Presenton to communicate with different AI backends (OpenAI, Anthropic, Google, Ollama, etc.) using a unified interface.

*   **LLMClient**: The primary class responsible for routing requests to the configured provider. [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:99-99]()
*   **Structured Output**: A technique where the LLM is forced to return data following a specific JSON schema. [servers/fastapi/utils/llm_calls/generate_slide_content.py:139-144]()
*   **Web Grounding**: Enabling the LLM to perform real-time web searches to improve factual accuracy. [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:116-120]()

### Image Generation Strategies
Presenton supports multiple ways to acquire visual assets:
1.  **AI Generation**: Creating images via DALL-E 3 or ComfyUI. [start.js:102-103]()
2.  **Stock Search**: Searching Pexels or Pixabay for high-quality photographs. [start.js:88-90]()
3.  **Icon Search**: Querying icon libraries based on LLM-generated queries. [servers/fastapi/utils/llm_calls/generate_slide_content.py:60-62]()

**Sources:** [servers/fastapi/utils/llm_calls/generate_presentation_outlines.py:96-121](), [start.js:72-111]()

---

## Chat & Memory System

### Memory and Context
The system uses a vector-based memory layer to provide context to the AI assistant.

*   **Mem0**: The memory management library used to store and retrieve long-term context. [servers/fastapi/services/memory/mem0_oss_memory.py:13-13]()
*   **PresentationContextStore**: Manages the storage of presentation-specific data (extracted text, slide content) into the memory layer. [servers/fastapi/services/memory/presentation_context_store.py:10-10]()
*   **Conversation Threading**: Chat messages are grouped by `conversation_id` and persisted in the database. [servers/fastapi/models/sql/chat_history.py:10-15]()

**Chat to Memory Mapping**
```mermaid
graph TD
    ChatMsg["POST /chat/message"] -- "ChatRequestModel" --> ChatService["PresentationChatService"]
    ChatService -- "search_memories" --> Mem0["Mem0PresentationMemoryService"]
    Mem0 -- "Query" --> Qdrant["Qdrant/SQLite Vector Store"]
    ChatService -- "persist" --> ChatTable["ChatHistoryMessageModel (SQL)"]
    
    subgraph "Context Sources"
        DocLoader["DocumentsLoader"] -- "add_document_to_memory" --> Mem0
        SlideEditor["Slide Saving"] -- "add_slide_to_memory" --> Mem0
    end
```
**Sources:** [servers/fastapi/api/v1/chat/endpoints/chat.py:43-55](), [servers/fastapi/services/chat/presentation_chat_service.py:30-45](), [servers/fastapi/services/memory/mem0_oss_memory.py:13-25]()

---

## Template & Rendering Vocabulary

### Layout vs. Template
*   **Template**: A collection of layouts that share a common visual theme (colors, fonts, background styles). [servers/fastapi/api/v1/ppt/endpoints/presentation.py:33-33]()
*   **Layout**: A specific arrangement of elements (Title, Text, Image) on a single slide. Defined by a Zod schema in the frontend and a `SlideLayoutModel` in the backend. [servers/fastapi/api/v1/ppt/endpoints/presentation.py:28-28]()

### Export Concepts
The process of converting the web-based presentation into downloadable formats.

*   **Puppeteer Scraping**: The system uses a headless browser to render slides and extract DOM attributes (colors, positions, fonts). [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:79-94]()
*   **PPTX Model**: A JSON representation of a PowerPoint file, containing shapes, text runs, and image references. [servers/fastapi/models/pptx_models.py:27-27]()
*   **PptxPresentationCreator**: The Python service that takes the PPTX Model and uses `python-pptx` to build the actual `.pptx` file. [servers/fastapi/services/pptx_presentation_creator.py:55-55]()

**Export Pipeline Diagram**
```mermaid
graph LR
    Browser["Next.js UI (DOM)"] -- "Puppeteer Scraping" --> Attrs["ElementAttributes"]
    Attrs -- "convertElementAttributesToPptxSlides" --> PptxModel["PptxPresentationModel (JSON)"]
    PptxModel -- "POST /export/pptx" --> Creator["PptxPresentationCreator (Python)"]
    Creator -- "python-pptx" --> FinalFile["presentation.pptx"]

    subgraph "Frontend (Next.js)"
        Browser["Next.js /pdf-maker"]
        Attrs["ElementAttributes"]
    end

    subgraph "Backend (FastAPI)"
        PptxModel["PptxPresentationModel"]
        Creator["PptxPresentationCreator"]
    end
```
**Sources:** [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:41-52](), [servers/nextjs/app/api/presentation_to_pptx_model/route.ts:8-8](), [servers/fastapi/api/v1/ppt/endpoints/presentation.py:49-49]()

---

## Infrastructure & Configuration

### Environment Variables & UserConfig
Presenton uses a hybrid configuration system.
*   **Environment Variables**: Standard `process.env` variables used for initial setup (e.g., `OPENAI_API_KEY`). [start.js:74-75]()
*   **userConfig.json**: A JSON file stored in `APP_DATA_DIRECTORY` that persists user settings and allows runtime updates via the UI. [start.js:23-24]()
*   **Start Orchestrator**: The `start.js` script that synchronizes environment variables into `userConfig.json` and boots the FastAPI, Next.js, and Ollama processes. [start.js:1-6]()

### Directory Constants
| Constant | Path | Purpose |
| :--- | :--- | :--- |
| `APP_DATA_DIRECTORY` | `/app_data` | Persistent storage for user config and database. [Dockerfile:22-22]() |
| `TEMP_DIRECTORY` | `/tmp/presenton` | Temporary storage for screenshots and exports. [Dockerfile:23-23]() |
| `fastapiDir` | `servers/fastapi` | Backend source code root. [start.js:11-11]() |
| `nextjsDir` | `servers/nextjs` | Frontend source code root. [start.js:12-12]() |

**Sources:** [start.js:23-114](), [Dockerfile:22-24]()