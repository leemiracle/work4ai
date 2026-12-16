<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · extra page HTTP Streaming Transport · fetched 2026-11-13 -->

# HTTP Streaming Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-GettingStarted/06-http-streaming/README.md](03-GettingStarted/06-http-streaming/README.md)
- [03-GettingStarted/06-http-streaming/solution/README.md](03-GettingStarted/06-http-streaming/solution/README.md)
- [03-GettingStarted/06-http-streaming/solution/rust/calculator-httpclient/README.md](03-GettingStarted/06-http-streaming/solution/rust/calculator-httpclient/README.md)
- [03-GettingStarted/06-http-streaming/solution/rust/calculator-httpserver/README.md](03-GettingStarted/06-http-streaming/solution/rust/calculator-httpserver/README.md)
- [03-GettingStarted/06-http-streaming/solution/rust/calculator-httpserver/src/main.rs](03-GettingStarted/06-http-streaming/solution/rust/calculator-httpserver/src/main.rs)
- [04-PracticalImplementation/README.md](04-PracticalImplementation/README.md)
- [06-CommunityContributions/README.md](06-CommunityContributions/README.md)
- [07-LessonsfromEarlyAdoption/README.md](07-LessonsfromEarlyAdoption/README.md)
- [07-LessonsfromEarlyAdoption/microsoft-mcp-servers.md](07-LessonsfromEarlyAdoption/microsoft-mcp-servers.md)
- [08-BestPractices/README.md](08-BestPractices/README.md)

</details>



This document describes the HTTP Streaming transport mechanism in the Model Context Protocol (MCP), which enables remote MCP server communication with real-time notification support. HTTP Streaming (also called "Streamable HTTP") is one of three transport options in MCP, designed for cloud deployments and multi-client scenarios where servers need to push progress updates and notifications to clients.

For information about local stdio transport, see [stdio Transport](#3.5.1). For a general comparison of all transport mechanisms, see [Transport Mechanisms](#3.5).

## Purpose and Scope

HTTP Streaming transport provides:
- Remote server connectivity over HTTP/HTTPS protocols
- Bi-directional communication using Server-Sent Events (SSE) style streaming
- Real-time notification delivery from server to client during long-running operations
- Enhanced scalability compared to stdio transport
- Production-ready deployment capabilities with standard web infrastructure

## Transport Mechanism Comparison

MCP supports three transport types, each suited for different deployment scenarios:

| Transport | Real-time Updates | Streaming | Scalability | Use Case |
|-----------|------------------|-----------|-------------|----------|
| stdio | No | No | Low | Local CLI tools |
| SSE | Yes | Yes | Medium | Web, real-time updates |
| Streamable HTTP | Yes | Yes | High | Cloud, multi-client |

**Sources:** [03-GettingStarted/06-http-streaming/README.md:17-26]()

### Transport Selection Diagram

```mermaid
graph TB
    Start["Select MCP Transport"]
    
    Local{"Server runs<br/>locally?"}
    Cloud{"Multiple<br/>clients?"}
    Notifications{"Need<br/>notifications?"}
    
    Stdio["stdio Transport<br/>StdioServerTransport"]
    SSE["SSE Transport<br/>Server-Sent Events"]
    StreamableHTTP["Streamable HTTP<br/>StreamableHttpService"]
    
    Start --> Local
    Local -->|Yes| Stdio
    Local -->|No| Cloud
    Cloud -->|No| Notifications
    Cloud -->|Yes| StreamableHTTP
    Notifications -->|Yes| StreamableHTTP
    Notifications -->|No| SSE
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:9-29]()

## HTTP Streaming Architecture

HTTP Streaming transport uses a stateful client-server model where the server can send notifications to clients during tool execution. The transport layer is built on standard HTTP with SSE-style streaming for server-to-client messages.

### Component Architecture

```mermaid
graph TB
    subgraph "Client Side"
        ClientSession["ClientSession"]
        MessageHandler["message_handler()"]
        LoggingCallback["logging_callback()"]
        HTTPClient["HTTP/SSE Client"]
    end
    
    subgraph "Network"
        HTTPConnection["HTTP Connection<br/>text/event-stream"]
    end
    
    subgraph "Server Side"
        HTTPEndpoint["/mcp endpoint"]
        StreamableHttpService["StreamableHttpService"]
        ToolRouter["ToolRouter"]
        ToolContext["ToolContext / ctx"]
        Tools["@mcp.tool / [Tool]"]
    end
    
    ClientSession -->|initialize| HTTPClient
    ClientSession -->|register| MessageHandler
    ClientSession -->|register| LoggingCallback
    HTTPClient <-->|"JSON-RPC 2.0"| HTTPConnection
    HTTPConnection <-->|"SSE stream"| HTTPEndpoint
    HTTPEndpoint --> StreamableHttpService
    StreamableHttpService --> ToolRouter
    ToolRouter --> Tools
    Tools -->|ctx.info()| ToolContext
    ToolContext -->|notification| StreamableHttpService
    StreamableHttpService -->|ServerNotification| HTTPEndpoint
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:282-389](), [03-GettingStarted/06-http-streaming/solution/rust/calculator-httpserver/src/main.rs:55-70]()

