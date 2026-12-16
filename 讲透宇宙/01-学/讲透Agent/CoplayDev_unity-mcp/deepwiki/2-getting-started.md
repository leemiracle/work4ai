<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 2 Getting Started · fetched 2026-11-13 -->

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

