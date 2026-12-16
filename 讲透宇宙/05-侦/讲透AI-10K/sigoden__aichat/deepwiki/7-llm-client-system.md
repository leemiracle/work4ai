<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 7 LLM Client System · fetched 2026-11-19 -->

# LLM Client System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)
- [src/client/mod.rs](src/client/mod.rs)

</details>



**Purpose**: This document explains the client abstraction layer that provides a unified interface for communicating with 20+ AI providers. The system handles request construction, provider-specific patching, streaming responses, and error handling.

**Scope**: This page covers the overall architecture of the client system, the `Client` trait interface, data types, and provider registration. For detailed information about the request pipeline and patching mechanism, see [Client Trait and Request Pipeline](#7.1). For OpenAI and OpenAI-compatible provider implementations, see [OpenAI and Compatible Providers](#7.2). For model selection and token management, see [Model Selection and Token Management](#7.3).

---

## System Overview

The LLM Client System abstracts away provider-specific API differences through a trait-based design. All providers implement the `Client` trait, which defines four core operations: chat completions (blocking and streaming), embeddings, and reranking. The system supports 8 directly-implemented providers and 18 OpenAI-compatible providers through a single adapter implementation.

```mermaid
graph TB
    subgraph "Client Trait Interface"
        ClientTrait["Client Trait<br/>(src/client/common.rs:38-192)"]
        
        ChatMethod["chat_completions()"]
        StreamMethod["chat_completions_streaming()"]
        EmbedMethod["embeddings()"]
        RerankMethod["rerank()"]
        
        ClientTrait --> ChatMethod
        ClientTrait --> StreamMethod
        ClientTrait --> EmbedMethod
        ClientTrait --> RerankMethod
    end
    
    subgraph "Direct Implementations"
        OpenAIClient["OpenAIClient"]
        GeminiClient["GeminiClient"]
        ClaudeClient["ClaudeClient"]
        CohereClient["CohereClient"]
        AzureOpenAIClient["AzureOpenAIClient"]
        VertexAIClient["VertexAIClient"]
        BedrockClient["BedrockClient"]
    end
    
    subgraph "Adapter Pattern"
        CompatibleClient["OpenAICompatibleClient"]
        CompatibleProviders["18 OpenAI-Compatible<br/>Providers<br/>(src/client/mod.rs:36-62)"]
        
        CompatibleClient --> CompatibleProviders
    end
    
    subgraph "Registration System"
        RegisterMacro["register_client!<br/>(src/client/mod.rs:15-34)"]
        ClientConfig["ClientConfig Enum"]
        
        RegisterMacro --> ClientConfig
    end
    
    ClientTrait -.implements.-> OpenAIClient
    ClientTrait -.implements.-> GeminiClient
    ClientTrait -.implements.-> ClaudeClient
    ClientTrait -.implements.-> CohereClient
    ClientTrait -.implements.-> AzureOpenAIClient
    ClientTrait -.implements.-> VertexAIClient
    ClientTrait -.implements.-> BedrockClient
    ClientTrait -.implements.-> CompatibleClient
    
    RegisterMacro --> OpenAIClient
    RegisterMacro --> GeminiClient
    RegisterMacro --> ClaudeClient
    RegisterMacro --> CohereClient
    RegisterMacro --> AzureOpenAIClient
    RegisterMacro --> VertexAIClient
    RegisterMacro --> BedrockClient
    RegisterMacro --> CompatibleClient
```

**Sources**: [src/client/common.rs:38-192](), [src/client/mod.rs:15-62]()

---

## Client Trait Interface

The `Client` trait defines the contract that all provider implementations must fulfill. It provides both synchronous and asynchronous methods for interacting with LLM APIs.

### Core Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `chat_completions()` | Blocking chat completion request | `Result<ChatCompletionsOutput>` |
| `chat_completions_streaming()` | Streaming chat completion with SSE | `Result<()>` |
| `embeddings()` | Generate text embeddings | `Result<Vec<Vec<f32>>>` |
| `rerank()` | Rerank documents by relevance | `Result<RerankOutput>` |

### Required Trait Methods

```mermaid
graph LR
    subgraph "Configuration Access"
        GlobalConfigMethod["global_config()"]
        ExtraConfigMethod["extra_config()"]
        PatchConfigMethod["patch_config()"]
        NameMethod["name()"]
        ModelMethod["model()"]
    end
    
    subgraph "Request Building"
        BuildClient["build_client()"]
        RequestBuilder["request_builder()"]
        PatchRequest["patch_request_data()"]
    end
    
    subgraph "API Implementation"
        ChatInner["chat_completions_inner()"]
        StreamInner["chat_completions_streaming_inner()"]
        EmbedInner["embeddings_inner()"]
        RerankInner["rerank_inner()"]
    end
    
    GlobalConfigMethod --> BuildClient
    ExtraConfigMethod --> BuildClient
    PatchConfigMethod --> PatchRequest
    ModelMethod --> ChatInner
    
    BuildClient --> ChatInner
    BuildClient --> StreamInner
    
    RequestBuilder --> PatchRequest
    PatchRequest --> ChatInner
```

**Sources**: [src/client/common.rs:38-192]()

The trait provides default implementations for high-level methods (`chat_completions`, `chat_completions_streaming`, `embeddings`, `rerank`) that handle common concerns like dry-run mode, client building, and error context. Concrete implementations only need to implement the `*_inner` methods with provider-specific API logic.

---

## Request and Response Data Structures

The client system uses strongly-typed data structures to represent API requests and responses, ensuring type safety across all provider implementations.

### Request Types

**ChatCompletionsData** [src/client/common.rs:281-287]()
```
- messages: Vec<Message>
- temperature: Option<f64>
- top_p: Option<f64>
- functions: Option<Vec<FunctionDeclaration>>
- stream: bool
```

**EmbeddingsData** [src/client/common.rs:308-317]()
```
- texts: Vec<String>
- query: bool
```

**RerankData** [src/client/common.rs:322-336]()
```
- query: String
- documents: Vec<String>
- top_n: usize
```

### Response Types

**ChatCompletionsOutput** [src/client/common.rs:290-305]()
```
- text: String
- tool_calls: Vec<ToolCall>
- id: Option<String>
- input_tokens: Option<u64>
- output_tokens: Option<u64>
```

**EmbeddingsOutput**: Type alias for `Vec<Vec<f32>>` [src/client/common.rs:319]()

**RerankOutput**: Type alias for `Vec<RerankResult>` [src/client/common.rs:338]()

**RerankResult** [src/client/common.rs:340-344]()
```
- index: usize
- relevance_score: f64
```

**Sources**: [src/client/common.rs:281-344]()

---

## Request Construction and Execution Flow

The client system follows a consistent request construction and execution pattern across all providers:

```mermaid
sequenceDiagram
    participant Input
    participant Client
    participant RequestData
    participant Patching
    participant ReqwestClient
    participant Provider

    Input->>Client: chat_completions(input)
    Client->>Client: build_client()
    Note over Client: Creates ReqwestClient<br/>with timeout, proxy, user-agent
    
    Input->>Input: prepare_completion_data(model, stream)
    Input-->>Client: ChatCompletionsData
    
    Client->>Client: chat_completions_inner(client, data)
    
    Note over Client: Provider-specific implementation
    Client->>RequestData: Create RequestData<br/>(url, headers, body)
    
    Client->>Patching: patch_request_data(request_data)
    Note over Patching: Apply model patches<br/>Apply env var patches<br/>Apply config patches
    
    Patching-->>Client: Patched RequestData
    
    Client->>RequestData: into_builder(client)
    RequestData->>ReqwestClient: POST with JSON body
    
    ReqwestClient->>Provider: HTTP Request
    Provider-->>ReqwestClient: HTTP Response
    
    ReqwestClient-->>Client: Response data
    Client->>Client: Parse response
    Client-->>Input: ChatCompletionsOutput
```

**Sources**: [src/client/common.rs:68-78, 122-133, 151-191]()

### Key Steps

1. **Client Building** [src/client/common.rs:51-66](): Creates a `ReqwestClient` with configuration from `ExtraConfig` (proxy, timeout) and `GlobalConfig` (user-agent).

2. **Data Preparation**: `Input::prepare_completion_data()` converts the input into provider-agnostic `ChatCompletionsData`.

3. **Request Data Construction**: Provider-specific implementation creates a `RequestData` struct with URL, headers, and JSON body.

4. **Request Patching** [src/client/common.rs:160-191](): Applies model-specific patches, environment variable overrides, and configuration patches to the request.

5. **Request Execution**: `RequestData::into_builder()` [src/client/common.rs:249-259]() converts the data into a `reqwest::RequestBuilder` and executes the POST request.

6. **Response Parsing**: Provider-specific parsing logic converts the HTTP response into `ChatCompletionsOutput`.

---

## Request Patching System

The request patching system provides a flexible mechanism to modify API requests without changing core client logic. Patches can be applied at three levels (in order of precedence):

```mermaid
graph TB
    subgraph "Patch Sources"
        ModelPatch["Model Patch<br/>(models.yaml)"]
        EnvPatch["Environment Variable<br/>(AICHAT_PATCH_*)"]
        ConfigPatch["Config Patch<br/>(config.yaml)"]
    end
    
    subgraph "Patching Logic"
        CheckModel["Check model.patch()"]
        CheckEnv["Check env var<br/>AICHAT_PATCH_{CLIENT}_{API}"]
        CheckConfig["Check patch_config()<br/>RequestPatch"]
        ApplyPatch["Apply JSON patch<br/>to RequestData"]
    end
    
    subgraph "RequestData Fields"
        URL["url: String"]
        Headers["headers: IndexMap"]
        Body["body: Value"]
    end
    
    ModelPatch --> CheckModel
    EnvPatch --> CheckEnv
    ConfigPatch --> CheckConfig
    
    CheckModel --> ApplyPatch
    CheckEnv --> ApplyPatch
    CheckConfig --> ApplyPatch
    
    ApplyPatch --> URL
    ApplyPatch --> Headers
    ApplyPatch --> Body
```

**Sources**: [src/client/common.rs:160-191]()

### RequestData Structure

The `RequestData` struct [src/client/common.rs:215-278]() encapsulates all request components:

| Field | Type | Purpose |
|-------|------|---------|
| `url` | `String` | API endpoint URL |
| `headers` | `IndexMap<String, String>` | HTTP headers |
| `body` | `Value` | JSON request body |

### Patch Application

The `apply_patch()` method [src/client/common.rs:261-277]() supports:
- **URL replacement**: `patch["url"]` overrides the request URL
- **Body merging**: `patch["body"]` is merged with existing body using JSON merge patch
- **Header modification**: `patch["headers"]` adds or removes headers (null values remove headers)

**Sources**: [src/client/common.rs:215-278]()

---

## Provider Registration System

The `register_client!` macro [src/client/mod.rs:15-34]() provides a declarative way to register all supported providers. It generates boilerplate code for provider initialization and configuration management.

### Registered Providers

```rust
register_client!(
    (openai, "openai", OpenAIConfig, OpenAIClient),
    (openai_compatible, "openai-compatible", OpenAICompatibleConfig, OpenAICompatibleClient),
    (gemini, "gemini", GeminiConfig, GeminiClient),
    (claude, "claude", ClaudeConfig, ClaudeClient),
    (cohere, "cohere", CohereConfig, CohereClient),
    (azure_openai, "azure-openai", AzureOpenAIConfig, AzureOpenAIClient),
    (vertexai, "vertexai", VertexAIConfig, VertexAIClient),
    (bedrock, "bedrock", BedrockConfig, BedrockClient),
);
```

### OpenAI-Compatible Providers

The system supports 18 OpenAI-compatible providers through a single `OpenAICompatibleClient` implementation [src/client/mod.rs:36-62]():

| Provider | API Base |
|----------|----------|
| ai21 | `https://api.ai21.com/studio/v1` |
| cloudflare | `https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1` |
| deepinfra | `https://api.deepinfra.com/v1/openai` |
| deepseek | `https://api.deepseek.com` |
| ernie | `https://qianfan.baidubce.com/v2` |
| github | `https://models.inference.ai.azure.com` |
| groq | `https://api.groq.com/openai/v1` |
| hunyuan | `https://api.hunyuan.cloud.tencent.com/v1` |
| minimax | `https://api.minimax.chat/v1` |
| mistral | `https://api.mistral.ai/v1` |
| moonshot | `https://api.moonshot.cn/v1` |
| openrouter | `https://openrouter.ai/api/v1` |
| perplexity | `https://api.perplexity.ai` |
| qianwen | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| xai | `https://api.x.ai/v1` |
| zhipuai | `https://open.bigmodel.cn/api/paas/v4` |
| jina | `https://api.jina.ai/v1` (RAG-dedicated) |
| voyageai | `https://api.voyageai.com/v1` (RAG-dedicated) |

**Sources**: [src/client/mod.rs:15-62]()

---

## API Execution Helpers

The client system provides high-level helper functions for executing API calls with common patterns:

### call_chat_completions

[src/client/common.rs:406-439]()

Executes a blocking chat completion request with spinner animation:
- Runs `client.chat_completions()` with abort signal support
- Optionally extracts code blocks from response
- Prints markdown-formatted output if requested
- Evaluates tool calls and returns results
- Returns `Result<(String, Vec<ToolResult>)>`

### call_chat_completions_streaming

[src/client/common.rs:441-475]()

Executes a streaming chat completion request:
- Creates an unbounded channel for SSE events
- Spawns parallel tasks for streaming (`client.chat_completions_streaming()`) and rendering (`render_stream()`)
- Handles abort signals
- Evaluates tool calls from accumulated stream
- Returns `Result<(String, Vec<ToolResult>)>`

**Sources**: [src/client/common.rs:406-475]()

---

## Configuration and Client Setup

### ExtraConfig

[src/client/common.rs:200-204]()

Provides optional HTTP client configuration:
- `proxy`: Optional proxy URL
- `connect_timeout`: Connection timeout in seconds (default: 10)

### RequestPatch

[src/client/common.rs:206-213]()

Defines API-specific patches:
- `chat_completions`: Patch for chat API
- `embeddings`: Patch for embeddings API
- `rerank`: Patch for rerank API

Each patch is an `ApiPatch` (type alias for `IndexMap<String, Value>`), mapping model name patterns to JSON patch objects.

**Sources**: [src/client/common.rs:200-213]()

---

## Error Handling

The `catch_error()` function [src/client/common.rs:493-533]() provides unified error parsing across providers. It handles multiple error response formats:

1. **Standard error object**: `data["error"]["type"]` and `data["error"]["message"]`
2. **Code-based errors**: `data["error"]["code"]` and `data["error"]["message"]`
3. **Array-based errors**: `data["errors"][0]["code"]` and `data["errors"][0]["message"]`
4. **Nested errors**: `data[0]["error"]["status"]` and `data[0]["error"]["message"]`
5. **Simple error strings**: `data["error"]` as string or `data["message"]` as string

The function returns formatted error messages with status codes or error types for debugging.

**Sources**: [src/client/common.rs:493-533]()

---

## Integration Points

The client system integrates with other major components:

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| GlobalConfig | `client.global_config()` | Access to application configuration |
| Input | `input.prepare_completion_data()` | Convert input to API-ready format |
| Function Calling | `eval_tool_calls()` | Evaluate tool calls from response |
| Rendering | `render_stream()` | Display streaming responses |
| Model Registry | `client.model()` | Access model properties and limits |
| RAG System | `embeddings()` and `rerank()` | Document retrieval operations |

**Sources**: [src/client/common.rs:1-677]()

---

