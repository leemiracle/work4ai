<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 7 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [plugins/youtube/post-install.sh](plugins/youtube/post-install.sh)
- [railway.toml](railway.toml)
- [scripts/install-plugin-deps.sh](scripts/install-plugin-deps.sh)

</details>



This document covers the deployment options for camofox-browser, including local development, Docker containerization, and cloud platform deployment. The system supports multiple deployment paths from a single codebase, with each approach optimized for different use cases.

For configuration details like environment variables, see [Configuration](#2.3). For information about running the server as an OpenClaw plugin with managed lifecycle, see [Server Lifecycle Management](#5.5).

## Overview

camofox-browser supports three primary deployment modes:

| Deployment Mode | Use Case | Binary Fetching | Port Default |
|----------------|----------|-----------------|--------------|
| Local Development | Development and testing | Runtime via `postinstall` hook | 9377 (configurable via `CAMOFOX_PORT`) |
| Docker Container | Production deployments | Pre-baked via `dist/` bind mount | 9377 (set in Dockerfile) |
| Cloud Platforms | Scalable production | Via Docker image | Platform-specific (Railway defaults to 9377) |

All modes run the same `server.js` entry point and expose the same REST API. The Docker implementation includes advanced features like Mesa OpenGL/EGL for WebGL support and Xvfb for virtual display spoofing to enhance anti-detection.

**Sources:** [Dockerfile:1-78](), [railway.toml:1-11](), [scripts/install-plugin-deps.sh:1-64]()

---

## Deployment Architecture

```mermaid
graph TB
    subgraph "Local Environment"
        "npm_start"["npm start"]
        "postinstall"["postinstall hook"]
    end
    
    subgraph "Docker Build Process"
        "Dockerfile"["Dockerfile"]
        "AptDeps"["apt-get install<br/>libegl1-mesa, xvfb, etc."]
        "DistMount"["--mount=type=bind,source=dist"]
        "PluginDeps"["scripts/install-plugin-deps.sh"]
    end
    
    subgraph "Runtime Artifacts"
        "CamoufoxBin"["/root/.cache/camoufox/<br/>camoufox-bin"]
        "YtDlp"["/usr/local/bin/yt-dlp"]
        "ServerJS"["node server.js"]
    end
    
    subgraph "Cloud Targets"
        "FlyIO"["fly.toml"]
        "Railway"["railway.toml"]
    end
    
    "npm_start" --> "postinstall"
    "postinstall" --> "CamoufoxBin"
    
    "Dockerfile" --> "AptDeps"
    "AptDeps" --> "DistMount"
    "DistMount" --> "CamoufoxBin"
    "DistMount" --> "YtDlp"
    "Dockerfile" --> "PluginDeps"
    
    "CamoufoxBin" --> "ServerJS"
    "YtDlp" --> "ServerJS"
    
    "ServerJS" --> "FlyIO"
    "ServerJS" --> "Railway"
```

**Diagram: Deployment Pipeline from Source to Production**

This diagram shows how build-time dependencies (like the Camoufox binary and system libraries) are integrated into the runtime environment.

**Sources:** [Dockerfile:1-78](), [railway.toml:1-11](), [scripts/install-plugin-deps.sh:1-64]()

---

## Local Development

For local development, the server can be started using standard npm commands.

### Using npm start

Direct execution via npm:

```bash
npm install    # Triggers postinstall binary fetch
npm start      # Starts server.js
```

The `postinstall` hook automatically fetches the Camoufox binary. The default port is 9377 but can be overridden with the `CAMOFOX_PORT` environment variable. For details, see [Local Development](#7.1).

---

## Docker Deployment

Docker deployment uses a pre-baked strategy to ensure the browser environment is fully configured with necessary anti-detection libraries.

### Pre-Baked Binary Strategy
Unlike local installation which fetches binaries at runtime, the Docker build expects the Camoufox binary to be present in a `dist/` directory, which is bind-mounted during the build process [Dockerfile:47-52]().

### System Dependencies & Anti-Detection
The Docker image includes critical libraries for evading bot detection [Dockerfile:10-36]():
- **Mesa OpenGL/EGL**: `libegl1-mesa` and `libgl1-mesa-dri` provide software-rendered WebGL support, preventing "missing WebGL context" signals [Dockerfile:26-30]().
- **Xvfb**: A virtual display server that allows Camoufox to run as if on a real desktop [Dockerfile:31-32]().
- **yt-dlp**: Installed for YouTube transcript extraction via the YouTube plugin [Dockerfile:54-56]().

### Plugin Dependency Management
The Dockerfile executes `scripts/install-plugin-deps.sh` [Dockerfile:71](). This script parses `camofox.config.json` to identify enabled plugins and installs any system-level dependencies defined in their `apt.txt` or `post-install.sh` files [scripts/install-plugin-deps.sh:39-63]().

For detailed Docker instructions, see [Docker Deployment](#7.2).

**Sources:** [Dockerfile:1-87](), [scripts/install-plugin-deps.sh:1-64](), [plugins/youtube/post-install.sh:1-6]()

---

## Cloud Deployment

The repository is designed for cloud-agnostic deployment, with specific optimizations for Fly.io and Railway.

### Railway Configuration
Railway deployment is managed via `railway.toml`, which points to a specific `Dockerfile.ci` [railway.toml:1-3]().
- **Health Checks**: Configured at `/health` with a 120-second timeout to allow for browser engine initialization [railway.toml:7-8]().
- **Memory Management**: The start command passes `--max-old-space-size` to the Node.js process to prevent OOM kills in resource-constrained environments [railway.toml:6]().

### Fly.io and Machine Identity
Deployment to Fly.io leverages the cloud-agnostic design. The server is capable of identifying its environment to handle specific networking or replay headers if required.

For detailed cloud setup, see [Cloud Deployment](#7.3).

**Sources:** [railway.toml:1-11](), [Dockerfile:78]()

---

## Deployment Entity Mapping

```mermaid
graph LR
    subgraph "Code Entities"
        "ServerEntry"["server.js"]
        "Config"["camofox.config.json"]
        "PluginScript"["scripts/install-plugin-deps.sh"]
    end
    
    subgraph "Deployment Targets"
        "DockerCont"["Docker Container"]
        "RailSvc"["Railway Service"]
    end
    
    "ServerEntry" -- "CMD" --> "DockerCont"
    "Config" -- "Plugin Discovery" --> "PluginScript"
    "PluginScript" -- "Build Layer" --> "DockerCont"
    "DockerCont" -- "railway.toml" --> "RailSvc"
```

**Diagram: Mapping Code Entities to Deployment Targets**

This diagram illustrates how core files like `server.js` and `camofox.config.json` drive the configuration of deployment artifacts.

**Sources:** [Dockerfile:64-78](), [railway.toml:1-6](), [scripts/install-plugin-deps.sh:8-23]()

---

