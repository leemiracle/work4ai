<!-- source: DeepWiki mcp.deepwiki.com · repo FoundationAgents/OpenManus · page 6 MCP (Model Context Protocol) · fetched 2026-11-19 -->

# MCP (Model Context Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/mcp.py](app/agent/mcp.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_mcp.py](run_mcp.py)

</details>



The Model Context Protocol (MCP) is an open protocol that enables dynamic tool discovery and remote procedure calls between AI agents and tool-providing servers. OpenManus implements both sides of the MCP protocol: it acts as an MCP client to consume tools from external servers, and as an MCP server to expose its own tools to external clients.

This page provides an overview of MCP integration in OpenManus. For detailed implementation information, see:
- Page 6.1: MCP Client Architecture - Connection management, transport protocols, tool proxies
- Page 6.2: MCP Server Implementation - Tool exposition, FastMCP integration, server lifecycle
- Page 6.3: MCP Tool Integration - Tool name sanitization, session management, dynamic discovery

## Dual Role Architecture

OpenManus implements both client and server roles in the MCP ecosystem:

| Role | Purpose | Key Components | Use Case |
|------|---------|----------------|----------|
| **MCP Client** | Consume tools from external MCP servers | `MCPClients`, `MCPClientTool` | Extend agent capabilities with third-party tools |
| **MCP Server** | Expose local tools to external clients | `MCPServer`, FastMCP | Allow other systems to use OpenManus tools |

This bidirectional design enables OpenManus to participate in a distributed tool ecosystem where agents can both contribute and consume capabilities.

**Sources:** [app/tool/mcp.py:1-195](), [app/mcp/server.py:1-181]()
</thinking>

## High-Level System Architecture

The following diagram shows how MCP components integrate with the broader OpenManus system:

```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        MainPy["main.py<br/>Manus Agent"]
        RunMcpPy["run_mcp.py<br/>MCP Agent"]
    end
    
    subgraph Agents["Agent Layer"]
        Manus["Manus<br/>app.agent.manus"]
        MCPAgent["MCPAgent<br/>app.agent.mcp"]
        SandboxManus["SandboxManus<br/>app.agent.sandbox"]
    end
    
    subgraph ClientSide["MCP Client Side"]
        MCPClients["MCPClients<br/>app.tool.mcp<br/>Connection Manager"]
        MCPClientTool["MCPClientTool<br/>Tool Proxy"]
        
        subgraph Transports["Transport Layer"]
            SSE["SSE Transport<br/>mcp.client.sse"]
            Stdio["Stdio Transport<br/>mcp.client.stdio"]
        end
    end
    
    subgraph ServerSide["MCP Server Side"]
        MCPServer["MCPServer<br/>app.mcp.server"]
        FastMCP["FastMCP<br/>mcp.server.fastmcp"]
        LocalTools["Local Tools<br/>Bash, Browser, Editor, Terminate"]
    end
    
    subgraph External["External Systems"]
        ExtServers["External MCP Servers<br/>Third-party tools"]
        ExtClients["External MCP Clients<br/>Other AI systems"]
    end
    
    MainPy --> Manus
    RunMcpPy --> MCPAgent
    
    Manus --> MCPClients
    MCPAgent --> MCPClients
    SandboxManus --> MCPClients
    
    MCPClients --> MCPClientTool
    MCPClients --> SSE
    MCPClients --> Stdio
    
    SSE -.->|HTTP/SSE| ExtServers
    Stdio -.->|subprocess| ExtServers
    
    MCPServer --> FastMCP
    MCPServer --> LocalTools
    FastMCP -.->|exposes| ExtClients
    
    style MCPClients fill:#e1f5ff
    style MCPServer fill:#fff4e1
```

**Sources:** [app/tool/mcp.py:37-195](), [app/mcp/server.py:24-181](), [app/agent/mcp.py:13-186](), [run_mcp.py:1-117]()
</old_str>
<new_str>
## Protocol Overview

MCP defines a JSON-RPC based protocol with three core methods that enable the entire tool lifecycle:

| Method | Purpose | Timing |
|--------|---------|--------|
| `initialize()` | Establish connection and negotiate capabilities | Once per connection |
| `list_tools()` | Discover available tools and their schemas | After initialization, optionally during operation |
| `call_tool()` | Execute a specific tool with arguments | During agent execution |

The protocol operates over two transport mechanisms:

**SSE (Server-Sent Events)**: HTTP-based transport for remote servers
- Connection: `http://server:port/sse`
- Use case: Network-accessible MCP servers, containerized services
- Implementation: [app/tool/mcp.py:50-69]()

**stdio**: Standard input/output transport for local processes
- Connection: Subprocess with command and arguments
- Use case: Local Python modules, development/testing
- Implementation: [app/tool/mcp.py:71-95]()

**Sources:** [app/tool/mcp.py:50-95](), [app/tool/mcp.py:97-127]()

## MCP Client Implementation

OpenManus agents connect to MCP servers through the `MCPClients` class, which manages multiple concurrent server connections. Each connection maintains:

- **ClientSession**: Active connection to a specific server
- **AsyncExitStack**: Resource lifecycle management
- **Tool Proxies**: `MCPClientTool` instances that delegate to remote servers

