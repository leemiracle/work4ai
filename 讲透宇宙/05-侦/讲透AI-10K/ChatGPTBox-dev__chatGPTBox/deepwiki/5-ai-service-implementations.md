<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 5 AI Service Implementations · fetched 2026-11-19 -->

# AI Service Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/openai-provider-mappings.mjs](src/config/openai-provider-mappings.mjs)
- [src/services/apis/bard-web.mjs](src/services/apis/bard-web.mjs)
- [src/services/apis/provider-registry.mjs](src/services/apis/provider-registry.mjs)
- [src/services/apis/shared.mjs](src/services/apis/shared.mjs)
- [src/services/apis/waylaidwanderer-api.mjs](src/services/apis/waylaidwanderer-api.mjs)
- [tests/unit/services/apis/provider-registry.test.mjs](tests/unit/services/apis/provider-registry.test.mjs)
- [tests/unit/services/apis/thin-adapters.test.mjs](tests/unit/services/apis/thin-adapters.test.mjs)

</details>



This document covers the implementation details of AI service integrations within ChatGPTBox. It focuses on the specific implementation of each AI service adapter, their communication patterns, authentication mechanisms, and response processing. For information about the central API dispatch system that routes requests to these implementations, see [AI Service Integration](#3.3). For details about session management and conversation state, see [Authentication and Session Management](#5.3).

## Architecture Overview

The AI service implementations form the core integration layer between ChatGPTBox and various AI providers. Each service implementation follows a consistent pattern while handling provider-specific authentication, request formatting, and response processing.

### Service Implementation Architecture

```mermaid
graph TB
    subgraph "API Dispatch Layer"
        ROUTER["executeApi()"]
        MODEL_DETECT["Model Detection"]
    end
    
    subgraph "Common Utilities"
        SHARED["shared.mjs"]
        ABORT["setAbortController()"]
        RECORD["pushRecord()"]
        FETCH_SSE["fetchSSE()"]
    end
    
    subgraph "Web-based Services"
        CHATGPT_WEB["generateAnswersWithChatgptWebApi()"]
        CLAUDE_WEB["generateAnswersWithClaudeWebApi()"]
        MOONSHOT_WEB["generateAnswersWithMoonshotWebApi()"]
        BING_WEB["generateAnswersWithBingWebApi()"]
        BARD_WEB["generateAnswersWithBardWebApi()"]
    end
    
    subgraph "API-based Services"
        OPENAI_API["generateAnswersWithChatgptApi()"]
        CLAUDE_API["generateAnswersWithClaudeApi()"]
        AZURE_API["generateAnswersWithAzureOpenaiApi()"]
        CUSTOM_API["generateAnswersWithCustomApi()"]
        OPENAI_COMPAT["generateAnswersWithOpenAICompatibleApi()"]
    end
    
    subgraph "Authentication Handlers"
        TOKENS["Access Tokens"]
        SESSION_KEYS["Session Keys"]
        API_KEYS["API Keys"]
        ARKOSE["Arkose Token Generation"]
    end
    
    subgraph "Response Processing"
        SSE_HANDLER["SSE Stream Processing"]
        WS_HANDLER["WebSocket Processing"]
        JSON_PARSER["Response Parsing"]
        SESSION_UPDATE["Session State Updates"]
    end
    
    ROUTER --> MODEL_DETECT
    MODEL_DETECT --> CHATGPT_WEB
    MODEL_DETECT --> CLAUDE_WEB
    MODEL_DETECT --> MOONSHOT_WEB
    MODEL_DETECT --> BING_WEB
    MODEL_DETECT --> BARD_WEB
    MODEL_DETECT --> OPENAI_API
    MODEL_DETECT --> CLAUDE_API
    MODEL_DETECT --> AZURE_API
    MODEL_DETECT --> CUSTOM_API
    MODEL_DETECT --> OPENAI_COMPAT
    
    SHARED --> ABORT
    SHARED --> RECORD
    SHARED --> FETCH_SSE
    
    CHATGPT_WEB --> ABORT
    CHATGPT_WEB --> RECORD
    CHATGPT_WEB --> FETCH_SSE
    CLAUDE_WEB --> ABORT
    OPENAI_API --> ABORT
    OPENAI_API --> FETCH_SSE
    OPENAI_COMPAT --> ABORT
    
    CHATGPT_WEB --> ARKOSE
    CHATGPT_WEB --> TOKENS
    CLAUDE_WEB --> SESSION_KEYS
    OPENAI_API --> API_KEYS
    OPENAI_COMPAT --> API_KEYS
    
    CHATGPT_WEB --> SSE_HANDLER
    CHATGPT_WEB --> WS_HANDLER
    OPENAI_API --> SSE_HANDLER
    CLAUDE_API --> SSE_HANDLER
    OPENAI_COMPAT --> SSE_HANDLER
    
    SSE_HANDLER --> JSON_PARSER
    WS_HANDLER --> JSON_PARSER
    JSON_PARSER --> SESSION_UPDATE
```

**Sources:** [src/services/apis/chatgpt-web.mjs:214-449](), [src/services/apis/openai-api.mjs:98-196](), [src/services/apis/shared.mjs:35-76](), [src/services/apis/bard-web.mjs:11-36]()

## Common Implementation Patterns

All AI service implementations follow a standardized pattern for handling requests, managing state, and processing responses.

### Standard Function Signature

Each service implementation follows this pattern:

| Parameter | Type | Description |
|-----------|------|-------------|
| `port` | `Browser.Runtime.Port` | Communication channel with content script |
| `question` | `string` | User input text |
| `session` | `Session` | Conversation state and history |
| `authToken` | `string` / `cookies` | Service-specific authentication |

### Abort Controller Pattern

The `setAbortController` utility in `shared.mjs` manages the lifecycle of a request, listening for `stop` messages from the UI to abort the fetch signal.

```mermaid
graph LR
    subgraph "setAbortController Flow"
        PORT["port"]
        CONTROLLER["AbortController"]
        CLEANUP["cleanController()"]
        MESSAGE_LISTENER["messageListener"]
        DISCONNECT_LISTENER["disconnectListener"]
    end
    
    PORT --> CONTROLLER
    CONTROLLER --> MESSAGE_LISTENER
    CONTROLLER --> DISCONNECT_LISTENER
    MESSAGE_LISTENER --> CLEANUP
    DISCONNECT_LISTENER --> CLEANUP
    
    subgraph "Usage in Services"
        CHATGPT["chatgpt-web.mjs:215-224"]
        OPENAI["openai-api.mjs:117"]
        COMPAT["openai-api.mjs:220"]
        WAYLAID["waylaidwanderer-api.mjs:12"]
    end
    
    CONTROLLER --> CHATGPT
    CONTROLLER --> OPENAI
    CONTROLLER --> COMPAT
    CONTROLLER --> WAYLAID
```

**Sources:** [src/services/apis/shared.mjs:35-76](), [src/services/apis/chatgpt-web.mjs:215-224](), [src/services/apis/openai-api.mjs:117](), [src/services/apis/waylaidwanderer-api.mjs:12]()

### Response Processing Flow

```mermaid
sequenceDiagram
    participant CS as "Content Script"
    participant Port as "Runtime Port"
    participant Service as "AI Service"
    participant SSE as "fetchSSE"
    participant AI as "AI Provider"
    
    CS->>Port: Send question
    Port->>Service: generateAnswersWithXXX()
    Service->>SSE: Initialize stream
    SSE->>AI: HTTP Request
    
    loop Streaming Response
        AI->>SSE: SSE Message
        SSE->>Service: onMessage()
        Service->>Service: Parse & accumulate
        Service->>Port: postMessage({answer, done: false})
        Port->>CS: Update UI
    end
    
    AI->>SSE: [DONE]
    SSE->>Service: onMessage('[DONE]')
    Service->>Service: pushRecord()
    Service->>Port: postMessage({done: true, session})
    Port->>CS: Finalize response
```

**Sources:** [src/services/apis/openai-api.mjs:150-181](), [src/services/apis/shared.mjs:78-85](), [src/services/apis/waylaidwanderer-api.mjs:37-64]()

## API Service Framework

The extension uses a flexible framework to support numerous OpenAI-compatible providers through a registry and thin-adapter pattern.

### Provider Registry and Resolution

The `provider-registry.mjs` defines built-in providers like DeepSeek, Mistral, and Ollama, and handles the resolution of custom provider configurations.

| Function | Role |
|----------|------|
| `resolveProviderIdFromLegacyModelName` | Maps legacy model strings to provider IDs [src/services/apis/provider-registry.mjs:122-154]() |
| `resolveOpenAICompatibleRequest` | Resolves the final URL and API key for a session [src/services/apis/provider-registry.mjs:226-267]() |
| `getProviderById` | Retrieves provider metadata from the template [src/services/apis/provider-registry.mjs:304-307]() |

### Thin-Adapter Pattern

Most modern API integrations (DeepSeek, NVIDIA NIM, Moonshot, etc.) use the `generateAnswersWithOpenAICompatibleApi` function, which acts as a thin adapter over the standard OpenAI schema.

**Sources:** [src/services/apis/provider-registry.mjs:11-114](), [src/services/apis/openai-api.mjs:209-322](), [tests/unit/services/apis/thin-adapters.test.mjs:30-90]()

For more details on API integration patterns, see [API Service Framework](#5.2).

## Web-based Service Implementations

Web-based services integrate with AI providers through their web interfaces, handling complex authentication flows and session management.

### ChatGPT Web Integration

The `generateAnswersWithChatgptWebApi` function handles the most complex integration, supporting both Server-Sent Events and WebSocket communication. For details, see [ChatGPT Web Integration](#5.1).

### Authentication and Session Management

Different services use various authentication approaches based on their provider requirements.

| Service | Auth Mechanism | Source |
|---------|----------------|--------|
| ChatGPT Web | Access Token + Arkose | [src/services/apis/chatgpt-web.mjs:64-95]() |
| Bard (Gemini) Web | Cookies | [src/services/apis/bard-web.mjs:19]() |
| OpenAI API | Bearer Token | [src/services/apis/openai-api.mjs:142]() |
| Waylaidwanderer | JSON Payload | [src/services/apis/waylaidwanderer-api.mjs:26-31]() |

For details on session lifecycles, see [Authentication and Session Management](#5.3).

## Streaming Response Processing

All services implement real-time streaming to provide immediate user feedback.

### SSE Message Processing Pattern

```mermaid
graph TB
    subgraph "fetchSSE Event Handlers"
        ON_MESSAGE["onMessage(message)"]
        ON_START["onStart()"]
        ON_END["onEnd()"]
        ON_ERROR["onError(resp)"]
    end
    
    subgraph "Message Processing Flow"
        JSON_PARSE["JSON.parse(message)"]
        CONTENT_EXTRACT["Extract content/delta"]
        ANSWER_UPDATE["answer += content"]
        PORT_MESSAGE["port.postMessage()"]
    end
    
    subgraph "Completion Detection"
        DONE_CHECK["message === '[DONE]'"]
        FINISH_REASON["data.choices[0].finish_reason"]
        PUSH_RECORD["pushRecord(session, question, answer)"]
    end
    
    ON_MESSAGE --> JSON_PARSE
    JSON_PARSE --> CONTENT_EXTRACT
    CONTENT_EXTRACT --> ANSWER_UPDATE
    ANSWER_UPDATE --> PORT_MESSAGE
    
    ON_MESSAGE --> DONE_CHECK
    ON_MESSAGE --> FINISH_REASON
    DONE_CHECK --> PUSH_RECORD
    FINISH_REASON --> PUSH_RECORD
```

**Sources:** [src/services/apis/openai-api.mjs:150-181](), [src/services/apis/shared.mjs:78-85](), [src/utils/fetch-sse.mjs]()

---

