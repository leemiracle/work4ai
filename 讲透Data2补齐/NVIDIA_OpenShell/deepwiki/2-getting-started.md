<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-release-canary/SKILL.md](.agents/skills/test-release-canary/SKILL.md)
- [.github/workflows/release-canary.yml](.github/workflows/release-canary.yml)
- [docs/about/installation.mdx](docs/about/installation.mdx)
- [docs/about/support-matrix.mdx](docs/about/support-matrix.mdx)
- [docs/how-it-works/policies/prover.mdx](docs/how-it-works/policies/prover.mdx)
- [docs/how-it-works/sandboxes/runtimes.mdx](docs/how-it-works/sandboxes/runtimes.mdx)
- [install.sh](install.sh)
- [snap/hooks/install](snap/hooks/install)
- [snap/hooks/post-refresh](snap/hooks/post-refresh)
- [snapcraft.yaml](snapcraft.yaml)
- [tasks/scripts/test-install-sh.sh](tasks/scripts/test-install-sh.sh)
- [tasks/scripts/test-packaging-assets.sh](tasks/scripts/test-packaging-assets.sh)
- [tasks/scripts/test-snap-install-hook.sh](tasks/scripts/test-snap-install-hook.sh)

</details>



This section guides you through installing OpenShell and creating your first sandbox. OpenShell provides a secure, policy-governed runtime for AI agents by isolating them in sandboxed environments `[docs/about/installation.mdx:11-12]()`.