When an agent connects to an MCP server, `MCPClients` performs tool discovery and creates local proxy objects. These proxies appear as regular tools in the agent's `ToolCollection`, but their `execute()` method makes RPC calls to the remote server.

**Key components:**
- `MCPClients` at [app/tool/mcp.py:37-195]() - Connection manager
- `MCPClientTool` at [app/tool/mcp.py:14-35]() - Remote tool proxy
- See Page 6.1 for detailed client architecture

**Sources:** [app/tool/mcp.py:14-195]()

## MCP Server Implementation

OpenManus exposes its local tools as an MCP server through the `MCPServer` class, which wraps the FastMCP library. The server registers four standard tools:

| Tool | Purpose | Implementation |
|------|---------|----------------|
| `bash` | Execute shell commands | [app/tool/bash.py]() |
| `browser` | Web automation with Playwright | [app/tool/browser_use_tool.py]() |
| `editor` | File editing with string replacement | [app/tool/str_replace_editor.py]() |
| `terminate` | Signal task completion | [app/tool/terminate.py]() |

Each `BaseTool` is converted to an MCP-compatible tool through a registration process that:
1. Extracts tool metadata via `tool.to_param()`
2. Creates an async wrapper function
3. Generates documentation and parameter signatures
4. Registers with FastMCP for protocol handling

See Page 6.2 for detailed server implementation including tool registration, metadata generation, and lifecycle management.

**Sources:** [app/mcp/server.py:1-181]()

## Tool Integration Patterns

When tools are discovered from MCP servers, they undergo name sanitization to prevent conflicts across multiple servers:

**Naming convention**: `mcp_{server_id}_{original_name}`

For example, a `bash` tool from server `myserver` becomes `mcp_myserver_bash`. The sanitization process at [app/tool/mcp.py:128-145]() ensures names are valid identifiers by replacing invalid characters and limiting length.

The `MCPAgent` implements periodic tool refresh (every 5 steps) to detect server-side changes:

```python
if self.current_step % self._refresh_tools_interval == 0:
    await self._refresh_tools()
    # Detects added, removed, or changed tools
```

See Page 6.3 for detailed information on tool name sanitization, session management, and dynamic tool lifecycle.

**Sources:** [app/tool/mcp.py:109-145](), [app/agent/mcp.py:87-149]()

## Agent Integration

Three agent types integrate with MCP:

**MCPAgent** ([app/agent/mcp.py:13-186]()):
- Dedicated MCP-focused agent
- Periodic tool refresh to detect server changes
- Automatic cleanup on termination
- Entry point: `run_mcp.py`

**Manus Agent** ([app/agent/manus.py]()):
- General-purpose agent with optional MCP tool augmentation
- Treats MCP tools as static once connected
- Entry point: `main.py`

**SandboxManus** ([app/agent/sandbox.py]()):
- Isolated execution environment with MCP support
- Combines sandbox tools with MCP tools

The `run_mcp.py` entry point at [run_mcp.py:1-117]() provides command-line options for MCP connections:

```bash
# Connect via stdio
python run_mcp.py --connection stdio

# Connect via SSE
python run_mcp.py --connection sse --server-url http://localhost:8000/sse

# Interactive mode
python run_mcp.py --interactive

# Single prompt
python run_mcp.py --prompt "Execute this task"
```

**Sources:** [app/agent/mcp.py:1-186](), [run_mcp.py:1-117](), [main.py:1-37]()

## Configuration

MCP servers are configured in JSON files. Example configuration structure:

```json
{
    "mcpServers": {
      "server1": {
        "type": "sse",
        "url": "http://localhost:8000/sse"
      },
      "server2": {
        "type": "stdio",
        "command": "python",
        "args": ["-m", "my_mcp_server"]
      }
    }
}
```

Configuration is loaded via the Config singleton at [app/config.py]() and accessed through `config.mcp_config.servers`. See Page 2.4 (Sandbox and MCP Configuration) for detailed configuration options.

**Sources:** [config/mcp.example.json:1-8](), [run_mcp.py:16]()

## Error Handling

MCP integration includes robust error handling:

**Client-side**:
- `AsyncExitStack` ensures resource cleanup on disconnection
- Tool execution errors are caught and returned as `ToolResult` errors
- Cancel scope errors during disconnect are handled gracefully
- See [app/tool/mcp.py:160-187]()

**Server-side**:
- `atexit` handler ensures cleanup on process termination
- Browser context cleanup prevents resource leaks
- See [app/mcp/server.py:138-160]()

**Agent-level**:
- `MCPAgent.cleanup()` ensures MCP connections are closed
- Cleanup occurs even on exceptions via try/finally
- See [app/agent/mcp.py:172-185]()

**Sources:** [app/tool/mcp.py:21-34](), [app/tool/mcp.py:160-187](), [app/mcp/server.py:138-160](), [app/agent/mcp.py:172-185]()

## Protocol Flow Example

The following diagram illustrates a complete MCP interaction from connection to execution:

