<!-- source: DeepWiki mcp.deepwiki.com · repo apify/apify-mcp-server · page 3 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/server.ts](src/mcp/server.ts)

</details>



This document provides a comprehensive overview of the Apify MCP Server's internal architecture and design patterns. It explains how the server is structured, how its major components interact, and the patterns used throughout the codebase.

For detailed information about specific subsystems, see:
- System-level architecture diagrams: [System Overview](#3.1)
- Internal component details: [Core Server Components](#3.2)
- Type definitions and contracts: [Type System](#3.3)
- Transport protocol implementations: [Transport Layer](#3.4)
- Configuration processing: [Input Processing and Validation](#3.5)

For tool system architecture, see [Tools System](#4). For deployment configurations, see [Deployment](#6).

## Overview

The Apify MCP Server implements the Model Context Protocol (MCP) to expose Apify Actors as tools for AI agents. The architecture is centered around the `ActorsMcpServer` class, which manages tool registration, request routing, and execution orchestration. The server supports multiple transport protocols, execution modes, and tool types through a modular, extensible design.

**Sources:** [src/mcp/server.ts:1-1223]()

## Core Architecture

The following diagram shows the main architectural components and their relationships in code:

```mermaid
graph TB
    subgraph "Transport Implementations"
        StdioTransport["StdioTransport<br/>@modelcontextprotocol/sdk"]
        SSETransport["SSEServerTransport<br/>@modelcontextprotocol/sdk"]
        StreamableTransport["HttpStreamableServerTransport<br/>@modelcontextprotocol/sdk"]
    end
    
    subgraph "ActorsMcpServer Class"
        Server["server: Server<br/>MCP SDK server instance"]
        ToolsMap["tools: Map&lt;string, ToolEntry&gt;<br/>Tool registry"]
        TaskStore["taskStore: TaskStore<br/>Long-running task storage"]
        ActorStore["actorStore?: ActorStore<br/>Actor metadata cache"]
        ServerMode["serverMode: ServerMode<br/>'default' | 'openai'"]
        ActorExecutor["actorExecutor: ActorExecutor<br/>Mode-specific executor"]
    end
    
    subgraph "Request Handlers"
        ListToolsHandler["ListToolsRequestSchema<br/>Returns tool list"]
        CallToolHandler["CallToolRequestSchema<br/>Executes tools"]
        TaskHandlers["Task Request Handlers<br/>ListTasks, GetTask, CancelTask"]
        PromptHandlers["Prompt Request Handlers<br/>ListPrompts, GetPrompt"]
        ResourceHandlers["Resource Request Handlers<br/>ListResources, ReadResource"]
    end
    
    subgraph "Execution Layer"
        DefaultExecutor["defaultActorExecutor<br/>Standard execution"]
        OpenAIExecutor["openaiActorExecutor<br/>Widget-enabled execution"]
        InternalToolCall["tool.call()<br/>Internal tool execution"]
        ConnectMCPClient["connectMCPClient()<br/>Proxy to external MCP"]
    end
    
    subgraph "External Dependencies"
        ApifyClient["ApifyClient<br/>@apify/client"]
        MCPServer["Server<br/>@modelcontextprotocol/sdk"]
        SegmentAnalytics["Analytics<br/>@segment/analytics-node"]
    end
    
    StdioTransport --> Server
    SSETransport --> Server
    StreamableTransport --> Server
    
    Server --> ListToolsHandler
    Server --> CallToolHandler
    Server --> TaskHandlers
    Server --> PromptHandlers
    Server --> ResourceHandlers
    
    CallToolHandler --> ToolsMap
    CallToolHandler --> ActorExecutor
    
    ActorExecutor --> DefaultExecutor
    ActorExecutor --> OpenAIExecutor
    
    CallToolHandler --> InternalToolCall
    CallToolHandler --> ConnectMCPClient
    
    TaskHandlers --> TaskStore
    
    DefaultExecutor --> ApifyClient
    OpenAIExecutor --> ApifyClient
    
    Server -.uses.-> MCPServer
    ActorsMcpServer -.tracks via.-> SegmentAnalytics
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `ActorsMcpServer` | Class | Main server orchestrator; manages lifecycle, tools, and request routing |
| `Server` | Field | MCP SDK server instance handling protocol-level operations |
| `tools` | `Map<string, ToolEntry>` | Registry of all available tools (actors, internal, actor-mcp) |
| `taskStore` | `TaskStore` | Storage for long-running task state and results |
| `serverMode` | `'default' \| 'openai'` | Determines executor and response format |
| `actorExecutor` | `ActorExecutor` | Mode-specific implementation for actor execution |

**Sources:** [src/mcp/server.ts:95-176](), [src/mcp/server.ts:84-88]()

## Architectural Patterns

### 1. Transport Abstraction

The server abstracts transport protocols through the MCP SDK's `Transport` interface. All transport-specific logic is isolated at the connection layer:

```mermaid
graph LR
    Client["MCP Client"]
    
    subgraph "Transport Layer"
        Stdio["stdio.ts<br/>StdioTransport"]
        SSE["sse.ts<br/>SSEServerTransport"]
        HTTP["http.ts<br/>HttpStreamableServerTransport"]
    end
    
    subgraph "Core Server"
        Connect["connect(transport: Transport)<br/>Server connection method"]
        ActorsMcpServer["ActorsMcpServer<br/>Protocol-agnostic logic"]
    end
    
    Client -->|STDIO| Stdio
    Client -->|HTTP SSE| SSE
    Client -->|HTTP Streams| HTTP
    
    Stdio --> Connect
    SSE --> Connect
    HTTP --> Connect
    
    Connect --> ActorsMcpServer
```

The `connect()` method accepts any `Transport` implementation, allowing the same server logic to work across local CLI (STDIO), legacy HTTP (SSE), and modern streaming HTTP.

**Sources:** [src/mcp/server.ts:1197-1200](), [src/stdio.ts](), [src/sse.ts](), [src/http.ts]()

### 2. Tool Type Polymorphism

Tools are modeled as a discriminated union (`ToolEntry`) with three variants:

| Type | Field | Execution Path |
|------|-------|----------------|
| `internal` | `type: 'internal'` | Direct call to `tool.call()` |
| `actor` | `type: 'actor'` | Via `actorExecutor.executeActorTool()` |
| `actor-mcp` | `type: 'actor-mcp'` | Proxy via `connectMCPClient()` |

The call handler uses type discrimination to route execution:

```mermaid
graph TD
    CallTool["CallToolRequestSchema handler"]
    
    TypeCheck{"tool.type"}
    
    Internal["tool.type === 'internal'<br/>Execute tool.call()"]
    Actor["tool.type === 'actor'<br/>Execute via actorExecutor"]
    ActorMcp["tool.type === 'actor-mcp'<br/>Proxy via connectMCPClient()"]
    
    InternalResult["Direct result"]
    ActorResult["Actor run output"]
    ProxyResult["External MCP response"]
    
    CallTool --> TypeCheck
    
    TypeCheck -->|internal| Internal
    TypeCheck -->|actor| Actor
    TypeCheck -->|actor-mcp| ActorMcp
    
    Internal --> InternalResult
    Actor --> ActorResult
    ActorMcp --> ProxyResult
```

**Sources:** [src/mcp/server.ts:736-891](), [src/types.ts]()

### 3. Mode-Based Execution Strategy

The server supports different execution modes via the Strategy pattern. The `serverMode` determines which `ActorExecutor` implementation to use:

```mermaid
graph TB
    Options["ActorsMcpServerOptions<br/>{ uiMode?: ServerMode }"]
    
    Constructor["ActorsMcpServer constructor"]
    
    ModeMap["actorExecutorsByMode<br/>Record&lt;ServerMode, ActorExecutor&gt;"]
    
    DefaultMode["serverMode = 'default'<br/>actorExecutor = defaultActorExecutor"]
    OpenAIMode["serverMode = 'openai'<br/>actorExecutor = openaiActorExecutor"]
    
    DefaultExec["defaultActorExecutor.executeActorTool()<br/>Returns JSON result"]
    OpenAIExec["openaiActorExecutor.executeActorTool()<br/>Returns widget HTML"]
    
    Options --> Constructor
    Constructor --> ModeMap
    
    ModeMap --> DefaultMode
    ModeMap --> OpenAIMode
    
    DefaultMode -.uses.-> DefaultExec
    OpenAIMode -.uses.-> OpenAIExec
```

**Sources:** [src/mcp/server.ts:84-88](), [src/mcp/server.ts:104-129](), [src/tools/default/actor_executor.ts](), [src/tools/openai/actor_executor.ts]()

### 4. Request Handler Registration

The server uses a declarative handler registration pattern. During construction, setup methods register handlers for each MCP request type:

```mermaid
graph TB
    Constructor["ActorsMcpServer constructor"]
    
    SetupTools["setupToolHandlers()<br/>Register ListTools, CallTool"]
    SetupTasks["setupTaskHandlers()<br/>Register ListTasks, GetTask, etc."]
    SetupPrompts["setupPromptHandlers()<br/>Register ListPrompts, GetPrompt"]
    SetupResources["setupResourceHandlers()<br/>Register ListResources, ReadResource"]
    SetupLogging["setupLoggingHandlers()<br/>Register SetLevel"]
    
    Handler["server.setRequestHandler(Schema, handler)"]
    
    Constructor --> SetupTools
    Constructor --> SetupTasks
    Constructor --> SetupPrompts
    Constructor --> SetupResources
    Constructor --> SetupLogging
    
    SetupTools --> Handler
    SetupTasks --> Handler
    SetupPrompts --> Handler
    SetupResources --> Handler
    SetupLogging --> Handler
```

Each setup method calls `this.server.setRequestHandler(RequestSchema, handlerFunction)` to bind MCP request types to implementation functions.

**Sources:** [src/mcp/server.ts:164-176](), [src/mcp/server.ts:575-891](), [src/mcp/server.ts:488-573]()

## Request Processing Flow

The following diagram shows how a tool call request flows through the system:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Transport as Transport Layer
    participant Server as ActorsMcpServer
    participant Handler as CallToolRequestSchema
    participant Validator as ajvValidate
    participant Executor as actorExecutor
    participant ApifyAPI as Apify Platform API
    participant TaskStore as taskStore
    
    Client->>Transport: Call tool request
    Transport->>Server: Route to handler
    Server->>Handler: Execute handler
    
    alt Missing token and not unauth mode
        Handler-->>Client: Error: Token required
    end
    
    Handler->>Handler: Resolve tool from registry
    
    alt Tool not found
        Handler-->>Client: Error: Tool not found
    end
    
    Handler->>Handler: decodeDotPropertyNames(args)
    Handler->>Validator: tool.ajvValidate(args)
    
    alt Validation fails
        Validator-->>Client: Error: Invalid arguments
    end
    
    alt Long-running task request
        Handler->>TaskStore: createTask()
        TaskStore-->>Client: Return task ID
        Handler->>Handler: Execute asynchronously
    end
    
    alt Internal tool
        Handler->>Handler: tool.call()
        Handler-->>Client: Return result
    end
    
    alt Actor tool
        Handler->>Executor: executeActorTool()
        Executor->>ApifyAPI: Start actor run
        ApifyAPI->>Executor: Run results
        Executor-->>Handler: Formatted result
        Handler-->>Client: Return result
    end
    
    alt Actor-MCP tool
        Handler->>Handler: connectMCPClient()
        Handler->>Handler: client.callTool()
        Handler-->>Client: Proxy result
    end
```

**Key Processing Steps:**

1. **Authentication** - Validates `APIFY_TOKEN` unless in unauth/skyfire mode ([src/mcp/server.ts:610-621]())
2. **Tool Resolution** - Looks up tool in `this.tools` map by name ([src/mcp/server.ts:635-648]())
3. **Argument Decoding** - Converts encoded property names back to original ([src/mcp/server.ts:661]())
4. **Schema Validation** - Validates arguments against tool's JSON Schema ([src/mcp/server.ts:663-675]())
5. **Task Mode Check** - Creates task entry for long-running execution ([src/mcp/server.ts:692-718]())
6. **Type-Based Dispatch** - Routes to appropriate executor based on `tool.type` ([src/mcp/server.ts:736-862]())
7. **Result Formatting** - Wraps result in MCP response format ([src/utils/mcp.ts]())
8. **Telemetry Tracking** - Records execution metrics if enabled ([src/mcp/server.ts:903-920]())

**Sources:** [src/mcp/server.ts:595-891]()

## Component Relationships

```mermaid
graph TB
    subgraph "Configuration & Initialization"
        ProcessInput["processInput()<br/>Normalize config sources"]
        LoadTools["loadToolsFromInput()<br/>Fetch and prepare tools"]
        ActorsMcpServerOptions["ActorsMcpServerOptions<br/>Final configuration object"]
    end
    
    subgraph "Core Server"
        ActorsMcpServer["ActorsMcpServer<br/>Main orchestrator"]
        ToolRegistry["tools Map<br/>Tool storage"]
        RequestHandlers["Request Handlers<br/>Tool/Task/Prompt/Resource"]
    end
    
    subgraph "Tool Management"
        UpsertTools["upsertTools()<br/>Add/update tools"]
        RemoveTools["removeToolsByName()<br/>Delete tools"]
        LoadActors["loadActorsAsTools()<br/>Fetch from Apify API"]
        ToolsChangedHandler["toolsChangedHandler?<br/>State sync callback"]
    end
    
    subgraph "Execution System"
        ExecuteToolAndUpdateTask["executeToolAndUpdateTask()<br/>Async task execution"]
        CreateProgressTracker["createProgressTracker()<br/>Progress notifications"]
        TaskStore["taskStore<br/>Task state storage"]
    end
    
    subgraph "External Services"
        ApifyClient["ApifyClient<br/>Platform API"]
        MCPClients["MCP Clients<br/>External actor-mcp tools"]
        Telemetry["trackToolCall()<br/>Segment analytics"]
    end
    
    ProcessInput --> ActorsMcpServerOptions
    LoadTools --> ActorsMcpServerOptions
    ActorsMcpServerOptions --> ActorsMcpServer
    
    ActorsMcpServer --> ToolRegistry
    ActorsMcpServer --> RequestHandlers
    
    RequestHandlers --> ToolRegistry
    RequestHandlers --> ExecuteToolAndUpdateTask
    
    UpsertTools --> ToolRegistry
    RemoveTools --> ToolRegistry
    LoadActors --> UpsertTools
    
    UpsertTools -.notifies.-> ToolsChangedHandler
    RemoveTools -.notifies.-> ToolsChangedHandler
    
    ExecuteToolAndUpdateTask --> CreateProgressTracker
    ExecuteToolAndUpdateTask --> TaskStore
    
    LoadActors --> ApifyClient
    RequestHandlers --> ApifyClient
    RequestHandlers --> MCPClients
    RequestHandlers -.tracks.-> Telemetry
```

**Sources:** [src/mcp/server.ts:95-1222](), [src/main.ts](), [src/utils/progress.ts]()

## Code Organization

The codebase is organized into functional modules:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `src/mcp/` | MCP protocol implementation | `server.ts` (main class), `client.ts` (proxy), `utils.ts` |
| `src/tools/` | Tool implementations | `index.ts` (categories), `default/`, `openai/` |
| `src/resources/` | Resource and widget handling | `resource_service.ts`, `widgets.ts` |
| `src/prompts/` | Prompt templates | `index.ts`, individual prompt files |
| `src/utils/` | Shared utilities | `mcp.ts`, `logging.ts`, `progress.ts`, `tools.ts` |
| `src/web/` | OpenAI widget frontend | React components for ChatGPT UI |
| `src/*.ts` | Transport implementations | `stdio.ts`, `sse.ts`, `http.ts`, `main.ts` |

The main entry points are:
- **CLI**: `src/stdio.ts` - Sets up STDIO transport and starts server
- **HTTP**: `src/http.ts` - Sets up HTTP streaming transport
- **SSE**: `src/sse.ts` - Sets up legacy SSE transport (deprecated)
- **Library**: `src/index.ts` - Exports public API for programmatic use

**Sources:** Repository structure, [src/index.ts](), [src/stdio.ts](), [src/http.ts](), [src/sse.ts]()

## State Management

The server maintains several types of state:

```mermaid
graph TB
    subgraph "Server State"
        ToolsMap["tools: Map&lt;string, ToolEntry&gt;<br/>In-memory tool registry"]
        CurrentLogLevel["currentLogLevel: string<br/>Logging filter level"]
        TelemetryConfig["telemetryEnabled: boolean<br/>telemetryEnv: TelemetryEnv"]
        AvailableWidgets["availableWidgets: Map&lt;string, AvailableWidget&gt;<br/>Widget availability cache"]
    end
    
    subgraph "Persistent State (Optional)"
        TaskStoreImpl["taskStore: TaskStore<br/>InMemoryTaskStore | RedisTaskStore"]
        ActorStoreImpl["actorStore?: ActorStore<br/>Redis cache (optional)"]
    end
    
    subgraph "External State"
        ApifyPlatform["Apify Platform<br/>Actor metadata, runs, datasets"]
        SegmentTracking["Segment Analytics<br/>Telemetry events"]
    end
    
    subgraph "Session State"
        MCPSessionId["mcpSessionId: string<br/>Injected by transport"]
        ProgressToken["progressToken: string | number<br/>Client-provided for notifications"]
    end
    
    ToolsMap -.sync to.-> ActorStoreImpl
    TaskStoreImpl -.scoped by.-> MCPSessionId
    
    ToolsMap -.fetch from.-> ApifyPlatform
    TelemetryConfig -.tracks to.-> SegmentTracking
```

**State Scoping:**
- **Server-level**: `tools`, `currentLogLevel`, `telemetryEnabled` - shared across all sessions
- **Session-level**: Task operations scoped by `mcpSessionId` to isolate clients
- **Request-level**: `progressToken`, `apifyToken` - passed in individual requests

The `mcpSessionId` is critical for multi-session isolation, especially in hosted deployments where a single server instance handles multiple clients simultaneously.

**Sources:** [src/mcp/server.ts:96-114](), [src/types.ts]()

## Extension Points

The architecture provides several extension mechanisms:

1. **Custom Transport** - Implement `Transport` interface from MCP SDK
2. **Custom Task Store** - Implement `TaskStore` interface for distributed state
3. **Custom Actor Store** - Implement `ActorStore` interface for caching
4. **Custom Executor** - Add new `ServerMode` and `ActorExecutor` implementation
5. **Tool Categories** - Add new tool categories in `src/tools/index.ts`
6. **Tools Changed Handler** - Register callback via `registerToolsChangedHandler()`

**Sources:** [src/mcp/server.ts:212-217](), [src/types.ts]()

---

