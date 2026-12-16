<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 4 Unity Editor Components · fetched 2026-11-13 -->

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