```mermaid
sequenceDiagram
    participant Agent as "Agent<br/>(Manus/MCPAgent)"
    participant MCPClients as "MCPClients"
    participant Session as "ClientSession"
    participant Server as "MCP Server"
    
    Note over Agent,Server: Connection Phase
    Agent->>MCPClients: connect_sse() or connect_stdio()
    MCPClients->>Session: Create ClientSession
    Session->>Server: initialize()
    Server-->>Session: Server capabilities
    
    Note over Agent,Server: Discovery Phase
    MCPClients->>Session: list_tools()
    Session->>Server: Request tool list
    Server-->>Session: Tool metadata<br/>(names, descriptions, schemas)
    MCPClients->>MCPClients: Create MCPClientTool proxies<br/>mcp_server_toolname
    
    Note over Agent,Server: Execution Phase
    Agent->>Agent: LLM decides to use tool
    Agent->>MCPClients: execute(name, args)
    MCPClients->>Session: call_tool(name, args)
    Session->>Server: Execute tool request
    Server->>Server: Run tool.execute()
    Server-->>Session: ToolResult
    Session-->>MCPClients: Result content
    MCPClients-->>Agent: ToolResult
    
    Note over Agent,Server: Cleanup Phase
    Agent->>MCPClients: disconnect()
    MCPClients->>Session: Close session
    Session->>Server: Close connection
```

**Sources:** [app/tool/mcp.py:50-127](), [app/agent/mcp.py:40-75]()

## Summary

MCP integration in OpenManus provides:

**Client Capabilities**:
- Connect to multiple MCP servers (SSE or stdio)
- Dynamic tool discovery and proxy creation
- Automatic name sanitization and conflict prevention
- Periodic tool refresh (MCPAgent)
- Robust resource management with AsyncExitStack

**Server Capabilities**:
- Expose local tools via MCP protocol
- Automatic metadata generation from BaseTool
- FastMCP integration for protocol handling
- Graceful cleanup with atexit handlers

**Integration Points**:
- MCPAgent for MCP-focused workflows
- Manus for general-purpose tasks with optional MCP
- SandboxManus for isolated execution with MCP tools
- Dedicated entry point via `run_mcp.py`

This architecture enables OpenManus to participate in a broader tool ecosystem, both consuming external capabilities and serving as a tool provider for other systems.

**Sources:** [app/tool/mcp.py:1-195](), [app/mcp/server.py:1-181](), [app/agent/mcp.py:1-186](), [run_mcp.py:1-117]()

## MCP Architecture Overview

The MCP system consists of three layers: transport, protocol, and application. The architecture supports multiple simultaneous server connections on the client side and exposes multiple tools on the server side.

### High-Level MCP System Architecture

```mermaid
graph TB
    subgraph ClientSide["Client Side (OpenManus Agents)"]
        ManusAgent["Manus Agent<br/>app.agent.manus.Manus"]
        MCPAgentClass["MCPAgent<br/>app.agent.mcp.MCPAgent"]
        SandboxManusAgent["SandboxManus Agent<br/>app.agent.sandbox.SandboxManus"]
        
        MCPClientsClass["MCPClients<br/>app.tool.mcp.MCPClients<br/>extends ToolCollection"]
        
        MCPClientToolProxy1["MCPClientTool<br/>name: mcp_server1_bash"]
        MCPClientToolProxy2["MCPClientTool<br/>name: mcp_server1_browser"]
        MCPClientToolProxyN["MCPClientTool<br/>name: mcp_serverN_tool"]
        
        SSEClientTransport["sse_client()<br/>mcp.client.sse"]
        StdioClientTransport["stdio_client()<br/>mcp.client.stdio"]
        
        ClientSessionClass["ClientSession<br/>mcp.ClientSession"]
    end
    
    subgraph ProtocolLayer["MCP Protocol Layer"]
        InitializeMsg["initialize()<br/>handshake"]
        ListToolsMsg["list_tools()<br/>tool discovery"]
        CallToolMsg["call_tool(name, args)<br/>RPC execution"]
    end
    
    subgraph ServerSide["Server Side"]
        MCPServerClass["MCPServer<br/>app.mcp.server.MCPServer"]
        FastMCPWrapper["FastMCP<br/>mcp.server.fastmcp"]
        
        BashTool["Bash()<br/>app.tool.bash"]
        BrowserTool["BrowserUseTool()<br/>app.tool.browser_use_tool"]
        EditorTool["StrReplaceEditor()<br/>app.tool.str_replace_editor"]
        TerminateTool["Terminate()<br/>app.tool.terminate"]
    end
    
    ManusAgent --> MCPClientsClass
    MCPAgentClass --> MCPClientsClass
    SandboxManusAgent --> MCPClientsClass
    
    MCPClientsClass --> MCPClientToolProxy1
    MCPClientsClass --> MCPClientToolProxy2
    MCPClientsClass --> MCPClientToolProxyN
    
    MCPClientToolProxy1 --> ClientSessionClass
    MCPClientToolProxy2 --> ClientSessionClass
    MCPClientToolProxyN --> ClientSessionClass
    
    ClientSessionClass --> SSEClientTransport
    ClientSessionClass --> StdioClientTransport
    
    SSEClientTransport --> ProtocolLayer
    StdioClientTransport --> ProtocolLayer
    
    ProtocolLayer --> FastMCPWrapper
    FastMCPWrapper --> MCPServerClass
    
    MCPServerClass --> BashTool
    MCPServerClass --> BrowserTool
    MCPServerClass --> EditorTool
    MCPServerClass --> TerminateTool
```

