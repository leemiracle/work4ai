<!-- source: DeepWiki mcp.deepwiki.com · repo 869413421/ai-moive-studio · page 3 AI Provider System · fetched 2026-11-12 -->

# AI Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/services/api_key.py
- backend/src/services/provider/base.py
- backend/src/services/provider/custom_provider.py
- backend/src/services/provider/deepseek_provider.py
- backend/src/services/provider/factory.py
- backend/src/services/provider/openai_provider.py
- backend/src/services/provider/siliconflow_provider.py
- backend/src/services/provider/volcengine_provider.py
- frontend/src/services/api.js
- frontend/src/stores/auth.js
- frontend/src/tests/unit/services/api-auth.test.js

</details>



The **AI Provider System** is a unified abstraction layer designed to decouple the platform's business logic from specific AI model vendors. It provides a standardized interface for text generation (LLM), image synthesis, and audio production, allowing the platform to route requests across multiple backends such as SiliconFlow, DeepSeek, OpenAI, and Volcengine.

### System Architecture

The system is built on a factory pattern that instantiates provider-specific wrappers. These wrappers implement a common interface, ensuring that higher-level services (like the Director Engine or Movie Studio) can remain agnostic of the underlying API protocols.

#### Provider Entity Mapping
The following diagram illustrates how the abstract provider concepts map to specific classes and factory logic within the codebase.

**Provider Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Request"]
        B["Image Request"]
        C["Audio Request"]
    end

    subgraph "Code Entity Space (backend/src/services/provider/)"
        D["ProviderFactory"]
        E["BaseLLMProvider (ABC)"]
        
        F["SiliconFlowProvider"]
        G["OpenAIProvider"]
        H["DeepSeekProvider"]
        I["VolcengineProvider"]
        J["CustomProvider"]
        K["VectorEngineProvider"]

        D -- "creates" --> F
        D -- "creates" --> G
        D -- "creates" --> H
        D -- "creates" --> I
        D -- "creates" --> J
        D -- "creates" --> K

        F & G & H & I & J & K -- "implements" --> E
    end

    A --> D
    B --> D
    C --> D
```
**Sources:** [backend/src/services/provider/factory.py:11-34](), [backend/src/services/provider/base.py:94-138]()

### Core Components

#### 1. Provider Abstraction
All providers inherit from `BaseLLMProvider` [backend/src/services/provider/base.py:94](), which enforces three primary asynchronous methods:
*   `completions()`: For chat and text generation [backend/src/services/provider/base.py:103-112]().
*   `generate_image()`: For text-to-image tasks [backend/src/services/provider/base.py:115-124]().
*   `generate_audio()`: For text-to-speech (TTS) tasks [backend/src/services/provider/base.py:126-137]().

This layer also includes a `log_provider_call` decorator that automatically records request parameters, base URLs, and response latencies for debugging [backend/src/services/provider/base.py:13-61]().

For a deep dive into specific implementations like Gemini support or concurrency handling, see **[Provider Abstraction & Implementations](#3.1)**.

#### 2. API Key & Configuration Management
The system supports multi-tenancy by allowing users to provide their own API keys. Keys are managed via the `APIKeyService` [backend/src/services/api_key.py:20](), which handles:
*   **Encryption at Rest**: Keys are encrypted before being stored in the database [backend/src/services/api_key.py:55]().
*   **Usage Tracking**: The system increments `usage_count` every time a key is successfully utilized [backend/src/services/api_key.py:213-231]().
*   **Dynamic Model Discovery**: Certain providers (like SiliconFlow) support fetching available models directly from their `/v1/models` endpoint [backend/src/services/api_key.py:258-270]().

For details on encryption, CRUD operations, and the frontend settings view, see **[API Key Management](#3.2)**.

### Request Routing Flow
The platform uses a `ProviderFactory` to resolve which concrete class to use based on the user's selected configuration.

**Request Lifecycle**
```mermaid
sequenceDiagram
    participant App as Task/Service
    participant Factory as ProviderFactory
    participant DB as APIKey Table
    participant Prov as ConcreteProvider
    participant External as External AI API

    App->>DB: Fetch APIKey (provider, key, base_url)
    DB-->>App: Key Data
    App->>Factory: create(provider, key, base_url)
    Factory->>Prov: __init__(api_key, base_url)
    Prov-->>Factory: Instance
    Factory-->>App: BaseLLMProvider Instance
    App->>Prov: completions(model, messages)
    Prov->>External: POST /v1/chat/completions
    External-->>Prov: JSON Response
    Prov-->>App: Normalized Result
```
**Sources:** [backend/src/services/provider/factory.py:14-31](), [backend/src/services/api_key.py:233-255](), [backend/src/services/provider/siliconflow_provider.py:39-56]()

### Key Implementation Details

| Feature | Description | File Reference |
|:---|:---|:---|
| **Concurrency Control** | Uses `asyncio.Semaphore` to limit simultaneous requests per provider instance. | [backend/src/services/provider/custom_provider.py:35]() |
| **Response Normalization** | The `CustomProvider` wraps non-standard responses (like Gemini) into OpenAI-compatible objects. | [backend/src/services/provider/custom_provider.py:93-162]() |
| **Sanitized Logging** | Logs are automatically truncated and sensitive info is scrubbed via `_sanitize_for_log`. | [backend/src/services/provider/base.py:64-75]() |
| **Timeout Policy** | Default 300-second (5-minute) timeout for long-running generation tasks. | [backend/src/services/provider/volcengine_provider.py:28]() |

**Sources:** [backend/src/services/provider/custom_provider.py:35-162](), [backend/src/services/provider/base.py:64-75](), [backend/src/services/provider/volcengine_provider.py:28]()

---
*   **Next: [Provider Abstraction & Implementations](#3.1)** — Detailed look at class hierarchies and specific vendor logic.
*   **Next: [API Key Management](#3.2)** — Security, storage, and frontend configuration of provider credentials.

---

