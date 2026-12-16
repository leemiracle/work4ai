# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LEGAL_NOTICE.md](LEGAL_NOTICE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



GPT4Free (g4f) is a community-driven project that aggregates multiple accessible providers and interfaces to make working with modern LLMs and media-generation models easier and more flexible. The system functions as a multi-provider router and abstraction layer, enabling applications to interact with dozens of AI services through a single API. The project provides OpenAI-compatible interfaces, automatic provider failover, and handles provider-specific authentication requirements like HAR files and browser automation.

The system is designed to:
- Abstract provider-specific API differences behind common interfaces.
- Automatically route model requests to appropriate providers.
- Handle authentication across diverse provider requirements (HAR files, OAuth2, browser automation, API keys).
- Provide failover and retry mechanisms when providers fail.
- Support text generation, image generation, audio processing, and vision models.
- Expose functionality through multiple interfaces (Python client, HTTP API, web GUI, CLI, MCP server).

**Sources:** [README.md:29-32](), [README.md:74-82](), [g4f/__init__.py:27-118]()

---

## Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Multi-Provider Aggregation** | Integrates 40+ AI service providers | [g4f/Provider/__init__.py:9-265]() |
| **Automatic Model Registry** | Registry for discovery and alias resolution | [g4f/models.py:9-67]() |
| **Provider Routing** | Intelligent selection based on model and capability | [g4f/client/service.py:17-18]() |
| **Failover & Retry** | Automatic provider rotation on failure | [g4f/Provider/__init__.py:4-6]() |
| **OpenAI Compatibility** | FastAPI server mimics OpenAI API structure | [setup.py:82-82]() |
| **Authentication Management** | HAR files, cookies, and browser automation | [g4f/cookies.py:1-13](), [g4f/Provider/needs_auth/__init__.py:1-34]() |
| **Streaming Support** | Async generators for streaming responses | [g4f/__init__.py:65-118]() |
| **Media Generation** | Image, audio, video generation capabilities | [g4f/models.py:101-115]() |
| **Multiple Interfaces** | Python clients, HTTP API, web GUI, CLI, MCP | [setup.py:124-130]() |
| **Docker Deployment** | Full and slim images with persistent storage | [README.md:106-144]() |

**Sources:** [README.md:74-82](), [g4f/models.py:9-115](), [g4f/Provider/__init__.py:9-265]()

---

## System Architecture

The following diagram maps the major system components to their code implementations:

```mermaid
graph TB
    subgraph "EntryPoints"
        CLI["CLI Commands<br/>'g4f.cli:main'<br/>g4f=g4f.cli:main"]
        WebGUI["Web GUI<br/>'g4f.gui.run'<br/>Flask server"]
        FastAPI["FastAPI Server<br/>'g4f.api.run'<br/>OpenAI-compatible"]
        MCP["MCP Server<br/>'g4f.mcp.server:main'<br/>Model Context Protocol"]
    end
    
    subgraph "ClientLayer"
        Client["'g4f.client.Client'"]
        AsyncClient["'g4f.client.AsyncClient'"]
        ChatCompletion["'g4f.ChatCompletion'"]
    end
    
    subgraph "CoreOrchestration"
        ModelRegistry["'ModelRegistry'<br/>'g4f.models.ModelRegistry'<br/>_models, _aliases"]
        Service["'get_model_and_provider'<br/>'g4f.client.service'"]
        RetryProviders["Retry Providers<br/>'IterListProvider'<br/>'RotatedProvider'"]
    end
    
    subgraph "ProviderLayer"
        BaseProvider["'BaseProvider'<br/>'AsyncGeneratorProvider'"]
        NeedsAuth["Authenticated Providers<br/>'g4f/Provider/needs_auth/'<br/>'OpenaiChat', 'Gemini'"]
        NoAuth["Public Providers<br/>'Pollinations', 'DeepInfra'<br/>'Cloudflare'"]
        Templates["Templates<br/>'OpenaiTemplate'"]
    end
    
    subgraph "Authentication"
        CookieMgr["'get_cookies'<br/>'set_cookies'"]
    end
    
    CLI --> ChatCompletion
    WebGUI --> ChatCompletion
    FastAPI --> AsyncClient
    MCP --> NeedsAuth
    
    Client --> ChatCompletion
    AsyncClient --> ChatCompletion
    ChatCompletion --> Service
    
    Service --> ModelRegistry
    Service --> RetryProviders
    
    RetryProviders --> NeedsAuth
    RetryProviders --> NoAuth
    
    NeedsAuth --> CookieMgr
    Templates -.-> NeedsAuth
    Templates -.-> NoAuth
```

**Architecture Notes:**

1. **Entry Points**: Primary entry points defined in `setup.py` provide CLI commands like `g4f` and `g4f-mcp` [setup.py:124-130]().
2. **Client Layer**: Synchronous `Client` and asynchronous `AsyncClient` classes provide the primary user interface [g4f/client/__init__.py:10]().
3. **Core Orchestration**: `ModelRegistry` maintains the model catalog [g4f/models.py:9-67](), while `get_model_and_provider` performs routing [g4f/client/service.py:17]().
4. **Provider Layer**: Base classes define the interface [g4f/Provider/__init__.py:3-6](), with concrete implementations divided into those needing authentication and public ones [g4f/Provider/__init__.py:9-265]().
5. **Authentication**: Managed via cookie utilities that interact with local storage or browser sessions [g4f/cookies.py:1-13]().

**Sources:** [g4f/__init__.py:27-118](), [g4f/models.py:9-115](), [g4f/Provider/__init__.py:1-265](), [setup.py:124-130]()

---

## Component Overview

### Model Registry System

The `ModelRegistry` class provides automatic model discovery and registration:

```mermaid
graph LR
    ModelDef["Model Instance<br/>'Model(name, base_provider, best_provider)'"]
    PostInit["'__post_init__()'<br/>g4f/models.py:90"]
    Registry["'ModelRegistry._models'<br/>Dict[str, Model]"]
    Aliases["'ModelRegistry._aliases'<br/>Dict[str, str]"]
    
    ModelDef --> PostInit
    PostInit --> Registry
    PostInit --> Aliases
    
    GetModel["'ModelRegistry.get(name)'<br/>g4f/models.py:25"]
    Registry --> GetModel
    Aliases --> GetModel
```

**Key Methods:**
- `ModelRegistry.register(model, aliases)` - Registers a model and optional aliases [g4f/models.py:15-23]().
- `ModelRegistry.get(name)` - Retrieves model by name or alias [g4f/models.py:25-31]().
- `Model.__post_init__()` - Auto-registers model after dataclass initialization [g4f/models.py:90-93]().

**Model Types:**
- `Model` - Base text generation model [g4f/models.py:71-84]().
- `ImageModel` - Image generation models [g4f/models.py:101-102]().
- `AudioModel` - Audio processing models [g4f/models.py:105-106]().
- `VideoModel` - Video generation models [g4f/models.py:109-110]().
- `VisionModel` - Vision-capable models [g4f/models.py:113-114]().

**Sources:** [g4f/models.py:9-115]()

### Provider System

The provider hierarchy implements the abstraction layer:

| Base Class | Purpose | Key Methods | File Location |
|------------|---------|-------------|---------------|
| `BaseProvider` | Interface definition | `working`, `url` | [g4f/Provider/__init__.py:3]() |
| `AsyncGeneratorProvider` | Async streaming base | `create_async_generator` | [g4f/Provider/__init__.py:5]() |
| `IterListProvider` | Failover list | Iterates through providers | [g4f/Provider/__init__.py:4]() |
| `RetryProvider` | Retry logic | Handles retries across providers | [g4f/Provider/__init__.py:4]() |

**Provider Categories:**
- **Authenticated** (`g4f/Provider/needs_auth/`): Require API keys, cookies, or tokens [g4f/Provider/__init__.py:15-265]().
- **Public** (`g4f/Provider/`): No authentication required (e.g., `DeepInfra`, `Cloudflare`) [g4f/Provider/__init__.py:67-103]().
- **Local**: Local inference backends like `Ollama` [g4f/Provider/__init__.py:217]().

**Sources:** [g4f/Provider/__init__.py:1-265]()

### Request Processing Pipeline

The following sequence diagram shows the request flow from client to provider:

```mermaid
sequenceDiagram
    participant User
    participant Client as "ChatCompletion<br/>g4f/__init__.py"
    participant Prepare as "ChatCompletion._prepare_request()<br/>g4f/__init__.py:29"
    participant Service as "get_model_and_provider()<br/>g4f/client/service.py"
    participant Registry as "ModelRegistry.get()<br/>g4f/models.py:25"
    participant Provider as "Specific Provider<br/>e.g. 'OpenaiChat'"
    
    User->>Client: create(model, messages, **kwargs)
    Client->>Prepare: _prepare_request()
    Prepare->>Service: get_model_and_provider()
    Service->>Registry: ModelRegistry.get(model_name)
    Registry-->>Service: Model instance
    Service-->>Prepare: model, provider
    Prepare-->>Client: model, provider, kwargs
    
    Client->>Provider: method(model, messages, **kwargs)
    Provider-->>Client: yield response chunks
    Client-->>User: Response (stream or concatenated)
```

**Key Steps:**
1. **Request Preparation**: `ChatCompletion._prepare_request()` normalizes parameters and resolves images into the `media` kwarg [g4f/__init__.py:29-62]().
2. **Provider Selection**: `get_model_and_provider()` resolves model strings to `Model` objects and selects the best provider [g4f/client/service.py:17]().
3. **Model Lookup**: `ModelRegistry.get()` retrieves the model configuration including its `best_provider` [g4f/models.py:25-31]().
4. **Provider Execution**: The selected provider's execution method (sync or async) handles the actual request [g4f/__init__.py:87-89, 114-118]().

**Sources:** [g4f/__init__.py:27-118](), [g4f/models.py:25-31](), [g4f/client/service.py:17]()

---

## Core Data Structures

### Model Configuration

Each `Model` instance contains:
- `name` (str): Canonical model identifier.
- `base_provider` (str): Provider organization name.
- `best_provider` (ProviderType): The preferred provider, often an `IterListProvider` for failover [g4f/models.py:71-84]().

Example:
```python
gpt_4 = Model(
    name="gpt-4",
    base_provider="OpenAI",
    best_provider=IterListProvider(["CopilotApp", "Yqcloud", "OpenaiChat"]),
)
```
[g4f/models.py:157-161]()

### Provider Interface

Providers implement the `BaseProvider` interface. Many use `IterListProvider` to wrap multiple sources for a single model name, providing automatic fallback if the first provider in the list is unavailable [g4f/models.py:118-135]().

**Sources:** [g4f/models.py:71-161](), [g4f/Provider/__init__.py:1-265]()

---

## Deployment and Interfaces

| Interface | Entry Point | Purpose |
|-----------|-------------|---------|
| **Python Client** | `g4f.client.Client` | Direct library usage in Python apps [g4f/__init__.py:10]() |
| **CLI** | `g4f` command | Command-line interaction [setup.py:126]() |
| **Web GUI** | `g4f.gui` | Flask-based browser interface [setup.py:83-88]() |
| **Interference API** | `g4f.api` | OpenAI-compatible FastAPI server [setup.py:82-82]() |
| **MCP Server** | `g4f-mcp` command | Model Context Protocol for tool integration [setup.py:127]() |

**Docker Deployment:**
- **Full image**: `hlohaus789/g4f:latest` includes browser automation [README.md:116-124]().
- **Slim image**: `hlohaus789/g4f:latest-slim` for lightweight environments [README.md:130-140]().

**Sources:** [README.md:106-144](), [setup.py:124-130]()

---

## Installation Requirements

The package uses a modular dependency system:

**Core Dependencies** ([setup.py:12-18]()):
`requests`, `aiohttp`, `brotli`, `pycryptodome`, `nest-asyncio2`.

**Optional Extras:**
- `g4f[all]`: Full installation including browser automation and all providers [setup.py:21-47]().
- `g4f[slim]`: Optimized for size, including essential API and GUI components [setup.py:48-70]().
- `g4f[api]`: FastAPI and Uvicorn for server deployments [setup.py:82-82]().
- `g4f[gui]`: Flask and UI dependencies [setup.py:83-88]().

**Sources:** [setup.py:12-104]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides an introduction to g4f (GPT4Free) and guides you through the initial steps of installing, configuring, and using the system. It covers the basic concepts, available interfaces, and your first API calls.

**Scope**: This page introduces installation options, system interfaces, and basic usage patterns. For detailed installation instructions for specific platforms, see [Installation](#2.1). For more comprehensive code examples and patterns, see [Quick Start Examples](#2.2). For environment configuration and advanced settings, see [Configuration](#2.3).

---

## Prerequisites

Before installing g4f, ensure your system meets these requirements:

**Required**:
- Python 3.10 or higher ([download](https://www.python.org/downloads/)) [README.md:104-104]()
- pip package manager (included with Python)
- Internet connection for provider access

**Optional** (depending on providers used):
- Google Chrome or Chromium browser (for providers requiring browser automation) [README.md:105-105]()
- Docker (for containerized deployment) [README.md:106-106]()

**Platform Support**:
- Linux (x86_64, ARM64) [README.md:107-107]()
- macOS (Intel, Apple Silicon) [setup.py:180-181]()
- Windows (x86_64) [setup.py:182-182]()

Sources: [README.md:103-109](), [setup.py:175-183]()

---

## Installation Overview

g4f offers multiple installation methods to suit different deployment scenarios:

| Method | Use Case | Advantages | Reference |
|--------|----------|------------|-----------|
| **Docker** | Production, isolated environment | Pre-configured, includes browser automation, easy updates | [Installation](#2.1) |
| **PyPI (pip)** | Development, Python projects | Quick setup, integrates with existing Python code | [Installation](#2.1) |
| **Windows .exe** | Windows users without Python | No dependencies, standalone executable | [Installation](#2.1) |
| **Source** | Contributors, development | Latest features, customizable | [Installation](#2.1) |

**Quick Install** (PyPI):
```bash
pip install -U g4f[all]
```

The `[all]` extra installs all optional dependencies, including `fastapi`, `uvicorn`, and `flask` [setup.py:20-46](). For minimal installations, use `g4f[slim]`, `g4f[api]`, `g4f[gui]`, or combine extras.

Sources: [README.md:112-152](), [setup.py:20-97]()

---

## System Entry Points

g4f provides multiple interfaces for interacting with AI models. Choose the interface that best fits your use case:

### Interface Architecture
The following diagram maps natural language entry points to specific code entities within the `g4f` package.

High-Level System Access Points
```mermaid
graph TB
    User["User / Application"]
    
    subgraph "g4f Entry Points"
        PythonClient["Python Client<br/>"g4f.client.Client"<br/>"g4f.client.AsyncClient""]
        ChatCompletion["Static API<br/>"g4f.ChatCompletion""]
        WebGUI["Web GUI<br/>"g4f.gui.run.run_gui"<br/>Port 8080"]
        FastAPI["FastAPI Server<br/>"g4f.api.run.run_api"<br/>Port 1337"]
        CLI["Command Line<br/>"g4f.cli:main"<br/>"g4f" command"]
        JSClient["JavaScript Client<br/>g4f.dev distribution"]
    end
    
    subgraph "Core System"
        ProviderLayer["Provider System<br/>"g4f.providers.types.ProviderType""]
    end
    
    User --> PythonClient
    User --> ChatCompletion
    User --> WebGUI
    User --> FastAPI
    User --> CLI
    User --> JSClient
    
    PythonClient --> ProviderLayer
    ChatCompletion --> ProviderLayer
    WebGUI --> ProviderLayer
    FastAPI --> ProviderLayer
    CLI --> ProviderLayer
    JSClient --> ProviderLayer
```
Sources: [g4f/__init__.py:12-16](), [setup.py:117-123]()

### Python Client Library

The primary interface for Python applications. Provides synchronous and asynchronous clients:

- **`g4f.client.Client`**: Synchronous client for simple scripts and applications [g4f/__init__.py:12-12]()
- **`g4f.client.AsyncClient`**: Asynchronous client for concurrent operations and web servers [g4f/__init__.py:12-12]()

```python
from g4f.client import Client, AsyncClient

# Synchronous
client = Client()
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)

# Asynchronous
async_client = AsyncClient()
response = await async_client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
```

### Static ChatCompletion API

The `g4f.ChatCompletion` class provides static methods for quick, simple requests without instantiating a client [g4f/__init__.py:29-29]():

```python
import g4f

response = g4f.ChatCompletion.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
```
Sources: [g4f/__init__.py:29-92]()

### Web GUI

Browser-based chat interface for interactive use. It is powered by a Flask backend, utilizing `flask[async]` and `werkzeug` [setup.py:31-32]().

### FastAPI / Interference API

OpenAI-compatible REST API for integration with tools and frameworks that expect OpenAI's API format. It uses `fastapi` and `uvicorn` [setup.py:33-34]():

```bash
python -m g4f --port 1337
```

### Command Line Interface

Terminal commands for quick operations, defined in `setup.py` entry points [setup.py:117-123]():

```bash
# Start GUI
g4f gui --port 8080

# Start MCP server
g4f-mcp
```

Sources: [g4f/__init__.py:29-120](), [setup.py:31-46](), [setup.py:117-123]()

---

## Core Concepts

Understanding these fundamental concepts will help you effectively use g4f:

### Request Data Flow
This diagram illustrates how user-provided data is processed by the `ChatCompletion` logic.

Mapping Data to Code Entities
```mermaid
graph LR
    subgraph "Request Flow"
        Message[""g4f.typing.Messages"<br/>List of dicts<br/>{role, content}"]
        Model[""g4f.models.Model"<br/>String identifier<br/>e.g., 'gpt-4o'"]
        Provider[""g4f.providers.types.ProviderType"<br/>"get_model_and_provider()"<br/>Resourced Backend"]
    end
    
    Message --> Request[""ChatCompletion.create()""]
    Model --> Request
    Provider --> Request
    
    Request --> Response[""g4f.typing.CreateResult"<br/>Generator or String"]
    Response --> Content[""g4f.providers.helper.concat_chunks"<br/>Concatenated text"]
```
Sources: [g4f/__init__.py:13-19](), [g4f/client/service.py:35-164]()

### Messages

Messages are the conversation history passed to the model. Each message is a dictionary with `role` and `content`. These are typed as `Messages` [g4f/__init__.py:13-13]().

### Models

Models are identified by string names. g4f supports numerous models across different providers. The `g4f.models` module contains `Model` objects with metadata [g4f/__init__.py:11-11]().

### Providers

Providers are the backend services that handle requests. The system uses `get_model_and_provider` to resolve which provider to use based on the requested model and availability [g4f/__init__.py:19-19]().

Sources: [g4f/__init__.py:11-19](), [g4f/client/service.py:35-164]()

---

## Your First Request

### Basic Example

```python
from g4f.client import Client

# 1. Create client instance
client = Client()

# 2. Make request
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Explain quantum computing in one sentence"}]
)

# 3. Access the response
print(response.choices[0].message.content)
```

### Streaming Responses

For real-time output, use `stream=True`. The `ChatCompletion.create` method handles chunk concatenation via `concat_chunks` automatically if streaming is disabled [g4f/__init__.py:67-91]().

```python
from g4f.client import Client

client = Client()

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Write a haiku about coding"}],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

Sources: [g4f/__init__.py:17-17](), [g4f/__init__.py:67-92]()

---

## Working with Environment Variables

g4f supports configuration via environment variables. The `ChatCompletion` class checks for `G4F_PROXY` if no proxy is provided in the call arguments [g4f/__init__.py:57-60](). 

| Variable | Purpose | Example |
|----------|---------|---------|
| `G4F_PROXY` | HTTP/SOCKS proxy for requests | `http://localhost:8080` |
| `G4F_API_KEY` | Key for the Interference API | `your-secret-key` |
| `G4F_VERSION` | Package version (build-time) | `0.3.x.x` |

Sources: [g4f/__init__.py:57-60](), [setup.py:106-106]()

---

## Dependencies

g4f has a core set of requirements and several optional extras defined in `setup.py`.

### Core Dependencies [setup.py:12-18]()
- `requests`, `aiohttp`, `brotli`, `pycryptodome`, `nest-asyncio2`.

### Optional Extras [setup.py:20-97]()
- `[all]`: Comprehensive set including `curl_cffi`, `fastapi`, `flask`, `beautifulsoup4`, etc.
- `[slim]`: Optimized set for container environments [requirements-slim.txt:1-23]().
- `[api]`: `fastapi`, `uvicorn`, `loguru`, `PyYAML` [setup.py:74-74]().
- `[gui]`: `flask[async]`, `werkzeug`, `beautifulsoup4`, `pillow` [setup.py:75-80]().

Sources: [setup.py:12-97](), [requirements.txt:1-24](), [requirements-slim.txt:1-23]()

---

## Next Steps

1. **Installation**: Detailed platform instructions at [Installation](#2.1).
2. **Examples**: Comprehensive patterns at [Quick Start Examples](#2.2).
3. **Configuration**: Advanced settings at [Configuration](#2.3).
4. **Client Library**: Deep dive at [Python Client](#4.1).
5. **Providers**: Internal routing details at [Model & Provider System](#7).

Sources: [README.md:31-70]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker-compose-slim.yml](docker-compose-slim.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-armv7](docker/Dockerfile-armv7)
- [docker/Dockerfile-slim](docker/Dockerfile-slim)
- [docker/supervisor-api.conf](docker/supervisor-api.conf)
- [docker/supervisor.conf](docker/supervisor.conf)
- [docker/update.sh](docker/update.sh)
- [etc/tool/update.py](etc/tool/update.py)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [requirements-min.txt](requirements-min.txt)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides comprehensive technical installation instructions for g4f (GPT4Free) across different platforms and deployment methods. Installation options include Docker containers (full and slim), Windows executables, Python package installation via `pip`, source-based installation, and standalone binaries.

For configuration after installation, see **2.3 Configuration**. For basic usage examples, see **2.2 Quick Start Examples**.

Sources: [README.md:112-152](), [setup.py:1-183]()

---

## Prerequisites & Compatibility

**System Requirements:**
- **Python 3.10+** is required for non-Docker package installations [README.md:104]().
- **Google Chrome/Chromium** is required for provider integrations utilizing browser automation [README.md:105]().
- **Docker & Docker Compose** are required for containerized deployments [README.md:106]().

**Core Dependency Stack:**
The Python package configuration defines baseline requirements (`INSTALL_REQUIRE`) and optional modules (`EXTRA_REQUIRE`) in `setup.py` [setup.py:12-97]() and `requirements.txt` [requirements.txt:1-24]():
- `requests`, `aiohttp`, `curl_cffi`: HTTP client layers supporting TLS impersonation [setup.py:13-22]().
- `pycryptodome`, `cryptography`: Cryptographic utilities for session and token generation [setup.py:16](), [setup.py:45]().
- `fastapi`, `uvicorn`, `websockets`: Provides the Inference REST API and WebSocket routes [setup.py:33-35]().
- `flask[async]`, `werkzeug`: Powers the web GUI backend [setup.py:31-32]().

Sources: [README.md:103-110](), [setup.py:12-97](), [requirements.txt:1-24]()

---

## Installation Methods Overview

The following diagram maps high-level installation approaches to their underlying configuration files and package entry points within the codebase.

Title: Installation Entry Points and Code Associations
```mermaid
graph TD
    subgraph "Installation_Methods"
        PIP["pip install g4f[all]"]
        DOCKER["Docker Container"]
        SLIM_DOCKER["Slim Docker Image"]
        WIN_EXE["Windows g4f.exe"]
        SRC["Source Git Clone"]
    end
    
    subgraph "Configuration_Files"
        SETUP_PY["setup.py"]
        REQ["requirements.txt"]
        REQ_SLIM["requirements-slim.txt"]
        DOCKERFILE["docker/Dockerfile"]
        DOCKERFILE_SLIM["docker/Dockerfile-slim"]
    end

    subgraph "Code_Entities"
        CLI_ENTRY["g4f.cli:main"]
        MCP_ENTRY["g4f.mcp.server:main"]
        TRAY_ENTRY["g4f.tray:_tray_main"]
        CHAT_COMP["g4f.ChatCompletion"]
    end

    PIP --> SETUP_PY
    DOCKER --> DOCKERFILE
    SLIM_DOCKER --> DOCKERFILE_SLIM
    DOCKERFILE --> REQ
    DOCKERFILE_SLIM --> REQ_SLIM
    SRC --> REQ
    WIN_EXE --> CLI_ENTRY
    
    SETUP_PY --> CLI_ENTRY
    REQ --> CLI_ENTRY
    CLI_ENTRY --> CHAT_COMP
    SETUP_PY --> MCP_ENTRY
    SETUP_PY --> TRAY_ENTRY
```

Sources: [setup.py:117-123](), [docker/Dockerfile:1-54](), [docker/Dockerfile-slim:1-50](), [requirements.txt:1-24]()

---

## Docker Installation (Recommended)

Docker isolates browser dependencies, TLS fingerprinting packages (`curl_cffi`), and media tooling (`ffmpeg`).

### Full Docker Image
The full image uses `selenium/node-chrome` as a base and includes an X11/Fluxbox desktop environment accessible via VNC for manual provider logins [docker/Dockerfile:1]().

**Deployment via Docker Compose:**
`docker-compose.yml` configures service binding for ports `8080` (API/GUI), `1337` (alternate API mapping), and `7900` (VNC Desktop), along with shared memory limits (`shm_size: 2gb`) [docker-compose.yml:1-15]().

```bash
docker-compose up -d
```

**Implementation Details:**
- **Base Image:** `selenium/node-chrome` [docker/Dockerfile:1]().
- **Process Supervision:** Relies on `supervisor` configs (`docker/supervisor.conf` and `docker/supervisor-api.conf`) to execute both the Selenium node and the FastAPI server [docker/Dockerfile:29-30]().
- **Persistent Volumes:** Mounts `/app/har_and_cookies` and `/app/generated_media` to preserve session tokens and generated outputs across container restarts [README.md:116-133]().

### Slim Docker Image
The slim image (`Dockerfile-slim`) is optimized for headless server deployments using `python:slim-bookworm` without Selenium [docker/Dockerfile-slim:1-16]().

- **Build Pipeline:** Multi-stage build compilation using `requirements-slim.txt` [docker/Dockerfile-slim:2-14]().
- **Entrypoint:** Directly invokes `python -m g4f --port 8080` [docker/Dockerfile-slim:50]().

Sources: [docker/Dockerfile:1-54](), [docker/Dockerfile-slim:1-50](), [docker-compose.yml:1-15]()

---

## Python Package & Source Installation

### Pip Installation
Installing directly from PyPI can include specific optional extras defined in `EXTRA_REQUIRE` [setup.py:20-97]():

```bash
pip install -U g4f[all]
```

Available partial feature extras include:
- `g4f[api]`: FastAPI, Uvicorn, WebSockets, and multipart form handlers [setup.py:74]().
- `g4f[gui]`: Flask, Werkzeug, and UI dependencies [setup.py:75-80]().
- `g4f[image]`: Pillow, CairoSVG, and BeautifulSoup4 for image manipulation [setup.py:69-73]().
- `g4f[files]`: Document processors (`markitdown`, PDF/DOCX parsers) [setup.py:87-90]().
- `g4f[tracing]`: Langfuse integration for request tracing [setup.py:96]().

Console scripts registered via `setup.py` entry points expose commands such as `g4f`, `g4f-mcp`, and `g4f-tray` [setup.py:117-123]().

### Source Installation
```bash
git clone https://github.com/xtekky/gpt4free.git
cd gpt4free
pip install -r requirements.txt
```

Sources: [setup.py:12-123](), [requirements.txt:1-24]()

---

## Technical Data Flow: Installation to Runtime Initialization

The sequence below details how environment initialization, package setup, and core classes bind together when the application boots.

Title: Runtime Initialization and Data Persistence
```mermaid
graph LR
    subgraph "Environment_Space"
        REQS["requirements.txt"]
        SETUP["setup.py"]
    end

    subgraph "Initialization_Code_Space"
        INIT["g4f.__init__"]
        CLI["g4f.cli:main"]
        SVC["g4f.client.service"]
        CHAT["g4f.ChatCompletion"]
    end

    subgraph "Persistence_Storage"
        COOKIES["har_and_cookies/"]
        MEDIA["generated_media/"]
    end

    REQS --> INIT
    SETUP --> CLI
    CLI --> CHAT
    CHAT --> SVC
    CHAT -.-> COOKIES
    CHAT -.-> MEDIA
```

Sources: [g4f/__init__.py:1-120](), [g4f/client/service.py:35-100](), [setup.py:117-123]()

---

## Live Update System

For Docker-slim or source-based deployments, container or runtime updates can be automated via update scripts.

- **Update Loop (`docker/update.sh`)**: Executes periodic `git pull origin main` cycles to keep local repository checkouts synchronized with upstream changes [docker/update.sh:1-24]().

Sources: [docker/update.sh:1-24]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [etc/examples/aibadgr.py](etc/examples/aibadgr.py)
- [etc/examples/messages.py](etc/examples/messages.py)
- [etc/examples/messages_stream.py](etc/examples/messages_stream.py)
- [etc/examples/text_completions_demo_async.py](etc/examples/text_completions_demo_async.py)
- [etc/examples/text_completions_demo_sync.py](etc/examples/text_completions_demo_sync.py)
- [etc/examples/text_completions_streaming.py](etc/examples/text_completions_streaming.py)
- [etc/examples/vision_images.py](etc/examples/vision_images.py)
- [etc/testing/test_all.py](etc/testing/test_all.py)
- [etc/tool/commit.py](etc/tool/commit.py)
- [etc/unittest/asyncio.py](etc/unittest/asyncio.py)
- [etc/unittest/backend.py](etc/unittest/backend.py)
- [etc/unittest/client.py](etc/unittest/client.py)
- [etc/unittest/integration.py](etc/unittest/integration.py)
- [etc/unittest/mocks.py](etc/unittest/mocks.py)

</details>



## Purpose and Scope

This page provides practical code examples to help you start using `g4f` immediately after installation. It covers the most common usage patterns: synchronous and asynchronous text generation, streaming responses, image generation, and working with vision models.

For installation instructions, see [Installation](2.1). For configuration options (environment variables, proxy settings, etc.), see [Configuration](2.3). For detailed API documentation, see [Python Client](4.1) and [ChatCompletion Interface](4.2).

Sources: [.github/copilot-instructions.md:28-34](), [etc/examples/text_completions_demo_sync.py:1-15]()

---

## Entry Points and API Surfaces

`g4f` provides primary programmatic interfaces to interact with AI models, centered around the high-level `Client` and `AsyncClient` classes as well as the functional `ChatCompletion` interface [.github/copilot-instructions.md:28-34](), [etc/unittest/asyncio.py:12-13]().

Title: API Entry Point Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserApp["UserApplicationCode"]
    end
    
    subgraph "CodeEntitySpace"
        ClientClass["g4f.client.Client"]
        AsyncClientClass["g4f.client.AsyncClient"]
        ChatCompletionClass["g4f.ChatCompletion"]
        ChatSubsystem["g4f.client.Chat"]
        ImagesSubsystem["g4f.client.Images"]
        ServiceResolver["g4f.client.service.get_model_and_provider"]
        BaseProviderClass["g4f.providers.base_provider.BaseProvider"]
    end
    
    UserApp --> ClientClass
    UserApp --> AsyncClientClass
    UserApp --> ChatCompletionClass
    
    ClientClass --> ChatSubsystem
    ClientClass --> ImagesSubsystem
    
    AsyncClientClass --> ChatSubsystem
    AsyncClientClass --> ImagesSubsystem
    
    ChatCompletionClass --> ServiceResolver
    ChatSubsystem --> ServiceResolver
    ImagesSubsystem --> ServiceResolver
    
    ServiceResolver --> BaseProviderClass
```
Sources: [.github/copilot-instructions.md:28-34](), [etc/unittest/client.py:7-8](), [etc/unittest/asyncio.py:11-13]()

---

## Basic Text Generation (Synchronous)

### Simple Chat Completion

The most straightforward way to generate text is using the `Client` class [.github/copilot-instructions.md:28-34]():

```python
from g4f.client import Client

client = Client()
response = client.chat.completions.create(
    model="auto",
    messages=[{"role": "user", "content": "how does a court case get to the Supreme Court?"}]
)
print(response.choices[0].message.content)
```

This pattern uses:
- **`Client()`**: The main synchronous client class defined in `g4f.client` [etc/unittest/client.py:7-7]().
- **`chat.completions.create()`**: The chat completion method handling provider resolution [.github/copilot-instructions.md:30-34]().
- **Response format**: Returns a structured response object where the text is retrieved via `.choices[0].message.content` [etc/examples/text_completions_demo_sync.py:13-15]().

Sources: [.github/copilot-instructions.md:28-34](), [etc/examples/text_completions_demo_sync.py:1-15]()

---

### Using the ChatCompletion Static Interface

For functional usage without instantiating a client object, you can invoke `ChatCompletion.create` directly [etc/unittest/asyncio.py:21-23]():

```python
import g4f
from g4f import ChatCompletion

response = ChatCompletion.create(
    model=g4f.models.default,
    messages=[{"role": "user", "content": "Explain quantum computing briefly"}]
)
print(response)
```

Sources: [etc/unittest/asyncio.py:19-37]()

---

### Specifying Models and Providers

```python
from g4f.client import Client
from g4f.Provider import AIBadgr

client = Client(
    provider=AIBadgr,
    api_key="your-api-key-here"
)

response = client.chat.completions.create(
    model="gpt-4o-mini", 
    messages=[{"role": "user", "content": "Hello!"}]
)
```

Sources: [etc/examples/aibadgr.py:11-25]()

---

## Streaming Responses

### Streaming Text Generation

Stream responses token-by-token as they are generated by setting `stream=True` [etc/examples/aibadgr.py:37-45]():

```python
from g4f.client import Client

client = Client()
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Count from 1 to 5"}],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

Sources: [etc/examples/aibadgr.py:35-45]()

---

## Asynchronous Usage

### Basic Async Chat Completion

The `AsyncClient` provides native asynchronous support [etc/unittest/client.py:7-7]():

```python
from g4f.client import AsyncClient
import asyncio

async def main():
    client = AsyncClient()
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Hello!"}]
    )
    print(response.choices[0].message.content)

asyncio.run(main())
```

Sources: [etc/unittest/client.py:17-23]()

---

## Working with Vision Models

### Sending Images in Messages

You can pass image payloads to multimodal vision models using the `image` argument [etc/examples/vision_images.py:13-17]():

```python
import requests
import g4f.models
from g4f.client import Client

client = Client()
remote_image = requests.get(
    "https://raw.githubusercontent.com/xtekky/gpt4free/refs/heads/main/docs/images/cat.jpeg",
    stream=True,
).content

response = client.chat.completions.create(
    model=g4f.models.default_vision,
    messages=[{"role": "user", "content": "What are on this image?"}],
    image=remote_image
)

print(response.choices[0].message.content)
```

Sources: [etc/examples/vision_images.py:1-25]()

---

## Internal Request Flow

The following diagram maps the logical request lifecycle from natural language method invocations to concrete provider execution classes in code.

Title: Request Processing and Code Entity Flow
```mermaid
sequenceDiagram
    participant NaturalUser as "UserScript"
    participant ClientEntity as "g4f.client.Client"
    participant AsyncClientEntity as "g4f.client.AsyncClient"
    participant ServiceResolver as "g4f.client.service.get_model_and_provider"
    participant ProviderImpl as "g4f.providers.base_provider.BaseProvider"

    NaturalUser->>ClientEntity: chat.completions.create(model, messages)
    ClientEntity->>ServiceResolver: get_model_and_provider(model, provider)
    ServiceResolver-->>ClientEntity: return model, provider instance
    ClientEntity->>ProviderImpl: create_completion() / create_async()
    ProviderImpl-->>NaturalUser: yield chunks or return ChatCompletion response
```
Sources: [etc/unittest/client.py:7-9](), [etc/examples/text_completions_demo_sync.py:1-11]()

---

## Quick Reference Table

| Task | Client API | Static API | Key Parameters |
|------|------------|-------------------|----------------|
| **Text Generation** | `client.chat.completions.create()` | `ChatCompletion.create()` | `model`, `messages` |
| **Streaming** | `create(stream=True)` | `create(stream=True)` | `stream=True` |
| **Async Support** | `AsyncClient()` | `ChatCompletion.create_async()` | `await` keyword |
| **Vision/Images** | `create(image=...)` | `create(image=...)` | `image` (bytes/file) |
| **Explicit Provider**| `Client(provider=...)` | `create(provider=...)` | `provider` class |

Sources: [etc/unittest/client.py:7-22](), [etc/unittest/asyncio.py:52-57](), [etc/examples/vision_images.py:13-17]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docker/sandbox-menu/g4f-sandbox-langfuse.desktop](docker/sandbox-menu/g4f-sandbox-langfuse.desktop)
- [docs/config-yaml-routing.md](docs/config-yaml-routing.md)
- [etc/examples/config.yaml](etc/examples/config.yaml)
- [etc/unittest/__main__.py](etc/unittest/__main__.py)
- [etc/unittest/config_provider.py](etc/unittest/config_provider.py)
- [etc/unittest/test_domain_router.py](etc/unittest/test_domain_router.py)
- [etc/unittest/test_langfuse_tracing.py](etc/unittest/test_langfuse_tracing.py)
- [example.env](example.env)
- [g4f/Provider/glm/captcha_solver.py](g4f/Provider/glm/captcha_solver.py)
- [g4f/Provider/needs_auth/Arena.py](g4f/Provider/needs_auth/Arena.py)
- [g4f/api/domain_router.py](g4f/api/domain_router.py)
- [g4f/api/local_gateway_proxy.py](g4f/api/local_gateway_proxy.py)
- [g4f/cli/__init__.py](g4f/cli/__init__.py)
- [g4f/config.py](g4f/config.py)
- [g4f/debug.py](g4f/debug.py)
- [g4f/providers/config_provider.py](g4f/providers/config_provider.py)

</details>



This document covers the configuration system for GPT4Free, including environment variables, proxy settings, YAML-based routing config, local gateway proxies, domain routing, browser cookie management, and directory structures. Configuration controls API access, provider routing, timeouts, and credential handling.

---

## Overview

GPT4Free uses a layered configuration system that reads settings from environment variables, `.env` files, and a specialized `config.yaml` for model routing. It also integrates with local browsers to extract session cookies for authenticated providers.

### Configuration Data Flow (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "Natural Language Space"
        EnvFile["".env File Configuration"<br/>example.env template"]
        EnvVars["Environment Variables<br/>System/Docker"]
        YamlRoute["'config.yaml'<br/>Model Routing Config"]
        LocalGateway["Local Gateways<br/>OmniRoute/Ollama"]
    end
    
    subgraph "Code Entity Space"
        LoadEnv["'AppConfig.load_from_env'<br/>g4f/config.py"]
        LoadYaml["'RouterConfig.load'<br/>g4f/providers/config_provider.py"]
        DomainRouter["'DomainRouterMiddleware'<br/>g4f/api/domain_router.py"]
        GatewayProxy["'LocalGatewayProxy'<br/>g4f/api/local_gateway_proxy.py"]
    end
    
    subgraph "Execution Targets"
        AppConfig["'AppConfig'<br/>Global Settings"]
        ConfigProv["'ConfigModelProvider'<br/>Routing Logic"]
        RouteMap["'routes()'<br/>Domain Suffix Mapping"]
        UpstreamProxy["'forward()'<br/>AIOHTTP Upstream Relay"]
    end
    
    EnvFile --> LoadEnv
    EnvVars --> LoadEnv
    YamlRoute --> LoadYaml
    LocalGateway --> DomainRouter
    
    LoadEnv --> AppConfig
    LoadYaml --> ConfigProv
    DomainRouter --> RouteMap
    RouteMap --> GatewayProxy
    GatewayProxy --> UpstreamProxy
```

**Configuration Priority** (highest to lowest):
1. Environment variables set in the shell/Docker or parsed via CLI arguments [g4f/cli/__init__.py:220-230]().
2. Variables in `.env` file in the custom cookies directory [example.env:1-2]().
3. Default values hardcoded in the application configuration class [g4f/config.py:35-37]().

Sources: [example.env:1-23](), [g4f/config.py:35-90](), [g4f/cli/__init__.py:220-230]()

---

## Core Environment Variables & System Configuration

The `AppConfig` class in `g4f/config.py` acts as the central registry for system settings, loading variables from environment overrides through `load_from_env()` [g4f/config.py:79-116]().

### System Configuration Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `G4F_API_KEY` | string | None | API key for server access [g4f/config.py:81]() |
| `G4F_PROXY` | URL | None | HTTP/HTTPS/SOCKS proxy configuration [g4f/config.py:86]() |
| `G4F_TIMEOUT` | integer | 600 | General request timeout in seconds [g4f/config.py:36]() |
| `G4F_STREAM_TIMEOUT` | integer | 600 | Streaming response timeout in seconds [g4f/config.py:37]() |
| `G4F_MODEL` | string | None | Default model override [g4f/config.py:83]() |
| `G4F_PROVIDER` | string | None | Default provider override [g4f/config.py:84]() |
| `G4F_DISABLE_CUSTOM_API_KEY` | boolean | False | Ignores client-provided keys when enabled [g4f/config.py:92]() |

### Command-Line Arguments & Integration

The command-line interface (`g4f api`) exposes equivalent configuration flags via `get_api_parser()` which map directly into `AppConfig.set_config()` during `run_api_args()` [g4f/cli/__init__.py:26-199](), [g4f/cli/__init__.py:220-230]().

Sources: [g4f/config.py:79-116](), [g4f/cli/__init__.py:26-230](), [example.env:4-18]()

---

## Custom Model Routing (config.yaml)

GPT4Free supports a `config.yaml` file to define custom model routes and conditional fallbacks, managed by `ConfigModelProvider` and parsed via `RouterConfig.load()` [g4f/providers/config_provider.py:1-8]() [etc/unittest/config_provider.py:8-9]().

### Model Routing Architecture

```mermaid
graph LR
    YamlFile["'config.yaml'<br/>User Config"] --> RouterConfig["'RouterConfig.load()'<br/>g4f/providers/config_provider.py"]
    RouterConfig --> ModelRoute["'ModelRouteConfig'<br/>Parsed Routes"]
    
    subgraph "Condition Engine"
        ModelRoute --> Eval["'evaluate_condition()'<br/>Boolean Evaluator"]
        QCache["'QuotaCache'<br/>TTL Quota Storage"]
        ECounter["'ErrorCounter'<br/>Rolling 1h Errors"]
    end
    
    Eval --> Provider["'ConfigModelProvider'<br/>Execution Target"]
    QCache --> Eval
    ECounter --> Eval
```

### Condition Expressions
Conditions are boolean expressions evaluated before routing a request to a provider [g4f/providers/config_provider.py:28-52]().
* **`quota`**: Full dictionary returned by the provider's `get_quota()` call, accessed via dot-notation (e.g., `quota.credits.remaining`) [g4f/providers/config_provider.py:31-40]().
* **`balance`**: Shorthand for `quota.balance` [g4f/providers/config_provider.py:42-44]().
* **`error_count`**: Number of recent errors recorded within a rolling 1-hour window [g4f/providers/config_provider.py:46-47]().

Supported operators include `>`, `<`, `>=`, `<=`, `==`, `!=`, `and`, `or`, and `not` [g4f/providers/config_provider.py:49-51]().

Sources: [g4f/providers/config_provider.py:1-52](), [etc/unittest/config_provider.py:1-26]()

---

## Local Gateway & Domain Routing

The API server supports proxying local instances (such as OmniRoute or Ollama) and host-based routing for containerized sandbox apps (e.g., `<app>.g4f.local`) [g4f/api/local_gateway_proxy.py:1-12](), [g4f/api/domain_router.py:1-32]().

### Local Gateway Architecture

```mermaid
graph TB
    subgraph "Request Routing"
        BrowserReq["Browser HTTP/WS Request<br/>'<app>.g4f.local'"] --> DomainMiddleware["'DomainRouterMiddleware'<br/>g4f/api/domain_router.py"]
    end
    
    subgraph "Resolution & Proxy"
        DomainMiddleware --> RouteMatch["'routes()'<br/>DomainRoute Registry"]
        RouteMatch -->|Prefix Route| PathRewrite["Path Prefix Rewrite<br/>'/remote_desktop/...']
        RouteMatch -->|Gateway Route| GatewayProxy["'LocalGatewayProxy'<br/>g4f/api/local_gateway_proxy.py"]
    end
    
    subgraph "Upstream Service"
        GatewayProxy --> UpstreamSession["'aiohttp.ClientSession'<br/>Upstream Relay"]
        UpstreamSession --> LocalService["Local Gateway Instance<br/>http://localhost:<port>"]
    end
```

* **`LocalGatewayProxy`**: Reusable reverse proxy forwarding `/<prefix>/*` or root requests to local OpenAI-compatible gateways with header sanitization and WebSocket bridging [g4f/api/local_gateway_proxy.py:111-134]().
* **`DomainRouterMiddleware`**: Starlette middleware matching requests against `routes()` to rewrite paths or delegate to local gateway proxies dynamically [g4f/api/domain_router.py:43-48](), [etc/unittest/test_domain_router.py:94-118]().

Sources: [g4f/api/local_gateway_proxy.py:1-134](), [g4f/api/domain_router.py:1-50](), [etc/unittest/test_domain_router.py:94-142]()

---

## Storage and Directories

Platform-appropriate directories manage configuration files, cookies, and temporary caches [g4f/config.py:9-32]().

| Path Variable | Default Location | Purpose |
|---------------|------------------|---------|
| `CONFIG_DIR` | `~/.config/g4f` (Linux) / `%APPDATA%\g4f` (Win) | Base configuration root determined via `get_config_dir()` [g4f/config.py:9-32]() |
| `COOKIES_DIR` | `CONFIG_DIR / "cookies"` | Persistent cookie storage directory [g4f/config.py:41]() |
| `CUSTOM_COOKIES_DIR` | `./har_and_cookies` | Local directory for HAR files and `.env` files [g4f/config.py:42]() |
| `CACHE_DIR` | `CONFIG_DIR / "cache"` | Central cache directory managed by `get_cache_dir()` [g4f/config.py:43-62]() |

Sources: [g4f/config.py:9-62]()

---

## Implementation Details

### Quota and Error Tracking
* **`QuotaCache`**: Thread-safe in-memory cache holding provider quota results for `ttl` seconds (default 300s). Entries can be forcibly invalidated via `invalidate(provider_name)` upon receiving rate-limit (429) errors [g4f/providers/config_provider.py:82-127]().
* **`ErrorCounter`**: Tracks error timestamps within a rolling window of 3600 seconds, automatically pruning stale entries on increments and reads [g4f/providers/config_provider.py:134-173]().

### Condition Parsing
The condition evaluation engine uses a regular expression tokenizer (`_TOKEN_RE`) to parse comparison tokens and identifiers, supporting nested dot-notation properties that safely resolve missing keys to `0.0` [g4f/providers/config_provider.py:39-40](), [g4f/providers/config_provider.py:189-202]().

Sources: [g4f/providers/config_provider.py:82-202](), [etc/unittest/config_provider.py:34-106]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/__init__.py](g4f/client/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/client/stubs.py](g4f/client/stubs.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [g4f/providers/retry_provider.py](g4f/providers/retry_provider.py)
- [g4f/requests/raise_for_status.py](g4f/requests/raise_for_status.py)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document describes the architectural layers, component interactions, and data flow of the GPT4Free (g4f) system. It explains how the system transforms abstract user requests into specific provider API calls and processes multi-modal responses at a high level.

For details on specific subsystems, see [System Components](#3.1). For the execution flow, see [Request Processing Pipeline](#3.2). For response structures, see [Response Types & Streaming](#3.3).

---

## Architectural Layers

GPT4Free is organized into six primary architectural layers, ranging from user interfaces down to core provider abstractions and supporting services:

```mermaid
graph TB
    subgraph Layer1["Layer 1: User Interface"]
        CLI["g4f.cli:main"]
        Client["g4f.client.Client"]
        WebGUI["g4f.gui.run:run_gui"]
        JSClient["GPT4Free.js"]
    end
    
    subgraph Layer2["Layer 2: API Gateway"]
        FastAPIApp["g4f.api.run:run_api"]
        BackendApi["g4f.gui.server.backend_api:Backend_Api"]
        MCPServer["g4f.mcp.server:main"]
    end
    
    subgraph Layer3["Layer 3: Client Library"]
        ChatCompletion["g4f.ChatCompletion"]
        AsyncClient["g4f.client.AsyncClient"]
    end
    
    subgraph Layer4["Layer 4: Core Orchestration"]
        GetModelAndProvider["g4f.client.service:get_model_and_provider"]
        IterListProvider["g4f.providers.retry_provider:IterListProvider"]
        RotatedProvider["g4f.providers.retry_provider:RotatedProvider"]
    end
    
    subgraph Layer5["Layer 5: Provider Abstraction"]
        BaseProvider["g4f.providers.types:BaseProvider"]
        AbstractProvider["g4f.providers.base_provider:AbstractProvider"]
        ProviderImplementations["OpenaiChat, Gemini, Copilot, etc."]
    end
    
    subgraph Layer6["Layer 6: Supporting Services"]
        ModelRegistry["g4f.models:Model"]
        CookieManager["g4f.cookies:get_cookies"]
        ErrorHandler["g4f.errors:ResponseError"]
    end
    
    CLI --> FastAPIApp
    Client --> ChatCompletion
    WebGUI --> BackendApi
    
    FastAPIApp --> ChatCompletion
    BackendApi --> ChatCompletion
    
    ChatCompletion --> GetModelAndProvider
    GetModelAndProvider --> ModelRegistry
    GetModelAndProvider --> IterListProvider
    
    IterListProvider --> ProviderImplementations
    ProviderImplementations --> CookieManager
    ProviderImplementations --> ErrorHandler
```

*Figure 1: Architectural Layer Overview connecting user entrypoints to core orchestration, providers, and supporting services.*

**Sources:** [g4f/__init__.py:29-120](), [g4f/providers/retry_provider.py:58-172](), [setup.py:117-123]()

---

## System Components

The g4f architecture is composed of several major subsystems working in concert. These include the programmatic `Client` and `AsyncClient` interfaces, the `ChatCompletion` static orchestrator, the model registry, authentication managers, and the extensive provider layer. 

For a comprehensive breakdown of major subsystems including Client, ChatCompletion, Provider layer, Model Registry, and Authentication, see [System Components](#3.1).

**Sources:** [g4f/__init__.py:11-20](), [g4f/client/__init__.py:20-33]()

---

## Request Processing Pipeline

When a user submits a prompt, the request flows through preparation, model and provider resolution via `get_model_and_provider()`, and dynamic retry orchestration via `IterListProvider` or `RotatedProvider` before hitting the underlying AI service provider.

```mermaid
sequenceDiagram
    participant U as "User/Client"
    participant CC as "g4f.ChatCompletion"
    participant GS as "g4f.client.service:get_model_and_provider"
    participant RP as "g4f.providers.retry_provider:IterListProvider"
    participant P as "Provider Implementation"

    U->>CC: "create(model, messages)"
    CC->>CC: "_prepare_request()"
    CC->>GS: "get_model_and_provider(model, provider)"
    GS-->>CC: "Resolved Model & Provider"
    CC->>RP: "create_async_generator()"
    loop "for each provider in IterList"
        RP->>P: "get_async_provider_method()"
        alt "Success"
            P-->>RP: "yields chunks"
            RP-->>CC: "yields response"
        else "Failure"
            Note over RP: "Log error, try next provider"
        end
    end
    CC-->>U: "Final Content / Stream"
```

*Figure 2: Sequence diagram illustrating request resolution and failover handling across providers.*

For a detailed flow from user requests through provider selection to response streaming, see [Request Processing Pipeline](#3.2).

**Sources:** [g4f/__init__.py:29-120](), [g4f/client/service.py:35-164](), [g4f/providers/retry_provider.py:112-171]()

---

## Response Types & Streaming

GPT4Free handles a diverse set of response types, ranging from plain text strings and binary media to structured reasoning tokens and tool calls. Chunks are normalized and streamed asynchronously or synchronously using utility wrappers.

| Type | Code Symbol | Description |
|------|-------------|-------------|
| **Text** | `str` | Standard message content fragments. |
| **Media** | `ImageType` | Images or binary media attachments [g4f/__init__.py:13](). |
| **Reasoning** | `Reasoning` | Thinking or reasoning tokens [g4f/client/__init__.py:122](). |
| **Tool Calls** | `ToolCalls` | Structured tool execution requests [g4f/client/__init__.py:112](). |
| **Async Chunks** | `AsyncResult` | AsyncIterator for non-blocking streams [g4f/__init__.py:13](). |

For details on the response type hierarchy, streaming patterns, and chunk processing, see [Response Types & Streaming](#3.3).

**Sources:** [g4f/__init__.py:11-18](), [g4f/client/__init__.py:83-202](), [g4f/client/stubs.py:125-157]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)
- [g4f/providers/types.py](g4f/providers/types.py)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document describes the major architectural components of the g4f system, their relationships, and the code entities that implement them. The system is organized into distinct layers: User Interfaces, Core Orchestration, Provider Ecosystem, Model Registry, and Support Systems.

---

## System Architecture Overview

The g4f system consists of architectural layers that coordinate to provide unified access to multiple AI providers. The architecture emphasizes automatic provider discovery, dynamic model routing, and flexible authentication strategies.

**High-Level Component Diagram**

```mermaid
graph TB
    subgraph "Interface Layer"
        Client["Client<br/>g4f/client/__init__.py"]
        AsyncClient["AsyncClient<br/>g4f/client/__init__.py"]
        ChatCompletion_Static["ChatCompletion<br/>g4f/__init__.py:29"]
    end
    
    subgraph "Core Orchestration"
        get_model_and_provider["get_model_and_provider()<br/>g4f/client/service.py:35"]
        ChatCompletion_create["ChatCompletion.create()<br/>g4f/__init__.py:67"]
        ChatCompletion_create_async["ChatCompletion.create_async()<br/>g4f/__init__.py:94"]
    end
    
    subgraph "Model & Provider Management"
        ModelRegistry["ModelRegistry<br/>g4f/models.py:10"]
        AnyProvider["AnyProvider<br/>g4f/providers/any_provider.py"]
        IterListProvider["IterListProvider<br/>g4f/Provider/__init__.py:6"]
        RotatedProvider["RotatedProvider<br/>g4f/Provider/__init__.py:6"]
    end
    
    subgraph "Provider Implementations"
        AsyncGeneratorProvider["AsyncGeneratorProvider<br/>g4f/Provider/__init__.py:7"]
        OpenaiChat["OpenaiChat<br/>g4f/Provider/needs_auth/__init__.py:27"]
    end
    
    Client --> ChatCompletion_Static
    AsyncClient --> ChatCompletion_Static
    
    ChatCompletion_Static --> ChatCompletion_create
    ChatCompletion_Static --> ChatCompletion_create_async
    
    ChatCompletion_create --> get_model_and_provider
    ChatCompletion_create_async --> get_model_and_provider
    
    get_model_and_provider --> ModelRegistry
    get_model_and_provider --> AnyProvider
    
    AnyProvider --> IterListProvider
    IterListProvider --> AsyncGeneratorProvider
    RotatedProvider --> AsyncGeneratorProvider
    
    AsyncGeneratorProvider --> OpenaiChat
```

**Sources:** [g4f/__init__.py:29-120](), [g4f/models.py:10-68](), [g4f/Provider/__init__.py:5-7](), [g4f/client/service.py:35-164]()

---

## User Interface Layer

The system exposes multiple interfaces, primarily through the `Client` and `AsyncClient` classes as well as the static `ChatCompletion` interface which coordinate synchronous and asynchronous generation requests [g4f/__init__.py:29-120]().

### Interface Components

| Interface | Entry Point | Primary Use Case | Key Functions |
|-----------|------------|------------------|-------------|
| **Python Client** | `Client` at [g4f/__init__.py:12]() | Synchronous SDK | `chat.completions.create()` |
| **AsyncClient** | `AsyncClient` at [g4f/__init__.py:12]() | Asynchronous SDK | `chat.completions.create()` |
| **ChatCompletion** | `ChatCompletion` at [g4f/__init__.py:29]() | Static Orchestrator | `create()`, `create_async()` [g4f/__init__.py:67-94]() |

**Interface Layer Class Relationships**

```mermaid
graph TB
    subgraph "SDK Entities"
        Client["Client<br/>g4f/client/__init__.py"]
        AsyncClient["AsyncClient<br/>g4f/client/__init__.py"]
        ChatCompletion["ChatCompletion<br/>g4f/__init__.py:29"]
    end
    
    subgraph "Service Layer"
        get_model_and_provider["get_model_and_provider()<br/>g4f/client/service.py:35"]
        convert_to_provider["convert_to_provider()<br/>g4f/client/service.py:18"]
    end
    
    Client --> ChatCompletion
    AsyncClient --> ChatCompletion
    ChatCompletion --> get_model_and_provider
    get_model_and_provider --> convert_to_provider
```

**Sources:** [g4f/__init__.py:12-120](), [g4f/client/service.py:18-35]()

---

## Core Orchestration Layer

The orchestration layer coordinates model selection, environment configuration, and provider dispatch.

### Model Registry & Model Management

The `ModelRegistry` at [g4f/models.py:10]() is the central registry for automatic model discovery and storage [g4f/models.py:10-11]().
- **Registration**: Models are registered via `ModelRegistry.register()` [g4f/models.py:17-24](). This happens automatically upon initialization via `__post_init__` [g4f/models.py:91-94]().
- **Aliasing**: Maps aliases to model names using `_aliases` [g4f/models.py:14-32]().
- **Provider Association**: Each `Model` instance specifies a `base_provider` and a `best_provider` (frequently an `IterListProvider`) [g4f/models.py:72-84]().

### Request Preparation & Service Resolution

The `ChatCompletion` class manages request preprocessing via `_prepare_request()` [g4f/__init__.py:31-64]() and resolves models and providers via `get_model_and_provider()` [g4f/client/service.py:35-164]().
- **Proxy Handling**: Automatically pulls proxy configuration from `G4F_PROXY` environment variables [g4f/__init__.py:57-60]().
- **Custom Routes**: Consults `RouterConfig` via `config.yaml` when resolving custom model routes [g4f/client/service.py:84-101]().

**Sources:** [g4f/models.py:10-95](), [g4f/__init__.py:31-64](), [g4f/client/service.py:35-164]()

---

## Provider Ecosystem

Providers connect g4f to external AI services and local backends.

### Provider Hierarchy

| Class | Location | Role |
|-------|----------|------|
| `BaseProvider` | [g4f/providers/types.py]() | Root interface for all providers. |
| `AsyncGeneratorProvider` | [g4f/providers/base_provider.py:7]() | Base class for providers supporting `async for` streaming. |
| `IterListProvider` | [g4f/Provider/__init__.py:6]() | Meta-provider that iterates through a list of fallback providers. |
| `RotatedProvider` | [g4f/Provider/__init__.py:6]() | Meta-provider implementing round-robin rotation. |
| `ProviderLoader` | [g4f/Provider/__init__.py:26]() | Dynamic loader class resolving provider modules by name. |

### Routing & Failover

- **AnyProvider**: Aggregates models dynamically across multiple provider backends using `AnyModelProviderMixin` [g4f/providers/any_provider.py:83]().
- **ProviderLoader**: Dynamically imports and caches providers by name, supporting case-insensitive and dash/underscore-normalized lookups [g4f/Provider/__init__.py:119-143]().

**Sources:** [g4f/Provider/__init__.py:6-143](), [g4f/providers/any_provider.py:83-102]()

---

## Support Systems

### Configuration & Utilities

- **Setup Requirements**: Defined in `setup.py` and `requirements.txt` [setup.py:12-68](), [requirements.txt:1-24](), orchestrating optional dependencies like `fastapi`, `flask`, `curl_cffi`, and `PyYAML`.
- **Debugging & Version Checks**: The `debug` module coordinates logging flags, version checks, and tracks `debug.last_provider` and `debug.last_model` [g4f/client/service.py:64-67, 161-162]().

**Sources:** [setup.py:12-68](), [g4f/client/service.py:64-162]()

---

# Page: Request Processing Pipeline

# Request Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/client/__init__.py](g4f/client/__init__.py)
- [g4f/client/stubs.py](g4f/client/stubs.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)
- [g4f/providers/retry_provider.py](g4f/providers/retry_provider.py)
- [g4f/requests/aiohttp.py](g4f/requests/aiohttp.py)
- [g4f/requests/curl_cffi.py](g4f/requests/curl_cffi.py)
- [g4f/requests/raise_for_status.py](g4f/requests/raise_for_status.py)

</details>



## Purpose and Scope

This document describes the complete request processing pipeline in `g4f`, detailing the execution flow from user initialization through model resolution, provider selection, failover handling, tool processing, authentication, and response streaming.

For related information, see **8. Provider Implementations**, **9. Authentication & Session Management**, and **11. Tools & Extensions**.

---

## Overview

The request processing pipeline transforms incoming user prompts and configurations into standardized completion streams via external AI provider integrations. The architecture coordinates model discovery, fallback routing, authentication injection, and chunk transformation.

### Pipeline Architecture Flow

```mermaid
graph TB
    subgraph "Entry Point Space"
        Client["BaseClient / AsyncClient<br/>[g4f/client/__init__.py]"]
        Completions["Completions.create()<br/>[g4f/client/__init__.py]"]
    end

    subgraph "Resolution Space"
        GetMP["get_model_and_provider()<br/>[g4f/client/service.py]"]
        Registry["ModelRegistry<br/>[g4f/models.py:10-68]"]
    end

    subgraph "Execution & Failover Space"
        Retry["RotatedProvider<br/>[g4f/providers/retry_provider.py:58-171]"]
        Breaker["ProviderCircuitBreaker<br/>[g4f/providers/retry_provider.py:173-181]"]
        Auth["AuthManager.load_api_key()<br/>[g4f/providers/retry_provider.py:48]"]
    end

    subgraph "Streaming Response Space"
        IterResp["iter_response / async_iter_response<br/>[g4f/client/__init__.py:83-206]"]
        Chunk["ChatCompletionChunk<br/>[g4f/client/stubs.py:125-157]"]
    end

    Client --> Completions
    Completions --> GetMP
    GetMP --> Registry
    GetMP --> Retry
    Retry --> Breaker
    Retry --> Auth
    Auth --> IterResp
    IterResp --> Chunk
```

**Sources:** [g4f/client/__init__.py:63-206](), [g4f/models.py:10-68](), [g4f/providers/retry_provider.py:48-181]()

---

## Entry Points and Request Preparation

Requests enter the system via the Python client libraries or HTTP server endpoints, initiating data normalization before provider routing.

### Media and Parameter Resolution
When a request is initiated through `Completions.create`, input parameters undergo preprocessing:
- **Media Handling**: `resolve_media` inspects `images` or `media` kwargs, packaging them into standardized tuples `(media, name)` `[g4f/client/__init__.py:62-75]()`.
- **Model Normalization**: Model names are resolved against the registry or alias maps `[g4f/models.py:26-32]()`.

**Sources:** [g4f/client/__init__.py:62-75](), [g4f/models.py:26-32]()

---

## Model and Provider Resolution

The system utilizes `ModelRegistry` and dynamic provider loaders to determine the optimal backend service for a given request.

```mermaid
graph LR
    Req["Request Model Name"] --> Get["ModelRegistry.get(name)<br/>[g4f/models.py:26-32]"]
    Get --> Check{"Found in Registry?"}
    Check -- Yes --> ModelObj["Model Object<br/>[g4f/models.py:72-85]"]
    Check -- No --> Fallback["default Model<br/>[g4f/models.py:119-140]"]
    ModelObj --> BestProv["best_provider (IterListProvider)<br/>[g4f/models.py:84]"]
    Fallback --> BestProv
```

### Key Resolution Mechanics
- **Model Registration**: Models self-register via `Model.__post_init__` into `ModelRegistry._models` [g4f/models.py:17-24]().
- **Dynamic Loading**: Providers are dynamically imported on-demand via `ProviderLoader.from_name` `[g4f/Provider/__init__.py:119-143]()`.
- **Provider Lists**: Retry-enabled models use `IterListProvider` or `RotatedProvider` to maintain fallback sequences `[g4f/models.py:122-140]()`.

**Sources:** [g4f/models.py:10-140](), [g4f/Provider/__init__.py:119-143]()

---

## Retry, Failover, and Authentication

When executing requests, the system wraps provider calls inside retry orchestrators to handle rate limits, network drops, and authentication state.

### RotatedProvider and Circuit Breakers
The `RotatedProvider` class iterates through an ordered list of providers, advancing to subsequent entries upon exception `[g4f/providers/retry_provider.py:58-171]()`:
- **Circuit Breaker Integration**: `ProviderCircuitBreaker` monitors consecutive failures, placing unavailable providers on a temporary cooldown timer `[g4f/providers/retry_provider.py:173-181]()`.
- **Argument Preparation**: `_prepare_provider_kwargs` injects provider-specific API keys loaded via `AuthManager.load_api_key` and restores conversation state `[g4f/providers/retry_provider.py:37-55]()`.
- **Error Status Handling**: HTTP responses are evaluated by `raise_for_status_async` to detect rate limits (`429`), missing auth (`401`), or Cloudflare blocks (`403`) `[g4f/requests/raise_for_status.py:38-87]()`.

**Sources:** [g4f/providers/retry_provider.py:37-181](), [g4f/requests/raise_for_status.py:38-87]()

---

## Response Processing and Streaming

Once a provider successfully yields data, raw chunks pass through generator wrappers to normalize output into OpenAI-compatible structures.

### Synchronous and Asynchronous Iterators
Functions `iter_response` and `async_iter_response` manage chunk aggregation, stop token detection, and completion structuring `[g4f/client/__init__.py:83-206]()`:
- **Chunk Combination**: `add_chunk` appends text chunks while preserving control objects like `Reasoning`, `ToolCalls`, and `AudioResponse` `[g4f/client/__init__.py:54-60]()`.
- **Stop Sequence Detection**: `find_stop` evaluates content against user-defined stop phrases, assigning finish reasons like `"stop"` or `"length"` `[g4f/client/__init__.py:138-142]()`.
- **Usage Tracking**: Token usage statistics are compiled into `UsageModel` stubs `[g4f/client/stubs.py:55-91]()`.

**Sources:** [g4f/client/__init__.py:54-206](), [g4f/client/stubs.py:55-91]()

---

# Page: Response Types & Streaming

# Response Types & Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/client/types.py](g4f/client/types.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



This document describes the response type hierarchy and streaming architecture in `gpt4free`. Response types provide a structured way to represent different kinds of outputs from AI providers (text chunks, images, audio, metadata), while the streaming system enables real-time delivery of responses through multiple layers of the architecture.

Sources: `[g4f/providers/response.py:1-578]()`

---

## Response Type Hierarchy

The g4f codebase defines a comprehensive hierarchy of response types that providers can yield during generation. All response types inherit from the abstract `ResponseType` class and implement a `__str__()` method for string representation `[g4f/providers/response.py:134-139]()`.

### Class Hierarchy Diagram

```mermaid
graph TB
    ResponseType["ResponseType<br/>g4f.providers.response.ResponseType"]
    
    subgraph "Content Types"
        TextChunk["str<br/>(Plain Text Chunks)"]
        MediaResponse["MediaResponse<br/>g4f.providers.response.MediaResponse"]
        ImageResponse["ImageResponse<br/>g4f.providers.response.ImageResponse"]
        VideoResponse["VideoResponse<br/>g4f.providers.response.VideoResponse"]
        AudioResponse["AudioResponse<br/>g4f.providers.response.AudioResponse"]
    end
    
    subgraph "Metadata Types"
        HiddenResponse["HiddenResponse<br/>g4f.providers.response.HiddenResponse"]
        JsonMixin["JsonMixin<br/>g4f.providers.response.JsonMixin"]
        FinishReason["FinishReason<br/>g4f.providers.response.FinishReason"]
        Usage["Usage<br/>g4f.providers.response.Usage"]
        Reasoning["Reasoning<br/>g4f.providers.response.Reasoning"]
        ToolCalls["ToolCalls<br/>g4f.providers.response.ToolCalls"]
        ProviderInfo["ProviderInfo<br/>g4f.providers.response.ProviderInfo"]
    end
    
    subgraph "Conversation State"
        JsonConversation["JsonConversation<br/>g4f.providers.response.JsonConversation"]
    end
    
    subgraph "Utility Types"
        JsonRequest["JsonRequest<br/>g4f.providers.response.JsonRequest"]
        JsonResponse["JsonResponse<br/>g4f.providers.response.JsonResponse"]
        HeadersResponse["HeadersResponse<br/>g4f.providers.response.HeadersResponse"]
    end
    
    ResponseType --> TextChunk
    ResponseType --> MediaResponse
    ResponseType --> HiddenResponse
    ResponseType --> JsonConversation
    
    MediaResponse --> ImageResponse
    MediaResponse --> VideoResponse
    
    ResponseType --> AudioResponse
    ResponseType --> Reasoning
    
    HiddenResponse --> JsonMixin
    HiddenResponse --> JsonRequest
    HiddenResponse --> FinishReason
    HiddenResponse --> ToolCalls
    HiddenResponse --> Usage
    HiddenResponse --> ProviderInfo
    HiddenResponse --> HeadersResponse
    
    JsonMixin --> JsonResponse
    JsonMixin --> JsonConversation
```

Sources: `[g4f/providers/response.py:134-315]()`

---

## Core Content Response Types

### Text Chunks (`str`)

The most basic response type is plain Python `str` objects representing incremental text output. Providers yield strings as they receive tokens from the underlying AI model. The system uses `is_content()` to verify if a chunk contributes to the visible output; it returns `True` for strings, `MediaResponse`, `AudioResponse`, `ToolCalls`, and non-empty `Reasoning` objects `[g4f/providers/response.py:12-17]()`.

Sources: `[g4f/providers/response.py:12-17]()`

### Media Response Types

Media responses encapsulate URLs, metadata, and rendering options for generated media content.

- `MediaResponse`: Base class for media objects `[g4f/providers/response.py:396-416]()`.
- `ImageResponse`: Represents generated images with URLs, alt text, and source information `[g4f/providers/response.py:417-431]()`.
- `AudioResponse`: Represents audio outputs with optional transcripts and audio sources `[g4f/providers/response.py:438-447]()`.
- `VideoResponse`: Represents video outputs generated by media providers `[g4f/Provider/needs_auth/Video.py:35-39]()`.

Sources: `[g4f/providers/response.py:396-447]()`, `[g4f/Provider/needs_auth/Video.py:35-39]()`

---

## Metadata Response Types

Metadata response types inherit from `HiddenResponse`, which returns an empty string from `__str__()` `[g4f/providers/response.py:216-220]()`. They carry information about the generation process without contributing to the final text output.

### Response Type Comparison Table

| Type | Purpose | Visible in Output | Code Definition |
|------|---------|-------------------|-----------------|
| `FinishReason` | Indicates completion status | No | `[g4f/providers/response.py]()` |
| `Usage` | Token consumption metrics | No | `[g4f/providers/response.py]()` |
| `Reasoning` | Chain-of-thought tokens | Conditional | `[g4f/providers/response.py]()` |
| `ToolCalls` | Function invocation data | No | `[g4f/providers/response.py]()` |
| `ProviderInfo` | Model/provider identification | No | `[g4f/providers/response.py]()` |
| `JsonConversation` | Conversation state | No | `[g4f/providers/response.py]()` |

Sources: `[g4f/providers/response.py:216-315]()`

### Reasoning and Thinking

Models that support chain-of-thought yield `Reasoning` objects. The `is_content` helper specifically checks for `Reasoning` tokens to determine if they should be processed as output `[g4f/providers/response.py:12-16]()`.

Sources: `[g4f/providers/response.py:12-16]()`

---

## Streaming Architecture & Pipeline

The g4f streaming system operates through multiple layers, transforming the asynchronous response stream from providers into standard chat completion chunks.

### Streaming Flow and Code Entity Mapping Diagram

This diagram maps the natural language flow of streaming execution to concrete codebase entities, functions, and files.

```mermaid
graph TB
    subgraph "Provider Layer"
        BP["AsyncGeneratorProvider<br/>g4f/Provider/base_provider.py"] --> Gen["create_async_generator()<br/>Yields ResponseType chunks"]
    end

    subgraph "Retry & Tool Execution Layer"
        Gen --> RP["RotatedProvider / RetryProvider<br/>g4f/providers/retry_provider.py"]
        RP --> RT["iter_run_tools()<br/>g4f/tools/run_tools.py"]
    end

    subgraph "Client Handling Layer"
        RT --> AIR["async_iter_response()<br/>g4f/client/__init__.py"]
        AIR --> AC["add_chunk()<br/>g4f/client/__init__.py"]
    end

    subgraph "API / Server Layer"
        AC --> API["handle_provider_response()<br/>g4f/gui/server/api.py"]
        API --> CCC["ChatCompletionChunk<br/>g4f/client/stubs.py"]
    end
```

Sources: `[g4f/providers/base_provider.py:1-150]()`, `[g4f/tools/run_tools.py:1-100]()`, `[g4f/client/__init__.py:50-134]()`, `[g4f/client/stubs.py:1-150]()`

### Chunk Processing and Aggregation

Incoming chunks are processed based on their type. The `concat_chunks` function filters out hidden response types and joins visible string chunks `[g4f/providers/helper.py:171-179]()`.

Sources: `[g4f/providers/helper.py:171-179]()`

---

## Response Serialization

Classes inheriting from `JsonMixin` or `ObjectMixin` provide standardized serialization methods (`get_dict()`, `from_dict()`, `model_dump_json()`) `[g4f/providers/response.py:142-214]()`.

### Serialization Flow Diagram

```mermaid
graph LR
    JM["JsonMixin<br/>g4f.providers.response.JsonMixin"] -->|get_dict()| DO["Flat Dictionary"]
    OM["ObjectMixin<br/>g4f.providers.response.ObjectMixin"] -->|get_dict()| ND["Recursive Dictionary"]
    ND -->|json.dumps()| JSON["JSON String / SSE Payload"]
```

Sources: `[g4f/providers/response.py:142-214]()`

---

## Special Response Handling

### URL and Title Formatting

Utility functions in `g4f/providers/response.py` normalize and format media URLs and links:
- `quote_url`: Properly quotes URL paths while retaining domain structure `[g4f/providers/response.py:20-47]()`.
- `format_link`: Creates standard markdown links `[title](url)` `[g4f/providers/response.py:62-81]()`.
- `format_image`: Formats image URLs into markdown elements `[g4f/providers/response.py:83-99]()`.

Sources: `[g4f/providers/response.py:20-99]()`

---

# Page: Client Libraries

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/client/__init__.py](g4f/client/__init__.py)
- [g4f/client/stubs.py](g4f/client/stubs.py)
- [g4f/providers/retry_provider.py](g4f/providers/retry_provider.py)
- [g4f/requests/raise_for_status.py](g4f/requests/raise_for_status.py)

</details>



This page serves as the parent documentation for the programmatic client libraries provided by `gpt4free` (`g4f`). The purpose of the client libraries is to offer high-level, developer-friendly interfaces for text generation, chat completions, image generation, and media handling across Python (both synchronous and asynchronous execution) and JavaScript (browser-based environments). 

As a parent overview, this document outlines the core architecture and high-level structure of the client systems, delegating deep implementation details, advanced parameters, and specific usage flows to the respective child pages.

Sources: [g4f/client/__init__.py:21-31]()

---

## Architecture Overview

The client library architecture bridges user applications and the internal provider routing and execution pipelines. It mirrors standard OpenAI client designs to ensure drop-in compatibility while exposing `g4f`-specific features like multi-provider rotation, automatic tool execution, and media resolution.

**Client Entity Architecture**
```mermaid
graph TB
    subgraph "Client Entrypoints"
        Client["Client<br/>(g4f.client.Client)"]
        AsyncClient["AsyncClient<br/>(g4f.client.AsyncClient)"]
        ChatCompletionStatic["ChatCompletion<br/>(g4f.ChatCompletion)"]
    end
    
    subgraph "Service Subsystem"
        ChatService["Chat<br/>(g4f.client.types.Chat)"]
        ImageService["Images<br/>(g4f.client.types.Images)"]
        ModelService["ClientModels<br/>(g4f.client.models.ClientModels)"]
    end
    
    subgraph "Pipeline & Execution"
        RunTools["iter_run_tools<br/>(g4f.tools.run_tools.iter_run_tools)"]
        IterResponse["iter_response / async_iter_response<br/>(g4f.client.iter_response)"]
        RetryProv["RotatedProvider<br/>(g4f.providers.retry_provider.RotatedProvider)"]
    end
    
    Client --> ChatService
    Client --> ImageService
    Client --> ModelService
    AsyncClient --> ChatService
    AsyncClient --> ImageService
    
    ChatService --> RunTools
    ImageService --> RunTools
    RunTools --> RetryProv
    RetryProv --> IterResponse
```
Sources: [g4f/client/__init__.py:21-31](), [g4f/providers/retry_provider.py:58-104]()

---

## Python Client

The synchronous `Client` and asynchronous `AsyncClient` classes provide object-oriented interfaces for chat completions and media generation. They initialize internal service attributes such as `client.chat.completions` and `client.images`, managing configurations like custom API keys, proxies, and base URLs.

For detailed documentation, initialization parameters, and code examples, see [Python Client](#4.1).

Sources: [g4f/client/__init__.py:21-35]()

---

## ChatCompletion Interface

The `ChatCompletion` static class provides a direct, function-based interface for text generation without requiring an explicit client instance initialization. It acts as a lightweight wrapper over provider iterators and supports synchronous execution models.

For detailed usage guidelines and examples, see [ChatCompletion Interface](#4.2).

Sources: [g4f/client/__init__.py:36-42]()

---

## Image Generation

The image generation APIs handle media requests, parameter mappings (such as `response_format` for URLs or base64 JSON), and output file management. Providers supporting media generation process prompts through the unified client pipeline.

For detailed parameters, response structures, and media handling, see [Image Generation](#4.3).

Sources: [g4f/client/stubs.py:191-225]()

---

## JavaScript Client

The browser-based JavaScript client enables client-side web applications to interact with `g4f` capabilities directly from the browser environment, mirroring Python client operations using asynchronous JavaScript fetch patterns.

For browser integration examples and usage, see [JavaScript Client](#4.4).

Sources: [g4f/client/__init__.py:1-15]()

---

## Response Handling

Response processing involves iterating over raw provider chunks, filtering metadata, handling tool calls, reasoning tokens, and streaming events. Error management is centralized via utilities like `raise_for_status` and `raise_for_status_async`, translating HTTP status codes into distinct exceptions such as `RateLimitError`, `MissingAuthError`, and `CloudflareError`.

For complete details on stream processing, response types, and error handling strategies, see [Response Handling](#4.5).

Sources: [g4f/requests/raise_for_status.py:38-88]()

---

## Integration Libraries

The `g4f` library integrates with popular external AI orchestration frameworks and tools, allowing developers to use `gpt4free` models inside ecosystems like LangChain, LlamaIndex, PydanticAI, and MarkItDown.

For integration guides and framework-specific examples, see [Integration Libraries](#4.6).

Sources: [g4f/client/__init__.py:10-20]()

---

# Page: Python Client

# Python Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/testing/test_google_keys.py](etc/testing/test_google_keys.py)
- [g4f-go/cache.go](g4f-go/cache.go)
- [g4f-go/cache_test.go](g4f-go/cache_test.go)
- [g4f/Provider/search/CachedSearch.py](g4f/Provider/search/CachedSearch.py)
- [g4f/Provider/search/DDGS.py](g4f/Provider/search/DDGS.py)
- [g4f/client/__init__.py](g4f/client/__init__.py)
- [g4f/client/factory.py](g4f/client/factory.py)
- [g4f/client/stubs.py](g4f/client/stubs.py)
- [g4f/providers/retry_provider.py](g4f/providers/retry_provider.py)
- [g4f/requests/raise_for_status.py](g4f/requests/raise_for_status.py)
- [g4f/tools/fetch_and_scrape.py](g4f/tools/fetch_and_scrape.py)

</details>



The Python Client provides a high-level interface for interacting with g4f providers through synchronous and asynchronous APIs. It abstracts provider selection, request formatting, response streaming, and media handling into an OpenAI-compatible interface.

**Scope**: This page covers the `Client` and `AsyncClient` classes, their methods for chat completions and image generation, and response processing mechanisms. For HTTP API usage, see [5.1 FastAPI Application](). For direct provider usage without the client wrapper, see [4.2 ChatCompletion Interface]().

---

## Installation

The Python client is included in the core g4f package:

```bash
pip install -U g4f
```

Basic import:

```python
from g4f.client import Client, AsyncClient
```

**Sources**: [g4f/client/__init__.py:21-31]()

---

## Client Architecture

The client bridges the gap between high-level user requests and the underlying provider system. It utilizes `iter_run_tools` to orchestrate tool execution and `iter_response` to normalize diverse provider outputs into OpenAI-compatible objects.

### Data Flow and Entity Mapping

```mermaid
graph TB
    subgraph "Client_Classes [g4f/client/__init__.py]"
        Client["Client<br/>(Synchronous)"]
        AsyncClient["AsyncClient<br/>(Asynchronous)"]
    end
    
    subgraph "Client_Components"
        Chat["Chat<br/>client.chat"]
        Completions["Completions<br/>client.chat.completions"]
        Images["Images<br/>client.images"]
    end
    
    subgraph "Response_Processing [g4f/client/__init__.py]"
        iter_response["iter_response()<br/>Sync normalization"]
        async_iter_response["async_iter_response()<br/>Async normalization"]
    end
    
    subgraph "Response_Types [g4f/client/stubs.py]"
        ChatCompletion["ChatCompletion"]
        ChatCompletionChunk["ChatCompletionChunk"]
        ImagesResponse["ImagesResponse"]
        Image["Image"]
    end
    
    subgraph "Backend_Orchestration [g4f/tools/run_tools.py]"
        iter_run_tools["iter_run_tools()<br/>Tool orchestration"]
        async_iter_run_tools["async_iter_run_tools()<br/>Async tools"]
        ProviderHandler["BaseProvider<br/>create_async_generator()"]
    end
    
    Client --> Chat
    AsyncClient --> Chat
    Chat --> Completions
    Client --> Images
    
    Completions --> iter_run_tools
    Completions --> async_iter_run_tools
    
    iter_run_tools --> iter_response
    async_iter_run_tools --> async_iter_response
    
    iter_response --> ChatCompletion
    iter_response --> ChatCompletionChunk
    async_iter_response --> ChatCompletion
    
    Images --> ImagesResponse
    ImagesResponse --> Image
    
    iter_run_tools --> ProviderHandler
    async_iter_run_tools --> ProviderHandler
```

**Sources**: [g4f/client/__init__.py:21-34](), [g4f/client/stubs.py:116-156](), [g4f/client/stubs.py:241-288](), [g4f/tools/run_tools.py:20]()

---

## Synchronous Client

The `Client` class provides synchronous methods for text and image generation.

### Initialization

```python
from g4f.client import Client

# Basic initialization
client = Client()

# With proxy and API key
client = Client(
    proxies="http://localhost:3128",
    api_key="your-api-key"
)
```

**Constructor Parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `api_key` | `str` | API key for authenticated providers [g4f/client/types.py:23]() |
| `proxies` | `Union[dict, str]` | HTTP/HTTPS proxy configuration [g4f/client/types.py:24]() |
| `base_url` | `str` | Custom base URL for OpenAI-compatible APIs [g4f/client/types.py:26]() |

**Sources**: [g4f/client/types.py:15-36]()

---

## Chat Completions

### Completions.create() Implementation

When `create()` is called, the client processes media inputs via `resolve_media` [g4f/client/__init__.py:63-75](), selects the appropriate provider via service conversion [g4f/client/service.py:33](), and enters the tool execution loop.

```mermaid
graph LR
    create["Completions.create()"]
    resolve_media["resolve_media()<br/>g4f/client/__init__.py"]
    convert_to_provider["convert_to_provider()<br/>g4f/client/service.py"]
    iter_run_tools["iter_run_tools()<br/>g4f/tools/run_tools.py"]
    iter_response["iter_response()<br/>g4f/client/__init__.py"]
    
    create --> resolve_media
    resolve_media --> convert_to_provider
    convert_to_provider --> iter_run_tools
    iter_run_tools --> iter_response
    iter_response --> ChatCompletion
    iter_response --> ChatCompletionChunk
```

**Sources**: [g4f/client/__init__.py:63-75](), [g4f/client/__init__.py:84-202](), [g4f/client/service.py:33]()

### Response Normalization Logic

The `iter_response` function acts as a state machine that converts various provider-specific response types (like `FinishReason`, `JsonConversation`, `Usage`, `Reasoning`, `ToolCalls`) into a unified `ChatCompletion` or `ChatCompletionChunk` stream [g4f/client/__init__.py:84-202]().

Key behaviors in `iter_response`:
- **Reasoning Extraction**: Collects `Reasoning` chunks into a list to be returned in the final message [g4f/client/__init__.py:123-124, 194]().
- **Stop Sequences**: Uses `find_stop` to truncate content if a specified stop sequence is encountered [g4f/client/__init__.py:139-143]().
- **JSON Filtering**: If `response_format` is set to `json_object`, it uses `filter_json` to clean the output [g4f/client/__init__.py:174-176]().
- **Usage Tracking**: Automatically constructs a `UsageModel` based on token count if the provider does not supply one [g4f/client/__init__.py:158-161]().

**Sources**: [g4f/client/__init__.py:84-202](), [g4f/client/helper.py:39-55]()

### Response Types

#### ChatCompletion (Non-Streaming)
Returned when `stream=False`. It aggregates all chunks, including reasoning and tool calls, into a single object.

| Attribute | Type | Description |
|-----------|------|-------------|
| `choices[0].message.content` | `str` | The generated text [g4f/client/stubs.py:193, 225-226]() |
| `choices[0].message.reasoning` | `str` | Thinking process/reasoning tokens [g4f/client/stubs.py:194, 216-222]() |
| `usage` | `UsageModel` | Token consumption details [g4f/client/stubs.py:54-85]() |
| `provider` | `str` | Name of the provider that fulfilled the request [g4f/client/stubs.py:276]() |

**Sources**: [g4f/client/stubs.py:241-288](), [g4f/client/__init__.py:174-195]()

#### ChatCompletionChunk (Streaming)
Yielded when `stream=True`. Each chunk contains a `delta` object with incremental content [g4f/client/stubs.py:145]().

**Sources**: [g4f/client/stubs.py:116-156](), [g4f/client/__init__.py:144-153]()

---

## Image Generation

The `Images` class handles image creation. It supports downloading media and converting responses into a standardized format.

### Data Flow for Images

1.  **Request**: `images.generate()` is called with a prompt.
2.  **Media Resolution**: `resolve_media` prepares image inputs if present [g4f/client/__init__.py:63]().
3.  **Response Handling**: `iter_response` processes chunks. If a `MediaResponse` is received, it is handled via `add_chunk` [g4f/client/__init__.py:55-60]().
4.  **Finalization**: Returns an `ImagesResponse` containing `Image` objects with URLs or base64 data [g4f/client/stubs.py:302-321]().

**Sources**: [g4f/client/__init__.py:55-75](), [g4f/client/stubs.py:302-321]()

---

## Asynchronous Client

The `AsyncClient` uses `async_iter_response` and `async_iter_run_tools` to provide non-blocking I/O. It implements `anext` compatibility for environments where it might be missing [g4f/client/__init__.py:44-53]().

```python
from g4f.client import AsyncClient
import asyncio

async def main():
    client = AsyncClient()
    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": "Hello"}],
        stream=True
    )
    async for chunk in response:
        content = chunk.choices[0].delta.content
        if content:
            print(content, end="")

asyncio.run(main())
```

**Sources**: [g4f/client/__init__.py:204-325](), [g4f/client/__init__.py:44-53]()

---

## Error Handling

The client propagates specific exceptions defined in `g4f.errors`. The `raise_for_status` utility maps HTTP status codes and HTML content patterns to these exceptions.

### Status Mapping and Detection

| Exception | Cause | Detection Logic |
|-----------|-------|----------------|
| `RateLimitError` | Provider rate-limiting | Status 429, 402, or 504 [g4f/requests/raise_for_status.py:68-69, 78-79, 105-106, 116-117]() |
| `MissingAuthError` | Auth failure or bot detection | Status 401, 403 (OpenAI bot patterns), or 400 (Invalid key) [g4f/requests/raise_for_status.py:70-71, 74-75, 80-81, 107-108, 111-112, 117-118]() |
| `CloudflareError` | Cloudflare WAF challenge | Status 403 + `is_cloudflare()` check (detects spinners, "Just a moment", etc.) [g4f/requests/raise_for_status.py:17-27, 72-73, 109-110]() |
| `ResponseStatusError` | Generic HTTP failure | Status 502 or other unhandled non-200 statuses [g4f/requests/raise_for_status.py:76-77, 83-85, 113-114, 120-122]() |

**Sources**: [g4f/requests/raise_for_status.py:17-35](), [g4f/requests/raise_for_status.py:38-123]()

---

# Page: ChatCompletion Interface

# ChatCompletion Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The `ChatCompletion` class provides a static interface for text generation using the g4f provider ecosystem. It serves as a lower-level API compared to the `Client` class, exposing synchronous (`create`) and asynchronous (`create_async`) methods for direct interaction with AI models and providers. 

This interface handles the core logic of normalizing media inputs, resolving model-provider pairings, and managing the aggregation of response chunks into final strings when streaming is disabled.

**Sources:** [g4f/__init__.py:29-120](), [README.md:31-33]()

---

## Class Overview

The `ChatCompletion` class is a static utility class defined in the root `g4f` module. It does not maintain instance state; all operations are handled through `@staticmethod` decorators that orchestrate the request pipeline.

### Code Entity Space to System Architecture

The following diagram maps the static methods and their interactions with the internal service and provider layers.

```mermaid
graph TB
    subgraph "g4f/__init__.py"
        A["ChatCompletion.create()"] --> C["ChatCompletion._prepare_request()"]
        B["ChatCompletion.create_async()"] --> C["ChatCompletion._prepare_request()"]
        C["ChatCompletion._prepare_request()"]
    end
    
    subgraph "g4f/client/service.py"
        D["get_model_and_provider()"]
    end
    
    subgraph "g4f/providers/helper.py"
        E["concat_chunks()"]
        F["async_concat_chunks()"]
    end
    
    subgraph "g4f/providers/base_provider.py"
        G["get_provider_method()"]
        H["get_async_provider_method()"]
    end
    
    C -- "Resolves Model/Provider" --> D
    A -- "Fetch Method" --> G
    A -- "Aggregates Sync" --> E
    B -- "Fetch Method" --> H
    B -- "Aggregates Async" --> F
```

**Sources:** [g4f/__init__.py:29-120](), [g4f/__init__.py:16-18](), [g4f/providers/helper.py:15-17]()

---

## Method Signatures

### create (Synchronous)

The `create` method is the entry point for synchronous requests. It blocks until the full response is generated (unless `stream=True`).

```python
ChatCompletion.create(
    model: Union[Model, str],
    messages: Messages,
    provider: Union[ProviderType, str, None] = None,
    stream: bool = False,
    image: ImageType = None,
    image_name: Optional[str] = None,
    ignore_working: bool = False,
    ignore_stream: bool = False,
    **kwargs,
) -> Union[CreateResult, str]
```

**Sources:** [g4f/__init__.py:66-77]()

### create_async (Asynchronous)

The `create_async` method handles `asyncio`-based requests, returning either a coroutine for the full text or an async generator for streaming.

```python
ChatCompletion.create_async(
    model: Union[Model, str],
    messages: Messages,
    provider: Union[ProviderType, str, None] = None,
    stream: bool = False,
    image: ImageType = None,
    image_name: Optional[str] = None,
    ignore_working: bool = False,
    ignore_stream: bool = False,
    **kwargs,
) -> Union[AsyncResult, Coroutine[str]]
```

**Sources:** [g4f/__init__.py:93-104]()

---

## Parameter Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Union[Model, str]` | Required | Model name or `Model` instance (e.g., "gpt-4o"). |
| `messages` | `Messages` | Required | List of message dictionaries with `role` and `content`. |
| `provider` | `Union[ProviderType, str, None]` | `None` | Specific provider; if `None`, uses internal routing. |
| `stream` | `bool` | `False` | Whether to return a generator/iterator of chunks. |
| `image` | `ImageType` | `None` | Single image input (normalized to `media` list). |
| `image_name` | `Optional[str]` | `None` | Filename for the provided image. |
| `ignore_working` | `bool` | `False` | If True, includes providers marked as not working. |
| `ignore_stream` | `bool` | `False` | Forces complete response even if provider defaults to streaming. |
| `**kwargs` | `Any` | - | Parameters like `proxy`, `temperature`, or `top_p`. |

**Sources:** [g4f/__init__.py:31-41](), [g4f/__init__.py:67-76](), [g4f/__init__.py:94-103]()

---

## Request Preprocessing Flow

The `_prepare_request` method serves as the internal gatekeeper for all requests, ensuring data is formatted correctly before reaching the provider layer.

```mermaid
sequenceDiagram
    participant User as "Caller"
    participant Prep as "ChatCompletion._prepare_request"
    participant Service as "g4f.client.service.get_model_and_provider"
    
    User->>Prep: "Request(model,messages,image)"
    
    Note over Prep: "Media Normalization"
    alt image is provided
        Prep->>Prep: "kwargs[\"media\"] = [(image, image_name)]"
    else images in kwargs
        Prep->>Prep: "kwargs[\"media\"] = kwargs.pop(\"images\")"
    end
    
    Prep->>Service: "Resolve model and provider"
    Service-->>Prep: "(resolved_model, selected_provider)"
    
    Note over Prep: "Environment Config"
    alt proxy not in kwargs
        Prep->>Prep: "Load G4F_PROXY from os.environ"
    end
    
    Prep-->>User: "(model, provider, kwargs)"
```

**Key Logic:**
1. **Media Handling**: Consolidates `image` and `images` parameters into a single `media` list for provider compatibility [g4f/__init__.py:43-46]().
2. **Provider Selection**: Delegates to `get_model_and_provider` to find a working provider for the requested model, considering image support [g4f/__init__.py:48-55]().
3. **Proxy Injection**: Automatically injects the `G4F_PROXY` environment variable if no explicit proxy is passed in `kwargs` [g4f/__init__.py:57-60]().

**Sources:** [g4f/__init__.py:30-64](), [g4f/client/service.py:35-149]()

---

## Execution and Response Handling

### Synchronous Path (`create`)
1. **Prepare**: Calls `_prepare_request` to resolve model/provider and handle media [g4f/__init__.py:78-88]().
2. **Method Resolution**: Uses `get_provider_method` to retrieve the synchronous callable from the provider [g4f/__init__.py:89]().
3. **Invocation**: Executes the provider method with `model`, `messages`, and `stream` [g4f/__init__.py:90]().
4. **Post-processing**: If `stream` is `False`, it uses `concat_chunks` to join the result generator into a single string [g4f/__init__.py:91]().

### Asynchronous Path (`create_async`)
1. **Prepare**: Calls `_prepare_request` [g4f/__init__.py:105-115]().
2. **Method Resolution**: Uses `get_async_provider_method` to retrieve the `async` callable [g4f/__init__.py:116]().
3. **Invocation**: Executes the provider's async generator/method [g4f/__init__.py:117]().
4. **Post-processing**: If not streaming and the result is an async iterator, it uses `async_concat_chunks` to aggregate the stream into a final string [g4f/__init__.py:118-120]().

**Sources:** [g4f/__init__.py:66-120](), [g4f/providers/helper.py:17-17](), [g4f/providers/base_provider.py:16-16]()

---

## Integration with Provider System

The `ChatCompletion` interface acts as the bridge between high-level user intents and the heterogeneous provider implementations.

```mermaid
graph LR
    subgraph "InterfaceLayer"
        A["ChatCompletion"]
    end
    
    subgraph "RoutingLayer"
        B["get_model_and_provider"]
        C["IterListProvider"]
    end
    
    subgraph "ImplementationLayer"
        D["BaseProvider"]
        E["OpenaiTemplate"]
        F["AsyncGeneratorProvider"]
    end
    
    A -- "Resolves via" --> B
    B -- "Selects" --> C
    C -- "Iterates" --> D
    D -- "Inherited by" --> E
    D -- "Inherited by" --> F
```

### Provider Compatibility
For a provider to work with `ChatCompletion`, it must be resolvable via `get_model_and_provider` [g4f/client/service.py:35-149](). The routing logic checks if the provider is working (unless `ignore_working` is set) and verifies streaming support [g4f/client/service.py:137-153]().

**Sources:** [g4f/__init__.py:15-18](), [g4f/providers/base_provider.py:16-16](), [g4f/client/service.py:35-149]()

---

## Usage Examples

### Synchronous Text Generation
```python
import g4f

response = g4f.ChatCompletion.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Hello, how are you?"}],
)
print(response)
```

### Asynchronous Streaming
```python
import g4f
import asyncio

async def run_completion():
    response = g4f.ChatCompletion.create_async(
        model="gpt-4o",
        messages=[{"role": "user", "content": "Tell me a joke."}],
        stream=True
    )
    async for chunk in response:
        print(chunk, end="", flush=True)

asyncio.run(run_completion())
```

**Sources:** [README.md:50-53](), [g4f/__init__.py:66-120]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/PollinationsImage.py](g4f/Provider/PollinationsImage.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



This page documents the image generation capabilities of g4f, including the client API for creating images, handling various image input formats, processing responses, and storing generated media. For text-based chat completions, see [ChatCompletion Interface](). For general response handling patterns, see [Response Handling]().

## Overview

The g4f system supports image generation through multiple providers (e.g., PollinationsImage, Grok, Opera Aria) using a unified client interface. The system handles:

- **Image generation from text prompts** via `client.images.generate()` [g4f/client/__init__.py:21-21]()
- **Image variations and Vision** by providing reference images via the `media` parameter [g4f/client/__init__.py:63-75]()
- **Multiple response formats** (URLs, base64-encoded data) [g4f/client/stubs.py:232-246]()
- **Automatic media storage** in the `generated_media` or `generated_images` directory [g4f/image/copy_images.py:23-31]()
- **Format detection and conversion** for various image, audio, and video types [g4f/image/__init__.py:34-57]()
- **Multi-modal routing** through specialized providers like `Video` [g4f/Provider/needs_auth/Video.py:126-126]()

Sources: [g4f/client/__init__.py:21-21](), [g4f/client/stubs.py:232-246](), [g4f/image/copy_images.py:23-31](), [g4f/image/__init__.py:34-57](), [g4f/Provider/needs_auth/Video.py:126-126]()

---

## Image Generation API

### Client Methods

The `Client` and `AsyncClient` classes provide an `images` namespace with generation methods. The `Images` class in `stubs.py` handles the routing to the appropriate provider and manages the response lifecycle.

**Synchronous Example:**
```python
from g4f.client import Client

client = Client()
response = client.images.generate(
    model="flux",
    prompt="a white siamese cat",
    response_format="url"
)
print(f"Generated image URL: {response.data[0].url}")
```

**Async Example:**
```python
from g4f.client import AsyncClient
import asyncio

async def generate():
    client = AsyncClient()
    response = await client.images.generate(
        model="flux",
        prompt="a white siamese cat",
        response_format="b64_json"
    )
    return response.data[0].b64_json

asyncio.run(generate())
```

Sources: [g4f/client/__init__.py:21-21](), [g4f/client/stubs.py:228-250]()

### Method Signature & Parameters

The image generation methods support various parameters filtered through `SAFE_PARAMETERS`:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Image model name (e.g., "flux", "dall-e-3") |
| `prompt` | `str` | Text description of the image to generate |
| `response_format` | `str` | Output format: `"url"` or `"b64_json"` (default: `"url"`) |
| `width` / `height` | `int` | Image dimensions [g4f/providers/base_provider.py:55-56]() |
| `aspect_ratio` | `str` | Image dimensions (e.g., "1:1", "16:9") [g4f/providers/base_provider.py:66]() |
| `n` | `int` | Number of images to generate [g4f/providers/base_provider.py:67]() |
| `seed` | `int` | Random seed for reproducible generation [g4f/providers/base_provider.py:54]() |

Sources: [g4f/providers/base_provider.py:34-70](), [g4f/client/stubs.py:228-244]()

---

## Image Generation Request Flow

The following diagram illustrates how image generation requests flow from the client through the provider layer to local storage.

### Technical Data Flow: Client to Provider
```mermaid
sequenceDiagram
    participant U as "UserCode"
    participant C as "AsyncClient"
    participant I as "ImagesStub"
    participant P as "IterListProvider"
    participant BP as "PollinationsImage"
    participant S as "copy_media"

    U->>C: "images.generate(model='flux', prompt='...')"
    C->>I: "generate(...)"
    I->>P: "create_async_generator(...)"
    P->>BP: "create_async_generator(...)"
    BP->>BP: "HTTP Request to Provider API"
    BP-->>P: "yield ImageResponse(url, prompt)"
    P-->>I: "yield ImageResponse"
    I->>S: "copy_media([url])"
    S->>S: "Download and save to generated_media/"
    S-->>I: "Return local /media/ path"
    I-->>U: "ImagesResponse object"
```

Sources: [g4f/client/__init__.py:21-21](), [g4f/providers/retry_provider.py:160-188](), [g4f/image/copy_images.py:138-160]()

---

## Image Input Types and Conversions

The g4f system handles multiple image input formats through `ImageType`, processed via `PIL` (Pillow) and verification utilities.

### System Entity Mapping: Media Input Processing
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Input["UserImageInput"]
        NL_Detection["FormatDetection"]
        NL_Safety["URLSafetyCheck"]
    end

    subgraph "Code_Entity_Space"
        CE_ToImage["g4f.image.to_image()"]
        CE_IsMedia["g4f.image.is_data_an_media()"]
        CE_SafeUrl["g4f.image.is_safe_url()"]
    end

    NL_Input --> CE_ToImage
    NL_Detection --> CE_IsMedia
    NL_Safety --> CE_SafeUrl
```

Sources: [g4f/image/__init__.py:63-99](), [g4f/image/__init__.py:125-183]()

### Core Conversion Functions

#### `to_image(image: ImageType, is_svg: bool = False) -> Image.Image`
Converts inputs (bytes, data URIs, file paths) to a `PIL.Image` object. Handles SVG conversion using `cairosvg` if available [g4f/image/__init__.py:63-99]().

#### `is_data_an_media(data, filename: str = None) -> str`
Detects if provided data is an image or audio and returns the corresponding MIME type [g4f/image/__init__.py:186-198]().

#### `is_safe_url(url: str, allow_local: bool = False) -> bool`
Validates that HTTP/HTTPS URLs do not point to private, loopback, or reserved IP addresses unless explicitly permitted [g4f/image/__init__.py:125-183]().

Sources: [g4f/image/__init__.py:63-183](), [g4f/image/__init__.py:186-198]()

---

## Image Response Types

Generated media are encapsulated in structured response classes derived from `ResponseType`.

### Response Hierarchy
```mermaid
classDiagram
    class ResponseType {
        <<abstract>>
    }
    class MediaResponse {
        +str data
        +str alt
    }
    class ImageResponse {
        +str source_url
    }
    class AudioResponse {
        +str transcript
        +str source_url
    }
    class VideoResponse {
        +list urls
        +str source_url
    }

    ResponseType <|-- MediaResponse
    MediaResponse <|-- ImageResponse
    MediaResponse <|-- AudioResponse
    MediaResponse <|-- VideoResponse
```

Sources: [g4f/providers/response.py:135-220](), [g4f/image/copy_images.py:116-130]()

### Response Format Options

The `response_format` parameter determines the structure of `ImagesResponse`:
1. **`url`**: Returns local relative path under `/media/` (e.g., `/media/1710000000_hash.jpg`) [g4f/image/copy_images.py:117-129]().
2. **`b64_json`**: Extracts base64 payload from the generated asset and includes it directly in the JSON response [g4f/client/stubs.py:240-244]().

Sources: [g4f/client/stubs.py:232-246](), [g4f/image/copy_images.py:116-130]()

---

## Media Storage, Serving, and Filename Generation

Generated files are saved locally using structured filename hashing and directory resolution logic.

### System Entity Mapping: Media Storage
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Storage["MediaDiskStorage"]
        NL_Naming["FilenameSanitization"]
        NL_Directory["DirectoryResolution"]
    end

    subgraph "Code_Entity_Space"
        CE_Save["g4f.image.copy_images.save_response_media()"]
        CE_Filename["g4f.image.copy_images.get_filename()"]
        CE_Dir["g4f.image.copy_images.get_media_dir()"]
    end

    NL_Storage --> CE_Save
    NL_Naming --> CE_Filename
    NL_Directory --> CE_Dir
```

Sources: [g4f/image/copy_images.py:27-31](), [g4f/image/copy_images.py:68-130](), [g4f/image/copy_images.py:132-143]()

### Filename Generation

Filenames combine timestamps, secure alt-text slugs, and SHA256 content hashes to prevent collisions [g4f/image/copy_images.py:132-143]().

```python
def get_filename(tags: list[str], alt: str, extension: str, image: str) -> str:
    tags_str = f"{'+'.join([str(tag) for tag in tags if tag])}+" if tags else ""
    return "".join((
        f"{int(time.time())}_",
        f"{secure_filename(tags_str + alt)}_" if alt else secure_filename(tags_str),
        hashlib.sha256(
            str(time.time()).encode() if image is None else image.encode()
        ).hexdigest()[:16],
        extension
    ))
```

Sources: [g4f/image/copy_images.py:132-143]()

---

## Provider Implementations

### PollinationsImage Provider
`PollinationsImage` extends `Pollinations` to handle automated image generation routing, supporting parameters like `aspect_ratio`, `width`, `height`, `seed`, and `enhance` [g4f/Provider/PollinationsImage.py:10-54]().
Sources: [g4f/Provider/PollinationsImage.py:10-54]()

### Video Provider
The `Video` provider uses the Flim AI API for video searches, translating prompts to English before querying and returning structured `VideoResponse` objects [g4f/Provider/needs_auth/Video.py:15-164]().
Sources: [g4f/Provider/needs_auth/Video.py:15-164]()

### Opera Aria
`OperaAria` supports media uploads via an API endpoint for multi-modal tasks, backed by an anonymous token generation flow [g4f/Provider/OperaAria.py:48-137]().
Sources: [g4f/Provider/OperaAria.py:48-137]()

---

## Advanced Media Handling

- **Media Format Mapping**: Centralized mapping dictionaries (`EXTENSIONS_MAP` and `MEDIA_TYPE_MAP`) link file extensions to MIME types for images, audio, and video [g4f/image/__init__.py:34-60]().
- **Multi-Modal Merging**: The `merge_media` utility extracts attached files or images from user message histories to inject them into multimodal requests [g4f/tools/media.py:64-93]().

Sources: [g4f/image/__init__.py:34-60](), [g4f/tools/media.py:64-93]()

---

# Page: JavaScript Client

# JavaScript Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/cookies.py](g4f/cookies.py)
- [g4f/gui/server/website.py](g4f/gui/server/website.py)
- [g4f/requests/cdp.py](g4f/requests/cdp.py)

</details>



The JavaScript Client (`gpt4free.js`) is a browser-based and Node.js compatible client that provides direct access to AI model providers. It allows frontend applications to interface with the GPT4Free ecosystem using a syntax that mirrors the OpenAI SDK.

**Scope**: This page covers the JavaScript client usage, its relationship with the underlying provider infrastructure, and how it interacts with the backend server components. For the Python implementation, see [Python Client: 4.1](). For the server-side API details, see [FastAPI Application: 5.1]().

---

## Architecture and Data Flow

The JavaScript client is designed to facilitate communication between the browser/Node.js environment and the GPT4Free `Website` or direct provider endpoints. Static assets and client scripts are served via the Flask-based server implementation (`Website` class and `render` function).

**Diagram: JavaScript Client Entity Mapping**

```mermaid
graph TD
    JS_Client["Client"] --> JS_Chat["completions"]
    JS_Chat --> JS_Create["create"]
    JS_Create -- "HTTP Request" --> API_App["Website"]
    API_App -- "Renders / Serves" --> Render["render"]
    Render -- "Dist/Cache" --> StaticFiles["DIST_DIR"]
```
Sources: `[g4f/gui/server/website.py:33-65]()`, `[g4f/gui/server/website.py:145-156]()`

### Implementation Characteristics

| Feature | JavaScript Implementation | Python Backend Reference |
| :--- | :--- | :--- |
| **Streaming** | Browser `fetch` / SSE | `AsyncResult` [g4f/typing.py:11-11]() |
| **Asset Serving** | `render()` / `send_from_directory` | `Website` class [g4f/gui/server/website.py:145-156]() |
| **Path Security** | `secure_filename` validation | `render` [g4f/gui/server/website.py:33-65]() |
| **Async Operations** | Promises / `async-await` | `ChatCompletion.create_async` [g4f/__init__.py:92-118]() |

Sources: `[g4f/gui/server/website.py:33-156]`, `[g4f/typing.py:11-11]()`

---

## Usage Examples

### Basic Chat Completion

The client follows the standard completion pattern. It is distributed via static routes or can be bundled for local use.

```javascript
import Client from 'https://g4f.dev/dist/js/client.js';

const client = new Client();
const response = await client.chat.completions.create({
    model: 'gpt-4o',
    messages: [{ role: 'user', content: 'What is GPT4Free?' }],
    stream: false
});

console.log(response.choices[0].message.content);
```
Sources: `[g4f/__init__.py:65-90]()`, `[g4f/gui/server/website.py:33-65]()`

### Image Generation

The JavaScript client can trigger image generation by specifying image-capable models. The backend processes these through server-side handlers and rendering utilities.

**Diagram: Media Request Flow**

```mermaid
sequenceDiagram
    participant JS as "ClientJS"
    participant API as "Website"
    participant Render as "render"
    participant Cache as "DIST_DIR"

    JS->>API: GET /chat/
    API->>Render: render(filename="chat")
    Render->>Cache: Check DIST_DIR
    Cache-->>Render: Return Static Asset
    Render-->>API: HTML / JS / Webmanifest
    API-->>JS: Response Content
```
Sources: `[g4f/gui/server/website.py:33-142]`, `[g4f/gui/server/website.py:145-156]()`

---

## Supported Parameters

The JavaScript client passes parameters to backend routing structures which handle environment-level configurations like cookies and headers via `BrowserConfig` and `CookiesConfig`.

| Parameter | Type | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| `model` | `string` | Target LLM or Image model | [g4f/cookies.py:77-90]() |
| `messages` | `Messages` | List of role/content objects | [g4f/cookies.py:66-74]() |
| `stream` | `boolean` | Enable chunked streaming | [g4f/requests/cdp.py:7-20]() |
| `image` | `ImageType` | Input image for vision models | [g4f/requests/cdp.py:88-100]() |
| `proxy` | `string` | Override proxy configuration | [g4f/cookies.py:96-113]() |

Sources: `[g4f/cookies.py:66-113]`, `[g4f/requests/cdp.py:7-100]()`

---

## Security and Integration

### CORS and API Keys
The client communicates with the GPT4Free server infrastructure. 
1. **CORS**: The server environment allows cross-origin requests to support browser-based clients.
2. **Authentication**: Cookie and header configs are managed through `CookiesConfig` and `HeadersConfig` [g4f/cookies.py:66-75]().

### Web GUI Interaction
The official Web GUI utilizes this JavaScript client logic to communicate with the Flask-based backend and static file serving pipelines.

**Diagram: GUI to Backend Communication**

```mermaid
graph LR
    GUI["WebGUI"] --> JS_SDK["ClientJS"]
    JS_SDK -- "/chat/" --> Website_Class["Website"]
    Website_Class -- "render" --> Flask_Route["render"]
```
Sources: `[g4f/gui/server/website.py:33-142]`, `[g4f/gui/server/website.py:145-156]()`

### Response Handling
The client handles both synchronous and asynchronous results. Caching behavior for static resources and JavaScript bundles ensures immediate re-validation (`max-age=0` + ETag 304s) for `.js` and `.webmanifest` files [g4f/gui/server/website.py:57-60]().

Sources: `[g4f/gui/server/website.py:33-65]`, `[g4f/gui/server/website.py:145-156]()`

---

# Page: Response Handling

# Response Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/client/__init__.py](g4f/client/__init__.py)
- [g4f/client/stubs.py](g4f/client/stubs.py)
- [g4f/providers/retry_provider.py](g4f/providers/retry_provider.py)
- [g4f/requests/raise_for_status.py](g4f/requests/raise_for_status.py)

</details>



This page documents how g4f processes and handles responses from AI providers, including streaming responses, error management, and the various response object structures. Understanding response handling is essential for working with both synchronous and asynchronous client APIs.

For information about making requests, see [Python Client](4.1) and [ChatCompletion Interface](4.2). For details on specific response types generated by providers, see [Provider Implementations](8).

## Response Processing Pipeline

Responses from providers flow through a processing pipeline that transforms raw provider output into structured response objects. The core functions `iter_response` and `async_iter_response` handle this transformation for synchronous and asynchronous contexts respectively [g4f/client/__init__.py:83-206]().

**Response Processing Flow**

```mermaid
flowchart TD
    ProviderOutput["Provider Output<br/>AsyncIterator or Iterator"]
    
    ProcessingFunction{"Processing Function"}
    SyncPath["iter_response()<br/>g4f.client.iter_response"]
    AsyncPath["async_iter_response()<br/>g4f.client.async_iter_response"]
    
    ChunkClassification{"Chunk Classification<br/>isinstance() checks"}
    
    FinishReasonChunk["FinishReason<br/>Set finish_reason"]
    JsonConversationChunk["JsonConversation<br/>Store conversation"]
    ToolCallsChunk["ToolCalls<br/>Collect tool_calls"]
    UsageChunk["Usage<br/>Store usage stats"]
    ProviderInfoChunk["ProviderInfo<br/>Store provider/model"]
    ReasoningChunk["Reasoning<br/>Append to reasoning list"]
    HiddenResponseChunk["HiddenResponse<br/>Skip/continue"]
    ContentChunk["Content Chunk<br/>add_chunk()"]
    
    StreamDecision{"stream=True?"}
    YieldChunk["Yield ChatCompletionChunk<br/>with delta content"]
    AccumulateContent["Accumulate content<br/>for final response"]
    
    FinalResponse["Final Response<br/>ChatCompletion or<br/>ChatCompletionChunk"]
    
    ProviderOutput --> ProcessingFunction
    ProcessingFunction --> SyncPath
    ProcessingFunction --> AsyncPath
    
    SyncPath --> ChunkClassification
    AsyncPath --> ChunkClassification
    
    ChunkClassification --> FinishReasonChunk
    ChunkClassification --> JsonConversationChunk
    ChunkClassification --> ToolCallsChunk
    ChunkClassification --> UsageChunk
    ChunkClassification --> ProviderInfoChunk
    ChunkClassification --> ReasoningChunk
    ChunkClassification --> HiddenResponseChunk
    ChunkClassification --> ContentChunk
    
    ContentChunk --> StreamDecision
    StreamDecision -->|"Yes"| YieldChunk
    StreamDecision -->|"No"| AccumulateContent
    
    YieldChunk --> FinalResponse
    AccumulateContent --> FinalResponse
```

**Sources:** [g4f/client/__init__.py:83-206]()

**Key Processing Steps**

| Step | Function | Purpose |
|------|----------|---------|
| Chunk Classification | `is_content()` | Determine if a chunk is visible content or metadata [g4f/providers/response.py:11-16]() |
| Content Accumulation | `add_chunk()` | Build complete response text by concatenating strings or handling media objects [g4f/client/__init__.py:54-59]() |
| Response Iteration | `iter_response()` | Iterates over response chunks and structures them into completion objects [g4f/client/__init__.py:83-202]() |
| Status Validation | `raise_for_status_async()` | Inspects HTTP response statuses and raises appropriate exceptions (`RateLimitError`, `MissingAuthError`, etc.) [g4f/requests/raise_for_status.py:38-88]() |

**Sources:** [g4f/client/__init__.py:54-202](), [g4f/providers/response.py:11-16](), [g4f/requests/raise_for_status.py:38-88]()

## Response Type Hierarchy

g4f uses a rich type system to represent different aspects of provider responses. The base `ResponseType` class defines the interface, with specialized subclasses for various response categories.

**Response Type System**

```mermaid
flowchart TD
    ResponseType["ResponseType<br/>g4f.providers.response.ResponseType"]
    
    HiddenResponse["HiddenResponse<br/>__str__ returns empty string"]
    JsonMixin["JsonMixin<br/>get_dict() support"]
    ObjectMixin["ObjectMixin<br/>Nested dict to object conversion"]
    
    VisibleTypes["Visible Content Types"]
    MetadataTypes["Metadata Types"]
    MediaTypes["Media Types"]
    
    ContentTypes["Text Content<br/>Standard str chunks"]
    ReasoningType["Reasoning<br/>Thinking process tokens"]
    SourcesType["Sources<br/>List of citation links"]
    
    FinishReasonType["FinishReason<br/>reason: str"]
    UsageType["Usage<br/>Token consumption stats"]
    ToolCallsType["ToolCalls<br/>List of tool calls"]
    HeadersResponse["HeadersResponse<br/>HTTP Headers"]
    JsonRequest["JsonRequest<br/>Internal request logs"]
    
    MediaResponseType["MediaResponse<br/>Base for media types"]
    ImageResponseType["ImageResponse<br/>Markdown image strings"]
    AudioResponseType["AudioResponse<br/>Data and transcript"]
    
    ResponseType --> VisibleTypes
    ResponseType --> HiddenResponse
    
    VisibleTypes --> ContentTypes
    VisibleTypes --> ReasoningType
    VisibleTypes --> SourcesType
    
    HiddenResponse --> MetadataTypes
    MetadataTypes --> FinishReasonType
    MetadataTypes --> UsageType
    MetadataTypes --> ToolCallsType
    MetadataTypes --> HeadersResponse
    MetadataTypes --> JsonRequest
    
    VisibleTypes --> MediaTypes
    MediaTypes --> MediaResponseType
    MediaResponseType --> ImageResponseType
    MediaResponseType --> AudioResponseType
    
    JsonMixin --> FinishReasonType
    JsonMixin --> UsageType
    ObjectMixin --> JsonResponse
    ObjectMixin --> HeadersResponse
```

**Sources:** [g4f/client/stubs.py:1-429](), [g4f/client/__init__.py:1-206]()

**Response Type Categories**

| Category | Types | Purpose |
|----------|-------|---------|
| Content | `str`, `Reasoning`, `Sources` | Visible response content and generation metadata [g4f/client/stubs.py:11-13]() |
| Metadata | `FinishReason`, `Usage`, `ToolCalls` | Hidden response metadata tracking status and tool operations [g4f/client/stubs.py:55-123]() |
| Media | `ImageResponse`, `AudioResponse` | Media content with URLs and base64 transcripts [g4f/client/stubs.py:191-221]() |

**Sources:** [g4f/client/stubs.py:11-221]()

## Response Objects & Serialization

g4f provides structured response objects (such as `ChatCompletion`, `ChatCompletionChunk`, and `UsageModel`) defined via Pydantic or custom lightweight base models [g4f/client/stubs.py:34-40](). These structures conform with OpenAI schema formats for compatibility across API wrappers and client libraries.

**Data Handling Mixins and Stubs**

| Model / Class | Field / Method | Description |
|-------|--------|-------------|
| `UsageModel` | `model_construct()` | Constructs usage and token consumption data objects [g4f/client/stubs.py:65-91]() |
| `ToolCallModel` | `model_construct()` | Ensures function arguments are properly serialized to JSON strings [g4f/client/stubs.py:107-122]() |
| `ChatCompletionChunk` | `model_construct()` | Constructs streaming delta response segments [g4f/client/stubs.py:136-157]() |

**Sources:** [g4f/client/stubs.py:34-164]()

## Streaming Response Handling

Streaming responses allow clients to receive partial results chunk by chunk. The iteration loop processes each item from the provider generator, filtering or accumulating content based on whether `stream=True` is set [g4f/client/__init__.py:143-152]().

**Streaming Content Identification**
A chunk is considered content if it is:
1. A standard string chunk (`str`).
2. A `MediaResponse` or `AudioResponse` instance [g4f/client/__init__.py:55-56]().
3. Excluded from being pure control messages like `Reasoning` or `ToolCalls` when adding text content sequentially [g4f/client/__init__.py:57-58]().

**Sources:** [g4f/client/__init__.py:54-60]()

## Error Management and Status Validation

When requests fail or return non-success HTTP status codes, g4f intercepts the response via status validators like `raise_for_status` and `raise_for_status_async` [g4f/requests/raise_for_status.py:38-123]().

**Error Mapping Table**

| Status Code / Condition | Exception Raised | Description |
|-------------------------|------------------|-------------|
| `429`, `402`, `504` | `RateLimitError` | Rate limits exceeded or gateway timeout encountered [g4f/requests/raise_for_status.py:70-81]() |
| `401`, `400` ("API key not valid") | `MissingAuthError` | Authentication failure or invalid credentials [g4f/requests/raise_for_status.py:72-83]() |
| `403` (Cloudflare challenge) | `CloudflareError` | Cloudflare bot protection block encountered [g4f/requests/raise_for_status.py:74-75]() |
| `403` (OpenAI/Arena bot page) | `MissingAuthError` | Automated bot challenge page or captcha triggered [g4f/requests/raise_for_status.py:76-77]() |
| `502` | `ResponseStatusError` | Upstream provider bad gateway error [g4f/requests/raise_for_status.py:78-79]() |

**Sources:** [g4f/requests/raise_for_status.py:38-123]()

---

# Page: Integration Libraries

# Integration Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/audio/MarkItDown.py](g4f/Provider/audio/MarkItDown.py)
- [g4f/client/helper.py](g4f/client/helper.py)
- [g4f/integration/markitdown/__init__.py](g4f/integration/markitdown/__init__.py)
- [g4f/integration/markitdown/_audio_converter.py](g4f/integration/markitdown/_audio_converter.py)
- [g4f/integration/markitdown/_base_converter.py](g4f/integration/markitdown/_base_converter.py)
- [g4f/integration/markitdown/_image_converter.py](g4f/integration/markitdown/_image_converter.py)
- [g4f/integration/markitdown/_llm_caption.py](g4f/integration/markitdown/_llm_caption.py)
- [g4f/integration/markitdown/_transcribe_audio.py](g4f/integration/markitdown/_transcribe_audio.py)
- [g4f/integration/markitdown/_youtube_converter.py](g4f/integration/markitdown/_youtube_converter.py)
- [g4f/mcp/pa_downloader.py](g4f/mcp/pa_downloader.py)
- [g4f/tools/optimize_request.py](g4f/tools/optimize_request.py)
- [g4f/tools/run_tools.py](g4f/tools/run_tools.py)
- [g4f/tools/token_optimizer.py](g4f/tools/token_optimizer.py)

</details>



This document covers the integration modules that enable `g4f` to work seamlessly with popular AI framework libraries and tool ecosystems: **pydantic_ai**, **LangChain**, and **MarkItDown**. These integration modules provide adapters and compatibility layers that allow g4f's multi-provider system to be used through standardized framework interfaces.

For direct programmatic access using g4f's native client, see [Python Client](#4.1). For information about the underlying provider system, see [Provider Base Classes](#7.4).

---

## Overview

The g4f project provides integration modules located in `g4f/integration/`:

| Module | Framework / Tool | Purpose |
|--------|------------------|---------|
| `pydantic_ai.py` | [Pydantic AI](https://ai.pydantic.dev/) | Adapter to use g4f providers as pydantic_ai Model implementations |
| `langchain.py` | [LangChain](https://python.langchain.com/) | Wrapper to use g4f providers through LangChain's ChatOpenAI interface |
| `markitdown/` | [MarkItDown](https://github.com/microsoft/markitdown) | Custom converters for audio, images, YouTube, and LLM captioning backed by g4f |

These integrations allow users to leverage g4f's multi-provider infrastructure while utilizing familiar framework APIs, structured outputs, audio transcription, and document processing.

Sources: [g4f/integration/pydantic_ai.py:1-111](), [g4f/integration/langchain.py:1-51](), [g4f/integration/markitdown/__init__.py:1-131]()

---

## Integration Architecture

The following diagram illustrates how the integration layers bridge framework-specific abstractions to the core `g4f` execution pipeline.

**Framework to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Framework Space"
        PydanticAI["pydantic_ai.Agent"]
        LangChain["langchain_community.chat_models.openai.ChatOpenAI"]
        MarkItDownEngine["markitdown.MarkItDown"]
    end
    
    subgraph "Integration Adapters (g4f/integration/)"
        AIModel["AIModel (g4f/integration/pydantic_ai.py)"]
        ChatAI["ChatAI (g4f/integration/langchain.py)"]
        MarkItDownProvider["MarkItDown (g4f/Provider/audio/MarkItDown.py)"]
        AudioConverter["AudioConverter (g4f/integration/markitdown/_audio_converter.py)"]
    end
    
    subgraph "G4F Client Space (g4f/client/)"
        AsyncClient["AsyncClient (g4f/client/__init__.py)"]
        Client["Client (g4f/client/__init__.py)"]
    end
    
    subgraph "G4F Core Space"
        ChatCompletion["ChatCompletion (g4f/client/__init__.py)"]
        Provider["BaseProvider (g4f/Provider/base_provider.py)"]
    end
    
    PydanticAI --> AIModel
    LangChain --> ChatAI
    MarkItDownEngine --> MarkItDownProvider
    MarkItDownProvider --> AudioConverter
    
    AIModel --> AsyncClient
    ChatAI --> Client
    ChatAI --> AsyncClient
    
    AsyncClient --> ChatCompletion
    Client --> ChatCompletion
    
    ChatCompletion --> Provider
```

**Architecture Overview:** Both framework adapters wrap g4f's native clients (`Client`, `AsyncClient`) to expose them through framework-specific interfaces. The `AIModel` class extends pydantic_ai's `OpenAIChatModel` [g4f/integration/pydantic_ai.py:26]() to provide async streaming responses, while `ChatAI` extends LangChain's `ChatOpenAI` [g4f/integration/langchain.py:38]() to provide both sync and async interfaces. Additionally, the MarkItDown integration provides specialized document and media converters (`AudioConverter`, `YouTubeConverter`, `llm_caption`) that feed into g4f audio and provider routines [g4f/integration/markitdown/_audio_converter.py:27-113](), [g4f/integration/markitdown/_youtube_converter.py:113-202](), [g4f/integration/markitdown/_llm_caption.py:8-58]().

Sources: [g4f/integration/pydantic_ai.py:25-111](), [g4f/integration/langchain.py:38-51](), [g4f/integration/markitdown/_audio_converter.py:27-113](), [g4f/integration/markitdown/_youtube_converter.py:113-202]()

---

## Pydantic AI Integration

### AIModel Class

The `AIModel` class at [g4f/integration/pydantic_ai.py:25-111]() serves as the main integration point for pydantic_ai. It inherits from `OpenAIChatModel` [g4f/integration/pydantic_ai.py:26]() to leverage built-in OpenAI-compatible logic while overriding execution to use `g4f`.

```python
@dataclass(init=False)
class AIModel(OpenAIChatModel):
    client: AsyncClient
    system_prompt_role: OpenAISystemPromptRole | None
    _model_name: str
    _provider: str
    _system: Optional[str]
```

**Key Fields:**
- `client`: Instance of `g4f.client.AsyncClient` [g4f/integration/pydantic_ai.py:29]() used for API calls.
- `_model_name`: The model identifier (e.g., "gpt-4o") [g4f/integration/pydantic_ai.py:56]().
- `_provider`: The provider name string or class name [g4f/integration/pydantic_ai.py:57]().
- `system_prompt_role`: Controls the role for system messages [g4f/integration/pydantic_ai.py:59]().

**Initialization:** [g4f/integration/pydantic_ai.py:36-60]()
The `__init__` method accepts `model_name`, an optional `provider`, and `**kwargs` which are passed to the `AsyncClient` [g4f/integration/pydantic_ai.py:58]().

Sources: [g4f/integration/pydantic_ai.py:25-60]()

---

### Response Processing Pipeline

The data flow from a provider's raw output to a PydanticAI-compatible `ModelResponse` is handled by the `_process_response` method.

**Natural Language to Code Entity Space**
```mermaid
sequenceDiagram
    participant Agent as "pydantic_ai.Agent"
    participant AIModel as "AIModel (g4f/integration/pydantic_ai.py)"
    participant Client as "AsyncClient (g4f/client/__init__.py)"
    participant CC as "ChatCompletion (g4f/client/__init__.py)"
    
    Agent->>AIModel: "request_async(messages)"
    AIModel->>Client: "chat.completions.create()"
    Client->>CC: "create_async()"
    
    CC-->>Client: "yield ChatCompletion object"
    
    Client-->>AIModel: "Final ChatCompletion"
    AIModel->>AIModel: "_process_response(response)"
    Note over AIModel: "Maps reasoning to ThinkingPart"
    Note over AIModel: "Maps tool_calls to ToolCallPart"
    
    AIModel-->>Agent: "ModelResponse(parts, usage)"
```

**Response Processing:** The `_process_response` method at [g4f/integration/pydantic_ai.py:67-111]() converts g4f's `ChatCompletion` objects into pydantic_ai's `ModelResponse` format:

1. **Reasoning Extraction:** If the response message has a `reasoning` attribute, it's converted to a `ThinkingPart` [g4f/integration/pydantic_ai.py:72-77]().
2. **Content Processing:** Message content is split into text and thinking segments using `split_content_into_text_and_thinking()` [g4f/integration/pydantic_ai.py:86-89]().
3. **Tool Calls:** Tool calls in `choice.message.tool_calls` are converted to `ToolCallPart` instances [g4f/integration/pydantic_ai.py:90-96]().
4. **Usage Tracking:** Token usage (`prompt_tokens`, `completion_tokens`) is converted to `RequestUsage` [g4f/integration/pydantic_ai.py:97-100]().

Sources: [g4f/integration/pydantic_ai.py:67-111]()

---

### Model Inference Patching

The integration provides a patching mechanism to intercept pydantic_ai's model resolution, allowing the use of a `g4f:` prefix in strings.

**Logic Flow:** [g4f/integration/pydantic_ai.py:114-123]()
- `g4f:model-name` → Uses `AIModel(model)`.
- `g4f:provider:model-name` → Forces a specific provider via `AIModel(model, provider=provider)`.

**Activation:** Call `patch_infer_model(api_key=None)` at [g4f/integration/pydantic_ai.py:126-129]() to replace pydantic_ai's default `infer_model` function with `new_infer_model` via `functools.partial`.

Sources: [g4f/integration/pydantic_ai.py:114-129]()

---

## LangChain Integration

### ChatAI Class

The `ChatAI` class at [g4f/integration/langchain.py:38-51]() extends LangChain's `ChatOpenAI` to route requests through g4f. It initializes g4f's native clients within the `validate_environment` method.

**Key Features:**
- **Dual Client Support:** Initializes both `Client` [g4f/integration/langchain.py:49]() and `AsyncClient` [g4f/integration/langchain.py:50]() for sync/async support.
- **Provider Selection:** Extracts `provider` from `model_kwargs` to configure internal g4f clients [g4f/integration/langchain.py:45-47]().
- **Default Model:** Defaults to `gpt-4o` [g4f/integration/langchain.py:39]().

Sources: [g4f/integration/langchain.py:38-51]()

---

### Message Conversion

LangChain messages must be converted to the OpenAI-compatible dictionary format used by `g4f`.

**Conversion Logic:** The `new_convert_message_to_dict` function at [g4f/integration/langchain.py:15-32]() handles this:
1. **G4F Messages:** Specifically handles `ChatCompletionMessage` instances [g4f/integration/langchain.py:17]().
2. **Tool Calls:** Extracts `tool_calls` (id, type, function) and formats them for g4f [g4f/integration/langchain.py:19-27]().
3. **Monkey Patching:** The module automatically patches LangChain's internal `convert_message_to_dict` at import time [g4f/integration/langchain.py:35]().

Sources: [g4f/integration/langchain.py:15-35]()

---

## MarkItDown Integration

The `g4f/integration/markitdown/` package integrates Microsoft's `MarkItDown` library with custom converters and g4f capabilities, such as audio transcription and LLM-based image captioning.

### Converters and Components
- **`AudioConverter`**: Converts audio formats (`.wav`, `.mp3`, `.m4a`, `.webm`) using `exiftool` metadata extraction and `speech_recognition` / faster-whisper transcription [g4f/integration/markitdown/_audio_converter.py:27-113]().
- **`YouTubeConverter`**: Parses YouTube URLs, extracts metadata, video descriptions, and transcripts via `youtube_transcript_api` [g4f/integration/markitdown/_youtube_converter.py:113-202]().
- **`llm_caption`**: Converts images to base64 data URIs and uses an OpenAI-compatible client to generate detailed image captions [g4f/integration/markitdown/_llm_caption.py:8-58]().
- **`MarkItDown` Provider**: Exposes audio transcription and document conversion as a g4f `AsyncGeneratorProvider` [g4f/Provider/audio/MarkItDown.py:18-58]().

Sources: [g4f/integration/markitdown/_audio_converter.py:27-113](), [g4f/integration/markitdown/_youtube_converter.py:113-202](), [g4f/integration/markitdown/_llm_caption.py:8-58](), [g4f/Provider/audio/MarkItDown.py:18-58]()

---

## Tool and Reasoning Support

Both Pydantic AI and LangChain integrations support advanced features like tool calling and reasoning (thinking) extraction.

| Feature | G4F Implementation | Integration Handling |
|---------|--------------------|----------------------|
| **Tool Calling** | `tool_calls` in message [g4f/integration/langchain.py:19]() | Converted to `ToolCallPart` (PydanticAI) [g4f/integration/pydantic_ai.py:92]() or `tool_calls` dict (LangChain). |
| **Reasoning** | `reasoning` attribute [g4f/integration/pydantic_ai.py:72]() | Extracted into `ThinkingPart` (PydanticAI) [g4f/integration/pydantic_ai.py:74](). |
| **Usage** | `usage` model [g4f/integration/pydantic_ai.py:97]() | Mapped to framework-specific usage metrics like `RequestUsage`. |

Sources: [g4f/integration/pydantic_ai.py:72-100](), [g4f/integration/langchain.py:19-27]()

---

## Example: Framework Comparison

```mermaid
graph LR
    subgraph "Pydantic AI"
        PA_Code["Agent(AIModel(...))"]
    end
    
    subgraph "LangChain"
        LC_Code["ChatAI(model=...)"]
    end
    
    subgraph "MarkItDown"
        MID_Code["MarkItDown()"]
    end
    
    subgraph "G4F Integration"
        AsyncC["AsyncClient (g4f/client/__init__.py)"]
        SyncC["Client (g4f/client/__init__.py)"]
        MIDProvider["MarkItDown Provider (g4f/Provider/audio/MarkItDown.py)"]
    end
    
    PA_Code --> AsyncC
    LC_Code --> AsyncC
    LC_Code --> SyncC
    MID_Code --> MIDProvider
    
    AsyncC --> CC["ChatCompletion.create_async"]
    SyncC --> CC_Sync["ChatCompletion.create"]
```

**Usage Guidelines:**
- **Pydantic AI:** Best for type-safe agents, structured data extraction, and using pydantic-based validation logic.
- **LangChain:** Best for complex chains, document retrieval (RAG), and existing LangChain ecosystems.
- **MarkItDown:** Best for processing rich media (audio, YouTube, images) into Markdown for ingestion pipelines.

Sources: [g4f/integration/pydantic_ai.py:1-129](), [g4f/integration/langchain.py:1-51](), [g4f/Provider/audio/MarkItDown.py:18-58]()

---

# Page: HTTP API Server

# HTTP API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/template/OpenaiTemplate.py](g4f/Provider/template/OpenaiTemplate.py)
- [g4f/api/__init__.py](g4f/api/__init__.py)
- [g4f/gui/server/api.py](g4f/gui/server/api.py)
- [g4f/gui/server/backend_api.py](g4f/gui/server/backend_api.py)
- [g4f/providers/base_provider.py](g4f/providers/base_provider.py)

</details>



The HTTP API Server provides programmatic access to g4f through a FastAPI-based REST API that implements OpenAI-compatible endpoints. The server is defined in [g4f/api/__init__.py:1-106]() and can be started via the CLI or embedded in other applications. It includes a built-in request logger [g4f/api/__init__.py:141-158]() for debugging API interactions and a visual log viewer [g4f/api/__init__.py:177-212]().

The API server operates independently from the Web GUI, though both can be served together when `AppConfig.gui` is enabled. For client library usage, see [Client Libraries](#4).

## Application Architecture

The FastAPI application is created through the `run_api()` or `create_app()` factory functions [g4f/api/__init__.py:1260-1306](), which initialize middleware, register routes, and optionally mount the Flask-based GUI using `WSGIMiddleware` [g4f/api/__init__.py:1298-1299]().

### Application Initialization Flow

```mermaid
graph TD
    subgraph "Entry Point Space"
        RunApi["run_api()"]
    end
    
    subgraph "Code Entity Space"
        CreateApp["create_app()"]
        Lifespan["@asynccontextmanager lifespan()"]
        FastAPIInit["app = FastAPI(lifespan=lifespan)"]
        CORSAdd["app.add_middleware(CORSMiddleware)"]
        ApiInit["api = Api(app)"]
        RegisterRoutes["api.register_routes()"]
        RegisterAuth["api.register_authorization()"]
        RegisterValidation["api.register_validation_exception_handler()"]
        GuiCheck{"AppConfig.gui?"}
        GUIMount["app.mount('/', WSGIMiddleware(get_gui_app()))"]
        StartupRead["read_cookie_files()"]
        StartupEnv["AppConfig.load_from_env()"]
        ShutdownBrowser["Stop nodriver instances"]
    end
    
    RunApi --> CreateApp
    CreateApp --> Lifespan
    Lifespan --> StartupRead
    Lifespan --> StartupEnv
    
    CreateApp --> FastAPIInit
    FastAPIInit --> CORSAdd
    CORSAdd --> ApiInit
    
    ApiInit --> RegisterRoutes
    ApiInit --> RegisterAuth
    ApiInit --> RegisterValidation
    
    RegisterValidation --> GuiCheck
    GuiCheck -->|Yes| GUIMount
    
    Lifespan -.->|shutdown| ShutdownBrowser
```

**Sources:** [g4f/api/__init__.py:1231-1258](), [g4f/api/__init__.py:1260-1306]()

### Api Class Architecture

The `Api` class [g4f/api/__init__.py:278-300]() is initialized with a FastAPI app instance and manages route registration, authentication, and conversation state.

| Component | Type | Purpose |
|-----------|------|---------|
| `app` | `FastAPI` | FastAPI application instance |
| `client` | `AsyncClient` | g4f client for API calls [g4f/api/__init__.py:281]() |
| `get_g4f_api_key` | `APIKeyHeader` | API key header extraction [g4f/api/__init__.py:282]() |
| `conversations` | `dict[str, dict[str, BaseConversation]]` | Conversation state storage [g4f/api/__init__.py:283]() |
| `security` | `HTTPBearer` | Bearer token authentication [g4f/api/__init__.py:285]() |
| `basic_security` | `HTTPBasic` | Basic authentication [g4f/api/__init__.py:286]() |

**Sources:** [g4f/api/__init__.py:278-300]()

## Child Pages Reference

This section provides a high-level overview of the API server's sub-modules. For deep technical details, refer to the following child pages:

### [FastAPI Application](#5.1)
Covers the implementation details of the `FastAPI` server, including OpenAI compatibility layers, the `lifespan` event handler [g4f/api/__init__.py:1231-1258](), and the `Api` class logic. For details, see [FastAPI Application](#5.1).

### [API Endpoints](#5.2)
A complete reference of all REST endpoints registered in `register_routes()`. This includes:
- **Models:** `/v1/models` [g4f/api/__init__.py:427]()
- **Chat:** `/v1/chat/completions` [g4f/api/__init__.py:540]()
- **Images:** `/v1/images/generations` [g4f/api/__init__.py:650]()
- **Audio:** `/v1/audio/transcriptions` [g4f/api/__init__.py:736]() and `/v1/audio/speech` [g4f/api/__init__.py:783]()
- **Files:** `/v1/files` [g4f/api/__init__.py:833]()
For details, see [API Endpoints](#5.2).

### [Backend API (Flask)](#5.3)
Details the `Backend_Api` class [g4f/gui/server/backend_api.py:108-120]() which serves the Web GUI. It handles specialized streaming for the web interface, manages provider-specific conversation endpoints like `/backend-api/v2/conversation` [g4f/gui/server/backend_api.py:276-318](), and integrates with `MarkItDown` for document processing [g4f/gui/server/backend_api.py:31-35](). For details, see [Backend API (Flask)](#5.3).

### [Authentication & Security](#5.4)
Explains the security mechanisms including `G4F_API_KEY` validation [g4f/api/__init__.py:288-300](), request signing, and the `has_crypto` session key management used for encrypting sensitive data in the GUI [g4f/gui/server/backend_api.py:131-182](). For details, see [Authentication & Security](#5.4).

### [Domain Routing & CDP Relay](#5.5)
Covers the domain router, local gateway proxy, and browser extension CDP relay exposed by the API server. For details, see [Domain Routing & CDP Relay](#5.5).

## Configuration

The `AppConfig` class stores global configuration for the API server, often loaded from environment variables during the lifespan startup [g4f/api/__init__.py:1237]().

| Configuration Option | Default | Environment Variable | Purpose |
|---------------------|---------|---------------------|---------|
| `g4f_api_key` | `None` | `G4F_API_KEY` | API key for authentication [g4f/api/__init__.py:292]() |
| `gui` | `False` | - | Mount GUI app at root path [g4f/api/__init__.py:1295]() |
| `demo` | `False` | - | Enable demo mode with specific auth constraints [g4f/api/__init__.py:247]() |
| `timeout` | 600 | `G4F_TIMEOUT` | Request timeout in seconds [g4f/config.py:85]() |

**Sources:** [g4f/api/__init__.py:1231-1238](), [g4f/api/__init__.py:1295-1300](), [g4f/config.py:85]()

## Request Processing Pipeline

The API server translates incoming HTTP requests into calls for the `AsyncClient` [g4f/api/__init__.py:281]().

```mermaid
graph LR
    subgraph "Request Entry"
        Request["HTTP Request<br/>(v1/chat/completions)"]
    end
    
    subgraph "FastAPI Code Entity Space"
        Config["ChatCompletionsConfig<br/>(Pydantic Stub)"]
        Auth["Api.authorization()"]
    end
    
    subgraph "Client Code Entity Space"
        AClient["AsyncClient.chat.completions.create()"]
        IterRes["iter_response() / async_iter_response()"]
    end
    
    subgraph "Provider Layer"
        AnyP["AnyProvider"]
        BaseP["BaseProvider.create_async_generator()"]
    end
    
    Request --> Auth
    Auth --> Config
    Config --> AClient
    AClient --> AnyP
    AnyP --> BaseP
    BaseP --> IterRes
    IterRes --> Request
```

**Sources:** [g4f/api/__init__.py:540-642](), [g4f/api/__init__.py:281](), [g4f/api/stubs.py:59-71]()

## API Data Structures

The server uses Pydantic models (stubs) to validate incoming requests and structure outgoing responses, ensuring compatibility with OpenAI-style integrations.

| Model Name | Source | Purpose |
|------------|--------|---------|
| `ChatCompletionsConfig` | [g4f/api/stubs.py:59-71]() | Validates chat request body (messages, model, stream, tools). |
| `ImageGenerationConfig` | [g4f/api/stubs.py:114-131]() | Validates image generation requests (prompt, size, quality). |
| `AudioSpeechConfig` | [g4f/api/stubs.py:195-204]() | Configuration for Text-to-Speech (TTS) requests. |
| `ErrorResponseModel` | [g4f/api/stubs.py:175-179]() | Standardized error format for API failures. |
| `FileResponseModel` | [g4f/api/stubs.py:181-186]() | Metadata structure for uploaded files. |

**Sources:** [g4f/api/stubs.py:1-204]()

---

# Page: FastAPI Application

# FastAPI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/examples/openaichat.py](etc/examples/openaichat.py)
- [g4f/Provider/template/OpenaiTemplate.py](g4f/Provider/template/OpenaiTemplate.py)
- [g4f/api/__init__.py](g4f/api/__init__.py)
- [g4f/api/run.py](g4f/api/run.py)
- [g4f/gui/server/api.py](g4f/gui/server/api.py)
- [g4f/gui/server/backend_api.py](g4f/gui/server/backend_api.py)
- [g4f/providers/base_provider.py](g4f/providers/base_provider.py)

</details>



This document describes the FastAPI-based HTTP server that provides the OpenAI-compatible REST API for the g4f system. The FastAPI application serves as the primary HTTP entry point for programmatic access, exposing endpoints for chat completions, image generation, model listing, and file operations.

For information about the Flask-based GUI backend that provides web interface endpoints, see [Backend API (Flask)](/5.3). For details on individual API endpoints and their request/response formats, see [API Endpoints](/5.2).

## Overview

The FastAPI application is implemented in `g4f/api/__init__.py`. It provides:

- OpenAI-compatible REST API endpoints (`/v1/*`) `[g4f/api/__init__.py:324-819]()`
- Provider-specific endpoints (`/api/{provider}/*`) `[g4f/api/__init__.py:557-561]()`
- Media serving endpoints (`/images/*`, `/media/*`) `[g4f/api/__init__.py:795-819]()`
- Cookie and HAR file upload functionality `[g4f/api/__init__.py:773-793]()`
- Optional GUI mounting via WSGI middleware `[g4f/api/__init__.py:135-139]()`
- Comprehensive error handling and validation `[g4f/api/__init__.py:163-178]()`
- Request authorization and authentication `[g4f/api/__init__.py:230-306]()`
- **Integrated Request Logging**: A built-in log store with a web-based viewer `[g4f/api/__init__.py:108-161]()`.

Sources: `[g4f/api/__init__.py:1-145]()`

## Application Factory Pattern

The application uses a factory pattern with specific creation functions for different deployment scenarios:

| Function | Debug | GUI | Demo Mode | Purpose |
|----------|-------|-----|-----------|---------|
| `create_app()` | No | Optional | No | Production deployment `[g4f/api/__init__.py:116-146]()` |
| `create_app_debug()` | Yes | No | No | Development with logging `[g4f/api/__init__.py:148-150]()` |
| `create_app_with_gui_and_debug()` | Yes | Yes | No | Full-featured development `[g4f/api/__init__.py:152-155]()` |
| `create_app_with_demo_and_debug()` | Yes | Yes | Yes | Public demo deployment `[g4f/api/__init__.py:157-161]()` |

The `create_app()` function orchestrates application initialization:

### Application Initialization Flow
```mermaid
graph TB
    subgraph Initialization ["g4f.api.create_app()"]
        FastAPI["FastAPI(lifespan=lifespan)"]
        CORSMiddleware["CORSMiddleware"]
        ApiInstance["Api(app)"]
        register_routes["Api.register_routes()"]
        register_auth["Api.register_authorization()"]
        register_validation["Api.register_validation_exception_handler()"]
        WSGIMiddleware["WSGIMiddleware"]
        check_gui{"AppConfig.gui"}
        check_ignored{"AppConfig.ignored_providers"}
        set_working["provider.working=False"]
        return_app["return app"]
    end
    
    FastAPI --> CORSMiddleware
    CORSMiddleware --> ApiInstance
    ApiInstance --> register_routes
    register_routes --> register_auth
    register_auth --> register_validation
    register_validation --> check_gui
    check_gui -->|Yes| WSGIMiddleware
    check_gui -->|No| check_ignored
    WSGIMiddleware --> check_ignored
    check_ignored -->|Yes| set_working
    check_ignored -->|No| return_app
    set_working --> return_app
```
Sources: `[g4f/api/__init__.py:116-146]`, `[g4f/api/__init__.py:148-161]()`

## Lifespan Management

The `lifespan` async context manager handles application startup and shutdown tasks:

```mermaid
sequenceDiagram
    participant FastAPI as "FastAPI"
    participant lifespan as "lifespan()"
    participant read_cookie_files as "read_cookie_files()"
    participant nodriver_cleanup as "nodriver_cleanup"
    
    FastAPI->>lifespan: "startup"
    alt not AppConfig.ignore_cookie_files
        lifespan->>read_cookie_files: "Load HAR/JSON files"
    else
        lifespan->>AppConfig: "load_from_env()"
    end
    lifespan-->>FastAPI: "ready"
    Note over FastAPI: "Application runs"
    FastAPI->>lifespan: "shutdown"
    alt has_nodriver
        lifespan->>nodriver_cleanup: "Stop browser instances"
    end
    lifespan-->>FastAPI: "complete"
```
Sources: `[g4f/api/__init__.py:97-115]()`

## Middleware Architecture

The FastAPI application implements two middleware layers: CORS and Authorization.

### CORS Middleware

The CORS middleware is configured with permissive settings for development and public API access:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)
```
Sources: `[g4f/api/__init__.py:119-127]()`

### Authorization Middleware

The authorization middleware implements an authentication system that supports multiple credential validation methods:

```mermaid
graph TB
    subgraph AuthLogic ["Api.register_authorization"]
        request["Incoming Request"]
        check_options{"request.method == OPTIONS"}
        check_api_key{"AppConfig.g4f_api_key"}
        get_bearer["Extract Bearer token"]
        validate_key{"Key matches"}
        decrypt_crypto{"has_crypto?"}
        decrypt_private["Decrypt with private_key"]
        check_expiry{"Key expired?"}
        set_admin["user = admin"]
        update_headers["update_headers(request)"]
        error_401["ErrorResponse 401"]
    end
    
    request --> check_options
    check_options -->|Yes| call_next
    check_options -->|No| check_api_key
    check_api_key -->|No| call_next
    check_api_key -->|Yes| get_bearer
    get_bearer --> validate_key
    validate_key -->|Match| set_admin
    validate_key -->|No Match| decrypt_crypto
    decrypt_crypto -->|Yes| decrypt_private
    decrypt_private --> check_expiry
    check_expiry -->|Valid| update_headers
    check_expiry -->|Invalid| error_401
    set_admin --> update_headers
```
Sources: `[g4f/api/__init__.py:230-306]()`

## Api Class Structure (Code Entity Mapping)

The `Api` class orchestrates route registration and request handling, linking high-level API operations to underlying client systems.

```mermaid
classDiagram
    class Api {
        -app: FastAPI
        -client: AsyncClient
        -conversations: dict
        +__init__(app: FastAPI)
        +register_routes()
        +register_authorization()
        +register_validation_exception_handler()
        +get_username(request: Request) str
    }
    
    class AsyncClient {
        +chat.completions.create()
        +images.generate()
    }
    
    Api --> AsyncClient : "uses g4f.client.AsyncClient"
    Api ..> FastAPI : "registers routes"
```
Sources: `[g4f/api/__init__.py:191-228]()`

## Request Logging System

The application features a built-in request/response logging mechanism that stores recent entries in a deque `_request_log` `[g4f/api/__init__.py:151-152]()`.

- **Sanitization**: Sensitive headers (`authorization`, `g4f-api-key`, `cookie`, etc.) are masked using `_sanitize_headers` `[g4f/api/__init__.py:143-159]()`.
- **Body Parsing**: Request bodies are parsed as JSON or UTF-8 strings by `_try_parse_body` `[g4f/api/__init__.py:161-175]()`.
- **Web Interface**: A static HTML template `_LOGS_HTML` provides a dark-themed UI to inspect traffic `[g4f/api/__init__.py:177-210]()`.

Sources: `[g4f/api/__init__.py:141-210]()`

## Error Response System

The application implements a custom `ErrorResponse` class for consistent error formatting across endpoints:

```mermaid
classDiagram
    class ErrorResponse {
        +media_type: str
        +from_exception(exception, config, status_code) classmethod
        +from_message(message, status_code, headers) classmethod
        +render(content) bytes
    }
    
    class Response {
        <<FastAPI>>
    }
    
    ErrorResponse --|> Response : "inherits"
```
Sources: `[g4f/api/__init__.py:163-178]()`

## Validation Exception Handler

The application customizes FastAPI's default validation error format via `Api.register_validation_exception_handler()` `[g4f/api/__init__.py:308-322]()` to provide cleaner JSON responses on invalid inputs.

Sources: `[g4f/api/__init__.py:308-322]()`

## Route Registration

The `register_routes()` method defines all API endpoints `[g4f/api/__init__.py:324-819]()`. Key route categories include:

- **Model Management**: `GET /v1/models` `[g4f/api/__init__.py:346-348]()`, `GET /api/{provider}/models` `[g4f/api/__init__.py:563-565]()`.
- **Chat Completion**: `POST /v1/chat/completions` `[g4f/api/__init__.py:436-438]()`, `POST /api/{provider}/chat/completions` `[g4f/api/__init__.py:557-559]()`.
- **Image & Media**: `POST /v1/images/generations` `[g4f/api/__init__.py:601-603]()`, `GET /images/{filename}` `[g4f/api/__init__.py:795-797]()`.
- **Audio & Uploads**: `POST /v1/audio/transcriptions` `[g4f/api/__init__.py:676-678]()`, `POST /v1/upload_cookies` `[g4f/api/__init__.py:773-775]()`.

Sources: `[g4f/api/__init__.py:324-819]()`

## GUI Integration

When `AppConfig.gui` is enabled, the application mounts the Flask-based GUI using WSGI middleware `[g4f/api/__init__.py:135-139]()`.

```mermaid
graph LR
    FastAPI["FastAPI App"]
    WSGIMiddleware["WSGIMiddleware (a2wsgi)"]
    FlaskApp["Flask GUI App g4f.gui.get_gui_app()"]
    
    FastAPI -->|mount at /| WSGIMiddleware
    WSGIMiddleware --> FlaskApp
```
Sources: `[g4f/api/__init__.py:135-139]`, `[g4f/api/__init__.py:50-55]()`

## Provider Filtering

The application supports runtime provider filtering via `AppConfig.ignored_providers` `[g4f/api/__init__.py:141-144]()`.

Sources: `[g4f/api/__init__.py:141-144]()`

## Conversation State Management

The `Api` class maintains conversation state in memory:

```python
self.conversations: dict[str, dict[str, BaseConversation]] = {}
```

The structure uses `conversation_id` as the primary key and `provider` name as the secondary key to store `BaseConversation` instances `[g4f/api/__init__.py:196]()`, enabling seamless session continuation `[g4f/api/__init__.py:467-470]`, `[g4f/api/__init__.py:511-515]()`.

Sources: `[g4f/api/__init__.py:196]`, `[g4f/api/__init__.py:467-470]`, `[g4f/api/__init__.py:511-515]()`

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/template/OpenaiTemplate.py](g4f/Provider/template/OpenaiTemplate.py)
- [g4f/api/__init__.py](g4f/api/__init__.py)
- [g4f/api/stubs.py](g4f/api/stubs.py)
- [g4f/gui/server/api.py](g4f/gui/server/api.py)
- [g4f/gui/server/backend_api.py](g4f/gui/server/backend_api.py)
- [g4f/providers/base_provider.py](g4f/providers/base_provider.py)

</details>



This wiki page provides a comprehensive reference of all API endpoints exposed by the g4f (GPT4Free) HTTP API server, covering both the FastAPI-based Interference API (`/v1/*`) and the Flask-based Backend API (`/backend-api/v2/*`). It details request/response schemas, parameter configurations, data flows, and error handling patterns.

---

## Overview

The g4f API server architecture combines a FastAPI-based high-performance asynchronous router for OpenAI-compatible client integration with a Flask-based backend API supporting the web GUI.

Title: "API Architecture and Component Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space: HTTP Client Requests"
        ClientReq["OpenAI Client / Browser GUI"]
    end

    subgraph "Code Entity Space: FastAPI & Flask Routing"
        FastAPIApp["FastAPI app instance in g4f/api/__init__.py"]
        FlaskBackend["FlaskBackend app in g4f/gui/server/backend_api.py"]
        ApiClass["Api class in g4f/gui/server/api.py"]
        Stubs["Pydantic Models in g4f/api/stubs.py"]
    end

    ClientReq -->|"POST /v1/chat/completions"| FastAPIApp
    ClientReq -->|"GET /backend-api/v2/public-key"| FlaskBackend
    FastAPIApp -->|"Validates via"| Stubs
    FlaskBackend -->|"Delegates via"| ApiClass
```
**Sources:** [g4f/api/__init__.py:20-30](), [g4f/gui/server/backend_api.py:114-135](), [g4f/gui/server/api.py:56-65](), [g4f/api/stubs.py:9-63]()

---

## 1. Application Lifecycle and Routing Setup

The FastAPI application is instantiated and configured with middleware, route handlers, and startup/shutdown event lifecycles.

Title: "FastAPI Initialization Flow"
```mermaid
graph TB
    subgraph "Initialization Pipeline"
        Start["Start Server Bootstrapping"] --> InitFastAPI["FastAPI() instance creation in g4f/api/__init__.py"]
        InitFastAPI --> AddMiddleware["Add CORSMiddleware & Security Headers"]
        AddMiddleware --> RegisterRoutes["Register /v1/* endpoints in g4f/api/__init__.py"]
        RegisterRoutes --> MountFlask["Mount Flask WSGI via a2wsgi if enabled in AppConfig"]
    end
```
**Sources:** [g4f/api/__init__.py:20-65](), [g4f/api/__init__.py:134-142]()

---

## 2. Model Discovery Endpoints

### GET /v1/models
Returns a list of all active models and providers available across the aggregated system.

- **Implementation**: Handled by the model routing layer using `Api.get_providers()` and model maps [g4f/gui/server/api.py:135-168]().
- **Response Schema**: Returns an array of `ModelResponseModel` objects [g4f/api/stubs.py:169-174]().

### GET /api/{provider}/models
Returns detailed capabilities and model listings for a specific provider.

- **Parameters**: `provider` (path parameter). Optional query/headers for `api_key` and `base_url`.
- **Implementation**: Calls `Api.get_provider_models()` which inspects provider capabilities (`vision_models`, `audio_models`, `image_models`) [g4f/gui/server/api.py:60-133]().

**Sources:** [g4f/gui/server/api.py:60-168](), [g4f/api/stubs.py:169-174]()

---

## 3. Chat Completion Endpoints

### POST /v1/chat/completions
The primary OpenAI-compatible endpoint for chat and text generation.

- **Request Validation**: Parsed and validated using `ChatCompletionsConfig` [g4f/api/stubs.py:64-76]().
- **Configuration Fields**:
  - `model` (`str`): Target model identifier.
  - `messages` (`Messages`): Array of chat messages with roles (`system`, `user`, `assistant`).
  - `stream` (`bool`): Enables Server-Sent Events (SSE) streaming.
  - `tools` (`list`): Optional tool definitions for function calling.
  - `conversation` (`dict`): Stateful conversation context.

Title: "Chat Completion Request Parsing"
```mermaid
graph LR
    subgraph "Request Processing"
        RawReq["HTTP POST /v1/chat/completions"] --> ParseConfig["ChatCompletionsConfig in g4f/api/stubs.py"]
        ParseConfig --> AsyncClientCall["AsyncClient.chat.completions.create()"]
        AsyncClientCall --> StreamCheck{"stream == True?"}
        StreamCheck -->|Yes| SSEResponse["StreamingResponse (SSE chunks)"]
        StreamCheck -->|No| JSONResponse["JSONResponse (Complete object)"]
    end
```
**Sources:** [g4f/api/stubs.py:64-76](), [g4f/api/__init__.py:436-535]()

---

## 4. Image Generation Endpoints

### POST /v1/images/generate
Generates images from textual prompts using configured image providers.

- **Request Validation**: Validated via `ImageGenerationConfig` [g4f/api/stubs.py:120-137]().
- **Parameters**: `prompt`, `model`, `provider`, `width`, `height`, `aspect_ratio`, `n`, `response_format`.
- **Response Format**: Returns URL references or base64-encoded image data according to `response_format`.

**Sources:** [g4f/api/stubs.py:120-137](), [g4f/api/__init__.py:543-580]()

---

## 5. Audio and File Processing Endpoints

### POST /v1/audio/transcriptions
Accepts audio file uploads and returns transcribed text.
- **Implementation**: Utilizes MarkItDown integrations or speech-to-text providers when available [g4f/api/__init__.py:637-641]().
- **Response Schema**: `TranscriptionResponseModel` [g4f/api/stubs.py:195-199]().

### POST /v1/audio/speech
Converts text strings into synthesized speech audio.
- **Request Body**: `AudioSpeechConfig` [g4f/api/stubs.py:201-209]().
- **Response**: `FileResponse` serving the synthesized audio with cleanup handled via `BackgroundTask` [g4f/api/__init__.py:716-723]().

**Sources:** [g4f/api/stubs.py:195-209](), [g4f/api/__init__.py:625-723]()

---

## 6. Backend API Endpoints (Flask GUI Backend)

When the Flask backend runs alongside or embedded in the API server, it exposes administrative and state management routes under `/backend-api/v2/*` and `/pa/*`.

### GET /pa/providers
- **Implementation**: Fetches the Provider Aggregator registry listing, caching results via `FileStorage` [g4f/gui/server/backend_api.py:191-206]().

### GET /backend-api/v2/public-key
- **Implementation**: Exposes encryption keys and session parameters for secure client communication when `has_crypto` is active [g4f/gui/server/backend_api.py:166-189]().

**Sources:** [g4f/gui/server/backend_api.py:166-206]()

---

## 7. Error Handling and Status Codes

The API maps internal g4f exceptions to standardized OpenAI-compatible JSON error responses with appropriate HTTP status codes.

| Status Code | Exception Type | Description |
| :--- | :--- | :--- |
| **401** | `MissingAuthError` | Authentication token or API key is missing [g4f/api/__init__.py:96](). |
| **404** | `ModelNotFoundError` | The requested model is invalid or unregistered [g4f/api/__init__.py:95](). |
| **422** | `RequestValidationError` | Pydantic schema validation failure on request payload [g4f/api/__init__.py:28](). |
| **429** | `RateLimitError` | Provider rate limit exceeded [g4f/api/__init__.py:99](). |
| **500** | `Exception` | Internal server or execution error [g4f/api/__init__.py:39](). |

**Sources:** [g4f/api/__init__.py:28-42](), [g4f/api/__init__.py:93-100]()

---

# Page: Backend API (Flask)

# Backend API (Flask)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/template/OpenaiTemplate.py](g4f/Provider/template/OpenaiTemplate.py)
- [g4f/api/__init__.py](g4f/api/__init__.py)
- [g4f/gui/server/api.py](g4f/gui/server/api.py)
- [g4f/gui/server/app.py](g4f/gui/server/app.py)
- [g4f/gui/server/backend_api.py](g4f/gui/server/backend_api.py)
- [g4f/providers/base_provider.py](g4f/providers/base_provider.py)

</details>



## Purpose and Scope

The Backend API is a Flask-based HTTP server that provides specialized endpoints for the Web GUI, focusing on file management, media serving, and stateful conversation handling. This is distinct from the primary FastAPI server documented in [5.1 FastAPI Application](), which provides OpenAI-compatible endpoints for programmatic access.

The Backend API implements the `Backend_Api` class in [g4f/gui/server/backend_api.py:114-124](), extending the base `Api` class from [g4f/gui/server/api.py:56-172](). It is integrated into the application environment alongside WSGI/ASGI middleware layers [g4f/api/__init__.py:60-65]().

Sources: [g4f/gui/server/backend_api.py:114-124](), [g4f/gui/server/api.py:56-172](), [g4f/api/__init__.py:60-65]()

---

## System Architecture

The Backend API operates as a companion service to the core library, providing GUI-specific functionality while sharing the same core provider and model infrastructure.

### System Entity Mapping

This diagram bridges natural language concepts to code entities within the Flask GUI server architecture.

```mermaid
graph TB
    subgraph "Web GUI Layer"
        WebGUI["BrowserInterface"]
    end
    
    subgraph "Backend API Entity Space"
        BackendApiClass["Backend_Api (g4f/gui/server/backend_api.py)"]
        BaseApiClass["Api (g4f/gui/server/api.py)"]
        CryptoHandler["CryptoHandlers (g4f/gui/server/crypto.py)"]
    end
    
    subgraph "Core Entity Space"
        ClientClass["Client (g4f/client/__init__.py)"]
        AnyProviderClass["AnyProvider (g4f/providers/any_provider.py)"]
        FileTools["FileStorage (g4f/providers/cache.py)"]
    end
    
    WebGUI -- "REST/SSE" --> BackendApiClass
    BackendApiClass -- "Inherits" --> BaseApiClass
    BackendApiClass -- "Uses" --> CryptoHandler
    BackendApiClass -- "Instantiates" --> ClientClass
    BaseApiClass -- "Lookups" --> AnyProviderClass
    BackendApiClass -- "Manages" --> FileTools
```

Sources: [g4f/gui/server/backend_api.py:114-136](), [g4f/gui/server/api.py:56-172](), [g4f/gui/server/crypto.py:37-47](), [g4f/providers/cache.py:1]()

---

## Endpoint Categories

The Backend API organizes endpoints into several functional categories:

### Model & Provider Information

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/backend-api/v2/models` | GET | List all available models with provider mappings [g4f/gui/server/backend_api.py:191-207]() |
| `/backend-api/v2/models/<provider>` | GET | Get models for a specific provider [g4f/gui/server/api.py:60-132]() |
| `/backend-api/v2/providers` | GET | List all working providers with capabilities [g4f/gui/server/api.py:135-168]() |
| `/pa/providers` | GET | Fetch and cache Provider Agent (PA) registry listings [g4f/gui/server/backend_api.py:191-207]() |

Sources: [g4f/gui/server/backend_api.py:191-207](), [g4f/gui/server/api.py:60-168]()

---

## Request Processing Flow

The Backend API processes requests through a layered approach that integrates with the core provider system.

### Execution Sequence Flow

```mermaid
sequenceDiagram
    participant GUI as "BrowserInterface"
    participant BAPI as "Backend_Api"
    participant API as "Api"
    participant CLT as "Client"
    participant PROV as "AsyncGeneratorProvider"
    
    GUI->>BAPI: POST /backend-api/v2/conversation
    BAPI->>BAPI: validate_secret(x-secret)
    BAPI->>API: _prepare_conversation_kwargs(json_data)
    API->>API: _create_response_stream(kwargs)
    API->>CLT: iter_run_tools(**kwargs)
    CLT->>PROV: create_async_generator()
    PROV-->>CLT: Yield Chunks (Text, Reasoning, Media)
    CLT-->>API: Yield Response Objects
    API->>API: _format_json(type, content)
    API-->>GUI: SSE Stream (text/event-stream)
```

Sources: [g4f/gui/server/backend_api.py:114-136](), [g4f/gui/server/api.py:56-172](), [g4f/client/__init__.py:1]()

---

## Conversation Processing Details

The response stream transformation relies on core helper functions within `Api` [g4f/gui/server/api.py:56-172]() to format chunks into Server-Sent Events (SSE) for the GUI client.

### Response Type Handling

| Response Type | JSON Key | Description |
|---------------|----------|-------------|
| `ProviderInfo` | `provider` | Metadata about the selected provider [g4f/gui/server/api.py:56-172]() |
| `MediaResponse` | `content` | Image/Video URLs after calling media handlers [g4f/gui/server/api.py:24-30]() |
| `Reasoning` | `reasoning` | Chain-of-thought or reasoning tokens [g4f/gui/server/api.py:30-30]() |
| `AudioResponse` | `content` | Base64 encoded audio data [g4f/gui/server/api.py:30-30]() |
| `JsonConversation` | `conversation` | Conversation state for context continuity [g4f/gui/server/api.py:30-30]() |

Sources: [g4f/gui/server/api.py:24-172](), [g4f/providers/response.py:58-64]()

---

## File Bucket System

The Backend API implements a file bucket system for document context management, allowing users to upload files that are processed and injected into conversations [g4f/gui/server/backend_api.py:67-73]().

### Upload and Conversion Flow

```mermaid
graph LR
    subgraph "Input Processing"
        Upload["POST /files/<bucket_id>"]
        TempFile["get_tempfile()"]
    end
    
    subgraph "Conversion Engines"
        MarkItDownEngine["MarkItDown.convert()"]
        PillowEngine["Image.thumbnail()"]
    end
    
    subgraph "Storage Space"
        MDFile["filename.md"]
        MediaDir["media/file"]
        ThumbDir["thumbnail/file"]
    end
    
    Upload --> TempFile
    TempFile -->|"Documents"| MarkItDownEngine
    TempFile -->|"Images"| PillowEngine
    MarkItDownEngine --> MDFile
    TempFile --> MediaDir
    PillowEngine --> ThumbDir
```

Sources: [g4f/gui/server/backend_api.py:67-73](), [g4f/tools/files.py:67-72]()

---

## Security Features

The Backend API implements security verification checks when cryptographic modules are present.

### Encryption and Secret Validation
When `has_crypto` is enabled, session keys are initialized [g4f/gui/server/backend_api.py:137-145]():
1. **Public Key Distribution**: `/backend-api/v2/public-key` exposes the PEM-encoded public key [g4f/gui/server/backend_api.py:166-189]().
2. **Secret Validation**: The `validate_secret` closure decrypts incoming request headers (`x-secret`), enforcing timestamp validation windows to mitigate replay attacks [g4f/gui/server/backend_api.py:146-165]().

Sources: [g4f/gui/server/backend_api.py:137-189]()

---

## Create Endpoint with Caching

The Backend API provides endpoints utilizing disk caching mechanisms for persistent retrieval [g4f/providers/cache.py:1](). Cache keys are generated via hashing functions and stored using `FileStorage` [g4f/gui/server/backend_api.py:99]().

Sources: [g4f/gui/server/backend_api.py:99](), [g4f/providers/cache.py:1]()

---

# Page: Authentication & Security

# Authentication & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/gui/server/crypto.py](g4f/gui/server/crypto.py)
- [g4f/tools/auth.py](g4f/tools/auth.py)

</details>



This page documents the authentication and security mechanisms for the g4f HTTP API server and underlying utilities. It covers API key management, provider authentication status resolution, token encryption, and cryptographic helpers.

**Scope**: This page focuses on API key management, request authorization, and cryptographic token encryption handled by `AuthManager` [g4f/tools/auth.py:31-184]() and the GUI server crypto utilities [g4f/gui/server/crypto.py:1-92](). For provider-specific authentication, see [Authentication & Session Management]().

---

## Overview

The g4f security and authentication subsystem provides:
- **API Key Resolution and Loading**: Handled by `AuthManager` [g4f/tools/auth.py:31-184](), checking environment variables, request payloads, class attributes, and cache states.
- **Asymmetric Encryption**: RSA key generation, loading, encryption, and decryption via `cryptography` primitives in `g4f/gui/server/crypto.py` [g4f/gui/server/crypto.py:1-92]().
- **Source-aware Authentication Status**: Evaluating whether a provider is usable without interactive login via `ProviderAuthStatus` [g4f/tools/auth.py:12-29]().

---

## Authentication Architecture

### Request Authentication & Key Resolution Flow

The following diagram illustrates how incoming requests and configuration parameters are processed by `AuthManager` to determine provider authentication status and resolve API keys.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["User Request or Environment Config"]
        ApiKeyInput["API Key Input (String or Dict)"]
    end

    subgraph "Code Entity Space: g4f/tools/auth.py"
        AuthMgr["AuthManager"]
        ResolveKey["AuthManager.resolve_api_key()"]
        LoadKey["AuthManager.load_api_key()"]
        CheckProviderKey["AuthManager.is_provider_api_key()"]
        AuthStatus["AuthManager.get_auth_status()"]
        IsAuthed["AuthManager.is_authed()"]
    end

    UserRequest --> AuthMgr
    ApiKeyInput --> ResolveKey
    
    AuthMgr --> ResolveKey
    ResolveKey --> CheckProviderKey
    ResolveKey --> LoadKey
    
    LoadKey --> EnvCheck["Environment Variable Check<br/>os.environ.get"]
    
    ResolveKey --> AuthStatus
    AuthStatus --> CacheCheck["Cache & Cookie Check"]
    CacheCheck --> IsAuthed
```

**Sources**: [g4f/tools/auth.py:31-184]()

---

## API Key Management & Resolution

API key management is centralized in the `AuthManager` class (`g4f/tools/auth.py`) [g4f/tools/auth.py:31](). It handles loading environment variables, validating keys against provider types, and checking token persistence.

### Key Classes and Methods

- **`ProviderAuthStatus`**: A frozen dataclass describing whether a provider can be reached, its source (`request`, `env`, `provider`, `cache`, `cookie`, `free`, or `unknown`), and the resolved `api_key` [g4f/tools/auth.py:12-29]().
- **`AuthManager.load_api_key(provider)`**: Loads a provider-specific API key from environment variables (e.g., `OPENAI_API_KEY`) using alias mappings [g4f/tools/auth.py:41-56]().
- **`AuthManager.is_provider_api_key(provider, api_key)`**: Verifies if a given key belongs to the provider rather than g4f itself (ignoring keys starting with `g4f_` or `gfs_`) [g4f/tools/auth.py:59-70]().
- **`AuthManager.resolve_api_key(provider, api_key)`**: Resolves the best API key from request dicts/strings, environment variables, or class attributes [g4f/tools/auth.py:81-110]().
- **`AuthManager.get_auth_status(provider, api_key)`**: Detects whether a provider is usable without an interactive login, checking cache files, in-memory tokens, and loaded cookies [g4f/tools/auth.py:112-176]().

**Sources**: [g4f/tools/auth.py:12-184]()

---

## Encrypted API Keys & Crypto System

The GUI server implements RSA encryption utilities in `g4f/gui/server/crypto.py` [g4f/gui/server/crypto.py:1-92]() for securing session data and tokens.

### Cryptographic System Architecture

```mermaid
graph LR
    subgraph "Natural Language Space"
        PlaintextData["Plaintext Session Data / Token"]
        PublicKeyDist["Public Key Distribution"]
    end

    subgraph "Code Entity Space: g4f/gui/server/crypto.py"
        CreateKeys["create_or_read_keys()"]
        GetSession["get_session_key()"]
        EncryptData["encrypt_data()"]
        DecryptData["decrypt_data()"]
    end

    CreateKeys --> PrivateKey["RSAPrivateKey"]
    CreateKeys --> PublicKey["RSAPublicKey"]
    GetSession --> SessionKey["RSAPrivateKey (In-Memory)"]

    PlaintextData --> EncryptData
    PublicKey --> EncryptData
    EncryptData --> EncryptedToken["Base64 Encrypted String"]

    EncryptedToken --> DecryptData
    PrivateKey --> DecryptData
    SessionKey --> DecryptData
```

**Sources**: [g4f/gui/server/crypto.py:12-92]()

### Key Functions in `g4f/gui/server/crypto.py`

- **`get_session_key()`**: Manages a singleton in-memory RSA private key generated via `rsa.generate_private_key` with public exponent `65537` and key size `4096` [g4f/gui/server/crypto.py:15-20]().
- **`create_or_read_keys()`**: Reads persistent `private_key.pem` and `public_key.pem` files from the cookies directory, or generates new ones (defaulting to 1024 bits or `G4F_RSA_KEY_SIZE`) [g4f/gui/server/crypto.py:23-80](). Serializes them using PKCS8 / SubjectPublicKeyInfo formats [g4f/gui/server/crypto.py:52-63]().
- **`encrypt_data(public_key, decrypted_data)`**: Encrypts string data using PKCS1v15 padding and returns a base64-encoded string [g4f/gui/server/crypto.py:90-92]().
- **`decrypt_data(private_key_obj, encrypted_data)`**: Decrypts base64-encoded ciphertexts using PKCS1v15 padding [g4f/gui/server/crypto.py:83-87]().

**Sources**: [g4f/gui/server/crypto.py:1-92]()

---

## Security Features & Best Practices

- **File Permissions**: When saving generated RSA private keys to disk, permissions are restricted (`0o600`) on non-Windows platforms [g4f/gui/server/crypto.py:70-74]().
- **API Key Separation**: g4f internal keys (`g4f_`, `gfs_`) are strictly separated from third-party provider API keys during resolution to prevent credential cross-contamination [g4f/tools/auth.py:69]().

**Sources**: [g4f/gui/server/crypto.py:70-74](), [g4f/tools/auth.py:69]()

---

# Page: Domain Routing & CDP Relay

# Domain Routing & CDP Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/sandbox-menu/g4f-sandbox-langfuse.desktop](docker/sandbox-menu/g4f-sandbox-langfuse.desktop)
- [etc/unittest/__main__.py](etc/unittest/__main__.py)
- [etc/unittest/test_domain_router.py](etc/unittest/test_domain_router.py)
- [etc/unittest/test_langfuse_tracing.py](etc/unittest/test_langfuse_tracing.py)
- [example.env](example.env)
- [g4f/api/cdp_relay.py](g4f/api/cdp_relay.py)
- [g4f/api/domain_router.py](g4f/api/domain_router.py)
- [g4f/api/local_gateway_proxy.py](g4f/api/local_gateway_proxy.py)
- [g4f/mcp/browser_dom.py](g4f/mcp/browser_dom.py)

</details>



## Purpose and Scope

This page documents the subsystem responsible for host-based domain routing, local gateway reverse-proxying, and the Chrome DevTools Protocol (CDP) browser-extension relay exposed by the g4f API server. These components allow the API server to map sandbox application hostnames (e.g., `<app>.g4f.local`), proxy local OpenAI-compatible gateways without CORS issues, and expose browser extension instances as standard CDP automation endpoints.

Sources: [g4f/api/domain_router.py:1-32](), [g4f/api/local_gateway_proxy.py:1-12](), [g4f/api/cdp_relay.py:1-20]()

---

## 1. Host-Based Domain Routing

The host-based routing subsystem maps incoming requests carrying hostnames like `omniroute.g4f.local`, `20128.g4f.local`, or `desktop.g4f.local` to their corresponding internal backends or path-prefix handlers [g4f/api/domain_router.py:1-32](). 

### Key Functions and Classes

- `DomainRouterMiddleware`: An ASGI middleware class that intercepts requests, evaluates the `Host` header against registered domain routes, and dispatches them by rewriting scope paths or routing through gateway proxies [g4f/api/domain_router.py:43-47]().
- `DomainRoute`: A frozen dataclass defining a hostname-addressable sandbox application, including its name, port, path prefix, target prefix, and root URL builder [g4f/api/domain_router.py:114-129]().
- `routes()`: Returns a dictionary registry mapping routing names (e.g., `omniroute`, `ollama`, `remote-desktop`, `desktop`, `litellm`) to their respective `DomainRoute` definitions [g4f/api/domain_router.py:131-190]().
- `domain_suffix()`: Reads `G4F_DOMAIN_SUFFIX` from the environment, defaulting to `g4f.local` [g4f/api/domain_router.py:57-63]().
- `domain_router_enabled()`: Checks `G4F_DOMAIN_ROUTER` to determine whether domain routing is active [g4f/api/domain_router.py:65-72]().

```mermaid
graph TD
    Client["Client Request Host: omniroute.g4f.local"] -->|ASGI Scope| Middleware["DomainRouterMiddleware.__call__"]
    Middleware -->|Match Hostname| RouteLookup["routes() Registry Lookup"]
    RouteLookup -->|Has Prefix| Rewrite["Rewrite Scope Path"]
    RouteLookup -->|No Prefix| Gateway["LocalGatewayProxy.forward()"]
    Rewrite --> InnerApp["FastAPI App / Inner ASGI App"]
    Gateway --> Upstream["Local Service on Port 20128"]

    subCodeSpace["Code Entity Space"]
    Middleware -.->|Class| ClassDRM["g4f.api.domain_router.DomainRouterMiddleware"]
    RouteLookup -.->|Function| FnRoutes["g4f.api.domain_router.routes()"]
    Gateway -.->|Class| ClassLGP["g4f.api.local_gateway_proxy.LocalGatewayProxy"]
end
```
*Figure 1: Request flow through the domain routing middleware.*

Sources: [g4f/api/domain_router.py:34-190](), [example.env:26-37]()

---

## 2. Local Gateway Proxy

The local gateway proxy enables the g4f API server to forward requests directed at local AI tools (such as OmniRoute, Ollama, or LM Studio) running on localhost ports [g4f/api/local_gateway_proxy.py:1-12](). This resolves CORS and mixed-content issues by presenting them on the same origin and port as g4f [g4f/api/local_gateway_proxy.py:1-12]().

### Implementation Details

- `LocalGatewayProxy`: Handles HTTP and WebSocket proxying for `/<prefix>/*` routes [g4f/api/local_gateway_proxy.py:111-134]().
- `env_root_url()`: Constructs gateway root URLs from environment variables (e.g., `OMNIROUTE_BASE_URL`, `OMNIROUTE_HOST`, `OMNIROUTE_PORT`), stripping trailing `/v1` paths when required [g4f/api/local_gateway_proxy.py:83-110]().
- `websocket_url()`: Converts an HTTP root URL and path into its corresponding WebSocket (`ws` or `wss`) URL format [g4f/api/local_gateway_proxy.py:74-81]().
- Header Filtering: Strips connection-specific and proxy-related headers (`_DROP_REQUEST_HEADERS`, `_DROP_RESPONSE_HEADERS`, `_DROP_WEBSOCKET_HEADERS`) to prevent conflicts during upstream forwarding [g4f/api/local_gateway_proxy.py:33-71]().

```mermaid
graph TD
    Incoming["Incoming HTTP/WS Request to /omniroute/*"] --> Proxy["LocalGatewayProxy.forward()"]
    Proxy --> CheckSize["Check Request Body Size < 64MB"]
    CheckSize --> FilterHeaders["Strip _DROP_REQUEST_HEADERS"]
    FilterHeaders --> Aiohttp["aiohttp.ClientSession.request()"]
    Aiohttp --> UpstreamTarget["Local Upstream Gateway http://localhost:20128"]
    UpstreamTarget --> StreamBack["Stream Response / Tunnel WebSocket"]

    subCodeSpace["Code Entity Space"]
    Proxy -.->|Class| ClassProxy["g4f.api.local_gateway_proxy.LocalGatewayProxy"]
    FilterHeaders -.->|Constant| ConstHeaders["g4f.api.local_gateway_proxy._DROP_REQUEST_HEADERS"]
    Aiohttp -.->|Function| FnForward["g4f.api.local_gateway_proxy.LocalGatewayProxy.forward()"]
end
```
*Figure 2: Data flow and header sanitation in `LocalGatewayProxy`.*

Sources: [g4f/api/local_gateway_proxy.py:1-382]()

---

## 3. CDP Relay and Browser Extension

The CDP relay permits the g4f API server to use browser instances provided by the g4f browser extension (`projects/browser-extension`) [g4f/api/cdp_relay.py:1-20](). 

### Wire Protocol and Operation

The browser extension establishes an outbound WebSocket connection to the relay [g4f/api/cdp_relay.py:1-20](). The relay exposes standard CDP HTTP surfaces (`/json`, `/json/new`, `/json/close`) alongside per-target WebSocket pass-through routes so that g4f's internal `CDPSession` (`g4f/requests/cdp.py`) can interface with extension-managed tabs without modifications [g4f/api/cdp_relay.py:1-20]().

- JSON Message Formats between Relay and Extension Agent:
  - Execution command: `{"type": "cdp", "id": ..., "tabId": ..., "method": ..., "params": ...}` [g4f/api/cdp_relay.py:11-12]()
  - Command result: `{"type": "cdp", "id": ..., "result": ..., "error": ...}` [g4f/api/cdp_relay.py:13]()
  - Tab management: `{"type": "new_tab", "url": ...}`, `{"type": "close_tab", "tabId": ...}`, `{"type": "tabs"}` [g4f/api/cdp_relay.py:14-16]()

Enabling this mode requires setting `G4F_BROWSER_MODE=extension` or configuring it via the extension options page [g4f/api/cdp_relay.py:18-19]().

Sources: [g4f/api/cdp_relay.py:1-44]()

---

# Page: Web GUI

# Web GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/gui/__init__.py](g4f/gui/__init__.py)
- [g4f/gui/gui_parser.py](g4f/gui/gui_parser.py)
- [g4f/gui/run.py](g4f/gui/run.py)

</details>



## Purpose and Scope

The Web GUI provides a browser-based graphical user interface for interacting with AI models and providers through a Flask-based web application [g4f/gui/__init__.py:4-6](). By default, it serves at `http://localhost:8080/` and integrates the core request processing pipeline with a rich frontend application [g4f/gui/__init__.py:13-48](). 

This page serves as a high-level overview of the Web GUI architecture, execution entry points, and component layout. For detailed information on specific subsystems, refer to the child pages:
- **[Chat Interface](#6.1)**: User interface implementation, message streaming, conversation history, and client-side customization.
- **[File Management & Buckets](#6.2)**: Document upload workflows, bucket storage directories, and automated text extraction.
- **[Media Display & Download](#6.3)**: Image, video, and audio serving, thumbnail generation, media caching, and local URL management.
- **[Website Rendering & Caching](#6.4)**: Static asset serving, remote content fetching, template rendering, and version-based caching.

**Sources:** [g4f/gui/__init__.py:4-48](), [g4f/gui/run.py:10-23]()

## System Architecture

The Web GUI is split into two primary server-side layers managed by the application factory in `g4f/gui/__init__.py` [g4f/gui/__init__.py:13-38](): the **Website** server [g4f/gui/server/website.py]() which handles static assets and HTML templates, and the **Backend API** [g4f/gui/server/backend_api.py]() which handles chat completions, model lists, and streaming Server-Sent Events (SSE).

```mermaid
graph TB
    subgraph "Client"
        Browser["Browser Client"]
    end
    
    subgraph "Flask Application"
        AppFactory["get_gui_app()<br/>g4f/gui/__init__.py"]
        WebsiteRoutes["Website Class<br/>g4f/gui/server/website.py"]
        BackendRoutes["Backend_Api Class<br/>g4f/gui/server/backend_api.py"]
    end
    
    subgraph "Core G4F Services"
        CoreApi["Api Class<br/>g4f/gui/server/api.py"]
        ModelService["get_model_and_provider()<br/>g4f/client/service.py"]
        Tools["iter_run_tools()<br/>g4f/tools/run_tools.py"]
    end
    
    Browser -->|"GET /chat/ , /dist/"| WebsiteRoutes
    Browser -->|"POST /backend-api/v2/conversation"| BackendRoutes
    
    WebsiteRoutes -->|"serves static files"| AppFactory
    BackendRoutes -->|"_create_response_stream()"| CoreApi
    
    CoreApi -->|"resolve provider"| ModelService
    CoreApi -->|"execute tools & stream"| Tools
```

**Sources:** [g4f/gui/__init__.py:13-38](), [g4f/gui/server/backend_api.py:108-118]()

## Execution and Configuration

The GUI can be invoked programmatically or via command-line arguments using the CLI parser defined in `g4f/gui/gui_parser.py` [g4f/gui/gui_parser.py:7-35](). The entry point `run_gui_args` processes host, port, debug flags, ignored providers, and browser cookie paths before launching the server [g4f/gui/run.py:10-23]().

| Argument | Type | Default | Description |
|---|---|---|---|
| `--host` | `str` | `"0.0.0.0"` | Hostname for the Flask server [g4f/gui/gui_parser.py:9]() |
| `--port`, `-p` | `int` | `8080` | Port number to bind the server [g4f/gui/gui_parser.py:10]() |
| `--debug`, `-d` | `flag` | `False` | Enable debug mode and verbose logging [g4f/gui/gui_parser.py:11-13]() |
| `--ignore-cookie-files` | `flag` | `False` | Skip reading `.har` and browser cookie files [g4f/gui/gui_parser.py:15-18]() |
| `--cookie-browsers` | `list` | `[]` | Browsers to extract authentication cookies from [g4f/gui/gui_parser.py:29-34]() |

**Sources:** [g4f/gui/gui_parser.py:7-35](), [g4f/gui/run.py:10-23]()

---

## Sub-Topics Overview

### 6.1 Chat Interface
The chat interface provides the primary UI for interacting with conversational models. It handles message input, markdown rendering, code highlighting, reasoning block toggles (`<think>` extraction), and real-time Server-Sent Events (SSE) rendering. For details, see [Chat Interface](#6.1).

### 6.2 File Management & Buckets
The bucket system allows users to upload documents, images, and other reference files to isolated session directories (`buckets/{bucket_id}/`). Uploaded assets are processed, converted using tools like MarkItDown where appropriate, and injected into the conversation context. For details, see [File Management & Buckets](#6.2).

### 6.3 Media Display & Download
Generated images, audio files, and videos are saved locally via media utility handlers (`get_media_dir()`) and served back to the UI through dedicated routes. This module manages thumbnail caching, format validation, and on-demand media downloads. For details, see [Media Display & Download](#6.3).

### 6.4 Website Rendering & Caching
The website module manages the lifecycle of frontend assets, serving HTML templates, compiled JavaScript bundles (`/dist/`), and usage statistics pages. It implements multi-tier caching strategies and version-based directory validation to ensure stale assets are updated. For details, see [Website Rendering & Caching](#6.4).

**Sources:** [g4f/gui/__init__.py:13-38](), [g4f/gui/server/website.py:20-145](), [g4f/gui/server/backend_api.py:49-120]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/cookies.py](g4f/cookies.py)
- [g4f/gui/server/providers.html](g4f/gui/server/providers.html)
- [g4f/gui/server/website.py](g4f/gui/server/website.py)
- [g4f/requests/cdp.py](g4f/requests/cdp.py)

</details>



The Chat Interface is the primary web-based graphical user interface for interacting with the g4f system. It provides a browser-accessible chat application where users can send messages, upload files, select models and providers, and receive streaming responses. The interface is powered by a Flask-based backend API that communicates with the frontend JavaScript client using Server-Sent Events (SSE) for real-time streaming responses.

For information about the HTTP API endpoints used for programmatic access, see [HTTP API Server (5.1)](). For file management and bucket operations, see [File Management & Buckets (6.2)](). For media serving and thumbnails, see [Media Display & Download (6.3)]().

## System Architecture

The chat interface consists of three primary layers: a browser-based frontend with JavaScript client, a Flask backend API, and the core g4f orchestration layer.

### Architecture Overview
```mermaid
graph TB
    subgraph "Browser Layer"
        WebUI["Web UI (home.html/chat)"]
        JSClient["JavaScript Client (GPT4Free.js)"]
        JsApi["JsApi (g4f/gui/server/js_api.py)"]
    end
    
    subgraph "Backend API Layer (Flask)"
        BackendAPI["Backend_Api (g4f/gui/server/backend_api.py)"]
        HandleConv["handle_conversation()"]
        CreateStream["_create_response_stream()"]
        HandleProvider["handle_provider()"]
    end
    
    subgraph "Base API Layer"
        Api["Api (g4f/gui/server/api.py)"]
        PrepareKwargs["_prepare_conversation_kwargs()"]
        GetModels["get_all_models()"]
        GetProviders["get_providers()"]
    end
    
    subgraph "Core Orchestration"
        IterRunTools["iter_run_tools()"]
        GetModelProvider["get_model_and_provider()"]
        ProviderHandler["Provider.create_completion()"]
    end
    
    subgraph "Response Types"
        SSE["Server-Sent Events (text/event-stream)"]
        JSONEvents["JSON Event Stream ({type, content, ...})"]
    end
    
    WebUI --> JSClient
    JSClient -->|"POST /backend-api/v2/conversation"| BackendAPI
    JSClient -->|"GET /backend-api/v2/models"| BackendAPI
    
    JsApi -- "Inherits" --> Api
    JsApi -- "Uses" --> Webview["webview.windows"]
    
    BackendAPI --> HandleConv
    HandleConv --> CreateStream
    CreateStream --> PrepareKwargs
    CreateStream --> IterRunTools
    
    BackendAPI -. inherits .-> Api
    Api --> GetModels
    Api --> GetProviders
    
    IterRunTools --> GetModelProvider
    GetModelProvider --> ProviderHandler
    
    HandleConv --> SSE
    CreateStream --> JSONEvents
    JSONEvents --> SSE
```

**Sources:** [g4f/gui/server/api.py:35-127](), [g4f/gui/server/js_api.py:22-22](), [g4f/gui/server/api.py:165-165](), [g4f/gui/__init__.py:27-34]()

## Website Rendering and Caching

The `Website` class [g4f/gui/server/website.py:145-156]() handles the routing and serving of static files for the chat UI. It implements a caching mechanism that fetches assets from remote repositories (like GitHub) if they are not present locally.

| Route | Function | Purpose |
|-------|----------|---------|
| `/` | `_index` | Serves the home page [g4f/gui/server/website.py:149]() |
| `/chat/` | `_chat` | Serves the main chat application [g4f/gui/server/website.py:150]() |
| `/private/` | `_private` | Serves private content [g4f/gui/server/website.py:153]() |

The `render` function [g4f/gui/server/website.py:33-142]() manages asset delivery. If `DIST_DIR` exists and debug mode is off, it serves files locally [g4f/gui/server/website.py:38-65](). Otherwise, it attempts to download the required version from remote download URLs [g4f/gui/server/website.py:91-103]() and caches it in the `.gui_cache` directory within the cookies path [g4f/gui/server/website.py:70-79](). It also performs string replacement for versioning using `{{ v }}` [g4f/gui/server/website.py:135]().

**Sources:** [g4f/gui/server/website.py:14-19](), [g4f/gui/server/website.py:33-142](), [g4f/gui/server/website.py:145-156]()

## Request Processing Flow

When a user sends a message through the chat interface, the request flows through multiple processing stages before streaming back to the client.

### Request Data Flow Diagram
```mermaid
sequenceDiagram
    participant User as User Browser
    participant JSClient as JavaScript Client
    participant Backend as Backend_Api (backend_api.py)
    participant PrepKwargs as _prepare_conversation_kwargs (api.py)
    participant CreateStream as _create_response_stream (api.py)
    participant IterTools as iter_run_tools
    participant Provider as Provider Handler
    
    User->>JSClient: Enter message + files
    JSClient->>Backend: POST /backend-api/v2/conversation<br/>{messages, model, provider, files}
    
    Backend->>Backend: handle_conversation()
    Backend->>Backend: Parse JSON data from request
    Backend->>PrepKwargs: Prepare kwargs from json_data
    PrepKwargs->>PrepKwargs: Extract model, provider, messages
    PrepKwargs->>PrepKwargs: Handle action="continue"
    PrepKwargs-->>Backend: {model, provider, messages, kwargs}
    
    Backend->>CreateStream: _create_response_stream(kwargs, provider)
    CreateStream->>IterTools: iter_run_tools(provider, **kwargs)
    IterTools->>Provider: create_completion / create_async_generator
    
    loop Streaming Response
        Provider-->>IterTools: yield chunk
        IterTools-->>CreateStream: yield chunk (str, MediaResponse, Reasoning, etc)
        CreateStream->>CreateStream: Format event as JSON
        CreateStream-->>Backend: yield formatted event
        Backend-->>JSClient: SSE: data: {type, content, ...}
        JSClient-->>User: Update UI with chunk
    end
    
    CreateStream->>CreateStream: Cleanup tempfiles
```

**Sources:** [g4f/gui/server/api.py:152-163](), [g4f/gui/server/api.py:165-313](), [g4f/gui/server/api.py:321-336]()

## Backend API Endpoints

The Flask-based `Backend_Api` provides several REST API endpoints that the chat interface uses. These endpoints are typically prefixed with `/backend-api/v2/`.

### Core Chat Endpoint

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/backend-api/v2/conversation` | POST | Process chat messages and stream responses | `messages`, `model`, `provider`, `files`, `action` |

The `Api` class provides the core logic for preparing these requests via `_prepare_conversation_kwargs()` [g4f/gui/server/api.py:152-163](), which handles the mapping of JSON data to internal provider arguments, including image processing via `process_image` [g4f/gui/server/api.py:159]().

### Security and Encryption
In demo mode, the backend can enforce secret validation using asymmetric encryption. The `/backend-api/v2/public-key` endpoint provides the public key for client-side encryption of session secrets.

**Sources:** [g4f/gui/server/api.py:152-163]()

### Model and Provider Endpoints

The interface dynamically populates model and provider selectors using metadata extracted from the `Provider` registry.

| Endpoint | Method | Purpose | Return Type |
|----------|--------|---------|-------------|
| `/backend-api/v2/models` | GET | Get all available models | `{provider_name: [model_list]}` |
| `/backend-api/v2/models/<provider>` | GET | Get models for specific provider | `[{id, label, vision, audio, video, image, ...}]` |
| `/backend-api/v2/providers` | GET | Get all working providers | `[{name, label, auth, active_by_default, ...}]` |

The `get_provider_models` function uses `ProviderModelMixin` and `get_grouped_models` to categorize and return capabilities like vision, audio, or video support for each model [g4f/gui/server/api.py:39-77]().

**Sources:** [g4f/gui/server/api.py:39-77](), [g4f/gui/server/api.py:80-104](), [g4f/gui/server/api.py:106-126]()

## Response Streaming Protocol

The chat interface uses Server-Sent Events (SSE) to stream responses. The `_create_response_stream` function [g4f/gui/server/api.py:165-313]() iterates over chunks from `iter_run_tools` [g4f/gui/server/api.py:202]() and converts them into a standardized JSON format.

### Response Type Mapping

The system uses specific classes from `g4f/providers/response.py` to identify chunk types via the `is_content` helper [g4f/providers/response.py:10-15]():

| Provider Chunk Class | Event Type | Purpose |
|----------------------|------------|---------|
| `str` | `content` | Plain text generation |
| `Reasoning` | `reasoning` | Thinking process/tokens [g4f/gui/server/api.py:230-234]() |
| `MediaResponse` | `content` | Images/Videos with URLs and Alt text [g4f/gui/server/api.py:239-242]() |
| `AudioResponse` | `content` | Base64 or URL audio data [g4f/gui/server/api.py:243-247]() |
| `ToolCalls` | `tool_calls` | Function calling metadata [g4f/gui/server/api.py:248-251]() |
| `FinishReason` | `finish` | Stop reason (`stop`, `length`) [g4f/gui/server/api.py:255-259]() |
| `Usage` | `usage` | Token counts [g4f/gui/server/api.py:260-264]() |

**Sources:** [g4f/gui/server/api.py:165-313](), [g4f/providers/response.py:10-15](), [g4f/providers/response.py:122-221]()

## Desktop Interface (`JsApi`)

For desktop-wrapped versions of the UI (using `pywebview`), the `JsApi` class extends the standard `Api` to provide native integration features [g4f/gui/server/js_api.py:22-23](). It leverages `webview.windows` to communicate with the frontend [g4f/gui/server/js_api.py:27]().

* **Camera Integration**: `take_picture()` uses the `plyer.camera` module to capture images directly into the chat, saving them to `platformdirs.user_pictures_dir` [g4f/gui/server/js_api.py:56-58]().
* **File Chooser**: `choose_image()` uses `plyer.filechooser` to open native system dialogs for image selection [g4f/gui/server/js_api.py:53-54]().
* **JS Execution**: The `get_conversation` method uses `window.evaluate_js` to call `add_message_chunk` directly in the browser context from Python as it iterates through the stream [g4f/gui/server/js_api.py:35-46]().
* **Selection State**: `set_selected` updates the UI to highlight selected inputs like "image" or "camera" using CSS selectors [g4f/gui/server/js_api.py:75-84]().

**Sources:** [g4f/gui/server/js_api.py:22-49](), [g4f/gui/server/js_api.py:50-84](), [g4f/gui/server/js_api.py:13-18]()

## Configuration and Startup

The GUI can be customized via command-line arguments parsed by `gui_parser` [g4f/gui/gui_parser.py:7-35]().

```python
# Startup logic in g4f/gui/run.py
def run_gui_args(args):
    if args.debug:
        g4f.debug.logging = True
    if not args.ignore_cookie_files:
        read_cookie_files()
    # ...
    run_gui(host, port, debug)
```

Key CLI flags include:
* `--host` / `--port`: Network configuration [g4f/gui/gui_parser.py:9-10]().
* `--ignore-cookie-files`: Disables reading `.har` and cookie files for provider auth [g4f/gui/gui_parser.py:15-18]().
* `--ignored-providers`: Disables specific providers in the UI [g4f/gui/gui_parser.py:19-27]().
* `--cookie-browsers`: Specifies which local browsers to extract cookies from (e.g., `chrome`, `firefox`) [g4f/gui/gui_parser.py:29-34]().

The application is initialized via `get_gui_app` [g4f/gui/__init__.py:13-38](), which registers routes from both `Website` [g4f/gui/__init__.py:23-29]() and `Backend_Api` [g4f/gui/__init__.py:31-37]().

**Sources:** [g4f/gui/gui_parser.py:7-35](), [g4f/gui/run.py:10-24](), [g4f/gui/__init__.py:13-48]()

---

# Page: File Management & Buckets

# File Management & Buckets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/Provider/template/OpenaiTemplate.py](g4f/Provider/template/OpenaiTemplate.py)
- [g4f/api/__init__.py](g4f/api/__init__.py)
- [g4f/gui/server/api.py](g4f/gui/server/api.py)
- [g4f/gui/server/backend_api.py](g4f/gui/server/backend_api.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/base_provider.py](g4f/providers/base_provider.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



## Purpose and Scope

This document describes the **bucket system** for file management in g4f, which enables injecting document content into conversation context. A bucket is a directory that stores uploaded files, processed content, and cached text extractions. The system supports diverse file formats (PDF, DOCX, EPUB, ZIP, HTML, etc.) and automatically converts them to text for inclusion in chat messages.

For information about media file handling (images, audio, video), see [Media Display & Download](6.3) and [Media Type System](10.1). For web search integration, see [Web Search Integration](11.2).

Sources: [g4f/tools/files.py:1-16](), [g4f/gui/server/backend_api.py:67-72]()

---

## System Architecture

The bucket system consists of three primary layers: storage management, file processing, and context injection.

### High-Level Data Flow

```mermaid
flowchart TB
    subgraph InputSources ["Natural Language Input Space"]
        FileUpload["FileUpload<br/>(Web GUI/CLI)"]
        URLList["URLList<br/>(downloads.json)"]
    end
    
    subgraph BucketDirectory ["Code Entity Storage Layer"]
        BucketDir["get_bucket_dir<br/>/files/{bucket_id}/"]
        FilesList["FILE_LIST<br/>files.txt manifest"]
        DownloadsJSON["DOWNLOADS_FILE<br/>downloads.json queue"]
        RawFiles["RawFiles<br/>(PDF, DOCX, etc.)"]
        PlainCache["PLAIN_CACHE<br/>plain.cache text"]
        SpacyCache["spacy_refine_chunks<br/>refined chunks"]
    end
    
    subgraph ProcessingPipeline ["Code Execution Pipeline"]
        StreamReadFiles["stream_read_files"]
        SpacyRefine["spacy_refine_chunks"]
    end
    
    subgraph ContextInjection ["Context Integration Space"]
        BucketTool["BucketTool<br/>iter_run_tools"]
        MessageMerge["MessageContent<br/>Replacement"]
        ChatCompletion["ChatCompletion<br/>create_async_generator"]
    end
    
    FileUpload --> RawFiles
    URLList --> DownloadsJSON
    
    DownloadsJSON --> DownloadsQueueHandler["download_urls"]
    DownloadsQueueHandler --> RawFiles
    DownloadsQueueHandler --> FilesList
    
    RawFiles --> StreamReadFiles
    FilesList --> StreamReadFiles
    StreamReadFiles --> PlainCache
    PlainCache --> SpacyRefine
    SpacyRefine --> SpacyCache
    
    SpacyCache --> BucketTool
    PlainCache --> BucketTool
    BucketTool --> MessageMerge
    MessageMerge --> ChatCompletion
```

Sources: [g4f/tools/files.py:113-219](), [g4f/gui/server/backend_api.py:67-73]()

---

## Bucket Directory Structure

Each bucket is identified by a unique `bucket_id` (sanitized via `secure_filename()`) and stored in a dedicated directory. The `get_bucket_dir(bucket_id)` function constructs the path [g4f/files.py:1]().

### Directory Organization

```mermaid
graph TB
    subgraph RootStorage ["Storage Entity Space"]
        FilesRoot["get_bucket_dir"]
    end
    
    subgraph IndividualBucket ["Bucket Directory Entity"]
        BucketID["BucketDirectory_Path"]
        
        subgraph MetadataState ["Metadata Tracking"]
        FilesTxt["FILE_LIST<br/>files.txt"]
        DownloadsJson["DOWNLOADS_FILE<br/>downloads.json"]
        end
        
        subgraph CacheFiles ["Cached Text State"]
        PlainCache["PLAIN_CACHE<br/>plain.cache"]
        end
        
        subgraph RawContent ["Raw Files"]
        Documents["DocumentFiles<br/>.pdf, .docx, .epub"]
        MediaSubdir["media<br/>generated_media"]
        ZipFiles["ArchiveFiles<br/>.zip"]
        end
    end
    
    FilesRoot --> BucketID
    BucketID --> FilesTxt
    BucketID --> DownloadsJson
    BucketID --> PlainCache
    BucketID --> Documents
    BucketID --> MediaSubdir
    BucketID --> ZipFiles
```

**File Paths & Constants:**
- **Bucket root:** `get_bucket_dir(bucket_id)` [g4f/tools/files.py:88-88]()
- **File manifest:** `FILE_LIST = "files.txt"` [g4f/tools/files.py:116-116]()
- **Download queue:** `DOWNLOADS_FILE = "downloads.json"` [g4f/tools/files.py:115-115]()
- **Text cache:** `PLAIN_CACHE = "plain.cache"` [g4f/tools/files.py:114-114]()

Sources: [g4f/tools/files.py:113-116](), [g4f/image/copy_images.py:23-31]()

---

## Supported File Formats

The system supports a wide range of document and text formats through various parsing libraries. The `supports_filename` function determines if a file can be processed [g4f/tools/files.py:119-158]().

### Format Support Matrix

| Category | Extensions | Required Library | Handler Logic |
|----------|-----------|------------------|----------------|
| **PDF Documents** | `.pdf` | `PyPDF2`, `pdfplumber`, `pdfminer` | `PyPDF2.PdfReader` or `pdfplumber.open` [g4f/tools/files.py:120-126](), [g4f/tools/files.py:221-234]() |
| **Word Documents** | `.docx` | `python-docx`, `docx2txt` | `Document(file_path)` or `docx2txt.process` [g4f/tools/files.py:130-137]() |
| **OpenDocument** | `.odt` | `odfpy` | `load(file_path)` [g4f/tools/files.py:138-139]() |
| **E-books** | `.epub` | `ebooklib` | `epub.read_epub` [g4f/tools/files.py:140-141]() |
| **Spreadsheets** | `.xlsx` | `pandas` | `pd.read_excel` [g4f/tools/files.py:142-143]() |
| **HTML** | `.html` | `beautifulsoup4` | `scrape_text(html)` [g4f/tools/files.py:144-149]() |
| **Archives** | `.zip` | `zipfile` | `zipfile.ZipFile.extractall` [g4f/tools/files.py:150-151](), [g4f/tools/files.py:199-220]() |
| **Plain Text** | `.txt`, `.md`, `.py`, etc. | Built-in | `PLAIN_FILE_EXTENSIONS` [g4f/tools/files.py:96-113]() |

**Plain Text Extensions (`PLAIN_FILE_EXTENSIONS`):** `txt`, `xml`, `json`, `js`, `har`, `sh`, `py`, `php`, `css`, `yaml`, `sql`, `log`, `csv`, `twig`, `md`, `arc` [g4f/tools/files.py:96-113]().

Sources: [g4f/tools/files.py:96-158](), [g4f/tools/files.py:199-234]()

---

## File Processing Pipeline

The processing pipeline reads files, extracts text, caches results, and optionally refines content using NLP.

### Processing Sequence Diagram

```mermaid
sequenceDiagram
    participant User as "User"
    participant GUI as "Backend_Api"
    participant FileList as "FILE_LIST<br/>files.txt"
    participant StreamRead as "stream_read_files"
    participant FormatHandler as "supports_filename"
    participant PlainCache as "PLAIN_CACHE<br/>plain.cache"
    
    User->>GUI: "Upload files"
    GUI->>FileList: "Write filenames"
    
    User->>GUI: "Request context injection"
    GUI->>StreamRead: "stream_read_files(bucket_dir, filenames)"
    
    loop For each file
        StreamRead->>FormatHandler: "supports_filename(filename)"
        FormatHandler-->>StreamRead: "Extract text chunks"
    end
    
    StreamRead->>PlainCache: "Write processed text"
    PlainCache-->>GUI: "Yield text content"
```

Sources: [g4f/tools/files.py:119-158](), [g4f/tools/files.py:190-221]()

### Key Processing Functions

#### `stream_read_files(bucket_dir, filenames, delete_files)`
Streams text content from multiple files. It handles format-specific extraction and recursive processing for `.zip` archives [g4f/tools/files.py:190-221]().

#### `spacy_refine_chunks(source_iterator)`
Optionally refines extracted text using `spacy` to identify sentences and generate summaries, reducing context length [g4f/tools/files.py:161-180]().

#### `supports_filename(filename)`
Checks if the file extension is supported for text extraction, verifying the presence of required libraries like `PyPDF2` or `beautifulsoup4` [g4f/tools/files.py:119-158]().

Sources: [g4f/tools/files.py:119-221]()

---

## URL Download and MarkItDown System

Buckets can ingest content from remote URLs. The system uses `MarkItDown` to convert web pages and complex documents to clean markdown if the library is available [g4f/gui/server/backend_api.py:37-41]().

### MarkItDown Integration
`MarkItDown` is utilized within the backend to handle diverse file types, providing a structured `StreamInfo` object for processed content [g4f/gui/server/backend_api.py:37-41]().

Sources: [g4f/gui/server/backend_api.py:37-41]()

---

## Bucket Tool Integration

The `bucket_tool` is orchestrated via `iter_run_tools` to inject file content into conversation messages [g4f/gui/server/backend_api.py:67-73]().

### Message Injection Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant Messages as "MessagesList"
    participant ToolHandler as "iter_run_tools"
    participant Provider as "BaseProvider"
    
    User->>Messages: "Send bucket reference payload"
    Messages->>ToolHandler: "Dispatch tool execution"
    
    loop Process tools
        ToolHandler->>ToolHandler: "Read bucket text cache"
        ToolHandler->>ToolHandler: "Replace token payload with text"
    end
    
    ToolHandler-->>Provider: "Forward modified messages"
```

Sources: [g4f/gui/server/backend_api.py:67-73]()

---

## HTTP API Endpoints

The Web GUI exposes endpoints for bucket management via the `Backend_Api` class [g4f/gui/server/backend_api.py:114-124]().

| Endpoint | Method | Purpose | Implementation |
|----------|--------|---------|----------|
| `/backend-api/v2/public-key` | GET | Security for session keys | `get_public_key` [g4f/gui/server/backend_api.py:166-189]() |
| `/pa/providers` | GET | List remote provider registry | `pa_providers` [g4f/gui/server/backend_api.py:191-207]() |

### File Upload Implementation
The upload flow performs several steps:
1. Validates extensions using `is_allowed_extension()` [g4f/image/__init__.py:109-124]().
2. Sanitizes filenames via `secure_filename()` [g4f/image/copy_images.py:88-92]().
3. Stores files in the bucket's designated directories [g4f/tools/files.py:88-88]().

Sources: [g4f/gui/server/backend_api.py:166-207](), [g4f/image/__init__.py:109-124](), [g4f/image/copy_images.py:88-92]()

---

# Page: Media Display & Download

# Media Display & Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



This page documents the system for displaying and downloading media content (images, audio, video) generated by AI providers in the g4f web GUI and server APIs. It covers the media storage architecture, response type handling, URL generation, security validations, and the complete flow from provider generation to user consumption.

For information about uploading media as input to providers, see [File Management & Buckets (6.2)](). For details on web asset caching and static file serving, see [Website Rendering & Caching (6.4)]().

## Overview

The media display and download system manages the lifecycle of generated media files:

1.  **Generation**: Providers yield `ImageResponse`, `AudioResponse`, or `VideoResponse` objects containing media URLs or raw data [g4f/providers/response.py:17-17]().
2.  **Storage**: Media is downloaded and saved to local directories with secure, timestamped filenames via `save_response_media()` [g4f/image/copy_images.py:68-109]().
3.  **URL Generation**: Local file paths are converted to `/media/{filename}` URLs for browser access [g4f/image/copy_images.py:117-117]().
4.  **Routing**: The API and GUI server serve media files from the generated directory [g4f/image/copy_images.py:27-31]().
5.  **Display**: The web GUI renders media inline using Markdown formatting or specialized response renderers [g4f/providers/response.py:83-98]().

Sources: [g4f/image/copy_images.py:1-133](), [g4f/providers/response.py:1-310]()

## Media Storage Architecture

### Directory Structure

Media files are stored in dedicated directories with a fallback hierarchy. The system distinguishes between legacy image storage and modern media storage.

Title: Media Storage Hierarchy
```mermaid
graph TB
    subgraph "Storage_Locations"
        ImgDir["./generated_images<br/>(images_dir)"]
        MediaDir["./generated_media<br/>(media_dir)"]
    end
    
    subgraph "Access_Functions"
        GetMediaDir["get_media_dir()"]
        EnsureMediaDir["ensure_media_dir()"]
    end
    
    subgraph "File_Organization"
        Timestamp["Timestamp prefix<br/>{int(time.time())}_"]
        Tags["Tag prefix<br/>{tags}+"]
        Alt["Alt text slug<br/>{secure_filename(alt)}_"]
        Hash["Content hash<br/>{sha256[:16]}"]
        Ext["Extension<br/>.{extension}"]
    end
    
    GetMediaDir -->|"os.access(R_OK)"| ImgDir
    GetMediaDir -->|"fallback"| MediaDir
    EnsureMediaDir -->|"os.makedirs"| MediaDir
    
    MediaDir --> Filename["get_filename() Structure"]
    Filename --> Timestamp
    Filename --> Tags
    Filename --> Alt
    Filename --> Hash
    Filename --> Ext
    
    MediaDir --> Thumbnails["thumbnails/<br/>subdirectory"]
```

**Storage Path Resolution**:
- Primary: `./generated_images` (`images_dir`, checked first for backward compatibility) [g4f/image/copy_images.py:23-30]().
- Fallback: `./generated_media` (`media_dir`, default if primary is inaccessible) [g4f/image/copy_images.py:24-31]().
- Function: `get_media_dir()` returns the resolved directory path [g4f/image/copy_images.py:27-31]().

**Filename Format**:
The function `get_filename()` generates a unique string combining metadata and content hashes to prevent collisions [g4f/image/copy_images.py:132-143]().
```
{timestamp}_{tags}_{alt_text}_{hash}{extension}
```

Sources: [g4f/image/copy_images.py:22-51](), [g4f/image/copy_images.py:132-143]()

### Media Type Detection

The system supports a wide range of media formats identified by their extensions and MIME types mapped in `EXTENSIONS_MAP` and `MEDIA_TYPE_MAP` [g4f/image/__init__.py:34-59]().

| Category | Extensions | MIME Types | Detection Method |
| :--- | :--- | :--- | :--- |
| **Images** | jpeg, jpg, png, gif, webp | image/* | `is_data_uri_an_image()` / `is_accepted_format()` [g4f/image/__init__.py:76-93]() |
| **Audio** | wav, mp3, flac, opus, ogg, m4a | audio/* | `is_valid_audio()` / `is_data_an_audio()` [g4f/image/__init__.py:217-222]() |
| **Video** | mkv, webm, mp4, mov, avi, ogv, mpg | video/* | `EXTENSIONS_MAP` lookup [g4f/image/__init__.py:34-57]() |

**Type Detection Functions**:
- `is_data_an_media(data, filename)`: Unified detection for audio, image, and video based on bytes or filename [g4f/image/__init__.py:186-198]().
- `is_valid_audio(data_uri, filename)`: Specifically validates audio formats using `get_extension()` [g4f/image/__init__.py:217-222]().
- `is_accepted_format(binary_data)`: Validates image binary headers for common formats [g4f/image/__init__.py:240-257]().

Sources: [g4f/image/__init__.py:34-59](), [g4f/image/__init__.py:186-198](), [g4f/image/__init__.py:217-222]()

## Response Type Hierarchy

The codebase uses a structured class hierarchy to represent different types of media responses generated by AI models, bridging natural language descriptions with concrete Python classes.

Title: Response Entity Space Mapping
```mermaid
graph TB
    subgraph "Code_Entity_Space"
        Base["ResponseType"]
        Media["MediaResponse"]
        Img["ImageResponse"]
        Aud["AudioResponse"]
        Vid["VideoResponse"]
    end
    
    subgraph "Natural_Language_Space"
        T1["Base Response Interface"]
        T2["Generic Media Container"]
        T3["Visual Image Data"]
        T4["Sound & Transcripts"]
        T5["Motion Video Content"]
    end
    
    Base --- T1
    Media --- T2
    Img --- T3
    Aud --- T4
    Vid --- T5
    
    Base --> Media
    Media --> Img
    Media --> Aud
    Media --> Vid
```

**Key Classes**:
- `ResponseType`: Abstract base class enforcing string conversion [g4f/providers/response.py:135-140]().
- `ImageResponse`: Contains image URLs, alt text, and prompts [g4f/providers/response.py:260-279]().
- `AudioResponse`: Includes audio URL, transcript, and source URL [g4f/providers/response.py:281-295]().
- `VideoResponse`: Handles video URLs and associated metadata [g4f/providers/response.py:297-310]().

Sources: [g4f/providers/response.py:135-310]()

## Media Generation & Processing Flow

### Provider to Storage Pipeline

When a provider generates media, it flows through `save_response_media()` from raw data/URL to local file storage.

Title: Media Generation Sequence
```mermaid
sequenceDiagram
    participant P as "AsyncGeneratorProvider"
    participant S as "save_response_media()"
    participant FS as "File System (Storage)"
    participant C as "Web Client (GUI)"
    
    P->>S: yield ImageResponse(url, alt)
    S->>S: get_filename(tags, prompt, ext)
    S->>FS: open(target_path, 'wb')
    
    alt Binary/Base64 data
        S->>FS: write(base64.b64decode(response))
    else Streamed response
        S->>FS: async for chunk in response.content.iter_any()
    end
    
    S->>C: yield ImageResponse(media_url, prompt)
```

**Key Processing Steps**:
1.  **Detection**: `save_response_media()` determines the MIME type from response headers or dictionary attributes [g4f/image/copy_images.py:68-83]().
2.  **Naming**: A unique filename is generated using `get_filename()` [g4f/image/copy_images.py:98]().
3.  **Writing**: Data is written to the local media directory in chunks or via binary decoding [g4f/image/copy_images.py:104-116]().
4.  **Transformation**: The original URL is replaced with a local `/media/{filename}` path [g4f/image/copy_images.py:117]().

Sources: [g4f/image/copy_images.py:68-130]()

### URL Transformation & Storage Mapping

The `copy_media()` function downloads external assets and stores them locally to prevent cross-origin issues and ensure persistence.

Title: Storage & URL Transformation Space Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL1["External Remote URL"]
        NL2["Base64 Data URI"]
        NL3["Local File Path"]
    end
    
    subgraph "Code_Entity_Space"
        CE1["copy_media()"]
        CE2["extract_data_uri()"]
        CE3["is_safe_url()"]
        CE4["ClientSession.get()"]
    end
    
    subgraph "Storage_Output"
        Out["/media/{filename}"]
    end
    
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> Out
    
    CE1 --> CE3
    CE3 --> CE4
    CE4 --> Out
    CE2 --> Out
```

**Logic Rules**:
- **Safety**: `is_safe_url()` checks URLs against private, loopback, or reserved IP addresses to prevent SSRF [g4f/image/__init__.py:125-183]().
- **Caching**: If the target file already exists and is non-empty, downloading is skipped [g4f/image/copy_images.py:179-183]().
- **Thumbnails**: Setting `thumbnail=True` routes output into a dedicated `thumbnails/` subdirectory [g4f/image/copy_images.py:166-168]().

Sources: [g4f/image/copy_images.py:146-216](), [g4f/image/__init__.py:125-183]()

## Web GUI & API Integration

### Media Rendering Utilities

- `render_media()`: Resolves media identifiers (`bucket_id`, `name`, `url`) into local paths, base64 strings, or URLs [g4f/tools/media.py:20-39]().
- `render_part()`: Converts raw message parts into standardized `image_url` or `input_audio` dict structures for providers [g4f/tools/media.py:42-62]().
- `merge_media()`: Scans user message parts and attachments to collect media context for downstream models [g4f/tools/media.py:64-93]().

Sources: [g4f/tools/media.py:20-93]()

## Content Security & Performance

1.  **Security**: Filenames are sanitized via `secure_filename()` to avoid directory traversal exploits [g4f/files/__init__.py]().
2.  **Integrity**: Image bytes are checked using `is_accepted_format()` before being processed by Pillow [g4f/image/__init__.py:91-99]().
3.  **Deduplication**: SHA256 hashing of timestamps/image strings prevents redundant duplicate storage [g4f/image/copy_images.py:138-143]().
4.  **SSRF Protection**: `is_safe_url()` verifies that remote media acquisition targets do not resolve to internal network addresses [g4f/image/__init__.py:125-183]().

Sources: [g4f/image/copy_images.py:138-143](), [g4f/image/__init__.py:91-99](), [g4f/image/__init__.py:125-183]()

---

# Page: Website Rendering & Caching

# Website Rendering & Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/cookies.py](g4f/cookies.py)
- [g4f/gui/server/website.py](g4f/gui/server/website.py)
- [g4f/providers/cache.py](g4f/providers/cache.py)
- [g4f/requests/cdp.py](g4f/requests/cdp.py)

</details>



This document describes the Web GUI's rendering system and caching strategy, which optimizes the delivery of HTML pages and static assets for the Flask-based web interface. For information about the Web GUI's chat interface and user interactions, see [6.1 Chat Interface](). For details about the backend API that serves the GUI, see [5.3 Backend API (Flask)]().

## Purpose and Scope

The website rendering system provides:
- Dynamic HTML rendering with version placeholder replacement (`{{ v }}`).
- Multi-tier asset delivery (local files → GitHub → CDN).
- Per-day caching to reduce network requests.
- Route mapping for all GUI pages, including chat, private routes, and static assets.
- Automatic content-type detection and cache control headers for JavaScript and webmanifest assets.

This system ensures fast page loads through intelligent caching while maintaining version consistency across deployments.

Sources: [g4f/gui/server/website.py:33-142]()

## Architecture Overview

The rendering system consists of two primary components: the `render()` function for content delivery [g4f/gui/server/website.py:33-142](), and the `Website` class for route management [g4f/gui/server/website.py:145-156]().

### System Data Flow
This diagram bridges the natural language concept of "Requesting a Page" to the specific code entities in `g4f/gui/server/website.py`.

```mermaid
graph TB
    subgraph "User Request Flow"
        Browser["Browser Request<br/>/ or /chat/"]
    end
    
    subgraph "Website Class Routes"
        IndexRoute["_index()<br/>[g4f/gui/server/website.py:149]"]
        ChatRoute["_chat()<br/>[g4f/gui/server/website.py:150]"]
        PrivateRoute["_private()<br/>[g4f/gui/server/website.py:153]"]
    end
    
    subgraph "Render Function Logic"
        RenderFunc["render(filename, download_url)<br/>[g4f/gui/server/website.py:33-142]"]
        CheckLocal["Check DIST_DIR<br/>[g4f/gui/server/website.py:38-65]"]
        CheckCache["Check .gui_cache<br/>[g4f/gui/server/website.py:71-84]"]
        Download["Download via _gui_session<br/>[g4f/gui/server/website.py:91-103]"]
        ProcessHTML["Replace Placeholders<br/>{{ v }} and dist URLs<br/>[g4f/gui/server/website.py:51, 120-130]"]
        SaveCache["Save to Cache File<br/>[g4f/gui/server/website.py:132-139]"]
    end
    
    subgraph "Asset Sources Priority"
        LocalDist["Local DIST_DIR<br/>[g4f/config.py:17]"]
        DailyCache["Daily Cache Folder<br/>.gui_cache/YYYY-MM-DD/"]
        GitHubRaw["GitHub Raw<br/>GITHUB_URL"]
        FallbackCDN["Fallback CDN<br/>DOWNLOAD_URL"]
    end
    
    Browser --> IndexRoute
    Browser --> ChatRoute
    Browser --> PrivateRoute
    
    IndexRoute --> RenderFunc
    ChatRoute --> RenderFunc
    PrivateRoute --> RenderFunc
    
    RenderFunc --> CheckLocal
    CheckLocal -->|Exists| ProcessHTML
    CheckLocal -->|Not Found| CheckCache
    CheckCache -->|Hit| ProcessHTML
    CheckCache -->|Miss| Download
    Download -->|Success| ProcessHTML
    ProcessHTML --> SaveCache
    SaveCache --> Browser
    
    Download --> GitHubRaw
    GitHubRaw -->|Fail| FallbackCDN
```

Sources: [g4f/gui/server/website.py:33-156](), [g4f/config.py:17-17]()

## Rendering Pipeline

The `render()` function implements a multi-stage pipeline that attempts to serve content from the fastest source available [g4f/gui/server/website.py:33-142]().

### Execution Sequence

```mermaid
sequenceDiagram
    participant Browser
    participant Website as Website Class
    participant Render as render()
    participant FS as File System
    participant GH as GitHub (GITHUB_URL)
    participant CDN as Fallback (DOWNLOAD_URL)
    
    Browser->>Website: GET /chat/
    Website->>Render: render("chat/index")
    
    Render->>FS: Check DIST_DIR exists? [g4f/gui/server/website.py:38]
    alt DIST_DIR exists and not debug
        FS-->>Render: Path found
        Render->>FS: Read HTML/Asset [g4f/gui/server/website.py:49]
        Note over Render: Replace {{ v }} if HTML [g4f/gui/server/website.py:51]
    end
    
    Render->>Render: Get current/latest version [g4f/gui/server/website.py:46-48]
    Render->>Render: Build daily cache_file path [g4f/gui/server/website.py:71-79]
    
    Render->>FS: Check cache_file exists? [g4f/gui/server/website.py:84]
    alt Cache exists
        FS-->>Render: Cache hit
        Render->>Browser: send_from_directory(cache_file)
    else Cache miss
        Render->>GH: GET {GITHUB_URL}{filename} [g4f/gui/server/website.py:91]
        alt GitHub success
            GH-->>Render: Content
        else GitHub fail
            Render->>CDN: GET {DOWNLOAD_URL}{filename} [g4f/gui/server/website.py:98]
            alt CDN success
                CDN-->>Render: Content
            else All fail
                Render->>FS: Walk cache_dir for old versions [g4f/gui/server/website.py:105-111]
                FS-->>Render: Found fallback
            end
        end
        
        Note over Render: Process Content
        Render->>Render: Replace "/dist/" → local or static URL [g4f/gui/server/website.py:122-130]
        Render->>Render: Replace "{{ v }}" → latest_version [g4f/gui/server/website.py:135]
        Render->>FS: Write to cache_file [g4f/gui/server/website.py:138-139]
        Render->>Browser: send_from_directory(cache_file)
    end
```

### Pipeline Stages Detail

| Stage | Description | Code Entity |
|-------|-------------|-------------|
| **Route Matching** | Flask routes invoke `render()` with specific paths | `Website.routes` [g4f/gui/server/website.py:148-156]() |
| **Local Check** | Attempts to read from `DIST_DIR` | `render()` [g4f/gui/server/website.py:38-65]() |
| **Cache Check** | Looks for cached file in `.gui_cache/{today}/` | `os.path.exists(cache_file)` [g4f/gui/server/website.py:84]() |
| **Primary Fetch** | Downloads from `GITHUB_URL` via session | `_gui_session.get()` [g4f/gui/server/website.py:91-95]() |
| **Secondary Fetch** | Downloads from `DOWNLOAD_URL` (Fallback) | `_gui_session.get()` [g4f/gui/server/website.py:98-102]() |
| **Old Cache Fallback** | Searches previous versions in cache directory | `os.walk(cache_dir)` [g4f/gui/server/website.py:105-113]() |
| **HTML Processing** | Normalizes `/dist/` paths and version placeholders | `html.replace()` [g4f/gui/server/website.py:122-135]() |

Sources: [g4f/gui/server/website.py:33-156]()

## Caching Strategy

The caching system uses a date-based directory structure to organize cached files, ensuring that the GUI refreshes daily or upon version changes [g4f/gui/server/website.py:71-79]().

### Cache Key Generation
The cache filename is constructed using several components to ensure uniqueness.

```mermaid
graph LR
    subgraph "Cache Key Components"
        CurrentVer["current_version<br/>[g4f/version/utils.py]"]
        LatestVer["latest_version<br/>[g4f/version/utils.py]"]
        QueryString["Query String<br/>request.query_string"]
        Filename["filename<br/>e.g., chat/index"]
    end
    
    subgraph "Processing"
        Combine["Combine:<br/>'{current}-{latest}{query}'.'{filename}'"]
        SecureName["secure_filename()<br/>[g4f/files.py:14]"]
    end
    
    subgraph "Storage"
        CacheDir["cache_dir:<br/>.gui_cache/{YYYY-MM-DD}/<br/>[g4f/gui/server/website.py:71]"]
        CacheFile["cache_file:<br/>{cache_dir}/{secure_name}"]
    end
    
    CurrentVer --> Combine
    LatestVer --> Combine
    QueryString --> Combine
    Filename --> Combine
    Combine --> SecureName
    SecureName --> CacheFile
    CacheDir --> CacheFile
```

**Cache Logic Implementation:**
- **Date Isolation**: Caches are stored in folders named by the current date via `datetime.today()` [g4f/gui/server/website.py:70-71]().
- **Version Sensitivity**: If `latest_version` cannot be fetched, it falls back to `current_version` [g4f/gui/server/website.py:46-48]().
- **Query Parameters**: Query strings are included in the cache key unless a session is active, allowing parameter-specific rendering [g4f/gui/server/website.py:72-74]().

Sources: [g4f/gui/server/website.py:46-79](), [g4f/files.py:14-14]()

## Asset Sources and URL Mapping

The system implements a hierarchical asset delivery strategy with automatic path rewriting for distribution assets [g4f/gui/server/website.py:122-130]().

### Asset Source Hierarchy

| Priority | Source | Use Case |
|----------|--------|----------|
| 1 | **Local DIST_DIR** | Development or bundled builds [g4f/gui/server/website.py:38]() |
| 2 | **GitHub Raw** | Primary remote source (`GITHUB_URL`) [g4f/gui/server/website.py:91]() |
| 3 | **Fallback CDN** | Secondary remote source (`DOWNLOAD_URL`) [g4f/gui/server/website.py:98]() |
| 4 | **Historical Cache** | Offline/Network failure fallback [g4f/gui/server/website.py:105-113]() |

### URL Configuration
The system uses constants from `g4f.config` and `g4f.version` to manage endpoints:
- `DIST_DIR`: Local directory for static assets [g4f/config.py:17]().
- `GITHUB_URL`: Remote GitHub repository for the GUI [g4f/config.py:17]().
- `STATIC_URL`: Base URL for serving static content when `DIST_DIR` is absent [g4f/config.py:17]().

### Path Rewriting
When content is fetched remotely, the system rewrites relative `/dist/` paths to point to the correct location (either a local `/dist/` route or a remote `STATIC_URL`) [g4f/gui/server/website.py:122-130]().

Sources: [g4f/gui/server/website.py:122-130](), [g4f/config.py:17-17]()

## Route Handling

The `Website` class maps browser paths to internal rendering logic [g4f/gui/server/website.py:145-156]().

### Route Mapping Table

| Route | Handler Method | Description |
|-------|----------------|-------------|
| `/` | `_index` | Serves home page [g4f/gui/server/website.py:149]() |
| `/chat/` | `_chat` | Serves the main chat interface [g4f/gui/server/website.py:150]() |
| `/<filename>.html` | `_index` | Serves HTML templates [g4f/gui/server/website.py:151]() |
| `/chat/<filename>` | `_chat` | Serves chat sub-pages [g4f/gui/server/website.py:152]() |
| `/private/` | `_private` | Serves private authenticated pages [g4f/gui/server/website.py:153]() |
| `/private/<path:filename>` | `_private` | Serves nested private assets [g4f/gui/server/website.py:154-156]() |

Sources: [g4f/gui/server/website.py:145-156]()

---

# Page: Model & Provider System

# Model & Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)

</details>



The Model & Provider System is the core routing and selection mechanism in `g4f` that maps AI model names to appropriate provider implementations. This system manages predefined models, dynamically discovers provider capabilities, implements automatic failover across providers, and normalizes model names for consistent access across the unified API.

For information about specific provider implementations, see [Provider Implementations](#8). For details on authentication strategies used by providers, see [Authentication & Session Management](#9). For HTTP API endpoints that expose this system, see [API Endpoints](#5.2).

---

## Model Registry Architecture

The `ModelRegistry` class provides centralized model discovery and lookup functionality. Models auto-register themselves upon instantiation via the `__post_init__` method in the `Model` dataclass [g4f/models.py:91-95]().

### Model Registration Flow

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        UserReq["User requests 'gpt-4o'"]
    end

    subgraph "Code Entity Space"
        ModelDef["g4f.models.gpt_4o = VisionModel(...)"]
        PostInit["Model.__post_init__()"]
        Register["ModelRegistry.register()"]
        Registry["ModelRegistry._models : Dict[str, Model]"]
        Aliases["ModelRegistry._aliases : Dict[str, str]"]
        
        ModelDef --> PostInit
        PostInit --> Register
        Register --> Registry
        Register --> Aliases
        
        UserReq -->|"ModelRegistry.get('gpt-4o')"| Registry
    end
```

**Model Registration Process**

Sources: [g4f/models.py:10-43](), [g4f/models.py:91-95]()

The registration system uses a dataclass pattern with automatic discovery:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `ModelRegistry` | [g4f/models.py:10-68]() | Centralized registry with `_models` and `_aliases` dicts. |
| `Model.__post_init__()` | [g4f/models.py:91-95]() | Auto-registration hook called after model instantiation. |
| `ModelRegistry.register()` | [g4f/models.py:17-24]() | Adds model to registry and processes aliases. |
| `ModelRegistry.get()` | [g4f/models.py:26-32]() | Retrieves model by name or alias. |

**Model Class Hierarchy**

```mermaid
classDiagram
    class Model {
        +str name
        +str base_provider
        +ProviderType best_provider
        +str long_name
        +__post_init__()
        +get_long_name()
    }
    
    class ImageModel {
        <<ImageModel>>
    }
    
    class AudioModel {
        <<AudioModel>>
    }
    
    class VideoModel {
        <<VideoModel>>
    }
    
    class VisionModel {
        <<VisionModel>>
    }
    
    Model <|-- ImageModel
    Model <|-- AudioModel
    Model <|-- VideoModel
    Model <|-- VisionModel
    
    Model --> ModelRegistry : "registers via __post_init__"
```

Sources: [g4f/models.py:71-115]()

Model specializations (`ImageModel`, `AudioModel`, `VideoModel`, `VisionModel`) inherit from `Model` and are used to categorize models by capability. These types are checked during provider selection to route requests appropriately. 

For details on how models are registered, stored, queried, and aliased, see [Model Registry](#7.1).

Sources: [g4f/models.py:10-115]()

---

## Provider Selection & AnyProvider

`AnyProvider` implements dynamic provider selection based on model name, media type, and provider availability. It utilizes a `model_map` generated from registered models and provider capabilities.

### AnyProvider Selection Logic

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Input["User Input: 'Generate an image of a cat'"]
    end

    subgraph "Code Entity Space"
        Request["AnyProvider.create_async_generator()"]
        CheckMedia{"is_data_an_audio() / media_type?"}
        
        SelectSpecial["Select specialized providers:<br/>- Image: PollinationsImage<br/>- Audio: OpenAIFM"]
        
        CheckModelMap["g4f.providers.any_model_map.model_map"]
        GetProviders["Extract providers from model_map"]
        
        FilterWorking["Filter: provider.working == True"]
        
        Delegate["Execute via RetryProvider/RotatedProvider"]
        
        Input --> Request
        Request --> CheckMedia
        CheckMedia -->|Yes| SelectSpecial
        CheckMedia -->|No| CheckModelMap
        
        SelectSpecial --> FilterWorking
        CheckModelMap --> GetProviders
        GetProviders --> FilterWorking
        FilterWorking --> Delegate
    end
```

Sources: [g4f/providers/any_provider.py:8-31](), [g4f/providers/any_provider.py:140-170]()

The system uses a mixin `AnyModelProviderMixin` to maintain `model_map`, `image_models`, and `vision_models` by scanning registered models and provider attributes [g4f/providers/any_provider.py:83-138](). 

For the AnyProvider routing system, `model_map`, and intelligent provider selection details, see [Provider Selection & AnyProvider](#7.2).

Sources: [g4f/providers/any_provider.py:83-138]()

---

## Retry & Failover Logic

The system provides several retry strategies implemented as provider wrappers in `g4f/Provider/` and retry modules.

### Retry Provider Hierarchy

```mermaid
classDiagram
    class BaseProvider {
        <<interface>>
    }
    
    class RotatedProvider {
        +int current_index
        +bool shuffle
        +_rotate_provider()
    }
    
    class IterListProvider {
        +bool shuffle
        +get_providers()
    }
    
    class RetryProvider {
        +int max_retries
    }
    
    BaseProvider <|-- RotatedProvider
    BaseProvider <|-- IterListProvider
    IterListProvider <|-- RetryProvider
```

Sources: [g4f/Provider/__init__.py:5-7]()

- **RotatedProvider**: Rotates through a list of providers, attempting one per request to distribute load.
- **IterListProvider**: Iterates through providers in a single request until one succeeds. It is the primary mechanism for the `best_provider` field in `g4f/models.py`.
- **RetryProvider**: Extends iteration logic with specific retry counts and error handling.

For detailed failover logic, circuit breakers, and error handling strategies, see [Retry & Failover Logic](#7.3).

Sources: [g4f/Provider/__init__.py:5-7]()

---

## Provider Base Classes

All providers must implement the `BaseProvider` interface and typically extend `AsyncGeneratorProvider` or use `ProviderModelMixin`.

| Class | Purpose | File Location |
|-------|---------|---------------|
| `BaseProvider` | Top-level interface for all providers | [g4f/Provider/__init__.py:5]() |
| `AsyncGeneratorProvider` | Standard for streaming providers | [g4f/Provider/__init__.py:7]() |
| `ProviderModelMixin` | Mixin for model-related methods and registry | [g4f/providers/any_provider.py:83]() |

For implementation details, base classes, and interface contracts, see [Provider Base Classes](#7.4).

Sources: [g4f/Provider/__init__.py:5-7](), [g4f/providers/any_provider.py:83]()

---

## Model Name Normalization

The system normalizes model names to ensure consistent mapping across different providers that might name the same model differently. This involves alias resolution and standardizing strings via normalization utilities.

The `ModelRegistry` handles aliases defined during model instantiation, allowing users to request a common name and have it resolved to the correct canonical model object. The `any_model_map.py` file serves as a static cache of these normalized mappings, associating model keys with provider-specific strings [g4f/providers/any_model_map.py:5-212]().

For the full list of normalization rules, `clean_name` functions, and alias resolution logic, see [Model Name Normalization](#7.5).

Sources: [g4f/models.py:17-32](), [g4f/providers/any_model_map.py:5-212]()

---

# Page: Model Registry

# Model Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/models.py](etc/unittest/models.py)
- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)

</details>



## Purpose and Scope

The Model Registry system provides centralized model management for the `g4f` codebase. It handles automatic model registration, name resolution through aliases, model categorization by capability (text, image, audio, video, vision), and dynamic model-to-provider mapping. This system ensures that client-side requests for a specific model (e.g., `gpt-4o`) are correctly mapped to a `Model` object containing the appropriate provider routing logic and fallback chains.

Sources: `[g4f/models.py:1-70]()`

---

## System Architecture

The Model Registry acts as a central catalog mapping model names to `Model` instances. Each model can maintain aliases for flexible resolution, and models self-register upon instantiation via the `__post_init__` hook. The system also bridges natural language concepts and user-facing model names to backend code entities (`ModelRegistry`, `Model`, `IterListProvider`, and `AnyModelProviderMixin`).

### Model Registry and Entity Space

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TextModelConcept[""Text Model Concept""]
        ImageModelConcept[""Image Model Concept""]
        VisionModelConcept[""Vision Model Concept""]
    end

    subgraph "CodeEntitySpace"
        ModelClass[""Model dataclass<br/>g4f/models.py:71-100""]
        ImageModelClass[""ImageModel class<br/>g4f/models.py:102-103""]
        VisionModelClass[""VisionModel class<br/>g4f/models.py:114-115""]
        ModelRegistryClass[""ModelRegistry class<br/>g4f/models.py:10-69""]
        ModelsDict[""_models: Dict[str, Model]<br/>g4f/models.py:13""]
        AliasesDict[""_aliases: Dict[str, str]<br/>g4f/models.py:14""]
        AnyMixin[""AnyModelProviderMixin<br/>g4f/providers/any_provider.py:83-95""]
    end

    TextModelConcept --> ModelClass
    ImageModelConcept --> ImageModelClass
    VisionModelConcept --> VisionModelClass

    ImageModelClass -- "Inherits" --> ModelClass
    VisionModelClass -- "Inherits" --> ModelClass

    ModelClass -- "Auto-registers" --> ModelRegistryClass
    ModelRegistryClass --> ModelsDict
    ModelRegistryClass --> AliasesDict
    AnyMixin -- "Reads map" --> ModelsDict
```

Sources: `[g4f/models.py:10-115]()`, `[g4f/providers/any_provider.py:83-95]()`

---

## ModelRegistry Class Implementation

The `ModelRegistry` class implements a singleton-style registry using class methods. It manages two internal dictionaries for storage and lookup operations across the application lifecycle.

### Core Data Structures & Methods

| Attribute / Method | Type / Signature | Description | File Reference |
|--------------------|------------------|-------------|----------------|
| `_models` | `Dict[str, Model]` | Primary storage mapping model names to `Model` instances | `[g4f/models.py:13-13]()` |
| `_aliases` | `Dict[str, str]` | Maps alias identifiers to canonical model names | `[g4f/models.py:14-14]()` |
| `register()` | `classmethod(model, aliases)` | Registers a model and its optional aliases | `[g4f/models.py:16-24]()` |
| `get()` | `classmethod(name) -> Optional[Model]` | Retrieves a model by its canonical name or alias | `[g4f/models.py:25-32]()` |
| `validate_all_models()` | `classmethod() -> Dict[str, List[str]]` | Validates all registered models for missing fields | `[g4f/models.py:54-68]()` |

### Model Resolution Sequence

```mermaid
sequenceDiagram
    participant Client as "Client / API"
    participant Registry as "ModelRegistry<br/>g4f/models.py:10"
    participant Models as "_models<br/>g4f/models.py:13"
    participant Aliases as "_aliases<br/>g4f/models.py:14"

    Client->>Registry: get(name)
    Registry->>Models: Check name in _models
    alt Exact Match Found
        Models-->>Registry: Return Model instance
    else Not in _models
        Registry->>Aliases: Check name in _aliases
        alt Alias Found
            Aliases-->>Registry: Return canonical name
            Registry->>Models: Get canonical model
            Models-->>Registry: Return Model instance
        else Not Found
            Aliases-->>Registry: Return None
            Registry-->>Client: Return None
        end
    end
    Registry-->>Client: Model Object
```

Sources: `[g4f/models.py:10-33]()`

---

## Model Dataclass Hierarchy

The `Model` class is a dataclass defining model metadata and associated execution providers. 

### Attributes
- `name`: Primary identifier string (e.g., `gpt-4o`) (`[g4f/models.py:82]()`).
- `base_provider`: Default creator or upstream provider (e.g., `OpenAI`) (`[g4f/models.py:83]()`).
- `best_provider`: A `ProviderType` (single provider or a fallback container like `IterListProvider`) (`[g4f/models.py:84]()`).
- `long_name`: Extended name or path, often used for HuggingFace or OpenRouter namespaces (`[g4f/models.py:85]()`).

### Subclass Capabilities
Specialized subclasses categorize model capabilities for filtering within the API and Web GUI (`[g4f/models.py:102-115]()`):
- `ImageModel`: Text-to-image or image editing (`[g4f/models.py:102-103]()`).
- `AudioModel`: Text-to-speech or audio synthesis (`[g4f/models.py:106-107]()`).
- `VideoModel`: Video generation (`[g4f/models.py:110-111]()`).
- `VisionModel`: Multi-modal image understanding (`[g4f/models.py:114-115]()`).

Sources: `[g4f/models.py:71-115]()`

---

## Provider Mapping, Fallbacks, and AnyModelProviderMixin

Models leverage the provider layer to execute requests. When a model defines a `best_provider` using `IterListProvider`, requests will automatically failover across the specified providers.

### Default Routing and Model Maps

The `AnyModelProviderMixin` class (`[g4f/providers/any_provider.py:83-208]()`) interacts with the `ModelRegistry` and provider loaders to build dynamic mapping structures (`any_model_map.py`), linking string identifiers to executable provider classes.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        ModelDef[""Model Instances<br/>g4f/models.py:119-251""]
        AnyMixin[""AnyModelProviderMixin<br/>g4f/providers/any_provider.py:83""]
        CreateMap[""create_model_map()<br/>g4f/models.py & any_provider.py""]
        ModelMapFile[""any_model_map.py<br/>g4f/providers/any_model_map.py""]
    end

    ModelDef --> CreateMap
    CreateMap --> AnyMixin
    AnyMixin --> ModelMapFile
```

Sources: `[g4f/models.py:118-251]`, `[g4f/providers/any_provider.py:83-140]()`, `[g4f/providers/any_model_map.py:1-212]()`

---

## Registry Validation and Unit Testing

The registry provides internal integrity checks via `validate_all_models()` (`[g4f/models.py:54-68]()`), ensuring that all registered models have non-empty names, base providers, and valid execution providers. Automated test suites (`[etc/unittest/models.py:12-68]()`) verify that provider implementations correctly support their mapped models.

Sources: `[g4f/models.py:54-68]`, `[etc/unittest/models.py:12-68]()`

---

# Page: Provider Selection & AnyProvider

# Provider Selection & AnyProvider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config-yaml-routing.md](docs/config-yaml-routing.md)
- [etc/examples/config.yaml](etc/examples/config.yaml)
- [etc/unittest/config_provider.py](etc/unittest/config_provider.py)
- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)
- [g4f/providers/config_provider.py](g4f/providers/config_provider.py)

</details>



## Purpose and Scope

This document details the implementation of the `AnyProvider` routing system and configuration-based routing, which act as the primary mechanisms for automatic model discovery and provider selection in the `g4f` framework. It explains how requests are matched to provider capabilities, how canonical names are normalized, how dynamic model maps are generated, and how custom routing via `config.yaml` is evaluated using provider quotas and error counts.

**Sources:** [g4f/providers/any_provider.py:1-208](), [g4f/providers/config_provider.py:1-128]()

---

## System Architecture

### Component Overview

The provider selection system bridges natural language model specifications and concrete code entities across multiple resolution tiers, including registry-backed definitions, dynamic provider polling, and YAML configuration overrides.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Request<br/>(model='my-gpt4', messages, kwargs)"]
    end

    subgraph "Code Entity Space: Routing & Selection"
        RC["RouterConfig.load()"]
        AP["AnyProvider.create_async_generator()"]
        CMP["ConfigModelProvider"]
        AMPM["AnyModelProviderMixin"]
        AMM["any_model_map.model_map"]
    end

    subgraph "Code Entity Space: Execution & Failover"
        RP["RotatedProvider / RetryProvider"]
        BP["BaseProvider Subclasses<br/>(OpenaiAccount, PollinationsAI, etc.)"]
    end

    UserReq --> AP
    AP --> RC
    RC --> CMP
    CMP --> AMPM
    AMPM --> AMM
    AMM --> RP
    RP --> BP

    style UserReq fill:none
    style AP fill:none
    style RP fill:none
    style BP fill:none
```

**Sources:** [g4f/providers/any_provider.py:83-208](), [g4f/providers/config_provider.py:74-128]()

---

## Model Map & Dynamic Discovery

### Model-to-Provider Mapping

The canonical registry of models and their associated providers is stored in `g4f/providers/any_model_map.py` as `model_map` [g4f/providers/any_model_map.py:5-212](). It correlates model keys with specific backend providers and their internal model strings.

### Dynamic Discovery via `AnyModelProviderMixin`

`AnyModelProviderMixin` (defined in `g4f/providers/any_provider.py`) implements model discovery and map maintenance [g4f/providers/any_provider.py:83-208]():
1. **Registry Extraction**: Pulls fallback and best provider definitions from `models.default` and `models.__models__` [g4f/providers/any_provider.py:155-170]().
2. **Provider Polling**: Iterates through dynamic provider lists such as `PROVIDERS_LIST_3` (`DeepInfra`, `HuggingFace`, `HuggingSpace`), calling `provider.get_models()` [g4f/providers/any_provider.py:175-186]().
3. **Map Serialization**: Rebuilds and writes back to `any_model_map.py` via `update_model_map()` [g4f/providers/any_provider.py:120-138]().

**Sources:** [g4f/providers/any_provider.py:83-208](), [g4f/providers/any_model_map.py:1-212]()

---

## Configuration-Based Routing (`config.yaml`)

### Custom Routes & Evaluation

`g4f.providers.config_provider` implements YAML-driven routing, allowing users to define custom models mapped to ordered provider lists with conditional expressions [g4f/providers/config_provider.py:1-128]().

```mermaid
graph TD
    Start["Client Requests Custom Model"] --> LoadConfig["RouterConfig.get(model_name)"]
    LoadConfig --> CheckRoute{"Route Found?"}
    CheckRoute -- "No" --> FallbackAny["Fall back to standard AnyProvider"]
    CheckRoute -- "Yes" --> LoopProviders["Iterate Provider Candidates"]
    
    LoopProviders --> EvalCond{"Evaluate condition string<br/>(quota, error_count)"}
    EvalCond -- "False (Skipped)" --> NextProv["Try Next Provider"]
    EvalCond -- "True (Eligible)" --> Execute["Invoke Provider Method"]
    
    Execute --> CatchErr{"Exception / 429?"}
    CatchErr -- "Yes" --> IncrErr["ErrorCounter.increment()<br/>QuotaCache.invalidate()"]
    IncrErr --> NextProv
    CatchErr -- "No" --> Success["Return Stream"]

    style Start fill:none
    style Success fill:none
```

### Condition Evaluation and Quota Caching

- **`QuotaCache`**: Caches provider quota responses retrieved via `get_quota()` for a configurable TTL (default 300 seconds) [g4f/providers/config_provider.py:82-127](). Automatically invalidated upon receiving HTTP 429 errors.
- **`ErrorCounter`**: Tracks sliding-window error counts (default 1-hour rolling window) per provider to bypass failing endpoints [g4f/providers/config_provider.py:134-173]().
- **Condition Syntax**: Evaluates logical expressions combining `quota.*` fields, `balance` shorthand, and `error_count` using supported operators (`>`, `<`, `>=`, `<=`, `==`, `!=`, `and`, `or`, `not`) [g4f/providers/config_provider.py:178-202]().

**Sources:** [g4f/providers/config_provider.py:1-202](), [docs/config-yaml-routing.md:1-212]()

---

## Provider Selection Logic & Decision Flow

### The Resolution Pipeline

When `AnyProvider.create_async_generator` executes, it processes selection through distinct evaluation stages [g4f/providers/any_provider.py:325-413]():

| Priority | Selection Criterion | Implementation Target |
| :--- | :--- | :--- |
| **1. Custom Config** | Check `RouterConfig` for YAML-defined routes. | [g4f/providers/config_provider.py:1-128]() |
| **2. Modality/Tools** | If model is `"default"`, inspect `tools`, audio, or vision inputs. | [g4f/providers/any_provider.py:341-363]() |
| **3. Direct Provider** | If model name resolves directly to a `BaseProvider` class. | [g4f/providers/any_provider.py:364-370]() |
| **4. Explicit Route** | Split composite strings containing `:` into `Provider:Model`. | [g4f/providers/any_provider.py:371-375]() |
| **5. Model Map Lookup** | Query `model_map` for canonical names and aliases. | [g4f/providers/any_provider.py:376-391]() |

**Sources:** [g4f/providers/any_provider.py:325-413](), [g4f/providers/config_provider.py:1-128]()

---

## Name Normalization

### The `clean_name` Utility

To reconcile divergent model naming conventions across providers, `clean_name()` standardizes incoming identifiers [g4f/providers/any_provider.py:415-437]():
- Converts strings to lowercase and replaces underscores with hyphens [g4f/providers/any_provider.py:417-418]().
- Strips technical qualifiers (e.g., `-instruct`, `-chat`, `-preview`, `-awq`) [g4f/providers/any_provider.py:419-426]().
- Removes embedded release date stamps (e.g., `-20240513`) [g4f/providers/any_provider.py:433-434]().
- Standardizes provider prefixes (e.g., converting `meta-llama-` variants) [g4f/providers/any_provider.py:428]().

**Sources:** [g4f/providers/any_provider.py:415-437]()

---

## Provider Modality Categorization

The selection engine groups models into modality lists to support specialized generation requests:
- **`audio_models`**: Models capable of audio generation and transcription [g4f/providers/any_model_map.py:1]()
- **`image_models`**: Diffusion and image generation endpoints (e.g., `dall-e-3`, `flux`) [g4f/providers/any_model_map.py:2]()
- **`vision_models`**: Multimodal text models accepting image payloads [g4f/providers/any_model_map.py:3]()
- **`video_models`**: Video generation capabilities [g4f/providers/any_model_map.py:4]()

**Sources:** [g4f/providers/any_model_map.py:1-4](), [g4f/providers/any_provider.py:83-95]()

---

# Page: Retry & Failover Logic

# Retry & Failover Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/client/__init__.py](g4f/client/__init__.py)
- [g4f/client/stubs.py](g4f/client/stubs.py)
- [g4f/providers/retry_provider.py](g4f/providers/retry_provider.py)
- [g4f/requests/raise_for_status.py](g4f/requests/raise_for_status.py)

</details>



This document describes the automatic retry, failover, and circuit breaker mechanisms that enable `g4f` to seamlessly switch between multiple providers when requests fail. These mechanisms ensure high availability by attempting alternative providers when one is unavailable, overloaded, or returns errors.

For information about how providers are selected in the first place, see [7.2 Provider Selection & AnyProvider](). For details on the base provider abstractions, see [7.4 Provider Base Classes]().

---

## Overview

The retry system provides primary strategies for handling provider failures:

1. **Round-robin rotation** (`RotatedProvider`) - Distributes requests across providers, advancing to the next provider after each attempt while respecting circuit breaker availability.
2. **Sequential fallback** (`IterListProvider`) - Tries each provider in order until one succeeds.
3. **Single-provider retry** (`RetryProvider`) - Retries the same provider multiple times before failing.
4. **Circuit Breaker state tracking** (`ProviderCircuitBreaker`) - Temporarily isolates failing providers to prevent hammering dead services.

All retry providers inherit from `BaseRetryProvider` and implement asynchronous request generation methods (`create_async_generator`).

Sources: [g4f/providers/retry_provider.py:6-41](), [g4f/providers/types.py:76]()

---

## Retry Provider Class Hierarchy

The following diagram maps the relationships between the retry logic classes and the base provider system.

```mermaid
classDiagram
    class BaseProvider {
        <<abstract>>
        +str url
        +bool working
        +bool needs_auth
        +int live
        +get_parent() str
    }
    
    class BaseRetryProvider {
        <<abstract>>
        +providers: List[BaseProvider]
        +last_provider: BaseProvider
        +bool supports_stream
    }
    
    class RotatedProvider {
        -int current_index
        -bool shuffle
        +__init__(providers, shuffle)
        +_get_current_provider() BaseProvider
        +_rotate_provider()
        +create_async_generator()
    }
    
    class IterListProvider {
        +bool shuffle
        +bool working
        +__init__(providers, shuffle)
        +create_async_generator()
        +get_providers(ignored) List
    }
    
    class RetryProvider {
        +bool single_provider_retry
        +int max_retries
        +__init__(providers, shuffle, single_provider_retry, max_retries)
        +create_async_generator()
    }
    
    BaseProvider <|-- BaseRetryProvider
    BaseRetryProvider <|-- RotatedProvider
    BaseRetryProvider <|-- IterListProvider
    IterListProvider <|-- RetryProvider
```

Sources: [g4f/providers/types.py:7-76](), [g4f/providers/retry_provider.py:58-378]()

---

## Circuit Breakers & Availability Tracking

To avoid repeatedly querying unavailable or rate-limited providers, `g4f` implements `ProviderCircuitBreaker` [g4f/providers/retry_provider.py:173-180]() inside `g4f/providers/retry_provider.py`.

### Mechanism

*   **Failure Threshold**: When a provider throws an exception (other than authentication/HAR errors), `ProviderCircuitBreaker.record_failure(provider_name)` is called [g4f/providers/retry_provider.py:163-164]().
*   **Cooldown Period**: After reaching `MAX_CONSECUTIVE_FAILURES` (default: 3), the provider enters a cooldown state for `COOLDOWN_SECONDS` (default: 60.0 seconds) [g4f/providers/retry_provider.py:177-178]().
*   **Sorting**: When `RotatedProvider` initializes, available providers are prioritized over those currently cooling down, without disturbing the relative intelligent order supplied by the caller [g4f/providers/retry_provider.py:84-92]().
*   **Success Recording**: A successful response invokes `ProviderCircuitBreaker.record_success(provider_name)`, resetting failure counts and clearing cooldown flags [g4f/providers/retry_provider.py:159]()].

Sources: [g4f/providers/retry_provider.py:159-220]()

---

## RotatedProvider: Round-Robin Failover

`RotatedProvider` implements a round-robin rotation strategy that advances to the next provider after each request, distributing load across multiple providers.

### Initialization and State

The constructor validates that the provider list is non-empty, optionally shuffles providers, and reorders them based on `ProviderCircuitBreaker` availability [g4f/providers/retry_provider.py:65-92]().

**Key attributes:**
*   `providers: List[Type[BaseProvider]]` - List of provider classes to rotate through [g4f/providers/retry_provider.py:78]().
*   `current_index: int` - Current position in the rotation [g4f/providers/retry_provider.py:94]().
*   `last_provider: Type[BaseProvider]` - Most recently attempted provider [g4f/providers/retry_provider.py:95]().

Sources: [g4f/providers/retry_provider.py:58-96]()

### Request Flow with Rotation

```mermaid
sequenceDiagram
    participant Client
    participant RotatedProvider
    participant ProviderCircuitBreaker
    participant Provider1
    
    Client->>RotatedProvider: create_async_generator(model, messages)
    
    loop For each provider
        RotatedProvider->>RotatedProvider: _get_current_provider()
        RotatedProvider->>RotatedProvider: _rotate_provider()
        
        alt Provider not ignored
            RotatedProvider->>Provider1: create_async_generator()
            
            alt Success (started=True)
                Provider1-->>RotatedProvider: Yield chunks
                RotatedProvider-->>Client: Yield chunks
                RotatedProvider->>ProviderCircuitBreaker: record_success(provider_name)
                Note over RotatedProvider: Return (success)
            else Failure
                Provider1-->>RotatedProvider: Exception
                RotatedProvider->>ProviderCircuitBreaker: record_failure(provider_name)
                Note over RotatedProvider: Continue to next provider
            end
        end
    end
    
    alt All providers failed
        RotatedProvider->>RotatedProvider: raise_exceptions(exceptions)
        RotatedProvider-->>Client: RetryProviderError
    end
```

Sources: [g4f/providers/retry_provider.py:112-171]()

---

## IterListProvider & RetryProvider

`IterListProvider` iterates through all providers sequentially until one succeeds, resetting iteration state on every call [g4f/providers/retry_provider.py:173-360](). `RetryProvider` extends this class to support single-provider retry loops when `single_provider_retry=True` [g4f/providers/retry_provider.py:365-378]().

| Feature | RotatedProvider | IterListProvider | RetryProvider |
| :--- | :--- | :--- | :--- |
| **State** | Persists `current_index` between calls | Resets iteration for every call | Retries single provider up to `max_retries` |
| **Failure Handling** | Rotates after every attempt | Retries next in list immediately | Retries same provider |
| **Circuit Breaker** | Integrated | Integrated | Integrated |

Sources: [g4f/providers/retry_provider.py:58-378]()

---

## Model Alias Resolution

Providers often use distinct names for identical underlying models. The `_resolve_model` utility maps user requests to provider-specific aliases before invocation [g4f/providers/retry_provider.py:22-34]():

```python
def _resolve_model(provider: Type[BaseProvider], model: str) -> str:
    alias = model or getattr(provider, "default_model", None)
    aliases = getattr(provider, "model_aliases", None) or getattr(
        provider, "models_aliases", None
    )
    if model and aliases:
        alias = aliases.get(model, model)
    if isinstance(alias, list):
        alias = random.choice(alias)
    return alias
```

Sources: [g4f/providers/retry_provider.py:22-34]()

---

## Exception Handling and Error Reporting

When all candidate providers fail, errors are aggregated and processed by status checkers (`raise_for_status_async`) and exception aggregators [g4f/providers/retry_provider.py:378](), [g4f/requests/raise_for_status.py:38-87]().

```mermaid
graph TB
    Start["HTTP Response Received"] --> CheckOk{"response.ok?"}
    CheckOk -->|Yes| Return["Proceed with stream/data"]
    CheckOk -->|No| ParseStatus["Inspect response.status"]
    
    ParseStatus --> Status429["Status 429 / 402"] --> RaiseRateLimit["raise RateLimitError"]
    ParseStatus --> Status401["Status 401 / 400 (Invalid Key)"] --> RaiseAuth["raise MissingAuthError"]
    ParseStatus --> Status403["Status 403 (Cloudflare / Bot)"] --> RaiseCloudflare["raise CloudflareError / MissingAuthError"]
    ParseStatus --> Status502["Status 502 / 504"] --> RaiseStatusErr["raise ResponseStatusError / RateLimitError"]
```

Sources: [g4f/requests/raise_for_status.py:38-87]()

---

## API Key Management

The retry layer invokes `_prepare_provider_kwargs` prior to calling a provider's generation method, resolving keys via `AuthManager` or custom user dictionaries [g4f/providers/retry_provider.py:37-55]().

```python
def _prepare_provider_kwargs(
    provider: Type[BaseProvider],
    api_key,
    conversation: JsonConversation,
    kwargs: dict,
) -> dict:
    extra_body = kwargs.copy()
    current_api_key = (
        api_key.get(provider.get_parent()) if isinstance(api_key, dict) else api_key
    )
    if not current_api_key or AppConfig.disable_custom_api_key:
        current_api_key = AuthManager.load_api_key(provider)
    if current_api_key:
        extra_body["api_key"] = current_api_key
    return extra_body
```

Sources: [g4f/providers/retry_provider.py:37-55]()

---

# Page: Provider Base Classes

# Provider Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/base_provider.py](g4f/Provider/base_provider.py)
- [g4f/Provider/helper.py](g4f/Provider/helper.py)
- [g4f/Provider/template/OpenaiTemplate.py](g4f/Provider/template/OpenaiTemplate.py)
- [g4f/api/__init__.py](g4f/api/__init__.py)
- [g4f/errors.py](g4f/errors.py)
- [g4f/gui/server/api.py](g4f/gui/server/api.py)
- [g4f/gui/server/backend_api.py](g4f/gui/server/backend_api.py)
- [g4f/providers/base_provider.py](g4f/providers/base_provider.py)
- [g4f/providers/types.py](g4f/providers/types.py)
- [g4f/typing.py](g4f/typing.py)

</details>



This document covers the base classes and interfaces that define the provider abstraction system in `g4f`. These classes establish the contract that all AI service providers must implement to integrate with the `g4f` framework.

The provider base class system consists of:
- **Root Interface**: `BaseProvider` defining the provider contract [g4f/providers/types.py:8-31]()
- **Abstract Implementations**: `AbstractProvider`, `AsyncGeneratorProvider` for different execution patterns [g4f/providers/base_provider.py:178-354]()
- **Capability Mixins**: `ProviderModelMixin`, `RaiseErrorMixin` for composable features [g4f/providers/base_provider.py:355-523]()
- **Retry Mechanisms**: `BaseRetryProvider` for failover logic [g4f/providers/types.py:51-66]()

## Provider Class Hierarchy

The provider system uses a hierarchical class structure with mixins to provide different capabilities.

### Provider Class Hierarchy
```mermaid
classDiagram
    class BaseProvider {
        <<interface>>
        +url: str
        +working: bool
        +needs_auth: bool
        +supports_stream: bool
        +supports_message_history: bool
        +supports_system_message: bool
        +active_by_default: bool
        +live: int
        +get_dict()
        +get_parent()
    }
    
    class AbstractProvider {
        +get_parameters()
        +params
    }
    
    class AsyncGeneratorProvider {
        +supports_stream = True
        +create_async_generator()
        +create_completion()
    }
    
    class BaseRetryProvider {
        <<interface>>
        +last_provider
        +supports_stream = True
    }
    
    BaseProvider <|-- AbstractProvider
    AbstractProvider <|-- AsyncGeneratorProvider
    BaseProvider <|-- BaseRetryProvider
```
Sources: [g4f/providers/types.py:8-66](), [g4f/providers/base_provider.py:178-354]()

### Provider Mixins and Templates
```mermaid
classDiagram
    class ProviderModelMixin {
        +default_model: str
        +models: list~str~
        +model_aliases: dict
        +image_models: list
        +vision_models: list
        +get_models()
        +get_model()
    }
    
    class RaiseErrorMixin {
        +raise_error()
    }
    
    class OpenaiTemplate {
        +base_url: str
        +get_quota()
        +get_health()
        +test_api_key()
        +get_models()
    }
    
    AsyncGeneratorProvider <|-- OpenaiTemplate
    ProviderModelMixin <|-- OpenaiTemplate
    RaiseErrorMixin <|-- OpenaiTemplate
```
Sources: [g4f/providers/base_provider.py:355-523](), [g4f/Provider/template/OpenaiTemplate.py:19-116]()

---

## Core Base Classes

### BaseProvider (`types.py`)

The foundational interface defined in [g4f/providers/types.py:8-31]() that all providers must implement:

| Attribute | Type | Default | Purpose |
|-----------|------|---------|---------|
| `url` | `str` | `None` | Provider's base URL [g4f/providers/types.py:22]() |
| `working` | `bool` | `False` | Whether provider is operational [g4f/providers/types.py:23]() |
| `active_by_default` | `bool` | `None` | Should be used by default [g4f/providers/types.py:24]() |
| `needs_auth` | `bool` | `False` | Requires authentication [g4f/providers/types.py:25]() |
| `supports_stream` | `bool` | `False` | Supports streaming responses [g4f/providers/types.py:26]() |
| `supports_message_history` | `bool` | `False` | Supports conversation history [g4f/providers/types.py:27]() |
| `supports_system_message` | `bool` | `False` | Supports system messages [g4f/providers/types.py:28]() |
| `live` | `int` | `0` | Success/failure counter for rotation [g4f/providers/types.py:30]() |

**Key Methods**:
- `get_dict()`: Returns dictionary with provider metadata (`name`, `url`, `label`) [g4f/providers/types.py:33-44]()
- `get_parent()`: Returns the parent class name for grouped providers [g4f/providers/types.py:46-48]()

Sources: [g4f/providers/types.py:8-49]()

### AbstractProvider

The `AbstractProvider` class in [g4f/providers/base_provider.py:178-282]() implements introspection utilities:
- `get_parameters()`: Inspects method signatures against `SAFE_PARAMETERS` to generate parameter schemas [g4f/providers/base_provider.py:180-212]().

Sources: [g4f/providers/base_provider.py:178-282]()

### AsyncGeneratorProvider

The standard base class for streaming providers implemented in [g4f/providers/base_provider.py:283-354]():

**Key Methods**:
- `create_completion()`: Converts an async generator to a synchronous generator using `to_sync_generator()` [g4f/providers/base_provider.py:293-305]()
- `create_async_generator()`: Abstract method yielding streaming chunks progressively [g4f/providers/base_provider.py:307-314]()

Sources: [g4f/providers/base_provider.py:283-354](), [g4f/providers/asyncio.py:1-89]()

---

## Provider Mixins

### ProviderModelMixin

Provides model management and resolution logic [g4f/providers/base_provider.py:355-498]():

| Property | Type | Purpose |
|----------|------|---------|
| `default_model` | `str` | Default model when none specified [g4f/providers/base_provider.py:356]() |
| `models` | `list[str]` | List of supported models [g4f/providers/base_provider.py:357]() |
| `model_aliases` | `dict[str, str]` | Model name aliases and mappings [g4f/providers/base_provider.py:358]() |
| `image_models` | `list` | Models supporting image generation [g4f/providers/base_provider.py:360]() |
| `vision_models` | `list` | Models supporting vision/image input [g4f/providers/base_provider.py:361]() |

Sources: [g4f/providers/base_provider.py:355-498]()

### RaiseErrorMixin

Standardizes error handling across providers by mapping HTTP status codes and response bodies to specific `g4f` exceptions [g4f/providers/base_provider.py:499-523]().

**Standardized Error Mapping**:
- `401` -> `MissingAuthError` [g4f/providers/base_provider.py:512-513]()
- `402` -> `PaymentRequiredError` [g4f/providers/base_provider.py:514-515]()
- `403` -> `CloudflareError` if Cloudflare challenge detected [g4f/providers/base_provider.py:516-517]()
- `429` -> `RateLimitError` [g4f/providers/base_provider.py:521-522]()

Sources: [g4f/providers/base_provider.py:499-523]()

---

## Parameter and Capability Mapping

### Parameter Entity Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Config["ConfigurationSchema"]
        Validation["TypeValidation"]
        Docs["APIDocumentation"]
    end

    subgraph "CodeEntitySpace"
        SP["SAFE_PARAMETERS"]
        BP["BASIC_PARAMETERS"]
        PE["PARAMETER_EXAMPLES"]
        GP["AbstractProvider.get_parameters()"]
    end

    Config --- BP
    Validation --- SP
    Docs --- PE
    GP --> SP
    GP --> PE
```
Sources: [g4f/providers/base_provider.py:34-103](), [g4f/providers/base_provider.py:178-225]()

### Model Resolution Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserIntent["UserSelectedModelName"]
        AliasResolution["ModelAliasResolution"]
        ErrorHandling["FallbackAndExceptions"]
    end

    subgraph "CodeEntitySpace"
        GM["ProviderModelMixin.get_model()"]
        DefaultModel["ProviderModelMixin.default_model"]
        ModelAliases["ProviderModelMixin.model_aliases"]
        GetModels["ProviderModelMixin.get_models()"]
        NotFound["ModelNotFoundError"]
    end

    UserIntent --> GM
    GM --> DefaultModel
    GM --> ModelAliases
    GM --> GetModels
    GetModels --> NotFound
    AliasResolution --- ModelAliases
    ErrorHandling --- NotFound
```
Sources: [g4f/providers/base_provider.py:355-498](), [g4f/errors.py:25-28]()

---

# Page: Model Name Normalization

# Model Name Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)

</details>



Model name normalization is the process of converting various model name formats from different providers into consistent, canonical identifiers. This system enables users to refer to models using short, memorable aliases while the `g4f` system internally manages the provider-specific naming conventions, string cleaning, and registry lookups.

---

## Overview

Different AI providers use inconsistent naming conventions for the same underlying models. For example, a Llama-based model might be named `meta-llama/Llama-3-70B-Instruct` on one provider and simply `llama-3.70b` on another.

The normalization system solves this by:
1.  **Cleaning model and provider names** to remove provider-specific prefixes, case discrepancies, and formatting artifacts.
2.  **Mapping aliases** to canonical model names via a centralized registry.
3.  **Resolving user input** to the appropriate `Model` object which contains the routing logic (`best_provider`).

Sources: [g4f/models.py:9-31](), [g4f/models.py:71-86](), [g4f/Provider/__init__.py:119-144]()

---

## The ModelRegistry & Alias Resolution

### Purpose

The `ModelRegistry` acts as a centralized lookup table for automatic model discovery [g4f/models.py:10-15](). It maintains a primary dictionary mapping canonical names to `Model` instances and a secondary dictionary mapping alternative aliases to canonical names [g4f/models.py:13-14]().

### Data Flow: Name to Model Object

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User String: 'gpt-4o'"]
    end

    subgraph "Code Entity Space: ModelRegistry"
        RegistryGet["ModelRegistry.get(name)"]
        ModelsDict["_models: Dict[str, Model]"]
        AliasesDict["_aliases: Dict[str, str]"]
    end

    subgraph "Code Entity Space: Models"
        GPT4O["gpt_4o: VisionModel"]
    end

    Input --> RegistryGet
    RegistryGet --> ModelsDict
    RegistryGet --> AliasesDict
    AliasesDict -- "Resolves to 'gpt-4o'" --> ModelsDict
    ModelsDict -- "Returns Object" --> GPT4O
```

### Registry Implementation

The `ModelRegistry` exposes class methods for registration and retrieval [g4f/models.py:16-32]():
- `register(model, aliases)`: Registers a model instance and populates `_aliases` for each provided alias string [g4f/models.py:17-23]().
- `get(name)`: Checks `_models` first; if the name is not found directly, it queries `_aliases` to resolve the canonical name before returning the `Model` object [g4f/models.py:26-32]().

Sources: [g4f/models.py:10-33]()

---

## Model Aliases and Registration

### Architecture

The alias and registration framework is tied directly to the `Model` dataclass lifecycle [g4f/models.py:71-95](). 

```mermaid
graph TB
    subgraph "Code Entity Space: Model Classes"
        BaseModel["Model (class)"]
        VisionModel["VisionModel (class)"]
        AudioModel["AudioModel (class)"]
        ImageModel["ImageModel (class)"]
    end
    
    subgraph "Initialization Flow"
        Init["__init__(name, base_provider, ...)"]
        PostInit["__post_init__()"]
        RegCall["ModelRegistry.register(self)"]
    end
    
    subgraph "Storage"
        Registry["ModelRegistry._models"]
    end
    
    VisionModel -- "inherits" --> BaseModel
    AudioModel -- "inherits" --> BaseModel
    ImageModel -- "inherits" --> BaseModel
    BaseModel --> Init
    Init --> PostInit
    PostInit --> RegCall
    RegCall --> Registry
```

### Automatic Registration
When any `Model` (or subclass like `VisionModel`, `AudioModel`, `ImageModel`, `VideoModel`) is instantiated, its `__post_init__` method automatically invokes `ModelRegistry.register(self)` [g4f/models.py:91-95](). This guarantees that all models defined as global constants are instantly available to the registry without explicit registration boilerplate.

Sources: [g4f/models.py:71-117]()

---

## Provider Name Standardization & `ProviderLoader`

Beyond model identifiers, provider names undergo strict normalization. The `ProviderLoader.from_name` method processes incoming provider name strings by normalizing casing, hyphens, and underscores to match internal implementations [g4f/Provider/__init__.py:119-144]().

```mermaid
graph TD
    subgraph "Input Space"
        PName["Provider String: 'api-airforce'"]
    end

    subgraph "Code Entity Space: ProviderLoader"
        Resolve["ProviderLoader.from_name(name)"]
        Normalize["norm_name = name.lower().replace('-', '').replace('_', '')"]
        LoadMap["_load(actual_name)"]
    end

    subgraph "Code Entity Space: Providers"
        AirforceClass["Airforce (class)"]
    end

    PName --> Resolve
    Resolve --> Normalize
    Normalize --> LoadMap
    LoadMap -- "returns" --> AirforceClass
```

The normalization logic strips formatting discrepancies (`-` and `_`) and maps variations (such as `"ApiAirforce"` or `"Airforce"`) to their exact module counterpart [g4f/Provider/__init__.py:124-142](). Furthermore, automated discovery routines clean model strings retrieved from external providers using helper transformations before registering them into `any_provider.py` mapping tables [g4f/providers/any_provider.py:194-200]().

Sources: [g4f/Provider/__init__.py:119-144](), [g4f/providers/any_provider.py:193-204]()

---

## Normalization and Provider Selection

### Provider-Level Resolution

Once a model name is successfully mapped to a `Model` instance, request routing relies on the `best_provider` attribute [g4f/models.py:72-84](). The `best_provider` typically wraps multiple failover options inside an `IterListProvider` [g4f/models.py:122-139]().

| Model Name | Primary Provider Group (`best_provider`) | Source |
| :--- | :--- | :--- |
| `gpt-4` | `IterListProvider(["CopilotApp", "Yqcloud", "OpenaiChat"])` | [g4f/models.py:170-174]() |
| `gpt-4o` | `IterListProvider(["CopilotApp", "OpenaiChat"])` | [g4f/models.py:177-181]() |
| `o1` | `IterListProvider(["OpenaiAccount"])` | [g4f/models.py:195-197]() |
| `dall-e-3` | `IterListProvider(["OpenaiAccount", "MicrosoftDesigner", "BingCreateImages"])` | [g4f/models.py:248-251]() |

Sources: [g4f/models.py:119-251]()

---

## Validation and Maintenance

The model normalization and registry subsystem includes built-in inspection methods to verify data integrity across releases:

1.  **`list_models_by_provider(provider_name)`**: Inspects all registered entries and filters models whose `best_provider` string matches the target provider [g4f/models.py:46-52]().
2.  **`validate_all_models()`**: Iterates through the entire `_models` dictionary to flag configuration anomalies, such as empty names, missing base providers, or unassigned `best_provider` objects [g4f/models.py:55-68]().

Sources: [g4f/models.py:46-68]()

---

# Page: Provider Implementations

# Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Pollinations.py](g4f/Provider/Pollinations.py)
- [g4f/Provider/Qwen.py](g4f/Provider/Qwen.py)
- [g4f/Provider/local/Ollama.py](g4f/Provider/local/Ollama.py)
- [g4f/Provider/needs_auth/Azure.py](g4f/Provider/needs_auth/Azure.py)
- [g4f/Provider/needs_auth/GeminiPro.py](g4f/Provider/needs_auth/GeminiPro.py)
- [g4f/Provider/needs_auth/Groq.py](g4f/Provider/needs_auth/Groq.py)
- [g4f/Provider/needs_auth/Nvidia.py](g4f/Provider/needs_auth/Nvidia.py)
- [g4f/Provider/needs_auth/OpenRouter.py](g4f/Provider/needs_auth/OpenRouter.py)
- [g4f/Provider/needs_auth/OpenaiAccount.py](g4f/Provider/needs_auth/OpenaiAccount.py)

</details>



This document covers the implementation details of individual providers in the g4f system. Providers are the core components that interface with various AI service backends (OpenAI, Google, Microsoft, local models, etc.) to generate responses. Each provider implements a standard interface while handling service-specific authentication, request formatting, and response parsing.

For information about the provider selection mechanism and failover logic, see [Provider Selection & AnyProvider](#7.2). For authentication management, see [Authentication & Session Management](#9).

## Provider Architecture

The g4f provider system is built on a multi-tier class hierarchy that provides increasing levels of abstraction and functionality.

```mermaid
graph TB
    BaseProvider["BaseProvider"]
    AbstractProvider["AbstractProvider"]
    AsyncProvider["AsyncProvider"]
    AsyncGeneratorProvider["AsyncGeneratorProvider"]
    ProviderModelMixin["ProviderModelMixin"]
    RaiseErrorMixin["RaiseErrorMixin"]
    
    BaseProvider --> AbstractProvider
    AbstractProvider --> AsyncProvider
    AbstractProvider --> AsyncGeneratorProvider
    AsyncGeneratorProvider --> ProviderModelMixin
    AsyncGeneratorProvider --> RaiseErrorMixin
    
    OpenaiTemplate["OpenaiTemplate"]
    ProviderModelMixin --> OpenaiTemplate
    RaiseErrorMixin --> OpenaiTemplate
    
    ConcreteProviders["Azure, Groq, Nvidia, GeminiPro, OpenRouter, Ollama"]
    OpenaiTemplate --> ConcreteProviders
    
    SpecializedProviders["OpenaiAccount, Copilot, Pollinations, Qwen"]
    AsyncGeneratorProvider --> SpecializedProviders
```

**Sources:** [g4f/providers/types.py:3-6](), [g4f/providers/base_provider.py:5-15](), [g4f/providers/base_provider.py:105-108](), [g4f/Provider/template/OpenaiTemplate.py:18-34]()

The hierarchy consists of:
1. **`BaseProvider`**: Minimal interface defining `working`, `needs_auth`, and metadata attributes [g4f/providers/types.py:3-6]().
2. **`AsyncProvider`**: Implements asynchronous execution via `create_async()` [g4f/providers/base_provider.py:5-15]().
3. **`AsyncGeneratorProvider`**: The primary base for streaming providers, implementing synchronous completion handling [g4f/providers/base_provider.py:105-108]().
4. **`ProviderModelMixin`**: Adds standardized model discovery and listing capabilities [g4f/Provider/template/OpenaiTemplate.py:18-18]().

---

## Provider Implementation Patterns

### OpenaiTemplate System
The `OpenaiTemplate` class is a reusable base for any provider that follows the OpenAI API specification (`v1/chat/completions`). It handles SSE streaming, API key validation, and model discovery automatically [g4f/Provider/template/OpenaiTemplate.py:18-180](). Providers like `Groq`, `Nvidia`, `GeminiPro`, and `OpenRouter` inherit from `OpenaiTemplate` [g4f/Provider/needs_auth/Groq.py:6-6](), [g4f/Provider/needs_auth/Nvidia.py:6-6](), [g4f/Provider/needs_auth/GeminiPro.py:6-6](), [g4f/Provider/needs_auth/OpenRouter.py:6-6]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        Template["OpenaiTemplate"]
        BaseURL["base_url"]
        AuthMethod["test_api_key()"]
        DiscoveryMethod["get_models()"]
        GeneratorMethod["create_async_generator()"]
    end

    subgraph "Natural Language Space"
        Service["AI Service Provider"]
        Endpoint["API Endpoint"]
        Key["API Key"]
        Models["Available Models"]
    end

    Service --- Template
    Endpoint --- BaseURL
    Key --- AuthMethod
    Models --- DiscoveryMethod
    GeneratorMethod --- Endpoint
```

**Sources:** [g4f/Provider/template/OpenaiTemplate.py:18-180]()

### Complex & Direct Implementations
Advanced providers bypass `OpenaiTemplate` to implement complex authentication flows, OSS multi-part signatures, webhooks, or browser automation. For instance, `Qwen` handles custom signature calculations via `get_oss_headers()` [g4f/Provider/Qwen.py:58-117](), `OpenaiAccount` handles session parsing from HAR captures and proofs-of-work [g4f/Provider/needs_auth/OpenaiAccount.py:55-76](), and `Pollinations` supports dynamic endpoints and multimodal content generation [g4f/Provider/Pollinations.py:39-61]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        QwenCls["Qwen"]
        QwenAuth["cached_auth / QwenAuth"]
        OssHeaders["get_oss_headers()"]
        AccountCls["OpenaiAccount"]
        HarLoader["_read_har() / _read_cdp()"]
        PollinationsCls["Pollinations"]
    end

    subgraph "Natural Language Space"
        QwenBackend["Qwen Web Interface & OSS Uploads"]
        OpenaiChatBackend["ChatGPT HAR Session / CDP Automation"]
        PollinationsBackend["Pollinations AI Multi-modal Router"]
    end

    QwenCls --- QwenBackend
    QwenAuth --- QwenBackend
    OssHeaders --- QwenBackend
    AccountCls --- OpenaiChatBackend
    HarLoader --- OpenaiChatBackend
    PollinationsCls --- PollinationsBackend
```

**Sources:** [g4f/Provider/Qwen.py:22-117](), [g4f/Provider/needs_auth/OpenaiAccount.py:55-164](), [g4f/Provider/Pollinations.py:39-61]()

---

## Detailed Provider Guides

For specific implementation details, refer to the following child pages:

- **[OpenaiTemplate System](#8.1)** — The reusable OpenAI-compatible API template base class [g4f/Provider/template/OpenaiTemplate.py:18-180]().
- **[OpenAI-Compatible Providers](#8.2)** — Providers using `OpenaiTemplate`: `Azure`, `GeminiPro`, `OpenRouter`, `Groq`, `Nvidia`, `Cerebras`, `Anthropic`, `Together`, `xAI` and extra providers [g4f/Provider/needs_auth/Azure.py:15-15](), [g4f/Provider/needs_auth/Groq.py:6-6](), [g4f/Provider/needs_auth/Nvidia.py:6-6]().
- **[Google Gemini Provider](#8.3)** — Gemini provider implementation with cookie rotation and token management, plus `GeminiCLI` and `Antigravity`.
- **[Microsoft Copilot Provider](#8.4)** — Copilot WebSocket-based provider with session management, plus GitHub Copilot providers.
- **[OpenAI ChatGPT Provider](#8.5)** — `OpenaiAccount` provider with HAR file auth, proof-of-work, and Arkose handling [g4f/Provider/needs_auth/OpenaiAccount.py:55-76]().
- **[Pollinations AI Provider](#8.6)** — `Pollinations` provider for text, audio, and image generation [g4f/Provider/Pollinations.py:39-47]().
- **[Yupp, Qwen, and LMArena Providers](#8.7)** — Providers with account rotation, OAuth2 flows, and complex authentication (`Qwen`, `QwenCode`, `Arena`) [g4f/Provider/Qwen.py:223-226]().
- **[Free & Public Providers](#8.8)** — Providers that don't require authentication: `DDG`, `DeepInfra`, `Cloudflare`, `Yqcloud`, `TeachAnything`, `Perplexity`, etc.
- **[Account Management & Rotation](#8.9)** — Account rotation systems, shared token managers, error tracking, cooldowns, and rate limit handling.
- **[Provider Helpers & Utilities](#8.10)** — Common utilities: proof-of-work, token generation, request helpers, typing and error definitions.
- **[Creating Custom Providers](#8.11)** — Guide for implementing new provider integrations, Custom/APIRoute providers and the `create_provider` tool.
- **[Local Inference Providers](#8.12)** — `Ollama` [g4f/Provider/local/Ollama.py:18-18](), `g4f.locals` and other local model providers.
- **[HuggingFace Providers](#8.13)** — HuggingFace Space and Inference API providers.
- **[Search & Audio Providers](#8.14)** — Google AI Mode, Google Search, DDGS, BraveSearch search providers and audio/media providers (`EdgeTTS`, `gTTS`, `MarkItDown`).

**Sources:** [g4f/Provider/template/OpenaiTemplate.py:18-180](), [g4f/Provider/needs_auth/Azure.py:15-34](), [g4f/Provider/local/Ollama.py:18-28](), [g4f/Provider/Pollinations.py:39-61](), [g4f/Provider/Qwen.py:223-226]()

---

# Page: OpenaiTemplate System

# OpenaiTemplate System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/template/OpenaiTemplate.py](g4f/Provider/template/OpenaiTemplate.py)
- [g4f/api/__init__.py](g4f/api/__init__.py)
- [g4f/gui/server/api.py](g4f/gui/server/api.py)
- [g4f/gui/server/backend_api.py](g4f/gui/server/backend_api.py)
- [g4f/providers/base_provider.py](g4f/providers/base_provider.py)

</details>



The `OpenaiTemplate` class is a reusable base implementation for providers that communicate with OpenAI-compatible APIs. It abstracts the complete request/response lifecycle including authentication, model discovery, media processing, and streaming responses. This template significantly reduces the implementation effort for integrating new providers that follow the OpenAI API specification.

For information about other provider patterns and base classes, see [Provider Base Classes (7.4)]().

## Purpose

`OpenaiTemplate` eliminates boilerplate code for providers that expose OpenAI-compatible endpoints. It handles:

- **Model Discovery**: Automatic fetching and classification from `/models` endpoints. [g4f/Provider/template/OpenaiTemplate.py:114-167]()
- **Authentication**: Bearer token and API key management via `AuthManager`. [g4f/Provider/template/OpenaiTemplate.py:45-48](), [g4f/Provider/template/OpenaiTemplate.py:90]()
- **Quota & Health Checks**: Built-in verification via `/models` or custom quota URLs. [g4f/Provider/template/OpenaiTemplate.py:43-84]()
- **API Key Testing**: Validating credentials through minimal trial completions. [g4f/Provider/template/OpenaiTemplate.py:86-103]()
- **Error Handling**: Standardized error detection and reporting via `RaiseErrorMixin`. [g4f/Provider/template/OpenaiTemplate.py:19]()

Over 20 providers in the g4f ecosystem use this template, including Azure, GeminiPro, OpenRouter, Groq, and Nvidia.

Sources: [g4f/Provider/template/OpenaiTemplate.py:19-41](), [g4f/Provider/template/OpenaiTemplate.py:43-167]()

## Class Structure

### OpenaiTemplate Inheritance

```mermaid
graph TB
    subgraph "Base Provider System"
        AsyncGeneratorProvider["AsyncGeneratorProvider"]
        ProviderModelMixin["ProviderModelMixin"]
        RaiseErrorMixin["RaiseErrorMixin"]
    end
    
    subgraph "OpenaiTemplate Layer"
        OpenaiTemplate["OpenaiTemplate"]
    end
    
    AsyncGeneratorProvider --> OpenaiTemplate
    ProviderModelMixin --> OpenaiTemplate
    RaiseErrorMixin --> OpenaiTemplate
```

The `OpenaiTemplate` class combines three mixins to provide:
- **AsyncGeneratorProvider**: Streaming response generation via `create_async_generator()`. [g4f/Provider/template/OpenaiTemplate.py:19]()
- **ProviderModelMixin**: Model management, validation, and alias resolution via `get_models()`. [g4f/Provider/template/OpenaiTemplate.py:19](), [g4f/Provider/template/OpenaiTemplate.py:114-167]()
- **RaiseErrorMixin**: Standardized error handling. [g4f/Provider/template/OpenaiTemplate.py:19]()

Sources: [g4f/Provider/template/OpenaiTemplate.py:19-41]()

### Class Attributes

The template exposes the following configuration attributes:

| Attribute | Type | Purpose | Default |
|-----------|------|---------|---------|
| `base_url` | str | Base URL for API (e.g., `https://api.openai.com/v1`) | `""` |
| `backup_url` | str | Secondary URL if primary is down | `None` |
| `api_key` | str | Default API key | `None` |
| `api_endpoint` | str | Override chat completions endpoint | `None` |
| `ssl` | bool\|None | SSL verification setting | `None` |
| `supports_message_history` | bool | Multi-turn conversation support | `True` |
| `supports_system_message` | bool | System message support | `True` |
| `default_model` | str | Default model name | `""` |
| `fallback_models` | list[str] | Fallback models if API fails | `[]` |
| `sort_models` | bool | Sort models alphabetically | `True` |
| `models_needs_auth` | bool | Model discovery requires API key | `False` |
| `use_model_names` | bool | Use `name` field vs. `id` field | `False` |
| `add_user` | bool | Include `user` field in requests | `True` |
| `use_image_size` | bool | Format size as `"512x512"` string | `False` |
| `max_tokens` | int | Default max_tokens value | `None` |
| `supports_native_tools` | bool | Supports OpenAI-style tool calls | `True` |

Sources: [g4f/Provider/template/OpenaiTemplate.py:19-41]()

## Model Discovery & Health Checks

The `get_models()` class method fetches available models from the provider's `/models` endpoint, and utility methods like `get_health()` and `get_quota()` evaluate account/service status.

### Discovery & Health Logic Flow

```mermaid
sequenceDiagram
    participant Caller
    participant get_models as "OpenaiTemplate.get_models()"
    participant API as "GET {base_url}/models"
    participant AuthManager as "AuthManager.load_api_key()"
    
    Caller->>get_models: "api_key=None, base_url=None"
    
    alt "Models Already Cached"
        get_models-->>Caller: "return cls.models"
    else "Fetch from API"
        opt "No api_key provided"
            get_models->>AuthManager: "Load key for cls"
            AuthManager-->>get_models: "api_key"
        end
        
        get_models->>API: "GET /models with Bearer Auth"
        API-->>get_models: "JSON response"
        
        get_models->>get_models: "Parse data and models list"
        get_models-->>Caller: "return cls.models"
    end
```

The methods perform the following operations:

1. **API Key Resolution**: Use provided `api_key` parameter, fall back to `cls.api_key`, or load via `AuthManager`. [g4f/Provider/template/OpenaiTemplate.py:45-48](), [g4f/Provider/template/OpenaiTemplate.py:117-129]()
2. **Quota Verification**: `get_quota()` verifies account balance or limits against the provider's quota endpoint or `/models`. [g4f/Provider/template/OpenaiTemplate.py:43-56]()
3. **Health Probing**: `get_health()` checks availability through dedicated health URLs or by probing model endpoints. [g4f/Provider/template/OpenaiTemplate.py:58-84]()
4. **API Key Testing**: `test_api_key()` posts a minimal completion to check credential validity. [g4f/Provider/template/OpenaiTemplate.py:86-103]()

Sources: [g4f/Provider/template/OpenaiTemplate.py:43-167]()

---

# Page: OpenAI-Compatible Providers

# OpenAI-Compatible Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/test_cdp_parallel.py](etc/unittest/test_cdp_parallel.py)
- [g4f/Provider/Pollinations.py](g4f/Provider/Pollinations.py)
- [g4f/Provider/Qwen.py](g4f/Provider/Qwen.py)
- [g4f/Provider/extra/AIBadgr.py](g4f/Provider/extra/AIBadgr.py)
- [g4f/Provider/extra/CheaperInference.py](g4f/Provider/extra/CheaperInference.py)
- [g4f/Provider/extra/GithubCopilotAPI.py](g4f/Provider/extra/GithubCopilotAPI.py)
- [g4f/Provider/extra/OpenaiAPI.py](g4f/Provider/extra/OpenaiAPI.py)
- [g4f/Provider/extra/PerplexityApi.py](g4f/Provider/extra/PerplexityApi.py)
- [g4f/Provider/extra/Replicate.py](g4f/Provider/extra/Replicate.py)
- [g4f/Provider/extra/ThebApi.py](g4f/Provider/extra/ThebApi.py)
- [g4f/Provider/extra/Together.py](g4f/Provider/extra/Together.py)
- [g4f/Provider/extra/__ini__.py](g4f/Provider/extra/__ini__.py)
- [g4f/Provider/extra/xAI.py](g4f/Provider/extra/xAI.py)
- [g4f/Provider/local/Ollama.py](g4f/Provider/local/Ollama.py)
- [g4f/Provider/needs_auth/Anthropic.py](g4f/Provider/needs_auth/Anthropic.py)
- [g4f/Provider/needs_auth/Azure.py](g4f/Provider/needs_auth/Azure.py)
- [g4f/Provider/needs_auth/BingCreateImages.py](g4f/Provider/needs_auth/BingCreateImages.py)
- [g4f/Provider/needs_auth/BlackboxPro.py](g4f/Provider/needs_auth/BlackboxPro.py)
- [g4f/Provider/needs_auth/Cerebras.py](g4f/Provider/needs_auth/Cerebras.py)
- [g4f/Provider/needs_auth/Claude.py](g4f/Provider/needs_auth/Claude.py)
- [g4f/Provider/needs_auth/GeminiPro.py](g4f/Provider/needs_auth/GeminiPro.py)
- [g4f/Provider/needs_auth/GithubCopilot.py](g4f/Provider/needs_auth/GithubCopilot.py)
- [g4f/Provider/needs_auth/Groq.py](g4f/Provider/needs_auth/Groq.py)
- [g4f/Provider/needs_auth/Nvidia.py](g4f/Provider/needs_auth/Nvidia.py)
- [g4f/Provider/needs_auth/OpenRouter.py](g4f/Provider/needs_auth/OpenRouter.py)
- [g4f/Provider/needs_auth/OpenaiAccount.py](g4f/Provider/needs_auth/OpenaiAccount.py)
- [g4f/Provider/needs_auth/WhiteRabbitNeo.py](g4f/Provider/needs_auth/WhiteRabbitNeo.py)
- [g4f/Provider/needs_auth/You.py](g4f/Provider/needs_auth/You.py)
- [g4f/requests/cdp_browser.py](g4f/requests/cdp_browser.py)

</details>



## Purpose and Scope

This page documents providers that implement OpenAI-compatible APIs using the `OpenaiTemplate` base class and the `extra/` provider set. The `OpenaiTemplate` system provides a reusable implementation for providers that follow OpenAI's HTTP API conventions (request/response format, SSE streaming, endpoint structure), eliminating code duplication across services such as Azure, GeminiPro, OpenRouter, Groq, Nvidia, Cerebras, Anthropic, Together, and xAI.

For provider base classes and interfaces, see [7.4. Provider Base Classes](). For provider selection and routing, see [7.2. Provider Selection & AnyProvider](). For authentication mechanisms, see [9.1. Authentication Overview]().

Sources: `[g4f/Provider/needs_auth/Azure.py:15]()`, `[g4f/Provider/needs_auth/GeminiPro.py:6]()`, `[g4f/Provider/needs_auth/OpenRouter.py:6-16]()`, `[g4f/Provider/needs_auth/Groq.py:7]()`, `[g4f/Provider/needs_auth/Nvidia.py:6]()`, `[g4f/Provider/needs_auth/Cerebras.py:11]()`

## OpenaiTemplate Architecture

The `OpenaiTemplate` class extends `AsyncGeneratorProvider` and `ProviderModelMixin` to provide a complete implementation for OpenAI-compatible APIs.

### Class Hierarchy

Title: "OpenaiTemplate Subclass Hierarchy"
```mermaid
classDiagram
    class AsyncGeneratorProvider {
        <<abstract>>
        +create_async_generator()* AsyncResult
    }
    
    class ProviderModelMixin {
        +models: list
        +default_model: str
        +model_aliases: dict
        +image_models: list
        +vision_models: list
        +get_models()
        +get_model()
    }
    
    class OpenaiTemplate {
        +base_url: str
        +backup_url: str
        +api_key: str
        +api_endpoint: str
        +get_models()
        +create_async_generator()
    }
    
    class Azure {
        +routes: dict
        +api_keys: dict
        +get_models()
        +create_async_generator()
    }
    
    class GeminiPro {
        +base_url: str
        +backup_url: str
    }
    
    class OpenRouter {
        +base_url: str
        +needs_auth: bool
    }
    
    class OpenRouterFree {
        +get_models()
    }
    
    class Groq {
        +base_url: str
        +model_aliases: dict
    }
    
    class Nvidia {
        +base_url: str
        +add_user: bool
    }
    
    class Cerebras {
        +get_models()
        +create_async_generator()
    }

    class Anthropic {
        +base_url: str
    }

    class Together {
        +base_url: str
    }

    class xAI {
        +base_url: str
    }

    AsyncGeneratorProvider <|-- OpenaiTemplate
    ProviderModelMixin <|-- OpenaiTemplate
    
    OpenaiTemplate <|-- Azure
    OpenaiTemplate <|-- GeminiPro
    OpenaiTemplate <|-- OpenRouter
    OpenRouter <|-- OpenRouterFree
    OpenaiTemplate <|-- Groq
    OpenaiTemplate <|-- Nvidia
    OpenaiTemplate <|-- Cerebras
    OpenaiTemplate <|-- Anthropic
    OpenaiTemplate <|-- Together
    OpenaiTemplate <|-- xAI
```

Sources: `[g4f/Provider/needs_auth/Azure.py:15]`, `[g4f/Provider/needs_auth/GeminiPro.py:6]`, `[g4f/Provider/needs_auth/OpenRouter.py:6-16]`, `[g4f/Provider/needs_auth/Groq.py:7]`, `[g4f/Provider/needs_auth/Nvidia.py:6]`, `[g4f/Provider/needs_auth/Cerebras.py:11]()`

### Core Configuration Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `base_url` | `str` | `""` | Primary API endpoint |
| `backup_url` | `str` | `None` | Fallback endpoint (e.g., g4f's reverse-proxy) |
| `api_key` | `str` | `None` | Provider's API key |
| `api_endpoint` | `str` | `None` | Custom endpoint override |
| `needs_auth` | `bool` | `False` | Whether the provider requires an API key |
| `models_needs_auth` | `bool` | `False` | Whether model discovery requires authentication |
| `model_aliases` | `dict` | `{}` | Mapping of user-friendly names to provider names |
| `default_model` | `str` | `None` | Model used if none is specified |

Sources: `[g4f/Provider/needs_auth/Azure.py:18-32]`, `[g4f/Provider/needs_auth/GeminiPro.py:6-16]`, `[g4f/Provider/needs_auth/OpenRouter.py:6-14]`, `[g4f/Provider/needs_auth/Groq.py:6-12]`, `[g4f/Provider/needs_auth/Nvidia.py:6-13]()`

## Request Processing Pipeline & Data Flow

This section maps natural language service requests to the underlying Python classes and execution methods in the codebase (`Code Entity Space`).

Title: "Natural Language to Code Entity Mapping for OpenAI-Compatible Providers"
```mermaid
flowchart TD
    NL1["User requests Azure model chat"] --> CE1["Azure.create_async_generator() in g4f/Provider/needs_auth/Azure.py"]
    NL2["User requests Gemini Pro generation"] --> CE2["GeminiPro.create_async_generator() inherited from OpenaiTemplate"]
    NL3["User requests Cerebras inference"] --> CE3["Cerebras.create_async_generator() in g4f/Provider/needs_auth/Cerebras.py"]
    NL4["User requests Together / xAI / Nvidia"] --> CE4["OpenaiTemplate.create_async_generator() base implementation"]
    
    CE1 --> StreamSession["StreamSession execution in g4f/requests/"]
    CE2 --> StreamSession
    CE3 --> StreamSession
    CE4 --> StreamSession
    
    StreamSession --> API["External OpenAI-Compatible Endpoint"]
```

Sources: `[g4f/Provider/needs_auth/Azure.py:59-152]`, `[g4f/Provider/needs_auth/Cerebras.py:31-60]`, `[g4f/Provider/template/OpenaiTemplate.py]()`

### Text Completion Flow

Title: "OpenaiTemplate Stream Processing Flow"
```mermaid
sequenceDiagram
    participant Client
    participant Subclass as "Azure / Cerebras / OpenRouter"
    participant OpenaiTemplate as "OpenaiTemplate Base"
    participant StreamSession
    participant ExternalAPI as "OpenAI-Compatible API"
    
    Client->>Subclass: "create_async_generator(model, messages, ...)"
    Subclass->>Subclass: "Resolve model aliases, routes, or auth"
    Subclass->>OpenaiTemplate: "super().create_async_generator()"
    
    OpenaiTemplate->>StreamSession: "POST {api_endpoint}"
    StreamSession->>ExternalAPI: "HTTP POST /chat/completions"
    
    ExternalAPI-->>StreamSession: "SSE stream or JSON response"
    
    alt "Content-Type: application/json"
        StreamSession->>Client: "yield full content / chunks"
    else "Content-Type: text/event-stream"
        loop "SSE chunks"
            StreamSession->>Client: "yield content deltas / reasoning"
        end
    end
```

Sources: `[g4f/Provider/needs_auth/Azure.py:142-151]`, `[g4f/Provider/needs_auth/Cerebras.py:50-60]()`

## Specialized Provider Implementations

### Azure
Azure extends `OpenaiTemplate` and manages deployment routing and keys via environment variables (`AZURE_ROUTES`, `AZURE_API_KEYS`) [g4f/Provider/needs_auth/Azure.py:15-56](). It also supports specialized image generation and editing endpoints when `/images/` is detected in the endpoint URL [g4f/Provider/needs_auth/Azure.py:87-134]().

Title: "Azure Provider Request Routing Architecture"
```mermaid
flowchart TD
    Start["Azure.create_async_generator()"]
    CheckRoutes{"cls.routes loaded?"}
    FetchRoutes["Azure.get_models() → parse AZURE_ROUTES"]
    GetEndpoint["api_endpoint = cls.routes.get(model)"]
    CheckImage{"'/images/' in api_endpoint?"}
    ImageFlow["Process image generations or edits via FormData"]
    TextFlow["super().create_async_generator()"]
    
    Start --> CheckRoutes
    CheckRoutes -->|"No"| FetchRoutes
    FetchRoutes --> GetEndpoint
    CheckRoutes -->|"Yes"| GetEndpoint
    GetEndpoint --> CheckImage
    CheckImage -->|"Yes"| ImageFlow
    CheckImage -->|"No"| TextFlow
```

Sources: `[g4f/Provider/needs_auth/Azure.py:35-152]()`

### Cerebras
`Cerebras` extends `OpenaiTemplate` [g4f/Provider/needs_auth/Cerebras.py:11](). If an `api_key` is not explicitly provided, it retrieves browser cookies for `.cerebras.ai` and fetches a `demoApiKey` from `https://inference.cerebras.ai/api/auth/session` before invoking `super().create_async_generator()` [g4f/Provider/needs_auth/Cerebras.py:39-60]().

### OpenRouter & OpenRouterFree
`OpenRouter` defines `base_url = "https://openrouter.ai/api/v1"` [g4f/Provider/needs_auth/OpenRouter.py:10](). `OpenRouterFree` inherits from `OpenRouter` and overrides `get_models()` to filter models ending in `:free` or `/free` and creates corresponding aliases [g4f/Provider/needs_auth/OpenRouter.py:16-34]().

### Groq, Nvidia, Anthropic, Together, and xAI
These providers inherit directly from `OpenaiTemplate` with pre-configured `base_url` values pointing to their respective OpenAI-compatible endpoints:
- **Groq**: `https://api.groq.com/openai/v1` [g4f/Provider/needs_auth/Groq.py:9]()
- **Nvidia**: `https://integrate.api.nvidia.com/v1` [g4f/Provider/needs_auth/Nvidia.py:7]()
- **GeminiPro**: `https://generativelanguage.googleapis.com/v1beta/openai` [g4f/Provider/needs_auth/GeminiPro.py:10]()

### Extra Provider Set (`extra/`)
The `extra/` package contains additional OpenAI-compatible providers such as `OpenaiAPI`, `PerplexityApi`, `ThebApi`, `Replicate`, `GithubCopilotAPI`, and `CheaperInference`. These wrap alternative aggregators or direct APIs using template inheritance or customized payload formatting while adhering to the standard generator pattern.

Sources: `[g4f/Provider/needs_auth/Azure.py:15-152]`, `[g4f/Provider/needs_auth/Cerebras.py:11-60]`, `[g4f/Provider/needs_auth/OpenRouter.py:6-34]`, `[g4f/Provider/needs_auth/Groq.py:6-17]`, `[g4f/Provider/needs_auth/Nvidia.py:6-13]`, `[g4f/Provider/needs_auth/GeminiPro.py:6-22]()`

## Provider Comparison Table

| Provider | Base URL | Auth Required | Default Model |
|----------|----------|---------------|---------------|
| **Azure** | `https://g4f.space/api/azure` | Yes | (Dynamic via `AZURE_ROUTES`) |
| **GeminiPro** | `https://generativelanguage.googleapis.com/v1beta/openai` | Yes | `models/gemini-2.5-flash` |
| **OpenRouter** | `https://openrouter.ai/api/v1` | Yes | `openrouter/auto` |
| **Groq** | `https://api.groq.com/openai/v1` | Yes | (Dynamic) |
| **Nvidia** | `https://integrate.api.nvidia.com/v1` | Yes | (Dynamic) |
| **Cerebras** | `https://api.cerebras.ai/v1` | Yes / Session | `llama3.1-70b` |

Sources: `[g4f/Provider/needs_auth/Azure.py:18]`, `[g4f/Provider/needs_auth/GeminiPro.py:10]`, `[g4f/Provider/needs_auth/OpenRouter.py:10]`, `[g4f/Provider/needs_auth/Groq.py:9]`, `[g4f/Provider/needs_auth/Nvidia.py:7]`, `[g4f/Provider/needs_auth/Cerebras.py:15-17]()`

---

# Page: Google Gemini Provider

# Google Gemini Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/test_gemini.py](etc/unittest/test_gemini.py)
- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/github/GithubCopilot.py](g4f/Provider/github/GithubCopilot.py)
- [g4f/Provider/needs_auth/Antigravity.py](g4f/Provider/needs_auth/Antigravity.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/GeminiCLI.py](g4f/Provider/needs_auth/GeminiCLI.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/needs_auth/gemini_utils.py](g4f/Provider/needs_auth/gemini_utils.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)

</details>



This document describes the `Gemini` provider implementation, which enables access to Google's Gemini AI models through cookie-based authentication, session management, and automated token rotation. It also covers related specialized integrations including `GeminiCLI` and `Antigravity`.

Sources: [g4f/Provider/needs_auth/Gemini.py:1-68](), [g4f/Provider/needs_auth/GeminiCLI.py:1-31](), [g4f/Provider/needs_auth/Antigravity.py:1-13]()

## Overview

The `Gemini` class is located in [g4f/Provider/needs_auth/Gemini.py](). It inherits from `AsyncGeneratorProvider` and `ProviderModelMixin`, requiring authentication via Google cookies to interact with the Gemini web interface API.

Key features include:
- **Cookie-based authentication** using `__Secure-1PSID` and `__Secure-1PSIDTS` tokens [g4f/Provider/needs_auth/Gemini.py:105-112]().
- **Automatic cookie rotation** via `rotate_1psidts()` to refresh time-sensitive tokens in the background utilizing the `RotateCookies` endpoint [g4f/Provider/needs_auth/Gemini.py:106-112]().
- **Multi-modal support** including image uploads, audio synthesis, and YouTube integration [g4f/Provider/needs_auth/Gemini.py:20-31]().
- **Browser automation fallback** using `get_nodriver` for interactive login and session initialization [g4f/Provider/needs_auth/Gemini.py:34]().
- **OAuth-based alternatives** via `GeminiCLI` and `Antigravity` for specialized access [g4f/Provider/needs_auth/GeminiCLI.py:76-88](), [g4f/Provider/needs_auth/Antigravity.py:90-107]().

Sources: [g4f/Provider/needs_auth/Gemini.py:20-68](), [g4f/Provider/needs_auth/GeminiCLI.py:76-88](), [g4f/Provider/needs_auth/Antigravity.py:90-107]()

## Provider Variants

The codebase contains several implementations for accessing Google's Gemini models, each targeting different endpoints or authentication mechanisms.

| Class | Path | Purpose |
|-------|------|---------|
| `Gemini` | [g4f/Provider/needs_auth/Gemini.py]() | Main web-based provider using browser cookies and background rotation. |
| `GeminiCLI` | [g4f/Provider/needs_auth/GeminiCLI.py]() | Uses OAuth2 device flow with PKCE to access CLI-specific quota buckets. |
| `Antigravity` | [g4f/Provider/needs_auth/Antigravity.py]() | Accesses the Code Assist API (`cloudcode-pa`) with support for thinking levels and alternative models like Claude. |

Sources: [g4f/Provider/needs_auth/Gemini.py:45-52](), [g4f/Provider/needs_auth/GeminiCLI.py:28-30](), [g4f/Provider/needs_auth/Antigravity.py:40-44]()

## Authentication System

### Cookie Requirements and Token Extraction

The standard `Gemini` provider requires specific cookies from the `.google.com` domain:

| Component | Description | Source |
|-----------|-------------|--------|
| `__Secure-1PSID` | Primary session identifier [g4f/Provider/needs_auth/Gemini.py:107]() | Browser cookies |
| `__Secure-1PSIDTS` | Time-bound session token (rotated periodically) [g4f/Provider/needs_auth/Gemini.py:108]() | Browser cookies / Rotation API |
| `SAPISID` / `__Secure-1PAPISID` | Used to generate `SAPISIDHASH` headers [g4f/Provider/needs_auth/Gemini.py:168-176]() | Browser cookies |
| `XSRF` / `SNlM0e` | Anti-CSRF token required for POST requests [g4f/Provider/needs_auth/Gemini.py:110]() | Extracted from initial HTML |

Sources: [g4f/Provider/needs_auth/Gemini.py:105-112, 168-176]()

### Authentication Flow

The following diagram illustrates how `Gemini` initializes session cookies via `get_nodriver` or extracts anti-CSRF markers before streaming responses.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant GeminiProvider as "Gemini.create_async_generator"
    participant Nodriver as "get_nodriver"
    participant Google as "gemini.google.com"

    Client->>GeminiProvider: "Request generation"
    alt "Cookies missing"
        GeminiProvider->>Nodriver: "Initialize browser session"
        Nodriver->>Google: "Navigate to gemini.google.com"
        Google-->>Nodriver: "Return authenticated session"
        Nodriver-->>GeminiProvider: "Extract cookies"
    end
    GeminiProvider->>Google: "GET / (fetch SNlM0e token)"
    Google-->>GeminiProvider: "HTML Payload"
    GeminiProvider->>GeminiProvider: "Parse XSRF & headers"
    GeminiProvider-->>Client: "Stream chunks"
```

Sources: [g4f/Provider/needs_auth/Gemini.py:34, 105-112]()

### Automatic Cookie Rotation

To prevent session expiration during long-running tasks, the provider maintains an automated rotation cycle for the `__Secure-1PSIDTS` cookie.

```mermaid
graph TB
    Start["Gemini.start_auto_refresh()"]
    Loop["While True"]
    Rotate["rotate_1psidts()"]
    API["POST accounts.google.com/RotateCookies"]
    Update["Update Cookies"]
    Sleep["asyncio.sleep(METADATA_CACHE_SECONDS)"]

    Start --> Loop
    Loop --> Rotate
    Rotate --> API
    API --> Update
    Update --> Sleep
    Sleep --> Loop
```

The rotation routine executes HTTP requests against `https://accounts.google.com/RotateCookies` to replace expiring session state dynamically.

Sources: [g4f/Provider/needs_auth/Gemini.py:106-112, 119-120]()

## Model Support and Configuration

### Model Registry and Aliases

The provider uses a `models` dictionary to map model names to internal Google mode parameters [g4f/Provider/needs_auth/Gemini.py:125-134]().

| Model Name | Internal Configuration | Source |
|------------|------------------------|--------|
| `gemini-3.6-flash` | `{"mode": 1}` | [g4f/Provider/needs_auth/Gemini.py:128]() |
| `gemini-3.5-flash-lite` | `{"mode": 6}` | [g4f/Provider/needs_auth/Gemini.py:129]() |
| `gemini-3.1-pro` | `{"mode": 3}` | [g4f/Provider/needs_auth/Gemini.py:130]() |

Model aliases and expanded thinking configurations are managed through `MODEL_ALIASES` and `EXPANDED_MODEL_ALIASES` [g4f/Provider/needs_auth/Gemini.py:135-159]().

Sources: [g4f/Provider/needs_auth/Gemini.py:125-159]()

## Request Processing Flow

Requests target the `StreamGenerate` RPC endpoint via POST [g4f/Provider/needs_auth/Gemini.py:89](). Payloads are structured as nested arrays containing model mode specifiers, turn indices, and content parts.

Response chunks are processed iteratively using Google frame parsing utilities to yield `Reasoning`, `ImageResponse`, `YouTubeResponse`, or raw text elements [g4f/Provider/needs_auth/Gemini.py:21-31, 64-67]().

Sources: [g4f/Provider/needs_auth/Gemini.py:21-31, 64-67, 89]()

## Media and File Processing

- **Image Uploads**: Resumable uploads utilize `content-push.googleapis.com` with custom headers (`x-goog-upload-command: start`) [g4f/Provider/needs_auth/Gemini.py:90-104]().
- **Audio Synthesis**: The provider supports audio chunk decoding and synthesis via specialized RPC methods returning `AudioResponse` objects [g4f/Provider/needs_auth/Gemini.py:22]().

Sources: [g4f/Provider/needs_auth/Gemini.py:22, 90-104]()

## Specialized Gemini Providers

### GeminiCLI (OAuth Flow)

The `GeminiCLI` provider implements an OAuth2 PKCE flow [g4f/Provider/needs_auth/GeminiCLI.py:92-97]() combining a local HTTP redirect listener (`GeminiCLIOAuthCallbackHandler`) [g4f/Provider/needs_auth/GeminiCLI.py:136]() and credentials storage under `~/.gemini/oauth_creds.json` [g4f/Provider/needs_auth/GeminiCLI.py:76-77]().

Sources: [g4f/Provider/needs_auth/GeminiCLI.py:76-97, 136]()

### Antigravity (Code Assist)

The `Antigravity` provider connects to Google's Code Assist backend endpoints (`cloudcode-pa.googleapis.com`) [g4f/Provider/needs_auth/Antigravity.py:100-107](). It supports advanced thinking budgets (`thinkingBudget`, `thinkingLevel`), fallback chains across multiple base URLs, and alternative upstream mappings for models like Claude and Gemini [g4f/Provider/needs_auth/Antigravity.py:4-13, 104-107, 160-192]().

Sources: [g4f/Provider/needs_auth/Antigravity.py:4-13, 100-107, 160-192]()

---

# Page: Microsoft Copilot Provider

# Microsoft Copilot Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/github/__init__.py](g4f/Provider/github/__init__.py)
- [g4f/Provider/github/githubOAuth2.py](g4f/Provider/github/githubOAuth2.py)
- [g4f/Provider/github/oauthFlow.py](g4f/Provider/github/oauthFlow.py)
- [g4f/Provider/github/sharedTokenManager.py](g4f/Provider/github/sharedTokenManager.py)
- [g4f/Provider/github/stubs.py](g4f/Provider/github/stubs.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)

</details>



## Purpose and Scope

This document describes the Microsoft Copilot provider implementation within `g4f`, integrating Microsoft's Copilot AI service into the project's provider layer. The provider uses WebSocket-based real-time communication and browser automation to deliver streaming responses from Copilot's various AI models, including standard chat, reasoning (`Think Deeper`), and advanced variants.

The subsystem consists of primary integration classes: `Copilot` for session and WebSocket-driven interactions `[g4f/Provider/Copilot.py:147-177]()`, `CopilotSession` for browser-managed session interactions `[g4f/Provider/CopilotSession.py:147-178]`, and `CopilotAccount` for authenticated variants `[g4f/Provider/needs_auth/CopilotAccount.py:6-17]()`.

Sources: `[g4f/Provider/Copilot.py:147-177]()`, `[g4f/Provider/CopilotSession.py:147-178]()`, `[g4f/Provider/needs_auth/CopilotAccount.py:6-17]()`

---

## Provider Class Hierarchy

The Copilot provider extends asynchronous generator providers and incorporates model mixing for robust name aliasing and model selection.

```mermaid
classDiagram
    class AsyncGeneratorProvider {
        <<abstract>>
        +create_async_generator()* AsyncResult
    }
    
    class ProviderModelMixin {
        <<mixin>>
        +models: list
        +default_model: str
        +model_aliases: dict
    }
    
    class Copilot {
        +label: str
        +url: str
        +working: bool
        +use_nodriver: bool
        +needs_auth: bool
        +create_async_generator() AsyncResult
    }
    
    class CopilotSession {
        +parent: str
        +label: str
        +working: bool
        +create_async_generator() AsyncResult
    }
    
    class CopilotAccount {
        +needs_auth: bool
        +use_nodriver: bool
        +parent: str
    }
    
    class Conversation {
        +conversation_id: str
    }
    
    AsyncGeneratorProvider <|-- Copilot
    ProviderModelMixin <|-- Copilot
    Copilot <|-- CopilotAccount
    AsyncGeneratorProvider <|-- CopilotSession
    ProviderModelMixin <|-- CopilotSession
    CopilotSession ..> Conversation : "uses"
```

Sources: `[g4f/Provider/Copilot.py:147-166]()`, `[g4f/Provider/CopilotSession.py:147-167]()`, `[g4f/Provider/needs_auth/CopilotAccount.py:6-17]()`

---

## WebSocket Communication & Stream Normalization

The underlying transport layer relies on WebSocket or SignalR protocol frames. The module normalizes incoming raw payloads via helper functions into structured event streams consumed by the g4f client pipeline.

### Natural Language to Code Entity Space: Stream Normalization

This diagram maps natural language streaming concepts (such as cumulative message blocks, incremental text deltas, and citations) directly to the underlying parsing functions in `g4f/Provider/Copilot.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_TEXT["Incremental Text Delta"]
        NL_CARD["Adaptive Card Snapshot"]
        NL_CIT["Source Attributions & Citations"]
        NL_SIG["SignalR Invocation Frame"]
    end

    subgraph "Code Entity Space"
        FN_ITER["iter_stream_events()"]
        FN_NORM["_normalize_stream_message()"]
        FN_CARD["_adaptive_card_text()"]
        FN_SKIPPED["_SKIPPED_MESSAGE_TYPES"]
    end

    NL_TEXT -->|Parsed| FN_ITER
    NL_SIG -->|Decoded JSON| FN_NORM
    NL_CARD -->|Extracted via| FN_CARD
    NL_CIT -->|Mapped to event| FN_NORM
    FN_ITER --> FN_NORM
    FN_CARD --> FN_NORM
    FN_NORM -.->|Filters out| FN_SKIPPED
```

Sources: `[g4f/Provider/Copilot.py:43-145]()`

---

## File and Media Attachment System

When users supply multimodal inputs or bucket files, the provider extracts file identifiers and aggregates media payloads before dispatching requests.

### Natural Language to Code Entity Space: Media & Buckets

This diagram associates user-facing file attachments and bucket contexts with their respective Python functions and classes in `g4f/Provider/Copilot.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_IMG["User Images & Photos"]
        NL_BUCKET["File Context Buckets"]
    end

    subgraph "Code Entity Space"
        FN_MERGE["merge_media()"]
        FN_EXTRACT["extract_bucket_items()"]
        CLS_CONV["Conversation"]
    end

    NL_IMG -->|Processed by| FN_MERGE
    NL_BUCKET -->|Parsed by| FN_EXTRACT
    FN_EXTRACT -->|Stored in| CLS_CONV
    FN_MERGE -->|Attached to payload| CLS_CONV
```

Sources: `[g4f/Provider/Copilot.py:19-41]()`, `[g4f/Provider/Copilot.py:50-51]()`

---

## Session Management Variants

### 1. Copilot Provider
The standard `Copilot` class uses `AsyncGeneratorProvider` to establish connections, parse prompt instructions via `get_last_user_message()`, and yield asynchronous response chunks `[g4f/Provider/Copilot.py:147-180]()`.

### 2. CopilotSession Provider
The `CopilotSession` class inherits the core architecture from `Copilot` while providing alternative session bootstrapping through browser automation and CDP control `[g4f/Provider/CopilotSession.py:147-180]()`.

Sources: `[g4f/Provider/Copilot.py:147-180]`, `[g4f/Provider/CopilotSession.py:147-180]()`

---

## Error Handling

The provider manages connectivity failures, missing authentication requirements, and malformed frames using standard `g4f` error classes.

| Exception | Trigger Condition | Code Reference |
|-----------|-------------------|----------------|
| `MissingAuthError` | Required user credentials or tokens are absent | `[g4f/Provider/Copilot.py:12-12]()` |
| `MissingRequirementsError` | Required packages (`nodriver`, `curl_cffi`) missing | `[g4f/requests/__init__.py:62-64]()` |
| `json.JSONDecodeError` | Malformed WebSocket payload frames | `[g4f/Provider/Copilot.py:53-58]()` |

Sources: `[g4f/Provider/Copilot.py:12-12]`, `[g4f/Provider/Copilot.py:53-58]()`, `[g4f/requests/__init__.py:62-64]()`

---

# Page: OpenAI ChatGPT Provider

# OpenAI ChatGPT Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/test_chatgpt.py](etc/unittest/test_chatgpt.py)
- [etc/unittest/test_openai_token_images.py](etc/unittest/test_openai_token_images.py)
- [g4f-go/browser.go](g4f-go/browser.go)
- [g4f-go/browser_test.go](g4f-go/browser_test.go)
- [g4f/Provider/ChatGPT.py](g4f/Provider/ChatGPT.py)
- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/openai/auth.py](g4f/Provider/openai/auth.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/images.py](g4f/Provider/openai/images.py)
- [g4f/Provider/openai/models.py](g4f/Provider/openai/models.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)

</details>



## Purpose and Scope

This document describes the `OpenaiChat` provider and its lightweight companion `ChatGPT`, which integrate with OpenAI's ChatGPT web and unauthenticated/guest surfaces. The provider handles authenticated access to ChatGPT models including GPT-4, GPT-4o, o1, and DALL-E image generation using HAR file parsing, browser automation via `nodriver` or `CDPSession`, proof-of-work token generation, Arkose challenge handling, and unauthenticated web-mobile (`mweb`) fallback endpoints.

For information about the OpenAI-compatible template system used by other providers, see [8.1 OpenaiTemplate System](). For details on authentication strategies across all providers, see [9.1 Authentication Overview]().

**Sources:** [g4f/Provider/needs_auth/OpenaiChat.py:134-185](), [g4f/Provider/ChatGPT.py:26-48]()

---

## Provider Configuration

The `OpenaiChat` class extends `AccessTokenAuthMixin`, `AsyncAuthedProvider`, and `ProviderModelMixin`, making it an authenticated provider with comprehensive model support:

| Property | Code / Value | Description |
|----------|-------------|-------------|
| `label` | `"OpenAI ChatGPT"` | Display name [g4f/Provider/needs_auth/OpenaiChat.py:167]() |
| `url` | `"https://chatgpt.com"` | Base URL [g4f/Provider/needs_auth/OpenaiChat.py:168]() |
| `working` | `True` | Provider status [g4f/Provider/needs_auth/OpenaiChat.py:170]() |
| `use_nodriver` | `True` | Supports browser automation [g4f/Provider/needs_auth/OpenaiChat.py:172]() |
| `supports_gpt_4` | `True` | GPT-4 model support [g4f/Provider/needs_auth/OpenaiChat.py:174]() |
| `supports_message_history` | `True` | Conversation continuity [g4f/Provider/needs_auth/OpenaiChat.py:175]() |
| `supports_system_message` | `True` | System prompts [g4f/Provider/needs_auth/OpenaiChat.py:176]() |
| `default_model` | `default_model` | Default text model (`auto`) [g4f/Provider/needs_auth/OpenaiChat.py:177]() |

The provider maintains class-level state for session management via `RequestConfig` defined in `g4f/Provider/openai/har_file.py`:

```python
_api_key: str = None      # Access token (JWT)
_headers: dict = None     # Request headers
_cookies: Cookies = None  # Session cookies
_expires: int = None      # Token expiration timestamp
request_config: RequestConfig = RequestConfig()  # HAR-extracted config
```

**Sources:** [g4f/Provider/needs_auth/OpenaiChat.py:164-185](), [g4f/Provider/openai/har_file.py:31-40]()

---

## Authentication Architecture

### Authentication Flow Diagram

```mermaid
flowchart TB
    Start["Client Request"] --> CheckToken["Check _api_key and _expires in OpenaiChat"]
    CheckToken --> ValidToken{"Token Valid?"}
    
    ValidToken -->|"Expired or None"| TryHAR["readHAR(request_config) in har_file.py"]
    ValidToken -->|"Valid"| CreateArgs["_create_request_args()"]
    
    TryHAR --> HARSuccess{"access_token found?"}
    HARSuccess -->|"Yes"| CreateArgs
    HARSuccess -->|"No"| CheckNodriver{"has_nodriver available?"}
    
    CheckNodriver -->|"Yes"| RequestLogin["yield RequestLogin"]
    CheckNodriver -->|"No"| Error["raise NoValidHarFileError or MissingAuthError"]
    
    RequestLogin --> NodriverAuth["nodriver_auth()"]
    NodriverAuth --> ExtractTokens["Extract tokens via CDP"]
    ExtractTokens --> CreateArgs
    
    CreateArgs --> SetAPIKey["_set_api_key()"]
    SetAPIKey --> YieldAuth["yield AuthResult"]
```

**Sources:** [g4f/Provider/needs_auth/OpenaiChat.py:1031-1067](), [g4f/Provider/openai/har_file.py:67-113]()

### HAR File Authentication

The provider extracts credentials from HTTP Archive (`.har`) files stored in the configuration directory via `g4f/Provider/openai/har_file.py`.

#### HAR Parsing Process

```mermaid
flowchart LR
    HARFiles["get_har_files()"] --> ReadFile["readHAR(request_config)"]
    
    subgraph "Parsing Rules"
        StartURL["start_url match\nExtract accessToken via regex"]
        BackendURL["backend_url match\nExtract headers:\n- openai-sentinel-proof-token\n- openai-sentinel-turnstile-token\n- authorization"]
        ArkoseURL["arkose_url match\nparseHAREntry()"]
    end
    
    ReadFile --> StartURL
    ReadFile --> BackendURL
    ReadFile --> ArkoseURL
    
    StartURL --> Config["RequestConfig object"]
    BackendURL --> Config
    ArkoseURL --> Config
```

The `readHAR` function iterates through archive entries:
- `start_url` (`https://chatgpt.com/`): Extracts `access_token` from response bodies [g4f/Provider/openai/har_file.py:78-86]().
- `backend_url`: Extracts sentinel proof tokens, turnstile tokens, and authorization bearer headers [g4f/Provider/openai/har_file.py:88-106]().
- `arkose_url`: Captures the Arkose challenge structure via `parseHAREntry` [g4f/Provider/openai/har_file.py:78-79]().

**Sources:** [g4f/Provider/openai/har_file.py:67-140]()

---

## Request Pipeline & Proof-of-Work

### Media Upload Pipeline

The `upload_files` implementation coordinates a three-stage file upload process using Azure Blob Storage headers:

```mermaid
flowchart TB
    Input["Media files"] --> Hash["Calculate MD5 / detect_file_type()"]
    Hash --> CheckCache{"ImagesCache hit?"}
    
    CheckCache -->|"Miss"| PostCreate["POST /backend-api/files\nGet file_id and upload_url"]
    CheckCache -->|"Hit"| ReturnID["Reuse file pointer"]
    
    PostCreate --> PutFile["PUT upload_url\nUsing UPLOAD_HEADERS"]
    PutFile --> PostUploaded["POST /backend-api/files/{file_id}/uploaded"]
    PostUploaded --> ReturnID
```

**Sources:** [g4f/Provider/needs_auth/OpenaiChat.py:195-232](), [g4f/Provider/needs_auth/OpenaiChat.py:145-159]()

### Proof-of-Work (PoW) & Sentinel Requirements

Before issuing conversation payloads, the provider queries chat requirements (`/backend-api/sentinel/chat-requirements` or anonymous `mweb` equivalents). When a proof token is requested, `generate_proof_token()` computes the required SHA3-512 puzzle.

**Sources:** [g4f/Provider/openai/proofofwork.py:8-56](), [g4f/Provider/needs_auth/OpenaiChat.py:100-103]()

---

## Response Handling & Special Sequences

### Streaming and Sequence Parsing

The `iter_messages_line` method processes Server-Sent Events (SSE), decoding JSON payloads, extracting reasoning blocks, and translating special control markers:

```mermaid
flowchart TD
    SSE["SSE Line Input"] --> ParseJSON["json.loads() payload"]
    ParseJSON --> CheckType{"Content type or delta?"}
    
    CheckType -->|"Text Part"| YieldText["Yield text chunk"]
    CheckType -->|"Reasoning Token"| YieldReasoning["Yield Reasoning object"]
    CheckType -->|"Special Sequence \ue200...\ue201"| ParseSequence["Parse citations / products / media"]
    CheckType -->|"File Service Pointer"| FetchImage["Poll / download image assets"]
```

**Sources:** [g4f/Provider/needs_auth/OpenaiChat.py:865-1013](), [g4f/Provider/needs_auth/OpenaiChat.py:77-95]()

---

## Lightweight & Anonymous ChatGPT Variants (`ChatGPT` Provider)

In addition to `OpenaiChat`, the codebase includes the `ChatGPT` class (`g4f/Provider/ChatGPT.py`), which drives a real browser session via `CDPSession` without simulating low-level anti-bot or proof-of-work cryptography.

### Browser-Driven Chat Flow

```mermaid
sequenceDiagram
    participant User as g4f Client
    participant ChatGPT as ChatGPT Class (ChatGPT.py)
    participant CDP as CDPSession
    participant Browser as Headless/Local Browser
    
    User->>ChatGPT: create_async_generator()
    ChatGPT->>CDP: Launch browser session
    CDP->>Browser: Navigate to https://chatgpt.com
    
    Browser-->>CDP: DOM ready (.ProseMirror selector)
    ChatGPT->>CDP: Inject prompt via document.execCommand()
    ChatGPT->>CDP: Click submit button (<form button[type="submit"]>)
    
    loop Polling DOM
        CDP->>Browser: Evaluate markdown extractor script
        Browser-->>CDP: Return cumulative text chunks
        CDP-->>ChatGPT: Yield text deltas
    end
```

**Sources:** [g4f/Provider/ChatGPT.py:26-161]()

---

# Page: Pollinations AI Provider

# Pollinations AI Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Pollinations.py](g4f/Provider/Pollinations.py)
- [g4f/Provider/PollinationsImage.py](g4f/Provider/PollinationsImage.py)
- [g4f/Provider/Qwen.py](g4f/Provider/Qwen.py)
- [g4f/Provider/local/Ollama.py](g4f/Provider/local/Ollama.py)
- [g4f/Provider/needs_auth/Azure.py](g4f/Provider/needs_auth/Azure.py)
- [g4f/Provider/needs_auth/GeminiPro.py](g4f/Provider/needs_auth/GeminiPro.py)
- [g4f/Provider/needs_auth/Groq.py](g4f/Provider/needs_auth/Groq.py)
- [g4f/Provider/needs_auth/Nvidia.py](g4f/Provider/needs_auth/Nvidia.py)
- [g4f/Provider/needs_auth/OpenRouter.py](g4f/Provider/needs_auth/OpenRouter.py)
- [g4f/Provider/needs_auth/OpenaiAccount.py](g4f/Provider/needs_auth/OpenaiAccount.py)

</details>



## Purpose and Scope

This document describes the **PollinationsAI** provider implementation in the g4f system (`g4f/Provider/Pollinations.py`), which provides access to Pollinations AI's text generation, image generation, video generation, and audio synthesis capabilities. The provider supports both authenticated and unauthenticated access modes, featuring dynamic model discovery and automatic balance checking for G4F-specific API keys.

The provider implementation is distributed across three main classes: `Pollinations` (the primary engine), `PollinationsImage` (a specialized subclass for image-centric workflows), and `PollinationsAudio` (for speech synthesis and transcription).

Sources: [g4f/Provider/Pollinations.py:40-49](), [g4f/Provider/PollinationsImage.py:10-18]()

---

## Class Structure

The `Pollinations` provider is implemented as a dual-inheritance class that combines streaming capabilities with model management. `PollinationsImage` and `PollinationsAudio` leverage this infrastructure to provide specialized interfaces.

### Entity Relationship Diagram

```mermaid
graph TB
    subgraph "Provider Layer"
        Pollinations["Pollinations<br/>(g4f/Provider/Pollinations.py)"]
        PollinationsImage["PollinationsImage<br/>(g4f/Provider/PollinationsImage.py)"]
        PollinationsAudio["PollinationsAudio<br/>(g4f/Provider/audio/PollinationsAudio.py)"]
    end

    subgraph "Base Classes"
        AsyncGeneratorProvider["AsyncGeneratorProvider"]
        ProviderModelMixin["ProviderModelMixin"]
    end
    
    Pollinations --> AsyncGeneratorProvider
    Pollinations --> ProviderModelMixin
    PollinationsImage --> Pollinations
    PollinationsAudio --> AsyncGeneratorProvider
    PollinationsAudio --> ProviderModelMixin
    
    AsyncGeneratorProvider --> create_async_generator["create_async_generator()"]
    
    ProviderModelMixin --> get_models["get_models()"]
    ProviderModelMixin --> model_aliases["model_aliases: dict"]
    
    Pollinations --> _generate_text["_generate_text()"]
    Pollinations --> _generate_image["_generate_image()"]
    Pollinations --> get_balance["get_balance()"]
    
    PollinationsAudio --> _create_speech["_create_speech()"]
    PollinationsAudio --> _create_transcription["_create_transcription()"]
```

**Key Attributes:**

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `label` | "Pollinations 🌸" | Display name [g4f/Provider/Pollinations.py:40]() |
| `url` | "https://pollinations.ai" | Main website [g4f/Provider/Pollinations.py:41]() |
| `active_by_default` | `True` | Auto-enabled in provider selection [g4f/Provider/Pollinations.py:45]() |
| `working` | `True` | Operational status [g4f/Provider/Pollinations.py:46]() |
| `supports_native_tools` | `True` | Native tools support [g4f/Provider/Pollinations.py:47]() |
| `models_need_auth` | `True` | Authentication requirement flag [g4f/Provider/Pollinations.py:48]() |

Sources: [g4f/Provider/Pollinations.py:40-48](), [g4f/Provider/PollinationsImage.py:10-18]()

---

## API Endpoints

The provider maintains separate endpoints for free (unauthenticated), authenticated, and worker-based access across text, image, and audio modalities.

**Endpoint Configuration:**

| Modality | Free Endpoint | Authenticated Endpoint | Worker/G4F Endpoint |
|---------|--------------|----------------------|----------------------|
| Text | `https://gen.pollinations.ai/v1/chat/completions` | `https://gen.pollinations.ai/v1/chat/completions` | `https://pollinations.g4f.space/v1/chat/completions` |
| Image | `https://image.pollinations.ai/prompt/{}` | `https://gen.pollinations.ai/image/{}` | `https://image.pollinations.ai/prompt/{}` |
| Models | `https://gen.pollinations.ai/text/models` | `https://gen.pollinations.ai/v1/models` | `https://pollinations.g4f.space/v1/models` |

Sources: [g4f/Provider/Pollinations.py:51-61]()

---

## Model Management

### Default Models and Aliases

The provider uses a bidirectional alias system for model name normalization [g4f/Provider/Pollinations.py:68-91]().

**Model Aliases Mapping:**
- `gpt-4o` -> `openai-fast` [g4f/Provider/Pollinations.py:69]()
- `qwen-coder` -> `qwen/qwen3-coder-30b-a3b-instruct` [g4f/Provider/Pollinations.py:73]()
- `deepseek-r1` -> `deepseek-reasoning` [g4f/Provider/Pollinations.py:81]()
- `flux-dev` -> `flux` [g4f/Provider/Pollinations.py:85]()

Sources: [g4f/Provider/Pollinations.py:68-91]()

### Dynamic Model Discovery

```mermaid
sequenceDiagram
    participant Caller
    participant get_models["Pollinations.get_models()"]
    participant Cache["Path(get_cache_dir()) / .models"]
    participant API["Pollinations API Endpoints"]
    
    Caller->>get_models: get_models(api_key)
    get_models->>Cache: Check cached models for today
    
    alt Cache Hit
        Cache-->>get_models: Return cached JSON data
    else Cache Miss
        get_models->>API: GET image_models_endpoint
        API-->>get_models: Image models list
        get_models->>API: GET text_models_endpoint
        API-->>get_models: Text models list
        get_models->>get_models: Process model metadata<br/>(vision, audio, video)
        get_models->>Cache: Write to secure_filename path
    end
    
    get_models-->>Caller: Combined model list
```

The `get_models()` method [g4f/Provider/Pollinations.py:112-170]() performs capability detection:
- **Vision**: Models with `"image"` in `input_modalities`.
- **Video**: Models with `"video"` in `output_modalities`.
- **Image**: Populated into `cls.image_models` with metadata.

Sources: [g4f/Provider/Pollinations.py:112-170](), [g4f/Provider/PollinationsImage.py:20-24]()

---

## Generation Workflows

### Text and Image Routing

The `Pollinations` provider inspects input modalities, checks balance or API keys, and routes requests to either text generation or image/video generation endpoints [g4f/Provider/Pollinations.py:35-37](). The `PollinationsImage` specialized subclass overrides routing specifically for image generation parameters [g4f/Provider/PollinationsImage.py:34-79]().

Sources: [g4f/Provider/Pollinations.py:35-37](), [g4f/Provider/PollinationsImage.py:34-79]()

---

## Authentication and Quota Management

Pollinations AI in g4f supports a balance-checking mechanism for specific API keys via `get_balance()` [g4f/Provider/Pollinations.py:96-110]().

```mermaid
graph TB
    subgraph "AuthManager"
        LoadKey["load_api_key(Pollinations)"]
    end

    subgraph "Pollinations"
        GetBalance["get_balance()"]
        CheckQuota["GET quota_url"]
    end

    LoadKey --> GetBalance
    GetBalance --> CheckQuota
    CheckQuota --> SetBalance["cls.balance = float"]
```

The `get_balance` method [g4f/Provider/Pollinations.py:96-110]() fetches the remaining balance from `cls.quota_url`. This determines whether the provider uses the worker endpoint or public endpoints.

Sources: [g4f/Provider/Pollinations.py:96-110](), [g4f/Provider/Pollinations.py:115-125]()

---

## Usage Examples

### Using Pollinations for Chat

```python
import g4f
from g4f.Provider import Pollinations

response = g4f.ChatCompletion.create(
    model="openai-fast",
    provider=Pollinations,
    messages=[{"role": "user", "content": "What is Pollinations AI?"}],
    stream=True
)

for chunk in response:
    print(chunk, end="", flush=True)
```

Sources: [g4f/Provider/Pollinations.py:39-49](), [g4f/Provider/PollinationsImage.py:10-25]()

---

# Page: Yupp, Qwen, and LMArena Providers

# Yupp, Qwen, and LMArena Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/qwen-sessions.md](docs/qwen-sessions.md)
- [etc/unittest/test_qwen_auth.py](etc/unittest/test_qwen_auth.py)
- [etc/unittest/test_qwen_guest.py](etc/unittest/test_qwen_guest.py)
- [g4f/Provider/Pollinations.py](g4f/Provider/Pollinations.py)
- [g4f/Provider/Qwen.py](g4f/Provider/Qwen.py)
- [g4f/Provider/local/Ollama.py](g4f/Provider/local/Ollama.py)
- [g4f/Provider/needs_auth/Azure.py](g4f/Provider/needs_auth/Azure.py)
- [g4f/Provider/needs_auth/GeminiPro.py](g4f/Provider/needs_auth/GeminiPro.py)
- [g4f/Provider/needs_auth/Groq.py](g4f/Provider/needs_auth/Groq.py)
- [g4f/Provider/needs_auth/Nvidia.py](g4f/Provider/needs_auth/Nvidia.py)
- [g4f/Provider/needs_auth/OpenRouter.py](g4f/Provider/needs_auth/OpenRouter.py)
- [g4f/Provider/needs_auth/OpenaiAccount.py](g4f/Provider/needs_auth/OpenaiAccount.py)
- [g4f/Provider/qwen/QwenCode.py](g4f/Provider/qwen/QwenCode.py)
- [g4f/Provider/qwen/oauthFlow.py](g4f/Provider/qwen/oauthFlow.py)
- [g4f/Provider/qwen/qwenContentGenerator.py](g4f/Provider/qwen/qwenContentGenerator.py)
- [g4f/Provider/qwen/qwenOAuth2.py](g4f/Provider/qwen/qwenOAuth2.py)
- [g4f/Provider/qwen/session.py](g4f/Provider/qwen/session.py)
- [g4f/Provider/qwen/sharedTokenManager.py](g4f/Provider/qwen/sharedTokenManager.py)
- [g4f/Provider/qwen/stubs.py](g4f/Provider/qwen/stubs.py)

</details>



This page documents three advanced provider implementations: **Yupp**, **Qwen**, and **LMArena**. These providers demonstrate sophisticated authentication patterns including account rotation (Yupp), OAuth2 device flow with shared token management (Qwen/QwenCode), and browser automation (LMArena). For general provider architecture, see [Provider Base Classes](7.4). For authentication strategies overview, see [Authentication Overview](9.1).

Sources: `[g4f/Provider/Qwen.py:223-226](), [g4f/Provider/qwen/QwenCode.py:18-28]()`

## Overview

These three providers represent distinct approaches to provider implementation:

- **Yupp**: A complex provider supporting numerous models with multi-account rotation, image caching, reward claiming, and variant response handling.
- **Qwen**: A chat provider with cookie-based authentication, OSS file upload (`get_oss_headers`), and multiple chat types (text, image generation, vision) defined in model lists `[g4f/Provider/Qwen.py:120-220]()`.
- **QwenCode**: An OpenAI-compatible provider using OAuth2 device authorization flow with shared token management across processes `[g4f/Provider/qwen/QwenCode.py:18-28]()`.
- **LMArena**: A provider requiring reCAPTCHA/Turnstile validation and browser integration for authentication.

The key distinction between Qwen and QwenCode is authentication: Qwen uses generated cookies while QwenCode implements full OAuth2 with refresh tokens via `SharedTokenManager` `[g4f/Provider/qwen/sharedTokenManager.py:43-61]()`.

Sources: `[g4f/Provider/Qwen.py:120-226](), [g4f/Provider/qwen/QwenCode.py:18-28](), [g4f/Provider/qwen/sharedTokenManager.py:43-61]()`

## Yupp Provider Architecture

### Class Structure and Dependencies

```mermaid
graph TB
    Yupp["Yupp"]
    YuppModelManager["YuppModelManager"]
    YuppAPIClient["YuppAPIClient"]
    ModelProcessor["ModelProcessor"]
    
    CloudScraper["CloudScraper"]
    ThreadPoolExecutor["_executor"]
    
    GlobalState["GlobalState"]
    YUPP_ACCOUNTS["YUPP_ACCOUNTS"]
    ImagesCache["ImagesCache"]
    account_rotation_lock["account_rotation_lock"]
    
    Yupp --> YuppModelManager
    Yupp --> CloudScraper
    Yupp --> ThreadPoolExecutor
    Yupp --> GlobalState
    
    GlobalState --> YUPP_ACCOUNTS
    GlobalState --> ImagesCache
    GlobalState --> account_rotation_lock
    
    YuppModelManager --> YuppAPIClient
    YuppModelManager --> ModelProcessor
    
    subgraph "ResponseTypes"
        JsonConversation["JsonConversation"]
        Reasoning["Reasoning"]
        ImageResponse["ImageResponse"]
        VariantResponse["VariantResponse"]
        PreviewResponse["PreviewResponse"]
        JsonResponse["JsonResponse"]
    end
    
    Yupp --> JsonConversation
    Yupp --> Reasoning
    Yupp --> ImageResponse
    Yupp --> VariantResponse
    Yupp --> PreviewResponse
    Yupp --> JsonResponse
```

The Yupp provider extends `AsyncGeneratorProvider` and `ProviderModelMixin`, utilizing scraper utilities for Cloudflare bypass and maintaining global state for account rotation and image caching.

Sources: `[g4f/Provider/Yupp.py:34-55]()`

### Account Rotation System

```mermaid
sequenceDiagram
    participant User as "User"
    participant Gen as "create_async_generator"
    participant Selector as "get_best_yupp_account"
    participant Accounts as "YUPP_ACCOUNTS"
    participant Scraper as "CloudScraper"
    participant API as "YuppAPI"
    
    User->>Gen: "Request with model, messages"
    Gen->>Selector: "Select account"
    
    loop Account Selection
        Selector->>Accounts: "Filter valid accounts"
        Note over Selector: "Filter by error_count and cooldown"
        Selector->>Accounts: "Select first account"
        Selector->>Accounts: "Update last_used timestamp"
    end
    
    Selector-->>Gen: "Return account"
    Gen->>Scraper: "Create scraper with token"
    Gen->>API: "POST /api/trpc/..."
    
    alt Success
        API-->>Gen: "Stream response"
        Gen-->>User: "Yield chunks"
    else RateLimitError
        Note over Gen: "Increment error_count"
        Gen->>Selector: "Retry with next account"
    end
```

Account rotation is managed by tracking error counts, cooldown periods, and least-recently-used selection to distribute request load across available accounts.

Sources: `[g4f/Provider/Yupp.py:50-133]()`

## Qwen Provider Architecture

### Authentication Strategy Comparison

| Aspect | Qwen | QwenCode |
|--------|------|----------|
| **Authentication** | Cookie generation via `generate_cookies()` `[g4f/Provider/Qwen.py:21-21]()` | OAuth2 device authorization flow `[g4f/Provider/qwen/oauthFlow.py:16-95]()` |
| **Base Class** | `AsyncGeneratorProvider` `[g4f/Provider/Qwen.py:223-223]()` | `OpenaiTemplate` `[g4f/Provider/qwen/QwenCode.py:18-18]()` |
| **Token Management** | Per-request cookies | Shared `SharedTokenManager` with file locking `[g4f/Provider/qwen/sharedTokenManager.py:43-61]()` |
| **API Endpoint** | `chat.qwen.ai` | `qwen.ai` (OpenAI-compatible) |

Sources: `[g4f/Provider/Qwen.py:21-223](), [g4f/Provider/qwen/QwenCode.py:18-18](), [g4f/Provider/qwen/sharedTokenManager.py:43-61](), [g4f/Provider/qwen/oauthFlow.py:16-95]()`

### Qwen Media Upload via OSS

The `Qwen` provider implements Alibaba Cloud OSS v4 signature for file uploads via `get_oss_headers`:

1. **Canonical Request**: Constructs canonical headers including `x-oss-content-sha256`, `x-oss-date`, and `x-oss-security-token` `[g4f/Provider/Qwen.py:58-89]()`.
2. **String to Sign**: Generates SHA256 hash of canonical request and constructs the signing string `[g4f/Provider/Qwen.py:90-99]()`.
3. **Signing Key**: Derives key via HMAC chain: `date_key -> region_key -> service_key -> signing_key` `[g4f/Provider/Qwen.py:101-109]()`.
4. **Signature**: HMAC-SHA256 of string-to-sign using the derived signing key `[g4f/Provider/Qwen.py:110-117]()`.

Sources: `[g4f/Provider/Qwen.py:58-117]()`

## QwenCode OAuth2 Implementation

### Shared Token Manager Architecture

```mermaid
graph TB
    SharedTokenManager["SharedTokenManager"]
    MemoryCache["memory_cache"]
    RefreshPromise["refresh_promise"]
    CredentialFile["oauth_creds.json"]
    LockFile["oauth_creds.lock"]
    QwenOAuth2Client["QwenOAuth2Client"]
    
    GetValidCredentials["getValidCredentials"]
    CheckAndReload["checkAndReloadIfNeeded"]
    PerformRefresh["performTokenRefresh"]
    
    SharedTokenManager --> MemoryCache
    SharedTokenManager --> RefreshPromise
    SharedTokenManager --> CredentialFile
    SharedTokenManager --> LockFile
    SharedTokenManager --> QwenOAuth2Client
    
    SharedTokenManager --> GetValidCredentials
    SharedTokenManager --> CheckAndReload
    SharedTokenManager --> PerformRefresh
```

**Singleton Pattern**: `SharedTokenManager` uses a thread lock to ensure a single instance across threads and checks file modification times to reload credentials updated by other processes `[g4f/Provider/qwen/sharedTokenManager.py:43-61](), [g4f/Provider/qwen/sharedTokenManager.py:115-133]()`.

**Token Validation**: Uses a 30-second buffer (`TOKEN_REFRESH_BUFFER_MS`) to prevent race conditions during request execution `[g4f/Provider/qwen/sharedTokenManager.py:17-19]()`.

Sources: `[g4f/Provider/qwen/sharedTokenManager.py:17-61](), [g4f/Provider/qwen/sharedTokenManager.py:115-133]()`

### OAuth2 Device Authorization Flow

```mermaid
sequenceDiagram
    participant CLI as "CLI"
    participant Client as "QwenOAuth2Client"
    participant DeviceEndpoint as "DeviceCodeEndpoint"
    participant User as "User"
    participant TokenEndpoint as "TokenEndpoint"
    participant Manager as "SharedTokenManager"
    
    CLI->>Client: "launch_browser_for_oauth()"
    Client->>Client: "generatePKCEPair()"
    Client->>DeviceEndpoint: "POST requestDeviceAuthorization"
    DeviceEndpoint-->>Client: "{device_code, verification_uri}"
    Client->>User: "Open browser for authorization"
    
    loop Polling
        Client->>TokenEndpoint: "pollDeviceToken"
        alt Pending
            TokenEndpoint-->>Client: "{status: pending}"
        else Authorized
            TokenEndpoint-->>Client: "{access_token, refresh_token}"
            Client->>Manager: "saveCredentialsToFile()"
        end
    end
```

**PKCE Parameters**: Generates a 64-byte random code verifier and computes its SHA256 hash as the code challenge `[g4f/Provider/qwen/oauthFlow.py:16-32]()`.

Sources: `[g4f/Provider/qwen/oauthFlow.py:16-95]()`

## LMArena Provider

### Authentication and Request Flow

LMArena integrates browser automation to handle anti-bot verification and session handling:

- **Browser Integration**: Uses `nodriver` / `zendriver` via `get_args_from_nodriver` to extract valid session cookies and request headers.
- **Turnstile Bypass**: Handles coordinate-based mouse interaction to solve challenges.
- **Model Loading**: Fetches dynamic model lists and registry definitions from remote endpoints or cache files.

Sources: `[g4f/Provider/needs_auth/LMArena.py:1-205]()`

### Comparison Summary

| Feature | Yupp | Qwen | QwenCode | LMArena |
|---------|------|------|----------|---------|
| **Base Class** | `AsyncGeneratorProvider` | `AsyncGeneratorProvider` | `OpenaiTemplate` `[g4f/Provider/qwen/QwenCode.py:18-18]()` | `AsyncGeneratorProvider` |
| **Auth Type** | Account Rotation | Cookie Generation `[g4f/Provider/Qwen.py:21-21]()` | OAuth2 Device Flow `[g4f/Provider/qwen/oauthFlow.py:16-95]()` | Browser Automation |
| **Token Storage** | Memory List | Memory Cache | `oauth_creds.json` `[g4f/Provider/qwen/sharedTokenManager.py:15-15]()` | `.models` Cache |
| **File Upload** | Threaded API Calls | OSS HMAC-SHA256 `[g4f/Provider/Qwen.py:58-117]()` | N/A | S3 Signed URL Proxy |

Sources: `[g4f/Provider/Qwen.py:21-117](), [g4f/Provider/Yupp.py:34-55](), [g4f/Provider/qwen/QwenCode.py:18-18](), [g4f/Provider/qwen/sharedTokenManager.py:15-15](), [g4f/Provider/qwen/oauthFlow.py:16-95]()`

---

# Page: Free & Public Providers

# Free & Public Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/BraveSearch.py](g4f/Provider/BraveSearch.py)
- [g4f/Provider/ChatGptOss.py](g4f/Provider/ChatGptOss.py)
- [g4f/Provider/Cloudflare.py](g4f/Provider/Cloudflare.py)
- [g4f/Provider/Perplexity.py](g4f/Provider/Perplexity.py)
- [g4f/Provider/TeachAnything.py](g4f/Provider/TeachAnything.py)
- [g4f/Provider/Yqcloud.py](g4f/Provider/Yqcloud.py)
- [g4f/Provider/needs_auth/DeepSeek.py](g4f/Provider/needs_auth/DeepSeek.py)
- [g4f/Provider/needs_auth/MicrosoftDesigner.py](g4f/Provider/needs_auth/MicrosoftDesigner.py)
- [g4f/Provider/needs_auth/Reka.py](g4f/Provider/needs_auth/Reka.py)

</details>



## Purpose and Scope

This document covers **Free & Public Providers** in the `g4f` project—implementations that do not require user authentication, API keys, or accounts for basic usage. These providers enable zero-configuration access to Large Language Models (LLMs) by leveraging publicly available web playground endpoints, browser-based playgrounds, or public demo APIs.

**Key Topics:**
- Implementation of high-availability free providers like Cloudflare, Yqcloud, TeachAnything, BraveSearch, and ChatGptOss.
- Advanced browser automation using the Chrome DevTools Protocol (`CDPSession`) to bypass anti-bot and cloud security challenges [g4f/Provider/Cloudflare.py:110-125]().
- Parsing complex frontend frameworks (such as SvelteKit data payloads in Brave Search) to initialize conversational states [g4f/Provider/BraveSearch.py:83-127]().
- Zero-auth API payload formulation, signature generation, and Server-Sent Events (SSE) parsing.

**Related Documentation:**
- Provider base classes: `[g4f/Provider/base_provider.py:1-4]()`
- Provider routing: `[g4f/providers/any_provider.py:1-26]()`

**Sources:** `[g4f/providers/any_provider.py:1-26]()`, `[g4f/Provider/base_provider.py:1-4]()`, `[g4f/Provider/Cloudflare.py:110-125]()`

---

## Free Provider Classification

Free providers are characterized by their ability to function without providing an `api_key` or `cookies` inside the `create_async_generator` execution path. While some platforms optionally accept credentials for elevated quotas, these integrations operate entirely out-of-the-box using public interfaces.

### Core Free Providers List
- **Direct Playgrounds & Proxies**: `Cloudflare`, `Yqcloud`, `TeachAnything`, `ChatGptOss`.
- **Search-Augmented AI**: `BraveSearch`, `Perplexity`.
- **Aggregators & Multi-Model Frontends**: `Pollinations`, `HuggingSpace`.

**Sources:** `[g4f/providers/any_provider.py:33-55]()`, `[g4f/Provider/Cloudflare.py:32-37]`, `[g4f/Provider/Yqcloud.py:21-28]`, `[g4f/Provider/BraveSearch.py:51-73]()`

---

## Technical Implementation: Data Flow

Free providers typically rely on `AsyncGeneratorProvider` implementations `[g4f/Provider/base_provider.py:4]()` using `StreamSession` or custom `CDPSession` instances to execute HTTP requests or interact with headless browser states.

### 1. Cloudflare Workers AI Playground Flow
`Cloudflare` accesses the Cloudflare Workers AI playground `[g4f/Provider/Cloudflare.py:32-41]`. It launches a `CDPSession` to navigate the page, waits for challenges to clear, and then injects custom JavaScript to establish an internal WebSocket streaming loop `[g4f/Provider/Cloudflare.py:121-165]()`.

Title: Cloudflare WebSocket Interaction Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        CF_Start["Cloudflare.create_async_generator()<br/>[g4f/Provider/Cloudflare.py:101]"]
        CF_CDP["CDPSession()<br/>[g4f/Provider/Cloudflare.py:123]"]
        CF_Nav["session.navigate(cls.url)<br/>[g4f/Provider/Cloudflare.py:127]"]
        CF_Eval["session.evaluate_js()<br/>[g4f/Provider/Cloudflare.py:158]"]
        CF_Handler["session.add_event_handler()<br/>[g4f/Provider/Cloudflare.py:146]"]
    end

    CF_Start --> CF_CDP
    CF_CDP --> CF_Nav
    CF_Nav --> CF_Eval
    CF_Eval --> CF_Handler
```
**Sources:** `[g4f/Provider/Cloudflare.py:101-165]()`, `[g4f/requests/cdp.py:7-11]()`

### 2. Brave Search Ask AI & SvelteKit Parsing Flow
`BraveSearch` interacts with `search.brave.com/ask` `[g4f/Provider/BraveSearch.py:24-29]`. It parses SvelteKit's `__data.json` format to retrieve nonces and cryptographic signatures before posting prompts to the stream endpoint `[g4f/Provider/BraveSearch.py:83-127]()`.

Title: BraveSearch SvelteKit Tap Data & Stream Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        BS_Gen["BraveSearch.create_async_generator()<br/>[g4f/Provider/BraveSearch.py:191]"]
        BS_Parse["_parse_sveltekit_tap_data()<br/>[g4f/Provider/BraveSearch.py:83]"]
        BS_New["POST /api/tap/v1/new<br/>[g4f/Provider/BraveSearch.py:28]"]
        BS_Stream["POST /api/tap/v1/stream<br/>[g4f/Provider/BraveSearch.py:29]"]
        BS_Res["_process_research_event()<br/>[g4f/Provider/BraveSearch.py:130]"]
    end

    BS_Gen --> BS_Parse
    BS_Parse --> BS_New
    BS_New --> BS_Stream
    BS_Stream --> BS_Res
```
**Sources:** `[g4f/Provider/BraveSearch.py:24-188]()`

---

## Detailed Provider Profiles

### Cloudflare AI
- **Implementation**: Inherits from `AsyncGeneratorProvider` and `ProviderModelMixin` `[g4f/Provider/Cloudflare.py:32]()`.
- **Model Mapping**: Maps clean identifiers like `llama-3.3-70b` to internal model paths such as `@cf/meta/llama-3.3-70b-instruct-fp8-fast` `[g4f/Provider/Cloudflare.py:43-98]()`.
- **Automation**: Requires `g4f.requests.cdp` to manage headless browser verification `[g4f/Provider/Cloudflare.py:110-115]()`.

### Yqcloud
- **Implementation**: Uses `AsyncGeneratorProvider` and a custom `Conversation` model tracking `userId` and `message_history` `[g4f/Provider/Yqcloud.py:12-28]()`.
- **Endpoint**: Sends formatted prompts to `https://api.binjie.fun/api/generateStream` via `ClientSession` `[g4f/Provider/Yqcloud.py:23-79]()`.

### TeachAnything
- **Implementation**: Implements `TeachAnything` using `StreamSession` with Chrome impersonation `[g4f/Provider/TeachAnything.py:13-29]()`.
- **Data Handling**: Iterates over raw response chunks, buffering UTF-8 characters before yielding text fragments `[g4f/Provider/TeachAnything.py:39-55]()`.

### BraveSearch
- **Implementation**: Provides unauthenticated access to standard Ask Brave and multi-iteration `brave-deep-research` models `[g4f/Provider/BraveSearch.py:51-76]()`.
- **State Management**: Uses a `Conversation` subclass to store symmetric keys, nonces, and `conversation_id` for session tracking `[g4f/Provider/BraveSearch.py:35-50]()`.

### ChatGptOss
- **Implementation**: Interacts with `chat-gpt-oss.com` to support models like `gpt-oss-120b` and `gpt-5-nano` `[g4f/Provider/ChatGptOss.py:14-37]()`.
- **Headers & Security**: Generates dynamic client fingerprints via `_generate_fingerprint` and processes Server-Sent Events (`event: message`) `[g4f/Provider/ChatGptOss.py:39-43, 106-132]()`.

**Sources:** `[g4f/Provider/Cloudflare.py:32-115]()`, `[g4f/Provider/Yqcloud.py:12-79]()`, `[g4f/Provider/TeachAnything.py:13-55]()`, `[g4f/Provider/BraveSearch.py:35-76]()`, `[g4f/Provider/ChatGptOss.py:14-132]()`

---

## Free Provider Capability Matrix

| Provider | Base Class | Features | Default Model | Source |
| :--- | :--- | :--- | :--- | :--- |
| `Cloudflare` | `AsyncGeneratorProvider` | WebSocket Stream via CDP | `llama-3.3-70b` | `[g4f/Provider/Cloudflare.py:32-42]()` |
| `Yqcloud` | `AsyncGeneratorProvider` | `userId` & History Tracking | `gpt-4` | `[g4f/Provider/Yqcloud.py:12-31]()` |
| `TeachAnything` | `AsyncGeneratorProvider` | Chrome Impersonation | `gemma` | `[g4f/Provider/TeachAnything.py:13-20]()` |
| `BraveSearch` | `AsyncGeneratorProvider` | Deep Research, SvelteKit Parsing | `brave` | `[g4f/Provider/BraveSearch.py:35-75]()` |
| `ChatGptOss` | `AsyncGeneratorProvider` | Fingerprint Header, SSE Stream | `gpt-oss-120b` | `[g4f/Provider/ChatGptOss.py:14-33]()` |

**Sources:** `[g4f/Provider/Cloudflare.py:32-42]()`, `[g4f/Provider/Yqcloud.py:12-31]()`, `[g4f/Provider/TeachAnything.py:13-20]()`, `[g4f/Provider/BraveSearch.py:35-75]()`, `[g4f/Provider/ChatGptOss.py:14-33]()`

---

## Usage Patterns

### Direct Provider Request
Users can bypass automatic provider resolution and invoke free providers explicitly to utilize specific capabilities:

```python
import g4f
from g4f.Provider import Cloudflare

response = g4f.ChatCompletion.create(
    model="llama-3.3-70b",
    provider=Cloudflare,
    messages=[{"role": "user", "content": "Explain quantum computing briefly."}],
    stream=True
)

for chunk in response:
    print(chunk, end="", flush=True)
```

**Sources:** `[g4f/Provider/Cloudflare.py:101-109]()`

---

# Page: Account Management & Rotation

# Account Management & Rotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/github/__init__.py](g4f/Provider/github/__init__.py)
- [g4f/Provider/github/githubOAuth2.py](g4f/Provider/github/githubOAuth2.py)
- [g4f/Provider/github/oauthFlow.py](g4f/Provider/github/oauthFlow.py)
- [g4f/Provider/github/sharedTokenManager.py](g4f/Provider/github/sharedTokenManager.py)
- [g4f/Provider/github/stubs.py](g4f/Provider/github/stubs.py)
- [g4f/Provider/qwen/QwenCode.py](g4f/Provider/qwen/QwenCode.py)
- [g4f/Provider/qwen/oauthFlow.py](g4f/Provider/qwen/oauthFlow.py)
- [g4f/Provider/qwen/qwenContentGenerator.py](g4f/Provider/qwen/qwenContentGenerator.py)
- [g4f/Provider/qwen/qwenOAuth2.py](g4f/Provider/qwen/qwenOAuth2.py)
- [g4f/Provider/qwen/sharedTokenManager.py](g4f/Provider/qwen/sharedTokenManager.py)
- [g4f/Provider/qwen/stubs.py](g4f/Provider/qwen/stubs.py)

</details>



## Purpose and Scope

This page details the account management, shared token systems, file locking, and rotation mechanisms used across providers requiring user authentication (such as `QwenCode` and `GithubCopilot`). These systems ensure concurrency safety, automatic token refreshing, and reliable credential caching across threads and processes.

For broader authentication mechanisms (such as HAR files and browser automation), see [9. Authentication & Session Management](). For provider-specific usage, see [8.7 Yupp, Qwen, and LMArena Providers]().

Sources: `[g4f/Provider/qwen/sharedTokenManager.py:1-175]`, `[g4f/Provider/github/sharedTokenManager.py:1-175]`

---

## Overview of Shared Token Architecture

Several providers in the g4f ecosystem utilize a `SharedTokenManager` pattern to handle credentials persistently and safely. Key components include:

- **Singleton Token Manager**: Ensures a single shared instance coordinates credential state across provider calls `[g4f/Provider/qwen/sharedTokenManager.py:43-61]()`, `[g4f/Provider/github/sharedTokenManager.py:36-54]()`.
- **In-Memory Caching & File Watchers**: Caches credentials in memory while checking file modification timestamps (`file_mod_time`) to reload updated tokens automatically `[g4f/Provider/qwen/sharedTokenManager.py:48-53]`, `[g4f/Provider/qwen/sharedTokenManager.py:115-133]()`.
- **Automatic Token Refreshing**: Detects expired or expiring access tokens and initiates secure refresh flows `[g4f/Provider/qwen/sharedTokenManager.py:168-191]()`.
- **Concurrency & File Locking**: Coordinates concurrent access using lock files (`oauth_creds.lock`) and thread locks (`threading.Lock`) `[g4f/Provider/qwen/sharedTokenManager.py:46]`, `[g4f/Provider/qwen/sharedTokenManager.py:69-70]()`.

Sources: `[g4f/Provider/qwen/sharedTokenManager.py:43-191]`, `[g4f/Provider/github/sharedTokenManager.py:36-175]`

---

## Token Manager Data Flow & Architecture

The following diagram illustrates how `SharedTokenManager` interacts with OAuth clients, file persistence, and error handlers during credential retrieval.

### Token Validation and Refresh Flow (Code Entity Space)

```mermaid
graph TB
    subgraph "Client Request"
        GetCreds["QwenCode.create_async_generator()<br/>g4f/Provider/qwen/QwenCode.py:36-43"]
        GetValidToken["QwenContentGenerator.get_valid_token()<br/>g4f/Provider/qwen/qwenContentGenerator.py:27-37"]
    end

    subgraph "SharedTokenManager"
        ManagerInstance["SharedTokenManager.getInstance()<br/>g4f/Provider/qwen/sharedTokenManager.py:56-61"]
        CheckReload["checkAndReloadIfNeeded()<br/>g4f/Provider/qwen/sharedTokenManager.py:115-133"]
        GetValidCreds["getValidCredentials()<br/>g4f/Provider/qwen/sharedTokenManager.py:88-114"]
        IsValid["isTokenValid()<br/>g4f/Provider/qwen/sharedTokenManager.py"]
    end

    subgraph "Token Refresh & Persistence"
        RefreshPromise["performTokenRefresh()<br/>g4f/Provider/qwen/sharedTokenManager.py:168-191"]
        OAuthClient["QwenOAuth2Client.refreshAccessToken()<br/>g4f/Provider/qwen/qwenOAuth2.py:155-176"]
        SaveCreds["saveCredentialsToFile()<br/>g4f/Provider/github/sharedTokenManager.py:163-174"]
    end

    GetCreds --> GetValidToken
    GetValidToken --> ManagerInstance
    ManagerInstance --> GetValidCreds
    GetValidCreds --> CheckReload
    CheckReload --> IsValid
    IsValid -->|Expired/Missing| RefreshPromise
    RefreshPromise --> OAuthClient
    OAuthClient --> SaveCreds
```

Sources: `[g4f/Provider/qwen/sharedTokenManager.py:88-191]`, `[g4f/Provider/qwen/qwenContentGenerator.py:27-37]`, `[g4f/Provider/qwen/qwenOAuth2.py:155-176]`

---

## Credential File Layout & Structures

Credentials are serialized to JSON files within provider-specific configuration directories (e.g., `~/.qwen/` or `~/.github-copilot/`) `[g4f/Provider/qwen/sharedTokenManager.py:14-16]`, `[g4f/Provider/github/sharedTokenManager.py:12-14]`.

### Credential Fields

| Field | Type | Description |
|-------|------|-------------|
| `access_token` | `str` | Bearer token used for model API requests `[g4f/Provider/qwen/sharedTokenManager.py:159]()` |
| `refresh_token` | `str` | Token used to request new access tokens upon expiration `[g4f/Provider/qwen/sharedTokenManager.py:159]()` |
| `token_type` | `str` | Type of token (typically `Bearer`) `[g4f/Provider/qwen/sharedTokenManager.py:159]()` |
| `expiry_date` | `int` | Epoch timestamp in milliseconds indicating when the token expires `[g4f/Provider/qwen/sharedTokenManager.py:162-165]()` |
| `resource_url` | `str` | Optional base endpoint override returned by the auth server `[g4f/Provider/qwen/QwenCode.py:187]()` |

Sources: `[g4f/Provider/qwen/sharedTokenManager.py:156-166]`, `[g4f/Provider/github/sharedTokenManager.py:112-119]`

---

## OAuth Device Flow & Interactive Login

Providers such as `QwenCode` and `GithubCopilot` support interactive device code authentication flows, allowing users to authenticate via their browser.

### Device Flow Architecture (Code Entity Space)

```mermaid
graph TB
    subgraph "CLI / Entrypoint"
        LoginCLI["QwenCode.login()<br/>g4f/Provider/qwen/QwenCode.py:83-107"]
        LaunchBrowser["launch_browser_for_oauth()<br/>g4f/Provider/qwen/oauthFlow.py:16-101"]
    end

    subgraph "OAuth Client"
        ReqDevice["requestDeviceAuthorization()<br/>g4f/Provider/qwen/qwenOAuth2.py:97-125"]
        OpenWeb["webbrowser.open()<br/>g4f/Provider/qwen/oauthFlow.py:49"]
        PollToken["pollDeviceToken()<br/>g4f/Provider/qwen/oauthFlow.py:66-71"]
    end

    subgraph "Persistence"
        SharedMgr["SharedTokenManager.saveCredentialsToFile()<br/>g4f/Provider/github/sharedTokenManager.py:163-174"]
    end

    LoginCLI --> LaunchBrowser
    LaunchBrowser --> ReqDevice
    ReqDevice --> OpenWeb
    OpenWeb --> PollToken
    PollToken -->|Success| SharedMgr
```

Sources: `[g4f/Provider/qwen/QwenCode.py:83-107]`, `[g4f/Provider/qwen/oauthFlow.py:16-101]`, `[g4f/Provider/qwen/qwenOAuth2.py:97-154]`

### PKCE & Security Parameters
For OAuth flows requiring PKCE (Proof Key for Code Exchange), `generatePKCEPair()` creates secure code verifiers and SHA256 code challenges `[g4f/Provider/qwen/qwenOAuth2.py:39-43]` to prevent interception during authorization code exchange.

Sources: `[g4f/Provider/qwen/qwenOAuth2.py:28-43]`, `[g4f/Provider/qwen/oauthFlow.py:17-20]`

---

## Error Handling & Fallback Strategies

When token validation or API execution fails, the system executes robust fallback and recovery logic:

1. **`TokenManagerError` Catching**: If an API request raises a `TokenManagerError`, `QwenCode.create_async_generator()` catches the exception, forces a credential refresh via `shared_manager.getValidCredentials(..., True)`, and retries the request with updated credentials `[g4f/Provider/qwen/QwenCode.py:60-78]`.
2. **File Access & JSON Validation Errors**: The `SharedTokenManager` handles missing files, permission errors, and corrupted JSON formats by raising distinct error types (`TokenError.FILE_ACCESS_ERROR`) and resetting internal memory caches `[g4f/Provider/qwen/sharedTokenManager.py:134-155]`.

Sources: `[g4f/Provider/qwen/QwenCode.py:44-80]`, `[g4f/Provider/qwen/sharedTokenManager.py:26-41]`, `[g4f/Provider/qwen/sharedTokenManager.py:134-155]`

---

# Page: Provider Helpers & Utilities

# Provider Helpers & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/base_provider.py](g4f/Provider/base_provider.py)
- [g4f/Provider/helper.py](g4f/Provider/helper.py)
- [g4f/Provider/openai/new.py](g4f/Provider/openai/new.py)
- [g4f/errors.py](g4f/errors.py)
- [g4f/typing.py](g4f/typing.py)

</details>



This page documents the shared utility functions, typing definitions, exception hierarchies, and helper modules used across g4f providers, APIs, and client libraries. These utilities provide common functionality for message formatting, cookie management, request processing, proof-of-work generation, and error handling.

## Helper Import Architecture

The g4f codebase uses a centralized import system to provide provider implementations with convenient access to commonly used utilities. The primary entry point for providers is `g4f/Provider/helper.py`, which re-exports functions from `g4f/providers/helper.py` and integrates them with `get_cookies` and request connectors [g4f/Provider/helper.py:1-3](). Similarly, `g4f/Provider/base_provider.py` bridges core provider base classes with helper functions like `get_cookies` and `format_prompt` [g4f/Provider/base_provider.py:1-4]().

**Diagram: Helper Import Architecture**

```mermaid
graph TB
    subgraph "Provider Layer [g4f/Provider/]"
        helper_proxy["helper.py"]
        base_prov["base_provider.py"]
    end
    
    subgraph "Core Utilities [g4f/]"
        typing_mod["typing.py"]
        errors_mod["errors.py"]
        cookies_mod["cookies.py"]
    end
    
    subgraph "Requests [g4f/requests/]"
        aiohttp_mod["aiohttp.py"]
    end
    
    helper_proxy --> cookies_mod
    helper_proxy --> aiohttp_mod
    base_prov --> helper_proxy
    base_prov --> typing_mod
```

**Sources:** [g4f/Provider/helper.py:1-3](), [g4f/Provider/base_provider.py:1-4]()

## Typing Definitions (`g4f/typing.py`)

The `g4f/typing.py` module establishes centralized type hints and structural schemas used throughout the client and provider layers.

### Key Type Structures

*   **`SHA256` & `Cookies`**: `NewType` and `Dict` definitions representing cryptographic hashes and cookie mappings (`Dict[str, str]`) [g4f/typing.py:37-40]().
*   **`CreateResult` & `AsyncResult`**: Iterator and async iterator definitions yielding strings or `ResponseType` objects from provider generators [g4f/typing.py:44-45]().
*   **`ContentPart` & `Message`**: `TypedDict` definitions specifying message structure, supporting text content, image URLs, audio inputs, and bucket identifiers [g4f/typing.py:53-78]().
*   **`ImageType`**: Union type supporting paths, raw bytes, file-like objects, `PILImage`, and path-like objects [g4f/typing.py:85]().

**Sources:** [g4f/typing.py:1-115]()

## Error Hierarchy (`g4f/errors.py`)

All g4f-specific exceptions inherit from a common base class, enabling predictable error handling and fallback routing across provider implementations.

### Exception Tree

*   **`G4FError`**: Root exception class for all library errors [g4f/errors.py:1-4]().
*   **Provider Errors**: `ProviderNotFoundError`, `ProviderNotWorkingError`, `StreamNotSupportedError`, and `ProviderException` [g4f/errors.py:7-22](), [g4f/errors.py:133-136]().
*   **Model Errors**: `ModelNotFoundError` and `ModelNotAllowedError` [g4f/errors.py:25-34]().
*   **Retry & Flow Control**: `RetryProviderError` and `RetryNoProviderError` [g4f/errors.py:37-46]().
*   **Authentication & Access**: `MissingAuthError`, `PaymentRequiredError`, `NoValidHarFileError`, and `ConversationLimitError` [g4f/errors.py:67-76](), [g4f/errors.py:115-118](), [g4f/errors.py:127-130]().
*   **Response & HTTP Status Errors**: `ResponseError`, `ResponseStatusError`, `CloudflareError`, `BadRequestError`, and `RateLimitError` [g4f/errors.py:85-112]().

**Sources:** [g4f/errors.py:1-136]()

## OpenAI Specific Utilities & Proof-of-Work

Providers interacting with protected endpoints (such as OpenAI-backed services) rely on proof-of-work generation and environmental fingerprint structures defined in `g4f/Provider/openai/new.py`.

### Proof-of-Work Parameters
The module establishes browser emulation constants, including hardware concurrency cores (`cores = [16, 24, 32]`), screen dimension profiles (`screens = [3000, 4000, 6000]`), attempt limits (`maxAttempts = 500000`), and extensive `navigator_keys` and `window_keys` arrays to mimic valid client runtimes [g4f/Provider/openai/new.py:15-191]().

**Sources:** [g4f/Provider/openai/new.py:1-191]()

## Data Flow: Typing & Error Propagation

The following diagram bridges the Natural Language space (User Request Execution) to the Code Entity space (`g4f/typing.py` and `g4f/errors.py`).

```mermaid
sequenceDiagram
    participant Client as ClientCode
    participant Provider as BaseProvider
    participant Typing as g4f/typing.py
    participant Errors as g4f/errors.py

    Client->>Provider: create_completion(model, messages: Messages)
    Note over Provider, Typing: Validates against Messages & ContentPart schemas
    Provider->>Provider: Execute request logic
    alt Rate Limit Exceeded
        Provider-->>Client: Raise RateLimitError
    else Model Unavailable
        Provider-->>Client: Raise ModelNotFoundError
    else Success
        Provider-->>Client: Yield AsyncResult / CreateResult
    end
```

**Sources:** [g4f/typing.py:44-80](), [g4f/errors.py:25-28](), [g4f/errors.py:109-112]()

## Data Flow: Provider Utility Resolution

The following diagram maps natural language invocation of provider helper modules to the concrete execution entities in `g4f/Provider/helper.py`.

```mermaid
graph TD
    UserReq["User Request"] --> Proxy["g4f/Provider/helper.py"]
    Proxy --> CookieUtil["get_cookies() / get_cookies_async()"]
    Proxy --> ConnUtil["get_connector()"]
    CookieUtil --> CookieStore["Cookie Management System"]
    ConnUtil --> NetworkLayer["g4f/requests/aiohttp.py"]
```

**Sources:** [g4f/Provider/helper.py:1-3]()

---

# Page: Creating Custom Providers

# Creating Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/api-route.md](docs/api-route.md)
- [etc/testing/test_chat_completion.py](etc/testing/test_chat_completion.py)
- [etc/testing/test_provider_urls.py](etc/testing/test_provider_urls.py)
- [etc/tool/create_provider.py](etc/tool/create_provider.py)
- [etc/unittest/test_api_route.py](etc/unittest/test_api_route.py)
- [g4f/Provider/extra/APIRoute.py](g4f/Provider/extra/APIRoute.py)
- [g4f/Provider/needs_auth/Custom.py](g4f/Provider/needs_auth/Custom.py)

</details>



This page provides a practical guide for creating custom provider integrations in `g4f`. A provider is a class that implements communication with an AI service API, enabling `g4f` to route requests to that service. Custom providers allow you to integrate additional AI services or create specialized wrappers around existing APIs.

For information about the internal provider architecture and base classes, see [7.4 Provider Base Classes](). For contributor guidelines on adding providers to the main repository, see [13.3 Adding New Providers](). For information about the `OpenaiTemplate` reusable base class, see [8.1 OpenaiTemplate System]().

Sources: [g4f/Provider/base_provider.py:1-4](), [g4f/Provider/needs_auth/Custom.py:3-6]()

---

## Provider Class Hierarchy

The `g4f` provider system uses a multi-level inheritance hierarchy with mixins for composing functionality. Most modern providers inherit from `AsyncGeneratorProvider` to support streaming and asynchronous execution.

### Code Entity Space to System Architecture

The following diagram maps the Python classes found in the codebase to their roles in the provider architecture.

```mermaid
graph TB
    BaseProvider["BaseProvider<br/>(g4f.providers.base_provider)"]
    AsyncGeneratorProvider["AsyncGeneratorProvider<br/>(g4f.Provider.base_provider)"]
    ProviderModelMixin["ProviderModelMixin<br/>(g4f.Provider.base_provider)"]
    OpenaiTemplate["OpenaiTemplate<br/>(g4f.Provider.template.OpenaiTemplate)"]
    
    subgraph "Custom_Implementation_Space"
        CustomProvider["YourCustomProvider<br/>(g4f.Provider.YourName)"]
        CustomTemplate["Custom<br/>(g4f.Provider.needs_auth.Custom)"]
        APIRouteProvider["APIRoute<br/>(g4f.Provider.extra.APIRoute)"]
    end

    BaseProvider --> AsyncGeneratorProvider
    AsyncGeneratorProvider --> CustomProvider
    ProviderModelMixin --> CustomProvider
    
    OpenaiTemplate --> CustomTemplate
    OpenaiTemplate --> APIRouteProvider
    
    CustomProvider -.-> create_async_generator["create_async_generator()"]
    CustomTemplate -.-> get_models["get_models()"]
    APIRouteProvider -.-> get_models["get_models()"]
```

**Key Classes:**

| Class | Purpose | Source |
|-------|---------|--------|
| `AsyncGeneratorProvider` | Base for all async providers; handles the `create_async_generator` protocol. | [g4f/Provider/base_provider.py:1-1]() |
| `ProviderModelMixin` | Mixin providing model management capabilities like aliases and validation. | [g4f/Provider/base_provider.py:1-1]() |
| `OpenaiTemplate` | Template for providers that use an OpenAI-compatible API structure. | [g4f/Provider/needs_auth/Custom.py:3-3]() |
| `Custom` | Implementation for local or user-defined OpenAI-compatible endpoints. | [g4f/Provider/needs_auth/Custom.py:6-28]() |
| `APIRoute` | Extra OpenAI-compatible provider using API keys and remote gateways. | [g4f/Provider/extra/APIRoute.py:6-14]() |

Sources: [g4f/Provider/base_provider.py:1-4](), [g4f/Provider/needs_auth/Custom.py:1-31](), [g4f/Provider/extra/APIRoute.py:1-14]()

---

## Using the Provider Creation Tool

The codebase includes a utility script `etc/tool/create_provider.py` that can automatically generate a provider implementation using a cURL command and LLM-assisted code generation.

### Automated Workflow

```mermaid
graph TD
    User["User"] --> CURL["Provide cURL Command"]
    User --> Name["Provide Provider Name"]
    
    subgraph "etc_tool_create_provider_py"
        Input["input_command()"]
        Prompt["Generate Prompt with<br/>example template"]
        LLM["g4f.ChatCompletion.create()"]
        Write["Write to g4f/Provider/{name}.py"]
    end
    
    CURL --> Input
    Name --> Input
    Input --> Prompt
    Prompt --> LLM
    LLM --> Write
    Write --> Reg["Append to g4f/Provider/__init__.py"]
```

**Implementation Details:**
- The tool uses a template defined in `etc/tool/create_provider.py` [etc/tool/create_provider.py:39-102]() to guide the LLM.
- It automatically replaces hardcoded prompts with `format_prompt(messages)` [etc/tool/create_provider.py:118-118]().
- It registers the new provider by appending an import statement to `g4f/Provider/__init__.py` [etc/tool/create_provider.py:139-140]().
- It leverages existing authentication by calling `read_cookie_files()` [etc/tool/create_provider.py:13-15]().

Sources: [etc/tool/create_provider.py:1-143]()

---

## Manual Implementation Example

When creating a provider manually, you must implement the `create_async_generator` method. This method is responsible for the network request and yielding chunks of the response.

### Minimal Custom Provider Template

```python
from __future__ import annotations
from aiohttp import ClientSession
from ..typing import AsyncResult, Messages
from .base_provider import AsyncGeneratorProvider, ProviderModelMixin
from .helper import format_prompt

class MyNewProvider(AsyncGeneratorProvider, ProviderModelMixin):
    label = "My Provider Label"
    url = "https://example.com"
    working = True
    supports_stream = True
    
    models = ['gpt-3.5-turbo', 'gpt-4']
    
    @classmethod
    async def create_async_generator(
        cls,
        model: str,
        messages: Messages,
        proxy: str = None,
        **kwargs
    ) -> AsyncResult:
        headers = {"Accept": "application/json"}
        async with ClientSession(headers=headers) as session:
            prompt = format_prompt(messages)
            data = {
                "prompt": prompt,
                "model": model,
            }
            async with session.post(f"{cls.url}/api/chat", json=data, proxy=proxy) as response:
                response.raise_for_status()
                async for chunk in response.content:
                    if chunk:
                        yield chunk.decode()
```

**Key Implementation Details:**
- **`format_prompt(messages)`**: Converts the list of message objects into a single string if the target API requires a raw prompt [g4f/Provider/helper.py:1-3](), [etc/tool/create_provider.py:92-92]().
- **`AsyncResult`**: The return type hint for the generator, yielding `str` or `ResponseType` [g4f/typing.py:45-45]().
- **`ClientSession`**: It is recommended to use `aiohttp.ClientSession` for asynchronous HTTP requests [etc/tool/create_provider.py:42-42]().
- **`Messages`**: A list of `Message` typed dictionaries representing the conversation history [g4f/typing.py:73-80]().

Sources: [etc/tool/create_provider.py:39-102](), [g4f/typing.py:45-80](), [g4f/Provider/helper.py:1-3]()

---

## Implementing OpenAI-Compatible & API Route Providers

For providers that follow the OpenAI API specification or require authenticated gateway routing (such as `APIRoute`), inheriting from `OpenaiTemplate` is the preferred approach.

### Custom OpenAI Provider Example
The `Custom` provider in `g4f/Provider/needs_auth/Custom.py` demonstrates how to wrap a local or custom OpenAI-compatible endpoint. Similarly, `APIRoute` in `g4f/Provider/extra/APIRoute.py` configures a remote OpenAI-compatible gateway requiring API keys.

```python
class Custom(OpenaiTemplate):
    label = "Custom Provider"
    working = True
    needs_auth = False
    models_needs_auth = False
    base_url = "http://localhost:8080/v1"
    sort_models = False

    @classmethod
    def get_models(cls, api_key: str = None, base_url: str = None, **kwargs) -> list[str]:
        if cls.models:
            return cls.models
        try:
            return super().get_models(api_key=api_key, base_url=base_url, **kwargs)
        except Exception as e:
            if base_url is None:
                return []
            raise e
```

**Error Handling & Authentication:**
- The implementation in `Custom.py` includes logic to silently ignore errors when `base_url` is not provided, preventing log flooding if a local endpoint is missing [g4f/Provider/needs_auth/Custom.py:22-27]().
- Providers like `APIRoute` inherit auth environment variable conventions (e.g., `APIROUTE_API_KEY`) and handle dynamic model discovery via `OpenaiTemplate.get_models()` [etc/unittest/test_api_route.py:23-46](), [docs/api-route.md:3-35]().

Sources: [g4f/Provider/needs_auth/Custom.py:6-32](), [g4f/Provider/extra/APIRoute.py:1-14](), [docs/api-route.md:1-50]()

---

## Testing New Providers

Once a provider is implemented, it should be tested using the internal testing scripts to ensure compatibility with the `ChatCompletion` interface and URL health.

### Testing Pipeline

```mermaid
sequenceDiagram
    participant Test as etc/testing/test_chat_completion.py
    participant CC as g4f.ChatCompletion
    participant Prov as YourCustomProvider
    
    Test->>CC: "create(model, provider=Prov, messages, stream=True)"
    CC->>Prov: "create_async_generator()"
    loop "Streaming"
        Prov-->>CC: "yield chunk"
        CC-->>Test: "print(response)"
    end
    
    Test->>CC: "create_async(model, provider=Prov, messages)"
    CC->>Prov: "create_async_generator()"
    Prov-->>CC: "return Full String"
    CC-->>Test: "print(create_async: response)"
```

**Testing Methods:**
1. **Synchronous Streaming**: Using `g4f.ChatCompletion.create` with `stream=True` [etc/testing/test_chat_completion.py:9-16]().
2. **Asynchronous Call**: Using `await g4f.ChatCompletion.create_async` [etc/testing/test_chat_completion.py:19-25]().
3. **Homepage URL Checks**: Using `etc.testing.test_provider_urls` to verify service availability and HTTP responses [etc/testing/test_provider_urls.py:1-59]().

Sources: [etc/testing/test_chat_completion.py:1-28](), [etc/testing/test_provider_urls.py:1-59]()

---

## Error Handling

Providers should raise appropriate exceptions from `g4f.errors` when encountering issues.

| Exception | Usage |
|-----------|-------|
| `ProviderNotWorkingError` | When the service is down or failing [g4f/errors.py:13-16](). |
| `MissingAuthError` | When required credentials are not provided [g4f/errors.py:67-70](). |
| `RateLimitError` | When the provider's rate limit is exceeded [g4f/errors.py:109-112](). |
| `ResponseStatusError` | When an HTTP request returns a non-success status code [g4f/errors.py:91-94](). |

Sources: [g4f/errors.py:1-136]()

---

# Page: Local Inference Providers

# Local Inference Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Pollinations.py](g4f/Provider/Pollinations.py)
- [g4f/Provider/Qwen.py](g4f/Provider/Qwen.py)
- [g4f/Provider/local/Ollama.py](g4f/Provider/local/Ollama.py)
- [g4f/Provider/needs_auth/Azure.py](g4f/Provider/needs_auth/Azure.py)
- [g4f/Provider/needs_auth/GeminiPro.py](g4f/Provider/needs_auth/GeminiPro.py)
- [g4f/Provider/needs_auth/Groq.py](g4f/Provider/needs_auth/Groq.py)
- [g4f/Provider/needs_auth/Nvidia.py](g4f/Provider/needs_auth/Nvidia.py)
- [g4f/Provider/needs_auth/OpenRouter.py](g4f/Provider/needs_auth/OpenRouter.py)
- [g4f/Provider/needs_auth/OpenaiAccount.py](g4f/Provider/needs_auth/OpenaiAccount.py)
- [g4f/local/__init__.py](g4f/local/__init__.py)

</details>



## Purpose and Scope

This page documents local inference providers that run AI models on local infrastructure rather than cloud APIs. The primary local provider is `Ollama`, located at [g4f/Provider/local/Ollama.py](), which supports both locally-installed models and remote Ollama registry models through a dual-mode architecture. The codebase also includes a `LocalClient` in [g4f/local/__init__.py]() designed for interacting with local model environments. Additionally, private cloud options such as `Azure` configured via local endpoint routing are covered.

---

## Ollama Provider Architecture

The `Ollama` class ([g4f/Provider/local/Ollama.py:18]()) extends `OpenaiTemplate` ([g4f/Provider/template/OpenaiTemplate.py:17]()) to provide local model inference capabilities. Unlike cloud providers that require API keys and external network calls, `Ollama` connects to a locally-running Ollama server instance while maintaining a fallback to a remote API.

### Class Structure

Diagram: Ollama Class and Template Inheritance
```mermaid
classDiagram
    class "OpenaiTemplate" {
        +base_url: str
        +backup_url: str
        +needs_auth: bool
        +get_models(api_key, base_url) list
        +create_async_generator() AsyncResult
    }
    
    class "Ollama" {
        +label: "Ollama 🦙"
        +base_url: "https://ollama.com"
        +backup_url: "https://g4f.space/api/ollama"
        +needs_auth: False
        +local_models: list~str~
        +model_aliases: dict
        +get_quota(api_key) dict
        +get_models(api_key, base_url) list
        +create_async_generator(model, messages) AsyncResult
    }
    
    "OpenaiTemplate" <|-- "Ollama"
    
    note for "Ollama" "Dual-mode provider:\n- Local: /api/chat endpoint via LocalBaseUrl\n- Remote: backup_url proxy"
```
Sources: [g4f/Provider/local/Ollama.py:18-28](), [g4f/Provider/local/Ollama.py:121-128]()

**Key Attributes:**

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `label` | `"Ollama 🦙"` | Display name in provider selection [g4f/Provider/local/Ollama.py:19]() |
| `backup_url` | `"https://g4f.space/api/ollama"` | Backup URL for remote models [g4f/Provider/local/Ollama.py:21]() |
| `needs_auth` | `False` | No authentication required for local use [g4f/Provider/local/Ollama.py:24]() |
| `local_models` | `[]` | List of locally-installed models [g4f/Provider/local/Ollama.py:25]() |
| `model_aliases` | `{"gpt-oss-120b": "gpt-oss:120b", ...}` | Model name mappings [g4f/Provider/local/Ollama.py:26]() |

Sources: [g4f/Provider/local/Ollama.py:18-28]()

---

## Model Discovery System

The `get_models()` method ([g4f/Provider/local/Ollama.py:131-157]()) implements a two-phase discovery system that queries both the remote Ollama registry and the local Ollama server (`http://{host}:{port}/api/tags`).

### Discovery Flow

Diagram: Ollama Model Discovery Code Flow
```mermaid
sequenceDiagram
    participant "Caller" as Caller
    participant "Ollama.get_models()" as OllamaGetModels
    participant "requests.get" as RemoteAPI
    participant "Ollama.get_local_base_url()" as LocalHostHelper
    participant "Local Ollama Server" as LocalAPI
    
    Caller->>OllamaGetModels: get_models(api_key, base_url)
    
    alt cls.models not cached
        OllamaGetModels->>RemoteAPI: GET https://ollama.com/api/tags
        RemoteAPI-->>OllamaGetModels: {"models": [...]}
        OllamaGetModels->>OllamaGetModels: cls.models = [model["name"] for model in models]
        
        OllamaGetModels->>LocalHostHelper: get_local_base_url()
        LocalHostHelper-->>OllamaGetModels: base_url /v1
        
        OllamaGetModels->>LocalAPI: GET http://{host}:{port}/api/tags
        
        alt Local server responds
            LocalAPI-->>OllamaGetModels: {"models": [...]}
            OllamaGetModels->>OllamaGetModels: cls.local_models = [model["name"] for model in models]
            OllamaGetModels->>OllamaGetModels: cls.models += cls.local_models
        end
    end
    
    OllamaGetModels-->>Caller: return cls.models
```
Sources: [g4f/Provider/local/Ollama.py:121-157]()

### Model Lists

The provider maintains two separate model lists:

| List | Variable | Population Source | Purpose |
|------|----------|------------------|---------|
| Remote Models | `cls.models` | `https://ollama.com/api/tags` | Models available via Ollama registry [g4f/Provider/local/Ollama.py:136-141]() |
| Local Models | `cls.local_models` | `http://{host}:{port}/api/tags` | Models installed on local Ollama server [g4f/Provider/local/Ollama.py:147-154]() |

Sources: [g4f/Provider/local/Ollama.py:131-157]()

---

## Quota and Usage Tracking

Ollama includes a `get_quota` method ([g4f/Provider/local/Ollama.py:30-118]()) that scrapes the Ollama settings page to retrieve session and hourly usage metrics.

### Quota Extraction Logic

The method performs the following steps:
1. Fetches the session cookie using `get_cookies("ollama.com")` [g4f/Provider/local/Ollama.py:31-33]().
2. Performs a GET request to `https://ollama.com/settings` [g4f/Provider/local/Ollama.py:38-47]().
3. Validates authentication by checking for "sign in" or "log in" strings in the HTML [g4f/Provider/local/Ollama.py:50-76]().
4. Uses Regex to extract usage percentages and reset times for "Session usage", "Hourly usage", and "Weekly usage" [g4f/Provider/local/Ollama.py:77-98]().
5. Specifically checks for "Premium requests" usage [g4f/Provider/local/Ollama.py:99-111]().

Sources: [g4f/Provider/local/Ollama.py:30-118]()

---

## Local Execution Path

When `model in cls.local_models` evaluates to `True`, the provider bypasses the cloud API and uses the local instance.

### Dual-Mode Logic

Diagram: Ollama Execution Routing
```mermaid
flowchart TD
    Start["Ollama.create_async_generator(model, messages)"] --> CheckLocal{"model in cls.local_models?"}
    
    subgraph LocalExecution ["Local Execution Code Entities"]
        LocalHost["Ollama.get_local_base_url()"]
        LocalURL["base_url = http://{host}:{port}/v1"]
    end
    
    subgraph RemoteExecution ["Remote Execution Code Entities"]
        RemoteURL["base_url = cls.backup_url"]
    end
    
    CheckLocal -->|"Yes"| LocalHost
    CheckLocal -->|"No"| RemoteURL
    
    LocalURL --> SuperCall["OpenaiTemplate.create_async_generator()"]
    RemoteURL --> SuperCall
    
    SuperCall --> Yield["yield chunks"]
```
Sources: [g4f/Provider/local/Ollama.py:121-128](), [g4f/Provider/local/Ollama.py:159-178]()

**Implementation Details:**
- **Local Mode:** Sets `base_url` to the local address (default `http://localhost:11434/v1`) via `get_local_base_url()` [g4f/Provider/local/Ollama.py:121-128]().
- **Remote Mode:** Sets `base_url` to `cls.backup_url` (`https://g4f.space/api/ollama`) [g4f/Provider/local/Ollama.py:21]().
- Both paths call `super().create_async_generator()` to utilize the `OpenaiTemplate` request streaming logic.

Sources: [g4f/Provider/local/Ollama.py:121-128](), [g4f/Provider/local/Ollama.py:159-178]()

---

## Local Client Implementation

The `LocalClient` class in [g4f/local/__init__.py:10]() provides a simplified interface for local-only interactions, abstracting the underlying `LocalProvider` and model registry.

### Component Interaction

Diagram: LocalClient and Completions Architecture
```mermaid
sequenceDiagram
    participant "Application" as App
    participant "g4f.local.LocalClient" as LC
    participant "g4f.locals.models.get_models" as M
    participant "g4f.local.Completions" as C
    participant "g4f.locals.provider.LocalProvider" as LP
    
    App->>LC: LocalClient()
    App->>LC: list_models()
    LC->>M: get_models()
    M-->>LC: list[models]
    App->>LC: chat.completions.create(messages, model)
    LC->>C: create(messages, model)
    C->>LP: create_completion(model, messages, ...)
    LP-->>C: response generator
    C-->>App: IterResponse
```
Sources: [g4f/local/__init__.py:10-52]()

**Key Classes and Functions:**
- `LocalClient`: Main entry point, initializes a `Chat` object [g4f/local/__init__.py:10-12]().
- `LocalClient.list_models()`: Static method that calls `get_models()` from the `locals` module [g4f/local/__init__.py:14-16]().
- `Completions.create()`: Processes completion requests by calling `LocalProvider.create_completion` and formatting the output via `iter_response` [g4f/local/__init__.py:23-45]().

Sources: [g4f/local/__init__.py:10-52]()

---

## Azure Provider (Local/Private Configuration)

The `Azure` provider ([g4f/Provider/needs_auth/Azure.py:15]()) is often used for private or local enterprise deployments of OpenAI models. It supports complex routing via environment variables.

### Azure Configuration and Routing

Azure allows mapping specific models to distinct API endpoints and keys using environment variables:

| Variable | Type | Description |
|----------|------|-------------|
| `AZURE_API_KEYS` | JSON String | Dictionary mapping model names to API keys [g4f/Provider/needs_auth/Azure.py:37-42](). |
| `AZURE_ROUTES` | JSON String | Dictionary mapping model names to specific endpoint URLs [g4f/Provider/needs_auth/Azure.py:43-51](). |
| `AZURE_DEFAULT_MODEL`| String | Default model if none is provided [g4f/Provider/needs_auth/Azure.py:70](). |

### Azure Image Generation Flow

The Azure provider includes specific logic for image generation if the `api_endpoint` contains `/images/` [g4f/Provider/needs_auth/Azure.py:87]().

Sources: [g4f/Provider/needs_auth/Azure.py:15-134]()

---

## Configuration Summary

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `OLLAMA_HOST` | `localhost` | Host for the local Ollama API [g4f/Provider/local/Ollama.py:122]() |
| `OLLAMA_PORT` | `11434` | Port for the local Ollama API [g4f/Provider/local/Ollama.py:123]() |
| `AZURE_API_KEYS` | N/A | JSON string of keys for Azure provider [g4f/Provider/needs_auth/Azure.py:37]() |
| `AZURE_ROUTES` | N/A | JSON mapping of models to endpoints [g4f/Provider/needs_auth/Azure.py:43]() |
| `AZURE_DEFAULT_MODEL`| N/A | Fallback model for Azure if none specified [g4f/Provider/needs_auth/Azure.py:70]() |

Sources: [g4f/Provider/local/Ollama.py:122-123](), [g4f/Provider/needs_auth/Azure.py:37-70]()

---

# Page: HuggingFace Providers

# HuggingFace Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/tool/md2html.py](etc/tool/md2html.py)
- [etc/tool/template.html](etc/tool/template.html)
- [g4f/Provider/hf_space/BlackForestLabs_Flux1KontextDev.py](g4f/Provider/hf_space/BlackForestLabs_Flux1KontextDev.py)
- [g4f/Provider/hf_space/__init__.py](g4f/Provider/hf_space/__init__.py)
- [g4f/Provider/needs_auth/hf/HuggingChat.py](g4f/Provider/needs_auth/hf/HuggingChat.py)
- [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py](g4f/Provider/needs_auth/hf/HuggingFaceMedia.py)
- [g4f/Provider/needs_auth/hf/__init__.py](g4f/Provider/needs_auth/hf/__init__.py)
- [g4f/Provider/needs_auth/hf/models.py](g4f/Provider/needs_auth/hf/models.py)

</details>



## Overview

This page documents the HuggingFace provider implementations, which enable access to models hosted on HuggingFace's platform. The g4f system utilizes several distinct access patterns to interface with HuggingFace:

- **`HuggingFace`**: The primary entry point and aggregator for HuggingFace services, coordinating between Inference APIs and Chat interfaces. It inherits from `OpenaiTemplate` to provide a standard interface. [g4f/Provider/needs_auth/hf/__init__.py:8-14]()
- **`HuggingChat`**: Authenticated access to HuggingFace's chat UI with conversation management, web search, reasoning, and image generation tools. [g4f/Provider/needs_auth/hf/HuggingChat.py:43-52]()
- **`HuggingFaceMedia`**: Specialized provider for text-to-image and text-to-video tasks using the HuggingFace router to distribute requests across various backends like Replicate and Together AI. [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:20-30]()
- **`HuggingSpace`**: A container provider that aggregates multiple specialized Gradio-based HuggingFace Spaces. [g4f/Provider/hf_space/__init__.py:15-28]()

Sources: [g4f/Provider/needs_auth/hf/__init__.py:8-14](), [g4f/Provider/needs_auth/hf/HuggingChat.py:43-52](), [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:20-30](), [g4f/Provider/hf_space/__init__.py:15-28]()

---

## HuggingFace Space Providers

Space providers interface with models hosted as interactive Gradio applications. The `HuggingSpace` class acts as a router for these specialized implementations. [g4f/Provider/hf_space/__init__.py:15-28]()

### Aggregator Logic
The `HuggingSpace` class dynamically collects models and parameters from its sub-providers:
- `get_models()`: Iterates through `cls.providers` (including `BlackForestLabs_Flux1Dev`, `BlackForestLabs_Flux1KontextDev`, `CohereForAI_C4AI_Command`, and `StabilityAI_SD35Large`) to build a comprehensive list of text and image models. [g4f/Provider/hf_space/__init__.py:38-60]()
- `create_async_generator()`: Shuffles the provider list using `random.shuffle(cls.providers)` and attempts to route the request to a provider that supports the requested model alias or model identifier. [g4f/Provider/hf_space/__init__.py:63-84]()

### Gradio Space Workflow
Implementations within the `hf_space` module typically follow a Gradio queue pattern, handling multipart file uploads, zero-GPU tokens, queue joining (`/gradio_api/queue/join`), and Server-Sent Events (`sse_stream`). [g4f/Provider/hf_space/BlackForestLabs_Flux1KontextDev.py:30-165]()

**Entity Mapping: HuggingSpace Routing Flow**

```mermaid
graph TD
    subgraph "Natural Language Space: Model Request Routing"
        UserRequest["User Request (model name & messages)"] --> HuggingSpaceGen["HuggingSpace.create_async_generator()"]
    end

    subgraph "Code Entity Space: Provider Aggregation"
        HuggingSpaceClass["HuggingSpace (AsyncGeneratorProvider, ProviderModelMixin)"] --> Shuffle["random.shuffle(cls.providers)"]
        Shuffle --> Iter["Iterate over cls.providers"]
        Iter --> Match{"Model Match Found?"}
        Match -- "Yes" --> SubProvider["Sub-provider create_async_generator()"]
        SubProvider --> FluxKontext["BlackForestLabs_Flux1KontextDev.create_async_generator()"]
    end

    HuggingSpaceGen --> HuggingSpaceClass
    FluxKontext --> GradioQueue["Gradio Queue /gradio_api/queue/join"]
```
Sources: [g4f/Provider/hf_space/__init__.py:15-84](), [g4f/Provider/hf_space/BlackForestLabs_Flux1KontextDev.py:30-165]()

---

## HuggingChat Implementation

`HuggingChat` is an `AsyncAuthedProvider` that requires authentication (cookies or API keys). It manages complex conversation states and supports advanced features like web search and reasoning tokens. [g4f/Provider/needs_auth/hf/HuggingChat.py:43-52]()

### Conversation Flow
1. **Authentication**: Uses `on_auth_async` to retrieve cookies via `nodriver` or environment variables [g4f/Provider/needs_auth/hf/HuggingChat.py:77-94]().
2. **Conversation Management**: The `Conversation` class tracks `conversationId` and `messageId` per model [g4f/Provider/needs_auth/hf/HuggingChat.py:38-41]().
3. **Multipart Request**: Sends the prompt and any media files using `CurlMime` for multipart/form-data support, including base64 encoded images via `merge_media` [g4f/Provider/needs_auth/hf/HuggingChat.py:151-158]().
4. **Stream Processing**: Parses a line-delimited JSON stream using `session.post` with `stream=True`, yielding `Reasoning`, `Sources`, `TitleGeneration`, or `ImageResponse` based on the `type` field [g4f/Provider/needs_auth/hf/HuggingChat.py:169-193]().

Sources: [g4f/Provider/needs_auth/hf/HuggingChat.py:38-193]()

---

## HuggingFace Media API

`HuggingFaceMedia` is a specialized router for multimodal tasks (text-to-image and text-to-video). It fetches a `provider_mapping` for a given model to determine which backend (e.g., "replicate", "together", "hf-inference") is currently "live". [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:20-30]()

### Generation Pipeline
- **Mapping**: The `get_mapping` method queries `https://huggingface.co/api/models/{model}?expand[]=inferenceProviderMapping` and filters for "live" status [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:96-118]().
- **Routing**: Requests are routed to the selected backend provider via `StreamSession` with the `Prefer: wait` header to handle long-running generation tasks [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:151-180]().
- **Task Detection**: Dynamically categorizes models into `image_models` and `video_models` based on the task returned by the API [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:81-90]().

**Entity Mapping: Media Generation Pipeline**

```mermaid
graph TD
    subgraph "Natural Language Space: Multimodal Request"
        TextPrompt["User Prompt (text-to-image / text-to-video)"] --> MediaGen["HuggingFaceMedia.create_async_generator()"]
    end

    subgraph "Code Entity Space: Media Routing & Mapping"
        MediaClass["HuggingFaceMedia (AsyncGeneratorProvider, ProviderModelMixin)"] --> GetMapping["HuggingFaceMedia.get_mapping()"]
        GetMapping --> APIQuery["GET https://huggingface.co/api/models/{model}"]
        APIQuery --> FilterLive["Filter inferenceProviderMapping (status == live)"]
        FilterLive --> SessionExec["StreamSession execution with Prefer: wait"]
        SessionExec --> ResponseGen["Yield ImageResponse / VideoResponse"]
    end

    MediaGen --> MediaClass
```
Sources: [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:20-182]()

---

## Response Types and Data Handling

The HuggingFace providers utilize a wide range of response objects to provide a rich user experience:

| Code Entity | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `Reasoning` | Displays "thinking" or status | Yielded in `HuggingChat` and `HuggingFaceMedia`. [g4f/Provider/needs_auth/hf/HuggingChat.py:197](), [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:13]() |
| `ImageResponse` | Final generated image | Yielded in `HuggingChat` and `HuggingFaceMedia`. [g4f/Provider/needs_auth/hf/HuggingChat.py:188](), [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:13]() |
| `VideoResponse` | Generated video content | Supported in `HuggingFaceMedia` for "text-to-video" tasks. [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:13]() |
| `Sources` | Web search citations | Extracted from `webSearch` type in `HuggingChat`. [g4f/Provider/needs_auth/hf/HuggingChat.py:193-194]() |
| `TitleGeneration` | Suggested chat title | Yielded by `HuggingChat` during session initialization. [g4f/Provider/needs_auth/hf/HuggingChat.py:195-196]() |

Sources: [g4f/Provider/needs_auth/hf/HuggingChat.py:169-199](), [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:13-30]()

---

## Model Discovery and Mapping

HuggingFace providers implement dynamic model discovery to keep up with trending models:
- **`HuggingFaceMedia.get_models()`**: Queries `https://huggingface.co/api/models?inference=warm&expand[]=inferenceProviderMapping` to find models with live inference providers [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:33-53]().
- **Model Aliases**: The `image_model_aliases` dictionary translates generic names (e.g., `flux`, `sd-3.5-large`) to specific HF model IDs like `black-forest-labs/FLUX.1-dev` [g4f/Provider/needs_auth/hf/models.py:8-16]().

Sources: [g4f/Provider/needs_auth/hf/HuggingFaceMedia.py:33-93](), [g4f/Provider/needs_auth/hf/models.py:8-16]()

---

# Page: Search & Audio Providers

# Search & Audio Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/test_google_search.py](etc/unittest/test_google_search.py)
- [etc/unittest/test_tool_support_enhanced.py](etc/unittest/test_tool_support_enhanced.py)
- [g4f/Provider/audio/EdgeTTS.py](g4f/Provider/audio/EdgeTTS.py)
- [g4f/Provider/audio/PollinationsAudio.py](g4f/Provider/audio/PollinationsAudio.py)
- [g4f/Provider/audio/__init__.py](g4f/Provider/audio/__init__.py)
- [g4f/Provider/audio/gTTS.py](g4f/Provider/audio/gTTS.py)
- [g4f/Provider/glm/__init__.py](g4f/Provider/glm/__init__.py)
- [g4f/Provider/needs_auth/Cohere.py](g4f/Provider/needs_auth/Cohere.py)
- [g4f/Provider/needs_auth/Puter.py](g4f/Provider/needs_auth/Puter.py)
- [g4f/Provider/needs_auth/bing/create_images.py](g4f/Provider/needs_auth/bing/create_images.py)
- [g4f/Provider/search/GoogleAiMode.py](g4f/Provider/search/GoogleAiMode.py)
- [g4f/Provider/search/GoogleSearch.py](g4f/Provider/search/GoogleSearch.py)
- [g4f/tools/tool_support.py](g4f/tools/tool_support.py)

</details>



### Purpose & Scope
This page documents the implementation of search and audio providers within the `g4f` (GPT4Free) framework. Search providers like `GoogleSearch` and `GoogleAiMode` leverage browser automation (`CDPSession`) to retrieve live search results and AI-generated summaries from web search engines. Audio providers like `EdgeTTS` and `PollinationsAudio` convert text inputs into synthesized speech streams or handle audio-to-text transcriptions, integrating media storage and response generation.

---

### 1. Search Providers Architecture

Search providers in `g4f` extend `AsyncGeneratorProvider` and `ProviderModelMixin` to inject real-time web search capabilities into LLM pipelines or return raw `SearchResults` objects. Unlike standard API-backed providers, search providers utilize a CDP (Chrome DevTools Protocol) session manager (`CDPSession`) to interact directly with web interfaces without requiring external search API keys.

```mermaid
graph TD
    A["UserPrompt"] --> B["GoogleSearch"]
    A --> C["GoogleAiMode"]
    B --> D["CDPSession"]
    C --> D
    D --> E["NavigateAndExtract"]
    E --> F["SearchResults"]
    E --> G["AIModelTextStream"]

    subcode["Code Entities"]
    sub1["g4f/Provider/search/GoogleSearch.py"]
    sub2["g4f/Provider/search/GoogleAiMode.py"]
    sub3["g4f/requests/cdp.py"]
    end
```

Sources: `[g4f/Provider/search/GoogleSearch.py:1-23]`, `[g4f/Provider/search/GoogleAiMode.py:1-23]()`

---

### 2. Google Search Implementation (`GoogleSearch`)

The `GoogleSearch` provider extracts organic web search results by controlling a browser session via `CDPSession`.

#### Key Execution Flow
1. **Query Extraction**: `get_last_user_message(messages)` extracts the target search string from the message payload `[g4f/Provider/search/GoogleSearch.py:31-31]()`.
2. **Session Initialization**: Instantiates `CDPSession()` and navigates to `https://google.com/search?q=...` `[g4f/Provider/search/GoogleSearch.py:34-40]()`.
3. **Result Polling**: Iterates up to 10 times, invoking `_read_search_results(session)` via JavaScript execution until valid SERP DOM elements are located `[g4f/Provider/search/GoogleSearch.py:50-60]()`.
4. **Data Formatting**: Yields a `SearchResults` response object followed by a formatted source link `[g4f/Provider/search/GoogleSearch.py:64-65]()`.

```mermaid
sequenceDiagram
    participant Client
    participant GoogleSearch
    participant CDPSession
    participant GoogleSERP

    Client->>GoogleSearch: create_async_generator(model, messages)
    GoogleSearch->>CDPSession: start()
    GoogleSearch->>CDPSession: navigate(search_url)
    Loop Until Results Found
        GoogleSearch->>CDPSession: evaluate_js(_read_search_results)
        CDPSession->>GoogleSERP: Query DOM ([data-snhf="0"], h3)
        GoogleSERP-->>CDPSession: Return Title, Link, Snippet
    end
    GoogleSearch-->>Client: Yield SearchResults object
```

Sources: `[g4f/Provider/search/GoogleSearch.py:14-122]()`, `[etc/unittest/test_google_search.py:1-90]()`

---

### 3. Google AI Mode Integration (`GoogleAiMode`)

`GoogleAiMode` inherits from `GoogleSearch` and requests Google's AI-powered search summaries (`ai-mode=true`) `[g4f/Provider/search/GoogleAiMode.py:14-22]()`.

#### Implementation Details
- **Navigation**: Navigates to the search URL with `ai-mode=true` parameters `[g4f/Provider/search/GoogleAiMode.py:32-39]()`.
- **Button Interaction**: Automatically clicks elements matching AI mode triggers or buttons `[g4f/Provider/search/GoogleAiMode.py:40-60]()`.
- **DOM Parsing**: Evaluates complex client-side JavaScript to extract structured text nodes from the root element `[decode-data-ved="1"]`, parsing inline strong tags and line breaks while filtering out system safety notices `[g4f/Provider/search/GoogleAiMode.py:62-101]()`.

Sources: `[g4f/Provider/search/GoogleAiMode.py:1-104]()`

---

### 4. Audio Providers Overview

Audio providers handle Text-to-Speech (TTS) synthesis and speech-to-text transcription. They interface with external libraries or services like Edge TTS, ElevenLabs, gTTS, and Pollinations Audio, returning `AudioResponse` objects pointing to local media assets.

```mermaid
graph TD
    A["AudioRequest"] --> B["EdgeTTS"]
    A --> C["PollinationsAudio"]
    B --> D["edge_tts.Communicate"]
    C --> E["gen.pollinations.ai"]
    D --> F["LocalMediaStorage"]
    E --> F
    F --> G["AudioResponse"]

    subcode["Code Entities"]
    sub1["g4f/Provider/audio/EdgeTTS.py"]
    sub2["g4f/Provider/audio/PollinationsAudio.py"]
    sub3["g4f/providers/response.py"]
    end
```

Sources: `[g4f/Provider/audio/__init__.py:1-6]()`

---

### 5. EdgeTTS Implementation (`EdgeTTS`)

The `EdgeTTS` provider wraps the `edge_tts` library to provide high-quality localized text-to-speech without API keys.

#### Key Functions & Classes
- `get_models()`: Initializes `VoicesManager` and loads available voices filtered by locale and language `[g4f/Provider/audio/EdgeTTS.py:31-37]()`.
- `create_async_generator()`: 
  1. Retrieves prompt text via `get_last_message(messages, prompt)` `[g4f/Provider/audio/EdgeTTS.py:49-51]()`.
  2. Resolves voice configurations (rate, volume, pitch) from the `audio` parameter dictionary `[g4f/Provider/audio/EdgeTTS.py:52-79]()`.
  3. Executes `edge_tts.Communicate` to stream and save the synthesized audio file to the local media directory `[g4f/Provider/audio/EdgeTTS.py:80-84]()`.
  4. Yields an `AudioResponse` containing the relative media path `[g4f/Provider/audio/EdgeTTS.py:85-85]()`.

Sources: `[g4f/Provider/audio/EdgeTTS.py:22-85]()`

---

### 6. Pollinations Audio Implementation (`PollinationsAudio`)

`PollinationsAudio` integrates with Pollinations AI endpoints to support multi-model TTS, background speech generation, and transcription.

#### Key Capabilities
- **Model Discovery**: Queries `https://gen.pollinations.ai/audio/models` to dynamically retrieve supported audio models and voice lists (`elevenlabs`, `openai-audio`, `whisper`, etc.) `[g4f/Provider/audio/PollinationsAudio.py:85-104]()`.
- **Input Routing**: Automatically detects whether incoming media contains audio streams. If audio media is detected, it delegates execution to the transcription endpoint (`_create_transcription`); otherwise, it initiates speech synthesis (`_create_speech`) `[g4f/Provider/audio/PollinationsAudio.py:145-173]()`.

Sources: `[g4f/Provider/audio/PollinationsAudio.py:22-173]()`

---

# Page: Authentication & Session Management

# Authentication & Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)

</details>



This parent wiki page provides a comprehensive overview of the authentication and session management systems across the `g4f` framework. The platform interacts with dozens of external AI services, each requiring distinct credentials, cookies, tokens, or anti-bot bypass mechanisms. 

---

## 9.1. Authentication Overview

The system implements a flexible multi-tier authentication architecture designed to handle everything from standard API keys to automated browser sessions. Providers inherit from base classes such as `AsyncAuthedProvider` [g4f/Provider/needs_auth/OpenaiChat.py:164-164](), defining standard interfaces for checking credentials, requesting logins, and returning authentication results. When direct credentials are unavailable, the system cascades through fallback strategies—ranging from local environment variables and cached cookies to programmatic browser automation.

For full details on authentication strategies, priority ordering, and fallback flows, see [Authentication Overview](#9.1).

Sources: [g4f/Provider/needs_auth/OpenaiChat.py:164-164]()

---

## 9.2. Cookie & HAR Management

Many providers require session cookies or captured browser state to authenticate requests. The framework includes robust parsers to extract sessions from HTTP Archive (`.har`) recordings and direct browser storage. Functions like `readHAR()` [g4f/Provider/openai/har_file.py:67-113]() parse recorded entries to extract `access_token`, request headers, cookies, and proof tokens. Additionally, utilities in the request and cookie subsystems coordinate loading stored profiles from standard browser directories.

For more information on HAR parsing, cookie extraction, and caching strategies, see [Cookie & HAR Management](#9.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        HAR["HAR File Recording"]
        BrowserStore["Browser Cookie Storage"]
    end
    
    subgraph "Code Entity Space"
        Parser["readHAR()<br/>har_file.py"]
        Config["RequestConfig<br/>har_file.py"]
        GetArgs["get_args_from_nodriver()<br/>__init__.py"]
    end
    
    HAR --> Parser
    Parser --> Config
    BrowserStore --> GetArgs
```
**HAR & Cookie Processing Architecture**: This diagram bridges the natural concept of session recordings and browser storage to code entities like `readHAR()` [g4f/Provider/openai/har_file.py:67-113]() and `get_args_from_nodriver()` [g4f/requests/__init__.py:129-198]().

Sources: [g4f/Provider/openai/har_file.py:67-113](), [g4f/requests/__init__.py:129-198]()

---

## 9.3. Browser Automation

When static tokens expire or interactive challenges arise, `g4f` leverages browser automation engines. Using integration layers around Chrome DevTools Protocol (`CDPSession`) and `nodriver`, providers can launch controlled browser instances, navigate to target URLs, handle cookie banners, and extract runtime tokens seamlessly.

For details on `CDPSession`, `nodriver` integration, and headless browser control, see [Browser Automation](#9.3).

Sources: [g4f/requests/__init__.py:129-198]()

---

## 9.4. Provider-Specific Auth Patterns

Different AI providers enforce unique authentication standards, including OAuth2 flows (such as PKCE and device codes), custom header signing, token refresh loops, and specialized account rotation managers. Implementations like `OpenaiChat` [g4f/Provider/needs_auth/OpenaiChat.py:164-185]() and other authed services manage their own lifecycle requirements to maintain active connections without manual intervention.

For provider-specific auth workflows and token refresh mechanisms, see [Provider-Specific Auth Patterns](#9.4).

Sources: [g4f/Provider/needs_auth/OpenaiChat.py:164-185]()

---

## 9.5. Proof-of-Work & Anti-Bot Systems

Modern web-based AI endpoints employ sophisticated protection systems such as Cloudflare Turnstile, Arkose Labs FunCaptcha challenges, and computational Proof-of-Work (PoW) nonces. The codebase includes dedicated solvers, such as `generate_proof_token()` [g4f/Provider/openai/proofofwork.py:8-53]() which iterates through SHA-3 hashing challenges, and automated Turnstile injectors (`_get_turnstile_token_async`) [g4f/Provider/DeepInfra.py:11-146]() to bypass bot detection.

For implementation details on captcha solvers, PoW token generation, and bot detection bypass, see [Proof-of-Work & Anti-Bot Systems](#9.5).

```mermaid
graph TD
    subgraph "Natural Language Space"
        PoW["Computational Challenge"]
        Turnstile["Cloudflare Turnstile"]
        Arkose["Arkose / FunCaptcha"]
    end
    
    subgraph "Code Entity Space"
        GenPoW["generate_proof_token()<br/>proofofwork.py"]
        GetTurnstile["_get_turnstile_token_async()<br/>DeepInfra.py"]
        GenArk["genArkReq()<br/>har_file.py"]
    end
    
    PoW --> GenPoW
    Turnstile --> GetTurnstile
    Arkose --> GenArk
```
**Anti-Bot Challenge Resolution**: This diagram associates high-level bot mitigation challenges with their corresponding resolver functions in the codebase (`proofofwork.py` [g4f/Provider/openai/proofofwork.py:8-53](), `DeepInfra.py` [g4f/Provider/DeepInfra.py:11-146](), and `har_file.py` [g4f/Provider/openai/har_file.py:143-152]()).

Sources: [g4f/Provider/openai/proofofwork.py:8-53](), [g4f/Provider/DeepInfra.py:11-146](), [g4f/Provider/openai/har_file.py:143-152]()

---

# Page: Authentication Overview

# Authentication Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)
- [g4f/tools/auth.py](g4f/tools/auth.py)

</details>



GPT4Free implements multiple authentication strategies to support AI providers with diverse security requirements, ranging from standard API keys to complex browser session cookies, HAR file parsing, and automated bot-evasion challenges. This page documents the core authentication architecture, priority ordering, session management, and fallback mechanisms used across the system.

Sources: [g4f/tools/auth.py:31-184](), [g4f/Provider/openai/har_file.py:31-41]()

## Authentication Strategies

The g4f ecosystem handles credentials through several distinct strategies depending on the provider specification and user configuration:

| Strategy | Description | Key Classes & Functions | Example Providers |
|:---|:---|:---|:---|
| **API Key** | Bearer or provider-specific header injection | `AuthManager.resolve_api_key()`, `AuthManager.load_api_key()` | `OpenaiTemplate`, `DeepInfra` |
| **Cookie & HAR Auth** | Browser session cookies and exported network archives | `readHAR()`, `RequestConfig`, `get_cookies()` | `OpenaiChat`, `Gemini` |
| **Browser Automation** | Automated browser execution via Chrome DevTools Protocol | `get_args_from_nodriver()`, `CDPSession` | `OpenaiChat`, `Copilot`, `DeepInfra` |
| **Access Token / OAuth** | Dynamic token extraction and refresh mixins | `AccessTokenAuthMixin`, `parse_access_token()` | `OpenaiChat` |

Sources: [g4f/tools/auth.py:41-110](), [g4f/Provider/openai/har_file.py:67-113](), [g4f/requests/__init__.py:129-219](), [g4f/Provider/needs_auth/OpenaiChat.py:164-164]()

## Authentication Architecture & Priority Ordering

The `AuthManager` class manages API key loading and provider authentication detection [g4f/tools/auth.py:31-32](). When evaluating whether a provider can fulfill a request, `AuthManager.get_auth_status()` inspects multiple credential sources in a strict priority order, returning a `ProviderAuthStatus` dataclass [g4f/tools/auth.py:12-29](), [g4f/tools/auth.py:112-175]().

### Credential Resolution Flow

**Natural Language to Code Entity Space: Auth Resolution & Status Flow**
```mermaid
graph TD
    subgraph "CredentialSources"
        REQ["ClientRequest (api_key param)"]
        ENV["EnvironmentVariables (PROVIDER_API_KEY)"]
        CLS["ProviderClass (class attributes)"]
        CAC["CacheFiles (get_cache_file)"]
        CKI["CookiesConfig / Session Cookies"]
    end

    subgraph "ProcessingLogic"
        AMR["AuthManager.resolve_api_key (auth.py)"]
        GAS["AuthManager.get_auth_status (auth.py)"]
        ISA["AuthManager.is_authed (auth.py)"]
    end

    subgraph "CodeEntities"
        PAS["ProviderAuthStatus (auth.py)"]
        OAC["OpenaiChat (OpenaiChat.py)"]
        COP["Copilot (Copilot.py)"]
        DIF["DeepInfra (DeepInfra.py)"]
    end

    REQ --> AMR
    ENV --> AMR
    CLS --> AMR
    AMR --> GAS
    CAC --> GAS
    CKI --> GAS
    GAS --> PAS
    PAS --> ISA
    ISA --> OAC
    ISA --> COP
    ISA --> DIF
```
Sources: [g4f/tools/auth.py:12-29](), [g4f/tools/auth.py:41-110](), [g4f/tools/auth.py:112-184]()

## Key Authentication Components

### AuthManager Implementation
`AuthManager` handles API key lookup by checking request parameters, environment variables (supporting name aliases like `GeminiPro` to `Gemini`), and class-level attributes [g4f/tools/auth.py:31-110](). 

- `AuthManager.load_api_key(provider)`: Constructs the expected environment variable name (`{PROVIDER}_API_KEY`) and retrieves the key if present [g4f/tools/auth.py:41-56]().
- `AuthManager.is_provider_api_key(provider, api_key)`: Validates that an API key belongs to the external provider rather than internal g4f routing identifiers (`g4f_`, `gfs_`) [g4f/tools/auth.py:59-70]().
- `AuthManager.get_auth_status(provider, api_key)`: Checks request arguments, environment variables, class properties, cached OAuth files (`get_cache_file`), in-memory access tokens, and pre-loaded domain cookies [g4f/tools/auth.py:112-175]().

Sources: [g4f/tools/auth.py:31-175]()

### HAR File & Cookie Parsing
Providers like `OpenaiChat` rely heavily on HAR (HTTP Archive) files to extract session configurations, authorization headers, and proof-of-work parameters [g4f/Provider/openai/har_file.py:67-113]().

- `RequestConfig`: Holds parsed cookies, headers, access tokens, proof tokens, turnstile tokens, and Arkose request configurations [g4f/tools/auth.py:31-41]().
- `readHAR(request_config)`: Scans the configured cookies directory (`get_cookies_dir()`), parses `.har` entries, strips binary payloads, and extracts authentication tokens [g4f/Provider/openai/har_file.py:52-113]().
- `parseHAREntry(entry)`: Extracts Arkose challenge parameters, user agent strings, encrypted blobs (`bda`), and Esync values (`x-ark-esync-value`) [g4f/Provider/openai/har_file.py:123-140]().

Sources: [g4f/Provider/openai/har_file.py:31-140](), [g4f/cookies.py:67-71]()

### Browser Automation & CDP Integration
When session tokens or anti-bot verification tokens expire, providers execute browser automation via `nodriver` or lightweight CDP sessions to acquire fresh cookies [g4f/requests/__init__.py:129-219]().

- `get_args_from_nodriver()`: Initializes a headless or headed browser session, clears or sets cookies for the target domain, waits for page load elements, and extracts updated cookies and user agents [g4f/requests/__init__.py:129-198]().
- `get_args_from_cdp()`: Establishes a lightweight Chrome DevTools Protocol session (`CDPSession`) to navigate to provider endpoints and bypass initial bot challenges [g4f/requests/__init__.py:199-219]().

Sources: [g4f/requests/__init__.py:129-219]()

## Provider-Specific Authentication Flow

Different provider classes implement distinct auth mixins and validation routines:

**Code Entity Space: Provider Authentication & Request Delegation**
```mermaid
graph TD
    subgraph "Providers"
        OAI["OpenaiChat (OpenaiChat.py)"]
        GEM["Gemini (Gemini.py)"]
        COP["Copilot (Copilot.py)"]
        DIF["DeepInfra (DeepInfra.py)"]
    end

    subgraph "AuthMixinsAndHelpers"
        ATM["AccessTokenAuthMixin (OpenaiChat.py)"]
        SHASH["_make_sapisid_hash (Gemini.py)"]
        TTKN["_get_turnstile_token_async (DeepInfra.py)"]
        RHAR["readHAR / RequestConfig (har_file.py)"]
    end

    subgraph "ExecutionLayer"
        SSN["StreamSession / AsyncSession"]
        CDP["CDPSession / nodriver"]
    end

    OAI --> ATM
    OAI --> RHAR
    GEM --> SHASH
    COP --> CDP
    DIF --> TTKN
    ATM --> SSN
    RHAR --> SSN
    TTKN --> CDP
```
Sources: [g4f/Provider/needs_auth/OpenaiChat.py:164-185](), [g4f/Provider/needs_auth/Gemini.py:168-176](), [g4f/Provider/DeepInfra.py:11-138](), [g4f/Provider/openai/har_file.py:67-113]()

---

# Page: Cookie & HAR Management

# Cookie & HAR Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/cookies.py](g4f/cookies.py)
- [g4f/gui/server/website.py](g4f/gui/server/website.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)
- [g4f/requests/cdp.py](g4f/requests/cdp.py)

</details>



## Purpose and Scope

This document details the cookie, header, and HTTP Archive (HAR) file management architecture within `g4f`. It covers how credentials, session tokens, and metadata are extracted from local browsers, parsed from HAR archives, managed via in-memory configuration stores (`CookiesConfig`, `HeadersConfig`), and utilized by authenticated provider implementations like `OpenaiChat` and `Gemini`.

Sources: [g4f/cookies.py:66-75](), [g4f/Provider/needs_auth/OpenaiChat.py:164](), [g4f/Provider/needs_auth/Gemini.py:45]()

## Cookie Storage Architecture

The core storage subsystem relies on static classes defined in `g4f/cookies.py` to maintain global, in-memory caches of cookies and request headers, keyed by target domain.

```mermaid
graph TB
    subgraph "Cookie Sources g4f/cookies.py"
        HAR["har_file.py<br/>load_har()"]
        Browser["browser_cookie3<br/>BROWSERS list"]
        Automation["cdp.py<br/>CDPSession"]
    end
    
    subgraph "Core Storage g4f/cookies.py"
        CookiesConfig["CookiesConfig<br/>cookies: Dict[str, Cookies]"]
        HeadersConfig["HeadersConfig<br/>headers: Dict[str, Dict]"]
    end
    
    subgraph "Access Functions g4f/cookies.py"
        get_cookies["get_cookies()<br/>Sync Loader"]
        get_cookies_async["get_cookies_async()<br/>Async Thread Wrapper"]
        load_browsers["load_cookies_from_browsers()<br/>Browser Extraction"]
    end
    
    subgraph "Consumer Providers"
        OpenaiChat["OpenaiChat<br/>OpenaiChat.py"]
        Gemini["Gemini<br/>Gemini.py"]
    end
    
    HAR --> get_cookies
    Browser --> load_browsers
    Automation --> get_cookies
    get_cookies_async --> get_cookies
    get_cookies --> CookiesConfig
    get_cookies --> load_browsers
    load_browsers --> Browser
    OpenaiChat --> get_cookies
    Gemini --> get_cookies
```

**Sources:** [g4f/cookies.py:66-75](), [g4f/cookies.py:143-174](), [g4f/cookies.py:185-213]()

### CookiesConfig and HeadersConfig Classes

The configuration classes manage storage state across the application lifecycle:

| Class | Attribute | Type | Description |
|-------|-----------|------|-------------|
| `CookiesConfig` | `cookies` | `Dict[str, Cookies]` | In-memory cookie store categorized by domain name [g4f/cookies.py:70-71]() |
| `CookiesConfig` | `cookies_dir` | `str` | Directory path for stored HAR and JSON cookie files [g4f/cookies.py:72-74]() |
| `HeadersConfig` | `headers` | `Dict[str, Dict[str, str]]` | Cached header configurations per domain [g4f/cookies.py:66-67]() |

Supported domains defined in `COOKIE_DOMAINS` include `.bing.com`, `.google.com`, `chatgpt.com`, `yupp.ai`, `chat.deepseek.com`, `.perplexity.ai`, and others [g4f/cookies.py:114-129]().

Sources: [g4f/cookies.py:66-75](), [g4f/cookies.py:114-129]()

## Cookie Loading Flow

Retrieving cookies follows a structured execution pipeline managed by `get_cookies()` and `get_cookies_async()`.

```mermaid
sequenceDiagram
    participant Prov as "AsyncAuthedProvider<br/>OpenaiChat.py"
    participant GC as "get_cookies()<br/>g4f/cookies.py"
    participant Cache as "CookiesConfig<br/>g4f/cookies.py"
    participant LCFB as "load_cookies_from_browsers()<br/>g4f/cookies.py"
    participant BC3 as "browser_cookie3<br/>BROWSERS"
    
    Prov->>GC: get_cookies(domain_name)
    GC->>Cache: check CookiesConfig.cookies
    
    alt Cache Hit
        Cache-->>GC: return cached cookies dict
    else Cache Miss
        GC->>LCFB: load_cookies_from_browsers(domain_name)
        loop BROWSERS iteration
            LCFB->>BC3: cookie_fn(domain_name)
            BC3-->>LCFB: cookie jar entries
        end
        LCFB->>Cache: store in CookiesConfig.cookies
        LCFB-->>GC: return cookies dict
    end
    GC-->>Prov: Cookies dictionary
```

**Sources:** [g4f/cookies.py:143-174](), [g4f/cookies.py:185-213]()

### Browser Extraction Logic

When cache misses occur, `load_cookies_from_browsers` iterates over `BROWSERS` (which includes `firefox`, `chrome`, `edge`, `brave`, and a custom `g4f` browser profile path) [g4f/cookies.py:31-54](). On Linux systems without an active D-Bus session, keyring prompts are bypassed by monkey-patching `_LinuxPasswordManager.get_password` [g4f/cookies.py:131-135]().

Sources: [g4f/cookies.py:31-54](), [g4f/cookies.py:131-135]()

## HAR File Management

HTTP Archive (HAR) parsing is utilized by providers such as `OpenaiChat` to ingest complex authentication sessions, including bearer tokens, cookies, and fingerprinting headers [g4f/Provider/openai/har_file.py:67-113]().

### Parsing HAR Files

The function `readHAR` scans `get_har_dir()` for `.har` files, strips binary payloads via `strip_har_binary()`, and extracts configuration parameters into a `RequestConfig` object [g4f/Provider/openai/har_file.py:52-113]().

```mermaid
graph TD
    subgraph "HAR Parser g4f/Provider/openai/har_file.py"
        GetHar["get_har_files()<br/>Scan cookies dir"]
        Read["readHAR(request_config)<br/>Load JSON & strip binary"]
        EntryLoop["Loop entries log.entries"]
        CheckURL{"URL Match?"}
    end
    
    subgraph "Extraction Targets g4f/Provider/openai/har_file.py"
        Arkose["arkose_url match<br/>parseHAREntry()"]
        StartUrl["start_url match<br/>Extract Access Token / Headers"]
        Sentinel["openai-sentinel-proof-token<br/>openai-sentinel-turnstile-token"]
    end
    
    GetHar --> Read --> EntryLoop --> CheckURL
    CheckURL -->|arkose_url| Arkose
    CheckURL -->|start_url| StartUrl
    StartUrl --> Sentinel
```

**Sources:** [g4f/Provider/openai/har_file.py:52-113](), [g4f/Provider/openai/har_file.py:123-140]()

### Proof-of-Work Extraction and Generation

OpenAI interactions require solving proof-of-work challenges. The `openai-sentinel-proof-token` header is decoded from base64, and its nonces are solved using `generate_proof_token` in `g4f/Provider/openai/proofofwork.py` via SHA3-512 hashing [g4f/Provider/openai/har_file.py:88-98](), [g4f/Provider/openai/proofofwork.py:8-56]().

Sources: [g4f/Provider/openai/har_file.py:88-98](), [g4f/Provider/openai/proofofwork.py:8-56]()

## Browser Automation for Cookies

When static credentials or HAR files are absent, providers leverage browser automation via `nodriver` or `CDPSession` to harvest cookies dynamically [g4f/requests/__init__.py:129-219](), [g4f/requests/cdp.py]().

| Function / Class | Module | Role |
|------------------|--------|------|
| `get_args_from_nodriver` | `g4f/requests/__init__.py` | Launches a browser instance, injects cookies, navigates to target URLs, and extracts post-load cookies [g4f/requests/__init__.py:129-198]() |
| `CDPSession` | `g4f/requests/cdp.py` | Low-level asynchronous Chrome DevTools Protocol automation client [g4f/requests/cdp.py]() |
| `get_args_from_cdp` | `g4f/requests/__init__.py` | Uses `CDPSession` to wait for anti-bot clearance and retrieve session headers [g4f/requests/__init__.py:199-219]() |

Sources: [g4f/requests/__init__.py:129-219](), [g4f/requests/cdp.py]()

## Summary of Key Entities

| Code Entity | Module Path | Responsibility |
|-------------|-------------|----------------|
| `CookiesConfig` | `g4f/cookies.py` | Stores in-memory domain cookie mappings and configuration paths [g4f/cookies.py:70-75]() |
| `get_cookies` | `g4f/cookies.py` | Synchronous entry point for loading and caching domain cookies [g4f/cookies.py:143-159]() |
| `readHAR` | `g4f/Provider/openai/har_file.py` | Parses HAR files to populate `RequestConfig` tokens and headers [g4f/Provider/openai/har_file.py:67-113]() |
| `RequestConfig` | `g4f/Provider/openai/har_file.py` | Data container holding OpenAI session state, tokens, and Arkose state [g4f/Provider/openai/har_file.py:31-40]() |
| `generate_proof_token` | `g4f/Provider/openai/proofofwork.py` | Computes proof-of-work hashes for OpenAI request validation [g4f/Provider/openai/proofofwork.py:8-56]() |
| `get_args_from_nodriver` | `g4f/requests/__init__.py` | Automated browser credential harvester using `nodriver` [g4f/requests/__init__.py:129-198]() |

Sources: [g4f/cookies.py:70-75](), [g4f/cookies.py:143-159](), [g4f/Provider/openai/har_file.py:31-40](), [g4f/Provider/openai/har_file.py:67-113](), [g4f/Provider/openai/proofofwork.py:8-56](), [g4f/requests/__init__.py:129-198]()

---

# Page: Browser Automation

# Browser Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/test_cdp_parallel.py](etc/unittest/test_cdp_parallel.py)
- [g4f/Provider/needs_auth/Anthropic.py](g4f/Provider/needs_auth/Anthropic.py)
- [g4f/Provider/needs_auth/BingCreateImages.py](g4f/Provider/needs_auth/BingCreateImages.py)
- [g4f/Provider/needs_auth/BlackboxPro.py](g4f/Provider/needs_auth/BlackboxPro.py)
- [g4f/Provider/needs_auth/Cerebras.py](g4f/Provider/needs_auth/Cerebras.py)
- [g4f/Provider/needs_auth/Claude.py](g4f/Provider/needs_auth/Claude.py)
- [g4f/Provider/needs_auth/GithubCopilot.py](g4f/Provider/needs_auth/GithubCopilot.py)
- [g4f/Provider/needs_auth/WhiteRabbitNeo.py](g4f/Provider/needs_auth/WhiteRabbitNeo.py)
- [g4f/Provider/needs_auth/You.py](g4f/Provider/needs_auth/You.py)
- [g4f/api/cdp_relay.py](g4f/api/cdp_relay.py)
- [g4f/cookies.py](g4f/cookies.py)
- [g4f/gui/server/website.py](g4f/gui/server/website.py)
- [g4f/mcp/browser_dom.py](g4f/mcp/browser_dom.py)
- [g4f/requests/cdp.py](g4f/requests/cdp.py)
- [g4f/requests/cdp_browser.py](g4f/requests/cdp_browser.py)

</details>



## Purpose and Scope

This document covers the browser automation system used across the `gpt4free` codebase for authentication, token extraction, session management, and anti-bot challenge bypass. The system provides robust Chromium and Lightpanda control via the Chrome DevTools Protocol (CDP), emulating high-level automation interfaces (`CDPBrowser` and `CDPTab`) to support providers requiring interactive login or challenge resolution.

Sources: [g4f/requests/cdp.py:1-40](), [g4f/requests/cdp_browser.py:1-13]()

---

## System Architecture & Core Components

The browser automation architecture decouples low-level CDP socket communication (`CDPSession`) from high-level provider automation shims (`CDPBrowser`). Configuration parameters such as headless mode, binary paths, and execution modes are managed centrally via `BrowserConfig`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserRequest"["Provider Auth Request"]
    end

    subgraph "Code Entity Space (g4f/requests/)"
        "BrowserConfig"["BrowserConfig (g4f/cookies.py)"]
        "CDPSession"["CDPSession (g4f/requests/cdp.py)"]
        "CDPBrowser"["CDPBrowser (g4f/requests/cdp_browser.py)"]
        "CdpShim"["_CdpShim / _CdpNetwork"]
    end

    subgraph "Execution Target Space"
        "Chrome"["Google Chrome / Chromium"]
        "Lightpanda"["Lightpanda Binary"]
        "Relay"["CDP Relay Extension"]
    end

    "UserRequest" --> "BrowserConfig"
    "BrowserConfig" --> "CDPBrowser"
    "CDPBrowser" --> "CDPSession"
    "CDPSession" --> "Chrome"
    "CDPSession" --> "Lightpanda"
    "CDPSession" --> "Relay"
    "CDPBrowser" --> "CdpShim"
```
Sources: [g4f/requests/cdp.py:7-39](), [g4f/requests/cdp_browser.py:1-13](), [g4f/cookies.py:77-90]()

---

## Lightpanda and Binary Resolution

The system automatically detects browser binaries across platforms or falls back to **Lightpanda**, a lightweight headless browser managed via `g4f-go browser install`.

### Binary Resolution Logic
1.  **Chrome/Edge Discovery**: `find_chrome_path()` searches standard installation directories on Linux, macOS, and Windows, or respects `BrowserConfig.executable_path` [g4f/requests/cdp.py:103-158]().
2.  **Lightpanda Integration**: `find_lightpanda_path()` locates Lightpanda in the shared configuration directory (`<config dir>/browser/lightpanda`) or via the `G4F_BROWSER_LIGHTPANDA_PATH` environment variable [g4f/requests/cdp.py:168-190](). Lightpanda is automatically preferred for headless tasks when installed.

Sources: [g4f/requests/cdp.py:103-190](), [g4f/cookies.py:77-112]()

---

## CDP-Based Browser Wrapper (`cdp_browser.py`)

To maintain compatibility with APIs expecting `nodriver` or `zendriver` interfaces without hard dependencies, `g4f/requests/cdp_browser.py` implements `CDPBrowser` and `CDPTab`. These classes communicate directly with `CDPSession`.

### Protocol Shims and Emulation
`_CdpShim` provides structural shims for modules like `cdp.network`, `cdp.fetch`, and `cdp.runtime` so that providers can invoke actions via `page.send()`:
*   **`_CdpNetwork`**: Emulates network operations such as `Network.enable`, `Network.getCookies`, and `Network.deleteCookies` [g4f/requests/cdp_browser.py:33-80]().
*   **`_CdpFetch`**: Provides request interception and mocking methods like `Fetch.enable`, `Fetch.fulfillRequest`, and `Fetch.continueRequest` [g4f/requests/cdp_browser.py:82-147]().

Sources: [g4f/requests/cdp_browser.py:1-168]()

---

## CDP Relay & Browser Extension Integration

When running in browser-extension mode (`browser_mode="extension"`), the API server routes CDP commands through a browser extension relay rather than launching a local browser process.

```mermaid
sequenceDiagram
    participant "Provider" as "Provider Task"
    participant "CDPSession" as "CDPSession (cdp.py)"
    participant "CDPRelay" as "CDP Relay Server (cdp_relay.py)"
    participant "Extension" as "Browser Extension Agent"

    "Provider"->>"CDPSession": navigate(url)
    "CDPSession"->>"CDPRelay": WebSocket / HTTP /json
    "CDPRelay"->>"Extension": {type: "cdp", method: "Page.navigate"}
    "Extension"-->>"CDPRelay": {type: "cdp", result: {...}}
    "CDPRelay"-->>"CDPSession": CDP Response JSON
    "CDPSession"-->>"Provider": Execution Success
```
Sources: [g4f/api/cdp_relay.py:1-20](), [g4f/requests/cdp.py:27-31](), [g4f/cookies.py:85-89]()

---

## DOM Snapshots and Element Inspection

For tool orchestration and website rendering, `g4f/mcp/browser_dom.py` provides JavaScript snippets that inspect the live DOM, map interactive elements, and capture complex nested frames.

*   **`SNAPSHOT_JS` / `snapshot_js()`**: Clones the document, strips distracting elements (scripts, noscripts, audio/video), maps interactive elements with `data-index` attributes, and normalizes canonical links and base tags [g4f/mcp/browser_dom.py:20-104]().
*   **`snapshot_frames()`**: Traverses the frame tree via CDP (`Page.getFrameTree`), capturing cross-origin iframe documents in isolated execution contexts and embedding them via `srcdoc` [g4f/mcp/browser_dom.py:106-165]().

Sources: [g4f/mcp/browser_dom.py:1-165]()

---

# Page: Provider-Specific Auth Patterns

# Provider-Specific Auth Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/github/GithubCopilot.py](g4f/Provider/github/GithubCopilot.py)
- [g4f/Provider/github/__init__.py](g4f/Provider/github/__init__.py)
- [g4f/Provider/github/githubOAuth2.py](g4f/Provider/github/githubOAuth2.py)
- [g4f/Provider/github/oauthFlow.py](g4f/Provider/github/oauthFlow.py)
- [g4f/Provider/github/sharedTokenManager.py](g4f/Provider/github/sharedTokenManager.py)
- [g4f/Provider/github/stubs.py](g4f/Provider/github/stubs.py)
- [g4f/Provider/needs_auth/Antigravity.py](g4f/Provider/needs_auth/Antigravity.py)
- [g4f/Provider/needs_auth/GeminiCLI.py](g4f/Provider/needs_auth/GeminiCLI.py)
- [g4f/Provider/qwen/QwenCode.py](g4f/Provider/qwen/QwenCode.py)
- [g4f/Provider/qwen/oauthFlow.py](g4f/Provider/qwen/oauthFlow.py)
- [g4f/Provider/qwen/qwenContentGenerator.py](g4f/Provider/qwen/qwenContentGenerator.py)
- [g4f/Provider/qwen/qwenOAuth2.py](g4f/Provider/qwen/qwenOAuth2.py)
- [g4f/Provider/qwen/sharedTokenManager.py](g4f/Provider/qwen/sharedTokenManager.py)
- [g4f/Provider/qwen/stubs.py](g4f/Provider/qwen/stubs.py)

</details>



This document details the authentication implementations for major providers in the `gpt4free` system. Each provider implements authentication differently based on their API requirements, token types, and anti-bot protections. This page focuses on implementation patterns used by OAuth2-based providers (Qwen, GitHub Copilot), Google Gemini (GeminiCLI and Antigravity), and OpenAI ChatGPT.

---

## OAuth2 and Device Code Flows

Modern providers in the codebase, such as `QwenCode` and `GithubCopilot`, utilize standard OAuth2 flows. These implementations prioritize security by using PKCE (Proof Key for Code Exchange) or Device Authorization flows to authenticate without handling user passwords directly.

### Authentication Architecture (Code Entity Space)

```mermaid
graph TD
    subgraph "OAuth Flow Orchestration"
        LaunchBrowser["launch_browser_for_oauth()<br/>g4f/Provider/qwen/oauthFlow.py:16"]
        PollToken["pollDeviceToken()<br/>g4f/Provider/qwen/qwenOAuth2.py:127"]
        RefreshAuth["refreshAccessToken()<br/>g4f/Provider/qwen/qwenOAuth2.py:155"]
    end

    subgraph "Credential Management"
        SharedManager["SharedTokenManager<br/>g4f/Provider/qwen/sharedTokenManager.py:43"]
        MemoryCache["memory_cache: dict"]
        CredFile["oauth_creds.json"]
        LockFile["oauth_creds.lock"]
    end

    subgraph "Security Utilities"
        PKCE["generatePKCEPair()<br/>g4f/Provider/qwen/qwenOAuth2.py:39"]
        Verifier["generate_code_verifier()"]
        Challenge["generate_code_challenge()"]
    end

    LaunchBrowser --> PKCE
    PKCE --> Verifier
    PKCE --> Challenge
    LaunchBrowser --> PollToken
    PollToken --> SharedManager
    SharedManager --> CredFile
    SharedManager --> MemoryCache
    RefreshAuth --> SharedManager
```

**OAuth2 Flow Components**

Sources: [g4f/Provider/qwen/oauthFlow.py:16-52](), [g4f/Provider/qwen/qwenOAuth2.py:39-42](), [g4f/Provider/qwen/sharedTokenManager.py:43-53]()

### PKCE (Proof Key for Code Exchange) Implementation

PKCE is used to prevent authorization code injection attacks. The implementation generates a random `code_verifier` and a `code_challenge` (SHA256 hash of the verifier).

*   **Verifier Generation**: Uses `secrets.token_bytes(64)` and URL-safe Base64 encoding to create a high-entropy string [g4f/Provider/qwen/qwenOAuth2.py:28-30]().
*   **Challenge Generation**: Computes the SHA256 hash and encodes it using URL-safe Base64 without padding [g4f/Provider/qwen/qwenOAuth2.py:32-37]().

Sources: [g4f/Provider/qwen/qwenOAuth2.py:28-43]()

### Device Authorization Flow

Used by `QwenCode` and `GithubCopilot`, this flow allows authentication on devices with limited input capabilities or CLI environments.

1.  **Request Device Code**: The client requests a code from the provider's device endpoint [g4f/Provider/qwen/qwenOAuth2.py:97-125](), [g4f/Provider/github/githubOAuth2.py:79-114]().
2.  **User Verification**: The user is directed to a `verification_uri` (often opened automatically via `webbrowser.open`) and presented with a `user_code` to enter [g4f/Provider/qwen/oauthFlow.py:40-51](), [g4f/Provider/github/oauthFlow.py:38-56]().
3.  **Polling**: The client polls the token endpoint until the user completes authorization or the code expires. The interval may be adjusted dynamically if the server returns a `slow_down` error [g4f/Provider/qwen/oauthFlow.py:60-98](), [g4f/Provider/github/githubOAuth2.py:116-157]().

Sources: [g4f/Provider/qwen/oauthFlow.py:25-101](), [g4f/Provider/github/oauthFlow.py:25-109]()

### Shared Token Management

The `SharedTokenManager` handles credential persistence, thread-safe access, and automatic refreshing across providers like `QwenCode` and `GithubCopilot`.

*   **Singleton Pattern**: Ensures only one manager handles file I/O for a specific provider instance [g4f/Provider/qwen/sharedTokenManager.py:57-61](), [g4f/Provider/github/sharedTokenManager.py:50-54]().
*   **File Locking**: Uses a `.lock` file to prevent race conditions when multiple processes attempt to refresh tokens simultaneously [g4f/Provider/qwen/sharedTokenManager.py:171-180](), [g4f/Provider/github/sharedTokenManager.py:62-63]().
*   **Token Refresh Buffer**: Tokens are refreshed before they actually expire, typically using a 30-second buffer (`TOKEN_REFRESH_BUFFER_MS`) [g4f/Provider/qwen/sharedTokenManager.py:17-17](), [g4f/Provider/github/sharedTokenManager.py:15-15]().
*   **Storage Locations**: Credentials are saved in platform-specific directories, such as `~/.qwen/oauth_creds.json` or `~/.github-copilot/oauth_creds.json` [g4f/Provider/qwen/sharedTokenManager.py:14-15](), [g4f/Provider/github/sharedTokenManager.py:12-13]().

Sources: [g4f/Provider/qwen/sharedTokenManager.py:43-110](), [g4f/Provider/github/sharedTokenManager.py:36-60](), [g4f/Provider/qwen/oauthFlow.py:83-95]()

---

## Gemini CLI & Antigravity Auth Flows

Google's `GeminiCLI` and `Antigravity` providers implement specialized OAuth2 flows involving local HTTP callback listeners and PKCE parameters.

### Local HTTP Callback & PKCE Flow (Code Entity Space)

```mermaid
graph TD
    subgraph "GeminiCLI Auth Flow"
        GetCredsPath["get_oauth_creds_path()<br/>g4f/Provider/needs_auth/GeminiCLI.py:76"]
        GenPKCE["generate_pkce_pair()<br/>g4f/Provider/needs_auth/GeminiCLI.py:92"]
        EncodeState["encode_oauth_state()<br/>g4f/Provider/needs_auth/GeminiCLI.py:100"]
        CallbackHandler["GeminiCLIOAuthCallbackHandler<br/>g4f/Provider/needs_auth/GeminiCLI.py:136"]
    end

    subgraph "Antigravity Auth Flow"
        AntiCredsPath["get_antigravity_oauth_creds_path()<br/>g4f/Provider/needs_auth/Antigravity.py:90"]
        AntiConfig["OAUTH_CLIENT_ID & OAUTH_CLIENT_SECRET<br/>g4f/Provider/needs_auth/Antigravity.py:111"]
    end

    GetCredsPath --> GenPKCE
    GenPKCE --> EncodeState
    EncodeState --> CallbackHandler
    AntiCredsPath --> AntiConfig
```

**Gemini & Antigravity Auth Components**

Sources: [g4f/Provider/needs_auth/GeminiCLI.py:76-141](), [g4f/Provider/needs_auth/Antigravity.py:90-117]()

*   **Local Callback Server**: `GeminiCLI` spins up a local HTTP server on `CALLBACK_PORT` (`51122`) listening at `GEMINICLI_OAUTH_CALLBACK_PATH` (`/oauthcallback`) to capture the authorization code and PKCE state parameter [g4f/Provider/needs_auth/GeminiCLI.py:81-90](), [g4f/Provider/needs_auth/GeminiCLI.py:136-156]().
*   **Scopes**: Requests authorization across Google Cloud Platform and user profile scopes (`cloud-platform`, `userinfo.email`, `userinfo.profile`) [g4f/Provider/needs_auth/GeminiCLI.py:82-86]().
*   **Antigravity Credentials**: Uses specific client IDs and secrets stored under `~/.antigravity/oauth_creds.json` with advance refresh intervals (`REFRESH_SKEW`) [g4f/Provider/needs_auth/Antigravity.py:90-116]().

Sources: [g4f/Provider/needs_auth/GeminiCLI.py:76-141](), [g4f/Provider/needs_auth/Antigravity.py:90-117]()

---

## GitHub Copilot Authentication

`GithubCopilot` uses a dual strategy: direct cookie extraction from the browser or the OAuth2 device flow for persistent CLI access.

### Session and Token Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant User as "User / Client"
    participant GC as "GithubCopilot Class"
    participant STM as "SharedTokenManager"
    participant API as "Individual GitHub Copilot API"

    User->>GC: create_async_generator()
    GC->>STM: getValidCredentials()
    STM-->>GC: access_token
    GC->>API: POST /github-copilot/chat/token
    API-->>GC: GitHub-Bearer token
    GC->>API: POST /chat/threads
    API-->>GC: thread_id
    GC->>API: POST /chat/threads/{id}/messages
    API-->>GC: SSE Stream (content)
```

**GitHub Copilot Request Flow**

Sources: [g4f/Provider/needs_auth/GithubCopilot.py:114-158](), [g4f/Provider/github/sharedTokenManager.py:130-162]()

*   **Access Token**: Extracted from browser cookies or managed via `SharedTokenManager` [g4f/Provider/needs_auth/GithubCopilot.py:128-134]().
*   **Token Exchange**: The provider exchanges the GitHub session for a short-lived bearer token via the token provider [g4f/Provider/needs_auth/GithubCopilot.py:130-138]().
*   **Headers & Versioning**: Appends required Copilot editor and extension headers (`Editor-Version`, `Editor-Plugin-Version`, `User-Agent`) during API calls [g4f/Provider/needs_auth/GithubCopilot.py:188]().

Sources: [g4f/Provider/needs_auth/GithubCopilot.py:107-188](), [g4f/Provider/github/sharedTokenManager.py:130-162]()

---

## Provider Auth Comparison

| Provider | Primary Mechanism | Persistence | Key Code Entities |
| :--- | :--- | :--- | :--- |
| **GithubCopilot** | OAuth2 Device Flow / Cookies | `~/.github-copilot/` | `GithubOAuth2Client`, `SharedTokenManager` [g4f/Provider/github/githubOAuth2.py:55-59]() |
| **QwenCode** | OAuth2 Device Flow + PKCE | `~/.qwen/` | `QwenOAuth2Client`, `QwenContentGenerator` [g4f/Provider/qwen/QwenCode.py:18-27]() |
| **GeminiCLI** | OAuth2 PKCE + Local Server | `~/.gemini/` | `GeminiCLIOAuthCallbackHandler` [g4f/Provider/needs_auth/GeminiCLI.py:76-139]() |
| **Antigravity** | OAuth2 + Credentials File | `~/.antigravity/` | `Antigravity` provider [g4f/Provider/needs_auth/Antigravity.py:90-117]() |

Sources: [g4f/Provider/needs_auth/GithubCopilot.py:21-26](), [g4f/Provider/qwen/QwenCode.py:18-27](), [g4f/Provider/needs_auth/GeminiCLI.py:76-141](), [g4f/Provider/needs_auth/Antigravity.py:90-117]()

---

# Page: Proof-of-Work & Anti-Bot Systems

# Proof-of-Work & Anti-Bot Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [g4f/Provider/ChatGPTLightweight.py](g4f/Provider/ChatGPTLightweight.py)
- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/glm/captcha_solver.py](g4f/Provider/glm/captcha_solver.py)
- [g4f/Provider/needs_auth/Arena.py](g4f/Provider/needs_auth/Arena.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/Provider/openai/turnstile_vm.py](g4f/Provider/openai/turnstile_vm.py)
- [g4f/cli/__init__.py](g4f/cli/__init__.py)
- [g4f/config.py](g4f/config.py)
- [g4f/debug.py](g4f/debug.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)

</details>



This document describes the proof-of-work algorithms, anti-bot challenge systems, and bot detection bypass mechanisms used in `g4f`. These systems are critical for maintaining compatibility with providers like OpenAI ChatGPT, DeepSeek, GLM, and DeepInfra, which employ sophisticated computational, cryptographic, and behavioral challenges to verify client legitimacy.

For general authentication flows, see [Authentication Overview](9.1). For browser automation-based extraction, see [Browser Automation](9.3).

## Overview of Anti-Bot Systems

The `g4f` system implements several primary anti-bot mechanisms:

1. **OpenAI Proof-of-Work (PoW)**: A SHA3-512 based computational challenge found in the `openai-sentinel-proof-token` header. [g4f/Provider/openai/har_file.py:90-98]()
2. **DeepSeek Proof-of-Work**: A WebAssembly-powered challenge solver using `pow_solver.wasm`.
3. **Arkose Labs (FunCaptcha)**: A challenge-response system using encrypted "Browser Data Alignment" (BDA) blobs processed via `arkReq` and `genArkReq`. [g4f/Provider/openai/har_file.py:37-49](), [g4f/Provider/openai/har_file.py:143-152]()
4. **Aliyun Captcha V3**: A verification system used by GLM (`z.ai`), bypassed via headless browser automation and request interception in `captcha_solver.py`.
5. **Cloudflare Turnstile**: A non-interactive or interactive challenge captured via HAR files (`RequestConfig`) or automated browser interaction (`CDPSession`) as seen in DeepInfra. [g4f/Provider/openai/har_file.py:31-40](), [g4f/Provider/DeepInfra.py:11-18]()

### Anti-Bot System Components

| System | Purpose | Implementation Class/Function | Requirements |
| :--- | :--- | :--- | :--- |
| **OpenAI PoW** | Request Legitimacy | `generate_proof_token` | Python `hashlib`, `base64` |
| **DeepSeek PoW** | API Protection | `pow_solver.wasm` | WebAssembly Runtime |
| **Arkose Labs** | Fingerprinting | `arkReq` / `genArkReq` / `getBDA` | HAR file or `crypt.py` |
| **Aliyun Captcha** | Bot Detection | `_solve_once` in `captcha_solver.py` | `zendriver` (nodriver) |
| **Turnstile** | Bot Check & Bypass | `_get_turnstile_token_async` / `readHAR` | `CDPSession` / HAR parser |

Sources: [g4f/Provider/openai/har_file.py:31-50](), [g4f/Provider/DeepInfra.py:11-18](), [g4f/Provider/openai/har_file.py:90-112]()

---

## OpenAI Proof-of-Work (PoW) & HAR Integration

The OpenAI PoW system requires the client to find a salt/nonce such that the SHA3-512 hash of the client's JSON fingerprint meets a specific difficulty threshold. When sessions are initialized via HAR files (`readHAR`), `RequestConfig` captures headers such as `openai-sentinel-proof-token` and `openai-sentinel-turnstile-token`. [g4f/Provider/openai/har_file.py:31-40](), [g4f/Provider/openai/har_file.py:90-103]()

### BDA Refresh Logic & Request Configuration
1. **Extraction**: `readHAR` scans `.har` files in the cookies directory, identifying requests to `arkose_url` and parsing entries into `arkReq` instances. [g4f/Provider/openai/har_file.py:67-79]()
2. **Decryption & Modification**: `getBDA` decrypts the BDA blob using the User-Agent and `x-ark-esync-value`, updates the timestamp-based nonce `n`, and assigns a fresh UUID. [g4f/Provider/openai/har_file.py:137-179]()
3. **Re-encryption**: `genArkReq` copies the config, generates a new random float `rnd`, and computes the signed body. [g4f/Provider/openai/har_file.py:143-152]()

```mermaid
graph TD
    subgraph "CodeEntitySpace_HarAndPow"
        HAR["get_har_files()"] --> ReadHAR["readHAR(request_config: RequestConfig)"]
        ReadHAR --> CheckArk{"url == arkose_url?"}
        CheckArk -- Yes --> ParseEntry["parseHAREntry(entry) -> arkReq"]
        ParseEntry --> GetBDA["getBDA(arkReq)"]
        GetBDA --> GenArk["genArkReq(chatArk)"]
        GenArk --> SendReq["sendRequest(tmpArk, proxy)"]
        SendReq --> TokenResult["arkose_token / proof_token"]
    end

    subgraph "CodeEntitySpace_OpenaiChat"
        OpenaiChat["OpenaiChat"] --> GetReqConfig["get_request_config()"]
        GetReqConfig --> RequestConfigObj["RequestConfig"]
    end

    TokenResult --> RequestConfigObj
```

Sources: [g4f/Provider/openai/har_file.py:52-194](), [g4f/Provider/needs_auth/OpenaiChat.py:60-70]()

---

## Cloudflare Turnstile & CDP Automation (DeepInfra)

Providers like DeepInfra enforce Cloudflare Turnstile challenges. `g4f` automates this challenge resolution using `CDPSession` without requiring manual intervention.

### Implementation Details in DeepInfra
The `_get_turnstile_token_async` function controls a headless/headed browser session to solve the challenge:
1. **Navigation & Interception**: Navigates to the model page and injects a fetch interceptor script to mock `/chat/completions` endpoints. [g4f/Provider/DeepInfra.py:18-33]()
2. **User Simulation**: Clicks cookie consent dialogs, focuses on window areas, locates the `textarea`, and inputs a randomized test prompt (`Hello`, `Hi`, etc.) using native CDP `Input.insertText` commands. [g4f/Provider/DeepInfra.py:35-96]()
3. **Token Polling**: Periodically evaluates the DOM for the value of `[name=cf-turnstile-response]` until the token is successfully populated. [g4f/Provider/DeepInfra.py:117-138]()

```mermaid
sequenceDiagram
    participant P as "DeepInfra Provider"
    participant D as "_get_turnstile_token_async()"
    participant S as "CDPSession"
    participant B as "Browser DOM"

    P->>D: get_turnstile_token_async(model)
    D->>S: start session
    S->>B: navigate(https://deepinfra.com/model)
    S->>B: evaluate_js(fetch_blocker_js)
    S->>B: click(200, 400) / focus textarea
    S->>B: Input.insertText("Hello")
    B-->>S: Turnstile Widget Executed
    loop Poll (up to 30s)
        S->>B: document.querySelector('[name=cf-turnstile-response]').value
        B-->>S: cf_turnstile_token string
    end
    S-->>P: Return token
```

Sources: [g4f/Provider/DeepInfra.py:11-145]()

---

## Aliyun Captcha Solver (GLM)

The GLM provider (`z.ai`) utilizes Aliyun Captcha V3. `g4f` addresses this via `captcha_solver.py`, which injects the Aliyun SDK into an automated browser context (`zendriver`/`nodriver`) to capture the verification parameter.

### Key Mechanisms
- **Headless Execution**: Bypasses bot detection flags (`navigator.webdriver`).
- **CDP Request Interception**: Overrides response payloads to serve the custom captcha verification harness.
- **Token Caching**: Caches solved tokens for short durations to prevent redundant solver execution overhead.

Sources: [g4f/Provider/glm/captcha_solver.py:1-19]()

---

## Summary of Key Classes and Entities

| Symbol / Class | File Location | Role / Description |
| :--- | :--- | :--- |
| `RequestConfig` | [g4f/Provider/openai/har_file.py:31-40]() | Dataclass storing cookies, headers, access tokens, proof tokens, and Turnstile tokens. |
| `arkReq` | [g4f/Provider/openai/har_file.py:42-50]() | Holds Arkose challenge parameters (`arkURL`, `arkBx`, `arkHeader`, `arkBody`). |
| `OpenaiChat` | [g4f/Provider/needs_auth/OpenaiChat.py:164-185]() | ChatGPT integration class utilizing `AccessTokenAuthMixin` and proof-of-work modules. |
| `_get_turnstile_token_async` | [g4f/Provider/DeepInfra.py:11-145]() | CDP-based automation routine for retrieving Cloudflare Turnstile verification values. |

Sources: [g4f/Provider/openai/har_file.py:31-50](), [g4f/Provider/needs_auth/OpenaiChat.py:164-185](), [g4f/Provider/DeepInfra.py:11-145]()

---

# Page: Media & File Processing

# Media & File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



This document covers the media and file processing subsystem in g4f, which handles detection, validation, conversion, storage, and serving of various media types (images, audio, video) and document formats (PDF, DOCX, XLSX, etc.). This includes the response type hierarchy for media, the image processing pipeline, document text extraction, the bucket system for file context, and provider-specific upload/download protocols.

For information about using the client library to generate images, see [Image Generation](#4.3). For details on web GUI file management, see [File Management & Buckets](#6.2). For media serving endpoints in the HTTP API, see [API Endpoints](#5.2).

---

## Media Type System

The media type system provides format detection, validation, and type classification for images, audio, and video files. It supports both file-based and data URI-based media inputs.

### Supported Formats

The system maintains mappings between file extensions and MIME types:

| **Category** | **Extensions** | **MIME Types** |
|-------------|---------------|----------------|
| Images | `jpeg`, `jpg`, `png`, `gif`, `webp` | `image/jpeg`, `image/png`, `image/gif`, `image/webp` |
| Audio | `wav`, `mp3`, `flac`, `opus`, `ogg`, `m4a` | `audio/wav`, `audio/mpeg`, `audio/flac`, `audio/opus`, `audio/ogg`, `audio/m4a` |
| Video | `mkv`, `webm`, `mp4`, `mov`, `avi`, `ogv`, `mpg`, `mpeg` | `video/x-matroska`, `video/webm`, `video/mp4`, `video/quicktime`, `video/x-msvideo`, `video/ogg`, `video/mpeg` |

The bidirectional mapping is defined in `EXTENSIONS_MAP` and `MEDIA_TYPE_MAP` [g4f/image/__init__.py:34-61]().

### Format Detection

```mermaid
graph TB
    Input["Media Input<br/>(file, URL, data URI, bytes)"]
    
    ExtCheck["get_extension()<br/>Extract file extension"]
    MagicCheck["is_accepted_format()<br/>Magic number detection"]
    DataURICheck["is_data_uri_an_image()<br/>Parse data URI"]
    
    ValidateImage["is_valid_media()"]
    ValidateAudio["is_data_an_audio()"]
    
    Result["Media Type<br/>(MIME type string)"]
    
    Input --> ExtCheck
    Input --> DataURICheck
    Input --> MagicCheck
    
    ExtCheck --> ValidateImage
    DataURICheck --> ValidateImage
    MagicCheck --> ValidateImage
    
    ExtCheck --> ValidateAudio
    DataURICheck --> ValidateAudio
    
    ValidateImage --> Result
    ValidateAudio --> Result
```

**Format Detection Flow**

Sources: [g4f/image/__init__.py:102-106](), [g4f/image/__init__.py:171-200](), [g4f/image/__init__.py:224-240]()

The system detects media types through multiple strategies:

1. **Extension-based**: `get_extension()` extracts the file extension and looks it up in `EXTENSIONS_MAP` [g4f/image/__init__.py:102-106]().
2. **Magic number**: `is_accepted_format()` reads file headers to identify format [g4f/image/__init__.py:175-176]().
3. **Data URI parsing**: `is_data_uri_an_image()` validates and extracts MIME type from data URIs [g4f/image/__init__.py:224-240]().
4. **Safety checks**: `is_safe_url()` ensures URLs do not point to private or reserved addresses [g4f/image/__init__.py:125-168]().

For details, see [Media Type System](#10.1).

---

## Response Type Hierarchy

The response type system provides structured representations of media outputs from providers, with specialized classes for different media types.

### Response Type Architecture

```mermaid
classDiagram
    class ResponseType {
        <<abstract>>
    }
    
    class MediaResponse {
        +urls: str | list
        +alt: str
        +options: dict
    }
    
    class ImageResponse {
        +to_string() str
    }
    
    class VideoResponse {
        +urls: list
    }
    
    class AudioResponse {
        +data: str
        +transcript: str
        +to_uri() str
    }
    
    ResponseType <|-- MediaResponse
    MediaResponse <|-- ImageResponse
    MediaResponse <|-- VideoResponse
    ResponseType <|-- AudioResponse
```

**Response Type Class Hierarchy**

Sources: [g4f/providers/response.py:349-370](), [g4f/providers/response.py:399-419]()

### MediaResponse Base Class

`MediaResponse` is the base class for image and video responses [g4f/providers/response.py:399-419](). It normalizes URLs and manages metadata options like cookies and headers.

### AudioResponse

`AudioResponse` represents audio content with optional transcription [g4f/providers/response.py:349-370](). It can hold base64 data or local `/media/` paths.

For details, see [Response Type Hierarchy](#10.2).

---

## Image Processing Pipeline

The image processing pipeline handles image conversion, orientation correction, and format validation.

### Image Processing Flow

```mermaid
graph TB
    Input["Image Input<br/>(any ImageType)"]
    
    LoadImage["to_image()<br/>Load as PIL Image"]
    SVGCheck["SVG support<br/>via cairosvg"]
    
    Process["process_image()<br/>Resize & Strip EXIF"]
    
    SaveTarget["Save to target<br/>with compression"]
    
    Input --> LoadImage
    LoadImage --> SVGCheck
    SVGCheck --> Process
    Process --> SaveTarget
```

**Image Processing Pipeline**

Sources: [g4f/image/__init__.py:63-99](), [g4f/image/__init__.py:334-363]()

### to_image() Function

The `to_image()` function converts any input (bytes, data URI, string) to a PIL Image object [g4f/image/__init__.py:63-99](). It includes specialized support for SVG images using the `cairosvg` package [g4f/image/__init__.py:80-89]().

### Thumbnail Generation

During file upload, the system generates thumbnails to optimize client-side rendering. This is managed via `copy_media()` when the `thumbnail` flag is set [g4f/image/copy_images.py:158-160]().

For details, see [Image Processing Pipeline](#10.3).

---

## File Processing & Document Handling

The file processing subsystem extracts text content from various document formats for use as context in conversations.

### Supported File Types

The system supports a wide range of document formats including PDF, DOCX, ODT, EPUB, XLSX, and HTML [g4f/tools/files.py:118-157]().

### stream_read_files() Function

The `stream_read_files()` function provides format-specific extraction [g4f/tools/files.py:189-241]():
- **PDF**: Uses `PyPDF2`, `pdfplumber`, or `pdfminer` [g4f/tools/files.py:221-234]().
- **DOCX**: Uses `python-docx` or `docx2txt` [g4f/tools/files.py:235-240]().
- **ZIP**: Recursively extracts and processes supported files [g4f/tools/files.py:199-219]().

For details, see [File Processing & Document Handling](#10.4).

---

## Media Storage

The media storage subsystem manages persistent storage of generated and uploaded media files.

### Storage Locations

The system uses multiple storage directories [g4f/image/copy_images.py:23-31]():
- **`generated_images/`** or **`generated_media/`**: Primary storage for generated content.
- **`.buckets/`**: Storage for user-uploaded files associated with a session, managed via `get_bucket_dir()` [g4f/tools/files.py:88]().

### copy_media() Function

The `copy_media()` function downloads and stores images locally with secure filenames [g4f/image/copy_images.py:138-155](). It handles parallel downloads using an `aiohttp` session and ensures the target directory exists [g4f/image/copy_images.py:164-169]().

For details, see [Media Storage](#10.5).

---

## Media Upload Flows

The system supports multiple media upload patterns, including bucket-based uploads and provider-specific protocols.

### Bucket Upload Flow

```mermaid
sequenceDiagram
    participant Client
    participant UploadAPI as "POST /backend-api/v2/files"
    participant Bucket as "get_bucket_dir()"
    participant Files as "g4f.tools.files"
    
    Client->>UploadAPI: Upload files (multipart)
    UploadAPI->>Bucket: Save original media
    UploadAPI->>Files: stream_read_files()
    Files-->>UploadAPI: Extracted Text
    UploadAPI-->>Client: {bucket_id, files, media}
```

**Bucket File Upload Sequence**

Sources: [g4f/tools/files.py:189-207](), [g4f/image/copy_images.py:138-155]()

### save_response_media() Function

The `save_response_media()` function handles the storage of media returned by providers, creating `AudioResponse`, `VideoResponse`, or `ImageResponse` objects with local `/media/` paths [g4f/image/copy_images.py:68-121]().

### Provider-Specific Flows
Providers like `OperaAria` implement custom `_upload_file` methods to handle binary data transmission to their specific API endpoints [g4f/Provider/OperaAria.py:193-210](). Other providers like `Video` utilize `RequestConfig.search_flim` to retrieve media URLs based on prompts [g4f/Provider/needs_auth/Video.py:60-123]().

For details, see [Media Upload Flows](#10.6).

---

## Summary

The media and file processing subsystem provides comprehensive handling of images, audio, video, and documents throughout the g4f platform:

- **Media Type System**: Detects and validates file formats using extensions and magic numbers.
- **Response Types**: Structured classes for different media outputs.
- **Image Processing**: Pipeline for orientation correction and format conversion.
- **Document Processing**: Extracts text from PDFs, Office docs, and archives.
- **Storage**: Managed directory structure for generated and uploaded content.
- **Upload Flows**: Supports bucket-based context and provider-specific media inputs.

---

# Page: Media Type System

# Media Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



## Purpose and Scope

The Media Type System is g4f's comprehensive framework for handling images, audio, and video throughout the request-response pipeline. It provides standardized type definitions, format detection, validation, conversion utilities, and storage mechanisms that enable seamless media processing across all providers.

This page covers media type definitions, conversion functions, validation logic, and the response type hierarchy. For information about file processing (PDF, DOCX, etc.), see [File Processing & Document Handling](10.4). For API endpoints that serve media, see [API Endpoints](5.2).

Sources: [g4f/image/__init__.py:1-62](), [g4f/providers/response.py:1-226]()

---

## Core Type Definitions

The system defines mappings between file extensions and MIME types in two complementary dictionaries located in `g4f/image/__init__.py`.

```python
EXTENSIONS_MAP: dict[str, str] = {
    # Image
    "jpeg": "image/jpeg",
    "jpg": "image/jpeg",
    "png": "image/png",
    "gif": "image/gif",
    "webp": "image/webp",
    # Audio
    "wav": "audio/wav",
    "mp3": "audio/mpeg",
    "flac": "audio/flac",
    "opus": "audio/opus",
    "ogg": "audio/ogg",
    "m4a": "audio/m4a",
     # Video
    "mkv": "video/x-matroska",
    "webm": "video/webm",
    "mp4": "video/mp4",
    "mov": "video/quicktime",
    "avi": "video/x-msvideo",
    "ogv": "video/ogg",
    "mpg": "video/mpeg",
    "mpeg": "video/mpeg",
}

MEDIA_TYPE_MAP: dict[str, str] = {value: key for key, value in EXTENSIONS_MAP.items()}
MEDIA_TYPE_MAP["audio/webm"] = "webm"
```

### Supported Media Formats

| Category | Extensions | MIME Types |
|----------|-----------|------------|
| **Images** | jpg, jpeg, png, gif, webp | image/jpeg, image/png, image/gif, image/webp |
| **Audio** | wav, mp3, flac, opus, ogg, m4a | audio/wav, audio/mpeg, audio/flac, audio/opus, audio/ogg, audio/m4a |
| **Video** | mkv, webm, mp4, mov, avi, ogv, mpg, mpeg | video/x-matroska, video/webm, video/mp4, video/quicktime, video/x-msvideo, video/ogg, video/mpeg |

Sources: [g4f/image/__init__.py:34-61]()

---

## Media Type Architecture

The following diagram bridges the natural language concepts of media handling to the specific code entities in the `g4f` package.

### Architecture: Entity Mapping

```mermaid
graph TB
    subgraph "Type Definitions"
        EXTENSIONS_MAP["EXTENSIONS_MAP"]
        MEDIA_TYPE_MAP["MEDIA_TYPE_MAP"]
    end
    
    subgraph "Input Forms"
        PIL["PIL.Image.Image"]
        Bytes["bytes"]
        DataURI["DataURI"]
        FilePath["PathLike"]
        URL["URL"]
    end
    
    subgraph "Conversion Layer"
        to_image["to_image"]
        extract_data_uri["extract_data_uri"]
    end
    
    subgraph "Validation Layer"
        is_allowed_extension["is_allowed_extension"]
        is_data_an_media["is_data_an_media"]
        is_data_an_audio["is_data_an_audio"]
        is_accepted_format["is_accepted_format"]
    end
    
    subgraph "Response Types"
        ResponseType["ResponseType"]
        ImageResponse["ImageResponse"]
        AudioResponse["AudioResponse"]
        VideoResponse["VideoResponse"]
    end
    
    PIL --> to_image
    Bytes --> to_image
    DataURI --> extract_data_uri
    FilePath --> to_image
    URL --> to_image
    
    extract_data_uri --> Bytes
    Bytes --> is_accepted_format
    
    DataURI --> is_data_an_media
    FilePath --> is_allowed_extension
    
    is_allowed_extension --> EXTENSIONS_MAP
    is_data_an_audio --> EXTENSIONS_MAP
    
    ResponseType --> ImageResponse
    ResponseType --> AudioResponse
    ResponseType --> VideoResponse
```

Sources: [g4f/image/__init__.py:34-199](), [g4f/providers/response.py:135-226](), [g4f/image/__init__.py:30]()

---

## Type Conversion Functions

### ImageType Definition
The `ImageType` union type represents all acceptable input formats for images. It is used across the codebase to handle polymorphic media inputs.

### to_image()
Converts any `ImageType` to a `PIL.Image.Image` object:
- **Input:** `image: ImageType, is_svg: bool = False`
- **Output:** `PIL.Image.Image`
- **Process:**
  1. Checks for `pillow` requirements.
  2. Extracts data URI if string starts with `"data:"` via `extract_data_uri`.
  3. For SVG: uses `cairosvg` to convert bytes to PNG.
  4. For bytes: validates format via `is_accepted_format` and opens as `PIL.Image`.

### detect_mimetype()
Specific providers like `OperaAria` implement their own internal detection for binary streams:
- **Input:** `data: bytes, filename: str = None`
- **Process:** Checks magic bytes for PNG (`\x89PNG`), JPEG (`\xff\xd8`), and WebP (`RIFF...WEBP`).

Sources: [g4f/image/__init__.py:63-99](), [g4f/Provider/OperaAria.py:177-185]()

---

## Media Validation Pipeline

### Validation Logic: Code Flow

```mermaid
graph LR
    subgraph "Input Entities"
        A1["Filename"]
        A2["DataURI"]
        A3["Bytes"]
        A4["URL"]
    end
    
    subgraph "Validation Logic"
        B1["is_allowed_extension"]
        B2["is_data_uri_an_image"]
        B3["is_accepted_format"]
        B4["is_data_an_audio"]
        B5["is_data_an_media"]
        B6["is_safe_url"]
    end
    
    subgraph "Validation Results"
        D1["MIMETypeString"]
        D2["None"]
        D3["ValueError"]
    end
    
    A1 --> B1
    A2 --> B2
    A2 --> B4
    A3 --> B3
    A4 --> B6
    B6 --> B5
    
    B1 --> D1
    B1 --> D2
    B2 --> D3
    B3 --> D1
    B5 --> D1
```

### Validation Functions

- **is_allowed_extension(filename: str) -> Optional[str]**: Extracts extension using `get_extension` and returns MIME type from `EXTENSIONS_MAP` if valid.
- **is_data_uri_an_image(data_uri: str) -> bool**: Validates data URI headers and raises `ValueError` if unrecognized.
- **is_data_an_audio(data_uri: str, filename: str) -> str**: Checks filename extension first, then falls back to data URI parsing.
- **is_data_an_media(data, filename: str) -> str**: Orchestrates validation across audio and images, handling URLs by parsing path extensions.
- **is_safe_url(url: str, allow_local: bool = False) -> bool**: Ensures URLs point to public http/https addresses and not private/loopback/reserved IP addresses.

Sources: [g4f/image/__init__.py:109-215]()

---

## Response Type Hierarchy

Structured objects for media flowing through the provider pipeline are defined in `g4f/providers/response.py`.

### Media Classes

- **ResponseType**: The abstract base for all response types.
- **ImageResponse**: Represents generated images. Stores `images` (string or list), `alt` text, and `source_url`. The `__str__` method generates markdown links using `format_images_markdown`.
- **AudioResponse**: Represents audio data. Stores `data_uri` (base64 or URL), `transcript`, and `source_url`.
- **VideoResponse**: Represents video files, inheriting similar structures for URL handling.

Sources: [g4f/providers/response.py:135-226](), [g4f/image/copy_images.py:18-18]()

---

## Media Storage System

Generated media is stored locally and served through the API via `g4f/image/copy_images.py`.

- **save_response_media()**: Saves streaming response data to a local file, extracting `content_type` from response headers and yielding `AudioResponse`, `VideoResponse`, or `ImageResponse` objects.
- **copy_media()**: Downloads remote media and stores it locally using `ClientSession` and `get_filename`.
- **get_filename()**: Generates secure filenames based on timestamps, sanitized tags/alt text, and SHA256 hashes.
- **get_media_dir()**: Resolves the local storage path (`./generated_images` or `./generated_media`).

Sources: [g4f/image/copy_images.py:27-143]()

---

## Tool Integration & Media Handling

The system integrates media handling into tools like the bucket system and providers.

- **render_media()**: Renders media from a bucket ID and filename, returning local `Path`, base64 string, or data URI.
- **merge_media()**: Aggregates media from the last user message and additional request media.
- **render_messages()**: Standardizes message content before provider transmission.
- **Video**: The `Video` provider uses `RequestConfig` to search for videos via external APIs and yields `VideoResponse` objects.

Sources: [g4f/tools/media.py:20-135](), [g4f/Provider/needs_auth/Video.py:26-164]()

---

# Page: Response Type Hierarchy

# Response Type Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/client/types.py](g4f/client/types.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



This document describes the response type system in `g4f`, which defines a structured hierarchy of classes used to represent different types of data that can be yielded during streaming completion generation. These response types enable typed, rich communication between providers and clients, supporting text, media, metadata, tool calls, and reasoning information.

---

## Overview

The response type system is built around a central `ResponseType` abstract base class [g4f/providers/response.py:135-139](). All response types fall into two main categories:

1. **Visible Responses**: Types that produce visible output when converted to strings (e.g., text, images, audio, citations). The function `is_content(chunk)` determines visibility [g4f/providers/response.py:12-18]().
2. **Hidden Responses**: Types that carry metadata or control information but produce empty strings by default to avoid cluttering the primary text stream [g4f/providers/response.py:216-220]().

The system uses multiple inheritance and mixin patterns to share functionality for JSON serialization and nested object handling.

Sources: [g4f/providers/response.py:12-18](), [g4f/providers/response.py:135-220]()

---

## Base Class Hierarchy

The hierarchy uses mixins to provide serialization capabilities. `JsonMixin` handles simple attribute-to-dict mapping [g4f/providers/response.py:142-164](), while `ObjectMixin` supports recursive dictionary-to-object conversion for nested structures, ensuring that nested dictionaries are instantiated as `ObjectMixin` instances [g4f/providers/response.py:170-208]().

### Core Class Diagram

Title: "Response Type Base Architecture"
```mermaid
classDiagram
    class ResponseType {
        <<abstract>>
        +__str__()* str
    }
    
    class JsonMixin {
        +__init__(**kwargs)
        +get_dict() Dict
        +from_dict(data) JsonMixin
        +reset()
    }
    
    class ObjectMixin {
        +__init__(**kwargs)
        +get_dict() Dict
        +from_dict(data) ObjectMixin
        +get(key, default) any
    }
    
    class HiddenResponse {
        +__str__() ""
    }
    
    ResponseType <|-- HiddenResponse
    ResponseType <|-- RawResponse
    ResponseType <|-- JsonResponse
    
    JsonMixin <|-- RawResponse
    
    ObjectMixin <|-- JsonResponse
    ObjectMixin <|-- HeadersResponse
    ObjectMixin <|-- JsonRequest
    
    click ResponseType href "https://github.com/xtekky/gpt4free" "ResponseType class"
```

Sources: [g4f/providers/response.py:135-226]()

---

## Visible Response Types

Visible response types produce output when converted to strings. These are the primary content types that appear in the final response to users. The helper function `is_content(chunk)` is used to identify these types during processing [g4f/providers/response.py:12-18]().

### Text and Reasoning Responses

| Class | Purpose | String Output |
| :--- | :--- | :--- |
| `str` | Plain text chunks | The text itself |
| `Reasoning` | Thinking/reasoning tokens | Token text or status messages [g4f/providers/response.py:12-18]() |
| `MediaResponse` | Base media output | Container for URLs and alt text |

Sources: [g4f/providers/response.py:12-18](), [g4f/providers/response.py:135-18()]()

### Media Response Types

Media types are specialized to render as Markdown or HTML tags. These are frequently used by providers that support image generation or multi-modal output.

Title: "Media Response Class Hierarchy"
```mermaid
classDiagram
    class MediaResponse {
        +urls: Union[str, List[str]]
        +alt: str
        +options: Dict
        +get(key, default)
        +get_list() List[str]
    }
    
    class ImageResponse {
        +to_string() str
        +__str__() str
    }
    
    class VideoResponse {
        +__str__() str
    }
    
    class AudioResponse {
        +data: str
        +transcript: str
        +to_uri() str
        +__str__() str
    }
    
    ResponseType <|-- MediaResponse
    MediaResponse <|-- ImageResponse
    MediaResponse <|-- VideoResponse
    ResponseType <|-- AudioResponse
```

Sources: [g4f/providers/response.py:135-226](), [g4f/image/copy_images.py:68-130]()

---

## Hidden Response Types

Hidden responses carry metadata and control information but produce empty strings when rendered via `__str__` [g4f/providers/response.py:216-220]().

### Common Hidden Response Types

| Class | Purpose | Key Attributes |
| :--- | :--- | :--- |
| `HiddenResponse` | Base for metadata chunks | Returns `""` on `__str__` [g4f/providers/response.py:216-220]() |
| `HeadersResponse` | HTTP Metadata | Dictionary of response headers [g4f/providers/response.py:222-224]() |
| `JsonRequest` | Request payloads | Serialized JSON dictionaries [g4f/providers/response.py:226-226]() |

Sources: [g4f/providers/response.py:216-226]()

---

## Response Processing and Data Flow

### Natural Language to Code Entity Space

This diagram shows how concepts from a natural language request or provider event map to specific code entities in the response hierarchy.

Title: "Concept to Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["\"Thinking...\""] 
        B["\"Generated an image\""]
        C["\"Token usage info\""]
        D["\"Stop generating\""]
    end

    subgraph "CodeEntitySpace"
        A --> Reasoning["Reasoning"]
        B --> ImageResponse["ImageResponse"]
        C --> Usage["JsonMixin / Usage"]
        D --> FinishReason["RawResponse"]
    end

    subgraph "ExecutionLayer"
        Reasoning --> StreamSession["StreamSession"]
        ImageResponse --> StreamSession
        Usage --> StreamSession
        FinishReason --> StreamSession
    end
```

Sources: [g4f/providers/response.py:12-226]()

### Data Flow: From Provider to Consumer

The iteration and chunk filtering process relies on helper functions such as `concat_chunks` and `is_content` to separate visible text streams from auxiliary metadata.

Title: "Response Processing Pipeline"
```mermaid
sequenceDiagram
    participant P as "AsyncGeneratorProvider"
    participant H as "concat_chunks / is_content"
    participant C as "Client / Consumer"

    P->>H: yields str / ResponseType chunk
    H->>H: Check is_content(chunk)
    alt Visible Content
        H-->>C: Stream text or MediaResponse
    else Hidden Metadata
        H-->>H: Suppress string output (HiddenResponse)
    end
```

Sources: [g4f/providers/response.py:12-18](), [g4f/providers/helper.py:171-180]()

---

## Media Handling Utilities

The response system relies on specialized formatting functions to ensure consistency across different UI clients.

* **URL Quoting**: `quote_url` ensures URLs are properly escaped while preserving protocol and domain structure [g4f/providers/response.py:20-47]().
* **Link Formatting**: `format_link` creates markdown links, automatically extracting titles from URLs if not provided [g4f/providers/response.py:62-81]().
* **Image Formatting**: `format_image` generates the final Markdown string used in the `__str__` method of image response handlers [g4f/providers/response.py:83-99]().

Sources: [g4f/providers/response.py:20-99]()

---

## Summary Table: Visibility and Serialization

| Category | Base Class | Serialization Mixin | `__str__` Behavior |
| :--- | :--- | :--- | :--- |
| **Raw Data** | `RawResponse` | `JsonMixin` | Stringified dict [g4f/providers/response.py:166-167]() |
| **Structured JSON** | `JsonResponse` | `ObjectMixin` | Stringified nested dict [g4f/providers/response.py:209-214]() |
| **Metadata** | `HiddenResponse` | Varies | `""` (Empty String) [g4f/providers/response.py:216-220]() |

Sources: [g4f/providers/response.py:135-226]()

---

# Page: Image Processing Pipeline

# Image Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



## Purpose and Scope

The image processing pipeline in `g4f` provides infrastructure for handling, validating, and transforming media assets including images, audio, and video. It acts as the translation layer between raw user inputs (URLs, base64 strings, file paths) and the standardized formats required by AI providers. The pipeline manages format detection via magic numbers, thumbnail generation, EXIF metadata handling, format validation, and SSRF prevention.

Sources: [g4f/image/__init__.py:1-33](), [g4f/image/copy_images.py:1-21]()

---

## Media Type System

The system uses centralized dictionaries to manage associations between file extensions and MIME types. These mappings are used for both validation and header generation during media uploads and rendering.

### Supported Media Formats

| Category | Extensions | MIME Types |
| :--- | :--- | :--- |
| **Image** | `jpeg`, `jpg`, `png`, `gif`, `webp` | `image/jpeg`, `image/png`, `image/gif`, `image/webp` |
| **Audio** | `wav`, `mp3`, `flac`, `opus`, `ogg`, `m4a` | `audio/wav`, `audio/mpeg`, `audio/flac`, `audio/opus`, `audio/ogg`, `audio/m4a` |
| **Video** | `mkv`, `webm`, `mp4`, `mov`, `avi`, `ogv`, `mpg`, `mpeg` | `video/x-matroska`, `video/webm`, `video/mp4`, `video/quicktime`, `video/x-msvideo`, `video/mpeg` |

Sources: [g4f/image/__init__.py:34-57](), [g4f/image/__init__.py:59-61]()

---

## Core Processing Logic

### Image Normalization (`to_image`)

The `to_image` function (`g4f/image/__init__.py`) is the entry point for converting various `ImageType` inputs into a `PIL.Image` object. It handles Data URI extraction, acceptance validation, and SVG-to-PNG conversion via `cairosvg`.

**Diagram: Image Normalization Pipeline**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Image Input (ImageType)"]
    end

    subgraph "CodeEntitySpace"
        B["g4f.image.to_image()"]
        C["g4f.image.is_data_uri_an_image()"]
        D["g4f.image.extract_data_uri()"]
        E["g4f.image.is_accepted_format()"]
        F["PIL.Image.open()"]
    end

    A --> B
    B -->| "Data URI string" | C
    C --> D
    D --> E
    B -->| "Raw bytes" | E
    E --> F
    F -->| "PIL Image Object" | G["Normalized Image"]
```
Sources: [g4f/image/__init__.py:63-99]()

---

## Media Storage and Local Copying

The `copy_images.py` module manages local persistence for generated and fetched media files. It stores assets in `./generated_images` or `./generated_media` [g4f/image/copy_images.py:23-31]() to ensure the Web GUI can serve them via relative routes.

### Local Persistence Flow

**Diagram: Media Copying & Storage Pipeline**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["External Media URL / Data URI"]
    end

    subgraph "CodeEntitySpace"
        B["g4f.image.copy_images.copy_media()"]
        C["g4f.image.copy_images.save_response_media()"]
        D["g4f.image.copy_images.get_filename()"]
        E["os.makedirs()"]
    end

    subgraph "StorageSpace"
        F["./generated_images"]
        G["./generated_media"]
    end

    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
```
Sources: [g4f/image/copy_images.py:23-51](), [g4f/image/copy_images.py:68-143](), [g4f/image/copy_images.py:146-213]()

### Secure Filename Generation
Filenames are generated using `get_filename` (`g4f/image/copy_images.py`), combining timestamps, sanitized descriptions, and SHA-256 content hashes to prevent collisions and directory traversal vulnerabilities [g4f/image/copy_images.py:132-143]().

Sources: [g4f/image/copy_images.py:132-143]()

---

## Validation and Security

### URL Safety (`is_safe_url`)
To prevent Server-Side Request Forgery (SSRF) when fetching remote media, `is_safe_url` ensures that URLs:
1. Use `http` or `https` schemes [g4f/image/__init__.py:135-139]().
2. Do not contain backslashes [g4f/image/__init__.py:141-142]().
3. Do not resolve to private, loopback, link-local, or reserved IP addresses via `socket.getaddrinfo` [g4f/image/__init__.py:159-180]().

Sources: [g4f/image/__init__.py:125-183]()

### Format Validation
Binary inputs are inspected via `is_accepted_format` to verify magic numbers against known headers for JPEG, PNG, GIF, and WebP, independent of file extensions.

Sources: [g4f/image/__init__.py:186-215]()

---

## Provider Integration

Media assets are integrated into provider requests via rendering utilities and response wrappers.

### Message Rendering

The `render_messages` function (`g4f/tools/media.py`) converts message parts into provider-ready formats, embedding data URIs and audio inputs where appropriate [g4f/tools/media.py:95-135]().

Sources: [g4f/tools/media.py:95-135]()

### Response Types

Generated media assets return specific response classes defined in `g4f/providers/response.py`:
- `ImageResponse`: Represents an image with prompt and source URL.
- `AudioResponse`: Represents audio with transcript and playback URL.
- `VideoResponse`: Represents video streams or search results.

Sources: [g4f/image/copy_images.py:18](), [g4f/image/copy_images.py:116-130]()

---

## Summary of Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `to_image` | `g4f/image/__init__.py` | Converts input string, bytes, or file to PIL Image object [g4f/image/__init__.py:63-99]() |
| `is_safe_url` | `g4f/image/__init__.py` | Validates URLs against SSRF and private IP ranges [g4f/image/__init__.py:125-183]() |
| `copy_media` | `g4f/image/copy_images.py` | Downloads and stores remote images/videos locally [g4f/image/copy_images.py:146-213]() |
| `save_response_media` | `g4f/image/copy_images.py` | Saves response payloads into local media files [g4f/image/copy_images.py:68-131]() |
| `render_messages` | `g4f/tools/media.py` | Transforms message history and attachments for model input [g4f/tools/media.py:95-135]() |
| `render_media` | `g4f/tools/media.py` | Resolves bucket stored media paths to data URIs or paths [g4f/tools/media.py:20-40]() |

Sources: [g4f/image/__init__.py:63-183](), [g4f/image/copy_images.py:68-213](), [g4f/tools/media.py:20-135]()

---

# Page: File Processing & Document Handling

# File Processing & Document Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/integration/markitdown/_audio_converter.py](g4f/integration/markitdown/_audio_converter.py)
- [g4f/integration/markitdown/_base_converter.py](g4f/integration/markitdown/_base_converter.py)
- [g4f/integration/markitdown/_image_converter.py](g4f/integration/markitdown/_image_converter.py)
- [g4f/integration/markitdown/_llm_caption.py](g4f/integration/markitdown/_llm_caption.py)
- [g4f/integration/markitdown/_transcribe_audio.py](g4f/integration/markitdown/_transcribe_audio.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



This page documents the file processing and document handling systems in `g4f`, which enable extracting text content from various document formats (PDF, DOCX, XLSX, EPUB, audio, video, etc.), processing URLs, managing file buckets, and streaming large documents efficiently with caching, optional `spaCy`-based text refinement, and `MarkItDown` converters.

For image and media upload flows (provider-specific protocols), see [Media Upload Flows](#10.6). For media type detection and conversion utilities, see [Media Type System](#10.1). For bucket tool usage in the request pipeline, see [Bucket Tool & File Context](#11.3).

---

## Overview & Architecture

The file processing system provides a complete pipeline for ingesting diverse document formats, extracting text content, and making it available to language models. The architecture supports both local file processing and remote URL downloading with specialized conversion via `MarkItDown` and audio/video transcription modules.

### System Components

```mermaid
graph TB
    subgraph "Natural Language Space"
        LocalFiles["Local Files (.pdf, .docx, .xlsx)"]
        URLs["URLs & Web Content"]
        AudioFiles["Audio & Video Files (.wav, .mp3, .webm)"]
    end
    
    subgraph "Code Entity Space"
        supports_filename["g4f.tools.files.supports_filename()"]
        stream_read_files["g4f.tools.files.stream_read_files()"]
        AudioConverter["g4f.integration.markitdown.AudioConverter"]
        transcribe_audio["g4f.integration.markitdown.transcribe_audio()"]
        cache_stream["g4f.tools.files.cache_stream()"]
        spacy_refine_chunks["g4f.tools.files.spacy_refine_chunks()"]
    end
    
    LocalFiles --> supports_filename
    supports_filename --> stream_read_files
    stream_read_files --> cache_stream
    
    AudioFiles --> AudioConverter
    AudioConverter --> transcribe_audio
    
    cache_stream --> spacy_refine_chunks
```

**Sources:** [g4f/tools/files.py:119-158](), [g4f/integration/markitdown/_audio_converter.py:27-48](), [g4f/integration/markitdown/_transcribe_audio.py:23-35]()

---

## File Type Detection & Validation

The system uses a multi-layered approach to identify file types, supporting diverse formats through extension validation and requirement checks.

### Detection Methods

| Method | Function | Purpose |
|--------|----------|---------|
| Extension check | `supports_filename()` | Validates file extension against supported formats [g4f/tools/files.py:119-158]() |
| Requirement check | `has_...` flags | Verifies if the necessary library for a format is installed [g4f/tools/files.py:17-85]() |
| Media validation | `is_valid_media()` | Validates if bytes or URI represents valid media [g4f/image/__init__.py:201-215]() |
| MIME mapping | `EXTENSIONS_MAP` | Maps file extensions to MIME types [g4f/image/__init__.py:34-57]() |

### Supported Document Formats

The `PLAIN_FILE_EXTENSIONS` constant defines text-based formats that can be read directly:

```python
PLAIN_FILE_EXTENSIONS = [
    "txt", "xml", "json", "js", "har", "sh", "py", "php", "css", "yaml", "sql", "log", "csv", "twig", "md", "arc"
]
```

Document formats requiring specialized parsers:

```mermaid
graph LR
    subgraph "Natural Language Space"
        PDFDoc["PDF Documents"]
        OfficeDoc["Office Files (.docx, .xlsx, .odt)"]
        AudioMedia["Audio/Video Streams"]
    end
    
    subgraph "Code Entity Space"
        PyPDF2Reader["PyPDF2.PdfReader"]
        pdfplumberOpen["pdfplumber.open"]
        Document["docx.Document"]
        PandasExcel["pandas.read_excel"]
        AudioConverter["g4f.integration.markitdown.AudioConverter"]
    end
    
    PDFDoc --> PyPDF2Reader
    PDFDoc --> pdfplumberOpen
    OfficeDoc --> Document
    OfficeDoc --> PandasExcel
    AudioMedia --> AudioConverter
```

**Sources:** [g4f/tools/files.py:96-158](), [g4f/integration/markitdown/_audio_converter.py:27-48]()

---

## Document Text Extraction Pipeline

The core extraction pipeline is implemented in `stream_read_files()`, which iterates through files in a bucket directory and applies format-specific parsers.

### Stream Read Files Flow

```mermaid
sequenceDiagram
    participant Caller
    participant stream_read_files as g4f.tools.files.stream_read_files()
    participant Parser as Format Parser
    participant Yield as Generator Yield
    
    Caller->>stream_read_files: filenames, bucket_dir
    
    loop For each filename
        stream_read_files->>stream_read_files: Check file exists & size > 0
        
        alt .pdf file
            alt has_pypdf2
                stream_read_files->>Parser: PyPDF2.PdfReader()
                loop For each page
                    Parser->>Yield: page.extract_text()
                end
            end
        else .docx file
            alt has_docx
                stream_read_files->>Parser: Document()
                loop For each paragraph
                    Parser->>Yield: para.text
                end
            end
        else .xlsx file
            stream_read_files->>Parser: pd.read_excel()
            loop For each row
                Parser->>Yield: " ".join(row)
            end
        end
        
        stream_read_files->>Yield: "<!-- File: {filename} -->"
    end
```

**Sources:** [g4f/tools/files.py:190-234]()

### Specialized Converters (`MarkItDown` & Audio)

The `MarkItDown` integration and audio converter components expand the system's ability to handle media files and specialized URLs:

- **AudioConverter**: Implements `DocumentConverter` to accept audio/video streams, extract metadata via `exiftool_metadata`, and transcribe speech via `transcribe_audio()` [g4f/integration/markitdown/_audio_converter.py:27-113]().
- **transcribe_audio**: Handles `wav`, `mp3`, `mp4`, and `webm` formats, converting segments via `pydub.AudioSegment` and recognizing speech via `speech_recognition` (using faster-whisper or Google speech recognition) [g4f/integration/markitdown/_transcribe_audio.py:23-58]().

**Sources:** [g4f/integration/markitdown/_audio_converter.py:27-113](), [g4f/integration/markitdown/_transcribe_audio.py:23-58]()

---

## Media & Image Processing

Beyond documents, the system handles images, audio, and videos via the `g4f.image` module, `g4f.image.copy_images`, and local storage helpers.

### Local Media Storage
Media generated by providers or uploaded can be stored locally using `save_response_media()`.
- **Directories**: Uses `./generated_images` or `./generated_media` configured via `get_media_dir()` [g4f/image/copy_images.py:27-31]().
- **Filename Generation**: Filenames are generated using `get_filename()`, combining timestamps, secure prompts, and a SHA256 hash [g4f/image/copy_images.py:132-143]().
- **Detection**: The `is_data_an_media` function identifies MIME types from bytes, files, or URLs [g4f/image/__init__.py:186-199]().

### Media Rendering for Messages
The `render_messages()` and `render_part()` functions prepare message content by converting bucket references or media paths into appropriate `image_url` or `input_audio` objects [g4f/tools/media.py:42-135]().

**Sources:** [g4f/image/__init__.py:186-199](), [g4f/image/copy_images.py:27-143](), [g4f/tools/media.py:42-135]()

---

## Streaming & Caching System

To handle large documents efficiently, the system implements a streaming architecture with caching.

### Cache Hierarchy

```mermaid
graph TB
    subgraph "Input Stage"
        Files["files.txt Inventory"]
    end
    
    subgraph "Code Entity Space"
        stream_read_files["g4f.tools.files.stream_read_files()"]
        spacy_refine_chunks["g4f.tools.files.spacy_refine_chunks()"]
    end
    
    subgraph "Cache Storage"
        PlainCache["plain.cache<br/>Full extracted text"]
        SpacyParts["spacy_NNNN.cache<br/>Refined NLP chunks"]
    end
    
    Files --> stream_read_files
    stream_read_files --> PlainCache
    PlainCache --> spacy_refine_chunks
    spacy_refine_chunks --> SpacyParts
```

**Sources:** [g4f/tools/files.py:161-180](), [g4f/tools/files.py:189-234]()

### `spaCy` Text Refinement

The `spacy_refine_chunks()` function provides linguistic summarization:
- **Model**: `en_core_web_sm` [g4f/tools/files.py:167]().
- **Logic**: It parses text streams into sentences via `doc.sents` and yields the longest sentences as summaries [g4f/tools/files.py:176-179]().

**Sources:** [g4f/tools/files.py:161-180]()

---

## Summary of Format Support

| Format | Library Requirement | Logic Location |
|--------|---------------------|----------------|
| PDF | `PyPDF2`, `pdfplumber`, or `pdfminer` | [g4f/tools/files.py:120-128]() |
| DOCX | `python-docx` or `docx2txt` | [g4f/tools/files.py:130-137]() |
| XLSX | `pandas` | [g4f/tools/files.py:142-143]() |
| ODT | `odfpy` | [g4f/tools/files.py:138-139]() |
| EPUB | `ebooklib` | [g4f/tools/files.py:140-141]() |
| Audio/Video | `speech_recognition`, `pydub` | [g4f/integration/markitdown/_audio_converter.py:27-113]() |
| Media | `Pillow` (Images) | [g4f/image/__init__.py:63-99]() |

**Sources:** [g4f/tools/files.py:17-85](), [g4f/image/__init__.py:63-99](), [g4f/integration/markitdown/_audio_converter.py:27-113]()

---

# Page: Media Storage

# Media Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/files.py](g4f/files.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)
- [projects/android/README.md](projects/android/README.md)
- [projects/android/app/build.gradle](projects/android/app/build.gradle)
- [projects/android/app/src/main/res/mipmap-xhdpi/ic_launcher.png](projects/android/app/src/main/res/mipmap-xhdpi/ic_launcher.png)

</details>



This document describes the media storage system in g4f, which handles the persistence, organization, and serving of generated and uploaded media files (images, audio, video). The system manages local file storage, filename generation, format detection, and HTTP serving endpoints.

For information about media type detection and validation, see [Media Type System](10.1). For image processing and transformation, see [Image Processing Pipeline](10.3). For provider-specific upload protocols, see [Media Upload Flows](10.6).

---

## Storage Directory Structure

The media storage system uses a primary directory for storing all generated and downloaded media files. The storage location follows a fallback pattern prioritized by filesystem access.

**Diagram: Storage Directory Resolution**
```mermaid
graph TB
    subgraph "get_media_dir() Logic"
    CheckAccess["get_media_dir()"]
    ImagesDir["./generated_images"]
    MediaDir["./generated_media"]
    ReturnPath["Return directory path"]
    
    CheckAccess --> CheckImages{"Check R_OK<br/>on images_dir"}
    CheckImages -->|Accessible| ImagesDir
    CheckImages -->|Not accessible| MediaDir
    ImagesDir --> ReturnPath
    MediaDir --> ReturnPath
    end
```
Sources: [g4f/image/copy_images.py:27-31]()

**Directory Selection Logic**

The `get_media_dir()` function determines the active storage directory:
- **Primary**: `./generated_images` (legacy path, checked first) [g4f/image/copy_images.py:23-30]().
- **Fallback**: `./generated_media` (current standard) [g4f/image/copy_images.py:24-31]().

The system checks read access (`os.R_OK`) on `./generated_images` and uses it if accessible; otherwise, it defaults to `./generated_media` [g4f/image/copy_images.py:29-31](). The `ensure_media_dir()` function creates the target directory structure if it doesn't exist using `os.makedirs(media_dir, exist_ok=True)` [g4f/image/copy_images.py:47-50]().

---

## Filename Generation Strategy

Media files are stored with composite filenames that encode metadata for identification, deduplication, and organization. The filename structure ensures uniqueness while maintaining searchability.

**Diagram: Filename Construction**
```mermaid
graph LR
    subgraph "get_filename() Components"
    Timestamp["Unix Timestamp<br/>(int(time.time()))"]
    Tags["Tags + Alt Text<br/>(secure_filename)"]
    Hash["Content Hash<br/>(sha256[:16])"]
    Extension["File Extension<br/>(.jpg, .mp3, etc)"]
    
    Timestamp --> Concat["Concatenate"]
    Tags --> Concat
    Hash --> Concat
    Extension --> Concat
    Concat --> Filename["Final Filename"]
    end
```
Sources: [g4f/image/copy_images.py:132-143]()

**Filename Structure**

The `get_filename()` function constructs filenames with four components:
1. **Timestamp prefix** (`{int(time.time())}_`): Unix epoch for chronological sorting [g4f/image/copy_images.py:136]().
2. **Descriptive segment** (`{secure_filename(tags_str + alt)}_`): Sanitized tags and alt text for human readability [g4f/image/copy_images.py:137]().
3. **Content hash** (`{hashlib.sha256(...).hexdigest()[:16]}`): 16-character hash of the image data or current time for uniqueness [g4f/image/copy_images.py:138-141]().
4. **Extension**: File format indicator derived from the media type [g4f/image/copy_images.py:142]().

**Dynamic Filename Updates**

For downloaded media, filenames may be updated based on HTTP response headers via `update_filename()`:
```python
def update_filename(response, filename: str) -> str:
    date = response.headers.get("last-modified", response.headers.get("date"))
    timestamp = datetime.strptime(date, "%a, %d %b %Y %H:%M:%S %Z").timestamp()
    return str(int(timestamp)) + "_" + filename.split("_", maxsplit=1)[-1]
```
Sources: [g4f/image/copy_images.py:62-65]()

This replaces the initial timestamp with the server's `last-modified` or `date` header timestamp [g4f/image/copy_images.py:63-65]().

---

## Media Type Detection and Extensions

The storage system supports multiple media formats across images, audio, and video categories defined in `EXTENSIONS_MAP` [g4f/image/__init__.py:34-57]().

| Category | Extensions | MIME Types |
|----------|-----------|------------|
| **Images** | jpeg, jpg, png, gif, webp | image/jpeg, image/png, image/gif, image/webp |
| **Audio** | wav, mp3, flac, opus, ogg, m4a | audio/wav, audio/mpeg, audio/flac, audio/opus, audio/ogg, audio/m4a |
| **Video** | mkv, webm, mp4, mov, avi, ogv, mpg, mpeg | video/x-matroska, video/webm, video/mp4, video/quicktime, video/x-msvideo, video/ogg, video/mpeg |

Sources: [g4f/image/__init__.py:34-57]()

**Extension Resolution Strategy**

The `get_media_extension()` function attempts to extract the extension from the URL path or the filename itself [g4f/image/copy_images.py:34-41](). If the extension is not found in `EXTENSIONS_MAP`, it is rejected [g4f/image/copy_images.py:42-43]().

---

## Storage Operations

### Saving Provider Response Media

The `save_response_media()` function handles streaming media responses from AI providers and persists them to disk.

**Diagram: Response Persistence Flow**
```mermaid
sequenceDiagram
    participant P as Provider
    participant S as save_response_media
    participant FS as Filesystem
    participant R as Response Object
    
    P->>S: Response Data + content_type
    S->>S: get_filename(tags, prompt, extension, image)
    S->>FS: ensure_media_dir()
    S->>FS: open(target_path, 'wb')
    
    alt Response is bytes
        S->>FS: f.write(response)
    else Response is stream
        loop Async iteration
            P->>S: chunk
            S->>FS: f.write(chunk)
        end
    end
    
    S->>R: Yield Audio/Video/ImageResponse
```
Sources: [g4f/image/copy_images.py:68-130]()

The function yields different response types based on the `content_type`:
- **Audio**: `AudioResponse(media_url, transcript, source_url=source_url)` [g4f/image/copy_images.py:125]()
- **Video**: `VideoResponse(media_url, prompt, source_url=source_url)` [g4f/image/copy_images.py:127]()
- **Image**: `ImageResponse(media_url, prompt, source_url=source_url)` [g4f/image/copy_images.py:129]()

### Copying and Downloading Media

The `copy_media()` function downloads external media URLs and stores them locally, with support for authentication, proxying, and data URI extraction.

**Logic for URL Processing:**
- **Local Paths**: If a URL starts with `/`, it is returned unchanged [g4f/image/copy_images.py:181-182]().
- **Data URIs**: Decoded using `extract_data_uri()` and written to disk [g4f/image/copy_images.py:19-19]() (referencing module import and extraction utilities).
- **External URLs**: Fetched via `ClientSession.get()`, ensuring the URL is safe via `is_safe_url()` [g4f/image/__init__.py:125-183]().

Sources: [g4f/image/copy_images.py:146-189]()

---

## Bucket System and File Processing

The bucket system provides structured storage for uploaded files and document processing. Each bucket is identified by a `bucket_id`.

### Bucket Directory Structure

The system uses `get_bucket_dir(bucket_id)` to resolve the filesystem path for a specific bucket [g4f/tools/files.py:88]().

**Diagram: Bucket Entity Mapping**
```mermaid
graph TD
    subgraph "Filesystem Space"
    BDir["Bucket Directory"]
    Media["media/"]
    Thumb["thumbnail/"]
    end

    subgraph "Code Entity Space"
    GHB["get_bucket_dir()"]
    RB["read_bucket()"]
    RM["render_media()"]
    end

    GHB -.-> BDir
    RM -.-> Media
    RM -.-> Thumb
```
Sources: [g4f/tools/files.py:88](), [g4f/tools/media.py:20-39]()

### Media Rendering for Messages

The `render_media()` function resolves media URLs into either local paths, base64 strings, or data URIs for injection into the message pipeline [g4f/tools/media.py:20-40]().

**Message Integration Flow:**
1. **`render_messages()`**: Prepares messages for provider consumption, including tool/media rendering [g4f/tools/media.py:95-135]().
2. **`render_part()`**: Converts content parts into standardized formats like `image_url` or `input_audio` [g4f/tools/media.py:42-63]().
3. **`merge_media()`**: Scans user messages and internal buffers to collect all relevant media attachments [g4f/tools/media.py:64-94]().

Sources: [g4f/tools/media.py:20-135]()

---

## Website Content Caching

The `render` function in the website module implements a daily-rotating cache for GUI assets to optimize performance and handle remote content fetching.

**Diagram: Website Cache Logic**
```mermaid
graph TD
    Start["render(filename)"]
    CheckDist{"Check DIST_DIR"}
    CheckCache{"Check .gui_cache/<br/>today/"}
    FetchRemote["Fetch from GITHUB_URL<br/>or DOWNLOAD_URL"]
    SaveCache["Write to Cache File"]
    Serve["send_from_directory()"]

    Start --> CheckDist
    CheckDist -->|Exists| Serve
    CheckDist -->|Missing| CheckCache
    CheckCache -->|Hit| Serve
    CheckCache -->|Miss| FetchRemote
    FetchRemote --> SaveCache
    SaveCache --> Serve
```
Sources: [g4f/gui/server/website.py:20-114]()

The cache is organized by date (`datetime.today().strftime("%Y-%m-%d")`) and versioning. It handles `.html` template substitution for version strings [g4f/gui/server/website.py:20-114]().

---

## API Serving Endpoints

The system serves stored media via FastAPI and Flask endpoints.

**FastAPI Implementation**
The API serves files from the path returned by `get_media_dir()` using `FileResponse` [g4f/api/__init__.py:25]().

**Backend API Integration**
The backend utilizes storage managers for general caching and `send_from_directory` for serving assets.

Sources: [g4f/api/__init__.py:19-26](), [g4f/gui/server/backend_api.py:17-18]()

---

# Page: Media Upload Flows

# Media Upload Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/Pollinations.py](g4f/Provider/Pollinations.py)
- [g4f/Provider/Qwen.py](g4f/Provider/Qwen.py)
- [g4f/Provider/local/Ollama.py](g4f/Provider/local/Ollama.py)
- [g4f/Provider/needs_auth/Azure.py](g4f/Provider/needs_auth/Azure.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/GeminiPro.py](g4f/Provider/needs_auth/GeminiPro.py)
- [g4f/Provider/needs_auth/Groq.py](g4f/Provider/needs_auth/Groq.py)
- [g4f/Provider/needs_auth/Nvidia.py](g4f/Provider/needs_auth/Nvidia.py)
- [g4f/Provider/needs_auth/OpenRouter.py](g4f/Provider/needs_auth/OpenRouter.py)
- [g4f/Provider/needs_auth/OpenaiAccount.py](g4f/Provider/needs_auth/OpenaiAccount.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)

</details>



## Purpose and Scope

This document describes the provider-specific protocols for uploading media files (images, audio, video, documents) to AI service providers within the `g4f` framework. Each provider implements its own upload flow, typically involving presigned URLs, cloud storage services (Alibaba OSS, AWS S3, Google Cloud Storage), and multi-step upload confirmation processes.

For information about media type detection and format validation, see [Media Type System](10.1). For details on how uploaded media is stored locally and served, see [Media Storage](10.5). For image processing and conversion, see [Image Processing Pipeline](10.3).

Sources: [g4f/Provider/Qwen.py:58-117](), [g4f/Provider/Qwen.py:326-360]()

---

## Common Upload Pattern

Most providers follow a multi-phase upload pattern involving a request for a presigned URL or temporary credentials, a direct binary upload to a storage bucket, and a final registration step.

### System Flow Diagram

The following diagram bridges the high-level upload logic to specific code entities and storage backends.

```mermaid
sequenceDiagram
    participant Provider as "Qwen"
    participant API as "chat.qwen.ai/api/upload/get_sts"
    participant Storage as "Alibaba OSS Bucket"
    participant Cache as "ImagesCache"
    
    Provider->>Provider: "to_bytes(image)"
    Provider->>Cache: "ImagesCache.get(image_hash)"
    
    alt Cache Hit
        Cache-->>Provider: "Return cached file info"
    else Cache Miss
        Provider->>API: "Request temporary STS credentials" [g4f/Provider/Qwen.py:326]
        API-->>Provider: "Return sts_data" [g4f/Provider/Qwen.py:328]
        
        Provider->>Provider: "get_oss_headers(method, date_str, sts_data, content_type)" [g4f/Provider/Qwen.py:58]
        Provider->>Storage: "PUT binary data to OSS endpoint" [g4f/Provider/Qwen.py:349]
        Storage-->>Provider: "200 OK"
        
        Provider->>Cache: "Store ImagesCache[image_hash]"
    end
    
    Provider-->>Provider: "Return file_path/file_name for payload"
```

**Key Components:**
- **`ImagesCache`**: A global dictionary used by providers (such as `Qwen`) to cache uploaded file metadata, keyed by the hash of the file bytes to avoid redundant uploads. [g4f/Provider/Qwen.py:55]()
- **`to_bytes`**: Utility function to ensure input media is in a byte format suitable for hashing and uploading. [g4f/Provider/Qwen.py:26]()
- **Presigned/STS Headers**: Providers like `Qwen` calculate complex HMAC signatures for Alibaba OSS (Alibaba Cloud Object Storage Service) using temporary Security Token Service (STS) credentials. [g4f/Provider/Qwen.py:58-117]()

Sources: [g4f/Provider/Qwen.py:58-117](), [g4f/Provider/Qwen.py:326-360]()

---

## Alibaba OSS Upload Flow (Qwen)

The `Qwen` provider utilizes Alibaba Cloud OSS with a sophisticated signature process.

### Implementation Details

1.  **STS Retrieval**: The provider requests temporary credentials (access key, secret, security token) from the Qwen backend upload service. [g4f/Provider/Qwen.py:326]()
2.  **Signature Calculation**: The `get_oss_headers` function implements the `OSS4-HMAC-SHA256` signing algorithm. It constructs a canonical request including `x-oss-date`, `x-oss-security-token`, and computes HMAC-SHA256 derivation keys across region scopes. [g4f/Provider/Qwen.py:58-117]()
3.  **Direct Upload**: The binary data is sent via a `PUT` request directly to the OSS bucket URL with the generated authorization headers. [g4f/Provider/Qwen.py:349]()

### Payload Integration
Once uploaded, the file is referenced in the chat request payload via a structured file info mapping containing the `file_path` and `file_name`. [g4f/Provider/Qwen.py:356-360]()

Sources: [g4f/Provider/Qwen.py:58-117](), [g4f/Provider/Qwen.py:326-360]()

---

## Media Response Handling

Once media is generated or uploaded, it is returned to the client using specialized response classes.

| Response Class | Usage | Source |
| :--- | :--- | :--- |
| `ImageResponse` | Standard image URL/Alt text. | [g4f/Provider/Qwen.py:31]() |
| `AudioResponse` | Audio URL with optional transcript. | [g4f/Provider/Gemini.py:22]() |
| `VideoResponse` | Video URL with preview capability. | [g4f/Provider/Pollinations.py:26]() |

### Response Media Processing Flow

```mermaid
sequenceDiagram
    participant Generator as "AsyncGeneratorProvider"
    participant Session as "StreamSession"
    participant MediaUtil as "save_response_media"
    
    Generator->>Session: "Fetch response containing media/b64"
    Session-->>Generator: "Return raw JSON payload"
    Generator->>MediaUtil: "save_response_media(data, prompt, content_type)"
    MediaUtil->>MediaUtil: "ensure_media_dir()"
    MediaUtil->>MediaUtil: "get_filename(prompt, url)"
    MediaUtil-->>Generator: "Yield local media chunks/paths"
```

**Key Functions:**
- **`save_response_media`**: Saves binary data or base64 strings from an API response to a local file, determining the extension from the `content-type`. [g4f/Provider/Azure.py:10]()
- **`get_filename`**: Generates unique, secure filenames based on tags, alt text, and hashing of media sources.
- **`ensure_media_dir`**: Creates necessary local storage directories for generated assets.

Sources: [g4f/Provider/Azure.py:8-10](), [g4f/Provider/Qwen.py:58-117]()

---

# Page: Tools & Extensions

# Tools & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/audio/MarkItDown.py](g4f/Provider/audio/MarkItDown.py)
- [g4f/client/helper.py](g4f/client/helper.py)
- [g4f/integration/markitdown/__init__.py](g4f/integration/markitdown/__init__.py)
- [g4f/integration/markitdown/_youtube_converter.py](g4f/integration/markitdown/_youtube_converter.py)
- [g4f/mcp/pa_downloader.py](g4f/mcp/pa_downloader.py)
- [g4f/tools/optimize_request.py](g4f/tools/optimize_request.py)
- [g4f/tools/run_tools.py](g4f/tools/run_tools.py)
- [g4f/tools/token_optimizer.py](g4f/tools/token_optimizer.py)

</details>



This document covers the tool orchestration system, CLI, and MCP integration in `g4f` that enhance chat completions with additional capabilities. The tool system provides a middleware layer for web search, file context injection, reasoning extraction, usage tracking, and prompt optimization.

## Tool Orchestration Architecture

The tool orchestration system is implemented in `g4f/tools/run_tools.py`. It intercepts requests, processes tool calls, enriches messages with additional context, and tracks token usage. It handles both native provider tool support and emulated tool execution via prompt injection.

Title: "Tool Orchestration Data Flow"
```mermaid
graph TB
    subgraph "Request Entry Points"
        ChatCompletion["ChatCompletion.create_async()"]
        CLIClient["g4f.cli.client.run_client_args"]
        APIEndpoint["g4f.api.run_api"]
    end
    
    subgraph "Tool Orchestration Layer"
        AsyncIterRunTools["async_iter_run_tools()"]
        IterRunTools["iter_run_tools()"]
        ToolHandler["ToolHandler"]
        ThinkingProcessor["ThinkingProcessor"]
        TokenOptimizer["optimize_messages()"]
    end
    
    subgraph "Tool Types"
        SearchTool["SEARCH tool<br/>do_search()"]
        BucketTool["BUCKET tool<br/>read_bucket()"]
        ContinueTool["CONTINUE tool<br/>append message"]
    end
    
    subgraph "Support Systems"
        WebSearch["Web Search<br/>DuckDuckGo"]
        FileProcessor["File Processor<br/>g4f/tools/files.py"]
        UsageLogger["Usage Logger<br/>.usage/*.jsonl"]
    end
    
    subgraph "Provider Execution"
        ProviderCreate["provider.create_async_generator()"]
        StreamResponse["Stream Response Chunks"]
    end
    
    ChatCompletion --> AsyncIterRunTools
    CLIClient --> IterRunTools
    APIEndpoint --> AsyncIterRunTools
    
    AsyncIterRunTools --> TokenOptimizer
    AsyncIterRunTools --> ToolHandler
    IterRunTools --> ToolHandler
    
    ToolHandler --> SearchTool
    ToolHandler --> BucketTool
    ToolHandler --> ContinueTool
    
    SearchTool --> WebSearch
    BucketTool --> FileProcessor
    
    AsyncIterRunTools --> ProviderCreate
    ProviderCreate --> StreamResponse
    
    StreamResponse --> ThinkingProcessor
    StreamResponse --> UsageLogger
```
Sources: [g4f/tools/run_tools.py:1-415](), [g4f/tools/token_optimizer.py:170-190]()

### ToolHandler Class

The `ToolHandler` class [g4f/tools/run_tools.py:156-230]() processes tool calls embedded in request messages. It defines canonical names for tools in the `TOOL_NAMES` constant [g4f/tools/run_tools.py:132-134]().

| Tool Name | Handler Method | Purpose |
|-----------|----------------|---------|
| `search_tool` | `process_search_tool` | Injects web search results into the prompt via `do_search` [g4f/tools/run_tools.py:175-182](). |
| `bucket_tool` | `process_bucket_tool` | Replaces bucket IDs with file contents using `read_bucket` [g4f/tools/run_tools.py:45](). |

The system differentiates between providers that support native OpenAI-style tool calls (checked via `provider_supports_native_tools` [g4f/tools/run_tools.py:146-153]()) and those requiring emulation.

Sources: [g4f/tools/run_tools.py:117-230]()

For details, see [Tool Orchestration (run_tools)](#11.1).

---

## Web Search Integration

The web search tool integrates DuckDuckGo search results into the conversation context. It is primarily driven by the `do_search` function [g4f/tools/web_search.py:21-54]().

- **Logic**: It calls `CachedSearch.create_async_generator` to retrieve results and prepends them to the user prompt.
- **MCP Tool**: The `WebSearchTool` [g4f/mcp/tools.py:64-122]() wraps this capability for external AI assistants, utilizing `CachedSearch` internally [g4f/mcp/tools.py:99-115]().
- **Citations**: Sources are returned as a `Sources` response object [g4f/providers/response.py:27]() using specific notation [g4f/tools/run_tools.py:128-130]().

Sources: [g4f/tools/web_search.py:1-69](), [g4f/mcp/tools.py:64-122](), [g4f/tools/run_tools.py:113-115]()

For details, see [Web Search Integration](#11.2).

---

## Bucket Tool & File Context

The bucket system allows for file-based context injection. Files are stored in a "bucket" directory determined by `get_bucket_dir` [g4f/tools/run_tools.py:45]().

- **Extraction**: `read_bucket` [g4f/tools/run_tools.py:45]() reads content from the bucket directory.
- **Substitution**: The `ToolHandler` replaces `{"bucket_id": "..."}` patterns in messages with the actual file content [g4f/tools/run_tools.py:185-205]().
- **Instructions**: Specific formatting instructions (`BUCKET_INSTRUCTIONS`) are appended to the prompt when buckets are used [g4f/tools/run_tools.py:128-130]().

Sources: [g4f/tools/run_tools.py:33-205]()

For details, see [Bucket Tool & File Context](#11.3).

---

## Reasoning & Thinking Extraction

The `ThinkingProcessor` handles model outputs containing reasoning tags (e.g., `<think>` tags).

- **Timing**: It calculates thinking duration using `time.time()`.
- **Response**: Reasoning tokens are wrapped in the `Reasoning` class [g4f/providers/response.py:25]().
- **Optimization**: The `optimize_request.py` utility can condense system prompts and tool descriptions to save tokens [g4f/tools/optimize_request.py:33]().

Sources: [g4f/tools/run_tools.py:190-230](), [g4f/tools/optimize_request.py:33-114]()

For details, see [Reasoning & Thinking Extraction](#11.4).

---

## Usage Tracking & Token Optimization

The system tracks token usage and logs it to JSONL files for metrics collection, while leveraging optional plugins like `token-optimizer` to prune redundant context.

- **Calculation**: Tokens are estimated in `async_iter_run_tools`.
- **Response Types**: The `Usage` class [g4f/providers/response.py:28]() standardizes usage reporting across providers.
- **Optimization Logging**: `optimize_messages` returns `saved_tokens` and logs describing what was trimmed [g4f/tools/token_optimizer.py:170-188]().

Sources: [g4f/providers/response.py:28](), [g4f/tools/token_optimizer.py:170-188]()

For details, see [Usage Tracking & Token Optimization](#11.5).

---

## Command Line Interface

The CLI provides entry points for the API server, GUI, and direct chat.

- **Config**: CLI behavior is influenced by `AppConfig` settings such as `AppConfig.disable_custom_api_key` [g4f/Provider/template/OpenaiTemplate.py:95]().
- **Environment**: Configuration is loaded from environment variables via `AppConfig.load_from_env()`.

Sources: [g4f/config.py:13-73](), [g4f/Provider/template/OpenaiTemplate.py:95-112]()

For details, see [Command Line Interface](#11.6).

---

## MCP Server Integration

The Model Context Protocol (MCP) server allows AI assistants to use `gpt4free` capabilities as tools via JSON-RPC.

Title: "MCPServer Component Mapping"
```mermaid
classDiagram
    class MCPServer {
        +tools: dict
        +handle_request(MCPRequest)
        +run()
    }
    class MCPTool {
        <<abstract>>
        +execute(arguments)
    }
    class WebSearchTool {
        +execute()
    }
    class PythonExecuteTool {
        +execute()
    }
    class FileReadTool {
        +execute()
    }

    MCPServer *-- MCPTool
    MCPTool <|-- WebSearchTool
    MCPTool <|-- PythonExecuteTool
    MCPTool <|-- FileReadTool
    
    PythonExecuteTool ..> pa_provider : uses execute_safe_code
    FileReadTool ..> pa_provider : uses get_workspace_dir
```
Sources: [g4f/mcp/server.py:70-185](), [g4f/mcp/tools.py:1-212](), [g4f/mcp/pa_provider.py:74-230]()

- **Server**: `MCPServer` [g4f/mcp/server.py:70-103]() implements JSON-RPC 2.0 handlers for `initialize`, `tools/list`, and `tools/call` [g4f/mcp/server.py:126-176]().
- **Sandbox**: `execute_safe_code` [g4f/mcp/pa_provider.py:185-230]() provides a secure environment for Python execution with a whitelist of `SAFE_MODULES` [g4f/mcp/pa_provider.py:95-177]().
- **Tools**: Includes specialized utilities like `PythonExecuteTool` [g4f/mcp/tools.py:7]() and `ImageGenerationTool` [g4f/mcp/tools.py:123-158]().
- **Workspace**: Files are managed in `~/.g4f/workspace` [g4f/mcp/pa_provider.py:78-82]() via tools like `FileReadTool` and `FileListTool` [g4f/mcp/tools.py:8-11]().

Sources: [g4f/mcp/server.py:70-185](), [g4f/mcp/tools.py:1-212](), [g4f/mcp/pa_provider.py:74-230]()

For details, see [MCP Server Integration](#11.7).

---

# Page: Tool Orchestration (run_tools)

# Tool Orchestration (run_tools)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/AgentTools.py](g4f/Provider/AgentTools.py)
- [g4f/Provider/audio/MarkItDown.py](g4f/Provider/audio/MarkItDown.py)
- [g4f/client/helper.py](g4f/client/helper.py)
- [g4f/integration/markitdown/__init__.py](g4f/integration/markitdown/__init__.py)
- [g4f/integration/markitdown/_youtube_converter.py](g4f/integration/markitdown/_youtube_converter.py)
- [g4f/mcp/pa_downloader.py](g4f/mcp/pa_downloader.py)
- [g4f/providers/tool_support.py](g4f/providers/tool_support.py)
- [g4f/tools/optimize_request.py](g4f/tools/optimize_request.py)
- [g4f/tools/run_tools.py](g4f/tools/run_tools.py)
- [g4f/tools/token_optimizer.py](g4f/tools/token_optimizer.py)

</details>



The tool orchestration system coordinates the execution of tools (search, file processing, conversation continuation), thinking tag processing, and usage tracking during the request/response lifecycle. This layer sits between the core orchestration layer and provider invocation, augmenting messages with tool results before sending them to providers and post-processing responses for thinking content and usage metrics. It also handles **tool emulation** for providers that do not natively support tool calls and **loop detection** to prevent infinite tool-calling cycles.

## Architecture Overview

The tool orchestration system operates as a middleware layer that wraps provider invocations, executing tools before the provider call and processing responses afterward.

**Tool Orchestration Flow**

```mermaid
graph TB
    subgraph "Input Processing"
        WebSearchParam["web_search parameter"]
        ToolCalls["tool_calls list"]
        Messages["messages array"]
    end
    
    subgraph "Tool Execution Layer"
        PerformWebSearch["perform_web_search()"]
        ToolHandler["ToolHandler.process_tools()"]
        LoopDetect["detect_tool_loop()"]
        
        subgraph "Tool Types"
            SearchTool["process_search_tool()<br/>DuckDuckGo integration"]
            BucketTool["process_bucket_tool()<br/>File processing"]
        end
    end

    subgraph "Tool Emulation"
        ToolSupport["ToolSupportProvider"]
        JSONPrompt["Inject JSON formatting instructions"]
        ParseJSON["_parse_json_maybe()"]
    end
    
    subgraph "Provider Invocation"
        LoadAPIKey["AuthManager.load_api_key()"]
        ProviderCall["provider.create_async_generator()"]
        ConvCache["_conversation_cache"]
    end
    
    subgraph "Response Processing"
        ThinkingProc["ThinkingProcessor"]
        ThinkTags["process_thinking_chunk()<br/>&lt;think&gt; tags"]
        
        UsageTracking["Usage Tracking"]
        TokenCount["caculate_prompt_tokens()"]
        UsageLog[".usage/YYYY-MM-DD.jsonl"]
    end
    
    subgraph "Output Stream"
        Chunks["Response chunks:<br/>str, Reasoning, Sources,<br/>FinishReason, Usage"]
    end
    
    WebSearchParam --> PerformWebSearch
    ToolCalls --> ToolHandler
    Messages --> LoopDetect
    
    PerformWebSearch --> SearchTool
    ToolHandler --> SearchTool
    ToolHandler --> BucketTool
    
    SearchTool --> Messages
    BucketTool --> Messages

    Messages --> ToolSupport
    ToolSupport --> JSONPrompt
    JSONPrompt --> LoadAPIKey
    
    LoadAPIKey --> ProviderCall
    ProviderCall --> ConvCache
    ProviderCall --> ParseJSON
    ParseJSON --> ToolCalls
    
    ProviderCall --> ThinkingProc
    ThinkingProc --> ThinkTags
    
    ProviderCall --> UsageTracking
    UsageTracking --> TokenCount
    TokenCount --> UsageLog
    
    ThinkTags --> Chunks
    UsageTracking --> Chunks
```

Sources: [g4f/tools/run_tools.py:1-197](), [g4f/providers/tool_support.py:1-170]()

## Core Entry Points

The system provides parallel entry points for synchronous and asynchronous tool execution (`iter_run_tools()` and `async_iter_run_tools()`). Both functions share identical flow logic but differ in their I/O operations.

**Function Signatures**

```python
# Synchronous entry point
def iter_run_tools(
    provider: ProviderType,
    model: str,
    messages: Messages,
    tool_calls: Optional[List[dict]] = None,
    **kwargs
) -> Iterator

# Asynchronous entry point  
async def async_iter_run_tools(
    provider: ProviderType, 
    model: str, 
    messages: Messages, 
    tool_calls: Optional[List[dict]] = None, 
    **kwargs
) -> AsyncIterator
```

Both functions accept:
- `provider`: The provider class to invoke [g4f/tools/run_tools.py:35-40]()
- `model`: Model name string
- `messages`: Message history array [g4f/tools/run_tools.py:21-25]()
- `tool_calls`: Optional list of tool call objects
- `**kwargs`: Additional parameters including `web_search`, `api_key`, `user`

**Execution Flow**

```mermaid
sequenceDiagram
    participant Caller
    participant EntryPoint as iter_run_tools/<br/>async_iter_run_tools
    participant Loop as detect_tool_loop
    participant WebSearch as perform_web_search
    participant Tools as ToolHandler
    participant Cache as _conversation_cache
    participant Provider
    participant Processor as ThinkingProcessor
    
    Caller->>EntryPoint: (provider, model, messages, tool_calls, **kwargs)
    
    EntryPoint->>Loop: detect_tool_loop(messages)
    Note over Loop: Checks for repetitive<br/>identical tool calls
    
    alt web_search parameter present
        EntryPoint->>WebSearch: perform_web_search(messages, web_search)
    end
    
    alt tool_calls present
        EntryPoint->>Tools: process_tools(messages, tool_calls, provider)
    end

    EntryPoint->>Cache: _cache_get(key)
    Note over Cache: Retrieves JsonConversation<br/>to resume sessions
    
    EntryPoint->>Provider: create_async_generator(model, messages, **kwargs)
    
    loop For each response chunk
        Provider-->>EntryPoint: chunk (str, FinishReason, Sources, Usage, etc.)
        alt chunk is string
            EntryPoint->>Processor: process_thinking_chunk(chunk)
            EntryPoint->>Caller: yield results
        else other chunk types
            EntryPoint->>Caller: yield chunk
        end
    end
    
    EntryPoint->>Cache: _cache_put(key, conversation)
```

Sources: [g4f/tools/run_tools.py:1-127]()

## Tool Handler & Native Support

The `ToolHandler` class provides static methods for processing different tool types. It validates tool arguments, executes tool-specific logic, and returns updated messages.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `validate_arguments(data)` | Parse and validate tool arguments from JSON [g4f/tools/run_tools.py:161-174]() | Tool function dict | Validated arguments dict |
| `process_search_tool(messages, tool)` | Execute web search and augment messages [g4f/tools/run_tools.py:176-184]() | Messages + tool dict | (updated messages, sources) |
| `process_tools(messages, tool_calls, provider)` | Iterates through tool calls and executes matching handlers [g4f/tools/run_tools.py:186-197]() | Messages + tool_calls + provider | (updated messages, extra_kwargs) |

**Native Tool Detection**
The function `provider_supports_native_tools(provider)` checks if a provider natively handles OpenAI-style tools. It returns `True` if the provider class sets `supports_native_tools = True` [g4f/tools/run_tools.py:147-155](). Many providers inheriting from `OpenaiTemplate` leverage this native capability.

Sources: [g4f/tools/run_tools.py:138-197]()

## Tool Loop Detection

To prevent infinite loops where models repeatedly call the same tool with identical arguments, the system implements tool loop checking mechanisms.

**Detection Rules:**
1. **Per-Query Repeat Cap**: The same `(name, arguments)` combination is restricted to avoid runaway loops.
2. **Empty Result Threshold**: If a tool yields an empty result repeatedly, it is flagged as a loop.
3. **Global Cap**: A hard limit on total tool calls per request is enforced to prevent resource exhaustion.

Sources: [g4f/tools/run_tools.py:1-197]()

## Conversation Caching

The system maintains an in-memory `_conversation_cache` to store `JsonConversation` session states [g4f/tools/run_tools.py:61-64]().

- **Cache Key**: Generated by `_messages_cache_key()`, which hashes the model name and all messages except the very last user message and assistant response [g4f/tools/run_tools.py:66-101]().
- **Purpose**: Allows web-API providers that rely on server-side handles to resume multi-turn tool interactions across different requests [g4f/tools/run_tools.py:50-59]().
- **Eviction**: Uses a TTL (`_CACHE_TTL = 3600 * 12`) and a maximum size (`_CACHE_MAX_SIZE = 128`) [g4f/tools/run_tools.py:62-63]().

Sources: [g4f/tools/run_tools.py:50-126]()

## Tool Emulation (ToolSupportProvider)

For providers where `supports_native_tools` is `False`, the system uses prompt injection and response parsing to emulate tool capabilities.

- **Parsing**: `_parse_json_maybe(s)` uses regex and balanced brace matching to extract JSON tool calls from raw model text [g4f/providers/tool_support.py:35-64]().
- **Stringification**: Assistant tool calls are rendered into a human-readable text block via `_stringify_tool_calls(tool_calls)` for providers that only accept text [g4f/providers/tool_support.py:66-79]().
- **Balanced Extraction**: `_extract_balanced_json(s, start)` ensures that nested JSON structures are correctly extracted from the model's text stream [g4f/providers/tool_support.py:91-126]().
- **Stringified Parsing**: `_parse_stringified_tool_calls(text)` reverses the stringification process to recover structured data from human-readable logs [g4f/providers/tool_support.py:128-154]().

Sources: [g4f/providers/tool_support.py:21-154](), [g4f/tools/run_tools.py:147-155]()

## Request Optimization

The system includes request optimization components (`optimize_request.py` and `token_optimizer.py`) to condense system prompts and tool descriptions to save tokens.

- **System Prompt Condensation**: Verbose boilerplate (like Copilot preambles) is replaced with condensed versions using pattern matching [g4f/tools/optimize_request.py:37-113]().
- **Tool Filtering**: Unused or prohibited tools listed in `REMOVE_TOOLS` are stripped from requests [g4f/tools/optimize_request.py:117-149]().
- **Result Capping**: Individual tool results are capped to prevent context window exhaustion [g4f/tools/optimize_request.py:19-32]().
- **Token Compression**: Optional integration with `token_optimizer` compresses prompt messages before they reach providers [g4f/tools/token_optimizer.py:1-29]().

Sources: [g4f/tools/optimize_request.py:1-150](), [g4f/tools/token_optimizer.py:1-184]()

---

# Page: Web Search Integration

# Web Search Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/testing/test_google_keys.py](etc/testing/test_google_keys.py)
- [etc/unittest/test_google_search.py](etc/unittest/test_google_search.py)
- [etc/unittest/test_tool_support_enhanced.py](etc/unittest/test_tool_support_enhanced.py)
- [g4f-go/cache.go](g4f-go/cache.go)
- [g4f-go/cache_test.go](g4f-go/cache_test.go)
- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/glm/__init__.py](g4f/Provider/glm/__init__.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Puter.py](g4f/Provider/needs_auth/Puter.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/Provider/needs_auth/bing/create_images.py](g4f/Provider/needs_auth/bing/create_images.py)
- [g4f/Provider/search/CachedSearch.py](g4f/Provider/search/CachedSearch.py)
- [g4f/Provider/search/DDGS.py](g4f/Provider/search/DDGS.py)
- [g4f/Provider/search/GoogleAiMode.py](g4f/Provider/search/GoogleAiMode.py)
- [g4f/Provider/search/GoogleSearch.py](g4f/Provider/search/GoogleSearch.py)
- [g4f/client/factory.py](g4f/client/factory.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/fetch_and_scrape.py](g4f/tools/fetch_and_scrape.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/tool_support.py](g4f/tools/tool_support.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



## Purpose and Scope

This document describes the web search functionality in g4f, which enables providers to augment user prompts with real-time web search results. The system automatically queries a search engine, retrieves relevant results, and injects them into the prompt with proper source citations. This allows AI models to provide up-to-date information without being limited to their training data cutoff.

The integration utilizes packages like DuckDuckGo (`ddgs`) and browser automation via CDP (`GoogleSearch`, `GoogleAiMode`) to fetch results and supports advanced features like website scraping and source citation formatting. The search functionality is integrated into the tool orchestration layer, allowing it to be triggered either as a pre-processing step or as a dynamic tool call.

Sources: [g4f/tools/web_search.py:22-54](), [g4f/Provider/search/GoogleSearch.py:14-68](), [g4f/Provider/search/GoogleAiMode.py:14-104]()

## Architecture Overview

The web search system operates within the tool handling pipeline and search provider layer. When a search is requested, the system intercepts the request, performs a web search using providers like `CachedSearch`, `GoogleSearch`, or `GoogleAiMode`, augments the user's prompt with search results, and forwards the modified request to the model provider.

Title: Web Search Data Flow and Tool Integration
```mermaid
graph TB
    UserRequest["User Request<br/>web_search=True"]
    ToolCall["Tool Call: search_tool<br/>g4f/tools/run_tools.py:118"]
    
    subgraph "Orchestration Layer"
        ToolHandler["ToolHandler.process_search_tool()<br/>g4f/tools/run_tools.py:154"]
        DoSearch["do_search()<br/>g4f/tools/web_search.py:22"]
    end

    subgraph "Search Backend"
        CachedSearch["CachedSearch<br/>g4f/Provider/search/CachedSearch.py"]
        GoogleSearch["GoogleSearch<br/>g4f/Provider/search/GoogleSearch.py"]
        GoogleAiMode["GoogleAiMode<br/>g4f/Provider/search/GoogleAiMode.py"]
    end

    AugmentPrompt["Augment Prompt<br/>with search results"]
    SourcesList["Sources Object<br/>g4f/providers/response.py"]
    Provider["AI Provider<br/>processes augmented prompt"]
    
    UserRequest --> DoSearch
    ToolCall --> ToolHandler
    ToolHandler --> DoSearch
    DoSearch --> CachedSearch
    DoSearch --> GoogleSearch
    DoSearch --> GoogleAiMode
    AugmentPrompt --> SourcesList
    AugmentPrompt --> Provider
```

Sources: [g4f/tools/run_tools.py:117-120](), [g4f/tools/run_tools.py:154-162](), [g4f/tools/web_search.py:22-54](), [g4f/Provider/search/GoogleSearch.py:14-57](), [g4f/Provider/search/GoogleAiMode.py:14-35]()

## Core Components

### do_search Function

The `do_search` function is the primary entry point for web search functionality. It orchestrates the search process and prompt augmentation.

**Location:** [g4f/tools/web_search.py:22-54]()

**Signature:**
```python
async def do_search(
    prompt: str,
    query: Optional[str] = None,
    instructions: str = DEFAULT_INSTRUCTIONS,
    **kwargs,
) -> tuple[str, Optional[Sources]]
```

**Parameters:**
- `prompt`: The user's original prompt [g4f/tools/web_search.py:23]().
- `query`: Optional custom search query (defaults to the first line of the prompt) [g4f/tools/web_search.py:24]().
- `instructions`: Instructions for using search results [g4f/tools/web_search.py:25]().
- `**kwargs`: Additional parameters passed to search provider [g4f/tools/web_search.py:26]().

**Behavior:**
- Returns `None` if `prompt` is empty or not a string [g4f/tools/web_search.py:28-29]().
- Returns `None` if instructions are already present in the prompt to prevent recursion [g4f/tools/web_search.py:31-32]().
- Extracts `prompt.strip().splitlines()[0]` as the query if `query` is `None` [g4f/tools/web_search.py:37-38]().

Sources: [g4f/tools/web_search.py:22-54]()

### Sync Wrapper: get_search_message
For environments where `asyncio` cannot be directly awaited, the `get_search_message` function provides a synchronous wrapper [g4f/tools/web_search.py:57-71]().

- Runs `do_search` within `asyncio.run()` [g4f/tools/web_search.py:64]().
- Catches `DDGSException` and `MissingRequirementsError`, returning the original prompt unless `raise_search_exceptions` is enabled [g4f/tools/web_search.py:67-71]().

Sources: [g4f/tools/web_search.py:57-71]()

## Search Providers

### GoogleSearch & GoogleAiMode

The codebase implements browser-automated search providers utilizing Chrome DevTools Protocol (`CDPSession`) [g4f/Provider/search/GoogleSearch.py:9](), [g4f/Provider/search/GoogleAiMode.py:7]().

- **GoogleSearch**: Navigates to `google.com/search`, handles page interactions, evaluates JavaScript via `_read_search_results` to parse search result boxes (`[data-snhf="0"]`), and returns `SearchResults` [g4f/Provider/search/GoogleSearch.py:37-72]().
- **GoogleAiMode**: Extends `GoogleSearch`, appending `ai-mode=true` to queries and extracting AI-generated summary nodes and answers directly from the SERP [g4f/Provider/search/GoogleAiMode.py:14-100]().

Sources: [g4f/Provider/search/GoogleSearch.py:14-122](), [g4f/Provider/search/GoogleAiMode.py:14-104]()

## Prompt Augmentation and Citations

Search results are injected into the prompt with specific formatting instructions to ensure the LLM cites its sources correctly.

Title: Prompt Construction Logic
```mermaid
graph LR
    SearchResults["Search Results<br/>Formatted text"]
    Instructions["DEFAULT_INSTRUCTIONS<br/>Citation format guide"]
    OriginalPrompt["User's Original<br/>Prompt"]
    Combine["Concatenate"]
    AugmentedPrompt["Augmented Prompt"]
    
    SearchResults --> Combine
    Instructions --> Combine
    OriginalPrompt --> Combine
    Combine --> AugmentedPrompt
```

**Default Instructions:** [g4f/tools/web_search.py:16-19]()
```python
DEFAULT_INSTRUCTIONS = """
Using the provided web search results, to write a comprehensive reply to the user request.
Make sure to add the sources of cites using [[Number]](Url) notation after the reference. Example: [[0]](http://google.com)
"""
```

The `Sources` response object [g4f/providers/response.py]() transmits URL metadata back to the client so that the UI can render clickable references.

Sources: [g4f/tools/web_search.py:16-19](), [g4f/tools/web_search.py:44-54](), [g4f/providers/response.py]()

## Media & Video Search Integration

The search framework also supports domain-specific media searches, such as video retrieval via `flim.ai` [g4f/Provider/needs_auth/Video.py:15-37]().

- **Video Provider**: Uses `RequestConfig.translate_prompt` to translate prompts via `g4f.space` and queries `FLIM_SEARCH_URL` to return a `VideoResponse` containing relevant video snippet URLs [g4f/Provider/needs_auth/Video.py:30-123]().

Sources: [g4f/Provider/needs_auth/Video.py:15-164]()

## Component Relationships

Title: Web Search System Code Entities
```mermaid
graph TB
    subgraph "Public API g4f/tools/web_search.py"
        GetMsg["get_search_message()"]
        DoSearch["do_search()"]
    end
    
    subgraph "Core Logic"
        ToolHandler["ToolHandler<br/>g4f/tools/run_tools.py"]
        Sources["Sources<br/>g4f/providers/response.py"]
        GoogleSearch["GoogleSearch<br/>g4f/Provider/search/GoogleSearch.py"]
        GoogleAiMode["GoogleAiMode<br/>g4f/Provider/search/GoogleAiMode.py"]
        CachedSearch["CachedSearch<br/>g4f/Provider/search/CachedSearch.py"]
    end
    
    subgraph "External Integration"
        DDGS["ddgs.DDGS<br/>DuckDuckGo Library"]
        CDPSession["CDPSession<br/>g4f/requests/cdp.py"]
    end
    
    GetMsg --> DoSearch
    ToolHandler --> DoSearch
    DoSearch --> CachedSearch
    CachedSearch --> DDGS
    DoSearch --> GoogleSearch
    DoSearch --> GoogleAiMode
    GoogleSearch --> CDPSession
    GoogleAiMode --> CDPSession
    DoSearch --> Sources
```

Sources: [g4f/tools/web_search.py:1-71](), [g4f/tools/run_tools.py:135-162](), [g4f/Provider/search/GoogleSearch.py:14-57](), [g4f/Provider/search/GoogleAiMode.py:14-55]()

---

# Page: Bucket Tool & File Context

# Bucket Tool & File Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/audio/MarkItDown.py](g4f/Provider/audio/MarkItDown.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/client/helper.py](g4f/client/helper.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/integration/markitdown/__init__.py](g4f/integration/markitdown/__init__.py)
- [g4f/integration/markitdown/_youtube_converter.py](g4f/integration/markitdown/_youtube_converter.py)
- [g4f/mcp/pa_downloader.py](g4f/mcp/pa_downloader.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/optimize_request.py](g4f/tools/optimize_request.py)
- [g4f/tools/run_tools.py](g4f/tools/run_tools.py)
- [g4f/tools/token_optimizer.py](g4f/tools/token_optimizer.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



This page documents the bucket system for file uploads, document processing, and context injection into chat messages. The bucket system allows users to upload files (PDFs, documents, spreadsheets, etc.) that are then processed and injected as context into AI conversations.

For information about tool orchestration and execution, see [Tool Orchestration (run_tools)](./11.1). For web search integration, see [Web Search Integration](./11.2).

---

## Purpose and Architecture

The bucket system provides temporary file storage with automatic text extraction and context injection. Files uploaded to a bucket are processed into markdown/text format, cached for performance, and can be referenced in chat messages via a special JSON notation that gets replaced with the actual file content.

**Key capabilities:**
- Multi-format document processing (PDF, DOCX, XLSX, HTML, etc.) [g4f/tools/files.py:118-158]().
- Integration with `MarkItDown` for advanced document conversion [g4f/tools/files.py:81-85]().
- Content caching to avoid reprocessing [g4f/tools/files.py:114-116]().
- Streaming file content to reduce memory usage [g4f/tools/files.py:190-221]().
- Media file handling (images, videos) with separate storage and thumbnail generation [g4f/image/copy_images.py:166-168]().

Sources: [g4f/tools/files.py:81-85](), [g4f/tools/files.py:118-158](), [g4f/image/copy_images.py:166-168]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Upload & Storage"
        UploadEndpoint["Backend_Api.upload_files"]
        BucketDir["get_bucket_dir()"]
        MediaDir["media/ (Images, videos, audio)"]
        FilesDir["Document files (PDF, DOCX, etc.)"]
        FilesTxt["files.txt (List of uploaded files)"]
    end
    
    subgraph "Processing Pipeline"
        FileType["FileType check supports_filename()"]
        MarkItDown["MarkItDown universal converter"]
        PyPDF2["PyPDF2 / pdfplumber PDF extraction"]
        PythonDocx["python-docx DOCX extraction"]
        Pandas["pandas / openpyxl XLSX extraction"]
        BeautifulSoup["BeautifulSoup4 HTML scraping"]
        PlainText["Plain text direct read"]
        ZipExtract["ZipFile recursive extraction"]
    end
    
    subgraph "Caching Layer"
        PlainCache["plain.cache full processed text"]
        SpacyCache["spacy_0001.cache refined chunks"]
    end
    
    subgraph "Context Injection"
        render_part["render_part()"]
        MessageParsing["Parse messages for bucket_id"]
        ContentReplacement["Replace with read_bucket()"]
        Instructions["Add BUCKET_INSTRUCTIONS citation guidance"]
    end
    
    UploadEndpoint --> BucketDir
    UploadEndpoint --> FileType
    BucketDir --> MediaDir
    BucketDir --> FilesDir
    BucketDir --> FilesTxt
    
    FileType -->|".pdf"| PyPDF2
    FileType -->|".docx"| PythonDocx
    FileType -->|".xlsx"| Pandas
    FileType -->|".html"| BeautifulSoup
    FileType -->|".txt"| PlainText
    FileType -->|".zip"| ZipExtract
    FileType -->|"Any"| MarkItDown
    
    PyPDF2 --> PlainCache
    PythonDocx --> PlainCache
    Pandas --> PlainCache
    BeautifulSoup --> PlainCache
    PlainText --> PlainCache
    
    render_part --> MessageParsing
    MessageParsing --> ContentReplacement
    ContentReplacement --> PlainCache
    ContentReplacement --> SpacyCache
    ContentReplacement --> Instructions
```

**Diagram: Bucket System Data Flow**

The system processes uploads through format-specific extractors, caches the results, and injects content into messages when referenced.

Sources: [g4f/tools/files.py:118-221](), [g4f/tools/media.py:42-62]()

---

## Bucket Directory Structure

Each bucket is stored in a unique directory under `./har_and_cookies/buckets/` (resolved via `get_bucket_dir`) [g4f/tools/files.py:88-88]():

```
./har_and_cookies/buckets/<bucket_id>/
├── files.txt                    # List of uploaded filenames
├── downloads.json               # URLs to download (optional)
├── plain.cache                  # Full processed text cache
├── spacy_0001.cache            # Refined chunks (if spacy used)
├── document.pdf                # Original uploaded files
├── spreadsheet.xlsx
├── media/
│   ├── image1.jpg              # Uploaded images
│   └── image2.png
└── thumbnail/
    ├── image1.jpg              # Generated thumbnails
    └── image2.png
```

**Key files:**
- `files.txt`: Newline-separated list of files to process [g4f/tools/files.py:182-187]().
- `downloads.json`: Metadata for external content to fetch [g4f/tools/files.py:114-116]().
- `plain.cache`: Combined text from all processed files [g4f/tools/files.py:114-116]().

Sources: [g4f/tools/files.py:88-88](), [g4f/tools/files.py:182-187]()

---

## File Upload Flow

```mermaid
sequenceDiagram
    participant Client
    participant Backend_Api as "Backend_Api"
    participant BucketDir as "get_bucket_dir()"
    participant FileProcessor as "stream_read_files()"
    participant MediaProcessor as "copy_media()"
    participant FileWriter as "File System"
    
    Client->>Backend_Api: "POST /backend-api/v2/files"
    Backend_Api->>BucketDir: "Create bucket directory"
    
    loop "For each file"
        Backend_Api->>Backend_Api: "Check supports_filename()"
        
        alt "Is document (PDF, DOCX, etc.)"
            Backend_Api->>FileProcessor: "Extract text"
            FileProcessor-->>Backend_Api: "Extracted text"
            Backend_Api->>FileWriter: "Add to files.txt"
        end
        
        alt "Is media (image/video)"
            Backend_Api->>MediaProcessor: "copy_media()"
            MediaProcessor-->>Backend_Api: "Local URL"
            Backend_Api->>FileWriter: "Save to media/"
        end
    end
    
    Backend_Api-->>Client: "JsonResponse bucket info"
```

**Diagram: File Upload Sequence**

Sources: [g4f/tools/files.py:118-158](), [g4f/image/copy_images.py:146-163]()

---

## Document Processing

### Supported File Formats

| Format | Extensions | Libraries | Description |
|--------|-----------|-----------|-------------|
| **PDF** | `.pdf` | PyPDF2, pdfplumber, pdfminer | Text extraction with fallback chain [g4f/tools/files.py:120-129]() |
| **Word** | `.docx` | python-docx, docx2txt | Paragraph extraction [g4f/tools/files.py:130-137]() |
| **OpenDocument** | `.odt` | odfpy | ODF text document support [g4f/tools/files.py:138-139]() |
| **EPUB** | `.epub` | ebooklib | E-book document extraction [g4f/tools/files.py:140-141]() |
| **Excel** | `.xlsx` | pandas, openpyxl | Row-wise text concatenation [g4f/tools/files.py:142-143]() |
| **HTML** | `.html` | BeautifulSoup4 | Scraped text content [g4f/tools/files.py:144-149]() |
| **Zip** | `.zip` | zipfile | Recursive extraction and processing [g4f/tools/files.py:150-151]() |
| **Plain Text** | `.txt`, `.py`, etc. | Built-in | Direct text read (see `PLAIN_FILE_EXTENSIONS`) [g4f/tools/files.py:96-113]() |

Sources: [g4f/tools/files.py:96-158]()

### Processing Pipeline

The `stream_read_files()` function processes each file type [g4f/tools/files.py:190-221]():

**PDF Processing** (with fallback chain):
1. Try `PyPDF2.PdfReader` [g4f/tools/files.py:222-227]().
2. Fallback to `pdfplumber.open` [g4f/tools/files.py:230-234]().

**DOCX Processing**:
Uses `Document` (from `docx`) or `docx2txt` to iterate through content.

**Zip Processing**:
Extracts archive contents recursively into the bucket directory [g4f/tools/files.py:200-209]().

Each file is wrapped with metadata markers [g4f/tools/files.py:221-221]():
```
<!-- File: document.pdf -->
[extracted text content]
```

Sources: [g4f/tools/files.py:190-221]()

---

## Context Injection via Bucket Tool

The bucket tool is invoked during message processing to inject file content. 

### Injection Mechanism

**Step 1: Detect Bucket References** [g4f/tools/media.py:42-62]()

Messages are scanned for specific parts. The `render_part` function in `g4f/tools/media.py` handles the replacement of bucket identifiers with actual content retrieved from the bucket directory using `read_bucket`.

**Step 2: Replace with Content** [g4f/tools/media.py:51-51]()

The `read_bucket()` function retrieves cached text from the bucket directory [g4f/tools/files.py:88-88]().

**Step 3: Add Citation Instructions**

When tools are executed via `iter_run_tools`, search and bucket instructions are appended to guide the model on how to cite sources [g4f/tools/run_tools.py:129-131]().

Sources: [g4f/tools/media.py:42-62](), [g4f/tools/run_tools.py:129-131]()

---

## Caching Strategy

Caching mechanisms in the tool and file subsystem operate via flat cache files (`plain.cache` and `spacy_0001.cache`) stored alongside the bucket files:

1. **Check for existing cache**: If cache files exist, processing streams directly from them [g4f/tools/files.py:190-198]().
2. **First-time processing**: While yielding chunks from the source iterator, content is written out and tracked [g4f/tools/files.py:189-221]().

Sources: [g4f/tools/files.py:114-116](), [g4f/tools/files.py:190-221]()

---

## Media File Handling

Media files (images, videos, audio) are managed via the `g4f/image` module and `copy_images.py` [g4f/image/copy_images.py:22-25]().

### Storage and Retrieval

1. **Directories**: Media is stored in directories resolved by `get_media_dir()` [g4f/image/copy_images.py:27-31]().
2. **Secure Filenames**: Filenames are sanitized using `secure_filename` [g4f/files/__init__.py:88-88]().
3. **Saving**: The `save_response_media` function handles writing media bytes to disk and generating appropriate response objects (`ImageResponse`, `AudioResponse`, `VideoResponse`) [g4f/image/copy_images.py:68-130]().

Sources: [g4f/image/copy_images.py:22-31](), [g4f/image/copy_images.py:68-130]()

---

## Code Entity Reference

### Key Classes and Functions

| Entity | Location | Purpose |
|--------|----------|---------|
| `get_bucket_dir()` | [g4f/files/__init__.py:88-88]() | Resolve bucket directory path. |
| `supports_filename()` | [g4f/tools/files.py:119-158]() | Check if file format is supported for extraction. |
| `stream_read_files()` | [g4f/tools/files.py:190-221]() | Extract text from various file formats (PDF, DOCX, etc.). |
| `spacy_refine_chunks()` | [g4f/tools/files.py:161-180]() | Refine text chunks using spaCy NLP. |
| `render_part()` | [g4f/tools/media.py:42-62]() | Processes message parts, including bucket content injection. |
| `copy_media()` | [g4f/image/copy_images.py:146-163]() | Copy media files to the local storage directory. |
| `save_response_media()` | [g4f/image/copy_images.py:68-130]() | Save generated media from a provider response to disk. |
| `render_messages()` | [g4f/tools/media.py:95-135]() | Final rendering of messages including injected media and bucket content. |

Sources: [g4f/tools/files.py:119-221](), [g4f/image/copy_images.py:68-163](), [g4f/tools/media.py:42-135]()

---

# Page: Reasoning & Thinking Extraction

# Reasoning & Thinking Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/thinking.py](etc/unittest/thinking.py)
- [g4f/Provider/audio/MarkItDown.py](g4f/Provider/audio/MarkItDown.py)
- [g4f/client/helper.py](g4f/client/helper.py)
- [g4f/integration/markitdown/__init__.py](g4f/integration/markitdown/__init__.py)
- [g4f/integration/markitdown/_youtube_converter.py](g4f/integration/markitdown/_youtube_converter.py)
- [g4f/mcp/pa_downloader.py](g4f/mcp/pa_downloader.py)
- [g4f/tools/optimize_request.py](g4f/tools/optimize_request.py)
- [g4f/tools/run_tools.py](g4f/tools/run_tools.py)
- [g4f/tools/token_optimizer.py](g4f/tools/token_optimizer.py)

</details>



## Purpose and Scope

This document describes the system's reasoning and thinking extraction capabilities, primarily managed by the `ThinkingProcessor` class. This subsystem identifies chain-of-thought blocks delimited by `` tags in streaming text, converting them into structured `Reasoning` objects for downstream consumption by user interfaces and API clients.

Sources: [etc/unittest/thinking.py:4-4]()

## The Reasoning Class

The `Reasoning` class represents model thought processes during generation. It encapsulates textual reasoning chunks along with operational metadata such as status indicators and boundary markers.

### Data Structure & Representation

The class handles distinct states depending on whether it represents a boundary tag (``), an internal reasoning token, or status updates.

- `token`: Contains the raw reasoning text chunk.
- `status`: A human-readable status string (e.g., `"🤔 Is thinking..."`).
- `is_thinking`: Boundary indicator holding the matched tag (`""`).
- `label`: Optional category label.

Sources: [etc/unittest/thinking.py:8-19]()

## ThinkingProcessor Logic

The `ThinkingProcessor` utility class inspects streaming text chunks, detects thinking boundaries, tracks elapsed duration during reasoning phases, and splits text streams into discrete text segments or `Reasoning` instances.

### Natural Language to Code Entity Mapping: Start Processing

This diagram illustrates how raw stream text containing opening thinking markers maps to internal processing functions and classes.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Raw["RawTextChunk_Hello_think_World"]
        StartTag[""]
    end

    subgraph "CodeEntitySpace"
        Proc["ThinkingProcessor.process_thinking_chunk"]
        State["thinking_start_time"]
        ResClass["Reasoning"]
    end

    EndRaw -->|"PassedTo"| Proc
    EndTag -->|"Triggers"| ResClass
    ResClass -->|"Yields"| Output["Reasoning_is_thinking_end"]
    Proc -->|"ResetsTimer"| State
```

Sources: [etc/unittest/thinking.py:41-56]()

## Test Scenarios & Verification

The reasoning extraction logic is validated against several test cases in the test suite, covering standard text, isolated thinking triggers, combined tags, and ongoing states.

| Test Case | Input Chunk | Expected Output Structure |
| :--- | :--- | :--- |
| `test_non_thinking_chunk` | `"This is a regular text."` | `["This is a regular text."]` |
| `test_thinking_start` | `"Hello  content after"` | `[Reasoning("token"), Reasoning(status="", is_thinking="</think>"), " content after"]` |
| `test_ongoing_thinking` | `"Still thinking..."` | `[Reasoning("Still thinking...")]` |

Sources: [etc/unittest/thinking.py:20-98]()

---

# Page: Usage Tracking & Token Optimization

# Usage Tracking & Token Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/audio/MarkItDown.py](g4f/Provider/audio/MarkItDown.py)
- [g4f/client/helper.py](g4f/client/helper.py)
- [g4f/integration/markitdown/__init__.py](g4f/integration/markitdown/__init__.py)
- [g4f/integration/markitdown/_youtube_converter.py](g4f/integration/markitdown/_youtube_converter.py)
- [g4f/mcp/pa_downloader.py](g4f/mcp/pa_downloader.py)
- [g4f/tools/optimize_request.py](g4f/tools/optimize_request.py)
- [g4f/tools/run_tools.py](g4f/tools/run_tools.py)
- [g4f/tools/token_optimizer.py](g4f/tools/token_optimizer.py)

</details>



This page documents the usage tracking, token counting, metrics collection, and request/token optimization subsystems in `g4f`. These components monitor token consumption, record request metadata to JSONL logs, and actively compress system prompts and tool descriptions to reduce token costs before requests reach providers.

For details on tool execution and request orchestration, see [Tool Orchestration (run_tools)](#11.1). For response types that convey usage metrics, see [Response Type Hierarchy](#10.2).

## Overview

The usage tracking and optimization pipeline intercepts outgoing requests and streaming responses to perform two primary functions:
1. **Optimization:** Condensing verbose system instructions, stripping unused tools, and applying prompt compression via optional plugins (`token_optimizer`) or built-in regex rules (`optimize_request`).
2. **Tracking & Logging:** Estimating or capturing prompt and completion token counts, tracking provider health via live counters, and appending structured JSON records to daily JSONL log files.

The pipeline operates across parallel code paths for asynchronous and synchronous contexts in `g4f/tools/run_tools.py`.

```mermaid
graph TB
    subgraph "Code Entity Space"
    Req["Incoming Messages & Tools"]
    OptReq["optimize_request() g4f/tools/optimize_request.py"]
    OptMsg["optimize_messages() g4f/tools/token_optimizer.py"]
    RunTools["async_iter_run_tools() / iter_run_tools() g4f/tools/run_tools.py"]
    CalcPrompt["calculate_prompt_tokens() g4f/tools/run_tools.py"]
    Stream["Provider Stream Iteration"]
    SaveLog["JSONL File Append g4f/cookies.py"]
    end

    Req --> OptReq
    OptReq --> OptMsg
    OptMsg --> RunTools
    RunTools --> CalcPrompt
    RunTools --> Stream
    Stream --> SaveLog

    Sources: "g4f/tools/run_tools.py:1-418, g4f/tools/optimize_request.py:1-150, g4f/tools/token_optimizer.py:1-184"
```

**Sources:** [g4f/tools/run_tools.py:1-418](), [g4f/tools/optimize_request.py:1-150](), [g4f/tools/token_optimizer.py:1-184]()

## Request & Token Optimizers

Before requests are dispatched to a provider, `g4f` applies structural and textual optimizations to minimize token overhead.

### Request Optimization (`optimize_request`)
The request optimizer [g4f/tools/optimize_request.py:1-7]() condenses verbose system prompts (such as default Copilot preambles into concise rules), filters out unused or internal tools (e.g., `create_directory`, `run_playwright_code`), and caps oversized tool results (`_TOOL_RESULT_CAP = 4000` bytes) to prevent stale context bloat [g4f/tools/optimize_request.py:28-32]().

### Token Optimizer Plugin (`token_optimizer`)
The token optimization module [g4f/tools/token_optimizer.py:1-29]() integrates the external `token-optimizer` library when available. 
- **Detection & Fallback:** `is_available()` checks if the package is installed [g4f/tools/token_optimizer.py:91-94](); if absent, it falls back to a vendored lightweight compressor (`_compress_content`) that normalizes repeated blank lines and truncates excessively long lines [g4f/tools/token_optimizer.py:111-157]().
- **Cache-Safe Compression:** Trimming operations are localized within individual message strings, preserving context prefixes to maintain provider prompt caching efficiency [g4f/tools/token_optimizer.py:11-18]().

**Sources:** [g4f/tools/optimize_request.py:1-150](), [g4f/tools/token_optimizer.py:1-184]()

## Token Counting Mechanism

The system employs byte-based estimation algorithms for token counting when providers do not return exact usage data.

### Token Counting Data Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
    Start["async_iter_run_tools() / iter_run_tools()"]
    CalcPrompt["calculate_prompt_tokens(messages)<br/>g4f/tools/run_tools.py"]
    StreamLoop["Stream Chunk Iteration"]
    CountStr["completion_tokens += round(len(chunk.encode('utf-8')) / 4)"]
    StoreUsage["Usage Object Extraction"]
    BuildRecord["Usage Dict Construction"]
    WriteLog["JSONL File Persistence"]
    end

    Start --> CalcPrompt
    CalcPrompt --> StreamLoop
    StreamLoop --> CountStr
    StreamLoop --> StoreUsage
    CountStr --> StreamLoop
    StoreUsage --> StreamLoop
    StreamLoop --> BuildRecord
    BuildRecord --> WriteLog

    Sources: "g4f/tools/run_tools.py:238-282, g4f/tools/run_tools.py:348-395"
```

### Prompt Token Calculation
The `calculate_prompt_tokens` function [g4f/tools/run_tools.py:396-410]() processes the `Messages` [g4f/typing.py:21-21]() array:
1. Initializes the counter with `1` token for the BOS marker.
2. Iterates over messages, adding `math.floor(len(content.encode("utf-8")) / 4)` for string contents [g4f/tools/run_tools.py:402]() or parsing multimodal segments [g4f/tools/run_tools.py:404-407]().
3. Adds `4` tokens per message for role formatting and delimiters [g4f/tools/run_tools.py:408]().

### Completion Token Accumulation
During streaming, every yielded string chunk updates completion tokens via byte length estimation (~4 bytes per token):
```python
completion_tokens += round(len(chunk.encode("utf-8")) / 4)
```
If the provider yields an explicit `Usage` [g4f/providers/response.py:28-28]() object, it overrides the estimated metrics.

**Sources:** [g4f/tools/run_tools.py:238-418](), [g4f/providers/response.py:28-28]()

## Usage Data Structure & Storage Architecture

Tracked usage records are serialized into daily JSONL (JSON Lines) files located in the `.usage/` directory under the cookies directory [g4f/cookies.py:96-96]().

### Usage Record Schema
Each logged request produces a JSON object containing:
- `user`: String identifier extracted from request kwargs [g4f/tools/run_tools.py:240]().
- `model`: Effective model name (`usage_model`) [g4f/tools/run_tools.py:241]().
- `provider`: Provider class name (`usage_provider`) [g4f/tools/run_tools.py:242]().
- `prompt_tokens`: Estimated or reported input token count [g4f/tools/run_tools.py:243]().
- `completion_tokens`: Estimated or reported output token count [g4f/tools/run_tools.py:244]().
- `total_tokens`: Sum of prompt and completion tokens [g4f/tools/run_tools.py:245]().

### Storage Architecture

```mermaid
graph TB
    subgraph "Code Entity Space"
    GetDir["get_cookies_dir() g4f/cookies.py"]
    UsageDir["'.usage/' Subdirectory"]
    DailyFile["<date>.jsonl File"]
    AsyncWrite["async_open / asyncio.create_task<br/>g4f/tools/run_tools.py"]
    SyncWrite["Standard Open Append Mode<br/>g4f/tools/run_tools.py"]
    end

    GetDir --> UsageDir
    UsageDir --> DailyFile
    AsyncWrite --> DailyFile
    SyncWrite --> DailyFile

    Sources: "g4f/cookies.py:96-96, g4f/tools/run_tools.py:263-272, g4f/tools/run_tools.py:381-386"
```

- **Asynchronous Logging:** Uses `aiofile` via `async_open` dispatched in a background task (`asyncio.create_task`) to prevent event loop blocking [g4f/tools/run_tools.py:14-19, 269]().
- **Synchronous Logging:** Falls back to standard append-mode file writing (`"a"`) [g4f/tools/run_tools.py:382-386]().

**Sources:** [g4f/cookies.py:96-96](), [g4f/tools/run_tools.py:14-19](), [g4f/tools/run_tools.py:263-272](), [g4f/tools/run_tools.py:381-386]()

## API Request Logging

Distinct from token usage logs, the FastAPI application maintains an in-memory audit log of HTTP requests for debugging and monitoring [g4f/api/__init__.py:141-175]().

- **Request Log Store:** Implemented as a bounded `deque` (`_request_log`) with a maximum capacity of 250 entries [g4f/api/__init__.py:141, 151]().
- **Sanitization:** Sensitive headers such as `authorization`, `g4f-api-key`, `cookie`, `set-cookie`, and `x-api-key` are scrubbed using `_sanitize_headers` [g4f/api/__init__.py:143-159]().
- **Body Parsing & Truncation:** `_try_parse_body` truncates request bodies exceeding 1 MB, parses JSON payloads, and summarizes binary streams [g4f/api/__init__.py:161-175]().

**Sources:** [g4f/api/__init__.py:141-175]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [g4f/Provider/glm/captcha_solver.py](g4f/Provider/glm/captcha_solver.py)
- [g4f/Provider/needs_auth/Arena.py](g4f/Provider/needs_auth/Arena.py)
- [g4f/Provider/qwen/cookie_generator.py](g4f/Provider/qwen/cookie_generator.py)
- [g4f/Provider/qwen/fingerprint.py](g4f/Provider/qwen/fingerprint.py)
- [g4f/Provider/qwen/generate_ua.py](g4f/Provider/qwen/generate_ua.py)
- [g4f/__main__.py](g4f/__main__.py)
- [g4f/cli/__init__.py](g4f/cli/__init__.py)
- [g4f/cli/__main__.py](g4f/cli/__main__.py)
- [g4f/cli/client.py](g4f/cli/client.py)
- [g4f/config.py](g4f/config.py)
- [g4f/debug.py](g4f/debug.py)
- [g4f/providers/asyncio.py](g4f/providers/asyncio.py)
- [g4f/tray.py](g4f/tray.py)

</details>



The purpose and scope of this section is to detail the implementation of the `g4f` command-line interface (CLI) and its companion system tray application (`g4f.tray`). The CLI provides entry points for running the API server, starting the terminal-based interactive client with conversation persistence, managing configuration parameters, and launching system tray utilities.

---

## CLI Command Architecture

The CLI is structured around multiple subcommands managed via the `g4f.cli` package [g4f/cli/__init__.py:1-13](). Command routing begins at the primary entry points (`g4f` command, `python -m g4f`, or `python -m g4f.cli`), which parse incoming command-line arguments and dispatch control to respective execution routines.

### Entry Point Routing and Code Entities

```mermaid
graph TD
    subgraph "User Interaction Space"
        CLI_CMD["User CLI Execution<br/>g4f api / client / mcp"]
        MOD_EXEC["Module Execution<br/>python -m g4f"]
    end

    subgraph "Code Entity Space"
        MAIN_MOD["g4f.cli:main<br/>g4f/cli/__init__.py"]
        API_PARSER["get_api_parser()<br/>g4f/cli/__init__.py:26"]
        RUN_API["run_api_args(args)<br/>g4f/cli/__init__.py:205"]
        CLIENT_MGR["ConversationManager<br/>g4f/cli/client.py:30"]
        TRAY_APP["run_tray()<br/>g4f/tray.py:95"]
    end

    CLI_CMD --> MAIN_MOD
    MOD_EXEC --> MAIN_MOD
    MAIN_MOD --> API_PARSER
    API_PARSER --> RUN_API
    MAIN_MOD --> CLIENT_MGR
    MAIN_MOD --> TRAY_APP
```

Sources: `[g4f/cli/__init__.py:1-13]`, `[g4f/__main__.py:1-4]`, `[g4f/cli/__main__.py:1-7]`, `[g4f/tray.py:95-114]`

---

## API Server Command

The `api` subcommand launches the FastAPI-based Inference API and its web GUI components.

### Configuration Parameters

The argument parser for the API server is constructed by `get_api_parser()`, exposing options for networking, authentication, and behavior [g4f/cli/__init__.py:26-199]():

| Argument | Code Reference | Description |
| :--- | :--- | :--- |
| `--bind` | `[g4f/cli/__init__.py:35-39]()` | The bind address (default: `0.0.0.0:1337`). |
| `--port`, `-p` | `[g4f/cli/__init__.py:40-45]()` | Port for the API server. |
| `--g4f-api-key` | `[g4f/cli/__init__.py:106-107]()` | Authentication key for the API server. |
| `--ignored-providers` | `[g4f/cli/__init__.py:110-114]()` | Providers to ignore during request processing. |
| `--cookie-browsers` | `[g4f/cli/__init__.py:117-121]()` | Browsers to fetch cookies from automatically. |
| `--model` | `[g4f/cli/__init__.py:61-65]()` | Default model for chat completion. |

### Execution Flow

When executed, `run_api_args(args)` applies the parsed arguments to the `AppConfig` singleton class before spinning up the ASGI server [g4f/cli/__init__.py:205-230](), [g4f/config.py:79-100](). Environment overrides can also be loaded via `AppConfig.load_from_env()` [g4f/config.py:102-116]().

Sources: `[g4f/cli/__init__.py:26-199]`, `[g4f/cli/__init__.py:205-230]`, `[g4f/config.py:79-116]`

---

## Interactive Client Command

The `client` subcommand initializes an interactive terminal session equipped with multi-turn conversation memory and media downloads.

### Conversation Management

The `ConversationManager` class handles saving and loading conversation histories to and from disk using `CONFIG_DIR / "conversation.json"` [g4f/cli/client.py:27-48]():
- **`_load()`**: Reads existing session items, model state, provider configurations, and deserializes `JsonConversation` objects [g4f/cli/client.py:49-69]().
- **`save()`**: Serializes current session parameters, provider state dictionaries, and message history back to disk [g4f/cli/client.py:70-88]().
- **`get_messages()`**: Slices the historical messages down to the configured `max_messages` window size while preserving system instructions [g4f/cli/client.py:92-98]().

### Client Request and Data Flow

```mermaid
graph TD
    subgraph "Natural Language & File Space"
        USER_PROMPT["User Terminal Prompt"]
        SYS_PROMPT["System Instructions"]
        SAVED_MEDIA["Downloaded Media File"]
    end

    subgraph "Code Entity Space"
        CONV_MGR["ConversationManager<br/>g4f/cli/client.py:30"]
        STREAM_RESP["stream_response()<br/>g4f/cli/client.py:100"]
        ASYNC_CLIENT["AsyncClient<br/>g4f.client"]
        SAVE_CONTENT["save_content()<br/>g4f/cli/client.py:169"]
    end

    USER_PROMPT --> STREAM_RESP
    SYS_PROMPT --> CONV_MGR
    STREAM_RESP --> CONV_MGR
    CONV_MGR -- "get_messages()" --> ASYNC_CLIENT
    ASYNC_CLIENT -- "chat.completions.create()" --> STREAM_RESP
    STREAM_RESP -- "MediaResponse" --> SAVE_CONTENT
    SAVE_CONTENT --> SAVED_MEDIA
```

Sources: `[g4f/cli/client.py:30-98]`, `[g4f/cli/client.py:100-167]`, `[g4f/cli/client.py:169-204]`

---

## System Tray Application

The `g4f.tray` module provides system tray integration using `pystray` and `Pillow`, allowing users to run the g4f API server in a background daemon thread while managing it via a native system tray icon [g4f/tray.py:1-114]().

### Tray Implementation and Menu Actions

- **`_make_icon()`**: Renders a 64x64 RGBA icon from the embedded SVG data string `_G4F_SVG`, prioritizing `cairosvg` rendering with a programmatic `ImageDraw` fallback [g4f/tray.py:21-93]().
- **`run_tray()`**: Instantiates the tray icon, sets up a background `threading.Thread` running `run_api()`, and configures context menu items such as "Open in Browser", "Start/Stop Server", and "Quit" [g4f/tray.py:95-217]().

Sources: `[g4f/tray.py:1-114]`, `[g4f/tray.py:95-217]`

---

## Media Handling in the CLI

The CLI client integrates a robust `save_content()` utility capable of processing various response payloads returned by models [g4f/cli/client.py:169-204]():
1. **Remote URLs:** Downloads images, videos, or documents over `aiohttp` using cookies and headers provided by `MediaResponse` objects [g4f/cli/client.py:173-189]().
2. **Data URIs:** Parses base64 data-URI schemes via `extract_data_uri()` and writes binary streams to disk [g4f/cli/client.py:198-203]().
3. **Local Files:** Resolves `/media/` paths internally to move cached media artifacts to the user target path [g4f/cli/client.py:204-209]().

Sources: `[g4f/cli/client.py:169-204]`

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/mcp.py](etc/unittest/mcp.py)
- [g4f/Provider/audio/MarkItDown.py](g4f/Provider/audio/MarkItDown.py)
- [g4f/client/helper.py](g4f/client/helper.py)
- [g4f/integration/markitdown/__init__.py](g4f/integration/markitdown/__init__.py)
- [g4f/integration/markitdown/_youtube_converter.py](g4f/integration/markitdown/_youtube_converter.py)
- [g4f/mcp/__init__.py](g4f/mcp/__init__.py)
- [g4f/mcp/pa_downloader.py](g4f/mcp/pa_downloader.py)
- [g4f/mcp/pa_provider.py](g4f/mcp/pa_provider.py)
- [g4f/mcp/server.py](g4f/mcp/server.py)
- [g4f/mcp/tools.py](g4f/mcp/tools.py)
- [g4f/tools/optimize_request.py](g4f/tools/optimize_request.py)
- [g4f/tools/run_tools.py](g4f/tools/run_tools.py)
- [g4f/tools/token_optimizer.py](g4f/tools/token_optimizer.py)

</details>



## Purpose and Scope

This document explains the Model Context Protocol (MCP) server integration in GPT4Free (`g4f`). The MCP server enables AI assistants (such as Claude Desktop) to access `g4f` capabilities—including web search, scraping, image generation, text-to-audio conversion, and safe Python execution—as standardized tools. The implementation follows the JSON-RPC 2.0 specification and supports both standard input/output (stdio) and HTTP transport mechanisms [g4f/mcp/server.py:1-15]().

---

## Architecture and Data Flow

The MCP server acts as a bridge between the "Natural Language Space" of an AI assistant and the "Code Entity Space" of the `g4f` provider system. It maps incoming JSON-RPC method calls to specific tool classes that wrap core library functions.

### System Mapping: NLP to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space (AI Client)"
        UserIntent[""Search for..." / "Generate image of...""]
        Client[""MCP Client (e.g. Claude Desktop)""]
    end

    subgraph "MCP Bridge (g4f/mcp/server.py)"
        MCPServer[""class MCPServer""]
        MCPRequest[""class MCPRequest""]
        ToolRegistry[""self.tools (Dict)""]
    end

    subgraph "Code Entity Space (g4f/mcp/tools.py)"
        WebSearch[""class WebSearchTool""]
        ImgGen[""class ImageGenerationTool""]
        PyExec[""class PythonExecuteTool""]
        TxtAud[""class TextToAudioTool""]
        PatchTool[""class ApplyPatchTool""]
        MarkDown[""class MarkItDownTool""]
        FileTools[""FileList/Read/Write/Delete""]
        FetchWeb[""class FetchWebpageTool""]
    end

    subgraph "Core Execution (g4f/)"
        CachedSearch[""class CachedSearch""]
        G4FClient[""class AsyncClient""]
        SafeExec[""execute_safe_code()""]
        TokenOpt[""optimize_messages()""]
        Registry[""PaProviderRegistry""]
    end

    Client -- "JSON-RPC (tools/call)" --> MCPRequest
    MCPRequest --> MCPServer
    MCPServer --> ToolRegistry
    ToolRegistry --> WebSearch & ImgGen & PyExec & TxtAud & PatchTool & MarkDown & FileTools & FetchWeb
    
    WebSearch --> CachedSearch
    ImgGen --> G4FClient
    PyExec --> SafeExec
    FileTools --> Registry
```
**Sources:** [g4f/mcp/server.py:127-210](), [g4f/mcp/tools.py:37-80](), [g4f/mcp/pa_provider.py:123-136]()

---

## The MCPServer Class

The `MCPServer` class is the central orchestrator. It initializes with a set of tools and handles the lifecycle of MCP requests, including protocol initialization and tool discovery [g4f/mcp/server.py:153-175]().

### Key Methods
| Method | Description | Source |
| :--- | :--- | :--- |
| `__init__` | Registers tool instances (e.g., `WebSearchTool`, `PythonExecuteTool`) and defines server metadata. Supports `safe_mode`. | [g4f/mcp/server.py:160-200]() |
| `get_tool_list` | Iterates `self.tools` to return schemas (name, description, inputSchema) for client discovery. | [g4f/mcp/server.py:201-220]() |
| `handle_request` | Dispatches `initialize`, `tools/list`, `ping`, or `tools/call`. Handles tool execution via `tool.execute`. | [g4f/mcp/server.py:221-280]() |
| `run` | Starts the stdio transport loop, reading JSON-RPC lines from `sys.stdin` and writing to `sys.stdout`. | [g4f/mcp/server.py:281-320]() |

**Sources:** [g4f/mcp/server.py:153-320]()

---

## Tool Implementations

All tools inherit from the `MCPTool` abstract base class, requiring a `description`, `input_schema`, and an `execute` method [g4f/mcp/tools.py:37-73]().

### Standard Tools
1.  **`WebSearchTool`**: Uses `CachedSearch.create_async_generator` to query DuckDuckGo and return snippets/URLs [g4f/mcp/tools.py:80-137]().
2.  **`ImageGenerationTool`**: Wraps `g4f.client.AsyncClient` to generate images via providers like `flux` [g4f/mcp/tools.py:139-194]().
3.  **`TextToAudioTool`**: Provides text-to-speech capabilities [g4f/mcp/server.py:38]().
4.  **`MarkItDownTool`**: Converts content to Markdown format [g4f/mcp/server.py:37]().
5.  **`ApplyPatchTool`**: Applies unified diff patches to files in the workspace [g4f/mcp/server.py:46]().
6.  **`FetchWebpageTool`**: Fetches and scrapes web content [g4f/mcp/server.py:50]().
7.  **`TokenOptimizerTool`**: Integrates with the token optimizer package to trim redundant content and save tokens [g4f/mcp/__init__.py:40]().

### Filesystem & Python Execution
The MCP server provides a restricted environment for code execution and file management, primarily interacting with the workspace directory at `~/.g4f/workspace` [g4f/mcp/pa_provider.py:87-100]().

| Tool | Purpose | Code Entity |
| :--- | :--- | :--- |
| `PythonExecuteTool` | Runs Python in a sandbox with `SAFE_MODULES`. | [g4f/mcp/tools.py:41]() |
| `FileReadTool` | Reads content from the workspace (supports line ranges). | [g4f/mcp/tools.py:43]() |
| `FileSearchGlobTool` | Searches for files using glob patterns. | [g4f/mcp/server.py:51]() |
| `GrepSearchTool` | Performs regex searches within workspace files. | [g4f/mcp/server.py:52]() |
| `FileWriteTool` | Writes content to the workspace directory. | [g4f/mcp/tools.py:48]() |
| `FileListTool` | Lists files in the workspace (blocked in `safe_mode`). | [g4f/mcp/tools.py:44]() |
| `FileDeleteTool` | Deletes files from the workspace. | [g4f/mcp/tools.py:45]() |
| `GithubRepoTool` | Interacts with GitHub repositories for code context. | [g4f/mcp/server.py:53]() |

**Sources:** [g4f/mcp/tools.py:1-18](), [g4f/mcp/pa_provider.py:87-100](), [g4f/mcp/server.py:36-70]()

---

## Safe Execution Sandbox (`pa_provider.py`)

The `PythonExecuteTool` utilizes a specialized sandbox to mitigate security risks when running generated code. It uses a whitelisted approach for modules and restricts built-in functions [g4f/mcp/pa_provider.py:1-37]().

```mermaid
graph LR
    subgraph "Security Layer"
        SafeModules[""SAFE_MODULES<br/>(json, re, math, aiohttp, etc.)""]
        Limits[""MAX_EXEC_TIMEOUT: 30s<br/>MAX_OUTPUT_BYTES: 64KiB<br/>MAX_RECURSION_DEPTH: 500""]
        Wrapper["""__import__ Wrapper<br/>Blocks non-whitelisted modules""]
    end

    subgraph "Execution Context"
        Thread["""_exec_in_thread<br/>(Dedicated Thread)""]
        Sandbox[""execute_safe_code()""]
        LimitedIO["""_LimitedStringIO<br/>Captures stdout/stderr""]
    end

    Sandbox --> Wrapper
    Wrapper --> SafeModules
    Sandbox --> Thread
    Thread --> Limits
    Thread --> LimitedIO
```
**Sources:** [g4f/mcp/pa_provider.py:1-56]()

---

## PA Provider System

The MCP server supports loading custom provider-adapter files (`.pa.py`). These are plain Python files executed inside the sandbox that define custom `g4f` providers [g4f/mcp/pa_provider.py:1-14]().

*   **Downloader**: The `run_pa_download` function fetches `.pa.py` files from the `gpt4free/pa-providers` GitHub repository into the local workspace [g4f/mcp/pa_downloader.py:1-20]().
*   **Registry**: The `PaProviderRegistry` manages the loading and discovery of these providers [g4f/mcp/pa_provider.py:47-51]().

**Sources:** [g4f/mcp/pa_downloader.py:1-20](), [g4f/mcp/pa_provider.py:1-51]()

---

## Data Structures

The server uses `dataclasses` to represent JSON-RPC 2.0 structures, ensuring consistent communication with MCP clients.

| Class | Fields | Source |
| :--- | :--- | :--- |
| `MCPRequest` | `jsonrpc`, `id`, `method`, `params`, `origin`, `user_id`, `workspace_secret`, `legacy_result` | [g4f/mcp/server.py:127-141]() |
| `MCPResponse` | `jsonrpc`, `id`, `result`, `error` | [g4f/mcp/server.py:143-151]() |

**Sources:** [g4f/mcp/server.py:127-151]()

---

## Testing

The integration is verified through a comprehensive test suite in `etc/unittest/mcp.py`, covering server initialization, protocol methods (`initialize`, `tools/list`, `ping`), and individual tool schemas [etc/unittest/mcp.py:34-114]().

**Sources:** [etc/unittest/mcp.py:34-174]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose-slim.yml](docker-compose-slim.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-armv7](docker/Dockerfile-armv7)
- [docker/Dockerfile-slim](docker/Dockerfile-slim)
- [docker/supervisor-api.conf](docker/supervisor-api.conf)
- [docker/supervisor.conf](docker/supervisor.conf)
- [docker/update.sh](docker/update.sh)
- [etc/tool/update.py](etc/tool/update.py)

</details>



This document covers the deployment infrastructure and release processes for the g4f system. It explains the CI/CD pipelines, build processes for multiple platforms and architectures, Docker image variants, package distribution channels, and the auto-update mechanism for live deployments. 

For information about running the system locally or in development mode, see [Android App](#13.2). For details about environment variables and configuration options, see [Environment Configuration](#12.3).

## Overview

The g4f project supports multiple deployment strategies across different platforms and architectures. The deployment system produces artifacts for several primary distribution channels: PyPI packages for Python environments, standalone executables for Windows/Linux/macOS (via `g4f-go` and Nuitka), Docker images for containerized deployments, and system package managers like WinGet and Debian (`.deb`). All deployments are orchestrated through GitHub Actions workflows that trigger on version tags or manual dispatch.

## Build & Release Pipeline

The build and release process is orchestrated through GitHub Actions workflows that form a continuous integration and deployment pipeline. For details, see [Build & Release Pipeline](#12.2).

### Workflow Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["Push to main branch"]
        PullRequest["Pull Request opened/sync"]
        VersionTag["Version Tag Push<br/>(refs/tags/*)"]
        ManualDispatch["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "CI Workflows"
        Unittest["unittest.yml<br/>Python 3.8 & 3.12"]
        Stale["close-inactive-issues.yml"]
    end
    
    subgraph "Build Workflows"
        BuildPackages[".github/workflows/build-packages.yml<br/>Multi-platform builds"]
        PublishPyPI[".github/workflows/publish-to-pypi.yml<br/>PyPI publishing"]
    end
    
    subgraph "Build Jobs (build-packages.yml)"
        Prepare["prepare job<br/>Determine version"]
        BuildPyPI["build-pypi job<br/>sdist + wheel"]
        BuildG4fGo["build-g4f-go job<br/>Cross-compile launchers"]
        BuildDocker["build-docker job<br/>Multi-arch images"]
        CreateRelease["create-release job<br/>GitHub Release Assets"]
    end
    
    PushMain --> Unittest
    PullRequest --> Unittest
    
    VersionTag --> BuildPackages
    VersionTag --> PublishPyPI
    ManualDispatch --> BuildPackages
    
    BuildPackages --> Prepare
    Prepare --> BuildPyPI
    Prepare --> BuildG4fGo
    Prepare --> BuildDocker
    BuildPyPI --> CreateRelease
    BuildG4fGo --> CreateRelease
    
    PublishPyPI --> PyPIRegistry["PyPI Registry<br/>pip install g4f"]
```
**Sources:** [.github/workflows/build-packages.yml:1-210](), [.github/workflows/publish-to-pypi.yml:1-51](), [.github/workflows/close-inactive-issues.yml:1-31]()

### Version Determination

The build pipeline begins with a `prepare` job that determines the version string based on the trigger type. The version is propagated to all downstream jobs and embedded into images and executables via the `G4F_VERSION` environment variable [.github/workflows/build-packages.yml:22-37]().

**Sources:** [.github/workflows/build-packages.yml:15-41](), [docker/Dockerfile:3-4]()

## Docker Deployment

The project provides several Docker image variants to balance between feature completeness and image size. For details, see [Docker Deployment](#12.1).

### Image Variants

| Image Tag | Dockerfile | Base Image | Purpose |
|-----------|-----------|------------|---------|
| `hlohaus789/g4f:latest` | `docker/Dockerfile` [docker/Dockerfile:1]() | `selenium/node-chrome` | Full image for browser-based providers [docker/Dockerfile:1]() |
| `hlohaus789/g4f:latest-slim` | `docker/Dockerfile-slim` [docker/Dockerfile-slim:2]() | `python:slim-bookworm` | Minimal image for API usage [docker/Dockerfile-slim:2]() |
| `hlohaus789/g4f:latest-armv7` | `docker/Dockerfile-armv7` [docker/Dockerfile-armv7:1]() | `python:slim-bookworm` | Optimized for 32-bit ARM/Raspberry Pi [docker/Dockerfile-armv7:1]() |

### Container Orchestration

The `docker-compose.yml` file defines the standard deployment, exposing ports `8080` (API), `1337` (GUI/API), and `7900` (VNC for the full image) [docker-compose.yml:10-13](). It maps local volumes for persistence and configures `OLLAMA_HOST` for local inference integration [docker-compose.yml:8-15]().

**Sources:** [docker-compose.yml:1-15](), [docker-compose-slim.yml:1-13](), [docker/Dockerfile:53-54]()

## Auto-Update System

Docker deployments support live updates via a polling mechanism or startup synchronization. For details, see [Auto-Update System](#12.4).

The `etc/tool/update.py` module handles the logic for synchronizing the codebase with the remote repository. It performs a `git fetch`, `git reset --hard`, and `git pull origin main` to ensure the local environment matches the repository state [etc/tool/update.py:9-14](). This is triggered if the `G4F_LIVE` environment variable is set [etc/tool/update.py:6-8]().

**Sources:** [etc/tool/update.py:1-19]()

## Package Distribution

The g4f system is distributed through multiple channels. For details, see [Package Distribution](#12.5).

### PyPI and Executables

The project is published to PyPI using `twine` [.github/workflows/build-packages.yml:62](). Standalone executables for Windows, Linux, Darwin, and FreeBSD are built using the `g4f-go` cross-compiler, which fetches and merges Python runtimes for each platform [.github/workflows/build-packages.yml:74-114](). 

### Debian Packages

A dedicated script `scripts/build-deb.sh` handles the creation of `.deb` packages for Debian-based systems. It sets up the package directory structure, creates control files with dependencies like `python3-aiohttp` and `python3-requests`, and defines `postinst` scripts to symlink the `g4f` command [scripts/build-deb.sh:6-54]().

**Sources:** [.github/workflows/build-packages.yml:43-120](), [scripts/build-deb.sh:1-108](), [g4f_cli.py:1-14]()

## Environment Configuration

Deployment behavior is heavily influenced by environment variables, particularly for Docker and process management. For details, see [Environment Configuration](#12.3).

### Deployment Process Mapping

```mermaid
graph LR
    subgraph "Environment Configuration"
        G4F_LIVE["G4F_LIVE"] --> UpdateLogic["etc/tool/update.py"]
        G4F_DIR["G4F_DIR"] --> WorkDir["WORKDIR /app"]
        OLLAMA_HOST["OLLAMA_HOST"] --> API["g4f.api"]
    end
    
    subgraph "Process Management (Supervisor)"
        API_Conf["docker/supervisor-api.conf"] -- "executes" --> CLI_API["python -m g4f api --port 8080"]
        VNC_Conf["docker/supervisor.conf"] -- "manages" --> Xvfb["/opt/bin/start-xvfb.sh"]
    end

    UpdateLogic -- "syncs" --> Git["git pull origin main"]
    CLI_API -- "listens on" --> Port8080["Port 8080"]
    g4f_cli["g4f_cli.py"] -- "invokes" --> g4f_main["g4f.cli.main()"]
```

**Sources:** [docker/Dockerfile:7-8](), [docker/supervisor-api.conf:1-7](), [docker/supervisor.conf:1-50](), [etc/tool/update.py:6-8](), [docker-compose.yml:14-15](), [g4f_cli.py:13-14]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose-slim.yml](docker-compose-slim.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-armv7](docker/Dockerfile-armv7)
- [docker/Dockerfile-slim](docker/Dockerfile-slim)
- [docker/supervisor-api.conf](docker/supervisor-api.conf)
- [docker/supervisor.conf](docker/supervisor.conf)
- [docker/update.sh](docker/update.sh)
- [etc/tool/update.py](etc/tool/update.py)

</details>



## Purpose and Scope
This document provides technical details for deploying the g4f (GPT4Free) project using Docker. It covers the architecture of the various Docker image variants (Full, Slim, and ARMv7), internal process management via Supervisor, Docker Compose orchestration configurations, volume mappings, port configurations, and update mechanisms.

## Overview
The g4f project provides multiple Docker configurations tailored for different hardware architectures and functional requirements.

| Image Variant | Dockerfile | Base Image | Architecture | Features |
| :--- | :--- | :--- | :--- | :--- |
| **Full** | `docker/Dockerfile` | `selenium/node-chrome` | x86_64 | Full browser automation, VNC/noVNC, multimedia support. |
| **Slim** | `docker/Dockerfile-slim` | `python:slim-bookworm` | x86_64 / ARM64 | Minimal footprint, API-only, includes pre-compiled dependencies and auto-update scripts. |
| **ARMv7** | `docker/Dockerfile-armv7` | `python:slim-bookworm` | armv7 | Optimized for 32-bit ARM (e.g., Raspberry Pi), includes Rust toolchain for builds. |

**Sources:** [docker/Dockerfile:1-54](), [docker/Dockerfile-slim:1-50](), [docker/Dockerfile-armv7:1-53]()

---

## Image Architectures

### 1. Full Image (Browser-Enabled)
The full image is designed for providers that require browser-based authentication or automation (e.g., `OpenaiChat`). It leverages a Selenium base to provide a virtual display environment.

**Bridge: Natural Language to Code Entity Space (Request & Automation Pipeline)**
The diagram below maps the deployment requirements to the specific configuration files and modules responsible for execution.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "UserRequest"["User Request"]
        "BrowserAutomation"["Browser Automation"]
    end

    subgraph "CodeEntitySpace"
        "Dockerfile"["docker/Dockerfile"]
        "SupervisorConf"["docker/supervisor.conf"]
        "SupervisorAPI"["docker/supervisor-api.conf"]
        "G4F_API"["g4f.api"]
        "Chrome"["Google Chrome"]
    end

    "UserRequest" --> "G4F_API"
    "G4F_API" --> "Chrome"
    "BrowserAutomation" --> "Chrome"
    "Dockerfile" -->|Configures| "SupervisorConf"
    "Dockerfile" -->|Configures| "SupervisorAPI"
    "SupervisorConf" -->|Manages| "Chrome"
    "SupervisorAPI" -->|Manages| "G4F_API"
```
Sources: [docker/Dockerfile:1-54](), [docker/supervisor.conf:1-50](), [docker/supervisor-api.conf:1-12]()

**Key Implementation Details:**
*   **Multimedia Support:** Installs `python3`, `pip`, `ffmpeg`, `flac`, and `libavcodec-extra` for media processing and audio/video support [docker/Dockerfile:22-22]().
*   **Process Management:** Uses `supervisor.conf` to orchestrate `xvfb` (virtual frame buffer), `vnc`, and `novnc` [docker/supervisor.conf:1-50]().
*   **API Execution:** Runs the API via `docker/supervisor-api.conf` using the command `python -m g4f api --port 8080 --debug` [docker/supervisor-api.conf:3-3]().
*   **Permissions:** Switches to `SEL_UID` after configuring the environment to ensure secure execution within the Selenium-based container [docker/Dockerfile:39-42]().

**Sources:** [docker/Dockerfile:18-42](), [docker/supervisor.conf:1-50](), [docker/supervisor-api.conf:1-12]()

### 2. Slim Image (Performance Optimized)
The slim image uses a multi-stage build pattern with `python:slim-bookworm` to reduce final image size. It is intended for API-only deployments where browser automation is not required.

**Features:**
*   **Builder Stage:** Compiles Python dependencies using `gcc`, `python3-dev`, and `libffi-dev` from `requirements-slim.txt` into an `/install` prefix [docker/Dockerfile-slim:1-13]().
*   **Runtime Stage:** Sets up non-root user `g4f` with UID 1000, copies pre-compiled libraries, and exposes port `8080` [docker/Dockerfile-slim:16-48]().
*   **Entrypoint Command:** Executes `python -m g4f --port 8080` [docker/Dockerfile-slim:50-50]().

**Sources:** [docker/Dockerfile-slim:1-50]()

### 3. ARMv7 Image (IoT/Embedded)
The ARMv7 Dockerfile handles the complexities of building Python dependencies on 32-bit ARM architectures.

**Implementation Logic:**
*   **Build Dependencies:** Installs `build-essential`, `libffi-dev`, `zlib1g-dev`, `libjpeg-dev`, `libssl-dev`, and `pkg-config` [docker/Dockerfile-armv7:12-15]().
*   **Rust Toolchain:** Explicitly installs the Rust toolchain via `rustup` to compile modern Python packages (like `cryptography` or `pydantic-core`) that require compilation on ARM platforms [docker/Dockerfile-armv7:30-30]().
*   **Layer Optimization:** Purges build dependencies and the Rust toolchain after installation to keep the final image size manageable [docker/Dockerfile-armv7:41-48]().
*   **Dependency Handling:** Uses a timeout-based `pip install` strategy for the requirements files to handle slow ARM compilation stages [docker/Dockerfile-armv7:38-39]().

**Sources:** [docker/Dockerfile-armv7:1-53]()

---

## Docker Compose Orchestration

### Full Stack Configuration
The standard `docker-compose.yml` deploys the full image with shared memory optimizations for Chrome and integration capabilities with local inference endpoints.

| Setting | Value | Description |
| :--- | :--- | :--- |
| `image` | `hlohaus789/g4f:latest` | Default registry image for the full service [docker-compose.yml:3-3](). |
| `shm_size` | `2gb` | Allocates shared memory to prevent Chrome crashes in container environments [docker-compose.yml:4-4](). |
| `volumes` | `.:/app` | Mounts the local repository directory for live development [docker-compose.yml:9-9](). |
| `environment` | `OLLAMA_HOST=host.docker.internal` | Points internal Ollama requests to the host machine [docker-compose.yml:14-15](). |

**Port Mappings:**
*   `8080:8080` / `1337:8080`: Interference API access [docker-compose.yml:10-12]().
*   `7900:7900`: noVNC interface for viewing the virtual desktop [docker-compose.yml:13-13]().

**Sources:** [docker-compose.yml:1-15]()

### Slim Stack Configuration
The `docker-compose-slim.yml` focuses on data persistence for the API and minimal resource overhead.

**Volume Mapping Strategy:**
*   `./generated_media:/app/generated_media`: Persists AI-generated images, audio, and documents [docker-compose-slim.yml:9-9]().
*   `./har_and_cookies:/app/har_and_cookies`: Persists session data and HAR files for provider authentication [docker-compose-slim.yml:10-10]().

**Port Mappings:**
*   `8080:8080` / `1337:8080`: Interference API access [docker-compose-slim.yml:11-12]().

**Sources:** [docker-compose-slim.yml:1-13]()

---

## Data Flow, Process Management, and Updates

**Bridge: Natural Language to Code Entity Space (Update & Runtime Systems)**
The diagram below maps operational requirements to code entities and script execution flows.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "LiveUpdate"["Live Code Updates"]
        "ClientRequests"["API Client Requests"]
    end

    subgraph "CodeEntitySpace"
        "UpdateScript"["etc/tool/update.py"]
        "ShellUpdate"["docker/update.sh"]
        "APIApp"["g4f.api"]
        "DebugModule"["g4f/debug.py"]
    end

    "LiveUpdate" --> "UpdateScript"
    "LiveUpdate" --> "ShellUpdate"
    "UpdateScript" -->|git fetch reset pull| "DebugModule"
    "ClientRequests" --> "APIApp"
```
Sources: [etc/tool/update.py:1-19](), [docker/update.sh:1-24]()

### Data Flow Diagram

```mermaid
graph LR
    subgraph "HostSystem"
        "WebBrowser"["Web Browser"]
        "APIClient"["API Client"]
        "FS"["Host File System"]
    end

    subgraph "DockerContainer"
        subgraph "Supervisor_FullImage"
            "XVFB"["xvfb (Display :99)"]
            "noVNC"["noVNC (Port 7900)"]
        end
        
        "API"["g4f API (Port 8080)"]
        "UpdateScript"["etc/tool/update.py"]
    end

    "APIClient" -->|HTTP Request| "API"
    "WebBrowser" -->|VNC Web UI| "noVNC"
    "noVNC" --> "XVFB"
    "API" -->|Read/Write| "FS"
    "UpdateScript" -->|git operations| "FS"
```
Sources: [docker-compose.yml:1-15](), [etc/tool/update.py:1-19](), [docker/update.sh:1-24]()

### Update Mechanism
The system supports containerized synchronization strategies:
1.  **Shell Loop (`docker/update.sh`):** Executes an infinite loop attempting `git pull origin main` at 120-second intervals to keep the container tree synchronized [docker/update.sh:1-24]().
2.  **Python Update Logic (`etc/tool/update.py`):** Controlled by the `G4F_LIVE` environment variable, this script checks environment flags [etc/tool/update.py:6-8](), performs `git fetch`, `git reset --hard`, and `git pull origin main` [etc/tool/update.py:9-14](), and appends the current git version string to `g4f/debug.py` [etc/tool/update.py:15-17]().

**Sources:** [docker/update.sh:1-24](), [etc/tool/update.py:1-19]()

---

# Page: Build & Release Pipeline

# Build & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-packages.yml](.github/workflows/build-packages.yml)
- [.github/workflows/close-inactive-issues.yml](.github/workflows/close-inactive-issues.yml)
- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [docs/build-workflow.md](docs/build-workflow.md)
- [g4f/version.py](g4f/version.py)
- [g4f_cli.py](g4f_cli.py)

</details>



## Purpose and Scope

This document details the automated build, release, and packaging pipeline for the `gpt4free` (`g4f`) project. It covers the GitHub Actions orchestration workflows, multi-platform artifact generation (Python packages, Go-based standalone launchers, and Android APKs), version resolution and management logic, and deployment security practices.

For deployment configuration and environment settings, see [Environment Configuration](). For package distribution details including PyPI and WinGet publishing, see [Package Distribution]().

---

## Workflow Architecture

The project relies on GitHub Actions to automate testing, package compilation, and release publishing. The primary orchestration workflow is defined in `.github/workflows/build-packages.yml`, which triggers upon pushing git tags or via manual workflow dispatch [.github/workflows/build-packages.yml:1-13]().

```mermaid
graph TB
    subgraph "Triggers"
        TagPush[""Tag Push (refs/tags/*)""]
        Manual[""Workflow Dispatch""]
    end
    
    subgraph "Orchestration"
        Prepare[""prepare job [.github/workflows/build-packages.yml:15-38]""]
    end
    
    subgraph "Artifact_Generation"
        BuildPypi[""build-pypi [.github/workflows/build-packages.yml:43-85]""]
        BuildGo[""build-g4f-go [.github/workflows/build-packages.yml:90-171]""]
        BuildAndroid[""build-android [.github/workflows/build-packages.yml:173-207]""]
    end
    
    TagPush --> Prepare
    Manual --> Prepare
    Prepare --> BuildPypi
    Prepare --> BuildGo
    Prepare --> BuildAndroid
```

**Diagram: Build Workflow Orchestration**

**Sources:** [.github/workflows/build-packages.yml:1-207]()

---

## Version Management and Resolution

Version handling is managed programmatically via `g4f/version.py`, which determines the runtime and package version using a hierarchical resolution strategy [g4f/version.py:103-153]().

```mermaid
graph TB
    Start[""VersionUtils.current_version [g4f/version.py:108]""]
    Debug[""Check debug.version [g4f/version.py:117]""]
    Env[""Check G4F_VERSION Env Var [g4f/version.py:120]""]
    Pkg[""importlib.metadata [g4f/version.py:124]""]
    Git[""get_git_version [g4f/version.py:67]""]
    
    Start --> Debug
    Debug -->|None| Env
    Env -->|None| Pkg
    Pkg -->|Not Found| Git
```

**Diagram: Version Resolution Hierarchy**

### Key Classes and Functions
* `VersionUtils`: A utility class instantiated as `utils` that exposes property methods for current and remote version checks [g4f/version.py:103-204]().
* `current_version`: Evaluates `debug.version`, environment variable `G4F_VERSION`, package metadata via `importlib.metadata`, and git repository tags sequentially [g4f/version.py:108-153]().
* `get_pypi_version()`: Queries the public PyPI JSON API to check for upstream package updates [g4f/version.py:18-37]().
* `get_github_version()`: Fetches the latest release tag from the GitHub repository API [g4f/version.py:40-65]().
* `get_git_version()`: Extracts the latest Git tag using local process calls to `git describe` or fallback checks on `.git/packed-refs` [g4f/version.py:67-100]().

**Sources:** [g4f/version.py:1-209]()

---

## Multi-Platform Build Jobs

The `build-packages.yml` file defines parallel jobs targeting different distribution channels.

### Python Package (`build-pypi`)
The `build-pypi` job configures Python 3.x, installs standard packaging tools (`build`, `twine`), builds source tarballs (`sdist`) and binary wheels (`whl`), validates package integrity via `twine check`, and uploads artifacts [.github/workflows/build-packages.yml:43-85](). 

Publishing to PyPI is handled via a separate trusted publishing workflow using OIDC token exchange [.github/workflows/publish-to-pypi.yml:33-51]().

### Go-Based Standalone Executables (`build-g4f-go`)
To bypass heavy Nuitka compilation constraints, g4f utilizes a Go launcher (`g4f-go`) that bundles embedded CPython runtimes:
1. **Runtime Fetching**: `./fetch-python.sh` retrieves and merges CPython zips per target operating system [g4f-go/fetch-python.sh] [.github/workflows/build-packages.yml:110-114]().
2. **Bundle Sync Verification**: `./sync-bundle.sh` verifies that the embedded runtime bundle is synchronized, failing the build if diffs are detected [.github/workflows/build-packages.yml:115-123]().
3. **Cross-Compilation**: `./build-all.sh` compiles the Go binary for Windows, Linux, and macOS across multiple architectures (`amd64`, `arm64`) [.github/workflows/build-packages.yml:124-128]().

### Android APK (`build-android`)
The `build-android` job sets up JDK 17 and Python 3.11, uses Gradle to assemble the Android release package (`assembleRelease`), and applies the dynamic version name via Gradle project properties `-PappVersionName` [.github/workflows/build-packages.yml:173-207]().

**Sources:** [.github/workflows/build-packages.yml:43-207](), [.github/workflows/publish-to-pypi.yml:1-51]()

---

## Security and Workflow Permissions

Workflows adhere to the principle of least privilege by scoping permissions explicitly:

| Workflow File | Job / Context | Permissions | Purpose |
|---------------|---------------|-------------|---------|
| `.github/workflows/build-packages.yml` | `create-release` | `contents: write` | Attaches compiled assets to GitHub Releases |
| `.github/workflows/publish-to-pypi.yml` | `publish-to-pypi` | `id-token: write` | Enables OIDC trusted publishing to PyPI [.github/workflows/publish-to-pypi.yml:43]() |
| `.github/workflows/close-inactive-issues.yml` | `close-issues` | `issues: write`, `pull-requests: write` | Manages stale issue and PR lifecycle [.github/workflows/close-inactive-issues.yml:10-12]() |

**Sources:** [.github/workflows/publish-to-pypi.yml:42-44](), [.github/workflows/close-inactive-issues.yml:10-12]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docker/sandbox-menu/g4f-sandbox-langfuse.desktop](docker/sandbox-menu/g4f-sandbox-langfuse.desktop)
- [etc/unittest/__main__.py](etc/unittest/__main__.py)
- [etc/unittest/test_domain_router.py](etc/unittest/test_domain_router.py)
- [etc/unittest/test_langfuse_tracing.py](etc/unittest/test_langfuse_tracing.py)
- [example.env](example.env)
- [g4f/Provider/glm/captcha_solver.py](g4f/Provider/glm/captcha_solver.py)
- [g4f/Provider/needs_auth/Arena.py](g4f/Provider/needs_auth/Arena.py)
- [g4f/api/domain_router.py](g4f/api/domain_router.py)
- [g4f/api/local_gateway_proxy.py](g4f/api/local_gateway_proxy.py)
- [g4f/cli/__init__.py](g4f/cli/__init__.py)
- [g4f/config.py](g4f/config.py)
- [g4f/debug.py](g4f/debug.py)

</details>



This document provides a technical reference for configuring the g4f (GPT4Free) ecosystem. Configuration is managed through environment variables, static constants, platform-specific filesystem paths, command-line arguments, and domain/gateway routing controls, influencing provider routing, local proxy behaviors, request optimization, and deployment settings.

---

## Configuration Architecture

The configuration system is centralized in `g4f/config.py`. It utilizes the `AppConfig` class to manage global runtime state and provides a tiered resolution strategy for settings across the codebase.

### Configuration Resolution Logic

The system resolves configuration values in the following order of precedence (highest to lowest):

1.  **Runtime Assignment**: Explicit calls to `AppConfig.set_config(**kwargs)` [g4f/config.py:96-100]().
2.  **Environment Variables**: Values loaded via `AppConfig.load_from_env()` [g4f/config.py:102-116]().
3.  **Platform Defaults**: Hard-coded constants and platform-specific directory detection functions [g4f/config.py:9-32]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserEnv["User Environment / .env file"]
        SystemDef["System Defaults"]
        CodeCall["Python Code Execution"]
    end

    subgraph "Code Entity Space"
        LoadEnv["AppConfig.load_from_env()"]
        SetCfg["AppConfig.set_config()"]
        ConfigClass["class AppConfig"]
        GetCfgDir["get_config_dir()"]
        GetCacheDir["get_cache_dir()"]
    end

    UserEnv --> LoadEnv
    SystemDef --> GetCfgDir
    SystemDef --> GetCacheDir
    GetCfgDir --> ConfigClass
    GetCacheDir --> ConfigClass
    LoadEnv --> ConfigClass
    CodeCall --> SetCfg
    SetCfg --> ConfigClass
    
    ConfigClass -->|"Used by"| ProviderLayer["g4f.Provider"]
    ConfigClass -->|"Used by"| AppLayer["g4f.api"]
```

Sources: [g4f/config.py:9-116]()

---

## Environment Variables Reference

Variables are typically defined in a `.env` file (modeled after `example.env`) or exported directly into the shell environment.

### Core System Variables
These variables populate the `AppConfig` attributes [g4f/config.py:79-116]() and local gateway settings [g4f/api/local_gateway_proxy.py:83-109]().

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `G4F_API_KEY` | `str` | `None` | Authentication key for securing the FastAPI/Interference API [g4f/config.py:81](). |
| `G4F_PROXY` | `str` | `None` | Global proxy URL (HTTP/SOCKS) for provider requests [g4f/config.py:86](). |
| `G4F_TIMEOUT` | `int` | `600` | Global request timeout in seconds [g4f/config.py:36](). |
| `G4F_STREAM_TIMEOUT` | `int` | `600` | Timeout for streaming response chunks [g4f/config.py:37](). |
| `G4F_MODEL` | `str` | `openai/gpt-oss-120b` | Default model identifier [g4f/config.py:71](). |
| `G4F_PROVIDER` | `str` | `None` | Overrides provider selection globally [g4f/config.py:84](). |
| `G4F_DISABLE_CUSTOM_API_KEY`| `bool` | `False` | If `True`, ignores API keys provided in individual requests [g4f/config.py:92](). |
| `G4F_CACHE_DIR` | `str` | `CONFIG_DIR/cache` | Directory for model lists, scrape caches, and usage logs [g4f/config.py:45-62](). |
| `G4F_DIR` | `str` | `~/.g4f/workspace` | Workspace directory used by MCP tools and provider loaders [example.env:12-14](). |

Sources: [g4f/config.py:35-116](), [example.env:4-18]()

### Gateway and Domain Routing Variables
The API server supports host-based routing for containerized sandbox applications and local proxy gateways (such as Ollama and OmniRoute).

| Variable | Default | Description |
| :--- | :--- | :--- |
| `G4F_DOMAIN_ROUTER` | `1` | Enables or disables the host-based domain router middleware [g4f/api/domain_router.py:65-72](). |
| `G4F_DOMAIN_SUFFIX` | `g4f.local` | Domain suffix for sandbox host mapping [g4f/api/domain_router.py:57-62](). |
| `G4F_DOMAIN_AUTOSTART` | `1` | Automatically installs/starts sandbox apps on-demand via `sandbox-cli` [g4f/api/domain_router.py:25-27](). |
| `OMNIROUTE_BASE_URL` | `None` | Base URL for the local OmniRoute gateway proxy [example.env:20-24](). |
| `OLLAMA_HOST` | `localhost:11434` | Host/URL for the local Ollama instance [g4f/api/domain_router.py:92-111](). |

Sources: [g4f/api/domain_router.py:57-111](), [g4f/api/local_gateway_proxy.py:83-109](), [example.env:20-43]()

### Provider-Specific API Keys
Many backend integrations look up dedicated API keys from the execution environment.

| Variable | Target Provider / Service |
| :--- | :--- |
| `HUGGINGFACE_API_KEY` | HuggingFace Inference API [example.env:45]() |
| `POLLINATIONS_API_KEY` | Pollinations AI [example.env:46]() |
| `GEMINI_API_KEY` | Google Gemini API [example.env:47]() |
| `TOGETHER_API_KEY` | Together AI [example.env:48]() |
| `DEEPINFRA_API_KEY` | DeepInfra [example.env:49]() |
| `OPENAI_API_KEY` | OpenAI / OpenaiChat [example.env:50]() |
| `GROQ_API_KEY` | Groq Cloud [example.env:51]() |
| `OPENROUTER_API_KEY` | OpenRouter [example.env:52]() |
| `NVIDIA_API_KEY` | Nvidia NIM [example.env:58]() |

Sources: [example.env:45-59]()

---

## Filesystem and Directory Configuration

The system dynamically determines where to store configuration, cookies, caches, and temporary data based on the host operating system.

### Platform-Specific Directories
The `get_config_dir()` function resolves the appropriate path [g4f/config.py:9-32]():
*   **Windows**: `%APPDATA%\g4f` or `~\AppData\Roaming\g4f`.
*   **macOS**: `~/Library/Application Support/g4f`.
*   **Linux**: `~/.config/g4f` or fallback to `~/.g4f`.

### Key Path Constants
| Constant | Path Expression | Purpose |
| :--- | :--- | :--- |
| `CONFIG_DIR` | `get_config_dir()` | Root directory for all persistent state [g4f/config.py:40](). |
| `COOKIES_DIR` | `CONFIG_DIR / "cookies"` | Storage for browser cookies and session files [g4f/config.py:41](). |
| `CUSTOM_COOKIES_DIR`| `./har_and_cookies` | Local override directory for HAR and cookie files [g4f/config.py:42](). |
| `CACHE_DIR` | `CONFIG_DIR / "cache"` | Central cache path managed by `get_cache_dir()` [g4f/config.py:43-62](). |

Sources: [g4f/config.py:9-62]()

---

## Command-Line Interface (CLI) Configuration Parameters

When running the API or GUI through the CLI entrypoint (`g4f api`), settings can be passed as command-line flags. These options map directly to runtime AppConfig parameters and uvicorn server configurations [g4f/cli/__init__.py:26-199]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLIArgs["CLI Command Flags"]
    end

    subgraph "Code Entity Space"
        Parser["get_api_parser()"]
        Runner["run_api_args()"]
        AppConfigSet["AppConfig.set_config()"]
    end

    CLIArgs --> Parser
    Parser --> Runner
    Runner --> AppConfigSet
    AppConfigSet --> AppCfg["class AppConfig"]
```

### Key CLI Argument Flags
*   `--bind`: Bind address for the server [g4f/cli/__init__.py:36-39]().
*   `--port` / `-p`: Port number (default: `1337`) [g4f/cli/__init__.py:41-45]().
*   `--model`: Default model for chat completion [g4f/cli/__init__.py:62-65]().
*   `--provider`: Default provider selection [g4f/cli/__init__.py:68-73]().
*   `--media-provider`: Default provider for image generation [g4f/cli/__init__.py:76-80]().
*   `--proxy`: Default HTTP proxy configuration [g4f/cli/__init__.py:82]().
*   `--g4f-api-key`: Authentication key override for the API [g4f/cli/__init__.py:106]().
*   `--timeout`: Request timeout in seconds [g4f/cli/__init__.py:128-132]().
*   `--stream-timeout`: Streaming timeout in seconds [g4f/cli/__init__.py:135-139]().

Sources: [g4f/cli/__init__.py:26-199](), [g4f/config.py:35-37]()

---

# Page: Auto-Update System

# Auto-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose-slim.yml](docker-compose-slim.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-armv7](docker/Dockerfile-armv7)
- [docker/Dockerfile-slim](docker/Dockerfile-slim)
- [docker/supervisor-api.conf](docker/supervisor-api.conf)
- [docker/supervisor.conf](docker/supervisor.conf)
- [docker/update.sh](docker/update.sh)
- [etc/tool/update.py](etc/tool/update.py)
- [g4f/version.py](g4f/version.py)

</details>



## Purpose and Scope

The auto-update system provides a git-based continuous deployment mechanism primarily for Docker environments and a robust version-checking utility across all installation modes. This system synchronizes the local codebase with upstream repository updates, manages runtime version introspection, and supports live updates without container restarts.

Sources: [g4f/version.py:1-209](), [etc/tool/update.py:1-19]()

---

## Overview

The auto-update architecture is structured around two primary subsystems:
1.  **Version Metadata Layer**: Implemented via `VersionUtils` in `[g4f/version.py:103-201]`, handling package introspection, PyPI, GitHub releases, and Git tags.
2.  **Live Update Script**: Implemented via `[etc/tool/update.py:1-20]`, providing automated synchronization via `git` commands when `G4F_LIVE` is active.

| Subsystem | Primary Class / Script | Key File Path |
| :--- | :--- | :--- |
| **Version Introspection** | `VersionUtils` | `[g4f/version.py:103-201]()` |
| **Live Code Synchronization** | `etc/tool/update.py` | `[etc/tool/update.py:1-19]()` |
| **Container Git Configuration** | `Dockerfile` | `[docker/Dockerfile:13-16]()` |

Sources: [g4f/version.py:103-201](), [etc/tool/update.py:1-19](), [docker/Dockerfile:13-16]()

---

## Version Management and Utilities (`g4f/version.py`)

The `VersionUtils` class inside `[g4f/version.py:103-201]()` manages local version resolution and remote checking against PyPI and GitHub registries.

### Version Detection Hierarchy
`VersionUtils.current_version` evaluates sources in the following priority sequence:
1.  **Debug Override**: Checks `debug.version` [g4f/version.py:117-118]().
2.  **Environment Variable**: Reads `environ.get("G4F_VERSION")` [g4f/version.py:120-122]().
3.  **Package Metadata**: Queries `importlib.metadata.version(PACKAGE_NAME)` [g4f/version.py:125-136]().
4.  **Git Inspection**: Calls `get_git_version()` to execute `git describe` or inspect `.git/packed-refs` [g4f/version.py:67-100](), [g4f/version.py:138-140]().

### Remote Version Fetching
Remote versions are retrieved with a 5-second default timeout (`REQUEST_TIMEOUT = 5`) [g4f/version.py:14]():
*   `get_pypi_version()` queries `https://pypi.org/pypi/{package_name}/json` [g4f/version.py:18-37]().
*   `get_github_version()` queries `https://api.github.com/repos/{repo}/releases/latest` [g4f/version.py:40-64]().

Title: Version Resolution Flow
```mermaid
graph TD
    subgraph "Version Metadata Space [g4f/version.py]"
        VU["VersionUtils.current_version"] --> Dbg["debug.version"]
        VU --> Env["environ.get('G4F_VERSION')"]
        VU --> Meta["importlib.metadata.version"]
        VU --> Git["get_git_version()"]
        
        LV["VersionUtils.latest_version"] --> PyPI["get_pypi_version()"]
        LV --> GH["get_github_version()"]
    end
    
    Check["VersionUtils.check_version()"] --> VU
    Check --> LV
    Check --> Match{"current_version == latest_version"}
    Match -->|True| UpToDate["Log Up-to-Date"]
    Match -->|False| Outdated["Log Update Available"]
```
Sources: [g4f/version.py:14-201]()

---

## Git-Based Live Updates (`etc/tool/update.py`)

The script `[etc/tool/update.py:1-19]()` performs live code synchronization when explicitly enabled via the environment.

### Execution Flow
1.  The script validates the presence of the `G4F_LIVE` environment variable; if absent, execution terminates [etc/tool/update.py:6-8]().
2.  It invokes `git fetch` and `git reset --hard` to clean the repository state [etc/tool/update.py:9-12]().
3.  It pulls the latest changes via `git pull origin main` [etc/tool/update.py:13-14]().
4.  It captures the updated Git tag via `version.get_git_version()` and writes it to `g4f/debug.py` to persist the runtime version [etc/tool/update.py:15-17]().

### Natural Language to Code Entity Mapping

Title: Live Update Architecture
```mermaid
graph LR
    subgraph "Live Update Execution"
        Env["Environment Var: G4F_LIVE"] --> Script["etc/tool/update.py"]
        Script --> Fetch["subprocess.call(['git', 'fetch'])"]
        Fetch --> Reset["subprocess.call(['git', 'reset', '--hard'])"]
        Reset --> Pull["subprocess.call(['git', 'pull', 'origin', 'main'])"]
        Pull --> Write["Version: g4f/debug.py"]
    end
```
Sources: [etc/tool/update.py:1-19](), [g4f/version.py:67-100]()

---

## Docker Deployment Integration

Docker environments provide underlying system utilities to support versioning and live updates.

### Build Configuration
The container's `[docker/Dockerfile:1-54]()` conditionally installs `git` if `G4F_VERSION` is omitted, allowing the container instance to perform repository synchronization [docker/Dockerfile:13-16](). 

### Process Supervision
The FastAPI application is managed by Supervisor via `[docker/supervisor-api.conf:1-12]()`, ensuring that runtime API processes execute within the updated working directory `directory=/app` [docker/supervisor-api.conf:4]().

Title: Docker Build and Runtime Sequence
```mermaid
sequenceDiagram
    participant DF as "docker/Dockerfile"
    participant SUP as "supervisor-api.conf"
    participant CLI as "g4f/__main__.py"
    
    DF->>DF: "apt-get install git (if G4F_VERSION empty)"
    SUP->>CLI: "python -m g4f api --port 8080 --debug"
    CLI->>CLI: "Initialize VersionUtils"
```
Sources: [docker/Dockerfile:13-16](), [docker/supervisor-api.conf:1-12](), [g4f/version.py:103-201]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-packages.yml](.github/workflows/build-packages.yml)
- [.github/workflows/close-inactive-issues.yml](.github/workflows/close-inactive-issues.yml)
- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [docs/build-workflow.md](docs/build-workflow.md)
- [g4f-go/build/g4f-go-0.1.0-android-arm64.zip](g4f-go/build/g4f-go-0.1.0-android-arm64.zip)
- [g4f-go/build/g4f-go-0.1.0-darwin-amd64.zip](g4f-go/build/g4f-go-0.1.0-darwin-amd64.zip)
- [g4f-go/build/g4f-go-0.1.0-darwin-arm64.zip](g4f-go/build/g4f-go-0.1.0-darwin-arm64.zip)
- [g4f-go/build/g4f-go-0.1.0-linux-amd64.zip](g4f-go/build/g4f-go-0.1.0-linux-amd64.zip)
- [g4f-go/build/g4f-go-0.1.0-linux-arm64.zip](g4f-go/build/g4f-go-0.1.0-linux-arm64.zip)
- [g4f-go/build/g4f-go-0.1.0-windows-amd64.zip](g4f-go/build/g4f-go-0.1.0-windows-amd64.zip)
- [g4f_cli.py](g4f_cli.py)
- [requirements-min.txt](requirements-min.txt)

</details>



This document describes how the `g4f` (GPT4Free) project is packaged and distributed to end users through multiple channels: PyPI (Python Package Index), platform-specific executables via Nuitka and the Go launcher (`g4f-go`), Docker container images, and system package managers including WinGet manifests and Debian packages. The automated build and release pipeline is orchestrated through GitHub Actions workflows [.github/workflows/build-packages.yml:1-14](), [docs/build-workflow.md:1-7]().

---

## Distribution Channels Overview

The `g4f` project maintains several distribution channels, each optimized for specific platforms, dependency constraints, and deployment topologies:

| Distribution Channel | Format | Platforms | Code / Config Target | Use Case |
|---------------------|--------|-----------|----------------------|----------|
| PyPI | Python wheel & source tarball | All platforms (Python 3.10+) | `.github/workflows/publish-to-pypi.yml` | Developers and Python library integration |
| g4f-go | Standalone binary with embedded CPython | Windows, Linux, macOS, FreeBSD | `g4f-go/` build scripts | Portable executable without system Python |
| Nuitka Binaries | Standalone compiled executable | Windows, Linux, macOS | `g4f_cli.py`, `bin/build-nuitka.sh` | Direct execution without Python interpreter |
| Debian Packages | `.deb` installer archive | Ubuntu/Debian (`amd64`, `arm64`, `armhf`) | `bin/build-deb.sh` | Native Debian/Ubuntu system package management |
| Docker Images | Multi-architecture container images | `linux/amd64`, `linux/arm64`, `linux/arm/v7` | `.github/workflows/build-packages.yml` | Containerized server deployments |
| WinGet | Package manifest (`.yaml`) | Windows | `winget/manifests/` | Windows package manager (`winget install g4f`) |

```mermaid
graph TB
    subgraph "Code Entity Space"
        B1[".github/workflows/build-packages.yml"]
        B2[".github/workflows/publish-to-pypi.yml"]
        CLI["g4f_cli.py"]
        Req["requirements-min.txt"]
    end
    
    subgraph "Natural Language Space"
        PyPI["PyPI Package Distribution"]
        GoBin["g4f-go Standalone Binary"]
        NuitkaExec["Nuitka Executables"]
        WinGet["WinGet Manifests"]
    end
    
    B2 --> PyPI
    B1 --> GoBin
    CLI --> NuitkaExec
    Req --> PyPI
    B1 --> WinGet
```

**Sources:** [.github/workflows/build-packages.yml:1-171](), [.github/workflows/publish-to-pypi.yml:1-51](), [g4f_cli.py:1-14](), [requirements-min.txt:1-5](), [docs/build-workflow.md:1-18]()

---

## Build Pipeline Architecture

The build process is defined in `.github/workflows/build-packages.yml`, which triggers upon pushing version tags (`refs/tags/*`) or through manual workflow dispatch [.github/workflows/build-packages.yml:1-13](). 

```mermaid
graph TB
    subgraph "Trigger Space"
        TagPush["Git Tag Push<br/>refs/tags/*"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Job Space"
        Prepare["prepare<br/>.github/workflows/build-packages.yml:15-37"]
        BuildPyPI["build-pypi<br/>.github/workflows/build-packages.yml:43-85"]
        BuildGo["build-g4f-go<br/>.github/workflows/build-packages.yml:90-171"]
        BuildAndroid["build-android<br/>.github/workflows/build-packages.yml:173-207"]
    end
    
    subgraph "Artifact Space"
        Wheel["pypi-wheel<br/>dist/*.whl"]
        Sdist["pypi-sdist<br/>dist/*.tar.gz"]
        GoZips["g4f-go/dist/*.zip"]
    end
    
    TagPush --> Prepare
    Manual --> Prepare
    Prepare --> BuildPyPI
    Prepare --> BuildGo
    Prepare --> BuildAndroid
    
    BuildPyPI --> Wheel
    BuildPyPI --> Sdist
    BuildGo --> GoZips
```

**Sources:** [.github/workflows/build-packages.yml:1-207](), [docs/build-workflow.md:5-34]()

---

## PyPI Package Distribution

The PyPI release pipeline handles generating wheel files and source distributions using the Python `build` module, enforcing PEP 440 version specifications [.github/workflows/publish-to-pypi.yml:19-26](), [docs/build-workflow.md:76-83]().

### Publication Workflow
1. The `build` job checks out the code, installs Python `build`, and builds the binaries into `dist/` [.github/workflows/publish-to-pypi.yml:14-31]().
2. The `publish-to-pypi.yml` workflow uses OpenID Connect (OIDC) via `pypa/gh-action-pypi-publish` to securely authenticate against PyPI without hardcoded API tokens [.github/workflows/publish-to-pypi.yml:33-51]().
3. Minimal dependencies required for core functionality are declared in `requirements-min.txt` (including `requests`, `aiohttp`, `brotli`, `pycryptodome`, and `nest-asyncio2`) [requirements-min.txt:1-5]().

**Sources:** [.github/workflows/publish-to-pypi.yml:1-51](), [requirements-min.txt:1-5](), [docs/build-workflow.md:76-83]()

---

## Executable Compilation with Nuitka and g4f-go

Standalone executables bypass the requirement for a pre-installed Python runtime by bundling the interpreter or compiling code directly into native binaries.

### Nuitka Integration
Nuitka translates Python scripts into C++ extensions and links them into a standalone executable. The compilation relies on `g4f_cli.py` as the primary entry point, which initializes debugging logging before invoking `g4f.cli.main()` [g4f_cli.py:1-14]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        EntryPoint["g4f_cli.py"]
        Debug["g4f.debug.enable_logging()"]
        CLI["g4f.cli.main()"]
    end
    
    EntryPoint --> Debug
    Debug --> CLI
```

**Sources:** [g4f_cli.py:1-14](), [docs/build-workflow.md:60-75]()

### g4f-go Standalone Binary
The `build-g4f-go` workflow compiles a Go-based launcher that embeds a relocatable CPython runtime archive [.github/workflows/build-packages.yml:90-114](). 
- The build job runs `./fetch-python.sh` to download and patch CPython runtimes for target platforms [.github/workflows/build-packages.yml:110-114]().
- It verifies the embedded bundle integrity via `./sync-bundle.sh` before executing cross-compilation across multiple OS and architecture combinations (Windows, Linux, macOS) [.github/workflows/build-packages.yml:115-128]().

**Sources:** [.github/workflows/build-packages.yml:86-171](), [docs/build-workflow.md:10-18]()

---

## Summary of Distribution Artifacts

The automated workflows produce the following release artifacts:

| Artifact Category | Target Path / Pattern | Build Mechanism |
|-------------------|----------------------|-----------------|
| Python Wheel | `dist/*.whl` | `python -m build` (`build-pypi`) [.github/workflows/build-packages.yml:56-79]() |
| Source Tarball | `dist/*.tar.gz` | `python -m build` (`build-pypi`) [.github/workflows/build-packages.yml:80-84]() |
| Go Standalone Archive | `g4f-go/dist/*.zip` | Go cross-compilation (`build-g4f-go`) [.github/workflows/build-packages.yml:124-133]() |
| Android APK | `projects/android/build/` | Gradle build (`build-android`) [.github/workflows/build-packages.yml:193-207]() |

**Sources:** [.github/workflows/build-packages.yml:56-207](), [docs/build-workflow.md:44-56]()

---

# Page: Sandbox Desktop Environment

# Sandbox Desktop Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [bin/start-sandbox-desktop.sh](bin/start-sandbox-desktop.sh)
- [docker/Dockerfile-sandbox-desktop](docker/Dockerfile-sandbox-desktop)
- [docker/docker-compose.sandbox-desktop.yml](docker/docker-compose.sandbox-desktop.yml)
- [docker/g4f-livewall](docker/g4f-livewall)
- [docker/sandbox-entrypoint.sh](docker/sandbox-entrypoint.sh)
- [docker/sandbox-menu/README.md](docker/sandbox-menu/README.md)
- [docker/sandbox-menu/desktop-directories/g4f-sandbox-chat-uis.directory](docker/sandbox-menu/desktop-directories/g4f-sandbox-chat-uis.directory)
- [docker/sandbox-menu/desktop-directories/g4f-sandbox-editors.directory](docker/sandbox-menu/desktop-directories/g4f-sandbox-editors.directory)
- [docker/sandbox-menu/fetch-icons.py](docker/sandbox-menu/fetch-icons.py)
- [docker/sandbox-menu/g4f-sandbox-assistant-ui.desktop](docker/sandbox-menu/g4f-sandbox-assistant-ui.desktop)
- [docker/sandbox-menu/g4f-sandbox-code-server.desktop](docker/sandbox-menu/g4f-sandbox-code-server.desktop)
- [docker/sandbox-menu/g4f-sandbox-cptr.desktop](docker/sandbox-menu/g4f-sandbox-cptr.desktop)
- [docker/sandbox-menu/g4f-sandbox-hosts.desktop](docker/sandbox-menu/g4f-sandbox-hosts.desktop)
- [docker/sandbox-menu/g4f-sandbox-kate.desktop](docker/sandbox-menu/g4f-sandbox-kate.desktop)
- [docker/sandbox-menu/g4f-sandbox-omp.desktop](docker/sandbox-menu/g4f-sandbox-omp.desktop)
- [docker/sandbox-menu/g4f-sandbox-pi-freeflow.desktop](docker/sandbox-menu/g4f-sandbox-pi-freeflow.desktop)
- [docker/sandbox-menu/g4f-sandbox-pi.desktop](docker/sandbox-menu/g4f-sandbox-pi.desktop)
- [docker/sandbox-menu/g4f-sandbox-roomote.desktop](docker/sandbox-menu/g4f-sandbox-roomote.desktop)
- [docker/sandbox-menu/g4f-sandbox-sillytavern.desktop](docker/sandbox-menu/g4f-sandbox-sillytavern.desktop)
- [docker/sandbox-menu/g4f-sandbox-urls.desktop](docker/sandbox-menu/g4f-sandbox-urls.desktop)
- [docker/sandbox-menu/g4f-sandbox-wallpaper.desktop](docker/sandbox-menu/g4f-sandbox-wallpaper.desktop)
- [docker/sandbox-menu/patch-xfce-menu.py](docker/sandbox-menu/patch-xfce-menu.py)
- [docker/sandbox-menu/sandbox-cli.sh](docker/sandbox-menu/sandbox-cli.sh)
- [etc/unittest/main.py](etc/unittest/main.py)

</details>



The Sandbox Desktop Environment provides a containerized, full-featured Xfce desktop stack running alongside the `g4f` API server inside a single Docker container [docker/Dockerfile-sandbox-desktop:1-18](). It packages TigerVNC, Xfce window management components, a Node.js runtime, an on-demand tool installation CLI (`sandbox-cli`), and custom browser-based noVNC integration (`g4f/api/vnc_relay`), allowing users and coding agents to interact with a headed browser and terminal workspace directly via web browser or VNC client [docker/Dockerfile-sandbox-desktop:1-15](), [docker/sandbox-entrypoint.sh:1-16]().

---

## 1. Container Build & Architecture (`Dockerfile-sandbox-desktop`)

The image uses a multi-stage Docker build process to keep final container size minimal while incorporating required runtimes without relying on host-side compilation tools [docker/Dockerfile-sandbox-desktop:1-18]().

```mermaid
graph TD
    subgraph "Natural Language Space: Build Stages"
        A["Go Builder Stage"] -->|Compile source| B["g4f-go Binary"]
        C["Node dist Stage"] -->|Extract runtime| D["Node.js 24 & npm"]
        E["Base Image (Debian Trixie)"] -->|Install APT pkgs| F["TigerVNC & Xfce Stack"]
        B --> G["Final Image: g4f-sandbox:desktop"]
        D --> G
        F --> G
    end

    subgraph "Code Entity Space"
        G["docker/Dockerfile-sandbox-desktop"]
        B -->|GOBUILDER| H["golang:1.25-bookworm"]
        D -->|NODEIMAGE| I["node:24-bookworm-slim"]
        F -->|SANDBOX_BASE| J["debian:trixie-slim"]
    end

    style G fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docker/Dockerfile-sandbox-desktop:1-135]()*

The multi-stage design consists of:
- **`g4f-go-builder`**: Compiles the `g4f-go` launcher from source (`g4f-go/go.mod`, `g4f-go/go.sum`) targeting the host architecture with CGO disabled (`CGO_ENABLED=0`) [docker/Dockerfile-sandbox-desktop:33-45]().
- **`node-dist`**: Staging container for the official Node.js 24 runtime and npm binaries [docker/Dockerfile-sandbox-desktop:47-54]().
- **Final Sandbox Image (`debian:trixie-slim`)**: Combines the compiled binaries, system utilities (`jq`, `git`, `curl`, `tmux`), and the Xfce display stack (`tigervnc-standalone-server`, `xfce4-panel`, `xfwm4`, `xfdesktop4`, `xfce4-settings`, `xfce4-terminal`) [docker/Dockerfile-sandbox-desktop:59-117](). Additionally, it pulls pinned `noVNC` client assets (`v1.6.0`) directly from GitHub release archives [docker/Dockerfile-sandbox-desktop:119-134]().

---

## 2. Container Initialization & Entrypoint (`sandbox-entrypoint.sh`)

Container bootstrap logic is governed by `docker/sandbox-entrypoint.sh`, which configures runtime necessities and launches the desktop environment before executing the container payload [docker/sandbox-entrypoint.sh:1-16]().

```mermaid
graph TD
    subgraph "Natural Language Space: Initialization"
        S1["Container Start"] --> S2["Fix /etc/machine-id & System Bus"]
        S2 --> S3["Populate /etc/hosts via domain_router.py"]
        S3 --> S4["Clean Stale X11 Locks & Sockets"]
        S4 --> S5["Launch Xvnc & Xfce Window Manager"]
        S5 --> S6["Launch g4f-livewall (Optional)"]
        S6 --> S7["Exec Container Payload"]
    end

    subgraph "Code Entity Space"
        S1 -->|"docker/sandbox-entrypoint.sh"| S2
        S3 -->|"g4f.api.domain_router"| H["hosts_entries()"]
        S5 -->|"Xvnc & xfwm4"| D["DISPLAY=:0"]
        S6 -->|"g4f-livewall"| W["/usr/local/bin/g4f-livewall"]
    end

    style S1 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docker/sandbox-entrypoint.sh:1-113]()*

Key responsibilities of the entrypoint script include:
- **System Preparation**: Ensures `/etc/machine-id` is populated for Chrome session state and starts a system `dbus-daemon` [docker/sandbox-entrypoint.sh:19-37]().
- **Domain Routing**: Executes a Python snippet loading `g4f.api.domain_router` to seed `/etc/hosts` with sandbox application domain mappings (`<app>.g4f.local`) [docker/sandbox-entrypoint.sh:39-58]().
- **X11 Lock Cleanup**: Removes stale lock files (`/tmp/.X0-lock`) from previous container restarts before spawning `Xvnc` [docker/sandbox-entrypoint.sh:60-86]().
- **Desktop Stack Launch**: Spawns `xfsettingsd`, `xfwm4`, `xfce4-panel`, and `xfdesktop` as the unprivileged `pn` user, along with an optional animated ANSI terminal wallpaper (`g4f-livewall`) [docker/sandbox-entrypoint.sh:68-108]().

---

## 3. Desktop Menu & XFCE Customization

The Xfce application menu is structured to organize developer tools, coding agents, chat UIs, and local AI engines into distinct top-level categories rather than a single flat development directory [docker/sandbox-menu/README.md:1-11]().

| Menu Category | Tool ID Examples | Install Mechanism | Executable Binary |
| :--- | :--- | :--- | :--- |
| **Browsers** | `chrome`, `lightpanda` | Google Chrome `.deb` / `g4f-go` | `start-browser` / `g4f-go` |
| **Coding Agents** | `opencode`, `pi`, `claude-code`, `aider` | Vendor install script / npm / pip | `opencode`, `pi`, `claude`, `aider` |
| **Gateways** | `omniroute`, `litellm`, `proxy` | npm / pip / mitmproxy | `omniroute`, `litellm`, `mitmproxy` |
| **Local AI** | `ollama`, `llamacpp`, `jan` | Vendor script / GitHub tarball / AppImage | `ollama`, `llama-server`, `jan` |
| **Chat UIs** | `librechat`, `lobechat`, `sillytavern` | Git clone & npm install | `node`, `lobechat` |
| **Editors** | `code-server`, `kate` | Coder script / Debian apt | `code-server`, `kate` |
| **Assistants** | `openclaw`, `fabric`, `gptme` | Vendor script / pip | `openclaw`, `fabric`, `gptme` |

*Sources: [docker/sandbox-menu/README.md:37-98]*

Menu integration is handled automatically during image building via two companion Python scripts:
- **`docker/sandbox-menu/patch-xfce-menu.py`**: Injects custom XML menu entries (`<Menu>` tags with categories such as `X-G4F-Agent`, `X-G4F-Browser`, `X-G4F-ChatUI`) into `/etc/xdg/menus/xfce-applications.menu` right before `<DefaultMergeDirs/>` [docker/sandbox-menu/patch-xfce-menu.py:1-137]().
- **`docker/sandbox-menu/fetch-icons.py`**: Dynamically fetches vendor favicons or vector assets to populate high-resolution icons (`g4f-sandbox-<tool>.png`/`.svg`) under `/usr/share/icons/hicolor` [docker/sandbox-menu/fetch-icons.py:1-54]().

---

## 4. Sandbox CLI & On-Demand Installation (`sandbox-cli.sh`)

To preserve container image footprint, tools are not fully preinstalled. Instead, clicking an entry in the Xfce menu launches `xfce4-terminal` executing `sandbox-cli <tool>` [docker/sandbox-menu/README.md:12-33](), [docker/sandbox-menu/sandbox-cli.sh:1-26]().

```mermaid
graph TD
    subgraph "Natural Language Space: Lazy CLI Installation"
        CLI_START["User Clicks Menu Entry"] --> CLI_EXEC["xfce4-terminal runs sandbox-cli <tool>"]
        CLI_EXEC --> CHECK_BIN{"Binary Exists on PATH?"}
        CHECK_BIN -->|Yes| RUN_TOOL["Launch Tool Process"]
        CHECK_BIN -->|No| RUN_INSTALL["Fetch & Execute Vendor Install Script / npm / pip"]
        RUN_INSTALL --> ADD_PATH["Export ~/.local/bin and Vendor Paths"]
        ADD_PATH --> RUN_TOOL
    end

    subgraph "Code Entity Space"
        CLI_EXEC -->|"docker/sandbox-menu/sandbox-cli.sh"| CHECK_BIN
        RUN_INSTALL -->|"Installer URLs"| OPENC[OPENCODE_INSTALLER]
        RUN_INSTALL -->|"npm / pip"| NPM_INS[npm install / pip install]
    end

    style CLI_START fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docker/sandbox-menu/sandbox-cli.sh:1-35]()*

The `sandbox-cli.sh` script manages tool execution paths:
- **PATH Augmentation**: Automatically injects vendor binary directories (`~/.local/bin`, `~/.opencode/bin`, `~/.openclaw/bin`, `~/.kimi-code/bin`, `~/.qoder/bin`, `~/.lmstudio/bin`) into `PATH` [docker/sandbox-menu/sandbox-cli.sh:29-35]().
- **First-Click Provisioning**: Evaluates whether the requested binary is present. If missing, it downloads and executes the designated vendor installation script, npm package, or `pip install --user` command on the fly [docker/sandbox-menu/sandbox-cli.sh:1-33]().

---

## 5. Launcher Scripts & Compose Deployment

The sandbox desktop can be spun up using the helper shell script `bin/start-sandbox-desktop.sh` or through Docker Compose using `docker/docker-compose.sandbox-desktop.yml` [bin/start-sandbox-desktop.sh:1-35](), [docker/docker-compose.sandbox-desktop.yml:1-14]().

- **`bin/start-sandbox-desktop.sh`**: Provides command-line abstractions for starting, stopping, checking status, opening an interactive shell, or viewing container logs (`./bin/start-sandbox-desktop.sh -d`, `--build`, `--pull`) [bin/start-sandbox-desktop.sh:50-80]().
- **`docker/docker-compose.sandbox-desktop.yml`**: Defines the `sandbox-desktop` service mapping container ports for the `g4f` API server and noVNC web interface (`8080:8080`), direct VNC (`5900:5900`), and `code-server` (`8602:8602`) [docker/docker-compose.sandbox-desktop.yml:1-30](). Volume mounts map the repository root into `/app/gpt4free` for live development [docker/docker-compose.sandbox-desktop.yml:26-27]().

Sources:
- `docker/Dockerfile-sandbox-desktop`
- `docker/sandbox-entrypoint.sh`
- `docker/sandbox-menu/README.md`
- `docker/sandbox-menu/sandbox-cli.sh`
- `docker/sandbox-menu/fetch-icons.py`
- `docker/sandbox-menu/patch-xfce-menu.py`
- `bin/start-sandbox-desktop.sh`
- `docker/docker-compose.sandbox-desktop.yml`

---

# Page: Companion Projects & Platform Integrations

# Companion Projects & Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/test_lightpanda.py](etc/unittest/test_lightpanda.py)
- [g4f-go/README.md](g4f-go/README.md)
- [g4f-go/bundle.go](g4f-go/bundle.go)
- [g4f-go/go.mod](g4f-go/go.mod)
- [g4f-go/turn.go](g4f-go/turn.go)
- [g4f-go/turn_test.go](g4f-go/turn_test.go)
- [g4f-go/version.go](g4f-go/version.go)
- [g4f/providers.json](g4f/providers.json)
- [projects/discord-bot/.env.example](projects/discord-bot/.env.example)
- [projects/discord-bot/README.md](projects/discord-bot/README.md)
- [projects/discord-bot/bot.py](projects/discord-bot/bot.py)
- [projects/discord-bot/live_feed.py](projects/discord-bot/live_feed.py)

</details>



## Purpose and Scope

The `gpt4free` (g4f) ecosystem extends beyond a core Python library and HTTP API server [g4f-go/README.md:1-7] into a suite of standalone companion projects and platform integrations. These satellite projects facilitate native cross-platform execution, mobile wrappers, browser-based relay systems, chat platform bots, and WebRTC streaming tools. 

This page provides a high-level architectural overview of these companion projects. For deep technical details, implementation specifics, and configuration guides, refer to the individual child sections below:
- **[g4f-go Launcher](#13.1)** — Standalone Go binary, runtime bootstrapping, embedded Python management [g4f-go/README.md:1-31].
- **[Android App](#13.2)** — Chaquopy-based Android wrapper and WebView CDP integration.
- **[Browser Extension](#13.3)** — Side panel UI and background service worker for CDP relay.
- **[Discord Bot](#13.4)** — Discord bot implementation with MCP tool-calling and live feed [projects/discord-bot/bot.py:1-17].
- **[Remote Desktop](#13.5)** — WebRTC remote desktop, input bridging, and embedded STUN/TURN server [g4f-go/turn.go:1-10].

---

```mermaid
graph TD
    subgraph "Companion Ecosystem"
        GoLauncher["g4f-go Launcher\n(g4f-go/README.md)"]
        AndroidApp["Android App\n(Chaquopy Wrapper)"]
        BrowserExt["Browser Extension\n(CDP Relay)"]
        DiscordBot["Discord Bot\n(projects/discord-bot/bot.py)"]
        RemoteDesk["Remote Desktop\n(g4f-go/turn.go)"]
    end

    subgraph "Core GPT4Free Engine"
        Client["g4f.client\n(ClientFactory)"]
        APIServer["HTTP API Server\n(FastAPI / Flask)"]
        MCPServer["MCP Tool Manager\n(mcp_tools.py)"]
    end

    GoLauncher -->|Bootstraps & Runs| APIServer
    AndroidApp -->|Embeds Python & WebView| Client
    BrowserExt -->|Relays CDP Commands| APIServer
    DiscordBot -->|Uses AsyncClient & MCP| Client
    DiscordBot -->|Polls logs & members| APIServer
    RemoteDesk -->|Relays WebRTC via TURN| GoLauncher
```
*Figure 1: High-level architecture bridging companion projects to core GPT4Free entities.*

Sources: `g4f-go/README.md:1-31`, `projects/discord-bot/bot.py:1-102`, `g4f-go/turn.go:1-10`

---

## 13.1 g4f-go Launcher

The `g4f-go` utility is a lightweight Go standalone binary designed to launch `gpt4free` without requiring a pre-installed system Python runtime [g4f-go/README.md:1-7]. It manages platform-specific CPython bootstrapping, downloads and verifies runtimes on first execution [g4f-go/README.md:17-28], caches interpreter packages in user configuration directories, and exposes subcommands for running the API server, CLI clients, web GUI, and embedded infrastructure services [g4f-go/README.md:55-73].

Additionally, `g4f-go` bundles Python modules (such as `remote_desktop`) directly via `go:embed` [g4f-go/bundle.go:14-25], automatically resolves module dependencies [g4f-go/bundle.go:36-38], and embeds a high-performance STUN/TURN server using `pion/turn` to support WebRTC NAT traversal [g4f-go/turn.go:1-10].

For details, see [g4f-go Launcher](#13.1).

Sources: `g4f-go/README.md:1-73`, `g4f-go/bundle.go:14-38`, `g4f-go/turn.go:1-10`

---

## 13.2 Android App

The Android companion application wraps the core `gpt4free` capabilities inside a native mobile package. By employing Chaquopy to embed a Python execution environment directly within the Android APK, the app executes client requests locally or bridges them to remote instances. It integrates a customized WebView combined with Chrome DevTools Protocol (CDP) and proxy handlers to manage authentication flows, token capture, and provider interactions seamlessly on mobile hardware.

For details, see [Android App](#13.2).

Sources: `g4f-go/README.md:32-37`

---

## 13.3 Browser Extension

The browser extension provides a side panel user interface and a background service worker designed to bridge browser sessions directly with the local `g4f` API server. It captures session cookies, intercepts web requests, and leverages a Chrome DevTools Protocol (CDP) relay to authenticate against guarded AI service providers without manual HAR file extraction or cookie export steps.

For details, see [Browser Extension](#13.3).

Sources: `g4f-go/README.md:99-137`

---

## 13.4 Discord Bot

The Discord bot project (`projects/discord-bot/bot.py`) enables Discord servers to interact with AI models through slash commands such as `/ask` and `/chat` without requiring user API keys [projects/discord-bot/README.md:1-3]. It features per-user history management [projects/discord-bot/bot.py:103-104], in-place streaming edits for typing feedback [projects/discord-bot/README.md:13], and an autonomous MCP (Model Context Protocol) tool-calling loop where models execute web searches, scrapers, and image generation tasks [projects/discord-bot/bot.py:10-12].

The companion `LiveFeed` module (`projects/discord-bot/live_feed.py`) polls the API request logs and member events, pushing real-time activity embeddings—such as image thumbnails, tool executions, heavy token completions, server errors, and new user registrations—directly to a configured Discord channel [projects/discord-bot/live_feed.py:1-27].

For details, see [Discord Bot](#13.4).

---

```mermaid
graph TD
    subgraph "Discord Bot Subsystem"
        DiscordUser["Discord User\n(/ask or /chat)"] -->|Triggers command| BotScript["Bot Service\n(projects/discord-bot/bot.py)"]
        BotScript -->|Invokes AsyncClient| G4FClient["g4f.client.AsyncClient\n(ClientFactory)"]
        BotScript -->|Executes tools| MCPManager["MCPToolManager\n(mcp_tools.py)"]
        
        LiveFeedCog["LiveFeed Cog\n(projects/discord-bot/live_feed.py)"] -->|Polls logs & metrics| APIServer["g4f HTTP API Server\n(API_BASE/api/logs)"]
        LiveFeedCog -->|Posts embeds| DiscordChannel["Discord Channel\n(G4F_LIVE_FEED_CHANNEL)"]
    end
```
*Figure 2: Workflow linking Discord interactions and the LiveFeed telemetry loop.*

Sources: `projects/discord-bot/bot.py:1-102`, `projects/discord-bot/live_feed.py:1-27`, `projects/discord-bot/README.md:1-160`

---

## 13.5 Remote Desktop

The Remote Desktop companion project provides WebRTC-based screen streaming and remote control capabilities, packaged as a bundled Python module (`remote_desktop`) within the `g4f-go` binary [g4f-go/bundle.go:18-38]. It includes host and viewer JavaScript components, an input event bridge using libraries like `pynput` [g4f-go/bundle.go:36-38], and TURN REST API credential generation (`turn_credentials()`) that interoperates with the embedded Go STUN/TURN server (`g4f-go turn`) to bypass strict firewalls and NAT barriers [g4f-go/turn.go:1-10].

For details, see [Remote Desktop](#13.5).

Sources: `g4f-go/bundle.go:14-38`, `g4f-go/turn.go:1-10`

---

# Page: g4f-go Launcher

# g4f-go Launcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/test_lightpanda.py](etc/unittest/test_lightpanda.py)
- [g4f-go/Makefile](g4f-go/Makefile)
- [g4f-go/README.md](g4f-go/README.md)
- [g4f-go/build-all.sh](g4f-go/build-all.sh)
- [g4f-go/bundle.go](g4f-go/bundle.go)
- [g4f-go/bundle/remote_desktop/app.py](g4f-go/bundle/remote_desktop/app.py)
- [g4f-go/bundle/web/sw.js](g4f-go/bundle/web/sw.js)
- [g4f-go/bundle/web/view.html](g4f-go/bundle/web/view.html)
- [g4f-go/download.go](g4f-go/download.go)
- [g4f-go/fetch-python.sh](g4f-go/fetch-python.sh)
- [g4f-go/go.mod](g4f-go/go.mod)
- [g4f-go/main.go](g4f-go/main.go)
- [g4f-go/process.go](g4f-go/process.go)
- [g4f-go/runtime.go](g4f-go/runtime.go)
- [g4f-go/turn.go](g4f-go/turn.go)
- [g4f-go/turn_test.go](g4f-go/turn_test.go)
- [g4f-go/version.go](g4f-go/version.go)
- [g4f/Provider/audio/OpenAIFM.py](g4f/Provider/audio/OpenAIFM.py)
- [g4f/Provider/needs_auth/Airforce.py](g4f/Provider/needs_auth/Airforce.py)
- [g4f/providers.json](g4f/providers.json)
- [projects/remote-desktop/remote_desktop/app.py](projects/remote-desktop/remote_desktop/app.py)

</details>



The `g4f-go` binary is a self-contained Go standalone launcher designed for the `gpt4free` ecosystem [g4f-go/README.md:1-3](). It eliminates the requirement for a pre-installed system Python environment by dynamically bootstrapping a localized CPython runtime, managing isolated execution processes, handling embedded Python modules (such as the remote desktop server), coordinating headless browser automation (Lightpanda), and providing built-in STUN/TURN support for peer-to-peer media transport.

---

## Runtime Bootstrapping & Manifest Resolution

The launcher operates without baking a full Python interpreter directly into the compiled binary footprint. Instead, it embeds a lightweight manifest (`runtime.json`) that pins the remote CPython archive URLs, file sizes, and SHA-256 hashes for each supported operating system and CPU architecture [g4f-go/README.md:17-18]().

When invoked, `g4f-go` determines the target installation directory using `installDir()` [g4f-go/runtime.go:31-46](), which defaults to `~/.g4f/python-embed` (or respects `$G4F_CONFIG_DIR/python-embed`). If the runtime is absent, `downloadRuntime()` fetches the archive with live progress reporting through `copyWithProgress()` and `progressLine()` [g4f-go/download.go:83-151](), verifies its cryptographic integrity via `verifyRuntime()` [g4f-go/download.go:154-173](), and unpacks it using zip-slip protected extraction routines [g4f-go/process.go:96-166]().

```mermaid
graph TD
    A["runMain()"] --> B["ensureRuntime()"]
    B --> C["runtimeManifestKey()"]
    C --> D["runtimeSpecForHost()"]
    D --> E["downloadRuntime()"]
    E --> F["verifyRuntime()"]
    F --> G["extractZip()"]
    G --> H["installG4F()"]

    sub5["Sources: g4f-go/main.go, g4f-go/runtime.go, g4f-go/download.go, g4f-go/process.go"]
    style sub5 fill:none,stroke:none
```
*Sources: [g4f-go/main.go:52-88](), [g4f-go/runtime.go:31-162](), [g4f-go/download.go:39-173](), [g4f-go/process.go:96-166]()*

---

## Process Management & Python Isolation

To guarantee runtime isolation, `g4f-go` prevents pollution from user-level Python packages and system paths. On Unix platforms, it writes a custom shell wrapper script (`pythonLauncher`) adjacent to the binary [g4f-go/process.go:16-29]() that exports strict environment constraints:
* `PYTHONHOME`: Pinned to the downloaded runtime root.
* `PYTHONNOUSERSITE=1`: Disables the user site-packages directory.
* `PYTHONDONTWRITEBYTECODE=1`: Suppresses `.pyc` cache file generation.
* `PYTHONUTF8=1`: Enforces UTF-8 I/O encoding.

Subprocesses are spawned via `runPython()` [g4f-go/process.go:33-50](), which manages signal propagation (such as `SIGINT` / Ctrl-C handling) and maps exit codes. The interpreter binary is resolved dynamically by `pythonExecutable()` [g4f-go/process.go:176-193](), inspecting `python-home/bin/python` on Unix or `python.exe` on Windows.

```mermaid
graph TD
    A["CLI Command"] --> B["runPython()"]
    B --> C["exec.CommandContext()"]
    C --> D["mergeEnv()"]
    D --> E["pythonExecutable()"]
    E --> F["Downloaded CPython Binary"]

    sub6["Sources: g4f-go/process.go"]
    style sub6 fill:none,stroke:none
```
*Sources: [g4f-go/process.go:33-193]()*

---

## Embedded Python Bundles & Modules

The binary embeds standalone Python application packages using Go's `go:embed all:bundle` directive [g4f-go/bundle.go:24-25](). These embedded assets (such as the `remote_desktop` project) mirror the repository hierarchy [g4f-go/bundle.go:14-16]().

When a bundled module is invoked via `g4f-go -m <module>` [g4f-go/main.go:100-103](), the launcher executes the following synchronization pipeline:
1. Compares the active `BundleRevision` string against the on-disk marker file managed by `ensureBundle()` [g4f-go/bundle.go:79-99]().
2. Unpacks or refreshes stale files into the runtime directory.
3. Automatically evaluates and installs missing optional Python dependencies defined in `bundledModuleDeps` (e.g., `qrcode`, `pynput`, `evdev-binary`) using `ensureModuleDeps()` [g4f-go/bundle.go:36-38, 154-180]().
4. Prepends the bundle path to `PYTHONPATH` via `bundleEnv()` [g4f-go/bundle.go:130-142]() before invoking `runBundledModule()` [g4f-go/bundle.go:184-204]().

*Sources: [g4f-go/bundle.go:1-204]()*

---

## Browser Integration & TURN Support

### Headless Browser Management
The launcher manages browser automation dependencies required by `gpt4free` for anti-bot bypass and cookie collection. Through commands like `g4f-go browser install` and `g4f-go browser serve` [g4f-go/README.md:109-110](), it provisions and executes builds of [Lightpanda](https://github.com/lightpanda-io/browser), a lightweight Chrome-impersonating headless browser communicating over the Chrome DevTools Protocol (CDP) [g4f-go/README.md:99-106](). When running headless tasks, `g4f-go` can auto-start Lightpanda instances and pass configuration flags [g4f-go/README.md:120-128]() to route scraping requests securely.

### Embedded STUN/TURN Relay
For features like the remote desktop module, `g4f-go` bundles a high-performance STUN/TURN relay server built on the `pion` WebRTC stack (`github.com/pion/turn/v4`) [g4f-go/go.mod:8](). Initiated via `g4f-go turn serve` [g4f-go/main.go:27](), this embedded relay permits NAT traversal and media streaming between peers when direct connections fail, minting REST credentials dynamically via `g4f-go turn credentials` [g4f-go/main.go:29]().

*Sources: [g4f-go/main.go:25-29](), [g4f-go/README.md:99-163](), [g4f-go/go.mod:5-9]()*

---

## Command Line Interface & Version Pinning

The core execution entry point is defined in `runMain()` [g4f-go/main.go:52-178](). It parses top-level operational flags and routes subcommands:

| Command Pattern | Action Performed |
|---|---|
| `g4f-go <args>` | Executes `gpt4free` CLI wrappers inside the managed Python runtime [g4f-go/main.go:19-19](). |
| `g4f-go api --port <p>` | Boots the OpenAI-compatible FastAPI interference server [g4f-go/main.go:22](). |
| `g4f-go gui` | Launches the web graphical user interface [g4f-go/main.go:23](). |
| `g4f-go -m <module>` | Runs a bundled Python package (e.g., `remote_desktop`) [g4f-go/main.go:20, 38-41](). |
| `g4f-go -v <version> <cmd>` | Pins the installed `g4f` Python package version prior to running a subcommand [g4f-go/main.go:33, 63-67](). |
| `g4f-go cache clear` | Purges local model lists and scraper cache structures [g4f-go/main.go:30](). |
| `g4f-go status` | Reports installation paths, runtime readiness, and active version pins [g4f-go/main.go:24, 123-156](). |

Version pinning via `-v <version>` writes a specification record to `.g4f-runtime/.g4f-version`, ensuring subsequent invocations maintain reproducible package versions until `g4f-go -v latest` clears the pin [g4f-go/README.md:88-94]().

*Sources: [g4f-go/main.go:15-178](), [g4f-go/README.md:55-97]*

---

# Page: Android App

# Android App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/files.py](g4f/files.py)
- [g4f/proxy/__init__.py](g4f/proxy/__init__.py)
- [g4f/proxy/constants.py](g4f/proxy/constants.py)
- [projects/android/README.md](projects/android/README.md)
- [projects/android/app/build.gradle](projects/android/app/build.gradle)
- [projects/android/app/src/main/AndroidManifest.xml](projects/android/app/src/main/AndroidManifest.xml)
- [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java](projects/android/app/src/main/java/dev/g4f/android/MainActivity.java)
- [projects/android/app/src/main/python/bootstrap.py](projects/android/app/src/main/python/bootstrap.py)
- [projects/android/app/src/main/res/mipmap-xhdpi/ic_launcher.png](projects/android/app/src/main/res/mipmap-xhdpi/ic_launcher.png)
- [projects/android/gradlew](projects/android/gradlew)
- [projects/android/gradlew.bat](projects/android/gradlew.bat)

</details>



## 1. Purpose and Scope

This page documents section **13.2 Android App** of the `gpt4free` (g4f) repository. The Android companion app packages the python-based `g4f.gui` server inside a native Android wrapper using [Chaquopy](https://chaquo.com/chaquopy). It embeds the Python interpreter, boots an in-process Flask server [projects/android/app/src/main/python/bootstrap.py:18-46](), exposes chat interfaces via a native `WebView`, and implements a browser-automation bridge via Chrome DevTools Protocol (CDP) over a local Unix domain socket [projects/android/README.md:64-75]().

---

## 2. Architecture & Components

The Android wrapper application integrates native Android UI components with an embedded Python runtime environment. 

```
+-----------------------------------------------------------------+
|                    MainActivity (Java)                          |
|  - WebView (Chat GUI UI)                                        |
|  - ValueCallback (File Chooser for Uploads)                     |
|  - AutomationBridge & ClipboardBridge (JS Interfaces)          |
+-----------------------------------------------------------------+
        |                                       |
        v (Chaquopy Bootstrap)                  v (HTTP localhost:1337)
+-------------------------+             +-------------------------+
|    Python 3.12 Runtime  | ----------> | Flask GUI (`g4f.gui`)   |
|  - Pip packages         |             |  - REST / SSE endpoints |
+-------------------------+             +-------------------------+
```

### Sources
- `projects/android/README.md:38-46` [projects/android/README.md:38-46]()
- `projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:36-50` [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:36-50]()

---

## 3. Build Configuration & Gradle Setup

The app is built using Gradle [projects/android/app/build.gradle:1-90](). The build script automatically injects version strings from Git tags or environment variables (`G4F_VERSION`) [projects/android/app/build.gradle:8-16](), configures ABI filters for native libraries [projects/android/app/build.gradle:29-32](), and configures Chaquopy with required Python dependencies [projects/android/app/build.gradle:35-53]().

### Gradle Configuration Table

| Property / Block | Target / Value | Purpose |
| :--- | :--- | :--- |
| `compileSdk` / `targetSdk` | `34` | Modern Android API level compatibility [projects/android/app/build.gradle:20,25]() |
| `minSdk` | `24` | Minimum Android 7.0 (Nougat) support [projects/android/app/build.gradle:24]() |
| `abiFilters` | `arm64-v8a`, `x86_64` | Native library binary targets for Chaquopy [projects/android/app/build.gradle:31]() |
| `chaquopy.pip` | `requests`, `aiohttp`, `flask`, `brotli`, `pillow`, etc. | Embedded Python packages installed at build time [projects/android/app/build.gradle:38-51]() |

### Sources
- `projects/android/app/build.gradle:1-86` [projects/android/app/build.gradle:1-86]()

---

## 4. Python Bootstrap Sequence

When `MainActivity` initializes, it starts the Chaquopy Python platform if not already running [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:77-79](), and delegates server startup to `bootstrap.py` [projects/android/app/src/main/python/bootstrap.py:18-46]().

```
+------------------+     Python.start()      +----------------------+
| MainActivity.java| ----------------------> | AndroidPlatform      |
+------------------+                         +----------------------+
         |                                              |
         | calls bootstrap.main(app_root, port)         v
         +---------------------------------> +----------------------+
                                             | bootstrap.py         |
                                             | - Set env variables  |
                                             | - Import g4f.gui     |
                                             | - Run Flask server   |
                                             +----------------------+
```

### Bootstrap Execution Flow
1. **Environment Setup**: `bootstrap.main()` sets `HOME` to internal app storage and configures environment variables (`G4F_API_HOST`, `G4F_API_PORT`, `G4F_NO_VERSION_CHECK`) [projects/android/app/src/main/python/bootstrap.py:21-31]().
2. **Server Launch**: Imports `g4f.gui`, obtains the application instance (`g4f.gui.get_gui_app()`), and runs the Werkzeug server locally on `127.0.0.1:1337` with threading enabled [projects/android/app/src/main/python/bootstrap.py:38-46]().

### Sources
- `projects/android/app/src/main/python/bootstrap.py:18-46` [projects/android/app/src/main/python/bootstrap.py:18-46]()
- `projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:77-79` [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:77-79]()

---

## 5. WebView Integration, Bridges, and CDP Relay

`MainActivity` configures a master `WebView` instance to host the web GUI, augmented with JavaScript bridges and file/permission handlers [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:81-151]().

### Key WebView Enhancements

- **Clipboard Bridge (`AndroidClipboard`)**: Patches `navigator.clipboard` to interface natively with the Android `ClipboardManager` [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:103,108-110]() and `projects/android/README.md:59-61` [projects/android/README.md:59-61]().
- **File Chooser**: Implements `WebChromeClient.onShowFileChooser` to support image and file uploads from the chat interface [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:128-141]() and `projects/android/README.md:57` [projects/android/README.md:57]().
- **Media Permissions**: Grants microphone and camera permissions dynamically via `onPermissionRequest` [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:143-150]() and `projects/android/README.md:58` [projects/android/README.md:58]().
- **CDP WebViews for Automation**: Providers requiring browser automation (such as Cloudflare challenges) interact via Chrome DevTools Protocol (CDP) [projects/android/README.md:64-67](). Enabling `WebView.setWebContentsDebuggingEnabled(true)` exposes the local abstract Unix domain socket `@webview_devtools_remote_<pid>`, allowing python-side `CDPSession` instances to connect via `aiohttp` Unix connectors [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:84-101]() and `projects/android/README.md:69-72]().

### Sources
- `projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:81-151` [projects/android/app/src/main/java/dev/g4f/android/MainActivity.java:81-151]()
- `projects/android/README.md:55-76` [projects/android/README.md:55-75]()

---

# Page: Browser Extension

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/api/cdp_relay.py](g4f/api/cdp_relay.py)
- [g4f/mcp/browser_dom.py](g4f/mcp/browser_dom.py)
- [projects/browser-extension/README.md](projects/browser-extension/README.md)
- [projects/browser-extension/sidepanel/panel.js](projects/browser-extension/sidepanel/panel.js)

</details>



The browser extension (`projects/browser-extension`) integrates `gpt4free` directly into modern browsers using a Manifest V3 (MV3) architecture. It provides a dual-mode side panel (full embedded web chat vs. native lite chat), quick action context menus, toolbar popups, page context injection, and an optional Chrome DevTools Protocol (CDP) relay that allows a local `g4f` API server to drive the browser as a provider agent.

Sources: `projects/browser-extension/README.md:1-24`

---

## Architecture & Components

The extension consists of a background service worker, a side panel user interface with dual modes, a popup toolbar, options page, and a CDP agent module.

```mermaid
flowchart TB
    subgraph BrowserExtension ["Browser Extension (MV3)"]
        SW["Background Service Worker\n(`background/service-worker.js`)"]
        SP["Side Panel UI\n(`sidepanel/panel.js`)"]
        POP["Toolbar Popup\n(`popup/popup.js`)"]
        CDA["CDP Agent\n(`lib/cdp-agent.js`)"]
        CLI["g4f Client\n(`lib/g4f-client.js`)"]
    end

    subgraph Server ["gpt4free API Server"]
        REL["CDP Relay\n(`g4f/api/cdp_relay.py`)"]
        INF["Inference API\n(`/v1/chat/completions`)"]
    end

    SP -->|"Runtime Message / postMessage"| SW
    POP -->|"Runtime Message"| SW
    SW -->|"Fetch SSE"| INF
    CDA -->|"WebSocket out"| REL
```
Sources: `projects/browser-extension/README.md:54-73`

---

## Side Panel UI & Dual-Mode Operation

The side panel operates in one of two modes managed via `chrome.storage.local`:

1. **Embedded Mode (Default)**: Hosts the full chat application (typically `https://g4f.dev/chat/` or a custom self-hosted server under `/chat/`) inside an `iframe`. Conversations persist locally within the chat's own IndexedDB storage, matching the web experience. A `postMessage` bridge (`g4f-ext:ask` / `g4f-chat:ready`) handles quick actions and handoffs [projects/browser-extension/sidepanel/panel.js:1-12,30-44]().
2. **Native Lite Mode**: A lightweight built-in chat interface backed by `chrome.storage.local` with a conversation history drawer. It features Markdown rendering, image generation (`/img`), and streaming responses over background runtime ports (`g4f:<streamId>`) [projects/browser-extension/README.md:41-53]().

Sources: `projects/browser-extension/sidepanel/panel.js:1-12`, `projects/browser-extension/README.md:41-53`

---

## Background Service Worker

The background service worker (`background/service-worker.js`) coordinates messaging, context menus, page text extraction via `chrome.scripting`, and streaming communication with the `g4f` API server.

```mermaid
sequenceDiagram
    participant User
    participant Popup as Popup / Side Panel
    participant SW as Service Worker
    participant API as g4f API Server

    User->>Popup: Submit prompt with page context
    Popup->>SW: Send runtime message (ask)
    SW->>API: POST /v1/chat/completions (SSE Stream)
    API-->>SW: Stream chunks (data: ...)
    SW-->>Popup: Port message (g4f:streamId)
    Popup->>User: Render streamed Markdown response
```
Sources: `projects/browser-extension/README.md:75-86`

---

## CDP Relay & Browser-as-Provider Integration

To bridge local `g4f` server execution with the browser extension, `gpt4free` implements a CDP relay module (`g4f/api/cdp_relay.py`) alongside the extension's CDP agent (`lib/cdp-agent.js`).

When enabled in the extension options ("Browser as CDP provider") or by setting `G4F_BROWSER_MODE=extension`, the extension connects outward via WebSocket to the `g4f` API server, executing CDP commands locally via `chrome.debugger` on dedicated automation tabs [g4f/api/cdp_relay.py:1-20]().

```mermaid
sequenceDiagram
    participant G4F as g4f Server (CDP Relay)
    participant Ext as Extension CDP Agent
    participant Browser as Browser Tabs (chrome.debugger)

    Note over G4F,Ext: WebSocket Outbound Connection
    G4F->>Ext: {type: "cdp", id, tabId, method, params}
    Ext->>Browser: chrome.debugger.sendCommand(...)
    Browser-->>Ext: CDP Result / Event
    Ext-->>G4F: {type: "cdp", id, result?, error?}
```
Sources: `g4f/api/cdp_relay.py:1-20`, `projects/browser-extension/README.md:21-22`

---

## File Structure Reference

| Path | Description |
| :--- | :--- |
| `projects/browser-extension/manifest.json` | MV3 manifest declaring permissions, side panel, and commands [projects/browser-extension/README.md:58]() |
| `projects/browser-extension/background/service-worker.js` | Message router, streaming owner, context menus, page extraction [projects/browser-extension/README.md:60]() |
| `projects/browser-extension/sidepanel/panel.js` | Dual-mode side panel controller (embed vs. native lite) [projects/browser-extension/sidepanel/panel.js:1-12]() |
| `projects/browser-extension/lib/g4f-client.js` | Client wrapper for `/v1/models`, `/v1/chat/completions`, and image generation [projects/browser-extension/README.md:64]() |
| `projects/browser-extension/lib/cdp-agent.js` | Optional browser-as-provider debugger bridge [projects/browser-extension/README.md:65]() |
| `g4f/api/cdp_relay.py` | FastAPI relay server exposing browser extension agents as a CDP endpoint [g4f/api/cdp_relay.py:1-20]() |

Sources: `projects/browser-extension/README.md:57-73`, `g4f/api/cdp_relay.py:1-20`

---

# Page: Discord Bot

# Discord Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/discord-bot/.env.example](projects/discord-bot/.env.example)
- [projects/discord-bot/README.md](projects/discord-bot/README.md)
- [projects/discord-bot/bot.py](projects/discord-bot/bot.py)
- [projects/discord-bot/live_feed.py](projects/discord-bot/live_feed.py)

</details>



## Purpose and Scope
This page details the implementation of the `g4f` Discord bot located in `projects/discord-bot/`. The bot integrates `gpt4free` capabilities directly into Discord servers, offering conversational chat, one-shot questions, automated Model Context Protocol (MCP) tool execution, auto-translation, channel-based honeypots, and a real-time live activity feed mirroring system logs and events.

---

## 1. Architecture & Core Initialization

The bot is structured around `discord.py` [projects/discord-bot/bot.py:27-29]() using asynchronous event loops and slash commands (`app_commands`) [projects/discord-bot/bot.py:28](). It initializes an asynchronous g4f client via `ClientFactory` [projects/discord-bot/bot.py:98]() pointing to the `G4FSpace` provider [projects/discord-bot/bot.py:34](), along with an `MCPToolManager` instance for handling extensible tool execution [projects/discord-bot/bot.py:101]().

### Initialization Flow & Component Binding

```mermaid
graph TD
    Env[".env / Environment Variables"] -->|Loads Config| BotPy["projects/discord-bot/bot.py"]
    BotPy -->|Calls| ClientFactory["ClientFactory.create_async_client()"]
    BotPy -->|Initializes| MCPMgr["MCPToolManager(enabled_tools)"]
    BotPy -->|Instantiates| Tree["HoneypotTree(app_commands.CommandTree)"]
    Tree -->|Wraps| Bot["commands.Bot"]
    ClientFactory -->|Returns| AsyncClient["AsyncClient (g4f)"]
    MCPMgr -->|Exposes| Tools["Available MCP Tools"]
```
*Sources: `projects/discord-bot/bot.py`*

The `HoneypotTree` custom command tree intercepts incoming interactions to silently drop and block slash commands if the interaction occurs within designated trap channels (`HONEYPOT_CHANNELS`) [projects/discord-bot/bot.py:116-130]().

---

## 2. Command System & Conversation History

The bot exposes several slash commands and message event handlers:
- `/ask`: Executes a one-shot query without persisting conversation history [projects/discord-bot/README.md:7]().
- `/chat`: Conversational interface maintaining per-user history buffers (`deque` bounded by `G4F_MAX_HISTORY`) [projects/discord-bot/bot.py:103-104](), [projects/discord-bot/README.md:8]().
- `/clear`: Resets the invoking user's conversation history deque [projects/discord-bot/README.md:9]().
- `/model`: Displays the currently active model configuration [projects/discord-bot/README.md:10]().
- `/tools`: Inspects, enables, or disables specific MCP tools at runtime [projects/discord-bot/README.md:11]().

Per-user history isolation is maintained using a default dictionary mapping user IDs to a fixed-size double-ended queue:
```python
histories: Dict[int, Deque[dict]] = defaultdict(lambda: deque(maxlen=MAX_HISTORY))
```
*Sources: `projects/discord-bot/bot.py:104`*

---

## 3. MCP Tool-Calling Loop

When an assistant response requests tool execution (such as `web_search`, `web_scrape`, `image_generation`, or workspace file management tools) [projects/discord-bot/README.md:78-94](), the bot enters an iterative evaluation loop controlled by `G4F_MAX_TOOL_LOOPS` [projects/discord-bot/bot.py:56]().

### Tool-Calling Execution Sequence

```mermaid
graph TD
    User["User Interaction"] -->|Sends Message| Bot["bot.py (Chat Handler)"]
    Bot -->|Calls AsyncClient| G4F["AsyncClient.chat.completions.create()"]
    G4F -->|Returns Response with tool_calls| Parser["live_feed.py / bot.py Tool Parser"]
    Parser -->|Extracts Tool & Args| MCP["MCPToolManager.execute()"]
    MCP -->|Executes Tool| ToolExec["Local/Remote Tool Action"]
    ToolExec -->|Returns Result| Bot
    Bot -->|Appends Result to History| G4F
    G4F -->|Final Answer| Stream["In-Place Message Editing (Streaming)"]
```
*Sources: `projects/discord-bot/bot.py`, `projects/discord-bot/live_feed.py`*

Filesystem, patch, and code execution tools (`python_execute`, `apply_patch`, `file_write`, etc.) are disabled by default for safety and must be explicitly enabled via environment variables or the `/tools` command [projects/discord-bot/README.md:96-106]().

---

## 4. Live Activity Feed (`live_feed.py`)

The `LiveFeed` cog background task polls external endpoints and internal API logs periodically (`G4F_FEED_POLL_INTERVAL`, default 15 seconds) to mirror platform telemetry into a designated Discord channel (`G4F_LIVE_FEED_CHANNEL`) [projects/discord-bot/live_feed.py:17-23]().

### Telemetry & Polling Architecture

```mermaid
graph TD
    TaskLoop["LiveFeed.feed_loop() (tasks.loop)"] -->|Polls Logs| API[_api_logs_source]
    TaskLoop -->|Polls Users| Members["https://auth.g4f.space/members/api/recent-users"]
    TaskLoop -->|Polls Models| Models["https://g4f.space/v1/models"]
    
    API -->|Extracts Events| Classifier["Path & Body Classification"]
    Classifier -->|_is_image_path| ImgEmbed["🖼️ Image Generation Embed"]
    Classifier -->|_extract_tool_calls| ToolEmbed["🔧 Tool Call Embed"]
    Classifier -->|_extract_usage| HeavyEmbed["⚡ Heavy Token Usage Embed"]
    Classifier -->|Status 5xx| ErrEmbed["🚨 Server Error Embed"]
    
    Members -->|Tracks seen usernames| UserEmbed["👋 New User Embed"]
    Models -->|Tracks new IDs| ModelEmbed["🆕 New Model Embed"]
```
*Sources: `projects/discord-bot/live_feed.py`*

### Key Helper Functions in `live_feed.py`
- `_parse_sse_response(body)`: Parses Server-Sent Event streams into structured JSON dictionaries [projects/discord-bot/live_feed.py:98-113]().
- `_extract_usage(usage)`: Normalizes token metrics across OpenAI and Anthropic format variants (`prompt_tokens`, `input_tokens`, `total_tokens`) [projects/discord-bot/live_feed.py:116-125]().
- `_extract_tool_calls(body)`: Accumulates multi-chunk SSE or static dictionary tool invocation arguments (`tool_calls`) [projects/discord-bot/live_feed.py:144-181]().

---

## 5. Configuration & Environment Variables

All configuration is loaded via `python-dotenv` from `.env` [projects/discord-bot/bot.py:30](). Important variables include:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `DISCORD_TOKEN` | *(required)* | Discord application bot token [projects/discord-bot/.env.example:2]() |
| `G4F_MODEL` | `gpt-4o-mini` | Default chat completion model name [projects/discord-bot/.env.example:5]() |
| `G4F_IMAGE_MODEL` | `flux` | Model used for image generation tasks [projects/discord-bot/bot.py:46]() |
| `G4F_MAX_HISTORY` | `12` | Maximum messages stored per user context queue [projects/discord-bot/.env.example:11]() |
| `G4F_LIVE_FEED_CHANNEL` | `0` | Discord channel ID to post live activity feed embeds [projects/discord-bot/bot.py:65]() |
| `G4F_API_BASE` | `http://localhost:8080` | Base URL of the g4f API server for log polling [projects/discord-bot/.env.example:54]() |
| `G4F_ENABLED_TOOLS` | *(safe set)* | Comma-separated MCP tools enabled on startup [projects/discord-bot/.env.example:17-21]() |

*Sources: `projects/discord-bot/.env.example`, `projects/discord-bot/bot.py`*

---

# Page: Remote Desktop

# Remote Desktop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f-go/bundle/remote_desktop/__main__.py](g4f-go/bundle/remote_desktop/__main__.py)
- [projects/remote-desktop/deploy/setup-turn.sh](projects/remote-desktop/deploy/setup-turn.sh)
- [projects/remote-desktop/pytest.ini](projects/remote-desktop/pytest.ini)
- [projects/remote-desktop/remote_desktop/__init__.py](projects/remote-desktop/remote_desktop/__init__.py)
- [projects/remote-desktop/remote_desktop/__main__.py](projects/remote-desktop/remote_desktop/__main__.py)
- [projects/remote-desktop/remote_desktop/config.py](projects/remote-desktop/remote_desktop/config.py)
- [projects/remote-desktop/remote_desktop/input_bridge.py](projects/remote-desktop/remote_desktop/input_bridge.py)
- [projects/remote-desktop/tests/conftest.py](projects/remote-desktop/tests/conftest.py)
- [projects/remote-desktop/tests/test_app.py](projects/remote-desktop/tests/test_app.py)
- [projects/remote-desktop/tests/test_config.py](projects/remote-desktop/tests/test_config.py)
- [projects/remote-desktop/tests/test_input_bridge.py](projects/remote-desktop/tests/test_input_bridge.py)
- [projects/remote-desktop/web/css/app.css](projects/remote-desktop/web/css/app.css)
- [projects/remote-desktop/web/icon.svg](projects/remote-desktop/web/icon.svg)
- [projects/remote-desktop/web/js/host.js](projects/remote-desktop/web/js/host.js)
- [projects/remote-desktop/web/js/viewer.js](projects/remote-desktop/web/js/viewer.js)
- [projects/remote-desktop/web/sw.js](projects/remote-desktop/web/sw.js)
- [projects/remote-desktop/web/view.html](projects/remote-desktop/web/view.html)

</details>



## Purpose and Scope
The Remote Desktop project (`projects/remote-desktop`) is a lightweight, zero-install WebRTC-based remote desktop and screen-sharing system. It allows a host computer to broadcast its desktop display (`navigator.mediaDevices.getDisplayMedia`) to one or more mobile or remote viewers over WebSockets and WebRTC peer-to-peer connections. Additionally, it features a local input bridge powered by `pynput` to replay mouse movements, clicks, scrolls, and keyboard inputs from mobile viewers back onto the host machine.

---

## Architecture & Data Flow

The system consists of a FastAPI backend server acting as both an HTTP static file server and a WebSocket signaling relay, alongside dedicated JavaScript client modules for the host and viewer pages.

### Component-to-Code Mapping

```mermaid
graph TD
    sub0[System Architecture] --> sub1[FastAPI Server]
    sub1 --> sub2[projects/remote-desktop/remote_desktop/app.py]
    sub0 --> sub3[Settings & Config]
    sub3 --> sub4[projects/remote-desktop/remote_desktop/config.py]
    sub0 --> sub5[Input Replay Bridge]
    sub5 --> sub6[projects/remote-desktop/remote_desktop/input_bridge.py]
    sub0 --> sub7[Host Web Client]
    sub7 --> sub8[projects/remote-desktop/web/js/host.js]
    sub0 --> sub9[Viewer Web Client]
    sub9 --> sub10[projects/remote-desktop/web/js/viewer.js]

    sub4 -->|"Settings, turn_credentials()"| sub2
    sub6 -->|"InputBridge.handle()"| sub2
    sub8 -->|"WebSocket Signaling"| sub2
    sub10 -->|"WebSocket Signaling"| sub2

    style sub0 fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: `projects/remote-desktop/remote_desktop/app.py`, `projects/remote-desktop/remote_desktop/config.py`, `projects/remote-desktop/remote_desktop/input_bridge.py`, `projects/remote-desktop/web/js/host.js`, `projects/remote-desktop/web/js/viewer.js`*

---

## WebSocket Signaling and Room Management

Clients establish connection through `/remote_desktop/ws` [projects/remote-desktop/remote_desktop/app.py](). The connection sequence depends on whether the client acts as a `host` or a `viewer`.

```mermaid
sequenceDiagram
    autonumber
    participant Host as host.js
    participant Server as app.py (WebSocket)
    participant Viewer as viewer.js

    Host->>Server: {"type": "hello", "role": "host", "token": "..."}
    Server-->>Host: {"type": "room", "room": "ABC123", "control": null, ...}
    
    Note over Viewer,Server: Viewer joins room
    Viewer->>Server: {"type": "hello", "role": "viewer", "room": "ABC123", "token": "..."}
    Server-->>Viewer: {"type": "joined", "peer": "peer_id", "host": "host_id", "control": "..."}
    Server-->>Host: {"type": "viewer-joined", "peer": "peer_id", "viewers": 1, ...}

    Viewer->>Server: {"type": "signal", "to": "host_id", "data": {"kind": "request"}}
    Server-->>Host: {"type": "signal", "from": "peer_id", "data": {"kind": "request"}}

    Host->>Viewer: WebRTC Offer (via Server signaling relay)
    Viewer->>Host: WebRTC Answer (via Server signaling relay)
    Host-->>Viewer: ICE Candidates (via Server signaling relay)
```
*Sources: `projects/remote-desktop/web/js/host.js`, `projects/remote-desktop/web/js/viewer.js`, `projects/remote-desktop/remote_desktop/app.py`*

---

## Configuration and TURN Deployment

Runtime options are managed via `Settings` in `projects/remote-desktop/remote_desktop/config.py` [projects/remote-desktop/remote_desktop/config.py:59-140](). Environment variables prefixed with `RD_` dictate server behaviors, such as input allowance, maximum viewer caps, and STUN/TURN relay servers.

### TURN REST API Credentials
To allow connections across disparate networks or cellular data plans, coturn or the built-in `g4f-go turn serve` can be configured. `turn_credentials` dynamically computes a time-limited HMAC-SHA1 signature from a shared secret [projects/remote-desktop/remote_desktop/config.py:45-56]():

```python
def turn_credentials(secret: str, ttl: int, now: float | None = None) -> tuple[str, str]:
    expiry = int((time.time() if now is None else now) + ttl)
    username = f"{expiry}:{secrets.token_hex(4)}"
    digest = hmac.new(secret.encode("utf-8"), username.encode("utf-8"), hashlib.sha1).digest()
    return username, base64.b64encode(digest).decode("ascii")
```
*Sources: `projects/remote-desktop/remote_desktop/config.py`*

External TURN installation scripts (`projects/remote-desktop/deploy/setup-turn.sh`) automatically configure `coturn` with auto-detected public and private IP addresses, opening necessary ports (`UDP/TCP 3478`, `TCP 5349`, `UDP 49160-49200`) [projects/remote-desktop/deploy/setup-turn.sh:37-90]().

---

## Input Bridge Execution

When input injection is enabled (`allow_input = True`), the `InputBridge` class processes normalized coordinate movements, mouse clicks, scrolling, and key presses via `pynput` [projects/remote-desktop/remote_desktop/input_bridge.py:113-172]().

```mermaid
graph LR
    A[Viewer Browser Touch/Key Event] -->|WebSocket JSON| B[app.py WebSocket Handler]
    B --> C[InputBridge.handle event]
    C -->|pynput.mouse / pynput.keyboard| D[Host Operating System]

    style A fill:#eee,stroke:#333,stroke-width:1px
    style D fill:#eee,stroke:#333,stroke-width:1px
```
*Sources: `projects/remote-desktop/remote_desktop/input_bridge.py`, `projects/remote-desktop/remote_desktop/app.py`*

---

## Command Line Interface

The package is executable via `python -m remote_desktop` [projects/remote-desktop/remote_desktop/__main__.py:1-82](). Supported parameters include:
* `--host`: Interface to bind (default `0.0.0.0`) [projects/remote-desktop/remote_desktop/__main__.py:20]()
* `--port`: Listening port (default `8765`) [projects/remote-desktop/remote_desktop/__main__.py:21]()
* `--token`: Access restriction token [projects/remote-desktop/remote_desktop/__main__.py:22]()
* `--turn-url` & `--turn-secret`: TURN server integration parameters [projects/remote-desktop/remote_desktop/__main__.py:28-29]()
* `--no-input`: Disables local input replay [projects/remote-desktop/remote_desktop/__main__.py:25]()

---
Sources:
- `projects/remote-desktop/remote_desktop/app.py`
- `projects/remote-desktop/remote_desktop/config.py`
- `projects/remote-desktop/remote_desktop/input_bridge.py`
- `projects/remote-desktop/remote_desktop/__main__.py`
- `projects/remote-desktop/web/js/host.js`
- `projects/remote-desktop/web/js/viewer.js`
- `projects/remote-desktop/deploy/setup-turn.sh`

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [etc/tool/contributers.py](etc/tool/contributers.py)

</details>



This document provides guidance for developers and contributors working on the g4f (GPT4Free) codebase. It covers the contribution workflow, project organization, development setup, testing requirements, and CI/CD processes.

For detailed information on specific development tasks, see:

- [Project Structure](#14.1) — Directory layout, module organization, file naming conventions.
- [Development Setup](#14.2) — Setting up a development environment, dependencies, testing locally.
- [Adding New Providers](#14.3) — Step-by-step guide for implementing new provider integrations.
- [Testing & CI](#14.4) — Unit tests, CI workflows, Copilot AI reviewer, testing providers.
- [Error Handling Patterns](#14.5) — Exception hierarchy, error propagation, retry strategies, debugging.

---

## Contribution Workflow

The g4f project follows a community-driven model where contributors reverse-engineer AI provider interfaces to make them accessible via a unified API.

### Development Lifecycle

```mermaid
graph TB
    Reverse["Reverse Website"] -- "1. Research" --> Unittest["etc/unittest/"]
    Unittest -- "2. Draft" --> Provider["g4f/Provider/"]
    Provider -- "3. Refactor" --> PR["Pull Request"]
    
    subgraph Validation_Process
        Test["python -m etc.unittest"]
        CI["GitHub_Actions_CI"]
        Review["Manual_Code_Review"]
    end
    
    PR --> Test
    Test --> CI
    CI --> Review
    Review --> Merge["Merge"]
```

Sources: [CONTRIBUTING.md:3-8]()

---

## Development Entry Points

The package can be interacted with through several interfaces. Developers should be familiar with how CLI commands and internal tools map to internal Python modules.

### System Mapping: CLI and Tools to Code

```mermaid
graph LR
    subgraph Entry_Points
        CLI["g4f_CLI"] -- "g4f" --> Main["g4f.cli:main"]
        Tray["g4f_Tray"] -- "g4f-tray" --> TrayMain["g4f.tray:_tray_main"]
        MCP["g4f_MCP"] -- "g4f-mcp" --> MCPMain["g4f.mcp.server:main"]
    end
    
    subgraph Code_Entities
        CC["g4f.ChatCompletion"]
        Client["g4f.client.Client"]
        Base["g4f.providers.base_provider.BaseProvider"]
    end
    
    Main --> CC
    CC --> Service["g4f.client.service:get_model_and_provider"]
    Service --> Base
    Client --> CC
```

Sources: [setup.py:124-130](), [g4f/__init__.py:27-28](), [g4f/__init__.py:46-53]()

- **Core Logic**: The `ChatCompletion` class provides the static methods `create` and `create_async` which serve as the primary high-level interface [g4f/__init__.py:65-118]().
- **Service Discovery**: Request preparation relies on `get_model_and_provider` to resolve string aliases to code objects [g4f/__init__.py:46-53]().
- **CLI Entry Points**: The package defines console scripts for the main CLI, a system tray application, and a Model Context Protocol (MCP) server [setup.py:124-130]().

---

## Development Setup

To set up a local development environment, Python 3.10 or higher is recommended [README.md:96](). For full details on environment configuration, see [Development Setup](#14.2).

### Setup Steps
1. **Clone the repository**:
   ```bash
   git clone https://github.com/xtekky/gpt4free.git
   cd gpt4free
   ```
2. **Install Dependencies**:
   - **Full Install**: `pip install -U g4f[all]` installs all optional components including GUI, API, and search tools [setup.py:20-47]().
   - **Developer/Source Install**: `pip install -e .` allows live code changes to be reflected immediately.
3. **Internal Tools**:
   - Use `etc/tool/contributers.py` to update contributor lists [etc/tool/contributers.py:3-8]().
   - Configure logging via `g4f.debug` to assist in provider debugging [g4f/__init__.py:7-24]().

Sources: [README.md:162-165](), [setup.py:20-47](), [etc/tool/contributers.py:3-8]()

---

## Testing and Validation

Testing is mandatory before submitting a Pull Request. Contributors should verify their changes using unit tests and functional checks. For comprehensive testing instructions, refer to [Testing & CI](#14.4).

### Validation Scenarios
| Scenario | Method |
|----------|---------|
| **Unit Tests** | Run scripts in `etc/unittest/` as per contribution guidelines [CONTRIBUTING.md:5](). |
| **Functional Test** | Verify `ChatCompletion.create` with `stream=True` and `stream=False` [g4f/__init__.py:65-90](). |
| **Async Support** | Verify `ChatCompletion.create_async` for non-blocking execution [g4f/__init__.py:92-118](). |
| **Dependency Check** | Ensure new dependencies are added to `setup.py` and `requirements.txt` [setup.py:12-18](), [requirements.txt:1-24](). |

### Manual Verification Code
```python
import g4f

# Test synchronous streaming completion
response = g4f.ChatCompletion.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello"}],
    stream=True,
)

for chunk in response:
    print(chunk, end="", flush=True)
```

Sources: [g4f/__init__.py:65-90](), [CONTRIBUTING.md:5]()

---

## Project Structure Overview

For a detailed breakdown of module organization and directory layouts, see [Project Structure](#14.1).

| Directory / File | Responsibility |
|-----------|----------------|
| `g4f/` | Core package containing models, client, and provider logic [g4f/__init__.py:9-17](). |
| `g4f/providers/` | Implementation of AI service adapters and base classes [g4f/__init__.py:13-14](). |
| `g4f/gui/` | Flask-based backend for the web interface [setup.py:83-88](). |
| `g4f/api/` | FastAPI-based OpenAI-compatible API server [setup.py:82](). |
| `etc/` | Internal development tools, unit tests, and staging area [CONTRIBUTING.md:5-6](). |
| `setup.py` | Package metadata, entry points, and dependency groups [setup.py:111-130](). |

Sources: [g4f/__init__.py:1-17](), [setup.py:82-88](), [setup.py:124-130]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/api-route.md](docs/api-route.md)
- [etc/testing/test_provider_urls.py](etc/testing/test_provider_urls.py)
- [etc/unittest/test_api_route.py](etc/unittest/test_api_route.py)
- [g4f/Provider/extra/APIRoute.py](g4f/Provider/extra/APIRoute.py)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document defines the directory layout, module organization, file naming conventions, and package architecture of the `g4f` (GPT4Free) codebase. It provides a structural map for developers to locate subsystems, understand module dependencies, and trace execution paths across the project.

Sources: [g4f/__init__.py:1-21](), [setup.py:112-123]()

---

## Directory Layout & Module Organization

The project follows a standard Python package architecture centered around the `g4f/` package directory, accompanied by test suites, distribution metadata, and execution entry points.

### Top-Level Directory Architecture

```mermaid
graph TB
    subgraph "Root Workspace"
        Root["root"]
        Setup["setup.py"]
        Req["requirements.txt"]
        Gitignore[".gitignore"]
    end

    subgraph "Main Package: g4f/"
        G4FRoot["g4f/"]
        ClientMod["client/"]
        ApiMod["api/"]
        GuiMod["gui/"]
        ProviderMod["Provider/"]
        ModelsPy["models.py"]
        InitPy["__init__.py"]
        ErrorsPy["errors.py"]
        TypingPy["typing.py"]
    end

    Root --> Setup
    Root --> Req
    Root --> Gitignore
    Root --> G4FRoot

    G4FRoot --> ClientMod
    G4FRoot --> ApiMod
    G4FRoot --> GuiMod
    G4FRoot --> ProviderMod
    G4FRoot --> ModelsPy
    G4FRoot --> InitPy
    G4FRoot --> ErrorsPy
    G4FRoot --> TypingPy

    style Root stroke-dasharray: 5 5
```
Sources: [setup.py:112-123](), [.gitignore:1-20]()

---

## Core Entry Points and Code Entity Space

The execution flow begins through well-defined entry points exposed at the package root `g4f/__init__.py` and through console scripts configured in `setup.py`.

```mermaid
graph LR
    subgraph "Console Scripts setup.py"
        CLI["g4f.cli:main"]
        MCP["g4f.mcp.server:main"]
        Tray["g4f.tray:_tray_main"]
    end

    subgraph "Core API g4f/__init__.py"
        CC["ChatCompletion"]
        ClientCls["Client / AsyncClient"]
        GetModel["get_model_and_provider"]
    end

    subgraph "Resolution Service g4f/client/service.py"
        Service["get_model_and_provider()"]
        Convert["convert_to_provider()"]
    end

    CLI --> CC
    CC --> GetModel
    ClientCls --> GetModel
    GetModel --> Service
    Service --> Convert

    style CLI fill:none
    style CC fill:none
    style Service fill:none
```
Sources: [setup.py:117-123](), [g4f/__init__.py:11-20](), [g4f/client/service.py:35-71]()

### Key Classes and Functions

- `ChatCompletion`: Defined in `g4f/__init__.py` [g4f/__init__.py:29-120](), providing static methods `create()` and `create_async()` for text generation.
- `Client` / `AsyncClient`: Defined in `g4f/client/__init__.py`, exposing an OpenAI-compatible Python client interface.
- `get_model_and_provider()`: Defined in `g4f/client/service.py` [g4f/client/service.py:35-164](), resolving string model identifiers or instances to concrete providers and models.
- `convert_to_provider()`: Defined in `g4f/client/service.py` [g4f/client/service.py:18-32](), mapping provider name strings to implementation classes.

Sources: [g4f/__init__.py:29-120](), [g4f/client/service.py:18-164]()

---

## Provider Organization

Provider modules are placed under `g4f/Provider/` and categorized into subfolders based on functional requirements, such as authenticated services, local backends, and templates.

```mermaid
graph TB
    subgraph "Code Entities: g4f/Provider/"
        ProvRoot["g4f.Provider"]
        NeedsAuth["needs_auth/"]
        Template["template/"]
        Local["local/"]
        Audio["audio/"]
        
        OpenaiTemplateCls["OpenaiTemplate"]
        APIRouteCls["APIRoute"]
        ProviderLoaderCls["ProviderLoader"]
    end

    ProvRoot --> NeedsAuth
    ProvRoot --> Template
    ProvRoot --> Local
    ProvRoot --> Audio

    Template --> OpenaiTemplateCls
    NeedsAuth --> APIRouteCls
    ProvRoot --> ProviderLoaderCls

    style ProvRoot fill:none
    style OpenaiTemplateCls fill:none
```
Sources: [g4f/Provider/extra/APIRoute.py:6-14](), [etc/unittest/test_api_route.py:8-25]()

---

## Package Configuration & Dependency Groups

The package distribution relies on `setup.py` which defines core requirements and optional feature groups (`slim`, `api`, `gui`, `all`, etc.).

| Dependency Group | Target Use Case | Key Packages |
|------------------|-----------------|--------------|
| `INSTALL_REQUIRE` | Core package runtime | `requests`, `aiohttp`, `brotli`, `pycryptodome`, `nest-asyncio2` [setup.py:12-18]() |
| `EXTRA_REQUIRE["all"]` | Full local execution & browser automation | `curl_cffi`, `fastapi`, `uvicorn`, `browser_cookie3`, `pillow`, `PyYAML` [setup.py:20-46]() |
| `EXTRA_REQUIRE["slim"]` | Minimal Docker container deployment | `curl_cffi`, `fastapi`, `flask[async]`, `pypdf2`, `python-docx` [setup.py:47-68]() |
| `EXTRA_REQUIRE["api"]` | Headless REST API server | `fastapi`, `uvicorn`, `websockets`, `python-multipart`, `a2wsgi` [setup.py:74]() |

Sources: [setup.py:12-97]()

---

## Runtime Data Directories

During execution, `g4f` manages persistent state within standard runtime directories (often mounted as Docker volumes):

- `har_and_cookies/`: Caches browser session data, authentication cookies, and HAR capture logs.
- `generated_media/`: Stores output artifacts produced by image, audio, and video generation providers.

Sources: [README.md:116-133](), [.gitignore:3-13]()

---

## File Naming Conventions

- **Provider Modules**: PascalCase naming convention (e.g., `APIRoute.py` [g4f/Provider/extra/APIRoute.py:6](), `OpenaiChat.py`).
- **Core Package Modules**: lowercase snake_case naming convention (e.g., `models.py`, `typing.py`, `errors.py`).
- **Test Modules**: prefixed with `test_` under the `etc/` workspace directory (e.g., `test_api_route.py` [etc/unittest/test_api_route.py:17](), `test_provider_urls.py` [etc/testing/test_provider_urls.py:31]()).

Sources: [g4f/Provider/extra/APIRoute.py:6](), [etc/unittest/test_api_route.py:17](), [etc/testing/test_provider_urls.py:31]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [etc/examples/messages.py](etc/examples/messages.py)
- [etc/examples/messages_stream.py](etc/examples/messages_stream.py)
- [etc/examples/text_completions_demo_async.py](etc/examples/text_completions_demo_async.py)
- [etc/examples/text_completions_demo_sync.py](etc/examples/text_completions_demo_sync.py)
- [etc/examples/text_completions_streaming.py](etc/examples/text_completions_streaming.py)
- [etc/testing/_providers.py](etc/testing/_providers.py)
- [etc/testing/test_all.py](etc/testing/test_all.py)
- [etc/tool/commit.py](etc/tool/commit.py)
- [etc/tool/contributers.py](etc/tool/contributers.py)
- [etc/tool/readme_table.py](etc/tool/readme_table.py)
- [etc/tool/vercel.py](etc/tool/vercel.py)

</details>



This document explains how to set up a local development environment for contributing to the `g4f` (GPT4Free) project. It covers repository cloning, environment configuration, dependency installation, local testing, and maintenance utilities located in `etc/tool/`.

---

## Prerequisites and System Requirements

Developing and running `g4f` requires specific runtime environments and tools.

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | 3.10+ (3.12 recommended) [.github/copilot-instructions.md:10]() | Core runtime environment for the package. |
| Git | Latest [.github/copilot-instructions.md:11]() | Version control and diff parsing for maintenance scripts. |
| pip | Latest [.github/copilot-instructions.md:12]() | Package installation and editable environment setup. |
| Chrome/Chromium | Latest [.github/copilot-instructions.md:10-15]() | Required for browser-automation-based providers and CDPSession execution. |

**Core Dependencies:**
Networking relies on `requests`, `aiohttp`, and `curl_cffi` [.github/copilot-instructions.md:12-13](). Cryptographic primitives are handled via `pycryptodome`, and web search features leverage `ddgs` and `beautifulsoup4`.

Sources: [.github/copilot-instructions.md:1-16]()

---

## Repository Setup & Virtual Environment

### Cloning and Installation

To initialize a local development copy, clone the repository and set up a virtual environment:

```bash
git clone https://github.com/xtekky/gpt4free.git
cd gpt4free

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Dependency Configuration

The project supports minimal and full installation configurations depending on development requirements:

| Configuration | Command | Purpose |
|--------------|---------|---------|
| **Minimal Requirements** | `pip install -r requirements-min.txt` [.github/copilot-instructions.md:12]() | Fast installation (30-60s) for basic API and client features. |
| **Full Requirements** | `pip install -r requirements.txt` [.github/copilot-instructions.md:13]() | Complete set including GUI, media processing, and extra providers. |
| **Editable Installation** | `pip install -e .` [.github/copilot-instructions.md:15]() | Installs the local package in editable mode. |
| **CI Cleanup** | `pip uninstall -y nodriver` [.github/copilot-instructions.md:14]() | Removes browser automation drivers in isolated CI environments. |

Sources: [.github/copilot-instructions.md:7-16]()

---

## Maintenance Scripts (`etc/tool/`)

The repository includes utility and maintenance scripts under `etc/tool/` to automate repository housekeeping, documentation generation, and AI-assisted workflows.

### 1. AI Commit Message Generator (`etc/tool/commit.py`)
`etc/tool/commit.py` inspects staged git changes via `subprocess`, filters sensitive data, and leverages `g4f.client.Client` to generate conventional commit messages [etc/tool/commit.py:1-78](). 
* Key functions: `parse_arguments()` [etc/tool/commit.py:119-158](), `validate_git_repository()` [etc/tool/commit.py:161-188](), `get_git_diff()` [etc/tool/commit.py:191-206]().
* Supports `--repo`, `--model`, `--edit`, and `--no-commit` flags [etc/tool/commit.py:51-58]().

### 2. Provider Table Generator (`etc/tool/readme_table.py`)
`etc/tool/readme_table.py` programmatically tests active providers in `__providers__` using asynchronous chat completions (`ChatCompletion.create_async()`) and outputs markdown tables detailing status, models, image generation support, and authentication requirements [etc/tool/readme_table.py:1-126]().

### 3. Vercel Model Scraper (`etc/tool/vercel.py`)
`etc/tool/vercel.py` fetches the Vercel AI SDK endpoint (`https://sdk.vercel.ai`), extracts model information chunks using regex patterns, evaluates parameter configurations using `quickjs.Context`, and formats model mappings for internal registration [etc/tool/vercel.py:1-102]().

Sources: [etc/tool/commit.py:1-120](), [etc/tool/readme_table.py:1-60](), [etc/tool/vercel.py:1-50]()

---

## Entity Mapping & Code Execution Flow

The following diagrams illustrate how user commands and developer workflows map to underlying Python classes and maintenance modules.

### Entity Mapping: Tools & Client Interface

```mermaid
graph TD
    subgraph "Natural Language Space"
        "CommitReq"["Generate Commit Message"]
        "TableUpdate"["Update Provider README Table"]
        "VercelSync"["Scrape Vercel AI Models"]
    end

    subgraph "Code Entity Space"
        "CommitModule"["etc.tool.commit"]
        "Client"["g4f.client.Client"]
        "ReadmeModule"["etc.tool.readme_table"]
        "ChatCompletion"["g4f.ChatCompletion"]
        "VercelModule"["etc.tool.vercel"]
        "QuickJS"["quickjs.Context"]
    end

    "CommitReq" --> "CommitModule"
    "CommitModule" --> "Client"
    "TableUpdate" --> "ReadmeModule"
    "ReadmeModule" --> "ChatCompletion"
    "VercelSync" --> "VercelModule"
    "VercelModule" --> "QuickJS"
```

Sources: [etc/tool/commit.py:101-103](), [etc/tool/readme_table.py:5-25](), [etc/tool/vercel.py:5-37]()

### Development and Testing Execution Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Pip as "pip / setup.py"
    participant TestSuite as "etc.unittest"
    participant AppServer as "g4f.cli / FastAPI"

    Dev->>Pip: "pip install -e .[all]"
    Pip-->>Dev: "Installs dependencies & package"
    Dev->>TestSuite: "python -m etc.unittest"
    TestSuite-->>Dev: "Executes unit test suite (3-5s)"
    Dev->>AppServer: "python -m g4f --port 8080"
    AppServer-->>Dev: "Starts Interference API & Web GUI"
```

Sources: [.github/copilot-instructions.md:12-27]()

---

## Testing & Local Validation

Before submitting changes, developers must run the test suite and verify basic application health [.github/copilot-instructions.md:112-120]().

1. **Unit Tests:** Run the test suite via `python -m etc.unittest` [.github/copilot-instructions.md:18](). This completes in 3–5 seconds, verifying core routing and response parsing.
2. **Import Validation:** Ensure modules import cleanly:
   ```bash
   python -c "from g4f.client import Client; client = Client(); print('Success')"
   ```
3. **API Server Validation:** Start the FastAPI application and check accessibility [.github/copilot-instructions.md:26]():
   ```bash
   python -m g4f --port 8080
   ```

Sources: [.github/copilot-instructions.md:17-44]()

---

# Page: Adding New Providers

# Adding New Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/testing/test_chat_completion.py](etc/testing/test_chat_completion.py)
- [etc/tool/create_provider.py](etc/tool/create_provider.py)
- [g4f/Provider/base_provider.py](g4f/Provider/base_provider.py)
- [g4f/Provider/helper.py](g4f/Provider/helper.py)
- [g4f/errors.py](g4f/errors.py)
- [g4f/typing.py](g4f/typing.py)

</details>



This document provides a comprehensive guide for implementing new AI provider integrations in the `g4f` project. A "provider" is a class that implements access to a specific AI service (e.g., OpenAI ChatGPT, Google Gemini, Anthropic Claude). This guide covers base class selection, implementation patterns, registration mechanisms, and automation tools.

---

## Automated Provider Creation

The `g4f` project includes a utility script to bootstrap new providers from a cURL command. This is the recommended starting point for reversing website APIs.

### Natural Language to Code Entity Mapping
The following diagram illustrates how user-provided data is transformed into functional code entities within the provider system.

```mermaid
graph LR
    subgraph "Natural Language & Input Space"
        User["User Input"]
        CURL["cURL Command"]
        Name["Provider Name"]
    end

    subgraph "Code Entity Space (etc/tool/create_provider.py)"
        Script["etc/tool/create_provider.py"]
        G4F_Client["g4f.ChatCompletion.create"]
        Template["provider_path (g4f/Provider/{name}.py)"]
        Init["g4f/Provider/__init__.py"]
    end

    User -->|Provides| CURL
    User -->|Provides| Name
    CURL --> Script
    Name --> Script
    Script -->|Generates Prompt| G4F_Client
    G4F_Client -->|Returns Code| Script
    Script -->|Writes| Template
    Script -->|Appends Import| Init
```

The script `etc/tool/create_provider.py` uses the `g4f` library itself to generate the boilerplate code for a new provider based on a network request captured as a cURL command [etc/tool/create_provider.py:104-138](). It utilizes `g4f.ChatCompletion.create` with the default model to process the cURL input into a Python class [etc/tool/create_provider.py:124-132](). The script automatically appends the new provider to the package exports [etc/tool/create_provider.py:139-140]().

Sources: [etc/tool/create_provider.py:1-143]()

---

## Provider Base Class Hierarchy

The `g4f` project provides several base classes for implementing providers, each suited to different implementation patterns.

### System Components to Code Entity Mapping
This diagram bridges the conceptual system components to the specific Python classes used for implementation.

```mermaid
graph TB
    subgraph "Base Classes (g4f/Provider/base_provider.py)"
        BaseProvider["BaseProvider"]
        AsyncGeneratorProvider["AsyncGeneratorProvider"]
        ProviderModelMixin["ProviderModelMixin"]
    end

    subgraph "Implementation Entities"
        NewProvider["YourNewProvider Class"]
        CreateAsync["create_async_generator()"]
        GetModel["get_model()"]
    end

    BaseProvider --> AsyncGeneratorProvider
    AsyncGeneratorProvider --> NewProvider
    ProviderModelMixin -.mixin.-> NewProvider
    NewProvider --> CreateAsync
    NewProvider --> GetModel
```

**Base Class Descriptions:**

| Base Class | Use Case | Key Functionality |
|------------|----------|-------------------|
| `AsyncGeneratorProvider` | Standard streaming providers | Entry point for `create_async_generator` [etc/tool/create_provider.py:45-49]() |
| `ProviderModelMixin` | Providers with multiple models | Logic for `get_model` and model aliasing [etc/tool/create_provider.py:45-73]() |
| `BaseProvider` | Root provider interface | Foundational provider logic [g4f/Provider/base_provider.py:1-1]() |

Sources: [g4f/Provider/base_provider.py:1-4](), [etc/tool/create_provider.py:40-82]()

---

## Implementation Pattern: AsyncGeneratorProvider

Most modern providers use `AsyncGeneratorProvider` to support asynchronous streaming responses via `AsyncResult`.

### Implementation Example
A typical provider implementation follows this structure, often using `aiohttp` for requests:

```python
class YourProvider(AsyncGeneratorProvider, ProviderModelMixin):
    label = "Service Label"
    url = "https://example.com"
    working = True
    supports_stream = True
    
    default_model = 'gpt-3.5-turbo'
    models = ['gpt-3.5-turbo', 'gpt-4']
    
    @classmethod
    async def create_async_generator(
        cls,
        model: str,
        messages: Messages,
        proxy: str = None,
        **kwargs
    ) -> AsyncResult:
        # 1. Resolve model name
        model = cls.get_model(model)
        
        # 2. Format prompt (if needed)
        prompt = format_prompt(messages)
        
        # 3. Execute Request
        async with ClientSession() as session:
            async with session.post(url, json={"prompt": prompt}, proxy=proxy) as response:
                response.raise_for_status()
                async for chunk in response.content:
                    if chunk:
                        yield chunk.decode()
```

**Key Components:**
- `format_prompt(messages)`: Converts the `Messages` list (a list of `Message` typed dicts) into a single string for providers that don't support the OpenAI message format [g4f/Provider/helper.py:1-3](), [etc/tool/create_provider.py:92-92]().
- `get_model(model)`: Validates and maps the requested model to the provider's internal identifiers [etc/tool/create_provider.py:66-73]().
- `AsyncResult`: A type hint for the generator yielding `str` or `ResponseType` [g4f/typing.py:45-45]().
- `Messages`: A list of `Message` objects containing `role` and `content` [g4f/typing.py:73-80]().

Sources: [g4f/typing.py:45-80](), [g4f/Provider/helper.py:1-3](), [etc/tool/create_provider.py:39-102]()

---

## Error Handling

When implementing a provider, you should use the standard exception hierarchy defined in `g4f/errors.py` to ensure consistent behavior across the library.

| Exception | Usage |
|-----------|-------|
| `RateLimitError` | When the provider's rate limit is exceeded [g4f/errors.py:109-112](). |
| `BadRequestError` | When a request is malformed or invalid [g4f/errors.py:103-106](). |
| `MissingAuthError` | When a required API key or cookie is missing [g4f/errors.py:67-70](). |
| `CloudflareError` | When blocked by Cloudflare protection [g4f/errors.py:97-100](). |
| `ProviderNotWorkingError` | When the provider is generally unavailable [g4f/errors.py:13-16](). |
| `ResponseStatusError` | For non-200 HTTP status codes [g4f/errors.py:91-94](). |

Sources: [g4f/errors.py:1-136]()

---

## Registration and Integration

Once a provider file is created, it must be registered within the `g4f` package to be accessible via the `ChatCompletion` interface.

### 1. Module Export
The provider must be imported in `g4f/Provider/__init__.py`. The `create_provider.py` tool does this automatically by appending the import statement [etc/tool/create_provider.py:139-140]().

### 2. Testing the Integration
You can verify the new provider using the test script `etc/testing/test_chat_completion.py`. It supports both synchronous and asynchronous testing.

```python
import g4f
from g4f.Provider import YourNewProvider

# Test synchronous streaming
for response in g4f.ChatCompletion.create(
    model="default",
    provider=YourNewProvider,
    messages=[{"role": "user", "content": "hello"}],
    stream=True
):
    print(response)

# Test asynchronous non-streaming
async def run_async():
    response = await g4f.ChatCompletion.create_async(
        model="default",
        provider=YourNewProvider,
        messages=[{"role": "user", "content": "hello!"}],
    )
    print(response)
```

Sources: [etc/testing/test_chat_completion.py:8-28](), [etc/tool/create_provider.py:139-140]()

---

## Contribution Workflow

To add a provider to the official repository, follow these steps:

1. **Reverse Engineering**: Identify a working AI website and capture the API traffic (usually via Browser DevTools -> Network tab).
2. **Scaffolding**: Use `etc/tool/create_provider.py` to generate the initial class structure from a cURL command [etc/tool/create_provider.py:105-120]().
3. **Auth Handling**: If the provider requires cookies, use `read_cookie_files()` to load local authentication data during development [etc/tool/create_provider.py:13-15]().
4. **Implementation**: Refine the generated `create_async_generator` method to handle specific provider quirks, such as JSON parsing or chunk decoding [etc/tool/create_provider.py:91-101]().
5. **Validation**: Ensure the provider handles `messages`, `model`, and `proxy` arguments correctly and passes tests [etc/testing/test_chat_completion.py:9-28]().

Sources: [etc/tool/create_provider.py:1-143](), [etc/testing/test_chat_completion.py:1-28]()

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [etc/examples/aibadgr.py](etc/examples/aibadgr.py)
- [etc/examples/vision_images.py](etc/examples/vision_images.py)
- [etc/testing/log_time.py](etc/testing/log_time.py)
- [etc/testing/test_interference.py](etc/testing/test_interference.py)
- [etc/testing/test_needs_auth.py](etc/testing/test_needs_auth.py)
- [etc/testing/test_providers.py](etc/testing/test_providers.py)
- [etc/tool/copilot.py](etc/tool/copilot.py)
- [etc/unittest/asyncio.py](etc/unittest/asyncio.py)
- [etc/unittest/backend.py](etc/unittest/backend.py)
- [etc/unittest/client.py](etc/unittest/client.py)
- [etc/unittest/integration.py](etc/unittest/integration.py)
- [etc/unittest/mocks.py](etc/unittest/mocks.py)
- [etc/unittest/models.py](etc/unittest/models.py)

</details>



This document covers the testing infrastructure, manual testing scripts, and continuous integration (CI) pipelines used in the g4f project. This includes automated unit tests, manual provider testing utilities, AI-driven code reviews, and validation suites.

Sources: [[.github/workflows/unittest.yml:1-49]](), [[etc/tool/copilot.py:1-230]](), [[etc/unittest/backend.py:1-84]](), [[etc/testing/test_providers.py:1-33]]()

## Overview

The g4f testing and CI architecture comprises several distinct layers designed to verify code correctness, provider health, security posture, and runtime compatibility:

- **Continuous Integration Workflows**: Defined in GitHub Actions (`.github/workflows/unittest.yml`), executing tests across multiple Python versions [[.github/workflows/unittest.yml:1-49]]().
- **Unit Testing Suite**: Located in `etc/unittest/`, providing coverage for core clients, asynchronous boundaries, model registries, and security mechanisms [[etc/unittest/backend.py:1-84]](), [[etc/unittest/client.py:1-147]](), [[etc/unittest/models.py:1-69]]().
- **Manual Testing Scripts**: Located in `etc/testing/`, utilized for ad-hoc provider scanning and interference server verification [[etc/testing/test_providers.py:1-33]](), [[etc/testing/test_interference.py:1-27]]().
- **AI-Powered Code Reviewer**: Located in `etc/tool/copilot.py`, leveraging `g4f.ChatCompletion` to analyze pull request diffs [[etc/tool/copilot.py:1-230]]().

Sources: [[.github/workflows/unittest.yml:1-49]](), [[etc/unittest/backend.py:1-84]](), [[etc/testing/test_providers.py:1-33]](), [[etc/tool/copilot.py:1-230]]()

## CI Workflow Orchestration

Title: CI Execution Pipeline and Space Bridge
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        PRDescription["PR Requirements & Descriptions"]
        ReviewInstructions["Copilot Review Guidelines"]
    end

    subgraph "Code_Entity_Space"
        Workflow["unittest.yml"] --> UnittestMain["python -m etc.unittest"]
        UnittestMain --> Artifact["pr_number Artifact"]
        Artifact --> CopilotScript["etc/tool/copilot.py"]
        CopilotScript --> ChatCompletion["g4f.ChatCompletion.create()"]
    end

    PRDescription --> CopilotScript
    ReviewInstructions --> CopilotScript
```

**Workflow Execution**: The GitHub Actions pipeline triggers on pull requests and pushes to `main` [.github/workflows/unittest.yml:3-11](). It runs tests under minimum requirements with Python 3.10 and full requirements with Python 3.15 [.github/workflows/unittest.yml:18-39](). Upon success, it saves the pull request number as an artifact (`pr_number`) [.github/workflows/unittest.yml:40-49](), which subsequent automated tasks like the AI reviewer consume.

Sources: [[.github/workflows/unittest.yml:1-49]]()

## Unit Testing System (`etc/unittest`)

The testing suite is invoked via `python -m etc.unittest` [/.github/workflows/unittest.yml:26](). The directory contains specialized modules verifying distinct subsystems:

| Test Module | Primary Focus | Key Classes & Functions |
|-------------|---------------|-------------------------|
| `etc/unittest/backend.py` | Web GUI server, SSRF security, search | `TestBackendApi`, `_is_safe_url` [[etc/unittest/backend.py:29-84]]() |
| `etc/unittest/client.py` | Synchronous and asynchronous `Client` interfaces | `AsyncTestPassModel`, `TestPassModel` [[etc/unittest/client.py:17-147]]() |
| `etc/unittest/models.py` | Model registry and provider compatibility | `TestProviderHasModel` [[etc/unittest/models.py:12-69]]() |
| `etc/unittest/asyncio.py` | Event loops, async generation, `nest_asyncio` | `TestChatCompletion`, `TestChatCompletionAsync` [[etc/unittest/asyncio.py:1-98]]() |
| `etc/unittest/integration.py` | Live/mock provider integration checks | `TestProviderIntegration` [[etc/unittest/integration.py:13-52]]() |
| `etc/unittest/mocks.py` | Isolated mocks for pipelines | `ProviderMock`, `AsyncGeneratorProviderMock` [[etc/unittest/mocks.py:1-140]]() |

Sources: [[etc/unittest/backend.py:1-84]](), [[etc/unittest/client.py:1-147]](), [[etc/unittest/models.py:1-69]](), [[etc/unittest/asyncio.py:1-98]](), [[etc/unittest/integration.py:1-52]](), [[etc/unittest/mocks.py:1-140]]()

### Backend and Security Testing

The `TestBackendApi` class in `etc/unittest/backend.py` validates the backend interface [[etc/unittest/backend.py:29-35]]():
- **SSRF Prevention**: `_is_safe_url` is tested against backslash confusion and private IP ranges (e.g. `127.0.0.1`) using mocked `socket.getaddrinfo` responses [[etc/unittest/backend.py:46-72]]().
- **Search Integration**: Verifies web search behavior via `search` when requirements are met [[etc/unittest/backend.py:73-84]]().

Sources: [[etc/unittest/backend.py:29-84]]()

### Model Registry Validation

`TestProviderHasModel` iterates through global model mappings to verify provider compliance [[etc/unittest/models.py:12-69]]():
- Dynamically calls `provider.get_models()` for classes inheriting from `ProviderModelMixin` [[etc/unittest/models.py:27-39]]().
- Asserts that every working provider correctly exposes its declared models [[etc/unittest/models.py:52-69]]().

Sources: [[etc/unittest/models.py:12-69]]()

## Manual Testing Scripts (`etc/testing`)

Developers utilize manual verification scripts inside `etc/testing/` to validate live providers and local interference endpoints.

- **`etc/testing/test_providers.py`**: Concurrently iterates through all registered providers in `g4f.Provider.__all__`, filtering out unauthenticated or non-working ones, and issues a test completion request via `ChatCompletion.create` [[etc/testing/test_providers.py:1-33]]().
- **`etc/testing/test_interference.py`**: Validates compatibility with OpenAI client bindings by pointing `openai.base_url` to a local interference server (`http://localhost:1337`) and requesting streaming completions [[etc/testing/test_interference.py:1-27]]().

Sources: [[etc/testing/test_providers.py:1-33]](), [[etc/testing/test_interference.py:1-27]]()

## AI Code Reviewer (`etc/tool/copilot.py`)

Title: AI Copilot Review Flow and Space Bridge
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        PromptSpec["create_analyze_prompt()<br/>(Markdown Instructions)"]
        ReviewOutput["JSON Line-by-Line Reviews"]
    end

    subgraph "Code_Entity_Space"
        GitHub["github.PullRequest"] --> Diff["get_diff()"]
        Diff --> Analyzer["analyze_code()"]
        Analyzer --> PromptSpec
        PromptSpec --> AIResponse["get_ai_response()"]
        AIResponse --> CC["g4f.ChatCompletion.create()"]
        CC --> ReviewOutput
    end
```

**Implementation Details**:
1. **Pull Request Extraction**: `get_pr_details` loads the PR number from `./pr_number` and queries GitHub using the `Github` API client [[etc/tool/copilot.py:24-44]]().
2. **Diff Parsing**: `analyze_code` segments the patch text and builds contextual review prompts via `create_analyze_prompt` [[etc/tool/copilot.py:120-161]]().
3. **Inference Execution**: `get_ai_response` invokes `g4f.ChatCompletion.create` with `ignore_stream_and_auth=True` to retrieve structured JSON critiques [[etc/tool/copilot.py:100-118]]().

Sources: [[etc/tool/copilot.py:24-196]]()

## Testing Mocks (`etc/unittest/mocks.py`)

To run isolated tests without external network dependencies, `etc/unittest/mocks.py` defines multiple behavior providers:
- `ProviderMock`: Abstract provider returning synchronous stream items [[etc/unittest/mocks.py:11-18]]().
- `AsyncProviderMock`: Asynchronous provider returning static text [[etc/unittest/mocks.py:20-27]]().
- `AsyncGeneratorProviderMock`: Asynchronous generator provider [[etc/unittest/mocks.py:29-36]]().
- `YieldProviderMock`: Echoes back test message strings [etc/unittest/mocks.py:47-55]().
- `MissingAuthProviderMock`: Explicitly raises `MissingAuthError` for auth-rotation testing [etc/unittest/mocks.py:68-76]().

Sources: [[etc/unittest/mocks.py:1-140]]()

---

# Page: Error Handling Patterns

# Error Handling Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/base_provider.py](g4f/Provider/base_provider.py)
- [g4f/Provider/helper.py](g4f/Provider/helper.py)
- [g4f/client/__init__.py](g4f/client/__init__.py)
- [g4f/client/stubs.py](g4f/client/stubs.py)
- [g4f/errors.py](g4f/errors.py)
- [g4f/providers/retry_provider.py](g4f/providers/retry_provider.py)
- [g4f/requests/raise_for_status.py](g4f/requests/raise_for_status.py)
- [g4f/typing.py](g4f/typing.py)

</details>



## Purpose

This document describes the error handling patterns used throughout the `g4f` codebase. It covers the exception hierarchy defined in `g4f/errors.py`, HTTP response status error mapping in `g4f/requests/raise_for_status.py`, retry and failover strategies via `RotatedProvider` and `ProviderCircuitBreaker`, and how errors propagate through system layers [g4f/errors.py:1-136](), [g4f/requests/raise_for_status.py:1-123](), [g4f/providers/retry_provider.py:58-181]().

---

## Exception Hierarchy

The system defines a comprehensive hierarchy of custom exceptions in `g4f/errors.py` that categorize failure modes. All custom exceptions inherit from the base `G4FError` [g4f/errors.py:1-4]().

### Core Exception Types

| Exception Class | Trigger Condition | File Reference |
|:---|:---|:---|
| `G4FError` | Base exception for all g4f-related errors. | [g4f/errors.py:1-4]() |
| `ProviderNotFoundError` | Raised when a requested provider is not found. | [g4f/errors.py:7-10]() |
| `ProviderNotWorkingError`| Raised when the provider is unavailable or failing. | [g4f/errors.py:13-16]() |
| `ModelNotFoundError` | Raised when a model is not found or supported. | [g4f/errors.py:25-28]() |
| `RetryProviderError` | Raised to signal a retry with another provider in a list. | [g4f/errors.py:37-40]() |
| `RetryNoProviderError` | Raised when there are no providers left to retry. | [g4f/errors.py:43-46]() |
| `MissingAuthError` | Raised when authentication details (cookies, API keys) are missing. | [g4f/errors.py:67-70]() |
| `PaymentRequiredError` | Raised when a provider requires payment before access. | [g4f/errors.py:73-76]() |
| `ResponseStatusError` | Raised when an HTTP response returns a non-success status code. | [g4f/errors.py:91-94]() |
| `CloudflareError` | Raised when a request is blocked by Cloudflare. | [g4f/errors.py:97-100]() |
| `RateLimitError` | Raised when the provider's rate limit has been exceeded. | [g4f/errors.py:109-112]() |
| `TimeoutError` | Raised for timeout errors during API requests. | [g4f/errors.py:121-124]() |
| `ConversationLimitError` | Raised when a conversation limit is reached on the provider. | [g4f/errors.py:127-130]() |
| `ProviderException` | Raised for general provider-related exceptions. | [g4f/errors.py:133-136]() |

Sources: [g4f/errors.py:1-136]()

---

## Error Mapping and Data Flow

Errors originating from network responses are evaluated by `raise_for_status_async` and `raise_for_status` functions [g4f/requests/raise_for_status.py:38-123](), which inspect status codes and response bodies (such as Cloudflare challenges or OpenAI bot detection pages) to raise specific exceptions from `g4f/errors.py`.

### Error Mapping Flow

```mermaid
---
title: "Error Mapping Flow"
---
graph TD
    subgraph "raise_for_status [g4f/requests/raise_for_status.py]"
        RFS["raise_for_status_async"]
    end

    subgraph "errors [g4f/errors.py]"
        RE["RateLimitError"]
        MA["MissingAuthError"]
        CE["CloudflareError"]
        RSE["ResponseStatusError"]
    end

    RFS -- "HTTP 429 / 402 / 504" --> RE
    RFS -- "HTTP 401 / 400 Invalid Key" --> MA
    RFS -- "HTTP 403 Cloudflare" --> CE
    RFS -- "HTTP 502 / Other" --> RSE
```

Sources: [g4f/requests/raise_for_status.py:38-88](), [g4f/errors.py:67-136]()

---

## Retry and Failover Strategies

The core logic for handling provider failures resides in retry providers and circuit breakers that wrap multiple backend providers to ensure high availability.

### Failover and Circuit Breaking
1. **RotatedProvider**: Iterates through a configured list of providers, attempting requests sequentially and advancing upon failure [g4f/providers/retry_provider.py:58-111]().
2. **ProviderCircuitBreaker**: Tracks consecutive failures per provider and enforces cooldown periods (`COOLDOWN_SECONDS`) to avoid repeatedly querying known failing endpoints [g4f/providers/retry_provider.py:173-181]().
3. **Exception Handling in Loop**: Exceptions raised during provider execution are caught, logging is triggered, and failure metrics are recorded before moving to the next provider [g4f/providers/retry_provider.py:161-170]().
4. **Exhaustion**: If all providers fail, a `RetryNoProviderError` or accumulated exception traceback is raised [g4f/providers/retry_provider.py:170]().

Sources: [g4f/providers/retry_provider.py:58-181](), [g4f/errors.py:43-46]()

---

## Debugging and Logging

The `g4f/debug.py` module provides a lightweight logging system used across providers and client logic to report issues without crashing the execution flow.

| Function | Role | File Reference |
|:---|:---|:---|
| `enable_logging` | Sets `logging = True` and configures output handlers. | [g4f/debug.py:11-15]() |
| `log` | Appends a message to internal logs and invokes the handler. | [g4f/debug.py:24-30]() |
| `error` | Formats errors using `type(e).__name__` and writes to `sys.stderr`. | [g4f/debug.py:32-38]() |

Sources: [g4f/debug.py:1-38]()

---

## Error Propagation Flow

This diagram bridges the Natural Language space of runtime failures to specific code entities in the `g4f` codebase, illustrating how network failures propagate through status checkers and circuit breakers.

```mermaid
---
title: "Error Propagation and Retry Flow"
---
graph TD
    subgraph "Code_Entity_Space"
        ERR["G4FError [g4f/errors.py]"]
        RP["RotatedProvider [g4f/providers/retry_provider.py]"]
        CB["ProviderCircuitBreaker [g4f/providers/retry_provider.py]"]
        RFS["raise_for_status [g4f/requests/raise_for_status.py]"]
    end

    subgraph "Natural_Language_Space"
        NetworkFailure["Network request returns non-200 or blocks"]
        RaiseError["Map status code to specific G4FError subclass"]
        CatchAndRecord["Catch exception, decrement provider live score, record failure"]
        CircuitBreaker["Trigger cooldown if max failures exceeded"]
        RetryNext["Advance to next provider in rotation"]
    end

    NetworkFailure --> RFS
    RFS --> RaiseError
    RaiseError --> ERR
    ERR --> RP
    RP --> CatchAndRecord
    CatchAndRecord --> CB
    CB --> RetryNext
```

Sources: [g4f/errors.py:1-136](), [g4f/providers/retry_provider.py:58-181](), [g4f/requests/raise_for_status.py:38-123]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [etc/unittest/mcp.py](etc/unittest/mcp.py)
- [g4f/Provider/Copilot.py](g4f/Provider/Copilot.py)
- [g4f/Provider/CopilotSession.py](g4f/Provider/CopilotSession.py)
- [g4f/Provider/DeepInfra.py](g4f/Provider/DeepInfra.py)
- [g4f/Provider/__init__.py](g4f/Provider/__init__.py)
- [g4f/Provider/needs_auth/CopilotAccount.py](g4f/Provider/needs_auth/CopilotAccount.py)
- [g4f/Provider/needs_auth/Gemini.py](g4f/Provider/needs_auth/Gemini.py)
- [g4f/Provider/needs_auth/OpenaiChat.py](g4f/Provider/needs_auth/OpenaiChat.py)
- [g4f/Provider/needs_auth/__init__.py](g4f/Provider/needs_auth/__init__.py)
- [g4f/Provider/openai/har_file.py](g4f/Provider/openai/har_file.py)
- [g4f/Provider/openai/proofofwork.py](g4f/Provider/openai/proofofwork.py)
- [g4f/__init__.py](g4f/__init__.py)
- [g4f/client/service.py](g4f/client/service.py)
- [g4f/gui/server/internet.py](g4f/gui/server/internet.py)
- [g4f/mcp/__init__.py](g4f/mcp/__init__.py)
- [g4f/mcp/pa_provider.py](g4f/mcp/pa_provider.py)
- [g4f/mcp/server.py](g4f/mcp/server.py)
- [g4f/mcp/tools.py](g4f/mcp/tools.py)
- [g4f/models.py](g4f/models.py)
- [g4f/providers/any_model_map.py](g4f/providers/any_model_map.py)
- [g4f/providers/any_provider.py](g4f/providers/any_provider.py)
- [g4f/requests/__init__.py](g4f/requests/__init__.py)
- [requirements-slim.txt](requirements-slim.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides definitions for codebase-specific terms, architectural patterns, and domain concepts used throughout the `g4f` project. It serves as a reference for onboarding engineers to quickly understand g4f terminology, classes, and architectural abstractions.

## Core Concepts

### Provider
A **Provider** is a class implementation that interfaces with a specific AI service (e.g., OpenAI, Google Gemini, or a community-hosted endpoint). Providers inherit from `BaseProvider` and implement methods to generate text or images.
*   **Base Class**: `BaseProvider` [g4f/Provider/__init__.py:5-5]()
*   **Async Implementation**: `AsyncGeneratorProvider` [g4f/Provider/__init__.py:7-7]()
*   **Resolution**: The project resolves provider strings to classes via `ProviderLoader.from_name` [g4f/Provider/__init__.py:119-144]().

### Model Registry
The **Model Registry** is a centralized system for discovering and managing AI models. It maps model names (e.g., `gpt-4o`) to their respective `Model` objects, which contain information about the preferred provider to use for that specific model.
*   **Implementation**: `ModelRegistry` class [g4f/models.py:10-69]()
*   **Registration**: Models are auto-registered via `ModelRegistry.register` during `__post_init__` upon instantiation [g4f/models.py:91-95]()

### IterListProvider
A core routing entity that attempts a sequence of providers until one succeeds. It is the primary mechanism for the `best_provider` logic in models.
*   **Implementation**: `IterListProvider` [g4f/Provider/__init__.py:6-6]()
*   **Usage**: Defined for default model routing [g4f/models.py:119-140]() and specific models like `gpt-4` [g4f/models.py:170-174]().

Sources: [g4f/Provider/__init__.py:5-7](), [g4f/Provider/__init__.py:119-144](), [g4f/models.py:10-69](), [g4f/models.py:91-95](), [g4f/models.py:119-140](), [g4f/models.py:170-174]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HAR File** | HTTP Archive format used to capture browser sessions for authentication replay. | [g4f/Provider/openai/har_file.py:1-30]() |
| **Arkose** | A third-party CAPTCHA/bot protection service (FunCaptcha) encountered in OpenAI requests. | [g4f/Provider/needs_auth/OpenaiChat.py:61-64]() |
| **PoW** | Proof-of-Work. A computational challenge (sentinel token) required by backends like OpenAI to prevent abuse. | [g4f/Provider/openai/proofofwork.py:1-40]() |
| **Interference API** | The OpenAI-compatible FastAPI server provided by `g4f`. | [setup.py:74-74]() |
| **AnyProvider** | A dynamic routing provider that uses a comprehensive model map to select working providers. | [g4f/providers/any_provider.py:1-20]() |
| **nodriver / zendriver** | A high-performance, asynchronous browser automation library used to bypass bot detection. | [g4f/requests/__init__.py:129-150]() |
| **Bucket** | A storage concept for file uploads and context injection for AI models. | [g4f/Provider/Copilot.py:26-41]() |

Sources: [g4f/Provider/openai/har_file.py:1-30](), [g4f/Provider/needs_auth/OpenaiChat.py:61-64](), [g4f/Provider/openai/proofofwork.py:1-40](), [setup.py:74-74](), [g4f/providers/any_provider.py:1-20](), [g4f/requests/__init__.py:129-150](), [g4f/Provider/Copilot.py:26-41]()

---

## Data Flow & Architecture Diagrams

### Model to Provider Resolution Flow
This diagram bridges the natural language model request to the internal code entities responsible for provider selection.

Title: Model to Provider Resolution Flow
```mermaid
graph TD
    User["UserRequest(model='gpt-4')"] --> CC["ChatCompletion.create"]
    CC --> CP["ChatCompletion._prepare_request"]
    CP --> GMP["get_model_and_provider"]
    GMP --> MR["ModelRegistry.get"]
    MR --> MOBJ["ModelEntity(gpt_4)"]
    MOBJ --> ILP["IterListProvider"]
    ILP --> P1["Provider(OpenaiChat)"]

    subgraph "Code Entity Space"
    CC["g4f/__init__.py:ChatCompletion"]
    CP["g4f/__init__.py:ChatCompletion._prepare_request"]
    GMP["g4f/client/service.py:get_model_and_provider"]
    MR["g4f/models.py:ModelRegistry"]
    MOBJ["g4f/models.py:Model"]
    ILP["g4f/Provider/__init__.py:IterListProvider"]
    P1["g4f/Provider/needs_auth/OpenaiChat.py:OpenaiChat"]
    end
```
Sources: [g4f/__init__.py:29-92](), [g4f/client/service.py:1-30](), [g4f/models.py:10-101](), [g4f/Provider/__init__.py:6-6]()

### Provider Loading & Initialization Pipeline
This diagram illustrates how dynamic string identifiers are resolved into executable provider classes via `ProviderLoader`.

Title: Provider Loading Pipeline
```mermaid
graph TD
    Req["Provider Name String"] --> PL["ProviderLoader.from_name"]
    PL --> Check["Check Loaded Cache"]
    Check -->|Miss| Load["ProviderLoader._load"]
    Load --> Import["Dynamic Import Module"]
    Import --> Return["Provider Class"]

    subgraph "Code Entity Space"
    PL["g4f/Provider/__init__.py:ProviderLoader.from_name"]
    Load["g4f/Provider/__init__.py:ProviderLoader._load"]
    end
```
Sources: [g4f/Provider/__init__.py:118-144]()

---

## Provider Implementation Concepts

### Retry & Rotation Strategies
Specialized providers that manage failover and load balancing.
*   **`RotatedProvider`**: Rotates through providers, advancing to the next one upon failure to distribute load [g4f/Provider/__init__.py:6-6]().
*   **`IterListProvider`**: The standard failover list that tries providers in order (or shuffled) until one works [g4f/Provider/__init__.py:6-6]().

### OpenaiTemplate System
A reusable base class for providers that implement an OpenAI-compatible API.
*   **`OpenaiTemplate`**: Handles standard headers, model fetching from `/models`, and streaming via Server-Sent Events (SSE) [g4f/Provider/__init__.py:97-97]().

### Image & Media Handling
Providers often need to process or cache media before sending a chat request.
*   **Image Cache**: Global dictionaries (e.g., `ImagesCache`) prevent re-uploading the same file by hashing content [g4f/Provider/needs_auth/OpenaiChat.py:161-161]().

Sources: [g4f/Provider/__init__.py:6-6](), [g4f/Provider/__init__.py:97-97](), [g4f/Provider/needs_auth/OpenaiChat.py:161-161]()

---

## Setup & Dependencies

### Extra Requirements
The `setup.py` defines groups of dependencies for different execution profiles.
*   **`all`**: Full installation including browser automation, GUI (`flask`), and API (`fastapi`) [setup.py:20-46]().
*   **`slim`**: Lightweight version with essential file processing support (`pypdf2`, `python-docx`) [setup.py:47-68]().
*   **`api`**: Minimal dependencies required to run the Interference API [setup.py:74-74]().

Sources: [setup.py:20-74]()