**Sources:** [app/tool/mcp.py:14-195](), [app/mcp/server.py:24-161](), [app/agent/mcp.py:13-186]()

## Client-Side Implementation

The client-side implementation consists of `MCPClients` (a tool collection manager) and `MCPClientTool` (individual tool proxies). This architecture allows agents to connect to multiple MCP servers simultaneously while maintaining a unified tool interface.

### MCPClients Class

The `MCPClients` class extends `ToolCollection` to manage connections to multiple MCP servers. It maintains separate `ClientSession` objects and `AsyncExitStack` instances for each connected server.

**Key attributes:**
- `sessions: Dict[str, ClientSession]` - Active client sessions keyed by `server_id`
- `exit_stacks: Dict[str, AsyncExitStack]` - Lifecycle management for async resources
- `tool_map: Dict[str, BaseTool]` - Registry of available tools from all connected servers

**Key methods:**
- `connect_sse(server_url, server_id)` - Connect via HTTP Server-Sent Events
- `connect_stdio(command, args, server_id)` - Connect via stdin/stdout pipes
- `disconnect(server_id)` - Close connection and remove associated tools
- `list_tools()` - Query all connected servers for available tools
- `_initialize_and_list_tools(server_id)` - Initialize session and populate tool_map

**Sources:** [app/tool/mcp.py:37-195]()

### MCPClients Connection Lifecycle

```mermaid
sequenceDiagram
    participant Agent as "Agent<br/>(Manus/MCPAgent)"
    participant MCPClients as "MCPClients<br/>app.tool.mcp"
    participant ExitStack as "AsyncExitStack"
    participant Transport as "Transport<br/>(SSE/stdio)"
    participant Session as "ClientSession<br/>mcp.ClientSession"
    participant Server as "MCP Server"
    
    Agent->>MCPClients: connect_sse(url, server_id)<br/>or connect_stdio(cmd, args, server_id)
    
    alt "If server_id already connected"
        MCPClients->>MCPClients: disconnect(server_id)
        MCPClients->>ExitStack: aclose()
        MCPClients->>MCPClients: remove tools from tool_map
    end
    
    MCPClients->>ExitStack: AsyncExitStack()
    MCPClients->>ExitStack: Store in exit_stacks[server_id]
    
    alt "SSE Transport"
        MCPClients->>Transport: sse_client(url)
    else "Stdio Transport"
        MCPClients->>Transport: stdio_client(command, args)
    end
    
    MCPClients->>ExitStack: enter_async_context(streams)
    MCPClients->>Session: ClientSession(*streams)
    MCPClients->>ExitStack: enter_async_context(session)
    MCPClients->>MCPClients: Store session in sessions[server_id]
    
    MCPClients->>Session: initialize()
    Session->>Server: initialize message
    Server-->>Session: server capabilities
    
    MCPClients->>Session: list_tools()
    Session->>Server: list_tools request
    Server-->>Session: ListToolsResult
    
    loop "For each tool in response.tools"
        MCPClients->>MCPClients: Create MCPClientTool<br/>name=mcp_{server_id}_{original_name}
        MCPClients->>MCPClients: tool_map[tool_name] = MCPClientTool
    end
    
    MCPClients->>MCPClients: Update self.tools tuple
    MCPClients-->>Agent: Connection complete
    
    Note over Agent,Server: Agent can now execute tools
    
    Agent->>MCPClients: execute(name="mcp_server1_bash", args)
    MCPClients->>MCPClients: Get tool from tool_map
    MCPClients->>Session: call_tool(original_name, args)
    Session->>Server: call_tool RPC
    Server-->>Session: ToolResult
    Session-->>MCPClients: ToolResult
    MCPClients-->>Agent: ToolResult
    
    Agent->>MCPClients: disconnect(server_id)
    MCPClients->>ExitStack: aclose()
    Note over ExitStack: Cleanup: close session,<br/>close transport streams
    MCPClients->>MCPClients: sessions.pop(server_id)
    MCPClients->>MCPClients: exit_stacks.pop(server_id)
    MCPClients->>MCPClients: Remove tools where v.server_id == server_id
    MCPClients-->>Agent: Disconnection complete
```

**Sources:** [app/tool/mcp.py:50-96](), [app/tool/mcp.py:97-127](), [app/tool/mcp.py:155-194]()

### MCPClientTool Class

`MCPClientTool` is a proxy class that implements the `BaseTool` interface while delegating execution to a remote MCP server via RPC.

**Key attributes:**
- `session: Optional[ClientSession]` - Reference to the client session for RPC calls
- `server_id: str` - Identifier of the server this tool belongs to
- `original_name: str` - Tool name on the remote server (before sanitization/prefixing)
- `name: str` - Local tool name (`mcp_{server_id}_{original_name}`)
- `description: str` - Tool description from server metadata
- `parameters: dict` - JSON Schema for tool parameters

**Key methods:**
- `execute(**kwargs)` - Make RPC call via `session.call_tool(original_name, kwargs)`

