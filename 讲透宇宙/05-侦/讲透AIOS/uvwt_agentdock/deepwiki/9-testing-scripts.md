<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 9 Testing & Scripts · fetched 2026-11-16 -->

# Testing & Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [desktop/macos/AgentDockApp/Sources/DesktopUpdateHandoff.swift](desktop/macos/AgentDockApp/Sources/DesktopUpdateHandoff.swift)
- [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift](desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift)
- [desktop/macos/AgentDockLoginHelper/main.swift](desktop/macos/AgentDockLoginHelper/main.swift)
- [desktop/windows/control-panel/UpdateProgressWindow.xaml](desktop/windows/control-panel/UpdateProgressWindow.xaml)
- [desktop/windows/control-panel/UpdateProgressWindow.xaml.cs](desktop/windows/control-panel/UpdateProgressWindow.xaml.cs)
- [internal/selfupdate/apply_unix.go](internal/selfupdate/apply_unix.go)
- [internal/selfupdate/desktop_apply_darwin.go](internal/selfupdate/desktop_apply_darwin.go)
- [internal/selfupdate/desktop_update_darwin.go](internal/selfupdate/desktop_update_darwin.go)
- [internal/selfupdate/desktop_update_darwin_test.go](internal/selfupdate/desktop_update_darwin_test.go)
- [internal/tool/command/command_env_other.go](internal/tool/command/command_env_other.go)
- [internal/tool/command/command_env_other_test.go](internal/tool/command/command_env_other_test.go)
- [internal/tool/command/command_env_windows.go](internal/tool/command/command_env_windows.go)
- [internal/tool/command/command_env_windows_test.go](internal/tool/command/command_env_windows_test.go)
- [internal/tool/command/command_invocation.go](internal/tool/command/command_invocation.go)
- [internal/tool/command/command_invocation_test.go](internal/tool/command/command_invocation_test.go)
- [scripts/install/install-linux-platform.sh](scripts/install/install-linux-platform.sh)
- [scripts/install/install-macos-platform.sh](scripts/install/install-macos-platform.sh)
- [scripts/install/manage-windows.ps1](scripts/install/manage-windows.ps1)
- [scripts/test/check-scripts.sh](scripts/test/check-scripts.sh)
- [scripts/test/test-install-macos.sh](scripts/test/test-install-macos.sh)
- [scripts/test/test-macos-app.sh](scripts/test/test-macos-app.sh)
- [scripts/test/testdata/fake-cloudflared/main.go](scripts/test/testdata/fake-cloudflared/main.go)
- [scripts/test/windows_ui_test.go](scripts/test/windows_ui_test.go)

</details>



AgentDock utilizes a multi-layered testing strategy to ensure reliability across Go backend logic, platform-specific desktop integrations (macOS/Windows), and deployment scripts. The infrastructure includes standard Go unit tests, integration tests for browser automation, and specialized validation scripts for CI/CD pipelines.

## CI/CD Infrastructure

The primary validation engine is defined in `.github/workflows/ci.yml`, which executes a matrix of tests across Ubuntu, macOS, and Windows runners [.github/workflows/ci.yml:14-19]().

### CI Pipeline Components
| Job | Platform | Description |
| :--- | :--- | :--- |
| **Go check** | All | Runs `gofmt`, `go test ./...`, `go vet`, and `go build` [.github/workflows/ci.yml:30-61](). |
| **Race Detection** | Linux | Executes tests with the `-race` flag to detect concurrency issues [.github/workflows/ci.yml:52-54](). |
| **Script Validation** | Linux/macOS | Runs `make test-scripts` and `make test-scripts-macos` [.github/workflows/ci.yml:62-69](). |
| **Windows Installer** | Windows | Validates the PowerShell installer engine and DPAPI credential encryption [.github/workflows/ci.yml:70-100](). |
| **Browser Integration** | Linux | Uses `xvfb-run` to test real browser interactions using the `browser_integration` build tag [.github/workflows/ci.yml:103-127](). |
| **Container Check** | Linux | Verifies Docker image builds via `test-docker-images.sh` [.github/workflows/ci.yml:129-137](). |

**Sources:** [.github/workflows/ci.yml:1-137]()

## Go Test Patterns

The Go codebase follows standard testing conventions, often using `t.TempDir()` for filesystem isolation and specialized build tags for platform-specific logic.

### Command Environment Testing
Testing the command execution environment is critical for cross-platform consistency. `internal/tool/command/command_env_windows_test.go` validates that the Windows environment baseline is preserved while preventing sensitive host variable leakage (e.g., `PYTHONPATH`, `NODE_OPTIONS`) [internal/tool/command/command_env_windows_test.go:78-120]().

