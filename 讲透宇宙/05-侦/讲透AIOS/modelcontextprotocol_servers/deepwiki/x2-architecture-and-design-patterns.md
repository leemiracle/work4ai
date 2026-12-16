<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · extra page Architecture and Design Patterns · fetched 2026-11-16 -->

# Architecture and Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/AGENTS.md](src/everything/AGENTS.md)
- [src/everything/__tests__/tools.test.ts](src/everything/__tests__/tools.test.ts)
- [src/everything/docs/extension.md](src/everything/docs/extension.md)
- [src/everything/docs/how-it-works.md](src/everything/docs/how-it-works.md)
- [src/everything/docs/instructions.md](src/everything/docs/instructions.md)
- [src/everything/docs/startup.md](src/everything/docs/startup.md)
- [src/everything/docs/structure.md](src/everything/docs/structure.md)
- [src/everything/index.ts](src/everything/index.ts)
- [src/everything/prompts/index.ts](src/everything/prompts/index.ts)
- [src/everything/prompts/resource.ts](src/everything/prompts/resource.ts)
- [src/everything/resources/index.ts](src/everything/resources/index.ts)
- [src/everything/server/index.ts](src/everything/server/index.ts)
- [src/everything/tools/trigger-url-elicitation.ts](src/everything/tools/trigger-url-elicitation.ts)
- [src/everything/transports/streamableHttp.ts](src/everything/transports/streamableHttp.ts)

</details>