The `execute()` method at [app/tool/mcp.py:21-34]() handles the remote execution and converts the MCP response to a `ToolResult`:

```python
async def execute(self, **kwargs) -> ToolResult:
    if not self.session:
        return ToolResult(error="Not connected to MCP server")
    
    try:
        result = await self.session.call_tool(self.original_name, kwargs)
        content_str = ", ".join(
            item.text for item in result.content if isinstance(item, TextContent)
        )
        return ToolResult(output=content_str or "No output returned.")
    except Exception as e:
        return ToolResult(error=f"Error executing tool: {str(e)}")
```

**Sources:** [app/tool/mcp.py:14-35]()

### Transport Mechanisms

OpenManus supports two transport mechanisms for MCP connections:

| Transport | Use Case | Connection Parameters | Implementation |
|-----------|----------|----------------------|----------------|
| **SSE** (Server-Sent Events) | Network-based servers, remote services | `server_url` (e.g., `http://127.0.0.1:8000/sse`) | [app/tool/mcp.py:50-69]() |
| **stdio** | Local processes, subprocess-based servers | `command` (executable path), `args` (command arguments) | [app/tool/mcp.py:71-95]() |

**SSE Transport** uses HTTP-based Server-Sent Events:
- Client connects to HTTP endpoint
- Server streams events over long-lived connection
- Suitable for remote servers, containerized services
- Example: `await mcp_clients.connect_sse("http://localhost:8000/sse", "remote_server")`

**stdio Transport** uses process stdin/stdout:
- Client spawns subprocess with specified command
- Communication via standard input/output pipes
- Suitable for local tools, Python modules
- Example: `await mcp_clients.connect_stdio(sys.executable, ["-m", "app.mcp.server"], "local_server")`

**Sources:** [app/tool/mcp.py:50-95](), [run_mcp.py:28-34]()

### Tool Name Sanitization

When tools are discovered from an MCP server, their names are prefixed and sanitized to prevent conflicts when connecting to multiple servers:

1. **Prefix**: `mcp_{server_id}_{original_name}`
2. **Sanitize**: Replace invalid characters with underscores
3. **Deduplicate**: Remove consecutive underscores
4. **Trim**: Remove leading/trailing underscores
5. **Truncate**: Limit to 64 characters

The sanitization logic at [app/tool/mcp.py:128-145]() ensures tool names are valid Python identifiers:

```python
def _sanitize_tool_name(self, name: str) -> str:
    import re
    sanitized = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    sanitized = re.sub(r"_+", "_", sanitized)
    sanitized = sanitized.strip("_")
    if len(sanitized) > 64:
        sanitized = sanitized[:64]
    return sanitized
```

**Sources:** [app/tool/mcp.py:109-145]()

## Server-Side Implementation

The server-side implementation exposes OpenManus tools via the MCP protocol, allowing external MCP clients to discover and execute local tools.

### MCPServer Class

The `MCPServer` class at [app/mcp/server.py:24-161]() wraps FastMCP to expose OpenManus tools as an MCP server.

**Key attributes:**
- `server: FastMCP` - FastMCP instance handling protocol details
- `tools: Dict[str, BaseTool]` - Registry of available tools

**Default tools registered:**
- `bash` - Execute shell commands ([app/tool/bash.py]())
- `browser` - Web automation ([app/tool/browser_use_tool.py]())
- `editor` - File editing with string replacement ([app/tool/str_replace_editor.py]())
- `terminate` - Signal completion ([app/tool/terminate.py]())

**Key methods:**
- `register_tool(tool, method_name)` - Register a single tool with the server
- `register_all_tools()` - Register all tools in the `tools` dictionary
- `run(transport)` - Start the MCP server
- `cleanup()` - Clean up resources (closes browser context)

**Sources:** [app/mcp/server.py:24-161]()

### Tool Registration Architecture

