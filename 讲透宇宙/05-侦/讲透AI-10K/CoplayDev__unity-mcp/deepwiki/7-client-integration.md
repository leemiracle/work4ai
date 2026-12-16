<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 7 Client Integration · fetched 2026-11-19 -->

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

