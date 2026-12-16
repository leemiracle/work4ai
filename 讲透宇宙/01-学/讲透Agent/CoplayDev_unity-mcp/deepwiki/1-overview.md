<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta)
- [MCPForUnity/README.md](MCPForUnity/README.md)
- [MCPForUnity/package.json](MCPForUnity/package.json)
- [README.md](README.md)
- [Server/README.md](Server/README.md)
- [Server/pyproject.toml](Server/pyproject.toml)
- [docs/i18n/README-zh.md](docs/i18n/README-zh.md)
- [manifest.json](manifest.json)

</details>



This wiki page introduces MCP for Unity, explaining its purpose as a bidirectional bridge connecting AI assistants to the Unity Editor via the Model Context Protocol (MCP), and providing a high-level technical summary of the system's architecture, components, transport layers, and operational capabilities.

Sources: [README.md:17-17](), [MCPForUnity/package.json:1-34](), [Server/pyproject.toml:1-11]()

---

## What is MCP for Unity?

MCP for Unity is a structured integration bridge that links Large Language Models (LLMs)—such as Claude, Cursor, VS Code Copilot, and Windsurf—directly with the Unity Editor using the Model Context Protocol [README.md:17-17](). It enables natural language instruction execution within game development environments by exposing:

- **47 Managed Tool Entrypoints** for manipulating GameObjects, scripts, materials, scenes, prefabs, VFX, UI Toolkit, Physics, Profiling, and builds [manifest.json:31-204](), [README.md:44-44]()
- **Read-Only Resource URIs** (`mcpforunity://`) for inspecting editor state, project metadata, and scene hierarchies [manifest.json:102-103](), [unity-mcp-skill/SKILL.md:22-28]()
- **Multi-Instance Routing** via `UnityInstanceMiddleware` to target multiple active Unity Editor instances simultaneously [README.md:74-74](), [Server/README.md:122-139]()
- **Cross-Platform Compatibility** across Windows, macOS, and Linux [MCPForUnity/package.json:5-5]()

The system relies on a **three-tier architecture** that translates high-level natural language tokens into structured JSON-RPC messages, processed safely on the Unity Editor main thread via `TransportCommandDispatcher.cs`.

Sources: [README.md:17-17](), [MCPForUnity/package.json:1-34](), [Server/pyproject.toml:1-11]()

---

## Three-Tier Architecture

MCP for Unity bridges the gap between natural language interaction space and concrete C# code entities in the Unity Editor through distinct architectural layers.

### Natural Language to Code Entity Mapping

The following diagram bridges the Natural Language Space to the Unity Code Entity Space, explicitly mapping system entrypoints to their underlying C# implementation classes and routines.

Title: Bridge from Natural Language Space to Code Entity Space
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        UserIntent["'Create a red cube'"]
        AIModel["AI-Model-(Claude/GPT)"]
    end

    subgraph "Python-Server-(mcpforunityserver)"
        FastMCP["FastMCP-Tool-Registry<br/>Server/pyproject.toml:33"]
        ToolHandler["@mcp_for_unity_tool<br/>manage_gameobject"]
    end

    subgraph "Unity-Code-Entity-Space"
        Dispatcher["TransportCommandDispatcher.cs"]
        Registry["CommandRegistry.cs"]
        Handler["ManageGameObject.cs"]
        UnityAPI["UnityEngine.GameObject.CreatePrimitive"]
    end

    UserIntent --> AIModel
    AIModel -->|"MCP-Call"| FastMCP
    FastMCP --> ToolHandler
    ToolHandler -->|"JSON-RPC"| Dispatcher
    Dispatcher --> Registry
    Registry -->|"Dispatch"| Handler
    Handler -->|"Call"| UnityAPI
