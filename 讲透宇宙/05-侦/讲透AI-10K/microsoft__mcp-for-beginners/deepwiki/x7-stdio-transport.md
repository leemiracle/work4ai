<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · extra page stdio Transport · fetched 2026-11-19 -->

# stdio Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-GettingStarted/01-first-server/README.md](03-GettingStarted/01-first-server/README.md)
- [03-GettingStarted/01-first-server/assets/tool.png](03-GettingStarted/01-first-server/assets/tool.png)
- [03-GettingStarted/01-first-server/solution/README.md](03-GettingStarted/01-first-server/solution/README.md)
- [03-GettingStarted/01-first-server/solution/java/src/main/java/com/microsoft/mcp/sample/client/SDKClient.java](03-GettingStarted/01-first-server/solution/java/src/main/java/com/microsoft/mcp/sample/client/SDKClient.java)
- [03-GettingStarted/01-first-server/solution/rust/src/main.rs](03-GettingStarted/01-first-server/solution/rust/src/main.rs)
- [03-GettingStarted/02-client/README.md](03-GettingStarted/02-client/README.md)
- [03-GettingStarted/03-llm-client/README.md](03-GettingStarted/03-llm-client/README.md)
- [03-GettingStarted/04-vscode/README.md](03-GettingStarted/04-vscode/README.md)
- [03-GettingStarted/05-stdio-server/solution/python/server.py](03-GettingStarted/05-stdio-server/solution/python/server.py)

</details>



## Purpose and Scope

This document details the stdio (standard input/output) transport mechanism for Model Context Protocol (MCP) communication. The stdio transport enables local, process-based communication between MCP clients and servers running on the same machine. This page covers the technical implementation, configuration patterns, and operational characteristics of stdio transport across supported programming languages.