This document describes the architectural patterns and design principles of the Everything Server. It covers the server factory pattern, modular component organization, registration mechanisms, session management, and extension points. For information about specific features and capabilities exposed by the server, see [Tools and Features Reference](#2.1.2). For transport-specific implementations, see [Transport Implementations](#2.1.3).

## Purpose and Design Philosophy

The Everything Server serves as a comprehensive reference implementation demonstrating all Model Context Protocol features. Its architecture prioritizes:

- **Modularity**: Components (tools, prompts, resources) are organized in separate modules with consistent registration patterns [src/everything/docs/architecture.md:19-23]().
- **Extensibility**: Well-defined extension points allow adding new capabilities without modifying core infrastructure [src/everything/docs/architecture.md:42]().
- **Multi-client support**: Session management enables multiple concurrent client connections, demonstrating per-session data tracking like resource subscriptions [src/everything/docs/architecture.md:25-28]().
- **Capability negotiation**: Conditional registration adapts to client capabilities discovered during initialization [src/everything/server/index.ts:94-104]().

The server is intentionally designed as a teaching tool, with clear separation of concerns and patterns that developers can replicate in their own MCP servers.

Sources: [src/everything/docs/architecture.md:13-28](), [src/everything/server/index.ts:94-104]()

## Overall Component Architecture

The Everything Server follows a layered architecture with clear separation between transport handling, server core, and feature implementations:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["index.ts<br/>CLI launcher"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["stdio.ts<br/>StdioServerTransport"]
        SSETransport["sse.ts<br/>SSEServerTransport<br/>Express endpoints"]
        HTTPTransport["streamableHttp.ts<br/>StreamableHTTPServerTransport"]
    end
    
    subgraph "Server Core"
        Factory["server/index.ts<br/>createServer()<br/>McpServer instance"]
        Instructions["docs/instructions.md<br/>Server instructions"]
        Capabilities["Declared capabilities:<br/>tools, logging, prompts<br/>resources, tasks"]
    end
    
    subgraph "Feature Registration"
        ToolsReg["tools/index.ts<br/>registerTools()<br/>registerConditionalTools()"]
        PromptsReg["prompts/index.ts<br/>registerPrompts()"]
        ResourcesReg["resources/index.ts<br/>registerResources()"]
        SubscriptionsReg["resources/subscriptions.ts<br/>setSubscriptionHandlers()"]
    end
    
    subgraph "Individual Features"
        Tools["tools/*.ts<br/>20+ tool implementations"]
        Prompts["prompts/*.ts<br/>4 prompt implementations"]
        Resources["resources/*.ts<br/>Static + dynamic resources"]
    end
    
    subgraph "Session Management"
        Logging["server/logging.ts<br/>stopSimulatedLogging()"]
        Session["resources/session.ts<br/>Session-scoped resources"]
        Roots["server/roots.ts<br/>syncRoots()"]
        Tasks["InMemoryTaskStore<br/>InMemoryTaskMessageQueue"]
    end
    
    CLI --> StdioTransport
    CLI --> SSETransport
    CLI --> HTTPTransport
    
    StdioTransport --> Factory
    SSETransport --> Factory
    HTTPTransport --> Factory
    
    Factory --> Instructions
    Factory --> Capabilities
    Factory --> ToolsReg
    Factory --> PromptsReg
    Factory --> ResourcesReg
    Factory --> SubscriptionsReg
    
    ToolsReg --> Tools
    PromptsReg --> Prompts
    ResourcesReg --> Resources
    
    Factory --> Logging
    Factory --> Session
    Factory --> Roots
    Factory --> Tasks
```

**Diagram: Component hierarchy and initialization flow**

This architecture enables transport-agnostic server implementation where the same core server factory (`createServer()`) works with stdio, SSE, and HTTP transports. Each transport manages its own connection lifecycle while delegating feature implementation to the shared server core.

Sources: [src/everything/docs/architecture.md:13-28](), [src/everything/docs/structure.md:10-64](), [src/everything/index.ts:1-42](), [src/everything/server/index.ts:35-118]()

## Server Factory Pattern

The server factory pattern centralizes server creation and configuration in `src/everything/server/index.ts`. The `createServer()` function returns a configured `McpServer` instance along with lifecycle callbacks:

```mermaid
graph LR
    subgraph "Factory Function"
        CreateServer["createServer()"]
    end
    
    subgraph "Server Configuration"
        McpInstance["new McpServer()"]
        CapDeclare["Declare capabilities:<br/>tools, logging, prompts<br/>resources, tasks"]
        LoadInstructions["readInstructions()<br/>docs/instructions.md"]
    end
    
    subgraph "Registration Phase"
        RegTools["registerTools(server)"]
        RegResources["registerResources(server)"]
        RegPrompts["registerPrompts(server)"]
        SetSubs["setSubscriptionHandlers(server)"]
    end
    
    subgraph "Return Value"
        ServerObj["ServerFactoryResponse<br/>{ server, cleanup }"]
    end
    
    subgraph "Post-Initialization"
        OnInit["server.oninitialized handler"]
        CondTools["registerConditionalTools(server)"]
        SyncRoots["syncRoots(server, sessionId)"]
    end
    
    CreateServer --> McpInstance
    McpInstance --> CapDeclare
    CapDeclare --> LoadInstructions
    LoadInstructions --> RegTools
    RegTools --> RegResources
    RegResources --> RegPrompts
    RegPrompts --> SetSubs
    SetSubs --> ServerObj
    
    ServerObj --> OnInit
    OnInit --> CondTools
    OnInit --> SyncRoots
```

**Diagram: Server factory initialization sequence**

The factory returns a `ServerFactoryResponse` containing:

| Component | Type | Purpose |
|-----------|------|---------|
| `server` | `McpServer` | Configured MCP server instance with task stores and capabilities [src/everything/server/index.ts:46-79]() |
| `cleanup` | `(sessionId?: string) => void` | Function to stop logging, resource updates, and clean up task store timers [src/everything/server/index.ts:109-117]() |

The `oninitialized` hook performs post-handshake setup like registering conditional tools and syncing roots after a short delay to ensure the client is ready to receive requests [src/everything/server/index.ts:94-104]().

Sources: [src/everything/server/index.ts:35-118](), [src/everything/docs/structure.md:120-125]()

## Modular Component Registration

Each feature type (tools, prompts, resources) follows a consistent registration pattern with a central orchestrator and individual feature modules:

```mermaid
graph TB
    subgraph "Tools Registration Pattern"
        ToolsIndex["tools/index.ts<br/>registerTools()"]
        ToolModules["Individual tool files:<br/>echo.ts, get-sum.ts,<br/>trigger-sampling-request.ts..."]
        ToolRegister["Each exports<br/>registerXTool(server)"]
    end
    
    subgraph "Prompts Registration Pattern"
        PromptsIndex["prompts/index.ts<br/>registerPrompts()"]
        PromptModules["Individual prompt files:<br/>simple.ts, args.ts,<br/>completions.ts, resource.ts"]
        PromptRegister["Each exports<br/>registerXPrompt(server)"]
    end
    
    subgraph "Resources Registration Pattern"
        ResourcesIndex["resources/index.ts<br/>registerResources()"]
        ResourceModules["Individual resource files:<br/>files.ts, templates.ts"]
        ResourceRegister["Each exports<br/>registerXResources(server)"]
    end
    
    subgraph "SDK Registration APIs"
        ToolAPI["server.registerTool(...)"]
        PromptAPI["server.registerPrompt(...)"]
        ResourceAPI["server.registerResource(...)<br/>server.registerResourceTemplate(...)"]
    end
    
    ToolsIndex --> ToolModules
    ToolModules --> ToolRegister
    ToolRegister --> ToolAPI
    
    PromptsIndex --> PromptModules
    PromptModules --> PromptRegister
    PromptRegister --> PromptAPI
    
    ResourcesIndex --> ResourceModules
    ResourceModules --> ResourceRegister
    ResourceRegister --> ResourceAPI
```

**Diagram: Registration pattern across component types**

This pattern provides several benefits:

- **Consistency**: All feature types follow the same organizational structure [src/everything/docs/structure.md:10-60]().
- **Discoverability**: Central index files (`tools/index.ts`, `prompts/index.ts`, `resources/index.ts`) provide complete feature listings [src/everything/tools/index.ts:1-39](), [src/everything/prompts/index.ts:1-17](), [src/everything/resources/index.ts:1-15]().
- **Isolation**: Individual feature files are self-contained with their own schemas, handlers, and registration logic [src/everything/prompts/resource.ts:23-93]().
- **Extensibility**: New features are added by creating a file and importing it in the index [src/everything/docs/extension.md:10-23]().

Sources: [src/everything/tools/index.ts:1-55](), [src/everything/prompts/index.ts:1-17](), [src/everything/resources/index.ts:1-15](), [src/everything/docs/structure.md:10-60]()

## Conditional Tool Registration

Some tools require client capabilities that aren't known until after the initialization handshake. The server implements a two-phase registration pattern:

```mermaid
graph TB
    subgraph "Initial Registration"
        CreateServer["createServer() called"]
        RegStandard["registerTools(server)<br/>Registers core tools"]
    end
    
    subgraph "Client Connection"
        Transport["Transport connects"]
        Initialize["Client sends initialize request"]
        Handshake["Capabilities exchanged"]
        OnInit["server.oninitialized handler fires"]
    end
    
    subgraph "Conditional Registration"
        RegConditional["registerConditionalTools(server)"]
        
        RootsCheck["registerGetRootsListTool"]
        SamplingCheck["registerTriggerSamplingRequestTool<br/>registerTriggerSamplingRequestAsyncTool"]
        ElicitCheck["registerTriggerElicitationRequestTool<br/>registerTriggerUrlElicitationTool<br/>registerTriggerElicitationRequestAsyncTool"]
        TasksCheck["registerSimulateResearchQueryTool"]
    end
    
    CreateServer --> RegStandard
    RegStandard --> Transport
    Transport --> Initialize
    Initialize --> Handshake
    Handshake --> OnInit
    OnInit --> RegConditional
    
    RegConditional --> RootsCheck
    RegConditional --> SamplingCheck
    RegConditional --> ElicitCheck
    RegConditional --> TasksCheck
```

**Diagram: Conditional tool registration flow**

The split between `registerTools()` and `registerConditionalTools()` is defined in `src/everything/tools/index.ts`:

| Registration Phase | Tools Examples | Dependency |
|-------------------|-------|------------|
| Initial | `echo`, `get-env`, `get-sum`, `trigger-long-running-operation` | None [src/everything/tools/index.ts:26-39]() |
| Conditional | `get-roots-list` | Roots capability [src/everything/tools/index.ts:46]() |
| Conditional | `trigger-sampling-request`, `trigger-sampling-request-async` | Sampling capability [src/everything/tools/index.ts:49-53]() |
| Conditional | `trigger-elicitation-request`, `trigger-url-elicitation` | Elicitation capability [src/everything/tools/index.ts:47-48]() |
| Conditional | `simulate-research-query` | Tasks API support [src/everything/tools/index.ts:51]() |

This ensures that tools are only exposed when the client can support their required capabilities [src/everything/tools/index.ts:41-44]().

Sources: [src/everything/tools/index.ts:22-55](), [src/everything/server/index.ts:94-98]()

## Session Management Architecture

The server supports multiple concurrent clients through session-scoped state management, particularly in SSE and Streamable HTTP transports:

```mermaid
graph TB
    subgraph "Transport Layer"
        StdioT["stdio.ts<br/>Single session"]
        SSET["sse.ts<br/>transports: Map<sessionId, transport>"]
        HTTPT["streamableHttp.ts<br/>transports: Map<sessionId, transport>"]
    end
    
    subgraph "Session-Scoped State"
        LoggingState["logging.ts<br/>loggingIntervals: Map<sessionId, interval>"]
        SubscriptionState["subscriptions.ts<br/>subscribedUris: Map<uri, Set<sessionId>>"]
        SessionResources["session.ts<br/>sessionResources: Map<uri, resource>"]
        TaskState["InMemoryTaskStore<br/>Tracks tasks per session"]
    end
    
    subgraph "Lifecycle Management"
        Cleanup["cleanup(sessionId?)"]
        
        StopLogging["stopSimulatedLogging(sessionId)"]
        StopUpdates["stopSimulatedResourceUpdates(sessionId)"]
        TaskCleanup["taskStore.cleanup()"]
    end
    
    StdioT --> Cleanup
    SSET --> Cleanup
    HTTPT --> Cleanup
    
    Cleanup --> StopLogging
    Cleanup --> StopUpdates
    Cleanup --> TaskCleanup
    
    StopLogging --> LoggingState
    StopUpdates --> SubscriptionState
    TaskCleanup --> TaskState
```

**Diagram: Session management and state isolation**

Session management follows these principles:

1. **Transport-managed identity**: Each transport determines session tracking. Streamable HTTP uses an `InMemoryEventStore` and a map of session IDs to transports [src/everything/transports/streamableHttp.ts:54-57]().
2. **State isolation**: Per-session state is stored in `Map` structures keyed by `sessionId`.
3. **Lifecycle hooks**: The `cleanup(sessionId?)` function ensures proper resource disposal when sessions end by stopping intervals and cleaning up task timers [src/everything/server/index.ts:109-117]() [src/everything/server/index.ts:109-117]().
4. **Resumability**: Streamable HTTP implements an `EventStore` to allow clients to replay events after a reconnection using `last-event-id` [src/everything/transports/streamableHttp.ts:11-37]().

Sources: [src/everything/server/index.ts:107-118](), [src/everything/transports/streamableHttp.ts:11-134](), [src/everything/docs/architecture.md:25-28]()

## Component Organization by Feature Type

The server organizes implementations into primary feature directories:

### Tools Directory Structure

`src/everything/tools/` contains executable function implementations [src/everything/docs/structure.md:39-59]():

| File | Tool Name | Purpose |
|------|-----------|---------|
| `echo.ts` | `echo` | Simple input validation and response demo [src/everything/__tests__/tools.test.ts:46-80]() |
| `get-env.ts` | `get-env` | Process environment access demo [src/everything/__tests__/tools.test.ts:157-185]() |
| `trigger-long-running-operation.ts` | `trigger-long-running-operation` | Progress notification demo [src/everything/docs/structure.md:56]() |
| `simulate-research-query.ts` | `simulate-research-query` | Experimental Tasks API demo [src/everything/docs/structure.md:51]() |
| `trigger-url-elicitation.ts` | `trigger-url-elicitation` | URL elicitation via request or error path [src/everything/tools/trigger-url-elicitation.ts:80-156]() |

### Prompts Directory Structure

`src/everything/prompts/` contains template implementations [src/everything/docs/structure.md:23-28]():

| File | Prompt Name | Features Demonstrated |
|------|-------------|----------------------|
| `simple.ts` | `simple-prompt` | Basic prompt with no arguments [src/everything/docs/structure.md:106-107]() |
| `args.ts` | `args-prompt` | Argument handling in prompt templates [src/everything/docs/structure.md:108-109]() |
| `completions.ts` | `completable-prompt` | SDK `completable` helper for auto-complete [src/everything/docs/structure.md:110-111]() |
| `resource.ts` | `resource-prompt` | Embedding dynamic resources in prompts [src/everything/prompts/resource.ts:23-93]() |

### Resources Directory Structure

`src/everything/resources/` contains data source implementations [src/everything/docs/structure.md:29-34]():

| File | Resources | Pattern |
|------|-----------|---------|
| `files.ts` | `demo://resource/static/document/*` | Static file-based resources from `docs/` [src/everything/docs/structure.md:125-128]() |
| `templates.ts` | `demo://resource/dynamic/*` | URI template-driven dynamic resources [src/everything/docs/structure.md:119-124]() |
| `session.ts` | `demo://resource/session/*` | Dynamically registered session-scoped resources [src/everything/docs/how-it-works.md:33-37]() |

Sources: [src/everything/docs/structure.md:23-59](), [src/everything/docs/how-it-works.md:31-37]()

## Extension Points

The architecture provides three well-defined extension points for adding new capabilities:

```mermaid
graph LR
    subgraph "Extension Pattern"
        NewFeature["New Feature Implementation"]
        ExportReg["Export registerX(server) function"]
        UpdateIndex["Import and call in index.ts"]
        ServerFactory["Server factory calls registrations"]
    end
    
    subgraph "Tool Extension"
        NewTool["Create tools/new-tool.ts"]
        ToolExport["export registerNewTool(server)"]
        ToolIndex["Import in tools/index.ts"]
        ToolReg["Called from registerTools()"]
    end
    
    subgraph "Prompt Extension"
        NewPrompt["Create prompts/new-prompt.ts"]
        PromptExport["export registerNewPrompt(server)"]
        PromptIndex["Import in prompts/index.ts"]
        PromptReg["Called from registerPrompts()"]
    end
    
    subgraph "Resource Extension"
        NewResource["Create resources/new-resource.ts"]
        ResourceExport["export registerNewResource(server)"]
        ResourceIndex["Import in resources/index.ts"]
        ResourceReg["Called from registerResources()"]
    end
    
    NewFeature --> ExportReg
    ExportReg --> UpdateIndex
    UpdateIndex --> ServerFactory
    
    NewTool --> ToolExport
    ToolExport --> ToolIndex
    ToolIndex --> ToolReg
    
    NewPrompt --> PromptExport
    PromptExport --> PromptIndex
    PromptIndex --> PromptReg
    
    NewResource --> ResourceExport
    ResourceExport --> ResourceIndex
    ResourceIndex --> ResourceReg
```

**Diagram: Extension points and registration flow**

Extension follows a three-step process:

1. **Create feature file**: Add a new file in the appropriate directory (e.g., `src/everything/tools/`) [src/everything/docs/structure.md:11]().
2. **Implement registration function**: Export a `registerX(server)` function that uses the SDK's registration APIs (e.g., `server.registerPrompt` [src/everything/docs/extension.md:17]()).
3. **Wire into index**: Import and call the registration function from the appropriate index file (e.g., `tools/index.ts` [src/everything/tools/index.ts:26-38]()).

Sources: [src/everything/tools/index.ts:1-55](), [src/everything/prompts/index.ts:1-17](), [src/everything/resources/index.ts:1-15]()

## Design Principles Summary

The Everything Server architecture embodies several key design principles:

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **Factory Pattern** | `createServer()` centralizes configuration [src/everything/server/index.ts:35-118]() | Single source of truth for server creation |
| **Module Registration** | `registerTools()`, `registerPrompts()`, etc. [src/everything/tools/index.ts:26-38]() | Consistent extension pattern across feature types |
| **Capability Negotiation** | `registerConditionalTools()` after initialization [src/everything/server/index.ts:94-98]() | Adapts to client capabilities |
| **Session Isolation** | `Map` structures keyed by `sessionId` [src/everything/transports/streamableHttp.ts:54-57]() | Supports both single and multi-client scenarios |
| **Transport Abstraction** | Dynamic import based on CLI argument [src/everything/index.ts:7-35]() | Same server core works with stdio, SSE, HTTP |
| **Lifecycle Management** | `cleanup()` callback for session termination [src/everything/server/index.ts:109-117]() | Prevents resource leaks and dangling timers |

Sources: [src/everything/docs/architecture.md:13-28](), [src/everything/server/index.ts:35-118](), [src/everything/index.ts:1-42]()

---