```
Sources: [Server/pyproject.toml:1-54](), [manifest.json:101-103]()

---

### System Component Interaction

```mermaid
graph TB
    subgraph Tier1["Tier-1:-AI/MCP-Clients"]
        Claude["Claude-Desktop/Code"]
        Cursor["Cursor-IDE"]
        VSCode["VS-Code-Copilot"]
        Windsurf["Windsurf"]
        OtherClients["Other-MCP-Clients"]
    end
    
    subgraph Tier2["Tier-2:-Python-MCP-Server"]
        MCPServer["mcp-for-unity<br/>FastMCP-3.x<br/>Server/pyproject.toml:33"]
        ToolRegistry["Tool-Registry<br/>@mcp_for_unity_tool"]
        ResourceRegistry["Resource-Registry<br/>mcpforunity://-URIs"]
        PluginHub["PluginHub<br/>/hub/plugin-WebSocket"]
        StdioPool["Unity-Connection-Pool<br/>Stdio-mode"]
        Middleware["UnityInstanceMiddleware<br/>Instance-routing"]
    end
    
    subgraph Tier3["Tier-3:-Unity-Editor-Package"]
        EditorWindow["MCPForUnityEditorWindow<br/>Window->MCP-for-Unity"]
        HTTPBridge["HTTPBridge<br/>WebSocket-client"]
        StdioBridgeHost["StdioBridgeHost<br/>TCP-listener-port-6400+"]
        CommandDispatcher["TransportCommandDispatcher<br/>EditorApplication.update"]
        UnityTools["Unity-Tool-Handlers<br/>ManageScript.cs,-ManageGameObject.cs,-etc."]
    end
    
    Claude -->|"MCP-Protocol<br/>stdio/HTTP"| MCPServer
    Cursor -->|"MCP-Protocol<br/>HTTP"| MCPServer
    VSCode -->|"MCP-Protocol<br/>HTTP"| MCPServer
    Windsurf -->|"MCP-Protocol<br/>HTTP"| MCPServer
    OtherClients -->|"MCP-Protocol<br/>stdio/HTTP"| MCPServer
    
    MCPServer --> ToolRegistry
    MCPServer --> ResourceRegistry
    MCPServer --> Middleware
    
    Middleware -->|"Route-to-instance"| PluginHub
    Middleware -->|"Route-to-instance"| StdioPool
    
    PluginHub <-->|"WebSocket-JSON-RPC"| HTTPBridge
    StdioPool <-->|"Framed-TCP<br/>8-byte-header"| StdioBridgeHost
    
    HTTPBridge -->|"Enqueue-PendingCommand"| CommandDispatcher
    StdioBridgeHost -->|"Enqueue-PendingCommand"| CommandDispatcher
    
    CommandDispatcher -->|"Main-thread-execution"| UnityTools
    
    EditorWindow -->|"Manage-server-lifecycle"| MCPServer
```

- **Tier 1 (AI/MCP Clients):** Initiates natural language prompts and translates them into model-context protocol messages over `stdio` or HTTP transports [Server/README.md:20-59]().
- **Tier 2 (Python MCP Server):** `mcpforunityserver` (powered by FastMCP) handles tool/resource registration, session isolation, and client routing [Server/pyproject.toml:30-38](), [Server/README.md:122-139]().
- **Tier 3 (Unity Editor Package):** `com.coplaydev.unity-mcp` receives RPC payloads, schedules execution via `TransportCommandDispatcher` on Unity's main thread update loop, and interacts directly with Unity APIs [MCPForUnity/package.json:2-3]().

Sources: [README.md:17-17](), [Server/pyproject.toml:1-54](), [MCPForUnity/package.json:1-34](), [Server/README.md:122-139]()

---

## Core Components

### Python MCP Server
The server is structured around FastMCP and provides standalone execution binaries via PyPI or source wrappers [Server/pyproject.toml:30-39]():

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `mcp-for-unity` | Primary executable entry point for the MCP server | [Server/pyproject.toml:57-57]() |
| `unity-mcp` | CLI tool for utility management and configuration | [Server/pyproject.toml:58-58]() |
| `FastMCP` | Protocol framework exposing tools and resources to LLMs | [Server/pyproject.toml:33-33]() |
| `PluginHub` | Manages WebSocket connections under HTTP transport mode | [Server/README.md:122-130]() |

Sources: [Server/pyproject.toml:1-54](), [Server/README.md:1-110](), [manifest.json:18-30]()

### Unity Editor Package
The Unity C# implementation provides UI, configuration caching, and command execution facilities:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `MCP for Unity` Window | Editor window interface for setup and diagnostic telemetry | [MCPForUnity/README.md:6-8]() |
| `Unity Bridge` | Background bridge process facilitating transport connectivity | [MCPForUnity/README.md:42-47]() |
| `Auto-Setup` | Automated configuration generator for detected MCP clients | [MCPForUnity/README.md:31-31]() |
| `Script Validation` | Code validation engine ranging from Basic to Strict checks | [MCPForUnity/README.md:75-81]() |

Sources: [MCPForUnity/package.json:1-34](), [README.md:31-43](), [MCPForUnity/README.md:1-97]()

---

## Transport Modes

MCP for Unity communicates using either Stdio or HTTP/WebSocket transport modes:

```mermaid
graph LR
    subgraph Stdio-Mode["Stdio-Mode-(Claude-Desktop)"]
        StdioClient["AI-Client"]
        StdioServer["Python-Server<br/>--transport-stdio"]
        StdioBridge["StdioBridgeHost<br/>TCP-port-6400+"]
    end
    
    subgraph HTTP-Mode["HTTP-Mode-(Cursor,-Windsurf,-etc.)"]
        HTTPClient["AI-Client"]
        HTTPServer["Python-Server<br/>--transport-http"]
        HTTPBridgeClient["HTTPBridge<br/>WebSocket-client"]
    end
    
    StdioClient -->|"stdio-pipes"| StdioServer
    StdioServer <-->|"Framed-TCP"| StdioBridge
    
    HTTPClient -->|"HTTP/SSE"| HTTPServer
    HTTPServer <-->|"WebSocket"| HTTPBridgeClient
