<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/index.ts](src/mcp/index.ts)
- [src/server.ts](src/server.ts)

</details>



This document provides a high-level overview of the figma-developer-mcp system architecture, explaining how components fit together and the design philosophy behind the system. The architecture enables AI coding assistants to access Figma design data through the Model Context Protocol (MCP), with a focus on simplicity, flexibility, and AI-optimized output.

For detailed implementation specifics, see the subsystem pages: [Core Server System](#3.1), [Transport Layer](#3.2), [Figma Integration](#3.3), [Data Processing Pipeline](#3.4), and [Configuration System](#3.5).

## Design Philosophy

The figma-developer-mcp architecture follows two core principles:

### Unix Philosophy for Tools
Tools should have one job and few arguments. The MCP tools (`get_figma_data` and `download_figma_images`) are kept simple to avoid confusing LLMs during invocation. Project-level configuration options are set via command-line arguments rather than tool parameters.

### Focused Scope
The MCP server focuses exclusively on **ingesting designs for AI consumption**. Features outside this scope (image manipulation, CMS syncing, code generation, third-party integrations) are intentionally excluded to maintain clear boundaries, better maintainability, and reliable AI integration.

Sources: [src/mcp/tools/index.ts:8-13](), [src/mcp/index.ts:75-121]()

## System Overview

The figma-developer-mcp system operates as an MCP server that bridges Figma's design platform with AI coding assistants. The system supports multiple operational modes (stdio, HTTP) and employs a sophisticated data transformation pipeline to convert verbose Figma API responses into AI-optimized formats.

### Overall System Architecture

```mermaid
graph TB
    subgraph "External Clients"
        Cursor["AI Coding Tools<br/>(e.g., Cursor)"]
        User["Developer/User"]
    end
    
    subgraph "figma-developer-mcp Package"
        CLI["CLI Entry Point<br/>dist/bin.js"]
        
        subgraph "MCP Server Layer"
            ServerCore["startServer()<br/>src/server.ts"]
            MCPServer["McpServer<br/>src/mcp/index.ts"]
            Config["getServerConfig()<br/>src/config.ts"]
        end
        
        subgraph "Transport Layer"
            Stdio["StdioServerTransport"]
            StreamHTTP["StreamableHTTPServerTransport"]
        end
        
        subgraph "Business Logic"
            FigmaService["FigmaService<br/>src/services/figma.ts"]
            Pipeline["Data Pipeline<br/>src/index.ts"]
        end
        
        subgraph "MCP Tools"
            GetDataTool["get_figma_data<br/>src/mcp/tools/index.ts"]
            DownloadImagesTool["download_figma_images<br/>src/mcp/tools/index.ts"]
        end
    end
    
    subgraph "External Services"
        FigmaAPI["Figma REST API"]
    end
    
    User -->|"configures"| Config
    Cursor <-->|"MCP Protocol (Stdio)"| Stdio
    Cursor <-->|"MCP Protocol (HTTP)"| StreamHTTP
    
    CLI --> ServerCore
    ServerCore --> MCPServer
    ServerCore --> Config
    ServerCore --> Stdio
    ServerCore --> StreamHTTP
    
    MCPServer --> GetDataTool
    MCPServer --> DownloadImagesTool
    
    GetDataTool --> FigmaService
    GetDataTool --> Pipeline
    DownloadImagesTool --> FigmaService
    
    FigmaService --> FigmaAPI
```

Sources: [src/server.ts:27-100](), [src/mcp/index.ts:31-64](), [src/mcp/index.ts:75-121](), [src/config.ts:1-50]()

## Major Subsystems

The architecture is organized into five major subsystems, each with distinct responsibilities:

### Core Server System (Section 3.1)

The `McpServer` from `@modelcontextprotocol/sdk` serves as the central coordinator. The `startServer` function in [src/server.ts:27-100]() calls `createServer` from [src/mcp/index.ts:31-64]() to instantiate the MCP server. The `createServer` function:

1. Initializes `FigmaService` with authentication credentials [src/mcp/index.ts:36]().
2. Creates a new `McpServer` instance [src/mcp/index.ts:35]().
3. Registers MCP tools via `registerTools()` [src/mcp/index.ts:75-121]():
   - `get_figma_data` - Retrieves and processes design data.
   - `download_figma_images` - Downloads rendered nodes or image fills.

For details, see [Core Server System](#3.1).

Sources: [src/server.ts:86](), [src/mcp/index.ts:31-64](), [src/mcp/index.ts:75-121]()

### Transport Layer (Section 3.2)

The system supports two primary transport mechanisms:

| Transport | Class | Protocol | Implementation | Use Case |
|-----------|-------|----------|----------------|----------|
| Stdio | `StdioServerTransport` | stdin/stdout | [src/server.ts:87]() | Direct AI tool integration (e.g., Cursor) |
| Streamable HTTP | `StreamableHTTPServerTransport` | HTTP POST | [src/server.ts:153]() | Stateless server-per-request model |

In HTTP mode, the server uses a "server-per-request" model where a new `McpServer` instance is created for every incoming request to handle request-specific authentication [src/server.ts:154-162]().

For details, see [Transport Layer](#3.2).

Sources: [src/server.ts:74-89](), [src/server.ts:129-166]()

### Figma Integration (Section 3.3)

The `FigmaService` class in [src/services/figma.ts]() encapsulates all logic for interacting with the Figma REST API. It manages:
- **Authentication**: Supports both Personal Access Tokens and OAuth Bearer tokens.
- **Request Lifecycle**: Handles fetching raw files, specific nodes, and image assets.
- **Proxy Support**: Configures global dispatchers for environments requiring proxy agents [src/server.ts:45-51]().

For details, see [Figma Integration](#3.3).

Sources: [src/services/figma.ts:1-50](), [src/server.ts:45-51](), [src/mcp/index.ts:36]()

### Data Processing Pipeline (Section 3.4)

Raw data from Figma is often too verbose for LLM context windows. The system implements a pipeline to:
1. **Fetch**: Retrieve raw JSON from Figma API.
2. **Walk**: Traverse the node tree.
3. **Simplify**: Remove metadata irrelevant to UI implementation.
4. **Deduplicate**: Identify and hoist repeating styles.
5. **Format**: Output in optimized formats like YAML or Tree structure.

For details, see [Data Processing Pipeline](#3.4).

Sources: [src/mcp/tools/index.ts:89-97](), [src/mcp/index.ts:26-29]()

### Configuration System (Section 3.5)

The configuration system resolves settings through a priority chain:
1. **CLI Arguments**: Highest priority, passed via command line.
2. **Environment Variables**: Medium priority (e.g., `FIGMA_API_KEY`).
3. **Defaults**: Lowest priority fallback values.

The `startServer` function uses these resolved configurations to determine transport mode, telemetry status, and proxy settings [src/server.ts:27-72]().

For details, see [Configuration System](#3.5).

Sources: [src/config.ts:1-50](), [src/server.ts:27-56]()

## End-to-End Data Flow

The following sequence diagram illustrates how a request for design data is handled by the system components.

### Request-to-Response Sequence

```mermaid
sequenceDiagram
    participant Client as "AI Client (Cursor)"
    participant Transport as "Transport Layer<br/>(Stdio/HTTP)"
    participant Server as "McpServer<br/>src/mcp/index.ts"
    participant Tool as "get_figma_data<br/>src/mcp/tools/index.ts"
    participant FigmaSvc as "FigmaService<br/>src/services/figma.ts"
    participant API as "Figma REST API"

    Client->>Transport: callTool("get_figma_data")
    Transport->>Server: Forward JSON-RPC
    Server->>Tool: Execute handler()
    Tool->>FigmaSvc: getRawNode(fileKey, nodeId)
    FigmaSvc->>API: HTTP GET /v1/files/:key/nodes
    API-->>FigmaSvc: Raw Figma JSON
    FigmaSvc-->>Tool: Raw Node Data
    Tool->>Tool: Process Pipeline (Simplify/Extract)
    Tool-->>Server: Formatted Result (YAML/Tree)
    Server-->>Transport: JSON-RPC Response
    Transport-->>Client: Tool Output
```

Sources: [src/server.ts:162-163](), [src/mcp/index.ts:80-98](), [src/mcp/tools/index.ts:89-97]()

### Component Relationship Map

This diagram maps natural language concepts to specific code entities within the system.

```mermaid
graph LR
    subgraph "Natural Language"
        Auth["Authentication"]
        Net["Networking"]
        Tools["MCP Tools"]
        Life["Lifecycle"]
    end

    subgraph "Code Entity Space"
        FAuth["FigmaAuthOptions<br/>src/services/figma.ts"]
        Proxy["setGlobalDispatcher<br/>src/server.ts"]
        T_Data["getFigmaDataTool<br/>src/mcp/tools/index.ts"]
        T_Img["downloadFigmaImagesTool<br/>src/mcp/tools/index.ts"]
        Start["startServer<br/>src/server.ts"]
        Shutdown["registerShutdownHandlers<br/>src/server.ts"]
    end

    Auth --- FAuth
    Net --- Proxy
    Tools --- T_Data
    Tools --- T_Img
    Life --- Start
    Life --- Shutdown
```

Sources: [src/server.ts:27](), [src/server.ts:46](), [src/server.ts:110](), [src/mcp/tools/index.ts:9-10]()

---

