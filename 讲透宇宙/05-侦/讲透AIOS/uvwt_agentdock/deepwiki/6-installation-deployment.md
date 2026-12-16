<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 6 Installation & Deployment · fetched 2026-11-16 -->

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-installer.yml](.github/workflows/windows-installer.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [scripts/install/install-linux-platform.sh](scripts/install/install-linux-platform.sh)
- [scripts/install/install-macos-platform.sh](scripts/install/install-macos-platform.sh)
- [scripts/install/manage-windows.ps1](scripts/install/manage-windows.ps1)
- [scripts/test/test-install-macos.sh](scripts/test/test-install-macos.sh)
- [scripts/test/testdata/fake-cloudflared/main.go](scripts/test/testdata/fake-cloudflared/main.go)

</details>



AgentDock is designed for cross-platform availability, providing native installers and management tools for Windows, macOS, and Linux. The deployment architecture focuses on secure, repeatable installations that include both the core Go runtime and necessary sidecars like `cloudflared` for secure tunneling.

### Platform Availability

| Platform | Deployment Method | Primary Installer/Script |
| :--- | :--- | :--- |
| **Windows** | Inno Setup Graphical Installer | `AgentDock.iss`, `install.ps1` |
| **macOS** | App Bundle / DMG | `build-app.sh`, `install-macos-platform.sh` |
| **Linux** | Shell Script / systemd | `install.sh`, `install-linux-platform.sh` |
| **Docker** | Container Image | `Dockerfile` |

Sources: [README.md:75-84](), [.github/workflows/release.yml:19-112]()

---

## Deployment Architecture Overview

The installation process generally follows a tiered approach: 
1. **Packaging**: Assets are compiled and bundled (binaries, core-skills, and sidecars).
2. **Distribution**: Bundles are uploaded as GitHub Releases or Docker images.
3. **Installation**: Platform-specific scripts handle environment setup, service registration, and initial authentication.

### Unified Deployment Flow

The following diagram illustrates how the build system translates into deployed entities across different operating systems.

**Build to Deployment Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        B["Build Process"]
        I["Installation"]
        U["Update"]
    end

    subgraph "Code Entity Space"
        CI[".github/workflows/release.yml"]
        PK["packaging/build-core-skill-bundle.py"]
        
        subgraph "Windows Entities"
            ISS["AgentDock.iss (Inno Setup)"]
            IPS["scripts/install/install.ps1"]
            MNG_W["scripts/install/manage-windows.ps1"]
        end

        subgraph "Unix Entities"
            IMS["scripts/install/install-macos-platform.sh"]
            ILS["scripts/install/install-linux-platform.sh"]
            UPD["internal/update/update.go"]
        end
    end

    B --> CI
    CI --> PK
    I --> ISS
    I --> IPS
    I --> IMS
    I --> ILS
    U --> UPD
    IPS -.-> MNG_W
```
Sources: [.github/workflows/release.yml:43-53](), [.github/workflows/windows-installer.yml:63-98](), [scripts/install/manage-windows.ps1:1-30]()

---

## Windows Deployment (Inno Setup & PowerShell)

Windows installation utilizes a hybrid approach. A graphical **Inno Setup** wizard (`AgentDock.iss`) provides the user interface, while a robust **PowerShell engine** (`install.ps1`) performs the heavy lifting, including:
* **Tunnel Configuration**: Setting up Quick or Named Cloudflare tunnels.
* **Privilege Management**: Using a broker (`launch-windows-process.ps1`) via Scheduled Tasks to handle elevation.
* **Diagnostics**: An INI-based channel for reporting installation progress to the UI.

For details, see [Windows Installer (Inno Setup + PowerShell)](#6.1).

Sources: [.github/workflows/windows-installer.yml:51-61](), [scripts/install/manage-windows.ps1:1-20]()

---

## macOS & Linux Installation

On macOS and Linux, AgentDock provides streamlined shell-based installation paths.

* **macOS**: The deployment involves a universal app bundle created via `build-app.sh` using `lipo` to combine `amd64` and `arm64` binaries. It integrates with `LaunchAgents` for service persistence.
* **Linux**: A unified `install.sh` script detects the environment and utilizes `install-linux-platform.sh` to configure `systemd` or `openrc` services.

For details, see [macOS & Linux Installation](#6.2).

Sources: [scripts/install/install-macos-platform.sh:39-55](), [scripts/install/install-linux-platform.sh:185-201]()

---

## Self-Update System

AgentDock features a built-in self-update mechanism designed to be transactional and safe. The system ensures that if an update fails, the previous working version is restored.

**Update Transaction Lifecycle**
```mermaid
sequenceDiagram
    participant U as update.go
    participant P as Platform Logic (apply_unix.go / desktop_apply_windows.go)
    participant F as Filesystem

    U->>P: Start Update
    P->>F: Install (Extract new binary)
    alt Success
        P->>F: Commit (Swap binaries)
        P->>U: Success
    else Failure
        P->>F: Restore (Rollback to backup)
        P->>U: Error
    end
    U->>P: Finish (Cleanup)
```

Key components include:
* **`update.go`**: The central orchestrator.
* **Transactional Pipeline**: (Install → Restore → Finish → Commit) ensures atomic updates on Unix-like systems.
* **Platform Specialization**: `desktop_apply_darwin.go` handles macOS codesign validation, while `desktop_apply_windows.go` manages service restarts.

For details, see [Self-Update System](#6.3).

Sources: [.github/workflows/release.yml:49-51](), [scripts/install/manage-windows.ps1:10-18]()

---

