<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 3 Installation and Deployment · fetched 2026-11-13 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [backend/.gitignore](backend/.gitignore)
- [backend/dev.sh](backend/dev.sh)
- [backend/open_webui/__init__.py](backend/open_webui/__init__.py)
- [backend/open_webui/socket/redis_room_channels.py](backend/open_webui/socket/redis_room_channels.py)
- [backend/start.sh](backend/start.sh)
- [backend/start_windows.bat](backend/start_windows.bat)
- [docker-compose.playwright.yaml](docker-compose.playwright.yaml)
- [src/lib/apis/images/index.ts](src/lib/apis/images/index.ts)
- [src/lib/components/chat/Settings/About.svelte](src/lib/components/chat/Settings/About.svelte)
- [src/lib/constants.ts](src/lib/constants.ts)
- [src/routes/(app)/playground/images/+page.svelte](src/routes/(app)/playground/images/+page.svelte)
- [static/manifest.json](static/manifest.json)

</details>



This document provides high-level installation and deployment instructions for Open WebUI. It covers supported installation methods, system requirements, environment configuration, and production deployment considerations. 

Open WebUI provides a unified architecture where a FastAPI backend (`open_webui.main:app`) serves a pre-built SvelteKit frontend configured in `src/lib/constants.ts` [backend/open_webui/__init__.py:86-94](), [src/lib/constants.ts:9-17](). It is designed for portability, running local SQLite by default or connecting to external databases, vector stores, and cloud storage providers.

For detailed deployment procedures, environment variables, reverse proxy configuration, and Kubernetes manifests, see the child pages linked at the bottom.

---

## Deployment Architecture and Code Mapping

Open WebUI integrates runtime components, entry points, and configuration mechanisms that bridge user-facing deployment targets to specific codebase modules.

```mermaid
graph TB
    subgraph "Deployment Targets (Natural Language Space)"
        DockerContainer["Docker Container"]
        PipPackage["Python PyPI Package"]
        DevWorkspace["Local Dev Workspace"]
    end
    
    subgraph "Code Entity Space: Entry Points & Initialization"
        StartSh["backend/start.sh"]
        InitPy["backend/open_webui/__init__.py"]
        DevSh["backend/dev.sh"]
        MainApp["open_webui.main:app"]
    end
    
    DockerContainer --> StartSh
    PipPackage --> InitPy
    DevWorkspace --> DevSh
    
    StartSh -->|"Executes Uvicorn"| MainApp
    InitPy -->|"Typer serve/dev commands"| MainApp
    DevSh -->|"Runs uvicorn with reload"| MainApp
```
Sources: [backend/start.sh:107-110](), [backend/open_webui/__init__.py:38-112](), [backend/dev.sh:1-3]()

---

## Installation Methods

Open WebUI supports multiple installation pathways to suit different hosting environments:
- **Docker:** Official container images built via `Dockerfile` supporting CPU, CUDA, and Ollama runtimes [Dockerfile:1-172]().
- **Pip Install:** Python package deployment via PyPI, managed through the CLI interface defined in `backend/open_webui/__init__.py` [backend/open_webui/__init__.py:30-94]().
- **Development Setup:** Local source checkouts utilizing `backend/dev.sh` and Node.js build tooling [backend/dev.sh:1-3]().

For detailed instructions on each approach, see [Installation Methods](#3.1).

Sources: [Dockerfile:1-172](), [backend/open_webui/__init__.py:30-94](), [backend/dev.sh:1-3]()

---

## Docker Deployment Options

Containerized deployments can be customized using build arguments and environment flags. The container initialization script (`backend/start.sh`) handles optional services like bundled Ollama (`USE_OLLAMA_DOCKER`), CUDA library path extensions (`USE_CUDA_DOCKER`), and Playwright browser scrapers [backend/start.sh:20-64]().

For detailed Docker configurations, volume mount topologies, and compose examples, see [Docker Deployment Options](#3.2).

Sources: [backend/start.sh:20-64]()

---

## Environment Configuration

Runtime behavior, security keys, and integration endpoints are configured via environment variables and persistent configuration files initialized at startup [backend/start.sh:31-50]().

```mermaid
graph LR
    subgraph "Configuration Concepts (Natural Language Space)"
        SecretKey["Secret Key Management"]
        EnvConfig["Environment Flags"]
    end
    
    subgraph "Code Entity Space: Config Modules"
        StartSh["backend/start.sh"]
        InitPy["backend/open_webui/__init__.py"]
        KeyFile[".webui_secret_key"]
    end
    
    SecretKey -->|"Generates/Loads"| StartSh
    SecretKey -->|"Fallback generation"| InitPy
    StartSh -->|"Reads/Writes"| KeyFile
    InitPy -->|"Reads/Writes"| KeyFile
```
Sources: [backend/start.sh:31-50](), [backend/open_webui/__init__.py:43-52]()

For comprehensive variable references and the configuration management subsystem, see [Environment Configuration](#3.3).

Sources: [backend/start.sh:31-50](), [backend/open_webui/__init__.py:43-52]()

---

## Reverse Proxy Setup

Production deployments frequently sit behind reverse proxies (nginx, Apache, Caddy) to handle TLS termination, static asset caching, and WebSocket connection upgrades. To ensure client IP addresses are correctly parsed behind proxies, Uvicorn requires proper `FORWARDED_ALLOW_IPS` configuration [backend/start.sh:107-110]().

For production reverse proxy configuration templates and guidance, see [Reverse Proxy Setup](#3.4).

Sources: [backend/start.sh:107-110]()

---

## Kubernetes Deployment

For clustered environments, Open WebUI can be deployed using Kubernetes manifests or Helm charts. Distributed deployments utilizing multiple instances require Redis coordination to synchronize Socket.IO events across nodes.

For Helm chart configurations, Persistent Volume Claims (PVCs), ingress controllers, and horizontal scaling strategies, see [Kubernetes Deployment](#3.5).

Sources: [backend/start.sh:1-110]()

---

## Child Pages

- [Installation Methods](#3.1) — Docker, pip install, and development setup.
- [Docker Deployment Options](#3.2) — Docker-based deployment and compose configurations.
- [Environment Configuration](#3.3) — Environment variables and PersistentConfig system.
- [Reverse Proxy Setup](#3.4) — nginx/Apache/Caddy reverse proxy guidance for production.
- [Kubernetes Deployment](#3.5) — Kubernetes/Helm deployment, PVCs, ingress, scaling.

---

