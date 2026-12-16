<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · page 2 MCP Protocol Fundamentals · fetched 2026-11-19 -->

# MCP Protocol Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-Introduction/README.md](00-Introduction/README.md)
- [01-CoreConcepts/README.md](01-CoreConcepts/README.md)
- [03-GettingStarted/README.md](03-GettingStarted/README.md)
- [README.md](README.md)
- [study_guide.md](study_guide.md)

</details>



## Purpose and Scope

This document describes the fundamental architecture of the Model Context Protocol (MCP), including its two-layer design, client-server model, and bidirectional primitive system. It covers the protocol specification, communication patterns, and core architectural components that form the foundation of all MCP implementations.

For detailed information about specific components, see: [Architecture Components](#2.1) for hosts, clients, and servers; [Protocol Layers](#2.2) for data and transport layer details; [Server Primitives](#2.3) for resources, prompts, and tools; and [Client Primitives](#2.4) for sampling, elicitation, and logging. For practical implementation guidance, see [Getting Started Guide](#3).

## Protocol Specification

MCP is an open protocol that uses date-based versioning in `YYYY-MM-DD` format. The current protocol version is **2025-11-25**. The protocol specification defines a language-agnostic standard for communication between AI applications and capability providers.

The protocol builds on JSON-RPC 2.0 as its foundation, providing structured message formats for requests, responses, and notifications. All MCP implementations must implement the core lifecycle methods (`initialize`, `notifications/initialized`) and support capability negotiation during session establishment.

**Protocol Version Format**

| Component | Format | Example |
|-----------|--------|---------|
| Version String | `YYYY-MM-DD` | `2025-11-25` |
| Negotiation | Client and server exchange versions during `initialize` | Server responds with supported version |
| Compatibility | Implementations must handle version mismatches gracefully | Return error if version unsupported |

Sources: [01-CoreConcepts/README.md:69](), [README.md:33-40]()

## Client-Server Architecture

MCP follows a client-server architecture where a single **MCP Host** application manages multiple **MCP Client** instances, each maintaining a dedicated 1:1 connection to an **MCP Server**. This design enables hosts to aggregate capabilities from multiple servers while maintaining clear communication boundaries.

```mermaid
graph TB
    subgraph Host["MCP Host (VS Code, Claude Desktop, IDEs)"]
        H["Host Application"]
        C1["MCP Client Instance 1"]
        C2["MCP Client Instance 2"]
        C3["MCP Client Instance 3"]
        
        H -->|"manages"| C1
        H -->|"manages"| C2
        H -->|"manages"| C3
    end
    
    S1["MCP Server A<br/>(File System)"]
    S2["MCP Server B<br/>(Database)"]
    S3["MCP Server C<br/>(Web APIs)"]
    
    C1 <-->|"JSON-RPC 2.0<br/>stdio/HTTP"| S1
    C2 <-->|"JSON-RPC 2.0<br/>stdio/HTTP"| S2
    C3 <-->|"JSON-RPC 2.0<br/>stdio/HTTP"| S3
    
    S1 --> D1["Local Files"]
    S2 --> D2["PostgreSQL"]
    S3 --> D3["External APIs"]
```

**Architecture Components**

The three core components form the foundation of all MCP interactions:

| Component | Role | Examples | Responsibilities |
|-----------|------|----------|------------------|
| **MCP Host** | AI application container | `Claude Desktop`, `VS Code`, Custom agents | Orchestrates AI model, manages client lifecycle, enforces security, handles user consent |
| **MCP Client** | Protocol connector (1:1 with server) | Created by host per server | Sends JSON-RPC requests, negotiates capabilities, processes responses, handles notifications |
| **MCP Server** | Capability provider | `McpServer` (C#), `FastMCP` (Python), `McpServer` (TypeScript) | Registers primitives, processes requests, provides context, maintains state, sends notifications |

Sources: [01-CoreConcepts/README.md:39-113](), [00-Introduction/README.md:62-141]()

## Two-Layer Protocol Design

MCP separates concerns into two distinct architectural layers: the **Data Layer** for protocol semantics and the **Transport Layer** for message delivery. This separation enables the same protocol logic to operate over different communication channels.

```mermaid
graph TB
    subgraph DataLayer["Data Layer - JSON-RPC 2.0"]
        Protocol["MCP Protocol Logic"]
        Lifecycle["Lifecycle Management<br/>(initialize, notifications/initialized)"]
        Methods["Method Handlers<br/>(tools/list, tools/call, resources/read)"]
        Notifications["Notification System<br/>(tools/list_changed, resources/list_changed)"]
        
        Protocol --> Lifecycle
        Protocol --> Methods
        Protocol --> Notifications
    end
    
    subgraph TransportLayer["Transport Layer"]
        STDIO["stdio Transport<br/>(StdioServerTransport)"]
        HTTP["HTTP + SSE Transport<br/>(HTTP POST + Server-Sent Events)"]
        
        STDIO -->|"Standard I/O streams"| LocalProcess["Local Process<br/>Communication"]
        HTTP -->|"HTTP/HTTPS"| Remote["Remote Server<br/>Communication"]
    end
    
    DataLayer -->|"serializes to"| TransportLayer
    TransportLayer -->|"delivers"| Messages["JSON-RPC Messages"]
```

### Data Layer: Protocol Semantics

The Data Layer implements the MCP protocol using JSON-RPC 2.0 message structures. Every interaction follows the JSON-RPC 2.0 specification with three message types:

**JSON-RPC 2.0 Message Types**

| Message Type | Structure | Purpose | Example Method |
|--------------|-----------|---------|----------------|
| **Request** | `{id, method, params}` | Client requests action from server | `tools/call`, `resources/read`, `prompts/get` |
| **Response** | `{id, result}` or `{id, error}` | Server returns result or error | Tool execution result, resource content |
| **Notification** | `{method, params}` (no `id`) | Asynchronous update, no response expected | `notifications/tools/list_changed`, logging messages |

**Core Protocol Methods**

The protocol defines standard methods for lifecycle, discovery, and execution:

```text
Lifecycle:
  initialize                          # Negotiate protocol version and capabilities
  notifications/initialized           # Signal initialization complete

Discovery:
  tools/list                          # List available tools
  resources/list                      # List available resources  
  prompts/list                        # List available prompts

Execution:
  tools/call                          # Execute a tool with parameters
  resources/read                      # Retrieve resource content
  prompts/get                         # Fetch prompt template with arguments

Client Primitives (server-initiated):
  sampling/complete                   # Request LLM completion from client
  elicitation/request                 # Request user input through client
  logging/message                     # Send log message to client

Notifications:
  notifications/tools/list_changed    # Tools have changed
  notifications/resources/list_changed # Resources have changed
  notifications/prompts/list_changed   # Prompts have changed
```

Sources: [01-CoreConcepts/README.md:246-289](), [01-CoreConcepts/README.md:606-644]()

### Transport Layer: Message Delivery

The Transport Layer abstracts communication mechanisms, supporting both local and remote deployment scenarios:

**stdio Transport**

The `stdio` transport uses standard input/output streams for direct process communication. This is the recommended mechanism for local MCP servers:

- **Implementation Classes**: `StdioServerTransport` (TypeScript), `StdioServerTransport` (C#), `stdio` transport (Python)
- **Use Case**: Local processes on the same machine
- **Connection**: Direct process stdin/stdout pipes
- **Security**: Process-level isolation, no network exposure
- **Configuration**: Defined in `mcp.json` configuration files for host applications

**HTTP + Server-Sent Events (SSE) Transport**

HTTP-based transport enables remote MCP servers with bidirectional communication:

- **Client-to-Server**: HTTP POST requests with JSON-RPC messages
- **Server-to-Client**: Server-Sent Events (SSE) for real-time notifications and streaming
- **Authentication**: Bearer tokens, API keys, OAuth (recommended)
- **Use Case**: Remote servers, cloud deployments, Azure Container Apps
- **Security**: HTTPS encryption, token-based authentication, standard HTTP security practices

**Transport Abstraction**

Both transport mechanisms deliver the same JSON-RPC 2.0 messages from the Data Layer, enabling applications to switch transports without modifying protocol logic. The transport interface abstracts message framing, connection management, and authentication from the protocol semantics.

Sources: [01-CoreConcepts/README.md:269-289](), [03-GettingStarted/README.md:17-19]()

## Bidirectional Primitives System

MCP implements a bidirectional primitive system where both servers and clients expose capabilities to each other. This design enables sophisticated interactions where servers can request AI model assistance and user input during execution.

```mermaid
graph LR
    subgraph ClientSide["Client Side (Host Application)"]
        Client["MCP Client"]
        Sampling["sampling/complete<br/>(Request LLM completion)"]
        Elicitation["elicitation/request<br/>(Request user input)"]
        Logging["logging/message<br/>(Receive log messages)"]
        
        Client --> Sampling
        Client --> Elicitation
        Client --> Logging
    end
    
    subgraph ServerSide["Server Side (Capability Provider)"]
        Server["MCP Server<br/>(McpServer/FastMCP)"]
        Resources["resources/list<br/>resources/read<br/>(Data sources)"]
        Prompts["prompts/list<br/>prompts/get<br/>(Templates)"]
        Tools["tools/list<br/>tools/call<br/>(Executable functions)"]
        
        Server --> Resources
        Server --> Prompts
        Server --> Tools
    end
    
    Client <-->|"JSON-RPC 2.0 Protocol"| Server
    Tools -.->|"can invoke"| Sampling
    Tools -.->|"can invoke"| Elicitation
    Server -.->|"can invoke"| Logging
```

### Server-Exposed Primitives

Servers expose three types of primitives that clients can discover and invoke:

**Server Primitive Methods**

| Primitive | Discovery Method | Invocation Method | Purpose |
|-----------|-----------------|-------------------|---------|
| **Resources** | `resources/list` | `resources/read` | Provide contextual data (URIs: `file://`, `database://`, `api://`) |
| **Prompts** | `prompts/list` | `prompts/get` | Offer reusable templates with variable substitution |
| **Tools** | `tools/list` | `tools/call` | Execute functions with validated parameters (JSON Schema) |

**Tool Registration Code Patterns**

Servers register tools using SDK-specific patterns:

- **C#**: `server.AddTool<TInput, TOutput>("toolName", description, execute)` [01-CoreConcepts/README.md:318-334]()
- **Java**: `@Tool` annotation or `McpToolDefinition.builder()` [01-CoreConcepts/README.md:372-404]()
- **Python**: `@mcp.tool()` decorator with FastMCP [01-CoreConcepts/README.md:457-495]()
- **TypeScript**: `server.tool("toolName", schema, handler)` [01-CoreConcepts/README.md:502-557]()

### Client-Exposed Primitives

Clients expose primitives that servers can invoke to request additional capabilities:

**Client Primitive Methods**

| Primitive | Method | Purpose | Use Case |
|-----------|--------|---------|----------|
| **Sampling** | `sampling/complete` | Server requests LLM completion from client | Server needs AI assistance for processing |
| **Elicitation** | `elicitation/request` | Server requests user input through client UI | Tool needs additional parameters or confirmation |
| **Logging** | `logging/message` | Server sends structured logs to client | Debugging, monitoring, audit trails |

This bidirectional design enables advanced patterns such as:
- Servers that use the host's LLM for content generation without embedding model dependencies
- Interactive workflows where servers collect missing parameters through user dialogs
- Comprehensive operational visibility through structured logging

Sources: [01-CoreConcepts/README.md:114-217](), [01-CoreConcepts/README.md:304-584]()

## Protocol Message Flow

MCP interactions follow a structured message flow from initialization through capability discovery to execution. Understanding this flow clarifies how user requests are processed and how external capabilities are integrated.

```mermaid
sequenceDiagram
    participant User
    participant Host as "MCP Host<br/>(VS Code)"
    participant Client as "MCP Client"
    participant Server as "MCP Server"
    participant DataSource as "Data Source<br/>(DB/API)"
    
    Note over Host,Server: Initialization Phase
    Host->>Client: Create client instance
    Client->>Server: initialize request<br/>{method: "initialize", params: {protocolVersion, capabilities}}
    Server-->>Client: initialize response<br/>{result: {protocolVersion, capabilities, serverInfo}}
    Client->>Server: notifications/initialized<br/>{method: "notifications/initialized"}
    
    Note over Host,Server: Discovery Phase
    Client->>Server: tools/list<br/>{method: "tools/list"}
    Server-->>Client: {result: {tools: [{name, description, inputSchema}]}}
    Client->>Server: resources/list<br/>{method: "resources/list"}
    Server-->>Client: {result: {resources: [{uri, name, description}]}}
    
    Note over Host,Server: Execution Phase
    User->>Host: Natural language request
    Host->>Client: Determine required tool
    Client->>Server: tools/call<br/>{method: "tools/call", params: {name, arguments}}
    Server->>DataSource: Execute operation
    DataSource-->>Server: Return data
    Server-->>Client: {result: {content: [{type, text}]}}
    Client->>Host: Process result with LLM
    Host->>User: Present response
    
    Note over Host,Server: Notification (Asynchronous)
    Server--)Client: notifications/tools/list_changed<br/>{method: "notifications/tools/list_changed"}
    Client->>Server: tools/list<br/>{method: "tools/list"}
    Server-->>Client: {result: {tools: [updated list]}}
```

**Message Flow Phases**

1. **Initialization**: Client and server negotiate protocol version and exchange capability information through `initialize` and `notifications/initialized` methods
2. **Discovery**: Client queries available primitives using `tools/list`, `resources/list`, `prompts/list` methods
3. **Execution**: Client invokes specific capabilities using `tools/call`, `resources/read`, `prompts/get` with validated parameters
4. **Notification**: Server sends asynchronous updates about capability changes without expecting responses

Sources: [01-CoreConcepts/README.md:219-244](), [00-Introduction/README.md:79-141]()

## Protocol Security Model

MCP implements security through explicit user consent, data privacy controls, and secure transport mechanisms. All implementations must adhere to these core security principles:

**Security Principles**

| Principle | Requirements | Implementation |
|-----------|-------------|----------------|
| **User Consent** | Explicit approval for all data access and operations | User reviews and approves tool invocations, data sharing |
| **Data Privacy** | User data exposed only with consent, protected by access controls | Row-level security, authentication, authorization checks |
| **Tool Safety** | Clear understanding of tool functionality before execution | Tool descriptions, parameter schemas, confirmation dialogs |
| **Transport Security** | Encrypted communication, proper authentication | HTTPS for remote, OAuth/bearer tokens, API keys |

**Security Mechanisms**

- **Tool Permission Control**: Clients specify allowed tools, enforced during `tools/call` execution
- **Authentication**: Servers require authentication (API keys, OAuth tokens) before granting access
- **Validation**: JSON Schema validation of all tool parameters before execution
- **Rate Limiting**: Per-user, per-session, or global rate limits to prevent abuse
- **Audit Logging**: Comprehensive logs of operations for security monitoring and compliance

For detailed security implementations including Azure Content Safety, Microsoft Prompt Shields, OAuth2, and Entra ID integration, see [Security Architecture](#5).

Sources: [01-CoreConcepts/README.md:6-24](), [01-CoreConcepts/README.md:587-603](), [01-CoreConcepts/README.md:290-300]()

## Key Takeaways

The Model Context Protocol provides a standardized foundation for AI application integration through:

- **JSON-RPC 2.0 Foundation**: All protocol interactions use JSON-RPC 2.0 message format with requests, responses, and notifications
- **Two-Layer Architecture**: Data Layer (protocol semantics) and Transport Layer (message delivery) enable flexible deployment
- **Client-Server Model**: One host manages multiple clients, each maintaining a 1:1 connection to a server
- **Date-Based Versioning**: Protocol version `2025-11-25` uses `YYYY-MM-DD` format for clear compatibility tracking
- **Bidirectional Primitives**: Servers expose resources/prompts/tools; clients expose sampling/elicitation/logging
- **Transport Flexibility**: `stdio` for local processes, HTTP+SSE for remote servers, both using identical protocol messages
- **Security-First Design**: Explicit user consent, data privacy protection, and secure authentication are core requirements
- **Standard Methods**: Defined lifecycle (`initialize`), discovery (`tools/list`), and execution (`tools/call`) methods
- **Real-Time Capabilities**: Notification system enables asynchronous updates without polling
- **SDK Implementations**: Official SDKs abstract protocol details with language-idiomatic APIs (`McpServer`, `FastMCP`, `StdioServerTransport`)

Sources: [01-CoreConcepts/README.md:646-655](), [README.md:285-302]()

---

