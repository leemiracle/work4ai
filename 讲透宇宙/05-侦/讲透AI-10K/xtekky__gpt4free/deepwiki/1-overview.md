<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 1 Overview · fetched 2026-11-19 -->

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

