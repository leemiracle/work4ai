<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 3 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/HttpEndpointUtility.cs](MCPForUnity/Editor/Helpers/HttpEndpointUtility.cs)
- [MCPForUnity/Editor/Services/Server/ServerCommandBuilder.cs](MCPForUnity/Editor/Services/Server/ServerCommandBuilder.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs](MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs)
- [MCPForUnity/Editor/Setup/SetupWindowService.cs](MCPForUnity/Editor/Setup/SetupWindowService.cs)
- [MCPForUnity/package.json](MCPForUnity/package.json)
- [Server/README.md](Server/README.md)
- [Server/pyproject.toml](Server/pyproject.toml)
- [Server/src/core/config.py](Server/src/core/config.py)
- [Server/src/main.py](Server/src/main.py)
- [Server/src/transport/models.py](Server/src/transport/models.py)
- [Server/tests/test_core_infrastructure_characterization.py](Server/tests/test_core_infrastructure_characterization.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs.meta)
- [manifest.json](manifest.json)

</details>



This page describes the overall system architecture of MCP for Unity, including the three-tier structure (AI clients, Python server, Unity Editor), component interactions, and key architectural patterns. For detailed information about specific subsystems, see the child pages:

- System overview: [System Overview (#3.1)]()
- Unity-side bridge: [Unity MCP Bridge (#3.2)]()
- Python server implementation: [Python MCP Server (#3.3)]()
- Transport mechanisms: [Transport Layers (#3.4)]()
- Multi-instance routing: [Session and Instance Management (#3.5)]()
- Communication protocols: [Communication Protocol (#3.6)]()

---

## Three-Tier Architecture

MCP for Unity follows a three-tier architecture that bridges AI assistants with the Unity Editor via the Model Context Protocol (MCP).

### Architecture Diagram: System Tiers

```mermaid
graph TB
    subgraph Tier1["Tier1: AI/MCP Clients"]
        Claude["ClaudeDesktopOrCode"]
        Cursor["CursorIDE"]
        VSCode["VSCodeCopilot"]
    end
    
    subgraph Tier2["Tier2: Python MCP Server"]
        MCPServer["main.py"]
        FastMCP["FastMCP"]
        ToolRegistry["register_all_tools"]
        ResourceRegistry["register_all_resources"]
        PluginHub["PluginHub"]
        UnityMiddleware["UnityInstanceMiddleware"]
        CustomToolService["CustomToolService"]
        
        MCPServer --> FastMCP
        FastMCP --> ToolRegistry
        FastMCP --> ResourceRegistry
        MCPServer --> PluginHub
        MCPServer --> UnityMiddleware
        MCPServer --> CustomToolService
    end
    
    subgraph Tier3["Tier3: Unity Editor"]
        EditorWindow["McpToolsSection"]
        WSBridge["WebSocketTransportClient"]
        Dispatcher["TransportCommandDispatcher"]
        Registry["CommandRegistry"]
        
        EditorWindow --> WSBridge
        WSBridge --> Dispatcher
        Dispatcher --> Registry
    end
    
    Claude -->|"stdio/HTTP"| MCPServer
    Cursor -->|"HTTP"| MCPServer
    VSCode -->|"HTTP"| MCPServer
    
    PluginHub -->|"WebSocket"| WSBridge
    CustomToolService -->|"/register-tools"| MCPServer
    
    Dispatcher -->|"MainThreadQueue"| Registry
```

Sources:
- [Server/pyproject.toml:56-59]()
- [MCPForUnity/package.json:1-34]()
- [Server/src/main.py:1-16]()

---

### Tier 1: AI/MCP Clients

AI assistants and development tools that implement the Model Context Protocol. Clients communicate with the Python server using either stdio or HTTP/WebSocket transports [Server/README.md:26-61](). Supported clients include Claude Desktop, Claude Code, Cursor, and VS Code Copilot [Server/README.md:10]().

Sources:
- [Server/README.md:26-61]()

---

### Tier 2: Python MCP Server

The Python server acts as the central hub for all MCP interactions, powered by the `FastMCP` framework [Server/src/main.py:64]().

**Key Components:**
- `FastMCP`: Handles protocol negotiation and tool/resource discovery [Server/src/main.py:64]().
- `PluginHub`: Manages persistent WebSocket connections from Unity Editor instances [Server/src/main.py:12]().
- `UnityInstanceMiddleware`: Routes requests to specific target Unity instances [Server/src/main.py:2-5]().
- `CustomToolService`: Manages project-specific custom tools registered at runtime [Server/src/main.py:13-16]().

Sources:
- [Server/src/main.py:2-16]()
- [Server/src/main.py:64]()

---

### Tier 3: Unity Editor

The Unity package provides the C# bridge running inside the Unity Editor [MCPForUnity/package.json:1-5]().

**Key Components:**
- `WebSocketTransportClient`: Maintains the persistent WebSocket connection back to the server's `PluginHub` [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:20-27]().
- `TransportCommandDispatcher`: Queues background messages for safe execution on the Unity main thread [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:73-78]().

Sources:
- [MCPForUnity/package.json:1-5]()
- [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:20-78]()

---

## Component Interaction Flow

This diagram shows how a typical MCP tool call flows through the system from the AI client to execution within the Unity Editor.

### Architecture Diagram: Tool Call Flow

```mermaid
sequenceDiagram
    participant Client as "AIClient"
    participant Server as "FastMCP"
    participant Preflight as "WaitForEditorReady"
    participant Hub as "PluginHub"
    participant WSClient as "WebSocketTransportClient"
    participant Dispatcher as "TransportCommandDispatcher"
    
    Client->>Server: "tools/call manage_script"
    Server->>Preflight: "wait_for_editor_ready()"
    Preflight->>Hub: "Get mcpforunity://editor/state"
    Hub-->>Preflight: "ready_for_tools: true"
    Server->>Hub: "send_command_for_instance()"
    Hub->>WSClient: "ExecuteCommandMessage"
    WSClient->>Dispatcher: "RunOnMainThreadAsync()"
    Note over Dispatcher: "Executes in EditorApplication.update"
    Dispatcher->>WSClient: "Return Task Result"
    WSClient-->>Hub: "CommandResultMessage"
    Hub-->>Server: "Return MCPResponse"
    Server-->>Client: "MCP Tool Result"
```

Sources:
- [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:73-78]()

---

## Key Architectural Patterns

1. **Readiness and Compilation Safety**: The server utilizes preflight checks on the `mcpforunity://editor/state` resource to ensure Unity is not compiling or importing assets before dispatching tools.
2. **Main Thread Safety**: Network frames received on background threads are routed through `TransportCommandDispatcher` to execute on the Unity main thread via `EditorApplication.update`.
3. **Remote-Hosted Mode & User Isolation**: In HTTP mode, the server supports `--http-remote-hosted` configuration to enable API key validation via `ApiKeyService` and isolate user sessions [Server/src/main.py:6]() [Server/src/core/config.py:42-51]().
4. **Version Synchronization**: Versions are tracked across package manifests and Python project definitions to ensure client-server protocol compatibility [MCPForUnity/package.json:3]() [Server/pyproject.toml:3]().

Sources:
- [Server/src/main.py:6]()
- [Server/src/core/config.py:42-51]()
- [MCPForUnity/package.json:3]()
- [Server/pyproject.toml:3]()

---

For deep technical details on each subsystem, refer to the child pages:
- [System Overview (#3.1)]()
- [Unity MCP Bridge (#3.2)]()
- [Python MCP Server (#3.3)]()
- [Transport Layers (#3.4)]()
- [Session and Instance Management (#3.5)]()
- [Communication Protocol (#3.6)]()

---

