# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fern/docs.yml](fern/docs.yml)
- [fern/docs/pages/api-reference/api-reference.mdx](fern/docs/pages/api-reference/api-reference.mdx)
- [fern/docs/pages/api-reference/sdks.mdx](fern/docs/pages/api-reference/sdks.mdx)
- [fern/docs/pages/providers/api-route.mdx](fern/docs/pages/providers/api-route.mdx)
- [fern/docs/pages/providers/cheaperinference.mdx](fern/docs/pages/providers/cheaperinference.mdx)
- [fern/docs/pages/providers/daoxe.mdx](fern/docs/pages/providers/daoxe.mdx)
- [fern/docs/pages/providers/opper.mdx](fern/docs/pages/providers/opper.mdx)
- [fern/docs/pages/providers/orcarouter.mdx](fern/docs/pages/providers/orcarouter.mdx)
- [fern/docs/pages/providers/overview.mdx](fern/docs/pages/providers/overview.mdx)
- [private_gpt/components/chat/processors/chat_history/memory/tldr_processor.py](private_gpt/components/chat/processors/chat_history/memory/tldr_processor.py)
- [private_gpt/components/engines/chat/event_channel.py](private_gpt/components/engines/chat/event_channel.py)
- [private_gpt/components/ingest/parse_component.py](private_gpt/components/ingest/parse_component.py)
- [private_gpt/launcher.py](private_gpt/launcher.py)

</details>



PrivateGPT is an open-source API layer designed to bridge local or cloud OpenAI-compatible inference servers with production-ready AI application architectures [README.md:1-18](). Rather than running models directly, PrivateGPT acts as an orchestration and serving layer that exposes a Claude-compatible REST API (`/v1/messages`, `/v1/models`, etc.) while natively integrating Retrieval-Augmented Generation (RAG), a comprehensive tool execution pipeline, and a flexible skill framework [README.md:18-46](). 

The system allows developers to build private, agentic AI solutions utilizing local hardware or flexible cloud gateways [fern/docs/pages/providers/overview.mdx:1-13]() without reinventing backend primitives like document parsing, vector indexing, or stream serialization.

### High-Level Architecture

The following diagram illustrates how external clients, the FastAPI application surface, and downstream inference or storage entities interact within the PrivateGPT ecosystem:

```mermaid
graph TD
    subgraph "Client Space"
        Client["ClientSDKOrApp"]
        UI["WorkbenchUI"]
    end
    
    subgraph "PrivateGPT API Layer [private_gpt/launcher.py:130-307]"
        Router["FastAPIRouter [private_gpt/launcher.py:38-54]"]
        InjectorContainer["InjectorContainer [private_gpt/di.py]"]
        ParseComp["ParseComponent [private_gpt/components/ingest/parse_component.py:72-78]"]
    end
    
    subgraph "Inference & Storage"
        InferenceServer["OpenAICompatibleServer"]
        VectorDatabase["VectorStore"]
    end

    Client -->|"Claude API /v1/messages"| Router
    UI -->|"Workbench /ui"| Router
    Router --> InjectorContainer
    InjectorContainer --> ParseComp
    ParseComp --> VectorDatabase
    Router --> InferenceServer
```

Sources: [README.md:18-46](), [private_gpt/launcher.py:38-54](), [private_gpt/launcher.py:130-306](), [private_gpt/components/ingest/parse_component.py:72-78]()

---

## 1.1. Getting Started & Installation

PrivateGPT can be installed via package managers, Docker containers, or source management using `uv` [README.md:49-105](). Running the system requires a running OpenAI-compatible inference endpoint (such as Ollama, vLLM, or llama.cpp) configured via environment variables like `OPENAI_API_BASE` and `OPENAI_EMBEDDING_API_BASE` [README.md:53-104](). 

The installation options cater to diverse deployment targets, ranging from local developer laptops utilizing Homebrew or Python toolchains to containerized production pods. For complete installation instructions, required environment variables, quickstart guides, and Makefile development targets, see [Getting Started & Installation](#1.1).

Sources: [README.md:49-105](), [fern/docs.yml:41-52]()

---

## 1.2. Application Bootstrap & Dependency Injection

The application bootstrap sequence initializes the global environment, loads configuration profiles, runs database migrations, and assembles the FastAPI web server [private_gpt/launcher.py:123-168](). Dependency injection is handled centrally using the `injector` library, managing singleop component lifecycles across routers, engines, and storage layers [private_gpt/launcher.py:85-97](). 

Eager loading mechanisms ensure that critical components are initialized at startup, reducing first-request latency [private_gpt/launcher.py:163-164](). For details on `main.py`, `launcher.py`, `di.py`, `initialize.py`, eager loading strategies, FastAPI app assembly, and injector scopes, see [Application Bootstrap & Dependency Injection](#1.2).

Sources: [private_gpt/launcher.py:85-168](), [fern/docs.yml:50-52]()

---

## 1.3. Configuration & Settings

Configuration is structured around hierarchical YAML files (such as `settings.yaml` and model profiles) combined with Pydantic-based settings models that support runtime validation and environment variable overrides [fern/docs/pages/providers/overview.mdx:105-116](). 

This architecture allows seamless switching between local development settings, test/mock profiles, and production-hardened configurations. For schema specifications, settings loader mechanics, environment override patterns, and test mock configurations, see [Configuration & Settings](#1.3).

Sources: [fern/docs.yml:53-64](), [fern/docs/pages/providers/overview.mdx:105-116]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [fern/docs/pages/getting-started/quickstart.mdx](fern/docs/pages/getting-started/quickstart.mdx)
- [fern/docs/pages/installation/package.mdx](fern/docs/pages/installation/package.mdx)
- [fern/docs/pages/tools/database-tools.mdx](fern/docs/pages/tools/database-tools.mdx)
- [private_gpt/__init__.py](private_gpt/__init__.py)
- [private_gpt/celery/base.py](private_gpt/celery/base.py)
- [private_gpt/cli/main.py](private_gpt/cli/main.py)
- [private_gpt/components/broker/blocking_publisher.py](private_gpt/components/broker/blocking_publisher.py)
- [private_gpt/components/broker/broker_component.py](private_gpt/components/broker/broker_component.py)
- [private_gpt/constants.py](private_gpt/constants.py)
- [private_gpt/paths.py](private_gpt/paths.py)
- [scripts/build_pip_index.py](scripts/build_pip_index.py)
- [scripts/ingest_folder.py](scripts/ingest_folder.py)
- [scripts/set_version.py](scripts/set_version.py)
- [tests/events/interceptors/test_ping_event_interceptor.py](tests/events/interceptors/test_ping_event_interceptor.py)

</details>



This page covers the installation procedures, required environment variables, quickstart workflows, and developer Makefile targets for PrivateGPT. PrivateGPT serves as a private, self-hosted API layer providing Claude-compatible endpoints (`/v1/messages`) backed by any OpenAI-compatible inference server (such as Ollama, vLLM, LM Studio, or LlamaCPP) alongside retrieval-augmented generation (RAG), tools, and background worker queues.

---

## 1. Installation Methods

PrivateGPT can be installed via isolated package tools (`uv` or Homebrew), source checkouts, or pre-built Docker containers. 

### Package & Tool Installation (`uv` and Homebrew)
For consumers running PrivateGPT against an existing LLM server, installation via `uv tool` or Homebrew is recommended [fern/docs/pages/installation/package.mdx:6-7](). 

- **macOS via Homebrew**:
  ```bash
  brew tap zylon-ai/tap
  brew install private-gpt
  ```
- **Any Platform via `uv tool`** (Python 3.11 required):
  ```bash
  uv tool install --python 3.11 \
    --find-links https://wheels.privategpt.dev/packages/ \
    "private-gpt[core]"
  ```
  Additional optional extras can be appended, such as `private-gpt[core,queue]` or database-specific extras like `private-gpt[database-postgres]` [fern/docs/pages/installation/package.mdx:28-41, fern/docs/pages/installation/package.mdx:52-53, fern/docs/pages/tools/database-tools.mdx:31-36]().

### Docker Installation
The project provides a multi-stage `Dockerfile` supporting flexible feature extras (`core`, `ingest`, `media`, `tools`, `database`) [Dockerfile:1-25](). To build or run via Docker:
```bash
docker build --build-arg EXTRAS="core" -t private-gpt .
docker run -p 8080:8080 -e OPENAI_API_BASE=http://host.docker.internal:11434/v1 private-gpt
```

Sources: `fern/docs/pages/installation/package.mdx:6-49`, `fern/docs/pages/tools/database-tools.mdx:27-38`, `Dockerfile:1-102`

---

## 2. Required Environment Variables & Data Storage

PrivateGPT relies on environment variables to locate inference backends and configure persistent data paths. 

### Key Environment Variables

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_BASE` | `https://api.openai.com/v1` | Base URL of your OpenAI-compatible LLM server |
| `OPENAI_API_KEY` | _(empty)_ | API key, if required by your inference backend |
| `OPENAI_EMBEDDING_API_BASE` | same as `OPENAI_API_BASE` | Override URL specifically for embeddings |
| `PORT` | `8080` | Port the FastAPI server listens on |
| `PGPT_HOME` | `~/.local/share/private-gpt` | Root directory for vector stores, models, and caches |
| `PGPT_LLM_AUTO_DISCOVER_MODELS` | `true` | Automatically discover LLM models from `/v1/models` on startup |

### Persistent Data Storage
All local assets (vector database indices, ingested document embeddings, NLTK caches, tokenization maps) are stored under a unified home directory (`PGPT_HOME`) [fern/docs/pages/installation/package.mdx:101-110](). 

```mermaid
graph TD
    sub5["Runtime Environment Space"]
    sub6["Code Entity Space"]

    EnvVar["Environment Variable: PGPT_HOME"] --> PathConst["private_gpt/constants.py:PGPT_HOME"]
    PathConst --> InitBlock["private_gpt/__init__.py:TIKTOKEN_CACHE_DIR"]
    InitBlock --> DataDir["FileSystem: ~/.local/share/private-gpt/"]
    
    DataDir --> VectorStore["Vector Store / Qdrant"]
    DataDir --> NltkCache["NLTK Data Cache"]
    DataDir --> TokenCache["Tiktoken Encodings Cache"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Environment variable mapping to internal storage paths and component bootstrap.*

Sources: `fern/docs/pages/installation/package.mdx:101-127`, `private_gpt/__init__.py:9-22`, `private_gpt/constants.py`

---

## 3. Quickstart Workflow

Getting PrivateGPT running locally involves four steps: installing the package, launching an inference server (such as Ollama or vLLM), configuring endpoint variables, and starting the API server [fern/docs/pages/getting-started/quickstart.mdx:6-141]().

```mermaid
graph TD
    sub7["Natural Language Space"]
    sub8["Code Entity Space"]

    UserCmd["Run CLI Command: private-gpt serve"] --> CliMain["private_gpt/cli/main.py:main()"]
    CliMain --> TyperServe["private_gpt/cli/commands/serve.py:serve_command()"]
    TyperServe --> FastAPIApp["private_gpt/main.py:app"]
    FastAPIApp --> InjectorInit["private_gpt/di.py:create_application_injector()"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Execution flow from CLI invocation to FastAPI application bootstrap and Dependency Injection container setup.*

### Quickstart Execution Steps
1. **Install uv and PrivateGPT**:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   uv tool install --python 3.11 --find-links https://wheels.privategpt.dev/packages/ "private-gpt[core]"
   ```
2. **Start an Inference Server (e.g. Ollama)** [fern/docs/pages/getting-started/quickstart.mdx:50-58]():
   ```bash
   ollama pull qwen3.5:35b
   ollama pull mxbai-embed-large
   ollama serve
   ```
3. **Serve PrivateGPT** [fern/docs/pages/getting-started/quickstart.mdx:110-115]():
   ```bash
   OPENAI_API_BASE=http://localhost:11434/v1 \
     OPENAI_EMBEDDING_API_BASE=http://localhost:11434/v1 \
     private-gpt serve
   ```
4. **Access the Workbench & API**: Open [http://localhost:8080/ui](http://localhost:8080/ui) for the single-page workbench interface or query `http://localhost:8080/v1/messages` for the Anthropic-compatible API.

Sources: `fern/docs/pages/getting-started/quickstart.mdx:6-141`, `private_gpt/cli/main.py:18-68`, `private_gpt/main.py`

---

## 4. Makefile Development Targets

For contributors working within a cloned repository, the `Makefile` exposes standardized targets for running test suites, enforcing code quality, launching development servers, and spawning background worker processes.

### Summary of Development Targets

| Target | Command / Execution | Description |
|---|---|---|
| `test` | `uv run pytest tests` | Cleans test data directories and executes the pytest suite [Makefile:21-24]() |
| `test-changed` | `uv run pytest tests --git-diff` | Runs tests only against git-modified files [Makefile:25-28]() |
| `format` | `uv run ruff format . --check` | Validates code formatting with Ruff [Makefile:36-38]() |
| `lint` | `uv run ruff check ...` | Lints codebase files across `private_gpt`, `tests`, and `scripts` [Makefile:39-41]() |
| `typecheck` | `uv run ty check ...` | Runs typechecking via `ty` [Makefile:46-48]() |
| `dev` | `uv run private-gpt serve --reload ...` | Launches the FastAPI server with hot-reload enabled on port `8080` [Makefile:71-73]() |
| `api-docs` | `python scripts/extract_openapi.py ...` | Exports the OpenAPI JSON schema to `fern/openapi/openapi.json` [Makefile:94-96]() |
| `ingest` | `python scripts/ingest_folder.py ...` | Ingests a local directory of documents using `LocalIngestWorker` [Makefile:100-102](), [scripts/ingest_folder.py:18-141]() |
| `chat-worker` | `./scripts/worker_entrypoint` | Launches an Arq-backed stateful worker for chat loops [Makefile:122-130]() |
| `tools-worker` | `./scripts/worker_entrypoint` | Launches a Celery-backed worker for background tools [Makefile:131-138]() |

Sources: `Makefile:21-139`, `scripts/ingest_folder.py:18-141`

---

# Page: Application Bootstrap & Dependency Injection

# Application Bootstrap & Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [private_gpt/__init__.py](private_gpt/__init__.py)
- [private_gpt/__main__.py](private_gpt/__main__.py)
- [private_gpt/components/broker/blocking_publisher.py](private_gpt/components/broker/blocking_publisher.py)
- [private_gpt/components/broker/broker_component.py](private_gpt/components/broker/broker_component.py)
- [private_gpt/components/chat/processors/chat_history/memory/tldr_processor.py](private_gpt/components/chat/processors/chat_history/memory/tldr_processor.py)
- [private_gpt/components/engines/chat/event_channel.py](private_gpt/components/engines/chat/event_channel.py)
- [private_gpt/components/ingest/parse_component.py](private_gpt/components/ingest/parse_component.py)
- [private_gpt/components/llm/custom/sagemaker.py](private_gpt/components/llm/custom/sagemaker.py)
- [private_gpt/constants.py](private_gpt/constants.py)
- [private_gpt/di.py](private_gpt/di.py)
- [private_gpt/initialize.py](private_gpt/initialize.py)
- [private_gpt/launcher.py](private_gpt/launcher.py)
- [private_gpt/main.py](private_gpt/main.py)
- [private_gpt/paths.py](private_gpt/paths.py)

</details>



## Purpose & Scope
This page details the application bootstrap sequence, process initialization, global configurations, and dependency injection (DI) container architecture within PrivateGPT. It covers how entry points (`main.py`) initialize runtime environments, configure the FastAPI application assembly in `launcher.py`, manage global singletons via `initialize.py`, and bind dependencies using the `injector` framework across execution contexts and HTTP request scopes.

Sources: `[private_gpt/main.py:1-6]`, `[private_gpt/launcher.py:1-168]`, `[private_gpt/initialize.py:1-113]`

---

## Bootstrap Execution Flow
The application launch sequence flows from the ASGI server (such as Uvicorn) loading the module-level FastAPI instance defined in `private_gpt/main.py`, which invokes `create_app()` supplied by `private_gpt/launcher.py`.

```mermaid
graph TD
    A["ASGI Entrypoint"] --> B["private_gpt/main.py"]
    B --> C["get_global_injector() di.py"]
    C --> D["create_app() launcher.py"]
    D --> E["initialize_globals() initialize.py"]
    D --> F["set_global_injector() di.py"]
    D --> G["initialize_observability() initialize.py"]
    D --> H["FastAPI Application Assembly"]
    H --> I["Lifespan Startup & eager_loading()"]
    
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Application initialization data flow bridging entrypoint to launcher assembly.*

Sources: `[private_gpt/main.py:1-6]`, `[private_gpt/launcher.py:130-168]`, `[private_gpt/initialize.py:55-113]`

---

## Dependency Injection & Request Scopes
PrivateGPT utilizes the Python `injector` library for inversion of control. The global injector container is retrieved via `get_global_injector()` and registered during application setup `[private_gpt/main.py:3-6]`, `[private_gpt/launcher.py:130-133]`.

To eliminate performance overhead associated with Starlette's `BaseHTTPMiddleware` (which wraps every chunk and request receive in task groups), PrivateGPT implements a pure ASGI middleware class named `RequestContextMiddleware` `[private_gpt/launcher.py:76-121]`.

```mermaid
graph TD
    sub0["HTTP Request Incoming"] --> A["RequestContextMiddleware.__call__() launcher.py"]
    A --> B{"scope['type'] == 'http'?"}
    B -- Yes --> C["Extract app.state.injector or root_injector"]
    C --> D["request.state.injector = injector"]
    D --> E["reset_bag() context.py"]
    E --> F["_build_principal() launcher.py"]
    F --> G["Principal.set_current() principal.py"]
    G --> H["send_with_trace_headers() launcher.py"]
    H --> I["App Execution / ASGI Call"]
    B -- No --> J["Direct ASGI App Call"]

    style A fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Request context scope injection flow within `RequestContextMiddleware`.*

### Key Dependency Injection Mechanisms
- **Root Injector**: Holds singletons for components such as `PersistenceComponent`, `Settings`, `ParseComponent`, and database connection pools.
- **Request State Binding**: `RequestContextMiddleware` attaches the injector instance directly to `request.state.injector`, enabling endpoints to resolve scoped services dynamically `[private_gpt/launcher.py:94-97]`.
- **Context Isolation**: `reset_bag()` is invoked at the start and finish of each request handler execution to isolate context variables across concurrent tasks running on the same event loop `[private_gpt/launcher.py:99-101, 119-120]`.
- **Principal Propagation**: Extracts configured forwarded headers and cookies via `_build_principal()` to construct an authenticated `Principal` context for the request span `[private_gpt/launcher.py:61-74, 104-108]`.

Sources: `[private_gpt/launcher.py:61-121]`, `[private_gpt/di.py]`

---

## Global Environment & Initialization (`initialize.py`)
Before the FastAPI server begins accepting requests, `initialize_globals()` sets up global runtime defaults required by underlying engines like LlamaIndex and NLTK `[private_gpt/initialize.py:55-103]`:

1. **Embedding Default**: Overrides LlamaIndex's global embedding model settings to `MockEmbedding(384)` to prevent unintended calls to external OpenAI endpoints during bootstrap `[private_gpt/initialize.py:57-58]`.
2. **NLTK Resource Cache**: Configures local NLTK directories (`models/nltk_cache`) and ensures mandatory packages (`punkt_tab`, `punkt`, `averaged_perceptron_tagger_eng`, `stopwords`, `wordnet`) are present, downloading and unzipping them if missing `[private_gpt/initialize.py:60-98]`.
3. **Recursion Limit**: Bumps Python's recursion limit to `5000` to prevent stack overflows when parsing complex nested table structures via `pypdf` or Docling `[private_gpt/initialize.py:100-102]`.
4. **Observability Setup**: If `settings.observability.mode == "otel"`, `initialize_observability()` configures OpenTelemetry tracing exporters `[private_gpt/initialize.py:105-113]`.
5. **Environment & Logging Defaults**: Root log levels, logging formats (`PRETTY_LOG_FORMAT`), third-party log level suppressions (httpx, oras, transformers), and token cache directories are initialized in `private_gpt/__init__.py` `[private_gpt/__init__.py:1-49]`.

Sources: `[private_gpt/initialize.py:1-113]`, `[private_gpt/__init__.py:1-49]`

---

## FastAPI App Assembly & Lifespan
The `create_app()` function builds the primary `FastAPI` instance, configures OpenAPI documentation metadata, sets up CORS middleware, exception handlers, and mounts all REST API routers `[private_gpt/launcher.py:130-168]`.

### Registered Routers
The application aggregates the following routers under the unified FastAPI app:

| Router Module | File Path Reference | Description |
| :--- | :--- | :--- |
| `chat_router` | `private_gpt/server/chat/chat_router.py` | Claude-compatible `/v1/messages` and chat completions. |
| `chat_async_router` | `private_gpt/server/chat_async/chat_async_router.py` | Asynchronous job lifecycle and background queue handling. |
| `completion_router` | `private_gpt/server/completion/completion_router.py` | Legacy text completion endpoints. |
| `content_router` | `private_gpt/server/content/content_router.py` | Artifact and content retrieval. |
| `embeddings_router` | `private_gpt/server/embeddings/embeddings_router.py` | Vector embedding generation (`/v1/embeddings`). |
| `files_router` | `private_gpt/server/files/files_router.py` | File upload and management service. |
| `health_router` | `private_gpt/server/health/health_router.py` | Health checks and liveness probes. |
| `convert_router` | `private_gpt/server/ingest/convert_router.py` | Document format conversion tasks. |
| `ingest_router` | `private_gpt/server/ingest/ingest_router.py` | Ingestion pipeline triggers. |
| `models_router` | `private_gpt/server/models/models_router.py` | Model discovery and metadata endpoints. |
| `primitives_router` | `private_gpt/server/primitives/primitives_router.py` | Search and primitive operation endpoints. |
| `skill_router` | `private_gpt/server/skills/skill_router.py` | Skills registration and execution routes. |
| `tool_router` | `private_gpt/server/tools/tool_router.py` | Tool inspection and execution primitives. |

### Lifespan Event Management
The asynchronous `@asynccontextmanager lifespan` handler manages resource lifecycles during startup and shutdown phases `[private_gpt/launcher.py:142-168]`:
- **Thread Pool Executor**: Configures a dedicated `ThreadPoolExecutor` (capped at `min(500, cpu_count * 50)`) for blocking I/O offloading, preventing GIL contention on the main event loop `[private_gpt/launcher.py:145-155]`.
- **Database Migrations**: Executes `apply_migrations()` to verify that SQLite/Postgres persistence schemas are fully up-to-date `[private_gpt/launcher.py:123-128, 161]`.
- **Eager Loading**: Triggers `eager_loading(root_injector)` to instantiate core runtime singletons and warm up model registries prior to serving requests `[private_gpt/launcher.py:164]`.

Sources: `[private_gpt/launcher.py:38-55]`, `[private_gpt/launcher.py:123-168]`

---

# Page: Configuration & Settings

# Configuration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/arq/lifecycle.py](private_gpt/arq/lifecycle.py)
- [private_gpt/cli/commands/run.py](private_gpt/cli/commands/run.py)
- [private_gpt/cli/commands/serve.py](private_gpt/cli/commands/serve.py)
- [private_gpt/components/embedding/embedding_component.py](private_gpt/components/embedding/embedding_component.py)
- [private_gpt/components/engines/chat/interceptors/ensure_tools_are_flatten_interceptor.py](private_gpt/components/engines/chat/interceptors/ensure_tools_are_flatten_interceptor.py)
- [private_gpt/components/llm/llm_component.py](private_gpt/components/llm/llm_component.py)
- [private_gpt/context/context_propagation.py](private_gpt/context/context_propagation.py)
- [private_gpt/settings/settings.py](private_gpt/settings/settings.py)
- [private_gpt/settings/settings_loader.py](private_gpt/settings/settings_loader.py)
- [settings-mock.yaml](settings-mock.yaml)
- [settings.yaml](settings.yaml)
- [tests/settings/test_settings_loader.py](tests/settings/test_settings_loader.py)

</details>



## Purpose & Scope
This page details the configuration and settings infrastructure of PrivateGPT. It covers the hierarchical `settings.yaml` schema, Pydantic-backed validation models, the settings loading and profiling subsystem (`settings_loader.py`), environment variable interpolation and dynamic model/exporter discovery, and mock/test configuration profiles.

---

## 1. Configuration Schema (`settings.yaml`)
The baseline runtime configuration is defined in `settings.yaml`. It uses embedded environment variable expansion syntax (`${VAR:default}`) to allow seamless overrides via container environment or shell variables [settings.yaml:1-163]().

The schema is partitioned into several top-level sections:
* `server`: Network binding, CORS rules, basic/bearer authentication, SSL, proxying, Swagger/OpenAPI documentation URLs, and static UI paths [settings.yaml:4-42]().
* `data`: Local ingestion controls, folder paths, readers, vision fallbacks, and node limits [settings.yaml:43-60]().
* `observability`: Tracing modes, capture flags, sampling ratios, and exporter arrays (e.g., `jsonl`) [settings.yaml:61-71]().
* `retrieval`: Vector search parameters (`top_k`, maximization, merging recalculations) [settings.yaml:72-76]().
* `chat`: Engine mode, iteration bounds, loop detection, citations, condensation strategies, prompt configurations, and multimodal preprocessing parameters [settings.yaml:77-109]().
* `stream`: Asynchronous broker type, stream expiration limits, and connection pools [settings.yaml:110-117]().
* `llm` & `models`: Default language model pointers, auto-discovery flags, and model definition lists [settings.yaml:118-124]().
* `embedding`: Embedding defaults, discovery flags, and ingestion modes [settings.yaml:125-129]().
* `huggingface`: Credentials, token storage, and `trust_remote_code` safety flags [settings.yaml:130-136]().
* `vectorstore`, `node_store`, `openai`, `docling`: Backend service endpoints, API keys, database choices, and document parser integrations [settings.yaml:137-163]().

Sources: [settings.yaml:1-163]()

---

## 2. Pydantic Settings Models (`private_gpt/settings/settings.py`)
The raw YAML configuration data is mapped to robust Pydantic models defined in `private_gpt/settings/settings.py` [private_gpt/settings/settings.py:1-214](). These models enforce schema constraints, supply default fallback values, and implement custom validators or computed properties.

Key setting model classes include:
* `CorsSettings`: Manages cross-origin resource sharing policies (`enabled`, `allow_credentials`, `allow_origins`, `allow_methods`, `allow_headers`) [private_gpt/settings/settings.py:17-52]().
* `AuthSettings`: Configures authentication state and secrets [private_gpt/settings/settings.py:54-71]().
* `ApiDocSettings`: Controls OpenAPI schema, Swagger UI, and ReDoc mount points [private_gpt/settings/settings.py:72-95]().
* `UiSettings`: Governs static web workbench hosting, complete with a `@field_validator("path")` ensuring paths begin with `/` and lack trailing slashes [private_gpt/settings/settings.py:97-118]().
* `ProxySettings`: Handles HTTP, HTTPS, and SOCKS proxy tunnels with username/password embedding via `_build_proxy_url` and computed `http_server` / `https_server` properties [private_gpt/settings/settings.py:119-211]().

Sources: [private_gpt/settings/settings.py:1-214]()

---

## 3. Profiles & Settings Loader (`private_gpt/settings/settings_loader.py`)
The `private_gpt/settings/settings_loader.py` module discovers active profiles, loads YAML files from configured directories, and merges them sequentially [private_gpt/settings/settings_loader.py:1-197]().

### Active Profiles Resolution
Profiles are assembled into an `active_profiles` list following this precedence order:
1. `"default"` (loads `settings.yaml`) [private_gpt/settings/settings_loader.py:25-26]()
2. `"override"` (if `settings.override.yaml` exists in the settings folder) [private_gpt/settings/settings_loader.py:27-35]()
3. Custom profiles specified via the `PGPT_PROFILES` environment variable (loading `settings-<profile>.yaml`) [private_gpt/settings/settings_loader.py:36-40]()
4. `"test"` profile (automatically appended if `tests.fixtures` is present in `sys.modules`) [private_gpt/settings/settings_loader.py:22-23](), [private_gpt/settings/settings_loader.py:41]()

### Deep Merging Mechanism
Configuration dictionaries loaded from each active profile are merged iteratively using `deep_update` from Pydantic v1 utils [private_gpt/settings/settings_loader.py:10](), [private_gpt/settings/settings_loader.py:45-46]().

```mermaid
title "Profile Loading and Merging Data Flow"
graph TD
    A["_settings_folders"] --> B["load_settings_from_profile"]
    B --> C["settings.yaml (default)"]
    B --> D["settings.override.yaml (override)"]
    B --> E["settings-<profile>.yaml (PGPT_PROFILES)"]
    C --> F["merge_settings"]
    D --> F
    E --> F
    F --> G["deep_update"]
    G --> H["Settings Pydantic Model"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
Sources: [private_gpt/settings/settings_loader.py:1-197]()

---

## 4. Environment Variable Overrides & Dynamic Discovery
Beyond YAML interpolation, PrivateGPT dynamically discovers models and observability exporters directly from environment variables [private_gpt/settings/settings_loader.py:81-197]().

### Model Discovery from Environment
The function `discover_models_from_environment(environ)` parses variables matching `PGPT_MODELS_<MODEL_ID>_<PARAM>` [private_gpt/settings/settings_loader.py:81-148]().
* Double underscores (`__`) are converted into nested Pydantic configuration dictionaries [private_gpt/settings/settings_loader.py:108]().
* Model IDs and parameter keys are automatically lowercased [private_gpt/settings/settings_loader.py:106-107]().

### Exporter Discovery from Environment
Similarly, `discover_exporters_from_environment(environ)` parses variables starting with `PGPT_OBSERVABILITY_EXPORTERS_` to construct runtime exporter configurations without modifying YAML files [private_gpt/settings/settings_loader.py:154-197]().

```mermaid
title "Environment Variable Discovery Pipeline"
graph TD
    I["os.environ"] --> J{"discover_models_from_environment"}
    I --> K{"discover_exporters_from_environment"}
    J --> L["PGPT_MODELS_<ID>_<PARAM>"]
    K --> M["PGPT_OBSERVABILITY_EXPORTERS_<ID>_<FIELD>"]
    L --> N["LLMModelConfig / EmbeddingModelConfig"]
    M --> O["ObservabilityExporterSettings"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
Sources: [private_gpt/settings/settings_loader.py:81-197]()

---

## 5. Test & Mock Settings
For testing and lightweight local evaluation, specialized profile files such as `settings-mock.yaml` are provided [settings-mock.yaml:1-9](). 

`settings-mock.yaml` overrides the environment name to `mock`, sets the language model `mode` to `mock`, and configures embeddings to `local` [settings-mock.yaml:1-9](). When running unit tests via pytest, `test_settings_loader.py` verifies correct environment expansion, fallback chains, and environment-based dictionary unpacking [tests/settings/test_settings_loader.py:1-122]().

Sources: [settings-mock.yaml:1-9](), [tests/settings/test_settings_loader.py:1-122]()

---

# Page: HTTP API Layer

# HTTP API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release_please/.release-please-config.json](.github/release_please/.release-please-config.json)
- [.github/release_please/.release-please-manifest.json](.github/release_please/.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [fern/fern.config.json](fern/fern.config.json)
- [fern/generators.yml](fern/generators.yml)
- [fern/openapi/openapi.json](fern/openapi/openapi.json)
- [private_gpt/server/chat/chat_router.py](private_gpt/server/chat/chat_router.py)
- [private_gpt/server/chat_async/chat_async_router.py](private_gpt/server/chat_async/chat_async_router.py)
- [private_gpt/server/content/content_router.py](private_gpt/server/content/content_router.py)
- [private_gpt/server/skills/skill_models.py](private_gpt/server/skills/skill_models.py)
- [private_gpt/server/skills/skill_router.py](private_gpt/server/skills/skill_router.py)
- [private_gpt/server/tools/tool_router.py](private_gpt/server/tools/tool_router.py)
- [settings-test.yaml](settings-test.yaml)
- [version.txt](version.txt)

</details>



The HTTP API Layer serves as the primary RESTful boundary for PrivateGPT. Built on FastAPI, it exposes a Claude-compatible `/v1` surface designed to handle multi-turn conversations, asynchronous job management, artifact ingestion and retrieval, tool execution, and skill orchestration. All endpoints enforce authentication policies and conform to strict OpenAPI specifications.

```mermaid
graph TD
    Client["ClientApplication"] -->|"/v1/* HTTP Request"| FastApiApp["FastAPIAppInstance"]
    FastApiApp -->|Routing| ChatRouter["chat_router"]
    FastApiApp -->|Routing| ContentRouter["content_router"]
    FastApiApp -->|Routing| SkillRouter["skill_router"]
    
    ChatRouter -->|"/v1/messages"| ChatService["ChatService"]
    ContentRouter -->|"/v1/artifacts"| ContentService["ContentService"]
    SkillRouter -->|"/v1/skills"| SkillService["SkillService"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/server/chat/chat_router.py:22-27](), [private_gpt/server/content/content_router.py:103-108](), [private_gpt/server/skills/skill_router.py:27-32]()*

---

## 2.1 Messages & Chat Endpoints

The core conversational interface is anchored around `/v1/messages`, token counting utilities, and request validation routes. Incoming payloads are mapped into internal `ChatBody` and `ChatRequest` structures, supporting optional tool usage, thinking tokens, citations, and Server-Sent Events (SSE) streaming responses.

For detailed request validation, mapper logic, and streaming mechanics, see [Messages & Chat Endpoints](#2.1).

```mermaid
graph TD
    IncomingReq["PostMessagesRequest"] -->|Validated By| ChatRouter["chat_router"]
    ChatRouter -->|Maps Payload| Mapper["ChatRequestMapper"]
    Mapper -->|Invokes| Svc["ChatService"]
    Svc -->|Returns Stream/Response| StreamingResp["StreamingResponse / Message"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/server/chat/chat_router.py:30-32](), [private_gpt/server/chat/chat_router.py:16-18]()*, [fern/openapi/openapi.json:9-17]()

---

## 2.2 Async Messages & Job Lifecycle

For long-running conversational flows or background task delegation, the API provides asynchronous endpoints under `/v1/messages/async`. These allow clients to start, stream, check status, cancel, or delete background chat jobs managed by the `ChatAsyncFacadeService` and underlying worker handoffs.

For full lifecycle semantics and task execution details, see [Async Messages & Job Lifecycle](#2.2).

*Sources: [private_gpt/server/chat/chat_router.py:19](), [fern/openapi/openapi.json:9-10]()

---

## 2.3 Artifacts, Files & Embeddings Endpoints

Artifact and file management utilities reside under the `/v1/artifacts` router, managed by `ContentService`. These endpoints facilitate document ingestion, tree-structured content node retrieval (`ContentTree`), listing, deletion, vector embedding operations (`/v1/embeddings`), and health checks.

For node filtering rules, payload limits, and ingestion specifications, see [Artifacts, Files & Embeddings Endpoints](#2.3).

```mermaid
graph TD
    Client["APIClient"] -->|"/v1/artifacts/*"| ContentRouter["content_router"]
    ContentRouter -->|Delegates to| ContentService["ContentService"]
    ContentService -->|Queries Nodes| NodeStore["NodeStore / VectorStore"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/server/content/content_router.py:20-23](), [private_gpt/server/content/content_router.py:103-108]()*, [fern/openapi/openapi.json:8-10]()

---

## 2.4 Tools, Primitives & Skills Endpoints

Extensibility is exposed through dedicated routers covering dynamic tool invocations (`/v1/tools/*`), search primitives (`/v1/primitives/search`), and skill management (`/v1/skills/*`). The `SkillService` handles multipart form parsing, file hydration (`SkillFileInput`), and cursor-paginated retrieval of skills.

For detailed schemas and execution pipelines, see [Tools, Primitives & Skills Endpoints](#2.4).

```mermaid
graph TD
    Client["Client"] -->|"/v1/skills"| SkillRouter["skill_router"]
    SkillRouter -->|Parses Form & Uploads| SkillFiles["skills_files"]
    SkillFiles -->|StoredFile Payload| SkillSvc["SkillService"]
    SkillSvc -->|Persists Skill| SkillEntity["SkillEntity"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/server/skills/skill_router.py:27-32](), [private_gpt/server/skills/skill_router.py:121-133](), [private_gpt/server/skills/skill_models.py:31-37]()*

---

## 2.5 Authentication & API Schema Compatibility

Security and interoperability are enforced via FastAPI dependencies such as `authenticated`, which handles Bearer or Basic authentication tokens as well as forwarded principal headers. Additionally, automated OpenAPI schema generation (`openapi.json`) and drift tests ensure continuous compatibility with Anthropic client specifications.

For configuration flags, security bypasses, and schema drift whitelists, see [Authentication & API Schema Compatibility](#2.5).

*Sources: [private_gpt/server/chat/chat_router.py:20-27](), [fern/openapi/openapi.json:1-7]()*, [settings-test.yaml:1-7]()

---

# Page: Messages & Chat Endpoints

# Messages & Chat Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release_please/.release-please-config.json](.github/release_please/.release-please-config.json)
- [.github/release_please/.release-please-manifest.json](.github/release_please/.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [fern/openapi/openapi.json](fern/openapi/openapi.json)
- [private_gpt/chat/input_models.py](private_gpt/chat/input_models.py)
- [private_gpt/components/sandbox/base.py](private_gpt/components/sandbox/base.py)
- [private_gpt/components/sandbox/local.py](private_gpt/components/sandbox/local.py)
- [private_gpt/components/tabular/pandasai_sandbox.py](private_gpt/components/tabular/pandasai_sandbox.py)
- [private_gpt/components/tabular/pandasai_service.py](private_gpt/components/tabular/pandasai_service.py)
- [private_gpt/components/tools/builders/web_fetch_builder.py](private_gpt/components/tools/builders/web_fetch_builder.py)
- [private_gpt/server/chat/chat_request_mapper.py](private_gpt/server/chat/chat_request_mapper.py)
- [private_gpt/server/chat/chat_router.py](private_gpt/server/chat/chat_router.py)
- [settings-test.yaml](settings-test.yaml)
- [tests/server/chat/test_chat_routes.py](tests/server/chat/test_chat_routes.py)
- [tests/server/chat/test_input_models.py](tests/server/chat/test_input_models.py)
- [version.txt](version.txt)

</details>



## Purpose and Scope
This section covers the technical implementation of PrivateGPT's Claude-compatible REST API endpoints, specifically focusing on `/v1/messages`, request validation, token counting, and request mapping into internal execution data structures. It details how incoming HTTP requests via FastAPI are validated using Pydantic models, translated through `ChatRequestMapper`, and processed into either synchronous JSON responses or asynchronous Server-Sent Events (SSE) streams.

Sources: `private_gpt/server/chat/chat_router.py:22-31` [private_gpt/server/chat/chat_router.py](), `private_gpt/server/chat/chat_request_mapper.py:32-49` [private_gpt/server/chat/chat_request_mapper.py]()

---

## 1. HTTP Router & Endpoint Definitions

The chat routing layer is implemented in `private_gpt/server/chat/chat_router.py` using FastAPI's `APIRouter`. The router mounts endpoints under the `/v1` prefix and enforces authentication globally via the `authenticated` dependency [private_gpt/server/chat/chat_router.py:22-27]().

```mermaid
graph TD
    A["ClientRequest"] --> B["chat_router (/v1/messages)"]
    B --> C["authenticated Dependency"]
    C --> D["ChatBody Validation"]
    D --> E["ChatRequestMapper"]
    E --> F["ChatService / ChatLoopEngine"]

    sub-graph "Code Entity Space"
    B["private_gpt/server/chat/chat_router.py"]
    C["private_gpt/server/utils/auth.py"]
    D["private_gpt/server/chat/chat_models.py"]
    E["private_gpt/server/chat/chat_request_mapper.py"]
    end
```
*Figure 1: High-level request ingress pipeline bridging HTTP routing to internal components.*

Sources: `private_gpt/server/chat/chat_router.py:22-27` [private_gpt/server/chat/chat_router.py]()

---

## 2. Request Models & Schema Validation

Incoming payloads are validated against the `ChatBody` model and associated sub-models defined in `private_gpt/chat/input_models.py` and `private_gpt/server/chat/chat_models.py`. 

Key configuration components include:
* **`System` and `PromptConfig`**: Manages system prompts, deprecation warnings for `use_default_prompt`, citation toggles, and extensions [private_gpt/chat/input_models.py:86-163]().
* **`ToolChoice`**: Configures tool execution modes (`auto`, `tool`, `none`) and validation levels (`eager`, etc.) [tests/server/chat/test_chat_routes.py:84-90]().
* **`ResponseFormat`**: Supports JSON schema generation via `create_model_from_json_schema` [private_gpt/server/chat/chat_request_mapper.py:98-121]().

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as chat_router.py
    participant Mapper as ChatRequestMapper
    participant Engine as ChatLoopEngine

    Client->>FastAPI: POST /v1/messages (ChatBody)
    FastAPI->>FastAPI: Validate payload (auth & Pydantic)
    FastAPI->>Mapper: create_request_from_body(body)
    Mapper->>Mapper: _tool_specs_to_internal()
    Mapper->>Mapper: get_thinking_config()
    Mapper->>Mapper: _collect_sampling_params()
    Mapper-->>FastAPI: ResolvedChatRequest
    FastAPI->>Engine: Run completion / stream SSE
    Engine-->>Client: Streaming SSE / JSON Message
```
*Figure 2: Sequence flow for `/v1/messages` payload processing and request mapping.*

Sources: `private_gpt/chat/input_models.py:86-163` [private_gpt/chat/input_models.py](), `private_gpt/server/chat/chat_request_mapper.py:32-187` [private_gpt/server/chat/chat_request_mapper.py]()

---

## 3. Request Mapping (`ChatRequestMapper`)

The `ChatRequestMapper` singleton class bridges external API requests (`ChatBody`) to internal execution configs (`ResolvedChatRequest`) [private_gpt/server/chat/chat_request_mapper.py:32-49]().

```python
# Conceptual mapping extraction from ChatRequestMapper
async def create_request_from_body(self, body: ChatBody) -> ResolvedChatRequest:
    model_id = self._get_model(body.model)
    system = body.merged_system()
    tools = await self._tool_specs_to_internal(body)
    thinking = await self.get_thinking_config(body)
    output_cls = await self._configure_output_cls_from_json_schema(body)
    sampling_params = await self._collect_sampling_params(body)
    ...
```

The mapper handles:
1. **Model Normalization**: Remaps model identifiers like `"default"` or `"claude-*"` to the configured backend model `[private_gpt/server/chat/chat_request_mapper.py:51-64]()`.
2. **Tool Extraction**: Filters and validates tool definitions against `ToolChoice` preferences `[private_gpt/server/chat/chat_request_mapper.py:66-96]()`.
3. **Thinking Configuration**: Resolves thinking limits and effort levels (`low`, `medium`, `high`, `max`, `xhigh`) `[private_gpt/server/chat/chat_request_mapper.py:149-176]()`.
4. **Sampling Parameters**: Extracts parameters such as `temperature`, `top_p`, `top_k`, `seed`, and `max_tokens` `[private_gpt/server/chat/chat_request_mapper.py:122-147]()`.

Sources: `private_gpt/server/chat/chat_request_mapper.py:32-187` [private_gpt/server/chat/chat_request_mapper.py]()

---

## 4. Streaming SSE Responses & Test Verification

When `stream=True` is provided in `ChatBody`, the endpoint returns a `StreamingResponse` with content type `text/event-stream` [tests/server/chat/test_chat_routes.py:117-133](). 

Server-Sent Events emitted by the stream follow the Anthropic/Claude event protocol structure:
* `event: message_start`
* `event: content_block_start`
* `event: content_block_delta`
* `event: content_block_stop`
* `event: message_stop`

Non-streaming requests return a fully aggregated `Message` response object matching the OpenAPI schema specification `[tests/server/chat/test_chat_routes.py:135-151](), [fern/openapi/openapi.json:30-36]()`.

Sources: `tests/server/chat/test_chat_routes.py:117-212` [tests/server/chat/test_chat_routes.py](), `fern/openapi/openapi.json:30-136` [fern/openapi/openapi.json]()

---

# Page: Async Messages & Job Lifecycle

# Async Messages & Job Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/arq/healthcheck.py](private_gpt/arq/healthcheck.py)
- [private_gpt/arq/leases.py](private_gpt/arq/leases.py)
- [private_gpt/arq/routing.py](private_gpt/arq/routing.py)
- [private_gpt/arq/tasks/chat/resume.py](private_gpt/arq/tasks/chat/resume.py)
- [private_gpt/arq/tasks/chat/start.py](private_gpt/arq/tasks/chat/start.py)
- [private_gpt/components/code_execution/code_execution_component.py](private_gpt/components/code_execution/code_execution_component.py)
- [private_gpt/components/multimodality/audio_handler.py](private_gpt/components/multimodality/audio_handler.py)
- [private_gpt/components/multimodality/image_handler.py](private_gpt/components/multimodality/image_handler.py)
- [private_gpt/server/chat_async/chat_async_service.py](private_gpt/server/chat_async/chat_async_service.py)
- [tests/arq/tasks/chat/test_start.py](tests/arq/tasks/chat/test_start.py)

</details>



## Purpose and Scope
This page details the asynchronous message processing infrastructure in PrivateGPT, focusing on the `/v1/messages/async` REST surface, the `ChatAsyncService` orchestration layer, event streaming via `StreamManager`, and background worker handoffs handled by ARQ tasks (`start_chat_job`, `resume_iteration_job`, and `tool_resume_job`).

---

## 1. Async Messages Architecture & Service Layer (`ChatAsyncService`)

The `ChatAsyncService` singleton manages asynchronous chat completions, stream generation, stream lifecycle tracking, and cancellation. It decouples long-running LLM and tool execution from synchronous HTTP request-response cycles.

### Key Components
* **`ChatAsyncService`**: Defined in `[private_gpt/server/chat_async/chat_async_service.py:19-86]()`, it coordinates chat streams using `StreamManager` and `ChatFacadeService`.
* **`initiate_chat_stream`**: Registers a new stream using a `message_id` (correlation ID), updates request context, generates an event generator via `ChatFacadeService`, and kicks off the stream in the `StreamManager` `[private_gpt/server/chat_async/chat_async_service.py:29-57]()`.
* **`get_stream_events`**: Retrieves active stream events, links tracing spans, and applies a `PingEventInterceptor` to keep SSE connections alive `[private_gpt/server/chat_async/chat_async_service.py:59-71]()`.
* **`cancel_stream` & `clean_up_stream`**: Terminate running background operations and purge stream state `[private_gpt/server/chat_async/chat_async_service.py:73-80]()`.

```mermaid
graph TD
    Client["ClientRequest"] -->|POST /v1/messages/async| CAS[ChatAsyncService]
    CAS -->|create_chat_event_generator| CFS[ChatFacadeService]
    CAS -->|create_and_start_stream| SM[StreamManager]
    SM -->|Store Events| SE[StreamingEventHandler]
    
    sub:CodeEntities ["Code Entity Mapping"]
    CAS -->|"ChatAsyncService"| F1["private_gpt/server/chat_async/chat_async_service.py"]
    SM -->|"StreamManager"| F2["private_gpt/components/streaming/stream/stream_manager.py"]
    CFS -->|"ChatFacadeService"| F3["private_gpt/server/chat/chat_facade.py"]
```
*Sources: `[private_gpt/server/chat_async/chat_async_service.py:19-86]()*

---

## 2. REST Endpoints (`/v1/messages/async`)

The asynchronous messaging subsystem exposes endpoints for starting, monitoring, streaming, and terminating jobs:

1. **Start Async Chat (`POST /v1/messages/async`)**: Accepts a `ChatRequest`, assigns a correlation identifier (`message_id`), and hands execution over to the background processing pipeline.
2. **Stream Events (`GET /v1/messages/async/{message_id}`)**: Establishes a Server-Sent Events (SSE) connection yielding chunked generation events, tool execution states, and telemetry.
3. **Check Status (`GET /v1/messages/async/{message_id}/status`)**: Retrieves metadata, token counts, and execution progress from `StreamManager` `[private_gpt/server/chat_async/chat_async_service.py:81-86]()`.
4. **Cancel / Delete (`DELETE /v1/messages/async/{message_id}`)**: Signals cancellation to active workers and cleans up event state stores.

*Sources: `[private_gpt/server/chat_async/chat_async_service.py:29-86]()*

---

## 3. Worker Handoff & Job Lifecycle (ARQ Tasks)

Asynchronous jobs rely on background workers managed via ARQ task definitions. The lifecycle handles job creation, iterative execution resumption, and tool callbacks.

### Task Handlers
* **`start_chat_job`**: Executed via `@arq_task(name=START_CHAT_TASK_NAME)` in `[private_gpt/arq/tasks/chat/start.py:48-96]()`. It restores context using `reinstall(context)` and invokes `AsyncChatEngine.execute_scheduled_start`.
* **`resume_iteration_job`**: Defined in `[private_gpt/arq/tasks/chat/resume.py:203-222]()`, resumes paused chat execution loops from a saved checkpoint.
* **`tool_resume_job`**: Defined in `[private_gpt/arq/tasks/chat/resume.py:180-200]()`, handles asynchronous tool callback results and resumes execution.

```mermaid
graph TD
    Client["Client Request"] -->|Enqueue| StartTask["start_chat_job"]
    StartTask -->|Reinstall Context| Engine["AsyncChatEngine"]
    Engine -->|Checkpoint Reached| Pause["Checkpoint / Wait for Tool"]
    Pause -->|Tool Result Arrives| ResumeTask["tool_resume_job"]
    ResumeTask -->|Record Callback| Engine
    Engine -->|Continue Loop| Complete["Final Event / Stop"]

    sub:CodeEntities ["Code Entity Mapping"]
    StartTask -->|"start_chat_job"| F1["private_gpt/arq/tasks/chat/start.py"]
    ResumeTask -->|"tool_resume_job"| F2["private_gpt/arq/tasks/chat/resume.py"]
    Engine -->|"AsyncChatEngine"| F3["private_gpt/components/engines/chat/async_chat_engine.py"]
```
*Sources: `[private_gpt/arq/tasks/chat/start.py:48-96]()`, `[private_gpt/arq/tasks/chat/resume.py:180-225]()*

---

## 4. Job State Transitions and Leases

Background workers maintain coordination through Redis-backed leases and status tracking to prevent dropped or duplicated jobs.

* **Lease Management**: Managed via `[private_gpt/arq/leases.py:22-35]()`, worker heartbeats maintain locks (`worker_lease_key`) while processing jobs (`in_progress_key`).
* **Health Probes**: ARQ worker health and queue inspection are performed by `[private_gpt/arq/healthcheck.py:126-190]()` to detect stale or unowned in-progress jobs.

*Sources: `[private_gpt/arq/leases.py:1-48](), [private_gpt/arq/healthcheck.py:126-190]()`

---

# Page: Artifacts, Files & Embeddings Endpoints

# Artifacts, Files & Embeddings Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/node_store/node_store_component.py](private_gpt/components/node_store/node_store_component.py)
- [private_gpt/components/tools/artifact_refs.py](private_gpt/components/tools/artifact_refs.py)
- [private_gpt/components/tools/processors/bash_processor.py](private_gpt/components/tools/processors/bash_processor.py)
- [private_gpt/components/tools/processors/present_files_processor.py](private_gpt/components/tools/processors/present_files_processor.py)
- [private_gpt/server/embeddings/embeddings_router.py](private_gpt/server/embeddings/embeddings_router.py)
- [private_gpt/server/files/file_service.py](private_gpt/server/files/file_service.py)
- [private_gpt/server/files/files_router.py](private_gpt/server/files/files_router.py)
- [private_gpt/server/health/health_router.py](private_gpt/server/health/health_router.py)
- [private_gpt/server/ingest/ingest_router.py](private_gpt/server/ingest/ingest_router.py)
- [private_gpt/server/ingest/ingest_service.py](private_gpt/server/ingest/ingest_service.py)
- [tests/components/tools/test_artifact_refs.py](tests/components/tools/test_artifact_refs.py)
- [tests/server/files/test_files_router.py](tests/server/files/test_files_router.py)
- [tests/server/ingest/test_ingest_routes.py](tests/server/ingest/test_ingest_routes.py)

</details>



## Purpose and Scope
This page covers the technical implementation, routing, data flows, and internal services powering privateGPT's data ingestion (`/v1/artifacts`), session and namespace file management (`/v1/files`), text embedding generation (`/v1/embeddings`), and health diagnostics. These endpoints form the foundational data and storage plane over which the AI reasoning and RAG pipelines operate.

---

## 1. Artifact Management Endpoints (`/v1/artifacts/*`)

The artifact endpoints handle the ingestion, indexing, listing, and deletion of knowledge sources within specific collections. These operations are exposed via `ingest_router.py` [private_gpt/server/ingest/ingest_router.py:32-37]() and executed through `IngestService` [private_gpt/server/ingest/ingest_service.py:30-41]().

### Request Structure and Models
Ingestion requests are validated against `IngestBody`, which accepts an identifier (`artifact`), a grouping (`collection`), ingestion metadata, and an `input` payload containing either base64-encoded file data, a remote URI, or plain text (`IngestableArtifactType`) [private_gpt/server/ingest/ingest_router.py:85-106]().

```mermaid
graph TD
    Client["HTTP Client"] -->|"POST /v1/artifacts/ingest"| IngestRouter["ingest_router.py:ingest_router"]
    IngestRouter -->|"Validates payload"| IngestBody["ingest_router.py:IngestBody"]
    IngestBody -->|"Delegates execution"| IngestService["ingest_service.py:IngestService"]
    IngestService -->|"Builds index wrapper"| VectorIndex["VectorArtifactIndex"]
    VectorIndex -->|"Stores nodes"| NodeStore["node_store_component.py:NodeStoreComponent"]

    sub-graph Sources
        _s1[private_gpt/server/ingest/ingest_router.py:32-122]
        _s2[private_gpt/server/ingest/ingest_service.py:30-60]
    end
```

### Ingestion Flow and Artifact References
When a file or text chunk is ingested, `IngestService.populate_vector_index` initializes the backing vector and node storage, parsing the content into tree nodes via `ParseComponent` [private_gpt/server/ingest/ingest_service.py:65-96](). 

During tool execution, models reference these artifacts. The validation logic in `resolve_artifact_refs` maps user-facing file names back to unique `artifact_id` hashes while enforcing security boundaries against out-of-scope files [private_gpt/components/tools/artifact_refs.py:161-181]().

Sources: [private_gpt/server/ingest/ingest_router.py:32-122](), [private_gpt/server/ingest/ingest_service.py:30-96](), [private_gpt/components/tools/artifact_refs.py:161-181]()

---

## 2. File Service & Filesystem Management (`/v1/files/*`)

The files router manages virtual filesystem namespaces, object-storage integration, workspace file staging, and sandbox output retrieval.

### Architecture & Namespaces
`files_router.py` defines endpoints secured by bearer/basic authentication (`authenticated`) [private_gpt/server/files/files_router.py:17-22](). The core business logic is encapsulated in `FileService` [private_gpt/server/files/file_service.py:63-91](). 

Files are partitioned into namespaces (`session`, `artifacts`, `skills`) managed by `NamespaceRegistry` [private_gpt/components/filesystems/namespace_registry.py]() and resolved via `PathResolver` [private_gpt/components/filesystems/path_resolver.py:17-21]().

```mermaid
graph TD
    Client["Client Request"] -->|"POST /v1/files?scope_id=abc"| FilesRouter["files_router.py:upload_file"]
    FilesRouter -->|"Retrieves service"| FileService["file_service.py:FileService"]
    FileService -->|"Checks backend"| NamespaceRegistry["NamespaceRegistry"]
    FileService -->|"Writes binary object"| ObjectStorage["ObjectStorage / StorageComponent"]
    ObjectStorage -->|"Returns FileInfo"| FileService
    FileService -->|"Encodes canonical path ID"| FileMetadata["FileMetadata"]

    sub-graph Sources
        _s3[private_gpt/server/files/files_router.py:42-91]
        _s4[private_gpt/server/files/file_service.py:63-171]
    end
```

### Key File Endpoints
* **`POST /v1/files`**: Uploads files into the session or designated namespace storage mount (`/mnt/user-data/uploads/` or outputs) [private_gpt/server/files/files_router.py:42-91]().
* **`PUT /v1/files/{file_id:path}`**: Blob-style `put-object` endpoint supporting raw binary payloads [private_gpt/server/files/files_router.py:93-146]().
* **`DELETE /v1/files`**: S3-style bulk deletion by key prefix [private_gpt/server/files/files_router.py:148-179]().

Sources: [private_gpt/server/files/files_router.py:1-179](), [private_gpt/server/files/file_service.py:63-190]()

---

## 3. Embeddings Endpoint (`/v1/embeddings`)

The embeddings endpoint provides an OpenAI-compatible interface for generating dense vector representations from textual inputs.

### Request/Response Cycle
Managed by `embeddings_router.py` [private_gpt/server/embeddings/embeddings_router.py:13-18](), the `/v1/embeddings` endpoint accepts an `EmbeddingsBody` model containing a model alias and a single string or array of strings (`input`) [private_gpt/server/embeddings/embeddings_router.py:21-34]().

The service maps these inputs to the underlying `EmbeddingComponent` implementation, returning a standard OpenAI-shaped `EmbeddingsResponse` containing a list of indexed floating-point vector arrays [private_gpt/server/embeddings/embeddings_router.py:53-64]().

```mermaid
graph TD
    Client["API Client"] -->|"POST /v1/embeddings"| EmbeddingsRouter["embeddings_router.py:embeddings_router"]
    EmbeddingsRouter -->|"Validates body"| EmbeddingsBody["EmbeddingsBody"]
    EmbeddingsBody -->|"Invokes service"| EmbeddingsService["EmbeddingsService"]
    EmbeddingsService -->|"Computes vectors"| EmbeddingComponent["EmbeddingComponent"]
    EmbeddingComponent -->|"Returns float arrays"| EmbeddingsResponse["EmbeddingsResponse"]

    sub-graph Sources
        _s5[private_gpt/server/embeddings/embeddings_router.py:13-64]
    end
```

Sources: [private_gpt/server/embeddings/embeddings_router.py:1-175]()

---

## 4. Health and System Checks

System health diagnostics are provided via health router modules that monitor component readiness, database connectivity, and background worker status.

Sources: [private_gpt/server/health/health_router.py]()

---

# Page: Tools, Primitives & Skills Endpoints

# Tools, Primitives & Skills Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/fern.config.json](fern/fern.config.json)
- [fern/generators.yml](fern/generators.yml)
- [private_gpt/components/skills/models/skill_entities.py](private_gpt/components/skills/models/skill_entities.py)
- [private_gpt/components/skills/parser.py](private_gpt/components/skills/parser.py)
- [private_gpt/components/skills/validation.py](private_gpt/components/skills/validation.py)
- [private_gpt/server/chat_async/chat_async_router.py](private_gpt/server/chat_async/chat_async_router.py)
- [private_gpt/server/content/content_router.py](private_gpt/server/content/content_router.py)
- [private_gpt/server/skills/skill_models.py](private_gpt/server/skills/skill_models.py)
- [private_gpt/server/skills/skill_router.py](private_gpt/server/skills/skill_router.py)
- [private_gpt/server/tools/tool_router.py](private_gpt/server/tools/tool_router.py)
- [tests/components/skills/test_skill_parser.py](tests/components/skills/test_skill_parser.py)
- [tests/fixtures/skills/metadata-empty-key.md](tests/fixtures/skills/metadata-empty-key.md)
- [tests/fixtures/skills/metadata-invalid-value.md](tests/fixtures/skills/metadata-invalid-value.md)
- [tests/server/skills/test_skill_routes.py](tests/server/skills/test_skill_routes.py)

</details>



## Purpose and Scope

This wiki page covers the technical implementation, routing logic, data models, and request lifecycles for PrivateGPT's **Tools**, **Primitives**, and **Skills** HTTP API endpoints. Located primarily under `/v1/tools/*`, `/v1/primitives/search`, and `/v1/skills/*`, these routes bridge external HTTP clients with PrivateGPT's modular component architecture, enabling runtime skill registration, YAML frontmatter validation, content tree retrieval, and tool execution.

---

## 1. Skills Routing and HTTP Contract (`/v1/skills/*`)

The skills subsystem exposes a comprehensive set of REST endpoints for creating, listing, validating, versioning, and deleting skills within tenant collection boundaries.

### Router Assembly and Authentication

The skills router is defined as a FastAPI `APIRouter` with a prefix of `/v1/skills` and is protected by the global `authenticated` dependency [private_gpt/server/skills/skill_router.py:27-32]().

```python
skill_router = APIRouter(
    prefix="/v1/skills",
    dependencies=[Depends(authenticated)],
    tags=["Skills"],
    responses={401: {"description": "Unauthorized"}},
)
```

Sources: `[private_gpt/server/skills/skill_router.py:27-32]()`

### Skill Creation (`POST /v1/skills`)

Skills are created via multipart form submissions containing metadata form fields and uploaded files (such as `SKILL.md` and auxiliary scripts/assets) [private_gpt/server/skills/skill_router.py:35-86](). 

The `create_skill` endpoint extracts multipart form parameters (`display_title`, `collection`, `source`, `loading`, `readonly`), parses uploaded files into structured `StoredFile` instances, and delegates persistence to the `SkillService` [private_gpt/server/skills/skill_router.py:87-134]().

```
+-------------------------------------------------------+
|                HTTP Client Request                    |
|          POST /v1/skills (Multipart Form)             |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|        create_skill() [skill_router.py:87-134]        |
+-------------------------------------------------------+
                           |
         +-----------------+-----------------+
         |                                   |
         v                                   v
+-----------------------+         +---------------------+
| uploads_from_request_ |         |  SkillService       |
| form()                |         |  .create_skill(...) |
+-----------------------+         +---------------------+
         |                                   |
         v                                   v
+-----------------------+         +---------------------+
| stored_files_from_    |         | SQLite / Storage    |
| uploads()             |         | Backend Persistence |
+-----------------------+         +---------------------+
```

Sources: `[private_gpt/server/skills/skill_router.py:35-134](), [private_gpt/server/skills/skills_files.py]()`

---

## 2. Skill Frontmatter Parsing & Validation Engine

Before a skill version is stored or activated, its primary definition file (`SKILL.md`) undergoes strict parsing and validation.

### Markdown Parsing Architecture

The markdown parser splits the document into YAML frontmatter and markdown body content using regular expressions [private_gpt/components/skills/parser.py:13-13]().

```python
_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.DOTALL)
```

The core parsing function `parse_skill_markdown` processes raw markdown strings, handles legacy or unquoted frontmatter formats via fallback parsers, and validates the resulting dictionary against Pydantic models [private_gpt/components/skills/parser.py:75-106]().

### Natural Language Space to Code Entity Space: Skill Ingestion Mapping

```mermaid
graph TD
    NL[""Raw Markdown Document (SKILL.md)""] -->|Regex Match _FRONTMATTER_RE| Parse[""parse_skill_markdown()""]
    Parse -->|YAML Safe Load / Legacy Fallback| YamlDict[""Parsed YAML Dictionary""]
    YamlDict -->|Model Validate| Frontmatter[""SkillFrontmatter (parser.py)""]
    Frontmatter -->|Field Validator validate_name| SlugCheck[""_NAME_RE Slug Check""]
    Frontmatter -->|Field Validator validate_metadata| MetaNorm[""normalize_skill_metadata()""]
    Frontmatter -->|CreateSkillBody Validation| Entity[""SkillEntity & SkillVersionEntity""]
```

Sources: `[private_gpt/components/skills/parser.py:1-163](), [private_gpt/components/skills/validation.py:1-17]()`

### Frontmatter Validation Rules

The `SkillFrontmatter` model enforces the following constraints:
* **Name**: Must be lowercase alphanumeric with single hyphens only (no consecutive hyphens `--`) [private_gpt/components/skills/parser.py:44-53]().
* **Description**: Length between 1 and 1024 characters [private_gpt/components/skills/parser.py:26-30]().
* **Metadata**: Validated via `normalize_skill_metadata` to ensure keys are non-empty strings and values are scalar types (strings, numbers, booleans) [private_gpt/components/skills/validation.py:1-17]().

Sources: `[private_gpt/components/skills/parser.py:24-68](), [private_gpt/components/skills/validation.py:1-17]()`

---

## 3. Skills Entities and Pydantic Models

PrivateGPT defines strict separation between internal domain entities, database persistence objects, and API response models.

### Core Domain Entities

* **`SkillEntity`**: Represents top-level metadata for a skill, including its unique ID, tenant `collection`, `display_title`, `source` (`custom`, `anthropic`, `zylon`), `loading` strategy (`eager`, `lazy`), and `readonly` flags [private_gpt/components/skills/models/skill_entities.py:42-57]().
* **`SkillVersionEntity`**: Represents a specific version of a skill, linking a `version` string and parsed `frontmatter` to a parent `skill_id` and object storage prefix [private_gpt/components/skills/models/skill_entities.py:59-66]().
* **`SkillFilter`**: Tenant-scoped filter used to recover active skills within a collection, optionally filtering by specific `skill_or_version_ids` [private_gpt/components/skills/models/skill_entities.py:84-100]().

Sources: `[private_gpt/components/skills/models/skill_entities.py:1-100]()`

### API Response and Request Models

* **`CreateSkillBody`**: Request payload model enforcing presence of `SKILL.md` either via uploaded files or inline `skill_md` strings [private_gpt/server/skills/skill_models.py:39-75]().
* **`SkillResponse` & `ListSkillsResponse`**: Serialized representations returned to API consumers with cursor pagination metadata (`has_more`, `next_page`) [private_gpt/server/skills/skill_models.py:78-109]().
* **`SkillValidationResponse`**: Encapsulates dry-run validation outcomes, returning structured `SkillValidationError` codes upon failure [private_gpt/server/skills/skill_models.py:168-186]().

Sources: `[private_gpt/server/skills/skill_models.py:1-186]()`

---

## 4. Tools & Content Primitives Endpoints (`/v1/tools/*`, `/v1/artifacts`)

In addition to skills, PrivateGPT exposes search and content artifact endpoints that allow clients to query parsed document node trees and interact with primitive registries.

### Content and Tree Primitives Router

The `content_router` (mounted under `/v1/artifacts`) manages structured document content retrieval and tree traversal [private_gpt/server/content/content_router.py:103-108]().

* **`ContentTree`**: Converts flat document nodes (`TreeNode`) into hierarchical tree structures [private_gpt/server/content/content_router.py:55-89]().
* **`ContentFilter`**: Allows fine-grained filtering of nodes by type (`TextNode`, `ImageNode`, `TableNode`, etc.), specific node IDs, and traversal flags (`include_children`, `include_ancestors`) [private_gpt/server/content/content_router.py:111-167]().

Sources: `[private_gpt/server/content/content_router.py:1-181]()`

---

## Summary of Endpoint Routes

| Endpoint | Method | Description | Source File |
| :--- | :--- | :--- | :--- |
| `/v1/skills` | `POST` | Create a new skill with multipart form data & files | `[private_gpt/server/skills/skill_router.py:35-134]()` |
| `/v1/skills` | `GET` | List skills in a collection with cursor pagination | `[private_gpt/server/skills/skill_router.py:173-195]()` |
| `/v1/skills/validate` | `POST` | Dry-run validate skill package or `SKILL.md` | `[private_gpt/server/skills/skill_router.py]()` |
| `/v1/artifacts/content` | `POST` | Retrieve structured document content trees | `[private_gpt/server/content/content_router.py:103-181]()` |

Sources: `[private_gpt/server/skills/skill_router.py](), [private_gpt/server/content/content_router.py]()`

---

# Page: Authentication & API Schema Compatibility

# Authentication &alis API Schema Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [private_gpt/server/utils/auth.py](private_gpt/server/utils/auth.py)
- [pyproject.toml](pyproject.toml)
- [tests/models/anthropic/test_openapi_schema.py](tests/models/anthropic/test_openapi_schema.py)
- [tests/server/utils/test_simple_auth.py](tests/server/utils/test_simple_auth.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page details the implementation of API request authentication, authorization dependencies, and schema compatibility checks used within PrivateGPT. Specifically, it covers the FastAPI security dependency layer (`private_gpt/server/utils/auth.py`), authentication unit tests (`tests/server/utils/test_simple_auth.py`), and the automated schema drift tests that align PrivateGPT's data models against upstream Anthropic OpenAPI specs (`tests/models/anthropic/test_openapi_schema.py`).

---

## 1. Authentication Architecture & Implementation

PrivateGPT implements a configurable authentication dependency that can be toggled via application settings. When enabled, requests must supply a valid authorization secret via headers. If disabled, a dummy dependency bypasses checks and always permits access.

### Core Components and Data Flow
The authentication flow relies on FastAPI's dependency injection system. The base authentication handler inspects the incoming `Authorization` header and performs a secure comparison against configured server secrets.

```mermaid
graph TD
    A["IncomingHTTPRequest"] --> B["authenticated() Dependency"]
    B --> C{{"settings().server.auth.enabled"}}
    C -- "False" --> D["Return True (Dummy Mode)"]
    C -- "True" --> E["_simple_authentication()"]
    E --> F["Compare Header with settings().server.auth.secret"]
    F -- "Match" --> G["Return True"]
    F -- "Mismatch" --> H["Raise NOT_AUTHENTICATED (401)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: [private_gpt/server/utils/auth.py:40-73]()*

### Key Functions and Exceptions
- `NOT_AUTHENTICATED`: An `HTTPException` configured with status code `401` and a `WWW-Authenticate` basic realm header [private_gpt/server/utils/auth.py:31-35]().
- `_simple_authentication()`: Extracts the `authorization` header and evaluates it using `secrets.compare_digest()` against `settings().server.auth.secret` [private_gpt/server/utils/auth.py:40-45]().
- `authenticated()`: The primary FastAPI dependency injected into protected routers. It acts as a wrapper that evaluates runtime configuration and delegates to `_simple_authentication()` or passes unconditionally [private_gpt/server/utils/auth.py:48-73]().

Sources: [private_gpt/server/utils/auth.py:1-73]()

---

## 2. Authentication Test Suite

Authentication behaviors are verified through integration tests using FastAPI's `TestClient` and explicit dependency overrides.

```mermaid
graph TD
    A["test_default_auth_working_when_enabled_401"] --> B["TestClient Request without Headers"]
    B --> C["Receive 401 Unauthorized"]
    D["test_default_auth_working_when_enabled_200"] --> E["TestClient Request with Valid Header"]
    E --> F["Receive 200 OK"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: [tests/server/utils/test_simple_auth.py:45-58]()*

### Test Fixtures and Execution
- `_patch_authenticated_dependency`: An `autouse` test fixture that injects `_copy_simple_authenticated` into `test_client.app.dependency_overrides[authenticated]` for the duration of the test scope [tests/server/utils/test_simple_auth.py:33-43]().
- `test_default_auth_working_when_enabled_401`: Validates that requests omitting credentials return a `401` status code [tests/server/utils/test_simple_auth.py:45-47]().
- `test_default_auth_working_when_enabled_200`: Validates that requests supplying `headers={"Authorization": settings().server.auth.secret}` successfully return a `200` status code [tests/server/utils/test_simple_auth.py:50-58]().

Sources: [tests/server/utils/test_simple_auth.py:1-58]()

---

## 3. OpenAPI Schema Compatibility & Drift Testing

To maintain Claude/Anthropic API compatibility, PrivateGPT tests local schema implementations against upstream OpenAPI specifications retrieved from canonical sources.

### Schema Verification Pipeline
The test harness downloads or references the official Anthropic OpenAPI YAML specification, strips Zylon-specific internal properties, resolves schema references, normalizes structures, and performs recursive diffing against expected types.

```mermaid
graph TD
    A["OPENAPI_SPEC_URL"] --> B["_resolve_schema_refs()"]
    C["Local SDK Models"] --> D["_strip_zylon_fields()"]
    B --> E["_normalize_schema()"]
    D --> E
    E --> F["_schema_diff()"]
    F --> G{{"Differences Found?"}}
    G -- "Yes" --> H["Check OPENAPI_DRIFT_WHITELIST_PATH"]
    H -- "Whitelisted" --> I["Pass Test"]
    H -- "Not Whitelisted" --> J["Fail Test"]
    G -- "No" --> I

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```
*Sources: [tests/models/anthropic/test_openapi_schema.py:11-186]()*

### Key Functions and Utilities
- `_strip_zylon_fields()`: Recursively removes properties exclusive to PrivateGPT/Zylon from payloads before comparison [tests/models/anthropic/test_openapi_schema.py:15-24]().
- `_resolve_schema_refs()`: Traverses OpenAPI components, dereferencing `"$ref"` pointers while avoiding circular loops [tests/models/anthropic/test_openapi_schema.py:44-74]().
- `_normalize_schema()`: Standardizes dictionaries, sorts requirements/enums, and collapses single-element `anyOf` null unions to ensure deterministic diffing [tests/models/anthropic/test_openapi_schema.py:77-106]().
- `_schema_diff()`: Performs deep structural comparisons between local and remote schema nodes, generating granular path-noted discrepancy reports [tests/models/anthropic/test_openapi_schema.py:109-186]().

Sources: [tests/models/anthropic/test_openapi_schema.py:1-196]()

---

# Page: Chat Execution Engine

# Chat Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/chat/models/chat_config_models.py](private_gpt/components/chat/models/chat_config_models.py)
- [private_gpt/components/engines/chat/async_chat_engine.py](private_gpt/components/engines/chat/async_chat_engine.py)
- [private_gpt/components/engines/chat/chat_engine.py](private_gpt/components/engines/chat/chat_engine.py)
- [private_gpt/components/ingest/ingest_component.py](private_gpt/components/ingest/ingest_component.py)
- [private_gpt/components/ingest/transformations/vision_docs_transformations.py](private_gpt/components/ingest/transformations/vision_docs_transformations.py)
- [private_gpt/events/models/_content_blocks.py](private_gpt/events/models/_content_blocks.py)
- [private_gpt/server/chat/chat_service.py](private_gpt/server/chat/chat_service.py)
- [tests/engines/test_async_chat_engine.py](tests/engines/test_async_chat_engine.py)
- [tests/models/anthropic/openapi_drift_whitelist.json](tests/models/anthropic/openapi_drift_whitelist.json)
- [tests/models/anthropic/registry.py](tests/models/anthropic/registry.py)

</details>



## Purpose and Scope

The Chat Execution Engine coordinates the lifecycle of chat requests from the HTTP API layer down to iterative Language Model (LLM) calls, tool scheduling, interceptor pipelines, and Server-Sent Events (SSE) streaming. It bridges high-level client intent to stateful execution loops, managing multi-turn agentic behaviors, context stacks, and asynchronous background tasks.

For detailed technical references, refer to the child pages:
- [Chat Loop & Async Engine](#3.1)
- [Resumable Runner & Checkpoint Store](#3.2)
- [Interceptor Pipeline](#3.3)
- [Events, Content Blocks & Streaming (SSE)](#3.4)
- [Prompts & History Processing](#3.5)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Incoming Chat Request"] --> B["Chat Loop & Iterative LLM Calls"]
        B --> C["Tool Execution & Interceptor Pipeline"]
        C --> D["Streamed SSE Events"]
    end

    subgraph "Code Entity Space"
        A2["/v1/messages Endpoint / ChatService"] --> B2["AsyncChatEngine & ChatLoopEngine"]
        B2 --> C2["ChatRequestLoopInterceptor & BaseToolScheduler"]
        C2 --> D2["Event Models & LocalEventChannel"]
    end

    A --> A2
    B --> B2
    C --> C2
    D --> D2
```
*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:1-16](), [private_gpt/components/engines/chat/chat_engine.py:1-209](), [private_gpt/server/chat/chat_service.py:1-60]() *

---

## 3.1. Chat Loop & Async Engine

The execution engine provides two primary runtime implementations for processing chat interactions: `ChatLoopEngine` for synchronous iterative loops, and `AsyncChatEngine` for job-native asynchronous execution [private_gpt/components/engines/chat/async_chat_engine.py:1-16](), [private_gpt/components/engines/chat/chat_engine.py:1-209](). Both engines maintain chat state models (`ChatInputState`, `ChatOutputState`, `ChatRuntimeState`) and track `ChatStatus` across iterations [private_gpt/components/engines/chat/async_chat_engine.py:73-80]().

For deep dives into iteration checkpoints, state models, and execution structures, see [Chat Loop & Async Engine](#3.1).

*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:1-197](), [private_gpt/components/engines/chat/chat_engine.py:1-131]() *

---

## 3.2. Resumable Runner & Checkpoint Store

Long-running chat workflows and asynchronous tool calls require persistent state checkpointing. The engine supports resumable execution via `AsyncChatCheckpoint` and `IterationCheckpointPayload`, capturing pending tool handles, token usage, and runtime caches [private_gpt/components/engines/chat/async_chat_engine.py:161-191](). Context stacks and request builders reconstruct execution states across worker handoffs.

For implementation details on checkpoint leases and runner persistence, see [Resumable Runner & Checkpoint Store](#3.2).

*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:161-197]() *

---

## 3.3. Interceptor Pipeline

Requests and responses flow through a configurable interceptor pipeline defined by `ChatRequestLoopInterceptor` and `ChatResponseLoopInterceptor` [private_gpt/components/engines/chat/async_chat_engine.py:48-51](). Interceptors execute across distinct phases (`InterceptorPhase`), handling system prompts, document preprocessing, citations, multimodal data, and tool schema coercion [private_gpt/components/engines/chat/async_chat_engine.py:64-72]().

For a complete catalogue of request and response interceptors, see [Interceptor Pipeline](#3.3).

```mermaid
graph TD
    subgraph "Interceptor Mapping"
        CP["ChatInterceptorContext"] --> REQ["ChatRequestLoopInterceptor"]
        REQ --> RESP["ChatResponseLoopInterceptor"]
        RESP --> SCH["schema_coercing_tool_interceptor"]
    end
```
*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:48-72](), [private_gpt/server/chat/interceptors/schema_coercing_tool_interceptor.py:1-143]() *

---

## 3.4. Events, Content Blocks & Streaming (SSE)

The engine communicates progress and completion using structured `Event` models, content blocks (`TextBlock`, `ToolUseBlock`, `ToolResultBlock`), and delta streams (`RawContentBlockDeltaEvent`) [private_gpt/components/engines/chat/async_chat_engine.py:107-125](). Events are pushed through an event channel and serialized into SSE transport formats for client consumption [private_gpt/events/models/_content_blocks.py:51-73]().

For detailed event types, block schemas, and serializer logic, see [Events, Content Blocks & Streaming (SSE)](#3.4).

*Sources: [private_gpt/components/engines/chat/async_chat_engine.py:107-125](), [private_gpt/events/models/_content_blocks.py:51-73]() *

---

## 3.5. Prompts & History Processing

Chat history preprocessing and prompt assembly are handled via template engines and prompt builders. Strategies include condensation/TLDR memory management, multi-turn document injection, and multimodal history formatting before token budgeting [private_gpt/components/chat/models/chat_config_models.py:36-109]().

For template structures and preprocessing pipelines, see [Prompts & History Processing](#3.5).

*Sources: [private_gpt/components/chat/models/chat_config_models.py:36-109]() *

---

# Page: Chat Loop & Async Engine

# Chat Loop & Async Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/chat/models/chat_config_models.py](private_gpt/components/chat/models/chat_config_models.py)
- [private_gpt/components/engines/chat/async_chat_engine.py](private_gpt/components/engines/chat/async_chat_engine.py)
- [private_gpt/components/engines/chat/chat_engine.py](private_gpt/components/engines/chat/chat_engine.py)
- [private_gpt/components/engines/chat/interceptors/restore_stateless_input_interceptor.py](private_gpt/components/engines/chat/interceptors/restore_stateless_input_interceptor.py)
- [private_gpt/components/engines/chat/models/chat_llm_params.py](private_gpt/components/engines/chat/models/chat_llm_params.py)
- [private_gpt/components/engines/chat/models/chat_loop_state.py](private_gpt/components/engines/chat/models/chat_loop_state.py)
- [private_gpt/components/engines/chat/models/chat_state.py](private_gpt/components/engines/chat/models/chat_state.py)
- [private_gpt/components/llm/custom/base.py](private_gpt/components/llm/custom/base.py)
- [private_gpt/components/llm/custom/openai.py](private_gpt/components/llm/custom/openai.py)
- [private_gpt/components/llm/custom/openairesponses.py](private_gpt/components/llm/custom/openairesponses.py)
- [private_gpt/components/llm/decorators/reasoning_budget.py](private_gpt/components/llm/decorators/reasoning_budget.py)
- [private_gpt/components/llm/models.py](private_gpt/components/llm/models.py)
- [private_gpt/events/models/_content_blocks.py](private_gpt/events/models/_content_blocks.py)
- [tests/engines/test_async_chat_engine.py](tests/engines/test_async_chat_engine.py)
- [tests/engines/test_resumable_runner.py](tests/engines/test_resumable_runner.py)
- [tests/models/anthropic/openapi_drift_whitelist.json](tests/models/anthropic/openapi_drift_whitelist.json)
- [tests/models/anthropic/registry.py](tests/models/anthropic/registry.py)

</details>



## Purpose and Scope

This document details the chat execution engine architecture in PrivateGPT, contrasting the synchronous `ChatLoopEngine` with the parallel job-native `AsyncChatEngine`. It documents the internal state models (`ChatState`, `ChatInputState`, `ChatRuntimeState`, `ChatOutputState`), transition states via `ChatStatus`, and iteration checkpoints (`_IterationCheckpoint`) used for resumable agent execution.

Sources: `private_gpt/components/engines/chat/async_chat_engine.py:1-16`, `private_gpt/components/engines/chat/chat_engine.py:1-209`

---

## 1. Engine Implementations: `ChatLoopEngine` vs `AsyncChatEngine`

PrivateGPT maintains two iterations of the core chat loop execution logic:

- **`ChatLoopEngine`**: A synchronous iterative loop implementation located at `private_gpt/components/engines/chat/chat_engine.py` [private_gpt/components/engines/chat/chat_engine.py:204](). It processes user instructions, invokes LLMs, schedules and runs tools, and streams events via an internal `asyncio.Queue` [private_gpt/components/engines/chat/chat_engine.py:179-183]() inside a continuous `while` execution block.
- **`AsyncChatEngine`**: A parallel job-native refactoring located at `private_gpt/components/engines/chat/async_chat_engine.py` [private_gpt/components/engines/chat/async_chat_engine.py:1-16](). It shares the same Pydantic state models but exposes discrete asynchronous job phases (`run_start`, `run_iteration`, and resume handlers) rather than a monolithic `while` loop, enabling robust distributed state checkpoints and task queue integration.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    Req[""User Chat Request""] -->|"ResolvedChatRequest"| CE[""ChatLoopEngine & AsyncChatEngine""]
    CE -->|"Maintains"| CS[""ChatState""]
    CS -->|"Groups"| CIS[""ChatInputState & ContextStack""]
    CS -->|"Groups"| CRS[""ChatRuntimeState""]
    CS -->|"Groups"| COS[""ChatOutputState & ChatStatus""]
    CE -->|"Manages"| IC[""IterationCheckpoints""]
```

Sources: `private_gpt/components/engines/chat/async_chat_engine.py:1-16`, `private_gpt/components/engines/chat/chat_engine.py:204-210`, `private_gpt/components/engines/chat/models/chat_state.py:24-128`

---

## 2. Chat State Models

The engine execution context is encapsulated within `ChatState` [private_gpt/components/engines/chat/models/chat_state.py:123-128](), which aggregates request inputs, runtime trackers, and output states.

### Core State Components

- **`ChatInputState`**: Holds request-scoped configurations including the immutable `ResolvedChatRequest` and the active `ContextStack` [private_gpt/components/engines/chat/models/chat_state.py:24-42](). Interceptors append execution layers dynamically via `stack.append_layer()`, allowing prompt modifications without mutating the original user payload.
- **`ChatRuntimeState`**: Tracks execution metrics and metadata such as `model_id`, `effective_token_limit`, `tokenizer_fn`, iteration counts (`iteration`, `max_iterations`), usage tokens (`total_input_tokens`, `total_output_tokens`), and interceptor runtime caches (`ChatRuntimeCache`) [private_gpt/components/engines/chat/models/chat_state.py:44-73]().
- **`ChatOutputState`**: Manages loop termination reasons (`stop_reason`), execution status (`status`), pending external tool selections (`pending_external_tool_calls`), and async tool tracking dictionaries (`pending_async_tools`) [private_gpt/components/engines/chat/models/chat_state.py:82-90]().

### Stateless Input Restoration

To prevent transient interceptor mutations from bleeding across loop iterations, `RestoreStatelessInputInterceptorRequest` executes at the start of each iteration phase [private_gpt/components/engines/chat/interceptors/restore_stateless_input_interceptor.py:18-30](). It resets stateless input layers (user instructions, runtime instructions, documents, and tool definitions) from the immutable `original_input` snapshot while preserving stateful accumulator structures like conversation history and active skills [private_gpt/components/engines/chat/interceptors/restore_stateless_input_interceptor.py:37-104]().

Sources: `private_gpt/components/engines/chat/models/chat_state.py:24-128`, `private_gpt/components/engines/chat/interceptors/restore_stateless_input_interceptor.py:18-104`

---

## 3. Chat Status & Iteration Checkpoints

The execution cycle relies on explicit status codes and checkpoint definitions to manage resumption after tool execution or background queuing.

### `ChatStatus` Lifecycle

The `ChatStatus` enumeration defines the operational state of a chat iteration [private_gpt/components/engines/chat/models/chat_state.py:75-80]():
- `RUNNING`: The iteration is actively querying the LLM or processing tokens.
- `WAITING`: The engine is suspended, awaiting completion of asynchronous tool executions or external handoffs.
- `COMPLETED`: The chat loop has reached a terminal state (stop reason reached, maximum iterations hit, or explicit cancellation).
- `CONTINUE`: The loop must proceed to the subsequent iteration (e.g., following tool execution injection).

### Iteration Checkpoints and Job Graph

In `AsyncChatEngine`, execution checkpoints (`_IterationCheckpoint`) mark state persistence boundaries [private_gpt/components/engines/chat/async_chat_engine.py:161-166]():
- `START`: Initialization phase before entering the iteration loop.
- `BEFORE_ITERATION`: Pre-execution boundary where request interceptors modify the context stack.
- `TOOLS`: Checkpoint reached when tool execution requests are dispatched or awaited.
- `AFTER_ITERATION`: Post-LLM evaluation point.
- `CLOSE`: Final cleanup and job termination phase.

```mermaid
graph TD
    CS[""run_start""] --> BI[""run_iteration: BEFORE_ITERATION""]
    BI --> LLM[""Query LLM & Stream Response""]
    LLM --> CheckTools{"Tool Calls Present?"}
    CheckTools -->|"Yes"| ToolsCP[""TOOLS Checkpoint""]
    ToolsCP --> ExecTools[""Dispatch to BaseToolScheduler""]
    ExecTools --> WaitState[""ChatStatus: WAITING""]
    WaitState --> Resume[""Resume after_tool""]
    Resume --> AI[""AFTER_ITERATION""]
    CheckTools -->|"No"| AI
    AI --> StatusCheck{"ChatStatus"}
    StatusCheck -->|"CONTINUE"| BI
    StatusCheck -->|"COMPLETED"| Close[""CLOSE Checkpoint""]
```

Sources: `private_gpt/components/engines/chat/async_chat_engine.py:7-16,161-187`, `private_gpt/components/engines/chat/models/chat_state.py:75-80`

---

# Page: Resumable Runner & Checkpoint Store

# Resumable Runner & Checkpoint Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/arq/healthcheck.py](private_gpt/arq/healthcheck.py)
- [private_gpt/arq/leases.py](private_gpt/arq/leases.py)
- [private_gpt/arq/routing.py](private_gpt/arq/routing.py)
- [private_gpt/arq/tasks/chat/resume.py](private_gpt/arq/tasks/chat/resume.py)
- [private_gpt/arq/tasks/chat/start.py](private_gpt/arq/tasks/chat/start.py)
- [private_gpt/components/context/models/context_stack.py](private_gpt/components/context/models/context_stack.py)
- [private_gpt/components/engines/chat/checkpoint_store.py](private_gpt/components/engines/chat/checkpoint_store.py)
- [private_gpt/components/engines/chat/resumable_runner.py](private_gpt/components/engines/chat/resumable_runner.py)
- [private_gpt/components/engines/chat/utils/request_builder.py](private_gpt/components/engines/chat/utils/request_builder.py)
- [tests/arq/tasks/chat/test_start.py](tests/arq/tasks/chat/test_start.py)
- [tests/server/chat/interceptors/test_system_prompt_interceptor.py](tests/server/chat/interceptors/test_system_prompt_interceptor.py)

</details>



## Purpose and Scope

This page documents the resumable execution engine and checkpoint infrastructure in PrivateGPT (`private_gpt/components/engines/chat/resumable_runner.py`, `checkpoint_store.py`, and `context/models/context_stack.py`). The resumable execution system enables long-running LLM chat turns—particularly those involving asynchronous tool execution, tool-call loops, and background worker queues (ARQ/Redis)—to pause, persist state, acquire leases, and safely resume without losing context or conversational history.

---

## 1. Resumable Chat Runner (`ResumableChatRunner`)

The `ResumableChatRunner` singleton coordinates the execution lifecycle of chat requests across local runs and distributed worker environments (`private_gpt/components/engines/chat/resumable_runner.py:76-186`()). It manages submission, cancellation, initialization (`start`), and continuation (`resume`) of chat executions.

```mermaid
graph TD
    subgraph "API / Client Layer"
        A["ResumableChatRunner.submit"] -->|Starts execution| B["ChatExecutionSchedulerFactory"]
    end
    subgraph "Execution Pipeline"
        B --> C["ResumableChatRunner.start"]
        C --> D["AsyncChatEngine.execute"]
        D -->|Tool Call / Pause| E["ChatCheckpointStore"]
        E -->|Store State| F[Redis / Memory Store]
    end
    subgraph "Background Workers"
        G["resume_iteration_job"] -->|Resumes state| H["ResumableChatRunner.resume"]
        H --> D
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Diagram 1: Resumable Chat Runner execution and persistence flow.*

### Key Methods in `ResumableChatRunner`
* `submit(...)`: Generates or accepts an `execution_id`, registers listeners on the event broker, and invokes the execution scheduler (`private_gpt/components/engines/chat/resumable_runner.py:94-110`()).
* `cancel(execution_id)`: Marks an execution terminal in the checkpoint store, cancels any active underlying tool scheduler tasks, and performs cleanup (`private_gpt/components/engines/chat/resumable_runner.py:112-141`()).
* `start(...)`: Claims the start action, opens a recording event channel, creates a chat turn trace span, and initiates `AsyncChatEngine.execute()` (`private_gpt/components/engines/chat/resumable_runner.py:142-177`()).
* `resume(...)`: Loads the saved checkpoint and resumes iteration from the saved state (`private_gpt/components/engines/chat/resumable_runner.py:178-186`()).

Sources: `private_gpt/components/engines/chat/resumable_runner.py:76-186()`

---

## 2. Checkpoint Persistence & Store Architecture

State preservation across iteration boundaries relies on the `ChatCheckpointStore` abstract base class and its concrete implementations (`private_gpt/components/engines/chat/checkpoint_store.py:50-84`()).

```mermaid
classDiagram
    class ChatCheckpointStore {
        <<abstract>>
        +save(checkpoint: ChatCheckpoint) bool
        +load(execution_id: str) ChatCheckpoint
        +record_result(execution_id: str, tool_id: str, result: dict) dict
        +claim_resume(execution_id: str) bool
        +mark_terminal(execution_id: str, status: str) bool
        +cleanup(execution_id: str) void
    }

    class InMemoryChatCheckpointStore {
        -_checkpoints: dict
        -_results: dict
        +save(...) bool
        +load(...) ChatCheckpoint
    }

    class RedisChatCheckpointStore {
        +save(...) bool
        +load(...) ChatCheckpoint
    }

    class ChatCheckpointStoreFactory {
        -_settings: Settings
        -_injector: Injector
        +get() ChatCheckpointStore
    }

    ChatCheckpointStore <|-- InMemoryChatCheckpointStore
    ChatCheckpointStore <|-- RedisChatCheckpointStore
    ChatCheckpointStoreFactory --> ChatCheckpointStore : creates
```
*Diagram 2: Checkpoint Store class hierarchy and factories.*

### Checkpoint Models and Factories
* `ChatCheckpoint`: A Pydantic model containing `correlation_id`, `request_data`, serialized `context_stack_data`, runtime state, iteration index, and `checkpoint_payload` (`private_gpt/components/engines/chat/checkpoint_store.py:31-49`()).
* `InMemoryChatCheckpointStore`: Thread-safe, single-process implementation using asyncio locks for tests and local execution (`private_gpt/components/engines/chat/checkpoint_store.py:87-168`()).
* `RedisChatCheckpointStore`: Distributed store used when background worker mode is configured to `arq` (`private_gpt/components/engines/chat/checkpoint_store.py:178-188`()).
* `ChatCheckpointStoreFactory`: Resolves the correct store implementation based on `settings.scheduler.chat.mode` (`private_gpt/components/engines/chat/checkpoint_store.py:170-189`()).

Sources: `private_gpt/components/engines/chat/checkpoint_store.py:31-189()`

---

## 3. Context Stack & Request Builder

The `ContextStack` manages ordered, immutable collections of context layers (`private_gpt/components/context/models/context_stack.py:17-30`()). Interceptors append layers across iterations to inject system prompts, documents, tool definitions, and sandbox mounts.

| Layer Type | Description | Key Operations |
| :--- | :--- | :--- |
| `UserInstructionsLayer` | System prompts and instructions | Priority sorting, rendering |
| `ToolDefinitionsLayer` | Available tool definitions (`ToolSpec`) | Deduplication, validation |
| `DocumentLayer` | Retrieved RAG documents / citations | Insertion-order collection |
| `MountsLayer` | VFS / Sandbox volume mounts | Identity deduplication |

```mermaid
sequenceDiagram
    participant Interceptor as "InterceptorPipeline"
    participant Stack as "ContextStack"
    participant Builder as "request_builder.py"
    participant Engine as "AsyncChatEngine"

    Interceptor->>Stack: append_layer(ToolDefinitionsLayer)
    Interceptor->>Stack: append_layer(DocumentLayer)
    Stack->>Stack: Frozen model copy (immutable)
    Engine->>Builder: build_request_from_context_stack(base, stack)
    Builder->>Stack: all_tools(), all_documents(), to_system_prompt()
    Builder-->>Engine: ResolvedChatRequest (materialized)
```
*Diagram 3: Context stack transformation and request materialization flow.*

### Request Building Utilities
* `build_initial_context_stack(request)`: Instantiates the stack from incoming request configuration, populating system prompts, tools, and initial document layers (`private_gpt/components/engines/chat/utils/request_builder.py:17-49`()).
* `build_request_from_context_stack(base_request, context_stack)`: Reconstructs a `ResolvedChatRequest` incorporating modifications made by interceptors during execution loops (`private_gpt/components/engines/chat/utils/request_builder.py:52-76`()).

Sources: `private_gpt/components/context/models/context_stack.py:17-125()`, `private_gpt/components/engines/chat/utils/request_builder.py:17-116()`

---

## 4. Background Workers & Task Handoff

When configured for asynchronous background execution via ARQ, chat sessions and tool callbacks are dispatched as tasks (`private_gpt/arq/tasks/chat/start.py:17-45()`, `private_gpt/arq/tasks/chat/resume.py:30-55`()).

* `start_chat_job`: ARQ task entrypoint that bootstraps an async engine execution using snapshots of execution context (`private_gpt/arq/tasks/chat/start.py:48-96`()).
* `resume_iteration_job`: Continues an iteration after external tool output or timeouts are registered (`private_gpt/arq/tasks/chat/resume.py:203-222`()).
* `tool_resume_job`: Receives tool execution results and records callbacks into the active engine (`private_gpt/arq/tasks/chat/resume.py:180-200`()).

Sources: `private_gpt/arq/tasks/chat/start.py:48-96()`, `private_gpt/arq/tasks/chat/resume.py:30-141()`, `private_gpt/arq/tasks/chat/resume.py:180-222()`

---

# Page: Interceptor Pipeline

# Interceptor Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/chat/schema_models.py](private_gpt/chat/schema_models.py)
- [private_gpt/components/chat/processors/chat_history/memory/strategies/condenser.py](private_gpt/components/chat/processors/chat_history/memory/strategies/condenser.py)
- [private_gpt/components/workflows/others/tree_summarize_synthesizer.py](private_gpt/components/workflows/others/tree_summarize_synthesizer.py)
- [private_gpt/server/chat/interceptors/chat_interceptor_service.py](private_gpt/server/chat/interceptors/chat_interceptor_service.py)
- [private_gpt/server/chat/interceptors/condensation_interceptor.py](private_gpt/server/chat/interceptors/condensation_interceptor.py)
- [private_gpt/server/chat/interceptors/document_processing_interceptor.py](private_gpt/server/chat/interceptors/document_processing_interceptor.py)
- [private_gpt/server/chat/interceptors/runtime_model_interceptor.py](private_gpt/server/chat/interceptors/runtime_model_interceptor.py)
- [private_gpt/server/chat/interceptors/schema_coercing_tool_interceptor.py](private_gpt/server/chat/interceptors/schema_coercing_tool_interceptor.py)
- [private_gpt/server/chat/interceptors/system_prompt_interceptor.py](private_gpt/server/chat/interceptors/system_prompt_interceptor.py)
- [private_gpt/server/chat/interceptors/tool_choice_interceptor.py](private_gpt/server/chat/interceptors/tool_choice_interceptor.py)
- [private_gpt/server/chat/interceptors/validator_request_interceptor.py](private_gpt/server/chat/interceptors/validator_request_interceptor.py)
- [tests/components/workflows/others/test_tree_summarize_synthesizer.py](tests/components/workflows/others/test_tree_summarize_synthesizer.py)
- [tests/engines/test_resumable_runtime.py](tests/engines/test_resumable_runtime.py)
- [tests/server/chat/interceptors/test_condensation_interceptor.py](tests/server/chat/interceptors/test_condensation_interceptor.py)
- [tests/server/chat/interceptors/test_schema_coercing_tool_interceptor.py](tests/server/chat/interceptors/test_schema_coercing_tool_interceptor.py)
- [tests/server/mcp/test_mcp_interceptor.py](tests/server/mcp/test_mcp_interceptor.py)
- [tests/server/mcp/test_mcp_tool_execution.py](tests/server/mcp/test_mcp_tool_execution.py)
- [tests/sse/test_sse.py](tests/sse/test_sse.py)

</details>



The interceptor pipeline provides an extensible middleware architecture for chat execution in privateGPT. It handles request preprocessing, validation, tool injection, document parsing, memory condensation, multimodal transformations, and response event filtering across defined request, loop, and response lifecycle phases.

---

## 1. Architecture & Interceptor Phases

The pipeline is managed by `ChatInterceptorService`, a singleton component that defines the master interceptor chain template [`[private_gpt/server/chat/interceptors/chat_interceptor_service.py:80-88]()`]. When a chat request executes, an independent clone of the chain is instantiated to ensure concurrent requests remain completely isolated [`[private_gpt/server/chat/interceptors/chat_interceptor_service.py:80-88]()`].

Interceptors are organized into distinct registration groups (`init`, `tools`, `preprocess`, `document`, etc.) that execute across specific `InterceptorPhase` stages [`[private_gpt/server/chat/interceptors/chat_interceptor_service.py:123-163]()`].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Request Validation"] --> B["Tool & MCP Discovery"]
        B --> C["History Preprocessing & Condensation"]
        C --> D["System Prompt & Citations"]
        D --> E["Streaming SSE Event Emission"]
    end

    subgraph "Code Entity Space"
        F["ValidatorRequestInterceptor"] --> G["McpRequestInterceptor"]
        G --> H["CondensationRequestInterceptor"]
        H --> SystemPrompt["SystemPromptRequestInterceptor"]
        SystemPrompt --> Filter["FilterZylonInterceptor"]
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> SystemPrompt
    E -.-> Filter
```
*Diagram 1: Bridging conceptual interceptor operations to their underlying Python classes.*

**Sources:**
- `private_gpt/server/chat/interceptors/chat_interceptor_service.py:80-163`
- `tests/sse/test_sse.py:78-134`

---

## 2. Request Interceptors Catalogue

Request interceptors mutate the request payload, validate inputs against target LLM constraints, or inject dynamic configuration prior to model invocation.

### System Prompt Interceptor
`SystemPromptRequestInterceptor` runs during iteration boundaries (`InterceptorPhase.BEFORE_ITERATION`) to inject platform headers and context layers [`[private_gpt/server/chat/interceptors/system_prompt_interceptor.py:30-44]()`]. It reads documents from the context stack, formats headers via `PromptBuilderService`, and rebuilds the request structure [`[private_gpt/server/chat/interceptors/system_prompt_interceptor.py:64-76]()`].

### Validation Interceptor
`ValidatorRequestInterceptor` enforces pre-flight constraints [`[private_gpt/server/chat/interceptors/validator_request_interceptor.py:35-40]()`]. It verifies that:
- Models supporting tools have function calling enabled [`[private_gpt/server/chat/interceptors/validator_request_interceptor.py:51-59]()`].
- Reasoning requirements match model configuration [`[private_gpt/server/chat/interceptors/validator_request_interceptor.py:61-67]()`].
- User messages are non-empty [`[private_gpt/server/chat/interceptors/validator_request_interceptor.py:69-77]()`].
- Multimodal payloads (`ImageBlock`, `AudioBlock`) respect model limits [`[private_gpt/server/chat/interceptors/validator_request_interceptor.py:79-111]()`].
- Token counts do not exceed effective limits [`[private_gpt/server/chat/interceptors/validator_request_interceptor.py:113-160]()`].

### Model Context Protocol (MCP) Interceptor
`McpRequestInterceptor` performs dynamic discovery of MCP servers, executing OAuth token refreshes and loading remote tool definitions [`[tests/server/mcp/test_mcp_interceptor.py:22-61]()`]. It emits token refresh lifecycle events (`McpTokensRefreshedEvent` or `McpTokensRefreshFailedEvent`) directly into the event stream [`[tests/server/mcp/test_mcp_interceptor.py:85-144]()`].

### Tool Choice & Schema Coercion Interceptors
- `ToolChoiceRequestInterceptor`: Maps API-level tool choices (auto, required, none) to internal LLM parameters.
- `SchemaCoercingToolInterceptor`: Sanitizes and validates dynamic tool JSON schemas against Pydantic model constraints to ensure compatibility with diverse inference servers [`[private_gpt/chat/schema_models.py:88-135]()`].

**Sources:**
- `private_gpt/server/chat/interceptors/system_prompt_interceptor.py:30-126`
- `private_gpt/server/chat/interceptors/validator_request_interceptor.py:35-162`
- `tests/server/mcp/test_mcp_interceptor.py:22-146`
- `private_gpt/chat/schema_models.py:88-135`

---

## 3. Loop & Response Interceptors

Loop interceptors execute on each iteration of the chat loop, whereas response interceptors manipulate or filter emitted server-sent events (`Event`).

```mermaid
graph TD
    subgraph "Execution Loop"
        Req["Incoming Request"] --> PhaseInit["InterceptorPhase.VALIDATION"]
        PhaseInit --> PhaseIter["InterceptorPhase.BEFORE_ITERATION"]
        PhaseIter --> Condensation["CondensationRequestInterceptor"]
        Condensation --> LLMCall["LLM Inference Call"]
        LLMCall --> ResponseFilter["FilterZylonInterceptor / ExtractCitationInterceptor"]
        ResponseFilter --> Client["SSE Stream Output"]
    end
```
*Diagram 2: Data flow and phase progression across the interceptor pipeline.*

### Condensation (TLDR) Interceptor
`CondensationRequestInterceptor` evaluates conversation history token counts and invokes `_condensation_producer` when thresholds are exceeded [`[private_gpt/server/chat/interceptors/condensation_interceptor.py:55-59]()`]. 
- Emits `RawContentBlockStartEvent` with a `TLDRBlock` [`[private_gpt/server/chat/interceptors/condensation_interceptor.py:72-77]()`].
- Streams delta updates using `RawContentBlockDeltaEvent` [`[private_gpt/server/chat/interceptors/condensation_interceptor.py:103-112]()`].
- Guarantees block closure via `RawContentBlockStopEvent` in `finally` blocks, preventing client-side stream hangs even if cancellation or errors occur [`[private_gpt/server/chat/interceptors/condensation_interceptor.py:135-147]()`].

### Multimodal & Document Interceptors
- `MultimodalRequestInterceptor` and media file processors format images and audio inputs for model ingestion.
- `DocumentFilePreprocessingInterceptor` and `DocumentProcessingRequestInterceptor` extract text chunks from uploaded files and populate the context stack.

### Citation Interceptors
- `CitationRequestInterceptor` injects citation formatting prompts when requested.
- `ExtractCitationInterceptor` scans outgoing response text blocks for reference markers, parsing them into structured citation metadata.

**Sources:**
- `private_gpt/server/chat/interceptors/chat_interceptor_service.py:108-120`
- `private_gpt/server/chat/interceptors/condensation_interceptor.py:1-189`
- `tests/server/chat/interceptors/test_condensation_interceptor.py:58-127`

---

## 4. Execution Flow & State Isolation

Interceptors are implemented as stateless classes [`[private_gpt/server/chat/interceptors/chat_interceptor_service.py:80-88]()`]. Execution state is carried entirely within `ChatInterceptorContext` [`[private_gpt/components/engines/chat/models/chat_interceptor_context.py]()`].

When an event sequence is processed (such as in SSE serialization testing), interceptors receive events sequentially via `intercept_event`, modifying or filtering them before they reach the output queue [`[tests/sse/test_sse.py:101-112]()`]. If an interceptor returns `None`, the event is suppressed.

**Sources:**
- `private_gpt/server/chat/interceptors/chat_interceptor_service.py:80-88`
- `tests/sse/test_sse.py:78-134`

---

# Page: Events, Content Blocks & Streaming (SSE)

# Events, Content Blocks & Streaming (SSE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/tools/events/adapters.py](private_gpt/components/tools/events/adapters.py)
- [private_gpt/components/tools/remote_execution.py](private_gpt/components/tools/remote_execution.py)
- [private_gpt/components/tools/tool_scheduler.py](private_gpt/components/tools/tool_scheduler.py)
- [private_gpt/events/event_serializer.py](private_gpt/events/event_serializer.py)
- [private_gpt/events/models/__init__.py](private_gpt/events/models/__init__.py)
- [private_gpt/events/models/_events.py](private_gpt/events/models/_events.py)
- [private_gpt/server/chat/interceptors/chat_interceptor_service.py](private_gpt/server/chat/interceptors/chat_interceptor_service.py)
- [private_gpt/server/mcp/config.py](private_gpt/server/mcp/config.py)
- [tests/server/events/test_mcp_tokens_refreshed_event.py](tests/server/events/test_mcp_tokens_refreshed_event.py)
- [tests/server/mcp/test_mcp_interceptor.py](tests/server/mcp/test_mcp_interceptor.py)
- [tests/server/mcp/test_mcp_tool_execution.py](tests/server/mcp/test_mcp_tool_execution.py)
- [tests/sse/test_sse.py](tests/sse/test_sse.py)

</details>



## Purpose and Scope
This page documents the event-driven streaming infrastructure underlying PrivateGPT's Server-Sent Events (SSE) transport layer. It covers the Pydantic event models (`Event` union), content block definitions, event serialization via `StreamingEventHandler`, response-level stream interceptors, and tool-specific event adapters that translate execution outcomes into Anthropic-compatible or Zylon-native streaming events.

---

## 1. Event Models & Union Architecture

PrivateGPT normalizes chat engine outputs and system notifications into a discriminated Pydantic union called `Event` [private_gpt/events/models/_events.py:161-173](). The base protocol is shared across standard streaming blocks and extended system events.

### The `Event` Union
The event union supports standard chat transmission blocks (Anthropic/Claude compatible) alongside custom platform events (such as OAuth token refreshes and keepalives):

```mermaid
graph TD
    subcode["Event Union"]
        Event["Event (Discriminated Union type)"]
        Event --> RawMsgStart["RawMessageStartEvent"]
        Event --> RawMsgDelta["RawMessageDeltaEvent"]
        Event --> RawMsgStop["RawMessageStopEvent"]
        Event --> RawBlockStart["RawContentBlockStartEvent"]
        Event --> RawBlockDelta["RawContentBlockDeltaEvent"]
        Event --> RawBlockStop["RawContentBlockStopEvent"]
        Event --> Ping["PingEvent"]
        Event --> McpRefreshed["McpTokensRefreshedEvent"]
        Event --> McpFailed["McpTokensRefreshFailedEvent"]
        Event --> Err["FatalError"]
    end
```
*Sources: [private_gpt/events/models/_events.py:161-173]()*

Each event type is distinguished by its `type` literal field. For instance, `RawContentBlockStartEvent` initiates a block with a unique `block_id` and an initial block definition [private_gpt/events/models/_events.py:18-27](), whereas `PingEvent` serves as an SSE keepalive mechanism [private_gpt/events/models/_events.py:128-132]().

Sources: [private_gpt/events/models/_events.py:1-173]()

---

## 2. Content Block & Delta Typology

Content blocks represent individual components within a message stream, including text, reasoning steps, tool usage requests, and tool execution results.

### Content Block Classes
* **`TextBlock` & `TextDelta`**: Standard textual output and incremental string deltas [private_gpt/events/models/_content_blocks.py:33](), [private_gpt/events/models/_deltas.py:57]().
* **`ThinkingBlock` & `ThinkingDelta`**: Encapsulates model chain-of-thought generation [private_gpt/events/models/_content_blocks.py:37](), [private_gpt/events/models/_deltas.py:58]().
* **`ToolUseBlock` & `ToolResultBlock`**: Represents model-invoked tool calls and their corresponding execution outputs [private_gpt/events/models/_content_blocks.py:39](), [private_gpt/events/models/_tool_result_blocks.py:88]().
* **Specialized Results**: Domain-specific blocks like `BashCodeExecutionToolResultBlock`, `WebSearchToolResultBlock`, and `TextEditorCodeExecutionToolResultBlock` [private_gpt/events/models/_tool_result_blocks.py:82-90]().

Sources: [private_gpt/events/models/__init__.py:14-91]()

---

## 3. Event Interceptors & Streaming Pipeline

Events emitted by the chat execution engine flow through an interceptor pipeline (`ChatResponseLoopInterceptor` implementations) before being serialized to the client [tests/sse/test_sse.py:78-112](). 

```mermaid
graph TD
    subcode["Streaming Pipeline & Interceptors"]
        Engine["ChatLoopEngine.run"] --> Gen["AsyncGenerator[Event]"]
        Gen --> PingFilter["PingEventInterceptor"]
        PingFilter --> ZylonFilter["FilterZylonInterceptor"]
        ZylonFilter --> Serializer["StreamingEventHandler.serialize"]
        Serializer --> Transport["SSE Transport Response"]
    end
```
*Sources: [tests/sse/test_sse.py:78-148](), [private_gpt/events/event_serializer.py:40-43]()*

The pipeline allows interceptors to inspect, modify, inject (such as `PingEvent` keepalives), or drop events based on the requested response format (`anthropic` vs `zylon`) [tests/sse/test_sse.py:80-112]().

Sources: [tests/sse/test_sse.py:1-208]()

---

## 4. Serialization & Stream Status (`StreamingEventHandler`)

The `StreamingEventHandler` class handles serialization and deserialization of the `Event` union, mapping string discriminators to their corresponding Pydantic models [private_gpt/events/event_serializer.py:22-65]().

### Core Responsibilities
* **`serialize(event)`**: Dumps any `BaseModel` event to a compact JSON string via `model_dump_json()` [private_gpt/events/event_serializer.py:40-42]().
* **`deserialize(data)`**: Parses raw JSON strings, identifies the `type` discriminator field, and validates against the mapped event class [private_gpt/events/event_serializer.py:44-64]().
* **`get_current_status(event)`**: Maps streaming events to high-level `StreamStatus` states (`PENDING`, `PROCESSING`, `COMPLETED`, `FAILED`) [private_gpt/events/event_serializer.py:66-82]().
* **`error_event(correlation_id, error)`**: Wraps caught exceptions into a serializable `FatalError` [private_gpt/events/event_serializer.py:84-86]().

Sources: [private_gpt/events/event_serializer.py:1-86]()

---

## 5. Tool Event Adapters (`ToolEventAdapter`)

Tool execution results are translated into streamable blocks using specialized event adapters [private_gpt/components/tools/events/adapters.py:44-69](). These adapters handle distinct formatting requirements for client tools, server tools, and sandboxed code execution environments.

```mermaid
graph TD
    subcode["Tool Event Adaptation Hierarchy"]
        BaseAdapter["ToolEventAdapter"] --> ClientAdapter["ClientToolEventAdapter"]
        BaseAdapter --> ServerAdapter["ServerToolEventAdapter"]
        ServerAdapter --> BashAdapter["BashCodeExecutionEventAdapter"]
        ServerAdapter --> TextEditAdapter["TextEditorCodeExecutionEventAdapter"]
        ServerAdapter --> WebSearchAdapter["WebSearchEventAdapter"]
    end
```
*Sources: [private_gpt/components/tools/events/adapters.py:44-200]()*

* **`ClientToolEventAdapter`**: Constructs `ClientToolUseBlock` and `ClientToolResultBlock` instances, formatting error messages and rendering results [private_gpt/components/tools/events/adapters.py:80-96]().
* **`ServerToolEventAdapter`**: Produces `ServerToolUseBlock` and `ServerToolResultBlock` structures for server-managed operations [private_gpt/components/tools/events/adapters.py:99-125]().
* **Specialized Adapters**: `BashCodeExecutionEventAdapter` and `TextEditorCodeExecutionEventAdapter` map execution outcomes into specific code execution result blocks and error structures [private_gpt/components/tools/events/adapters.py:127-181]().

Sources: [private_gpt/components/tools/events/adapters.py:1-259]()

---

# Page: Prompts & History Processing

# Prompts & History Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/celery/task_helper.py](private_gpt/celery/task_helper.py)
- [private_gpt/celery/tasks/ingestion/__init__.py](private_gpt/celery/tasks/ingestion/__init__.py)
- [private_gpt/components/chat/processors/chat_history/documents/document_images.py](private_gpt/components/chat/processors/chat_history/documents/document_images.py)
- [private_gpt/components/chat/processors/chat_history/documents/document_preprocessor.py](private_gpt/components/chat/processors/chat_history/documents/document_preprocessor.py)
- [private_gpt/components/chat/processors/chat_history/multimodality/multimodality_preprocessor.py](private_gpt/components/chat/processors/chat_history/multimodality/multimodality_preprocessor.py)
- [private_gpt/components/prompts/prompt_builder.py](private_gpt/components/prompts/prompt_builder.py)
- [private_gpt/components/prompts/templates/chat/guidelines/citations.j2](private_gpt/components/prompts/templates/chat/guidelines/citations.j2)
- [private_gpt/components/prompts/templates/chat/tools/bash.j2](private_gpt/components/prompts/templates/chat/tools/bash.j2)
- [private_gpt/components/tools/builders/convert_documents_tool_builder.py](private_gpt/components/tools/builders/convert_documents_tool_builder.py)
- [private_gpt/server/chat/interceptors/document_file_interceptor.py](private_gpt/server/chat/interceptors/document_file_interceptor.py)
- [private_gpt/server/chat/interceptors/multimodal_interceptor.py](private_gpt/server/chat/interceptors/multimodal_interceptor.py)
- [private_gpt/server/chat/interceptors/platform_guidelines_interceptor.py](private_gpt/server/chat/interceptors/platform_guidelines_interceptor.py)
- [tests/celery/test_task_registry.py](tests/celery/test_task_registry.py)
- [tests/components/documents/test_document_images.py](tests/components/documents/test_document_images.py)
- [tests/components/documents/test_document_preprocessor.py](tests/components/documents/test_document_preprocessor.py)
- [tests/components/ingestion/test_ingestion_scheduler.py](tests/components/ingestion/test_ingestion_scheduler.py)
- [tests/components/multimodality/test_multimodality.py](tests/components/multimodality/test_multimodality.py)
- [tests/components/prompts/test_prompt_builder_service.py](tests/components/prompts/test_prompt_builder_service.py)
- [tests/components/tools/test_convert_documents_tool_builder.py](tests/components/tools/test_convert_documents_tool_builder.py)

</details>



This page details the prompt generation architecture, conversation condensation/TLDR memory strategies, and the preprocessing pipelines for documents and multimodal assets in `privateGPT`. These mechanisms bridge raw user requests, external file attachments, and media payloads into structured, optimized context windows for the underlying LLM inference engines.

---

## 1. Prompt Builder & Jinja Template Architecture

The prompt composition layer is centered around `PromptBuilderService` [private_gpt/components/prompts/prompt_builder.py:56-60]() and `PromptTemplateService`, leveraging Jinja2 templates for structured prompt assembly.

`PromptBuilderService` manages system headers, retrieved context, citations, conversation condensation, and tool namespaces. When tools are active, `_build_tool_namespace()` [private_gpt/components/prompts/prompt_builder.py:38-52]() extracts tool identifiers and canonical names to populate a lightweight `_ToolNamespace` [private_gpt/components/prompts/prompt_builder.py:29-36](), enabling conditional template branches based on available tools (e.g., `has_code_execution`, `has_convert_documents`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        PBS["PromptBuilderService"]
        PTS["PromptTemplateService"]
        TNS["_ToolNamespace"]
        BTNS["_build_tool_namespace()"]
    end

    subnlp["Natural Language Space"]
        CTXT["Context / RAG Injection"]
        COND["Chat Condensation"]
        SYS["System Headers / Date"]
        TPL["Jinja2 Templates (.j2)"]
    end

    PBS --> PTS
    BTNS --> TNS
    TNS --> PTS
    PTS --> TPL
    PBS --> CTXT
    PBS --> COND
    PBS --> SYS

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/components/prompts/prompt_builder.py:29-60]()*

---

## 2. Conversation Condensation & TLDR Memory Strategies

To handle multi-turn conversations exceeding token limits or requiring standalone query formulation for retrieval, `PromptBuilderService` provides conversation condensation capabilities via `create_chat_condense_prompt` [private_gpt/components/prompts/prompt_builder.py:90-104]().

| Method / Parameter | Target Template | Description |
| :--- | :--- | :--- |
| `create_chat_condense_prompt` | `chat/condense/condense.j2` | Rewrites follow-up questions into standalone queries using prior `chat_history` and `question`. |
| `max_words` | N/A | Optional word count constraint injected into the condensation prompt [private_gpt/components/prompts/prompt_builder.py:94-101](). |
| `few_shots` | N/A | Boolean flag enabling or disabling few-shot examples within the condense template [private_gpt/components/prompts/prompt_builder.py:95-102](). |

Test suites validate these prompt contracts across various edge cases, including empty chat histories and large word limits [tests/components/prompts/test_prompt_builder_service.py:42-127]().

Sources: [private_gpt/components/prompts/prompt_builder.py:90-104](), [tests/components/prompts/test_prompt_builder_service.py:42-127]()

---

## 3. Document History Preprocessing & Conversion

Document attachments in user messages undergo preprocessing before reaching the LLM or tool execution loop. This is managed by `DocumentFilePreprocessingInterceptor` [private_gpt/server/chat/interceptors/document_file_interceptor.py:44-142]() and `preprocess_document_history` [private_gpt/components/chat/processors/chat_history/documents/document_preprocessor.py:190-198]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        DFPI["DocumentFilePreprocessingInterceptor"]
        PDH["preprocess_document_history()"]
        USAND["_upload_to_sandbox()"]
        INLINE["_inline_as_text()"]
        CDTB["ConvertDocumentsToolBuilder"]
    end

    subnlp["Natural Language Space"]
        DOCS["Document Attachments"]
        TXT["Extracted Markdown Text"]
        SAND["Sandbox File Mount"]
    end

    DFPI -->|"Iteration 0 Check"| USAND
    USAND -->|"Has Code Execution & Tool"| SAND
    USAND -->|"Fallback"| INLINE
    INLINE --> PDH
    PDH --> TXT
    CDTB -->|"Runtime Sandbox Conversion"| TXT

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [private_gpt/server/chat/interceptors/document_file_interceptor.py:44-142](), [private_gpt/components/chat/processors/chat_history/documents/document_preprocessor.py:190-198](), [private_gpt/components/tools/builders/convert_documents_tool_builder.py:90-162]*

### Implementation Flow
1. **Interceptor Gate**: `DocumentFilePreprocessingInterceptor.intercept()` executes strictly on iteration `0` of `InterceptorPhase.BEFORE_ITERATION` [private_gpt/server/chat/interceptors/document_file_interceptor.py:79-83]().
2. **Sandbox vs Inline**: If code execution tools and the `convert_documents` tool are active, attachments are written directly to the sandbox mount via `upload_document_history` [private_gpt/server/chat/interceptors/document_file_interceptor.py:90-141](). Otherwise, documents are parsed in-line as text using `preprocess_document_history` [private_gpt/server/chat/interceptors/document_file_interceptor.py:143-174]().
3. **Image Resolution**: Embedded base64 images inside converted documents are processed via `resolve_document_images()` to apply vision transformations or placeholder substitutions [private_gpt/components/chat/processors/chat_history/documents/document_images.py:16-41]().
4. **Tool-Based Conversion**: `ConvertDocumentsToolBuilder` provides the runtime server-side tool spec (`convert_documents`) that handles batched parallel conversions inside active sandbox sessions [private_gpt/components/tools/builders/convert_documents_tool_builder.py:90-162]().

Sources: [private_gpt/server/chat/interceptors/document_file_interceptor.py:44-142](), [private_gpt/components/chat/processors/chat_history/documents/document_preprocessor.py:83-187](), [private_gpt/components/chat/processors/chat_history/documents/document_images.py:16-41](), [private_gpt/components/tools/builders/convert_documents_tool_builder.py:90-162]()

---

## 4. Multimodal History Preprocessing

Multimodal assets (images and audio blocks within conversation histories) are preprocessed prior to inference by `MultimodalRequestInterceptor` [private_gpt/server/chat/interceptors/multimodal_interceptor.py:39-115]() and `preprocess_multimodal_message` [private_gpt/components/chat/processors/chat_history/multimodality/multimodality_preprocessor.py:94-137]().

### Preprocessing Steps
* **Model Resolution**: `MultimodalRequestInterceptor.resolve_multimodal_models()` inspects the main LLM and registry configuration to assign dedicated multimodal capability handlers for images and audio [private_gpt/server/chat/interceptors/multimodal_interceptor.py:117-154]().
* **Concurrency & Bounding**: `preprocess_multimodal_message` evaluates image and audio requirements, checks capability constraints (`max_images_supported`, `max_audios_supported`), and executes conversions concurrently using bounded `asyncio.Semaphore` wrappers [private_gpt/server/chat/interceptors/multimodal_interceptor.py:75-91](), [private_gpt/components/chat/processors/chat_history/multimodality/multimodality_preprocessor.py:94-137]().
* **Fallback Handling**: If a modality processor fails, error fallbacks remove the raw media blocks and append informative error strings to maintain message schema integrity [private_gpt/components/chat/processors/chat_history/multimodality/multimodality_preprocessor.py:31-54]().

Sources: [private_gpt/server/chat/interceptors/multimodal_interceptor.py:39-154](), [private_gpt/components/chat/processors/chat_history/multimodality/multimodality_preprocessor.py:94-137]()

---

# Page: Models: LLM & Embeddings

# Models: LLM & Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/docs.yml](fern/docs.yml)
- [fern/docs/pages/providers/api-route.mdx](fern/docs/pages/providers/api-route.mdx)
- [fern/docs/pages/providers/cheaperinference.mdx](fern/docs/pages/providers/cheaperinference.mdx)
- [fern/docs/pages/providers/daoxe.mdx](fern/docs/pages/providers/daoxe.mdx)
- [fern/docs/pages/providers/opper.mdx](fern/docs/pages/providers/opper.mdx)
- [fern/docs/pages/providers/orcarouter.mdx](fern/docs/pages/providers/orcarouter.mdx)
- [fern/docs/pages/providers/overview.mdx](fern/docs/pages/providers/overview.mdx)
- [private_gpt/components/embedding/embedding_component.py](private_gpt/components/embedding/embedding_component.py)
- [private_gpt/components/llm/llm_component.py](private_gpt/components/llm/llm_component.py)
- [private_gpt/settings/settings.py](private_gpt/settings/settings.py)
- [settings.yaml](settings.yaml)

</details>



The models subsystem in PrivateGPT provides a unified abstraction layer over local inference binaries, self-hosted servers, and cloud-hosted AI gateways. It handles runtime component initialization, dynamic model discovery, factory routing, and lifecycle management for both Large Language Models (LLMs) and vector embedding models.

---

## 4.1. LLM Components & Providers

The LLM subsystem centers around `LLMComponent`, a singleton service responsible for discovering, instantiating, and managing language model instances [private_gpt/components/llm/llm_component.py:29-45](). It leverages a factory registry pattern (`LLMFactoryRegistry`) to instantiate specific underlying clients—such as custom OpenAI-compatible clients, response parsers, or cloud gateway handlers—based on configuration flags and model modes defined in `settings.yaml` [settings.yaml:118-123](). 

```mermaid
graph TD
    subgraph "Natural Language Space: Model Initialization"
      A["LLM Configuration & Settings"] --> B["LLMComponent Singleton"]
      B --> C["LLMFactoryRegistry"]
      C --> D["Custom OpenAI / Sagemaker Clients"]
    end
    subgraph "Code Entity Space"
      A_code["private_gpt/settings/settings.py:Settings"] --> B_code["private_gpt/components/llm/llm_component.py:LLMComponent"]
      B_code --> C_code["private_gpt/components/llm/factories/registry.py:LLMFactoryRegistry"]
      C_code --> D_code["private_gpt/components/llm/custom/base.py:ZylonLLM"]
    end
    A -.-> A_code
    B -.-> B_code
    C -.-> C_code
    D -.-> D_code
```
**Sources:** `private_gpt/components/llm/llm_component.py:29-45`, `settings.yaml:118-123`

For technical details on model configurations, custom provider clients, reasoning budget decorators, and prompt styles, see [LLM Components & Providers](#4.1).

---

## 4.2. Embeddings & Model Discovery

Parallel to the LLM layer, `EmbeddingComponent` manages vector embedding models via `EmbeddingRegistry` [private_gpt/components/embedding/embedding_component.py:16-30](). When auto-discovery is active, the system queries the configured endpoint's `/v1/models` route to dynamically register available embedding and completion models [private_gpt/components/embedding/embedding_component.py:32-47](). This allows PrivateGPT to automatically align vector dimensions and handle context window metadata without manual intervention.

```mermaid
graph TD
    subgraph "Natural Language Space: Embedding Discovery"
      W["OpenAI Compatible API Base"] --> X["EmbeddingComponent Auto-Discovery"]
      X --> Y["EmbeddingFactoryRegistry"]
      Y --> Z["BaseEmbedding LlamaIndex Instance"]
    end
    subgraph "Code Entity Space"
      W_code["private_gpt/settings/settings.py:openai"] --> X_code["private_gpt/components/embedding/embedding_component.py:EmbeddingComponent"]
      X_code --> Y_code["private_gpt/components/embedding/factories/factory.py:EmbeddingFactoryRegistry"]
      Y_code --> Z_code["llama_index.core.embeddings.BaseEmbedding"]
    end
    W -.-> W_code
    X -.-> X_code
    Y -.-> Y_code
    Z -.-> Z_code
```
**Sources:** `private_gpt/components/embedding/embedding_component.py:16-47`, `settings.yaml:125-129`

For technical details on embedding factories, factory registry lookups, and auto-discovery fallback behaviors, see [Embeddings & Model Discovery](#4.2).

---

## 4.3. Tokenizers & Prompt Budgeting

Prompt budgeting and token calculation rely on modular tokenizer interfaces (`TokenizerBase` and `AsyncTokenizerBase`) [private_gpt/components/llm/tokenizers/tokenizer_base.py:1-22](). When an inference server lacks a dedicated `/tokenize` endpoint (such as standard Ollama instances), PrivateGPT falls back to character-based token estimation heuristics [fern/docs/pages/providers/overview.mdx:72-80](). The prompt helper manages sliding windows, history truncation, and system prompt space reservation.

For technical implementation specifics regarding token counting fallbacks, tokenizer base classes, and prompt context window management, see [Tokenizers & Prompt Budgeting](#4.3).

---

## 4.4. Inference Provider Guides

PrivateGPT interacts natively with any OpenAI-compatible server through the `OPENAI_API_BASE` configuration variable [fern/docs/pages/providers/overview.mdx:6-10](). Supported local inference binaries and runtimes include Ollama, LM Studio, LlamaCPP Server, and vLLM [fern/docs/pages/providers/overview.mdx:16-34](). Additionally, cloud gateways such as Opper, OrcaRouter, DaoXE, and Cheaper Inference are supported out-of-the-box [fern/docs/pages/providers/overview.mdx:35-54](). Configurations also support split-server topologies where chat completions and embedding generation route to separate backend endpoints.

For step-by-step connection guides, feature compatibility matrices, and specialized gateway configuration profiles, see [Inference Provider Guides](#4.4).

---

# Page: LLM Components & Providers

# LLM Components & Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/__main__.py](private_gpt/__main__.py)
- [private_gpt/components/engines/chat/interceptors/restore_stateless_input_interceptor.py](private_gpt/components/engines/chat/interceptors/restore_stateless_input_interceptor.py)
- [private_gpt/components/engines/chat/models/chat_llm_params.py](private_gpt/components/engines/chat/models/chat_llm_params.py)
- [private_gpt/components/engines/chat/models/chat_loop_state.py](private_gpt/components/engines/chat/models/chat_loop_state.py)
- [private_gpt/components/engines/chat/models/chat_state.py](private_gpt/components/engines/chat/models/chat_state.py)
- [private_gpt/components/llm/custom/base.py](private_gpt/components/llm/custom/base.py)
- [private_gpt/components/llm/custom/openai.py](private_gpt/components/llm/custom/openai.py)
- [private_gpt/components/llm/custom/openairesponses.py](private_gpt/components/llm/custom/openairesponses.py)
- [private_gpt/components/llm/custom/sagemaker.py](private_gpt/components/llm/custom/sagemaker.py)
- [private_gpt/components/llm/decorators/reasoning_budget.py](private_gpt/components/llm/decorators/reasoning_budget.py)
- [private_gpt/components/llm/models.py](private_gpt/components/llm/models.py)
- [private_gpt/components/llm/prompt_styles/prompt_style_base.py](private_gpt/components/llm/prompt_styles/prompt_style_base.py)
- [private_gpt/di.py](private_gpt/di.py)
- [private_gpt/main.py](private_gpt/main.py)
- [tests/components/llm/test_models.py](tests/components/llm/test_models.py)
- [tests/engines/test_resumable_runner.py](tests/engines/test_resumable_runner.py)

</details>



## Purpose and Scope
This page documents the LLM component architecture, specialized custom LLM clients (`PatchedOpenAILLM`, `PatchedOpenAIResponsesLLM`, and `SagemakerLLM`), structured output handlers, reasoning budget decorators, and prompt style abstractions within PrivateGPT. It details how LlamaIndex LLM integrations are extended to support robust client caching, async loop handling, custom reasoning budgets, and schema-guided decoding.

---

## 1. LLM Component Architecture & Registries

PrivateGPT configures and injects LLM instances through modular components. The LLM integration layer bridges standard LlamaIndex `LLM` abstractions with custom subclasses that handle provider-specific nuances, connection pooling, and message normalization.

```mermaid
graph TD
    sub5[""Configuration / Settings""] -->|"Settings"| sub1[""LLMComponent""]
    sub1 -->|"Instantiates"| sub2[""PatchedOpenAILLM""]
    sub1 -->|"Instantiates"| sub3[""PatchedOpenAIResponsesLLM""]
    sub1 -->|"Instantiates"| sub4[""SagemakerLLM""]
    sub2 -->|"Wraps"| sub6[""StructuredChatMixin""]
    sub3 -->|"Wraps"| sub6
```
*Sources: `private_gpt/components/llm/custom/openai.py:58-82` [private_gpt/components/llm/custom/openai.py:58-82](), `private_gpt/components/llm/custom/openairesponses.py:58-62` [private_gpt/components/llm/custom/openairesponses.py:58-62](), `private_gpt/components/llm/custom/sagemaker.py:107-144` [private_gpt/components/llm/custom/sagemaker.py:107-144]() *

---

## 2. Custom LLM Clients

### Patched OpenAI LLM (`PatchedOpenAILLM`)
The `PatchedOpenAILLM` class extends the base LlamaIndex OpenAI implementation [private_gpt/components/llm/custom/openai.py:32-58]() and mixes in `StructuredChatMixin` [private_gpt/components/llm/custom/openai.py:19-20](). 

Key modifications include:
* **Per-Event-Loop Async Client Caching**: To prevent `AsyncOpenAI` client recreation on every call (which drops TLS contexts and connection pools on short-lived loops), `_get_aclient()` caches clients using a `weakref.WeakKeyDictionary` indexed by the running event loop [private_gpt/components/llm/custom/openai.py:61-82]().
* **Structured Output Response Formatting**: `_build_openai_response_format()` translates `StructuredOutputsParams` into OpenAI-compatible `response_format` JSON schemas with strict validation enabled [private_gpt/components/llm/custom/openai.py:84-108]().
* **Message Normalization**: `_normalize_chat_messages()` and `_normalize_openai_response()` ensure message blocks, `tool_calls` structures, and usage tokens map cleanly [private_gpt/components/llm/custom/openai.py:110-182]().

```mermaid
graph TD
    sub1[""ChatRequest""] --> sub2[""PatchedOpenAILLM._normalize_chat_messages""]
    sub2 --> sub3[""AsyncOpenAI Client Cache""]
    sub3 --> sub4[""OpenAI API Server""]
    sub4 --> sub5[""PatchedOpenAILLM._normalize_openai_response""]
    sub5 --> sub6[""Normalized ChatResponse""]
```
*Sources: `private_gpt/components/llm/custom/openai.py:61-182` [private_gpt/components/llm/custom/openai.py:61-182]() *

### Patched OpenAI Responses LLM (`PatchedOpenAIResponsesLLM`)
`PatchedOpenAIResponsesLLM` extends LlamaIndex's `OpenAIResponses` class to support advanced reasoning options and tool definitions under the OpenAI Responses API [private_gpt/components/llm/custom/openairesponses.py:30-62]().
* **Reasoning Effort Mapping**: Converts internal `ReasoningEffort` enums into Responses API reasoning options (`effort` and `summary`) [private_gpt/components/llm/custom/openairesponses.py:85-103]().
* **Stop Reason Derivation**: Derives unified `StopReasonEnum` statuses from response objects (`incomplete`, `max_output_tokens`, `content_filter`, or tool calls) [private_gpt/components/llm/custom/openairesponses.py:105-151]().

*Sources: `private_gpt/components/llm/custom/openairesponses.py:58-151` [private_gpt/components/llm/custom/openairesponses.py:58-151]() *

### Sagemaker LLM (`SagemakerLLM`)
`SagemakerLLM` inherits from LlamaIndex `CustomLLM` to interface with deployed AWS SageMaker inference endpoints (such as Text Generation Inference containers) [private_gpt/components/llm/custom/sagemaker.py:107-144]().
* **Line Iterator Parsing**: `LineIterator` parses chunked byte streams returned by Sagemaker event streams, handling JSON objects split across payload parts [private_gpt/components/llm/custom/sagemaker.py:47-105]().
* **Boto3 Runtime Integration**: Communicates via `sagemaker-runtime` using `boto3` and `aiobotocore` sessions for credential loading [private_gpt/components/llm/custom/sagemaker.py:9-10, 113-147]().

*Sources: `private_gpt/components/llm/custom/sagemaker.py:47-147` [private_gpt/components/llm/custom/sagemaker.py:47-147]() *

---

## 3. Structured Outputs & Parameters

Structured generation parameters are managed through `StructuredOutputsParams` and `SamplingParameters` [private_gpt/components/llm/custom/base.py:18-143, 145-177]().

```mermaid
graph TD
    sub1[""API Request Payload""] --> sub2[""normalize_structured_outputs""]
    sub2 --> sub3[""StructuredOutputsParams""]
    sub3 --> sub4[""json_schema / regex / choice / grammar""]
    sub4 --> sub5[""Backend Logit Processor / Response Format""]
```
*Sources: `private_gpt/components/llm/custom/base.py:18-143` [private_gpt/components/llm/custom/base.py:18-143]() *

* **`StructuredOutputsParams`**: Defines parameters for guided decoding, accepting JSON schemas, regular expressions, discrete choices, or grammars, along with whitespace and fallback decoding controls [private_gpt/components/llm/custom/base.py:18-58]().
* **Normalization**: `normalize_structured_outputs()` handles untyped boundaries, validating dictionaries, JSON strings, or Pydantic models back into structured parameters [private_gpt/components/llm/custom/base.py:103-143]().

*Sources: `private_gpt/components/llm/custom/base.py:18-143` [private_gpt/components/llm/custom/base.py:18-143]() *

---

## 4. Reasoning Budget Decorators & Thinking Models

For models that allocate generation tokens towards internal reasoning or "thinking" passes (e.g., o1-style or extended thinking models), PrivateGPT provides `with_reasoning_budget_chat` and `with_reasoning_budget_stream_chat` decorators [private_gpt/components/llm/decorators/reasoning_budget.py:135-204]().

### Execution Flow for Reasoning Budgets
1. **Extraction & Resolution**: Extracts `reasoning_budget` or maps `ReasoningEffort` levels to token budgets [private_gpt/components/llm/decorators/reasoning_budget.py:72-125]().
2. **Phase 1 Execution**: Calls the underlying LLM chat function restricted to the computed reasoning budget (`max_tokens = budget`) [private_gpt/components/llm/decorators/reasoning_budget.py:168-175]().
3. **Truncation Check**: If the output is truncated (`_is_truncated_thinking`) with no immediate content or tool calls, a second phase is triggered [private_gpt/components/llm/decorators/reasoning_budget.py:38-42, 176-185]().
4. **Phase 2 & Merge**: Appends the Phase 1 message to history and calls the LLM with remaining token capacity (`max_tokens - budget`), finally merging token usage and thinking blocks [private_gpt/components/llm/decorators/reasoning_budget.py:53-70, 83-87, 179-186]().

```mermaid
graph TD
    sub1[""Client Chat Call""] --> sub2[""with_reasoning_budget_chat""]
    sub2 --> sub3[""Phase 1: Generate with reasoning budget""]
    sub3 --> sub4{"Is truncated thinking?"}
    sub4 -->|"Yes"| sub5[""Phase 2: Generate response content with remainder tokens""]
    sub5 --> sub6[""Merge Responses & Usage stats""]
    sub4 -->|"No"| sub6
```
*Sources: `private_gpt/components/llm/decorators/reasoning_budget.py:38-186` [private_gpt/components/llm/decorators/reasoning_budget.py:38-186]() *

*Sources: `private_gpt/components/llm/decorators/reasoning_budget.py:1-204` [private_gpt/components/llm/decorators/reasoning_budget.py:1-204](), `private_gpt/components/llm/models.py:1-37` [private_gpt/components/llm/models.py:1-37]() *

---

# Page: Embeddings & Model Discovery

# Embeddings & Model Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/docs/pages/api-guide/ingestion.mdx](fern/docs/pages/api-guide/ingestion.mdx)
- [fern/docs/pages/storage/storage.mdx](fern/docs/pages/storage/storage.mdx)
- [fern/docs/pages/storage/vectordb.mdx](fern/docs/pages/storage/vectordb.mdx)
- [private_gpt/celery/backend_config.py](private_gpt/celery/backend_config.py)
- [private_gpt/celery/broker_config.py](private_gpt/celery/broker_config.py)
- [private_gpt/components/embedding/embedding_component.py](private_gpt/components/embedding/embedding_component.py)
- [private_gpt/components/embedding/factories/openailike.py](private_gpt/components/embedding/factories/openailike.py)
- [private_gpt/components/llm/llm_component.py](private_gpt/components/llm/llm_component.py)
- [private_gpt/components/llm/tokenizers/models/model_discovery.py](private_gpt/components/llm/tokenizers/models/model_discovery.py)
- [private_gpt/components/sqlite/sqlite_client.py](private_gpt/components/sqlite/sqlite_client.py)
- [private_gpt/settings/settings.py](private_gpt/settings/settings.py)
- [settings.yaml](settings.yaml)
- [tests/components/embedding/test_openai_embedding_factory.py](tests/components/embedding/test_openai_embedding_factory.py)
- [tests/components/llm/tokenizers/models/test_concurrency.py](tests/components/llm/tokenizers/models/test_concurrency.py)

</details>



## Purpose and Scope

This page documents the embedding initialization infrastructure and model discovery subsystems within PrivateGPT. Specifically, it covers the role of `EmbeddingComponent`, the `OpenAILikeEmbeddingFactory`, dynamic model auto-discovery via OpenAI-compatible endpoints, and how context window metadata and embedding configurations are resolved and managed.

---

## 1. EmbeddingComponent Implementation

`EmbeddingComponent` is a singleton service responsible for managing embedding model instances, coordinating discovery, and exposing accessors for the vector search and ingestion pipelines [private_gpt/components/embedding/embedding_component.py:15-30]().

When initialized via dependency injection, `EmbeddingComponent` inspects the active application settings (`Settings`), builds an `EmbeddingFactoryRegistry`, and extracts enabled embedding configurations from the `models` list [private_gpt/components/embedding/embedding_component.py:18-28]().

```mermaid
graph TD
    A["Settings"] --> B["EmbeddingComponent"]
    B --> C["EmbeddingFactoryRegistry"]
    B --> D["_discover_models"]
    C --> E["EmbeddingFactory"]
    E --> F["EmbeddingRegistry"]
    F --> G["BaseEmbedding Instance"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Embedding Component Initialization Flow bridging configuration to registry instances.*

Sources: [private_gpt/components/embedding/embedding_component.py:15-83]()

### Key Methods and Data Flow

- `__init__(settings, embed_registry)`: Bootstraps factories, parses user-configured models where `model.type == "embedding"` and `model.enabled`, and triggers `_initialize_models()` [private_gpt/components/embedding/embedding_component.py:18-31]().
- `_discover_models()`: Queries external OpenAI-compatible embedding APIs if `auto_discover_models` is enabled [private_gpt/components/embedding/embedding_component.py:32-47]().
- `_initialize_models()`: Instantiates models via their respective factories, registers them in `EmbeddingRegistry`, and handles default model fallbacks [private_gpt/components/embedding/embedding_component.py:49-100]().
- `get_embed(model_id)`: Resolves and returns the underlying LlamaIndex `BaseEmbedding` instance [private_gpt/components/embedding/embedding_component.py:101-117]().

Sources: [private_gpt/components/embedding/embedding_component.py:16-152]()

---

## 2. OpenAILike Factory & Provider Integration

The `OpenAILikeEmbeddingFactory` creates embedding instances that conform to OpenAI's embedding API spec while communicating with arbitrary OpenAI-compatible servers (such as vLLM, Ollama, or custom gateways) [private_gpt/components/embedding/factories/openailike.py:8-42]().

```mermaid
graph TD
    A["EmbeddingModelConfig"] --> B["OpenAILikeEmbeddingFactory._create_embedding"]
    B --> C["OpenAILikeEmbedding"]
    C --> D["BaseEmbedding"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: OpenAILike Embedding Factory Code Entity Routing.*

### Configuration Fallbacks

The factory resolves its connection parameters by checking embedding-specific overrides first, falling back to standard OpenAI configuration settings [private_gpt/components/embedding/factories/openailike.py:27-34]():
- `api_base`: Evaluates `self.settings.openai.embedding_api_base` or defaults to `self.settings.openai.api_base` [private_gpt/components/embedding/factories/openailike.py:27-29]().
- `api_key`: Evaluates `self.settings.openai.embedding_api_key`, then `self.settings.openai.api_key`, or falls back to `"default"` if running against local unauthenticated endpoints [private_gpt/components/embedding/factories/openailike.py:30-34]().

Sources: [private_gpt/components/embedding/factories/openailike.py:8-42]()

---

## 3. Model Auto-Discovery & Context Window Metadata

Model auto-discovery allows PrivateGPT to dynamically query remote inference endpoints to discover available embedding models without hardcoding names in `settings.yaml` [private_gpt/components/embedding/embedding_component.py:32-47]().

### Auto-Discovery Logic

`EmbeddingComponent._discover_models()` invokes `get_embedding_models()` by passing resolved endpoint credentials and determining whether distinct API bases are used for LLMs versus embeddings [private_gpt/components/embedding/embedding_component.py:32-47]().

```yaml
embedding:
  default_model: ${PGPT_EMBEDDING_DEFAULT:}
  auto_discover_models: ${PGPT_EMBEDDING_AUTO_DISCOVER_MODELS:true}
  ingest_mode: simple
```
*Settings configuration excerpt for embedding auto-discovery.* [settings.yaml:125-129]()

Sources: [private_gpt/components/embedding/embedding_component.py:32-47](), [settings.yaml:125-129]()

### Context Window and Dimension Constraints

When embedding models are initialized, their dimensionality must align with the vector store configuration (`vectorstore.embed_dim`) [fern/docs/pages/storage/vectordb.mdx:31-40]() to prevent runtime shape mismatch errors during ingestion and search operations.

Sources: [fern/docs/pages/storage/vectordb.mdx:31-40]()

---

# Page: Tokenizers & Prompt Budgeting

# Tokenizers & Prompt Budgeting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/ingest/transformations/include_token_count_to_nodes_transform.py](private_gpt/components/ingest/transformations/include_token_count_to_nodes_transform.py)
- [private_gpt/components/llm/prompt_helper.py](private_gpt/components/llm/prompt_helper.py)
- [private_gpt/components/llm/tokenizers/tokenizer_base.py](private_gpt/components/llm/tokenizers/tokenizer_base.py)
- [tests/components/transformations/test_include_token_count_transform.py](tests/components/transformations/test_include_token_count_transform.py)

</details>



## Purpose & Scope
Section 4.3 covers the tokenization infrastructure and prompt budgeting mechanisms within PrivateGPT. This includes abstract base interfaces for tokenizers (`TokenizerBase` and `AsyncTokenizerBase`), token retrieval utilities (`get_tokenizer`), and the optimization transforms used during document ingestion to count and cache token lengths (`IncludeTokenCountIntoNodesTransform`).

---

## Tokenizer Base & Interfaces
The core tokenization contracts are defined in `private_gpt/components/llm/tokenizers/tokenizer_base.py`. These interfaces abstract underlying HuggingFace, OpenAI, or remote tokenization endpoints into a uniform Python API.

`TokenizerBase` provides abstract properties and methods for encoding, decoding, vocabulary management, and chat template application [private_gpt/components/llm/tokenizers/tokenizer_base.py:26-141]():
- Vocabulary properties: `vocab_size`, `max_token_id`, `bos_token_id`, `eos_token_id`, `all_special_tokens` [private_gpt/components/llm/tokenizers/tokenizer_base.py:32-65].
- Core transformation methods: `__call__`, `encode`, `decode`, `encode_batch`, `apply_chat_template` [private_gpt/components/llm/tokenizers/tokenizer_base.py:76-140].

`AsyncTokenizerBase` extends `TokenizerBase` to support native asynchronous operations (`acall`, `aencode`, `adecode`, `aapply_chat_template`) as well as bounded concurrent batch encoding via `aencode_batch` [private_gpt/components/llm/tokenizers/tokenizer_base.py:142-198].

### Diagram: Tokenizer Architecture & Ingestion Integration

```mermaid
graph TD
    Text[("Natural Language Text")] --> Transform[IncludeTokenCountIntoNodesTransform]
    Transform --> SyncBase[TokenizerBase]
    Transform --> AsyncBase[AsyncTokenizerBase]
    SyncBase --> Encode["encode / encode_batch"]
    AsyncBase --> AEncode["aencode / aencode_batch"]
```

Sources: [private_gpt/components/llm/tokenizers/tokenizer_base.py:26-197](), [private_gpt/components/ingest/transformations/include_token_count_to_nodes_transform.py:15-86]()

---

## Prompt Helper & Tokenizer Retrieval
The prompt helper module (`private_gpt/components/llm/prompt_helper.py`) exposes factory functions to instantiate tokenizers and prompt styles dynamically based on configuration settings and model identifiers.

`get_tokenizer` evaluates the requested `tokenizer_mode` against the `model_id`, issuing warnings if specific model families (such as Mistral) are initialized without their respective tokenizer modes [private_gpt/components/llm/prompt_helper.py:11-32]. It delegates creation to the `TokenizerRegistry` [private_gpt/components/llm/prompt_helper.py:27-31].

### Diagram: Prompt Helper & Factory Flow

```mermaid
graph TD
    Config["Configuration Settings"] --> GetTokenizer[get_tokenizer]
    GetTokenizer --> Registry[TokenizerRegistry]
    Registry --> ConcreteTokenizer[TokenizerBase Implementation]
```

Sources: [private_gpt/components/llm/prompt_helper.py:1-47]()

---

## Token Budgeting & Ingestion Transformations
During document ingestion, token counting is critical for chunking and context budgeting. PrivateGPT implements this via `IncludeTokenCountIntoNodesTransform` in `private_gpt/components/ingest/transformations/include_token_count_to_nodes_transform.py`.

Key architectural features of this component include:
- **Content Grouping**: Identical text strings (such as recurring headers or table rows) are grouped and tokenized only once using `_group_by_content` to prevent redundant computations [private_gpt/components/ingest/transformations/include_token_count_to_nodes_transform.py:52-61].
- **Batch Tokenization**: Utilizes `batch_tokenizer.encode_batch` or `aencode_batch` when available, avoiding high-latency synchronous loops over large node collections [private_gpt/components/ingest/transformations/include_token_count_to_nodes_transform.py:70-86].
- **Metadata Injection**: Stores the computed token count in node metadata (`MetadataNode.TOKEN_COUNT.value`) and appends the key to `excluded_llm_metadata_keys` and `excluded_embed_metadata_keys` [private_gpt/components/ingest/transformations/include_token_count_to_nodes_transform.py:46-49].

Sources: [private_gpt/components/ingest/transformations/include_token_count_to_nodes_transform.py:15-86]()

---

# Page: Inference Provider Guides

# Inference Provider Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fern/docs.yml](fern/docs.yml)
- [fern/docs/pages/api-reference/api-reference.mdx](fern/docs/pages/api-reference/api-reference.mdx)
- [fern/docs/pages/api-reference/sdks.mdx](fern/docs/pages/api-reference/sdks.mdx)
- [fern/docs/pages/providers/api-route.mdx](fern/docs/pages/providers/api-route.mdx)
- [fern/docs/pages/providers/cheaperinference.mdx](fern/docs/pages/providers/cheaperinference.mdx)
- [fern/docs/pages/providers/daoxe.mdx](fern/docs/pages/providers/daoxe.mdx)
- [fern/docs/pages/providers/opper.mdx](fern/docs/pages/providers/opper.mdx)
- [fern/docs/pages/providers/orcarouter.mdx](fern/docs/pages/providers/orcarouter.mdx)
- [fern/docs/pages/providers/overview.mdx](fern/docs/pages/providers/overview.mdx)

</details>



## Purpose and Scope

PrivateGPT acts as an open-source API layer that converts local and cloud-based OpenAI-compatible inference servers into Claude-compatible endpoints equipped with RAG, tool calling, and document processing capabilities [README.md:18-32](). PrivateGPT does not host or execute model weights itself; instead, it delegates LLM inference and embedding computations to external backends via `OPENAI_API_BASE` and `OPENAI_EMBEDDING_API_BASE` [README.md:31](). 

This guide details how to configure, connect, and optimize various local inference servers (Ollama, vLLM, llama.cpp, LM Studio) and cloud gateways (Opper, OrcaRouter, DaoXE, Cheaper Inference, API Route), alongside split embedding server architectures [fern/docs/pages/providers/overview.mdx:1-53]().

---

## 1. Protocol Fundamentals & OpenAI Compatibility

PrivateGPT communicates with any backend server that implements the standard OpenAI REST protocol, specifically targeting `GET /v1/models` for model discovery, `POST /v1/chat/completions` for text generation, and `POST /v1/embeddings` for vector embeddings [fern/docs/pages/providers/overview.mdx:6]().

### Connection Routing Architecture

```mermaid
graph TD
  subImage1["Client Request"]
  subImage1 -->|"POST /v1/messages"| A["PrivateGPT API Layer"]
  A -->|"LLM Calls"| B["OPENAI_API_BASE"]
  A -->|"Embedding Calls"| C["OPENAI_EMBEDDING_API_BASE"]
  B -->|"Chat Completions"| D["Inference Server Ollama/vLLM/Gateway"]
  C -->|"Embeddings"| E["Embedding Server"]
```

*Sources: [README.md:23-32](), [fern/docs/pages/providers/overview.mdx:1-12]() *

---

## 2. Local Inference Servers

Local backends allow fully offline, private execution of open-weight models. PrivateGPT supports several popular local runtimes:

### Feature Matrix across Local Providers

| Capability | Ollama | LM Studio | LlamaCPP Server | vLLM |
|---|:---:|:---:|:---:|:---:|
| Model discovery (`/v1/models`) | ✅ | ✅ | ✅ | ✅ |
| Tokenizer endpoint (`/tokenize`) | ❌ | ✅ | ✅ | ✅ |
| Embeddings endpoint | ✅ | ✅ | ✅ | ✅ |
| Tool / function calling | ✅ † | ✅ † | ✅ † | ✅ † |
| Structured output (JSON schema) | ❌ | ❌ | ❌ | ✅ |
| Streaming | ✅ | ✅ | ✅ | ✅ |
| Vision / image input | ✅ † | ✅ † | ✅ † | ✅ † |

*(† Model-dependent: requires both server protocol support and model capability)* [fern/docs/pages/providers/overview.mdx:57-70]()

### Handling Missing Tokenizer Endpoints
When a provider (such as Ollama) does not expose a `/tokenize` endpoint, PrivateGPT falls back to a character-based heuristic estimator where approximately 4 characters equal 1 token [fern/docs/pages/providers/overview.mdx:72-75](). To prevent context-window overflow on strict models, configure `context_window` explicitly in your model profile [fern/docs/pages/providers/overview.mdx:76-80]().

*Sources: [fern/docs/pages/providers/overview.mdx:16-85]() *

---

## 3. Cloud Gateways & Multi-Provider Routers

PrivateGPT integrates with cloud routing gateways to provide access to hundreds of proprietary and open-weights models through a single OpenAI-compatible credential [fern/docs/pages/providers/overview.mdx:35-53]().

### Gateway Integration Overview

```mermaid
graph TD
  A["PrivateGPT API"] -->|"OPENAI_API_BASE"| B["Cloud Gateway Endpoint"]
  B --> C["OrcaRouter OpenAI/Anthropic/Google"]
  B --> D["Opper EU-hosted 700+ models"]
  B --> E["DaoXE Multi-model Gateway"]
  B --> F["Cheaper Inference Cost-optimized Router"]
```

*Sources: [fern/docs/pages/providers/overview.mdx:35-53](), [fern/docs/pages/providers/orcarouter.mdx:1-10](), [fern/docs/pages/providers/opper.mdx:1-10]() *

### Provider Configuration Summary

- **OrcaRouter**: Configured via `OPENAI_API_BASE=https://api.orcarouter.ai/v1`. Supports model namespacing (`openai/gpt-5.5`, `anthropic/claude-sonnet-5`) and metadata discovery [fern/docs/pages/providers/orcarouter.mdx:6-28]().
- **Opper**: Configured via `OPENAI_API_BASE=https://api.opper.ai/v3/compat`. Serves both chat and embeddings from a single key without a separate server [fern/docs/pages/providers/opper.mdx:6-19]().
- **DaoXE**: Configured via `OPENAI_API_BASE=https://daoxe.com/v1`. Accesses GPT, Claude, Grok, and GLM families with model-dependent tool execution [fern/docs/pages/providers/daoxe.mdx:6-19]().
- **Cheaper Inference & API Route**: OpenAI-compatible chat completion gateways. Because they frequently lack built-in embedding routes, they are typically paired with a local split embedding server (e.g., Ollama) [fern/docs/pages/providers/cheaperinference.mdx:15-20](), [fern/docs/pages/api-route.mdx:32-40]().

*Sources: [fern/docs/pages/providers/opper.mdx:1-76](), [fern/docs/pages/providers/orcarouter.mdx:1-129](), [fern/docs/pages/providers/daoxe.mdx:1-129](), [fern/docs/pages/providers/cheaperinference.mdx:1-78](), [fern/docs/pages/api-route.mdx:1-91]() *

---

## 4. Split Embedding Servers & Auto-Discovery

PrivateGPT supports split server configurations where LLM requests target a remote cloud gateway or high-throughput GPU cluster, while vector embeddings are processed locally or on a dedicated hardware node via `OPENAI_EMBEDDING_API_BASE` [README.md:93-96](), [fern/docs/pages/providers/api-route.mdx:46-51]().

### Embedding Auto-Discovery Mechanics
Embedding models are auto-discovered from `/v1/models` when `embedding.auto_discover_models` is active [fern/docs/pages/providers/overview.mdx:99-103](). Alternatively, embedding specifications can be explicitly declared within profile configurations (`settings-model.yaml`) [fern/docs/pages/providers/overview.mdx:105-116]().

```yaml
embedding:
  default_model: mxbai-embed-large

models:
  - name: mxbai-embed-large
    type: embedding
    mode: openai
    context_window: 512
```

*Sources: [fern/docs/pages/providers/overview.mdx:99-116]() *

---

# Page: Ingestion & Retrieval (RAG)

# Ingestion & Retrieval (RAG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/ingest/ingest_component.py](private_gpt/components/ingest/ingest_component.py)
- [private_gpt/components/ingest/transformations/vision_docs_transformations.py](private_gpt/components/ingest/transformations/vision_docs_transformations.py)
- [private_gpt/components/node_store/node_store_component.py](private_gpt/components/node_store/node_store_component.py)
- [private_gpt/server/chat/chat_service.py](private_gpt/server/chat/chat_service.py)
- [private_gpt/server/embeddings/embeddings_router.py](private_gpt/server/embeddings/embeddings_router.py)
- [private_gpt/server/health/health_router.py](private_gpt/server/health/health_router.py)
- [private_gpt/server/ingest/ingest_router.py](private_gpt/server/ingest/ingest_router.py)
- [private_gpt/server/ingest/ingest_service.py](private_gpt/server/ingest/ingest_service.py)
- [tests/server/ingest/test_ingest_routes.py](tests/server/ingest/test_ingest_routes.py)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of the Retrieval-Augmented Generation (RAG) subsystem within PrivateGPT. This subsystem handles ingestion requests from the HTTP API [private_gpt/server/ingest/ingest_router.py:32-37], converts raw files or URIs into structured text nodes via parsing pipelines [private_gpt/components/ingest/ingest_component.py:46-61], indexes them in vector and node stores [private_gpt/components/node_store/node_store_component.py:80-88], and retrieves relevant context during chat execution [private_gpt/server/chat/chat_service.py:147-182].

For granular technical details, refer to the child pages:
- [Ingestion Pipeline & Scheduler](#5.1)
- [Readers & Document Parsing](#5.2)
- [Vector Store, Node Store & Artifact Index](#5.3)
- [Retrieval, Postprocessing & Citations](#5.4)

---

## 5.1 Ingestion Pipeline & Scheduler

The ingestion pipeline accepts various artifact types—such as base64-encoded files, remote URIs, and raw text—via the artifacts router [private_gpt/server/ingest/ingest_router.py:32-37,85-122]. The `IngestService` acts as the primary service coordinator, managing temporary files, invoking artifact initialization, and triggering vector population [private_gpt/server/ingest/ingest_service.py:30-96]. 

The underlying `IngestComponent` orchestrates hash-based deduplication, node retrieval from the node store, and transformation execution [private_gpt/components/ingest/ingest_component.py:46-90]. Depending on configuration, ingestion tasks can be executed synchronously or offloaded to background workers using configurable scheduling modes.

For details, see [Ingestion Pipeline & Scheduler](#5.1).

Sources:
- `private_gpt/server/ingest/ingest_service.py:30-96`
- `private_gpt/server/ingest/ingest_router.py:32-122`
- `private_gpt/components/ingest/ingest_component.py:46-90`

---

## 5.2 Readers & Document Parsing

PrivateGPT utilizes a flexible parsing subsystem to handle diverse document formats including text, HTML, email, delimited files, and hybrid PDFs. Document readers extract structural blocks, which are subsequently routed through transformation pipelines. 

Advanced processing capabilities include Docling-backed parsing, markdown transforms, and vision-based document extraction via `ExtractDocumentContentFromImage` [private_gpt/components/ingest/transformations/vision_docs_transformations.py:29-37], which leverages multimodal LLMs to transcribe page images when visual context is required [private_gpt/components/ingest/transformations/vision_docs_transformations.py:130-172].

For details, see [Readers & Document Parsing](#5.2).

Sources:
- `private_gpt/components/ingest/transformations/vision_docs_transformations.py:29-172`

---

## 5.3 Vector Store, Node Store & Artifact Index

Storage of ingested data is decoupled into vector stores for similarity search and node stores for rich metadata and structural graph traversal. The `NodeStoreComponent` manages index stores supporting multiple backend providers such as local simple stores and PostgreSQL-backed kv stores (`_postgres_index_store`) [private_gpt/components/node_store/node_store_component.py:41-68,80-88].

The `VectorArtifactIndex` coordinates the lifecycle of collections and artifacts, tying together embedding models, vector databases, and node persistence layers to ensure consistent indexing operations [private_gpt/server/ingest/ingest_service.py:49-64].

For details, see [Vector Store, Node Store & Artifact Index](#5.3).

Sources:
- `private_gpt/components/node_store/node_store_component.py:41-88`
- `private_gpt/server/ingest/ingest_service.py:49-64`

---

## 5.4 Retrieval, Postprocessing & Citations

Retrieval bridges the gap between user queries and stored vector representations. Semantic search primitives query the vector store to fetch candidate nodes, which are then passed through postprocessors to refine context window relevance. 

Synthesisers like tree-summarize aggregate retrieved context before generation. Finally, citation extraction logic parses output blocks to link responses back to original source metadata and document references [private_gpt/server/chat/chat_service.py:82-113].

For details, see [Retrieval, Postprocessing & Citations](#5.4).

Sources:
- `private_gpt/server/chat/chat_service.py:82-113`

---

## RAG Architecture & Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Ingest["User_Ingests_Document"]
        NL_Query["User_Submits_Chat_Query"]
    end

    subgraph "Code_Entity_Space"
        Router["IngestRouter /v1/artifacts/ingest\nprivate_gpt/server/ingest/ingest_router.py"]
        Service["IngestService\nprivate_gpt/server/ingest/ingest_service.py"]
        Component["IngestComponent\nprivate_gpt/components/ingest/ingest_component.py"]
        Vision["ExtractDocumentContentFromImage\nprivate_gpt/components/ingest/transformations/vision_docs_transformations.py"]
        NodeStore["NodeStoreComponent\nprivate_gpt/components/node_store/node_store_component.py"]
        ChatSvc["ChatService\nprivate_gpt/server/chat/chat_service.py"]
    end

    NL_Ingest --> Router
    Router --> Service
    Service --> Component
    Component --> Vision
    Component --> NodeStore
    NL_Query --> ChatSvc
    ChatSvc --> NodeStore
```

Sources:
- `private_gpt/server/ingest/ingest_router.py:32-122`
- `private_gpt/server/ingest/ingest_service.py:30-96`
- `private_gpt/components/ingest/ingest_component.py:46-90`
- `private_gpt/components/ingest/transformations/vision_docs_transformations.py:29-37`
- `private_gpt/components/node_store/node_store_component.py:80-88`
- `private_gpt/server/chat/chat_service.py:82-113`

---

# Page: Ingestion Pipeline & Scheduler

# Ingestion Pipeline & Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [private_gpt/celery/base.py](private_gpt/celery/base.py)
- [private_gpt/celery/tasks/ingestion/extraction_tasks.py](private_gpt/celery/tasks/ingestion/extraction_tasks.py)
- [private_gpt/components/ingest/__init__.py](private_gpt/components/ingest/__init__.py)
- [private_gpt/components/ingest/ingest_helper.py](private_gpt/components/ingest/ingest_helper.py)
- [private_gpt/components/ingestion/ingestion_scheduler.py](private_gpt/components/ingestion/ingestion_scheduler.py)
- [private_gpt/server/ingest/convert_router.py](private_gpt/server/ingest/convert_router.py)
- [private_gpt/server/ingest/convert_service.py](private_gpt/server/ingest/convert_service.py)
- [private_gpt/server/ingest/model.py](private_gpt/server/ingest/model.py)
- [scripts/ingest_folder.py](scripts/ingest_folder.py)
- [scripts/set_version.py](scripts/set_version.py)
- [tests/events/interceptors/test_ping_event_interceptor.py](tests/events/interceptors/test_ping_event_interceptor.py)
- [tests/server/ingest/test_ingestion_async.py](tests/server/ingest/test_ingestion_async.py)

</details>



## Purpose and Scope

This document details the ingestion pipeline and scheduling architecture in PrivateGPT. It covers the normalized ingestion scheduler (`BaseIngestionScheduler` and its `LocalIngestionScheduler` implementation), execution modes (simple, batch, parallel), Celery-backed extraction and parsing tasks, the `ConvertService` abstraction for raw bytes conversion, local folder ingestion scripts (`LocalIngestWorker`), and structural validation utilities (`IngestionHelper`).

---

## 1. Ingestion Scheduler & Execution Modes

The ingestion subsystem abstracts document parsing, vectorization, and storage behind the `BaseIngestionScheduler` abstract base class [private_gpt/components/ingestion/ingestion_scheduler.py:42-56](). Every operation supports both synchronous execution (running to completion in-process) and asynchronous dispatch (fire-and-forget returning a Celery task ID).

```mermaid
classDiagram
    class BaseIngestionScheduler {
        <<abstract>>
        +bool is_async
        +parse(IngestBody ingest_body) list[BaseNode]
        +parse_async(IngestAsyncBody ingest_body) str
        +store(list[BaseNode] nodes, IngestBody ingest_body) IngestResponse
        +store_async(IngestAsyncBody ingest_body) str
        +ingest(IngestBody ingest_body) IngestResponse
        +ingest_async(IngestAsyncBody ingest_body) str
        +delete(str collection, str artifact) void
        +delete_async(DeleteIngestedDocumentAsyncBody delete_body) str
        +bytes_to_text(bytes raw, str ext, bool execute_transformations) str
    }
    class LocalIngestionScheduler {
        +parse(IngestBody ingest_body) list[BaseNode]
        +store(list[BaseNode] nodes, IngestBody ingest_body) IngestResponse
        +ingest(IngestBody ingest_body) IngestResponse
    }
    BaseIngestionScheduler <|-- LocalIngestionScheduler : implements
```
*Figure 1: Scheduler hierarchy bridging interface contracts to local execution.*

Sources: `private_gpt/components/ingestion/ingestion_scheduler.py:42-184`

---

## 2. Extraction & Background Ingestion Tasks

Asynchronous ingestion leverages Celery tasks located in `private_gpt/celery/tasks/ingestion/extraction_tasks.py`. The primary extraction primitive is `parse_task`, which executes the first half of the two-step ingestion pipeline [private_gpt/celery/tasks/ingestion/extraction_tasks.py:59-78]().

```mermaid
sequenceDiagram
    participant API as IngestRouter
    participant Celery as celery_app
    participant Parse as parse_task
    participant Store as store_vectors_task
    participant Svc as IngestService

    API->>Celery: dispatch parse_task(body)
    Celery->>Parse: execute parse_task(body)
    Parse->>Svc: load_and_validate_file()
    Parse->>Svc: parse_file_into_nodes()
    Note over Parse: Attaches parsed nodes to body
    Parse->>Celery: dispatch store_vectors_task(store_body)
    Celery->>Store: execute vector storage
```
*Figure 2: Sequence flow of asynchronous extraction and vector storage tasks.*

### Temporal File Cleanup

Extraction workflows wrap tasks with `cleanup_temporal_files` to ensure intermediate binary files stored in object stores or temporary directories are safely purged, unless an auto-retry exception (such as `IndexNotReadyException`) triggers a re-execution [private_gpt/celery/tasks/ingestion/extraction_tasks.py:33-49]().

Sources: `private_gpt/celery/tasks/ingestion/extraction_tasks.py:33-120`

---

## 3. Convert Service & Document Preprocessing

The `ConvertService` class coordinates document conversions for chat contexts and light previews, translating raw byte streams or texts into structured markdown or object trees via `ParseComponent` [private_gpt/server/ingest/convert_service.py:21-43]().

```mermaid
graph TD
    sub5["ConvertService"]
    sub5 --> bytes_to_text["bytes_to_text(bytes raw, str ext)"]
    bytes_to_text --> temporary_file["temporary_file(data_path_fn)"]
    temporary_file --> convert_file["convert_file(Path file_data)"]
    convert_file --> parse_component["ParseComponent.load_and_validate_file"]
    parse_component --> file_to_nodes["ParseComponent.file_to_nodes"]
```
*Figure 3: ConvertService execution path for raw byte parsing.*

Sources: `private_gpt/server/ingest/convert_service.py:21-97`, `private_gpt/server/ingest/convert_router.py:17-88`

---

## 4. Local Folder Ingestion Script & Watcher

The `scripts/ingest_folder.py` script exposes `LocalIngestWorker`, enabling recursive discovery and bulk ingestion of local directories with optional file system watching via `IngestWatcher` [scripts/ingest_folder.py:18-97]().

- **Folder Validation**: Enforces `data.local_ingestion.enabled` settings and validates paths against `allow_ingest_from` rules [scripts/ingest_folder.py:30-44]().
- **Recursive Scanning**: Iterates through subdirectories while filtering ignored file patterns [scripts/ingest_folder.py:45-57]().
- **Bulk Ingestion**: Invokes `IngestService.bulk_ingest` for batch processing [scripts/ingest_folder.py:63-71]().

Sources: `scripts/ingest_folder.py:18-155`

---

## 5. Validation & Helper Mechanics

File integrity and schema requirements are validated through `IngestionHelper` [private_gpt/components/ingest/ingest_helper.py:19-23](). Key validations include:
- Rejecting compressed archives (`.zip`) explicitly to prevent raw binary decoding errors [private_gpt/components/ingest/ingest_helper.py:14-39]().
- Validating file size boundaries and page limit configurations [private_gpt/components/ingest/ingest_helper.py:31-76]().
- Detecting MIME type mismatches between guest declarations and actual file content [private_gpt/components/ingest/ingest_helper.py:44-58]().
- Stripping sensitive or internal metadata from `BaseNode` objects before vector storage or LLM context injection [private_gpt/components/ingest/ingest_helper.py:97-113]().

Sources: `private_gpt/components/ingest/ingest_helper.py:19-114`

---

# Page: Readers & Document Parsing

# Readers & Document Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/docs/pages/configuration/settings.mdx](fern/docs/pages/configuration/settings.mdx)
- [private_gpt/components/chat/processors/chat_history/multimodality/media_uploader.py](private_gpt/components/chat/processors/chat_history/multimodality/media_uploader.py)
- [private_gpt/components/environment/naming.py](private_gpt/components/environment/naming.py)
- [private_gpt/components/ingest/page_quality.py](private_gpt/components/ingest/page_quality.py)
- [private_gpt/components/ingest/pdf_page_split.py](private_gpt/components/ingest/pdf_page_split.py)
- [private_gpt/components/ingest/processors/df_preprocessor.py](private_gpt/components/ingest/processors/df_preprocessor.py)
- [private_gpt/components/ingest/transformations/markdown_to_tree_transform.py](private_gpt/components/ingest/transformations/markdown_to_tree_transform.py)
- [private_gpt/components/ingest/utils.py](private_gpt/components/ingest/utils.py)
- [private_gpt/components/markdown/markdown_helper.py](private_gpt/components/markdown/markdown_helper.py)
- [private_gpt/components/prompts/templates/multimodality/images/document_image_extract.j2](private_gpt/components/prompts/templates/multimodality/images/document_image_extract.j2)
- [private_gpt/components/readers/base_reader.py](private_gpt/components/readers/base_reader.py)
- [private_gpt/components/readers/docling/docling_api_reader.py](private_gpt/components/readers/docling/docling_api_reader.py)
- [private_gpt/components/readers/factories/factory.py](private_gpt/components/readers/factories/factory.py)
- [private_gpt/components/readers/factories/hybrid_pdf.py](private_gpt/components/readers/factories/hybrid_pdf.py)
- [private_gpt/components/readers/factories/pdf_inspector.py](private_gpt/components/readers/factories/pdf_inspector.py)
- [private_gpt/components/readers/factories/vision.py](private_gpt/components/readers/factories/vision.py)
- [private_gpt/components/readers/registry.py](private_gpt/components/readers/registry.py)
- [private_gpt/components/readers/text/delimiter_reader.py](private_gpt/components/readers/text/delimiter_reader.py)
- [private_gpt/components/readers/text/email_reader.py](private_gpt/components/readers/text/email_reader.py)
- [private_gpt/components/readers/text/html_reader.py](private_gpt/components/readers/text/html_reader.py)
- [private_gpt/components/readers/text/text_reader.py](private_gpt/components/readers/text/text_reader.py)
- [private_gpt/components/readers/vision/__init__.py](private_gpt/components/readers/vision/__init__.py)
- [private_gpt/components/readers/vision/vision_reader.py](private_gpt/components/readers/vision/vision_reader.py)
- [private_gpt/components/readers/vision/vision_transforms.py](private_gpt/components/readers/vision/vision_transforms.py)
- [tests/components/readers/test_email_reader.py](tests/components/readers/test_email_reader.py)
- [tests/components/readers/test_html_reader.py](tests/components/readers/test_html_reader.py)
- [tests/components/readers/test_text_reader.py](tests/components/readers/test_text_reader.py)

</details>



This page documents PrivateGPT's document parsing architecture, covering the reader registry, factory instantiation pattern, core text-based readers (plain text, HTML, email, and delimited tabular data), and advanced document parsers such as the Docling API reader, Vision reader, Hybrid PDF parser, and their associated transformation pipelines.

---

## 1. Reader Registry & Factory Architecture

PrivateGPT decouples file type routing from parser implementation using two primary components: `ReaderRegistry` and `ReaderFactoryRegistry`. 

The `ReaderRegistry` (`[private_gpt/components/readers/registry.py]()`) maintains a mapping of file extensions (such as `.pdf`, `.html`, `.csv`, `.eml`) to an ordered list of preferred reader identifiers. For instance, binary formats like `.pdf` prioritize `pdf-inspector-hybrid`, `markitdown`, `docling`, and `vision` in sequence [private_gpt/components/readers/registry.py:3-25](). Custom extensions can be registered dynamically using `register_extension_readers` [private_gpt/components/readers/registry.py:28-32]().

The `ReaderFactoryRegistry` (`[private_gpt/components/readers/factories/factory.py]()`) acts as a singleton container that initializes and exposes reader factories [private_gpt/components/readers/factories/factory.py:35-51](). It maps string names (e.g., `"docling"`, `"text"`, `"vision"`) to their respective `ReaderFactory` implementations, allowing dynamic retrieval via `get_factory` [private_gpt/components/readers/factories/factory.py:59-67]().

```mermaid
graph TD
    A["Extension Routing request"] --> B["ReaderRegistry._DEFAULT_EXTENSION_READERS"]
    B --> C["ReaderRegistry.get_reader_names(extension)"]
    C --> D["ReaderFactoryRegistry.get_factory(name)"]
    D --> E["ReaderFactory.get_reader()"]
    E --> F["IngestionReader Implementation"]

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
```
*Sources: `private_gpt/components/readers/registry.py:3-93` [private_gpt/components/readers/registry.py:3-92](), `private_gpt/components/readers/factories/factory.py:35-67` [private_gpt/components/readers/factories/factory.py:35-67]()*

---

## 2. Text-Based Readers & Transformations

Text-like formats (`.txt`, `.md`, `.html`, `.csv`, `.tsv`, `.eml`) are parsed through specialized subclasses inheriting from `TextReader` (`[private_gpt/components/readers/text/text_reader.py]()`).

### TextReader & Encoding Fallbacks
`TextReader` verifies that input files are non-binary [private_gpt/components/readers/text/text_reader.py:73-79]() and iterates through a sequence of robust encodings (`utf-8`, `cp1252`, `ascii`, `latin-1`, `ISO-8859-1`, `windows-1252`) to prevent decoding errors [private_gpt/components/readers/text/text_reader.py:46-53, 91-110](). Once loaded into a LlamaIndex `Document`, content undergoes a transformation pipeline (`_tranformations`) consisting of `MarkdownNormalizerTransform`, `MarkdownTreeNodeParser`, and `SentenceTreeNodeParser` [private_gpt/components/readers/text/text_reader.py:166-185]().

### HtmlReader
`HtmlReader` (`[private_gpt/components/readers/text/html_reader.py]`) sanitizes raw HTML using `BeautifulSoup` [private_gpt/components/readers/text/html_reader.py:11-13](). It decomposes boilerplate elements (`script`, `style`, `meta`, `link`, `title`, `head`) as well as hidden XBRL facts and `display:none` blocks [private_gpt/components/readers/text/html_reader.py:16-32](). Namespaced tags (such as XBRL `ix:` tags or Microsoft Word `st1:` tags) are unwrapped to retain inner text [private_gpt/components/readers/text/html_reader.py:34-39](), after which `markdownify` converts the cleaned HTML into structured Markdown [private_gpt/components/readers/text/html_reader.py:47-53]().

### EmailTextReader
`EmailTextReader` (`[private_gpt/components/readers/text/email_reader.py]`) parses `.eml` files using Python's standard `email` package (`BytesParser`) [private_gpt/components/readers/text/email_reader.py:7, 167-168](). It structures message headers, bodies (handling multi-part alternatives and HTML/text conversions), and optional attachments into an `EmailContent` Pydantic model [private_gpt/components/readers/text/email_reader.py:40-123](), which is then rendered into an LLM-friendly markdown format [private_gpt/components/readers/text/email_reader.py:53-123]().

### DelimiterTextReader
`DelimiterTextReader` (`[private_gpt/components/readers/text/delimiter_reader.py]`) handles delimited tabular files like CSV and TSV [private_gpt/components/readers/text/delimiter_reader.py:16](). It samples the file to detect delimiters using `csv.Sniffer` [private_gpt/components/readers/text/delimiter_reader.py:22-43]() and streams chunks via `pandas.read_csv` [private_gpt/components/readers/text/delimiter_reader.py:65-75](). Each row is formatted into Markdown table syntax before yielding a unified `Document` [private_gpt/components/readers/text/delimiter_reader.py:58-94]().

```mermaid
graph TD
    A["Raw File Input"] --> B["TextReader.lazy_document_load"]
    B --> C{"File Type"}
    C -->|HTML| D["HtmlReader._clean_up_html & _convert_html_to_markdown"]
    C -->|Email .eml| E["EmailTextReader._process_email"]
    C -->|CSV/TSV| F["DelimiterTextReader._detect_delimiter_and_header"]
    C -->|Plain Text| G["TextReader._process_content"]
    D --> H["MarkdownNormalizerTransform"]
    E --> H
    F --> H
    G --> H
    H --> I["MarkdownTreeNodeParser"]
    I --> J["SentenceTreeNodeParser"]
    J --> K["Yielded LlamaIndex BaseNode Stream"]

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
    style G fill:#none,stroke:#000,stroke-width:1px
    style H fill:#none,stroke:#000,stroke-width:1px
    style I fill:#none,stroke:#000,stroke-width:1px
    style J fill:#none,stroke:#000,stroke-width:1px
    style K fill:#none,stroke:#000,stroke-width:1px
```
*Sources: `private_gpt/components/readers/text/text_reader.py:56-185` [private_gpt/components/readers/text/text_reader.py:56-185](), `private_gpt/components/readers/text/html_reader.py:10-59` [private_gpt/components/readers/text/html_reader.py:10-58](), `private_gpt/components/readers/text/email_reader.py:138-183` [private_gpt/components/readers/text/email_reader.py:138-183](), `private_gpt/components/readers/text/delimiter_reader.py:16-98` [private_gpt/components/readers/text/delimiter_reader.py:16-97]()*

---

## 3. Advanced Document Parsers (Docling, Vision & Hybrid PDF)

Complex binary documents (PDFs, DOCX, XLSX) rely on advanced parsing backends.

### DoclingApiReader
`DoclingApiReader` (`[private_gpt/components/readers/docling/docling_api_reader.py]`) interacts with Docling API clients to convert documents into Markdown or JSON formats [private_gpt/components/readers/docling/docling_api_reader.py:57-65](). It verifies extraction success by inspecting unmapped glyph ratios (`_glyph_unknown_ratio`) against configured failure thresholds [private_gpt/components/readers/docling/docling_api_reader.py:51-55, 182-186]() and splits pages using placeholders [private_gpt/components/readers/docling/docling_api_reader.py:124-146]().

### VisionReader & Vision Transforms
`VisionReader` (`[private_gpt/components/readers/vision/vision_reader.py]`) rasterizes PDF pages into high-resolution JPEG images using Ghostscript (`gs`) [private_gpt/components/readers/vision/vision_reader.py:70-118](). Each page image is base64-encoded and stored inside LlamaIndex `Document` metadata under `"slide_image"` [private_gpt/components/readers/vision/vision_reader.py:120-141](). 

The resulting documents are processed by `vision_docs_transformations` (`[private_gpt/components/readers/vision/vision_transforms.py]`), which invokes `ExtractDocumentContentFromImage` to extract layout and text via a multimodal LLM before building hierarchical tree nodes [private_gpt/components/readers/vision/vision_transforms.py:44-89]().

```mermaid
graph TD
    A["PDF / Binary File"] --> B["ReaderRegistry (.pdf lookup)"]
    B --> C["HybridPdfReaderFactory / DoclingReaderFactory / VisionReaderFactory"]
    C --> D{"Selected Parser Backend"}
    D -->|Docling API| E["DoclingApiReader.lazy_load_data"]
    D -->|Vision Pipeline| F["VisionReader._render_pdf_to_images"]
    D -->|Hybrid Inspector| G["HybridPdfReaderFactory Parser"]
    E --> H["Extraction Validation & Glyph Check"]
    F --> I["Vision Base64 Metadata Injection"]
    I --> J["vision_docs_transformations & ExtractDocumentContentFromImage"]
    H --> K["Downstream Vector Indexing"]
    J --> K

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
    style G fill:#none,stroke:#000,stroke-width:1px
    style H fill:#none,stroke:#000,stroke-width:1px
    style I fill:#none,stroke:#000,stroke-width:1px
    style J fill:#none,stroke:#000,stroke-width:1px
    style K fill:#none,stroke:#000,stroke-width:1px
```
*Sources: `private_gpt/components/readers/docling/docling_api_reader.py:57-192` [private_gpt/components/readers/docling/docling_api_reader.py:57-192](), `private_gpt/components/readers/vision/vision_reader.py:61-186` [private_gpt/components/readers/vision/vision_reader.py:61-186](), `private_gpt/components/readers/vision/vision_transforms.py:44-90` [private_gpt/components/readers/vision/vision_transforms.py:44-89](), `private_gpt/components/readers/factories/factory.py:35-51` [private_gpt/components/readers/factories/factory.py:35-51]()*

---

# Page: Vector Store, Node Store & Artifact Index

# Vector Store, Node Store & Artifact Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/node_store/node_store_component.py](private_gpt/components/node_store/node_store_component.py)
- [private_gpt/components/vector_store/qdrant_client_builder.py](private_gpt/components/vector_store/qdrant_client_builder.py)
- [private_gpt/components/vector_store/vector_store_component.py](private_gpt/components/vector_store/vector_store_component.py)
- [private_gpt/server/embeddings/embeddings_router.py](private_gpt/server/embeddings/embeddings_router.py)
- [private_gpt/server/health/health_router.py](private_gpt/server/health/health_router.py)
- [private_gpt/server/ingest/ingest_router.py](private_gpt/server/ingest/ingest_router.py)
- [private_gpt/server/ingest/ingest_service.py](private_gpt/server/ingest/ingest_service.py)
- [tests/components/vector_store/test_qdrant_client_builder.py](tests/components/vector_store/test_qdrant_client_builder.py)
- [tests/fixtures/auto_close_qdrant.py](tests/fixtures/auto_close_qdrant.py)
- [tests/server/ingest/test_ingest_routes.py](tests/server/ingest/test_ingest_routes.py)
- [tests/server/ingest/test_ingest_service.py](tests/server/ingest/test_ingest_service.py)

</details>



## Purpose and Scope
This page details the implementation of storage and indexing layers in privateGPT, covering the Qdrant vector database client builder and concurrency mechanisms, logical multitenancy, document node stores (`SimpleIndexStore` and `PostgresIndexStore`), and the `VectorArtifactIndex` lifecycle managed via `IngestService`.

---

## 1. Qdrant Client Builder & Concurrency Management

The vector storage backbone relies on Qdrant. The `QdrantClientBuilder` class handles the instantiation of both synchronous (`QdrantClient`) and asynchronous (`AsyncQdrantClient`) clients, accommodating local file paths, in-memory configurations, or remote instances [private_gpt/components/vector_store/qdrant_client_builder.py:63-100]().

When running with an embedded local path (`QdrantLocal`), multiple threads (such as parallel batch uploads and background index scrolling) can interleave writes, causing race conditions in Qdrant's un-locked internal Python structures. To mitigate this, `QdrantClientBuilder.serialize_local_access()` wraps all public methods of the `QdrantLocal` instance inside a re-entrant threading lock (`threading.RLock`) [private_gpt/components/vector_store/qdrant_client_builder.py:103-131]().

```mermaid
graph TD
    A["Settings (yaml/env)"] --> B["QdrantClientBuilder.build_clients"]
    B --> C{"Is Local Path Configured?"}
    C -->|Yes| D["Initialize QdrantClient"]
    D --> E["QdrantClientBuilder.serialize_local_access"]
    E --> F["Wrap Local Methods with threading.RLock"]
    F --> G["Initialize AsyncQdrantClient"]
    C -->|No| H["Initialize Remote Sync/Async Clients"]
    G --> I["QdrantClients Container"]
    H --> I
```

*Sources: [private_gpt/components/vector_store/qdrant_client_builder.py:22-140](), [tests/components/vector_store/test_qdrant_client_builder.py:41-117]()*

---

## 2. Logical Multitenancy & Collection Management

`VectorStoreComponent` acts as the primary interface between PrivateGPT components and the underlying vector database. It resolves the vector store factory based on configuration, defaults the collection name, and builds metadata filters for logical multitenancy [private_gpt/components/vector_store/vector_store_component.py:27-78]().

When logical multitenancy is enabled (`vectorstore.multitenancy == "logical"`), `VectorStoreComponent.get_filters()` automatically injects a metadata filter matching the current `collection` name alongside any user-supplied artifact or field filters using an `AND` condition [private_gpt/components/vector_store/vector_store_component.py:83-112]().

```mermaid
graph TD
    A["VectorStoreComponent.get_filters"] --> B{"Logical Multitenancy Enabled?"}
    B -->|Yes| C["Create Collection MetadataFilter"]
    B -->|No| D["Extract Artifact & Filter Dicts"]
    C --> E["Compose Composite MetadataFilters (AND/OR)"]
    D --> E
    E --> F["VectorIndexRetriever / Query Engine"]
```

*Sources: [private_gpt/components/vector_store/vector_store_component.py:27-143]()*

---

## 3. Node & Index Stores (Simple & Postgres)

The node store component manages document nodes and index metadata using LlamaIndex storage abstractions via `NodeStoreComponent` [private_gpt/components/node_store/node_store_component.py:80-98]().

Two primary backends are supported:
1. **Simple Index Store (`_simple_index_store`)**: Persists node structures locally to disk using `SimpleIndexStore.from_persist_dir()` [private_gpt/components/node_store/node_store_component.py:30-39]().
2. **Postgres Index Store (`_postgres_index_store`)**: Leverages `PostgresIndexStore` combined with `PatchedPostgresKVStore` backed by a shared PostgreSQL client (`LazyPostgresFactory`) [private_gpt/components/node_store/node_store_component.py:41-68]().

`NodeStoreComponent` exposes methods to query nodes, enforce node limits, and retrieve sorted node lists [private_gpt/components/node_store/node_store_component.py:103-164]().

```mermaid
graph TD
    A["NodeStoreComponent.index_store"] --> B{"Configured Provider"}
    B -->|simple| C["_simple_index_store"]
    B -->|postgres| D["_postgres_index_store"]
    C --> E["SimpleIndexStore (Local Disk)"]
    D --> F["LazyPostgresFactory & PatchedPostgresKVStore"]
    F --> G["PostgresIndexStore"]
```

*Sources: [private_gpt/components/node_store/node_store_component.py:1-195]()*

---

## 4. VectorArtifactIndex Lifecycle & Ingestion Integration

The lifecycle of vector artifacts is orchestrated by `IngestService`, which bridges API routers and low-level parsing/vectorization components [private_gpt/server/ingest/ingest_service.py:30-48]().

`IngestService` constructs `VectorArtifactIndex` instances via `_make_vector_artifact_index()` [private_gpt/server/ingest/ingest_service.py:49-60](). The population workflow verifies index initialization status before dispatching raw files or text chunks into the vector store and node stores [private_gpt/server/ingest/ingest_service.py:62-96]().

```mermaid
graph TD
    A["IngestRouter / API Request"] --> B["IngestService.populate_vector_index"]
    B --> C["IngestService._make_vector_artifact_index"]
    C --> D["VectorArtifactIndex.status"]
    D --> E{"Is Initialized?"}
    E -->|No| F["Raise ValueError"]
    E -->|Yes| G["VectorArtifactIndex.populate"]
    G --> H["Parse Component & Embedding Component"]
    H --> I["Vector Store & Node Store Persisted"]
```

*Sources: [private_gpt/server/ingest/ingest_service.py:1-181](), [private_gpt/server/ingest/ingest_router.py:1-1046]() [tests/server/ingest/test_ingest_service.py:1-53]()*

---

# Page: Retrieval, Postprocessing & Citations

# Retrieval, Postprocessing & Citations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/chat/processors/chat_history/memory/strategies/condenser.py](private_gpt/components/chat/processors/chat_history/memory/strategies/condenser.py)
- [private_gpt/components/engines/chat/utils/tool_utils.py](private_gpt/components/engines/chat/utils/tool_utils.py)
- [private_gpt/components/text_processing/rules.py](private_gpt/components/text_processing/rules.py)
- [private_gpt/components/workflows/others/tree_summarize_synthesizer.py](private_gpt/components/workflows/others/tree_summarize_synthesizer.py)
- [private_gpt/server/chat/interceptors/document_processing_interceptor.py](private_gpt/server/chat/interceptors/document_processing_interceptor.py)
- [private_gpt/server/chat/interceptors/extract_citation_interceptor.py](private_gpt/server/chat/interceptors/extract_citation_interceptor.py)
- [private_gpt/server/chat/interceptors/system_prompt_interceptor.py](private_gpt/server/chat/interceptors/system_prompt_interceptor.py)
- [private_gpt/server/chat/interceptors/tool_choice_interceptor.py](private_gpt/server/chat/interceptors/tool_choice_interceptor.py)
- [tests/components/tools/test_merge_stream_tool_calls.py](tests/components/tools/test_merge_stream_tool_calls.py)
- [tests/components/workflows/others/test_tree_summarize_synthesizer.py](tests/components/workflows/others/test_tree_summarize_synthesizer.py)
- [tests/engines/test_chat_agent_engine.py](tests/engines/test_chat_agent_engine.py)
- [tests/engines/test_citation_parser_robustness.py](tests/engines/test_citation_parser_robustness.py)
- [tests/engines/test_resumable_runtime.py](tests/engines/test_resumable_runtime.py)
- [tests/server/chat/test_chat_service.py](tests/server/chat/test_chat_service.py)

</details>



## Purpose and Scope

This page covers the technical implementation of semantic search primitives, document postprocessing components, tree-summarization response synthesizers, and robust citation extraction/parsing rules within privateGPT. It bridges vector search retrieval with conversation context construction and streaming citation handling.

Sources: [private_gpt/components/workflows/others/tree_summarize_synthesizer.py:30-43](), [private_gpt/components/text_processing/rules.py:30-38]()

---

## 1. Semantic Search Primitives & Retrieval Mechanics

Semantic retrieval in privateGPT extracts relevant document nodes and chunks from vector indices to augment user queries. The retrieval process interacts with the vector store and node stores, packaging results into structured metadata layers that flow into the context stack.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
      UserQuery["User Search Query"]
      RetrievedDocs["Retrieved Knowledge Chunks"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
      PromptService["PromptBuilderService\nprivate_gpt/components/prompts/prompt_builder.py"]
      DocInterceptor["DocumentProcessingRequestInterceptor\nprivate_gpt/server/chat/interceptors/document_processing_interceptor.py"]
      SystemInterceptor["SystemPromptRequestInterceptor\nprivate_gpt/server/chat/interceptors/system_prompt_interceptor.py"]
    end

    UserQuery --> PromptService
    PromptService --> RetrievedDocs
    RetrievedDocs --> DocInterceptor
    RetrievedDocs --> SystemInterceptor
```

Sources: [private_gpt/server/chat/interceptors/document_processing_interceptor.py:18-53](), [private_gpt/server/chat/interceptors/system_prompt_interceptor.py:30-77]()

---

## 2. Postprocessing Pipeline & Interceptors

Once documents and context layers are retrieved, they undergo postprocessing before being exposed to the LLM. This is managed via the interceptor pipeline, where request interceptors format the chat history and system instructions.

### Core Interceptors
- **`SystemPromptRequestInterceptor`**: Ensures the system prompt and runtime headers are correctly injected into the execution state stack [private_gpt/server/chat/interceptors/system_prompt_interceptor.py:30-44](). It inspects the immutable `ContextStack`, strips existing instructions, and appends newly generated layers via `_build_generated_layers` [private_gpt/server/chat/interceptors/system_prompt_interceptor.py:59-72]().
- **`DocumentProcessingRequestInterceptor`**: Formats conversation history with retrieved document context, honoring deduplication and citation forcing rules [private_gpt/server/chat/interceptors/document_processing_interceptor.py:18-46]().
- **`ToolChoiceRequestInterceptor`**: Applies tool choice policies to history and available tool definitions [private_gpt/server/chat/interceptors/tool_choice_interceptor.py:21-37]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
      RawHistory["Raw Conversation History"]
      ProcessedHistory["Document-augmented History"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
      DocInterceptor["DocumentProcessingRequestInterceptor.intercept\nprivate_gpt/server/chat/interceptors/document_processing_interceptor.py:27-53"]
      SysInterceptor["SystemPromptRequestInterceptor.intercept\nprivate_gpt/server/chat/interceptors/system_prompt_interceptor.py:42-77"]
      ToolInterceptor["ToolChoiceRequestInterceptor.intercept\nprivate_gpt/server/chat/interceptors/tool_choice_interceptor.py:24-30"]
    end

    RawHistory --> DocInterceptor
    DocInterceptor --> ProcessedHistory
    ProcessedHistory --> SysInterceptor
    ProcessedHistory --> ToolInterceptor
```

Sources: [private_gpt/server/chat/interceptors/system_prompt_interceptor.py:30-77](), [private_gpt/server/chat/interceptors/document_processing_interceptor.py:18-53](), [private_gpt/server/chat/interceptors/tool_choice_interceptor.py:21-60]()

---

## 3. Tree Summarize Synthesizer

When processing hierarchical or large sets of retrieved document chunks, privateGPT utilizes `TreeSummarizeSynthesizer` to recursively merge text chunks and summarize them bottom-up from leaves to root [private_gpt/components/workflows/others/tree_summarize_synthesizer.py:30-43]().

### Key Implementation Details
- **Repacking**: Chunks are dynamically repacked using `PromptHelper.repack` to fill the LLM's context window efficiently [private_gpt/components/workflows/others/tree_summarize_synthesizer.py:118-124]().
- **Bounded Concurrency**: Summarization tasks execute concurrently via `bounded_concurrent_execute` controlled by `max_workers` [private_gpt/components/workflows/others/tree_summarize_synthesizer.py:19-27](), [private_gpt/components/workflows/others/tree_summarize_synthesizer.py:54-54]().
- **LLM Keyword Forwarding**: `_llm_kwargs` (such as `max_tokens`) are explicitly passed down to `achat` or `acomplete` calls rather than relying solely on prompt formatting metadata [private_gpt/components/workflows/others/tree_summarize_synthesizer.py:69-100]().

Sources: [private_gpt/components/workflows/others/tree_summarize_synthesizer.py:30-125]()

---

## 4. Citation Extraction and Parsing Rules

Citations embedded in model outputs are processed via modular stream rules defined in `private_gpt/components/text_processing/rules.py`.

### Processing Rules & Classes
- **`DelimitedReferenceRule`**: Probes for reference start tokens (`[`) and end tokens (`]`), extracting identifiers separated by configured delimiters, resolving them, and rendering citation formats [private_gpt/components/text_processing/rules.py:30-90]().
- **`BacktickUnwrapRule`**: Strips enclosing markdown backticks from inline citations or code blocks while maintaining state [private_gpt/components/text_processing/rules.py:94-167]().
- **`LooseReferenceCleanupRule`**: Matches loose identifier patterns and cleans up malformed citations [private_gpt/components/text_processing/rules.py:169-198]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
      ModelOutput["Raw LLM Output Stream"]
      CleanedOutput["Rendered Citations Text"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
      BacktickRule["BacktickUnwrapRule.probe\nprivate_gpt/components/text_processing/rules.py:101-167"]
      DelimRule["DelimitedReferenceRule.probe\nprivate_gpt/components/text_processing/rules.py:39-90"]
      CleanupRule["LooseReferenceCleanupRule.probe\nprivate_gpt/components/text_processing/rules.py:184-198"]
    end

    ModelOutput --> BacktickRule
    BacktickRule --> DelimRule
    DelimRule --> CleanupRule
    CleanupRule --> CleanedOutput
```

Sources: [private_gpt/components/text_processing/rules.py:30-198](), [tests/engines/test_citation_parser_robustness.py:20-45]()

---

# Page: Tools & Skills

# Tools & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/prompts/templates/chat/tools/semantic_search.j2](private_gpt/components/prompts/templates/chat/tools/semantic_search.j2)
- [private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2](private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2)
- [private_gpt/components/tools/builders/semantic_search_builder.py](private_gpt/components/tools/builders/semantic_search_builder.py)
- [private_gpt/components/tools/builders/tabular_data_builder.py](private_gpt/components/tools/builders/tabular_data_builder.py)
- [private_gpt/components/tools/processors/code_execution_processor.py](private_gpt/components/tools/processors/code_execution_processor.py)
- [private_gpt/components/tools/tool_names.py](private_gpt/components/tools/tool_names.py)
- [private_gpt/components/tools/tool_placeholders.py](private_gpt/components/tools/tool_placeholders.py)
- [tests/server/chat/test_chat_lifecycle_e2e.py](tests/server/chat/test_chat_lifecycle_e2e.py)

</details>



This page provides an architectural overview of privateGPT’s modular tools and skills framework. The system enables the LLM to interact with local knowledge bases, execute sandboxed code, query external databases, fetch web pages, integrate Model Context Protocol (MCP) servers, and dynamically load/unload user-defined skills. 

For complete technical specifications, refer to the individual child pages linked in each section below.

---

## 6.1. Tool Framework: Builders, Processors & Pipeline

The tool framework dynamically configures, transforms, and executes capabilities requested by the chat engine. Tools are defined through standard registries and instantiated via specialized builders such as `SemanticSearchToolBuilder` [private_gpt/components/tools/builders/semantic_search_builder.py:63-90]() and `TabularDataToolBuilder` [private_gpt/components/tools/builders/tabular_data_builder.py:96-124](). Tool processors (like `CodeExecutionProcessor`) intercept incoming requests to expand high-level abstract tools into concrete operational bundles [private_gpt/components/tools/processors/code_execution_processor.py:25-54](). Placeholders handle uninitialized tool definitions, and artifact references map contextual files to specific tool executions [private_gpt/components/tools/tool_placeholders.py:30-41]().

For details, see [Tool Framework: Builders, Processors & Pipeline](#6.1).

```mermaid
graph TD
    A["ResolvedChatRequest"] --> B["CodeExecutionProcessor"]
    B --> C["ToolPipeline"]
    C --> D["SemanticSearchToolBuilder"]
    C --> E["TabularDataToolBuilder"]
    D --> F["VectorArtifactIndex"]
    E --> G["PandasAIService"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Tool resolution pipeline linking chat requests to specific tool builders.*

Sources: 
- `private_gpt/components/tools/builders/semantic_search_builder.py:63-90`
- `private_gpt/components/tools/builders/tabular_data_builder.py:96-124`
- `private_gpt/components/tools/processors/code_execution_processor.py:25-54`
- `private_gpt/components/tools/tool_placeholders.py:30-41`

---

## 6.2. Tool Scheduling & Async Tool Execution

Once the LLM emits tool calls, the execution layer schedules and runs them asynchronously. The scheduling architecture relies on abstract schedulers like `BaseToolScheduler` [tests/server/chat/test_chat_lifecycle_e2e.py:126-126]() alongside task runners such as Celery's `tool_run_task`. This manages pending tool states, handles external or client-side tool calls, and processes output results back into the chat context loop.

For details, see [Tool Scheduling & Async Tool Execution](#6.2).

Sources:
- `tests/server/chat/test_chat_lifecycle_e2e.py:126-126`

---

## 6.3. Code Execution & Sandboxes

For capabilities requiring arbitrary code execution or environment interaction, privateGPT uses isolated sandbox sessions. These maintain virtual file systems (VFS), handle bash and text editor tool operations (`bash`, `text_editor`), mount necessary paths via environment managers, and clean or trace command outputs to protect the host system.

For details, see [Code Execution & Sandboxes](#6.3).

Sources:
- `private_gpt/components/tools/tool_names.py:12-26`

---

## 6.4. Database & Tabular Analysis Tools

Structured data analytics are supported through database inspectors, connection factories, and tabular analysis services. Natural language queries are transformed into safe SQL statements or executed via PandasAI sandboxes using builders like `TabularDataToolBuilder` [private_gpt/components/tools/builders/tabular_data_builder.py:96-124]() and definitions found in templates like `tabular_analysis.j2` [private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2:1-49]().

For details, see [Database & Tabular Analysis Tools](#6.4).

```mermaid
graph TD
    A["TabularDataToolBuilder"] --> B["PandasAIService"]
    B --> C["SandboxComponent"]
    D["DatabaseQueryTool"] --> E["DatabaseConnectionFactory"]
    E --> F["PostgreSQLOrMySQL"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Database and tabular tool architecture mapping natural language requests to underlying analytical engines.*

Sources:
- `private_gpt/components/tools/builders/tabular_data_builder.py:96-124`
- `private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2:1-49`

---

## 6.5. Web Search & Fetch Tools

External information retrieval is provided by web search services and URL scrapers. These integrate providers like Brave, manage link selection and ranking, clean scraped HTML content into readable Markdown, and bridge operations through `WEB_SEARCH_TOOL_NAME` and `WEB_FETCH_TOOL_NAME` [private_gpt/components/tools/tool_names.py:4-11]().

For details, see [Web Search & Fetch Tools](#6.5).

Sources:
- `private_gpt/components/tools/tool_names.py:4-11`

---

## 6.6. MCP Integration

The Model Context Protocol (MCP) integration allows privateGPT to connect seamlessly with local and remote MCP servers. It handles MCP runtimes, configuration schemas, OAuth flows, and includes specialized chat interceptors to inject MCP-discovered tools directly into active inference sessions.

For details, see [MCP Integration](#6.6).

Sources:
- `tests/server/chat/test_chat_lifecycle_e2e.py:30-36`

---

## 6.7. Skills System

The skills system allows modular extension of assistant capabilities through parseable skill definitions and entities. Managed by `SKILL_MANAGEMENT_TOOLS` [private_gpt/components/tools/tool_names.py:60-65](), skills can be dynamically loaded (`load_skill`) or unloaded (`unload_skill`) during conversation loops, altering system prompts, tool visibility, and mount sets accordingly [tests/server/chat/test_chat_lifecycle_e2e.py:36-44]().

For details, see [Skills System](#6.7).

Sources:
- `private_gpt/components/tools/tool_names.py:60-65`
- `tests/server/chat/test_chat_lifecycle_e2e.py:36-44`

---

# Page: Tool Framework: Builders, Processors & Pipeline

# Tool Framework: Builders, Processors & Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/prompts/templates/chat/tools/semantic_search.j2](private_gpt/components/prompts/templates/chat/tools/semantic_search.j2)
- [private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2](private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2)
- [private_gpt/components/tools/artifact_refs.py](private_gpt/components/tools/artifact_refs.py)
- [private_gpt/components/tools/builders/semantic_search_builder.py](private_gpt/components/tools/builders/semantic_search_builder.py)
- [private_gpt/components/tools/builders/tabular_data_builder.py](private_gpt/components/tools/builders/tabular_data_builder.py)
- [private_gpt/components/tools/processors/present_server_processor.py](private_gpt/components/tools/processors/present_server_processor.py)
- [private_gpt/components/tools/processors/text_editor_processor.py](private_gpt/components/tools/processors/text_editor_processor.py)
- [private_gpt/components/tools/tool_pipeline.py](private_gpt/components/tools/tool_pipeline.py)
- [private_gpt/components/tools/tool_placeholders.py](private_gpt/components/tools/tool_placeholders.py)
- [private_gpt/server/chat/interceptors/skill_tool_visibility_interceptor.py](private_gpt/server/chat/interceptors/skill_tool_visibility_interceptor.py)
- [tests/components/tools/test_artifact_refs.py](tests/components/tools/test_artifact_refs.py)
- [tests/components/tools/test_tool_pipeline.py](tests/components/tools/test_tool_pipeline.py)
- [tests/server/chat/test_chat_lifecycle_e2e.py](tests/server/chat/test_chat_lifecycle_e2e.py)

</details>



### Purpose and Scope
This page details the technical architecture of PrivateGPT’s tool framework. The framework bridges declarative tool specifications (`ToolSpec`) [private_gpt/components/chat/models/chat_config_models.py:17-](), natural language prompt templates, and execution runtimes (sandboxes, vector stores, knowledge tools). It covers the initialization lifecycle using placeholder definitions, the `ToolPipeline` and its sequence of `ToolProcessor` implementations, dependency-injected tool builders, artifact reference validation (`ArtifactRef`), and remote execution metadata serialization.

---

### 1. Tool Architecture & Placeholder Initialization

PrivateGPT defines tools initially as static declarations with rich natural language instructions and placeholder functions. These declarations serve as the model's interface definition before runtime binding takes place.

The `_placeholder_tool` utility generates un-resolved `FunctionTool` instances (`private_gpt/components/tools/tool_placeholders.py:34-40`) using standard LlamaIndex structures, backed by `_placeholder_fn` which raises `NotImplementedError` if invoked prior to pipeline processing [private_gpt/components/tools/tool_placeholders.py:30-31]().

```mermaid
graph TD
    sub5["NL Prompt Template Space"]
    sub5 -->|Renders via Jinja| NL1["semantic_search.j2"]
    sub5 -->|Renders via Jinja| NL2["tabular_analysis.j2"]

    sub6["Code Entity Space"]
    NL1 -.->|Maps to| E1["SEMANTIC_SEARCH_TOOL_FN"]
    NL2 -.->|Maps to| E2["TABULAR_DATA_TOOL_FN"]
    
    E1 -->|Wrapped by| E3["SemanticSearchToolBuilder"]
    E2 -->|Wrapped by| E4["TabularDataToolBuilder"]
    
    E3 -->|Produced via| E5["SemanticSearchProcessor"]
    E4 -->|Produced via| E6["TabularDataProcessor"]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Bridging prompt templates and placeholder definitions to concrete tool builder and processor code entities.*

Sources:
- `private_gpt/components/tools/tool_placeholders.py:30-41` [private_gpt/components/tools/tool_placeholders.py:30-41]()
- `private_gpt/components/prompts/templates/chat/tools/semantic_search.j2:1-4` [private_gpt/components/prompts/templates/chat/tools/semantic_search.j2:1-4]()
- `private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2:1-5` [private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2:1-5]()

---

### 2. The Tool Pipeline & Processor Contracts

The `ToolPipeline` class (`private_gpt/components/tools/tool_pipeline.py:50-94`) coordinates the contextualization of tools for every chat request. When `contextualize_internal_tools` is called, it clones the incoming `ResolvedChatRequest` and runs it through an ordered list of `ToolProcessor` implementations [private_gpt/components/tools/tool_pipeline.py:88-94]().

Each processor evaluates un-resolved tools in the request's tool configuration, replacing or expanding them based on workspace configuration, active sessions, and security principals.

```mermaid
graph TD
    Req["ResolvedChatRequest"] -->|Passed to| TP["ToolPipeline.contextualize_internal_tools()"]
    
    sub7["Processor Execution Sequence (Code Entity Space)"]
    TP --> P1["AnthropicToolTranslationProcessor.intercept()"]
    P1 --> P2["SemanticSearchProcessor.intercept()"]
    P2 --> P3["TabularDataProcessor.intercept()"]
    P3 --> P4["CodeExecutionProcessor.intercept()"]
    P4 --> P5["BashProcessor.intercept()"]
    P5 --> P6["TextEditorProcessor.intercept()"]
    P6 --> P7["...Remaining Processors"]
    
    style sub7 fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Sequential execution order of tool processors within `ToolPipeline`.*

Sources:
- `private_gpt/components/tools/tool_pipeline.py:50-95` [private_gpt/components/tools/tool_pipeline.py:50-94]()
- `private_gpt/components/tools/processors/text_editor_processor.py:30-41` [private_gpt/components/tools/processors/text_editor_processor.py:30-41]()

---

### 3. Tool Builders & Session Binding

Tool builders (such as `SemanticSearchToolBuilder` and `TabularDataToolBuilder`) are singleton components instantiated via dependency injection (`injector`). They bind abstract tool requests to stateful backends (like vector stores, node stores, and code execution sandboxes).

For instance, `TextEditorProcessor` inspects unresolved tool specifications, extracts the active session identifier using `session_id_for(request)`, constructs a `CodeExecutionSessionConfig` with environment variables and filesystem mounts, and calls the appropriate child builder [private_gpt/components/tools/processors/text_editor_processor.py:43-118]().

```python
# Example pattern for session configuration in tool processors
config = CodeExecutionSessionConfig(
    session_id=session_id_for(request),
    env=Principal.current().as_env() or {},
    mounts=request.context.mounts or [],
)
```

Sources:
- `private_gpt/components/tools/processors/text_editor_processor.py:30-118` [private_gpt/components/tools/processors/text_editor_processor.py:30-118]()
- `private_gpt/components/tools/builders/tabular_data_builder.py:96-124` [private_gpt/components/tools/builders/tabular_data_builder.py:96-124]()

---

### 4. Artifact References & Validation

When models invoke knowledge or tabular tools, they often reference documents using pairs of file names and artifact IDs. To prevent hallucinated or mismatched identifiers, PrivateGPT implements robust artifact validation via `resolve_artifact_refs` [private_gpt/components/tools/artifact_refs.py:161-172]().

```mermaid
graph TD
    sub8["Model Output Space"]
    MCall["Tool Call with ArtifactRefInput"] -->|Passed to| Parse["_parse_refs()"]
    
    sub9["Code Entity Space"]
    Parse --> CheckCtx["Check context_filter.collection"]
    CheckCtx --> Lkp["_names_by_id() / _ids_by_name()"]
    Lkp --> Store["FakeNodeStore / NodeStoreComponent"]
    
    Store --> Match{"Names & IDs Match?"}
    Match -->|Yes| Success["Return List of valid artifact_ids"]
    Match -->|No| Raise["Raise ValueError with correction message"]

    style sub8 fill:none,stroke:#000,stroke-width:1px
    style sub9 fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: Validation workflow mapping model-provided artifact references to verified node storage entities.*

The `ArtifactRef` model enforces strict structural shape constraints (`{"name": ..., "artifact_id": ...}`) [private_gpt/components/tools/artifact_refs.py:28-31](). If a model passes a mismatched pair, the validator generates a clear error message informing the model of the correct mapping [private_gpt/components/tools/artifact_refs.py:99-112]() [tests/components/tools/test_artifact_refs.py:99-110]().

Sources:
- `private_gpt/components/tools/artifact_refs.py:28-180` [private_gpt/components/tools/artifact_refs.py:28-180]()
- `tests/components/tools/test_artifact_refs.py:33-70` [tests/components/tools/test_artifact_refs.py:33-70]()

---

### 5. Remote Execution & Metadata Rebuilding

Tools executed across distributed workers or server processes serialize their operational parameters into execution metadata. 

- **`ToolExecutionRequest`**: Encapsulates the payload, tool name, execution runtime requirements, and correlation context.
- **`build_rebuild_metadata`**: Generates serialization metadata (`execution_metadata`) attached to `ToolSpec` instances, enabling stateful reconstruction when tasks are resumed or handled by background workers like Celery.

Sources:
- `private_gpt/components/tools/remote_execution.py:1-40` [private_gpt/components/tools/remote_execution.py:1-40]()
- `tests/components/tools/test_tool_pipeline.py:51-80` [tests/components/tools/test_tool_pipeline.py:51-80]()

---

# Page: Tool Scheduling & Async Tool Execution

# Tool Scheduling & Async Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/celery/result.py](private_gpt/celery/result.py)
- [private_gpt/celery/tasks/tools/tool_run_task.py](private_gpt/celery/tasks/tools/tool_run_task.py)
- [private_gpt/components/tools/remote_execution.py](private_gpt/components/tools/remote_execution.py)
- [private_gpt/components/tools/tool_scheduler.py](private_gpt/components/tools/tool_scheduler.py)
- [private_gpt/events/event_serializer.py](private_gpt/events/event_serializer.py)
- [private_gpt/events/models/__init__.py](private_gpt/events/models/__init__.py)
- [private_gpt/events/models/_events.py](private_gpt/events/models/_events.py)
- [private_gpt/server/mcp/config.py](private_gpt/server/mcp/config.py)
- [tests/celery/test_result.py](tests/celery/test_result.py)
- [tests/components/tools/test_tool_scheduler.py](tests/components/tools/test_tool_scheduler.py)
- [tests/server/events/test_mcp_tokens_refreshed_event.py](tests/server/events/test_mcp_tokens_refreshed_event.py)

</details>



## Purpose and Scope
This page details the tool scheduling and asynchronous execution mechanics within PrivateGPT (`private_gpt`). It covers the abstract `BaseToolScheduler` interface (`[private_gpt/components/tools/tool_scheduler.py:49-90]()`), its concrete implementations (`LocalToolScheduler` and `CeleryToolScheduler`), the background task infrastructure (`tool_run_task` registered under `[private_gpt/celery/tasks/tools/tool_run_task.py:37-41]()`), stateful duplicate suppression via checkpoint stores, and robust result handling with execution hooks.

---

## 1. Tool Scheduler Abstraction & Implementations

PrivateGPT decouples tool execution from the core chat execution engine by routing requests through a pluggable scheduler architecture. 

### `BaseToolScheduler` Interface
The abstract base class `BaseToolScheduler` defines the contract for executing, canceling, and completing tool requests (`[private_gpt/components/tools/tool_scheduler.py:49-90]()`):
- `is_async`: Property indicating whether the scheduler supports background/non-blocking offloading (`[private_gpt/components/tools/tool_scheduler.py:51-53]()`).
- `execute(...)`: Abstract coroutine to run a `ToolExecutionRequest` and return a `ToolExecutionResponse` (`[private_gpt/components/tools/tool_scheduler.py:55-60]()`).
- `async_execute(...)`: Optional asynchronous dispatch method returning a task identifier string (`[private_gpt/components/tools/tool_scheduler.py:62-70]()`).
- `cancel(...)`: Revokes an active tool invocation (`[private_gpt/components/tools/tool_scheduler.py:71-76]()`).
- `complete(...)`: Iterates over `request.hooks.tool_result` and invokes execution hooks upon finishing (`[private_gpt/components/tools/tool_scheduler.py:82-89]`).

### Concrete Schedulers
1. **`LocalToolScheduler`**: Executes tools directly in-process via `execute_tool_request` without queue overhead (`[private_gpt/components/tools/tool_scheduler.py:91-122]()`). Exceptions are caught and formatted into error responses (`[private_gpt/components/tools/tool_scheduler.py:101-107]()`).
2. **`CeleryToolScheduler`**: Offloads execution to a dedicated Celery worker pool (`[private_gpt/components/tools/tool_scheduler.py:125-207]()`). It serializes the `ToolExecutionRequest`, invokes `dispatch_task` (`[private_gpt/components/tools/tool_scheduler.py:159-164]()`), and polls using `wait_for_celery_result` (`[private_gpt/celery/result.py:12-31]()`) within an asyncio thread wrapper (`[private_gpt/components/tools/tool_scheduler.py:176-180]()`).

```mermaid
title "Tool Scheduler Architecture & Natural Language to Code Entity Space"
graph TD
    Engine["Chat Engine Request"] -->|Calls| Scheduler["BaseToolScheduler.execute()\n(private_gpt/components/tools/tool_scheduler.py:49)"]
    
    Scheduler --> Local["LocalToolScheduler\n(private_gpt/components/tools/tool_scheduler.py:91)"]
    Scheduler --> Celery["CeleryToolScheduler\n(private_gpt/components/tools/tool_scheduler.py:125)"]

    Local -->|In-Process Call| Exec["execute_tool_request()\n(private_gpt/components/tools/remote_execution.py:158)"]
    Celery -->|Queue Dispatch| Dispatch["dispatch_task()\n(private_gpt/celery/dispatch.py)"]
    Dispatch --> WorkerTask["tool_run_task\n(private_gpt/celery/tasks/tools/tool_run_task.py:37)"]
    
    WorkerTask --> Exec
```
*Sources: `[private_gpt/components/tools/tool_scheduler.py:49-207]`, `[private_gpt/celery/tasks/tools/tool_run_task.py:37-41]`*

---

## 2. Celery Tool Execution Task (`tool_run_task`)

When using the Celery scheduler, tool runs are processed by the asynchronous background task `tool_run_task`, registered under the task name `private_gpt.tools.run` (`[private_gpt/components/tools/tool_scheduler.py:23]`, `[private_gpt/celery/tasks/tools/tool_run_task.py:37-41]()`).

### Task Lifecycle and Context Reinstallation
Because broker payloads omit runtime contexts, `tool_run_task` reinstalls the captured snapshot context using `reinstall()` before processing (`[private_gpt/celery/tasks/tools/tool_run_task.py:51-55]()`).

```mermaid
title "Celery Tool Execution Lifecycle"
graph TD
    Start[Incoming Celery Task Payload] --> Validate["ToolExecutionRequest.model_validate()\n(private_gpt/celery/tasks/tools/tool_run_task.py:44)"]
    Validate --> RestoreCtx["reinstall(request.context._context)\n(private_gpt/celery/tasks/tools/tool_run_task.py:55)"]
    RestoreCtx --> Claim["_claim_tool_execution()\n(private_gpt/celery/tasks/tools/tool_run_task.py:132)"]
    
    Claim -->|Already Claimed| Dup["_duplicate_execution_response()\n(private_gpt/celery/tasks/tools/tool_run_task.py:144)"]
    Claim -->|Claimed Successfully| Exec["execute_tool_request()\n(private_gpt/celery/tasks/tools/tool_run_task.py:73)"]
    
    Exec -->|Success/Error| Notify["_notify_completion()\n(private_gpt/celery/tasks/tools/tool_run_task.py:109)"]
    Notify --> Return["Return Serialized ToolExecutionResponse\n(private_gpt/celery/tasks/tools/tool_run_task.py:129)"]
```
*Sources: `[private_gpt/celery/tasks/tools/tool_run_task.py:42-129]`*

---

## 3. Pending, External Tool Calls & Checkpoint Locking

To prevent race conditions and duplicate executions in distributed environments, `tool_run_task` coordinates with the chat checkpoint store (`[private_gpt/celery/tasks/tools/tool_run_task.py:132-141]()`).

### Action Claiming (`_claim_tool_execution`)
- Before executing a tool, the worker attempts to claim the action through the checkpoint store (`[private_gpt/celery/tasks/tools/tool_run_task.py:138-141]()`).
- The store checks if `tool:{request.tool_id}` has already been processed or locked for the given `correlation_id` (`[private_gpt/celery/tasks/tools/tool_run_task.py:138-140]()`).
- If the action cannot be claimed, execution is suppressed, returning a duplicate execution failure response (`[private_gpt/celery/tasks/tools/tool_run_task.py:56-65]`, `[private_gpt/celery/tasks/tools/tool_run_task.py:144-158]()`).

---

## 4. Result Handling & Interceptors

Tool execution outcomes are wrapped in `ToolExecutionResponse` models containing structured outcomes (`ToolExecutionSuccess` or `ToolExecutionFailure`) and normalized LlamaIndex chat messages (`[private_gpt/components/tools/remote_execution.py:75-112]()`).

### Result Processing Pipeline
1. **Model Validation Upgrade**: `ToolExecutionResponse` includes a model validator that converts legacy tool output formats into modern outcome structures (`[private_gpt/components/tools/remote_execution.py:81-100]()`).
2. **Interceptor Execution**: Interceptors resolve via `resolve_tool_execution_interceptors()` and wrap execution phases (`[private_gpt/components/tools/remote_execution.py:142-185]()`).
3. **Completion Hook Dispatch**: Once execution finishes, `ToolScheduler.complete()` triggers registered hooks in `request.hooks.tool_result` (`[private_gpt/components/tools/tool_scheduler.py:82-89]()`).

```mermaid
title "Tool Result Handling & Hook Execution"
graph TD
    Resp["ToolExecutionResponse Received\n(private_gpt/components/tools/remote_execution.py:75)"] --> Check{Is Error?}
    Check -->|Yes| Fail["ToolExecutionFailure Outcome\n(private_gpt/components/tools/tool_execution_outcome.py)"]
    Check -->|No| Succ["ToolExecutionSuccess Outcome\n(private_gpt/components/tools/tool_execution_outcome.py)"]
    
    Fail --> Complete["BaseToolScheduler.complete()\n(private_gpt/components/tools/tool_scheduler.py:82)"]
    Succ --> Complete
    
    Complete --> Loop["Iterate request.hooks.tool_result"]
    Loop --> Invoke["invoke_execution_hook()\n(private_gpt/components/tools/remote_execution.py:64)"]
```
*Sources: `[private_gpt/components/tools/tool_scheduler.py:82-89]`, `[private_gpt/components/tools/remote_execution.py:64-112]`*

---

# Page: Code Execution & Sandboxes

# Code Execution & Sandboxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/docs/pages/tools/code-execution.mdx](fern/docs/pages/tools/code-execution.mdx)
- [private_gpt/components/chat/processors/chat_history/documents/document_uploader.py](private_gpt/components/chat/processors/chat_history/documents/document_uploader.py)
- [private_gpt/components/code_execution/base.py](private_gpt/components/code_execution/base.py)
- [private_gpt/components/code_execution/local.py](private_gpt/components/code_execution/local.py)
- [private_gpt/components/code_execution/output_cleaning.py](private_gpt/components/code_execution/output_cleaning.py)
- [private_gpt/components/code_execution/results.py](private_gpt/components/code_execution/results.py)
- [private_gpt/components/code_execution/sandbox_session.py](private_gpt/components/code_execution/sandbox_session.py)
- [private_gpt/components/context/models/context_layer.py](private_gpt/components/context/models/context_layer.py)
- [private_gpt/components/environment/environment.py](private_gpt/components/environment/environment.py)
- [private_gpt/components/environment/manager.py](private_gpt/components/environment/manager.py)
- [private_gpt/components/environment/mounter.py](private_gpt/components/environment/mounter.py)
- [private_gpt/components/sandbox/tracing.py](private_gpt/components/sandbox/tracing.py)
- [private_gpt/components/tools/builders/bash_tool_builder.py](private_gpt/components/tools/builders/bash_tool_builder.py)
- [private_gpt/components/tools/builders/present_files_tool_builder.py](private_gpt/components/tools/builders/present_files_tool_builder.py)
- [private_gpt/components/tools/builders/sandbox_file_tools.py](private_gpt/components/tools/builders/sandbox_file_tools.py)
- [private_gpt/components/tools/builders/text_editor_tool_builder.py](private_gpt/components/tools/builders/text_editor_tool_builder.py)
- [private_gpt/utils/unicode.py](private_gpt/utils/unicode.py)
- [tests/components/code_execution/test_output_cleaning.py](tests/components/code_execution/test_output_cleaning.py)
- [tests/components/code_execution/test_sandbox_session.py](tests/components/code_execution/test_sandbox_session.py)
- [tests/components/tools/test_code_execution_builders.py](tests/components/tools/test_code_execution_builders.py)

</details>



The purpose and scope of this page is to detail the technical implementation of PrivateGPT's server-side code execution subsystem. This includes managed sandbox sessions, tool builders for `bash` and text editing (`text_editor`), environment managers and mounters, output cleaning and scrubbing pipelines, execution tracing, and virtual filesystem (VFS) layout rules.

---

## 1. Sandbox Sessions & Architecture

Code execution in PrivateGPT relies on session abstractions defined in `private_gpt/components/code_execution/base.py` and implemented via environment bindings in `private_gpt/components/code_execution/sandbox_session.py`. 

The core abstract class `CodeExecutionSession` defines methods for bash command execution (`execute_bash`), file operations (`view`, `str_replace`, `create`, `insert`), low-level raw byte access (`read_file`, `write_file`), and path validation (`path_exists`, `locate`) [private_gpt/components/code_execution/base.py:19-75]().

`SandboxCodeExecutionSession` adapts the `CodeExecutionSession` protocol on top of a managed `Environment` and its backing `SandboxSession` [private_gpt/components/code_execution/sandbox_session.py:112-127](). It automatically resolves relative paths against the session workspace and handles Unicode normalization discrepancies (such as pre-composed `NFC` versus decomposed `NFD` accents in filenames) via `_path_candidates` and `_find` [private_gpt/components/code_execution/sandbox_session.py:81-144]().

```mermaid
graph TD
    A["ChatLoopEngine"] --> B["CodeExecutionComponent"]
    B --> C["EnvironmentManager"]
    C --> D["Environment"]
    D --> E["SandboxSession"]
    D --> F["SandboxCodeExecutionSession"]
    F --> G["BashToolBuilder"]
    F --> H["TextEditorToolBuilder"]
    F --> I["PresentFilesToolBuilder"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
    H
    I
    end
```
*Sources: [private_gpt/components/code_execution/base.py:19-108](), [private_gpt/components/code_execution/sandbox_session.py:112-177]()*, [fern/docs/pages/tools/code-execution.mdx:36-47]()

---

## 2. Execution Tools: Bash & Text Editor

Code execution tools are instantiated via dedicated builders that register tool specifications and execution functions for the LLM.

### Bash Tool
`BashToolBuilder` constructs the `bash_v1` tool [private_gpt/components/tools/builders/bash_tool_builder.py:38-104](). When invoked, `run_bash` passes the command to the underlying `CodeExecutionSession.execute_bash` method [private_gpt/components/tools/builders/bash_tool_builder.py:56-69](). Subprocess executions are wrapped with OS-level resource limits (`setrlimit`) governing CPU time (`RLIMIT_CPU`), virtual memory (`RLIMIT_AS`), file sizes (`RLIMIT_FSIZE`), and process counts (`RLIMIT_NPROC`) [fern/docs/pages/tools/code-execution.mdx:115-131]().

### Text Editor Tools
`TextEditorToolBuilder` provides file viewing, creation, and editing tools (`view_v1`, `str_replace_v1`, `create_v1`, `insert_v1`) [private_gpt/components/tools/builders/text_editor_tool_builder.py:78-184](). Operations interact directly with the sandbox session's filesystem while enforcing output size caps and line limits [private_gpt/components/tools/builders/text_editor_tool_builder.py:106-159]().

### File Presentation Tools
`PresentFilesToolBuilder` implements `present_files_v1`, enabling the model to expose generated artifacts located in the designated `outputs` directory to API consumers (`LocalResourceBlock`) [private_gpt/components/tools/builders/present_files_tool_builder.py:55-131](). Attempting to present files outside the allowed outputs root triggers a `ValueError` [private_gpt/components/tools/builders/present_files_tool_builder.py:55-75]().

```mermaid
graph TD
    ToolSpec["ToolSpec"] --> BashBuilder["BashToolBuilder.build_tool"]
    ToolSpec --> TextBuilder["TextEditorToolBuilder"]
    ToolSpec --> FilesBuilder["PresentFilesToolBuilder.build_tool"]
    
    BashBuilder --> ExecBash["Session.execute_bash"]
    TextBuilder --> ExecFile["Session.view / str_replace / create / insert"]
    FilesBuilder --> Present["_outputs_file_path_or_error"]

    subgraph "Code Entity Space"
    BashBuilder
    TextBuilder
    FilesBuilder
    ExecBash
    ExecFile
    Present
    end
```
*Sources: [private_gpt/components/tools/builders/bash_tool_builder.py:38-104](), [private_gpt/components/tools/builders/text_editor_tool_builder.py:78-184](), [private_gpt/components/tools/builders/present_files_tool_builder.py:55-150]()*, [fern/docs/pages/tools/code-execution.mdx:12-27]()

---

## 3. Output Cleaning & Scrubbing Pipeline

Sandbox outputs often contain raw binary data, ANSI color codes, progress bars, interactive cursor resets, or leaked environment secrets. The output cleaning subsystem processes all bash and code execution results before they reach the model [private_gpt/components/code_execution/output_cleaning.py:1-11]().

### Interceptor Architecture
The `OutputCleaner` chains multiple `OutputInterceptor` implementations sequentially [private_gpt/components/code_execution/output_cleaning.py:38-48]():
1. `BinaryOutputInterceptor`: Replaces outputs exceeding a binary ratio threshold with an omitted size summary [private_gpt/components/code_execution/output_cleaning.py:50-79]().
2. `AnsiEscapeInterceptor`: Strips 7-bit and 8-bit ANSI/VT escape sequences, colors, and graphics control strings [private_gpt/components/code_execution/output_cleaning.py:81-105]().
3. `TerminalRenderInterceptor`: Evaluates carriage returns (`\r`) to keep only the final animation frame and processes backspace overstrikes (`\b`) [private_gpt/components/code_execution/output_cleaning.py:107-140]().
4. `ControlCharInterceptor`: Drops unprintable control characters while preserving tabs and newlines [private_gpt/components/code_execution/output_cleaning.py:142-153]().
5. `InvisibleUnicodeInterceptor`: Removes bidi overrides (Trojan Source protection), zero-width spaces, and BOM tags [private_gpt/components/code_execution/output_cleaning.py:155-173]().
6. `SecretRedactionInterceptor`: Redacts private keys, authorization headers, AWS credentials, and GitHub personal access tokens [private_gpt/components/code_execution/output_cleaning.py:175-192]().

To prevent CLIs from emitting complex ANSI formatting at the source, `PLAIN_OUTPUT_ENV` variables (`NO_COLOR=1`, `TERM=dumb`, `PAGER=cat`, etc.) are injected into session command prefixes [private_gpt/components/code_execution/sandbox_session.py:41-68]().

```mermaid
graph TD
    Raw["Raw CLI Output"] --> Bin["BinaryOutputInterceptor"]
    Bin --> Ansi["AnsiEscapeInterceptor"]
    Ansi --> Term["TerminalRenderInterceptor"]
    Term --> Ctrl["ControlCharInterceptor"]
    Ctrl --> Uni["InvisibleUnicodeInterceptor"]
    Uni --> Sec["SecretRedactionInterceptor"]
    Sec --> Cleaned["Cleaned Output for LLM"]

    subgraph "Code Entity Space"
    Bin
    Ansi
    Term
    Ctrl
    Uni
    Sec
    end
```
*Sources: [private_gpt/components/code_execution/output_cleaning.py:38-192](), [private_gpt/components/code_execution/sandbox_session.py:41-68]()*, [fern/docs/pages/tools/code-execution.mdx:44-45]()

---

## 4. Environment Manager, Mounters & Virtual Filesystem (VFS)

Execution environments are structured around a strict virtual filesystem (VFS) layout mapped onto local or durable object storage backends [fern/docs/pages/tools/code-execution.mdx:62-78]().

### Session Workspace Layout
Each environment exposes canonical paths to the execution session:
* **Workspace**: `/home/agent/workspace/` (Read-Write, primary working directory for code and scripts) [fern/docs/pages/tools/code-execution.mdx:68]()
* **Uploads**: `/mnt/user-data/uploads/` (Read-Only, containing user-attached input documents via `FileService`) [fern/docs/pages/tools/code-execution.mdx:69]()
* **Outputs**: `/mnt/user-data/outputs/` (Read-Write, staging area for deliverable files presented via `present_files_v1`) [fern/docs/pages/tools/code-execution.mdx:70]()
* **Skills**: `/skills/` (Read-Write or Read-Only mounts for active skill bundles) [fern/docs/pages/tools/code-execution.mdx:71]()

Filesystem persistence and session garbage collection are managed via idle TTL thresholds (`session_ttl_seconds`, defaulting to 1800 seconds) where ephemeral kernels are destroyed while workspace volumes remain preserved [fern/docs/pages/tools/code-execution.mdx:109-111]().

*Sources: [fern/docs/pages/tools/code-execution.mdx:62-111]*

---

# Page: Database & Tabular Analysis Tools

# Database & Tabular Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/database/connection_factory.py](private_gpt/components/database/connection_factory.py)
- [private_gpt/components/database/function_inspector.py](private_gpt/components/database/function_inspector.py)
- [private_gpt/components/database/inspector_interface.py](private_gpt/components/database/inspector_interface.py)
- [private_gpt/components/database/procedure_inspector.py](private_gpt/components/database/procedure_inspector.py)
- [private_gpt/components/sandbox/base.py](private_gpt/components/sandbox/base.py)
- [private_gpt/components/sandbox/local.py](private_gpt/components/sandbox/local.py)
- [private_gpt/components/tabular/database_query_generator.py](private_gpt/components/tabular/database_query_generator.py)
- [private_gpt/components/tabular/pandasai_sandbox.py](private_gpt/components/tabular/pandasai_sandbox.py)
- [private_gpt/components/tabular/pandasai_service.py](private_gpt/components/tabular/pandasai_service.py)
- [private_gpt/components/tools/builders/database_query_builder.py](private_gpt/components/tools/builders/database_query_builder.py)
- [private_gpt/components/tools/builders/web_fetch_builder.py](private_gpt/components/tools/builders/web_fetch_builder.py)
- [private_gpt/components/tools/processors/database_query_processor.py](private_gpt/components/tools/processors/database_query_processor.py)
- [private_gpt/components/tools/tool_factories.py](private_gpt/components/tools/tool_factories.py)
- [private_gpt/server/chat/chat_request_mapper.py](private_gpt/server/chat/chat_request_mapper.py)
- [tests/components/tools/test_processor_builder_contracts.py](tests/components/tools/test_processor_builder_contracts.py)

</details>



## Purpose & Scope
This page documents the database inspection, natural language SQL query generation, tabular dataframe analysis, and PandasAI sandbox infrastructure within PrivateGPT. These components allow the chat engine to inspect relational database schemas, generate and execute validated SQL queries with automated error-correction loops, and execute pandas-based tabular analysis code safely inside isolated sandboxes.

Sources: [private_gpt/components/tabular/database_query_generator.py:1-80](), [private_gpt/components/tabular/pandasai_service.py:1-60]()

---

## 1. Database Inspectors & Connection Factory

PrivateGPT abstracts relational database connectivity using SQLAlchemy engines and dialect classifiers. The connection layer inspects database objects (tables, views, procedures, and functions) to construct precise schema contexts for LLM prompt injections.

- **Connection Factory**: Classifies database connection strings into supported dialects via `classify_dialect()` and instantiates pooled SQLAlchemy engines (`Engine`, `Connection`) [private_gpt/components/database/inspector_interface.py:34-74]().
- **Inspectors**: The base interface `DatabaseObjectInspector` defines how database metadata is reflected [private_gpt/components/database/inspector_interface.py:34-58](). Specialized inspectors (`DatabaseTableInspector`, `DatabaseViewInspector`, `DatabaseProcedureInspector`, `DatabaseFunctionsInspector`) extract table schemas, columns, constraints, and callable signatures [private_gpt/components/tabular/database_query_generator.py:36-48]().

```mermaid
graph TD
    A["DatabaseConnectionStr"] --> B["classify_dialect"]
    B --> C["create_engine_for_connection_string"]
    C --> D["DatabaseObjectInspector"]
    D --> E["DatabaseTableInspector"]
    D --> F["DatabaseViewInspector"]
    D --> G["DatabaseProcedureInspector"]
    D --> H["DatabaseFunctionsInspector"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [private_gpt/components/database/inspector_interface.py:34-74](), [private_gpt/components/tabular/database_query_generator.py:29-48]()

---

## 2. Query Generator & Processor

Natural language requests targeting relational data flow through a specialized interceptor and query generation engine. 

- **DatabaseQueryProcessor**: Intercepts chat requests containing unresolved database query tools, extracts `SqlDatabaseArtifact` references from the tool context, preserves the raw user prompt, and initializes the query tool [private_gpt/components/tools/processors/database_query_processor.py:20-67]().
- **DatabaseQueryToolBuilder**: Constructs the runnable tool specification (`ToolSpec`) that accepts natural language queries and coordinates execution against target databases [private_gpt/components/tools/builders/database_query_builder.py:83-111]().
- **DatabaseQueryGenerator**: Handles iterative query generation, SQL syntax validation (using `sqlglot`), execution retry loops, and error-feedback replay [private_gpt/components/tabular/database_query_generator.py:1-182](). Failed attempts are appended as conversation turns (`SqlAttempt`) rather than bloating the system prompt, maintaining a byte-identical schema context [private_gpt/components/tabular/database_query_generator.py:158-170]().

```mermaid
graph TD
    NL["NaturalLanguageUserPrompt"] -->|"/v1/chat/completions"| P["DatabaseQueryProcessor"]
    P --> B["DatabaseQueryToolBuilder"]
    B --> G["DatabaseQueryGenerator"]
    G -->|reflect schema| D["DatabaseObjectInspector"]
    G -->|generate SQL| L["LLMComponent"]
    L -->|validate query| S["sqlglot"]
    S -->|execute| E["SQLAlchemyConnection"]
    E -->|Error Feedback| G

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [private_gpt/components/tabular/database_query_generator.py:1-182](), [private_gpt/components/tools/processors/database_query_processor.py:20-67](), [private_gpt/components/tools/builders/database_query_builder.py:83-111]()

---

## 3. Tabular Data Builders & Tool Factories

Tabular workflows are exposed to the LLM via tool builders instantiated by dedicated component factories.

- **TabularDataToolBuilder**: Builds tools that allow the system to ingest, summarize, and execute python dataframe operations over tabular files (CSV, Excel) [tests/components/tools/test_processor_builder_contracts.py:162-176]().
- **TabularDataToolBuilderFactory**: Injects required components (`LLMComponent`, `VectorStoreComponent`, `SandboxComponent`, etc.) to construct the tabular tool builder at runtime [private_gpt/components/tools/tool_factories.py:85-122]().

Sources: [private_gpt/components/tools/tool_factories.py:85-122](), [tests/components/tools/test_processor_builder_contracts.py:162-176]()

---

## 4. PandasAI Sandbox & Service

PandasAI integration empowers agents to perform data analysis, manipulation, and visualization using pandas DataFrames inside isolated environments.

- **PandasAISandboxAdapter**: Subclasses the PandasAI `Sandbox` interface to bridge asynchronous execution requests to PrivateGPT's underlying `SandboxSession` [private_gpt/components/tabular/pandasai_sandbox.py:63-134](). It injects a safe execution preamble (`_PREAMBLE`) configuring matplotlib (`Agg` backend), pandas, numpy, and custom plotting colors before running dynamically generated analysis code [private_gpt/components/tabular/pandasai_sandbox.py:73-108]().
- **PandasAIOutput**: Wraps execution results (`BaseResponse`, `ChartResponse`, `ErrorResponse`) to standardize how DataFrames, charts, numbers, and string summaries are converted into markdown blocks and returned to the chat context [private_gpt/components/tabular/pandasai_service.py:85-120]().

```mermaid
graph TD
    Req["PandasAIChatRequest"] --> Svc["PandasAIService"]
    Svc --> Adapter["PandasAISandboxAdapter"]
    Adapter -->|inject preamble & code| Sess["SandboxSession"]
    Sess -->|execute safely| Res["SandboxExecutionResult"]
    Res --> Out["PandasAIOutput"]
    Out -->|format markdown / chart| Block["ResultContentBlock"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [private_gpt/components/tabular/pandasai_sandbox.py:63-134](), [private_gpt/components/tabular/pandasai_service.py:85-120]()

---

# Page: Web Search & Fetch Tools

# Web Search & Fetch Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/web/web_scraper_service.py](private_gpt/components/web/web_scraper_service.py)
- [private_gpt/components/web/web_search/processors/clean_content.py](private_gpt/components/web/web_search/processors/clean_content.py)
- [private_gpt/components/web/web_search/processors/select_best_links.py](private_gpt/components/web/web_search/processors/select_best_links.py)
- [private_gpt/components/web/web_search/providers/brave.py](private_gpt/components/web/web_search/providers/brave.py)
- [private_gpt/components/web/web_search/web_search_service.py](private_gpt/components/web/web_search/web_search_service.py)

</details>



## Purpose and Scope
This page details the implementation of the web search and web fetching subsystem in PrivateGPT. This subsystem allows agents and chat components to query external web engines (such as Brave Search), fetch target URLs, parse and clean HTML content into markdown or optimized text, and intelligently filter and summarize relevant references within token budget constraints.

---

## 1. Web Scraper & Fetch Service
The `WebScraperService` is a singleton service responsible for retrieving raw HTML from URLs, handling SSL configurations, and converting HTML pages into structured text formats suitable for LLM consumption [private_gpt/components/web/web_scraper_service.py:39-64]().

### Key Functions and Cleaning Strategies
- **`scrape(url)`**: Retrieves the HTML via the configured scraper provider, then runs `_html_to_markdown` to preserve basic links while ignoring heavy tags like images and tables [private_gpt/components/web/web_scraper_service.py:106-132]().
- **`scrape_max_compress(url)`**: Strips scripts, styles, and extraneous markup using `lxml_html_clean` via `_clean_html_max` to minimize token footprints [private_gpt/components/web/web_scraper_service.py:133-155](), [private_gpt/components/web/web_scraper_service.py:196-200]().
- **`_html_to_markdown(html)`**: Implements `html2text.HTML2Text` with options like `ignore_images = True` and `ignore_tables = True` [private_gpt/components/web/web_scraper_service.py:157-166]().

```mermaid
graph TD
    A["WebScraperService.scrape"] --> B["WebScraperProviderRegistry.get_provider"]
    B --> C["Provider.scrape_html"]
    C --> D["WebScraperService._html_to_markdown"]
    D --> E["WebScraperResult"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
Sources: `private_gpt/components/web/web_scraper_service.py:39-166`

---

## 2. Web Search Service & Providers
The `WebSearchService` orchestrates external search queries and coordinates post-processing pipelines [private_gpt/components/web/web_search/web_search_service.py:31-64](). 

### Brave Search Integration
The `BraveSearchProvider` interacts with the Brave Search API (`https://api.search.brave.com/res/v1/web/search`) [private_gpt/components/web/web_search/providers/brave.py:18-36](). It incorporates:
- **Rate Limiting**: An `asyncio.Lock` mechanism ensuring compliance with rate limits through `_wait_for_rate_limit()` [private_gpt/components/web/web_search/providers/brave.py:39-47](), [private_gpt/components/web/web_search/providers/brave.py:185-204]().
- **Automatic Retries**: Uses a decorator (`@retry`) configured with exponential backoff and jitter to manage `RateLimitExceeded` and transient server errors [private_gpt/components/web/web_search/providers/brave.py:137-145]().

```mermaid
graph TD
    A["WebSearchService.search"] --> B["BraveSearchProvider.make_query"]
    B --> C["BraveSearchProvider._wait_for_rate_limit"]
    C --> D["BraveSearchProvider._execute_with_retry"]
    D --> E["BraveSearchProvider._execute_http_request"]
    E --> F["Brave Search API"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
Sources: `private_gpt/components/web/web_search/web_search_service.py:31-82`, `private_gpt/components/web/web_search/providers/brave.py:36-177`

---

## 3. Result Processors & Link Selection
Search results can be passed through different processors depending on settings (`simple_text`, `scraped_content`, `clean_content`, or `best_links`).

### Clean Content Processor
`CleanContentProcessor` iterates over search results and calls `_scraper_service.scrape_max_compress()` to convert each target URL into markdown format [private_gpt/components/web/web_search/processors/clean_content.py:22-63]().

### Select Best Links Processor
`SelectBestLinks` implements an asynchronous pipeline using worker queues to scrape, evaluate relevance via LLM calls, calculate token budgets, and prioritize documents before feeding them to downstream chat context [private_gpt/components/web/web_search/processors/select_best_links.py:47-167]().

```mermaid
graph TD
    A["WebSearchService.search"] --> B["SelectBestLinks.process_results"]
    B --> C["scrape_worker"]
    C --> D["WebScraperService.scrape"]
    C --> E["SelectBestLinks._validate_relevance"]
    E --> F["summary_worker"]
    F --> G["SummarizeWorkflowBuilder"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
Sources: `private_gpt/components/web/web_search/web_search_service.py:67-105`, `private_gpt/components/web/web_search/processors/select_best_links.py:47-167`, `private_gpt/components/web/web_search/processors/clean_content.py:22-63`

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/tools/remote_execution.py](private_gpt/components/tools/remote_execution.py)
- [private_gpt/components/tools/tool_scheduler.py](private_gpt/components/tools/tool_scheduler.py)
- [private_gpt/events/event_serializer.py](private_gpt/events/event_serializer.py)
- [private_gpt/events/models/__init__.py](private_gpt/events/models/__init__.py)
- [private_gpt/events/models/_events.py](private_gpt/events/models/_events.py)
- [private_gpt/server/chat/interceptors/mcp_interceptor.py](private_gpt/server/chat/interceptors/mcp_interceptor.py)
- [private_gpt/server/mcp/_runtime.py](private_gpt/server/mcp/_runtime.py)
- [private_gpt/server/mcp/config.py](private_gpt/server/mcp/config.py)
- [private_gpt/server/mcp/mcp_service.py](private_gpt/server/mcp/mcp_service.py)
- [tests/server/events/test_mcp_tokens_refreshed_event.py](tests/server/events/test_mcp_tokens_refreshed_event.py)
- [tests/server/mcp/test_mcp_runtime_oauth.py](tests/server/mcp/test_mcp_runtime_oauth.py)
- [tests/server/mcp/test_mcp_service.py](tests/server/mcp/test_mcp_service.py)

</details>



## 1. Overview & Scope

The Model Context Protocol (MCP) integration in privateGPT provides a robust, native transport layer for connecting to local and remote MCP servers [private_gpt/server/mcp/_runtime.py:166-171](). It enables the chat engine to discover, inspect, and execute remote tools using their original input schemas [private_gpt/server/mcp/mcp_service.py:154-155]() without lossy third-party conversions.

Key features include:
- **Native MCP 2.x Client Runtime** supporting SSE, Stdio, and Streamable HTTP transports [private_gpt/server/mcp/_runtime.py:28-33]() with persistent session recovery [private_gpt/server/mcp/_runtime.py:166-171]().
- **Headless OAuth2 Authentication & Token Rotation** with automatic pre-flight check [private_gpt/server/mcp/_runtime.py:125-164](), request-scoped token storage [private_gpt/server/mcp/_runtime.py:72-124](), and credential propagation via Zylon stream events [private_gpt/events/models/_events.py:134-160]().
- **Collision-Safe Tool Name Normalization** (`mcp__<server>__<tool>`) with 12-hex SHA-256 identity hashing [private_gpt/server/mcp/mcp_service.py:37-56]().
- **Multi-Phase Interceptor Pipeline Integration** (`McpRequestInterceptor`) handling both request/response injection and credential refresh updates across worker boundaries [private_gpt/server/chat/interceptors/mcp_interceptor.py:113-118]().

```mermaid
graph TD
    sub5["Client Request"] --> sub6[McpRequestInterceptor]
    sub6 --> sub7[McpService]
    sub7 --> sub8[McpClient]
    sub8 --> sub9[PersistentMCPClient]
    sub9 --> sub10["Remote/Local MCP Server"]
    sub10 --> sub9
    sub9 --> sub8
    sub8 --> sub7
    sub7 --> sub6
    sub6 --> sub5

    classDef default stroke:#000,fill:#fff;
```
Sources: `private_gpt/server/chat/interceptors/mcp_interceptor.py:1-122`, `private_gpt/server/mcp/_runtime.py:25-46`, `private_gpt/server/mcp/mcp_service.py:154-177`

---

## 2. Configuration & Server Models

MCP servers are configured via Pydantic models in `private_gpt/server/mcp/config.py` [private_gpt/server/mcp/config.py:6-64]().

### `McpServerConfig` & `McpServerToolConfig`

The `McpServerConfig` class defines connection properties, authentication tokens, client identifiers, and tool filtering rules [private_gpt/server/mcp/config.py:20-64]().

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str \| `"mcp"` | `"mcp"` | Unique server configuration identifier [private_gpt/server/mcp/config.py:23-26](). |
| `url` | `str` | *Required* | URL or connection target for the MCP server [private_gpt/server/mcp/config.py:27-29](). |
| `authorization_token` | `str \| None` | `None` | Bearer token for server authorization [private_gpt/server/mcp/config.py:30-33](). |
| `refresh_token` | `str \| None` | `None` | OAuth refresh token [private_gpt/server/mcp/config.py:34-37](). |
| `client_id` | `str \| None` | `None` | OAuth client identifier (required if `refresh_token` is set) [private_gpt/server/mcp/config.py:38-41,74-77](). |
| `client_secret` | `str \| None` | `None` | Optional OAuth client secret [private_gpt/server/mcp/config.py:42-45](). |
| `token_endpoint_auth_method` | `Literal[...]` | `None` | Authentication method (`none`, `client_secret_basic`, `client_secret_post`) [private_gpt/server/mcp/config.py:46-54](). |
| `metadata` | `dict[str, Any]` | `{}` | Opaque metadata aliased from `_meta` [private_gpt/server/mcp/config.py:55-60](). |
| `tool_configuration` | `McpServerToolConfig` | Default | Tool filtering rules (`enabled`, `allowed_tools`) [private_gpt/server/mcp/config.py:6-17,61-64](). |

```mermaid
graph TD
    A["McpServerConfig"] --> B["McpServerToolConfig"]
    A --> C["Metadata (_meta)"]
    A --> D["OAuth Credentials"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `private_gpt/server/mcp/config.py:6-77`

---

## 3. Runtime & Client Architecture

The underlying transport and OAuth workflow are implemented in `private_gpt/server/mcp/_runtime.py` [private_gpt/server/mcp/_runtime.py:1-402]().

### Key Runtime Components

- **`PersistentMCPClient`**: Manages connection lifecycle, persistent session recovery, and tool invocation directly against the official `mcp` library [private_gpt/server/mcp/_runtime.py:166-171]().
- **`RequestOAuthTokenStorage`**: Request-scoped token persistence that implements `TokenStorage` [private_gpt/server/mcp/_runtime.py:72-124](). It tracks token rotation and retains previous refresh tokens to prevent race conditions.
- **`HeadlessOAuthClientProvider`**: An OAuth provider subclass that restricts flows to headless token refreshing (`_refresh_token`), rejecting interactive browser authorization prompts [private_gpt/server/mcp/_runtime.py:125-139]().
- **`_check_auth`**: Pre-flight HTTP post verification to catch `401` or `403` HTTP status codes prior to entering the MCP transport layer [private_gpt/server/mcp/_runtime.py:140-164]().

```mermaid
graph TD
    sub1["PersistentMCPClient"] --> sub2["RequestOAuthTokenStorage"]
    sub1 --> sub3["HeadlessOAuthClientProvider"]
    sub3 --> sub4["_check_auth"]
    sub4 --> sub5["Token Endpoint / Resource URL"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `private_gpt/server/mcp/_runtime.py:72-164`, `private_gpt/server/mcp/_runtime.py:166-203`

---

## 4. MCP Service & Tool Definition

The `McpService` and `McpClient` classes in `private_gpt/server/mcp/mcp_service.py` bridge raw MCP servers with privateGPT's tool specifications [private_gpt/server/mcp/mcp_service.py:115-177]().

### Tool Name Normalization

To prevent naming collisions across multiple MCP servers, `normalize_mcp_tool_name` derives a safe public identifier [private_gpt/server/mcp/mcp_service.py:37-56](). If the normalized name exceeds 64 characters or contains invalid characters, a 12-hex-char SHA-256 digest is appended [private_gpt/server/mcp/mcp_service.py:40-55]().

```mermaid
graph TD
    A["Raw Tool Name & Server Name"] --> B["normalize_mcp_tool_name"]
    B --> C{Length <= 64 & Valid Chars?}
    C -- Yes --> D["mcp__<server>__<tool>"]
    C -- No --> E["Truncated + SHA-256 Suffix"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `private_gpt/server/mcp/mcp_service.py:30-56`

---

## 5. MCP Chat Interceptor & Token Refresh Events

The `McpRequestInterceptor` class in `private_gpt/server/chat/interceptors/mcp_interceptor.py` acts as a request loop interceptor, response loop interceptor, and tool execution interceptor [private_gpt/server/chat/interceptors/mcp_interceptor.py:113-118]().

### Token Refresh Event Flow

When OAuth tokens are refreshed during tool execution, internal payloads are carried across worker boundaries and emitted as Zylon-only events (`McpTokensRefreshedEvent` or `McpTokensRefreshFailedEvent`) [private_gpt/server/chat/interceptors/mcp_interceptor.py:46-61,124-142]().

```mermaid
graph TD
    sub1["McpRequestInterceptor"] --> sub2["McpService"]
    sub2 --> sub3["Token Refresh Triggered"]
    sub3 --> sub4{Success?}
    sub4 -- Yes --> sub5["McpTokensRefreshedEvent"]
    sub4 -- No --> sub6["McpTokensRefreshFailedEvent"]
    sub5 --> sub7["StreamingEventHandler / FilterZylonEventInterceptor"]
    sub6 --> sub7

    classDef default stroke:#000,fill:#fff;
```
Sources: `private_gpt/server/chat/interceptors/mcp_interceptor.py:46-143`, `private_gpt/events/models/_events.py:134-160`, `private_gpt/events/event_serializer.py:22-38`

---

## 6. Execution & Tool Scheduling Bridge

MCP tool executions are dispatched through `BaseToolScheduler` implementations (`LocalToolScheduler` or `CeleryToolScheduler`) [private_gpt/components/tools/tool_scheduler.py:49-207]() using `ToolExecutionRequest` and `ToolExecutionResponse` primitives [private_gpt/components/tools/remote_execution.py:47-112]().

```mermaid
graph TD
    A["Tool Execution Request"] --> B["LocalToolScheduler or CeleryToolScheduler"]
    B --> C["ToolExecutor"]
    C --> D["rebuild_tool_from_spec"]
    D --> E["McpClient.call_tool"]
    E --> F["ToolExecutionResponse"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `private_gpt/components/tools/tool_scheduler.py:49-188`, `private_gpt/components/tools/remote_execution.py:47-198`, `tests/server/mcp/test_mcp_service.py:99-115`

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/skills/models/skill_entities.py](private_gpt/components/skills/models/skill_entities.py)
- [private_gpt/components/skills/parser.py](private_gpt/components/skills/parser.py)
- [private_gpt/components/skills/validation.py](private_gpt/components/skills/validation.py)
- [private_gpt/components/tools/processors/anthropic_tool_translation_processor.py](private_gpt/components/tools/processors/anthropic_tool_translation_processor.py)
- [private_gpt/components/tools/processors/skill_management_processor.py](private_gpt/components/tools/processors/skill_management_processor.py)
- [private_gpt/server/chat/interceptors/skills_loop_interceptor.py](private_gpt/server/chat/interceptors/skills_loop_interceptor.py)
- [tests/components/skills/test_skill_parser.py](tests/components/skills/test_skill_parser.py)
- [tests/fixtures/skills/metadata-empty-key.md](tests/fixtures/skills/metadata-empty-key.md)
- [tests/fixtures/skills/metadata-invalid-value.md](tests/fixtures/skills/metadata-invalid-value.md)
- [tests/server/skills/test_skill_routes.py](tests/server/skills/test_skill_routes.py)

</details>



## Purpose and Scope

The Skills System provides a framework for parsing, validating, managing, and injecting modular capabilities ("skills") into PrivateGPT chat sessions. Skills consist of Markdown documents with structured YAML frontmatter (`SKILL.md`) defining tool access, metadata, and instructions. The system includes robust frontmatter parsing with legacy fallbacks, Pydantic-backed entity models, tool management processors that expand high-level skill requests into operational tools, and chat loop interceptors that track skill loading states and manage context injection across iterations.

---

## 1. Skill Parsing & Validation Engine

Skills are supplied as Markdown text containing YAML frontmatter delimited by `---` [private_gpt/components/skills/parser.py:13](). The parsing engine processes frontmatter metadata, supporting both strict YAML compliance and a resilient legacy frontmatter parser for unquoted fields containing colons or continuation lines [private_gpt/components/skills/parser.py:75-92, 109-134].

The core parsing and validation pipeline comprises:
- `parse_skill_markdown`: Extracts frontmatter and body text from the raw Markdown payload [private_gpt/components/skills/parser.py:75-106].
- `SkillFrontmatter`: A Pydantic model enforcing validation rules on skill slugs, descriptions, licenses, compatibility constraints, and `allowed-tools` [private_gpt/components/skills/parser.py:24-68].
- Metadata Normalization (`normalize_skill_metadata`): Validates user-defined key/value dictionaries, ensuring non-empty string keys and scalar-coercible values (strings, numbers, booleans) [private_gpt/components/skills/validation.py:1-17].
- Error Mapping: Translates Pydantic validation errors into domain-specific `SkillDomainError` codes such as `MISSING_FRONTMATTER`, `NAME_REQUIRED`, `NAME_INVALID_FORMAT`, and `METADATA_EMPTY_KEY` [private_gpt/components/skills/parser.py:137-163].

```mermaid
graph TD
    A["RawMarkdownInput"] --> B["parse_skill_markdown"]
    B --> C{{"YAML Frontmatter Match?"}}
    C -- No --> D["SkillDomainError: MISSING_FRONTMATTER"]
    C -- Yes --> E["yaml.safe_load or _parse_legacy_frontmatter"]
    E --> F["SkillFrontmatter.model_validate"]
    F -- ValidationError --> G["_pydantic_error_to_skill_error"]
    G --> H["SkillValidationErrors"]
    F -- Success --> I["ParsedSkillDocument"]

    style A fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```

*Sources: `private_gpt/components/skills/parser.py`, `private_gpt/components/skills/validation.py`*

---

## 2. Skill Entities & Data Models

The persistence and runtime representation of skills rely on typed Pydantic entities defined in `private_gpt/components/skills/models/skill_entities.py`. These models decouple raw storage formats from operational service abstractions:

- `SkillFrontmatter`: Mirrors frontmatter fields (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed_tools`) with strict string length constraints [private_gpt/components/skills/models/skill_entities.py:9-40].
- `SkillEntity`: Represents a top-level skill container, tracking its unique `id`, `collection`, `display_title`, `source` (`custom`, `anthropic`, `zylon`), `loading` mode (`eager`, `lazy`), and `readonly` status [private_gpt/components/skills/models/skill_entities.py:42-58].
- `SkillVersionEntity`: Links a specific version token and storage prefix to a parent skill and its parsed frontmatter [private_gpt/components/skills/models/skill_entities.py:59-66].
- `SkillVersionWithSkillEntity`: Combines parent `SkillEntity` metadata with a resolved `SkillVersionEntity` [private_gpt/components/skills/models/skill_entities.py:68-73].
- `SkillFilter`: A collection-scoped filter supporting optional whitelists of skill or version identifiers [private_gpt/components/skills/models/skill_entities.py:84-100].

```mermaid
graph TD
    SK["SkillEntity"] -->|Parent| SVE["SkillVersionEntity"]
    SVE -->|Contains| SF["SkillFrontmatter"]
    SKV["SkillVersionWithSkillEntity"] --> SK
    SKV --> SVE
    FLT["SkillFilter"] -->|Scopes by| CL["Collection Identifier"]
    FLT -->|Whitelists| WLS["skill_or_version_ids"]

    style SK fill:none,stroke:#000,stroke-width:2px
    style SVE fill:none,stroke:#000,stroke-width:2px
    style FLT fill:none,stroke:#000,stroke-width:2px
```

*Sources: `private_gpt/components/skills/models/skill_entities.py`*

---

## 3. Management Processor & Tool Pipeline

Skill execution is integrated into the tool pipeline through `SkillManagementProcessor` [private_gpt/components/tools/processors/skill_management_processor.py:28]. This singleton processor intercepts resolved chat requests to expand high-level skill requests into concrete runtime management tools.

The processor operates in two phases:
1. `_expand`: Scans request tools for the generic `skills` tool (`SKILLS_TOOL_NAME`) and expands it into discrete operational tools: `SKILL_LOAD_TOOL_NAME`, `SKILL_UNLOAD_TOOL_NAME`, and `SKILL_LIST_TOOL_NAME` [private_gpt/components/tools/processors/skill_management_processor.py:39-56].
2. `_build`: Instantiates `SkillManagementToolBuilder` using tenant collection boundaries extracted from request `SkillArtifact` contexts, constructing the specific tool definitions [private_gpt/components/tools/processors/skill_management_processor.py:57-120].

Additionally, `AnthropicToolTranslationProcessor` handles translation of Anthropic-specific date-versioned tool types (e.g., `web_search_20250305`, `bash_20250124`) into internal PrivateGPT tool specifications or client-executed pass-through tools [private_gpt/components/tools/processors/anthropic_tool_translation_processor.py:24-78].

```mermaid
graph TD
    REQ["ResolvedChatRequest"] --> SMP["SkillManagementProcessor.intercept"]
    SMP --> EXP["_expand: Replace SKILLS_TOOL_NAME"]
    EXP --> BLD["_build: Match Load/Unload/List Tools"]
    BLD --> MKB["_make_builder: Extract SkillArtifact"]
    MKB --> SMT["SkillManagementToolBuilder"]

    style REQ fill:none,stroke:#000,stroke-width:2px
    style SMP fill:none,stroke:#000,stroke-width:2px
    style SMT fill:none,stroke:#000,stroke-width:2px
```

*Sources: `private_gpt/components/tools/processors/skill_management_processor.py`, `private_gpt/components/tools/processors/anthropic_tool_translation_processor.py`*

---

## 4. Skill Visibility & Chat Loop Interceptors

During chat execution, `SkillsLoopInterceptor` monitors assistant tool calls and execution results across iteration checkpoints [private_gpt/server/chat/interceptors/skills_loop_interceptor.py:138-179]. 

Key responsibilities include:
- Scanning conversation history via `_resolve_skill_states` to identify active skills (where `load_skill` was invoked without a subsequent `unload_skill`) and evicted or unloaded skills (`to_remove`) [private_gpt/server/chat/interceptors/skills_loop_interceptor.py:138-153].
- Applying capacity limits (`maximum_loaded_skills`), automatically evicting the oldest loaded skill when limits are exceeded [private_gpt/server/chat/interceptors/skills_loop_interceptor.py:123-128].
- Intercepting request phases to inject resolved skill catalog layers, mount paths, and skill body contents into the chat interceptor context [private_gpt/server/chat/interceptors/skills_loop_interceptor.py:138-179].

*Sources: `private_gpt/server/chat/interceptors/skills_loop_interceptor.py`*

---

## 5. Skill REST Routes & Validation API

The skill endpoints provide management and validation surfaces over HTTP. For instance, the validation route (`/v1/skills/validate`) accepts multipart file uploads containing `SKILL.md` documents, collection identifiers, and loading hints [tests/server/skills/test_skill_routes.py:112-136]. 

If validation succeeds, the endpoint returns a structured response indicating validity, the parsed skill name, and description [tests/server/skills/test_skill_routes.py:131-136]. If validation fails due to missing frontmatter or invalid metadata, it returns structured domain error codes (`MISSING_FRONTMATTER`, `METADATA_EMPTY_KEY`, `METADATA_INVALID_VALUE`) while keeping tenant collection stores clean [tests/server/skills/test_skill_routes.py:139-208].

*Sources: `tests/server/skills/test_skill_routes.py`*

---

# Page: Background Workers & Queues

# Background Workers & Queues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [private_gpt/arq/enqueue.py](private_gpt/arq/enqueue.py)
- [private_gpt/arq/liveness.py](private_gpt/arq/liveness.py)
- [private_gpt/arq/runner.py](private_gpt/arq/runner.py)
- [private_gpt/arq/settings.py](private_gpt/arq/settings.py)
- [private_gpt/celery/base.py](private_gpt/celery/base.py)
- [scripts/ingest_folder.py](scripts/ingest_folder.py)
- [scripts/set_version.py](scripts/set_version.py)
- [tests/arq/test_enqueue.py](tests/arq/test_enqueue.py)
- [tests/arq/test_liveness.py](tests/arq/test_liveness.py)
- [tests/arq/test_runner.py](tests/arq/test_runner.py)
- [tests/events/interceptors/test_ping_event_interceptor.py](tests/events/interceptors/test_ping_event_interceptor.py)

</details>



This page provides an overview of the asynchronous execution infrastructure within privateGPT. The system relies on two primary task runner frameworks—**Celery** and **Arq**—backed by message brokers and storage providers to handle long-running operations like document ingestion, tool scheduling, and iterative chat execution.

For detailed technical specifications, configuration options, and deep dives into each subsystem, refer to the child pages:
- [Celery Task Infrastructure](#7.1)
- [Arq Runtime](#7.2)
- [Message Broker & Storage Backends](#7.3)

---

## Architecture Overview

PrivateGPT segregates background tasks by workload characteristics. Lightweight, low-latency stateful operations (such as chat start and resume tasks) are managed by an Arq runtime over Redis, while robust task graphs and worker queues (such as tool execution or bulk processing) use Celery.

```mermaid
graph TD
    API["API Layer / Client"] -->|Enqueue Async Chat| ArqEnqueue[private_gpt/arq/enqueue.py]
    API -->|Dispatch Celery Task| CeleryBase[private_gpt/celery/base.py]
    
    subgraph ArqInfrastructure ["Arq Runtime"]
        ArqEnqueue --> Redis[(Redis Database)]
        Redis --> HeartbeatWorker[private_gpt/arq/liveness.py:HeartbeatWorker]
        HeartbeatWorker --> ArqRunner[private_gpt/arq/runner.py:run_arq_worker]
    end

    subgraph CeleryInfrastructure ["Celery Task Infrastructure"]
        CeleryBase --> CeleryWorker[Makefile:celery-worker]
        CeleryWorker --> BackgroundTask[private_gpt/celery/base.py:_BackgroundTask]
    end
```
Sources: [private_gpt/arq/enqueue.py:72-108](), [private_gpt/arq/runner.py:75-181](), [private_gpt/arq/liveness.py:81-194](), [private_gpt/celery/base.py:126-208](), [Makefile:110-138]()

---

## 7.1 Celery Task Infrastructure

Celery handles robust, stateless or stateful task queues used heavily across tools and worker endpoints. Tasks inherit from the abstract base class `_BackgroundTask` defined in [private_gpt/celery/base.py:126-208](), providing built-in controlled retries, failure tracking via `RedisFailureRetryTracker`, and automated memory cleanup.

Workers can be spun up using make targets such as `celery-worker` or `tools-worker` [Makefile:116-138](). To prevent memory bloat during prolonged execution of heavy LLM pipelines, workers periodically invoke `release_unused_worker_memory()` which triggers garbage collection and `malloc_trim` on POSIX systems [private_gpt/celery/base.py:33-47]().

For details, see [Celery Task Infrastructure](#7.1).

Sources: [private_gpt/celery/base.py:33-208](), [Makefile:116-138]()

---

## 7.2 Arq Runtime

The Arq runtime provides an asynchronous task queue built directly on top of Redis connections, optimized for handling concurrent chat sessions and asynchronous request pipelines. Jobs are dispatched using `enqueue_job` in [private_gpt/arq/enqueue.py:72-108]() which handles Redis pool reuse and route publishing.

Workers run via `run_arq_worker` [private_gpt/arq/runner.py:75-181]() utilizing `HeartbeatWorker` [private_gpt/arq/liveness.py:81-194]() to maintain native health checks, lease management, and recovery of stale in-progress jobs. 

```mermaid
graph TD
    ClientReq["Client Request"] -->|enqueue_job| EnqueueMod[private_gpt/arq/enqueue.py]
    EnqueueMod --> RedisPool[(Redis Pool)]
    RedisPool --> WorkerLoop[private_gpt/arq/runner.py:run_arq_worker]
    WorkerLoop --> Heartbeat[private_gpt/arq/liveness.py:HeartbeatWorker]
    Heartbeat --> TaskExec["Execute Chat / Resume Task"]
```
Sources: [private_gpt/arq/enqueue.py:72-108](), [private_gpt/arq/runner.py:75-181](), [private_gpt/arq/liveness.py:81-194]()

For details, see [Arq Runtime](#7.2).

---

## 7.3 Message Broker & Storage Backends

Both Celery and Arq rely on Redis and message broker layers for queueing, state persistence, and pub/sub routing. Redis connection parameters and database offset calculations are centralized in modules like `private_gpt/arq/settings.py`, which shifts ARQ databases to higher index ranges to prevent collisions with cache or broker layers.

Object storage options (such as S3, SMB) and SQLite clients support persistent artifacts, document collections, and state management across worker boundaries.

For details, see [Message Broker & Storage Backends](#7.3).

Sources: [private_gpt/arq/settings.py:1-51]()

---

# Page: Celery Task Infrastructure

# Celery Task Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [private_gpt/celery/base.py](private_gpt/celery/base.py)
- [private_gpt/celery/result.py](private_gpt/celery/result.py)
- [private_gpt/celery/task_helper.py](private_gpt/celery/task_helper.py)
- [private_gpt/celery/tasks/ingestion/__init__.py](private_gpt/celery/tasks/ingestion/__init__.py)
- [private_gpt/components/chat/processors/chat_history/multimodality/multimodality_preprocessor.py](private_gpt/components/chat/processors/chat_history/multimodality/multimodality_preprocessor.py)
- [private_gpt/server/chat/interceptors/multimodal_interceptor.py](private_gpt/server/chat/interceptors/multimodal_interceptor.py)
- [scripts/ingest_folder.py](scripts/ingest_folder.py)
- [scripts/set_version.py](scripts/set_version.py)
- [tests/celery/test_result.py](tests/celery/test_result.py)
- [tests/celery/test_task_registry.py](tests/celery/test_task_registry.py)
- [tests/components/ingestion/test_ingestion_scheduler.py](tests/components/ingestion/test_ingestion_scheduler.py)
- [tests/components/multimodality/test_multimodality.py](tests/components/multimodality/test_multimodality.py)
- [tests/components/tools/test_tool_scheduler.py](tests/components/tools/test_tool_scheduler.py)
- [tests/events/interceptors/test_ping_event_interceptor.py](tests/events/interceptors/test_ping_event_interceptor.py)

</details>



## Purpose and Scope

The Celery Task Infrastructure provides asynchronous and distributed background execution capabilities within PrivateGPT. It handles offloading intensive operations such as tool execution and ingestion tasks to background workers, tracking task lifecycles, managing retries, and maintaining worker health and memory efficiency. This page details the core abstractions (`_BackgroundTask`), retry tracking mechanisms, broker/backend communication, memory management, and worker configurations.

Sources:
- `private_gpt/celery/base.py:1-208`
- `private_gpt/celery/result.py:1-32`

---

## Task Infrastructure Core: `_BackgroundTask` & Retries

At the core of PrivateGPT's Celery integration is the abstract base task class `_BackgroundTask`, which extends Celery's native `Task` class (`celery.app.task.Task`) to introduce fine-grained control over execution lifecycles, controlled retries, and failure tracking.

```
+-----------------------------------------------------------------------+
|                      Task Execution & Interception                    |
|                                                                       |
|   HTTP/API or Scheduler                                               |
|           |                                                           |
|           v (Dispatches Task)                                         |
|   [celery.app.task.Task] ---> private_gpt.celery.base._BackgroundTask |
|                                   |                                   |
|       +---------------------------+---------------------------+       |
|       |                                                       |       |
|       v                                                       v       |
| [is_controlled_retry()]                         [RedisFailureRetryTracker]
|       |                                                       |       |
|       v                                                       v       |
| Executes controlled retry                      Increments redis failure key
| with max_controlled_retries                    Checks max_failure_retries
+-----------------------------------------------------------------------+
```
Sources:
- `private_gpt/celery/base.py:126-208`

### Controlled vs. Failure Retries

`_BackgroundTask` distinguishes between two retry pathways:
1. **Controlled Retries**: Explicit retries managed via task state or standard Celery retry logic (`max_controlled_retries = 10`, `default_retry_delay = 20`, `retry_backoff = True`) [private_gpt/celery/base.py:136-139]().
2. **Failure Retries**: Unhandled execution errors tracked externally when `acks_late` is enabled, governed by `RedisFailureRetryTracker` [private_gpt/celery/base.py:49-105, 140-141]().

### `RedisFailureRetryTracker`

When `acks_late` is active, failure tracking is delegated to `RedisFailureRetryTracker` (`private_gpt/celery/base.py:49`), which utilizes Redis backend client pipelines to increment, decrement, and expire failure counts per task identifier (`REDIS_FAILURE_RETRIES_PREFIX`, expiry set to `86400` seconds) [private_gpt/celery/base.py:29-30, 71-82](). If `max_failure_retries` (`3`) is exceeded, `_BackgroundTask` invokes `handle_max_failure_retries_exceeded`, cleaning up the tracker key and raising `MaxFailureRetriesExceeded` [private_gpt/celery/base.py:141, 168-181]() [private_gpt/celery/base.py:120-123]().

Sources:
- `private_gpt/celery/base.py:33-124`
- `private_gpt/celery/base.py:126-208`

---

## Stateful vs. Stateless Tasks & Worker Architecture

PrivateGPT categorizes Celery workers and tasks by state management and application responsibility. 

```
+-----------------------------------------------------------------------+
|                   Worker Topology & Task Routing                      |
|                                                                       |
|  [Makefile: celery-worker] ---> PGPT_CELERY_QUEUES="tools"            |
|                                 PGPT_CELERY_TASK_PACKAGES=...         |
|                                 private_gpt.celery.tasks.tools        |
|                                                                       |
|  [Makefile: tools-worker]  ---> PGPT_STATEFUL_WORKER_TYPE="tools"     |
|                                 PGPT_WORKER_WARM_PROFILE="tools"      |
|                                                                       |
|           |                                                           |
|           v                                                           |
|    Celery Broker (Redis/RabbitMQ)                                     |
|           |                                                           |
|           v                                                           |
|    _BackgroundTask Subclasses (e.g., tool_run_task)                     |
+-----------------------------------------------------------------------+
```
Sources:
- `Makefile:116-139`

### Worker Entrypoints and Profiles

Workers are launched via `scripts/worker_entrypoint` wrapped by Makefile targets [Makefile:110-138](). Environment variables configure the worker behavior:
- `PGPT_WORKER_MODE=celery`: Sets the runtime worker harness [Makefile:110]()
- `PGPT_CELERY_QUEUES`: Specifies consumed queues (e.g., `tools`) [Makefile:134]()
- `PGPT_CELERY_TASK_PACKAGES`: Registers task modules (e.g., `private_gpt.celery.tasks.tools`) [Makefile:135]()
- `PGPT_STATEFUL_WORKER_TYPE` and `PGPT_WORKER_WARM_PROFILE`: Configure stateful warm-up profiles for dependency injection and component initialization [Makefile:136-137]()

Sources:
- `Makefile:110-139`

---

## Broker/Backend Configuration & Result Polling

Celery integrates with message brokers (such as Redis or RabbitMQ) and results backends to coordinate task dispatch and retrieve execution outcomes.

### Result Synchronization (`wait_for_celery_result`)

When synchronous components (such as `CeleryToolScheduler` or `CeleryIngestionScheduler`) dispatch tasks and require immediate outcomes, they poll Celery’s `AsyncResult` handle using `wait_for_celery_result` (`private_gpt/celery/result.py:12`) [tests/components/tools/test_tool_scheduler.py:58-103]() [tests/components/ingestion/test_ingestion_scheduler.py:74-176]().

```python
def wait_for_celery_result(
    result: AsyncResult[Any],
    timeout: float | None = None,
    poll_interval: float = 0.1,
) -> Any: ...
```
[private_gpt/celery/result.py:12-16]()

The polling loop checks `result.ready()` with a sliding deadline, sleeping for `poll_interval` (`0.1` seconds) until completion [private_gpt/celery/result.py:17-28](). If the task fails (`result.failed()`), the stored exception is re-raised; if the deadline elapses, a `CeleryTimeoutError` is raised [private_gpt/celery/result.py:29-31] [tests/celery/test_result.py:37-46]().

Sources:
- `private_gpt/celery/result.py:1-32`
- `tests/celery/test_result.py:1-47`

---

## Worker Memory Management

To prevent memory leaks during long-running worker operations (such as document embedding conversions and iterative LLM processing), background workers periodically execute memory release routines.

```
+-----------------------------------------------------------------------+
|                    Memory Trimming Routine                            |
|                                                                       |
|   release_unused_worker_memory()                                      |
|          |                                                            |
|          v                                                            |
|    gc.collect() (Python object garbage collection)                    |
|          |                                                            |
|          v                                                            |
|    OS Check (os.name == "posix")                                      |
|          |                                                            |
|          v                                                            |
|    ctypes.CDLL(None).malloc_trim(0)                                   |
|    (Relinquishes free heap pages back to the OS)                      |
+-----------------------------------------------------------------------+
```
Sources:
- `private_gpt/celery/base.py:33-47`

`release_unused_worker_memory` performs two actions:
1. Invokes Python's garbage collector (`gc.collect()`) to clear cyclic references and unreachable objects [private_gpt/celery/base.py:35]().
2. On POSIX systems, loads the standard C library via `ctypes.CDLL(None)` and executes `malloc_trim(0)` to force the release of unused heap memory back to the operating system [private_gpt/celery/base.py:36-46]().

Sources:
- `private_gpt/celery/base.py:33-47`

---

# Page: Arq Runtime

# Arq Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/arq/enqueue.py](private_gpt/arq/enqueue.py)
- [private_gpt/arq/healthcheck.py](private_gpt/arq/healthcheck.py)
- [private_gpt/arq/leases.py](private_gpt/arq/leases.py)
- [private_gpt/arq/liveness.py](private_gpt/arq/liveness.py)
- [private_gpt/arq/routing.py](private_gpt/arq/routing.py)
- [private_gpt/arq/runner.py](private_gpt/arq/runner.py)
- [private_gpt/arq/settings.py](private_gpt/arq/settings.py)
- [private_gpt/arq/tasks/chat/resume.py](private_gpt/arq/tasks/chat/resume.py)
- [private_gpt/arq/tasks/chat/start.py](private_gpt/arq/tasks/chat/start.py)
- [tests/arq/tasks/chat/test_start.py](tests/arq/tasks/chat/test_start.py)
- [tests/arq/test_enqueue.py](tests/arq/test_enqueue.py)
- [tests/arq/test_healthcheck.py](tests/arq/test_healthcheck.py)
- [tests/arq/test_liveness.py](tests/arq/test_liveness.py)
- [tests/arq/test_routing.py](tests/arq/test_routing.py)
- [tests/arq/test_runner.py](tests/arq/test_runner.py)

</details>



## Purpose and Scope

The Arq Runtime subsystem provides the asynchronous background task infrastructure for stateful chat operations in PrivateGPT. Built on top of `arq` (an async job queue backed by Redis), it manages the end-to-end lifecycle of long-running chat sessions, tool execution timeouts, callbacks, and resumable execution iterations. This page details job enqueueing, the worker runner architecture, task routing, lease-based worker liveness, healthchecks, and the specific chat start and resume tasks.

---

## 1. Arq Configuration & Redis Settings

The Arq runtime connects to Redis using isolated database indices and connection parameters derived from the application settings. 

The queue namespace is prefixed to prevent collision with other Redis workloads, defining a base prefix `private_gpt:arq:queue` [private_gpt/arq/settings.py:9-13](). Redis connection factories establish connection pools with exponential backoff and retry policies:
* `get_redis_settings()`: Translates application settings into an `arq.connections.RedisSettings` instance, shifting the configured Redis database index by `+8` to isolate background queues [private_gpt/arq/settings.py:16-34]().
* `get_healthcheck_redis_settings()`: Configures tight timeouts (`conn_timeout=1`) and single retries for probing liveness [private_gpt/arq/settings.py:37-44]().
* `get_control_redis_settings()`: Allocates control connections targeting database index `0` [private_gpt/arq/settings.py:47-51]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["get_redis_settings()"] --> B["RedisSettings"]
        C["get_healthcheck_redis_settings()"] --> D["RedisSettings (Fast-fail)"]
        E["get_control_redis_settings()"] --> F["RedisSettings (DB 0)"]
    end

    subgraph "Redis Backend"
        B --> G["Redis DB (settings.redis.database + 8)"]
        D --> H["Redis DB (Health Check)"]
        F --> I["Redis DB 0 (Control)"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```

Sources: `private_gpt/arq/settings.py`

---

## 2. Job Enqueueing & Routing

Job dispatching is managed by `enqueue_job()`, which handles pool caching across event loops, route publishing throttling, and job payload serialization [private_gpt/arq/enqueue.py:72-108]().

* **Event Loop Pool Management**: `_get_pool()` maintains a cache of `ArqRedis` connection pools keyed by the running asyncio event loop, automatically pruning pools tied to closed event loops [private_gpt/arq/enqueue.py:29-37]().
* **Throttled Route Publishing**: Before dispatching a job, `_publish_route_throttled()` ensures that the worker route registration is published to Redis, caching route publishes for a default TTL of 60 seconds (`_ROUTE_REFRESH_SECONDS`) to avoid redundant round-trips [private_gpt/arq/enqueue.py:40-52]().
* **Job Cancellation & Aborting**: `abort_job()` allows cancelling active or queued jobs by wrapping Arq's `Job.abort()` method, optionally awaiting confirmation or spawning the abort request asynchronously [private_gpt/arq/enqueue.py:135-157]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        J["enqueue_job()"] --> K["_get_pool()"]
        J --> L["_publish_route_throttled()"]
        L --> M["publish_route()"]
        J --> N["ArqRedis.enqueue_job()"]
        O["abort_job()"] --> P["_abort_job()"]
        P --> Q["Job.abort()"]
    end

    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
    style L fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style N fill:none,stroke:#000,stroke-width:2px
    style O fill:none,stroke:#000,stroke-width:2px
    style P fill:none,stroke:#000,stroke-width:2px
    style Q fill:none,stroke:#000,stroke-width:2px
```

Sources: `private_gpt/arq/enqueue.py`

---

## 3. Worker Runner & Lifecycle

The worker process runner is initialized via `run_arq_worker()` in `private_gpt/arq/runner.py` [private_gpt/arq/runner.py:75-181](). It configures and executes the background worker alongside a companion Uvicorn healthcheck FastAPI application.

* **Concurrency & Defaults**: `_default_concurrency()` calculates worker concurrency based on available CPU cores rounded down to the nearest power of two [private_gpt/arq/runner.py:25-30]().
* **Task Packages Autodiscovery**: Task modules are loaded dynamically from environment variables configured via `PGPT_ARQ_TASK_PACKAGES` [private_gpt/arq/runner.py:32-39]().
* **Process Supervision**: If `API_ENABLED` is true, `run_arq_worker()` spawns a Uvicorn subprocess hosting `private_gpt.arq.healthcheck:app` on `API_PORT`, managing graceful termination via `SIGTERM` and `SIGINT` signal handlers [private_gpt/arq/runner.py:90-131]().
* **Worker Loop**: Instantiates `HeartbeatWorker` with configured timeouts, retry limits (`max_tries=1`, `retry_jobs=False`), and poll delays (`_poll_delay()`), running via `worker.async_run()` [private_gpt/arq/runner.py:133-177]().

Sources: `private_gpt/arq/runner.py`

---

## 4. Liveness, Leases & Atomic Claims

Worker liveness, job ownership, and recovery of orphaned tasks are handled in `private_gpt/arq/liveness.py` and `private_gpt/arq/leases.py` [private_gpt/arq/liveness.py:1-317], [private_gpt/arq/leases.py:1-48]().

* **HeartbeatWorker**: Extends Arq's base `Worker` class to record native pod health keys and renew worker leases periodically via `_renew_worker_lease()` [private_gpt/arq/liveness.py:81-96]().
* **Atomic Job Claims**: `HeartbeatWorker.start_jobs()` claims jobs atomically using Redis multi-exec pipelines (`WATCH`, `EXISTS`, `PSETEX`), tagging the in-progress lock with an encoded worker identity (`encode_in_progress_owner()`) rather than legacy binary flags [private_gpt/arq/liveness.py:97-154]().
* **Stale Lock Recovery**: `_recover_stale_in_progress_jobs()` inspects queued jobs whose execution scores have elapsed and checks whether the owning worker's lease key (`worker_lease_key()`) is missing. If the owning worker has died, the stale lock is safely reclaimed using an atomic Lua script (`_RELEASE_STALE_LOCK`) [private_gpt/arq/liveness.py:30-43], [private_gpt/arq/liveness.py:169-194]().
* **Readiness Probes**: Worker startup records liveness by touching a temporary readiness file (`READINESS_FILE = Path("/tmp/arq_ready")`), which is verified by `worker_is_ready()` [private_gpt/arq/liveness.py:27], [private_gpt/arq/liveness.py:69-78]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        RW["HeartbeatWorker.start_jobs()"] --> CK["_unclaimed()"]
        CK --> PL["Redis Pipeline (WATCH/EXISTS)"]
        PL --> CL["PSETEX (in_progress_key + worker_id)"]
        SR["HeartbeatWorker._recover_stale_in_progress_jobs()"] --> ZS["Redis zrangebyscore()"]
        ZS --> LK["Check worker_lease_key()"]
        LK --> RA["_RELEASE_STALE_LOCK (Lua Script)"]
    end

    style RW fill:none,stroke:#000,stroke-width:2px
    style CK fill:none,stroke:#000,stroke-width:2px
    style PL fill:none,stroke:#000,stroke-width:2px
    style CL fill:none,stroke:#000,stroke-width:2px
    style SR fill:none,stroke:#000,stroke-width:2px
    style ZS fill:none,stroke:#000,stroke-width:2px
    style LK fill:none,stroke:#000,stroke-width:2px
    style RA fill:none,stroke:#000,stroke-width:2px
```

Sources: `private_gpt/arq/liveness.py`, `private_gpt/arq/leases.py`

---

## 5. Healthcheck Subsystem

The auxiliary healthcheck service (`private_gpt/arq/healthcheck.py`) runs as a FastAPI application alongside the Arq worker process to expose worker status and queue metrics [private_gpt/arq/healthcheck.py:1-328].

* **`probe_worker_state()`**: Queries Redis using `get_healthcheck_redis_settings()`, fetches the native Arq health check key (`arq_health_check_key()`), parses health metrics using `parse_arq_health()`, and inspects due/stale jobs via `inspect_due_jobs()` [private_gpt/arq/healthcheck.py:126-223]().
* **Health Parsing Pattern**: `_ARQ_HEALTH_PATTERN` extracts operational counters from Arq health strings (completed, failed, retried, ongoing, queued) [private_gpt/arq/healthcheck.py:40-46], [private_gpt/arq/healthcheck.py:117-124]().
* **Route Validation**: `validate_worker_route_settings()` cross-checks the worker type and queue configuration against expected scheduler mappings to catch misconfigurations early [private_gpt/arq/healthcheck.py:98-115]().

Sources: `private_gpt/arq/healthcheck.py`

---

## 6. Chat Tasks: Start & Resume

Background chat execution is driven by specific Arq task handlers defined under `private_gpt/arq/tasks/chat/`. These tasks bridge HTTP chat request dispatching to the asynchronous chat engine.

* **`start_chat_job`**: Registered under `private_gpt.chat.start` (`START_CHAT_TASK_NAME`), this task reinstalls execution context snapshots (`reinstall()`) and invokes `ChatService.build_async_engine().execute_scheduled_start()` [private_gpt/arq/tasks/chat/start.py:48-76]().
* **`resume_iteration_job`**: Registered under `private_gpt.chat.resume_iteration` (`RESUME_ITERATION_TASK_NAME`), it resumes iterative graph execution from a persisted checkpoint [private_gpt/arq/tasks/chat/resume.py:203-222]().
* **`tool_resume_job` & `tool_timeout_job`**: Handle asynchronous tool callbacks and execution timeout limits respectively, allowing long-running tool executions to report outcomes or trigger failure modes cleanly [private_gpt/arq/tasks/chat/resume.py:180-225]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Client HTTP Chat Request"] --> B["Chat API Endpoint"]
    end

    subgraph "Code Entity Space"
        B --> C["enqueue_start_chat_job()"]
        C --> D["enqueue_job() (START_CHAT_TASK_NAME)"]
        D --> E["Redis Queue"]
        E --> F["HeartbeatWorker"]
        F --> G["start_chat_job()"]
        G --> H["AsyncChatEngine.execute_scheduled_start()"]
        H --> I["resume_iteration_job() / tool_resume_job()"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```

Sources: `private_gpt/arq/tasks/chat/start.py`, `private_gpt/arq/tasks/chat/resume.py`

---

# Page: Message Broker & Storage Backends

# Message Broker & Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [private_gpt/__init__.py](private_gpt/__init__.py)
- [private_gpt/components/broker/blocking_publisher.py](private_gpt/components/broker/blocking_publisher.py)
- [private_gpt/components/broker/broker_component.py](private_gpt/components/broker/broker_component.py)
- [private_gpt/components/storage/object_storage.py](private_gpt/components/storage/object_storage.py)
- [private_gpt/components/storage/s3_helper.py](private_gpt/components/storage/s3_helper.py)
- [private_gpt/constants.py](private_gpt/constants.py)
- [private_gpt/paths.py](private_gpt/paths.py)
- [private_gpt/server/chat/interceptors/configure_tool_execution_interceptor.py](private_gpt/server/chat/interceptors/configure_tool_execution_interceptor.py)
- [tests/components/storage/test_s3_helper.py](tests/components/storage/test_s3_helper.py)

</details>



## Purpose and Scope
This page details the implementation of message brokers and persistent storage backends within PrivateGPT. It covers the RabbitMQ broker integration (`BrokerComponent` and `BlockingPublisher`), the abstraction layer for object storage (`ObjectStorage`), and concrete storage drivers including S3-compatible cloud storage (`S3Helper`, `S3ObjectStorage`) and local filesystem storage (`LocalObjectStorage`).

---

## 1. RabbitMQ Message Broker & Blocking Publisher

PrivateGPT utilizes RabbitMQ as an external messaging backbone for asynchronous task distribution and result publishing. Because libraries like `pika` are not thread-safe, PrivateGPT implements a dedicated background thread publisher (`BlockingPublisher`) wrapped by an injector-managed component (`BrokerComponent`).

### Key Classes & Implementation

- **`PublishJob`**: A `NamedTuple` representing an individual publishing payload containing an `exchange`, `routing_key`, and `body` bytes (`[private_gpt/components/broker/blocking_publisher.py:16-20]()`).
- **`BlockingPublisher`**: Inherits from `threading.Thread` and manages a single-threaded blocking connection to RabbitMQ (`[private_gpt/components/broker/blocking_publisher.py:22-132]()`). It maintains an internal `queue.Queue[PublishJob]` (`[private_gpt/components/broker/blocking_publisher.py:40]()`) and uses exponential retry logic via `retry(AMQPConnectionError)` decorators (`[private_gpt/components/broker/blocking_publisher.py:48-54]()`) to guarantee connection resilience.
- **`BrokerInstanceRegistry`**: Manages singleton or mode-specific instances of `BlockingPublisher` using thread locks and integrates with application lifecycle hooks via `atexit.register` (`[private_gpt/components/broker/broker_component.py:35-72]()`).
- **`BrokerComponent`**: A singleton component injected across services that exposes `.publish()`, `.join()`, and `.close()` methods (`[private_gpt/components/broker/broker_component.py:75-102]()`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        BC["BrokerComponent"] --> BIR["BrokerInstanceRegistry"]
        BIR --> BP["BlockingPublisher (Thread)"]
        BP --> PJ["PublishJob NamedTuple"]
        BP --> PC["pika.BlockingConnection"]
        PC --> EX["AMQP Exchange (topic)"]
    end
    subtext ["Natural Language Space"]
        BC -->|"Injects Broker"| BIR
        BIR -->|"Spawns/Retrieves"| BP
        BP -->|"Queues & Publishes"| PJ
        PJ -->|"Sends over"| PC
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

*Figure 1: RabbitMQ Publisher Component and Thread Architecture.*

### Sources
- `private_gpt/components/broker/broker_component.py`
- `private_gpt/components/broker/blocking_publisher.py`

---

## 2. Object Storage Backends

PrivateGPT provides a unified object storage abstraction layer (`ObjectStorage`) to handle file bundles, raw binary read/writes, listing, and file metadata (`FileInfo`) across different storage tiers.

### Abstract Base and Local Storage

- **`ObjectStorage`**: An abstract base class (`abc.ABC`) defining asynchronous methods for object management, such as `write_bundle()`, `read_file()`, `write_file()`, `stat_file()`, and `delete_file()` (`[private_gpt/components/storage/object_storage.py:20-60]()`).
- **`LocalObjectStorage`**: A filesystem-backed implementation of `ObjectStorage` that offloads synchronous file operations (`_write_bundle_sync`, `_read_file_sync`, etc.) to worker threads via `anyio.to_thread.run_sync` (`[private_gpt/components/storage/object_storage.py:62-177]()`). It uses `python-magic` to resolve MIME types and `hashlib.md5` to compute entity tags (`[private_gpt/components/storage/object_storage.py:121-127]()`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        OS["ObjectStorage (ABC)"] --> LOS["LocalObjectStorage"]
        OS --> SOS["S3ObjectStorage"]
        SOS --> S3H["S3Helper"]
        LOS --> AIO["anyio.to_thread.run_sync"]
    end
    subtext ["Natural Language Space"]
        OS -->|"Abstract Interface"| LOS
        OS -->|"Cloud Driver"| SOS
        SOS -->|"Delegates to boto3/aiobotocore"| S3H
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

*Figure 2: Object Storage Class Hierarchy and Execution Delegation.*

### Sources
- `private_gpt/components/storage/object_storage.py`
- `private_gpt/components/storage/models.py`

---

## 3. S3-Compatible Object Storage & S3Helper

Cloud object storage is supported via `S3ObjectStorage`, which wraps `S3Helper` (`[private_gpt/components/storage/object_storage.py:179-278]`, `[private_gpt/components/storage/s3_helper.py:39-393]()`).

### Implementation Details

- **`S3Helper`**: A singleton helper managing both synchronous (`boto3`) and asynchronous (`aiobotocore`) S3 clients (`[private_gpt/components/storage/s3_helper.py:39-85]()`).
- **Timeouts and Configuration**: Clients are instantiated with explicit `connect_timeout_seconds` and `read_timeout_seconds` parameters from `S3Settings` (`[private_gpt/components/storage/s3_helper.py:76-79]`, `[private_gpt/components/storage/s3_helper.py:95-98]()`).
- **Metadata Encoding**: Non-ASCII filenames (e.g., Unicode strings) are URL-encoded via `_encode_metadata_value()` to comply with HTTP header constraints (`[private_gpt/components/storage/s3_helper.py:34-35]`, `[private_gpt/components/storage/s3_helper.py:166]()`).
- **Event Hook Registration**: `_remove_expect_header()` is registered on `before-call.s3.PutObject` events to strip `Expect: 100-continue` headers, ensuring compatibility with S3 gateways that reject them (`[private_gpt/components/storage/s3_helper.py:30-32]`, `[private_gpt/components/storage/s3_helper.py:81-84]()`).
- **Off-Thread Session Warming**: `_warm_async_session()` initializes `aiobotocore` sessions on background threads to prevent event loop blocking during initial paginator creation (`[private_gpt/components/storage/s3_helper.py:101-123]()`).

### Sources
- `private_gpt/components/storage/s3_helper.py`
- `tests/components/storage/test_s3_helper.py`

---

# Page: Workbench UI

# 8. Workbench UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/docs/assets/claude_cowork_privategpt.png](fern/docs/assets/claude_cowork_privategpt.png)
- [fern/docs/assets/ms_excel_claude_privategpt.png](fern/docs/assets/ms_excel_claude_privategpt.png)
- [fern/docs/assets/ms_word_claude_privategpt.png](fern/docs/assets/ms_word_claude_privategpt.png)
- [fern/docs/assets/n8n_privategpt.png](fern/docs/assets/n8n_privategpt.png)
- [fern/docs/assets/opencode_privategpt.png](fern/docs/assets/opencode_privategpt.png)
- [fern/docs/assets/privategpt_banner.png](fern/docs/assets/privategpt_banner.png)
- [fern/docs/assets/privategpt_workbench.png](fern/docs/assets/privategpt_workbench.png)
- [fern/docs/assets/ui.png](fern/docs/assets/ui.png)
- [fern/docs/assets/zylon_banner.png](fern/docs/assets/zylon_banner.png)
- [fern/docs/pages/index.mdx](fern/docs/pages/index.mdx)
- [ui/docs/SOURCE_OF_TRUTH.md](ui/docs/SOURCE_OF_TRUTH.md)
- [ui/favicon.ico](ui/favicon.ico)
- [ui/index.html](ui/index.html)
- [ui/references/logo-privategpt-wordmark-dark-transparent.svg](ui/references/logo-privategpt-wordmark-dark-transparent.svg)
- [ui/references/logo-privategpt-wordmark-white-transparent.svg](ui/references/logo-privategpt-wordmark-white-transparent.svg)

</details>



The built-in workbench UI serves as a single-page interface for interacting with PrivateGPT's REST endpoints, testing agentic RAG, code execution, tools, and model discovery. It is delivered directly from the backend via the `/ui` route and relies on `ui/index.html` [ui/docs/SOURCE_OF_TRUTH.md:5-7](). 

This page is a parent overview. For deep technical details on layout, state management, and endpoint contracts, refer to the child pages:
- [UI Architecture & Source of Truth](#8.1)
- [UI ↔ API Contract](#8.2)

---

## Architecture and Big Picture

The workbench operates entirely in the browser as a single-page application built directly in `ui/index.html` [ui/docs/SOURCE_OF_TRUTH.md:5-7](). It communicates with the FastAPI application layer by issuing requests to the Claude-compatible `/v1` endpoints and file handling services. All product requirements, visual styling rules, and state conventions are governed by documentation located under `ui/docs/` [ui/docs/SOURCE_OF_TRUTH.md:34-43]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Interaction"] --> B["Workbench Interface"]
    B --> C["Chat & Tool Execution"]
    C --> D["Code Sandbox & Files"]
  end

  subgraph "Code Entity Space"
    B --> E["ui/index.html"]
    C --> F["POST /v1/messages"]
    D --> G["POST /v1/files"]
    E --> H["ui/docs/SOURCE_OF_TRUTH.md"]
  end

  style E fill:#fff,stroke:#000,stroke-width:1px
  style F fill:#fff,stroke:#000,stroke-width:1px
  style G fill:#fff,stroke:#000,stroke-width:1px
  style H fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Workbench UI mapping from user interaction space to runtime files and API route entities.*

Sources: `ui/docs/SOURCE_OF_TRUTH.md:5-43()`, `ui/index.html:1-50()`

---

## 8.1 UI Architecture & Source of Truth

For detailed documentation on the DOM layout, CSS custom properties, reactive state containers, and documentation rules, see [UI Architecture & Source of Truth](#8.1).

The runtime implementation of the workbench is restricted to a single file, `ui/index.html` [ui/docs/SOURCE_OF_TRUTH.md:5-7](). State handling manages onboarding flows (`state.onboarding`), runtime appearance variables (`state.uiAppearance`), collection scoping via settings (`state.context.documents.defaultCollection`), and URL hash synchronization (`syncHash()` / `restoreFromHash()`) [ui/docs/SOURCE_OF_TRUTH.md:48-57](). Authoritative schema definitions are derived directly from the Fern-generated OpenAPI specification at `fern/openapi/openapi.json` rather than a local duplicate [ui/docs/SOURCE_OF_TRUTH.md:24-32]().

```mermaid
graph LR
  subgraph "State & Layout Space"
    U["Hash Navigation"] --> S["state.uiAppearance"]
    S --> O["state.onboarding"]
    O --> C["state.context.documents.defaultCollection"]
  end

  subgraph "Code Entity Space"
    U --> I["ui/index.html"]
    S --> I
    O --> I
    C --> T["ui/docs/SOURCE_OF_TRUTH.md"]
  end

  style I fill:#fff,stroke:#000,stroke-width:1px
  style T fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Runtime state variables mapped to `ui/index.html` and `SOURCE_OF_TRUTH.md`.*

Sources: `ui/docs/SOURCE_OF_TRUTH.md:5-57()`, `ui/index.html:135-170()`

---

## 8.2 UI ↔ API Contract

For detailed endpoint inspection, request payloads, streaming Server-Sent Events (SSE), and tool execution schemas, see [UI ↔ API Contract](#8.2).

The workbench connects directly to PrivateGPT's REST surface, interacting with model discovery, message streams, artifact collections, and code execution sandboxes. When code execution is enabled, chat histories include the `container` field to maintain session continuity, and files are uploaded via multipart form data to `POST /v1/files` [ui/docs/SOURCE_OF_TRUTH.md:61-64]().

```mermaid
graph TD
  subgraph "Operation Space"
    M["Model Selection"] --> PM["POST /v1/messages"]
    T["Tool Execution"] --> FS["POST /v1/files"]
    D["File Downloads"] --> GC["GET /v1/files/{file_id}/content"]
  end

  subgraph "API Contract Space"
    PM --> API["fern/openapi/openapi.json"]
    FS --> API
    GC --> API
  end

  style API fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3: Workbench operations mapped to OpenAPI endpoints.*

Sources: `ui/docs/SOURCE_OF_TRUTH.md:24-32()`, `ui/docs/SOURCE_OF_TRUTH.md:61-64()`

---

# Page: UI Architecture & Source of Truth

# UI Architecture & Source of Truth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/docs/SOURCE_OF_TRUTH.md](ui/docs/SOURCE_OF_TRUTH.md)
- [ui/favicon.ico](ui/favicon.ico)
- [ui/index.html](ui/index.html)
- [ui/references/logo-privategpt-wordmark-dark-transparent.svg](ui/references/logo-privategpt-wordmark-dark-transparent.svg)
- [ui/references/logo-privategpt-wordmark-white-transparent.svg](ui/references/logo-privategpt-wordmark-white-transparent.svg)

</details>



The purpose of this page is to document the architectural design, layout structure, state-handling patterns, and convention rules governing the PrivateGPT Workbench single-page application located in `ui/index.html`, as governed by `ui/docs/SOURCE_OF_TRUTH.md`. 

---

## 1. Workbench Layout & DOM Structure

The PrivateGPT Workbench is delivered as a zero-build, self-contained single-page application residing entirely in `ui/index.html`. It utilizes modern CSS custom properties, glassmorphism visual styles, and a responsive CSS grid layout.

The core application layout is structured using a CSS grid containing a fixed-width sidebar and a fluid main content pane [ui/index.html:135-144](). Visual styling relies on dark/light theme switching via `body[data-theme-mode]` attributes [ui/index.html:75-94]() and advanced backdrop filtering [ui/index.html:146-153]().

```mermaid
graph TD
    Root["Body[data-theme-mode]"] --> AppGrid["App Grid Container .app"]
    AppGrid --> Sidebar["Sidebar Component .sidebar"]
    AppGrid --> MainPane["Main Content Area .glass"]
    Sidebar --> GitHubWidget["GitHub Widget .github-widget"]
    Sidebar --> NavLinks["Navigation & Views"]
    
    style AppGrid fill:#none,stroke:#333
    style Sidebar fill:#none,stroke:#333
    style MainPane fill:#none,stroke:#333
```
*Figure 1: High-level DOM layout mapping for the PrivateGPT Workbench UI.*

Sources: `ui/index.html:75-170`

---

## 2. State Model & Source of Truth Conventions

Authoritative guidance and architectural constraints for the `ui/` directory are defined in `ui/docs/SOURCE_OF_TRUTH.md`. The workbench avoids duplicated local OpenAPI documentation, instead binding directly to the Fern-generated OpenAPI specification at `../../fern/openapi/openapi.json` [ui/docs/SOURCE_OF_TRUTH.md:26-32]().

Key runtime state mechanics maintained in the application include:
* **Global Collection Storage**: The active document collection does not live in a standalone documents panel state, but is centralized in settings as `state.context.documents.defaultCollection` [ui/docs/SOURCE_OF_TRUTH.md:48]().
* **Stateful Onboarding**: Governed by `state.onboarding`, controlling first-run setup workflows whenever `state.onboarding.completed !== true` [ui/docs/SOURCE_OF_TRUTH.md:49]().
* **Runtime Appearance Overrides**: Handled via `state.uiAppearance` and applied dynamically through `applyAppearance()` [ui/docs/SOURCE_OF_TRUTH.md:50]().
* **Hash Routing**: URL hash states (`#context/{tab}`, `#chat/{id}`, `#settings`, `#apiDebugger`) are synchronized bidirectionally via `syncHash()` and `restoreFromHash()` [ui/docs/SOURCE_OF_TRUTH.md:57]().

```mermaid
graph TD
    UserAction["User Action / Hash Change"] --> SyncHash["syncHash() / restoreFromHash()"]
    SyncHash --> StateUpdate["Update Global state object"]
    StateUpdate --> OnboardingCheck["state.onboarding.completed"]
    StateUpdate --> Appearance["applyAppearance(state.uiAppearance)"]
    StateUpdate --> Collection["state.context.documents.defaultCollection"]

    style UserAction fill:#none,stroke:#333
    style SyncHash fill:#none,stroke:#333
    style StateUpdate fill:#none,stroke:#333
```
*Figure 2: State propagation and hash synchronization workflow.*

Sources: `ui/docs/SOURCE_OF_TRUTH.md:1-60`

---

## 3. Chat & Tool Execution Flow in the UI

The UI processes LLM chat sessions, tool interactions, and sandbox sessions through consolidated message rendering and explicit API payload mappings.

* **Consolidated Assistant Bubbles**: Initial responses, tool execution records, and follow-up answers are rendered inside a single assistant message bubble. Hidden audit messages utilize `hidden: true` to preserve API history without visual clutter [ui/docs/SOURCE_OF_TRUTH.md:52]().
* **Reasoning Effort Integration**: Stored per chat as `chat.settings.reasoningEffort` (`null`, `low`, `medium`, `high`, `max`, `xhigh`), mapping to the API request payload under `thinking: { enabled, type }` [ui/docs/SOURCE_OF_TRUTH.md:54]().
* **Code Execution Container Continuity**: When code execution tools are enabled via `chat.settings.enabledCodeExecution`, `chat.id` is transmitted as the `container` parameter in `ChatBody`, ensuring sandbox session continuity across sequential prompts [ui/docs/SOURCE_OF_TRUTH.md:61-62]().
* **File Uploads & Downloads**: Uploads are routed via multipart requests to `POST /v1/files?scope_id={chat.id}` [ui/docs/SOURCE_OF_TRUTH.md:63](), and output resources (`local_resource` and `resource_link`) render interactive anchors linking back to `GET /v1/files/{file_id}/content?scope_id={chat.id}` or tunneled preview servers [ui/docs/SOURCE_OF_TRUTH.md:64-65]().

```mermaid
graph TD
    UserPrompt["User Prompt & Composer"] --> CheckCodeExec["enabledCodeExecution Check"]
    CheckCodeExec -->|Active| SendContainer["Include chat.id as container in ChatBody"]
    CheckCodeExec -->|Inactive| StandardChat["Standard ChatBody Payload"]
    SendContainer --> APIEndpoint["POST /v1/messages"]
    StandardChat --> APIEndpoint
    APIEndpoint --> ParseBlocks["blocksToHtml() & isCodeExecTool Pairing"]
    ParseBlocks --> RenderBubble["Single Consolidated Assistant Bubble"]

    style UserPrompt fill:#none,stroke:#333
    style CheckCodeExec fill:#none,stroke:#333
    style APIEndpoint fill:#none,stroke:#333
    style RenderBubble fill:#none,stroke:#333
```
*Figure 3: Mapping natural language inputs and code execution toggles to API request structures and UI render blocks.*

Sources: `ui/docs/SOURCE_OF_TRUTH.md:52-65`

---

# Page: UI ↔ API Contract

# UI ↔ API Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fern/docs/pages/api-reference/api-reference.mdx](fern/docs/pages/api-reference/api-reference.mdx)
- [fern/docs/pages/api-reference/sdks.mdx](fern/docs/pages/api-reference/sdks.mdx)
- [ui/docs/SOURCE_OF_TRUTH.md](ui/docs/SOURCE_OF_TRUTH.md)
- [ui/favicon.ico](ui/favicon.ico)
- [ui/index.html](ui/index.html)
- [ui/references/logo-privategpt-wordmark-dark-transparent.svg](ui/references/logo-privategpt-wordmark-dark-transparent.svg)
- [ui/references/logo-privategpt-wordmark-white-transparent.svg](ui/references/logo-privategpt-wordmark-white-transparent.svg)

</details>



The purpose of this document is to define the precise technical contract between the built-in single-page workbench UI (`ui/index.html`) and the privateGPT FastAPI backend. It details the exact REST and Server-Sent Events (SSE) endpoints invoked by the workbench, the structure of request and response payloads, specialized execution flows (such as code execution and sandbox sessions), and how the OpenAPI specification governs these interactions.

---

## 1. Core Endpoints Called by the Workbench

The workbench user interface communicates exclusively with the backend via the `/v1` REST surface. These calls map directly to underlying FastAPI router handlers and service classes. 

### Model Discovery and Selection
To populate the model dropdown and inspect available inference targets, the workbench queries model metadata [ui/docs/SOURCE_OF_TRUTH.md]():
* **Endpoint:** `GET /v1/models`
* **Response Payload:** List of available models, their context window sizes, and capabilities (such as reasoning effort levels).

### Chat Messaging and Streaming
When a user sends a prompt in the chat panel, the workbench initiates a streaming message request [README.md]():
* **Endpoint:** `POST /v1/messages`
* **Request Shape (`ChatBody`):** Includes `model`, `messages`, `max_tokens`, optional `thinking` configuration for reasoning models, and a `container` identifier when sandbox execution is active.
* **Response Format:** Server-Sent Events (SSE) streaming incremental content blocks, tool use executions, and completion markers.

### Artifacts and Document Management
Document ingestion and collection management operations link the documents panel directly to backend storage [ui/docs/SOURCE_OF_TRUTH.md]():
* **Endpoints:** `/v1/artifacts/*`
* **Role:** Ingesting, listing, retrieving, and deleting enterprise documents associated with the global collection (`state.context.documents.defaultCollection`).

```
Title: "Workbench_to_API_Core_Routing"
graph TD
  UI["ui/index.html"] -->|"GET /v1/models"| ModelsRoute["ModelsRouter"]
  UI -->|"POST /v1/messages"| MessagesRoute["MessagesRouter"]
  UI -->|"POST /v1/artifacts/*"| ArtifactsRoute["ArtifactsRouter"]
  ModelsRoute -->|"fetch_models()"| ModelDiscovery["ModelRegistry"]
  MessagesRoute -->|"chat_async()"| AsyncEngine["AsyncChatEngine"]
  ArtifactsRoute -->|"ingest_document()"| VectorStore["VectorArtifactIndex"]
```

Sources: `ui/index.html`, `ui/docs/SOURCE_OF_TRUTH.md`, `fern/docs/pages/api-reference/api-reference.mdx`

---

## 2. Specialized Workflows: Code Execution & Theme Generation

Beyond standard chat and document retrieval, the workbench triggers specialized backend services that require specific parameter contracts.

### Code Execution Session Continuity
When Code Execution is enabled in the workbench, the application passes the active chat identifier as the `container` field within the request payload [ui/docs/SOURCE_OF_TRUTH.md]():
* **Container Binding:** Ensures the backend reuses the identical stateful sandbox session across successive turns.
* **File Uploads:** Files attached via the composer toolbar are posted to `POST /v1/files?scope_id={chat.id}` using `multipart/form-data` [ui/docs/SOURCE_OF_TRUTH.md]().
* **File Downloads & Server Links:** Results containing `local_resource` blocks render anchor links targeting `GET /v1/files/{file_id}/content?scope_id={chat.id}` [ui/docs/SOURCE_OF_TRUTH.md]().

### Appearance and Theme Generation
The theme brief configuration uses the LLM capabilities directly through the message passing pipeline:
* **Workflow:** The UI sends a styling prompt to `POST /v1/messages`, parses the returned JSON payload, and writes the properties directly into local appearance state parameters [ui/docs/SOURCE_OF_TRUTH.md]().

```
Title: "Sandbox_File_Operations_Contract"
graph TD
  WorkbenchUI["ui/index.html"] -->|"POST /v1/files?scope_id={chat.id}"| FileUploadEndpoint["FilesRouter"]
  WorkbenchUI -->|"GET /v1/files/{file_id}/content?scope_id={chat.id}"| FileContentEndpoint["FileService"]
  FileUploadEndpoint -->|"save_to_session()"| SandboxSession["SandboxSessionManager"]
  FileContentEndpoint -->|"stream_content()"| SandboxSession
```

Sources: `ui/docs/SOURCE_OF_TRUTH.md`

---

## 3. OpenAPI Schema Source of Truth

To prevent schema drift between the FastAPI backend and frontend expectations, the workbench strictly adheres to the generated specification [ui/docs/SOURCE_OF_TRUTH.md]():
* **Specification Path:** `fern/openapi/openapi.json`
* **Rule:** The frontend must not maintain a duplicated, decoupled UI-local OpenAPI snapshot. All request bodies, header requirements (such as optional Bearer token authentication), and response serialization conform directly to the Fern-generated specification [fern/docs/pages/api-reference/api-reference.mdx](), [ui/docs/SOURCE_OF_TRUTH.md]().

Sources: `ui/docs/SOURCE_OF_TRUTH.md`, `fern/docs/pages/api-reference/api-reference.mdx`

---

# Page: Observability & Operations

# Observability & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/docs/pages/community/forks.mdx](fern/docs/pages/community/forks.mdx)
- [fern/docs/pages/installation/docker.mdx](fern/docs/pages/installation/docker.mdx)
- [fern/docs/pages/observability/observability.mdx](fern/docs/pages/observability/observability.mdx)
- [private_gpt/observability/__init__.py](private_gpt/observability/__init__.py)

</details>



The Observability & Operations subsystem of PrivateGPT provides vendor-neutral telemetry, distributed tracing, context propagation, cross-cutting runtime utilities, and error-handling primitives. It is designed to capture telemetry across chat loops, tool executions, background workers, and document ingestion tasks without adding latency or strict vendor dependencies to core application logic.

---

## 9.1 Observability & Trizing

PrivateGPT integrates OpenTelemetry to emit traces for API requests, chat turns, LLM invocations, tools, sandbox executions, retrieval steps, and ingestion operations [fern/docs/pages/observability/observability.mdx:1-6](). Tracing is managed via a vendor-neutral API layer defined in `private_gpt.observability` [private_gpt/observability/__init__.py:1-10]().

When the observability module is enabled (via the `observability-otel` extra), tracing operations use standard OpenTelemetry primitives [private_gpt/observability/__init__.py:8-10](). If disabled, all tracing functions degrade gracefully to no-ops, ensuring that instrumented application code requires no manual conditional guards [private_gpt/observability/__init__.py:8-10]().

Traces are routed to configured **exporters** [fern/docs/pages/observability/observability.mdx:5-6](). The default implementation supports a `jsonl` file exporter that batches OTLP-compliant JSON lines locally with automatic rotation, as well as a `console` exporter [fern/docs/pages/observability/observability.mdx:26-32](). Custom exporters can be registered dynamically via `private_gpt.observability.exporters.register_exporter` [fern/docs/pages/observability/observability.mdx:33](). Traces are tagged by domain (`ai` or `ingestion`) to allow fine-grained filtering per exporter [fern/docs/pages/observability/observability.mdx:75-84]().

```mermaid
graph TD
    A["APIRequestsAndChatTurns"] -->|Calls| B["private_gpt.observability.tracing"]
    B -->|EmitsSpans| C["OpenTelemetryCollector"]
    C -->|ExportsBatches| D["JsonlExporter"]
    D -->|WritesFiles| E["local_data/traces/traces.jsonl"]
    
    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:#000,stroke-dasharray: 5 5
    B --- F["private_gpt.observability.tracing.traced"]
    B --- G["private_gpt.observability.tracing.start_span"]
    D --- H["private_gpt.observability.exporters"]
```
*Figure 1: Mapping natural language tracing concepts to code entities in the observability subsystem.*

Sources: [fern/docs/pages/observability/observability.mdx:1-108](), [private_gpt/observability/__init__.py:1-38]()

For full details on setup, jsonl rotation, trace tagging, sandbox instrumentation, and content capture configurations, see [Observability & Tracing](#9.1).

---

## 9.2 Utilities & Cross-Cutting Concerns

Cross-cutting operational concerns—such as execution retries, unicode normalization, version management, path resolution, caching helpers, and execution context propagation—are housed within utility modules. These components support the chat engine, background workers, and HTTP layers by providing robust infrastructure primitives.

Context propagation ensures that request IDs, tenant metadata, and trace contexts flow cleanly across asynchronous execution boundaries, background Celery tasks, and worker threads. Caching and concurrency helpers manage shared state safely across concurrent API requests.

```mermaid
graph TD
    A["BackgroundTasksAndRequests"] -->|PropagatesContext| B["private_gpt.utils.context"]
    A -->|ExecutesWithRetry| C["private_gpt.utils.retry"]
    A -->|ResolvesPaths| D["private_gpt.utils.constants"]
    
    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:#000,stroke-dasharray: 5 5
    C --- E["private_gpt.utils.retry.retry_with_backoff"]
    D --- F["private_gpt.utils.constants.PROJECT_ROOT_DIR"]
```
*Figure 2: Mapping cross-cutting operational requirements to utility modules.*

Sources: [private_gpt/observability/__init__.py:1-38]()

For complete documentation on retry decorators, unicode helpers, path resolution, and context propagation utilities, see [Utilities & Cross-Cutting Concerns](#9.2).

---

# Page: Observability & Tracing

# Observability & Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/embedding/embedding_component.py](private_gpt/components/embedding/embedding_component.py)
- [private_gpt/components/llm/llm_component.py](private_gpt/components/llm/llm_component.py)
- [private_gpt/observability/__init__.py](private_gpt/observability/__init__.py)
- [private_gpt/observability/chat.py](private_gpt/observability/chat.py)
- [private_gpt/settings/settings.py](private_gpt/settings/settings.py)
- [settings.yaml](settings.yaml)

</details>



## Purpose & Scope
This page details the observability and tracing infrastructure in PrivateGPT. PrivateGPT implements vendor-neutral tracing using OpenTelemetry and OpenInference, allowing application code to interact solely with standard tracing wrappers. It covers OpenTelemetry initialization, JSONL trace exporting, chat trace tagging, session/user attribution, and content capture configuration. When tracing is disabled or the `observability-otel` extra is missing, all tracing functions degrade gracefully to no-ops.

Sources: `private_gpt/observability/__init__.py:1-10` [private_gpt/observability/__init__.py:1-10]()

---

## 1. Configuration & Telemetry Settings

Observability behavior is controlled through the `observability` block in configuration files. This configuration determines whether tracing is enabled, whether content is captured in spans, sampling ratios, and active exporters (such as the default JSONL file exporter).

```yaml
observability:
  mode: ${PGPT_OBSERVABILITY:none}
  environment: ${PGPT_OBSERVABILITY_ENVIRONMENT:}
  capture_content: ${PGPT_OBSERVABILITY_CAPTURE_CONTENT:true}
  sampling_ratio: ${PGPT_OBSERVABILITY_SAMPLING_RATIO:1.0}
  exporters:
    - type: jsonl
      enabled: ${PGPT_OBSERVABILITY_JSONL_ENABLED:true}
      path: ${PGPT_OBSERVABILITY_JSONL_PATH:local_data/traces/traces.jsonl}
```

Key configuration attributes:
- `observability.mode`: Switches the OpenTelemetry provider mode (e.g., `none`, `otlp`).
- `observability.capture_content`: Controls whether input and output message text/nodes are injected into span attributes.
- `observability.exporters`: List of active backends. By default, a `jsonl` exporter serializes traces to disk at `local_data/traces/traces.jsonl`.

Sources: `settings.yaml:61-71` [settings.yaml:61-71]()

---

## 2. Telemetry Architecture & OpenTelemetry Bootstrap

Application code interacts with observability exclusively through helpers exposed in `private_gpt.observability.tracing`. Under the hood, these wrappers invoke the OpenTelemetry API and OpenInference semantic conventions. 

```mermaid
graph TD
    subcode["Natural Language Space"]
        N1["Chat Turn / User Request"]
        N2["LLM Generation & Tool Execution"]
    end
    
    subcode2["Code Entity Space"]
        C1["chat_turn_span() private_gpt/observability/chat.py:85-138"]
        C2["record_turn_result() private_gpt/observability/chat.py:140-186"]
        C3["start_span() private_gpt/observability/tracing.py"]
        C4["JSONLExporter / OTLP Exporter"]
    end

    N1 --> C1
    C1 --> C3
    N2 --> C2
    C3 --> C4
```
*Figure 1: Tracing data flow bridging request execution to OpenTelemetry spans.*

Sources: `private_gpt/observability/__init__.py:1-24` [private_gpt/observability/__init__.py:1-24](), `private_gpt/observability/chat.py:85-186` [private_gpt/observability/chat.py:85-186]()

---

## 3. Chat Trace Tagging & Execution Tree

The chat agent loop constructs a structured telemetry tree for every `/v1/messages` turn. The helper functions in `private_gpt/observability/chat.py` manage span hierarchies representing turns, iterations, LLM calls, and tool executions.

```mermaid
graph TD
    Root["POST /v1/messages (FastAPI Server Span)"]
    Turn["chat.turn [AGENT] private_gpt/observability/chat.py:85"]
    Iter1["chat.iteration 1 [CHAIN]"]
    LLMCall["astream_chat [LLM] (OpenInference)"]
    ToolCall["tool <name> [TOOL]"]
    Iter2["chat.iteration 2 ..."]

    Root --> Turn
    Turn --> Iter1
    Iter1 --> LLMCall
    Iter1 --> ToolCall
    Turn --> Iter2
```
*Figure 2: Chat trace span tree generated during a multi-iteration agent turn.*

### Key Chat Tracing Functions

- **`user_input_attributes(messages)`**: Folds the latest user message into span attributes, mapping text and media blocks (such as images) to OpenInference `llm.input_messages` attributes (`private_gpt/observability/chat.py:55-81`).
- **`chat_turn_span(...)`**: Context manager that opens an `AGENT` span, extracting session identifiers from the request container and applying metadata like `execution_id`, message counts, and thinking configuration (`private_gpt/observability/chat.py:85-138`).
- **`record_turn_result(...)`**: Attaches output texts, tool call lists, status, stop reasons, and token usage metrics to the active turn span upon completion (`private_gpt/observability/chat.py:140-186`).

Sources: `private_gpt/observability/chat.py:1-188` [private_gpt/observability/chat.py:1-188]()

---

## 4. Content Capture, Sandboxes & Exporters

### Content Capture Flags
When `observability.capture_content` is enabled in `settings.yaml`, tracing processors automatically capture prompts, completions, tool arguments, and intermediate documents. If disabled, payload text values are omitted to comply with strict data governance policies while preserving structural metrics (token counts, execution duration, and status codes).

### Sandbox & Tool Tracing
Tool executions (including code execution sandboxes, database tools, and web search utilities) are registered into the active trace context using `private_gpt/observability/processors.py`. Tool inputs, tool call IDs, and execution results are recorded as child spans under the current iteration chain.

Sources: `settings.yaml:61-71` [settings.yaml:61-71](), `private_gpt/observability/processors.py:1-30` [private_gpt/observability/processors.py:1-30]()

---

# Page: Utilities & Cross-Cutting Concerns

# Utilities & Cross-Cutting Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/actions/install_dependencies/action.yml](.github/workflows/actions/install_dependencies/action.yml)
- [.github/workflows/fern-check.yml](.github/workflows/fern-check.yml)
- [.github/workflows/preview-docs.yml](.github/workflows/preview-docs.yml)
- [.github/workflows/publish-docs.yml](.github/workflows/publish-docs.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [private_gpt/components/engines/chat/interceptors/ensure_tools_are_flatten_interceptor.py](private_gpt/components/engines/chat/interceptors/ensure_tools_are_flatten_interceptor.py)
- [private_gpt/context/context_propagation.py](private_gpt/context/context_propagation.py)
- [private_gpt/utils/retry.py](private_gpt/utils/retry.py)
- [private_gpt/utils/runner.py](private_gpt/utils/runner.py)
- [tests/settings/test_settings_loader.py](tests/settings/test_settings_loader.py)

</details>



This page documents the utilities and cross-cutting infrastructure modules in PrivateGPT located under `private_gpt/utils` and `private_gpt/context`. These modules provide resilient execution wrappers, asynchronous retry helpers, request-scoped context propagation across process and broker boundaries, and runtime runner configuration.

Sources: [private_gpt/utils/retry.py:1](), [private_gpt/context/context_propagation.py:1](), [private_gpt/utils/runner.py:1]()

---

## 1. Retry Mechanics & Resiliency Helpers

The resiliency subsystem built into `private_gpt/utils/retry.py` provides decorators and context managers for handling transient failures in asynchronous operations (such as LLM inference calls or vector database queries). It integrates with `retry_async` to execute automatic backoffs.

### Key Functions and Decorators
- **`retry(...)`**: A factory function that wraps `retry_untyped` [private_gpt/utils/retry.py:17-38]. It accepts parameters including `exceptions`, `is_async`, `tries`, `delay`, `max_delay`, `backoff`, `jitter`, and `logger`.
- **`retry_context(...)`**: An asynchronous context manager [private_gpt/utils/retry.py:41-73] that yields an inner closure function `retry_func` [private_gpt/utils/retry.py:52-67]. This allows blocks of code to delegate execution to `retry_call_async` dynamically.

```mermaid
graph TD
    A["Caller Code"] -->|"invokes retry_context"| B["retry_context()"]
    B -->|"yields"| C["retry_func()"]
    C -->|"calls via retry_call_async"| D["Async Operation"]
    D -->|"Exception matches"| E{"Retries exhausted?"}
    E -->|No| F["Apply backoff and delay"]
    F -->|Retry| D
    E -->|Yes| G["Raise Exception"]

    sub-section-sources-1
```
Sources: [private_gpt/utils/retry.py:17-72]()

---

## 2. Request-Scoped Context Propagation

To carry request-scoped state (such as authentication headers, tracking identifiers, and OpenTelemetry trace carriers) across asynchronous boundaries and background task queues (Celery/ARQ), PrivateGPT implements a global context bag pattern in `private_gpt/context/context_propagation.py`.

### Core Data Structures and Functions
- **`ContextBag`**: Defined as a type alias for `dict[str, Any]` [private_gpt/context/context_propagation.py:37].
- **`_bag`**: A `ContextVar[ContextBag | None]` holding the active bag for the current coroutine task [private_gpt/context/context_propagation.py:39].
- **`current_bag()`**: Retrieves the active bag or lazily instantiates a new empty `ContextBag` [private_gpt/context/context_propagation.py:42-52].
- **`reset_bag()`**: Clears the current bag instance, preventing data leakage between HTTP requests [private_gpt/context/context_propagation.py:55-61].
- **`replace_bag(updates)`**: Implements a copy-on-write update mechanism to merge updates into the context bag without mutating snapshots held by child tasks [private_gpt/context/context_propagation.py:64-74].
- **`snapshot()`**: Extracts non-empty values from the bag and injects active OpenTelemetry trace headers (`TRACE_CONTEXT_KEY`) to prepare payloads for worker queues [private_gpt/context/context_propagation.py:85-103].
- **`reinstall(bag)`**: A context manager used inside worker tasks to restore transported context bags and activate associated trace contexts [private_gpt/context/context_propagation.py:106-125].

```mermaid
graph TD
    A["HTTP Middleware"] -->|calls| B["replace_bag()"]
    B -->|modifies| C["ContextVar _bag"]
    C -->|serializes via| D["snapshot()"]
    D -->|payload transmission| E["Background Worker Queue"]
    E -->|restores via| F["reinstall()"]
    F -->|updates| C

    sub-section-sources-2
```
Sources: [private_gpt/context/context_propagation.py:37-124]()

---

## 3. Version Management & Runtime Utilities

Runtime utilities handle package version resolution and environment inspection. `private_gpt/utils/runner.py` exposes routines to identify the active distribution version.

### Key Functions
- **`get_version()`**: Attempts to query the installed package version using `importlib.metadata.version("private-gpt")` [private_gpt/utils/runner.py:7-9]. If the package is not installed in editable/development modes, it falls back to reading the project-level `version.txt` file [private_gpt/utils/runner.py:10-13].

Sources: [private_gpt/utils/runner.py:1-15]()

---

## 4. Architectural Integration & Data Flow

The utilities and cross-cutting concerns integrate directly into the API routing, background execution engine, and observability pipelines.

```mermaid
graph TD
    subcode["Code Entity Space"]
        API["FastAPI App Route"] -->|"current_bag()"| CB["ContextBag"]
        CB -->|"snapshot()"| Q["Queue Payload"]
        Q -->|"reinstall()"| W["Worker Task"]
        W -->|"retry_context()"| R["retry_call_async"]
        W -->|"get_version()"| V["runner.py"]
    end

    sub-section-sources-4
```
Sources: [private_gpt/utils/retry.py:41-72](), [private_gpt/context/context_propagation.py:42-124](), [private_gpt/utils/runner.py:7-15]()

---

# Page: Development, Testing & Release

# Development, Testing & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [pyproject.toml](pyproject.toml)
- [tests/models/anthropic/test_openapi_schema.py](tests/models/anthropic/test_openapi_schema.py)
- [uv.lock](uv.lock)

</details>



This page provides a high-level overview of the contributor workflow for PrivateGPT, encompassing dependency management, development tooling, test suites, continuous integration, release automation, and documentation publishing. 

PrivateGPT relies on modular optional dependencies, automated quality checks, and robust CI pipelines to ensure stability across its Anthropic-compatible API surface, RAG pipelines, and background worker systems.

```mermaid
graph TD
    sub5["Developer Action"] --> |"make check; make test"| sub6["Local Quality Tooling"]
    sub5 --> |"Git Push / PR"| sub7["GitHub Actions CI"]
    sub7 --> |"tests.yml"| sub8["Pytest Test Suite"]
    sub7 --> |"release-please"| sub9["Release Automation"]
    
    sub6 --> |"pyproject.toml extras"| sub10["pyproject.toml"]
    sub8 --> |"Schema validation"| sub11["tests/models/anthropic/test_openapi_schema.py"]
    sub9 --> |"Issue tracking"| sub12[".github/ISSUE_TEMPLATE/bug.yml"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [pyproject.toml:1-231](), [tests/models/anthropic/test_openapi_schema.py:1-42](), [.github/ISSUE_TEMPLATE/bug.yml:1-50]()

---

## 10.1. Project Tooling & Dependency Extras

PrivateGPT uses a structured `pyproject.toml` file to manage core requirements and optional extras (such as LLM providers, embedding backends, vector stores, and database integrations) [pyproject.toml:1-231](). Dependency locking is handled via `uv.lock`. Code formatting, linting, and type checking are orchestrated through quality targets in the project's Makefile.

For details, see Project Tooling & Dependency Extras (Child Page #10.1).

Sources: [pyproject.toml:1-231](), [uv.lock:1-10]()

---

## 10.2. Test Suite & Fixtures

The test infrastructure leverages `pytest` alongside custom fixtures, an injector mock overrides mechanism, and isolated test configurations (such as `settings-test.yaml`). Specialized tests also validate API schema compatibility against remote OpenAPI specs, ensuring drift protection for Anthropic-compatible endpoints [tests/models/anthropic/test_openapi_schema.py:1-42]().

```mermaid
graph TD
    sub13["Test Execution"] --> |"pytest run"| sub14["pytest Setup"]
    sub14 --> |"conftest.py"| sub15["FastAPI Test Client"]
    sub14 --> |"Mock Injector"| sub16["DI Container Overrides"]
    sub14 --> |"Schema Tests"| sub17["tests/models/anthropic/test_openapi_schema.py"]
    
    sub17 --> |"Fetch remote spec"| sub18["OPENAPI_SPEC_URL"]
    sub17 --> |"Load whitelist"| sub19["OPENAPI_DRIFT_WHITELIST_PATH"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [tests/models/anthropic/test_openapi_schema.py:1-42]()

For details, see Test Suite & Fixtures (Child Page #10.2).

---

## 10.3. CI/CD Workflows & Release Automation

Continuous integration runs via GitHub Actions workflows (including `tests.yml`). Release automation is managed through tools like `release-please` and custom release generation scripts that bundle wheel distributions, package indexes, Docker images, and Homebrew formulae. Contributor interactions and bug reports are guided by standardized issue templates [.github/ISSUE_TEMPLATE/bug.yml:1-105]().

```mermaid
graph TD
    sub20["PR / Release Trigger"] --> |"GitHub Actions"| sub21["tests.yml Workflow"]
    sub20 --> |"Release PR"| sub22["release-please Action"]
    sub22 --> |"Tag Creation"| sub23["generate-release Script"]
    
    sub23 --> |"Build Artifacts"| sub24["Wheels / Docker / Homebrew"]
    sub21 --> |"Issue Submissions"| sub25[".github/ISSUE_TEMPLATE/bug.yml"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-105]()

For details, see CI/CD Workflows & Release Automation (Child Page #10.3).

---

## 10.4. Documentation Site (Fern)

Documentation is published using Fern configurations and generators defined in project navigation files like `docs.yml`. The site aggregates guides, reference manuals, and automatically generated OpenAPI specifications (`openapi.json`) to provide a complete developer portal.

For details, see Documentation Site (Fern) (Child Page #10.4).

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-8]()

---

# Page: Project Tooling & Dependency Extras

# Project Tooling & Dependency Extras

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [private_gpt/celery/base.py](private_gpt/celery/base.py)
- [pyproject.toml](pyproject.toml)
- [scripts/ingest_folder.py](scripts/ingest_folder.py)
- [scripts/set_version.py](scripts/set_version.py)
- [tests/events/interceptors/test_ping_event_interceptor.py](tests/events/interceptors/test_ping_event_interceptor.py)
- [tests/models/anthropic/test_openapi_schema.py](tests/models/anthropic/test_openapi_schema.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page details the developer tooling, dependency management, quality assurance gates, and release versioning mechanisms used in PrivateGPT. It covers the structure of `pyproject.toml` [pyproject.toml:1-231](), deterministic lock management via `uv.lock` [uv.lock:1-9](), quality verification targets defined in the `Makefile` [Makefile:15-53](), static analysis tools (Ruff and Ty), and release automation scripts such as `scripts/set_version.py` [scripts/set_version.py:1-76]().

---

## 1. Pyproject Extras Matrix & Dependency Architecture

PrivateGPT defines its core runtime dependencies and an extensive matrix of optional extras in `pyproject.toml` [pyproject.toml:1-231](). Core web frameworks (`fastapi`), dependency injection (`injector`), configuration parsers (`pyyaml`), and the core workflow engine (`llama-index-core`) are specified under `[project.dependencies]` [pyproject.toml:7-24](). Optional extras isolate heavyweight or provider-specific libraries (e.g., LLM providers, vector stores, storage backends, and task queues).

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]

    sub5 -->|CoreRuntime| A["FastAPI&Injector"]
    sub5 -->|LLMProviders| B["OpenAI&AnthropicExtras"]
    sub5 -->|VectorStores| C["Qdrant&PostgresExtras"]
    sub5 -->|TaskQueues| D["Celery&ArqExtras"]

    sub6 --> A_Code["pyproject.toml:dependencies"]
    sub6 --> B_Code["pyproject.toml:optional-dependencies.sdk-openai"]
    sub6 --> C_Code["pyproject.toml:optional-dependencies.vectorstore-qdrant"]
    sub6 --> D_Code["pyproject.toml:optional-dependencies.queue-celery"]

    A --> A_Code
    B --> B_Code
    C --> C_Code
    D --> D_Code
```

Sources: [pyproject.toml:1-231]()

---

## 2. Lockfile Management & Deterministic Builds (`uv.lock`)

Dependency versions are pinned using `uv.lock`, ensuring deterministic and reproducible builds across developer workstations and CI pipelines. 

* **Resolution and Markers**: The lockfile enforces a Python version constraint (`requires-python = "==3.11.*"`) and defines platform resolution markers for macOS, Linux (aarch64/x86_64), and Windows [uv.lock:1-9]().
* **Package Records**: Each package entry specifies pinned versions, registry sources (`https://pypi.org/simple`), source distributions (`sdist`), precompiled wheels with cryptographic SHA-256 hashes, and dependency edges [uv.lock:11-27]().

Sources: [uv.lock:1-66]()

---

## 3. Quality Targets & Continuous Verification (`Makefile`)

The `Makefile` serves as the central command runner for quality checks, testing suites, local development servers, and worker processes [Makefile:15-138]().

```mermaid
graph TD
    sub3["NaturalLanguageSpace"]
    sub4["CodeEntitySpace"]

    sub3 -->|FormatCheck| E["FormatCode"]
    sub3 -->|StaticLint| F["LintCode"]
    sub3 -->|TypeChecking| G["VerifyTypes"]
    sub3 -->|TestExecution| H["RunPytest"]

    sub4 --> E_Code["Makefile:format"]
    sub4 --> F_Code["Makefile:lint"]
    sub4 --> G_Code["Makefile:typecheck"]
    sub4 --> H_Code["Makefile:test"]

    E --> E_Code
    F --> F_Code
    G --> G_Code
    H --> H_Code
```

Sources: [Makefile:15-53]()

Key quality targets include:
* `test`: Clears local test directories and executes `pytest` with environment variables set [Makefile:21-23]().
* `test-changed`: Runs pytest selectively against git diff changes using `--git-diff` [Makefile:25-28]().
* `quality-dependencies`: Syncs the environment using `uv sync --inexact --extra dev` [Makefile:33-34]().
* `format`: Verifies code formatting using `ruff format . --check` [Makefile:36-37]().
* `lint`: Runs `ruff check` on `private_gpt`, `tests`, and `scripts` [Makefile:39-41]().
* `typecheck`: Executes static type verification via `ty check` [Makefile:46-47]().
* `check`: Composite target executing `format`, `lint`, and `typecheck` sequentially [Makefile:49-52]().

Sources: [Makefile:21-53]()

---

## 4. Linting, Formatting & Type Checking Configuration (Ruff & Ty)

Static analysis and code style enforcement rely on **Ruff** for fast linting/formatting and **Ty** for type checking. These tools are invoked directly through the `Makefile` validation targets without triggering redundant sync steps (`--no-sync`), leveraging the pre-installed development environment [Makefile:36-47]().

Sources: [Makefile:33-48]()

---

## 5. Version Management Automation (`scripts/set_version.py`)

Release versioning is automated via `scripts/set_version.py`, which synchronizes the version identifier across release-managed files [scripts/set_version.py:1-28]().

* **Data Flow**:
  1. Parses the target version string argument (e.g., `1.0.1` or `1.0.0-rc1`) [scripts/set_version.py:16-28]().
  2. Updates `version.txt` via `update_version_txt()` [scripts/set_version.py:35-36]().
  3. Updates `pyproject.toml` via regex substitution in `update_pyproject()` [scripts/set_version.py:39-49]().
  4. Triggers `refresh_uv_lock()` to run `uv lock` unless skipped via `--no-lock` [scripts/set_version.py:52-73]().

Sources: [scripts/set_version.py:1-76]()

---

# Page: Test Suite & Fixtures

# Test Suite & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release_please/.release-please-config.json](.github/release_please/.release-please-config.json)
- [.github/release_please/.release-please-manifest.json](.github/release_please/.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [fern/openapi/openapi.json](fern/openapi/openapi.json)
- [private_gpt/server/chat/chat_router.py](private_gpt/server/chat/chat_router.py)
- [settings-test.yaml](settings-test.yaml)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/fast_api_test_client.py](tests/fixtures/fast_api_test_client.py)
- [tests/fixtures/ingest_helper.py](tests/fixtures/ingest_helper.py)
- [tests/fixtures/mock_injector.py](tests/fixtures/mock_injector.py)
- [version.txt](version.txt)

</details>



## Purpose & Scope
This page details the testing infrastructure, fixture layouts, dependency mocking mechanisms, test-specific configuration profiles, and smart test execution filtering routines used in the `privateGPT` codebase. The test suite is built on `pytest` and relies heavily on custom fixtures, FastAPI test clients, and isolated dependency injection containers.

---

## 1. Pytest Layout & Root Configuration (`conftest.py`)

The test root configuration is centralized in `tests/conftest.py`. Upon startup, it establishes the working directory relative to the repository root to ensure consistent path resolution [tests/conftest.py:8-10](). 

It automatically registers request-scoped context bags via an autouse fixture `_reset_context_bag` which invokes `reset_bag()` before and after each test case to prevent state leakage [tests/conftest.py:13-25](). Furthermore, it automatically discovers and loads all module plugins from `tests/fixtures/[!_]*.py` [tests/conftest.py:27-31]().

```mermaid
title "Pytest Initialization and Context Reset Flow"
graph TD
    A["Pytest Session Start"] --> B["conftest.py root_path setup"]
    B --> C["Load pytest_plugins glob"]
    C --> D["Register pytest_addoption CLI flags"]
    
    subgraph TestExecution ["Per-Test Execution Loop"]
        E["Test Item Collected"] --> F["_reset_context_bag fixture"]
        F --> G["Execute Test Case"]
        G --> H["_reset_context_bag teardown"]
    end
    
    D --> E
```
Sources: [tests/conftest.py:1-32]()

---

## 2. Mock Injector & Dependency Overrides (`MockInjector`)

To isolate unit and integration tests from external services, the test suite uses `MockInjector` defined in `tests/fixtures/mock_injector.py` [tests/fixtures/mock_injector.py:14-39](). `MockInjector` wraps a clean application injector instance (`create_application_injector()`) and provides helper methods to bind mock objects and override settings dynamically.

* `bind_mock()`: Binds a mock implementation or `MagicMock` to a given interface type in the test injector container and purges any cached singleton instances [tests/fixtures/mock_injector.py:18-29]().
* `bind_settings()`: Merges runtime test dictionary overrides with `unsafe_settings` and binds a new `Settings` instance [tests/fixtures/mock_injector.py:31-35]().

```mermaid
title "MockInjector Natural Language to Code Entity Space"
graph TD
    A["Test Case Request"] --> B["injector fixture [tests/fixtures/mock_injector.py:41-43]()"]
    B --> C["MockInjector Class [tests/fixtures/mock_injector.py:14-39]()"]
    
    subgraph CodeSpace ["Code Entity Binding"]
        C -->|Calls| D["create_application_injector [tests/private_gpt/di.py]()"]
        C -->|Binds Mocks| E["bind_mock() [tests/fixtures/mock_injector.py:18-29]()"]
        C -->|Overrides Config| F["bind_settings() [tests/fixtures/mock_injector.py:31-35]()"]
        E --> G["MagicMock / Target Interface"]
        F --> H["merge_settings() [tests/private_gpt/settings/settings_loader.py]()"]
    end
```
Sources: [tests/fixtures/mock_injector.py:1-43](), [private_gpt/di.py](), [private_gpt/settings/settings_loader.py]()

---

## 3. FastAPI Test Clients & Migration Fixtures

HTTP API tests interact with the application via sync and async FastAPI test clients defined in `tests/fixtures/fast_api_test_client.py` [tests/fixtures/fast_api_test_client.py:1-93](). 

The fixture lifecycle handles indirect parametrization, database migrations, and request-scoped middleware injection:
1. `_settings_override_from_request()` extracts any settings dictionary passed via indirect parametrization [tests/fixtures/fast_api_test_client.py:21-38]().
2. `applied_migrations` binds the settings overrides and runs `PersistenceComponent.apply_migrations()` [tests/fixtures/fast_api_test_client.py:61-66]().
3. `test_client` creates a standard FastAPI `TestClient` wrapped with HTTP middleware that sets the global injector per request [tests/fixtures/fast_api_test_client.py:70-78]().
4. `async_test_client` yields an `AsyncClient` using `ASGITransport` for async route testing [tests/fixtures/fast_api_test_client.py:82-93]().

```mermaid
title "Test Client Fixture Resolution and ASGI Transport"
graph TD
    A["Test Function with Parameters"] --> B["_settings_override_from_request()"]
    B --> C["applied_migrations fixture"]
    C --> D["PersistenceComponent.apply_migrations()"]
    D --> E["create_app(injector.test_injector)"]
    E --> F["inject_global_injector middleware"]
    
    F --> G["TestClient (Sync) [tests/fixtures/fast_api_test_client.py:70-78]()"]
    F --> H["AsyncClient (Async) [tests/fixtures/fast_api_test_client.py:82-93]()"]
```
Sources: [tests/fixtures/fast_api_test_client.py:1-93]()

---

## 4. Test Settings Profile (`settings-test.yaml`)

The test suite runs under a dedicated configuration profile defined in `settings-test.yaml` [settings-test.yaml:1-102]() which disables external network calls, background workers, and authentication:

* **Server & Auth**: `server.env_name` is set to `test` and authentication is disabled (`server.auth.enabled: false`) [settings-test.yaml:1-6]().
* **Vector Store & Data**: Local data folders and Qdrant paths are redirected to `local_data/tests` [settings-test.yaml:8-13]().
* **Celery & Schedulers**: Celery workers are disabled (`celery.use_workers: false`) so that tasks execute synchronously within the test process [settings-test.yaml:18-24](), [settings-test.yaml:69-74]().
* **Models**: LLM and embedding components are configured with `mock` mode and fixed context windows [settings-test.yaml:49-59]().

```mermaid
title "Test Settings Profile Architecture"
graph TD
    A["settings-test.yaml"] --> B["server.env_name: test"]
    A --> C["celery.use_workers: false (Sync Execution)"]
    A --> D["models: mock LLM & Embedding"]
    A --> E["vectorstore: qdrant local path"]
    
    B --> F["Test Runtime Container"]
    C --> F
    D --> F
    E --> F
```
Sources: [settings-test.yaml:1-102]()

---

## 5. Git-Target Selection & Smart Filtering

`conftest.py` implements custom command-line options (`--git-diff`, `--git-target`, and `--block`) to optimize test execution times by running only impacted tests [tests/conftest.py:34-53]().

* **Block Filtering**: `--block` allows scoping test collection to specific subdirectories (e.g., `server`, `components`) via `pytest_collection_modifyitems` [tests/conftest.py:55-81]().
* **Git-Diff Targeting**: When `--git-diff` is active, the runner checks modified files against a git target (defaulting to `origin/main`, `main`, or `HEAD~1`) [tests/conftest.py:82-112]().
* **Global Impact Detection**: If core configuration files (e.g., `pyproject.toml`, `settings-test.yaml`, `private_gpt/di.py`) are modified, git-diff falls back to running the full test suite [tests/conftest.py:117-138](). Otherwise, tests are filtered to match affected modules and fixture paths [tests/conftest.py:140-190]().

```mermaid
title "Smart Test Selection and Git-Diff Filtering Flow"
graph TD
    A["pytest --git-diff --git-target=origin/main"] --> B["Run git diff against target"]
    B --> C{"Global Impact Files Changed?\n(pyproject.toml, di.py, settings-test.yaml)"}
    C -->|Yes| D["Run Full Test Suite"]
    C -->|No| E["Map Changed Files to Affected Test Modules"]
    E --> F["Filter Test Collection Items"]
    F --> G["Execute Selected Tests Only"]
```
Sources: [tests/conftest.py:34-190]()

---

# Page: CI/CD Workflows & Release Automation

# CI/CD Workflows & Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/actions/install_dependencies/action.yml](.github/workflows/actions/install_dependencies/action.yml)
- [.github/workflows/fern-check.yml](.github/workflows/fern-check.yml)
- [.github/workflows/generate-release.yml](.github/workflows/generate-release.yml)
- [.github/workflows/post-release-please.yml](.github/workflows/post-release-please.yml)
- [.github/workflows/preview-docs.yml](.github/workflows/preview-docs.yml)
- [.github/workflows/publish-docs.yml](.github/workflows/publish-docs.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/update-claude-specs.yml](.github/workflows/update-claude-specs.yml)
- [private_gpt/utils/runner.py](private_gpt/utils/runner.py)

</details>



## Purpose & Scope
This page covers the continuous integration, testing, quality assurance, and release automation workflows defined in `.github/workflows/` and supporting configurations. These pipelines enforce code formatting, linting, typechecking, and selective or full test suites via pytest. They also automate release versioning through Google's Release Please, generate Python wheel distributions, build and publish package indexes, build multi-architecture Docker images, update Claude API specifications, and govern dependencies.

---

## 1. Automated Testing & Quality Checks (`tests.yml`)

The main continuous integration pipeline is defined in `.github/workflows/tests.yml` [.github/workflows/tests.yml:1-82](). It triggers on pushes to `main` and pull requests affecting core codebase directories, test scripts, dependency locks, or workflow files [.github/workflows/tests.yml:3-16](). Concurrency groups cancel in-progress pull request runs to conserve CI resources [.github/workflows/tests.yml:21-23]().

### Quality Checks Matrix
The `checks` job executes a matrix strategy across three distinct quality targets via `make` [.github/workflows/tests.yml:26-42](). Each job uses the composite installation action located at `.github/workflows/actions/install_dependencies/action.yml` [.github/workflows/tests.yml:39] to install Python, `uv`, `ffmpeg`, and all development and runtime extras [.github/workflows/actions/install_dependencies/action.yml:1-49]():
- `format`: Validates code formatting rules.
- `lint`: Runs linter checks over the codebase.
- `typecheck`: Performs static type analysis.

### Test Execution & Git Target Selection
The `test` job differentiates its execution based on the branch context:
- **Pull Requests (Non-Release)**: Runs affected tests by determining the git target diff via `GIT_TARGET` [.github/workflows/tests.yml:52-56](). It invokes `make test PYTEST_ARGS="--git-target $GIT_TARGET --junit-xml=tests-results.xml"` [.github/workflows/tests.yml:56]().
- **Release Please Branches**: If the branch starts with `release-please--branches--`, the full test suite runs with coverage tracking enabled using `make test-coverage` [.github/workflows/tests.yml:57-59]().
- **Artifact Archiving**: Regardless of test pass/fail status (`if: always()`), JUnit XML results (`tests-results.xml`) and HTML coverage reports (`htmlcov/`) are uploaded as GitHub actions artifacts [.github/workflows/tests.yml:60-73]().

```mermaid
graph TD
    Trigger["Push / Pull Request Event"] --> WorkflowTests["tests.yml Workflow"]
    
    subgraph MatrixChecks ["Checks Job Matrix"]
        WorkflowTests --> JobChecks["checks job"]
        JobChecks --> ActionInstall["install_dependencies action.yml"]
        ActionInstall --> CmdFormat["make format"]
        ActionInstall --> CmdLint["make lint"]
        ActionInstall --> CmdTypecheck["make typecheck"]
    end

    subgraph TestExecution ["Test Job"]
        WorkflowTests --> JobTest["test job"]
        JobTest --> CheckBranch{"Is Release Branch?"}
        CheckBranch -->|Yes| FullCoverage["make test-coverage"]
        CheckBranch -->|No| AffectedTests["make test --git-target"]
        FullCoverage --> UploadCoverage["Upload htmlcov/"]
        AffectedTests --> UploadResults["Upload tests-results.xml"]
    end

    JobChecks --> AllPassed["all_checks_passed job"]
    JobTest --> AllPassed
```
Sources: [.github/workflows/tests.yml:1-82](), [.github/workflows/actions/install_dependencies/action.yml:1-49]()

---

## 2. Release Management & Versioning (`release-please`)

Release automation relies on Google's `release-please-action` combined with custom post-release workflows to maintain changelogs, version numbers, lock files, and OpenAPI specifications.

### Release Please Configuration
The core release runner is defined in `.github/workflows/release-please.yml` [.github/workflows/release-please.yml:1-21](). It runs on pushes to `main` using configuration files stored in `.github/release_please/` [.github/workflows/release-please.yml:13-21](). It creates or updates release PRs that bump package versions based on conventional commit messages.

### Post-Release Automation
When a release-please pull request is opened, synchronized, or reopened, `.github/workflows/post-release-please.yml` executes two critical maintenance jobs:
1. **`update-openapi`**: Installs dependencies using `install_dependencies` [,.github/workflows/post-release-please.yml:25-26](), executes `make api-docs` to regenerate `fern/openapi/openapi.json` matching the current version [,.github/workflows/post-release-please.yml:28-32](), and commits changes [.github/workflows/post-release-please.yml:35-41]().
2. **`update-uv-lock`**: Refreshes the `uv.lock` file by invoking `uv lock` [,.github/workflows/post-release-please.yml:56-61]() and commits the updated lock file [.github/workflows/post-release-please.yml:63-69]().

Sources: [.github/workflows/release-please.yml:1-21](), [.github/workflows/post-release-please.yml:1-69]()

---

## 3. Release Artifact Generation & Deployment (`generate-release.yml`)

When a GitHub release is published or triggered via workflow dispatch [.github/workflows/generate-release.yml:3-7](), `.github/workflows/generate-release.yml` executes a multi-stage publishing pipeline: building Python distributions, updating the package index, and building multi-architecture Docker images.

### Build and Publish Package
The `build-and-publish-package` job checks out the repository, sets up Python 3.11 with `uv`, extracts the release version from `pyproject.toml`, builds the package using `uv build`, uploads the distributions to GitHub release artifacts, and calculates source archive checksums [.github/workflows/generate-release.yml:17-89]().

### Publish Package Index
The `publish-package-index` job checks out the `gh-pages` branch (or creates it as an orphan branch), copies built wheels into `site/packages/`, and invokes `scripts/build_pip_index.py` to regenerate the static pip repository index before pushing changes back to the remote branch [.github/workflows/generate-release.yml:90-157]().

### Docker Image Build & Push
The `build-and-push-image` job frees runner disk space, sets up QEMU and Docker Buildx, logs into Docker Hub, extracts semantic tags and metadata for `zylonai/private-gpt`, and builds/pushes multi-platform container images (`linux/amd64`, `linux/arm64`) using `Dockerfile` [.github/workflows/generate-release.yml:158-212]().

```mermaid
graph TD
    TagPublished["Release Published / Workflow Dispatch"] --> JobBuildPkg["build-and-publish-package"]
    
    JobBuildPkg --> UvBuild["uv build (pyproject.toml)"]
    UvBuild --> UploadDist["Upload python-dist artifact"]
    UploadDist --> GitHubRelease["Upload binaries to GitHub Release"]

    JobBuildPkg --> JobPublishIndex["publish-package-index"]
    JobPublishIndex --> GitGhPages["Checkout gh-pages Branch"]
    GitGhPages --> RunPipIndex["python scripts/build_pip_index.py"]
    RunPipIndex --> PushGhPages["Push Package Index to gh-pages"]

    JobBuildPkg --> JobDocker["build-and-push-image"]
    JobDocker --> SetupBuildx["Setup Docker Buildx & QEMU"]
    SetupBuildx --> DockerLogin["Log in to Docker Hub"]
    DockerLogin --> DockerBuildPush["docker/build-push-action (multi-arch)"]
```
Sources: [.github/workflows/generate-release.yml:1-212]()

---

## 4. Specification Maintenance & Dependency Governance

PrivateGPT uses automated workflows to keep external API specifications up-to-date and manage dependencies safely.

### Claude Specifications Updater (`update-claude-specs.yml`)
Scheduled weekly on Mondays at 03:00 UTC (or triggered manually) [.github/workflows/update-claude-specs.yml:3-6](), the `update-claude-specs` workflow runs `scripts/update_claude_specs.py` [.github/workflows/update-claude-specs.yml:31-32](). This script:
- Fetches the latest OpenAPI spec URL from the Anthropic TypeScript SDK stats [.github/workflows/update-claude-specs.yml:48]().
- Updates the minimum `anthropic` version requirement in `pyproject.toml` based on PyPI metadata [.github/workflows/update-claude-specs.yml:49]().
- Re-resolves dependencies via `uv lock` [.github/workflows/update-claude-specs.yml:50]().
- Opens or updates a draft pull request (`chore/update-claude-specs`) with the updates [.github/workflows/update-claude-specs.yml:42-72]().

### Dependency Governance & Stale Management
- **Dependabot (`dependabot.yml`)**: Configured to check for weekly updates on GitHub actions and `uv` Python packages [.github/dependabot.yml:1-14](). Python package updates are grouped together under `all-python-packages` [.github/dependabot.yml:11-14]().
- **Stale Issues & PRs (`stale.yml`)**: Runs daily at 04:42 UTC to mark issues and pull requests as stale after 15 days of inactivity, exempting items labeled with `autorelease: pending` [.github/workflows/stale.yml:1-30]().

Sources: [.github/workflows/update-claude-specs.yml:1-72](), [.github/dependabot.yml:1-14](), [.github/workflows/stale.yml:1-30]()

---

# Page: Documentation Site (Fern)

# Documentation Site (Fern)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/README.md](fern/README.md)
- [fern/docs.yml](fern/docs.yml)
- [fern/docs/assets/favicon.ico](fern/docs/assets/favicon.ico)
- [fern/docs/assets/header.jpeg](fern/docs/assets/header.jpeg)
- [fern/docs/assets/logo_dark.png](fern/docs/assets/logo_dark.png)
- [fern/docs/assets/logo_light.png](fern/docs/assets/logo_light.png)
- [fern/docs/pages/api-guide/tools.mdx](fern/docs/pages/api-guide/tools.mdx)
- [fern/docs/pages/configuration/advanced.mdx](fern/docs/pages/configuration/advanced.mdx)
- [fern/docs/pages/getting-started/how-it-works.mdx](fern/docs/pages/getting-started/how-it-works.mdx)
- [fern/docs/pages/installation/local.mdx](fern/docs/pages/installation/local.mdx)
- [fern/docs/pages/integrations/claude-code.mdx](fern/docs/pages/integrations/claude-code.mdx)
- [fern/docs/pages/integrations/claude-desktop.mdx](fern/docs/pages/integrations/claude-desktop.mdx)
- [fern/docs/pages/providers/api-route.mdx](fern/docs/pages/providers/api-route.mdx)
- [fern/docs/pages/providers/cheaperinference.mdx](fern/docs/pages/providers/cheaperinference.mdx)
- [fern/docs/pages/providers/daoxe.mdx](fern/docs/pages/providers/daoxe.mdx)
- [fern/docs/pages/providers/opper.mdx](fern/docs/pages/providers/opper.mdx)
- [fern/docs/pages/providers/orcarouter.mdx](fern/docs/pages/providers/orcarouter.mdx)
- [fern/docs/pages/providers/overview.mdx](fern/docs/pages/providers/overview.mdx)
- [fern/fern.config.json](fern/fern.config.json)
- [fern/generators.yml](fern/generators.yml)
- [private_gpt/server/chat_async/chat_async_router.py](private_gpt/server/chat_async/chat_async_router.py)
- [private_gpt/server/content/content_router.py](private_gpt/server/content/content_router.py)
- [private_gpt/server/skills/skill_models.py](private_gpt/server/skills/skill_models.py)
- [private_gpt/server/skills/skill_router.py](private_gpt/server/skills/skill_router.py)
- [private_gpt/server/tools/tool_router.py](private_gpt/server/tools/tool_router.py)

</details>



## Purpose and Scope
This page covers the technical architecture and configuration of PrivateGPT's documentation site powered by [Fern](https://buildwithfern.com). It details the organization of `fern.config.json`, `generators.yml`, navigation hierarchies in `docs.yml`, page structures under `./docs/pages/`, OpenAPI specification generation workflows via `make api-docs`, and the local preview and production publishing flows.

---

## 1. Fern Configuration & Generator Setup
The core Fern workspace configuration is rooted in the `fern/` directory [fern/README.md:1-5](). 

The global project identity and CLI version are defined in `fern.config.json`:
- Organization slug: `privategpt`
- CLI version pinning [fern/fern.config.json:1-4]()

API specifications and code generation targets are declared in `generators.yml`. This configuration links the OpenAPI specification file `openapi/openapi.json` to Fern's code generation engine to produce client SDKs (such as the Python SDK in `pgpt-sdk/python`) [fern/generators.yml:1-12]().

```mermaid
graph TD
  A["FernCLIWorkspace"] --> B["fern.config.json"]
  A --> C["generators.yml"]
  C --> D["OpenApiSpecInput: openapi/openapi.json"]
  C --> E["PythonSdkGenerator: fernapi/fern-python-sdk"]
  E --> F["TargetFileSystem: pgpt-sdk/python"]

  style A fill:none,stroke:black,stroke-width:1px
  style B fill:none,stroke:black,stroke-width:1px
  style C fill:none,stroke:black,stroke-width:1px
  style D fill:none,stroke:black,stroke-width:1px
  style E fill:none,stroke:black,stroke-width:1px
  style F fill:none,stroke:black,stroke-width:1px
```
*Figure 10.4.1: Fern generator data flow mapping configuration files to SDK outputs.*

Sources: `fern/fern.config.json:1-4]`, `fern/generators.yml:1-13]`, `fern/README.md:1-5]()`

---

## 2. Documentation Navigation & Layout (`docs.yml`)
The site layout, custom domains, redirects, and multi-tab navigation trees are governed by `fern/docs.yml`. 

### Key Structural Components
- **Instances & Domains**: Specifies production and custom domain mappings (`docs.privategpt.dev`) [fern/docs.yml:1-4]().
- **Redirects**: Maps legacy paths (e.g., `/overview/welcome/introduction`) to canonical destinations [fern/docs.yml:7-12]().
- **Tabs**: Defines top-level navigation sections: `manual`, `api-guide`, and `api-reference` [fern/docs.yml:13-26]().
- **Navigation Tree**: Hierarchically organizes sections (`Getting started`, `Installation Options`, `Configuration`, `Inference Providers`, etc.) and links each entry to Markdown/MDX files under `./docs/pages/` [fern/docs.yml:27-192]().

Sources: `fern/fern.config.json:1-4]`, `fern/docs.yml:1-192]()`

---

## 3. Page Structure & Markdown/MDX Content
Documentation pages are authored in Markdown/MDX format and stored in `fern/docs/pages/`. 

### Page Architecture and Components
Pages support standard Markdown frontmatter (title, description) [fern/fern.config.json:1-4](), as well as Fern-specific MDX components:
- `<CardGroup>` and `<Card>` for linking provider guides or sub-sections [fern/docs/pages/providers/overview.mdx:20-33]()
- `<Steps>` and `<Step>` for ordered installation or setup procedures [fern/docs/pages/providers/opper.mdx:25-67]()
- `<Tabs>` and `<Tab>` for multi-environment instructions (Package install, Docker, uv) [fern/docs/pages/providers/opper.mdx:32-61]()
- `<Note>`, `<Tip>`, and `<Warning>` callouts [fern/docs/pages/providers/overview.mdx:74-80]()

Adding a new page requires placing the `.mdx` file within `./docs/pages/` and registering its path and slug under the appropriate `section` in `fern/docs.yml` [fern/README.md:13-25]().

Sources: `fern/README.md:13-26]`, `fern/docs/pages/providers/overview.mdx:1-117]`, `fern/docs/pages/providers/opper.mdx:1-76]()`

---

## 4. OpenAPI Generation & SDK/API Reference Pipeline
The API Reference tab relies on an up-to-date OpenAPI schema generated directly from the FastAPI application.

```mermaid
graph TD
  A["FastAPIApp: private_gpt.server.app"] --> B["OpenApiExportScript: make api-docs"]
  B --> C["OpenApiJsonOutput: fern/openapi/openapi.json"]
  C --> D["FernCheckValidation: fern check"]
  C --> E["FernGenerateSDK: fern generate"]
  E --> F["ClientSdkArtifacts: pgpt-sdk/python"]

  style A fill:none,stroke:black,stroke-width:1px
  style B fill:none,stroke:black,stroke-width:1px
  style C fill:none,stroke:black,stroke-width:1px
  style D fill:none,stroke:black,stroke-width:1px
  style E fill:none,stroke:black,stroke-width:1px
  style F fill:none,stroke:black,stroke-width:1px
```
*Figure 10.4.2: OpenAPI specification generation pipeline linking the FastAPI backend to Fern validation and SDK generation.*

### Automation Workflow
1. **Refresh Spec**: Running `make api-docs` from the repository root extracts the latest FastAPI schema into `fern/openapi/openapi.json` [fern/README.md:7-9]().
2. **Local Validation**: Executing `fern check` inside the `fern/` directory validates syntax, links, and schema integrity [fern/README.md:10]().
3. **SDK Generation**: Fern generators consume the validated specification to update client libraries [fern/generators.yml:1-12]().

Sources: `fern/README.md:1-26]`, `fern/generators.yml:1-13]()`

---

## 5. Preview and Publish Flows
Maintenance and deployment of the documentation site follow a defined verification and publishing lifecycle:

- **Local Validation**: Contributors run `fern check` inside the `fern` directory to verify document integrity, cross-references, and navigation tree validity against `fern/docs.yml` [fern/README.md:10]().
- **Continuous Integration / Publishing**: Fern's automated CI integration builds and publishes documentation updates directly to `docs.privategpt.dev` and `privategpt.docs.buildwithfern.com` upon merging to the main branch [fern/docs.yml:1-4]().

Sources: `fern/docs.yml:1-4]`, `fern/README.md:7-12]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fern/docs/pages/api-reference/api-reference.mdx](fern/docs/pages/api-reference/api-reference.mdx)
- [fern/docs/pages/api-reference/sdks.mdx](fern/docs/pages/api-reference/sdks.mdx)
- [private_gpt/components/chat/models/chat_config_models.py](private_gpt/components/chat/models/chat_config_models.py)
- [private_gpt/components/embedding/embedding_component.py](private_gpt/components/embedding/embedding_component.py)
- [private_gpt/components/engines/chat/async_chat_engine.py](private_gpt/components/engines/chat/async_chat_engine.py)
- [private_gpt/components/engines/chat/chat_engine.py](private_gpt/components/engines/chat/chat_engine.py)
- [private_gpt/components/llm/llm_component.py](private_gpt/components/llm/llm_component.py)
- [private_gpt/components/node_store/node_store_component.py](private_gpt/components/node_store/node_store_component.py)
- [private_gpt/events/models/_content_blocks.py](private_gpt/events/models/_content_blocks.py)
- [private_gpt/server/embeddings/embeddings_router.py](private_gpt/server/embeddings/embeddings_router.py)
- [private_gpt/server/health/health_router.py](private_gpt/server/health/health_router.py)
- [private_gpt/server/ingest/ingest_router.py](private_gpt/server/ingest/ingest_router.py)
- [private_gpt/server/ingest/ingest_service.py](private_gpt/server/ingest/ingest_service.py)
- [private_gpt/settings/settings.py](private_gpt/settings/settings.py)
- [settings.yaml](settings.yaml)
- [tests/engines/test_async_chat_engine.py](tests/engines/test_async_chat_engine.py)
- [tests/models/anthropic/openapi_drift_whitelist.json](tests/models/anthropic/openapi_drift_whitelist.json)
- [tests/models/anthropic/registry.py](tests/models/anthropic/registry.py)
- [tests/server/ingest/test_ingest_routes.py](tests/server/ingest/test_ingest_routes.py)

</details>



## Purpose and Scope
This wiki page establishes precise definitions for codebase-specific terms, domain concepts, architectural abstractions, and internal jargon used throughout the PrivateGPT repository. Each entry details the technical role, data structures, and underlying implementation components referenced across the API layer, chat engine, ingestion pipelines, and tool runtimes.

---

## 1. Data, Storage & Ingestion Terms

### Artifact
An **Artifact** represents a distinct logical document, unit of content, or file slice ingested into the system under a specific collection [private_gpt/server/ingest/ingest_router.py:85-94](). Managed by `IngestService` [private_gpt/server/ingest/ingest_service.py:31-60]() and indexed via `VectorArtifactIndex`, artifacts allow fine-grained tracking, deletion, and vector index population per source file or raw text snippet.

### Collection
A **Collection** is a namespace grouping multiple related artifacts together for isolation, vector search scoping, and node storage management [private_gpt/server/ingest/ingest_router.py:95-101]() [private_gpt/settings/settings.py:143-144](). Collections provide the top-level partitioning key in vector databases like Qdrant.

### Multitenancy
**Multitenancy** defines how data separation is enforced across multiple users or tenants within the vector store and document stores [private_gpt/settings/settings.py:137-145](). PrivateGPT supports logical multitenancy (`logical`), where tenancy separation is maintained via collection naming and metadata filters.

### Docling
**Docling** is an advanced document conversion and parsing backend used for parsing complex layouts, tables, and hybrid PDFs [private_gpt/settings/settings.py:157-163](). Configured via `docling` settings blocks, it interacts either via local bindings or a remote Docling API service (`api_base`) to convert raw binaries into clean markdown or text nodes.

```mermaid
graph TD
    Client["ClientRequest"] -->|"/v1/artifacts"| IngestRouter["private_gpt/server/ingest/ingest_router.py"]
    IngestRouter -->|Validate IngestBody| IngestService["private_gpt/server/ingest/ingest_service.py"]
    IngestService -->|Make Index| VectorIndex["VectorArtifactIndex"]
    VectorIndex -->|Store Nodes| VectorStore["VectorStoreComponent"]
    VectorIndex -->|Store Metadata| NodeStore["NodeStoreComponent"]

    subgraph "Data Storage Space"
        VectorStore
        NodeStore
    end
```
*Diagram 1: Artifact & Collection Processing Flow from API to Storage*

Sources:
- `private_gpt/server/ingest/ingest_router.py`
- `private_gpt/server/ingest/ingest_service.py`
- `private_gpt/settings/settings.py`

---

## 2. Chat Engine & Execution Terms

### Interceptor Phase
An **Interceptor Phase** defines a specific execution hook in the chat loop lifecycle where request or response payloads are intercepted, inspected, or mutated (e.g., system prompt injection, document preprocessing, tool schema coercion) [private_gpt/components/engines/chat/models/chat_phase.py]() [private_gpt/components/engines/chat/async_chat_engine.py:48-72]().

### Content Block
A **Content Block** represents a granular typed segment of a message or event stream (such as `TextBlock`, `ToolUseBlock`, `ToolResultBlock`, `ThinkingBlock`) [private_gpt/events/models/_content_blocks.py:51-60](). Content blocks standardize how text deltas, citations, and tool interactions are serialized over Server-Sent Events (SSE).

### Checkpoint
A **Checkpoint** (`_IterationCheckpoint` / `AsyncChatCheckpoint`) is an immutable snapshot of chat execution state (`ChatInputState`, `ChatRuntimeState`, iteration counts, and pending async tool execution payloads) used to pause, persist, and resume long-running or asynchronous chat loops [private_gpt/components/engines/chat/async_chat_engine.py:161-191]().

### ChatStatus
**ChatStatus** tracks the active phase of a chat execution task (e.g., running, waiting for tools, completed, or failed), enabling asynchronous workers and event orchestrators to manage job lifecycles [private_gpt/components/engines/chat/models/chat_state.py:79]() [private_gpt/components/engines/chat/async_chat_engine.py:78-80]().

```mermaid
graph TD
    Start["RunStart"] --> CheckpointStart["AsyncChatCheckpoint:START"]
    CheckpointStart --> Iteration["RunIteration"]
    Iteration --> InterceptorPhase["InterceptorPhase: Request/Response"]
    InterceptorPhase --> LLMCall["LLM Inference Call"]
    LLMCall --> CheckpointTools["AsyncChatCheckpoint:TOOLS"]
    CheckpointTools -->|Pending Tools| Waiting["Status: WAITING"]
    Waiting -->|Tools Resolved| Resume["Resume Execution"]
    Resume --> Iteration

    subgraph "Execution Space"
        AsyncEngine["private_gpt/components/engines/chat/async_chat_engine.py"]
        ChatState["private_gpt/components/engines/chat/models/chat_state.py"]
    end
```
*Diagram 2: Chat Execution Engine Interceptor Pipeline and Checkpoint Flow*

Sources:
- `private_gpt/components/engines/chat/async_chat_engine.py`
- `private_gpt/components/engines/chat/models/chat_state.py`
- `private_gpt/events/models/_content_blocks.py`

---

## 3. Models & Discovery Terms

### Auto-Discovery
**Auto-Discovery** is the automated runtime inspection of an OpenAI-compatible inference server's `/v1/models` endpoint to discover available LLM and embedding models without manual static configuration [private_gpt/components/llm/llm_component.py:46-58]() [private_gpt/components/embedding/embedding_component.py:32-47](). Handled by `LLMComponent` and `EmbeddingComponent`, it dynamically populates registries during bootstrap.

### Warm Profile
A **Warm Profile** refers to pre-initialized model instances, tokenizer functions, and factory bindings held in memory (`LLMRegistry` / `EmbeddingRegistry`) to eliminate cold-start latency during inference requests [private_gpt/components/llm/llm_component.py:70-93]().

Sources:
- `private_gpt/components/llm/llm_component.py`
- `private_gpt/components/embedding/embedding_component.py`

---

## 4. Tools, Skills & Interoperability Terms

### Primitive
A **Primitive** refers to core capability endpoints (such as vector search, raw text extraction, or chunk retrieval) exposed under `/v1/primitives/*` routers that provide foundational building blocks for higher-level agentic workflows.

### Skill
A **Skill** represents a modular capability package consisting of parsing instructions, validation rules, and schema definitions that can be dynamically loaded or injected into chat execution loops to guide assistant behavior.

### MCP (Model Context Protocol)
**MCP** is an open protocol standard integrated into PrivateGPT (`private_gpt/server/mcp/`) allowing the connection of local or remote MCP servers to expose tools, resources, and prompts directly to the chat engine [private_gpt/components/chat/models/chat_config_models.py:31]().

### Tool Runtime & Execution
The **Tool Runtime** manages the sandbox environment, argument serialization, and secure execution of tools (such as bash execution, code interpreters, or database queries). `ToolExecutionMetadata` serializes function arguments and rebuild callables across task boundaries [private_gpt/components/chat/models/chat_config_models.py:123-176]().

### Stateful vs. Stateless Task
- **Stateful Task**: Background tasks (Celery/Arq) that maintain persistent execution state, leased resources, and checkpoint records across worker restarts.
- **Stateless Task**: Ephemeral execution tasks that process inputs synchronously or within a single transaction without persisting intermediate checkpoints.

### Drift Whitelist
The **Drift Whitelist** (`tests/models/anthropic/openapi_drift_whitelist.json`) is a validation exception file used during CI test suites to permit intentional schema differences or extensions between PrivateGPT's generated OpenAPI specification and the strict Anthropic API reference specification.

Sources:
- `private_gpt/components/chat/models/chat_config_models.py`
- `tests/models/anthropic/openapi_drift_whitelist.json`