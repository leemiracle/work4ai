<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 5 AI Integration · fetched 2026-11-12 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/services/ai_clients/anthropic_client.py
- backend/app/services/ai_clients/gemini_client.py
- backend/app/services/ai_clients/openai_client.py
- backend/app/services/ai_service.py
- backend/app/services/chapter_context_service.py
- backend/app/services/prompt_service.py

</details>



This page documents how AI services are integrated throughout MuMuAINovel. It covers the core `AIService` abstraction layer, provider management, connection pooling, streaming architecture, and error handling patterns. For specific sub-topics, see:
- Provider configuration and API key management: [AI Provider Configuration](#5.4)
- Prompt template system: [Prompt System](#5.2)
- MCP plugin architecture: [MCP Plugin System](#5.3)
- Server-Sent Events (SSE) for streaming: [Server-Sent Events (SSE) for Streaming](#5.5)

The AI integration layer serves as the foundation for all AI-powered features in the system, including world building, character generation, outline creation, and chapter writing.

---

## Core Architecture Overview

The AI integration is built around the `AIService` class, which provides a unified interface to multiple LLM providers while handling connection pooling, rate limiting, retry logic, and format validation.

### AIService Class Structure

```mermaid
classDiagram
    class AIService {
        +api_provider: str
        +default_model: str
        +user_id: str
        +db_session: AsyncSession
        -enable_mcp: bool
        -_openai_provider: OpenAIProvider
        -_anthropic_provider: AnthropicProvider
        -_gemini_provider: GeminiProvider
        +generate_text(prompt, provider, model) Dict
        +generate_text_stream(prompt, provider, model) AsyncGenerator
        +generate_text_with_mcp(prompt, mcp_max_rounds) Dict
        +call_with_json_retry(prompt, max_retries) Dict|List
        -_get_provider(provider) BaseAIProvider
        -_clean_json_response(text) str
        -_add_json_format_hint(original_prompt, failed_response) str
    }
    
    class BaseAIProvider {
        <<interface>>
        +generate_text()
        +generate_text_stream()
    }
    
    class OpenAIProvider {
        -client: OpenAIClient
    }
    
    class OpenAIClient {
        -api_key: str
        -base_url: str
        -http_client: httpx.AsyncClient
    }
    
    AIService --> OpenAIProvider
    AIService --> AnthropicProvider
    AIService --> GeminiProvider
    OpenAIProvider --|> BaseAIProvider
    OpenAIProvider --> OpenAIClient
```

**Sources:** [backend/app/services/ai_service.py:37-125](), [backend/app/services/ai_service.py:156-165]()

---

## Provider Abstraction Layer

The `AIService` class abstracts away provider-specific implementation details using a Provider pattern. It standardizes naming via `normalize_provider` and routes requests to specific implementations like `OpenAIProvider`, `AnthropicProvider`, or `GeminiProvider`.

### Provider Initialization Flow

```mermaid
sequenceDiagram
    participant App as "Application/User"
    participant AIS as "AIService.__init__"
    participant Norm as "normalize_provider"
    participant OAI as "OpenAIProvider"
    participant OAC as "OpenAIClient"
    
    App->>AIS: Initialize(api_provider, api_key, ...)
    AIS->>Norm: normalize_provider("mumu")
    Norm-->>AIS: "openai"
    
    alt Provider is OpenAI
        AIS->>OAC: Initialize(api_key, base_url, config)
        Note over OAC: Uses global httpx client pool
        OAC-->>AIS: client_instance
        AIS->>OAI: Initialize(client_instance)
        OAI-->>AIS: _openai_provider
    end
    
    Note over AIS: ✅ AIService ready
```

**Sources:** [backend/app/services/ai_service.py:30-34](), [backend/app/services/ai_service.py:88-125](), [backend/app/services/ai_clients/openai_client.py:11-18]()

---

## HTTP Client Pooling Architecture

To optimize performance, the system implements global HTTP client pooling via `cleanup_all_clients` and provider-specific client classes (e.g., `OpenAIClient`, `AnthropicClient`, `GeminiClient`).

### Connection Pool Management

| Component | Code Entity | Purpose |
|-----------|--------------|---------|
| **Pool Manager** | `cleanup_http_clients` | Manages lifecycle of underlying `httpx.AsyncClient` instances [backend/app/services/ai_service.py:25-25]() |
| **Config** | `AIClientConfig` | Defines timeout and retry parameters for all clients [backend/app/services/ai_config.py:12-45]() |
| **Default Config** | `default_config` | 60s timeout, 3 max retries, exponential backoff [backend/app/services/ai_config.py:12-45]() |
| **Provider Logic** | `BaseAIProvider` | Abstract base for provider-specific API call logic [backend/app/services/ai_providers/base_provider.py:1-21]() |

**Sources:** [backend/app/services/ai_service.py:17-25](), [backend/app/services/ai_config.py:12-45]()

---

## Generation Methods

The `AIService` provides multiple generation methods tailored for different reliability and interactivity requirements:

### Method Comparison

| Method | Return Type | Streaming | Use Case |
|--------|------------|-----------|----------|
| `generate_text()` | `Dict[str, Any]` | No | Standard one-off generation [backend/app/services/ai_service.py:194-230]() |
| `generate_text_stream()` | `AsyncGenerator[str, None]` | Yes | Real-time chapter writing and world building [backend/app/services/ai_service.py:232-269]() |
| `generate_text_with_mcp()` | `Dict[str, Any]` | No | Tool-augmented generation (web search, file access) [backend/app/services/ai_service.py:271-337]() |
| `call_with_json_retry()` | `Dict \| List` | No | Strict structured data generation (Characters, Outlines) [backend/app/services/ai_service.py:271-337]() |

**Sources:** [backend/app/services/ai_service.py:194-337]()

---

## Streaming Architecture

The streaming implementation uses `AsyncGenerator` to yield text chunks as they arrive from the provider. This is heavily utilized in the Project Wizard and Chapter Generation.

### Streaming Generation Flow

```mermaid
sequenceDiagram
    participant API as "wizard_stream.py"
    participant AIS as "AIService.generate_text_stream"
    participant Prov as "OpenAIProvider"
    participant Client as "OpenAIClient"
    participant Remote as "LLM API"
    
    API->>AIS: generate_text_stream(prompt, model)
    AIS->>Prov: generate_text_stream(prompt, model, ...)
    Prov->>Client: chat_completion_stream(messages, ...)
    Client->>Remote: POST /v1/chat/completions (stream=true)
    
    loop Chunks
        Remote-->>Client: data: {"choices": [{"delta": {"content": "..."}}]}
        Client-->>Prov: yield chunk
        Prov-->>AIS: yield chunk
        AIS-->>API: yield chunk
        Note over API: Send via SSE to Frontend
    end
```

**Key Implementation Details:**
- **Cleaning:** `clean_json_response` is used to strip markdown artifacts like ` ```json ` from AI output [backend/app/services/json_helper.py:22-22]().
- **Progress Tracking:** The `WizardProgressTracker` in `wizard_stream.py` manages percentage updates and heartbeats during the stream [backend/app/api/wizard_stream.py:37-42]().
- **Context Construction:** The `ChapterContextService` uses the RTCO framework to build rich prompts for streaming generation [backend/app/services/chapter_context_service.py:1-31]().

**Sources:** [backend/app/services/ai_service.py:232-269](), [backend/app/services/ai_clients/openai_client.py:89-106](), [backend/app/services/chapter_context_service.py:22-31]()

---

## JSON Retry Mechanism

MuMuAINovel relies on structured JSON for its data models. The `call_with_json_retry` method ensures that even if an AI model produces malformed JSON, the system attempts to fix it or retries with a corrective prompt.

### JSON Correction Logic

1. **Extraction:** Uses `clean_json_response` to find the first `{` or `[` and the last matching bracket [backend/app/services/json_helper.py:22-22]().
2. **Validation:** Attempts `parse_json()` [backend/app/services/json_helper.py:22-22]().
3. **Retry:** If parsing fails, it appends a "format hint" explaining the error and the expected JSON structure to the next prompt [backend/app/services/ai_service.py:381-413]().

**Sources:** [backend/app/services/ai_service.py:271-337](), [backend/app/services/json_helper.py:22-22]()

---

## MCP Tool Integration

The Model Context Protocol (MCP) integration allows the AI to perform external actions. This is managed via the `enable_mcp` flag and the `generate_text_with_mcp` method.

### MCP Integration Flow

```mermaid
graph TB
    subgraph "AIService"
        MCP_Check{"enable_mcp == True?"}
        LoadTools["_load_mcp_tools()"]
        CallAI["Provider.generate_text(tools=...)"]
    end
    
    subgraph "MCP System"
        PluginRegistry["MCPPlugin Registry"]
        ToolExecution["Tool Executor"]
    end
    
    MCP_Check -->|Yes| LoadTools
    LoadTools --> PluginRegistry
    CallAI -->|Tool Call| ToolExecution
    ToolExecution -->|Results| CallAI
```

**Sources:** [backend/app/services/ai_service.py:37-72](), [backend/app/services/ai_service.py:271-337]()

---

## Writing Style Integration

AI generation is further customized through the `WritingStyleManager`, which injects specific stylistic requirements into the base prompts before they are sent to the `AIService`.

### Style Application Pattern

The `WritingStyleManager.apply_style_to_prompt` method takes a base prompt and a `style_content` string, combining them to ensure the AI follows specific prose guidelines without duplicating information already in the system prompt [backend/app/services/prompt_service.py:6-25]().

**Sources:** [backend/app/services/prompt_service.py:6-25]()

---

