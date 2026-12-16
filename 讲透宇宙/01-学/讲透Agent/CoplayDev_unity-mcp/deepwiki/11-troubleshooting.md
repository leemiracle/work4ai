<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 11 Troubleshooting · fetched 2026-11-13 -->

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

