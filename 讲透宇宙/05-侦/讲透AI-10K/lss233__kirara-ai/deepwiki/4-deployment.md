<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · page 4 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/quickstarts/windows/scripts/启动.cmd](.github/quickstarts/windows/scripts/启动.cmd)
- [.github/workflows/docker-latest.yml](.github/workflows/docker-latest.yml)
- [.github/workflows/docker-tag.yml](.github/workflows/docker-tag.yml)
- [.github/workflows/quickstart-windows.yml](.github/workflows/quickstart-windows.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [Dockerfile](Dockerfile)
- [docker/start.sh](docker/start.sh)
- [tests/__init__.py](tests/__init__.py)

</details>



This document provides an overview of deployment strategies and system requirements for the `kirara-ai` chatbot framework. It covers the fundamental deployment patterns, environment setup, and configuration management needed to run `kirara-ai` in production environments.

For detailed containerized deployment instructions, see [Docker Deployment](#4.1). For Windows-specific deployment using pre-built executables, see [Windows Quickstart](#4.2).

## Deployment Architecture

The `kirara-ai` system follows a modular deployment architecture that can be configured for various runtime environments. The core application consists of a web server, plugin system, and data management layer that can be deployed as a single container or distributed across multiple instances.

```mermaid
graph TB
    subgraph "Deployment Environment"
        subgraph "Container Runtime"
            APP["kirara-ai Application"]
            VENV["Python Virtual Environment"]
            WEBUI["Web UI Assets"]
        end
        
        subgraph "System Dependencies"
            WKHTML["wkhtmltopdf"]
            FFMPEG["ffmpeg"]
            MAGIC["libmagic1"]
            FONTS["Sarasa Mono Font"]
        end
        
        subgraph "Data Layer"
            CONFIG["config.yaml"]
            DATA_DIR["data/"]
            PLUGINS["plugins/"]
            MEDIA["media/"]
        end
    end
    
    subgraph "External Services"
        LLM_APIS["LLM APIs\n(OpenAI, Claude, etc.)"]
        CHAT_PLATFORMS["Chat Platforms\n(Telegram, WeChat, QQ)"]
        NPM_REGISTRY["NPM Registry\n(kirara-ai-webui)"]
    end
    
    APP --> VENV
    APP --> CONFIG
    APP --> DATA_DIR
    VENV --> WEBUI
    
    APP --> WKHTML
    APP --> FFMPEG
    APP --> MAGIC
    APP --> FONTS
    
    APP <--> LLM_APIS
    APP <--> CHAT_PLATFORMS
    WEBUI <-- NPM_REGISTRY
```

Sources: [Dockerfile:1-58](), [docker/start.sh:1-36]()

## Deployment Options

### Containerized Deployment

The primary deployment method uses Docker containers with a multi-stage build process. The `Dockerfile` implements a two-stage build that separates the build environment from the runtime environment to minimize the final image size.

| Stage | Purpose | Base Image | Key Components |
|-------|---------|------------|----------------|
| Builder | Package Creation | `python:3.11-slim` | Build tools, wheel generation [Dockerfile:1-8]() |
| Runtime | Application Execution | `python:3.11-slim-bullseye` | System dependencies, web UI, application [Dockerfile:10-58]() |

### Native Installation

The system can also be deployed directly on host systems with Python 3.11+ installed. This approach requires manual installation of system dependencies and virtual environment management.

### Platform-Specific Packages

Windows deployments are supported through pre-built executables and quickstart workflows that bundle the Python runtime and dependencies into a single distribution package [.github/workflows/quickstart-windows.yml:15-117]().

Sources: [Dockerfile:1-11](), [.github/workflows/run-tests.yml:42-55]()

## System Requirements

### Runtime Dependencies

The application requires specific system-level dependencies for media processing and document generation:

```mermaid
graph LR
    subgraph "Core Dependencies"
        PYTHON["Python 3.11+"]
        PIP["pip"]
    end
    
    subgraph "System Libraries"
        WKHTML["wkhtmltopdf\n(PDF generation)"]
        FFMPEG["ffmpeg\n(Media processing)"]
        LIBMAGIC["libmagic1\n(File type detection)"]
    end
    
    subgraph "Utility Tools"
        CURL["curl\n(HTTP downloads)"]
        JQ["jq\n(JSON processing)"]
        UNZIP["unzip\n(Archive extraction)"]
    end
    
    subgraph "Fonts"
        SARASA["sarasa-mono-sc-regular.ttf\n(Chinese text rendering)"]
    end
    
    PYTHON --> PIP
    PIP --> WKHTML
    PIP --> FFMPEG
    PIP --> LIBMAGIC
    
    CURL --> JQ
    JQ --> UNZIP
```

Sources: [Dockerfile:18-28]()

### Web UI Integration

The deployment process automatically downloads and integrates the latest Web UI from the NPM registry. The `kirara-ai-webui` package is fetched dynamically during the build process and integrated into the application's web directory [Dockerfile:37-45]().

Sources: [Dockerfile:37-48]()

## Environment Configuration

### Data Directory Structure

The application uses a standardized data directory structure that is initialized during startup via scripts like `docker/start.sh`:

```mermaid
graph TD
    subgraph "Application Structure"
        APP_ROOT["/app"]
        
        subgraph "Data Directory"
            DATA_DIR["/app/data"]
            CONFIG_FILE["config.yaml"]
            VENV_DIR["venv/"]
            PLUGINS_DIR["plugins/"]
            MEDIA_DIR["media/"]
        end
        
        subgraph "Web Assets"
            WEB_DIR["/app/web"]
            WEBUI_FILES["dist/*"]
        end
    end
    
    APP_ROOT --> DATA_DIR
    DATA_DIR --> CONFIG_FILE
    DATA_DIR --> VENV_DIR
    DATA_DIR --> PLUGINS_DIR
    DATA_DIR --> MEDIA_DIR
    
    APP_ROOT --> WEB_DIR
    WEB_DIR --> WEBUI_FILES
```

Sources: [docker/start.sh:6-15]()

### Configuration Management

The startup process handles configuration initialization automatically. If no configuration exists, a minimal `config.yaml` is created with essential web server settings [docker/start.sh:18-26]():

| Configuration Key | Default Value | Purpose |
|-------------------|---------------|---------|
| `web.host` | `0.0.0.0` | Web server bind address [docker/start.sh:23]() |
| `web.port` | `8080` | Web server port [docker/start.sh:24]() |

Sources: [docker/start.sh:18-26]()

### Virtual Environment Setup

Each deployment maintains an isolated Python virtual environment with system site packages access. This environment is created and activated automatically during startup [docker/start.sh:29-35]().

Sources: [docker/start.sh:29-35]()

## Startup Process

The application startup follows a structured initialization sequence implemented in the `docker/start.sh` script:

```mermaid
sequenceDiagram
    participant CONTAINER as "Container Runtime"
    participant STARTUP as "start.sh"
    participant FILESYSTEM as "File System"
    participant VENV as "Virtual Environment"
    participant APP as "kirara_ai Module"
    
    CONTAINER->>STARTUP: "Execute start.sh"
    STARTUP->>FILESYSTEM: "Check /app/data exists"
    alt Data directory missing
        STARTUP->>FILESYSTEM: "Create data directory"
        STARTUP->>FILESYSTEM: "Copy default data"
    end
    
    alt Config file missing
        STARTUP->>FILESYSTEM: "Create config.yaml"
    end
    
    alt Venv missing
        STARTUP->>VENV: "Create virtual environment"
    end
    
    STARTUP->>VENV: "Activate virtual environment"
    STARTUP->>APP: "Execute python -m kirara_ai"
```

Sources: [docker/start.sh:1-36]()

## Cross-Platform Support

The deployment system supports multiple operating systems through platform-specific build and test processes. The CI/CD pipeline validates deployment on both Ubuntu and Windows environments to ensure cross-platform compatibility [.github/workflows/run-tests.yml:14-55]().

### Platform Testing Matrix

| Platform | Test Environment | Python Version | Deployment Method |
|----------|------------------|----------------|------------------|
| Linux | Ubuntu Latest | 3.11+ | Docker Container [.github/workflows/run-tests.yml:21-31]() |
| Windows | Windows Latest | 3.13 | Native Installation [.github/workflows/run-tests.yml:42-55]() |

Sources: [.github/workflows/run-tests.yml:14-17](), [.github/workflows/run-tests.yml:42-46]()

## Port and Network Configuration

The default deployment configuration exposes the web interface on port 8080 and binds to all network interfaces (`0.0.0.0`) to support container networking scenarios. This configuration can be customized through the `config.yaml` file.

Sources: [Dockerfile:56](), [docker/start.sh:22-24]()

---

