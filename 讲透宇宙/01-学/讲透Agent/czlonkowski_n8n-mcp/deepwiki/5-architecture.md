<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 5 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [src/index.ts](src/index.ts)
- [src/mcp-engine.ts](src/mcp-engine.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/types/additional-tools.ts](src/types/additional-tools.ts)
- [src/types/index.ts](src/types/index.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)

</details>



This document provides a comprehensive overview of the n8n-mcp system architecture, covering the major subsystems and their interactions. For detailed information about specific components, refer to the linked sub-pages below.

## Scope

This page describes the high-level architecture of n8n-mcp, focusing on:

- System components and their responsibilities
- Data flow between subsystems
- Request processing lifecycle
- Design patterns and architectural decisions

For implementation details of individual subsystems, see:
- [MCP Server Core](#5.1) - Protocol handling and tool routing
- [Transport Layer](#5.2) - STDIO, HTTP, and SSE communication
- [Database System](#5.3) - SQLite storage and memory management
- [Node Repository and Versioning](#5.4) - Node type normalization and versioning
- [Validation Framework](#5.5) - Multi-level workflow validation
- [Workflow Diff Engine](#5.6) - Incremental workflow updates
- [Session Management](#5.7) - Multi-tenant session handling
- [N8n API Client](#5.8) - Instance communication and caching
- [Community Node System](#5.9) - Integration of 1,029+ community nodes
- [Template Management System](#5.10) - Template discovery and metadata

## System Overview

n8n-mcp is a Model Context Protocol (MCP) server that provides AI assistants with structured access to n8n workflow automation documentation and management capabilities. The system architecture is organized into distinct layers with clear separation of concerns.

### Code Entity Space to System Architecture

The following diagram bridges the high-level system components with the specific classes and files that implement them.

```mermaid
graph TB
    subgraph "Client Layer"
        Claude["Claude Desktop<br/>stdio"]
        N8N["n8n MCP Client Tool<br/>HTTP"]
        Remote["Remote Clients<br/>HTTP + SSE"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["StdioServerTransport"]
        HTTPTransport["StreamableHTTPServerTransport<br/>SingleSessionHTTPServer"]
        SSETransport["SSEServerTransport"]
    end
    
    subgraph "MCP Server Core"
        Server["N8NDocumentationMCPServer<br/>[src/mcp/server.ts]"]
        ToolRegistry["Tool Registry<br/>36 tools<br/>[src/mcp/tools.ts]"]
        UIRegistry["UIAppRegistry<br/>[src/mcp/ui.ts]"]
    end
    
    subgraph "Service Layer"
        NodeRepo["NodeRepository<br/>[src/database/node-repository.ts]"]
        TemplateService["TemplateService<br/>[src/templates/template-service.ts]"]
        WorkflowValidator["WorkflowValidator<br/>[src/services/workflow-validator.ts]"]
        DiffEngine["WorkflowDiffEngine<br/>[src/services/workflow-diff-engine.ts]"]
        N8NClient["N8nApiClient<br/>[src/services/n8n-api-client.ts]"]
    end
    
    subgraph "Data Layer"
        SharedDB["SharedDatabase<br/>[src/database/shared-database.ts]"]
        Database["DatabaseAdapter<br/>[src/database/database-adapter.ts]"]
        NodesDB[("nodes.db<br/>SQLite FTS5")]
    end
    
    subgraph "External Systems"
        N8NAPI["n8n Instance<br/>REST API"]
    end
    
    Claude -->|stdio| StdioTransport
    N8N -->|HTTP| HTTPTransport
    Remote -->|SSE| SSETransport
    
    StdioTransport --> Server
    HTTPTransport --> Server
    SSETransport --> Server
    
    Server --> ToolRegistry
    Server --> UIRegistry
    
    ToolRegistry --> NodeRepo
    ToolRegistry --> TemplateService
    ToolRegistry --> WorkflowValidator
    ToolRegistry --> DiffEngine
    ToolRegistry --> N8NClient
    
    NodeRepo --> SharedDB
    TemplateService --> SharedDB
    SharedDB --> Database
    Database --> NodesDB
    
    N8NClient --> N8NAPI
    DiffEngine --> N8NClient
```

**Sources:** [src/mcp/server.ts:1-248](), [package.json:1-181](), [src/mcp-engine.ts:35-49]()

## Core Components

### N8NDocumentationMCPServer

The `N8NDocumentationMCPServer` class is the central coordinator that implements the MCP protocol. It handles:

- **Protocol Negotiation**: Implements `negotiateProtocolVersion` to ensure compatibility [src/mcp/server.ts:45-48]().
- **Tool Registration**: Manages documentation tools (`n8nDocumentationToolsFinal`) and management tools (`n8nManagementTools`) [src/mcp/server.ts:15-18]().
- **Database Lifecycle**: Initializes connections via `initializeDatabase` using `createDatabaseAdapter` [src/mcp/server.ts:24-25]().
- **Request Routing**: Dispatches `CallToolRequestSchema` to appropriate handlers [src/mcp/server.ts:4-10]().

| Dependency | Class / Type | Purpose |
|------------|------|---------|
| `db` | `DatabaseAdapter` | SQLite abstraction (BetterSQLite3/SqlJs) |
| `repository` | `NodeRepository` | Data access for 1,851 nodes |
| `templateService` | `TemplateService` | Logic for 2,709 workflow templates |
| `cache` | `SimpleCache` | TTL-based result caching |
| `instanceContext` | `InstanceContext` | Multi-tenant configuration state |

**Sources:** [src/mcp/server.ts:170-195](), [package.json:1-10]()

### SingleSessionHTTPServer

The HTTP server implementation provides multi-tenant support:

- **Session Isolation**: Each session maintains independent `N8NDocumentationMCPServer` instances via `SingleSessionHTTPServer` [src/mcp-engine.ts:9-12]().
- **Authentication**: Bearer token validation with rate limiting via `express-rate-limit` [package.json:16-17]().
- **Session Persistence**: API for exporting and restoring session state [src/mcp-engine.ts:146-176]().

**Sources:** [src/mcp-engine.ts:35-49](), [package.json:16-17]()

## Request Processing Flow

The following sequence diagram tracks a tool call through the code entities.

```mermaid
sequenceDiagram
    participant Client
    participant Transport as "Server Transport"
    participant Server as "N8NDocumentationMCPServer"
    participant Validator as "ToolValidation"
    participant Handler as "Tool Handler"
    participant Repo as "NodeRepository"
    participant DB as "SharedDatabase"
    
    Client->>Transport: JSON-RPC CallToolRequest
    Transport->>Server: processRequest()
    
    Server->>Validator: validateParameters()
    Note over Validator: [src/utils/validation-schemas.ts]
    Validator-->>Server: OK / Error
    
    Server->>Handler: executeTool()
    
    alt Documentation (e.g., search_nodes)
        Handler->>Repo: searchNodes()
        Repo->>DB: getSharedDatabase()
        Note over DB: [src/database/shared-database.ts]
        DB-->>Repo: Database Connection
        Repo-->>Handler: Node Results
    end
    
    alt Management (e.g., n8n_executions)
        Handler->>Handler: n8nHandlers.getExecutions()
        Note over Handler: [src/mcp/handlers-n8n-manager.ts]
        Handler-->>Server: Execution Data
    end
    
    Handler-->>Server: ToolResponse
    Server-->>Transport: JSON-RPC Response
    Transport-->>Client: Final Output
```

**Sources:** [src/mcp/server.ts:170-200](), [src/mcp/handlers-n8n-manager.ts:36-36]()

## Memory Architecture

A critical design feature is the shared database pool, which prevents memory exhaustion in multi-session deployments by sharing the SQLite memory footprint across sessions.

- **`getSharedDatabase`**: Returns a singleton database state with reference counting [src/mcp/server.ts:25-25]().
- **`releaseSharedDatabase`**: Decrements the reference count and closes the connection only when it reaches zero [src/mcp/server.ts:25-25]().
- **Memory Impact**: Mitigates memory growth by preventing redundant SQLite buffer allocations across concurrent user sessions.

**Sources:** [src/mcp/server.ts:183-185](), [CHANGELOG.md:48-54]()

## Database Adapter Strategy

The system uses a `DatabaseAdapter` abstraction to support both native and WASM SQLite implementations.

| Adapter | Implementation | Use Case |
|---------|---------------|----------|
| `BetterSQLite3Adapter` | `better-sqlite3` | Native C++ performance, default for Docker/Linux |
| `SqlJsAdapter` | `sql.js` | WASM-based, used for Windows or when native build fails |

**Sources:** [src/mcp/server.ts:24-25](), [package.json:25, 58]()

## Validation Architecture

The validation framework is organized into a multi-level strategy to support different AI interaction patterns.

- **`ConfigValidator`**: Base validation for 22 `NodePropertyTypes` [src/mcp/server.ts:28-28]().
- **`EnhancedConfigValidator`**: Operation-aware validation that understands node context (e.g., which fields are required for a "Delete" vs "Create" operation) [src/mcp/server.ts:29-29]().
- **`WorkflowValidator`**: High-level validation of the entire graph, including reachability and connection types [src/mcp/server.ts:34-34]().

**Sources:** [src/mcp/server.ts:28-34]()

## Workflow Diff Engine

The system handles incremental updates to workflows, allowing AI agents to modify existing structures without full re-transmissions.

- **Operation Types**: Supports 17 types including `addNode`, `updateNode`, `removeNode`, and `patchNodeField` [CHANGELOG.md:14-14]().
- **Atomic Execution**: Operations are processed via `handleUpdatePartialWorkflow` to ensure workflow integrity [src/mcp/server.ts:37-37]().
- **Smart Parameters**: Maps semantic names (like `branch='true'`) to technical indices.

**Sources:** [src/mcp/server.ts:37-37](), [CHANGELOG.md:14-14]()

## Data Layer Architecture

The data layer manages the core knowledge base stored in `data/nodes.db`.

- **Nodes Table**: Stores metadata for 1,851 nodes, including 822 core and 1,029 community packages [README.md:18-18]().
- **Templates Table**: Contains 2,709 pre-built workflows [README.md:24-24]().
- **FTS5 Search**: Provides full-text search across node documentation and template descriptions [data/nodes.db:1-10]().

**Sources:** [data/nodes.db:1-32](), [README.md:12-25](), [package.json:65, 84-85]()

---