## Server-Side Implementation

### Configuration by Language

The server must explicitly enable HTTP streaming transport during initialization:

#### Python
The Python SDK uses `mcp.run()` with `transport="streamable-http"` parameter:

```python
mcp.run(transport="streamable-http")
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:302]()

#### .NET
The .NET SDK uses `UseStreamableHttp()` extension method on the builder:

```csharp
var builder = McpBuilder.Create();
await builder
    .UseStreamableHttp() // Enable streamable HTTP transport
    .Build()
    .RunAsync();
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:326-331]()

#### Java
Java implementations use Spring WebFlux with `ServerSentEvent` and `Flux` for streaming:

```java
@GetMapping(value = "/calculate", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
public Flux<ServerSentEvent<String>> calculate(
    @RequestParam double a,
    @RequestParam double b,
    @RequestParam String op)
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:112]()

#### Rust
The Rust SDK uses `StreamableHttpService` with `axum` router and `LocalSessionManager`:

```rust
let service = StreamableHttpService::new(
    || Ok(Calculator::new()),
    LocalSessionManager::default().into(),
    Default::default(),
);
let router = axum::Router::new().nest_service("/mcp", service);
```

**Sources:** [03-GettingStarted/06-http-streaming/solution/rust/calculator-httpserver/src/main.rs:55-61]()

### Notification System

HTTP Streaming transport enables servers to send notifications to clients during tool execution. Notifications are separate from the final tool response and provide real-time feedback.

#### Enabling Logging Capability

The server must declare logging capability in its initialization:

```json
{
  "capabilities": {
    "logging": {}
  }
}
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:252-260]()

#### Notification Levels

| Level | Description | Example Use Case |
|-------|-------------|------------------|
| debug | Detailed debugging information | Function entry/exit points |
| info | General informational messages | Operation progress updates |
| notice | Normal but significant events | Configuration changes |
| warning | Warning conditions | Deprecated feature usage |
| error | Error conditions | Operation failures |
| critical | Critical conditions | System component failures |
| alert | Action must be taken immediately | Data corruption detected |
| emergency | System is unusable | Complete system failure |

**Sources:** [03-GettingStarted/06-http-streaming/README.md:266-277]()

### Sending Notifications from Tools

Tools receive a context object (`ctx` in Python, `ToolContext` in .NET) that provides methods for sending notifications:

#### Python Implementation

```python
@mcp.tool(description="A tool that sends progress notifications")
async def process_files(message: str, ctx: Context) -> TextContent:
    await ctx.info("Processing file 1/3...")
    await ctx.info("Processing file 2/3...")
    await ctx.info("Processing file 3/3...")
    return TextContent(type="text", text=f"Done: {message}")
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:288-294]()

#### .NET Implementation

```csharp
[Tool("A tool that sends progress notifications")]
public async Task<TextContent> ProcessFiles(string message, ToolContext ctx)
{
    await ctx.Info("Processing file 1/3...");
    await ctx.Info("Processing file 2/3...");
    await ctx.Info("Processing file 3/3...");
    return new TextContent
    {
        Type = "text",
        Text = $"Done: {message}"
    };
}
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:308-320]()

## Client-Side Implementation

### Message Handler Registration

Clients must implement a message handler to process incoming notifications. The handler distinguishes between notifications and other server messages.

#### Python Client

```python
async def message_handler(message):
    if isinstance(message, types.ServerNotification):
        print("NOTIFICATION:", message)
    else:
        print("SERVER MESSAGE:", message)

async with ClientSession(
   read_stream, 
   write_stream,
   logging_callback=logging_collector,
   message_handler=message_handler,
) as session:
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:341-352]()

#### .NET Client

```csharp
void MessageHandler(IJsonRpcMessage message)
{
    if (message is ServerNotification notification)
    {
        Console.WriteLine($"NOTIFICATION: {notification}");
    }
    else
    {
        Console.WriteLine($"SERVER MESSAGE: {message}");
    }
}

