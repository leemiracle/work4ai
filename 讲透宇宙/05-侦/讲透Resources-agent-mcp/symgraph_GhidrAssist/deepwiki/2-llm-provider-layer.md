<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssist · page 2 LLM Provider Layer · fetched 2026-11-16 -->

# LLM Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/apiprovider/APIProvider.java](src/main/java/ghidrassist/apiprovider/APIProvider.java)
- [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java](src/main/java/ghidrassist/apiprovider/APIProviderConfig.java)
- [src/main/java/ghidrassist/apiprovider/factory/GeminiOAuthProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/GeminiOAuthProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java](src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java)
- [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java](src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java)
- [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java](src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java)

</details>



The **LLM Provider Layer** is the foundational subsystem of GhidrAssist responsible for all communication with Large Language Models. It provides a unified interface that abstracts away the differences between various AI platforms (e.g., OpenAI, Anthropic, local Ollama instances), handling network transport, request serialization, streaming response aggregation, and authentication.

### Provider Abstraction & Factory Pattern

At the heart of this layer is the `APIProvider` abstract class [src/main/java/ghidrassist/apiprovider/APIProvider.java:24-24](). It defines the contract for chat completions, streaming, and tool execution. Providers are instantiated via a `ProviderRegistry` [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:14-14]() which uses specific factories for each `ProviderType` [src/main/java/ghidrassist/apiprovider/APIProvider.java:25-38]().

#### Provider Architecture

```mermaid
graph TD
    subgraph "API Provider Framework"
        Registry["ProviderRegistry"]
        Config["APIProviderConfig"]
        Base["APIProvider (Abstract)"]
        
        Registry -- "creates" --> Base
        Config -- "configures" --> Registry
    end

    subgraph "Concrete Implementations"
        OpenAI["OpenAIPlatformApiProvider"]
        Anthropic["AnthropicPlatformApiProvider"]
        Ollama["OllamaProvider"]
        Gemini["GeminiOAuthProvider"]
    end

    Base <|-- OpenAI
    Base <|-- Anthropic
    Base <|-- Ollama
    Base <|-- Gemini

    subgraph "Capabilities"
        Chat["ChatProvider"]
        Func["FunctionCallingProvider"]
        Embed["EmbeddingProvider"]
    end

    Base ..|> Chat
    Base ..|> Func
    Base ..|> Embed
```
**Sources:** [src/main/java/ghidrassist/apiprovider/APIProvider.java:24-105](), [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:14-139](), [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java:7-53]()

---

### Key Components

| Component | Description |
| :--- | :--- |
| `APIProvider` | The base class for all LLM backends, implementing `ChatProvider` [src/main/java/ghidrassist/apiprovider/APIProvider.java:24-24](). |
| `APIProviderConfig` | Data object holding connection details like API keys, URLs, and model names [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java:13-21](). |
| `ProviderRegistry` | A singleton registry that maps `ProviderType` to its respective `APIProviderFactory` [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:16-32](). |
| `ReasoningConfig` | Manages "thinking" or "reasoning" effort levels for models like OpenAI o1 or Claude 3.7 [src/main/java/ghidrassist/apiprovider/APIProvider.java:81-94](). |
| `RetryHandler` | Implements exponential backoff and rate-limit handling for API requests [src/main/java/ghidrassist/apiprovider/APIProvider.java:65-65](). |

---

### LLM Request Flow (Code to Provider Space)

This diagram illustrates how a request from the Ghidra environment (Code Space) is transformed into an LLM-compatible format (Provider Space).

```mermaid
sequenceDiagram
    participant UI as GhidrAssistUI
    participant TC as TabController
    participant Client as LlmApiClient
    participant Factory as ProviderRegistry
    participant Provider as APIProvider (Concrete)

    UI->>TC: User submits query
    TC->>Client: executeQuery(messages)
    Client->>Factory: createProvider(config)
    Factory-->>Client: Returns OpenAI/Anthropic/etc Provider
    Client->>Provider: streamChatCompletion(messages, handler)
    Provider->>Provider: buildClient() (OkHttpClient)
    Provider->>External LLM: HTTP POST (JSON Payload)
```
**Sources:** [src/main/java/ghidrassist/apiprovider/APIProvider.java:96-98](), [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:66-80](), [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java:126-132]()

---

### Supported Providers & Capabilities
GhidrAssist supports a wide range of providers, from commercial APIs to local runners. Each provider may implement different capability interfaces depending on whether they support function calling (tools), embeddings, or streaming.

For details on specific provider implementations and how they normalize tool calls, see **[Supported Providers & Capabilities](#2.1)**.

### OAuth Authentication & Token Management
For providers like Google Gemini and OpenAI (OAuth mode), GhidrAssist includes a sophisticated authentication stack. This includes a local `OAuthCallbackServer` to capture browser redirects and managers for token refresh and persistence.

For details on the OAuth handshake and credential storage, see **[OAuth Authentication & Token Management](#2.2)**.

### Resilience & Error Handling
Network communication is inherently unreliable. The provider layer includes a robust `RetryHandler` that understands different failure modes—distinguishing between transient network errors, authentication failures, and rate limits.

For details on the exception hierarchy and reasoning configurations, see **[Resilience, Error Handling & Reasoning Config](#2.3)**.

---
**Sources:**
- [src/main/java/ghidrassist/apiprovider/APIProvider.java:24-166]()
- [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java:7-149]()
- [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:1-157]()
- [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java:35-132]()
- [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java:25-120]()

---

