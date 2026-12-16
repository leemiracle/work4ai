<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Model Context Protocol (MCP) · fetched 2026-11-19 -->

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/decisions/0050-python-mcp-v2-client-lifecycle.md](docs/decisions/0050-python-mcp-v2-client-lifecycle.md)
- [dotnet/samples/03-workflows/Declarative/InvokeFoundryToolboxMcp/Program.cs](dotnet/samples/03-workflows/Declarative/InvokeFoundryToolboxMcp/Program.cs)
- [dotnet/samples/03-workflows/Declarative/InvokeMcpTool/Program.cs](dotnet/samples/03-workflows/Declarative/InvokeMcpTool/Program.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/CompatibilitySuppressions.xml](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/CompatibilitySuppressions.xml)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/Microsoft.Agents.AI.Workflows.Declarative.Mcp.csproj](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/Microsoft.Agents.AI.Workflows.Declarative.Mcp.csproj)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/net10.0/PublicAPI.Unshipped.txt](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/net10.0/PublicAPI.Unshipped.txt)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/net472/PublicAPI.Unshipped.txt](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/net472/PublicAPI.Unshipped.txt)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/net8.0/PublicAPI.Unshipped.txt](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/net8.0/PublicAPI.Unshipped.txt)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/net9.0/PublicAPI.Unshipped.txt](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/net9.0/PublicAPI.Unshipped.txt)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/netstandard2.0/PublicAPI.Unshipped.txt](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/PublicAPI/netstandard2.0/PublicAPI.Unshipped.txt)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative/README.md](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative/README.md)
- [dotnet/tests/Microsoft.Agents.AI.Workflows.Declarative.Mcp.UnitTests/DefaultMcpToolHandlerLifetimeTests.cs](dotnet/tests/Microsoft.Agents.AI.Workflows.Declarative.Mcp.UnitTests/DefaultMcpToolHandlerLifetimeTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Workflows.Declarative.Mcp.UnitTests/DefaultMcpToolHandlerTests.cs](dotnet/tests/Microsoft.Agents.AI.Workflows.Declarative.Mcp.UnitTests/DefaultMcpToolHandlerTests.cs)
- [python/packages/core/AGENTS.md](python/packages/core/AGENTS.md)
- [python/packages/core/README.md](python/packages/core/README.md)
- [python/packages/core/agent_framework/_mcp.py](python/packages/core/agent_framework/_mcp.py)
- [python/packages/core/tests/core/mcp_http_helpers.py](python/packages/core/tests/core/mcp_http_helpers.py)
- [python/packages/core/tests/core/test_mcp.py](python/packages/core/tests/core/test_mcp.py)
- [python/packages/core/tests/core/test_mcp_http_auth.py](python/packages/core/tests/core/test_mcp_http_auth.py)
- [python/packages/core/tests/core/test_mcp_observability.py](python/packages/core/tests/core/test_mcp_observability.py)
- [python/packages/foundry_hosting/agent_framework_foundry_hosting/_toolbox.py](python/packages/foundry_hosting/agent_framework_foundry_hosting/_toolbox.py)
- [python/packages/foundry_hosting/tests/test_toolbox.py](python/packages/foundry_hosting/tests/test_toolbox.py)

</details>



## Purpose and Scope
This page explains the integration of the Model Context Protocol (MCP) in the Microsoft Agent Framework `[python/packages/core/agent_framework/_mcp.py:1-218]`. MCP is an open protocol standard that enables AI agents to connect to external tools and data sources in a standardized, interoperable manner. This integration allows agents to dynamically discover, invoke, and interact with remote tools exposed by MCP servers, bridging natural language interaction with structured, function-callable interfaces `[python/packages/core/agent_framework/_mcp.py:397-477]`.

The Agent Framework supports MCP natively across Python and .NET implementations through a layered architecture that includes:
- The `MCPTool` base class and its transport implementations in Python `[python/packages/core/agent_framework/_mcp.py:202-218]`, `[python/packages/core/agent_framework/_mcp.py:776-1061]`.
- The `DefaultMcpToolHandler` in .NET `[dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:33-84]`.
- Dynamic discovery of remote tools and prompts to generate local function-callable representations `[python/packages/core/agent_framework/_mcp.py:647-693]`.
- Integration with the agent skills system and declarative workflows `[dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:25-32]`.

For core tool and function calling concepts, see Function Tools (3.3.1). For hosted AI-executed tools, see Hosted Tools (3.3.3).

Sources:  
[python/packages/core/agent_framework/_mcp.py:1-218](),  
[dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:33-84]()

---

## MCP Architecture Overview

MCP integration is realized primarily through the `MCPTool` family in Python and the `DefaultMcpToolHandler` class in .NET. These components serve as protocol adapters translating between the MCP messaging surface and the framework's internal function invocation model (`FunctionTool`) `[python/packages/core/agent_framework/_mcp.py:397-477]`.

