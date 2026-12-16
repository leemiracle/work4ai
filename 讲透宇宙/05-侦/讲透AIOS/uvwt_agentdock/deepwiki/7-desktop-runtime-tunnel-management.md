<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 7 Desktop Runtime & Tunnel Management · fetched 2026-11-16 -->

# Desktop Runtime & Tunnel Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [desktop/windows/control-panel/Services/AcpAdapterResolver.cs](desktop/windows/control-panel/Services/AcpAdapterResolver.cs)
- [internal/desktopcontrol/control.go](internal/desktopcontrol/control.go)
- [internal/desktopcontrol/control_test.go](internal/desktopcontrol/control_test.go)
- [internal/desktopcontrol/control_unix.go](internal/desktopcontrol/control_unix.go)
- [internal/desktopcontrol/control_windows.go](internal/desktopcontrol/control_windows.go)
- [internal/desktopcontrol/json_test.go](internal/desktopcontrol/json_test.go)
- [internal/desktopruntime/acp_adapter_windows.go](internal/desktopruntime/acp_adapter_windows.go)
- [internal/desktopruntime/acp_adapter_windows_test.go](internal/desktopruntime/acp_adapter_windows_test.go)
- [internal/desktopruntime/config_command.go](internal/desktopruntime/config_command.go)
- [internal/desktopruntime/config_command_test.go](internal/desktopruntime/config_command_test.go)
- [internal/desktopruntime/config_windows.go](internal/desktopruntime/config_windows.go)
- [internal/desktopruntime/control.go](internal/desktopruntime/control.go)
- [internal/desktopruntime/manifest.go](internal/desktopruntime/manifest.go)
- [internal/desktopruntime/manifest_test.go](internal/desktopruntime/manifest_test.go)
- [internal/desktopruntime/quick_tunnel_log.go](internal/desktopruntime/quick_tunnel_log.go)
- [internal/desktopruntime/quick_tunnel_log_test.go](internal/desktopruntime/quick_tunnel_log_test.go)
- [internal/desktopruntime/service_command.go](internal/desktopruntime/service_command.go)
- [internal/desktopruntime/service_command_test.go](internal/desktopruntime/service_command_test.go)
- [internal/desktopruntime/service_environment_windows.go](internal/desktopruntime/service_environment_windows.go)
- [internal/desktopruntime/service_startup_windows.go](internal/desktopruntime/service_startup_windows.go)
- [internal/desktopruntime/service_startup_windows_test.go](internal/desktopruntime/service_startup_windows_test.go)
- [internal/desktopruntime/tunnel_state_windows.go](internal/desktopruntime/tunnel_state_windows.go)
- [internal/desktopruntime/tunnel_state_windows_test.go](internal/desktopruntime/tunnel_state_windows_test.go)
- [internal/desktopruntime/tunnel_unix.go](internal/desktopruntime/tunnel_unix.go)
- [internal/desktopruntime/tunnel_windows.go](internal/desktopruntime/tunnel_windows.go)
- [scripts/install/uninstall-windows.ps1](scripts/install/uninstall-windows.ps1)

</details>



The `desktopruntime` package serves as the bridge between platform-specific GUI applications (macOS Swift app, Windows WPF Control Panel) and the core AgentDock service. It manages the lifecycle of the background service, handles Cloudflare tunnel orchestration for public access, and maintains the `runtime.json` manifest which synchronizes state between the GUI and the CLI.

## Service Lifecycle Management

AgentDock provides a unified interface for managing the core service across platforms through the `service` sub-command. This command abstracts away platform-specific service managers like `SMAppService` on macOS and Scheduled Tasks on Windows.

### Service Commands and Data Flow
The `RunServiceCommand` function in [internal/desktopruntime/service_command.go:29-90]() dispatches lifecycle actions.

| Command | Implementation | Description |
| :--- | :--- | :--- |
| `status` | `platformServiceStatus` | Returns a `ServiceStatus` JSON containing `Running`, `Healthy`, and `NexusConnected` states. |
| `start` | `platformServiceAction` | Triggers the platform-specific service start (e.g., `Start-ScheduledTask` on Windows). |
| `stop` | `platformServiceAction` | Stops the background service. |
| `restart` | `platformServiceAction` | Performs a stop followed by a start, often used after configuration changes. |
| `autostart` | `platformSetAutostart` | Configures the service to launch at system login. |

**Sources:** [internal/desktopruntime/service_command.go:35-89](), [internal/desktopruntime/control.go:35-41]()

### Windows Service Implementation
On Windows, the service is managed via Scheduled Tasks to handle privilege escalation requirements.
*   **Environment Preparation:** `platformPrepareCoreEnvironment` loads settings from `control-panel-settings.json` and populates `AGENTDOCK_*` environment variables [internal/desktopruntime/service_environment_windows.go:59-154]().
*   **Credential Protection:** Sensitive tokens (Bearer tokens, OAuth secrets) are stored using Windows DPAPI via `readProtectedText` [internal/desktopruntime/service_environment_windows.go:80-83]().
*   **Startup Validation:** The system parses Scheduled Task XML to verify if the service is enabled [internal/desktopruntime/service_startup_windows_test.go:10-23]().

