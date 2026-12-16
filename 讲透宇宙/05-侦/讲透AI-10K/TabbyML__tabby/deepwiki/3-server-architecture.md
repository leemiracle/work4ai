<!-- source: DeepWiki mcp.deepwiki.com · repo TabbyML/tabby · page 3 Server Architecture · fetched 2026-11-19 -->

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [crates/http-api-bindings/src/lib.rs](crates/http-api-bindings/src/lib.rs)
- [crates/tabby-inference/src/decoding.rs](crates/tabby-inference/src/decoding.rs)
- [crates/tabby-inference/src/lib.rs](crates/tabby-inference/src/lib.rs)

</details>



The Tabby server is the core HTTP service that orchestrates AI-powered code completion and chat functionality. Built on the Axum web framework in Rust, it serves as the central interface between IDE clients, web applications, and underlying AI inference engines. The server architecture consists of distinct layers: HTTP routing, service orchestration, AI inference abstraction, and data access.

This page provides an architectural overview of the server components and their interactions. For detailed endpoint specifications, see [Server Implementation and HTTP APIs](3.1). For completion pipeline details, see [Code Completion Service](3.2). For chat functionality, see [Chat Completion Service](3.3). For AI model integration, see [AI Model Integration and Inference](3.4). For enterprise-specific features, see [Enterprise Edition](4).

## System Architecture

The server follows a layered architecture with clear separation between HTTP handling, business logic, AI inference abstraction, and data access. The entry point `serve::main()` in [crates/tabby/src/serve.rs]() coordinates initialization, model loading, and HTTP server setup.

### Layered Architecture

```mermaid
graph TB
    subgraph "HTTP Layer"
        ServeMain["serve::main()"]
        ApiRouter["api_router()"]
        AxumRouter["axum::Router"]
        RouteCompletions["routes::completions"]
        RouteChat["routes::chat_completions"]
        RouteEvents["routes::events"]
    end
    
    subgraph "Service Layer"
        CompletionService["CompletionService"]
        ChatState["ChatState"]
        CodeSearchService["CodeSearchService"]
        EventLogger["EventLogger"]
        HealthState["HealthState"]
    end
    
    subgraph "AI Abstraction Layer"
        CodeGeneration["CodeGeneration trait"]
        ChatCompletionStream["ChatCompletionStream trait"]
        Embedding["Embedding trait"]
    end
    
    subgraph "Inference Implementations"
        LlamaCppEngine["llama_cpp_bindings"]
        HttpEngine["http_api_bindings"]
    end
    
    subgraph "Data Layer"
        IndexReaderProvider["IndexReaderProvider"]
        TantivyReader["tantivy::IndexReader"]
        Config["Config"]
    end
    
    ServeMain --> ApiRouter
    ApiRouter --> AxumRouter
    AxumRouter --> RouteCompletions
    AxumRouter --> RouteChat
    AxumRouter --> RouteEvents
    
    RouteCompletions --> CompletionService
    RouteChat --> ChatState
    RouteEvents --> EventLogger
    
    CompletionService --> CodeGeneration
    CompletionService --> CodeSearchService
    ChatState --> ChatCompletionStream
    CodeSearchService --> Embedding
    CodeSearchService --> IndexReaderProvider
    
    CodeGeneration --> LlamaCppEngine
    CodeGeneration --> HttpEngine
    ChatCompletionStream --> LlamaCppEngine
    ChatCompletionStream --> HttpEngine
    Embedding --> LlamaCppEngine
    Embedding --> HttpEngine
    
    IndexReaderProvider --> TantivyReader
```

**Core architectural layers:**

- **HTTP Layer**: Axum-based routing in `api_router()` dispatches requests to specialized route handlers (`routes::completions`, `routes::chat_completions`, `routes::events`)
- **Service Layer**: Business logic encapsulated in service types (`CompletionService`, `ChatState`, `CodeSearchService`) that coordinate multiple concerns
- **AI Abstraction Layer**: Trait-based interfaces (`CodeGeneration`, `ChatCompletionStream`, `Embedding`) defined in `tabby-inference` crate
- **Inference Implementations**: Concrete implementations in `llama-cpp-bindings` (local inference) and `http-api-bindings` (OpenAI/Azure/Ollama)
- **Data Layer**: Search indexing via `tantivy::IndexReader` and configuration via `Config` structs

