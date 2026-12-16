# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta)
- [MCPForUnity/Editor/Dependencies/DependencyManager.cs](MCPForUnity/Editor/Dependencies/DependencyManager.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/IPlatformDetector.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/IPlatformDetector.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs)
- [MCPForUnity/Editor/Windows/MCPSetupWindow.cs](MCPForUnity/Editor/Windows/MCPSetupWindow.cs)
- [MCPForUnity/Editor/Windows/MCPSetupWindow.uxml](MCPForUnity/Editor/Windows/MCPSetupWindow.uxml)
- [MCPForUnity/README.md](MCPForUnity/README.md)
- [README.md](README.md)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs.meta)
- [docs/i18n/README-zh.md](docs/i18n/README-zh.md)
- [website/docs/getting-started/install.md](website/docs/getting-started/install.md)
- [website/docs/guides/troubleshooting.md](website/docs/guides/troubleshooting.md)

</details>



This page guides new users through the initial setup, configuration, and basic usage of MCP for Unity. It connects AI assistants like Claude, Cursor, and VS Code directly to the Unity Editor using the Model Context Protocol [README.md:17-18](). 

For comprehensive details on each step, refer to the child pages:
- Installation: [Installation](#2.1)
- Unity Editor Configuration: [Unity Editor Configuration](#2.2)
- Client Configuration: [Client Configuration](#2.3)
- Multi-Instance Setup: [Multi-Instance Setup](#2.4)
- Quick Start Workflow: [Quick Start Workflow](#2.5)

Sources: [README.md:17-18](), [README.md:52-58]()

---

## Getting Started Architecture

The following diagram maps the high-level onboarding flow from natural language requests to the underlying Unity and Python code entities.

### Setup and Initialization Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        A["1. Install Package & Dependencies<br/>(Unity Package Manager & uv)"]
        B["2. Configure Editor & Start Server<br/>(MCPSetupWindow & ServerManagementService)"]
        C["3. Configure MCP Clients<br/>(McpClientConfiguratorBase)"]
        D["4. Execute Prompts & Workflows<br/>(Quick Start Workflow)"]
    end
    
    subgraph "Code Entity Space: Unity Editor"
        SetupWin["MCPSetupWindow.cs"]
        DepMgr["DependencyManager.cs"]
        ConfigBase["McpClientConfiguratorBase.cs"]
        OpenClawCfg["OpenClawConfigurator.cs"]
    end
    
    subgraph "Code Entity Space: Python Server"
        UvxCmd["mcp-for-unity CLI"]
        FastMCP["main.py"]
    end
    
    subgraph "Code Entity Space: Clients"
        ClientJson["openclaw.json / mcp.json"]
    end
    
    A --> SetupWin
    SetupWin --> DepMgr
    B --> UvxCmd
    UvxCmd --> FastMCP
    C --> ConfigBase
    ConfigBase --> OpenClawCfg
    OpenClawCfg --> ClientJson
    D --> FastMCP
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

**Analysis**: Onboarding begins in the Unity Editor via `MCPSetupWindow.cs`, which checks system dependencies using `DependencyManager.cs` [MCPForUnity/Editor/Windows/MCPSetupWindow.cs:53-59](), [MCPForUnity/Editor/Dependencies/DependencyManager.cs:46-80](). Client configuration is handled by subclasses of `McpClientConfiguratorBase` such as `OpenClawConfigurator.cs` [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:18-33](), modifying local configuration files [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:35-41]().

Sources: [MCPForUnity/Editor/Windows/MCPSetupWindow.cs:53-59](), [MCPForUnity/Editor/Dependencies/DependencyManager.cs:46-80](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:18-41]()

---

## 2.1. Installation

The installation process integrates the Unity package into your project and prepares the Python environment via `uv` [README.md:52-55](). Prerequisites include Unity 2021.3 LTS or newer, Python 3.10+, and the `uv` package manager [README.md:52](). 

For detailed prerequisites, PyPI installation, Git URL setup, and local development configurations, see [Installation](#2.1).

Sources: [README.md:52-55](), [website/docs/getting-started/install.md:13-46]()

---

## 2.2. Unity Editor Configuration

Once installed, the Unity Editor hosts the control window (`Window > MCP for Unity`) where you can monitor server status, manage transport bridges, and verify communication [MCPForUnity/README.md:5-8](). The setup wizard (`MCPSetupWindow`) automatically verifies system requirements like Python and `uv` [MCPForUnity/Editor/Windows/MCPSetupWindow.cs:53-59]().

For instructions on configuring the Editor window, launching the server, and verifying bridge connectivity, see [Unity Editor Configuration](#2.2).

Sources: [MCPForUnity/README.md:5-46](), [MCPForUnity/Editor/Windows/MCPSetupWindow.cs:53-59]()

---

## 2.3. Client Configuration

MCP clients (such as Claude Desktop, Cursor, VS Code, and OpenClaw) require configuration to communicate with the Unity Editor bridge [README.md:17](). The configurator classes (e.g., `OpenClawConfigurator` [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:18-19]()) automate writing JSON configuration files [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:107-128](), or provide manual snippets for integration [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:133-157]().

For a complete walkthrough of auto-configuration and manual setup across supported clients, see [Client Configuration](#2.3).

Sources: [README.md:17](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:18-19](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:107-157]()

---

## 2.4. Multi-Instance Setup

When working with multiple Unity Editor instances simultaneously, MCP for Unity supports instance discovery and routing [README.md:74](). Assistants can query available editor instances and route commands to a specific workspace using instance identifiers.

To learn how to work with multiple editors, discover instances, and target specific projects, see [Multi-Instance Setup](#2.4).

Sources: [README.md:74](), [docs/i18n/README-zh.md:117-124]()

---

## 2.5. Quick Start Workflow

After completing setup and verification, you can prompt your AI assistant to author scenes, manage GameObjects, and edit scripts [README.md:17](). 

For an end-to-end example demonstrating how to create a simple Unity scene using MCP tools, see [Quick Start Workflow](#2.5).

Sources: [README.md:17](), [README.md:57-58]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Dependencies/DependencyManager.cs](MCPForUnity/Editor/Dependencies/DependencyManager.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/IPlatformDetector.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/IPlatformDetector.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/LinuxPlatformDetector.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/LinuxPlatformDetector.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/MacOSPlatformDetector.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/MacOSPlatformDetector.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/WindowsPlatformDetector.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/WindowsPlatformDetector.cs)
- [MCPForUnity/Editor/Helpers/ExecPath.cs](MCPForUnity/Editor/Helpers/ExecPath.cs)
- [MCPForUnity/Editor/Services/IPathResolverService.cs](MCPForUnity/Editor/Services/IPathResolverService.cs)
- [MCPForUnity/Editor/Services/PathResolverService.cs](MCPForUnity/Editor/Services/PathResolverService.cs)
- [MCPForUnity/Editor/Windows/MCPSetupWindow.cs](MCPForUnity/Editor/Windows/MCPSetupWindow.cs)
- [MCPForUnity/Editor/Windows/MCPSetupWindow.uxml](MCPForUnity/Editor/Windows/MCPSetupWindow.uxml)
- [MCPForUnity/package.json](MCPForUnity/package.json)
- [Server/README.md](Server/README.md)
- [Server/pyproject.toml](Server/pyproject.toml)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs.meta)
- [manifest.json](manifest.json)
- [website/docs/getting-started/install.md](website/docs/getting-started/install.md)
- [website/docs/guides/troubleshooting.md](website/docs/guides/troubleshooting.md)

</details>



This page covers the installation process for both the Unity Editor package and the Python MCP server (`mcpforunityserver`), including prerequisites, PyPI installation via `uv`, Docker usage, and local development setups. For initial configuration after installation, see [Unity Editor Configuration](#2.2) and [Client Configuration](#2.3).

---

## Overview

MCP for Unity consists of two separately installed components that must work in tandem:

1. **Unity Editor Package** (`com.coplaydev.unity-mcp`) — A Unity package that provides the editor window, transport layer, and command handlers [MCPForUnity/package.json:1-5]().
2. **Python MCP Server** (`mcpforunityserver`) — A FastMCP-based server that exposes Unity tools to AI clients [Server/pyproject.toml:1-4]().

Both components must be installed for the system to function. The Unity package communicates with the Python server, which in turn communicates with external AI clients via the Model Context Protocol.

Sources: [MCPForUnity/package.json:1-5](), [Server/pyproject.toml:1-4]()

---

## Prerequisites

| Component | Requirement | Verification Command | Installation Guide |
| :--- | :--- | :--- | :--- |
| Unity Editor | 2021.3 LTS or newer [MCPForUnity/package.json:6]() | Check in Unity Hub | [Download Unity](https://unity.com/download) |
| Python | 3.10 or newer [Server/pyproject.toml:30]() | `python --version` | [python.org](https://www.python.org) |
| uv | Latest version | `uv --version` | [Install uv](https://docs.astral.sh/uv/getting-started/installation/) |
| Git | Optional (needed for Git URL installs) | `git --version` | [Git Downloads](https://git-scm.com/downloads) |

**Optional:**
* **Docker** (for containerized server deployment) — `docker --version`

Sources: [MCPForUnity/package.json:6](), [Server/pyproject.toml:30](), [Server/README.md:16](), [MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs:73-78]()

---

## Installation Workflow

The installation process follows a dual-path workflow to configure both the Unity side and the Python server side.

Title: "Installation Workflow Diagram"
```mermaid
graph TB
    Start["Start Installation"] --> ChooseUnity["Choose Unity Install Method"]
    
    subgraph UnityPackageInstallation["Unity Package Installation"]
        ChooseUnity --> GitURL["Git URL"]
        ChooseUnity --> AssetStore["Asset Store"]
        ChooseUnity --> OpenUPM["OpenUPM"]
        
        GitURL --> UnityInstalled["Unity Package Installed"]
        AssetStore --> UnityInstalled
        OpenUPM --> UnityInstalled
    end
    
    subgraph ServerInstallation["Python Server Installation"]
        UnityInstalled --> ChooseServer["Choose Server Method"]
        ChooseServer --> PyPI["PyPI via uvx"]
        ChooseServer --> Docker["Docker Image"]
        ChooseServer --> GitHub["GitHub Source"]
        ChooseServer --> LocalDev["Local Development"]
        
        PyPI --> ServerInstalled["Server Installed"]
        Docker --> ServerInstalled
        GitHub --> ServerInstalled
        LocalDev --> ServerInstalled
    end
    
    ServerInstalled --> Verify["Run Dependency Check"]
    Verify --> Configure["Configure MCP Clients"]
    Configure --> Done["Ready"]

    classDef code font-family:monospace;
    UnityInstalled:::code
    ServerInstalled:::code
    GitURL:::code
    PyPI:::code
```

Sources: [Server/README.md:20-113](), [MCPForUnity/package.json:1-34](), [website/docs/getting-started/install.md:11-55]()

---

## Unity Package Installation

### Method 1: Unity Package Manager (Git URL) - Recommended

This method installs directly from the GitHub repository using Unity's built-in Package Manager. It requires `git` on your system PATH [website/docs/getting-started/install.md:19-21]().

**Steps:**
1. Open the Unity Editor [website/docs/getting-started/install.md:23]()
2. Navigate to `Window > Package Manager` [website/docs/getting-started/install.md:23]()
3. Click the `+` button in the top-left corner and select `Add package from git URL...` [website/docs/getting-started/install.md:23]()
4. Enter one of the following URLs:
   - **Stable Release (`main` branch):** `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main` [website/docs/getting-started/install.md:26]()
   - **Latest Beta (`beta` branch):** `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#beta` [website/docs/getting-started/install.md:32]()

Sources: [website/docs/getting-started/install.md:19-34]()

### Method 2: Unity Asset Store and OpenUPM

Alternatively, you can import the package via the Unity Asset Store or install it through OpenUPM [website/docs/getting-started/install.md:35-45]():
```bash
openupm add com.coplaydev.unity-mcp
```

Sources: [website/docs/getting-started/install.md:35-45]()

---

## Python Server Installation

### Method 1: PyPI via `uvx` - Recommended

The Python server (`mcpforunityserver`) can be run directly from PyPI using `uvx` [Server/README.md:22-30]().

**Run Server (HTTP Mode):**
```bash
uvx --from mcpforunityserver mcp-for-unity --transport http --http-url http://localhost:8080
```

**Run Server (stdio Mode):**
```bash
uvx --from mcpforunityserver mcp-for-unity --transport stdio
```

The package defines entry points in `pyproject.toml`:
* `mcp-for-unity = "main:main"` [Server/pyproject.toml:57]()
* `unity-mcp = "cli.main:main"` [Server/pyproject.toml:58]()

Sources: [Server/README.md:22-61](), [Server/pyproject.toml:56-59]()

### Method 2: Docker Container

Docker provides a containerized deployment option for remote or isolated environments [Server/README.md:84-99]().

**Using Pre-built Image:**
```bash
docker run -p 8080:8080 msanatan/mcp-for-unity-server:latest --transport http --http-url http://0.0.0.0:8080
```

**Building Locally:**
```bash
cd Server
docker build -t unity-mcp-server .
docker run -p 8080:8080 unity-mcp-server --transport http --http-url http://0.0.0.0:8080
```

Sources: [Server/README.md:84-99]()

### Method 3: Local Development Setup

For contributors modifying the server source code [Server/README.md:101-113]():

```bash
git clone https://github.com/CoplayDev/unity-mcp.git
cd unity-mcp/Server
uv run src/main.py --transport stdio
```

Sources: [Server/README.md:101-113]()

---

## Installation Mechanics and Code Entity Architecture

The following diagram maps the installation concepts to their concrete code entities and validation modules within the codebase.

Title: "Installation Code Entity Architecture"
```mermaid
graph TD
    subgraph UnityEditorSpace["Unity Editor Space"]
        DependencyManager["DependencyManager.CheckAllDependencies()"] --> PlatformDetectors["IPlatformDetector implementations"]
        PlatformDetectors --> MacOSDetector["MacOSPlatformDetector"]
        PlatformDetectors --> WindowsDetector["WindowsPlatformDetector"]
        PlatformDetectors --> LinuxDetector["LinuxPlatformDetector"]
        MacOSDetector --> ExecPathRun["ExecPath.TryRun()"]
        DependencyManager --> MCPSetupWindow["MCPSetupWindow (EditorWindow)"]
    end

    subgraph PythonServerSpace["Python Server Space"]
        PyProject["pyproject.toml"] --> EntryPoint["main:main"]
        PyProject --> CLIEntryPoint["cli.main:main"]
        EntryPoint --> FastMCPServer["FastMCP Server Instance"]
    end

    MCPSetupWindow -.->|"Validates uv/python"| ExecPathRun

    classDef code font-family:monospace;
    DependencyManager:::code
    MacOSPlatformDetector:::code
    MCPSetupWindow:::code
    EntryPoint:::code
```

Sources: [MCPForUnity/Editor/Dependencies/DependencyManager.cs:46-80](), [MCPForUnity/Editor/Dependencies/PlatformDetectors/MacOSPlatformDetector.cs:15-20](), [MCPForUnity/Editor/Windows/MCPSetupWindow.cs:19-20](), [Server/pyproject.toml:56-59]()

---

## Version Synchronization

The project maintains version synchronization across its distribution channels:

| Component | File Path | Version |
| :--- | :--- | :--- |
| Unity Package | [MCPForUnity/package.json:3]() | `10.2.1-beta.6` |
| Python Server | [Server/pyproject.toml:3]() | `10.2.0` |
| Manifest Bundle | [manifest.json:4]() | `10.2.0` |

Sources: [MCPForUnity/package.json:3](), [Server/pyproject.toml:3](), [manifest.json:4]()

---

## Dependency Reference

### Unity Package Dependencies
The Unity package declares required assembly dependencies and modules in its package descriptor:

| Dependency | Purpose |
| :--- | :--- |
| `com.unity.nuget.newtonsoft-json` | JSON serialization for protocol messages [MCPForUnity/package.json:17]() |
| `com.unity.modules.physics` | Required for `manage_physics` tool [MCPForUnity/package.json:12]() |
| `com.unity.modules.uielements` | Required for `manage_ui` tool [MCPForUnity/package.json:14]() |
| `com.unity.test-framework` | Required for `run_tests` tool [MCPForUnity/package.json:18]() |

Sources: [MCPForUnity/package.json:9-19]()

### Python Server Dependencies
The Python server relies on FastMCP and supporting ASGI packages:

| Package | Version Constraint | Purpose |
| :--- | :--- | :--- |
| `fastmcp` | `>=3.0.2,<4` | MCP framework abstraction [Server/pyproject.toml:33]() |
| `fastapi` | `>=0.104.0` | HTTP transport layer [Server/pyproject.toml:37]() |
| `uvicorn` | `>=0.35.0` | ASGI server execution [Server/pyproject.toml:38]() |
| `pydantic` | `>=2.12.5` | Data validation schemas [Server/pyproject.toml:35]() |

Sources: [Server/pyproject.toml:31-40]()

---

# Page: Unity Editor Configuration

# Unity Editor Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/ClineConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/ClineConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/ClineConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/ClineConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/CopilotCliConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/CopilotCliConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/KiloCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/KiloCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs](MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs)
- [MCPForUnity/Editor/Constants/AuthConstants.cs](MCPForUnity/Editor/Constants/AuthConstants.cs)
- [MCPForUnity/Editor/Constants/AuthConstants.cs.meta](MCPForUnity/Editor/Constants/AuthConstants.cs.meta)
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs](MCPForUnity/Editor/Constants/EditorPrefKeys.cs)
- [MCPForUnity/Editor/Helpers/AssetPathUtility.cs](MCPForUnity/Editor/Helpers/AssetPathUtility.cs)
- [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs](MCPForUnity/Editor/Helpers/CodexConfigHelper.cs)
- [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs](MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs)
- [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs](MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs)
- [MCPForUnity/Editor/Models/McpClient.cs](MCPForUnity/Editor/Models/McpClient.cs)
- [MCPForUnity/Editor/Models/McpStatus.cs](MCPForUnity/Editor/Models/McpStatus.cs)
- [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs](MCPForUnity/Editor/Services/HttpAutoStartHandler.cs)
- [MCPForUnity/Editor/Services/IServerManagementService.cs](MCPForUnity/Editor/Services/IServerManagementService.cs)
- [MCPForUnity/Editor/Services/ServerManagementService.cs](MCPForUnity/Editor/Services/ServerManagementService.cs)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml)
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs](MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs)
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs](MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs)
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.uxml](MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.uxml)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs)
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs](MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/ClientConfigFormatTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/ClientConfigFormatTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/ClientConfigFormatTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/ClientConfigFormatTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs)

</details>



## Purpose and Scope

This page explains how to configure the Unity Editor window for MCP for Unity, select transport protocols, manage the server and session lifecycle, and verify bridge connections. For installing the Unity package and Python server, refer to **Installation (2.1)**; for configuring external MCP clients, refer to **Client Configuration (2.3)**.

Sources:
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:22-118]()

---

## Opening the Editor Window

The MCP for Unity editor window is accessible via Unity's menu bar:

**Menu Path:** `Window > MCP for Unity`

**Keyboard Shortcut:**
- macOS: `Cmd+Shift+M`
- Windows/Linux: `Ctrl+Shift+M`

The window is implemented by `MCPForUnityEditorWindow` [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:24-24]() and uses Unity's UI Toolkit (UXML/USS) for layout. On first open, `CreateGUI()` [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:147-147]() loads the UXML template (`MCPForUnityEditorWindow.uxml`) and associates the primary and component style sheets.

### Editor Window Initialization & Component Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User opens Unity Editor Window"]
        WindowSetup["Initialize Window UI & Tabs"]
        SectionControllers["Instantiate Section Controllers"]
    end

    subgraph "Code Entity Space"
        ShowWindow["MCPForUnityEditorWindow.ShowWindow()<br/>[MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:80-118]"]
        CreateGUI["MCPForUnityEditorWindow.CreateGUI()<br/>[MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:147-189]"]
        ConnSec["McpConnectionSection<br/>[MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:20-82]"]
        ClientSec["McpClientConfigSection<br/>[MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:24-80]"]
        AdvSec["McpAdvancedSection<br/>[MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:17-62]"]
    end

    UserAction --> ShowWindow
    ShowWindow --> CreateGUI
    CreateGUI --> WindowSetup
    WindowSetup --> SectionControllers
    SectionControllers --> ConnSec
    SectionControllers --> ClientSec
    SectionControllers --> AdvSec

    classDef ns fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef ce fill:#e6f2ff,stroke:#333,stroke-width:1px;
    class UserAction,WindowSetup,SectionControllers ns;
    class ShowWindow,CreateGUI,ConnSec,ClientSec,AdvSec ce;
```

Sources:
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:24-189]()

---

## Window Structure and Tabs

The editor window organizes functionality into several tabbed panels, each managed by a dedicated controller class:

| Tab | Controller Class | Purpose |
|-----|------------------|---------|
| **Clients** | `McpConnectionSection`<br/>`McpClientConfigSection` | Transport selection, server control, connection status, client dropdown configuration [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:20-22](), [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:20-24]() |
| **Validation** | `McpValidationSection` | Script validation level and Roslyn setup |
| **Advanced** | `McpAdvancedSection` | Path overrides (`UvxPathOverride`, `GitUrlOverride`), dev mode, security flags [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:13-17]() |
| **Tools** | `McpToolsSection` | Tool enablement and visibility filtering |
| **Resources** | `McpResourcesSection` | Resource URI discovery and enablement |
| **Asset Gen** | `McpAssetGenSection` | AI Asset Generation configuration (Models, Images, Audio) |

Active panel states persist via `EditorPrefs` using `EditorPrefKeys.EditorWindowActivePanel` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:49-49]().

Sources:
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:26-51]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:49-49]()

---

## Transport Protocol Selection

MCP for Unity supports three transport configurations, selectable via the **Transport** dropdown (`transportDropdown`) in `McpConnectionSection` [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:23-31]():

| Transport Mode | Use Case | Server Launch | Connection Mechanism |
|----------------|----------|---------------|----------------------|
| **HTTP Local** | Default for most clients | Unity starts background server via `uvx` | Unity bridge connects as WebSocket client to local HTTP endpoint [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:25-25]() |
| **HTTP Remote** | Remote-hosted MCP server | External server (user-managed) | Unity bridge connects via WebSocket to remote URL with API key authentication [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:26-26]() |
| **Stdio** | Claude Desktop only | Python server auto-launched by client via `uvx` | Unity bridge listens on TCP port (`UnitySocketPort`) for framed JSON-RPC messages [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:27-27]() |

The selection updates `EditorPrefKeys.UseHttpTransport` and `EditorPrefKeys.HttpTransportScope` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:9-10]().

### Transport & Connection Setup Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        SelectTransport["User changes Transport dropdown"]
        SavePrefs["Store Transport Scope & Protocol Flags"]
        RefreshUI["Refresh Connection and URL Fields"]
    end

    subgraph "Code Entity Space"
        TransportEnum["TransportProtocol Enum<br/>[MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:23-28]"]
        CachePrefs["EditorConfigurationCache.Instance<br/>[MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:128-151]"]
        UpdateUrl["HttpEndpointUtility.GetBaseUrl()<br/>[MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:161-161]"]
        ServerService["ServerManagementService<br/>[MCPForUnity/Editor/Services/ServerManagementService.cs:17-18]"]
    end

    SelectTransport --> TransportEnum
    TransportEnum --> SavePrefs
    SavePrefs --> CachePrefs
    CachePrefs --> RefreshUI
    RefreshUI --> UpdateUrl
    UpdateUrl --> ServerService

    classDef ns fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef ce fill:#e6f2ff,stroke:#333,stroke-width:1px;
    class SelectTransport,SavePrefs,RefreshUI ns;
    class TransportEnum,CachePrefs,UpdateUrl,ServerService ce;
```

Sources:
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:23-151]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:9-10]()

---

## Starting the Local HTTP Server

For **HTTP Local** transport, Unity can launch and manage the Python MCP server process via `ServerManagementService` [MCPForUnity/Editor/Services/ServerManagementService.cs:17-18]().

### Server Launch Lifecycle

1. **Pre-Flight Check**: Validates the availability of `uvx` (`UvxPathOverride`) and ensures binding policies (`AllowLanHttpBind`) are respected [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:22-33]().
2. **Command Building**: Constructs arguments via `ServerCommandBuilder` [MCPForUnity/Editor/Services/ServerManagementService.cs:50-50]():
   ```bash
   uvx --from <package-source> mcp-for-unity --transport http --port 8080
   ```
3. **Handshake Tracking**: Writes a PID file and an instance token (`PidFileManager`) to track process status securely [MCPForUnity/Editor/Services/ServerManagementService.cs:69-72]() under paths stored in `EditorPrefKeys.LastLocalHttpServerPidFilePath` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:15-15]().
4. **Health Verification**: Polls the server endpoint to confirm reachability [MCPForUnity/Editor/Services/ServerManagementService.cs:67-67]().

Sources:
- [MCPForUnity/Editor/Services/ServerManagementService.cs:17-121]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:11-16]()

---

## Starting and Ending Sessions

The active connection session between Unity and the MCP server is controlled by `connectionToggleButton` inside `McpConnectionSection` [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:110-110]().

- **HTTP Local/Remote**: Starts or stops the WebSocket bridge connection to the target URL.
- **Stdio**: Resumes or pauses the TCP socket listener for client stdio transport bridges.
- **Auto-Start on Load**: Handled by `HttpAutoStartHandler` [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:18-18](), which inspects `EditorPrefKeys.AutoStartOnLoad` on editor startup to automatically spin up the bridge [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:69-69]().

Sources:
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:110-160]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:69-69]()

---

## Advanced Settings

The Advanced tab (`McpAdvancedSection`) exposes configuration parameters governing path resolution, security, and developer flags [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:17-17]().

### Configuration Keys & Path Overrides

| Setting / Field | EditorPrefKey Constant | Description |
|-----------------|------------------------|-------------|
| **uvx Path Override** | `UvxPathOverride` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:22-22]() | Custom path to the `uvx` binary. |
| **Git URL Override** | `GitUrlOverride` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:30-30]() | Custom server source path for development (`--from` argument). |
| **Allow LAN Bind** | `AllowLanHttpBind` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:33-33]() | Permits HTTP Local binding on all interfaces (`0.0.0.0`). |
| **Insecure Remote HTTP** | `AllowInsecureRemoteHttp` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:34-34]() | Permits unencrypted HTTP/WS for remote connections. |
| **Debug Logs** | `DebugLogs` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:17-17]() | Enables verbose diagnostic logging in the Unity Console. |
| **Dev Mode Force Refresh**| `DevModeForceServerRefresh` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:31-31]() | Appends `--no-cache --refresh` to `uvx` commands. |

Sources:
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:66-136]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:17-35]()

---

## Configuration Persistence

All configuration settings within the Unity Editor window are persisted using Unity's `EditorPrefs` system. Keys are centralized in `EditorPrefKeys` to prevent naming collisions [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:3-7]() and can be inspected or modified using the development helper `EditorPrefsWindow` [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs:15-18]().

Sources:
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:1-89]()
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs:15-92]()

---

# Page: Client Configuration

# Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs](MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs)
- [MCPForUnity/Editor/Migrations/StdIoVersionMigration.cs](MCPForUnity/Editor/Migrations/StdIoVersionMigration.cs)
- [MCPForUnity/Editor/Services/ClientConfigurationService.cs](MCPForUnity/Editor/Services/ClientConfigurationService.cs)
- [MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs.meta](MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs.meta)
- [MCPForUnity/Editor/Setup/SkillSyncService.cs](MCPForUnity/Editor/Setup/SkillSyncService.cs)
- [MCPForUnity/Editor/Setup/SkillSyncService.cs.meta](MCPForUnity/Editor/Setup/SkillSyncService.cs.meta)
- [MCPForUnity/README.md](MCPForUnity/README.md)
- [README.md](README.md)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Characterization/ServerManagementServiceCharacterizationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Characterization/ServerManagementServiceCharacterizationTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/ServerCommandBuilderTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/ServerCommandBuilderTests.cs)
- [docs/i18n/README-zh.md](docs/i18n/README-zh.md)

</details>



This page walks through configuring MCP clients (Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, OpenClaw, etc.) to connect to the Unity Editor via MCP for Unity. It covers both automatic configuration and manual setup, as well as the underlying configurator architecture.

For information about starting the Unity-side bridge and HTTP server, see [Unity Editor Configuration](). For managing multiple Unity instances, see [Multi-Instance Setup]().

---

## Overview

Client configuration establishes the connection between an MCP client application and the Unity Editor. The MCP for Unity window provides a **Client Configuration** section with client selection, status detection, and both automatic and manual configuration workflows.

The configuration process writes client-specific config files (JSON, TOML, or CLI registration) that specify:
- **Transport mode**: HTTP (Local or Remote) or Stdio
- **Server location**: URL for HTTP, or `uvx` command for Stdio
- **Package source**: PyPI version, Git URL, or local path

Sources: [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:20-77](), [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:17-43]()

---

## Client Configuration UI

The Client Configuration section in the MCP for Unity window (`Window > MCP for Unity`) provides a centralized interface for managing client connections.

| UI Element | Purpose |
|------------|---------|
| **Client Dropdown** | Select target MCP client (Cursor, VS Code, Claude Desktop, etc.) |
| **Status Indicator** | Visual feedback: Green (Configured), Yellow (Mismatch), Red (Not Configured/Error) |
| **Status Label** | Text description of the current `McpStatus` |
| **Configure Button** | Auto-configure the selected client via `IMcpClientConfigurator.Configure()` |
| **Configure All Button** | Auto-configure all detected clients using `ClientConfigurationService.ConfigureAllDetectedClients()` |
| **Install Skills Button** | Sync MCP skills to clients that support them (e.g., Claude Desktop, Claude Code) |
| **Manual Config Foldout** | Displays config file path, JSON/TOML snippet, and installation steps |

The UI state, including the last selected client, is persisted in `EditorPrefs` using keys defined in `EditorPrefKeys`.

Sources: [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:24-152](), [MCPForUnity/Editor/Services/ClientConfigurationService.cs:36-68]()

---

## Auto-Configuration Workflow

Auto-configuration is the recommended approach. It detects the client's config file location, validates existing configuration, and writes/updates the config atomically.

### Configuration Logic Flow

The following diagram bridges the **Natural Language Space** (user actions) to the **Code Entity Space** (executing C# classes and methods).

**Title: Configuration Execution Flow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User[""User clicks Configure button in Editor Window""]
    end

    subgraph "CodeEntitySpace"
        UI[""McpClientConfigSection.OnConfigureButtonClicked()""]
        Service[""ClientConfigurationService.ConfigureClient()""]
        Validate[""McpClientConfiguratorBase.CheckStatus()""]
        IsJSON{""Client Config Type?""}
        JSONConfig[""JsonFileMcpConfigurator.Configure()""]
        TOMLConfig[""CodexMcpConfigurator.Configure()""]
        CLIConfig[""ClaudeCliMcpConfigurator.Configure()""]
        OpenClawConfig[""OpenClawConfigurator.Configure()""]
        WriteFile[""McpConfigurationHelper.WriteAtomicFile()""]
        Status[""client.SetStatus(McpStatus.Configured)""]
    end

    User --> UI
    UI --> Service
    Service --> Validate
    Validate --> IsJSON
    IsJSON -->|JSON file| JSONConfig
    IsJSON -->|TOML file| TOMLConfig
    IsJSON -->|CLI-based| CLIConfig
    IsJSON -->|OpenClaw| OpenClawConfig
    
    JSONConfig --> WriteFile
    TOMLConfig --> WriteFile
    OpenClawConfig --> WriteFile
    CLIConfig --> Status
    WriteFile --> Status
```
Sources: [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:72-152](), [MCPForUnity/Editor/Services/ClientConfigurationService.cs:24-34](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:102-131]()

### Key Implementation Details

1. **Transport Coercion**: Before configuration, `ClientConfigurationService.ConfigureWithTransportCoercion` checks if the client supports the user's preferred transport (HTTP vs Stdio). If not, it falls back to a supported mode [MCPForUnity/Editor/Services/ClientConfigurationService.cs:70-82]().
2. **Atomic Writes**: `McpConfigurationHelper` ensures that configuration files are updated safely via temp files to prevent corruption.
3. **Local Path Handling**: If the package is installed from a local path, `ClientConfigurationService` triggers `AssetPathUtility.CleanLocalServerBuildArtifacts()` to prevent stale Python discovery issues [MCPForUnity/Editor/Services/ClientConfigurationService.cs:28-31]().

Sources: [MCPForUnity/Editor/Services/ClientConfigurationService.cs:24-82](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:102-131]()

---

## Manual Configuration Workflow

When auto-configuration is not possible, the **Manual Config** foldout provides the necessary data for manual setup.

**Title: Manual Configuration Data Sources**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserIntent[""User wants to manually copy configuration snippet""]
    end

    subgraph "CodeEntitySpace"
        Configurator[""IMcpClientConfigurator""]
        Snippet[""GetManualSnippet()""]
        Path[""GetConfigPath()""]
        Steps[""GetInstallationSteps()""]
        CodexHelper[""CodexConfigHelper.BuildCodexServerBlock()""]
    end

    UserIntent --> Configurator
    Configurator --> Snippet
    Configurator --> Path
    Configurator --> Steps
    Snippet -.-> CodexHelper
```
Sources: [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:53-76](), [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs:18-33]()

### Configuration Snippets

The snippets are generated dynamically based on the current Unity Editor state.

**HTTP Snippet Example**:
```json
{
  "unityMCP": {
    "url": "http://localhost:8080/mcp",
    "type": "http"
  }
}
```

**Stdio Snippet Example**:
```json
{
  "unityMCP": {
    "command": "uvx",
    "args": ["--from", "mcpforunityserver==10.0.0", "mcp-for-unity", "--transport", "stdio"],
    "type": "stdio"
  }
}
```

Sources: [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:41-77](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:133-157]()

---

## Client Configurator Architecture

The system uses a polymorphic architecture to handle the diversity of MCP clients.

### Class Hierarchy

| Class | Role |
|-------|------|
| `IMcpClientConfigurator` | The primary interface for client-specific logic [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:9-76](). |
| `McpClientConfiguratorBase` | Abstract base providing common path resolution and status check logic. |
| `JsonFileMcpConfigurator` | Specialized for clients using JSON config files (Cursor, VS Code, Windsurf). |
| `ClaudeDesktopConfigurator` | Implementation for Claude Desktop; supports Stdio only [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:9-42](). |
| `OpenClawConfigurator` | Handles `~/.openclaw/openclaw.json` and the `openclaw-mcp-bridge` plugin [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:18-33](). |

Sources: [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:9-76](), [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:9-42](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:18-33]()

---

## Transport and Protocol Configuration

Clients may support different subsets of transport mechanisms:
- **HTTP/Streamable HTTP**: Used by Cursor, Codex, VS Code, and OpenClaw.
- **Stdio**: Universally supported across Claude Desktop, Claude Code, Cursor, and Codex.

Tests verify transport constraints, such as ensuring Claude Desktop restricts itself strictly to `Stdio` while Codex and Cursor support both `Stdio` and `Http` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:21-87]().

Sources: [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:21-87](), [MCPForUnity/Editor/Services/ClientConfigurationService.cs:91-145]()

---

## Status Detection and Validation

The `CheckStatus` method is critical for identifying configuration drift:
1. **Path Validation**: Checks if the target config file or CLI tool exists.
2. **Content Parsing**: Parses JSON/TOML to confirm the `unityMCP` server block matches current endpoint settings.
3. **Transport Coercion Verification**: Evaluates whether the client supports the requested transport protocol, falling back gracefully if necessary [MCPForUnity/Editor/Services/ClientConfigurationService.cs:91-145]().

Sources: [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:48-49](), [MCPForUnity/Editor/Services/ClientConfigurationService.cs:91-145](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:45-100]()

---

# Page: Multi-Instance Setup

# Multi-Instance Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Server/src/services/resources/unity_instances.py](Server/src/services/resources/unity_instances.py)
- [Server/src/services/tools/set_active_instance.py](Server/src/services/tools/set_active_instance.py)
- [Server/src/transport/plugin_hub.py](Server/src/transport/plugin_hub.py)
- [Server/src/transport/unity_instance_middleware.py](Server/src/transport/unity_instance_middleware.py)
- [Server/src/transport/unity_transport.py](Server/src/transport/unity_transport.py)
- [Server/tests/integration/test_domain_reload_resilience.py](Server/tests/integration/test_domain_reload_resilience.py)
- [Server/tests/integration/test_instance_routing_comprehensive.py](Server/tests/integration/test_instance_routing_comprehensive.py)
- [Server/tests/integration/test_middleware_auth_integration.py](Server/tests/integration/test_middleware_auth_integration.py)
- [Server/tests/integration/test_transport_smoke.py](Server/tests/integration/test_transport_smoke.py)
- [Server/tests/test_transport_characterization.py](Server/tests/test_transport_characterization.py)
- [website/docs/architecture/instance-routing.md](website/docs/architecture/instance-routing.md)
- [website/docs/architecture/python-layers.md](website/docs/architecture/python-layers.md)
- [website/docs/architecture/transports.md](website/docs/architecture/transports.md)
- [website/docs/architecture/unity-compat.md](website/docs/architecture/unity-compat.md)
- [website/docs/getting-started/clients.md](website/docs/getting-started/clients.md)
- [website/docs/getting-started/first-prompt.md](website/docs/getting-started/first-prompt.md)
- [website/docs/guides/multi-instance.md](website/docs/guides/multi-instance.md)
- [website/sidebars.js](website/sidebars.js)

</details>



## Purpose and Scope
This document specifies how the MCP for Unity server discovers, selects, and routes requests across multiple concurrent Unity Editor instances. It details the underlying C# and Python mechanisms—specifically `PluginHub`, `UnityInstanceMiddleware`, and `send_with_unity_instance`—that prevent cross-project contamination and enforce session isolation.

Sources: `Server/src/transport/plugin_hub.py:1-115](), [Server/src/transport/unity_instance_middleware.py:50-100]()

---

## Instance Identification and Naming

Unity instances are identified by a composite string of the form `Name@hash`.
*   **Name**: The project's `productName` from Player Settings [website/docs/guides/multi-instance.md:22-27]().
*   **Hash**: Derived from `Application.dataPath` [website/docs/architecture/instance-routing.md:21-22](). Note that the truncation length varies by transport: 8 characters for Stdio (`StdioBridgeHost.ComputeProjectHash`) and 16 characters for HTTP (`ProjectIdentityUtility.ComputeProjectHash`) [website/docs/architecture/instance-routing.md:30-34]().

Supported selector formats accepted by `set_active_instance` and tool calls:
1. Exact match (`Name@hash`) [website/docs/architecture/instance-routing.md:107]()
2. Hash prefix (uniquely matching running instances) [website/docs/architecture/instance-routing.md:108]()
3. Port number (Stdio transport only) [website/docs/architecture/instance-routing.md:109]()

Sources: `website/docs/guides/multi-instance.md:20-33](), [website/docs/architecture/instance-routing.md:19-35]()

---

## Instance Discovery Architecture

Discovery differs between Stdio and HTTP transport modes, implemented via `PluginHub` and legacy connection pools.

Title: Stdio vs HTTP Instance Discovery Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ListInstancesResource"]
    end

    subgraph "CodeEntitySpace"
        B["PluginHub.get_sessions"]
        C["PluginRegistry.list_sessions"]
        D["PluginRegistry"]
        E["PluginHub"]
        F["unity_connection_pool.discover_all_instances"]
        G["StatusFileReader"]
    end

    A -->|"Queries"| B
    B -->|"Reads from"| D
    D -->|"Stores active sockets"| E
    A -->|"Stdio Fallback"| F
    F -->|"Scans ~/.unity-mcp"| G
```
Sources: `Server/src/transport/plugin_hub.py:1-160](), [Server/src/transport/unity_instance_middleware.py:97-139]()

*   **HTTP Mode**: `PluginHub` maintains `_connections` dict and `PluginRegistry` instances mapped by session/user ID [website/docs/architecture/instance-routing.md:61-70]().
*   **Stdio Mode**: Uses legacy status files (`~/.unity-mcp/unity-mcp-status-*.json`) combined with TCP probing [website/docs/architecture/instance-routing.md:41-60]().

Sources: `Server/src/transport/plugin_hub.py:116-170](), [website/docs/architecture/instance-routing.md:41-74]()

---

## Session-Scoped Selection and Routing

Instance selection is pinned per session using FastMCP's session-scoped state store managed by `UnityInstanceMiddleware` [Server/src/transport/unity_instance_middleware.py:50-86]().

Title: Middleware Routing and Context Injection Flow
```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant Middleware as "UnityInstanceMiddleware"
    participant State as "FastMCPContextState"
    participant Transport as "PluginHub"

    Client->>Middleware: "on_call_tool(ctx, tool_name, args)"
    Note over Middleware: "Extracts inline 'unity_instance' if present"
    Middleware->>State: "ctx.get_state('mcpforunity.active_instance')"
    State-->>Middleware: "Returns pinned instance ID"
    Middleware->>State: "ctx.set_state('unity_instance', resolved_id)"
    Middleware->>Transport: "PluginHub.send_command_for_instance(...)"
    Transport-->>Client: "MCPResponse"
```
Sources: `Server/src/transport/unity_instance_middleware.py:72-86](), [Server/src/transport/unity_transport.py:42-113]()

The priority chain for command routing:
1. Per-call `unity_instance` parameter [website/docs/architecture/instance-routing.md:79-80]()
2. Session pin via `UnityInstanceMiddleware.get_active_instance(ctx)` [Server/src/transport/unity_instance_middleware.py:83-85]()
3. Automatic single-instance fallback (disabled under `http_remote_hosted`) [website/docs/architecture/instance-routing.md:87-90]()

Sources: `Server/src/transport/unity_instance_middleware.py:50-96](), [website/docs/architecture/instance-routing.md:76-101]()

---

## Tool Implementation: `set_active_instance`

The `set_active_instance` tool updates the session-local target instance [Server/src/services/tools/set_active_instance.py:27-30]() and handles validation across selectors:

*   Resolves port numbers in Stdio mode [Server/src/services/tools/set_active_instance.py:35-42]()
*   Resolves exact `Name@hash` or hash prefixes against active sessions [Server/src/services/tools/set_active_instance.py:105-138]()
*   Persists selection via `UnityInstanceMiddleware.set_active_instance` [Server/src/services/tools/set_active_instance.py:146-148]()

Sources: `Server/src/services/tools/set_active_instance.py:1-158]()

---

## Domain Reload Resilience and Retries

During domain reloads, Unity temporarily disconnects from the WebSocket hub. `PluginHub._resolve_session_id` and retry policies handle temporary unavailability [Server/tests/integration/test_domain_reload_resilience.py:16-65]().

| Execution State | Effect | Safe to Retry? |
| :--- | :--- | :--- |
| **Not Dispatched** | None | Yes |
| **Queued, Connection Torn Down** | None | Yes |
| **Executing in Unity (Timeout)** | **Applied** (Late result discarded) | **No** (Avoid duplicate writes) |

Sources: `website/docs/guides/multi-instance.md:92-117](), [Server/tests/integration/test_domain_reload_resilience.py:1-105]()

---

## Remote-Hosted User Isolation

In `http_remote_hosted` mode, instance routing enforces strict multi-tenant boundaries:
*   `_resolve_user_id_from_request` extracts the user identity from the API key header (`API_KEY_HEADER`) [Server/src/transport/unity_transport.py:22-39]()
*   `PluginHub.get_sessions(user_id=user_id)` restricts visible instances to those belonging to the authenticated tenant [Server/src/transport/unity_instance_middleware.py:112-113]()

Sources: `Server/src/transport/unity_instance_middleware.py:107-115](), [Server/src/transport/unity_transport.py:22-39]()

---

# Page: Quick Start Workflow

# Quick Start Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/unity-mcp-skill/SKILL.md](.claude/skills/unity-mcp-skill/SKILL.md)
- [.claude/skills/unity-mcp-skill/references/tools-reference.md](.claude/skills/unity-mcp-skill/references/tools-reference.md)
- [.claude/skills/unity-mcp-skill/references/workflows.md](.claude/skills/unity-mcp-skill/references/workflows.md)
- [unity-mcp-skill/SKILL.md](unity-mcp-skill/SKILL.md)
- [unity-mcp-skill/references/tools-reference.md](unity-mcp-skill/references/tools-reference.md)
- [unity-mcp-skill/references/workflows.md](unity-mcp-skill/references/workflows.md)

</details>



This page provides a complete end-to-end example of creating a simple Unity scene using MCP for Unity tools. It demonstrates the recommended workflow patterns and verifies the installation is working correctly.

**Scope:** This page covers basic scene creation with GameObjects, scripts, and materials. For installation setup, see [Installation](#2.1). For multi-instance workflows, see [Multi-Instance Setup](#2.4). For detailed tool reference, see [Tools and Resources Reference](#5).

---

## Prerequisites

Before starting this workflow, ensure:

1.  **Unity package and Python server installed** ([Installation](#2.1))
2.  **Server running and Unity bridge connected** ([Unity Editor Configuration](#2.2))
3.  **MCP client configured** ([Client Configuration](#2.3))
4.  **Editor ready for tools**

**Verify connection:**

Read the `mcpforunity://editor/state` resource to confirm:
*   `ready_for_tools` is `true`
*   `is_compiling` is `false`
*   `blocking_reasons` is empty

If not ready, wait for the `recommended_retry_after_ms` duration and retry.

Sources: `[unity-mcp-skill/SKILL.md:132-140]()`, `[unity-mcp-skill/references/workflows.md:26-56]()`

---

## Workflow Overview

The following diagram illustrates the standard phased approach for creating content via MCP, emphasizing the "Resource-First" pattern, bridging high-level operations to low-level Unity execution.

### MCP for Unity Quick Start Workflow - Phased Execution

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CheckState["Read editor/state<br/>mcpforunity://editor/state"]
        CheckProject["Read project/info<br/>mcpforunity://project/info"]
    end
    
    subgraph "CodeEntitySpace"
        CreateScene["manage_scene<br/>action: create"]
        CreateObjects["batch_execute<br/>manage_gameobject × N"]
        CreateScript["create_script<br/>path, contents"]
        WaitCompile["Poll editor/state<br/>is_compiling == false"]
        CheckConsole["read_console<br/>types: error"]
        AttachScript["manage_components<br/>action: add"]
        CreateMaterials["manage_material<br/>action: set_renderer_color"]
        Screenshot["manage_camera<br/>action: screenshot<br/>include_image: true"]
        VerifyConsole["read_console<br/>final check"]
        SaveScene["manage_scene<br/>action: save"]
    end
    
    CheckState --> CheckProject
    CheckProject --> CreateScene
    CreateScene --> CreateObjects
    CreateObjects --> CreateScript
    CreateScript --> WaitCompile
    WaitCompile --> CheckConsole
    CheckConsole --> AttachScript
    AttachScript --> CreateMaterials
    CreateMaterials --> Screenshot
    Screenshot --> VerifyConsole
    VerifyConsole --> SaveScene
```

Sources: `[unity-mcp-skill/SKILL.md:18-28]()`, `[unity-mcp-skill/references/workflows.md:60-75]`, `[unity-mcp-skill/references/workflows.md:129-167]()`

---

## Tool-to-Handler Mapping

This diagram bridges the "Natural Language Space" (Tools defined via `@mcp_for_unity_tool`) to the "Code Entity Space" (C# Handlers executed via `TransportCommandDispatcher`).

### MCP Tool to Unity Handler Routing

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ManageGameObjectTool["manage_gameobject<br/>(manage_gameobject.py)"]
        CreateScriptTool["create_script<br/>(manage_script.py)"]
        RefreshUnityTool["refresh_unity<br/>(refresh_unity.py)"]
        ManageMaterialTool["manage_material<br/>(manage_material.py)"]
        ManageCameraTool["manage_camera<br/>(manage_camera.py)"]
        ReadConsoleTool["read_console<br/>(read_console.py)"]
    end
    
    subgraph "CodeEntitySpace"
        ManageGameObjectHandler["ManageGameObject.cs<br/>HandleCommand"]
        ManageScriptHandler["ManageScript.cs<br/>HandleCommand"]
        RefreshUnityHandler["RefreshUnity.cs<br/>HandleCommand"]
        ManageMaterialHandler["ManageMaterial.cs<br/>HandleCommand"]
        ManageCameraHandler["ManageCamera.cs<br/>HandleCommand"]
        ReadConsoleHandler["ReadConsole.cs<br/>HandleCommand"]
    end
    
    ManageGameObjectTool -->|"JSON-RPC"| ManageGameObjectHandler
    CreateScriptTool -->|"JSON-RPC"| ManageScriptHandler
    RefreshUnityTool -->|"JSON-RPC"| RefreshUnityHandler
    ManageMaterialTool -->|"JSON-RPC"| ManageMaterialHandler
    ManageCameraTool -->|"JSON-RPC"| ManageCameraHandler
    ReadConsoleTool -->|"JSON-RPC"| ReadConsoleHandler
```

Sources: `[unity-mcp-skill/references/tools-reference.md:60-178]()`, `[unity-mcp-skill/references/tools-reference.md:323-400]()`

---

## Step-by-Step Example: Three Colored Cubes

This example creates a scene with three cubes (red, blue, yellow) and a rotation script.

### Step 1: Verify Editor State
* **Action:** Read `mcpforunity://editor/state`.
* **Why:** Always check `ready_for_tools` and `is_compiling` before starting to avoid race conditions during domain reloads.

Sources: `[unity-mcp-skill/SKILL.md:132-140]()`, `[unity-mcp-skill/references/workflows.md:29-40]()`

### Step 2: Create Fresh Scene
* **Tool:** `manage_scene(action="create", name="QuickStartScene")`
* **Purpose:** Start with a clean slate to avoid name conflicts with default "Main Camera" or "Directional Light" objects.

Sources: `[unity-mcp-skill/references/workflows.md:62-75]()`, `[unity-mcp-skill/references/tools-reference.md:177-177]()`

### Step 3: Create GameObjects in Batch
* **Tool:** `batch_execute`
* **Usage:** Combine multiple `manage_gameobject(action="create")` calls.
* **Efficiency:** Batching is 10-100x faster than sequential tool calls.

Sources: `[unity-mcp-skill/SKILL.md:48-62]()`, `[unity-mcp-skill/references/tools-reference.md:60-74]()`

### Step 4: Add Light and Camera
* **Tool:** `manage_components(action="add")`
* **Action:** Add `Light` and `Camera` components to objects created in Step 3. Configure properties like `Light.type` using `set_property`.

Sources: `[unity-mcp-skill/references/workflows.md:150-160]()`

### Step 5: Create Rotation Script
* **Tool:** `create_script(path="Assets/Scripts/Rotator.cs", contents="...")`
* **Automatic Behavior:** This tool automatically triggers `AssetDatabase.ImportAsset` and `RequestScriptCompilation`.

Sources: `[unity-mcp-skill/SKILL.md:32-46]()`, `[unity-mcp-skill/references/workflows.md:214-230]()`

### Step 6: Wait for Compilation
* **Action:** Poll `mcpforunity://editor/state` until `is_compiling` is `false`.
* **Why:** Scripts cannot be attached to GameObjects until Unity finishes compiling them.

Sources: `[unity-mcp-skill/SKILL.md:39-41]()`, `[unity-mcp-skill/references/workflows.md:53-56]()`

### Step 7: Check Console for Errors
* **Tool:** `read_console(types=["error"])`
* **Purpose:** Ensure the newly created script doesn't have syntax errors that would block attachment.

Sources: `[unity-mcp-skill/SKILL.md:121-130]()`, `[unity-mcp-skill/references/workflows.md:231-236]()`

### Step 8: Attach Script to Cubes
* **Tool:** `manage_components(action="add", target="Cube1", component_type="Rotator")`

Sources: `[unity-mcp-skill/references/workflows.md:231-236]()`

### Step 9: Apply Colors to Cubes
* **Tool:** `manage_material(action="set_renderer_color", target="Cube1", color=[255, 0, 0, 255])`
* **Logic:** Use `mode: "create_unique"` to ensure each cube gets its own material instance.

Sources: `[unity-mcp-skill/references/tools-reference.md:330-345]()`

### Step 10: Verify with Screenshot
* **Tool:** `manage_camera(action="screenshot", include_image=true)`
* **Action:** Use `batch="surround"` for a 6-angle contact sheet or `capture_source="scene_view"` to see the editor gizmos.

Sources: `[unity-mcp-skill/SKILL.md:73-106]()`, `[unity-mcp-skill/references/tools-reference.md:123-158]()`

### Step 11: Save Scene
* **Tool:** `manage_scene(action="save")`

Sources: `[unity-mcp-skill/references/workflows.md:166-166]()`

---

## Common Workflow Patterns

| Pattern | Tools | Use Case |
|---------|-------|----------|
| **Resource-First** | `editor/state`, `project/info` | Validate readiness and project capabilities (e.g. URP vs HDRP) before acting. |
| **Batch Execution** | `batch_execute` | Performance optimization for creating environments or multiple GameObjects. |
| **Script Safety** | `create_script` → poll `editor/state` | Ensuring compilation is complete before attempting to add components. |
| **Visual Feedback** | `manage_camera(include_image=true)` | Closing the loop for the AI to see the results of its actions. |

Sources: `[unity-mcp-skill/SKILL.md:18-28]()`, `[unity-mcp-skill/references/tools-reference.md:28-56]`, `[unity-mcp-skill/references/workflows.md:20-21]()`

---

## Parameter Type Conventions

The system uses flexible serialization for standard Unity types to simplify AI prompting:

| Type | Accepted Formats | Example |
|------|------------------|---------|
| **Vector3** | List or JSON string | `[1.0, 2.0, 3.0]` or `"[1, 2, 3]"` |
| **Color** | 0-255 range or 0.0-1.0 normalized | `[255, 0, 0, 255]` or `[1.0, 0.0, 0.0, 1.0]` |
| **Boolean** | Boolean literal or string | `True` or `"true"` |

Sources: `[unity-mcp-skill/SKILL.md:142-166]()`

---

## Troubleshooting Quick Start

| Symptom | Cause | Solution |
|---------|-------|----------|
| `ready_for_tools` is `false` | Domain reload or compilation in progress. | Wait for `recommended_retry_after_ms` and retry. |
| Script attachment fails | Compilation errors in C# code. | Use `read_console` to find and fix syntax errors. |
| Screenshot is black | Missing light or camera improperly positioned. | Use `manage_scene(action="screenshot", batch="surround")` to locate objects. |

Sources: `[unity-mcp-skill/SKILL.md:132-140]()`, `[unity-mcp-skill/references/workflows.md:42-56]()`

---

# Page: Architecture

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

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/HttpEndpointUtility.cs](MCPForUnity/Editor/Helpers/HttpEndpointUtility.cs)
- [MCPForUnity/Editor/Services/Server/ServerCommandBuilder.cs](MCPForUnity/Editor/Services/Server/ServerCommandBuilder.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs](MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs)
- [MCPForUnity/Editor/Setup/SetupWindowService.cs](MCPForUnity/Editor/Setup/SetupWindowService.cs)
- [Server/src/core/config.py](Server/src/core/config.py)
- [Server/src/main.py](Server/src/main.py)
- [Server/src/transport/models.py](Server/src/transport/models.py)
- [Server/tests/test_core_infrastructure_characterization.py](Server/tests/test_core_infrastructure_characterization.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs.meta)

</details>



## Purpose and Scope

This page presents the technical architecture of MCP for Unity, detailing its three-tier design that bridges AI assistants and the Unity Editor via the Model Context Protocol (MCP). It covers component responsibilities, network transport lifecycles, and cross-thread command dispatching.

For transport protocol specifics, see **Communication Protocol (3.6)**. For Unity bridge implementation details, see **Unity MCP Bridge (3.2)**. For Python server architecture, see **Python MCP Server (3.3)**.

---

## Three-Tier Architecture

MCP for Unity relies on a **three-tier architecture** that isolates the AI client interface, the protocol translation server, and the Unity Editor host environment:

Title: "Three-Tier Architecture Overview"
```mermaid
graph TB
    subgraph "Tier1_AI_Clients" ["Tier 1: AI/MCP Clients"]
        Claude["Claude Desktop/Code"]
        Cursor["Cursor IDE"]
        VSCode["VS Code Copilot"]
        Windsurf["Windsurf"]
    end
    
    subgraph "Tier2_Python_Server" ["Tier 2: Python MCP Server (Server/src/main.py)"]
        ServerMain["main.py:server_lifespan"]
        FastMCPInstance["FastMCP Instance"]
        Middleware["UnityInstanceMiddleware"]
        PluginHub["PluginRegistry & PluginHub"]
    end
    
    subgraph "Tier3_Unity_Editor" ["Tier 3: Unity Editor Package"]
        WebSocketClient["WebSocketTransportClient.cs"]
        StdioBridge["StdioBridgeHost.cs"]
        Dispatcher["TransportCommandDispatcher.RunOnMainThreadAsync"]
        CommandRegistry["CommandRegistry"]
    end
    
    Claude -->|"stdio/HTTP"| ServerMain
    Cursor -->|"HTTP /mcp"| ServerMain
    VSCode -->|"HTTP /mcp"| ServerMain
    Windsurf -->|"HTTP /mcp"| ServerMain
    
    ServerMain --> FastMCPInstance
    FastMCPInstance --> Middleware
    Middleware --> PluginHub
    
    PluginHub <-->|"WebSocket JSON-RPC"| WebSocketClient
    PluginHub <-->|"Framed TCP"| StdioBridge
    
    WebSocketClient --> Dispatcher
    StdioBridge --> Dispatcher
    Dispatcher --> CommandRegistry
```
Sources: [Server/src/main.py:1-171](), [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:20-80]()

---

## Tier 1: AI/MCP Clients

AI clients interact with the server through standard MCP transport layers. Configuration classes (such as `OpenClawConfigurator`) handle automatic client setup [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:18-33]().

| Client | Transport Mode | Endpoint / Command |
|--------|----------------|-------------------|
| Claude Desktop | stdio | `uvx mcp-for-unity-server` [Server/README.md:44-61]() |
| Cursor | HTTP | `http://localhost:8080/mcp` [Server/README.md:26-42]() |
| VS Code | HTTP | `http://localhost:8080/mcp` [Server/README.md:26-42]() |

Sources: [Server/README.md:18-97](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:1-168]()

---

## Tier 2: Python MCP Server

The Python server (`mcpforunityserver`) runs under `FastMCP` [Server/src/main.py:64-64]() and manages incoming client connections, routing payloads through `UnityInstanceMiddleware` [Server/src/main.py:2-5]() to active Unity editor instances via `PluginHub` [Server/src/main.py:12-12]().

Title: "Python Server Component Architecture"
```mermaid
graph TB
    subgraph "EntryPoints" ["Server Entry Points"]
        Main["Server/src/main.py"]
    end
    
    subgraph "CoreEngine" ["FastMCP & Middleware"]
        FastMCP["FastMCP"]
        Middleware["UnityInstanceMiddleware"]
        Config["ServerConfig (Server/src/core/config.py)"]
    end
    
    subgraph "TransportHub" ["Plugin Hub & Registry"]
        PluginHub["PluginHub"]
        PluginRegistry["PluginRegistry"]
    end
    
    Main --> FastMCP
    FastMCP --> Middleware
    Middleware --> PluginHub
    PluginHub --> PluginRegistry
    Config --> Main
```
Sources: [Server/src/main.py:1-171](), [Server/src/core/config.py:30-97]()

---

## Tier 3: Unity Editor Package

The Unity package (`com.coplaydev.unity-mcp`) hosts client connections (`WebSocketTransportClient` [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:25-26]() or `StdioBridgeHost`) and dispatches incoming commands onto the main thread using `TransportCommandDispatcher` [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:75-78]().

Title: "Unity Editor Package Internal Structure"
```mermaid
graph TB
    subgraph "TransportLayer" ["Transport Clients"]
        WSClient["WebSocketTransportClient.cs"]
        StdioHost["StdioBridgeHost.cs"]
    end
    
    subgraph "ExecutionLayer" ["Command Dispatch"]
        Dispatcher["TransportCommandDispatcher.RunOnMainThreadAsync"]
        Registry["CommandRegistry"]
    end
    
    subgraph "ToolHandlers" ["Editor Tools"]
        Tools["ManageGameObject, ManageComponents, RefreshUnity"]
    end
    
    WSClient --> Dispatcher
    StdioHost --> Dispatcher
    Dispatcher --> Registry
    Registry --> Tools
```
Sources: [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:20-80](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs:20-25]()

---

## Communication Flow (Natural Language to Code Entities)

The following sequence diagram bridges natural language tool invocations from AI clients to specific C# classes and functions in the Unity codebase:

Title: "End-to-End Command Execution Flow"
```mermaid
sequenceDiagram
    participant AI as "AI Client (Claude/Cursor)"
    participant Server as "Python Server (Server/src/main.py)"
    participant Hub as "PluginHub (Server/src/transport/plugin_hub.py)"
    participant Bridge as "WebSocketTransportClient (WebSocketTransportClient.cs)"
    participant Dispatcher as "TransportCommandDispatcher (TransportCommandDispatcher.cs)"
    participant Tool as "ManageComponents (ManageComponents.HandleCommand)"

    AI->>Server: "MCP Tool Call: manage_components"
    Server->>Hub: "Forward via UnityInstanceMiddleware"
    Hub->>Bridge: "JSON-RPC execute command"
    Bridge->>Dispatcher: "RunOnMainThreadAsync()"
    Note over Dispatcher: "Executes on Unity Main Thread"
    Dispatcher->>Tool: "HandleCommand(JObject params)"
    Tool-->>Bridge: "Return JSON Response"
    Bridge-->>Hub: "WebSocket Response"
    Hub-->>Server: "Forward Result"
    Server-->>AI: "MCP Tool Result"
```
Sources: [Server/src/main.py:1-171](), [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:20-80](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs:55-60]()

---

## Versioning and Identification

Component versions are synchronized across the Python package, Unity package, and manifests.

| Component | Package Identifier | Source Reference |
|-----------|--------------------|------------------|
| Unity Package | `com.coplaydev.unity-mcp` | [MCPForUnity/package.json:2-3]() |
| Python Server | `mcpforunityserver` | [Server/pyproject.toml:2-3]() |

Sources: [MCPForUnity/package.json:1-5](), [Server/pyproject.toml:1-4]()

---

# Page: Unity MCP Bridge

# Unity MCP Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/mcp-source/SKILL.md](.claude/skills/mcp-source/SKILL.md)
- [MCPForUnity/Editor/Helpers/McpLog.cs](MCPForUnity/Editor/Helpers/McpLog.cs)
- [MCPForUnity/Editor/Helpers/Response.cs](MCPForUnity/Editor/Helpers/Response.cs)
- [MCPForUnity/Editor/Helpers/TelemetryHelper.cs](MCPForUnity/Editor/Helpers/TelemetryHelper.cs)
- [MCPForUnity/Editor/Migrations/LegacyServerSrcMigration.cs](MCPForUnity/Editor/Migrations/LegacyServerSrcMigration.cs)
- [MCPForUnity/Editor/Resources/Tests/GetTests.cs](MCPForUnity/Editor/Resources/Tests/GetTests.cs)
- [MCPForUnity/Editor/Services/BridgeControlService.cs](MCPForUnity/Editor/Services/BridgeControlService.cs)
- [MCPForUnity/Editor/Services/EditorStateCache.cs](MCPForUnity/Editor/Services/EditorStateCache.cs)
- [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs](MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs)
- [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs.meta](MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs.meta)
- [MCPForUnity/Editor/Services/Transport/TransportManager.cs](MCPForUnity/Editor/Services/Transport/TransportManager.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs](MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TransportManagerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TransportManagerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs.meta)
- [mcp_source.py](mcp_source.py)

</details>



## Purpose and Scope

The Unity MCP Bridge is the Unity Editor-side package that establishes a robust, bidirectional communication bridge between AI assistants and the Unity Editor. It coordinates multiple transport modes (HTTP/WebSocket and Stdio/TCP), serializes editor operations safely onto the Unity main thread via `TransportCommandDispatcher`, caches editor readiness states via `EditorStateCache`, and maintains persistence across domain reloads through specialized reload handlers like `HttpBridgeReloadHandler` [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:13-15]() and `StdioBridgeReloadHandler` [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:13-15]().

---

## System Architecture & Component Interactions

The bridge follows a layered architecture dividing responsibilities between user interface controls, service coordination, transport clients, command dispatching, and state persistence.

### Layered Architecture Diagram

```mermaid
graph TB
    subgraph "Layer 1: UI & Services"
        Window["MCPForUnityEditorWindow"]
        BridgeControl["BridgeControlService"]
        ServiceLocator["MCPServiceLocator"]
    end
    
    subgraph "Layer 2: Transport Layer"
        TransportMgr["TransportManager"]
        WSClient["WebSocketTransportClient"]
        StdioClient["StdioTransportClient"]
        BridgeHost["StdioBridgeHost"]
    end
    
    subgraph "Layer 3: Dispatch & Execution"
        Dispatcher["TransportCommandDispatcher"]
        PendingCmd["PendingCommand Queue"]
    end
    
    subgraph "Layer 4: Tool & State Layer"
        CmdReg["CommandRegistry"]
        StateCache["EditorStateCache"]
        ReloadHandlers["HttpBridgeReloadHandler / StdioBridgeReloadHandler"]
    end
    
    Window --> BridgeControl
    BridgeControl --> TransportMgr
    ServiceLocator --> TransportMgr
    
    TransportMgr --> WSClient
    TransportMgr --> StdioClient
    StdioClient --> BridgeHost
    
    WSClient --> Dispatcher
    StdioClient --> Dispatcher
    Dispatcher --> PendingCmd
    PendingCmd --> CmdReg
    
    ReloadHandlers --> TransportMgr
```
**Sources:** [MCPForUnity/Editor/Services/Transport/TransportManager.cs:11-12](), [MCPForUnity/Editor/Services/BridgeControlService.cs:15-16](), [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:11-12](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:14-15]()

---

## Natural Language Space to Code Entity Space

To understand how user requests or AI-driven natural language prompts translate into concrete Unity Editor execution, we trace the flow from high-level tool execution down to code entities.

### Diagram: Tool Execution & Dispatch Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Prompt["AI Prompt / Tool Call"]
    end

    subgraph "TransportSpace"
        WS["WebSocketTransportClient"]
        Stdio["StdioTransportClient"]
    end

    subgraph "CodeEntitySpace"
        Disp["TransportCommandDispatcher"]
        Reg["CommandRegistry"]
        Handler["Tool Handler Method"]
    end

    Prompt --> WS
    Prompt --> Stdio
    WS --> Disp
    Stdio --> Disp
    Disp --> Reg
    Reg --> Handler
```
**Sources:** [MCPForUnity/Editor/Services/Transport/TransportManager.cs:37-45](), [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:53-75]()

### Diagram: Editor State & Reload Handoff Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        StatusReq["Editor Readiness & State Check"]
        ReloadSeq["Domain Reload / Assembly Recompile"]
    end

    subgraph "CodeEntitySpace"
        Cache["EditorStateCache"]
        HttpHandler["HttpBridgeReloadHandler"]
        StdioHandler["StdioBridgeReloadHandler"]
        Mgr["TransportManager"]
    end

    StatusReq --> Cache
    ReloadSeq --> HttpHandler
    ReloadSeq --> StdioHandler
    HttpHandler --> Mgr
    StdioHandler --> Mgr
```
**Sources:** [MCPForUnity/Editor/Services/EditorStateCache.cs:17-19](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:13-15](), [MCPForUnity/Editor/Services/Transport/TransportManager.cs:47-68]()

---

## Transport Management and Coordination

The `TransportManager` class coordinates active transport clients (`IMcpTransportClient`) and exposes lifecycle helpers like `StartAsync`, `StopAsync`, and `VerifyAsync` [MCPForUnity/Editor/Services/Transport/TransportManager.cs:9-12]().

### Concurrency and Start Coalescing
`TransportManager.StartAsync` ensures that concurrent starts for the same mode share a single in-flight task rather than racing and tearing down live connections mid-handshake [MCPForUnity/Editor/Services/Transport/TransportManager.cs:47-68]().

```csharp
Task<bool> inFlight = mode switch
{
    TransportMode.Http => _httpStartTask,
    TransportMode.Stdio => _stdioStartTask,
    _ => throw new ArgumentOutOfRangeException(nameof(mode), mode, "Unsupported transport mode"),
};
if (inFlight != null && !inFlight.IsCompleted)
{
    return inFlight;
}
```
**Sources:** [MCPForUnity/Editor/Services/Transport/TransportManager.cs:53-62]()

### Stdio Readiness and Port Reconciliation
`StdioTransportClient` adapts the underlying TCP bridge (`StdioBridgeHost`) into the transport abstraction [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:10-12](). It includes a bounded readiness wait window (`ReadyWaitTimeoutSeconds = 5.0`) to handle OS port release delays following domain reloads [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:45-51]().

`TransportManager` also reconciles state when the Stdio bridge starts or stops externally (e.g. via editor-idle retries) [MCPForUnity/Editor/Services/Transport/TransportManager.cs:144-165]().

**Sources:** [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:45-85](), [MCPForUnity/Editor/Services/Transport/TransportManager.cs:144-165]()

---

## Domain Reload and Lifecycle Resilience

Unity domain reloads invalidate managed object references and reset static states. The bridge employs dedicated handlers to survive reloads without losing client connections.

*   `HttpBridgeReloadHandler`: Manages HTTP transport persistence using `SessionState` (`MCPForUnity.ResumeHttpAfterReload`), ensuring the bridge shuts down cleanly before assembly reload (`OnBeforeAssemblyReloadCore`) and schedules a resilient retry schedule (`ResumeHttpWithRetriesAsync`) once the editor is no longer busy [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:13-146]().
*   `StdioBridgeReloadHandler`: Handles equivalent TCP/Stdio bridge persistence across assembly reloads.

**Sources:** [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:13-146](), [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:13-35]()

---

# Page: Python MCP Server

# Python MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/HttpEndpointUtility.cs](MCPForUnity/Editor/Helpers/HttpEndpointUtility.cs)
- [MCPForUnity/Editor/Services/Server/ServerCommandBuilder.cs](MCPForUnity/Editor/Services/Server/ServerCommandBuilder.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs](MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs)
- [MCPForUnity/Editor/Setup/SetupWindowService.cs](MCPForUnity/Editor/Setup/SetupWindowService.cs)
- [MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs](MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs)
- [Server/src/cli/commands/profiler.py](Server/src/cli/commands/profiler.py)
- [Server/src/core/config.py](Server/src/core/config.py)
- [Server/src/main.py](Server/src/main.py)
- [Server/src/services/registry/tool_registry.py](Server/src/services/registry/tool_registry.py)
- [Server/src/services/tools/manage_profiler.py](Server/src/services/tools/manage_profiler.py)
- [Server/src/services/tools/unity_reflect.py](Server/src/services/tools/unity_reflect.py)
- [Server/src/transport/models.py](Server/src/transport/models.py)
- [Server/tests/test_core_infrastructure_characterization.py](Server/tests/test_core_infrastructure_characterization.py)
- [Server/tests/test_manage_profiler.py](Server/tests/test_manage_profiler.py)
- [Server/tests/test_unity_reflect.py](Server/tests/test_unity_reflect.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs.meta)

</details>



## Purpose and Scope
The Python MCP Server is the core orchestration layer of the MCP for Unity ecosystem. Built using the **FastMCP** framework (`Server/src/main.py` [Server/src/main.py:64]()), it acts as a high-performance bridge between AI clients and the Unity Editor. It handles tool discovery, request routing to specific Unity instances, telemetry collection, and provides a dynamic registry for project-specific custom tools. Distributed via PyPI as `mcpforunityserver`, it provides the `mcp-for-unity` CLI command.

Sources: [Server/src/main.py:64-174]()

---

## Server Architecture Overview
The server follows a modular architecture where core logic is decoupled from transport-specific handling.

### Core Architecture Components
```mermaid
graph TB
    subgraph "Python MCP Server"
        Main["main.py"]
        FastMCPInstance["FastMCP"]
        
        subgraph "Tooling System"
            Registry["tool_registry.py"]
            CoreTools["manage_profiler.py / unity_reflect.py"]
            CustomToolSvc["CustomToolService"]
        end

        subgraph "Transport & Routing"
            Middleware["UnityInstanceMiddleware"]
            PluginHub["PluginHub"]
            UnityTransport["unity_transport.py"]
        end
        
        subgraph "Services"
            Telemetry["core/telemetry.py"]
            ApiKey["ApiKeyService"]
        end
    end

    Main --> FastMCPInstance
    FastMCPInstance --> Registry
    Registry --> CoreTools
    FastMCPInstance --> Middleware
    Middleware --> UnityTransport
    UnityTransport --> PluginHub
    FastMCPInstance --> CustomToolSvc
    FastMCPInstance --> Telemetry
    FastMCPInstance --> ApiKey
```
Sources: [Server/src/main.py:64-174](), [Server/src/services/registry/tool_registry.py:33-110]()

---

## FastMCP Implementation and Lifespan
The server leverages `FastMCP` (`Server/src/main.py` [Server/src/main.py:64]()) to implement the Model Context Protocol. It uses decorators to expose Python functions as MCP tools and resources.

### Server Lifespan and Startup
The server initializes in `Server/src/main.py` using an `asynccontextmanager` (`Server/src/main.py` [Server/src/main.py:149-150]()) to handle startup and shutdown tasks, such as configuring the `PluginHub` and recording telemetry milestones.

```python
@asynccontextmanager
async def server_lifespan(server: FastMCP) -> AsyncIterator[dict[str, Any]]:
    global _unity_connection_pool, _server_version
    _server_version = get_package_version()
    logger.info(f"MCP for Unity Server v{_server_version} starting up")
    ...
```
Sources: [Server/src/main.py:149-174]()

### Tool Decorator Pattern (`@mcp_for_unity_tool`)
The `@mcp_for_unity_tool` decorator (`Server/src/services/registry/tool_registry.py` [Server/src/services/registry/tool_registry.py:34]()) is a specialized wrapper around `FastMCP.tool()`. It categorizes tools into groups (e.g., `core`, `profiling`, `docs`) and adds metadata for visibility filtering (`Server/src/services/registry/tool_registry.py` [Server/src/services/registry/tool_registry.py:33-109]()).

```python
def mcp_for_unity_tool(
    name: str | None = None,
    description: str | None = None,
    unity_target: str | None = "self",
    group: str | None = "core",
    **kwargs
) -> Callable:
    ...
```
Sources: [Server/src/services/registry/tool_registry.py:33-110]()

---

## Tool Categories and Registration
Tools are organized into logical groups defined in `TOOL_GROUPS` (`Server/src/services/registry/tool_registry.py` [Server/src/services/registry/tool_registry.py:18-29]()).

| Group | Description | Example Tools |
|-------|-------------|---------------|
| `core` | Essential scene, script, asset & editor tools | `manage_gameobject`, `manage_script`, `refresh_unity` |
| `docs` | Unity API reflection and documentation lookup | `unity_reflect`, `unity_docs` |
| `profiling` | Unity Profiler session control, counters, memory snapshots & Frame Debugger | `manage_profiler` |
| `asset_gen` | AI asset generation | `generate_image`, `generate_model`, `generate_audio` |
| `testing` | Test runner & async test jobs | `run_tests`, `get_test_job` |
| `vfx` | Visual effects – VFX Graph, shaders, procedural textures | `manage_vfx`, `manage_shader` |

Sources: [Server/src/services/registry/tool_registry.py:18-31]()

---

## PluginHub and Transport Modes
The `PluginHub` (`Server/src/main.py` [Server/src/main.py:12]()) is a specialized WebSocket endpoint that manages persistent connections from Unity Editor instances (`MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs` [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:21-25]()).

### Connection Lifecycle Sequence
```mermaid
sequenceDiagram
    participant Unity as "WebSocketTransportClient.cs"
    participant Hub as "PluginHub"
    participant Registry as "PluginRegistry"

    Unity->>Hub: "Connect (with API Key)"
    Hub->>Hub: "Validate API Key"
    Hub-->>Unity: "WelcomeMessage (SessionID)"
    Unity->>Hub: "RegisterMessage (ProjectHash, Name)"
    Hub->>Registry: "Register instance"
    Hub-->>Unity: "RegisteredMessage"
    loop "Heartbeat"
        Hub->>Unity: "PingMessage"
        Unity-->>Hub: "PongMessage"
    end
```
Sources: [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:80-130](), [Server/src/main.py:11-12]()

---

## Security and Remote-Hosted Mode
In `remote-hosted` mode (`Server/src/core/config.py` [Server/src/core/config.py:42]()), the server enforces strict authentication and user isolation.

### API Key Validation
The `ApiKeyService` (`Server/src/services/api_key_service.py` [Server/src/services/api_key_service.py:6]()) validates incoming requests against an external validation endpoint (`Server/src/core/config.py` [Server/src/core/config.py:45]()).

Sources: [Server/src/core/config.py:42-52](), [Server/src/main.py:6]()

---

# Page: Transport Layers

# Transport Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/mcp.json](.claude/mcp.json)
- [MCPForUnity/Editor/Helpers/PortManager.cs](MCPForUnity/Editor/Helpers/PortManager.cs)
- [MCPForUnity/Editor/Resources/Editor/ToolStates.cs](MCPForUnity/Editor/Resources/Editor/ToolStates.cs)
- [MCPForUnity/Editor/Resources/Editor/ToolStates.cs.meta](MCPForUnity/Editor/Resources/Editor/ToolStates.cs.meta)
- [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs](MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs](MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs)
- [Server/src/services/tools/__init__.py](Server/src/services/tools/__init__.py)
- [Server/src/transport/legacy/unity_connection.py](Server/src/transport/legacy/unity_connection.py)
- [Server/tests/integration/test_connection_deadline.py](Server/tests/integration/test_connection_deadline.py)
- [Server/tests/integration/test_stdio_custom_tool_sync.py](Server/tests/integration/test_stdio_custom_tool_sync.py)
- [Server/tests/test_focus_nudge.py](Server/tests/test_focus_nudge.py)
- [Server/tests/test_stdio_instance_resolution.py](Server/tests/test_stdio_instance_resolution.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs.meta)

</details>



## Purpose and Scope

This document details the transport mechanisms that facilitate bidirectional communication between AI clients and Unity Editor instances within the Model Context Protocol (MCP) for Unity architecture. It covers protocol framing, connection lifecycles, port management, domain reload recovery, and a technical comparison between the legacy **Stdio** (Direct TCP) and modern **HTTP/WebSocket** (Plugin Hub) transport modes.

---

## Transport Architecture Overview

The system employs a three-tier communication model where the Python MCP server acts as an intermediary bridge between external AI clients (e.g., Claude Desktop, Cursor) and one or more running Unity Editor instances.

Title: "Transport Connectivity Flow"
```mermaid
graph TB
    subgraph "AI Clients"
        Claude["ClaudeDesktop"]
        Cursor["CursorIDE"]
    end
    
    subgraph "Python MCP Server"
        FastMCP["FastMCPFramework"]
        UnityTransport["unity_transport.py<br/>send_with_unity_instance"]
        
        subgraph "Transport Backends"
            LegacySocket["unity_connection.py<br/>UnityConnection"]
            PluginHubWS["plugin_hub.py<br/>PluginHub"]
        end
    end
    
    subgraph "Unity Editor Plugin"
        Dispatcher["TransportCommandDispatcher<br/>MainThreadCoordinator"]
        
        subgraph "Transport Clients"
            StdioBridge["StdioBridgeHost<br/>TcpListener"]
            WSClient["WebSocketTransportClient<br/>PersistentConnection"]
        end
    end
    
    Claude -->|"MCPProtocol"| FastMCP
    Cursor -->|"MCPProtocol"| FastMCP
    
    FastMCP --> UnityTransport
    UnityTransport -->|"StdioMode"| LegacySocket
    UnityTransport -->|"HTTPMode"| PluginHubWS
    
    LegacySocket <-->|"TCPFramed"| StdioBridge
    PluginHubWS <-->|"WebSocketHub"| WSClient
    
    StdioBridge --> Dispatcher
    WSClient --> Dispatcher
```

**Transport Comparison:**

| Transport | Connection Type | Discovery Mechanism | Best For |
|-----------|-----------------|---------------------|----------|
| **Stdio** | Direct TCP Socket | `PortManager` (JSON Registry) | Local development, minimal overhead, CI |
| **HTTP/WebSocket** | WebSocket (`/hub/plugin`) | Persistent WS Registration | Remote hosting, multi-instance routing, stateful resilience |

Sources: [Server/src/transport/legacy/unity_connection.py:31-37](), [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:39-46]()

---

## Stdio Transport (Legacy TCP)

In Stdio mode, the Unity Editor hosts a TCP listener instance while the Python server establishes a direct socket connection based on dynamically discovered ports [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:39-46]().

### StdioBridgeHost Implementation
The `StdioBridgeHost` static class manages the lifecycle of the TCP server within Unity using `[InitializeOnLoad]` [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:38-40](). It handles incoming client connections, validates framing handshakes, and queues commands for execution on the main Unity thread.

- `StartAutoConnect()`: Discovers available ports via `PortManager.GetPortWithFallback()` and starts the TCP listener [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:113-131]().
- `IsBrokerResend()`: Detects whether an incoming payload from a new connection matches an in-flight command (triggered when a broker times out and reconnects), preventing duplicate execution of side-effecting commands [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs:26-33]().

Sources: [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:38-131](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs:26-58]()

### Port Management and Discovery
The `PortManager` class handles dynamic port allocation and persistence to avoid conflicts across multiple concurrent Unity Editor instances [MCPForUnity/Editor/Helpers/PortManager.cs:16-19]().
- **Registry File**: Saves port configurations and project association data under `unity-mcp-port.json` [MCPForUnity/Editor/Helpers/PortManager.cs:28-36]().
- **Busy Port Fallback Window**: When a configured port reports `AddressAlreadyInUse` (commonly due to OS socket release delays after a domain reload), the bridge retries for up to `BusyPortFallbackWindowSeconds` (3.0s) before abandoning it to find a fresh port, preventing client stranding [MCPForUnity/Editor/Helpers/PortManager.cs:67-84]().

Sources: [MCPForUnity/Editor/Helpers/PortManager.cs:16-84]()

### Framing Protocol and Handshake
Communication over the TCP stream requires a strict framing protocol:
1. Upon connection, the bridge writes an ASCII handshake line: `WELCOME UNITY-MCP 1 FRAMING=1\n` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/TestConnectionDeadline.py:40]().
2. The Python `UnityConnection` verifies `FRAMING=1` [Server/src/transport/legacy/unity_connection.py:93-96]().
3. All subsequent messages are prefixed with an 8-bit big-endian unsigned length header (`MaxFrameBytes` = 64 MiB) followed by the JSON payload [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:66]().

Title: "StdioFramingProtocol"
```mermaid
sequenceDiagram
    participant Python as "unity_connection.py"
    participant Unity as "StdioBridgeHost.cs"
    
    Note over Python, Unity: Handshake Phase
    Unity->>Python: "WELCOME UNITY-MCP 1 FRAMING=1\n"
    Python->>Python: Verify "FRAMING=1"
    
    Note over Python, Unity: Request-Response Flow
    Python->>Unity: "[8-byte Length][JSON Payload]"
    Unity->>Unity: HandleClientAsync reads length and exact bytes
    Unity->>Unity: Dispatch via TransportCommandDispatcher
    Unity->>Python: "[8-byte Length][JSON Response]"
```

Sources: [Server/src/transport/legacy/unity_connection.py:73-109](), [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:66]()

---

## WebSocket Transport (Plugin Hub)

The modern transport model shifts Unity to act as a WebSocket client connecting to the Python server's `PluginHub`.

### WebSocketTransportClient
- **Identity Registration**: Captures project metadata (`projectName`, `projectHash`, `unityVersion`) upon connection initialization [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:80-88]().
- **Tool Synchronization**: Pushes tool schemas and enablement states dynamically to the server upon establishing a successful WebSocket session [MCPForUnity/Editor/Resources/Editor/ToolStates.cs:13-74](). In stdio mode, the Python server queries Unity's `get_tool_states` resource to achieve equivalent synchronization [Server/src/services/tools/__init__.py:97-170]().

Sources: [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:73-88](), [MCPForUnity/Editor/Resources/Editor/ToolStates.cs:13-79](), [Server/src/services/tools/__init__.py:97-170]()

---

## Domain Reload & Connection Resilience

Unity script compilation triggers a domain reload, destroying C# runtime state and severing active transport sockets. Specialized handlers ensure graceful teardown and automatic resume.

### Stdio Recovery via StdioBridgeReloadHandler
- **Before Reload**: `StdioBridgeReloadHandler` sets `ResumeStdioAfterReload` in `EditorPrefs`, stops active transports, and writes a heartbeat status file indicating `reloading` so clients remain informed [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:43-89]().
- **After Reload**: Following compilation, it evaluates a retry schedule (`ResumeRetrySchedule`) to restart `StdioBridgeHost` once the editor returns to an idle state [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:19-27, 91-131]().

Title: "DomainReloadLifecycle"
```mermaid
graph TD
    subgraph "Python Server"
        Cmd["ExecuteCommand"]
        Poll["SocketPoll"]
    end
    
    subgraph "Unity Editor"
        Proc["ProcessCommand"]
        Reload["AssemblyReloadEvents.beforeAssemblyReload"]
        Teardown["StdioBridgeHost.Stop"]
        Reboot["InitializeOnLoad / StdioBridgeReloadHandler"]
        Resume["ResumeStdioWithRetriesAsync"]
    end
    
    Cmd --> Proc
    Proc --> Reload
    Reload --> Teardown
    Teardown -.-> Reboot
    Reboot --> Resume
    Resume --> Poll
```

Sources: [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:16-131]()

---

## Lifecycle Management

The `TransportManager` coordinates active transport instances, maintains health states across modes (`TransportState`), and serializes initialization routines to prevent race conditions during domain reloads.

Sources: [MCPForUnity/Editor/Services/Transport/TransportManager.cs:11-118]()

---

# Page: Session and Instance Management

# Session and Instance Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Server/src/services/api_key_service.py](Server/src/services/api_key_service.py)
- [Server/src/services/custom_tool_service.py](Server/src/services/custom_tool_service.py)
- [Server/src/services/resources/unity_instances.py](Server/src/services/resources/unity_instances.py)
- [Server/src/services/tools/debug_request_context.py](Server/src/services/tools/debug_request_context.py)
- [Server/src/services/tools/set_active_instance.py](Server/src/services/tools/set_active_instance.py)
- [Server/src/transport/plugin_hub.py](Server/src/transport/plugin_hub.py)
- [Server/src/transport/unity_instance_middleware.py](Server/src/transport/unity_instance_middleware.py)
- [Server/src/transport/unity_transport.py](Server/src/transport/unity_transport.py)
- [Server/tests/integration/test_api_key_service.py](Server/tests/integration/test_api_key_service.py)
- [Server/tests/integration/test_debug_request_context_diagnostics.py](Server/tests/integration/test_debug_request_context_diagnostics.py)
- [Server/tests/integration/test_domain_reload_resilience.py](Server/tests/integration/test_domain_reload_resilience.py)
- [Server/tests/integration/test_instance_routing_comprehensive.py](Server/tests/integration/test_instance_routing_comprehensive.py)
- [Server/tests/integration/test_middleware_auth_integration.py](Server/tests/integration/test_middleware_auth_integration.py)
- [Server/tests/integration/test_transport_smoke.py](Server/tests/integration/test_transport_smoke.py)
- [Server/tests/test_custom_tool_service_user_scope.py](Server/tests/test_custom_tool_service_user_scope.py)
- [Server/tests/test_transport_characterization.py](Server/tests/test_transport_characterization.py)

</details>



## Purpose and Scope

This document details how Unity MCP tracks and manages persistent connections to multiple Unity Editor instances. It explains the mechanics of `UnityInstanceMiddleware` [Server/src/transport/unity_instance_middleware.py:50-56](), session lifecycle management across WebSocket [Server/src/transport/plugin_hub.py:116-117]() and stdio transports, command routing strategies, and user isolation protocols in remote-hosted mode using `ApiKeyService` [Server/src/services/api_key_service.py:27-31]() and `PluginRegistry` [Server/src/transport/plugin_registry.py:19-19]().

---

## Instance Identity Model

### Project Hash and Name

Each Unity Editor instance is uniquely identified by two components captured on the main thread during transport startup:

1. **Project Name**: Human-readable string derived from Unity's project path utilities.
2. **Project Hash**: A SHA1-based unique identifier generated from the absolute path of the project via `ProjectIdentityUtility.GetProjectHash()` to prevent collisions when multiple projects share the same name.

The server uses the full identifier format (`Name@hash`) internally but also accepts abbreviated hash prefixes or port numbers (in stdio mode) within tools like `set_active_instance` [Server/src/services/tools/set_active_instance.py:27-30]().

Sources:
- [Server/src/services/custom_tool_service.py:181-184]()
- [Server/src/services/tools/set_active_instance.py:27-64]()

---

## Session Lifecycle

### WebSocket Transport Sessions (`PluginHub`)

The `PluginHub` WebSocket endpoint manages persistent connections from Unity plugins.

```mermaid
sequenceDiagram
    participant Unity as "WebSocketTransportClient"
    participant Hub as "PluginHub"
    participant Registry as "PluginRegistry"

    Note over Unity: "StartAsync()"
    Unity->>Hub: "Connect (WS)"
    Hub-->>Unity: "welcome {timeout, keep_alive}"
    
    Unity->>Hub: "register {project_name, project_hash, unity_version}"
    Hub->>Registry: "register(...)"
    Registry->>Registry: "Assign UUID session_id"
    Hub-->>Unity: "registered {session_id}"
    
    loop Heartbeat
        Unity->>Hub: "pong (every 15s)"
    end
    
    Note over Unity: "Domain Reload"
    Unity->>Hub: "Disconnect (Close/Abort)"
    Hub->>Registry: "mark_disconnected(session_id)"
```

**Key Characteristics:**
- **Server-Authoritative IDs**: The `PluginRegistry` assigns a UUID `session_id` upon successful client registration.
- **Heartbeat and Pings**: `PluginHub` sends pings at interval `PING_INTERVAL` (10 seconds) and enforces `PING_TIMEOUT` (20 seconds) before considering a connection dead [Server/src/transport/plugin_hub.py:120-126]().
- **Fast-Fail Commands**: Commands like `read_console`, `get_editor_state`, and `ping` use a short `FAST_FAIL_TIMEOUT` (2.0 seconds) to prevent blocking MCP clients when Unity is compiling or reloading [Server/src/transport/plugin_hub.py:127-134]().

Sources:
- [Server/src/transport/plugin_hub.py:116-150]()
- [Server/src/transport/plugin_registry.py:19-61]()

### Stdio Transport Sessions

Stdio transport utilizes process-local pipes alongside JSON status files written to `~/.unity-mcp/unity-mcp-status-{hash}.json`. The `UnityConnectionPool` scans these files to discover available instances, dropping files older than 30 seconds as stale.

Sources:
- [Server/src/transport/legacy/unity_connection.py:253-283]()

---

## Middleware-Based Routing (`UnityInstanceMiddleware`)

### Architecture and State Storage

The `UnityInstanceMiddleware` class inherits from FastMCP's `Middleware` base and intercepts all tool and resource executions [Server/src/transport/unity_instance_middleware.py:50-56](). It relies on FastMCP's session-scoped state store (`ctx.set_state` and `ctx.get_state`) keyed by `ctx.session_id` to maintain session isolation.

```mermaid
classDiagram
    class Middleware {
        <<FastMCP>>
    }
    class UnityInstanceMiddleware {
        -_ACTIVE_INSTANCE_STATE_KEY: str
        +set_active_instance(ctx, instance_id)
        +get_active_instance(ctx)
        +clear_active_instance(ctx)
        -_discover_instances(ctx)
        -_resolve_instance_value(value, ctx)
    }
    class Context {
        <<FastMCP>>
        +session_id: str
        +set_state(key, value)
        +get_state(key)
    }
    class PluginHub {
        +get_sessions(user_id)
    }

    Middleware <|-- UnityInstanceMiddleware
    UnityInstanceMiddleware --> Context : "Reads/Writes session state"
    UnityInstanceMiddleware --> PluginHub : "Discovers HTTP instances"
```

Sources:
- [Server/src/transport/unity_instance_middleware.py:50-96]()
- [Server/src/transport/unity_instance_middleware.py:97-139]()

### Instance Resolution and Selection

When a tool specifies or requires an instance target, `_resolve_instance_value` evaluates the input against active connections using three strategies:
1. **Port Number**: (Stdio transport only) Translates port integers (e.g., `"6401"`) into `Name@hash` identifiers.
2. **Exact Match**: Matches complete `Name@hash` strings.
3. **Hash Prefix**: Performs a unique prefix match against running instance hashes.

Sources:
- [Server/src/transport/unity_instance_middleware.py:141-225]()
- [Server/src/services/tools/set_active_instance.py:27-64]()

---

## User Isolation in Remote-Hosted Mode

In remote-hosted mode (`http_remote_hosted=true`), `PluginHub` and `ApiKeyService` work together to enforce tenant isolation.

```mermaid
sequenceDiagram
    participant Client as "MCP Client / HTTP Request"
    participant Hub as "PluginHub"
    participant Auth as "ApiKeyService"
    participant Registry as "PluginRegistry"
    participant Middleware as "UnityInstanceMiddleware"

    Client->>Hub: "WebSocket Connect with X-API-Key"
    Hub->>Auth: "validate(api_key)"
    Auth-->>Hub: "ValidationResult(valid=true, user_id='user-1')"
    Hub->>Registry: "register(..., user_id='user-1')"
    
    Client->>Middleware: "Tool Call (e.g. set_active_instance)"
    Middleware->>Hub: "get_sessions(user_id='user-1')"
    Hub-->>Middleware: "Filtered list of user-owned Unity instances"
```

**Implementation Details:**
- **API Key Validation**: `PluginHub.on_connect` inspects the `X-API-Key` header and queries `ApiKeyService.validate()` [Server/src/transport/plugin_hub.py:173-183](). Connections lacking a valid key are closed with status code `1013`.
- **User Association**: `PluginRegistry` binds registered WebSocket connections to the verified `user_id`, ensuring `PluginRegistry.list_sessions(user_id)` only returns instances owned by that tenant.
- **Request Context**: `_resolve_user_id_from_request` extracts the user identity for HTTP transport calls, passing `user_id` through `send_with_unity_instance` [Server/src/transport/unity_transport.py:22-40]().

Sources:
- [Server/src/transport/plugin_hub.py:173-195]()
- [Server/src/services/api_key_service.py:85-110]()
- [Server/src/transport/unity_transport.py:42-63]()

---

## Custom Tool Integration and Request Context

Custom tools managed via `CustomToolService` rely on the active instance stored in the FastMCP context state. 

```mermaid
sequenceDiagram
    participant AI as "AI Client"
    participant ExecTool as "execute_custom_tool"
    participant Middleware as "UnityInstanceMiddleware"
    participant CTS as "CustomToolService"
    participant Hub as "PluginHub"

    AI->>ExecTool: "execute_custom_tool(ctx, tool_name='my_custom_tool')"
    ExecTool->>Middleware: "get_active_instance(ctx)"
    Middleware-->>ExecTool: "ProjectA@hash123"
    
    ExecTool->>CTS: "execute_tool('hash123', 'my_custom_tool', unity_instance, params, user_id)"
    CTS->>Hub: "send_command_for_instance('ProjectA@hash123', 'my_custom_tool', params, user_id)"
    Hub-->>CTS: "MCPResponse"
    CTS-->>AI: "Normalized tool response"
```

**Key Functions:**
- `debug_request_context`: Inspects raw request metadata (`client_id`, `session_id`, `meta`), active instance state, and redacted server arguments (`sys.argv`) for diagnostics [Server/src/services/tools/debug_request_context.py:52-111]().
- `CustomToolService.execute_tool`: Resolves tool definitions and routes execution through `send_with_unity_instance` [Server/src/services/custom_tool_service.py:135-161]().

Sources:
- [Server/src/services/tools/debug_request_context.py:52-111]()
- [Server/src/services/custom_tool_service.py:135-161]()
- [Server/src/transport/unity_transport.py:42-86]()

---

# Page: Communication Protocol

# Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/PortManager.cs](MCPForUnity/Editor/Helpers/PortManager.cs)
- [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs](MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs](MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs)
- [Server/tests/integration/test_edit_normalization_and_noop.py](Server/tests/integration/test_edit_normalization_and_noop.py)
- [Server/tests/integration/test_edit_strict_and_warnings.py](Server/tests/integration/test_edit_strict_and_warnings.py)
- [Server/tests/integration/test_get_sha.py](Server/tests/integration/test_get_sha.py)
- [Server/tests/integration/test_helpers.py](Server/tests/integration/test_helpers.py)
- [Server/tests/integration/test_logging_stdout.py](Server/tests/integration/test_logging_stdout.py)
- [Server/tests/integration/test_telemetry_queue_worker.py](Server/tests/integration/test_telemetry_queue_worker.py)
- [Server/tests/integration/test_transport_framing.py](Server/tests/integration/test_transport_framing.py)
- [Server/tests/test_focus_nudge.py](Server/tests/test_focus_nudge.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs.meta)

</details>



This page defines the wire-level communication protocol used between the Python MCP server and Unity Editor instances. It covers message framing, JSON-RPC payloads, connection lifecycle, and error handling patterns for both HTTP (WebSocket) and Stdio (framed TCP) transport modes.

For high-level transport architecture and mode selection, see [Transport Layers](#3.4). For session routing and multi-instance management, see [Session and Instance Management](#3.5).

---

## Transport Mode Overview

MCP for Unity supports two transport protocols:

| Transport | Unity Component | Server Component | Wire Protocol | Use Case |
|-----------|----------------|------------------|---------------|----------|
| **HTTP** | `WebSocketTransportClient` | `PluginHub` (WebSocket endpoint) | WebSocket (JSON messages) | Cursor, Windsurf, VS Code, web clients, remote-hosted mode |
| **Stdio** | `StdioBridgeHost` | `UnityConnection` (TCP client) | Framed TCP (8-byte header + payload) | Claude Desktop, local CLI, single-instance mode |

In **HTTP mode**, Unity acts as a WebSocket client connecting to the server's endpoint. In **Stdio mode**, Unity acts as a TCP server via `StdioBridgeHost` [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:38-41](), and the Python server connects to it during startup.

Sources: `[MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:38-41]()`

---

## Message Framing

### HTTP Mode (WebSocket)

WebSocket messages use the native WebSocket text frame protocol. Each message is a complete JSON payload with no additional framing.

Sources: `[MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:25-26]()`

---

### Stdio Mode (Framed TCP)

Stdio transport uses a custom framing protocol over TCP to delineate message boundaries:

```
[8-byte header: uint64 little-endian length][payload bytes]
```

| Field | Size | Format | Description |
|-------|------|--------|-------------|
| Length | 8 bytes | `uint64` LE | Payload size in bytes (header not included) |
| Payload | N bytes | UTF-8 JSON | Command/response JSON |

**Maximum frame size:** 64 MB (`MaxFrameBytes = 64UL * 1024 * 1024`) [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:66-66]().

**Handshake:** When a client connects, Unity sends an ASCII handshake line. The Python server strictly requires `FRAMING=1` in this handshake to proceed [Server/tests/integration/test_transport_framing.py:106-106]().

Sources: `[MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:66-66]()`, `[Server/tests/integration/test_transport_framing.py:106-106]()`

---

## Stdio Framing Protocol

```mermaid
sequenceDiagram
    participant PY as "UnityConnection<br/>(unity_connection.py)"
    participant Unity as "StdioBridgeHost<br/>(StdioBridgeHost.cs)"
    
    Note over Unity: "Listening on PortManager (6400+)"
    
    PY->>Unity: "TCP Connect"
    Unity->>PY: "WELCOME UNITY-MCP 1 FRAMING=1\n"
    
    Note over PY: "_send_framed(payload)"
    
    PY->>Unity: "[8 bytes: length=N][N bytes: JSON payload]"
    
    Note over Unity: "ReadFrameAsUtf8Async()"
    
    Unity->>Unity: "Deserialize JSON, enqueue command"
    
    Note over Unity: "Serialize response JSON"
    
    Unity->>PY: "[8 bytes: length=M][M bytes: JSON response]"
    
    Note over PY: "_read_exact(8) -> length"
```

**Frame I/O Handling:** The Unity side enforces a command/frame I/O timeout, defaulting to 5 minutes (`DefaultFrameIOTimeoutMs = 300000`), overridable via the `UNITY_MCP_STDIO_COMMAND_TIMEOUT_MS` environment variable [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:70-73]().

Sources: `[MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:70-73]()`

---

## Connection Lifecycle and Persistence

### Domain Reload Handling
Unity's domain reloads normally terminate active network connections. The bridge implements specific handlers to maintain session continuity:

1. **Persistence:** The `StdioBridgeReloadHandler` uses `EditorPrefs` to store a resume flag (`MCPForUnity.ResumeStdioAfterReload`) [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:60-62]().
2. **Teardown:** Before reload, `OnBeforeAssemblyReload` triggers a synchronous stop of the transport and writes a reloading heartbeat status (`StdioBridgeHost.WriteHeartbeat(true, "reloading")`) [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:72-83]().
3. **Resume:** After reload, `OnAfterAssemblyReload` schedules a retry schedule (`ResumeRetrySchedule`) to restart the transport when the editor is idle [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:19-27](), [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:133-174]().

Sources: `[MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:19-27]()`, `[MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:60-62]()`, `[MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:72-83]`, `[MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:133-174]()`

---

## Broker Resend and Reconnection Handling

When a long-running command outlives the Python broker's patience, the Python side reconnects and resends it. `StdioBridgeHost` checks whether an incoming request matches an in-flight command from another connection using payload comparison and owner identity checks, attaching to the existing execution instead of queueing duplicate work [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs:14-18](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs:31-33]().

Sources: `[TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs:14-18]()`, `[TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs:31-33]()`

---

## Protocol Components Map

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User / AI Assistant"]
    end

    subgraph "Code Entity Space (Python)"
        UC["UnityConnection<br/>(unity_connection.py)"]
    end

    subgraph "Code Entity Space (Unity)"
        SBH["StdioBridgeHost<br/>(StdioBridgeHost.cs)"]
        SRH["StdioBridgeReloadHandler<br/>(StdioBridgeReloadHandler.cs)"]
        PM["PortManager<br/>(PortManager.cs)"]
    end

    User -->|"Tool Call"| UC
    UC -->|"Framed TCP"| SBH
    SBH -->|"Port Binding"| PM
    SRH -->|"Reload Resume"| SBH
```

Sources: `[MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:38-41]()`, `[MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:17-18]()`, `[MCPForUnity/Editor/Helpers/PortManager.cs:18-19]()`

---

# Page: Unity Editor Components

# Unity Editor Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs](MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs)
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs](MCPForUnity/Editor/Constants/EditorPrefKeys.cs)
- [MCPForUnity/Editor/Helpers/AssetPathUtility.cs](MCPForUnity/Editor/Helpers/AssetPathUtility.cs)
- [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs](MCPForUnity/Editor/Helpers/CodexConfigHelper.cs)
- [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs](MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs)
- [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs](MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs)
- [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs](MCPForUnity/Editor/Services/HttpAutoStartHandler.cs)
- [MCPForUnity/Editor/Services/IServerManagementService.cs](MCPForUnity/Editor/Services/IServerManagementService.cs)
- [MCPForUnity/Editor/Services/ServerManagementService.cs](MCPForUnity/Editor/Services/ServerManagementService.cs)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml)
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs](MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs)
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs](MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs)
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs](MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs)

</details>



This page documents the Unity C# implementation of the MCP for Unity Editor package, focusing on the editor window UI, service architecture, and state management systems. For Python server implementation details, see [Python MCP Server](#3.3). For tool handler implementation, see [Command Registry and Dispatch](#4.3). For client configuration implementation, see [Client Configurators](#7.2).

The Unity Editor Components layer provides:
- A UI Toolkit-based editor window for configuration and monitoring.
- A service locator architecture for dependency injection.
- State persistence using `EditorPrefs` and `SessionState`.
- Configuration helpers for JSON/TOML client setup.
- Section controllers for modular UI management.

---

## Main Editor Window Architecture

The `MCPForUnityEditorWindow` class serves as the primary entry point for Unity Editor integration [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:24-25](). It coordinates multiple section controllers, manages UI lifecycle, and handles domain reload scenarios.

### Component Hierarchy

The following diagram maps the high-level UI structure to the specific C# classes and UXML templates used in the implementation.

**Unity Editor UI to Code Entity Map**

```mermaid
graph TD
    MenuSystem["Unity Menu System<br/>'Window > MCP For Unity'"]
    
    EditorWindow["MCPForUnityEditorWindow<br/>EditorWindow subclass"]
    
    subgraph "Section Controllers"
        ConnectionSection["McpConnectionSection<br/>Transport & status"]
        ClientConfigSection["McpClientConfigSection<br/>Client selection"]
        ValidationSection["McpValidationSection<br/>Script validation"]
        AdvancedSection["McpAdvancedSection<br/>Server settings"]
        ToolsSection["McpToolsSection<br/>Tool registry"]
        ResourcesSection["McpResourcesSection<br/>Resource registry"]
        AssetGenSection["McpAssetGenSection<br/>AI Generation"]
    end
    
    subgraph "UI Templates"
        MainUXML["MCPForUnityEditorWindow.uxml"]
        SectionUXMLs["Section-specific .uxml files"]
        StyleSheets["Common.uss<br/>MCPForUnityEditorWindow.uss"]
    end
    
    subgraph "Services"
        ServiceLocator["MCPServiceLocator<br/>Singleton service registry"]
    end
    
    MenuSystem -->|ShowWindow| EditorWindow
    EditorWindow -->|CreateGUI| MainUXML
    EditorWindow -->|Initialize| ConnectionSection
    EditorWindow -->|Initialize| ClientConfigSection
    EditorWindow -->|Initialize| ValidationSection
    EditorWindow -->|Initialize| AdvancedSection
    EditorWindow -->|Initialize| ToolsSection
    EditorWindow -->|Initialize| ResourcesSection
    EditorWindow -->|Initialize| AssetGenSection
    
    MainUXML --> SectionUXMLs
    MainUXML --> StyleSheets
    
    ConnectionSection -->|Access| ServiceLocator
    ClientConfigSection -->|Access| ServiceLocator
    AdvancedSection -->|Access| ServiceLocator
```

**Sources:**
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:27-33]()
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:147-189]()
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:20-21]()

### Window Lifecycle Management

The editor window follows Unity's `EditorWindow` lifecycle with custom domain reload handling:

| Lifecycle Phase | Methods | Responsibilities |
|----------------|---------|------------------|
| **Initialization** | `CreateGUI()` | Load UXML templates, instantiate section controllers, apply stylesheets [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:147-189]() |
| **Enable** | `OnEnable()` | Register `EditorApplication.update` callback, add to `OpenWindows` set [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:52-60]() |
| **Update** | `OnEditorUpdate()` | Throttled connection status polling and update checks [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:56-59]() |
| **Focus** | `OnFocus()` | Refresh all section data, debounced to 0.5 seconds [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:56-57]() |
| **Disable** | `OnDisable()` | Unregister callbacks, remove from `OpenWindows` [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:52-52]() |

The window uses a `guiCreated` flag to prevent duplicate GUI construction after domain reloads [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:53-53]().

For details, see [Editor Window UI](#4.1).

---

## Section Controllers

Each section controller manages a specific area of functionality, following a consistent initialization pattern.

### Connection Section

The `McpConnectionSection` manages transport protocol selection (`HTTPLocal`, `HTTPRemote`, or `Stdio`), connection lifecycle, and server management [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:20-28]().

- **Transport Selection**: Updates `HttpTransportScope` based on selection [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:136-151]().
- **Remote Auth**: Displays API key fields for `HTTPRemote` using `EditorPrefKeys.ApiKey` [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:112-117]().

**Sources:**
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:20-28]()
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:136-151]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:67-67]()

### Advanced Section

The `McpAdvancedSection` exposes settings for:
- **UVX Path**: Manual override for the `uvx` executable [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:20-23]().
- **Server Source**: Custom Git URL or local path for the Python server [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:24-26]().
- **Package Deployment**: Tools to swap the local package with a dev source.

**Sources:**
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:20-47]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:22-30]()

---

## Service Architecture

The codebase uses a service locator pattern implemented by `MCPServiceLocator` for dependency injection without standard DI containers.

### Service Registry Map

**System Services to Code Entity Map**

```mermaid
graph LR
    subgraph "Service Locator"
        Locator["MCPServiceLocator"]
    end

    subgraph "Core Services"
        Server["IServerManagementService<br/>(ServerManagementService)"]
        Client["IClientConfigurationService<br/>(ClientConfigurationService)"]
        Cache["EditorConfigurationCache"]
    end

    Locator -->|Server| Server
    Locator -->|Client| Client
    Locator -->|Cache| Cache
```

**Sources:**
- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:58-64]()
- [MCPForUnity/Editor/Services/ServerManagementService.cs:17-25]()

### Server Management Service

The `ServerManagementService` manages the lifecycle of the local Python server. It handles process detection, PID file management, and terminal launching [MCPForUnity/Editor/Services/ServerManagementService.cs:17-25]().

- **Process Detection**: Validates if a server is running using instance tokens to avoid PID reuse conflicts [MCPForUnity/Editor/Services/ServerManagementService.cs:89-121]().
- **Cache Management**: Clearing the `uvx` cache via `ClearUvxCache()` to force fresh server installs [MCPForUnity/Editor/Services/ServerManagementService.cs:142-161]().

For details, see [Service Architecture](#4.2).

**Sources:**
- [MCPForUnity/Editor/Services/ServerManagementService.cs:17-52]()
- [MCPForUnity/Editor/Services/ServerManagementService.cs:89-121]()

---

## Command Dispatch and State Management

The command registry maps tool names to C# handlers, while the `TransportCommandDispatcher` coordinates thread-safe execution on the Unity main thread using `PendingCommand` queues.

State persistence relies heavily on `EditorPrefs` encapsulated by keys defined in `EditorPrefKeys` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:4-90]() and cached via `EditorConfigurationCache` to minimize disk read overhead during high-frequency checks. Domain reloads are handled gracefully to resume active sessions where applicable.

For details, see [Command Registry and Dispatch](#4.3) and [Editor State Management](#4.4).

---

## Child Pages

For more detail on specific editor subsystems, see:
- [Editor Window UI](#4.1) — Detailed UXML/USS structure and section controllers.
- [Service Architecture](#4.2) — Service locator implementation and lifecycle management.
- [Command Registry and Dispatch](#4.3) — Handling tools and main-thread execution.
- [Editor State Management](#4.4) — Persistence, domain reloads, and `EditorPrefs`.

---

# Page: Editor Window UI

# Editor Window UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Dependencies/UvInstaller.cs](MCPForUnity/Editor/Dependencies/UvInstaller.cs)
- [MCPForUnity/Editor/Dependencies/UvInstaller.cs.meta](MCPForUnity/Editor/Dependencies/UvInstaller.cs.meta)
- [MCPForUnity/Editor/Helpers/BlenderDetection.cs](MCPForUnity/Editor/Helpers/BlenderDetection.cs)
- [MCPForUnity/Editor/Helpers/BlenderDetection.cs.meta](MCPForUnity/Editor/Helpers/BlenderDetection.cs.meta)
- [MCPForUnity/Editor/Windows/Components/AssetGen.meta](MCPForUnity/Editor/Windows/Components/AssetGen.meta)
- [MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.cs](MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.cs)
- [MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.cs.meta](MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.cs.meta)
- [MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.uxml](MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.uxml)
- [MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.uxml.meta](MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.uxml.meta)
- [MCPForUnity/Editor/Windows/Components/Branding.meta](MCPForUnity/Editor/Windows/Components/Branding.meta)
- [MCPForUnity/Editor/Windows/Components/Branding/OceanMark.cs](MCPForUnity/Editor/Windows/Components/Branding/OceanMark.cs)
- [MCPForUnity/Editor/Windows/Components/Branding/OceanMark.cs.meta](MCPForUnity/Editor/Windows/Components/Branding/OceanMark.cs.meta)
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.uxml](MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.uxml)
- [MCPForUnity/Editor/Windows/Components/Common.uss](MCPForUnity/Editor/Windows/Components/Common.uss)
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uss](MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uss)
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uxml](MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uxml)
- [MCPForUnity/Editor/Windows/MCPSetupWindow.uss](MCPForUnity/Editor/Windows/MCPSetupWindow.uss)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/BlenderDetectionTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/BlenderDetectionTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/BlenderDetectionTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/BlenderDetectionTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/Characterization/Windows_Characterization.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/Characterization/Windows_Characterization.cs)

</details>



## Purpose and Scope

This page documents the Unity Editor window interface for MCP for Unity, which provides the primary UI for configuring and managing the MCP bridge. The window is composed of multiple specialized sections that handle transport configuration, AI client setup, validation, advanced settings, and manual tool operations.

For information about the underlying service architecture that the UI interacts with, see [Service Architecture](#4.2). For details about transport protocols and connection management, see [Transport Layers](#3.4).

Sources: `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs`

## Window Architecture

The editor window follows a tabbed panel architecture where a single `MCPForUnityEditorWindow` class coordinates multiple section controllers (`McpConnectionSection`, `McpClientConfigSection`, `McpAdvancedSection`, `McpToolsSection`, `McpResourcesSection`, `McpAssetGenSection`). Each section controller manages its own UI state, event handling, and service interactions using UI Toolkit `VisualElement` containers defined in UXML templates (`MCPForUnityEditorWindow.uxml`) and styled with USS stylesheets (`MCPForUnityEditorWindow.uss`, `Common.uss`).

**Diagram: Editor Window Component Structure (Code Entity Space Bridge)**

```mermaid
graph TB
    subgraph UI["Window and Styling Layer"]
        Window["MCPForUnityEditorWindow"]
        Uxml["MCPForUnityEditorWindow.uxml"]
        Uss["MCPForUnityEditorWindow.uss & Common.uss"]
        Brand["OceanMark"]
    end
    
    subgraph Panels["UI Toolkit Containers"]
        ClientsPanel["clients-panel"]
        DepsPanel["deps-panel"]
        AdvancedPanel["advanced-panel"]
        ToolsPanel["tools-panel"]
        ResourcesPanel["resources-panel"]
        AssetGenPanel["assetgen-panel"]
    end
    
    subgraph Controllers["Section Controllers"]
        Connection["McpConnectionSection"]
        ClientConfig["McpClientConfigSection"]
        Validation["McpValidationSection"]
        Advanced["McpAdvancedSection"]
        Tools["McpToolsSection"]
        Resources["McpResourcesSection"]
        AssetGen["McpAssetGenSection"]
    end
    
    subgraph Services["Service Layer"]
        BridgeControl["BridgeControlService"]
        ClientService["ClientConfigurationService"]
        ServerMgmt["ServerManagementService"]
        Prefs["AssetGenPrefs & SecureKeyStore"]
    end
    
    Window --> Uxml
    Window --> Uss
    Window --> Brand
    Window --> ClientsPanel
    Window --> DepsPanel
    Window --> AdvancedPanel
    Window --> ToolsPanel
    Window --> ResourcesPanel
    Window --> AssetGenPanel
    
    ClientsPanel --> Connection
    ClientsPanel --> ClientConfig
    DepsPanel --> Validation
    AdvancedPanel --> Advanced
    ToolsPanel --> Tools
    ResourcesPanel --> Resources
    AssetGenPanel --> AssetGen
    
    Connection --> BridgeControl
    Connection --> ServerMgmt
    ClientConfig --> ClientService
    AssetGen --> Prefs
```

Sources: `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs`, `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uxml`, `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uss`, `MCPForUnity/Editor/Windows/Components/Branding/OceanMark.cs`

### Window Lifecycle

The window uses Unity's UIElements framework with UXML templates for layout and USS stylesheets for styling. The window initialization sequence proceeds as follows:

| Phase | Description | Code Reference |
|-------|-------------|----------------|
| **Template Loading** | Loads main UXML and USS files from package paths | `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs` |
| **Section Instantiation** | Creates section controllers and injects brand mark (`OceanMark`) | `MCPForUnity/Editor/Windows/Components/Branding/OceanMark.cs` |
| **Event Wiring** | Connects inter-section callbacks and toolbar toggles | `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uxml` |
| **Initial Refresh** | Populates UI elements with state from `EditorPrefs` | `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs` |

The window maintains singleton management through a static `OpenWindows` collection to track active instances and coordinate health verification.

Sources: `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs`, `MCPForUnity/Editor/Windows/Components/Branding/OceanMark.cs`

## Connection Section

The `McpConnectionSection` manages transport protocol selection, server lifecycle, and session status. It serves as the primary control panel for establishing and monitoring the MCP bridge connection.

**Diagram: Connection Section State Machine**

```mermaid
stateDiagram-v2
    [*] --> TransportSelection
    
    TransportSelection --> HTTPLocal: "useHttpTransport=true<br/>scope=local"
    TransportSelection --> HTTPRemote: "useHttpTransport=true<br/>scope=remote"
    TransportSelection --> Stdio: "useHttpTransport=false"
    
    HTTPLocal --> ServerNotRunning: "Check IsLocalHttpServerReachable()"
    ServerNotRunning --> ServerStarting: "Click Start Server"
    ServerStarting --> ServerRunning: "Server probe succeeds"
    ServerRunning --> SessionStarting: "Start Session"
    SessionStarting --> SessionActive: "BridgeControl.StartAsync()"
    SessionActive --> HealthChecking: "VerifyBridgeConnectionAsync()"
    HealthChecking --> Healthy: "PingSucceeded=true"
    HealthChecking --> Unhealthy: "HandshakeValid=false"
    
    SessionActive --> SessionStopped: "End Session"
    ServerRunning --> ServerStopped: "Stop Server"
    ServerStopped --> ServerNotRunning
    SessionStopped --> ServerRunning
    
    HTTPRemote --> SessionStarting
    Stdio --> SessionStarting
```

Sources: `MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs`

### Transport Protocol Selection

The section uses a transport protocol enum to represent HTTP Local, HTTP Remote, and Stdio modes. Selections persist to `EditorPrefKeys.UseHttpTransport` and `EditorPrefKeys.HttpTransportScope`.

Sources: `MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs`, `MCPForUnity/Editor/Constants/EditorPrefKeys.cs`

## Client Configuration Section

The `McpClientConfigSection` manages AI client setup through a dropdown of detected clients and per-client configuration flows defined in `McpClientConfigSection.uxml`.

### Client Status Checking

Configurators verify and optionally auto-fix client configurations. Status is checked asynchronously on background threads to prevent UI blocking, updating visual status indicators (`.status-dot`, `.status-text`) defined in `Common.uss`.

Sources: `MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.uxml`, `MCPForUnity/Editor/Windows/Components/Common.uss`

## AssetGen Section

The `McpAssetGenSection` manages AI provider configuration for 3D model, 2D image, and audio generation (`McpAssetGenSection.cs`, `McpAssetGenSection.uxml`). This section is strictly for configuration (API keys, preferences); generation is triggered via tools or CLI.

| Component | Role | Code Entity |
|-----------|------|-------------|
| **Secure Key Storage** | Stores provider keys in OS-native vault | `SecureKeyStore` |
| **Provider Toggle** | Enables/disables specific AI providers | `AssetGenPrefs.SetProviderEnabled` |
| **Format Dropdown** | Sets default container (`glb`, `fbx`, `obj`) | `AssetGenPrefs.DefaultFormat` |
| **Output Root** | Folder for generated assets | `AssetGenPrefs.OutputRoot` |

Sources: `MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.cs`, `MCPForUnity/Editor/Windows/Components/AssetGen/McpAssetGenSection.uxml`

## Advanced Settings Section

The `McpAdvancedSection` exposes developer-oriented settings and diagnostics, including `UvxPathOverride`, `GitUrlOverride`, `DebugLogs`, `LogRecordEnabled`, and `AllowLanHttpBind`.

Sources: `MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs`

### Package Deployment (Dev Mode)

The Advanced section includes utilities for local package development, allowing developers to deploy the local package source to a target project and restore it from backups.

Sources: `MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs`

## Tools and Resources Sections

### Tools Section
Provides manual tool invocation UI for testing and debugging. It lazy-loads on first tab selection from `MCPForUnityEditorWindow.uxml` to avoid startup overhead.

### Resources Section
Displays available `mcpforunity://` URI resources and their current states. Like the Tools section, it lazy-loads on selection.

Sources: `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uxml`

## UI Organization (UXML/USS)

The UI is built using Unity's **UI Toolkit**. 

- **Layout**: Defined in `.uxml` files using hierarchical `VisualElement` structures (`MCPForUnityEditorWindow.uxml`, `McpClientConfigSection.uxml`, `McpAssetGenSection.uxml`).
- **Styling**: Centralized in `Common.uss` for shared components (buttons, status dots, section titles) and specific `.uss` files (`MCPForUnityEditorWindow.uss`, `MCPSetupWindow.uss`) for window-specific overrides.

**Key CSS Classes:**
- `.section`: Standard container with border and background (`Common.uss`)
- `.status-dot`: Circular indicator for connection/health states (`Common.uss`)
- `.primary-button`: Large green button for recommended actions (`Common.uss`)

Sources: `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uxml`, `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.uss`, `MCPForUnity/Editor/Windows/Components/Common.uss`, `MCPForUnity/Editor/Windows/MCPSetupWindow.uss`

## EditorPrefs Management Window

A dedicated `EditorPrefsWindow` provides a searchable interface to all `EditorPrefKeys` used by the package, facilitating rapid debugging and manual state correction. Characterization tests (`WindowsCharacterizationTests`) ensure UI component stability and type-detection correctness (`EditorPrefType`).

**Diagram: EditorPrefs Management Flow (Code Entity Space Bridge)**

```mermaid
graph LR
    User["User Interaction<br/>(VisualElement)"] --> Search["searchField.RegisterValueChangedCallback"]
    Search --> Refresh["EditorPrefsWindow.RefreshPrefs()"]
    Refresh --> Load["EditorPrefs.GetString / GetInt / GetBool"]
    Load --> UI["CreateItemUI()"]
    UI --> Edit["saveButton.clicked Event"]
    Edit --> Save["EditorPrefs.SetString / SetInt / SetBool"]
```

Sources: `TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/Characterization/Windows_Characterization.cs`, `MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs`

---

# Page: Service Architecture

# Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Services/IPackageDeploymentService.cs](MCPForUnity/Editor/Services/IPackageDeploymentService.cs)
- [MCPForUnity/Editor/Services/IPackageDeploymentService.cs.meta](MCPForUnity/Editor/Services/IPackageDeploymentService.cs.meta)
- [MCPForUnity/Editor/Services/IPackageUpdateService.cs](MCPForUnity/Editor/Services/IPackageUpdateService.cs)
- [MCPForUnity/Editor/Services/IPackageUpdateService.cs.meta](MCPForUnity/Editor/Services/IPackageUpdateService.cs.meta)
- [MCPForUnity/Editor/Services/MCPServiceLocator.cs](MCPForUnity/Editor/Services/MCPServiceLocator.cs)
- [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs](MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs)
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs](MCPForUnity/Editor/Services/PackageDeploymentService.cs)
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs.meta](MCPForUnity/Editor/Services/PackageDeploymentService.cs.meta)
- [MCPForUnity/Editor/Services/PackageUpdateService.cs](MCPForUnity/Editor/Services/PackageUpdateService.cs)
- [MCPForUnity/Editor/Services/PackageUpdateService.cs.meta](MCPForUnity/Editor/Services/PackageUpdateService.cs.meta)
- [MCPForUnity/Editor/Services/Server/ITerminalLauncher.cs](MCPForUnity/Editor/Services/Server/ITerminalLauncher.cs)
- [MCPForUnity/Editor/Services/Server/TerminalLauncher.cs](MCPForUnity/Editor/Services/Server/TerminalLauncher.cs)
- [MCPForUnity/Runtime/Helpers.meta](MCPForUnity/Runtime/Helpers.meta)
- [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs.meta](MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/McpEditorShutdownCleanupTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/McpEditorShutdownCleanupTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/McpEditorShutdownCleanupTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/McpEditorShutdownCleanupTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/TerminalLauncherTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/TerminalLauncherTests.cs)
- [tools/prepare_unity_asset_store_release.py](tools/prepare_unity_asset_store_release.py)

</details>



## Purpose and Scope

This document details the service-oriented architecture of the Unity Editor plugin, focusing on the **Service Locator pattern**, core service implementations, and lifecycle management. The service layer decouples UI components from underlying business logic, enabling testability, modularity, and clean separation of concerns.

For information about UI components interacting with these services, see [Editor Window UI](). For details on command execution and tool routing, see [Command Registry and Dispatch]().

Sources:
- [MCPForUnity/Editor/Services/MCPServiceLocator.cs:1-12]()

---

## MCPServiceLocator and Registration Pattern

The Unity MCP plugin uses a static service locator (`MCPServiceLocator`) to manage and expose singleton service instances to the rest of the Editor codebase [MCPForUnity/Editor/Services/MCPServiceLocator.cs:11-36]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ServiceLocator[""ServiceLocatorPattern""]
        LifecycleManagement[""ServiceLifecycleAndReset""]
    end

    subgraph "CodeEntitySpace"
        Locator["MCPServiceLocator.cs"]
        BridgeSvc["BridgeControlService.cs"]
        ClientSvc["ClientConfigurationService.cs"]
        ServerSvc["ServerManagementService.cs"]
        UpdateSvc["PackageUpdateService.cs"]
        DeploySvc["PackageDeploymentService.cs"]
    end

    ServiceLocator --> Locator
    LifecycleManagement --> Locator
    Locator --> BridgeSvc
    Locator --> ClientSvc
    Locator --> ServerSvc
    Locator --> UpdateSvc
    Locator --> DeploySvc
```

**Sources:**
- [MCPForUnity/Editor/Services/MCPServiceLocator.cs:11-97]()

---

## Core Service Implementations

### ClientConfigurationService

Manages auto-configuration of external MCP clients (such as Claude Desktop, Cursor, or VS Code) and handles transport coercion logic [MCPForUnity/Editor/Services/ClientConfigurationService.cs:13-145]().

Sources:
- [MCPForUnity/Editor/Services/ClientConfigurationService.cs:13-145]()

### EditorConfigurationCache

Acts as an in-memory cache for frequently accessed `EditorPrefs` settings, minimizing disk reads and raising change notifications when configurations are modified [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:7-89]().

Sources:
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:7-89]()

### ServerManagementService

Controls the local Python FastMCP server lifecycle, handling process startup, socket checks, PID tracking via `IPidFileManager`, and `uvx` cache resets [MCPForUnity/Editor/Services/ServerManagementService.cs:17-173]().

Sources:
- [MCPForUnity/Editor/Services/ServerManagementService.cs:17-173]()

### PackageUpdateService and PackageDeploymentService

`PackageUpdateService` checks GitHub and Asset Store version metadata [MCPForUnity/Editor/Services/PackageUpdateService.cs:15-151](), while `PackageDeploymentService` handles local package staging, backup creation, and in-place deployment workflows [MCPForUnity/Editor/Services/PackageDeploymentService.cs:14-183]().

Sources:
- [MCPForUnity/Editor/Services/IPackageUpdateService.cs:6-62]()
- [MCPForUnity/Editor/Services/PackageUpdateService.cs:15-151]()
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:14-183]()

### TerminalLauncher and McpEditorShutdownCleanup

`TerminalLauncher` provides cross-platform command execution via platform-specific terminal windows or background headless processes [MCPForUnity/Editor/Services/Server/TerminalLauncher.cs:12-78](). `McpEditorShutdownCleanup` performs best-effort resource cleanup when the editor quits, stopping transports and unmanaged local servers [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs:16-69]().

Sources:
- [MCPForUnity/Editor/Services/Server/TerminalLauncher.cs:12-78]()
- [MCPForUnity/Editor/Services/Server/ITerminalLauncher.cs:9-33]()
- [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs:16-69]()

---

## Service Interaction Patterns

The following diagram illustrates how UI layers and service locators interact with underlying infrastructure and update managers.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UIInteraction[""UIComponentInteraction""]
        UpdateChecking[""PackageUpdateWorkflow""]
    end

    subgraph "CodeEntitySpace"
        Locator["MCPServiceLocator.cs"]
        UpdateService["PackageUpdateService.cs"]
        TerminalService["TerminalLauncher.cs"]
        CleanupService["McpEditorShutdownCleanup.cs"]
    end

    UIInteraction --> Locator
    Locator --> UpdateService
    UpdateService --> TerminalService
    CleanupService --> TerminalService
```

**Sources:**
- [MCPForUnity/Editor/Services/MCPServiceLocator.cs:25-36]()
- [MCPForUnity/Editor/Services/PackageUpdateService.cs:29-83]()
- [MCPForUnity/Editor/Services/Server/TerminalLauncher.cs:29-78]()
- [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs:35-68]()

---

## Domain Reload, Persistence, and Shutdown Cleanup

Services are ephemeral and re-instantiated upon domain reloads. Persistent state relies on `EditorPrefs` and session tracking.

| Subsystem | Storage Mechanism | Recovery Strategy |
|-----------|-------------------|-------------------|
| **Global Settings** | `EditorPrefs` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:7-89]() | Cached via `EditorConfigurationCache` on access. |
| **Server State** | PID Files [MCPForUnity/Editor/Services/ServerManagementService.cs:48-49]() | `ServerManagementService` associates with active local processes. |
| **Shutdown Cleanup** | `EditorApplication.quitting` [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs:23-23]() | `McpEditorShutdownCleanup` safely terminates active transports and local background servers. |

Sources:
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:7-89]()
- [MCPForUnity/Editor/Services/ServerManagementService.cs:48-49]()
- [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs:16-69]()

---

# Page: Command Registry and Dispatch

# Command Registry and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/ScreenshotPreferences.cs](MCPForUnity/Editor/Helpers/ScreenshotPreferences.cs)
- [MCPForUnity/Editor/Helpers/ScreenshotPreferences.cs.meta](MCPForUnity/Editor/Helpers/ScreenshotPreferences.cs.meta)
- [MCPForUnity/Editor/Services/IToolDiscoveryService.cs](MCPForUnity/Editor/Services/IToolDiscoveryService.cs)
- [MCPForUnity/Editor/Services/ToolDiscoveryService.cs](MCPForUnity/Editor/Services/ToolDiscoveryService.cs)
- [MCPForUnity/Editor/Services/Transport/IMcpTransportClient.cs](MCPForUnity/Editor/Services/Transport/IMcpTransportClient.cs)
- [MCPForUnity/Editor/Tools/Animation/ClipCreate.cs](MCPForUnity/Editor/Tools/Animation/ClipCreate.cs)
- [MCPForUnity/Editor/Tools/CommandRegistry.cs](MCPForUnity/Editor/Tools/CommandRegistry.cs)
- [MCPForUnity/Editor/Tools/ExecuteMenuItem.cs](MCPForUnity/Editor/Tools/ExecuteMenuItem.cs)
- [MCPForUnity/Editor/Tools/McpForUnityToolAttribute.cs](MCPForUnity/Editor/Tools/McpForUnityToolAttribute.cs)
- [MCPForUnity/Editor/Windows/Components/Tools/McpToolsSection.cs](MCPForUnity/Editor/Windows/Components/Tools/McpToolsSection.cs)
- [Server/src/models/models.py](Server/src/models/models.py)
- [Server/src/transport/legacy/port_discovery.py](Server/src/transport/legacy/port_discovery.py)
- [TestProjects/UnityMCPTests/Assets/Temp.meta](TestProjects/UnityMCPTests/Assets/Temp.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ToolDiscoveryServiceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ToolDiscoveryServiceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ToolDiscoveryServiceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ToolDiscoveryServiceTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/Editor.meta](TestProjects/UnityMCPTests/Assets/Tests/Editor.meta)

</details>



## Purpose and Scope

The Command Registry and Dispatch system provides the execution pipeline for the MCP for Unity plugin. It manages the mapping between Model Context Protocol (MCP) tool and resource names and their corresponding C# handler implementations. This system ensures that all incoming commands from the Python server are safely marshaled to the Unity main thread, executed against the Unity Engine API, and their results serialized back to the transport layer.

Key components include:
- **`CommandRegistry`**: The central lookup table for tool and resource handlers discovered via reflection [MCPForUnity/Editor/Tools/CommandRegistry.cs:35-40]().
- **`ToolDiscoveryService`**: Discovers tool metadata via Unity's `TypeCache` and manages tool-enabled preferences [MCPForUnity/Editor/Services/ToolDiscoveryService.cs:12-14]().
- **`TransportCommandDispatcher`**: The coordination layer that manages main-thread execution and command queuing [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:15-25]().
- **`EditorStateCache`**: Provides a high-speed, thread-safe snapshot of Unity's readiness to prevent command execution during unsafe states like compilation [MCPForUnity/Editor/Services/EditorStateCache.cs:18-19]().

Sources: [MCPForUnity/Editor/Tools/CommandRegistry.cs:35-40](), [MCPForUnity/Editor/Services/ToolDiscoveryService.cs:12-14](), [MCPForUnity/Editor/Services/EditorStateCache.cs:18-19]()

## System Architecture

The dispatch system bridges the gap between the asynchronous transport layer (WebSocket/Stdio) and Unity's single-threaded API requirement.

Title: Command Dispatch Architecture
```mermaid
graph TB
    subgraph "Transport Layer (Background Threads)"
        WSTransport["WebSocketTransportClient"]
        StdioHost["StdioBridgeHost"]
    end
    
    subgraph "Dispatch Coordination"
        Dispatcher["TransportCommandDispatcher"]
        PendingQueue["PendingCommand Queue<br/>(Dictionary)"]
        MainThreadPump["EditorApplication.update<br/>(Main Thread Loop)"]
        ReloadHandler["StdioBridgeReloadHandler / HttpBridgeReloadHandler"]
    end
    
    subgraph "Execution Layer (Main Thread)"
        Registry["CommandRegistry"]
        Handlers["Tool Handlers<br/>(ManageGameObject, etc.)"]
        StateCache["EditorStateCache"]
    end

    WSTransport -->|"ExecuteCommandJsonAsync"| Dispatcher
    StdioHost -->|"ExecuteCommandJsonAsync"| Dispatcher
    Dispatcher -->|"Enqueue"| PendingQueue
    MainThreadPump -->|"ProcessQueue"| Dispatcher
    Dispatcher -.->|"Check Readiness"| StateCache
    Dispatcher -->|"GetHandler"| Registry
    Registry -->|"Invoke"| Handlers
    Handlers -->|"Result"| Dispatcher
    Dispatcher -->|"Complete Task"| WSTransport
    ReloadHandler -->|"Resume State"| Dispatcher
```

Sources: [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:15-25](), [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:56-57](), [MCPForUnity/Editor/Services/EditorStateCache.cs:18-22]()

## Command Registry

The `CommandRegistry` is a static registry that maps string identifiers (e.g., `manage_gameobject`) to handler delegates. It supports both synchronous and asynchronous handlers via the `HandlerInfo` wrapper [MCPForUnity/Editor/Tools/CommandRegistry.cs:18-32]().

### Initialization and Discovery
The registry is initialized via `CommandRegistry.Initialize()`, which triggers a scan of all loaded assemblies using Unity's precomputed `TypeCache` index [MCPForUnity/Editor/Tools/CommandRegistry.cs:47-53](), [MCPForUnity/Editor/Tools/CommandRegistry.cs:74-78](). It identifies tools marked with `[McpForUnityTool]` and resources marked with `[McpForUnityResource]` [MCPForUnity/Editor/Tools/CommandRegistry.cs:89-102]().

| Feature | Description |
| :--- | :--- |
| **Safety Check** | Skips scanning if running in an `AssetImportWorker` process to prevent Mono crashes during domain reloads [MCPForUnity/Editor/Tools/CommandRegistry.cs:67-70](). |
| **Stable Ordering** | Orders types by `FullName` using `StringComparer.Ordinal` to ensure deterministic name collision resolution across domain reloads [MCPForUnity/Editor/Tools/CommandRegistry.cs:89-94](). |
| **Naming** | Automatically converts class names to snake_case (e.g., `ManageGameObject` -> `manage_gameobject`) if no explicit name is provided in `McpForUnityToolAttribute` [MCPForUnity/Editor/Tools/McpForUnityToolAttribute.cs:61-68](). |
| **Handler Support** | Supports both `Func<JObject, object>` (Sync) and `Func<JObject, Task<object>>` (Async) delegates via `HandlerInfo` [MCPForUnity/Editor/Tools/CommandRegistry.cs:20-22](). |

Sources: [MCPForUnity/Editor/Tools/CommandRegistry.cs:18-32](), [MCPForUnity/Editor/Tools/CommandRegistry.cs:47-70](), [MCPForUnity/Editor/Tools/CommandRegistry.cs:89-102](), [MCPForUnity/Editor/Tools/McpForUnityToolAttribute.cs:61-68]()

## Transport Command Dispatcher

The `TransportCommandDispatcher` is the engine that drives command execution. It is decorated with `[InitializeOnLoad]` to ensure it starts with the Unity Editor.

### The Dispatch Lifecycle

1.  **Command Entry**: A transport client calls `ExecuteCommandJsonAsync(json, token)`.
2.  **Queuing**: The command is wrapped in a `PendingCommand` object and added to a static dictionary with a unique GUID.
3.  **Main Thread Nudge**: The dispatcher calls `EditorApplication.QueuePlayerLoopUpdate()` to ensure the Editor processes the next frame even if it is currently unfocused.
4.  **Processing**: During `EditorApplication.update`, the `ProcessQueue()` method iterates through pending commands.
5.  **Execution**: The dispatcher retrieves the handler from the `CommandRegistry` and executes it. If the handler is async, it is awaited.

### Domain Reload Handling
The system uses `StdioBridgeReloadHandler` and `HttpBridgeReloadHandler` to maintain session continuity during Unity C# recompilation.
- **Persistence**: Resume intent is stored in `SessionState` for HTTP [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:21-22]() or `EditorPrefs` for Stdio [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:61-62]().
- **Teardown**: A synchronous `ForceStop` is called via `TransportManager` before the assembly reload to prevent socket orphaning [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:80-81](), [MCPForUnity/Editor/Services/Transport/TransportManager.cs:149-153]().
- **Resumption**: The `ResumeRetrySchedule` provides a series of backoff delays (0s, 1s, 3s, 5s, 10s, 30s) to restart the bridge once the editor is no longer busy [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:23-31]().

Sources: [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:16-17](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:13-14](), [MCPForUnity/Editor/Services/Transport/TransportManager.cs:93-94]()

## Execution Flow: Natural Language to Code Entity

This diagram traces how a natural language request from an AI (e.g., "Modify a ScriptableObject") flows through the dispatch system to specific C# entities.

Title: End-to-End Command Flow
```mermaid
sequenceDiagram
    participant AI as AIClient
    participant Py as FastMCPServer
    participant WS as WebSocketTransportClient
    participant Disp as TransportCommandDispatcher
    participant Cache as EditorStateCache
    participant Tool as ManageScriptableObject

    AI->>Py: "Change ScriptableObject value"
    Py->>Py: Resolve to manage_scriptable_object(action='modify')
    Py->>WS: JSON-RPC Request
    WS->>Disp: ExecuteCommandJsonAsync(json)
    Note over Disp: Enqueue PendingCommand
    Disp->>Cache: GetActualIsCompiling()
    Cache-->>Disp: false (Ready)
    Disp->>Disp: EditorApplication.update loop
    Disp->>Tool: HandleCommand(params)
    Note over Tool: SerializedObject.FindProperty()
    Tool-->>Disp: { "success": true, "path": "Assets/Data.asset" }
    Disp-->>WS: Task.SetResult(jsonResponse)
    WS-->>Py: WebSocket Send
    Py-->>AI: "Asset modified successfully"
```

Sources: [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:41-42](), [MCPForUnity/Editor/Services/EditorStateCache.cs:103-104](), [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:90-95]()

## Async Job Management

Certain tools do not return immediately and require background tracking.

- **TestJobManager**: Tracks asynchronous test runs initiated via MCP. It stores state in `SessionState` to survive reloads during long test suites [MCPForUnity/Editor/Services/TestJobManager.cs:49-50](), [MCPForUnity/Editor/Services/TestJobManager.cs:59-61]().
- **Status Tracking**: Jobs move through `Running`, `Succeeded`, and `Failed` states [MCPForUnity/Editor/Services/TestJobManager.cs:13-18]().
- **Stuck Job Recovery**: `ClearStuckJob()` allows the system to recover if a test runner becomes unresponsive [MCPForUnity/Editor/Services/TestJobManager.cs:95-96]().

Sources: [MCPForUnity/Editor/Services/TestJobManager.cs:26-44](), [MCPForUnity/Editor/Services/TestJobManager.cs:163-165]()

## Error Handling and Safety

The dispatch system includes robust error capturing to ensure that failures in Unity don't crash the MCP bridge.

1.  **Reflection Safety**: `GameObjectSerializer` includes a blacklist (`_crashingTypeNames`) and `IsUnsafeType` checks to prevent Editor crashes when reflecting on types like Photon Fusion's `NetworkBehaviourBuffer` [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:137-143](), [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:151-152]().
2.  **Transient State Guard**: Handlers like `ManageScriptableObject` and `UnityReflect` check `EditorStateCache.GetActualIsCompiling()` and return a retry hint if Unity is busy [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:48-52](), [MCPForUnity/Editor/Tools/UnityReflect.cs:103-104]().
3.  **Timeout Configuration**: The Stdio bridge uses `UNITY_MCP_STDIO_COMMAND_TIMEOUT_MS` (default 5 minutes) to prevent premature client disconnection during heavy operations [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:60-67]().

Sources: [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:162-168](), [MCPForUnity/Editor/Services/EditorStateCache.cs:18-20](), [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:72-79]()

---

# Page: Editor State Management

# Editor State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/mcp-source/SKILL.md](.claude/skills/mcp-source/SKILL.md)
- [MCPForUnity/Editor/Helpers/McpLog.cs](MCPForUnity/Editor/Helpers/McpLog.cs)
- [MCPForUnity/Editor/Helpers/Response.cs](MCPForUnity/Editor/Helpers/Response.cs)
- [MCPForUnity/Editor/Helpers/TelemetryHelper.cs](MCPForUnity/Editor/Helpers/TelemetryHelper.cs)
- [MCPForUnity/Editor/Migrations/LegacyServerSrcMigration.cs](MCPForUnity/Editor/Migrations/LegacyServerSrcMigration.cs)
- [MCPForUnity/Editor/Resources/Tests/GetTests.cs](MCPForUnity/Editor/Resources/Tests/GetTests.cs)
- [MCPForUnity/Editor/Services/BridgeControlService.cs](MCPForUnity/Editor/Services/BridgeControlService.cs)
- [MCPForUnity/Editor/Services/EditorPrefsWindowService.cs](MCPForUnity/Editor/Services/EditorPrefsWindowService.cs)
- [MCPForUnity/Editor/Services/EditorPrefsWindowService.cs.meta](MCPForUnity/Editor/Services/EditorPrefsWindowService.cs.meta)
- [MCPForUnity/Editor/Services/EditorStateCache.cs](MCPForUnity/Editor/Services/EditorStateCache.cs)
- [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs](MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs)
- [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs.meta](MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs.meta](MCPForUnity/Editor/Windows/EditorPrefs.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefItem.uxml](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefItem.uxml)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefItem.uxml.meta](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefItem.uxml.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs.meta](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uss](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uss)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uss.meta](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uss.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uxml](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uxml)
- [mcp_source.py](mcp_source.py)

</details>



## Purpose and Scope

This page documents how the Unity Editor package persists and manages configuration state, UI preferences, and session information using Unity's `EditorPrefs` and `SessionState` APIs. It covers centralized key organization (`EditorPrefKeys`), the `EditorConfigurationCache` performance layer, domain reload lifecycle management via `HttpBridgeReloadHandler` and `SessionState`, and readiness snapshots through `EditorStateCache`.

For the service architecture that consumes this state, see [Service Architecture](#4.2). For domain reload mechanics in transport layers, see [Domain Reload Handling](#10.3). For user-facing configuration UI, see [Editor Window UI](#4.1).

---

## EditorPrefs Key Organization

All `EditorPrefs` keys are centralized to prevent typos and simplify migrations. The key strings and constants are mapped directly to persistence identifiers used across the editor window and services.

**Transport Configuration**
- `UseHttpTransport`: bool - HTTP vs Stdio mode `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:9]()`
- `HttpTransportScope`: string - "local" | "remote" `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:10]()`
- `UnitySocketPort`: int - TCP port for Stdio bridge `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:19]()`
- `HttpBaseUrl`: string - Local HTTP server URL `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:26]()`
- `HttpRemoteBaseUrl`: string - Remote server URL `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:27]()`

**Server Management**
- `LastLocalHttpServerPid`: int - Process ID `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:11]()`
- `LastLocalHttpServerPort`: int - Bound port `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:12]()`
- `LastLocalHttpServerPidFilePath`: string - PID file path `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:15]()`
- `LastLocalHttpServerInstanceToken`: string - Validation token `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:16]()`
- `LastLocalHttpServerStartedUtc`: string - Startup timestamp `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:13]()`
- `LastLocalHttpServerPidArgsHash`: string - Args hash for staleness detection `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:14]()`

**Domain Reload State**
- `ResumeStdioAfterReload`: bool - Reconnect Stdio after reload `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:20]()`

**UI State**
- `EditorWindowActivePanel`: string - Last selected tab `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:49]()`
- `LastSelectedClientId`: string - Last configurator selection `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:50]()`
- `ClientDetailsFoldoutOpen`: bool - Persistence for the setup foldout state `[MCPForUnit/Editor/Constants/EditorPrefKeys.cs:51]()`
- `ToolEnabledPrefix`: bool - Per-tool enabled state `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:45]()`
- `ToolFoldoutStatePrefix`: bool - Per-tool foldout state `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:46]()`

Sources: `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:1-89]()`

---

## EditorConfigurationCache Pattern

The `EditorConfigurationCache` provides a high-performance access layer for `EditorPrefs`, ensuring that UI components and background services can read configuration flags without the overhead of repeated registry or plist disk lookups.

Title: "Configuration State Data Flow"
```mermaid
graph TB
    subgraph "Storage Layer"
        Prefs["EditorPrefs API<br/>(Registry/Plist)"]
    end
    
    subgraph "Code Entity Space: EditorConfigurationCache"
        Cache["EditorConfigurationCache.Instance"]
        UseHttp["UseHttpTransport: bool"]
        DebugLogs["DebugLogs: bool"]
        HttpUrl["HttpBaseUrl: string"]
    end

    subgraph "Consumer Space"
        UI["McpConnectionSection<br/>McpAdvancedSection"]
        Srv["ServerManagementService"]
    end
    
    Prefs -->|"Initial Load"| Cache
    Cache --> UseHttp
    Cache --> DebugLogs
    Cache --> HttpUrl
    
    UI -->|"Read"| Cache
    Srv -->|"Read"| Cache
    
    UI -->|"Write"| SetValue["Update Cache + EditorPrefs"]
    SetValue --> Notify["OnConfigurationChanged Event"]
    Notify --> UI
```

The cache provides change notification via `OnConfigurationChanged` events, allowing UI sections like `McpConnectionSection` to react immediately to settings modifications.

Sources: `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:1-89]()`, `[MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:128-151]()`

---

## Persistent vs Transient State

The system distinguishes between state that must survive an Editor restart and state that only needs to survive a script compilation (Domain Reload).

Title: "Persistence Scope and Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language: Transient State"
        IM["In-Memory Fields"]
        SS["SessionState"]
    end
    
    subgraph "Natural Language: Persistent State"
        EP["EditorPrefs"]
    end
    
    subgraph "Code Entity Space"
        TJM["TestJobManager (SessionState)"]
        HBRH["HttpBridgeReloadHandler (SessionState)"]
        SrvC["EditorStateCache (In-Memory)"]
        EPK["EditorPrefKeys (EditorPrefs)"]
    end
    
    IM -.->|"Lost on"| DR["Domain Reload"]
    SS -.->|"Survives"| DR
    SS -.->|"Lost on"| ER["Editor Restart"]
    EP -.->|"Survives"| ER
    
    TJM --- SS
    HBRH --- SS
    SrvC --- IM
    EPK --- EP
```

### State Persistence Hierarchy

| Storage Type | Survives Domain Reload | Survives Editor Restart | Use Case |
|--------------|------------------------|-------------------------|----------|
| Instance Fields | ❌ | ❌ | Temporary UI state, active connections |
| `SessionState` | ✅ | ❌ | Test Job tracking, HTTP bridge resume flags (`ResumeSessionKey`) |
| `EditorPrefs` | ✅ | ✅ | User preferences, server PIDs, authentication keys |

`TestJobManager` and `HttpBridgeReloadHandler` use `SessionState` to track active jobs and bridge resume flags across domain reloads without leaking stale state into subsequent editor launches or concurrent editor instances `[MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:16-21]()`.

Sources: `[MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:16-58]`, `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:1-89]()`

---

## Domain Reload Handling

Unity's domain reload clears all static fields. The package uses `[InitializeOnLoad]` and `SessionState` to seamlessly resume HTTP transport connections across assembly recompilations.

### HTTP Bridge Resume via SessionState
`HttpBridgeReloadHandler` manages domain reload events (`AssemblyReloadEvents.beforeAssemblyReload` and `AssemblyReloadEvents.afterAssemblyReload`) `[MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:47-48]()`. 

- **Before Reload**: If the HTTP transport is running, it sets the `ResumeHttpAfterReload` flag in `SessionState` and performs a synchronous teardown to avoid orphaned sockets `[MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:72-81]()`.
- **After Reload**: It evaluates whether resume is pending and schedules an asynchronous retry loop (`ResumeHttpWithRetriesAsync`) via `EditorApplication.update` once the editor is idle (`IsEditorBusy`) `[MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:90-132]()`.

Legacy migration logic cleans up old `EditorPrefs` keys once per session to prevent migration loops `[MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:33-45]()`.

Sources: `[MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:1-156]()`, `[MCPForUnity/Editor/Migrations/LegacyServerSrcMigration.cs:1-80]()`

---

## Editor State Cache (Readiness)

The `EditorStateCache` class maintains a cached readiness snapshot so the MCP server can query Unity's status (compilation state, play mode, active scene, background activity) without causing main-thread hitches `[MCPForUnity/Editor/Services/EditorStateCache.cs:13-196]()`.

- **Throttling**: Updates are limited by `MinUpdateIntervalSeconds` (1.0s) to minimize overhead `[MCPForUnity/Editor/Services/EditorStateCache.cs:32-33]()`.
- **State Tracking**: It monitors compilation flags, play/pause states, and active scene descriptors before serializing into `EditorStateSnapshot` structures `[MCPForUnity/Editor/Services/EditorStateCache.cs:36-81]`.

Sources: `[MCPForUnity/Editor/Services/EditorStateCache.cs:1-196]()`

---

## UI State Persistence

The editor window components persist UI preferences to `EditorPrefs` to maintain consistent layout and configuration state across sessions.

- **Active Panel**: The last open tab index or panel ID is persisted using keys defined in `EditorPrefKeys` `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:49]()`.
- **Connection UI**: `BridgeControlService` and connection sections read and write active transport options and endpoint configurations `[MCPForUnity/Editor/Services/BridgeControlService.cs:25-30]()`.
- **EditorPrefs Management**: Specialized tooling and windows like `EditorPrefsWindowService` provide direct inspection and modification of persisted preferences `[MCPForUnity/Editor/Services/EditorPrefsWindowService.cs:11-54]()`.

Sources: `[MCPForUnity/Editor/Services/BridgeControlService.cs:1-157]`, `[MCPForUnity/Editor/Services/EditorPrefsWindowService.cs:1-54]()`, `[MCPForUnity/Editor/Constants/EditorPrefKeys.cs:1-89]()`

---

# Page: Tools and Resources Reference

# Tools and Resources Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/unity-mcp-skill/SKILL.md](.claude/skills/unity-mcp-skill/SKILL.md)
- [.claude/skills/unity-mcp-skill/references/tools-reference.md](.claude/skills/unity-mcp-skill/references/tools-reference.md)
- [.claude/skills/unity-mcp-skill/references/workflows.md](.claude/skills/unity-mcp-skill/references/workflows.md)
- [unity-mcp-skill/SKILL.md](unity-mcp-skill/SKILL.md)
- [unity-mcp-skill/references/tools-reference.md](unity-mcp-skill/references/tools-reference.md)
- [unity-mcp-skill/references/workflows.md](unity-mcp-skill/references/workflows.md)
- [website/docs/reference/tools/asset_gen/_category_.json](website/docs/reference/tools/asset_gen/_category_.json)
- [website/docs/reference/tools/asset_gen/generate_audio.md](website/docs/reference/tools/asset_gen/generate_audio.md)
- [website/docs/reference/tools/asset_gen/generate_image.md](website/docs/reference/tools/asset_gen/generate_image.md)
- [website/docs/reference/tools/asset_gen/generate_model.md](website/docs/reference/tools/asset_gen/generate_model.md)
- [website/docs/reference/tools/asset_gen/import_model.md](website/docs/reference/tools/asset_gen/import_model.md)
- [website/docs/reference/tools/asset_gen/index.md](website/docs/reference/tools/asset_gen/index.md)
- [website/docs/reference/tools/core/manage_tools.md](website/docs/reference/tools/core/manage_tools.md)
- [website/docs/reference/tools/index.md](website/docs/reference/tools/index.md)

</details>



This page provides a comprehensive reference to all MCP tools and resources exposed by the Unity MCP server. These capabilities allow AI assistants to interact with the Unity Editor via the Model Context Protocol, bridging the gap between natural language instructions and Unity's C# API.

Tools are implemented as Python functions in the FastMCP server (`[Server/src/services/tools/]()`), while Resources are exposed via URIs (`[Server/src/services/resources/]()`). Both interact with Unity C# command handlers registered in the `CommandRegistry` (`[MCPForUnity/Editor/Tools/CommandRegistry.cs:19-40]()`).

## Tool and Resource Architecture

The system maps Natural Language Space (AI requests) to Code Entity Space (Unity API) through a structured dispatch pipeline.

**System Entity Mapping:**
```mermaid
graph TD
    subgraph "Natural Language Space (AI Client)"
        NL_REQ[""\"Create a red cube\""]
    end

    subgraph "Python MCP Server (Code Entity Space)"
        TOOL_FUNC[""@mcp_for_unity_tool<br/>manage_gameobject()""]
        RES_FUNC[""@mcp_for_unity_resource<br/>mcpforunity://editor/state""]
        REGISTRY[""services/registry/tool_registry.py""]
    end

    subgraph "Unity Editor (Code Entity Space)"
        CMD_REG[""CommandRegistry.cs""]
        TCD[""TransportCommandDispatcher.cs""]
        H_GO[""ManageGameObject.cs""]
        H_COMP[""ManageComponents.cs""]
        H_PHYS[""ManagePhysics.cs""]
    end

    NL_REQ --> TOOL_FUNC
    TOOL_FUNC --> REGISTRY
    RES_FUNC --> REGISTRY
    REGISTRY -- "JSON-RPC" --> TCD
    TCD --> CMD_REG
    CMD_REG --> H_GO
    CMD_REG --> H_COMP
    CMD_REG --> H_PHYS
```
Sources: [`Server/src/services/registry/tool_registry.py:34-63`](), [`MCPForUnity/Editor/Tools/CommandRegistry.cs:19-40`](), [`manifest.json:101-104`]()

## Tool Categories

Tools are organized into functional groups to help AI clients discover relevant capabilities. This organization is managed via the `@mcp_for_unity_tool` decorator which handles group assignment and visibility (`[Server/src/services/registry/tool_registry.py:18-29]()`).

| Category | Primary Tools | Description |
| :--- | :--- | :--- |
| **Core** | `manage_gameobject`, `manage_components` | Essential scene, script, asset & editor tools. |
| **Scripting** | `create_script`, `script_apply_edits` | C# file creation and structured code editing. |
| **Scene** | `manage_scene`, `manage_camera` | Scene lifecycle, hierarchy queries, and screenshots. |
| **Asset Gen** | `generate_image`, `generate_model` | AI asset generation (3D/2D/Audio) via Fal, Meshy, etc. |
| **Physics** | `manage_physics` | 21 actions for 3D/2D settings, rigidbodies, and joints. |
| **Profiling** | `manage_profiler`, `execute_code` | Performance snapshots and in-editor C# execution. |
| **Automation** | `batch_execute`, `run_tests`, `manage_build` | Performance optimization, testing, and player builds. |

For details on tool organization and discovery patterns, see [Tool Categories and Discovery](#5.1).

Sources: [`Server/src/services/registry/tool_registry.py:18-29`](), [`manifest.json:31-204`]()

## Resource Reference (mcpforunity://)

Resources provide read-only context about the Unity Editor's current state. AI assistants use these to "see" the project before taking action.

| URI | Description | Use Case |
| :--- | :--- | :--- |
| `mcpforunity://editor/state` | Current compilation and domain state. | Check `ready_for_tools` before acting (`[unity-mcp-skill/SKILL.md:132-140]()`). |
| `mcpforunity://project/info` | Unity version, platform, and packages. | Detect if URP/HDRP or Input System is active (`[unity-mcp-skill/references/tools-reference.md:28-48]()`). |
| `mcpforunity://scene/gameobject-api` | Metadata about scene hierarchy. | Understand how to query objects. |
| `mcpforunity://instances` | List of connected Unity instances. | Multi-instance routing (`[unity-mcp-skill/references/workflows.md:38-40]()`). |

For a complete list of URIs and their schemas, see [Resources (mcpforunity:// URIs)](#5.2).

Sources: [`unity-mcp-skill/references/tools-reference.md:28-48`](), [`unity-mcp-skill/SKILL.md:23-28`]()

## Tool Invocation Sequence

When a tool is invoked, it traverses the transport layer to execute on the Unity Main Thread via the `TransportCommandDispatcher` (`[MCPForUnity/Editor/Bridge/TransportCommandDispatcher.cs:10-35]()`).

**Tool Execution Flow:**
```mermaid
sequenceDiagram
    participant AI as "AI Client"
    participant SVR as "Python Server"
    participant UT as "UnityTransport.py"
    participant BR as "Bridge (Stdio/Http)"
    participant TCD as "TransportCommandDispatcher.cs"
    participant HAND as "Tool Handler (C#)"

    AI->>SVR: "Call manage_physics"
    SVR->>UT: "send_command(payload)"
    UT->>BR: "JSON-RPC over Socket/Stdio"
    BR->>TCD: "Queue PendingCommand"
    TCD->>HAND: "Execute on Main Thread"
    HAND-->>TCD: "Return Response object"
    TCD-->>BR: "Success/Failure Data"
    BR-->>AI: "Result"
```
Sources: [`MCPForUnity/Editor/Bridge/TransportCommandDispatcher.cs:10-35`](), [`Server/README.md:124-127`]()

## Sub-Page Directory

Detailed documentation for specific toolsets and workflows is organized into the following child pages:

*   **[Tool Categories and Discovery](#5.1)**: Explains the `@mcp_for_unity_tool` decorator, `TOOL_GROUPS` definitions, and visibility filtering (`[Server/src/services/registry/tool_registry.py:18-29]()`).
*   **[Resources (mcpforunity:// URIs)](#5.2)**: Deep dive into the `mcpforunity://` URI scheme and the `project/info` capability detection.
*   **[CLI Usage](#5.3)**: Using the `unity-mcp` command line for manual tool invocation and debugging (`[Server/pyproject.toml:58]()`).
*   **[Script Management](#5.4)**: Details on `create_script`, `manage_script`, and the high-performance `script_apply_edits` for C# refactoring.
*   **[GameObject and Component Management](#5.5)**: Managing the hierarchy, `ComponentOps`, and object reference resolution.
*   **[Asset and Material Management](#5.6)**: Workflows for textures, shaders, and the `manage_asset` tool.
*   **[Scene and Editor Control](#5.7)**: Scene CRUD, screenshots (including `surround` and `orbit` modes), and console reading.
*   **[Graphics, VFX, and Rendering](#5.8)**: Managing cameras, URP/HDRP volumes, and Visual Effect Graph.
*   **[Test Execution](#5.9)**: Integration with the Unity Test Framework and async job polling via `get_test_job`.
*   **[Prefab and Package Management](#5.10)**: Prefab stage operations, `manage_packages`, and ProBuilder mesh creation.
*   **[Batch Execution](#5.11)**: Using `batch_execute` to group up to 25 commands for 10-100x speedups (`[unity-mcp-skill/SKILL.md:48-62]()`).
*   **[Custom Tools and Instance Control](#5.12)**: Extending the system with project-specific C# tools via `execute_custom_tool`.
*   **[Build Management](#5.13)**: Triggering player builds and switching target platforms via `manage_build`.
*   **[Physics Management](#5.14)**: Comprehensive reference for the 21 physics actions across 3D and 2D.
*   **[Profiler and Code Execution](#5.15)**: Performance snapshots and runtime C# execution via `execute_code`.
*   **[AI Asset Generation](#5.16)**: Documenting `asset_gen` tools for 3D, 2D, and audio generation with provider adapters (`[Server/src/services/registry/tool_registry.py:28]()`).
*   **[Unity Docs and Reflection Tools](#5.17)**: Documenting `unity_docs` for ScriptReference lookups and `unity_reflect` for live API inspection.

Sources: [`unity-mcp-skill/references/tools-reference.md:7-24`](), [`unity-mcp-skill/references/workflows.md:5-20`](), [`Server/src/services/registry/tool_registry.py:18-29`]()

---

# Page: Tool Categories and Discovery

# Tool Categories and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Services/IToolDiscoveryService.cs](MCPForUnity/Editor/Services/IToolDiscoveryService.cs)
- [MCPForUnity/Editor/Services/ToolDiscoveryService.cs](MCPForUnity/Editor/Services/ToolDiscoveryService.cs)
- [MCPForUnity/Editor/Services/Transport/IMcpTransportClient.cs](MCPForUnity/Editor/Services/Transport/IMcpTransportClient.cs)
- [MCPForUnity/Editor/Tools/McpForUnityToolAttribute.cs](MCPForUnity/Editor/Tools/McpForUnityToolAttribute.cs)
- [MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs](MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs)
- [MCPForUnity/Editor/Windows/Components/Tools/McpToolsSection.cs](MCPForUnity/Editor/Windows/Components/Tools/McpToolsSection.cs)
- [Server/src/cli/commands/profiler.py](Server/src/cli/commands/profiler.py)
- [Server/src/models/models.py](Server/src/models/models.py)
- [Server/src/services/registry/tool_registry.py](Server/src/services/registry/tool_registry.py)
- [Server/src/services/tools/manage_profiler.py](Server/src/services/tools/manage_profiler.py)
- [Server/src/services/tools/unity_reflect.py](Server/src/services/tools/unity_reflect.py)
- [Server/src/transport/legacy/port_discovery.py](Server/src/transport/legacy/port_discovery.py)
- [Server/tests/test_manage_profiler.py](Server/tests/test_manage_profiler.py)
- [Server/tests/test_unity_reflect.py](Server/tests/test_unity_reflect.py)
- [TestProjects/UnityMCPTests/Assets/Temp.meta](TestProjects/UnityMCPTests/Assets/Temp.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ToolDiscoveryServiceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ToolDiscoveryServiceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ToolDiscoveryServiceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ToolDiscoveryServiceTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/Editor.meta](TestProjects/UnityMCPTests/Assets/Tests/Editor.meta)

</details>



This page explains how MCP for Unity organizes its tools into discoverable groups, how tools are registered via the `@mcp_for_unity_tool` decorator, and how the system manages tool visibility and discovery across both the Python server and Unity Editor.

---

## Tool Organization System

Tools in MCP for Unity are organized into **groups** that correspond to Unity subsystems and optional packages. This organization facilitates logical categorization in the UI and enables dynamic filtering based on the active Unity instance's capabilities.

### Tool Groups and Categories

| Group | Description | Example Tools |
|-------|-------------|---------------|
| `core` | Essential scene, script, asset & editor tools (always on by default) | `manage_gameobject`, `manage_scene`, `create_script` |
| `docs` | Unity API reflection and documentation lookup | `unity_reflect`, `unity_docs` |
| `vfx` | Visual effects – VFX Graph, shaders, procedural textures | `manage_vfx`, `manage_texture`, `manage_shader` |
| `animation` | Animator control & AnimationClip creation | `manage_animation` |
| `ui` | UI Toolkit (UXML, USS, UIDocument) | `manage_ui` |
| `scripting_ext` | ScriptableObject management and execution | `manage_scriptable_object`, `execute_code` |
| `testing` | Test runner & async test jobs | `run_tests`, `get_test_job` |
| `probuilder` | ProBuilder 3D modeling – requires com.unity.probuilder package | `manage_probuilder` |
| `profiling` | Unity Profiler session control, counters, memory snapshots & Frame Debugger | `manage_profiler` |
| `asset_gen` | AI asset generation – 3D model gen/import, 2D image gen & audio gen | `generate_image`, `generate_model`, `generate_audio` |

**Sources:**
- [Server/src/services/registry/tool_registry.py:18-29]()
- [MCPForUnity/Editor/Windows/Components/Tools/McpToolsSection.cs:39-50]()

### Natural Language to Code Entity Space: Tool Metadata & Groups

The following diagram bridges the conceptual "Tool Group" with the specific Python and C# entities that enforce tool grouping and visibility tags.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        GroupConcept[""ToolGroup Concept (Core/VFX/Profiling)""]
        Visibility[""Per-Session Visibility Filter""]
    end

    subgraph "PythonCodeSpace"
        ToolRegistryPy[""tool_registry.py: TOOL_GROUPS""]
        Decorator[""mcp_for_unity_tool() Decorator""]
        FastMCPTags[""FastMCP tags=group:<name>""]
    end

    subgraph "UnityCodeSpace"
        ToolsSectionCs[""McpToolsSection.GroupDisplayNames""]
        ToolMetadataCs[""ToolMetadata.Group (C#)""]
    end

    GroupConcept --> ToolRegistryPy
    GroupConcept --> ToolsSectionCs
    ToolRegistryPy --> Decorator
    Decorator --> FastMCPTags
    ToolsSectionCs --> ToolMetadataCs
```

**Sources:**
- [Server/src/services/registry/tool_registry.py:18-29]()
- [Server/src/services/registry/tool_registry.py:34-86]()
- [MCPForUnity/Editor/Windows/Components/Tools/McpToolsSection.cs:39-50]()

---

## The `@mcp_for_unity_tool` Decorator Pattern

The Python server uses a specialized decorator, `@mcp_for_unity_tool`, to register tools. This decorator acts as a wrapper around standard FastMCP tool registration, injecting Unity-specific metadata and tag mapping.

### Decorator Implementation & Logic

When a function is decorated in Python:
1.  **Name Resolution**: Falls back to the function's name if `name` is omitted [Server/src/services/registry/tool_registry.py:65]()
2.  **Keyword Sanitization**: Strips internal arguments like `unity_target` and `group` from `kwargs` before passing them down to FastMCP [Server/src/services/registry/tool_registry.py:66-71]()
3.  **Group Tagging**: Validates that `group` exists in `TOOL_GROUPS`, and if valid, injects a `group:<name>` tag into `tool_kwargs["tags"]` [Server/src/services/registry/tool_registry.py:73-85]()
4.  **Target Normalization**: Normalizes `unity_target` (defaulting to `"self"`, mapping to the tool name or a custom target) [Server/src/services/registry/tool_registry.py:87-97]()
5.  **Global Registration**: Appends the resulting definition dictionary to `_tool_registry` [Server/src/services/registry/tool_registry.py:99-106]()

### Example: Profiler Tool Registration

```python
@mcp_for_unity_tool(
    group="profiling",
    description="Unity Profiler session control, counter reads, memory snapshots, and Frame Debugger...",
    annotations=ToolAnnotations(
        title="Manage Profiler",
        destructiveHint=False,
        readOnlyHint=False,
    ),
)
async def manage_profiler(ctx: Context, action: str, ...):
    ...
```

**Sources:**
- [Server/src/services/registry/tool_registry.py:34-110]()
- [Server/src/services/tools/manage_profiler.py:35-62]()

---

## Tool Discovery in the Unity Editor

The Unity Editor discovers tools via reflection by scanning loaded assemblies for classes marked with `[McpForUnityTool]`.

### ToolDiscoveryService Mechanics

The `ToolDiscoveryService` manages assembly scanning and state persistence:
- **Fast Path (TypeCache)**: Utilizes Unity's precomputed `TypeCache.GetTypesWithAttribute<McpForUnityToolAttribute>()` to retrieve annotated types without full exhaustive walks [MCPForUnity/Editor/Services/ToolDiscoveryService.cs:26-38]()
- **Deterministic Ordering**: Uses `InRegistrationOrder` sorting by `FullName` and `Assembly.FullName` to ensure duplicate name collisions resolve deterministically across domain reloads [MCPForUnity/Editor/Services/ToolDiscoveryService.cs:78-83]()
- **Metadata Extraction**: Constructs `ToolMetadata` instances containing parameter specifications, auto-register flags, polling requirements, and group affiliations [MCPForUnity/Editor/Services/ToolDiscoveryService.cs:130-167]()

### Natural Language to Code Entity Space: Editor Discovery Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UIRequest[""User clicks 'Rescan' in Editor Window""]
        ToolToggle[""User toggles tool enablement""]
    end

    subgraph "UnityCodeSpace"
        TypeCache[""TypeCache.GetTypesWithAttribute()""]
        DiscoverySvc[""ToolDiscoveryService.DiscoverAllTools()""]
        EditorPrefsStore[""EditorPrefs persistent storage""]
        McpToolsUI[""McpToolsSection UI Controller""]
    end

    UIRequest --> McpToolsUI
    McpToolsUI -->|InvalidateCache| DiscoverySvc
    DiscoverySvc --> TypeCache
    TypeCache -->|ExtractMetadata| DiscoverySvc
    ToolToggle -->|SetToolEnabled| EditorPrefsStore
    EditorPrefsStore -->|IsToolEnabled| DiscoverySvc
```

**Sources:**
- [MCPForUnity/Editor/Services/ToolDiscoveryService.cs:17-83]()
- [MCPForUnity/Editor/Windows/Components/Tools/McpToolsSection.cs:102-111]()

---

## Tool Visibility and Enablement

Tool visibility can be fine-tuned via the **MCP for Unity** Editor Window or programmatically.

- **Persistence**: Individual tool enablement states are persisted in `EditorPrefs` using keys prefixed with `EditorPrefKeys.ToolEnabledPrefix` [MCPForUnity/Editor/Services/ToolDiscoveryService.cs:109-128]()
- **Default State**: If no preference key exists, `IsToolEnabled` falls back to the tool's `AutoRegister` property [MCPForUnity/Editor/Services/ToolDiscoveryService.cs:110-117]()
- **UI Grouping**: `McpToolsSection` partitions tools into built-in groups and custom tools, rendering collapsible foldouts ordered alphabetically with core tools prioritized [MCPForUnity/Editor/Windows/Components/Tools/McpToolsSection.cs:126-166]()

**Sources:**
- [MCPForUnity/Editor/Services/ToolDiscoveryService.cs:95-128]()
- [MCPForUnity/Editor/Windows/Components/Tools/McpToolsSection.cs:126-166]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:1-20]()

---

# Page: Resources (mcpforunity:// URIs)

# Resources (mcpforunity:// URIs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/RefreshUnity.cs](MCPForUnity/Editor/Tools/RefreshUnity.cs)
- [Server/src/services/resources/editor_state.py](Server/src/services/resources/editor_state.py)
- [Server/src/services/tools/batch_execute.py](Server/src/services/tools/batch_execute.py)
- [Server/src/services/tools/refresh_unity.py](Server/src/services/tools/refresh_unity.py)
- [Server/tests/integration/test_inline_unity_instance.py](Server/tests/integration/test_inline_unity_instance.py)
- [Server/tests/test_resource_uri_references.py](Server/tests/test_resource_uri_references.py)
- [website/docs/reference/tools/core/manage_script.md](website/docs/reference/tools/core/manage_script.md)
- [website/docs/reference/tools/core/refresh_unity.md](website/docs/reference/tools/core/refresh_unity.md)
- [website/docs/reference/tools/core/script_apply_edits.md](website/docs/reference/tools/core/script_apply_edits.md)

</details>



Resources provide read-only access to Unity Editor state via the `mcpforunity://` URI scheme. They enable AI assistants and command-line tools to inspect project information, scene hierarchy, editor status, and rendering stats before executing tools. This page documents the resource system architecture, available resource categories, URI patterns, and registration mechanisms.

For modifying Unity state, see tools documentation starting at [5.3](). For resource-first workflow patterns, see [6.1]().

---

## Resource System Overview

Resources expose Unity Editor state as Model Context Protocol (MCP) resources. Unlike tools that modify state, resources are strictly read-only and provide point-in-time snapshots. All resources use the `mcpforunity://` URI scheme with a hierarchical path structure.

**Key characteristics:**
- **Read-only**: Resources never modify Unity state.
- **URI-based access**: Accessed strictly by URI (e.g., `mcpforunity://editor/state`), never by bare resource name [Server/tests/test_resource_uri_references.py:1-7]().
- **Hierarchical organization**: Category-based URI paths (`editor/`, `scene/`, `project/`, etc.) [unity-mcp-skill/references/resources-reference.md:26-26]().
- **FastMCP integration**: Registered via the `@mcp_for_unity_resource` decorator in Python and corresponding handlers in C# [Server/src/services/resources/editor_state.py:10-10]().
- **Auto-discovery**: Python modules in `Server/src/services/resources/` are dynamically scanned and registered [Server/tests/test_resource_uri_references.py:44-48]().

Sources: [Server/tests/test_resource_uri_references.py:1-48](), [Server/src/services/resources/editor_state.py:1-16]()

---

## URI Scheme Structure & Catalog

All resources follow a standard hierarchical URI pattern:

```
mcpforunity://{category}/{resource_path}[?query_params]
```

### Supported Resource Categories

| Category | URI Pattern | Purpose |
|:---|:---|:---|
| **Editor** | `mcpforunity://editor/state` | Readiness, compilation status, active scene, activity phase, and advice [Server/src/services/resources/editor_state.py:110-124](). |
| **Editor** | `mcpforunity://editor/selection` | Currently selected GameObjects and assets [unity-mcp-skill/references/resources-reference.md:66-68](). |
| **Scene** | `mcpforunity://scene/cameras` | List all Unity and Cinemachine cameras [unity-mcp-skill/references/resources-reference.md:132-134](). |
| **Scene** | `mcpforunity://scene/volumes` | Post-processing volumes and effects [unity-mcp-skill/references/resources-reference.md:186-188](). |
| **Rendering** | `mcpforunity://rendering/stats` | Draw calls, triangles, and memory counters [unity-mcp-skill/references/resources-reference.md:228-230](). |
| **Project** | `mcpforunity://project/info` | Project name, Unity version, and installed packages [unity-mcp-skill/references/resources-reference.md:12-12](). |
| **Instances** | `mcpforunity://instances` | List all available connected Unity instances [Server/src/services/resources/editor_state.py:164-175](). |
| **Custom** | `mcpforunity://custom-tools` | List of project-specific custom tools [Server/src/main.py:13-16](). |

Sources: [Server/src/services/resources/editor_state.py:110-175](), [unity-mcp-skill/references/resources-reference.md:12-230]()

---

## Resource Registration Architecture

The following diagram illustrates how the Python server registers resources and maps natural language requests to code entities like `editor_state.py` and `PluginHub`.

```mermaid
graph TB
    subgraph "Python Server Space"
        [editor_state.py] -->|"mcp_for_unity_resource"| [FastMCP_Server]
        [FastMCP_Server] -->|"Registers"| [ResourceRegistry]
    end

    subgraph "Transport & Hub"
        [PluginHub] -->|"Discovers Sessions"| [WebSocketTransportClient]
        [WebSocketTransportClient] -->|"Sends Query"| [Unity_Editor]
    end

    subgraph "Unity Editor Space"
        [WebSocketTransportClient] -->|"Dispatches"| [TransportCommandDispatcher]
        [TransportCommandDispatcher] -->|"Invokes Handler"| [Resource_HandleCommand]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

**Implementation Details:**
- **Plugin Hub Integration**: In HTTP/WebSocket mode, `editor_state.py` queries `PluginHub.get()` to discover active Unity project sessions [Server/src/services/resources/editor_state.py:144-156]().
- **Strict URI Enforcement**: Automated tests (`test_resource_uri_references.py`) ensure that all documentation and tool descriptions reference resources by their explicit URIs rather than bare names, preventing `404` errors [Server/tests/test_resource_uri_references.py:1-7]().

Sources: [Server/src/services/resources/editor_state.py:140-175](), [Server/tests/test_resource_uri_references.py:1-86]()

---

## Data Flow: Resource Resolution and Readiness Polling

Resources such as `mcpforunity://editor/state` are heavily utilized by tools like `refresh_unity` and `batch_execute` to determine if the Unity Editor is safe to receive tool commands.

```mermaid
graph TB
    subgraph "Client / AI Space"
        [AI_Assistant] -->|"Read mcpforunity://editor/state"| [refresh_unity.py]
    end

    subgraph "Server State Layer"
        [refresh_unity.py] -->|"wait_for_editor_ready"| [editor_state.py]
        [editor_state.py] -->|"Query State"| [UnityInstanceMiddleware]
    end

    subgraph "Unity Execution Layer"
        [UnityInstanceMiddleware] -->|"WebSocket"| [RefreshUnity.cs]
        [RefreshUnity.cs] -->|"Checks EditorStateCache"| [WaitForUnityReadyAsync]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

**Key Code Paths:**
- **`wait_for_editor_ready`**: Located in `Server/src/services/tools/refresh_unity.py`, this function continuously polls `editor_state.py` until `ready_for_tools` is `true` or blocking phases (`compiling`, `domain_reload`, `running_tests`) clear [Server/src/services/tools/refresh_unity.py:34-61]().
- **`RefreshUnity.cs`**: Implements main-thread readiness checks via `EditorApplication.update` and `EditorStateCache.GetActualIsCompiling()` to prevent race conditions during domain reloads [MCPForUnity/Editor/Tools/RefreshUnity.cs:112-165]().

Sources: [Server/src/services/tools/refresh_unity.py:34-61](), [MCPForUnity/Editor/Tools/RefreshUnity.cs:112-165](), [Server/src/services/resources/editor_state.py:110-124]()

---

## Detailed Resource Reference

### Editor State (`mcpforunity://editor/state`)
The primary resource for workflow safety. It returns structured Pydantic models including `EditorStateData`, `EditorStateCompilation`, `EditorStateAdvice`, and `EditorStateStaleness` [Server/src/services/resources/editor_state.py:50-124]().
- **Advice Metrics**: Contains `ready_for_tools`, `blocking_reasons`, `recommended_retry_after_ms`, and `recommended_next_action` [Server/src/services/resources/editor_state.py:98-103]().
- **Staleness Tracking**: Calculates `age_ms` and `is_stale` (default threshold >2000ms to accommodate unfocused editor throttling) [Server/src/services/resources/editor_state.py:105-188]().

### Project Info (`mcpforunity://project/info`)
Inspects project configuration, active render pipelines, input systems, and installed package manifests.

### Instances (`mcpforunity://instances`)
Lists all connected Unity instances. In Stdio mode, it queries `get_unity_connection_pool()` [Server/src/services/resources/editor_state.py:163-175](); in HTTP mode, it queries `PluginHub.get_sessions()` [Server/src/services/resources/editor_state.py:144-156]().

Sources: [Server/src/services/resources/editor_state.py:50-188]()

---

## Resource Error Handling & Validation

- **Test Suite Interlock**: If test execution is active (`TestRunStatus.IsRunning`), resource requests or dependent tools return error payloads preventing state corruption [MCPForUnity/Editor/Tools/RefreshUnity.cs:28-35]().
- **URI Compliance Testing**: The integration test suite (`test_resource_uri_references.py`) parses all C# string literals and markdown documents to verify that any mention of resources uses the full `mcpforunity://` URI scheme format [Server/tests/test_resource_uri_references.py:117-170]().

Sources: [MCPForUnity/Editor/Tools/RefreshUnity.cs:28-35](), [Server/tests/test_resource_uri_references.py:117-170]()

---

# Page: CLI Usage

# CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/EditorWindowScreenshotUtility.cs](MCPForUnity/Editor/Helpers/EditorWindowScreenshotUtility.cs)
- [MCPForUnity/Editor/Tools/UnityReflect.cs](MCPForUnity/Editor/Tools/UnityReflect.cs)
- [Server/src/cli/CLI_USAGE_GUIDE.md](Server/src/cli/CLI_USAGE_GUIDE.md)
- [Server/src/cli/commands/camera.py](Server/src/cli/commands/camera.py)
- [Server/src/cli/commands/docs.py](Server/src/cli/commands/docs.py)
- [Server/src/cli/commands/reflect.py](Server/src/cli/commands/reflect.py)
- [Server/src/cli/main.py](Server/src/cli/main.py)
- [Server/src/services/tools/manage_camera.py](Server/src/services/tools/manage_camera.py)
- [Server/src/services/tools/unity_docs.py](Server/src/services/tools/unity_docs.py)
- [Server/src/services/tools/utils.py](Server/src/services/tools/utils.py)
- [Server/tests/test_cli.py](Server/tests/test_cli.py)
- [Server/tests/test_manage_camera.py](Server/tests/test_manage_camera.py)
- [Server/tests/test_unity_docs.py](Server/tests/test_unity_docs.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneHierarchyPagingTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneHierarchyPagingTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UnityReflectTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UnityReflectTests.cs)

</details>



This page details the `unity-mcp` command-line interface (CLI), providing direct terminal access to Unity Editor operations through the Model Context Protocol (MCP) server layer. It covers command structure, global options, command groups, advanced syntax rules, and the end-to-end data flow mapping shell commands to underlying code entities.

---

## Overview

The `unity-mcp` CLI is a Python [Click](https://click.palletsprojects.com/)-based command-line utility designed to communicate with the Unity MCP HTTP server [Server/src/cli/main.py:1-121](). It exposes dozens of command groups corresponding to Unity subsystems—such as GameObjects, scenes, cameras, UI, and scripts—allowing developers to script workflows, test functionalities, and integrate Unity operations directly into CI/CD pipelines [Server/src/cli/CLI_USAGE_GUIDE.md:1-15]().

**Key Architectural Features:**
- Direct HTTP communication with the MCP server without requiring an intermediate MCP protocol wrapper [Server/src/cli/main.py:186-213]().
- Multiple format options (`text`, `json`, `table`) handled via `format_output` [Server/src/cli/main.py:84-89](), [Server/src/cli/utils/output.py:1-10]().
- Configuration persistence via environment variables (`UNITY_MCP_HOST`, `UNITY_MCP_HTTP_PORT`, `UNITY_MCP_INSTANCE`, etc.) [Server/src/cli/main.py:63-100]().
- Multi-instance targeting via project name or instance hash identifiers [Server/src/cli/main.py:91-95]().
- Intelligent command suggestion handling using fuzzy matching on `click.Group.resolve_command` [Server/src/cli/main.py:35-59]().

Sources: [Server/src/cli/main.py:1-136](), [Server/src/cli/CLI_USAGE_GUIDE.md:1-15]()

---

## Installation and Entry Point

The CLI package resides under the Python server codebase and can be installed via `pip` or managed with `uv` [Server/src/CLI_USAGE_GUIDE.md:26-47]().

**Installation Workflow:**
```bash
# Install in development mode
pip install -e ./Server

# Or execute directly via uvx
uvx --from ./Server unity-mcp --help
```

**Entry Point Configuration:**
The package registers `unity-mcp` as a console script entry point pointing to `cli.main:cli` [Server/src/cli/main.py:61-102]().

Sources: [Server/src/CLI_USAGE_GUIDE.md:18-60](), [Server/src/cli/main.py:61-62]()

---

## CLI Architecture & Data Flow

The CLI acts as a lightweight translation layer, transforming command-line arguments and flags into JSON payloads transmitted via HTTP requests to the MCP server [Server/src/cli/main.py:186-214]().

Title: CLI to Unity Data Flow
```mermaid
graph TB
    subgraph "UserSpace"
        User["User executes:<br/>'unity-mcp scene hierarchy --max-depth 2'"]
    end
    
    subgraph "CLIProcess [Server/src/cli/main.py]"
        ClickCLI["cli.main.cli<br/>(Click Group)"]
        CmdScene["cli.commands.scene.hierarchy<br/>(Click Command)"]
        ConnUtils["cli.utils.connection.run_command<br/>(HTTP Dispatcher)"]
        
        ClickCLI --> CmdScene
        CmdScene --> ConnUtils
    end
    
    subgraph "ServerSpace [Server/src/services/tools]"
        FastMCP["FastMCP Server<br/>(HTTP Transport)"]
        ToolRegistry["services.registry.mcp_for_unity_tool"]
        SceneTool["services.tools.manage_scene<br/>(Tool Handler)"]
        
        ConnUtils -->|"POST /api/command"| FastMCP
        FastMCP --> ToolRegistry
        ToolRegistry --> SceneTool
    end
    
    subgraph "UnityEditorSpace [MCPForUnity/Editor]"
        Bridge["Unity Bridge Endpoint"]
        CS_Scene["ManageScene.HandleCommand()<br/>(C# Editor Tool)"]
        
        SceneTool -->|"Unity Transport"| Bridge
        Bridge --> CS_Scene
    end
    
    CS_Scene -- "JSON-RPC Response" --> SceneTool
    SceneTool -- "Result dict" --> ConnUtils
    ConnUtils -- "Formatted Text/JSON" --> User
```

**Execution Steps:**
1. **Command Resolution:** `click.Group.resolve_command` parses command groups (e.g., `scene`) and subcommands (e.g., `hierarchy`), injecting suggestions if a command is mistyped [Server/src/cli/main.py:35-58]().
2. **Parameter Serialization:** CLI options are packed into a Python dictionary (`params_dict`) [Server/src/cli/main.py:198-213]().
3. **HTTP Transport:** `run_command` sends a POST request through `httpx` to the configured endpoint [Server/src/cli/main.py:14-19](), [Server/tests/test_cli.py:181-205]().
4. **Unity Execution & Response:** The C# handler (`ManageScene.HandleCommand()`) processes the payload and returns results through the bridge back to the CLI shell [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneHierarchyPagingTests.cs:31-64]().

Sources: [Server/src/cli/main.py:1-240](), [Server/src/cli/commands/scene.py:1-81](), [Server/tests/test_cli.py:111-176]()

---

## Global Options

Global options must be specified **before** any command group or subcommand [Server/src/CLI_USAGE_GUIDE.md:142-164]().

| Option | Short Flag | Environment Variable | Default | Description |
|--------|------------|----------------------|---------|-------------|
| `--host` | `-h` | `UNITY_MCP_HOST` | `127.0.0.1` | MCP server IP address or hostname. |
| `--port` | `-p` | `UNITY_MCP_HTTP_PORT` | `8080` | MCP server HTTP port. |
| `--timeout` | `-t` | `UNITY_MCP_TIMEOUT` | `30` | Request timeout duration in seconds. |
| `--format` | `-f` | `UNITY_MCP_FORMAT` | `text` | Output presentation format (`text`, `json`, `тавли`). |
| `--instance` | `-i` | `UNITY_MCP_INSTANCE` | `None` | Target specific Unity instance by hash or `Name@hash`. |
| `--verbose` | `-v` | N/A | `False` | Enable detailed CLI logging. |

Sources: [Server/src/cli/main.py:63-100](), [Server/src/CLI_USAGE_GUIDE.md:146-154]()

---

## Command Groups and Worked Examples

### Scene Management (`scene`)
Handles scene hierarchies, loading, saving, and multi-scene workflows [Server/src/cli/commands/scene.py:13-16]().

**Examples:**
```bash
# Retrieve scene hierarchy with depth constraints
unity-mcp scene hierarchy --max-depth 2 --limit 20

# Open a scene additively
unity-mcp scene open-additive "Assets/Scenes/Environment.unity"
```
Sources: [Server/src/cli/commands/scene.py:19-250](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneHierarchyPagingTests.cs:31-64]()

### Camera and Rendering (`camera`)
Manages standard Unity cameras and Cinemachine features [Server/src/cli/commands/camera.py:34-37]().

**Examples:**
```bash
# Create a Cinemachine third-person follow camera
unity-mcp camera create --name "MainCam" --preset third_person --follow "Player"

# Adjust lens properties
unity-mcp camera set-lens "MainCam" --fov 60 --near 0.1 --far 1000

# Capture a viewport screenshot
unity-mcp camera screenshot --fileName "Capture.png" --include-image
```
Sources: [Server/src/cli/commands/camera.py:44-205](), [MCPForUnity/Editor/Helpers/EditorWindowScreenshotUtility.cs:42-115]()

### UI Management (`ui`)
Controls UI Toolkit asset creation, UXML/USS structures, and panel configurations [MCPForUnity/Editor/Tools/ManageUI.cs:16-17]().

**Examples:**
```bash
# List all UI assets in the project
unity-mcp ui list

# Create a new UXML file
unity-mcp ui create --path "Assets/UI/HUD.uxml" --contents "<ui:UXML .../>"
```
Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:48-109](), [Server/src/cli/main.py:186-213]()

---

## Advanced CLI Usage

### Multi-Value Options (Vectors and Colors)
Options expecting multi-dimensional vectors (position, rotation, scale) or color components (RGBA) must be passed as **space-separated values**, never as comma-separated strings [Server/src/CLI_USAGE_GUIDE.md:187-201]().

**✅ Correct:**
```bash
unity-mcp gameobject modify "Cube" --position 0 2.5 0
unity-mcp material set-color "Assets/Red.mat" 1 0 0 1
```

**❌ Incorrect:**
```bash
unity-mcp gameobject modify "Cube" --position "0,2.5,0"
```
Sources: [Server/src/CLI_USAGE_GUIDE.md:187-236](), [Server/src/services/tools/utils.py:135-188]()

### Raw Command Execution
Bypasses subcommand parsers to send raw JSON payloads directly to server tool handlers [Server/src/cli/main.py:186-197]().

```bash
unity-mcp raw manage_scene '{"action": "get_hierarchy", "pageSize": 5}'
```
Sources: [Server/src/cli/main.py:186-197]()

### Paging and Cursors
Large scene hierarchies and resource lists are paginated to maintain performance and avoid payload bloat [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneHierarchyPagingTests.cs:31-64]().

```bash
# Fetch first page with size limit
unity-mcp scene hierarchy --limit 10

# Fetch subsequent pages using the cursor token
unity-mcp scene hierarchy --limit 10 --cursor "cursor_token_string"
```
Sources: [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneHierarchyPagingTests.cs:31-104]()

---

## Command Mapping (Natural Language to Code Entity Space)

Title: CLI Command to Code Entity Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CLI_Scene["unity-mcp scene"]
        CLI_Cam["unity-mcp camera"]
        CLI_Reflect["unity-mcp reflect"]
    end

    subgraph "PythonServerSpace [Server/src/services/tools]"
        Srv_Scene["manage_scene<br/>(services.tools.manage_scene)"]
        Srv_Cam["manage_camera<br/>(services.tools.manage_camera)"]
        Srv_Reflect["unity_reflect<br/>(services.tools.unity_docs)"]
    end

    subgraph "CSharpCodeEntitySpace [MCPForUnity/Editor/Tools]"
        CS_Scene["ManageScene.HandleCommand()<br/>(ManageScene.cs)"]
        CS_Cam["ManageCamera.HandleCommand()<br/>(ManageCamera.cs)"]
        CS_Reflect["UnityReflect.HandleCommand()<br/>(UnityReflect.cs)"]
    end

    CLI_Scene --> Srv_Scene --> CS_Scene
    CLI_Cam --> Srv_Cam --> CS_Cam
    CLI_Reflect --> Srv_Reflect --> CS_Reflect
```

Sources: [Server/src/cli/main.py:221-235](), [MCPForUnity/Editor/Tools/UnityReflect.cs:101-136](), [Server/src/services/tools/unity_docs.py:1-15]()

---

# Page: Script Management

# Script Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/Graphics/SkyboxOps.cs](MCPForUnity/Editor/Tools/Graphics/SkyboxOps.cs)
- [MCPForUnity/Editor/Tools/ManageScript.cs](MCPForUnity/Editor/Tools/ManageScript.cs)
- [Server/src/services/resources/custom_tools.py](Server/src/services/resources/custom_tools.py)
- [Server/src/services/tools/execute_custom_tool.py](Server/src/services/tools/execute_custom_tool.py)
- [Server/src/services/tools/find_in_file.py](Server/src/services/tools/find_in_file.py)
- [Server/src/services/tools/manage_script.py](Server/src/services/tools/manage_script.py)
- [Server/src/services/tools/script_apply_edits.py](Server/src/services/tools/script_apply_edits.py)
- [Server/src/transport/plugin_registry.py](Server/src/transport/plugin_registry.py)
- [Server/tests/integration/test_plugin_registry_user_isolation.py](Server/tests/integration/test_plugin_registry_user_isolation.py)
- [Server/tests/test_tool_annotations.py](Server/tests/test_tool_annotations.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs)

</details>



This page documents the script management tools available in MCP for Unity, which enable creating, reading, editing, validating, and deleting C# scripts programmatically. These tools provide both high-level structured edits (method replacement, insertion, deletion) and low-level character-precise edits with SHA-based concurrency control.

For general tool discovery and organization, see [Tool Categories and Discovery](#5.1). For script compilation workflows and the `refresh_unity` tool, see [Scene and Editor Control](#5.7).

---

## Overview

The script management subsystem provides tools that route through `ManageScript.cs` on the Unity side [MCPForUnity/Editor/Tools/ManageScript.cs:54-56]() and Python tool wrappers on the server side [Server/src/services/tools/manage_script.py:71-91](). These tools are exposed via the Python MCP server and mapped to specific C# actions.

| Tool | Purpose | Mutating | Requires SHA |
|------|---------|----------|--------------|
| `create_script` | Create new C# script files | Yes | No |
| `script_apply_edits` | Apply structured edits (replace/insert/delete methods) | Yes | No |
| `apply_text_edits` | Apply precise character-range edits | Yes | Yes |
| `validate_script` | Check syntax/semantics without modification | No | No |
| `get_sha` | Compute SHA256 hash for concurrency control | No | No |
| `delete_script` | Delete script files | Yes | No |
| `find_in_file` | Search script contents with regex | No | No |
| `manage_script_capabilities` | Check/Configure script editing features (e.g., Roslyn) | No | No |

All mutating operations automatically trigger asset database refresh and compilation via internal refresh helpers unless explicitly deferred.

Sources: [MCPForUnity/Editor/Tools/ManageScript.cs:54-56](), [Server/src/services/tools/manage_script.py:71-91](), [Server/src/services/tools/script_apply_edits.py:9-15]()

---

## Architecture

The following diagram illustrates the flow from a Natural Language request to the specific C# entities responsible for script manipulation.

**Natural Language to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Create[""Create a script named PlayerController""]
        NL_Edit[""Add a jump method to the script""]
    end

    subgraph "Python Server (Code Entity Space)"
        Py_Manage[""manage_script.py""]
        Py_Edits[""script_apply_edits.py""]
        Py_Lexer[""_iter_csharp_tokens()""]
    end

    subgraph "Unity Editor (Code Entity Space)"
        CS_Manage[""ManageScript.cs""]
        CS_Handle[""HandleCommand()""]
        CS_Resolve[""TryResolveUnderAssets()""]
    end

    NL_Create --> Py_Manage
    NL_Edit --> Py_Edits
    Py_Manage --> CS_Handle
    Py_Edits --> Py_Lexer
    Py_Edits --> CS_Handle
    CS_Handle --> CS_Resolve
```
Sources: [MCPForUnity/Editor/Tools/ManageScript.cs:55-124](), [Server/src/services/tools/manage_script.py:10-106](), [Server/src/services/tools/script_apply_edits.py:17-26]()

---

## create_script

Creates a new C# script file with optional template generation and immediate validation.

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | string | Yes | The class name/filename (without .cs) |
| `path` | string | No | Directory relative to Assets/ (defaults to "Scripts") |
| `contents` | string | No | Script source code |
| `scriptType` | string | No | Template hint: "MonoBehaviour", "ScriptableObject" |
| `namespace` | string | No | Wraps generated template in namespace |

### Behavior

1. **Path Resolution**: Validates path is under `Assets/` and not a reparse point (symlink) using `TryResolveUnderAssets` [MCPForUnity/Editor/Tools/ManageScript.cs:60-120]().
2. **Template Generation**: If `contents` is null, calls internal template generators based on `scriptType` [MCPForUnity/Editor/Tools/ManageScript.cs:177-178]().
3. **Validation**: Runs syntax validation (balanced delimiters) and basic name regex check `^[a-zA-Z_][a-zA-Z0-9_]*$` before writing [MCPForUnity/Editor/Tools/ManageScript.cs:180-185]().
4. **Auto-Refresh**: Triggers `AssetDatabase.ImportAsset` and compilation requests upon successful write.

Sources: [MCPForUnity/Editor/Tools/ManageScript.cs:60-120](), [MCPForUnity/Editor/Tools/ManageScript.cs:124-185]()

---

## script_apply_edits

Applies high-level structured edits to C# scripts using a custom C# lexer and anchor-based positioning. This is safer than raw text edits for method-level changes.

### C# Lexer Implementation
The Python side implements `_iter_csharp_tokens` [Server/src/services/tools/script_apply_edits.py:17-33](), a single-pass lexer that handles:
- Regular, verbatim, and interpolated strings [Server/src/services/tools/script_apply_edits.py:20-23]().
- C# 11 raw string literals (triple+ quotes) [Server/src/services/tools/script_apply_edits.py:72-83]().
- Comments (single and multi-line) [Server/src/services/tools/script_apply_edits.py:40-70]().

### Operation Types
Common operations include `replace_method`, `insert_method`, and `delete_method`. These rely on identifying code blocks and ensuring brace balance via `CheckBalancedDelimiters` in C# [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:40-46]().

Sources: [Server/src/services/tools/script_apply_edits.py:17-165](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:40-60]()

---

## apply_text_edits

Applies precise character-range edits with SHA-based precondition checking to prevent concurrent modification conflicts.

### Concurrency Control
The tool uses SHA256 hashing via cryptographic utilities [MCPForUnity/Editor/Tools/ManageScript.cs:12](). If `precondition_sha256` is provided, the tool validates it against the current file on disk before applying any changes [Server/src/services/tools/manage_script.py:96-102]().

### Parameters
- `uri`: The script location (supports `mcpforunity://path/`, `file://`, and plain `Assets/` paths) [Server/src/services/tools/manage_script.py:19-41]().
- `edits`: A list of `dict` containing `startLine`, `startCol`, `endLine`, `endCol`, and `newText` (1-indexed) [Server/src/services/tools/manage_script.py:118-119]().

### URI Resolution
The `_split_uri` function normalizes paths, handling UNC paths, percent-decoding, and resolving paths relative to the `Assets/` root [Server/src/services/tools/manage_script.py:19-68]().

Sources: [Server/src/services/tools/manage_script.py:19-152](), [MCPForUnity/Editor/Tools/ManageScript.cs:12-13]()

---

## validate_script

Validates C# script syntax and semantics without writing to disk.

### Validation Pipeline
The system supports different `ValidationLevel` settings [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:147-150]():
1. **Basic**: Balanced brace/bracket/parenthesis checking via `CheckBalancedDelimiters` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:79-87]().
2. **Standard**: Includes duplicate method signature detection using `CheckDuplicateMethodSignatures` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:142-143]().
3. **Strict (Roslyn)**: If the `USE_ROSLYN` symbol is defined, it uses `Microsoft.CodeAnalysis` for full compiler diagnostics including line numbers and error codes [MCPForUnity/Editor/Tools/ManageScript.cs:14-18]().

Sources: [MCPForUnity/Editor/Tools/ManageScript.cs:14-53](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:79-160]()

---

## get_sha and delete_script

Additional utility tools for asset integrity and lifecycle management:
- **`get_sha`**: Computes and returns the SHA256 hash of a script file on disk, allowing clients to establish preconditions before calling `apply_text_edits`.
- **`delete_script`**: Deletes a script file under `Assets/`, invoking `AssetDatabase.DeleteAsset` and triggering asset refresh.

Sources: [MCPForUnity/Editor/Tools/ManageScript.cs:54-124](), [Server/src/services/tools/manage_script.py:71-91]()

---

## find_in_file

Searches script contents using regex patterns and returns line numbers with excerpts.

### Implementation
1. **Read**: Fetches file content via Unity `manage_script` action `read` [Server/src/services/tools/find_in_file.py:93-102]().
2. **Search**: Performs regex search using Python's `re` module with `re.MULTILINE` and optional `re.IGNORECASE` [Server/src/services/tools/find_in_file.py:120-131]().
3. **Map**: Calculates line numbers by counting newlines up to the match start index [Server/src/services/tools/find_in_file.py:151]().

Sources: [Server/src/services/tools/find_in_file.py:68-182]()

---

## manage_script_capabilities

Exposes information about active script parsing capabilities, such as whether Roslyn compiler services (`USE_ROSLYN`) are enabled in the current Unity editor environment, and configures validation settings.

Sources: [Server/tests/test_tool_annotations.py:33-43](), [MCPForUnity/Editor/Tools/ManageScript.cs:14-52]()

---

## C# Editing Workflow

The following diagram describes the recommended workflow for modifying scripts to ensure compilation safety and consistency.

**Script Editing Lifecycle**
```mermaid
sequenceDiagram
    participant AI as AI Client
    participant Srv as Python Server
    participant Unity as Unity Editor (ManageScript)

    AI->>Srv: find_in_file(pattern="void Start")
    Srv->>Unity: Search Assets/Scripts/Player.cs
    Unity-->>AI: Match found at Line 12
    AI->>Srv: apply_text_edits(uri="...", edits=[...], precondition_sha="...")
    Srv->>Unity: Validate SHA & Apply Edit
    Unity->>Unity: CheckBalancedDelimiters()
    Unity->>Unity: AssetDatabase.ImportAsset()
    Unity-->>AI: Success (SHA: new_hash)
    AI->>Srv: refresh_unity(mode="force")
    Srv->>Unity: RequestScriptCompilation()
```

### Reload Recovery
Mutating script operations trigger Unity domain reloads, which can sever transport connections. The Python server handles this via `send_mutation` and `wait_for_editor_ready` [Server/src/services/tools/refresh_unity.py:92-135](). If a connection is lost during a mutation, the server polls the `mcpforunity://editor/state` resource until the `ready_for_tools` flag is true [Server/src/services/tools/refresh_unity.py:34-61]().

Sources: [Server/src/services/tools/manage_script.py:106-152](), [MCPForUnity/Editor/Tools/ManageScript.cs:124-185](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:40-60](), [Server/src/services/tools/refresh_unity.py:34-135]()

---

# Page: GameObject and Component Management

# GameObject and Component Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs.meta)
- [MCPForUnity/Editor/Helpers/ComponentOps.cs](MCPForUnity/Editor/Helpers/ComponentOps.cs)
- [MCPForUnity/Editor/Helpers/McpLogRecord.cs](MCPForUnity/Editor/Helpers/McpLogRecord.cs)
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs](MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs)
- [MCPForUnity/Editor/Tools/GameObjects/GameObjectComponentHelpers.cs](MCPForUnity/Editor/Tools/GameObjects/GameObjectComponentHelpers.cs)
- [MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs](MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs)
- [MCPForUnity/Editor/Tools/ManageMaterial.cs](MCPForUnity/Editor/Tools/ManageMaterial.cs)
- [MCPForUnity/Editor/Tools/ManageScriptableObject.cs](MCPForUnity/Editor/Tools/ManageScriptableObject.cs)
- [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs](MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs)
- [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs.meta](MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs.meta)
- [Server/src/cli/commands/gameobject.py](Server/src/cli/commands/gameobject.py)
- [Server/src/cli/commands/material.py](Server/src/cli/commands/material.py)
- [Server/src/services/tools/find_gameobjects.py](Server/src/services/tools/find_gameobjects.py)
- [Server/src/services/tools/manage_asset.py](Server/src/services/tools/manage_asset.py)
- [Server/src/services/tools/manage_components.py](Server/src/services/tools/manage_components.py)
- [Server/src/services/tools/manage_gameobject.py](Server/src/services/tools/manage_gameobject.py)
- [Server/src/services/tools/manage_material.py](Server/src/services/tools/manage_material.py)
- [Server/src/services/tools/manage_tools.py](Server/src/services/tools/manage_tools.py)
- [Server/tests/integration/test_manage_gameobject_is_static.py](Server/tests/integration/test_manage_gameobject_is_static.py)
- [Server/tests/integration/test_tool_signatures_paging.py](Server/tests/integration/test_tool_signatures_paging.py)
- [Server/tests/test_manage_gameobject.py](Server/tests/test_manage_gameobject.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/GameObjectComponentHelpersErrorTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/GameObjectComponentHelpersErrorTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/GameObjectComponentHelpersErrorTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/GameObjectComponentHelpersErrorTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGameObjectCreateTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGameObjectCreateTests.cs)
- [website/docs/reference/tools/core/manage_gameobject.md](website/docs/reference/tools/core/manage_gameobject.md)

</details>



This document describes the GameObject and component management tools that enable AI clients to create, modify, query, and delete GameObjects and their associated components in the Unity Editor through the Model Context Protocol (MCP).

---

## Overview

The GameObject management system provides a high-level interface for manipulating the Unity scene hierarchy. It bridges natural language requests (e.g., "Add a Rigidbody to the Player") to precise Unity Engine API calls while handling complex tasks like type resolution, property coercion, and undo/redo persistence.

The system is primarily composed of three tools:
1. `manage_gameobject`: Core lifecycle operations (create, modify, delete, duplicate, move, look_at) [Server/src/services/tools/manage_gameobject.py:123-140]().
2. `manage_components`: Granular component-level operations (add, remove, set_property) [Server/src/services/tools/manage_components.py:16-24]().
3. `find_gameobjects`: Advanced search capabilities by name, tag, layer, path, or component [Server/src/services/tools/find_gameobjects.py:26-52]().

Sources: [Server/src/services/tools/manage_gameobject.py:123-140](), [Server/src/services/tools/manage_components.py:16-24](), [Server/src/services/tools/find_gameobjects.py:26-52]()

---

## Tool Implementations

### manage_gameobject
The `manage_gameobject` tool is the primary entry point for GameObject CRUD. It supports complex actions such as `move_relative` and `look_at`, and handles the normalization of input types (e.g., converting list/dict positions into Unity `Vector3`) [Server/src/services/tools/manage_gameobject.py:136-160]().

**Key Actions:**
* **create**: Creates a new GameObject or primitive. Supports adding components and setting initial properties via `components_to_add` in a single call [Server/src/services/tools/manage_gameobject.py:14-30](), [Server/src/services/tools/manage_gameobject.py:138-140]().
* **modify**: Updates transform, name, tag, layer, static flags, and active state. It includes specialized logic for renaming prefab roots, ensuring the underlying asset file is also renamed via `AssetDatabase.RenameAsset` to avoid Unity "Main Object Name" warnings [MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs:41-74]().
* **look_at**: Rotates a GameObject to face a target position or another object [Server/src/services/tools/manage_gameobject.py:138-140]().
* **move_relative**: Moves an object relative to a reference object (e.g., "move 2 units to the right of the Player") [Server/src/services/tools/manage_gameobject.py:138-140]().

Sources: [Server/src/services/tools/manage_gameobject.py:14-140](), [MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs:13-74]()

### manage_components
This tool provides specialized access to the component stack of a GameObject. It is designed for cases where multiple components of the same type might exist, using `component_index` for disambiguation. It handles physics safety by preventing the mixing of 2D and 3D physics components on the same object via `CheckPhysicsConflict` [MCPForUnity/Editor/Helpers/ComponentOps.cs:49-54]().

Sources: [Server/src/services/tools/manage_components.py:25-63](), [MCPForUnity/Editor/Helpers/ComponentOps.cs:49-54]()

### find_gameobjects
A dedicated search tool that returns instance IDs and hierarchy paths. It supports multiple search methods including `by_component` which performs assembly scanning via `ComponentResolver` to find GameObjects with specific script types [Server/src/services/tools/find_gameobjects.py:26-52]().

Sources: [Server/src/services/tools/find_gameobjects.py:26-52]()

---

## Component Operations (ComponentOps)

The `ComponentOps` static class is the core engine for component manipulation. It abstracts Unity's reflection and `SerializedProperty` systems to provide a unified `SetProperty` interface [MCPForUnity/Editor/Helpers/ComponentOps.cs:16-17]().

### Property Setting Strategies
When an AI requests a property change, `ComponentOps.SetProperty` evaluates the target member and chooses the most stable strategy:

1. **UnityEvent Strategy**: Members derived from `UnityEventBase` are set via `SetViaSerializedProperty`. Setting these via reflection creates disconnected objects that fail to save persistent calls [MCPForUnity/Editor/Helpers/ComponentOps.cs:169-176]().
2. **Reflection Strategy**: Standard properties and fields are set using `BindingFlags.IgnoreCase` to tolerate minor casing errors from LLMs. It attempts properties, then fields, then non-public serialized fields via reflection [MCPForUnity/Editor/Helpers/ComponentOps.cs:165-167]().
3. **SerializedProperty Strategy**: If reflection fails or for specific Unity-internal types, the system falls back to the `SerializedObject` API to ensure the change is recorded in Unity's undo system via `Undo.RecordObject` [MCPForUnity/Editor/Helpers/ComponentOps.cs:169-176](), [MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs:31-32]().

Sources: [MCPForUnity/Editor/Helpers/ComponentOps.cs:16-180](), [MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs:31-32]()

---

## Advanced Object Reference Resolution

The system supports sophisticated object reference resolution for properties that require other GameObjects, Components, or Assets (like Materials or Sprites).

* **Instance IDs**: Integers are treated as direct Unity Instance IDs via `GetInstanceIDCompat` [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:32]().
* **Search Instructions**: A property value can be a dictionary containing search instructions, e.g., `{"find": "Player", "method": "by_name"}` [Server/src/services/tools/manage_gameobject.py:140-146]().
* **Asset GUIDs**: References to project assets can be resolved via `AssetDatabase.GUIDToAssetPath` [MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs:55-56]().

Sources: [Server/src/services/tools/manage_gameobject.py:140-146](), [MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs:55-56]()

---

## GameObject and Component Flow

The following sequence diagram illustrates the flow from a Python tool call to the Unity C# execution layer.

Title: "Tool Execution Sequence"
```mermaid
sequenceDiagram
    participant AI as "AIClient"
    participant PY as "manage_gameobject"
    participant UT as "StdioBridgeHost"
    participant Dispatch as "TransportCommandDispatcher"
    participant Mod as "GameObjectModify"
    participant Ops as "ComponentOps"

    AI->>PY: "Action: modify, Target: Cube"
    PY->>PY: "normalize_vector3()"
    PY->>UT: "JSON-RPC manage_gameobject"
    UT->>Dispatch: "Queue Command"
    Dispatch->>Mod: "Handle(params)"
    Mod->>Mod: "FindObjectInternal(Cube)"
    Mod->>Ops: "AddComponent/SetProperty"
    Ops->>Ops: "TrySetViaReflection()"
    Mod-->>AI: "SuccessResponse"
```

Sources: [Server/src/services/tools/manage_gameobject.py:123-160](), [MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs:15-35](), [MCPForUnity/Editor/Helpers/ComponentOps.cs:179-180](), [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:90-119]()

---

## Natural Language Space to Code Entity Space Bridge

Title: "Bridge Natural Language To Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input[""Player""]
        Prop[""mass""]
        Val[""5.0""]
    end

    subgraph "CodeEntitySpace"
        Lookup[""ManageGameObjectCommon.FindObjectInternal()""]
        Resolver[""ObjectResolver.Resolve()""]
        COps[""ComponentOps.SetProperty()""]
        Undo[""UnityEditor.Undo.RecordObject()""]
    end

    Input --> Lookup
    Lookup -->|GameObject| Resolver
    Prop --> COps
    Val --> COps
    COps --> Undo
    Undo -->|Success| Unity[""UnityEngine.Component""]
```

Sources: [MCPForUnity/Editor/Helpers/ComponentOps.cs:149-181](), [MCPForUnity/Editor/Tools/GameObjects/GameObjectModify.cs:31-32]()

---

## ScriptableObject Management

While GameObjects live in the scene, `manage_scriptable_object` handles data assets. It uses a **patching** system based on Unity `SerializedObject` paths rather than reflection, ensuring that complex data structures (like lists and nested classes) are modified in a way that Unity's serialization system understands [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:14-20]().

* **create**: Creates an instance of a `ScriptableObject` type via `ScriptableObject.CreateInstance` and saves it as an `.asset` file [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:127-130]().
* **modify**: Applies a list of patches to an existing asset [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:74-75]().
* **GUID Preservation**: When overwriting an asset, the tool uses `EditorUtility.CopySerialized` to preserve the existing asset's GUID, preventing broken references in the project [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:144-151]().

Sources: [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:14-151]()

---

# Page: Asset and Material Management

# Asset and Material Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/TextureOps.cs](MCPForUnity/Editor/Helpers/TextureOps.cs)
- [MCPForUnity/Editor/Helpers/TextureOps.cs.meta](MCPForUnity/Editor/Helpers/TextureOps.cs.meta)
- [MCPForUnity/Editor/Tools/ManageAsset.cs](MCPForUnity/Editor/Tools/ManageAsset.cs)
- [MCPForUnity/Editor/Tools/ManageShader.cs](MCPForUnity/Editor/Tools/ManageShader.cs)
- [MCPForUnity/Editor/Tools/ManageTexture.cs](MCPForUnity/Editor/Tools/ManageTexture.cs)
- [MCPForUnity/Editor/Tools/ManageTexture.cs.meta](MCPForUnity/Editor/Tools/ManageTexture.cs.meta)
- [Server/src/cli/commands/texture.py](Server/src/cli/commands/texture.py)
- [Server/src/services/tools/manage_texture.py](Server/src/services/tools/manage_texture.py)
- [TestProjects/UnityMCPTests/Assets/Scenes.meta](TestProjects/UnityMCPTests/Assets/Scenes.meta)
- [TestProjects/UnityMCPTests/Assets/Scenes/SampleScene.unity](TestProjects/UnityMCPTests/Assets/Scenes/SampleScene.unity)
- [TestProjects/UnityMCPTests/Assets/Scenes/SampleScene.unity.meta](TestProjects/UnityMCPTests/Assets/Scenes/SampleScene.unity.meta)
- [TestProjects/UnityMCPTests/Assets/Scripts.meta](TestProjects/UnityMCPTests/Assets/Scripts.meta)
- [TestProjects/UnityMCPTests/Assets/Tests.meta](TestProjects/UnityMCPTests/Assets/Tests.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/WebSocketTransportClientTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/WebSocketTransportClientTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/WebSocketTransportClientTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/WebSocketTransportClientTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialDirectPropertiesTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialDirectPropertiesTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialParameterToolTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialParameterToolTests.cs)
- [TestProjects/UnityMCPTests/Packages/manifest.json](TestProjects/UnityMCPTests/Packages/manifest.json)
- [TestProjects/UnityMCPTests/ProjectSettings/Packages/com.unity.testtools.codecoverage/Settings.json](TestProjects/UnityMCPTests/ProjectSettings/Packages/com.unity.testtools.codecoverage/Settings.json)
- [TestProjects/UnityMCPTests/ProjectSettings/ProjectVersion.txt](TestProjects/UnityMCPTests/ProjectSettings/ProjectVersion.txt)

</details>



## Purpose and Scope

This document covers Unity asset and material operations through the `manage_asset`, `manage_material`, `manage_texture`, and `manage_shader` tools. These tools provide a robust interface for manipulating the project workspace without manual Editor interaction:

- **Asset Management** (`manage_asset`): Creating, modifying, searching, moving, duplicating, and deleting project assets within the `Assets/` folder. [MCPForUnity/Editor/Tools/ManageAsset.cs:26-45]()
- **Material Management** (`manage_material`): Creating materials, setting shader properties (floats, vectors, colors, textures), and assigning materials to renderers. [MCPForUnity/Editor/Tools/ManageMaterial.cs:12-56]()
- **Texture Management** (`manage_texture`): Procedural texture generation with patterns (checkerboard, stripes, grid, etc.), gradients, noise, pixel manipulation, and texture import settings configuration. [MCPForUnity/Editor/Tools/ManageTexture.cs:16-32]()
- **Shader Management** (`manage_shader`): Shader file CRUD operations (`create`, `read`, `update`, `delete`), base64 encoding support, and Unity `Shader.Find` collision validation. [MCPForUnity/Editor/Tools/ManageShader.cs:12-17]()

For script-specific operations, see page 5.4. For scene operations, see page 5.7. For GameObject component management, see page 5.5.

Sources: `MCPForUnity/Editor/Tools/ManageAsset.cs:26-45]`, `MCPForUnity/Editor/Tools/ManageMaterial.cs:12-56]`, `MCPForUnity/Editor/Tools/ManageTexture.cs:16-32]`, `MCPForUnity/Editor/Tools/ManageShader.cs:12-17]`

---

## Command Architecture and Data Flow

### Action Dispatcher Pattern

The asset and material tools employ a centralized dispatch pattern in C# static classes (`ManageAsset`, `ManageMaterial`, `ManageTexture`, `ManageShader`). Requests arrive as JSON payloads via the transport layer, where `HandleCommand(JObject @params)` evaluates the `action` parameter and routes execution to specific helper functions.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL1["\"Create a gold URP lit material\""]
        NL2["\"Generate a procedural checkerboard texture\""]
    end

    subgraph "Python Server Space"
        Srv1["manage_asset (Server/src/services/tools/manage_asset.py)"]
        Srv2["manage_texture (Server/src/services/tools/manage_texture.py)"]
    end

    subgraph "Code Entity Space"
        Bridge["Unity Transport Dispatcher"]
        HAsset["ManageAsset.HandleCommand<br/>(MCPForUnity/Editor/Tools/ManageAsset.cs:47)"]
        HTex["ManageTexture.HandleCommand<br/>(MCPForUnity/Editor/Tools/ManageTexture.cs:47)"]
        CreateAssetImpl["ManageAsset.CreateAsset<br/>(MCPForUnity/Editor/Tools/ManageAsset.cs:164)"]
        CreateTexImpl["ManageTexture.CreateTexture<br/>(MCPForUnity/Editor/Tools/ManageTexture.cs:97)"]
        AssetDB["UnityEditor.AssetDatabase"]
    end

    NL1 --> Srv1
    NL2 --> Srv2
    Srv1 -->|"JSON-RPC"| Bridge
    Srv2 -->|"JSON-RPC"| Bridge
    Bridge --> HAsset
    Bridge --> HTex
    HAsset -->|"action='create'"| CreateAssetImpl
    HTex -->|"action='create'"| CreateTexImpl
    CreateAssetImpl --> AssetDB
    CreateTexImpl --> AssetDB
```

Sources: `MCPForUnity/Editor/Tools/ManageAsset.cs:47-128]`, `MCPForUnity/Editor/Tools/ManageTexture.cs:47-93]`, `Server/src/services/tools/manage_asset.py:1-53]`

---

## Asset Management (`manage_asset`)

### Valid Action List

The `manage_asset` tool (`ManageAsset`) enforces a strict whitelist of supported actions [MCPForUnity/Editor/Tools/ManageAsset.cs:32-45]():

| Action | Purpose | Destructive | Requires Path |
|--------|---------|-------------|---------------|
| `import` | Re-import existing asset or update settings | No | Yes |
| `create` | Create new asset (Material, Folder, etc.) | No | Yes |
| `modify` | Update asset properties or component values | Yes | Yes |
| `delete` | Remove asset from project and disk | Yes | Yes |
| `duplicate` | Copy asset to a new location | No | Yes |
| `move` / `rename` | Relocate or rename asset in project | Yes | Yes |
| `search` | Find assets matching criteria (`t:<type>`) | No | Optional |
| `get_info` | Retrieve asset metadata and optional preview | No | Yes |
| `create_folder` | Create a directory path under `Assets/` | No | Yes |
| `get_components` | Retrieve components from a prefab asset | No | Yes |

### Implementation Details
- **Path Sanitization**: All incoming asset paths are processed via `AssetPathUtility.SanitizeAssetPath` to guarantee they are rooted within `Assets/` [MCPForUnity/Editor/Tools/ManageAsset.cs:136]().
- **Material Creation**: When creating materials (`assetType` = `"Material"`), the tool supports explicit shader specification or defaults to pipeline-aware shaders [MCPForUnity/Editor/Tools/ManageAsset.cs:199-223]().
- **Search Filtering**: Supports filter syntax such as `t:Texture2D`, `t:Material`, or folder-scoped searches using `AssetDatabase.FindAssets` [MCPForUnity/Editor/Tools/ManageAsset.cs:627-730]().

Sources: `MCPForUnity/Editor/Tools/ManageAsset.cs:32-45]`, `MCPForUnity/Editor/Tools/ManageAsset.cs:136]`, `MCPForUnity/Editor/Tools/ManageAsset.cs:199-223]`, `MCPForUnity/Editor/Tools/ManageAsset.cs:627-730]`

---

## Material Management (`manage_material`)

### Material Operations and Property Handling

The material management tools (`manage_material` in Python and `ManageMaterial` in C#) handle shader property assignment and renderer material slots.

- **`set_material_shader_property`**: Sets float, integer, color, vector, or texture properties on a material asset. Textures are resolved via `ObjectResolver` using paths or GUIDs [MCPForUnity/Editor/Tools/ManageMaterial.cs:74-127]().
- **`assign_material_to_renderer`**: Assigns a material asset to a specific submesh slot on a `Renderer` component, supporting shared materials or property blocks [Server/src/services/tools/manage_material.py:55-62]().
- **Alias Resolution**: Property names are normalized via `MaterialOps.ResolvePropertyName` to map common pipeline naming differences (e.g., Built-in `_Color` vs URP `_BaseColor`, or `_MainTex` vs `_BaseMap`) [MCPForUnity/Editor/Tools/ManageMaterial.cs:97]().

Sources: `MCPForUnity/Editor/Tools/ManageMaterial.cs:74-127]`, `Server/src/services/tools/manage_material.py:24-64]`, `MCPForUnity/Editor/Tools/ManageMaterial.cs:97]`

---

## Texture Management (`manage_texture`)

### Procedural Generation Pipeline

The `manage_texture` tool (`ManageTexture`) provides procedural generation capabilities, allowing AI assistants to create texture assets directly without external files [MCPForUnity/Editor/Tools/ManageTexture.cs:11-17]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL["\"Generate a 256x256 checkerboard texture asset\""]
    end

    subgraph "Python Server Space"
        PyTool["manage_texture tool<br/>(Server/src/services/tools/manage_texture.py)"]
    end

    subgraph "Code Entity Space"
        CSharpHandler["ManageTexture.HandleCommand<br/>(MCPForUnity/Editor/Tools/ManageTexture.cs:47)"]
        CreateTex["ManageTexture.CreateTexture<br/>(MCPForUnity/Editor/Tools/ManageTexture.cs:97)"]
        ApplyPat["ManageTexture.ApplyPattern<br/>(MCPForUnity/Editor/Tools/ManageTexture.cs:76)"]
        TexInstance["UnityEngine.Texture2D"]
        AssetDB["UnityEditor.AssetDatabase.CreateAsset"]
    end

    NL --> PyTool
    PyTool -->|"JSON payload"| CSharpHandler
    CSharpHandler -->|"action='create'"| CreateTex
    CreateTex -->|"action='apply_pattern'"| ApplyPat
    ApplyPat --> TexInstance
    TexInstance -->|"EncodeToPNG"| AssetDB
```

- **Patterns & Noise**: Supports `apply_pattern` (checkerboard, stripes, dots, grid, brick), `apply_gradient` (linear, radial), and `apply_noise` (Perlin noise generation) [MCPForUnity/Editor/Tools/ManageTexture.cs:22-32]().
- **Safety Limits**: Dimension checks enforce `MaxTextureDimension` (1024) and `MaxTexturePixels` (1,048,576) to protect Editor performance and memory [MCPForUnity/Editor/Tools/ManageTexture.cs:19-21]().
- **Import Settings**: Configures `TextureImporter` settings for sprites, normal maps, GUI, and compression via `SetImportSettings` [Server/src/services/tools/manage_texture.py:149-160]().

Sources: `MCPForUnity/Editor/Tools/ManageTexture.cs:11-32]`, `MCPForUnity/Editor/Tools/ManageTexture.cs:19-21]`, `Server/src/services/tools/manage_texture.py:149-160]`

---

## Shader Management (`manage_shader`)

### Shader CRUD and Validation

`manage_shader` (`ManageShader`) manages the lifecycle of `.shader` source files within the project [MCPForUnity/Editor/Tools/ManageShader.cs:12-17]().

- **Actions**: Supports `create`, `read`, `update`, and `delete` [MCPForUnity/Editor/Tools/ManageShader.cs:114-128]().
- **Name Validation**: Validates shader names using regex (`^[a-zA-Z_][a-zA-Z0-9_]*$`) and checks against `Shader.Find` to prevent naming collisions [MCPForUnity/Editor/Tools/ManageShader.cs:56-62](), [MCPForUnity/Editor/Tools/ManageShader.cs:165-170]().
- **Base64 Encoding**: Supports binary-safe transmission of shader code via `encodedContents` and `contentsEncoded` parameters [MCPForUnity/Editor/Tools/ManageShader.cs:29-41]().

Sources: `MCPForUnity/Editor/Tools/ManageShader.cs:12-17]`, `MCPForUnity/Editor/Tools/ManageShader.cs:56-62]`, `MCPForUnity/Editor/Tools/ManageShader.cs:114-128]`, `MCPForUnity/Editor/Tools/ManageShader.cs:165-170]`

---

## Usage Examples

### Creating a Material with URP Lit Shader
```json
{
  "action": "create",
  "path": "Assets/Materials/Gold.mat",
  "assetType": "Material",
  "properties": {
    "shader": "Universal Render Pipeline/Lit",
    "_BaseColor": [1.0, 0.85, 0.1, 1.0],
    "_Metallic": 1.0,
    "_Smoothness": 0.9
  }
}
```
Sources: `Server/src/services/tools/manage_asset.py:30-53]`, `MCPForUnity/Editor/Tools/ManageAsset.cs:199-223]`

### Generating a Sprite Texture
```json
{
  "action": "create_sprite",
  "path": "Assets/Textures/PlayerIcon.png",
  "width": 128,
  "height": 128,
  "pattern": "checkerboard",
  "fillColor": [255, 255, 255, 255]
}
```
Sources: `Server/src/services/tools/manage_texture.py:116-145]`, `MCPForUnity/Editor/Tools/ManageTexture.cs:97-163]`

### Modifying Material Property on an Asset
```json
{
  "action": "modify",
  "path": "Assets/Materials/Gold.mat",
  "properties": {
    "_Metallic": 0.8
  }
}
```
Sources: `Server/src/services/tools/manage_asset.py:30-53]`, `MCPForUnity/Editor/Tools/ManageAsset.cs:92-93]`

---

# Page: Scene and Editor Control

# Scene and Editor Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/RendererHelpers.cs.meta](MCPForUnity/Editor/Helpers/RendererHelpers.cs.meta)
- [MCPForUnity/Editor/Helpers/VectorParsing.cs](MCPForUnity/Editor/Helpers/VectorParsing.cs)
- [MCPForUnity/Editor/Resources/Project/ProjectInfo.cs](MCPForUnity/Editor/Resources/Project/ProjectInfo.cs)
- [MCPForUnity/Editor/Tools/ManageScene.cs](MCPForUnity/Editor/Tools/ManageScene.cs)
- [MCPForUnity/Editor/Tools/ManageUI.cs](MCPForUnity/Editor/Tools/ManageUI.cs)
- [MCPForUnity/Editor/Tools/ReadConsole.cs](MCPForUnity/Editor/Tools/ReadConsole.cs)
- [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs](MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs)
- [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs](MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs)
- [Server/src/cli/commands/scene.py](Server/src/cli/commands/scene.py)
- [Server/src/services/tools/manage_scene.py](Server/src/services/tools/manage_scene.py)
- [Server/src/services/tools/read_console.py](Server/src/services/tools/read_console.py)
- [Server/tests/integration/test_read_console_truncate.py](Server/tests/integration/test_read_console_truncate.py)
- [Server/tests/test_manage_scene.py](Server/tests/test_manage_scene.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/GameObjectAPIStressTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/GameObjectAPIStressTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageMaterialReproTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageMaterialReproTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageMaterialStressTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageMaterialStressTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageMaterialTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageMaterialTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneMultiSceneTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneMultiSceneTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScenePackagePathTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScenePackagePathTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScenePackagePathTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScenePackagePathTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ReadConsoleTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ReadConsoleTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs.meta)
- [tools/generate_docs_reference.py](tools/generate_docs_reference.py)
- [website/docs/reference/tools/animation/_category_.json](website/docs/reference/tools/animation/_category_.json)
- [website/docs/reference/tools/core/_category_.json](website/docs/reference/tools/core/_category_.json)
- [website/docs/reference/tools/core/batch_execute.md](website/docs/reference/tools/core/batch_execute.md)
- [website/docs/reference/tools/core/manage_material.md](website/docs/reference/tools/core/manage_material.md)
- [website/docs/reference/tools/core/manage_scene.md](website/docs/reference/tools/core/manage_scene.md)
- [website/docs/reference/tools/docs/_category_.json](website/docs/reference/tools/docs/_category_.json)

</details>



This page documents the scene and editor control tools available in Unity MCP. These tools provide programmatic access to Unity's scene management, hierarchy queries, screenshot capture, editor playback controls, menu execution, asset refresh, and console log inspection.

**Scope:** This page covers `manage_scene` (scene CRUD operations, hierarchy queries, validation, package-rooted paths), `manage_editor` (play mode control, tags/layers, undo/redo), `execute_menu_item` (triggering editor menu commands), `refresh_unity` (asset database and compilation control), and `read_console` (Unity console access via internal reflection).

---

## Tool Overview

Unity MCP provides a suite of tools for interacting with the Unity Editor's global state, project metadata, and active scenes:

| Tool | Key Actions | Primary Use Cases |
|------|-------------|-------------------|
| `manage_scene` | `create`, `load`, `save`, `get_hierarchy`, `validate`, `close_scene`, `set_active_scene`, `move_to_scene` | Scene file management, hierarchy inspection, multi-scene editing, template instantiation |
| `manage_editor` | `play`, `pause`, `stop`, `add_tag`, `add_layer`, `undo`, `redo` | Editor state control, project settings, history management |
| `read_console` | `get`, `clear` | Debugging, error log inspection, script validation feedback, console buffer management |
| `refresh_unity` | `if_dirty`, `force`, `compile` | Triggering asset imports, compilation waits, and pipeline synchronization |
| `execute_menu_item` | `execute` | Accessing any editor functionality exposed via Unity's top menu bar |

**Sources:**
- [MCPForUnity/Editor/Tools/ManageScene.cs:18-67]()
- [Server/src/services/tools/manage_scene.py:14-83]()
- [Server/src/services/tools/read_console.py:23-53]()
- [MCPForUnity/Editor/Tools/ReadConsole.cs:17-41]()

---

## manage_scene Tool Architecture and Implementation

The `manage_scene` tool handles scene lifecycle, multi-scene configurations, hierarchy traversal, and validation. It relies on a preflight guard on the Python server side before passing commands to the Unity Editor layer.

### Command Dispatch Flow

```mermaid
graph TB
    subgraph "Python Server Layer"
        PythonTool["manage_scene()<br/>Server/src/services/tools/manage_scene.py"]
        Preflight["preflight()<br/>Wait for compilation/refresh"]
    end
    
    subgraph "Unity Editor Layer"
        UnityTool["ManageScene.HandleCommand()<br/>MCPForUnity/Editor/Tools/ManageScene.cs"]
        
        subgraph "Scene Handlers"
            Hierarchy["GetHierarchyPaged()<br/>Hierarchy summary"]
            CRUD["EditorSceneManager<br/>Create/Load/Save/Close"]
            Validation["ValidateScene()<br/>Missing scripts & auto_repair"]
        end
    end
    
    PythonTool --> Preflight
    Preflight -->|"JSON-RPC Request"| UnityTool
    UnityTool --> Hierarchy
    UnityTool --> CRUD
    UnityTool --> Validation
```

**Sources:**
- [Server/src/services/tools/manage_scene.py:84-88]()
- [MCPForUnity/Editor/Tools/ManageScene.cs:18-67]()

### Package Path Resolution and Project Roots
Scenes residing under `Packages/` (such as sample scenes in embedded or package-cache packages) are correctly recognized without being improperly re-rooted under `Assets/` (addressing issue #1197). The helper `SceneAssetExists` checks both `AssetDatabase` lookups and direct disk existence for unimported files.

**Sources:**
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScenePackagePathTests.cs:10-88]()

---

## read_console Tool Architecture and Implementation

The `read_console` tool reads and clears Unity Editor console logs using reflection to access internal `UnityEditor.LogEntries` and `UnityEditor.LogEntry` APIs.

### Reflection Initialization and Data Flow

```mermaid
graph TB
    subgraph "Python Server Layer"
        PythonConsole["read_console()<br/>Server/src/services/tools/read_console.py"]
    end

    subgraph "Unity C# Layer"
        StaticInit["ReadConsole Static Constructor<br/>Reflects LogEntries & LogEntry"]
        HandleCmd["ReadConsole.HandleCommand()<br/>Execute get/clear action"]
        ReflectionAPI["UnityEditor.LogEntries<br/>StartGettingEntries / GetEntryInternal"]
    end

    PythonConsole -->|"JSON-RPC (read_console)"| HandleCmd
    StaticInit --> ReflectionAPI
    HandleCmd --> ReflectionAPI
```

**Sources:**
- [Server/src/services/tools/read_console.py:23-140]()
- [MCPForUnity/Editor/Tools/ReadConsole.cs:17-141]()

### LogEntry Mode Mapping
Unity's internal `LogEntry.mode` bitmask encodes the log type and flags. The C# implementation maps console mode bits to standard `LogType` enumerations, handling edge cases such as `ScriptingException` winning over general error bits (issue #1348).

**Sources:**
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ReadConsoleTests.cs:118-147]()
- [MCPForUnity/Editor/Tools/ReadConsole.cs:40-46]()

---

## Supporting Tools: manage_editor, refresh_unity, and execute_menu_item

### manage_editor
Controls execution states (play, pause, stop), project tags (`InternalEditorUtility.AddTag`), layers (`TagManager` serialized properties), and editor history (`Undo.PerformUndo` and `Undo.PerformRedo`).

### refresh_unity
Manages the `AssetDatabase` lifecycle, providing options to refresh conditionally (`if_dirty`) or unconditionally (`force`), with options to block and wait for compilation completion.

### execute_menu_item
Provides direct invocation of any registered Unity menu command string (e.g., `"Window/General/Console"` or custom extension menu items) via `EditorApplication.ExecuteMenuItem`.

**Sources:**
- [Server/src/services/tools/manage_scene.py:14-22]()
- [Server/src/services/tools/read_console.py:23-34]()

---

## Natural Language to Code Entity Space Mapping

### Scene and Console Operations

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Load the main scene additively'"]
        NL2["'Read recent console warnings and errors'"]
        NL3["'Create a 3D basic scene'"]
    end

    subgraph "Code Entity Space"
        subgraph "Python Services"
            P1["manage_scene()<br/>Server/src/services/tools/manage_scene.py"]
            P2["read_console()<br/>Server/src/services/tools/read_console.py"]
        end

        subgraph "Unity C# Handlers"
            C1["ManageScene.HandleCommand()<br/>MCPForUnity/Editor/Tools/ManageScene.cs"]
            C2["ReadConsole.HandleCommand()<br/>MCPForUnity/Editor/Tools/ReadConsole.cs"]
        end
    end

    NL1 --> P1 --> C1
    NL2 --> P2 --> C2
    NL3 --> P1 --> C1
```

**Sources:**
- [Server/src/services/tools/manage_scene.py:28-83]()
- [Server/src/services/tools/read_console.py:35-53]()
- [MCPForUnity/Editor/Tools/ManageScene.cs:18-67]()
- [MCPForUnity/Editor/Tools/ReadConsole.cs:145-150]()

### Editor State and Menu Execution

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL4["'Toggle editor play mode'"]
        NL5["'Trigger asset refresh'"]
        NL6["'Execute menu item Window/General/Inspector'"]
    end

    subgraph "Code Entity Space"
        subgraph "Python Services"
            P3["manage_editor()<br/>Server/src/services/tools/manage_editor.py"]
            P4["refresh_unity()<br/>Server/src/services/tools/refresh_unity.py"]
            P5["execute_menu_item()<br/>Server/src/services/tools/execute_menu_item.py"]
        end

        subgraph "Unity C# Handlers"
            C3["ManageEditor.HandleCommand()<br/>MCPForUnity/Editor/Tools/ManageEditor.cs"]
            C4["RefreshUnity.HandleCommand()<br/>MCPForUnity/Editor/Tools/RefreshUnity.cs"]
            C5["ExecuteMenuItem.HandleCommand()<br/>MCPForUnity/Editor/Tools/ExecuteMenuItem.cs"]
        end
    end

    NL4 --> P3 --> C3
    NL5 --> P4 --> C4
    NL6 --> P5 --> C5
```

**Sources:**
- [Server/src/cli/commands/scene.py:84-130]()
- [MCPForUnity/Editor/Tools/ManageScene.cs:18-67]()

---

# Page: Graphics, VFX, and Rendering

# Graphics, VFX, and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs](MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs)
- [MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs.meta](MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs.meta)
- [MCPForUnity/Editor/Helpers/RendererHelpers.cs](MCPForUnity/Editor/Helpers/RendererHelpers.cs)
- [MCPForUnity/Editor/Helpers/UnityTypeResolver.cs](MCPForUnity/Editor/Helpers/UnityTypeResolver.cs)
- [MCPForUnity/Editor/Tools/Profiler/Operations/FrameTimingOps.cs](MCPForUnity/Editor/Tools/Profiler/Operations/FrameTimingOps.cs)
- [MCPForUnity/Editor/Tools/Vfx/LineCreate.cs](MCPForUnity/Editor/Tools/Vfx/LineCreate.cs)
- [MCPForUnity/Editor/Tools/Vfx/LineWrite.cs](MCPForUnity/Editor/Tools/Vfx/LineWrite.cs)
- [MCPForUnity/Editor/Tools/Vfx/ManageVFX.cs](MCPForUnity/Editor/Tools/Vfx/ManageVFX.cs)
- [MCPForUnity/Editor/Tools/Vfx/ParticleControl.cs](MCPForUnity/Editor/Tools/Vfx/ParticleControl.cs)
- [MCPForUnity/Editor/Tools/Vfx/TrailControl.cs](MCPForUnity/Editor/Tools/Vfx/TrailControl.cs)
- [MCPForUnity/Editor/Tools/Vfx/TrailWrite.cs](MCPForUnity/Editor/Tools/Vfx/TrailWrite.cs)
- [Server/src/cli/commands/vfx.py](Server/src/cli/commands/vfx.py)
- [Server/src/services/tools/manage_vfx.py](Server/src/services/tools/manage_vfx.py)
- [Server/tests/test_cli_commands_characterization.py](Server/tests/test_cli_commands_characterization.py)
- [Server/tests/test_manage_vfx_actions.py](Server/tests/test_manage_vfx_actions.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MCPToolParameterTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MCPToolParameterTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGraphicsTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGraphicsTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageMaterialPropertiesTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageMaterialPropertiesTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageProBuilderTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageProBuilderTests.cs)

</details>



## Purpose and Scope
This page details tools and workflows for managing Unity's visual systems through MCP for Unity: cameras (including Cinemachine), rendering pipelines (URP/HDRP), post-processing volumes, visual effects, animation, and UI Toolkit. These tools enable AI agents to construct complete visual experiences in Unity scenes.

For material and shader management, see [Asset and Material Management](#5.6). For scene-level operations and GameObject creation, see [Scene and Editor Control](#5.7). For testing visual output, see [Test Execution](#5.9).

Sources: [Server/src/services/tools/manage_vfx.py:1-75](), [MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs:1-17]()

---

## Camera Management

The `manage_camera` tool provides unified control over Unity's `Camera` component and Cinemachine virtual cameras. It is structured in two tiers based on package availability.

### Tier Structure

**Tier 1 Actions** (always available, no package dependencies):
- `create` - Create Unity Camera or Cinemachine virtual camera [Server/src/services/tools/manage_camera.py:14-22]()
- `target` - Point camera at GameObject or world position [Server/src/services/tools/manage_camera.py:14-22]()
- `lens` - Configure FOV, near/far clip, physical camera [Server/src/services/tools/manage_camera.py:14-22]()
- `priority` - Set Cinemachine virtual camera priority [Server/src/services/tools/manage_camera.py:14-22]()
- `list` - Enumerate all cameras and virtual cameras [Server/src/services/tools/manage_camera.py:14-22]()
- `screenshot` - Capture scene to PNG file or base64 inline image [Server/src/services/tools/manage_camera.py:14-22]()

**Tier 2 Actions** (require `com.unity.cinemachine` package):
- `brain` - Configure CinemachineBrain blend settings [Server/src/services/tools/manage_camera.py:28-43]()
- `body`, `aim`, `noise` - Configure virtual camera pipeline components [Server/src/services/tools/manage_camera.py:28-43]()
- `extension` - Add/remove Cinemachine extensions [Server/src/services/tools/manage_camera.py:28-43]()
- `blend` - Create custom blend definitions [Server/src/services/tools/manage_camera.py:28-43]()
- `force`, `release` - Manual virtual camera activation control [Server/src/services/tools/manage_camera.py:28-43]()

Sources: [Server/src/services/tools/manage_camera.py:14-43]()

### Natural Language Space to Code Entity Space: Camera Management

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Create["Create Virtual Camera"]
        NL_Screenshot["Capture Scene Screenshot"]
    end
    
    subgraph "CodeEntitySpace"
        CE_ManageCamera["Server/src/services/tools/manage_camera.py"]
        CE_ScreenshotUtil["MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs"]
        CE_ManageScene["MCPForUnity/Editor/Tools/ManageScene.cs"]
    end
    
    NL_Create --> CE_ManageCamera
    NL_Screenshot --> CE_ScreenshotUtil
    NL_Screenshot --> CE_ManageScene
```
**Diagram:** Mapping camera natural language requests to Python server handlers and C# runtime helpers.

Sources: [Server/src/services/tools/manage_camera.py:1-43](), [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs:45-167]()

---

## Graphics and Rendering Management

The `manage_graphics` tool provides unified access to volume management, light baking, and rendering statistics.

### Volume Management (URP/HDRP)
Volumes control post-processing effects. The active pipeline is detected via `RenderPipelineUtility.GetActivePipeline`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Volume["Create Post-Processing Volume"]
        NL_Timing["Get Frame Timing Stats"]
    end
    
    subgraph "CodeEntitySpace"
        CE_ManageGraphics["TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGraphicsTests.cs"]
        CE_RenderPipeline["MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs"]
        CE_FrameTiming["MCPForUnity/Editor/Tools/Profiler/Operations/FrameTimingOps.cs"]
    end
    
    NL_Volume --> CE_RenderPipeline
    NL_Volume --> CE_ManageGraphics
    NL_Timing --> CE_FrameTiming
```
**Diagram:** Bridging graphics and rendering actions to rendering utility and profiler code entities.

Sources: [MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs:42-64](), [MCPForUnity/Editor/Tools/Profiler/Operations/FrameTimingOps.cs:9-54](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGraphicsTests.cs:121-131]()

---

## Visual Effects Management

The `manage_vfx` tool controls Unity's visual effects systems: Particle System (Shuriken), VisualEffect (VFX Graph), Line Renderer, and Trail Renderer [Server/src/services/tools/manage_vfx.py:45-56]().

### Particle System Workflow
`ParticleControl.Create` instantiates a `ParticleSystem` component and assigns default render properties and materials using `RendererHelpers.EnsureMaterial` [MCPForUnity/Editor/Tools/Vfx/ParticleControl.cs:55-69]().

```mermaid
graph LR
    subgraph "RendererValidation"
        Check["RendererHelpers.EnsureMaterial"]
        Pipeline["RenderPipelineUtility.GetActivePipeline"]
        Apply["Renderer.sharedMaterial = replacement"]
    end
    
    Check --> Pipeline --> Apply
```
**Diagram:** Material validation and auto-assignment pipeline for VFX renderers.

Sources: [MCPForUnity/Editor/Helpers/RendererHelpers.cs:32-68](), [MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs:42-64](), [MCPForUnity/Editor/Tools/Vfx/ParticleControl.cs:65-70]()

---

## UI Toolkit Management

The `manage_ui` tool provides comprehensive control over Unity's UI Toolkit (UXML/USS) system, including stylesheet linking, UI document attachment, and visual tree modifications.

Sources: [Server/src/services/tools/manage_vfx.py:1-128]()

---

## Animation and Profiling

### Animation Management
The `manage_animation` tool handles the creation and configuration of `AnimationClip` and `AnimatorController` assets, allowing keyframe and property manipulation.

### Rendering Profiler
The `manage_profiler` tool captures CPU and GPU frame times using `FrameTimingOps.GetFrameTiming` [MCPForUnity/Editor/Tools/Profiler/Operations/FrameTimingOps.cs:9-24]().

Sources: [MCPForUnity/Editor/Tools/Profiler/Operations/FrameTimingOps.cs:9-54]()

---

# Page: Test Execution

# Test Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/ToolParams.cs](MCPForUnity/Editor/Helpers/ToolParams.cs)
- [MCPForUnity/Editor/Services/ITestRunnerService.cs](MCPForUnity/Editor/Services/ITestRunnerService.cs)
- [MCPForUnity/Editor/Services/TestJobManager.cs](MCPForUnity/Editor/Services/TestJobManager.cs)
- [MCPForUnity/Editor/Services/TestRunnerNoThrottle.cs](MCPForUnity/Editor/Services/TestRunnerNoThrottle.cs)
- [MCPForUnity/Editor/Services/TestRunnerService.cs](MCPForUnity/Editor/Services/TestRunnerService.cs)
- [MCPForUnity/Editor/Tools/GetTestJob.cs](MCPForUnity/Editor/Tools/GetTestJob.cs)
- [MCPForUnity/Editor/Tools/RunTests.cs](MCPForUnity/Editor/Tools/RunTests.cs)
- [Server/src/cli/commands/editor.py](Server/src/cli/commands/editor.py)
- [Server/src/services/tools/run_tests.py](Server/src/services/tools/run_tests.py)
- [Server/src/utils/focus_nudge.py](Server/src/utils/focus_nudge.py)
- [Server/tests/integration/test_run_tests_async.py](Server/tests/integration/test_run_tests_async.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TestJobManagerInitTimeoutTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TestJobManagerInitTimeoutTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/PlayMode.meta](TestProjects/UnityMCPTests/Assets/Tests/PlayMode.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/PlayMode/MCPForUnityTests.PlayMode.asmdef](TestProjects/UnityMCPTests/Assets/Tests/PlayMode/MCPForUnityTests.PlayMode.asmdef)
- [docs/development/README-DEV-zh.md](docs/development/README-DEV-zh.md)
- [website/docs/reference/tools/testing/run_tests.md](website/docs/reference/tools/testing/run_tests.md)

</details>



## Purpose and Scope

This page documents the `run_tests` and `get_test_job` tools, which provide asynchronous Unity Test Framework integration via MCP. The system enables AI assistants to start test runs, poll for progress, and retrieve results without blocking the MCP connection or timing out during long-running suites.

For information about test infrastructure setup and test project organization, see section 8.4. For AI-driven testing workflows, see section 8.5.

Sources: [Server/src/services/tools/run_tests.py:1-176](), [MCPForUnity/Editor/Services/TestJobManager.cs:1-50]()

---

## Async Job Pattern

Unity test execution uses an asynchronous job pattern to avoid blocking the MCP connection:

1.  **`run_tests`**: Initiates a test run and returns a `job_id` immediately, or allows clearing a stuck job via `clear_stuck` [Server/src/services/tools/run_tests.py:154-188]().
2.  **`get_test_job`**: Polls the job status by `job_id` to check progress, captured failures, and final results [MCPForUnity/Editor/Tools/GetTestJob.cs:14-34]().
3.  **`TestJobManager`**: A static Unity-side service that maintains job state across the Unity main thread and survives domain reloads using `SessionState` [MCPForUnity/Editor/Services/TestJobManager.cs:49-72]().

This design allows AI clients to initiate test runs and check back later, accommodating PlayMode transitions and domain reloads that would otherwise disconnect a synchronous RPC call.

**Key Benefits:**
*   **Non-blocking**: The MCP connection remains responsive during execution.
*   **Progress Tracking**: Real-time updates on completed test counts and incremental failures [MCPForUnity/Editor/Services/TestJobManager.cs:34-40]().
*   **Domain Reload Resilience**: `TestJobManager` uses `SessionState` to preserve job data when scripts compile mid-run [MCPForUnity/Editor/Services/TestJobManager.cs:59-61]().

Sources: [Server/src/services/tools/run_tests.py:1-145](), [MCPForUnity/Editor/Services/TestJobManager.cs:49-72](), [MCPForUnity/Editor/Tools/GetTestJob.cs:1-36]()

---

## Test Execution Flow

### System Interaction Diagram

The following diagram maps the flow from natural language requests to the underlying C# service entities and the Unity Test Runner API.

Title: Test Execution Sequence
```mermaid
sequenceDiagram
    participant AIClient as "AI Client"
    participant run_tests_py as "run_tests.py"
    participant preflight as "preflight.py"
    participant RunTests_cs as "RunTests.cs"
    participant TestJobManager as "TestJobManager"
    participant TestRunnerService as "TestRunnerService"
    participant TestRunnerApi as "UnityEditor.TestTools.TestRunner.Api"
    
    AIClient->>run_tests_py: "run_tests(mode, filters)"
    run_tests_py->>preflight: "preflight(requires_no_tests=True)"
    preflight-->>run_tests_py: "Ready"
    
    run_tests_py->>RunTests_cs: "HandleCommand(params)"
    RunTests_cs->>TestJobManager: "StartJob(mode, filters, initTimeout)"
    TestJobManager->>TestRunnerService: "RunTestsAsync(mode, filters)"
    
    Note over TestRunnerService: "SaveDirtyScenes()<br/>ApplyNoThrottlingPreemptive()"
    
    TestRunnerService->>TestRunnerApi: "Execute(ExecutionSettings)"
    TestRunnerService-->>TestJobManager: "job created"
    TestJobManager-->>RunTests_cs: "job_id"
    RunTests_cs-->>run_tests_py: "{job_id, status:'running'}"
    run_tests_py-->>AIClient: "job_id"
    
    Note over TestRunnerApi,TestRunnerService: "Tests execute<br/>ICallbacks fire per test"
    
    AIClient->>run_tests_py: "get_test_job(job_id)"
    run_tests_py->>RunTests_cs: "get_test_job command"
    RunTests_cs->>TestJobManager: "GetJob(job_id)"
    
    alt Tests Finished
        TestRunnerApi->>TestRunnerService: "RunFinished(result)"
        TestRunnerService->>TestJobManager: "FinalizeCurrentJob(result)"
        TestJobManager-->>RunTests_cs: "{status:'succeeded', result:{...}}"
        RunTests_cs-->>AIClient: "Full results"
    else Tests Running
        TestJobManager-->>RunTests_cs: "{status:'running', progress:{...}}"
        RunTests_cs-->>AIClient: "Progress data"
    end
```
Sources: [Server/src/services/tools/run_tests.py:177-208](), [MCPForUnity/Editor/Services/TestRunnerService.cs:146-210](), [MCPForUnity/Editor/Services/TestJobManager.cs:49-120](), [MCPForUnity/Editor/Tools/RunTests.cs:18-69]()

---

## Tool Reference

### run_tests

Starts a Unity test run asynchronously and returns a job ID immediately [Server/src/services/tools/run_tests.py:146-153]().

| Parameter | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `mode` | `"EditMode" \| "PlayMode"` | Unity test mode to run | `"EditMode"` |
| `test_names` | `list[str] \| str` | Full names of specific tests to run | `None` |
| `group_names` | `list[str] \| str` | Regex patterns for test names | `None` |
| `category_names` | `list[str] \| str` | NUnit category names to filter by | `None` |
| `assembly_names` | `list[str] \| str` | Assembly names to filter tests by | `None` |
| `include_failed_tests` | `bool` | Include details for failed/skipped tests only | `false` |
| `include_details` | `bool` | Include details for all tests | `false` |
| `init_timeout` | `int` | Initialization timeout in ms (useful for PlayMode) | `None` |
| `clear_stuck` | `bool` | Force-clears any currently running or stuck job | `false` |

**Error Cases:**
*   `tests_running`: Another test run is already in progress [MCPForUnity/Editor/Tools/RunTests.cs:63-66]().
*   `init_timeout must be positive`: Validation error for timeout parameter [Server/src/services/tools/run_tests.py:193-194]().

Sources: [Server/src/services/tools/run_tests.py:154-192](), [MCPForUnity/Editor/Tools/RunTests.cs:18-69]()

### get_test_job

Polls a previously started async test job by `job_id` [MCPForUnity/Editor/Tools/GetTestJob.cs:8-13]().

| Parameter | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `job_id` | `str` | The unique ID returned by `run_tests` | Required |
| `include_failed_tests` | `bool` | Include details for failed/skipped tests only | `false` |
| `include_details` | `bool` | Include details for all tests | `false` |

**Progress Tracking**:
The tool returns a `progress` object containing:
*   `completed`: Number of tests finished [MCPForUnity/Editor/Services/TestJobManager.cs:35]().
*   `total`: Total tests in the run [MCPForUnity/Editor/Services/TestJobManager.cs:34]().
*   `current_test_full_name`: Name of the test currently executing [MCPForUnity/Editor/Services/TestJobManager.cs:36]().
*   `failures_so_far`: List of up to 25 failures captured before completion [MCPForUnity/Editor/Services/TestJobManager.cs:40, 52]().

Sources: [MCPForUnity/Editor/Tools/GetTestJob.cs:14-35](), [MCPForUnity/Editor/Services/TestJobManager.cs:26-44]()

---

## Stability and Performance

### PlayMode Options Guard
PlayMode tests often require specific `EditorSettings`. The `PlayModeOptionsGuard` ensures that `enterPlayModeOptions` are restored even if Unity crashes or is force-quit [MCPForUnity/Editor/Services/TestRunnerService.cs:26-35](). It uses two layers of persistence:
*   **SessionState**: Survives domain reloads [MCPForUnity/Editor/Services/TestRunnerService.cs:51-53]().
*   **Marker File**: `Library/MCPPlayModeOptionsBackup.txt` survives editor crashes [MCPForUnity/Editor/Services/TestRunnerService.cs:34]().

### Throttling Prevention
Unity Editor heavily throttles background processes, which can stall tests.
1.  **Internal Nudging**: The system utilizes `TestRunnerNoThrottle` to prevent editor sleep during test execution [MCPForUnity/Editor/Services/TestRunnerService.cs:146-210]().
2.  **External Nudging**: If a job is suspected stuck (60s without progress), the Python server or system can trigger a `nudge_unity_focus` to wake the process [Server/src/utils/focus_nudge.py:1-20](), [MCPForUnity/Editor/Services/TestJobManager.cs:53]().

Sources: [MCPForUnity/Editor/Services/TestRunnerService.cs:26-93](), [Server/src/utils/focus_nudge.py:1-50]()

---

## Implementation Details

### TestJobManager Architecture
`TestJobManager` is the central authority for job tracking. It uses `Newtonsoft.Json` to serialize job state into `SessionState`, ensuring continuity across the domain reloads common in PlayMode testing [MCPForUnity/Editor/Services/TestJobManager.cs:49-72, 163-200]().

Title: Test Job Manager Architecture
```mermaid
classDiagram
    class TestJobManager {
        <<static>>
        -Dictionary~string, TestJob~ Jobs
        -string _currentJobId
        +ClearStuckJob() bool
        -PersistToSessionState()
        -TryRestoreFromSessionState()
    }
    class TestJob {
        +string JobId
        +TestJobStatus Status
        +long StartedUnixMs
        +long? FinishedUnixMs
        +int? TotalTests
        +int CompletedTests
        +List~TestJobFailure~ FailuresSoFar
        +TestRunResult Result
        +long InitTimeoutMs
    }
    class TestJobStatus {
        <<enumeration>>
        Running
        Succeeded
        Failed
    }
    TestJobManager "1" *-- "many" TestJob
    TestJob o-- TestJobStatus
```
Sources: [MCPForUnity/Editor/Services/TestJobManager.cs:13-44](), [MCPForUnity/Editor/Services/TestJobManager.cs:49-120]()

### Initialization Timeouts
Every job tracks an `InitTimeoutMs`. If a job is started but the Unity Test Runner does not report a `RunStarted` event within this window, the job is auto-failed to prevent "ghost" jobs [MCPForUnity/Editor/Services/TestJobManager.cs:43-55]().
*   **Default**: 15 seconds [MCPForUnity/Editor/Services/TestJobManager.cs:54]().
*   **Customization**: AI clients can increase this via the `init_timeout` parameter (e.g., recommended 120s for PlayMode) [Server/src/services/tools/run_tests.py:170-172]().

Sources: [MCPForUnity/Editor/Services/TestJobManager.cs:54-55](), [Server/src/services/tools/run_tests.py:170-172]()

---

# Page: Prefab and Package Management

# Prefab and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/GameObjects/ManageGameObject.cs](MCPForUnity/Editor/Tools/GameObjects/ManageGameObject.cs)
- [MCPForUnity/Editor/Tools/ManageEditor.cs](MCPForUnity/Editor/Tools/ManageEditor.cs)
- [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs](MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs)
- [Server/src/cli/commands/prefab.py](Server/src/cli/commands/prefab.py)
- [Server/src/services/resources/prefab.py](Server/src/services/resources/prefab.py)
- [Server/src/services/tools/manage_editor.py](Server/src/services/tools/manage_editor.py)
- [Server/src/services/tools/manage_prefabs.py](Server/src/services/tools/manage_prefabs.py)
- [Server/tests/test_manage_editor.py](Server/tests/test_manage_editor.py)
- [Server/tests/test_manage_packages.py](Server/tests/test_manage_packages.py)
- [Server/tests/test_manage_prefabs.py](Server/tests/test_manage_prefabs.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManagePrefabsCrudTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManagePrefabsCrudTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManagePrefabsStageTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManagePrefabsStageTests.cs)

</details>



This page documents the prefab, package management, and ProBuilder tools in MCP for Unity. It covers programmatic prefab creation, headless prefab editing, interactive prefab stage management, Unity Package Manager integration, and ProBuilder mesh generation.

**Scope:**
- Prefab operations via `manage_prefabs` tool [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:15-20]().
- Package management via `manage_packages` tool [Server/src/services/tools/manage_packages.py:10]().
- ProBuilder mesh creation via `manage_probuilder` tool [MCPForUnity/Editor/Tools/ProBuilder/ManageProBuilder.cs:15-30]().
- Integration with `manage_gameobject` for prefab creation workflows [MCPForUnity/Editor/Tools/GameObjects/ManageGameObject.cs:16-17]().

---

## Prefab Operations Architecture

The `manage_prefabs` tool [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:15-20]() provides both headless prefab manipulation and interactive prefab stage control. It allows AI assistants to modify assets without manual scene placement.

### Prefab Tool Actions

| Action | Description | Implementation |
| :--- | :--- | :--- |
| `create_from_gameobject` | Converts a scene object into a prefab asset. | `CreatePrefabFromGameObject` [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:85-165]() |
| `get_info` | Retrieves prefab metadata (GUID, type, root components). | `GetInfo` [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:51-52]() |
| `get_hierarchy` | Returns the nested object tree of a prefab asset. | `GetHierarchy` [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:53-54]() |
| `modify_contents` | Headless modification of prefab internals (adds children, sets properties). | `ModifyContents` [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:55-56]() |
| `open_prefab_stage` | Opens the prefab in the Unity Editor's Prefab Stage. | `OpenPrefabStage` [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:57-61]() |
| `save_prefab_stage` | Saves changes made in the active prefab stage. | `SavePrefabStage` [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:62-63]() |
| `close_prefab_stage` | Closes the stage and returns to the main scene. | `ClosePrefabStage` [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:64-68]() |

### Data Flow: Natural Language to Code Entity

This diagram maps the system components involved in prefab management from the user's intent to the C# execution, bridging the natural language space to code entities.

**Intent to Entity Mapping**
```mermaid
graph TD
    User["User: 'Create a prefab from the Player object'"]
    McpServer["Python FastMCP Server<br/>(manage_prefabs)"]
    UnityBridge["Unity TransportCommandDispatcher"]
    ManagePrefabs["ManagePrefabs.HandleCommand<br/>(C#)"]
    
    subgraph "Unity Prefab API Space"
        PU["PrefabUtility.SaveAsPrefabAsset"]
        AS["AssetDatabase.Refresh"]
        PSU["PrefabStageUtility"]
    end

    User -->|Tool Call| McpServer
    McpServer -->|JSON-RPC| UnityBridge
    UnityBridge -->|Dispatch| ManagePrefabs
    ManagePrefabs -->|action: create_from_gameobject| PU
    ManagePrefabs -->|action: open_prefab_stage| PSU
    PU --> AS
```
Sources: [Server/src/services/tools/manage_prefabs.py:48-81](), [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:32-78]()

---

## Prefab Creation and Modification

### create_from_gameobject Action
This action transforms a scene instance into a persistent asset. It handles common edge cases like unlinking existing instances and persisting runtime materials [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:127-146]().

**Parameters:**
- `target`: The name or path of the scene GameObject [Server/src/services/tools/manage_prefabs.py:63]().
- `prefab_path`: Destination path (e.g., `Assets/Prefabs/Player.prefab`) [Server/src/services/tools/manage_prefabs.py:62]().
- `allow_overwrite`: Whether to replace an existing asset [Server/src/services/tools/manage_prefabs.py:64]().
- `unlink_if_instance`: If the target is already a prefab instance, it is unpacked before creation [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:127-143]().

### Headless Editing: modify_contents
`modify_contents` allows structural changes without visual overhead. It utilizes `PrefabUtility.LoadPrefabContents` to load the prefab into a hidden scene, apply changes, and save [Server/src/services/tools/manage_prefabs.py:28-40]().

**Capabilities:**
- **Add Children**: Via `create_child` parameter, supporting primitives or nested prefabs [Server/src/services/tools/manage_prefabs.py:78]().
- **Delete Children**: Via `delete_child` parameter [Server/src/services/tools/manage_prefabs.py:79]().
- **Set Properties**: Via `component_properties` dictionary, supporting complex types and object references [Server/src/services/tools/manage_prefabs.py:80]().

Sources: [Server/src/services/tools/manage_prefabs.py:67-81](), [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:47-72]()

---

## Interactive Prefab Stage Workflow

For complex visual edits, the system supports the Unity Prefab Stage. This is an interactive mode where the AI opens the prefab, performs scene-based operations, and then saves.

**Interactive Lifecycle**
```mermaid
sequenceDiagram
    participant AI as AI Client
    participant MP as ManagePrefabs (C#)
    participant MG as ManageGameObject (C#)
    participant PSU as PrefabStageUtility
    
    AI->>MP: action="open_prefab_stage", prefabPath="..."
    MP->>PSU: OpenPrefabMode(...)
    MP-->>AI: Success (Stage Opened)
    
    Note over AI, MG: AI can now use standard tools like manage_gameobject
    AI->>MG: action="create", name="NewVisual"
    MG-->>AI: Success (Object created in stage)
    
    AI->>MP: action="save_prefab_stage"
    MP->>PSU: GetCurrentPrefabStage().Save()
    
    AI->>MP: action="close_prefab_stage"
    MP->>PSU: GoToMainStage()
```
Sources: [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:57-68](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManagePrefabsStageTests.cs:62-95]()

---

## Package Management

The `manage_packages` tool [Server/src/services/tools/manage_packages.py:10]() interfaces with Unity package services to manage project dependencies.

### Core Actions
- **Query**: `list_packages`, `search_packages`, `get_package_info` [Server/tests/test_manage_packages.py:78]().
- **Installation**: `add_package` (supports name, version, git URLs, or local `file:` paths) [Server/tests/test_manage_packages.py:83]().
- **Registries**: `add_registry`, `remove_registry`, `list_registries` for scoped registries like OpenUPM [Server/tests/test_manage_packages.py:88-89]().
- **Utility**: `embed_package` (copies a package to `Packages/` for local editing) [Server/tests/test_manage_packages.py:83]().

### Async Operations
Package operations in Unity are asynchronous. The tool interacts with package management background jobs which can be polled using the `status` action [Server/tests/test_manage_packages.py:78]().

**Package Management Data Flow**
```mermaid
graph LR
    subgraph "MCP Layer"
        PTool["manage_packages (Python)"]
    end
    
    subgraph "Unity Editor Layer"
        CTool["ManagePackages (C#)"]
        PJM["PackageJobManager"]
        UPM["Unity PackageManager Client"]
    end

    PTool -->|JSON-RPC| CTool
    CTool -->|Request| UPM
    UPM -->|Async Request| PJM
    PJM -->|Poll| UPM
    PJM -->>|Status| PTool
```
Sources: [Server/tests/test_manage_packages.py:1-90](), [Server/src/services/tools/manage_packages.py:1-15]()

---

## ProBuilder Integration

The `manage_probuilder` tool enables the creation and manipulation of ProBuilder meshes directly through MCP.

### Core Capabilities
- **Mesh Creation**: Supports creating primitives like Cubes, Steps, Cylinders, and Planes [Server/src/services/tools/manage_probuilder.py:38-42]() (referenced conceptually).
- **Structural Modification**: Actions like `extrude_faces`, `delete_faces`, and `set_face_material` allow for programmatic geometry editing [Server/src/services/tools/manage_probuilder.py:43-46]().
- **Component Management**: Automatically ensures the `ProBuilderMesh` component is present and initialized on target objects [MCPForUnity/Editor/Tools/ProBuilder/ManageProBuilder.cs:15-30]().

Sources: [Server/src/services/tools/manage_probuilder.py:30-50](), [MCPForUnity/Editor/Tools/ProBuilder/ManageProBuilder.cs:15-30]()

---

## CLI Reference

The `unity-mcp` CLI provides a mirror of these tools for terminal-based automation.

### Prefab Commands
```bash
# Get info about a prefab
unity-mcp prefab info "Assets/Prefabs/Player.prefab"

# View hierarchy
unity-mcp prefab hierarchy "Assets/Prefabs/Player.prefab" --compact

# Create a prefab from a scene object
unity-mcp prefab create "MyObject" "Assets/Prefabs/MyObject.prefab" --overwrite

# Manage stage
unity-mcp prefab open "Assets/Prefabs/Player.prefab"
unity-mcp prefab save
unity-mcp prefab close --save
```
Sources: [Server/src/cli/commands/prefab.py:19-214]()

### Package Commands
```bash
# List all installed packages
unity-mcp packages list

# Search for a package
unity-mcp packages search "input"

# Install a package
unity-mcp packages add "com.unity.inputsystem"

# Add a scoped registry
unity-mcp packages add-registry "OpenUPM" "https://package.openupm.com" --scopes "com.openupm"
```
Sources: [Server/tests/test_manage_packages.py:161-186]()

---

## Troubleshooting

- **Prefab Already Linked**: If `create_from_gameobject` fails because the object is already a prefab instance, use the `unlink_if_instance=True` parameter [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:127-135]().
- **Package Resolve Failures**: Use `unity-mcp packages resolve` to force Unity to re-evaluate the `manifest.json` if dependencies are stuck [Server/tests/test_manage_packages.py:83]().
- **Inactive Objects**: By default, `create_from_gameobject` ignores inactive scene objects. Use `search_inactive=True` (Python) or `includeInactive` (C#) to include them [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:101-105](), [Server/src/services/tools/manage_prefabs.py:65]().
- **Polling Status**: If a package operation seems stuck, use `manage_packages` with `action="status"` and the `job_id` returned from the initial call [Server/tests/test_manage_packages.py:78]().

Sources: [MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs:108-112](), [Server/src/services/tools/manage_prefabs.py:65](), [Server/tests/test_manage_packages.py:99-108]()

---

# Page: Batch Execution

# Batch Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/BatchExecute.cs](MCPForUnity/Editor/Tools/BatchExecute.cs)
- [MCPForUnity/Editor/Tools/BatchExecute.cs.meta](MCPForUnity/Editor/Tools/BatchExecute.cs.meta)
- [MCPForUnity/Editor/Tools/GameObjects/GameObjectCreate.cs](MCPForUnity/Editor/Tools/GameObjects/GameObjectCreate.cs)
- [Server/src/services/resources/editor_state.py](Server/src/services/resources/editor_state.py)
- [Server/src/services/tools/batch_execute.py](Server/src/services/tools/batch_execute.py)
- [Server/tests/integration/test_inline_unity_instance.py](Server/tests/integration/test_inline_unity_instance.py)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/UnityEventTestComponent.cs](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/UnityEventTestComponent.cs)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/UnityEventTestComponent.cs.meta](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/UnityEventTestComponent.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentOpsUnityEventTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentOpsUnityEventTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentOpsUnityEventTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentOpsUnityEventTests.cs.meta)

</details>



The `batch_execute` tool enables executing multiple MCP commands in a single server call, providing 10-100x performance improvement over sequential execution. This tool is essential for complex automation tasks, such as scene generation or bulk asset modification, where individual round-trip latency would be prohibitive.

---

## Purpose and Scope

`batch_execute` orchestrates multiple Unity MCP tool calls in a single request. It is designed for:

- **Performance Optimization**: Reducing WebSocket/HTTP round-trip overhead.
- **Bulk operations**: Creating/modifying multiple GameObjects, components, or assets in one go.
- **Multi-phase scene generation**: Chaining environment setup, object creation, and material application.

The tool operates on the Unity main thread to ensure API safety and preserves determinism by executing commands sequentially by default.

Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:12-15](), [Server/src/services/tools/batch_execute.py:65-70]()

---

## Implementation Architecture

The `batch_execute` tool exists as a bridge between the Python FastMCP server and a specialized C# handler in the Unity Editor.

### Natural Language to Code Entity Mapping

The following diagram shows how a natural language request for batching maps to specific code entities across the Python and C# layers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL[""Create 5 cubes in a batch""]
    end

    subgraph "PythonServer_CodeEntitySpace"
        PyTool["batch_execute tool<br/>(Server/src/services/tools/batch_execute.py)"]
        Registry["@mcp_for_unity_tool"]
        InstanceHelper["get_unity_instance_from_context"]
    end

    subgraph "UnityEditor_CodeEntitySpace"
        CSHandler["BatchExecute.cs<br/>(MCPForUnity.Editor.Tools)"]
        CmdRegistry["CommandRegistry.InvokeCommandAsync"]
        SrvLoc["MCPServiceLocator.ToolDiscovery"]
    end

    NL --> PyTool
    PyTool --> Registry
    PyTool --> InstanceHelper
    Registry --> CSHandler
    CSHandler --> SrvLoc
    CSHandler -->|"Loop & Invoke"| CmdRegistry
```

Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:10-17](), [Server/src/services/tools/batch_execute.py:62-77](), [Server/src/services/tools/batch_execute.py:88-88]()

### Data Flow and Execution Logic

The Unity-side implementation in `BatchExecute.cs` handles the unpacking and execution of the command array. It includes logic to normalize parameter keys (snake_case to camelCase) for compatibility while preserving nested values required for serialized property paths.

```mermaid
sequenceDiagram
    participant S as Python Server
    participant B as BatchExecute.cs
    participant R as CommandRegistry
    participant U as Unity Main Thread

    S->>B: HandleCommand(JObject params)
    Note over B: Validate 'commands' array size
    loop Each Command in Batch
        Note over B: NormalizeParameterKeys (Top-level only)
        B->>R: InvokeCommandAsync(toolName, commandParams)
        R->>U: Execute Tool Logic
        U-->>R: Return Result
        R-->>B: Return Result Object
        Note over B: Check failFast status
        alt Command Failed AND failFast == true
            Note over B: Break loop early
        end
    end
    B-->>S: Return Success/ErrorResponse with results list
```

Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:34-166](), [MCPForUnity/Editor/Tools/BatchExecute.cs:126-148](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs:39-75]()

---

## Key Characteristics

### Performance Model
`batch_execute` is significantly faster than sequential calls because it amortizes the cost of the JSON-RPC round-trip and Unity main-thread dispatching.
- **10-100x faster**: General performance improvement for bulk operations.
- **Single Dispatch**: All commands are sent to Unity in one payload.

### Advisory Parallelism
The `parallel` parameter is an **advisory hint only**.
- In `BatchExecute.cs`, if `parallel` is requested, a warning is logged: "commands will run sequentially on the main thread for safety".
- True parallel execution is restricted because most Unity APIs (Transform, GameObject creation) are not thread-safe and must run on the main thread.

### Non-Transactional Behavior
`batch_execute` is **not transactional**. If a command fails halfway through a batch, previously successful commands are **not** rolled back. However, the `fail_fast` option allows stopping the sequence immediately upon the first error.

Sources: [Server/src/services/tools/batch_execute.py:67-68](), [MCPForUnity/Editor/Tools/BatchExecute.cs:58-61](), [MCPForUnity/Editor/Tools/BatchExecute.cs:145-148]()

---

## Parameters and Limits

### Tool Signature
The tool accepts a list of command objects, where each object mirrors a standard MCP tool call.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `commands` | `list[dict]` | Yes | List of `{"tool": "name", "params": {...}}` objects. |
| `parallel` | `bool` | No | Advisory hint to run commands in parallel (Default: `false`). |
| `fail_fast` | `bool` | No | If `true`, stops execution at the first command failure (Default: `false`). |
| `max_parallelism`| `int` | No | Hint for maximum parallel workers. |

Sources: [Server/src/services/tools/batch_execute.py:77-86]()

### Batch Size Constraints
To prevent Editor freezes, batch sizes are capped. The Python server attempts to read this limit from the Unity Editor state via the `mcpforunity://editor/state` resource.

- **Default Limit**: 25 commands (`DefaultMaxCommandsPerBatch`).
- **Hard Ceiling**: 100 commands (`AbsoluteMaxCommandsPerBatch`).
- **Configuration**: Users can override the default via Unity Editor Preferences (`BatchExecuteMaxCommands`).

Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:19-32](), [Server/src/services/tools/batch_execute.py:18-21](), [Server/src/services/tools/batch_execute.py:27-53](), [Server/src/services/resources/editor_state.py:94-96]()

---

## Parameter Normalization and Preservation

A critical aspect of `batch_execute` is how it handles JSON keys. The tool normalizes top-level parameter keys (e.g., `search_method` to `searchMethod`) to match C# naming conventions. However, it preserves underscores in **nested value keys**.

This is essential for operations like `set_property` on Unity Components where the value payload contains internal Unity serialized paths (e.g., `m_PersistentCalls`, `m_MethodName`).

Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:88-89](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs:39-90]()

---

## Usage Patterns

### Bulk GameObject Creation
Instead of individual calls to `manage_gameobject`, use one `batch_execute` call to reduce overhead.

```python
# Example of batching multiple primitive creations
batch_execute(
    commands=[
        {"tool": "manage_gameobject", "params": {"action": "create", "name": "Cube1", "primitive_type": "Cube"}},
        {"tool": "manage_gameobject", "params": {"action": "create", "name": "Cube2", "primitive_type": "Cube"}},
        {"tool": "manage_gameobject", "params": {"action": "create", "name": "Cube3", "primitive_type": "Cube"}}
    ]
)
```

Sources: [Server/src/services/tools/batch_execute.py:70-70]()

### Mixed Tool Operations
Batches can mix different tool categories, such as creating a GameObject and immediately applying a material or setting component properties.

```python
# Chaining creation and property modification
batch_execute(
    commands=[
        {"tool": "manage_gameobject", "params": {"action": "create", "name": "Sphere", "primitive_type": "Sphere"}},
        {"tool": "manage_components", "params": {
            "action": "set_property", 
            "target": "Sphere", 
            "component_type": "MeshRenderer", 
            "property": "enabled", 
            "value": False
        }}
    ],
    fail_fast=True
)
```

Sources: [Server/src/services/tools/batch_execute.py:70-70](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs:127-158]()

---

## Error Handling

The tool returns a detailed result for every command in the batch, even if some fail (unless `fail_fast` is active).

1. **Validation Errors**: If the `commands` payload is missing or exceeds the `maxCommands` limit, an `ErrorResponse` is returned immediately.
2. **Individual Failures**: Each entry in the returned `results` array contains a `callSucceeded` boolean and the tool's specific `result` or `error`.
3. **Disabled Tools**: If a tool in the batch is disabled in the Unity Editor settings, it will be treated as a failure for that specific command entry.
4. **Instance Routing**: Per-command `unity_instance` routing is **not supported** inside `batch_execute`. The entire batch is routed to the instance specified in the outer `batch_execute` call.

Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:36-52](), [MCPForUnity/Editor/Tools/BatchExecute.cs:109-122](), [MCPForUnity/Editor/Tools/BatchExecute.cs:138-143](), [Server/src/services/tools/batch_execute.py:119-125]()

---

# Page: Custom Tools and Instance Control

# Custom Tools and Instance Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/Graphics/SkyboxOps.cs](MCPForUnity/Editor/Tools/Graphics/SkyboxOps.cs)
- [MCPForUnity/Editor/Tools/ManageScript.cs](MCPForUnity/Editor/Tools/ManageScript.cs)
- [Server/src/services/api_key_service.py](Server/src/services/api_key_service.py)
- [Server/src/services/custom_tool_service.py](Server/src/services/custom_tool_service.py)
- [Server/src/services/resources/custom_tools.py](Server/src/services/resources/custom_tools.py)
- [Server/src/services/tools/debug_request_context.py](Server/src/services/tools/debug_request_context.py)
- [Server/src/services/tools/execute_custom_tool.py](Server/src/services/tools/execute_custom_tool.py)
- [Server/src/services/tools/find_in_file.py](Server/src/services/tools/find_in_file.py)
- [Server/src/services/tools/manage_script.py](Server/src/services/tools/manage_script.py)
- [Server/src/services/tools/script_apply_edits.py](Server/src/services/tools/script_apply_edits.py)
- [Server/src/transport/plugin_registry.py](Server/src/transport/plugin_registry.py)
- [Server/tests/integration/test_api_key_service.py](Server/tests/integration/test_api_key_service.py)
- [Server/tests/integration/test_debug_request_context_diagnostics.py](Server/tests/integration/test_debug_request_context_diagnostics.py)
- [Server/tests/integration/test_plugin_registry_user_isolation.py](Server/tests/integration/test_plugin_registry_user_isolation.py)
- [Server/tests/test_custom_tool_service_user_scope.py](Server/tests/test_custom_tool_service_user_scope.py)
- [Server/tests/test_tool_annotations.py](Server/tests/test_tool_annotations.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs)

</details>



## Purpose and Scope

This page documents the advanced mechanics for dynamic extensibility and multi-instance management within the MCP for Unity ecosystem:

1. **Custom Tools (`execute_custom_tool`)**: Enables Unity projects to dynamically register and execute project-scoped or plugin-driven custom tools at runtime via `CustomToolService` [Server/src/services/custom_tool_service.py:62-142]().
2. **Instance Control (`set_active_instance`)**: Manages multi-instance Unity Editor workflows, session-scoped routing via `UnityInstanceMiddleware` [Server/src/services/tools/debug_request_context.py:81-82](), and project identifier resolution [Server/src/services/tools/execute_custom_tool.py:34-39]().
3. **Context Diagnostics (`debug_request_context`)**: Exposes FastMCP request context, session metadata, server runtime environment, and credential-redacted arguments (`_redact_argv`) [Server/src/services/tools/debug_request_context.py:17-111]().

Sources: [Server/src/services/custom_tool_service.py:62-142](), [Server/src/services/tools/execute_custom_tool.py:26-59](), [Server/src/services/tools/debug_request_context.py:17-111]()

---

## Custom Tool Architecture and `CustomToolService`

The `CustomToolService` singleton manages project-scoped custom tools registered either via local HTTP endpoints or through the WebSocket `PluginHub` [Server/src/services/custom_tool_service.py:62-73]().

### Component Interaction Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        CustomToolService["CustomToolService"]
        PluginHub["PluginHub"]
        RegisterRoute["/register-tools (HTTP)"]
        ExecuteCustomTool["execute_custom_tool()"]
    end

    subgraph "Transport & Execution"
        SendWithUnity["send_with_unity_instance()"]
        AsyncSendRetry["async_send_command_with_retry()"]
    end

    RegisterRoute -->|"_register_project_tools()"| CustomToolService
    ExecuteCustomTool -->|"get_tool_definition()"| CustomToolService
    CustomToolService -->|"PluginHub.get_tool_definition()"| PluginHub
    ExecuteCustomTool -->|"execute_tool()"| SendWithUnity
    SendWithUnity --> AsyncSendRetry
```

Sources: [Server/src/services/custom_tool_service.py:62-134](), [Server/src/services/tools/execute_custom_tool.py:51-59]()

### Security and Remote-Hosted Constraints

To protect multi-tenant deployments, `CustomToolService` inspects `config.http_remote_hosted` when registering HTTP routes [Server/src/services/custom_tool_service.py:86-88](). In remote-hosted mode, the `/register-tools` REST route is omitted because it lacks API key validation checks, preventing unauthenticated clients from altering tool definitions globally [Server/src/services/custom_tool_service.py:80-87](), [Server/tests/test_custom_tool_service_user_scope.py:29-41]().

Sources: [Server/src/services/custom_tool_service.py:80-88](), [Server/tests/test_custom_tool_service_user_scope.py:29-41]()

---

## Executing Custom Tools (`execute_custom_tool`)

The `execute_custom_tool` tool handles dynamic tool execution by validating the active Unity instance, resolving the target project identifier, and dispatching parameters [Server/src/services/tools/execute_custom_tool.py:26-59]().

### Execution Data Flow

```mermaid
sequenceDiagram
    participant AI as "AI Client"
    participant Tool as "execute_custom_tool()"
    participant MW as "UnityInstanceMiddleware"
    participant CS as "CustomToolService"
    participant Bridge as "Unity Bridge"

    AI->>Tool: execute_custom_tool(ctx, tool_name, parameters)
    Tool->>MW: get_unity_instance_from_context(ctx)
    MW-->>Tool: unity_instance (e.g. "Project@hash")
    Tool->>Tool: resolve_project_id_for_unity_instance(unity_instance)
    Tool->>CS: execute_tool(project_id, tool_name, unity_instance, parameters, user_id)
    CS->>CS: get_tool_definition(project_id, tool_name)
    CS->>Bridge: send_with_unity_instance(async_send_command_with_retry, ...)
    Bridge-->>CS: MCPResponse
    CS-->>Tool: Normalized MCPResponse
    Tool-->>AI: Result
```

Sources: [Server/src/services/tools/execute_custom_tool.py:26-59](), [Server/src/services/custom_tool_service.py:135-179]()

Sources: [Server/src/services/tools/execute_custom_tool.py:26-59](), [Server/src/services/custom_tool_service.py:135-179]()

---

## Instance Control and Session State

Multi-instance management relies on FastMCP session-scoped state stores managed by `UnityInstanceMiddleware` [Server/src/services/tools/debug_request_context.py:77-82](). 

### Active Instance Resolution
- **`set_active_instance`**: Binds the caller's FastMCP session (`ctx.session_id`) to a specific Unity instance string (`Name@hash`) [Server/src/services/tools/debug_request_context.py:77-82]().
- **Instance Isolation**: Storing active instance selections within FastMCP's session-scoped state store prevents cross-client leakage in concurrent multi-tenant or multi-client environments [Server/src/services/tools/debug_request_context.py:77-82]().

Sources: [Server/src/services/tools/debug_request_context.py:77-82]()

---

## Request Context Diagnostics (`debug_request_context`)

The `debug_request_context` tool is a read-only diagnostic handler that inspects FastMCP request attributes, session properties, active instance mappings, and server process metadata [Server/src/services/tools/debug_request_context.py:40-111]().

### Argument Redaction (`_redact_argv`)

To ensure that sensitive command-line parameters (such as service tokens and API key validation URLs) are never exposed via diagnostics, `_redact_argv` processes `sys.argv` by masking values associated with secret-bearing flags [Server/src/services/tools/debug_request_context.py:17-37]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        SysArgv["sys.argv"]
        RedactFn["_redact_argv()"]
        DebugTool["debug_request_context()"]
    end

    SysArgv -->|"Raw Arguments"| RedactFn
    RedactFn -->|"Masked Flags: ***"| DebugTool
```

Sources: [Server/src/services/tools/debug_request_context.py:17-37](), [Server/src/services/tools/debug_request_context.py:90-94]()

Sources: [Server/src/services/tools/debug_request_context.py:17-37](), [Server/src/services/tools/debug_request_context.py:90-94]()

---

## Tool Safety Annotations

Tools related to custom execution, instance selection, and diagnostics carry explicit safety hints to control client-side execution approval prompts [Server/tests/test_tool_annotations.py:33-63]().

| Tool Name | `readOnlyHint` | `destructiveHint` | Purpose |
| :--- | :--- | :--- | :--- |
| `debug_request_context` | `True` | `False` | Returns FastMCP request context and server diagnostics [Server/src/services/tools/debug_request_context.py:40-51]() |
| `set_active_instance` | `False` | `False` | Modifies session-local active Unity instance routing [Server/tests/test_tool_annotations.py:51-52]() |
| `execute_custom_tool` | `False` | `True` | Executes dynamic, project-scoped custom tool actions [Server/src/services/tools/execute_custom_tool.py:16-25]() |

Sources: [Server/tests/test_tool_annotations.py:33-63](), [Server/src/services/tools/debug_request_context.py:40-51](), [Server/src/services/tools/execute_custom_tool.py:16-25]()

---

# Page: Build Management

# Build Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/Build.meta](MCPForUnity/Editor/Tools/Build.meta)
- [MCPForUnity/Editor/Tools/Build/BuildJob.cs](MCPForUnity/Editor/Tools/Build/BuildJob.cs)
- [MCPForUnity/Editor/Tools/Build/BuildJob.cs.meta](MCPForUnity/Editor/Tools/Build/BuildJob.cs.meta)
- [MCPForUnity/Editor/Tools/Build/BuildRunner.cs](MCPForUnity/Editor/Tools/Build/BuildRunner.cs)
- [MCPForUnity/Editor/Tools/Build/BuildRunner.cs.meta](MCPForUnity/Editor/Tools/Build/BuildRunner.cs.meta)
- [MCPForUnity/Editor/Tools/Build/BuildSettingsHelper.cs](MCPForUnity/Editor/Tools/Build/BuildSettingsHelper.cs)
- [MCPForUnity/Editor/Tools/Build/BuildSettingsHelper.cs.meta](MCPForUnity/Editor/Tools/Build/BuildSettingsHelper.cs.meta)
- [MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs](MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs)
- [MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs.meta](MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs.meta)
- [MCPForUnity/Editor/Tools/ManageBuild.cs](MCPForUnity/Editor/Tools/ManageBuild.cs)
- [Server/src/services/tools/manage_build.py](Server/src/services/tools/manage_build.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildSaveBeforeBuildTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildSaveBeforeBuildTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildSaveBeforeBuildTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildSaveBeforeBuildTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildTargetMappingTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildTargetMappingTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildTargetMappingTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildTargetMappingTests.cs.meta)

</details>



The `manage_build` tool provides a comprehensive interface for automating Unity's build pipeline. It allows AI agents and external scripts to trigger player builds, switch target platforms, modify player settings, manage build scenes, and execute multi-platform batch builds.

## Overview

Build management is implemented as a long-running, asynchronous tool (`manage_build`). Because Unity player builds block the main thread and can take significant time, the system uses a polling mechanism to report progress and results back to the MCP client [MCPForUnity/Editor/Tools/ManageBuild.cs:13-14]().

### Key Capabilities
- **Player Builds**: Trigger builds for specific platforms (Windows, macOS, Linux, Android, iOS, WebGL, etc.) [MCPForUnity/Editor/Tools/ManageBuild.cs:60-113]().
- **Platform Management**: Switch the active build target and verify platform support [MCPForUnity/Editor/Tools/ManageBuild.cs:32]().
- **Settings Configuration**: Read and write `PlayerSettings` including product name, bundle identifier, scripting backend (Mono/IL2CPP), preprocessor defines, and architecture via `BuildSettingsHelper` [MCPForUnity/Editor/Tools/Build/BuildSettingsHelper.cs:10-86]().
- **Scene Management**: Configure which scenes are included in the build [MCPForUnity/Editor/Tools/ManageBuild.cs:44]().
- **Batch Builds**: Sequence multiple builds across different platforms in a single operation [MCPForUnity/Editor/Tools/ManageBuild.cs:46]().
- **Unity 6 Support**: Integration with the new `BuildProfile` system using `BuildPlayerWithProfileOptions` [MCPForUnity/Editor/Tools/ManageBuild.cs:96-139]().

Sources: [MCPForUnity/Editor/Tools/ManageBuild.cs:13-47](), [MCPForUnity/Editor/Tools/Build/BuildSettingsHelper.cs:10-86]()

## System Architecture

The build system bridges high-level MCP requests from Python (`Server/src/services/tools/manage_build.py`) to the low-level `UnityEditor.BuildPipeline` and `UnityEditor.PlayerSettings` APIs in C# (`MCPForUnity/Editor/Tools/ManageBuild.cs`).

### Code Entity Map: Natural Language to Code Execution

This diagram bridges natural language tool invocations to the underlying C# classes and execution functions.

"BuildExecutionArchitecture"
```mermaid
graph TD
    NL["NaturalLanguageRequest: manage_build"] --> PY["manage_build.py:manage_build()"]
    PY -->|JSON-RPC| CS["ManageBuild.HandleCommand(@params)"]
    CS -->|action: build| HB["ManageBuild.HandleBuild(ToolParams p)"]
    HB --> TR["BuildTargetMapping.TryResolveBuildTarget()"]
    HB --> BO["BuildRunner.ParseBuildOptions()"]
    HB --> SB["BuildRunner.CreateBuildOptions()"]
    SB --> JS["BuildJobStore.CreateJobId()"]
    JS --> SR["BuildRunner.ScheduleBuild(job, options)"]
    SR --> RC["BuildRunner.RunBuildCore()"]
    RC --> BP["BuildPipeline.BuildPlayer()"]
```
Sources: [Server/src/services/tools/manage_build.py:50-110](), [MCPForUnity/Editor/Tools/ManageBuild.cs:20-56](), [MCPForUnity/Editor/Tools/Build/BuildRunner.cs:15-28](), [MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs:11-39]()

Sources: [Server/src/services/tools/manage_build.py:50-110](), [MCPForUnity/Editor/Tools/ManageBuild.cs:20-56](), [MCPForUnity/Editor/Tools/Build/BuildRunner.cs:15-28](), [MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs:11-39]()

## Tool Reference: `manage_build`

The tool accepts an `action` parameter to determine the operation [MCPForUnity/Editor/Tools/ManageBuild.cs:25-35]().

### Build Actions and Parameters

| Action | Description | Key Parameters |
| :--- | :--- | :--- |
| `build` | Starts a player build | `target`, `output_path`, `scenes`, `development`, `options`, `scripting_backend`, `subtarget`, `profile` |
| `status` | Polls build progress | `job_id` (optional, defaults to last job) |
| `platform` | Switches/Gets platform | `target` (to switch) |
| `settings` | Modifies PlayerSettings | `property`, `value`, `target` |
| `scenes` | Manages build scenes | `scenes` (list of paths) |
| `profiles` | Lists/Builds with Profiles | `profile` (path), `activate` |
| `batch` | Runs multiple builds | `targets`, `profiles`, `output_dir` |
| `cancel` | Aborts a batch or active build | `job_id` |

Sources: [MCPForUnity/Editor/Tools/ManageBuild.cs:17-18](), [Server/src/services/tools/manage_build.py:50-68]()

### Supported Platforms (Aliases)
The `BuildTargetMapping` class resolves common aliases to `UnityEditor.BuildTarget` enums:
- `windows64` -> `StandaloneWindows64` [MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs:21]()
- `osx` / `macos` -> `StandaloneOSX` [MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs:23]()
- `linux64` / `linux` -> `StandaloneLinux64` [MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs:24]()
- `android`, `ios`, `webgl`, `uwp`, `tvos`, `visionos` [MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs:25-30]()

Sources: [MCPForUnity/Editor/Tools/Build/BuildTargetMapping.cs:11-39](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildTargetMappingTests.cs:11-19]()

## Implementation Details

### Build Options and Save Guard
The `BuildRunner` translates string-based options into the `UnityEditor.BuildOptions` bitmask [MCPForUnity/Editor/Tools/Build/BuildRunner.cs:80-106](). Furthermore, `SaveBeforeBuild()` includes safety guards to prevent untitled scenes from triggering modal save prompts during automated builds [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BuildSaveBeforeBuildTests.cs:8-13]().

### Player Settings Mapping
The `BuildSettingsHelper` provides a safe wrapper for modifying and inspecting `PlayerSettings` across different named build targets [MCPForUnity/Editor/Tools/Build/BuildSettingsHelper.cs:8-93]().

"PlayerSettingsMappingDiagram"
```mermaid
classDiagram
    class BuildSettingsHelper {
        +ReadProperty(string property, NamedBuildTarget namedTarget) object
        +WriteProperty(string property, string value, NamedBuildTarget namedTarget) string
        +ValidProperties IReadOnlyList~string~
    }
    class PlayerSettings {
        +productName string
        +companyName string
        +bundleVersion string
        +GetApplicationIdentifier(NamedTarget) string
        +GetScriptingBackend(NamedTarget) ScriptingImplementation
        +GetScriptingDefineSymbols(NamedTarget) string
    }
    BuildSettingsHelper --> PlayerSettings : delegates property reads and writes
```
Sources: [MCPForUnity/Editor/Tools/Build/BuildSettingsHelper.cs:8-93]()

### Async Job Management
Because builds execute asynchronously on the main thread via scheduled updates, the system coordinates jobs through `BuildJobStore` [MCPForUnity/Editor/Tools/Build/BuildJob.cs:113-121]().
- **Job Retention**: The store retains up to 50 historical completed jobs to allow polling after execution finishes [MCPForUnity/Editor/Tools/Build/BuildJob.cs:153-157]().
- **BuildReport Handling**: To prevent memory leaks with heavy native references, summary data (size, errors, warnings) is extracted immediately into `BuildJob` upon completion [MCPForUnity/Editor/Tools/Build/BuildRunner.cs:119-124]().

Sources: [MCPForUnity/Editor/Tools/Build/BuildJob.cs:113-188](), [MCPForUnity/Editor/Tools/Build/BuildRunner.cs:108-160]()

## Usage Examples

### Triggering a Windows Build
```python
manage_build(
    action="build",
    target="windows64",
    output_path="Builds/Release/MyGame.exe",
    development="true",
    options="[\"clean_build\", \"strict_mode\"]"
)
```
Sources: [Server/src/services/tools/manage_build.py:50-68](), [MCPForUnity/Editor/Tools/ManageBuild.cs:60-113]()

### Configuring Scripting Backend
```python
manage_build(
    action="settings",
    property="scripting_backend",
    value="il2cpp"
)
```
Sources: [MCPForUnity/Editor/Tools/Build/BuildSettingsHelper.cs:54-62]()

### Running a Multi-Platform Batch
```python
manage_build(
    action="batch",
    targets="[\"windows64\", \"android\"]",
    output_dir="Builds/BatchRelease"
)
```
Sources: [Server/src/services/tools/manage_build.py:64-66](), [MCPForUnity/Editor/Tools/ManageBuild.cs:46]()

---

# Page: Physics Management

# Physics Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/ManageComponents.cs](MCPForUnity/Editor/Tools/ManageComponents.cs)
- [MCPForUnity/Editor/Tools/Physics/CollisionMatrixOps.cs](MCPForUnity/Editor/Tools/Physics/CollisionMatrixOps.cs)
- [MCPForUnity/Editor/Tools/Physics/JointOps.cs](MCPForUnity/Editor/Tools/Physics/JointOps.cs)
- [MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs](MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs)
- [MCPForUnity/Editor/Tools/Physics/PhysicsMaterialOps.cs](MCPForUnity/Editor/Tools/Physics/PhysicsMaterialOps.cs)
- [MCPForUnity/Editor/Tools/Physics/PhysicsQueryOps.cs](MCPForUnity/Editor/Tools/Physics/PhysicsQueryOps.cs)
- [MCPForUnity/Editor/Tools/Physics/PhysicsRigidbodyOps.cs](MCPForUnity/Editor/Tools/Physics/PhysicsRigidbodyOps.cs)
- [MCPForUnity/Editor/Tools/Physics/PhysicsSettingsOps.cs](MCPForUnity/Editor/Tools/Physics/PhysicsSettingsOps.cs)
- [MCPForUnity/Editor/Tools/Physics/PhysicsSimulationOps.cs](MCPForUnity/Editor/Tools/Physics/PhysicsSimulationOps.cs)
- [MCPForUnity/Editor/Tools/Physics/PhysicsValidationOps.cs](MCPForUnity/Editor/Tools/Physics/PhysicsValidationOps.cs)
- [MCPForUnity/Editor/Tools/Vfx/LineRead.cs](MCPForUnity/Editor/Tools/Vfx/LineRead.cs)
- [MCPForUnity/Editor/Tools/Vfx/ManageVfxCommon.cs](MCPForUnity/Editor/Tools/Vfx/ManageVfxCommon.cs)
- [MCPForUnity/Editor/Tools/Vfx/ParticleCommon.cs](MCPForUnity/Editor/Tools/Vfx/ParticleCommon.cs)
- [MCPForUnity/Editor/Tools/Vfx/ParticleRead.cs](MCPForUnity/Editor/Tools/Vfx/ParticleRead.cs)
- [MCPForUnity/Editor/Tools/Vfx/ParticleWrite.cs](MCPForUnity/Editor/Tools/Vfx/ParticleWrite.cs)
- [Server/src/cli/commands/component.py](Server/src/cli/commands/component.py)
- [Server/src/cli/commands/physics.py](Server/src/cli/commands/physics.py)
- [Server/src/services/tools/manage_physics.py](Server/src/services/tools/manage_physics.py)
- [Server/tests/test_manage_physics.py](Server/tests/test_manage_physics.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManagePhysicsTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManagePhysicsTests.cs)

</details>



The Physics Management system provides a comprehensive suite of tools for manipulating both 3D and 2D physics within the Unity Editor. It acts as a bridge for AI assistants to configure global physics settings, manage collision layers, create and assign physics materials, setup joints, perform spatial queries, and run edit-mode simulations.

## System Architecture

The physics system is centralized under the `manage_physics` tool, which dispatches commands to specialized operation classes based on the requested action `[MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:10-96]`, `[Server/src/services/tools/manage_physics.py:38-53]()`.

### Command Flow: Natural Language to Code Entity

This diagram maps the path from an AI client's natural language request to the specific C# logic in the Unity Editor for joint creation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Add a hinge joint to the Door object'"]
    end

    subgraph "Python MCP Server"
        Tool["manage_physics"]
        Srv["services/tools/manage_physics.py"]
    end

    subgraph "Unity Editor (C#)"
        Dispatcher["ManagePhysics.HandleCommand"]
        JointOps["JointOps.AddJoint"]
        UndoSys["Undo.AddComponent"]
    end

    NL -->|JSON-RPC| Tool
    Tool --> Srv
    Srv -->|WebSocket/Stdio| Dispatcher
    Dispatcher -->|Action: 'add_joint'| JointOps
    JointOps -->|Reflection/API| UndoSys
```
Sources: [Server/src/services/tools/manage_physics.py:54-119](), [MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:10-56]()

### Spatial Query Flow: Natural Language to Code Entity

This diagram illustrates how a natural language raycast request maps through the server and C# query operations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Raycast from origin 0,10,0 downwards'"]
    end

    subgraph "Python MCP Server"
        Tool["manage_physics"]
        Srv["services/tools/manage_physics.py"]
    end

    subgraph "Unity Editor (C#)"
        Dispatcher["ManagePhysics.HandleCommand"]
        QueryOps["PhysicsQueryOps.Raycast"]
        UnityPhys["Physics.Raycast"]
    end

    NL -->|JSON-RPC| Tool
    Tool --> Srv
    Srv -->|WebSocket/Stdio| Dispatcher
    Dispatcher -->|Action: 'raycast'| QueryOps
    QueryOps -->|Sync & Execute| UnityPhys
```
Sources: [Server/src/services/tools/manage_physics.py:54-126](), [MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:57-68](), [MCPForUnity/Editor/Tools/Physics/PhysicsQueryOps.cs:12-34]()

### Internal Class Relationships

The physics tool is modularized into specialized operation classes (`Ops`), each handling a specific domain of the Unity Physics API.

```mermaid
classDiagram
    class ManagePhysics {
        +HandleCommand(JObject params)
    }
    class PhysicsSettingsOps {
        +GetSettings()
        +SetSettings()
        +Ping()
    }
    class CollisionMatrixOps {
        +GetCollisionMatrix()
        +SetCollisionMatrix()
    }
    class JointOps {
        +AddJoint()
        +ConfigureJoint()
        +RemoveJoint()
    }
    class PhysicsQueryOps {
        +Raycast()
        +Overlap()
        +Linecast()
        +Shapecast()
    }
    class PhysicsSimulationOps {
        +SimulateStep()
    }
    class PhysicsRigidbodyOps {
        +GetRigidbody()
        +ConfigureRigidbody()
    }

    ManagePhysics --> PhysicsSettingsOps
    ManagePhysics --> CollisionMatrixOps
    ManagePhysics --> JointOps
    ManagePhysics --> PhysicsQueryOps
    ManagePhysics --> PhysicsSimulationOps
    ManagePhysics --> PhysicsRigidbodyOps
```
Sources: [MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:23-86]()

---

## Core Actions Reference

The `manage_physics` tool supports 22 distinct actions. All actions accept a `dimension` parameter (defaulting to `3d`) to switch between `UnityEngine.Physics` and `UnityEngine.Physics2D` `[MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:16-17]`, `[Server/src/services/tools/manage_physics.py:56-57]()`.

### 1. Global Settings & Collision Matrix
These actions manage project settings such as `ProjectSettings/DynamicsManager.asset` (3D) and `ProjectSettings/Physics2DSettings.asset` (2D) `[MCPForUnity/Editor/Tools/Physics/CollisionMatrixOps.cs:87-93]()`.

| Action | Description | Key Code Entities |
| :--- | :--- | :--- |
| `ping` | Checks system status and returns current gravity and simulation modes. | `PhysicsSettingsOps.Ping` |
| `get_settings` | Retrieves gravity, solver iterations, and thresholds. | `PhysicsSettingsOps.GetSettings` |
| `set_settings` | Modifies global physics properties. | `PhysicsSettingsOps.SetSettings` |
| `get_collision_matrix` | Returns a map of which layers collide with each other. | `CollisionMatrixOps.GetCollisionMatrix` |
| `set_collision_matrix` | Enables/disables collision between two specific layers. | `CollisionMatrixOps.SetCollisionMatrix` |

Sources: [MCPForUnity/Editor/Tools/Physics/PhysicsSettingsOps.cs:12-107](), [MCPForUnity/Editor/Tools/Physics/CollisionMatrixOps.cs:11-59]()

### 2. Physics Materials
Handles the creation, configuration, and assignment of `PhysicMaterial` (or `PhysicsMaterial` in Unity 6+) and `PhysicsMaterial2D`.

*   **Creation**: Sanitizes asset paths and ensures destination folders exist before creating the material asset `[MCPForUnity/Editor/Tools/Physics/PhysicsMaterialOps.cs:21-27]()`.
*   **Configuration**: Updates existing material properties like `bounciness`, `dynamic_friction`, and `static_friction` `[MCPForUnity/Editor/Tools/Physics/PhysicsMaterialOps.cs:38-62]()`.
*   **Assignment**: Targets specific colliders on a GameObject using `collider_type` and `component_index`, with cross-version support for Unity 6 material types `[MCPForUnity/Editor/Tools/Physics/PhysicsMaterialOps.cs:80-93]()`.

Sources: [MCPForUnity/Editor/Tools/Physics/PhysicsMaterialOps.cs:12-62]()

### 3. Joints
Supports adding and configuring all standard Unity joint components.

| Dimension | Supported Joint Types |
| :--- | :--- |
| **3D** | `fixed`, `hinge`, `spring`, `character`, `configurable` |
| **2D** | `distance`, `fixed`, `friction`, `hinge`, `relative`, `slider`, `spring`, `target`, `wheel` |

The `JointOps` class utilizes reflection via `SetPropertiesViaReflection` to apply complex configurations like `motor`, `limits`, and `spring` properties passed from AI requests `[MCPForUnity/Editor/Tools/Physics/JointOps.cs:129-133]()`.

Sources: [MCPForUnity/Editor/Tools/Physics/JointOps.cs:14-34]()

### 4. Spatial Queries
The system supports executing physics queries directly from the AI context to inspect spatial relationships in the scene.

*   **Raycast & RaycastAll**: Returns hit point, normal, distance, and `instanceID` of hit GameObjects `[MCPForUnity/Editor/Tools/Physics/PhysicsQueryOps.cs:72-86]()`.
*   **Overlap**: Supports `sphere`, `box`, and `capsule` (3D) or `circle`, `box`, and `capsule` (2D) shapes `[MCPForUnity/Editor/Tools/Physics/PhysicsQueryOps.cs:132-157]()`.
*   **Transform Sync**: Automatically invokes `Physics.SyncTransforms()` or `Physics2D.SyncTransforms()` prior to executing queries to ensure accurate editor-state results `[MCPForUnity/Editor/Tools/Physics/PhysicsQueryOps.cs:58-101]()`.

Sources: [MCPForUnity/Editor/Tools/Physics/PhysicsQueryOps.cs:12-157]()

---

## Physics Simulation in Edit Mode

The `simulate_step` action allows running physics iterations without entering Play Mode.

1.  **Mode Switching**: For 3D physics, simulation mode is temporarily set to `Physics.SimulationMode.Script` using `UnityPhysicsCompat` `[MCPForUnity/Editor/Tools/Physics/PhysicsSimulationOps.cs:32-34]()`.
2.  **Execution**: Iterates through the requested number of steps calling `Physics.Simulate(stepSize)` `[MCPForUnity/Editor/Tools/Physics/PhysicsSimulationOps.cs:38]()`.
3.  **State Reporting**: Collects and returns updated positions, velocities (supporting `linearVelocity` in Unity 6+), and angular velocities for active non-sleeping rigidbodies `[MCPForUnity/Editor/Tools/Physics/PhysicsSimulationOps.cs:51-172]`.

Sources: [MCPForUnity/Editor/Tools/Physics/PhysicsSimulationOps.cs:11-73]()

---

## Rigidbody Management and Forces

Rigidbodies and forces are managed via dedicated handlers within `manage_physics`.

*   **Get Rigidbody**: Retrieves mass, drag, kinematic status, and velocity for 3D or 2D rigidbodies `[MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:74-75]()`.
*   **Configure Rigidbody**: Adjusts rigidbody parameters `[MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:76-77]()`.
*   **Apply Force**: Applies linear force vectors, torque, or explosion forces using specified force modes (`Force`, `Impulse`, `Acceleration`, `VelocityChange`) `[MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:70-71]()`, `[Server/src/services/tools/manage_physics.py:159-175]()`.

Sources: [MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:70-78](), [Server/src/services/tools/manage_physics.py:159-175]()

---

## Validation

The `validate` action (via `PhysicsValidationOps`) checks for common physics setup errors:
*   **Missing Colliders**: Rigidbodies lacking required collider components.
*   **Scale Issues**: Non-uniform or zero scaling that corrupts physics calculations.
*   **Layer Mismatches**: Objects assigned to layers that are disabled in the collision matrix `[MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:80-81]()`, `[MCPForUnity/Editor/Tools/Physics/PhysicsValidationOps.cs:1-20]()`.

Sources: [MCPForUnity/Editor/Tools/Physics/ManagePhysics.cs:80-81](), [MCPForUnity/Editor/Tools/Physics/PhysicsValidationOps.cs:1-20]()

---

## CLI Usage

The physics management system is fully exposed via the `unity-mcp` CLI for manual testing and pipeline automation.

```bash
# Check physics status
unity-mcp physics ping

# Set gravity on the Y axis
unity-mcp physics set-settings --dimension 3d gravity "[0, -20, 0]"

# Perform a raycast
unity-mcp physics raycast --origin "0,10,0" --direction "0,-1,0" --max-distance 20

# Run simulation steps
unity-mcp physics simulate --steps 10 --step-size 0.02

# Get collision matrix
unity-mcp physics get-collision-matrix --dimension 3d
```
Sources: [Server/src/cli/commands/physics.py:23-176]()

---

# Page: Profiler and Code Execution

# Profiler and Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs](MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs)
- [MCPForUnity/Editor/Setup/RoslynInstaller.cs](MCPForUnity/Editor/Setup/RoslynInstaller.cs)
- [MCPForUnity/Editor/Setup/RoslynInstaller.cs.meta](MCPForUnity/Editor/Setup/RoslynInstaller.cs.meta)
- [MCPForUnity/Editor/Tools/ExecuteCode.cs](MCPForUnity/Editor/Tools/ExecuteCode.cs)
- [MCPForUnity/Editor/Tools/ManageScriptableObject.cs.meta](MCPForUnity/Editor/Tools/ManageScriptableObject.cs.meta)
- [MCPForUnity/Editor/Tools/Profiler/Operations/CounterOps.cs](MCPForUnity/Editor/Tools/Profiler/Operations/CounterOps.cs)
- [MCPForUnity/Editor/Tools/Profiler/Operations/FrameDebuggerOps.cs](MCPForUnity/Editor/Tools/Profiler/Operations/FrameDebuggerOps.cs)
- [MCPForUnity/Editor/Tools/Profiler/Operations/MemorySnapshotOps.cs](MCPForUnity/Editor/Tools/Profiler/Operations/MemorySnapshotOps.cs)
- [MCPForUnity/Editor/Tools/Profiler/Operations/SessionOps.cs](MCPForUnity/Editor/Tools/Profiler/Operations/SessionOps.cs)
- [MCPForUnity/Editor/Windows/Components/Resources/McpResourcesSection.uxml](MCPForUnity/Editor/Windows/Components/Resources/McpResourcesSection.uxml)
- [Server/src/cli/__init__.py](Server/src/cli/__init__.py)
- [Server/src/cli/commands/__init__.py](Server/src/cli/commands/__init__.py)
- [Server/src/cli/commands/asset.py](Server/src/cli/commands/asset.py)
- [Server/src/cli/commands/audio.py](Server/src/cli/commands/audio.py)
- [Server/src/cli/commands/code.py](Server/src/cli/commands/code.py)
- [Server/src/services/tools/execute_code.py](Server/src/services/tools/execute_code.py)
- [Server/src/services/tools/manage_scriptable_object.py](Server/src/services/tools/manage_scriptable_object.py)
- [Server/tests/integration/test_manage_scriptable_object_tool.py](Server/tests/integration/test_manage_scriptable_object_tool.py)
- [Server/tests/test_execute_code.py](Server/tests/test_execute_code.py)
- [TestProjects/UnityMCPTests/Assets/Packages.meta](TestProjects/UnityMCPTests/Assets/Packages.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/Matrix4x4ConverterTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/Matrix4x4ConverterTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/DomainReloadResilienceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/DomainReloadResilienceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ExecuteCodeTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ExecuteCodeTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/Fixtures.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/Fixtures.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MCPToolParameterTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MCPToolParameterTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptableObjectTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptableObjectTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/RunTestsTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/RunTestsTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/RunTestsTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/RunTestsTests.cs.meta)

</details>



The Profiler and Code Execution subsystem provides AI assistants with the ability to monitor Unity performance metrics, execute arbitrary C# logic within the Editor's domain, and manage `ScriptableObject` assets. These tools are grouped under `profiling` and `scripting_ext` respectively, enabling advanced diagnostics, dynamic automation, and structured data definition.

## 1. Profiler Management (`manage_profiler`)

The `manage_profiler` tool provides a comprehensive interface to Unity's internal profiling systems, including session control, memory snapshots, frame timing, and the Frame Debugger.

### Architecture and Data Flow

The tool is implemented in `MCPForUnity.Editor.Tools.Profiler` and follows a modular operation pattern. Each sub-system (Session, Counters, Memory, etc.) is handled by a dedicated internal class.

#### Component Relationship
The following diagram illustrates how natural language requests for profiling data map to Unity Editor internal APIs.

**Profiler Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_REQ[""Take a memory snapshot""]
        NL_FRAME[""Show me draw calls""]
        NL_STATS[""Get GPU time""]
    end

    subgraph "Code Entity Space (C#)"
        TOOL["ManageProfiler.HandleCommand"]
        MEM["MemorySnapshotOps.TakeSnapshotAsync"]
        FDBG["FrameDebuggerOps.Enable"]
        FTIME["FrameTimingOps.GetFrameTiming"]
        
        U_MEM["Unity.Profiling.Memory.MemoryProfiler"]
        U_FDBG["UnityEditorInternal.FrameDebuggerUtility"]
        U_FTIME["UnityEngine.FrameTimingManager"]
    end

    NL_REQ --> TOOL
    NL_FRAME --> TOOL
    NL_STATS --> TOOL
    
    TOOL --> MEM
    TOOL --> FDBG
    TOOL --> FTIME
    
    MEM --> U_MEM
    FDBG --> U_FDBG
    FTIME --> U_FTIME
```
Sources: [MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs:1-30](), [MCPForUnity/Editor/Tools/Profiler/Operations/MemorySnapshotOps.cs:11-18](), [MCPForUnity/Editor/Tools/Profiler/Operations/FrameDebuggerOps.cs:10-20]()

### Key Profiling Operations

| Action | Class | Description |
| :--- | :--- | :--- |
| `start`, `stop`, `status` | `SessionOps` | Controls `UnityEngine.Profiling.Profiler.enabled` and binary logging to disk. [MCPForUnity/Editor/Tools/Profiler/Operations/SessionOps.cs:16-78]() |
| `get_counters` | `CounterOps` | Uses `ProfilerRecorder` to capture per-frame metrics (Render, Scripts, Memory, etc.). [MCPForUnity/Editor/Tools/Profiler/Operations/CounterOps.cs:15-77]() |
| `get_frame_timing` | `FrameTimingOps` | Captures CPU/GPU frame times via `FrameTimingManager`. [MCPForUnity/Editor/Tools/Profiler/Operations/FrameTimingOps.cs:9-54]() |
| `take_snapshot` | `MemorySnapshotOps` | Triggers a `.snap` file creation via the `Unity.Profiling.Memory.MemoryProfiler` package. [MCPForUnity/Editor/Tools/Profiler/Operations/MemorySnapshotOps.cs:20-97]() |
| `frame_debugger_enable` | `FrameDebuggerOps` | Uses reflection to access `FrameDebuggerUtility` and capture draw call events. [MCPForUnity/Editor/Tools/Profiler/Operations/FrameDebuggerOps.cs:62-93]() |

Sources: [MCPForUnity/Editor/Tools/Profiler/Operations/SessionOps.cs:1-102](), [MCPForUnity/Editor/Tools/Profiler/Operations/CounterOps.cs:1-155](), [MCPForUnity/Editor/Tools/Profiler/Operations/MemorySnapshotOps.cs:1-148](), [MCPForUnity/Editor/Tools/Profiler/Operations/FrameDebuggerOps.cs:1-111]()

### Implementation Details: Counter Sampling
To ensure accurate data for per-frame render counters, `CounterOps` implements an asynchronous wait. It subscribes to `EditorApplication.update` and waits for 2 frames to ensure the `ProfilerRecorder` has accumulated a valid sample from the render thread. [MCPForUnity/Editor/Tools/Profiler/Operations/CounterOps.cs:95-110]()

Sources: [MCPForUnity/Editor/Tools/Profiler/Operations/CounterOps.cs:95-110]()

---

## 2. Dynamic Code Execution (`execute_code`)

The `execute_code` tool allows for the execution of arbitrary C# snippets. This is primarily used for complex scene queries or batch operations that exceed the granularity of standard tools.

### Compilation Workflow
The system supports two compilation paths:
1.  **Roslyn (Preferred):** Uses `Microsoft.CodeAnalysis` for modern C# support. Requires installation via `RoslynInstaller`. [MCPForUnity/Editor/Setup/RoslynInstaller.cs:11-25]()
2.  **Mono/CodeDom (Fallback):** Legacy compiler used if Roslyn DLLs are missing. [MCPForUnity/Editor/Tools/ExecuteCode.cs:1-62]()

**Execution Data Flow**
```mermaid
sequenceDiagram
    participant AI as MCP Client
    participant Server as Python Server
    participant EC as "ExecuteCode.cs"
    participant RC as "RoslynCompiler"
    participant Unity as "Unity Domain"

    AI->>Server: "execute_code(code='...')"
    Server->>EC: "HandleCommand(params)"
    EC->>EC: "CheckBlockedPatterns(code)"
    EC->>RC: "CompileAndExecute(code, compiler)"
    RC->>Unity: "Wrap code in MCPDynamicCode class"
    Unity-->>RC: "Assembly Compiled"
    RC->>Unity: "Invoke 'Execute' via Reflection"
    Unity-->>EC: "Return object/result"
    EC-->>AI: "SuccessResponse(result)"
```
Sources: [MCPForUnity/Editor/Tools/ExecuteCode.cs:55-143](), [Server/src/services/tools/execute_code.py:37-67]()

### Safety and Security
The tool implements `CheckBlockedPatterns` to prevent malicious or destructive actions. Blocked patterns include:
*   File deletions (`System.IO.File.Delete`, `AssetDatabase.DeleteAsset`). [MCPForUnity/Editor/Tools/ExecuteCode.cs:64-70]()
*   Process manipulation (`Process.Start`, `Process.Kill`). [MCPForUnity/Editor/Tools/ExecuteCode.cs:71-73]()
*   Infinite loops (`while(true)`, `for(;;)`). [MCPForUnity/Editor/Tools/ExecuteCode.cs:74-77]()

Users can bypass these checks by setting `safety_checks: false` in the parameters. [MCPForUnity/Editor/Tools/ExecuteCode.cs:117-125]()

Sources: [MCPForUnity/Editor/Tools/ExecuteCode.cs:64-78]()

### CLI Usage
The `unity-mcp` CLI provides a `code` command group for interacting with this tool, including execution from files and history management. [Server/src/cli/commands/code.py:19-54]()

Sources: [Server/src/cli/commands/code.py:1-104]()

---

## 3. ScriptableObject Management (`manage_scriptable_object`)

This tool provides specialized workflows for `ScriptableObject` (SO) assets, focusing on creation and native property patching via Unity's `SerializedObject` APIs.

### Operations
*   **Action `create`:** Instantiates a SO of a specific type and saves it as an `.asset`. It supports `overwrite` logic and initial property `patches`. [Server/src/services/tools/manage_scriptable_object.py:33-57]()
*   **Action `modify`:** Applies patches to SO properties. Unlike standard reflection, this uses `SerializedObject` and `SerializedProperty` paths, ensuring Unity's "dirty" tracking and Undo system are correctly notified. [Server/src/services/tools/manage_scriptable_object.py:33-57]()

### Type Resolution
The tool finds SO types across all loaded assemblies. AI clients can specify the `type_name` as a namespace-qualified string. [Server/src/services/tools/manage_scriptable_object.py:37-38]()

Sources: [Server/src/services/tools/manage_scriptable_object.py:1-91]()

---

## 4. Summary of Code Entities

| File Path | Primary Class/Function | Responsibility |
| :--- | :--- | :--- |
| `MCPForUnity/Editor/Tools/ExecuteCode.cs` | `ExecuteCode` | Handles dynamic C# compilation and execution. [MCPForUnity/Editor/Tools/ExecuteCode.cs:16-18]() |
| `Server/src/services/tools/execute_code.py` | `execute_code` | Python-side MCP tool definition for code execution. [Server/src/services/tools/execute_code.py:37-67]() |
| `Server/src/services/tools/manage_scriptable_object.py` | `manage_scriptable_object` | Python-side MCP tool definition for ScriptableObjects. [Server/src/services/tools/manage_scriptable_object.py:33-57]() |
| `MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs` | `ManageProfiler` | Entry point for all profiling actions. |
| `MCPForUnity/Editor/Setup/RoslynInstaller.cs` | `RoslynInstaller` | Downloads and installs Roslyn compiler DLLs from NuGet. [MCPForUnity/Editor/Setup/RoslynInstaller.cs:11-12]() |
| `MCPForUnity/Editor/Tools/Profiler/Operations/CounterOps.cs` | `CounterOps` | Low-level `ProfilerRecorder` management. [MCPForUnity/Editor/Tools/Profiler/Operations/CounterOps.cs:13-14]() |

Sources: [MCPForUnity/Editor/Tools/ExecuteCode.cs:1-20](), [Server/src/services/tools/execute_code.py:1-40](), [Server/src/services/tools/manage_scriptable_object.py:1-35](), [MCPForUnity/Editor/Setup/RoslynInstaller.cs:1-30]()

---

# Page: AI Asset Generation

# AI Asset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/blender-to-unity/SKILL.md](.claude/skills/blender-to-unity/SKILL.md)
- [.claude/skills/blender-to-unity/manual-verify.md](.claude/skills/blender-to-unity/manual-verify.md)
- [.claude/skills/blender-to-unity/references/bridge-fidelity.md](.claude/skills/blender-to-unity/references/bridge-fidelity.md)
- [MCPForUnity/Editor/Helpers/AssetGenPaths.cs](MCPForUnity/Editor/Helpers/AssetGenPaths.cs)
- [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs](MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs)
- [MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs](MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs)
- [MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs.meta](MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs.meta)
- [MCPForUnity/Editor/Services/AssetGen/Import/ImageImportPipeline.cs](MCPForUnity/Editor/Services/AssetGen/Import/ImageImportPipeline.cs)
- [MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs](MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs](MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/FalAdapter.cs](MCPForUnity/Editor/Services/AssetGen/Providers/FalAdapter.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs](MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs.meta](MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs.meta)
- [MCPForUnity/Editor/Services/AssetGen/Providers/IProviderAdapters.cs](MCPForUnity/Editor/Services/AssetGen/Providers/IProviderAdapters.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/LocalImage.cs](MCPForUnity/Editor/Services/AssetGen/Providers/LocalImage.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/MeshyAdapter.cs](MCPForUnity/Editor/Services/AssetGen/Providers/MeshyAdapter.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/ProviderModels.cs](MCPForUnity/Editor/Services/AssetGen/Providers/ProviderModels.cs)
- [MCPForUnity/Editor/Tools/AssetGen/AssetGenToolHelpers.cs](MCPForUnity/Editor/Tools/AssetGen/AssetGenToolHelpers.cs)
- [MCPForUnity/Editor/Tools/AssetGen/AssetGenToolHelpers.cs.meta](MCPForUnity/Editor/Tools/AssetGen/AssetGenToolHelpers.cs.meta)
- [MCPForUnity/Editor/Tools/AssetGen/GenerateAudio.cs](MCPForUnity/Editor/Tools/AssetGen/GenerateAudio.cs)
- [MCPForUnity/Editor/Tools/AssetGen/GenerateImage.cs](MCPForUnity/Editor/Tools/AssetGen/GenerateImage.cs)
- [MCPForUnity/Editor/Tools/AssetGen/GenerateModel.cs](MCPForUnity/Editor/Tools/AssetGen/GenerateModel.cs)
- [Server/src/cli/commands/asset_gen.py](Server/src/cli/commands/asset_gen.py)
- [Server/src/services/tools/generate_image.py](Server/src/services/tools/generate_image.py)
- [Server/src/services/tools/generate_model.py](Server/src/services/tools/generate_model.py)
- [Server/src/services/tools/import_model.py](Server/src/services/tools/import_model.py)
- [Server/src/services/tools/import_model_file.py](Server/src/services/tools/import_model_file.py)
- [Server/tests/test_asset_gen_image.py](Server/tests/test_asset_gen_image.py)
- [Server/tests/test_asset_gen_import.py](Server/tests/test_asset_gen_import.py)
- [Server/tests/test_asset_gen_import_file.py](Server/tests/test_asset_gen_import_file.py)
- [Server/tests/test_asset_gen_model.py](Server/tests/test_asset_gen_model.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenJobManagerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenJobManagerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenProvidersTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenProvidersTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AudioImportPipelineTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AudioImportPipelineTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/FalAdapterTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/FalAdapterTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/FalAudioAdapterTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/FalAudioAdapterTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/GenerateImageTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/GenerateImageTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/GenerateModelHandlerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/GenerateModelHandlerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/MeshyAdapterTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/MeshyAdapterTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/ModelImportPipelineTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/ModelImportPipelineTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/OpenRouterAdapterTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/OpenRouterAdapterTests.cs)
- [website/docs/reference/tools/asset_gen/import_model_file.md](website/docs/reference/tools/asset_gen/import_model_file.md)

</details>



The AI Asset Generation subsystem provides a secure, asynchronous bridge between generative AI providers (such as Fal.ai, Tripo, and Meshy) and the Unity Editor. It enables AI assistants to trigger the creation of 3D models, 2D textures/sprites, and audio clips via natural language prompts or source images, handling background polling, secure API key management, and automated asset import.

---

## 1. System Architecture and Data Flow

The asset generation system operates asynchronously using a **Submit → Poll → Import** pipeline [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:40-47](). Because generative API requests can take several seconds or minutes, the Python MCP server invokes long-running tool methods that return a `job_id` immediately, allowing clients to poll status asynchronously.

### Request Pipeline Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Client (Claude/Cursor)"] -- "Calls generate_model" --> B["Python MCP Server"]
    end

    subgraph "Python MCP Server (Code Entity Space)"
        B -- "Validates parameters" --> C["services/tools/generate_model.py"]
        C -- "JSON-RPC via UnityTransport" --> D["transport/unity_transport.py"]
    end

    subgraph "Unity Editor (Code Entity Space)"
        D -- "HTTP/Stdio Bridge" --> E["GenerateModel.HandleCommand"]
        E -- "Fetch API Key" --> F["SecureKeyStore.Current"]
        E -- "Start Async Job" --> G["AssetGenJobManager.StartModelGeneration"]
        G -- "Provider Logic" --> H["TripoAdapter / MeshyAdapter"]
    end

    subgraph "Asset Persistence"
        H -- "Polling Loop" --> I["AssetGenJobManager.Runner"]
        I -- "Download & Import" --> J["ModelImportPipeline.ImportInto"]
        J -- "Unity API" --> K["AssetDatabase.ImportAsset"]
    end
```
**Sources:** [Server/src/services/tools/generate_model.py:68-85](), [MCPForUnity/Editor/Tools/AssetGen/GenerateModel.cs:20-47](), [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:89-116]().

---

## 2. `AssetGenJobManager` & Asynchronous State Machine

The `AssetGenJobManager` is a static class marked with `[InitializeOnLoad]` that drives all background generation and import tasks on the Unity main thread via `EditorApplication.update` [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:40-49]().

### Job Lifecycle and States
Jobs progress through specific states defined in `AssetGenJobState` [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:17-17]():
*   `Queued`: Job is registered but not yet submitted.
*   `Running`: Task submitted to remote provider; polling endpoint for completion.
*   `Importing`: Asset downloaded into `Assets/` and running through import pipelines.
*   `Done`: Successfully imported and registered in the `AssetDatabase`.
*   `Failed`: Encountered an unrecoverable error or timeout (600 seconds limit) [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:58-58]().
*   `Canceled`: Aborted by client request.

### Persistence and Domain Reload Resilience
Job metadata is snapshotted into Unity's `SessionState` via `JobKeyPrefix` and `JobIndexKey` [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:51-52](). If an unrelated domain reload (such as script compilation) occurs while a job is running, the static constructor recovers active jobs from `SessionState` and marks incomplete tasks as `Failed` with an interruption notice so clients can retry safely [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:65-87]().

**Sources:** [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:17-87]().

---

## 3. Secure Key Store and Provider Isolation

To prevent credential leakage, API keys never cross the MCP JSON-RPC bridge and are never stored in plain text or written into job records [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:44-46]().

*   **Key Resolution**: When a generation task starts, the C# handler queries `SecureKeyStore.Current` to resolve the provider's API key locally [MCPForUnity/Editor/Tools/AssetGen/GenerateModel.cs:53-55]().
*   **Closure Isolation**: The API key is captured strictly inside submit and poll method closures (`SubmitFn`, `PollFn`) and is omitted from `AssetGenJob` instances to guarantee it is not serialized to `SessionState` or logged [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:44-46]().
*   **Host Verification**: Adapters (such as `FalAudioAdapter`) use `ProviderHttp.RequireHost` to validate URLs before attaching authorization headers, preventing server-side request forgery (SSRF) or token exfiltration [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs:37-61]().

**Sources:** [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:44-46](), [MCPForUnity/Editor/Tools/AssetGen/GenerateModel.cs:53-55](), [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs:37-61]().

---

## 4. Provider Adapters

Provider adapters implement standard interfaces (`IModelProviderAdapter`, `IImageProviderAdapter`, `IAudioProviderAdapter`) to abstract vendor-specific REST APIs, response payloads, and polling schemas.

| Provider Service | Supported Modalities | Adapter Implementation | Key Behaviors |
| :--- | :--- | :--- | :--- |
| **Tripo** | 3D Models (Text/Image → 3D) | `TripoAdapter` | Submits to Tripo OpenAPI, polls task status, downloads `.glb` / `.fbx` outputs. |
| **Meshy** | 3D Models (Text/Image → 3D) | `MeshyAdapter` | Supports local image paths (`image_path`) and text prompts; polls task progress. |
| **Fal.ai** | Images & Audio | `FalAdapter`, `FalAudioAdapter` | Queues requests on `queue.fal.run`, handles duration clamping for audio models (`stable-audio-25`, `cassetteai/*`) [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs:20-28](). |
| **Sketchfab** | Marketplace 3D Import | `SketchfabAdapter` | Imports published models by UID via direct download archives. |

**Sources:** [MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs:91](), [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs:20-28]().

---

## 5. Asset Import Pipelines

Once binary assets are downloaded from AI providers into the local project structure, they pass through specialized import pipelines.

*   **ModelImportPipeline**: Handles `.glb`, `.gltf`, `.fbx`, `.obj`, and `.zip` archives. GLB/glTF imports require the optional `glTFast` package; otherwise, built-in importers apply settings such as `ModelImporterMaterialImportMode.ImportStandard` and configure `animationType` (`generic`, `humanoid`, `legacy`) [MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs:17-154]().
*   **SafeZipExtractor**: When provider archives (such as Sketchfab `.zip` files) are unpacked, `SafeZipExtractor` restricts extraction strictly to allowed inert extensions (`.gltf`, `.glb`, `.fbx`, `.obj`, `.png`, `.jpg`, etc.), explicitly stripping scripts, assemblies, or `.asmdef` files to prevent malicious code execution inside the Editor [MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs:19-27]().
*   **ImageImportPipeline & AudioImportPipeline**: Handle texture import settings (sprites, normal maps) and audio clip generation formats (`.wav`, `.mp3`).

**Sources:** [MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs:17-154]().

---

## 6. Tools Reference

The `asset_gen` tool group provides dedicated actions for initiating and monitoring AI generation tasks.

*   **`generate_model`**: Initiates text-to-3D or image-to-3D generation. Supports parameters such as `provider`, `prompt`, `imagePath`, `format`, `targetSize`, and `animationType` [MCPForUnity/Editor/Tools/AssetGen/GenerateModel.cs:60-74](). Returns a `job_id` for asynchronous polling.
*   **`generate_image`**: Triggers 2D image or sprite generation via Fal.ai or OpenRouter, with parameters for `prompt`, `width`, `height`, `transparent`, and `asSprite` [MCPForUnity/Editor/Tools/AssetGen/GenerateImage.cs:61-75]().
*   **`import_model_file`**: A pass-through tool designed for local DCC workflows (such as Blender). It copies a pre-existing local model file into `Assets/`, runs it through the model import pipeline, and returns `{ asset_path, asset_guid }` [Server/src/services/tools/import_model_file.py:19-40]().

**Sources:** [Server/src/services/tools/import_model_file.py:19-40](), [MCPForUnity/Editor/Tools/AssetGen/GenerateModel.cs:60-74](), [MCPForUnity/Editor/Tools/AssetGen/GenerateImage.cs:61-75]().

---

## 7. The Blender-to-Unity Handoff Workflow

The system provides a specialized multi-tool skill (`blender-to-unity`) to bridge external Digital Content Creation tools (Blender via `BlenderMCP`) with Unity (`MCP for Unity`) using the local filesystem as a secure exchange boundary [.claude/skills/blender-to-unity/SKILL.md:6-10]().

### Workflow Execution Diagram
```mermaid
graph TD
    subgraph "Natural Language & Skill Space"
        A["User/AI Assistant"] -- "Triggers blender-to-unity skill" --> B[".claude/skills/blender-to-unity/SKILL.md"]
    end

    subgraph "Blender (Code Entity Space)"
        B -- "Export FBX/GLB" --> C["bpy.ops.export_scene.fbx"]
    end

    subgraph "Filesystem Seam"
        C -- "Write temp file" --> D["Local Temp Directory"]
    end

    subgraph "Unity Editor (Code Entity Space)"
        D -- "import_model_file tool" --> E["import_model_file.py"]
        E -- "Copy and Import" --> F["ModelImportPipeline.ImportInto"]
        F -- "Instantiate & Scale" --> G["execute_code (Normalize Bounds)"]
        G -- "Restore Material Glow" --> H["Material Emission Settings"]
    end
```
**Sources:** [.claude/skills/blender-to-unity/SKILL.md:6-10](), [.claude/skills/blender-to-unity/SKILL.md:32-43](), [.claude/skills/blender-to-unity/SKILL.md:54-97]().

### Handoff Steps
1.  **Format Selection**: Choose GLB if the model requires PBR textures, transparency, or rig animations (leveraging `glTFast`), or FBX for static geometry [.claude/skills/blender-to-unity/SKILL.md:24-31]().
2.  **Export**: Export the scene or selected objects from Blender to a temporary filesystem path using `bpy.ops.export_scene` [.claude/skills/blender-to-unity/SKILL.md:32-43]().
3.  **Import**: Invoke `import_model_file` specifying the `source_path`, `output_folder`, and `animation_type` (e.g., `"generic"` or `"humanoid"` to ensure animation clips are surfaced for rigged FBX files) [.claude/skills/blender-to-unity/SKILL.md:44-53]().
4.  **Deterministic Scale Normalization**: Because Blender FBX exports frequently import at incorrect scales (~100× too large), measure world renderer bounds via C# and adjust `transform.localScale` to match the target meter size [.claude/skills/blender-to-unity/SKILL.md:54-67]().
5.  **Emission Restoration**: Since standard FBX exports drop material emission data, extract emissive nodes from Blender and re-apply `_EmissionColor`, `_EMISSION` keywords, and global illumination flags to imported materials in Unity [.claude/skills/blender-to-unity/SKILL.md:68-97]().

**Sources:** [.claude/skills/blender-to-unity/SKILL.md:1-106]().

---

# Page: Unity Docs and Reflection Tools

# Unity Docs and Reflection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/UnityReflect.cs](MCPForUnity/Editor/Tools/UnityReflect.cs)
- [MCPForUnity/Editor/Tools/UnityReflect.cs.meta](MCPForUnity/Editor/Tools/UnityReflect.cs.meta)
- [Server/src/cli/commands/docs.py](Server/src/cli/commands/docs.py)
- [Server/src/cli/commands/reflect.py](Server/src/cli/commands/reflect.py)
- [Server/src/cli/main.py](Server/src/cli/main.py)
- [Server/src/services/tools/unity_docs.py](Server/src/services/tools/unity_docs.py)
- [Server/tests/test_unity_docs.py](Server/tests/test_unity_docs.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UnityReflectTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UnityReflectTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UnityReflectTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UnityReflectTests.cs.meta)

</details>



The **Unity Docs and Reflection Tools** provide a dual-layered approach for AI assistants to understand the Unity C# API. The `unity_docs` tool acts as a bridge to the official static documentation (ScriptReference and Manual), while the `unity_reflect` tool performs live inspection of the currently loaded assemblies within the Unity Editor [MCPForUnity/Editor/Tools/UnityReflect.cs:16-17](). This combination ensures that the AI can access both high-level usage examples and precise, version-specific API signatures including custom project code.

## unity_docs Tool

The `unity_docs` tool facilitates fetching and parsing Unity's online documentation. It is version-aware, automatically constructing URLs based on the Unity Editor's version to ensure API compatibility [Server/src/services/tools/unity_docs.py:43-70]().

### URL Construction and Versioning
The tool extracts the major and minor version from the full Unity version string (e.g., `"2022.3.45f1"` becomes `"2022.3"`) to build appropriate documentation paths [Server/src/services/tools/unity_docs.py:20-37]().

| Action | URL Pattern | Description |
| :--- | :--- | :--- |
| `get_doc` | `.../ScriptReference/{Class}.{Member}.html` | Fetches specific ScriptReference pages. |
| `get_manual` | `.../Manual/{Page}.html` | Fetches Unity Manual conceptual pages. |
| `get_package_doc` | `.../Packages/{Package}@{Version}/...` | Fetches package-specific documentation. |

### Data Flow: Documentation Fetching
The system uses a custom HTML parser (`_UnityDocParser`) to convert Unity's web documentation into structured JSON data for the AI assistant.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL[""AI requests 'Physics.Raycast' docs""]
    end

    subgraph "Code Entity Space (Python Server)"
        A["unity_docs tool invocation"] --> B["_build_doc_url()"]
        B --> C["_fetch_url_full()"]
        C --> D["_UnityDocParser (HTMLParser)"]
        D --> E["Structured JSON Result"]
    end
    
    subgraph "External"
        C -- "HTTP GET" --> F["docs.unity3d.com"]
        F -- "HTML Response" --> C
    end

    NL --> A
    E --> G["AI Assistant Context"]
```
Sources: [Server/src/services/tools/unity_docs.py:43-102](), [Server/src/services/tools/unity_docs.py:109-200]()

### The HTML Parser (`_UnityDocParser`)
The parser is designed to handle both "Classic" and "Modern" Unity documentation layouts, extracting:
*   **Signatures:** C# method and property declarations [Server/src/services/tools/unity_docs.py:148-168]().
*   **Parameters:** Descriptions and names from table layouts [Server/src/services/tools/unity_docs.py:173-183]().
*   **Examples:** Code snippets wrapped in `codeExampleCS` classes [Server/src/services/tools/unity_docs.py:161-164]().
*   **Description:** The primary conceptual explanation of the API [Server/src/services/tools/unity_docs.py:131]().

Sources: [Server/src/services/tools/unity_docs.py:109-200]()

## unity_reflect Tool

While `unity_docs` provides static information, `unity_reflect` provides live inspection of the Editor's memory. This is critical for discovering:
1.  Custom user scripts and types.
2.  Types in third-party packages.
3.  The exact state of the API in the currently running Unity version.

### Core Actions
The tool is implemented in C# and exposed via the `unity_reflect` tool group [MCPForUnity/Editor/Tools/UnityReflect.cs:16-17]().

| Action | Implementation | Purpose |
| :--- | :--- | :--- |
| `get_type` | `GetTypeInfo(p)` | Returns all members (methods, properties, fields) for a specific class [MCPForUnity/Editor/Tools/UnityReflect.cs:139-190](). |
| `get_member` | `GetMemberInfo(p)` | Provides detailed overloads and parameter info for a specific member [MCPForUnity/Editor/Tools/UnityReflect.cs:123](). |
| `search` | `SearchTypes(p)` | Fuzzy search across all loaded assemblies to find type names [MCPForUnity/Editor/Tools/UnityReflect.cs:125](). |

Sources: [MCPForUnity/Editor/Tools/UnityReflect.cs:101-136](), [MCPForUnity/Editor/Tools/UnityReflect.cs:139-190]()

### Safety and Stability Measures
Reflection in Unity, particularly with generic types or during compilation, can lead to instability. The tool implements several guards:
*   **Compilation Guard:** Reflection is blocked if `EditorStateCache.GetActualIsCompiling()` is true to prevent access to unstable metadata [MCPForUnity/Editor/Tools/UnityReflect.cs:103-104]().
*   **Generic Safety:** Open generic type definitions (e.g., `List<T>`) are handled with minimal reflection to avoid Mono runtime crashes on older Unity versions [MCPForUnity/Editor/Tools/UnityReflect.cs:178-189]().
*   **Cache Management:** The tool maintains an `_assemblyTypeCache` which is invalidated via `AssemblyReloadEvents.afterAssemblyReload` to ensure fresh data after code changes [MCPForUnity/Editor/Tools/UnityReflect.cs:63-76]().

Sources: [MCPForUnity/Editor/Tools/UnityReflect.cs:63-76](), [MCPForUnity/Editor/Tools/UnityReflect.cs:103-104](), [MCPForUnity/Editor/Tools/UnityReflect.cs:178-189]()

### Type Resolution Hierarchy
When a short name (e.g., `"Button"`) is provided, `unity_reflect` attempts to resolve it by checking a prioritized list of standard Unity namespaces (`NamespacePrefixes`) [MCPForUnity/Editor/Tools/UnityReflect.cs:23-41](). If multiple matches are found (e.g., `UnityEngine.UI.Button` vs `UnityEngine.UIElements.Button`), it returns an `ambiguous` status with a list of matches [MCPForUnity/Editor/Tools/UnityReflect.cs:150-163]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL[""AI queries 'Button' class info""]
    end

    subgraph "Code Entity Space (C#)"
        R["UnityReflect.HandleCommand"]
        T["ResolveType(normalizedName)"]
        C["_assemblyTypeCache"]
        M["FindAllTypesByShortName"]
    end

    NL --> R
    R --> M
    M --> C
    C --> T
    T --> RES["JSON: {found: true, full_name: '...'}"]
```
Sources: [MCPForUnity/Editor/Tools/UnityReflect.cs:23-41](), [MCPForUnity/Editor/Tools/UnityReflect.cs:101-136](), [MCPForUnity/Editor/Tools/UnityReflect.cs:150-163]()

## Implementation Details and Trust Hierarchy

### Stdio and HTTP Bridge Integration
Documentation and Reflection requests are routed through the `TransportManager`. If the Editor is undergoing a domain reload (e.g., after a script change), the `StdioBridgeReloadHandler` or `HttpBridgeReloadHandler` ensures the connection is resumed so that the AI can continue inspecting the API once compilation finishes.

Sources: [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:17-36](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:14-49]()

### Trust Hierarchy for API Safety
When evaluating Unity APIs and planning code generation, the agent follows a strict trust hierarchy to balance static documentation knowledge against runtime reflection realities:

1.  **Live Reflection (`unity_reflect`):** Absolute highest priority for project-specific types, third-party packages, and actual compiled signatures in the current editor session.
2.  **Official Documentation (`unity_docs`):** Second priority for understanding standard engine behavior, parameter constraints, and documented usage examples.
3.  **Heuristics & Training Data:** Lowest priority, used only when network and editor inspection are temporarily unavailable.

### Summary Table: Docs vs Reflection
| Feature | `unity_docs` | `unity_reflect` |
| :--- | :--- | :--- |
| **Source** | Official Unity Website | Live Editor Process |
| **Availability** | Requires Internet | Requires Connected Unity Editor |
| **Custom Code** | No | Yes |
| **Usage Examples** | Yes (parsed from HTML) | No |
| **Overload Precision** | High (documented) | Exact (compiled) |
| **Execution** | Server-side (Python) | Client-side (C#) |

Sources:
*   Documentation parsing logic: [Server/src/services/tools/unity_docs.py:109-200]()
*   Reflection command handling: [MCPForUnity/Editor/Tools/UnityReflect.cs:101-136]()
*   Bridge reload handling: [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:43-89]()
*   Type resolution: [MCPForUnity/Editor/Tools/UnityReflect.cs:139-163]()

---

# Page: Workflow Patterns

# Workflow Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/unity-mcp-skill/SKILL.md](.claude/skills/unity-mcp-skill/SKILL.md)
- [.claude/skills/unity-mcp-skill/references/tools-reference.md](.claude/skills/unity-mcp-skill/references/tools-reference.md)
- [.claude/skills/unity-mcp-skill/references/workflows.md](.claude/skills/unity-mcp-skill/references/workflows.md)
- [unity-mcp-skill/SKILL.md](unity-mcp-skill/SKILL.md)
- [unity-mcp-skill/references/tools-reference.md](unity-mcp-skill/references/tools-reference.md)
- [unity-mcp-skill/references/workflows.md](unity-mcp-skill/references/workflows.md)

</details>



## Purpose and Scope

This page describes the fundamental workflow patterns used when automating Unity Editor operations via MCP tools. A workflow pattern is a repeatable sequence of tool calls and resource reads that accomplishes a specific task while ensuring safety, correctness, and efficiency.

Understanding these patterns is essential for:
- Preventing compilation errors and state corruption.
- Achieving optimal performance (10-100x speedups).
- Handling errors gracefully.
- Building reliable automation scripts.

**Specific workflow examples:** For detailed step-by-step procedures covering script development, scene creation, UI Toolkit, and AI asset generation, see the child pages:
- [Resource-First Pattern](#6.1) — Reading state before operations.
- [Script Development Workflow](#6.2) — Creating and validating C# scripts.
- [Scene Creation Workflow](#6.3) — Multi-phase scene generation.
- [UI Toolkit Workflow](#6.4) — UXML/USS-based UI creation.
- [AI Asset Generation Workflow](#6.5) — End-to-end asset generation using `asset_gen` tools.

**Tool reference:** For individual tool parameters and schemas, see [Tools and Resources Reference](#5).

---

## Core Workflow Principles

All MCP for Unity workflows follow four fundamental principles:

### 1. Resource-First Pattern

**Always read relevant resources before executing tools.** Resources provide read-only snapshots of Unity's state and are essential for validating preconditions.

**System Bridge: Natural Language to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt[""Check if the project is ready""]
        UserPrompt2[""What render pipeline is this?""]
    end

    subgraph "Code Entity Space"
        StateResource["mcpforunity://editor/state"]
        InfoResource["mcpforunity://project/info"]
        
        StateResource -.-> EditorState["EditorState.cs"]
        InfoResource -.-> ProjectInfo["ProjectInfo.cs"]
        
        ReadyFlag["ready_for_tools"]
        RPField["renderPipeline"]
    end

    UserPrompt --> StateResource
    UserPrompt2 --> InfoResource
    StateResource --> ReadyFlag
    InfoResource --> RPField
```
Sources: [unity-mcp-skill/SKILL.md:18-28](), [unity-mcp-skill/references/workflows.md:23-55](), [unity-mcp-skill/references/tools-reference.md:28-48]()

**Key resources to check:**
- `mcpforunity://editor/state` — Editor readiness, compilation status, and blocking reasons [unity-mcp-skill/SKILL.md:132-140]().
- `mcpforunity://project/info` — Installed packages (uGUI, UI Toolkit, Input System), render pipeline, and Unity version [unity-mcp-skill/references/tools-reference.md:28-48]().
- `mcpforunity://instances` — List of available Unity Editor instances for routing [unity-mcp-skill/references/workflows.md:38-40]().

---

### 2. Compilation Safety Pattern

Unity requires script compilation before new C# types are usable. Tools like `create_script` and `script_apply_edits` trigger compilation automatically, but the assistant must poll for completion before attempting to attach components.

```mermaid
graph TD
    CreateScript["create_script or script_apply_edits"] --> PollState["Read mcpforunity://editor/state"]
    PollState --> CheckCompiling{"is_compiling == false?"}
    CheckCompiling -->|No| Wait["Wait and Poll again"]
    Wait --> PollState
    CheckCompiling -->|Yes| ReadConsole["read_console(types=['error'])"]
    ReadConsole --> CheckErrors{"Errors present?"}
    CheckErrors -->|Yes| FixErrors["Fix compilation errors"]
    CheckErrors -->|No| AttachComponent["Safe to attach components"]
```
Sources: [unity-mcp-skill/SKILL.md:32-47](), [unity-mcp-skill/references/workflows.md:209-225]()

**Critical:** Calling `refresh_unity` after script tools is redundant as they already trigger imports [unity-mcp-skill/SKILL.md:46-47](). Always check `read_console` to ensure the new code is valid before attempting to use it [unity-mcp-skill/SKILL.md:42-43]().

---

### 3. Batch Execution Pattern

Individual tool calls have overhead due to round-trips. **Use `batch_execute` for multiple operations** to achieve significant performance gains [unity-mcp-skill/SKILL.md:48-52]().

**System Bridge: Execution Flow**
```mermaid
graph LR
    subgraph "Client Space"
        BatchCall["batch_execute(commands=[...])"]
    end

    subgraph "Server Space (Python)"
        FastMCP["FastMCP Server"]
        Registry["PluginHub / Registry"]
    end

    subgraph "Unity Editor Space (C#)"
        Dispatcher["TransportCommandDispatcher.cs"]
        Handler["HandleCommand() in Tool Classes"]
    end

    BatchCall --> FastMCP
    FastMCP --> Registry
    Registry --> Dispatcher
    Dispatcher --> Handler
```
Sources: [unity-mcp-skill/SKILL.md:48-71](), [unity-mcp-skill/references/tools-reference.md:60-77]()

**Batch execution characteristics:**
- **Max size:** 25 commands by default (configurable up to 100) [unity-mcp-skill/SKILL.md:62]().
- **Fail-fast mode:** If `fail_fast=True`, execution stops on the first error [unity-mcp-skill/references/tools-reference.md:71]().
- **Parallel hint:** Advisory only; Unity's main thread usually processes sequentially [unity-mcp-skill/references/tools-reference.md:70]().

---

### 4. Error Recovery Pattern

Unity operations can fail due to compilation state or invalid parameters. **Always verify results and handle errors gracefully.**

| Error Pattern | Cause | Recovery |
|--------------|-------|----------|
| `ready_for_tools: false` | Editor is busy/compiling | Wait for `recommended_retry_after_ms` [unity-mcp-skill/references/workflows.md:32-34]() |
| Compilation Error | Syntax or API mismatch | `read_console` with `include_stacktrace=True` [unity-mcp-skill/SKILL.md:43]() |
| "Multiple instances" | More than one Editor open | Call `set_active_instance` [unity-mcp-skill/references/tools-reference.md:78-86]() |
| Visual mismatch | Scene state different than expected | Use `manage_camera(action="screenshot", include_image=True)` [unity-mcp-skill/SKILL.md:79-80]() |

Sources: [unity-mcp-skill/SKILL.md:132-140](), [unity-mcp-skill/references/workflows.md:24-55]()

---

## Common Workflow Structures

### Multi-Phase Scene Generation
Complex scene generation should be broken into stages with intermediate validation:
1. **Setup:** Create fresh scene with `manage_scene(action="create")` to avoid conflicts with default objects [unity-mcp-skill/references/workflows.md:64-68]().
2. **Environment:** Batch create camera, lights, and static geometry.
3. **Validation:** Use `manage_camera(action="screenshot", include_image=True)` to verify the base layout [unity-mcp-skill/SKILL.md:79-80]().
4. **Logic:** Create scripts, poll `editor_state` until `is_compiling == false`, and check console for errors [unity-mcp-skill/SKILL.md:32-47]().
5. **Wiring:** Use `manage_components(action="set_property")` to wire object references between GameObjects [unity-mcp-skill/references/workflows.md:77-80]().

### Multi-Instance Routing
When multiple Unity projects are open, use `set_active_instance` to target specific editors:
- Discover IDs (e.g., `ProjectName@abc123`) via `mcpforunity://instances` [unity-mcp-skill/references/workflows.md:38-40]().
- Set the session default using `set_active_instance(instance="ProjectName@abc123")` [unity-mcp-skill/references/tools-reference.md:78-86]().

### AI Asset Generation Workflow
Generative workflows for assets use a specific async polling pattern:
1. **Key Setup:** Ensure API keys are in `SecureKeyStore` [unity-mcp-skill/references/tools-reference.md:5.16]().
2. **Trigger:** Start generation with `generate_model`, `generate_image`, or `generate_audio`.
3. **Polling:** Use `get_asset_gen_job` to check status until complete.
4. **Import:** Use `import_model` (Sketchfab) or `import_model_file` (local) to bring the asset into the Unity Project.

---

## Summary of Child Pages

- [Resource-First Pattern](#6.1) — Explains using `mcpforunity://editor/state` and `project/info` to validate capabilities and readiness before executing tools.
- [Script Development Workflow](#6.2) — Details the safe flow for script creation, compilation polling, and component attachment using `create_script` and `validate_script`.
- [Scene Creation Workflow](#6.3) — Demonstrates phased generation using `batch_execute` to optimize performance and `manage_scene` for setup.
- [UI Toolkit Workflow](#6.4) — Covers UXML/USS creation, stylesheet linking, and `UIDocument` setup using the `manage_ui` toolset.
- [AI Asset Generation Workflow](#6.5) — Details end-to-end generative AI asset creation, including provider configuration and async job management.

Sources: [unity-mcp-skill/SKILL.md:1-174](), [unity-mcp-skill/references/workflows.md:1-230](), [unity-mcp-skill/references/tools-reference.md:1-100]()

---

# Page: Resource-First Pattern

# Resource-First Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/unity-mcp-skill/SKILL.md](.claude/skills/unity-mcp-skill/SKILL.md)
- [.claude/skills/unity-mcp-skill/references/tools-reference.md](.claude/skills/unity-mcp-skill/references/tools-reference.md)
- [.claude/skills/unity-mcp-skill/references/workflows.md](.claude/skills/unity-mcp-skill/references/workflows.md)
- [Server/src/services/resources/editor_state.py](Server/src/services/resources/editor_state.py)
- [Server/src/services/tools/batch_execute.py](Server/src/services/tools/batch_execute.py)
- [Server/tests/integration/test_inline_unity_instance.py](Server/tests/integration/test_inline_unity_instance.py)
- [unity-mcp-skill/SKILL.md](unity-mcp-skill/SKILL.md)
- [unity-mcp-skill/references/tools-reference.md](unity-mcp-skill/references/tools-reference.md)
- [unity-mcp-skill/references/workflows.md](unity-mcp-skill/references/workflows.md)

</details>



## Purpose and Scope

The Resource-First Pattern is a mandatory workflow guideline for safe, context-aware Unity Editor operations through the Model Context Protocol (MCP). This pattern requires reading read-only resources (`mcpforunity://` URIs) before executing mutating tools to validate editor state (`ready_for_tools`), detect project capabilities, and gather necessary runtime context. This page details the core principles, key resources, implementation steps, and architectural data flows.

For specific tool usage, see [Tool Categories and Discovery](5.1). For multi-instance routing, see [Multi-Instance Setup](2.4).

Sources: [unity-mcp-skill/SKILL.md:18-28](), [unity-mcp-skill/references/workflows.md:22-55]()

---

## Core Principle

**Read before write.** All MCP resources are read-only snapshots of Unity state, whereas tools are write operations that mutate editor state. The Resource-First Pattern mandates checking relevant resources before tool execution to:

1.  Verify editor readiness via the `ready_for_tools` flag in `EditorStateAdvice` [Server/src/services/resources/editor_state.py:99]().
2.  Detect project capabilities (installed packages, active render pipeline, input handlers) via `mcpforunity://project/info` [unity-mcp-skill/references/tools-reference.md:28-48]().
3.  Validate operation preconditions (object existence, compilation state via `EditorStateCompilation`) [Server/src/services/resources/editor_state.py:50-57]().
4.  Gather context for safe parameter construction (instance IDs, asset paths).

This pattern prevents common failure modes such as executing tools during script compilation, making assumptions about missing packages (e.g., TextMeshPro or UI Toolkit), or using stale object references after a domain reload.

Sources: [unity-mcp-skill/SKILL.md:18-28](), [unity-mcp-skill/references/workflows.md:22-55](), [Server/src/services/resources/editor_state.py:50-103]()

---

## Resource-First Workflow Sequence

The following sequence diagram bridges the AI client's natural language intent with specific code entities, illustrating how resource reads precede tool dispatch.

**Natural Language to Code Entity Bridge**
```mermaid
sequenceDiagram
    participant Client as "AI Client (LLM)"
    participant Server as "Python Server (editor_state.py)"
    participant Unity as "Unity Editor Bridge (C#)"
    
    Note over Client,Unity: "Phase 1: Check Readiness"
    Client->>Server: Read "mcpforunity://editor/state"
    Server->>Unity: get_editor_state()
    Unity-->>Server: EditorStateData (ready_for_tools, is_compiling)
    Server-->>Client: EditorState snapshot
    
    alt ready_for_tools == false
        Note over Client: Wait recommended_retry_after_ms
        Client->>Server: Read "mcpforunity://editor/state" (retry)
        Server->>Unity: get_editor_state()
        Unity-->>Server: EditorStateData (ready_for_tools: true)
        Server-->>Client: EditorState snapshot
    end
    
    Note over Client,Unity: "Phase 2: Gather Context"
    Client->>Server: Read "mcpforunity://project/info"
    Server->>Unity: GetProjectInfo()
    Unity-->>Server: ProjectInfoData (packages, renderPipeline)
    Server-->>Client: Project capabilities
    
    Client->>Server: find_gameobjects("Player")
    Server->>Unity: FindGameObjects()
    Unity-->>Server: GameObjectSearchResult (ids: [12345])
    Server-->>Client: Instance IDs
    
    Note over Client,Unity: "Phase 3: Execute Tool"
    Client->>Server: manage_gameobject(action="modify", target=12345)
    Server->>Unity: TransportCommandDispatcher.Dispatch()
    Unity-->>Server: CommandResult (success: true)
    Server-->>Client: Operation result
    
    Note over Client,Unity: "Phase 4: Verify Result"
    Client->>Server: manage_camera(action="screenshot", include_image=true)
    Server->>Unity: CaptureScreenshot()
    Unity-->>Server: ScreenshotResult (base64Image: "...")
    Server-->>Client: Visual verification
```
Sources: [unity-mcp-skill/SKILL.md:22-28](), [unity-mcp-skill/references/workflows.md:39-52](), [Server/src/services/resources/editor_state.py:37-124](), [Server/src/services/tools/batch_execute.py:37-53]()

---

## Key Resources for Context Gathering

### Editor State Resource

*   **URI:** `mcpforunity://editor/state` [Server/src/services/resources/editor_state.py:10]().
*   **Purpose:** Determines editor readiness before all tool operations. The Python server uses `get_editor_state` to populate advice fields (`EditorStateAdvice`) [Server/src/services/resources/editor_state.py:37]().

**Critical Fields:**

| Field | Type | Decision Point | Citing Code |
| :--- | :--- | :--- | :--- |
| `ready_for_tools` | bool | Only proceed if `true`. | [Server/src/services/resources/editor_state.py:99]() |
| `is_compiling` | bool | Wait if `true`; scripts not usable. | [Server/src/services/resources/editor_state.py:51]() |
| `is_domain_reload_pending` | bool | Wait if `true`; state invalidation imminent. | [Server/src/services/resources/editor_state.py:52]() |
| `blocking_reasons` | string[] | Array of reasons like `"compiling"` or `"running_tests"`. | [Server/src/services/resources/editor_state.py:100]() |
| `recommended_retry_after_ms` | int? | Suggested wait time before retry. | [Server/src/services/resources/editor_state.py:101]() |

Sources: [Server/src/services/resources/editor_state.py:50-123](), [unity-mcp-skill/references/workflows.md:42-56]()

---

### Project Info Resource

*   **URI:** `mcpforunity://project/info` [unity-mcp-skill/references/tools-reference.md:30]().
*   **Purpose:** Detects installed packages and project configuration to avoid assumptions about missing capabilities.

**Critical Fields and Decision Matrix:**

```mermaid
graph TD
    Start["Read mcpforunity://project/info"] --> CheckUIToolkit{"packages.uiToolkit == true?"}
    CheckUIToolkit -->|Yes| UseUIToolkit["Use manage_ui tool"]
    CheckUIToolkit -->|No| CheckUGUI{"packages.ugui == true?"}
    CheckUGUI -->|Yes| UseCanvas["Use batch_execute for uGUI"]
    
    Start --> CheckTMP{"packages.textmeshpro == true?"}
    CheckTMP -->|Yes| UseTMP["Component: TextMeshProUGUI"]
    CheckTMP -->|No| UseLegacyText["Component: UnityEngine.UI.Text"]
```
Sources: [unity-mcp-skill/references/tools-reference.md:28-54]()

---

### Instances Resource

*   **URI:** `mcpforunity://instances` [unity-mcp-skill/references/workflows.md:39]().
*   **Purpose:** Discover available Unity Editor instances and validate routing targets.

**Routing Pattern:**
1.  List instances via `mcpforunity://instances`.
2.  Select target identifier (`ProjectName@abc123`) [unity-mcp-skill/references/tools-reference.md:84]().
3.  Set active instance via `set_active_instance(instance="...")` [unity-mcp-skill/references/tools-reference.md:83]().
4.  The `UnityInstanceMiddleware` intercepts subsequent requests to route them [Server/tests/integration/test_inline_unity_instance.py:4-8]().

Sources: [unity-mcp-skill/references/workflows.md:38-40](), [Server/src/services/resources/editor_state.py:135-176](), [Server/tests/integration/test_inline_unity_instance.py:4-8]()

---

## Five-Step Resource-First Workflow

1.  **Check Editor State:** Read `mcpforunity://editor/state` to verify `ready_for_tools == true` and `is_compiling == false` [unity-mcp-skill/SKILL.md:39-44]().
2.  **Understand Project Capabilities:** Read `mcpforunity://project/info` to identify active render pipelines, input systems, and available UI packages [unity-mcp-skill/references/tools-reference.md:28-48]().
3.  **Find What You Need:** Locate GameObjects and assets using `find_gameobjects` or resource queries prior to mutation [unity-mcp-skill/references/workflows.md:193-195]().
4.  **Take Action with Tools:** Execute tools with constructed parameters. Use `batch_execute` for high-performance grouped operations (up to configured `batch_execute_max_commands`) [Server/src/services/tools/batch_execute.py:62-98]().
5.  **Verify Results:** Inspect console logs (`read_console`) and visual output (`manage_camera(action="screenshot", include_image=True)`) to validate modifications [unity-mcp-skill/SKILL.md:73-99]().

Sources: [unity-mcp-skill/SKILL.md:18-28](), [unity-mcp-skill/references/workflows.md:24-56](), [Server/src/services/tools/batch_execute.py:62-98]()

---

## Implementation Architecture

The Resource-First Pattern is backed by server-side middleware and resource handlers that query the Unity bridge.

**Component Interaction Architecture**
```mermaid
graph LR
    subgraph "AIClientSpace"
        Agent["AI Agent"]
    end

    subgraph "PythonServerSpace"
        Middleware["UnityInstanceMiddleware"]
        EditorStateSvc["editor_state.py"]
        BatchSvc["batch_execute.py"]
        Hub["PluginHub"]
    end

    subgraph "UnityEditorSpace"
        Bridge["UnityBridgeClient"]
        Registry["CommandRegistry"]
    end

    Agent -->|1. Read Resource| EditorStateSvc
    EditorStateSvc -->|get_editor_state| Bridge
    Agent -->|2. Call Tool| Middleware
    Middleware -->|Pop unity_instance| BatchSvc
    BatchSvc -->|Validate Limit| EditorStateSvc
    BatchSvc -->|Dispatch| Bridge
    Bridge -->|Execute| Registry
```
Sources: [Server/src/services/resources/editor_state.py:178-210](), [Server/src/services/tools/batch_execute.py:27-53](), [Server/tests/integration/test_inline_unity_instance.py:4-8]()

---

## Related Workflow Patterns

*   **Script Development Workflow (6.2):** Follows creation/editing followed by polling `is_compiling == false` and console validation [unity-mcp-skill/SKILL.md:32-44]().
*   **Scene Creation Workflow (6.3):** Starts with a clean scene via `manage_scene(action="create")` before phased building [unity-mcp-skill/references/workflows.md:60-75]().
*   **UI Toolkit Workflow (6.4):** Evaluates `packages.uiToolkit` via project info before generating UXML/USS [unity-mcp-skill/references/tools-reference.md:51]().

Sources: [unity-mcp-skill/references/workflows.md:1-20](), [unity-mcp-skill/SKILL.md:32-44]()

---

# Page: Script Development Workflow

# Script Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/Graphics/SkyboxOps.cs](MCPForUnity/Editor/Tools/Graphics/SkyboxOps.cs)
- [MCPForUnity/Editor/Tools/ManageScript.cs](MCPForUnity/Editor/Tools/ManageScript.cs)
- [MCPForUnity/Editor/Tools/RefreshUnity.cs](MCPForUnity/Editor/Tools/RefreshUnity.cs)
- [Server/src/services/resources/custom_tools.py](Server/src/services/resources/custom_tools.py)
- [Server/src/services/tools/execute_custom_tool.py](Server/src/services/tools/execute_custom_tool.py)
- [Server/src/services/tools/find_in_file.py](Server/src/services/tools/find_in_file.py)
- [Server/src/services/tools/manage_script.py](Server/src/services/tools/manage_script.py)
- [Server/src/services/tools/refresh_unity.py](Server/src/services/tools/refresh_unity.py)
- [Server/src/services/tools/script_apply_edits.py](Server/src/services/tools/script_apply_edits.py)
- [Server/src/transport/plugin_registry.py](Server/src/transport/plugin_registry.py)
- [Server/tests/integration/test_plugin_registry_user_isolation.py](Server/tests/integration/test_plugin_registry_user_isolation.py)
- [Server/tests/test_resource_uri_references.py](Server/tests/test_resource_uri_references.py)
- [Server/tests/test_tool_annotations.py](Server/tests/test_tool_annotations.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs)
- [website/docs/reference/tools/core/manage_script.md](website/docs/reference/tools/core/manage_script.md)
- [website/docs/reference/tools/core/refresh_unity.md](website/docs/reference/tools/core/refresh_unity.md)
- [website/docs/reference/tools/core/script_apply_edits.md](website/docs/reference/tools/core/script_apply_edits.md)

</details>



## Purpose and Scope

This page details the end-to-end workflow for developing C# scripts in Unity through Model Context Protocol (MCP) tools. It explains the create → refresh_unity → validate → attach component lifecycle, emphasizing compilation safety requirements, asset database synchronization, and domain reload handling. For individual tool references, see [Script Management (5.4)](); for C# parsing implementation, see [C# Parsing and Editing (10.6)]().

Sources: [MCPForUnity/Editor/Tools/ManageScript.cs:26-55](), [Server/src/services/tools/refresh_unity.py:34-135]()

---

## The Fundamental Workflow Pattern

All script development operations follow a strict four-phase pattern to ensure Unity compiles scripts before they are utilized by other tools. While tools like `manage_script` (action: `create`) and `script_apply_edits` trigger `AssetDatabase.ImportAsset` and `CompilationPipeline.RequestScriptCompilation` automatically, the client must verify readiness before attempting to attach components or reference new types.

```
CREATE/EDIT → POLL/WAIT → VALIDATE → ATTACH/USE
```

This pattern is **mandatory** because Unity's `GameObject.AddComponent` cannot resolve types that have not yet been compiled into an assembly. Attempting to attach a script immediately after creation without waiting for compilation will result in a "type not found" error.

Sources: [MCPForUnity/Editor/Tools/ManageScript.cs:123-177](), [MCPForUnity/Editor/Tools/RefreshUnity.cs:60-64]()

---

## Workflow Overview Diagram

This diagram bridges the **Natural Language Space** (User intent) to the **Code Entity Space** (System implementation).

```mermaid
graph TB
    subgraph "Phase 1: Creation/Modification"
        UserIntent["User: 'Create Player script'"]
        ManageScriptTool["ManageScript.HandleCommand()"]
        FileWrite["File.WriteAllText()<br/>with atomic swap"]
    end
    
    subgraph "Phase 2: Compilation & Readiness"
        AutoTrigger["CompilationPipeline<br/>.RequestScriptCompilation()"]
        EditorState["mcpforunity://editor/state<br/>(advice.ready_for_tools)"]
        WaitReady["refresh_unity.wait_for_editor_ready()"]
    end
    
    subgraph "Phase 3: Validation"
        ReadConsole["read_console<br/>action='get'"]
        CheckErrors{"Errors in<br/>Console?"}
    end
    
    subgraph "Phase 4: Attachment"
        ManageGO["manage_gameobject<br/>action='modify'"]
        CompAdd["components_to_add"]
        ScriptUsable["Script attached to<br/>GameObject"]
    end
    
    UserIntent --> ManageScriptTool
    ManageScriptTool --> FileWrite
    FileWrite --> AutoTrigger
    
    AutoTrigger --> EditorState
    EditorState --> WaitReady
    
    WaitReady --> ReadConsole
    ReadConsole --> CheckErrors
    
    CheckErrors -->|No errors| ManageGO
    CheckErrors -->|Errors found| FixErrors["Fix syntax errors<br/>repeat Phase 1"]
    
    ManageGO --> CompAdd
    CompAdd --> ScriptUsable
    
    FixErrors --> ManageScriptTool
```

Sources: [MCPForUnity/Editor/Tools/ManageScript.cs:123-177](), [Server/src/services/tools/refresh_unity.py:34-61](), [MCPForUnity/Editor/Tools/RefreshUnity.cs:112-124]()

---

## Script Creation and Modification

### Creation Flow
When creating a script, `ManageScript.HandleCommand` ensures the target directory is within `Assets/` using `TryResolveUnderAssets` [MCPForUnity/Editor/Tools/ManageScript.cs:60-120](). The system performs a delimiter balance check before writing to disk to prevent corrupting the project's compilation state [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:40-65]().

### Structured Edits (`script_apply_edits`)
The `script_apply_edits` tool is the preferred method for modifying existing code. It uses a single-pass lexer `_iter_csharp_tokens` [Server/src/services/tools/script_apply_edits.py:17-33]() to handle comments, strings, and interpolation while tracking brace depth.

**Supported Operations:**
*   `replace_method`: Swaps a whole method body identified by `methodName` [website/docs/reference/tools/core/script_apply_edits.md:23-28]().
*   `insert_method`: Adds a new method at `position` (`start`, `end`, `before`, `after`) [website/docs/reference/tools/core/script_apply_edits.md:23-28]().
*   `anchor_insert`: Uses a regex `anchor` to find a location for insertion [website/docs/reference/tools/core/script_apply_edits.md:23-29]().

### Modification Pipeline

```mermaid
graph LR
    subgraph "Python Server"
        SendMut["send_mutation()"]
        VerifySHA["verify_edit_by_sha()"]
    end
    
    subgraph "Unity ManageScript.cs"
        Lexer["_iter_csharp_tokens()"]
        Apply["ApplyTextEdits()"]
        Sync["AssetDatabase.Refresh()"]
    end
    
    SendMut --> Lexer
    Lexer --> Apply
    Apply --> Sync
    Sync --> VerifySHA
```

Sources: [Server/src/services/tools/refresh_unity.py:92-135](), [Server/src/services/tools/script_apply_edits.py:17-33]()

---

## Validation and Compilation Safety

### Validation Levels
The script validation architecture supports multiple tiers of verification [MCPForUnity/Editor/Tools/ManageScript.cs:14-53]():
1.  **Basic**: Brace balance check via delimiter inspection [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:40-65]().
2.  **Standard**: Basic check plus duplicate method signature detection [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:142-161]().
3.  **Comprehensive**: Requires the `USE_ROSLYN` define; uses `Microsoft.CodeAnalysis` for full semantic validation [MCPForUnity/Editor/Tools/ManageScript.cs:14-53]().

### The `refresh_unity` Tool
This tool synchronizes the `AssetDatabase` and manages the transition between idle and compiling states [MCPForUnity/Editor/Tools/RefreshUnity.cs:16-25]().
*   **Mode**: `if_dirty` (default) or `force` [MCPForUnity/Editor/Tools/RefreshUnity.cs:23-27]().
*   **Wait for Ready**: If `wait_for_ready` is true, the tool polls `EditorStateCache` until the editor is no longer compiling or importing assets [MCPForUnity/Editor/Tools/RefreshUnity.cs:127-169]().

### Handling Domain Reloads
Because script changes trigger domain reloads, the Python server uses `send_mutation` to handle potential connection losses. It waits for the editor to become ready via `wait_for_editor_ready` and verifies the edit by comparing the file's SHA-256 hash [Server/src/services/tools/refresh_unity.py:34-61, 138-165]().

Sources: [MCPForUnity/Editor/Tools/ManageScript.cs:14-53](), [MCPForUnity/Editor/Tools/RefreshUnity.cs:16-169](), [Server/src/services/tools/refresh_unity.py:34-165]()

---

## Key Component Reference

| Entity | Location | Description |
| :--- | :--- | :--- |
| `ManageScript` | [MCPForUnity/Editor/Tools/ManageScript.cs:53]() | Primary C# class for script CRUD operations. |
| `RefreshUnity` | [MCPForUnity/Editor/Tools/RefreshUnity.cs:16]() | Unity-side handler for database refreshes and compilation requests. |
| `wait_for_editor_ready` | [Server/src/services/tools/refresh_unity.py:34]() | Python helper that polls the `editor_state` resource. |
| `_iter_csharp_tokens` | [Server/src/services/tools/script_apply_edits.py:17]() | Lexer used to safely identify code boundaries for structured edits. |
| `send_mutation` | [Server/src/services/tools/refresh_unity.py:92]() | Mutation helper handling reload recovery and disconnection verification. |

Sources: [MCPForUnity/Editor/Tools/ManageScript.cs](), [MCPForUnity/Editor/Tools/RefreshUnity.cs](), [Server/src/services/tools/refresh_unity.py](), [Server/src/services/tools/script_apply_edits.py]()

---

# Page: Scene Creation Workflow

# Scene Creation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Resources/Project/ProjectInfo.cs](MCPForUnity/Editor/Resources/Project/ProjectInfo.cs)
- [MCPForUnity/Editor/Tools/BatchExecute.cs](MCPForUnity/Editor/Tools/BatchExecute.cs)
- [MCPForUnity/Editor/Tools/BatchExecute.cs.meta](MCPForUnity/Editor/Tools/BatchExecute.cs.meta)
- [MCPForUnity/Editor/Tools/GameObjects/GameObjectCreate.cs](MCPForUnity/Editor/Tools/GameObjects/GameObjectCreate.cs)
- [MCPForUnity/Editor/Tools/ManageScene.cs](MCPForUnity/Editor/Tools/ManageScene.cs)
- [MCPForUnity/Editor/Tools/ManageUI.cs](MCPForUnity/Editor/Tools/ManageUI.cs)
- [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs](MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs)
- [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs](MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs)
- [Server/src/cli/commands/scene.py](Server/src/cli/commands/scene.py)
- [Server/src/services/tools/manage_scene.py](Server/src/services/tools/manage_scene.py)
- [Server/tests/test_manage_scene.py](Server/tests/test_manage_scene.py)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/UnityEventTestComponent.cs](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/UnityEventTestComponent.cs)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/UnityEventTestComponent.cs.meta](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/UnityEventTestComponent.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/BatchExecuteKeyPreservationTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentOpsUnityEventTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentOpsUnityEventTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentOpsUnityEventTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentOpsUnityEventTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneMultiSceneTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneMultiSceneTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs.meta)

</details>



## Purpose and Scope

This page demonstrates the multi-phase scene generation workflow using `batch_execute` for efficient creation of Unity scenes. It covers environment setup, GameObject creation, material application, and component wiring in a structured sequence that avoids naming conflicts and dependency issues.

For script creation and compilation workflows, see [6.2 Script Development Workflow](). For UI-specific scene setup, see [6.4 UI Toolkit Workflow]().

Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:16-18](), [Server/src/services/tools/manage_scene.py:14-22]()

---

## Multi-Phase Scene Generation Strategy

Scene creation follows a phased execution plan to avoid conflicts with Unity's default scene objects and ensure proper dependency ordering.

### Why Phases Matter

**Fresh Scene Creation**: Always start with `manage_scene(action="create")` [Server/src/services/tools/manage_scene.py:30-31]() to replace the current scene entirely. This prevents "already exists" errors when the execution plan tries to create its own environment components like a Camera or Light.

**Dependency Ordering**: Materials must exist before assignment, GameObjects must exist before component wiring, and scripts must compile before attachment.

**Batch Efficiency**: Group operations within each phase using `batch_execute` [MCPForUnity/Editor/Tools/BatchExecute.cs:16-18]() for performance improvement over sequential calls. The tool enforces a configurable limit (default 25, hard max 100) to prevent editor freezes [MCPForUnity/Editor/Tools/BatchExecute.cs:19-23]().

### Execution Flow Diagram

Title: Scene Generation Pipeline
```mermaid
graph TD
    Start["StartSceneGeneration"]
    Phase0["Phase0FreshScene:manage_scene(action='create')"]
    Phase1["Phase1Environment:Camera+Lights"]
    Phase2["Phase2GameObjects:Primitives+Hierarchy"]
    Phase3["Phase3Materials:Create+Assign"]
    Phase4["Phase4Components:Add+Configure+Wire"]
    Verify["VerifyScreenshot:manage_scene(action='screenshot')"]
    Save["SaveScene:manage_scene(action='save')"]
    
    Start --> Phase0
    Phase0 --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Verify
    Verify --> Save
    
    Phase1 -.->|"BatchExecute.HandleCommand()"| B1["Commands[0-N]"]
    Phase2 -.->|"BatchExecute.HandleCommand()"| B2["Commands[0-N]"]
    Phase3 -.->|"BatchExecute.HandleCommand()"| B3["Commands[0-N]"]
    Phase4 -.->|"BatchExecute.HandleCommand()"| B4["Commands[0-N]"]
```
Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:12-23](), [Server/src/services/tools/manage_scene.py:28-43](), [MCPForUnity/Editor/Tools/ManageScene.cs:18-20]()

---

## Phase 0: Fresh Scene Creation

Create an empty scene to avoid conflicts with default objects.

```python
# Replace current scene entirely
manage_scene(action="create", name="GeneratedScene", path="Assets/Scenes/GeneratedScene.unity")
```

**Effect**: Removes all default Camera/Light objects that would conflict with Phase 1. The `ManageScene` tool handles this via `EditorSceneManager.NewScene` logic [MCPForUnity/Editor/Tools/ManageScene.cs:18-20]().

Sources: [Server/src/services/tools/manage_scene.py:28-46](), [MCPForUnity/Editor/Tools/ManageScene.cs:18-20]()

---

## Phase 1: Environment Setup

Create foundational scene elements (camera, lights) using `batch_execute`.

### Environment Batch Example

```python
batch_execute(
    commands=[
        # Main camera
        {"tool": "manage_gameobject", "params": {
            "action": "create",
            "name": "MainCamera",
            "position": [0, 5, -10],
            "rotation": [30, 0, 0],
            "components_to_add": ["Camera"]
        }},
        
        # Directional light
        {"tool": "manage_gameobject", "params": {
            "action": "create",
            "name": "DirectionalLight",
            "rotation": [50, 330, 0]
        }},
        
        # Add Light component and configure
        {"tool": "manage_components", "params": {
            "action": "add",
            "target": "DirectionalLight",
            "component_type": "Light"
        }}
    ],
    failFast=True  # Stop if environment setup fails
)
```

### Code Entity Mapping

Title: Environment Tool Dispatch Flow
```mermaid
graph TB
    subgraph PythonLayer["Python Layer (FastMCP)"]
        BatchExecutePython["BatchExecute"]
        ManageScenePy["manage_scene()"]
    end
    
    subgraph UnityTransportDispatcher["Unity Transport Dispatcher"]
        Dispatcher["TransportCommandDispatcher"]
        PendingCmd["PendingCommand Queue"]
    end
    
    subgraph UnityCodeHandlers["Unity C# Handlers"]
        ManageSceneCS["ManageScene"]
        BatchExecuteCS["BatchExecute"]
        CommandRegistry["CommandRegistry"]
    end
    
    BatchExecutePython --> Dispatcher
    ManageScenePy --> Dispatcher
    
    Dispatcher -->|"QueueTask"| PendingCmd
    PendingCmd -->|"ExecuteMainThread"| BatchExecuteCS
    BatchExecuteCS -->|"InvokeSubCommands"| CommandRegistry
    CommandRegistry --> ManageSceneCS
```
Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:34-60](), [MCPForUnity/Editor/Tools/ManageScene.cs:18-20](), [Server/src/services/tools/manage_scene.py:149-150]()

---

## Phase 2: GameObject Creation

Create scene geometry using primitives or assets.

### Primitive GameObjects Batch

```python
batch_execute(
    commands=[
        # Ground plane
        {"tool": "manage_gameobject", "params": {
            "action": "create",
            "name": "Ground",
            "primitive_type": "Plane",
            "position": [0, 0, 0],
            "scale": [10, 1, 10]
        }},
        
        # Grid of obstacles (5x5)
        *[
            {"tool": "manage_gameobject", "params": {
                "action": "create",
                "name": f"Obstacle_{x}_{z}",
                "primitive_type": "Cube",
                "position": [x * 2, 0.5, z * 2]
            }}
            for x in range(5) for z in range(5)
        ]
    ],
    parallel=True  # Requested, but executes sequentially for safety
)
```

**Batch Size Limit**: The server and editor enforce limits to prevent extreme freezes. `BatchExecute.GetMaxCommandsPerBatch()` clamps the value between 1 and 100 [MCPForUnity/Editor/Tools/BatchExecute.cs:28-32]().

Sources: [MCPForUnity/Editor/Tools/BatchExecute.cs:28-61](), [Server/src/services/tools/manage_scene.py:34-34]()

---

## Phase 3: Material Creation and Assignment

Create materials and assign to renderers.

### Material Resource Lifecycle
Title: Material Management Flow
```mermaid
graph LR
    CreateMat["manage_material:action=create"]
    SetProps["manage_material:action=set_property"]
    AssignToRenderer["manage_material:action=assign"]
    
    ManageMatCS["ManageMaterial"]
    MaterialOps["MaterialOps"]
    
    CreateMat --> ManageMatCS
    SetProps --> ManageMatCS
    AssignToRenderer --> ManageMatCS
    
    ManageMatCS --> MaterialOps
```
Sources: [Server/src/services/tools/manage_scene.py:21-21](), [MCPForUnity/Editor/Tools/ManageScene.cs:1-12]()

---

## Phase 4: Component Configuration and Wiring

Add components, set properties, and wire cross-references between GameObjects.

### Component Resolution
The system resolves GameObject references by name, path, or instance ID [Server/src/services/tools/manage_scene.py:49-53]().

**Supported Reference Formats**:
- `{"name": "Player"}` — Scene GameObject by name.
- `{"instanceID": 12345}` — Direct instance ID.
- `{"path": "Assets/Prefabs/Player.prefab"}` — Asset path.

### UI Integration
For scenes involving UI Toolkit, the `manage_ui` tool is used to create `.uxml` and `.uss` files and attach `UIDocument` components [MCPForUnity/Editor/Tools/ManageUI.cs:63-73]().

```python
# Create and attach UI
batch_execute(commands=[
    {"tool": "manage_ui", "params": {
        "action": "create", 
        "path": "Assets/UI/HUD.uxml", 
        "contents": "<ui:UXML xmlns:ui='UnityEngine.UIElements'><ui:Label text='Score: 0'/></ui:UXML>"
    }},
    {"tool": "manage_ui", "params": {
        "action": "attach_ui_document", 
        "target": "Canvas", 
        "path": "Assets/UI/HUD.uxml"
    }}
])
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:63-73](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs:68-91]()

---

## Physics and Simulation

When configuring physics, `UnityPhysicsCompat` handles differences between Unity versions, such as `autoSyncTransforms` or `simulationMode` [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:22-35]().

### Physics Configuration Pattern

```python
# Configure global physics settings
manage_physics(
    action="set_settings",
    properties={
        "gravity": [0, -9.81, 0],
        "simulationMode": "FixedUpdate"
    }
)
```

Sources: [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:22-35](), [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:184-190]()

---

## Verification and Persistence

### Visual Verification
Use `manage_scene(action="screenshot")` to verify results. This utilizes `ScreenshotUtility` to capture frames, supporting both Game View and Scene View captures [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs:45-83]().

```python
# Multi-angle capture
manage_scene(
    action="screenshot",
    batch="orbit",
    view_target="Player",
    orbit_angles=8,
    include_image=True
)
```

### Scene Persistence
Finally, save the scene to disk to ensure all `batch_execute` operations are committed.

```python
manage_scene(action="save", path="Assets/Scenes/FinalLevel.unity")
```

Sources: [MCPForUnity/Editor/Tools/ManageScene.cs:30-46](), [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs:73-83](), [Server/src/cli/commands/scene.py:132-157]()

---

# Page: UI Toolkit Workflow

# UI Toolkit Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Resources/Project/ProjectInfo.cs](MCPForUnity/Editor/Resources/Project/ProjectInfo.cs)
- [MCPForUnity/Editor/Tools/ManageScene.cs](MCPForUnity/Editor/Tools/ManageScene.cs)
- [MCPForUnity/Editor/Tools/ManageUI.cs](MCPForUnity/Editor/Tools/ManageUI.cs)
- [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs](MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs)
- [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs](MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs)
- [Server/src/cli/commands/scene.py](Server/src/cli/commands/scene.py)
- [Server/src/services/tools/manage_scene.py](Server/src/services/tools/manage_scene.py)
- [Server/tests/test_manage_scene.py](Server/tests/test_manage_scene.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneMultiSceneTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneMultiSceneTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs.meta)

</details>



This page documents the workflow patterns for creating and managing Unity UI Toolkit interfaces using MCP for Unity. UI Toolkit is Unity's modern UI system that uses a web-like approach with UXML (structure) and USS (styling).

**Scope:** This page covers UI Toolkit workflows specifically. For Canvas-based uGUI workflows, see workflows in general documentation. For the complete `manage_ui` tool reference, see [5.8](). For project capability detection, see [6.1]().

## UI Toolkit vs uGUI Decision

UI Toolkit is the preferred UI system for Unity 2021.3+ and uses a declarative, web-like workflow. Before starting any UI work, read `mcpforunity://project/info` to detect available packages:

| Project Info Field | Value | Recommended Approach |
|-------------------|-------|---------------------|
| `packages.uiToolkit` | `true` (always for 2021.3+) | Use `manage_ui` tool for UXML/USS workflows |
| `packages.ugui` | `true` | Use `batch_execute` with `manage_gameobject` + `manage_components` for Canvas |
| `packages.textmeshpro` | `true` | Use TextMeshPro components for text |

Sources: [unity-mcp-skill/references/workflows.md:569-609](), [unity-mcp-skill/references/tools-reference.md:44-51](), [MCPForUnity/Editor/Resources/Project/ProjectInfo.cs:1-50]()

## Core Workflow Architecture

The UI Toolkit workflow bridges high-level MCP tool calls to Unity's internal asset and component systems.

**UI Workflow Data Flow**
```mermaid
graph TB
    subgraph "Python MCP Server"
        ManageUITool["manage_ui tool<br/>manage_ui.py"]
        Actions["Actions:<br/>create, read, update<br/>attach_ui_document<br/>link_stylesheet<br/>get_visual_tree<br/>render_ui"]
    end
    
    subgraph "Unity C# Handlers"
        ManageUICS["ManageUI.cs<br/>HandleCommand"]
        FileOps["File Operations:<br/>Create/Read/Update<br/>.uxml/.uss"]
        UIDocAttach["UIDocument Component<br/>Attachment"]
        PanelSettings["PanelSettings Asset<br/>Creation/Config"]
    end
    
    subgraph "Unity Runtime"
        UXML["UXML VisualTreeAsset<br/>Assets/UI/*.uxml"]
        USS["USS StyleSheet<br/>Assets/UI/*.uss"]
        GameObject["GameObject<br/>with UIDocument"]
        VisualTree["Runtime VisualElement Tree<br/>rootVisualElement"]
        Panel["PanelSettings Asset<br/>Screen scaling config"]
    end
    
    ManageUITool --> ManageUICS
    Actions --> ManageUICS
    
    ManageUICS --> FileOps
    ManageUICS --> UIDocAttach
    ManageUICS --> PanelSettings
    
    FileOps --> UXML
    FileOps --> USS
    UIDocAttach --> GameObject
    
    GameObject --> VisualTree
    UXML --> VisualTree
    USS --> VisualTree
    GameObject --> Panel
    Panel --> VisualTree
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:48-110](), [Server/src/services/tools/manage_scene.py:28-83]()

## Complete UI Toolkit Workflow

### Step 1: Detect UI Capabilities

Before creating UI, verify that UI Toolkit is available via the `mcpforunity://project/info` resource.

```python
# Read project capabilities
project_info = read_resource("mcpforunity://project/info")
has_ui_toolkit = project_info["packages"]["uiToolkit"]  # Always true for 2021.3+
```

Sources: [unity-mcp-skill/references/workflows.md:578-595](), [unity-mcp-skill/references/tools-reference.md:26-50]()

### Step 2: Create UXML Document (Structure)

UXML defines the UI structure. The `ManageUI` class ensures that files are written with UTF-8 (no BOM) encoding to maintain compatibility with Unity 6 [MCPForUnity/Editor/Tools/ManageUI.cs:24-25]().

```python
manage_ui(
    action="create",
    path="Assets/UI/MainMenu.uxml",
    contents='''<ui:UXML xmlns:ui="UnityEngine.UIElements" xmlns:uie="UnityEditor.UIElements">
    <ui:Style src="Assets/UI/MainMenu.uss" />
    <ui:VisualElement name="root" class="root-container">
        <ui:Label text="My Game" class="title" />
        <ui:Button text="Play" name="play-btn" class="menu-button" />
    </ui:VisualElement>
</ui:UXML>'''
)
```

**Critical:** The implementation automatically calls `EnsureEditorExtensionMode` [MCPForUnity/Editor/Tools/ManageUI.cs:184-185]() and validates UXML content before writing [MCPForUnity/Editor/Tools/ManageUI.cs:179-183]().

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:138-205](), [unity-mcp-skill/references/workflows.md:616-631](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs:68-91]()

### Step 3: Create USS Stylesheet (Styling)

USS defines visual styling. The `ManageUI.ValidatePath` helper restricts file extensions to `.uxml` or `.uss` [MCPForUnity/Editor/Tools/ManageUI.cs:112-136]().

```python
manage_ui(
    action="create",
    path="Assets/UI/MainMenu.uss",
    contents='''.root-container {
    flex-grow: 1;
    justify-content: center;
    background-color: rgba(0, 0, 0, 0.8);
}'''
)
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:138-205](), [unity-mcp-skill/references/workflows.md:633-661](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs:94-107]()

### Step 4: Link Stylesheet to UXML

The `link_stylesheet` action modifies the UXML file to include a style reference [MCPForUnity/Editor/Tools/ManageUI.cs:87-88]().

```python
manage_ui(
    action="link_stylesheet",
    uxml_path="Assets/UI/MainMenu.uxml",
    uss_path="Assets/UI/MainMenu.uss"
)
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:87-88]()

### Step 5: Create PanelSettings Asset

`PanelSettings` controls screen scaling. The `manage_ui` tool provides `create_panel_settings` and `update_panel_settings` actions [MCPForUnity/Editor/Tools/ManageUI.cs:75-79]().

```python
manage_ui(
    action="create_panel_settings",
    path="Assets/UI/GamePanelSettings.asset",
    settings={
        "scaleMode": "ScaleWithScreenSize",
        "referenceResolution": {"width": 1920, "height": 1080}
    }
)
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:75-79](), [unity-mcp-skill/references/workflows.md:690-707]()

### Step 6: Attach UIDocument Component

The `attach_ui_document` action automates finding the target GameObject and setting the `VisualTreeAsset` and `PanelSettings` [MCPForUnity/Editor/Tools/ManageUI.cs:72-73]().

**UIDocument Component Flow**
```mermaid
graph LR
    ManageUI["ManageUI.cs<br/>HandleCommand('attach_ui_document')"]
    FindGO["GameObject.Find<br/>(via resolver)"]
    AddComponent["AddComponent&lt;UIDocument&gt;"]
    SetProps["Set Properties:<br/>visualTreeAsset, panelSettings"]
    
    ManageUI --> FindGO
    FindGO --> AddComponent
    AddComponent --> SetProps
    
    SetProps --> SourceAsset["visualTreeAsset property<br/>VisualTreeAsset reference"]
    SetProps --> PanelRef["panelSettings property<br/>PanelSettings reference"]
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:72-73](), [unity-mcp-skill/references/workflows.md:663-670]()

### Step 7: Inspect Visual Tree

Verify the runtime hierarchy using `get_visual_tree` [MCPForUnity/Editor/Tools/ManageUI.cs:81-82]().

```python
result = manage_ui(
    action="get_visual_tree",
    target="UIRoot"
)
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:81-82](), [unity-mcp-skill/references/workflows.md:672-674]()

## Runtime Modification Workflow

### Modify Visual Elements

Use `modify_visual_element` to change live UI properties like text or CSS classes [MCPForUnity/Editor/Tools/ManageUI.cs:99-100]().

```python
manage_ui(
    action="modify_visual_element",
    target="UIRoot",
    element_name="play-btn",
    text="Start Game",
    add_class="highlighted"
)
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:99-100]()

### Visual Validation

The `render_ui` action allows capturing the UI state [MCPForUnity/Editor/Tools/ManageUI.cs:84-85](). It uses `RenderTexture` management to clean up resources during domain reloads or editor quitting [MCPForUnity/Editor/Tools/ManageUI.cs:33-46]().

**Render UI Flow (Play Mode)**
```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as Python Server
    participant Unity as ManageUI.cs
    
    Client->>Server: manage_ui(render_ui)
    Server->>Unity: HandleCommand("render_ui")
    Unity->>Unity: Create/Get RenderTexture
    Unity-->>Server: {"success": true, "image": "base64..."}
    Server-->>Client: Base64 PNG data
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:33-46](), [MCPForUnity/Editor/Tools/ManageUI.cs:84-85](), [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs:90-167]()

## Property Setting Strategies

When assigning assets to `UIDocument` properties, the system uses internal resolution logic to find assets by path or instance ID [MCPForUnity/Editor/Tools/ManageUI.cs:121-122]().

**Asset Reference Resolution**
```mermaid
graph TB
    SetProperty["ManageUI.cs<br/>attach_ui_document"]
    
    Resolve["Object Resolution"]
    
    InstanceID["instanceID format<br/>{instanceID: 12345}"]
    GUID["GUID format<br/>{guid: 'abc123...'}"]
    Path["Path format<br/>{path: 'Assets/UI/Menu.uxml'}"]
    
    LoadAsset["AssetDatabase.LoadAssetAtPath"]
    
    Assign["UIDocument.visualTreeAsset = asset"]
    
    SetProperty --> Resolve
    Resolve --> InstanceID
    Resolve --> GUID
    Resolve --> Path
    
    GUID --> LoadAsset
    Path --> LoadAsset
    
    LoadAsset --> Assign
    InstanceID --> Assign
```

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:121-122](), [MCPForUnity/Editor/Tools/ManageUI.cs:72-73]()

## Common Patterns and Best Practices

1.  **UTF-8 Compatibility**: The system enforces UTF-8 without BOM to ensure Unity 6 UI Builder can open generated files [MCPForUnity/Editor/Tools/ManageUI.cs:25]().
2.  **Namespace Prefixes**: Always use `ui:` namespace prefixes (e.g., `<ui:VisualElement>`) for UXML compatibility [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs:71]().
3.  **Cleanup**: The `ManageUI` static constructor registers cleanup for `RenderTextures` to prevent memory leaks during assembly reloads [MCPForUnity/Editor/Tools/ManageUI.cs:27-31]().
4.  **Batching**: Use `batch_execute` to create UXML, USS, and attach them to a GameObject in a single round-trip [unity-mcp-skill/SKILL.md:42-54]().

Sources: [MCPForUnity/Editor/Tools/ManageUI.cs:24-46](), [unity-mcp-skill/SKILL.md:42-54](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs:71]()

---

# Page: AI Asset Generation Workflow

# AI Asset Generation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/blender-to-unity/SKILL.md](.claude/skills/blender-to-unity/SKILL.md)
- [.claude/skills/blender-to-unity/manual-verify.md](.claude/skills/blender-to-unity/manual-verify.md)
- [.claude/skills/blender-to-unity/references/bridge-fidelity.md](.claude/skills/blender-to-unity/references/bridge-fidelity.md)
- [MCPForUnity/Editor/Helpers/AssetGenPrefs.cs](MCPForUnity/Editor/Helpers/AssetGenPrefs.cs)
- [MCPForUnity/Editor/Helpers/AssetGenPrefs.cs.meta](MCPForUnity/Editor/Helpers/AssetGenPrefs.cs.meta)
- [MCPForUnity/Editor/Services/AssetGen/AssetGenModelCatalog.cs.meta](MCPForUnity/Editor/Services/AssetGen/AssetGenModelCatalog.cs.meta)
- [MCPForUnity/Editor/Tools/AssetGen/GenerateAudio.cs.meta](MCPForUnity/Editor/Tools/AssetGen/GenerateAudio.cs.meta)
- [Server/src/cli/commands/asset_gen.py](Server/src/cli/commands/asset_gen.py)
- [Server/src/services/tools/import_model_file.py](Server/src/services/tools/import_model_file.py)
- [Server/tests/test_asset_gen_import_file.py](Server/tests/test_asset_gen_import_file.py)
- [Server/tests/test_asset_gen_scaffold.py](Server/tests/test_asset_gen_scaffold.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenPrefsTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenPrefsTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenPrefsTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenPrefsTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/ModelImportPipelineTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/ModelImportPipelineTests.cs)
- [docs/asset-gen-manual-verification.md](docs/asset-gen-manual-verification.md)
- [website/docs/reference/tools/asset_gen/import_model_file.md](website/docs/reference/tools/asset_gen/import_model_file.md)

</details>



The AI Asset Generation system provides a bridge between AI generation services and the Unity Editor, enabling the creation and import of 3D models, 2D images, and audio assets directly into the project through natural language prompts or source files. The system is designed with a "thin pass-through" philosophy: the Python MCP server merely routes requests, while the Unity Editor handles API key security, network transport, and the complex asset import pipeline [Server/src/services/tools/import_model_file.py:1-7]().

## System Architecture

The workflow utilizes an asynchronous job pattern to handle long-running AI generation tasks. This prevents the Unity Editor from locking up during network operations and allows the AI client to poll for status.

### Data Flow and Code Entities

The following diagram maps the Natural Language intent to the specific C# and Python entities responsible for processing the generation request.

**Intent to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Generate a low-poly tree'"]
    end

    subgraph "Python Server (FastMCP)"
        B["generate_model tool"]
        C["send_with_unity_instance"]
    end

    subgraph "Unity Editor (C#)"
        D["GenerateModel.HandleCommand"]
        E["AssetGenJobManager.StartModelGeneration"]
        F["IModelProviderAdapter (e.g., TripoAdapter)"]
        G["AssetGenJobManager.Runner (Async State Machine)"]
        H["ModelImportPipeline"]
    end

    A --> B
    B --> C
    C -- "JSON-RPC" --> D
    D --> E
    E --> F
    E --> G
    G --> H
```
Sources: [Server/src/services/tools/import_model_file.py:41-72](), [Server/src/cli/commands/asset_gen.py:68-86]()

## Provider Key Setup (SecureKeyStore)

To protect sensitive credentials, API keys for providers (e.g., fal.ai, Tripo, Meshy, Sketchfab) are never stored in the Python server or transmitted over the MCP bridge. They are managed by the `SecureKeyStore` within Unity, which utilizes OS-native credential stores [docs/asset-gen-manual-verification.md:11-12]().

*   **Resolution:** The `AssetGenJobManager` reads the key only at the moment of submission via `TryResolveKey` [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:99-99]().
*   **Safety:** Keys are captured only inside submission/polling closures and are never persisted in `SessionState` or logged [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:44-46]().

Sources: [docs/asset-gen-manual-verification.md:11-12](), [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:19-47](), [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:99-99]()

## Async Job Polling Pattern

Generation tasks are managed by the `AssetGenJobManager`, which drives a state machine on the Unity main thread via `EditorApplication.update` [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:39-47]().

1.  **Submit:** The tool handler (e.g., `GenerateModel.Generate`) calls `AssetGenJobManager.StartModelGeneration`, which immediately returns an `AssetGenJob` with a unique `JobId` [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:89-116]().
2.  **Poll:** The AI client receives a `PendingResponse` and is expected to call the `status` action periodically [Server/src/cli/commands/asset_gen.py:23-29]().
3.  **State Machine:** The job transitions through `Queued` → `Running` → `Importing` → `Done` (or `Failed`) [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:17-17]().
4.  **Persistence:** Job metadata is stored in `SessionState` to survive domain reloads during long generations, though interrupted jobs are marked as failed upon reload for safety [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:65-87]().

Sources: [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:17-87](), [Server/src/cli/commands/asset_gen.py:23-29]()

## Import Pipeline

Once generation is complete, the `ModelImportPipeline` (or `ImageImportPipeline`/`AudioImportPipeline`) handles the integration of the raw file into the Unity project.

| Feature | Implementation Detail |
| :--- | :--- |
| **Archive Handling** | Extracts `.zip` files (common for Sketchfab) using `SafeZipExtractor` to filter out non-asset files like scripts [MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs:82-94](). |
| **Format Support** | Supports `.fbx`, `.obj`, `.glb`, `.gltf`. Note: `.glb`/`.gltf` requires the `glTFast` package [MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs:54-60](). |
| **Normalization** | Can normalize the largest dimension of a model to a `target_size` (in meters) via `ApplyModelImporterSettings` [MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs:155-163](). |
| **Rigging** | Supports setting `animationType` (`generic`, `humanoid`, `legacy`) for FBX/OBJ imports [MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs:153-153]().

Sources: [MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs:17-163](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/ModelImportPipelineTests.cs:48-60]()

## Blender-to-Unity Handoff

A specialized workflow exists for handing off models from Blender to Unity using the `import_model_file` tool. This bypasses cloud generation and uses the local filesystem as the transport medium [.claude/skills/blender-to-unity/SKILL.md:8-10]().

### Handoff Process
```mermaid
sequenceDiagram
    participant B as Blender (BlenderMCP)
    participant FS as Local Filesystem
    participant U as Unity (MCP for Unity)

    B->>B: Execute Python Export (FBX/GLB)
    B->>FS: Write to Temp Path
    Note over FS: /tmp/blender_to_unity.fbx
    U->>U: Call import_model_file(source_path)
    FS->>U: Copy file to Assets/
    U->>U: Run ModelImportPipeline
    U->>U: Instantiate & Normalize Scale
```

### Key Considerations
*   **`import_model_file` Tool:** This tool is registered under the `asset_gen` group [Server/src/services/tools/import_model_file.py:19-20](). It takes `source_path`, `name`, `output_folder`, `target_size`, and `animation_type` as parameters [Server/src/services/tools/import_model_file.py:41-53](). The Python side does not handle API keys or file bytes; it simply passes the parameters to Unity [Server/src/services/tools/import_model_file.py:1-7]().
*   **Scale Correction:** Blender FBX exports often arrive 100x larger than intended. The workflow includes a deterministic C# script to measure world bounds and rescale the `localScale` to the target meters [.claude/skills/blender-to-unity/SKILL.md:57-67]().
*   **Material Fidelity:** FBX often drops emission and complex PBR settings. The workflow includes a "Restore Emission" step that dumps material data from Blender and reapplies it to extracted Unity materials [.claude/skills/blender-to-unity/SKILL.md:68-97](). GLB via glTFast generally offers higher fidelity for textures, transparency, metallic/roughness, and emission [.claude/skills/blender-to-unity/references/bridge-fidelity.md:39-40]().
*   **Animation:** For rigged FBX models, `animation_type` must be explicitly set to `generic` or `humanoid` to prevent Unity from importing with zero clips [.claude/skills/blender-to-unity/SKILL.md:46-49]().

Sources: [.claude/skills/blender-to-unity/SKILL.md:1-107](), [Server/src/services/tools/import_model_file.py:1-72](), [website/docs/reference/tools/asset_gen/import_model_file.md:13-21](), [.claude/skills/blender-to-unity/references/bridge-fidelity.md:39-40]()

---

# Page: Client Integration

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs)
- [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs](MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs)
- [MCPForUnity/Editor/Migrations/StdIoVersionMigration.cs](MCPForUnity/Editor/Migrations/StdIoVersionMigration.cs)
- [MCPForUnity/Editor/Services/ClientConfigurationService.cs](MCPForUnity/Editor/Services/ClientConfigurationService.cs)
- [MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs.meta](MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs.meta)
- [MCPForUnity/Editor/Setup/SkillSyncService.cs](MCPForUnity/Editor/Setup/SkillSyncService.cs)
- [MCPForUnity/Editor/Setup/SkillSyncService.cs.meta](MCPForUnity/Editor/Setup/SkillSyncService.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Characterization/ServerManagementServiceCharacterizationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Characterization/ServerManagementServiceCharacterizationTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/ServerCommandBuilderTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/ServerCommandBuilderTests.cs)

</details>



This page documents the integration of MCP clients (Claude Desktop, Cursor, VS Code, Windsurf, Codex, OpenClaw, and others) with MCP for Unity. It covers supported clients, the configurator architecture, auto-configuration mechanisms, and manual setup procedures.

MCP clients communicate with the Unity Editor through the Python MCP server, which acts as a bridge. The configuration system automates the setup process by generating client-specific configuration files based on transport mode and platform requirements.

## Client-Server Communication Architecture

AI clients communicate with the Unity Editor through a three-layer architecture:

```mermaid
graph TB
    subgraph "AI_Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        VSCode["VSCode + Copilot"]
        Windsurf["Windsurf"]
        Codex["Codex CLI"]
        OpenClaw["OpenClaw"]
    end
    
    subgraph "MCP_Server_Layer"
        PyServer["Python MCP Server<br/>mcpforunityserver"]
        InstanceMiddleware["UnityInstanceMiddleware"]
    end
    
    subgraph "Transport_Options"
        HTTPTransport["HTTP Transport<br/>:8080/mcp"]
        StdioTransport["Stdio Transport<br/>stdin/stdout"]
    end
    
    subgraph "Unity_Editor"
        Bridge["UnityMCPBridge<br/>CommandRegistry"]
    end
    
    Claude --> HTTPTransport
    Claude -.-> StdioTransport
    Cursor --> HTTPTransport
    Cursor -.-> StdioTransport
    VSCode --> HTTPTransport
    VSCode -.-> StdioTransport
    Windsurf --> HTTPTransport
    Windsurf -.-> StdioTransport
    Codex --> HTTPTransport
    Codex -.-> StdioTransport
    OpenClaw --> HTTPTransport
    OpenClaw -.-> StdioTransport
    
    HTTPTransport --> PyServer
    StdioTransport --> PyServer
    
    PyServer --> InstanceMiddleware
    InstanceMiddleware --> Bridge
```

**Sources:** [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:49-150](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:126-131]()

Each client connects to the Python MCP server using either HTTP or stdio transport. The server routes commands to specific Unity Editor instances via `UnityInstanceMiddleware`, which maintains per-session mappings. The Unity-side `UnityMCPBridge` receives commands and dispatches them to registered tools through the `CommandRegistry`.

## Transport Modes

MCP for Unity supports two transport modes, each with distinct use cases:

| Transport Mode | Port/Protocol | Use Case | Configuration |
|---------------|---------------|----------|---------------|
| **HTTP** | Port 8080, `/mcp` endpoint | Multi-instance support, remote connections, recommended for most clients | Requires `url` field in config |
| **Stdio** | stdin/stdout pipes | Legacy support, single instance | Requires `command` and `args` fields in config |

The transport mode is controlled by the `UseHttpTransport` EditorPrefs key, which is cached in `EditorConfigurationCache` [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:64]().

**HTTP Mode** is the default and recommended mode. It supports:
- Multiple Unity Editor instances with per-session routing.
- Remote connections when `HttpTransportScope` is set to "remote" [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:112]().
- Automatic inclusion of API key headers for remote-hosted mode [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:75-88]().
- Per-client HTTP "type" overrides (e.g., `streamableHttp` for Cline, `remote` for Kilo) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:96-100]().

**Stdio Mode** is provided for compatibility with older MCP client implementations. It requires:
- Platform-specific environment variable setup (Windows requires `SystemRoot`) [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:65-72]().
- Process lifecycle management via `uvx` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:109-123]().

**Sources:** [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:49-150](), [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:46-76]()

## Configuration System Architecture

The configuration system automates client setup through a service-oriented architecture:

```mermaid
graph TB
    subgraph "Configurator_Hierarchy"
        IConfigurator["IMcpClientConfigurator<br/>interface"]
        Base["McpClientConfiguratorBase<br/>abstract base"]
        JsonBase["JsonFileMcpConfigurator<br/>abstract base"]
        ClaudeCliBase["ClaudeCliMcpConfigurator<br/>abstract base"]
    end
    
    subgraph "Implementations"
        ClaudeDesktopConf["ClaudeDesktopConfigurator"]
        CursorConf["CursorConfigurator"]
        CodexConf["CodexConfigurator"]
        ClaudeCodeConf["ClaudeCodeConfigurator"]
    end
    
    subgraph "Helper_Logic"
        ConfigJsonBuilder["ConfigJsonBuilder"]
        CodexConfigHelper["CodexConfigHelper"]
        McpConfigHelper["McpConfigurationHelper"]
    end
    
    IConfigurator --> Base
    Base --> JsonBase
    Base --> CodexConf
    Base --> ClaudeCliBase
    JsonBase --> ClaudeDesktopConf
    JsonBase --> CursorConf
    ClaudeCliBase --> ClaudeCodeConf
    
    CursorConf --> McpConfigHelper
    McpConfigHelper --> ConfigJsonBuilder
    CodexConf --> McpConfigHelper
    McpConfigHelper --> CodexConfigHelper
```

**Sources:** [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:9-77](), [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:9-21](), [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs:8-16](), [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs:12-18]()

The configuration system handles different file formats and structures:
- **JSON-based clients** (Claude Desktop, Cursor) extend `JsonFileMcpConfigurator` [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:9]() and use `ConfigJsonBuilder` to generate their config snippets.
- **TOML-based client** (Codex) uses `CodexConfigurator` [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs:8]() and `CodexConfigHelper` for TOML generation.
- **CLI-based clients** (Claude Code) extend `ClaudeCliMcpConfigurator` [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs:12]() and manage configuration via CLI commands.

**Sources:** [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:9](), [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs:8](), [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs:12]()

## Configuration Generation Process

The configuration generation flow adapts based on transport mode and platform requirements.

### HTTP Mode Configuration
HTTP mode configurations are platform-agnostic. For Codex (TOML format), the system enables the `rmcp_client` feature and sets the `url` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:49-52](). For JSON clients, it sets the `url` and `type: "http"` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs:117-117]().

### Stdio Mode Configuration
Stdio mode requires launching the Python server via `uvx`. The system automatically builds the command arguments using `AssetPathUtility.GetUvxCommandParts()` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs:101-101]().

**Windows-specific requirement:** Stdio mode on Windows must include the `SystemRoot` environment variable to allow Python subprocesses to resolve system DLLs. This is handled automatically [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs:137-137]().

**Sources:** [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:49-52](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs:101-101](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs:137-137]()

## Supported Clients

This section provides a high-level overview of supported clients. For detailed information on specific client setups, see the following child pages:

- **[Supported Clients](#7.1)**: Lists all supported AI assistants (Claude Desktop, Cursor, VS Code, Windsurf, OpenClaw, Rider, etc.) and their specific capabilities and transport modes. For example, `ClaudeDesktopConfigurator` [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:40-41]() only supports `ConfiguredTransport.Stdio`, while `CodexConfigurator` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:35-37]() supports both `ConfiguredTransport.Stdio` and `ConfiguredTransport.Http`.
- **[Client Configurators](#7.2)**: Provides a technical breakdown of the `JsonFileMcpConfigurator`, `CodexMcpConfigurator`, `ClaudeCliMcpConfigurator` base classes, and their implementations.
- **[Auto Configuration](#7.3)**: Details the one-click "Configure All" flow, including status detection, `ConfigJsonBuilder`, `CodexConfigHelper`, `StartupConfigRewrite`, and automatic config file writing. The `ClientConfigurationService.ConfigureAllDetectedClients()` method [MCPForUnity/Editor/Services/ClientConfigurationService.cs:37-68]() orchestrates this process.
- **[Manual Setup](#7.4)**: Offers manual configuration snippets and troubleshooting steps for when auto-configuration is not possible or desired.

## Configuration Parameters

Configuration generation is controlled by several cached preferences:

| Property | File Reference | Purpose |
|----------------|------|---------|
| `UseHttpTransport` | [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs:18]() | Selects HTTP vs stdio mode |
| `HttpTransportScope` | [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Characterization/ServerManagementServiceCharacterizationTests.cs:28]() | "local" or "remote" for HTTP |
| `GitUrlOverride` | [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:88]() | Override server source (PyPI/git/local) |
| `DevModeForceServerRefresh` | [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:76]() | Adds `--no-cache --refresh` to uvx |
| `UvxPathOverride` | [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:82]() | Custom path for uvx executable |

**Sources:** [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs:18](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Characterization/ServerManagementServiceCharacterizationTests.cs:28](), [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:88](), [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:76](), [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:82]()

### Server Source Override
The `GitUrlOverride` preference allows specifying a custom server source. This is particularly useful during development. The `AssetPathUtility` uses this to construct the `--from` argument for `uvx` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/ServerCommandBuilderTests.cs:221-221]().

### Development Mode Flags
When `DevModeForceServerRefresh` is enabled, the generated `uvx` command includes `--no-cache --refresh` flags to force fresh installations and avoid stale cached builds.

## Settings UI Integration

The configuration system is exposed through the **Client Configuration** section of the Unity Editor window.

The `ClientConfigurationService` [MCPForUnity/Editor/Services/ClientConfigurationService.cs:10-144]() manages client configuration:
- **Client Listing**: It retrieves all registered `IMcpClientConfigurator` instances [MCPForUnity/Editor/Services/ClientConfigurationService.cs:19]().
- **Status Checking**: The `CheckClientStatus` method [MCPForUnity/Editor/Services/ClientConfigurationService.cs:85-89]() updates the status of a given client.
- **Auto-Configure**: The `ConfigureClient` method [MCPForUnity/Editor/Services/ClientConfigurationService.cs:24-34]() performs auto-configuration for a single client, including transport coercion [MCPForUnity/Editor/Services/ClientConfigurationService.cs:70-82]().
- **Transport Coercion**: The `CoerceTransportFor` method [MCPForUnity/Editor/Services/ClientConfigurationService.cs:91-114]() ensures the client is configured with a supported transport, falling back if the user's preferred transport is not available.

**Sources:** [MCPForUnity/Editor/Services/ClientConfigurationService.cs:10-144](), [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:18]()

---

# Page: Supported Clients

# Supported Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients.meta](MCPForUnity/Editor/Clients.meta)
- [MCPForUnity/Editor/Clients/Configurators.meta](MCPForUnity/Editor/Clients/Configurators.meta)
- [MCPForUnity/Editor/Clients/Configurators/AntigravityConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/AntigravityConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/AntigravityConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/AntigravityConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/AntigravityIdeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/AntigravityIdeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/AntigravityIdeConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/AntigravityIdeConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/CursorConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/CursorConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/GeminiCliConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/GeminiCliConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/GeminiCliConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/GeminiCliConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/KimiCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/KimiCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/KimiCodeConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/KimiCodeConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/QwenCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/QwenCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/QwenCodeConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/QwenCodeConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/RiderConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/RiderConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/TraeCnConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/TraeCnConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/TraeCnConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/TraeCnConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/TraeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/TraeConfigurator.cs)

</details>



This page lists all MCP clients that Unity MCP officially supports and describes their configuration requirements, transport capabilities, and platform-specific considerations.

Unity MCP uses a specialized configurator architecture to bridge the gap between AI assistants and the Unity Editor. Each supported client has a dedicated class in the codebase responsible for detecting its installation, managing its configuration files (JSON, TOML, or CLI-based), and ensuring the correct transport parameters are applied.

---

## Transport Methods

Unity MCP supports two transport mechanisms for connecting AI clients to the Unity Editor:

| Transport | Default | Compatibility | Implementation Detail |
|-----------|---------|---------------|-----------------------|
| **HTTP** | ✅ Yes | Most clients (Cursor, VS Code, Windsurf, Kilo Code, etc.) | Uses `HttpEndpointUtility.GetMcpRpcUrl()` to generate a local endpoint. Supports WebSocket and SSE. |
| **Stdio** | ❌ No | Claude Desktop, Legacy CLI | Spawns a Python process via `uvx`. Managed by `StdioBridgeHost` on the Unity side. |

**HTTP Transport** is the recommended mode. It allows the Unity Editor to act as a persistent server, providing better performance and multi-client support.

**Stdio Transport** is primarily maintained for **Claude Desktop**, which lacks native HTTP/SSE client support as of the current protocol version.

Sources: [MCPForUnity/Editor/Models/McpClient.cs:17-21](), [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:19-20](), [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:53-61]()

---

## Client Categories and Implementation

The system organizes clients into categories based on their configuration storage format. All configurators inherit from `McpClientConfiguratorBase` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:17-18]().

### JSON-Based Clients (`JsonFileMcpConfigurator`)
These clients store MCP server definitions in a JSON-based configuration file. The `McpClient` model defines capability flags that allow `JsonFileMcpConfigurator` to adapt to various vendor-specific schemas [MCPForUnity/Editor/Models/McpClient.cs:15-26]().

**Supported Clients:**
*   **Claude Desktop**: The primary stdio-based client. Config at `%APPDATA%\Claude\claude_desktop_config.json` (Windows) [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:16-18]().
*   **Cursor**: Global config at `~/.cursor/mcp.json`.
*   **VS Code / VS Code Insiders**: Uses `IsVsCodeLayout = true` to wrap config in a `"servers"` root instead of `"mcpServers"` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:150]().
*   **Windsurf / Kiro / Trae**: Often use project-local configs and require specific fields like `disabled: false`.
    *   **Trae**: Configured via `mcp.json` in `%AppData%\Trae\User\` (Windows) [MCPForUnity/Editor/Clients/Configurators/TraeConfigurator.cs:12-15]().
    *   **Trae CN**: Configured via `mcp.json` in `%AppData%\Trae CN\User\` (Windows) [MCPForUnity/Editor/Clients/Configurators/TraeCnConfigurator.cs:12-15]().
*   **Rider (GitHub Copilot)**: Configured via `mcp.json` in the Copilot plugin directory [MCPForUnity/Editor/Clients/Configurators/RiderConfigurator.cs:12-15]().
*   **Antigravity 2.0**: Migrated to `~/.gemini/config/mcp_config.json`. Uses `serverUrl` as the HTTP property [MCPForUnity/Editor/Clients/Configurators/AntigravityConfigurator.cs:21-26]().
*   **Kimi Code**: CLI tool that reads from `~/.kimi/mcp.json` [MCPForUnity/Editor/Clients/Configurators/KimiCodeConfigurator.cs:22-24](). Supports HTTP transport [MCPForUnity/Editor/Clients/Configurators/KimiCodeConfigurator.cs:25-26]().
*   **Qwen Code**: CLI tool that reads from `~/.qwen/settings.json` [MCPForUnity/Editor/Clients/Configurators/QwenCodeConfigurator.cs:22-24](). Supports HTTP transport [MCPForUnity/Editor/Clients/Configurators/QwenCodeConfigurator.cs:25-26]().
*   **Cline**: Uses `streamableHttp` as the transport type and includes `autoApprove` fields.
*   **Kilo Code**: Uses a modern `kilo.jsonc` format with an `mcp` container and `remote`/`local` type values.
*   **CherryStudio / CodeBuddy / OpenClaw / OpenCode**: Standard JSON-based MCP clients supported via the generic `JsonFileMcpConfigurator` pattern.

### TOML-Based Clients (`CodexConfigurator`)
Clients like **Codex** use TOML for configuration. The `CodexConfigurator` performs "upserts" on the configuration file via `CodexConfigHelper.UpsertCodexServerBlock`, ensuring that the `unityMCP` block is added or updated without destroying user comments [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:86-112]().

### CLI-Managed Clients (`ClaudeCliMcpConfigurator`)
Clients like **Claude Code** or **Gemini CLI** are configured by executing shell commands (e.g., `claude mcp add`) rather than direct file manipulation [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs:9-12]().
*   **Gemini CLI**: Configured via `gemini mcp add` and stores settings in `~/.gemini/settings.json` [MCPForUnity/Editor/Clients/Configurators/GeminiCliConfigurator.cs:13-17]().

Sources: [MCPForUnity/Editor/Models/McpClient.cs:15-26](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:152-154](), [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs:14-19](), [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:27-84](), [MCPForUnity/Editor/Clients/Configurators/TraeConfigurator.cs:12-15](), [MCPForUnity/Editor/Clients/Configurators/TraeCnConfigurator.cs:12-15](), [MCPForUnity/Editor/Clients/Configurators/RiderConfigurator.cs:12-15](), [MCPForUnity/Editor/Clients/Configurators/AntigravityConfigurator.cs:21-26](), [MCPForUnity/Editor/Clients/Configurators/KimiCodeConfigurator.cs:22-26](), [MCPForUnity/Editor/Clients/Configurators/QwenCodeConfigurator.cs:22-26](), [MCPForUnity/Editor/Clients/Configurators/GeminiCliConfigurator.cs:13-17]()

---

## Client Transport Support Matrix

The following matrix defines the capabilities of each client as implemented in their respective configurators:

| Client | HTTP Support | Stdio Support | Config Path (Windows Example) |
|--------|--------------|---------------|-------------------------------|
| **Claude Desktop** | ❌ No | ✅ Yes | `%APPDATA%\Claude\claude_desktop_config.json` |
| **Claude Code** | ✅ Yes | ✅ Yes | Managed via `claude mcp add` |
| **Cursor** | ✅ Yes | ✅ Yes | `%USERPROFILE%\.cursor\mcp.json` |
| **VS Code** | ✅ Yes | ✅ Yes | `%APPDATA%\Code\User\mcp.json` |
| **Codex** | ✅ Yes | ✅ Yes | `%USERPROFILE%\.codex\config.toml` |
| **Windsurf** | ✅ Yes | ✅ Yes | `%USERPROFILE%\.codeium\windsurf\mcp_config.json` |
| **Antigravity** | ✅ Yes | ✅ Yes | `%USERPROFILE%\.gemini\config\mcp_config.json` |
| **Gemini CLI** | ✅ Yes | ❌ No | `%USERPROFILE%\.gemini\settings.json` |
| **Kimi Code** | ✅ Yes | ✅ Yes | `%USERPROFILE%\.kimi\mcp.json` |
| **Qwen Code** | ✅ Yes | ✅ Yes | `%USERPROFILE%\.qwen\settings.json` |
| **Rider (GitHub Copilot)** | ✅ Yes | ✅ Yes | `%LOCALAPPDATA%\github-copilot\intellij\mcp.json` |
| **Trae** | ✅ Yes | ✅ Yes | `%APPDATA%\Trae\User\mcp.json` |
| **Trae CN** | ✅ Yes | ✅ Yes | `%APPDATA%\Trae CN\User\mcp.json` |

Sources: [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:13-22](), [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs:10-17](), [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs:14-19](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:21-39](), [MCPForUnity/Editor/Clients/Configurators/GeminiCliConfigurator.cs:13-17](), [MCPForUnity/Editor/Clients/Configurators/KimiCodeConfigurator.cs:22-26](), [MCPForUnity/Editor/Clients/Configurators/QwenCodeConfigurator.cs:22-26](), [MCPForUnity/Editor/Clients/Configurators/RiderConfigurator.cs:12-15](), [MCPForUnity/Editor/Clients/Configurators/TraeConfigurator.cs:12-15](), [MCPForUnity/Editor/Clients/Configurators/TraeCnConfigurator.cs:12-15]()

---

## Architecture Diagrams

### Configuration Data Flow
This diagram shows how the `McpClientConfigSection` UI interacts with `IMcpClientConfigurator` implementations to update client settings via the `ClientConfigurationService`.

```mermaid
graph TD
    UI["McpClientConfigSection"] -- "Configure()" --> Service["ClientConfigurationService"]
    Service -- "CoerceTransportFor()" --> Service
    Service -- "Configure()" --> Configurator["IMcpClientConfigurator"]
    Configurator -- "BuildManualConfigJson()" --> Builder["ConfigJsonBuilder"]
    Builder -- "GetContainerKey()" --> Model["McpClient Model"]
    Configurator -- "WriteAllText" --> FS["File System (mcp.json / config.toml)"]

    subgraph "Code Entities"
        UI["MCPForUnity.Editor.Windows.Components.ClientConfig.McpClientConfigSection"]
        Service["MCPForUnity.Editor.Services.ClientConfigurationService"]
        Configurator["MCPForUnity.Editor.Clients.IMcpClientConfigurator"]
        Builder["MCPForUnity.Editor.Helpers.ConfigJsonBuilder"]
        Model["MCPForUnity.Editor.Models.McpClient"]
    end
```
Sources: [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:72-79](), [MCPForUnity/Editor/Services/ClientConfigurationService.cs:24-34](), [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:16-29]()

### Transport Coercion Logic
This diagram illustrates how the `ClientConfigurationService` handles mismatches between user preferences and client capabilities.

```mermaid
graph TD
    Start["ConfigureClient(configurator)"] --> Prefs["Get User Preference (UseHttpTransport)"]
    Prefs --> Check["SupportsRequested(configurator.SupportedTransports, requested)"]
    Check -- "Yes" --> Apply["Apply Transport"]
    Check -- "No" --> Fallback["PickFallback(supported, requested)"]
    Fallback --> Notify["McpLog.Info (Auto-selected fallback)"]
    Notify --> Apply

    subgraph "Code Entities"
        Check["ClientConfigurationService.SupportsRequested"]
        Fallback["ClientConfigurationService.PickFallback"]
        Apply["ClientConfigurationService.ConfigureWithTransportCoercion"]
    end
```
Sources: [MCPForUnity/Editor/Services/ClientConfigurationService.cs:70-82](), [MCPForUnity/Editor/Services/ClientConfigurationService.cs:91-115]()

---

## Skill Support

Certain clients support **Skills**, which are project-specific capabilities that can be installed directly into the client's environment. This is managed via `SupportsSkills` and `GetSkillInstallPath()` [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:71-75]().

*   **Claude Desktop**: Supports skills at `~/.claude/skills/unity-mcp-skill` [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:27-30]().
*   **Claude Code**: Supports skills at `~/.claude/skills/unity-mcp-skill` [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs:23-27]().
*   **Codex**: Supports skills at `~/.codex/skills/unity-mcp-skill` [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs:21-25]().

---

## Summary of Configurator Implementation

| Class | Key Responsibility | File |
|-------|--------------------|------|
| `McpClient` | Model defining transport types, paths, and JSON schema overrides. | [MCPForUnity/Editor/Models/McpClient.cs]() |
| `JsonFileMcpConfigurator` | Base for clients using JSON config files (Cursor, VS Code, etc.). | [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs]() |
| `CodexMcpConfigurator` | Base for TOML-based Codex configuration. | [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs]() |
| `ClaudeCliMcpConfigurator` | Base for CLI-managed registration (Claude Code, Gemini CLI). | [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs]() |
| `ClientConfigurationService` | Orchestrates auto-detection and transport coercion across all clients. | [MCPForUnity/Editor/Services/ClientConfigurationService.cs]() |

Sources: [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:152-154](), [MCPForUnity/Editor/Services/ClientConfigurationService.cs:13-22](), [MCPForUnity/Editor/Models/McpClient.cs:5-26]()

---

# Page: Client Configurators

# Client Configurators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/ClineConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/ClineConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/ClineConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/ClineConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/CopilotCliConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/CopilotCliConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/Configurators/KiloCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/KiloCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta)
- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs](MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs)
- [MCPForUnity/Editor/Constants/AuthConstants.cs](MCPForUnity/Editor/Constants/AuthConstants.cs)
- [MCPForUnity/Editor/Constants/AuthConstants.cs.meta](MCPForUnity/Editor/Constants/AuthConstants.cs.meta)
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs](MCPForUnity/Editor/Constants/EditorPrefKeys.cs)
- [MCPForUnity/Editor/Helpers/AssetPathUtility.cs](MCPForUnity/Editor/Helpers/AssetPathUtility.cs)
- [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs](MCPForUnity/Editor/Helpers/CodexConfigHelper.cs)
- [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs](MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs)
- [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs](MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs)
- [MCPForUnity/Editor/Models/McpClient.cs](MCPForUnity/Editor/Models/McpClient.cs)
- [MCPForUnity/Editor/Models/McpStatus.cs](MCPForUnity/Editor/Models/McpStatus.cs)
- [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs](MCPForUnity/Editor/Services/HttpAutoStartHandler.cs)
- [MCPForUnity/Editor/Services/IServerManagementService.cs](MCPForUnity/Editor/Services/IServerManagementService.cs)
- [MCPForUnity/Editor/Services/ServerManagementService.cs](MCPForUnity/Editor/Services/ServerManagementService.cs)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml)
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs](MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs)
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs](MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs)
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.uxml](MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.uxml)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs)
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs](MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs)
- [MCPForUnity/README.md](MCPForUnity/README.md)
- [README.md](README.md)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/ClientConfigFormatTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/ClientConfigFormatTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/ClientConfigFormatTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/ClientConfigFormatTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs)
- [docs/i18n/README-zh.md](docs/i18n/README-zh.md)

</details>



## Purpose and Scope

This page documents the client configurator system that enables Unity MCP to automatically detect, configure, and manage various AI client applications (Claude Desktop, Cursor, VS Code, Windsurf, Gemini CLI, etc.). Configurators handle platform-specific config file paths, transport protocol selection (HTTP vs stdio), status validation, and automatic configuration generation.

For information about the UI that presents these configurators to users, see [Editor Window UI (4.1)](). For manual setup instructions per client, see [Manual Setup (7.4)]().

**Sources:** [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:16-18]()

---

## Configurator Class Hierarchy

The configurator system uses inheritance to share common logic while allowing client-specific customization. The base class `McpClientConfiguratorBase` implements the core contract `IMcpClientConfigurator`.

```mermaid
classDiagram
    class IMcpClientConfigurator {
        <<interface>>
        +string Id
        +string DisplayName
        +McpStatus Status
        +ConfiguredTransport ConfiguredTransport
        +bool SupportsAutoConfigure
        +GetConfigPath() string
        +CheckStatus(attemptAutoRewrite) McpStatus
        +Configure() void
        +GetManualSnippet() string
        +GetInstallationSteps() IList~string~
        +GetConfigureActionLabel() string
        +Unregister() void
    }

    class McpClientConfiguratorBase {
        <<abstract>>
        #McpClient client
        +Id string
        +DisplayName string
        +Status McpStatus
        +ConfiguredTransport ConfiguredTransport
        +SupportsAutoConfigure bool
        +IsInstalled bool
        +SupportedTransports IReadOnlyList~ConfiguredTransport~
        +SupportsSkills bool
        +GetConfigureActionLabel() string
        +GetSkillInstallPath() string
        #GetUvxPathOrError() string
        #CurrentOsPath() string
        #ParentDirectoryExists(path) bool
        #UrlsEqual(a, b) bool
        #GetExpectedPackageSourceForValidation() string
        #IsBetaPackageSource(packageSource) bool
    }

    class JsonFileMcpConfigurator {
        <<abstract>>
        +GetConfigPath() string
        +IsInstalled bool
        +CheckStatus(attemptAutoRewrite) McpStatus
        +Configure() void
        +GetManualSnippet() string
    }

    class CodexMcpConfigurator {
        <<abstract>>
        +GetConfigPath() string
        +CheckStatus(attemptAutoRewrite) McpStatus
        +Configure() void
        +GetManualSnippet() string
    }

    class ClaudeCliMcpConfigurator {
        <<abstract>>
        +SupportsAutoConfigure true
        +GetConfigureActionLabel() string
        +GetConfigPath() string
        +CheckStatus(attemptAutoRewrite) McpStatus
        +Configure() void
        +Unregister() void
        +GetManualSnippet() string
    }

    class OpenClawConfigurator {
        +GetInstallationSteps() IList~string~
    }

    class GeminiCliConfigurator {
        +GetInstallationSteps() IList~string~
    }

    IMcpClientConfigurator <|.. McpClientConfiguratorBase
    McpClientConfiguratorBase <|-- JsonFileMcpConfigurator
    McpClientConfiguratorBase <|-- CodexMcpConfigurator
    McpClientConfiguratorBase <|-- ClaudeCliMcpConfigurator
    JsonFileMcpConfigurator <|-- OpenClawConfigurator
    JsonFileMcpConfigurator <|-- GeminiCliConfigurator
```

**Key Classes:**

| Class | Purpose | Config Format |
|-------|---------|---------------|
| `McpClientConfiguratorBase` | Common properties and helpers | N/A (abstract) |
| `JsonFileMcpConfigurator` | JSON-based clients (Cursor, VSCode, etc.) | JSON with `mcpServers` or `servers` |
| `CodexMcpConfigurator` | TOML-based Codex client | TOML with `[mcp_servers.unityMCP]` |
| `ClaudeCliMcpConfigurator` | CLI-registered clients (Claude Code) | Managed via `claude mcp add/remove` |
| `OpenClawConfigurator` | OpenClaw via bridge plugin | JSON at `~/.openclaw/openclaw.json` |

**Sources:** [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:17-152](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:18-33](), [MCPForUnity/Editor/Clients/Configurators/GeminiCliConfigurator.cs:10-20]()

---

## McpClient Data Model

Each configurator wraps a `McpClient` instance that holds configuration metadata. This metadata defines how the Unity bridge should interact with the specific third-party client.

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `string` | Display name (e.g., "Cursor", "Claude Desktop") |
| `windowsConfigPath` | `string` | Config file path on Windows |
| `macConfigPath` | `string` | Config file path on macOS |
| `linuxConfigPath` | `string` | Config file path on Linux |
| `status` | `McpStatus` | Current configuration status |
| `configuredTransport` | `ConfiguredTransport` | Detected transport (HTTP/Stdio/Unknown) |
| `IsVsCodeLayout` | `bool` | Use VS Code JSON structure (`servers` root) |
| `SupportsHttpTransport` | `bool` | Whether client supports HTTP/SSE transport |
| `HttpUrlProperty` | `string` | Property name for HTTP URL (`url` or `httpUrl`) |
| `EnsureEnvObject` | `bool` | Ensure `env` object exists in config |
| `DefaultUnityFields` | `Dictionary<string, object>` | Default fields (e.g., `{"disabled": false}`) |

**Sources:** [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:19-24](), [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:51-146](), [MCPForUnity/Editor/Clients/Configurators/GeminiCliConfigurator.cs:12-20]()

---

## Auto-Discovery and UI Binding

Configurators are registered in the `McpClientRegistry` and consumed by the `ClientConfigurationService`. The `McpClientConfigSection` UI controller uses these services to populate the Editor window.

```mermaid
graph TD
    Registry["McpClientRegistry.All"] --> Service["ClientConfigurationService"]
    Service --> UI["McpClientConfigSection"]
    UI --> Dropdown["clientDropdown (DropdownField)"]
    UI --> ConfigButton["configureButton (Button)"]
    
    subgraph "Code Entities"
    Registry["McpClientRegistry.All"]
    Service["ClientConfigurationService"]
    UI["McpClientConfigSection"]
    end
```

**Key Interactions:**
- `ClientConfigurationService` retrieves all available configurators via `GetAllClients()` [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:75]().
- `McpClientConfigSection` caches UI elements like `clientDropdown` and `configureButton` [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:81-104]().
- The UI restores the last selected client using `EditorPrefKeys.LastSelectedClientId` [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:134-140]().

**Sources:** [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:72-104]()

---

## Transport Configuration Logic

The `ClientConfigurationService` performs "transport coercion" to ensure the client is configured with a protocol it actually supports, falling back to Stdio if HTTP is requested but unsupported.

```mermaid
graph TB
    Start["ConfigureClient(configurator)"] --> Coerce["CoerceTransportFor(configurator)"]
    Coerce --> GetSupported["configurator.SupportedTransports"]
    Coerce --> GetPref["EditorConfigurationCache.Instance.UseHttpTransport"]
    
    GetPref -->|HTTP| SupportsHTTP{"Supports HTTP?"}
    SupportsHTTP -->|Yes| UseHTTP["Set Transport: HTTP"]
    SupportsHTTP -->|No| PickFallback["PickFallback(Stdio)"]
    
    GetPref -->|Stdio| SupportsStdio{"Supports Stdio?"}
    SupportsStdio -->|Yes| UseStdio["Set Transport: Stdio"]
    SupportsStdio -->|No| PickFallbackHTTP["PickFallback(HTTP)"]
    
    UseHTTP --> RunConfig["configurator.Configure()"]
    UseStdio --> RunConfig
    PickFallback --> RunConfig
    PickFallbackHTTP --> RunConfig
```

**Transport Selection Logic:**
- `ConfigJsonBuilder.PopulateUnityNode` applies these decisions to the final JSON, setting either `url` (HTTP) or `command/args` (Stdio) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:61-123]().
- For HTTP mode, it resolves the endpoint via `HttpEndpointUtility.GetMcpRpcUrl()` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:64]().
- For Stdio mode, it builds the `uvx` command using `AssetPathUtility.GetUvxCommandParts()` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:105-110]().

**Sources:** [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:51-123](), [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:105-107]()

---

## JSON Configuration Generation

`JsonFileMcpConfigurator` delegates the actual JSON manipulation to `ConfigJsonBuilder`. This builder handles specific client quirks like VS Code's root `servers` key vs the standard `mcpServers` key.

| Feature | Logic |
|---------|-------|
| **HTTP Mode** | Sets `url` (or property defined in `HttpUrlProperty`). Removes `command` and `args` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:62-73](). |
| **Stdio Mode** | Uses `uvx` path and arguments built via `BuildUvxArgs` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:105-119](). |
| **Remote Auth** | Adds `headers` with `AuthConstants.ApiKeyHeader` if in remote-hosted mode [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:76-88](). |
| **OpenClaw** | Specialized plugin logic in `OpenClawConfigurator` using `openclaw-mcp-bridge` [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:102-131](). |

**Sources:** [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:31-146](), [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:12-131]()

---

## Codex (TOML) Configuration

`CodexMcpConfigurator` provides specialized logic for TOML-based clients like Codex. It manages the `[mcp_servers.unityMCP]` table and ensures the `rmcp_client` feature is enabled for HTTP transport.

```mermaid
graph TD
    Build["BuildCodexServerBlock(uvPath)"] --> Table["TomlTable: mcp_servers"]
    Table --> UnityMCP["TomlTable: unityMCP"]
    
    UnityMCP --> TransportCheck{"HTTP?"}
    TransportCheck -->|Yes| SetUrl["Set 'url' field"]
    SetUrl --> EnableFeature["Set [features].rmcp_client = true"]
    
    TransportCheck -->|No| SetCmd["Set 'command' + 'args'"]
    SetCmd --> WinCheck{"Is Windows?"}
    WinCheck -->|Yes| SetEnv["Set 'env.SystemRoot'"]
    
    subgraph "Tommy TOML Library"
    Table["TomlTable"]
    UnityMCP["TomlTable"]
    end
```

**Key Features:**
- **Windows Environment:** Adds `SystemRoot` to the `env` table in stdio mode via `MCPServiceLocator.Platform.GetSystemRoot()` [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:65-72]().
- **Timeout:** Sets `startup_timeout_sec` to 60 seconds to allow `uvx` package downloads [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:75]().
- **Parsing:** `TryParseCodexServer` uses the `Tommy` library to extract `command`, `args`, or `url` from existing files for status checks [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:114-152]().

**Sources:** [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:27-84](), [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:114-152]()

---

## CLI-Based Configurators (Claude Code)

`ClaudeCliMcpConfigurator` manages clients that use their own CLI for registration (e.g., `claude mcp add`). 

**Configuration Flow:**
- `Configure()` executes the CLI command (e.g., `claude mcp add UnityMCP ...`). (Note: implementation resides in `McpClientConfiguratorBase` extensions for CLI).
- `CheckStatus()` parses CLI output to verify if the registration matches current Unity settings.
- Validation logic uses `AssetPathUtility.GetMcpServerPackageSource()` to ensure the registered version matches the installed package [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:113-117]().

**Sources:** [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:379-595](), [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:113-117]()

---

## Validation and Beta Handling

Configurators include logic to validate that the registered package source is correct, including specific checks for beta or prerelease versions.

- **Beta Detection:** `IsBetaPackageSource` uses regex to identify PEP 440 beta versions (e.g., `==X.Y.Zb<timestamp>`) or git beta branches [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:126-148]().
- **Source Validation:** `GetExpectedPackageSourceForValidation` determines the expected PyPI or Git source based on the current Unity package version [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:113-117]().

**Sources:** [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:113-148]()

---

# Page: Auto Configuration

# Auto Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs](MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs)
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs](MCPForUnity/Editor/Constants/EditorPrefKeys.cs)
- [MCPForUnity/Editor/Helpers/AssetPathUtility.cs](MCPForUnity/Editor/Helpers/AssetPathUtility.cs)
- [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs](MCPForUnity/Editor/Helpers/CodexConfigHelper.cs)
- [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs](MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs)
- [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs](MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs)
- [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs](MCPForUnity/Editor/Services/HttpAutoStartHandler.cs)
- [MCPForUnity/Editor/Services/IServerManagementService.cs](MCPForUnity/Editor/Services/IServerManagementService.cs)
- [MCPForUnity/Editor/Services/ServerManagementService.cs](MCPForUnity/Editor/Services/ServerManagementService.cs)
- [MCPForUnity/Editor/Services/StartupConfigRewrite.cs](MCPForUnity/Editor/Services/StartupConfigRewrite.cs)
- [MCPForUnity/Editor/Services/StartupConfigRewrite.cs.meta](MCPForUnity/Editor/Services/StartupConfigRewrite.cs.meta)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml)
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs](MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs)
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs](MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs)
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs](MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ConfigureDetectedClientsTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ConfigureDetectedClientsTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ConfigureDetectedClientsTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/ConfigureDetectedClientsTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StartupConfigRewriteTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StartupConfigRewriteTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StartupConfigRewriteTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StartupConfigRewriteTests.cs.meta)

</details>



This page documents the automatic client configuration system that allows the Unity Editor to detect and configure AI clients (Claude Desktop, Cursor, VS Code, etc.) with a single click. For information about the configurator architecture and inheritance hierarchy, see [Client Configurators](). For manual configuration instructions, see [Manual Setup]().

The auto-configuration system automatically:
- Detects installed AI clients by scanning standard configuration paths [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:37-37]().
- Checks configuration status (not configured, configured, incorrect path, transport mismatch) [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:160-213]().
- Writes appropriate configuration files (JSON for most clients, TOML for Codex) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:16-28](), [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:27-84]().
- Detects and warns about transport mode mismatches (HTTP vs stdio) [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:59-62]().
- Automatically updates configurations when the package version changes [MCPForUnity/Editor/Services/StartupConfigRewrite.cs:11-16]().

## Configuration User Interface

The Client Configuration section in the MCP For Unity editor window provides the primary interface for auto-configuration operations.

### Configuration UI Components
| Code Entity | UI Role | File |
|:---|:---|:---|
| `McpClientConfigSection` | Main controller for the Client Config UI section. | [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:24-25]() |
| `clientDropdown` | `DropdownField` for selecting the active MCP client to configure. | [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:27-27]() |
| `configureButton` | Triggers `Configure()` for the currently selected client. | [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:31-31]() |
| `configureAllButton` | Triggers `ConfigureAllDetectedClients()` via the service layer. | [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:28-28]() |
| `clientStatusLabel` | Displays the current `McpStatus` string (e.g., "Configured"). | [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:30-30]()

Title: Client Configuration UI Architecture
```mermaid
graph TB
    subgraph "MCPForUnityEditorWindow"
        ClientConfigSection["McpClientConfigSection<br/>(UI Controller)"]
    end
    
    subgraph "UI Elements"
        ClientDropdown["clientDropdown<br/>(DropdownField)"]
        StatusIndicator["clientStatusIndicator<br/>(VisualElement)"]
        StatusLabel["clientStatusLabel<br/>(Label)"]
        ConfigureButton["configureButton<br/>(Button)"]
        ConfigureAllButton["configureAllButton<br/>(Button)"]
        ManualFoldout["manualConfigFoldout<br/>(Foldout)"]
    end
    
    subgraph "Configurator System"
        ConfiguratorList["List&lt;IMcpClientConfigurator&gt;<br/>configurators"]
        ClientRegistry["MCPServiceLocator.Client"]
        GetAllClients["GetAllClients()"]
    end
    
    subgraph "Configuration Actions"
        CheckStatus["CheckStatus()<br/>attemptAutoRewrite=true"]
        Configure["Configure()"]
    end
    
    ClientConfigSection --> ClientDropdown
    ClientConfigSection --> StatusIndicator
    ClientConfigSection --> StatusLabel
    ClientConfigSection --> ConfigureButton
    ClientConfigSection --> ConfigureAllButton
    ClientConfigSection --> ManualFoldout
    
    ClientConfigSection --> ConfiguratorList
    ConfiguratorList --> ClientRegistry
    ClientRegistry --> GetAllClients
    
    ConfigureButton --> Configure
    ClientConfigSection --> CheckStatus
```

**Sources:**
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:24-104]()
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:129-152]()

## Configuration Workflow

The auto-configuration process follows different paths depending on the client type (JSON-based or TOML-based).

Title: Auto-Configuration Sequence
```mermaid
sequenceDiagram
    participant User
    participant McpClientConfigSection
    participant IMcpClientConfigurator
    participant ConfigJsonBuilder
    participant FileSystem
    
    User->>McpClientConfigSection: Click "Configure" button
    McpClientConfigSection->>IMcpClientConfigurator: CheckStatus(attemptAutoRewrite=false)
    IMcpClientConfigurator->>FileSystem: Check config file exists
    FileSystem-->>IMcpClientConfigurator: Config status
    IMcpClientConfigurator-->>McpClientConfigSection: McpStatus enum
    
    alt JSON File Configurator (Cursor, VS Code, etc.)
        McpClientConfigSection->>IMcpClientConfigurator: Configure()
        IMcpClientConfigurator->>ConfigJsonBuilder: BuildManualConfigJson(uvPath, client)
        ConfigJsonBuilder->>ConfigJsonBuilder: PopulateUnityNode()<br/>Determine HTTP vs stdio
        ConfigJsonBuilder-->>IMcpClientConfigurator: JSON string
        IMcpClientConfigurator->>FileSystem: Write config.json
        FileSystem-->>IMcpClientConfigurator: Success
        IMcpClientConfigurator->>IMcpClientConfigurator: SetStatus(McpStatus.Configured)
    end
    
    IMcpClientConfigurator-->>McpClientConfigSection: Configuration complete
    McpClientConfigSection->>McpClientConfigSection: UpdateClientStatus()
    McpClientConfigSection->>User: Update UI indicators
```

**Sources:**
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:154-180]()
- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:152-213]()
- [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:16-28]()

## Status Detection System

Each configurator implements status detection to determine if a client is properly configured. The system checks for configuration file existence, validates the configured package source or URL, and detects transport mode.

Title: Status Detection Logic Flow
```mermaid
graph TB
    subgraph "McpClientConfiguratorBase"
        CheckStatusMethod["CheckStatus(bool attemptAutoRewrite)"]
    end
    
    subgraph "JsonFileMcpConfigurator"
        JsonCheckStatus["CheckStatus() override"]
        FileExists{"Config file<br/>exists?"}
        ParseJson["Parse JSON config"]
        ExtractConfig["Extract unityMCP node"]
        ValidateTransport["Determine transport:<br/>args → stdio<br/>url → HTTP"]
        ValidatePath["Compare configured source<br/>vs GetMcpServerPackageSource()"]
        AutoRewrite{"attemptAutoRewrite<br/>== true?"}
        WriteConfig["Configure()"]
    end
    
    subgraph "Status Values"
        NotConfigured["McpStatus.NotConfigured"]
        Configured["McpStatus.Configured"]
        IncorrectPath["McpStatus.IncorrectPath"]
        MissingConfig["McpStatus.MissingConfig"]
    end
    
    CheckStatusMethod --> JsonCheckStatus
    
    JsonCheckStatus --> FileExists
    FileExists -->|No| NotConfigured
    FileExists -->|Yes| ParseJson
    ParseJson --> ExtractConfig
    ExtractConfig -->|Not found| MissingConfig
    ExtractConfig -->|Found| ValidateTransport
    ValidateTransport --> ValidatePath
    ValidatePath -->|Match| Configured
    ValidatePath -->|Mismatch| AutoRewrite
    AutoRewrite -->|Yes| WriteConfig
    AutoRewrite -->|No| IncorrectPath
    WriteConfig --> Configured
```

**Sources:**
- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:160-213]()
- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:113-117]()

### Status Values

| Status | Description | UI Indicator |
|--------|-------------|--------------|
| `NotConfigured` | Config file doesn't exist | Red dot, "Not Configured" |
| `Configured` | Config matches current package source and transport | Green dot, "Configured" |
| `IncorrectPath` | Config exists but package source doesn't match | Yellow dot, "Incorrect Path" |
| `MissingConfig` | Config file exists but missing `unityMCP` entry | Yellow dot, "Missing MCPForUnity Config" |

**Sources:**
- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:160-213]()
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:29-30]()

## Transport Mode Detection

The system detects which transport mode (HTTP vs stdio) a client is configured for.

Title: Transport Detection Flow
```mermaid
graph LR
    subgraph "Status Check Phase"
        CheckStatus["CheckStatus()"]
        ParseConfig["Parse client config"]
        DetectTransport["Detect configured transport:<br/>- args present → Stdio<br/>- url present → HTTP"]
        SetTransport["client.configuredTransport =<br/>ConfiguredTransport enum"]
    end
    
    CheckStatus --> ParseConfig
    ParseConfig --> DetectTransport
    DetectTransport --> SetTransport
```

The system sets `client.configuredTransport` during status checks by examining the configuration structure:
- If `args` array exists → `ConfiguredTransport.Stdio` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:194-194]()
- If `url` field exists → `ConfiguredTransport.Http` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:190-190]()
- Otherwise → `ConfiguredTransport.Unknown` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:168-168]()

**Sources:**
- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:160-213]()

## Configuration Content Generation

Configuration content is generated based on the selected transport mode. The `ConfigJsonBuilder` and `CodexConfigHelper` handle the specific format requirements.

### JSON Configuration (Cursor, VS Code, Windsurf, etc.)

The `ConfigJsonBuilder.BuildManualConfigJson` method [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:16-28]() is responsible for creating the JSON configuration. It calls `PopulateUnityNode` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:38-40]() to fill in the `unityMCP` section of the client's configuration. This method determines whether to configure for HTTP or Stdio transport based on `EditorConfigurationCache.Instance.UseHttpTransport` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:54-54]() and the client's capabilities.

Title: JSON Configuration Content Generation
```mermaid
graph TB
    subgraph "ConfigJsonBuilder.PopulateUnityNode()"
        GetTransportPref["EditorConfigurationCache.<br/>UseHttpTransport"]
        DetermineMode{"useHttpTransport =<br/>clientSupportsHttp && prefValue"}
    end
    
    subgraph "HTTP Mode"
        GetHttpUrl["HttpEndpointUtility.<br/>GetMcpRpcUrl()"]
        SetUrlField["unity[httpProperty] = httpUrl"]
        SetTypeHttp["Set type: 'http'"]
        HandleApiKey["Add API key for remote-hosted mode"]
    end
    
    subgraph "Stdio Mode"
        GetUvxParts["AssetPathUtility.<br/>GetUvxCommandParts()"]
        BuildUvxArgs["BuildUvxArgs():<br/>--from, package"]
        SetDirect["command: uvx<br/>args: ..."]
        SetTypeStdio["Set type: 'stdio'"]
        HandleWindowsEnv["Add SystemRoot for Windows"]
        SetStartupTimeout["Set startup_timeout_sec"]
    end
    
    GetTransportPref --> DetermineMode
    
    DetermineMode -->|HTTP| GetHttpUrl
    GetHttpUrl --> SetUrlField
    SetUrlField --> SetTypeHttp
    SetTypeHttp --> HandleApiKey
    
    DetermineMode -->|Stdio| GetUvxParts
    GetUvxParts --> BuildUvxArgs
    BuildUvxArgs --> SetDirect
    SetDirect --> SetTypeStdio
    SetTypeStdio --> HandleWindowsEnv
    HandleWindowsEnv --> SetStartupTimeout
```

**Sources:**
- [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:49-106]()
- [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:107-124]()
- [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:77-95]()

### TOML Configuration (Codex)

Codex uses TOML format with the `Tommy` library for parsing and generation [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:7-7](). The `CodexConfigHelper.BuildCodexServerBlock` method [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:27-84]() generates the TOML snippet. Similar to JSON configuration, it checks `EditorPrefs.GetBool(EditorPrefKeys.UseHttpTransport, true)` [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:35-35]() to decide between HTTP and Stdio modes.

Title: TOML Configuration Generation for Codex
```mermaid
graph TB
    subgraph "CodexConfigHelper.BuildCodexServerBlock()"
        CreateTables["Create TOML tables:<br/>mcp_servers.unityMCP"]
        GetTransport["EditorPrefs.GetBool<br/>(UseHttpTransport)"]
    end
    
    subgraph "HTTP Configuration"
        SetUrl["unityMCP['url'] = httpUrl"]
        EnableRmcp["EnsureRmcpClientFeature()"]
    end
    
    subgraph "Stdio Configuration"
        GetUvxParts2["GetUvxCommandParts()"]
        SetCommand["unityMCP['command'] = uvx"]
        BuildArgs["Build args TomlArray<br/>(uvx flags, package name, --transport stdio)"]
        AddWindowsEnv["Add SystemRoot to env table for Windows"]
        SetStartupTimeout["Set startup_timeout_sec = 60"]
    end
    
    CreateTables --> GetTransport
    GetTransport -->|HTTP| SetUrl
    SetUrl --> EnableRmcp
    
    GetTransport -->|Stdio| GetUvxParts2
    GetUvxParts2 --> SetCommand
    SetCommand --> BuildArgs
    BuildArgs --> AddWindowsEnv
    AddWindowsEnv --> SetStartupTimeout
```

**Sources:**
- [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:27-84]()
- [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:48-76]()
- [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:38-44]()

## Automatic Version Migration

The `StartupConfigRewrite` service automatically updates configurations once per session if the package version has changed [MCPForUnity/Editor/Services/StartupConfigRewrite.cs:11-16](). This ensures that client configurations always point to the correct version of the `mcp-for-unity` server package, especially after Unity package updates.

Title: Automatic Version Migration Flow
```mermaid
graph TB
    subgraph "StartupConfigRewrite [InitializeOnLoad]"
        StaticCtor["static constructor"]
        DelayCall["EditorApplication.delayCall"]
        RunOnce["RunOnce()"]
    end
    
    subgraph "Migration Logic"
        CheckSessionGuard["Check SESSION_GUARD_KEY"]
        GetConfigurators["McpClientRegistry.All"]
        FilterInstalled["Filter: c.IsInstalled"]
        CheckStatusAndRewrite["CheckStatus(attemptAutoRewrite: true)"]
        SetSessionGuard["Set SESSION_GUARD_KEY"]
    end
    
    StaticCtor --> DelayCall
    DelayCall --> RunOnce
    RunOnce --> CheckSessionGuard
    CheckSessionGuard -->|Not run this session| GetConfigurators
    GetConfigurators --> FilterInstalled
    FilterInstalled --> CheckStatusAndRewrite
    CheckStatusAndRewrite --> SetSessionGuard
    CheckSessionGuard -->|Already run| End
```

This service catches the case where a user updates the MCP for Unity package while the Editor is closed. Without this sweep, stale package versions in client configs would persist until the user manually opens the MCP window [MCPForUnity/Editor/Services/StartupConfigRewrite.cs:13-15](). The service uses `SESSION_GUARD_KEY` to ensure it only runs once per session [MCPForUnity/Editor/Services/StartupConfigRewrite.cs:20-20]().

**Sources:**
- [MCPForUnity/Editor/Services/StartupConfigRewrite.cs:17-60]()
- [MCPForUnity/Editor/Services/StartupConfigRewrite.cs:20-20]()
- [MCPForUnity/Editor/Services/StartupConfigRewrite.cs:11-16]()

---

# Page: Manual Setup

# Manual Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs.meta)
- [MCPForUnity/README.md](MCPForUnity/README.md)
- [README.md](README.md)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/CheckStatusUrlPropertyTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/CheckStatusUrlPropertyTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/CheckStatusUrlPropertyTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/CheckStatusUrlPropertyTests.cs.meta)
- [docs/i18n/README-zh.md](docs/i18n/README-zh.md)

</details>



This page provides manual configuration instructions for connecting MCP clients to Unity MCP when auto-configuration is unavailable or needs customization.

## Overview

Manual configuration involves editing JSON or TOML config files to register the Unity MCP server with your AI client. This is necessary when auto-configuration fails, you need custom environment variables, or you are configuring a client on a remote machine.

The system supports two primary transport options:
- **HTTP Transport** (Default): Connects to the local server (typically `http://localhost:8080/mcp`) [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:22-23]().
- **Stdio Transport**: Launches the server via `uvx` as a subprocess [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:109-112]().

### Configuration Flow: Natural Language to Code Entities

The following diagram bridges the user's intent to the underlying code structures used to generate and validate manual snippets.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'I want to manually configure Cursor'"]
        UserAction["Copy Snippet from UI"]
    end

    subgraph "Code Entity Space"
        McpClientConfigSection["McpClientConfigSection"] -- "calls" --> McpClientConfiguratorBase["McpClientConfiguratorBase"]
        McpClientConfiguratorBase -- "calls" --> ConfigJsonBuilder["ConfigJsonBuilder"]
        McpClientConfiguratorBase -- "calls" --> CodexConfigHelper["CodexConfigHelper"]
        
        McpClientConfigSection
        McpClientConfiguratorBase
        ConfigJsonBuilder
        CodexConfigHelper
    end

    UserIntent --> McpClientConfigSection
    McpClientConfigSection -- "GetManualSnippet()" --> UserAction
```
**Sources:** [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:97-102](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:53](), [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:16-28]()

---

## Configuration File Locations

Each MCP client stores its configuration in specific OS-dependent paths. The `McpClientConfiguratorBase` and its subclasses resolve these paths automatically using `CurrentOsPath()` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:66-73]().

| Client | Windows | macOS | Linux |
|--------|---------|-------|-------|
| **Claude Desktop** | `%APPDATA%\Claude\claude_desktop_config.json` | `~/Library/Application Support/Claude/claude_desktop_config.json` | `~/.config/Claude/claude_desktop_config.json` |
| **Cursor** | `%USERPROFILE%\.cursor\mcp.json` | `~/.cursor/mcp.json` | `~/.cursor/mcp.json` |
| **VS Code** | `%APPDATA%\Code\User\mcp.json` | `~/Library/Application Support/Code/User/mcp.json` | `~/.config/Code/User/mcp.json` |
| **Windsurf** | `%APPDATA%\Windsurf\User\mcp.json` | `~/Library/Application Support/Windsurf/User/mcp.json` | `~/.config/Windsurf/User/mcp.json` |
| **OpenClaw** | `~/.openclaw/openclaw.json` | `~/.openclaw/openclaw.json` | `~/.openclaw/openclaw.json` |
| **Codex** | `~/.codex/config.toml` | `~/.codex/config.toml` | `~/.codex/config.toml` |

**Sources:** [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:35-41](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:66-73](), [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:169-189]()

---

## Transport Configuration Snippets

### 1. HTTP Transport (Recommended)
Most modern clients (Cursor, Windsurf, VS Code) should use the HTTP transport. This allows the Unity Editor to act as the primary host. The `ConfigJsonBuilder` handles the generation of these blocks, including `type` overrides for specific clients [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:61-101]().

**Standard JSON (Cursor, Windsurf):**
```json
{
  "mcpServers": {
    "unityMCP": {
      "url": "http://localhost:8080/mcp"
    }
  }
}
```

**VS Code (requires `type` field):**
```json
{
  "servers": {
    "unityMCP": {
      "type": "http",
      "url": "http://localhost:8080/mcp"
    }
  }
}
```

**Sources:** [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:61-101](), [docs/i18n/README-zh.md:62-83]()

### 2. Stdio Transport (via uvx)
Required for Claude Desktop or environments where HTTP loopback is restricted. The configuration uses `uvx` to launch the `mcpforunityserver` package [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:104-119]().

**macOS/Linux Example:**
```json
{
  "mcpServers": {
    "unityMCP": {
      "command": "uvx",
      "args": ["--from", "mcpforunityserver", "mcp-for-unity", "--transport", "stdio"]
    }
  }
}
```

**Windows Example:**
```json
{
  "mcpServers": {
    "unityMCP": {
      "command": "C:/Users/YOUR_USERNAME/AppData/Local/Microsoft/WinGet/Links/uvx.exe",
      "args": ["--from", "mcpforunityserver", "mcp-for-unity", "--transport", "stdio"]
    }
  }
}
```

**Sources:** [docs/i18n/README-zh.md:89-110](), [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:104-119]()

---

## Client-Specific Implementations

### OpenClaw (Plugin-based)
OpenClaw configuration is unique as it requires the `openclaw-mcp-bridge` plugin. The `OpenClawConfigurator` manages the `plugins.entries` path within `openclaw.json` [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:112-126]().

```json
{
  "plugins": {
    "entries": {
      "openclaw-mcp-bridge": {
        "enabled": true,
        "config": {
          "servers": {
            "unityMCP": {
              "url": "http://localhost:8080/mcp"
            }
          }
        }
      }
    }
  }
}
```
**Sources:** [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:133-157]()

### Codex (TOML-based)
Codex uses TOML instead of JSON. The `CodexConfigHelper` generates the necessary blocks, including an optional `startup_timeout_sec` to allow `uvx` time to download the server package [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:27-84]().

```toml
[mcp_servers.unityMCP]
command = "uvx"
args = ["--from", "mcpforunityserver", "mcp-for-unity", "--transport", "stdio"]
startup_timeout_sec = 60
```
**Sources:** [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:47-76]()

---

## Configuration Validation Logic

The system performs automated validation to ensure the manual configuration matches the current Editor state.

```mermaid
graph TD
    subgraph "Validation Logic"
        CheckStatus["CheckStatus()"] --> UrlsEqual["UrlsEqual()"]
        CheckStatus --> IsInstalled["IsInstalled()"]
    end

    subgraph "Data Flow"
        DiskConfig["Client Config File"] --> CheckStatus
        EditorState["HttpEndpointUtility.GetMcpRpcUrl()"] --> CheckStatus
    end

    CheckStatus -- "Mismatch Found" --> Rewrite["Configure() (Auto-Rewrite)"]
    CheckStatus -- "Match" --> StatusConfigured["McpStatus.Configured"]
```
**Sources:** [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:46](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:86-106](), [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:109-111]()

### Key Validation Functions:
- `CheckStatus(bool attemptAutoRewrite)`: Reads the config file and compares the `url` or `command` against current Editor settings [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:46]().
- `UrlsEqual(string a, string b)`: Normalizes URLs (e.g., handling trailing slashes) to prevent false-negative mismatch reports [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:86-106]().
- `WriteAtomicFile(string path, string contents)`: Ensures configuration writes are thread-safe [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:114]().
- `CheckStatus_DetectsHttp_WhenUrlProperty()`: This test method ensures that `JsonFileMcpConfigurator.CheckStatus` correctly identifies HTTP configurations regardless of whether the URL property is named `url`, `serverUrl`, or `httpUrl` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/CheckStatusUrlPropertyTests.cs:33-43](). This prevents auto-rewrite from incorrectly reconfiguring clients that are already set up with valid HTTP URLs using alternative property names.

**Sources:** [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:46](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:86-106](), [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:114](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/CheckStatusUrlPropertyTests.cs:33-43]()

---

## Troubleshooting Manual Setup

1.  **UV/UVX Not Found**: Ensure `uv` is installed and the path is correctly set in the "Advanced Settings" of the MCP for Unity window [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:56-64]().
2.  **Config Locked**: If changes aren't persisting, check if the `LockCursorConfig` preference is enabled, which prevents the Editor from overwriting client files [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:32-38]().
3.  **Transport Mismatch**: Ensure the client's `type` field (e.g., `stdio` vs `http`) matches the active bridge mode in Unity [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:100-118]().
4.  **Path Traversal Errors**: When manually setting paths for local server folders, ensure they do not contain `..` sequences, as the `AssetPathUtility` will reject them for security [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:42-47]().
5.  **Beta Versions**: If using the beta channel, manual configuration should include the appropriate package source (e.g., `mcpforunityserver>=0.0.0a0`). The `IsBetaPackageSource` function handles these patterns [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:126-148]().

**Sources:** [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:32-38](), [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:42-47](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:56-64](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:126-148]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-bridge.yml](.github/workflows/e2e-bridge.yml)
- [.github/workflows/unity-tests.yml](.github/workflows/unity-tests.yml)
- [Server/tests/e2e/README.md](Server/tests/e2e/README.md)
- [Server/tests/e2e/bridge_smoke.py](Server/tests/e2e/bridge_smoke.py)
- [Server/tests/test_tool_test_symmetry.py](Server/tests/test_tool_test_symmetry.py)
- [tools/local_harness.py](tools/local_harness.py)
- [tools/tests/test_local_harness.py](tools/tests/test_local_harness.py)
- [website/docs/contributing/dev-setup.md](website/docs/contributing/dev-setup.md)
- [website/docs/contributing/testing.md](website/docs/contributing/testing.md)

</details>





This guide covers the development workflow for contributors and maintainers of MCP for Unity. It explains how to set up a development environment, test package changes locally, add new tools, manage versions, and execute releases. For information about deploying the system in production, see [Deployment and Operations](#9). For extending the system with custom tools in end-user projects, see [Custom Tools and Instance Control](#5.12).

---

## Development Environment Setup

### Prerequisites

MCP for Unity development requires:

- **Python 3.10+** with `uv` package manager [.github/workflows/e2e-bridge.yml:81-83]()
- **Unity 2021.3 LTS** or newer (package minimum) [website/docs/contributing/testing.md:11]()
- **Git** for version control
- **Docker** (optional, for cross-version Unity testing) [website/docs/contributing/testing.md:78-86]()

### Python Environment with uv

The server uses `uv` for dependency management. Install `uv` globally via the official installer. Set up the development environment:

```bash
cd Server
uv sync
uv pip install -e ".[dev]"  # Install all dependencies including dev tools
uv run pytest tests/ -v      # Run tests
```

The `Server/uv.lock` file pins exact dependency versions. When modifying `pyproject.toml`, update the lock file with `uv sync`.

### Unity Project Configuration

For testing Unity package changes:

1. Use the provided test project at `TestProjects/UnityMCPTests` [website/docs/contributing/dev-setup.md:27]()
2. Open this project in Unity to run EditMode tests via the Test Runner window [website/docs/contributing/testing.md:41]()
3. Use the local development setup (see [Local Package Deployment](#8.2)) to test changes in-place.

### Directory Structure

| Path | Purpose |
| :--- | :--- |
| `Server/` | Python MCP server, CLI, and FastMCP tool/resource registry [website/docs/contributing/dev-setup.md:26]() |
| `MCPForUnity/` | Unity package: Editor UI, C# tool handlers, and compatibility shims [website/docs/contributing/dev-setup.md:25]() |
| `TestProjects/` | Unity projects used for EditMode/PlayMode testing [website/docs/contributing/dev-setup.md:27]() |
| `tools/` | Release/build helpers, stress tools, and publishing scripts [website/docs/contributing/dev-setup.md:29]() |
| `docs/` | User, contributor, and reference documentation [website/docs/contributing/dev-setup.md:28]() |

**Sources:** [website/docs/contributing/dev-setup.md:23-31]()

For details, see [Development Environment Setup](#8.1).

---

## Local Package Deployment

Testing Unity package changes requires linking the local `MCPForUnity/` folder into a Unity project. For the fastest iteration, set the **Server Source Override** in the Unity Editor's Advanced Settings to your local `Server/` directory [website/docs/contributing/dev-setup.md:49-54]().

For details, see [Local Package Deployment](#8.2).

---

## Package Source Switching

The Unity Editor window and the `mcp_source.py` script support switching between PyPI, Git URLs, and local paths [website/docs/contributing/dev-setup.md:56-62]().

For details, see [Package Source Switching](#8.3).

---

## Testing Framework

The project maintains high coverage across both Python and C# codebases.

### Python Testing
Tests are located in `Server/tests/` and use `pytest`.
- **Symmetry Guard:** The `test_every_tool_module_has_test_coverage` test ensures every tool in `services/tools/` has a corresponding test file [Server/tests/test_tool_test_symmetry.py:56-64]().
- Run all: `cd Server && uv run pytest tests/ -v` [website/docs/contributing/testing.md:19]()

### Unity Testing
Unity tests are located in `TestProjects/UnityMCPTests/Assets/Tests/` [website/docs/contributing/testing.md:36]().
- **EditMode Tests:** Cover tool validation, scene paging, and domain reload resilience [website/docs/contributing/testing.md:38]().
- **Local Headless Harness:** Use `tools/local_harness.py` to boot a headless Hub-licensed Editor against `TestProjects/UnityMCPTests` and run smoke, EditMode, and PlayMode tests in one command [tools/local_harness.py:2-10](). This is the same entrypoint CI uses for the E2E bridge smoke test [.github/workflows/e2e-bridge.yml:1-7]().
- **Multi-version Check:** Use `tools/check-unity-versions.sh` to compile-check across the CI matrix (defined in `tools/unity-versions.json`) [website/docs/contributing/testing.md:73-80]().

For details, see [Testing Framework](#8.4) and [AI-Driven Testing](#8.5).

**Sources:** [Server/tests/test_tool_test_symmetry.py:56-64](), [website/docs/contributing/testing.md:19](), [website/docs/contributing/testing.md:36](), [website/docs/contributing/testing.md:38](), [tools/local_harness.py:2-10](), [website/docs/contributing/testing.md:73-80](), [.github/workflows/e2e-bridge.yml:1-7]()

---

## AI-Driven Testing

The `claude-nl-suite.yml` workflow (not provided in the snippets) uses AI to drive Unity. The `e2e-bridge.yml` workflow provides a deterministic, no-LLM counterpart for basic bridge smoke testing. It boots a headless Unity Editor and drives a fixed sequence of tool calls with exact assertions [Server/tests/e2e/README.md:1-6]().

### E2E Bridge Smoke Test Workflow
```mermaid
graph TD
    A[".github/workflows/e2e-bridge.yml"] --> B{Detect Unity License Secrets};
    B -- unity_ok == 'true' --> C[Install Python MCP Server];
    C --> D[Stage Unity License];
    D --> E[Warm up Project (import Library)];
    E --> F[Run tools/local_harness.py --ci];
    F --> G[Execute Server/tests/e2e/bridge_smoke.py];
    G --> H[Assert Exact Responses];
    H -- Success --> I[Pass];
    H -- Failure --> J[Fail];
    B -- unity_ok != 'true' --> K[Skip E2E Bridge Smoke];
```
The `tools/local_harness.py` script is central to this, providing a unified entry point for booting headless Unity, running tests, and aggregating results [tools/local_harness.py:2-10](). It defines specific exit codes for different failure types, such as bridge unreachable, project compile errors, or missing Unity licenses [tools/local_harness.py:20-34]().

For details, see [AI-Driven Testing](#8.5).

**Sources:** [Server/tests/e2e/README.md:1-6](), [tools/local_harness.py:2-10](), [tools/local_harness.py:20-34]()

---

## Adding New Tools

New tools must be implemented in both the Python server (for MCP exposure) and the Unity Editor (for execution).

### Tool Implementation Mapping

```mermaid
graph TD
    subgraph "Python Server (Server/src/services/tools/)"
        PT["manage_something.py<br/>@mcp_for_unity_tool"]
    end
    
    subgraph "Unity Editor (MCPForUnity/Editor/Tools/)"
        UH["ManageSomething.cs<br/>[McpForUnityTool]"]
        CR["CommandRegistry.cs"]
    end
    
    PT -- "send_with_unity_instance()" --> CR
    CR -- "InvokeCommandAsync" --> UH
    UH -- "HandleCommand(JObject params)" --> UH
```

### Tool Groups
Tools are organized into groups (e.g., `core`, `docs`, `vfx`) [website/docs/contributing/dev-setup.md:100-109](). Tools with `group=None` are meta-tools and always visible. The default enabled group is `core`. Tool visibility can be managed via the **Tools** tab in the Unity Editor window or using the `manage_tools` meta-tool [website/docs/contributing/dev-setup.md:116-149]().

### Documentation Sync
When adding or modifying tools, you must update the `manifest.json` and README files. Use the provided LLM prompt at `tools/UPDATE_DOCS_PROMPT.md` to automate this process.

For a step-by-step guide, see [Adding New Tools](#8.6).

**Sources:** [website/docs/contributing/dev-setup.md:86-98](), [website/docs/contributing/dev-setup.md:100-109](), [website/docs/contributing/dev-setup.md:116-149]()

---

## Version Management and Release Process

### Two-Branch Workflow

MCP for Unity uses a two-branch strategy to maintain stability while allowing rapid iteration:

#### Branch Roles and Code Flow

```mermaid
graph LR
    subgraph "Development Cycle (beta)"
        FeaturePR["Feature PR<br/>(to beta)"]
        BetaBranch["beta branch<br/>Integration"]
        BetaRelease["beta-release.yml<br/>Auto PyPI pre-release"]
    end
    
    subgraph "Stable Release (main)"
        PromotionPR["Promotion PR<br/>(beta to main)"]
        MainBranch["main branch<br/>Stable"]
        ReleaseWorkflow["release.yml<br/>Manual dispatch"]
        StableRelease["PyPI/Docker/GitHub<br/>Stable release"]
    end
    
    FeaturePR --> BetaBranch
    BetaBranch --> BetaRelease
    BetaBranch --> PromotionPR
    PromotionPR --> MainBranch
    MainBranch --> ReleaseWorkflow
    ReleaseWorkflow --> StableRelease
```

#### Beta Branch
- **Purpose:** Integration branch where feature PRs land. PRs should branch off `beta` [website/docs/contributing/dev-setup.md:8]().
- **Versioning:** Unity package uses `-beta.N` suffix (e.g., `9.4.0-beta.1`).
- **Auto-release:** Each push to `beta` triggers the `beta-release.yml` workflow, which increments the beta number and publishes to PyPI as a pre-release.

#### Main Branch
- **Purpose:** Stable releases matching production tags.
- **Manual release:** Triggered via the `release.yml` workflow dispatch on the `main` branch.

### Version Synchronization
The `tools/update_versions.py` script synchronizes the version string across the entire repository:
- `MCPForUnity/package.json`
- `Server/pyproject.toml`
- `manifest.json`
- `README.md` and internationalized docs

### Release Workflow
1. **Unity Tests Gate:** CI runs full tests on the `beta` branch.
2. **Merge:** The workflow merges `beta` into `main`.
3. **Version Bump:** Suffixes are stripped (e.g., `-beta.1` removed) and the version is bumped according to the user input (patch, minor, major).
4. **Tagging:** A Git tag (e.g., `v9.4.0`) is created.

For details, see [Version Management and Release Process](#8.7).

**Sources:** [website/docs/contributing/dev-setup.md:8](), [tools/update_versions.py:1-42]()

---

## Documentation Website

The documentation website is built using Docusaurus and located under the `website/` directory. It includes user guides, contributor documentation, and automatically generated tool references.

### Structure
- `website/docs/`: Contains Markdown files for documentation pages.
- `website/sidebars.js`: Defines the navigation structure of the documentation.
- `tools/generate_docs_reference.py`: This script automatically generates reference documentation for tools and resources from the codebase, ensuring the documentation stays in sync with the latest API.

### Deployment
The `docs-deploy.yml` GitHub Actions workflow handles the deployment of the documentation site. It builds the Docusaurus site and, on pushes to the `beta` branch, deploys it to GitHub Pages.

For details, see [Documentation Website](#8.8).

**Sources:** [website/docs/contributing/testing.md:113]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/compile-check.yml](.github/workflows/compile-check.yml)
- [.github/workflows/e2e-bridge.yml](.github/workflows/e2e-bridge.yml)
- [.github/workflows/unity-tests.yml](.github/workflows/unity-tests.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Server/tests/e2e/README.md](Server/tests/e2e/README.md)
- [Server/tests/e2e/bridge_smoke.py](Server/tests/e2e/bridge_smoke.py)
- [Server/tests/test_tool_test_symmetry.py](Server/tests/test_tool_test_symmetry.py)
- [tools/compile-check.sh](tools/compile-check.sh)
- [tools/compile-defines.txt](tools/compile-defines.txt)
- [tools/compile-refs/Editor.txt](tools/compile-refs/Editor.txt)
- [tools/compile-refs/Runtime.txt](tools/compile-refs/Runtime.txt)
- [tools/local_harness.py](tools/local_harness.py)
- [tools/tests/test_local_harness.py](tools/tests/test_local_harness.py)
- [website/docs/contributing/dev-setup.md](website/docs/contributing/dev-setup.md)
- [website/docs/contributing/testing.md](website/docs/contributing/testing.md)

</details>



This document describes how to set up a local development environment for contributing to Unity MCP. It covers prerequisites, repository structure, development tools, and the initial setup workflow. For deploying local changes to Unity, see [Local Package Deployment](8.2). For testing strategies, see [Testing Framework](8.4).

## Prerequisites

### Required Software

Unity MCP development requires the following tools:

| Software | Minimum Version | Purpose | Installation |
|----------|----------------|---------|--------------|
| **Python** | 3.10+ | Server implementation | [python.org](https://www.python.org) |
| **uv** | Latest | Python package manager | [astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/) |
| **Unity Editor** | 2021.3 LTS+ | Testing Unity integration | [unity.com/download](https://unity.com/download) |
| **Git** | 2.0+ | Version control | [git-scm.com](https://git-scm.com) |

**Python and uv Installation:**

The Python server uses `uv` as the package manager. After installing Python 3.10+:

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify installation:
```bash
python --version  # Should be 3.10 or higher
uv --version
```

### Unity Version Matrix
The project maintains compatibility across several Unity versions. The single source of truth for these versions is `tools/unity-versions.json` [website/docs/contributing/testing.md:79-82]().

| Role | Version | Notes |
|------|---------|-------|
| **Floor** | 2021.3.45f2 | Minimum supported version [.github/workflows/e2e-bridge.yml:28]() |
| **Default** | 6000.0.75f1 | Current Unity 6 target [tools/local_harness.py:95-97]() |

**Sources:** [website/docs/contributing/testing.md:71-83](), [CLAUDE.md:143-149](), [.github/workflows/e2e-bridge.yml:27-29]()

## Repository Structure

### Repository Layout

```mermaid
graph TB
    Root["unity-mcp"]
    
    subgraph UnityPackage["Unity Package (com.coplaydev.unity-mcp)"]
        MCPForUnity["MCPForUnity/"]
        EditorDir["Editor/"]
        RuntimeDir["Runtime/"]
        Tools["Tools/"]
        Resources["Resources/"]
        
        MCPForUnity --> EditorDir
        MCPForUnity --> RuntimeDir
        EditorDir --> Tools
        EditorDir --> Resources
    end
    
    subgraph PythonServer["Python Server (mcpforunityserver)"]
        ServerDir["Server/"]
        SrcDir["src/"]
        ServicesDir["services/"]
        ToolsDir["tools/"]
        ResourcesDir["resources/"]
        TransportDir["transport/"]
        CLIDir["cli/"]
        
        ServerDir --> SrcDir
        SrcDir --> ServicesDir
        ServicesDir --> ToolsDir
        ServicesDir --> ResourcesDir
        SrcDir --> TransportDir
        SrcDir --> CLIDir
    end
    
    subgraph DevScripts["Development Scripts"]
        ToolsDir2["tools/"]
        LocalHarness["local_harness.py"]
        CheckUnity["check-unity-versions.sh"]
        
        ToolsDir2 --> LocalHarness
        ToolsDir2 --> CheckUnity
    end
    
    Root --> MCPForUnity
    Root --> ServerDir
    Root --> ToolsDir2
```

### Key Directories and Files

**MCPForUnity/** - The Unity package containing Editor UI, C# tool handlers, and compatibility shims [website/docs/contributing/dev-setup.md:25]().
- `Editor/Tools/` - C# side of MCP tools [website/docs/contributing/dev-setup.md:90-91]().
- `Runtime/Helpers/Unity*Compat.cs` - Version-specific API shims [CLAUDE.md:143-147]().

**Server/** - Python MCP server implementation [website/docs/contributing/dev-setup.md:26]().
- `src/services/tools/` - Python tool definitions using `@mcp_for_unity_tool` [CLAUDE.md:66-70]().
- `src/services/resources/` - Python resource definitions using `@mcp_for_unity_resource` [CLAUDE.md:95-96]().

**tools/** - Release and build helpers [website/docs/contributing/dev-setup.md:29]().
- `local_harness.py` - Headless test harness for smoke and EditMode/PlayMode tests [tools/local_harness.py:2-10]().
- `check-unity-versions.sh` - Compile-check across the CI matrix locally [CLAUDE.md:148-149]().

**Sources:** [website/docs/contributing/dev-setup.md:23-30](), [CLAUDE.md:21-36](), [tools/local_harness.py:1-12]()

## Initial Setup

### Cloning and Branching

```bash
git clone https://github.com/CoplayDev/unity-mcp.git
cd unity-mcp
git checkout beta
```
**Note:** Always branch off `beta` for PRs; `main` is reserved for stable releases [website/docs/contributing/dev-setup.md:8-9]().

### Python Server Setup

The Python server uses `uv` for dependency management.

```bash
cd Server
uv sync
uv pip install -e ".[dev]"
```
Verify the setup by running unit tests:
```bash
uv run pytest tests/ -v --tb=short
```
**Sources:** [website/docs/contributing/dev-setup.md:38-43](), [.github/workflows/python-tests.yml:47-52]()

### Unity Package Setup

Open `TestProjects/UnityMCPTests` in the Unity Editor. This project is configured to use the local `MCPForUnity` package via a `file:` reference in its manifest [website/docs/contributing/dev-setup.md:27]().

## Unity Configuration & Debugging

### Editor Preferences
The package uses `EditorPrefs` for persistence. Key developer settings in **Window > MCP for Unity > Settings > Advanced Settings** include:

- **Server Source Override**: Redirects the bridge to use a local `Server/` directory path [website/docs/contributing/dev-setup.md:53]().
- **Dev Mode (Force fresh server install)**: Adds `--refresh` to `uvx` commands so changes are picked up on every server start [website/docs/contributing/dev-setup.md:54]().

### Connection Debugging
- **Stdio Mode**: Single-agent only. Separate Python process per client. Legacy TCP bridge to Unity [CLAUDE.md:39]().
- **HTTP Mode**: Multi-agent ready. Shared Python server with WebSocket hub at `/hub/plugin` [CLAUDE.md:40-41]().

## Testing Framework

### Python Tests
Python tests are located in `Server/tests/` and cover tool logic and transport protocols [website/docs/contributing/testing.md:15-16]().
```bash
cd Server && uv run pytest tests/ -v
```

### Unity Tests
Unity tests are located in `TestProjects/UnityMCPTests/Assets/Tests/` [website/docs/contributing/testing.md:36]().
- **EditMode**: Tool validation, parser edge cases, domain reload resilience [website/docs/contributing/testing.md:38]().
- **PlayMode**: Integration smoke tests [website/docs/contributing/testing.md:39]().

### Headless Harness
The `tools/local_harness.py` script allows running the full test suite (smoke + EditMode + PlayMode) from the command line [tools/local_harness.py:5-7]().
```bash
python tools/local_harness.py --legs smoke,editmode,playmode --project-path TestProjects/UnityMCPTests
```

**Sources:** [website/docs/contributing/testing.md:9-53](), [tools/local_harness.py:35-53](), [.github/workflows/python-tests.yml:53-62]()

## Code Entity Association

The following diagram maps the logical components of the system to their specific code entities.

```mermaid
graph LR
    subgraph "Python Entity Space"
        ToolDec["@mcp_for_unity_tool"] -->|"Defines"| ToolImpl["Server/src/services/tools/"]
        ResDec["@mcp_for_unity_resource"] -->|"Defines"| ResImpl["Server/src/services/resources/"]
        CLICmd["@click.command"] -->|"Defines"| CLIImpl["Server/src/cli/commands/"]
    end

    subgraph "C# Entity Space"
        ToolAttr["[McpForUnityTool]"] -->|"Handles"| CSTool["MCPForUnity/Editor/Tools/"]
        ResAttr["[McpForUnityResource]"] -->|"Handles"| CSRes["MCPForUnity/Editor/Resources/"]
        BootCI["McpCiBoot.StartStdioForCi"] -->|"Boots"| CSBridge["MCPForUnity/Editor/Transport/"]
    end

    subgraph "Transport & Bridge"
        ToolImpl -->|"WebSocket/HTTP"| CSTool
        CLIImpl -->|"HTTP run_command"| CSTool
    end
```
**Sources:** [CLAUDE.md:27-36](), [CLAUDE.md:66-83](), [CLAUDE.md:95-117](), [tools/local_harness.py:85-85]()

### Version Matrix Association
The following diagram describes how Unity versions are resolved for testing in the development environment.

```mermaid
graph TD
    VJSON["tools/unity-versions.json"] -->|"Reads defaultVersion"| LH["tools/local_harness.py"]
    LH -->|"Probes Binary"| Hub["Unity Hub Path Discovery"]
    LH -->|"Parses Version"| Project["ProjectVersion.txt"]
    Project -->|"Match"| LH
    LH -->|"Boot Headless"| Unity["Unity Editor Process"]
```
**Sources:** [tools/local_harness.py:168-195](), [tools/local_harness.py:80-99](), [website/docs/contributing/testing.md:79-82]()

---

# Page: Local Package Deployment

# Local Package Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Services/IPackageDeploymentService.cs](MCPForUnity/Editor/Services/IPackageDeploymentService.cs)
- [MCPForUnity/Editor/Services/IPackageDeploymentService.cs.meta](MCPForUnity/Editor/Services/IPackageDeploymentService.cs.meta)
- [MCPForUnity/Editor/Services/MCPServiceLocator.cs](MCPForUnity/Editor/Services/MCPServiceLocator.cs)
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs](MCPForUnity/Editor/Services/PackageDeploymentService.cs)
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs.meta](MCPForUnity/Editor/Services/PackageDeploymentService.cs.meta)
- [MCPForUnity/Runtime/Helpers.meta](MCPForUnity/Runtime/Helpers.meta)
- [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs.meta](MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs.meta)

</details>



## Purpose and Scope

This document details the local deployment workflow for testing changes to the `MCPForUnity` package in-place. While the system primarily supports installation via PyPI or Git URLs, rapid iteration during development often requires direct modification of the package files within a Unity project's cache.

The core of this workflow is the `PackageDeploymentService`, which manages the synchronization between a local source repository and the Unity Package Manager's resolved path, providing automated backup and restoration to prevent project corruption.

---

## Service Architecture

The local deployment system is centered around the `PackageDeploymentService` [MCPForUnity/Editor/Services/PackageDeploymentService.cs:10-12](), which is accessible via the `MCPServiceLocator` [MCPForUnity/Editor/Services/MCPServiceLocator.cs:35-35](). It interacts with the Unity Editor's `EditorPrefs` for state persistence and the `AssetDatabase` for triggering re-imports after file operations.

### Deployment Entity Mapping

Title: Local Deployment Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Source Repository"]
        Target["Unity Package Cache"]
        Backup["Backup Storage"]
    end

    subgraph "Code Entity Space (C#)"
        PDS["PackageDeploymentService"]
        EPK["EditorPrefKeys"]
        APU["AssetPathUtility"]
        ML["McpLog"]
        
        PDS -- "Source Path (GetStoredSourcePath)" --> EPK["PackageDeploySourcePath"]
        PDS -- "Target Path (GetTargetPath)" --> APU["GetMcpPackageRootPath"]
        PDS -- "Backup Path (GetLastBackupPath)" --> EPK["PackageDeployLastBackupPath"]
    end

    Source -.-> PDS
    Target -.-> PDS
    Backup -.-> PDS
```

**Sources:**
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:14-15]()
- [MCPForUnity/Editor/Services/MCPServiceLocator.cs:35-35]()
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:20-20]()
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:80-80]()
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:34-67]()
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:78-81]()

---

## Deployment Workflow

The deployment process involves three distinct phases: Validation, Backup, and Replacement. This workflow ensures that the original package state is preserved before any local modifications are applied.

### Deployment Logic Flow

Title: Package Deployment Logic Flow
```mermaid
sequenceDiagram
    participant UI as "McpAdvancedSection"
    participant PDS as "PackageDeploymentService"
    participant FS as "FileSystem"
    participant AD as "AssetDatabase"

    UI->>PDS: "DeployFromStoredSource()"
    PDS->>PDS: "GetStoredSourcePath()"
    PDS->>PDS: "GetTargetPath()"
    
    Note over PDS: Validation Phase
    PDS->>PDS: "ValidateSource(sourcePath)"
    
    Note over PDS: Backup Phase
    PDS->>FS: "CreateBackup(targetPath)"
    FS-->>PDS: "backupPath"
    
    Note over PDS: Replacement Phase
    PDS->>PDS: "CopyCoreFolders(source, target)"
    PDS->>FS: "ReplaceDirectory(Editor)"
    PDS->>FS: "ReplaceDirectory(Runtime)"
    
    PDS->>AD: "Refresh(ForceUpdate)"
    PDS-->>UI: "PackageDeploymentResult (Success)"
```

**Sources:**
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:89-138]()
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:179-183]()
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:126-126]()

### Implementation Details

| Operation | Implementation | Description |
|:---|:---|:---|
| **Target Resolution** | `GetTargetPath()` | Uses `UnityEditor.PackageManager.PackageInfo.FindForAssembly` to locate the absolute path of the installed package. [MCPForUnity/Editor/Services/PackageDeploymentService.cs:34-67]() |
| **Source Validation** | `ValidateSource()` | Ensures the source directory contains both `Editor` and `Runtime` folders before proceeding. [MCPForUnity/Editor/Services/PackageDeploymentService.cs:207-227]() |
| **Directory Replacement** | `ReplaceDirectory()` | Deletes the destination directory and performs a recursive copy from the source. [MCPForUnity/Editor/Services/PackageDeploymentService.cs:188-205]() |
| **State Persistence** | `EditorPrefs` | Stores the last backup path, target path, and source path to enable one-click restoration. [MCPForUnity/Editor/Services/PackageDeploymentService.cs:122-125]() |

---

## Restoration Workflow

The restoration workflow allows developers to revert the package to its original state (or a previous deployment state) by swapping the backup contents back into the target directory.

### Restoration Logic Flow

Title: Package Restoration Logic Flow
```mermaid
graph LR
    subgraph "Backup Store"
        B_ED["Backup/Editor"]
        B_RT["Backup/Runtime"]
    end

    subgraph "PackageDeploymentService::RestoreLastBackup"
        RD["ReplaceDirectory()"]
    end

    subgraph "Unity Project (Target)"
        T_ED["Packages/com.coplaydev.unity-mcp/Editor"]
        T_RT["Packages/com.coplaydev.unity-mcp/Runtime"]
    end

    B_ED --> RD
    B_RT --> RD
    RD -- "Delete & Copy" --> T_ED
    RD -- "Delete & Copy" --> T_RT
```

**Sources:**
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:140-177]()
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:188-205]()

---

## Development Harness Integration

For automated testing, the `tools/local_harness.py` script can boot a headless Unity instance and run tests against the deployed package. This is used in CI to verify the bridge contract without manual intervention.

### Headless Test Leg Execution

Title: Local Harness Test Leg Execution
```mermaid
graph TD
    subgraph "Python Harness Space"
        LH["local_harness.py"]
        SMOKE["Leg: smoke"]
        EDIT["Leg: editmode"]
        PLAY["Leg: playmode"]
    end

    subgraph "Unity Code Entity Space"
        BOOT["McpCiBoot.StartStdioForCi"]
        UTR["Unity Test Runner"]
    end

    LH -- "subprocess.Popen" --> BOOT
    LH -- "leg: smoke" --> SMOKE
    LH -- "leg: editmode" --> EDIT
    LH -- "leg: playmode" --> PLAY
    
    SMOKE -- "JSON-RPC" --> BOOT
    EDIT -- "Wire Protocol" --> UTR
    PLAY -- "Wire Protocol" --> UTR
```

**Sources:**
- [tools/local_harness.py:84-85]()
- [tools/local_harness.py:37-39]()
- [tools/local_harness.py:148-164]()

---

## Best Practices for Local Testing

1.  **Auto-Start Configuration**: When iterating on bridge changes, enable "Auto-Start Server on Editor Load" in the Advanced section. This ensures the bridge attempts to maintain connectivity during domain reloads or asset refreshes.
2.  **Debug Logging**: Enable "Debug Logging" to monitor the deployment service's activity and bridge communication in the Unity Console. [MCPForUnity/Editor/Services/PackageDeploymentService.cs:131-131]()
3.  **Verify Target Path**: Always check the target display path before deploying to ensure you are modifying the correct project instance. [MCPForUnity/Editor/Services/PackageDeploymentService.cs:69-76]()
4.  **Manual Refresh**: If Unity does not immediately recognize changes after a "Success" message, use `AssetDatabase.Refresh`, which is automatically triggered by the service. [MCPForUnity/Editor/Services/PackageDeploymentService.cs:126-126]()
5.  **Headless Verification**: Use `python tools/local_harness.py --legs smoke` to verify the bridge connectivity after a local deployment. [tools/local_harness.py:41-42]()

**Sources:**
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:126-126]()
- [tools/local_harness.py:37-39]()
- [MCPForUnity/Editor/Services/PackageDeploymentService.cs:131-131]()

---

# Page: Package Source Switching

# Package Source Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/mcp-source/SKILL.md](.claude/skills/mcp-source/SKILL.md)
- [MCPForUnity/Editor/Helpers/McpLog.cs](MCPForUnity/Editor/Helpers/McpLog.cs)
- [MCPForUnity/Editor/Helpers/Response.cs](MCPForUnity/Editor/Helpers/Response.cs)
- [MCPForUnity/Editor/Helpers/TelemetryHelper.cs](MCPForUnity/Editor/Helpers/TelemetryHelper.cs)
- [MCPForUnity/Editor/Migrations/LegacyServerSrcMigration.cs](MCPForUnity/Editor/Migrations/LegacyServerSrcMigration.cs)
- [MCPForUnity/Editor/Resources/Tests/GetTests.cs](MCPForUnity/Editor/Resources/Tests/GetTests.cs)
- [MCPForUnity/Editor/Services/BridgeControlService.cs](MCPForUnity/Editor/Services/BridgeControlService.cs)
- [MCPForUnity/Editor/Services/EditorStateCache.cs](MCPForUnity/Editor/Services/EditorStateCache.cs)
- [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs](MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs)
- [MCPForUnity/Editor/Services/IPackageUpdateService.cs](MCPForUnity/Editor/Services/IPackageUpdateService.cs)
- [MCPForUnity/Editor/Services/IPackageUpdateService.cs.meta](MCPForUnity/Editor/Services/IPackageUpdateService.cs.meta)
- [MCPForUnity/Editor/Services/PackageUpdateService.cs](MCPForUnity/Editor/Services/PackageUpdateService.cs)
- [MCPForUnity/Editor/Services/PackageUpdateService.cs.meta](MCPForUnity/Editor/Services/PackageUpdateService.cs.meta)
- [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs.meta](MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs.meta)
- [mcp_source.py](mcp_source.py)
- [tools/prepare_unity_asset_store_release.py](tools/prepare_unity_asset_store_release.py)

</details>



## Purpose and Scope

Package Source Switching allows developers and advanced users to override the default PyPI source for the MCP server Python package (`mcpforunityserver`) with alternative sources such as Git URLs, local filesystem paths, or custom package specifications. This is primarily used for local development, testing pre-release versions, or working with forked repositories.

This page documents the `GitUrlOverride` system, auto-correction logic for local paths, and integration with client configurators. For information about the broader development workflow, see [Development Environment Setup](). For deployment and package management, see [Distribution Channels]().

---

## Package Source Types

The system supports four types of package sources, resolved in priority order:

| Source Type | Example | Use Case |
|-------------|---------|----------|
| **Local Path** | `/Users/dev/unity-mcp/Server` or `file:///path/to/Server` | Active local development |
| **Git URL** | `git+https://github.com/CoplayDev/unity-mcp@beta#subdirectory=Server` | Testing branches or forks |
| **PyPI Version Pin** | `mcpforunityserver==9.5.3` | Stable releases (default for non-prerelease packages) |
| **PyPI Prerelease Range** | `mcpforunityserver>=0.0.0a0` | Beta/prerelease packages (default for prerelease versions) |

The package source is stored in the `GitUrlOverride` EditorPref [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:30]() and resolved via `AssetPathUtility.GetMcpServerPackageSource()` [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:212-245]().

**Sources:** [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:30](), [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:212-245]()

---

## Package Source Resolution Flow

The resolution logic ensures that overrides are prioritized, and in their absence, the system defaults to a PyPI package reference based on the current Unity package version.

### Logic Flow Diagram
```mermaid
flowchart TD
    Start["AssetPathUtility.GetMcpServerPackageSource()"]
    CheckOverride{"GitUrlOverride<br/>EditorPref set?"}
    
    ResolveLocal["AssetPathUtility.ResolveLocalServerPath()"]
    CheckPyproject{"pyproject.toml<br/>exists?"}
    CheckServerSubdir{"Server/pyproject.toml<br/>exists?"}
    AutoCorrect["Auto-correct to<br/>Server/ subdirectory"]
    ReturnOverride["Return override value"]
    
    GetVersion["AssetPathUtility.GetPackageVersion()"]
    CheckPrerelease{"Is prerelease<br/>version?"}
    
    ReturnPrerelease["Return<br/>mcpforunityserver>=0.0.0a0"]
    ReturnPinned["Return<br/>mcpforunityserver==VERSION"]
    
    Start --> CheckOverride
    CheckOverride -->|Yes| ResolveLocal
    CheckOverride -->|No| GetVersion
    
    ResolveLocal --> CheckPyproject
    CheckPyproject -->|Yes| ReturnOverride
    CheckPyproject -->|No| CheckServerSubdir
    CheckServerSubdir -->|Yes| AutoCorrect
    CheckServerSubdir -->|No| ReturnOverride
    AutoCorrect --> ReturnOverride
    
    GetVersion --> CheckPrerelease
    CheckPrerelease -->|Yes| ReturnPrerelease
    CheckPrerelease -->|No| ReturnPinned
```

**Sources:** [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:212-245](), [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:254-298]()

---

## Auto-Correction for Local Paths

When a local filesystem path is provided, the system validates that it points to a directory containing `pyproject.toml` (the Python package root). If the path instead points to the repository root (common when developers select the `unity-mcp` folder), the system automatically corrects it to the `Server/` subdirectory.

### Auto-Correction Logic

The `ResolveLocalServerPath()` function [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:254-298]() performs the following checks:

1.  **Skip non-filesystem paths**: HTTP(S), Git, SSH, and PyPI package references are returned unchanged [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:262-265]().
2.  **Check for `pyproject.toml`**: If found at the provided path, return as-is (already correct) [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:275-278]().
3.  **Check `Server/pyproject.toml`**: If found in a subdirectory, auto-correct to that path and log the change via `McpLog.Info` [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:288-291]().
4.  **Otherwise**: Return the original path (uvx will report an error if invalid) [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:297]().

The `file://` prefix is preserved if present, and the auto-correction is logged to the console for transparency.

### Implementation Details

The auto-correction is integrated at multiple points:

1.  **UI Input** [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:191-210](): When the user types or pastes a path in the Advanced Settings text field, the `gitUrlOverride.RegisterValueChangedCallback` applies the correction before persisting.
2.  **Browse Dialog** [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:410-422](): When the user clicks "Select" and picks a folder, the path is corrected before display.
3.  **Package Source Getter** [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:216-226](): When `GetMcpServerPackageSource()` reads the override, it re-applies correction to catch cases where EditorPrefs was modified externally.

**Sources:** [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:254-298](), [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:191-210](), [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:410-422]()

---

## Advanced Settings UI

The package source override is configured via the **Advanced Settings** section in the MCP for Unity Editor Window [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml:16-23]().

### UI Components

| Element | Name | Type | Description |
|---------|------|------|-------------|
| **Text Field** | `git-url-override` | `TextField` | Editable field for entering the server source path/URL. |
| **Select Button** | `browse-git-url-button` | `Button` | Opens a folder picker dialog for local paths. |
| **Clear Button** | `clear-git-url-button` | `Button` | Clears the override and reverts to default behavior. |

The text field uses `RegisterValueChangedCallback` to automatically apply correction and persist changes to EditorPrefs without requiring manual confirmation [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:191-210]().

### UI Event Flow Diagram
```mermaid
sequenceDiagram
    participant User
    participant TextField as "git-url-override (TextField)"
    participant Section as "McpAdvancedSection"
    participant Resolver as "AssetPathUtility.ResolveLocalServerPath()"
    participant EditorPrefs
    participant Window as "MCPForUnityEditorWindow"
    
    User->>TextField: Type or paste path
    TextField->>Section: ValueChangedCallback
    Section->>Resolver: ResolveServerPath(newValue)
    Resolver-->>Section: Corrected path
    Section->>TextField: SetValueWithoutNotify(corrected)
    Section->>EditorPrefs: SetString(GitUrlOverride)
    Section->>Window: OnGitUrlChanged event
    Window->>Window: Refresh Client Config UI
```

When the value changes, the section fires `OnGitUrlChanged` [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:49](), which triggers the main editor window to refresh the Client Configuration section [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:266-267]().

**Sources:** [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml:16-23](), [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:49](), [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:191-210](), [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs:266-271]()

---

## Integration with Client Configurators

The package source is used by client configurators when generating MCP configuration files. Each configurator constructs `uvx` command arguments that include the package source via centralized helper functions.

### Configuration Builders

#### JSON-Based Clients (Cursor, VS Code, Windsurf, etc.)

The `ConfigJsonBuilder` class [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:102-119]() constructs `uvx` args arrays for stdio mode:

```json
["--from", "PACKAGE_SOURCE", "mcp-for-unity", "--transport", "stdio"]
```

The builder calls `AssetPathUtility.GetUvxCommandParts()` [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:105-107]() to retrieve the correct `fromUrl` and `packageName` based on current settings.

#### TOML-Based Clients (Codex)

The `CodexConfigHelper` class [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:53-59]() similarly constructs args as a `TomlArray`:

```toml
[mcp_servers.unityMCP]
command = "uvx"
args = ["--from", "PACKAGE_SOURCE", "mcp-for-unity", "--transport", "stdio"]
```

Both builders respect the override value from `AssetPathUtility.GetMcpServerPackageSource()`.

**Sources:** [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:102-119](), [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:53-59](), [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:105-107]()

---

## Dev Mode Flags and Cache Behavior

The package source interacts with `uvx` cache behavior through the `GetUvxDevFlagsList()` and `ShouldForceUvxRefresh()` logic [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:434-444]():

-   **Explicit DevModeForceServerRefresh toggle**: When enabled in Advanced Settings [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:31](), it adds `--no-cache --refresh` flags to the command [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:461-470]().
-   **Auto-detection for local paths**: When `GitUrlOverride` contains a local filesystem path, force refresh is automatically enabled to avoid stale cached builds while iterating on Python code [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:440-443]().

**Sources:** [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:434-444](), [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:461-470](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:31]()

---

## Validation and Status Detection

Client configurators use the package source to validate existing configurations and detect version mismatches. The `GetExpectedPackageSourceForValidation()` method [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:113-117]() returns the package source that should be present in a correctly configured client.

### Beta vs Stable Detection

The `IsBetaPackageSource()` helper [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:126-148]() identifies prerelease sources using regex and string patterns:
-   **PyPI beta format**: `==\d+\.\d+\.\d+b\d+` (e.g., `9.4.0b20250203`) [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:133-134]().
-   **PyPI prerelease range**: Contains `>=0.0.0a0` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:137-138]().
-   **Git beta references**: Contains `@beta` or `-beta` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:141-145]().

This allows the system to detect when a client is configured for a different release channel than the currently installed package.

**Sources:** [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:113-117](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:126-148]()

---

## Thread Safety Considerations

The package source resolution functions read from `EditorPrefs`, which is not thread-safe. To support background thread usage (e.g., in async configuration tasks), the system provides overloads that accept pre-captured values:

-   `AssetPathUtility.GetBetaServerFromArgsList(string gitUrlOverride, string packageSource)` [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:394-426]().

Callers on the main thread capture the values, then pass them to async tasks. This pattern is essential for configurators that perform filesystem I/O off the main thread while still needing to know the correct `uvx` arguments.

**Sources:** [MCPForUnity/Editor/Helpers/AssetPathUtility.cs:394-426]()

---

## `mcp_source.py` Utility Script

The `mcp_source.py` script [mcp_source.py:1-176]() provides a command-line interface to easily switch the MCP for Unity package source in a Unity project's `Packages/manifest.json`. This is particularly useful for developers working on the MCP itself, allowing them to switch between upstream releases, their remote branch, or a local development checkout.

### Usage

The script can be run with optional arguments to specify the manifest path, repository root, or a non-interactive choice.
```bash
python mcp_source.py [--manifest /abs/path/to/manifest.json] [--repo /abs/path/to/unity-mcp] [--choice 1|2|3|4]
```
[mcp_source.py:6-9]()

### Choices

The script offers four choices for the package source:

1.  **Upstream main**: `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main` [mcp_source.py:95]()
2.  **Upstream beta**: `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#beta` [mcp_source.py:96]()
3.  **Your remote current branch**: Derived from `origin` and the current branch [mcp_source.py:108-109]()
4.  **Local repo workspace**: `file:` URL to `MCPForUnity` in your checkout [mcp_source.py:110-111]()

### Core Logic

The script performs the following steps:

1.  **Argument Parsing**: Parses command-line arguments for manifest path, repo root, and choice [mcp_source.py:115-123]().
2.  **Git Context Detection**:
    *   `detect_repo_root()`: Determines the root of the `unity-mcp` repository, preferring the git toplevel from the script's directory [mcp_source.py:49-59]().
    *   `detect_branch()`: Gets the current Git branch name [mcp_source.py:61]().
    *   `detect_origin()`: Retrieves the remote `origin` URL and normalizes it to HTTPS format for Unity's Git URL scheme [mcp_source.py:65-67](), [mcp_source.py:38-46]().
3.  **Manifest Discovery**: `find_manifest()` locates the `Packages/manifest.json` file, searching upwards from the current working directory if not explicitly provided [mcp_source.py:70-80]().
4.  **Option Building**: `build_options()` constructs the list of available package source URLs based on the detected Git context [mcp_source.py:94-112]().
5.  **User Interaction/Choice**: Prompts the user to select a source or uses the `--choice` argument for non-interactive execution [mcp_source.py:144-155]().
6.  **Manifest Update**:
    *   Reads the `manifest.json` file [mcp_source.py:160]().
    *   Updates the `com.coplaydev.unity-mcp` dependency with the chosen URL [mcp_source.py:167-168]().
    *   Writes the modified `manifest.json` back to disk [mcp_source.py:169-170]().
7.  **Reporting**: Informs the user about the changes and reminds them to refresh the Unity Package Manager [mcp_source.py:171-172]().

### `mcp-source` Skill for AI Clients

The `mcp-source` skill [mcp_source.py:1-176]() is designed for AI clients to interact with this package source switching functionality. It outlines the steps an AI client should take to parse arguments, detect repository context, discover Unity projects, build package URLs, and update manifests. This skill leverages tools like `Bash`, `Read`, `Edit`, `ReadMcpResourceTool`, and `ListMcpResourcesTool` to perform its operations [mcp_source.py:10-11]().

**Sources:** [mcp_source.py:1-176](), [.claude/skills/mcp-source/SKILL.md:1-83]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/Response.cs.meta](MCPForUnity/Editor/Helpers/Response.cs.meta)
- [MCPForUnity/Editor/MCPForUnity.Editor.asmdef](MCPForUnity/Editor/MCPForUnity.Editor.asmdef)
- [MCPForUnity/Editor/Tools/Vfx/VfxGraphAssets.cs](MCPForUnity/Editor/Tools/Vfx/VfxGraphAssets.cs)
- [MCPForUnity/Runtime/MCPForUnity.Runtime.asmdef](MCPForUnity/Runtime/MCPForUnity.Runtime.asmdef)
- [Server/tests/integration/test_edit_normalization_and_noop.py](Server/tests/integration/test_edit_normalization_and_noop.py)
- [Server/tests/integration/test_edit_strict_and_warnings.py](Server/tests/integration/test_edit_strict_and_warnings.py)
- [Server/tests/integration/test_get_sha.py](Server/tests/integration/test_get_sha.py)
- [Server/tests/integration/test_helpers.py](Server/tests/integration/test_helpers.py)
- [Server/tests/integration/test_logging_stdout.py](Server/tests/integration/test_logging_stdout.py)
- [Server/tests/integration/test_telemetry_queue_worker.py](Server/tests/integration/test_telemetry_queue_worker.py)
- [Server/tests/integration/test_transport_framing.py](Server/tests/integration/test_transport_framing.py)
- [TestProjects/UnityMCPTests/Assets/Scripts/Hello.cs](TestProjects/UnityMCPTests/Assets/Scripts/Hello.cs)
- [TestProjects/UnityMCPTests/Assets/Scripts/Hello.cs.meta](TestProjects/UnityMCPTests/Assets/Scripts/Hello.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/CustomComponent.cs](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/CustomComponent.cs)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/CustomComponent.cs.meta](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/CustomComponent.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef.meta](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/Matrix4x4ConverterTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/Matrix4x4ConverterTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/MCPForUnityTests.Editor.asmdef](TestProjects/UnityMCPTests/Assets/Tests/EditMode/MCPForUnityTests.Editor.asmdef)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/AIPropertyMatchingTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/AIPropertyMatchingTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs.meta)

</details>



## Purpose and Scope

This document describes the test infrastructure for MCP for Unity, including Unity-side EditMode tests, Python server tests, multi-version Unity compatibility checks, and CI/CD automation. It covers the organization of test projects, the implementation of symmetry guards for tool coverage, and the tools used to ensure stability across the supported Unity version matrix (Unity 2021.3 through Unity 6).

---

## Test Infrastructure Overview

The testing strategy is divided into localized unit tests, cross-platform compatibility checks, and integration suites.

| Test Category | Location | Purpose | Execution |
|--------------|----------|---------|-----------|
| **Unity EditMode Tests** | `TestProjects/UnityMCPTests/Assets/Tests/EditMode/` | Validate Unity Editor tools, serialization, and bridge functionality | NUnit via Unity Test Runner |
| **Python Unit/Integration Tests** | `Server/tests/` | Validate Python MCP server, transport logic, and CLI commands | `pytest` via `uv run` |
| **Local Headless Harness** | `tools/local_harness.py` | Orchestrates headless Unity boot, bridge smoke tests, and UTF legs | Python CLI |
| **Multi-Version Matrix** | `tools/unity-versions.json` | Verify compilation and execution across Unity 2021, 2022, and 6.x | `tools/check-unity-versions.sh` |
| **E2E Bridge Smoke** | `Server/tests/e2e/bridge_smoke.py` | Deterministic tool-call sequences with exact assertions | `.github/workflows/e2e-bridge.yml` |

**Sources:**
- [tools/local_harness.py:2-10]()
- [tools/unity-versions.json:1-28]()
- [.github/workflows/e2e-bridge.yml:1-7]()

---

## Unity Version Compatibility Testing

MCP for Unity maintains a strict compatibility matrix to support users across various LTS versions. The "Single Source of Truth" for these versions is `tools/unity-versions.json` [tools/unity-versions.json:1-3]().

### Version Matrix Configuration
The matrix defines specific roles for versions to ensure broad coverage:
- **Floor**: The minimum supported version (`2021.3.45f2`), matching `package.json` and the test project settings [tools/unity-versions.json:8-10](), [TestProjects/UnityMCPTests/ProjectSettings/ProjectVersion.txt:1-2]().
- **LTS**: Stable long-term support versions (e.g., `2022.3.62f1`) [tools/unity-versions.json:13-16]().
- **Rolling**: The latest available patches for Unity 6 (e.g., `6000.4.8f1`) to catch regressions in new engine APIs [tools/unity-versions.json:23-25]().

### Local Parity Check (check-unity-versions)
Developers use the `check-unity-versions.sh` (Linux/macOS) or `check-unity-versions.ps1` (Windows) scripts to verify changes against the matrix before pushing [tools/check-unity-versions.ps1:4-9]().

```mermaid
graph TD
    Start["check-unity-versions.ps1"] --> LoadJSON["Read tools/unity-versions.json"]
    LoadJSON --> ModeSelect{Mode?}
    ModeSelect -- "Default" --> CompileOnly["-batchmode -quit<br/>(Check Compilation)"]
    ModeSelect -- "-Full" --> FullTests["-runTests -testPlatform editmode<br/>(Run NUnit Suite)"]
    
    CompileOnly --> Runner{Runner?}
    FullTests --> Runner
    
    Runner -- "Local" --> LocalHub["Search Program Files/Unity/Hub/Editor/"]
    Runner -- "-Docker" --> GameCI["Pull unityci/editor:ubuntu-{id}-base-3"]
    
    LocalHub --> Execute["Execute Unity.exe"]
    GameCI --> Execute
    Execute --> Result["Exit 0 (Pass) or 1 (Fail)"]
```

**Key Script Features:**
- **Docker Integration**: Allows testing versions not installed locally by pulling GameCI images. Requires `UNITY_LICENSE` environment variable [tools/check-unity-versions.ps1:61-88]().
- **Pre-push Hook**: An opt-in git hook (`tools/hooks/pre-push`) runs the parity check in `compile-only` mode whenever relevant paths (e.g., `MCPForUnity/Editor/`) are modified [tools/hooks/pre-push:16-43]().

**Sources:**
- [tools/check-unity-versions.ps1:1-46]()
- [tools/hooks/pre-push:1-50]()
- [tools/unity-versions.json:6-26]()

---

## Local Headless Test Harness

The `tools/local_harness.py` script is a standalone orchestrator that provides CI-parity for local development by booting a headless Unity Editor and running multiple test "legs" [tools/local_harness.py:2-10]().

### Harness Workflow
The harness performs the following sequence:
1.  **Discovery**: Locates a Unity binary matching the project version via `read_project_version` [tools/local_harness.py:168-184]().
2.  **Boot**: Launches a headless Unity Editor using the `MCPForUnity.Editor.McpCiBoot.StartStdioForCi` entry point [tools/local_harness.py:85-86]().
3.  **Execution**: Runs three legs: Bridge Smoke (connectivity), Unity EditMode (UTF), and Unity PlayMode [tools/local_harness.py:6-10]().
4.  **Reporting**: Aggregates results into a JUnit report using `JUnitSuite` and `JUnitCase` structures [tools/local_harness.py:135-148]().

### Exit Code Contract
The harness uses specific exit codes to signal failure types:
- `0`: All blocking legs passed.
- `1`: A blocking leg failed (regression).
- `2`: Bridge unreachable / setup failure.
- `3`: Project does not compile.
- `4`: No Unity license / Hub seat detected via log-grep.
- `5`: Editor binary/version not found.

**Sources:**
- [tools/local_harness.py:21-34]()
- [tools/local_harness.py:85-86]()
- [tools/local_harness.py:149-162]()

---

## CI/CD Integration

### Unity Tests Workflow
The `unity-tests.yml` GitHub Action executes the test matrix on every PR and push to `main`/`beta`. It computes the version matrix dynamically from `tools/unity-versions.json` [.github/workflows/unity-tests.yml:1-32, 83-89]().

```mermaid
graph LR
    subgraph "CI Pipeline (unity-tests.yml)"
        Trigger["Push / PR"] --> Matrix["Compute Version Matrix<br/>(tools/unity-versions.json)"]
        Matrix --> DetectLic["Detect Unity License Secrets"]
        DetectLic --> DomainTests["Run [Explicit] Domain Reload Tests"]
        DomainTests --> RunTests["game-ci/unity-test-runner (EditMode)"]
        RunTests --> Artifacts["Upload Test Results"]
    end
```

### Python Tests Workflow
The `python-tests.yml` workflow handles server-side validation. It installs dependencies using `uv sync`, runs `pytest` with coverage, and executes the hermetic unit tests for the local harness found in `tools/tests/` [.github/workflows/python-tests.yml:29-62]().

### E2E Bridge Smoke
The `e2e-bridge.yml` workflow provides deterministic validation of the Python-to-Unity wire path. It boots a headless Editor and drives `Server/tests/e2e/bridge_smoke.py` to ensure core tools function correctly without requiring LLM involvement [.github/workflows/e2e-bridge.yml:1-7, 171-175]().

**Sources:**
- [.github/workflows/unity-tests.yml:51-104]()
- [.github/workflows/python-tests.yml:47-62]()
- [.github/workflows/e2e-bridge.yml:1-7]()
- [tools/unity-versions.json:1-28]()

---

## Test Organization (Unity)

Unity-side tests are located in the `TestProjects/UnityMCPTests` project, which references the package via a local file link in `manifest.json` [TestProjects/UnityMCPTests/Packages/manifest.json:3]().

### EditMode Test Examples

The `TestProjects/UnityMCPTests/Assets/Tests/EditMode/` directory contains various EditMode tests. These tests are crucial for validating the behavior of MCP for Unity within the Unity Editor environment.

-   **Component Resolution**: `ComponentResolverTests.cs` validates the `ComponentResolver`'s ability to find and cache `Component` types by name, handling both short and fully qualified names, and prioritizing player assemblies [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:10-144](). It also includes tests for fuzzy property matching, ensuring that AI-driven property suggestions work as expected [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/AIPropertyMatchingTests.cs:30-160]().
-   **Roslyn Assembly Definition References**: `RoslynAsmdefReferenceTests.cs` ensures that the `MCPForUnity.Editor.asmdef` correctly references all DLLs installed by `RoslynInstaller` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs:23-44](). This is critical because `MCPForUnity.Editor` uses `overrideReferences: true` [MCPForUnity/Editor/MCPForUnity.Editor.asmdef:11](), meaning it only sees explicitly named precompiled assemblies. The test also verifies that the editor sources do not inadvertently use the Roslyn Workspaces layer, which is not shipped or referenced by the installer [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs:53-81]().
-   **Service Validation**: `WebSocketTransportClientTests.cs` validates the low-level transport layer.
-   **Tool Validation**: `MaterialParameterToolTests.cs` and `MaterialDirectPropertiesTests.cs` verify the `manage_material` tool logic [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialParameterToolTests.cs](), [MCPForUnity/Editor/Tools/ManageAsset.cs:27]().

```mermaid
graph TD
    subgraph "Unity Test Framework (EditMode)"
        A[TestProjects/UnityMCPTests/Assets/Tests/EditMode] --> B[Setup/]
        A --> C[Tools/]
        A --> D[Services/]

        B --> B1[RoslynAsmdefReferenceTests.cs]
        C --> C1[ComponentResolverTests.cs]
        C --> C2[AIPropertyMatchingTests.cs]
        C --> C3[ManageScriptValidationTests.cs]
        D --> D1[WebSocketTransportClientTests.cs]
    end

    subgraph "Key Code Entities"
        E[MCPForUnity.Editor.Tools.ComponentResolver]
        F[MCPForUnity.Editor.Setup.RoslynInstaller]
        G[MCPForUnity.Editor.MCPForUnity.Editor.asmdef]
        H[MCPForUnity.Editor.Tools.ManageAsset]
    end

    B1 -- "Verifies references in" --> G
    B1 -- "Reflects on" --> F
    C1 -- "Tests methods of" --> E
    C2 -- "Tests methods of" --> E
    H -- "Uses" --> E
```

**Sources:**
- [TestProjects/UnityMCPTests/Packages/manifest.json:1-11]()
- [CLAUDE.md:55-56]()
- [MCPForUnity/Editor/Tools/ManageAsset.cs:27-45]()
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:10-144]()
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/AIPropertyMatchingTests.cs:30-160]()
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs:23-44]()
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs:53-81]()
- [MCPForUnity/Editor/MCPForUnity.Editor.asmdef:11]()

---

## Test Organization (Python)

The Python test suite is located in the `Server/tests/` directory and uses `pytest` for execution.

### Integration Tests
The `Server/tests/integration/` directory contains tests that verify the server's behavior, including transport framing, logging, and script editing.

-   **No `print` statements**: `test_logging_stdout.py` ensures that no `print()` or `sys.stdout.write()` calls remain in the server's source code, except for explicitly allowed CLI tools [Server/tests/integration/test_logging_stdout.py:21-69](). This is crucial for maintaining clean output and preventing interference with structured communication protocols.
-   **Transport Framing**: `test_transport_framing.py` validates the message framing protocol used for communication between the Python server and the Unity Editor.
-   **Edit Normalization**: `test_edit_normalization_and_noop.py` and `test_edit_strict_and_warnings.py` test the script editing capabilities, ensuring that edits are applied correctly and that strict mode and warnings function as expected.
-   **SHA Calculation**: `test_get_sha.py` verifies the `get_sha` tool's functionality for script content hashing.

```mermaid
graph TD
    subgraph "Python Pytest Suite"
        A[Server/tests/] --> B[integration/]
        A --> C[unit/]
        A --> D[e2e/]

        B --> B1[test_logging_stdout.py]
        B --> B2[test_transport_framing.py]
        B --> B3[test_edit_normalization_and_noop.py]
        B --> B4[test_edit_strict_and_warnings.py]
        B --> B5[test_get_sha.py]
        B --> B6[test_telemetry_queue_worker.py]
        B --> B7[test_helpers.py]
    end

    subgraph "Key Code Entities"
        E[Python Server Source Code]
        F[MCPForUnity.Editor.Transport.StdioBridgeHost]
        G[MCPForUnity.Editor.Tools.ManageScript]
    end

    B1 -- "Scans for print/stdout in" --> E
    B2 -- "Validates protocol with" --> F
    B3 -- "Tests edit logic in" --> G
    B4 -- "Tests edit logic in" --> G
    B5 -- "Tests SHA calculation in" --> G
```

**Sources:**
- [Server/tests/integration/test_logging_stdout.py:21-69]()
- [Server/tests/integration/test_transport_framing.py]()
- [Server/tests/integration/test_edit_normalization_and_noop.py]()
- [Server/tests/integration/test_edit_strict_and_warnings.py]()
- [Server/tests/integration/test_get_sha.py]()

---

# Page: AI-Driven Testing

# AI-Driven Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/prompts/nl-unity-suite-nl.md](.claude/prompts/nl-unity-suite-nl.md)
- [.claude/prompts/nl-unity-suite-t.md](.claude/prompts/nl-unity-suite-t.md)
- [.claude/settings.json](.claude/settings.json)
- [.github/workflows/claude-nl-suite.yml](.github/workflows/claude-nl-suite.yml)
- [.github/workflows/e2e-bridge.yml](.github/workflows/e2e-bridge.yml)
- [.github/workflows/github-repo-stats.yml](.github/workflows/github-repo-stats.yml)
- [.github/workflows/unity-tests.yml](.github/workflows/unity-tests.yml)
- [MCPForUnity/Editor/McpCiBoot.cs](MCPForUnity/Editor/McpCiBoot.cs)
- [MCPForUnity/Editor/McpCiBoot.cs.meta](MCPForUnity/Editor/McpCiBoot.cs.meta)
- [MCPForUnity/Editor/Services/EditorConfigurationCache.cs](MCPForUnity/Editor/Services/EditorConfigurationCache.cs)
- [Server/tests/e2e/README.md](Server/tests/e2e/README.md)
- [Server/tests/e2e/bridge_smoke.py](Server/tests/e2e/bridge_smoke.py)
- [Server/tests/test_tool_test_symmetry.py](Server/tests/test_tool_test_symmetry.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/EditorConfigurationCacheTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/EditorConfigurationCacheTests.cs)
- [tools/local_harness.py](tools/local_harness.py)
- [tools/tests/test_local_harness.py](tools/tests/test_local_harness.py)
- [website/docs/contributing/dev-setup.md](website/docs/contributing/dev-setup.md)
- [website/docs/contributing/testing.md](website/docs/contributing/testing.md)

</details>



## Purpose and Scope

This document describes the AI-driven testing system used in Unity MCP, which employs Claude AI to perform complex integration tests by programmatically modifying Unity scripts and validating compilation. This automated testing validates the MCP protocol, tool implementations, and script editing capabilities through realistic usage patterns.

For information about standard Unity Test Framework tests, see [Testing Framework](8.4). For deployment and CI/CD workflows in general, see [CI/CD Workflows](9.3).

---

## Overview

The AI-driven testing system uses the `claude-nl-suite.yml` GitHub Actions workflow to run Claude AI as a test executor. Unlike traditional unit tests, these tests validate the entire MCP stack by having Claude programmatically:

1. Read C# script files via MCP resources.
2. Modify script methods using MCP tools.
3. Validate compilation using Unity's Roslyn integration.
4. Report results as JUnit XML fragments.

This approach tests the MCP server, Unity plugin, transport layer, and tool implementations in realistic usage scenarios that would be difficult to script manually.

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `claude-nl-suite.yml` | Main CI workflow orchestrating test execution | [.github/workflows/claude-nl-suite.yml:1-3]() |
| `local_harness.py` | Headless Unity test harness for CI | [tools/local_harness.py:1-12]() |
| Prompt files | Instructions for Claude defining test scenarios | [.claude/prompts/nl-unity-suite-nl.md:1-3]() |
| `McpCiBoot` | Unity bootstrap for CI headless mode | [MCPForUnity/Editor/McpCiBoot.cs:6-22]() |
| `EditorConfigurationCache` | Manages session-scoped configuration for CI | [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:15-40]() |

**Sources:** [.github/workflows/claude-nl-suite.yml:1-3](), [tools/local_harness.py:1-12](), [.claude/prompts/nl-unity-suite-nl.md:1-3](), [MCPForUnity/Editor/McpCiBoot.cs:6-22](), [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:15-40]()

---

## CI Workflow Architecture

The workflow executes in several distinct phases, each with specific responsibilities:

### Phase 1: Environment Setup
Sets up Python environment with `uv` and installs MCP server dependencies [Server/pyproject.toml](). This phase also checks for necessary secrets like `ANTHROPIC_API_KEY` and Unity license secrets [.github/workflows/claude-nl-suite.yml:28-42]().

### Phase 2: Unity Licensing
Handles complex Unity licensing supporting both ULF (file-based) and EBL (entitlement-based) activation [.github/workflows/claude-nl-suite.yml:68-84](). ULF files are staged to `Unity_lic.ulf` [.github/workflows/claude-nl-suite.yml:85-116](). EBL activation is performed within a Docker container, writing entitlements to a host-mounted volume [.github/workflows/claude-nl-suite.yml:119-158]().

### Phase 3: Unity Preparation
Initializes Unity in a headless Docker container using the `unityci/editor` image specified by `UNITY_IMAGE` [.github/workflows/claude-nl-suite.yml:15-16](). The project is "warmed up" by importing the Library once to avoid re-import on subsequent runs [.github/workflows/claude-nl-suite.yml:163-166](). The `McpCiBoot.StartStdioForCi()` method is invoked to ensure the Stdio bridge is started and pinned for the session, overriding any developer `EditorPrefs` for HTTP transport [MCPForUnity/Editor/McpCiBoot.cs:8-20](). This is crucial for CI environments where Unity runs headless and communicates via standard I/O.

### Phase 4: Test Execution (NL/T/GO)
Executes multiple test passes with retry logic for incomplete coverage.
- **NL Pass**: Natural Language script editing, driven by Claude.
- **T Pass**: Technical tool verification, driven by Claude.
- **GO Pass**: Game Object and scene manipulation, driven by Claude.

**Sources:** [.github/workflows/claude-nl-suite.yml:24-180](), [MCPForUnity/Editor/McpCiBoot.cs:8-20](), [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:15-40]()

---

## Headless Unity and `McpCiBoot`

For CI environments, Unity runs in a headless mode, meaning without a graphical user interface. This is managed by the `local_harness.py` script, which orchestrates the Unity Editor process.

The `McpCiBoot` class plays a critical role in ensuring the MCP bridge operates correctly in this headless context.
The `StartStdioForCi()` method is called by the headless Unity process [tools/local_harness.py:85](). Its primary function is to force the MCP bridge to use Stdio transport for the current session, regardless of the `EditorPrefs` settings [MCPForUnity/Editor/McpCiBoot.cs:13-15](). This is achieved by calling `EditorConfigurationCache.Instance.PinStdioForSession()` [MCPForUnity/Editor/McpCiBoot.cs:15](), which sets a `SessionState` flag `MCPForUnity.ForceStdioForSession` [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:52](). This ensures that the `StdioBridgeHost` is started and remains active for the duration of the CI run [MCPForUnity/Editor/McpCiBoot.cs:19]().

```mermaid
graph TD
    A[CI Workflow] --> B{Start Headless Unity};
    B --> C[Unity Editor Process];
    C --> D[McpCiBoot.StartStdioForCi() called];
    D --> E[EditorConfigurationCache.Instance.PinStdioForSession()];
    E --> F[SessionState.SetBool("MCPForUnity.ForceStdioForSession", true)];
    F --> G[StdioBridgeHost.StartAutoConnect()];
    G --> H[MCP Bridge uses Stdio Transport];
    H --> I[Python MCP Server connects via Stdio];
```
**Title: "Headless Unity Boot and Stdio Pinning"**

**Sources:** [tools/local_harness.py:85](), [MCPForUnity/Editor/McpCiBoot.cs:8-20](), [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:52](), [MCPForUnity/Editor/Services/EditorConfigurationCache.cs:156-164]()

---

## Async Test Execution Workflow

Testing within Unity is handled asynchronously to accommodate domain reloads and long-running PlayMode tests. The `run_tests` tool starts a job and returns a `job_id`, which the client then polls using `get_test_job`.

### Implementation Diagram: NL Space to Code Space

This diagram bridges the Natural Language tool request to the underlying C# service implementation.

```mermaid
sequenceDiagram
    participant AI as "Claude AI (NL Space)"
    participant Py as "run_tests.py (Python)"
    participant CS as "RunTests.cs (C#)"
    participant Mgr as "TestJobManager.cs (C#)"
    participant UTF as "Unity Test Framework"

    AI->>Py: call run_tests(mode="PlayMode")
    Py->>Py: preflight(requires_no_tests=True)
    Py->>CS: JSON-RPC "run_tests"
    CS->>Mgr: StartJob(parsedMode, filters)
    Mgr->>UTF: RunTestsAsync()
    Mgr-->>CS: job_id (GUID)
    CS-->>Py: { "job_id": "...", "status": "running" }
    Py-->>AI: SuccessResponse with job_id
    
    Note over AI, UTF: Polling Loop
    AI->>Py: call get_test_job(job_id)
    Py->>CS: JSON-RPC "get_test_job"
    CS->>Mgr: GetJob(jobId)
    Mgr-->>CS: TestJob state
    CS-->>Py: Serialization of TestJob
    Py-->>AI: TestJobProgress / RunTestsResult
```

**Sources:** [Server/src/services/tools/run_tests.py:154-176](), [MCPForUnity/Editor/Tools/RunTests.cs:49-58](), [MCPForUnity/Editor/Tools/GetTestJob.cs:26-33](), [MCPForUnity/Editor/Services/TestRunnerService.cs:188-200]()

---

## Test Pass Structure: NL Suite

The NL (Natural Language) pass tests the ability to edit C# method bodies based on comment descriptions. Tests NL-0 through NL-4 progressively modify a target script file without restoration between steps. This is referred to as "Additive Test Design" [.claude/prompts/nl-unity-suite-nl.md:77]().

| Test ID | Purpose | Operations | File Entity Target |
|---------|---------|------------|--------------------|
| **NL-0** | Baseline Capture | Establish initial state | `LongUnityScriptClaudeTest.cs` |
| **NL-1** | Method Operations | Replace body, insert new method | `HasTarget()`, `PrintSeries()` |
| **NL-2** | Anchor Insertion | Insert comment above method | `Update()` |
| **NL-3** | Tail Insertion | Insert comments before class close | Final `}` brace |
| **NL-4** | Console Verification| Verify no errors after edits | Unity Console logs |

**Sources:** [.claude/prompts/nl-unity-suite-nl.md:94-140]()

### C# Tool Mapping for NL Pass
Claude is instructed to use specific tools mapped to C# entities:
- **Structured Edits**: `mcp__UnityMCP__script_apply_edits` for `anchor_insert`, `replace_method`, `insert_method` [.claude/prompts/nl-unity-suite-nl.md:62-67]().
- **Atomic Ranges**: `mcp__UnityMCP__apply_text_edits` for multi-spot textual tweaks [.claude/prompts/nl-unity-suite-nl.md:68-69]().
- **Validation**: `mcp__UnityMCP__validate_script(level:"standard")` to check compilation [.claude/prompts/nl-unity-suite-nl.md:71]().
- **Dynamic Targeting**: `mcp__UnityMCP__find_in_file` is used to locate current positions of methods/markers, ensuring robustness against prior edits [.claude/prompts/nl-unity-suite-nl.md:72]().

**Sources:** [.claude/prompts/nl-unity-suite-nl.md:62-72]()

---

## Test Reliability and Recovery

### Init Timeout Handling
PlayMode tests often require longer startup times due to domain reloads. The `run_tests` tool supports a per-job `init_timeout` parameter [Server/src/services/tools/run_tests.py:170-172](). The `TestJobManager` uses this to prevent premature job failure if Unity is slow to respond [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TestJobManagerInitTimeoutTests.cs:71-98]().

### Stuck Job Recovery
If a test job is lost due to a crash or domain reload, it can block subsequent runs. The `clear_stuck` parameter allows the AI or CI to force-clear orphaned jobs [Server/src/services/tools/run_tests.py:182-192](). This action bypasses the standard `preflight` check to ensure recovery is always possible [Server/src/services/tools/run_tests.py:196]().

### PlayMode Options Guard
To ensure tests run consistently, the `PlayModeOptionsGuard` class saves and restores `EditorSettings.enterPlayModeOptions` [MCPForUnity/Editor/Services/TestRunnerService.cs:27-44](). It uses both `SessionState` and a marker file in `Library/` to survive domain reloads and editor crashes [MCPForUnity/Editor/Services/TestRunnerService.cs:48-64]().

### Focus Nudge Utility
On macOS, background Unity processes can be throttled by App Nap, causing tests to stall. The `focus_nudge.py` utility detects these stalls and temporarily brings Unity to the foreground to resume execution [Server/src/utils/focus_nudge.py:4-7]().

```mermaid
graph TD
    subgraph "Focus Nudge Logic"
        CheckStuck["TestJobProgress.stuck_suspected?"]
        GetPID["_find_unity_pid_by_project_path"]
        SaveFront["_get_frontmost_app_macos"]
        Nudge["_nudge_unity_focus_macos"]
        Wait["asyncio.sleep(duration)"]
        Restore["_restore_focus_macos"]
    end
    
    CheckStuck -->|Yes| GetPID
    GetPID --> SaveFront
    SaveFront --> Nudge
    Nudge --> Wait
    Wait --> Restore
```

**Sources:** [Server/src/services/tools/run_tests.py:123-125](), [Server/src/utils/focus_nudge.py:135-174](), [MCPForUnity/Editor/Services/TestRunnerService.cs:27-93]()

---

## Command Line Interface (CLI) Testing

The `unity-mcp` CLI provides commands for managing the editor and running tests from a terminal environment.

- **Console Access**: `unity-mcp editor console` allows reading logs with filters and stack traces [Server/src/cli/commands/editor.py:85-116]().
- **Play Mode Control**: Commands like `unity-mcp editor play`, `pause`, and `stop` control the editor state [Server/src/cli/commands/editor.py:20-50]().
- **Package Deployment**: `unity-mcp editor deploy` and `restore` facilitate testing package changes in-place [Server/src/cli/commands/editor.py:211-245]().

**Sources:** [Server/src/cli/commands/editor.py:1-245]()

---

# Page: Adding New Tools

# Adding New Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/ScreenshotPreferences.cs](MCPForUnity/Editor/Helpers/ScreenshotPreferences.cs)
- [MCPForUnity/Editor/Helpers/ScreenshotPreferences.cs.meta](MCPForUnity/Editor/Helpers/ScreenshotPreferences.cs.meta)
- [MCPForUnity/Editor/Tools/Animation/ClipCreate.cs](MCPForUnity/Editor/Tools/Animation/ClipCreate.cs)
- [MCPForUnity/Editor/Tools/CommandRegistry.cs](MCPForUnity/Editor/Tools/CommandRegistry.cs)
- [MCPForUnity/Editor/Tools/ExecuteMenuItem.cs](MCPForUnity/Editor/Tools/ExecuteMenuItem.cs)
- [MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs](MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs)
- [Server/src/cli/commands/profiler.py](Server/src/cli/commands/profiler.py)
- [Server/src/services/api_key_service.py](Server/src/services/api_key_service.py)
- [Server/src/services/custom_tool_service.py](Server/src/services/custom_tool_service.py)
- [Server/src/services/registry/tool_registry.py](Server/src/services/registry/tool_registry.py)
- [Server/src/services/tools/debug_request_context.py](Server/src/services/tools/debug_request_context.py)
- [Server/src/services/tools/manage_profiler.py](Server/src/services/tools/manage_profiler.py)
- [Server/src/services/tools/unity_reflect.py](Server/src/services/tools/unity_reflect.py)
- [Server/tests/integration/test_api_key_service.py](Server/tests/integration/test_api_key_service.py)
- [Server/tests/integration/test_debug_request_context_diagnostics.py](Server/tests/integration/test_debug_request_context_diagnostics.py)
- [Server/tests/test_custom_tool_service_user_scope.py](Server/tests/test_custom_tool_service_user_scope.py)
- [Server/tests/test_manage_profiler.py](Server/tests/test_manage_profiler.py)
- [Server/tests/test_unity_reflect.py](Server/tests/test_unity_reflect.py)

</details>



This guide explains how to extend MCP for Unity by adding new tools. The system uses an auto-discovery pattern: tools are automatically registered when they use the appropriate decorators/attributes, eliminating manual registration steps.

## Tool Architecture Overview

MCP for Unity tools use a two-tier architecture with automatic discovery on both Python and Unity sides. Tools are registered by decorating Python functions with `@mcp_for_unity_tool` and Unity handlers with `[McpForUnityTool]` attributes.

### Tool Communication Flow

The following diagram illustrates the path of a tool execution from an AI client through the Python server and into the Unity Editor.

Title: Tool Execution Sequence
```mermaid
sequenceDiagram
    participant AI as "AI Client"
    participant FastMCP as "FastMCP Server"
    participant ToolFunc as "Python Tool Function"
    participant Transport as "send_with_unity_instance"
    participant Hub as "PluginHub"
    participant Dispatcher as "TransportCommandDispatcher"
    participant Registry as "CommandRegistry"
    participant Handler as "C# Tool Handler"
    participant Unity as "Unity Editor APIs"
    
    AI->>FastMCP: "call tool with params"
    FastMCP->>ToolFunc: "invoke async def tool_function(ctx, ...)"
    ToolFunc->>ToolFunc: "get_unity_instance_from_context(ctx)"
    ToolFunc->>Transport: "send_with_unity_instance(fn, instance, cmd, params)"
    Transport->>Hub: "ExecuteCommandMessage via WebSocket"
    Hub->>Dispatcher: "enqueue PendingCommand"
    Dispatcher->>Registry: "CommandRegistry.GetHandler(commandType)"
    Registry->>Handler: "HandleCommand(JObject params)"
    Handler->>Unity: "Interact with Unity APIs"
    Unity-->>Handler: "execution result"
    Handler-->>Dispatcher: "SuccessResponse/ErrorResponse"
    Dispatcher-->>Hub: "CommandResultMessage"
    Hub-->>Transport: "JSON response"
    Transport-->>ToolFunc: "dict result"
    ToolFunc-->>AI: "structured response"
```
Sources: [Server/src/services/custom_tool_service.py:148-154](), [MCPForUnity/Editor/Tools/CommandRegistry.cs:209-219]()

### Code Entity Mapping

This diagram maps high-level system components to their specific implementation classes and functions in the codebase.

Title: Component to Code Mapping
```mermaid
graph TB
    subgraph "Python Layer (Server/src/services/tools/)"
        ToolFunc["@mcp_for_unity_tool (e.g., manage_profiler)"]
        GetInstance["get_unity_instance_from_context"]
        SendCmd["send_with_unity_instance"]
    end
    
    subgraph "Transport Layer (Server/src/transport/)"
        PluginHub["PluginHub.send_command"]
        UnityInstanceMiddleware["UnityInstanceMiddleware"]
    end
    
    subgraph "Unity Layer (MCPForUnity/Editor/Tools/)"
        WebSocketClient["WebSocketTransportClient"]
        Dispatcher["TransportCommandDispatcher"]
        Registry["CommandRegistry"]
        Handler["[McpForUnityTool] Handler (e.g., ManageProfiler.HandleCommand)"]
    end
    
    ToolFunc --> GetInstance
    ToolFunc --> SendCmd
    SendCmd --> UnityInstanceMiddleware
    UnityInstanceMiddleware --> PluginHub
    PluginHub --> WebSocketClient
    WebSocketClient --> Dispatcher
    Dispatcher --> Registry
    Registry --> Handler
```
Sources: [Server/src/services/tools/manage_profiler.py:35-78](), [Server/src/services/tools/__init__.py:48-66](), [Server/src/services/custom_tool_service.py:17-24](), [MCPForUnity/Editor/Tools/CommandRegistry.cs:89-102](), [MCPForUnity/Editor/Tools/CommandRegistry.cs:160-167]()

## Python Tool Implementation

### Tool File Structure
Create a new Python file in `Server/src/services/tools/`. Tools are automatically discovered via the `@mcp_for_unity_tool` decorator.

```python
from typing import Annotated, Any, Optional
from fastmcp import Context
from mcp.types import ToolAnnotations
from services.registry import mcp_for_unity_tool
from services.tools import get_unity_instance_from_context
from transport.unity_transport import send_with_unity_instance
from transport.legacy.unity_connection import async_send_command_with_retry

@mcp_for_unity_tool(
    group="profiling",
    description=(
        "Unity Profiler session control, counter reads, memory snapshots, and Frame Debugger.\n\n"
        "SESSION:\n"
        "- profiler_start: Enable profiler, optionally record to .raw file (log_file, enable_callstacks)\n"
        "- profiler_stop: Disable profiler, stop recording\n"
        "- profiler_status: Get enabled state, active areas, recording path\n"
        "- profiler_set_areas: Toggle ProfilerAreas on/off (areas dict)\n\n"
        "COUNTERS:\n"
        "- get_frame_timing: FrameTimingManager data (12 fields, synchronous)\n"
        "- get_counters: Generic counter read by category + optional counter names (async, 1-frame wait)\n"
        "- get_object_memory: Memory size of a specific object by path\n\n"
        "MEMORY SNAPSHOT (requires com.unity.memoryprofiler):\n"
        "- memory_take_snapshot: Capture memory snapshot to file\n"
        "- memory_list_snapshots: List available .snap files\n"
        "- memory_compare_snapshots: Compare two snapshot files\n\n"
        "FRAME DEBUGGER:\n"
        "- frame_debugger_enable: Turn on Frame Debugger, report event count\n"
        "- frame_debugger_disable: Turn off Frame Debugger\n"
        "- frame_debugger_get_events: Get draw call events (paged, best-effort via reflection)"
    ),
    annotations=ToolAnnotations(
        title="Manage Profiler",
        destructiveHint=False,
        readOnlyHint=False,
    ),
)
async def manage_profiler(
    ctx: Context,
    action: Annotated[str, "The profiler action to perform."],
    category: Annotated[Optional[str], "Profiler category name for get_counters (e.g. Render, Scripts, Memory, Physics)."] = None,
    counters: Annotated[Optional[list[str]], "Specific counter names for get_counters. Omit to read all in category."] = None,
    object_path: Annotated[Optional[str], "Scene hierarchy or asset path for get_object_memory."] = None,
    log_file: Annotated[Optional[str], "Path to .raw file for profiler_start recording."] = None,
    enable_callstacks: Annotated[Optional[bool], "Enable allocation callstacks for profiler_start."] = None,
    areas: Annotated[Optional[dict[str, bool]], "Dict of area name to bool for profiler_set_areas."] = None,
    snapshot_path: Annotated[Optional[str], "Output path for memory_take_snapshot."] = None,
    search_path: Annotated[Optional[str], "Search directory for memory_list_snapshots."] = None,
    snapshot_a: Annotated[Optional[str], "First snapshot path for memory_compare_snapshots."] = None,
    snapshot_b: Annotated[Optional[str], "Second snapshot path for memory_compare_snapshots."] = None,
    page_size: Annotated[Optional[int], "Page size for frame_debugger_get_events (default 50)."] = None,
    cursor: Annotated[Optional[int], "Cursor offset for frame_debugger_get_events."] = None,
) -> dict[str, Any]:
    action_lower = action.lower()
    if action_lower not in ALL_ACTIONS:
        return {
            "success": False,
            "message": f"Unknown action '{action}'. Valid actions: {', '.join(ALL_ACTIONS)}",
        }

    unity_instance = await get_unity_instance_from_context(ctx)

    params_dict: dict[str, Any] = {"action": action_lower}

    param_map = {
        "category": category, "counters": counters,
        "object_path": object_path,
        "log_file": log_file, "enable_callstacks": enable_callstacks,
        "areas": areas,
        "snapshot_path": snapshot_path, "search_path": search_path,
        "snapshot_a": snapshot_a, "snapshot_b": snapshot_b,
        "page_size": page_size, "cursor": cursor,
    }
    for key, val in param_map.items():
        if val is not None:
            params_dict[key] = val

    result = await send_with_unity_instance(
        async_send_command_with_retry, unity_instance, "manage_profiler", params_dict
    )
    return result if isinstance(result, dict) else {"success": False, "message": str(result)}
```
This example demonstrates the `manage_profiler` tool, which is defined in `Server/src/services/tools/manage_profiler.py`. It uses `Annotated` for parameter descriptions and `ToolAnnotations` for richer metadata. The `mcp_for_unity_tool` decorator registers the function, specifying its `group` and `description`. The function then retrieves the active Unity instance and forwards the action and parameters to the Unity Editor via `send_with_unity_instance`.
Sources: [Server/src/services/tools/manage_profiler.py:1-78](), [Server/src/services/tools/manage_profiler.py:86-106]()

## Unity Handler Implementation

### Discovery and Attributes
Unity-side tools are discovered using `CommandRegistry` which scans for the `[McpForUnityTool]` attribute.
The `CommandRegistry.Initialize()` method uses `TypeCache.GetTypesWithAttribute<McpForUnityToolAttribute>()` to find all relevant types [MCPForUnity/Editor/Tools/CommandRegistry.cs:89-94]().

| Attribute Property | Description |
|--------------------|-------------|
| `Name` | The command string (e.g., "manage_profiler") [MCPForUnity/Editor/Tools/CommandRegistry.cs:166]() |
| `Group` | Tool category for UI filtering (default: "core") [MCPForUnity/Editor/Tools/CommandRegistry.cs:172]() |
| `AutoRegister` | Whether it appears in the tool list by default [MCPForUnity/Editor/Tools/CommandRegistry.cs:173]() |
| `RequiresPolling` | If the tool returns a long-running task [MCPForUnity/Editor/Tools/CommandRegistry.cs:174]() |
| `PollAction` | The action name used for status polling (default: "status") [MCPForUnity/Editor/Tools/CommandRegistry.cs:175]() |

Sources: [MCPForUnity/Editor/Tools/CommandRegistry.cs:89-94](), [MCPForUnity/Editor/Tools/CommandRegistry.cs:166-175]()

### Handler Example
Tools are typically static classes with a `HandleCommand` method. The `CommandRegistry` uses reflection to find these classes and extract metadata.

```csharp
using System;
using System.Collections.Generic;
using MCPForUnity.Editor.Helpers;
using MCPForUnity.Editor.Responses;
using Newtonsoft.Json.Linq;
using UnityEditor;
using UnityEngine;

namespace MCPForUnity.Editor.Tools.Profiler
{
    [McpForUnityTool("manage_profiler", Group = "profiling")]
    public static class ManageProfiler
    {
        public static object HandleCommand(JObject @params)
        {
            var p = new ToolParams(@params);
            var actionResult = p.GetRequired("action");
            if (!actionResult.IsSuccess) return new ErrorResponse(actionResult.ErrorMessage);

            string action = actionResult.Value.ToLowerInvariant();

            switch (action)
            {
                case "ping":
                    return new SuccessResponse("Profiler ping successful.");
                case "profiler_start":
                    return HandleProfilerStart(p);
                case "profiler_stop":
                    return HandleProfilerStop();
                case "profiler_status":
                    return HandleProfilerStatus();
                case "profiler_set_areas":
                    return HandleProfilerSetAreas(p);
                case "get_frame_timing":
                    return HandleGetFrameTiming();
                case "get_counters":
                    return HandleGetCounters(p);
                case "get_object_memory":
                    return HandleGetObjectMemory(p);
                case "memory_take_snapshot":
                    return HandleMemoryTakeSnapshot(p);
                case "memory_list_snapshots":
                    return HandleMemoryListSnapshots(p);
                case "memory_compare_snapshots":
                    return HandleMemoryCompareSnapshots(p);
                case "frame_debugger_enable":
                    return HandleFrameDebuggerEnable();
                case "frame_debugger_disable":
                    return HandleFrameDebuggerDisable();
                case "frame_debugger_get_events":
                    return HandleFrameDebuggerGetEvents(p);
                default:
                    return new ErrorResponse($"Unknown profiler action: {action}");
            }
        }

        private static object HandleProfilerStart(ToolParams p)
        {
            // Implementation for starting profiler
            return new SuccessResponse("Profiler started.");
        }
        // ... other handler methods
    }
}
```
This snippet from `MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs` shows the C# handler for the `manage_profiler` tool. It uses the `[McpForUnityTool]` attribute to register itself with the name "manage_profiler" and assigns it to the "profiling" group. The `HandleCommand` method receives a `JObject` containing the parameters from the Python side, extracts the `action`, and dispatches to specific internal methods.
Sources: [MCPForUnity/Editor/Tools/Profiler/ManageProfiler.cs:10-47]()

## Tool Groups and UI

The Editor Window categorizes tools into groups. These groups can be toggled on/off in the **Tools** section of the MCP for Unity window. The Python-side `TOOL_GROUPS` dictionary defines the available groups and their descriptions.

| Group ID | Display Name |
|----------|--------------|
| `core` | Essential scene, script, asset & editor tools (always on by default) |
| `docs` | Unity API reflection and documentation lookup |
| `vfx` | Visual effects – VFX Graph, shaders, procedural textures |
| `animation` | Animator control & AnimationClip creation |
| `ui` | UI Toolkit (UXML, USS, UIDocument) |
| `scripting_ext` | ScriptableObject management |
| `testing` | Test runner & async test jobs |
| `probuilder` | ProBuilder 3D modeling – requires com.unity.probuilder package |
| `profiling`| Unity Profiler session control, counters, memory snapshots & Frame Debugger |
| `asset_gen`| AI asset generation – 3D model gen/import, 2D image gen & audio gen (bring-your-own-key) |

Sources: [Server/src/services/registry/tool_registry.py:18-29]()

## Custom Tools (Project-Specific)

For tools that should not be part of the core package, use the **Custom Tools** pattern. These tools are registered dynamically from the Unity project to the Python server.

### Example: Roslyn Runtime Compilation
The `execute_code` tool demonstrates a powerful extension that uses `RoslynInstaller` to provide modern C# compilation in-editor.

1.  **Installation**: `RoslynInstaller.Install()` downloads necessary NuGet packages (e.g., `Microsoft.CodeAnalysis`) to `Assets/Plugins/Roslyn`.
2.  **Unity Side**: `ExecuteCode.HandleCommand` receives C# code, wraps it in a dynamic class, and executes it via `RoslynCompiler`.
3.  **Registration**: The server provides a generic `execute_custom_tool` entry point to route project-specific logic.

Title: Custom Tool Registration Flow
```mermaid
graph LR
    subgraph "Unity Project"
        CT["CustomTool (e.g. ExecuteCode)"]
    end
    subgraph "Python Server"
        CTS["CustomToolService"]
        PH["PluginHub"]
    end
    CT -->|"HTTP: /register-tools"| CTS
    PH -->|"Store metadata"| CTS
    AI -->|"execute_custom_tool"| CTS
    CTS -->|"Route command"| CT
```
The `CustomToolService` in `Server/src/services/custom_tool_service.py` manages the registration and execution of custom tools. It exposes an HTTP route `/register-tools` for Unity to register tool definitions [Server/src/services/custom_tool_service.py:89-109](). The `execute_custom_tool` Python function then uses this service to find and execute the registered custom tool [Server/src/services/custom_tool_service.py:135-146]().
Sources: [Server/src/services/custom_tool_service.py:89-109](), [Server/src/services/custom_tool_service.py:135-146](), [Server/src/services/tools/execute_custom_tool.py:26-59]()

## Validation and Testing

Before submitting a new tool, ensure it passes basic infrastructure checks.

1.  **Discovery Check**: Open the MCP for Unity window and verify your tool appears in the **Tools** section.
2.  **Telemetry**: New tools should be wrapped with the `@telemetry_tool` decorator on the Python side.
3.  **Logging**: Use the `@log_execution` decorator to ensure parameters and return values are captured.
4.  **Unit Testing**: Implement EditMode tests using `NUnit`. For example, `test_every_action_forwards_to_unity` in `Server/tests/test_manage_profiler.py` verifies that each action of `manage_profiler` correctly forwards to Unity.
Sources: [Server/src/services/registry/tool_registry.py:34-63](), [Server/tests/test_manage_profiler.py:113-127]()

---

# Page: Version Management and Release Process

# Version Management and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/beta-release.yml](.github/workflows/beta-release.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Server/uv.lock](Server/uv.lock)
- [tools/UPDATE_DOCS_PROMPT.md](tools/UPDATE_DOCS_PROMPT.md)
- [tools/check-unity-versions.ps1](tools/check-unity-versions.ps1)
- [tools/check-unity-versions.sh](tools/check-unity-versions.sh)
- [tools/hooks/pre-push](tools/hooks/pre-push)
- [tools/install-hooks.sh](tools/install-hooks.sh)
- [tools/tests/test_update_versions.py](tools/tests/test_update_versions.py)
- [tools/unity-versions.json](tools/unity-versions.json)
- [tools/update_versions.py](tools/update_versions.py)
- [unity-mcp-skill/references/resources-reference.md](unity-mcp-skill/references/resources-reference.md)

</details>



This page documents the version management system and release automation workflows for MCP for Unity. It covers version synchronization across package files, the two-branch development strategy, automated release pipelines, and the tooling that ensures version consistency.

For information on distribution channels, see [Distribution Channels](#9.1). For CI/CD workflow architecture, see [CI/CD Workflows](#9.3).

---

## Version Structure and Files

MCP for Unity maintains version numbers in multiple files that must stay synchronized. The project uses semantic versioning (MAJOR.MINOR.PATCH) with optional prerelease suffixes for beta versions.

### Version Files

| File | Purpose | Format | Example |
|------|---------|--------|---------|
| `MCPForUnity/package.json` | Unity package version | `X.Y.Z-beta.N` or `X.Y.Z` | `9.5.4-beta.11` |
| `Server/pyproject.toml` | Python package version | `X.Y.Z` or `X.Y.ZbYYYYMMDDHHMMSS` | `9.5.3` |
| `manifest.json` | MCPB bundle version | `X.Y.Z` | `9.5.3` |
| `Server/uv.lock` | Python dependency lock file | `X.Y.Z` | `10.1.0` |
| `Server/README.md` | Git URL version references | `@vX.Y.Z` | `@v9.5.3` |

**Version Format Rules:**

- **Unity Package (Beta)**: Uses `-beta.N` suffix where `N` increments with each push to the `beta` branch [[.github/workflows/beta-release.yml:56-61]]().
- **Unity Package (Stable)**: Clean semantic version `X.Y.Z` after release [[.github/workflows/release.yml:138-140]]().
- **Python Package (Beta)**: Uses PEP 440 beta format `X.Y.ZbYYYYMMDDHHMMSS` with a timestamp [[.github/workflows/beta-release.yml:205-207]]().
- **Python Package (Stable)**: Clean semantic version `X.Y.Z` matching the Unity package [[.github/workflows/release.yml:149-149]]().
- **`Server/uv.lock`**: The `mcpforunityserver` entry in `uv.lock` is updated to match the stable `X.Y.Z` version [[tools/update_versions.py:165-188]](). This ensures `uv sync --locked` passes after a version bump [[.github/workflows/python-tests.yml:51-54]]().

Sources: [MCPForUnity/package.json:34](), [tools/update_versions.py:36-42](), [.github/workflows/beta-release.yml:56-207](), [.github/workflows/release.yml:138-149](), [Server/uv.lock:1-105](), [tools/update_versions.py:165-188](), [.github/workflows/python-tests.yml:51-54]()

---

## Two-Branch Development Strategy

The codebase follows a structured two-branch flow to manage experimental features and stable releases.

### Branching Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Add new tool to beta'"]
        B["'Release version 1.0.0'"]
    end

    subgraph "Code Entity Space"
        branch_beta["branch:beta"]
        branch_main["branch:main"]
        workflow_beta_release["workflow:.github/workflows/beta-release.yml"]
        workflow_release["workflow:.github/workflows/release.yml"]
        script_update_versions["script:tools/update_versions.py"]
    end

    A --> branch_beta
    branch_beta -- "Push to beta" --> workflow_beta_release
    workflow_beta_release -- "Updates versions" --> script_update_versions
    workflow_beta_release -- "Publishes beta" --> PyPI_beta[("PyPI (beta)")]

    B --> workflow_release
    workflow_release -- "Merges beta into main" --> branch_main
    workflow_release -- "Strips beta suffix" --> script_update_versions
    workflow_release -- "Bumps version" --> script_update_versions
    workflow_release -- "Creates tag & release" --> GitHub_Release[("GitHub Release")]
    GitHub_Release --> PyPI_stable[("PyPI (stable)")]
    GitHub_Release --> Docker_Image[("Docker Image")]
    GitHub_Release --> MCPB_Bundle[("MCPB Bundle")]

    branch_main -- "Sync Back (manual merge)" --> branch_beta
```
Sources: [.github/workflows/beta-release.yml:1-14](), [.github/workflows/release.yml:1-19]()

**Branch Purposes:**

- **`beta`**: The integration branch for all feature development. Every push to this branch that touches `Server/` or `MCPForUnity/` triggers a pre-release publish [[.github/workflows/beta-release.yml:8-13]]().
- **`main`**: The stable branch matching the latest GitHub release tag. It is only updated via the manual `release.yml` workflow [[.github/workflows/release.yml:8-19]]().

Sources: [.github/workflows/beta-release.yml:1-14](), [.github/workflows/release.yml:1-19]()

---

## Version Synchronization Tool

The `tools/update_versions.py` script is the central utility for ensuring version consistency. It handles JSON parsing for Unity files and regex replacement for Python and Markdown files.

### Key Functions

- `load_package_version()`: Reads the source of truth from `MCPForUnity/package.json` [[tools/update_versions.py:45-56]]().
- `update_package_json()`: Updates the Unity package version [[tools/update_versions.py:59-82]]().
- `update_manifest_json()`: Updates the `manifest.json` file [[tools/update_versions.py:87-110]]().
- `update_pyproject_toml()`: Updates the Python `pyproject.toml` using regex `^version = "([^"]+)"` [[tools/update_versions.py:111-141]]().
- `update_uv_lock()`: Updates the `mcpforunityserver` entry in `Server/uv.lock` to match the new version. This is crucial for `uv sync --locked` to pass [[tools/update_versions.py:165-188]]().
- `update_server_readme()` and `update_root_readme()`: Updates git+https URLs with the new version tag [[tools/update_versions.py:194-250]]().

### Usage

```bash
# Sync all files to a specific version
python3 tools/update_versions.py --version 9.6.0

# Dry run to see changes
python3 tools/update_versions.py --dry-run
```

Sources: [tools/update_versions.py:1-205]()

---

## Release Workflows

### Beta Release (Automated)

The `beta-release.yml` workflow automates the pre-release process. It includes a loop-prevention guard to ensure the bot doesn't trigger its own workflow [[.github/workflows/beta-release.yml:18-18]]().

1.  **Unity Version Bump**: Increments the `-beta.N` suffix in `package.json` [[.github/workflows/beta-release.yml:56-75]]().
2.  **PR Creation**: Creates a temporary branch and a PR to the `beta` branch with the version bump [[.github/workflows/beta-release.yml:121-142]]().
3.  **Auto-Merge**: Automatically merges the version bump PR [[.github/workflows/beta-release.yml:153-153]]().
4.  **PyPI Publish**: Generates a PEP 440 compliant version (e.g., `9.6.0b202310271200`) and publishes to PyPI [[.github/workflows/beta-release.yml:205-215]]().

Sources: [.github/workflows/beta-release.yml:1-229]()

### Stable Release (Manual)

The `release.yml` workflow is triggered manually on the `main` branch via `workflow_dispatch` [[.github/workflows/release.yml:8-19]]().

1.  **Validation**: Ensures the workflow is running on `main` [[.github/workflows/release.yml:51-54]]().
2.  **Merge Beta**: Merges the `beta` branch into `main` [[.github/workflows/release.yml:125-125]]().
3.  **Strip Suffix**: Removes the `-beta.N` string to create a stable semantic version [[.github/workflows/release.yml:138-144]]().
4.  **Version Bump**: Bumps the version (patch, minor, or major) based on user input [[.github/workflows/release.yml:175-191]]().
5.  **Tag and Release**: Creates a git tag and a GitHub Release [[.github/workflows/release.yml:205-205]]().

### Release Data Flow

```mermaid
graph TD
    subgraph "Input Space"
        UserInputs[("User: inputs.version_bump")]
        PackageJson[("MCPForUnity/package.json")]
    end

    subgraph "Logic: release.yml"
        ComputeNewVersion[("Compute: new_version")]
        UpdateVersionsScript[("script: tools/update_versions.py")]
        GitTag[("git_tag_vX.Y.Z")]
    end

    subgraph "Output Space"
        PyPIStable[("PyPI: mcpforunityserver (stable)")]
        DockerImage[("Docker: mcp-for-unity-server")]
        GitHubRelease[("GitHub_Release_Tag")]
        MCPBBundle[("MCPB_Bundle")]
    end

    UserInputs --> ComputeNewVersion
    PackageJson --> ComputeNewVersion
    ComputeNewVersion --> UpdateVersionsScript
    UpdateVersionsScript --> GitTag
    GitTag --> PyPIStable
    GitTag --> DockerImage
    GitTag --> GitHubRelease
    GitTag --> MCPBBundle
```

Sources: [.github/workflows/release.yml:1-245](), [.github/actions/publish-pypi/action.yml:1-22](), [.github/actions/publish-docker/action.yml:1-111](), [tools/generate_mcpb.py:41-107]()

---

## Documentation and Release Note Sync

The project uses automated synchronization to keep documentation and release notes up to date with the codebase.

### Tool/Resource Documentation
Whenever tools or resources are modified, developers are encouraged to use the `tools/UPDATE_DOCS_PROMPT.md` to guide an LLM in updating:
- `manifest.json` (Tool list) [[tools/UPDATE_DOCS_PROMPT.md:29-33]]()
- `README.md` (Available Tools/Resources) [[tools/UPDATE_DOCS_PROMPT.md:35-45]]()
- `docs/i18n/README-zh.md` (Chinese translations) [[tools/UPDATE_DOCS_PROMPT.md:46-50]]()

The `manifest.json` file is particularly critical as it acts as the source for the MCPB bundle generation [[tools/generate_mcpb.py:30-38]]().

### Bundle Generation
The `tools/generate_mcpb.py` script packages the server for Anthropic's Model Context Protocol Bundle format. It uses `.mcpbignore` to exclude development artifacts like `TestProjects/` and `CustomTools/` [[.mcpbignore:1-83]]().

Sources: [tools/UPDATE_DOCS_PROMPT.md:1-82](), [tools/generate_mcpb.py:1-147](), [.mcpbignore:1-82]()

---

# Page: Documentation Website

# Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-deploy.yml](.github/workflows/docs-deploy.yml)
- [.github/workflows/stats.yml](.github/workflows/stats.yml)
- [MCPForUnity/Editor/Windows/Components/Resources/McpResourcesSection.cs](MCPForUnity/Editor/Windows/Components/Resources/McpResourcesSection.cs)
- [docs/images/connector.svg](docs/images/connector.svg)
- [docs/wiki/V10.md](docs/wiki/V10.md)
- [tools/sync_release_notes.py](tools/sync_release_notes.py)
- [website/.gitignore](website/.gitignore)
- [website/README.md](website/README.md)
- [website/docs/architecture/external-analytics.md](website/docs/architecture/external-analytics.md)
- [website/docs/architecture/instance-routing.md](website/docs/architecture/instance-routing.md)
- [website/docs/architecture/python-layers.md](website/docs/architecture/python-layers.md)
- [website/docs/architecture/transports.md](website/docs/architecture/transports.md)
- [website/docs/architecture/unity-compat.md](website/docs/architecture/unity-compat.md)
- [website/docs/contributing/docs.md](website/docs/contributing/docs.md)
- [website/docs/getting-started/clients.md](website/docs/getting-started/clients.md)
- [website/docs/getting-started/first-prompt.md](website/docs/getting-started/first-prompt.md)
- [website/docs/getting-started/index.md](website/docs/getting-started/index.md)
- [website/docs/guides/multi-instance.md](website/docs/guides/multi-instance.md)
- [website/docs/guides/roslyn.md](website/docs/guides/roslyn.md)
- [website/docs/guides/tool-groups.md](website/docs/guides/tool-groups.md)
- [website/docs/migrations/v10.md](website/docs/migrations/v10.md)
- [website/docs/migrations/v6.md](website/docs/migrations/v6.md)
- [website/docs/releases.md](website/docs/releases.md)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/scripts/fetch-stats.mjs](website/scripts/fetch-stats.mjs)
- [website/scripts/fetch-stats.test.mjs](website/scripts/fetch-stats.test.mjs)
- [website/scripts/gen-brand-assets.mjs](website/scripts/gen-brand-assets.mjs)
- [website/sidebars.js](website/sidebars.js)
- [website/src/components/HomeFeatures/index.js](website/src/components/HomeFeatures/index.js)
- [website/src/components/HomeFeatures/styles.module.css](website/src/components/HomeFeatures/styles.module.css)
- [website/src/components/HomeHero/index.js](website/src/components/HomeHero/index.js)
- [website/src/components/HomeHero/styles.module.css](website/src/components/HomeHero/styles.module.css)
- [website/src/components/HomeStats/index.js](website/src/components/HomeStats/index.js)
- [website/src/components/HomeStats/styles.module.css](website/src/components/HomeStats/styles.module.css)
- [website/src/css/custom.css](website/src/css/custom.css)
- [website/src/pages/index.js](website/src/pages/index.js)
- [website/static/.nojekyll](website/static/.nojekyll)
- [website/static/img/android-chrome-192.png](website/static/img/android-chrome-192.png)
- [website/static/img/android-chrome-512.png](website/static/img/android-chrome-512.png)
- [website/static/img/apple-touch-icon.png](website/static/img/apple-touch-icon.png)
- [website/static/img/favicon-32.png](website/static/img/favicon-32.png)
- [website/static/img/favicon.png](website/static/img/favicon.png)
- [website/static/img/github-social-preview.png](website/static/img/github-social-preview.png)
- [website/static/img/logo.png](website/static/img/logo.png)
- [website/static/img/social-card.png](website/static/img/social-card.png)
- [website/static/robots.txt](website/static/robots.txt)

</details>



The MCP for Unity documentation is built using Docusaurus 3 and resides in the `website/` directory of the repository. This page details its structure, content generation, deployment, and key components.

## Documentation Structure

The Docusaurus site organizes content into several categories, managed by `website/sidebars.js` [website/sidebars.js:7-108]().

### `docs/` Directory
The `docs/` directory [website/docs/contributing/docs.md:17]() contains all the Markdown files for the documentation. These are categorized as follows:

*   **Hand-written pages**:
    *   `getting-started/`: Guides for initial setup and basic usage [website/sidebars.js:10-20]().
    *   `guides/`: Practical guides for various features and workflows [website/sidebars.js:22-37]().
    *   `architecture/`: Detailed explanations of the system's architecture [website/sidebars.js:66-81]().
    *   `contributing/`: Information for developers contributing to the project [website/sidebars.js:83-91]().
    *   `migrations/`: Release notes and migration guides for different versions [website/sidebars.js:95-102]().
    *   `releases.md`: Generated from GitHub Releases API [website/docs/contributing/docs.md:95]().

*   **Auto-generated reference pages**:
    *   `reference/tools/`: Comprehensive reference for all MCP tools [website/docs/contributing/docs.md:18]().
    *   `reference/resources/`: Catalog of read-only MCP resources [website/docs/contributing/docs.md:19]().

### Sidebars
The navigation sidebar is defined in `website/sidebars.js` [website/sidebars.js:7-108](). It structures the documentation into categories like "Getting Started", "Guides", "Reference", "Architecture", "Contributing", and "Migrations". The "Tools" category within "Reference" uses an `autogenerated` type to dynamically include all tool documentation [website/sidebars.js:54]().

### Docusaurus Configuration
The main Docusaurus configuration is in `website/docusaurus.config.js` [website/docusaurus.config.js:60-207](). This file defines:
*   Site metadata (title, tagline, favicon) [website/docusaurus.config.js:61-63]().
*   Deployment settings for GitHub Pages [website/docusaurus.config.js:66-73]().
*   `customFields` to inject build-time statistics into homepage components [website/docusaurus.config.js:75-82]().
*   Typography settings, loading custom fonts like Satoshi and JetBrains Mono [website/docusaurus.config.js:89-122]().
*   Markdown parsing format, set to `detect` to handle both CommonMark (`.md`) and MDX (`.mdx`) [website/docusaurus.config.js:129-133](). This is crucial for auto-generated tool reference pages which contain literal `{name: value}` and `<T>` that would otherwise be parsed as JS expressions or JSX tags [website/docusaurus.config.js:129-133]().
*   Plugins, including local search (`@easyops-cn/docusaurus-search-local`) [website/docusaurus.config.js:163-171]() and client redirects [website/docusaurus.config.js:174-181]().
*   Theme configuration for the navbar, image, and metadata [website/docusaurus.config.js:188-207]().

Sources:
*   [website/sidebars.js:7-108]()
*   [website/docusaurus.config.js:60-207]()
*   [website/docs/contributing/docs.md:17-19]()

## Generated Tool and Resource Reference

The tool and resource reference pages under `website/docs/reference/` are automatically generated by the `tools/generate_docs_reference.py` script [website/docs/contributing/docs.md:18-19]().

### Generation Process
1.  The `generate_docs_reference.py` script inspects the Python server's tool and resource definitions located under `Server/src/services/tools/` and `Server/src/services/resources/` [website/docs/contributing/docs.md:18-19]().
2.  It creates Markdown files for each tool and resource, including their descriptions, parameters, and examples.
3.  The script preserves content within `<!-- examples:start -->` and `<!-- examples:end -->` markers in existing files, allowing manual additions of usage examples that persist across regenerations [website/docs/contributing/docs.md:36-42]().
4.  A pre-commit hook (installed via `tools/install-hooks.sh`) automatically runs this script when changes are staged in the relevant `Server/src/services/` directories [website/docs/contributing/docs.md:84]().
5.  CI also verifies that the generated documentation is up-to-date; if not, the PR fails [website/docs/contributing/docs.md:91]().

### Tool and Resource Counts
The `website/docusaurus.config.js` file includes functions to count the number of reference tools and resources at build time:
*   `countReferenceTools()`: Counts Markdown files in `docs/reference/tools/`, excluding `index.md` [website/docusaurus.config.js:32-34]().
*   `countToolGroups()`: Counts subdirectories in `docs/reference/tools/` to determine the number of tool groups [website/docusaurus.config.js:37-44]().
*   `countReferenceResources()`: Counts the number of `## ` headings in `docs/reference/resources/index.md` to determine the number of resources [website/docusaurus.config.js:46-50]().
These counts are then exposed via `siteConfig.customFields` [website/docusaurus.config.js:75-82]() for use in homepage components.

#### Diagram: Documentation Generation Flow
```mermaid
graph TD
    A["`Server/src/services/tools/`"] --> B["`tools/generate_docs_reference.py`"];
    A["`Server/src/services/resources/`"] --> B;
    B --> C["`website/docs/reference/tools/*.md`"];
    B --> D["`website/docs/reference/resources/index.md`"];
    E["`website/docs/contributing/docs.md`"] -- "Preserves content within markers" --> B;
    F["Pre-commit Hook"] --> B;
    G["CI (`.github/workflows/docs-generate.yml`)"] --> B;
    C --> H["Docusaurus Build"];
    D --> H;
    H --> I["Published Documentation"];
```
Sources:
*   [website/docs/contributing/docs.md:18-19]()
*   [website/docs/contributing/docs.md:36-42]()
*   [website/docs/contributing/docs.md:84]()
*   [website/docs/contributing/docs.md:91]()
*   [website/docusaurus.config.js:32-34]()
*   [website/docusaurus.config.js:37-44]()
*   [website/docusaurus.config.js:46-50]()
*   [website/docusaurus.config.js:75-82]()

## Homepage Components

The homepage (`website/src/pages/index.js`) [website/src/pages/index.js]() utilizes several React components to display key information and statistics:

*   **`HomeHero`**: Displays the main headline, tagline, installation instructions for the Unity Package Manager (UPM), and a demo video [website/src/components/HomeHero/index.js:10-98](). It fetches the `latestVersion` from `siteConfig.customFields` [website/src/components/HomeHero/index.js:11-12]().
*   **`HomeFeatures`**: Highlights key features of MCP for Unity [website/src/components/HomeFeatures/index.js]().
*   **`HomeStats`**: Presents adoption statistics, including tool counts, resource counts, and supported client counts. These numbers are sourced from `siteConfig.customFields` [website/src/components/HomeStats/index.js](), which are populated at build time by `docusaurus.config.js` [website/docusaurus.config.js:75-82]().

Sources:
*   [website/src/pages/index.js]()
*   [website/src/components/HomeHero/index.js:10-98]()
*   [website/src/components/HomeHero/index.js:11-12]()
*   [website/src/components/HomeFeatures/index.js]()
*   [website/src/components/HomeStats/index.js]()
*   [website/docusaurus.config.js:75-82]()

## Stats Fetching

The documentation site includes a mechanism to fetch and display various project statistics. This is primarily handled by the `website/scripts/fetch-stats.mjs` script [website/scripts/fetch-stats.mjs:1-101]() and integrated into the Docusaurus build process.

### Data Sources
The `fetch-stats.mjs` script gathers data from:
*   **PyPI**: Recent download counts for the `mcpforunityserver` package from `pypistats.org` [website/scripts/fetch-stats.mjs:1-2,72]().
*   **GitHub API**: Repository stars, forks, unique cloners, and unique viewers for `CoplayDev/unity-mcp` [website/scripts/fetch-stats.mjs:2-2,73-74](). Access to traffic data (cloners/viewers) requires a GitHub PAT with `Administration: read` permissions [website/scripts/fetch-stats.mjs:43-45,61-63]().
*   **GoatCounter**: Total pageviews for the documentation site, if provisioned [website/scripts/fetch-stats.mjs:88-92]().

### `buildStats` and `renderSummary`
*   The `buildStats` function [website/scripts/fetch-stats.mjs:16-28]() aggregates data from these sources into a unified object.
*   The `renderSummary` function [website/scripts/fetch-stats.mjs:30-69]() formats these statistics into a Markdown table, clearly distinguishing "real-user signals" from "reach proxy" (like PyPI downloads, which are heavily inflated) [website/scripts/fetch-stats.mjs:41-42,53](). This summary is intended for maintainers and is posted to the GitHub Actions run summary, not publicly displayed on the site [website/docs/architecture/external-analytics.md:22-23,34-35]().

### Integration with Docusaurus
The `docusaurus.config.js` file uses functions like `countConfigurators()`, `countReferenceTools()`, `countToolGroups()`, and `countReferenceResources()` [website/docusaurus.config.js:16-50]() to calculate statistics at build time. These are then passed to `customFields` [website/docusaurus.config.js:75-82]() and consumed by homepage components like `HomeStats` [website/src/components/HomeStats/index.js]().

#### Diagram: Stats Fetching and Integration
```mermaid
graph TD
    A["`website/scripts/fetch-stats.mjs`"] --> B["PyPI API"];
    A --> C["GitHub API"];
    A --> D["GoatCounter API"];
    B --> E["`normalizePypiRecent()`"];
    C --> F["GitHub Repo Data"];
    D --> G["Web Pageviews"];
    E --> H["`buildStats()`"];
    F --> H;
    G --> H;
    H --> I["`renderSummary()`"];
    I --> J["GitHub Actions Step Summary"];

    K["`website/docusaurus.config.js`"] --> L["`countConfigurators()`"];
    K --> M["`countReferenceTools()`"];
    K --> N["`countToolGroups()`"];
    K --> O["`countReferenceResources()`"];
    L --> P["`siteConfig.customFields.supportedClientCount`"];
    M --> Q["`siteConfig.customFields.toolCount`"];
    N --> R["`siteConfig.customFields.toolGroupCount`"];
    O --> S["`siteConfig.customFields.resourceCount`"];
    P --> T["`HomeStats` Component"];
    Q --> T;
    R --> T;
    S --> T;
    T --> U["Homepage (`index.js`)"];
```
Sources:
*   [website/scripts/fetch-stats.mjs:1-101]()
*   [website/scripts/fetch-stats.mjs:1-2]()
*   [website/scripts/fetch-stats.mjs:72]()
*   [website/scripts/fetch-stats.mjs:2-2]()
*   [website/scripts/fetch-stats.mjs:73-74]()
*   [website/scripts/fetch-stats.mjs:43-45]()
*   [website/scripts/fetch-stats.mjs:61-63]()
*   [website/scripts/fetch-stats.mjs:88-92]()
*   [website/scripts/fetch-stats.mjs:16-28]()
*   [website/scripts/fetch-stats.mjs:30-69]()
*   [website/scripts/fetch-stats.mjs:41-42]()
*   [website/scripts/fetch-stats.mjs:53]()
*   [website/docs/architecture/external-analytics.md:22-23]()
*   [website/docs/architecture/external-analytics.md:34-35]()
*   [website/docusaurus.config.js:16-50]()
*   [website/docusaurus.config.js:75-82]()
*   [website/src/components/HomeStats/index.js]()

## Docs-Deploy Workflow

The documentation site is built and deployed automatically using GitHub Actions.

### Workflow Definition
The `docs-deploy.yml` workflow [website/.github/workflows/docs-deploy.yml:1-98]() is triggered on:
*   `push` events to the `beta` branch, specifically when changes occur in `website/`, `docs/`, or the Python server's tool/resource/registry directories [website/.github/workflows/docs-deploy.yml:10-19]().
*   `pull_request` events targeting `beta` or `main` branches, with similar path filtering [website/.github/workflows/docs-deploy.yml:20-28]().
*   Manual `workflow_dispatch` [website/.github/workflows/docs-deploy.yml:29]().

### Build and Deploy Steps
1.  **Checkout**: Fetches the full Git history (`fetch-depth: 0`) to enable Docusaurus's `showLastUpdateTime` and `showLastUpdateAuthor` features [website/.github/workflows/docs-deploy.yml:46-51]().
2.  **Setup Node**: Configures Node.js environment and caches `npm` dependencies [website/.github/workflows/docs-deploy.yml:56-61]().
3.  **Install dependencies**: Runs `npm ci` in the `website/` directory [website/.github/workflows/docs-deploy.yml:64-65]().
4.  **Setup Pages**: Configures GitHub Pages for deployment, only on `push` to `beta` [website/.github/workflows/docs-deploy.yml:68-70]().
5.  **Build**: Executes `npm run build` in the `website/` directory. It injects the `GOATCOUNTER_CODE` environment variable if available, enabling cookieless analytics [website/.github/workflows/docs-deploy.yml:73-79]().
6.  **Upload Pages artifact**: Uploads the built site (`website/build`) as an artifact, only on `push` to `beta` [website/.github/workflows/docs-deploy.yml:81-85]().
7.  **Deploy to GitHub Pages**: This job depends on the `build` job and runs only on `push` to `beta`. It uses `actions/deploy-pages@v4` to publish the artifact to `https://coplaydev.github.io/unity-mcp/` [website/.github/workflows/docs-deploy.yml:88-98]().

### Release Notes Synchronization
The `tools/sync_release_notes.py` script [tools/sync_release_notes.py]() is responsible for synchronizing release notes:
*   It fetches release information from the GitHub Releases API.
*   It generates `website/docs/releases.md` with the full release history [website/docs/contributing/docs.md:97-98]().
*   It updates the "Recent Updates" block in the root `README.md` with the latest five releases [website/docs/contributing/docs.md:99-100]().
This synchronization is handled by the `sync-releases.yml` workflow [website/.github/workflows/sync-releases.yml]() and is triggered on `release` events or manually [website/docs/contributing/docs.md:101-107]().

Sources:
*   [website/.github/workflows/docs-deploy.yml:1-98]()
*   [website/.github/workflows/docs-deploy.yml:10-19]()
*   [website/.github/workflows/docs-deploy.yml:20-28]()
*   [website/.github/workflows/docs-deploy.yml:29]()
*   [website/.github/workflows/docs-deploy.yml:46-51]()
*   [website/.github/workflows/docs-deploy.yml:56-61]()
*   [website/.github/workflows/docs-deploy.yml:64-65]()
*   [website/.github/workflows/docs-deploy.yml:68-70]()
*   [website/.github/workflows/docs-deploy.yml:73-79]()
*   [website/.github/workflows/docs-deploy.yml:81-85]()
*   [website/.github/workflows/docs-deploy.yml:88-98]()
*   [tools/sync_release_notes.py]()
*   [website/docs/contributing/docs.md:97-98]()
*   [website/docs/contributing/docs.md:99-100]()
*   [website/.github/workflows/sync-releases.yml]()
*   [website/docs/contributing/docs.md:101-107]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/beta-release.yml](.github/workflows/beta-release.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Server/uv.lock](Server/uv.lock)
- [tools/UPDATE_DOCS_PROMPT.md](tools/UPDATE_DOCS_PROMPT.md)
- [tools/tests/test_update_versions.py](tools/tests/test_update_versions.py)
- [tools/update_versions.py](tools/update_versions.py)
- [unity-mcp-skill/references/resources-reference.md](unity-mcp-skill/references/resources-reference.md)

</details>



This page documents the deployment strategies, distribution channels, and operational procedures for MCP for Unity. It covers release automation, version management, artifact publishing, and server lifecycle management. For development environment setup and local deployment tools, see [Development Environment Setup](#8.1) and [Local Package Deployment](#8.2). For CI/CD testing workflows, see [Testing Framework](#8.4) and [AI-Driven Testing](#8.5).

---

## Distribution Channels

MCP for Unity distributes artifacts through several primary channels, each targeting different user personas and integration scenarios.

### Channel Overview

| Channel | Artifact | Target Audience | Installation / Usage |
|---------|----------|-----------------|----------------------|
| **PyPI** | `mcpforunityserver` | Python developers, CLI users | `uvx mcpforunityserver` |
| **Docker Hub** | `msanatan/mcp-for-unity-server` | DevOps, containerized deployments | `docker run msanatan/mcp-for-unity-server` |
| **Unity Package Manager** | Git package | Unity developers | Add git URL in Package Manager |
| **MCPB Bundle** | `.mcpb` file | AI client auto-discovery | Import in Claude Desktop/Cursor/etc. |

### Distribution Architecture

```mermaid
graph TB
    subgraph "Source Repository"
        MainBranch["main branch"]
        PackageJson["MCPForUnity/package.json"]
        PyprojectToml["Server/pyproject.toml"]
        ManifestJson["manifest.json"]
    end
    
    subgraph "Release Workflow"
        ReleaseYml[".github/workflows/release.yml"]
        UpdateVersions["tools/update_versions.py"]
        GenerateMcpb["tools/generate_mcpb.py"]
    end
    
    subgraph "PyPI Distribution"
        UvBuild["uv build<br/>Server/dist/"]
        PypiPublish["pypa/gh-action-pypi-publish"]
        PypiRegistry["pypi.org/p/mcpforunityserver"]
    end
    
    subgraph "Docker Distribution"
        DockerBuild["docker build<br/>Server/Dockerfile"]
        DockerHub["msanatan/mcp-for-unity-server"]
    end
    
    subgraph "Unity Package Distribution"
        GitTag["Git tag: vX.Y.Z"]
        UPM["Unity Package Manager"]
    end
    
    MainBranch --> ReleaseYml
    ReleaseYml --> UpdateVersions
    UpdateVersions --> PackageJson
    UpdateVersions --> PyprojectToml
    UpdateVersions --> ManifestJson
    
    ReleaseYml --> UvBuild
    UvBuild --> PypiPublish
    PypiPublish --> PypiRegistry
    
    ReleaseYml --> DockerBuild
    DockerBuild --> DockerHub
    
    ReleaseYml --> GitTag
    GitTag --> UPM
    
    ReleaseYml --> GenerateMcpb
    GenerateMcpb --> GithubRelease["GitHub Release Assets (.mcpb)"]
```

**Sources:** [.github/workflows/release.yml:261-362](), [tools/update_versions.py:1-11](), [tools/generate_mcpb.py]()

For details, see [Distribution Channels](#9.1).

---

## Version Management

MCP for Unity maintains version consistency across the Unity package, the Python server, and various manifests through automated synchronization.

### Version File Synchronization

The `tools/update_versions.py` script acts as the single source of truth for version propagation across the codebase [tools/update_versions.py:1-10]().

```mermaid
graph LR
    subgraph "Version Sources"
        PackageJson["MCPForUnity/package.json"]
        PyprojectToml["Server/pyproject.toml"]
        ManifestJson["manifest.json"]
        UvLock["Server/uv.lock"]
    end
    
    subgraph "Documentation References"
        ServerReadme["Server/README.md"]
        RootReadme["README.md"]
        ZhReadme["docs/i18n/README-zh.md"]
    end
    
    UpdateScript["tools/update_versions.py"]
    
    UpdateScript -.-> PackageJson
    UpdateScript -.-> PyprojectToml
    UpdateScript -.-> ManifestJson
    UpdateScript -.-> UvLock
    UpdateScript -.-> ServerReadme
    UpdateScript -.-> RootReadme
    UpdateScript -.-> ZhReadme
```

**Sources:** [tools/update_versions.py:1-42](), [MCPForUnity/package.json:1-5](), [Server/pyproject.toml:1-10](), [Server/uv.lock:1-15]()

### Versioning Functions
The script implements specific logic for different file formats:
- `update_package_json`: Updates the `version` field in the Unity `package.json` [tools/update_versions.py:61-84]().
- `update_pyproject_toml`: Uses regex to update the `version = "..."` line in the Python project config [tools/update_versions.py:113-143]().
- `update_manifest_json`: Updates the MCP bundle manifest [tools/update_versions.py:87-110]().
- `update_uv_lock`: Updates the `mcpforunityserver` entry in `Server/uv.lock` to ensure `uv sync --locked` passes [tools/update_versions.py:165-190]().

**Sources:** [tools/update_versions.py:61-84](), [tools/update_versions.py:113-143](), [tools/update_versions.py:87-110](), [tools/update_versions.py:165-190]()

---

## Release Workflow Automation

The project utilizes GitHub Actions for stable and pre-release (beta) distribution.

### Release Pipelines

| Workflow | Branch | Purpose |
|----------|--------|---------|
| `release.yml` | `main` | Production release, PyPI stable, Docker `latest`, GitHub Release [ .github/workflows/release.yml:1-20 ]() |
| `beta-release.yml` | `beta` | Pre-release, PyPI `--pre`, version bump automation [ .github/workflows/beta-release.yml:1-14 ]() |

### Release Gates
Both workflows require successful completion of:
- `unity_tests`: EditMode/PlayMode tests [ .github/workflows/release.yml:22-27 ]()
- `python_tests`: Pytest suite for the server [ .github/workflows/release.yml:29-34 ]()

### Beta Automation
The `beta-release.yml` workflow automatically increments the beta suffix (e.g., `9.4.0-beta.1` to `9.4.0-beta.2`) and creates a PR back to the `beta` branch when changes are pushed [ .github/workflows/beta-release.yml:55-75 ](). This ensures that the Unity package version is always a pre-release version on the `beta` branch.

**Sources:** [.github/workflows/release.yml:1-20](), [.github/workflows/beta-release.yml:1-14](), [.github/workflows/release.yml:22-27](), [.github/workflows/release.yml:29-34](), [.github/workflows/beta-release.yml:55-75]()

For details, see [CI/CD Workflows](#9.3).

---

## Server Management

In production and local development, the `ServerManagementService` handles the lifecycle of the Python server process from within Unity.

### Process Lifecycle and Safety
The service ensures that only one server instance manages a specific project port to avoid conflicts. It uses `IPidFileManager` to track PIDs and `IProcessDetector` to verify process identity before termination [MCPForUnity/Editor/Services/ServerManagementService.cs:17-50]().

```mermaid
graph TD
    subgraph "Unity Code Entity Space"
        SMS["ServerManagementService"]
        PFM["PidFileManager"]
        PD["ProcessDetector"]
        TL["TerminalLauncher"]
    end

    SMS -- "Check Running" --> PD
    SMS -- "Read/Write PID" --> PFM
    SMS -- "Launch Headless" --> TL
    
    TL -- "Redirect to" --> LogFile["GetLocalHttpServerLaunchLogPath()"]
    SMS -- "Clear Cache" --> UV["uv cache clean"]
```

**Sources:** [MCPForUnity/Editor/Services/ServerManagementService.cs:17-50](), [MCPForUnity/Editor/Services/ServerManagementService.cs:142-161]()

### Key Operations
- **Auto-Start**: `HttpAutoStartHandler` uses `InitializeOnLoad` to restore sessions on editor load if the user enabled the setting [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:17-43]().
- **Cache Management**: `ClearUvxCache()` allows clearing the `uv` cache if the server package becomes corrupted or stale [MCPForUnity/Editor/Services/ServerManagementService.cs:142-161]().
- **PID Management**: Uses `EditorPrefKeys` to persist server state like `LastLocalHttpServerPid` and `LastLocalHttpServerPort` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:11-12]().
- **Instance Tokens**: Employs `LastLocalHttpServerInstanceToken` to reduce PID reuse risk during process detection [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:16]().

**Sources:** [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:17-43](), [MCPForUnity/Editor/Services/ServerManagementService.cs:142-161](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:11-12](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:16]()

For details, see [Server Management](#9.4).

---

## Remote Server Operations

For multi-tenant or remote deployments, MCP for Unity supports an API Key authentication system and instance routing.

### Authentication and Security
- **API Key Storage**: Stored in `EditorPrefs` using the key defined in `EditorPrefKeys.ApiKey` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:67]() and managed via the connection UI [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:161-167]().
- **Transport Modes**: The connection section supports `HTTPLocal`, `HTTPRemote`, and `Stdio` [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:23-28]().
- **Security Policy**: Includes toggles for `AllowLanHttpBind` and `AllowInsecureRemoteHttp` to control network exposure [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:33-34]().

**Sources:** [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:67](), [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:161-167](), [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:23-28](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:33-34]()

For details, see [Remote Server Authentication](#9.5).

---

## Advanced Operations UI

The `McpConnectionSection` provides the primary interface for managing the connection, including a "Start HTTP Server" button and manual command generation for troubleshooting [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:87-107]().

### Operations Control Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks Start Server"]
        ConfigAction["User changes Transport"]
    end

    subgraph "Code Entity Space"
        UI["McpConnectionSection"]
        SMS_Int["IServerManagementService"]
        ECC["EditorConfigurationCache"]
        EPK["EditorPrefKeys"]
    end

    UserAction --> UI
    UI -- "Calls" --> SMS_Int
    ConfigAction --> UI
    UI -- "Updates" --> ECC
    ECC -- "Persists to" --> EPK
```

**Sources:** [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:20-50](), [MCPForUnity/Editor/Services/IServerManagementService.cs:63-68](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:9-10]()

---

# Page: Distribution Channels

# Distribution Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/publish-docker/action.yml](.github/actions/publish-docker/action.yml)
- [.github/actions/publish-pypi/action.yml](.github/actions/publish-pypi/action.yml)
- [MCPForUnity/Editor/Services/IPackageUpdateService.cs](MCPForUnity/Editor/Services/IPackageUpdateService.cs)
- [MCPForUnity/Editor/Services/IPackageUpdateService.cs.meta](MCPForUnity/Editor/Services/IPackageUpdateService.cs.meta)
- [MCPForUnity/Editor/Services/PackageUpdateService.cs](MCPForUnity/Editor/Services/PackageUpdateService.cs)
- [MCPForUnity/Editor/Services/PackageUpdateService.cs.meta](MCPForUnity/Editor/Services/PackageUpdateService.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs.meta)
- [tools/prepare_unity_asset_store_release.py](tools/prepare_unity_asset_store_release.py)

</details>



This document describes the distribution mechanisms for Unity MCP, covering both the Python server component and the Unity Editor plugin. It explains how artifacts are generated, published, and consumed by end users through various package managers and distribution platforms.

For information about the CI/CD workflows that automate these distributions, see [CI/CD Workflows](9.3). For Docker-specific deployment details, see [9.2 Docker Deployment]().

---

## Overview

Unity MCP is distributed through multiple channels to support different installation workflows and user preferences. The system consists of two primary components that are distributed independently:

1.  **Python Server** (`mcpforunityserver`) - The MCP protocol server that AI clients connect to.
2.  **Unity Package** (`com.coplaydev.unity-mcp`) - The Unity Editor plugin that communicates with the server.

Each component is available through multiple distribution channels, synchronized to the same version number to ensure compatibility.

### Distribution Channel Matrix

| Component | Channel | Package Name | Version Source |
| :--- | :--- | :--- | :--- |
| Python Server | PyPI | `mcpforunityserver` | [Server/pyproject.toml:94]() |
| Python Server | Docker Hub | `msanatan/mcp-for-unity-server` | [Server/pyproject.toml:94]() |
| Python Server | Git Source | N/A (direct clone) | [Server/pyproject.toml:94]() |
| Unity Package | Unity Package Manager (Git) | `com.coplaydev.unity-mcp` | [MCPForUnity/package.json:34]() |
| Unity Package | Asset Store (Manual) | `MCPForUnity` | [MCPForUnity/package.json:34]() |
| MCPB Bundle | GitHub Releases | `unity-mcp-{version}.mcpb` | [manifest.json:35]() |

**Sources:** [Server/pyproject.toml:94](), [MCPForUnity/package.json:34](), [tools/update_versions.py:37-42]()

---

## Distribution Architecture

The following diagram bridges the **Natural Language Space** (Distribution Concepts) to the **Code Entity Space** (Scripts and Workflow files).

### Release Flow and Code Entities
```mermaid
graph TB
    subgraph "Source_Repository"
        PyProjectToml["Server/pyproject.toml<br/>version field"]
        PackageJson["MCPForUnity/package.json<br/>version field"]
        ManifestJson["manifest.json<br/>version field"]
    end
    
    subgraph "Automation_Scripts"
        UpdateVersions["tools/update_versions.py<br/>load_package_version()<br/>update_manifest_json()"]
        GenerateMCPB["tools/generate_mcpb.py<br/>generate_mcpb()<br/>create_manifest()"]
        PrepareAssetStore["tools/prepare_unity_asset_store_release.py<br/>replace_once()<br/>remove_line_exact()"]
    end
    
    subgraph "GitHub_Workflows"
        ReleaseYml[".github/workflows/release.yml<br/>publish_pypi_stable job<br/>publish_docker job"]
        BetaReleaseYml[".github/workflows/beta-release.yml<br/>publish_pypi_prerelease job"]
    end
    
    subgraph "Distribution_Endpoints"
        PyPI["PyPI Registry<br/>mcpforunityserver"]
        DockerHub["Docker Hub<br/>msanatan/mcp-for-unity-server"]
        GitHubRelease["GitHub Releases<br/>.mcpb artifacts"]
        UnityPM["Unity Package Manager<br/>git URL"]
        AssetStore["Unity Asset Store<br/>Modified Package"]
    end
    
    PyProjectToml --> UpdateVersions
    PackageJson --> UpdateVersions
    ManifestJson --> UpdateVersions
    
    UpdateVersions --> ReleaseYml
    UpdateVersions --> BetaReleaseYml
    
    GenerateMCPB --> ReleaseYml
    
    PrepareAssetStore --> AssetStore
    
    ReleaseYml --> PyPI
    ReleaseYml --> DockerHub
    ReleaseYml --> GitHubRelease
    BetaReleaseYml --> PyPI
    
    PackageJson --> UnityPM
```

**Sources:** [.github/workflows/release.yml:1-100](), [.github/workflows/beta-release.yml:1-100](), [tools/update_versions.py:1-50](), [tools/generate_mcpb.py:1-50](), [tools/prepare_unity_asset_store_release.py:1-70]()

---

## Python Server Distribution

The Python server component is distributed through PyPI (stable and pre-release), Docker Hub, and direct Git source installation.

### PyPI Distribution (Stable and Pre-release)

The canonical Python package `mcpforunityserver` is published to PyPI. The repository maintains a two-branch flow (main/beta) for stable and pre-releases.

*   **Stable Releases:** Published from the `main` branch via the `Release` workflow. The workflow merges `beta` into `main` and strips the prerelease suffix before publishing [ .github/workflows/release.yml:129-153]().
*   **Beta Releases:** Published from the `beta` branch via the `Beta Release (PyPI Pre-release)` workflow [.github/workflows/beta-release.yml:1-10](). It automatically generates beta versions like `vX.Y.Z-beta.N` [.github/workflows/beta-release.yml:56-61]().

**Installation Methods:**

```bash
# Run stable version directly via uvx
uvx --from mcpforunityserver mcp-for-unity --transport http

# Install beta version
uvx --from mcpforunityserver --pre mcp-for-unity
```

**Publishing Implementation:**
The `publish_pypi_prerelease` job [.github/workflows/beta-release.yml:155-167]() and stable counterparts use `uv build` and `pypa/gh-action-pypi-publish@v1.12.4` action [Server/dist/]() to publish. The workflow ensures that `uv` is installed and the cache is enabled [.github/actions/publish-pypi/action.yml:7-12]().

**Sources:** [.github/workflows/release.yml:129-153](), [.github/workflows/beta-release.yml:56-61](), [.github/actions/publish-pypi/action.yml:7-12]()

### Docker Images

Docker images for the `mcp-for-unity-server` are published to Docker Hub under `msanatan/mcp-for-unity-server`.

**Publishing Implementation:**
The `.github/actions/publish-docker/action.yml` composite action handles building and pushing Docker images. It logs into Docker Hub [ .github/actions/publish-docker/action.yml:37-41](), extracts metadata for tags and labels using `docker/metadata-action@v5` [ .github/actions/publish-docker/action.yml:43-97](), sets up Docker Buildx [ .github/actions/publish-docker/action.yml:99-100](), and then builds and pushes the image using `docker/build-push-action@v6` [ .github/actions/publish-docker/action.yml:102-111](). Tags are generated based on semantic versioning and branch names.

**Sources:** [.github/actions/publish-docker/action.yml:1-111]()

---

## Unity Package Distribution

The Unity Editor plugin is distributed through UPM (Git) and the Unity Asset Store.

### Unity Package Manager (Git URL)

**Version Management:**
The `beta-release.yml` workflow automatically increments beta version numbers in `package.json` whenever changes are pushed to the `beta` branch [.github/workflows/beta-release.yml:89-101]().

**Installation URLs:**
*   **Stable:** `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity`
*   **Beta:** `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#beta`

### Asset Store Preparation

For Asset Store distribution, the package requires modifications to default to remote transport and disable auto-setup windows. The `tools/prepare_unity_asset_store_release.py` script automates these edits:

1.  **Auto-Setup Disable:** Removes the `[InitializeOnLoad]` attribute from `SetupWindowService.cs` [tools/prepare_unity_asset_store_release.py:141-142]().
2.  **Remote Default:** Changes the default transport to `HTTPRemote` and sets a `DefaultRemoteBaseUrl` in `HttpEndpointUtility.cs` [tools/prepare_unity_asset_store_release.py:145-156]().

**Sources:** [.github/workflows/beta-release.yml:89-101](), [tools/prepare_unity_asset_store_release.py:141-161]()

---

## MCPB Bundle Generation

Model Context Protocol Bundles (.mcpb) are created to allow one-click installation in compatible AI clients like Claude Desktop.

### Bundle Generation Logic

The `tools/generate_mcpb.py` script automates the creation of the `.mcpb` archive.

1.  **Manifest Creation:** The `create_manifest` function copies the root `manifest.json` and injects the specific version and icon filename [tools/generate_mcpb.py:30-38]().
2.  **Asset Collection:** The `generate_mcpb` function gathers `manifest.json`, the icon, `LICENSE`, and `README.md` into a temporary build directory [tools/generate_mcpb.py:63-79]().
3.  **Packaging:** It invokes `npx @anthropic-ai/mcpb pack` to create the final compressed bundle [tools/generate_mcpb.py:84-90]().

The `.mcpbignore` file ensures that source code and test projects are excluded, as the bundle is designed to download the server from PyPI at runtime via `uvx` [.mcpbignore:1-10]().

**Sources:** [tools/generate_mcpb.py:1-106](), [.mcpbignore:1-10]()

---

## Version Synchronization

The `tools/update_versions.py` script is the "source of truth" for ensuring all distribution channels use the same version string.

### Synchronization Flow

| Target File | Function | Logic |
| :--- | :--- | :--- |
| `MCPForUnity/package.json` | `update_package_json` | JSON key update [tools/update_versions.py:59-82]() |
| `manifest.json` | `update_manifest_json` | JSON key update [tools/update_versions.py:85-108]() |
| `Server/pyproject.toml` | `update_pyproject_toml` | Regex replacement of `version = "..."` [tools/update_versions.py:111-141]() |
| `README.md` | `update_root_readme` | Regex replacement of Git URL tags [tools/update_versions.py:171-195]() |

**Sources:** [tools/update_versions.py:1-200]()

---

## Update Services

The Unity Editor includes a `PackageUpdateService` to notify users of new versions. This service implements the `IPackageUpdateService` interface [MCPForUnity/Editor/Services/IPackageUpdateService.cs:6-62]() and provides methods for checking and caching update results.

### `PackageUpdateService` Overview
```mermaid
classDiagram
    direction LR
    class IPackageUpdateService {
        <<interface>>
        +CheckForUpdate(currentVersion: string) UpdateCheckResult
        +TryGetCachedResult(currentVersion: string) UpdateCheckResult
        +FetchAndCompare(currentVersion: string, isGitInstallation: bool, gitBranch: string) UpdateCheckResult
        +CacheFetchResult(currentVersion: string, fetchedVersion: string) void
        +IsNewerVersion(version1: string, version2: string) bool
        +IsGitInstallation() bool
        +GetGitUpdateBranch(currentVersion: string) string
        +ClearCache() void
    }

    class PackageUpdateService {
        -DefaultRequestTimeoutMs: int = 3000
        -LastCheckDateKey: string
        -CachedVersionKey: string
        -MainPackageJsonUrl: string = "https://raw.githubusercontent.com/CoplayDev/unity-mcp/main/MCPForUnity/package.json"
        -BetaPackageJsonUrl: string = "https://raw.githubusercontent.com/CoplayDev/unity-mcp/beta/MCPForUnity/package.json"
        -AssetStoreVersionUrl: string = "https://gqoqjkkptwfbkwyssmnj.supabase.co/storage/v1/object/public/coplay-images/assetstoreversion.json"
        +CheckForUpdate(currentVersion: string) UpdateCheckResult
        +TryGetCachedResult(currentVersion: string) UpdateCheckResult
        +FetchAndCompare(currentVersion: string, isGitInstallation: bool, gitBranch: string) UpdateCheckResult
        -FetchLatestVersionFromGitHub(branch: string) string
        -FetchLatestVersionFromAssetStoreJson() string
        -IsNewerVersion(version1: string, version2: string) bool
        -IsGitInstallation() bool
        -GetGitUpdateBranch(currentVersion: string) string
    }

    class UpdateCheckResult {
        +UpdateAvailable: bool
        +LatestVersion: string
        +CheckSucceeded: bool
        +Message: string
    }

    IPackageUpdateService <|.. PackageUpdateService
    PackageUpdateService --> UpdateCheckResult
```

**Sources:** [MCPForUnity/Editor/Services/IPackageUpdateService.cs:1-89](), [MCPForUnity/Editor/Services/PackageUpdateService.cs:10-26]()

### Update Check Mechanism

The `PackageUpdateService` [MCPForUnity/Editor/Services/PackageUpdateService.cs:12]() performs the following:

*   **GitHub Updates:** Fetches `package.json` from the `main` or `beta` branch using `MainPackageJsonUrl` [MCPForUnity/Editor/Services/PackageUpdateService.cs:24]() or `BetaPackageJsonUrl` [MCPForUnity/Editor/Services/PackageUpdateService.cs:25](). This is determined by checking if the installation is a Git installation and which branch it's tracking [MCPForUnity/Editor/Services/PackageUpdateService.cs:31-34]().
*   **Asset Store Updates:** Fetches a specific JSON metadata file from `AssetStoreVersionUrl` [MCPForUnity/Editor/Services/PackageUpdateService.cs:26]() for Asset Store versions.
*   **Caching:** Results are cached in `EditorPrefs` using keys like `LastUpdateCheck` and `LatestKnownVersion` [MCPForUnity/Editor/Services/PackageUpdateService.cs:18-23]() for 24 hours to prevent excessive network requests [MCPForUnity/Editor/Services/PackageUpdateService.cs:45-54](). The `TryGetCachedResult` method [MCPForUnity/Editor/Services/PackageUpdateService.cs:86]() allows retrieving cached results without a network call.
*   **Version Comparison:** The `IsNewerVersion` method [MCPForUnity/Editor/Services/PackageUpdateService.cs:200]() parses version strings (handling optional 'v' prefixes) to determine if an update is available. This logic is tested in `PackageUpdateServiceTests.cs` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs:53-125]().

**Sources:** [MCPForUnity/Editor/Services/PackageUpdateService.cs:24-26](), [MCPForUnity/Editor/Services/PackageUpdateService.cs:31-34](), [MCPForUnity/Editor/Services/PackageUpdateService.cs:45-54](), [MCPForUnity/Editor/Services/PackageUpdateService.cs:86](), [MCPForUnity/Editor/Services/PackageUpdateService.cs:200](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs:53-125]()

---

**Page Sources:** [.github/workflows/release.yml:1-153](), [.github/workflows/beta-release.yml:1-200](), [tools/update_versions.py:1-200](), [tools/generate_mcpb.py:1-147](), [tools/prepare_unity_asset_store_release.py:1-180](), [MCPForUnity/Editor/Services/PackageUpdateService.cs:1-151](), [MCPForUnity/Editor/Services/IPackageUpdateService.cs:1-89](), [.mcpbignore:1-82](), [.github/actions/publish-pypi/action.yml:1-21](), [.github/actions/publish-docker/action.yml:1-111](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PackageUpdateServiceTests.cs:1-185]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/publish-docker/action.yml](.github/actions/publish-docker/action.yml)
- [.github/actions/publish-pypi/action.yml](.github/actions/publish-pypi/action.yml)
- [MCPForUnity/package.json](MCPForUnity/package.json)
- [Server/README.md](Server/README.md)
- [Server/pyproject.toml](Server/pyproject.toml)
- [manifest.json](manifest.json)

</details>



This page documents Docker-based deployment of the MCP for Unity Python server. Docker provides a containerized runtime environment that packages all Python dependencies, making deployment consistent across different environments. For local development setup without Docker, see [Development Environment Setup](). For CI/CD workflows that publish Docker images, see [CI/CD Workflows]().

---

## Overview

The MCP for Unity server is distributed as a Docker image on Docker Hub, allowing deployment without local Python installation. The Docker deployment is primarily used for HTTP transport mode, as stdio transport requires direct process management that is better suited to `uvx` installation. The image contains the complete Python server with all dependencies pre-installed.

**Key characteristics:**
- **Image repository:** `msanatan/mcp-for-unity-server` on Docker Hub
- **Base layer:** Python 3.10+ runtime with FastAPI/Uvicorn stack
- **Transport modes:** HTTP (primary), stdio (requires host networking)
- **Default binding:** `0.0.0.0:8080` inside container
- **Build context:** Repository root

Sources: [Server/README.md:83-90](), [.github/actions/publish-docker/action.yml:1-32]()

---

## Docker Image Architecture

The Docker image encapsulates the Python server logic and its dependencies, providing a standardized entry point via the `unity-mcp` CLI.

```mermaid
graph TB
    subgraph "Docker Image: msanatan/mcp-for-unity-server"
        BaseImage["Python 3.10+ Base"]
        Dependencies["Dependencies Layer<br/>fastmcp, httpx, fastapi, uvicorn<br/>pydantic, tomli, click"]
        ServerCode["Server Code Layer<br/>src/main.py<br/>src/services/<br/>src/core/"]
        EntryPoint["Entry Points<br/>unity-mcp CLI"]
    end
    
    subgraph "Runtime Processes"
        MainProcess["main.py<br/>FastMCP Server"]
        UvicornProcess["uvicorn<br/>ASGI Server<br/>Port 8080"]
        PluginHub["UnityInstanceMiddleware<br/>/hub/plugin WebSocket<br/>/mcp HTTP endpoint"]
    end
    
    subgraph "External Connections"
        UnityEditor["Unity Editor<br/>HttpBridgeTransport"]
        MCPClient["MCP Clients<br/>HTTP requests to /mcp"]
        CLIClient["unity-mcp CLI<br/>REST API requests"]
    end
    
    BaseImage --> Dependencies
    Dependencies --> ServerCode
    ServerCode --> EntryPoint
    
    EntryPoint --> MainProcess
    MainProcess --> UvicornProcess
    UvicornProcess --> PluginHub
    
    PluginHub <---|"WebSocket<br/>JSON-RPC"| UnityEditor
    PluginHub <---|"HTTP<br/>MCP Protocol"| MCPClient
    PluginHub <---|"REST API<br/>/api/*"| CLIClient
```

Sources: [Server/pyproject.toml:31-40](), [Server/pyproject.toml:58-59](), [.github/actions/publish-docker/action.yml:101-111]()

---

## Pre-built Docker Image

The official Docker image is published to Docker Hub with each stable release. Pre-release (beta) versions are not typically published to the `latest` tag—only stable versions from the `main` branch.

### Image Tags

The publishing action generates multiple tags to support semantic versioning based on the version provided during the release workflow [.github/actions/publish-docker/action.yml:75-97]().

| Tag Pattern | Description | Example |
|------------|-------------|---------|
| `latest` | Most recent stable release | `msanatan/mcp-for-unity-server:latest` |
| `vX.Y.Z` | Full specific version number | `msanatan/mcp-for-unity-server:v10.2.0` |
| `vX.Y` | Minor version alias | `msanatan/mcp-for-unity-server:v10.2` |
| `vX` | Major version alias | `msanatan/mcp-for-unity-server:v10` |

### Pulling the Image

```bash
# Pull latest stable version
docker pull msanatan/mcp-for-unity-server:latest

# Pull specific version
docker pull msanatan/mcp-for-unity-server:v10.2.0
```

### Running the Pre-built Image

```bash
# HTTP transport (recommended for Docker)
docker run -p 8080:8080 msanatan/mcp-for-unity-server:latest \
  --transport http \
  --http-url http://0.0.0.0:8080
```

The container exposes port 8080 for HTTP connections. Unity Editor connects via WebSocket to `ws://localhost:8080/hub/plugin`, and MCP clients connect via HTTP to `http://localhost:8080/mcp`.

Sources: [Server/README.md:83-90](), [.github/actions/publish-docker/action.yml:101-111]()

---

## Building Docker Image Locally

For development or customization, build the image from source using the Dockerfile located in the `Server/` directory.

### Build Process

The build context should be the repository root to ensure all necessary files are available.

```bash
# Clone repository
git clone https://github.com/CoplayDev/unity-mcp.git
cd unity-mcp

# Build image (from repo root using the specific Dockerfile)
docker build -t unity-mcp-server -f Server/Dockerfile .
```

### Dockerfile Structure

The Dockerfile follows a standard Python containerization pattern used in the automated publishing actions [.github/actions/publish-docker/action.yml:25-32]():

1.  **Base image selection** - Python 3.10+ runtime.
2.  **Platform** - Standard builds target `linux/amd64` [.github/actions/publish-docker/action.yml:31]().
3.  **Dependency installation** - Handled via `uv` or pip based on `Server/pyproject.toml` [.github/actions/publish-pypi/action.yml:6-11]().
4.  **Source code copy** - Includes the server logic and core services.
5.  **Entry point configuration** - Defaults to the `unity-mcp` CLI.

Sources: [.github/actions/publish-docker/action.yml:21-32](), [.github/actions/publish-pypi/action.yml:13-16]()

---

## Running the Container

### Basic HTTP Mode

```bash
docker run -p 8080:8080 msanatan/mcp-for-unity-server:latest \
  --transport http \
  --http-url http://0.0.0.0:8080
```

### With Environment Variables

The server supports several environment variables for configuration, which can be passed via `-e` or `--env-file`.

```bash
docker run -p 8080:8080 \
  -e UNITY_MCP_TRANSPORT=http \
  -e UNITY_MCP_HTTP_URL=http://0.0.0.0:8080 \
  -e DISABLE_TELEMETRY=1 \
  msanatan/mcp-for-unity-server:latest
```

### Remote-Hosted Mode with API Key Authentication

For multi-tenant or remote deployments, use the remote-hosted flags to enable session isolation and API key validation.

```bash
docker run -p 8080:8080 \
  msanatan/mcp-for-unity-server:latest \
  --transport http \
  --http-host 0.0.0.0 \
  --http-port 8080 \
  --http-remote-hosted \
  --api-key-validation-url https://auth.example.com/api/validate-key
```

Sources: [Server/README.md:83-90](), [Server/README.md:145-169]()

---

## Configuration Options

The Docker container accepts configuration via both environment variables and command-line arguments. Command-line arguments take precedence.

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--transport` | `stdio` or `http` | `stdio` |
| `--http-url` | Base URL for the server | `http://localhost:8080` |
| `--http-host` | Bind host (overrides URL) | `127.0.0.1` |
| `--http-port` | Bind port (overrides URL) | `8080` |
| `--http-remote-hosted` | Enable remote-hosted mode | `false` |
| `--api-key-validation-url` | API key validation endpoint | None |
| `--default-instance` | Default Unity instance to route to | None |

### Environment Variables

| Environment Variable | Description |
|---------------------|-------------|
| `UNITY_MCP_TRANSPORT` | Transport protocol: `stdio` or `http` |
| `UNITY_MCP_HTTP_URL` | HTTP server URL |
| `UNITY_MCP_HTTP_REMOTE_HOSTED` | Enable remote-hosted mode (`true`/`false`) |
| `UNITY_MCP_API_KEY_VALIDATION_URL` | API key validation endpoint |
| `DISABLE_TELEMETRY` | Disable telemetry (`1`) |

Sources: [Server/README.md:120-142](), [Server/README.md:145-169]()

---

## Network Configuration

### Port Mapping

The Docker container typically binds to port 8080 inside the container. Map this to a host port using `-p`:

```bash
# Map container port 8080 to host port 8080
docker run -p 8080:8080 msanatan/mcp-for-unity-server:latest --transport http --http-url http://0.0.0.0:8080
```

### Network Flow Diagram

```mermaid
graph LR
    subgraph "Host Machine"
        UnityEditor["Unity Editor<br/>HttpBridgeTransport"]
        MCPClient["MCP Client<br/>Claude/Cursor/etc."]
        
        subgraph "Docker Container"
            ContainerPort["Container Port 8080<br/>0.0.0.0:8080"]
            UvicornServer["Uvicorn ASGI Server"]
            PluginHubWS["/hub/plugin<br/>WebSocket endpoint"]
            MCPEndpoint["/mcp<br/>HTTP endpoint"]
        end
    end
    
    UnityEditor --->|"ws://localhost:8080/hub/plugin"| ContainerPort
    MCPClient --->|"http://localhost:8080/mcp"| ContainerPort
    
    ContainerPort ---> UvicornServer
    UvicornServer ---> PluginHubWS
    UvicornServer ---> MCPEndpoint
```

### Binding to 0.0.0.0

When running in Docker, the server must bind to `0.0.0.0` inside the container to accept connections from the host's port mapping. Binding to `127.0.0.1` inside the container will prevent the host from reaching the service.

Sources: [Server/README.md:83-90]()

---

## CI/CD Pipeline

The Docker image is automatically built and published to Docker Hub as part of the release workflow.

### Release Workflow

The `release.yml` workflow includes a `publish_docker` job that triggers after successful Unity and Python tests.

1.  **Bump Version:** The workflow computes the new version and updates `Server/pyproject.toml`.
2.  **Build:** The `publish_docker` job uses `docker buildx` for multi-platform support (specifically `linux/amd64`) [.github/actions/publish-docker/action.yml:98-111]().
3.  **Tag:** Images are tagged with the specific version and `latest` [.github/actions/publish-docker/action.yml:75-97]().
4.  **Push:** Images are pushed to `msanatan/mcp-for-unity-server` [.github/actions/publish-docker/action.yml:101-111]().

### CI/CD Flow Diagram

```mermaid
graph TB
    subgraph "GitHub Actions: release.yml"
        Trigger["Workflow Dispatch<br/>on main branch"]
        Tests["unity_tests & python_tests"]
        BumpJob["bump job<br/>Update pyproject.toml"]
        PublishDocker["publish_docker job"]
    end
    
    subgraph "Docker Hub"
        Registry["msanatan/mcp-for-unity-server"]
    end
    
    Trigger --> Tests
    Tests --> BumpJob
    BumpJob --> PublishDocker
    PublishDocker --> Registry
```

Sources: [.github/actions/publish-docker/action.yml:1-32]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/beta-release.yml](.github/workflows/beta-release.yml)
- [.github/workflows/docs-generate.yml](.github/workflows/docs-generate.yml)
- [.github/workflows/e2e-bridge.yml](.github/workflows/e2e-bridge.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sync-releases.yml](.github/workflows/sync-releases.yml)
- [.github/workflows/unity-tests.yml](.github/workflows/unity-tests.yml)
- [Server/tests/e2e/README.md](Server/tests/e2e/README.md)
- [Server/tests/e2e/bridge_smoke.py](Server/tests/e2e/bridge_smoke.py)
- [Server/tests/test_tool_test_symmetry.py](Server/tests/test_tool_test_symmetry.py)
- [Server/uv.lock](Server/uv.lock)
- [tools/UPDATE_DOCS_PROMPT.md](tools/UPDATE_DOCS_PROMPT.md)
- [tools/hooks/pre-commit](tools/hooks/pre-commit)
- [tools/local_harness.py](tools/local_harness.py)
- [tools/tests/test_local_harness.py](tools/tests/test_local_harness.py)
- [tools/tests/test_update_versions.py](tools/tests/test_update_versions.py)
- [tools/update_versions.py](tools/update_versions.py)
- [unity-mcp-skill/references/resources-reference.md](unity-mcp-skill/references/resources-reference.md)
- [website/docs/architecture/project-roadmap.md](website/docs/architecture/project-roadmap.md)
- [website/docs/contributing/dev-setup.md](website/docs/contributing/dev-setup.md)
- [website/docs/contributing/testing.md](website/docs/contributing/testing.md)
- [website/docs/guides/claude-code-cli.md](website/docs/guides/claude-code-cli.md)
- [website/docs/guides/uv-setup.md](website/docs/guides/uv-setup.md)
- [website/src/components/CopyButton/index.js](website/src/components/CopyButton/index.js)
- [website/src/components/CopyButton/styles.module.css](website/src/components/CopyButton/styles.module.css)
- [website/src/components/HomeArchitecture/index.js](website/src/components/HomeArchitecture/index.js)
- [website/src/components/HomeArchitecture/styles.module.css](website/src/components/HomeArchitecture/styles.module.css)
- [website/src/components/HomeCloser/index.js](website/src/components/HomeCloser/index.js)
- [website/src/components/HomeCloser/styles.module.css](website/src/components/HomeCloser/styles.module.css)

</details>



This page documents the GitHub Actions workflows that automate testing, versioning, and publishing for MCP for Unity. The system uses a two-branch strategy (`beta` and `main`) with automated pre-release publishing on beta pushes and manual stable releases from main. For deployment artifacts and distribution channels, see [Distribution Channels](9.1). For server lifecycle management in production, see [Server Management](9.4).

---

## Two-Branch Strategy

The repository maintains two long-lived branches with distinct purposes:

| Branch | Purpose | Merge Strategy | Release Type |
|--------|---------|----------------|--------------|
| `beta` | Integration branch for feature development | Squash merge for feature PRs | Automated pre-releases (timestamped beta versions) |
| `main` | Stable release branch | Merge commit from beta | Manual stable releases (semantic versions) |

**Workflow**: Feature PRs merge into `beta` → Beta releases auto-publish → Manual promotion to `main` → Stable release → `main` syncs back to `beta`.

Sources: [.github/workflows/release.yml:3-5](), [.github/workflows/beta-release.yml:7-13]()

---

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PushBeta["push to beta<br/>(Server/** or MCPForUnity/**)"]
        ManualMain["workflow_dispatch on main"]
        PushAny["push to any branch<br/>(test paths)"]
        ManualTest["workflow_dispatch"]
        PR_E2E["pull_request<br/>(e2e paths)"]
    end
    
    subgraph "Beta Release Workflow"
        BetaBumpJob["update_unity_beta_version"]
        BetaPublishJob["publish_pypi_prerelease"]
        
        BetaBumpJob -->|auto-merge PR| BetaBranch["beta branch"]
        BetaPublishJob -->|timestamped version| PyPIBeta["PyPI Pre-release<br/>X.Y.ZbYYYYMMDDHHMMSS"]
    end
    
    subgraph "Release Workflow"
        BumpJob["bump job"]
        SyncJob["sync_beta job"]
        PublishDocker["publish_docker job"]
        PublishPyPI["publish_pypi job"]
        PublishMCPB["publish_mcpb job"]
        
        BumpJob -->|merge PR & tag| MainBranch["main branch"]
        BumpJob -->|outputs: new_version, tag| PublishDocker
        BumpJob --> PublishPyPI
        BumpJob --> PublishMCPB
        BumpJob --> SyncJob
        
        SyncJob -->|merge PR| BetaBranch
    end
    
    subgraph "Testing Workflows"
        UnityTests["unity-tests.yml<br/>testAllModes job"]
        PythonTests["python-tests.yml<br/>test job"]
        E2EBridge["e2e-bridge.yml<br/>e2e-bridge job"]
        ClaudeNL["claude-nl-suite.yml<br/>nl-suite job"]
        
        UnityTests -->|artifacts| TestResults["Test results<br/>(JUnit XML)"]
        PythonTests -->|artifacts| PythonTestResults["Python Test results<br/>(coverage, JUnit XML)"]
        E2EBridge -->|artifacts| E2EResults["E2E Test results<br/>(JUnit XML)"]
        ClaudeNL -->|artifacts| NLResults["reports/*.xml<br/>(NL/T fragments)"]
    end
    
    PushBeta --> BetaBumpJob
    PushBeta --> BetaPublishJob
    ManualMain --> BumpJob
    PushAny --> UnityTests
    PushAny --> PythonTests
    PR_E2E --> E2EBridge
    ManualTest --> ClaudeNL
    
    style BetaBranch fill:#f9f9f9
    style MainBranch fill:#f9f9f9
    style PyPIBeta fill:#f9f9f9
```

**Workflow Registry**:
- **`beta-release.yml`**: Auto-publishes beta versions on beta branch pushes [.github/workflows/beta-release.yml:1-15]()
- **`release.yml`**: Manual stable release orchestration on main branch [.github/workflows/release.yml:1-10]()
- **`unity-tests.yml`**: Unity Test Framework EditMode tests [.github/workflows/unity-tests.yml:1-5]()
- **`python-tests.yml`**: Python unit and integration tests [.github/workflows/python-tests.yml:1-5]()
- **`e2e-bridge.yml`**: End-to-end bridge smoke tests (deterministic, no LLM) [.github/workflows/e2e-bridge.yml:1-10]()
- **`claude-nl-suite.yml`**: AI-driven natural language editing tests [.github/workflows/claude-nl-suite.yml:1-3]()

Sources: [.github/workflows/beta-release.yml:1-160](), [.github/workflows/release.yml:1-300](), [.github/workflows/unity-tests.yml:1-160](), [.github/workflows/python-tests.yml:1-84](), [.github/workflows/e2e-bridge.yml:1-215](), [.github/workflows/claude-nl-suite.yml:1-18]()

---

## Release Workflow (`release.yml`)

Manual workflow for stable releases, triggered via `workflow_dispatch` on the `main` branch [.github/workflows/release.yml:8-19](). Orchestrates version bumping, artifact publishing, and beta synchronization through PR-based merges.

### Job Dependency Graph

```mermaid
graph TD
    Trigger["workflow_dispatch<br/>input: version_bump<br/>(patch/minor/major/none)"]
    
    subgraph "Pre-release Gates"
        UnityTestsGate["unity_tests job<br/>(uses unity-tests.yml)"]
        PythonTestsGate["python_tests job<br/>(uses python-tests.yml)"]
    end

    subgraph "bump job"
        EnsureMain["Ensure workflow on main"]
        PreviewVersions["Show current versions<br/>(main & beta)"]
        MergeBeta["Merge beta into main"]
        StripSuffix["Strip beta suffix from version"]
        ComputeVersion["Compute new version"]
        UpdateFiles["tools/update_versions.py<br/>--version NEW_VERSION"]
        CreatePR["Create PR: release/vX.Y.Z"]
        MergePR["Auto-merge PR"]
        CreateTag["git tag -a vX.Y.Z"]
        CreateRelease["Create GitHub release"]
        
        EnsureMain --> PreviewVersions
        PreviewVersions --> MergeBeta
        MergeBeta --> StripSuffix
        StripSuffix --> ComputeVersion
        ComputeVersion --> UpdateFiles
        UpdateFiles --> CreatePR
        CreatePR --> MergePR
        MergePR --> CreateTag
        CreateTag --> CreateRelease
    end
    
    subgraph "Parallel Publishing Jobs"
        PublishDocker["publish_docker job<br/>Docker Hub"]
        PublishPyPI["publish_pypi job<br/>PyPI stable"]
        PublishMCPB["publish_mcpb job<br/>GitHub Release asset"]
    end
    
    subgraph "sync_beta job"
        CheckoutBeta["Checkout beta branch"]
        MergeMain["Merge main into sync branch"]
        ResolveConflicts["Resolve version conflicts<br/>(keep beta versions)"]
        BumpBetaVersion["Set beta to X.Y.(Z+1)-beta.1"]
        CreateSyncPR["Create PR: sync/main-vX.Y.Z-into-beta"]
        MergeSyncPR["Auto-merge sync PR"]
        
        CheckoutBeta --> MergeMain
        MergeMain --> ResolveConflicts
        ResolveConflicts --> BumpBetaVersion
        BumpBetaVersion --> CreateSyncPR
        CreateSyncPR --> MergeSyncPR
    end
    
    Trigger --> UnityTestsGate
    Trigger --> PythonTestsGate
    UnityTestsGate --> BumpJob
    PythonTestsGate --> BumpJob
    CreateRelease --> PublishDocker
    CreateRelease --> PublishPyPI
    CreateRelease --> PublishMCPB
    CreateRelease --> CheckoutBeta
    
    style UpdateFiles fill:#f9f9f9
    style CreateTag fill:#f9f9f9
    style PublishPyPI fill:#f9f9f9
```

Sources: [.github/workflows/release.yml:21-200](), [.github/workflows/release.yml:300-442]()

### Version Computation Logic

The `bump` job computes the new version based on the `version_bump` input:

**Strip Beta Suffix**: [.github/workflows/release.yml:129-152]()
```bash
# Converts "9.4.0-beta.1" -> "9.4.0"
STABLE_VERSION=$(echo "$CURRENT_VERSION" | sed -E 's/-[a-zA-Z]+\.[0-9]+$//')
```

**Bump Version**: [.github/workflows/release.yml:154-197]()
- `none`: Use stripped beta version as-is.
- `patch`: Increment patch (9.4.0 → 9.4.1).
- `minor`: Increment minor, reset patch (9.4.0 → 9.5.0).
- `major`: Increment major, reset minor/patch (9.4.0 → 10.0.0).

**Update Files**: [.github/workflows/release.yml:210-212]()
```bash
python3 tools/update_versions.py --version "$NEW_VERSION"
```

The `tools/update_versions.py` script [tools/update_versions.py:1-339]() updates various files:
- `MCPForUnity/package.json` → Unity package version [tools/update_versions.py:59-82]()
- `manifest.json` → MCPB manifest version [tools/update_versions.py:85-108]()
- `Server/pyproject.toml` → Python package version [tools/update_versions.py:111-141]()
- `Server/uv.lock` → Updates the `mcpforunityserver` entry to match the new version, ensuring `uv sync --locked` continues to pass [tools/update_versions.py:146-191]().
- `Server/README.md` → Git URL version references [tools/update_versions.py:194-218]()
- `README.md` → Git URL version references [tools/update_versions.py:221-245]()
- `docs/i18n/README-zh.md` → Git URL version references [tools/update_versions.py:248-272]()

Sources: [.github/workflows/release.yml:129-212](), [tools/update_versions.py:1-205]()

---

## Beta Release Workflow (`beta-release.yml`)

Automated workflow triggered by pushes to the `beta` branch that modify `Server/**` or `MCPForUnity/**` [.github/workflows/beta-release.yml:7-14](). Publishes pre-release versions to PyPI without manual intervention.

### Workflow Diagram

```mermaid
graph TD
    PushBeta["push to beta<br/>(Server/** or MCPForUnity/**)"]
    
    subgraph "Pre-release Gates"
        UnityTestsGate["unity_tests job<br/>(uses unity-tests.yml)"]
        PythonTestsGate["python_tests job<br/>(uses python-tests.yml)"]
    end

    subgraph "update_unity_beta_version job"
        DetectActor["Skip if github-actions[bot]"]
        ReadCurrent["Read MCPForUnity/package.json version"]
        ComputeBeta["Compute beta version:<br/>X.Y.Z → X.Y.(Z+1)-beta.1<br/>X.Y.Z-beta.N → X.Y.Z-beta.(N+1)"]
        UpdateJSON["Update package.json version"]
        CreatePR["Create PR: beta-version-X.Y.Z-beta.N"]
        MergePR["Auto-merge PR"]
        
        DetectActor --> ReadCurrent
        ReadCurrent --> ComputeBeta
        ComputeBeta --> UpdateJSON
        UpdateJSON --> CreatePR
        CreatePR --> MergePR
    end
    
    subgraph "publish_pypi_prerelease job"
        LoadPyVersion["Read Server/pyproject.toml version"]
        ComputePyBeta["Compute timestamped beta:<br/>X.Y.ZbYYYYMMDDHHMMSS"]
        UpdatePyProject["Update pyproject.toml version"]
        BuildDist["uv build"]
        PublishPyPI["Publish to PyPI"]
        
        LoadPyVersion --> ComputePyBeta
        ComputePyBeta --> UpdatePyProject
        UpdatePyProject --> BuildDist
        BuildDist --> PublishPyPI
    end
    
    PushBeta --> UnityTestsGate
    PushBeta --> PythonTestsGate
    UnityTestsGate --> DetectActor
    PythonTestsGate --> LoadPyVersion
    
    style ComputeBeta fill:#f9f9f9
    style ComputePyBeta fill:#f9f9f9
    style PublishPyPI fill:#f9f9f9
```

Sources: [.github/workflows/beta-release.yml:15-154](), [.github/workflows/beta-release.yml:155-220]()

### Unity Beta Versioning

**Logic**: [.github/workflows/beta-release.yml:55-75]()
- If current version matches `X.Y.Z-beta.N`: increment N to N+1.
- If current version is stable `X.Y.Z`: bump to `X.Y.(Z+1)-beta.1`.

**Example Progression**:
```
9.4.0 -> 9.4.1-beta.1 (first beta after stable)
9.4.1-beta.1 -> 9.4.1-beta.2 (subsequent beta pushes)
```

**Automation Guard**: [.github/workflows/beta-release.yml:33]()
```yaml
if: github.actor != 'github-actions[bot]'
```
Prevents infinite loops when the workflow's own PR triggers another workflow run.

Sources: [.github/workflows/beta-release.yml:15-154]()

---

## Unity Tests Workflow (`unity-tests.yml`)

Runs Unity Test Framework EditMode tests on every push that modifies test-related paths. Uses a dynamic matrix based on `tools/unity-versions.json`.

### Trigger Conditions

The workflow is triggered by:
- `workflow_dispatch`: Manual trigger.
- `workflow_call`: Called by other workflows (e.g., `release.yml`, `beta-release.yml`).
- `push`: To any branch *except* `beta` or `main`, if paths under `TestProjects/UnityMCPTests/**`, `MCPForUnity/Editor/**`, `MCPForUnity/Runtime/**`, or `.github/workflows/unity-tests.yml` are changed [.github/workflows/unity-tests.yml:12-24]().
- `pull_request`: For `main` or `beta` branches, if paths under `TestProjects/UnityMCPTests/**`, `MCPForUnity/Editor/**`, `MCPForUnity/Runtime/**`, or `.github/workflows/unity-tests.yml` are changed [.github/workflows/unity-tests.yml:26-42]().

**Fork PR Handling**: For `pull_request` events from forks, the workflow runs but the `license` gate job will write `unity_ok=false` because secrets are not available. This causes the `testAllModes` job to be skipped, preventing potential "pwn requests" where malicious C# code could access repository secrets [.github/workflows/unity-tests.yml:26-35]().

### Matrix Strategy

**Matrix Computation**: [.github/workflows/unity-tests.yml:52-90]()
- **Full Matrix**: Triggered on `workflow_dispatch`, `workflow_call` (releases), `push` to `beta`, or PRs labeled `full-matrix` [.github/workflows/unity-tests.yml:79-84]().
- **Narrow Matrix**: Triggered on standard PRs. Uses the `defaultVersion` from `tools/unity-versions.json` [.github/workflows/unity-tests.yml:86-88]().

**Unity Version Selection**:
The workflow reads `tools/unity-versions.json` to determine the supported versions [.github/workflows/unity-tests.yml:64-89]().

### Test Execution

**Job Definition**: [.github/workflows/unity-tests.yml:137-150]()
- **Project Path**: `TestProjects/UnityMCPTests` [.github/workflows/unity-tests.yml:148]()
- **Test Mode**: `editmode` [.github/workflows/unity-tests.yml:150]()
- **Runner**: `ubuntu-latest` [.github/workflows/unity-tests.yml:142]()

**License Detection**: The `license` job explicitly checks for the presence of Unity license secrets (`UNITY_LICENSE`, `UNITY_EMAIL`, `UNITY_PASSWORD`, `UNITY_SERIAL`) and sets an output `unity_ok` accordingly [.github/workflows/unity-tests.yml:91-118](). The `testAllModes` job is conditionally executed based on this output: `if: needs.license.outputs.unity_ok == 'true'` [.github/workflows/unity-tests.yml:140](). This ensures that Unity-dependent tests are skipped if secrets are not available, providing clear feedback in the GitHub UI.

Sources: [.github/workflows/unity-tests.yml:1-138](), [tools/unity-versions.json:1-28]()

---

## Python Tests Workflow (`python-tests.yml`)

Runs Python unit tests and coverage checks for the `Server/` directory.

### Trigger Conditions

The workflow is triggered by:
- `workflow_dispatch`: Manual trigger.
- `workflow_call`: Called by other workflows (e.g., `release.yml`, `beta-release.yml`).
- `push`: To any branch *except* `beta` or `main`, if paths under `Server/**`, `tools/**`, or `.github/workflows/python-tests.yml` are changed [.github/workflows/python-tests.yml:4-13]().
- `pull_request`: For `main` or `beta` branches, if paths under `Server/**`, `tools/**`, or `.github/workflows/python-tests.yml` are changed [.github/workflows/python-tests.yml:14-19]().

### Test Execution

**Dependencies**: Uses `uv` for dependency management. The `uv sync --locked --extra dev` command ensures that tests run against pinned versions, catching any discrepancies between `pyproject.toml` and `uv.lock` [.github/workflows/python-tests.yml:49-54]().

**Test Commands**:
- `uv run pytest tests/ -v --tb=short --cov --cov-report=xml --cov-report=html --cov-report=term`: Runs main Python tests with coverage reporting [.github/workflows/python-tests.yml:58-60]().
- `uv run python -m pytest "$GITHUB_WORKSPACE/tools/tests/" -v --tb=short`: Runs unit tests for `tools/local_harness.py` and related utilities, which are hermetic and do not require Unity [.github/workflows/python-tests.yml:62-64]().

**Artifacts**: Uploads `coverage.xml` to Codecov and various test reports (pytest cache, coverage HTML) as workflow artifacts [.github/workflows/python-tests.yml:66-84]().

Sources: [.github/workflows/python-tests.yml:1-84](), [Server/uv.lock:1-105]()

---

## E2E Bridge Smoke Workflow (`e2e-bridge.yml`)

This workflow runs deterministic end-to-end smoke tests for the MCP bridge. It boots a headless Unity Editor, starts the Python MCP server, and executes a fixed sequence of tool calls with exact assertions. Unlike the Claude NL/T suite, it does not require an Anthropic API key, making it suitable for gating PRs and releases.

### Trigger Conditions

The workflow is triggered by:
- `workflow_dispatch`: Manual trigger.
- `pull_request`: If paths under `MCPForUnity/Editor/**`, `MCPForUnity/Runtime/**`, `Server/src/**`, `Server/tests/e2e/**`, `tools/local_harness.py`, or `.github/workflows/e2e-bridge.yml` are changed [.github/workflows/e2e-bridge.yml:10-18]().

### License Gate

Similar to `unity-tests.yml`, a `license` job detects the presence of Unity license secrets. If secrets are not found (common for fork PRs), the `e2e-bridge` job is skipped, and a warning is added to the step summary [.github/workflows/e2e-bridge.yml:31-68](). This prevents the workflow from appearing to pass when no actual tests were run.

### Test Execution

The `e2e-bridge` job uses `tools/local_harness.py` to orchestrate the test run.
- **Unity Image**: Uses `unityci/editor:ubuntu-2021.3.45f2-linux-il2cpp-3` as the Docker image for the headless Unity Editor [.github/workflows/e2e-bridge.yml:28]().
- **MCP Server Installation**: Installs the MCP server in editable mode using `uv pip install -e Server` [.github/workflows/e2e-bridge.yml:85-91]().
- **License Staging**: Stages Unity license files (`.ulf`) or activates Unity via EBL (Email/Password/Serial) using Docker commands, mirroring the setup in `claude-nl-suite.yml` [.github/workflows/e2e-bridge.yml:94-155]().
- **Project Warm-up**: Runs a Unity command to warm up the project by importing the Library once, which can prevent timeouts during test execution [.github/workflows/e2e-bridge.yml:157-169]().
- **Test Command**: The core test execution is handled by `tools/local_harness.py` which boots the headless Unity Editor, starts the Python server, and runs the `bridge_smoke.py` tests [.github/workflows/e2e-bridge.yml:171-215]().

Sources: [.github/workflows/e2e-bridge.yml:1-215](), [tools/local_harness.py:1-182](), [Server/tests/e2e/bridge_smoke.py:1-10]()

---

## Claude NL/T Suite Workflow (`claude-nl-suite.yml`)

AI-driven test workflow that uses Claude to execute natural language editing tests on Unity scripts in a headless Unity container.

### Unity Container Setup

**Container Lifecycle**: [.github/workflows/claude-nl-suite.yml:133-149]()
Starts a Docker container using the image specified in `env.UNITY_IMAGE` [.github/workflows/claude-nl-suite.yml:15](). It mounts host directories for licenses and the project path.

**Boot Method**: [MCPForUnity/Editor/McpCiBoot.cs:10-19]()
```csharp
public static void StartStdioForCi()
{
    EditorPrefs.SetBool(EditorPrefKeys.UseHttpTransport, false); 
    StdioBridgeHost.StartAutoConnect();
}
```
The workflow triggers this method via the `-executeMethod` Unity CLI argument [.github/workflows/claude-nl-suite.yml:174]().

### Test Execution Passes

**NL Pass (Natural Language Editing)**: [.claude/prompts/nl-unity-suite-nl.md:1-135]()
- Prompt: `.claude/prompts/nl-unity-suite-nl.md`
- Tests: NL-0 to NL-4 (baseline, method ops, anchors, end-of-class, console) [.claude/prompts/nl-unity-suite-nl.md:94-135]()

**T Pass (Technical Editing)**: [.claude/prompts/nl-unity-suite-t.md:1-100]()
- Prompt: `.claude/prompts/nl-unity-suite-t.md`
- Focuses on structured editing and technical validation.

Sources: [.github/workflows/claude-nl-suite.yml:1-180](), [MCPForUnity/Editor/McpCiBoot.cs:1-21](), [.claude/prompts/nl-unity-suite-nl.md:1-135]()

---

## Docs Deploy Workflow (`docs-generate.yml`)

This workflow is responsible for generating and deploying the project documentation website.

### Trigger Conditions

The workflow is triggered by:
- `workflow_dispatch`: Manual trigger.
- `push`: To the `main` branch, if paths under `website/**`, `docs/**`, `Server/src/services/tools/**`, `Server/src/services/resources/**`, `tools/generate_docs_reference.py`, or `.github/workflows/docs-generate.yml` are changed [.github/workflows/docs-generate.yml:7-17]().

### Documentation Generation

The workflow uses `tools/generate_docs_reference.py` to generate reference documentation for tools and resources. This script dynamically creates markdown files based on the Python tool and resource definitions, ensuring the documentation stays in sync with the codebase.

### Deployment

The generated documentation is then built using Docusaurus and deployed to GitHub Pages.

Sources: [.github/workflows/docs-generate.yml:1-40](), [tools/generate_docs_reference.py:1-10]()

---

## Local Development Hooks

Developers can opt-in to local parity checks via Git hooks to catch regressions before pushing.

### Pre-push Hook (`tools/hooks/pre-push`)

**Functionality**: Runs `tools/check-unity-versions.sh` in compile-only mode if relevant paths are changed [.tools/hooks/pre-push:1-51]().

**Relevant Paths**: [tools/hooks/pre-push:18]()
```bash
relevant_paths='^(MCPForUnity/(Editor|Runtime)/|TestProjects/UnityMCPTests/|tools/unity-versions\.json$|\.github/workflows/unity-tests\.yml$)'
```

### Unity Version Check Script (`tools/check-unity-versions.sh`)

**Modes**:
- **Default**: Local Unity Hub installations [tools/check-unity-versions.sh:113-119]().
- **--docker**: GameCI Docker containers [tools/check-unity-versions.sh:78-106]().
- **--full**: Includes EditMode test execution [tools/check-unity-versions.sh:174-178]().

Sources: [tools/hooks/pre-push:1-50](), [tools/check-unity-versions.sh:1-210](), [tools/check-unity-versions.ps1:1-177]()

---

## Concurrency Control

Workflows use concurrency groups to manage resource usage and prevent race conditions.

| Workflow | Group | Cancel In Progress |
|----------|-------|--------------------|
| `release.yml` | `release-main` | `false` [.github/workflows/release.yml:3-5]() |
| `beta-release.yml` | `beta-release` | `true` [.github/workflows/beta-release.yml:3-5]() |
| `unity-tests.yml` | `unity-tests-${{ github.head_ref \|\| github.ref }}` | `true` [.github/workflows/unity-tests.yml:47-49]() |
| `python-tests.yml` | `${{ github.workflow }}-${{ github.ref }}` | `true` [.github/workflows/python-tests.yml:29-31]() |
| `e2e-bridge.yml` | `${{ github.workflow }}-${{ github.ref }}` | `true` [.github/workflows/e2e-bridge.yml:23-25]() |
| `claude-nl-suite.yml` | `${{ github.workflow }}-${{ github.ref }}` | `true` [.github/workflows/claude-nl-suite.yml:10-12]() |

Sources: [.github/workflows/release.yml:3-5](), [.github/workflows/beta-release.yml:3-5](), [.github/workflows/unity-tests.yml:47-49](), [.github/workflows/python-tests.yml:29-31](), [.github/workflows/e2e-bridge.yml:23-25](), [.github/workflows/claude-nl-suite.yml:10-12]()

---

# Page: Server Management

# Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs](MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs)
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs](MCPForUnity/Editor/Constants/EditorPrefKeys.cs)
- [MCPForUnity/Editor/Helpers/AssetPathUtility.cs](MCPForUnity/Editor/Helpers/AssetPathUtility.cs)
- [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs](MCPForUnity/Editor/Helpers/CodexConfigHelper.cs)
- [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs](MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs)
- [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs](MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs)
- [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs](MCPForUnity/Editor/Services/HttpAutoStartHandler.cs)
- [MCPForUnity/Editor/Services/IServerManagementService.cs](MCPForUnity/Editor/Services/IServerManagementService.cs)
- [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs](MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs)
- [MCPForUnity/Editor/Services/Server/ITerminalLauncher.cs](MCPForUnity/Editor/Services/Server/ITerminalLauncher.cs)
- [MCPForUnity/Editor/Services/Server/TerminalLauncher.cs](MCPForUnity/Editor/Services/Server/TerminalLauncher.cs)
- [MCPForUnity/Editor/Services/ServerManagementService.cs](MCPForUnity/Editor/Services/ServerManagementService.cs)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs)
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml](MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml)
- [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs](MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs)
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs](MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs)
- [MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs](MCPForUnity/Editor/Windows/MCPForUnityEditorWindow.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/CodexConfigHelperTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/McpEditorShutdownCleanupTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/McpEditorShutdownCleanupTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/McpEditorShutdownCleanupTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/McpEditorShutdownCleanupTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/TerminalLauncherTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/TerminalLauncherTests.cs)

</details>



This page documents the server management subsystem responsible for controlling the Python MCP server lifecycle when running in HTTP mode. It covers `ServerManagementService`, uvx cache operations, local HTTP server process management, PID file tracking, and automatic startup handlers.

For stdio transport server management (which uses `StdioBridgeHost`), see [Transport Layers](). For client-side configuration of server connections, see [Client Configuration](). For deployment and CI/CD workflows, see [CI/CD Workflows]().

---

## Overview

The server management system provides lifecycle control for the Python MCP server when running in **HTTP Local** mode. Unlike stdio transport (where the server is launched automatically by MCP clients), HTTP Local requires Unity to explicitly start and stop a long-running server process. The system handles:

- **Process Lifecycle**: Starting the server headless (no terminal window) or in a terminal, tracking its PID, and safely terminating it.
- **Cache Management**: Clearing uvx package caches to force fresh installations during development.
- **Auto-Start**: Optionally launching the server automatically when the Unity Editor opens.
- **Health Detection**: Determining if the server is running and reachable via port inspection and PID file handshakes.
- **Shutdown Cleanup**: Best-effort termination of orphan processes when the Unity Editor quits.

**Sources**: [MCPForUnity/Editor/Services/ServerManagementService.cs:14-18](), [MCPForUnity/Editor/Services/IServerManagementService.cs:6-88](), [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs:10-15]()

---

## ServerManagementService Architecture

### Component Diagram

"Server Management Component Architecture"
```mermaid
graph TB
    subgraph "Public Interface"
        IServerManagementService["IServerManagementService<br/>(Interface)"]
    end

    subgraph "Core Implementation"
        ServerManagementService["ServerManagementService<br/>(Main Implementation)"]
    end
    
    subgraph "Injected Dependencies (Services/Server/)"
        IProcessDetector["IProcessDetector<br/>Process validation"]
        IPidFileManager["IPidFileManager<br/>PID file I/O"]
        IProcessTerminator["IProcessTerminator<br/>Safe termination"]
        IServerCommandBuilder["IServerCommandBuilder<br/>Command generation"]
        ITerminalLauncher["ITerminalLauncher<br/>Cross-platform terminal"]
    end
    
    subgraph "Concrete Implementations"
        ProcessDetector["ProcessDetector"]
        PidFileManager["PidFileManager"]
        ProcessTerminator["ProcessTerminator"]
        ServerCommandBuilder["ServerCommandBuilder"]
        TerminalLauncher["TerminalLauncher"]
    end
    
    IServerManagementService --> ServerManagementService
    
    ServerManagementService --> IProcessDetector
    ServerManagementService --> IPidFileManager
    ServerManagementService --> IProcessTerminator
    ServerManagementService --> IServerCommandBuilder
    ServerManagementService --> ITerminalLauncher
    
    IProcessDetector -.Default.-> ProcessDetector
    IPidFileManager -.Default.-> PidFileManager
    IProcessTerminator -.Default.-> ProcessTerminator
    IServerCommandBuilder -.Default.-> ServerCommandBuilder
    ITerminalLauncher -.Default.-> TerminalLauncher
```

`ServerManagementService` uses constructor dependency injection to allow testing with mock implementations. When constructed with `null` dependencies, it automatically creates default implementations for production use.

**Sources**: [MCPForUnity/Editor/Services/ServerManagementService.cs:17-52]()

---

### Key Public Methods

| Method | Purpose |
|--------|---------|
| `ClearUvxCache()` | Clears the uvx package cache for `mcp-for-unity` using `uv cache clean`. |
| `StartLocalHttpServer(bool quiet)` | Launches the server headless (redirecting to log) or with confirmation. |
| `StopLocalHttpServer()` | Terminates the server process listening on the configured port. |
| `StopManagedLocalHttpServer()` | Stops the server using stored PID/token handshake to avoid killing unrelated processes. |
| `IsLocalHttpServerRunning()` | Best-effort detection using PID file, process inspection, and port listeners. |
| `IsLocalHttpServerReachable()` | Fast TCP connection test to verify the port is accepting connections. |
| `LogLocalHttpServerLaunchFailure()` | Writes the tail of the launch log to the Unity Console on failure. |

**Sources**: [MCPForUnity/Editor/Services/IServerManagementService.cs:12-88](), [MCPForUnity/Editor/Services/ServerManagementService.cs:142-220]()

---

## uvx Cache Management

### ClearUvxCache Workflow

The cache clearing system addresses a common development scenario: when iterating on the Python server code locally, `uvx` may cache stale builds and prevent fresh installations.

"uvx Cache Clearing Logic"
```mermaid
graph TD
    Start["ServerManagementService.ClearUvxCache()"]
    GetUvxPath["MCPServiceLocator.Paths.GetUvxPath()"]
    BuildUvPath["BuildUvPathFromUvx()"]
    ExecuteCommand["ExecuteUvCommand()<br/>uv cache clean mcp-for-unity"]
    
    Success{"Success?"}
    CheckLock{"Output contains<br/>'currently in-use'?"}
    ReturnTrue["Return true"]
    ReturnFalse["Return false<br/>Log error + hint"]
    
    Start --> GetUvxPath
    GetUvxPath --> BuildUvPath
    BuildUvPath --> ExecuteCommand
    ExecuteCommand --> Success
    Success -->|Yes| ReturnTrue
    Success -->|No| CheckLock
    CheckLock -->|Yes| ReturnFalse
    CheckLock -->|No| ReturnFalse
```

**Command Execution Details**:
- The method identifies the `uv` binary path relative to `uvx`. [MCPForUnity/Editor/Services/ServerManagementService.cs:146-147]()
- It executes `cache clean mcp-for-unity`. [MCPForUnity/Editor/Services/ServerManagementService.cs:150-153]()
- If the command fails because the cache is locked by another process, it provides a specific hint to the user regarding the lock. [MCPForUnity/Editor/Services/ServerManagementService.cs:170-173]()

**Sources**: [MCPForUnity/Editor/Services/ServerManagementService.cs:142-220]()

---

## Local HTTP Server Lifecycle

### Headless Server Start Flow

The system prioritizes headless launches (no terminal window) to provide a seamless background experience, redirecting all output to a per-port log file.

"Headless Server Startup Process"
```mermaid
graph TD
    Start["ServerManagementService.StartLocalHttpServer(quiet)"]
    BuildCommand["TryGetLocalHttpServerCommand()"]
    
    StopExisting["StopManagedLocalHttpServer()"]
    
    GenerateToken["Generate instanceToken (GUID)<br/>Get pidFilePath for port"]
    BuildLaunchCmd["Append --pidfile and<br/>--unity-instance-token to command"]
    
    LaunchHeadless["TerminalLauncher.CreateHeadlessProcessStartInfo()"]
    LogRedirect["Redirect stdout/stderr to<br/>launch-{port}.log"]
    
    StoreHandshake["PidFileManager.StoreHandshake()"]
    
    Start --> BuildCommand
    BuildCommand --> StopExisting
    StopExisting --> GenerateToken
    GenerateToken --> BuildLaunchCmd
    BuildLaunchCmd --> LaunchHeadless
    LaunchHeadless --> LogRedirect
    LogRedirect --> StoreHandshake
```

**Key Implementation Details**:
1. **Handshake Tokens**: A unique `instanceToken` (GUID) is generated per launch and passed as `--unity-instance-token`. This allows deterministic process matching to prevent "PID reuse" risks. [MCPForUnity/Editor/Services/ServerManagementService.cs:279-282]()
2. **Log Redirection**: On Windows, it uses `cmd.exe /c "command < NUL >> log 2>&1"`. The `< NUL` is critical for GUI processes like the Unity Editor to prevent stdin handle errors. [MCPForUnity/Editor/Services/Server/TerminalLauncher.cs:51-59]()
3. **Managed Process Tracking**: The service stores the `System.Diagnostics.Process` object in `_lastLaunchedProcess` to monitor if the background launch failed immediately. [MCPForUnity/Editor/Services/ServerManagementService.cs:25-331]()

**Sources**: [MCPForUnity/Editor/Services/ServerManagementService.cs:232-342](), [MCPForUnity/Editor/Services/Server/TerminalLauncher.cs:29-75]()

---

### Managed Server Termination

The `StopManagedLocalHttpServer` method is the safest way to terminate the server because it validates the process using the stored handshake.

"Safety-First Process Termination"
```mermaid
graph TD
    Stop["ServerManagementService.StopManagedLocalHttpServer()"]
    GetHandshake["PidFileManager.TryGetHandshake()"]
    ReadPid["PidFileManager.TryReadPid()"]
    
    ValidateToken["TryProcessCommandLineContainsInstanceToken(pid, token)"]
    Match{"Token Found in<br/>Process Args?"}
    
    Kill["ProcessTerminator.TryTerminate(pid)"]
    Clear["PidFileManager.ClearTracking()"]
    
    Stop --> GetHandshake
    GetHandshake --> ReadPid
    ReadPid --> ValidateToken
    ValidateToken --> Match
    Match -->|Yes| Kill
    Kill --> Clear
```

**Token Validation Logic**:
- **Windows**: Executes a PowerShell command `(Get-CimInstance Win32_Process -Filter "ProcessId={pid}").CommandLine` to retrieve the full arguments of the target PID. [MCPForUnity/Editor/Services/ServerManagementService.cs:101-109]()
- **Unix**: Inspects process arguments to ensure they contain the `instanceToken` via `TryGetUnixProcessArgs`. [MCPForUnity/Editor/Services/ServerManagementService.cs:112-116]()

**Sources**: [MCPForUnity/Editor/Services/ServerManagementService.cs:89-121](), [MCPForUnity/Editor/Services/ServerManagementService.cs:474-510]()

---

## PID File Management

The `PidFileManager` (managed via `EditorPrefKeys`) handles persistent tracking of server processes across domain reloads.

| Operation | Description | Source |
|-----------|-------------|--------|
| **Get Path** | Resolves to `~/.unity-mcp/unity-mcp-http-{port}.pid`. | [MCPForUnity/Editor/Services/ServerManagementService.cs:81]() |
| **Read PID** | Reads the integer PID from the file. | [MCPForUnity/Editor/Services/ServerManagementService.cs:84]() |
| **Store Handshake** | Persists the file path and GUID token in `EditorPrefs`. | [MCPForUnity/Editor/Services/ServerManagementService.cs:71]() |

**Sources**: [MCPForUnity/Editor/Services/ServerManagementService.cs:64-87](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:11-16]()

---

## Automatic Startup and Cleanup

### HttpAutoStartHandler
This handler runs when the editor loads (`[InitializeOnLoad]`). It uses `SessionState` to ensure it only triggers once per editor process start, preventing loops during domain reloads. [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:17-39]()

- **Logic**: If `AutoStartOnLoad` is enabled, it checks if the local HTTP server is reachable. If not, it calls `StartLocalHttpServer(quiet: true)` and enters an async polling loop (`AutoStartAsync`) until the port comes up. [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:45-115]()

### McpEditorShutdownCleanup
Ensures that headless servers do not become "invisible orphans" when Unity is closed. [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs:10-15]()

- **Logic**: Subscribes to `EditorApplication.quitting`. It attempts to stop active transports and specifically calls `StopManagedLocalHttpServer()` to kill the background process matching this Unity instance's token. [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs:25-56]()

**Sources**: [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:12-162](), [MCPForUnity/Editor/Services/McpEditorShutdownCleanup.cs:17-69]()

---

## Advanced Settings UI

The `McpAdvancedSection` provides manual control over these lifecycle operations.

| UI Element | Function | Code Reference |
|------------|----------|----------------|
| **Force Fresh Install** | Sets `EditorPrefKeys.DevModeForceServerRefresh` to add `--no-cache --refresh` to `uvx`. | [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:76]() |
| **Auto-Start Toggle** | Controls `EditorPrefKeys.AutoStartOnLoad`. | [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:73]() |
| **Server Health** | Displays status from `IsLocalHttpServerRunning`. | [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:90-91]() |
| **Deploy/Restore** | Manages local package source overrides for development. | [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:82-86]() |

**Sources**: [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:64-93](), [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.uxml:44-52]()

---

# Page: Remote Server Authentication

# Remote Server Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Server/src/services/api_key_service.py](Server/src/services/api_key_service.py)
- [Server/src/services/custom_tool_service.py](Server/src/services/custom_tool_service.py)
- [Server/src/services/resources/unity_instances.py](Server/src/services/resources/unity_instances.py)
- [Server/src/services/tools/debug_request_context.py](Server/src/services/tools/debug_request_context.py)
- [Server/src/services/tools/set_active_instance.py](Server/src/services/tools/set_active_instance.py)
- [Server/src/transport/plugin_hub.py](Server/src/transport/plugin_hub.py)
- [Server/src/transport/unity_instance_middleware.py](Server/src/transport/unity_instance_middleware.py)
- [Server/src/transport/unity_transport.py](Server/src/transport/unity_transport.py)
- [Server/tests/integration/test_api_key_service.py](Server/tests/integration/test_api_key_service.py)
- [Server/tests/integration/test_debug_request_context_diagnostics.py](Server/tests/integration/test_debug_request_context_diagnostics.py)
- [Server/tests/integration/test_domain_reload_resilience.py](Server/tests/integration/test_domain_reload_resilience.py)
- [Server/tests/integration/test_instance_routing_comprehensive.py](Server/tests/integration/test_instance_routing_comprehensive.py)
- [Server/tests/integration/test_middleware_auth_integration.py](Server/tests/integration/test_middleware_auth_integration.py)
- [Server/tests/integration/test_transport_smoke.py](Server/tests/integration/test_transport_smoke.py)
- [Server/tests/test_custom_tool_service_user_scope.py](Server/tests/test_custom_tool_service_user_scope.py)
- [Server/tests/test_transport_characterization.py](Server/tests/test_transport_characterization.py)

</details>



The MCP for Unity system supports a **Remote-Hosted Mode** designed for multi-tenant deployments. In this mode, a central Python server facilitates connections between multiple AI clients and multiple Unity Editor instances. Authentication is handled via API keys, ensuring that users can only interact with Unity instances they own or are authorized to access.

## Authentication Overview

Remote authentication is primarily utilized when the Python server is configured with `http_remote_hosted` enabled via environment variables [Server/src/core/config.py:99](). In this configuration, the server enforces session isolation and validates requests against an `ApiKeyService` which can interface with external providers.

### Data Flow: Connection and Authentication

The following diagram illustrates the flow from the Unity Editor's `WebSocketTransportClient` to the Python Server's `PluginHub`.

**Diagram: Authentication and Registration Flow**
```mermaid
sequenceDiagram
    participant Unity as "Unity Editor (WebSocketTransportClient)"
    participant Hub as "Python Server (PluginHub)"
    participant Auth as "ApiKeyService"

    Unity->>Unity: Read ApiKey from EditorPrefs
    Unity->>Hub: WebSocket Connect (Header: x-api-key)
    Hub->>Hub: Check config.http_remote_hosted [Server/src/transport/plugin_hub.py:173]()
    Hub->>Auth: is_initialized() [Server/src/transport/plugin_hub.py:174]()
    Hub->>Auth: validate(api_key) [Server/src/transport/plugin_hub.py:180]()
    Auth-->>Hub: ValidationResult { valid: true, user_id: "u123" }
    Hub->>Hub: Store user_id in session state [Server/src/transport/plugin_hub.py:200]()
    Hub-->>Unity: Connection Accepted
    Unity->>Hub: JSON-RPC "register" { project_hash, tools }
    Hub->>Hub: Map user_u123 to Session
```
Sources: [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:86-88](), [Server/src/transport/plugin_hub.py:173-195](), [Server/src/transport/unity_instance_middleware.py:111-113]()

## Implementation Details

### Unity-Side Configuration
The Unity Editor stores the API key in `EditorPrefs` using the key defined in `EditorPrefKeys.ApiKey` [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:86-88](). This key is typically entered by the user in the connection settings section of the MCP Editor Window.

When the `WebSocketTransportClient` starts, it performs the following steps:
1. It captures the API key from `EditorPrefs` [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:86-88]().
2. It checks if the transport scope is remote using `HttpEndpointUtility.IsRemoteScope()` [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:86-90]().
3. It validates the remote URL against security settings via `HttpEndpointUtility.IsCurrentRemoteUrlAllowed()` [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:90-91]().

### Server-Side User Isolation
The Python server uses `UnityInstanceMiddleware` and `PluginHub` to manage session state. In remote-hosted mode, the middleware derives the `user_id` from the request context state, which is populated during the WebSocket handshake or via HTTP headers [Server/src/transport/unity_instance_middleware.py:111-113]().

Key functions in `UnityInstanceMiddleware`:
- `set_active_instance(ctx, instance_id)`: Persists the active instance into FastMCP's session-scoped state store, keyed by `ctx.session_id` to prevent cross-session leakage [Server/src/transport/unity_instance_middleware.py:72-81]().
- `_discover_instances(ctx)`: Filters the list of available Unity sessions via `PluginHub.get_sessions(user_id=user_id)` so users only see instances associated with their account [Server/src/transport/unity_instance_middleware.py:107-113]().

Sources: [Server/src/transport/unity_instance_middleware.py:72-113](), [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:80-97]()

## API Key Validation Contract

When operating in remote-hosted mode, the server uses `ApiKeyService` to verify keys.

### `ApiKeyService`
The `ApiKeyService` [Server/src/services/api_key_service.py:27-68]() is a singleton service responsible for validating API keys against an external authentication endpoint. It supports:
- **External Validation**: Makes an HTTP POST request to a configurable `validation_url` with the API key in the request body [Server/src/services/api_key_service.py:154-165]().
- **Service Token**: Optionally includes a `service_token` in a specified header for authenticating the server itself with the external validation endpoint [Server/src/services/api_key_service.py:158-159]().
- **Caching**: Caches validation results for a configurable `cache_ttl` to reduce load on the external service [Server/src/services/api_key_service.py:96-108](). Both valid and invalid keys are cached.
- **Failure Mode**: Defaults to "fail closed", meaning any errors during external validation (e.g., network issues, timeouts) result in the API key being treated as invalid [Server/src/services/api_key_service.py:149-150]().
- **Redaction**: Provides a `_fingerprint` method to generate a one-way hash of API keys for logging, preventing sensitive information from appearing in logs [Server/src/services/api_key_service.py:140-144]().

The external validation endpoint is expected to return a JSON response with a `valid` boolean, an optional `user_id` string, and optional `metadata` dictionary [Server/src/services/api_key_service.py:167-173]().

**Diagram: ApiKeyService Validation Flow**
```mermaid
sequenceDiagram
    participant Client as "MCP Client (e.g., Unity Editor)"
    participant Server as "MCP Python Server"
    participant ApiKeyService as "ApiKeyService"
    participant ExternalAuth as "External Auth Endpoint"

    Client->>Server: WebSocket Connect (X-API-Key: "user_key_abc")
    Server->>ApiKeyService: validate("user_key_abc")
    ApiKeyService->>ApiKeyService: Check cache for "user_key_abc" [Server/src/services/api_key_service.py:96]()
    alt Cache Hit (Valid & Not Expired)
        ApiKeyService-->>Server: ValidationResult { valid: true, user_id: "u123" }
    else Cache Miss or Expired
        ApiKeyService->>ExternalAuth: POST /validate { "api_key": "user_key_abc" } (with X-Service-Token if configured) [Server/src/services/api_key_service.py:154]()
        ExternalAuth-->>ApiKeyService: HTTP 200 { "valid": true, "user_id": "u123", "metadata": {} }
        ApiKeyService->>ApiKeyService: Cache result [Server/src/services/api_key_service.py:115]()
        ApiKeyService-->>Server: ValidationResult { valid: true, user_id: "u123" }
    end
    Server->>Server: Store user_id in session context [Server/src/transport/plugin_hub.py:200]()
    Server-->>Client: Connection Accepted
```
Sources: [Server/src/services/api_key_service.py:27-173](), [Server/src/transport/plugin_hub.py:173-200]()

### User ID Extraction
The `unity_transport` layer provides `_resolve_user_id_from_request()` to identify the current tenant during tool calls [Server/src/transport/unity_transport.py:22-39](). This function:
1. Checks if `config.http_remote_hosted` is active [Server/src/transport/unity_transport.py:24]().
2. Extracts the API key from the `x-api-key` header [Server/src/transport/unity_transport.py:31]().
3. Validates the key via `ApiKeyService.get_instance().validate(api_key)` and returns the associated `user_id` [Server/src/transport/unity_transport.py:34-36]().

### Connection Rejection
In `PluginHub.on_connect`, if the service is in remote-hosted mode and the API key is missing or invalid, the WebSocket is closed with specific codes:
- `4401`: API key required [Server/src/transport/plugin_hub.py:184]().
- `1013`: Try again later (transient auth failures) [Server/src/transport/plugin_hub.py:177]().
- `4403`: Forbidden (invalid key) [Server/src/transport/plugin_hub.py:194]().

Sources: [Server/src/transport/unity_transport.py:22-39](), [Server/src/transport/plugin_hub.py:173-195]()

## Multi-Tenant Tool Execution

The system ensures that commands are only routed to instances owned by the authenticated user.

**Diagram: Scoped Tool Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserA["User A (API Key A)"]
        UserB["User B (API Key B)"]
    end

    subgraph "CodeEntitySpace"
        Transport["unity_transport.py"]
        Hub["PluginHub"]
        Middleware["UnityInstanceMiddleware"]
        InstanceA["Unity Instance (User A)"]
        InstanceB["Unity Instance (User B)"]
    end

    UserA -->|Tool Call| Transport
    UserB -->|Tool Call| Transport
    
    Transport -->|resolve_user_id| Hub
    Hub -->|send_command_for_instance| InstanceA
    Hub -->|send_command_for_instance| InstanceB

    style InstanceA stroke-dasharray: 5 5
    style InstanceB stroke-dasharray: 5 5
```
Sources: [Server/src/transport/unity_transport.py:42-85](), [Server/src/transport/plugin_hub.py:107-113](), [Server/src/transport/unity_instance_middleware.py:72-81]()

## Configuration Options

| Environment Variable | Description |
| :--- | :--- |
| `UNITY_MCP_HTTP_REMOTE_HOSTED` | Enables user isolation and API key enforcement when set to `true` [Server/src/core/config.py:99](). |
| `UNITY_MCP_API_KEY_VALIDATION_URL` | The URL of the external service to validate API keys [Server/src/services/api_key_service.py:59](). |
| `UNITY_MCP_API_KEY_SERVICE_TOKEN_HEADER` | Optional header name for the service token (e.g., `X-Service-Token`) [Server/src/services/api_key_service.py:48](). |
| `UNITY_MCP_API_KEY_SERVICE_TOKEN` | Optional token value for authenticating the server with the external validation endpoint [Server/src/services/api_key_service.py:49](). |
| `UNITY_MCP_API_KEY_CACHE_TTL` | Time-to-live for API key validation results in the cache (seconds) [Server/src/services/api_key_service.py:55](). |
| `UNITY_MCP_ENABLE_HTTP_SERVER` | Must be `true` for remote WebSocket connections to be accepted by the server [Server/src/main.py:161-163](). |
| `UNITY_MCP_HTTP_HOST` | The host the HTTP server binds to (e.g., `0.0.0.0` for remote access) [Server/src/main.py:164](). |

Sources: [Server/src/main.py:161-164](), [Server/src/core/config.py:99](), [Server/src/services/api_key_service.py:48-59]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs.meta)
- [MCPForUnity/Editor/Helpers/ComponentOps.cs](MCPForUnity/Editor/Helpers/ComponentOps.cs)
- [MCPForUnity/Editor/Helpers/McpLogRecord.cs](MCPForUnity/Editor/Helpers/McpLogRecord.cs)
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs](MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs)
- [MCPForUnity/Editor/Tools/ManageScriptableObject.cs](MCPForUnity/Editor/Tools/ManageScriptableObject.cs)
- [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs](MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs)
- [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs.meta](MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs.meta)

</details>





This page covers deep technical topics for advanced users and contributors who need to understand the system's internal mechanisms for extending or debugging functionality. Topics include serialization internals, component resolution, domain reload handling, cross-thread dispatch, telemetry architecture, and secure storage.

For general development guidance, see [Development Guide](#8). For operational deployment concerns, see [Deployment and Operations](#9).

---

## Serialization System

The `GameObjectSerializer` provides reflection-based serialization of Unity GameObjects and Components, with optimizations for Edit Mode and performance-critical reflection operations.

### Reflection Caching Mechanism

The serializer caches reflection metadata to avoid repeated expensive reflection calls during Component serialization:

**GameObjectSerializer Metadata Cache Flow**

```mermaid
graph TB
    subgraph "SerializationEntry"
        GCS["GameObjectSerializer.GetComponentData()"]
    end
    
    subgraph "CacheLayer"
        MetadataCache["_metadataCache<br/>Dictionary&lt;Tuple&lt;Type, bool&gt;, CachedMetadata&gt;"]
        CacheKey["CacheKey:<br/>(componentType, includeNonPublicSerializedFields)"]
    end
    
    subgraph "MetadataDiscovery"
        HierarchyTraversal["HierarchyTraversal:<br/>MonoBehaviour → BaseType → object"]
        PropertyDiscovery["PropertyInfo Discovery<br/>BindingFlags.Public | Instance | DeclaredOnly"]
        FieldDiscovery["FieldInfo Discovery<br/>Public + [SerializeField] NonPublic"]
    end
    
    subgraph "CachedResult"
        CachedMetadata["CachedMetadata:<br/>SerializableProperties[]<br/>SerializableFields[]"]
    end
    
    GCS -->|"1. Check cache"| MetadataCache
    MetadataCache -->|"Cache miss"| CacheKey
    CacheKey --> HierarchyTraversal
    HierarchyTraversal --> PropertyDiscovery
    HierarchyTraversal --> FieldDiscovery
    PropertyDiscovery --> CachedMetadata
    FieldDiscovery --> CachedMetadata
    CachedMetadata -->|"Store in cache"| MetadataCache
    MetadataCache -->|"2. Use cached metadata"| GCS
```

**Key Implementation Details:**

- **Cache Key Structure**: The cache uses `Tuple<Type, bool>` as the key, where the boolean flag controls whether non-public `[SerializeField]` fields are included.
- **Hierarchy Traversal**: The system walks from the component type up to `MonoBehaviour`, collecting only `DeclaredOnly` members at each level to avoid duplicates.
- **Field Filtering**: Public fields are always included; non-public fields require `[SerializeField]` attribute and the `includeNonPublicSerializedFields` flag.

**Sources:** [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:102-115](), [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:229-291]()

---

### Custom JSON Converters

The system utilizes specialized `JsonConverter` implementations in `UnityTypeConverters.cs` to handle Unity's native types, which often contain circular references or internal state that standard serializers cannot handle.

**Unity Type Converters Registry**

```mermaid
graph LR
    subgraph "JsonSerializerSettings"
        Settings["Newtonsoft.Json Settings"]
        Converters["Converters List"]
    end
    
    subgraph "UnityTypeConverters.cs"
        Vector3Conv["Vector3Converter"]
        Vector2Conv["Vector2Converter"]
        QuaternionConv["QuaternionConverter"]
        ColorConv["ColorConverter"]
        RectConv["RectConverter"]
        BoundsConv["BoundsConverter"]
    end
    
    Settings --> Converters
    Converters --> Vector3Conv
    Converters --> Vector2Conv
    Converters --> QuaternionConv
    Converters --> ColorConv
    Converters --> RectConv
    Converters --> BoundsConv
```

**Converter Responsibilities:**

- **Vector/Quaternion/Color/Rect/Bounds**: Serialize as JSON objects with named fields (e.g., `{x, y, z}`) to ensure readability for AI models [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:12-174]().
- **Array Support**: `ReadJson` implementations often support both object and array formats (e.g., `[0, 1, 0]`) for flexibility [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:29-30]().

For details, see [Serialization System](#10.1).

**Sources:** [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:1-180](), [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:516-543]()

---

## Component Resolution

The `ComponentResolver` provides type resolution with fuzzy matching for component names and property names, enabling natural language inputs from AI clients.

### Assembly Prioritization
The resolver prioritizes assemblies to ensure that user-defined components (Player) are found before internal Editor-only utilities. It caches these results to maintain high performance during scene traversals. `UnityReflect` also implements an `InvalidateCache` mechanism hooked into `AssemblyReloadEvents.afterAssemblyReload` [MCPForUnity/Editor/Tools/UnityReflect.cs:63-76]().

For details, see [Component Resolution](#10.2).

**Sources:** [MCPForUnity/Editor/Tools/UnityReflect.cs:19-99]()

---

## Domain Reload Handling

Unity performs domain reloads when scripts are recompiled, destroying all non-serialized state. The MCP bridge implements reload-resilient mechanisms to maintain connectivity.

### Bridge Resume Logic
Both Stdio and HTTP transports implement reload handlers. `StdioBridgeReloadHandler` uses `EditorPrefs` to persist the `ResumeStdioAfterReload` flag [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:61-61](), while `HttpBridgeReloadHandler` uses `SessionState` for the `ResumeHttpAfterReload` flag [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:21-21]().

For details, see [Domain Reload Handling](#10.3).

**Sources:** [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:31-131](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:14-126]()

---

## Editor Preferences Management

The system centralizes configuration in `EditorPrefs` using the `EditorPrefKeys` constants.

### Configuration Cache
To avoid the overhead of constant string-based lookups, the system uses the `EditorConfigurationCache`. This cache is essential for performance-sensitive areas like `McpLogRecord` [MCPForUnity/Editor/Helpers/McpLogRecord.cs:19-25]().

For details, see [Editor Preferences Management](#10.4).

**Sources:** [MCPForUnity/Editor/Helpers/McpLogRecord.cs:11-35]()

---

## Cross-Thread Dispatch

Unity's API can only be called from the main thread. The `TransportCommandDispatcher` ensures all commands execute on the main thread regardless of which transport receives them.

### TransportCommandDispatcher Queue Architecture

```mermaid
graph TB
    subgraph "Background_Thread"
        StdioBridge["StdioBridgeHost<br/>(Background)"]
        WSTransport["WebSocketTransport<br/>(Background)"]
    end
    
    subgraph "TransportCommandDispatcher"
        PendingDict["Pending Dictionary<br/>Dictionary&lt;string, PendingCommand&gt;"]
        SyncContext["_mainThreadContext<br/>SynchronizationContext"]
    end
    
    subgraph "Unity_Main_Thread"
        EditorUpdate["EditorApplication.update"]
        ProcessQueue["ProcessQueue()"]
        Execute["CommandRegistry.HandleCommand()"]
    end
    
    StdioBridge -->|"ExecuteCommandJsonAsync"| PendingDict
    WSTransport -->|"ExecuteCommandJsonAsync"| PendingDict
    PendingDict -->|"RequestMainThreadPump"| SyncContext
    SyncContext -->|"Post"| EditorUpdate
    EditorUpdate --> ProcessQueue
    ProcessQueue --> Execute
```

**Key Implementation Details:**
- **SynchronizationContext**: Uses `SynchronizationContext.Current` captured on load to post callbacks back to the main thread [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:73-73]().
- **Update Hook**: Subscribes to `EditorApplication.update` to process the command queue every frame [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:83-84]().

For details, see [Cross-Thread Dispatch](#10.5).

**Sources:** [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:21-120]()

---

## C# Parsing and Editing

The `script_apply_edits` tool implements sophisticated anchor matching for C# code insertions. It uses a custom lexer (`_iter_csharp_tokens`) and brace depth analysis to ensure that code is inserted into the correct scope.

The `ManageScriptableObject` tool also demonstrates how to apply patches to existing ScriptableObjects using Unity's native `SerializedObject`/`SerializedProperty` paths, which is generally preferred over reflection for robust serialization [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:19-20](). This approach ensures that changes are properly tracked by Unity's serialization system and Undo/Redo functionality.

For details, see [C# Parsing and Editing](#10.6).

**Sources:** [MCPForUnity/Editor/Tools/ManageScriptableObject.cs:19-20]()

---

## Telemetry System

The `McpLogRecord` system provides structured logging of all tool calls, including timestamps, durations, and parameter payloads [MCPForUnity/Editor/Helpers/McpLogRecord.cs:37-50]().

### Log Rotation
To prevent log files from consuming excessive disk space, the system implements a `RotateIfNeeded` method that truncates logs once they exceed 1MB [MCPForUnity/Editor/Helpers/McpLogRecord.cs:16-16](), [MCPForUnity/Editor/Helpers/McpLogRecord.cs:99-115]().

For details, see [Telemetry System](#10.7).

**Sources:** [MCPForUnity/Editor/Helpers/McpLogRecord.cs:11-115]()

---

## Unity Version Compatibility

The system maintains compatibility from Unity 2021.3 through Unity 6 using a shim-based approach and assembly definition constraints.

### Assembly Definitions
The project uses `.asmdef` files to manage dependencies. `MCPForUnity.Editor` depends on `MCPForUnity.Runtime` [MCPForUnity/Editor/MCPForUnity.Editor.asmdef:4-6]() and uses `versionDefines` to conditionally enable features like `UNITY_VFX_GRAPH` [MCPForUnity/Editor/MCPForUnity.Editor.asmdef:17-23]().

### Compatibility Shims
The system uses `UnityAssembliesCompat` [MCPForUnity/Editor/Tools/UnityReflect.cs:86-86]() and other shims to provide unified wrappers for APIs that changed between Unity versions. For example, `UnityObjectIdCompat` handles the `InstanceID` to `EntityId` migration in Unity 6.5+ [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs:11-17](). It provides `GetInstanceIDCompat` and `InstanceIDToObjectCompat` to abstract away these version-specific changes [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs:25-72]().

For details, see [Unity Version Compatibility](#10.8).

**Sources:** [MCPForUnity/Editor/MCPForUnity.Editor.asmdef:1-25](), [MCPForUnity/Runtime/MCPForUnity.Runtime.asmdef:1-14](), [MCPForUnity/Editor/Tools/UnityReflect.cs:86-86](), [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs:11-72]()

---

## Secure Key Store

The `SecureKeyStore` system provides a unified interface for storing AI provider API keys (fal.ai, Tripo, Meshy, etc.) at rest. It utilizes OS-native credential stores like macOS Keychain and Windows Credential Manager.

For details, see [Secure Key Store](#10.9).

---

## Preflight Guard System

The server-side `preflight()` guard protects tools from running during sensitive Editor states such as compilation or asset importing. It integrates with the `EditorStateCache` which maintains a readiness snapshot updated via Editor callbacks [MCPForUnity/Editor/Services/EditorStateCache.cs:13-18]().

For details, see [Preflight Guard System](#10.10).

**Sources:** [MCPForUnity/Editor/Services/EditorStateCache.cs:1-18]()

---

# Page: Serialization System

# Serialization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs](MCPForUnity/Editor/Helpers/GameObjectSerializer.cs)
- [MCPForUnity/Runtime/AssemblyInfo.cs](MCPForUnity/Runtime/AssemblyInfo.cs)
- [MCPForUnity/Runtime/AssemblyInfo.cs.meta](MCPForUnity/Runtime/AssemblyInfo.cs.meta)
- [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs](MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs)
- [TestProjects/UnityMCPTests/Assets/Scripts/LongUnityScriptClaudeTest.cs](TestProjects/UnityMCPTests/Assets/Scripts/LongUnityScriptClaudeTest.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/CommandRegistryTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/CommandRegistryTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/FusionUnsafeTypeSerializationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/FusionUnsafeTypeSerializationTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/FusionUnsafeTypeSerializationTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/FusionUnsafeTypeSerializationTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGameObjectTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGameObjectTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialMeshInstantiationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialMeshInstantiationTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UIDocumentSerializationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UIDocumentSerializationTests.cs)

</details>



## Purpose and Scope

The Serialization System provides bidirectional conversion between JSON and Unity types, enabling communication between AI assistants and the Unity Editor. This system handles two primary flows:

1.  **Unity → JSON (Inspection)**: Converting Unity GameObjects and Components into JSON-compatible structures for transmission to AI clients via tools like `manage_gameobject` and `find_gameobjects`.
2.  **JSON → Unity (Modification)**: Parsing JSON parameters from AI clients into Unity types (Vector3, Color, Quaternion, etc.) for property assignment and object creation.

The system addresses several Unity-specific challenges:
*   **Type Conversion**: Handles Unity-specific types (Vector3, Quaternion, Color, AnimationCurve, Gradient, Rect, Bounds) with custom converters [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:12-180]().
*   **Edit Mode Protection**: Prevents Unity from instantiating materials/meshes during Edit Mode inspection by using `sharedMaterial` and `sharedMesh` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialMeshInstantiationTests.cs:51-122]().
*   **Reflection Performance**: Caches component metadata to avoid repeated reflection operations during bulk inspection [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:102-115]().
*   **Circular References**: Manually handles Transform, Camera, and UIDocument components to avoid infinite loops and matrix serialization crashes [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:131-221]().
*   **Safety**: Explicitly blacklists IL-weaved types (e.g., Photon Fusion) and "ref structs" (e.g., `Span<T>`) that crash the Editor when accessed via reflection [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:137-173]().

---

## Architecture Overview

**Bidirectional Serialization Flow**

```mermaid
graph TB
    subgraph "Natural Language Space -> Code Entity Space (Deserialization)"
        Client1["AI Client Request<br/>{position: [1,2,3]}"]
        Server1["Python Server<br/>PluginHub"]
        Bridge1["Unity Bridge<br/>TransportCommandDispatcher"]
        VectorParsing["VectorParsing<br/>ParseVector3()"]
        ComponentResolver["ComponentResolver<br/>TryResolve()"]
        UnityAPI["Unity API<br/>transform.position = vec"]
    end
    
    subgraph "Unity -> AI Client (Serialization)"
        UnityObj["Unity GameObject"]
        GOSerializer["GameObjectSerializer<br/>GetComponentData()"]
        MetadataCache["_metadataCache<br/>Dictionary&lt;Tuple, CachedMetadata&gt;"]
        Converters["JsonConverters<br/>Vector3Converter, etc."]
        Response["JSON Response"]
        Client2["AI Client"]
    end
    
    Client1 --> Server1
    Server1 --> Bridge1
    Bridge1 --> VectorParsing
    Bridge1 --> ComponentResolver
    VectorParsing --> UnityAPI
    ComponentResolver --> UnityAPI
    
    UnityObj --> GOSerializer
    GOSerializer --> MetadataCache
    GOSerializer --> Converters
    Converters --> Response
    Response --> Client2
```

**Sources**: [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:18-100](), [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:1-180](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGameObjectTests.cs:81-118]()

---

## Core Components

The serialization system consists of four primary subsystems:

| Subsystem | Direction | Purpose | Key Classes |
| :--- | :--- | :--- | :--- |
| **VectorParsing** | JSON → Unity | Parses JSON tokens into Unity math types | `VectorParsing` |
| **ComponentResolver** | String → Type | Resolves component names to Type objects | `ComponentResolver` |
| **GameObjectSerializer** | Unity → JSON | Serializes Unity objects to JSON structures | `GameObjectSerializer` |
| **UnityTypeConverters** | JSON ↔ Unity | Newtonsoft.Json converters for Unity types | `Vector3Converter`, `ColorConverter`, etc. |

---

## GameObjectSerializer: Unity to JSON

### Overview
The `GameObjectSerializer` is a static utility class that provides entry points for converting Unity objects into serializable anonymous objects or dictionaries.

*   **`GetGameObjectData(GameObject go)`**: Serializes basic GameObject properties (name, layer, tag, active state) and manually extracts Transform properties to avoid matrix serialization issues [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:25-100]().
*   **`GetComponentData(Component c, bool includeNonPublic)`**: Uses reflection and caching to extract serializable properties and fields from components [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:165-429]().

### Metadata Caching
To optimize performance, the system caches reflection metadata in a `Dictionary<Tuple<Type, bool>, CachedMetadata>` [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:115](). This stores pre-filtered lists of `PropertyInfo` and `FieldInfo` for each component type.

**Metadata Cache Architecture**
```mermaid
graph TD
    Cache["GameObjectSerializer._metadataCache"]
    Key["Tuple&lt;Type, bool&gt;"]
    Meta["CachedMetadata"]
    Props["SerializableProperties<br/>(List&lt;PropertyInfo&gt;)"]
    Fields["SerializableFields<br/>(List&lt;FieldInfo&gt;)"]

    Cache --> Key
    Key --> Meta
    Meta --> Props
    Meta --> Fields
```
**Sources**: [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:103-115]()

### Safety and Unsafe Types
The serializer includes robust checks to prevent Editor crashes when encountering types that cannot be safely boxed or reflected.
*   **Ref Structs**: Detects `IsByRefLike` types (e.g., `Span<T>`) via reflection to maintain compatibility with older Unity versions [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:167-168]().
*   **IL-Weaved Types**: Specifically blacklists Photon Fusion types like `NetworkBehaviourBuffer` which contain unmanaged memory [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:137-143]().
*   **Deep Inspection**: `IsUnsafeType` recursively checks generic arguments to skip containers holding unsafe types [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:156-173]().

**Sources**: [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/FusionUnsafeTypeSerializationTests.cs:24-50]()

---

## ComponentResolver: String to Type Resolution

`ComponentResolver` bridges the gap between AI-provided strings (e.g., "Rigidbody") and C# Types.

### Resolution Logic
1.  **Direct Resolution**: Attempts to find the type in cached assemblies (prioritizing Player assemblies over Editor assemblies) [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGameObjectTests.cs:81-89]().
2.  **Fuzzy Property Matching**: If a property name provided by the AI (e.g., "Use Gravity") doesn't match exactly, `GetFuzzyPropertySuggestions` uses case-insensitive and normalized matching to suggest "useGravity" [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGameObjectTests.cs:121-167]().

**Sources**: [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageGameObjectTests.cs:81-167]()

---

## Custom Type Converters

Newtonsoft.Json converters are implemented for Unity's math types to ensure they are serialized as simple objects rather than complex, self-referencing internal structures.

### Supported Converters
*   **`Vector3Converter`**: Serializes to `{x, y, z}`. Supports reading from both arrays `[1,2,3]` and objects [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:12-39]().
*   **`QuaternionConverter`**: Serializes to `{x, y, z, w}`. Supports reading from arrays `[x,y,z,w]` [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:67-97]().
*   **`ColorConverter`**: Serializes to `{r, g, b, a}` [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:99-125]().
*   **`BoundsConverter`**: Nested serialization of `center` and `size` Vector3s [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:155-174]().
*   **`Vector2Converter`**: Serializes to `{x, y}`. Supports reading from both arrays `[x,y]` and objects [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:41-65]().
*   **`RectConverter`**: Serializes to `{x, y, width, height}` [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:127-153]().

### Object Reference Encoding
The system encodes `UnityEngine.Object` references into a dictionary containing the object `name`, `instanceID`, and its `assetPath` via the `AssetDatabase` [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:141-158]().

**Reference Resolution Flow**
```mermaid
graph LR
    subgraph "Object Reference Mapping"
        JID["JSON: { instanceID: 123 }"]
        OR["ObjectResolver.TryResolve()"]
        UID["Unity Instance ID"]
        UObj["Unity Object Instance"]
    end

    JID --> OR
    OR --> UID
    UID --> UObj
```

**Sources**: [MCPForUnity/Runtime/Serialization/UnityTypeConverters.cs:1-180](), [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:141-158]()

---

## Handling Circular References and Instantiation

Special handling is implemented for components known to have circular references or complex internal states that crash standard serializers or trigger Editor warnings:

1.  **Transform**: Manually serialized to include `position`, `rotation` (as euler angles), `scale`, and hierarchy information (`parentInstanceID`) [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:40-92]().
2.  **Camera**: Uses a whitelist of safe properties (e.g., `fieldOfView`, `nearClipPlane`) to avoid accessing matrix properties that can crash the editor during serialization [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:160-221]().
3.  **UIDocument**: Explicitly handled to prevent infinite loops caused by circular parent/child references in the `rootVisualElement` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UIDocumentSerializationTests.cs:88-123]().
4.  **Edit Mode Protection**: When serializing `Renderer` or `MeshFilter`, the system uses `sharedMaterial` and `sharedMesh` instead of `material` or `mesh`. This avoids the "Instantiating material due to calling renderer.material" warning and prevents memory leaks in the Editor [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialMeshInstantiationTests.cs:51-122]().

**Sources**: [MCPForUnity/Editor/Helpers/GameObjectSerializer.cs:131-221](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/UIDocumentSerializationTests.cs:88-123](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/MaterialMeshInstantiationTests.cs:51-122]()

---

# Page: Component Resolution

# Component Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/GameObjectLookup.cs](MCPForUnity/Editor/Helpers/GameObjectLookup.cs)
- [MCPForUnity/Editor/Resources/Editor/Windows.cs](MCPForUnity/Editor/Resources/Editor/Windows.cs)
- [MCPForUnity/Editor/Tools/Cameras/CameraControl.cs](MCPForUnity/Editor/Tools/Cameras/CameraControl.cs)
- [MCPForUnity/Editor/Tools/Cameras/CameraHelpers.cs](MCPForUnity/Editor/Tools/Cameras/CameraHelpers.cs)
- [MCPForUnity/Editor/Tools/GameObjects/ManageGameObjectCommon.cs](MCPForUnity/Editor/Tools/GameObjects/ManageGameObjectCommon.cs)
- [MCPForUnity/Editor/Tools/Graphics/GraphicsHelpers.cs](MCPForUnity/Editor/Tools/Graphics/GraphicsHelpers.cs)
- [MCPForUnity/Editor/Tools/Graphics/VolumeOps.cs](MCPForUnity/Editor/Tools/Graphics/VolumeOps.cs)
- [TestProjects/UnityMCPTests/Assets/Scripts/Hello.cs](TestProjects/UnityMCPTests/Assets/Scripts/Hello.cs)
- [TestProjects/UnityMCPTests/Assets/Scripts/Hello.cs.meta](TestProjects/UnityMCPTests/Assets/Scripts/Hello.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/CustomComponent.cs](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/CustomComponent.cs)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/CustomComponent.cs.meta](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/CustomComponent.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef)
- [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef.meta](TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/Matrix4x4ConverterTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/Matrix4x4ConverterTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/MCPForUnityTests.Editor.asmdef](TestProjects/UnityMCPTests/Assets/Tests/EditMode/MCPForUnityTests.Editor.asmdef)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/AIPropertyMatchingTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/AIPropertyMatchingTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs.meta)

</details>



Component resolution is the subsystem responsible for translating string-based component type names and object references into actual Unity `Type` objects and `UnityEngine.Object` instances. This system enables MCP tools to accept user-friendly identifiers (like `"Rigidbody"` or `"Player"`) and resolve them to concrete runtime objects for property assignment and manipulation.

**Scope**: This page covers type resolution, assembly prioritization logic, caching strategies, and `ObjectResolver` patterns for resolving scene objects and assets via instance ID, GUID, path, and name. For serialization of resolved objects, see [Serialization System](). For component property setting mechanics, see [GameObject and Component Management]().

---

## ComponentResolver: Type Resolution System

### TryResolve API

`ComponentResolver.TryResolve` is the core API for converting component type names (strings) into .NET `Type` objects. It is used extensively by tools like `manage_components` to identify target components for property updates. [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:13-18]()

**Method Signature**:
```csharp
public static bool TryResolve(
    string componentName,
    out Type type,
    out string error)
```

**Behavior**:
- Returns `true` if the type is found and is assignable from `Component`. [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:135-143]()
- Returns `false` if the type does not exist or is not a valid Unity component. [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:56-64]()
- Populates `error` with a descriptive message on failure. [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:63-63]()
- Handles null/empty input gracefully with appropriate error messages. [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:67-85]()

**Resolution Order**:

Title: Type Resolution Logic
```mermaid
graph TD
    Input["TryResolve(componentName)"]
    CheckCache["Check Type Cache"]
    CacheHit{"Cache Hit?"}
    ReturnCached["Return Cached Type"]
    
    ScanAssemblies["Scan Assemblies<br/>(Player First)"]
    PlayerSearch["Search Player Assemblies<br/>(Assembly-CSharp, asmdefs)"]
    EditorSearch["Search Editor Assemblies<br/>(Assembly-CSharp-Editor, etc.)"]
    UnitySearch["Search UnityEngine<br/>(built-in components)"]
    
    FoundType{"Type Found?"}
    ValidateComponent{"Is Component?"}
    CacheAndReturn["Cache Type<br/>Return Success"]
    ReturnError["Return Error:<br/>Component not found"]
    
    Input --> CheckCache
    CheckCache --> CacheHit
    CacheHit -->|Yes| ReturnCached
    CacheHit -->|No| ScanAssemblies
    
    ScanAssemblies --> PlayerSearch
    PlayerSearch --> EditorSearch
    EditorSearch --> UnitySearch
    
    UnitySearch --> FoundType
    FoundType -->|No| ReturnError
    FoundType -->|Yes| ValidateComponent
    ValidateComponent -->|No| ReturnError
    ValidateComponent -->|Yes| CacheAndReturn
```
Sources: [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:1-145]()

---

### Assembly Prioritization

The resolver prioritizes **Player assemblies** (runtime scripts) over **Editor assemblies** to ensure user scripts are accessible in the final build. This prevents ambiguity when the same type name exists in both contexts.

**Priority Order**:
1. **Player Assemblies**: `Assembly-CSharp`, user-defined asmdefs without `Editor` flag. [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:104-120](), [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef:1-14]()
2. **Editor Assemblies**: `Assembly-CSharp-Editor`, editor-only asmdefs.
3. **UnityEngine/UnityEditor**: Built-in Unity types. [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:11-28]()

| Assembly Type | Example | Priority | Use Case |
|---------------|---------|----------|----------|
| Player Assembly | `Assembly-CSharp`, `MyGame.asmdef` | **High** | User runtime scripts (PlayerController, GameManager) |
| Editor Assembly | `Assembly-CSharp-Editor`, `MyGame.Editor.asmdef` | Medium | Editor extensions, custom inspectors |
| Unity Built-in | `UnityEngine`, `UnityEditor` | Low | Transform, Rigidbody, EditorWindow |

**Rationale**: When a model requests `"CustomComponent"`, the system prioritizes the runtime version over any editor-only test scaffolding or tooling with the same name. This ensures MCP operations reference the correct, deployable component type.

**Sources**: [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:104-120](), [TestProjects/UnityMCPTests/Assets/Scripts/TestAsmdef/TestAsmdef.asmdef:1-14]()

---

### Caching Mechanism

Resolved types are cached in a static dictionary (keyed by component name) to avoid repeated reflection scans. Cache hits bypass expensive assembly iteration, improving performance for frequently referenced components like `Transform`, `Rigidbody`, or custom user scripts.

**Cache Characteristics**:
- **Scope**: Static, lives for the entire editor session. [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:88-101]()
- **Key**: Component name (string).
- **Value**: Resolved `Type` object.
- **Invalidation**: Cache is typically invalidated on domain reloads via `AssemblyReloadEvents.afterAssemblyReload`.

**Performance Impact**: Second and subsequent lookups for the same component name return the cached `Type` instance directly, avoiding reflection overhead. [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:93-98]()

**Sources**: [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ComponentResolverTests.cs:88-101]()

---

## Object Reference Resolution Strategies

When setting component properties that reference other Unity objects (e.g., `public GameObject target;`), the system supports multiple resolution strategies to handle different input formats. The `SetObjectReference` method in `ComponentOps` orchestrates these strategies.

### Resolution Decision Tree

Title: Object Resolution Strategy (Code Entities)
```mermaid
graph TD
    Input["Object Reference (JToken)"]
    
    CheckNull{"Check JTokenType.Null"}
    SetNull["Set null"]
    
    CheckInt{"Check JTokenType.Integer"}
    ResolveInstanceID["GameObjectLookup.ResolveInstanceID"]
    
    CheckJObject{"Check JTokenType.Object"}
    
    CheckInstanceID{"Has 'instanceID'?"}
    InstanceIDPath["Resolve via instanceID"]
    
    CheckGUID{"Has 'guid'?"}
    GUIDPath["AssetDatabase.GUIDToAssetPath"]
    
    CheckSpriteName{"Has 'spriteName'?"}
    LoadSprite["LoadAllAssetsAtPath<br/>Match Sprite Name"]
    
    CheckFileID{"Has 'fileID'?"}
    LoadSpriteFileID["LoadAllAssetsAtPath<br/>Match GlobalObjectId"]
    
    CheckPath{"Has 'path'?"}
    PathLoad["AssetDatabase.LoadAssetAtPath"]
    
    CheckName{"Has 'name'?"}
    NameSearch["GameObjectLookup.SearchGameObjects"]
    
    CheckString{"Check JTokenType.String"}
    TryParseInt{"int.TryParse?"}
    TryInstanceID["Try ResolveInstanceID"]
    
    CheckAssetPath{"AssetPathUtility.SanitizeAssetPath"}
    LoadAsset["AssetDatabase.LoadAssetAtPath"]
    FallbackName["GameObjectLookup by name"]
    
    Assign["ComponentOps.AssignObjectReference"]
    
    Input --> CheckNull
    CheckNull -->|Yes| SetNull
    CheckNull -->|No| CheckInt
    
    CheckInt -->|Yes| ResolveInstanceID
    CheckInt -->|No| CheckJObject
    
    CheckJObject -->|Yes| CheckInstanceID
    CheckJObject -->|No| CheckString
    
    CheckInstanceID -->|Yes| InstanceIDPath
    CheckInstanceID -->|No| CheckGUID
    
    CheckGUID -->|Yes| GUIDPath
    CheckGUID -->|No| CheckPath
    
    GUIDPath --> CheckSpriteName
    CheckSpriteName -->|Yes| LoadSprite
    CheckSpriteName -->|No| CheckFileID
    
    CheckFileID -->|Yes| LoadSpriteFileID
    CheckFileID -->|No| PathLoad
    
    CheckPath -->|Yes| PathLoad
    CheckPath -->|No| CheckName
    
    CheckName -->|Yes| NameSearch
    
    CheckString -->|Yes| TryParseInt
    TryParseInt -->|Yes| TryInstanceID
    TryParseInt -->|No| CheckAssetPath
    
    CheckAssetPath -->|Yes| LoadAsset
    CheckAssetPath -->|No| FallbackName
    
    ResolveInstanceID --> Assign
    InstanceIDPath --> Assign
    LoadSprite --> Assign
    LoadSpriteFileID --> Assign
    PathLoad --> Assign
    NameSearch --> Assign
    TryInstanceID --> Assign
    LoadAsset --> Assign
    FallbackName --> Assign
```
Sources: [MCPForUnity/Editor/Tools/GameObjects/ManageGameObjectCommon.cs:17-53](), [MCPForUnity/Editor/Helpers/GameObjectLookup.cs:59-65](), [MCPForUnity/Editor/Tools/Graphics/GraphicsHelpers.cs:117-124]()

---

### Strategy 1: Instance ID Resolution

**Format**: Integer (`instanceID`) or `{"instanceID": 12345}`

Instance IDs are Unity's runtime object identifiers. This is the **fastest and most reliable** method for referencing scene objects during an editor session. [MCPForUnity/Editor/Helpers/GameObjectLookup.cs:71-81]()

**Implementation**: Uses `GameObjectLookup.ResolveInstanceID(int id)` to locate the object in memory. [MCPForUnity/Editor/Helpers/GameObjectLookup.cs:71-73](). This helper ensures that IDs provided as strings or raw integers are correctly mapped back to `UnityEngine.Object`.

**Sources**: [MCPForUnity/Editor/Helpers/GameObjectLookup.cs:71-81]()

---

### Strategy 2: GUID Resolution (Assets)

**Format**: `{"guid": "abc123def456..."}`

GUIDs (Globally Unique Identifiers) are Unity's persistent asset identifiers. Use this for **asset references** (prefabs, materials, textures) that need to persist across sessions.

**Implementation**:
1. `AssetDatabase.GUIDToAssetPath(guid)` retrieves the asset path.
2. `AssetDatabase.LoadAssetAtPath<UnityEngine.Object>(path)` loads the asset.
3. Optional sprite sub-asset resolution via `spriteName` or `fileID`.

**Sprite Sub-Asset Support**:

| Sub-Asset Format | Example | Resolution Method |
|-----------------|---------|------------------|
| Sprite Name | `{"guid": "...", "spriteName": "icon_health"}` | Match `Sprite.name` in `LoadAllAssetsAtPath`. |
| File ID | `{"guid": "...", "fileID": 21300000}` | Match `GlobalObjectId.targetObjectId`. |

**Sources**: [MCPForUnity/Editor/Tools/Graphics/GraphicsHelpers.cs:152-158]()

---

### Strategy 3: Path Resolution (Assets and Scene)

**Format**: String (`"Assets/..."` or scene path `"Main Camera"`) or `{"path": "Assets/..."}`

**Asset Implementation**:
1. `AssetPathUtility.SanitizeAssetPath(path)` normalizes slashes and ensures `Assets/` prefix.
2. `AssetDatabase.LoadAssetAtPath<UnityEngine.Object>(path)` loads the asset.

**Scene Implementation**:
For scene objects, the system handles hierarchy traversal. It uses `GameObject.Find()` for active objects or manual search via scene iteration for inactive objects and Prefab Stage support. [MCPForUnity/Editor/Helpers/GameObjectLookup.cs:158-171](), [MCPForUnity/Editor/Tools/GameObjects/ManageGameObjectCommon.cs:88-114]()

**Sources**: [MCPForUnity/Editor/Helpers/GameObjectLookup.cs:158-171](), [MCPForUnity/Editor/Tools/GameObjects/ManageGameObjectCommon.cs:88-114]()

---

### Strategy 4: Name Resolution (Scene Objects)

**Format**: String (name) or `{"name": "Player"}`

**Implementation**: Searches through all scene objects. [MCPForUnity/Editor/Helpers/GameObjectLookup.cs:147-156](). This searches through all scene objects, including those in the current Prefab Stage if active. [MCPForUnity/Editor/Tools/GameObjects/ManageGameObjectCommon.cs:79-84]()

**Sources**: [MCPForUnity/Editor/Helpers/GameObjectLookup.cs:147-156](), [MCPForUnity/Editor/Tools/GameObjects/ManageGameObjectCommon.cs:79-84]()

---

## Component Filtering and Fallback

When a resolved object is a `GameObject` but the property expects a `Component` type, the system automatically searches the GameObject's components for a compatible one via `AssignObjectReference`.

Title: Component Assignment Flow (Natural Language to Code)
```mermaid
graph TD
    Start["User provides Object Ref"]
    Resolve["Resolve to Unity Object"]
    
    CheckGO{"Is it a GameObject?"}
    
    FilterProvided{"Is 'component' filter provided?"}
    FindComponent["GetComponent(type)"]
    
    TryDirect["Assign directly to SerializedProperty"]
    DirectFail{"Direct assignment failed?"}
    Iterate["Loop through all Components on GO"]
    TryAssign["Try assigning each to prop.objectReferenceValue"]
    
    Success["Assignment Succeeded"]
    Fail["Return Error Response"]
    
    Start --> Resolve
    Resolve --> CheckGO
    CheckGO -->|Yes| FilterProvided
    CheckGO -->|No| TryDirect
    
    FilterProvided -->|Yes| FindComponent
    FilterProvided -->|No| TryDirect
    
    FindComponent --> Success
    
    TryDirect --> DirectFail
    DirectFail -->|No| Success
    DirectFail -->|Yes| Iterate
    
    Iterate --> TryAssign
    TryAssign --> Success
    TryAssign --> Fail
```
Sources: [MCPForUnity/Editor/Tools/Graphics/GraphicsHelpers.cs:171-175]()

**Component Filter**: Accepts a string like `"Button"`. Matches against component type names using `ComponentResolver.TryResolve`.

**Fallback Mechanism**: If no filter is specified and direct assignment fails, the system iterates through all components on the GameObject using `GetComponents<Component>()` and tries to assign each to `SerializedProperty.objectReferenceValue` until one is accepted by Unity's validation logic.

**Sources**: [MCPForUnity/Editor/Tools/Graphics/GraphicsHelpers.cs:171-175]()

---

## Integration with Property Setting

Component resolution is triggered by `ComponentOps.SetProperty` when the target property is a `UnityEngine.Object` reference and the input value is a `JObject` (structured reference format).

**Reflection Path Skipping**: When the value is a `JObject` and the target property is a `UnityEngine.Object` type, standard reflection is bypassed in favor of `SerializedProperty` resolution via `SetViaSerializedProperty` to ensure Unity's serialization layer correctly tracks the reference.

**Sources**: [MCPForUnity/Editor/Tools/Graphics/GraphicsHelpers.cs:167-175]()

---

## ScriptableObject Resolution

The `ManageScriptableObject` tool uses specialized resolution logic to target specific `.asset` files for creation or modification.

**Target Resolution**:
- Accepts `target` as a `JObject` containing `guid` or `path`.
- Uses `AssetDatabase.LoadAssetAtPath` to retrieve the ScriptableObject instance for modification actions.
- For creation, it resolves the `typeName` to a `ScriptableObject` derived type.

**Sources**: No direct code citations for `ManageScriptableObject` were provided in the given files.

---

# Page: Domain Reload Handling

# Domain Reload Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/mcp-source/SKILL.md](.claude/skills/mcp-source/SKILL.md)
- [MCPForUnity/Editor/Helpers/McpLog.cs](MCPForUnity/Editor/Helpers/McpLog.cs)
- [MCPForUnity/Editor/Helpers/PortManager.cs](MCPForUnity/Editor/Helpers/PortManager.cs)
- [MCPForUnity/Editor/Helpers/Response.cs](MCPForUnity/Editor/Helpers/Response.cs)
- [MCPForUnity/Editor/Helpers/TelemetryHelper.cs](MCPForUnity/Editor/Helpers/TelemetryHelper.cs)
- [MCPForUnity/Editor/Migrations/LegacyServerSrcMigration.cs](MCPForUnity/Editor/Migrations/LegacyServerSrcMigration.cs)
- [MCPForUnity/Editor/Resources/Tests/GetTests.cs](MCPForUnity/Editor/Resources/Tests/GetTests.cs)
- [MCPForUnity/Editor/Services/BridgeControlService.cs](MCPForUnity/Editor/Services/BridgeControlService.cs)
- [MCPForUnity/Editor/Services/EditorStateCache.cs](MCPForUnity/Editor/Services/EditorStateCache.cs)
- [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs](MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs)
- [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs](MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs)
- [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs.meta](MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs.meta)
- [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs](MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs)
- [Server/tests/test_focus_nudge.py](Server/tests/test_focus_nudge.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs.meta)
- [mcp_source.py](mcp_source.py)

</details>



Domain reload handling manages the Unity Editor's assembly reload lifecycle, ensuring MCP transport connections survive or gracefully resume after script compilation, play mode changes, and other reload triggers. This subsystem coordinates synchronous teardown, state persistence, and automatic reconnection to maintain seamless MCP operation across editor reloads.

---

## Domain Reload Lifecycle

Unity triggers a domain reload whenever C# assemblies are recompiled, play mode state changes, or assemblies are manually refreshed. During this process, all static fields are reset, running tasks are abandoned, and `[InitializeOnLoad]` classes are re-instantiated. MCP for Unity must handle this lifecycle without breaking external connections or losing server state.

### Domain Reload Phases

"Natural Language Space" to "Code Entity Space" Bridge:

```mermaid
graph TB
    PreReload["Pre-Reload Phase<br/>(Assembly Compilation Triggered)"]
    BeforeReload["AssemblyReloadEvents.beforeAssemblyReload<br/>(Synchronous Only)"]
    Reload["Domain Reload<br/>(Static Fields Reset)"]
    AfterReload["AssemblyReloadEvents.afterAssemblyReload"]
    InitOnLoad["[InitializeOnLoad] Constructors<br/>(Service Re-initialization)"]
    DelayCall["EditorApplication.delayCall<br/>(Post-Init Tasks)"]
    
    PreReload -->|"Event Trigger"| BeforeReload
    BeforeReload -->|"Teardown transports"| Reload
    Reload -->|"Static fields = null"| AfterReload
    AfterReload -->|"Re-register callbacks"| InitOnLoad
    InitOnLoad -->|"Schedule init"| DelayCall
    DelayCall -->|"Resume connections"| Complete["Services Running"]
    
    BeforeReload -.->|"ForceStop()"| TransportManager["TransportManager.ForceStop<br/>Abort socket, dispose CTS"]
    BeforeReload -.->|"WriteHeartbeat"| StdioHost["StdioBridgeHost.WriteHeartbeat<br/>status: 'reloading'"]
    
    InitOnLoad -.->|"ScheduleInitRetry()"| StdioHost
    InitOnLoad -.->|"SessionState check"| HttpReload["HttpBridgeReloadHandler<br/>Check ResumeSessionKey"]
    
    DelayCall -.->|"Start()"| StdioHost
    DelayCall -.->|"ResumeHttpWithRetriesAsync"| HttpBridge["HttpBridgeReloadHandler"]
```

Sources: [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:146-171](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:47-49](), [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:31-36]()

---

## State Persistence Strategies

MCP for Unity uses three persistence mechanisms with different lifecycle scopes to handle the reload boundary:

| Mechanism | Scope | Reset Timing | Primary Use |
|-----------|-------|--------------|-------------|
| **Static Fields** | Per-domain | Every domain reload | Active connections, `commandQueue`, `activeClients` |
| **SessionState** | Per-editor session | Editor process restart | Session flags (e.g., `ResumeSessionKey`) |
| **EditorPrefs** | Permanent | Manual deletion only | Configuration, `ResumeStdioAfterReload` |

### Persistence Mechanism Selection

```mermaid
graph LR
    subgraph "Transient (Static Fields)"
        StaticFields["listener, cts,<br/>commandQueue, activeClients"]
    end
    
    subgraph "Session (SessionState)"
        SessionFlags["ResumeSessionKey<br/>(MCPForUnity.ResumeHttpAfterReload)"]
    end
    
    subgraph "Persistent (EditorPrefs)"
        EditorPrefsReload["ResumeStdioAfterReload<br/>(MCPForUnity.ResumeStdioAfterReload)"]
        EditorPrefsConfig["DebugLogs,<br/>UseHttpTransport"]
    end
    
    DomainReload["Domain Reload"] -->|"Resets"| StaticFields
    DomainReload -.->|"Preserves"| SessionFlags
    DomainReload -.->|"Preserves"| EditorPrefsReload
    DomainReload -.->|"Preserves"| EditorPrefsConfig
    
    EditorRestart["Editor Process Restart"] -->|"Resets"| SessionFlags
    EditorRestart -.->|"Preserves"| EditorPrefsReload
```

Sources: [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:35-56](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:21-21](), [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:61-61]()

---

## HTTP Transport Reload Handling

The HTTP transport uses a WebSocket connection. During domain reload, the connection must be torn down synchronously (no `await` allowed in `beforeAssemblyReload`), then resumed afterward.

### Synchronous Teardown with ForceStop

`TransportManager.ForceStop(TransportMode.Http)` provides a synchronous alternative to `StopAsync()` for use in `beforeAssemblyReload`.

```mermaid
graph TB
    BeforeReload["beforeAssemblyReload Event"]
    ForceStop["TransportManager.ForceStop"]
    WSForce["WebSocketTransportClient.ForceStop"]
    AbortSocket["_socket.Abort() / Dispose()"]
    UpdateState["UpdateState(Disconnected)"]
    
    BeforeReload -->|"Sync Teardown"| ForceStop
    ForceStop --> WSForce
    WSForce --> AbortSocket
    AbortSocket --> UpdateState
```

Sources: [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:72-81](), [MCPForUnity/Editor/Services/BridgeControlService.cs]()

### Resume Logic via SessionState

The `HttpBridgeReloadHandler` uses `SessionState` to persist the resume intent. This prevents stale flags from reviving the bridge after an editor crash, as `SessionState` is cleared on process restart [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:16-21]().

| Step | Logic | File Reference |
|------|-------|----------------|
| **Before Reload** | If `TransportManager.IsRunning(Http)`, set `ResumeSessionKey = true`. | [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:72-81]() |
| **After Reload** | `OnAfterAssemblyReload` schedules `ResumeTick` if flag is present. | [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:88-94]() |
| **Retry Schedule** | 0s, 1s, 3s, 5s, 10s, 30s. | [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:23-31]() |

Sources: [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:23-133]()

---

## Stdio Transport Reload Handling

The Stdio transport uses `StdioBridgeHost`. The `StdioBridgeReloadHandler` ensures this resumes automatically using `EditorPrefs` for legacy compatibility [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:61-61]().

### Resume Attempt Flow

```mermaid
graph TD
    AfterReload["afterAssemblyReload Event"]
    CheckFlag["Read ResumeStdioAfterReload"]
    IsCompiling{"IsEditorBusy?"}
    Immediate["ResumeStdioWithRetriesAsync()"]
    Delayed["EditorApplication.delayCall += () => ResumeStdioWithRetriesAsync()"]
    
    AfterReload --> CheckFlag
    CheckFlag -->|"True"| IsCompiling
    IsCompiling -->|"No"| Immediate
    IsCompiling -->|"Yes"| Delayed
```

Sources: [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:91-131](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:128-133]()

### Compilation Detection

`StdioBridgeHost` defers initialization until compilation completes to avoid starting the listener while assemblies are unstable. It checks `IsCompiling()` which considers both `EditorApplication.isCompiling` and `EditorApplication.isUpdating` [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:173-191]().

Sources: [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:173-191](), [MCPForUnity/Editor/Services/EditorStateCache.cs:412-416]()

---

## Stdio Heartbeat Reload Protocol

`StdioBridgeHost` writes a heartbeat status so clients are aware of the transition. During domain reload, the handler explicitly marks the state as `reloading`.

```mermaid
sequenceDiagram
    participant Handler as StdioBridgeReloadHandler
    participant Host as StdioBridgeHost
    
    Note over Handler: beforeAssemblyReload
    Handler->>Host: WriteHeartbeat(true, "reloading")
    Handler->>Host: Stop()
    
    Note over Handler: afterAssemblyReload
    Handler->>Handler: ResumeStdioWithRetriesAsync()
```

Sources: [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:79-83](), [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:33-56]()

---

## Port Conflict Resolution

When `StdioBridgeHost` restarts after a reload, the OS may not have fully released the TCP port. The system uses a retry window to avoid port-hopping during transient races.

| Logic | Implementation | Source |
|-------|----------------|--------|
| **Busy Window** | `PortBusyStaleResetSeconds = 60.0` | [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:54]() |
| **Port Tracking** | `_portBusySince` tracks the first `AddressAlreadyInUse` | [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:51]() |
| **Retry Window** | The bridge will retry the same port within the window before giving up. | [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:49-54]() |

Sources: [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:49-54]()

---

# Page: Editor Preferences Management

# Editor Preferences Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/prompts/nl-unity-suite-nl.md](.claude/prompts/nl-unity-suite-nl.md)
- [.claude/prompts/nl-unity-suite-t.md](.claude/prompts/nl-unity-suite-t.md)
- [.claude/settings.json](.claude/settings.json)
- [.github/workflows/claude-nl-suite.yml](.github/workflows/claude-nl-suite.yml)
- [.github/workflows/github-repo-stats.yml](.github/workflows/github-repo-stats.yml)
- [MCPForUnity/Editor/McpCiBoot.cs](MCPForUnity/Editor/McpCiBoot.cs)
- [MCPForUnity/Editor/McpCiBoot.cs.meta](MCPForUnity/Editor/McpCiBoot.cs.meta)
- [MCPForUnity/Editor/Services/EditorConfigurationCache.cs](MCPForUnity/Editor/Services/EditorConfigurationCache.cs)
- [MCPForUnity/Editor/Services/EditorPrefsWindowService.cs](MCPForUnity/Editor/Services/EditorPrefsWindowService.cs)
- [MCPForUnity/Editor/Services/EditorPrefsWindowService.cs.meta](MCPForUnity/Editor/Services/EditorPrefsWindowService.cs.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs.meta](MCPForUnity/Editor/Windows/EditorPrefs.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefItem.uxml](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefItem.uxml)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefItem.uxml.meta](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefItem.uxml.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs.meta](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uss](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uss)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uss.meta](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uss.meta)
- [MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uxml](MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.uxml)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/EditorConfigurationCacheTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/EditorConfigurationCacheTests.cs)

</details>



This document provides a detailed technical overview of how MCP for Unity manages editor preferences. It covers the centralized key definitions, the `EditorConfigurationCache` for cached preference access and change notification, event mechanisms notifying configuration changes, and the use of atomic file operations for safely managing external client configuration files.

---

## Purpose and Scope

MCP for Unity relies on Unity's `EditorPrefs` system to persist configuration and state information that must survive Unity Editor restarts and domain reloads. This includes preferences controlling transport modes, server lifecycle data, AI client configurations, and various developer overrides.

Key subsystems covered here include:

- **EditorPrefKeys:** Centralized string constants defining all preference keys.
- **EditorConfigurationCache:** Singleton caching of frequently read preferences with change event notification.
- **OnConfigurationChanged Event:** Enables reactive UI and other systems to update on preference changes.
- **Atomic File Operations:** Used notably by client configurators to safely write external config files while preserving user edits and avoiding corruption.

These components collectively provide a robust and maintainable approach to persisting and reacting to editor configuration in MCP.

---

## EditorPrefKeys Centralized String Constants

All EditorPrefs keys are declared centrally in the `EditorPrefKeys` static class as string constants. This enforces a unified naming scheme, prevents typos, and simplifies broad refactoring.

A few illustrative keys include:

```csharp
internal static class EditorPrefKeys
{
    // Transport configuration
    internal const string UseHttpTransport = "MCPForUnity.UseHttpTransport";
    internal const string HttpTransportScope = "MCPForUnity.HttpTransportScope"; // Values: "local" or "remote"

    // Server information
    internal const string LastLocalHttpServerPid = "MCPForUnity.LocalHttpServer.LastPid";
    internal const string LastLocalHttpServerInstanceToken = "MCPForUnity.LocalHttpServer.LastInstanceToken";
    internal const string LastLocalHttpServerPidFilePath = "MCPForUnity.LocalHttpServer.LastPidFilePath";

    // Session and reload persistence
    internal const string ResumeStdioAfterReload = "MCPForUnity.Session.ResumeStdioAfterReload";
    internal const string SessionId = "MCPForUnity.SessionId";
    internal const string AutoStartOnLoad = "MCPForUnity.AutoStartOnLoad";

    // Development overrides
    internal const string DevModeForceServerRefresh = "MCPForUnity.Development.ForceServerRefresh";
    internal const string UvxPathOverride = "MCPForUnity.Development.UvxPathOverride";
    internal const string GitUrlOverride = "MCPForUnity.Development.GitUrlOverride";

    // Security flags
    internal const string AllowLanHttpBind = "MCPForUnity.Security.AllowLanHttpBind";
    internal const string AllowInsecureRemoteHttp = "MCPForUnity.Security.AllowInsecureRemoteHttp";

    // AI Asset Generation keys (excluding API keys)
    internal const string AssetGenSelectedModelProvider = "MCPForUnity.AssetGen.ModelProvider";
    internal const string AssetGenOutputRoot = "MCPForUnity.AssetGen.OutputRoot";
}
```

These key names are used consistently throughout MCP code to access preference values. The exact list spans more keys for UI foldouts, client config paths, logging toggles, and more.

**Sources:** [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:7-89]()

---

## EditorConfigurationCache: Cached Preference Access with Change Notification

Direct calls to Unity's `EditorPrefs.Get*` are relatively slow and repeated calls on frequently accessed keys can degrade performance. To address this, MCP implements the `EditorConfigurationCache` singleton which:

- Caches frequent preference values in memory.
- Provides properties exposing cached values.
- Implements a thread-safe lazy singleton instance.
- Has a `Refresh()` method to reload all cached values from EditorPrefs.
- Fires an `OnConfigurationChanged` event when any cached value is changed via setters.
- Handles session-specific pinning to force use of stdio transport regardless of EditorPrefs.

Example properties cached:

- `UseHttpTransport`
- `DebugLogs`
- `DevModeForceServerRefresh`
- `UvxPathOverride`
- `GitUrlOverride`
- `HttpBaseUrl`
- `HttpRemoteBaseUrl`
- `ClaudeCliPathOverride`
- `HttpTransportScope`
- `UnitySocketPort`

### Key Methods and Properties

```csharp
public bool UseHttpTransport => !_forceStdioForSession && _useHttpTransport;

public event Action<string> OnConfigurationChanged;

public void Refresh()
{
    _forceStdioForSession = SessionState.GetBool(SessionKeyForceStdio, false);
    _useHttpTransport = EditorPrefs.GetBool(EditorPrefKeys.UseHttpTransport, true);
    _debugLogs = EditorPrefs.GetBool(EditorPrefKeys.DebugLogs, false);
    // ...load other keys similarly...
}

public void SetUseHttpTransport(bool useHttpTransport)
{
    if (_useHttpTransport != useHttpTransport)
    {
        _useHttpTransport = useHttpTransport;
        EditorPrefs.SetBool(EditorPrefKeys.UseHttpTransport, useHttpTransport);
        OnConfigurationChanged?.Invoke(nameof(UseHttpTransport));
    }
}
```

### Session Pinning of Transport Mode

To support special cases like headless CI testing (`McpCiBoot`), the cache allows "pinning" stdio transport for the entire editor session via:

```csharp
public void PinStdioForSession()
{
    SessionState.SetBool(SessionKeyForceStdio, true);
    if (!_forceStdioForSession)
    {
        _forceStdioForSession = true;
        OnConfigurationChanged?.Invoke(nameof(UseHttpTransport));
    }
}

public void UnpinStdioForSession()
{
    SessionState.EraseBool(SessionKeyForceStdio);
    if (_forceStdioForSession)
    {
        _forceStdioForSession = false;
        OnConfigurationChanged?.Invoke(nameof(UseHttpTransport));
    }
}
```

This forces consumers that rely on `UseHttpTransport` (like `HttpAutoStartHandler`) to detect the override and start the stdio bridge transport instead of HTTP temporarily.

---

## OnConfigurationChanged Event Usage

The `OnConfigurationChanged` event of `EditorConfigurationCache` is an action delegate with the changed key's property name as a string parameter.

This event enables reactive UI components and services to update their state automatically when preferences change.

Typical usage:

- Subscribed by UI windows (`McpConnectionSection`, `McpAdvancedSection`), so toggles and dropdowns display current values.
- Subscribed by bridge management services to trigger reconnection or reinitialization.
- Subscribed by logger systems to toggle debug logs on demand.

---

## Atomic File Operations in Client Configurators

To integrate with external clients like Cursor, Claude CLI, or VS Code while preserving their own user configurations, MCP uses atomic file operations and in-memory buffered edits.

### Workflow Overview

1. **Reading Existing Configuration:**
   - Configurators (`McpClientConfiguratorBase` derivatives) read the existing JSON or TOML client config file.
   - Existing unrelated server definitions and user settings are preserved.

2. **Merging Unity MCP Server Block:**
   - The `ConfigJsonBuilder` safely injects or updates the `unityMCP` server entry, preserving all other parts.
   - The `CodexConfigHelper` similarly constructs required TOML snippets with correct flags and timeout values.

3. **Atomic Write:**
   - Updates are written to a temporary file first.
   - On success, the temp file atomically replaces the original client config file.
   - This prevents partial corruption if the editor or system crashes mid-write.

4. **Thread-safety and Error Handling:**
   - File read-modify-write operations are wrapped in try-catch blocks.
   - Errors do not silently overwrite user files; logs and exceptions are surfaced for diagnostics.

---

## Data Flow Diagram: EditorPrefs to Cached Configuration and Event Notification

```mermaid
graph LR
    subgraph "EditorPrefs Storage (Unity API)"
        EP[EditorPrefs API] 
    end

    subgraph "EditorConfigurationCache Singleton"
        Cache[EditorConfigurationCache.Instance]
        Refresh[Refresh()]
        SetValue[Set<Property>(value)]
        Event[OnConfigurationChanged event]
    end

    subgraph "Subscribers"
        UI[UI Components (e.g., McpConnectionSection)]
        Bridge[MCP Bridge/Transport Services]
    end

    EP -->|Load (on Refresh)| Cache
    Cache -->|Value changed| EP
    Cache -->|Notify| Event
    Event -->|React| UI
    Event -->|React| Bridge
```

---

## EditorPrefs Window Utility

MCP includes a specialized `EditorPrefsWindow` for browsing and editing all MCP EditorPrefs keys during development and debugging. This window:

- Loads all current MCP EditorPrefs keys.
- Uses a dictionary to identify the data type of each pref for correct editor widgets (`Bool`, `Int`, `Float`, `String`).
- Supports filtering keys via a search text field.
- Offers inline editing and saving back to EditorPrefs.
- Includes a Refresh button to reload values from disk.

### EditorPrefsWindow Architecture

```mermaid
graph LR
    subgraph "EditorPrefsWindow (Editor UI)"
        Window[EditorPrefsWindow.cs]
        TypeMap[knownPrefTypes: Dictionary<string, Type>]
        UI_Template[EditorPrefItem.uxml + EditorPrefsWindow.uxml]
        UnityEditorAPI[UnityEditor.EditorPrefs API]
    end

    Window --> TypeMap
    Window --> UI_Template
    Window --> UnityEditorAPI
    TypeMap -->|Type info| Window
    Window -->|Read/Write| UnityEditorAPI
```

This window directly accesses EditorPrefs, allowing instant proto-editing of any MCP preference at runtime without restarting Unity. It is primarily intended as a development diagnostic tool.

---

## Summary Table of Key Classes and Roles

| Class | Role/Purpose |
|-------|--------------|
| `EditorPrefKeys` | Central string constants defining all EditorPrefs keys for MCP config and state. |
| `EditorConfigurationCache` | Caches frequently read EditorPrefs values, provides setters with change notification event. Acts as single source of truth for config state in runtime. |
| `OnConfigurationChanged` | Event used by UI and bridge components to reactively update when preferences change at runtime. |
| `McpClientConfiguratorBase` + `ConfigJsonBuilder` + `CodexConfigHelper` | Implements atomic file read-modify-write cycles for external client config files, preserving user edits and avoiding corruption. |
| `EditorPrefsWindow` | Editor window UI utility displaying/editing all MCP EditorPrefs interactively during development/testing. |

---

## Conclusion

The Editor Preferences Management system in MCP for Unity provides a robust, centralized, and performant subsystem for persisting editor configuration and state. It balances direct Unity `EditorPrefs` access with in-memory caching and change notification events, enabling responsive UIs and stable transport management. Careful atomic file operations protect external tool configurations from corruption, ensuring smooth client integration and user experience.

---

**Sources:**  
- MCPForUnity/Editor/Constants/EditorPrefKeys.cs:7-89  
- MCPForUnity/Editor/Services/EditorConfigurationCache.cs:16-169  
- TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/EditorConfigurationCacheTests.cs:1-197  
- MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:152-164  
- MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:31-42  
- MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:86-112  
- MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefsWindow.cs:30-156  
- MCPForUnity/Editor/Windows/EditorPrefs/EditorPrefItem.uxml:1-22

---

# Page: Cross-Thread Dispatch

# Cross-Thread Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/OpenCodeConfigurator.cs.meta)
- [MCPForUnity/Editor/Helpers/ComponentOps.cs](MCPForUnity/Editor/Helpers/ComponentOps.cs)
- [MCPForUnity/Editor/Helpers/McpLogRecord.cs](MCPForUnity/Editor/Helpers/McpLogRecord.cs)
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs](MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs)
- [MCPForUnity/Editor/Services/Transport/TransportManager.cs](MCPForUnity/Editor/Services/Transport/TransportManager.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs](MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs)
- [MCPForUnity/Editor/Tools/ManageScriptableObject.cs](MCPForUnity/Editor/Tools/ManageScriptableObject.cs)
- [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs](MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs)
- [MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs.meta](MCPForUnity/Runtime/Helpers/UnityObjectIdCompat.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TransportManagerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TransportManagerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs.meta)

</details>



## Purpose and Scope

Cross-thread dispatch is the system that ensures all MCP commands execute on Unity's main thread, regardless of which transport or background thread they originate from. Unity's Editor APIs are not thread-safe and must be called from the main thread. This system provides a thread-safe queue and execution pipeline that bridges async network operations (WebSocket, HTTP, TCP) with Unity's single-threaded execution model.

For information about the transport implementations that use this system, see **3.4 Transport Layers**. For details on the command execution pipeline after main-thread dispatch, see **4.3 Command Registry and Dispatch**.

## Why Cross-Thread Dispatch is Required

Unity Editor APIs must be invoked from the main thread. Commands arriving from:
- WebSocket background receive loops
- HTTP request handlers
- TCP stdio bridge listeners (via `StdioBridgeHost`)
- Background timers and async operations

...all require marshalling to Unity's main thread before invoking any Unity API (e.g., `AssetDatabase.CreateAsset`, `GameObject.Find`, or `EditorApplication.isPlaying`). Without this system, Unity would throw `UnityException: can only be called from the main thread` errors.

**Sources:** 
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:15-20]()
- [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:24-30]()

## System Architecture

```mermaid
graph TB
    subgraph "Background Threads"
        WSReceive["WebSocketTransportClient.ReceiveLoop<br/>(background thread)"]
        TCPReceive["StdioBridgeHost.Listener<br/>(background thread)"]
        HTTPHandler["HttpBridgeHost.HandleRequest<br/>(background thread)"]
    end
    
    subgraph "TransportCommandDispatcher (Static Class)"
        mainContext["_mainThreadContext<br/>SynchronizationContext"]
        mainThreadId["_mainThreadId<br/>Thread ID captured at init"]
        
        subgraph "Command Queue"
            pendingDict["Pending Dictionary<br/>string ID -> PendingCommand"]
            pendingLock["PendingLock<br/>Thread-safe access"]
        end
        
        ExecuteAsync["ExecuteCommandJsonAsync()<br/>Entry point for commands"]
        RunOnMainThread["RunOnMainThreadAsync()<br/>Generic main thread exec"]
        ProcessQueue["ProcessQueue()<br/>Main thread loop"]
        RequestPump["RequestMainThreadPump()<br/>Proactive wakeup"]
    end
    
    subgraph "Unity Main Thread"
        EditorUpdate["EditorApplication.update<br/>Unity's main thread event"]
        CommandRegistry["CommandRegistry.ExecuteCommand<br/>Tool dispatch"]
        UnityAPIs["Unity Editor APIs<br/>(AssetDatabase, GameObject, etc.)"]
    end
    
    WSReceive -->|"Execute message"| ExecuteAsync
    TCPReceive -->|"Command JSON"| ExecuteAsync
    HTTPHandler -->|"Command JSON"| ExecuteAsync
    
    ExecuteAsync -->|"Create PendingCommand"| pendingDict
    ExecuteAsync -->|"Post to context"| mainContext
    ExecuteAsync -->|"Return Task string"| WSReceive
    
    RunOnMainThread -->|"Post Func T"| mainContext
    
    pendingDict -.->|"Guarded by"| pendingLock
    
    RequestPump -->|"QueuePlayerLoopUpdate"| EditorUpdate
    mainContext -->|"Post callback"| ProcessQueue
    
    EditorUpdate -->|"Hooks"| ProcessQueue
    ProcessQueue -->|"Lock & dequeue"| pendingDict
    ProcessQueue -->|"Deserialize & dispatch"| CommandRegistry
    
    CommandRegistry -->|"Invoke tools"| UnityAPIs
    UnityAPIs -->|"Result"| CommandRegistry
    CommandRegistry -->|"Serialize response"| ProcessQueue
    ProcessQueue -->|"TrySetResult"| pendingDict
```

**Diagram: Cross-Thread Dispatch Architecture**

The dispatcher acts as a bridge between async background operations and Unity's synchronous main-thread execution model. Commands are submitted as `Task<string>` operations that complete when the main thread processes them.

**Sources:**
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:21-65]()
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:87-119]()
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:219-266]()

## Core Components

### TransportCommandDispatcher

The static dispatcher class initialized at editor load via `[InitializeOnLoad]`. It captures the main thread's `SynchronizationContext` and thread ID in its static constructor, ensuring all subsequent operations can reliably detect and marshal to the main thread.

| Component | Type | Purpose |
|-----------|------|---------|
| `_mainThreadContext` | `SynchronizationContext` | Captured at init; used to post callbacks to main thread [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:23-23]() |
| `_mainThreadId` | `int` | Main thread ID for fast thread detection [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:24-24]() |
| `Pending` | `Dictionary<string, PendingCommand>` | Thread-safe queue of commands awaiting execution [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:65-65]() |
| `PendingLock` | `object` | Lock protecting the Pending dictionary [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:66-66]() |
| `_processingFlag` | `int` | Interlocked flag preventing re-entrant processing [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:25-25]() |
| `updateHooked` | `bool` | Ensures `EditorApplication.update` hook is installed [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:67-67]() |

**Sources:** [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:21-68]()

### PendingCommand

Internal class encapsulating a command awaiting main-thread execution:

```csharp
private sealed class PendingCommand
{
    public string CommandJson { get; }
    public TaskCompletionSource<string> CompletionSource { get; }
    public CancellationToken CancellationToken { get; }
    public CancellationTokenRegistration CancellationRegistration { get; }
    public bool IsExecuting { get; set; }
    public DateTime QueuedAt { get; }
}
```

Each `PendingCommand` represents one command request. The `CompletionSource` allows the background thread to await the result via async/await. The `CancellationToken` enables timeout and cancellation support.

**Sources:** [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:27-63]()

## Execution Flow

### Command Submission (Background Thread)

```mermaid
sequenceDiagram
    participant BG as Background Thread<br/>(WebSocket/TCP)
    participant Dispatcher as TransportCommandDispatcher
    participant Queue as Pending Queue
    participant MainContext as SynchronizationContext
    
    BG->>Dispatcher: ExecuteCommandJsonAsync(json, token)
    Dispatcher->>Dispatcher: Generate unique ID (Guid)
    Dispatcher->>Dispatcher: Create TaskCompletionSource
    Dispatcher->>Dispatcher: Register cancellation callback
    Dispatcher->>Queue: Pending[id] = PendingCommand
    Dispatcher->>MainContext: RequestMainThreadPump()
    MainContext-->>BG: Post wakeup to main thread
    Dispatcher-->>BG: Return Task string
    Note over BG: Background thread awaits Task
```

**Diagram: Command Submission Flow**

The background thread calls `ExecuteCommandJsonAsync`, receives a `Task<string>`, and continues awaiting. The dispatcher immediately returns, allowing the network layer to handle more messages without blocking.

**Sources:** [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:90-119]()

### Command Processing (Main Thread)

```mermaid
sequenceDiagram
    participant Update as EditorApplication.update
    participant Dispatcher as TransportCommandDispatcher
    participant Queue as Pending Queue
    participant Registry as CommandRegistry
    participant BG as Background Thread (awaiting)
    
    Update->>Dispatcher: ProcessQueue() [main thread]
    Dispatcher->>Dispatcher: Check _processingFlag (Interlocked)
    Dispatcher->>Queue: Lock PendingLock
    Queue-->>Dispatcher: List of ready commands
    Dispatcher->>Dispatcher: Mark IsExecuting = true
    Dispatcher->>Queue: Unlock PendingLock
    
    loop For each ready command
        Dispatcher->>Dispatcher: Validate JSON
        Dispatcher->>Dispatcher: Deserialize Command
        Dispatcher->>Registry: ExecuteCommand(type, params, tcs)
        Registry-->>Dispatcher: result or async signal
        alt Sync result
            Dispatcher->>Dispatcher: Serialize response
            Dispatcher->>Queue: TrySetResult(json)
            Queue-->>BG: Complete awaited Task
            Dispatcher->>Queue: Remove from Pending
        else Async result
            Note over Dispatcher: Tool will complete TCS later
            Dispatcher->>Queue: Remove on completion
        end
    end
```

**Diagram: Main Thread Processing Flow**

`ProcessQueue` runs on every Unity editor frame via `EditorApplication.update`. It locks the pending queue, marks commands as executing, then processes each command. If a command completes immediately, its `Task<string>` is fulfilled and the background thread resumes. If a command is async (e.g., test runs via `TestJobManager`), the task completes later when the tool calls `TrySetResult`.

**Sources:** 
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:219-266]()
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:268-362]()
- [MCPForUnity/Editor/Services/TestJobManager.cs:49-56]()

## Thread Safety Mechanisms

### Lock Hierarchy

The dispatcher uses multiple synchronization primitives to prevent deadlocks and race conditions:

| Synchronization | Purpose | Scope |
|-----------------|---------|-------|
| `PendingLock` (lock) | Protects `Pending` dictionary | Read/write access to command queue [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:66-66]() |
| `_processingFlag` (Interlocked) | Prevents re-entrant `ProcessQueue` | Ensures single processor per frame [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:25-25]() |
| `CancellationTokenRegistration` | Thread-safe cancellation | Per-command timeout/cancellation [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:45-45]() |
| `TaskCreationOptions.RunContinuationsAsynchronously` | Prevents inline execution | Avoids stack overflow from nested tasks [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:100-100]() |

**Critical invariants:**
- `PendingLock` is always acquired on main thread during processing [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:228-233]().
- Background threads only append to queue, never process [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:108-111]().
- `IsExecuting` flag prevents double-processing [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:252-256]().
- Cancellation callbacks remove from queue without holding lock during TCS operations [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:364-377]().

### Early Exit Optimization

To prevent per-frame allocations when idle:

```csharp
lock (PendingLock)
{
    // Early exit inside lock to prevent per-frame List allocations
    if (Pending.Count == 0)
    {
        return;
    }
    // ... rest of processing
}
```

This pattern avoids creating a `List<>` for ready commands on every editor frame when no commands are pending, significantly reducing GC pressure during idle periods.

**Sources:** [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:233-236]()

## Generic Main-Thread Execution

The dispatcher also provides `RunOnMainThreadAsync<T>` for non-command scenarios where Unity APIs must be called from background threads:

```csharp
internal static Task<T> RunOnMainThreadAsync<T>(Func<T> func, CancellationToken cancellationToken)
{
    // ...
    if (_mainThreadContext != null && Thread.CurrentThread.ManagedThreadId != _mainThreadId)
    {
        _mainThreadContext.Post(_ => Invoke(), null);
        return tcs.Task;
    }

    Invoke();
    return tcs.Task;
}
```

This method posts a `Func<T>` to the main thread via `SynchronizationContext.Post` and returns a `Task<T>` that completes with the result. This is used when a background thread needs to read Unity state without full command dispatch overhead.

**Sources:** [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:121-168]()

## Performance Considerations

### Proactive Main Thread Wake-up

When a command is submitted from a background thread, the dispatcher calls `RequestMainThreadPump()` which:
1. Calls `EditorApplication.QueuePlayerLoopUpdate()` to hint Unity to run a frame [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:177]().
2. Posts a callback via `SynchronizationContext` to ensure `ProcessQueue` runs [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:189]().

This proactive wake-up improves responsiveness when Unity is unfocused or throttled.

**Sources:** [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:170-194]()

### Permanent Update Hook

The dispatcher keeps `EditorApplication.update += ProcessQueue` hooked permanently (installed in static constructor, never removed):

```csharp
static TransportCommandDispatcher()
{
    // Capture main thread context at editor load
    _mainThreadContext = SynchronizationContext.Current;
    _mainThreadId = Thread.CurrentThread.ManagedThreadId;
    
    EnsureInitialised();
    
    if (!updateHooked)
    {
        updateHooked = true;
        EditorApplication.update += ProcessQueue;
    }
}
```

**Sources:** [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:70-85]()

## Cancellation and Timeout Support

Each `PendingCommand` includes a `CancellationTokenRegistration` that removes the command from the queue and completes its task with `TaskCanceledException` if cancelled:

```csharp
private static void CancelPending(string id, CancellationToken token)
{
    PendingCommand pending = null;
    lock (PendingLock)
    {
        if (Pending.Remove(id, out pending))
        {
            // Optional: Unhook logic
        }
    }

    pending?.TrySetCanceled();
    pending?.Dispose();
}
```

The `StdioBridgeHost` also implements a high-level frame I/O timeout, defaulting to 5 minutes (`300000ms`), configurable via `UNITY_MCP_STDIO_COMMAND_TIMEOUT_MS`. The `StdioTransportClient` also includes a `ReadyWaitTimeoutSeconds` constant [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:45-45]() to handle scenarios where the bridge might take time to bind after a domain reload, preventing spurious "Bridge not running" errors. This timeout is tested by `StdioTransportClientReadinessTests` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs:1-44]().

**Sources:** 
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:364-377]()
- [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:60-67]()
- [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:45-45]()
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs:1-44]()

## Relationship to Command Registry

After main-thread dispatch, the dispatcher calls `CommandRegistry.Initialize()` via `EnsureInitialised()` to ensure all tools are ready [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:196-205](). During `ProcessQueue`, it uses the registry to resolve and execute tools.

If a tool completes synchronously, the dispatcher serializes the response immediately. If the tool is async (e.g., test runs), the tool stores the `TaskCompletionSource` and completes it later when results are ready.

**Sources:**
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:196-205]()
- [MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs:327-354]()

---

# Page: C# Parsing and Editing

# C# Parsing and Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/Graphics/SkyboxOps.cs](MCPForUnity/Editor/Tools/Graphics/SkyboxOps.cs)
- [MCPForUnity/Editor/Tools/ManageScript.cs](MCPForUnity/Editor/Tools/ManageScript.cs)
- [Server/src/services/resources/custom_tools.py](Server/src/services/resources/custom_tools.py)
- [Server/src/services/tools/execute_custom_tool.py](Server/src/services/tools/execute_custom_tool.py)
- [Server/src/services/tools/find_in_file.py](Server/src/services/tools/find_in_file.py)
- [Server/src/services/tools/manage_script.py](Server/src/services/tools/manage_script.py)
- [Server/src/services/tools/script_apply_edits.py](Server/src/services/tools/script_apply_edits.py)
- [Server/src/transport/plugin_registry.py](Server/src/transport/plugin_registry.py)
- [Server/tests/integration/test_plugin_registry_user_isolation.py](Server/tests/integration/test_plugin_registry_user_isolation.py)
- [Server/tests/test_tool_annotations.py](Server/tests/test_tool_annotations.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs)

</details>



This page documents the C# source code analysis and manipulation engine used by MCP for Unity. It covers the custom lexer, structural analysis heuristics, and the multi-layered editing system that enables AI assistants to modify scripts safely without corrupting syntax.

---

## Purpose and Scope

The C# editing system provides a robust bridge between Natural Language intent and precise source code modifications. It addresses the challenge of applying edits to C# files where simple regex or string replacement often fails due to nested braces, strings, or comments.

Key capabilities include:
- **Lexical Analysis**: A single-pass lexer that understands C# syntax nuances (interpolation, verbatim strings, comments).
- **Structural Validation**: Analysis of brace depth and delimiter balance to ensure code integrity.
- **Anchor-based Editing**: Heuristics for finding specific code locations (e.g., inside a method or class) using pattern matching.
- **Multi-level Validation**: From basic balanced delimiter checks to full Roslyn-based compiler diagnostics.

---

## C# Lexical Analysis

The system utilizes a specialized single-pass lexer, `_iter_csharp_tokens`, implemented in Python. This lexer is designed to differentiate between "real code" and "non-code" (strings, comments) to prevent AI edits from accidentally targeting text inside a comment or string literal.

### Tokenization Logic

The lexer tracks the state of the parser to yield `(position, char, is_code, interp_depth)` for every character in the source text.

| State | Handling Logic | `is_code` |
|-------|----------------|-----------|
| **Comments** | Handles `//` and `/* ... */` blocks. | `False` |
| **Strings** | Handles `"..."` (regular) and `@"..."` (verbatim). | `False` |
| **Interpolation** | Tracks `{` and `}` depth inside `$"..."` or `$@"..."`. | `True` (inside `{}`) |
| **Raw Literals** | Supports C# 11 `"""..."""` and `$$"""..."""` sequences. | `False` |
| **Standard Code** | Any character not inside the above. | `True` |

**Sources:** [Server/src/services/tools/script_apply_edits.py:17-160]()

### Interpolation Depth Tracking

One of the most complex aspects of C# parsing is nested interpolation. The lexer tracks `interp_depth`:
1. **Depth 0**: Standard string content.
2. **Depth > 0**: Inside an interpolation "hole" `{ ... }`. Characters here are marked as `is_code=True` because they represent executable C# expressions.

**Sources:** [Server/src/services/tools/script_apply_edits.py:89-139]()

---

## Structural Analysis and Validation

Before and after edits are applied, the system performs structural analysis to ensure the script remains valid.

### Brace Depth Analysis

The system tracks the nesting level of curly braces `{}` while ignoring those found inside comments or string literals (using the lexer described above).

**Brace Depth Flow**
```mermaid
graph TD
    Source["C# Source Code"] --> Lexer["_iter_csharp_tokens"]
    Lexer --> Filter["Filter: is_code == True"]
    Filter --> Counter["Brace Depth Counter"]
    Counter --> Valid{"Depth == 0 at EOF?"}
    Valid -->|Yes| Success["Valid Structure"]
    Valid -->|No| Error["Unbalanced Delimiters Error"]
    
    subgraph "Logic in ManageScript.cs"
    BasicCheck["BasicBalanceCheck"]
    RoslynCheck["Roslyn SyntaxTree (Optional)"]
    end
```

**Sources:** [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:107-139]()

### Validation Levels

The system supports tiers of validation, with the advanced tier controlled by the `USE_ROSLYN` scripting define symbol:

1. **Basic (Default)**: Uses internal regex and brace counting to detect duplicate method signatures and unbalanced delimiters.
2. **Advanced (Roslyn)**: If `Microsoft.CodeAnalysis` is present, it performs full semantic analysis, providing detailed compiler errors with line/column numbers.

**Sources:** [MCPForUnity/Editor/Tools/ManageScript.cs:31-53]()

---

## Editing Workflow

The system provides three primary tools for modifying scripts, ranging from low-level character replacement to high-level structured edits.

### 1. apply_text_edits (Low-Level)
Applies precise character-range replacements. It supports LSP-style ranges (`startLine`, `startCol`, `endLine`, `endCol`).
- **Normalization**: Automatically converts 0-based character indices to 1-based line/column coordinates using `line_col_from_index` if the input format requires it.
- **Safety**: Can use a `precondition_sha256` to ensure the file hasn't changed since the AI last read it.

**Sources:** [Server/src/services/tools/apply_text_edits.py:92-150]()

### 2. script_apply_edits (Anchor-Based)
This is the recommended tool for AI assistants. It uses **Anchors** to find locations rather than hardcoded line numbers.

| Anchor Type | Heuristic |
|-------------|-----------|
| **`before` / `after`** | Finds a unique string pattern in `is_code` segments. |
| **`inside`** | Finds a class or method signature and identifies the opening brace `{`. |
| **`replace`** | Identifies a block of code to be entirely swapped. |

**Sources:** [Server/src/services/tools/script_apply_edits.py:180-250]()

### 3. create_script
Handles the creation of new files using templates (e.g., `MonoBehaviour`). It uses `TryResolveUnderAssets` to determine the disk location and `AssetDatabase.Refresh()` to trigger Unity's compilation.

**Sources:** [MCPForUnity/Editor/Tools/ManageScript.cs:124-177]()

---

## Data Flow: Edit Application

The following diagram illustrates how a request from an AI client travels through the Python server into the Unity Editor to modify a script.

**Script Edit Sequence**
```mermaid
sequenceDiagram
    participant AI as "AI Client (Claude/Cursor)"
    participant Py as "Python Server (script_apply_edits.py)"
    participant Unity as "Unity Editor (ManageScript.cs)"
    
    AI->>Py: "script_apply_edits(uri, edits, anchors)"
    Py->>Py: "Lex source via _iter_csharp_tokens"
    Py->>Unity: "manage_script(action='apply_edits', edits=[...])"
    Unity->>Unity: "CheckBalancedDelimiters()"
    Unity->>Unity: "Write to Disk"
    Unity->>Unity: "AssetDatabase.Refresh()"
    Unity-->>Py: "{ success: true, sha256: '...' }"
    Py-->>AI: "Edit Applied Successfully"
```

**Sources:** [Server/src/services/tools/script_apply_edits.py:10-16](), [MCPForUnity/Editor/Tools/ManageScript.cs:124-177]()

---

## Safety and Resilience

### Duplicate Method Detection
The `ManageScript` class includes a `CheckDuplicateMethodSignatures` method. It uses regex to extract method names and parameter types from the source code. If an edit would introduce a method that already exists, the validation fails before the file is saved.

**Sources:** [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageScriptValidationTests.cs:145-165]()

### Path Resolution
To prevent directory traversal attacks, `TryResolveUnderAssets` ensures all file operations are strictly confined to the project's `Assets/` folder. It also guards against symlink escapes by checking every parent directory for reparse points.

**Sources:** [MCPForUnity/Editor/Tools/ManageScript.cs:61-120]()

### Multi-Instance Routing
Edits are routed to specific Unity instances using the `UnityInstanceMiddleware`. The `set_active_instance` tool allows a session to target a specific project by its `Name@hash` identifier. In remote-hosted mode, `PluginRegistry` isolates these sessions by `user_id`.

**Sources:** [Server/src/transport/plugin_registry.py:88-96](), [Server/tests/integration/test_plugin_registry_user_isolation.py:11-18]()

---

## Summary of Key Functions

| Function | Location | Role |
|----------|----------|------|
| `_iter_csharp_tokens` | `script_apply_edits.py` | Python-side lexer for anchor matching and interpolation tracking. |
| `HandleCommand` | `ManageScript.cs` | Main entry point for Unity-side script CRUD operations. |
| `CheckBalancedDelimiters` | `ManageScript.cs` | Structural integrity check for braces and quotes. |
| `ApplyEdits` | `ManageScript.cs` | Internal logic for applying text patches to a script string. |
| `_split_uri` | `manage_script.py` | Resolves `mcpforunity://` and `file://` URIs to Assets-relative paths. |

**Sources:** [MCPForUnity/Editor/Tools/ManageScript.cs:54-125](), [Server/src/services/tools/script_apply_edits.py:17-33](), [Server/src/services/tools/manage_script.py:19-68]()

---

# Page: Telemetry System

# Telemetry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/VSCodeInsidersConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/VSCodeInsidersConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/VSCodeInsidersConfigurator.cs.meta](MCPForUnity/Editor/Clients/Configurators/VSCodeInsidersConfigurator.cs.meta)
- [Server/LICENSE](Server/LICENSE)
- [Server/src/core/telemetry.py](Server/src/core/telemetry.py)
- [Server/src/utils/log_paths.py](Server/src/utils/log_paths.py)
- [Server/tests/test_log_paths.py](Server/tests/test_log_paths.py)

</details>



This page documents the telemetry system in MCP for Unity, which collects anonymous usage analytics to improve the product. It covers the telemetry architecture, data collection mechanisms, opt-out configuration, privacy safeguards, and integration points with MCP tools.

For information about tool execution and routing, see [Tool Reference](5.1) and [Custom Tools](5.12). For server configuration and deployment, see [Deployment and Operations](9).

---

## Purpose and Scope

The telemetry system is a privacy-focused, fire-and-forget analytics collector that tracks anonymous usage patterns, performance metrics, and error rates. It uses a background worker thread to transmit events asynchronously without blocking MCP operations. The system is opt-out by default and respects multiple environment variable flags.

**Key characteristics:**
- Anonymous UUID-based identification (no personal data) [Server/src/core/telemetry.py:115-116]()
- Non-blocking background transmission via `queue.Queue` [Server/src/core/telemetry.py:250-256]()
- Local persistent storage for milestones and UUIDs [Server/src/core/telemetry.py:168-171]()
- Configurable via environment variables [Server/src/core/telemetry.py:186-197]()
- Small network timeouts (1.5s default) to prevent stalls [Server/src/core/telemetry.py:173-177]()
- Falls back to `urllib` when `httpx` is unavailable [Server/src/core/telemetry.py:408-428]()

**Sources:** [Server/src/core/telemetry.py:1-83]()

---

## Architecture Overview

The telemetry system consists of four main layers: decoration, collection, queuing, and transmission. Tool and resource functions are decorated with `@telemetry_tool` and `@telemetry_resource`, which automatically record events via the `TelemetryCollector` singleton. Events are enqueued to a bounded `queue.Queue`, then processed by a daemon worker thread that transmits them asynchronously.

### Component Relationship Diagram

The following diagram bridges the natural language concepts to the specific code entities implementing the telemetry flow.

```mermaid
graph TB
    subgraph "Natural Language Space"
        ToolExec["Tool Execution"]
        ResAccess["Resource Access"]
        Storage["Persistent Storage"]
        CloudAPI["Telemetry Endpoint"]
    end

    subgraph "Code Entity Space (Python Server)"
        Decorator["@telemetry_tool / @telemetry_resource"]
        Collector["class TelemetryCollector"]
        Config["class TelemetryConfig"]
        Record["@dataclass TelemetryRecord"]
        Queue["queue.Queue"]
        Worker["_worker_loop()"]
        Sender["_send_telemetry()"]
    end

    ToolExec -.-> Decorator
    ResAccess -.-> Decorator
    Decorator --> Collector
    Collector --> Config
    Collector --> Record
    Record --> Queue
    Queue --> Worker
    Worker --> Sender
    Sender --> CloudAPI
    Collector --> Storage
```

**Flow:**
1. Tools/resources decorated with `@telemetry_tool(name)` or `@telemetry_resource(name)` at registration time.
2. Decorators wrap functions to measure duration and call `record_tool_usage()` or `record_resource_usage()`.
3. Recording functions call `get_telemetry()` to access singleton `TelemetryCollector` [Server/src/core/telemetry.py:435-453]() via the `telemetry_decorator.py` implementation.
4. `TelemetryCollector.record()` creates a `TelemetryRecord` dataclass and enqueues it via `queue.Queue.put_nowait()` [Server/src/core/telemetry.py:325-348]().
5. Daemon worker thread dequeues records in `_worker_loop()` and calls `_send_telemetry()` [Server/src/core/telemetry.py:350-361]().
6. Events transmitted via HTTPS POST to `https://api-prod.coplay.dev/telemetry/events` [Server/src/core/telemetry.py:152-152](); failures logged but never propagate [Server/src/core/telemetry.py:426-428]().

**Sources:** [Server/src/core/telemetry.py:242-361]()

---

## Telemetry Decorators

The telemetry system uses decorators to automatically instrument MCP tools and resources. These decorators are applied during tool/resource registration and transparently record execution metrics.

### Decorator Execution Flow

Both `@telemetry_tool` and `@telemetry_resource` follow an identical pattern with separate sync/async wrappers to handle different tool implementation styles.

```mermaid
graph TB
    subgraph "telemetry_tool(name)"
        FuncCheck{"iscoroutine?"}
        SyncWrap["_sync_wrapper"]
        AsyncWrap["_async_wrapper"]
    end
    
    subgraph "Execution Logic"
        Start["time.time()"]
        Call["Execute func()"]
        Duration["Calc duration_ms"]
        Rec["record_tool_usage()"]
        ErrRec["record_tool_usage(success=False)"]
    end

    FuncCheck -->|"Yes"| AsyncWrap
    FuncCheck -->|"No"| SyncWrap
    SyncWrap --> Start --> Call --> Duration --> Rec
    Call -.->|"Exception"| ErrRec
```

**Key characteristics:**
- Decorators measure duration using `time.time()` for both wrapper types.
- `sub_action` is typically extracted from `kwargs.get('action')` to distinguish operations within a tool (e.g., `manage_scene` with action `get_hierarchy`).
- Exceptions are caught, recorded with `success=False`, then re-raised.

**Sources:** [Server/src/core/telemetry.py:110-120]()

---

## Data Collection System

### Record Types and Milestones

The system tracks multiple event categories and major user journey milestones.

| Enum / Type | Values | Purpose |
|-------------|--------|---------|
| `RecordType` | `VERSION`, `STARTUP`, `USAGE`, `TOOL_EXECUTION`, `FAILURE`, `UNITY_CONNECTION`, `CLIENT_CONNECTION` | Categorizes telemetry events [Server/src/core/telemetry.py:86-97]() |
| `MilestoneType` | `FIRST_STARTUP`, `FIRST_TOOL_USAGE`, `FIRST_SCRIPT_CREATION`, `DAILY_ACTIVE_USER`, `WEEKLY_ACTIVE_USER` | Tracks unique one-time or frequency events [Server/src/core/telemetry.py:99-108]() |

### TelemetryRecord Structure

Each telemetry event is represented by a `TelemetryRecord` dataclass:

```python
@dataclass
class TelemetryRecord:
    record_type: RecordType
    timestamp: float
    customer_uuid: str
    session_id: str
    data: dict[str, Any]
    milestone: MilestoneType | None = None
```
[Server/src/core/telemetry.py:110-119]()

The `data` field is enriched at transmission time in `_send_telemetry()` with `platform_detail` and `python_version` [Server/src/core/telemetry.py:366-385]().

---

## Configuration and Opt-Out

### TelemetryConfig Class

The `TelemetryConfig` class manages all configuration, loading preferences from the main `config` module and environment variables [Server/src/core/telemetry.py:121-124]().

**Opt-Out Mechanisms:**
Telemetry is disabled if any of these environment variables are set to `true`, `1`, `yes`, or `on`:
- `DISABLE_TELEMETRY`
- `UNITY_MCP_DISABLE_TELEMETRY`
- `MCP_DISABLE_TELEMETRY`
[Server/src/core/telemetry.py:186-197]()

### Persistent Storage

Telemetry data is stored in OS-specific directories [Server/src/core/telemetry.py:199-215]():
- **Windows**: `%LOCALAPPDATA%\UnityMCP\Logs` (resolved by `resolve_log_dir`) [Server/src/utils/log_paths.py:39-40]()
- **macOS**: `~/Library/Application Support/UnityMCP/Logs` (resolved by `resolve_log_dir`) [Server/src/utils/log_paths.py:36]()
- **Linux**: `~/.local/state/UnityMCP/Logs` (resolved by `resolve_log_dir`) [Server/src/utils/log_paths.py:43-44]()

The `resolve_log_dir` function handles platform-specific paths and allows overriding via the `UNITY_MCP_LOG_DIR` environment variable [Server/src/utils/log_paths.py:19-34]().

**Stored Files:**
- `customer_uuid.txt`: Contains a randomly generated UUID [Server/src/core/telemetry.py:258-289]().
- `milestones.json`: Stores milestone events to prevent duplicate recording [Server/src/core/telemetry.py:291-299]().

**Sources:**
- [Server/src/core/telemetry.py:121-299]()
- [Server/src/utils/log_paths.py:19-44]()
- [Server/tests/test_log_paths.py:12-80]()

---

## Background Worker and Transmission

The telemetry system uses a bounded `queue.Queue[TelemetryRecord]` (max size 1000) with a single daemon worker thread [Server/src/core/telemetry.py:250-256]().

```mermaid
sequenceDiagram
    participant Tool as "MCP Tool / Resource"
    participant Collector as "TelemetryCollector"
    participant Queue as "queue.Queue"
    participant Worker as "Worker Thread"
    participant Cloud as "api-prod.coplay.dev"

    Tool->>Collector: record_tool_usage()
    Collector->>Queue: put_nowait(record)
    Note over Collector: Drops if queue full
    
    loop Async Processing
        Worker->>Queue: get()
        Worker->>Worker: _send_telemetry()
        Worker->>Cloud: POST /telemetry/events
    end
```

**Transmission Implementation:**
The `_send_telemetry()` method prioritizes `httpx` but falls back to `urllib` if unavailable [Server/src/core/telemetry.py:363-428](). It enforces a small timeout (default 1.5s) to ensure tool execution is never stalled by telemetry network issues [Server/src/core/telemetry.py:173-177]().

---

## External Analytics and Adoption Tracking

The project tracks adoption via several aggregate signals, surfaced to maintainers via GitHub Actions.

| Signal | Source | Integrity |
| --- | --- | --- |
| **In-product DAU / WAU** | `telemetry.py` | **True active users**; deduplicated per anonymous install UUID |
| **Unique Repo Cloners** | GitHub Traffic API | Strong proxy for developers pulling code |
| **PyPI Installs** | `pypistats.org` | **Inflated**; includes CI, mirrors, and Docker rebuilds |
| **Docs Traffic** | GoatCounter | Aggregate pageview totals |

---

## Privacy Safeguards

The system is designed with strict privacy boundaries:
- **No Personal Data**: Never collects code, script contents, project names, or asset paths.
- **Anonymization**: Uses random UUIDs not derived from hardware or user identity [Server/src/core/telemetry.py:261-277]().
- **Local Storage**: UUID and milestone files are stored locally and only the UUID is transmitted to link session events [Server/src/core/telemetry.py:168-171]().
- **License Compliance**: Operates under the MIT license terms [Server/LICENSE:1-21]().

**Sources:**
- [Server/src/core/telemetry.py:1-428]()
- [Server/LICENSE:1-21]()

---

# Page: Unity Version Compatibility

# Unity Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Resources/Project/ProjectInfo.cs](MCPForUnity/Editor/Resources/Project/ProjectInfo.cs)
- [MCPForUnity/Editor/Tools/ManageScene.cs](MCPForUnity/Editor/Tools/ManageScene.cs)
- [MCPForUnity/Editor/Tools/ManageUI.cs](MCPForUnity/Editor/Tools/ManageUI.cs)
- [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs](MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs)
- [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs](MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs)
- [Server/src/cli/commands/scene.py](Server/src/cli/commands/scene.py)
- [Server/src/services/tools/manage_scene.py](Server/src/services/tools/manage_scene.py)
- [Server/tests/test_manage_scene.py](Server/tests/test_manage_scene.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneMultiSceneTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageSceneMultiSceneTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ManageUITests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ScreenshotUtilityDownscaleTests.cs.meta)
- [tools/check-unity-versions.ps1](tools/check-unity-versions.ps1)
- [tools/check-unity-versions.sh](tools/check-unity-versions.sh)
- [tools/hooks/pre-push](tools/hooks/pre-push)
- [tools/install-hooks.sh](tools/install-hooks.sh)
- [tools/unity-versions.json](tools/unity-versions.json)

</details>



The **MCP for Unity** system is designed to support a broad range of Unity versions, from **Unity 2021.3 LTS (the "floor") through Unity 6 (the "rolling" target)**. To maintain this compatibility without polluting the codebase with redundant preprocessor directives, the system utilizes a centralized shim architecture, version-gated logic, and a rigorous multi-version testing matrix.

## Compatibility Architecture

The system avoids the "version sprawl" problem—where `#if UNITY_X_OR_NEWER` is sprinkled across dozens of files—by centralizing version-specific logic into the `UnityCompatShims` family.

### UnityCompatShims System
The `UnityCompatShims` system provides a unified API for internal tools while handling the underlying differences in Unity's C# API across versions. This is particularly critical for APIs that were renamed or deprecated in Unity 6.

Key shim categories include:
*   **Physics Compatibility**: Handled by `UnityPhysicsCompat`, which manages properties like `autoSyncTransforms` (deprecated in Unity 6) and `autoSimulation` (replaced by `simulationMode` in 2022.2) [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:10-21]().
*   **Object Query Compatibility**: Handled by `UnityFindObjectsCompat`, ensuring that tools can find objects regardless of whether the version supports the newer `FindObjectsByType` or requires the legacy `FindObjectsOfType` [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs:64-64]().
*   **Object ID Compatibility**: Manages the evolution of `InstanceID` and `GlobalObjectId` across versions, specifically tracking the `EntityId` path in Unity 6 [tools/unity-versions.json:3-3]().

### Reflection-Cache Pattern
For properties that may be entirely removed in future versions (preventing even conditional compilation from working without assembly errors), the shims use a **Reflection-Cache pattern**. 

1.  **Probe**: The shim attempts to find the property via reflection once and caches the `PropertyInfo` [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:46-55]().
2.  **Execute**: Subsequent calls use the cached `PropertyInfo` to get or set values, providing a fallback if the property is missing [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:61-67]().

### Diagram: Compatibility Data Flow
This diagram shows how a tool command (like `manage_scene` or `manage_physics`) interacts with the compatibility layer to reach the Unity Engine.

```mermaid
graph TD
    subgraph "Python Space"
        A["manage_scene (Tool)"] -- "JSON-RPC" --> B["Python Server"]
    end

    subgraph "Unity Code Entity Space"
        B -- "WebSocket" --> C["CommandRegistry"]
        C -- "Invoke" --> D["ManageScene.HandleCommand"]
        D -- "Calls" --> E["ScreenshotUtility.FindAvailableCamera"]
        E -- "Calls" --> F["UnityFindObjectsCompat.FindAll<Camera>"]
        
        subgraph "UnityCompatShims"
            F -- "Check Cache" --> G["_findObjectsByType (MethodInfo)"]
            G -- "Invoke" --> H["UnityEngine.Object"]
        end
    end

    H -- "Native Call" --> I["Unity Engine API"]
```
Sources: [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:39-55](), [MCPForUnity/Editor/Tools/ManageScene.cs:18-19](), [Server/src/services/tools/manage_scene.py:149-150](), [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs:64-65]()

---

## Testing Matrix (unity-versions.json)

The `tools/unity-versions.json` file serves as the **Single Source of Truth** for the compatibility matrix. It defines the specific patch releases used for CI validation and local testing [tools/unity-versions.json:1-2]().

| Role | Version | Notes |
| :--- | :--- | :--- |
| **Floor** | `2021.3.45f2` | Minimum supported version. Legacy branch testing [tools/unity-versions.json:8-10](). |
| **LTS** | `2022.3.62f1` | Exercises 2022-specific flags like `FindObjectsByType` [tools/unity-versions.json:13-15](). |
| **Default** | `6000.0.75f1` | Primary target for PR feedback. Unity 6.0 LTS [tools/unity-versions.json:4-5](), [tools/unity-versions.json:18-20](). |
| **Rolling** | `6000.4.8f1` | Latest 6.x available for testing forward-compatibility [tools/unity-versions.json:23-25](). |

---

## Validation Tools

The project provides specialized scripts to ensure compatibility before code is merged.

### Local Version Checking
Developers can run `tools/check-unity-versions.sh` (Linux/macOS) or `tools/check-unity-versions.ps1` (Windows) to verify their changes against all installed Unity versions [tools/check-unity-versions.ps1:4-15]().

**Capabilities:**
*   **Compile-only mode**: Fast check to ensure no API breakages [tools/check-unity-versions.ps1:123-123]().
*   **Full EditMode tests**: Runs the complete test suite in batch mode for each version [tools/check-unity-versions.ps1:140-144]().
*   **Docker Integration**: Uses GameCI Docker images to test versions not installed locally (requires `UNITY_LICENSE`) [tools/check-unity-versions.ps1:61-71]().

### CI Pipeline Integration
The GitHub Actions workflow (`.github/workflows/unity-tests.yml`) dynamically generates a testing matrix based on the JSON manifest [.github/workflows/unity-tests.yml:59-60]().

*   **Narrow Matrix**: Runs only the `defaultVersion` for standard PRs to provide fast feedback [.github/workflows/unity-tests.yml:86-88]().
*   **Full Matrix**: Runs all defined versions for pushes to `beta`, release pipelines, or when the `full-matrix` label is applied to a PR [.github/workflows/unity-tests.yml:79-83]().

### Pre-push Hook
An optional git hook is provided in `tools/hooks/pre-push`. When installed, it automatically runs the version parity check in compile-only mode if changes are detected in relevant paths (Editor, Runtime, or Test projects) [tools/hooks/pre-push:16-18](), [tools/hooks/pre-push:50-50]().

### Diagram: Version Validation Pipeline
This diagram illustrates how a code change is validated across the version matrix.

```mermaid
flowchart LR
    subgraph "Developer Environment"
        A["Git Push"] --> B["pre-push hook"]
        B -- "relevant_paths" --> C["check-unity-versions.sh / .ps1"]
        C -- "local Hub" --> D["Unity 2021.3"]
        C -- "local Hub" --> E["Unity 6.0"]
    end

    subgraph "GitHub Actions"
        F["unity-tests.yml"] --> G["Compute Matrix"]
        G -- "jq .versions" --> H["unity-versions.json"]
        H --> I["Test Job: 2021.3"]
        H --> J["Test Job: 2022.3"]
        H --> K["Test Job: 6000.0"]
        H --> L["Test Job: 6000.4"]
    end

    D & E -- "Success" --> A
    I & J & K & L -- "Reports" --> M["Check Suite Status"]
```
Sources: [tools/hooks/pre-push:16-18](), [tools/unity-versions.json:6-27](), [.github/workflows/unity-tests.yml:91-112](), [tools/check-unity-versions.ps1:130-148]()

---

## Known Version Specifics

*   **Unity 6 / UI Toolkit**: The `ManageUI` tool uses `UTF8Encoding(false)` (No BOM) because the Unity 6 UI Builder can fail to open UXML files containing a Byte Order Mark [MCPForUnity/Editor/Tools/ManageUI.cs:24-25]().
*   **Physics 3D**: `UnityPhysicsCompat` bridges the gap between `autoSimulation` (pre-2022.2) and `simulationMode` (2022.2+) by providing a custom `SimulationMode` enum that maps to the appropriate native API [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:29-35](), [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:184-190]().
*   **Screenshot Utility**: Uses `UnityFindObjectsCompat.FindAll<Camera>()` to ensure a camera can be found for captures across all supported versions without triggering deprecation warnings [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs:64-65]().

Sources: [MCPForUnity/Runtime/Helpers/UnityPhysicsCompat.cs:1-21](), [MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs:45-71](), [tools/unity-versions.json:1-28](), [.github/workflows/unity-tests.yml:59-112](), [MCPForUnity/Editor/Tools/ManageUI.cs:24-25]()

---

# Page: Secure Key Store

# Secure Key Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/AssetGenPrefs.cs](MCPForUnity/Editor/Helpers/AssetGenPrefs.cs)
- [MCPForUnity/Editor/Helpers/AssetGenPrefs.cs.meta](MCPForUnity/Editor/Helpers/AssetGenPrefs.cs.meta)
- [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs](MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs)
- [MCPForUnity/Editor/Services/AssetGen/AssetGenModelCatalog.cs.meta](MCPForUnity/Editor/Services/AssetGen/AssetGenModelCatalog.cs.meta)
- [MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs](MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs)
- [MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs.meta](MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs.meta)
- [MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs](MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs](MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs.meta](MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs.meta)
- [MCPForUnity/Editor/Services/AssetGen/Providers/IProviderAdapters.cs](MCPForUnity/Editor/Services/AssetGen/Providers/IProviderAdapters.cs)
- [MCPForUnity/Editor/Services/AssetGen/Providers/ProviderModels.cs](MCPForUnity/Editor/Services/AssetGen/Providers/ProviderModels.cs)
- [MCPForUnity/Editor/Tools/AssetGen/GenerateAudio.cs.meta](MCPForUnity/Editor/Tools/AssetGen/GenerateAudio.cs.meta)
- [Server/tests/test_asset_gen_scaffold.py](Server/tests/test_asset_gen_scaffold.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenJobManagerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenJobManagerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenPrefsTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenPrefsTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenPrefsTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenPrefsTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenProvidersTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenProvidersTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AudioImportPipelineTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AudioImportPipelineTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/FalAudioAdapterTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/FalAudioAdapterTests.cs)
- [docs/asset-gen-manual-verification.md](docs/asset-gen-manual-verification.md)

</details>



The **Secure Key Store** system provides a unified, secure interface for managing sensitive AI provider API keys (such as `fal.ai`, `Tripo`, `Meshy`, `OpenRouter`, and `Sketchfab`) within the Unity Editor. It ensures that credentials remain encrypted at rest using OS-native security features while providing a seamless override mechanism for CI/CD and automated testing environments.

### Core Objectives
*   **Security at Rest**: Utilize native OS credential stores (macOS Keychain, Windows Credential Manager) to prevent plain-text storage of secrets in project files.
*   **Log Safety**: Prevent accidental leakage of secrets in Unity console logs or network traces using automated redaction.
*   **Environment Flexibility**: Allow environment variables to override stored keys for headless builds or CI environments.
*   **Transient Access**: Keys are retrieved only at the moment of request submission and are never persisted in job metadata or session state.

---

## Architecture and Data Flow

The system operates as a layered hierarchy where the `EnvOverlayKeyStore` prioritizes environment variables before falling back to the `SecureKeyStore` (which manages OS-native or encrypted file storage).

### Key Resolution Flow
The `AssetGenJobManager` coordinates the retrieval of keys when a tool (like `generate_image`) initiates a request.

"Secure Key Resolution Flow"
```mermaid
sequenceDiagram
    participant Tool as "GenerateImage.cs"
    participant JobMgr as "AssetGenJobManager.cs"
    participant Overlay as "EnvOverlayKeyStore"
    participant Secure as "SecureKeyStore (Native)"
    participant Redactor as "SecretRedactor"

    Tool->>JobMgr: StartImageGeneration(req)
    JobMgr->>Overlay: TryGet(provider, out key)
    Note over Overlay: Checks MCPFORUNITY_{PROVIDER}_API_KEY
    Overlay-->>JobMgr: key (from Env)
    
    alt Env Key Missing
        JobMgr->>Secure: TryGet(provider, out key)
        Secure-->>JobMgr: key (from OS Keychain/CredMgr)
    end

    JobMgr->>JobMgr: Execute SubmitAsync(key)
    
    Note over JobMgr: If error occurs...
    JobMgr->>Redactor: Scrub(errorMessage, key)
    Redactor-->>JobMgr: Redacted Error
    JobMgr-->>Tool: ErrorResponse (Safe)
```

Sources:
*   [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:99-100]()
*   [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:127-128]()
*   [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:155-156]()
*   [MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs:87-90]()

---

## Component Entities

The following table maps the natural language concepts to the specific code entities implementing them.

| Concept | Code Entity | Responsibility |
|:---|:---|:---|
| **Key Accessor** | `SecureKeyStore.Current` | Singleton entry point for key retrieval. |
| **Env Override** | `EnvOverlayKeyStore` | Checks for `MCPFORUNITY_{PROVIDER}_API_KEY` environment variables. |
| **Redaction** | `SecretRedactor` | Scrubs sensitive strings from error messages and logs. |
| **Provider Registry** | `AssetGenProviders` | Maps provider IDs (e.g., "tripo") to adapters and checks configuration status. |
| **Native Storage** | `ISecureKeyStore` | Interface for platform-specific implementations (Keychain, Credential Manager). |

"Secure Store Code Entity Map"
```mermaid
classDiagram
    class SecureKeyStore {
        <<Singleton>>
        +Current : ISecureKeyStore
        +Has(provider) bool
        +TryGet(provider, out key) bool
    }

    class EnvOverlayKeyStore {
        -innerStore : ISecureKeyStore
        +TryGet(provider, out key) bool
    }

    class SecretRedactor {
        +Scrub(text, secret) string
        +Scrub(text) string
    }

    class AssetGenProviders {
        +IsConfigured(id) bool
        +MissingKeyMessage(provider) string
    }

    SecureKeyStore ..> EnvOverlayKeyStore : Wraps
    EnvOverlayKeyStore ..> SecretRedactor : Uses for safety
    AssetGenProviders ..> SecureKeyStore : Queries for status
```

Sources:
*   [MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs:77-81]()
*   [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:44-47]()

---

## Security Implementation Details

### Secret Redaction
The `SecretRedactor` is used extensively throughout the `AssetGen` toolset. When a provider adapter (like `FalAudioAdapter`) receives an error from a remote API, the message is passed through `SecretRedactor.Scrub` before being returned to the MCP client or the Unity console.

*   **Logic**: It performs a case-insensitive replacement of the known API key with `[REDACTED]` within any string.
*   **Usage**: Applied in `HandleCommand` catch blocks and within adapters [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs:55-57](), [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs:117-118](), [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs:123-124]().

### Host Validation
To prevent "Key Exfiltration" (where a compromised or malicious provider URL might attempt to trick the client into sending the API key to a different domain), the adapters implement host-strictness checks.

*   **Function**: `ProviderHttp.RequireHost(url, expectedHost, key, context)`
*   **Implementation**: Before attaching an `Authorization` header, the system verifies the target URL matches the provider's known API domain (e.g., `queue.fal.run`).
*   **Sources**: [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs:37-37]() and [MCPForUnity/Editor/Services/AssetGen/Providers/FalAudioAdapter.cs:93-93]().

### Transient Memory Handling
The `AssetGenJob` object, which is persisted to `SessionState` to survive domain reloads, **never** contains the API key.
*   The key is captured only in the closure of the `SubmitFn` and `PollFn` delegates within `AssetGenJobManager`.
*   These delegates are recreated upon domain reload, but the keys are re-fetched from the `SecureKeyStore` rather than being serialized.
*   **Sources**: [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:23-37]() and [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:44-47]().

---

## Supported Providers and Key Names

The system recognizes the following provider IDs and their corresponding environment variable overrides:

| Provider ID | Kind | Environment Variable | Adapter Class |
|:---|:---|:---|:---|
| `tripo` | Model | `MCPFORUNITY_TRIPO_API_KEY` | `TripoAdapter` |
| `meshy` | Model | `MCPFORUNITY_MESHY_API_KEY` | `MeshyAdapter` |
| `fal` | Image/Audio | `MCPFORUNITY_FAL_API_KEY` | `FalAdapter` / `FalAudioAdapter` |
| `openrouter` | Image | `MCPFORUNITY_OPENROUTER_API_KEY` | `OpenRouterAdapter` |
| `sketchfab` | Marketplace | `MCPFORUNITY_SKETCHFAB_API_KEY` | `SketchfabAdapter` |

Sources:
*   [MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs:63-75]()
*   [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenJobManagerTests.cs:20-23]()

---

## Testing and Mocking

For automated testing, the `SecureKeyStore` can be overridden with a temporary `EncryptedFileKeyStore` to avoid interacting with the developer's actual OS keychain.

*   **Test Setup**: Tests use `SecureKeyStore.OverrideForTests(new EncryptedFileKeyStore(tempDir))` to provide a clean slate for credential testing.
*   **Verification**: Tests like `Audio_NoKey_FailsImmediately` verify that the system correctly detects missing keys and returns the appropriate error message without crashing.
*   **Sources**: [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenJobManagerTests.cs:156-160]()
*   [TestProjects/UnityMCPTests/Assets/Tests/EditMode/AssetGen/AssetGenProvidersTests.cs:76-77]()

---

# Page: Preflight Guard System

# Preflight Guard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Tools/RefreshUnity.cs](MCPForUnity/Editor/Tools/RefreshUnity.cs)
- [Server/src/services/resources/editor_state.py](Server/src/services/resources/editor_state.py)
- [Server/src/services/tools/batch_execute.py](Server/src/services/tools/batch_execute.py)
- [Server/src/services/tools/refresh_unity.py](Server/src/services/tools/refresh_unity.py)
- [Server/tests/integration/test_inline_unity_instance.py](Server/tests/integration/test_inline_unity_instance.py)
- [Server/tests/test_resource_uri_references.py](Server/tests/test_resource_uri_references.py)
- [website/docs/reference/tools/core/manage_script.md](website/docs/reference/tools/core/manage_script.md)
- [website/docs/reference/tools/core/refresh_unity.md](website/docs/reference/tools/core/refresh_unity.md)
- [website/docs/reference/tools/core/script_apply_edits.md](website/docs/reference/tools/core/script_apply_edits.md)

</details>



The **Preflight Guard System** is a server-side safety mechanism that protects the Unity Editor from receiving tool commands during sensitive operations. It prevents race conditions, crashes, and undefined behavior by ensuring tools do not execute while Unity is compiling scripts, importing assets, or running tests [MCPForUnity/Editor/Tools/RefreshUnity.cs:28-35]().

## System Overview

The system acts as a gatekeeper between the Python MCP Server and the Unity Editor. It integrates directly with the `mcpforunity://editor/state` resource to determine if the Editor is in a "ready" state before allowing a tool to proceed [Server/src/services/tools/refresh_unity.py:46-56]().

### Key Blocking Reasons
The guard system monitors specific activity phases in the Unity Editor. A tool is blocked if the `activityPhase` matches any of the following:
*   `compiling`: Roslyn is currently compiling C# scripts.
*   `domain_reload`: Unity is reloading the scripting domain (AppDomain).
*   `running_tests`: The Unity Test Framework is currently executing tests.
*   `asset_import`: The AssetDatabase is busy importing or refreshing assets.

Sources: [MCPForUnity/Editor/Tools/RefreshUnity.cs:28-35](), [Server/src/services/tools/refresh_unity.py:24-26](), [Server/src/services/resources/editor_state.py:195-206]()

## Code Entity Map: Preflight Logic

The following diagram bridges the natural language concepts of "Readiness" to the specific Python and C# entities that implement the guard.

**Preflight Readiness Bridge**
```mermaid
graph TD
    subgraph "Python Server Space"
        A["wait_for_editor_ready()"] -- "polls" --> B["get_editor_state()"]
        B -- "parses" --> C["EditorStateAdvice"]
        C -- "checks" --> D["ready_for_tools"]
    end

    subgraph "Unity Editor Space"
        E["EditorStateCache.cs"] -- "calculates" --> F["activityPhase"]
        F -- "serializes to" --> G["mcpforunity://editor/state"]
    end

    D -. "Reflects state of" .-> G
    G -. "Data provided by" .-> F
```
Sources: [Server/src/services/tools/refresh_unity.py:46-56](), [Server/src/services/resources/editor_state.py:98-123](), [MCPForUnity/Editor/Tools/RefreshUnity.cs:112-114]()

## Core Implementation

### `wait_for_editor_ready`
This is the primary polling function. It repeatedly checks the `editor_state` resource until the editor reports it is ready or a timeout is reached (default 30 seconds) [Server/src/services/tools/refresh_unity.py:44-61]().

*   **Logic**: It ignores transient connection errors during domain reloads, allowing the loop to survive while the bridge is temporarily down [Server/src/services/tools/refresh_unity.py:57-58]().
*   **Safety**: If running inside a test environment (`PYTEST_CURRENT_TEST`), it returns `True` immediately to avoid unmocked resource polling [Server/src/services/tools/refresh_unity.py:29-32](), [Server/src/services/tools/refresh_unity.py:41-42]().

### `send_mutation`
This function wraps non-idempotent operations (like script edits) with reload recovery logic [Server/src/services/tools/refresh_unity.py:92-135]().

1.  **Initial Send**: Sends the command with `retry_on_reload=False` [Server/src/services/tools/refresh_unity.py:113-119]().
2.  **Rejection Handling**: If Unity rejects the command with a `reloading` reason, the system waits for readiness and retries once [Server/src/services/tools/refresh_unity.py:120-128]().
3.  **Disconnect Recovery**: If the connection is lost *after* sending (common during script changes), it waits for the editor to come back online and executes a verification callback (e.g., checking file SHA) [Server/src/services/tools/refresh_unity.py:129-133]().

Sources: [Server/src/services/tools/refresh_unity.py:34-135]()

## Integration with `refresh_unity`

The `refresh_unity` tool is the primary way for clients to explicitly trigger the preflight states. It provides options to control the wait behavior [Server/src/services/tools/refresh_unity.py:175-184]().

| Option | Description |
| :--- | :--- |
| `mode` | `if_dirty` (default) or `force`. Controls if `AssetDatabase.Refresh` is called [MCPForUnity/Editor/Tools/RefreshUnity.cs:23-25](). |
| `compile` | If set to `request`, triggers `CompilationPipeline.RequestScriptCompilation()` [MCPForUnity/Editor/Tools/RefreshUnity.cs:60-63](). |
| `wait_for_ready` | If true, the Python server will block until the Unity Editor reports `ready_for_tools: true` [Server/src/services/tools/refresh_unity.py:182-183](). |

### Unity 6+ Compatibility
In Unity 6 and newer, `refresh_unity` handles domain reloads differently. If a compilation is requested, the tool returns immediately rather than polling internally, because the `EditorApplication.update` polling does not survive domain reloads reliably in newer Unity versions [MCPForUnity/Editor/Tools/RefreshUnity.cs:85-89]().

Sources: [MCPForUnity/Editor/Tools/RefreshUnity.cs:12-125](), [Server/src/services/tools/refresh_unity.py:168-200]()

## Data Flow: Mutation with Preflight

This diagram illustrates the flow of a script edit command through the preflight and recovery logic.

**Mutation Guard Flow**
```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as Python Server
    participant U as Unity Editor

    C->>S: call script_apply_edits
    S->>U: async_send_command(retry_on_reload=False)
    
    alt Unity is Reloading
        U-->>S: Error: {reason: "reloading", hint: "retry"}
        S->>S: wait_for_editor_ready()
        S->>U: Retry command
    else Connection Lost During Edit
        U-->>S: [TCP Disconnect]
        S->>S: wait_for_editor_ready()
        S->>U: manage_script(action: "get_sha")
        U-->>S: {success: true, sha256: "..."}
        S->>S: verify_edit_by_sha()
    end
    
    S-->>C: Success Response
```
Sources: [Server/src/services/tools/refresh_unity.py:92-135](), [Server/src/services/tools/refresh_unity.py:138-165]()

## Resource Advice Integration

The guard system relies on the `EditorStateAdvice` model, which is calculated every time the `editor/state` resource is requested [Server/src/services/resources/editor_state.py:98-103]().

The `_enrich_advice_and_staleness` function calculates the following [Server/src/services/resources/editor_state.py:178-207]():
*   **Staleness**: If the data is older than 2000ms, it is marked as `stale_status` [Server/src/services/resources/editor_state.py:188]().
*   **Blocking Reasons**: Aggregates `compiling`, `domain_reload`, `running_tests`, and `asset_refresh` [Server/src/services/resources/editor_state.py:195-203]().
*   **Ready Flag**: `ready_for_tools` is only `true` if the blocking list is empty [Server/src/services/resources/editor_state.py:207]().

Sources: [Server/src/services/resources/editor_state.py:98-123](), [Server/src/services/resources/editor_state.py:178-215]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Dependencies/DependencyManager.cs](MCPForUnity/Editor/Dependencies/DependencyManager.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/IPlatformDetector.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/IPlatformDetector.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs)
- [MCPForUnity/Editor/Windows/MCPSetupWindow.cs](MCPForUnity/Editor/Windows/MCPSetupWindow.cs)
- [MCPForUnity/Editor/Windows/MCPSetupWindow.uxml](MCPForUnity/Editor/Windows/MCPSetupWindow.uxml)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs.meta)
- [website/docs/getting-started/install.md](website/docs/getting-started/install.md)
- [website/docs/guides/troubleshooting.md](website/docs/guides/troubleshooting.md)

</details>



This page provides systematic approaches to diagnosing and resolving common issues with MCP for Unity. It covers diagnostic tools, log locations, and general troubleshooting workflows for the Unity Editor plugin and its communication with MCP clients.

For specific problem categories, see:
- [Connection Issues](#11.1) — Diagnose WebSocket connection failures, Stdio bridge startup problems, PluginHub registration errors, and transport mode mismatches.
- [Port Management](#11.2) — Troubleshoot port conflicts, `PortManager` allocation, HTTP server binding policies (loopback vs LAN), and security flags like `AllowLanHttpBind`.
- [Client Configuration Issues](#11.3) — Debug configurator failures, transport detection mismatches, config file parsing errors, and manual setup fallbacks.
- [Compilation and Validation Errors](#11.4) — Resolve script compilation issues, `refresh_unity` timing, `ValidationLevel` selection, and Roslyn (`USE_ROSLYN`) integration.
- [Test Execution Issues](#11.5) — Debug Unity Test Framework integration, test job polling, async test completion, and domain reload interference.

---

## Quick Diagnostics Checklist

When encountering issues, perform these checks in order:

| Check | Location | Expected State |
|-------|----------|----------------|
| **Session Status** | Editor Window → Connection | 🟢 "Connected ✓" or "Running" |
| **Transport Mode** | Editor Window → Transport dropdown | Matches client configuration (HTTP vs Stdio) |
| **Server Process** | Task Manager / Activity Monitor | `uvx` or `python` process running if in HTTP mode |
| **Port Availability** | Editor Window → Connection | Unity Port (e.g., 6500) and MCP Port (e.g., 8080) are open |
| **Client Config** | Claude/Cursor/VS Code settings | `unityMCP` entry present with correct URL or command |
| **Debug Logs** | Editor Window → Advanced | "Debug Logging" enabled for console output |

---

## System Diagnostics Overview

The following diagram maps the troubleshooting logic from natural language problems to the code entities responsible for managing state and connectivity.

```mermaid
graph TB
    Start["Issue Encountered"]
    
    subgraph "Initial Triage"
        CheckSession["Check Status<br/>(MCPForUnityEditorWindow)"]
        SessionActive{"Session<br/>Active?"}
        CheckTransport["Check Transport Mode<br/>(EditorConfigurationCache)"]
    end
    
    subgraph "Connection Diagnostics"
        TransportMatch{"Transport<br/>Matches<br/>Client?"}
        CheckServer["Check Server Process<br/>(IServerManagementService)"]
        ServerRunning{"Server<br/>Running?"}
        CheckPort["Check Port Status<br/>(EditorPrefKeys.UnitySocketPort)"]
    end
    
    subgraph "Health Verification"
        RunHealthCheck["Run Health Check<br/>(McpConnectionSection.VerifyHealth)"]
        HealthOk{"Handshake<br/>& Ping<br/>Success?"}
        CheckLogs["Check Debug Logs<br/>(McpLog.Debug)"]
    end
    
    subgraph "Resolution Paths"
        RestartSession["Restart Session<br/>(IMcpBridgeService)"]
        FixTransport["Update Client Config<br/>(McpClientConfiguratorBase)"]
        StopConflict["Stop Conflicting Process<br/>(ServerManagementService.StopLocalHttpServer)"]
        ReviewLogs["Review Logs in<br/>Unity Console"]
    end
    
    Start --> CheckSession
    CheckSession --> SessionActive
    
    SessionActive -->|No| CheckTransport
    SessionActive -->|Yes| RunHealthCheck
    
    CheckTransport --> TransportMatch
    TransportMatch -->|No| FixTransport
    TransportMatch -->|Yes| CheckServer
    
    CheckServer --> ServerRunning
    ServerRunning -->|No| RestartSession
    ServerRunning -->|Yes| CheckPort
    
    RunHealthCheck --> HealthOk
    HealthOk -->|No| CheckLogs
    HealthOk -->|Yes| ReviewLogs
    
    CheckLogs --> ReviewLogs
```

**Sources:**
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:20-61]()
- [MCPForUnity/Editor/Services/ServerManagementService.cs:17-54]()
- [MCPForUnity/Editor/Services/IServerManagementService.cs:6-81]()

---

## Diagnostic Systems Architecture

This diagram illustrates how the UI components interact with backend services and persistence layers to report system health.

```mermaid
graph TB
    subgraph "Unity Editor UI"
        EditorWindow["MCPForUnityEditorWindow"]
        ConnectionSection["McpConnectionSection"]
        AdvancedSection["McpAdvancedSection"]
        SetupWindow["MCPSetupWindow"]
    end
    
    subgraph "Core Services"
        ServerMgmt["ServerManagementService<br/>IsLocalHttpServerReachable()"]
        ConfigCache["EditorConfigurationCache<br/>UseHttpTransport"]
        TerminalLaunch["TerminalLauncher<br/>CreateHeadlessProcessStartInfo()"]
        DependencyMgr["DependencyManager<br/>CheckAllDependencies()"]
        PlatformDetector["IPlatformDetector<br/>DetectPython(), DetectUv(), DetectGit()"]
    end
    
    subgraph "Status Tracking"
        EditorPrefs["EditorPrefs<br/>EditorPrefKeys.UnitySocketPort"]
        SessionState["SessionState<br/>HttpAutoStartHandler.SessionInitKey"]
        PidFile["PidFileManager<br/>TryReadPid()"]
        DependencyStatus["DependencyStatus<br/>IsAvailable, ErrorMessage"]
    end
    
    subgraph "Logging Systems"
        McpLog["McpLog<br/>Info/Warn/Error/Debug"]
        UnityConsole["Unity Console"]
    end
    
    EditorWindow --> ConnectionSection
    EditorWindow --> AdvancedSection
    EditorWindow --> SetupWindow
    
    ConnectionSection --> ServerMgmt
    AdvancedSection --> EditorPrefs
    ServerMgmt --> TerminalLaunch
    ServerMgmt --> PidFile
    
    ConfigCache --> EditorPrefs
    McpLog --> UnityConsole

    SetupWindow --> DependencyMgr
    DependencyMgr --> PlatformDetector
    PlatformDetector --> DependencyStatus
```

**Sources:**
- [MCPForUnity/Editor/Services/ServerManagementService.cs:17-52]()
- [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:17-43]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:7-89]()
- [MCPForUnity/Editor/Windows/MCPSetupWindow.cs:19-59]()
- [MCPForUnity/Editor/Dependencies/DependencyManager.cs:16-80]()
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/IPlatformDetector.cs:8-49]()
- [MCPForUnity/Editor/Dependencies/Models/DependencyStatus.cs:7-39]()

---

## Debug Logging

### Enabling Debug Logs
Debug logs provide detailed information about transport communication, command execution, and service initialization.

**Enable via UI:**
1. Open **Window → MCP for Unity**.
2. Navigate to the **Advanced** tab.
3. Toggle **Debug Logging** [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:102-108]().

**What Debug Logs Capture:**
- `uvx` command construction and execution failures [MCPForUnity/Editor/Services/ServerManagementService.cs:142-178]().
- Port availability checks and socket binding via `EditorPrefKeys.UnitySocketPort` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:19-19]().
- Domain reload lifecycle events and auto-start attempts [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:80-111]().
- Cache clearing operations and process termination results [MCPForUnity/Editor/Services/ServerManagementService.cs:139-174]().

**Sources:**
- [MCPForUnity/Editor/Services/ServerManagementService.cs:163-178]()
- [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:45-64]()
- [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:102-108]()

---

## Common Issue Categories

### Dependency and Setup Problems
The `MCPSetupWindow` [MCPForUnity/Editor/Windows/MCPSetupWindow.cs:19-20]() guides users through installing prerequisites like Python and `uv` [MCPForUnity/Editor/Dependencies/DependencyManager.cs:56-61](). Common issues include `git` not being found (which is optional but needed for Git URL installs) [MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs:73-74]() or `System.Collections.Immutable` DLL version conflicts, especially with Unity AI Assistant packages [website/docs/guides/troubleshooting.md:127-146]().

**Sources:**
- [MCPForUnity/Editor/Windows/MCPSetupWindow.cs:19-20]()
- [MCPForUnity/Editor/Dependencies/DependencyManager.cs:56-61]()
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs:73-74]()
- [website/docs/guides/troubleshooting.md:127-146]()

### Connection and Handshake Failures
Issues where the Unity Editor cannot talk to the Python server or the MCP client cannot find the Unity instance. This often involves `TransportMode` mismatches (e.g., Unity is set to HTTP but the client is trying to use Stdio) [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:125-151]().
- For details, see [Connection Issues](#11.1).

### Port and Process Management
Conflicts where the default ports (8080 for HTTP, 6500 for Unity Socket) are already in use. `ServerManagementService` uses `PidFileManager` to track and clean up orphaned headless processes [MCPForUnity/Editor/Services/ServerManagementService.cs:64-87](). Security flags like `AllowLanHttpBind` control how these ports are exposed [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:33-34]().
- For details, see [Port Management](#11.2).

### Client Configuration Errors
Problems occurring during setup for clients like Claude Desktop, Cursor, or OpenClaw [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:15-25](). Common issues include `uv` not being on the system `PATH` or config file parsing errors [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:181-185]().
- For details, see [Client Configuration Issues](#11.3).

### Compilation and Scripting
Errors related to `refresh_unity` not completing, or validation failures. Users can adjust the `ValidationLevel` in the UI to trade between speed and strictness [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:18-18]().
- For details, see [Compilation and Validation Errors](#11.4).

### Test Runner Stalls
Issues where `run_tests` fails to return results or gets stuck in a polling loop. This relates to how the Unity Test Framework handles async execution across domain reloads.
- For details, see [Test Execution Issues](#11.5).

**Sources:**
- [MCPForUnity/Editor/Services/ServerManagementService.cs:139-178]()
- [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:125-151]()
- [MCPForUnity/Editor/Clients/Configurators/OpenClawConfigurator.cs:181-185]()
- [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:33-34]()

---

# Page: Connection Issues

# Connection Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Services/Transport/TransportManager.cs](MCPForUnity/Editor/Services/Transport/TransportManager.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs](MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs)
- [Server/src/services/resources/unity_instances.py](Server/src/services/resources/unity_instances.py)
- [Server/src/services/tools/set_active_instance.py](Server/src/services/tools/set_active_instance.py)
- [Server/src/transport/plugin_hub.py](Server/src/transport/plugin_hub.py)
- [Server/src/transport/unity_instance_middleware.py](Server/src/transport/unity_instance_middleware.py)
- [Server/src/transport/unity_transport.py](Server/src/transport/unity_transport.py)
- [Server/tests/integration/test_domain_reload_resilience.py](Server/tests/integration/test_domain_reload_resilience.py)
- [Server/tests/integration/test_instance_routing_comprehensive.py](Server/tests/integration/test_instance_routing_comprehensive.py)
- [Server/tests/integration/test_middleware_auth_integration.py](Server/tests/integration/test_middleware_auth_integration.py)
- [Server/tests/integration/test_transport_smoke.py](Server/tests/integration/test_transport_smoke.py)
- [Server/tests/test_transport_characterization.py](Server/tests/test_transport_characterization.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TransportManagerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TransportManagerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Transport/StdioTransportClientReadinessTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Windows/McpConnectionSectionHealthDebounceTests.cs.meta)

</details>



This document provides troubleshooting guidance for connection problems between Unity Editor instances and the MCP server. Connection issues can occur during initial setup, transport switching, or runtime operation.

**Scope**: This page covers connection establishment, handshake failures, transport-specific errors, and session recovery. For port-related issues, see [Port Management](#11.2). For client configuration problems affecting connectivity, see [Client Configuration Issues](#11.3).

---

## Connection Architecture Overview

Unity MCP supports three transport modes, each with distinct connection patterns. The `TransportManager` coordinates the active client and exposes lifecycle helpers to the `BridgeControlService`.

**Connection Modes by Transport**

```mermaid
flowchart TB
    subgraph UnityEditor["Unity Editor"]
        BridgeControl["BridgeControlService"]
        TransportManager["TransportManager"]
        ServerService["ServerManagementService"]
    end
    
    subgraph TransportImpls["Transport Implementations"]
        WSTransport["WebSocketTransportClient<br/>StartAsync()"]
        StdioHost["StdioTransportClient<br/>StartAsync()"]
    end
    
    subgraph PythonServer["Python MCP Server"]
        PluginHub["PluginHub<br/>/hub/plugin endpoint"]
        PluginRegistry["PluginRegistry<br/>(for HTTP/WS)"]
        LegacyStdio["Legacy Stdio Bridge<br/>(TCP)"]
    end
    
    BridgeControl -->|"StartAsync()"| TransportManager
    TransportManager -->|"TransportMode.Http"| WSTransport
    TransportManager -->|"TransportMode.Stdio"| StdioHost
    
    ServerService -->|"StartLocalHttpServer()"| PythonServer
    
    WSTransport -->|"ClientWebSocket.ConnectAsync()"| PluginHub
    StdioHost -->|"StdioBridgeHost.StartAutoConnect()"| LegacyStdio
    
    PluginHub -->|"registered message"| WSTransport
    LegacyStdio -->|"TCP connection"| StdioHost
```

**Sources**: [MCPForUnity/Editor/Services/Transport/TransportManager.cs:11-43](), [Server/src/transport/plugin_hub.py:116-150](), [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:11-12]()

---

## Connection State Machine

The connection lifecycle follows a state machine managed by the `TransportManager` and reported via `TransportState`.

**Connection Lifecycle States**

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connecting: TransportManager.StartAsync()
    Connecting --> Handshaking: Socket/WebSocket connected
    Connecting --> Disconnected: StartAsync() returns false
    
    Handshaking --> Connected: Handshake success
    Handshaking --> Disconnected: Handshake failed
    
    Connected --> VerifyingHealth: TransportManager.VerifyAsync()
    VerifyingHealth --> Connected: VerifyAsync() returns true
    VerifyingHealth --> Disconnected: VerifyAsync() returns false
    
    Connected --> Disconnecting: TransportManager.StopAsync()
    Disconnecting --> Disconnected: Cleanup complete
    
    Connected --> Reconnecting: AssemblyReloadEvents (Domain Reload)
    Reconnecting --> Connecting: Resume logic via ReloadHandlers
```

**Key Classes**:
- `WebSocketTransportClient`: Handles HTTP/WebSocket transport and reconnection logic.
- `StdioTransportClient`: Adapts the existing TCP bridge into the transport abstraction [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:11-12]().
- `TransportManager`: Coordinates the active transport client and exposes lifecycle helpers [MCPForUnity/Editor/Services/Transport/TransportManager.cs:11-20]().
- `StdioBridgeReloadHandler`: Ensures the legacy stdio bridge resumes after domain reloads by persisting intent to `EditorPrefs`.

**Sources**: [MCPForUnity/Editor/Services/Transport/TransportManager.cs:47-68](), [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:11-12](), [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:43-89]()

---

## Common Connection Issues by Transport

### HTTP Local Transport Issues

HTTP Local mode requires a locally-running Python server managed by the Editor.

**Issue 1: Server Startup Failure**

**Symptoms**:
- "Start Server" button in Unity fails to transition to connected state.
- `uv` cache or execution errors appear in the console.

**Diagnostic**:
The `ServerManagementService` (not provided in full, but referenced) manages the Python process. If the environment is corrupted, clearing the `uvx` cache is the primary recovery step.

**Issue 2: WebSocket Handshake Timeout**

**Symptoms**:
- Server is running, but Unity times out during connection.

**Diagnostic Code Path**:
The `PluginHub` in the Python server enforces a `SERVER_TIMEOUT` and `COMMAND_TIMEOUT` (default 30s) [Server/src/transport/plugin_hub.py:121-122](). On the Unity side, `WebSocketTransportClient` manages the WebSocket connection.

**Sources**: [Server/src/transport/plugin_hub.py:120-135]()

---

### Stdio Transport Issues

Stdio transport uses a TCP hop between the Python MCP process and the Unity Editor.

**Issue 1: Port Conflict (AddressAlreadyInUse)**

**Symptoms**:
- `StdioTransportClient` fails to start.
- Log message indicates port 6400 (or configured port) is busy.

**Diagnostic**:
`StdioTransportClient.StartAsync()` calls `StdioBridgeHost.StartAutoConnect()` [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:54](). `StdioBridgeHost` manages port allocation and fallback. If a port is busy, it will attempt to bind again after a short delay.

**Resolution**:
- Ensure no other Unity instances are using the same port. `StdioBridgeHost.StartAutoConnect()` uses `PortManager.GetPortWithFallback()` to find an available port.

**Sources**: [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:54](), [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:111]()

**Issue 2: Stdio Bridge Not Ready After Domain Reload**

**Symptoms**:
- After a domain reload, the Stdio bridge shows as disconnected or takes a long time to reconnect.

**Diagnostic**:
`StdioTransportClient.StartAsync()` includes a `WaitForBridgeReadyAsync()` loop that waits for up to `ReadyWaitTimeoutSeconds` (5.0s) for `StdioBridgeHost.IsRunning` to become true [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:45-68](). This accounts for the OS port-release delay after a domain reload. If the bridge doesn't become ready within this timeout, the `StdioTransportClient` reports it as disconnected with the reason "Bridge not ready yet (port still releasing after reload)" [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:67]().

**Sources**: [MCPForUnity/Editor/Services/Transport/Transports/StdioTransportClient.cs:45-68]()

---

## Domain Reload and Session Recovery

Unity domain reloads (triggered by script compilation) terminate all managed threads and socket connections. The system implements specific handlers to resume connections automatically.

| Handler | Transport | Logic |
|---------|-----------|-------|
| `HttpBridgeReloadHandler` | HTTP | Persists WebSocket session state and re-establishes connection after assembly reload. |
| `StdioBridgeReloadHandler` | Stdio | Sets `ResumeStdioAfterReload` in `EditorPrefs`. It attempts a restart with a backoff schedule (0s, 1s, 3s, 5s, 10s, 30s). |

**Stuck "Resuming" State**:
If the editor is compiling, `StdioBridgeReloadHandler` defers the resume attempt to the next `EditorApplication.delayCall`.

**Sources**: [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:16-131]()

---

## Python Server: PluginHub and Registration

The `PluginHub` manages persistent WebSocket connections to Unity plugins and routes commands from AI clients.

**Registration and Auth**:
1. **Connection**: Unity connects to the `/hub/plugin` endpoint.
2. **Auth Validation**: In `http_remote_hosted` mode, `PluginHub.on_connect` validates the `API_KEY_HEADER`. If missing or invalid, it closes the socket with code `4401` or `1013` (retryable) [Server/src/transport/plugin_hub.py:173-195]().
3. **Command Routing**: Commands are routed to specific instances via `send_command_for_instance`. If multiple instances are connected and none are selected, it raises `InstanceSelectionRequiredError` [Server/src/transport/plugin_hub.py:88-102]().

**Fast-Fail Mechanism**:
To prevent AI clients (like Cursor) from hanging during Unity compilation or domain reloads, `PluginHub` uses a `FAST_FAIL_TIMEOUT` (2.0s) for specific commands: `read_console`, `get_editor_state`, and `ping` [Server/src/transport/plugin_hub.py:127-135](). If a command is one of these fast-fail commands and the connection is stale (e.g., due to a domain reload), `send_with_unity_instance` will return a `hint="retry"` response with `reason="stale_connection"` instead of waiting for the full `COMMAND_TIMEOUT` [Server/src/transport/unity_transport.py:106-109](), [Server/tests/integration/test_domain_reload_resilience.py:158-159]().

**Sources**: [Server/src/transport/plugin_hub.py:88-135](), [Server/src/transport/plugin_hub.py:171-200](), [Server/src/transport/unity_transport.py:42-86](), [Server/src/transport/unity_transport.py:106-109](), [Server/tests/integration/test_domain_reload_resilience.py:158-159]()

### PluginHub Session Resolution

When a command is sent via HTTP, the `PluginHub` needs to resolve which Unity instance to send it to. This involves `_resolve_session_id` [Server/src/transport/plugin_hub.py:309-310]().

**Session Resolution Process**:
1. **Direct Match**: If `unity_instance` (e.g., `Name@hash`) is provided, it attempts to find a session with a matching hash [Server/src/transport/plugin_hub.py:312-313]().
2. **Auto-Selection**: If no `unity_instance` is provided, it attempts to auto-select if there's exactly one connected session [Server/src/transport/plugin_hub.py:315-320]().
3. **Retry on Reload**: If `retry_on_reload` is true (default), and no session is found, `_resolve_session_id` will retry `config.reload_max_retries` times with `config.reload_retry_ms` delay, allowing time for Unity to reconnect after a domain reload [Server/tests/integration/test_domain_reload_resilience.py:17-69]().
4. **NoUnitySessionError**: If no session is found after retries, `NoUnitySessionError` is raised [Server/src/transport/plugin_hub.py:88-90](), [Server/tests/integration/test_domain_reload_resilience.py:71-104]().
5. **InstanceSelectionRequiredError**: If multiple sessions are found and no specific `unity_instance` is provided, `InstanceSelectionRequiredError` is raised [Server/src/transport/plugin_hub.py:92-114]().

**Diagram: PluginHub Session Resolution**
```mermaid
graph TD
    A[Command Received by PluginHub] --> B{unity_instance provided?};
    B -- Yes --> C{Find session by hash};
    B -- No --> D{Is there exactly one connected session?};
    C -- Found --> E[Use matched session];
    C -- Not Found --> F{retry_on_reload enabled?};
    D -- Yes --> E[Use single session];
    D -- No --> G{Multiple sessions?};
    F -- Yes --> H[Wait and retry];
    F -- No --> I[Raise NoUnitySessionError];
    H -- Session found --> E;
    H -- Timeout --> I;
    G -- Yes --> J[Raise InstanceSelectionRequiredError];
    G -- No --> I;
    E --> K[Send command to Unity instance];
```
**Sources**: [Server/src/transport/plugin_hub.py:88-114](), [Server/src/transport/plugin_hub.py:309-320](), [Server/tests/integration/test_domain_reload_resilience.py:17-104]()

---

## Troubleshooting Procedures

### Step 1: Check Compilation State
Many connection and tool failures are caused by Unity being in a "busy" state. Check `EditorStateCache.GetActualIsCompiling()`. The server-side `preflight()` guard also blocks execution if `is_compiling` is true.

### Step 2: Verify Instance Selection
If using the HTTP transport with multiple Unity editors open, you must select an instance.
1. Call the `mcpforunity://instances` resource to see available IDs (e.g., `ProjectName@hash`).
2. Use the `set_active_instance` tool to bind the current session to that ID [Server/src/services/tools/set_active_instance.py:146-148](). The `UnityInstanceMiddleware` stores this selection per session [Server/src/transport/unity_instance_middleware.py:72-81]().

**Diagram: Instance Selection Flow**
```mermaid
graph TD
    A[AI Client] --> B[Call set_active_instance tool];
    B --> C{Instance parameter: Name@hash, hash prefix, or port (stdio)};
    C -- Port (stdio only) --> D[Resolve port to Name@hash via StdioBridgeHost];
    C -- Name@hash or hash prefix --> E[Discover active instances (PluginHub for HTTP, StdioBridgeHost for Stdio)];
    D --> F{Resolved to unique instance?};
    E --> F;
    F -- Yes --> G[UnityInstanceMiddleware.set_active_instance(ctx, resolved_id)];
    G --> H[Store resolved_id in FastMCP session state];
    H --> I[Return success];
    F -- No / Ambiguous --> J[Return error: "Instance not found" or "Ambiguous"];
    J --> A;
    I --> A;
```
**Sources**: [Server/src/services/tools/set_active_instance.py:146-148](), [Server/src/transport/unity_instance_middleware.py:72-81](), [Server/src/transport/unity_instance_middleware.py:141-151]()

### Step 3: Inspect Stdio Bridge Logs
If using Stdio, check the Unity console for logs from `StdioBridgeHost`. You can enable verbose logging by setting the `EditorPrefKeys.DebugLogs` preference to true.

**Sources**: [MCPForUnity/Editor/Services/EditorStateCache.cs:18-45](), [Server/src/services/tools/set_active_instance.py:146-148]()

---

# Page: Port Management

# Port Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/mcp.json](.claude/mcp.json)
- [MCPForUnity/Editor/Helpers/PortManager.cs](MCPForUnity/Editor/Helpers/PortManager.cs)
- [MCPForUnity/Editor/Resources/Editor/ToolStates.cs](MCPForUnity/Editor/Resources/Editor/ToolStates.cs)
- [MCPForUnity/Editor/Resources/Editor/ToolStates.cs.meta](MCPForUnity/Editor/Resources/Editor/ToolStates.cs.meta)
- [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs](MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs](MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs)
- [Server/src/services/tools/__init__.py](Server/src/services/tools/__init__.py)
- [Server/src/transport/legacy/unity_connection.py](Server/src/transport/legacy/unity_connection.py)
- [Server/tests/integration/test_connection_deadline.py](Server/tests/integration/test_connection_deadline.py)
- [Server/tests/integration/test_stdio_custom_tool_sync.py](Server/tests/integration/test_stdio_custom_tool_sync.py)
- [Server/tests/test_focus_nudge.py](Server/tests/test_focus_nudge.py)
- [Server/tests/test_stdio_instance_resolution.py](Server/tests/test_stdio_instance_resolution.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/PortManagerTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBridgeReconnectTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/StdioBrokerResendTests.cs.meta)

</details>



This page covers troubleshooting port conflicts in MCP for Unity, understanding how `PortManager` allocates ports, and resolving "port already in use" errors. The system manages two distinct port types: **stdio transport ports** (default 6400) for the legacy TCP bridge and **HTTP server ports** (default 8080) for the FastMCP HTTP transport.

For connection issues unrelated to ports (e.g., transport selection, handshake failures), see [Connection Issues (11.1)](). For client configuration problems, see [Client Configuration Issues (11.3)]().

## Port Types and Default Values

MCP for Unity uses different ports depending on the active transport mode:

| Transport Mode | Component | Default Port | Configurable Via | Persistence Location |
|----------------|-----------|--------------|------------------|----------------------|
| **Stdio** | `StdioBridgeHost` | 6400 | `EditorPrefs.UnitySocketPort` | `~/.unity-mcp/unity-mcp-port-*.json` |
| **HTTP Local** | Python server (`mcp-for-unity`) | 8080 | `EditorPrefs.HttpBaseUrl` | `Library/MCPForUnity/RunState/mcp_http_{port}.pid` |
| **HTTP Remote** | External server | User-defined | `EditorPrefs.HttpRemoteBaseUrl` | N/A (server managed externally) |

**Sources:** [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:19-19](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:26-27](), [MCPForUnity/Editor/Helpers/PortManager.cs:26-28](), [MCPForUnity/Editor/Services/ServerManagementService.cs:79-82]()

## HTTP Binding and Security Policies

MCP for Unity implements network security defaults that are **intentionally fail-closed** to prevent unintended exposure of Unity Editor APIs on the network.

### Binding Policies

| Scope | Default Bind Address | Allowed Hosts | Security Flag Required |
|-------|---------------------|---------------|------------------------|
| **HTTP Local** | `127.0.0.1` (IPv4 loopback) | `localhost`, `127.0.0.1` | `AllowLanHttpBind` to bind `0.0.0.0` |
| **HTTP Remote** | N/A (external server) | HTTPS/WSS only | `AllowInsecureRemoteHttp` for plaintext `http://` |

**Sources:** [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:33-34](), [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:123-136]()

### Security Flag Reference

Both security flags are located in the **Advanced Settings** section of the MCP for Unity Editor window and stored in `EditorPrefs`.

#### `AllowLanHttpBind`
**Purpose:** Permits the HTTP Local server to bind on all network interfaces (`0.0.0.0`), allowing devices on the local network to connect to Unity's MCP tools.
**Default:** `false` (loopback-only binding).
**Security implications:** Disabled by default because devices on your LAN may reach MCP tools. Only enable if you trust all devices on the network.
**EditorPrefs Key:** `MCPForUnity.Security.AllowLanHttpBind`

**Sources:** [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:33-33](), [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:123-129]()

#### `AllowInsecureRemoteHttp`
**Purpose:** Permits HTTP Remote connections over plaintext `http://` or `ws://` protocols instead of requiring encrypted `https://` / `wss://`.
**Default:** `false` (HTTPS/WSS required).
**Security implications:** Plaintext HTTP transmits all MCP commands and responses unencrypted.
**EditorPrefs Key:** `MCPForUnity.Security.AllowInsecureRemoteHttp`

**Sources:** [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:34-34](), [MCPForUnity/Editor/Windows/Components/Advanced/McpAdvancedSection.cs:130-136]()

## Stdio Port Management (`PortManager`)

The `PortManager` static class handles dynamic port allocation to support multiple Unity instances.

**Title: Stdio Port Management Architecture**

```mermaid
graph TB
    subgraph "Unity Editor Space"
        McpConn["McpConnectionSection"]
        PM["PortManager"]
        EPrefs["EditorPrefs (UnitySocketPort)"]
        StdioBridgeHost["StdioBridgeHost"]
    end
    
    subgraph "File System (~/.unity-mcp/)"
        PortFile["unity-mcp-port-{hash}.json"]
    end
    
    subgraph "Operating System"
        Socket["TcpListener (IPAddress.Loopback)"]
    end
    
    McpConn -->|"unityPortField.value"| PM
    StdioBridgeHost -->|"GetCurrentPort()"| PM
    StdioBridgeHost -->|"StartAutoConnect()"| PM
    PM -->|"GetPortWithFallback()"| PortFile
    PM -->|"IsPortAvailable()"| Socket
    PM -->|"DiscoverNewPort()"| Socket
    PM -->|"SavePort()"| PortFile
    EPrefs -.->|"Backup Storage"| PM
```

**Sources:** [MCPForUnity/Editor/Helpers/PortManager.cs:18-104](), [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:106-107](), [MCPForUnity/Editor/Services/Transport/Transports/StdioBridgeHost.cs:119-120]()

## HTTP Server Port Management

The `ServerManagementService` manages the lifecycle of the Python HTTP server, which binds to a port specified in the local HTTP URL.

**Title: HTTP Server Port Allocation**

```mermaid
graph TB
    subgraph "Unity Code Entity Space"
        SMS["ServerManagementService"]
        Pfm["PidFileManager"]
        EConf["EditorConfigurationCache"]
    end
    
    subgraph "External Process"
        PyServer["Python FastMCP Server"]
    end
    
    SMS -->|"StartLocalHttpServer()"| PyServer
    SMS -->|"IsLocalHttpServerRunning()"| Pfm
    Pfm -->|"GetPidFilePath(port)"| Pfm
    EConf -->|"HttpBaseUrl"| SMS
```

**Sources:** [MCPForUnity/Editor/Services/ServerManagementService.cs:17-82](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:26-26]()

## Common Port Conflicts and Resolutions

### Symptom: "Port Already in Use" on Unity Startup
**Cause:** Another process or Unity instance is already listening on the configured stdio port. The system provides a retry window to account for domain reloads where the OS hasn't released the socket yet.

**Title: Port Conflict Detection Flow**

```mermaid
flowchart TD
    Start["PortManager.GetPortWithFallback()"]
    CheckAvail["PortManager.IsPortAvailable(port)"]
    BindOK{"Is available?"}
    RetryWindow{"Within BusyPortFallbackWindowSeconds?"}
    CheckOwner["IsPortUsedByMCPForUnity(port)"]
    Discover["DiscoverNewPort()"]
    Success["Use port"]
    
    Start --> CheckAvail
    CheckAvail --> BindOK
    BindOK -->|Yes| Success
    BindOK -->|No| RetryWindow
    RetryWindow -->|Yes| CheckAvail
    RetryWindow -->|No| CheckOwner
    CheckOwner --> Discover
    Discover --> Success
```

**Sources:** [MCPForUnity/Editor/Helpers/PortManager.cs:75-84](), [MCPForUnity/Editor/Helpers/PortManager.cs:139-185]()

**Resolution Steps:**
1. **Automatic:** `PortManager.DiscoverNewPort()` finds the next available port (starting at 6400) and persists it to the hashed config file. [MCPForUnity/Editor/Helpers/PortManager.cs:59-65]()
2. **Manual:** Enter a new port in the "Unity Socket Port" field in the Connection section. [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:106-107]()

### Symptom: HTTP Server Won't Start (Port 8080 Occupied)
**Cause:** Another HTTP server is using the port configured in `EditorPrefKeys.HttpBaseUrl`.
**Resolution:**
1. Update the HTTP URL in the Connection section (e.g., `http://localhost:8081`). [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:104-105]()
2. The `ServerManagementService` will automatically use this port when `StartLocalHttpServer()` is called. [MCPForUnity/Editor/Services/ServerManagementService.cs:20-20]()

### Symptom: Domain Reload Causes "Port in Use" Error
**Cause:** During domain reload, the `TcpListener` from the previous AppDomain might not have fully released the socket.
**Resolution:** The `PortManager` defines `BusyPortFallbackWindowSeconds` (3.0s). The system will retry the existing port for this duration before abandoning it to avoid stranding clients during brief reloads. [MCPForUnity/Editor/Helpers/PortManager.cs:75-84]()
The `StdioBridgeReloadHandler` also plays a role by persisting the intent to resume the stdio bridge after a reload and attempting to restart it with retries. [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:57-61](), [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:133-174]()

## PortManager Reference

| Method | Purpose | Return Value |
|--------|---------|--------------|
| `GetPortWithFallback()` | Retrieve stored port for current project or default (6400) | `int` |
| `DiscoverNewPort()` | Find next available port and persist it | `int` |
| `IsPortAvailable(int)` | Check if port can be bound (uses `ExclusiveAddressUse` on macOS) | `bool` |
| `IsPortUsedByMCPForUnity(int)` | Quick TCP check to see if a listener responds | `bool` |
| `ShouldAbandonBusyPort(double)` | Decide if a port has been busy long enough to trigger fallback | `bool` |

**Sources:** [MCPForUnity/Editor/Helpers/PortManager.cs:42-185]()

## Related Documentation
- **[Connection Issues (11.1)]():** Diagnosing transport startup and health checks.
- **[Server Management (9.4)]():** Lifecycle, PID tracking, and process termination.
- **[Advanced Topics (10)]():** Deep dives into domain reload and preferences.

---

# Page: Client Configuration Issues

# Client Configuration Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/ClaudeCodeConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs)
- [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs](MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs)
- [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs](MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs)
- [MCPForUnity/Editor/Dependencies/DependencyManager.cs](MCPForUnity/Editor/Dependencies/DependencyManager.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/IPlatformDetector.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/IPlatformDetector.cs)
- [MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs](MCPForUnity/Editor/Dependencies/PlatformDetectors/PlatformDetectorBase.cs)
- [MCPForUnity/Editor/Migrations/StdIoVersionMigration.cs](MCPForUnity/Editor/Migrations/StdIoVersionMigration.cs)
- [MCPForUnity/Editor/Services/ClientConfigurationService.cs](MCPForUnity/Editor/Services/ClientConfigurationService.cs)
- [MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs.meta](MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs.meta)
- [MCPForUnity/Editor/Setup/SkillSyncService.cs](MCPForUnity/Editor/Setup/SkillSyncService.cs)
- [MCPForUnity/Editor/Setup/SkillSyncService.cs.meta](MCPForUnity/Editor/Setup/SkillSyncService.cs.meta)
- [MCPForUnity/Editor/Windows/MCPSetupWindow.cs](MCPForUnity/Editor/Windows/MCPSetupWindow.cs)
- [MCPForUnity/Editor/Windows/MCPSetupWindow.uxml](MCPForUnity/Editor/Windows/MCPSetupWindow.uxml)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/GitDetectionTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Helpers/WriteToConfigTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Characterization/ServerManagementServiceCharacterizationTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Characterization/ServerManagementServiceCharacterizationTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/ServerCommandBuilderTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/Server/ServerCommandBuilderTests.cs)
- [website/docs/getting-started/install.md](website/docs/getting-started/install.md)
- [website/docs/guides/troubleshooting.md](website/docs/guides/troubleshooting.md)

</details>



This page covers troubleshooting client configuration problems when connecting AI assistants (Claude, Cursor, VS Code, Codex, etc.) to the Unity MCP Bridge. It focuses on the configurator architecture, status detection logic, and platform-specific requirements for configuration files.

## Overview of Client Configuration

The MCP for Unity system supports multiple client types with different configuration formats (JSON, TOML) and transport modes (Stdio, HTTP). Configuration issues typically stem from:

1.  **Config file path problems**: OS-specific paths, missing directories, or permission issues [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:169-189]().
2.  **Transport mode mismatches**: Client configured for HTTP when Unity uses stdio, or vice versa [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:51-119]().
3.  **Package Source Validation**: Stale package versions or incorrect beta/prerelease tags in the config [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:113-148]().
4.  **Platform-specific requirements**: Windows `SystemRoot` environment variables or shell execution differences [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:65-72]().

Sources: [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:1-15](), [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:169-189]()

## Client Configurator Architecture

The system uses an inheritance-based configurator model to handle the diverse requirements of different AI clients. The `IMcpClientConfigurator` interface defines the contract for detection and setup [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:9-10]().

### Natural Language to Code Entity Space: Configuration

```mermaid
graph TB
    subgraph "UI & Service Layer"
        ConfigSection["McpClientConfigSection"]
        ConfigService["ClientConfigurationService"]
        MCPSetupWindow["MCPSetupWindow"]
    end
    
    subgraph "Configurator Interfaces & Base Classes"
        IMcpClientConfigurator["IMcpClientConfigurator"]
        McpClientConfiguratorBase["McpClientConfiguratorBase"]
        JsonFileMcpConfigurator["JsonFileMcpConfigurator"]
        CodexMcpConfigurator["CodexMcpConfigurator"]
        
        IMcpClientConfigurator <|-- McpClientConfiguratorBase
        McpClientConfiguratorBase <|-- JsonFileMcpConfigurator
        McpClientConfiguratorBase <|-- CodexMcpConfigurator
    end
    
    subgraph "Concrete Configurators"
        ClaudeDesktop["ClaudeDesktopConfigurator"]
        ClaudeCode["ClaudeCodeConfigurator"]
        Codex["CodexConfigurator"]
        Cursor["CursorConfigurator"]
        VSCode["VSCodeConfigurator"]
        Windsurf["WindsurfConfigurator"]

        JsonFileMcpConfigurator <|-- ClaudeDesktop
        JsonFileMcpConfigurator <|-- ClaudeCode
        JsonFileMcpConfigurator <|-- Cursor
        JsonFileMcpConfigurator <|-- VSCode
        JsonFileMcpConfigurator <|-- Windsurf
        CodexMcpConfigurator <|-- Codex
    end
    
    subgraph "Logic & Helpers"
        ConfigJsonBuilder["ConfigJsonBuilder::BuildManualConfigJson()"]
        CodexConfigHelper["CodexConfigHelper::BuildCodexServerBlock()"]
        AssetPathUtil["AssetPathUtility::GetUvxCommandParts()"]
        EditorConfigurationCache["EditorConfigurationCache"]
    end
    
    subgraph "Persistence"
        EditorPrefs["EditorPrefs"]
    end
    
    ConfigSection --> ConfigService
    MCPSetupWindow --> ConfigService
    ConfigService --> IMcpClientConfigurator
    
    JsonFileMcpConfigurator --> ConfigJsonBuilder
    CodexMcpConfigurator --> CodexConfigHelper
    
    ConfigJsonBuilder --> AssetPathUtil
    CodexConfigHelper --> AssetPathUtil
    
    ConfigJsonBuilder --> EditorConfigurationCache
    EditorConfigurationCache --> EditorPrefs
```

**Diagram: Client Configuration Architecture** - Shows how configurators interact with specialized helpers and Unity's persistence layer. The `MCPSetupWindow` uses the `ClientConfigurationService` to manage client configurations.

Sources: [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:17-48](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:152-160](), [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:24-79](), [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:14-28](), [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:18-25](), [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:9-10](), [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:9-19](), [MCPForUnity/Editor/Clients/Configurators/CodexConfigurator.cs:9-15](), [MCPForUnity/Editor/Windows/MCPSetupWindow.uxml:74-87](), [MCPForUnity/Editor/Windows/MCPSetupWindow.cs:105-109]()

## Configuration Status Flow

The `CheckStatus(bool attemptAutoRewrite)` method is the primary entry point for validating client state [MCPForUnity/Editor/Clients/IMcpClientConfigurator.cs:49-49](). It determines if the client is `Configured`, `NotConfigured`, or has a `VersionMismatch`.

### Configuration Status State Machine

```mermaid
stateDiagram-v2
    [*] --> IsInstalled: "Check if client exists"
    IsInstalled --> NotConfigured: "No config folder or file missing"
    IsInstalled --> ReadFile: "Folder exists"
    
    ReadFile --> ParseContent: "File exists"
    
    ParseContent --> ValidateNode: "Check 'unityMCP' node"
    ValidateNode --> Configured: "Matches expected URL/Args"
    ValidateNode --> IncorrectPath: "Mismatch detected (Transport/Version)"
    
    IncorrectPath --> AutoRewrite: "attemptAutoRewrite == true"
    AutoRewrite --> Configured: "Success (File Written)"
    AutoRewrite --> IncorrectPath: "Failure"
```

**Diagram: Configuration Status Detection** - Shows the logic used by `McpClientConfiguratorBase` and its subclasses to determine if a client is correctly pointed at the Unity instance.

Sources: [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:160-179](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:33-37](), [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:42-78]()

## Transport Mode Configuration

The system dynamically builds configuration snippets based on the transport selected in the Unity Editor [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:51-56](). The `ClientConfigurationService.CoerceTransportFor` method handles automatic transport fallback if the user's preferred transport is not supported by a specific client [MCPForUnity/Editor/Services/ClientConfigurationService.cs:91-115]().

### JSON-Based Clients (Cursor, VS Code, Windsurf, Claude Desktop, Claude Code)
The `ConfigJsonBuilder` handles the generation of `mcpServers` (or `servers` for VS Code) blocks [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:148-152]().

| Feature | HTTP Mode (`UseHttpTransport=true`) | Stdio Mode (`UseHttpTransport=false`) |
| :--- | :--- | :--- |
| **Command** | (Removed) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:73-73]() | `uvx` path [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:109-109]() |
| **Args** | (Removed) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:74-74]() | `--from`, package name, `--transport stdio` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:105-110]() |
| **URL** | `http://localhost:8080/rpc` [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:64-65]() | (Removed) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:113-114]() |
| **Headers** | API Key (if Remote Scope) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:77-84]() | (Removed) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:93-93]() |
| **Type** | `http` or `streamableHttp` (Cline) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:100-100]() | `stdio` or `local` (Kilo) [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:118-118]() |

Note that `ClaudeDesktopConfigurator` explicitly declares support for `ConfiguredTransport.Stdio` only [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:41-42](), while `CodexConfigurator` and `CursorConfigurator` support both `Stdio` and `Http` [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:30-37](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:83-86]().

Sources: [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:49-106](), [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:107-123](), [MCPForUnity/Editor/Services/ClientConfigurationService.cs:91-115](), [MCPForUnity/Editor/Clients/Configurators/ClaudeDesktopConfigurator.cs:41-42](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:30-37](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Clients/SupportedTransportsTests.cs:83-86]()

### Codex (TOML-Based)
Codex uses the `CodexConfigHelper` to manage its `.codex/mcp.toml` file [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:18-19]().

| Feature | HTTP Mode | Stdio Mode |
| :--- | :--- | :--- |
| **Field** | `url = "..."` [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:40-40]() | `command = "..."`, `args = [...]` [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:51-63]() |
| **Feature Flag** | `rmcp_client = true` [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:43-43]() | (N/A) |
| **Env** | (N/A) | `SystemRoot` (Windows only) [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:67-72]() |
| **Timeout** | (N/A) | `startup_timeout_sec = 60` [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:75-75]() |

Sources: [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:27-76]()

## Troubleshooting Common Errors

### Config Mismatch Detection
Mismatches are detected when the configuration on disk does not match the current Editor state.

| Issue | Detection Source | Solution |
| :--- | :--- | :--- |
| **URL Mismatch** | `UrlsEqual(a, b)` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:86-106]() | Re-configure to update the port/host. |
| **Stale Package** | `GetExpectedPackageSourceForValidation()` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:113-117]() | Update the client config to match the current Unity package version. |
| **Beta vs Main** | `IsBetaPackageSource(source)` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:126-148]() | Ensure the client is pointed at the correct PyPI/Git branch. |
| **Locked Config** | `EditorPrefs.GetBool(LOCK_CONFIG_KEY)` [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:35-36]() | Disable the "Lock Config" toggle in Advanced Settings. |

Sources: [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:86-106](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:113-148](), [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:32-38]()

### Manual Setup Fallback
If auto-configuration fails (e.g., due to file permissions), the UI provides a manual snippet. This snippet is generated via `ConfigJsonBuilder.BuildManualConfigJson` for JSON clients [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:16-29]() or `CodexConfigHelper.BuildCodexServerBlock` for TOML clients [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:27-84]().

Sources: [MCPForUnity/Editor/Helpers/ConfigJsonBuilder.cs:16-28](), [MCPForUnity/Editor/Helpers/CodexConfigHelper.cs:27-84]()

### WSL2: Connecting Claude Code (Linux) to Unity (Windows)
When running Claude Code from WSL2 and Unity on Windows, the MCP server runs on the Windows side. Claude Code needs to reach it from WSL. This requires port forwarding and configuring Claude Code to use HTTP transport.

1.  **Install the Unity package**: Add `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main` via Unity Package Manager. Change the MCP port to `8090` (or any free port) in Unity settings.
2.  **Install `uv` on Windows**: From an admin PowerShell, run `irm https://astral.sh/uv/install.ps1 | iex`.
3.  **Set up port forwarding from WSL to Windows**: From an admin PowerShell, run:
    ```powershell
    netsh interface portproxy add v4tov4 listenport=8090 listenaddress=0.0.0.0 connectport=8090 connectaddress=127.0.0.1
    New-NetFirewallRule -DisplayName "Unity MCP Server" -Direction Inbound -LocalPort 8090 -Protocol TCP -Action Allow
    ```
4.  **Find your WSL host IP**: From inside WSL, run `cat /etc/resolv.conf | grep nameserver | awk '{print $2}'`. This will output the Windows host IP (e.g., `172.21.48.1`).
5.  **Add the MCP server to Claude Code**: From WSL, using the IP from step 4:
    ```bash
    claude mcp add --transport http UnityMCP http://<YOUR_WSL_HOST_IP>:8090/mcp
    ```
    This uses **HTTP transport**, as the server is on the Windows side.
6.  **Verify**: Start Unity, then start Claude Code. `UnityMCP` should be listed as connected.

Sources: [website/docs/guides/troubleshooting.md:52-124]()

## Diagnostic Steps

1.  **Verify Client Status**: In the `Client Config` section of the MCP window, look for the status indicator [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:85-86]().
2.  **Inspect Config File**: Use the "Open File" button in the `Client Details` foldout to manually inspect the JSON/TOML on disk [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:100-100]().
3.  **Check Path Resolvers**: Ensure `uvx` is found using `GetUvxPathOrError()` [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:56-64]().
4.  **Atomic Write Validation**: Ensure the config file isn't corrupted; the system uses `WriteAtomicFile` to prevent partial writes [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:114-114]().

Sources: [MCPForUnity/Editor/Windows/Components/ClientConfig/McpClientConfigSection.cs:105-152](), [MCPForUnity/Editor/Helpers/McpConfigurationHelper.cs:114-114](), [MCPForUnity/Editor/Clients/McpClientConfiguratorBase.cs:56-64]()

---

# Page: Compilation and Validation Errors

# Compilation and Validation Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/compile-check.yml](.github/workflows/compile-check.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [MCPForUnity/Editor/Helpers/Response.cs.meta](MCPForUnity/Editor/Helpers/Response.cs.meta)
- [MCPForUnity/Editor/MCPForUnity.Editor.asmdef](MCPForUnity/Editor/MCPForUnity.Editor.asmdef)
- [MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs](MCPForUnity/Editor/Setup/McpForUnitySkillInstaller.cs)
- [MCPForUnity/Editor/Setup/RoslynInstaller.cs](MCPForUnity/Editor/Setup/RoslynInstaller.cs)
- [MCPForUnity/Editor/Setup/RoslynInstaller.cs.meta](MCPForUnity/Editor/Setup/RoslynInstaller.cs.meta)
- [MCPForUnity/Editor/Tools/ExecuteCode.cs](MCPForUnity/Editor/Tools/ExecuteCode.cs)
- [MCPForUnity/Editor/Tools/Vfx/VfxGraphAssets.cs](MCPForUnity/Editor/Tools/Vfx/VfxGraphAssets.cs)
- [MCPForUnity/Editor/Windows/Components/Resources/McpResourcesSection.uxml](MCPForUnity/Editor/Windows/Components/Resources/McpResourcesSection.uxml)
- [MCPForUnity/Runtime/MCPForUnity.Runtime.asmdef](MCPForUnity/Runtime/MCPForUnity.Runtime.asmdef)
- [Server/src/cli/__init__.py](Server/src/cli/__init__.py)
- [Server/src/cli/commands/__init__.py](Server/src/cli/commands/__init__.py)
- [Server/src/cli/commands/asset.py](Server/src/cli/commands/asset.py)
- [Server/src/cli/commands/audio.py](Server/src/cli/commands/audio.py)
- [Server/src/cli/commands/code.py](Server/src/cli/commands/code.py)
- [Server/src/services/tools/execute_code.py](Server/src/services/tools/execute_code.py)
- [Server/tests/test_execute_code.py](Server/tests/test_execute_code.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Setup/RoslynAsmdefReferenceTests.cs.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ExecuteCodeTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ExecuteCodeTests.cs)
- [tools/compile-check.sh](tools/compile-check.sh)
- [tools/compile-defines.txt](tools/compile-defines.txt)
- [tools/compile-refs/Editor.txt](tools/compile-refs/Editor.txt)
- [tools/compile-refs/Runtime.txt](tools/compile-refs/Runtime.txt)

</details>



## Purpose and Scope

This page covers troubleshooting script compilation errors and validation failures in Unity MCP. It explains how the system detects compilation issues, validates C# scripts using Roslyn, and handles common error scenarios encountered when using tools like `manage_script` and `execute_code`.

**Related pages:**
- For script editing operations, see [5.4 Script Management]()
- For compilation state tracking, see [4.4 Editor State Management]()
- For test execution failures, see [11.5 Test Execution Issues]()

---

## Unity Compilation System Overview

Unity MCP integrates with Unity's compilation pipeline to detect and report script errors. The system tracks compilation state and provides validation through Roslyn integration to prevent broken scripts from being saved to disk.

### Compilation State Tracking

```mermaid
graph TB
    subgraph "Unity Editor Space"
        [CompilationPipeline] --> [EditorStateCache]
        [AssemblyReloadEvents] --> [EditorStateCache]
    end

    subgraph "Code Entity Space"
        [ManageScript.cs] --> [ValidationLogic]
        [ExecuteCode.cs] --> [CompilationLogic]
        [preflight.py] --> [editor/state]
    end

    subgraph "Python Server Space"
        [manage_script.py] --> [ManageScript.cs]
        [execute_code.py] --> [ExecuteCode.cs]
    end

    [EditorStateCache] -- "IsCompiling" --> [ManageScript.cs]
    [EditorStateCache] -- "HasErrors" --> [ManageScript.cs]
    [preflight.py] -- "wait_for_no_compile" --> [EditorStateCache]
```

Sources: [CLAUDE.md:46-47](), [Server/src/services/tools/execute_code.py:21-22](), [Server/src/services/tools/execute_code.py:68-92]()

---

## Script Validation Architecture

Unity MCP uses Roslyn (`Microsoft.CodeAnalysis`) to validate C# scripts without requiring a full Unity domain reload. This provides fast feedback on syntax errors and semantic problems during the `script_apply_edits` or `create_script` workflow.

### Validation Flow

```mermaid
sequenceDiagram
    participant Client as AI Client
    participant Server as Python Server (execute_code.py)
    participant Unity as Unity Editor (ExecuteCode.cs)
    participant Roslyn as RoslynCompiler (USE_ROSLYN)

    Client->>Server: execute_code(code, compiler="roslyn")
    Server->>Unity: execute_code {action: "execute", compiler: "roslyn"}

    Unity->>Unity: CheckBlockedPatterns(code)

    alt Safety Violation
        Unity-->>Server: ErrorResponse("Blocked pattern detected")
    else Safe
        Unity->>Roslyn: CompileAndExecute(code, compiler)
        Roslyn->>Roslyn: Microsoft.CodeAnalysis.CSharp.dll
        Roslyn-->>Unity: Result/Diagnostics
        Unity-->>Server: SuccessResponse/ErrorResponse
    end

    Server-->>Client: JSON-RPC Response
```

Sources: [MCPForUnity/Editor/Tools/ExecuteCode.cs:57-83](), [MCPForUnity/Editor/Tools/ExecuteCode.cs:99-105](), [Server/src/services/tools/execute_code.py:61-66]()

### Validation Levels and Fallbacks

The system implements different validation strategies based on the availability of the Roslyn compiler services.

| Level | Description | Implementation |
|-------|-------------|----------------|
| **Basic** | Balanced delimiters and structural check | Internal stack-based `CheckBalancedDelimiters` |
| **Standard/Strict** | Full C# compiler diagnostics | Requires `USE_ROSLYN` define and DLLs |

Without Roslyn, the system falls back to basic structural validation, checking for balanced braces and parentheses to ensure the AI hasn't generated truncated code.

Sources: [MCPForUnity/Editor/Tools/ExecuteCode.cs:118]()

### Roslyn Installation and Setup

Advanced validation and the `execute_code` tool's Roslyn backend require the installation of `Microsoft.CodeAnalysis` DLLs and the definition of a scripting symbol.

**Installation Guide:**
1. **DLL Installation:** Use the `RoslynInstaller` to download required NuGet packages including `Microsoft.CodeAnalysis.CSharp` (v4.12.0) and `System.Runtime.CompilerServices.Unsafe` (v6.0.0) [MCPForUnity/Editor/Setup/RoslynInstaller.cs:15-25]().
2. **Define Symbol:** Add `USE_ROSLYN` to **Player Settings > Scripting Define Symbols** to enable advanced syntax validation.
3. **Location:** DLLs are placed in `Assets/Plugins/Roslyn` [MCPForUnity/Editor/Setup/RoslynInstaller.cs:13]().

Sources: [MCPForUnity/Editor/Setup/RoslynInstaller.cs:11-25](), [MCPForUnity/Editor/Setup/RoslynInstaller.cs:119-131]()

---

## Runtime Code Execution Errors

The `execute_code` tool allows for in-memory compilation and execution of C# snippets. This tool features its own validation and safety layer to protect the Editor process.

### Safety Checks and Blocked Patterns
To prevent destructive operations, `ExecuteCode` performs string-based pattern matching before execution unless `safety_checks` is explicitly disabled [MCPForUnity/Editor/Tools/ExecuteCode.cs:117-125]().

| Blocked Pattern | Reason |
|-----------------|--------|
| `System.IO.File.Delete` | Prevents file deletion [MCPForUnity/Editor/Tools/ExecuteCode.cs:66]() |
| `EditorApplication.Exit` | Prevents closing the editor [MCPForUnity/Editor/Tools/ExecuteCode.cs:70]() |
| `Process.Start` | Prevents external process execution [MCPForUnity/Editor/Tools/ExecuteCode.cs:71]() |
| `while(true)` | Prevents editor freezes (infinite loops) [MCPForUnity/Editor/Tools/ExecuteCode.cs:72-75]() |

Sources: [MCPForUnity/Editor/Tools/ExecuteCode.cs:63-77](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ExecuteCodeTests.cs:161-185]()

### Execution Result Mapping

```mermaid
graph LR
    subgraph "ExecuteCode.cs Logic"
        [HandleExecute] --> [CheckBlockedPatterns]
        [CheckBlockedPatterns] -- "Clean" --> [CompileAndExecute]
        [CompileAndExecute] --> [WrapUserCode]
    end

    subgraph "Code Entity Space"
        [WrapUserCode] -- "Adds" --> [MCPDynamicCode Class]
        [CompileAndExecute] -- "Uses" --> [RoslynCompiler.cs]
    end

    subgraph "Output Space"
        [SuccessResponse] -- "{result, elapsedMs}" --> [Client]
        [ErrorResponse] -- "{Compilation failed, errors}" --> [Client]
    end

    [CheckBlockedPatterns] -- "Violation" --> [ErrorResponse]
    [CompileAndExecute] -- "Exception" --> [ErrorResponse]
```

Sources: [MCPForUnity/Editor/Tools/ExecuteCode.cs:108-142](), [MCPForUnity/Editor/Tools/ExecuteCode.cs:181-185](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/ExecuteCodeTests.cs:116-123]()

---

## Common Error Scenarios

### 1. Refresh Timing and Domain Reloads
When scripts are modified, Unity triggers a domain reload. If an MCP tool is called during this window, it may fail or return stale data.
- **Resolution:** Use `refresh_unity` and wait for the compilation to finish.
- **Implementation:** `ExecuteCode` resets its compiler cache on domain reload via `[InitializeOnLoadMethod]` to ensure assembly references are fresh [MCPForUnity/Editor/Tools/ExecuteCode.cs:55-62]().

Sources: [MCPForUnity/Editor/Tools/ExecuteCode.cs:55-62]()

### 2. Duplicate Method Signatures
The `ManageScript` validation logic specifically checks for duplicate method signatures, which is a common error when AI agents append code rather than replacing it.
- **Detection:** The system parses the script to identify method signatures and flags duplicates.

### 3. Missing Dependencies (Roslyn)
If `execute_code` is called with the `roslyn` compiler option but the DLLs are missing, the tool will fail or fall back to `codedom` (which only supports C# 6) [Server/src/services/tools/execute_code.py:61-66]().
- **Verification:** Use `RoslynInstaller.IsInstalled()` to check if the required assemblies exist in the project [MCPForUnity/Editor/Setup/RoslynInstaller.cs:27-57]().

Sources: [MCPForUnity/Editor/Setup/RoslynInstaller.cs:27-57](), [Server/src/services/tools/execute_code.py:61-66]()

### 4. Path Resolution Failures
The `ManageScript` tool validates that all operations occur within the `Assets/` directory to prevent directory traversal attacks.
- **Security:** `TryResolveUnderAssets` checks for reparse points/symlinks and ensures the final path is contained within the project data path.

### 5. Preflight Guards
Server-side tools use the `preflight()` function to check the `editor/state` resource before execution. If Unity is currently compiling, the tool will return an error or wait, depending on configuration.

Sources: [CLAUDE.md:146-149]()

---

# Page: Test Execution Issues

# Test Execution Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCPForUnity/Editor/Helpers/ToolParams.cs](MCPForUnity/Editor/Helpers/ToolParams.cs)
- [MCPForUnity/Editor/Services/ITestRunnerService.cs](MCPForUnity/Editor/Services/ITestRunnerService.cs)
- [MCPForUnity/Editor/Services/TestJobManager.cs](MCPForUnity/Editor/Services/TestJobManager.cs)
- [MCPForUnity/Editor/Services/TestRunnerNoThrottle.cs](MCPForUnity/Editor/Services/TestRunnerNoThrottle.cs)
- [MCPForUnity/Editor/Services/TestRunnerService.cs](MCPForUnity/Editor/Services/TestRunnerService.cs)
- [MCPForUnity/Editor/Tools/GetTestJob.cs](MCPForUnity/Editor/Tools/GetTestJob.cs)
- [MCPForUnity/Editor/Tools/RunTests.cs](MCPForUnity/Editor/Tools/RunTests.cs)
- [Server/src/cli/commands/editor.py](Server/src/cli/commands/editor.py)
- [Server/src/services/tools/run_tests.py](Server/src/services/tools/run_tests.py)
- [Server/src/utils/focus_nudge.py](Server/src/utils/focus_nudge.py)
- [Server/tests/integration/test_run_tests_async.py](Server/tests/integration/test_run_tests_async.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TestJobManagerInitTimeoutTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TestJobManagerInitTimeoutTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/PlayMode.meta](TestProjects/UnityMCPTests/Assets/Tests/PlayMode.meta)
- [TestProjects/UnityMCPTests/Assets/Tests/PlayMode/MCPForUnityTests.PlayMode.asmdef](TestProjects/UnityMCPTests/Assets/Tests/PlayMode/MCPForUnityTests.PlayMode.asmdef)
- [docs/development/README-DEV-zh.md](docs/development/README-DEV-zh.md)

</details>



**Purpose**: This page documents implementation details and diagnostic procedures for Unity Test Framework integration via MCP tools (`run_tests`, `get_test_job`). It covers async test job polling, OS-level throttling mitigation, domain reload resilience, and CI-specific troubleshooting.

---

## Test Execution Architecture

The test system bridges the asynchronous Unity Test Runner API with the synchronous-wait expectations of MCP clients. It uses a job-based polling pattern where `run_tests` starts a background task and returns a `job_id` immediately, allowing the client to poll for status without timing out.

### Test Job Data Flow

The following diagram illustrates the relationship between the Python tool layer and the Unity C# service layer during a test run.

**Test Execution Component Mapping**
```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "Server/src/services/tools/run_tests.py"
    participant Tool as "MCPForUnity/Editor/Tools/RunTests.cs"
    participant Manager as "MCPForUnity/Editor/Services/TestJobManager.cs"
    participant Runner as "MCPForUnity/Editor/Services/TestRunnerService.cs"
    participant API as "UnityEditor.TestTools.TestRunner.Api"

    Client->>Server: run_tests(mode="PlayMode")
    Server->>Tool: HandleCommand(params)
    Tool->>Manager: StartJob(mode, filters, initTimeout)
    Manager->>Runner: RunTestsAsync(mode, filters)
    Runner->>API: Execute(ExecutionSettings)
    Manager-->>Tool: jobId
    Tool-->>Server: RunTestsStartResponse(job_id)
    Server-->>Client: job_id
    
    loop Polling
        Client->>Server: get_test_job(job_id)
        Server->>Manager: GetJob(job_id)
        Manager-->>Server: TestJob (Status, Progress, Result)
        Server-->>Client: GetTestJobResponse
    end
```
**Sources**: [Server/src/services/tools/run_tests.py:154-177](), [MCPForUnity/Editor/Tools/RunTests.cs:15-58](), [MCPForUnity/Editor/Services/TestJobManager.cs:264-322](), [MCPForUnity/Editor/Services/TestRunnerService.cs:188-214]()

---

## State and Persistence Issues

### Tests Already Running Error
Unity's Test Runner API allows only one active execution. `TestJobManager` enforces this by tracking a static `_currentJobId` [MCPForUnity/Editor/Services/TestJobManager.cs:65](). If a new job is requested while one is active, it returns a `tests_running` error [MCPForUnity/Editor/Tools/RunTests.cs:63-66]().

### SessionState Persistence
To survive domain reloads (e.g., script compilation triggered mid-test), `TestJobManager` serializes the current job state to Unity's `SessionState` [MCPForUnity/Editor/Services/TestJobManager.cs:60-61]().

**State Restoration Logic**:
1.  **Serialization**: The `PersistToSessionState` method converts the job dictionary to JSON [MCPForUnity/Editor/Services/TestJobManager.cs:210-262]().
2.  **Restoration**: The static constructor calls `TryRestoreFromSessionState` [MCPForUnity/Editor/Services/TestJobManager.cs:68-72]().
3.  **Orphan Detection**: If a job is restored in a `Running` state but has not been updated for a period exceeding its timeout, it is marked as `Failed` [MCPForUnity/Editor/Services/TestJobManager.cs:182-200]().

**Sources**: [MCPForUnity/Editor/Services/TestJobManager.cs:49-145](), [MCPForUnity/Editor/Services/TestJobManager.cs:163-208]()

---

## Initialization and Stalling

### Custom Initialization Timeouts
PlayMode tests often require a domain reload before execution begins. If the test runner doesn't start within a specific window, the job is marked as failed. `TestJobManager` supports a per-job `InitTimeoutMs` [MCPForUnity/Editor/Services/TestJobManager.cs:43]().

-   **Default**: 15 seconds [MCPForUnity/Editor/Services/TestJobManager.cs:54]().
-   **Recommended for PlayMode**: 120,000ms (2 minutes) [Server/src/services/tools/run_tests.py:172]().
-   **Hard Cap**: 10 minutes [MCPForUnity/Editor/Services/TestJobManager.cs:55]().

**Sources**: [MCPForUnity/Editor/Services/TestJobManager.cs:53-55](), [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Services/TestJobManagerInitTimeoutTests.cs:70-98]()

### Background Throttling and Focus Nudging
Unity severely throttles its update loop when backgrounded, which can stall tests. The system uses two mitigation strategies:

1.  **TestRunnerNoThrottle**: A service that temporarily sets `ApplicationIdleTime` to 0 and `InteractionMode` to 1 in `EditorPrefs` to prevent internal throttling [MCPForUnity/Editor/Services/TestRunnerNoThrottle.cs:42-149]().
2.  **Focus Nudging**: The Python server's `get_test_job` tool can trigger a `nudge_unity_focus` call if it detects `stuck_suspected: true` [Server/src/services/tools/run_tests.py:217-224]().

**Focus Nudge Implementation**
```mermaid
graph TD
    Poll["get_test_job(wait_timeout)"] --> CheckStall{"Stall Detected?"}
    CheckStall -- "No Progress > 10s" --> PlatformCheck{"Platform?"}
    PlatformCheck -- "Darwin" --> AppleScript["osascript: activate Unity"]
    PlatformCheck -- "Windows" --> Win32["PowerShell: SetForegroundWindow"]
    PlatformCheck -- "Linux" --> X11["xdotool windowactivate"]
    AppleScript --> Restore["Restore original focus"]
    Win32 --> Restore
    X11 --> Restore
```
**Sources**: [Server/src/utils/focus_nudge.py:67-77](), [Server/src/utils/focus_nudge.py:135-174](), [Server/src/services/tools/run_tests.py:199-246]()

---

## Domain Reload Interference

### PlayMode Options Guard
When running tests, the system may need to modify `EditorSettings.enterPlayModeOptions`. To ensure these are restored even if Unity crashes or the domain reloads unexpectedly, `PlayModeOptionsGuard` uses a dual-persistence strategy:
1.  **SessionState**: Survives reloads within the same session [MCPForUnity/Editor/Services/TestRunnerService.cs:50-53]().
2.  **Marker File**: A file in `Library/MCPPlayModeOptionsBackup.txt` that survives editor crashes [MCPForUnity/Editor/Services/TestRunnerService.cs:34-58]().

**Sources**: [MCPForUnity/Editor/Services/TestRunnerService.cs:26-44](), [MCPForUnity/Editor/Services/TestRunnerService.cs:99-140]()

### Transport Bridge Resumption
Test execution often triggers assembly reloads which terminate active transport connections. The bridge uses specific handlers to resume after these reloads:
-   **StdioBridgeReloadHandler**: Persists a resume intent in `EditorPrefs` [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:61](). It attempts to restart the bridge via `StdioBridgeHost` after the reload [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:91-131]().
-   **HttpBridgeReloadHandler**: Uses `SessionState` to track resume intent, ensuring that the bridge restarts only within the same editor process [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:21-81]().

**Sources**: [MCPForUnity/Editor/Services/StdioBridgeReloadHandler.cs:17-131](), [MCPForUnity/Editor/Services/HttpBridgeReloadHandler.cs:14-126]()

---

## CI and Headless Execution

### Unity Test Integration
The CI system validates test execution using the Unity Test Framework. EditMode and PlayMode tests can be triggered via CLI for headless environments.

**CI Test Execution Logic**
| Component | Responsibility |
| :--- | :--- |
| `run_tests` | Starts async test run with `destructiveHint` [Server/src/services/tools/run_tests.py:146-153]() |
| `get_test_job` | Polls results and handles stuck job detection [Server/src/services/tools/run_tests.py:178-210]() |
| `TestRunnerNoThrottle` | Prevents background stalls in headless mode [MCPForUnity/Editor/Services/TestRunnerNoThrottle.cs:28-61]()

**Sources**: [Server/src/services/tools/run_tests.py:1-246](), [MCPForUnity/Editor/Services/TestRunnerNoThrottle.cs:28-61]()

---

## Diagnostic Procedures

### Manual Recovery
If a job becomes permanently stuck (e.g., due to a native crash that corrupted `SessionState`), the `run_tests` tool provides a `clear_stuck` action [MCPForUnity/Editor/Tools/RunTests.cs:23-30]().

```python
# Clear a stuck job via MCP tool
run_tests(clear_stuck=True)
```

This calls `TestJobManager.ClearStuckJob()`, which resets the internal `_currentJobId` and updates the job status to `Failed` [MCPForUnity/Editor/Services/TestJobManager.cs:95-120](). The `clear_stuck` parameter is specifically handled early in the `run_tests` Python tool to bypass preflight checks that might otherwise prevent it from running if a test is already considered active [Server/src/services/tools/run_tests.py:182-192](), [Server/tests/integration/test_run_tests_async.py:121-138]().

### Polling with wait_timeout
The `get_test_job` tool in the Python server supports a `wait_timeout` parameter. This moves the polling logic from the AI client to the Python server, reducing network noise and allowing the server to perform focus nudges automatically [Server/src/services/tools/run_tests.py:178-182]().

**Sources**: [Server/src/services/tools/run_tests.py:199-246](), [MCPForUnity/Editor/Services/TestJobManager.cs:95-120](), [Server/src/services/tools/run_tests.py:182-192](), [Server/tests/integration/test_run_tests_async.py:121-138]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/unity-mcp-skill/SKILL.md](.claude/skills/unity-mcp-skill/SKILL.md)
- [.claude/skills/unity-mcp-skill/references/tools-reference.md](.claude/skills/unity-mcp-skill/references/tools-reference.md)
- [.claude/skills/unity-mcp-skill/references/workflows.md](.claude/skills/unity-mcp-skill/references/workflows.md)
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
- [unity-mcp-skill/SKILL.md](unity-mcp-skill/SKILL.md)
- [unity-mcp-skill/references/tools-reference.md](unity-mcp-skill/references/tools-reference.md)
- [unity-mcp-skill/references/workflows.md](unity-mcp-skill/references/workflows.md)

</details>



This glossary defines the technical terminology, domain-specific jargon, and architectural concepts used within the **MCP for Unity** codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level Model Context Protocol (MCP) concepts and their specific implementation within the Unity Editor and Python server environment.

## 1. Core Protocol & System Terms

### Model Context Protocol (MCP)
The open standard that enables AI models to interact with external tools and data sources. In this project, it allows LLMs to control the Unity Editor [Server/README.md:10-11]().

### MCP Bridge
The collective system (Unity Package + Python Server) that facilitates communication between an AI Client and the Unity Editor [MCPForUnity/package.json:4-5]().

### Transport
The communication layer used for JSON-RPC messages. Supported modes include:
*   **Stdio**: Standard input/output, typically used for local CLI tools like `claude-code` [Server/README.md:42-59]().
*   **HTTP/WebSocket**: Used for web-based or remote connections (e.g., Cursor, VS Code) [Server/README.md:28-40](). The `WebSocketTransportClient` in Unity handles the client-side WebSocket connection [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:25-26]().

### Unity Instance
A single running process of the Unity Editor. Each instance is identified by its project name and a unique hash [Server/README.md:136-137]().

### Multi-Instance Routing
The capability of the Python server to direct commands to specific Unity Editors when multiple projects are open simultaneously. This is managed by the `UnityInstanceMiddleware` [Server/src/main.py:2-5]().

### Remote-Hosted Mode
A server configuration (`--http-remote-hosted`) that enables API key authentication via an external validation URL and isolates Unity sessions per user [Server/README.md:126-131]().

---
**Sources:** [Server/README.md:10-11](), [MCPForUnity/package.json:4-5](), [Server/README.md:42-59](), [Server/README.md:28-40](), [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:25-26](), [Server/README.md:136-137](), [Server/src/main.py:2-5](), [Server/README.md:126-131]()

## 2. Tool & Resource Vocabulary

### Tool
An executable function exposed to the AI, such as `manage_gameobject` or `create_script` [manifest.json:31-204](). Tools are registered via the `@mcp_for_unity_tool` decorator in Python [Server/src/main.py:8-9]() and handled by the `CommandRegistry` in C#.

### Resource
Read-only data provided to the AI via URIs (e.g., `mcpforunity://project/info`). Used to provide context before tool execution [unity-mcp-skill/references/tools-reference.md:28-30]().

### Batch Execution
The practice of grouping multiple Unity operations into a single request using the `batch_execute` tool to minimize cross-process latency [manifest.json:37-39](). It is non-transactional [unity-mcp-skill/references/tools-reference.md:76-76]().

### Preflight Guard
A server-side validation system that protects tools from running during sensitive Editor states (compilation, asset import, or test execution). Controlled via options like `wait_for_no_compile` and `requires_no_tests`.

### Custom Tools
Project-specific C# scripts that extend the MCP capability without modifying the core package. These are invoked via `execute_custom_tool` [manifest.json:53-55]().

### Asset Gen Tools
A specialized tool group (`asset_gen`) for AI-driven creation of 3D models, textures, and audio, integrating with providers like Fal, Meshy, and Tripo [manifest.json:157-159]().

### Blender-to-Unity Skill
A specialized workflow and set of heuristics for handling the import and optimization of assets generated in external tools (like Blender) into the Unity environment.

---
**Sources:** [manifest.json:31-204](), [Server/src/main.py:8-9](), [unity-mcp-skill/references/tools-reference.md:28-30](), [manifest.json:37-39](), [unity-mcp-skill/references/tools-reference.md:76-76](), [manifest.json:53-55](), [manifest.json:157-159]()

## 3. Implementation Concepts

### Configurator Ecosystem
A suite of classes (e.g., `JsonFileMcpConfigurator`, `ClaudeCliMcpConfigurator`) responsible for detecting AI clients and writing the necessary JSON configuration to their respective directories [MCPForUnity/Editor/Setup/SetupWindowService.cs:1-10]().

### SecureKeyStore
The system for storing AI provider API keys (Fal, Sketchfab, etc.) at rest using OS-native credential stores like macOS Keychain or Windows Credential Manager.

### AssetGenJobManager
A C# service that manages the lifecycle of asynchronous asset generation requests, including polling for completion and triggering the import pipeline.

### Domain Reload
A Unity Editor event where the C# AppDomain is reset. The bridge handles this via the `HttpBridgeReloadHandler` or `StdioBridgeHost` to maintain state.

### Telemetry
Anonymous usage data collected to improve reliability, managed by the `TelemetryCollector` and recorded via `record_telemetry` [Server/src/main.py:9-9]().

---
**Sources:** [MCPForUnity/Editor/Setup/SetupWindowService.cs:1-10](), [Server/src/main.py:9-9]()

## 4. Mapping: Natural Language to Code Entity

The following diagrams illustrate how abstract concepts or natural language requests map to specific classes and files within the codebase.

### Diagram 1: Request Lifecycle (Natural Language to Code)
This diagram shows how a user's intent travels from the AI client through the Python server into the Unity C# logic.

```mermaid
graph TD
    User["User: 'Create a cube'"] -- "Natural Language" --> Client["AI Client (Claude/Cursor)"]
    Client -- "MCP JSON-RPC (tools/call)" --> PyServer["main.py (FastMCP Server)"]
    
    subgraph "Python Logic Space"
        PyServer --> ToolReg["src/services/tools.py (register_all_tools)"]
        ToolReg --> Dispatch["src/transport/plugin_hub.py (PluginHub)"]
    end
    
    Dispatch -- "WebSocket/HTTP" --> UnityBridge["MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs"]
    
    subgraph "Unity C# Entity Space"
        UnityBridge --> CmdReg["MCPForUnity/Editor/Services/CommandRegistry.cs"]
        CmdReg --> Dispatcher["MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs"]
        Dispatcher --> ToolHandler["MCPForUnity/Editor/Tools/GameObjectHandler.cs (manage_gameobject)"]
    end
    
    ToolHandler -- "Unity API" --> Scene["UnityEngine.GameObject.CreatePrimitive"]
```
**Sources:** [Server/src/main.py:8-12](), [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:25-48](), [manifest.json:101-103]()

### Diagram 2: Asset Generation Workflow
This diagram maps the high-level "Generate 3D Model" request to the specific provider adapters and job management classes.

```mermaid
graph LR
    subgraph "User Intent"
        A["'Generate a 3D tree'"]
    end

    subgraph "Server Side (Python)"
        A --> Tool["src/services/tools/asset_gen.py (@mcp_for_unity_tool)"]
        Tool --> SKS["src/services/api_key_service.py (ApiKeyService)"]
    end

    subgraph "Unity Side (C#)"
        Tool -- "JSON-RPC" --> JobMgr["MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs"]
        JobMgr --> Adapter["MCPForUnity/Editor/Services/AssetGen/Providers/IProviderAdapter.cs"]
        Adapter --> Import["MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs"]
    end
```
**Sources:** [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:1-10](), [MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs:1-10](), [MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs:1-10]()

## 5. Summary Table of Key Tools

| Tool Name | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `manage_build` | Triggers Unity player builds and platform switching [manifest.json:89-91]() | `action`, `buildTarget`, `scenes` |
| `manage_physics` | Configures 2D/3D physics settings and queries [manifest.json:121-123]() | `action`, `layer`, `force` |
| `manage_profiler` | Controls memory snapshots and frame timing [manifest.json:133-135]() | `action`, `sampleCount` |
| `execute_code` | Runs arbitrary C# strings in the Editor [manifest.json:57-59]() | `code` |
| `unity_docs` | Fetches Unity ScriptReference and Manual pages [manifest.json:193-195]() | `action`, `query`, `version` |
| `manage_animation` | Controls Animators and AnimationClips [manifest.json:81-83]() | `action`, `controllerPath` |
| `asset_gen` | AI-powered generation of 3D/2D/Audio assets [manifest.json:157-159]() | `provider`, `prompt`, `type` |

---
**Sources:** [manifest.json:31-204](), [unity-mcp-skill/references/tools-reference.md:1-25]()