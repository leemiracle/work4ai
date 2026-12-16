<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 10 Infrastructure & Deployment · fetched 2026-11-19 -->

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [api/dependencies.py](api/dependencies.py)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)

</details>



This page provides a high-level overview of the deployment strategies and developer infrastructure for Pixelle-Video. The system is designed to be portable across containerized environments, standalone Windows distributions, and local development setups.

## Deployment Topology

Pixelle-Video is structured as a multi-service application, typically separating the frontend Web UI from the backend API. In production and containerized environments, these services communicate via the `pixelle-network` bridge [docker-compose.yml:74-122]().

### Service Components
*   **API Service**: A FastAPI application running on port `8000`. It hosts the `PixelleVideoCore` service hub and handles all video generation logic [docker-compose.yml:36-75]().
*   **Web UI Service**: A Streamlit application running on port `8501`. It provides the user interface for configuration and pipeline management [docker-compose.yml:77-118]().
*   **Init Service**: A transient utility service that ensures `config.yaml` is correctly initialized from `config.example.yaml` before the main services start [docker-compose.yml:13-33]().

### Code Entity to Infrastructure Mapping

The following diagram bridges the logical code services to their deployment containers.

**Service Deployment Mapping**
```mermaid
graph TD
    subgraph "Docker Container: pixelle-video-api"
        A["api/app.py"] --> B["PixelleVideoCore"]
        B --> C["LLMService"]
        B --> D["TTSService"]
        B --> E["MediaService"]
    end

    subgraph "Docker Container: pixelle-video-web"
        F["web/app.py"] --> G["Streamlit UI"]
        G -- "REST API" --> A
    end

    subgraph "Host Filesystem"
        H["config.yaml"] -.-> A
        H -.-> F
        I["data/"] -.-> A
        J["output/"] -.-> A
    end

    style A stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [docker-compose.yml:36-118](), [api/app.py:1-76](), [web/app.py:1-50](), [pixelle_video/service.py:1-100]()

---

## Docker Deployment

The primary method for server-side deployment is via **Docker** and **Docker Compose**. The environment is built on `python:3.11-slim` and includes system-level dependencies like `ffmpeg` for media processing and `fonts-noto-cjk` for CJK character rendering [Dockerfile:4-28]().

*   **Package Management**: Uses `uv` for fast, reproducible dependency installation [Dockerfile:30-55]().
*   **Resource Mounting**: Critical directories like `data/` (custom workflows/templates) and `output/` (generated videos) are mounted as volumes to ensure persistence across container restarts [docker-compose.yml:49-58]().
*   **Regional Optimization**: Supports a `USE_CN_MIRROR` build argument to switch to Aliyun and Tsinghua mirrors for apt and pip during build [Dockerfile:7-18]().

For details, see [Docker Deployment](#10.1).

**Sources:** [Dockerfile:1-78](), [docker-compose.yml:1-124](), [docker-start.sh:1-85]()

---

## Windows Packaging

For users requiring a "one-click" experience without Docker or Python knowledge, Pixelle-Video provides a standalone Windows distribution pipeline. This pipeline uses a specialized `build_config.yaml` to bundle all necessary binaries [packaging/windows/config/build_config.yaml:1-85]().

*   **Portable Python**: Bundles the Python 3.11 embeddable zip [packaging/windows/config/build_config.yaml:10-14]().
*   **Binary Inclusion**: Automatically downloads and includes `FFmpeg 6.1.1` and manages `Playwright` Chromium binaries [packaging/windows/config/build_config.yaml:17-26]().
*   **Exclusion Logic**: The build process strips development artifacts like `.git`, `__pycache__`, and sensitive files like `.env` or existing `config.yaml` backups [packaging/windows/config/build_config.yaml:30-57]().

For details, see [Windows Packaging](#10.2).

**Sources:** [packaging/windows/config/build_config.yaml:1-85]()

---

## Development Environment

The development infrastructure is optimized for rapid iteration using modern Python tooling.

*   **Dependency Management**: The project utilizes `uv` as the primary package manager, defined in `pyproject.toml` [Dockerfile:30-39]().
*   **Lifecycle Management**: The `api/dependencies.py` module manages the singleton lifecycle of `PixelleVideoCore`, including proper browser closure for `HTMLFrameGenerator` during shutdown [api/dependencies.py:27-56]().
*   **Documentation**: Technical docs are maintained using MkDocs and published via GitHub Actions.

For details, see [Development Environment](#10.3).

**Sources:** [api/dependencies.py:1-62](), [pyproject.toml:1-50]()

---

## Resource Persistence Strategy

The system distinguishes between **Baked-in Resources** (default templates and workflows inside the image) and **User Resources** (stored in the `data/` directory).

| Resource Type | Default Path (Baked) | Override Path (Host/Data) |
| :--- | :--- | :--- |
| **BGM** | `bgm/` [Dockerfile:60]() | `data/bgm/` [docker-compose.yml:55]() |
| **Templates** | `templates/` [Dockerfile:61]() | `data/templates/` [docker-compose.yml:55]() |
| **Workflows** | `workflows/` [Dockerfile:62]() | `data/workflows/` [docker-compose.yml:55]() |
| **Persistence** | N/A | `data/users/` [docker-compose.yml:55]() |

**Sources:** [Dockerfile:57-63](), [docker-compose.yml:49-58](), [docker-start.sh:73-77]()

---