Sources: [crates/tabby/src/serve.rs:117-218](), [crates/tabby-inference/src/lib.rs:1-70](), [crates/http-api-bindings/src/lib.rs:1-25]()

## HTTP API Structure

The server exposes OpenAPI-documented REST endpoints organized by version. The `api_router()` function in `serve.rs` configures Axum routes with dependency injection via state management. See [Server Implementation and HTTP APIs](3.1) for detailed endpoint specifications.

### API Endpoint Categories

| Endpoint | Method | Purpose | Handler Location |
|----------|--------|---------|------------------|
| `/v1/completions` | POST | Code completion requests | `routes::completions` |
| `/v1/chat/completions` | POST | Chat streaming responses | `routes::chat_completions` |
| `/v1/events` | POST | Telemetry event logging | `routes::events` |
| `/v1/health` | GET/POST | Health status checks | `routes::health` |
| `/v1beta/models` | GET | Model metadata | `routes::models` |
| `/v1beta/server_setting` | GET | Server settings | `routes::server_setting` |

### Client Communication Patterns

```mermaid
graph TB
    subgraph "IDE Clients"
        VSCode["vscode-tabby"]
        IntelliJ["IntelliJ Plugin"]
        Vim["Vim Plugin"]
    end
    
    subgraph "Agent Layer"
        TabbyAgent["tabby-agent<br/>(LSP Server)"]
    end
    
    subgraph "Web Clients"
        WebUI["Web UI<br/>(Next.js)"]
    end
    
    subgraph "Server Endpoints"
        V1Completions["/v1/completions"]
        V1Chat["/v1/chat/completions"]
        V1Events["/v1/events"]
        V1Health["/v1/health"]
    end
    
    subgraph "Route Handlers"
        HandlerCompletions["routes::completions::completions()"]
        HandlerChat["routes::chat::chat_completions()"]
        HandlerEvents["routes::events::log_event()"]
        HandlerHealth["routes::health::health()"]
    end
    
    VSCode --> TabbyAgent
    IntelliJ --> TabbyAgent
    Vim --> TabbyAgent
    
    TabbyAgent --> V1Completions
    TabbyAgent --> V1Events
    WebUI --> V1Chat
    WebUI --> V1Events
    
    V1Completions --> HandlerCompletions
    V1Chat --> HandlerChat
    V1Events --> HandlerEvents
    V1Health --> HandlerHealth
```

**Communication patterns:**

- **IDE Extensions**: Communicate through `tabby-agent` LSP server, which forwards completion and event requests to the server
- **Web Clients**: Direct HTTP calls to chat and event endpoints
- **Route Handlers**: Axum handlers extract state dependencies and delegate to service layer

Sources: [crates/tabby/src/serve.rs:254-336](), [crates/tabby/src/routes/chat.rs:19-36]()

## Service Organization

The server orchestrates specialized services through dependency injection. Each service encapsulates a domain of functionality with well-defined interfaces. Services are instantiated in `serve::main()` and injected into Axum handlers via `State` extractors.

### Service Dependency Graph

```mermaid
graph TB
    subgraph "Primary Services"
        CompletionService["CompletionService"]
        ChatState["ChatState"]
        CodeSearchService["CodeSearchService"]
    end
    
    subgraph "Helper Services"
        PromptBuilder["completion_prompt::PromptBuilder"]
        NextEditPromptBuilder["next_edit_prompt::NextEditPromptBuilder"]
        EventLogger["EventLogger"]
        HealthState["HealthState"]
    end
    
    subgraph "Data Access"
        IndexReaderProvider["IndexReaderProvider"]
        TantivyReader["tantivy::IndexReader"]
    end
    
    subgraph "AI Traits"
        CodeGeneration["CodeGeneration trait"]
        ChatCompletionStream["ChatCompletionStream trait"]
        Embedding["Embedding trait"]
    end
    
    CompletionService --> PromptBuilder
    CompletionService --> NextEditPromptBuilder
    CompletionService --> CodeGeneration
    CompletionService --> CodeSearchService
    CompletionService --> EventLogger
    
    ChatState --> ChatCompletionStream
    ChatState --> EventLogger
    
    CodeSearchService --> Embedding
    CodeSearchService --> IndexReaderProvider
    
    PromptBuilder --> CodeSearchService
    IndexReaderProvider --> TantivyReader
```

