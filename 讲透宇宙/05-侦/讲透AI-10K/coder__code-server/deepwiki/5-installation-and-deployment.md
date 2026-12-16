<!-- source: DeepWiki mcp.deepwiki.com · repo coder/code-server · page 5 Installation and Deployment · fetched 2026-11-19 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build/update-repo.sh](ci/build/update-repo.sh)
- [ci/build/update-vscode.sh](ci/build/update-vscode.sh)
- [ci/lib.sh](ci/lib.sh)
- [ci/release-image/Dockerfile](ci/release-image/Dockerfile)
- [ci/release-image/entrypoint.sh](ci/release-image/entrypoint.sh)
- [docs/android.md](docs/android.md)
- [docs/install.md](docs/install.md)
- [docs/npm.md](docs/npm.md)
- [docs/termux.md](docs/termux.md)
- [install.sh](install.sh)
- [patches/csp-hashes.diff](patches/csp-hashes.diff)

</details>



This document provides comprehensive information on installing and deploying code-server across different platforms and environments. It covers automated installation scripts, package manager installations, npm-based installation, standalone releases, container deployments, and orchestration with Kubernetes and Helm.

For information on building code-server from source, see [Build and Release Process](#4). For post-installation configuration, see [Configuration and Settings](#3).

---

## Installation Method Overview

code-server supports multiple installation methods to accommodate different platforms, architectures, and deployment scenarios. The choice of installation method depends on the target operating system, available architecture, and deployment requirements.

### Installation Method Decision Flow

```mermaid
graph TD
    Start["Install code-server"] --> Platform{Platform?}
    
    Platform -->|Linux/macOS/FreeBSD| AutoScript["Use install.sh"]
    Platform -->|Windows| WindowsPath["Use npm"]
    Platform -->|Android/Termux| MobilePath["Use tur-repo or npm"]
    Platform -->|Kubernetes| K8sPath["Use Helm Chart"]
    Platform -->|Docker| DockerPath["Use Docker Image"]
    
    AutoScript --> Method{Method?}
    Method -->|detect| Detect["Detect package manager"]
    Method -->|standalone| Standalone["Install standalone release"]
    
    Detect --> OS{OS Type?}
    OS -->|Debian/Ubuntu| DebInstall["Install .deb package"]
    OS -->|Fedora/RHEL/SUSE| RpmInstall["Install .rpm package"]
    OS -->|Arch Linux| AurInstall["Install from AUR"]
    OS -->|macOS with Homebrew| BrewInstall["brew install"]
    OS -->|macOS without Homebrew| Standalone
    OS -->|FreeBSD/Alpine| NpmInstall["Install with npm"]
    OS -->|Other| CheckArch{Architecture\nsupported?}
    
    CheckArch -->|amd64/arm64| Standalone
    CheckArch -->|Other| NpmInstall
    
    DebInstall --> Systemd["Configure systemd service"]
    RpmInstall --> Systemd
    AurInstall --> Systemd
    
    Standalone --> PathSetup["Add to PATH:\n~/.local/bin"]
    BrewInstall --> Complete["Installation complete"]
    NpmInstall --> Complete
    Systemd --> Complete
    PathSetup --> Complete
    
    WindowsPath --> NpmWin["Install build tools\nthen npm install"]
    NpmWin --> Complete
    
    MobilePath --> Complete
    K8sPath --> HelmConfig["Configure values.yaml"]
    HelmConfig --> Complete
    
    DockerPath --> DockerRun["docker run with\nvolume mounts"]
    DockerRun --> Complete
```

Sources: [install.sh:1-65](), [docs/install.md:33-98](), [docs/npm.md:21-118]()

### Installation Methods Comparison

| Method | Use Case | Architectures | System Integration | Updates |
|--------|----------|---------------|-------------------|---------|
| `install.sh` (detect) | General Linux/macOS/FreeBSD | amd64, arm64 | System package manager | Via package manager |
| `install.sh` (standalone) | Custom prefix, no package manager | amd64, arm64 | Manual PATH configuration | Manual download |
| Debian/Ubuntu (.deb) | Debian-based systems | amd64, arm64 | systemd service included | `apt upgrade` |
| Fedora/RHEL (.rpm) | RedHat-based systems | amd64, arm64 | systemd service included | `yum update` / `dnf update` |
| Arch Linux (AUR) | Arch-based systems | amd64, arm64 | systemd service included | `yay -Syu` / `pacman -Syu` |
| Homebrew | macOS | arm64 (Intel via Rosetta) | Homebrew services | `brew upgrade` |
| npm | All platforms, custom architectures | All (builds native modules) | Manual service setup | `npm update -g` |
| Docker | Containerized deployments | amd64, arm64 | Container orchestration | Pull new image tag |
| Helm | Kubernetes clusters | amd64, arm64 | Kubernetes resources | `helm upgrade` |

Sources: [docs/install.md:6-20](), [install.sh:54-73]()

---

## The install.sh Script

The `install.sh` script provides an automated, intelligent installation process that detects the system environment and chooses the optimal installation method. For details, see [Installation Methods](#5.1).

### Script Workflow

```mermaid
graph TB
    Entry["install.sh execution"] --> ParseArgs["Parse command-line arguments"]
    
    ParseArgs --> RemoteCheck{Remote\ninstallation?}
    RemoteCheck -->|Yes| RemoteInstall["Remote Installation Flow"]
    RemoteCheck -->|No| LocalInstall["Local Installation Flow"]
    
    RemoteInstall --> SSHExec["Execute via ssh/rsh:\ncurl install.sh | sh"]
    
    LocalInstall --> SetVars["Set variables:\nCACHE_DIR\nSTANDALONE_INSTALL_PREFIX\nVERSION\nOS\nARCH"]
    
    SetVars --> MethodCheck{Installation\nmethod?}
    
    MethodCheck -->|standalone| StandaloneCheck{has_standalone?}
    StandaloneCheck -->|Yes| InstallStandalone["install_standalone"]
    StandaloneCheck -->|No| Error["Error: No standalone\nreleases for ARCH"]
    
    MethodCheck -->|detect default| DetectDistro["Detect distribution:\ndistro function"]
    
    DetectDistro --> DistroSwitch{Distro?}
    
    DistroSwitch -->|macos| BrewCheck{Homebrew\ninstalled?}
    BrewCheck -->|Yes| InstallBrew["install_brew"]
    BrewCheck -->|No| FallbackStandalone["npm_fallback\ninstall_standalone"]
    
    DistroSwitch -->|debian| InstallDeb["npm_fallback\ninstall_deb"]
    DistroSwitch -->|fedora/opensuse| InstallRpm["npm_fallback\ninstall_rpm"]
    DistroSwitch -->|arch| InstallAur["npm_fallback\ninstall_aur"]
    DistroSwitch -->|alpine/freebsd| InstallNpm["install_npm"]
    DistroSwitch -->|other| FallbackStandalone
    
    InstallStandalone --> PostInstall["echo_standalone_postinstall"]
    InstallBrew --> PostBrew["echo_brew_postinstall"]
    InstallDeb --> PostSystemd["echo_systemd_postinstall deb"]
    InstallRpm --> PostSystemd
    InstallAur --> PostSystemd
    InstallNpm --> PostNpm["echo_npm_postinstall"]
    FallbackStandalone --> PostInstall
    
    PostInstall --> Coder["echo_coder_postinstall"]
    PostBrew --> Coder
    PostSystemd --> Coder
    PostNpm --> Coder
    
    SSHExec --> Coder
    Error --> Exit["exit 1"]
    Coder --> Success["exit 0"]
```

Sources: [install.sh:139-297]()

### Key Script Functions

#### Distribution Detection

The script uses `/etc/os-release` via the `distro_name` function to detect the Linux distribution and maps it to a family (debian, fedora, opensuse, arch, alpine).

Sources: [install.sh:496-519](), [install.sh:245]()

#### npm Fallback Strategy

The `npm_fallback` function implements a graceful degradation strategy for architectures without prebuilt releases. If a standalone release is not available for the detected architecture, it falls back to installing from npm, which builds native modules locally.

Sources: [install.sh:450-472]()

### Download Caching

The script caches downloaded assets in `~/.cache/code-server` (respecting `$XDG_CACHE_HOME`) to avoid redundant downloads during reinstallation or upgrades.

Sources: [install.sh:70](), [install.sh:237-239]()

---

## Package Manager Installations

### Debian, Ubuntu, and RedHat Families

Official `.deb` and `.rpm` packages are published for every release. These packages include a systemd user service template and install code-server system-wide.

**Installation Process:**
```bash
# Debian/Ubuntu
sudo dpkg -i code-server_${VERSION}_amd64.deb
sudo systemctl enable --now code-server@$USER

# Fedora/RHEL
sudo rpm -i code-server-$VERSION-amd64.rpm
sudo systemctl enable --now code-server@$USER
```

Sources: [docs/install.md:151-174](), [install.sh:122-132]()

### macOS (Homebrew)

Homebrew is the recommended method for macOS. It manages the binary and provides a service definition via `brew services`.

Sources: [docs/install.md:87-91](), [install.sh:112-120]()

---

## npm Installation

npm installation is recommended for platforms where prebuilt binaries are unavailable (e.g., Windows, Raspberry Pi, or non-glibc Linux like Alpine). For details, see [Installation Methods](#5.1).

### Installation Requirements

npm installation builds native modules from source, requiring C/C++ build tools and Python.

- **Node.js Version**: code-server currently uses Node.js `24.x`.
- **Dependencies**: `build-essential`, `pkg-config`, and `python3` are generally required on Linux systems.

Sources: [docs/npm.md:30-49](), [docs/termux.md:50-60]()

---

## Standalone Releases

Standalone releases are self-contained `.tar.gz` archives that bundle Node.js and all dependencies. They are the most portable way to run code-server without system-wide installation.

### Standalone Release Structure

```mermaid
graph TB
    Archive["code-server-VERSION-OS-ARCH.tar.gz"] --> Extract["Extract to ~/.local/lib/"]
    
    Extract --> DirStructure["code-server-VERSION/"]
    
    DirStructure --> BinDir["bin/"]
    DirStructure --> LibDir["lib/"]
    DirStructure --> OutDir["out/"]
    DirStructure --> NodeModules["node_modules/"]
    
    BinDir --> CodeServerBin["code-server\nWrapper script"]
    BinDir --> NodeBin["node\nBundled Node.js binary"]
    
    CodeServerBin --> NodeBin
    NodeBin --> MainJS["out/node/entry.js"]
    
    LibDir --> VSCodeLib["vscode/\nVS Code files"]
    
    OutDir --> CompiledJS["node/\nCompiled JS"]
    OutDir --> BrowserAssets["browser/\nFrontend assets"]
```

Sources: [docs/install.md:114-149](), [install.sh:100-110]()

---

## Docker Deployment

code-server provides official Docker images for `amd64` and `arm64` architectures. For details, see [Docker Deployment](#5.2).

### Docker Image Structure

The Docker image is based on Debian (defaulting to `debian:13`) and includes the necessary dependencies to run code-server and its terminal. It uses an `entrypoint.sh` script and `fixuid` to handle UID/GID mapping, ensuring that files created in mounted volumes have the correct ownership on the host.

Sources: [ci/release-image/Dockerfile:3-61](), [ci/release-image/entrypoint.sh:1-27]()

---

## Kubernetes and Helm Deployment

code-server can be deployed to Kubernetes using the official Helm chart. For details, see [Kubernetes and Helm Deployment](#5.3).

### Helm Chart Overview

The Helm chart manages the creation of Deployments, Services, Ingresses, and PersistentVolumeClaims. The release process includes automated updates to `Chart.yaml` and `values.yaml`.

```mermaid
graph TB
    HelmChart["Helm Chart\nci/helm-chart"] --> Deployment["Kubernetes Deployment"]
    
    Deployment --> Pod["Pod Specification"]
    Pod --> Container["code-server container"]
    Pod --> ExtraContainers["extraContainers\nSidecar containers"]
    
    Container --> Image["Image:\ncodercom/code-server"]
    Container --> Resources["Resources\nCPU/Memory limits"]
    Container --> EnvVars["Environment Variables"]
    
    Deployment --> PVC["PersistentVolumeClaim"]
    PVC --> Storage["Storage for\n/home/coder"]
    
    Deployment --> Service["Kubernetes Service"]
    Deployment --> Ingress["Ingress\nOptional"]
```

Sources: [ci/build/update-repo.sh:43-65](), [ci/release-image/Dockerfile:60-61]()

### Persistent Storage

The deployment strategy typically involves mounting a volume to `/home/coder` to ensure that extensions and user settings survive pod restarts.

Sources: [ci/release-image/Dockerfile:60](), [docs/install.md:143-146]()

---

