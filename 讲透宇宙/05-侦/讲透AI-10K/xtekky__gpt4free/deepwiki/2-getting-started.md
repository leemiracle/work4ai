<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 2 Getting Started · fetched 2026-11-19 -->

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