**Service responsibilities:**

| Service | Purpose | Key Methods |
|---------|---------|-------------|
| `CompletionService` | Code completion with RAG pipeline | `generate()`, `generate_next_edit()` |
| `ChatState` | Chat conversation management | `chat_completion()` |
| `CodeSearchService` | Semantic and keyword code search | `search_in_language()`, `search()` |
| `PromptBuilder` | Snippet collection and prompt assembly | `collect()`, `build()` |
| `EventLogger` | Telemetry event persistence | `log()`, `write()` |
| `IndexReaderProvider` | Tantivy index access | `reader()` |

### Service Initialization Flow

```mermaid
graph LR
    ServeMain["serve::main()"] --> LoadModel["load_model()"]
    ServeMain --> CreateEmbedding["embedding::create()"]
    ServeMain --> CreateIndexProvider["IndexReaderProvider::default()"]
    
    CreateEmbedding --> CreateCodeSearch["create_code_search()"]
    CreateIndexProvider --> CreateCodeSearch
    
    CreateCodeSearch --> CreateCompletion["create_completion_service_and_chat()"]
    LoadModel --> CreateCompletion
    
    CreateCompletion --> CompletionService["CompletionService::new()"]
    CreateCompletion --> ChatState["ChatState"]
    
    CreateCompletion --> BuildRouter["api_router()"]
    BuildRouter --> AxumRouter["axum::Router::new()"]
```

**Initialization sequence:**

1. **Model Loading**: `load_model()` downloads models if needed and creates inference engines
2. **Embedding Creation**: `embedding::create()` instantiates embedding service from model config
3. **Code Search Setup**: `create_code_search()` combines embedding service with Tantivy index
4. **Service Assembly**: `create_completion_service_and_chat()` wires up completion and chat services
5. **Router Configuration**: `api_router()` configures Axum routes with service dependencies

Sources: [crates/tabby/src/serve.rs:132-170](), [crates/tabby/src/services/completion.rs:538-565](), [crates/tabby/src/services/code.rs:275-294]()

## Request Processing Flow

Requests flow through HTTP routing, service orchestration, and AI inference layers. The completion and chat endpoints follow distinct processing pipelines optimized for their respective use cases. See [Code Completion Service](3.2) for RAG pipeline details and [Chat Completion Service](3.3) for conversation handling.

### Completion Request Flow

```mermaid
sequenceDiagram
    participant Client as "IDE Client"
    participant Route as "routes::completions"
    participant Service as "CompletionService"
    participant Builder as "PromptBuilder"
    participant Search as "CodeSearchService"
    participant Engine as "CodeGeneration"
    
    Client->>Route: POST /v1/completions
    Route->>Service: generate(request)
    
    Service->>Builder: collect(language, segments)
    Builder->>Search: search_in_language(query)
    Search-->>Builder: snippets
    Builder-->>Service: collected snippets
    
    Service->>Builder: build(segments, snippets)
    Builder-->>Service: final_prompt
    
    Service->>Engine: generate(prompt, options)
    Engine-->>Service: generated_text
    Service-->>Route: CompletionResponse
    Route-->>Client: JSON response
```

### Chat Request Flow

```mermaid
sequenceDiagram
    participant Client as "Web UI"
    participant Route as "routes::chat_completions"
    participant State as "ChatState"
    participant Stream as "ChatCompletionStream"
    
    Client->>Route: POST /v1/chat/completions
    Route->>State: chat_completion(request)
    State->>Stream: chat_stream(messages, options)
    
    loop Streaming Response
        Stream-->>State: token chunk
        State-->>Route: SSE event
        Route-->>Client: stream chunk
    end
    
    Stream-->>State: [DONE]
    State-->>Route: completion
    Route-->>Client: stream close
```

**Processing characteristics:**

- **Completion Pipeline**: Synchronous RAG with snippet collection, prompt building, and single inference call
- **Chat Pipeline**: Streaming responses with Server-Sent Events (SSE) for real-time token delivery
- **Error Handling**: Errors propagate through Axum's error handling with appropriate HTTP status codes
- **State Management**: Services injected via `State<Arc<T>>` extractors, shared across concurrent requests