For detailed platform requirements and kernel dependencies, see [System Requirements](#2.3). For a comprehensive walkthrough of sandbox creation and agent interaction, see [Creating Your First Sandbox](#2.2). For details on the installation script and package managers, see [Installation](#2.1).

## Overview of Getting Started Flow

OpenShell consists of two primary runtime components: the **CLI** (the `openshell` binary) and the **Gateway** (the control plane managing sandbox lifecycles) `[docs/about/installation.mdx:11-23]()`. On local machines, the gateway typically runs as a background service (systemd or Homebrew) and manages sandboxes via Docker, Podman, or a MicroVM driver `[docs/about/installation.mdx:66-76]()`.

### Diagram: Natural Language to Code Entity Space: Installation & Bootstrap

The following diagram maps the high-level installation and startup concepts to the specific code entities and scripts that implement them.

```mermaid
flowchart TB
    subgraph "Installation Space"
        INSTALL_SH["install.sh script"]
        DETECT_LIBC["detect_glibc_version()"]
        OS_CHECK["semver_at_least()"]
    end

    subgraph "CLI Bootstrap Space"
        CLI_BIN["openshell CLI"]
        STATUS_CMD["openshell status"]
        GW_ADD["openshell gateway add"]
        RESOLVE_GW["resolve_gateway()"]
    end

    subgraph "Gateway Service Space"
        GW_BIN["openshell-gateway binary"]
        SYSTEMD["openshell-gateway.service (Linux)"]
        BREW_SVC["openshell brew service (macOS)"]
        SNAP_GW["snap.openshell.user-gateway (Snap)"]
    end

    INSTALL_SH -->|"checks libc"| DETECT_LIBC
    INSTALL_SH -->|"verifies version"| OS_CHECK
    INSTALL_SH -->|"installs"| GW_BIN
    INSTALL_SH -->|"starts"| SYSTEMD
    INSTALL_SH -->|"starts"| BREW_SVC
    INSTALL_SH -->|"manages"| SNAP_GW
    CLI_BIN -->|"resolves context"| RESOLVE_GW
    CLI_BIN -->|"verifies connection"| STATUS_CMD
    STATUS_CMD -->|"Health RPC"| GW_BIN
    GW_ADD -->|"registers metadata"| GW_BIN
```

Sources: `[install.sh:107-136](), [install.sh:187-198](), [docs/about/installation.mdx:11-23](), [snapcraft.yaml:163-168]()`

## Installation Methods

The recommended way to install OpenShell is via the official installation script, which detects your OS and uses the native package manager (RPM, DEB, or Homebrew) `[install.sh:7-9]()`. Alternatively, users on supported Linux distributions can install via Snap `[docs/about/installation.mdx:104-106]()`.

### Supported Installation Targets

| Method | Platform | Details |
|--------|----------|---------|
| **Binary Script** | Linux / macOS | `curl -LsSf https://raw.githubusercontent.com/NVIDIA/OpenShell/main/install.sh | sh` installs packages and starts the gateway service; the script detects glibc version on Linux to ensure compatibility `[install.sh:187-213]()` |
| **Homebrew** | macOS (Apple Silicon) | Installs `openshell` CLI and starts a launchd service managed by Homebrew `[docs/about/installation.mdx:91-98]()` |
| **APT / DNF** | Ubuntu / Fedora | Linux distributive package installation (`.deb` or `.rpm`) installs the service as a systemd user service `[docs/about/installation.mdx:104-106]()` |
| **Snap** | Linux | Strict confinement snap package with Docker requirements, providing CLI, TUI, Prover, and Gateway as snap apps `[snapcraft.yaml:108-168]()`, `[docs/about/installation.mdx:135-144]()` |
| **Helm** | Kubernetes | Deploy gateway in a cluster with Helm charts, specifying version explicitly or using dev/pipeline tags `[docs/about/installation.mdx:50-65]()` |

The install script respects environment variables like `OPENSHELL_VERSION` (for version pinning) and `OPENSHELL_INSTALL_METHOD` (for selecting package type) `[install.sh:16-67]()`. To upgrade from older versions or migrate installation types, the installer includes guard logic and prompts `[install.sh:162-198]()`. The script also configures your PATH and manages gateway service start accordingly.

For package metadata validation and packaging artifacts tests, see relevant scripts in `tasks/scripts/` `[tasks/scripts/test-packaging-assets.sh:40-147]()`. Snap packaging strictly enforces confinement and dependencies listed in `snapcraft.yaml` `[snapcraft.yaml:87-168]`. 

For detailed install instructions and setup of the service, see [Installation](#2.1).

Sources: `[install.sh:7-67](), [docs/about/installation.mdx:50-144](), [snapcraft.yaml:87-168](), [tasks/scripts/test-packaging-assets.sh:40-147]()`

## Creating Your First Sandbox

Once the gateway is running, users create sandboxes to run isolated agent workloads. Sandboxes are ephemeral, isolated runtime environments managed by the gateway and enabled by compute drivers `[docs/how-it-works/sandboxes/runtimes.mdx:11-16]()`.

### Diagram: Sandbox Creation and Gateway Interaction Sequence

The CLI facilitates sandbox creation by interacting with the gateway via gRPC, which in turn uses the configured compute driver to prepare the sandbox runtime.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "openshell CLI"
    participant GW as "Gateway (openshell-gateway)"
    participant Driver as "ComputeDriver (Docker/Podman/VM)"

    User->>CLI: "openshell sandbox create -- claude"
    Note over CLI: "Pick up local API keys from environment"
    CLI->>GW: "CreateSandboxRequest (gRPC)"
    GW->>Driver: "CreateSandbox (gRPC)"
    Driver-->>GW: "Sandbox Metadata"
    GW-->>CLI: "SandboxResponse (Phase: Provisioning)"
    CLI->>GW: "WatchSandboxRequest (Stream)"
    GW-->>CLI: "SandboxStreamEvent"
    CLI->>User: "Sandbox Ready (Phase: Ready)"
```

Sources: `[docs/how-it-works/sandboxes/runtimes.mdx:11-25]()`

### Verifying Sandbox Security

The default sandbox policy strictly limits outbound access, enforcing a secure boundary. Verification steps:

1. Create sandbox: `openshell sandbox create --name demo` `[docs/about/installation.mdx:89-92]()`
2. Test blocked network access: `openshell sandbox exec -n demo -- curl https://api.github.com`
3. Attach provider credentials to enable access to services `[docs/how-it-works/sandboxes/runtimes.mdx:91-106]()`
4. Connect interactively: `openshell sandbox connect demo` `[docs/about/installation.mdx:89-92]()`

See the detailed tutorial in [Creating Your First Sandbox](#2.2) for a step-by-step walkthrough.

Sources: `[docs/about/installation.mdx:89-92](), [docs/how-it-works/sandboxes/runtimes.mdx:91-106]()`

## System Requirements Overview

OpenShell leverages modern OS and kernel features for sandbox isolation, networking, and security `[docs/about/support-matrix.mdx:9-10]()`. Understanding system prerequisites ensures proper installation and runtime behavior.

| Requirement          | Minimum Version / Feature                | Notes                                     |
|----------------------|----------------------------------------|-------------------------------------------|
| **glibc**            | 2.28+                                  | Linux gateway and CLI packages require this minimum `[install.sh:27-27]()` |
| **Docker**           | 28.0 or later                          | Needed for Docker compute driver support `[docs/about/installation.mdx:72-72]()` |
| **Podman**           | 5.x                                   | Required for rootless Podman compute driver on Linux `[docs/about/installation.mdx:73-73]()` |
| **macOS**            | Apple Silicon (arm64)                   | For Homebrew-managed gateway, requires Hypervisor.framework for VM driver `[docs/about/installation.mdx:74-74]()` |
| **Kernel Features**  | Landlock, seccomp notify, namespaces    | Kernel security features for isolation (see [System Requirements](#2.3)) |
| **Service Support**  | systemd user services or launchd         | For managing the gateway background service `[docs/about/installation.mdx:93-107]()` |

For comprehensive details on each platform, runtime, and kernel configuration, see [System Requirements](#2.3).

Sources: `[install.sh:27-27](), [docs/about/installation.mdx:72-107](), [docs/about/support-matrix.mdx:9-10]()`

## Next Steps

- **Installation:** Learn how to customize the install and verify your setup in [Installation](#2.1).
- **First Sandbox:** Follow the detailed tutorial to launch your first agent in [Creating Your First Sandbox](#2.2).
- **System Requirements:** Review detailed platform and driver requirements in [System Requirements](#2.3).

---

This page provides a high-level view to help you get going with OpenShell's installation, sandbox creation, and prerequisite review. For full details, please navigate to the child pages linked above.

---

