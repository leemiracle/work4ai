<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama-python · page 4 Usage Examples · fetched 2026-11-19 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [examples/chat.py](examples/chat.py)
- [examples/create.py](examples/create.py)
- [examples/thinking-levels.py](examples/thinking-levels.py)

</details>



## Purpose and Scope

This section provides practical examples demonstrating how to use the ollama-python library. It covers fundamental operations through advanced features, organized by common use cases and patterns. Each subsection provides detailed code references and explanations for specific capabilities.

For API reference documentation including method signatures and type definitions, see [API Reference](#3). For configuration details and client setup, see [Configuration and Options](#5.2). For asynchronous programming patterns, see [Synchronous vs. Asynchronous](#5.1).

---

## Example Organization

The library provides over 40 example scripts in the `examples/` directory, organized by feature area. These examples demonstrate both basic and advanced usage patterns, with separate variants for synchronous, asynchronous, and streaming operations.

```mermaid
graph TB
    subgraph "examples/ Directory"
        BASIC["Basic Operations<br/>chat.py<br/>generate.py<br/>list.py"]
        ASYNC["Async Variants<br/>async-chat.py<br/>async-generate.py<br/>async-tools.py"]
        STREAM["Streaming<br/>chat-stream.py<br/>generate-stream.py<br/>gpt-oss-tools-stream.py"]
        TOOLS["Tools/Functions<br/>tools.py<br/>multi-tool.py<br/>gpt-oss-tools.py"]
        MULTI["Multimodal<br/>multimodal-chat.py<br/>multimodal-generate.py"]
        STRUCT["Structured Output<br/>structured-outputs.py<br/>async-structured-outputs.py<br/>structured-outputs-image.py"]
        MGMT["Model Management<br/>pull.py<br/>create.py<br/>show.py<br/>ps.py"]
        ADV["Advanced Features<br/>web-search.py<br/>thinking.py<br/>web-search-mcp.py"]
        FIM["Code Completion<br/>fill-in-middle.py"]
        EMBED["Embeddings<br/>embed.py"]
        HIST["History<br/>chat-with-history.py"]
    end
    
    BASIC --> ASYNC
    BASIC --> STREAM
    BASIC --> TOOLS
    TOOLS --> MULTI
    TOOLS --> STRUCT
    BASIC --> MGMT
    TOOLS --> ADV
    BASIC --> FIM
    BASIC --> EMBED
    BASIC --> HIST
    
    style BASIC fill:#f9f9f9
    style TOOLS fill:#f9f9f9
    style ADV fill:#f9f9f9
```

**Sources:** [examples/README.md:1-124]()

---

## Usage Patterns

The library provides three primary usage patterns, each suitable for different scenarios. Users can choose between top-level convenience functions, explicit client instantiation, or asynchronous clients.

```mermaid
graph LR
    subgraph "Usage Patterns"
        TOP["Top-Level Functions<br/>ollama.chat()<br/>ollama.generate()<br/>ollama.list()"]
        SYNC["Client Class<br/>client = Client()<br/>client.chat()"]
        ASYNC["AsyncClient Class<br/>client = AsyncClient()<br/>await client.chat()"]
    end
    
    subgraph "Implementation (_client.py)"
        BASE["BaseClient"]
        CLIENT_IMPL["Client"]
        ASYNC_IMPL["AsyncClient"]
    end
    
    subgraph "Use Cases"
        SIMPLE["Simple Scripts<br/>Quick prototypes"]
        CUSTOM["Custom Configuration<br/>Headers, timeouts"]
        CONCURRENT["Concurrent Operations<br/>High throughput"]
    end
    
    TOP -.delegates to.-> CLIENT_IMPL
    SYNC --> CLIENT_IMPL
    ASYNC --> ASYNC_IMPL
    
    BASE --> CLIENT_IMPL
    BASE --> ASYNC_IMPL
    
    SIMPLE --> TOP
    CUSTOM --> SYNC
    CONCURRENT --> ASYNC
    
    style TOP fill:#f9f9f9
    style SYNC fill:#f9f9f9
    style ASYNC fill:#f9f9f9
```

**Top-Level Functions** ([README.md:19-32]()) provide the simplest interface for quick scripts and prototypes:

```python
from ollama import chat
response = chat(model='gemma3', messages=[...])
```

**Client Class** ([README.md:129-146]()) enables custom configuration including host, headers, and timeouts:

```python
from ollama import Client
client = Client(host='http://localhost:11434', headers={'x-api-key': 'value'})
response = client.chat(model='gemma3', messages=[...])
```

**AsyncClient Class** ([README.md:148-175]()) supports asynchronous operations for concurrent workloads:

```python
from ollama import AsyncClient
response = await AsyncClient().chat(model='gemma3', messages=[...])
```

**Sources:** [README.md:17-175](), [examples/chat.py:1-11](), [examples/async-chat.py:1-11]()

---

## Learning Path

The examples follow a progressive learning path, starting with basic operations and advancing to complex features. This diagram shows the recommended progression through the example files.

```mermaid
graph TD
    START["New User"]
    
    subgraph "Level 1: Core Operations"
        CHAT["chat.py<br/>Basic chat interaction"]
        GEN["generate.py<br/>Text generation"]
        LIST["list.py<br/>View available models"]
    end
    
    subgraph "Level 2: Patterns"
        ASYNC_CHAT["async-chat.py<br/>Async operations"]
        STREAM["chat-stream.py<br/>Real-time streaming"]
        HIST["chat-with-history.py<br/>Multi-turn conversation"]
    end
    
    subgraph "Level 3: Advanced"
        TOOLS["tools.py<br/>Function calling"]
        MULTI["multimodal-chat.py<br/>Images + text"]
        STRUCT["structured-outputs.py<br/>JSON schemas"]
    end
    
    subgraph "Level 4: Specialized"
        MULTI_TOOL["multi-tool.py<br/>Multiple tools + thinking"]
        WEB["web-search.py<br/>Web integration"]
        MCP["web-search-mcp.py<br/>MCP server"]
    end
    
    subgraph "Model Management"
        PULL["pull.py<br/>Download models"]
        CREATE["create.py<br/>Custom models"]
        SHOW["show.py<br/>Inspect models"]
    end
    
    START --> CHAT
    START --> GEN
    START --> LIST
    
    CHAT --> ASYNC_CHAT
    CHAT --> STREAM
    CHAT --> HIST
    
    STREAM --> TOOLS
    HIST --> TOOLS
    TOOLS --> MULTI
    TOOLS --> STRUCT
    
    TOOLS --> MULTI_TOOL
    MULTI_TOOL --> WEB
    WEB --> MCP
    
    LIST --> PULL
    PULL --> CREATE
    CREATE --> SHOW
    
    style CHAT fill:#f9f9f9
    style TOOLS fill:#f9f9f9
    style MULTI_TOOL fill:#f9f9f9
```

**Sources:** [examples/README.md:1-124]()

---

## Quick Reference

This table maps common operations to their corresponding API functions and example files.

| Operation | Function/Method | Example File | Subsection |
|-----------|----------------|--------------|------------|
| Send a chat message | `chat()` or `client.chat()` | [examples/chat.py:1-11]() | [4.1](#4.1) |
| Generate text | `generate()` or `client.generate()` | [examples/generate.py:1-11]() | [4.1](#4.1) |
| List models | `list()` or `client.list()` | [examples/list.py:1-11]() | [4.5](#4.5) |
| Stream responses | Set `stream=True` parameter | [examples/chat-stream.py:1-11]() | [4.6](#4.6) |
| Call Python functions | Pass `tools` parameter | [examples/tools.py:1-50]() | [4.2](#4.2) |
| Use images | Include images in messages | [examples/multimodal-chat.py:1-30]() | [4.3](#4.3) |
| Enforce JSON schema | Pass `format` parameter | [examples/structured-outputs.py:1-40]() | [4.4](#4.4) |
| Download model | `pull()` or `client.pull()` | [examples/pull.py:1-20]() | [4.5](#4.5) |
| Create custom model | `create()` or `client.create()` | [examples/create.py:1-10]() | [4.5](#4.5) |
| Generate embeddings | `embed()` or `client.embed()` | [examples/embed.py:1-15]() | [4.1](#4.1) |
| Enable thinking mode | Pass `think` parameter | [examples/thinking.py:1-20]() | [4.8](#4.8) |
| Web search | `web_search()` or `client.web_search()` | [examples/web-search.py:1-30]() | [4.8](#4.8) |
| Maintain conversation | Append responses to messages list | [examples/chat-with-history.py:1-30]() | [4.7](#4.7) |

**Sources:** [examples/README.md:15-124](), [README.md:178-251]()

---

## Core API Functions

The library exposes its functionality through three primary API functions, each with specific use cases. These functions are available both as top-level imports and as methods on `Client`/`AsyncClient` instances.

```mermaid
graph TB
    subgraph "API Functions (ollama/__init__.py)"
        CHAT["chat()<br/>ChatRequest → ChatResponse<br/>Conversational interaction"]
        GEN["generate()<br/>GenerateRequest → GenerateResponse<br/>Text completion"]
        EMBED["embed() / embeddings()<br/>EmbedRequest → EmbedResponse<br/>Vector representations"]
    end
    
    subgraph "Request Types (_types.py)"
        CHAT_REQ["ChatRequest<br/>model, messages, tools"]
        GEN_REQ["GenerateRequest<br/>model, prompt, images"]
        EMBED_REQ["EmbedRequest<br/>model, input"]
    end
    
    subgraph "Response Types (_types.py)"
        CHAT_RESP["ChatResponse<br/>message, done, metrics"]
        GEN_RESP["GenerateResponse<br/>response, done, metrics"]
        EMBED_RESP["EmbedResponse<br/>embeddings"]
    end
    
    CHAT --> CHAT_REQ
    GEN --> GEN_REQ
    EMBED --> EMBED_REQ
    
    CHAT_REQ --> CHAT_RESP
    GEN_REQ --> GEN_RESP
    EMBED_REQ --> EMBED_RESP
    
    style CHAT fill:#f9f9f9
    style GEN fill:#f9f9f9
    style EMBED fill:#f9f9f9
```

**chat() function** ([README.md:181-185]()) is the primary interface for conversational interactions, supporting message history, tools, and multimodal inputs. See [Basic Operations](#4.1) for simple usage and [Function Calling with Tools](#4.2) for advanced patterns.

**generate() function** ([README.md:187-191]()) provides text completion with a single prompt, suitable for code generation, fill-in-the-middle, and simple text generation tasks. See [Basic Operations](#4.1) for examples.

**embed() function** ([README.md:236-245]()) generates vector embeddings for text inputs, supporting both single strings and batches. See [Basic Operations](#4.1) for embedding examples.

**Sources:** [README.md:177-251]()

---

## Example Categories Overview

Each subsection provides detailed examples for specific feature areas. The following sections are organized by complexity and feature dependency.

### Basic Operations ([4.1](#4.1))

Covers fundamental operations including `chat()`, `generate()`, `embed()`, and `list()`. These examples demonstrate the simplest usage patterns with minimal configuration.

**Key Examples:**
- [examples/chat.py:1-11]() - Basic chat interaction
- [examples/generate.py:1-11]() - Text generation
- [examples/list.py:1-11]() - List available models
- [examples/embed.py:1-15]() - Generate embeddings

### Function Calling with Tools ([4.2](#4.2))

Demonstrates tool/function calling capabilities, allowing LLMs to invoke Python functions. Includes synchronous, asynchronous, and multi-tool scenarios.

**Key Examples:**
- [examples/tools.py:1-50]() - Basic function calling
- [examples/async-tools.py:1-50]() - Async function calling
- [examples/multi-tool.py:1-100]() - Multiple tools with thinking

### Multimodal Capabilities ([4.3](#4.3))

Shows how to use images with chat and generation functions, enabling vision-language model interactions.

**Key Examples:**
- [examples/multimodal-chat.py:1-30]() - Chat with images
- [examples/multimodal-generate.py:1-30]() - Generate with images

### Structured Outputs ([4.4](#4.4))

Enforces JSON schemas and Pydantic models for structured LLM responses, ensuring predictable output formats.

**Key Examples:**
- [examples/structured-outputs.py:1-40]() - JSON schema validation
- [examples/structured-outputs-image.py:1-50]() - Structured output with images

### Model Management ([4.5](#4.5))

Covers complete model lifecycle operations including pulling, creating, inspecting, and deleting models.

**Key Examples:**
- [examples/pull.py:1-20]() - Download models
- [examples/create.py:1-10]() - Create custom models
- [examples/show.py:1-15]() - Inspect model details
- [examples/ps.py:1-15]() - Monitor running models

### Streaming Responses ([4.6](#4.6))

Demonstrates real-time output streaming for chat, generate, and model operations by setting `stream=True`.

**Key Examples:**
- [examples/chat-stream.py:1-20]() - Stream chat responses
- [examples/generate-stream.py:1-20]() - Stream generation output

### Conversation History ([4.7](#4.7))

Maintains conversation context across multiple turns by managing message history.

**Key Examples:**
- [examples/chat-with-history.py:1-30]() - Multi-turn conversation

### Advanced Features ([4.8](#4.8))

Covers specialized capabilities including web search, web fetch, thinking mode, and MCP server integration.

**Key Examples:**
- [examples/web-search.py:1-30]() - Web-augmented generation
- [examples/thinking.py:1-20]() - Expose reasoning process
- [examples/thinking-levels.py:1-26]() - Control thinking depth
- [examples/web-search-mcp.py:1-100]() - MCP server deployment

**Sources:** [examples/README.md:1-124]()

---

## Response Access Patterns

The library provides flexible ways to access response data, supporting both dictionary-style and attribute-style access through the `SubscriptableBaseModel` base class.

```mermaid
graph LR
    subgraph "Response Object"
        RESP["ChatResponse<br/>SubscriptableBaseModel"]
    end
    
    subgraph "Access Patterns"
        DICT["Dictionary Access<br/>response['message']['content']"]
        ATTR["Attribute Access<br/>response.message.content"]
        FIELD["Direct Field Access<br/>response.model_dump()"]
    end
    
    subgraph "Type Safety"
        TYPE["Type Hints<br/>response: ChatResponse"]
        VALID["Pydantic Validation<br/>Automatic parsing"]
    end
    
    RESP --> DICT
    RESP --> ATTR
    RESP --> FIELD
    
    TYPE --> RESP
    VALID --> RESP
    
    style RESP fill:#f9f9f9
    style DICT fill:#f9f9f9
    style ATTR fill:#f9f9f9
```

**Dictionary-style access** ([README.md:29]()) allows treating responses as dictionaries:
```python
print(response['message']['content'])
```

**Attribute-style access** ([README.md:31-32]()) provides cleaner syntax with IDE autocompletion:
```python
print(response.message.content)
```

Both patterns are supported by `SubscriptableBaseModel`, which extends Pydantic's validation with dictionary-like subscripting. See [Data Types and Models](#3.2) for complete type definitions.

**Sources:** [README.md:19-34]()

---

## Async and Streaming Patterns

The library supports two orthogonal concerns: asynchronous execution (using `AsyncClient`) and response streaming (using `stream=True`). These can be combined for async streaming.

| Pattern | Client Type | Stream Setting | Return Type | Example |
|---------|-------------|----------------|-------------|---------|
| Sync, blocking | `Client` | `stream=False` | Single response object | [examples/chat.py:1-11]() |
| Sync, streaming | `Client` | `stream=True` | Iterator | [examples/chat-stream.py:1-20]() |
| Async, blocking | `AsyncClient` | `stream=False` | Awaitable response | [examples/async-chat.py:1-11]() |
| Async, streaming | `AsyncClient` | `stream=True` | Async iterator | [README.md:163-175]() |

**Streaming with synchronous client** ([README.md:36-51]()) returns a standard Python iterator:
```python
for chunk in chat(model='gemma3', messages=[...], stream=True):
    print(chunk['message']['content'])
```

**Streaming with async client** ([README.md:163-175]()) returns an async generator:
```python
async for part in await AsyncClient().chat(model='gemma3', messages=[...], stream=True):
    print(part['message']['content'])
```

For detailed async patterns and concurrency considerations, see [Synchronous vs. Asynchronous](#5.1).

**Sources:** [README.md:36-175]()

---

## Cloud Model Support

The library supports both local Ollama models and cloud-hosted models through two access patterns: via local Ollama (with `ollama signin`) or directly via the Ollama API (with API key).

**Local Ollama with cloud models** ([README.md:59-89]()) requires one-time sign-in:
```bash
ollama signin
ollama pull gpt-oss:120b-cloud
```

**Direct cloud API access** ([README.md:91-127]()) requires an API key from [ollama.com](https://ollama.com/settings/keys):
```python
client = Client(
    host='https://ollama.com',
    headers={'Authorization': 'Bearer ' + os.environ['OLLAMA_API_KEY']}
)
```

Cloud models include `deepseek-v3.1:671b-cloud`, `gpt-oss:20b-cloud`, `gpt-oss:120b-cloud`, `kimi-k2:1t-cloud`, and others. See [ollama.com/search?c=cloud](https://ollama.com/search?c=cloud) for the complete list.

**Sources:** [README.md:53-127]()

---

## Next Steps

For detailed examples in each category, navigate to the relevant subsection:

- **Start with basics:** [Basic Operations](#4.1) covers chat, generate, embed, and list operations
- **Add interactivity:** [Function Calling with Tools](#4.2) enables LLM-to-function integration
- **Work with images:** [Multimodal Capabilities](#4.3) demonstrates vision-language models
- **Structure output:** [Structured Outputs](#4.4) enforces JSON schemas
- **Manage models:** [Model Management](#4.5) covers pull, create, and delete operations
- **Stream responses:** [Streaming Responses](#4.6) provides real-time output
- **Build conversations:** [Conversation History](#4.7) maintains context
- **Explore advanced features:** [Advanced Features](#4.8) covers web search, thinking, and MCP

For configuration and client customization, see [Configuration and Options](#5.2). For error handling patterns, see [Error Handling](#5.3).

**Sources:** [examples/README.md:1-124]()

---