```mermaid
graph TB
    subgraph MCPServerInit["MCPServer Initialization"]
        ServerClass["MCPServer.__init__()<br/>app.mcp.server:27-35"]
        FastMCPInstance["FastMCP(name='openmanus')<br/>mcp.server.fastmcp"]
        ToolRegistry["self.tools: Dict[str, BaseTool]"]
        
        BashInstance["self.tools['bash'] = Bash()"]
        BrowserInstance["self.tools['browser'] = BrowserUseTool()"]
        EditorInstance["self.tools['editor'] = StrReplaceEditor()"]
        TerminateInstance["self.tools['terminate'] = Terminate()"]
    end
    
    subgraph RegistrationProcess["Tool Registration Process"]
        RegisterMethod["register_tool(tool, method_name)<br/>app.mcp.server:37-76"]
        
        GetToolParam["tool.to_param()<br/>Get function metadata"]
        
        CreateAsyncWrapper["async def tool_method(**kwargs)<br/>line 44"]
        ExecuteTool["result = await tool.execute(**kwargs)<br/>line 46"]
        FormatResult["json.dumps(result.model_dump())<br/>line 52"]
        
        BuildDocstring["_build_docstring(tool_function)<br/>line 78-98"]
        BuildSignature["_build_signature(tool_function)<br/>line 100-136"]
        
        SetMetadata["tool_method.__name__<br/>tool_method.__doc__<br/>tool_method.__signature__"]
        
        RegisterWithFastMCP["self.server.tool()(tool_method)<br/>line 75"]
    end
    
    subgraph RuntimeExecution["Runtime Execution"]
        MCPClient["External MCP Client"]
        FastMCPRouter["FastMCP Protocol Handler"]
        ToolMethodExec["tool_method(**kwargs)"]
        BaseToolExec["BaseTool.execute(**kwargs)"]
        ResultReturn["JSON-formatted ToolResult"]
    end
    
    ServerClass --> FastMCPInstance
    ServerClass --> ToolRegistry
    ServerClass --> BashInstance
    ServerClass --> BrowserInstance
    ServerClass --> EditorInstance
    ServerClass --> TerminateInstance
    
    RegisterMethod --> GetToolParam
    GetToolParam --> CreateAsyncWrapper
    CreateAsyncWrapper --> ExecuteTool
    ExecuteTool --> FormatResult
    
    RegisterMethod --> BuildDocstring
    RegisterMethod --> BuildSignature
    BuildDocstring --> SetMetadata
    BuildSignature --> SetMetadata
    
    SetMetadata --> RegisterWithFastMCP
    
    MCPClient --> FastMCPRouter
    FastMCPRouter --> ToolMethodExec
    ToolMethodExec --> BaseToolExec
    BaseToolExec --> ResultReturn
    ResultReturn --> MCPClient
```

**Sources:** [app/mcp/server.py:27-76](), [app/mcp/server.py:78-136]()

### Tool Registration Details

The `register_tool()` method at [app/mcp/server.py:37-76]() performs several steps to convert a `BaseTool` into an MCP-compatible tool:

1. **Extract Metadata**: Call `tool.to_param()` to get the tool's function schema
2. **Create Async Wrapper**: Define an async function that calls `tool.execute()`
3. **Build Documentation**: Generate docstring from tool description and parameters
4. **Build Signature**: Create Python function signature from JSON Schema parameters
5. **Set Metadata**: Attach `__name__`, `__doc__`, `__signature__` to the wrapper function
6. **Register with FastMCP**: Call `self.server.tool()` decorator to register the tool

The docstring builder at [app/mcp/server.py:78-98]() creates formatted documentation:

```
<description>

Parameters:
    <param_name> (<type>) (required|optional): <description>
    ...
```

The signature builder at [app/mcp/server.py:100-136]() maps JSON Schema types to Python types:

| JSON Schema Type | Python Annotation |
|-----------------|------------------|
| `string` | `str` |
| `integer` | `int` |
| `number` | `float` |
| `boolean` | `bool` |
| `object` | `dict` |
| `array` | `list` |
| (other) | `Any` |

**Sources:** [app/mcp/server.py:37-136]()

### Server Execution

The MCP server can be started in two ways:

1. **Direct execution**: `python -m app.mcp.server --transport stdio`
2. **Module import**: Used by `run_mcp.py` for stdio connections

The `run()` method at [app/mcp/server.py:150-160]() performs startup:

```python
def run(self, transport: str = "stdio") -> None:
    self.register_all_tools()
    atexit.register(lambda: asyncio.run(self.cleanup()))
    logger.info(f"Starting OpenManus server ({transport} mode)")
    self.server.run(transport=transport)
```

The server registers an `atexit` handler to ensure cleanup occurs even on abrupt termination.

**Sources:** [app/mcp/server.py:150-181]()

## MCP Protocol Specification

The MCP protocol defines three core RPC methods for tool interaction:

### Protocol Messages

| Method | Purpose | Request Parameters | Response |
|--------|---------|-------------------|----------|
| `initialize()` | Handshake between client and server | Client capabilities | Server capabilities, protocol version |
| `list_tools()` | Discover available tools | None | `ListToolsResult` with tool metadata |
| `call_tool()` | Execute a tool | `name: str`, `arguments: dict` | `CallToolResult` with content/error |

**Sources:** [app/tool/mcp.py:97-127]()

### initialize() - Connection Handshake

Called immediately after establishing transport connection. Exchanges capabilities between client and server.

```python
# Client side (app/tool/mcp.py:103)
session = ClientSession(read, write)
await session.initialize()
```

The initialization establishes protocol version compatibility and negotiates features supported by both sides.

**Sources:** [app/tool/mcp.py:103]()

### list_tools() - Tool Discovery

Returns metadata for all tools available on the server, including names, descriptions, and parameter schemas.

```python
# Client side (app/tool/mcp.py:104, 147-153)
response = await session.list_tools()
# response.tools is a list of Tool objects with:
# - name: str
# - description: str
# - inputSchema: dict (JSON Schema)
```

The `MCPClients` class calls `list_tools()` during connection to populate its `tool_map`:

```python
for tool in response.tools:
    original_name = tool.name
    tool_name = f"mcp_{server_id}_{original_name}"
    server_tool = MCPClientTool(
        name=tool_name,
        description=tool.description,
        parameters=tool.inputSchema,
        session=session,
        server_id=server_id,
        original_name=original_name,
    )
    self.tool_map[tool_name] = server_tool
```

