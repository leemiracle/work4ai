<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 4 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/[provider]/[...path]/route.ts](app/api/[provider]/[...path]/route.ts)
- [app/api/auth.ts](app/api/auth.ts)
- [app/client/api.ts](app/client/api.ts)
- [app/client/platforms/alibaba.ts](app/client/platforms/alibaba.ts)
- [app/client/platforms/anthropic.ts](app/client/platforms/anthropic.ts)
- [app/client/platforms/baidu.ts](app/client/platforms/baidu.ts)
- [app/client/platforms/bytedance.ts](app/client/platforms/bytedance.ts)
- [app/client/platforms/glm.ts](app/client/platforms/glm.ts)
- [app/client/platforms/google.ts](app/client/platforms/google.ts)
- [app/client/platforms/iflytek.ts](app/client/platforms/iflytek.ts)
- [app/client/platforms/moonshot.ts](app/client/platforms/moonshot.ts)
- [app/client/platforms/openai.ts](app/client/platforms/openai.ts)
- [app/client/platforms/tencent.ts](app/client/platforms/tencent.ts)
- [app/client/platforms/xai.ts](app/client/platforms/xai.ts)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/store/access.ts](app/store/access.ts)
- [app/utils/chat.ts](app/utils/chat.ts)

</details>



NextChat integrates with 15+ Large Language Model providers through a sophisticated abstraction system that enables seamless communication with diverse LLM services. The integration architecture consists of three main layers: an API abstraction framework, provider-specific implementations, and a server-side proxy system that handles authentication and request routing.