For information about remote HTTP-based communication, see [HTTP Streaming Transport](#3.5.2). For a broader comparison of all transport options, see [Transport Mechanisms](#3.5).

## Overview

The stdio transport is the recommended mechanism for local MCP server communication. It establishes bidirectional JSON-RPC 2.0 message exchange over standard input (`stdin`) and standard output (`stdout`) streams between a parent process (client) and a child process (server). This approach is simpler, more secure, and provides better performance than network-based transports for local scenarios.

**Key characteristics:**
- **Process model**: Client spawns server as child process
- **Protocol**: JSON-RPC 2.0 over stdin/stdout
- **Scope**: Single machine, local communication only
- **Security**: Process isolation, no network exposure
- **Lifecycle**: Server lifetime tied to client process

Sources: [03-GettingStarted/05-stdio-server/solution/python/server.py:1-10]()

## Architecture and Message Flow

### Communication Model

```mermaid
graph TB
    subgraph "Client Process"
        Client["MCP Client"]
        ClientTransport["StdioClientTransport"]
        ClientWrite["stdout writer"]
        ClientRead["stdin reader"]
    end
    
    subgraph "Server Process (Child)"
        Server["MCP Server"]
        ServerTransport["StdioServerTransport"]
        ServerRead["stdin reader"]
        ServerWrite["stdout writer"]
    end
    
    Client -->|"initialize()"| ClientTransport
    ClientTransport -->|"spawn process"| Server
    
    Client -->|"JSON-RPC request"| ClientWrite
    ClientWrite -->|"pipe"| ServerRead
    ServerRead --> ServerTransport
    ServerTransport --> Server
    
    Server -->|"JSON-RPC response"| ServerTransport
    ServerTransport --> ServerWrite
    ServerWrite -->|"pipe"| ClientRead
    ClientRead --> ClientTransport
    ClientTransport --> Client
    
    Server -.->|"logging to stderr"| Logs["stderr stream"]
```

**Diagram 1: stdio Transport Message Flow**

The client process spawns the server as a child process and establishes bidirectional communication through standard streams. All MCP protocol messages flow as JSON-RPC 2.0 over these pipes, while server logging must use `stderr` to avoid corrupting the message channel.

Sources: [03-GettingStarted/01-first-server/README.md:112-115](), [03-GettingStarted/05-stdio-server/solution/python/server.py:16-22]()

### Lifecycle Sequence

```mermaid
sequenceDiagram
    participant C as Client Process
    participant T as Transport Layer
    participant S as Server Process (Child)
    
    C->>T: Create StdioClientTransport<br/>with command & args
    C->>T: client.connect(transport)
    T->>S: spawn child process
    T->>S: establish stdin/stdout pipes
    S->>T: server ready signal
    T->>C: connection established
    
    C->>T: client.listTools()
    T->>S: JSON-RPC: tools/list
    S->>T: JSON-RPC: tool definitions
    T->>C: return tools list
    
    C->>T: client.callTool(name, args)
    T->>S: JSON-RPC: tools/call
    S->>S: execute tool logic
    S->>T: JSON-RPC: result
    T->>C: return result
    
    C->>T: client.disconnect()
    T->>S: terminate child process
    S->>T: process exit
```

**Diagram 2: stdio Transport Lifecycle**

The transport manages the complete lifecycle from process spawning through graceful shutdown. The client controls server lifetime, ensuring resources are properly cleaned up when the connection closes.

Sources: [03-GettingStarted/02-client/README.md:174-214]()

## Server Implementation Patterns

### TypeScript Server

TypeScript servers use the `StdioServerTransport` class to establish stdio communication:

```typescript
// Server initialization with stdio transport
const transport = new StdioServerTransport();
await server.connect(transport);
```

**Key components:**
- `McpServer` class for server logic [03-GettingStarted/01-first-server/README.md:52-55]()
- `StdioServerTransport` from `@modelcontextprotocol/sdk/server/stdio.js` [03-GettingStarted/01-first-server/README.md:48]()
- Connection established via `server.connect(transport)` [03-GettingStarted/01-first-server/README.md:114]()

Sources: [03-GettingStarted/01-first-server/README.md:44-115]()

### Python Server

Python servers use the `stdio_server()` context manager for stdio transport:

```python
async with stdio_server() as (read_stream, write_stream):
    await server.run(
        read_stream,
        write_stream,
        server.create_initialization_options()
    )
```

**Key components:**
- `Server` class from `mcp.server` [03-GettingStarted/05-stdio-server/solution/python/server.py:25]()
- `stdio_server()` from `mcp.server.stdio` [03-GettingStarted/05-stdio-server/solution/python/server.py:13]()
- Logging configured to `stderr` only [03-GettingStarted/05-stdio-server/solution/python/server.py:16-22]()

**Critical requirement:** All logging must use `stderr`. Using `stdout` for any output corrupts the JSON-RPC message stream and breaks protocol communication.

Sources: [03-GettingStarted/05-stdio-server/solution/python/server.py:105-123]()

### .NET Server

.NET servers configure stdio transport through the dependency injection pattern:

```csharp
builder.Services
    .AddMcpServer()
    .WithStdioServerTransport()
    .WithToolsFromAssembly();
```

**Key components:**
- `AddMcpServer()` extension method for registration [03-GettingStarted/01-first-server/README.md:534-537]()
- `WithStdioServerTransport()` configures stdio communication [03-GettingStarted/01-first-server/README.md:536]()
- Console logging configured to `stderr` [03-GettingStarted/01-first-server/README.md:528-532]()

Sources: [03-GettingStarted/01-first-server/README.md:520-541]()

### Rust Server

Rust servers use the `stdio()` transport function:

```rust
let service = Calculator::new().serve(stdio()).await?;
service.waiting().await?;
```

**Key components:**
- `stdio` from `rmcp::transport::stdio` [03-GettingStarted/01-first-server/solution/rust/src/main.rs:6]()
- `serve()` method binds server to transport [03-GettingStarted/01-first-server/solution/rust/src/main.rs:51]()
- Async/await pattern with Tokio runtime [03-GettingStarted/01-first-server/solution/rust/src/main.rs:49]()

Sources: [03-GettingStarted/01-first-server/solution/rust/src/main.rs:1-54]()

## Client Implementation Patterns

### TypeScript Client

TypeScript clients use `StdioClientTransport` to spawn and connect to servers:

```typescript
const transport = new StdioClientTransport({
  command: "node",
  args: ["build/index.js"]
});

const client = new Client({
  name: "example-client",
  version: "1.0.0"
});

await client.connect(transport);
```

**Key components:**
- `StdioClientTransport` from `@modelcontextprotocol/sdk/client/stdio.js` [03-GettingStarted/02-client/README.md:36]()
- `command` and `args` specify how to launch server process [03-GettingStarted/02-client/README.md:38-41]()
- `Client` class manages protocol communication [03-GettingStarted/02-client/README.md:43-48]()

Sources: [03-GettingStarted/02-client/README.md:34-78]()

### Python Client

Python clients use `StdioServerParameters` to define server execution:

```python
server_params = StdioServerParameters(
    command="mcp",
    args=["run", "server.py"],
    env=None
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
```

**Key components:**
- `StdioServerParameters` defines server launch configuration [03-GettingStarted/02-client/README.md:99-103]()
- `stdio_client()` context manager handles process lifecycle [03-GettingStarted/03-llm-client/README.md:96-104]()
- `ClientSession` manages protocol communication [03-GettingStarted/02-client/README.md:230-234]()

Sources: [03-GettingStarted/02-client/README.md:106-243]()

### .NET Client

.NET clients use `StdioClientTransport` with configuration object:

```csharp
var clientTransport = new StdioClientTransport(new()
{
    Name = "Demo Server",
    Command = "dotnet",
    Arguments = ["run", "--project", "path/to/file.csproj"]
});

await using var mcpClient = await McpClientFactory.CreateAsync(clientTransport);
```

**Key components:**
- `StdioClientTransport` from `ModelContextProtocol.Protocol.Transport` [03-GettingStarted/02-client/README.md:269-274]()
- Configuration specifies executable path and arguments [03-GettingStarted/02-client/README.md:270-274]()
- `McpClientFactory.CreateAsync()` establishes connection [03-GettingStarted/02-client/README.md:276]()

Sources: [03-GettingStarted/02-client/README.md:254-277]()

### Rust Client

Rust clients use `TokioChildProcess` with command configuration:

```rust
let client = ()
    .serve(
        TokioChildProcess::new(Command::new("cargo").configure(|cmd| {
            cmd.arg("run").current_dir(server_dir);
        }))
        .map_err(RmcpError::transport_creation::<TokioChildProcess>)?,
    )
    .await?;
```

**Key components:**
- `TokioChildProcess` from `rmcp::transport` [03-GettingStarted/02-client/README.md:160]()
- `Command::new()` from Tokio process module [03-GettingStarted/02-client/README.md:162]()
- `configure()` sets working directory and arguments [03-GettingStarted/02-client/README.md:162]()

Sources: [03-GettingStarted/02-client/README.md:139-348]()

## Configuration and Execution

### Language-Specific Server Launch Commands

| Language | Command | Arguments | Configuration File |
|----------|---------|-----------|-------------------|
| TypeScript | `node` | `["build/index.js"]` | [03-GettingStarted/01-first-server/README.md:113-114]() |
| Python | `mcp` | `["run", "server.py"]` | [03-GettingStarted/02-client/README.md:100-102]() |
| .NET | `dotnet` | `["run", "--project", "path.csproj"]` | [03-GettingStarted/02-client/README.md:273]() |
| Java | N/A | N/A | Java uses HTTP/SSE, not stdio |
| Rust | `cargo` | `["run"]` with `current_dir` | [03-GettingStarted/02-client/README.md:162]() |

**Note:** Java Spring Boot MCP servers use `WebFluxSseClientTransport` and do not support stdio transport. See [HTTP Streaming Transport](#3.5.2) for Java examples.

Sources: [03-GettingStarted/01-first-server/solution/java/src/main/java/com/microsoft/mcp/sample/client/SDKClient.java:17]()

### VS Code Integration

Visual Studio Code can act as an MCP client using stdio transport via the `mcp.json` configuration file:

```json
{
    "inputs": [],
    "servers": {
       "hello-mcp": {
           "command": "node",
           "args": ["build/index.js"]
       }
    }
}
```

**Configuration location:** `.vscode/mcp.json` in project root

**Key settings:**
- `command`: Executable to launch server process
- `args`: Command-line arguments for server
- Server name used for identification in VS Code UI

Sources: [03-GettingStarted/04-vscode/README.md:75-87]()

## Implementation Architecture Map

```mermaid
graph TB
    subgraph "Language Implementations"
        TS_Server["TypeScript Server<br/>StdioServerTransport<br/>@modelcontextprotocol/sdk"]
        Py_Server["Python Server<br/>stdio_server()<br/>mcp.server.stdio"]
        NET_Server[".NET Server<br/>WithStdioServerTransport()<br/>ModelContextProtocol.Server"]
        Rust_Server["Rust Server<br/>stdio()<br/>rmcp::transport::stdio"]
    end
    
    subgraph "Client Implementations"
        TS_Client["TypeScript Client<br/>StdioClientTransport<br/>command + args"]
        Py_Client["Python Client<br/>StdioServerParameters<br/>stdio_client()"]
        NET_Client[".NET Client<br/>StdioClientTransport<br/>Command + Arguments"]
        Rust_Client["Rust Client<br/>TokioChildProcess<br/>Command::new()"]
    end
    
    subgraph "Process Communication"
        Stdin["stdin pipe<br/>JSON-RPC requests"]
        Stdout["stdout pipe<br/>JSON-RPC responses"]
        Stderr["stderr stream<br/>logging only"]
    end
    
    TS_Client -->|spawn| TS_Server
    Py_Client -->|spawn| Py_Server
    NET_Client -->|spawn| NET_Server
    Rust_Client -->|spawn| Rust_Server
    
    TS_Client -.->|write| Stdin
    Py_Client -.->|write| Stdin
    NET_Client -.->|write| Stdin
    Rust_Client -.->|write| Stdin
    
    Stdin -.->|read| TS_Server
    Stdin -.->|read| Py_Server
    Stdin -.->|read| NET_Server
    Stdin -.->|read| Rust_Server
    
    TS_Server -.->|write| Stdout
    Py_Server -.->|write| Stdout
    NET_Server -.->|write| Stdout
    Rust_Server -.->|write| Stdout
    
    Stdout -.->|read| TS_Client
    Stdout -.->|read| Py_Client
    Stdout -.->|read| NET_Client
    Stdout -.->|read| Rust_Client
    
    TS_Server -.->|log| Stderr
    Py_Server -.->|log| Stderr
    NET_Server -.->|log| Stderr
```

**Diagram 3: Multi-Language stdio Transport Architecture**

This diagram shows how different language SDKs implement the same stdio transport pattern with consistent process spawning and stream-based communication.

Sources: [03-GettingStarted/01-first-server/README.md:44-115](), [03-GettingStarted/05-stdio-server/solution/python/server.py:16-22](), [03-GettingStarted/01-first-server/README.md:528-537]()

## Advantages and Use Cases

### Advantages of stdio Transport

| Advantage | Description | Implementation Detail |
|-----------|-------------|----------------------|
| **Simplicity** | No network configuration required | Direct process spawning [03-GettingStarted/02-client/README.md:188-214]() |
| **Security** | No network exposure | Process isolation via OS [03-GettingStarted/05-stdio-server/solution/python/server.py:4-7]() |
| **Performance** | Lower latency than network | Direct pipe communication |
| **Resource Control** | Parent controls child lifecycle | Automatic cleanup on disconnect [03-GettingStarted/02-client/README.md:210-214]() |
| **Debugging** | Easier to trace messages | All communication visible in debugger |
| **Development** | Faster iteration cycle | No deployment overhead |

### Primary Use Cases

**1. Local development and testing**
- Running MCP Inspector: `npx @modelcontextprotocol/inspector node build/index.js` [03-GettingStarted/01-first-server/README.md:143]()
- Debugging server implementations locally
- Integration testing without network dependencies

**2. IDE integration**
- VS Code MCP server consumption [03-GettingStarted/04-vscode/README.md:1-48]()
- GitHub Copilot agent mode integration
- In-editor tool execution via natural language

**3. Desktop applications**
- AI assistants running on user's machine
- Local file system access tools
- Privacy-sensitive operations

**4. Command-line tools**
- CLI utilities with MCP capabilities
- Automated scripts requiring AI integration
- Build pipeline integrations

Sources: [03-GettingStarted/05-stdio-server/solution/python/server.py:1-10](), [03-GettingStarted/04-vscode/README.md:1-48]()

## Limitations and Constraints

### Technical Limitations

**1. Local-only communication**
- Cannot connect to remote servers
- Requires server code on same machine
- No distributed deployment support

**2. Single-client restriction**
- One server instance per client
- No connection pooling or sharing
- Higher resource usage for multiple clients

**3. Process dependency**
- Server lifetime tied to client process
- Client crash terminates server
- No server persistence across connections

**4. Stream corruption risks**
- Any `stdout` output breaks protocol
- Requires careful logging configuration [03-GettingStarted/05-stdio-server/solution/python/server.py:16-22]()
- Debug output must use `stderr` exclusively

### Logging Requirements

All server implementations must configure logging to `stderr` to prevent protocol corruption:

**Python:**
```python
logging.basicConfig(
    level=logging.INFO,
    handlers=[logging.StreamHandler()]  # defaults to stderr
)
```
[03-GettingStarted/05-stdio-server/solution/python/server.py:16-22]()

**.NET:**
```csharp
builder.Logging.AddConsole(consoleLogOptions =>
{
    consoleLogOptions.LogToStandardErrorThreshold = LogLevel.Trace;
});
```
[03-GettingStarted/01-first-server/README.md:528-532]()

**Critical rule:** Never write to `stdout` except for JSON-RPC protocol messages.

Sources: [03-GettingStarted/05-stdio-server/solution/python/server.py:16-22](), [03-GettingStarted/01-first-server/README.md:528-532]()

## Transport Selection Decision Tree

```mermaid
graph TB
    Start["Choose MCP Transport"]
    
    Remote{"Remote server<br/>access required?"}
    
    Local["Local deployment"]
    Network["Network deployment"]
    
    Sharing{"Multiple clients<br/>need to share<br/>server?"}
    
    SingleClient["Single client<br/>per server OK"]
    MultiClient["Multiple concurrent<br/>clients required"]
    
    UseStdio["✓ Use stdio Transport<br/>- StdioServerTransport<br/>- StdioClientTransport<br/>- Process spawning"]
    
    UseHTTP["✓ Use HTTP+SSE Transport<br/>- Server-Sent Events<br/>- HTTP endpoints<br/>- See section 3.5.2"]
    
    Start --> Remote
    Remote -->|"No, same machine"| Local
    Remote -->|"Yes"| Network
    
    Local --> Sharing
    Sharing -->|"No"| SingleClient
    Sharing -->|"Yes"| MultiClient
    
    SingleClient --> UseStdio
    MultiClient --> UseHTTP
    Network --> UseHTTP
```

**Diagram 4: Transport Selection Guide**

This decision tree helps determine when stdio transport is appropriate versus HTTP streaming transport based on deployment requirements.

Sources: [03-GettingStarted/01-first-server/README.md:44-115]()

## Comparison with HTTP Streaming

| Aspect | stdio Transport | HTTP Streaming Transport |
|--------|----------------|-------------------------|
| **Deployment** | Local process only | Local or remote |
| **Protocol** | JSON-RPC over pipes | JSON-RPC over HTTP+SSE |
| **Connection** | Process spawning | Network socket |
| **Concurrency** | 1:1 client-server | Many clients to one server |
| **Network** | Not required | Required |
| **Security** | Process isolation | TLS + authentication |
| **Latency** | Lower (pipes) | Higher (network stack) |
| **Complexity** | Simpler | More complex |
| **Use case** | Development, IDE, CLI | Production, distributed |

For detailed information on HTTP streaming transport, including Server-Sent Events (SSE) and production deployment patterns, see [HTTP Streaming Transport](#3.5.2).

Sources: [03-GettingStarted/05-stdio-server/solution/python/server.py:1-10]()

## Testing and Debugging

### Using MCP Inspector with stdio

The MCP Inspector provides a visual interface for testing stdio servers:

```bash
# TypeScript
npx @modelcontextprotocol/inspector node build/index.js

# Python
mcp dev server.py
# or
npx @modelcontextprotocol/inspector mcp run server.py
```

**Inspector capabilities:**
- Automatic server discovery and connection
- Interactive tool testing with parameter input
- Real-time response viewing
- Server metadata inspection
- Connection troubleshooting

Sources: [03-GettingStarted/01-first-server/README.md:134-147]()

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Connection refused | Server not starting | Check `command` and `args` in transport config [03-GettingStarted/02-client/README.md:194-198]() |
| Protocol errors | stdout corruption | Verify all logging uses `stderr` [03-GettingStarted/05-stdio-server/solution/python/server.py:16-22]() |
| Server crashes | Unhandled exceptions | Add error handling in tool implementations [03-GettingStarted/05-stdio-server/solution/python/server.py:74-103]() |
| Timeout errors | Slow tool execution | Increase timeout in transport config |
| Process hangs | Blocking I/O | Use async patterns for I/O operations |

Sources: [03-GettingStarted/01-first-server/README.md:152-163]()

## Best Practices

1. **Always use stderr for logging** - Never write to stdout except protocol messages [03-GettingStarted/05-stdio-server/solution/python/server.py:16-22]()

2. **Handle process lifecycle gracefully** - Implement proper shutdown handlers [03-GettingStarted/05-stdio-server/solution/python/server.py:105-121]()

3. **Validate command paths** - Ensure executable exists before spawning [03-GettingStarted/02-client/README.md:194-198]()

4. **Use absolute paths for production** - Avoid relative paths in VS Code configurations [03-GettingStarted/04-vscode/README.md:75-87]()

5. **Test with MCP Inspector** - Verify protocol compliance before integration [03-GettingStarted/01-first-server/README.md:134-147]()

6. **Document server dependencies** - Specify required runtime versions in README

7. **Implement error boundaries** - Catch and format exceptions properly [03-GettingStarted/05-stdio-server/solution/python/server.py:74-103]()

Sources: [03-GettingStarted/05-stdio-server/solution/python/server.py:1-123](), [03-GettingStarted/04-vscode/README.md:75-87]()

---