**Sources:** [app/tool/mcp.py:104](), [app/tool/mcp.py:107-120](), [app/tool/mcp.py:147-153]()

### call_tool() - Remote Procedure Call

Executes a tool on the server with provided arguments and returns the result.

```python
# Client side (app/tool/mcp.py:28)
result = await self.session.call_tool(self.original_name, kwargs)
# result.content is a list of Content objects (TextContent, ImageContent, etc.)
```

The `MCPClientTool.execute()` method extracts text content from the response:

```python
content_str = ", ".join(
    item.text for item in result.content if isinstance(item, TextContent)
)
return ToolResult(output=content_str or "No output returned.")
```

**Sources:** [app/tool/mcp.py:28-32]()

### Protocol Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCPClients<br/>app.tool.mcp"
    participant Session as "ClientSession<br/>mcp.ClientSession"
    participant Transport as "Transport<br/>(SSE/stdio)"
    participant Server as "FastMCP Server<br/>mcp.server.fastmcp"
    participant Tool as "BaseTool<br/>(Bash/Browser/etc)"
    
    Note over Client,Server: Connection Phase
    
    Client->>Transport: Open connection<br/>(HTTP or subprocess)
    Transport-->>Client: read/write streams
    
    Client->>Session: ClientSession(read, write)
    
    Client->>Session: initialize()
    Session->>Transport: JSON-RPC: initialize
    Transport->>Server: initialize request
    Server-->>Transport: server capabilities
    Transport-->>Session: initialize response
    Session-->>Client: initialized
    
    Note over Client,Server: Discovery Phase
    
    Client->>Session: list_tools()
    Session->>Transport: JSON-RPC: tools/list
    Transport->>Server: list_tools request
    Server-->>Transport: ListToolsResult
    Note over Server: tools: [<br/>  {name, description, inputSchema},<br/>  ...<br/>]
    Transport-->>Session: tool list
    Session-->>Client: ListToolsResult
    
    Client->>Client: Create MCPClientTool proxies<br/>for each discovered tool
    
    Note over Client,Server: Execution Phase
    
    Client->>Session: call_tool(name, arguments)
    Session->>Transport: JSON-RPC: tools/call
    Note over Session: {<br/>  method: "tools/call",<br/>  params: {<br/>    name: "bash",<br/>    arguments: {command: "ls"}<br/>  }<br/>}
    Transport->>Server: call_tool request
    Server->>Tool: execute(**arguments)
    Tool-->>Server: ToolResult
    Server-->>Transport: CallToolResult
    Note over Server: {<br/>  content: [<br/>    {type: "text", text: "output"}<br/>  ]<br/>}
    Transport-->>Session: tool result
    Session-->>Client: CallToolResult
    Client->>Client: Extract text from content[]
    Client-->>Client: ToolResult(output=text)
    
    Note over Client,Server: Cleanup Phase
    
    Client->>Session: Close session
    Session->>Transport: Close streams
    Transport-->>Client: Closed
```

**Sources:** [app/tool/mcp.py:50-127]()

## Integration with Agents

Three agent types in OpenManus use MCP tools: `Manus`, `MCPAgent`, and `SandboxManus`.

### MCPAgent - MCP-Focused Agent

The `MCPAgent` at [app/agent/mcp.py:13-186]() is specifically designed for MCP workflows. It features:

**Periodic Tool Refresh**: Every 5 steps, the agent refreshes its tool list to detect server-side changes:

```python
# app/agent/mcp.py:142-149
if self.current_step % self._refresh_tools_interval == 0:
    await self._refresh_tools()
    if not self.mcp_clients.tool_map:
        logger.info("MCP service has shut down, ending interaction")
        self.state = AgentState.FINISHED
        return False
```

**Dynamic Tool Tracking**: Maintains `tool_schemas` dictionary to detect added, removed, or changed tools:

```python
# app/agent/mcp.py:87-132
async def _refresh_tools(self) -> Tuple[List[str], List[str]]:
    response = await self.mcp_clients.list_tools()
    current_tools = {tool.name: tool.inputSchema for tool in response.tools}
    
    current_names = set(current_tools.keys())
    previous_names = set(self.tool_schemas.keys())
    
    added_tools = list(current_names - previous_names)
    removed_tools = list(previous_names - current_names)
    
    if added_tools:
        self.memory.add_message(
            Message.system_message(f"New tools available: {', '.join(added_tools)}")
        )
```

**Automatic Cleanup**: Ensures MCP connections are closed even on errors:

```python
# app/agent/mcp.py:178-185
async def run(self, request: Optional[str] = None) -> str:
    try:
        result = await super().run(request)
        return result
    finally:
        await self.cleanup()
```

**Sources:** [app/agent/mcp.py:13-186]()

### Manus Agent with MCP

The `Manus` agent can optionally connect to MCP servers to augment its already-rich toolset. MCP tools are added alongside local tools:

```python
# app/agent/manus.py (referenced in diagrams)
async def create(cls, ...):
    # Initialize local tools
    tools.add_tools(Bash(), Terminate(), AskHuman(), ...)
    
    # Optionally connect to MCP servers
    if config.mcp_config.servers:
        await agent.connect_mcp_servers()