Sources: [crates/tabby/src/services/completion.rs:358-439](), [crates/tabby/src/routes/chat.rs:43-86]()

## Server Initialization

The `serve::main()` function orchestrates server startup through configuration merging, model loading, service initialization, and HTTP server launch. See [Configuration System](2.2) for details on configuration structure and [Model Management and Download](2.3) for model loading mechanics.

### Startup Sequence

```mermaid
graph TD
    Start["serve::main(config, args)"] --> MergeArgs["merge_args(config, args)"]
    MergeArgs --> LoadModels["load_model(config)"]
    LoadModels --> CreateEmbedding["embedding::create()"]
    
    CreateEmbedding --> CheckEE{"#[cfg(feature='ee')]"}
    CheckEE -->|Yes| InitWebserver["tabby_webserver::Webserver::new()"]
    CheckEE -->|No| CreateLogger["create_event_logger()"]
    
    InitWebserver --> WSLogger["ws.logger()"]
    CreateLogger --> CreateIndexProvider["IndexReaderProvider::default()"]
    WSLogger --> CreateIndexProvider
    
    CreateIndexProvider --> CreateDocSearch["structured_doc::create()"]
    CreateDocSearch --> CreateCodeSearch["create_code_search()"]
    CreateCodeSearch --> CreateCompletion["create_completion_service_and_chat()"]
    
    CreateCompletion --> BuildRouter["api_router()"]
    BuildRouter --> SwaggerUI["SwaggerUi::new()"]
    
    SwaggerUI --> CheckAttach{"Enterprise?"}
    CheckAttach -->|Yes| AttachEE["ws.attach(api, ui)"]
    CheckAttach -->|No| StartHeartbeat["start_heartbeat()"]
    AttachEE --> StartHeartbeat
    
    StartHeartbeat --> RunApp["run_app(api, ui, host, port)"]
```

### Configuration Parameters

The `ServeArgs` struct defines CLI parameters that override `Config` file settings:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Option<String>` | None | Completion model ID |
| `chat_model` | `Option<String>` | None | Chat model ID |
| `host` | `IpAddr` | 0.0.0.0 | Bind address |
| `port` | `u16` | 8080 | HTTP port |
| `device` | `Device` | CPU | Inference device (CPU/CUDA/ROCm/Metal) |
| `chat_device` | `Option<Device>` | None | Chat-specific device |
| `parallelism` | `u8` | 1 | Concurrent inference requests |
| `no_webserver` | `bool` | false | Disable enterprise features |

**Configuration precedence:**

1. CLI arguments (highest priority)
2. `~/.tabby/config.toml` file
3. Default values (lowest priority)

The `merge_args()` function applies CLI overrides using `to_local_config()` to convert string model IDs into structured `LocalModelConfig` objects.

Sources: [crates/tabby/src/serve.rs:83-115](), [crates/tabby/src/serve.rs:117-218]()

## Enterprise Integration

When enterprise features are enabled, the API Server integrates with the enterprise webserver through the attachment mechanism:

```mermaid
graph LR
    subgraph "Community Features"
        CommunityAPI["API Router"]
        CommunityUI["Swagger UI"]
    end
    
    subgraph "Enterprise Layer"
        EnterpriseWS["tabby_webserver::Webserver"]
        GraphQLAPI["GraphQL API"]
        DatabaseLayer["SQLite Database"]
        AuthSystem["Authentication"]
    end
    
    subgraph "Attached Services"
        CodeSearchSvc["CodeSearch"]
        ChatSvc["ChatCompletionStream"]
        DocSearch["DocumentSearch"]
    end
    
    CommunityAPI --> EnterpriseWS
    CommunityUI --> EnterpriseWS
    EnterpriseWS --> GraphQLAPI
    EnterpriseWS --> DatabaseLayer
    EnterpriseWS --> AuthSystem
    
    EnterpriseWS --> CodeSearchSvc
    EnterpriseWS --> ChatSvc
    EnterpriseWS --> DocSearch
```

Sources: [crates/tabby/src/serve.rs:127-141](), [crates/tabby/src/serve.rs:194-210]()

---