## Tunnel Management & Cloudflare Integration

AgentDock supports two primary modes for exposing the local MCP server to the internet: **Quick Tunnels** (ephemeral URLs) and **Named Tunnels** (fixed domains).

### Tunnel Lifecycle State Machine

```mermaid
graph TD
    "Init[None Mode]" -- "platformConfigureTunnel(quick)" --> "QuickStart[Start cloudflared --url]"
    "QuickStart" -- "findQuickTunnelURL" --> "QuickReady[Update manifest + quick-tunnel-url.txt]"
    "Init[None Mode]" -- "platformConfigureTunnel(named)" --> "NamedStart[Load TUNNEL_TOKEN]"
    "NamedStart" -- "waitCloudflaredRunning" --> "NamedReady[Update manifest + server-url.txt]"
    "QuickReady" -- "regenerate" --> "QuickStart"
    "NamedReady" -- "stop" --> "Init[None Mode]"
    
    subgraph "Code Entities"
    "platformConfigureTunnel"
    "findQuickTunnelURL"
    "runQuickTunnel"
    "regenerateQuickTunnel"
    end
```
**Sources:** [internal/desktopruntime/tunnel_windows.go:55-81](), [internal/desktopruntime/tunnel_unix.go:94-145]()

### Quick Tunnels
Quick tunnels use an ephemeral `trycloudflare.com` URL. 
1.  **Launch:** The system executes `cloudflared tunnel --url http://127.0.0.1:[port]` [internal/desktopruntime/tunnel_windows.go:156-157]().
2.  **Detection:** The runtime pipes `stdout/stderr` and scans for the assigned URL using `findQuickTunnelURL` [internal/desktopruntime/tunnel_windows.go:220-230]().
3.  **Finalization:** Once the URL is found, it is written to `quick-tunnel-url.txt` and the core service is restarted to update its OAuth Origins [internal/desktopruntime/tunnel_windows.go:200-217]().

### Named Tunnels
Named tunnels require a pre-configured Cloudflare Tunnel Token.
*   The token is read from `cloudflare-tunnel-token` (protected by DPAPI on Windows) [internal/desktopruntime/tunnel_windows.go:159-162]().
*   The runtime sets the `TUNNEL_TOKEN` environment variable before launching the `cloudflared` process [internal/desktopruntime/tunnel_unix.go:210-214]().

## Runtime Configuration Management

The `runtime.json` manifest and `control-panel-settings.json` act as the source of truth for the desktop environment.

### Configuration Update Flow
When a user updates settings via the GUI, the `RunConfigCommand` is invoked:

1.  **Validation:** `validateConfigUpdate` checks port ranges, log levels, and CDP URL formats [internal/desktopruntime/config_command.go:75-115]().
2.  **Snapshot:** On Windows, `snapshotFile` creates backups of current configs to allow for atomic rollbacks [internal/desktopruntime/config_windows.go:24-40]().
3.  **ACP Adaptation:** The `resolveDesktopACPAdapter` function maps selected Coding Agents (Codex, Claude, Grok) to specific executable paths and arguments [internal/desktopruntime/config_windows.go:70-82]().
4.  **Atomic Write:** Settings are persisted to `control-panel-settings.json` using `atomicfile.Write` [internal/desktopruntime/config_windows.go:129-136]().
5.  **Service Restart:** The runtime triggers a restart of both the core service and the tunnel to apply changes [internal/desktopruntime/config_windows.go:156-163]().

### Data Entities Association

```mermaid
classDiagram
    class ConfigUpdateRequest {
        +String RuntimeRoot
        +int Port
        +String LogLevel
        +bool BrowserEnabled
        +String ACPAgent
    }
    class ServiceStatus {
        +bool Running
        +bool Healthy
        +bool StartupEnabled
        +bool NexusConnected
    }
    class controlPanelSettings {
        +int Port
        +String LogLevel
        +bool BrowserEnabled
        +String ACPCommand
    }
    
    ConfigUpdateRequest --|> controlPanelSettings : "platformUpdateConfig"
    controlPanelSettings --|> ServiceStatus : "platformServiceStatus"
```
**Sources:** [internal/desktopruntime/config_command.go:16-26](), [internal/desktopruntime/service_command.go:17-22](), [internal/desktopruntime/service_environment_windows.go:46-57]()

## Local IPC: DesktopControl

The `desktopcontrol` package provides a JSON-RPC over Unix Domain Sockets (or Named Pipes on Windows) for communication between the GUI and the background service.

*   **Dispatching:** `DispatchControlRequest` handles incoming IPC calls such as `ping`, `service.status`, and `tunnel.status` [internal/desktopruntime/control.go:22-47]().
*   **Transport:** The `Call` function facilitates the request-response cycle, ensuring that the GUI can query the service status even if the main HTTP API is not yet healthy [internal/desktopcontrol/control.go:41-44]().

**Sources:** [internal/desktopruntime/control.go:32-46](), [internal/desktopcontrol/control_test.go:26-40]()

---

