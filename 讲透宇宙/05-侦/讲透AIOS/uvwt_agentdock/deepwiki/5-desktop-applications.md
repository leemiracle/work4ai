<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 5 Desktop Applications · fetched 2026-11-16 -->

# Desktop Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/macos/AgentDockApp/Sources/AppDelegate.swift](desktop/macos/AgentDockApp/Sources/AppDelegate.swift)
- [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift](desktop/macos/AgentDockApp/Sources/SetupWindowController.swift)
- [desktop/windows/control-panel/App.xaml.cs](desktop/windows/control-panel/App.xaml.cs)
- [desktop/windows/control-panel/MainWindow.xaml](desktop/windows/control-panel/MainWindow.xaml)
- [desktop/windows/control-panel/MainWindow.xaml.cs](desktop/windows/control-panel/MainWindow.xaml.cs)
- [desktop/windows/control-panel/Models/RuntimeModels.cs](desktop/windows/control-panel/Models/RuntimeModels.cs)
- [desktop/windows/control-panel/Services/RuntimeService.cs](desktop/windows/control-panel/Services/RuntimeService.cs)
- [packaging/macos/build-app.sh](packaging/macos/build-app.sh)

</details>



The AgentDock platform provides native desktop applications for macOS and Windows. These applications serve as the primary management interface for the end-user, providing a graphical UI to control the background `agentdock` service, manage Cloudflare tunnels, configure Model Context Protocol (MCP) settings, and monitor health status.

While the core runtime is written in Go, the desktop applications are built using platform-native frameworks (Swift for macOS, WPF/.NET 8 for Windows) to ensure seamless integration with system features like menu bars, system trays, and secure credential storage (Keychain and DPAPI).

### System Overview

The desktop applications act as orchestrators for the underlying `agentdock` binary. They communicate with the service via HTTP health checks [desktop/windows/control-panel/Services/RuntimeService.cs:85-86]() and manage its lifecycle using platform-specific service managers (e.g., `SMAppService` on macOS [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:67-70]() or Scheduled Tasks on Windows [desktop/windows/control-panel/App.xaml.cs:44-49]()).

#### Application Architecture Mapping

The following diagram bridges the high-level GUI concepts to the underlying code entities:

```mermaid
graph TD
    subgraph "GUI Layer (Native)"
        macOS["macOS Menu Bar (Swift)"]
        WinCP["Windows Control Panel (WPF)"]
    end

    subgraph "Code Entity Space"
        AppDelegate["AppDelegate.swift"]
        ServiceController["ServiceController.swift"]
        MainWindow["MainWindow.xaml.cs"]
        RuntimeService["RuntimeService.cs"]
    end

    subgraph "Core Service"
        CoreBinary["agentdock (Go)"]
        Manifest["runtime.json"]
    end

    macOS --> AppDelegate
    AppDelegate --> ServiceController
    WinCP --> MainWindow
    MainWindow --> RuntimeService
    
    ServiceController --> CoreBinary
    RuntimeService --> CoreBinary
    RuntimeService -.-> Manifest
    ServiceController -.-> Manifest
```
**Sources:** [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:5-17](), [desktop/windows/control-panel/MainWindow.xaml.cs:15-21](), [desktop/windows/control-panel/Services/RuntimeService.cs:38-42]()

---

## macOS Menu Bar App

The macOS application is a Swift-based utility that resides in the system menu bar. It focuses on background service persistence and providing quick access to MCP connection details.

*   **Lifecycle Management:** Managed by `AppDelegate`, which handles background launching (`--background` flag) and status polling [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:8-11]().
*   **Service Control:** Uses `ServiceController` to interact with the `agentdock` binary and manage background registration via `SMAppService` [desktop/macos/AgentDockApp/Sources/AppDelegate.swift:67-70]().
*   **Configuration UI:** The `SetupWindowController` provides a tabbed interface for switching between tunnel modes (Local, Quick, Named) and managing NexusDock pairing [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:11-21]().
*   **Permissions:** Includes a dedicated `DesktopPermissionsWindowController` to guide users through granting necessary macOS permissions (Screen Recording, Accessibility, etc.) [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:78-78]().