var clientOptions = new ClientSessionOptions
{
    MessageHandler = MessageHandler,
    LoggingCallback = (level, message) => Console.WriteLine($"[{level}] {message}")
};

using var client = new ClientSession(readStream, writeStream, clientOptions);
await client.InitializeAsync();
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:360-384]()

## Notification Flow

```mermaid
sequenceDiagram
    participant Client as ClientSession
    participant Server as MCP Server
    participant Tool as Tool Implementation
    participant Ctx as ToolContext
    
    Client->>Server: tools/call request
    Note over Server: Route to tool
    Server->>Tool: Execute tool
    Tool->>Ctx: ctx.info("Step 1")
    Ctx-->>Server: LoggingNotification
    Server-->>Client: ServerNotification (info)
    Note over Client: message_handler() processes
    Tool->>Ctx: ctx.info("Step 2")
    Ctx-->>Server: LoggingNotification
    Server-->>Client: ServerNotification (info)
    Tool->>Ctx: ctx.info("Step 3")
    Ctx-->>Server: LoggingNotification
    Server-->>Client: ServerNotification (info)
    Tool-->>Server: ToolResponse
    Server-->>Client: tools/call response
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:224-294](), [03-GettingStarted/06-http-streaming/README.md:341-389]()

## Notification Message Structure

Notifications follow the JSON-RPC 2.0 notification format (no `id` field):

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/message",
  "params": {
    "level": "info",
    "logger": "tool_name",
    "data": "Processing file 1/3..."
  }
}
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:238-248]()

## Progress Notification Patterns

### Server Implementation Pattern

```python
@mcp.tool(description="A tool that sends progress notifications")
async def process_files(message: str, ctx: Context) -> TextContent:
    for i in range(1, 11):
        await ctx.info(f"Processing document {i}/10")
    await ctx.info("Processing complete!")
    return TextContent(type="text", text=f"Done: {message}")
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:427-433]()

### Client Display Pattern

```python
async def message_handler(message):
    if isinstance(message, types.ServerNotification):
        print("NOTIFICATION:", message)
    else:
        print("SERVER MESSAGE:", message)
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:440-445]()

## Classic HTTP Streaming vs MCP Streaming

HTTP Streaming transport differs from traditional chunked transfer encoding:

| Feature | Classic HTTP Streaming | MCP Streaming (Notifications) |
|---------|------------------------|------------------------------|
| Main response | Chunked | Single, at end |
| Progress updates | Sent as data chunks | Sent as notifications |
| Client requirements | Must process stream | Must implement message handler |
| Use case | Large files, AI token streams | Progress, logs, real-time feedback |

**Sources:** [03-GettingStarted/06-http-streaming/README.md:177-187]()

### Communication Pattern Differences

```mermaid
graph LR
    subgraph "Classic HTTP Streaming"
        ClassicClient["HTTP Client<br/>stream=True"]
        ClassicServer["HTTP Server<br/>chunked encoding"]
        ClassicClient -->|request| ClassicServer
        ClassicServer -->|chunk 1| ClassicClient
        ClassicServer -->|chunk 2| ClassicClient
        ClassicServer -->|chunk 3| ClassicClient
    end
    
    subgraph "MCP HTTP Streaming"
        MCPClient["ClientSession<br/>message_handler"]
        MCPServer["StreamableHttpService<br/>notifications"]
        MCPClient -->|tools/call| MCPServer
        MCPServer -->|ServerNotification 1| MCPClient
        MCPServer -->|ServerNotification 2| MCPClient
        MCPServer -->|ServerNotification 3| MCPClient
        MCPServer -->|ToolResponse| MCPClient
    end
