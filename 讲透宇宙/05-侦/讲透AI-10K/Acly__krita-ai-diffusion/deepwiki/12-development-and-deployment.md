<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 12 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/download_models.py](scripts/download_models.py)
- [scripts/file_server.py](scripts/file_server.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_image_transfer.py](tests/test_image_transfer.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_service.py](tests/test_service.py)
- [tests/test_updates.py](tests/test_updates.py)

</details>



This document covers the infrastructure for developing, testing, building, and deploying the Krita AI Diffusion plugin. It describes the development environment setup, testing frameworks, Docker image construction for cloud deployment, and the package build and publishing workflow.

For detailed information on specific subsystems:
- Testing infrastructure and utilities: see [Testing Infrastructure](#12.1)
- Cloud service integration testing: see [Cloud Service Testing](#12.2)
- Docker image construction: see [Docker Deployment](#12.3)
- Build scripts and packaging: see [Build and Packaging](#12.4)

## Development Environment

### Project Structure

The project uses a flat directory structure with the plugin code in `ai_diffusion/` and supporting scripts in `scripts/`. Key configuration files define the development workflow:

| File | Purpose |
|------|---------|
| `pyproject.toml` | Python project configuration, tool settings (ruff, pyright, pytest) |
| `requirements.txt` | Development and testing dependencies |
| `.gitignore` | Build artifacts, test outputs, local configuration |
| `scripts/docker/` | Dockerfile and deployment scripts |

**Development Installation**

The recommended setup uses symlinks to enable live development without reinstallation. The plugin uses `debugpy` to enable visual debugging through VSCode's debugger attachment.

Sources: [.gitignore:1-28](), [scripts/docker.py:18-22]()

### Development Dependencies

```mermaid
graph TB
    subgraph "Development Tools"
        Ruff["ruff<br/>(linting & formatting)"]
        Pyright["pyright<br/>(type checking)"]
        UV["uv<br/>(fast pip replacement)"]
    end
    
    subgraph "Testing Infrastructure"
        Pytest["pytest"]
        Aiohttp["aiohttp<br/>(HTTP client)"]
        Anyio["anyio"]
        PyQt5["PyQt5<br/>(UI testing)"]
    end
    
    subgraph "Build & Deploy"
        Requests["requests"]
        Tqdm["tqdm"]
        NvidiaCuda["nvidia/cuda Docker Base"]
    end
    
    subgraph "Cloud Testing"
        Psutil["psutil"]
        AiohttpSrv["aiohttp.web<br/>(File Server)"]
    end
    
    Pytest --> Aiohttp
    Pytest --> PyQt5
    UV --> Pytest
    UV --> Pyright
    UV --> Ruff
    NvidiaCuda --> Dockerfile["scripts/docker/Dockerfile"]
```

Sources: [scripts/docker/requirements.txt:1-280](), [scripts/docker/Dockerfile:1-41](), [tests/conftest.py:1-20]()

## Testing Overview

### Test Organization

The test suite is built on `pytest` and utilizes a custom `QtTestApp` to bridge the `asyncio` event loop with the Qt event loop required by the Krita/PyQt5 environment.

```mermaid
graph TD
    subgraph "Test Execution Engine"
        QtApp["QtTestApp (conftest.py)"]
        EventLoop["ai_diffusion.eventloop"]
        Pytest["pytest"]
    end

    subgraph "Test Suites"
        ServerTests["test_server.py<br/>(Installation & Upgrades)"]
        ClientTests["test_client.py<br/>(ComfyUI Interaction)"]
        ServiceTests["test_service.py<br/>(Cloud Workflows)"]
        ApiTests["test_api.py<br/>(Data Structures)"]
    end

    subgraph "Mock Infrastructure"
        FileServer["file_server.py<br/>(Local Model Mirror)"]
        KritaMock["reset_krita_state fixture"]
    end

    Pytest --> QtApp
    QtApp --> EventLoop
    ServerTests --> FileServer
    ClientTests --> QtApp
    ServiceTests --> QtApp
```

**Test Execution**

Test installation and upgrade flow (requires `--test-install` flag):
```bash
python -m pytest tests/test_server.py -vs --test-install
```
[tests/test_server.py:74-75]()

Basic test run for CI:
```bash
python -m pytest tests -vs --ci
```
[.github/workflows/test.yml:70-70]()

Sources: [tests/conftest.py:61-89](), [tests/test_server.py:65-76](), [tests/test_client.py:32-45]()

### Local Model Mirroring

To speed up tests and avoid hitting external APIs (HuggingFace/Civitai), the project includes `scripts/file_server.py`. This script serves model files from a local `scripts/downloads` directory, intercepting requests via a `HOSTMAP` mechanism.

Sources: [scripts/file_server.py:1-48](), [tests/conftest.py:128-140]()

## Deployment and Infrastructure

### Docker Deployment

The plugin supports containerized deployment of the ComfyUI backend. The `scripts/docker.py` utility prepares the environment by downloading ComfyUI and required custom nodes (e.g., `comfyui-tooling-nodes`, `ComfyUI-Manager`) before building the image.

**Docker Preparation Workflow:**
1. **Download Repositories**: Fetches ComfyUI and custom nodes specified in `resources.py`. [scripts/docker.py:55-63]()
2. **Compile Dependencies**: Uses `uv pip compile` to generate a locked `requirements.txt` for the Linux/X86 environment. [scripts/docker.py:65-87]()
3. **Build Image**: The `Dockerfile` uses a two-stage build starting from `nvidia/cuda:13.0.3-base-ubuntu24.04`. [scripts/docker/Dockerfile:1-53]()

Sources: [scripts/docker.py:1-133](), [scripts/docker/Dockerfile:1-93]()

### Resource Management

The plugin manages a wide array of AI models (Checkpoints, ControlNets, LoRAs) defined in `ai_diffusion/presets/models.json`. Each resource includes SHA256 hashes for verification during installation and deployment.

| Resource Category | Example ID | Source File |
|-------------------|------------|-------------|
| Required Models | `upscaler-default-all` | [ai_diffusion/presets/models.json:22-31]() |
| ControlNet | `controlnet-inpaint-sd15` | [ai_diffusion/presets/models.json:57-66]() |
| IP-Adapter | `ip_adapter-reference-sdxl` | [ai_diffusion/presets/models.json:90-99]() |
| Text Encoders | `text_encoder-t5-flux` | [ai_diffusion/presets/models.json:174-183]() |

Sources: [ai_diffusion/presets/models.json:1-200](), [scripts/download_models.py:27-37]()

### Continuous Integration (CI)

The project uses GitHub Actions to ensure code quality and functional integrity across Windows, macOS, and Linux.

**CI Pipeline Steps:**
- **Lint & Typecheck**: Runs `ruff` for formatting/linting and `pyright` for type checking. [.github/workflows/test.yml:20-29]()
- **Model Caching**: Caches downloaded models to minimize test duration. [.github/workflows/test.yml:60-64]()
- **Installer Testing**: Validates the `Server.install()` logic using the minimal model set. [.github/workflows/test.yml:67-68]()

Sources: [.github/workflows/test.yml:1-72]()

---