For details, see [macOS Menu Bar App](#5.1).

**Sources:** [desktop/macos/AgentDockApp/Sources/AppDelegate.swift](), [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift]()

---

## Windows Control Panel & Tray

The Windows implementation is a .NET 8 WPF application that provides a comprehensive control panel for service management and advanced configuration.

*   **Runtime Monitoring:** The `RuntimeService` class provides a `GetSnapshotAsync` method that aggregates the state of the core process, health checks, tunnel status, and NexusDock connectivity [desktop/windows/control-panel/Services/RuntimeService.cs:43-46]().
*   **Privilege Escalation:** To perform administrative actions (like installing the service or managing scheduled tasks), the app uses a specialized `--task-admin` mode [desktop/windows/control-panel/App.xaml.cs:44-49]().
*   **Secure Storage:** Sensitive credentials like the `Bearer Token`, `OAuth Password`, and `Tunnel Token` are encrypted using Windows DPAPI via `ReadProtectedText` [desktop/windows/control-panel/Services/RuntimeService.cs:122-124]().
*   **System Tray:** Integrated via `Forms.NotifyIcon` within `App.xaml.cs`, allowing the application to run in the background with a persistent status indicator [desktop/windows/control-panel/App.xaml.cs:25-28]().

For details, see [Windows Control Panel & Tray](#5.2).

**Sources:** [desktop/windows/control-panel/MainWindow.xaml.cs](), [desktop/windows/control-panel/Services/RuntimeService.cs](), [desktop/windows/control-panel/App.xaml.cs]()

---

## Desktop Runtime Integration

Both applications share a common logic pattern for bridging the GUI to the Go-based core. This is defined by the `runtime.json` manifest, which acts as the source of truth for file paths and configuration [desktop/windows/control-panel/Services/RuntimeService.cs:38-42]().

### Desktop Service Interaction Flow

This diagram illustrates how a user action in the UI propagates to the background service:

```mermaid
sequenceDiagram
    participant User
    participant GUI as "GUI (MainWindow / SetupWindow)"
    participant Controller as "ServiceController / RuntimeService"
    participant OS as "OS Service Manager (launchd / TaskSchd)"
    participant Core as "agentdock core"

    User->>GUI: Click "Start Service"
    GUI->>Controller: RunActionAsync("start")
    Controller->>OS: Trigger Service Start
    OS->>Core: Launch process
    loop Health Check
        Controller->>Core: GET /health
        Core-->>Controller: 200 OK (Version, Healthy)
    end
    Controller-->>GUI: Update Status (Healthy)
    GUI-->>User: Show "Running"
```
**Sources:** [desktop/windows/control-panel/MainWindow.xaml.cs:58-60](), [desktop/windows/control-panel/Services/RuntimeService.cs:131-160](), [desktop/macos/AgentDockApp/Sources/SetupWindowController.swift:33-34]()

### Shared Features Table

| Feature | macOS Implementation | Windows Implementation |
| :--- | :--- | :--- |
| **Service Manager** | `SMAppService` [AppDelegate.swift:67]() | Scheduled Tasks [App.xaml.cs:44]() |
| **Auth Storage** | Keychain (via `ServiceController`) | DPAPI (`auth-token.dpapi`) [RuntimeService.cs:122]() |
| **Update Check** | `InstallerRunner` [SetupWindowController.swift:12]() | `CheckForUpdatesAsync` [RuntimeService.cs:162]() |
| **Tunnel Control** | `reconcileTunnelRegistration` [AppDelegate.swift:38]() | `RunTunnelActionAsync` [RuntimeService.cs:137]() |
| **UI Framework** | AppKit / Swift | WPF / .NET 8 |

**Sources:** [desktop/macos/AgentDockApp/Sources/AppDelegate.swift](), [desktop/windows/control-panel/Services/RuntimeService.cs](), [desktop/windows/control-panel/App.xaml.cs]()

---

