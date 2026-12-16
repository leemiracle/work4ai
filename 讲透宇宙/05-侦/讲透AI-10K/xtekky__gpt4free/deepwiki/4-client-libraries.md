<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 4 Client Libraries · fetched 2026-11-19 -->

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