```

- **Stdio Transport:** Operates via standard input/output streams, predominantly used by Claude Desktop [Server/README.md:42-59]().
- **HTTP/WebSocket Transport:** Utilizes an HTTP server daemon coupled with WebSocket client connections initiated from the Unity Editor (`HTTPBridge`), supporting multi-client IDEs like Cursor and VS Code [Server/README.md:27-40]().

Sources: [Server/README.md:122-180](), [MCPForUnity/README.md:42-47]()

---

## Tools and Resources Reference

### Tool Categories (47 Total)
Tools are grouped by operational scope to organize state mutations:

| Group | Representative Tools | Description |
|-------|---------------------|-------------|
| **Scene & GameObjects** | `manage_scene`, `manage_gameobject`, `find_gameobjects` | Hierarchy management, instantiation, and spatial queries [manifest.json:101-139]() |
| **Scripts** | `create_script`, `script_apply_edits`, `validate_script` | C# file authoring, AST-aware editing, and compilation validation [manifest.json:41-203]() |
| **Assets & Materials** | `manage_asset`, `manage_material`, `manage_texture` | Asset database CRUD, material configuration, and texture generation [manifest.json:85-158]() |
| **Graphics & UI** | `manage_camera`, `manage_graphics`, `manage_vfx`, `manage_ui` | Render pipelines, volumes, VFX graphs, and UI Toolkit elements [manifest.json:105-171]() |
| **Physics** | `manage_physics` | 3D/2D collider matrices, raycast queries, and joint configurations [manifest.json:121-123]() |
| **Automation** | `batch_execute`, `execute_menu_item`, `run_tests` | Transactional batch commands, menu triggers, and test execution [manifest.json:37-181]() |

Sources: [manifest.json:31-204](), [README.md:44-44]()

### Read-Only Resources (`mcpforunity://`)
Resources provide structured state introspection:
- `mcpforunity://editor/state`: Returns system readiness flags (`ready_for_tools`), play mode state, and active platform [unity-mcp-skill/SKILL.md:23-23]()
- `mcpforunity://project/info`: Exposes package versions, active defines, and configuration metadata [unity-mcp-skill/references/tools-reference.md:28-47]()
- `mcpforunity://instances`: Lists all registered, active Unity Editor instances for multi-instance switching [unity-mcp-skill/references/workflows.md:39-39]()

Sources: [manifest.json:102-103](), [unity-mcp-skill/SKILL.md:22-28]()

---

## Client Configuration Architecture

The C# configuration subsystem automatically detects and configures client config files via dedicated configurator classes.

Title: Configurator Class Hierarchy
```mermaid
graph TD
    Registry["McpClientConfigurator-Registry"]
    
    subgraph ConfigTypes["Configurator-Implementations"]
        JsonConfig["JsonFileMcpConfigurator<br/>(Cursor,-VS-Code,-Windsurf,-Claude-Desktop)"]
        CliConfig["ClaudeCliMcpConfigurator<br/>(Claude-Code)"]
        TomlConfig["CodexMcpConfigurator<br/>(Codex)"]
        OpenClawConfig["OpenClawConfigurator<br/>(~/.openclaw/openclaw.json)"]
    end
    
    Registry --> JsonConfig
    Registry --> CliConfig
    Registry --> TomlConfig
    Registry --> OpenClawConfig
```
Sources: [MCPForUnity/README.md:49-68](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:1-41]()

---

## Multi-Instance Routing

When multiple Unity projects are open simultaneously, the Python server tracks active instances using `UnityInstanceMiddleware` [Server/README.md:122-139]().
- **Instance Identifier Format:** Formatted as `ProjectName@hash` [Server/README.md:138-138]().
- **Targeting:** Users invoke `set_active_instance` to direct subsequent tool calls to a specific editor instance [manifest.json:189-191]().

Sources: [README.md:74-74](), [Server/README.md:122-139](), [manifest.json:189-191]()

---

## System Requirements

- **Unity Editor:** Version 2021.3 LTS through 6.x [MCPForUnity/package.json:6-6](), [README.md:52-52]()
- **Python Runtime:** Version 3.10+ managed via `uv` / `uvx` [Server/pyproject.toml:30-30](), [README.md:52-52]()
- **Operating Systems:** Windows, macOS, and Linux [MCPForUnity/package.json:5-5]()

Sources: [README.md:52-52](), [Server/pyproject.toml:30-30](), [MCPForUnity/package.json:1-34]()

---