The following diagram bridges conceptual MCP entities in natural language to precise code entities in the codebase:

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Agent["AI Agent"]
        ToolPipeline["Tool Execution Pipeline"]
        Transport["Transport Mechanism"]
        Discovery["Dynamic Tool Discovery"]
        Workflow["Declarative Workflow"]
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        ChatAgent["Agent class"]
        FunctionInvocationLayer["FunctionInvocationLayer class"]
        MCPTool["MCPTool class"]
        MCPStdio["MCPStdioTool class"]
        DefaultMcpHandler["DefaultMcpToolHandler class"]
        FoundryToolbox["FoundryToolbox class"]
        
        ChatAgent --> FunctionInvocationLayer
        FunctionInvocationLayer --> MCPTool
        MCPTool --> MCPStdio
        DefaultMcpHandler --> DefaultMcpHandler
        FoundryToolbox --> MCPStreamableHTTPTool
    end
    
    Agent -.-> ChatAgent
    ToolPipeline -.-> FunctionInvocationLayer
    Transport -.-> MCPTool
    Discovery -.-> MCPTool
    Workflow -.-> DefaultMcpHandler
```

Sources:  
[python/packages/core/agent_framework/_mcp.py:202-218](),  
[dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:33-84]()

---

## Local MCP Tools (Client-Side Execution)

Local MCP tools execute within the client application process, communicating directly with MCP servers. These clients manage connection lifecycle, tool discovery, command execution, and response parsing `[python/packages/core/agent_framework/_mcp.py:397-477]`.

### MCPTool Base Class (Python)

The `MCPTool` class is the primary MCP client integration point in Python `[python/packages/core/agent_framework/_mcp.py:202-218]`. It coordinates:
- Lifecycle management and connection establishment via `__aenter__` and `__aexit__` async context managers `[python/packages/core/agent_framework/_mcp.py:397-430]`.
- Discovery of remote tools and prompts `[python/packages/core/agent_framework/_mcp.py:647-693]`.
- Mapping remote MCP tools to local `FunctionTool` instances `[python/packages/core/agent_framework/_mcp.py:431-477]`.
- Schema-validated argument execution and result parsing into framework `Content` items `[python/packages/core/agent_framework/_mcp.py:108-128]`, `[python/packages/core/agent_framework/_mcp.py:737-773]`.

**Data Flow: MCP Tool Discovery and Execution**

```mermaid
sequenceDiagram
    participant Agent as "Agent/ChatClient"
    participant MCP as "MCPTool instance"
    participant Session as "ClientSession"
    participant Server as "External MCP Server"
    
    Note over Agent, Server: Initialization & Tool Discovery
    Agent->>MCP: "__aenter__() - context enter"
    MCP->>MCP: "connect()"
    MCP->>Session: "list_tools()"
    Session->>Server: "tools/list"
    Server-->>Session: "ListToolsResult"
    MCP->>MCP: "_normalize_mcp_name()"
    MCP->>MCP: "create FunctionTool"
    
    Note over Agent, Server: Tool Call Execution
    Agent->>MCP: "invoke(tool_name, arguments)"
    MCP->>MCP: "_ensure_connected()"
    MCP->>Session: "call_tool(tool_name, arguments)"
    Session->>Server: "tools/call"
    Server-->>Session: "CallToolResult"
    MCP->>MCP: "_parse_contents_from_mcp_tool_result()"
    MCP-->>Agent: "list[Content]"
```

Sources:  
[python/packages/core/agent_framework/_mcp.py:108-128](),  
[python/packages/core/agent_framework/_mcp.py:202-218](),  
[python/packages/core/agent_framework/_mcp.py:397-477](),  
[python/packages/core/agent_framework/_mcp.py:647-693](),  
[python/packages/core/agent_framework/_mcp.py:737-773]()

---

## Transport Protocols (Python)

The framework provides specialized transport classes under `MCPTool` to support different communication layers `[python/packages/core/agent_framework/_mcp.py:776-1061]`:

| Class | Transport Method | Key Parameters | Protocol Description |
| :--- | :--- | :--- | :--- |
| `MCPStdioTool` | Subprocess stdio | `command`, `args`, `env` | Spawns a subprocess and communicates via stdin/stdout JSON-RPC streams. |
| `MCPStreamableHTTPTool` | HTTP/SSE | `url`, `http_client`, `header_provider` | Utilizes HTTP POST requests with Server-Sent Events for streaming updates. |
| `MCPWebsocketTool` | WebSocket | `url` | Maintains a bidirectional WebSocket connection for persistent command transmission. |

Sources:  
[python/packages/core/agent_framework/_mcp.py:776-1061](),  
[python/packages/core/tests/core/test_mcp.py:31-36]()

---

## Dynamic Tool Discovery

MCP enables dynamic discovery of remote tools, which the framework loads as callable local tools `[python/packages/core/agent_framework/_mcp.py:647-693]`:
- Upon connection or invocation of discovery, `list_tools()` is called on the active `ClientSession` `[python/packages/core/agent_framework/_mcp.py:647-693]`.
- Tool identifiers are normalized using `_normalize_mcp_name` to conform to schema requirements `[python/packages/core/tests/core/test_mcp.py:55-55]`.
- Optional namespace prefixes prevent collisions when multiple servers are connected.

**Dynamic Tool Discovery Flow:**

```mermaid
flowchart TB
    MCPTool["MCPTool instance"] -->|list_tools()| Session["ClientSession"]
    Session -->|Tools List JSON| Server["External MCP Server"]
    Server -->|Raw Tool Names| MCPTool
    MCPTool -->|Normalize and Prefix| NamedTools["Named FunctionTools"]
    NamedTools --> Agent["Agent/ChatClient Tool Map"]
