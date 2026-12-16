<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 10 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/0-START-HERE/index.md](docs/0-START-HERE/index.md)
- [docs/0-START-HERE/quick-start-cloud.md](docs/0-START-HERE/quick-start-cloud.md)
- [docs/0-START-HERE/quick-start-external-ollama.md](docs/0-START-HERE/quick-start-external-ollama.md)
- [docs/0-START-HERE/quick-start-local.md](docs/0-START-HERE/quick-start-local.md)
- [docs/0-START-HERE/quick-start-openai.md](docs/0-START-HERE/quick-start-openai.md)
- [docs/1-INSTALLATION/docker-compose.md](docs/1-INSTALLATION/docker-compose.md)
- [docs/1-INSTALLATION/from-source.md](docs/1-INSTALLATION/from-source.md)
- [docs/1-INSTALLATION/index.md](docs/1-INSTALLATION/index.md)
- [docs/1-INSTALLATION/single-container.md](docs/1-INSTALLATION/single-container.md)
- [docs/1-INSTALLATION/windows-native.md](docs/1-INSTALLATION/windows-native.md)
- [docs/index.md](docs/index.md)
- [supervisord.conf](supervisord.conf)

</details>



This document provides comprehensive technical documentation for deploying Open Notebook in various configurations. It covers container image variants, Docker build processes, service orchestration, environment configuration, and health monitoring.

