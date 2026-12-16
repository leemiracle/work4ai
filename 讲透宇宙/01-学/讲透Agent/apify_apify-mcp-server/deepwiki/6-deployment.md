<!-- source: DeepWiki mcp.deepwiki.com · repo apify/apify-mcp-server · page 6 Deployment · fetched 2026-11-13 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp/utils.ts](src/mcp/utils.ts)

</details>



This document covers the various deployment options for the Apify MCP Server, including local stdio servers, Actor standby mode, and hosted services. It explains the technical implementation details, configuration requirements, and transport mechanisms for each deployment method.

For information about development setup and local testing, see [Development Setup](#6.1). For configuration options and environment variables, see [Configuration Options](#2.2).

## Deployment Architecture Overview

The Apify MCP Server supports three primary deployment modes, each designed for different use cases and client integration patterns:

**Deployment Modes Architecture**
```mermaid
graph TB
    subgraph "Client Integration"
        Claude["Claude Desktop"]
        VSCode["VS Code + Genie"]
        WebClients["Web MCP Clients"]
        API["Direct API Clients"]
    end
    
    subgraph "Deployment Modes"
        StdioMode["Local Stdio Server"]
        StandbyMode["Actor Standby Mode"]
        HostedMode["Hosted Service"]
    end
    
    subgraph "Transport Protocols"
        StdioTransport["stdio"]
        HTTPTransport["http-streamable"]
        SSETransport["sse"]
    end
    
    subgraph "Infrastructure"
        LocalNode["Local Node.js"]
        ApifyPlatform["Apify Platform"]
        HostedInfra["mcp.apify.com"]
    end
    
    Claude --> StdioTransport
    VSCode --> StdioTransport
    WebClients --> HTTPTransport
    WebClients --> SSETransport
    API --> HTTPTransport
    
    StdioTransport --> StdioMode
    HTTPTransport --> StandbyMode
    HTTPTransport --> HostedMode
    SSETransport --> StandbyMode
    SSETransport --> HostedMode
    
    StdioMode --> LocalNode
    StandbyMode --> ApifyPlatform
    HostedMode --> HostedInfra
```

Sources: [src/main.ts:17-40](), [src/actor/server.ts:19-238](), [.actor/ACTOR.md:117-159]()

## Deployment Mode Selection Logic

The server automatically detects and configures its deployment mode based on environment conditions:

**Mode Detection Flow**
```mermaid
flowchart TD
    Start["Server Startup"]
    CheckStandby{"Actor.getEnv().metaOrigin === 'STANDBY'"}
    CheckHome{"Actor.isAtHome()"}
    StdioMode["Local Stdio Mode"]
    StandbyHTTP["Standby HTTP Server"]
    NormalMode["Normal Actor Mode"]
    
    Start --> CheckStandby
    CheckStandby -->|true| CheckHome
    CheckStandby -->|false| StdioMode
    CheckHome -->|true| StandbyHTTP
    CheckHome -->|false| NormalMode
    
    StandbyHTTP --> ExpressApp["createExpressApp()"]
    ExpressApp --> Routes["Route Handlers"]
    Routes --> Transport["SSE + HTTP Transports"]
```

Sources: [src/main.ts:17](), [src/main.ts:21-22](), [src/main.ts:32-40]()

## Transport Implementation Details

Each deployment mode utilizes specific transport mechanisms implemented in the codebase:

| Deployment Mode | Transport Types | Implementation | Client Support |
|----------------|----------------|----------------|----------------|
| Local Stdio | `stdio` | Standard I/O streams | Claude Desktop, VS Code |
| Actor Standby | `http-streamable`, `sse` | Express server with session management | Web clients, API clients |
| Hosted Service | `http-streamable`, `sse` | Managed infrastructure | Web clients, API clients |

**Server Transport Architecture**
```mermaid
graph TB
    subgraph "Express Server Routes"
        RootRoute["/"]
        SSERoute["/sse"]
        MCPRoute["/mcp"]
        MessageRoute["/message"]
    end
    
    subgraph "Transport Handlers"
        SSETransport["SSEServerTransport"]
        HTTPTransport["StreamableHTTPServerTransport"]
        SessionMgmt["Session Management"]
    end
    
    subgraph "MCP Server Instances"
        MCPServerSSE["ActorsMcpServer (SSE)"]
        MCPServerHTTP["ActorsMcpServer (HTTP)"]
        ToolLoading["loadToolsFromUrl()"]
    end
    
    SSERoute --> SSETransport
    MCPRoute --> HTTPTransport
    MessageRoute --> SessionMgmt
    
    SSETransport --> MCPServerSSE
    HTTPTransport --> MCPServerHTTP
    
    MCPServerSSE --> ToolLoading
    MCPServerHTTP --> ToolLoading
    
    SessionMgmt --> SSETransport
    SessionMgmt --> HTTPTransport
```

Sources: [src/actor/server.ts:66-96](), [src/actor/server.ts:141-195](), [src/actor/server.ts:23-25]()

## Configuration and Environment Setup

The deployment configuration varies by mode and is controlled through environment variables and runtime parameters:

**Configuration Sources by Deployment Mode**
```mermaid
graph LR
    subgraph "Local Stdio"
        CLIArgs["CLI Arguments"]
        EnvVars["Environment Variables"]
        NPXArgs["NPX Arguments"]
    end
    
    subgraph "Actor Standby"
        ActorInput["Actor Input"]
        URLParams["URL Query Parameters"]
        ApifyEnv["Apify Environment"]
    end
    
    subgraph "Hosted Service"
        URLQuery["URL Query String"]
        Headers["HTTP Headers"]
        DefaultConfig["Default Configuration"]
    end
    
    subgraph "Server Configuration"
        ProcessedInput["processInput()"]
        ToolLoading["Tool Loading"]
        ApifyClient["ApifyClient Instance"]
    end
    
    CLIArgs --> ProcessedInput
    EnvVars --> ProcessedInput
    ActorInput --> ProcessedInput
    URLParams --> ToolLoading
    URLQuery --> ToolLoading
    
    ProcessedInput --> ApifyClient
    ToolLoading --> ApifyClient
```

Sources: [src/main.ts:29](), [src/actor/server.ts:80](), [src/actor/server.ts:163]()

## Host and Port Configuration

The server dynamically configures network settings based on the deployment environment:

```typescript
// From src/main.ts:21-22
const HOST = Actor.isAtHome() ? process.env.ACTOR_STANDBY_URL as string : 'http://localhost';
const PORT = Actor.isAtHome() ? Number(process.env.ACTOR_STANDBY_PORT) : 3001;
```

| Environment | Host Configuration | Port Configuration |
|-------------|-------------------|-------------------|
| Apify Platform | `process.env.ACTOR_STANDBY_URL` | `process.env.ACTOR_STANDBY_PORT` |
| Local Development | `"http://localhost"` | `3001` |

Sources: [src/main.ts:21-22]()

## Session and Connection Management

For HTTP-based deployments, the server implements sophisticated session management to handle multiple concurrent client connections:

**Session Management Implementation**
```mermaid
graph TB
    subgraph "Session Storage"
        MCPServers["mcpServers: Record<sessionId, ActorsMcpServer>"]
        TransportsSSE["transportsSSE: Record<sessionId, SSEServerTransport>"]
        TransportsHTTP["transports: Record<sessionId, StreamableHTTPServerTransport>"]
    end
    
    subgraph "Connection Lifecycle"
        NewConnection["New Connection"]
        SessionCreate["Generate Session ID"]
        ServerCreate["Create ActorsMcpServer"]
        TransportCreate["Create Transport"]
        ToolLoad["loadToolsFromUrl()"]
        Connect["server.connect(transport)"]
        Cleanup["Connection Cleanup"]
    end
    
    NewConnection --> SessionCreate
    SessionCreate --> ServerCreate
    ServerCreate --> TransportCreate
    TransportCreate --> ToolLoad
    ToolLoad --> Connect
    
    Connect --> MCPServers
    Connect --> TransportsSSE
    Connect --> TransportsHTTP
    
    Cleanup --> MCPServers
    Cleanup --> TransportsSSE
    Cleanup --> TransportsHTTP
```

Sources: [src/actor/server.ts:23-25](), [src/actor/server.ts:82-84](), [src/actor/server.ts:86-92]()

## Error Handling and Response Management

The server implements comprehensive error handling across all deployment modes:

```typescript
// From src/actor/server.ts:27-39
function respondWithError(res: Response, error: unknown, logMessage: string, statusCode = 500) {
    log.error('Error in request', { logMessage, error });
    if (!res.headersSent) {
        res.status(statusCode).json({
            jsonrpc: '2.0',
            error: {
                code: statusCode === 500 ? -32603 : -32000,
                message: statusCode === 500 ? 'Internal server error' : 'Bad Request',
            },
            id: null,
        });
    }
}
```

The error responses follow JSON-RPC 2.0 specification with appropriate error codes and messages.

Sources: [src/actor/server.ts:27-39]()

## Deployment Validation and Health Checks

The server provides health check endpoints for deployment validation:

```typescript
// From src/actor/server.ts:42-46
if (req.headers && req.get(HEADER_READINESS_PROBE) !== undefined) {
    log.debug('Received readiness probe');
    res.status(200).json({ message: 'Server is ready' }).end();
    return;
}
```

Sources: [src/actor/server.ts:16](), [src/actor/server.ts:42-46]()

---

