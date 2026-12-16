<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 7 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .env.example
- docker/Dockerfile.gpu
- docker/Dockerfile.serve
- docker/docker-compose.yml
- docs/Deploy.md
- docs/Deploy.vi.md
- examples/main_remote.py
- src/vieneu/serve.py

</details>



This page provides a complete guide to deploying VieNeu-TTS using Docker containers and remote server configurations. It covers development environments with hot-reload capabilities, production workflows, and the specialized `vieneu-serve` API server.

For information about installing VieNeu-TTS from source without Docker, see [Local Development Setup](#7.1). For environment variable details, see [Environment Configuration](#7.3).

---

## Deployment Architecture

VieNeu-TTS supports multiple deployment tiers ranging from local development to high-performance remote serving.

```mermaid
graph TB
    subgraph LocalDev["Local Development"]
        UV["uv environment"]
        Make["Makefile targets"]
        SourceCode["Source Code"]
    end
    
    subgraph DockerEnv["Docker Deployment"]
        DockerfileGPU["Dockerfile.gpu"]
        DockerfileServe["Dockerfile.serve"]
        ComposeDev["docker-compose.yml (Dev)"]
        ComposeProd["docker-compose.prod.yml (Prod)"]
    end
    
    subgraph RemoteServe["Remote Server Mode"]
        ServeCLI["vieneu-serve (serve.py)"]
        LMDeploy["LMDeploy API Server"]
        Bore["Bore Tunnel (Public URL)"]
    end
    
    SourceCode --> DockerfileGPU
    SourceCode --> DockerfileServe
    
    ComposeDev -->|"Mounts"| SourceCode
    ComposeProd -->|"Bakes"| SourceCode
    
    DockerfileServe --> ServeCLI
    ServeCLI --> LMDeploy
    LMDeploy --> Bore
    
    SDK["Python SDK (Vieneu factory)"] -.->|"mode='remote'"| LMDeploy
```

**Code Entity Mapping:**
*   **Development Entrypoint**: `apps/gradio_main.py` is the default command for the `gpu` profile [docker/docker-compose.yml:71-71]().
*   **Server Entrypoint**: `src/vieneu/serve.py` powers the `vieneu-serve` CLI and the `Dockerfile.serve` image [docker/Dockerfile.serve:46-46]().
*   **Remote Client**: `RemoteVieNeuTTS` in `src/vieneu/remote.py` connects to these deployments [src/vieneu/remote.py:1-20]().

Sources: [docker/docker-compose.yml:1-83](), [docker/Dockerfile.serve:1-49](), [src/vieneu/serve.py:1-119]()

---

## Deployment Options

### 1. Local Development Setup
Designed for developers contributing to the codebase. It uses `uv` for lightning-fast dependency management and a `Makefile` to automate toolchain verification and environment syncing. 
For details, see [Local Development Setup](#7.1).

Sources: [docker/Dockerfile.gpu:30-39]()

### 2. Docker Deployment
The primary method for consistent GPU environments. It includes specific configurations for development (volume-mounted) and production (baked-in code).
*   **Dev Mode**: Allows editing code on the host while running in a GPU-accelerated container [docs/Deploy.md:23-50]().
*   **Prod Mode**: Uses `docker-compose.prod.yml` for stable, portable deployments [docs/Deploy.md:54-64]().
*   **Server Image**: A specialized `pnnbao97/vieneu-tts:serve` image for one-command API serving [docs/Deploy.md:106-137]().

For details, see [Docker Deployment](#7.2).

### 3. Remote Server Mode
A high-performance serving architecture that decouples the heavy LLM backbone from the client.
*   **Engine**: Powered by `LMDeploy` for high-throughput inference [src/vieneu/serve.py:34-41]().
*   **Tunneling**: Supports `bore` to automatically expose local servers to a public URL [src/vieneu/serve.py:58-71]().
*   **Client**: The SDK can connect using `Vieneu(mode='remote', api_base='...')` [examples/main_remote.py:29-35]().

For details, see [Remote Engine and Server](#4.5).

---

## Environment Configuration

VieNeu-TTS relies on environment variables for critical paths like `PHONEMIZER_ESPEAK_LIBRARY` and `HF_HOME`. These are managed via `.env` files and passed into Docker containers.

| Variable | Description | Source |
|----------|-------------|--------|
| `HF_HOME` | Path for HuggingFace model caching | [.env.example:20-20]() |
| `PHONEMIZER_ESPEAK_LIBRARY` | Path to `libespeak-ng.so.1` | [.env.example:22-22]() |
| `GRADIO_SERVER_NAME` | Host binding for Web UI (usually `0.0.0.0`) | [.env.example:24-24]() |
| `VIENEU_COMPILE` | Flag to enable `torch.compile` optimization | (Internal config) |

For details, see [Environment Configuration](#7.3).

---

## Remote Serving Workflow

The following diagram illustrates the "One-Command" deployment flow using the `serve` profile.

```mermaid
sequenceDiagram
    participant User as "Developer/User"
    participant Docker as "Docker Engine"
    participant Serve as "serve.py (vieneu-serve)"
    participant LM as "LMDeploy Engine"
    participant Bore as "Bore.pub"

    User->>Docker: docker run pnnbao97/vieneu-tts:serve
    Docker->>Serve: Start entrypoint
    Serve->>LM: lmdeploy serve api_server --model ...
    LM-->>Serve: Server Ready on :23333
    Serve->>Bore: bore local 23333 --to bore.pub
    Bore-->>Serve: listening at bore.pub:XXXXX
    Serve-->>User: Display Public URL & SDK Code Snippet
```

**Key Code References:**
*   **CLI Logic**: `src/vieneu/serve.py` handles subprocess management for both the API server and the tunnel [src/vieneu/serve.py:48-62]().
*   **SDK Integration**: The server output provides the exact `Vieneu(mode='remote', ...)` initialization string needed for clients [src/vieneu/serve.py:79-83]().

Sources: [src/vieneu/serve.py:1-119](), [docker/Dockerfile.serve:1-49](), [docs/Deploy.md:106-137]()

---

## Child Pages

*   [Local Development Setup](#7.1) — Environment management, Makefile targets, and platform-specific setup.
*   [Docker Deployment](#7.2) — GPU/Serve Dockerfiles, Compose profiles, and production workflows.
*   [Environment Configuration](#7.3) — Detailed reference for `.env` variables and runtime settings.

---