This page provides an overview of NextChat's LLM integration architecture. For detailed information, see:
- [Client API Architecture](#4.1) — Core interfaces and factory patterns.
- [Provider Implementations](#4.2) — Specific LLM provider integrations.
- [Server-Side Proxy & Authentication](#4.3) — Request routing and security.
- [Message Assembly & Context Management](#4.4) — Message preparation and memory.

## Overview

NextChat's LLM integration supports major providers including OpenAI/Azure, Google Gemini, Anthropic Claude, and numerous Chinese LLM services. The system abstracts provider-specific implementation details behind a unified interface, allowing users to switch between different models and services without changing their workflow.

### Supported Providers

| Provider | Implementation | Base URL Constant | Service Provider Enum |
|----------|---------------|-------------------|------------------|
| OpenAI | `ChatGPTApi` | `OPENAI_BASE_URL` | `ServiceProvider.OpenAI` |
| Azure OpenAI | `ChatGPTApi` | - | `ServiceProvider.Azure` |
| Google Gemini | `GeminiProApi` | `GEMINI_BASE_URL` | `ServiceProvider.Google` |
| Anthropic Claude | `ClaudeApi` | `ANTHROPIC_BASE_URL` | `ServiceProvider.Anthropic` |
| Baidu Ernie | `ErnieApi` | `BAIDU_BASE_URL` | `ServiceProvider.Baidu` |
| ByteDance Doubao | `DoubaoApi` | `BYTEDANCE_BASE_URL` | `ServiceProvider.ByteDance` |
| Alibaba Qwen | `QwenApi` | `ALIBABA_BASE_URL` | `ServiceProvider.Alibaba` |
| Moonshot | `MoonshotApi` | `MOONSHOT_BASE_URL` | `ServiceProvider.Moonshot` |
| iFlytek Spark | `SparkApi` | `IFLYTEK_BASE_URL` | `ServiceProvider.Iflytek` |
| DeepSeek | `DeepSeekApi` | `DEEPSEEK_BASE_URL` | `ServiceProvider.DeepSeek` |
| xAI Grok | `XAIApi` | `XAI_BASE_URL` | `ServiceProvider.XAI` |
| ChatGLM | `ChatGLMApi` | `CHATGLM_BASE_URL` | `ServiceProvider.ChatGLM` |
| SiliconFlow | `SiliconflowApi` | `SILICONFLOW_BASE_URL` | `ServiceProvider.SiliconFlow` |
| 302.AI | `Ai302Api` | `AI302_BASE_URL` | `ServiceProvider["302.AI"]` |

Sources: [app/constant.ts:14-39](), [app/constant.ts:120-137](), [app/client/api.ts:14-27]()

## Architecture Overview

### LLM Integration Architecture

```mermaid
graph TD
    subgraph "Client Layer"
        UI["Chat UI Components"]
        CHAT_STORE["useChatStore"]
        ACCESS_STORE["useAccessStore"]
    end
    
    subgraph "API Abstraction Layer"
        CLIENT_API["ClientApi Class"]
        LLM_API["LLMApi Interface"]
    end
    
    subgraph "Provider Implementations"
        CHATGPT["ChatGPTApi"]
        GEMINI["GeminiProApi"]
        CLAUDE["ClaudeApi"]
        QWEN["QwenApi"]
        DOUBAO["DoubaoApi"]
        OTHER_IMPLS["...Other APIs"]
    end
    
    subgraph "Server-Side Proxies"
        PROXY_ROUTE["/api/[provider]/[...path]"]
        AUTH_FUNC["auth() function"]
    end
    
    subgraph "External LLM Services"
        OPENAI_API["OpenAI API"]
        GOOGLE_API["Google AI API"]
        CHINESE_APIS["Chinese LLM APIs"]
    end
    
    UI --> CHAT_STORE
    CHAT_STORE --> CLIENT_API
    ACCESS_STORE --> CLIENT_API
    
    CLIENT_API --> LLM_API
    
    LLM_API --> CHATGPT
    LLM_API --> GEMINI
    LLM_API --> CLAUDE
    LLM_API --> QWEN
    LLM_API --> DOUBAO
    LLM_API --> OTHER_IMPLS
    
    CHATGPT --> PROXY_ROUTE
    GEMINI --> PROXY_ROUTE
    CLAUDE --> PROXY_ROUTE
    
    PROXY_ROUTE --> AUTH_FUNC
    AUTH_FUNC --> OPENAI_API
    AUTH_FUNC --> GOOGLE_API
    AUTH_FUNC --> CHINESE_APIS
```

Sources: [app/client/api.ts:136-183](), [app/constant.ts:59-78](), [app/api/auth.ts:27-129]()

### Core Components

The LLM integration system consists of three main layers:

#### 1. API Abstraction Framework
The `LLMApi` abstract class defines a unified interface that all provider implementations must follow. This ensures that the frontend can interact with any model using the same method signatures for `chat`, `speech`, and `usage`.

```typescript
export abstract class LLMApi {
  abstract chat(options: ChatOptions): Promise<void>;
  abstract speech(options: SpeechOptions): Promise<ArrayBuffer>;
  abstract usage(): Promise<LLMUsage>;
  abstract models(): Promise<LLMModel[]>;
}
```

The `ClientApi` class serves as a factory that instantiates the appropriate provider based on the `ModelProvider` enum.

Sources: [app/client/api.ts:108-113](), [app/client/api.ts:136-183]()

#### 2. Provider Implementations
Each LLM service has a dedicated implementation class that extends `LLMApi`. These classes handle provider-specific request payloads, URL construction, and response parsing.
- `ChatGPTApi`: Implements OpenAI and Azure OpenAI protocols [app/client/platforms/openai.ts:82]().
- `GeminiProApi`: Implements Google's Generative Language API [app/client/platforms/google.ts:32]().
- `ClaudeApi`: Implements Anthropic's message protocol [app/client/platforms/anthropic.ts:76]().

#### 3. Server-Side Proxy System
For web deployments, NextChat uses a proxy system to avoid CORS issues and protect API keys. The routing is handled dynamically through `/api/[provider]/[...path]`.
- Authentication is enforced via the `auth` function [app/api/auth.ts:27]().
- Server-side environment variables are injected as fallback API keys if the user hasn't provided their own [app/api/auth.ts:57-114]().

## Request Flow

### Chat Request Flow

```mermaid
sequenceDiagram
    participant User
    participant Store["useChatStore"]
    participant ClientAPI["ClientApi"]
    participant LLMImpl["LLMApi Implementation"]
    participant APIProxy["/api/[provider]/..."]
    participant Auth["auth()"]
    participant LLMService["External LLM API"]

    User->>Store: "Submit Message"
    Store->>ClientAPI: "new ClientApi(provider)"
    ClientAPI->>LLMImpl: "llm.chat(options)"
    LLMImpl->>APIProxy: "fetch(path, payload)"
    APIProxy->>Auth: "auth(req, provider)"
    
    Note over Auth: Injects Server API Key if needed
    
    Auth->>LLMService: "Forward Request"
    LLMService-->>LLMImpl: "Stream SSE Chunks"
    LLMImpl-->>Store: "onUpdate(message)"
    Store-->>User: "Render Text"
```

The request flow leverages several key functions:
- `getHeaders()`: Builds authentication headers based on provider type [app/client/api.ts:244]().
- `stream()` / `streamWithThink()`: Utility functions to handle Server-Sent Events (SSE) and reasoning models [app/utils/chat.ts:175]().

Sources: [app/client/api.ts:244-366](), [app/api/auth.ts:27-129](), [app/utils/chat.ts:175-390]()

## Authentication and Configuration

### Authentication Logic
The `auth` function in `app/api/auth.ts` is the gatekeeper for all server-side requests. It checks for:
1. **Access Codes**: Validates the `CODE` environment variable against the user's provided access code [app/api/auth.ts:42]().
2. **User API Keys**: If the user provides their own key, it is passed through [app/api/auth.ts:122]().
3. **System API Keys**: If no user key is present, it injects the key configured on the server (e.g., `OPENAI_API_KEY`, `GOOGLE_API_KEY`) [app/api/auth.ts:69-114]().

### Configuration Management
- **Client-Side**: Managed by `useAccessStore`, which persists user keys and endpoint preferences [app/store/access.ts:156]().
- **Server-Side**: Managed by `getServerSideConfig`, which reads environment variables to control feature flags like `HIDE_USER_API_KEY` or `DISABLE_GPT4` [app/config/server.ts:132]().

Sources: [app/api/auth.ts:27-129](), [app/store/access.ts:156-283](), [app/config/server.ts:132-278]()

## Advanced Features

### Multimodal and Vision Support
NextChat automatically detects vision-capable models using regex patterns. When a vision model is active, images are pre-processed:
- `preProcessImageContent`: Converts image URLs to Base64 or handles uploads [app/utils/chat.ts:96]().
- `compressImage`: Reduces image size before sending to save tokens [app/utils/chat.ts:15]().

### Tool Integration (MCP & Plugins)
The integration layer supports tool calling by converting NextChat plugins into the format expected by the provider (e.g., OpenAI's `tools` or Google's `functionDeclarations`).
- `usePluginStore.getAsTools()`: Bridges the internal plugin state to the LLM-compatible tool definition [app/client/platforms/openai.ts:17]().

Sources: [app/utils/chat.ts:15-103](), [app/client/platforms/openai.ts:218-245]()

---

