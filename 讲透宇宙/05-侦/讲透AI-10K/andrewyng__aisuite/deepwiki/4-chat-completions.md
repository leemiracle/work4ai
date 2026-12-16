<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 4 Chat Completions · fetched 2026-11-19 -->

# Chat Completions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/nebius_provider.py](aisuite/providers/nebius_provider.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [examples/client.ipynb](examples/client.ipynb)
- [examples/llm_reasoning.ipynb](examples/llm_reasoning.ipynb)
- [tests/providers/test_nebius_provider.py](tests/providers/test_nebius_provider.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the chat completions API in `aisuite`, which enables unified interaction with Large Language Models (LLMs) across multiple providers. Chat completions are the primary interface for sending messages to LLMs and receiving generated responses.

This page covers the core API structure, provider system, message handling, and common usage patterns. For specific topics:
- Basic usage examples: see [Basic Chat Usage](#4.1)
- Streaming responses: see [Streaming Responses](#4.2)
- Advanced parameters: see [Advanced Parameters](#4.3)
- Tool calling and function execution: see [Tool Calling](#6)
- Provider-specific details: see [Providers](#9)

---

## Chat Completions API Overview

The chat completions API provides a unified interface for interacting with LLMs across 13+ providers. The API design follows OpenAI's format, making it familiar and easy to adopt. The key abstraction is the `client.chat.completions.create()` method, which is implemented in the `Completions` class [aisuite/client.py:116-118]().

```python
import aisuite as ai
client = ai.Client()

response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=[{"role": "user", "content": "Hello!"}],
    temperature=0.75
)
```

The system abstracts away provider-specific SDKs, authentication mechanisms, and parameter differences, allowing you to switch between providers by changing a single string parameter.

**Sources:** [aisuite/client.py:91-118](), [examples/client.ipynb:83-90]()

---

## Provider-Model Format

Models are specified using a `"provider:model"` string format that uniquely identifies both the provider and the specific model to use. The `Client` validates these keys using the `ProviderFactory` [aisuite/client.py:66-78]().

| Format | Example | Description |
|--------|---------|-------------|
| `provider:model` | `openai:gpt-4o` | Standard format for most providers [examples/client.ipynb:207-208]() |
| `provider:model` | `anthropic:claude-3-5-sonnet-20240620` | Provider with versioned model [examples/client.ipynb:100-101]() |
| `provider:deployment` | `azure:aisuite-mistral-large-2407` | Azure uses deployment names [examples/client.ipynb:124-133]() |
| `provider:namespace/model` | `huggingface:mistralai/Mistral-7B-Instruct-v0.3` | Namespaced models [examples/client.ipynb:148-149]() |

**Sources:** [aisuite/client.py:66-78](), [examples/client.ipynb:100-258]()

---

## Request Flow Architecture

The following diagram illustrates the path from a user's `create` call to the external provider API.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Client as "aisuite.client.Client"
    participant Factory as "aisuite.provider.ProviderFactory"
    participant Provider as "OpenaiProvider<br/>(aisuite.providers.openai_provider)"
    participant Converter as "OpenAICompliantMessageConverter"
    participant API as "Provider API<br/>(e.g., OpenAI SDK/REST)"
    
    User->>Client: "client.chat.completions.create(<br/>model='openai:gpt-4o',<br/>messages=[...])"
    
    Client->>Client: "Parse 'openai:gpt-4o'<br/>→ provider='openai'<br/>→ model='gpt-4o'"
    
    Client->>Factory: "create_provider('openai', config)"
    
    Factory->>Factory: "Import aisuite.providers.openai_provider"
    Factory->>Factory: "Instantiate OpenaiProvider"
    Factory-->>Client: "Return provider instance"
    
    Client->>Provider: "chat_completions_create(<br/>model='gpt-4o',<br/>messages=[...])"
    
    Provider->>Converter: "convert_request(messages)"
    Converter-->>Provider: "Normalized messages"
    
    Provider->>API: "client.chat.completions.create(...)"
    API-->>Provider: "Provider-specific response"
    
    Provider-->>Client: "Standardized response"
    
    Client-->>User: "Response object"
```

**Request Flow Diagram** - Shows the sequence of calls through the `aisuite` internals.

**Sources:** [aisuite/client.py:18-201](), [aisuite/provider.py:34-58](), [aisuite/providers/openai_provider.py:39-49]()

---

## Message Format

Messages follow a structure defined by the `Message` Pydantic model [aisuite/framework/message.py:26-34]().

### Standard Message Structure

```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is the capital of France?"},
    {"role": "assistant", "content": "The capital of France is Paris."},
]
```

### Supported Roles

The `role` field is restricted to specific literals [aisuite/framework/message.py:32]():

| Role | Purpose |
|------|---------|
| `system` | Sets behavior/context for the assistant |
| `user` | Messages from the end user |
| `assistant` | Previous responses from the model |
| `tool` | Results from tool/function calls |

**Sources:** [aisuite/framework/message.py:26-34](), [examples/client.ipynb:86-89]()

---

## Provider System Architecture

The architecture relies on dynamic discovery of provider classes within the `aisuite.providers` package.

```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client<br/>(aisuite.client.Client)"]
        Completions["Completions<br/>(aisuite.client.Completions)"]
    end
    
    subgraph "Provider Discovery"
        Factory["ProviderFactory<br/>(aisuite.provider.ProviderFactory)"]
        FileSystem["providers/<br/>*_provider.py files"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenaiProvider<br/>(openai_provider.py)"]
        Nebius["NebiusProvider<br/>(nebius_provider.py)"]
        Others["...Other Providers"]
    end
    
    subgraph "Normalization"
        Converter["OpenAICompliantMessageConverter<br/>(message_converter.py)"]
    end
    
    subgraph "Base Classes"
        ProviderABC["Provider ABC<br/>(aisuite.provider.Provider)"]
    end
    
    Client --> Completions
    Completions --> Factory
    Factory --> FileSystem
    
    FileSystem --> OpenAI
    FileSystem --> Nebius
    FileSystem --> Others
    
    ProviderABC -.implements.-> OpenAI
    ProviderABC -.implements.-> Nebius
    
    OpenAI --> Converter
```

**Provider System Architecture** - Maps the relationships between the `Client`, `ProviderFactory`, and specific `Provider` implementations.

### Provider Loading Mechanism

The `ProviderFactory` uses a naming convention for automatic provider discovery [aisuite/provider.py:34-66]():

1. **Discovery**: Scans the `providers/` directory for files matching `*_provider.py` [aisuite/provider.py:64-65]().
2. **Class Naming**: Expects a class named `<Provider_key.capitalize()>Provider` [aisuite/provider.py:43]().
3. **Dynamic Import**: Loads the module via `importlib.import_module` [aisuite/provider.py:50]().

**Sources:** [aisuite/provider.py:34-66](), [aisuite/providers/openai_provider.py:14-15]()

---

## Common Parameters

The `chat.completions.create()` method accepts standard LLM parameters and passes them to the provider implementation via `**kwargs` [aisuite/providers/openai_provider.py:39-47]().

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Provider-qualified model identifier |
| `messages` | `list` | Conversation history |
| `temperature` | `float` | Randomness (e.g., `0.75`) |
| `stream` | `bool` | Enable streaming responses |
| `tools` | `list` | List of callables or MCP configs [aisuite/client.py:144-171]() |

**Sources:** [aisuite/client.py:144-171](), [aisuite/providers/openai_provider.py:39-47](), [examples/client.ipynb:179-196]()

---

## Response Structure

The system aims to return objects compatible with the OpenAI response format. For providers that do not conform, `aisuite` uses standardized models defined in `aisuite/framework/message.py`.

### Response Content

```python
response = client.chat.completions.create(
    model="openai:gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Hello"}]
)

# Accessing content
print(response.choices[0].message.content)
```

### Usage Information

The `CompletionUsage` model tracks token consumption [aisuite/framework/message.py:73-90]():
- `prompt_tokens`: Tokens in the input.
- `completion_tokens`: Tokens in the output.
- `total_tokens`: Sum of prompt and completion tokens.

**Sources:** [aisuite/framework/message.py:73-90](), [examples/client.ipynb:102-114]()

---

## Tool Calling Integration

The `Client` includes specialized logic for processing tools, including support for the Model Context Protocol (MCP) [aisuite/client.py:144-171]().

### Automatic Tool Execution

When `tools` are provided, the `Completions` class can handle an automatic execution loop if `max_turns` is specified (detailed in [Tool Calling](#6)). It processes MCP configuration dictionaries and converts them into callable tools [aisuite/client.py:184-194]().

**Sources:** [aisuite/client.py:144-194]()

---

## Error Handling

`aisuite` defines specific exception classes for different failure modes:
- `LLMError`: For general LLM/Chat completion failures [aisuite/provider.py:9-10]().
- `ASRError`: For audio transcription failures [aisuite/provider.py:16-17]().

Providers like `OpenaiProvider` wrap internal SDK exceptions in these standardized errors [aisuite/providers/openai_provider.py:50-51]().

**Sources:** [aisuite/provider.py:9-20](), [aisuite/providers/openai_provider.py:50-51]()

---

## Configuration

The `Client` can be initialized with `provider_configs` [aisuite/client.py:24-34](). This dictionary allows setting API keys and other provider-specific settings without relying solely on environment variables.

```python
client = ai.Client(provider_configs={
    "openai": {"api_key": "sk-..."},
    "azure": {"api_key": "...", "base_url": "..."}
})
```

**Sources:** [aisuite/client.py:24-52](), [examples/client.ipynb:128-131]()

---

