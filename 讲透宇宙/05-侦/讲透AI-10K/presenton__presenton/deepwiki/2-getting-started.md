<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 2 Getting Started · fetched 2026-11-19 -->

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

