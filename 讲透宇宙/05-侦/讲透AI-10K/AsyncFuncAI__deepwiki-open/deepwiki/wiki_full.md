# Page: DeepWiki-Open Overview

# DeepWiki-Open Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.kr.md](README.kr.md)
- [README.md](README.md)
- [README.vi.md](README.vi.md)
- [README.zh.md](README.zh.md)
- [api/README.md](api/README.md)
- [api/main.py](api/main.py)
- [docker-compose.yml](docker-compose.yml)

</details>



DeepWiki-Open is an automated documentation engine that transforms software repositories into interactive, structured wikis [README.md:5-10](). By leveraging Retrieval-Augmented Generation (RAG) and Large Language Models (LLMs), it analyzes codebases to generate comprehensive explanations, visual architecture diagrams, and a searchable knowledge base [README.md:5-11]().

This page serves as a high-level introduction to DeepWiki-Open, its architecture, key components, and how the frontend and backend interact. 

For detailed setup, deployment, and operational procedures, refer to the child sections:
- [Getting Started](#1.1) — Step-by-step setup for local development, Docker deployment, and local models.
- [Docker & CI/CD Deployment](#1.2) — Multi-stage builds, `docker-compose.yml` orchestration, and GitHub Actions.
- [Kubernetes Helm Chart](#1.3) — Helm chart deployments, values configuration, and Kubernetes manifests.

---

## System Capabilities

The platform supports a wide range of repository sources and AI providers to ensure flexibility across different development environments:

| Feature | Supported Providers / Platforms |
|:---|:---|
| **Repository Sources** | GitHub, GitLab, Bitbucket (Public & Private), and Local Paths [README.md:5-5]() |
| **LLM Providers** | Google Gemini, OpenAI, OpenRouter, Azure OpenAI, Ollama, Bedrock, DashScope, LiteLLM [api/README.md:62-67]() |
| **Output Formats** | Interactive Wiki, Mermaid Diagrams, Deep Research, Codemaps, Workshops, Slides [README.md:7-11]() |
| **Internationalization** | Support for 10 languages including English, Chinese, Japanese, and Russian [README.md:18]() |

Sources: [README.md:5-18](), [api/README.md:62-67]()

---

## High-Level Architecture

DeepWiki-Open uses a decoupled architecture consisting of a Next.js frontend (port `3000`) and a FastAPI backend (port `8001`) [api/main.py:50-54](), [docker-compose.yml:6-8](). The frontend manages user interactions and repository visualization, while the backend handles the heavy lifting of cloning, indexing, and documentation generation.

### Request Lifecycle & Data Flow

The following diagram bridges natural language subsystem descriptions to actual backend modules (`api/main.py`, `api/routers/`) and frontend components.

Title: "System Data Flow"
```mermaid
graph TD
    subgraph FrontendSpace["Frontend Space"]
        HomeSrc["src/app/page.tsx"] --> WikiUtil["utils/wikiTask.ts"]
        RepoPage["src/app/[owner]/[repo]/page.tsx"] --> WikiUtil
        AskComp["src/components/Ask.tsx"] --> WSClient["utils/websocketClient.ts"]
    end

    subgraph FastAPIBackendSpace["FastAPI Backend Space"]
        MainPy["api/main.py"] --> Routers["api/routers/"]
        Routers --> WikiRouter["api/routers/wiki.py"]
        Routers --> ChatRouter["api/routers/chat.py"]
        Routers --> CodemapRouter["api/routers/codemap.py"]
        
        WikiRouter --> WikiServices["api/services/research.py"]
        ChatRouter --> ResearchServices["api/services/research.py"]
        
        WikiServices --> LocalRepo["Local Repository Storage"]
        WikiServices --> VectorDB["LocalDB FAISS"]
    end

    subgraph ExternalServices["External Services"]
        LLMClients["api/clients/"]
        EmbedProviders["Embedding Providers"]
        GitHosting["GitHub/GitLab/Bitbucket"]
    end

    WikiUtil -- "POST /wiki/tasks" --> MainPy
    LocalRepo --> ResearchServices
    ResearchServices --> VectorDB
    ResearchServices --> LLMClients
    WikiServices --> EmbedProviders
    GitHosting --> WikiServices
```
Sources: [api/main.py:50-73](), [docker-compose.yml:1-29]()

---

## Key Components

### 1. Task-Based Wiki Generation
The system uses a task-based generation model. Users submit a wiki generation task which the backend processes asynchronously. Progress is tracked via a Server-Sent Events (SSE) stream, allowing the UI to display real-time updates on page generation and indexing. The backend manages these via the `api/routers/wiki.py` module [api/main.py:68](). The frontend component `RepoWikiPage` [src/app/[owner]/[repo]/page.tsx:101-101]() handles the submission and subscription to these tasks [src/app/[owner]/[repo]/page.tsx:149-171]().

Sources: [api/main.py:68](), [src/app/[owner]/[repo]/page.tsx:101-171]()

### 2. RAG & Chat Engine
The core intelligence resides in the Retrieval-Augmented Generation subsystem. The backend components retrieve relevant code snippets and construct context-rich prompts [README.md:7-11](). The system supports:
*   **Fast**: Quick and responsive answers using direct LLM calls.
*   **Deep Research**: Iterative agentic loop for thorough investigation.
*   **Codemap**: Structured explanations grounded in code citations using WebSocket connections.
The `Ask` component [src/components/Ask.tsx:110-110]() in the frontend manages the chat interface and different modes of interaction [src/components/Ask.tsx:35-41]().

Sources: [README.md:7-11](), [src/components/Ask.tsx:35-110]()

### 3. Frontend Visualization & i18n
The frontend features a robust UI for exploring codebases, including tree navigation and Mermaid for rendering architectural diagrams. The system implements a full internationalization system supporting dynamic locale switching across 10 languages [README.md:18](). The `Home` component [src/app/page.tsx:45-45]() and `RepoWikiPage` [src/app/[owner]/[repo]/page.tsx:101-101]() are key entry points for user interaction.

Title: "Code Entity Mapping: Frontend to Backend Interaction"
```mermaid
graph LR
    subgraph FrontendSpace["Frontend Space"]
        HomeTsx["src/app/page.tsx"]
        RepoWikiTsx["src/app/[owner]/[repo]/page.tsx"]
        AskTsx["src/components/Ask.tsx"]
    end

    subgraph FastAPISpace["FastAPI Space"]
        RouterSystem["api/routers/system.py"]
        RouterWiki["api/routers/wiki.py"]
        RouterChat["api/routers/chat.py"]
        RouterCodemap["api/routers/codemap.py"]
    end

    HomeTsx -- "GET /models/config" --> RouterSystem
    RepoWikiTsx -- "POST /wiki/tasks" --> RouterWiki
    RepoWikiTsx -- "GET /wiki/tasks/{id}/stream" --> RouterWiki
    AskTsx -- "WS /ws/chat" --> RouterChat
    AskTsx -- "WS /ws/codemap" --> RouterCodemap
```
Sources: [api/main.py:65-71](), [src/app/page.tsx:154-174](), [src/app/[owner]/[repo]/page.tsx:149-171](), [src/components/Ask.tsx:20-21]()

---

## Deployment & Setup

DeepWiki-Open is designed to be portable, supporting both manual installation and containerized deployment.

*   **Docker & Docker Compose**: The project includes a multi-stage build process and orchestrates services with persistence for repository and embedding data via volumes at `~/.adalflow` [docker-compose.yml:1-29]().
*   **Environment Configuration**: The system relies on a `.env` file for API keys, port settings, and model selections [docker-compose.yml:9-10](). The `api/README.md` provides detailed instructions on setting up environment variables for various LLM providers [api/README.md:23-105]().
*   **Modular Routers**: The API is structured into functional domains (`auth`, `chat`, `codemap`, `repo`, `system`, `wiki`) registered in the main application [api/main.py:65-71]().

For detailed setup, containerization, and orchestration instructions, see the child pages:
- [Getting Started](#1.1)
- [Docker & CI/CD Deployment](#1.2)
- [Kubernetes Helm Chart](#1.3)

Sources: [api/main.py:1-118](), [docker-compose.yml:1-29](), [api/README.md:23-105]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [Dockerfile-ollama-local](Dockerfile-ollama-local)
- [Ollama-instruction.md](Ollama-instruction.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [api/config/embedder.json.bak](api/config/embedder.json.bak)
- [api/config/embedder.ollama.json.bak](api/config/embedder.ollama.json.bak)
- [api/config/embedder.openai_compatible.json.bak](api/config/embedder.openai_compatible.json.bak)
- [api/poetry.lock](api/poetry.lock)
- [api/pyproject.toml](api/pyproject.toml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pytest.ini](pytest.ini)
- [run.sh](run.sh)
- [screenshots/Ollama.png](screenshots/Ollama.png)
- [tests/test_repository.py](tests/test_repository.py)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This page provides comprehensive technical setup instructions for configuring the DeepWiki-Open development environment, deploying via containerization (`Dockerfile-ollama-local`), and establishing local model execution via Ollama [Ollama-instruction.md:1-195](), [Dockerfile-ollama-local:1-124](). It details dependency management using Poetry [api/pyproject.toml:7-9](), package execution via `uv` [run.sh:1-1](), and environment configuration across backend and frontend runtimes.

Sources: [Ollama-instruction.md:1-195](), [Dockerfile-ollama-local:1-124](), [api/pyproject.toml:7-9](), [run.sh:1-1]().

---

## Environment Prerequisites & Variables

DeepWiki-Open utilizes a hybrid architecture composed of a FastAPI Python backend and a Next.js TypeScript frontend [Dockerfile-ollama-local:3-124]().

| Runtime / Tool | Version / Requirement | Code Entity / Role Reference |
| :--- | :--- | :--- |
| **Python** | `>=3.11` | Backend logic, RAG ingestion, and LLM orchestration [api/pyproject.toml:11-11](), [.python-version:1-1](). |
| **Node.js** | `20.x` | Frontend SSR and Next.js standalone server [Dockerfile-ollama-local:3-3](), [Dockerfile-ollama-local:84-84](). |
| **Poetry** | `2.0.1` | Python dependency locking and virtual environment generation [api/poetry.lock:1-1](), [api/pyproject.toml:40-42](). |
| **uv** | Latest | Fast Python package runner utilized in helper scripts [run.sh:1-1](). |
| **Ollama** | Latest | Local model execution engine for `OllamaClient` backends [Ollama-instruction.md:9-25](), [api/config/embedder.ollama.json.bak:3-3](). |

### Configuration Variables (`.env`)
Environment variables are parsed via `python-dotenv` [api/pyproject.toml:23-23]() and injected during container startup [Dockerfile-ollama-local:98-100]():
*   `GOOGLE_API_KEY`: Required when instantiating Google Generative AI clients [api/pyproject.toml:15-15]().
*   `OPENAI_API_KEY`: Required for OpenAI text generation and default embeddings [api/pyproject.toml:24-24]().
*   `OPENROUTER_API_KEY`: Optional key for OpenRouter models.
*   `OLLAMA_HOST`: Target endpoint for the Ollama daemon (defaults to `http://localhost:11434`) [Ollama-instruction.md:51-51]().
*   `PORT`: FastAPI server port binding (defaults to `8001`) [Dockerfile-ollama-local:116-116]().
*   `SERVER_BASE_URL`: Base URI for Next.js API proxy routing to the backend [Dockerfile-ollama-local:118-118]().
*   `TIKTOKEN_CACHE_DIR`: Directory override for tokenizers cache initialization [Dockerfile-ollama-local:74-74]().

Sources: [api/pyproject.toml:11-42](), [api/poetry.lock:1-1](), [Dockerfile-ollama-local:3-118](), [Ollama-instruction.md:9-51](), [run.sh:1-1](), [.python-version:1-1]().

---

## Local Development Setup

Local development requires running the FastAPI backend API server and the Next.js development server concurrently [Ollama-instruction.md:60-70]().

### 1. Backend Setup (FastAPI)
The backend manages dependencies via `api/pyproject.toml` [api/pyproject.toml:1-45]() and `api/poetry.lock` [api/poetry.lock:1-30]().
1. Install dependencies:
   ```bash
   python -m pip install poetry==2.0.1 && poetry install
   ```
   [Ollama-instruction.md:62-62]()
2. Start the FastAPI server using Python or `run.sh`:
   ```bash
   python -m api.main
   ```
   [Ollama-instruction.md:63-63]() or via `uv run -m api.main` [run.sh:1-1]().

### 2. Frontend Setup (Next.js)
1. Install Node packages from the project root:
   ```bash
   npm install
   ```
   [Ollama-instruction.md:68-68]()
2. Launch the Next.js development server:
   ```bash
   npm run dev
   ```
   [Ollama-instruction.md:69-69](), [package.json:5-10]().

Sources: [api/pyproject.toml:1-45](), [api/poetry.lock:1-30](), [Ollama-instruction.md:60-70](), [package.json:5-10](), [run.sh:1-1]().

---

## Docker Deployment & Orchestration

Containerized deployment is defined in `Dockerfile-ollama-local`, which multi-stage builds Node.js, Python virtual environments, and the Ollama binaries [Dockerfile-ollama-local:1-124]().

### Container Startup Script (`start.sh`)
During the image build phase, `/app/start.sh` is generated [Dockerfile-ollama-local:93-113](). It initializes the `ollama serve` daemon in the background, loads environment variables from `.env`, boots the FastAPI application (`api/main.py`), and runs the Next.js standalone production server (`server.js`) [Dockerfile-ollama-local:93-112]().

Container Architecture to Code Entity Mapping
```mermaid
graph TD
    HostEnv[".env configuration file"] --> Entrypoint["start.sh [/app/start.sh]"]
    Volume["~/.adalflow volume mount"] --> FastAPIApp["python -m api.main [api/main.py]"]
    
    Entrypoint --> OllamaDaemon["ollama serve"]
    Entrypoint --> FastAPIApp
    Entrypoint --> NextStandalone["node server.js [.next/standalone]"]
    
    FastAPIApp --> Volume
    NextStandalone -->|"API Proxy Requests"| FastAPIApp
```
Sources: [Dockerfile-ollama-local:1-124]().

---

## Ollama Local-Model Configuration

DeepWiki-Open supports offline execution through Ollama for zero-cost local code analysis [Ollama-instruction.md:1-8]().

### 1. Model Pulling
After installing Ollama [Ollama-instruction.md:9-25](), download the required text and embedding models:
```bash
ollama pull nomic-embed-text
ollama pull qwen3:1.7b
```
[Ollama-instruction.md:32-34]()

### 2. Configuration Swap
Switch the system embedder profile to Ollama by copying the backup configuration [Ollama-instruction.md:54-58]():
```bash
cp api/config/embedder.ollama.json.bak api/config/embedder.json
```
This specifies `OllamaClient` and sets `nomic-embed-text` as the embedding model [api/config/embedder.ollama.json.bak:3-6]().

### 3. RAG Pipeline Initialization Flow
When a user initiates local repository indexing, execution passes from the frontend UI router through FastAPI and the RAG ingestion subsystem to `OllamaClient` [api/config/embedder.ollama.json.bak:3-3](), [tests/test_repository.py:10-85]().

RAG Execution Flow to Code Entities Mapping
```mermaid
sequenceDiagram
    participant UI as "Next.js Page [src/app/page.tsx]"
    participant API as "FastAPI App [api/main.py]"
    participant RepoHandler as "Repository Manager [api/repository.py:Repo]"
    participant RAGPipe as "RAG Pipeline [api/rag/pipeline.py]"
    participant OllamaEngine as "Ollama Client [OllamaClient]"

    UI->>API: "POST /repo/prepare"
    API->>RepoHandler: "download() or verify local path"
    RepoHandler-->>API: "Repository path ready"
    API->>RAGPipe: "DatabaseManager lifecycle & document traversal"
    RAGPipe->>OllamaEngine: "get_embedding(nomic-embed-text)"
    OllamaEngine-->>RAGPipe: "vector embeddings"
    RAGPipe-->>API: "LocalDB index persisted"
    API-->>UI: "SSE status complete"
```
Sources: [Ollama-instruction.md:1-195](), [Dockerfile-ollama-local:27-52](), [api/pyproject.toml:25-25](), [api/config/embedder.ollama.json.bak:1-22](), [tests/test_repository.py:10-85]().

---

## Troubleshooting Setup Issues

| Issue | Cause | Resolution |
| :--- | :--- | :--- |
| **`ModuleNotFoundError`** | Python packages missing in active environment. | Execute `poetry install` [Ollama-instruction.md:62-62](). |
| **Connection Refused** | FastAPI backend is not active on port 8001. | Start the server using `python -m api.main` [Ollama-instruction.md:63-63]() or `run.sh` [run.sh:1-1](). |
| **Cannot connect to Ollama** | Ollama background daemon is offline or unreachable. | Verify daemon availability via `ollama list` and check `OLLAMA_HOST` [Ollama-instruction.md:123-125](). |
| **Ollama Embeddings Fail** | The `nomic-embed-text` model is not installed. | Pull the model using `ollama pull nomic-embed-text` [Ollama-instruction.md:32-32](). |
| **Python Version Mismatch** | Host Python runtime is below 3.11. | Install Python 3.11+ as required by metadata [api/pyproject.toml:11-11](), [.python-version:1-1](). |
| **Git Clone Errors** | Missing `git` binary or invalid credentials. | Ensure `git` is installed; required by `Repo.download()` [tests/test_repository.py:34-35](). |

Sources: [api/pyproject.toml:1-45](), [run.sh:1-1](), [.python-version:1-1](), [Ollama-instruction.md:120-134](), [tests/test_repository.py:25-36]().

---

# Page: Docker & CI/CD Deployment

# Docker & CI/CD Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build-push.yml](.github/workflows/docker-build-push.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Dockerfile-litellm](Dockerfile-litellm)
- [api/config/embedder.litellm.json](api/config/embedder.litellm.json)
- [api/config/generator.litellm.json](api/config/generator.litellm.json)
- [api/main.py](api/main.py)
- [docker-compose-litellm.env](docker-compose-litellm.env)
- [docker-compose-litellm.yml](docker-compose-litellm.yml)
- [docker-compose.yml](docker-compose.yml)
- [litellm-config.yml](litellm-config.yml)
- [next.config.ts](next.config.ts)

</details>



This page details the containerization and automated deployment infrastructure of DeepWiki-Open. The project utilizes a multi-stage Docker build process to package both the FastAPI backend and Next.js frontend into a single production-ready image, orchestrated via Docker Compose and built across multiple architectures using GitHub Actions.

---

## Multi-Stage Docker Architecture

The `Dockerfile` is structured to minimize image size and build time by separating dependency installation from the final runtime environment. It leverages four distinct stages to handle the hybrid Python/Node.js stack.

### Build Stages

1.  **`node_deps` & `node_builder`**: Installs NPM packages and executes `npm run build` [Dockerfile:8-23](). It uses a `node:20-alpine3.22` base [Dockerfile:6-6]() and sets `NODE_OPTIONS="--max-old-space-size=4096"` to prevent memory exhaustion during the Next.js build process [Dockerfile:21-21](). Telemetry is disabled via `NEXT_TELEMETRY_DISABLED=1` [Dockerfile:22-22]().
2.  **`py_deps`**: Handles the Python backend environment. It installs `poetry==2.0.1` and configures a local virtual environment [Dockerfile:25-34](). It specifically uses `POETRY_MAX_WORKERS=10` to accelerate dependency resolution and clears the cache post-installation [Dockerfile:33-34]().
3.  **Final Runtime Stage**: Uses `python:3.11-slim` as the base [Dockerfile:37-37](). It manually installs `nodejs`, `npm`, `git`, and `ca-certificates` via the Nodesource repository to support the frontend's standalone server and repository cloning capabilities [Dockerfile:42-54](). It then copies the pre-built Python virtual environment from `py_deps` to `/opt/venv` [Dockerfile:72-72]() and the Next.js standalone build from `node_builder` [Dockerfile:78-80]().

### Custom Certificate Injection
The build process includes an optional stage for enterprise environments requiring custom CA certificates. If files are provided in the directory specified by `CUSTOM_CERT_DIR` (default `certs`), the build script copies them to `/usr/local/share/ca-certificates` and runs `update-ca-certificates` [Dockerfile:4-4](), [Dockerfile:57-66]().

### Diagram: Docker Build Flow
This diagram maps the Docker build stages and runtime artifacts to underlying code entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BuildStage["Multi-Stage Build Pipeline"]
        RuntimeProcess["Container Runtime"]
    end

    subgraph "CodeEntitySpace"
        node_builder["node_builder (Stage)"] -- "npm run build" --> standalone["server.js (Next.js Entry)"]
        py_deps["py_deps (Stage)"] -- "poetry install" --> venv["/opt/venv"]
        main_py["api/main.py"] --> uvicorn_run["uvicorn.run (api.main:app)"]
    end

    BuildStage --> node_builder
    BuildStage --> py_deps
    RuntimeProcess --> start_sh["/app/start.sh"]
    standalone --> start_sh
    venv --> start_sh
    uvicorn_run --> start_sh
```
Sources: [Dockerfile:1-114](), [api/main.py:103-118]()

---

## Container Entrypoint: start.sh

The `start.sh` script, generated during the Docker build, acts as the process manager for the container. It is responsible for environment initialization and service orchestration [Dockerfile:85-103]().

### Execution Logic
1.  **Environment Loading**: It attempts to export variables from a `.env` file if present [Dockerfile:88-90]().
2.  **Validation**: Checks for the existence of `OPENAI_API_KEY` and `GOOGLE_API_KEY`, issuing warnings if they are missing [Dockerfile:93-97]().
3.  **Process Management**:
    *   Starts the FastAPI backend: `python -m api.main --port 8001 &` [Dockerfile:100-100](). This executes the `uvicorn.run` command which handles the API lifecycle [api/main.py:110-118]().
    *   Starts the Next.js frontend: `PORT=3000 HOSTNAME=0.0.0.0 node server.js &` [Dockerfile:101-101]().
    *   Uses `wait -n` to monitor the processes; if either service exits, the container terminates [Dockerfile:102-103]().

Sources: [Dockerfile:85-114](), [api/main.py:103-118]()

---

## Service Orchestration (docker-compose.yml)

The `docker-compose.yml` file defines the standard deployment configuration, mapping ports and persisting data across restarts.

| Feature | Configuration | Purpose |
| :--- | :--- | :--- |
| **Ports** | `${PORT:-8001}:${PORT:-8001}` | Exposes the FastAPI backend port [docker-compose.yml:7-7]() |
| **Ports** | `3000:3000` | Exposes the Next.js frontend port [docker-compose.yml:8-8]() |
| **Volumes** | `~/.adalflow:/root/.adalflow` | Persists repository clones and vector database [docker-compose.yml:18-18]() |
| **Volumes** | `./api/logs:/app/api/logs` | Persists rotating application logs [docker-compose.yml:19-19]() |
| **Healthcheck** | `curl -f http://localhost:${PORT:-8001}/health` | Monitors API availability [docker-compose.yml:24-29]() |
| **Resources** | `mem_limit: 6g` | Prevents container OOM during heavy RAG operations [docker-compose.yml:21-22]() |

### LiteLLM & Local Model Integration
An alternative orchestration is provided in `docker-compose-litellm.yml`, which adds a `litellm` service and a `postgres` database [docker-compose-litellm.yml:2-32](). This setup allows DeepWiki-Open to interact with local models through a standardized OpenAI-compatible proxy configured in `litellm-config.yml` [litellm-config.yml:1-18]().

For users requiring local inference, `Dockerfile-litellm` includes an `ollama_base` stage that downloads the Ollama binary based on the `TARGETARCH` (amd64/arm64) and pre-pulls models like `qwen3:1.7b` and `nomic-embed-text` [Dockerfile-litellm:27-52](). The entrypoint in this variant also starts the `ollama serve` process in the background [Dockerfile-litellm:95-96]().

The `deepwiki` service in `docker-compose-litellm.yml` uses `Dockerfile-litellm` [docker-compose-litellm.yml:38-38]() and mounts LiteLLM-specific configuration files for the generator and embedder [docker-compose-litellm.yml:54-55](). These files, `generator.litellm.json` and `embedder.litellm.json`, configure the application to use LiteLLM as the default provider and specify local Ollama models [api/config/generator.litellm.json:2-3](). The `docker-compose-litellm.env` file sets the `LITELLM_BASE_URL` to point to the `litellm` service within the Docker network [docker-compose-litellm.env:4-4]().

Sources: [docker-compose.yml:1-29](), [docker-compose-litellm.yml:1-70](), [litellm-config.yml:1-26](), [Dockerfile-litellm:27-125](), [docker-compose-litellm.env:1-7](), [api/config/generator.litellm.json:1-216]()

---

## CI/CD: GitHub Actions Workflow

The project uses a sophisticated GitHub Actions workflow (`docker-build-push.yml`) to build and push multi-platform images to the GitHub Container Registry (GHCR).

### Multi-Platform Strategy
The workflow uses a matrix strategy to build on both `ubuntu-latest` (AMD64) and `ubuntu-24.04-arm` (ARM64) [.github/workflows/docker-build-push.yml:23-29](). This ensures native performance for Apple Silicon users and standard cloud servers. It uses `docker/setup-buildx-action@v3` to handle the cross-platform builds [.github/workflows/docker-build-push.yml:46-47]().

### Manifest Merging
The pipeline follows a two-job structure:
1.  **`build-and-push`**: Builds the image for a specific platform using `docker/build-push-action@v6` and exports the digest as an artifact [.github/workflows/docker-build-push.yml:66-91](). It leverages GitHub Actions cache (`type=gha`) to speed up subsequent builds [.github/workflows/docker-build-push.yml:76-77]().
2.  **`merge`**: Downloads all platform-specific digests and uses `docker buildx imagetools create` to combine them into a single multi-arch manifest under the `latest`, versioned, and SHA tags [.github/workflows/docker-build-push.yml:150-168](). It also attaches OCI annotations such as the repository description and creation timestamp [.github/workflows/docker-build-push.yml:157-160]().

### Diagram: CI/CD Pipeline to Registry
This diagram maps the CI/CD pipeline execution steps to code and workflow entities.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CIWorkflow["GitHub Actions Workflow Pipeline"]
        ContainerRegistry["GitHub Container Registry"]
    end

    subgraph "CodeEntitySpace"
        Push["push.branches: [ main ]"] --> MatrixBuild["build-and-push (Job)"]
        MatrixBuild --> DigestUpload["upload-artifact@v4"]
        DigestUpload --> MergeJob["merge (Job)"]
        MergeJob --> ImageTags["docker buildx imagetools create"]
    end

    CIWorkflow --> Push
    ImageTags --> ContainerRegistry
```
Sources: [.github/workflows/docker-build-push.yml:1-173]()

---

## Development vs Production Runtime

The backend entry point `api/main.py` dynamically adjusts its behavior based on the `NODE_ENV` environment variable [api/main.py:26-27]().

*   **Development Mode**: If `NODE_ENV` is not `production`, the server enables hot-reloading via `watchfiles` [api/main.py:27-28](). It applies a monkey patch to `watchfiles.watch` to exclude the `logs` directory from triggering restarts, ensuring that log writes do not cause infinite reload loops [api/main.py:35-48]().
*   **Production Mode**: Reloading is disabled, and `uvicorn` runs as a static process [api/main.py:110-118](). The `SERVER_BASE_URL` is set to point to the local backend port [Dockerfile:108-108]().
*   **Token Encoding Cache**: To avoid repeated downloads of tiktoken encoding files, the Dockerfile pre-warms the cache for `cl100k_base` in `/opt/tiktoken_cache/` [Dockerfile:69-74]().
*   **Logging Infrastructure**: The `setup_logging` function in `api/logger.py` configures the application's logging behavior [api/main.py:18-19](). Logs are persisted via a volume mapping to `./api/logs` in the host filesystem [docker-compose.yml:19-19]().

Sources: [api/main.py:18-118](), [Dockerfile:69-108](), [docker-compose.yml:19-19](), [.dockerignore:1-60]()

---

# Page: Kubernetes Helm Chart

# Kubernetes Helm Chart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ct.yaml](.github/ct.yaml)
- [.github/workflows/helm-chart.yml](.github/workflows/helm-chart.yml)
- [charts/deepwiki-open/.helmignore](charts/deepwiki-open/.helmignore)
- [charts/deepwiki-open/Chart.yaml](charts/deepwiki-open/Chart.yaml)
- [charts/deepwiki-open/README.md](charts/deepwiki-open/README.md)
- [charts/deepwiki-open/README.md.gotmpl](charts/deepwiki-open/README.md.gotmpl)
- [charts/deepwiki-open/ci/default-values.yaml](charts/deepwiki-open/ci/default-values.yaml)
- [charts/deepwiki-open/ci/no-persistence-values.yaml](charts/deepwiki-open/ci/no-persistence-values.yaml)
- [charts/deepwiki-open/templates/NOTES.txt](charts/deepwiki-open/templates/NOTES.txt)
- [charts/deepwiki-open/templates/_helpers.tpl](charts/deepwiki-open/templates/_helpers.tpl)
- [charts/deepwiki-open/templates/configmap.yaml](charts/deepwiki-open/templates/configmap.yaml)
- [charts/deepwiki-open/templates/deployment.yaml](charts/deepwiki-open/templates/deployment.yaml)
- [charts/deepwiki-open/templates/httproute.yaml](charts/deepwiki-open/templates/httproute.yaml)
- [charts/deepwiki-open/templates/ingress.yaml](charts/deepwiki-open/templates/ingress.yaml)
- [charts/deepwiki-open/templates/pvc.yaml](charts/deepwiki-open/templates/pvc.yaml)
- [charts/deepwiki-open/templates/secret.yaml](charts/deepwiki-open/templates/secret.yaml)
- [charts/deepwiki-open/templates/service.yaml](charts/deepwiki-open/templates/service.yaml)
- [charts/deepwiki-open/templates/serviceaccount.yaml](charts/deepwiki-open/templates/serviceaccount.yaml)
- [charts/deepwiki-open/templates/tests/test-health.yaml](charts/deepwiki-open/templates/tests/test-health.yaml)
- [charts/deepwiki-open/tests/deployment_test.yaml](charts/deepwiki-open/tests/deployment_test.yaml)
- [charts/deepwiki-open/tests/exposure_test.yaml](charts/deepwiki-open/tests/exposure_test.yaml)
- [charts/deepwiki-open/values.schema.json](charts/deepwiki-open/values.schema.json)
- [charts/deepwiki-open/values.yaml](charts/deepwiki-open/values.yaml)

</details>



The `charts/deepwiki-open` Helm chart packages DeepWiki-Open for deployment on Kubernetes clusters (`>=1.25.0-0`) [charts/deepwiki-open/Chart.yaml:1-18](). The chart runs the published multi-platform container image (`ghcr.io/asyncfuncai/deepwiki-open`) [charts/deepwiki-open/README.md:7-11](), which co-locates the FastAPI Python backend on port `8001` and the Next.js frontend on port `3000` within a single container runtime. Because DeepWiki-Open manages its local repository cache, embeddings, and vector indices under `~/.adalflow` [charts/deepwiki-open/README.md:7-11](), the chart is architected as a single-replica deployment backed by a `PersistentVolumeClaim` [charts/deepwiki-open/templates/deployment.yaml:10]() with a `Recreate` deployment strategy.

---

## Chart Metadata, Schema Validation & Unit Tests

The chart is governed by metadata definitions, strict JSON schema validation, and unit test coverage using `helm-unittest`.

* **`Chart.yaml`**: Defines chart metadata including name `deepwiki-open`, version `0.1.0`, application version `latest`, and Kubernetes version constraints [charts/deepwiki-open/Chart.yaml:1-18]().
* **`values.schema.json`**: Enforces strict typing, required fields (`image`, `service`, `persistence`, `resources`), and patterns for options like image digests and storage sizes [charts/deepwiki-open/values.schema.json:1-179]().
* **`tests/deployment_test.yaml`**: Implements comprehensive unit assertions validating security contexts, probe endpoints, volume mounts, secret configurations, and node selectors [charts/deepwiki-open/tests/deployment_test.yaml:1-188]().
* **`.helmignore`**: Specifies files and directories ignored during packaging, such as temporary files, tests, and CI configurations [charts/deepwiki-open/.helmignore:1-13]().

```mermaid
title "Chart Definition and Validation Architecture"
graph TD
    subgraph "Natural Language Space"
        MS["Metadata & Schema Specifications"] -->|Enforces Rules| VY["values.yaml Configuration"]
        TS["Unit Test Suite"] -->|Validates Templates| DT["Deployment & Secret Templates"]
    end
    subgraph "Code Entity Space"
        CY["Chart.yaml"]:::file --> VS["values.schema.json"]:::file
        UT["tests/deployment_test.yaml"]:::file --> DP["templates/deployment.yaml"]:::file
        CM["templates/configmap.yaml"]:::file --> DP
        SK["templates/secret.yaml"]:::file --> DP
    end
    MS -.-> CY
    TS -.-> UT
    classDef file fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Sources: [charts/deepwiki-open/Chart.yaml:1-18](), [charts/deepwiki-open/values.schema.json:1-179](), [charts/deepwiki-open/tests/deployment_test.yaml:1-188](), [charts/deepwiki-open/.helmignore:1-13]()*

---

## Configuration, Helpers & Values Management

Configuration is structured across default values, environment variable mappings, secret injections, and helm template helpers.

### Core Values and Helper Functions
Non-secret settings are supplied through `config` in `values.yaml` and rendered into a `ConfigMap` [charts/deepwiki-open/templates/deployment.yaml:72-75](). Provider API keys (e.g., `OPENAI_API_KEY`, `GOOGLE_API_KEY`, `DEEPWIKI_AUTH_CODE`) are managed via `secret.values` (rendered into an opaque Secret) or bound from an existing Kubernetes Secret via `secret.existingSecret` [charts/deepwiki-open/templates/deployment.yaml:76-79](), [charts/deepwiki-open/templates/secret.yaml:1-13]().

The `templates/_helpers.tpl` file defines crucial reuse logic:
* `deepwiki-open.fullname` [charts/deepwiki-open/templates/_helpers.tpl:5-16]() computes resource naming prefixes.
* `deepwiki-open.image` [charts/deepwiki-open/templates/_helpers.tpl:45-51]() resolves container image references using tags or digests.
* `deepwiki-open.validate` [charts/deepwiki-open/templates/_helpers.tpl:62-69]() validates configuration invariants, such as ensuring `existingSecret` and `values` are not both set.

```
Sources: [charts/deepwiki-open/templates/_helpers.tpl:1-69](), [charts/deepwiki-open/templates/configmap.yaml:1-12](), [charts/deepwiki-open/templates/secret.yaml:1-13]()
```

---

## Template Architecture & Workload Specification

The primary workload is defined in `templates/deployment.yaml` [charts/deepwiki-open/templates/deployment.yaml:1-150](). It enforces strict security hardening: the pod runs as an arbitrary non-root user (UID `1000`) with a read-only root filesystem (`readOnlyRootFilesystem: true`), dropping all Linux capabilities and mounting `emptyDir` scratch volumes for logs, temporary files, and Next.js caches [charts/deepwiki-open/templates/deployment.yaml:44-121]().

### Key Resource Templates
* **`templates/deployment.yaml`**: Orchestrates container ports (`http: 3000`, `api: 8001`), startup, liveness, and readiness probes (`/health`, `/api/auth/status`), and volume mounts [charts/deepwiki-open/templates/deployment.yaml:55-124]().
* **`templates/pvc.yaml`**: Dynamically provisions a `PersistentVolumeClaim` for `~/.adalflow` when persistence is enabled and no existing claim is specified [charts/deepwiki-open/templates/pvc.yaml:1-21]().
* **`templates/service.yaml`**: Exposes internal cluster services for both frontend and backend API ports.
* **`templates/serviceaccount.yaml`**: Provisions a dedicated `ServiceAccount` for the deployment.
* **`templates/NOTES.txt`**: Outputs post-installation instructions and port-forward commands [charts/deepwiki-open/templates/NOTES.txt:1-23]().

```mermaid
title "Deployment Template to Container Architecture"
graph TD
    subgraph "Natural Language Space"
        PD["Single Replica Deployment"] -->|Runs Container| CN["Container (deepwiki)"]
        CN -->|Persists Indices| PVC["Persistent Volume Claim (.adalflow)"]
        CN -->|Scratch Data| ED["EmptyDir Volumes (logs, /tmp, cache)"]
    end
    subgraph "Code Entity Space"
        DT["templates/deployment.yaml"]:::file --> RC["spec.template.spec.containers"]
        PV["templates/pvc.yaml"]:::file --> CL["PersistentVolumeClaim"]
        SC["templates/secret.yaml"]:::file --> EF["envFrom.secretRef"]
    end
    PD -.-> DT
    PVC -.-> PV
    classDef file fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Sources: [charts/deepwiki-open/templates/deployment.yaml:1-150](), [charts/deepwiki-open/templates/pvc.yaml:1-21](), [charts/deepwiki-open/templates/secret.yaml:1-13](), [charts/deepwiki-open/templates/NOTES.txt:1-23]()*

---

## Networking & Exposure

The chart supports standard Kubernetes Ingress and Gateway API `HTTPRoute` objects to expose both the frontend and backend services:
* **Service Exposure**: The `service` object defines ports for `http` (`3000`) and `api` (`8001`) [charts/deepwiki-open/values.yaml:61-70]().
* **Ingress Routing**: The `ingress.yaml` template iterates over host rules and `apiPaths` to route specific prefixes (such as `/ws` or `/codemap`) directly to the backend API port [charts/deepwiki-open/templates/ingress.yaml:1-47]().
* **Gateway API (`httproute.yaml`)**: Renders `HTTPRoute` objects supporting advanced parent references and separate API route bindings.

```
Sources: [charts/deepwiki-open/templates/ingress.yaml:1-47](), [charts/deepwiki-open/templates/httproute.yaml:1-50]()
```

---

## CI/CD Pipeline, CI Values & Chart Testing

Chart quality, linting, upgrades, and test configurations are continuously validated via GitHub Actions workflow definitions, chart-testing configurations, and CI-specific values files.

### CI Values Files (`ci/`)
* **`ci/default-values.yaml`**: Provides standard resource requests/limits and storage sizing for CI testing [charts/deepwiki-open/ci/default-values.yaml:1-8]().
* **`ci/no-persistence-values.yaml`**: Exercises stateless deployment configurations with persistence disabled and inline authentication secrets [charts/deepwiki-open/ci/no-persistence-values.yaml:1-14]().

### GitHub Workflow (`.github/workflows/helm-chart.yml`)
The workflow triggers on pull requests and pushes targeting `charts/**`, `.github/ct.yaml`, or the workflow file itself [.github/workflows/helm-chart.yml:1-15](). It executes the following stages:
1. **Linting**: Runs `ct lint --config .github/ct.yaml --all` [.github/workflows/helm-chart.yml:37-38]().
2. **Unit Tests**: Installs the `helm-unittest` plugin and executes unit test suites [charts/deepwiki-open/tests/deployment_test.yaml:1-188]() [.github/workflows/helm-chart.yml:40-43]().
3. **Kind Cluster Integration**: Spins up a local Kubernetes cluster using `helm/kind-action` and runs `ct install` to verify clean cluster installation [.github/workflows/helm-chart.yml:45-48]().

### Chart Testing Configuration (`.github/ct.yaml`)
Configures chart directories (`charts`), target branches (`main`), and command timeouts (`900s`) [.github/ct.yaml:1-5]().

```mermaid
title "Helm Chart CI/CD Pipeline Flow"
graph TD
    subgraph "Trigger Space"
        PR["Pull Request / Push on charts/**"]:::git --> GH["GitHub Action: helm-chart.yml"]:::workflow
    end
    subgraph "Validation Space"
        GH --> CT["ct lint --config .github/ct.yaml"]:::ci
        GH --> UT["helm unittest charts/deepwiki-open"]:::ci
    end
    subgraph "Cluster Installation Space"
        GH --> KA["helm/kind-action (Kind Cluster)"]:::k8s
        KA --> INST["ct install --config .github/ct.yaml"]:::ci
    end
    classDef git fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef workflow fill:#f3f3f3,stroke:#333,stroke-width:1px;
    classDef ci fill:#eaeaea,stroke:#333,stroke-width:1px;
    classDef k8s fill:#dedede,stroke:#333,stroke-width:1px;
```
*Sources: [.github/workflows/helm-chart.yml:1-48](), [.github/ct.yaml:1-5](), [charts/deepwiki-open/ci/default-values.yaml:1-8](), [charts/deepwiki-open/ci/no-persistence-values.yaml:1-14]()*

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [api/README.md](api/README.md)
- [api/main.py](api/main.py)
- [docker-compose.yml](docker-compose.yml)

</details>





The DeepWiki-Open backend is a Python-based service built on the **FastAPI** framework [api/main.py:50-54](). It serves as the orchestration layer between the Next.js frontend, various LLM/Embedding providers, and the RAG (Retrieval-Augmented Generation) pipeline. The backend manages repository ingestion, vector storage, and streaming responses for wiki generation, chat, and codemap features.

### System Overview

The backend is provider-agnostic, supporting multiple LLM backends including OpenAI, Google Gemini, Anthropic, AWS Bedrock, Azure AI, DashScope, LiteLLM, and local models via Ollama. It uses a modular architecture where the API layer delegates logic to specialized routers and services.

#### High-Level Request Flow

The following diagram illustrates how a request (e.g., generating a wiki page or asking a question) moves through the system:

**Logic Flow: From Request to Response**
```mermaid
graph TD
    subgraph "ClientSpace"["Client Space"]
        User["Frontend (Next.js)"]
    end

    subgraph "APILayer"["API Layer api/routers/"]
        Endpoint["FastAPI Routers"]
        WS["WebSocket Handlers"]
    end

    subgraph "Orchestration"["Orchestration & Services"]
        Config["Config System api/config.py"]
        Research["Research Service api/services/research.py"]
        Codemap["Codemap Service api/services/codemap.py"]
        WikiTasks["Wiki Task Registry api/services/wiki/tasks.py"]
    end

    subgraph "ProviderSpace"["Provider Space"]
        LLM["LLM Clients api/clients/"]
        Embed["Embedding Clients"]
    end

    User -- "REST API" --> Endpoint
    User -- "WebSocket" --> WS
    Endpoint -- "Load Config" --> Config
    Endpoint -- "Wiki Task" --> WikiTasks
    WS -- "RAG Chat" --> Research
    WS -- "Code Analysis" --> Codemap
    Research -- "Prompt" --> LLM
    Codemap -- "Retrieve" --> Embed
    LLM -- "Stream Tokens" --> WS
    WS -- "Markdown/NDJSON" --> User
```
Sources: [api/main.py:64-72]()

---

### Core Subsystems

The backend is divided into six major functional areas:

#### 1. FastAPI Application & Routers
The application entry point is `api/main.py`, which aggregates routers for `auth`, `chat`, `codemap`, `repo`, `system`, and `wiki` [api/main.py:15, 64-72](). This structure provides a clean separation of concerns for REST and WebSocket endpoints. The application includes a dynamic root endpoint that lists all available routes [api/main.py:75-100]().

*   For details, see [FastAPI Application & Routers](#2.1)

#### 2. Chat, Research & Streaming Services
This subsystem handles complex conversational logic, including "Deep Research" iterations and RAG context assembly. It manages provider-specific streaming implementations for real-time token delivery using the request schema. The prompt builder handles context injection and history.

*   For details, see [Chat, Research & Streaming Services](#2.2)

#### 3. Codemap Service
The `codemap` subsystem provides a specialized pipeline for repository visualization and code understanding. It uses a two-phase LLM process (skeleton + enrich) and streams structured NDJSON events to the frontend via dedicated WebSocket and HTTP fallback endpoints.

*   For details, see [Codemap Service](#2.3)

#### 4. Wiki Generation Service
The wiki generation service is a task-based system defined in `api/services/wiki/tasks.py`. It handles the full lifecycle of repository documentation, from structure parsing to concurrent page generation and local persistence in the wiki cache.

*   For details, see [Wiki Generation Service](#2.4)

#### 5. Configuration System
The system uses a dynamic configuration loader in `api/config.py` that reads from JSON files such as `generator.json` and `embedder.json`. It supports environment variable injection for API keys like `GOOGLE_API_KEY`, `OPENAI_API_KEY`, and AWS credentials.

*   For details, see [Configuration System](#2.5)

#### 6. Logging & Utility Infrastructure
Infrastructure includes global logging setup in `api/logger.py` [api/main.py:18-19]() and repository management utilities in `api/repository.py` for handling Git clones and file traversal. Development-specific optimizations like the `patched_watch` function prevent unnecessary server reloads by excluding the `logs` directory [api/main.py:26-48]().

*   For details, see [Logging & Utility Infrastructure](#2.6)

---

### Code Entity Mapping

This diagram bridges the conceptual "Natural Language Space" with the "Code Entity Space" by associating system names with specific code identifiers.

**Entity Mapping: API and Service Infrastructure**
```mermaid
classDiagram
    class FastAPI_App["api/main.py"] {
        +app: FastAPI
        +include_router()
    }
    class Router_Registry["api/routers/"] {
        +auth
        +chat
        +codemap
        +repo
        +system
        +wiki
    }
    class Repo_Manager["api/repository.py"] {
        +Repo
        +get_repo_content()
    }

    FastAPI_App --> Router_Registry : "Mounts Routers"
    Router_Registry --> Repo_Manager : "Manages Local/Remote Code"
```
Sources: [api/main.py:64-72]()

**Entity Mapping: Configuration and Data Persistence**
```mermaid
graph LR
    subgraph "ConfigEntities"["Configuration Entities api/config.py"]
        JSON["JSON Config Files"]
        GenConfig["load_generator_config()"]
        EmbConfig["load_embedder_config()"]
        EnvReplacer["replace_env_placeholders()"]
    end

    subgraph "StorageEntities"["Storage Entities"]
        AdalRoot["~/.adalflow"]
        Logs["api/logs/"]
        Env[".env"]
    end

    JSON -- "Processed by" --> EnvReplacer
    EnvReplacer -- "Feeds" --> GenConfig
    EnvReplacer -- "Feeds" --> EmbConfig
    AdalRoot -- "Persists Repos/DBs" --> JSON
    Logs -- "Mapped to" --> AdalRoot
```
Sources: [docker-compose.yml:17-19]()

---

### Execution Environment

The backend runs in a containerized environment via `docker-compose.yml`. It persists data in the `~/.adalflow` directory to ensure that repository indexes and embeddings are not lost [docker-compose.yml:17-18](). During development, it uses `uvicorn` with a custom `watchfiles` patch to exclude the `logs` directory from triggering reloads [api/main.py:26-48](). The `api/logs/` directory is also explicitly ignored in `.gitignore` [.gitignore:24]().

| Component | Port | Purpose |
| :--- | :--- | :--- |
| **FastAPI (Backend)** | 8001 | REST API & WebSocket server [api/main.py:105-118]() |
| **Next.js (Frontend)** | 3000 | User Interface [docker-compose.yml:8]() |
| **Persistence Root** | N/A | Storage at `~/.adalflow` [docker-compose.yml:18]() |

Sources: [docker-compose.yml:1-29](), [api/main.py:103-118](), [.gitignore:24]()

---

# Page: FastAPI Application & Routers

# FastAPI Application & Routers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [api/main.py](api/main.py)
- [api/routers/wiki.py](api/routers/wiki.py)
- [docker-compose.yml](docker-compose.yml)
- [src/utils/contentDisposition.ts](src/utils/contentDisposition.ts)
- [tests/backend/routers/test_wiki_export.py](tests/backend/routers/test_wiki_export.py)
- [tests/frontend/contentDisposition.test.mjs](tests/frontend/contentDisposition.test.mjs)

</details>



The FastAPI application serves as the central orchestration layer for DeepWiki-Open. It manages RESTful endpoints for repository scanning, wiki structure persistence, and model configuration, while delegating real-time chat and RAG operations to specialized routers. The backend is structured into a modular router-based architecture under `api/routers/`.

Sources: [api/main.py:1-118](), [api/routers/wiki.py:1-193]()

## Application Entry & Configuration

The application is initialized as a FastAPI instance in `api/main.py` [api/main.py:50-54](). It incorporates `CORSMiddleware` to allow cross-origin requests [api/main.py:56-62]() and establishes a global logging configuration via `api.logger.setup_logging` [api/main.py:18-19]().

A key feature of the entry point is the specialized `watchfiles` patch used during development. It restricts file watching to specific subdirectories (excluding `logs`) to optimize hot-reloading performance by filtering the `api` directory for directories and `.py` files [api/main.py:27-48]().

### Router Registration Pattern
The application dynamically includes routers from the `api/routers/` package. Each module within the package defines a `router` object that is registered to the main app instance using `app.include_router()` [api/main.py:64-72]().

*   `system`: Health checks and global configurations.
*   `auth`: Access control and token validation.
*   `repo`: Repository ingestion, indexing status, and SSE streams.
*   `wiki`: CRUD operations for the wiki cache, local repository scanning, and task-based wiki generation [api/routers/wiki.py:36]().
*   `chat`: WebSocket and HTTP streaming for RAG-based chat.
*   `codemap`: Specialized code analysis and citation grounding.

**FastAPI Router Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction BT
        Client["FrontendClient"]
    end

    subgraph "CodeEntitySpace"
        direction BT
        MainPy["api/main.py:app"]
        Middleware["api/main.py:CORSMiddleware"]
        SysRouter["api/routers/system.py:router"]
        AuthRouter["api/routers/auth.py:router"]
        RepoRouter["api/routers/repo.py:router"]
        WikiRouter["api/routers/wiki.py:router"]
        ChatRouter["api/routers/chat.py:router"]
        CodeMapRouter["api/routers/codemap.py:router"]
    end

    Client -->|HTTP/WS| MainPy
    MainPy --> Middleware
    Middleware --> SysRouter
    Middleware --> AuthRouter
    Middleware --> RepoRouter
    Middleware --> WikiRouter
    Middleware --> ChatRouter
    Middleware --> CodeMapRouter
```
Sources: [api/main.py:18-72](), [api/routers/wiki.py:36]()

## Core REST & WebSocket Endpoints

### System & Health
*   `GET /health`: A probe returning status checks used by Docker health checks and `docker-compose.yml` [docker-compose.yml:24-29]().
*   `GET /models/config`: Dynamically builds the available LLM landscape by reading from model configurations.

Sources: [docker-compose.yml:24-29]()

### Repository Lifecycle & SSE
The `repo` router manages the state of repository indexing.
*   `POST /repo/prepare`: An EventSource (SSE) endpoint that triggers the RAG ingestion pipeline using `RepoPrepareRequest` [api/schemas/repo.py:7-9]().
*   `GET /repo/index/status`: A probe to check if a repository has already been indexed, preventing redundant processing.

Sources: [api/schemas/repo.py:7-9]()

### Wiki Cache & Persistence
The `wiki` router handles the persistence of generated content to local storage.
*   **Wiki Cache CRUD**: `GET /api/wiki_cache` [api/routers/wiki.py:155-178]() and `DELETE /api/wiki_cache` [api/routers/wiki.py:180-193]() allow management of persisted states. The read operation validates the requested language against supported languages in configuration [api/routers/wiki.py:163-166]().
*   **Local Scanner**: `GET /local_repo/structure` scans the local filesystem for projects, explicitly excluding directories like `node_modules`, `.venv`, and `__pycache__` while attempting to read `README.md` files [api/routers/wiki.py:97-152]().
*   **Export**: `POST /export/wiki` packages generated pages into Markdown or JSON for download [api/routers/wiki.py:53-94](). It uses safe attachment headers via RFC 6266 encoding [api/routers/wiki.py:39-50]() and `datetime.now()` to timestamp the exported file [api/routers/wiki.py:70]().

Sources: [api/routers/wiki.py:39-193]()

### Task-Based Wiki Generation
DeepWiki-Open uses an asynchronous task system for wiki generation to handle long-running LLM operations.
*   `POST /wiki/tasks`: Submits a `WikiTaskRequest` which is managed by the `TaskRegistry` [api/schemas/repo.py:11-21]().
*   `GET /wiki/tasks/{task_id}`: Returns the current status of a task using the `WikiTaskStatus` schema [api/schemas/wiki.py:123-124]().
*   `GET /wiki/tasks/{task_id}/stream`: An SSE endpoint that streams real-time updates from the `WikiTask` lifecycle.

**Wiki Generation Task Flow**
```mermaid
sequenceDiagram
    participant FE as "Frontend_Next.js"
    participant R as "api/routers/wiki.py"
    participant Reg as "TaskRegistry"
    participant T as "WikiTask"

    FE->>R: "POST /wiki/tasks"
    R->>Reg: "submit(WikiTask)"
    Reg->>T: "asyncio.create_task(_run)"
    Reg-->>R: "WikiTaskSubmitResult"
    R-->>FE: "JSON {task_id, status}"

    FE->>R: "GET /wiki/tasks/{id}/stream (SSE)"
    loop Task Execution
        T->>Reg: "Update status/pages_done"
        R-->>FE: "SSE: data: {status, pages_done, ...}"
    end
```
Sources: [api/schemas/repo.py:11-21](), [api/schemas/wiki.py:123-124](), [api/routers/wiki.py:1-193]()

## Data Flow: Code Entity Mapping
This diagram maps the functional requirements of repository preparation to internal service calls, bridging natural language client operations directly to specific code functions and classes.

**Repository Ingestion Code Flow**
```mermaid
sequenceDiagram
    participant NLClient as "ClientSpace:FrontendClient"
    participant CodeRepoRouter as "api/routers/repo.py:router"
    participant CodePipeline as "api/rag/pipeline.py:read_all_documents"
    participant CodeRepoClass as "api/repository.py:Repo"

    NLClient->>CodeRepoRouter: "POST /repo/prepare (SSE)"
    CodeRepoRouter->>CodeRepoClass: "Repo(repo_url, type)"
    CodeRepoRouter->>CodePipeline: "read_all_documents(path)"
    loop IngestionLoop
        CodePipeline->>CodeRepoRouter: "Yield Progress Event"
        CodeRepoRouter-->>NLClient: "SSE: data: {...}"
    end
    CodePipeline-->>CodeRepoRouter: "Index Complete"
    CodeRepoRouter-->>NLClient: "SSE: event: completed"
```
Sources: [api/schemas/base.py:1-44]()

## Schema & Data Models

The API utilizes Pydantic models for request validation and response serialization.
*   **Wiki Task Models**: `WikiTaskRequest` defines the input for generation, while `WikiTaskStatus` tracks progress [api/schemas/repo.py:11-21](), [api/schemas/wiki.py:123-124]().
*   **Export Models**: `WikiExportRequest` handles the repository URL and desired format (Markdown/JSON) [api/schemas/wiki.py:71-81]().
*   **Base Validation**: `RepoRequestBase` parses directory and file exclusion lists using path unquoting and newline splitting [api/schemas/base.py:9-44]().

Sources: [api/schemas/base.py:9-44](), [api/schemas/repo.py:11-21](), [api/schemas/wiki.py:71-124]()

## Key Classes & Implementation Details

| Class / Function | File | Description |
| :--- | :--- | :--- |
| `app` | [api/main.py:50-54]() | The main FastAPI application instance. |
| `WikiTask` | [api/services/wiki/__init__.py:12]() | In-memory runtime state for one repo's generation task. |
| `registry` | [api/services/wiki/__init__.py:13]() | Singleton managing concurrent wiki generation tasks and TTL-based cleanup. |
| `read_wiki` | [api/routers/wiki.py:155-178]() | Endpoint for retrieving cached wiki data. |
| `post_export_wiki` | [api/routers/wiki.py:53-94]() | Endpoint for exporting wiki as Markdown or JSON. |
| `get_local_repo_structure` | [api/routers/wiki.py:97-152]() | Logic for scanning local filesystem repositories. |
| `post_process_wiki_content` | [api/services/wiki/content.py:84-151]() | Citation and link post-processing for LLM-generated wiki markdown. |

Sources: [api/main.py:50-54](), [api/routers/wiki.py:53-178](), [api/services/wiki/content.py:84-151](), [api/services/wiki/__init__.py:12-16]()

---

# Page: Chat, Research & Streaming Services

# Chat, Research & Streaming Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/chat/__init__.py](api/chat/__init__.py)
- [api/chat/_prompts.py](api/chat/_prompts.py)
- [api/chat/_stream.py](api/chat/_stream.py)
- [api/clients/__init__.py](api/clients/__init__.py)
- [api/prompts.py](api/prompts.py)
- [api/rag/rag.py](api/rag/rag.py)
- [api/schemas/chat.py](api/schemas/chat.py)
- [api/services/deep_research.py](api/services/deep_research.py)
- [api/services/research.py](api/services/research.py)
- [src/utils/websocketClient.ts](src/utils/websocketClient.ts)
- [tests/api/test_api.py](tests/api/test_api.py)
- [tests/backend/services/test_deep_research.py](tests/backend/services/test_deep_research.py)
- [tests/backend/services/test_research_chat.py](tests/backend/services/test_research_chat.py)
- [tests/unit/test_chat.py](tests/unit/test_chat.py)

</details>



The purpose of this page is to document the chat, research, and streaming architecture of DeepWiki-Open, implemented across `api/routers/chat.py`, `api/services/research.py`, `api/services/deep_research.py`, and `api/chat/`. It covers the request schema, the bidirectional WebSocket endpoint (`/ws/chat`), RAG context assembly, prompt construction, the `ChatStreamer` registry, and the deep research loop.

## Request Schema and Execution Flow

Both the HTTP streaming endpoint and the bidirectional WebSocket interface (`/ws/chat`) rely on the `ChatCompletionRequest` Pydantic model (`api/schemas/chat.py`) and inherit base configuration attributes from `RepoRequestBase` (`api/schemas/base.py`).

### ChatCompletionRequest Schema

| Field | Type | Description |
| :--- | :--- | :--- |
| `repo_url` | `str` | The URL or local path of the repository to query [api/schemas/base.py:11-11](). |
| `messages` | `list[ChatMessage]` | A list of messages containing `role` (`'user'` or `'assistant'`), `content`, and `mode` (`'normal'` or `'deep_research'`) [api/schemas/chat.py:9-13](). |
| `research_iteration` | `int` | Current iteration count (1-based) for deep research mode [api/schemas/chat.py:21-25](). |
| `provider` | `str` | LLM provider identifier (e.g., `openai`, `ollama`, `openrouter`) [api/schemas/base.py:12-12](). |
| `model` | `str \| None` | Specific model name override [api/schemas/base.py:13-13](). |
| `excluded_dirs` / `excluded_files` | `str \| None` | File filtering patterns [api/schemas/base.py:16-17](). |

Sources: [api/schemas/chat.py:9-25](), [api/schemas/base.py:5-20](), [src/utils/websocketClient.ts:43-54]()

### Execution Flow in `research_chat`
The primary orchestration function for chat requests is `research_chat` located in `api/services/research.py`:
1. **Token Validation**: The system evaluates the token count of the final user message via `count_tokens` against `MAX_INPUT_TOKENS` (7500) [api/services/research.py:27-27](), [api/services/research.py:86-95]().
2. **Repository & Index Preparation**: `prepare_repo_index` instantiates the `RAG` manager and invokes `aprepare_retriever` to ensure the repository is indexed [api/services/research.py:37-79]().
3. **Conversation History Reconstruction**: Past dialog turns from `request.messages` are populated into conversation history [api/services/research.py:129-139]().
4. **Context Retrieval & Grouping**: Retrieved documents from `rag.acall()` are grouped by `file_path` and annotated with line ranges [api/services/research.py:165-184]().

Sources: [api/services/research.py:27-184](), [api/repository.py:1-20]()

## RAG Context Assembly & Prompt Construction

The prompt assembly logic resides within `api/chat/_prompts.py` and `api/prompts.py`, while multi-turn topic isolation is managed by `api/services/deep_research.py`.

### Prompt Construction via `prompt_builder`
The `prompt_builder` function (`api/chat/_prompts.py`) formats inputs into a structured string:
- `/no_think`: Prepended to suppress internal chain-of-thought tokens on reasoning models [api/chat/_prompts.py:13-13]().
- `<conversation_history>`: Past conversational turns [api/chat/_prompts.py:14-17]().
- `<START_OF_CONTEXT>`: RAG retrieved snippets [api/chat/_prompts.py:20-21]().
- `<query>`: The active user query [api/chat/_prompts.py:31-31]().

Sources: [api/chat/_prompts.py:6-31]()

### Deep Research Prompts & Loop Logic
When `ChatMessage.mode == "deep_research"`, iterative prompts drive multi-turn refinement:
- `DEEP_RESEARCH_FIRST_ITERATION_PROMPT`: Establishes the research plan and objective [api/prompts.py:60-88]().
- `DEEP_RESEARCH_INTERMEDIATE_ITERATION_PROMPT`: Directs the model to explore new gaps in iteration `{research_iteration}` [api/prompts.py:122-140]().
- `DEEP_RESEARCH_FINAL_ITERATION_PROMPT`: Synthesizes prior history into a definitive conclusion [api/prompts.py:90-120]().

Continuations containing phrases like `"Continue the research"` automatically extract and re-target the original user topic via `latest_research_topic()` and `is_continue_research_prompt()` [api/services/deep_research.py:7-28](), [api/services/research.py:147-152]().

Sources: [api/prompts.py:60-140](), [api/services/deep_research.py:7-28](), [api/services/research.py:122-152]()

## Multi-Provider Streaming & ChatStreamer Registry

LLM providers are unified via the `ChatStreamer` abstract base class and its registry (`api/chat/_stream.py`).

### ChatStreamer Registry & Subclasses
`ChatStreamer` registers provider implementations subclassing it via `__init_subclass__` [api/chat/_stream.py:29-38](). `ChatStreamer.create()` resolves the provider string to instantiate the correct streamer [api/chat/_stream.py:40-48]().

| Streamer Class | Provider Key | Underlying Client / Details |
| :--- | :--- | :--- |
| `OllamaChatStreamer` | `"ollama"` | Uses `OllamaClient`, strips `<think>` tokens [api/chat/_stream.py:57-97](). |
| `OpenRouterChatStreamer` | `"openrouter"` | Uses `OpenRouterClient` [api/chat/_stream.py:100-134](). |
| `OpenAIChatStreamer` | `"openai"` | Extends `_OpenAICompatStreamer` with `OpenAIClient` [api/chat/_stream.py:176-193](). |
| `AzureChatStreamer` | `"azure"` | Uses `AzureAIClient` [api/chat/_stream.py:195-207](). |
| `LiteLLMChatStreamer` | `"litellm"` | Uses `LiteLLMClient` [api/chat/_stream.py:209-221](). |
| `DashScopeChatStreamer` | `"dashscope"` | Uses `DashscopeClient` [api/chat/_stream.py:238-245](). |
| `BedrockChatStreamer` | `"bedrock"` | Uses `BedrockClient` [api/chat/_stream.py:248-255](). |
| `GoogleGenerativeChatStreamer` | `"google"` | Uses `GoogleGenAIClient` [api/chat/_stream.py:258-265](). |
| `AnthropicChatStreamer` | `"anthropic"` | Uses `AnthropicBedrockClient` [api/chat/_stream.py:224-235](). |

Sources: [api/chat/_stream.py:29-265](), [api/clients/__init__.py:1-30]()

## WebSocket Integration & Data Flow

```mermaid
sequenceDiagram
    participant FE as "createChatWebSocket"
    participant WS as "WebSocketRouter"
    participant RES as "research_chat"
    participant RAG as "RAG"
    participant CS as "ChatStreamer"

    FE->>WS: "ws.send(JSON.stringify(ChatCompletionRequest))"
    WS->>RES: "research_chat(request)"
    RES->>RAG: "acall(query, language)"
    RAG-->>RES: "List[Document]"
    RES->>CS: "ChatStreamer.create(provider, model)"
    RES->>CS: "respond_stream(prompt)"
    loop "Streaming Response"
        CS-->>RES: "chunk"
        RES-->>WS: "yield chunk"
        WS-->>FE: "ws.onmessage(event.data)"
    end
```
Sources: [api/services/research.py:82-184](), [api/chat/_stream.py:29-54](), [src/utils/websocketClient.ts:64-96]()

## Token-Limit Fallback & System Entity Mapping

### Token Limit Handling
1. `count_tokens` assesses message size against `MAX_INPUT_TOKENS` [api/services/research.py:86-95]().
2. If exceeded, `input_too_large` triggers simplified prompt assembly via `prompt_builder(..., simplify=True)` [api/chat/_prompts.py:28-29]().
3. `is_token_limit_error` scans provider exceptions for context-length violations [api/chat/__init__.py:1-10]().

Sources: [api/services/research.py:86-95](), [api/chat/_prompts.py:28-29]()

### System Entity Mapping (Natural Language to Code Space)

```mermaid
graph TD
    UserQuery["UserQuery_or_DeepResearchTopic"] --> CCR["ChatCompletionRequest_api/schemas/chat.py"]
    RepoDocs["RepositoryCodeFiles"] --> RepoObj["Repo_api/repository.py"]
    CCR --> RES["research_chat_api/services/research.py"]
    RES --> RepoObj
    RES --> RAG["RAG_api/rag/rag.py"]
    RAG --> PB["prompt_builder_api/chat/_prompts.py"]
    RES --> PB
    PB --> CSR["ChatStreamer_api/chat/_stream.py"]
```
Sources: [api/services/research.py:82-184](), [api/chat/_prompts.py:6-31](), [api/chat/_stream.py:29-48](), [api/repository.py:1-20]()

---

# Page: Codemap Service

# Codemap Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/schemas/__init__.py](api/schemas/__init__.py)
- [api/schemas/base.py](api/schemas/base.py)
- [api/schemas/repo.py](api/schemas/repo.py)
- [api/schemas/wiki.py](api/schemas/wiki.py)
- [api/services/codemap.py](api/services/codemap.py)
- [api/services/wiki/__init__.py](api/services/wiki/__init__.py)
- [api/services/wiki/content.py](api/services/wiki/content.py)

</details>



The Codemap Service is a specialized subsystem designed to provide structured, code-grounded explanations of a repository. Unlike standard chat or Deep Research, the Codemap mode generates a multi-phase response consisting of a high-level skeleton, detailed enriched sections, and interactive citations that map directly to source code snippets [api/services/codemap.py:1-11]().

Sources: [api/services/codemap.py:1-11]()

## System Architecture

The service follows a two-phase LLM pipeline orchestrated within `api/services/codemap.py` [api/services/codemap.py:1-11]():
1. **Skeleton Generation**: The LLM analyzes the repository context (provided via RAG) to create an initial structural outline of the answer, including sections, steps, and raw citations [api/services/codemap.py:3-6]().
2. **Enrichment & Grounding**: The service iterates through the skeleton, enriching each section with per-section prose guides and mermaid diagrams while grounding statements in actual code citations via snippet location logic [api/services/codemap.py:7-10]().

Sources: [api/services/codemap.py:1-11]()

### Data Flow Diagram

Title: "Codemap Request Flow (NL to Code Entity)"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Ask.tsx"] -- "CodemapRequest(WS)" --> B["ws_codemap"]
    end

    subgraph BackendOrchestration["Backend Orchestration Layer"]
        B -- "Calls" --> C["_collect_stream"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C -- "Phase 1: Skeleton" --> D["CODEMAP_SKELETON_PROMPT"]
        D -- "Produces" --> E["_generate_json"]
        E -- "Phase 2: Enrichment" --> F["CODEMAP_ENRICH_PROMPT"]
        F -- "Calls" --> G["_ground_citations"]
        G -- "Uses" --> H["_locate_snippet"]
        H -- "Reads" --> I["read_repo_file"]
    end

    subgraph StreamingResponse["Streaming Layer"]
        C -- "NDJSONEvents" --> A
    end
```
Sources: [api/services/codemap.py:1-27](), [src/components/Ask.tsx:35-41]()

## API Implementation

The service is integrated into the FastAPI application via the `codemap` router. It supports long-running, multi-phase generation with real-time UI updates using NDJSON (Newline Delimited JSON) [api/services/codemap.py:30-32]().

### Endpoints
* **WebSocket `/ws/codemap`**: The primary entry point. It receives a `CodemapRequest` and streams `CodeMap` and phase events to the client interface [api/services/codemap.py:1-11]().
* **HTTP `/codemap/stream`**: A fallback streaming endpoint using `StreamingResponse` for environments where WebSockets are restricted [api/services/codemap.py:9-11]().
* **HTTP `/codemap/file`**: A dedicated reader that uses `read_repo_file` to fetch specific file content referenced in citations, allowing the frontend `CodeViewer` to display source code [api/services/codemap.py:152-162]().

### Schema Definitions
The codemap subsystem relies on Pydantic schemas defined in the backend schemas package to structure the generated objects [api/schemas/__init__.py:3-9]().

| Class | Description |
| :--- | :--- |
| `CodeMapCitation` | Links a text snippet to a `file_path` and specific `line_start`/`line_end` [api/schemas/__init__.py:5-9](). |
| `CodeMapStep` | A single actionable step or explanation within a section, containing an optional citation [api/schemas/__init__.py:5-9](). |
| `CodeMapSection` | A logical grouping of steps, representing a module or feature, with optional Mermaid diagrams [api/schemas/__init__.py:5-9](). |
| `CodeMap` | The top-level container for the entire generated explanation [api/schemas/__init__.py:5-9](). |

Sources: [api/schemas/__init__.py:3-9](), [api/services/codemap.py:24-24]()

## Grounding & Citation Logic

The core value of the Codemap service is its ability to "ground" LLM assertions in the codebase. Because LLM-provided line numbers are often unreliable, the service recovers the true location by searching the real file [api/services/codemap.py:164-169]().

### Citation Grounding Process
1. **`_ground_citations`**: Iterates through all sections and steps in a `CodeMap` object. For each citation, it reads the target file from the repository [api/services/codemap.py:152-187]().
2. **`_locate_snippet`**: Performs a search for the `snippet` within the `text`. It first tries an exact match to find the 1-based line range [api/services/codemap.py:170-176](). If that fails, it anchors on the first non-blank line of the snippet as a fallback [api/services/codemap.py:177-184]().
3. **`read_repo_file`**: Safely accesses the file system within the repository's `save_path`, guarding against path traversal by comparing common paths [api/services/codemap.py:152-162]().

Sources: [api/services/codemap.py:152-187]()

### Citation Grounding Sequence

Title: "Citation Grounding Logic"
```mermaid
sequenceDiagram
    participant S as "generate_codemap"
    participant G as "_ground_citations"
    participant L as "_locate_snippet"
    participant R as "read_repo_file"

    S->>G: "Process CodeMap Model"
    loop "For each CodeMapStep.citation"
        G->>R: "Fetch file content"
        alt "File Read Success"
            G->>L: "Find line numbers for snippet"
            L-->>G: "Return (start, end)"
            G->>G: "Update CodeMapCitation lines"
        else "File Not Found"
            G->>G: "Set citation lines to None"
        end
    end
    G-->>S: "Return Grounded CodeMap"
```
Sources: [api/services/codemap.py:152-187]()

## LLM Pipeline Utilities

To ensure reliable structured output from various LLM providers, `api/services/codemap.py` includes several robust parsing and recovery functions [api/services/codemap.py:47-150]():

* **`_generate_json`**: Collects a completion and attempts to parse JSON, with a retry mechanism (default 3 attempts) that uses a fresh `ChatStreamer` per attempt to handle non-deterministic glitches [api/services/codemap.py:47-67]().
* **`_extract_json`**: Best-effort extraction that handles Markdown code fences (` ```json `) and scans for the first balanced top-level object to ignore leading/trailing prose [api/services/codemap.py:78-127]().
* **`_repair_json`**: A regex-based utility to fix common LLM JSON errors, such as trailing commas in lists or objects and stray spaces before keys [api/services/codemap.py:70-75]().
* **`_format_context`**: Groups RAG-retrieved document chunks by file and annotates them with line range metadata (e.g., `[lines 10-20]`) for the LLM [api/services/codemap.py:129-150]().

Sources: [api/services/codemap.py:47-150]()

## Frontend Integration

The `Ask` component in `src/components/Ask.tsx` drives the service when the chat mode is set to `codemap` [src/components/Ask.tsx:35-41]().

* **Phase Tracking**: The UI tracks three phases: `analyzing`, `initial_codemap`, and `diagrams` [src/components/Ask.tsx:23-32]().
* **WebSocket Client**: The `createCodemapWebSocket` utility handles the connection, buffering, and NDJSON parsing of events [src/components/Ask.tsx:16-21]().
* **Code Navigation**: When a user clicks a citation in the `CodeMap` component, the `onOpenCodeViewer` callback is triggered, passing a `CodeTarget` (file and line range) to the `CodeViewer` side-panel [src/components/Ask.tsx:101-104]().
* **Event Handling**: The frontend handles structured event objects which can be of type `phase`, `codemap`, `error`, or `done` [src/components/Ask.tsx:16-21]().

Sources: [src/components/Ask.tsx:16-41](), [src/components/Ask.tsx:101-104](), [api/services/codemap.py:9-11]()

---

# Page: Wiki Generation Service

# Wiki Generation Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/rag/pipeline.py](api/rag/pipeline.py)
- [api/schemas/__init__.py](api/schemas/__init__.py)
- [api/schemas/base.py](api/schemas/base.py)
- [api/schemas/repo.py](api/schemas/repo.py)
- [api/schemas/wiki.py](api/schemas/wiki.py)
- [api/services/wiki/__init__.py](api/services/wiki/__init__.py)
- [api/services/wiki/content.py](api/services/wiki/content.py)
- [api/services/wiki/io.py](api/services/wiki/io.py)
- [api/services/wiki/prompts.py](api/services/wiki/prompts.py)
- [api/services/wiki/structure.py](api/services/wiki/structure.py)
- [api/services/wiki/tasks.py](api/services/wiki/tasks.py)
- [tests/backend/services/test_wiki_structure.py](tests/backend/services/test_wiki_structure.py)

</details>



The Wiki Generation Service is a task-based subsystem responsible for the automated creation of technical documentation from source code repositories. It manages the full lifecycle of wiki production: from repository indexing and structural analysis to concurrent page generation, post-processing, and persistent caching [api/services/wiki/tasks.py:1-211](), [api/services/wiki/structure.py:1-187](), [api/services/wiki/content.py:1-151](), [api/services/wiki/io.py:1-144]().

---

## Architecture & Lifecycle Overview

The service is built around a central `TaskRegistry` class that manages asynchronous `WikiTask` instances [api/services/wiki/tasks.py:140-209](). This design allows for long-running generation processes that persist beyond the lifetime of a single HTTP request, providing progress updates via Server-Sent Events (SSE).

### Component Interaction Diagram

This diagram bridges the natural language workflow space to code entity space by mapping generation lifecycle stages to specific functions and classes in the codebase (e.g., `TaskRegistry`, `WikiTask`, `parse_wiki_structure`, `save_wiki_cache`).

**Wiki Generation Flow**
```mermaid
sequenceDiagram
    participant Client as "Client (Next.js frontend)"
    participant apiRouter as "api/routers/wiki.py"
    participant regClass as "TaskRegistry (api/services/wiki/tasks.py)"
    participant taskModel as "WikiTask (api/services/wiki/tasks.py)"
    participant ragService as "api/services/research.py"
    participant ioService as "api/services/wiki/io.py"

    Client->>apiRouter: "POST /wiki/tasks"
    apiRouter->>regClass: "submit(task)"
    regClass-->>apiRouter: "WikiTaskSubmitResult"
    apiRouter-->>Client: "202 Accepted (task_id)"
    
    Note over regClass, taskModel: "Background Execution via asyncio.create_task"
    regClass->>taskModel: "_run(task, generate_repo_wiki)"
    taskModel->>ragService: "prepare_repo_index(repo)"
    taskModel->>taskModel: "parse_wiki_structure(...) via structure.py"
    
    loop "For each page in WikiStructureModel"
        taskModel->>ragService: "research_chat(...)"
        taskModel->>taskModel: "generate_page(...) via prompts.py"
        taskModel->>Client: "SSE progress event"
    end

    taskModel->>ioService: "save_wiki_cache(...)"
    ioService->>Client: "SSE done event"
```
Sources: [api/services/wiki/tasks.py:140-209](), [api/services/wiki/io.py:52-72]()

---

## Core Task Management & Concurrency

### WikiTask Class
The `WikiTask` class encapsulates the runtime state of a single repository's generation process [api/services/wiki/tasks.py:73-86](). It tracks progress through various `TaskStatus` stages: `PENDING`, `INDEXING`, `DETERMINING_STRUCTURE`, `GENERATING`, `COMPLETED`, or `FAILED` [api/services/wiki/tasks.py:79](), [api/schemas/repo.py:23-29]().

Key attributes include:
- `pages_done`: Number of pages successfully generated [api/services/wiki/tasks.py:80]().
- `wiki_structure`: The parsed hierarchy of pages and sections (`WikiStructureModel`) [api/services/wiki/tasks.py:82]().
- `current_page_ids`: A list of IDs currently being processed in parallel [api/services/wiki/tasks.py:81]().
- `pages_total`: A computed property returning the length of pages in the structure [api/services/wiki/tasks.py:88-93]().

Sources: [api/services/wiki/tasks.py:73-122](), [api/schemas/repo.py:23-32]()

### TaskRegistry & Concurrency Limits
The `TaskRegistry` class manages the pool of active tasks using an `asyncio.Semaphore` to limit global concurrency [api/services/wiki/tasks.py:140-148]().

- **Concurrency Control**: Global configuration variables govern task and page concurrency [api/services/wiki/tasks.py:62-71]():
  - `MAX_CONCURRENT_WIKI_TASKS`: Defaults to half of available CPU cores (minimum 1) [api/services/wiki/tasks.py:62-64]().
  - `WIKI_PAGE_CONCURRENCY`: Controls parallel page generation within a single task [api/services/wiki/tasks.py:66]().
  - `WIKI_PAGE_RETRIES`: Number of retries per page for transient errors [api/services/wiki/tasks.py:68]().
  - `WIKI_TASK_TTL_SECONDS`: Time-to-live for terminal tasks in the registry (default: 300s) [api/services/wiki/tasks.py:70-71]().
- **Submission Logic**: `submit()` checks for existing active tasks or existing cache before spawning a new `asyncio.Task` [api/services/wiki/tasks.py:161-190]().
- **Task Lifecycle**: Terminal tasks linger in the registry until purged via `_schedule_remove` [api/services/wiki/tasks.py:200-207]().

Sources: [api/services/wiki/tasks.py:52-209](), [api/schemas/repo.py:23-32]()

---

## Structure Determination

Before generating individual pages, the service determines the structure of the wiki by analyzing the repository's file tree and README [api/services/wiki/structure.py:20-48]().

1. **File Tree Extraction**: `read_repo_file_tree` walks the repository using `iterate_files` (from `api.config`) to collect paths and primary README content [api/services/wiki/structure.py:20-48]().
2. **Branch Detection**: `detect_default_branch` inspects the local git reference to find the active branch [api/services/wiki/structure.py:54-65]().
3. **Parsing & Robustness**: `parse_wiki_structure` handles the LLM response [api/services/wiki/structure.py:182-187](). It cleans markdown fences, handles bare ampersands, and falls back to regex-based extraction (`_pages_via_regex`, `_sections_via_regex`) if strict XML parsing fails due to truncation or malformations [api/services/wiki/structure.py:88-117](), [api/services/wiki/structure.py:151-179](), [tests/backend/services/test_wiki_structure.py:149-165]().

Sources: [api/services/wiki/structure.py:1-187](), [tests/backend/services/test_wiki_structure.py:1-169]()

### Structure Data Model

This class diagram maps the Pydantic data models used during structure parsing (`WikiStructureModel`, `WikiPage`, `WikiSection`) to their underlying code structures.

**Structure Models**
```mermaid
classDiagram
    class WikiStructureModel {
        +str id
        +str title
        +str description
        +List~WikiPage~ pages
        +List~WikiSection~ sections
        +List~str~ rootSections
    }
    class WikiPage {
        +str id
        +str title
        +str content
        +List~str~ filePaths
        +str importance
        +List~str~ relatedPages
    }
    class WikiSection {
        +str id
        +str title
        +List~str~ pages
        +List~str~ subsections
    }
    WikiStructureModel "1" --* "many" WikiPage : "pages"
    WikiStructureModel "1" --* "many" WikiSection : "sections"
```
Sources: [api/schemas/wiki.py:8-43](), [api/services/wiki/structure.py:1-187](), [tests/backend/services/test_wiki_structure.py:1-169]()

---

## Content Generation & Post-Processing

Page generation uses persona-based prompts built by `build_page_prompt` [api/services/wiki/prompts.py:25-110]().

### Citation & Link Normalization
The LLM often produces empty citation links or relative paths. The `post_process_wiki_content` function normalizes the `<details>` block and resolves citations against known file paths [api/services/wiki/content.py:84-151]().

- **RepoUrlContext**: Stores the repository type (`local`, `github`, `gitlab`, `bitbucket`), the base URL, and `default_branch` [api/services/wiki/content.py:14-22]().
- **URL Resolution**: `generate_file_url` builds host-specific blob or source URLs [api/services/wiki/content.py:23-37]().
- **Line Anchors**: `_line_anchor` appends platform-specific line fragments (e.g., `#L10-L20` for GitHub) [api/services/wiki/content.py:44-54]().
- **Regex Post-Processing**: `_DETAILS_RE`, `_GENERIC_RE`, and `_PREFIXED_RE` clean up citations and handle `[Sources: barename:line]()` lookups [api/services/wiki/content.py:69-81](), [api/services/wiki/content.py:130-147]().

Sources: [api/services/wiki/content.py:1-151](), [api/services/wiki/prompts.py:25-110]()

---

## Persistence, Caching & Export

The service uses a file-based JSON cache located in the `wikicache` directory [api/services/wiki/io.py:21-23]().

### Cache Operations
- **File Naming**: Caching uses `get_wiki_cache_path` following the convention `deepwiki_cache_{repo_type}_{owner}_{repo}_{language}.json` [api/services/wiki/io.py:26-29]().
- **Async IO**: `read_wiki_cache` and `save_wiki_cache` use asynchronous file loading/saving helpers (`aload` / `asave`) [api/services/wiki/io.py:38-72]().
- **Cache Data Schema**: `WikiCacheData` encapsulates the `WikiStructureModel`, `generated_pages`, and metadata [api/schemas/wiki.py:45-56]().
- **Listing & Projects**: `list_wiki_cache` and `list_processed_projects` scan the directory and return task summaries ordered by modification time [api/services/wiki/io.py:92-143]().

Sources: [api/services/wiki/io.py:1-144](), [api/schemas/wiki.py:45-56]()

### Exporting
The `export_wiki` utility (and internal helpers `_generate_json_export` and `_generate_markdown_export`) supports serializing the generated wiki into Markdown or JSON formats for download [api/services/wiki/io.py:146-210]().

Sources: [api/services/wiki/io.py:146-235](), [api/schemas/wiki.py:71-81]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [api/config.py](api/config.py)
- [api/config/embedder.json.bak](api/config/embedder.json.bak)
- [api/config/embedder.ollama.json.bak](api/config/embedder.ollama.json.bak)
- [api/config/embedder.openai_compatible.json.bak](api/config/embedder.openai_compatible.json.bak)
- [api/config/generator.json](api/config/generator.json)
- [api/config/repo.json](api/config/repo.json)
- [pytest.ini](pytest.ini)
- [tests/test_config.py](tests/test_config.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

The Configuration System in DeepWiki-Open manages the registration of LLM providers, embedding models, repository filtering rules, and runtime authentication parameters. It is implemented via `api/config.py` and JSON configuration files stored under `api/config/` (`generator.json`, `embedder.json`, and `repo.json`) [api/config.py:1-192](), [api/config/generator.json:1-198](), [api/config/repo.json:1-173](). This subsystem provides environment variable placeholder resolution, dynamic class binding via `CLIENT_CLASSES`, and factory methods for downstream retrieval-augmented generation (RAG) and wiki generation services [api/config.py:71-192]().

Sources: [api/config.py:1-192](), [api/config/generator.json:1-198](), [api/config/repo.json:1-173]()

---

## Core Configuration Architecture

The central configuration hub is `api/config.py`, which initializes environment variables, handles file path resolution, and executes placeholder injections [api/config.py:28-154]().

### Configuration Loading Flow
1. **Environment Extraction**: System settings and API keys such as `OPENAI_API_KEY`, `DEEPWIKI_AUTH_MODE`, and `DEEPWIKI_EMBEDDER_TYPE` are read directly from `os.environ` [api/config.py:28-65]().
2. **Directory Resolution**: The system checks `DEEPWIKI_CONFIG_DIR` via `load_json_config()`. If unset, it falls back to the package-local `api/config/` directory [api/config.py:67-69](), [api/config.py:132-139]().
3. **Placeholder Injection**: `replace_env_placeholders()` recursively parses configuration dictionaries, lists, and strings, substituting `${ENV_VAR}` expressions with actual environment variable values [api/config.py:98-128]().
4. **Client Mapping**: Provider entries are decorated with concrete Python client classes fetched from the `CLIENT_CLASSES` registry or `_DEFAULT_PROVIDER_MAP` [api/config.py:71-95](), [api/config.py:161-174]().

### Loading and Code Entity Mapping
The following diagram bridges natural language configuration inputs to concrete Python functions and data structures within `api/config.py`.

Title: "ConfigSystemLoadingAndInjection"
```mermaid
graph TD
    subgraph "NaturalLanguageAndFiles"
        JSONFiles[""generator.json / embedder.json / repo.json""]
        EnvVars[""os.environ / DEEPWIKI_EMBEDDER_TYPE""]
    end

    subgraph "CodeEntitySpace"
        LoadFunc[""load_json_config(filename)""]
        ReplaceFunc[""replace_env_placeholders(config)""]
        RegistryMap[""CLIENT_CLASSES Dict & _DEFAULT_PROVIDER_MAP""]
        GenLoader[""load_generator_config()""]
        EmbLoader[""load_embedder_config()""]
        EmbedderFactory[""get_embedder(embedder_type)""]
    end

    JSONFiles -->|"Read File Path"| LoadFunc
    LoadFunc -->|"Raw Dict"| ReplaceFunc
    EnvVars -.->|"Inject ${VAR}"| ReplaceFunc
    ReplaceFunc -->|"Parsed Config"| GenLoader
    ReplaceFunc -->|"Parsed Config"| EmbLoader
    RegistryMap -.->|"Map client_class"| GenLoader
    RegistryMap -.->|"Map client_class"| EmbLoader
    GenLoader -->|"Model Configs"| ModelConfigResolver[""get_model_config(provider_id, model_name)""]
    EmbLoader -->|"Embedder Configs"| EmbedderFactory
```
Sources: [api/config.py:65-192](), [api/config/generator.json:1-198](), [api/config/repo.json:1-173]()

---

## Provider & Model Registration

DeepWiki-Open decouples SDK instantiation from core orchestration using a string-to-class registration map.

### The CLIENT_CLASSES Registry
The `CLIENT_CLASSES` dictionary maps configuration keys to implementation classes defined across client modules [api/config.py:71-82]():

| String Identifier | Python Class | Source Reference |
| :--- | :--- | :--- |
| `GoogleGenAIClient` | `GoogleGenAIClient` | [api/config.py:72]() |
| `GoogleEmbedderClient` | `GoogleEmbedderClient` | [api/config.py:73]() |
| `OpenAIClient` | `OpenAIClient` | [api/config.py:74]() |
| `LiteLLMClient` | `LiteLLMClient` | [api/config.py:75]() |
| `OpenRouterClient` | `OpenRouterClient` | [api/config.py:76]() |
| `OllamaClient` | `OllamaClient` | [api/config.py:77]() |
| `BedrockClient` | `BedrockClient` | [api/config.py:78]() |
| `AzureAIClient` | `AzureAIClient` | [api/config.py:79]() |
| `DashscopeClient` | `DashscopeClient` | [api/config.py:80]() |
| `AnthropicBedrockClient` | `AnthropicBedrockClient` | [api/config.py:81]() |

Sources: [api/config.py:7-18](), [api/config.py:71-82]()

### Generator Configuration (`generator.json`)
The `api/config/generator.json` file declares available LLM providers (e.g., `dashscope`, `google`, `openai`, `openrouter`, `ollama`, `bedrock`, `azure`), default models, and inference parameters such as `temperature`, `top_p`, and `num_ctx` [api/config/generator.json:1-198](). `load_generator_config()` injects the resolved `model_client` into each provider record [api/config.py:157-174]().

### Embedder Configuration (`embedder.json`)
Embedding backends are configured via `embedder.json` and its backup variants (e.g., `embedder.ollama.json.bak`, `embedder.openai_compatible.json.bak`). `load_embedder_config()` binds classes for keys like `embedder`, `embedder_ollama`, `embedder_google`, and `embedder_bedrock` [api/config.py:178-188](), [api/config/embedder.ollama.json.bak:1-22](), [api/config/embedder.openai_compatible.json.bak:1-29]().

Sources: [api/config.py:157-188](), [api/config/generator.json:1-198](), [api/config/embedder.ollama.json.bak:1-22]()

---

## Repository Filtering Defaults

Repository scanning and ingestion rely on traversal rules stored in `api/config/repo.json`.

### Exclusion Rules and Extensions
- **Excluded Directories**: Filters out virtual environments (`.venv`, `venv`), dependency caches (`node_modules`), VCS metadata (`.git`), build artifacts (`dist`, `build`, `target`), and documentation directories (`docs`) [api/config/repo.json:3-40]().
- **Excluded Files**: Disregards lock files (`poetry.lock`, `yarn.lock`), compiled binaries (`*.exe`, `*.so`, `*.dll`), compressed archives (`*.zip`, `*.tar.gz`), and environment configurations (`.env`, `*.env`) [api/config/repo.json:41-148]().
- **Code & Doc Extensions**: Recognizes code extensions (`.py`, `.ts`, `.js`, `.rs`, `.go`, `.java`) and document extensions (`.md`, `.txt`, `.rst`, `.json`, `.yaml`) [api/config/repo.json:150-169]().
- **Size Limit**: Enforces a repository size threshold via `max_size_mb` (default 50,000 MB) [api/config/repo.json:170-172]().

### Filtering Pipeline Mapping
Title: "RepoFilteringPipeline"
```mermaid
graph LR
    subgraph "RepoJsonSpace"
        RepoConfig[""api/config/repo.json""]
        ExDirs[""file_filters.excluded_dirs""]
        ExFiles[""file_filters.excluded_files""]
        CodeExts[""code_extensions""]
    end

    subgraph "PipelineCodeSpace"
        ScanFunc[""read_all_documents()""]
        FilterLogic[""Pipeline Filtering & Ingestion""]
    end

    RepoConfig --> ExDirs
    RepoConfig --> ExFiles
    RepoConfig --> CodeExts
    ExDirs --> ScanFunc
    ExFiles --> ScanFunc
    CodeExts --> ScanFunc
    ScanFunc --> FilterLogic
```
Sources: [api/config/repo.json:1-173]()

---

## Key Functions & Factory Methods

### `replace_env_placeholders(config)`
Recursively inspects configuration structures (dictionaries, lists, strings) using regular expression pattern `\$\{([A-Z0-9_]+)\}` to substitute environment variables [api/config.py:98-128](). Logs a warning and preserves the placeholder string if an environment variable is unset [api/config.py:112-118]().

### `load_json_config(filename)`
Resolves file paths using `DEEPWIKI_CONFIG_DIR` or defaults to `api/config/`, reads JSON files with UTF-8 encoding, catches parsing exceptions, and triggers `replace_env_placeholders()` [api/config.py:132-153]().

### `load_generator_config()` and `load_embedder_config()`
`load_generator_config()` parses `generator.json` and populates `model_client` attributes from `CLIENT_CLASSES` or `_DEFAULT_PROVIDER_MAP` [api/config.py:157-174](). `load_embedder_config()` performs equivalent binding for embedder configurations [api/config.py:178-188]().

### `get_model_config(provider_id, model_name)`
Merges provider-level defaults with specific model overrides, injecting the resolved client callable into the returned configuration dictionary.

### `get_embedder(embedder_type=None)`
A factory function that checks `DEEPWIKI_EMBEDDER_TYPE` or function arguments to instantiate and return the correct embedding client instance (`GoogleEmbedderClient`, `OllamaClient`, or standard AdalFlow `Embedder`) for ingestion pipelines [api/config.py:65]().

Sources: [api/config.py:65-192](), [api/config/generator.json:1-198](), [api/config/repo.json:1-173]()

---

# Page: Logging & Utility Infrastructure

# Logging & Utility Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/__init__.py](api/__init__.py)
- [api/repository.py](api/repository.py)
- [api/schemas/__init__.py](api/schemas/__init__.py)
- [api/schemas/base.py](api/schemas/base.py)
- [api/schemas/repo.py](api/schemas/repo.py)
- [api/schemas/wiki.py](api/schemas/wiki.py)
- [api/services/wiki/__init__.py](api/services/wiki/__init__.py)
- [api/services/wiki/content.py](api/services/wiki/content.py)
- [api/utils.py](api/utils.py)

</details>



This page covers the foundational support systems of the DeepWiki-Open backend, including centralized logging configuration, repository management and clone logic, shared utility helpers, Pydantic schemas and I/O helpers that define data validation and persistence, and wiki content post-processing.

---

## 1. Logging Configuration (`api/logger.py`)

The logging subsystem provides structured logging across the FastAPI backend.

### Key Features & Implementation
- **Namespace Management**: The `get_logger` function ensures all logs belong to a consistent namespace using `__name__` [api/logger.py:1-12]().
- **Integration**: Loggers are used extensively across services for tracing clone progress, token usage, and research loops [api/repository.py:12-216]().

**Logging Data Flow**
```mermaid
graph TD
    subgraph "SystemLogging"
        AppInit["Application Logic"] --> GetLogger["api.logger.get_logger"]
        GetLogger --> LoggerInstance["logging.Logger"]
        LoggerInstance --> Output["Console or File Output"]
        Download["api.repository.Repo.download"] --> GitStatus["Clone Progress Logging"]
    end
```
Sources: [api/logger.py:1-12](), [api/repository.py:9-216]()

---

## 2. Repository Management & Git Operations (`api/repository.py`)

The `api/repository.py` module handles all interactions with version control providers (GitHub, GitLab, Bitbucket) and local file systems, centralizing the transformation of remote URLs into local working directories.

### Core Components & Data Flow
- **`Repo` Class**: Initialized with `repo_url`, `repo_type`, `root_path`, and `access_token` [api/repository.py:140-163](). It provides properties such as `name` [api/repository.py:165-168]() and `is_local` [api/repository.py:170-172](). The `_extract_repo_name` static method handles parsing repository names from URLs or local paths [api/repository.py:174-189]().
- **Git Operations**: The `download` method performs shallow clones (`--depth=1`, `--single-branch`) to `CLONE_REPO_ROOT` [api/repository.py:15-15](), [api/repository.py:191-203]().
- **Provider-Specific Cloning**: 
  - GitHub: `_clone_from_github` injects tokens into the netloc [api/repository.py:64-84]().
  - GitLab: `_clone_from_gitlab` uses `oauth2:{token}@{netloc}` [api/repository.py:39-60]().
  - Bitbucket: `_clone_from_bitbucket` checks token prefixes (e.g., `ATCTT`) to select between `x-bitbucket-api-token-auth` and `x-token-auth` [api/repository.py:88-118]().
- **Security & Token Masking**: The `_exception_cleanup` decorator catches process errors (`subprocess.CalledProcessError`, `GitCommandError`) and sanitizes stderr by masking access tokens with `***TOKEN***` [api/repository.py:18-35]().

**Natural Language to Code Entity Space: Repositories & Utilities**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RepoMgmt["RepositoryManagement"]
        StorageRoot["StorageRootDirectory"]
        ExceptionSecurity["ErrorTokenMasking"]
    end
    subgraph "CodeEntitySpace"
        RepoClass["api.repository.Repo"]
        RootFunc["api.utils.deepwiki_root"]
        CleanDecorator["api.repository._exception_cleanup"]
    end
    RepoMgmt -.-> RepoClass
    StorageRoot -.-> RootFunc
    ExceptionSecurity -.-> CleanDecorator
```
Sources: [api/repository.py:1-220](), [api/utils.py:1-10](), [api/schemas/base.py:9-12]()

---

## 3. Utilities & Root Path Resolution (`api/utils.py`)

The `api/utils.py` module exposes shared helper functions for path resolution, anchoring application data storage to a designated root directory.

### Core Functions
- **`deepwiki_root()`**: Wraps `adalflow.utils.get_adalflow_default_root_path()` to retrieve and ensure the existence of the root directory for repositories and caches [api/utils.py:1-10]().

Sources: [api/utils.py:1-10]()

---

## 4. Pydantic Schemas & I/O Helpers (`api/schemas/`)

The `api/schemas/` package contains Pydantic models that enforce type safety and data contracts across application boundaries, along with asynchronous I/O helpers.

### Request Validation and Persistence
- **Base Models**: `RepoRequestBase` defines fields for repository requests, including `excluded_dirs`, `excluded_files`, `included_dirs`, and `included_files` [api/schemas/base.py:9-32]().
- **Path Validation**: The `validate_path` field validator unquotes and parses newline-separated path strings into lists [api/schemas/base.py:33-44]().
- **Wiki Schemas**:
    - `WikiPage`: Represents a single wiki page with `id`, `title`, `content`, `filePaths`, `importance`, and `relatedPages` [api/schemas/wiki.py:8-19]().
    - `WikiSection`: Defines a section within the wiki structure, including `id`, `title`, `pages`, and `subsections` [api/schemas/wiki.py:21-30]().
    - `WikiStructureModel`: Describes the overall wiki structure, containing `id`, `title`, `description`, `pages`, `sections`, and `rootSections` [api/schemas/wiki.py:32-43]().
    - `WikiCacheData`: Model for data stored in the wiki cache, including `wiki_structure`, `generated_pages`, `repo_url`, `repo`, `provider`, and `model` [api/schemas/wiki.py:45-56]().
    - `WikiCacheRequest`: Used for saving wiki cache data, requiring `repo`, `language`, `wiki_structure`, `generated_pages`, `provider`, and `model` [api/schemas/wiki.py:58-69]().
    - `WikiExportRequest`: Specifies parameters for exporting wiki content, such as `repo_url`, `pages`, and `format` (markdown or json) [api/schemas/wiki.py:71-80]().
    - `ProcessedProjectEntry`: Represents an entry for a processed project, including `id`, `owner`, `repo`, `name`, `repo_type`, `submittedAt`, and `language` [api/schemas/wiki.py:83-91]().
    - `WikiTaskSummary`: Provides a client-facing summary of a wiki-generation task, with fields like `id`, `owner`, `repo`, `repo_type`, `language`, `status`, `pages_done`, `pages_total`, `current_page_ids`, `error`, and `submitted_at` [api/schemas/wiki.py:94-122]().
    - `WikiTaskStatus`: Extends `WikiTaskSummary` to include the `wiki_structure` [api/schemas/wiki.py:124]().
- **Repo Schemas**:
    - `RepoPrepareRequest`: Request body for warming up the index [api/schemas/repo.py:7-9]().
    - `WikiTaskRequest`: Request body for submitting a wiki-generation task, including `owner`, `repo`, and `comprehensive` flag [api/schemas/repo.py:12-17](). It also provides a `repo_key` property [api/schemas/repo.py:19-21]().
    - `TaskStatus`: An Enum defining the various states of a task (e.g., `PENDING`, `INDEXING`, `COMPLETED`, `FAILED`) [api/schemas/repo.py:23-33]().
    - `WikiTaskSubmitResult`: Result of submitting a wiki task, containing `task_id`, `status`, `created`, `joined`, and `from_cache` [api/schemas/repo.py:36-41]().
    - `RepoInfo`: Basic information about a repository, such as `owner`, `repo`, `type`, `token`, `localPath`, and `repoUrl` [api/schemas/repo.py:53-59]().
- **I/O Helpers**: Re-exports `aload` and `asave` from underlying persistence modules to handle asynchronous data loading and saving [api/schemas/__init__.py:10-62]().

**Natural Language to Code Entity Space: Schemas & I/O**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        BaseRequest["BaseRepositoryRequest"]
        PathValidation["NewlineSeparatedPathValidation"]
        RootResolution["RootPathResolution"]
        WikiPageModel["WikiPageModel"]
        WikiStructureModel["WikiStructureModel"]
        WikiCacheModel["WikiCacheModel"]
        WikiExportModel["WikiExportModel"]
        WikiTaskSummaryModel["WikiTaskSummaryModel"]
        RepoTaskRequest["RepoTaskRequest"]
        TaskStatusEnum["TaskStatusEnum"]
    end
    subgraph "CodeEntitySpace"
        ReqBase["api.schemas.base.RepoRequestBase"]
        ValFunc["api.schemas.base.RepoRequestBase.validate_path"]
        RootFunc["api.utils.deepwiki_root"]
        WikiPageClass["api.schemas.wiki.WikiPage"]
        WikiStructureClass["api.schemas.wiki.WikiStructureModel"]
        WikiCacheDataClass["api.schemas.wiki.WikiCacheData"]
        WikiExportRequestClass["api.schemas.wiki.WikiExportRequest"]
        WikiTaskSummaryClass["api.schemas.wiki.WikiTaskSummary"]
        WikiTaskRequestClass["api.schemas.repo.WikiTaskRequest"]
        TaskStatusClass["api.schemas.repo.TaskStatus"]
    end
    BaseRequest -.-> ReqBase
    PathValidation -.-> ValFunc
    RootResolution -.-> RootFunc
    WikiPageModel -.-> WikiPageClass
    WikiStructureModel -.-> WikiStructureClass
    WikiCacheModel -.-> WikiCacheDataClass
    WikiExportModel -.-> WikiExportRequestClass
    WikiTaskSummaryModel -.-> WikiTaskSummaryClass
    RepoTaskRequest -.-> WikiTaskRequestClass
    TaskStatusEnum -.-> TaskStatusClass
```
Sources: [api/schemas/base.py:9-44](), [api/utils.py:1-10](), [api/schemas/__init__.py:1-63](), [api/schemas/wiki.py:8-124](), [api/schemas/repo.py:7-59]()

---

## 5. Wiki Content Post-Processing (`api/services/wiki/content.py`)

The `api/services/wiki/content.py` module is responsible for post-processing LLM-generated wiki markdown, specifically handling citation and link normalization. This module is a Python port of the frontend's `postProcessWikiContent` logic.

### Key Components and Functions
- **`RepoUrlContext` Dataclass**: A simple dataclass that holds context necessary to convert repository-relative paths into web URLs, including `type` (e.g., 'github', 'gitlab'), `repo_url`, and `default_branch` [api/services/wiki/content.py:14-21]().
- **`generate_file_url(file_path, ctx)`**: Constructs a host-specific web URL for a given file path and `RepoUrlContext`. It handles different URL formats for GitHub, GitLab, and Bitbucket, returning the original path for local repos or unknown types [api/services/wiki/content.py:23-36]().
- **`_escape_label(s)`**: Escapes `[` and `]` characters in a string to ensure they render as plain Markdown link labels [api/services/wiki/content.py:39-41]().
- **`_line_anchor(repo_type, start, end)`**: Generates host-specific line anchors for file URLs (e.g., `#L10-L20` for GitHub) [api/services/wiki/content.py:44-54]().
- **`_citation_link(path, start, end, ctx)`**: Resolves a path with optional line numbers into a Markdown link. Returns `None` if the link cannot be resolved (e.g., for local repos) [api/services/wiki/content.py:57-66]().
- **Regular Expressions**: Several regex patterns are defined to identify and process different forms of citations and the "Relevant source files" `<details>` block [api/services/wiki/content.py:69-81]().
    - `_DETAILS_RE`: Matches the `<details>` block for relevant source files [api/services/wiki/content.py:69-72]().
    - `_GENERIC_RE`: Matches generic citations like `[repo/path.ext:line]()` [api/services/wiki/content.py:74-74]().
    - `_PREFIXED_RE`: Matches citations with prefixes like `[Sources: path:line]()` [api/services/wiki/content.py:76-79]().
    - `_STRAY_PARENS_RE`: Matches redundant empty `()` after a completed link [api/services/wiki/content.py:81-81]().
- **`post_process_wiki_content(content, file_paths, ctx)`**: The main function that orchestrates the post-processing.
    1. Rebuilds the `<details>` block using the provided `file_paths` and `RepoUrlContext` [api/services/wiki/content.py:90-105]().
    2. Resolves empty citations against known `file_paths` [api/services/wiki/content.py:107-120]().
    3. Resolves any remaining generic file-path-looking empty citations [api/services/wiki/content.py:122-127]().
    4. Resolves `[Sources: barename:line]()` citations by looking up basenames in `file_paths` [api/services/wiki/content.py:129-146]().
    5. Strips redundant empty `()` after completed links [api/services/wiki/content.py:148-149]().

Sources: [api/services/wiki/content.py:1-151]()

---

## 6. Summary of Infrastructure Components

| Utility | File Path | Key Entity | Purpose |
| :--- | :--- | :--- | :--- |
| **Logging** | `api/logger.py` | `get_logger` | Centralized logging factory [api/logger.py:1-12](). |
| **Repo Management** | `api/repository.py` | `Repo` | Handles Git cloning, path resolution, and auth token sanitization [api/repository.py:140-220](). |
| **Root Directory** | `api/utils.py` | `deepwiki_root` | Resolves the Adalflow-based root path for data storage [api/utils.py:1-10](). |
| **Base Schema** | `api/schemas/base.py` | `RepoRequestBase` | Common Pydantic base for repository requests with path validation [api/schemas/base.py:9-44](). |
| **Wiki Schemas** | `api/schemas/wiki.py` | `WikiPage`, `WikiStructureModel`, `WikiCacheData`, `WikiExportRequest`, `WikiTaskSummary` | Pydantic models for wiki content, structure, caching, export, and task summaries [api/schemas/wiki.py:8-124](). |
| **Repo Schemas** | `api/schemas/repo.py` | `WikiTaskRequest`, `TaskStatus`, `RepoInfo` | Pydantic models for repository-related requests, task statuses, and repository information [api/schemas/repo.py:7-59](). |
| **Schema I/O** | `api/schemas/__init__.py` | `aload`, `asave` | Asynchronous load and save helpers [api/schemas/__init__.py:10-63](). |
| **Wiki Content Post-processing** | `api/services/wiki/content.py` | `post_process_wiki_content` | Normalizes LLM-generated wiki markdown, resolving citations and links [api/services/wiki/content.py:84-151](). |

Sources: [api/logger.py:1-12](), [api/repository.py:1-220](), [api/utils.py:1-10](), [api/schemas/base.py:1-44](), [api/schemas/__init__.py:1-63](), [api/schemas/wiki.py:1-124](), [api/schemas/repo.py:1-59](), [api/services/wiki/content.py:1-151]()

---

# Page: RAG Pipeline & Data Ingestion

# RAG Pipeline & Data Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/rag/pipeline.py](api/rag/pipeline.py)
- [api/rag/rag.py](api/rag/rag.py)
- [api/services/research.py](api/services/research.py)
- [api/services/wiki/structure.py](api/services/wiki/structure.py)
- [tests/backend/services/test_research_chat.py](tests/backend/services/test_research_chat.py)
- [tests/backend/services/test_wiki_structure.py](tests/backend/services/test_wiki_structure.py)

</details>



This page provides an overview of the Retrieval-Augmented Generation (RAG) architecture in DeepWiki-Open, which transforms raw source code into structured, searchable knowledge. This process bridges the gap between the **Natural Language Space** (user queries and generated documentation) and the **Code Entity Space** (files, functions, and repositories).

The pipeline consists of three primary stages:
1. **Data Ingestion**: Fetching code from remote providers (GitHub, GitLab, Bitbucket) or local paths and traversing the file tree via `api/repository.py` and `api/rag/pipeline.py` [api/repository.py:1-190](), [api/rag/pipeline.py:73-164]().
2. **Indexing**: Splitting code into manageable chunks and generating vector embeddings using configurable providers [api/rag/pipeline.py:167-177](), [api/rag/pipeline.py:4-7]().
3. **Retrieval & Generation**: Querying a FAISS-based vector store to provide context-aware answers to LLMs [api/rag/rag.py:7-8]().

### High-Level Data Flow

The following diagram illustrates how repository data flows through the system's core classes to populate the vector database and respond to queries, bridging natural language spaces to code entity space.

**Repository to Vector Store Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["UserQuery"]
        RAGAnswer["RAGAnswer"]
    end

    subgraph "DataIngestion_api_rag_pipeline_py"
        download_repo["download_repo"]
        read_all_documents["read_all_documents"]
        DatabaseManager["DatabaseManager"]
    end

    subgraph "CodeEntitySpace"
        Filesystem_repos["Filesystem_repos"]
        TextSplitter["TextSplitter"]
        ToEmbeddings["ToEmbeddings"]
    end

    subgraph "Storage"
        LocalDB["LocalDB"]
        FAISSRetriever["FAISSRetriever"]
    end

    download_repo -->|ClonesTo| Filesystem_repos
    read_all_documents -->|Reads| Filesystem_repos
    read_all_documents -->|Chunks| TextSplitter
    TextSplitter -->|Vectors| ToEmbeddings
    ToEmbeddings -->|Stores| DatabaseManager
    DatabaseManager -->|Metadata| LocalDB
    DatabaseManager -->|Index| FAISSRetriever
    UserQuery -->|Query| FAISSRetriever
    FAISSRetriever -->|Context| RAGAnswer
```
Sources: [api/rag/pipeline.py:73-164](), [api/rag/pipeline.py:167-177](), [api/repository.py:1-190](), [api/rag/pipeline.py:4-8]()

---

### Data Pipeline & Repository Ingestion
The ingestion engine handles the lifecycle of a repository from the initial clone to final indexing. It supports shallow cloning to minimize disk usage and implements filtering logic to exclude build artifacts.

Key responsibilities include repository management via `Repo` objects [api/repository.py:1-190](), filesystem traversal via `read_all_documents` [api/rag/pipeline.py:73-164](), token count regulation using `count_tokens` [api/rag/pipeline.py:24-71](), and index persistence using `LocalDB` [api/rag/pipeline.py:7]().

For details, see [Data Pipeline & Repository Ingestion](#3.1).

Sources: [api/rag/pipeline.py:24-71](), [api/rag/pipeline.py:73-164](), [api/repository.py:1-190](), [api/rag/pipeline.py:167-177]()

---

### RAG Engine & Vector Retrieval
The RAG engine acts as the core orchestration layer, managing the interaction between conversation history, queries, and indexed code chunks. It utilizes `FAISSRetriever` for fast similarity searches and maintains line number metadata for precise citations.

For details, see [RAG Engine & Vector Retrieval](#3.2).

Sources: [api/rag/rag.py:7-8](), [api/rag/pipeline.py:167-177](), [api/services/research.py:37-79]()

---

### Embedding Providers
The system is provider-agnostic, supporting diverse backends for embedding generation (OpenAI, Google, AWS Bedrock, DashScope, and Ollama). Configuration is handled dynamically via `get_embedder` and JSON schema definitions in `api/config/`.

For details, see [Embedding Providers](#3.3).

Sources: [api/config/__init__.py:1-50](), [api/rag/pipeline.py:46-65]()

---

### LLM Provider Clients
DeepWiki supports multiple LLM providers for generation tasks (`api/clients/`), including OpenAI, OpenRouter, Dashscope, Azure, Bedrock, Ollama, LiteLLM, and AnthropicBedrock. Provider and model resolution maps client names to chat streamer handlers.

For details, see [LLM Provider Clients](#3.4).

Sources: [api/repository.py:1-190]()

---

### System Entity Mapping
This diagram maps high-level RAG concepts to the specific code entities and configurations that implement them, bridging natural language interaction with low-level execution classes.

**RAG Implementation Map**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserQuery["UserQuery"]
        ChatMessage["ChatMessage"]
        ChatCompletionRequest["ChatCompletionRequest"]
    end

    subgraph "RAGComponent_api_rag"
        RAG_Class["RAG_Class"]
        FAISSRetriever["FAISSRetriever"]
        prompt_builder["prompt_builder"]
    end

    subgraph "DataPipeline_api_rag_pipeline_py"
        DatabaseManager["DatabaseManager"]
        TextSplitter["TextSplitter"]
        count_tokens["count_tokens"]
    end

    subgraph "Config"
        embedder_json["embedder_json"]
        generator_json["generator_json"]
        CLIENT_CLASSES["CLIENT_CLASSES"]
    end

    UserQuery --> ChatMessage
    ChatMessage --> ChatCompletionRequest
    ChatCompletionRequest --> RAG_Class
    RAG_Class --> prompt_builder
    RAG_Class --> FAISSRetriever
    FAISSRetriever --> DatabaseManager
    DatabaseManager --> TextSplitter
    TextSplitter --> count_tokens
    count_tokens -.-> embedder_json
    RAG_Class -.-> CLIENT_CLASSES
    CLIENT_CLASSES -.-> generator_json
```
Sources: [api/rag/pipeline.py:167-184](), [api/rag/pipeline.py:24-71]()

---

# Page: Data Pipeline & Repository Ingestion

# Data Pipeline & Repository Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/config/repo.json](api/config/repo.json)
- [api/rag/pipeline.py](api/rag/pipeline.py)
- [api/repository.py](api/repository.py)
- [api/services/wiki/structure.py](api/services/wiki/structure.py)
- [tests/backend/services/test_wiki_structure.py](tests/backend/services/test_wiki_structure.py)

</details>





The data pipeline is responsible for transforming raw source code from remote or local repositories into a structured, searchable vector database. This process involves repository cloning, multi-mode file traversal, content chunking, and embedding generation using various providers via `api/rag/pipeline.py` [api/rag/pipeline.py:1-177]() and `api/repository.py` [api/repository.py:1-220]().

## Purpose and Scope

This page covers the data ingestion lifecycle managed by `api/repository.py` [api/repository.py:1-220]() and `api/rag/pipeline.py` [api/rag/pipeline.py:1-177](). It details shallow cloning from GitHub, GitLab, and Bitbucket, directory traversal and exclusion/inclusion filtering, token management with `tiktoken`, the database lifecycle backed by `LocalDB`, and the chunking/embedding pipeline combining text splitters and embedding components.

Sources: [api/repository.py:1-220](), [api/rag/pipeline.py:1-177]()

## Repository Ingestion & Cloning

The ingestion process begins with the `Repo` class (`api/repository.py`), which handles the retrieval of source code from GitHub, GitLab, and Bitbucket [api/repository.py:140-147](). It utilizes shallow cloning (`--depth=1`) and single-branch fetching via `git` to minimize bandwidth and disk usage [api/repository.py:202-203]().

### Authentication and Provider Support
The pipeline supports private repositories by injecting access tokens into the clone URL based on the provider's specific authentication schema [api/repository.py:38-118]():
*   **GitHub**: Formats the URL as `https://{token}@{domain}/owner/repo.git` [api/repository.py:73-84]().
*   **GitLab**: Formats the URL as `https://oauth2:{token}@gitlab.com/owner/repo.git` [api/repository.py:48-59]().
*   **Bitbucket**: Detects token type by prefix. `ATCTT` prefixes use `x-bitbucket-api-token-auth` (HTTP access tokens), while others use `x-token-auth` (App passwords) [api/repository.py:98-117]().

### Data Flow: Remote to Local
The following diagram illustrates the transition from the "Natural Language Space" (User Input) to the "Code Entity Space" (Filesystem & Git).

**Repository Ingestion Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UI["UserInputURLToken"]
    end

    subgraph "Code_Entity_Space"
        REPO_CLASS["RepoApiRepositoryPy"]
        DOWNLOAD["RepoDownloadApiRepositoryPy"]
        GIT["GitCloneDepth1"]
        FS["LocalFilesystemCLONEREPOROOT"]
    end

    UI -->|repo_url, access_token| REPO_CLASS
    REPO_CLASS --> DOWNLOAD
    DOWNLOAD -->|Subprocess| GIT
    GIT -->|Clone| FS
```
Sources: [api/repository.py:15-16](), [api/repository.py:140-216]()

## Document Traversal & Filtering

Once cloned or identified locally, the system uses `read_all_documents` to recursively traverse the directory [api/rag/pipeline.py:73-81](). This function utilizes `iterate_files` from the configuration module to determine which files should be processed based on inclusion/exclusion logic [api/rag/pipeline.py:112-118]().

### Inclusion and Exclusion Logic
The pipeline supports dynamic filtering parameters passed through `read_all_documents` [api/rag/pipeline.py:91-98]():
1.  **Exclusion**: Skips directories and files defined in the global configuration or specific request parameters (e.g., `.git`, `node_modules`, lock files, binaries) via `excluded_dirs` and `excluded_files` [api/rag/pipeline.py:91-94](), [api/config/repo.json:3-148]().
2.  **Inclusion**: If specific `included_files` or `included_dirs` are provided, the walker prioritizes these paths exclusively [api/rag/pipeline.py:95-98]().

The traversal identifies files as `is_code` based on file extensions (e.g., `.py`, `.js`, `.ts`, `.rs`) and further marks `is_implementation` files by excluding test-related patterns (e.g., paths starting with `test_` or `app_`) [api/rag/pipeline.py:136-146](), [api/config/repo.json:150-168]().

### Token Management
To prevent overflow during embedding, the pipeline uses `count_tokens` [api/rag/pipeline.py:24-39](). It defaults to the `cl100k_base` encoding via `tiktoken` for most providers, including Ollama, Google, and Bedrock [api/rag/pipeline.py:52-60](). For OpenAI, it uses the specific `text-embedding-3-small` encoding [api/rag/pipeline.py:61-63](). 

Large files exceeding 10x the `MAX_EMBEDDING_TOKENS` (8192) are skipped to maintain performance [api/rag/pipeline.py:21](), [api/rag/pipeline.py:130-134]().

Sources: [api/rag/pipeline.py:24-71](), [api/rag/pipeline.py:73-164](), [api/config/repo.json:3-168]()

## Database Lifecycle Management

The database persistence layer is managed via helper functions such as `get_repo_db` and `repo_index_exist`, which store database states as `.pkl` files within a `databases` subdirectory inside the repository's root path [api/rag/pipeline.py:167-176]().

### Key Lifecycle Utilities
| Function / Helper | Description |
| :--- | :--- |
| `get_repo_db` | Resolves the file path for the local repository database `.pkl` file [api/rag/pipeline.py:167-171](). |
| `repo_index_exist` | Checks whether an existing vector index database file is already present on disk [api/rag/pipeline.py:174-176](). |

Sources: [api/rag/pipeline.py:167-176]()

## Embedding Pipeline Execution

The pipeline transforms raw text into vector representations through text splitting and embedding generation components [api/rag/pipeline.py:1-177]().

### Sequential Processing
1.  **Text Splitting**: Documents are broken into manageable chunks using text splitter utilities that annotate each chunk with structural metadata [api/rag/pipeline.py:1-177]().
2.  **Embedding Generation**: The embedding components map text chunks into vector spaces using models resolved via configuration helpers [api/config.py](), [api/rag/pipeline.py:1-177]().

### Transformation Pipeline: Text to Vector
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        QUERY["UserQueryRawCode"]
    end

    subgraph "Code_Entity_Space"
        DOCS["DocumentAdalflowCoreTypes"]
        LTS["TextSplitterAdalflowComponentsDataProcess"]
        TE["ToEmbeddingsAdalflowComponentsDataProcess"]
        EMB["GetEmbedderApiConfigPy"]
        LDB["LocalDBAdalflowCoreDb"]
    end

    QUERY --> DOCS
    DOCS --> LTS
    LTS -->|ChunksWithMetadata| TE
    TE -->|Call| EMB
    EMB -->|Vectors| LDB
```
Sources: [api/rag/pipeline.py:1-177]()

## Provider-Specific Configurations

The `count_tokens` function dynamically selects the encoding strategy based on the `embedder_type` currently configured in the system [api/rag/pipeline.py:46-51]().

*   **Ollama**: Uses `cl100k_base` encoding [api/rag/pipeline.py:52-54]().
*   **Google**: Uses `cl100k_base` for rough estimation [api/rag/pipeline.py:55-57]().
*   **Bedrock**: Uses `cl100k_base` as a common GPT-like encoding [api/rag/pipeline.py:58-60]().
*   **OpenAI**: Uses `text-embedding-3-small` encoding [api/rag/pipeline.py:61-63]().

If `tiktoken` fails, the system falls back to a simple approximation where 1 token $\approx$ 4 characters [api/rag/pipeline.py:66-70]().

Sources: [api/rag/pipeline.py:24-71]()

---

# Page: RAG Engine & Vector Retrieval

# RAG Engine & Vector Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/poetry.lock](api/poetry.lock)
- [api/pyproject.toml](api/pyproject.toml)
- [api/rag/rag.py](api/rag/rag.py)
- [api/services/research.py](api/services/research.py)
- [tests/backend/services/test_research_chat.py](tests/backend/services/test_research_chat.py)
- [tests/test_repository.py](tests/test_repository.py)

</details>



## Purpose and Scope
This page covers the technical implementation of the Retrieval-Augmented Generation (RAG) engine located in `api/rag/rag.py` and its supporting data ingestion and repository indexing utilities in `api/rag/pipeline.py`. It details the `RAG` lifecycle class, state management via `Memory` and `CustomConversation`, embedding validation and filtering, asynchronous retriever preparation utilizing concurrency semaphores, repository index existence checks, and the full `acall()` execution flow.

Sources: [api/rag/rag.py:1-35](), [api/rag/pipeline.py:1-177]()

---

## The RAG Class

The `RAG` class in `api/rag/rag.py` is the central component that manages the lifecycle of a repository-specific assistant. It is initialized with a specific LLM provider and model, and it maintains a `FAISSRetriever` instance for document lookup.

### Key Responsibilities
- **Retriever Management**: Initializes and prepares the `FAISSRetriever` using repository-specific vector indices.
- **State Handling**: Manages conversation history via the `Memory` and `CustomConversation` classes.
- **Execution Flow**: Implements the `acall()` method to process queries through an asynchronous retrieval-then-generation pipeline.

### Initialization & Retriever Setup
The retriever preparation method is an async wrapper that loads the vector database for a given repository. To prevent system overload during high-concurrency scenarios, it utilizes concurrency semaphores (e.g., `DEEPWIKI_MAX_CONCURRENT_RAG`) [api/rag/rag.py:17-27]().

It uses the `DatabaseManager` to locate the `.faiss` index and `.pkl` metadata files associated with a repository [api/rag/rag.py:128](). If the index is missing, it raises a `RepoNotIndexedError`. It also handles the configuration of the embedder type (e.g., `openai`, `google`, `ollama`, `bedrock`, `dashscope`) via configuration helpers to ensure the retriever uses the correct embedding model for query transformation [api/rag/rag.py:102-105]().

A specific check is performed for Ollama models to ensure the specified model exists on the Ollama server before proceeding [api/rag/rag.py:111-120](). This check uses `httpx` and the `ollama` client to list available models [api/rag/rag.py:41-49]().

Sources: [api/rag/rag.py:1-35](), [api/config.py:1-201](), [api/rag/rag.py:17-27](), [api/rag/rag.py:128](), [api/rag/rag.py:102-105](), [api/rag/rag.py:111-120](), [api/rag/rag.py:41-49]()

---

## Memory & CustomConversation State Management

DeepWiki-Open implements a custom memory system to track dialogue turns and provide context for multi-turn queries. This implementation specifically addresses stability issues with standard list assignments in complex state objects.

| Class | Role | Implementation Detail |
| :--- | :--- | :--- |
| `UserQuery` | Data container | Stores the raw query string from the user. |
| `AssistantResponse` | Data container | Stores the response string generated by the LLM. |
| `DialogTurn` | Record | Combines a unique ID, `UserQuery`, and `AssistantResponse`. |
| `CustomConversation` | State Holder | A robust list-based implementation to avoid index errors during turn appending. |
| `Memory` | Manager | A component that interfaces between the RAG pipeline and the conversation state, providing dialog turn tracking. |

In the chat services, memory is manually populated by iterating through conversation history lists and calling `add_dialog_turn` for each pair of user and assistant messages to restore context [api/services/research.py:129-136]().

Sources: [api/rag/rag.py:1-166](), [api/services/research.py:129-136]()

---

## Vector Retrieval Pipeline

The retrieval process transforms a natural language query into a set of relevant code snippets and documentation chunks.

### Embedding Validation
Before retrieval, the engine performs embedding validation and filtering (`_validate_and_filter_embeddings`) [api/rag/rag.py:132-185](). This pipeline ensures that the stored embeddings are compatible with the current configured embedder (e.g., checking vector dimensions) and filters out invalid or empty entries. It verifies token limits and dimensional shapes for active providers by checking the `vector.shape` or `len(vector)` [api/rag/rag.py:68-81](). Documents with inconsistent embedding sizes are logged and filtered out [api/rag/rag.py:167-172]().

### FAISSRetriever Initialization
The `FAISSRetriever` is configured with a `top_k` value retrieved from the embedder configuration to fetch the most relevant document chunks from the FAISS index. The `FAISSRetriever` is imported from `adalflow.components.retriever.faiss_retriever` [api/rag/rag.py:7]().

### Retrieval Flow Diagram
This diagram maps the high-level retrieval logic bridging natural language input to backend code entities, token counting (`count_tokens` in `api/rag/pipeline.py`), and vector storage.

**Vector Search & Context Assembly**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserInputString["UserInputString"]
    end

    subgraph "Code_Entity_Space_api_rag_rag_py"
        RAG_acall["RAG.acall()"]
        FAISSRetriever_adalflow_components_retriever_faiss_retriever["FAISSRetriever"]
        Validate_embeddings["_validate_and_filter_embeddings()"]
        Memory_acall["Memory.acall()"]
    end

    subgraph "Data_Storage_api_rag_pipeline_py"
        count_tokens_api_rag_pipeline_py["count_tokens()"]
        read_all_documents_api_rag_pipeline_py["read_all_documents()"]
        LocalDB_api_rag_pipeline_py["LocalDB"]
    end

    UserInputString --> RAG_acall
    RAG_acall --> Memory_acall
    RAG_acall --> FAISSRetriever_adalflow_components_retriever_faiss_retriever
    FAISSRetriever_adalflow_components_retriever_faiss_retriever -.-> Validate_embeddings
    Validate_embeddings --> count_tokens_api_rag_pipeline_py
    Validate_embeddings --> read_all_documents_api_rag_pipeline_py
    read_all_documents_api_rag_pipeline_py --> LocalDB_api_rag_pipeline_py
    LocalDB_api_rag_pipeline_py -- "Vector Search" --> FAISSRetriever_adalflow_components_retriever_faiss_retriever
    FAISSRetriever_adalflow_components_retriever_faiss_retriever -- "List<RetrieverOutput>" --> RAG_acall
```
Sources: [api/rag/rag.py:1-320](), [api/rag/pipeline.py:24-176](), [api/rag/rag.py:132-185](), [api/rag/rag.py:68-81](), [api/rag/rag.py:167-172](), [api/rag/rag.py:7]()

---

## Repository Preparation & Indexing Check

Before the RAG engine can query a codebase, the repository must be indexed. The backend provides utility functions in `api/rag/pipeline.py` to inspect and manage index files:

- **`repo_index_exist`**: A utility function in `api/rag/pipeline.py` that checks for the existence of the database file (`{repo_name}.pkl`) for a specific repository [api/rag/pipeline.py:174-176]().
- **`get_repo_db`**: Constructs the filesystem path for the repository's `.pkl` database within the `databases` directory [api/rag/pipeline.py:167-171]().
- **Token Filtering**: `count_tokens` utilizes `tiktoken` or character-based fallback approximations to ensure document chunks stay within model limits [api/rag/pipeline.py:24-71]().

Sources: [api/rag/pipeline.py:24-176]()

---

## Execution Flow: acall()

The `acall()` method is the asynchronous entry point for generating an answer. It coordinates the retrieval, prompt rendering, and LLM interaction.

### Step-by-Step Flow
1. **Memory Retrieval**: Fetches conversation history using the memory manager component.
2. **Document Retrieval**: Executes the retriever with the user query to find relevant code chunks [api/services/research.py:162-164]().
3. **Prompt Rendering**: Assembles the final prompt string incorporating both context and history.
4. **LLM Generation**: Sends the rendered prompt to the configured generator (e.g., OpenAI, Google, or Ollama).
5. **State Update**: Appends the new query and answer to the memory component via `add_dialog_turn`.

### RAG Execution Logic
This sequence diagram illustrates how the `RAG` class bridges natural language client requests and underlying code processing modules.

**RAG Execution Pipeline**
```mermaid
sequenceDiagram
    participant UserWebSocketAPI as "UserWebSocketAPI"
    participant RAG_api_rag_rag_py as "RAG (api/rag/rag.py)"
    participant Memory_api_rag_rag_py as "Memory (api/rag/rag.py)"
    participant FAISSRetriever_adalflow as "FAISSRetriever (adalflow)"
    participant LLMClient_api_clients as "LLMClient (api/clients)"

    UserWebSocketAPI->>RAG_api_rag_rag_py: "acall(query, language)"
    activate RAG_api_rag_rag_py
    RAG_api_rag_rag_py->>Memory_api_rag_rag_py: "acall(get_history)"
    Memory_api_rag_rag_py-->>RAG_api_rag_rag_py: "dialog_turns"
    RAG_api_rag_rag_py->>FAISSRetriever_adalflow: "acall(query, language)"
    FAISSRetriever_adalflow-->>RAG_api_rag_rag_py: "List<RetrieverOutput>"
    RAG_api_rag_rag_py->>RAG_api_rag_rag_py: "Render_Template(context, history, query)"
    RAG_api_rag_rag_py->>LLMClient_api_clients: "generate(prompt)"
    LLMClient_api_clients-->>RAG_api_rag_rag_py: "RAGAnswer(rationale, answer)"
    RAG_api_rag_rag_py->>Memory_api_rag_rag_py: "add_dialog_turn(query, answer)"
    RAG_api_rag_rag_py-->>UserWebSocketAPI: "RAGAnswer"
    deactivate RAG_api_rag_rag_py
```
Sources: [api/rag/rag.py:1-333](), [api/services/research.py:162-164]()

---

# Page: Embedding Providers

# Embedding Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/clients/bedrock.py](api/clients/bedrock.py)
- [api/clients/dashscope.py](api/clients/dashscope.py)
- [api/clients/google_embedder.py](api/clients/google_embedder.py)
- [api/config/embedder.json](api/config/embedder.json)
- [api/config/embedder.json.bak](api/config/embedder.json.bak)
- [api/config/embedder.ollama.json.bak](api/config/embedder.ollama.json.bak)
- [api/config/embedder.openai_compatible.json.bak](api/config/embedder.openai_compatible.json.bak)
- [pytest.ini](pytest.ini)
- [src/app/globals.css](src/app/globals.css)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/components/theme-toggle.tsx](src/components/theme-toggle.tsx)
- [tailwind.config.js](tailwind.config.js)
- [tests/unit/test_all_embedders.py](tests/unit/test_all_embedders.py)
- [tests/unit/test_google_embedder.py](tests/unit/test_google_embedder.py)
- [uv.lock](uv.lock)

</details>



### Purpose and Scope
This page documents the embedding provider subsystem in DeepWiki-Open, which transforms repository text content into high-dimensional vector representations. This powers the RAG (Retrieval-Augmented Generation) engine to perform semantic code searches. It covers the `get_embedder` factory pattern, client implementations (`BedrockClient`, `GoogleEmbedderClient`, `DashscopeClient`, `OllamaClient`), and configuration schemas (`api/config/embedder.json` and its `.bak` variants).

Sources: [api/config/embedder.json:1-41](), [tests/unit/test_all_embedders.py:1-6]()

---

### System Architecture and Data Flow

The embedding generation pipeline converts document chunks into vector embeddings via the `get_embedder` factory, routing requests to specific provider model clients before persistence into the vector store (`FAISSRetriever`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DocumentChunks"] --> B["ToEmbeddings"]
    end

    subgraph "CodeEntitySpace: Embedding Pipeline"
        B --> C["get_embedder"]
        C --> D{"ProviderResolution"}
        D -- "openai" --> E["OpenAIClient"]
        D -- "google" --> F["GoogleEmbedderClient"]
        D -- "bedrock" --> G["BedrockClient"]
        D -- "dashscope" --> H["DashscopeClient"]
        D -- "ollama" --> I["OllamaClient"]
        
        I --> J["OllamaAPIEndpoint"]
    end

    subgraph "VectorSpace"
        E & F & G & H & J --> K["VectorEmbeddings"]
        K --> L["FAISSRetriever"]
    end
```
Sources: [api/config/embedder.json:1-32](), [api/clients/google_embedder.py:25-56](), [api/clients/bedrock.py:18-45]()

---

### Configuration Schema (`embedder.json`)

Embedding settings are centralized in `api/config/embedder.json`, defining client bindings, batch sizes, and model parameters. Alternative environments use backup (`.bak`) files.

| Provider Key | Client Class | Default Model | Key Parameters |
|:---|:---|:---|:---|
| `embedder` | `OpenAIClient` | `text-embedding-3-small` | `dimensions: 256`, `batch_size: 500` [api/config/embedder.json:2-9]() |
| `embedder_google` | `GoogleEmbedderClient` | `gemini-embedding-001` | `task_type: SEMANTIC_SIMILARITY`, `batch_size: 100` [api/config/embedder.json:17-23]() |
| `embedder_bedrock` | `BedrockClient` | `amazon.titan-embed-text-v2:0` | `dimensions: 256`, `batch_size: 100` [api/config/embedder.json:25-31]() |
| `embedder_ollama` | `OllamaClient` | `nomic-embed-text` | Local execution via Ollama API [api/config/embedder.json:11-16]() |

**Configuration Variants:**
- **Ollama Default**: `api/config/embedder.ollama.json.bak` sets both primary `embedder` and `embedder_ollama` to `OllamaClient` [api/config/embedder.ollama.json.bak:2-13]().
- **OpenAI Compatible**: `api/config/embedder.openai_compatible.json.bak` configures `OpenAIClient` with custom `base_url` overrides [api/config/embedder.openai_compatible.json.bak:3-7]().

Sources: [api/config/embedder.json:1-41](), [api/config/embedder.ollama.json.bak:1-22](), [api/config/embedder.openai_compatible.json.bak:1-29]()

---

### Core Components and Clients

#### 1. The Embedder Factory (`get_embedder`)
The `get_embedder` function instantiates model clients based on configuration or explicit parameters [tests/unit/test_all_embedders.py:183-186](). It resolves types via the `CLIENT_CLASSES` mapping and assigns corresponding `batch_size` attributes [api/config/embedder.json:4, 19, 27]().

Sources: [tests/unit/test_all_embedders.py:119-186](), [api/config/embedder.json:1-41]()

#### 2. BedrockClient (AWS)
`BedrockClient` integrates AWS Bedrock foundation models using `boto3`:
- **STS Assume Role**: Automatically assumes IAM roles via `sts_client.assume_role` when `aws_role_arn` is specified [api/clients/bedrock.py:123-136]().
- **Pickle State Customization**: Implements `__getstate__` and `__setstate__` to omit non-serializable `boto3` client instances during serialization and re-initializes `sync_client` upon restoration [api/clients/bedrock.py:88-110]().
- **Model Provider Extraction**: `_get_model_provider` parses model IDs to determine prefixes such as `anthropic` or `amazon` [api/clients/bedrock.py:159-178]().

Sources: [api/clients/bedrock.py:18-178]()

#### 3. GoogleEmbedderClient
`GoogleEmbedderClient` interfaces with Google Generative AI embeddings [api/clients/google_embedder.py:25-56]().
- **SDK Initialization**: Configures `genai` using `GOOGLE_API_KEY` [api/clients/google_embedder.py:74-81]().
- **Response Normalization**: `parse_embedding_response` transforms raw API dictionary/object payloads into standard `EmbedderOutput` structures [api/clients/google_embedder.py:83-166]().

Sources: [api/clients/google_embedder.py:25-166]()

#### 4. DashScope Batch Embedder
`DashscopeClient` provides connectivity to Alibaba Cloud Qwen models via an OpenAI-compatible interface [api/clients/dashscope.py:105-119]().
- **Client Configuration**: Initializes `OpenAI` and `AsyncOpenAI` instances using `DASHSCOPE_API_KEY` and workspace identifiers [api/clients/dashscope.py:180-199]().

Sources: [api/clients/dashscope.py:105-200]()

#### 5. Ollama Processor & Verification Flow
Local execution relies on `OllamaClient` interacting with local Ollama daemon endpoints.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RepositoryDocumentTraversal"] --> B["ToEmbeddings"]
    end

    subgraph "CodeEntitySpace: Ollama Integration"
        B --> C["OllamaClient"]
        C --> D["check_ollama_model_exists"]
        D --> E["HTTP_GET_Ollama_Host"]
        E --> F["ParseModelListJSON"]
    end

    subgraph "VectorSpace"
        F --> G["LocalEmbeddingVector"]
    end
```
Sources: [api/config/embedder.json:11-16](), [tests/unit/test_all_embedders.py:119-154]()

---

### Implementation Details

- **Defensive Parsing**: Clients like `GoogleEmbedderClient` implement robust fallback checks during response parsing to handle irregular output structures gracefully [api/clients/google_embedder.py:122-149]().
- **Batch Management**: Cloud providers utilize explicit batch bounds (e.g., `batch_size: 500` for OpenAI, `100` for Google and Bedrock) to avoid rate-limiting errors [api/config/embedder.json:4, 19, 27]().
- **Test Suite**: Unit verification is performed via `tests/unit/test_all_embedders.py`, validating configuration loading, type detection functions (`get_embedder_type`, `is_ollama_embedder`, `is_google_embedder`, `is_bedrock_embedder`), and client registry consistency [tests/unit/test_all_embedders.py:92-186]().

Sources: [api/clients/google_embedder.py:122-149](), [api/config/embedder.json:1-41](), [tests/unit/test_all_embedders.py:92-186]()

---

# Page: LLM Provider Clients

# LLM Provider Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [Dockerfile-ollama-local](Dockerfile-ollama-local)
- [Ollama-instruction.md](Ollama-instruction.md)
- [api/chat/_stream.py](api/chat/_stream.py)
- [api/clients/__init__.py](api/clients/__init__.py)
- [api/clients/bedrock.py](api/clients/bedrock.py)
- [api/clients/dashscope.py](api/clients/dashscope.py)
- [api/clients/litellm.py](api/clients/litellm.py)
- [api/clients/ollama.py](api/clients/ollama.py)
- [api/clients/openrouter.py](api/clients/openrouter.py)
- [api/config/generator.json](api/config/generator.json)
- [screenshots/Ollama.png](screenshots/Ollama.png)

</details>



The purpose of this section is to document the `api/clients/` implementations and the streaming architecture in `api/chat/_stream.py`. The `LLM Provider Clients` layer provides a unified interface for interacting with various Large Language Model (LLM) providers by abstracting provider-specific SDKs, streaming protocols, error handling, and specialized model configurations (e.g., thinking models or structured outputs).

---

## Overview of Client Architecture

The system utilizes a factory pattern centered around configuration files (`api/config/generator.json`) to resolve provider identifiers into concrete client classes. Each client implementation inherits from `adalflow.core.model_client.ModelClient`, ensuring consistent method signatures for synchronous (`call`) and asynchronous (`acall`) operations. The `api/clients/` directory acts as a central hub for these adapters [api/clients/__init__.py:1-30]().

### System Flow: Provider Resolution to Execution

The following diagram bridges Natural Language Space to Code Entity Space, illustrating how user requests specifying a provider and model map to concrete client classes.

**Model Resolution and Client Initialization**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["User Request (Provider: dashscope, Model: deepseek-r1)"]
    end

    subgraph "CodeEntitySpace"
        ChatWS["WS /ws/chat (api/routers/chat.py)"]
        GMC["get_model_config (api/config.py)"]
        Registry["CLIENT_CLASSES (api/config.py)"]
        
        DC["DashscopeClient (api/clients/dashscope.py)"]
        ORC["OpenRouterClient (api/clients/openrouter.py)"]
        OAC["OpenAIClient (adalflow.components.model_client.OpenAIClient)"]
        BC["BedrockClient (api/clients/bedrock.py)"]
        AZC["AzureAIClient (adalflow.components.model_client.AzureAIClient)"]
        OLC["OllamaClient (api/clients/ollama.py)"]
    end

    UserRequest --> ChatWS
    ChatWS --> GMC
    GMC --> Registry
    Registry -- "dashscope" --> DC
    Registry -- "openrouter" --> ORC
    Registry -- "openai" --> OAC
    Registry -- "bedrock" --> BC
    Registry -- "azure" --> AZC
    Registry -- "ollama" --> OLC
```
Sources: [api/clients/__init__.py:5-30](), [api/config/generator.json:1-198]()

---

## Provider Implementations

### OpenAIClient
`OpenAIClient` is imported directly from the AdalFlow library. It serves as the primary implementation for OpenAI's API endpoints, supporting both text and multimodal inputs via the official `openai` Python SDK [api/clients/__init__.py:8-9]().

Sources: [api/clients/__init__.py:8-9](), [api/clients/litellm.py:8-14]()

### OpenRouterClient (SSE & Error Handling)
OpenRouter aggregates hundreds of models under a unified endpoint. `OpenRouterClient` interacts directly via `aiohttp` for asynchronous calls rather than using a dedicated vendor SDK [api/clients/openrouter.py:54-66]().

Key technical features:
*   **SSE Handling:** Implements asynchronous calls (`acall`) with non-streaming fallback and graceful error injection [api/clients/openrouter.py:140-175]().
*   **Input Conversion:** `convert_inputs_to_api_kwargs` transforms AdalFlow structures into OpenRouter's `/chat/completions` request payload, injecting custom headers like `X-Title` and `HTTP-Referer` [api/clients/openrouter.py:68-101](), [api/clients/openrouter.py:133-138]().
*   **Error Reporting:** If `OPENROUTER_API_KEY` is missing, it returns an async generator yielding a descriptive error message directly to the client stream [api/clients/openrouter.py:118-128]().

Sources: [api/clients/openrouter.py:20-178]()

### DashscopeClient (Thinking Models & Backoff)
Designed for Alibaba Cloud's Dashscope API (Qwen models), this client provides OpenAI compatibility with specialized adjustments for reasoning models like `deepseek-r1`.
*   **Backoff Retries:** Integrates the `backoff` decorator to automatically retry on rate limits and service errors [api/clients/dashscope.py:17-55]().
*   **Thinking Process Extraction:** Parses completions to extract final response text while filtering out internal chain-of-thought metadata [api/clients/dashscope.py:67-90]().
*   **Workspace Management:** Injects `workspace_id` into client configurations when provided [api/clients/dashscope.py:149-178]().

Sources: [api/clients/dashscope.py:105-201]()

### AzureAIClient
`AzureAIClient` is imported from `adalflow.components.model_client` [api/clients/__init__.py:6](). It provides an interface for Azure OpenAI Service, handling authentication and endpoint configuration specific to Azure deployments.

Sources: [api/clients/__init__.py:6]()

### BedrockClient & AnthropicBedrockClient
*   **BedrockClient:** Manages AWS Bedrock interactions using `boto3`. It handles AWS credential resolution (Access Key, Secret Key, Session Token, and Role ARN) and supports STS role assumption [api/clients/bedrock.py:111-149]().
*   **AnthropicBedrockClient:** A specialized client wrapper for executing Anthropic Claude models on AWS Bedrock with correct payload structuring [api/clients/anthropic.py:1-20]().

Sources: [api/clients/bedrock.py:18-157](), [api/clients/anthropic.py:1-20]()

### OllamaClient
The local model integration in `api/clients/ollama.py` patches AdalFlow's `OllamaClient` to support modern Ollama API features.
*   **Batch Embedding Patch:** Patches `OllamaClient.call` and `OllamaClient.acall` to support the `/api/embed` endpoint for batch processing [api/clients/ollama.py:64-76](), [api/clients/ollama.py:94-107]().
*   **Input Handling:** Extends `convert_inputs_to_api_kwargs` to toggle between `/api/generate` and `/api/chat` depending on the `generate` flag in `model_kwargs` [api/clients/ollama.py:16-46]().
*   **Ollama Docker Integration:** The `Dockerfile-ollama-local` builds a Docker image that includes Ollama, pre-pulls `nomic-embed-text` and `qwen3:1.7b` models, and starts the Ollama server alongside the DeepWiki application [Dockerfile-ollama-local:48-52](), [Dockerfile-ollama-local:93-95](). This enables a fully local, self-contained deployment of DeepWiki with Ollama [Ollama-instruction.md:81-110]().

Sources: [api/clients/ollama.py:1-126](), [Dockerfile-ollama-local:48-52](), [Dockerfile-ollama-local:93-95](), [Ollama-instruction.md:81-110]()

### LiteLLMClient
`LiteLLMClient` extends `OpenAIClient` to interface with a LiteLLM proxy instance. It defaults its base URL to `LITELLM_BASE_URL` (falling back to `http://localhost:4000/v1`) and handles API key injection [api/clients/litellm.py:8-69]().

Sources: [api/clients/litellm.py:8-69]()

---

## ChatStreamer Registry

Streaming response processing is managed through the `ChatStreamer` registry defined in `api/chat/_stream.py`, which decouples FastAPI routers from provider-specific chunk formats.

*   **Subclass Registration:** Uses `__init_subclass__` to automatically register implementations like `OllamaChatStreamer`, `OpenRouterChatStreamer`, and `OpenAIChatStreamer` via their `provider` string identifier [api/chat/_stream.py:29-38]().
*   **Stream Processing:** The `respond_stream` generator handles chunk iteration. For instance, `OllamaChatStreamer` strips `<think>` XML tags from streaming output [api/chat/_stream.py:89-97](), whereas `_OpenAICompatStreamer` extracts content deltas from `chunk.choices[0].delta.content` [api/chat/_stream.py:167-173]().

### System Flow: Chat Streamer Execution Mapping

The following diagram maps user prompt execution to the corresponding `ChatStreamer` subclasses in Code Entity Space.

**ChatStreamer Request Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PromptInput["User Prompt (Explain the RAG pipeline)"]
    end

    subgraph "CodeEntitySpace"
        StreamerCreate["ChatStreamer.create (api/chat/_stream.py)"]
        OllamaStreamer["OllamaChatStreamer.respond_stream (api/chat/_stream.py)"]
        OpenAIStreamer["OpenAIChatStreamer.respond_stream (api/chat/_stream.py)"]
        AzureStreamer["AzureChatStreamer.respond_stream (api/chat/_stream.py)"]
        OpenRouterStreamer["OpenRouterChatStreamer.respond_stream (api/chat/_stream.py)"]
        RouterCall["AsyncIterator[str] chunk consumption"]
    end

    PromptInput --> StreamerCreate
    StreamerCreate -- "provider=ollama" --> OllamaStreamer
    StreamerCreate -- "provider=openai" --> OpenAIStreamer
    StreamerCreate -- "provider=azure" --> AzureStreamer
    StreamerCreate -- "provider=openrouter" --> OpenRouterStreamer
    OllamaStreamer --> RouterCall
    OpenAIStreamer --> RouterCall
    AzureStreamer --> RouterCall
    OpenRouterStreamer --> RouterCall
```
Sources: [api/chat/_stream.py:29-55](), [api/chat/_stream.py:57-98](), [api/chat/_stream.py:137-175](), [api/chat/_stream.py:195-199](), [api/chat/_stream.py:100-135]()

---

## Configuration and Resolution

Model parameters, temperature settings, and default providers are defined in `api/config/generator.json` [api/config/generator.json:1-198]().

### Client Interaction Class Diagram

```mermaid
classDiagram
    class ModelClient {
        <<interface>>
        +call(api_kwargs, model_type)
        +acall(api_kwargs, model_type)
    }
    class OpenAIClient {
        +init_sync_client()
    }
    class OpenRouterClient {
        +acall()
        +convert_inputs_to_api_kwargs()
    }
    class DashscopeClient {
        +init_sync_client()
        +parse_chat_completion()
    }
    class AzureAIClient {
        +init_sync_client()
    }
    class OllamaClient {
        +acall()
        +convert_inputs_to_api_kwargs()
    }
    class ChatStreamer {
        <<abstract>>
        +_registry: dict
        +create(provider, model_config)
        +respond_stream(prompt)*
    }

    ModelClient <|-- OpenAIClient
    ModelClient <|-- OpenRouterClient
    ModelClient <|-- DashscopeClient
    ModelClient <|-- AzureAIClient
    ModelClient <|-- OllamaClient
    
    ChatStreamer <|-- OllamaChatStreamer
    ChatStreamer <|-- OpenRouterChatStreamer
    ChatStreamer <|-- _OpenAICompatStreamer

    class ConfigRegistry {
        +CLIENT_CLASSES: dict
        +get_model_config(provider, model)
    }

    ConfigRegistry --> ModelClient : "resolves & instantiates"
    ChatStreamer --> ModelClient : "uses for acall()"
```
Sources: [api/clients/__init__.py:1-30](), [api/chat/_stream.py:29-48](), [api/clients/openrouter.py:20-40](), [api/clients/ollama.py:1-126]()

### Provider Mapping Table

| Provider ID | Client Class | Source Implementation |
| :--- | :--- | :--- |
| `openai` | `OpenAIClient` | `adalflow.components.model_client` [api/clients/__init__.py:8]() |
| `openrouter` | `OpenRouterClient` | `api/clients/openrouter.py` [api/clients/openrouter.py:20]() |
| `dashscope` | `DashscopeClient` | `api/clients/dashscope.py` [api/clients/dashscope.py:105]() |
| `azure` | `AzureAIClient` | `adalflow.components.model_client` [api/clients/__init__.py:6]() |
| `bedrock` | `BedrockClient` | `api/clients/bedrock.py` [api/clients/bedrock.py:18]() |
| `ollama` | `OllamaClient` | `api/clients/ollama.py` (Patched) [api/clients/ollama.py:123-126]() |
| `litellm` | `LiteLLMClient` | `api/clients/litellm.py` [api/clients/litellm.py:8]() |

Sources: [api/clients/__init__.py:5-30](), [api/config/generator.json:1-198]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [postcss.config.mjs](postcss.config.mjs)
- [public/file.svg](public/file.svg)
- [public/globe.svg](public/globe.svg)
- [public/next.svg](public/next.svg)
- [public/vercel.svg](public/vercel.svg)
- [src/app/[owner]/[repo]/page.tsx](src/app/[owner]/[repo]/page.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/Ask.tsx](src/components/Ask.tsx)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



The DeepWiki-Open frontend is a modern web application built with **Next.js 15** [package.json:13](), utilizing the **App Router** architecture for file-based routing and server-side optimization. It features a responsive design and provides a seamless interface for repository analysis, wiki browsing, and interactive research.

The frontend serves as the total orchestration layer for the user experience, managing complex state for repository configuration, concurrent wiki page generation, and real-time WebSocket communication with the backend.

### UI to Code Entity Mapping (Core Views)

The following diagram bridges high-level UI concepts for primary navigation views to their respective implementations in the codebase.

**Primary UI to Code Entity Mapping**
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    Landing_Page["Landing Page"]
    Wiki_Generation_Page["Wiki Generation Page"]
    Config_Modal["Configuration Modal"]
    Model_Selector["Model Selection Modal"]
  end

  subgraph "Code_Entity_Space"
    Home["src/app/page.tsx"]
    RepoWiki["src/app/[owner]/[repo]/page.tsx"]
    ConfigComp["src/components/ConfigurationModal.tsx"]
    ModelModal["src/components/ModelSelectionModal.tsx"]
  end

  Landing_Page --- Home
  Wiki_Generation_Page --- RepoWiki
  Config_Modal --- ConfigComp
  Model_Selector --- ModelModal

  Home -->|Navigates_to| RepoWiki
  RepoWiki -->|Uses| ModelModal
  Home -->|Uses| ConfigComp
```
Sources: [src/app/page.tsx:1-13](), [src/app/[owner]/[repo]/page.tsx:4-9]()

### UI to Code Entity Mapping (Interactive & Derivative Features)

The following diagram maps interactive floating components and derivative content generation pages to their underlying React components and modules.

**Feature UI to Code Entity Mapping**
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    Floating_Chat_Ask["Floating Chat Ask"]
    Theme_Toggle["Theme Toggle"]
    Root_Layout["Root Layout"]
  end

  subgraph "Code_Entity_Space"
    AskComp["src/components/Ask.tsx"]
    ThemeToggle["src/components/theme-toggle.tsx"]
    RootLayout["src/app/layout.tsx"]
  end

  Floating_Chat_Ask --- AskComp
  Theme_Toggle --- ThemeToggle
  Root_Layout --- RootLayout

  RootLayout -->|Wraps| ThemeToggle
```
Sources: [src/components/Ask.tsx:1-15](), [src/app/[owner]/[repo]/page.tsx:8-10]()

### Core Architecture Components

#### 1. Routing & Layout
The application uses the Next.js App Router for dynamic file-system routing. Key route groups include the repository landing page [src/app/page.tsx:1-5](), the dynamic wiki view [src/app/[owner]/[repo]/page.tsx:2-10](), and derivative workshop/slides views. Global layouts handle theme providers and internationalization wrapping.

For details on each view and routing logic, see [Landing Page & Repository Input](#4.1) and [Wiki Generation Page](#4.2).
Sources: [src/app/page.tsx:1-5](), [src/app/[owner]/[repo]/page.tsx:2-10]()

#### 2. Design System & Theming
A custom aesthetic is implemented globally via CSS variables and utility classes. Theme management is handled by `next-themes` [package.json:15]() wrapped inside shared components like `ThemeToggle` [src/app/[owner]/[repo]/page.tsx:8-9]().

For details, see [UI Components & Theming](#4.5).
Sources: [package.json:15](), [src/app/[owner]/[repo]/page.tsx:8-9]()

#### 3. Shared UI Components & Internationalization
The frontend relies on a robust set of modular components including configuration modals and language providers [src/app/page.tsx:14-15](). Internationalization is powered by custom providers supporting multi-locale translations [package.json:14]().

For details, see [Ask, Deep Research & Codemap Feature](#4.3), [Workshop & Slides Generation](#4.4), and [Internationalization (i18n)](#4.6).
Sources: [src/app/page.tsx:14-15](), [package.json:14]()

### Frontend Feature Modules

The frontend architecture is divided into the following major areas covered by child pages:

| Section | Topic | Key Files & Modules |
| :--- | :--- | :--- |
| **4.1** | [Landing Page & Repository Input](#4.1) | `src/app/page.tsx`, `useProcessedProjects`, `ProcessedProjects` |
| **4.2** | [Wiki Generation Page](#4.2) | `src/app/[owner]/[repo]/page.tsx`, `WikiTreeView`, SSE subscription |
| **4.3** | [Ask, Deep Research & Codemap Feature](#4.3) | `src/components/Ask.tsx`, WebSocket chat, research agentic loop |
| **4.4** | [Workshop & Slides Generation](#4.4) | Workshop/Slides views, `createChatWebSocket` |
| **4.5** | [UI Components & Theming](#4.5) | `Mermaid`, `Markdown`, `ConfigurationModal`, `theme-toggle.tsx` |
| **4.6** | [Internationalization (i18n)](#4.6) | `LanguageContext`, `src/messages/`, `src/i18n.ts` |

Sources: [src/app/page.tsx:1-15](), [src/app/[owner]/[repo]/page.tsx:1-22](), [src/components/Ask.tsx:1-25]()

### Technical Stack Summary

| Category | Technology | Version / Details |
| :--- | :--- | :--- |
| **Framework** | Next.js App Router | Next.js 15.5.28, React 19 [package.json:13, 16]() |
| **Styling** | Tailwind CSS 4 | Custom CSS variables & design system [package.json:29]() |
| **Visualization** | Mermaid.js & svg-pan-zoom | Client-side diagram rendering [package.json:12, 25]() |
| **Markdown** | react-markdown, remark-gfm, rehype-raw | GFM, Math, and raw HTML parsing [package.json:18, 22, 23]() |
| **Theme Management** | next-themes | System/dark/light theme support [package.json:15]() |

Sources: [package.json:11-25]()

---

# Page: Landing Page & Repository Input

# Landing Page & Repository Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/[owner]/[repo]/page.tsx](src/app/[owner]/[repo]/page.tsx)
- [src/app/api/wiki/projects/route.ts](src/app/api/wiki/projects/route.ts)
- [src/app/page.tsx](src/app/page.tsx)
- [src/app/wiki/projects/page.tsx](src/app/wiki/projects/page.tsx)
- [src/components/Ask.tsx](src/components/Ask.tsx)
- [src/components/ProcessedProjects.tsx](src/components/ProcessedProjects.tsx)
- [src/hooks/useProcessedProjects.ts](src/hooks/useProcessedProjects.ts)
- [src/types/repoinfo.tsx](src/types/repoinfo.tsx)
- [src/types/wiki/wikipage.tsx](src/types/wiki/wikipage.tsx)
- [src/types/wiki/wikistructure.tsx](src/types/wiki/wikistructure.tsx)
- [src/utils/getRepoUrl.tsx](src/utils/getRepoUrl.tsx)
- [src/utils/urlDecoder.tsx](src/utils/urlDecoder.tsx)

</details>



## Purpose and Scope

The landing page (`src/app/page.tsx`) serves as the primary entry point for DeepWiki-Open, providing the interactive user interface for repository submission, platform detection, and initial configuration. It manages the conversion of raw repository URLs, short-hand strings, or local filesystem paths into structured repository entities ready for wiki generation. It leverages browser `localStorage` caching via `REPO_CONFIG_CACHE_KEY`, handles authentication handshakes, and integrates project tracking hooks (`useProcessedProjects`) to display recently processed repositories and active generation tasks.

Sources: `[src/app/page.tsx:1-625]()`, `[src/hooks/useProcessedProjects.ts:1-53]()`

---

## Repository Input & Platform Detection

The core logic for parsing user input resides in `parseRepositoryInput` within `src/app/page.tsx`. This function evaluates input strings to determine whether an input points to a cloud-hosted repository (GitHub, GitLab, Bitbucket) or a local file system path.

### Input Parsing Logic
The system evaluates input strings against several pattern matchers:
1.  **Cloud URLs**: Processed via `extractUrlDomain` and `extractUrlPath` in `src/utils/urlDecoder.tsx` to isolate the owner, repository name, and host domain `[src/app/page.tsx:177-240]()`, `[src/utils/urlDecoder.tsx:1-19]()`.
2.  **Short-hand Notation**: `owner/repo` strings which default to GitHub.
3.  **Local Paths**: Windows absolute paths (e.g., `C:\path`) detected via Windows path matchers, as well as Unix-style absolute/relative paths.

### Navigation & Action
The `handleGenerateWiki` function validates the parsed output, incorporates optional authentication codes, and routes the user to the dynamic wiki route `/[owner]/[repo]` with serialized query parameters such as `provider`, `model`, `language`, and file filter options.

| Input Type | Detected Platform | Resulting `type` |
| :--- | :--- | :--- |
| `https://github.com/org/repo` | GitHub | `github` |
| `https://gitlab.com/org/repo` | GitLab | `gitlab` |
| `https://bitbucket.org/org/repo` | Bitbucket | `bitbucket` |
| `C:\projects\my-app` | Local | `local` |

Title: "Repository Input Resolution Flow (Natural Language Space to Code Entity Space)"
```mermaid
graph TD
  UserInputString["User Repository Input String (Natural Language Space)"] --> parseRepositoryInput["parseRepositoryInput(input)"]
  parseRepositoryInput --> extractUrlDomain["extractUrlDomain(input)"]
  parseRepositoryInput --> extractUrlPath["extractUrlPath(input)"]
  extractUrlDomain --> PlatformCheck["Platform Host Determination"]
  extractUrlPath --> OwnerRepoExtraction["Owner & Repository Extraction"]
  PlatformCheck --> RouterNav["router.push('/[owner]/[repo]')"]
  OwnerRepoExtraction --> RouterNav
```
Sources: `[src/app/page.tsx:177-240]()`, `[src/utils/urlDecoder.tsx:1-19]()`

---

## Configuration & Cache Management

DeepWiki-Open utilizes browser `localStorage` to persist user configurations on a per-repository basis, restoring preferred models, excluded directories, and language settings upon return visits.

### `loadConfigFromCache`
When the repository input changes via `handleRepositoryInputChange` `[src/app/page.tsx:108-116]()` or when the component mounts `[src/app/page.tsx:118-122]()`, `loadConfigFromCache` queries `localStorage` `[src/app/page.tsx:80-85]()`.

*   **Cache Key**: `REPO_CONFIG_CACHE_KEY` (`deepwikiRepoConfigCache`) `[src/app/page.tsx:80]()`.
*   **Payload Schema**: A JSON map keyed by trimmed repository URLs containing configuration fields like `provider`, `model`, `excludedDirs`, `includedDirs`, and `isComprehensiveView` `[src/app/page.tsx:87-101]()`.

### Authentication Handshake
Before generation, the page performs an authentication handshake via `fetchAuthStatus` `[src/app/page.tsx:154-174]()`.
1.  Invokes `GET /api/auth/status` `[src/app/page.tsx:158]()`, which proxies requests to the backend server's `/auth/status` endpoint.
2.  If `auth_required` is true, the `authRequired` state flag is set, prompting the user for an `authCode` `[src/app/page.tsx:163]()`.
3.  The authentication token is validated during the generation flow via `/api/auth/validate`.

Title: "Auth and Config Data Flow"
```mermaid
sequenceDiagram
    participant Home as "Home (src/app/page.tsx)"
    participant Proxy as "Next.js API (/api/auth/status)"
    participant LocalStorage as "localStorage (REPO_CONFIG_CACHE_KEY)"
    participant BackendAPI as "Backend (/auth/status)"

    Home->>Proxy: "GET /api/auth/status"
    Proxy->>BackendAPI: "GET /auth/status"
    BackendAPI-->>Proxy: "{auth_required: boolean}"
    Proxy-->>Home: "{auth_required: boolean}"
    Home->>Home: "setAuthRequired(auth_required)"
    
    Home->>Home: "handleRepositoryInputChange(newRepoUrl)"
    Home->>LocalStorage: "getItem(REPO_CONFIG_CACHE_KEY)"
    LocalStorage-->>Home: "CachedConfigJson"
    Home->>Home: "setSelectedLanguage() / setModel() / setExcludedDirs()"
```
Sources: `[src/app/page.tsx:80-122]()`, `[src/app/page.tsx:154-174]()`

---

## Configuration Modals & State Management

The landing page integrates specialized modal dialogs to capture user preferences and credentials.

*   **ConfigurationModal**: Manages repository-specific settings such as `Wiki Language`, `Wiki Type` (Comprehensive vs Concise), and `File Filter` criteria (included/excluded directories and files) `[src/app/page.tsx:9, 131-137]()`.
*   **ModelSelectionModal**: Controls LLM provider and model selection state, exposing settings for `provider`, `model`, and `customModel` `[src/app/page.tsx:125-129]()`.
*   **Token Management**: Captures access tokens for private repositories via the `accessToken` state, propagating them as search parameters to the generation page `[src/app/page.tsx:138]()`.

Sources: `[src/app/page.tsx:9]()`, `[src/app/page.tsx:125-138]()`

---

## Landing Page Visuals & Interactive Demos

The landing page includes interactive Mermaid.js diagrams driven by the `Mermaid` component `[src/app/page.tsx:8]()` to demonstrate application workflows.

*   **DEMO_FLOW_CHART**: A `graph TD` flow mapping the transition from a `CodeRepository` input to generated components like architecture diagrams and data flows `[src/app/page.tsx:17-29]()`.
*   **DEMO_SEQUENCE_CHART**: A `sequenceDiagram` detailing interactions between the `User`, `DeepWiki`, and `GitHub` `[src/app/page.tsx:31-43]()`.

Sources: `[src/app/page.tsx:17-43]()`, `[src/app/page.tsx:8]()`

---

## Processed Projects & Task Management

The `ProcessedProjects` component lists recently analyzed repositories and active generation tasks, shared between the home page and the dedicated `/wiki/projects` route `[src/app/page.tsx:10, 48]()`, `[src/app/wiki/projects/page.tsx:7-19]()`.

*   **useProcessedProjects Hook**: Encapsulates project retrieval logic by calling `listWikiTasks` `[src/utils/wikiTask.ts]()`, merging completed project caches and in-progress tasks `[src/hooks/useProcessedProjects.ts:1-53]()`.
*   **API Route Proxy**: Communicates with the backend via Next.js API routes in `[src/app/api/wiki/projects/route.ts:38-73]()`, forwarding GET and DELETE operations to the Python backend endpoints `/api/processed_projects` and `/api/wiki_cache` `[src/app/api/wiki/projects/route.ts:35-36]()`.
*   **Project Management**: Supports client-side search filtering across owner, repo, and project names `[src/components/ProcessedProjects.tsx:94-108]()`, alongside cache deletion via `DELETE /api/wiki/projects` `[src/components/ProcessedProjects.tsx:114-138]()`.

Title: "Project Data Mapping and Code Entity Architecture (Natural Language to Code Entity Space)"
```mermaid
classDiagram
    class ProcessedProject {
        +string id
        +string owner
        +string repo
        +string name
        +string repo_type
        +number submittedAt
        +string language
        +string status
    }
    class useProcessedProjects {
        +projects: ProcessedProject[]
        +isLoading: boolean
        +error: string
    }
    class ProcessedProjectsComponent {
        +searchQuery: string
        +viewMode: string
        +handleDelete()
    }
    class ProjectsRoute {
        +GET()
        +DELETE()
    }
    class listWikiTasks {
        <<utility>>
    }
    ProcessedProject <|-- ApiProcessedProject : "API response type"
    useProcessedProjects --> listWikiTasks : "Calls listWikiTasks()"
    ProcessedProjectsComponent --> useProcessedProjects : "Invokes useProcessedProjects()"
    useProcessedProjects --> ProjectsRoute : "Requests /api/wiki/projects"
    ProjectsRoute --> PYTHON_BACKEND_URL : "Proxies to FastAPI backend"
```
Sources: `[src/hooks/useProcessedProjects.ts:1-53]()`, `[src/components/ProcessedProjects.tsx:1-287]()`, `[src/app/api/wiki/projects/route.ts:1-104]()`, `[src/app/wiki/projects/page.tsx:1-19]()`

---

# Page: Wiki Generation Page

# Wiki Generation Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/[owner]/[repo]/page.tsx](src/app/[owner]/[repo]/page.tsx)
- [src/app/api/wiki/tasks/[task_id]/route.ts](src/app/api/wiki/tasks/[task_id]/route.ts)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/Ask.tsx](src/components/Ask.tsx)
- [src/components/Markdown.tsx](src/components/Markdown.tsx)
- [src/components/WikiTreeView.tsx](src/components/WikiTreeView.tsx)
- [src/components/WikiTypeSelector.tsx](src/components/WikiTypeSelector.tsx)

</details>



## Purpose and Scope

The Wiki Generation Page (`src/app/[owner]/[repo]/page.tsx`) serves as the primary technical interface for repository analysis, task-based documentation generation, and real-time rendering. It orchestrates an asynchronous lifecycle where a raw repository is indexed and transformed into a multi-page technical wiki, monitored via Server-Sent Events (SSE), and interactively queried through integrated chat and codemap modules.

Sources: [src/app/[owner]/[repo]/page.tsx:101-1215]()

---

## Repository Wiki Lifecycle

The generation process is managed by `RepoWikiPage` in `src/app/[owner]/[repo]/page.tsx`. This component relies on backend-driven asyncio tasks where the backend handles indexing and generation while the browser manages submission and progress monitoring [src/app/[owner]/[repo]/page.tsx:101-188]().

### 1. Task Submission
The lifecycle begins by extracting repository parameters, access tokens, local paths, and model configurations from route and search parameters [src/app/[owner]/[repo]/page.tsx:107-134](). The client invokes `submitWikiTask`, transmitting a `WikiTaskSubmitRequest` to the backend [src/utils/wikiTask.ts:98-111](). The request is deduplicated per repository; if an active task exists, the client joins it, receiving a `WikiTaskSubmitResult` with `joined: true` or `from_cache: true` [src/utils/wikiTask.ts:35-41]().

### 2. Progress Tracking via Server-Sent Events (SSE)
Upon obtaining a `task_id`, the frontend calls `subscribeWikiTask`, which opens an `EventSource` connection proxied through `src/app/api/wiki/tasks/[task_id]/stream/route.ts` [src/app/api/wiki/tasks/[task_id]/stream/route.ts:5-40](). The backend emits event streams:
*   **`progress`**: Delivers a `WikiTaskStatusDto` payload updating `generationProgress`, driving progress indicators and processing metrics [src/app/[owner]/[repo]/page.tsx:165-171]().
*   **`done`**: Finalizes the stream, closes the `EventSource`, and provides the complete `WikiTaskStatusDto` with `wiki_structure` [src/utils/wikiTask.ts:165-169]().
*   **`error`**: Handles explicit server errors or connection losses via error handlers [src/utils/wikiTask.ts:80-84]().

### 3. Task Structure and Content Rendering
The returned `wiki_structure` provides the blueprint for documentation rendering [src/utils/wikiTask.ts:52-59](). It contains sections and page objects (`WikiPage`) carrying `filePaths`, `importance` designations, and related page links [src/app/[owner]/[repo]/page.tsx:32-42]().

**Wiki Generation Task Flow**

```mermaid
sequenceDiagram
    participant RepoWikiPage as "RepoWikiPage"
    participant NextApi as "NextApiRouteStream"
    participant FastAPI as "BackendTaskRegistry"

    RepoWikiPage->>NextApi: "submitWikiTask()"
    NextApi->>FastAPI: "POST /wiki/tasks"
    FastAPI-->>RepoWikiPage: "WikiTaskSubmitResult"
    
    RepoWikiPage->>NextApi: "subscribeWikiTask(taskId)"
    NextApi->>FastAPI: "GET /wiki/tasks/[id]/stream"
    
    FastAPI-->>RepoWikiPage: "event: progress"
    FastAPI-->>RepoWikiPage: "event: done"
    
    Note over RepoWikiPage: "Render Wiki via WikiTreeView"
```
Sources: [src/app/[owner]/[repo]/page.tsx:32-42](), [src/app/[owner]/[repo]/page.tsx:107-167](), [src/app/api/wiki/tasks/[task_id]/stream/route.ts:5-40](), [src/utils/wikiTask.ts:35-188]()

---

## Generation Modes: Comprehensive vs. Concise

Users can choose between two documentation generation strategies via `WikiTypeSelector` [src/components/WikiTypeSelector.tsx:12-78](). This choice is mapped to the `comprehensive` boolean flag in `WikiTaskSubmitRequest` [src/utils/wikiTask.ts:19-33]().

| Feature | Comprehensive Mode | Concise Mode |
| :--- | :--- | :--- |
| **Strategy** | Detailed wiki with structured sections and comprehensive file coverage | Simplified wiki targeting essential components and fewer pages |
| **Visual Icon** | `FaBookOpen` [src/components/WikiTypeSelector.tsx:34]() | `FaList` [src/components/WikiTypeSelector.tsx:59]() |
| **Cache Key Suffix** | `_comprehensive` [src/app/[owner]/[repo]/page.tsx:98]() | `_concise` [src/app/[owner]/[repo]/page.tsx:98]() |
| **Component** | `WikiTypeSelector` [src/components/WikiTypeSelector.tsx]() | `WikiTypeSelector` [src/components/WikiTypeSelector.tsx]() |

Sources: [src/app/[owner]/[repo]/page.tsx:97-99](), [src/components/WikiTypeSelector.tsx:12-78](), [src/utils/wikiTask.ts:19-33]()

---

## Two-Tier Caching System

To minimize expensive LLM generation calls, DeepWiki-Open utilizes a two-tier caching architecture:

1.  **Frontend Client Cache (`LocalStorage`)**: Cached via `getCacheKey()`, which constructs keys incorporating `repoType`, `owner`, `repo`, `language`, and generation mode (`comprehensive` vs `concise`) [src/app/[owner]/[repo]/page.tsx:97-99](). Initial landing configurations are similarly restored via `loadConfigFromCache()` [src/app/page.tsx:82-106]().
2.  **Backend Persistence Cache**: Managed on the server file system or database. When `submitWikiTask` is processed, the backend verifies if a valid index and wiki structure already exist, returning `from_cache: true` in the `WikiTaskSubmitResult` to bypass redundant generation loops [src/utils/wikiTask.ts:35-41]().

Sources: [src/app/[owner]/[repo]/page.tsx:97-99](), [src/app/page.tsx:82-106](), [src/utils/wikiTask.ts:35-41]()

---

## Navigation and UI Components

### WikiTreeView
The `WikiTreeView` component transforms `WikiStructure` into a hierarchical, collapsible sidebar navigation tree [src/components/WikiTreeView.tsx:35-182]().
*   **Importance Markers**: Page items display color-coded indicators reflecting their computed `importance` (`high`: `#9b7cb9`, `medium`: `#d7c4bb`, `low`: `#e8927c`) [src/components/WikiTreeView.tsx:109-115]().
*   **Recursive Section Rendering**: `renderSection()` processes nested subsections and pages recursively with expandable section headers [src/components/WikiTreeView.tsx:67-130]().
*   **Flat List Fallback**: If structural metadata is absent, it falls back to a flat sorted list of pages [src/components/WikiTreeView.tsx:133-164]().

### ModelSelectionModal Refresh Flow
`ModelSelectionModal` allows runtime changes to provider, model, and filtering configurations:
*   **State Propagation**: Modifications update state hooks within `RepoWikiPage` (such as `setSelectedProviderState` and `setSelectedModelState`) [src/app/[owner]/[repo]/page.tsx:173-174]().
*   **Parameter Scope**: File filtering parameters (`excluded_dirs`, `excluded_files`, `included_dirs`, `included_files`) are resubmitted to adjust indexing parameters [src/utils/wikiTask.ts:29-32]().

**UI Entity Relationship**

```mermaid
classDiagram
    class RepoWikiPage {
        +WikiTaskStatusDto generationProgress
        +WikiStructure wikiStructure
        +submitWikiTask()
        +subscribeWikiTask()
        +setSelectedProviderState()
        +setSelectedModelState()
    }
    class WikiTreeView {
        +WikiStructure wikiStructure
        +onPageSelect(pageId)
        +renderSection(sectionId)
    }
    class WikiTypeSelector {
        +boolean isComprehensiveView
        +setIsComprehensiveView()
    }
    class ModelSelectionModal {
        +onModelSelect()
    }

    RepoWikiPage *-- WikiTreeView : "renders"
    RepoWikiPage o-- WikiTaskStatusDto : "tracks"
    RepoWikiPage *-- WikiTypeSelector : "configures"
    RepoWikiPage *-- ModelSelectionModal : "modifies"
    WikiTreeView --> RepoWikiPage : "selects pageId"
    ModelSelectionModal --> RepoWikiPage : "updates config"
```
Sources: [src/app/[owner]/[repo]/page.tsx:167-176](), [src/components/WikiTreeView.tsx:35-49](), [src/utils/wikiTask.ts:29-78]()

---

## Ask & Codemap Integration

The page integrates the `Ask` component [src/components/Ask.tsx:110-120](), providing conversational querying across three distinct modes:
*   **Fast**: Direct retrieval-augmented chat using `createChatWebSocket` [src/components/Ask.tsx:38](), [src/utils/websocketClient.ts:13]().
*   **Deep Research**: Autonomous multi-step investigation loop tracking progress through `researchStages` [src/components/Ask.tsx:39, 61-66]().
*   **Codemap**: Structured code-mapped explanation pipelines initialized via `createCodemapWebSocket` [src/utils/websocketClient.ts:16]() and rendered using `CodeMap` [src/components/Ask.tsx:6]().

**Natural Language to Code Entity Space: Wiki and Query Flow**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserWikiReq["UserRequestComprehensiveWiki"]
        UserPrompt["UserAskQueryOrResearch"]
    end

    subgraph "CodeEntitySpace"
        RepoWikiPage["RepoWikiPage"]
        SubmitTask["submitWikiTask()"]
        AskComp["Ask"]
        ChatWS["createChatWebSocket()"]
    end

    UserWikiReq --> RepoWikiPage
    RepoWikiPage --> SubmitTask
    UserPrompt --> AskComp
    AskComp --> ChatWS
```
Sources: [src/app/[owner]/[repo]/page.tsx:101-188](), [src/components/Ask.tsx:110-120](), [src/utils/websocketClient.ts:13-21](), [src/utils/wikiTask.ts:98-111]()

**Natural Language to Code Entity Space: Task and SSE Management**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TaskProgress["UserObservesGenerationProgress"]
        SelectView["ToggleComprehensiveOrConcise"]
    end

    subgraph "CodeEntitySpace"
        SubscribeTask["subscribeWikiTask()"]
        EventSourceHandler["EventSourceRouteStream"]
        GetCacheKey["getCacheKey()"]
        TreeView["WikiTreeView"]
    end

    SelectView --> GetCacheKey
    TaskProgress --> SubscribeTask
    SubscribeTask --> EventSourceHandler
    EventSourceHandler --> TreeView
```
Sources: [src/app/[owner]/[repo]/page.tsx:97-99](), [src/app/api/wiki/tasks/[task_id]/stream/route.ts:5-40](), [src/components/WikiTreeView.tsx:35-49]()

---

# Page: Ask, Deep Research & Codemap Feature

# Ask, Deep Research & Codemap Feature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/chat/_prompts.py](api/chat/_prompts.py)
- [api/schemas/chat.py](api/schemas/chat.py)
- [src/app/[owner]/[repo]/page.tsx](src/app/[owner]/[repo]/page.tsx)
- [src/app/api/chat/stream/route.ts](src/app/api/chat/stream/route.ts)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/Ask.tsx](src/components/Ask.tsx)
- [src/utils/websocketClient.ts](src/utils/websocketClient.ts)
- [tests/api/test_api.py](tests/api/test_api.py)

</details>



The purpose of this page is to document the **Ask** component (`[src/components/Ask.tsx:110-120]()`), which provides an interactive, RAG-powered chat interface allowing users to query repository codebases. It supports three distinct operation modes: **Fast** (standard Q&A), **Deep Research** (an agentic loop for exhaustive investigation), and **Codemap** (structured, multi-phase code navigation and explanation grounded in source code citations).

---

## Architecture & Data Flow

The feature is implemented in `[src/components/Ask.tsx:110-120]()` as a floating UI component communicating with the FastAPI backend via WebSockets (`[src/utils/websocketClient.ts:64-96]()` and `[src/utils/websocketClient.ts:173-216]()`). This architecture enables real-time token streaming, multi-turn conversation memory, and asynchronous processing for heavy research tasks.

### Component Interaction Diagram
This diagram bridges the Natural Language Space (UI interactions) to the Code Entity Space (backend routers and services).

```mermaid
%% Component Interaction Diagram
graph TD
    subgraph "Natural_Language_Space"
        UserQuery["UserQueryInput"] --> AskUI["AskComponent (src/components/Ask.tsx)"]
    end

    subgraph "Code_Entity_Space"
        AskUI --> WsClient["websocketClient.ts:createChatWebSocket"]
        AskUI --> CodemapWs["websocketClient.ts:createCodemapWebSocket"]
        WsClient --> ChatRouter["api/routers/chat.py:handle_websocket_chat"]
        CodemapWs --> CodemapRouter["api/routers/codemap.py:handle_websocket_codemap"]
        ChatRouter --> ResearchService["api/services/research.py:research_chat"]
        CodemapRouter --> CodemapService["api/services/codemap.py:codemap_service"]
        ResearchService --> RagEngine["api/rag/rag.py:RAG"]
        CodemapService --> RagEngine
    end
```
Sources: `[src/components/Ask.tsx:110-120]()`, `[src/utils/websocketClient.ts:64-96]()`, `[src/utils/websocketClient.ts:173-216]()`, `[api/services/codemap.py:47-68]()`.

---

## Chat Modes & Selection

The chat interface incorporates a mode selector defined by the `ChatMode` type and the `MODES` configuration array (`[src/components/Ask.tsx:35-41]()`):

1.  **Fast (`fast`)**: Standard responsive query handled via `createChatWebSocket` (`[src/utils/websocketClient.ts:64-69]()`).
2.  **Deep Research (`deep_research`)**: Iterative agentic research loop that queries the repository across multiple refinement stages (`[src/components/Ask.tsx:39]()`, `[api/schemas/chat.py:21-25]()`).
3.  **Codemap (`codemap`)**: Source-grounded structural explanation invoked via `createCodemapWebSocket` (`[src/utils/websocketClient.ts:173-176]()`).

Sources: `[src/components/Ask.tsx:35-41]()`, `[src/utils/websocketClient.ts:43-54]()`, `[api/schemas/chat.py:15-25]()`.

---

## Deep Research Agentic Loop

Deep Research executes an iterative investigation where the LLM plans, inspects codebase context, and evaluates findings across iterations.

### Research Stage Structure
Incoming WebSocket streams are parsed into `ResearchStage` objects (`[src/components/Ask.tsx:61-66]()`):

| Property | Type | Description |
| :--- | :--- | :--- |
| `title` | `string` | Header descriptor of the active research phase. |
| `content` | `string` | Markdown-formatted findings body. |
| `iteration` | `number` | Current 1-based loop counter. |
| `type` | `'plan' \| 'update' \| 'conclusion'` | Functional stage category within the research loop. |

### Navigation & State Persistence
Completed interactions are committed to `ConversationTurn` logs (`[src/components/Ask.tsx:71-92]()`). For deep research turns, `ChatTurn` preserves `researchStages` arrays and a `stageIndex` to let users switch between intermediate investigation steps (`[src/components/Ask.tsx:71-81]()`).

Sources: `[src/components/Ask.tsx:61-82]()`, `[api/schemas/chat.py:21-25]()`.

---

## Codemap Feature & Source Grounding

The Codemap subsystem generates structured multi-section guides with code citations (`[api/services/codemap.py:1-12]()`).

### Codemap Entity Mapping
This diagram bridges the Natural Language Space (User How-To query) to the Code Entity Space (Codemap backend services and citation grounding functions).

```mermaid
%% Codemap Entity Mapping
graph LR
    subgraph "Natural_Language_Space"
        UserNL["UserHowToQuestion"] --> AskComp["AskComponent (src/components/Ask.tsx)"]
    end

    subgraph "Code_Entity_Space"
        AskComp --> CodemapReq["websocketClient.ts:CodemapRequest"]
        CodemapReq --> CodemapSvc["api/services/codemap.py:codemap_service"]
        CodemapSvc --> ExtractJson["api/services/codemap.py:_extract_json"]
        ExtractJson --> GroundCitations["api/services/codemap.py:_ground_citations"]
        GroundCitations --> LocateSnippet["api/services/codemap.py:_locate_snippet"]
    end
```
Sources: `[src/utils/websocketClient.ts:140-150]()`, `[api/services/codemap.py:47-127]()`, `[api/services/codemap.py:164-184]()`.

### Pipeline Execution
1.  **Skeleton Phase**: The LLM analyzes codebase retrieval chunks to structure sections, steps, and target code snippets (`[api/services/codemap.py:6-7]()`). This phase uses the `CODEMAP_SKELETON_PROMPT` (`[api/prompts.py]()`).
2.  **Enrichment & Grounding**: `_ground_citations` verifies and anchors snippets against true file paths using `_locate_snippet` (`[api/services/codemap.py:164-184]()`). This phase uses the `CODEMAP_ENRICH_PROMPT` (`[api/prompts.py]()`).
3.  **NDJSON Streaming**: Events (`phase`, `codemap`, `error`, `done`) are streamed over WebSocket (`[src/utils/websocketClient.ts:155-160]()`) and buffered via `flush` (`[src/utils/websocketClient.ts:180-202]()`).

Sources: `[api/services/codemap.py:1-187]()`, `[src/utils/websocketClient.ts:152-216]()`.

---

## Technical Implementation Details

### State Management & Components
-   **Unified Conversation Log**: `ConversationTurn` handles both `ChatTurn` and `CodemapTurn` entries to preserve chronological message history (`[src/components/Ask.tsx:71-92]()`).
-   **Code Viewer Integration**: Cited code references trigger `onOpenCodeViewer` callbacks to display exact file contexts in an external panel (`[src/components/Ask.tsx:103-104]()`). The `CodeViewer` component is imported in `[src/app/[owner]/[repo]/page.tsx:5]()` and renders the selected code.
-   **Model Selection Modal**: Users can swap inference providers or model configurations mid-session via `ModelSelectionModal` (`[src/components/Ask.tsx:11]()`, `[src/components/Ask.tsx:136-141]()`).

### WebSocket Lifecycle & Utilities
-   **URL Resolution**: `getWsBase` (`[src/utils/websocketClient.ts:18-30]()`) dynamically parses `NEXT_PUBLIC_WS_BASE_URL` or derives endpoints from the current browser host and `NEXT_PUBLIC_API_PORT`.
-   **Cleanup**: Unmounting components trigger `closeWebSocket` to prevent connection leaks (`[src/utils/websocketClient.ts:102-106]()`).

Sources: `[src/components/Ask.tsx:11-141]()`, `[src/utils/websocketClient.ts:18-106]()`, `[src/app/[owner]/[repo]/page.tsx:5-5]()`.

---

# Page: Workshop & Slides Generation

# Workshop & Slides Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/chat/_prompts.py](api/chat/_prompts.py)
- [api/schemas/chat.py](api/schemas/chat.py)
- [src/app/[owner]/[repo]/slides/page.tsx](src/app/[owner]/[repo]/slides/page.tsx)
- [src/app/[owner]/[repo]/workshop/page.tsx](src/app/[owner]/[repo]/workshop/page.tsx)
- [src/utils/websocketClient.ts](src/utils/websocketClient.ts)
- [tests/api/test_api.py](tests/api/test_api.py)

</details>



The Workshop and Slides generation features provide derivative educational and presentation content based on the primary repository wiki. These modules leverage the existing wiki cache to provide context to Large Language Models (LLMs), transforming technical documentation into structured tutorials and interactive HTML slide decks.

Sources: [src/app/[owner]/[repo]/workshop/page.tsx:39-41](), [src/app/[owner]/[repo]/slides/page.tsx:45-45]()

## Workshop Generation

The `WorkshopPage` component is responsible for generating a Markdown-based tutorial. This tutorial typically includes project overviews, step-by-step guides, exercises, and solutions derived from the repository's codebase and generated wiki pages [src/app/[owner]/[repo]/workshop/page.tsx:39-41]().

### Implementation Details

The generation process begins by attempting to fetch cached wiki data from the backend via the `/api/wiki_cache` endpoint [src/app/[owner]/[repo]/workshop/page.tsx:113-121](). If valid cache data (structure and generated pages) is found, the component aggregates this content into a single context string [src/app/[owner]/[repo]/workshop/page.tsx:167-174]().

To prevent exceeding LLM context windows, the component implements a **context truncation strategy**:
1. It first includes high-importance pages [src/app/[owner]/[repo]/workshop/page.tsx:180-189]().
2. It then adds medium and low importance pages only if the total content length is below a `maxContentLength` threshold of approximately 30,000 characters [src/app/[owner]/[repo]/workshop/page.tsx:177-177]().

```mermaid
sequenceDiagram
    participant W as "WorkshopPage"
    participant API as "FastAPI"
    participant WS as "WebSocket"
    participant LLM as "LLM"

    W->>API: "GET /api/wiki_cache (owner, repo, lang)"
    API-->>W: "Return WikiCacheData"
    W->>W: "Truncate content to ~30k chars"
    W->>WS: "createChatWebSocket(ChatCompletionRequest)"
    WS->>LLM: "Stream prompt (Wiki Context + Workshop Instructions)"
    LLM-->>WS: "Markdown Stream"
    WS-->>W: "onMessage(chunk)"
    W->>W: "Render via Markdown component"
```
Sources: [src/app/[owner]/[repo]/workshop/page.tsx:113-142](), [src/app/[owner]/[repo]/workshop/page.tsx:175-200](), [src/utils/websocketClient.ts:64-96]()

### Natural Language to Code Entity Mapping: Workshop Generation

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ProjectTutorialRequest"]
        B["HighImportancePagesSelection"]
        C["TokenLimitConstraint"]
    end

    subgraph "CodeEntitySpace"
        D["WorkshopPage"]
        E["fetchCachedWikiContent"]
        F["maxContentLength"]
        G["createChatWebSocket"]
    end

    A --> D
    B --> E
    C --> F
    D --> E
    E --> G
```
Sources: [src/app/[owner]/[repo]/workshop/page.tsx:39-41](), [src/app/[owner]/[repo]/workshop/page.tsx:113-142](), [src/app/[owner]/[repo]/workshop/page.tsx:177-177](), [src/utils/websocketClient.ts:64-96]()

## Slides Generation

The `SlidesPage` component generates a presentation deck. Unlike the workshop, slides are generated via a structured process to ensure a valid layout for the UI to render individual slide cards [src/app/[owner]/[repo]/slides/page.tsx:45-45]().

### Structure and Rendering
1. **Context Assembly**: Similar to the workshop, it fetches `WikiCacheData` [src/app/[owner]/[repo]/slides/page.tsx:122-138]() and truncates it to fit the model's context window [src/app/[owner]/[repo]/slides/page.tsx:187-187]().
2. **Structured Output**: The LLM is prompted to return content that can be parsed into the `Slide` interface, containing `title`, `content` (Markdown), and `html` (preview) for each slide [src/app/[owner]/[repo]/slides/page.tsx:38-43]().

The frontend provides an interactive presentation mode where users can navigate slides using keyboard arrows or UI buttons [src/app/[owner]/[repo]/slides/page.tsx:85-88]().

Sources: [src/app/[owner]/[repo]/slides/page.tsx:38-43](), [src/app/[owner]/[repo]/slides/page.tsx:85-88](), [src/app/[owner]/[repo]/slides/page.tsx:122-138](), [src/app/[owner]/[repo]/slides/page.tsx:187-187]()

## Communication Infrastructure

The `createChatWebSocket` utility is the primary engine for streaming these derivative contents. It transitions the application from standard HTTP requests to persistent bidirectional communication.

### WebSocket Utility (`websocketClient.ts`)
This utility handles the lifecycle of the connection to the `/ws/chat` backend endpoint [src/utils/websocketClient.ts:64-71]().

| Function | Purpose |
| :--- | :--- |
| `getWebSocketUrl` | Converts `SERVER_BASE_URL` (HTTP/S) to `WS/S` protocol by deriving the target from the browser host or `NEXT_PUBLIC_WS_BASE_URL` [src/utils/websocketClient.ts:18-32](). |
| `createChatWebSocket` | Initializes the `WebSocket` object, sends the `ChatCompletionRequest` as JSON upon opening, and maps callbacks for `onMessage` and `onError` [src/utils/websocketClient.ts:64-96](). |
| `createCodemapWebSocket` | Similar to chat, but buffers and flushes NDJSON events for the codemap feature [src/utils/websocketClient.ts:173-216](). |
| `closeWebSocket` | Safely terminates the connection if the `readyState` is `OPEN` [src/utils/websocketClient.ts:102-106](). |

Sources: [src/utils/websocketClient.ts:18-106](), [src/utils/websocketClient.ts:173-216]()

### Natural Language to Code Entity Mapping: WebSocket Streaming

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["StreamingChatCompletion"]
        NL2["NDJSONEventBuffering"]
    end

    subgraph "CodeEntitySpace"
        CE1["createChatWebSocket"]
        CE2["createCodemapWebSocket"]
        CE3["ChatCompletionRequest"]
        CE4["CodemapEvent"]
    end

    NL1 --> CE1
    NL2 --> CE2
    CE1 --> CE3
    CE2 --> CE4
```
Sources: [src/utils/websocketClient.ts:43-54](), [src/utils/websocketClient.ts:64-96](), [src/utils/websocketClient.ts:155-160](), [src/utils/websocketClient.ts:173-216]()

## Export Mechanisms

Both Workshop and Slides support local file exports directly within the browser:
*   **Workshop**: Exported as a `.md` file using a `Blob` and `URL.createObjectURL` [src/app/[owner]/[repo]/workshop/page.tsx:288-297]().
*   **Slides**: Exported as a standalone `.html` file. The export includes a basic CSS template to ensure the slides maintain their visual structure when viewed offline [src/app/[owner]/[repo]/slides/page.tsx:325-340]().

Sources: [src/app/[owner]/[repo]/workshop/page.tsx:288-297](), [src/app/[owner]/[repo]/slides/page.tsx:325-340]()

---

# Page: UI Components & Theming

# UI Components & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/config/embedder.json](api/config/embedder.json)
- [eslint.config.mjs](eslint.config.mjs)
- [postcss.config.mjs](postcss.config.mjs)
- [public/file.svg](public/file.svg)
- [public/globe.svg](public/globe.svg)
- [public/next.svg](public/next.svg)
- [public/vercel.svg](public/vercel.svg)
- [public/window.svg](public/window.svg)
- [src/app/globals.css](src/app/globals.css)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/components/ConfigurationModal.tsx](src/components/ConfigurationModal.tsx)
- [src/components/Markdown.tsx](src/components/Markdown.tsx)
- [src/components/Mermaid.tsx](src/components/Mermaid.tsx)
- [src/components/ModelSelectionModal.tsx](src/components/ModelSelectionModal.tsx)
- [src/components/TokenInput.tsx](src/components/TokenInput.tsx)
- [src/components/UserSelector.tsx](src/components/UserSelector.tsx)
- [src/components/WikiTreeView.tsx](src/components/WikiTreeView.tsx)
- [src/components/WikiTypeSelector.tsx](src/components/WikiTypeSelector.tsx)
- [src/components/theme-toggle.tsx](src/components/theme-toggle.tsx)
- [tailwind.config.js](tailwind.config.js)
- [tests/unit/test_all_embedders.py](tests/unit/test_all_embedders.py)

</details>



This page details the shared React components, theming system, and design framework used across the DeepWiki-Open frontend. The UI is built using **Next.js**, **Tailwind CSS**, and `next-themes`, featuring a unique "Japanese Paper" aesthetic with full dark mode support [src/app/globals.css:7-32](), [src/app/layout.tsx:27-31]().

---

## Design System: Japanese Aesthetic

The application utilizes a custom design system defined in `src/app/globals.css`. It is inspired by traditional Japanese aesthetics, using a palette that evokes natural materials like *washi* paper and *fuji* (lavender/purple) accents [src/app/globals.css:7-18]().

### Color Palette & Theme Switching
The theme is managed via CSS variables that shift dynamically based on the `data-theme` attribute on the `html` element [src/app/globals.css:4-32](). 

| Variable | Light Mode (*Washi*) | Dark Mode (*Charcoal*) |
| :--- | :--- | :--- |
| `--background` | `#f8f4e6` (Warm off-white) | `#1a1a1a` (Deep charcoal) |
| `--foreground` | `#333333` (Soft black) | `#f0f0f0` (Soft white) |
| `--accent-primary`| `#9b7cb9` (Fuji purple) | `#9370db` (Soft lavender) |
| `--card-bg` | `#fffaf0` | `#222222` |
| `--highlight` | `#e8927c` (Akane coral) | `#e57373` (Soft red) |
| `--border-color` | `#e0d8c8` | `#2c2c2c` |

### Paper Texture & Custom CSS Classes
A distinctive "paper-texture" effect is achieved using an inline SVG background pattern that renders a subtle grain across containers [src/app/globals.css:61-69](). 
- **`.btn-japanese`**: Buttons featuring a custom hover slide-in effect and primary accent colors [src/app/globals.css:72-101]().
- **`.card-japanese`**: Cards with soft borders and subtle box shadows [src/app/globals.css:119-129]().
- **`.input-japanese`**: Transparent inputs with accent-primary focus rings [src/app/globals.css:104-116]().

Theme switching is handled by `ThemeProvider` (`next-themes`) configured in `src/app/layout.tsx` [src/app/layout.tsx:27-31](). The `ThemeToggle` component provides a Japanese-inspired sun and moon icon set to toggle between `light` and `dark` modes using `setTheme` [src/components/theme-toggle.tsx:5-49]().

Sources: [src/app/globals.css:4-129](), [src/app/layout.tsx:27-31](), [src/components/theme-toggle.tsx:5-49]()

---

## Diagram Rendering: `Mermaid.tsx`

The `Mermaid` component (`src/components/Mermaid.tsx`) is responsible for rendering technical diagrams (flowcharts, sequence diagrams, etc.) generated by the LLM or embedded in markdown documents [src/components/Mermaid.tsx:1-176]().

### Implementation & Theming
- **Initialization**: Configures Mermaid with a custom `themeCSS` block that injects the Japanese aesthetic variables into SVG elements, ensuring diagrams match the UI [src/components/Mermaid.tsx:6-167]().
- **Dark Mode Support**: Specific CSS overrides are applied via `[data-theme="dark"]` selectors to ensure node fills, edge paths, and sequence message texts remain legible [src/components/Mermaid.tsx:70-135]().
- **Modal & Zooming**: Includes a `FullScreenModal` component allowing users to expand diagrams, adjust zoom levels (`setZoom`), and close via the Escape key or outside clicks [src/components/Mermaid.tsx:179-228]().

Sources: [src/components/Mermaid.tsx:6-170](), [src/components/Mermaid.tsx:179-260]()

---

## Content Rendering: `Markdown.tsx`

`Markdown` (`src/components/Markdown.tsx`) is the primary engine for rendering wiki pages, documentation, and chat responses.

### Component Architecture
It wraps `react-markdown` and integrates several plugins to support technical documentation features [src/components/Markdown.tsx:2-10]():
- **`remark-gfm`**: Enables GitHub Flavored Markdown (tables, task lists) [src/components/Markdown.tsx:3]().
- **`remark-math` / `rehype-katex`**: Renders LaTeX mathematical formulas [src/components/Markdown.tsx:4, 6]().
- **`rehype-raw`**: Allows safe HTML rendering [src/components/Markdown.tsx:5]().
- **`react-syntax-highlighter`**: Syntax highlighting for code blocks using the `tomorrow` theme [src/components/Markdown.tsx:7-8]().

### Custom Component Mappings
- **ReAct Headings**: Automatically detects headers containing "Thought", "Action", "Observation", or "Answer" and applies distinct colored styling blocks for agentic LLM outputs [src/components/Markdown.tsx:26-44]().
- **Code Blocks & Mermaid Delegation**: When a code block specifies `language-mermaid`, rendering is automatically delegated to the `Mermaid` component [src/components/Markdown.tsx:128-139](). Standard code blocks include a copy-to-clipboard button [src/components/Markdown.tsx:142-165]().

Sources: [src/components/Markdown.tsx:2-165]()

---

## Modals & Configuration Components

The application uses several shared modal components to manage user settings, API tokens, and repository parameters.

### ConfigurationModal & ModelSelectionModal
- **`ConfigurationModal` (`src/components/ConfigurationModal.tsx`)**: Used on the landing page for initial repository setup, wiki language selection, wiki type (comprehensive vs. concise), model configuration, and file filters (`excludedDirs`, `excludedFiles`, `includedDirs`, `includedFiles`) [src/components/ConfigurationModal.tsx:63-98](). It also includes a `TokenInput` for access tokens [src/components/ConfigurationModal.tsx:102-103]().
- **`ModelSelectionModal` (`src/components/ModelSelectionModal.tsx`)**: A specialized modal used for mid-session model or filter updates [src/components/ModelSelectionModal.tsx:48-78](). It maintains local state variables (`localProvider`, `localModel`, etc.) via `useEffect` hooks and propagates changes to the parent context only upon submission via `onApply` [src/components/ModelSelectionModal.tsx:98-134](). This modal also integrates `WikiTypeSelector` and `UserSelector` [src/components/ModelSelectionModal.tsx:161-182]().

### UserSelector & TokenInput
- **`UserSelector` (`src/components/UserSelector.tsx`)**: Fetches available model providers and models from the backend `/api/models/config` endpoint [src/components/UserSelector.tsx:83-96]() and manages default excluded directories/files (e.g., `./node_modules/`, `package-lock.json`) [src/components/UserSelector.tsx:136-261]().
- **`TokenInput` (`src/components/TokenInput.tsx`)**: Handles platform selection (`github`, `gitlab`, `bitbucket`) and secure personal access token entry for private repositories [src/components/TokenInput.tsx:16-107]().

### WikiTypeSelector
- **`WikiTypeSelector`**: A component that allows users to choose between "Comprehensive" and "Concise" wiki generation modes. It visually distinguishes the selected option and provides descriptions for each type. This component is used within `ConfigurationModal` and `ModelSelectionModal` [src/components/ConfigurationModal.tsx:156-186](), [src/components/ModelSelectionModal.tsx:161-166]().

Sources: [src/components/ConfigurationModal.tsx:63-136](), [src/components/ModelSelectionModal.tsx:48-134](), [src/components/UserSelector.tsx:83-116](), [src/components/TokenInput.tsx:16-107](), [src/components/ConfigurationModal.tsx:156-186](), [src/components/ModelSelectionModal.tsx:161-166]()

---

## Navigation: `WikiTreeView.tsx`

The `WikiTreeView` component (`src/components/WikiTreeView.tsx`) renders hierarchical wiki structures in a tree layout.

### Implementation & Behavior
- **Section Expansion**: Tracks expanded sections using local state (`expandedSections`) initialized from `wikiStructure.rootSections` [src/components/WikiTreeView.tsx:50-52](). Supports collapsing and expanding folders via click events [src/components/WikiTreeView.tsx:54-65]().
- **Recursive Rendering**: Renders nested subsections recursively and highlights the currently active page (`currentPageId`) with accent colors and importance indicator dots [src/components/WikiTreeView.tsx:67-129]().
- **Fallback View**: Falls back to a flat list view if root sections are missing or unconfigured [src/components/WikiTreeView.tsx:133-164]().

Sources: [src/components/WikiTreeView.tsx:45-182]()

---

## Component Interaction Diagrams

### Content Rendering Pipeline
The following diagram bridges Natural Language Space to Code Entity Space, illustrating how raw markdown flows through `Markdown` into specialized renderers like `Mermaid` and syntax highlighters.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["Raw Markdown & LLM Output Text"]
    end

    subgraph "CodeEntitySpace"
        NL -->|"renders"| Markdown["Markdown.tsx"]
        Markdown -->|"code_lang_mermaid"| Mermaid["Mermaid.tsx"]
        Markdown -->|"code_lang_syntax"| SyntaxHighlighter["SyntaxHighlighter"]
        Markdown -->|"math_formulas"| Katex["rehype-katex"]
        Mermaid -->|"renders_svg"| MermaidJS["mermaid"]
        MermaidJS -->|"pan_zoom"| SvgPanZoom["svg-pan-zoom"]
        SyntaxHighlighter -->|"prism_theme"| TomorrowTheme["tomorrow"]
    end

    subgraph "StateProviders"
        ThemeContext["next-themes"] -.->|"data-theme"| Markdown
        ThemeContext -.->|"data-theme"| Mermaid
        LangContext["LanguageContext"] -.->|"translations"| ConfigModal["ConfigurationModal.tsx"]
    end
```
Sources: [src/components/Markdown.tsx:128-139](), [src/components/Mermaid.tsx:6-167](), [src/app/layout.tsx:27-31]()

### Configuration & Data Flow
The sequence below maps UI component configuration actions to backend endpoints via the Next.js rewrite proxy, associating UI entities with backend API routes.

```mermaid
sequenceDiagram
    participant User as "User"
    participant ConfigModal as "ConfigurationModal.tsx"
    participant ModelSelectionModal as "ModelSelectionModal.tsx"
    participant UserSelector as "UserSelector.tsx"
    participant TokenInput as "TokenInput.tsx"
    participant NextProxy as "next.config.ts"
    participant FastAPI as "api/main.py"

    User->>ConfigModal: "Opens Configuration Modal"
    ConfigModal->>UserSelector: "Renders Model Selection"
    ConfigModal->>TokenInput: "Renders Access Token Input"

    User->>UserSelector: "Requests Model List"
    UserSelector->>NextProxy: "GET /api/models/config"
    NextProxy->>FastAPI: "system/models/config"
    FastAPI-->>UserSelector: "ModelConfig (JSON)"

    User->>ConfigModal: "Selects Model, Language, Wiki Type, Enters Token"
    ConfigModal->>NextProxy: "POST /api/auth/validate"
    NextProxy->>FastAPI: "auth/validate"
    FastAPI-->>User: "AuthStatus"

    User->>ConfigModal: "Submits Configuration"
    ConfigModal->>User: "Triggers Wiki Generation Task"

    User->>ModelSelectionModal: "Opens Model Selection Modal (mid-session)"
    ModelSelectionModal->>UserSelector: "Renders Model Selection"
    User->>ModelSelectionModal: "Applies Changes"
    ModelSelectionModal->>User: "Updates local state and triggers onApply"
```
Sources: [src/components/ConfigurationModal.tsx:63-98](), [src/components/UserSelector.tsx:83-96](), [src/components/ModelSelectionModal.tsx:48-134](), [src/components/TokenInput.tsx:16-107]()

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.kr.md](README.kr.md)
- [README.pt-br.md](README.pt-br.md)
- [README.ru.md](README.ru.md)
- [README.vi.md](README.vi.md)
- [README.zh-tw.md](README.zh-tw.md)
- [api/config/lang.json](api/config/lang.json)
- [src/contexts/LanguageContext.tsx](src/contexts/LanguageContext.tsx)
- [src/i18n.ts](src/i18n.ts)
- [src/messages/en.json](src/messages/en.json)
- [src/messages/es.json](src/messages/es.json)
- [src/messages/fr.json](src/messages/fr.json)
- [src/messages/ja.json](src/messages/ja.json)
- [src/messages/kr.json](src/messages/kr.json)
- [src/messages/pt-br.json](src/messages/pt-br.json)
- [src/messages/ru.json](src/messages/ru.json)
- [src/messages/vi.json](src/messages/vi.json)
- [src/messages/zh-tw.json](src/messages/zh-tw.json)
- [src/messages/zh.json](src/messages/zh.json)

</details>



The Internationalization (i18n) system in DeepWiki-Open provides a robust framework for multi-language support across the entire user interface. It utilizes a dynamic loading strategy for translation messages, browser-based language detection, and persistence via `localStorage`. The system supports 10 distinct locales, ensuring accessibility for a global developer audience.

## Language Architecture and Context

The core of the i18n system is the `LanguageContext` [src/contexts/LanguageContext.tsx:15-15](), which manages the application's current language state and provides translation strings to all components.

### LanguageProvider Pipeline
The `LanguageProvider` [src/contexts/LanguageContext.tsx:17-17]() implements a multi-stage initialization pipeline to determine the active language:

1.  **Configuration Fetch**: The provider first attempts to fetch the supported language list from the backend API `/api/lang/config` [src/contexts/LanguageContext.tsx:79-79](). If the fetch fails, it falls back to a hardcoded default list containing 10 languages [src/contexts/LanguageContext.tsx:89-100]().
2.  **Persistence Check**: It checks `localStorage` for a previously saved `language` key [src/contexts/LanguageContext.tsx:115-115]().
3.  **Browser Detection**: If no persisted preference exists, the `detectBrowserLanguage` function [src/contexts/LanguageContext.tsx:26-26]() inspects `navigator.language` [src/contexts/LanguageContext.tsx:33-33](). It includes special logic for Chinese variants to map traditional variants (TW, HK, MO, or `hant` script tags) to the standard `zh-tw` locale [src/contexts/LanguageContext.tsx:48-57]().
4.  **Fallback Mechanism**: If the detected language is not in the supported list, it defaults to English (`en`) [src/contexts/LanguageContext.tsx:69-69]().
5.  **Dynamic Import**: Once the locale is determined, the corresponding JSON translation file is dynamically imported from `../messages/${validLanguage}.json` [src/contexts/LanguageContext.tsx:135-135]().

### Code Entity Space to System Flow
This diagram illustrates how React Context entities interact with browser APIs and the filesystem to provide translations.

**I18n Data Flow**
```mermaid
graph TD
    subgraph "Browser_Space"
        NAV["navigator.language"]
        LS["localStorage_('language')"]
    end

    subgraph "Code_Entity_Space_(Frontend)"
        LP["LanguageProvider_(Component)"]
        LC["LanguageContext_(Context)"]
        SL["setLanguage_(Function)"]
        DL["detectBrowserLanguage_(Function)"]
    end

    subgraph "Resource_Space"
        CONF["api/config/lang.json"]
        MSG["src/messages/*.json"]
    end

    NAV --> DL
    DL --> LP
    LS -- "Read/Write" --- LP
    CONF -- "GET_/api/lang/config" --> LP
    LP --> MSG
    LP -- "provides" --> LC
    SL -- "updates" --> LP
    MSG -- "Messages_Object" --> LC
```
Sources: [src/contexts/LanguageContext.tsx:4-173](), [api/config/lang.json:1-15]()

## Locale Configuration

The system maintains two primary sources of truth for supported locales: a backend configuration and a frontend whitelist.

### Supported Locales
The backend defines supported languages in `api/config/lang.json`, which includes:
*   **en**: English [api/config/lang.json:3-3]()
*   **ja**: Japanese [api/config/lang.json:4-4]()
*   **zh**: Mandarin Chinese [api/config/lang.json:5-5]()
*   **zh-tw**: Traditional Chinese [api/config/lang.json:6-6]()
*   **es**: Spanish [api/config/lang.json:7-7]()
*   **kr**: Korean [api/config/lang.json:8-8]()
*   **vi**: Vietnamese [api/config/lang.json:9-9]()
*   **pt-br**: Brazilian Portuguese [api/config/lang.json:10-10]()
*   **fr**: French [api/config/lang.json:11-11]()
*   **ru**: Russian [api/config/lang.json:12-12]()

The frontend maintains a `locales` whitelist in `src/i18n.ts` [src/i18n.ts:4-4]() to ensure type safety and valid dynamic imports during the `getRequestConfig` execution [src/i18n.ts:6-14]().

Sources: [api/config/lang.json:1-15](), [src/i18n.ts:1-14]()

## Translation Schema

Translations are stored in structured JSON files within `src/messages/`. Every translation file follows a unified schema to ensure the `Messages` type [src/contexts/LanguageContext.tsx:7-7]() remains consistent across the app.

### Key Message Categories
| Category | Purpose | Example Keys |
| :--- | :--- | :--- |
| `common` | Shared UI elements | `appName`, `generateWiki`, `error` |
| `loading` | Status messages for the RAG pipeline | `fetchingStructure`, `preparingIndex` |
| `home` | Landing page content | `welcome`, `diagramDescription` |
| `form` | Configuration and filter inputs | `wikiLanguage`, `excludedDirs`, `accessToken` |
| `ask` | Chat and Deep Research interface | `deepResearch`, `researchInProgress` |
| `repoPage` | Wiki viewing and export controls | `refreshWiki`, `exportAsMarkdown` |
| `projects` | History and cache management | `existingProjects`, `noProjects` |
| `nav` | Navigation elements | `wikiProjects` |

### Message Retrieval Logic
When a component needs a translation, it consumes the `messages` object from `LanguageContext`. For example, the tagline is localized as follows:
*   **English**: "AI-powered documentation" [src/messages/en.json:4-4]()
*   **Vietnamese**: "Tài liệu hỗ trợ bởi AI" [src/messages/vi.json:4-4]()
*   **Spanish**: "Documentación impulsada por IA" [src/messages/es.json:4-4]()
*   **Chinese**: "AI驱动的文档" [src/messages/zh.json:4-4]()
*   **Korean**: "AI 기반 문서화" [src/messages/kr.json:4-4]()
*   **Japanese**: "AI駆動のドキュメンテーション" [src/messages/ja.json:4-4]()

The system supports complex UI structures like the `form` section which includes placeholders for repository inputs [src/messages/en.json:35-35]() and platform-specific token labels [src/messages/en.json:61-61](). It also manages advanced filtering options such as `excludeMode` and `includeMode` [src/messages/en.json:89-90]().

Sources: [src/messages/en.json:1-144](), [src/messages/vi.json:1-135](), [src/messages/es.json:1-135](), [src/messages/zh.json:1-135](), [src/messages/kr.json:1-135](), [src/messages/ja.json:1-135]()

## Dynamic Language Switching

The `setLanguage` function [src/contexts/LanguageContext.tsx:160-183]() handles the runtime transition between languages without requiring a full page reload. It updates the state, persists the choice to `localStorage`, and modifies the `lang` attribute of the HTML document [src/contexts/LanguageContext.tsx:172-179]().

**Language Switch Lifecycle**
```mermaid
sequenceDiagram
    participant User
    participant UI as "UI_Component"
    participant LP as "LanguageProvider_(Component)"
    participant FS as "src/messages/*.json"
    participant DOM as "document.documentElement"

    User->>UI: Selects Language (e.g., 'vi')
    UI->>LP: calls "setLanguage('vi')"
    LP->>LP: Validates 'vi' against "supportedLanguages"
    LP->>FS: Dynamic import("../messages/vi.json")
    FS-->>LP: Returns JSON Object
    LP->>LP: "setMessages(viMessages)"
    LP->>LP: "setLanguageState('vi')"
    LP->>DOM: Set "lang='vi'"
    LP-->>UI: Re-renders with new messages
```
Sources: [src/contexts/LanguageContext.tsx:160-173](), [src/messages/vi.json:1-135]()

## Translated READMEs

The project includes a set of translated `README.md` files to provide initial documentation and setup instructions in multiple languages. These files are located in the root directory and are linked from the main `README.md` [README.vi.md:18-18](). This ensures that users can quickly get started with DeepWiki-Open in their preferred language.

The currently supported translated READMEs include:
*   **English**: `README.md`
*   **Simplified Chinese**: `README.zh.md` [README.zh.md:18-18]()
*   **Traditional Chinese**: `README.zh-tw.md` [README.zh-tw.md:18-18]()
*   **Japanese**: `README.ja.md` [README.ja.md:18-18]()
*   **Spanish**: `README.es.md` [README.es.md:18-18]()
*   **Korean**: `README.kr.md` [README.kr.md:18-18]()
*   **Vietnamese**: `README.vi.md` [README.vi.md:18-18]()
*   **Brazilian Portuguese**: `README.pt-br.md` [README.pt-br.md:18-18]()
*   **French**: `README.fr.md` [README.fr.md:19-19]()
*   **Russian**: `README.ru.md` [README.ru.md:18-18]()

Each translated README provides the same core information, including features, quick start guides (Docker and manual setup), how DeepWiki works, project structure, and advanced configuration options.

Sources: [README.vi.md:1-135](), [README.ja.md:1-135](), [README.kr.md:1-136](), [README.es.md:1-136](), [README.pt-br.md:1-170](), [README.zh-tw.md:1-241]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [api/README.md](api/README.md)
- [api/main.py](api/main.py)
- [docker-compose.yml](docker-compose.yml)

</details>



The DeepWiki-Open API architecture is divided into a high-performance Python FastAPI backend and a Next.js frontend that acts as both a user interface and a secure proxy layer. This page provides a high-level overview of how these components communicate, the data models they exchange, and the configuration that binds them.

The system uses a combination of RESTful endpoints for configuration and state management, and WebSockets for real-time, streaming LLM interactions. For detailed technical specifications, refer to the child pages:
- [Backend REST & WebSocket Endpoints](#5.1)
- [Next.js API Routes & Proxy Configuration](#5.2)

### Architecture Overview

The interaction between user intent and backend execution is managed through a structured flow where Next.js routes proxy requests to specialized FastAPI handlers registered in the `api/main.py` entry point [api/main.py:64-72](). The backend is served by `uvicorn` [api/main.py:110-118]() and is configured to handle CORS for cross-origin frontend requests [api/main.py:56-62](). In a Docker environment, the `SERVER_BASE_URL` environment variable is used to point the frontend proxy to the backend container [docker-compose.yml:11-14]().

**API Flow Mapping**

```mermaid
graph TD
    subgraph "Frontend_Next_js"
        [UI_User_Interface]
        [Proxy_next_config_ts_rewrites]
    end

    subgraph "Backend_FastAPI"
        [Main_api_main_py_app]
        [Router_Wiki_api_routers_wiki]
        [Router_Chat_api_routers_chat]
        [Router_Codemap_api_routers_codemap]
        [Router_Repo_api_routers_repo]
        [Router_Auth_api_routers_auth]
        [Router_System_api_routers_system]
    end

    [UI_User_Interface] -->|"/api/*"| [Proxy_next_config_ts_rewrites]
    [Proxy_next_config_ts_rewrites] -->|"${SERVER_BASE_URL}"| [Main_api_main_py_app]
    [Main_api_main_py_app] -->|include_router| [Router_Wiki_api_routers_wiki]
    [Main_api_main_py_app] -->|include_router| [Router_Chat_api_routers_chat]
    [Main_api_main_py_app] -->|include_router| [Router_Codemap_api_routers_codemap]
    [Main_api_main_py_app] -->|include_router| [Router_Repo_api_routers_repo]
    [Main_api_main_py_app] -->|include_router| [Router_Auth_api_routers_auth]
    [Main_api_main_py_app] -->|include_router| [Router_System_api_routers_system]
```
Sources: [api/main.py:50-72](), [docker-compose.yml:11-14]()

### Backend REST & WebSocket Endpoints

The backend is hosted using FastAPI and is organized into modular routers within `api/routers/` [api/main.py:15-15](). Key responsibilities include:

*   **System & Config**: Serving health checks, language configurations, and model availability via `system.py` [api/main.py:65-65]().
*   **Authentication**: Validating access codes and checking session status via `auth.py` [api/main.py:66-66]().
*   **Repository Ingestion**: Handling preparation and indexing operations via `repo.py` [api/main.py:67-67]().
*   **Wiki Management**: CRUD operations for the wiki cache, project history, and the task-based generation system (`/wiki/tasks`) via `wiki.py` [api/main.py:68-68]().
*   **Real-time Interaction**: WebSocket support for interactive chat via `/ws/chat` and structured code analysis via `/ws/codemap` [api/main.py:69-70]().

For a full list of endpoints, request/response schemas, and WebSocket protocols, see **[Backend REST & WebSocket Endpoints](#5.1)**.

Sources: [api/main.py:15-15](), [api/main.py:64-72]()

### Next.js API Routes & Proxy Configuration

The frontend does not communicate directly with the backend's absolute URL in production environments. Instead, it uses Next.js rewrites to bridge to the target server base URL derived from `SERVER_BASE_URL` (defaulting to `http://localhost:8001`) [docker-compose.yml:11-14]().

**Entity Association: Proxy Layer**

```mermaid
graph LR
    subgraph "Frontend_Components"
        C_Modal_ConfigurationModal_tsx["ConfigurationModal.tsx"]
        M_Modal_ModelSelectionModal_tsx["ModelSelectionModal.tsx"]
    end

    subgraph "Next_js_API_Layer"
        API_Auth_status_next_config["/api/auth/status"]
        API_Lang_config_next_config["/api/lang/config"]
        API_Wiki_cache_next_config["/api/wiki_cache/:path*"]
        API_Export_wiki_next_config["/export/wiki/:path*"]
        API_Local_repo_structure_next_config["/local_repo/structure"]
    end

    subgraph "FastAPI_Routers"
        B_Auth_api_routers_auth["api/routers/auth.py"]
        B_System_api_routers_system["api/routers/system.py"]
        B_Wiki_api_routers_wiki["api/routers/wiki.py"]
        B_Repo_api_routers_repo["api/routers/repo.py"]
    end

    C_Modal_ConfigurationModal_tsx -->|"/api/auth/status"| API_Auth_status_next_config
    M_Modal_ModelSelectionModal_tsx -->|"/api/lang/config"| API_Lang_config_next_config

    API_Auth_status_next_config --> B_Auth_api_routers_auth
    API_Lang_config_next_config --> B_System_api_routers_system
    API_Wiki_cache_next_config --> B_Wiki_api_routers_wiki
    API_Export_wiki_next_config --> B_Wiki_api_routers_wiki
    API_Local_repo_structure_next_config --> B_Repo_api_routers_repo
```
Sources: [docker-compose.yml:11-14](), [api/main.py:65-66]()

This proxy layer ensures environment isolation, consistent CORS management, and smooth authentication handshakes [api/main.py:56-62](), [docker-compose.yml:11-14]().

For details on environment variables and specific Next.js route handlers, see **[Next.js API Routes & Proxy Configuration](#5.2)**.

Sources: [api/main.py:56-62](), [docker-compose.yml:11-14]()

### Core Data Models

The API relies on Pydantic models (typically found in `api/schemas/`) to ensure type safety between the Python backend and the TypeScript frontend.

| Category | Purpose | Relevant Files |
| :--- | :--- | :--- |
| **Wiki** | Wiki structure, pages, and task lifecycle (`WikiTask`, `WikiTaskStatus`) | [api/main.py:68-68](), `api/routers/wiki.py` |
| **Chat** | Completion requests and streaming responses | [api/main.py:69-69](), `api/routers/chat.py` |
| **Codemap** | Structured code analysis and citations | [api/main.py:70-70](), `api/routers/codemap.py` |
| **Repository** | Metadata for GitHub, GitLab, and local repos | [api/main.py:67-67](), `api/routers/repo.py` |
| **System** | Model and language configuration schemas | [api/main.py:65-65](), `api/routers/system.py` |

Sources: [api/main.py:15-15](), [api/main.py:64-72]()

---

# Page: Backend REST & WebSocket Endpoints

# Backend REST & WebSocket Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [api/main.py](api/main.py)
- [api/routers/wiki.py](api/routers/wiki.py)
- [api/schemas/__init__.py](api/schemas/__init__.py)
- [api/schemas/base.py](api/schemas/base.py)
- [api/schemas/repo.py](api/schemas/repo.py)
- [api/schemas/wiki.py](api/schemas/wiki.py)
- [api/services/codemap.py](api/services/codemap.py)
- [api/services/wiki/__init__.py](api/services/wiki/__init__.py)
- [api/services/wiki/content.py](api/services/wiki/content.py)
- [docker-compose.yml](docker-compose.yml)
- [src/utils/contentDisposition.ts](src/utils/contentDisposition.ts)
- [tests/backend/routers/test_wiki_export.py](tests/backend/routers/test_wiki_export.py)
- [tests/frontend/contentDisposition.test.mjs](tests/frontend/contentDisposition.test.mjs)

</details>



## Purpose and Scope
This page serves as a complete technical reference for all FastAPI REST and WebSocket routes implemented in DeepWiki-Open. It details endpoint paths, request/response schemas, parameter validations, and underlying service orchestrations across system, authentication, repository management, wiki generation (including tasks and SSE streaming), chat, and codemap subsystems [api/main.py:64-72]().

---

## System & Authentication Endpoints (`/system`, `/auth`)

The system and authentication routers provide lightweight health checks, dynamic route introspection, multi-language configuration, and code-based access control.

### System & Auth Routes Table

| Endpoint | Method | Description | Source Code |
| :--- | :--- | :--- | :--- |
| `/` | `GET` | Root endpoint returning API version and dynamically collected route groups | [api/main.py:75-100]() |
| `/health` | `GET` | Health check probe returning status (used by Docker orchestration) | [docker-compose.yml:24-29]() |
| `/auth/status` | `GET` | Checks whether wiki deletion or restricted actions require an auth code (`WIKI_AUTH_MODE`) | [api/routers/wiki.py:180-184]() |
| `/auth/validate` | `POST` | Validates a submitted authorization code against `WIKI_AUTH_CODE` | [api/routers/wiki.py:182-183]() |

Sources: [api/main.py:75-100](), [api/routers/wiki.py:180-184](), [docker-compose.yml:24-29]()

---

## Repository Ingestion Endpoints (`/repo`)

The repository router controls the lifecycle of repository cloning, preprocessing, and indexing checks.

### Repository Routes Table

| Endpoint | Method | Request Schema | Description | Source Code |
| :--- | :--- | :--- | :--- | :--- |
| `/repo/prepare` | `POST` | `RepoPrepareRequest` | Warms up the RAG index by shallow-cloning or fetching repo files and building local FAISS vector indices | [api/schemas/repo.py:7-10]() |
| `/repo/index/status` | `GET` | Query Params (`owner`, `repo`, `type`) | Probes whether a repository index exists on disk using `repo_index_exist()` | [api/rag/pipeline.py:170-172]() |

Sources: [api/schemas/repo.py:7-10](), [api/rag/pipeline.py:170-172]()

---

## Wiki Subsystem Endpoints (`/wiki`, Cache, Projects, Export, Tasks & SSE)

The wiki subsystem manages task-based generation, progress streaming via Server-Sent Events (SSE), local project discovery, cache CRUD operations, and exports.

### Wiki Task Lifecycle & Architecture

The following diagram bridges the high-level wiki task lifecycle (Natural Language Space) to the concrete FastAPI handlers, background worker tasks, and task registry classes (Code Entity Space).

```mermaid
graph TD
    subgraph "Request_Layer"
        A["POST_/wiki/tasks"] --> B["submit_wiki_task()"]
        C["GET_/wiki/tasks/{task_id}/stream"] --> D["SSE_generator()"]
    end

    subgraph "Task_Registry_Layer"
        B --> E["TaskRegistry.submit()"]
        E --> F["WikiTask"]
        F --> G["generate_repo_wiki()"]
    end

    subgraph "Storage_Layer"
        G --> H["save_wiki_cache()"]
        I["GET_/api/wiki_cache"] --> J["read_wiki_cache()"]
        K["GET_/api/processed_projects"] --> L["list_processed_projects()"]
    end
```
Sources: [api/routers/wiki.py:37-192](), [api/services/wiki/__init__.py:20-29](), [api/services/wiki/__init__.py:1-10]()

### Wiki Endpoints Reference

| Endpoint | Method | Request / Query Schema | Description | Source Code |
| :--- | :--- | :--- | :--- | :--- |
| `/wiki/tasks` | `POST` | `WikiTaskRequest` | Submits a background wiki generation task (`WikiTask`). Joins existing active task if running | [api/schemas/repo.py:11-21]() |
| `/wiki/tasks` | `GET` | None | Returns summaries of all active/recent tasks in `TaskRegistry` | [api/schemas/wiki.py:93-122]() |
| `/wiki/tasks/{task_id}` | `GET` | Path (`task_id`) | Returns detailed `WikiTaskStatus` including structure if available | [api/schemas/wiki.py:123-124]() |
| `/wiki/tasks/{task_id}/stream` | `GET` | Path (`task_id`) | SSE stream emitting JSON-serialized task progress (`pages_done`, `status`, current page IDs) | [api/routers/wiki.py:230-302]() |
| `/api/wiki_cache` | `GET` | Query (`owner`, `repo`, `repo_type`, `language`) | Retrieves cached wiki structure and pages from disk | [api/routers/wiki.py:139-161]() |
| `/api/wiki_cache` | `DELETE` | Query (`owner`, `repo`, `repo_type`, `language`, `authorization_code`) | Deletes specific wiki cache file; enforces auth if `WIKI_AUTH_MODE` is enabled | [api/routers/wiki.py:164-192]() |
| `/api/processed_projects` | `GET` | None | Scans storage for cached project metadata via `list_processed_projects` | [api/routers/wiki.py:203-203]() |
| `/export/wiki` | `POST` | `WikiExportRequest` | Exports generated wiki pages into downloadable Markdown or JSON format | [api/routers/wiki.py:37-79]() |
| `/local_repo/structure` | `GET` | Query (`path`) | Recursively scans a local directory path, returning file tree and README content | [api/routers/wiki.py:81-136]() |

Sources: [api/routers/wiki.py:37-192](), [api/schemas/repo.py:11-21](), [api/schemas/wiki.py:93-124](), [api/routers/wiki.py:230-302]()

---

## Chat & Codemap Endpoints (REST & WebSockets)

The chat and codemap subsystems support both bidirectional WebSocket connections for interactive streaming and stateless HTTP endpoints.

### Chat & Codemap Execution Flow

The following diagram maps user interaction modes (Natural Language Space) to backend WebSocket handlers and LLM pipeline functions (Code Entity Space).

```mermaid
graph TD
    subgraph "WebSocket_Transport_Layer"
        A["WS_/ws/chat"] --> B["research_chat()"]
        C["WS_/ws/codemap"] --> D["codemap_pipeline()"]
    end

    subgraph "Service_Orchestration_Layer"
        B --> E["RAG.aprepare_retriever()"]
        E --> F["RAG.acall()"]
        D --> G["_generate_json(CODEMAP_SKELETON_PROMPT)"]
        G --> H["_ground_citations()"]
        H --> I["_generate_json(CODEMAP_ENRICH_PROMPT)"]
    end

    subgraph "Client_Resolution_Layer"
        F --> J["get_model_config()"]
        I --> J
        J --> K["OpenAIClient / OllamaClient / LiteLLMClient"]
    end
```
Sources: [api/schemas/chat.py:1-25](), [src/utils/websocketClient.ts:37-54](), [api/chat/_prompts.py:6-31]()

### Chat & Codemap Endpoints Reference

| Endpoint | Method / Protocol | Schema | Description | Source Code |
| :--- | :--- | :--- | :--- | :--- |
| `/ws/chat` | WebSocket | `ChatCompletionRequest` | Stateful interactive chat endpoint supporting fast and deep research modes with RAG context grounding | [api/schemas/chat.py:1-25](), [src/utils/websocketClient.ts:37-54]() |
| `/chat/completions/stream` | `POST` | `ChatCompletionRequest` | Stateless HTTP streaming endpoint for chat completions | [api/schemas/chat.py:1-25](), [tests/api/test_api.py:18-22]() |
| `/ws/codemap` | WebSocket | `CodemapRequest` | Bidirectional stream for two-phase codemap generation emitting NDJSON progress and citations | [src/utils/websocketClient.ts:140-150]() |
| `/codemap/stream` | `POST` | `CodemapRequest` | HTTP streaming fallback for codemap generation | [src/utils/websocketClient.ts:140-150]() |
| `/codemap/file` | `GET` | Query (`path`) | Utility to read source files for codemap citation grounding | [api/routers/codemap.py:1-30]() |

Sources: [api/schemas/chat.py:1-25](), [src/utils/websocketClient.ts:37-54](), [src/utils/websocketClient.ts:140-150](), [tests/api/test_api.py:18-22]()

---

## Request & Response Schemas Reference

All incoming payloads and serialized responses adhere to Pydantic models defined under `api/schemas/`.

### Key Pydantic Models

- **`RepoRequestBase`**: Base model containing `type` ('github', 'gitlab', 'bitbucket', 'local'), `repo_url`, `token`, `provider`, `model`, `language`, and directory inclusion/exclusion lists [api/schemas/base.py:9-32]().
- **`WikiTaskRequest`**: Extends repository request base with generation configurations [api/schemas/repo.py:11-19]().
- **`WikiTaskSummary`**: Client-facing task status containing `id`, `owner`, `repo`, `repo_type`, `language`, `status` (`TaskStatus`), `pages_done`, `pages_total`, `current_page_ids`, `error`, and `submitted_at` [api/schemas/wiki.py:93-116]().
- **`WikiCacheData`**: Container for persisted wiki state, including `wiki_structure` (`WikiStructureModel`), `generated_pages` (`dict[str, WikiPage]`), `repo_url`, `repo` (`RepoInfo`), `provider`, and `model` [api/schemas/wiki.py:45-56]().
- **`WikiExportRequest`**: Specifies `repo_url`, `pages` (`list[WikiPage]`), and `format` (`Literal["markdown", "json"]`) [api/schemas/wiki.py:71-80]().
- **`CodeMapRequest` & `CodeMap`**: Schemas governing codemap generation requests, multi-step execution steps, sections, and source code citations [api/schemas/__init__.py:3-9]().

Sources: [api/schemas/base.py:9-32](), [api/schemas/repo.py:11-19](), [api/schemas/wiki.py:45-116](), [api/schemas/__init__.py:3-9]()

---

# Page: Next.js API Routes & Proxy Configuration

# Next.js API Routes & Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build-push.yml](.github/workflows/docker-build-push.yml)
- [Dockerfile](Dockerfile)
- [next.config.ts](next.config.ts)
- [src/app/api/auth/status/route.ts](src/app/api/auth/status/route.ts)
- [src/app/api/auth/validate/route.ts](src/app/api/auth/validate/route.ts)
- [src/app/api/chat/stream/route.ts](src/app/api/chat/stream/route.ts)
- [src/app/api/wiki/projects/route.ts](src/app/api/wiki/projects/route.ts)
- [src/app/api/wiki/tasks/[task_id]/route.ts](src/app/api/wiki/tasks/[task_id]/route.ts)
- [src/app/wiki/projects/page.tsx](src/app/wiki/projects/page.tsx)
- [src/components/ProcessedProjects.tsx](src/components/ProcessedProjects.tsx)
- [src/hooks/useProcessedProjects.ts](src/hooks/useProcessedProjects.ts)

</details>



This section describes how the Next.js frontend reaches the FastAPI backend through route handlers and `next.config.ts` rewrites. It focuses on the route implementations and configuration visible in the supplied files, including authentication forwarding, chat-stream proxying, wiki project operations, and single-task status lookup. [next.config.ts:3-67](), [src/app/api/auth/status/route.ts:3-31](), [src/app/api/auth/validate/route.ts:3-34](), [src/app/api/chat/stream/route.ts:3-100](), [src/app/api/wiki/projects/route.ts:33-104](), [src/app/api/wiki/tasks/[task_id]/route.ts:3-26]()

Sources: [next.config.ts:3-67](), [src/app/api/auth/status/route.ts:3-31](), [src/app/api/auth/validate/route.ts:3-34](), [src/app/api/chat/stream/route.ts:3-100](), [src/app/api/wiki/projects/route.ts:33-104](), [src/app/api/wiki/tasks/[task_id]/route.ts:3-26]()

## Architecture Overview

The frontend-to-backend proxy layer has two visible mechanisms:

1.  **Next.js rewrites** map selected frontend paths directly to backend paths using `TARGET_SERVER_BASE_URL`. [next.config.ts:3-3](), [next.config.ts:36-66]()
2.  **Route handlers** perform custom forwarding or request/response handling. For example, the chat handler forwards a JSON request and relays a streaming response, while the wiki-project handler validates a deletion payload and returns a JSON response. [src/app/api/chat/stream/route.ts:9-99](), [src/app/api/wiki/projects/route.ts:21-31](), [src/app/api/wiki/projects/route.ts:75-104]()

The `next.config.ts` and several route handlers use `SERVER_BASE_URL` with `http://localhost:8001` as the fallback. The wiki-project handler is an exception: it derives its backend URL from `PYTHON_BACKEND_HOST`, also defaulting to `http://localhost:8001`. [next.config.ts:3-3](), [src/app/api/auth/status/route.ts:3-3](), [src/app/api/auth/validate/route.ts:3-3](), [src/app/api/chat/stream/route.ts:3-5](), [src/app/api/wiki/projects/route.ts:33-36](), [src/app/api/wiki/tasks/[task_id]/route.ts:3-3]()

### Request Flow Diagram

The diagram connects user-facing operations to the specific Next.js handlers and backend paths shown in the supplied files. [src/app/api/auth/status/route.ts:5-23](), [src/app/api/auth/validate/route.ts:5-26](), [src/app/api/chat/stream/route.ts:9-28](), [src/app/api/wiki/projects/route.ts:38-63](), [src/app/api/wiki/projects/route.ts:75-98](), [src/app/api/wiki/tasks/[task_id]/route.ts:5-18](), [next.config.ts:36-66]()

**Title: Frontend Requests to Next.js and FastAPI Entities**
```mermaid
graph TD
    UI["Next.js frontend"]
    AUTH_STATUS["GET /api/auth/status"]
    AUTH_VALIDATE["POST /api/auth/validate"]
    CHAT_STREAM["POST /api/chat/stream"]
    WIKI_PROJECTS_GET["GET /api/wiki/projects"]
    WIKI_PROJECTS_DELETE["DELETE /api/wiki/projects"]
    WIKI_TASK_STATUS["GET /api/wiki/tasks/:task_id"]
    REWRITES["next.config.ts rewrites"]

    BACKEND["FastAPI backend"]
    BACKEND_AUTH_STATUS["/auth/status"]
    BACKEND_AUTH_VALIDATE["/auth/validate"]
    BACKEND_CHAT_STREAM["/chat/completions/stream"]
    BACKEND_PROJECTS["/api/processed_projects"]
    BACKEND_WIKI_CACHE["/api/wiki_cache"]
    BACKEND_TASK["/wiki/tasks/:task_id"]

    UI --> AUTH_STATUS
    UI --> AUTH_VALIDATE
    UI --> CHAT_STREAM
    UI --> WIKI_PROJECTS_GET
    UI --> WIKI_PROJECTS_DELETE
    UI --> WIKI_TASK_STATUS

    AUTH_STATUS --> BACKEND_AUTH_STATUS
    AUTH_VALIDATE --> BACKEND_AUTH_VALIDATE
    CHAT_STREAM --> BACKEND_CHAT_STREAM
    WIKI_PROJECTS_GET --> BACKEND_PROJECTS
    WIKI_PROJECTS_DELETE --> BACKEND_WIKI_CACHE
    WIKI_TASK_STATUS --> BACKEND_TASK

    UI --> REWRITES
    REWRITES --> BACKEND
```
Sources: [src/app/api/auth/status/route.ts:5-23](), [src/app/api/auth/validate/route.ts:5-26](), [src/app/api/chat/stream/route.ts:9-28](), [src/app/api/wiki/projects/route.ts:38-63](), [src/app/api/wiki/projects/route.ts:75-98](), [src/app/api/wiki/tasks/[task_id]/route.ts:5-18](), [next.config.ts:36-66]()

## Proxy Configuration (`next.config.ts`)

`next.config.ts` assigns `TARGET_SERVER_BASE_URL` from `process.env.SERVER_BASE_URL`, falling back to `http://localhost:8001`. The Next.js configuration also enables standalone output and sets package-import and webpack optimizations; these are build settings rather than request-routing rules. [next.config.ts:1-34]()

### Rewrite Rules

The `rewrites()` function maps frontend paths to backend paths using `TARGET_SERVER_BASE_URL`. The configured mappings include wiki cache paths, wiki export, local repository structure, authentication status and validation, and language configuration. [next.config.ts:36-66]()

| Source path | Backend destination | Purpose indicated by the path |
|---|---|---|
| `/api/wiki_cache/:path*` | `${TARGET_SERVER_BASE_URL}/api/wiki_cache/:path*` | Wiki-cache paths. [next.config.ts:39-41]() |
| `/export/wiki/:path*` | `${TARGET_SERVER_BASE_URL}/export/wiki/:path*` | Wiki export paths. [next.config.ts:43-45]() |
| `/api/wiki_cache` | `${TARGET_SERVER_BASE_URL}/api/wiki_cache` | Base wiki-cache path. [next.config.ts:47-49]() |
| `/local_repo/structure` | `${TARGET_SERVER_BASE_URL}/local_repo/structure` | Local repository structure path. [next.config.ts:51-53]() |
| `/api/auth/status` | `${TARGET_SERVER_BASE_URL}/auth/status` | Authentication status path. [next.config.ts:55-57]() |
| `/api/auth/validate` | `${TARGET_SERVER_BASE_URL}/auth/validate` | Authentication validation path. [next.config.ts:59-61]() |
| `/api/lang/config` | `${TARGET_SERVER_BASE_URL}/lang/config` | Language configuration path. [next.config.ts:63-65]() |

Sources: [next.config.ts:3-34](), [next.config.ts:36-66]()

## Next.js API Route Handlers

The supplied route handlers cover authentication forwarding, a chat HTTP streaming fallback, wiki project listing and cache deletion, and individual wiki-task status lookup. [src/app/api/auth/status/route.ts:5-31](), [src/app/api/auth/validate/route.ts:5-34](), [src/app/api/chat/stream/route.ts:9-113](), [src/app/api/wiki/projects/route.ts:38-104](), [src/app/api/wiki/tasks/[task_id]/route.ts:5-26]()

### Chat Streaming Proxy

`POST /api/chat/stream` is documented in the handler as an HTTP fallback kept for backward compatibility; the file points to `src/utils/websocketClient.ts` for the WebSocket implementation. The handler parses the request JSON and sends it to `${TARGET_SERVER_BASE_URL}/chat/completions/stream`, requesting an SSE response with `Accept: text/event-stream`. [src/app/api/chat/stream/route.ts:3-28]()

If the backend responds with an error, the handler reads the response body and forwards the status, status text, and headers. For a successful response, it checks that a response body exists, reads it chunk by chunk, and enqueues those chunks into a new `ReadableStream`. It copies the backend `Content-Type` when present and sets `Cache-Control: no-cache, no-transform` on the client response. [src/app/api/chat/stream/route.ts:30-87]()

A stream-read error is logged and passed to `controller.error`; the handler then closes the controller and releases the reader lock. If an error occurs outside the stream-reading loop, the outer catch returns a JSON error with status `500`. An `OPTIONS` handler also returns a `204` response with CORS headers. [src/app/api/chat/stream/route.ts:49-72](), [src/app/api/chat/stream/route.ts:89-113]()

**Title: Chat Stream Handler Data Flow**
```mermaid
sequenceDiagram
    participant UI as "Next.js frontend"
    participant Route as "POST /api/chat/stream"
    participant Backend as "SERVER_BASE_URL/chat/completions/stream"

    UI->>Route: "JSON request body"
    Route->>Backend: "POST with Accept text/event-stream"
    alt "Backend returns error"
        Backend-->>Route: "Error body and status"
        Route-->>UI: "Forwarded error response"
    else "Backend returns stream"
        Backend-->>Route: "Readable response body"
        loop "Read each chunk"
            Route-->>UI: "Enqueue stream chunk"
        end
        Route-->>UI: "Content-Type and no-cache headers"
    end
```
Sources: [src/app/api/chat/stream/route.ts:9-28](), [src/app/api/chat/stream/route.ts:30-87]()

### Wiki Task and Project Proxies

`GET /api/wiki/tasks/[task_id]` awaits the dynamic `task_id` parameter, URL-encodes it, and fetches the corresponding backend path at `${TARGET_SERVER_BASE_URL}/wiki/tasks/${task_id}`. It returns the backend response text with the backend status and a JSON content-type header. If the fetch throws, the handler returns a `502` JSON error. [src/app/api/wiki/tasks/[task_id]/route.ts:3-25]()

The wiki-project route uses `PYTHON_BACKEND_HOST` (defaulting to `http://localhost:8001`) to construct endpoints for `/api/processed_projects` and `/api/wiki_cache`. [src/app/api/wiki/projects/route.ts:33-36]()

-   **List projects:** `GET /api/wiki/projects` fetches the processed-project endpoint with `cache: 'no-store'`. It returns parsed JSON on success, forwards the backend status and JSON error body on an unsuccessful response, and returns `503` if the fetch fails. [src/app/api/wiki/projects/route.ts:38-73]()
-   **Delete a project cache:** `DELETE /api/wiki/projects` parses the request body and checks that `owner`, `repo`, `repo_type`, and `language` are non-empty strings. Invalid payloads receive status `400`. Valid values are encoded as query parameters for a `DELETE` request to `/api/wiki_cache`; backend errors preserve the backend status, while success returns `{ message: 'Project deleted successfully' }`. [src/app/api/wiki/projects/route.ts:13-31](), [src/app/api/wiki/projects/route.ts:75-104]()

The `ProcessedProjects` component calls `listWikiTasks()` to populate its displayed project/task list, and its deletion action calls `DELETE /api/wiki/projects` with the project identity fields. The page at `/wiki/projects` renders `ProcessedProjects`. [src/components/ProcessedProjects.tsx:61-91](), [src/components/ProcessedProjects.tsx:114-138](), [src/app/wiki/projects/page.tsx:7-19]()

**Title: Wiki Project Listing and Cache Deletion**
```mermaid
sequenceDiagram
    participant UI as "ProcessedProjects"
    participant Route as "/api/wiki/projects"
    participant Projects as "PYTHON_BACKEND_HOST/api/processed_projects"
    participant Cache as "PYTHON_BACKEND_HOST/api/wiki_cache"

    UI->>Route: "GET project list"
    Route->>Projects: "GET with cache no-store"
    Projects-->>Route: "Project JSON"
    Route-->>UI: "Project JSON"

    UI->>Route: "DELETE with owner repo repo_type language"
    Route->>Route: "isDeleteProjectCachePayload"
    Route->>Cache: "DELETE with URLSearchParams"
    Cache-->>Route: "Backend status and response"
    Route-->>UI: "Success message or forwarded error"
```
Sources: [src/components/ProcessedProjects.tsx:61-79](), [src/components/ProcessedProjects.tsx:114-138](), [src/app/api/wiki/projects/route.ts:21-36](), [src/app/api/wiki/projects/route.ts:38-73](), [src/app/api/wiki/projects/route.ts:75-104]()

Sources: [src/app/api/wiki/projects/route.ts:13-36](), [src/app/api/wiki/projects/route.ts:38-104](), [src/app/api/wiki/tasks/[task_id]/route.ts:3-25](), [src/components/ProcessedProjects.tsx:61-91](), [src/components/ProcessedProjects.tsx:114-138](), [src/app/wiki/projects/page.tsx:7-19]()

### Authentication & Status

`GET /api/auth/status` forwards a GET request to `${TARGET_SERVER_BASE_URL}/auth/status` with a JSON content-type header. On success it parses and returns the backend JSON. On a non-success backend response it returns an error JSON with the backend status; on an exception it logs the error and returns status `500`. [src/app/api/auth/status/route.ts:3-31]()

`POST /api/auth/validate` parses the incoming JSON and forwards it as the body of a POST to `${TARGET_SERVER_BASE_URL}/auth/validate`. It returns parsed backend JSON on success, maps a backend failure to an error JSON with the backend status, and returns status `500` if forwarding throws. [src/app/api/auth/validate/route.ts:3-34]()

Sources: [src/app/api/auth/status/route.ts:3-31](), [src/app/api/auth/validate/route.ts:3-34]()

## Environment Variables

The Next.js configuration and route handlers use backend URL environment variables with local defaults. The naming differs between the general proxy configuration and wiki-project route. [next.config.ts:3-3](), [src/app/api/auth/status/route.ts:3-3](), [src/app/api/chat/stream/route.ts:3-5](), [src/app/api/wiki/projects/route.ts:33-36](), [src/app/api/wiki/tasks/[task_id]/route.ts:3-3]()

| Variable | Used by | Default |
|---|---|---|
| `SERVER_BASE_URL` | `next.config.ts`, auth status and validation handlers, chat stream handler, and wiki task status handler. [next.config.ts:3-3](), [src/app/api/auth/status/route.ts:3-3](), [src/app/api/auth/validate/route.ts:3-3](), [src/app/api/chat/stream/route.ts:3-5](), [src/app/api/wiki/tasks/[task_id]/route.ts:3-3]() | `http://localhost:8001` |
| `PYTHON_BACKEND_HOST` | Wiki-project listing and cache-deletion handler. [src/app/api/wiki/projects/route.ts:33-36]() | `http://localhost:8001` |

The Dockerfile sets `SERVER_BASE_URL=http://localhost:${PORT:-8001}` and sets `PORT=8001` in the image configuration, so the default backend URL in that deployment configuration resolves to `http://localhost:8001`. [Dockerfile:105-109]()

Sources: [next.config.ts:3-3](), [src/app/api/auth/status/route.ts:3-3](), [src/app/api/auth/validate/route.ts:3-3](), [src/app/api/chat/stream/route.ts:3-5](), [src/app/api/wiki/projects/route.ts:33-36](), [src/app/api/wiki/tasks/[task_id]/route.ts:3-3](), [Dockerfile:105-109]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/__init__.py](tests/__init__.py)
- [tests/run_tests.py](tests/run_tests.py)

</details>



Overview of the test suite structure, how to run tests, and what each category covers. DeepWiki-Open employs a multi-tiered testing strategy to ensure the reliability of its RAG pipeline, LLM integrations, and API endpoints [tests/README.md:3-17](). The test suite is organized into three primary categories: unit tests for isolated component logic, integration tests for end-to-end data flows, and API tests for HTTP/WebSocket interface validation [tests/README.md:5-17]().

### Test Suite Structure

The testing infrastructure is centered around the `tests/` directory, which uses a specialized runner (`tests/run_tests.py`) to manage environment variables and dependency checks [tests/README.md:16](), [tests/run_tests.py:1-182]().

| Category | Directory | Focus | Speed |
| :--- | :--- | :--- | :--- |
| **Unit** | `tests/unit/` | Isolated logic (e.g., response parsing, embedders) | Fast (<1s) [tests/README.md:70-75]() |
| **Integration** | `tests/integration/` | Multi-component workflows (e.g., RAG pipeline) | Medium (1-10s) [tests/README.md:76-81]() |
| **API** | `tests/api/` | REST endpoints and WebSocket connectivity | Slow (5-30s) [tests/README.md:82-87]() |

**Test-to-Code Entity Mapping**

This diagram illustrates how the test categories map to backend code entities and the specific systems they validate.

```mermaid
graph TD
    subgraph "Natural_Language_Test_Space"
        UNIT["tests/unit/"]
        INT["tests/integration/"]
        API_T["tests/api/"]
    end

    subgraph "Code_Entity_Space"
        GOOGLE_EMB["GoogleEmbedderClient"]
        RAG_SYS["api/rag/rag.py"]
        FASTAPI["api/main.py"]
        WS_CHAT["/ws/chat"]
        RUN_TESTS["tests/run_tests.py"]
    end

    UNIT -.->|"Validates parsing in"| GOOGLE_EMB
    INT -.->|"Exercises"| RAG_SYS
    INT -.->|"Uses"| GOOGLE_EMB
    API_T -.->|"Requests to"| FASTAPI
    API_T -.->|"Connects to"| WS_CHAT
    RUN_TESTS -.->|"Orchestrates"| UNIT
```
Sources: [tests/README.md:5-17](), [tests/README.md:70-87](), [tests/run_tests.py:1-182]()

### Execution Orchestration

The project provides a unified test runner, `tests/run_tests.py`, which automates environment validation and test execution [tests/run_tests.py:1-182]().

#### Environment Validation
Before running tests, the environment check verifies local setup parameters such as `GOOGLE_API_KEY`, `OPENAI_API_KEY`, and required packages like `adalflow` and `google-generativeai` [tests/run_tests.py:91-141]().

#### Running Tests
Tests can be executed globally or filtered by category using CLI flags defined in the runner [tests/run_tests.py:142-180]().

```bash
# Run all tests
python tests/run_tests.py

# Run specific categories
python tests/run_tests.py --unit
python tests/run_tests.py --integration
python tests/run_tests.py --api
```
Sources: [tests/README.md:20-40](), [tests/run_tests.py:1-182]()

### Test Categories

#### Unit & Backend Tests
Unit tests focus on individual component reliability without requiring external network calls where possible. This includes validating embedder response parsing and specific fixes for embedding structures in `tests/unit/` [tests/README.md:9-11](). Backend tests extend this to cover configuration fixtures, Pydantic schemas, wiki task lifecycle management, and core services.

For details, see [Unit & Backend Tests](#6.1).

#### Integration & API Tests
Integration tests exercise the full RAG pipeline, involving the interaction between embedders, vector databases, and retrieval logic, primarily via `tests/integration/test_full_integration.py` [tests/README.md:12-13](). API tests in `tests/api/test_api.py` require a running FastAPI server to validate HTTP status codes, JSON response schemas, and WebSocket stream integrity [tests/README.md:14-15]().

For details, see [Integration & API Tests](#6.2).

**System Interaction Flow in Tests**

This diagram shows how the testing infrastructure interacts with the environment and the codebase.

```mermaid
sequenceDiagram
    participant Runner as "run_tests.py"
    participant Unit as "tests/unit/"
    participant Integration as "tests/integration/"
    participant API as "tests/api/"
    participant Server as "api/main.py"

    Runner->>Runner: "check_environment()"
    Note over Runner, API: "Test Execution Phase"
    Runner->>Unit: "Test isolated logic (Embedders)"
    Runner->>Integration: "Exercises RAG Pipeline"
    Note over Integration, Server: "Requires active LLM/Embedder Provider"
    Runner->>API: "Requests to endpoints"
    API->>Server: "HTTP/WS Requests (routers/)"

    Note right of Runner: "Aggregates Results"
```
Sources: [tests/README.md:55-87](), [tests/run_tests.py:1-182]()

---

# Page: Unit & Backend Tests

# Unit & Backend Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/chat/__init__.py](api/chat/__init__.py)
- [api/poetry.lock](api/poetry.lock)
- [api/pyproject.toml](api/pyproject.toml)
- [api/rag/pipeline.py](api/rag/pipeline.py)
- [api/services/deep_research.py](api/services/deep_research.py)
- [api/services/wiki/structure.py](api/services/wiki/structure.py)
- [tests/backend/services/test_deep_research.py](tests/backend/services/test_deep_research.py)
- [tests/backend/services/test_wiki_structure.py](tests/backend/services/test_wiki_structure.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_repository.py](tests/test_repository.py)
- [tests/unit/__init__.py](tests/unit/__init__.py)
- [tests/unit/test_chat.py](tests/unit/test_chat.py)
- [tests/unit/test_google_embedder.py](tests/unit/test_google_embedder.py)

</details>



## Purpose and Scope

This page describes tests for backend components and services: isolated tests under `tests/unit/`, service and router tests under `tests/backend/`, and the repository/configuration tests at `tests/test_config.py` and `tests/test_repository.py`. The test suite covers embedding and chat abstractions, wiki generation and parsing, research helpers, file selection, and repository operations. [tests/unit/test_chat.py:1-57](), [tests/backend/services/test_wiki_structure.py:1-169](), [tests/backend/services/test_deep_research.py:1-43](), [tests/test_config.py:1-83](), [tests/test_repository.py:1-85]()

Sources: [tests/unit/test_chat.py:1-57](), [tests/backend/services/test_wiki_structure.py:1-169](), [tests/backend/services/test_deep_research.py:1-43](), [tests/test_config.py:1-83](), [tests/test_repository.py:1-85]()

---

## Overview of Test Suite & Environment Requirements

The test files described here cover unit-level provider and service helpers, backend service behavior, and shared configuration and repository utilities. The table focuses on the tests with implementation details available in the current source set. [tests/unit/test_chat.py:1-57](), [tests/backend/services/test_wiki_structure.py:1-169](), [tests/backend/services/test_deep_research.py:1-43](), [tests/test_config.py:1-83](), [tests/test_repository.py:1-85]()

| Test File | Focus Area | Key Components Tested |
|:---|:---|:---|
| `tests/unit/test_google_embedder.py` | Google Embedder | Google embedding tests; the test file is identified in the supplied file inventory, but its test details are not included here. |
| `tests/unit/test_chat.py` | Chat Streamer Registry | `ChatStreamer._registry` and `ChatStreamer.create()` provider mapping [tests/unit/test_chat.py:17-57]() |
| `tests/backend/services/test_wiki_task.py` | Wiki Lifecycle | Wiki task service tests; the file is identified in the existing page, but its implementation is not included in the current file contents. |
| `tests/backend/services/test_wiki_structure.py` | Structure & Parsing | `parse_wiki_structure`, `read_repo_file_tree`, `detect_default_branch`, malformed and truncated XML handling [tests/backend/services/test_wiki_structure.py:41-169]() |
| `tests/backend/routers/test_wiki_tasks_api.py` | Task Endpoints | Wiki task router tests; the file is identified in the existing page, but its implementation is not included in the current file contents. |
| `tests/backend/services/test_wiki_content.py` | URL & Citations | Wiki content service tests; the file is identified in the existing page, but its implementation is not included in the current file contents. |
| `tests/backend/services/test_deep_research.py` | Deep Research | `is_continue_research_prompt` and `latest_research_topic` [tests/backend/services/test_deep_research.py:15-43]() |
| `tests/test_config.py` | File Filtering | `iterate_files` default, inclusion, exclusion, and root-relative behavior [tests/test_config.py:23-83]() |
| `tests/test_repository.py` | Repository Operations | `Repo` local/remote status, clone conditions, and token masking [tests/test_repository.py:10-71]() |

The provided environment does not include the test configuration or provider-specific test source needed to establish a definitive list of required environment variables. The backend dependency manifest includes `pytest` as a development dependency; the tests shown also use pytest fixtures and parametrization. [api/pyproject.toml:44-45](), [tests/backend/services/test_wiki_structure.py:1-7](), [tests/test_config.py:1-3]()

Sources: [tests/unit/test_chat.py:17-57](), [tests/backend/services/test_wiki_structure.py:1-169](), [tests/backend/services/test_deep_research.py:15-43](), [tests/test_config.py:23-83](), [tests/test_repository.py:10-71](), [api/pyproject.toml:44-45]()

---

## Embedder Unit Tests

`tests/unit/test_google_embedder.py` is listed in the supplied file inventory as an embedder unit test. Its contents were not included, so this page does not infer its exact assertions, external-service behavior, or environment-variable requirements. The backend ingestion pipeline provides relevant implementation context: `read_all_documents` uses configured file iteration, calculates token counts, constructs `Document` records, and associates metadata used downstream in embedding and indexing. [api/rag/pipeline.py:73-164]()

### Google Embedder Test Scope

The test inventory identifies Google embedder coverage, but does not provide the test functions or their setup. For details on individual assertions or whether the test contacts a live provider, consult `tests/unit/test_google_embedder.py`. The available pipeline code shows that document ingestion relies on `iterate_files`, `count_tokens`, and `Document` metadata; it does not establish the specific behavior tested by the Google embedder test. [api/rag/pipeline.py:73-164]()

Title: "Embedding Test Scope and Pipeline Context"

```mermaid
graph TD
    subgraph "Natural Language Space"
        RepoFiles["Repository Files"]
        DocumentContent["Document Text"]
        EmbeddingTest["Google Embedder Unit Test"]
    end

    subgraph "Code Entity Space"
        TestFile["tests/unit/test_google_embedder.py"]
        ReadAll["read_all_documents"]
        Iterate["api.config.iterate_files"]
        Count["count_tokens"]
        Document["adalflow.core.types.Document"]
        Pipeline["api/rag/pipeline.py"]
    end

    RepoFiles --> ReadAll
    ReadAll --> Iterate
    ReadAll --> Count
    ReadAll --> Document
    Document --> DocumentContent
    EmbeddingTest --> TestFile
    Pipeline --> ReadAll
```

Sources: [api/rag/pipeline.py:73-164]()

---

## ChatStreamer Registry Unit Tests

`tests/unit/test_chat.py` checks that provider names map to the expected `ChatStreamer` subclasses and that `ChatStreamer.create()` returns an instance of the registered class. The tests cover nine provider keys and verify that an unknown provider raises `RuntimeError` with a “not registered” message. [tests/unit/test_chat.py:17-57]()

### Provider Registration & Instantiation

The provider mapping is asserted directly against `ChatStreamer._registry`. The construction test replaces each expected subclass’s initializer with a no-op, calls `ChatStreamer.create(provider=..., model=..., model_config=...)`, and checks the returned object’s type. This isolates registry selection from provider-client initialization. [tests/unit/test_chat.py:17-53]()

`api.chat` exports `ChatStreamer`, `prompt_builder`, and `is_token_limit_error`; the test imports the registry abstraction and concrete streamers from `api.chat` and `api.chat._stream`. [api/chat/__init__.py:1-21](), [tests/unit/test_chat.py:1-14]()

Title: "ChatStreamer Provider Names Mapped to Code Entities"

```mermaid
graph TD
    subgraph "Natural Language Space"
        ProviderKey["Provider Name"]
        CreateRequest["Create Streamer Request"]
        UnknownProvider["Unregistered Provider"]
    end

    subgraph "Code Entity Space"
        Registry["ChatStreamer._registry"]
        Create["ChatStreamer.create()"]
        Ollama["OllamaChatStreamer"]
        OpenRouter["OpenRouterChatStreamer"]
        OpenAI["OpenAIChatStreamer"]
        Azure["AzureChatStreamer"]
        Bedrock["BedrockChatStreamer"]
        DashScope["DashScopeChatStreamer"]
        Google["GoogleGenerativeChatStreamer"]
        LiteLLM["LiteLLMChatStreamer"]
        Anthropic["AnthropicChatStreamer"]
        RuntimeError["RuntimeError"]
    end

    ProviderKey --> Registry
    Registry -->|"ollama"| Ollama
    Registry -->|"openrouter"| OpenRouter
    Registry -->|"openai"| OpenAI
    Registry -->|"azure"| Azure
    Registry -->|"bedrock"| Bedrock
    Registry -->|"dashscope"| DashScope
    Registry -->|"google"| Google
    Registry -->|"litellm"| LiteLLM
    Registry -->|"anthropic"| Anthropic
    CreateRequest --> Create
    Create --> Registry
    UnknownProvider --> Create
    Create --> RuntimeError
```

Sources: [tests/unit/test_chat.py:17-57](), [api/chat/__init__.py:1-21]()

---

## Wiki Generation Task, Structure, & API Tests

The available backend service test source exercises wiki structure utilities, including parsing generated XML, reading a repository file tree, and identifying a default branch. The existing page also identifies wiki lifecycle and task-router tests, but those test files are not included in the current file contents; their individual assertions and request/response behavior therefore cannot be verified here. [tests/backend/services/test_wiki_structure.py:1-169]()

### Structure Parsing and Recovery

`test_parse_comprehensive` checks title and description extraction, page IDs, file paths, related-page references, importance, sections, and root-section calculation. `test_parse_concise_ignores_sections` verifies that concise parsing returns pages without sections or root sections. [tests/backend/services/test_wiki_structure.py:41-63]()

The parser is also tested with a bare ampersand, malformed XML that triggers regex fallback, and input with no parseable structure that should raise `ValueError`. The truncated-response test verifies that complete page and section blocks survive an incomplete response, while the incomplete page block is dropped; a separate test confirms that truncation without a `<wiki_structure>` opening tag remains an error. [tests/backend/services/test_wiki_structure.py:65-88](), [tests/backend/services/test_wiki_structure.py:111-169]()

The tested service functions are `parse_wiki_structure`, `read_repo_file_tree`, and `detect_default_branch`. The file-tree test creates a small temporary repository and checks that README and source files are included, while hidden files and `__pycache__` content are excluded. The branch test checks the fallback result for a non-git directory. [tests/backend/services/test_wiki_structure.py:3-7](), [tests/backend/services/test_wiki_structure.py:91-109]()

### Task Lifecycle and API Tests

The existing page identifies `tests/backend/services/test_wiki_task.py` and `tests/backend/routers/test_wiki_tasks_api.py` as wiki task lifecycle and task API coverage. Their source is not included in the current file contents, so exact lifecycle assertions, endpoint response details, and SSE event semantics cannot be independently documented here. [tests/backend/services/test_wiki_structure.py:1-7]()

Title: "Wiki Structure Parsing: Input to Tested Service Functions"

```mermaid
graph TD
    subgraph "Natural Language Space"
        WikiXML["Generated Wiki Structure XML"]
        ConciseMode["Concise Wiki Request"]
        ComprehensiveMode["Comprehensive Wiki Request"]
        TruncatedResponse["Truncated Model Response"]
        RepoTree["Local Repository Tree"]
    end

    subgraph "Code Entity Space"
        Parse["parse_wiki_structure()"]
        WikiStructureModel["WikiStructureModel"]
        ParsePages["_page_from_element()"]
        RegexPages["_pages_via_regex()"]
        ParseSections["_parse_sections()"]
        RegexSections["_sections_via_regex()"]
        ReadTree["read_repo_file_tree()"]
        Iterate["api.config.iterate_files"]
        DetectBranch["detect_default_branch()"]
    end

    WikiXML --> Parse
    ConciseMode --> Parse
    ComprehensiveMode --> Parse
    TruncatedResponse --> Parse
    Parse --> ParsePages
    Parse --> RegexPages
    Parse --> ParseSections
    Parse --> RegexSections
    Parse --> WikiStructureModel
    RepoTree --> ReadTree
    ReadTree --> Iterate
    RepoTree --> DetectBranch
```

Sources: [api/services/wiki/structure.py:20-26](), [api/services/wiki/structure.py:54-65](), [api/services/wiki/structure.py:73-85](), [api/services/wiki/structure.py:88-142](), [api/services/wiki/structure.py:151-187](), [tests/backend/services/test_wiki_structure.py:41-169]()

---

## Content Processing & Repository Operations

### Wiki Content and Citations

The existing page identifies `tests/backend/services/test_wiki_content.py` as coverage for `generate_file_url` and `post_process_wiki_content`, including citation processing. The test source is not present in the current file contents, so its exact input formats and expected output are not restated here. [tests/backend/services/test_wiki_structure.py:1-7]()

### Deep Research Service

`is_continue_research_prompt` recognizes the exact continuation prompt after trimming whitespace and applying case-insensitive comparison. `latest_research_topic` scans messages in reverse order, ignores non-user messages and continuation prompts, and returns the first non-empty user message after trimming; if none exists, it returns `None`. [api/services/deep_research.py:7-28]()

The tests verify that a continuation uses the latest prior user question, prompt matching is exact and case-insensitive, a continuation-only history has no topic, and the latest user question wins with surrounding whitespace removed. [tests/backend/services/test_deep_research.py:15-43]()

### File Filtering & Repository Management

`tests/test_config.py` creates a fixture repository containing ordinary files, lock files, a hidden directory, and a nested source file. It checks default filtering, inclusion by directory or file, exclusion by directory, and behavior when the repository root itself is nested under directories named `tmp`, `build`, or `docs`. The tests establish that filtering is relative to the supplied root rather than incorrectly matching ancestor directory names. [tests/test_config.py:6-19](), [tests/test_config.py:23-83]()

`tests/test_repository.py` checks `Repo.is_local`, remote repository initial state, failure when git support is disabled, successful clone behavior using a mocked `git.Repo.clone_from`, and masking of an access token in a git clone error. It also defines network-marked GitHub and GitLab clone tests, which invoke `Repo.download()` against remote repositories. [tests/test_repository.py:10-71](), [tests/test_repository.py:73-85]()

Sources: [api/services/deep_research.py:7-28](), [tests/backend/services/test_deep_research.py:15-43](), [tests/test_config.py:6-83](), [tests/test_repository.py:10-85]()

---

## Execution Guide

The backend project declares `pytest` as a development dependency. Run the unit and backend test directories with pytest; individual test files can be selected for focused runs. The current file contents do not include a pytest configuration or test orchestrator, so this section does not specify additional options or environment setup. [api/pyproject.toml:44-45]()

```bash
pytest tests/unit tests/backend
pytest tests/backend/services/test_wiki_structure.py
```

Sources: [api/pyproject.toml:44-45](), [tests/backend/services/test_wiki_structure.py:1-7]()

---

# Page: Integration & API Tests

# Integration & API Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/chat/_prompts.py](api/chat/_prompts.py)
- [api/routers/wiki.py](api/routers/wiki.py)
- [api/schemas/chat.py](api/schemas/chat.py)
- [src/utils/contentDisposition.ts](src/utils/contentDisposition.ts)
- [src/utils/websocketClient.ts](src/utils/websocketClient.ts)
- [tests/api/__init__.py](tests/api/__init__.py)
- [tests/api/test_api.py](tests/api/test_api.py)
- [tests/backend/routers/test_wiki_export.py](tests/backend/routers/test_wiki_export.py)
- [tests/frontend/contentDisposition.test.mjs](tests/frontend/contentDisposition.test.mjs)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/test_full_integration.py](tests/integration/test_full_integration.py)
- [tests/run_tests.py](tests/run_tests.py)

</details>



## Purpose and scope

This page covers the integration-test script, API endpoint tests, frontend node tests, backend export test routes, the test runner, and the pytest configuration available in the codebase. The integration script checks configuration loading and embedder selection, including the `DEEPWIKI_EMBEDDER_TYPE` environment override [tests/integration/test_full_integration.py:1-124](). The API test script (`tests/api/test_api.py`) verifies streaming chat completion endpoints over HTTP [tests/api/test_api.py:7-48](), and frontend tests validate utilities like content disposition header decoding using Node.js test runners [tests/frontend/contentDisposition.test.mjs:1-35]().

Sources: [tests/integration/test_full_integration.py:1-124](), [tests/api/test_api.py:7-48](), [tests/frontend/contentDisposition.test.mjs:1-35]()

---

## Test Orchestration (`run_tests.py` & `pytest.ini`)

`tests/run_tests.py` provides a command-line test runner for the `unit`, `integration`, and `api` directories. It adds the project root to `sys.path`, checks the environment, selects directories based on command-line flags, and runs each discovered `test_*.py` file as a subprocess with the project root as its working directory [tests/run_tests.py:14-16](), [tests/run_tests.py:19-45](), [tests/run_tests.py:47-89](), [tests/run_tests.py:142-178]().

Before running tests, `check_environment()` looks for a project-root `.env` file and loads it when present [tests/run_tests.py:91-101](). It reports whether `GOOGLE_API_KEY` and `OPENAI_API_KEY` are set, and checks whether `adalflow`, `google.generativeai`, and `requests` can be imported [tests/run_tests.py:105-140]().

### Test categories and execution flow

The runner accepts `--unit`, `--integration`, `--api`, and `--check-env`. With no category flag, it selects all three directories [tests/run_tests.py:142-174](). For each selected directory it discovers files matching `test_*.py`, sorts them, and invokes each file with the current Python interpreter [tests/run_tests.py:47-70]().

| Category | Runner behavior | Notes |
| --- | --- | --- |
| Unit | Selects the `unit` directory when `--unit` is passed [tests/run_tests.py:162-166](). | The runner launches discovered test files as subprocesses [tests/run_tests.py:53-70](). |
| Integration | Selects the `integration` directory when `--integration` is passed [tests/run_tests.py:166-168](). | The included integration script exercises configuration and embedder selection [tests/integration/test_full_integration.py:9-124](). |
| API | Selects the `api` directory when `--api` is passed [tests/run_tests.py:168-169](). | Executes HTTP and endpoint validation tests such as `tests/api/test_api.py` [tests/api/test_api.py:7-48](). |
| Environment check | Runs `check_environment()` before handling `--check-env`; that flag returns without running test files [tests/run_tests.py:156-160](). | Checks `.env`, API keys, and Python dependencies [tests/run_tests.py:91-140](). |

The runner executes test files directly rather than invoking pytest. Separately, `pytest.ini` configures pytest with `testpaths = test`, filename patterns `test_*.py` and `*_test.py`, class pattern `Test*`, function pattern `test_*`, and markers for `unit`, `integration`, `slow`, and `network` [pytest.ini:1-16]().

Sources: [tests/run_tests.py:14-178](), [pytest.ini:1-16]()

---

## Full Integration Tests (`test_full_integration.py`)

`tests/integration/test_full_integration.py` tests configuration registration and Google AI embedder selection wiring [tests/integration/test_full_integration.py:9-124](). It executes through a `main()` loop, counting successful returns and exiting with status 0 only if all checks pass [tests/integration/test_full_integration.py:126-163]().

### Key validation functions

1. `test_config_loading()` imports `configs` and `CLIENT_CLASSES` from `api.config`, verifying that `embedder_google` configuration and `GoogleEmbedderClient` exist [tests/integration/test_full_integration.py:9-42]().
2. `test_embedder_selection()` imports `get_embedder_type()`, `is_google_embedder()`, and `get_embedder()`, validating factory instantiation [tests/integration/test_full_integration.py:44-72]().
3. `test_google_embedder_with_env()` sets `DEEPWIKI_EMBEDDER_TYPE=google`, reloads `api.config`, and instantiates the Google embedder before restoring the original environment state [tests/integration/test_full_integration.py:74-124]().

### Data flow: configuration to embedder factory

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        EnvValue["DEEPWIKI_EMBEDDER_TYPE=google"]
        GoogleEmbedding["GoogleAIEmbeddingSelection"]
    end

    subgraph "CodeEntitySpace"
        TestOverride["test_google_embedder_with_env"]
        ConfigReload["importlib.reload(api.config)"]
        EmbedderType["get_embedder_type"]
        EmbedderConfig["get_embedder_config"]
        Factory["get_embedder"]
        Registry["CLIENT_CLASSES"]
    end

    EnvValue --> TestOverride
    TestOverride --> ConfigReload
    ConfigReload --> EmbedderType
    ConfigReload --> EmbedderConfig
    GoogleEmbedding --> Factory
    EmbedderType --> Factory
    EmbedderConfig --> Factory
    Factory --> Registry
```

Sources: [tests/integration/test_full_integration.py:9-124]()

---

## API & Streaming Tests (`tests/api/test_api.py` & Backend Tests)

`tests/api/test_api.py` provides an HTTP endpoint test helper (`test_streaming_endpoint`) that issues a POST request to `http://localhost:8000/chat/completions/stream` with a `repo_url` and `messages` payload, reading chunked streaming responses via `requests.post(..., stream=True)` [tests/api/test_api.py:7-48]().

Additionally, backend tests such as `tests/backend/routers/test_wiki_export.py` test FastAPI routers using `TestClient`, asserting correct Content-Disposition headers and UTF-8 encoding support for wiki exports [tests/backend/routers/test_wiki_export.py:7-49]().

### Data flow: API test request execution

```mermaid
flowchart LR
    subgraph "NaturalLanguageAndTestOperationSpace"
        RunApi["RunAPIEndpointTest"]
        HttpStream["StreamChatCompletionsRequest"]
    end

    subgraph "CodeEntitySpace"
        TestStream["test_streaming_endpoint"]
        RequestsPost["requests.post"]
        StreamEndpoint["/chat/completions/stream"]
        TestClientExport["test_export_wiki_content_disposition"]
        FastApiTestClient["TestClient(app)"]
    end

    RunApi --> TestStream
    TestStream --> RequestsPost
    RequestsPost --> StreamEndpoint
    HttpStream --> TestStream
    RunApi --> TestClientExport
    TestClientExport --> FastApiTestClient
```

Sources: [tests/api/test_api.py:7-48](), [tests/backend/routers/test_wiki_export.py:7-49]()

---

## Frontend Node Tests (`contentDisposition.test.mjs`)

Frontend utility behavior is verified using Node.js native test runners. For instance, `tests/frontend/contentDisposition.test.mjs` tests `filenameFromContentDisposition` from `src/utils/contentDisposition.ts`, ensuring proper fallback handling, percent-encoding decoding (such as RFC 6266 `filename*=UTF-8''` headers), and ASCII normalization [tests/frontend/contentDisposition.test.mjs:1-35](), [src/utils/contentDisposition.ts:1-24]().

Sources: [tests/frontend/contentDisposition.test.mjs:1-35](), [src/utils/contentDisposition.ts:1-24]()

---

## Running the Test Suite

The custom runner checks environment variables and dependencies before executing test files [tests/run_tests.py:91-178]().

| Goal | Invocation |
| --- | --- |
| Run all categories | `python tests/run_tests.py` [tests/run_tests.py:171-178]() |
| Run integration tests only | `python tests/run_tests.py --integration` [tests/run_tests.py:166-168]() |
| Run API tests only | `python tests/run_tests.py --api` [tests/run_tests.py:168-169]() |
| Check environment only | `python tests/run_tests.py --check-env` [tests/run_tests.py:150-160]() |

Sources: [tests/run_tests.py:91-178]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [api/config.py](api/config.py)
- [src/app/[owner]/[repo]/page.tsx](src/app/[owner]/[repo]/page.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/Ask.tsx](src/components/Ask.tsx)

</details>



This page provides definitions for codebase-specific terminology, architectural concepts, and domain-specific abbreviations used throughout the DeepWiki-Open project.

## Core Concepts & Terminology

### RAG (Retrieval-Augmented Generation)
The core architectural pattern used to provide LLMs with repository-specific context. Instead of relying solely on pre-trained knowledge, the system retrieves relevant code snippets from a local vector database to answer queries.
*   **Implementation**: Handled by the `RAG` class and associated retriever infrastructure.
*   **Data Flow**:
    1.  User query is received via WebSocket in `api/routers/chat.py`.
    2.  Query is embedded using a selected provider configured via `api/config.py`.
    3.  `FAISSRetriever` finds top-k matching documents using FAISS.
    4.  Context is injected into the prompt via prompt builders.
*   **Sources**: [api/config.py:1-192]()

### Wiki Task & Generation
A task-based system for generating documentation asynchronously. The backend manages these as long-running processes, allowing the frontend to subscribe to progress updates via Server-Sent Events (SSE).
*   **WikiTask**: In-memory runtime state for one repository's generation process, including status, pages done, and the generated structure [api/services/wiki/tasks.py:12-30]().
*   **TaskRegistry**: Manages concurrent tasks, ensuring concurrency limits are respected via semaphores and locks.
*   **State Machine**: Tasks move through states like `PENDING`, `INDEXING`, `DETERMINING_STRUCTURE`, `GENERATING`, and terminal `COMPLETED` or `FAILED` states [api/schemas/repo.py:23-30]().
*   **Frontend Subscription**: The `RepoWikiPage` component uses `subscribeWikiTask` to listen for SSE events [src/app/[owner]/[repo]/page.tsx:13-18]().
*   **Sources**: [src/app/[owner]/[repo]/page.tsx:13-18](), [api/schemas/repo.py:23-30](), [api/services/wiki/__init__.py:1-30]()

### Deep Research
An agentic, multi-turn research process that iteratively investigates complex technical topics by traversing the repository multiple times.
*   **Frontend Logic**: Managed in the `Ask` component [src/components/Ask.tsx:1-1427]().
*   **State Tracking**: Uses `ResearchStage` to track progress through stages [src/components/Ask.tsx:61-66]().
*   **Trigger**: Activated by selecting the `deep_research` mode in the UI chat modes [src/components/Ask.tsx:34-41]().
*   **Sources**: [src/components/Ask.tsx:1-1427]()

### Codemap
A structured, code-centric guided tour feature that provides grounded explanations of codebases with citations.
*   **Two-Phase Pipeline**: The backend service generates structured codemaps and enriches them with diagrams and grounding [src/components/Ask.tsx:16-21]().
*   **Frontend Rendering**: Uses the `CodeMap` component to display execution and analysis phases [src/components/Ask.tsx:6-6]().
*   **WebSocket Connection**: Uses `createCodemapWebSocket` for NDJSON event streaming [src/components/Ask.tsx:16-21]().
*   **Sources**: [src/components/Ask.tsx:1-1427]()

### Wiki Structure
A hierarchical representation of the generated documentation, consisting of Sections and Pages.
*   **WikiPage**: Contains the markdown content, importance level, and associated file paths [src/app/[owner]/[repo]/page.tsx:33-43]().
*   **WikiSection**: Groups related `WikiPage` IDs and subsections [src/app/[owner]/[repo]/page.tsx:27-31]().
*   **Comprehensive vs. Concise**: Two generation modes that determine the depth and detail of the tree [src/app/page.tsx:91-91]().
*   **Cache Logic**: Caching is handled via file system utilities and `getCacheKey` using parameters like repository type, owner, repo, and language [src/app/[owner]/[repo]/page.tsx:98-100](), [api/services/wiki/io.py:1-10]()
*   **Sources**: [src/app/[owner]/[repo]/page.tsx:27-43](), [src/app/[owner]/[repo]/page.tsx:98-100](), [src/app/page.tsx:91-91]()

---

## Technical Abbreviations & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AdalFlow** | The library used for building the RAG pipeline and managing LLM clients. | [api/config.py:21-23]() |
| **Embedder** | A component that converts text into numerical vectors. | [api/config.py:178-188]() |
| **Retriever** | Uses FAISS to perform similarity searches across embeddings. | [api/config.py:1-192]() |
| **Generator** | The LLM client responsible for producing text content. | [api/config.py:157-174]() |
| **Dashscope** | Alibaba Cloud's model service, supported via `DashscopeClient`. | [api/config.py:80-80]() |
| **Ollama** | Tool for running models locally (e.g., `qwen3:1.7b`). | [api/config.py:77-77]() |
| **BedrockClient** | AWS Bedrock client supporting models like Claude 3. | [api/config.py:78-78]() |
| **LiteLLMClient** | A client supporting multi-provider integration via LiteLLM. | [api/config.py:75-75]() |

*   **Sources**: [api/config.py:21-82](), [api/config.py:157-188]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Backend
This diagram maps high-level RAG and API concepts to specific Python classes and routers.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A[""How_does_auth_work?""]
    end

    subgraph CodeEntitySpace_Backend
        B["chat_router_api/routers/chat.py"]
        C["RAG_api/rag/rag.py"]
        D["Pipeline_api/rag/pipeline.py"]
        E["FAISSRetriever_adalflow"]
        F["get_embedder_api/config.py"]
        G["TaskRegistry_api/services/wiki/tasks.py"]
        H["OpenAIClient_api/clients/openai.py"]
        I["OllamaClient_api/clients/ollama.py"]
        J["WikiTask_api/services/wiki/tasks.py"]
    end

    A -->|"WebSocket_JSON"| B
    B -->|"Execute"| C
    C -->|"prepare_retriever()"| D
    D -->|"Similarity_Search"| E
    C -->|"Vectorize"| F
    B -->|"ManageTasks"| G
    G -->|"TrackState"| J
    B -->|"CallClient"| H
    B -->|"CallClient"| I
```
*   **Sources**: [api/config.py:21-82](), [api/services/wiki/__init__.py:1-30]()

### Natural Language to Code Entity Mapping: Frontend
This diagram maps UI elements to React components and logic.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UI1[""Generate_Wiki"_Button"]
        UI2[""Ask"_Chat_Interface"]
        UI3[""Codemap"_Mode"]
        UI4[""Model_Settings""]
    end

    subgraph CodeEntitySpace_Frontend
        FE1["RepoWikiPage_src/app/[owner]/[repo]/page.tsx"]
        FE2["Ask_src/components/Ask.tsx"]
        FE3["submitWikiTask_src/utils/wikiTask.ts"]
        FE4["LanguageContext_src/contexts/LanguageContext.tsx"]
        FE5["ModelSelectionModal_src/components/ModelSelectionModal.tsx"]
        FE6["createChatWebSocket_src/utils/websocketClient.ts"]
    end

    UI1 -->|"submitWikiTask()"| FE3
    FE3 --> FE1
    UI2 -->|"handleSend()"| FE2
    FE2 -->|"Connect"| FE6
    UI3 -->|"setCodemapMode(true)"| FE2
    UI4 -->|"Open"| FE5
    FE1 -.->|"i18n"| FE4
```
*   **Sources**: [src/app/[owner]/[repo]/page.tsx:1-176](), [src/components/Ask.tsx:1-1427]()

---

## Configuration Keys

The system behavior is managed in `api/config.py`:

*   **`DEEPWIKI_EMBEDDER_TYPE`**: Determines the embedding provider (`openai`, `google`, `ollama`, `bedrock`) [api/config.py:65-65]().
*   **`CONFIG_DIR`**: Path to override the default `api/config/` directory [api/config.py:67-68]().
*   **`CLIENT_CLASSES`**: Registry mapping provider strings to Python client classes [api/config.py:71-82]().
*   **`WIKI_AUTH_MODE`**: Boolean flag to enable/disable wiki generation authentication [api/config.py:59-61]().
*   **`replace_env_placeholders`**: Recursively replaces `${VAR}` placeholders in JSON configuration files with environment variable values [api/config.py:98-128]().

*   **Sources**: [api/config.py:59-82](), [api/config.py:98-128]()