```

**Sources:** [03-GettingStarted/06-http-streaming/README.md:177-217]()

## Security Considerations

### Critical Security Requirements

HTTP Streaming transport introduces new attack surfaces that require careful configuration:

1. **Origin Header Validation**: Always validate the `Origin` header to prevent DNS rebinding attacks
2. **Localhost Binding**: For local development, bind servers to `localhost` to avoid exposing them to the public internet
3. **Authentication**: Implement authentication (API keys, OAuth) for production deployments
4. **CORS Configuration**: Configure Cross-Origin Resource Sharing (CORS) policies to restrict access
5. **HTTPS Enforcement**: Use HTTPS in production to encrypt traffic

**Sources:** [03-GettingStarted/06-http-streaming/README.md:449-462](), [03-GettingStarted/06-http-streaming/README.md:509-540]()

### Security Best Practices

- Never trust incoming requests without validation
- Log and monitor all access and errors
- Regularly update dependencies to patch security vulnerabilities
- Implement rate limiting for production deployments
- Use certificate pinning for sensitive communications

**Sources:** [03-GettingStarted/06-http-streaming/README.md:463-468](), [03-GettingStarted/06-http-streaming/README.md:526-533]()

## Migration from SSE to Streamable HTTP

### Migration Benefits

Streamable HTTP offers better scalability, compatibility, and richer notification support than legacy SSE transport. It is the recommended transport for new MCP applications.

**Sources:** [03-GettingStarted/06-http-streaming/README.md:474-484]()

### Migration Steps

1. **Update server code** to use `transport="streamable-http"` in `mcp.run()` (Python) or `UseStreamableHttp()` (.NET)
2. **Update client code** to use `streamablehttp_client` instead of SSE client
3. **Implement a message handler** in the client to process notifications
4. **Test for compatibility** with existing tools and workflows

**Sources:** [03-GettingStarted/06-http-streaming/README.md:486-493]()

### Maintaining Compatibility

During migration, you can support both SSE and Streamable HTTP by:
- Running both transports on different endpoints
- Gradually migrating clients to the new transport
- Ensuring all clients are updated before deprecating SSE

**Sources:** [03-GettingStarted/06-http-streaming/README.md:495-500]()

## Implementation Examples by Language

The repository includes complete HTTP Streaming implementations in multiple languages:

- **Python**: [03-GettingStarted/06-http-streaming/solution/python/README.md]()
- **Java**: [03-GettingStarted/06-http-streaming/solution/java/README.md]()
- **.NET**: [03-GettingStarted/06-http-streaming/solution/dotnet/README.md]()
- **Rust**: [03-GettingStarted/06-http-streaming/solution/rust/]()

Each implementation demonstrates:
- HTTP server setup with streaming transport
- Tool registration with notification support
- Client connection with message handler
- Progress notification patterns

**Sources:** [03-GettingStarted/06-http-streaming/solution/README.md:1-7]()

## Testing HTTP Streaming Servers

### MCP Inspector Integration

HTTP Streaming servers can be tested using the MCP Inspector tool:

1. Install and run MCP Inspector: `npx @modelcontextprotocol/inspector`
2. Set the transport type to `SSE`
3. Set the URL to your running HTTP endpoint (e.g., `http://127.0.0.1:8000/mcp`)
4. Connect and list available tools
5. Run tools and observe notification delivery

**Sources:** [04-PracticalImplementation/README.md:199-221]()

### Rust HTTP Server Example

The Rust implementation demonstrates a complete HTTP streaming setup with `axum`:

```rust
#[tokio::main]
async fn main() -> Result<(), Box<dyn Error>> {
    let service = StreamableHttpService::new(
        || Ok(Calculator::new()),
        LocalSessionManager::default().into(),
        Default::default(),
    );

    let router = axum::Router::new().nest_service("/mcp", service);
    let tcp_listener = tokio::net::TcpListener::bind(BIND_ADDRESS).await?;
    
    println!("Streamable HTTP server is running on {}", BIND_ADDRESS);
    let _ = axum::serve(tcp_listener, router)
        .with_graceful_shutdown(async { tokio::signal::ctrl_c().await.unwrap() })
        .await;
    
    Ok(())
}
```

**Sources:** [03-GettingStarted/06-http-streaming/solution/rust/calculator-httpserver/src/main.rs:54-70]()

## Production Deployment Patterns

### Azure Deployment

HTTP Streaming servers can be deployed to Azure using:
- Azure Container Apps for scalable container hosting
- Azure Functions for serverless deployment
- Azure API Management for gateway and security

Example deployment configurations are available in:
- [04-PracticalImplementation/README.md:176-221]()
- [07-LessonsfromEarlyAdoption/README.md:308-360]()

**Sources:** [04-PracticalImplementation/README.md:141-175](), [07-LessonsfromEarlyAdoption/README.md:33-34]()

### Load Balancing and Scaling

HTTP Streaming transport supports horizontal scaling through:
- Session affinity (sticky sessions) for maintaining client-server connections
- Load balancing across multiple server instances
- Redis-based session coordination for distributed deployments

For advanced scaling patterns, see [Scaling and Load Balancing](#6.4).

**Sources:** [08-BestPractices/README.md:531-603]()

---

