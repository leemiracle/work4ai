<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/getting-started/01-introduction.md](docs/en/getting-started/01-introduction.md)
- [docs/en/getting-started/03-quickstart-server.md](docs/en/getting-started/03-quickstart-server.md)
- [docs/en/guides/11-grafana-prometheus.md](docs/en/guides/11-grafana-prometheus.md)
- [docs/zh/getting-started/01-introduction.md](docs/zh/getting-started/01-introduction.md)
- [docs/zh/getting-started/03-quickstart-server.md](docs/zh/getting-started/03-quickstart-server.md)
- [docs/zh/guides/11-grafana-prometheus.md](docs/zh/guides/11-grafana-prometheus.md)
- [examples/basic-usage/README.md](examples/basic-usage/README.md)
- [examples/basic-usage/README_CN.md](examples/basic-usage/README_CN.md)
- [examples/basic-usage/basic_usage.py](examples/basic-usage/basic_usage.py)

</details>



This guide provides practical instructions for installing, configuring, and running OpenViking for the first time. It covers prerequisites, installation methods, basic configuration, and quick examples using both the Python SDK and CLI.

For conceptual background on what OpenViking is and how it works, see [Overview](#1) and [Key Concepts](#1.2). For production deployment options, see [Deployment Modes](#2.4).

---

## Prerequisites

OpenViking requires **Python 3.10 or higher** [pyproject.toml:16]().

**For standard installation** (using pre-built wheels):
- Supported platforms: Windows, macOS, and Linux [pyproject.toml:21-31]().
- A stable network connection is required to access model services (Volcengine, OpenAI, etc.) [docs/en/getting-started/02-quickstart.md:11]().

**For building from source** (advanced):
- **Python Version**: 3.10 to 3.14 [pyproject.toml:26-30]().
- **Rust Toolchain**: 1.91.1 or higher (Required for `ov_cli` and `ragfs-python`) [Dockerfile:5](), [Makefile:11]().
- **Go Version**: 1.26 or higher (Required for AGFS server components).
- **C++ Compiler**: GCC 9+ or Clang 11+ (Must support C++17) [Makefile:12-13]().
- **CMake**: 3.15+ [pyproject.toml:5](), [Makefile:10]().
- **Node.js**: v24+ (Required for Web Studio builds) [Dockerfile:8]().

Sources: [pyproject.toml:1-32](), [Dockerfile:1-40](), [Makefile:1-88]()

---

## Installation

OpenViking can be installed via `pip` or `uv` (recommended), or run as a standalone service via Docker.

### Using Python Package Managers

```bash
# Using uv (recommended for speed and reliability)
uv tool install openviking --upgrade

# Using pip
pip install openviking --upgrade --force-reinstall
```
[docs/en/getting-started/02-quickstart.md:23-29]()

The installation includes the `ov` client command (`openviking` alias) and the `openviking-server` command [pyproject.toml:197-200]().

### Docker (Independent Service)

```bash
docker run -d \
  --name openviking \
  -p 1933:1933 \
  -v ~/.openviking:/app/.openviking \
  ghcr.io/volcengine/openviking:latest
```
[docs/en/guides/03-deployment.md:189-196]()

For detailed installation instructions, including multi-language build handling, see [Installation](#2.1).

Sources: [pyproject.toml:197-201](), [docs/en/getting-started/02-quickstart.md:13-41](), [docs/en/guides/03-deployment.md:185-196]()

### Installation Mapping Diagram

This diagram bridges user installation commands to key codebase components and runtime artifacts.

```mermaid
graph TD
    subgraph "UserActions"
        InstallPython["uv tool install openviking"]
        InstallDocker["docker run volcengine/openviking"]
    end
    
    subgraph "CodeEntities"
        PythonCore["openviking/ (Python Core Module)"]
        RustCLI["crates/ov_cli/ (Rust CLI Source)"]
        CppEngine["src/ (C++ Vector Engine)"]
        RustRAGFS["crates/ragfs-python/ (Rust Binding)"]
        WebStudio["web-studio/ (React SPA)"]
    end
    
    subgraph "RuntimeComponents"
        OVServer["openviking-server (server_bootstrap:main)"]
        OVCLI["ov CLI (rust_cli:main)"]
        RAGFSBinding["ragfs_python.so (Rust FFI Binding)"]
        VectorEngine["VectorDB Engine (*.so)"]
    end
    
    InstallPython --> PythonCore
    InstallPython --> RAGFSBinding
    InstallPython --> VectorEngine
    
    PythonCore --> OVServer
    RustCLI --> OVCLI
    RustRAGFS --> RAGFSBinding
    CppEngine --> VectorEngine
    WebStudio --> OVServer
    
    InstallDocker --> OVServer
    InstallDocker --> OVCLI
```
Sources: [pyproject.toml:197-200](), [setup.py:106-116](), [Dockerfile:53-63](), [openviking/pyagfs/__init__.py:101-128]()

---

## Configuration

OpenViking uses a JSON configuration file, typically located at `~/.openviking/ov.conf`, to manage server, storage, model providers, and other settings [docs/en/guides/03-deployment.md:31]().

### Setup Wizard and Validation

For first-time setup, the recommended flow is to initialize the configuration and check the environment:

```bash
# Initialize configuration interactively
openviking-server init

# Validate environment and connectivity
openviking-server doctor
```
[docs/en/guides/03-deployment.md:7-14]()

### Minimal ov.conf Example

```json
{
  "server": {
    "host": "0.0.0.0",
    "port": 1933,
    "root_api_key": "your-secret-key"
  },
  "storage": {
    "workspace": "./data",
    "agfs": { "backend": "local" },
    "vectordb": { "backend": "local" }
  },
  "embedding": {
    "dense": {
      "provider": "volcengine",
      "model": "doubao-embedding-vision-251215",
      "api_key": "your-key"
    }
  },
  "vlm": {
    "provider": "volcengine",
    "model": "doubao-seed-2-0-pro-260215",
    "api_key": "your-key"
  }
}
```
[docs/en/guides/03-deployment.md:54-68](), [docs/en/getting-started/02-quickstart.md:106]()

For comprehensive configuration options, see [Configuration](#2.2).

Sources: [docs/en/guides/03-deployment.md:7-68](), [docs/en/getting-started/02-quickstart.md:106]()

---

## Quick Start Examples

### Python SDK Usage

The Python SDK supports connecting either to a local embedded OpenViking instance or a remote HTTP server.

A typical workflow includes:

- Initializing a `SyncHTTPClient` with the server URL.
- Adding resources (URLs, local files, directories).
- Navigating the virtual `viking://` filesystem.
- Retrieving context using tiered loading: L0 abstracts, L1 overviews, and L2 full content.
- Performing semantic search (`find`) and literal grep searches.
- Creating sessions, adding messages, and committing sessions for long-term memory extraction.

Example snippet to initialize and add a resource:

```python
from openviking_sdk import SyncHTTPClient

client = SyncHTTPClient(url="http://localhost:1933")
client.initialize()

result = client.add_resource(path="https://example.com/docs")
print("Import task ID:", result["task_id"])
```
After the task completes, you can browse and search the content via the SDK.

### CLI Usage

The `ov` CLI command provides filesystem-like and search operations on the context database:

```bash
# List resources
ov ls viking://resources/

# Semantic search
ov search "how to authenticate"

# Read abstract for overview
ov abstract viking://resources/my_project/
```
The CLI works with local or remote services and supports scripting for automation.

For full examples and step-by-step demos, see [Quick Start Examples](#2.3).

Sources: [docs/en/getting-started/02-quickstart.md:106](), [examples/basic-usage/README.md:1-232]()

---

## Deployment Modes

OpenViking supports flexible deployment modes tailored to diverse requirements:

1. **Embedded Mode (SDK):**  
   Runs as a local library within your Python process, directly using the `ragfs_python` Rust bindings for storage. Ideal for lightweight uses and testing [openviking/pyagfs/__init__.py:101-128]().
   
2. **Standalone HTTP Server:**  
   The `openviking-server` process serves REST APIs, managing multi-tenant access and shared storage. Can be run directly or as a managed service [docs/en/guides/03-deployment.md:1-25]().
   
3. **Docker Container:**  
   Official Docker images provide easy containerized deployment with persistent storage volumes and default ports exposed [Dockerfile:131-139]().
   
4. **Kubernetes with Helm:**  
   Supports scalable deployments using Helm charts, with advanced network and storage configurations [docs/zh/guides/03-deployment.md:276-324]().
   
5. **Systemd Service:**  
   On Linux, configure systemd files for automatic startup and restart, enabling robust long-running service setups [docs/en/guides/03-deployment.md:90-116]().

### Client-Server Interaction Diagram

This diagram maps how SDK clients and CLI tools interact with the `openviking-server` and its core native components:

```mermaid
graph TD
    subgraph "Clients"
        SyncClient["SyncHTTPClient (openviking_sdk)"]
        AsyncClient["AsyncHTTPClient (openviking_sdk)"]
        RustCLI["ov CLI (rust_cli:main)"]
    end

    subgraph "Server (openviking-server)"
        FastAPI["FastAPI App (server_bootstrap)"]
        ResourceSvc["ResourceService"]
        SearchSvc["SearchService"]
        
        subgraph "Native Layer"
            RAGFS["ragfs_python (Rust Storage Bindings)"]
            VectorDB["VikingVectorIndexBackend (C++ Vector Engine)"]
        end
    end

    SyncClient -- "REST /api/v1" --> FastAPI
    AsyncClient -- "REST /api/v1" --> FastAPI
    RustCLI -- "REST /api/v1" --> FastAPI

    FastAPI --> ResourceSvc
    FastAPI --> SearchSvc

    ResourceSvc --> RAGFS
    SearchSvc --> VectorDB
    VectorDB --> RAGFS
```

For detailed guides on each deployment mode, see [Deployment Modes](#2.4).

Sources: [pyproject.toml:33](), [docs/en/guides/03-deployment.md:1-265](), [Dockerfile:112-139](), [openviking/pyagfs/__init__.py:101-128](), [setup.py:106-116]()

---

This page links down to the following child pages:

- [Installation](#2.1) — Detailed instructions, environment checks, and multi-language build details.
- [Configuration](#2.2) — Full reference on `ov.conf` and `ovcli.conf` with storage and model provider options.
- [Quick Start Examples](#2.3) — Step-by-step code walkthroughs using the SDK and CLI.
- [Deployment Modes](#2.4) — Comprehensive explanation of running OpenViking embedded, server, containerized, and managed service modes.

Use these to deepen your understanding and enable production-ready OpenViking usage.

---

Sources summary:  
[pyproject.toml:1-32,16-31,197-201](), [setup.py:106-116](), [Dockerfile:1-40,53-63,112-139](), [Makefile:10-13](),  
[docs/en/getting-started/02-quickstart.md:11-41,106,106](), [docs/en/guides/03-deployment.md:1-68,90-116,139-180,185-196](),  
[openviking/pyagfs/__init__.py:101-128](), [examples/basic-usage/README.md:1-232](), [docs/en/getting-started/03-quickstart-server.md:1-19](), [docs/en/guides/04-authentication.md:1-70]()

---