```

Sources:  
[python/packages/core/agent_framework/_mcp.py:647-693](),  
[python/packages/core/tests/core/test_mcp.py:55-55]()

---

## Content and Message Handling

MCP tool execution results can contain structured content and text blocks simultaneously. The framework implements `MCPToolResultContentMode` to control how results are formatted for the model `[python/packages/core/agent_framework/_mcp.py:185-188]`:
- `structured_first`: Uses structured content when present, falling back to text blocks.
- `content_first`: Prioritizes text content over structured blocks.
- `content_only`: Ignores structured content entirely.
- `structured_only`: Ignores text content entirely.
- `both`: Appends serialized structured content after standard text content blocks.

Sources:  
[python/packages/core/agent_framework/_mcp.py:185-188]()

---

## Reconnection and Resilience

Before sending remote commands, `MCPTool` validates connection health via `_ensure_connected` `[python/packages/core/agent_framework/_mcp.py:709-735]`. If a session has dropped or become stale, the underlying transport automatically re-establishes the connection and re-initializes protocol state.

Sources:  
[python/packages/core/agent_framework/_mcp.py:709-735]()

---

## Foundry Toolbox Integration (Python)

The Azure AI Foundry integration provides `FoundryToolbox`, extending `MCPStreamableHTTPTool` `[python/packages/foundry_hosting/agent_framework_foundry_hosting/_toolbox.py:16-24]`:
- Resolves endpoints dynamically using `TOOLBOX_ENDPOINT` or constructs them from `FOUNDRY_PROJECT_ENDPOINT` and `TOOLBOX_NAME` `[python/packages/foundry_hosting/agent_framework_foundry_hosting/_toolbox.py:76-95]`.
- Authenticates requests through `_ToolboxAuth`, injecting fresh Azure Bearer tokens from token credentials per request `[python/packages/foundry_hosting/agent_framework_foundry_hosting/_toolbox.py:112-160]`.

**Natural Language to Python Foundry Architecture:**

```mermaid
graph TB
    subgraph NaturalLanguageSpaceFoundry ["Natural Language Space"]
        FoundryAgent["Foundry Hosted Agent"]
        ToolboxService["Azure AI Toolbox"]
    end
    
    subgraph CodeEntitySpaceFoundry ["Code Entity Space"]
        ToolboxClass["FoundryToolbox class"]
        BaseTool["MCPStreamableHTTPTool class"]
        AuthHandler["_ToolboxAuth class"]
        
        FoundryAgent --> ToolboxClass
        ToolboxClass --> BaseTool
        ToolboxClass --> AuthHandler
    end
    
    FoundryAgent -.-> ToolboxClass
    ToolboxService -.-> AuthHandler
```

Sources:  
[python/packages/foundry_hosting/agent_framework_foundry_hosting/_toolbox.py:16-24](),  
[python/packages/foundry_hosting/agent_framework_foundry_hosting/_toolbox.py:76-95](),  
[python/packages/foundry_hosting/agent_framework_foundry_hosting/_toolbox.py:112-160]()

---

## Declarative Workflow Integration (.NET)

The .NET declarative workflow engine incorporates MCP support via dedicated handlers:
- `DefaultMcpToolHandler`: Manages underlying `McpClient` connection creation, execution, and cleanup per invocation, exposing remote capabilities via Microsoft.Extensions.AI abstractions `[dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:33-84]`.

**Natural Language to .NET Workflow MCP Architecture:**

```mermaid
graph TB
    subgraph NaturalLanguageSpaceDotNet ["Natural Language Space"]
        WorkflowRun["Declarative Workflow Run"]
        RemoteMCP["Remote MCP Server"]
    end
    
    subgraph CodeEntitySpaceDotNet ["Code Entity Space"]
        Handler["DefaultMcpToolHandler class"]
        Client["McpClient instance"]
        
        WorkflowRun --> Handler
        Handler --> Client
    end
    
    WorkflowRun -.-> Handler
    RemoteMCP -.-> Client
```

Sources:  
[dotnet/src/Microsoft.Agents.AI.Workflows.Declarative.Mcp/DefaultMcpToolHandler.cs:33-84]()

---