### WSL Path Mapping
Tests in `internal/tool/command/command_invocation_test.go` ensure that Windows paths are correctly translated to WSL mount points (e.g., `D:\` to `/mnt/d`) and that environment variables are correctly forwarded through `WSLENV` without being exposed in command-line arguments [internal/tool/command/command_invocation_test.go:33-95]().

### macOS Update Handoff
`internal/selfupdate/desktop_update_darwin_test.go` simulates the complex handoff between the background update service and the macOS GUI app. It validates:
- **Signature Verification**: Ensures only signed apps are extracted [internal/selfupdate/desktop_update_darwin_test.go:17-43]().
- **Plist Hardening**: Rejects updates if the `LaunchAgents` plist contains unsafe keys like `KeepAlive` or incorrect program arguments [internal/selfupdate/desktop_update_darwin_test.go:45-94]().
- **Atomic Handoff**: Tests the `update-handoff.json` protocol where the new App version signals successful takeover to the updater [internal/selfupdate/desktop_update_darwin_test.go:159-201]().

**Sources:** [internal/tool/command/command_env_windows_test.go:1-215](), [internal/tool/command/command_invocation_test.go:1-117](), [internal/selfupdate/desktop_update_darwin_test.go:1-228]()

## Windows UI & Integration Tests

Because the Windows Control Panel is built with WPF (.NET), the Go test suite includes "Contract Tests" in `scripts/test/windows_ui_test.go` to ensure the XAML UI remains synchronized with the Go backend's expectations.

### UI Contract Validation
The `TestWindowsControlPanelShowsLiveNexusStatusInsideRuntimeStatus` function scans XAML and C# files to verify that:
1. The UI contains the expected `NexusStatusText` element [scripts/test/windows_ui_test.go:55]().
2. The C# `RuntimeService` correctly calls `service status --runtime-root` [scripts/test/windows_ui_test.go:74]().
3. The JSON property `nexus_connected` is correctly mapped in the `RuntimeModels.cs` [scripts/test/windows_ui_test.go:69]().

**Sources:** [scripts/test/windows_ui_test.go:1-101]()

## Deployment & Utility Scripts

AgentDock relies on a suite of PowerShell and Bash scripts for installation and runtime management.

### Windows Management (`manage-windows.ps1`)
This script serves as the primary interface for the Windows Desktop App to control the core service. It includes logic for:
- **Path Resolution**: `Resolve-RuntimeManagedPath` handles relocating paths if the `AgentDock` home directory changes [scripts/install/manage-windows.ps1:126-168]().
- **Atomic Writes**: `Write-JsonAtomically` ensures configuration files are not corrupted during updates [scripts/install/manage-windows.ps1:198-205]().
- **Credential Protection**: `Write-ProtectedText` uses Windows DPAPI to encrypt sensitive tokens [scripts/install/manage-windows.ps1:220-233]().

### macOS Testing Utilities
- `test-macos-app.sh`: Validates the structure of the built `.app` bundle, ensuring the `AgentDockLoginHelper` and required plists are present in the `Contents` directory.
- `fake-cloudflared`: A Go-based helper tool used in tests to simulate the behavior of the Cloudflare tunnel binary without requiring a real network connection [scripts/test/testdata/fake-cloudflared/main.go]().

### Script Validation (`check-scripts.sh`)
This utility performs static analysis on shell scripts to ensure they follow safety best practices (e.g., `set -e`, proper quoting).

**Sources:** [scripts/install/manage-windows.ps1:1-246](), [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift:114-129]()

## Entity Mapping: Testing Space to Code Space

The following diagram illustrates how testing entities map to specific code implementations across the repository.

### Logic & UI Contract Mapping
```mermaid
graph TD
    subgraph "Testing Logic"
        GCT["Go Check (ci.yml)"]
        WUI["Windows UI Test (windows_ui_test.go)"]
        MUT["macOS Update Test (desktop_update_darwin_test.go)"]
    end

    subgraph "Code Entities"
        CMD["internal/tool/command/Service"]
        XAML["desktop/windows/control-panel/MainWindow.xaml"]
        HDO["internal/selfupdate/macOSDesktopUpdate"]
        LHA["desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift"]
    end

    GCT -- "validates" --> CMD
    WUI -- "checks XAML names" --> XAML
    MUT -- "verifies transaction" --> HDO
    MUT -- "validates plists" --> LHA
```
**Sources:** [.github/workflows/ci.yml:13-61](), [scripts/test/windows_ui_test.go:49-101](), [internal/selfupdate/desktop_update_darwin_test.go:96-118](), [desktop/macos/AgentDockApp/Sources/MenuLoginAgentController.swift:4-17]()

### Environment & Path Flow
```mermaid
graph LR
    subgraph "Test Inputs"
        WIN_PATH["D:\Project\synapse"]
        ENV_IN["TOKEN=secret"]
    end

    subgraph "Processing Logic"
        W2W["workspace.WindowsPathToWSL"]
        BWPE["command.buildWSLProcessEnv"]
        RRMP["scripts/install/manage-windows.ps1:Resolve-RuntimeManagedPath"]
    end

    subgraph "System State"
        WSL_PATH["/mnt/d/Project/synapse"]
        WSL_ENV["WSLENV=TOKEN/p"]
        MANAGED["C:\Users\...\AgentDock\bin"]
    end

    WIN_PATH --> W2W --> WSL_PATH
    ENV_IN --> BWPE --> WSL_ENV
    WIN_PATH --> RRMP --> MANAGED
```
**Sources:** [internal/tool/command/command_invocation_test.go:73-95](), [internal/tool/command/command_invocation.go:165-234](), [scripts/install/manage-windows.ps1:126-168]()

---

