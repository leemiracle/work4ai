<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama-python · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/chat.py](examples/chat.py)
- [examples/create.py](examples/create.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document covers installing the ollama-python library, setting up prerequisites, and performing initial configuration to get started with your first requests. For detailed usage examples beyond basic setup, see [Usage Examples](#4). For advanced configuration options, see [Configuration and Options](#5.2).

## Prerequisites

The ollama-python library requires two main components to function properly: a Python environment and the Ollama server.

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | ≥3.8 | As specified in [pyproject.toml:8]() |
| Ollama Server | Latest version | Must be installed and running |
| Operating System | Any | Supports Windows, macOS, Linux |

### Ollama Server Installation

Before installing the Python library, you must have the Ollama server installed and running on your system. The library communicates with this server via HTTP API calls.

1. **Download and install Ollama** from [ollama.com/download](https://ollama.com/download)
2. **Start the Ollama service** - this varies by operating system but typically runs automatically after installation
3. **Verify the server is running** by checking that it responds on the default port (11434)

```bash
# Test if Ollama server is accessible
curl http://localhost:11434/api/version
```

Sources: [README.md:7-8]()

## Installation

### Basic Installation

Install the ollama-python library using pip:

```bash
pip install ollama
```

This installs the core library with all required dependencies as defined in [pyproject.toml:9-12]().

### Dependency Information

The library has minimal dependencies to ensure compatibility and reduce bloat:

```mermaid
graph TB
    subgraph "Python Environment"
        PYTHON["Python ≥3.8"]
    end
    
    subgraph "ollama-python Package"
        MAIN["ollama"]
        HTTPX["httpx ≥0.27"]
        PYDANTIC["pydantic ≥2.9"]
    end
    
    subgraph "External Service"
        OLLAMA_SERVER["Ollama Server<br/>localhost:11434"]
    end
    
    PYTHON --> MAIN
    MAIN --> HTTPX
    MAIN --> PYDANTIC
    MAIN --> OLLAMA_SERVER
    
    HTTPX --> |"HTTP Client"| OLLAMA_SERVER
    PYDANTIC --> |"Data Validation"| MAIN
```

**Dependency Breakdown:**
- **httpx**: Modern HTTP client for making requests to the Ollama API
- **pydantic**: Data validation and parsing for request/response models

Sources: [pyproject.toml:8-12]()

## Initial Setup

### Model Management

Before making your first request, you need at least one model available in your Ollama installation:

```bash
# Pull a model (this downloads the model files)
ollama pull gemma3

# Verify available models
ollama list
```

The library works with any model available in your Ollama installation. Popular options include `gemma3`, `llama3`, `qwen2`, and others from [ollama.com/search](https://ollama.com/search).

### Setup Verification Flow

```mermaid
flowchart TD
    START["Start Setup Process"]
    INSTALL_OLLAMA["Install Ollama Server"]
    START_SERVICE["Start Ollama Service"]
    VERIFY_SERVICE["Verify Service Running<br/>curl localhost:11434"]
    INSTALL_PYTHON["pip install ollama"]
    PULL_MODEL["ollama pull gemma3"]
    TEST_REQUEST["Test First Request"]
    SUCCESS["Setup Complete"]
    
    START --> INSTALL_OLLAMA
    INSTALL_OLLAMA --> START_SERVICE
    START_SERVICE --> VERIFY_SERVICE
    VERIFY_SERVICE --> INSTALL_PYTHON
    INSTALL_PYTHON --> PULL_MODEL
    PULL_MODEL --> TEST_REQUEST
    TEST_REQUEST --> SUCCESS
    
    VERIFY_SERVICE -->|"Connection Failed"| START_SERVICE
    TEST_REQUEST -->|"Model Not Found"| PULL_MODEL
```

Sources: [README.md:7-9]()

## Verification

### Testing Your Installation

Create a simple Python script to verify everything is working:

```python
from ollama import chat
from ollama import ChatResponse

# Test basic functionality
try:
    response: ChatResponse = chat(model='gemma3', messages=[
        {
            'role': 'user',
            'content': 'Hello, can you respond with just "OK" to test the connection?',
        },
    ])
    print("✓ Installation successful!")
    print(f"Response: {response.message.content}")
except Exception as e:
    print(f"✗ Setup issue: {e}")
```

### Common Setup Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Ollama not running | Connection refused errors | Start Ollama service |
| Model not found | 404 errors | Run `ollama pull <model>` |
| Python version | Import errors | Upgrade to Python ≥3.8 |
| Network issues | Timeout errors | Check firewall/proxy settings |

Sources: [README.md:19-32](), [examples/chat.py:1-12]()

## Client Configuration

### Default Client Usage

The simplest way to use the library is through the module-level functions that use a default client configuration:

```python
from ollama import chat, generate, list

# Uses default client (localhost:11434)
response = chat(model='gemma3', messages=[{'role': 'user', 'content': 'Hello'}])
```

### Custom Client Configuration

For more control over connection settings, create a custom `Client` or `AsyncClient` instance:

```mermaid
graph LR
    subgraph "Client Configuration Options"
        HOST["host<br/>'http://localhost:11434'"]
        HEADERS["headers<br/>Custom HTTP headers"]
        HTTPX_OPTS["httpx options<br/>timeout, auth, etc."]
    end
    
    subgraph "Client Classes"
        CLIENT["Client<br/>Synchronous"]
        ASYNC_CLIENT["AsyncClient<br/>Asynchronous"]
    end
    
    subgraph "Usage Patterns"
        DIRECT["Module Functions<br/>ollama.chat()"]
        INSTANCE["Instance Methods<br/>client.chat()"]
    end
    
    HOST --> CLIENT
    HEADERS --> CLIENT
    HTTPX_OPTS --> CLIENT
    
    HOST --> ASYNC_CLIENT
    HEADERS --> ASYNC_CLIENT
    HTTPX_OPTS --> ASYNC_CLIENT
    
    CLIENT --> INSTANCE
    ASYNC_CLIENT --> INSTANCE
    
    CLIENT --> DIRECT
```

**Custom Client Example:**
```python
from ollama import Client

client = Client(
    host='http://localhost:11434',
    headers={'x-custom-header': 'value'}
)

response = client.chat(model='gemma3', messages=[
    {'role': 'user', 'content': 'Hello'}
])
```

**Async Client Example:**
```python
import asyncio
from ollama import AsyncClient

async def chat_async():
    client = AsyncClient(host='http://localhost:11434')
    response = await client.chat(model='gemma3', messages=[
        {'role': 'user', 'content': 'Hello'}
    ])
    return response

response = asyncio.run(chat_async())
```

Sources: [README.md:54-70](), [README.md:74-85](), [examples/create.py:1-3]()

## Next Steps

After completing the installation and setup:

1. **Explore basic operations** - See [Basic Operations](#4.1) for common usage patterns
2. **Learn about model management** - See [Model Management](#4.5) for pulling, creating, and managing models  
3. **Try advanced features** - Explore streaming, function calling, and multimodal capabilities in [Usage Examples](#4)
4. **Configure for production** - Review [Configuration and Options](#5.2) for production deployments

Sources: [README.md:103-176]()

---