```

Unlike `MCPAgent`, `Manus` does not perform periodic tool refresh - it treats MCP tools as static once connected.

**Sources:** High-level diagrams, [app/agent/manus.py]()

### MCPAgent Entry Point

The `run_mcp.py` script at [run_mcp.py:1-117]() provides a dedicated entry point for MCP workflows:

```python
# run_mcp.py:91-112
async def run_mcp() -> None:
    args = parse_args()
    runner = MCPRunner()
    
    try:
        await runner.initialize(args.connection, args.server_url)
        
        if args.prompt:
            await runner.run_single_prompt(args.prompt)
        elif args.interactive:
            await runner.run_interactive()
        else:
            await runner.run_default()
    finally:
        await runner.cleanup()
```

**Command-line options:**
- `--connection {stdio,sse}` - Transport type
- `--server-url URL` - SSE endpoint (default: `http://127.0.0.1:8000/sse`)
- `--interactive` - Interactive mode with multiple prompts
- `--prompt TEXT` - Single-shot execution

**Sources:** [run_mcp.py:1-117]()

## Configuration

MCP servers are configured via JSON files. The example at [config/mcp.example.json:1-8]() shows the structure:

```json
{
    "mcpServers": {
      "server1": {
        "type": "sse",
        "url": "http://localhost:8000/sse"
      }
    }
}
```

**Configuration fields:**
- `mcpServers` - Dictionary of server configurations keyed by server ID
- `type` - Transport type: `"sse"` or `"stdio"`
- `url` - HTTP endpoint for SSE connections
- `command` - Executable path for stdio connections (not shown in example)
- `args` - Command arguments for stdio connections (not shown in example)

The configuration is loaded via `config.mcp_config.servers` and used by agents during initialization.

**Sources:** [config/mcp.example.json:1-8](), [run_mcp.py:16]()

## Error Handling and Lifecycle Management

### AsyncExitStack for Resource Cleanup

The `MCPClients` class uses `AsyncExitStack` to ensure proper cleanup of resources:

```python
# app/tool/mcp.py:61-67
exit_stack = AsyncExitStack()
self.exit_stacks[server_id] = exit_stack

streams_context = sse_client(url=server_url)
streams = await exit_stack.enter_async_context(streams_context)
session = await exit_stack.enter_async_context(ClientSession(*streams))
```

When disconnecting, the exit stack handles cleanup automatically:

```python
# app/tool/mcp.py:160-172
exit_stack = self.exit_stacks.get(server_id)
if exit_stack:
    try:
        await exit_stack.aclose()
    except RuntimeError as e:
        if "cancel scope" in str(e).lower():
            logger.warning(f"Cancel scope error during disconnect from {server_id}")
        else:
            raise
```

**Sources:** [app/tool/mcp.py:61-67](), [app/tool/mcp.py:160-172]()

### Tool Execution Error Handling

The `MCPClientTool.execute()` method catches exceptions and returns them as `ToolResult` errors:

```python
# app/tool/mcp.py:21-34
async def execute(self, **kwargs) -> ToolResult:
    if not self.session:
        return ToolResult(error="Not connected to MCP server")
    
    try:
        result = await self.session.call_tool(self.original_name, kwargs)
        # ... process result ...
    except Exception as e:
        return ToolResult(error=f"Error executing tool: {str(e)}")
```

This ensures that MCP tool failures are handled gracefully within the agent's execution loop.

**Sources:** [app/tool/mcp.py:21-34]()

### Server-Side Cleanup

The `MCPServer` registers an `atexit` handler to clean up resources when the server process terminates:

```python
# app/mcp/server.py:138-143, 156
async def cleanup(self) -> None:
    if "browser" in self.tools and hasattr(self.tools["browser"], "cleanup"):
        await self.tools["browser"].cleanup()

def run(self, transport: str = "stdio") -> None:
    atexit.register(lambda: asyncio.run(self.cleanup()))
```

Only the browser tool requires cleanup (to close Playwright browser contexts). Other tools are stateless.

**Sources:** [app/mcp/server.py:138-143](), [app/mcp/server.py:156]()

## Summary

The MCP implementation in OpenManus provides a complete bidirectional tool integration system:

**Client capabilities:**
- Connect to multiple MCP servers simultaneously via SSE or stdio
- Dynamic tool discovery with automatic proxy creation
- Tool name sanitization to prevent conflicts
- Lifecycle management via AsyncExitStack
- Periodic tool refresh (MCPAgent only)

**Server capabilities:**
- Expose local tools (Bash, BrowserUseTool, StrReplaceEditor, Terminate) via MCP
- Automatic metadata generation from BaseTool definitions
- JSON-RPC protocol handling via FastMCP
- Graceful cleanup with atexit handlers

**Protocol support:**
- Standard MCP methods: initialize, list_tools, call_tool
- Both SSE (network) and stdio (subprocess) transports
- JSON Schema parameter validation
- Text and multimodal content responses

This architecture enables OpenManus to both extend its capabilities by connecting to third-party MCP servers and to serve as an MCP tool provider for other clients.

**Sources:** [app/tool/mcp.py:1-195](), [app/mcp/server.py:1-181](), [app/agent/mcp.py:1-186]()

---