For initial setup instructions, see [Quick Start Guide](#2.1). For environment variable reference, see [Environment Variables & Configuration](#10.5). For local development setup, see [Development Setup](#11.1).

---

## Deployment Architecture Overview

Open Notebook supports two primary deployment patterns: multi-container (recommended for production) and single-container (optimized for simplicity). Both use Docker images orchestrated with `supervisord` [supervisord.conf:1-50]().

**Diagram: Deployment Options and Associated Code Entities**
```mermaid
graph TB
    subgraph NaturalLanguage["Deployment Scenarios"]
        NL_Multi["Multi-Container Production"]
        NL_Single["Single-Container Bundled DB"]
        NL_Local["Local Compose Stack"]
    end

    subgraph CodeSpace["Code Entities & Containers"]
        MC_Image["Image: lfnovo/open_notebook:v1-latest<br/>Dockerfile:158"]
        SC_Image["Image: lfnovo/open_notebook:v1-latest-single<br/>Dockerfile:145"]
        ComposeFile["Config: docker-compose.yml<br/>docker-compose.yml:1-62"]
        SupervisordConf["Config: supervisord.conf<br/>supervisord.conf:1-51"]
        SurrealBinary["Service: surrealdb/surrealdb:v2<br/>Dockerfile:66"]
        ApiProgram["Program: api<br/>supervisord.conf:11"]
        WorkerProgram["Program: worker<br/>supervisord.conf:22"]
        FrontendProgram["Program: frontend<br/>supervisord.conf:35"]
    end

    NL_Multi --> MC_Image
    NL_Single --> SC_Image
    NL_Local --> ComposeFile
    
    MC_Image --> SupervisordConf
    SC_Image --> SupervisordConf
    SupervisordConf --> ApiProgram
    SupervisordConf --> WorkerProgram
    SupervisordConf --> FrontendProgram
    SC_Image -.-> SurrealBinary
```
Sources: [Dockerfile:66-158](), [supervisord.conf:1-50](), [docker-compose.yml:1-62]()

**Architecture Comparison Table**

| Aspect | Multi-Container | Single-Container |
|--------|----------------|------------------|
| **Image** | `lfnovo/open_notebook:v1-latest` | `lfnovo/open_notebook:v1-latest-single` |
| **SurrealDB** | External container | Embedded via `supervisord.conf` (appended) [Dockerfile:154]() |
| **Services** | 3 processes | 4 processes |
| **Use Case** | Production, scalability | PikaPods, Railway, minimal setups |
| **Flexibility** | High (separate database) | Low (bundled) |

Sources: [Dockerfile:1-158](), [supervisord.conf:1-50]()

---

## Deployment Options Overview

Open Notebook provides multiple ways to get started, ranging from 100% local setups to cloud-integrated instances. For a detailed comparison of these scenarios, see [Deployment Options Overview](#10.1).

- **Local Machine**: Running via Docker Desktop with Ollama for privacy.
- **Remote Server**: Deploying to a NAS or server using standard `docker-compose.yml` [docker-compose.yml:1-62]().
- **Development**: Using specialized compose files for development workflows, such as `examples/docker-compose-dev.yml` [Makefile:149-150]().
- **Full Local**: A comprehensive local setup including optional services like Ollama and Speaches, defined in `examples/docker-compose-full-local.yml` [Makefile:152-153]().

Sources: [docker-compose.yml:1-62](), [Makefile:149-153]()

---

## Single-Container Deployment

The single-container variant embeds SurrealDB within the application image using `rocksdb` for persistence. This is ideal for platforms that only allow a single container per service. It is built using the `--target single` Docker build argument [Dockerfile:145]() and appends a SurrealDB program definition to the `supervisord.conf` [Dockerfile:154]().

For setup details, see [Single-Container Deployment](#10.2).

Sources: [Dockerfile:145-155]()

---

## Multi-Container Deployment

The standard deployment uses `docker-compose.yml` to orchestrate separate services. This is the recommended approach for production as it allows independent scaling and management of the database.

For configuration details, see [Multi-Container Deployment](#10.3).

**Core Services:**
- `surrealdb`: The primary data store using `surrealdb/surrealdb:v2` [docker-compose.yml:2-25]().
- `open_notebook`: The application image containing the API, Worker, and Frontend [docker-compose.yml:27-62]().

Sources: [docker-compose.yml:1-62]()

---

## Docker Build System

Open Notebook utilizes a multi-stage build system to minimize image size and ensure all dependencies are correctly isolated.

**Diagram: Docker Build Pipeline and Stage Code Entities**
```mermaid
graph TD
    subgraph NaturalLanguage["Build Pipeline Layers"]
        NL_Frontend["Frontend Asset Compilation"]
        NL_Backend["Python Dependency Sync"]
        NL_Runtime["Production Runtime Assembly"]
    end

    subgraph CodeSpace["Dockerfile Build Targets & Stages"]
        FrontendBuilder["Stage: frontend-builder<br/>Dockerfile:8"]
        BackendBuilder["Stage: backend-builder<br/>Dockerfile:31"]
        SurrealBinary["Stage: surreal-binary<br/>Dockerfile:66"]
        RuntimeBase["Stage: runtime-base<br/>Dockerfile:69"]
        SingleTarget["Stage: single<br/>Dockerfile:145"]
        RuntimeTarget["Stage: runtime<br/>Dockerfile:158"]
        
        NpmBuild["Command: npm run build<br/>Dockerfile:28"]
        UvSync["Command: uv sync --frozen --no-dev<br/>Dockerfile:55"]
        TiktokenCache["Path: /app/tiktoken-cache<br/>Dockerfile:61"]
        SupervisordConfig["Config: supervisord.conf<br/>Dockerfile:123"]
        EntrypointScript["Script: scripts/docker-entrypoint.sh<br/>Dockerfile:140"]
    end

    NL_Frontend --> FrontendBuilder
    NL_Backend --> BackendBuilder
    NL_Runtime --> RuntimeBase

    FrontendBuilder --> NpmBuild
    BackendBuilder --> UvSync
    BackendBuilder --> TiktokenCache
    SurrealBinary --> SingleTarget
    RuntimeBase --> SupervisordConfig
    RuntimeBase --> EntrypointScript
    RuntimeBase --> RuntimeTarget
    RuntimeBase --> SingleTarget
```
Sources: [Dockerfile:8-158]()

The build process uses `uv` for Python dependency management [Dockerfile:55]() and includes pre-downloaded `tiktoken` encodings to support offline operation [Dockerfile:57-63](). The frontend is built into a standalone Next.js server [Dockerfile:95-99](). The `Makefile` defines targets like `docker-build-local`, `docker-push`, and `docker-push-latest` for building and publishing images across multiple platforms using `docker buildx` [Makefile:69-137]().

For deep dive into the build logic, see [Docker Build System](#10.4).

Sources: [Dockerfile:1-158](), [Makefile:69-137]()

---

## Environment Variables & Configuration

Configuration is handled primarily through environment variables. The most critical variable is `OPEN_NOTEBOOK_ENCRYPTION_KEY`, which is used to secure AI provider credentials stored in the database [docker-compose.yml:33-35]().

**Essential Variables:**
- `SURREAL_URL`: Database connection string, typically `ws://surrealdb:8000/rpc` for multi-container setups [docker-compose.yml:39]().
- `TIKTOKEN_CACHE_DIR`: Location for pre-downloaded tokenizer files, set to `/app/tiktoken-cache` within the container [Dockerfile:105]().
- `API_HOST`: Binds the API to all IPv4 interfaces (`0.0.0.0`) by default [Dockerfile:107]().
- `API_URL`: External URL for the frontend to reach the API, can be set at runtime [Dockerfile:130-131]().
- `OPEN_NOTEBOOK_WORKER_MAX_TASKS`: Configures the maximum concurrent background tasks the worker processes [docker-compose.yml:52-55]().
- `UV_CACHE_DIR`, `PLAYWRIGHT_BROWSERS_PATH`, `HF_HOME`: Caches for heavy extraction runtimes like Docling and Crawl4AI, located under `/app/data` for volume persistence [Dockerfile:114-116]().

For a full reference, see [Environment Variables & Configuration](#10.5).

Sources: [Dockerfile:101-116](), [docker-compose.yml:33-55]()

---

## Service Orchestration & Health Checks

Open Notebook uses `supervisord` to manage multiple processes within the application container. This ensures that if the background worker or API crashes, they are automatically restarted [supervisord.conf:17,27,47]().

**Service Priorities:**
- **API** (`uvicorn api.main:app`): Priority 10 [supervisord.conf:18]().
- **Worker** (`surreal-commands-worker`): Priority 20 [supervisord.conf:31]().
- **Frontend** (`node server.js`): Priority 30 [supervisord.conf:48]().
- **SurrealDB** (Single-container only): Appended to `supervisord.conf` by the `single` Docker stage [Dockerfile:154]().

The frontend uses a `wait-for-api.sh` script to ensure the API is healthy before attempting to serve traffic [supervisord.conf:39](). The `docker-entrypoint.sh` script handles the installation of opt-in heavy runtimes before `supervisord` starts [Dockerfile:138-141]().

For details on orchestration logic, see [Service Orchestration & Health Checks](#10.6).

Sources: [supervisord.conf:1-50](), [Dockerfile:138-141]()

---

