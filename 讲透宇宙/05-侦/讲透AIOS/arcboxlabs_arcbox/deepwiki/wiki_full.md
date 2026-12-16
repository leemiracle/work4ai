# Page: ArcBox Overview

# ArcBox Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.gitignore](.gitignore)
- [.release-please-manifest.json](.release-please-manifest.json)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [app/AGENTS.md](app/AGENTS.md)
- [app/arcbox-cli/README.md](app/arcbox-cli/README.md)
- [bundle/arcbox.dev.entitlements](bundle/arcbox.dev.entitlements)
- [bundle/arcbox.entitlements](bundle/arcbox.entitlements)
- [devenv.yaml](devenv.yaml)
- [fleet/CHANGELOG.md](fleet/CHANGELOG.md)
- [fleet/arcbox-fleet-agent/Cargo.toml](fleet/arcbox-fleet-agent/Cargo.toml)
- [tests/e2e/AGENTS.md](tests/e2e/AGENTS.md)
- [virt/AGENTS.md](virt/AGENTS.md)
- [virt/arcbox-virtio-blk/AGENTS.md](virt/arcbox-virtio-blk/AGENTS.md)
- [virt/arcbox-vmm/AGENTS.md](virt/arcbox-vmm/AGENTS.md)
- [virt/arcbox-vz/README.md](virt/arcbox-vz/README.md)
- [xtask/AGENTS.md](xtask/AGENTS.md)

</details>



ArcBox is a high-performance container and virtual machine runtime written from scratch in Rust, primarily targeting macOS (Apple Silicon) and Linux [README.md:3-7](). It is designed to provide a secure, low-overhead execution environment for AI agents, standard Docker workloads, and full Linux development environments [README.md:20-24]().

## Three-Tier Runtime Model

ArcBox organizes its execution environments into three distinct tiers, balancing isolation, boot speed, and resource overhead [README.md:27-32]().

| Tier | Isolation | Boot Time | Use Case |
| :--- | :--- | :--- | :--- |
| **Container** | Namespace + chroot | Instant | Standard Docker workloads |
| **Sandbox** | microVM (Firecracker) | <200ms | Untrusted code, AI agents |
| **Machine** | Independent VM | ~1.5s | Full Linux dev environment |

### Tier Descriptions
*   **Container**: A drop-in replacement for the Docker engine. It uses the System VM's kernel but provides standard container isolation via a proxy to a guest `dockerd` [README.md:52-56]().
*   **Sandbox**: High-speed microVMs (using Firecracker) that boot their own Linux kernel in under 200ms. Designed for "Computer Use" by AI agents where VM-level isolation is required for untrusted code [README.md:98-103]().
*   **Machine**: Persistent Linux VMs with independent kernels, root filesystems, and specific distributions (e.g., Ubuntu, Alpine) [README.md:123-128]().

**Sources:** [README.md:27-134](), [CLAUDE.md:11-19]()

---

## System Architecture

The ArcBox architecture consists of a host-side daemon orchestrating guest-side agents and specialized virtual machine monitors (VMM).

### High-Level Component Interaction

```mermaid
graph TD
    subgraph "Host (macOS / Linux)"
        CLI["abctl (arcbox-cli)"]
        DAEMON["arcbox-daemon"]
        HELPER["arcbox-helper (Privileged)"]
        VMM["arcbox-vmm / arcbox-vz"]
    end

    subgraph "System VM (Linux Guest)"
        AGENT["arcbox-agent (PID 1)"]
        DOCKER["Docker / Containerd"]
        K3S["k3s (Kubernetes)"]
        
        subgraph "Sandbox Tier"
            MICROVM["Firecracker MicroVM"]
        end
    end

    CLI -- "gRPC / Unix Socket" --> DAEMON
    DAEMON -- "tarpc" --> HELPER
    DAEMON -- "Hypervisor API" --> VMM
    DAEMON -- "Vsock RPC" --> AGENT
    AGENT -- "OCI / KVM" --> MICROVM
    AGENT -- "Service Mgmt" --> DOCKER
    AGENT -- "Service Mgmt" --> K3S
```

**Sources:** [README.md:34-45](), [CLAUDE.md:26-37](), [CONTRIBUTING.md:182-191]()

---

## Key Components

The codebase is organized into a layered workspace that separates low-level virtualization from high-level orchestration [Cargo.toml:1-85]().

### Core Entities and Code Mapping

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Daemon** | `arcbox-daemon` | Main background process; manages lifecycle and gRPC API [Cargo.toml:66](). |
| **CLI** | `arcbox-cli` | User-facing command-line interface (`abctl`) [Cargo.toml:65](). |
| **Privileged Helper** | `arcbox-helper` | Performs root-level operations (routes, DNS, symlinks) [Cargo.toml:67](). |
| **Guest Agent** | `arcbox-agent` | PID 1 inside the VM; handles guest setup and RPC requests [Cargo.toml:74](). |
| **Hypervisor** | `arcbox-vz` / `arcbox-hv` | Wrappers for Apple's Virtualization and Hypervisor frameworks [Cargo.toml:25-26](). |
| **VMM** | `arcbox-vmm` | Orchestrates VM state, devices, and vCPU loops [Cargo.toml:28](). |
| **Networking** | `arcbox-net` | User-space TCP/IP stack, NAT, and DHCP [Cargo.toml:40](). |
| **Fleet Agent** | `arcbox-fleet-agent` | Distributed GitHub Actions runner agent [Cargo.toml:84](). |

### System Logic Flow

The following diagram bridges natural language concepts to the specific Rust crates and modules that implement them.

```mermaid
graph LR
    subgraph "L6-7: Application Layer"
        CMD["'abctl machine start'"] -- calls --> CORE["arcbox-core"]
        CORE -- "starts" --> DAEMON_BIN["arcbox-daemon"]
    end

    subgraph "L4-5: Runtime & RPC"
        CORE -- "Vsock" --> RPC["arcbox-protocol"]
        RPC -- "triggers" --> AGENT["arcbox-agent"]
    end

    subgraph "L1-3: Virtualization"
        DAEMON_BIN -- "configures" --> VZ["arcbox-vz / arcbox-hv"]
        VZ -- "emulates" --> VIRTIO["arcbox-virtio / arcbox-virtio-fs"]
        VZ -- "networks" --> NET["arcbox-net / arcbox-dhcp"]
    end

    subgraph "L0: Common"
        ALL["All Crates"] -- "use" --> CONST["arcbox-constants"]
        ALL -- "use" --> ERR["arcbox-error"]
    end
```

**Sources:** [Cargo.toml:1-85](), [CLAUDE.md:26-37](), [CONTRIBUTING.md:66-79]()

---

## Workspace Layout & Layers

ArcBox follows a strict layered architecture to ensure modularity and maintainability [Cargo.toml:1-85]().

*   **L0: Common**: Shared constants, error types, and logging utilities (e.g., `arcbox-constants`, `arcbox-error`, `arcbox-logging`) [Cargo.toml:7-20]().
*   **L1-3: Virtualization**: Low-level hypervisor bindings (`arcbox-hv`), VMM logic (`arcbox-vmm`), VirtIO device emulations (`arcbox-virtio-*`), and the user-space network stack (`arcbox-net`) [Cargo.toml:25-43]().
*   **L4: RPC**: Protobuf definitions (`arcbox-protocol`), gRPC services (`arcbox-grpc`), and transport layers (`arcbox-transport`) [Cargo.toml:48-50]().
*   **L5: Runtime**: Container management (`arcbox-container`) and OCI image handling (`arcbox-oci`) [Cargo.toml:55-56]().
*   **L6-7: Application**: Core orchestration (`arcbox-core`), Docker API compatibility (`arcbox-docker`), and the main binaries (`arcbox-daemon`, `arcbox-cli`, `arcbox-helper`) [Cargo.toml:61-69]().

For a detailed breakdown of the directory structure, see [Repository Structure & Workspace Layout](#1.2).

**Sources:** [Cargo.toml:1-85](), [CLAUDE.md:26-37]()

---

## Detailed Documentation

*   [Getting Started & Installation](#1.1) — Prerequisites (macOS 13+, Apple Silicon), code signing requirements (Developer ID), and building the guest agent via musl-cross [CONTRIBUTING.md:22-46]().
*   [Repository Structure & Workspace Layout](#1.2) — Deep dive into the Cargo workspace, directory purpose, and the layered architecture [CONTRIBUTING.md:66-79]().

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTICE.md](NOTICE.md)
- [README.md](README.md)
- [app/AGENTS.md](app/AGENTS.md)
- [app/arcbox-cli/README.md](app/arcbox-cli/README.md)
- [app/arcbox/README.md](app/arcbox/README.md)
- [bundle/arcbox.dev.entitlements](bundle/arcbox.dev.entitlements)
- [bundle/arcbox.entitlements](bundle/arcbox.entitlements)
- [devenv.yaml](devenv.yaml)
- [scripts/dev.arcbox.daemon.plist](scripts/dev.arcbox.daemon.plist)
- [scripts/docker-cli-e2e.sh](scripts/docker-cli-e2e.sh)
- [scripts/install.sh](scripts/install.sh)
- [tests/e2e/AGENTS.md](tests/e2e/AGENTS.md)
- [virt/AGENTS.md](virt/AGENTS.md)
- [virt/arcbox-virtio-blk/AGENTS.md](virt/arcbox-virtio-blk/AGENTS.md)
- [virt/arcbox-vmm/AGENTS.md](virt/arcbox-vmm/AGENTS.md)
- [virt/arcbox-vz/README.md](virt/arcbox-vz/README.md)
- [xtask/AGENTS.md](xtask/AGENTS.md)

</details>



This page provides technical instructions for installing ArcBox from source or via Homebrew, setting up the development environment, and performing the initial daemon configuration. ArcBox is a high-performance Rust-based runtime designed for macOS and Linux, with a primary focus on Apple Silicon performance [CLAUDE.md:5-25]().

## Prerequisites

Before installing ArcBox, ensure your system meets the following requirements:

| Requirement | Specification |
| :--- | :--- |
| **Operating System** | macOS 13 (Ventura) or later [CONTRIBUTING.md:25](), [virt/arcbox-vz/README.md:20]() |
| **Architecture** | Apple Silicon (M1/M2/M3/M4) [README.md:178](), [CLAUDE.md:22]() |
| **Rust Toolchain** | Rust 1.85+ [CONTRIBUTING.md:24](), [README.md:10]() |
| **Build Tools** | Xcode Command Line Tools (`xcode-select --install`) [CONTRIBUTING.md:25]() |
| **External CLI** | Docker CLI (ArcBox replaces the engine, not the CLI) [README.md:179-180]() |
| **Cross-Compile** | `musl-cross` for guest agent compilation [CONTRIBUTING.md:28]() |

**Sources:** [README.md:10, 178-180](), [CONTRIBUTING.md:24-28](), [CLAUDE.md:22](), [virt/arcbox-vz/README.md:20]()

---

## Installation Methods

### Homebrew (Recommended)
ArcBox is available via a custom tap. This method handles the binary placement and basic setup.
```bash
brew install --cask arcboxlabs/tap/arcbox
```
[README.md:35-36]()

### Installation Script
A convenience script is provided for quick installation on macOS. It detects architecture, resolves the latest version from GitHub, and applies basic codesigning [scripts/install.sh:52-114]().
```bash
curl -fsSL https://get.arcbox.dev | bash
```
[README.md:38-39]()

### From Source
Building from source requires manual code signing to satisfy macOS `Virtualization.framework` requirements.

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/arcboxlabs/arcbox.git
    cd arcbox
    ```
2.  **Build Host Binaries:**
    The project uses a `Makefile` to simplify the build and signing process [CONTRIBUTING.md:12-17]().
    ```bash
    make build-cli build-daemon
    ```
3.  **Cross-compile Guest Agent:**
    The `arcbox-agent` must be built for the Linux guest. This requires the `aarch64-unknown-linux-musl` target [CONTRIBUTING.md:30-46]().
    ```bash
    brew install FiloSottile/musl-cross/musl-cross
    rustup target add aarch64-unknown-linux-musl
    make build-agent
    cp target/aarch64-unknown-linux-musl/release/arcbox-agent ~/.arcbox/bin/
    ```

**Sources:** [README.md:35-39](), [CONTRIBUTING.md:8-46](), [scripts/install.sh:1-114]()

---

## Code Signing & Entitlements

ArcBox uses restricted macOS entitlements that require a **Developer ID Application** certificate and a **provisioning profile**. Ad-hoc signing (`-s -`) will result in the kernel killing the process (exit code 137) because restricted entitlements like `com.apple.vm.networking` are ignored without a valid Apple-signed profile [CONTRIBUTING.md:98-105, 169-173]().

### Required Entitlements
The following entitlements are defined in `bundle/arcbox.entitlements`:
*   `com.apple.security.virtualization`: Access to Virtualization.framework [bundle/arcbox.entitlements:6]()
*   `com.apple.security.hypervisor`: Low-level hypervisor access [bundle/arcbox.entitlements:10]()
*   `com.apple.vm.networking`: Direct `vmnet.framework` access without root [bundle/arcbox.entitlements:21]()

### Manual Signing Command
```bash
codesign --force --options runtime \
    --entitlements bundle/arcbox.entitlements \
    -s "Developer ID Application: ArcBox, Inc. (422ACSY6Y5)" \
    target/debug/arcbox-daemon
```
[CONTRIBUTING.md:131-135]()

**Sources:** [CONTRIBUTING.md:98-173](), [bundle/arcbox.entitlements:1-34]()

---

## Data Flow: Setup & Initialization

The setup process involves establishing the directory structure and ensuring the daemon can acquire its singleton lock.

### Setup Entity Mapping
"Natural Language Space" to "Code Entity Space"

```mermaid
graph TD
    subgraph "Host Filesystem"
        DATA_DIR["$HOME/.arcbox/"]
        RUN_DIR["$HOME/.arcbox/run/"]
        BIN_DIR["$HOME/.arcbox/bin/"]
        LOCK_FILE["daemon.lock"]
        PLIST["dev.arcbox.daemon.plist"]
    end

    subgraph "CLI Space (abctl)"
        DAEMON_CMD["abctl daemon start"]
        SETUP_CMD["abctl setup install"]
    end

    subgraph "Daemon Space (arcbox-daemon)"
        INIT_EARLY["init_early"]
        ACQUIRE_LOCK["acquire_lock"]
        START_GRPC["start_grpc"]
    end

    SETUP_CMD -- "creates" --> DATA_DIR
    SETUP_CMD -- "registers" --> PLIST
    DAEMON_CMD -- "invokes" --> INIT_EARLY
    INIT_EARLY -- "configures" --> RUN_DIR
    ACQUIRE_LOCK -- "flock" --> LOCK_FILE
    START_GRPC -- "listens on" --> RUN_DIR

```
**Sources:** [CLAUDE.md:84-88](), [CONTRIBUTING.md:43-46](), [scripts/install.sh:13-21](), [scripts/dev.arcbox.daemon.plist:23-31]()

---

## Running the Daemon

### First-Time Startup
Once binaries are installed and signed, start the daemon and enable Docker compatibility:
```bash
abctl daemon start
abctl docker enable
```
[README.md:42-43]()

### Filesystem Layout
ArcBox centralizes its state in the user's home directory.

| Path | Purpose |
| :--- | :--- |
| `~/.arcbox/bin/` | Guest agent and CLI binaries [CONTRIBUTING.md:45]() |
| `~/.arcbox/run/` | Runtime sockets and `daemon.lock` [scripts/install.sh:220]() |
| `~/Library/Logs/arcbox/` | Daemon stdout/stderr logs [scripts/dev.arcbox.daemon.plist:48-53]() |
| `~/Library/LaunchAgents/` | `dev.arcbox.daemon.plist` for autostart [scripts/dev.arcbox.daemon.plist:7-8]() |

### Privileged Helper
Certain operations (like route management) require root. The `arcbox-helper` is executed via `sudo` or installed as a system-wide `LaunchDaemon` [CONTRIBUTING.md:182-192]().
```bash
make run-helper
```
[CONTRIBUTING.md:16]()

**Sources:** [README.md:41-43](), [CONTRIBUTING.md:15-17, 43-46, 182-192](), [scripts/dev.arcbox.daemon.plist:1-82](), [scripts/install.sh:13-22]()

---

## Docker Integration

ArcBox acts as a drop-in Docker engine by proxying the Docker API to the guest VM.

### Enabling the Context
The `abctl docker enable` command creates and activates a Docker context named `arcbox`, pointing the Docker CLI to the ArcBox Unix socket [README.md:59]().

### Binary Entity Relationship
```mermaid
graph LR
    subgraph "User Environment"
        DOCKER_CLI["docker cli"]
        CONTEXT["arcbox context"]
    end

    subgraph "ArcBox Host"
        DAEMON["arcbox-daemon"]
        UDS["arcbox-docker.sock"]
    end

    subgraph "Guest VM"
        AGENT["arcbox-agent"]
        DOCKERD["dockerd"]
    end

    DOCKER_CLI -- "uses" --> CONTEXT
    CONTEXT -- "connects to" --> UDS
    UDS -- "handled by" --> DAEMON
    DAEMON -- "vsock proxy" --> AGENT
    AGENT -- "proxies to" --> DOCKERD

```

**Sources:** [README.md:54-66](), [CLAUDE.md:32-33](), [CONTRIBUTING.md:182-192]()

---

# Page: Repository Structure & Workspace Layout

# Repository Structure & Workspace Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [app/AGENTS.md](app/AGENTS.md)
- [app/arcbox-cli/README.md](app/arcbox-cli/README.md)
- [fleet/CHANGELOG.md](fleet/CHANGELOG.md)
- [fleet/arcbox-fleet-agent/Cargo.toml](fleet/arcbox-fleet-agent/Cargo.toml)
- [guest/arcbox-agent/src/config.rs](guest/arcbox-agent/src/config.rs)
- [tests/e2e/AGENTS.md](tests/e2e/AGENTS.md)
- [virt/AGENTS.md](virt/AGENTS.md)
- [virt/arcbox-virtio-blk/AGENTS.md](virt/arcbox-virtio-blk/AGENTS.md)
- [virt/arcbox-vm/Cargo.toml](virt/arcbox-vm/Cargo.toml)
- [virt/arcbox-vm/README.md](virt/arcbox-vm/README.md)
- [virt/arcbox-vmm/AGENTS.md](virt/arcbox-vmm/AGENTS.md)
- [virt/arcbox-vz/README.md](virt/arcbox-vz/README.md)
- [virt/arcbox-vz/build.rs](virt/arcbox-vz/build.rs)
- [virt/arcbox-vz/shim/.gitignore](virt/arcbox-vz/shim/.gitignore)
- [virt/arcbox-vz/shim/.swift-format](virt/arcbox-vz/shim/.swift-format)
- [virt/arcbox-vz/shim/Package.swift](virt/arcbox-vz/shim/Package.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Support.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Support.swift)
- [xtask/AGENTS.md](xtask/AGENTS.md)

</details>



This page details the physical and logical organization of the ArcBox codebase. ArcBox is structured as a large Cargo workspace consisting of over 50 crates, organized into a layered architecture that separates low-level virtualization primitives from high-level application logic and guest-side agents.

## Workspace Organization

The repository follows a strictly layered directory structure defined in the root `Cargo.toml` [[Cargo.toml:1-85]](). Each layer corresponds to a specific level of abstraction in the system.

### L0: Common
The foundation layer containing utility crates shared across the entire workspace, including both host and guest components.
*   **`common/arcbox-constants`**: Shared path definitions, port numbers, and system-wide constants [[Cargo.toml:7]]().
*   **`common/arcbox-error`**: Centralized error types and error handling utilities [[Cargo.toml:9]]().
*   **`common/arcbox-dns`**: DNS protocol parsing and logic used by both the host network stack and the guest agent [[Cargo.toml:10]]().
*   **`common/arcbox-asset`**: Utilities for managing boot assets (kernels, rootfs) and CDN downloads [[Cargo.toml:11]]().
*   **`common/arcbox-datapath` & `common/arcbox-packet`**: Low-level networking primitives for the userspace stack [[Cargo.toml:15-16]]().

### L1-3: Virtualization
The core virtualization stack responsible for hardware emulation and VM management.
*   **`virt/arcbox-hv` & `virt/arcbox-vz`**: Low-level bindings for Hypervisor.framework and Virtualization.framework [[Cargo.toml:25-26]]().
*   **`virt/arcbox-vmm`**: The Virtual Machine Monitor that orchestrates vCPUs, memory, and device dispatch [[Cargo.toml:28]]().
*   **`virt/arcbox-virtio-*`**: Granular implementations of VirtIO device protocols (Net, Blk, Fs, Vsock, Console, Balloon, Rng) [[Cargo.toml:29-37]]().
*   **`virt/arcbox-net`**: The userspace network datapath implementation [[Cargo.toml:40]]().
*   **`virt/arcbox-vm`**: Management for Firecracker-based microVMs used in the Sandbox tier [[Cargo.toml:38]]().

### L4: RPC & Transport
Defines how different components communicate across boundaries (Host-to-Guest, CLI-to-Daemon).
*   **`rpc/arcbox-protocol`**: Protobuf definitions for all internal and external APIs [[Cargo.toml:48]]().
*   **`rpc/arcbox-grpc`**: Generated gRPC client/server code [[Cargo.toml:49]]().
*   **`rpc/arcbox-transport`**: Custom transport abstractions for communication over Unix Sockets and VirtIO-Vsock [[Cargo.toml:50]]().

### L5: Runtime
Orchestration logic for containers and OCI-compliant workloads.
*   **`runtime/arcbox-container`**: Logic for managing container lifecycles and backends [[Cargo.toml:55]]().
*   **`runtime/arcbox-oci`**: OCI image and bundle handling [[Cargo.toml:56]]().

### L6-7: Application
User-facing binaries and the central orchestration daemon.
*   **`app/arcbox-daemon`**: The main background process that manages the system state [[Cargo.toml:66]]().
*   **`app/arcbox-cli`**: The `abctl` command-line tool [[Cargo.toml:65]]().
*   **`app/arcbox-core`**: The "brain" of the daemon, containing the `VmLifecycleManager` and `MachineManager` [[Cargo.toml:61]]().
*   **`app/arcbox-docker`**: The Docker-compatible REST API server [[Cargo.toml:63]]().
*   **`app/arcbox-helper`**: A privileged helper for root-level host operations [[Cargo.toml:67]]().

### Guest & Fleet Components
*   **`guest/arcbox-agent`**: The Rust binary that runs as PID 1 inside the Linux guest VM [[Cargo.toml:74]]().
*   **`fleet/arcbox-fleet-agent`**: Cross-platform runner agent for GitHub Actions jobs [[Cargo.toml:84]]().

**Sources:** [[Cargo.toml:1-85]](), [[CLAUDE.md:26-36]](), [[fleet/arcbox-fleet-agent/Cargo.toml:1-10]]()

---

## Layered Architecture & Data Flow

ArcBox uses a "Layered Onion" architecture. Higher layers depend on lower layers, but lower layers (like `virt`) have no knowledge of the application logic in `app`.

### System Dependency Graph
The following diagram illustrates how the core crates relate to one another and the flow of control from the CLI down to the Hypervisor.

**Title: ArcBox Crate Dependency & Control Flow**
```mermaid
graph TD
    subgraph "Application Layer (L6-7)"
        [abctl] --> [arcbox-grpc]
        [arcbox-daemon] --> [arcbox-api]
        [arcbox-api] --> [arcbox-core]
        [arcbox-daemon] --> [arcbox-docker]
    end

    subgraph "Runtime & RPC (L4-5)"
        [arcbox-core] --> [arcbox-container]
        [arcbox-core] --> [arcbox-protocol]
        [arcbox-docker] --> [arcbox-transport]
    end

    subgraph "Virtualization Layer (L1-3)"
        [arcbox-core] --> [arcbox-vmm]
        [arcbox-core] --> [arcbox-net]
        [arcbox-vmm] --> [arcbox-virtio-core]
        [arcbox-vmm] --> [arcbox-vz]
        [arcbox-vmm] --> [arcbox-hv]
    end

    subgraph "Common (L0)"
        [arcbox-core] --> [arcbox-constants]
        [arcbox-net] --> [arcbox-dns]
        [arcbox-vmm] --> [arcbox-error]
    end

    subgraph "Guest Space"
        [arcbox-agent] -. "Vsock RPC" .-> [arcbox-protocol]
    end
```
**Sources:** [[Cargo.toml:1-85]](), [[CLAUDE.md:26-36]](), [[Cargo.lock:178-189]]()

---

## Data Directories & Workspace Layout

Outside of the `src` directories, the repository contains several key folders for management and distribution:

| Directory | Purpose |
| :--- | :--- |
| `bundle/` | Templates and resources for building the macOS `.app` bundle. |
| `docs/` | Technical documentation, architecture ADRs, and lifecycle guides [[CLAUDE.md:36]](). |
| `tests/` | End-to-end (E2E) integration tests and the test harness [[Cargo.toml:75]](). |
| `xtask/` | Custom cargo commands for development automation [[Cargo.toml:77]](). |

### Path Resolution
ArcBox uses a standardized filesystem layout for its data, managed primarily by `arcbox-constants`. On macOS, this defaults to `~/.arcbox/`.

**Title: Natural Language Space to Code Entity Mapping (Paths)**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["Configuration Path"]
        B["Runtime Sockets"]
        C["VM Images"]
        D["Logs"]
    end

    subgraph "Code Entity Space (arcbox-constants)"
        A --> E["Config::config_dir()"]
        B --> F["HostLayout::run_dir()"]
        C --> G["HostLayout::data_dir()"]
        D --> H["HostLayout::log_dir()"]
    end

    subgraph "Physical Path (macOS Default)"
        E --> I["~/.config/arcbox/"]
        F --> J["~/.arcbox/run/"]
        G --> K["~/.arcbox/data/"]
        H --> L["~/.arcbox/log/"]
    end
```
**Sources:** [[CLAUDE.md:84-89]](), [[guest/arcbox-agent/src/config.rs:13-24]](), [[Cargo.toml:220]]()

---

## Release & Versioning Logic

The repository uses `release-please` to manage versioning and changelog generation.

*   **Version Pinning**: The workspace version is centrally defined in the root `Cargo.toml` and synchronized across all crates [[Cargo.toml:88]]().
*   **Manifest**: The `.release-please-manifest.json` tracks the current release version (e.g., `0.5.3`) [[.release-please-manifest.json:1-4]]().
*   **Guest Agent Cross-Compilation**: The guest agent is cross-compiled for Linux using the `musl` toolchain as defined in the Cargo configuration [[.cargo/config.toml:4-9]]() and [[.cargo/config.toml:32-39]]().

**Sources:** [[Cargo.toml:87-94]](), [[.release-please-manifest.json:1-4]](), [[.cargo/config.toml:1-39]]()

---

# Page: Daemon & CLI

# Daemon & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-cli/Cargo.toml](app/arcbox-cli/Cargo.toml)
- [app/arcbox-cli/src/commands/daemon.rs](app/arcbox-cli/src/commands/daemon.rs)
- [app/arcbox-cli/src/commands/disk.rs](app/arcbox-cli/src/commands/disk.rs)
- [app/arcbox-cli/src/commands/docker.rs](app/arcbox-cli/src/commands/docker.rs)
- [app/arcbox-cli/src/commands/internal.rs](app/arcbox-cli/src/commands/internal.rs)
- [app/arcbox-cli/src/commands/mod.rs](app/arcbox-cli/src/commands/mod.rs)
- [app/arcbox-cli/src/commands/setup.rs](app/arcbox-cli/src/commands/setup.rs)
- [app/arcbox-cli/src/commands/symlink.rs](app/arcbox-cli/src/commands/symlink.rs)
- [app/arcbox-cli/src/commands/top.rs](app/arcbox-cli/src/commands/top.rs)
- [app/arcbox-cli/src/main.rs](app/arcbox-cli/src/main.rs)
- [app/arcbox-core/src/config.rs](app/arcbox-core/src/config.rs)
- [app/arcbox-daemon/Cargo.toml](app/arcbox-daemon/Cargo.toml)
- [app/arcbox-daemon/src/context.rs](app/arcbox-daemon/src/context.rs)
- [app/arcbox-daemon/src/main.rs](app/arcbox-daemon/src/main.rs)
- [app/arcbox-daemon/src/self_setup/cli_tools.rs](app/arcbox-daemon/src/self_setup/cli_tools.rs)
- [app/arcbox-daemon/src/shutdown.rs](app/arcbox-daemon/src/shutdown.rs)
- [app/arcbox-daemon/src/startup/assets.rs](app/arcbox-daemon/src/startup/assets.rs)
- [app/arcbox-daemon/src/startup/lock.rs](app/arcbox-daemon/src/startup/lock.rs)
- [app/arcbox-daemon/src/startup/mod.rs](app/arcbox-daemon/src/startup/mod.rs)
- [app/arcbox-daemon/src/startup/pipeline.rs](app/arcbox-daemon/src/startup/pipeline.rs)
- [app/arcbox-daemon/src/startup/resource_cleanup.rs](app/arcbox-daemon/src/startup/resource_cleanup.rs)
- [docs/daemon-lifecycle.md](docs/daemon-lifecycle.md)

</details>



The ArcBox host-side architecture is comprised of two primary components: the `arcbox-daemon`, which orchestrates the virtualization and networking stack, and `abctl`, the unified command-line interface for user interaction. These components communicate over a gRPC API layer to manage the lifecycle of machines, sandboxes, and Docker integrations.

## Components Overview

The following diagram illustrates the relationship between the user-facing CLI, the background daemon, and the privileged helper.

### Host Component Architecture
```mermaid
graph TD
    subgraph "User_Space"
        [abctl_CLI] -- "gRPC (Unix Socket)" --> [arcbox-daemon_Process]
        [Docker-CLI] -- "HTTP (Unix Socket)" --> [arcbox-daemon_Process]
    end

    subgraph "Daemon_Process"
        [arcbox-daemon_Process] --> [arcbox_api::MachineServiceImpl]
        [arcbox-daemon_Process] --> [arcbox_docker::DockerApiServer]
        [arcbox-daemon_Process] --> [arcbox_core::Runtime]
    end

    subgraph "Privileged_Execution"
        [arcbox-daemon_Process] -- "tarpc (Unix Socket)" --> [arcbox-helper_Daemon]
        [arcbox-helper_Daemon] --> [Route/DNS/Symlink_Mutations]
    end

    style [arcbox-daemon_Process] stroke-width:2px
```
**Sources:** [app/arcbox-daemon/src/main.rs:134-161](), [app/arcbox-cli/src/main.rs:68-95](), [app/arcbox-daemon/src/startup/pipeline.rs:68-80]()

---

## arcbox-daemon: The Orchestrator

The `arcbox-daemon` is a long-running background process responsible for the entire ArcBox runtime. It manages the Virtualization.framework VM, provides the Docker-compatible API socket, and handles DNS/networking reconciliation.

### Startup Lifecycle
The daemon follows a strict multi-phase startup sequence implemented as a typed pipeline in `startup::pipeline` [app/arcbox-daemon/src/startup/pipeline.rs:1-30]().

1.  **Early Init (`init_early`):** Resolves the `HostLayout`, initializes directories, and prepares the `EarlyContext` [app/arcbox-daemon/src/startup/mod.rs:37-87]().
2.  **Lock Acquisition (`acquire_lock`):** Acquires an exclusive `flock` on `daemon.lock` via `DaemonLock` to prevent concurrent instances and terminate stale processes [app/arcbox-daemon/src/startup/mod.rs:96-124]().
3.  **Control Plane (`start_control_plane`):** Starts the gRPC server so clients can observe the `SetupState` phase progression [app/arcbox-daemon/src/startup/pipeline.rs:69-80]().
4.  **Resource Cleanup (`wait_for_resources`):** On macOS, ensures orphaned Virtualization.framework XPC helpers from previous crashes have released disk images like `docker.img` [app/arcbox-daemon/src/startup/mod.rs:141-180]().
5.  **Asset Preparation (`prepare_assets`):** Reconciles bundle-provided binaries with downloaded boot assets (kernel, rootfs) [app/arcbox-daemon/src/startup/assets.rs:40-61]().
6.  **Runtime Boot (`boot_runtime`):** Initializes the `arcbox_core::Runtime` and starts the primary Linux VM [app/arcbox-daemon/src/startup/pipeline.rs:125-132]().
7.  **Service Start (`start_runtime_services`):** Finalizes networking, mounts NFS exports, and opens the Docker API socket [app/arcbox-daemon/src/startup/pipeline.rs:143-158]().

For a deep dive into the state machine and recovery logic, see [arcbox-daemon: Lifecycle & Startup](#2.1).

**Sources:** [app/arcbox-daemon/src/main.rs:163-181](), [app/arcbox-daemon/src/startup/pipeline.rs:32-202](), [app/arcbox-daemon/src/startup/mod.rs:1-124]()

---

## abctl: Command-Line Interface

`abctl` (ArcBox Control) is the primary entry point for users. It is a multi-call binary that handles everything from daemon management to Kubernetes orchestration. It uses `clap` for command parsing and `tonic` for gRPC communication [app/arcbox-cli/src/commands/mod.rs:72-115]().

### Key Subcommands
| Command | Description |
| :--- | :--- |
| `daemon` | Controls the background process: `start`, `stop`, and `status` [app/arcbox-cli/src/commands/daemon.rs:75-80](). |
| `machine` | Lifecycle management for the primary Linux VM [app/arcbox-cli/src/commands/mod.rs:118](). |
| `sandbox` | Firecracker-based microVM management [app/arcbox-cli/src/commands/mod.rs:131](). |
| `docker` | Manages Docker CLI context and tool integration [app/arcbox-cli/src/commands/mod.rs:135](). |
| `setup` | Installs shell integration (PATH, completions, profile) [app/arcbox-cli/src/commands/setup.rs:17-29](). |
| `migrate` | Imports workloads from Docker Desktop or OrbStack [app/arcbox-cli/src/commands/mod.rs:127](). |
| `system` | Configures the hypervisor backend (VZ vs HV) [app/arcbox-cli/src/commands/mod.rs:141](). |

For detailed command usage and shell integration mechanics, see [abctl: Command-Line Interface](#2.2).

**Sources:** [app/arcbox-cli/src/main.rs:68-95](), [app/arcbox-cli/src/commands/mod.rs:115-194](), [app/arcbox-cli/src/commands/daemon.rs:25-72]()

---

## arcbox-helper: Privileged Operations

The `arcbox-helper` is a privileged daemon that performs system-level mutations that `arcbox-daemon` cannot do as a standard user. It is typically installed via `abctl _install` [app/arcbox-cli/src/commands/mod.rs:175-177]().

### Responsibilities
*   **Networking:** Management of L3 routes and bridge interfaces.
*   **DNS:** Integration with the macOS resolver system (`/etc/resolver/`).
*   **Filesystem:** Creating symlinks in `/usr/local/bin` for `docker` and `docker-compose` to point to ArcBox binaries [app/arcbox-cli/src/commands/setup.rs:142-165]().

For details on the RPC interface and installation process, see [arcbox-helper: Privileged Operations](#2.3).

**Sources:** [app/arcbox-cli/src/commands/setup.rs:114-175](), [app/arcbox-daemon/Cargo.toml:19]()

---

## Filesystem Layout

ArcBox organizes its state using the `HostLayout` abstraction, which resolves paths based on the `ArcboxProfile` (Production vs Development) [app/arcbox-daemon/src/startup/mod.rs:38-41]().

### Host Directory Structure
```mermaid
graph TD
    [HostLayout] --> [data_dir]
    [data_dir] --> [run_dir]
    [data_dir] --> [log_dir]
    [data_dir] --> [data_subdir]
    [data_dir] --> [bin_dir]
    
    [run_dir] --> ["lock_file (daemon.lock)"]
    [run_dir] --> ["grpc_socket (arcbox.sock)"]
    [run_dir] --> ["docker_socket (docker.sock)"]
    
    [log_dir] --> ["daemon.log"]
    
    [bin_dir] --> ["abctl (symlink)"]
    [bin_dir] --> ["arcbox-agent (binary)"]
```

| Path Component | Code Reference | Purpose |
| :--- | :--- | :--- |
| `run/` | `layout.run_dir` | Unix sockets and lock files [app/arcbox-daemon/src/startup/mod.rs:52]() |
| `log/` | `layout.log_dir` | Host daemon and guest console logs [app/arcbox-daemon/src/main.rs:86]() |
| `data/` | `layout.data_subdir` | Persistent VM disk images (`docker.img`) [app/arcbox-core/src/config.rs:137-140]() |
| `bin/` | `bin_dir()` | Staged binaries for the guest agent [app/arcbox-daemon/src/startup/assets.rs:181-182]() |

**Sources:** [app/arcbox-daemon/src/startup/mod.rs:37-65](), [app/arcbox-core/src/config.rs:135-191](), [app/arcbox-cli/src/commands/setup.rs:77-91]()

---

# Page: arcbox-daemon: Lifecycle & Startup

# arcbox-daemon: Lifecycle & Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/mod.rs](app/arcbox-api/src/grpc/mod.rs)
- [app/arcbox-api/src/lib.rs](app/arcbox-api/src/lib.rs)
- [app/arcbox-cli/Cargo.toml](app/arcbox-cli/Cargo.toml)
- [app/arcbox-cli/src/commands/daemon.rs](app/arcbox-cli/src/commands/daemon.rs)
- [app/arcbox-cli/src/commands/disk.rs](app/arcbox-cli/src/commands/disk.rs)
- [app/arcbox-cli/src/commands/install.rs](app/arcbox-cli/src/commands/install.rs)
- [app/arcbox-core/src/config.rs](app/arcbox-core/src/config.rs)
- [app/arcbox-daemon/Cargo.toml](app/arcbox-daemon/Cargo.toml)
- [app/arcbox-daemon/src/context.rs](app/arcbox-daemon/src/context.rs)
- [app/arcbox-daemon/src/main.rs](app/arcbox-daemon/src/main.rs)
- [app/arcbox-daemon/src/recovery.rs](app/arcbox-daemon/src/recovery.rs)
- [app/arcbox-daemon/src/services.rs](app/arcbox-daemon/src/services.rs)
- [app/arcbox-daemon/src/shutdown.rs](app/arcbox-daemon/src/shutdown.rs)
- [app/arcbox-daemon/src/startup/assets.rs](app/arcbox-daemon/src/startup/assets.rs)
- [app/arcbox-daemon/src/startup/lock.rs](app/arcbox-daemon/src/startup/lock.rs)
- [app/arcbox-daemon/src/startup/mod.rs](app/arcbox-daemon/src/startup/mod.rs)
- [app/arcbox-daemon/src/startup/pipeline.rs](app/arcbox-daemon/src/startup/pipeline.rs)
- [app/arcbox-daemon/src/startup/resource_cleanup.rs](app/arcbox-daemon/src/startup/resource_cleanup.rs)
- [docs/daemon-lifecycle.md](docs/daemon-lifecycle.md)
- [rpc/arcbox-grpc/build.rs](rpc/arcbox-grpc/build.rs)
- [rpc/arcbox-grpc/src/lib.rs](rpc/arcbox-grpc/src/lib.rs)
- [rpc/arcbox-protocol/build.rs](rpc/arcbox-protocol/build.rs)
- [rpc/arcbox-protocol/proto/stats.proto](rpc/arcbox-protocol/proto/stats.proto)

</details>



The `arcbox-daemon` is the central orchestration process for ArcBox. It manages the lifecycle of the virtual machine, user-space networking, Docker API proxying, and the gRPC interface used by the CLI and desktop application. It is designed to be resilient, supporting stale-daemon takeover, graceful shutdown, and resource recovery.

## Startup Sequence

The daemon follows a strict, typed pipeline of eight ordered steps defined in `app/arcbox-daemon/src/startup/pipeline.rs` [app/arcbox-daemon/src/startup/pipeline.rs:22-202](). Each step consumes the previous step's context type, ensuring the startup order is enforced by the Rust compiler [app/arcbox-daemon/src/main.rs:163-181]().

### 1. Phase: Prepare Host (`prepare_host`)
The daemon first resolves its environment, including data directories, socket paths, and profile settings.
*   **Action:** Calls `init_early` to resolve `HostLayout`, create directories (`~/.arcbox/run`, `log`, `data`), and restrict permissions on the run directory [app/arcbox-daemon/src/startup/mod.rs:37-87]().
*   **Key Entity:** Returns `EarlyContext` [app/arcbox-daemon/src/context.rs:29-45]().

### 2. Phase: Acquire Lease (`acquire_daemon_lease`)
To prevent multiple daemons from conflicting, the process must acquire an exclusive POSIX advisory lock (`flock`) on `daemon.lock` [app/arcbox-daemon/src/startup/mod.rs:96-124]().
*   **Mechanism:** `DaemonLock` handles stale daemon detection and termination [app/arcbox-daemon/src/startup/lock.rs:28-73]().
*   **Transition:** Produces `DaemonContext`, which guarantees the lock is held [app/arcbox-daemon/src/startup/mod.rs:110-123]().

### 3. Phase: Control Plane (`start_control_plane`)
The gRPC server starts immediately after the lock is acquired. This allows the `SystemService` to stream `SetupPhase` updates to the desktop app or CLI while slow runtime phases (like VM boot) are still in progress [app/arcbox-daemon/src/startup/pipeline.rs:69-80]().
*   **Action:** Binds `arcbox.sock` and registers services including `MachineService`, `SandboxService`, and `SystemService` [app/arcbox-daemon/src/services.rs:40-114]().

### 4. Phase: Release Stale Resources (`release_stale_resources`)
On macOS, orphaned `Virtualization.framework` XPC helpers may still hold handles on disk images (e.g., `docker.img`) after a crash.
*   **Action:** Calls `wait_for_resources`, which blocks until holders release the files, reporting `SetupPhase::CleaningUp` [app/arcbox-daemon/src/startup/mod.rs:141-185]().

### 5. Phase: Prepare Assets (`prepare_assets`)
Reconciles boot assets (kernel, rootfs, agent) into the data directory [app/arcbox-daemon/src/startup/assets.rs:40-61]().
*   **Mechanism:** Seeds files from the app bundle first, then falls back to network downloads if missing [app/arcbox-daemon/src/startup/assets.rs:102-150]().

### 6. Phase: Boot Runtime (`boot_runtime`)
Constructs the `arcbox_core::Runtime` and begins the System VM boot process [app/arcbox-daemon/src/startup/pipeline.rs:125-133]().
*   **Action:** Invokes `init_runtime`, which populates the `SharedRuntime` used by gRPC services [app/arcbox-daemon/src/startup/mod.rs:191-207]().

### 7. Phase: Runtime Services (`start_runtime_services`)
Starts services that depend on an active VM, such as the DNS forwarder, Docker API server, and Kubernetes proxy [app/arcbox-daemon/src/services.rs:119-178]().
*   **Recovery:** Runs `recovery::run` to reconcile host routes and DNS resolver files via `arcbox-helper` [app/arcbox-daemon/src/recovery.rs:20-169]().

### 8. Phase: Mark Ready (`mark_ready`)
Sets `SetupPhase::Ready`, logs the API endpoints, and transitions to the main event loop [app/arcbox-daemon/src/startup/pipeline.rs:169-202]().

**Sources:** [app/arcbox-daemon/src/main.rs:163-181](), [app/arcbox-daemon/src/startup/mod.rs:32-207](), [app/arcbox-daemon/src/startup/pipeline.rs:1-220](), [docs/daemon-lifecycle.md:3-34]().

---

## Daemon Startup Context Evolution

The following diagram illustrates how the daemon transitions through its typed pipeline, evolving its internal state from `EarlyContext` to a `ReadyDaemon`.

```mermaid
graph TD
    subgraph "Phase 1: Early"
        A["Startup::from_args"] --> B["prepare_host()"]
        B --> C["EarlyContext"]
        style C stroke-dasharray: 5 5
    end

    subgraph "Phase 2: Lock"
        C --> D["acquire_daemon_lease()"]
        D -- "flock(LOCK_EX)" --> E["DaemonLock"]
        D --> F["DaemonContext"]
    end

    subgraph "Phase 3: Control Plane"
        F --> G["start_control_plane()"]
        G --> H["services::start_grpc()"]
    end

    subgraph "Phase 4: Resources"
        H --> I["release_stale_resources()"]
        I -- "macOS" --> J["resource_cleanup::wait_for_resources"]
    end

    subgraph "Phase 5: Assets"
        J --> K["prepare_assets()"]
        K --> L["assets::seed_from_bundle"]
    end

    subgraph "Phase 6: Runtime"
        L --> M["boot_runtime()"]
        M --> N["arcbox_core::Runtime"]
    end

    subgraph "Phase 7: Services"
        N --> O["start_runtime_services()"]
        O --> P["recovery::run()"]
    end

    P --> Q["mark_ready()"]
    Q --> R["ReadyDaemon"]
```
**Sources:** [app/arcbox-daemon/src/startup/pipeline.rs:1-202](), [app/arcbox-daemon/src/startup/mod.rs:32-207]().

---

## Daemon Lock & Stale Takeover

ArcBox uses a POSIX advisory lock (`flock(2)`) on `~/.arcbox/run/daemon.lock` to ensure only one daemon instance runs per profile [app/arcbox-daemon/src/startup/lock.rs:15-17]().

1.  **Non-blocking Probe:** The daemon attempts `flock(LOCK_EX | LOCK_NB)`. If it fails with `EWOULDBLOCK`, a lock is already held [app/arcbox-daemon/src/startup/lock.rs:87-99]().
2.  **Stale Verification:** It reads the PID from the lock file and checks if the process name is `arcbox-daemon` [app/arcbox-daemon/src/startup/lock.rs:44-50]().
3.  **Termination:** If a stale daemon is found, it sends `SIGTERM`, waits up to 30 seconds for a graceful exit, and falls back to `SIGKILL` if necessary [app/arcbox-daemon/src/startup/mod.rs:96-101]().
4.  **Acquisition:** Once the previous holder exits (releasing the flock automatically via the kernel), the new daemon acquires the lock and writes its PID [app/arcbox-daemon/src/startup/lock.rs:55-70]().

**Sources:** [app/arcbox-daemon/src/startup/lock.rs:1-112](), [docs/daemon-lifecycle.md:65-97]().

---

## SetupPhase State Machine

The `SetupPhase` tracks progress for external observers (Desktop App, CLI).

| Phase | Description | Trigger |
| :--- | :--- | :--- |
| `Initializing` | Starting up, resolving host layout. | `init_early` |
| `CleaningUp` | Waiting for disk image handles (macOS). | `wait_for_resources` |
| `DownloadingAssets` | Fetching kernel/rootfs if not cached. | `prepare_assets` |
| `AssetsReady` | All boot assets verified on disk. | `prepare_assets` completion |
| `Ready` | VM is up and all services are active. | `mark_ready` |
| `Failed` | Startup aborted due to error. | `main::run` catch block |

**Sources:** [app/arcbox-daemon/src/main.rs:141-158](), [app/arcbox-daemon/src/startup/pipeline.rs:169-174](), [docs/daemon-lifecycle.md:42-56]().

---

## Shutdown & Cleanup

Shutdown is orchestrated by `shutdown::run` and supports both graceful and forced modes [app/arcbox-daemon/src/shutdown.rs:32-56]().

### Graceful Shutdown
Triggered by the first `SIGTERM` or `Ctrl+C`:
1.  **Cancel Context:** Triggers the `CancellationToken` to stop service loops [app/arcbox-daemon/src/shutdown.rs:36-37]().
2.  **Drain Services:** Waits up to 5 seconds for gRPC and Docker API connections to close [app/arcbox-daemon/src/shutdown.rs:38]().
3.  **VM Shutdown:** Calls `runtime.shutdown()`, which sends a vsock RPC to the guest agent and waits for power-off [app/arcbox-daemon/src/shutdown.rs:73-77]().

### Forced Shutdown
Triggered by a second signal or if startup is interrupted:
*   **Action:** Calls `runtime.shutdown_force()`, which kills the VM process immediately to prevent orphaned disk image holders [app/arcbox-daemon/src/shutdown.rs:113-116]().
*   **Startup Interrupt:** If a signal arrives mid-boot, `interrupt_startup` ensures the VM is not orphaned [app/arcbox-daemon/src/shutdown.rs:155-186]().

### Host Cleanup
The daemon reconciles host state during exit:
*   **Docker Integration:** Disables the Docker CLI context via `DockerContextManager` [app/arcbox-daemon/src/shutdown.rs:120-124]().
*   **NFS Mount:** Unmounts the `~/ArcBox` directory [app/arcbox-daemon/src/shutdown.rs:126]().
*   **Socket Cleanup:** Deletes `docker.sock` and `arcbox.sock` [app/arcbox-daemon/src/shutdown.rs:131-139]().

**Sources:** [app/arcbox-daemon/src/shutdown.rs:1-192](), [docs/daemon-lifecycle.md:99-114]().

---

## Shutdown Logic & Entity Mapping

The following sequence diagram maps the shutdown process to the code entities involved in host and VM cleanup.

```mermaid
sequenceDiagram
    participant OS as "Host OS (Signal)"
    participant SD as "shutdown::run"
    participant RT as "arcbox_core::Runtime"
    participant DCM as "DockerContextManager"
    participant FS as "Filesystem"

    OS->>SD: SIGINT / SIGTERM
    SD->>SD: ctx.shutdown.cancel()
    
    rect rgb(240, 240, 240)
    Note over SD, RT: Graceful Path
    SD->>RT: runtime.shutdown()
    RT-->>RT: Send Vsock Shutdown to Guest Agent
    end

    alt Second Signal or Timeout
        OS->>SD: SIGINT (Again)
        SD->>RT: runtime.shutdown_force()
    end

    SD->>DCM: disable() (Remove Docker Context)
    SD->>FS: remove_file(docker.sock)
    SD->>FS: remove_file(arcbox.sock)
    Note over FS: daemon.lock remains (flock auto-releases)
    SD->>OS: exit(0)
```
**Sources:** [app/arcbox-daemon/src/shutdown.rs:32-139](), [app/arcbox-daemon/src/context.rs:21-27](), [docs/daemon-lifecycle.md:116-126]().

---

# Page: abctl: Command-Line Interface

# abctl: Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/e2e-testing.md](.agents/skills/e2e-testing.md)
- [.agents/skills/feature-implementation-workflow.md](.agents/skills/feature-implementation-workflow.md)
- [.agents/skills/local-dev.md](.agents/skills/local-dev.md)
- [.agents/skills/macos-network-debugging.md](.agents/skills/macos-network-debugging.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [app/arcbox-cli/src/commands/docker.rs](app/arcbox-cli/src/commands/docker.rs)
- [app/arcbox-cli/src/commands/internal.rs](app/arcbox-cli/src/commands/internal.rs)
- [app/arcbox-cli/src/commands/logs.rs](app/arcbox-cli/src/commands/logs.rs)
- [app/arcbox-cli/src/commands/mod.rs](app/arcbox-cli/src/commands/mod.rs)
- [app/arcbox-cli/src/commands/setup.rs](app/arcbox-cli/src/commands/setup.rs)
- [app/arcbox-cli/src/commands/symlink.rs](app/arcbox-cli/src/commands/symlink.rs)
- [app/arcbox-cli/src/commands/top.rs](app/arcbox-cli/src/commands/top.rs)
- [app/arcbox-cli/src/commands/uninstall.rs](app/arcbox-cli/src/commands/uninstall.rs)
- [app/arcbox-cli/src/main.rs](app/arcbox-cli/src/main.rs)
- [app/arcbox-daemon/src/self_setup/cli_tools.rs](app/arcbox-daemon/src/self_setup/cli_tools.rs)
- [common/arcbox-logging/src/lib.rs](common/arcbox-logging/src/lib.rs)
- [common/arcbox-logging/src/rotating.rs](common/arcbox-logging/src/rotating.rs)

</details>



The `abctl` (ArcBox Control) utility is the primary user-facing interface for managing the ArcBox runtime. It serves as a gRPC client to the `arcbox-daemon`, a manager for Docker and shell integration, and a tool for diagnostic and maintenance tasks.

## Architecture and Path Resolution

`abctl` is built using `clap` for command-line parsing and `tonic` for gRPC communication with the daemon [app/arcbox-cli/src/commands/mod.rs:73-77](). It utilizes a centralized path resolution strategy to ensure consistency with the daemon's environment.

### HostLayout Resolution
The CLI relies on the `HostLayout` struct to resolve filesystem paths for sockets, logs, and data directories. This prevents path drift between the CLI and the background processes [app/arcbox-cli/src/commands/setup.rs:77-79]().

The gRPC socket path is resolved with the following priority:
1.  The `ARCBOX_GRPC_SOCKET` environment variable [app/arcbox-cli/src/commands/mod.rs:21-23]().
2.  Inferred from `ARCBOX_SOCKET` by looking for `arcbox-grpc.sock` in the same parent directory [app/arcbox-cli/src/commands/mod.rs:25-40]().
3.  The default path defined in `HostLayout` (typically `~/.arcbox/run/arcbox-grpc.sock`) [app/arcbox-cli/src/commands/mod.rs:42-43]().

### Command Execution Flow
The CLI entry point initializes Sentry for error tracking and sets up `tracing-subscriber` for logging [app/arcbox-cli/src/main.rs:15-61](). It then builds a multi-threaded Tokio runtime to execute the selected command [app/arcbox-cli/src/main.rs:63-95]().

**CLI to Daemon Communication Path**

```mermaid
graph TD
    subgraph "User Space (abctl)"
        A["abctl command"] --> B["Cli::parse()"]
        B --> C["commands::execute()"]
        C --> D["resolve_grpc_socket_path()"]
    end

    subgraph "gRPC Transport"
        D --> E["UnixConnector"]
        E --> F["arcbox-grpc.sock"]
    end

    subgraph "arcbox-daemon"
        F --> G["tonic::Server"]
        G --> H["MachineServiceImpl"]
        G --> I["StatsServiceImpl"]
    end
    
    style F stroke-dasharray: 5 5
```
Sources: [app/arcbox-cli/src/main.rs:63-95](), [app/arcbox-cli/src/commands/mod.rs:20-43](), [app/arcbox-cli/src/commands/top.rs:29-39]()

## Subcommand Reference

### Daemon and Log Management
*   **`daemon`**: Manages the daemon lifecycle (start/stop/status). On macOS, this often interacts with `launchd` via `launchctl` [app/arcbox-cli/src/commands/mod.rs:159](), [app/arcbox-cli/src/commands/uninstall.rs:106-111]().
*   **`logs`**: Streams logs from various components: `daemon`, `helper`, `agent`, `dockerd`, or `containerd` [app/arcbox-cli/src/commands/logs.rs:31-43](). It implements `tail_follow` which detects log rotation by monitoring Inode changes [app/arcbox-cli/src/commands/logs.rs:162-170]().
*   **`top`**: A live resource monitor that subscribes to `StatsServiceClient::watch` to display CPU, memory, and I/O metrics for the System VM and its containers [app/arcbox-cli/src/commands/top.rs:39-46]().

### Machine and Sandbox Operations
*   **`machine`**: Manages the primary Linux VM (start, stop, status, ssh) [app/arcbox-cli/src/commands/mod.rs:118]().
*   **`macos`**: Manages macOS guest VMs on Apple Silicon, pulling IPSW-based images from the ArcBox CDN [app/arcbox-cli/src/commands/mod.rs:121-123]().
*   **`sandbox`**: Provides CRUD operations for Firecracker-based microVMs, mapping to the `SandboxService` gRPC definitions [app/arcbox-cli/src/commands/mod.rs:131]().

### Docker and Kubernetes Integration
*   **`docker enable/disable`**: Managed by `DockerContextManager`. `enable()` creates an `arcbox` Docker context pointing to the ArcBox Unix socket and sets it as default [app/arcbox-cli/src/commands/docker.rs:24-34](), [app/arcbox-cli/src/commands/docker.rs:67-72]().
*   **`docker setup`**: Uses `HostToolManager` to download and install pinned versions of `docker`, `buildx`, and `compose` binaries from `assets.lock` into the runtime directory [app/arcbox-cli/src/commands/docker.rs:110-140]().
*   **`kubernetes`**: Manages the native K3s integration within the System VM [app/arcbox-cli/src/commands/mod.rs:138-139]().

### System Setup and Integration
*   **`setup install`**: Automates shell integration. It creates symlinks in `~/.arcbox/bin/`, generates completions for Zsh/Bash/Fish, and injects ArcBox paths into the user's shell profile [app/arcbox-cli/src/commands/setup.rs:114-175]().
*   **`migrate`**: Imports workloads and data from Docker Desktop or OrbStack by generating a `MigrationPlan` [app/arcbox-cli/src/commands/mod.rs:127]().
*   **`doctor`**: Runs diagnostic checks, including hypervisor availability, helper connectivity, and filesystem permissions [app/arcbox-cli/src/commands/mod.rs:169]().

## Docker Context and Shell Integration

ArcBox achieves "drop-in" compatibility by manipulating the host's environment and providing bundled tools.

### Docker Context Management
The `DockerContextManager` modifies the Docker CLI configuration to register ArcBox. The `enable()` command always refreshes the socket path to ensure that upgrades do not leave stale context metadata [app/arcbox-cli/src/commands/internal.rs:157-175]().

### Homebrew and Installer Hooks
Internal commands (`_install`, `_uninstall`, `_internal`) are used by package managers to perform setup tasks. `brew-postflight` performs idempotent setup of data directories and shell integration [app/arcbox-cli/src/commands/internal.rs:50-81](). `brew-uninstall` stops the daemon via `launchctl`, removes the Docker context, and cleans up user-level symlinks [app/arcbox-cli/src/commands/internal.rs:89-141]().

**Entity Mapping: CLI to Runtime Management**

```mermaid
graph LR
    subgraph "Host (abctl)"
        DS["docker setup"]
        HTM["HostToolManager"]
        AL["assets.lock"]
    end

    subgraph "Privileged Space"
        HELPER["arcbox-helper"]
        DCM["DockerContextManager"]
    end

    subgraph "Guest Agent"
        AGENT["arcbox-agent"]
        DOCKERD["dockerd"]
    end

    DS -- "Reads" --> AL
    DS -- "Downloads to bin/" --> HTM
    HTM -- "Symlinks via" --> HELPER
    HELPER -- "Links socket for" --> DCM
    DCM -- "Proxies to" --> AGENT
    AGENT -- "Manages" --> DOCKERD

    style AL stroke-width:2px
    style HELPER stroke-width:2px
```
Sources: [app/arcbox-cli/src/commands/docker.rs:116-126](), [app/arcbox-cli/src/commands/internal.rs:125-134](), [app/arcbox-daemon/src/self_setup/cli_tools.rs:72-109]()

## Key Implementation Details

### Progress Reporting
For long-running operations like `docker setup`, the CLI supports NDJSON (Newline Delimited JSON) output via the `OutputFormat::Json` flag. The `SetupProgress` struct tracks download percentages and phases [app/arcbox-cli/src/commands/docker.rs:79-103]().

### Symlink Management
The CLI manages two types of symlinks:
1.  **User-space**: `~/.arcbox/bin/abctl` pointing to the current executable [app/arcbox-cli/src/commands/setup.rs:128-133]().
2.  **System-wide**: `/usr/local/bin/docker` created by the daemon via `arcbox-helper`. The daemon's `CliTools` task uses `is_arcbox_owned` to verify that it only replaces symlinks it created, avoiding conflicts with other Docker installations [app/arcbox-daemon/src/self_setup/cli_tools.rs:38-52](), [app/arcbox-daemon/src/self_setup/cli_tools.rs:82-100]().

Sources:
- `app/arcbox-cli/src/main.rs`
- `app/arcbox-cli/src/commands/mod.rs`
- `app/arcbox-cli/src/commands/setup.rs`
- `app/arcbox-cli/src/commands/docker.rs`
- `app/arcbox-cli/src/commands/logs.rs`
- `app/arcbox-cli/src/commands/top.rs`
- `app/arcbox-cli/src/commands/internal.rs`
- `app/arcbox-cli/src/commands/uninstall.rs`
- `app/arcbox-daemon/src/self_setup/cli_tools.rs`
- `common/arcbox-logging/src/lib.rs`

---

# Page: arcbox-helper: Privileged Operations

# arcbox-helper: Privileged Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-cli/src/commands/doctor.rs](app/arcbox-cli/src/commands/doctor.rs)
- [app/arcbox-core/src/route_reconciler.rs](app/arcbox-core/src/route_reconciler.rs)
- [app/arcbox-daemon/src/nfs_mount.rs](app/arcbox-daemon/src/nfs_mount.rs)
- [app/arcbox-daemon/src/self_setup.rs](app/arcbox-daemon/src/self_setup.rs)
- [app/arcbox-daemon/src/self_setup/hosts_alias.rs](app/arcbox-daemon/src/self_setup/hosts_alias.rs)
- [app/arcbox-helper/Cargo.toml](app/arcbox-helper/Cargo.toml)
- [app/arcbox-helper/src/client.rs](app/arcbox-helper/src/client.rs)
- [app/arcbox-helper/src/error.rs](app/arcbox-helper/src/error.rs)
- [app/arcbox-helper/src/lib.rs](app/arcbox-helper/src/lib.rs)
- [app/arcbox-helper/src/main.rs](app/arcbox-helper/src/main.rs)
- [app/arcbox-helper/src/server.rs](app/arcbox-helper/src/server.rs)
- [app/arcbox-helper/src/server/handler.rs](app/arcbox-helper/src/server/handler.rs)
- [app/arcbox-helper/src/server/mutations/cli.rs](app/arcbox-helper/src/server/mutations/cli.rs)
- [app/arcbox-helper/src/server/mutations/dns.rs](app/arcbox-helper/src/server/mutations/dns.rs)
- [app/arcbox-helper/src/server/mutations/hosts.rs](app/arcbox-helper/src/server/mutations/hosts.rs)
- [app/arcbox-helper/src/server/mutations/route.rs](app/arcbox-helper/src/server/mutations/route.rs)
- [app/arcbox-helper/src/server/mutations/socket.rs](app/arcbox-helper/src/server/mutations/socket.rs)
- [app/arcbox-helper/src/server/peer_auth.rs](app/arcbox-helper/src/server/peer_auth.rs)
- [app/arcbox-helper/src/validate/bridge_iface.rs](app/arcbox-helper/src/validate/bridge_iface.rs)
- [app/arcbox-helper/src/validate/cli_name.rs](app/arcbox-helper/src/validate/cli_name.rs)
- [app/arcbox-helper/src/validate/cli_target.rs](app/arcbox-helper/src/validate/cli_target.rs)
- [app/arcbox-helper/src/validate/dns_port.rs](app/arcbox-helper/src/validate/dns_port.rs)
- [app/arcbox-helper/src/validate/domain.rs](app/arcbox-helper/src/validate/domain.rs)
- [app/arcbox-helper/src/validate/mod.rs](app/arcbox-helper/src/validate/mod.rs)
- [app/arcbox-helper/src/validate/socket_target.rs](app/arcbox-helper/src/validate/socket_target.rs)
- [app/arcbox-helper/src/validate/subnet.rs](app/arcbox-helper/src/validate/subnet.rs)
- [app/arcbox-helper/tests/common/mod.rs](app/arcbox-helper/tests/common/mod.rs)
- [app/arcbox-helper/tests/connection_test.rs](app/arcbox-helper/tests/connection_test.rs)
- [app/arcbox-helper/tests/socket_test.rs](app/arcbox-helper/tests/socket_test.rs)
- [bundle/com.arcboxlabs.desktop.helper.plist](bundle/com.arcboxlabs.desktop.helper.plist)
- [common/arcbox-constants/src/helper.rs](common/arcbox-constants/src/helper.rs)
- [common/arcbox-constants/src/lib.rs](common/arcbox-constants/src/lib.rs)
- [common/arcbox-constants/src/paths.rs](common/arcbox-constants/src/paths.rs)
- [docs/data-directories.md](docs/data-directories.md)
- [docs/helper.md](docs/helper.md)

</details>



The `arcbox-helper` is a privileged daemon that executes root-level mutations on the macOS host. Because the main `arcbox-daemon` runs as a standard user to minimize the attack surface, it delegates operations requiring `root` privileges—such as modifying routing tables, managing `/etc/resolver` files, managing `/etc/hosts` aliases, and creating symlinks in `/usr/local/bin`—to this helper via a secure RPC interface.

### Architecture & Lifecycle

The helper is designed as a transient, on-demand service managed by `launchd`. It uses socket activation to remain dormant until a client initiates a connection.

*   **Socket Activation**: `launchd` creates the Unix domain socket at `/var/run/arcbox-helper.sock` [common/arcbox-constants/src/paths.rs:46]() with `SockPathMode` 438 (0o666) [bundle/com.arcboxlabs.desktop.helper.plist:12-21]().
*   **Idle Exit**: To conserve system resources, the helper can be started with the `--idle-exit` flag [app/arcbox-helper/src/main.rs:26](). It shuts down after a period of inactivity (30 seconds) if no active connections remain [app/arcbox-helper/src/server.rs:23-26]().
*   **Privileged Logging**: Logs are written to `/var/log/arcbox/helper.log` [app/arcbox-helper/src/main.rs:38-42]().
*   **Independent Versioning**: The helper maintains its own version (currently `1.0.2`) independent of the workspace version to avoid unnecessary admin password prompts during routine updates [app/arcbox-helper/Cargo.toml:9](), [docs/helper.md:9-17]().

#### Helper Process Lifecycle
"The diagram below illustrates the interaction between launchd, the helper, and the daemon."

```mermaid
sequenceDiagram
    participant D as arcbox-daemon (User)
    participant L as launchd (Root)
    participant H as arcbox-helper (Root)

    Note over L: Listens on /var/run/arcbox-helper.sock
    D->>L: Connect to socket
    L->>H: spawn(arcbox-helper --idle-exit)
    L->>H: Pass socket FD
    H->>H: peer_auth::verify()
    H-->>D: Accept RPC Connection
    D->>H: HelperService::route_add(...)
    H->>H: Perform Mutation
    H-->>D: Result<Ok, HelperError>
    Note over D,H: Connection Closes
    H->>H: idle_watchdog (30s)
    H->>H: Process Exit
```
**Sources:** [app/arcbox-helper/src/main.rs:10-51](), [app/arcbox-helper/src/server.rs:55-72](), [bundle/com.arcboxlabs.desktop.helper.plist:1-23](), [docs/helper.md:56-60]()

---

### RPC Interface (`tarpc`)

The helper communicates using the `tarpc` framework over a Unix socket. The service definition `HelperService` defines the privileged contract [app/arcbox-helper/src/lib.rs:55-105]().

| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `route_add` | Adds host route for container subnet | Uses `arcbox-route` crate [app/arcbox-helper/src/lib.rs:59]() |
| `dns_install` | Creates `/etc/resolver/` file | Writes marker `# managed by arcbox-helper` [docs/helper.md:83]() |
| `socket_link` | Symlinks Docker socket to host path | Links `/var/run/docker.sock` to user data dir [app/arcbox-helper/src/server/mutations/socket.rs:13-18]() |
| `cli_link` | Symlinks Docker tools to `/usr/local/bin` | Validates target is within ArcBox bundle [app/arcbox-helper/src/server/mutations/cli.rs:11-15]() |
| `hosts_alias_install` | Appends `127.0.0.1 ArcBox` to `/etc/hosts` | Facilitates Finder NFS mount source naming [app/arcbox-helper/src/lib.rs:94-98]() |
| `version` | Returns independent helper version | Checked by clients for wire compatibility [app/arcbox-helper/src/lib.rs:87-92]() |

**Sources:** [app/arcbox-helper/src/lib.rs:55-105](), [app/arcbox-helper/src/server/handler.rs:1-20](), [docs/helper.md:78-85]()

---

### Security & Peer Authentication

Because the helper runs as `root`, it implements strict "defense-in-depth" measures.

#### Peer Verification
Release builds reject any connection whose peer is not an ArcBox-signed binary. The helper retrieves the peer's audit token via `LOCAL_PEERTOKEN` (falling back to `LOCAL_PEERPID`) [app/arcbox-helper/src/server/peer_auth.rs:56-79](). It uses `SecCodeCheckValidity` to ensure the peer matches the ArcBox Team ID (`422ACSY6Y5`) and an allowed identifier (e.g., `com.arcboxlabs.desktop.daemon`) [app/arcbox-helper/src/server/peer_auth.rs:26-37](), [app/arcbox-helper/src/server/peer_auth.rs:188-202]().

#### Input Validation & Ownership Rules
The helper enforces strict mutation rules to prevent arbitrary file writes:
*   **Symlinks**: `prepare_symlink_slot` and `is_arcbox_owned` ensure the helper only replaces symlinks it owns [common/arcbox-constants/src/paths.rs:183-190](). Targets must be under `/Applications/` or `/Users/` and contain `.app/Contents/MacOS/xbin/` [docs/helper.md:81-88]().
*   **Docker Socket**: The helper only replaces `/var/run/docker.sock` if it points to a valid `SocketTarget` (e.g., `~/.arcbox/run/docker.sock`) [app/arcbox-helper/src/server/mutations/socket.rs:25-34]().
*   **DNS/Hosts**: Refuses to overwrite foreign resolvers; only modifies lines/files carrying the `# managed by arcbox-helper` marker [docs/helper.md:83-84]().

**Sources:** [app/arcbox-helper/src/server/peer_auth.rs:1-95](), [app/arcbox-helper/src/server/mutations/socket.rs:50-54](), [docs/helper.md:54-89]()

---

### Privileged Mutations

#### 1. Routing Management
The helper modifies the host routing table to enable L3 direct routing to containers. The daemon (`arcbox-core`) decides the `RouteMode` (Preferred `/12` or Split `/13` fallback for VPN compatibility) and sends the command to the helper [app/arcbox-core/src/route_reconciler.rs:74-81](), [app/arcbox-core/src/route_reconciler.rs:199-205]().

#### 2. DNS Resolver Integration
The helper manages `/etc/resolver/arcbox.local`. This allows macOS to resolve internal VM services without changing global DNS settings [app/arcbox-cli/src/commands/doctor.rs:156-170]().

#### 3. CLI Tool Integration
To provide a seamless experience, the helper links Docker CLI tools (e.g., `docker`, `docker-compose`) from the ArcBox app bundle into `/usr/local/bin` [common/arcbox-constants/src/paths.rs:147-152]().

#### Code Entity Mapping
"This diagram maps the RPC service to internal mutation modules and validation logic."

```mermaid
graph TD
    subgraph "arcbox-helper (Service)"
        [HelperServiceClient] -- "tarpc" --> [HelperService_Trait]
        [HelperService_Trait] -- "impl" --> [Handler]
    end

    subgraph "Internal Mutations"
        [Handler] -- "calls" --> [socket_link_mod]
        [Handler] -- "calls" --> [cli_link_mod]
        [Handler] -- "calls" --> [route_mod]
    end

    subgraph "Validation & Logic"
        [socket_link_mod] -- "uses" --> [SocketTarget_Validator]
        [cli_link_mod] -- "uses" --> [is_arcbox_owned_Check]
        [route_mod] -- "uses" --> [arcbox_route_Crate]
    end

    subgraph "Host System"
        [SocketTarget_Validator] -- "mutates" --> [var_run_docker_sock]
        [is_arcbox_owned_Check] -- "mutates" --> [usr_local_bin_symlinks]
        [arcbox_route_Crate] -- "ioctl" --> [macOS_Routing_Table]
    end
```
**Sources:** [app/arcbox-helper/src/lib.rs:55-105](), [app/arcbox-helper/src/server/handler.rs:1-20](), [app/arcbox-helper/src/server/mutations/socket.rs:15-23](), [common/arcbox-constants/src/paths.rs:183-190]()

---

### Installation and Diagnostics

#### Installation via `abctl _install`
The helper is installed using `abctl _install` (or via the Desktop app setup). This process:
1.  Copies the binary to `/usr/local/libexec/arcbox-helper` [common/arcbox-constants/src/paths.rs:42]().
2.  Installs the `launchd` plist to `/Library/LaunchDaemons/` [common/arcbox-constants/src/paths.rs:44]().
3.  Ensures correct ownership and loads the service.

#### Health Checks
`abctl doctor` verifies helper health by performing a version probe. This check uses a non-mutating path that does not require the same compatibility strictness as actual mutations [app/arcbox-cli/src/commands/doctor.rs:203-210](), [docs/helper.md:99-101]().

**Sources:** [app/arcbox-cli/src/commands/doctor.rs:203-210](), [common/arcbox-constants/src/paths.rs:40-49](), [docs/helper.md:47-53]()

---

# Page: Virtualization Layer

# Virtualization Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guest/arcbox-agent/src/agent/linux/btrfs.rs](guest/arcbox-agent/src/agent/linux/btrfs.rs)
- [virt/arcbox-hv/Cargo.toml](virt/arcbox-hv/Cargo.toml)
- [virt/arcbox-hv/src/error.rs](virt/arcbox-hv/src/error.rs)
- [virt/arcbox-hv/src/exit.rs](virt/arcbox-hv/src/exit.rs)
- [virt/arcbox-hv/src/ffi.rs](virt/arcbox-hv/src/ffi.rs)
- [virt/arcbox-hv/src/gic.rs](virt/arcbox-hv/src/gic.rs)
- [virt/arcbox-hv/src/lib.rs](virt/arcbox-hv/src/lib.rs)
- [virt/arcbox-hv/src/memory.rs](virt/arcbox-hv/src/memory.rs)
- [virt/arcbox-hv/src/vcpu.rs](virt/arcbox-hv/src/vcpu.rs)
- [virt/arcbox-hv/src/vm.rs](virt/arcbox-hv/src/vm.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs](virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs](virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs](virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs)
- [virt/arcbox-vmm/src/vmm/mod.rs](virt/arcbox-vmm/src/vmm/mod.rs)
- [virt/arcbox-vz/AGENTS.md](virt/arcbox-vz/AGENTS.md)
- [virt/arcbox-vz/examples/macos_install.rs](virt/arcbox-vz/examples/macos_install.rs)
- [virt/arcbox-vz/examples/macos_latest_url.rs](virt/arcbox-vz/examples/macos_latest_url.rs)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Errors.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Errors.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Exports.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Exports.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Installer.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Installer.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Lifecycle.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Lifecycle.swift)
- [virt/arcbox-vz/src/configuration/mac.rs](virt/arcbox-vz/src/configuration/mac.rs)
- [virt/arcbox-vz/src/configuration/vm_config.rs](virt/arcbox-vz/src/configuration/vm_config.rs)
- [virt/arcbox-vz/src/restore.rs](virt/arcbox-vz/src/restore.rs)
- [virt/arcbox-vz/src/shim_ffi.rs](virt/arcbox-vz/src/shim_ffi.rs)
- [virt/arcbox-vz/src/vm.rs](virt/arcbox-vz/src/vm.rs)

</details>



The ArcBox Virtualization Layer is a multi-platform stack responsible for the lifecycle, execution, and hardware emulation of virtual machines. It abstracts the underlying host hypervisor (Apple's **Virtualization.framework** or **Hypervisor.framework** on macOS and **KVM** on Linux) into a unified interface.

The stack is divided into three primary functional areas:
1.  **Low-Level Bindings**: `arcbox-vz` (Swift/Rust hybrid for Virtualization.framework) [virt/arcbox-vz/src/lib.rs:1-10]() and `arcbox-hv` (Direct Hypervisor.framework bindings) [virt/arcbox-hv/src/lib.rs:1-6]().
2.  **`arcbox-vmm`**: The high-level orchestrator that manages VM state, device attachment, and platform-specific initialization [virt/arcbox-vmm/src/vmm/mod.rs:3-8]().
3.  **VirtIO Emulation**: A collection of emulated devices (Block, Net, FS, Console) following the VirtIO specification, integrated into the VMM [virt/arcbox-vmm/src/vmm/mod.rs:75-80]().

### System Architecture & Code Entities

The following diagram maps the virtualization concepts to their corresponding implementations in the codebase.

**Virtualization Entity Mapping**
```mermaid
graph TD
    subgraph "arcbox-vmm (Orchestration)"
        VMM["Vmm [virt/arcbox-vmm/src/vmm/mod.rs]"]
        DevMgr["DeviceManager [virt/arcbox-vmm/src/device.rs]"]
    end

    subgraph "arcbox-vz (macOS Managed)"
        VZVM["VirtualMachine [virt/arcbox-vz/src/vm.rs]"]
        VZConfig["VirtualMachineConfiguration [virt/arcbox-vz/src/configuration/vm_config.rs]"]
        Shim["ArcBoxVZShim [virt/arcbox-vz/src/shim_ffi.rs]"]
    end

    subgraph "arcbox-hv (macOS Custom)"
        HVVM["HvVm [virt/arcbox-hv/src/vm.rs]"]
        HVVcpu["HvVcpu [virt/arcbox-hv/src/vcpu.rs]"]
        GIC["Gic [virt/arcbox-hv/src/gic.rs]"]
    end

    VMM -->|Uses| VZVM
    VMM -->|Uses| HVVM
    VZVM -->|Calls| Shim
    HVVM -->|Manages| HVVcpu
    VMM -->|Attaches| DevMgr
```
**Sources:** [virt/arcbox-vmm/src/vmm/mod.rs:63-90](), [virt/arcbox-vz/src/vm.rs:65-68](), [virt/arcbox-hv/src/lib.rs:21-24]()

---

### Hypervisor Abstraction

ArcBox supports two distinct execution modes on macOS and a standard KVM path on Linux.

*   **macOS Managed (`arcbox-vz`)**: Wraps Apple's `Virtualization.framework` using a Swift shim (`ArcBoxVZShim`) to handle complex ObjC/Swift lifecycles safely from Rust [virt/arcbox-vz/src/shim_ffi.rs:1-9](). It provides high-level abstractions for `VZVirtualMachine` [virt/arcbox-vz/src/vm.rs:65-68]() and configuration [virt/arcbox-vz/src/configuration/vm_config.rs:19-29]().
*   **macOS Custom (`arcbox-hv`)**: Provides direct `Hypervisor.framework` bindings for ARM64 [virt/arcbox-hv/src/lib.rs:1-7](). This allows ArcBox to implement a custom VMM loop with manual vCPU execution [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:162-170]() and GICv3 interrupt injection [virt/arcbox-hv/src/gic.rs:12-15]().
*   **Linux (KVM)**: Uses the standard KVM interface for manual VM construction, implemented in the VMM's Linux backend [virt/arcbox-vmm/src/vmm/mod.rs:28-29]().

For details, see [Hypervisor Abstraction (arcbox-vz & arcbox-hv)](#3.1).

---

### Virtual Machine Monitor (VMM)

The `Vmm` struct manages the complete lifecycle of a virtual machine, including vCPUs, memory, and devices [virt/arcbox-vmm/src/vmm/mod.rs:40-43](). It supports platform-specific initialization paths:
*   **`darwin`**: Managed execution via `arcbox-vz` [virt/arcbox-vmm/src/vmm/mod.rs:24-25]().
*   **`darwin_hv`**: Custom execution using `Hypervisor.framework` [virt/arcbox-vmm/src/vmm/mod.rs:26-27]().
*   **`linux`**: KVM-based execution [virt/arcbox-vmm/src/vmm/mod.rs:28-29]().

The VMM coordinates device discovery via FDT (Flattened Device Tree) for manual backends [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:129-139]() and dispatches MMIO traps to the `DeviceManager` [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:6-7]().

For details, see [Virtual Machine Monitor (arcbox-vmm)](#3.2).

---

### VirtIO Devices & VirtioFS

ArcBox utilizes VirtIO for high-performance I/O. On macOS Managed mode, these are provided by the framework [virt/arcbox-vz/src/configuration/vm_config.rs:3-7](). In custom modes, ArcBox provides its own emulations.

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Storage** | `StorageDeviceConfiguration` | Disk image attachments (Raw/IPSW) [virt/arcbox-vz/src/configuration/vm_config.rs:119-123](). |
| **Network** | `NetworkDeviceConfiguration` | NAT or FileHandle (socketpair) attachments [virt/arcbox-vz/src/shim_ffi.rs:77-87](). |
| **File System** | `VirtioFileSystemDeviceConfiguration` | VirtioFS shares for host directories and Rosetta [virt/arcbox-vz/src/configuration/vm_config.rs:161-167](). |
| **Balloon** | `MemoryBalloonDeviceConfiguration` | Dynamic memory reclamation [virt/arcbox-vz/src/configuration/vm_config.rs:175-181](). |

**HVC Fast-Path Block I/O**
In the custom `darwin_hv` path, ArcBox implements a vendor-specific HVC (Hypervisor Call) mechanism to bypass VirtIO queue overhead for block I/O.

```mermaid
sequenceDiagram
    participant G as Guest Driver
    participant V as Vmm [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs]
    participant H as HvcBlk [virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs]
    participant F as Host Filesystem

    G->>V: HVC ARCBOX_HVC_BLK_READ
    V->>H: handle_hvc_blk_io(is_write: false)
    H->>H: Translate GPA to Host Pointer
    H->>F: libc::pread(raw_fd, host_ptr, ...)
    F-->>H: Bytes Read
    H-->>V: Return bytes in X0
    V-->>G: Resume Guest
```
**Sources:** [virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs:13-39](), [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:14-17]()

For details, see [VirtIO Devices & VirtioFS](#3.3).

---

### Memory Management & Ballooning

ArcBox uses `MemoryBalloonDevice` to dynamically adjust guest memory [virt/arcbox-vz/src/device/mod.rs](). The agent inside the guest manages Btrfs subvolumes for persistent data (`@docker`, `@containerd`, etc.) on the primary data volume [guest/arcbox-agent/src/agent/linux/btrfs.rs:3-7](). It performs safety checks to ensure the block device size matches the filesystem to prevent corruption during engine switches [guest/arcbox-agent/src/agent/linux/btrfs.rs:71-85]().

**Sources:**
* `virt/arcbox-vmm/src/vmm/mod.rs`
* `virt/arcbox-vz/src/vm.rs`
* `virt/arcbox-hv/src/lib.rs`
* `virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs`
* `virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs`
* `guest/arcbox-agent/src/agent/linux/btrfs.rs`

---

# Page: Hypervisor Abstraction (arcbox-vz & arcbox-hv)

# Hypervisor Abstraction (arcbox-vz & arcbox-hv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [virt/arcbox-hv/Cargo.toml](virt/arcbox-hv/Cargo.toml)
- [virt/arcbox-hv/src/error.rs](virt/arcbox-hv/src/error.rs)
- [virt/arcbox-hv/src/exit.rs](virt/arcbox-hv/src/exit.rs)
- [virt/arcbox-hv/src/ffi.rs](virt/arcbox-hv/src/ffi.rs)
- [virt/arcbox-hv/src/gic.rs](virt/arcbox-hv/src/gic.rs)
- [virt/arcbox-hv/src/lib.rs](virt/arcbox-hv/src/lib.rs)
- [virt/arcbox-hv/src/memory.rs](virt/arcbox-hv/src/memory.rs)
- [virt/arcbox-hv/src/vcpu.rs](virt/arcbox-hv/src/vcpu.rs)
- [virt/arcbox-hv/src/vm.rs](virt/arcbox-hv/src/vm.rs)
- [virt/arcbox-hypervisor/src/config.rs](virt/arcbox-hypervisor/src/config.rs)
- [virt/arcbox-hypervisor/src/darwin/hypervisor.rs](virt/arcbox-hypervisor/src/darwin/hypervisor.rs)
- [virt/arcbox-hypervisor/src/darwin/vcpu.rs](virt/arcbox-hypervisor/src/darwin/vcpu.rs)
- [virt/arcbox-hypervisor/src/darwin/vm/drop.rs](virt/arcbox-hypervisor/src/darwin/vm/drop.rs)
- [virt/arcbox-hypervisor/src/darwin/vm/mod.rs](virt/arcbox-hypervisor/src/darwin/vm/mod.rs)
- [virt/arcbox-hypervisor/src/darwin/vm/tests.rs](virt/arcbox-hypervisor/src/darwin/vm/tests.rs)
- [virt/arcbox-hypervisor/src/darwin/vm/virtual_machine.rs](virt/arcbox-hypervisor/src/darwin/vm/virtual_machine.rs)
- [virt/arcbox-hypervisor/src/lib.rs](virt/arcbox-hypervisor/src/lib.rs)
- [virt/arcbox-hypervisor/src/linux/hypervisor.rs](virt/arcbox-hypervisor/src/linux/hypervisor.rs)
- [virt/arcbox-hypervisor/src/types.rs](virt/arcbox-hypervisor/src/types.rs)
- [virt/arcbox-vz/AGENTS.md](virt/arcbox-vz/AGENTS.md)
- [virt/arcbox-vz/Cargo.toml](virt/arcbox-vz/Cargo.toml)
- [virt/arcbox-vz/examples/macos_install.rs](virt/arcbox-vz/examples/macos_install.rs)
- [virt/arcbox-vz/examples/macos_latest_url.rs](virt/arcbox-vz/examples/macos_latest_url.rs)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Config.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Config.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Devices.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Devices.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Errors.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Errors.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Exports.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Exports.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Installer.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Installer.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Lifecycle.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Lifecycle.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/MacIdentity.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/MacIdentity.swift)
- [virt/arcbox-vz/src/configuration/boot_loader.rs](virt/arcbox-vz/src/configuration/boot_loader.rs)
- [virt/arcbox-vz/src/configuration/mac.rs](virt/arcbox-vz/src/configuration/mac.rs)
- [virt/arcbox-vz/src/configuration/platform.rs](virt/arcbox-vz/src/configuration/platform.rs)
- [virt/arcbox-vz/src/configuration/vm_config.rs](virt/arcbox-vz/src/configuration/vm_config.rs)
- [virt/arcbox-vz/src/device/balloon.rs](virt/arcbox-vz/src/device/balloon.rs)
- [virt/arcbox-vz/src/device/entropy.rs](virt/arcbox-vz/src/device/entropy.rs)
- [virt/arcbox-vz/src/device/filesystem.rs](virt/arcbox-vz/src/device/filesystem.rs)
- [virt/arcbox-vz/src/device/graphics.rs](virt/arcbox-vz/src/device/graphics.rs)
- [virt/arcbox-vz/src/device/serial.rs](virt/arcbox-vz/src/device/serial.rs)
- [virt/arcbox-vz/src/device/socket.rs](virt/arcbox-vz/src/device/socket.rs)
- [virt/arcbox-vz/src/device/storage.rs](virt/arcbox-vz/src/device/storage.rs)
- [virt/arcbox-vz/src/restore.rs](virt/arcbox-vz/src/restore.rs)
- [virt/arcbox-vz/src/shim_ffi.rs](virt/arcbox-vz/src/shim_ffi.rs)
- [virt/arcbox-vz/src/vm.rs](virt/arcbox-vz/src/vm.rs)

</details>



ArcBox provides a unified abstraction layer over macOS virtualization technologies. It primarily utilizes **Virtualization.framework** (via `arcbox-vz`) for managed VM execution and **Hypervisor.framework** (via `arcbox-hv`) for low-level, custom VMM operations.

## Overview of Abstraction Layers

The virtualization stack is split into two primary crates that wrap Apple's proprietary C/Objective-C APIs into safe Rust interfaces.

| Crate | Underlying API | Purpose |
| :--- | :--- | :--- |
| `arcbox-vz` | `Virtualization.framework` | High-level, managed VMs. Handles VirtIO device emulation, Rosetta, and bootloading. |
| `arcbox-hv` | `Hypervisor.framework` | Low-level vCPU/Memory/GIC management. Used for custom VMM paths and fine-grained control. |

The `arcbox-vz` crate uses a Swift-based shim (`ArcBoxVZShim`) to bridge the Rust FFI to the Objective-C `Virtualization.framework` [virt/arcbox-vz/src/shim_ffi.rs:1-18]().

### Code Entity Mapping: Hypervisor Traits

The following diagram shows how the natural language concept of a "Virtual Machine" maps to specific code entities across the crates, focusing on the managed `arcbox-vz` implementation.

**VM Abstraction Hierarchy**
```mermaid
graph TD
    subgraph "arcbox-vz (Managed Layer)"
        VZVM["struct VirtualMachine"]
        VZConfig["struct VirtualMachineConfiguration"]
        VZState["enum VirtualMachineState"]
    end

    subgraph "Swift Shim (ArcBoxVZShim)"
        ABXVMBox["class ABXVMBox"]
        abx_vm_new["func abx_vm_new"]
        abx_vm_start["func abx_vm_start"]
    end

    VZVM -->|"wraps handle"| ABXVMBox
    VZConfig -->|"calls"| abx_vm_new
    VZVM -->|"calls"| abx_vm_start
    VZVM -->|"reports"| VZState
```
Sources: [virt/arcbox-vz/src/vm.rs:16-68](), [virt/arcbox-vz/src/configuration/vm_config.rs:19-29](), [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Lifecycle.swift:19-27]().

---

## Managed Execution: arcbox-vz

`arcbox-vz` provides Rust bindings for `Virtualization.framework`. It is the default path for the primary ArcBox VM (Darwin-on-Apple-Silicon) and macOS guest support.

### Virtual Machine Configuration
The `VirtualMachineConfiguration` struct acts as a builder for the VM environment [virt/arcbox-vz/src/configuration/vm_config.rs:35-52](). It manages several device categories:

*   **Bootloaders**: Supports `abx_bootloader_linux_new` for Linux kernels and `abx_bootloader_macos_new` for macOS guests [virt/arcbox-vz/src/shim_ffi.rs:61-64]().
*   **Platforms**: Configures `GenericPlatform` (with optional nested virtualization support) or `MacPlatform` for macOS guests [virt/arcbox-vz/src/shim_ffi.rs:67-70]().
*   **Resource Limits**: Sets CPU count and memory size, validated against host capabilities via `abx_vz_max_cpu_count` and `abx_vz_max_memory_size` [virt/arcbox-vz/src/shim_ffi.rs:43-55]().

### Device Management
Devices are instantiated and then attached to the configuration using `abx_config_set_devices` [virt/arcbox-vz/src/shim_ffi.rs:129-134]().
*   **VirtioFS**: Configured via `VirtioFileSystemDeviceConfiguration`. It supports sharing host directories (`SharedDirectory`) or the Rosetta runtime [virt/arcbox-vz/src/device/filesystem.rs:190-219]().
*   **Storage**: `StorageDeviceConfiguration` wraps `VZVirtioBlockDeviceConfiguration` with `.fsync` synchronization mode to balance performance and power-loss safety [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Devices.swift:8-32]().
*   **Networking**: Supports NAT (`networkNATNew`) or direct file descriptor passing (`networkFileHandleNew`) for custom datapaths [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Devices.swift:58-76]().
*   **Memory Ballooning**: Managed via `MemoryBalloonDeviceConfiguration` to allow the host to reclaim memory dynamically [virt/arcbox-vz/src/shim_ffi.rs:91]().

### macOS Guest Support
ArcBox supports running macOS inside macOS using specialized identity and storage types:
*   **MacHardwareModel**: Reconstructed from restore images (IPSW) or persisted data [virt/arcbox-vz/src/configuration/mac.rs:47-71]().
*   **MacMachineIdentifier**: Provides a unique identity for the guest [virt/arcbox-vz/src/configuration/mac.rs:119-133]().
*   **MacAuxiliaryStorage**: Backing file for NVRAM-equivalent data [virt/arcbox-vz/src/configuration/mac.rs:179-198]().

Sources: [virt/arcbox-vz/src/configuration/vm_config.rs:1-181](), [virt/arcbox-vz/src/device/filesystem.rs:1-219](), [virt/arcbox-vz/src/configuration/mac.rs:1-198]().

---

## Low-Level Bindings: arcbox-hv

`arcbox-hv` provides safe wrappers around `Hypervisor.framework` (ARM64). This is used when ArcBox requires direct control over the vCPU run loop or custom MMIO dispatch.

### vCPU Management
The `HvVcpu` struct manages individual vCPUs. 
*   **`run()`**: Executes the vCPU and returns a `VcpuExit` enum, which includes `MmioInfo` for memory-mapped I/O handling [virt/arcbox-hv/src/vcpu.rs:61-73]().
*   **Register Access**: Provides `get_reg`/`set_reg` for general-purpose registers (X0-X30, PC, SP) and `get_sys_reg`/`set_sys_reg` for system registers (e.g., `TTBR0_EL1`, `SCTLR_EL1`) [virt/arcbox-hv/src/lib.rs:30-50]().

### Interrupt Controller (GICv3)
For macOS 15+, `arcbox-hv` supports hardware-accelerated GICv3 emulation.
*   **`Gic`**: Manages the interrupt controller configuration, including distributor and redistributor base addresses [virt/arcbox-hv/src/gic.rs:21-25]().
*   **State Management**: Supports `save_state` and `restore_state` for snapshot operations [virt/arcbox-hv/src/gic.rs:110-133]().

**vCPU Exit and Register Flow**
```mermaid
graph LR
    subgraph "Guest Context"
        GPR["General Purpose Regs (X0..X30)"]
        SYS["System Regs (ELR_EL1, etc)"]
    end

    subgraph "arcbox-hv (HvVcpu)"
        RUN["fn run()"]
        GET["fn get_reg()"]
        SET["fn set_reg()"]
    end

    RUN --"Exit"--> EXIT["VcpuExit::Mmio"]
    EXIT --"Dispatch"--> VMM["DeviceManager"]
    VMM --"Update State"--> SET
    GET --"Read State"--> VMM
```
Sources: [virt/arcbox-hv/src/vcpu.rs:61-101](), [virt/arcbox-hv/src/lib.rs:26-50](), [virt/arcbox-hv/src/exit.rs:10-20]().

---

## Lifecycle and Snapshots

### Lifecycle State Machine
The `VirtualMachineState` enum tracks the VM from `Stopped` to `Running`, including transitional states like `Starting`, `Pausing`, and `Restoring` [virt/arcbox-vz/src/vm.rs:16-37](). Lifecycle operations are asynchronous and use a `state_trampoline` to bridge the Swift completion handlers back to Rust `oneshot` channels [virt/arcbox-vz/src/vm.rs:77-90]().

### macOS Restore and Installation
`MacOSRestoreImage` handles IPSW metadata and requirements [virt/arcbox-vz/src/restore.rs:54-71]().
*   **Requirements**: Extracts minimum CPU and memory requirements from the IPSW [virt/arcbox-vz/src/restore.rs:116-146]().
*   **Installation**: `MacOSInstaller` drives the installation of macOS onto a virtual disk, reporting progress via a callback [virt/arcbox-vz/src/restore.rs:178-185]().

### Memory Defaults
ArcBox calculates default memory sizes based on host physical RAM. It typically rounds down to a 1 MiB boundary to satisfy hypervisor alignment requirements [virt/arcbox-hypervisor/src/types.rs:148-162]().

Sources: [virt/arcbox-vz/src/vm.rs:13-155](), [virt/arcbox-vz/src/restore.rs:1-185](), [virt/arcbox-hypervisor/src/types.rs:141-185]().

---

# Page: Virtual Machine Monitor (arcbox-vmm)

# Virtual Machine Monitor (arcbox-vmm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-core/src/vm/tests.rs](app/arcbox-core/src/vm/tests.rs)
- [app/arcbox-core/src/vm/types.rs](app/arcbox-core/src/vm/types.rs)
- [common/splicetcp/src/classifier.rs](common/splicetcp/src/classifier.rs)
- [guest/arcbox-agent/src/agent/linux/btrfs.rs](guest/arcbox-agent/src/agent/linux/btrfs.rs)
- [virt/arcbox-net-inject/src/lib.rs](virt/arcbox-net-inject/src/lib.rs)
- [virt/arcbox-net-inject/src/queue.rs](virt/arcbox-net-inject/src/queue.rs)
- [virt/arcbox-net/src/darwin/datapath_loop/fd.rs](virt/arcbox-net/src/darwin/datapath_loop/fd.rs)
- [virt/arcbox-vmm/examples/hv_boot_test.rs](virt/arcbox-vmm/examples/hv_boot_test.rs)
- [virt/arcbox-vmm/examples/vmm_boot.rs](virt/arcbox-vmm/examples/vmm_boot.rs)
- [virt/arcbox-vmm/src/blk_worker.rs](virt/arcbox-vmm/src/blk_worker.rs)
- [virt/arcbox-vmm/src/builder.rs](virt/arcbox-vmm/src/builder.rs)
- [virt/arcbox-vmm/src/console_rx_worker.rs](virt/arcbox-vmm/src/console_rx_worker.rs)
- [virt/arcbox-vmm/src/device/mmio_state.rs](virt/arcbox-vmm/src/device/mmio_state.rs)
- [virt/arcbox-vmm/src/device/mod.rs](virt/arcbox-vmm/src/device/mod.rs)
- [virt/arcbox-vmm/src/lib.rs](virt/arcbox-vmm/src/lib.rs)
- [virt/arcbox-vmm/src/net_rx_worker.rs](virt/arcbox-vmm/src/net_rx_worker.rs)
- [virt/arcbox-vmm/src/vmm/config.rs](virt/arcbox-vmm/src/vmm/config.rs)
- [virt/arcbox-vmm/src/vmm/darwin.rs](virt/arcbox-vmm/src/vmm/darwin.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs](virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/lifecycle.rs](virt/arcbox-vmm/src/vmm/darwin_hv/lifecycle.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs](virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/pl031.rs](virt/arcbox-vmm/src/vmm/darwin_hv/pl031.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/psci.rs](virt/arcbox-vmm/src/vmm/darwin_hv/psci.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/setup.rs](virt/arcbox-vmm/src/vmm/darwin_hv/setup.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs](virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs)
- [virt/arcbox-vmm/src/vmm/event_handlers.rs](virt/arcbox-vmm/src/vmm/event_handlers.rs)
- [virt/arcbox-vmm/src/vmm/helpers.rs](virt/arcbox-vmm/src/vmm/helpers.rs)
- [virt/arcbox-vmm/src/vmm/mod.rs](virt/arcbox-vmm/src/vmm/mod.rs)
- [virt/arcbox-vmm/src/vmm/tests.rs](virt/arcbox-vmm/src/vmm/tests.rs)
- [virt/arcbox-vmnet/src/relay.rs](virt/arcbox-vmnet/src/relay.rs)
- [virt/arcbox-vz/src/device/mod.rs](virt/arcbox-vz/src/device/mod.rs)
- [virt/arcbox-vz/src/device/network.rs](virt/arcbox-vz/src/device/network.rs)
- [virt/arcbox-vz/src/lib.rs](virt/arcbox-vz/src/lib.rs)

</details>



The `arcbox-vmm` crate is the primary orchestration layer for virtual machine lifecycles within ArcBox. It provides a unified API for configuring, starting, and managing VMs by abstracting underlying hypervisors: Apple's Virtualization.framework (managed) and Hypervisor.framework (manual) on macOS, and KVM on Linux [virt/arcbox-vmm/src/vmm/mod.rs:3-8]().

## VmBuilder Fluent API

The `VmBuilder` provides a type-safe, fluent interface for constructing a `VmmConfig` and instantiating a `VmInstance` [virt/arcbox-vmm/src/builder.rs:66-84](). It allows incremental configuration of resources before the VM is initialized.

| Method | Description |
| :--- | :--- |
| `cpus(count)` | Sets the number of virtual CPUs [virt/arcbox-vmm/src/builder.rs:128-132](). |
| `memory_mb(mb)` | Sets guest RAM in Megabytes [virt/arcbox-vmm/src/builder.rs:142-146](). |
| `kernel(path)` | Defines the path to the uncompressed Linux kernel image [virt/arcbox-vmm/src/builder.rs:156-160](). |
| `block_device(path, ro)` | Attaches a VirtIO block device (e.g., `vda`, `vdb`) [virt/arcbox-vmm/src/builder.rs:194-203](). |
| `shared_dir(path, tag, ro)` | Configures a `VirtioFS` share with a specific mount tag [virt/arcbox-vmm/src/builder.rs:246-257](). |
| `rosetta(enable)` | Enables Apple Rosetta x86_64 translation for Linux guests [virt/arcbox-vmm/src/builder.rs:187-191](). |

**Sources:** [virt/arcbox-vmm/src/builder.rs:100-260]()

## VMM Lifecycle and Orchestration

The `Vmm` struct manages transitions between states (`Created`, `Initializing`, `Running`, `Stopped`) [virt/arcbox-vmm/src/vmm/mod.rs:63-80](). It owns the subsystems required for execution, including the `DeviceManager`, `MemoryManager`, and `IrqChip` [virt/arcbox-vmm/src/vmm/mod.rs:73-80]().

### Initialization Paths

The VMM selects an initialization path based on the host platform and `VmBackend` configuration [virt/arcbox-vmm/src/vmm/config.rs:20-25]():

1.  **Darwin Managed (`initialize_darwin`)**: Uses Apple's `Virtualization.framework`. It configures a `VZVirtualMachine` with high-level attachments for networking, storage, and Rosetta shares [virt/arcbox-vmm/src/vmm/darwin.rs:26-100]().
2.  **Darwin Custom (`initialize_darwin_hv`)**: Uses `Hypervisor.framework` directly for a manual VMM implementation [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:1-15](). This provides full control over VirtIO emulation, allowing userspace TSO negotiation and custom MMIO dispatch [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:4-7]().
3.  **Linux KVM (`initialize_linux`)**: Interfaces with `/dev/kvm` to manually set up vCPUs and memory slots [virt/arcbox-vmm/src/vmm/mod.rs:28-29]().

### VM Orchestration Entity Map
The following diagram maps high-level orchestration concepts to the specific code entities that implement them.

Title: VM Orchestration Entity Mapping
```mermaid
graph TD
    subgraph "Orchestration Layer (arcbox-core)"
        ["VmManager"] -- "manages" --> ["VmEntry"]
        ["VmBuilder"] -- "produces" --> ["VmmConfig"]
    end

    subgraph "VMM Core (arcbox-vmm)"
        ["Vmm"] -- "uses" --> ["VmmConfig"]
        ["Vmm"] -- "owns" --> ["DeviceManager"]
        ["Vmm"] -- "owns" --> ["IrqChip"]
        ["Vmm"] -- "owns" --> ["MemoryManager"]
        ["Vmm"] -- "spawns" --> ["NetRxWorker"]
    end

    subgraph "Hypervisor Abstraction"
        ["Vmm"] -- "calls" --> ["initialize_darwin"]
        ["Vmm"] -- "calls" --> ["initialize_darwin_hv"]
        ["initialize_darwin"] -- "wraps" --> ["DarwinVm"]
        ["initialize_darwin_hv"] -- "uses" --> ["HvVcpu"]
    end

    style ["VmManager"] stroke-width:2px
    style ["Vmm"] stroke-width:2px
    style ["DarwinVm"] stroke-width:2px
```
**Sources:** [virt/arcbox-vmm/src/vmm/mod.rs:63-172](), [virt/arcbox-vmm/src/vmm/darwin.rs:26-50](), [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:1-15]()

## vCPU Run Loop and MMIO Dispatch

In manual execution modes (Darwin Custom `HV` backend), the VMM is responsible for the vCPU run loop [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:1-7]().

1.  **Run Loop**: Each vCPU thread executes `vcpu_run_loop`, which creates an `HvVcpu` and enters an exit-dispatch loop [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:162-170]().
2.  **VM Exits**: When the guest performs I/O, control returns to the VMM. Exits are categorized as `MmioInfo` (for device access), `PsciExit` (power management), or `Hvc` (hypercalls) [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:3-7]().
3.  **MMIO Dispatch**: For MMIO exits, the `DeviceManager` identifies the target `DeviceId` and routes the access to the corresponding `VirtioDevice` [virt/arcbox-vmm/src/device/mod.rs:1-9]().
4.  **HVC Fast Path**: Certain operations like block I/O capacity checks are optimized via `HVC` (Hypervisor Call) handlers to bypass full MMIO emulation [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:14-17]().

## DeviceManager and Workers

The `DeviceManager` owns the registry of emulated devices and handles transport-level dispatch [virt/arcbox-vmm/src/device/mod.rs:1-9](). To prevent the vCPU from stalling on I/O, ArcBox uses dedicated worker threads:

*   **BlkWorker**: Decouples block I/O from vCPU threads. On `QUEUE_NOTIFY`, the vCPU rings a doorbell, and the `BlkWorker` thread performs the `pread`/`pwrite` and publishes completions [virt/arcbox-vmm/src/blk_worker.rs:1-8]().
*   **NetRxWorker**: Continuously drains the host-side socketpair and injects frames into the guest VirtIO-net RX queue [virt/arcbox-vmm/src/net_rx_worker.rs:1-14]().

**Sources:** [virt/arcbox-vmm/src/device/mod.rs:106-172](), [virt/arcbox-vmm/src/blk_worker.rs:1-8](), [virt/arcbox-vmm/src/net_rx_worker.rs:1-14]()

## IrqChip and Interrupt Coalescing

The `IrqChip` manages Global System Interrupts (GSIs) [virt/arcbox-vmm/src/vmm/mod.rs:78](). For the `HV` backend, interrupts are injected via the GICv3 hardware emulation provided by macOS [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:14-15]().

### Interrupt Coalescing
To minimize VM exit overhead during high network traffic, the `NetRxWorker` implements coalescing [virt/arcbox-vmm/src/net_rx_worker.rs:25-34]():
*   **Count Threshold**: Fires an interrupt after `COALESCE_COUNT` (64) frames [virt/arcbox-vmm/src/net_rx_worker.rs:30]().
*   **Latency Bound**: Fires an interrupt if `COALESCE_TIMEOUT` (50μs) expires since the first un-notified frame [virt/arcbox-vmm/src/net_rx_worker.rs:34]().

### Data Flow: Network Injection
The following diagram illustrates how a packet travels from the host network stack into the guest via the custom VMM path.

Title: Host-to-Guest Network Data Flow (HV Backend)
```mermaid
sequenceDiagram
    participant H as Host Socketpair
    participant W as NetRxWorker
    participant SQ as SplitQueue
    participant M as MmioState
    participant G as Guest vCPU

    H->>W: Frame Arrives (kqueue EVFILT_READ)
    W->>SQ: inject_one_frame(frame)
    Note over SQ: Writes to Guest Memory
    W->>W: Coalesce Check (Count=64 or Time=50us)
    W->>M: trigger_interrupt(INT_VRING)
    W->>G: exit_vcpus() (Force Exit)
    G->>M: Read interrupt_status
    G->>SQ: Consume Avail Ring
```
**Sources:** [virt/arcbox-vmm/src/net_rx_worker.rs:64-93](), [virt/arcbox-net-inject/src/queue.rs:195-200](), [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:167-191]()

## Memory Management

The `MemoryManager` orchestrates guest physical RAM allocation [virt/arcbox-vmm/src/vmm/mod.rs:20]().
*   **Guest RAM Mapping**: In the custom HV path, guest RAM is mapped starting at IPA (Intermediate Physical Address) `0x4000_0000` to leave space for MMIO devices [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:93-96]().
*   **Memory Ballooning**: ArcBox uses VirtIO ballooning to reclaim memory from idle VMs. The `Vmm` adds a balloon device if enabled in `VmmConfig` [virt/arcbox-vmm/src/vmm/mod.rs:159-164]().

**Sources:** [virt/arcbox-vmm/src/vmm/mod.rs:74](), [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:93-109](), [virt/arcbox-vmm/src/vmm/darwin.rs:159-164]()

---

# Page: VirtIO Devices & VirtioFS

# VirtIO Devices & VirtioFS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/virtio-improvements-plan.md](docs/virtio-improvements-plan.md)
- [virt/arcbox-fs/src/cache.rs](virt/arcbox-fs/src/cache.rs)
- [virt/arcbox-fs/src/dispatcher.rs](virt/arcbox-fs/src/dispatcher.rs)
- [virt/arcbox-fs/src/dispatcher/dax.rs](virt/arcbox-fs/src/dispatcher/dax.rs)
- [virt/arcbox-fs/src/dispatcher/directories.rs](virt/arcbox-fs/src/dispatcher/directories.rs)
- [virt/arcbox-fs/src/dispatcher/file_ops.rs](virt/arcbox-fs/src/dispatcher/file_ops.rs)
- [virt/arcbox-fs/src/dispatcher/lookup_attrs.rs](virt/arcbox-fs/src/dispatcher/lookup_attrs.rs)
- [virt/arcbox-fs/src/dispatcher/mapping_xattr.rs](virt/arcbox-fs/src/dispatcher/mapping_xattr.rs)
- [virt/arcbox-fs/src/dispatcher/nodes.rs](virt/arcbox-fs/src/dispatcher/nodes.rs)
- [virt/arcbox-fs/src/dispatcher/tests.rs](virt/arcbox-fs/src/dispatcher/tests.rs)
- [virt/arcbox-fs/src/dispatcher/types.rs](virt/arcbox-fs/src/dispatcher/types.rs)
- [virt/arcbox-fs/src/fuse.rs](virt/arcbox-fs/src/fuse.rs)
- [virt/arcbox-fs/src/lib.rs](virt/arcbox-fs/src/lib.rs)
- [virt/arcbox-fs/src/passthrough.rs](virt/arcbox-fs/src/passthrough.rs)
- [virt/arcbox-fs/src/passthrough/directories.rs](virt/arcbox-fs/src/passthrough/directories.rs)
- [virt/arcbox-fs/src/passthrough/file_handles.rs](virt/arcbox-fs/src/passthrough/file_handles.rs)
- [virt/arcbox-fs/src/passthrough/inode_ops.rs](virt/arcbox-fs/src/passthrough/inode_ops.rs)
- [virt/arcbox-fs/src/passthrough/metadata.rs](virt/arcbox-fs/src/passthrough/metadata.rs)
- [virt/arcbox-fs/src/passthrough/node_ops.rs](virt/arcbox-fs/src/passthrough/node_ops.rs)
- [virt/arcbox-fs/src/passthrough/tests.rs](virt/arcbox-fs/src/passthrough/tests.rs)
- [virt/arcbox-fs/src/passthrough/types.rs](virt/arcbox-fs/src/passthrough/types.rs)
- [virt/arcbox-fs/src/server.rs](virt/arcbox-fs/src/server.rs)
- [virt/arcbox-virtio-balloon/Cargo.toml](virt/arcbox-virtio-balloon/Cargo.toml)
- [virt/arcbox-virtio-balloon/src/lib.rs](virt/arcbox-virtio-balloon/src/lib.rs)
- [virt/arcbox-virtio-blk/README.md](virt/arcbox-virtio-blk/README.md)
- [virt/arcbox-virtio-blk/src/lib.rs](virt/arcbox-virtio-blk/src/lib.rs)
- [virt/arcbox-virtio-blk/src/punch.rs](virt/arcbox-virtio-blk/src/punch.rs)
- [virt/arcbox-virtio-blk/src/request.rs](virt/arcbox-virtio-blk/src/request.rs)
- [virt/arcbox-virtio-console/src/device.rs](virt/arcbox-virtio-console/src/device.rs)
- [virt/arcbox-virtio-console/src/io.rs](virt/arcbox-virtio-console/src/io.rs)
- [virt/arcbox-virtio-console/src/lib.rs](virt/arcbox-virtio-console/src/lib.rs)
- [virt/arcbox-virtio-console/src/pty.rs](virt/arcbox-virtio-console/src/pty.rs)
- [virt/arcbox-virtio-console/src/socket.rs](virt/arcbox-virtio-console/src/socket.rs)
- [virt/arcbox-virtio-core/Cargo.toml](virt/arcbox-virtio-core/Cargo.toml)
- [virt/arcbox-virtio-core/src/error.rs](virt/arcbox-virtio-core/src/error.rs)
- [virt/arcbox-virtio-core/src/guest_mem.rs](virt/arcbox-virtio-core/src/guest_mem.rs)
- [virt/arcbox-virtio-core/src/lib.rs](virt/arcbox-virtio-core/src/lib.rs)
- [virt/arcbox-virtio-core/src/split_queue.rs](virt/arcbox-virtio-core/src/split_queue.rs)
- [virt/arcbox-virtio-fs/src/handler.rs](virt/arcbox-virtio-fs/src/handler.rs)
- [virt/arcbox-virtio-fs/src/lib.rs](virt/arcbox-virtio-fs/src/lib.rs)
- [virt/arcbox-virtio-fs/src/protocol.rs](virt/arcbox-virtio-fs/src/protocol.rs)
- [virt/arcbox-virtio-fs/src/request.rs](virt/arcbox-virtio-fs/src/request.rs)
- [virt/arcbox-virtio-fs/src/session.rs](virt/arcbox-virtio-fs/src/session.rs)
- [virt/arcbox-virtio-net/src/device/hot_path.rs](virt/arcbox-virtio-net/src/device/hot_path.rs)
- [virt/arcbox-virtio-net/src/device/mod.rs](virt/arcbox-virtio-net/src/device/mod.rs)
- [virt/arcbox-virtio-net/src/device/tests.rs](virt/arcbox-virtio-net/src/device/tests.rs)
- [virt/arcbox-virtio-net/src/device/tx_rx.rs](virt/arcbox-virtio-net/src/device/tx_rx.rs)
- [virt/arcbox-virtio-net/src/device/virtio_device.rs](virt/arcbox-virtio-net/src/device/virtio_device.rs)
- [virt/arcbox-virtio-net/src/lib.rs](virt/arcbox-virtio-net/src/lib.rs)
- [virt/arcbox-virtio-rng/Cargo.toml](virt/arcbox-virtio-rng/Cargo.toml)
- [virt/arcbox-virtio-rng/src/lib.rs](virt/arcbox-virtio-rng/src/lib.rs)
- [virt/arcbox-virtio-vsock/src/device.rs](virt/arcbox-virtio-vsock/src/device.rs)
- [virt/arcbox-virtio-vsock/src/device/rx_injection.rs](virt/arcbox-virtio-vsock/src/device/rx_injection.rs)
- [virt/arcbox-virtio-vsock/src/device/tests.rs](virt/arcbox-virtio-vsock/src/device/tests.rs)
- [virt/arcbox-virtio-vsock/src/device/virtio_device.rs](virt/arcbox-virtio-vsock/src/device/virtio_device.rs)
- [virt/arcbox-virtio-vsock/src/lib.rs](virt/arcbox-virtio-vsock/src/lib.rs)
- [virt/arcbox-virtio/Cargo.toml](virt/arcbox-virtio/Cargo.toml)
- [virt/arcbox-virtio/src/lib.rs](virt/arcbox-virtio/src/lib.rs)
- [virt/arcbox-vmm/src/dax.rs](virt/arcbox-vmm/src/dax.rs)

</details>



This page details the implementation of VirtIO device emulations within ArcBox. It covers the core `VirtQueue` mechanics, interrupt management, and specific device implementations including Networking, Block storage, Console, Vsock, and the high-performance VirtioFS filesystem.

## Core VirtIO Infrastructure

ArcBox implements the VirtIO spec for communication between the host VMM and the guest kernel. The primary data structure for this exchange is the `VirtQueue`.

### VirtQueue & Descriptor Chains
A `VirtQueue` consists of three parts: a Descriptor Table, an Available Ring, and a Used Ring [virt/arcbox-virtio-core/src/split_queue.rs:106-120](). 

- **Descriptor Table**: Contains `VirtqDesc` entries with guest physical addresses (GPA), lengths, and flags (e.g., `NEXT` for chaining, `WRITE` for guest-writable buffers) [virt/arcbox-virtio-core/src/split_queue.rs:40-63]().
- **Available Ring**: Used by the guest to offer buffers to the host [virt/arcbox-virtio-core/src/split_queue.rs:185-189]().
- **Used Ring**: Used by the host to return processed buffers to the guest [virt/arcbox-virtio-core/src/split_queue.rs:207-210]().

### Event Index & Kick Suppression
To minimize expensive VM exits, ArcBox supports `VIRTIO_F_EVENT_IDX` [virt/arcbox-virtio-core/src/split_queue.rs:117-118](). This allows the host and guest to specify an index at which they want to be notified, rather than notifying on every buffer exchange. ArcBox uses a `SeqCst` fence between publishing `used.idx` and reading `used_event` to close the StoreLoad race that could leave a guest asleep [virt/arcbox-virtio-core/src/split_queue.rs:20-23]().

### Security & Correctness
- **Cycle-Safe Walk**: The `ChainIter` is bounded by `queue.size` to prevent a malicious guest from creating a descriptor cycle that spins the host thread [virt/arcbox-virtio-core/src/split_queue.rs:14-16]().
- **Acquire/Release**: The `SplitQueue` implements `Acquire` fences after reading `avail.idx` to ensure guest data writes are visible to the host [virt/arcbox-virtio-core/src/split_queue.rs:17-19]().
- **Entropy Safety**: The `arcbox-virtio-rng` device fails loudly on entropy failure rather than zero-filling, preventing compromised guest CSPRNGs [docs/virtio-improvements-plan.md:15-20]().

**Sources:** [virt/arcbox-virtio-core/src/split_queue.rs](), [docs/virtio-improvements-plan.md](), [virt/arcbox-virtio/src/lib.rs]()

---

## VirtioFS: High-Performance File Sharing

VirtioFS provides near-native filesystem performance by mapping host directories into the guest. In ArcBox, this is used for the `/arcbox` mount point.

### Architecture & Data Flow
The `VirtioFs` device acts as a transport layer that dispatches raw FUSE (Filesystem in Userspace) requests to a `FuseRequestHandler` [virt/arcbox-virtio-fs/src/lib.rs:35-45]().

#### VirtioFS Request Pipeline
1. **Guest**: Issues a syscall (e.g., `open`).
2. **VirtioFS Driver**: Places a `FuseRequest` in the VirtQueue.
3. **VirtioFs Device**: Pops the descriptor chain and extracts the raw `FuseInHeader` [virt/arcbox-fs/src/dispatcher.rs:104-118]().
4. **FsServer**: Receives the bytes and hands them to the `FuseDispatcher` [virt/arcbox-fs/src/server.rs:50-65]().
5. **FuseDispatcher**: Parses the `FuseOpcode` and calls the corresponding method on `PassthroughFs` [virt/arcbox-fs/src/dispatcher.rs:129-165]().

### Implementation Entities
Title: VirtioFS Component Mapping
```mermaid
graph TD
    subgraph "arcbox-virtio-fs"
        A["VirtioFs (Device)"] -- "dispatches to" --> B["FuseRequestHandler (Trait)"]
        A -- "manages" --> C["FuseSession"]
    end

    subgraph "arcbox-fs"
        D["FsServer"] -- "implements" --> B
        D -- "uses" --> E["FuseDispatcher"]
        E -- "routes to" --> F["PassthroughFs"]
        F -- "consults" --> G["NegativeCache"]
    end

    subgraph "arcbox-vmm"
        H["HvDaxMapper"] -- "maps host pages to" --> I["DAX Window"]
    end

    C -- "tracks" --> J["FUSE_INIT State"]
```
**Sources:** [virt/arcbox-virtio-fs/src/lib.rs](), [virt/arcbox-fs/src/server.rs](), [virt/arcbox-fs/src/dispatcher.rs](), [virt/arcbox-vmm/src/dax.rs]()

### Key Optimization Features
- **DAX (Direct Access)**: The `HvDaxMapper` uses `hv_vm_map` to map host file pages directly into the guest's IPA region, bypassing the guest page cache and VirtQueue overhead [virt/arcbox-vmm/src/dax.rs:1-5]().
- **Negative Caching**: ArcBox uses a `NegativeCache` to store `ENOENT` results, optimizing lookups for non-existent files in high-churn directories like `node_modules` [virt/arcbox-fs/src/passthrough.rs:89-97]().
- **Parallel Dispatch**: The `FsServer` can be configured to handle concurrent I/O requests via `rayon` [virt/arcbox-virtio/Cargo.toml:29-29]().

**Sources:** [virt/arcbox-vmm/src/dax.rs](), [virt/arcbox-fs/src/passthrough.rs](), [virt/arcbox-fs/src/cache.rs]()

---

## VirtioNet (Networking)

The `VirtioNet` device handles L2 Ethernet traffic between the guest and host.

### Performance & Correctness
- **Multi-Chain RX (MRG_RXBUF)**: Supports `VIRTIO_NET_F_MRG_RXBUF`, allowing large frames to be written across multiple small guest buffers [docs/virtio-improvements-plan.md:71-75]().
- **TSO/GSO Offload**: Advertises `CSUM` and `TSO` features, configuring the host TAP interface via `TUNSETOFFLOAD` to prevent packet mangling [docs/virtio-improvements-plan.md:77-82]().
- **Scratch Buffer Reuse**: Reuses a persistent `rx_scratch` buffer to avoid per-packet heap allocations [docs/virtio-improvements-plan.md:83-87]().
- **TX Drain Loop**: The `drain_tx_queue` function walks descriptor chains, strips the `virtio-net` header, and writes raw frames to the host fd with `EAGAIN` retries [virt/arcbox-virtio-net/src/device/hot_path.rs:20-91]().

**Sources:** [virt/arcbox-virtio-net/src/device/hot_path.rs](), [docs/virtio-improvements-plan.md]()

---

## VirtioBlock (Storage)

The `VirtioBlock` device provides virtual disk access with specialized backends.

### Backends
- **DirectIO Backend (Linux)**: Uses `O_DIRECT` to bypass the host OS page cache [virt/arcbox-virtio-blk/src/lib.rs:15-15]().
- **Mmap Backend**: Provides memory-mapped I/O for zero-copy operations [virt/arcbox-virtio-blk/src/lib.rs:45-45]().
- **Punch Hole Support**: Implements `aligned_punch_range` and `zero_range` for efficient disk space reclamation [virt/arcbox-virtio-blk/src/punch.rs:46-46]().

**Sources:** [virt/arcbox-virtio-blk/src/lib.rs](), [virt/arcbox-virtio-blk/src/punch.rs]()

---

## VirtioConsole & VirtioVsock

### VirtioConsole
The console device supports several backends for guest serial communication:
- **PtyConsole**: Allocates a Unix PTY (pseudo-terminal) on the host [virt/arcbox-virtio-console/src/pty.rs:1-10]().
- **Socket/Stdio**: Relays data between the guest and host process streams [virt/arcbox-virtio-console/src/device.rs:1-15]().

### VirtioVsock
`VirtioVsock` provides a socket interface between host and guest.
- **Credit Management**: Uses a 4 KB threshold for `CREDIT_UPDATE` packets to prevent TX stalls during bursts [docs/virtio-improvements-plan.md:21-26]().
- **Half-Close Handling**: Correctly handles `OP_SHUTDOWN` flags, allowing a guest to close its send-side while keeping its receive-side open [docs/virtio-improvements-plan.md:54-63]().
- **RX Injection**: The `poll_rx_injection` loop peeks host fds and drains data into guest descriptors, building packets for REQUEST/RESPONSE/RW operations [virt/arcbox-virtio-vsock/src/device/rx_injection.rs:26-160]().

**Sources:** [virt/arcbox-virtio-vsock/src/device.rs](), [virt/arcbox-virtio-vsock/src/device/rx_injection.rs](), [docs/virtio-improvements-plan.md]()

---

## Data Flow: VirtQueue Processing

The following diagram illustrates how a generic VirtIO device processes a request from the guest using the `SplitQueue` abstraction.

Title: VirtQueue Request Life Cycle
```mermaid
sequenceDiagram
    participant G as Guest Driver
    participant VQ as SplitQueue (Host GPA)
    participant D as VirtioDevice (Host)
    participant B as Backend (File/Socket)

    G->>VQ: 1. Place Descriptor Chain in Avail Ring
    G->>D: 2. Kick (MMIO Write)
    D->>VQ: 3. pop_avail() -> DescChain [virt/arcbox-virtio-core/src/split_queue.rs:228]
    VQ->>VQ: 4. Cycle Guard (ttl check) [virt/arcbox-virtio-core/src/split_queue.rs:91]
    D->>B: 5. Perform I/O (Read/Write)
    B-->>D: 6. I/O Complete
    D->>VQ: 7. push_used(head_idx, len) [virt/arcbox-virtio-core/src/split_queue.rs:278]
    D->>G: 8. Signal Interrupt (via IrqChip)
```
**Sources:** [virt/arcbox-virtio-core/src/split_queue.rs](), [virt/arcbox-virtio-net/src/device/hot_path.rs]()

---

# Page: Networking Stack

# Networking Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/splicetcp/Cargo.toml](common/splicetcp/Cargo.toml)
- [common/splicetcp/README.md](common/splicetcp/README.md)
- [common/splicetcp/src/direct_rx.rs](common/splicetcp/src/direct_rx.rs)
- [common/splicetcp/src/tcp_bridge/fast_path.rs](common/splicetcp/src/tcp_bridge/fast_path.rs)
- [common/splicetcp/src/tcp_bridge/handshake.rs](common/splicetcp/src/tcp_bridge/handshake.rs)
- [common/splicetcp/src/tcp_bridge/mod.rs](common/splicetcp/src/tcp_bridge/mod.rs)
- [common/splicetcp/src/tcp_bridge/tests.rs](common/splicetcp/src/tcp_bridge/tests.rs)
- [virt/arcbox-net-inject/Cargo.toml](virt/arcbox-net-inject/Cargo.toml)
- [virt/arcbox-net-inject/src/inject.rs](virt/arcbox-net-inject/src/inject.rs)
- [virt/arcbox-net-inject/src/inline_conn.rs](virt/arcbox-net-inject/src/inline_conn.rs)
- [virt/arcbox-net/Cargo.toml](virt/arcbox-net/Cargo.toml)
- [virt/arcbox-net/src/darwin/mod.rs](virt/arcbox-net/src/darwin/mod.rs)
- [virt/arcbox-net/src/dns.rs](virt/arcbox-net/src/dns.rs)
- [virt/arcbox-net/src/dns/cache.rs](virt/arcbox-net/src/dns/cache.rs)
- [virt/arcbox-net/src/lib.rs](virt/arcbox-net/src/lib.rs)
- [virt/arcbox-net/src/timer_wheel.rs](virt/arcbox-net/src/timer_wheel.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/inline_sink.rs](virt/arcbox-vmm/src/vmm/darwin_hv/inline_sink.rs)

</details>



ArcBox implements a high-performance, multi-layer networking stack designed to provide seamless connectivity for containers and sandboxes while maintaining isolation. On macOS (Darwin), ArcBox has evolved from a `smoltcp`-based model to a custom high-performance TCP shim (`splicetcp`) and a dedicated zero-copy injection thread (`arcbox-net-inject`), enabling fine-grained control over traffic, DNS interception, and port forwarding without requiring root privileges for the main datapath.

## System Architecture

The networking stack bridges the Guest VM's VirtIO network device to the host's network resources through a series of specialized components that prioritize throughput and low latency.

### Network Datapath Overview
The datapath follows a tiered approach to frame processing:
1.  **L2 Interface**: The Guest VM communicates via a `socketpair(2)` FD or a `vmnet` interface [virt/arcbox-net/src/darwin/mod.rs:10-13]().
2.  **Frame Classification**: The `TcpBridge` and classifier logic reads raw Ethernet frames and separates them into handshake requests, fast-path data, or auxiliary services (DHCP, DNS, UDP) [common/splicetcp/src/tcp_bridge/mod.rs:1-8]().
3.  **TCP Shim (splicetcp)**: Replaces full TCP stacks with a "handshake synthesizer" that promotes connections to a fast-path state once the 3-way handshake completes [common/splicetcp/src/tcp_bridge/mod.rs:3-8]().
4.  **Zero-Copy Injection**: The `RxInjectThread` reads directly from host TCP sockets into guest descriptor buffers, eliminating intermediate copies [virt/arcbox-net-inject/src/inject.rs:3-7]().

### Code Entity Map: Datapath Flow
The following diagram maps the logical flow of packets to the specific Rust structs and files responsible for processing them.

```mermaid
graph TD
    subgraph "Guest Space (Linux)"
        G_ETH["eth0 (VirtIO-Net)"]
    end

    subgraph "Host Space (macOS / arcbox-daemon)"
        FD["socketpair / vmnet"]
        
        subgraph "splicetcp (common/splicetcp)"
            TB["TcpBridge (mod.rs)"]
            HS["Handshake (handshake.rs)"]
            FP["FastPath (fast_path.rs)"]
        end

        subgraph "arcbox-net-inject"
            RI["RxInjectThread (inject.rs)"]
            IC["InlineConn (inline_conn.rs)"]
        end
        
        subgraph "Protocol Proxies"
            DF["DnsForwarder (dns.rs)"]
            DH["DhcpServer (dhcp.rs)"]
        end
    end

    G_ETH <--> FD
    FD -- "SYN" --> HS
    HS -- "Success" --> FP
    FP -- "Promote" --> IC
    RI -- "Direct Read" --> IC
    IC <--> H_TCP["Host TCP Stack"]
    
    FD -- "UDP:53" --> DF
    FD -- "UDP:67" --> DH
    
    DF <--> H_DNS["Host Resolver"]
```
Sources: [common/splicetcp/src/tcp_bridge/mod.rs:1-31](), [virt/arcbox-net-inject/src/inject.rs:1-12](), [virt/arcbox-net/src/dns.rs:1-8]()

## Key Components

### User-Space Network Datapath (arcbox-net & splicetcp)
The core engine utilizes a custom TCP shim to avoid the overhead of a full user-space stack like `smoltcp`.

*   **TCP Bridge**: Synthesizes SYN-ACK/ACK frames to complete handshakes with the guest kernel, then promotes the flow to `FastPathConn` [common/splicetcp/src/tcp_bridge/mod.rs:3-8]().
*   **Fast Path Intercept**: Monitors guest frames for ACKs and window updates to maintain flow control without re-implementing congestion control [common/splicetcp/src/tcp_bridge/fast_path.rs:77-120]().
*   **Inline Injection**: Promoted connections (`PromotedConn`) are handed to a dedicated thread that uses `readv` to pull data from the host socket directly into guest memory [virt/arcbox-net-inject/src/inject.rs:3-12](), [virt/arcbox-net-inject/src/inline_conn.rs:3-12]().

For details, see [User-Space Network Datapath (arcbox-net)](#4.1).

### Host Networking: DNS, Routes & Port Forwarding
This layer manages host-side visibility and name resolution.

*   **DNS Forwarding**: The `DnsForwarder` handles queries for `arcbox.local` and can detect system upstreams from `/etc/resolv.conf` [virt/arcbox-net/src/dns.rs:35-59](), [virt/arcbox-net/src/dns.rs:177-182]().
*   **Local Hosts Table**: A shared `LocalHostsTable` allows the daemon to register VM and container names that are immediately resolvable within the guest [virt/arcbox-net/src/dns.rs:248-251]().
*   **Port Forwarding**: Leverages `InboundListenerManager` (managed via `NetworkManager`) to listen on host interfaces and bridge traffic into the user-space datapath [virt/arcbox-net/src/lib.rs:134-142]().

For details, see [Host Networking: DNS, Routes & Port Forwarding](#4.2).

## Performance Features

| Feature | Implementation | Benefit |
| :--- | :--- | :--- |
| **Zero-Copy RX** | `RxInjectThread` | Host socket → Guest memory via 1 syscall and 1 copy [virt/arcbox-net-inject/src/inline_conn.rs:1-12](). |
| **TCP Fast-Path** | `TcpBridge` | Bypasses complex state machines for established flows [common/splicetcp/src/tcp_bridge/fast_path.rs:77-85](). |
| **IRQ Coalescing** | `COALESCE_TIMEOUT` | Batches guest interrupts (200µs) to reduce vCPU exits [virt/arcbox-net-inject/src/inject.rs:34-41](). |
| **GSO Offload** | `VIRTIO_NET_HDR_GSO_TCPV4` | Allows the guest to receive large (up to 64KB) segments [virt/arcbox-net-inject/src/inline_conn.rs:134-140](). |

### Datapath Promotion Entity Map
This diagram shows the transition of a connection from the slow-path (handshake) to the high-performance inline path.

```mermaid
graph TD
    subgraph "TcpBridge (common/splicetcp)"
        HS["HandshakeConn (handshake.rs)"]
        FP["FastPathConn (fast_path.rs)"]
        PC["PromotedConn (direct_rx.rs)"]
    end

    subgraph "arcbox-net-inject"
        IC["InlineConn (inline_conn.rs)"]
        RT["RxInjectThread (inject.rs)"]
    end

    HS -- "Handshake Complete" --> FP
    FP -- "Promotion Logic" --> PC
    PC -- "ConnSink::send_conn" --> IC
    IC -- "Managed by" --> RT
```
Sources: [common/splicetcp/src/tcp_bridge/handshake.rs:157-162](), [common/splicetcp/src/direct_rx.rs:63-109](), [virt/arcbox-net-inject/src/inject.rs:103-112]()

## Sub-pages
- [User-Space Network Datapath (arcbox-net)](#4.1)
- [Host Networking: DNS, Routes & Port Forwarding](#4.2)

---

# Page: User-Space Network Datapath (arcbox-net)

# User-Space Network Datapath (arcbox-net)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arcbox-conntrack/src/conntrack.rs](common/arcbox-conntrack/src/conntrack.rs)
- [common/arcbox-datapath/src/frame_buf.rs](common/arcbox-datapath/src/frame_buf.rs)
- [common/arcbox-fakeip/src/dns_log.rs](common/arcbox-fakeip/src/dns_log.rs)
- [common/arcbox-packet/src/ethernet/mod.rs](common/arcbox-packet/src/ethernet/mod.rs)
- [common/arcbox-packet/src/ethernet/tcp.rs](common/arcbox-packet/src/ethernet/tcp.rs)
- [common/arcbox-packet/src/ethernet/tests.rs](common/arcbox-packet/src/ethernet/tests.rs)
- [common/arcbox-packet/src/ethernet/udp.rs](common/arcbox-packet/src/ethernet/udp.rs)
- [common/arcbox-proxy/src/egress/mod.rs](common/arcbox-proxy/src/egress/mod.rs)
- [common/arcbox-proxy/src/egress/udp.rs](common/arcbox-proxy/src/egress/udp.rs)
- [common/arcbox-proxy/src/inbound_relay.rs](common/arcbox-proxy/src/inbound_relay.rs)
- [common/arcbox-xnu-net/benches/throughput.rs](common/arcbox-xnu-net/benches/throughput.rs)
- [common/arcbox-xnu-net/src/async_batch.rs](common/arcbox-xnu-net/src/async_batch.rs)
- [common/arcbox-xnu-net/src/batch.rs](common/arcbox-xnu-net/src/batch.rs)
- [common/arcbox-xnu-net/src/ffi.rs](common/arcbox-xnu-net/src/ffi.rs)
- [common/arcbox-xnu-net/src/lib.rs](common/arcbox-xnu-net/src/lib.rs)
- [common/splicetcp/Cargo.toml](common/splicetcp/Cargo.toml)
- [common/splicetcp/README.md](common/splicetcp/README.md)
- [common/splicetcp/src/direct_rx.rs](common/splicetcp/src/direct_rx.rs)
- [common/splicetcp/src/egress.rs](common/splicetcp/src/egress.rs)
- [common/splicetcp/src/fragment.rs](common/splicetcp/src/fragment.rs)
- [common/splicetcp/src/frame_source.rs](common/splicetcp/src/frame_source.rs)
- [common/splicetcp/src/lib.rs](common/splicetcp/src/lib.rs)
- [common/splicetcp/src/shim.rs](common/splicetcp/src/shim.rs)
- [common/splicetcp/src/tcp_bridge/fast_path.rs](common/splicetcp/src/tcp_bridge/fast_path.rs)
- [common/splicetcp/src/tcp_bridge/handshake.rs](common/splicetcp/src/tcp_bridge/handshake.rs)
- [common/splicetcp/src/tcp_bridge/mod.rs](common/splicetcp/src/tcp_bridge/mod.rs)
- [common/splicetcp/src/tcp_bridge/tests.rs](common/splicetcp/src/tcp_bridge/tests.rs)
- [common/splicetcp/src/utun.rs](common/splicetcp/src/utun.rs)
- [devenv.lock](devenv.lock)
- [devenv.nix](devenv.nix)
- [docs/surge-tun-proxy.md](docs/surge-tun-proxy.md)
- [virt/arcbox-dhcp/src/config.rs](virt/arcbox-dhcp/src/config.rs)
- [virt/arcbox-dhcp/src/server.rs](virt/arcbox-dhcp/src/server.rs)
- [virt/arcbox-hypervisor/src/darwin/mod.rs](virt/arcbox-hypervisor/src/darwin/mod.rs)
- [virt/arcbox-net-inject/Cargo.toml](virt/arcbox-net-inject/Cargo.toml)
- [virt/arcbox-net-inject/src/inject.rs](virt/arcbox-net-inject/src/inject.rs)
- [virt/arcbox-net-inject/src/inline_conn.rs](virt/arcbox-net-inject/src/inline_conn.rs)
- [virt/arcbox-net/Cargo.toml](virt/arcbox-net/Cargo.toml)
- [virt/arcbox-net/examples/tun_proxy.rs](virt/arcbox-net/examples/tun_proxy.rs)
- [virt/arcbox-net/src/darwin/datapath_loop/guest_tx.rs](virt/arcbox-net/src/darwin/datapath_loop/guest_tx.rs)
- [virt/arcbox-net/src/darwin/datapath_loop/intercept.rs](virt/arcbox-net/src/darwin/datapath_loop/intercept.rs)
- [virt/arcbox-net/src/darwin/datapath_loop/mod.rs](virt/arcbox-net/src/darwin/datapath_loop/mod.rs)
- [virt/arcbox-net/src/darwin/datapath_loop/tests.rs](virt/arcbox-net/src/darwin/datapath_loop/tests.rs)
- [virt/arcbox-net/src/darwin/mod.rs](virt/arcbox-net/src/darwin/mod.rs)
- [virt/arcbox-net/src/dns.rs](virt/arcbox-net/src/dns.rs)
- [virt/arcbox-net/src/dns/cache.rs](virt/arcbox-net/src/dns/cache.rs)
- [virt/arcbox-net/src/error.rs](virt/arcbox-net/src/error.rs)
- [virt/arcbox-net/src/lib.rs](virt/arcbox-net/src/lib.rs)
- [virt/arcbox-net/src/timer_wheel.rs](virt/arcbox-net/src/timer_wheel.rs)
- [virt/arcbox-net/tests/datapath_test.rs](virt/arcbox-net/tests/datapath_test.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/inline_sink.rs](virt/arcbox-vmm/src/vmm/darwin_hv/inline_sink.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/network.rs](virt/arcbox-vmm/src/vmm/darwin_hv/network.rs)
- [virt/arcbox-vmnet/src/ffi.rs](virt/arcbox-vmnet/src/ffi.rs)
- [virt/arcbox-vmnet/src/interface.rs](virt/arcbox-vmnet/src/interface.rs)
- [virt/arcbox-vmnet/src/lib.rs](virt/arcbox-vmnet/src/lib.rs)
- [virt/arcbox-vmnet/tests/api.rs](virt/arcbox-vmnet/tests/api.rs)

</details>



The `arcbox-net` crate provides a high-performance, user-space TCP/IP stack and network datapath for ArcBox. Instead of relying on traditional kernel-level NAT or `utun` devices which can be interfered with by VPNs or system firewalls, ArcBox implements a direct relay between the guest VM's VirtIO network interface and host-side sockets.

## Datapath Architecture

The datapath bridges L2 Ethernet frames from the guest VM to the host network stack. On macOS, this typically involves a `socketpair(2)` relay where the host end is managed by the datapath loop, orchestrating frame classification, `splicetcp` processing, and proxying.

### Data Flow Overview

```mermaid
graph TD
    subgraph "Guest VM"
        G_ETH["VirtIO Net Device"]
    end

    subgraph "arcbox-net (Host User-Space)"
        FD["socketpair / vmnet FD"]
        CLASS["Classifier (splicetcp)"]
        FRAG["FragmentReassembler"]
        
        subgraph "Protocol Handlers"
            TCP_B["TcpBridge (SYN Gate)"]
            UDP_P["UdpProxy"]
            ICMP_P["IcmpProxy"]
            DHCP["DhcpServer"]
            DNS["DnsForwarder"]
        end
        
        subgraph "High Performance Path"
            INJECT["RxInjectThread"]
            INLINE["InlineConn (Zero-Copy)"]
        end
    end

    subgraph "Host OS"
        H_TCP["Host TCP Sockets"]
        H_UDP["Host UDP Sockets"]
        H_DNS["System Resolver"]
    end

    G_ETH <--> FD
    FD <--> FRAG
    FRAG <--> CLASS
    
    CLASS -->|"TCP SYN / Established"| TCP_B
    CLASS -->|"UDP:67"| DHCP
    CLASS -->|"UDP:53"| DNS
    CLASS -->|"UDP (Other)"| UDP_P
    CLASS -->|"ICMP"| ICMP_P

    TCP_B <--> H_TCP
    TCP_B -.->|"Promotion"| INLINE
    INLINE <--> H_TCP
    INLINE -->|"Direct Guest Write"| INJECT
    INJECT --> G_ETH
    
    UDP_P <--> H_UDP
    DNS <--> H_DNS
```

**Sources:**
- `virt/arcbox-net/src/darwin/datapath_loop.rs:5-22` (Architecture overview)
- `virt/arcbox-net-inject/src/inject.rs:4-12` (RX injection paths)
- `common/splicetcp/src/tcp_bridge/mod.rs:1-8` (TCP shim architecture)

## Frame Classification & Reassembly

Traffic entering the host is first processed by the `FragmentReassembler` and then the `Classifier`.

- **IPv4 Reassembly:** The `FragmentReassembler` handles guest-originated UDP datagrams larger than the link MTU [virt/arcbox-net/src/fragment.rs:1-10](). It tracks up to 32 concurrent datagrams, merging disjoint ranges until a complete frame is formed [virt/arcbox-net/src/fragment.rs:27-53]().
- **Classification:** Frames are routed based on L3/L4 headers.
    - **DHCP:** UDP port 67 is routed to the `DhcpServer` [virt/arcbox-dhcp/src/server.rs:1-10]().
    - **DNS:** UDP port 53 targeting the gateway is handled by `DnsForwarder` [virt/arcbox-net/src/dns.rs:247-253]().
    - **TCP:** Handled by `TcpBridge`, which manages the user-space TCP state machine [common/splicetcp/src/tcp_bridge/mod.rs:3-8]().

**Sources:**
- `virt/arcbox-net/src/fragment.rs:82-110` (Reassembler push logic)
- `common/splicetcp/src/tcp_bridge/fast_path.rs:77-110` (Fast-path intercept and classification)

## TCP Bridge & SYN Gate

The `TcpBridge` replaces `smoltcp` with a hand-rolled handshake synthesizer and a high-speed data plane.

### SYN Gate Mechanism
To support outbound connections without pre-binding every port, ArcBox uses a "SYN Gate":
1. **Passive Open:** When a guest SYN is detected, `TcpBridge::handle_outbound_syn` registers the flow, generates a host-side Initial Sequence Number (ISN), and initiates an async `TcpStream::connect` on the host [common/splicetcp/src/tcp_bridge/handshake.rs:23-111]().
2. **Handshake Synthesis:** Once the host connect succeeds, `poll_handshakes` synthesizes a SYN-ACK frame for the guest [common/splicetcp/src/tcp_bridge/handshake.rs:13-15]().
3. **Promotion:** Upon receiving the guest's final ACK, the connection is promoted to a `FastPathConn` [common/splicetcp/src/tcp_bridge/handshake.rs:193-199]().

### Fast-Path & Inline Injection
Once promoted, data flow bypasses the handshake logic:
- **Fast-Path Intercept:** The datapath loop uses `try_fast_path_intercept` to quickly splice guest TCP segments into host socket writes [common/splicetcp/src/tcp_bridge/fast_path.rs:77-152]().
- **Inline Connections:** For maximum performance, a connection can be moved to the `RxInjectThread`. In this mode, the host socket is read **directly into guest descriptor buffers**, achieving zero intermediate copies [virt/arcbox-net-inject/src/inline_conn.rs:3-12]().

**Sources:**
- `common/splicetcp/src/tcp_bridge/mod.rs:1-31` (TCP Bridge design goals)
- `virt/arcbox-net-inject/src/inject.rs:118-122` (Polling inline connections)
- `virt/arcbox-net-inject/src/inline_conn.rs:108-144` (Writing inline headers)

## Zero-Copy & Performance Features

### Packet Management
- **PacketPool:** Manages zero-copy memory buffers, though high-performance paths like `InlineConn` bypass even this by reading directly into guest memory [virt/arcbox-net-inject/src/inline_conn.rs:4-5]().
- **TSO/GSO Support:** The datapath supports Large Send Offload. For frames larger than 1500 bytes, it sets `VIRTIO_NET_HDR_GSO_TCPV4` and `NEEDS_CSUM`, allowing the guest kernel to handle segmentation [virt/arcbox-net-inject/src/inline_conn.rs:130-142]().

### Datapath Tuning
- **Enhanced MTU:** The stack defaults to a 1500 MTU but supports enhanced MTUs (up to 4000) to reduce per-frame overhead [virt/arcbox-net/src/lib.rs:98-109]().
- **Interrupt Coalescing:** The `RxInjectThread` uses a `COALESCE_TIMEOUT` (default 200µs) and `BATCH_SIZE` (256) to group guest interrupts, significantly reducing vCPU exits under high load [virt/arcbox-net-inject/src/inject.rs:26-41]().
- **Timer Wheel:** A `TimerWheel` manages flow expiry, ensuring that stale UDP/ICMP proxy entries are reaped after 300 seconds [common/splicetcp/src/tcp_bridge/mod.rs:98-106]().

**Sources:**
- `virt/arcbox-net-inject/src/inject.rs:77-96` (Inject thread initialization)
- `virt/arcbox-net-inject/src/inline_conn.rs:72-95` (Send budget and window honoring)
- `common/splicetcp/src/tcp_bridge/fast_path.rs:27-46` (GSO frame emission)

## Auxiliary Services

### DnsForwarder
The `DnsForwarder` provides local hostname resolution (e.g., `*.arcbox.local`) and forwards other queries to host-detected upstream servers [virt/arcbox-net/src/dns.rs:3-8](). It uses a `LocalHostsTable` to manage VM-specific DNS records [virt/arcbox-net/src/dns.rs:248-251]().

### DhcpServer
The `DhcpServer` handles L2 DHCP discovery and request frames, assigning IP addresses to guest interfaces based on the `NetworkManager` configuration [virt/arcbox-net/src/lib.rs:138-142]().

**Sources:**
- `virt/arcbox-net/src/dns.rs:61-74` (DnsConfig initialization)
- `virt/arcbox-net/src/dns.rs:177-182` (Upstream detection from resolv.conf)
- `virt/arcbox-net/src/lib.rs:156-176` (DNS domain management)

---

# Page: Host Networking: DNS, Routes & Port Forwarding

# Host Networking: DNS, Routes & Port Forwarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-core/src/route_reconciler.rs](app/arcbox-core/src/route_reconciler.rs)
- [app/arcbox-daemon/src/nfs_mount.rs](app/arcbox-daemon/src/nfs_mount.rs)
- [app/arcbox-daemon/src/self_setup/hosts_alias.rs](app/arcbox-daemon/src/self_setup/hosts_alias.rs)
- [app/arcbox-helper/src/client.rs](app/arcbox-helper/src/client.rs)
- [app/arcbox-helper/src/error.rs](app/arcbox-helper/src/error.rs)
- [app/arcbox-helper/src/lib.rs](app/arcbox-helper/src/lib.rs)
- [app/arcbox-helper/src/main.rs](app/arcbox-helper/src/main.rs)
- [app/arcbox-helper/src/server.rs](app/arcbox-helper/src/server.rs)
- [app/arcbox-helper/src/server/handler.rs](app/arcbox-helper/src/server/handler.rs)
- [app/arcbox-helper/src/server/mutations/cli.rs](app/arcbox-helper/src/server/mutations/cli.rs)
- [app/arcbox-helper/src/server/mutations/dns.rs](app/arcbox-helper/src/server/mutations/dns.rs)
- [app/arcbox-helper/src/server/mutations/hosts.rs](app/arcbox-helper/src/server/mutations/hosts.rs)
- [app/arcbox-helper/src/server/mutations/route.rs](app/arcbox-helper/src/server/mutations/route.rs)
- [app/arcbox-helper/src/server/mutations/socket.rs](app/arcbox-helper/src/server/mutations/socket.rs)
- [app/arcbox-helper/tests/common/mod.rs](app/arcbox-helper/tests/common/mod.rs)
- [app/arcbox-helper/tests/socket_test.rs](app/arcbox-helper/tests/socket_test.rs)
- [app/arcbox-migration/Cargo.toml](app/arcbox-migration/Cargo.toml)
- [common/AGENTS.md](common/AGENTS.md)
- [common/arcbox-asset/Cargo.toml](common/arcbox-asset/Cargo.toml)
- [common/arcbox-asset/src/download.rs](common/arcbox-asset/src/download.rs)
- [common/arcbox-constants/Cargo.toml](common/arcbox-constants/Cargo.toml)
- [common/arcbox-constants/src/lib.rs](common/arcbox-constants/src/lib.rs)
- [common/arcbox-constants/src/paths.rs](common/arcbox-constants/src/paths.rs)
- [common/arcbox-dns/Cargo.toml](common/arcbox-dns/Cargo.toml)
- [common/arcbox-dns/src/lib.rs](common/arcbox-dns/src/lib.rs)
- [common/arcbox-logging/Cargo.toml](common/arcbox-logging/Cargo.toml)
- [common/arcbox-proxy/Cargo.toml](common/arcbox-proxy/Cargo.toml)
- [common/arcbox-proxy/src/egress/icmp.rs](common/arcbox-proxy/src/egress/icmp.rs)
- [common/arcbox-proxy/src/http_connect.rs](common/arcbox-proxy/src/http_connect.rs)
- [common/arcbox-proxy/src/lib.rs](common/arcbox-proxy/src/lib.rs)
- [common/arcbox-proxy/src/socks5.rs](common/arcbox-proxy/src/socks5.rs)
- [common/arcbox-route/AGENTS.md](common/arcbox-route/AGENTS.md)
- [common/arcbox-route/Cargo.toml](common/arcbox-route/Cargo.toml)
- [common/arcbox-route/src/lib.rs](common/arcbox-route/src/lib.rs)
- [common/arcbox-route/src/msg.rs](common/arcbox-route/src/msg.rs)
- [common/arcbox-route/src/sockaddr.rs](common/arcbox-route/src/sockaddr.rs)
- [common/arcbox-xnu-net/Cargo.toml](common/arcbox-xnu-net/Cargo.toml)
- [guest/AGENTS.md](guest/AGENTS.md)
- [rpc/AGENTS.md](rpc/AGENTS.md)
- [rpc/arcbox-protocol/README.md](rpc/arcbox-protocol/README.md)
- [runtime/AGENTS.md](runtime/AGENTS.md)

</details>



This page describes the host-side networking management in ArcBox. It covers the privileged mutations performed by the helper daemon, the L3 direct routing reconciliation logic, and the integration with macOS system services like the DNS resolver and `/etc/hosts`.

## Privileged Operations: arcbox-helper

Because many networking mutations (adding routes, modifying `/etc/` files) require root privileges, ArcBox utilizes a privileged helper daemon called `arcbox-helper` [app/arcbox-helper/src/main.rs:1-5]().

### Architecture & Security
*   **Socket Activation**: The helper runs as a `launchd` system daemon and is started on-demand via socket activation at `/var/run/arcbox-helper.sock` [app/arcbox-helper/src/main.rs:3-5]().
*   **Peer Authentication**: The helper verifies the identity of the connecting process (the `arcbox-daemon`) using code signature and Team ID validation before dispatching any RPCs [app/arcbox-helper/src/server.rs:100-102]().
*   **Idle Exit**: To conserve system resources, the helper automatically exits after 30 seconds of inactivity [app/arcbox-helper/src/server.rs:23-24]().
*   **RPC Interface**: Communication uses `tarpc` with a Bincode transport [app/arcbox-helper/src/lib.rs:55-56]().

### Mutation Modules
The helper provides a set of validated mutation functions:
*   **`route`**: Adds/removes kernel routes [app/arcbox-helper/src/server/handler.rs:19-37]().
*   **`dns`**: Manages files in `/etc/resolver/` for macOS DNS integration [app/arcbox-helper/src/server/mutations/dns.rs:1-4]().
*   **`hosts`**: Manages the `ArcBox` alias in `/etc/hosts` [app/arcbox-helper/src/server/mutations/hosts.rs:1-14]().
*   **`socket`**: Manages the privileged `/var/run/docker.sock` symlink [app/arcbox-helper/src/server/mutations/socket.rs:1-13]().
*   **`cli`**: Manages symlinks in `/usr/local/bin/` for Docker CLI tools [app/arcbox-helper/src/server/mutations/cli.rs:1-5]().

Sources: [app/arcbox-helper/src/main.rs:1-55](), [app/arcbox-helper/src/server.rs:23-169](), [app/arcbox-helper/src/lib.rs:45-105]()

## Route Reconciliation & L3 Direct Routing

ArcBox uses L3 direct routing to provide high-performance connectivity to containers without NAT. The `arcbox-daemon` ensures that the host routing table always points the container subnet to the correct VM bridge.

### Reconciliation Logic
The `RouteReconciler` in `arcbox-core` implements a state machine to manage the `172.16.0.0/12` subnet [app/arcbox-core/src/route_reconciler.rs:18-22]().

1.  **Discovery**: It uses `bridge_discovery` to find the `ifindex` of the bridge interface associated with the VM's MAC address [app/arcbox-core/src/route_reconciler.rs:173-175]().
2.  **Snapshot**: It inspects the current host routing table to classify the state of the preferred subnet (`/12`) and split fallbacks (`/13`) as `Missing`, `Owned` (by ArcBox), or `External` (owned by another service like a VPN) [app/arcbox-core/src/route_reconciler.rs:84-96]().
3.  **Action**:
    *   If the `/12` is available, it installs a single route [app/arcbox-core/src/route_reconciler.rs:152-156]().
    *   If the `/12` is occupied by an external service, it attempts to install two more-specific `/13` routes to "sandwich" the external route [app/arcbox-core/src/route_reconciler.rs:79-81]().

### Code Entity Map: Route Management
The following diagram maps the high-level reconciliation logic to the underlying code entities and RPC calls.

| Title: Route Reconciliation Data Flow |
| :--- |
| ```mermaid
graph TD
    subgraph "arcbox-daemon (User Space)"
        RR["route_reconciler.rs"] -- "Inspects" --> RT["arcbox_route (PF_ROUTE)"]
        RR -- "Decides Action" --> HC["arcbox_helper::client::Client"]
    end

    subgraph "arcbox-helper (Privileged)"
        HC -- "RPC: route_add(subnet, iface)" --> HH["handler.rs"]
        HH -- "Dispatches" --> RM["mutations/route.rs"]
        RM -- "Calls" --> ART["arcbox_route::add"]
    end

    subgraph "macOS Kernel"
        ART -- "RTM_ADD / RTM_CHANGE" --> KRT["Routing Table"]
    end
``` |
Sources: [app/arcbox-core/src/route_reconciler.rs:1-205](), [app/arcbox-helper/src/server/handler.rs:18-37](), [app/arcbox-helper/src/client.rs:82-96]()

## DNS & Hostname Integration

ArcBox integrates with the macOS native resolver to allow host applications to resolve `.arcbox.local` domains and access the guest-data NFS mount via a friendly name.

### macOS DNS Resolver (/etc/resolver)
The helper manages files in `/etc/resolver/` which tell the macOS `mDNSResponder` to route specific TLD queries to the ArcBox internal DNS server [app/arcbox-helper/src/server/mutations/dns.rs:1-12]().
*   **Marker**: Files are tagged with `# managed by arcbox-helper` to prevent overwriting user-managed resolvers [app/arcbox-helper/src/server/mutations/dns.rs:12-12]().
*   **Configuration**: The resolver directs queries for a domain (e.g., `arcbox.local`) to `127.0.0.1` on a specific port where the daemon's `DnsForwarder` listens [app/arcbox-helper/src/server/mutations/dns.rs:39-41]().

### Hosts Alias (/etc/hosts)
To support the "Locations" sidebar in Finder for NFS mounts, the helper manages a loopback alias named `ArcBox` in `/etc/hosts` [app/arcbox-helper/src/lib.rs:24-33]().
*   **Line Format**: `127.0.0.1 ArcBox # managed by arcbox-helper` [app/arcbox-helper/src/lib.rs:33-33]().
*   **Purpose**: This allows the NFS client to use `ArcBox:/` as a source, which Finder then displays as the volume name [app/arcbox-helper/src/lib.rs:24-29]().

### DNS Table Management
The `NetworkManager` maintains a `LocalHostsTable` (defined in `arcbox-dns`) that maps container names to their internal IP addresses [common/arcbox-dns/src/lib.rs:10-11]().

| Title: DNS Resolution Path |
| :--- |
| ```mermaid
graph LR
    subgraph "macOS Host Process"
        App["Browser / CLI"] -- "lookup(my-app.arcbox.local)" --> mDNS["mDNSResponder"]
    end

    subgraph "System Config"
        mDNS -- "Reads" --> ResFile["/etc/resolver/arcbox.local"]
    end

    subgraph "arcbox-daemon"
        ResFile -- "Queries 127.0.0.1:PORT" --> DF["DnsForwarder"]
        DF -- "Lookup" --> HT["LocalHostsTable"]
    end
``` |
Sources: [app/arcbox-helper/src/server/mutations/dns.rs:1-42](), [app/arcbox-helper/src/server/mutations/hosts.rs:1-53](), [common/arcbox-dns/src/lib.rs:6-14]()

## Port Forwarding & Socket Management

ArcBox manages host-side port access through the `InboundListenerManager` and privileged symlink management for the Docker API.

### Docker Socket Symlink
To maintain compatibility with standard tools, the helper can link the privileged `/var/run/docker.sock` to the user-owned ArcBox socket [app/arcbox-helper/src/server/mutations/socket.rs:13-18]().
*   **Safety**: The helper only replaces the symlink if it already points to an ArcBox-owned path (e.g., `~/.arcbox/run/docker.sock`) [app/arcbox-helper/src/server/mutations/socket.rs:25-34]().
*   **Occupied Check**: If the path is occupied by a non-symlink (like a real socket from Docker Desktop), the helper returns a specific `DockerSocketOccupied` error [app/arcbox-helper/src/server/mutations/socket.rs:27-33]().

### CLI Tool Exposure
The helper creates symlinks in `/usr/local/bin/` for binaries bundled within the ArcBox app (e.g., `docker`, `docker-compose`) [app/arcbox-helper/src/server/mutations/cli.rs:1-5]().
*   **Validation**: It ensures the target binary is actually located within an ArcBox app bundle before creating the link [app/arcbox-helper/src/server/mutations/cli.rs:69-76]().
*   **`is_arcbox_owned`**: A shared utility in `arcbox-constants` validates path shapes under `/Applications/` or `/Users/` containing the `.app` bundle structure [common/arcbox-constants/src/paths.rs:183-185]().

Sources: [app/arcbox-helper/src/server/mutations/socket.rs:1-54](), [app/arcbox-helper/src/server/mutations/cli.rs:1-110](), [common/arcbox-constants/src/paths.rs:147-185]()

---

# Page: VM Lifecycle & Runtime Management

# VM Lifecycle & Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-core/Cargo.toml](app/arcbox-core/Cargo.toml)
- [app/arcbox-core/src/lib.rs](app/arcbox-core/src/lib.rs)
- [app/arcbox-core/src/machine.rs](app/arcbox-core/src/machine.rs)
- [app/arcbox-core/src/persistence.rs](app/arcbox-core/src/persistence.rs)
- [app/arcbox-core/src/runtime.rs](app/arcbox-core/src/runtime.rs)
- [app/arcbox-core/src/vm.rs](app/arcbox-core/src/vm.rs)
- [app/arcbox-core/src/vm_lifecycle/mod.rs](app/arcbox-core/src/vm_lifecycle/mod.rs)
- [virt/arcbox-vmm/Cargo.toml](virt/arcbox-vmm/Cargo.toml)

</details>



ArcBox manages a default system Virtual Machine (VM) that serves as the primary execution environment for containers and Kubernetes. This management layer abstracts the complexity of VM creation, boot asset synchronization, and health monitoring, providing a "transparent" experience where the VM is automatically provisioned and managed in response to user commands.

## Overview

The runtime management system is split into three primary domains:
1.  **Orchestration**: The `VmLifecycleManager` and `Runtime` struct coordinate the state of the VM, handling transitions from "Not Created" to "Running" and managing resource optimization (like memory ballooning).
2.  **Boot Assets**: The delivery and validation of the Linux kernel, the read-only EROFS root filesystem, and the guest binaries (agent, dockerd, k3s) required to bootstrap the environment.
3.  **Platform Specifics**: Specialized management for standard Linux guests and native macOS guest VMs (Apple Silicon).

### Code Entity Relationship
The following diagram illustrates how high-level lifecycle concepts map to specific implementation entities in the `arcbox-core` crate.

**Diagram: Runtime Orchestration to Code Mapping**
```mermaid
graph TD
    subgraph "Host Space (arcbox-core)"
        R["Runtime"] -- "owns" --> LCM["VmLifecycleManager"]
        R -- "owns" --> MM["MachineManager"]
        R -- "owns" --> MAC["MacMachineManager"]
        
        LCM -- "manages" --> MM
        LCM -- "uses" --> BAP["BootAssetProvider"]
        
        subgraph "VmLifecycleManager State Machine (statig)"
            S1["VmLifecycleState::NotExist"]
            S2["VmLifecycleState::Starting"]
            S3["VmLifecycleState::Running"]
            S4["VmLifecycleState::Idle"]
        end
        
        MM -- "drives" --> VM["VmManager"]
        VM -- "spawns" --> VMM["Vmm (arcbox-vmm)"]
    end

    subgraph "Guest Space (arcbox-agent)"
        A["arcbox-agent (PID 1)"]
    end

    LCM -- "RPC (Vsock)" --> A
    VMM -- "Hypervisor" --> A
```
**Sources:** [app/arcbox-core/src/runtime.rs:70-129](), [app/arcbox-core/src/vm_lifecycle/mod.rs:14-29](), [app/arcbox-core/src/machine.rs:1-15]()

---

## VmLifecycleManager & Runtime Orchestration

The `VmLifecycleManager` is responsible for the "Transparent VM" experience. It ensures that whenever a container command is issued, a healthy VM is available to service it. It uses an event-driven hierarchical state machine built on the `statig` crate [app/arcbox-core/src/vm_lifecycle/mod.rs:14-21]().

### Key Responsibilities:
*   **State Management**: Tracks the VM through states including `NotExist`, `Creating`, `Starting`, `Running`, and `Idle` [app/arcbox-core/src/vm_lifecycle/mod.rs:97-97]().
*   **Resource Optimization**: When the VM enters the `Idle` state (default 5 minutes), the manager triggers memory ballooning to reclaim host RAM [app/arcbox-core/src/vm_lifecycle/mod.rs:68-78]().
*   **Health & Recovery**: Implements a `HealthMonitor` that periodically checks the guest agent's responsiveness and triggers `RecoveryAction` if the VM crashes [app/arcbox-core/src/vm_lifecycle/mod.rs:34-36]().
*   **Activity Tracking**: Uses `ActivityScope` to hold the VM out of idle while host-side operations (like `docker pull`) are in flight [app/arcbox-core/src/vm_lifecycle/mod.rs:104-113]().

For deep technical details on the state machine and vsock communication, see **[VmLifecycleManager & Runtime Orchestration (#5.1)]**.

---

## Boot Assets & Guest Binaries

ArcBox uses a specialized boot sequence designed for speed and immutability. The system boots a monolithic Linux kernel with a read-only EROFS root filesystem provided by the `BootAssetProvider` [app/arcbox-core/src/vm_lifecycle/mod.rs:183-186]().

### Guest Initialization
When the VM boots, the `arcbox-agent` performs the following:
*   **Disk Provisioning**: For the default machine, it ensures a sparse block image (default 8 TiB) exists for persistent data [app/arcbox-core/src/vm_lifecycle/mod.rs:79-86]().
*   **Kernel Command Line**: The `MachineManager` generates the boot command line, including console settings (`hvc0` or `ttyS0`) and root filesystem mount options [app/arcbox-core/src/machine.rs:181-203]().
*   **Binary Delivery**: The `Runtime` ensures guest binaries (dockerd, k3s) are available before VM startup via `ensure_guest_binaries` [app/arcbox-core/src/runtime.rs:29-30]().

**Diagram: Boot Asset & Binary Flow**
```mermaid
graph LR
    subgraph "Host Persistence"
        BAP["BootAssetProvider"] -- "loads" --> K["Kernel (vmlinuz)"]
        BAP -- "loads" --> R["Rootfs (erofs)"]
        D["Data Dir"] -- "provisions" --> IMG["docker.img (Btrfs)"]
    end

    subgraph "VmManager / Vmm"
        CONF["VmConfig"] -- "vda" --> R
        CONF -- "vdb" --> IMG
        CONF -- "cmdline" --> K
    end

    K -- "exec" --> AGENT["arcbox-agent"]
```
**Sources:** [app/arcbox-core/src/vm_lifecycle/mod.rs:79-94](), [app/arcbox-core/src/machine.rs:117-157](), [app/arcbox-core/src/vm.rs:141-202]()

For details on the CDN layout, version pinning, and the EROFS manifest, see **[Boot Assets & Guest Binaries (#5.2)]**.

---

## macOS Guest VMs

On macOS (Apple Silicon), ArcBox supports running full macOS guest VMs in addition to the standard Linux container environment.

*   **Management**: Handled by the `MacMachineManager`, which manages IPSW-based images and VM instances [app/arcbox-core/src/runtime.rs:91-92]().
*   **Storage**: Uses APFS clonefile for copy-on-write cloning of base images to create new instances quickly [app/arcbox-core/src/lib.rs:64-68]().
*   **Licensing**: Enforces Apple's Virtualization.framework limits (typically 2 concurrent guests).

For details on macOS guest lifecycle and hardware identity, see **[macOS Guest VMs (#5.3)]**.

---

## Summary of Management Components

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `Runtime` | [app/arcbox-core/src/runtime.rs]() | Top-level orchestration of network, migration, and machines. |
| `VmLifecycleManager` | [app/arcbox-core/src/vm_lifecycle/mod.rs]() | Transparent VM state transitions and idle/ballooning logic. |
| `MachineManager` | [app/arcbox-core/src/machine.rs]() | High-level Linux environment abstraction and config persistence. |
| `VmManager` | [app/arcbox-core/src/vm.rs]() | Low-level VMM lifecycle (start/stop/snapshot) and config building. |
| `PersistedMachine` | [app/arcbox-core/src/persistence.rs]() | Disk serialization of machine configurations and last-known state. |

**Sources:** [app/arcbox-core/src/runtime.rs:70-129](), [app/arcbox-core/src/vm_lifecycle/mod.rs:140-151](), [app/arcbox-core/src/persistence.rs:15-65]()

---

# Page: VmLifecycleManager & Runtime Orchestration

# VmLifecycleManager & Runtime Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-cli/src/commands/boot.rs](app/arcbox-cli/src/commands/boot.rs)
- [app/arcbox-core/Cargo.toml](app/arcbox-core/Cargo.toml)
- [app/arcbox-core/src/agent_client.rs](app/arcbox-core/src/agent_client.rs)
- [app/arcbox-core/src/container_backend/guest_docker.rs](app/arcbox-core/src/container_backend/guest_docker.rs)
- [app/arcbox-core/src/lib.rs](app/arcbox-core/src/lib.rs)
- [app/arcbox-core/src/machine.rs](app/arcbox-core/src/machine.rs)
- [app/arcbox-core/src/persistence.rs](app/arcbox-core/src/persistence.rs)
- [app/arcbox-core/src/runtime.rs](app/arcbox-core/src/runtime.rs)
- [app/arcbox-core/src/vm.rs](app/arcbox-core/src/vm.rs)
- [app/arcbox-core/src/vm_lifecycle/actor.rs](app/arcbox-core/src/vm_lifecycle/actor.rs)
- [app/arcbox-core/src/vm_lifecycle/machine.rs](app/arcbox-core/src/vm_lifecycle/machine.rs)
- [app/arcbox-core/src/vm_lifecycle/mod.rs](app/arcbox-core/src/vm_lifecycle/mod.rs)
- [common/arcbox-constants/src/wire.rs](common/arcbox-constants/src/wire.rs)
- [guest/arcbox-agent/src/agent/linux/rpc.rs](guest/arcbox-agent/src/agent/linux/rpc.rs)
- [guest/arcbox-agent/src/containerd.rs](guest/arcbox-agent/src/containerd.rs)
- [guest/arcbox-agent/src/rpc.rs](guest/arcbox-agent/src/rpc.rs)
- [rpc/arcbox-protocol/proto/agent.proto](rpc/arcbox-protocol/proto/agent.proto)
- [rpc/arcbox-protocol/src/lib.rs](rpc/arcbox-protocol/src/lib.rs)
- [tests/e2e/tests/hv_reboot.rs](tests/e2e/tests/hv_reboot.rs)
- [virt/arcbox-vmm/Cargo.toml](virt/arcbox-vmm/Cargo.toml)

</details>



The `Runtime` orchestration layer serves as the central nervous system of ArcBox, coordinating high-level components to provide a seamless "Docker-like" experience where the underlying virtual machine is transparent to the user. At its core, the `VmLifecycleManager` implements an autonomous state machine that manages the default Linux environment, handling everything from boot asset verification to idle resource reclamation.

## VmLifecycleManager State Machine

The `VmLifecycleManager` provides transparent VM management. It ensures that when a user executes a command (e.g., via `abctl` or the Docker API), a healthy and ready VM exists to fulfill the request [app/arcbox-core/src/vm_lifecycle/mod.rs:3-13](). It uses the `statig` crate to implement an event-driven hierarchical state machine owned by a dedicated actor task [app/arcbox-core/src/vm_lifecycle/mod.rs:16-21]().

### Lifecycle States
The manager uses the `VmLifecycleState` enum to track the high-level status of the system VM [app/arcbox-core/src/vm_lifecycle/mod.rs:97-97]():

| State | Description |
| :--- | :--- |
| `NotExist` | The default VM has not been created on disk yet. |
| `Creating` | Resources (disk images, configurations) are being provisioned. |
| `Starting` | The VMM process is active, but the guest agent is not yet reachable. |
| `Running` | Guest agent is responsive and services (Docker/Kubernetes) are healthy. |
| `Idle` | VM is running but has had no activity for the `idle_timeout` period. |
| `Stopping` | Graceful shutdown is in progress. |
| `Failed` | VM crashed or failed to reach `Running` within the `startup_timeout`. |

### Logic Flow: Ensure Ready
The primary entry point for orchestration is `ensure_ready()`. This function translates facade calls into actor commands over an `mpsc` channel [app/arcbox-core/src/vm_lifecycle/mod.rs:18-19]().
1. **Boot Sequence**: If the VM is not running, it triggers the boot sub-task which handles image verification and VMM startup [app/arcbox-core/src/vm_lifecycle/mod.rs:20-21]().
2. **Idle Recovery**: If the VM is in the `Idle` state, activity triggers a transition back to `Running`, reversing memory ballooning [app/arcbox-core/src/vm_lifecycle/mod.rs:68-78]().
3. **Timeouts**: The system uses a default startup timeout of 90 seconds to account for cold guest boots and large image mounts [app/arcbox-core/src/vm_lifecycle/mod.rs:58-63]().

### State Transition Diagram
The following diagram illustrates how the `VmLifecycle` actor (implemented in `machine.rs`) transitions between states.

```mermaid
graph TD
    subgraph "VmLifecycle Actor States"
        NotExist["VmLifecycleState::NotExist"]
        Creating["VmLifecycleState::Creating"]
        Starting["VmLifecycleState::Starting"]
        Running["VmLifecycleState::Running"]
        Idle["VmLifecycleState::Idle"]
        Stopping["VmLifecycleState::Stopping"]
        Stopped["VmLifecycleState::Stopped"]
        Failed["VmLifecycleState::Failed"]
    end

    NotExist -->|"Command::Start"| Creating
    Creating -->|"Internal::Success"| Starting
    Starting -->|"Internal::AgentReady"| Running
    
    Running -->|"Timer::Idle"| Idle
    Idle -->|"Command::Activity"| Running
    
    Running -->|"Command::Stop"| Stopping
    Idle -->|"Command::Stop"| Stopping
    Stopping -->|"Internal::Stopped"| Stopped
    
    Starting -->|"Internal::Failure"| Failed
    Running -->|"Internal::Failure"| Failed
    Failed -->|"Command::Start"| Starting
```
**Sources:** [app/arcbox-core/src/vm_lifecycle/mod.rs:16-29](), [app/arcbox-core/src/vm_lifecycle/types.rs]()

---

## Runtime Orchestration & MachineManager

The `Runtime` struct is the top-level coordinator. It initializes the `MachineManager`, `VmManager`, and `VmLifecycleManager`, and provides the implementation for the `DynContainerBackend` [app/arcbox-core/src/runtime.rs:70-129]().

### MachineManager & Config Drift
The `MachineManager` provides a high-level abstraction over `VmManager` [app/arcbox-core/src/machine.rs:3-4]().
- **Config Management**: It handles `MachineConfig`, which includes CPU/Memory specs, distribution info, and VirtioFS mount configurations [app/arcbox-core/src/machine.rs:116-157]().
- **Persistence**: Machine state is persisted to disk via `MachinePersistence` [app/arcbox-core/src/machine.rs:7-7]().
- **Drift Detection**: The `Runtime` propagates configuration defaults (CPUs, Memory, Backend) into the `VmLifecycleConfig` during initialization to ensure consistency across the daemon and CLI [app/arcbox-core/src/runtime.rs:155-165]().

### Guest Binary Verification
The `Runtime` ensures guest binaries (the agent and container tools) are prepared before VM initialization [app/arcbox-core/src/runtime.rs:29-30](). These binaries are essential for the `arcbox-agent` to function as PID 1 and manage the container runtimes.

### Orchestration Data Flow
This diagram maps the interaction between the host-side `Runtime` and the guest-side `arcbox-agent` using the vsock protocol.

```mermaid
sequenceDiagram
    participant CLI as "abctl / Docker API"
    participant R as "Runtime"
    participant LM as "VmLifecycleManager"
    participant MM as "MachineManager"
    participant AC as "AgentClient"
    participant G as "arcbox-agent"

    CLI->>R: ensure_ready()
    R->>LM: ensure_ready()
    LM->>MM: connect_agent("default")
    MM->>AC: new(cid)
    LM->>AC: connect()
    AC->>G: Vsock Connect (Port 1024)
    R->>AC: request(MessageType::EnsureRuntimeRequest)
    AC->>G: RPC: EnsureRuntime
    G-->>AC: RPC: EnsureRuntimeResponse
    AC-->>R: Result<u32> (CID)
```
**Sources:** [app/arcbox-core/src/runtime.rs:148-180](), [app/arcbox-core/src/container_backend/guest_docker.rs:87-98](), [app/arcbox-core/src/agent_client.rs:81-90]()

---

## Idle Optimization & Memory Ballooning

To minimize host resource impact, ArcBox implements memory reclamation when the VM is idle.

### Memory Ballooning
When the `VmLifecycleManager` transitions to the `Idle` state, it triggers memory ballooning via the `balloon.rs` module [app/arcbox-core/src/vm_lifecycle/mod.rs:32-32]().
- **Target**: The manager targets a minimal memory footprint (typically 128MB) for idle VMs.
- **Shrink Delay**: A delay defined by `BALLOON_SHRINK_DELAY_SECS` (10 seconds) is applied before the balloon expands to consume guest memory [app/arcbox-core/src/vm_lifecycle/mod.rs:77-78]().
- **Activity Monitoring**: Host-side operations are wrapped in an `ActivityScope`. While a scope is active, the `active_ops` counter is incremented, preventing the VM from entering the idle state [app/arcbox-core/src/vm_lifecycle/mod.rs:104-113]().

### Kubernetes Hold Mechanism
The `Runtime` manages Kubernetes via the agent's `KubernetesStartRequest` and `KubernetesStopRequest` [app/arcbox-core/src/agent_client.rs:14-17](). Because Kubernetes is resource-intensive, the lifecycle manager can be configured to "hold" the VM out of the idle state while Kubernetes services are active to prevent control plane performance degradation.

---

## Agent Communication (AgentClient)

Communication between the host and the guest `arcbox-agent` occurs over `VirtioVsock` using a length-prefixed protobuf protocol [guest/arcbox-agent/src/rpc.rs:3-4]().

### AgentClient Transport
The `AgentClient` supports multiple transport modes [app/arcbox-core/src/agent_client.rs:71-78]():
- **Async Transport**: Used for normal operations and streaming RPCs like `WatchReadiness` or `WatchStats` [app/arcbox-core/src/agent_client.rs:87-87]().
- **Blocking Transport**: Used on macOS for the HV backend's `AF_UNIX` socketpair to avoid reactor stalls during rapid connect cycles [app/arcbox-core/src/agent_client.rs:99-108]().

### Protocol & Message Types
The protocol uses a fixed frame header [common/arcbox-constants/src/wire.rs:18-19]() and supports various `MessageType` variants [common/arcbox-constants/src/wire.rs:33-154]():
- **Ping**: Connection health check [app/arcbox-core/src/agent_client.rs:18-18]().
- **WatchReadiness**: A streaming RPC where the guest reports when `dockerd` or other runtimes are ready [app/arcbox-core/src/container_backend/guest_docker.rs:41-43]().
- **DiskTrim**: Requests the guest to run `fstrim` so the host can reclaim space in sparse images [common/arcbox-constants/src/wire.rs:49-51]().

---

## MigrationManager

The `MigrationManager` facilitates importing data from legacy virtualization providers [app/arcbox-core/src/runtime.rs:88-89]().
- **Role**: It coordinates the detection of existing container data and orchestrates the migration into the ArcBox environment [app/arcbox-core/src/lib.rs:71-71]().
- **Integration**: It uses the `arcbox-migration` crate to execute migration plans [app/arcbox-core/Cargo.toml:41-41]().

**Sources:**
- `app/arcbox-core/src/runtime.rs:1-129`
- `app/arcbox-core/src/vm_lifecycle/mod.rs:1-151`
- `app/arcbox-core/src/machine.rs:1-157`
- `app/arcbox-core/src/agent_client.rs:1-180`
- `common/arcbox-constants/src/wire.rs:1-154`
- `app/arcbox-core/src/container_backend/guest_docker.rs:1-98`

---

# Page: Boot Assets & Guest Binaries

# Boot Assets & Guest Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/check-tool-updates.yml](.github/workflows/check-tool-updates.yml)
- [app/arcbox-cli/Cargo.toml](app/arcbox-cli/Cargo.toml)
- [app/arcbox-cli/src/commands/daemon.rs](app/arcbox-cli/src/commands/daemon.rs)
- [app/arcbox-cli/src/commands/disk.rs](app/arcbox-cli/src/commands/disk.rs)
- [app/arcbox-core/src/boot_assets/provider.rs](app/arcbox-core/src/boot_assets/provider.rs)
- [app/arcbox-core/src/config.rs](app/arcbox-core/src/config.rs)
- [app/arcbox-core/src/vm_lifecycle/boot.rs](app/arcbox-core/src/vm_lifecycle/boot.rs)
- [app/arcbox-core/src/vm_lifecycle/tests.rs](app/arcbox-core/src/vm_lifecycle/tests.rs)
- [app/arcbox-core/src/vm_lifecycle/types.rs](app/arcbox-core/src/vm_lifecycle/types.rs)
- [app/arcbox-daemon/Cargo.toml](app/arcbox-daemon/Cargo.toml)
- [app/arcbox-daemon/src/context.rs](app/arcbox-daemon/src/context.rs)
- [app/arcbox-daemon/src/main.rs](app/arcbox-daemon/src/main.rs)
- [app/arcbox-daemon/src/shutdown.rs](app/arcbox-daemon/src/shutdown.rs)
- [app/arcbox-daemon/src/startup/assets.rs](app/arcbox-daemon/src/startup/assets.rs)
- [app/arcbox-daemon/src/startup/lock.rs](app/arcbox-daemon/src/startup/lock.rs)
- [app/arcbox-daemon/src/startup/mod.rs](app/arcbox-daemon/src/startup/mod.rs)
- [app/arcbox-daemon/src/startup/pipeline.rs](app/arcbox-daemon/src/startup/pipeline.rs)
- [app/arcbox-daemon/src/startup/resource_cleanup.rs](app/arcbox-daemon/src/startup/resource_cleanup.rs)
- [app/arcbox-docker-tools/src/lockfile.rs](app/arcbox-docker-tools/src/lockfile.rs)
- [app/arcbox-docker-tools/src/registry.rs](app/arcbox-docker-tools/src/registry.rs)
- [assets.lock](assets.lock)
- [common/arcbox-constants/src/cmdline.rs](common/arcbox-constants/src/cmdline.rs)
- [common/arcbox-constants/src/devices.rs](common/arcbox-constants/src/devices.rs)
- [docs/boot-assets.md](docs/boot-assets.md)
- [docs/daemon-lifecycle.md](docs/daemon-lifecycle.md)
- [guest/arcbox-agent/src/agent/linux/cmdline.rs](guest/arcbox-agent/src/agent/linux/cmdline.rs)
- [guest/arcbox-agent/src/agent/linux/runtime.rs](guest/arcbox-agent/src/agent/linux/runtime.rs)

</details>



ArcBox utilizes a decoupled boot asset system where the Linux kernel and the root filesystem are maintained in a dedicated repository and distributed via a Content Delivery Network (CDN). This architecture allows for rapid updates to the guest environment without requiring a full recompile of the host-side daemon.

## Boot Asset Architecture

The boot system is designed for high performance and minimal footprint, targeting cold boot times of <1.5s [docs/boot-assets.md:15-17](). It consists of three primary artifacts:

1.  **Kernel**: A monolithic Linux kernel with all required drivers built-in and module support disabled (`CONFIG_MODULES=n`) to eliminate the overhead of an initramfs [docs/boot-assets.md:10-11]().
2.  **Rootfs (EROFS)**: A minimal, read-only root filesystem using the EROFS (Enhanced Read-Only File System) format. It contains essential utilities like `busybox`, `mkfs.btrfs`, and `iptables` [docs/boot-assets.md:11-12]().
3.  **Manifest**: A `manifest.json` file containing SHA256 checksums for all architecture-specific artifacts and the default kernel command line [docs/boot-assets.md:12-13]().

### Boot Data Flow & Entity Mapping

The following diagram illustrates how host-side code entities interact with the boot asset lifecycle from CDN discovery to VM execution.

**Figure 1: Boot Asset Resolution and Provisioning**
```mermaid
graph TD
    subgraph "Host Space (arcbox-daemon)"
        A["BootAssetProvider [arcbox-core]"] -- "reads" --> B["assets.lock"]
        C["Startup [startup/pipeline.rs]"] -- "calls prepare_assets()" --> D["prepare() [startup/assets.rs]"]
        D -- "seeds" --> E["seed_from_bundle()"]
        D -- "falls back" --> F["ensure_boot_assets()"]
        F -- "uses" --> A
    end

    subgraph "CDN (boot.arcboxcdn.com)"
        G["latest.json"]
        H["v0.6.12/manifest.json"]
        I["v0.6.12/arm64/kernel"]
        J["v0.6.12/arm64/rootfs.erofs"]
    end

    A -- "1. Check Version" --> G
    A -- "2. Download Manifest" --> H
    A -- "3. Verify & Download" --> I
    A -- "3. Verify & Download" --> J
    
    subgraph "VM Boot"
        K["VmLifecycleManager"] -- "calls boot()" --> L["resolve_desired_boot()"]
        L -- "configures" --> M["VmBuilder"]
        M -- "root=/dev/vda ro" --> N["Guest VM"]
    end
```
**Sources:** [app/arcbox-daemon/src/startup/assets.rs:40-61](), [app/arcbox-core/src/vm_lifecycle/boot.rs:137-160](), [docs/boot-assets.md:35-49](), [assets.lock:16-20]()

## Version Pinning and `assets.lock`

ArcBox ensures reproducible environments by pinning boot asset and runtime binary versions in a top-level `assets.lock` file.

*   **`BOOT_ASSET_VERSION`**: The daemon pins the version (e.g., `0.6.12`) in the lockfile [assets.lock:17-17](). This can be overridden at runtime via the `ARCBOX_BOOT_ASSET_VERSION` environment variable [docs/boot-assets.md:53-56]().
*   **Checksum Verification**: The `manifest_sha256` ensures the integrity of the downloaded bundle [assets.lock:19-19]().
*   **Bundle Seeding**: During `prepare_assets`, the daemon first attempts to seed files from the app bundle (if present) to `~/.arcbox/boot/` and `~/.arcbox/runtime/` to support offline first-launches [app/arcbox-daemon/src/startup/assets.rs:88-102]().

### Lockfile Structure
| Section | Field | Purpose |
| :--- | :--- | :--- |
| `[boot]` | `version` | The semantic version of the kernel/rootfs bundle [assets.lock:17](). |
| `[boot]` | `manifest_sha256` | Checksum for the unified manifest [assets.lock:19](). |
| `[[tools]]` | `name` | Host-side tool identifier (e.g., `docker`, `kubectl`) [assets.lock:22](). |
| `[[tools]]` | `group` | Categories like `docker` or `kubernetes` for path resolution [assets.lock:23](). |

**Sources:** [assets.lock:1-62](), [app/arcbox-daemon/src/startup/assets.rs:102-150]()

## Runtime Binaries (Guest Tools)

Runtime binaries (`dockerd`, `containerd`, `runc`, `k3s`) are managed as "tools". These are stored on the host and exposed to the guest VM via **VirtioFS** [docs/boot-assets.md:15-17]().

### Tool Management Logic
1.  **Staging**: Tools are downloaded to `~/.arcbox/runtime/bin/` [assets.lock:4-5]().
2.  **Host-Guest Parity**: The `docker` tool version in `[[tools]]` should match the `dockerd` version inside the `[boot]` bundle to ensure API compatibility [assets.lock:9-14]().
3.  **Update Checking**: The `check-tool-updates.yml` workflow monitors upstream releases for tools defined in the lockfile [.github/workflows/check-tool-updates.yml:1-10]().

**Sources:** [assets.lock:3-14](), [app/arcbox-docker-tools/src/lockfile.rs:1-10]()

## Guest Integration

When the VM boots, the `arcbox-agent` (PID 1) is responsible for bringing up the runtime services.

### Runtime Initialization
The agent performs the following sequence during `handle_ensure_runtime`:
1.  **Clock Sync**: Synchronizes the guest clock from the host via vsock to prevent TLS validation failures [guest/arcbox-agent/src/agent/linux/runtime.rs:29-29]().
2.  **Binary Verification**: Ensures required binaries (`dockerd`, `containerd`, `runc`) exist in the VirtioFS mount at `/arcbox/runtime/bin` [guest/arcbox-agent/src/agent/linux/runtime.rs:37-43]().
3.  **Btrfs Setup**: Ensures the persistent data volume is mounted (e.g., for `/var/lib/docker`) [guest/arcbox-agent/src/agent/linux/runtime.rs:26-26]().
4.  **Service Startup**: Spawns `containerd` and `dockerd` as background processes [guest/arcbox-agent/src/agent/linux/runtime.rs:80-82]().

**Figure 2: Guest Binary Execution Flow**
```mermaid
graph LR
    subgraph "Host Filesystem (~/.arcbox/)"
        A["runtime/bin/dockerd"]
        B["bin/arcbox-agent"]
    end

    subgraph "Guest VM (EROFS /)"
        C["/arcbox/runtime/bin/"]
        D["arcbox-agent [PID 1]"]
    end

    A -- "VirtioFS Mount" --> C
    D -- "1. sync_clock_from_host()" --> E["Vsock"]
    D -- "2. Command::new(/arcbox/runtime/bin/dockerd)" --> F["dockerd process"]
    F -- "3. Listen" --> G["/var/run/docker.sock"]
```
**Sources:** [guest/arcbox-agent/src/agent/linux/runtime.rs:37-43](), [guest/arcbox-agent/src/agent/linux/runtime.rs:87-98](), [app/arcbox-daemon/src/startup/assets.rs:95-101]()

### Runtime Probes
The agent uses `probe_docker_api_ready` to poll the Docker socket until it answers `/_ping` before reporting the runtime as `Ready` to the host [guest/arcbox-agent/src/agent/linux/runtime.rs:87-98]().

**Sources:** [guest/arcbox-agent/src/agent/linux/runtime.rs:28-28](), [guest/arcbox-agent/src/agent/linux/runtime.rs:131-143]()

---

# Page: macOS Guest VMs

# macOS Guest VMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/macos.rs](app/arcbox-api/src/grpc/macos.rs)
- [app/arcbox-cli/src/commands/macos.rs](app/arcbox-cli/src/commands/macos.rs)
- [app/arcbox-core/src/error.rs](app/arcbox-core/src/error.rs)
- [app/arcbox-core/src/machine_image.rs](app/arcbox-core/src/machine_image.rs)
- [app/arcbox-core/src/macos/disk.rs](app/arcbox-core/src/macos/disk.rs)
- [app/arcbox-core/src/macos/image.rs](app/arcbox-core/src/macos/image.rs)
- [app/arcbox-core/src/macos/install.rs](app/arcbox-core/src/macos/install.rs)
- [app/arcbox-core/src/macos/lease.rs](app/arcbox-core/src/macos/lease.rs)
- [app/arcbox-core/src/macos/machine.rs](app/arcbox-core/src/macos/machine.rs)
- [app/arcbox-core/src/macos/mod.rs](app/arcbox-core/src/macos/mod.rs)
- [app/arcbox-core/src/macos/pull.rs](app/arcbox-core/src/macos/pull.rs)
- [app/arcbox-core/src/macos/remote.rs](app/arcbox-core/src/macos/remote.rs)
- [app/arcbox-core/src/macos/vm.rs](app/arcbox-core/src/macos/vm.rs)
- [app/arcbox-core/src/remote_image.rs](app/arcbox-core/src/remote_image.rs)
- [docs/macos-guest.md](docs/macos-guest.md)
- [rpc/arcbox-protocol/proto/macos.proto](rpc/arcbox-protocol/proto/macos.proto)
- [virt/arcbox-vz/AGENTS.md](virt/arcbox-vz/AGENTS.md)
- [virt/arcbox-vz/examples/macos_install.rs](virt/arcbox-vz/examples/macos_install.rs)
- [virt/arcbox-vz/examples/macos_latest_url.rs](virt/arcbox-vz/examples/macos_latest_url.rs)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Errors.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Errors.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Exports.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Exports.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Installer.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Installer.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Lifecycle.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Lifecycle.swift)
- [virt/arcbox-vz/src/configuration/mac.rs](virt/arcbox-vz/src/configuration/mac.rs)
- [virt/arcbox-vz/src/configuration/vm_config.rs](virt/arcbox-vz/src/configuration/vm_config.rs)
- [virt/arcbox-vz/src/restore.rs](virt/arcbox-vz/src/restore.rs)
- [virt/arcbox-vz/src/shim_ffi.rs](virt/arcbox-vz/src/shim_ffi.rs)
- [virt/arcbox-vz/src/vm.rs](virt/arcbox-vz/src/vm.rs)

</details>



ArcBox provides a specialized runtime for **disposable macOS guests** on Apple Silicon. Unlike Linux guests which can use a custom VMM, macOS guests are strictly managed via Apple's `Virtualization.framework` (wrapped by `arcbox-vz`) to comply with Apple's licensing and technical requirements [docs/macos-guest.md:7-15]().

The system follows a "clone, use, discard" model: a pre-baked base image is pulled once and then copy-on-write cloned to boot clean VMs in seconds [docs/macos-guest.md:7-11]().

## System Architecture & Data Flow

macOS guests are treated as a distinct entity from Linux machines. They use a dedicated gRPC service (`MacosService`) and a separate management layer (`MacMachineManager`) [docs/macos-guest.md:29-34]().

### Code Entity Mapping: CLI to Framework
The following diagram illustrates how a user command in `abctl` traverses the stack to reach the Apple `Virtualization.framework` via the Rust/Swift shim.

```mermaid
graph TD
    subgraph "CLI Space (abctl)"
        A["abctl macos start"] --> B["MacosServiceClient"]
    end

    subgraph "Daemon Space (arcbox-daemon)"
        B -- "gRPC" --> C["MacosServiceImpl"]
        C --> D["MacMachineManager"]
        D --> E["MacVm"]
    end

    subgraph "Virtualization Space (arcbox-vz)"
        E --> F["VirtualMachineConfiguration"]
        F --> G["VirtualMachine::start()"]
        G -- "FFI" --> H["abx_vm_start"]
    end

    subgraph "Shim Space (Swift)"
        H --> I["VZVirtualMachine.start()"]
    end

    [app/arcbox-cli/src/commands/macos.rs:204-215]()
    [app/arcbox-api/src/grpc/macos.rs:100-108]()
    [app/arcbox-core/src/macos/machine.rs:1-20]()
    [virt/arcbox-vz/src/vm.rs:134-155]()
    [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Exports.swift:279-281]()
```
**Sources:** [docs/macos-guest.md:36-52](), [app/arcbox-api/src/grpc/macos.rs:1-20](), [virt/arcbox-vz/src/vm.rs:92-155]()

## Image Management & Distribution

ArcBox distributes macOS base images via a CDN (`image.arcboxcdn.com`). These images consist of a JSON manifest and compressed artifacts [app/arcbox-core/src/macos/remote.rs:20-23]().

### Pull & Resolution Process
1.  **Resolution:** The `MacImageManager` fetches `index.json` to resolve a stream name (e.g., `tahoe-base`) to a specific `ImageManifest` [app/arcbox-core/src/macos/pull.rs:112-127]().
2.  **Validation:** Before downloading gigabytes of data, the system validates the `hardware_model` against the host to ensure compatibility [app/arcbox-core/src/macos/pull.rs:97-105]().
3.  **Streaming Download:** The system disk is fetched in chunks. Chunks are verified via SHA-256 and decompressed (zstd) in-flight directly into a sparse file, ensuring compressed bytes never touch the disk [app/arcbox-core/src/macos/pull.rs:3-10]().

### Filesystem Layout (Base Image)
Images are stored in `~/.arcbox/macos/images/<name>/` with the following artifacts:
*   `disk.img`: The main system disk [app/arcbox-core/src/macos/image.rs:23]().
*   `aux.img`: Auxiliary storage (NVRAM) [app/arcbox-core/src/macos/image.rs:24]().
*   `hwmodel.bin`: Hardware model data [app/arcbox-core/src/macos/image.rs:25]().
*   `machine-id.bin`: Unique hardware identity [app/arcbox-core/src/macos/image.rs:26]().
*   `meta.json`: Metadata (OS version, CPU/RAM requirements) [app/arcbox-core/src/macos/image.rs:29-58]().

**Sources:** [app/arcbox-core/src/macos/pull.rs:1-30](), [app/arcbox-core/src/macos/remote.rs:32-66](), [app/arcbox-core/src/macos/image.rs:22-27]()

## VM Lifecycle Implementation

### Copy-on-Write Cloning
When a new macOS guest is created, ArcBox uses the `clonefile(2)` system call on APFS volumes. This creates an instant, space-efficient clone of the `disk.img` [app/arcbox-core/src/macos/image.rs:105-124]().
*   **Disk:** Cloned via CoW.
*   **Aux/NVRAM:** Copied (non-CoW) to allow per-VM persistent state.
*   **Identity:** The `machine-id.bin` is reused from the base to maintain consistency with the cloned NVRAM [app/arcbox-core/src/macos/image.rs:98-101]().

### MacMachineManager
The `MacMachineManager` coordinates the lifecycle:
*   **Create:** Performs the APFS clone and persists a machine record [app/arcbox-core/src/macos/machine.rs:1-20]().
*   **Start:** Constructs a `MacVm`, configures the `arcbox-vz` stack, and invokes the start sequence [app/arcbox-api/src/grpc/macos.rs:100-108]().
*   **Enforcement:** Apple permits a maximum of **2 concurrent macOS guests** per host. This is enforced by the manager [docs/macos-guest.md:25]().

### Readiness and Discovery
Unlike Linux guests, macOS guests do not run an `arcbox-agent`. Readiness is defined as the VM reaching the `Running` state in `Virtualization.framework` [docs/macos-guest.md:100]().
The guest's IP address is discovered by parsing DHCP leases from the host's `/var/db/dhcpd_leases` file, matching the pinned MAC address of the VM [docs/macos-guest.md:105-111]().

**Sources:** [app/arcbox-core/src/macos/image.rs:91-125](), [docs/macos-guest.md:75-103](), [app/arcbox-api/src/grpc/macos.rs:132-152]()

## The Virtualization Shim (`arcbox-vz`)

ArcBox interacts with `Virtualization.framework` via a Swift-based shim (`ArcBoxVZShim`) and Rust FFI bindings.

### Shim FFI Structure
The shim uses `@_cdecl` to export C-compatible symbols that Rust calls via `extern "C"`.

| Rust Symbol | Swift Function | Purpose |
| :--- | :--- | :--- |
| `abx_vm_new` | `vmNew` | Instantiates a `VZVirtualMachine` [virt/arcbox-vz/src/shim_ffi.rs:135]() |
| `abx_vm_start` | `vmStart` | Dispatches start to the VM serial queue [virt/arcbox-vz/src/shim_ffi.rs:141]() |
| `abx_platform_mac_new` | `platformMacNew` | Sets up Mac-specific hardware/identity [virt/arcbox-vz/src/shim_ffi.rs:116]() |
| `abx_config_validate` | `configValidate` | Checks VZ configuration before boot [virt/arcbox-vz/src/shim_ffi.rs:58]() |

### Threading Model
All `Virtualization.framework` calls must happen on a specific serial dispatch queue. The Rust side handles this by passing a `oneshot::Sender` through a `c_void` context to a "trampoline" function.

```mermaid
sequenceDiagram
    participant R as Rust (VirtualMachine::start)
    participant T as state_trampoline (C ABI)
    participant S as Swift Shim (abx_vm_start)
    participant VZ as Virtualization.framework

    R->>R: Create oneshot channel (tx, rx)
    R->>S: Call abx_vm_start(ctx: tx)
    S->>VZ: vzVM.start(completionHandler)
    VZ-->>S: Operation Complete (Success/Error)
    S->>T: Invoke trampoline with ctx and error_ptr
    T->>R: sender.send(Result)
    R-->>R: rx.await completes
```
**Sources:** [virt/arcbox-vz/src/vm.rs:77-90](), [virt/arcbox-vz/src/vm.rs:134-155](), [virt/arcbox-vz/src/shim_ffi.rs:1-30]()

## CLI Subcommands (`abctl macos`)

The `abctl macos` subcommands provide a direct interface to the `MacosService` [app/arcbox-cli/src/commands/macos.rs:43-62]().

*   `abctl macos image pull <ref>`: Resolves and downloads a base image [app/arcbox-cli/src/commands/macos.rs:107-108]().
*   `abctl macos create <name> --image <base>`: Creates a CoW clone [app/arcbox-cli/src/commands/macos.rs:180-202]().
*   `abctl macos start <name>`: Boots the guest [app/arcbox-cli/src/commands/macos.rs:204-215]().
*   `abctl macos ip <name> --wait`: Returns the DHCP-assigned IP address [app/arcbox-cli/src/commands/macos.rs:153-178]().

**Sources:** [app/arcbox-cli/src/commands/macos.rs:1-150]()

---

# Page: Guest Agent (arcbox-agent)

# Guest Agent (arcbox-agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/snapshot.rs](app/arcbox-api/src/grpc/snapshot.rs)
- [app/arcbox-cli/src/commands/cli_plugins.rs](app/arcbox-cli/src/commands/cli_plugins.rs)
- [app/arcbox-core/src/vm_lifecycle/health.rs](app/arcbox-core/src/vm_lifecycle/health.rs)
- [app/arcbox-core/src/vm_lifecycle/recovery.rs](app/arcbox-core/src/vm_lifecycle/recovery.rs)
- [app/arcbox-core/src/vm_lifecycle/serial.rs](app/arcbox-core/src/vm_lifecycle/serial.rs)
- [common/arcbox-constants/src/status.rs](common/arcbox-constants/src/status.rs)
- [guest/arcbox-agent/Cargo.toml](guest/arcbox-agent/Cargo.toml)
- [guest/arcbox-agent/src/agent/ensure_runtime.rs](guest/arcbox-agent/src/agent/ensure_runtime.rs)
- [guest/arcbox-agent/src/agent/linux/mod.rs](guest/arcbox-agent/src/agent/linux/mod.rs)
- [guest/arcbox-agent/src/agent/mod.rs](guest/arcbox-agent/src/agent/mod.rs)
- [guest/arcbox-agent/src/agent/stub.rs](guest/arcbox-agent/src/agent/stub.rs)
- [guest/arcbox-agent/src/dns.rs](guest/arcbox-agent/src/dns.rs)
- [guest/arcbox-agent/src/dns_server.rs](guest/arcbox-agent/src/dns_server.rs)
- [guest/arcbox-agent/src/docker_events.rs](guest/arcbox-agent/src/docker_events.rs)
- [guest/arcbox-agent/src/init.rs](guest/arcbox-agent/src/init.rs)
- [guest/arcbox-agent/src/lib.rs](guest/arcbox-agent/src/lib.rs)
- [guest/arcbox-agent/src/main.rs](guest/arcbox-agent/src/main.rs)
- [guest/arcbox-agent/src/sandbox.rs](guest/arcbox-agent/src/sandbox.rs)
- [guest/arcbox-agent/src/supervisor.rs](guest/arcbox-agent/src/supervisor.rs)

</details>



The `arcbox-agent` is a specialized Rust-based agent that runs inside the ArcBox Linux guest VM. When booting from the read-only EROFS rootfs, the agent is executed as **PID 1** by a busybox trampoline [guest/arcbox-agent/src/init.rs:3-5](). It is responsible for low-level system initialization, managing the container runtime lifecycle (Docker/Kubernetes), and providing a communication bridge to the host via Virtio-Vsock.

### Architecture Overview

The agent operates in three primary modes:
1.  **System Init (PID 1):** Sets up the non-persistent Linux environment (tmpfs, networking, Rosetta) [guest/arcbox-agent/src/init.rs:26-30]().
2.  **RPC Server:** Listens on vsock port `1024` to handle lifecycle and management requests from the host `arcbox-daemon` [guest/arcbox-agent/src/main.rs:5-6]().
3.  **Service Supervisor:** Manages and reaps background processes like `dockerd`, `containerd`, and `k3s` [guest/arcbox-agent/src/supervisor.rs:1-4]().

#### Code Entity Map: Agent Core
The following diagram maps high-level agent responsibilities to their specific implementation structures in the codebase.

```mermaid
graph TD
    subgraph "Guest Agent (PID 1)"
        A["main()"] -- "if pid == 1" --> B["init_system()"]
        A -- "spawn" --> C["Supervisor"]
        A -- "listen: vsock 1024" --> D["agent::run()"]
        A -- "listen: 0.0.0.0:53" --> E["GuestDnsServer"]
    end

    B --> B1["mount_tmpfs()"]
    B --> B2["setup_networking()"]
    B --> B3["setup_rosetta()"]

    C --> C1["spawn_reaper()"]
    C --> C2["reap_children()"]

    D --> D1["read_message()"]
    D1 --> D2["RpcRequest Enum"]
    D2 --> D3["handle_request()"]

    E --> E1["register_container()"]
    E --> E2["handle_query()"]

    style A stroke-width:4px
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
**Sources:** [guest/arcbox-agent/src/main.rs:104-182](), [guest/arcbox-agent/src/init.rs:30-115](), [guest/arcbox-agent/src/supervisor.rs:135-159](), [guest/arcbox-agent/src/dns_server.rs:56-153]()

---

### Guest Initialization & System Setup
When the agent starts as PID 1, it inherits a minimal environment where only `/proc`, `/sys`, `/dev`, and `/arcbox` (the VirtioFS host share) are mounted [guest/arcbox-agent/src/init.rs:28-29]().

The `init_system` function performs critical setup:
*   **Writable Layers:** Mounts `tmpfs` over `/tmp`, `/run`, `/var`, and `/etc` to allow the system to function despite a read-only rootfs [guest/arcbox-agent/src/init.rs:44-48]().
*   **Resource Limits:** Raises `RLIMIT_NOFILE` to 1,048,576 to ensure high-density container workloads do not hit file descriptor ceilings [guest/arcbox-agent/src/init.rs:122-137]().
*   **Rosetta Integration:** Mounts the Rosetta VirtioFS share and registers `binfmt_misc` so x86_64 binaries can run on Apple Silicon guests [guest/arcbox-agent/src/init.rs:108-112]().
*   **Sandbox Support:** Verifies `/dev/kvm` availability for nested virtualization (required for Firecracker-based sandboxes) [guest/arcbox-agent/src/sandbox.rs:58-75]().

For a deep dive into the boot sequence and networking configuration, see **[Guest Initialization & System Setup](#6.1)**.

---

### Agent RPC Protocol & Services
Communication between the host and guest occurs over a custom length-prefixed RPC protocol on Virtio-Vsock [guest/arcbox-agent/src/main.rs:5-6]().

#### Wire Format (V2)
The protocol uses a 4-byte length header, a 4-byte message type, and support for distributed tracing via Trace IDs.

| Field | Size | Description |
| :--- | :--- | :--- |
| **Length** | 4B (BE) | Total frame size [guest/arcbox-agent/src/rpc.rs:145-152]() |
| **Type** | 4B (BE) | `MessageType` enum value (e.g., `Ping`, `EnsureRuntime`) |
| **TraceLen** | 2B (BE) | Length of the TraceID string |
| **TraceID** | Var | Optional tracing identifier |
| **Payload** | Var | Protobuf-encoded message |

The agent provides several internal services:
*   **Runtime Management:** The `ensure_runtime` state machine handles non-blocking starts of `dockerd` or `k3s`, preventing host-side timeouts during cold boots [guest/arcbox-agent/src/agent/ensure_runtime.rs:15-21]().
*   **DNS Server:** A `GuestDnsServer` listening on port 53 provides service discovery for containers and sandboxes [guest/arcbox-agent/src/dns_server.rs:56-62]().
*   **Sandbox Service:** Wraps `SandboxManager` to orchestrate Firecracker microVMs within the guest [guest/arcbox-agent/src/sandbox.rs:78-82]().

For details on message variants and proxy services, see **[Agent RPC Protocol & Services](#6.2)**.

---

### Process Supervision & Zombie Reaping
As PID 1, the agent is the "ancestor" of all processes in the VM. It must handle `SIGCHLD` signals to prevent orphaned processes (like container shims) from becoming "zombie" processes [guest/arcbox-agent/src/supervisor.rs:1-4]().

The `Supervisor` struct manages:
*   **Lifecycle:** Spawning and tracking PIDs for system daemons [guest/arcbox-agent/src/supervisor.rs:28-34]().
*   **Reaping:** A background task spawned via `spawn_reaper` calls `waitpid(-1, WNOHANG)` whenever a child exits [guest/arcbox-agent/src/supervisor.rs:54-89]().
*   **Shutdown:** Sending `SIGTERM` to all managed children during VM power-off [guest/arcbox-agent/src/supervisor.rs:92-103]().

#### Code Entity Map: Process Management
```mermaid
graph LR
    subgraph "Supervisor (src/supervisor.rs)"
        S["Supervisor Struct"] -- "tracks" --> M["children: HashMap<String, u32>"]
        S -- "calls" --> W["waitpid()"]
    end

    subgraph "Signal Handling"
        SIG["SIGCHLD"] --> R["spawn_reaper()"]
        R --> S
    end

    subgraph "Managed Processes"
        M -.-> D["dockerd"]
        M -.-> C["containerd"]
        M -.-> K["k3s"]
    end

    style S stroke-width:2px
    style R fill:none
```
**Sources:** [guest/arcbox-agent/src/supervisor.rs:15-18](), [guest/arcbox-agent/src/supervisor.rs:59-60](), [guest/arcbox-agent/src/supervisor.rs:135-140]()

---

### Related Pages
*   **[VmLifecycleManager & Runtime Orchestration](#5.1)** — The host-side counterpart that drives the agent.
*   **[Docker Proxy & vsock Transport](#8.2)** — Details on how Docker API traffic is tunneled to the agent.
*   **[Data Directories & Filesystem Layout](#11.2)** — Overview of guest paths like `/arcbox` and `/var/lib/docker`.

---

# Page: Guest Initialization & System Setup

# Guest Initialization & System Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/snapshot.rs](app/arcbox-api/src/grpc/snapshot.rs)
- [app/arcbox-docker/src/host_path.rs](app/arcbox-docker/src/host_path.rs)
- [common/arcbox-constants/src/virtiofs.rs](common/arcbox-constants/src/virtiofs.rs)
- [guest/arcbox-agent/Cargo.toml](guest/arcbox-agent/Cargo.toml)
- [guest/arcbox-agent/assets/VolumeIcon.icns](guest/arcbox-agent/assets/VolumeIcon.icns)
- [guest/arcbox-agent/src/agent/linux/btrfs.rs](guest/arcbox-agent/src/agent/linux/btrfs.rs)
- [guest/arcbox-agent/src/dns.rs](guest/arcbox-agent/src/dns.rs)
- [guest/arcbox-agent/src/dns_server.rs](guest/arcbox-agent/src/dns_server.rs)
- [guest/arcbox-agent/src/docker_events.rs](guest/arcbox-agent/src/docker_events.rs)
- [guest/arcbox-agent/src/init.rs](guest/arcbox-agent/src/init.rs)
- [guest/arcbox-agent/src/lib.rs](guest/arcbox-agent/src/lib.rs)
- [guest/arcbox-agent/src/main.rs](guest/arcbox-agent/src/main.rs)
- [guest/arcbox-agent/src/mount.rs](guest/arcbox-agent/src/mount.rs)
- [guest/arcbox-agent/src/nfs.rs](guest/arcbox-agent/src/nfs.rs)
- [guest/arcbox-agent/src/sandbox.rs](guest/arcbox-agent/src/sandbox.rs)
- [guest/arcbox-agent/src/supervisor.rs](guest/arcbox-agent/src/supervisor.rs)
- [guest/arcbox-agent/src/volume_icon.rs](guest/arcbox-agent/src/volume_icon.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs](virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs](virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs](virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs)
- [virt/arcbox-vmm/src/vmm/mod.rs](virt/arcbox-vmm/src/vmm/mod.rs)

</details>



The ArcBox Guest Agent (`arcbox-agent`) serves as the `init` system (PID 1) within the Linux guest VM. Its primary responsibility is to transform a minimal, read-only EROFS root filesystem into a functional, writable environment capable of running container runtimes like Docker, containerd, and K3s.

## PID 1 Entry & Boot Sequence

When the VM boots, the kernel executes a busybox trampoline that performs initial mounts (`/proc`, `/sys`, `/dev`, and the `/arcbox` VirtioFS share). Control is then handed to the `arcbox-agent` binary [guest/arcbox-agent/src/main.rs:104-109]().

If the agent detects it is running as PID 1, it invokes `init_system()` to perform a multi-stage environment setup [guest/arcbox-agent/src/init.rs:30-115]().

### Initialization Flow
1.  **Resource Limits**: Raises `RLIMIT_NOFILE` to 1,048,576 (1M) to ensure containers do not hit descriptor exhaustion, matching Docker Desktop/OrbStack standards [guest/arcbox-agent/src/init.rs:122-137]().
2.  **Writable Overlays**: Mounts `tmpfs` over `/tmp`, `/run`, `/var`, and `/etc`. This allows the system to function despite the underlying rootfs being read-only EROFS [guest/arcbox-agent/src/init.rs:45-48]().
3.  **Jailer Setup**: Mounts a specific `tmpfs` without the `nodev` flag at `/var/lib/arcbox/jailer` to allow the Firecracker jailer to create block device nodes [guest/arcbox-agent/src/init.rs:55-56]().
4.  **System Files**: Populates `/etc` with standard configuration files (`resolv.conf`, `hosts`, `passwd`, `group`) and Docker daemon configs [guest/arcbox-agent/src/init.rs:59-63]().
5.  **Security**: Symlinks the EROFS CA certificate bundle into `/etc/ssl/certs/ca-certificates.crt` for standard TLS discovery [guest/arcbox-agent/src/init.rs:67-71]().
6.  **Pseudo-Filesystems**: Mounts `cgroup2`, `devpts`, and `shm` [guest/arcbox-agent/src/init.rs:79-81]().
7.  **Rosetta Registration**: If running on Apple Silicon, mounts the Rosetta VirtioFS share and registers the `x86_64` handler via `binfmt_misc` [guest/arcbox-agent/src/init.rs:112]().

### PID 1 Initialization Logic
The following diagram illustrates the transition from the EROFS trampoline to the fully initialized agent environment, mapping natural language steps to code entities.

Title: PID 1 Initialization Sequence
```mermaid
sequenceDiagram
    participant K as Linux Kernel
    participant T as Busybox Trampoline
    participant A as "arcbox-agent (PID 1)"
    participant I as "init_system()"
    participant S as "Supervisor"

    K->>T: Execute /init
    T->>T: Mount /proc, /sys, /dev, /arcbox
    T->>A: exec /bin/arcbox-agent
    
    A->>I: call init_system()
    rect rgb(240, 240, 240)
    I->>I: raise_fd_limits()
    I->>I: mount_tmpfs("/etc")
    I->>I: setup_networking()
    I->>I: setup_rosetta()
    end

    A->>S: spawn_reaper()
    A->>A: Start RPC Listener (Port 1024)
```
Sources: [guest/arcbox-agent/src/main.rs:104-183](), [guest/arcbox-agent/src/init.rs:30-115]()

---

## Data Volume Management (Btrfs)

ArcBox uses a dedicated VirtIO block device (typically `/dev/vdb`) for persistent storage. The agent ensures this device is formatted and structured to support multiple runtimes simultaneously.

### Btrfs Formatting and Subvolumes
The agent identifies the data volume and manages its lifecycle through `BtrfsManager`. It checks for a Btrfs superblock magic `_BHRfS_M` at offset `0x10040`. If not found, it invokes `/sbin/mkfs.btrfs`.

To isolate data, the agent creates and mounts specific Btrfs subvolumes:
*   `@docker`: Mounted to `/var/lib/docker` [guest/arcbox-agent/src/init.rs:74]()
*   `@containerd`: Mounted to `/run/containerd` [guest/arcbox-agent/src/init.rs:76]()
*   `@k3s`: Mounted to `/var/lib/rancher/k3s`

This subvolume approach allows for efficient snapshots and prevents one runtime from exhausting the space of another while sharing the same physical block device.

Sources: [guest/arcbox-agent/src/init.rs:73-77](), [guest/arcbox-agent/src/agent/linux/btrfs.rs:1-50]()

---

## Networking Configuration

The agent configures two distinct network interfaces to balance external connectivity with host-to-guest performance.

| Interface | Purpose | Configuration |
| :--- | :--- | :--- |
| `eth0` | Primary NAT/Internet | DHCP via `udhcpc`. Provides outbound access via `arcbox-net` [guest/arcbox-agent/src/init.rs:91](). |
| `eth1` | Host-Guest Bridge | Configured for the `vmnet` bridge. Uses `proxy_arp` to allow the host to reach containers directly [virt/arcbox-vmm/src/vmm/mod.rs:136-144](). |

### DNS & Sandbox Isolation
The agent runs a `GuestDnsServer` on port 53 (UDP) which provides lookup priority for local containers and sandboxes before forwarding to the gateway at `10.0.2.1` [guest/arcbox-agent/src/dns_server.rs:3-9](). 

It also manages `iptables` rules to enforce sandbox isolation, ensuring that Firecracker microVMs (Sandboxes) are restricted according to the host's security policy.

Sources: [guest/arcbox-agent/src/init.rs:91](), [guest/arcbox-agent/src/dns_server.rs:1-62](), [virt/arcbox-vmm/src/vmm/mod.rs:161-168]()

---

## Supervisor & Zombie Reaping

Because the agent runs as PID 1, it is responsible for reaping orphaned processes. If a process's parent dies, it is reparented to PID 1. Without a reaper, these processes remain as "zombies" in the process table.

The `Supervisor` struct manages child processes (like `dockerd` or `k3s`) and handles `SIGCHLD` signals [guest/arcbox-agent/src/supervisor.rs:15-34]().

### Supervisor Logic
*   **`spawn_reaper`**: Starts a background task that listens for `SIGCHLD` using `tokio::signal::unix::signal` [guest/arcbox-agent/src/supervisor.rs:135-159]().
*   **`reap_children`**: Calls `waitpid(-1, WNOHANG)` in a loop to clean up any exited processes, whether they were directly tracked by the agent or orphaned grandchildren [guest/arcbox-agent/src/supervisor.rs:54-89]().
*   **Graceful Shutdown**: Upon receiving a shutdown request, the supervisor sends `SIGTERM` to all tracked children and waits for a grace period [guest/arcbox-agent/src/supervisor.rs:92-103]().

Title: Supervisor Process Management Architecture
```mermaid
graph TD
    subgraph "arcbox-agent (PID 1)"
        Main["main.rs: main()"] --> Init["init.rs: init_system()"]
        Main --> Super["supervisor.rs: Supervisor::new()"]
        Super --> Reaper["supervisor.rs: spawn_reaper()"]
        Reaper --> SigListener["tokio::signal::unix::signal(SIGCHLD)"]
    end

    subgraph "Guest OS Processes"
        SigListener -- "waitpid(-1, WNOHANG)" --> Zombies["Zombies / Orphans"]
        Super -- "Command::spawn()" --> Dockerd["dockerd"]
        Super -- "Command::spawn()" --> Containerd["containerd"]
        Dockerd -- "fork" --> Shim["containerd-shim"]
    end

    style Zombies stroke-dasharray: 5 5
```
Sources: [guest/arcbox-agent/src/supervisor.rs:7-160](), [guest/arcbox-agent/src/main.rs:104-121]()

---

## Rosetta x86_64 Translation

On Apple Silicon hosts, ArcBox provides transparent execution of `x86_64` containers via Apple's Rosetta 2.

1.  **Mounting**: The host shares the Rosetta runtime via VirtioFS with the tag `rosetta`. The agent mounts this at a standard path [guest/arcbox-agent/src/init.rs:112]().
2.  **Registration**: The agent writes to `/proc/sys/fs/binfmt_misc/register`. This tells the Linux kernel to use the Rosetta binary as an interpreter whenever an `x86_64` ELF binary is executed [guest/arcbox-agent/src/init.rs:112]().

This mechanism allows `x86_64` containers to run with near-native performance without requiring full system emulation (QEMU).

Sources: [guest/arcbox-agent/src/init.rs:108-112](), [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:5-7]()

---

# Page: Agent RPC Protocol & Services

# Agent RPC Protocol & Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/error.rs](app/arcbox-api/src/error.rs)
- [app/arcbox-cli/src/commands/cli_plugins.rs](app/arcbox-cli/src/commands/cli_plugins.rs)
- [app/arcbox-core/src/agent_client.rs](app/arcbox-core/src/agent_client.rs)
- [app/arcbox-core/src/agent_client/transport.rs](app/arcbox-core/src/agent_client/transport.rs)
- [app/arcbox-core/src/agent_client/wire.rs](app/arcbox-core/src/agent_client/wire.rs)
- [app/arcbox-core/src/boot_assets/provider.rs](app/arcbox-core/src/boot_assets/provider.rs)
- [app/arcbox-core/src/vm_lifecycle/boot.rs](app/arcbox-core/src/vm_lifecycle/boot.rs)
- [app/arcbox-core/src/vm_lifecycle/health.rs](app/arcbox-core/src/vm_lifecycle/health.rs)
- [app/arcbox-core/src/vm_lifecycle/recovery.rs](app/arcbox-core/src/vm_lifecycle/recovery.rs)
- [app/arcbox-core/src/vm_lifecycle/serial.rs](app/arcbox-core/src/vm_lifecycle/serial.rs)
- [app/arcbox-core/src/vm_lifecycle/tests.rs](app/arcbox-core/src/vm_lifecycle/tests.rs)
- [app/arcbox-core/src/vm_lifecycle/types.rs](app/arcbox-core/src/vm_lifecycle/types.rs)
- [assets.lock](assets.lock)
- [common/arcbox-constants/src/cmdline.rs](common/arcbox-constants/src/cmdline.rs)
- [common/arcbox-constants/src/devices.rs](common/arcbox-constants/src/devices.rs)
- [common/arcbox-constants/src/status.rs](common/arcbox-constants/src/status.rs)
- [common/arcbox-constants/src/wire.rs](common/arcbox-constants/src/wire.rs)
- [guest/arcbox-agent/src/agent/ensure_runtime.rs](guest/arcbox-agent/src/agent/ensure_runtime.rs)
- [guest/arcbox-agent/src/agent/linux/agent.rs](guest/arcbox-agent/src/agent/linux/agent.rs)
- [guest/arcbox-agent/src/agent/linux/cmdline.rs](guest/arcbox-agent/src/agent/linux/cmdline.rs)
- [guest/arcbox-agent/src/agent/linux/disk.rs](guest/arcbox-agent/src/agent/linux/disk.rs)
- [guest/arcbox-agent/src/agent/linux/mod.rs](guest/arcbox-agent/src/agent/linux/mod.rs)
- [guest/arcbox-agent/src/agent/linux/port_forward.rs](guest/arcbox-agent/src/agent/linux/port_forward.rs)
- [guest/arcbox-agent/src/agent/linux/rpc.rs](guest/arcbox-agent/src/agent/linux/rpc.rs)
- [guest/arcbox-agent/src/agent/linux/runtime.rs](guest/arcbox-agent/src/agent/linux/runtime.rs)
- [guest/arcbox-agent/src/agent/mod.rs](guest/arcbox-agent/src/agent/mod.rs)
- [guest/arcbox-agent/src/agent/stub.rs](guest/arcbox-agent/src/agent/stub.rs)
- [guest/arcbox-agent/src/containerd.rs](guest/arcbox-agent/src/containerd.rs)
- [guest/arcbox-agent/src/error.rs](guest/arcbox-agent/src/error.rs)
- [guest/arcbox-agent/src/rootfs_builder.rs](guest/arcbox-agent/src/rootfs_builder.rs)
- [guest/arcbox-agent/src/rpc.rs](guest/arcbox-agent/src/rpc.rs)
- [rpc/arcbox-protocol/proto/agent.proto](rpc/arcbox-protocol/proto/agent.proto)
- [rpc/arcbox-protocol/src/lib.rs](rpc/arcbox-protocol/src/lib.rs)

</details>



The `arcbox-agent` acts as the primary management bridge between the macOS host and the Linux guest VM. It runs as PID 1 inside the guest and exposes a multi-versioned RPC protocol over VirtIO-vsock (port 1024) to handle system initialization, runtime orchestration, and container networking synchronization.

## Vsock RPC Wire Format (V2)

ArcBox uses a custom length-prefixed binary protocol for communication over vsock. The "V2" format includes native support for distributed tracing by embedding a `TraceID` in every frame header. This allows the `arcbox-daemon` to correlate host-side Docker API requests with guest-side agent logs.

### Frame Structure
The protocol uses Big-Endian (BE) encoding for all numeric fields.

| Offset | Field | Size | Description |
| :--- | :--- | :--- | :--- |
| 0 | **Length** | 4B | Total size of (Type + TraceLen + TraceID + Payload) |
| 4 | **Type** | 4B | `MessageType` discriminator (e.g., `0x0001` for Ping) |
| 8 | **TraceLen** | 2B | Length of the TraceID string in bytes |
| 10 | **TraceID** | Var | UTF-8 encoded Trace ID string |
| 10+N | **Payload** | Var | Protobuf-encoded message payload |

**Sources:**
- [common/arcbox-constants/src/wire.rs:18-29]() (Wire format field sizes)
- [app/arcbox-core/src/agent_client/wire.rs:1-40]() (Wire protocol implementation)
- [app/arcbox-core/src/agent_client.rs:138-140]() (Message construction)

## RPC Request Variants & Services

The agent dispatches incoming requests to specialized internal services based on the `MessageType`.

### Core System Services
These requests manage the fundamental state of the guest VM.

| Message Type | Request Struct | Description |
| :--- | :--- | :--- |
| `PingRequest` | `AgentPingRequest` | Heartbeat and clock synchronization. [guest/arcbox-agent/src/rpc.rs:73]() |
| `GetSystemInfoRequest` | `Empty` | Returns kernel version, memory, and load stats. [guest/arcbox-agent/src/rpc.rs:74]() |
| `EnsureRuntimeRequest` | `RuntimeEnsureRequest` | Bootstraps `dockerd`, `containerd`, and `runc`. [guest/arcbox-agent/src/rpc.rs:75]() |
| `ShutdownRequest` | `ShutdownRequest` | Triggers graceful process teardown and power-off. [guest/arcbox-agent/src/rpc.rs:82]() |
| `DiskTrimRequest` | `DiskTrimRequest` | Runs `fstrim` to reclaim sparse host space. [guest/arcbox-agent/src/rpc.rs:84]() |

### Kubernetes Management
The agent manages the lifecycle of a lightweight `k3s` distribution.

| Message Type | Request Struct | Description |
| :--- | :--- | :--- |
| `KubernetesStartRequest` | `KubernetesStartRequest` | Launches k3s cluster. [guest/arcbox-agent/src/rpc.rs:77]() |
| `KubernetesStopRequest` | `KubernetesStopRequest` | Stops the k3s service. [guest/arcbox-agent/src/rpc.rs:78]() |
| `KubernetesKubeconfigRequest` | `KubernetesKubeconfigRequest` | Retrieves the generated kubeconfig. [guest/arcbox-agent/src/rpc.rs:81]() |

**Sources:**
- [common/arcbox-constants/src/wire.rs:33-69]() (MessageType enum definitions)
- [guest/arcbox-agent/src/rpc.rs:71-92]() (RpcRequest enum mapping)
- [rpc/arcbox-protocol/proto/agent.proto:12-56]() (AgentService gRPC-style definitions)

## Async Notifications & Event Streams

The protocol supports asynchronous notifications and streaming event sources.

*   **PortBindingsChanged**: Emitted when a container starts or updates its exposed ports. [common/arcbox-constants/src/wire.rs:153]()
*   **WatchReadiness**: A streaming RPC that provides real-time status updates during the `RuntimeEnsure` sequence. [guest/arcbox-agent/src/agent/linux/rpc.rs:90-93]()
*   **WatchMemoryPressure**: Streams memory pressure events (PSI or MemAvailable) to the host. [guest/arcbox-agent/src/agent/linux/rpc.rs:94-97]()
*   **WatchStats**: Streams machine-level resource utilization samples. [guest/arcbox-agent/src/agent/linux/rpc.rs:99-102]()

**Sources:**
- [guest/arcbox-agent/src/rpc.rs:109-112]() (Async notification types)
- [guest/arcbox-agent/src/agent/linux/rpc.rs:159-200]() (WatchReadiness implementation)

## Runtime Orchestration & Clock Guard

The `EnsureRuntime` handler is the primary entry point for starting the container stack.

1.  **Clock Guard**: The `handle_ping` function receives the host wall-clock time. If the guest clock is significantly behind (before `MIN_SANE_EPOCH`), it synchronizes with the host to ensure TLS certificate validation for Docker/K8s registries doesn't fail. [guest/arcbox-agent/src/agent/linux/runtime.rs:45-50](), [guest/arcbox-agent/src/agent/linux/rpc.rs:205-215]()
2.  **Btrfs Setup**: Ensures the data volume is mounted and subvolumes for `@docker` and `@containerd` exist. [guest/arcbox-agent/src/agent/linux/runtime.rs:26-30]()
3.  **Service Probe**: Polls `dockerd` via `/_ping` on its Unix socket until it is ready to serve API requests. [guest/arcbox-agent/src/agent/linux/runtime.rs:87-98]()

### Runtime Data Flow

```mermaid
graph TD
    subgraph "arcbox-agent (Guest PID 1)"
        A["handle_ensure_runtime"] --> B["sync_clock_from_host"]
        B --> C["ensure_data_mount (Btrfs)"]
        C --> D["try_start_bundled_runtime"]
        D --> E["dockerd & containerd"]
        E --> F["probe_docker_api_ready"]
        F --> G["ensure_direct_container_routing (iptables)"]
    end
    
    Sources: ["guest/arcbox-agent/src/agent/linux/runtime.rs:65-128"]
```

**Sources:**
- [guest/arcbox-agent/src/agent/linux/runtime.rs:80-128]() (`do_ensure_runtime_start` sequence)
- [guest/arcbox-agent/src/agent/linux/rpc.rs:205-225]() (`handle_ping` and clock sync)

## Docker & Kubernetes API Proxies

The agent facilitates host-to-guest API access via vsock-to-Unix-socket proxying.

### API Proxy Request Handling

```mermaid
sequenceDiagram
    participant CLI as "Docker CLI (Host)"
    participant DH as "arcbox-daemon (Host)"
    participant AC as "AgentClient (Vsock)"
    participant AG as "arcbox-agent (Guest)"
    participant DK as "dockerd (Guest)"

    CLI->>DH: HTTP GET /containers/json
    DH->>AC: rpc_call(GetContainers)
    AC->>AG: V2 Frame (Type=0x0003, TraceID=abc)
    AG->>DK: Unix Socket /var/run/docker.sock
    DK-->>AG: JSON Response
    AG-->>AC: V2 Frame (Payload=JSON)
    AC-->>DH: Result<Vec<u8>>
    DH-->>CLI: 200 OK (JSON)
    
    Note over AC,AG: Vsock Port AGENT_PORT (1024)
```

**Sources:**
- [app/arcbox-core/src/agent_client.rs:83-90]() (`AgentClient` initialization)
- [app/arcbox-core/src/agent_client.rs:181-200]() (`rpc_call` logic)
- [common/arcbox-constants/src/cmdline.rs:1-2]() (Vsock port propagation)

## Guest Initialization (PID 1)

The agent initialization sequence prepares the environment for RPC services.

*   **Mounts**: The agent (via `arcbox-machine-init`) stages the distro rootfs as an overlay. [common/arcbox-constants/src/cmdline.rs:25-35]()
*   **Networking**: Configures bridge interfaces and iptables rules to allow traffic from the macOS host to reach Docker bridge subnets. [guest/arcbox-agent/src/agent/linux/runtime.rs:157-172]()
*   **Supervisor**: The `Agent` struct manages the main loop, listening for vsock connections and dispatching them to `handle_connection`. [guest/arcbox-agent/src/agent/linux/rpc.rs:40-58]()

**Sources:**
- [guest/arcbox-agent/src/agent/mod.rs:26-29]() (Agent entry point)
- [guest/arcbox-agent/src/agent/linux/rpc.rs:40-121]() (`handle_connection` loop)
- [guest/arcbox-agent/src/agent/linux/runtime.rs:157-200]() (`ensure_direct_container_routing` implementation)

---

# Page: Sandbox Runtime (Firecracker microVMs)

# Sandbox Runtime (Firecracker microVMs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-vm-linux.yml](.github/workflows/test-vm-linux.yml)
- [docs/sandbox-api.md](docs/sandbox-api.md)
- [tests/e2e/src/sandbox.rs](tests/e2e/src/sandbox.rs)
- [virt/arcbox-vm/src/bin/vm-agent.rs](virt/arcbox-vm/src/bin/vm-agent.rs)
- [virt/arcbox-vm/src/boot_proto.rs](virt/arcbox-vm/src/boot_proto.rs)
- [virt/arcbox-vm/src/file_io.rs](virt/arcbox-vm/src/file_io.rs)
- [virt/arcbox-vm/src/lib.rs](virt/arcbox-vm/src/lib.rs)
- [virt/arcbox-vm/src/sandbox.rs](virt/arcbox-vm/src/sandbox.rs)
- [virt/arcbox-vm/src/sandbox/boot.rs](virt/arcbox-vm/src/sandbox/boot.rs)
- [virt/arcbox-vm/src/sandbox/checkpoint.rs](virt/arcbox-vm/src/sandbox/checkpoint.rs)
- [virt/arcbox-vm/src/sandbox/cleanup.rs](virt/arcbox-vm/src/sandbox/cleanup.rs)
- [virt/arcbox-vm/src/sandbox/lifecycle.rs](virt/arcbox-vm/src/sandbox/lifecycle.rs)
- [virt/arcbox-vm/src/sandbox/reconcile.rs](virt/arcbox-vm/src/sandbox/reconcile.rs)
- [virt/arcbox-vm/src/sandbox/types.rs](virt/arcbox-vm/src/sandbox/types.rs)
- [virt/arcbox-vm/src/sandbox/workload.rs](virt/arcbox-vm/src/sandbox/workload.rs)
- [virt/arcbox-vm/src/user_spec.rs](virt/arcbox-vm/src/user_spec.rs)
- [virt/arcbox-vm/src/vsock.rs](virt/arcbox-vm/src/vsock.rs)

</details>



The Sandbox Runtime is the second tier of the ArcBox virtualization stack, providing high-performance, strongly-isolated microVMs designed for AI agent workloads and untrusted code execution. Unlike the persistent "Machine" tier, sandboxes are optimized for ephemeral tasks, achieving cold boot times of less than 200ms and warm starts under 50ms through Firecracker snapshots.

## Overview

Sandboxes are implemented using [Firecracker](https://firecracker-microvm.github.io/), a purpose-built Virtual Machine Monitor (VMM). In the ArcBox architecture, these microVMs run inside the primary Linux guest VM (L2 virtualization) to provide a secure execution environment for individual tasks or functions.

### Key Characteristics
- **Isolation**: Each sandbox runs in its own KVM-backed process with a minimal footprint [virt/arcbox-vm/src/sandbox.rs:3-7]().
- **Lifecycle**: Sandboxes transition through a state machine: `starting` → `ready` → `running` → `idle` → `stopping` → `stopped` [virt/arcbox-vm/src/sandbox/types.rs:88-106]().
- **Decoupling**: A sandbox is not destroyed when its initial command exits; it returns to a `Ready` state to accept subsequent `Run` or `Exec` calls until an explicit stop or TTL expiry [virt/arcbox-vm/src/sandbox.rs:3-7]().
- **Snapshots**: Supports `Checkpoint` and `Restore` operations to bypass the Linux boot sequence for near-instant startup [virt/arcbox-vm/src/sandbox/checkpoint.rs:27-147]().

## System Architecture

The sandbox runtime spans from the host CLI down to the Firecracker process management inside the guest. The `SandboxManager` acts as the central orchestrator within the `arcbox-vm` crate [virt/arcbox-vm/src/sandbox.rs:54-65]().

### Sandbox Logic Flow
The following diagram illustrates how a sandbox request moves from the user to the Firecracker process and the internal `vm-agent`.

**Sandbox Command Execution Flow**
```mermaid
graph TD
    subgraph "Host Space (macOS)"
        CLI["abctl sandbox run"] -- "gRPC (sandbox.v1)" --> Daemon["arcbox-daemon"]
    end

    subgraph "Guest Space (Linux VM)"
        Daemon -- "Vsock RPC" --> Agent["arcbox-agent (SandboxService)"]
        Agent -- "Internal API" --> Manager["SandboxManager (arcbox-vm)"]
        Manager -- "Spawn (spawn_jailer)" --> FC["Firecracker Process"]
        FC -- "Vsock Port 52" --> VMA["vm-agent (PID 1)"]
    end

    CLI -->|Request| Agent
    Agent -->|spec| Manager
    Manager -->|exec| FC
    FC -.->|MSG_STDOUT| CLI
```
Sources: [virt/arcbox-vm/src/sandbox.rs:1-9](), [virt/arcbox-vm/src/bin/vm-agent.rs:1-11](), [virt/arcbox-vm/src/spawn.rs:22-35]()

## Components

### SandboxManager & Firecracker Integration
The `arcbox-vm` crate contains the core logic for managing Firecracker processes. It handles TAP network allocation via `NetworkManager` [virt/arcbox-vm/src/network.rs:49-60](), rootfs CoW (Copy-on-Write) management via `CowManager` [virt/arcbox-vm/src/snapshot_cow.rs:18-35](), and process supervision via `fc-sdk`.

For details, see [SandboxManager & Firecracker Integration (arcbox-vm)](#7.1).

### Sandbox gRPC Protocol
The `sandbox.v1` protocol defines the interface for creating, managing, and interacting with sandboxes. It supports bidirectional interactive sessions via `Exec` [virt/arcbox-vm/src/sandbox/workload.rs:180-210]() and file transfers via `ReadFile`/`WriteFile` [docs/sandbox-api.md:110-125]().

For details, see [Sandbox gRPC Protocol (sandbox.v1)](#7.2).

## Data Structures

The sandbox runtime uses several key structures to track state and configuration:

| Entity | Code Reference | Purpose |
| :--- | :--- | :--- |
| `SandboxSpec` | [virt/arcbox-vm/src/sandbox/types.rs:13-35]() | Defines resources (vCPU, Mem), network mode, and initial commands. |
| `SandboxInstance` | [virt/arcbox-vm/src/sandbox/types.rs:57-86]() | The active runtime state, including the `fc_sdk::Vm` handle and PID. |
| `NetworkAllocation` | [virt/arcbox-vm/src/network.rs:18-32]() | Tracks assigned IP, TAP interface name, and MAC address. |
| `StartCommand` | [virt/arcbox-vm/src/bin/vm-agent.rs:86-103]() | JSON structure sent to `vm-agent` to initiate a workload. |

## Network Isolation

Each sandbox is assigned a dedicated TAP interface [virt/arcbox-vm/src/network.rs:88-90](). The `NetworkManager` manages a pool of IP addresses (typically `172.20.0.0/16`) and configures point-to-point routes to ensure sandboxes are isolated from each other while maintaining connectivity to the guest gateway [virt/arcbox-vm/src/network.rs:49-60]().

**Sandbox Networking Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        NM["NetworkManager"]
        NA["NetworkAllocation"]
        KIP["KernelIpParam"]
    end

    subgraph "System Resources"
        TAP["TAP Device (e.g. ab-tap-0)"]
        IP["Ipv4Addr (Pool)"]
        Route["/32 Host Route"]
    end

    NM -->|allocates| NA
    NA -->|creates| TAP
    NA -->|assigns| IP
    NA -->|generates boot arg| KIP
    KIP -->|configures eth0| Route
```
Sources: [virt/arcbox-vm/src/network.rs:91-112](), [virt/arcbox-vm/src/boot_proto.rs:21-29]()

## Sub-Pages

- **[SandboxManager & Firecracker Integration (arcbox-vm)](#7.1)**: Deep dive into `arcbox-vm`, Firecracker process management, Jailer mode, and the `vm-agent` protocol.
- **[Sandbox gRPC Protocol (sandbox.v1)](#7.2)**: Detailed documentation of the gRPC services, snapshot management, and message types for sandbox orchestration.

Sources: [virt/arcbox-vm/src/lib.rs:1-31](), [docs/sandbox-api.md:1-63]()

---

# Page: SandboxManager & Firecracker Integration (arcbox-vm)

# SandboxManager & Firecracker Integration (arcbox-vm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-vm-linux.yml](.github/workflows/test-vm-linux.yml)
- [docs/sandbox-api.md](docs/sandbox-api.md)
- [guest/arcbox-agent/tests/sandbox_service_manager.rs](guest/arcbox-agent/tests/sandbox_service_manager.rs)
- [tests/e2e/src/sandbox.rs](tests/e2e/src/sandbox.rs)
- [virt/arcbox-vm/src/bin/vm-agent.rs](virt/arcbox-vm/src/bin/vm-agent.rs)
- [virt/arcbox-vm/src/boot_proto.rs](virt/arcbox-vm/src/boot_proto.rs)
- [virt/arcbox-vm/src/config.rs](virt/arcbox-vm/src/config.rs)
- [virt/arcbox-vm/src/file_io.rs](virt/arcbox-vm/src/file_io.rs)
- [virt/arcbox-vm/src/lib.rs](virt/arcbox-vm/src/lib.rs)
- [virt/arcbox-vm/src/manager.rs](virt/arcbox-vm/src/manager.rs)
- [virt/arcbox-vm/src/network.rs](virt/arcbox-vm/src/network.rs)
- [virt/arcbox-vm/src/sandbox.rs](virt/arcbox-vm/src/sandbox.rs)
- [virt/arcbox-vm/src/sandbox/boot.rs](virt/arcbox-vm/src/sandbox/boot.rs)
- [virt/arcbox-vm/src/sandbox/checkpoint.rs](virt/arcbox-vm/src/sandbox/checkpoint.rs)
- [virt/arcbox-vm/src/sandbox/cleanup.rs](virt/arcbox-vm/src/sandbox/cleanup.rs)
- [virt/arcbox-vm/src/sandbox/lifecycle.rs](virt/arcbox-vm/src/sandbox/lifecycle.rs)
- [virt/arcbox-vm/src/sandbox/reconcile.rs](virt/arcbox-vm/src/sandbox/reconcile.rs)
- [virt/arcbox-vm/src/sandbox/types.rs](virt/arcbox-vm/src/sandbox/types.rs)
- [virt/arcbox-vm/src/sandbox/workload.rs](virt/arcbox-vm/src/sandbox/workload.rs)
- [virt/arcbox-vm/src/user_spec.rs](virt/arcbox-vm/src/user_spec.rs)
- [virt/arcbox-vm/src/vsock.rs](virt/arcbox-vm/src/vsock.rs)
- [virt/arcbox-vm/tests/common/mod.rs](virt/arcbox-vm/tests/common/mod.rs)
- [virt/arcbox-vm/tests/e2e.rs](virt/arcbox-vm/tests/e2e.rs)
- [virt/arcbox-vm/tests/integration.rs](virt/arcbox-vm/tests/integration.rs)

</details>



The `arcbox-vm` crate provides the core orchestration for **Sandboxes**: short-lived, strongly-isolated microVMs designed for AI agents and untrusted code execution. While `arcbox-vmm` manages the primary host-side guest VM, `arcbox-vm` runs **inside** that Linux guest to manage nested Firecracker instances via `fc-sdk` [virt/arcbox-vm/src/lib.rs:5-17]().

## SandboxManager API

The `SandboxManager` is the top-level orchestrator responsible for the sandbox lifecycle, resource allocation, and state tracking. It maintains an in-memory map of `SandboxInstance` objects [virt/arcbox-vm/src/sandbox.rs:51-55]().

### Key Lifecycle Methods
- **`create_sandbox`**: Initializes a new sandbox. It applies configuration defaults, validates IDs, reserves resources, and spawns the Firecracker boot task [virt/arcbox-vm/src/sandbox/lifecycle.rs:6-55]().
- **`run_in_sandbox`**: Executes a non-interactive command. It claims the sandbox (`Ready → Running`), connects via vsock, and monitors for exit [virt/arcbox-vm/src/sandbox/workload.rs:144-169]().
- **`exec_in_sandbox`**: Provides a bidirectional interactive session with full `stdin` support and TTY resizing [virt/arcbox-vm/src/sandbox/workload.rs:180-205]().
- **`stop_sandbox`**: Drains active workloads (default 30s budget), asks the guest to shut down, and SIGKILLs Firecracker if it outlives the budget [virt/arcbox-vm/src/sandbox/lifecycle.rs:146-181]().
- **`remove_sandbox`**: Forcibly kills the Firecracker process and cleans up on-disk assets, dm-snapshot CoW devices, and network TAPs [virt/arcbox-vm/src/sandbox/cleanup.rs:8-56]().

### Sandbox State Machine
Sandboxes follow a strict state transition model tracked in `SandboxState` [virt/arcbox-vm/src/sandbox/types.rs:42-55]():

| State | Description |
| :--- | :--- |
| `starting` | Firecracker process spawned; VM is booting [virt/arcbox-vm/src/sandbox.rs:8-9](). |
| `ready` | VM booted; `vm-agent` is listening for workloads [virt/arcbox-vm/src/sandbox/lifecycle.rs:68-69](). |
| `running` | A command (`Run` or `Exec`) is currently active [virt/arcbox-vm/src/sandbox/workload.rs:26](). |
| `idle` | Event broadcast when a workload exits; sandbox returns to `ready` [virt/arcbox-vm/src/sandbox/workload.rs:68-70](). |
| `stopping` | Shutdown initiated; waiting for process exit [virt/arcbox-vm/src/sandbox/lifecycle.rs:168](). |
| `stopped` | Process terminated; runtime resources released [virt/arcbox-vm/src/sandbox/lifecycle.rs:144-145](). |

**Sources:** [virt/arcbox-vm/src/sandbox.rs:1-10](), [virt/arcbox-vm/src/sandbox/lifecycle.rs:6-181](), [virt/arcbox-vm/src/sandbox/workload.rs:1-70]()

## Firecracker Integration

ArcBox uses the `fc-sdk` to interface with the Firecracker VMM. Integration is handled via two primary spawning modes defined in `spawn.rs` [virt/arcbox-vm/src/spawn.rs:31]().

### Spawning Modes
1.  **Direct Mode (`spawn_direct`)**: Spawns the `firecracker` binary directly.
2.  **Jailer Mode (`spawn_jailer`)**: Wraps the Firecracker process in the Firecracker Jailer for enhanced security. This provides:
    *   **`chroot`**: Isolation of the filesystem [virt/arcbox-vm/src/sandbox/boot.rs:151-160]().
    *   **`pivot_root`**: Moving the root filesystem to a secure location.
    *   **`cgroups`**: Resource throttling for CPU and Memory.
    *   **`seccomp`**: System call filtering.
    *   **UID/GID mapping**: Running the VMM as a non-privileged user [virt/arcbox-vm/src/sandbox/checkpoint.rs:71-72]().

### Configuration (VmmConfig)
The `VmmConfig` struct defines the global defaults for the guest-side VMM, including the location of binaries and the CIDR block for sandbox networking [virt/arcbox-vm/src/config.rs:11-57]().

**Sources:** [virt/arcbox-vm/src/config.rs:10-58](), [virt/arcbox-vm/src/spawn.rs:31](), [virt/arcbox-vm/src/sandbox/boot.rs:151-160]()

## Networking: TAP Allocation

The `NetworkManager` manages a pool of IP addresses and persistent TAP interfaces for sandboxes.

- **Point-to-Point Links**: Each sandbox is assigned a unique IP from the configured CIDR (default `172.20.0.0/16`) [virt/arcbox-vm/src/network.rs:66-84]().
- **TAP Creation**: On Linux, the manager opens `/dev/net/tun`, creates a TAP device, and sets it to persistent using `TUNSETPERSIST` [virt/arcbox-vm/src/network.rs:163-191]().
- **IP Assignment**: The host-side of the TAP is assigned the gateway IP, and a `/32` host route is added to point the sandbox IP to that specific TAP interface [virt/arcbox-vm/tests/integration.rs:138-168]().
- **Cleanup**: When a sandbox is removed, the `NetworkManager` releases the IP back to the pool and destroys the TAP device via ioctl [virt/arcbox-vm/src/network.rs:115-123]().

### Code Entity Mapping: Networking
```mermaid
graph TD
    NM["NetworkManager (network.rs)"] -->|allocates| IP["Ipv4Addr Pool"]
    NM -->|creates| TAP["TAP Interface (ioctl TUNSETIFF)"]
    NM -->|configures| RT["Host Route (/32 via ip-route)"]
    
    subgraph "NetworkAllocation Struct"
        NA["NetworkAllocation"]
        NA -->|fields| TN["tap_name"]
        NA -->|fields| GA["gateway"]
        NA -->|fields| IP2["ip_address"]
    end
    
    NM -.->|returns| NA
```
**Sources:** [virt/arcbox-vm/src/network.rs:49-60](), [virt/arcbox-vm/src/network.rs:91-112](), [virt/arcbox-vm/tests/integration.rs:138-179]()

## Checkpoint & Restore

ArcBox supports microVM snapshots to enable <50ms warm starts.

- **Snapshot Assets**: A snapshot consists of a `vmstate` file (device state) and a `mem` file (guest memory dump) [virt/arcbox-vm/src/sandbox/checkpoint.rs:117-118]().
- **Catalog Persistence**: The `SnapshotCatalog` tracks metadata on disk, allowing snapshots to persist across daemon restarts [virt/arcbox-vm/tests/integration.rs:17-47]().
- **Restoration**: The `restore_sandbox` method allows creating a new sandbox from an existing snapshot, with the option to override the network configuration to prevent IP conflicts [virt/arcbox-vm/src/sandbox/checkpoint.rs:154-180]().
- **CoW Management**: Rootfs persistence for checkpoints is handled via `CowManager`, which manages `dm-snapshot` devices [virt/arcbox-vm/src/sandbox/boot.rs:28-55]().

**Sources:** [virt/arcbox-vm/src/snapshot.rs:29](), [virt/arcbox-vm/src/sandbox/checkpoint.rs:27-147](), [virt/arcbox-vm/tests/integration.rs:17-47]()

## The Guest Agent (`vm-agent`)

Inside every sandbox `rootfs`, the `vm-agent` binary runs as the entry point (PID 1) [virt/arcbox-vm/src/bin/vm-agent.rs:1-3]().

### Protocol & Framing
The agent communicates with `SandboxManager` over AF_VSOCK (port 52) using a custom framing protocol [virt/arcbox-vm/src/bin/vm-agent.rs:12-29]():
`[u8: type][u32 LE: len][payload]`

| Type | Name | Direction | Description |
| :--- | :--- | :--- | :--- |
| `0x01` | `MSG_START` | Host -> Agent | JSON `StartCommand` (cmd, env, tty) [virt/arcbox-vm/src/bin/vm-agent.rs:56]() |
| `0x02` | `MSG_STDIN` | Host -> Agent | Raw stdin bytes [virt/arcbox-vm/src/bin/vm-agent.rs:57]() |
| `0x10` | `MSG_STDOUT`| Agent -> Host | Raw stdout bytes [virt/arcbox-vm/src/bin/vm-agent.rs:62]() |
| `0x12` | `MSG_EXIT`  | Agent -> Host | `i32` Exit code [virt/arcbox-vm/src/bin/vm-agent.rs:64]() |

### Execution Logic
1.  **Listener**: The agent listens on `AF_VSOCK` port 52 [virt/arcbox-vm/src/bin/vm-agent.rs:53]().
2.  **Process Spawning**: For non-TTY, it uses standard pipes; for TTY, it uses `openpty` to provide a pseudoterminal [virt/arcbox-vm/src/bin/vm-agent.rs:6-9]().
3.  **IO Relay**: It spawns threads to concurrently read from the process's `stdout`/`stderr` and wrap them in frames for the host [virt/arcbox-vm/src/bin/vm-agent.rs:7-10]().

**Sources:** [virt/arcbox-vm/src/bin/vm-agent.rs:1-64](), [virt/arcbox-vm/src/vsock.rs:31]()

## Implementation Data Flow

The following diagram illustrates the flow from a gRPC request in the `arcbox-agent` (running in the primary guest) to the execution of a command inside a Firecracker sandbox.

```mermaid
sequenceDiagram
    participant AG as arcbox-agent (SandboxService)
    participant SM as SandboxManager (arcbox-vm)
    participant FC as Firecracker Process
    participant VA as vm-agent (Inside Sandbox)

    Note over AG, SM: Primary Guest Context
    Note over FC, VA: Sandbox Context

    AG->>SM: create_sandbox(SandboxSpec)
    SM->>SM: await_reconcile()
    SM->>SM: allocate_network()
    SM->>FC: spawn (Direct or Jailer)
    FC->>VA: Boot Kernel + Init vm-agent
    SM-->>AG: SandboxId (State: starting)
    
    VA->>VA: Listen AF_VSOCK:52
    SM->>VA: Connect + MSG_START (JSON StartCommand)
    VA->>VA: fork() + execvp(cmd)
    VA->>SM: MSG_STDOUT (Chunk)
    SM->>AG: stream RunOutput
```

**Sources:** [virt/arcbox-vm/src/sandbox/lifecycle.rs:6-136](), [virt/arcbox-vm/src/sandbox/workload.rs:118-137](), [virt/arcbox-vm/src/bin/vm-agent.rs:1-30](), [virt/arcbox-vm/src/vsock.rs:31]()

---

# Page: Sandbox gRPC Protocol (sandbox.v1)

# Sandbox gRPC Protocol (sandbox.v1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/sandbox.rs](app/arcbox-api/src/grpc/sandbox.rs)
- [app/arcbox-api/src/grpc/snapshot.rs](app/arcbox-api/src/grpc/snapshot.rs)
- [app/arcbox-cli/src/commands/sandbox.rs](app/arcbox-cli/src/commands/sandbox.rs)
- [guest/arcbox-agent/Cargo.toml](guest/arcbox-agent/Cargo.toml)
- [guest/arcbox-agent/src/agent/linux/proxy.rs](guest/arcbox-agent/src/agent/linux/proxy.rs)
- [guest/arcbox-agent/src/agent/linux/sandbox.rs](guest/arcbox-agent/src/agent/linux/sandbox.rs)
- [guest/arcbox-agent/src/agent/linux/system_info.rs](guest/arcbox-agent/src/agent/linux/system_info.rs)
- [guest/arcbox-agent/src/dns.rs](guest/arcbox-agent/src/dns.rs)
- [guest/arcbox-agent/src/dns_server.rs](guest/arcbox-agent/src/dns_server.rs)
- [guest/arcbox-agent/src/docker_events.rs](guest/arcbox-agent/src/docker_events.rs)
- [guest/arcbox-agent/src/init.rs](guest/arcbox-agent/src/init.rs)
- [guest/arcbox-agent/src/lib.rs](guest/arcbox-agent/src/lib.rs)
- [guest/arcbox-agent/src/main.rs](guest/arcbox-agent/src/main.rs)
- [guest/arcbox-agent/src/sandbox.rs](guest/arcbox-agent/src/sandbox.rs)
- [guest/arcbox-agent/src/supervisor.rs](guest/arcbox-agent/src/supervisor.rs)
- [rpc/arcbox-protocol/proto/sandbox.proto](rpc/arcbox-protocol/proto/sandbox.proto)
- [rpc/arcbox-protocol/src/generated/sandbox.v1.rs](rpc/arcbox-protocol/src/generated/sandbox.v1.rs)

</details>



This page documents the `sandbox.v1` protocol, a gRPC-based interface used by the ArcBox daemon and CLI to manage high-performance, strongly-isolated microVM sandboxes. Unlike the `MachineService`, which manages long-lived development environments, the `SandboxService` is optimized for short-lived workloads, AI agents, and untrusted code execution with sub-200ms cold boot times.

## Protocol Architecture

The sandbox protocol is divided into two primary services:
1.  **`SandboxService`**: Handles the lifecycle of sandboxes (Create, Run, Exec, Stop, Remove) and metadata inspection. [rpc/arcbox-protocol/proto/sandbox.proto:25-77]()
2.  **`SandboxSnapshotService`**: Provides primitives for checkpointing and restoring VM state to enable near-zero warm starts. [rpc/arcbox-protocol/proto/sandbox.proto:86-101]()

The protocol flows from the `abctl` CLI through the `arcbox-daemon` gRPC server, which routes requests to the `SandboxManager` located within the `arcbox-agent` running inside the primary guest VM.

### Code Entity Mapping

The following diagram illustrates how natural language concepts map to specific code entities within the protocol implementation.

**Sandbox Protocol Entity Mapping**

```mermaid
graph TD
    subgraph "Host Space (abctl / arcbox-daemon)"
        A["'abctl sandbox create'"] -- "calls" --> B["SandboxServiceClient"]
        B -- "gRPC (sandbox.proto)" --> C["SandboxServiceImpl"]
        C -- "Routes via x-machine header" --> D["AgentClient"]
    end

    subgraph "Guest Space (arcbox-agent)"
        D -- "Vsock RPC (MessageType::SandboxCreate)" --> E["SandboxService (Agent)"]
        E -- "wraps" --> F["SandboxManager (arcbox-vm)"]
        F -- "manages" --> G["Firecracker Process"]
    end

    style C stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

**Sources:** [rpc/arcbox-protocol/proto/sandbox.proto:25-82](), [app/arcbox-api/src/grpc/sandbox.rs:32-42](), [guest/arcbox-agent/src/sandbox.rs:78-93](), [guest/arcbox-agent/src/sandbox.rs:9-15]()

---

## SandboxService RPCs

The `SandboxService` defines the core lifecycle operations. Sandboxes transition through states: `starting` → `ready` → `running` → `idle` → `stopping` → `stopped`.

| RPC | Request | Response | Description |
| :--- | :--- | :--- | :--- |
| `Create` | `CreateSandboxRequest` | `CreateSandboxResponse` | Provisions a new Firecracker microVM. Returns immediately with state `starting`. [app/arcbox-api/src/grpc/sandbox.rs:46-70]() |
| `Run` | `RunRequest` | `stream RunOutput` | Runs a non-interactive command. The stream provides stdout/stderr and a final exit code. [app/arcbox-api/src/grpc/sandbox.rs:74-88]() |
| `Exec` | `stream ExecInput` | `stream ExecOutput` | Interactive bidirectional execution with TTY support and stdin streaming. [app/arcbox-api/src/grpc/sandbox.rs:92-144]() |
| `Stop` | `StopSandboxRequest` | `Empty` | Gracefully shuts down the microVM. [app/arcbox-api/src/grpc/sandbox.rs:146-167]() |
| `Remove` | `RemoveSandboxRequest` | `Empty` | Forcibly kills the VM process and cleans up resources. [app/arcbox-api/src/grpc/sandbox.rs:169-190]() |
| `Inspect` | `InspectSandboxRequest` | `SandboxInfo` | Returns detailed metadata including IP, labels, and state. [app/arcbox-api/src/grpc/sandbox.rs:192-205]() |
| `List` | `ListSandboxesRequest` | `ListSandboxesResponse` | Lists sandboxes with filtering. [app/arcbox-api/src/grpc/sandbox.rs:207-220]() |
| `Events` | `SandboxEventsRequest` | `stream SandboxEvent` | Lifecycle transition stream. [app/arcbox-api/src/grpc/sandbox.rs:222-235]() |
| `WriteFile` | `stream WriteFileRequest`| `Empty` | Streams file data into the sandbox filesystem. [app/arcbox-api/src/grpc/sandbox.rs:253-287]() |

### Data Flow: Create and RootFS Conversion

Firecracker requires an ext4 block device for the root filesystem. The `SandboxService` handles two types of rootfs inputs:
1. **Ext4 Image**: Used directly if the path points to a file. [guest/arcbox-agent/src/sandbox.rs:143-144]()
2. **Directory/Overlay**: If the path is a directory (e.g., a Docker layer), the agent uses `oci2rootfs` to convert it to an ext4 image and injects the `vm-agent` binary before booting. [guest/arcbox-agent/src/sandbox.rs:145-151]()

**Sandbox Lifecycle Flow**

```mermaid
sequenceDiagram
    participant CLI as abctl
    participant Daemon as SandboxServiceImpl
    participant Agent as SandboxService (Guest)
    participant Builder as rootfs_builder
    participant FC as Firecracker

    CLI->>Daemon: Create(CreateSandboxRequest)
    Daemon->>Agent: Create(payload)
    alt is directory
        Agent->>Builder: convert_layer_to_rootfs()
        Builder-->>Agent: ext4_path
    end
    Agent->>FC: Spawn microVM
    Agent-->>Daemon: ID + IP ("starting")
    Daemon-->>CLI: ID + IP
    
    Note over FC: VM Agent starts, registers via vsock
    
    CLI->>Daemon: Run(RunRequest)
    Daemon->>Agent: Run(payload)
    Agent->>FC: Exec via vm-agent
    FC-->>Agent: Stdout/Stderr Chunks
    Agent-->>Daemon: stream RunOutput
    Daemon-->>CLI: stream RunOutput
```

**Sources:** [guest/arcbox-agent/src/sandbox.rs:138-164](), [guest/arcbox-agent/src/rootfs_builder.rs:1-20](), [app/arcbox-api/src/grpc/sandbox.rs:46-70]()

---

## SandboxSnapshotService RPCs

This service manages VM state persistence to disk, enabling "Instant-On" capabilities.

*   **`Checkpoint`**: Captures the current memory and vCPU state of a `ready` or `idle` sandbox. The sandbox is paused, snapshotted, then resumed. [rpc/arcbox-protocol/proto/sandbox.proto:87-90]()
*   **`Restore`**: Creates a new sandbox instance from a previously created snapshot. The restored sandbox starts in `ready` state with near-zero boot time. [rpc/arcbox-protocol/proto/sandbox.proto:92-94]()

**Sources:** [rpc/arcbox-protocol/proto/sandbox.proto:83-101](), [app/arcbox-api/src/grpc/snapshot.rs:1-40]()

---

## Message Types

### CreateSandboxRequest
The primary configuration object for a new sandbox.
*   `id`: Caller-supplied unique ID for idempotency. [rpc/arcbox-protocol/src/generated/sandbox.v1.rs:62-63]()
*   `limits`: `ResourceLimits` (vCPUs and Memory in MiB). [rpc/arcbox-protocol/src/generated/sandbox.v1.rs:79-80]()
*   `rootfs`: Path to the ext4 image or overlay directory. [rpc/arcbox-protocol/src/generated/sandbox.v1.rs:73-74]()
*   `ttl_seconds`: Auto-destruction timer (0 = no limit). [rpc/arcbox-protocol/src/generated/sandbox.v1.rs:114-118]()

### ExecInput / ExecOutput
Used for bidirectional streaming in `Exec`.
*   **`ExecInput`**: A `oneof` containing `Init` (command info), `Stdin` (bytes), or `Resize` (TTY size). [rpc/arcbox-protocol/src/generated/sandbox.v1.rs:232-245]()
*   **`ExecOutput`**: A `oneof` containing `Stdout`, `Stderr`, or `Exit` (exit code). [rpc/arcbox-protocol/src/generated/sandbox.v1.rs:265-278]()

**Sources:** [rpc/arcbox-protocol/src/generated/sandbox.v1.rs:59-124](), [rpc/arcbox-protocol/src/generated/sandbox.v1.rs:218-279]()

---

## CLI Integration (`abctl sandbox`)

The `abctl` CLI implements the `sandbox` subcommand, which acts as the primary client for this protocol.

### Implementation Details
*   **Channel Establishment**: The CLI connects to the daemon via a Unix Domain Socket (UDS) using a custom `UnixConnector`. [app/arcbox-cli/src/commands/sandbox.rs:27-38]()
*   **Routing**: Every request is decorated with an `x-machine` metadata header (defaulting to `arcbox-default`) to ensure the daemon routes the gRPC call to the correct guest VM agent. [app/arcbox-cli/src/commands/sandbox.rs:42-47]()
*   **DNS Registration**: Upon successful creation, the daemon registers the sandbox IP in the host's DNS manager, allowing resolution of `<id>.arcbox.local`. [app/arcbox-api/src/grpc/sandbox.rs:61-67]()
*   **Port Exposure**: `ExposePort` allows mapping a host port to a sandbox port. The daemon binds a host listener and forwards traffic into the guest network. [app/arcbox-api/src/grpc/sandbox.rs:289-310]()

### Command Mapping
| CLI Command | RPC Called |
| :--- | :--- |
| `abctl sandbox create` | `Create` |
| `abctl sandbox ls` | `List` |
| `abctl sandbox run` | `Run` |
| `abctl sandbox exec` | `Exec` |
| `abctl sandbox stop` | `Stop` |
| `abctl sandbox rm` | `Remove` |
| `abctl sandbox cp` | `WriteFile` / `ReadFile` |
| `abctl sandbox expose` | `ExposePort` |

**Sources:** [app/arcbox-cli/src/commands/sandbox.rs:51-86](), [app/arcbox-api/src/grpc/sandbox.rs:46-310](), [guest/arcbox-agent/src/dns_server.rs:132-150]()

---

# Page: Docker Compatibility Layer

# Docker Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-docker/README.md](app/arcbox-docker/README.md)
- [app/arcbox-docker/src/api.rs](app/arcbox-docker/src/api.rs)
- [app/arcbox-docker/src/guest_query.rs](app/arcbox-docker/src/guest_query.rs)
- [app/arcbox-docker/src/handlers/build.rs](app/arcbox-docker/src/handlers/build.rs)
- [app/arcbox-docker/src/handlers/mod.rs](app/arcbox-docker/src/handlers/mod.rs)
- [app/arcbox-docker/src/handlers/proxying.rs](app/arcbox-docker/src/handlers/proxying.rs)
- [app/arcbox-docker/src/host_reconciler.rs](app/arcbox-docker/src/host_reconciler.rs)
- [app/arcbox-docker/src/lib.rs](app/arcbox-docker/src/lib.rs)
- [app/arcbox-docker/src/proxy/connector.rs](app/arcbox-docker/src/proxy/connector.rs)
- [app/arcbox-docker/src/proxy/fallback.rs](app/arcbox-docker/src/proxy/fallback.rs)
- [app/arcbox-docker/src/proxy/forward.rs](app/arcbox-docker/src/proxy/forward.rs)
- [app/arcbox-docker/src/proxy/mod.rs](app/arcbox-docker/src/proxy/mod.rs)
- [app/arcbox-docker/src/proxy/session.rs](app/arcbox-docker/src/proxy/session.rs)
- [app/arcbox-docker/src/proxy/state.rs](app/arcbox-docker/src/proxy/state.rs)
- [app/arcbox-docker/src/proxy/upgrade.rs](app/arcbox-docker/src/proxy/upgrade.rs)
- [app/arcbox-docker/src/proxy/upload.rs](app/arcbox-docker/src/proxy/upload.rs)
- [app/arcbox-docker/src/routing.rs](app/arcbox-docker/src/routing.rs)
- [app/arcbox-docker/src/server.rs](app/arcbox-docker/src/server.rs)
- [app/arcbox-docker/tests/api_handlers_mock.rs](app/arcbox-docker/tests/api_handlers_mock.rs)
- [app/arcbox-docker/tests/api_routing.rs](app/arcbox-docker/tests/api_routing.rs)
- [app/arcbox-docker/tests/proxy_integration.rs](app/arcbox-docker/tests/proxy_integration.rs)

</details>



ArcBox provides a transparent Docker compatibility layer that allows standard Docker CLI tools, SDKs, and third-party orchestrators (like Docker Compose) to interact with the ArcBox runtime as if it were a native Docker Engine. This is achieved by hosting a Docker-compatible REST API server on a local Unix socket and proxying requests into the Linux guest VM.

## Overview

The compatibility layer acts as a "Smart Proxy." While most requests are forwarded directly to the `dockerd` instance running inside the guest VM, the layer intercepts specific lifecycle events (like container starts and image builds) to manage host-side resources such as port forwarding, DNS registration, and VM activity state [app/arcbox-docker/src/lib.rs:8-12]().

### System Architecture

The following diagram illustrates how a request from the host Docker CLI flows through the compatibility layer into the guest VM.

**Docker API Request Flow**
```mermaid
graph TD
    subgraph "Host (macOS/Linux)"
        CLI["Docker CLI / SDK"]
        UDS["~/.arcbox/docker.sock"]
        
        subgraph "arcbox-docker (API Server)"
            DAS["DockerApiServer"]
            Router["Axum Router"]
            Handler["handlers::mod"]
            Connector["VsockConnector"]
        end
    end

    subgraph "Guest VM (Linux)"
        Agent["arcbox-agent"]
        Dockerd["dockerd (Moby)"]
    end

    CLI -->|HTTP over UDS| UDS
    UDS --> DAS
    DAS --> Router
    Router --> Handler
    Handler -->|Proxy via vsock| Connector
    Connector -->|virtio-vsock| Agent
    Agent -->|UDS| Dockerd
```
Sources: [app/arcbox-docker/src/server.rs:42-51](), [app/arcbox-docker/src/api.rs:43-59](), [app/arcbox-docker/src/proxy/mod.rs:1-15](), [app/arcbox-docker/src/lib.rs:26-32]()

## The Docker API Server

The `DockerApiServer` is an Axum-based HTTP server that listens on a Unix domain socket, typically located at `~/.arcbox/docker.sock` [app/arcbox-docker/src/server.rs:34-39](). 

Key responsibilities include:
*   **API Version Normalization**: Docker clients often prefix paths with versions (e.g., `/v1.43/containers/json`). The `strip_api_version_prefix` middleware normalizes these to version-less paths for internal routing while preserving the original URI for the proxy [app/arcbox-docker/src/api.rs:69-80]().
*   **Request Handling**: Handlers are categorized into container, image, and network operations. Endpoints like `POST /build` and `POST /containers/create` are handled explicitly to manage platform translation (e.g., FEX for amd64) [app/arcbox-docker/src/api.rs:109-114](), [app/arcbox-docker/src/handlers/mod.rs:1-25]().
*   **Lifecycle & Readiness**: Before proxying, the server ensures the system VM is ready via `ensure_system_vm_ready` and verifies guest `dockerd` health with a cached `_ping` [app/arcbox-docker/src/handlers/proxying.rs:20-35]().

For details on the server implementation and endpoint mapping, see [Docker API Server (arcbox-docker)](#8.1).

## Smart Proxying & Transport

ArcBox uses a sophisticated proxying mechanism to handle different types of Docker traffic while managing VM power states:

| Proxy Type | Use Case | Implementation |
| :--- | :--- | :--- |
| **Standard Proxy** | Simple GET/POST (e.g., `docker ps`, `docker inspect`) | `proxy_to_guest_stream_pooled` [app/arcbox-docker/src/proxy/forward.rs:53-61]() |
| **Streaming Upload** | Large payloads (e.g., `docker build`, `docker load`) | `proxy_streaming_upload` with backpressure [app/arcbox-docker/src/proxy/upload.rs:1-20]() |
| **Upgrade Proxy** | Interactive sessions (e.g., `docker exec -it`, `docker attach`) | `proxy_with_upgrade` for hijacked connections [app/arcbox-docker/src/proxy/upgrade.rs:1-15]() |

### Activity Tracking
To support aggressive idle memory reclamation, the proxy uses an `ActivityHook` to take an `ActivityLease` for each request [app/arcbox-docker/src/proxy/state.rs:15-28](). This prevents the VM from being ballooned or idled while a long-running operation like a `docker pull` or `docker build` is in progress [app/arcbox-docker/src/handlers/proxying.rs:71-88]().

For details on the streaming datapath and vsock integration, see [Docker Proxy & vsock Transport](#8.2).

## Platform Routing & Translation

ArcBox supports multi-architecture workloads by routing requests to the appropriate in-guest translator.

1.  **Routing Decision**: When a container is created or an image is built, the layer inspects the `platform` query parameter or JSON body [app/arcbox-docker/src/routing.rs:126-141]().
2.  **Translator Selection**: Workloads for `linux/amd64` are routed to use the `Fex` translator (x86-64 via FEX `binfmt_misc`), while `arm64` runs natively [app/arcbox-docker/src/routing.rs:67-74]().
3.  **Admission Control**: The system fails closed if an `amd64` workload is requested but the FEX runtime is not provisioned in the guest [app/arcbox-docker/src/routing.rs:111-124]().

**Code Entity Relationship: Request Routing**
```mermaid
graph LR
    subgraph "arcbox-docker (Host)"
        API["api::api_routes"]
        RB["handlers::build::build_image"]
        RD["routing::route_build"]
        PP["handlers::proxy_upload_to_system_vm"]
    end

    subgraph "arcbox-core (Runtime)"
        VM["Runtime::ensure_system_vm_ready"]
    end

    API -->|POST /build| RB
    RB -->|extracts platform| RD
    RB -->|calls| VM
    RB -->|proxies| PP
```
Sources: [app/arcbox-docker/src/api.rs:113-114](), [app/arcbox-docker/src/handlers/build.rs:18-33](), [app/arcbox-docker/src/routing.rs:135-141]()

## Host Resource Reconciliation

The compatibility layer ensures host-side state matches the guest:
*   **Host Reconciler**: A background task watches for container exits (including natural exits or OOMs) to tear down host-side port forwards and DNS entries that didn't go through an explicit `stop` API call [app/arcbox-docker/src/host_reconciler.rs:1-20]().
*   **Restart Handling**: If the System VM restarts, the `ProxyState` detects the generation change, invalidates the cached `_ping` status, and flushes the connection pool to ensure no stale vsock sessions are reused [app/arcbox-docker/src/proxy/state.rs:113-124]().

Sources:
- [app/arcbox-docker/src/server.rs:88-117]()
- [app/arcbox-docker/src/api.rs:1-60]()
- [app/arcbox-docker/src/proxy/state.rs:31-104]()
- [app/arcbox-docker/src/routing.rs:1-109]()
- [app/arcbox-docker/src/handlers/proxying.rs:1-63]()

---

# Page: Docker API Server (arcbox-docker)

# Docker API Server (arcbox-docker)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-docker/README.md](app/arcbox-docker/README.md)
- [app/arcbox-docker/src/api.rs](app/arcbox-docker/src/api.rs)
- [app/arcbox-docker/src/guest_query.rs](app/arcbox-docker/src/guest_query.rs)
- [app/arcbox-docker/src/handlers/build.rs](app/arcbox-docker/src/handlers/build.rs)
- [app/arcbox-docker/src/handlers/container/mod.rs](app/arcbox-docker/src/handlers/container/mod.rs)
- [app/arcbox-docker/src/handlers/container/tests.rs](app/arcbox-docker/src/handlers/container/tests.rs)
- [app/arcbox-docker/src/handlers/mod.rs](app/arcbox-docker/src/handlers/mod.rs)
- [app/arcbox-docker/src/handlers/network.rs](app/arcbox-docker/src/handlers/network.rs)
- [app/arcbox-docker/src/handlers/proxying.rs](app/arcbox-docker/src/handlers/proxying.rs)
- [app/arcbox-docker/src/host_reconciler.rs](app/arcbox-docker/src/host_reconciler.rs)
- [app/arcbox-docker/src/lib.rs](app/arcbox-docker/src/lib.rs)
- [app/arcbox-docker/src/proxy/connector.rs](app/arcbox-docker/src/proxy/connector.rs)
- [app/arcbox-docker/src/proxy/fallback.rs](app/arcbox-docker/src/proxy/fallback.rs)
- [app/arcbox-docker/src/proxy/forward.rs](app/arcbox-docker/src/proxy/forward.rs)
- [app/arcbox-docker/src/proxy/mod.rs](app/arcbox-docker/src/proxy/mod.rs)
- [app/arcbox-docker/src/proxy/session.rs](app/arcbox-docker/src/proxy/session.rs)
- [app/arcbox-docker/src/proxy/state.rs](app/arcbox-docker/src/proxy/state.rs)
- [app/arcbox-docker/src/proxy/upgrade.rs](app/arcbox-docker/src/proxy/upgrade.rs)
- [app/arcbox-docker/src/proxy/upload.rs](app/arcbox-docker/src/proxy/upload.rs)
- [app/arcbox-docker/src/routing.rs](app/arcbox-docker/src/routing.rs)
- [app/arcbox-docker/src/server.rs](app/arcbox-docker/src/server.rs)
- [app/arcbox-docker/tests/api_container.rs](app/arcbox-docker/tests/api_container.rs)
- [app/arcbox-docker/tests/api_container_ops.rs](app/arcbox-docker/tests/api_container_ops.rs)
- [app/arcbox-docker/tests/api_exec.rs](app/arcbox-docker/tests/api_exec.rs)
- [app/arcbox-docker/tests/api_handlers_mock.rs](app/arcbox-docker/tests/api_handlers_mock.rs)
- [app/arcbox-docker/tests/api_image.rs](app/arcbox-docker/tests/api_image.rs)
- [app/arcbox-docker/tests/api_network.rs](app/arcbox-docker/tests/api_network.rs)
- [app/arcbox-docker/tests/api_routing.rs](app/arcbox-docker/tests/api_routing.rs)
- [app/arcbox-docker/tests/api_system.rs](app/arcbox-docker/tests/api_system.rs)
- [app/arcbox-docker/tests/api_versioned.rs](app/arcbox-docker/tests/api_versioned.rs)
- [app/arcbox-docker/tests/api_volume.rs](app/arcbox-docker/tests/api_volume.rs)
- [app/arcbox-docker/tests/e2e_smoke.rs](app/arcbox-docker/tests/e2e_smoke.rs)
- [app/arcbox-docker/tests/proxy_integration.rs](app/arcbox-docker/tests/proxy_integration.rs)
- [app/arcbox-docker/tests/support/api.rs](app/arcbox-docker/tests/support/api.rs)
- [app/arcbox-docker/tests/support/mock_guest.rs](app/arcbox-docker/tests/support/mock_guest.rs)

</details>



The `arcbox-docker` crate implements a Docker Engine API compatibility layer. It provides a local Unix socket that mimics a standard Docker daemon, allowing existing tools (Docker CLI, Docker Compose, IDEs) to interact with ArcBox as if it were a native Docker installation [app/arcbox-docker/src/lib.rs:5-6](). The server acts as a "smart proxy," performing version normalization and intercepting lifecycle events to manage host-side networking and DNS.

## Server Architecture

The `DockerApiServer` is built on the Axum web framework and serves requests over a Unix domain socket, typically located at `~/.arcbox/docker.sock` [app/arcbox-docker/src/server.rs:21-39](). It uses a multi-layered middleware stack to handle API versioning and tracing before dispatching to handlers.

### API Version Normalization
Docker clients often prefix paths with a version (e.g., `/v1.43/containers/json`). To avoid duplicating routes for every API version, `arcbox-docker` uses a `strip_api_version_prefix` middleware [app/arcbox-docker/src/api.rs:69-86](). This function:
1. Detects the `/v{major}.{minor}/` prefix [app/arcbox-docker/src/api.rs:90-107]().
2. Extracts and saves the original URI into request extensions as `OriginalUri` [app/arcbox-docker/src/api.rs:79-79]().
3. Rewrites the request URI to a version-less path (e.g., `/containers/json`) [app/arcbox-docker/src/api.rs:81-83]().

This allows the Axum `Router` to define a single set of unversioned routes [app/arcbox-docker/src/api.rs:109-153]().

### Request Flow Diagram

Title: Docker API Request Flow
```mermaid
graph TD
    subgraph "Host Space"
        CLI["Docker CLI / Compose"] -- "HTTP over UDS" --> SRV["DockerApiServer"]
        SRV --> MAP["strip_api_version_prefix"]
        MAP --> TRC["trace_id_middleware"]
        TRC --> ROUTE["Axum Router"]
        
        subgraph "Handlers"
            ROUTE --> H_SYS["proxy_fallback (System/Images)"]
            ROUTE --> H_CONT["create_container / start_container"]
            ROUTE --> H_BUILD["build_image"]
        end
        
        H_CONT -- "ensure_system_vm_ready()" --> RT["arcbox_core::Runtime"]
        H_CONT --> PRX["proxy_to_system_vm"]
    end

    subgraph "Guest VM"
        PRX -- "vsock" --> AGENT["arcbox-agent"]
        AGENT -- "UDS" --> DOCKERD["dockerd"]
    end
    
    H_CONT -- "On Start/Stop" --> RECON["host_reconciler.rs"]
    RECON -- "Refresh DNS" --> DNS["GuestDnsServer"]
```
Sources: [app/arcbox-docker/src/server.rs:114-117](), [app/arcbox-docker/src/api.rs:43-59](), [app/arcbox-docker/src/handlers/mod.rs:16-26](), [app/arcbox-docker/src/proxy/fallback.rs:33-69]()

## Handlers and Smart Proxying

The server employs a "smart proxy" strategy. Ordinary Docker API requests fall through to a `proxy_fallback` handler, while endpoints requiring ArcBox-specific orchestration (like path rewriting or networking setup) are handled explicitly [app/arcbox-docker/src/handlers/mod.rs:1-5]().

### Connection Types
The server supports three distinct proxying modes:
1. **Standard Proxy**: For simple REST calls. Uses `proxy_to_guest_stream_pooled` with a reusable session pool [app/arcbox-docker/src/proxy/forward.rs:53-61]().
2. **Streaming Upload**: For large payloads like `POST /build`. Uses `proxy_streaming_upload` to apply backpressure so large contexts don't OOM the proxy [app/arcbox-docker/src/handlers/build.rs:3-5]().
3. **Upgrade/Hijack Proxy**: For interactive sessions like `docker exec` or BuildKit sessions. Uses `proxy_with_upgrade` to transition the HTTP connection into a raw stream [app/arcbox-docker/src/proxy/fallback.rs:46-52]().

### Container Lifecycle Hooks
While most data is proxied, container lifecycle events trigger additional logic in the host:

*   **`create_container`**: Resolves macOS symlinks in bind-mount paths (e.g., `/tmp` to `/private/tmp`) via `rewrite_create_body` so they land correctly on the VirtioFS share [app/arcbox-docker/src/handlers/container/mod.rs:13-18](), [app/arcbox-docker/src/handlers/container/mod.rs:51-51]().
*   **`start_container`**: After a successful start response, it calls `setup_container_networking` to establish host-side port forwarding and DNS [app/arcbox-docker/src/handlers/container/mod.rs:102-107]().
*   **`stop_container` / `kill_container`**: Triggers `stop_port_forwarding_by_id` and `deregister_dns_by_id` to clean up host resources [app/arcbox-docker/src/handlers/container/mod.rs:141-143]().

Sources: [app/arcbox-docker/src/handlers/container/mod.rs:40-147](), [app/arcbox-docker/src/proxy/fallback.rs:33-69]()

## Workload Routing & Admission

ArcBox makes placement decisions based on the requested platform. All containers run in the single Hypervisor (HV) system VM, but the execution path varies [app/arcbox-docker/src/routing.rs:3-5]().

### Runtime Translators
*   **`Native`**: Used for `linux/arm64`. No translation [app/arcbox-docker/src/routing.rs:25-25]().
*   **`Fex`**: Used for `linux/amd64`. Execution occurs via FEX `binfmt_misc` inside the HV guest [app/arcbox-docker/src/routing.rs:27-27]().

The server enforces "fail closed" behavior: if an `amd64` workload is requested but FEX is not provisioned in the guest, the request is rejected via `require_amd64_runtime` [app/arcbox-docker/src/handlers/admission.rs:14-14](), [app/arcbox-docker/src/routing.rs:111-124]().

Title: Platform Routing Logic
```mermaid
graph TD
    subgraph "RoutingDecision"
        REQ["Docker API Request"] -- "Query: platform" --> PLAT["WorkloadPlatform::parse"]
        PLAT -- "linux/amd64" --> FEX["RuntimeTranslator::Fex"]
        PLAT -- "linux/arm64" --> NAT["RuntimeTranslator::Native"]
    end

    subgraph "Admission Control"
        FEX --> ADM["is_admissible?"]
        ADM -- "FEX Missing" --> ERR["400 Bad Request"]
        ADM -- "FEX Present" --> RUN["proxy_to_system_vm"]
        NAT --> RUN
    end
```
Sources: [app/arcbox-docker/src/routing.rs:41-74](), [app/arcbox-docker/src/routing.rs:119-124](), [app/arcbox-docker/src/handlers/container/mod.rs:59-62]()

## Endpoint Readiness & Activity

The `ProxyState` manages the lifecycle of the connection to guest `dockerd`.

### Readiness Caching
To avoid a full VM/agent readiness check on every request, `ProxyState` caches the result of an HTTP `_ping` to the guest [app/arcbox-docker/src/proxy/state.rs:72-74](). This cache is invalidated if:
1.  A transport failure occurs during a proxy operation [app/arcbox-docker/src/proxy/fallback.rs:75-82]().
2.  The System VM restarts, indicated by an incremented `generation` counter [app/arcbox-docker/src/proxy/state.rs:113-124]().

### Activity Tracking
The proxy uses an `ActivityHook` to notify the `Runtime` of activity [app/arcbox-docker/src/proxy/state.rs:28-29]().
*   **`Active`**: Mutating requests (e.g., `start`, `build`, `pull`) take an `ActivityLease`. This prevents the VM from being idled or ballooned during long-running operations [app/arcbox-docker/src/proxy/state.rs:22-25]().
*   **`PassiveObservation`**: Requests like `GET /events` do not take a lease, allowing the VM to reclaim memory even if a CLI tool is permanently subscribed to events [app/arcbox-docker/src/proxy/state.rs:95-97]().

Sources: [app/arcbox-docker/src/proxy/state.rs:31-157](), [app/arcbox-docker/src/proxy/fallback.rs:41-44]()

---

# Page: Docker Proxy & vsock Transport

# Docker Proxy & vsock Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-docker/src/context/mod.rs](app/arcbox-docker/src/context/mod.rs)
- [app/arcbox-docker/src/context/tests.rs](app/arcbox-docker/src/context/tests.rs)
- [app/arcbox-docker/src/context/types.rs](app/arcbox-docker/src/context/types.rs)
- [app/arcbox-docker/src/handlers/build.rs](app/arcbox-docker/src/handlers/build.rs)
- [app/arcbox-docker/src/handlers/mod.rs](app/arcbox-docker/src/handlers/mod.rs)
- [app/arcbox-docker/src/proxy/connector.rs](app/arcbox-docker/src/proxy/connector.rs)
- [app/arcbox-docker/src/proxy/fallback.rs](app/arcbox-docker/src/proxy/fallback.rs)
- [app/arcbox-docker/src/proxy/forward.rs](app/arcbox-docker/src/proxy/forward.rs)
- [app/arcbox-docker/src/proxy/mod.rs](app/arcbox-docker/src/proxy/mod.rs)
- [app/arcbox-docker/src/proxy/session.rs](app/arcbox-docker/src/proxy/session.rs)
- [app/arcbox-docker/src/proxy/upgrade.rs](app/arcbox-docker/src/proxy/upgrade.rs)
- [app/arcbox-docker/src/proxy/upload.rs](app/arcbox-docker/src/proxy/upload.rs)
- [app/arcbox-docker/src/routing.rs](app/arcbox-docker/src/routing.rs)
- [app/arcbox-docker/tests/proxy_integration.rs](app/arcbox-docker/tests/proxy_integration.rs)
- [rpc/arcbox-transport/src/vsock/blocking.rs](rpc/arcbox-transport/src/vsock/blocking.rs)
- [rpc/arcbox-transport/src/vsock/listener.rs](rpc/arcbox-transport/src/vsock/listener.rs)
- [rpc/arcbox-transport/src/vsock/mod.rs](rpc/arcbox-transport/src/vsock/mod.rs)
- [rpc/arcbox-transport/src/vsock/stream.rs](rpc/arcbox-transport/src/vsock/stream.rs)
- [rpc/arcbox-transport/src/vsock/transport.rs](rpc/arcbox-transport/src/vsock/transport.rs)
- [virt/arcbox-vz/examples/vsock_echo.rs](virt/arcbox-vz/examples/vsock_echo.rs)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Vsock.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Vsock.swift)
- [virt/arcbox-vz/src/socket.rs](virt/arcbox-vz/src/socket.rs)

</details>



The Docker Proxy subsystem provides a high-performance, transparent bridge between the host-side Docker CLI (communicating via Unix Domain Sockets) and the `dockerd` instance running inside the ArcBox guest VM (communicating via AF_VSOCK). It handles protocol normalization, streaming uploads with backpressure, and connection hijacking for interactive sessions.

## Proxy Architecture & Guest Connection

The proxy is built on an abstraction layer that allows the `arcbox-docker` API server to remain agnostic of the underlying transport. This is critical for supporting both production (vsock) and testing (Unix) environments.

### GuestConnector Abstraction
The `GuestConnector` trait defines the interface for establishing raw byte streams to the guest [app/arcbox-docker/src/proxy/mod.rs:42-46]().
- **`VsockConnector`**: The production implementation. It uses `arcbox-core::Runtime` to retrieve the system VM's vsock port and machine name, then uses the `MachineManager` to establish the connection [app/arcbox-docker/src/proxy/connector.rs:30-76]().
- **Concurrency Control**: A `CONNECT_SEMAPHORE` limits concurrent vsock connection attempts to 8, preventing thread pool exhaustion during guest unresponsiveness [app/arcbox-docker/src/proxy/connector.rs:20-27]().
- **`GuestHttpClient`**: A pooled HTTP/1.1 client that manages reusable connections to the guest. It uses a `GuestClientConnector` to bridge hyper's URI-based requests to the underlying vsock stream [app/arcbox-docker/src/proxy/session.rs:26-49]().

### Request Routing & Translation
ArcBox routes Docker workloads based on the requested platform [app/arcbox-docker/src/routing.rs:1-13]().
- **`RuntimeTranslator`**: Decisions are made to use either `Native` (arm64) or `Fex` (x86-64 via FEX `binfmt_misc`) inside the guest [app/arcbox-docker/src/routing.rs:23-39]().
- **Admissibility**: The `is_admissible` check ensures that `amd64` workloads are only allowed if FEX is provisioned in the guest [app/arcbox-docker/src/routing.rs:119-124]().

#### Code Entity Space: Proxy Request Flow
```mermaid
graph TD
    subgraph "Host: arcbox-daemon"
        A["Docker CLI"] -- "UDS" --> B["proxy_fallback"]
        B -- "classify()" --> C["ActivityClass"]
        B -- "Upgrade?" --> D["proxy_with_upgrade"]
        B -- "Upload?" --> E["proxy_streaming_upload"]
        B -- "Standard" --> F["proxy_to_guest_stream_pooled"]
        F --> G["GuestHttpClient"]
        G -- "connect()" --> H["VsockConnector"]
    end
    
    subgraph "Guest VM"
        H -- "AF_VSOCK" --> I["VirtioSocketDevice"]
        I --> J["dockerd"]
    end

    style B fill:none,stroke-dasharray: 5 5
    style G fill:none,stroke-dasharray: 5 5
```
Sources: [app/arcbox-docker/src/proxy/fallback.rs:33-69](), [app/arcbox-docker/src/proxy/connector.rs:41-79](), [app/arcbox-docker/src/proxy/session.rs:26-38]()

## Streaming & Upload Proxy

Large payloads, such as `docker build` contexts or `docker image load` archives, require careful memory management to prevent the daemon from OOMing.

### Backpressure & Buffering
The `build_image` handler forwards `POST /build` requests through the upload-specific proxy path [app/arcbox-docker/src/handlers/build.rs:18-33]().
- **`proxy_upload_to_system_vm`**: Applies backpressure via a bounded channel so large build contexts (e.g., monorepos) don't overwhelm the proxy memory [app/arcbox-docker/src/handlers/build.rs:3-5]().
- **Platform Forwarding**: All build options (tags, platform, etc.) are forwarded verbatim to guest dockerd's BuildKit [app/arcbox-docker/src/handlers/build.rs:7-11]().

### Activity Tracking
The proxy uses `ActivityClass` (e.g., `ActiveMutation`, `PassiveObservation`) to manage VM power states [app/arcbox-docker/src/proxy/state.rs:23-24]().
- **`ensure_system_vm_ready`**: Ensures the VM is booted and `dockerd` is responsive before proxying [app/arcbox-docker/src/proxy/fallback.rs:44-44]().
- **`hold_activity_for_response`**: Keeps the VM active while a streaming response is being delivered to the client [app/arcbox-docker/src/proxy/fallback.rs:60-60]().

Sources: [app/arcbox-docker/src/handlers/build.rs:1-33](), [app/arcbox-docker/src/proxy/fallback.rs:33-69](), [app/arcbox-docker/src/proxy/mod.rs:23-25]()

## Connection Hijacking (Upgrade Proxy)

Interactive commands like `docker exec -it` or `docker attach` require "hijacking" the HTTP connection to turn it into a bidirectional raw stream.

### Manual HTTP Exchange
Unlike standard hyper-based proxying, `proxy_with_upgrade` performs a manual HTTP exchange for the guest side [app/arcbox-docker/src/proxy/upgrade.rs:1-9]().
- **`RawUpgradeRequest`**: Encodes the HTTP/1.1 request manually to ensure the vsock file descriptor stays alive and owned by the caller [app/arcbox-docker/src/proxy/upgrade.rs:24-64]().
- **`send_raw_upgrade`**: Writes the encoded request to the `VsockStream` and parses the response headers [app/arcbox-docker/src/proxy/upgrade.rs:71-119]().
- **Bidirectional Bridge**: Once the `101 Switching Protocols` status is confirmed, the proxy bridges the client and guest streams using `tokio::io::copy_bidirectional` [app/arcbox-docker/src/proxy/upgrade.rs:205-207]().

### BuildKit & gRPC
BuildKit sessions (used for secrets and SSH forwarding) also use this upgrade path. The proxy handles the gRPC/h2c upgrade handshake by relaying the `Upgrade: h2c` headers [app/arcbox-docker/src/proxy/upgrade.rs:1-8]().

Sources: [app/arcbox-docker/src/proxy/upgrade.rs:1-212](), [app/arcbox-docker/tests/proxy_integration.rs:186-209]()

## Transport Layer: arcbox-transport

The `arcbox-transport` crate provides the low-level vsock and unix stream abstractions used by both the Docker proxy and the Guest Agent RPC.

### VsockStream & Shutdown
The `VsockStream` wraps pollable file descriptors and provides a unified interface for async I/O [app/arcbox-docker/src/proxy/mod.rs:28-29]().
- **`VsockShutdown`**: Controls whether the vsock connection is fully closed or just the write-half is shut down on drop [app/arcbox-docker/src/proxy/connector.rs:104-104]().

### Blocking Vsock Transport
For host-side probe paths that cannot use Tokio (e.g., early startup checks), `BlockingVsockTransport` provides a `libc::poll`-based implementation [rpc/arcbox-transport/src/vsock/blocking.rs:1-9]().
- **`poll_ready`**: Enforces deadlines using `libc::poll` to prevent indefinite blocking [rpc/arcbox-transport/src/vsock/blocking.rs:111-154]().
- **Framing**: Implements a 4-byte big-endian length prefix wire format [rpc/arcbox-transport/src/vsock/blocking.rs:71-87]().

#### Code Entity Mapping: Vsock Communication
```mermaid
classDiagram
    class VirtioSocketDevice {
        +connect_blocking(port, timeout)
    }
    class VsockConnector {
        +connect() Future
    }
    class VsockStream {
        +from_fd_with_shutdown(fd, mode)
    }
    class BlockingVsockTransport {
        +send(data, deadline)
        +recv(deadline)
    }

    VsockConnector ..> VirtioSocketDevice : uses via MachineManager
    VsockConnector ..> VsockStream : creates
    VirtioSocketDevice ..> BlockingVsockTransport : used by probes
```
Sources: [virt/arcbox-vz/src/socket.rs:111-136](), [app/arcbox-docker/src/proxy/connector.rs:30-41](), [rpc/arcbox-transport/src/vsock/blocking.rs:27-41]()

## Port Bindings Relay

When a container starts with published ports (e.g., `-p 8080:80`), the system must reconcile host-side listeners.

1. **Detection**: The guest agent monitors `dockerd` events.
2. **Notification**: When port changes occur, the agent sends a `PortBindingsChanged` notification via the vsock RPC interface.
3. **Host Reconciliation**: The `InboundListenerManager` (in `arcbox-net`) opens the corresponding ports on the host and bridges them to the guest's internal network stack.

Sources: [app/arcbox-docker/src/handlers/container.rs:22-25](), [virt/arcbox-vz/src/socket.rs:1-23]()

---

# Page: gRPC API Layer

# gRPC API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/mod.rs](app/arcbox-api/src/grpc/mod.rs)
- [app/arcbox-api/src/lib.rs](app/arcbox-api/src/lib.rs)
- [app/arcbox-daemon/src/services.rs](app/arcbox-daemon/src/services.rs)
- [app/arcbox-docker-tools/Cargo.toml](app/arcbox-docker-tools/Cargo.toml)
- [rpc/arcbox-grpc/Cargo.toml](rpc/arcbox-grpc/Cargo.toml)
- [rpc/arcbox-grpc/build.rs](rpc/arcbox-grpc/build.rs)
- [rpc/arcbox-grpc/src/lib.rs](rpc/arcbox-grpc/src/lib.rs)
- [rpc/arcbox-protocol/Cargo.toml](rpc/arcbox-protocol/Cargo.toml)
- [rpc/arcbox-protocol/build.rs](rpc/arcbox-protocol/build.rs)
- [rpc/arcbox-protocol/proto/stats.proto](rpc/arcbox-protocol/proto/stats.proto)
- [rpc/arcbox-transport/Cargo.toml](rpc/arcbox-transport/Cargo.toml)
- [runtime/arcbox-container/Cargo.toml](runtime/arcbox-container/Cargo.toml)

</details>



The **gRPC API Layer** serves as the primary communication backbone between the `arcbox-daemon` background process and its various clients, including the `abctl` CLI and the ArcBox Desktop application. This layer abstracts the complexity of the underlying virtualization and container runtimes into a unified, typed interface.

The API is served over a Unix Domain Socket (UDS) by the daemon, ensuring secure and performant local communication without the overhead of network stacks or port collisions.

### System Architecture Overview

The following diagram illustrates how the gRPC layer bridges the user-facing CLI/App with the internal orchestration logic within `arcbox-daemon`.

**gRPC Communication Flow**
```mermaid
graph TD
    subgraph "Client Space"
        [abctl-CLI]
        [ArcBox-Desktop]
    end

    subgraph "Daemon Space (arcbox-daemon)"
        direction TB
        [tonic-Server] -- "serves" --> [UnixListenerStream]
        
        subgraph "arcbox-api (Implementations)"
            [MachineServiceImpl]
            [SystemServiceImpl]
            [SandboxServiceImpl]
            [MigrationServiceImpl]
            [StatsServiceImpl]
        end
        
        subgraph "arcbox-core (Orchestration)"
            [SharedRuntime] -- "OnceLock" --> [Runtime]
        end
    end

    [abctl-CLI] -- "gRPC over UDS" --> [tonic-Server]
    [ArcBox-Desktop] -- "gRPC over UDS" --> [tonic-Server]
    
    [tonic-Server] --> [MachineServiceImpl]
    [tonic-Server] --> [SystemServiceImpl]
    [tonic-Server] --> [SandboxServiceImpl]
    
    [MachineServiceImpl] -- "awaits" --> [SharedRuntime]
    [SystemServiceImpl] -- "reads" --> [SetupState]
    [SandboxServiceImpl] -- "awaits" --> [SharedRuntime]
```
**Sources:** [app/arcbox-daemon/src/services.rs:40-114](), [app/arcbox-api/src/lib.rs:1-35](), [app/arcbox-api/src/grpc/mod.rs:58-76]()

---

### Protocol Definitions (arcbox-protocol & arcbox-grpc)

The API is defined using Protocol Buffers (proto3). These definitions are categorized into functional services that manage different aspects of the ArcBox ecosystem.

*   **MachineService**: Manages the lifecycle of persistent Virtual Machines (Linux and macOS) [rpc/arcbox-grpc/src/lib.rs:48-50]().
*   **SystemService**: Provides daemon-level metadata, versioning, and `SetupPhase` status tracking [app/arcbox-api/src/lib.rs:30-30]().
*   **SandboxService**: Specialized for high-density, short-lived microVMs (Firecracker-based) [rpc/arcbox-grpc/src/lib.rs:59-60]().
*   **MigrationService**: Handles the logic for importing data and configurations from Docker Desktop or OrbStack [rpc/arcbox-grpc/src/lib.rs:51-51]().
*   **StatsService**: Streams machine-level resource samples (CPU/Memory) derived from the guest agent [rpc/arcbox-protocol/proto/stats.proto:13-22]().
*   **IconService**: Utility for fetching branding icons for container images [app/arcbox-api/src/grpc/mod.rs:18-18]().

For details on the message structures and generated Rust code, see [Protocol Definitions (arcbox-protocol & arcbox-grpc)](#9.1).

**Sources:** [rpc/arcbox-protocol/build.rs:22-33](), [rpc/arcbox-grpc/src/lib.rs:69-89]()

---

### gRPC Service Implementations (arcbox-api)

The `arcbox-api` crate provides the concrete logic for the services defined in the protocol layer. These implementations act as wrappers around the `arcbox-core::Runtime`.

#### Key Implementation Patterns
*   **Shared Runtime State**: Services use `SharedRuntime` (a `OnceLock<Arc<Runtime>>`). Because the gRPC server starts before the VM is fully ready, RPC methods call `ready()` and return `UNAVAILABLE` until the runtime is initialized [app/arcbox-api/src/grpc/mod.rs:58-76]().
*   **Setup Status Tracking**: `SystemServiceImpl` monitors `SetupState` to report progress on tasks like Docker socket linking and network route installation [app/arcbox-api/src/system.rs:39-39]().
*   **macOS Blocking Tasks**: On macOS, `run_macos_blocking` is used to execute `!Send` `Virtualization.framework` operations on a dedicated thread, satisfying tonic's `Send` requirement for service futures [app/arcbox-api/src/grpc/mod.rs:32-56]().
*   **Server Reflection**: The daemon registers the `FILE_DESCRIPTOR_SET` to enable gRPC reflection (v1 and v1alpha), allowing tools like `grpcurl` to interact with the API without manual proto loading [app/arcbox-daemon/src/services.rs:77-84]().

For details on the internal logic and state tracking, see [gRPC Service Implementations (arcbox-api)](#9.2).

**Sources:** [app/arcbox-daemon/src/services.rs:3-5](), [app/arcbox-api/src/grpc/mod.rs:1-25]()

---

### Client Connectivity

Clients connect to the daemon using a custom `UnixConnector`. Since standard gRPC libraries default to TCP, ArcBox implements a `tower::Service` wrapper to facilitate communication over the Unix socket located at `ctx.layout.grpc_socket`.

**Client Connection Mapping**
```mermaid
classDiagram
    class MachineServiceClient {
        +list(ListMachinesRequest)
        +create(CreateMachineRequest)
        +start(StartMachineRequest)
    }
    class UnixListenerStream {
        +incoming: UnixListener
    }
    class ServerBuilder {
        +add_service(MachineServiceServer)
        +serve_with_incoming_shutdown(incoming, shutdown)
    }

    MachineServiceClient ..> UnixListenerStream : connects to UDS
    ServerBuilder ..> MachineServiceClient : provides methods
    ServerBuilder ..> UnixListenerStream : consumes stream
```
**Sources:** [app/arcbox-daemon/src/services.rs:44-55](), [rpc/arcbox-grpc/src/lib.rs:18-35]()

| Component | Responsibility | Location |
| :--- | :--- | :--- |
| **`arcbox-protocol`** | Raw `.proto` files and `prost` generated message types. | `rpc/arcbox-protocol` |
| **`arcbox-grpc`** | Generated `tonic` clients, server traits, and `FILE_DESCRIPTOR_SET`. | `rpc/arcbox-grpc` |
| **`arcbox-api`** | Concrete implementations of the gRPC service traits. | `app/arcbox-api` |
| **`arcbox-daemon`** | Orchestrates server startup and UDS binding. | `app/arcbox-daemon/src/services.rs` |

**Sources:** [rpc/arcbox-protocol/build.rs:1-63](), [rpc/arcbox-grpc/build.rs:1-50](), [app/arcbox-api/src/lib.rs:1-40]()

---

# Page: Protocol Definitions (arcbox-protocol & arcbox-grpc)

# Protocol Definitions (arcbox-protocol & arcbox-grpc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/machine.rs](app/arcbox-api/src/grpc/machine.rs)
- [app/arcbox-api/src/grpc/mod.rs](app/arcbox-api/src/grpc/mod.rs)
- [app/arcbox-api/src/lib.rs](app/arcbox-api/src/lib.rs)
- [app/arcbox-cli/src/commands/machine.rs](app/arcbox-cli/src/commands/machine.rs)
- [app/arcbox-core/src/event.rs](app/arcbox-core/src/event.rs)
- [app/arcbox-core/src/machine/tests.rs](app/arcbox-core/src/machine/tests.rs)
- [app/arcbox-daemon/src/services.rs](app/arcbox-daemon/src/services.rs)
- [app/arcbox-docker-tools/Cargo.toml](app/arcbox-docker-tools/Cargo.toml)
- [common/arcbox-pty/Cargo.toml](common/arcbox-pty/Cargo.toml)
- [common/arcbox-pty/src/lib.rs](common/arcbox-pty/src/lib.rs)
- [guest/arcbox-agent/src/agent/linux/machine_exec.rs](guest/arcbox-agent/src/agent/linux/machine_exec.rs)
- [rpc/arcbox-grpc/Cargo.toml](rpc/arcbox-grpc/Cargo.toml)
- [rpc/arcbox-grpc/build.rs](rpc/arcbox-grpc/build.rs)
- [rpc/arcbox-grpc/src/lib.rs](rpc/arcbox-grpc/src/lib.rs)
- [rpc/arcbox-protocol/Cargo.toml](rpc/arcbox-protocol/Cargo.toml)
- [rpc/arcbox-protocol/build.rs](rpc/arcbox-protocol/build.rs)
- [rpc/arcbox-protocol/proto/machine.proto](rpc/arcbox-protocol/proto/machine.proto)
- [rpc/arcbox-protocol/proto/stats.proto](rpc/arcbox-protocol/proto/stats.proto)
- [rpc/arcbox-protocol/src/generated/arcbox.v1.rs](rpc/arcbox-protocol/src/generated/arcbox.v1.rs)
- [rpc/arcbox-transport/Cargo.toml](rpc/arcbox-transport/Cargo.toml)
- [runtime/arcbox-container/Cargo.toml](runtime/arcbox-container/Cargo.toml)

</details>



This page documents the communication protocols used throughout the ArcBox ecosystem. ArcBox relies on **gRPC** and **Protocol Buffers (protobuf)** for host-to-daemon, host-to-guest, and daemon-to-sandbox communication. These definitions are centralized in the `rpc/` directory to ensure type safety across the Rust workspace.

## Architecture Overview

The protocol layer is divided into two primary crates:
1.  **`arcbox-protocol`**: Contains the raw `.proto` definition files and the generated Rust message structures via `prost` [rpc/arcbox-protocol/src/generated/arcbox.v1.rs:1-5]().
2.  **`arcbox-grpc`**: Contains the `tonic`-generated client and server traits and implementations [rpc/arcbox-grpc/src/lib.rs:1-5]().

### Data Flow and Service Mapping

The following diagram illustrates how different system components utilize the protocol definitions to communicate.

**Protocol Service Mapping**
```mermaid
graph TD
    subgraph "Host Space (CLI/App)"
        [abctl]
        [ArcBox_Desktop]
    end

    subgraph "arcbox-daemon"
        [MachineServiceImpl]
        [SystemServiceImpl]
        [SandboxServiceImpl]
        [MigrationServiceImpl]
        [MacosServiceImpl]
    end

    subgraph "Linux Guest VM"
        [arcbox-agent]
    end

    subgraph "MicroVM (Firecracker)"
        [vm-agent]
    end

    [abctl] -- "MachineService (gRPC/UDS)" --> [MachineServiceImpl]
    [ArcBox_Desktop] -- "SystemService (gRPC/UDS)" --> [SystemServiceImpl]
    [MachineServiceImpl] -- "AgentService (gRPC/Vsock)" --> [arcbox-agent]
    [SandboxServiceImpl] -- "SandboxService (gRPC/Vsock)" --> [vm-agent]
    [abctl] -- "MacosService (gRPC/UDS)" --> [MacosServiceImpl]

    style [arcbox-daemon] stroke-dasharray: 5 5
```
Sources: [rpc/arcbox-grpc/src/lib.rs:7-14](), [app/arcbox-api/src/lib.rs:1-28](), [app/arcbox-daemon/src/services.rs:59-72]()

---

## Core Service Definitions (`api.proto` & `machine.proto`)

The `api.proto` and `machine.proto` files define the primary interface between the ArcBox host daemon and its clients (CLI/Desktop app).

### MachineService
Manages the lifecycle of Linux Virtual Machines. It provides operations for creating, starting, stopping, and inspecting machines [rpc/arcbox-protocol/proto/machine.proto:19-65]().
*   **Key RPCs**: `Create`, `Start`, `Stop`, `Remove`, `List`, `Inspect`.
*   **Specialized RPCs**: `Ping` and `GetSystemInfo` are pass-through calls that the daemon forwards to the `arcbox-agent` inside the guest [app/arcbox-api/src/grpc/machine.rs:246-265]().
*   **Execution**: `Exec` (non-interactive) and `ExecSession` (interactive PTY) allow running commands directly in the machine [rpc/arcbox-protocol/proto/machine.proto:48-54]().

### SystemService
Provides daemon-level status and versioning.
*   **`GetSetupStatus`**: Returns the current `SetupStatus` of the daemon.
*   **`WatchSetupStatus`**: A server-side stream that pushes updates whenever the `SetupPhase` changes (e.g., from `Creating` to `Running`) [app/arcbox-api/src/system.rs:34-34]().

### Network & Volume Services
*   **`NetworkService`**: Manages Docker-compatible networks, including IPAM (IP Address Management) configurations [rpc/arcbox-protocol/src/generated/arcbox.v1.rs:93-113]().
*   **`VolumeService`**: Handles persistent storage volume lifecycle [rpc/arcbox-grpc/src/lib.rs:89-89]().

### IconService
A specialized service used by the Desktop UI to resolve container image icons from various registries (Docker Hub, GHCR) [app/arcbox-daemon/src/services.rs:72-72]().

Sources: [rpc/arcbox-protocol/proto/machine.proto:1-65](), [app/arcbox-api/src/grpc/machine.rs:47-65](), [rpc/arcbox-protocol/src/generated/arcbox.v1.rs:93-156]()

---

## Guest Communication (`agent.proto` & `sandbox.proto`)

### AgentService
The `AgentService` defines the protocol for the `arcbox-agent` running as PID 1 in the Linux guest. It communicates with the host over `virtio-vsock` [rpc/arcbox-grpc/src/lib.rs:71-71]().

| RPC | Description |
| :--- | :--- |
| `Ping` | Connectivity check and version reporting [rpc/arcbox-protocol/proto/machine.proto:102-107](). |
| `GetSystemInfo` | Returns kernel version, OS details, memory usage, and IP addresses [rpc/arcbox-protocol/proto/machine.proto:110-133](). |
| `Exec` | Handles machine-level command execution in the guest's mount namespace [guest/arcbox-agent/src/agent/linux/machine_exec.rs:27-36](). |

### SandboxService (`sandbox.v1`)
Used for Firecracker-based microVMs. This protocol supports rapid lifecycle events and snapshotting [rpc/arcbox-grpc/src/lib.rs:57-67]().
*   **`SandboxService`**: `Create`, `Run`, `Exec`, `Stop`, `Remove`.
*   **`SandboxSnapshotService`**: `Checkpoint`, `Restore`.

Sources: [rpc/arcbox-grpc/src/lib.rs:57-67](), [rpc/arcbox-protocol/proto/machine.proto:96-133](), [guest/arcbox-agent/src/agent/linux/machine_exec.rs:1-16]()

---

## Implementation Details

### Rust Code Generation
The project uses `tonic-prost-build` in a `build.rs` script to compile `.proto` files into Rust code.
*   **Attributes**: Generated structs include `serde` derives for JSON compatibility and use `camelCase` for field names [rpc/arcbox-protocol/src/generated/arcbox.v1.rs:3-6]().
*   **Mapping**: The build script maps the `.arcbox.v1` package to `::arcbox_protocol::v1` types to maintain clean crate boundaries [rpc/arcbox-grpc/build.rs:30-36]().
*   **Reflection**: The build script emits a file descriptor set (`arcbox_descriptor.bin`) used for gRPC server reflection, allowing tools like `grpcurl` to discover the API [rpc/arcbox-grpc/build.rs:25-31]().

### Transport: gRPC over Unix Domain Sockets (UDS)
The `abctl` CLI connects to the daemon using a custom `UnixConnector`. This allows `tonic` (which usually expects TCP) to communicate over the daemon's UDS socket located at `~/.arcbox/run/grpc.sock`.

**CLI to Daemon Connection Flow**
```mermaid
sequenceDiagram
    participant CLI as "abctl (MachineCommands)"
    participant UC as "UnixConnector"
    participant DS as "UnixStream (grpc.sock)"
    participant SVC as "MachineServiceImpl"

    CLI->>UC: call(uri)
    UC->>DS: connect(socket_path)
    DS-->>UC: UnixStream
    UC-->>CLI: TokioIo<UnixStream>
    CLI->>SVC: list(ListMachinesRequest)
    SVC-->>CLI: ListMachinesResponse
```
Sources: [app/arcbox-cli/src/commands/machine.rs:43-69](), [app/arcbox-daemon/src/services.rs:40-57](), [rpc/arcbox-grpc/src/lib.rs:20-35]()

### Common Types (`common.proto`)
Standardized types used across all services:
*   **`Timestamp`**: Seconds and nanoseconds since Unix epoch [rpc/arcbox-protocol/src/generated/arcbox.v1.rs:11-18]().
*   **`KeyValue`**: Generic string map for labels and env vars [rpc/arcbox-protocol/src/generated/arcbox.v1.rs:23-28]().
*   **`Mount`**: Specification for host-to-guest directory sharing, including `source`, `target`, and `readonly` flags [rpc/arcbox-protocol/src/generated/arcbox.v1.rs:33-46]().
*   **`PortBinding`**: Mapping between `container_port` and `host_port` [rpc/arcbox-protocol/src/generated/arcbox.v1.rs:51-64]().

Sources: [rpc/arcbox-protocol/src/generated/arcbox.v1.rs:1-88](), [rpc/arcbox-grpc/build.rs:49-49]()

---

# Page: gRPC Service Implementations (arcbox-api)

# gRPC Service Implementations (arcbox-api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/Cargo.toml](app/arcbox-api/Cargo.toml)
- [app/arcbox-api/src/grpc/sandbox.rs](app/arcbox-api/src/grpc/sandbox.rs)
- [app/arcbox-api/src/grpc/stats.rs](app/arcbox-api/src/grpc/stats.rs)
- [app/arcbox-api/src/system.rs](app/arcbox-api/src/system.rs)
- [app/arcbox-api/tests/icon_test.rs](app/arcbox-api/tests/icon_test.rs)
- [app/arcbox-cli/src/commands/sandbox.rs](app/arcbox-cli/src/commands/sandbox.rs)
- [app/arcbox-core/src/runtime/assets.rs](app/arcbox-core/src/runtime/assets.rs)
- [app/arcbox-core/src/runtime/kubeconfig.rs](app/arcbox-core/src/runtime/kubeconfig.rs)
- [app/arcbox-core/src/runtime/tests.rs](app/arcbox-core/src/runtime/tests.rs)
- [app/arcbox-docker/Cargo.toml](app/arcbox-docker/Cargo.toml)
- [guest/arcbox-agent/src/agent/linux/proxy.rs](guest/arcbox-agent/src/agent/linux/proxy.rs)
- [guest/arcbox-agent/src/agent/linux/sandbox.rs](guest/arcbox-agent/src/agent/linux/sandbox.rs)
- [guest/arcbox-agent/src/agent/linux/stats.rs](guest/arcbox-agent/src/agent/linux/stats.rs)
- [guest/arcbox-agent/src/agent/linux/system_info.rs](guest/arcbox-agent/src/agent/linux/system_info.rs)
- [guest/arcbox-agent/src/stats.rs](guest/arcbox-agent/src/stats.rs)
- [rpc/arcbox-protocol/proto/api.proto](rpc/arcbox-protocol/proto/api.proto)
- [rpc/arcbox-protocol/proto/sandbox.proto](rpc/arcbox-protocol/proto/sandbox.proto)
- [rpc/arcbox-protocol/src/generated/sandbox.v1.rs](rpc/arcbox-protocol/src/generated/sandbox.v1.rs)
- [tests/e2e/Cargo.toml](tests/e2e/Cargo.toml)
- [tests/e2e/README.md](tests/e2e/README.md)
- [tests/e2e/src/bin/hv_e2e.rs](tests/e2e/src/bin/hv_e2e.rs)
- [tests/e2e/src/boot_assets.rs](tests/e2e/src/boot_assets.rs)
- [tests/e2e/src/lib.rs](tests/e2e/src/lib.rs)
- [tests/e2e/tests/stats_watch.rs](tests/e2e/tests/stats_watch.rs)
- [xtask/src/commands/e2e.rs](xtask/src/commands/e2e.rs)

</details>



The `arcbox-api` crate provides the concrete implementations of the gRPC services defined in the ArcBox protocol. These services act as the primary interface between the `arcbox-daemon` and external clients such as the `abctl` CLI and the ArcBox Desktop application.

## Overview and Architecture

The `arcbox-api` layer bridges high-level gRPC requests to the internal `Runtime` state managed by `arcbox-core`. It handles request validation, error mapping from internal types to gRPC status codes, and asynchronous stream management for status and resource updates [app/arcbox-api/Cargo.toml:1-29]().

### Shared Runtime State
Because gRPC services are registered with the `tonic` server during the early phases of the daemon startup (before the virtualization runtime is fully initialized), `arcbox-api` uses a `SharedRuntime` handle [app/arcbox-api/src/grpc/mod.rs:31]().

- **`SharedRuntime`**: An `Arc<OnceLock<Arc<Runtime>>>` that allows services to be instantiated before the `Runtime` exists [app/arcbox-api/src/grpc/mod.rs:31]().
- **`ready()` extension**: An extension trait on `SharedRuntime` that returns the active `Runtime` or a `gRPC UNAVAILABLE` status if the daemon is still in the setup/boot phase [app/arcbox-api/src/grpc/mod.rs:34-44]().

### Service Interaction Map

The following diagram illustrates how the gRPC service implementations interact with the core runtime and the guest agent.

Title: gRPC Service Data Flow
```mermaid
graph TD
    subgraph "Client Space"
        CLI["abctl CLI"]
        App["Desktop App"]
    end

    subgraph "arcbox-api (Host Daemon)"
        MSI["MachineServiceImpl"]
        SSI["SystemServiceImpl"]
        SBI["SandboxServiceImpl"]
        Shared["SharedRuntime (OnceLock)"]
    end

    subgraph "arcbox-core"
        RT["Runtime"]
        MM["MachineManager"]
        AC["AgentClient (Vsock)"]
    end

    CLI -->|gRPC over UDS| MSI
    App -->|WatchSetupStatus| SSI
    MSI -->|ready| Shared
    SBI -->|ready| Shared
    Shared -->|contains| RT
    RT --> MM
    MSI -->|get_agent| RT
    SBI -->|get_agent| RT
    RT --> AC
    AC -->|V2 Protocol| GuestAgent["Guest Agent (PID 1)"]
```
Sources: [app/arcbox-api/src/grpc/mod.rs:26-44](), [app/arcbox-api/src/grpc/machine.rs:18-28](), [app/arcbox-api/src/grpc/sandbox.rs:32-42]().

---

## Machine Service (`MachineServiceImpl`)

The `MachineServiceImpl` manages the lifecycle of virtual machines and provides a pass-through mechanism to communicate with the `arcbox-agent` running inside the guest [app/arcbox-api/src/grpc/machine.rs:17-20]().

### Key Operations
- **`create`**: Converts gRPC `CreateMachineRequest` (using bytes/standard units) into internal `MachineConfig` and invokes `MachineManager::create` [app/arcbox-api/src/grpc/machine.rs:32-78]().
- **`start`/`stop`/`remove`**: Directly orchestrates VM lifecycle states via the `MachineManager` [app/arcbox-api/src/grpc/machine.rs:80-121]().
- **`ping`/`get_system_info`**: These methods retrieve an `AgentClient` from the `Runtime` for the specified machine and forward the RPC call over the vsock transport to the guest [app/arcbox-api/src/grpc/machine.rs:196-221]().

Sources: [app/arcbox-api/src/grpc/machine.rs:1-221]().

---

## Sandbox Service (`SandboxServiceImpl`)

The `SandboxServiceImpl` manages short-lived, isolated microVMs. Unlike standard machines, sandboxes are often used for single workloads but can persist across multiple `Run` calls [rpc/arcbox-protocol/proto/sandbox.proto:3-7]().

### Workload Execution
- **`run`**: Executes a command and streams output. The stream terminates with a `RunOutput` message where `done: true` [app/arcbox-api/src/grpc/sandbox.rs:74-88]().
- **`exec`**: Provides interactive access with full stdin support and TTY resizing [app/arcbox-api/src/grpc/sandbox.rs:92-144](). It uses a `tokio::sync::mpsc::channel` to relay stdin/resize events to the core layer [app/arcbox-api/src/grpc/sandbox.rs:118-134]().
- **DNS Registration**: Upon successful creation, the service registers the sandbox ID with the host's DNS manager so that `sandbox-id.arcbox.local` resolves to the sandbox's pre-allocated IP [app/arcbox-api/src/grpc/sandbox.rs:61-67]().

Sources: [app/arcbox-api/src/grpc/sandbox.rs:32-144](), [rpc/arcbox-protocol/proto/sandbox.proto:1-77]().

---

## System Service and Setup Tracking

The `SystemServiceImpl` provides metadata about the host environment and tracks the initialization progress of the ArcBox daemon [app/arcbox-api/src/system.rs:108-115]().

### SetupState Tracking
The daemon maintains a `SetupState` using a `tokio::sync::watch` channel to track critical initialization milestones [app/arcbox-api/src/system.rs:27-46]():
- `docker_socket_linked`: Whether the ArcBox Unix socket is correctly symlinked to the standard Docker socket path [app/arcbox-api/src/system.rs:73-75]().
- `route_installed`: Whether the necessary network routes have been injected by the privileged helper [app/arcbox-api/src/system.rs:77-79]().
- `docker_tools_installed`: Whether the required guest binaries (dockerd, k3s) have been verified/downloaded [app/arcbox-api/src/system.rs:85-88]().

### WatchSetupStatus Stream
The `WatchSetupStatus` RPC returns a stream of `SetupStatus` updates [app/arcbox-api/src/system.rs:238-246](). The server pushes a new message whenever the `SetupPhase` (e.g., `Initializing`, `StartingVm`, `Ready`, `Failed`) changes [app/arcbox-api/src/system.rs:49-65]().

### Diagnostics and Hypervisor Control
- **`GetVirtioDebug`**: Dumps a diagnostic snapshot of the System VM's virtio devices, including per-queue kick counters and ring indices. This is supported only for the custom-VMM (HV) backend [app/arcbox-api/src/system.rs:273-294]().
- **`SetSystemVmBackend`**: Persistently switches the System VM between `HV` (Hypervisor.framework) and `VZ` (Virtualization.framework) [app/arcbox-api/src/system.rs:259-271]().

Sources: [app/arcbox-api/src/system.rs:1-294](), [rpc/arcbox-protocol/proto/api.proto:169-221]().

---

## Icon Service (`IconServiceImpl`)

The `IconServiceImpl` integrates with the `dimicon` crate to provide image-specific icons for the UI, resolving container image names (FQINs) to visual assets [app/arcbox-api/Cargo.toml:28]().

### Resolution Logic
The service attempts to resolve icons from multiple sources in order:
1. **Docker Official**: Icons for top-level images like `nginx` or `postgres`.
2. **Docker Hub Org**: Gravatars or logos for organizations.
3. **GHCR**: GitHub Container Registry avatars.

Sources: [app/arcbox-api/tests/icon_test.rs:1-68]().

---

## gRPC over Unix Domain Sockets (UDS)

ArcBox uses UDS for all local gRPC communication. The `UnixConnector` implementation enables `tonic` to connect to these paths.

Title: gRPC Transport Entity Map
```mermaid
classDiagram
    class UnixConnector {
        +PathBuf socket_path
        +call(Uri uri) Future
    }
    class MachineServiceClient {
        +list(ListMachinesRequest)
        +start(StartMachineRequest)
    }
    class Endpoint {
        +connect_with_connector(Connector)
    }

    MachineServiceClient --> Endpoint : uses
    Endpoint --> UnixConnector : invokes
    UnixConnector ..> UnixStream : creates [tokio::net::UnixStream]
```

### Implementation Details
- **`UnixConnector`**: Implements `tower::Service<Uri>`, ignoring the URI and instead opening a `tokio::net::UnixStream` to the configured `socket_path`.
- **`connect_unix`**: A helper used in E2E tests to establish a channel to the daemon's gRPC socket [tests/e2e/src/daemon.rs:17]().

Sources: [tests/e2e/tests/stats_watch.rs:136-137](), [app/arcbox-api/src/lib.rs:1-38]().

---

## Error Mapping

The `ApiError` type centralizes error handling for the API layer, providing a mapping from internal errors to standard gRPC `tonic::Status` codes [app/arcbox-api/src/error.rs:1-31]().

| Internal Error | gRPC Status Code |
| :--- | :--- |
| `CommonError::NotFound` | `NOT_FOUND` |
| `CommonError::Config` | `INVALID_ARGUMENT` |
| `CommonError::AlreadyExists` | `ALREADY_EXISTS` |
| `CommonError::InvalidState` | `FAILED_PRECONDITION` |
| `CommonError::Timeout` | `DEADLINE_EXCEEDED` |
| `CommonError::PermissionDenied` | `PERMISSION_DENIED` |

Sources: [app/arcbox-api/src/grpc/sandbox.rs:86](), [app/arcbox-api/src/grpc/machine.rs:55]().

---

# Page: Container & OCI Runtime

# Container & OCI Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/machine.rs](app/arcbox-api/src/grpc/machine.rs)
- [app/arcbox-cli/src/commands/boot.rs](app/arcbox-cli/src/commands/boot.rs)
- [app/arcbox-cli/src/commands/machine.rs](app/arcbox-cli/src/commands/machine.rs)
- [app/arcbox-core/src/container_backend/guest_docker.rs](app/arcbox-core/src/container_backend/guest_docker.rs)
- [app/arcbox-core/src/event.rs](app/arcbox-core/src/event.rs)
- [app/arcbox-core/src/machine/tests.rs](app/arcbox-core/src/machine/tests.rs)
- [common/arcbox-pty/Cargo.toml](common/arcbox-pty/Cargo.toml)
- [common/arcbox-pty/src/lib.rs](common/arcbox-pty/src/lib.rs)
- [guest/arcbox-agent/src/agent/linux/machine_exec.rs](guest/arcbox-agent/src/agent/linux/machine_exec.rs)
- [rpc/arcbox-protocol/proto/machine.proto](rpc/arcbox-protocol/proto/machine.proto)
- [rpc/arcbox-protocol/src/generated/arcbox.v1.rs](rpc/arcbox-protocol/src/generated/arcbox.v1.rs)

</details>



The Container and OCI Runtime layer provides the host-side orchestration for running containerized workloads and managing OCI (Open Container Initiative) images. This layer bridges the high-level user intent (e.g., "run a container") with the low-level virtualized execution environments, primarily by interacting with the `arcbox-agent` inside the Linux guest.

## System Architecture

ArcBox employs a split-runtime model where the management logic resides on the host, while the actual container execution is delegated to the guest VM. The `arcbox-container` crate serves as the primary entry point for container management, utilizing different backends depending on the target environment.

### Relationship to Code Entities

The following diagram maps the logical container components to their specific implementations in the codebase.

**Container & Runtime Entity Mapping**
```mermaid
graph TD
    subgraph "Host (macOS/Linux)"
        [abctl] -->|gRPC| [MachineServiceImpl]
        [MachineServiceImpl] -->|Manages| [MachineManager]
        [MachineManager] -->|Orchestrates| [GuestDockerBackend]
        
        subgraph "arcbox-core / runtime/"
            [ContainerManager] --> [GuestDockerBackend]
            [GuestDockerBackend] --> [VmLifecycleManager]
        end
    end

    subgraph "Guest (Linux VM)"
        [GuestDockerBackend] -.->|vsock RPC| [arcbox-agent]
        [arcbox-agent] -->|Manages| [dockerd/containerd]
        [dockerd/containerd] -->|Executes| [runc/OCI Containers]
    end

    style [MachineServiceImpl] stroke-dasharray: 5 5
    style [arcbox-agent] stroke-dasharray: 5 5
```
Sources: [app/arcbox-api/src/grpc/machine.rs:34-44](), [app/arcbox-core/src/container_backend/guest_docker.rs:12-17](), [app/arcbox-core/src/machine/mod.rs:1-20](), [guest/arcbox-agent/src/main.rs:1-30]()

## Container Management

Container management is handled by the `arcbox-container` crate, which defines the `ContainerManager` and the state machine for container lifecycles. For the default system VM, ArcBox primarily uses the `GuestDockerBackend` [app/arcbox-core/src/container_backend/guest_docker.rs:12-17]().

### Guest Docker Backend
The `GuestDockerBackend` proxies container operations to the `dockerd` instance running inside the VM. It ensures the VM is ready via `VmLifecycleManager` [app/arcbox-core/src/container_backend/guest_docker.rs:87-98]() and monitors the guest for runtime readiness via a vsock-based watch mechanism [app/arcbox-core/src/container_backend/guest_docker.rs:35-58]().

### Execution Support
Interactive sessions and command execution are facilitated through the `MachineExec` protocol. The host sends `MachineExecRequest` frames [rpc/arcbox-protocol/proto/machine.proto:49-54](), which the guest agent handles by spawning processes in the appropriate mount namespace [guest/arcbox-agent/src/agent/linux/machine_exec.rs:27-45](). Interactive TTY sessions leverage the `arcbox-pty` crate for secure privilege dropping and terminal allocation [common/arcbox-pty/src/lib.rs:121-153]().

For details, see **[Container Management (arcbox-container)](#10.1)**.

Sources: [app/arcbox-core/src/container_backend/guest_docker.rs:12-98](), [guest/arcbox-agent/src/agent/linux/machine_exec.rs:1-15](), [common/arcbox-pty/src/lib.rs:1-13]()

## OCI Image Handling

ArcBox manages OCI images through the `arcbox-oci` and `arcbox-image` crates. This subsystem is responsible for interacting with OCI registries (like Docker Hub), pulling image layers, and preparing OCI bundles for execution.

### Image Store and Layering
The system maintains an image store on the host to cache layers and manifests. Images are resolved using an `ImageSelector` [app/arcbox-api/src/grpc/machine.rs:69-73](), which allows the daemon to pull specific distributions (e.g., Ubuntu, Alpine) and architectures [app/arcbox-api/src/grpc/machine.rs:59-90]().

### Boot Assets & Shim
For Linux distributions, ArcBox uses a "Boot Shim" approach. This involves a specialized kernel and a small EROFS rootfs that contains the `arcbox-machine-init` binary [app/arcbox-api/src/grpc/machine.rs:92-106](). The OCI image management system ensures these assets are synchronized and valid before a machine is started.

**OCI Image Flow**
```mermaid
sequenceDiagram
    participant CLI as "abctl / API"
    participant MIM as "MachineImageManager"
    participant BAP as "BootAssetProvider"
    participant Reg as "OCI Registry"

    CLI->>MIM: Pull Distro (e.g. Ubuntu)
    MIM->>Reg: Fetch Manifest & Layers
    Reg-->>MIM: Image Data
    MIM->>MIM: Extract to rootfs_path
    CLI->>BAP: Get Boot Assets
    BAP-->>CLI: kernel + rootfs.erofs
    Note over CLI, BAP: Machine is now ready to Create/Start
```
Sources: [app/arcbox-api/src/grpc/machine.rs:74-90](), [app/arcbox-api/src/grpc/machine.rs:95-104](), [app/arcbox-cli/src/commands/boot.rs:141-163]()

For details, see **[OCI Image Handling (arcbox-oci & arcbox-image)](#10.2)**.

## Related Components

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| **Machine Service** | gRPC interface for VM/Container management | [rpc/arcbox-protocol/proto/machine.proto]() |
| **Event Bus** | Publishes lifecycle events (Started, Stopped, etc.) | [app/arcbox-core/src/event.rs:28-30]() |
| **PTY Primitives** | Shared logic for interactive terminal sessions | [common/arcbox-pty/src/lib.rs]() |
| **Boot Commands** | CLI management for kernel/rootfs assets | [app/arcbox-cli/src/commands/boot.rs]() |

Sources: [app/arcbox-core/src/event.rs:7-24](), [app/arcbox-cli/src/commands/machine.rs:107-133](), [common/arcbox-pty/src/lib.rs:1-9]()

---

# Page: Container Management (arcbox-container)

# Container Management (arcbox-container)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/machine.rs](app/arcbox-api/src/grpc/machine.rs)
- [app/arcbox-cli/src/commands/boot.rs](app/arcbox-cli/src/commands/boot.rs)
- [app/arcbox-cli/src/commands/machine.rs](app/arcbox-cli/src/commands/machine.rs)
- [app/arcbox-core/src/container_backend/guest_docker.rs](app/arcbox-core/src/container_backend/guest_docker.rs)
- [app/arcbox-core/src/event.rs](app/arcbox-core/src/event.rs)
- [app/arcbox-core/src/machine/tests.rs](app/arcbox-core/src/machine/tests.rs)
- [common/arcbox-pty/Cargo.toml](common/arcbox-pty/Cargo.toml)
- [common/arcbox-pty/src/lib.rs](common/arcbox-pty/src/lib.rs)
- [guest/arcbox-agent/src/agent/linux/machine_exec.rs](guest/arcbox-agent/src/agent/linux/machine_exec.rs)
- [rpc/arcbox-protocol/proto/machine.proto](rpc/arcbox-protocol/proto/machine.proto)
- [rpc/arcbox-protocol/src/generated/arcbox.v1.rs](rpc/arcbox-protocol/src/generated/arcbox.v1.rs)

</details>



The container management system in ArcBox provides the orchestration layer for running OCI-compliant containers within the ArcBox environment. It abstracts the underlying container engine (primarily `dockerd` running inside the Linux guest VM) and provides a unified interface for container lifecycle operations, volume management, and exec support.

## Container Backend Abstraction

ArcBox utilizes a backend-agnostic approach to container management via the `ContainerBackend` trait. This allows the system to support different container runtimes while providing a consistent API to the rest of the daemon.

### The ContainerBackend Trait
The `ContainerBackend` trait defines the contract for ensuring the container environment is initialized and reachable.

| Method | Description |
| :--- | :--- |
| `name()` | Returns a human-readable identifier for the backend (e.g., "guest_docker"). |
| `ensure_ready()` | Orchestrates VM startup and runtime verification, returning the Guest Context ID (CID). |

Sources: [app/arcbox-core/src/container_backend/mod.rs:16-23]()

### Guest Docker Backend
The `GuestDockerBackend` is the primary implementation used in ArcBox. It proxies container operations to a `dockerd` instance running inside the system VM. Its primary responsibility is managing the synchronization between the host daemon and the guest-side container engine.

The backend performs a multi-stage readiness check:
1. **VM Readiness**: Calls `VmLifecycleManager::ensure_ready()` to ensure the hypervisor is running and the VM is in a `Running` state. [app/arcbox-core/src/container_backend/guest_docker.rs:88-88]()
2. **Agent Synchronization**: Connects to the `arcbox-agent` via vsock and watches for a readiness event. [app/arcbox-core/src/container_backend/guest_docker.rs:38-42]()
3. **Endpoint Validation**: The guest agent reports its readiness via a `Kind::RuntimeReady` event. The host validates that the reported vsock endpoint (e.g., `vsock:2375`) matches the expected port in the host configuration. [app/arcbox-core/src/container_backend/guest_docker.rs:45-48](), [app/arcbox-core/src/container_backend/guest_docker.rs:65-79]()

Sources: [app/arcbox-core/src/container_backend/guest_docker.rs:12-33](), [app/arcbox-core/src/container_backend/guest_docker.rs:35-58](), [app/arcbox-core/src/container_backend/guest_docker.rs:82-98]()

## Machine Management and Exec Support

While the system VM handles the primary Docker workload, ArcBox also supports general-purpose "Distro Machines" (e.g., Ubuntu, Alpine) via the `MachineService`.

### Machine Lifecycle
The `MachineServiceImpl` handles gRPC requests to manage these VMs. Creating a machine involves:
1. **Image Resolution**: Pulling the appropriate rootfs image (e.g., Ubuntu Noble) via the `machine_image_manager`. [app/arcbox-api/src/grpc/machine.rs:74-79]()
2. **Boot Shim Setup**: Resolving the `BootShim` (kernel + specialized EROFS initrd) from the `BootAssetProvider`. [app/arcbox-api/src/grpc/machine.rs:95-106]()
3. **Hardware Config**: Defining CPU, memory, and disk constraints (backed by sparse `.img` files). [app/arcbox-api/src/grpc/machine.rs:115-158]()

### Command Execution (Exec)
ArcBox supports both piped and interactive (PTY) command execution inside machines.
* **Guest Side**: The `arcbox-agent` handles `MachineExecRequest`. If `tty` is enabled, it uses `arcbox-pty` to allocate a PTY, sets the slave as the controlling terminal, and drops privileges to the requested user. [guest/arcbox-agent/src/agent/linux/machine_exec.rs:43-45](), [guest/arcbox-agent/src/agent/linux/machine_exec.rs:187-212]()
* **Shared PTY Primitives**: The `arcbox-pty` crate provides `child_terminal_setup`, which performs the critical `setsid`, `TIOCSCTTY`, and `dup2` operations in the correct order to ensure a functional interactive session. [common/arcbox-pty/src/lib.rs:121-153]()

Sources: [app/arcbox-api/src/grpc/machine.rs:34-44](), [app/arcbox-api/src/grpc/machine.rs:48-167](), [guest/arcbox-agent/src/agent/linux/machine_exec.rs:27-45](), [common/arcbox-pty/src/lib.rs:1-12]()

## Data Flow: Container Runtime Readiness

The following diagram illustrates the flow from a host-side request to the successful verification of the guest container runtime.

### Container Runtime Startup Sequence
```mermaid
sequenceDiagram
    participant CLI as "abctl / Docker CLI"
    participant API as "DockerApiServer (arcbox-docker)"
    participant GB as "GuestDockerBackend"
    participant VM as "VmLifecycleManager"
    participant AG as "arcbox-agent (Guest)"

    CLI->>API: POST /containers/create
    API->>GB: ensure_ready()
    GB->>VM: ensure_ready()
    Note over VM: Start Hypervisor / VMM
    VM-->>GB: CID (Context ID)
    
    GB->>AG: watch_readiness(timeout, trace_id)
    Note over AG: dockerd / containerd start
    AG-->>GB: ReadinessEvent { kind: RuntimeReady, endpoint: "vsock:2375" }

    GB->>GB: validate_reported_vsock_endpoint("vsock:2375")
    GB-->>API: Ready (u32 CID)
    API->>AG: Proxy Hijacked Stream (vsock:2375)
```
Sources: [app/arcbox-core/src/container_backend/guest_docker.rs:35-58](), [app/arcbox-core/src/container_backend/guest_docker.rs:82-98]()

## Code Entity Map: Container & Machine Management

This diagram maps the logical concepts of container and machine management to the specific Rust structs and traits.

### Entity Relationship Diagram
```mermaid
classDiagram
    class ContainerBackend {
        <<interface>>
        +ensure_ready() Result~u32~
        +name() str
    }

    class GuestDockerBackend {
        -vm_lifecycle: Arc~VmLifecycleManager~
        -machine_manager: Arc~MachineManager~
        -config: ContainerRuntimeConfig
        +wait_guest_endpoint_ready()
    }

    class MachineServiceImpl {
        -runtime: SharedRuntime
        +create()
        +start()
        +exec_session()
    }

    class MachineManager {
        -vm_manager: Arc~VmManager~
        +create(config: MachineConfig)
        +connect_agent(name: str)
    }

    class PtyPair {
        +master: OwnedFd
        +slave: OwnedFd
    }

    ContainerBackend <|.. GuestDockerBackend : implements
    GuestDockerBackend --> VmLifecycleManager : uses
    MachineServiceImpl --> MachineManager : delegates to
    MachineManager --> VmManager : manages lifecycle
    GuestDockerBackend --> MachineManager : connects to agent
    MachineServiceImpl ..> PtyPair : via arcbox-pty
```
Sources: [app/arcbox-core/src/container_backend/mod.rs:17-23](), [app/arcbox-core/src/container_backend/guest_docker.rs:12-17](), [app/arcbox-api/src/grpc/machine.rs:34-44](), [common/arcbox-pty/src/lib.rs:41-44]()

## CLI Integration

The `abctl` CLI provides management utilities for the boot assets and machine lifecycle.

| Command Category | Subcommand | Function | Code Reference |
| :--- | :--- | :--- | :--- |
| **Boot Assets** | `boot prefetch` | Downloads kernel/rootfs before first run. | [app/arcbox-cli/src/commands/boot.rs:14-14]() |
| | `boot status` | Checks integrity and version of cached assets. | [app/arcbox-cli/src/commands/boot.rs:17-17]() |
| **Machine** | `machine create` | Provisions a new Linux VM with a specific distro. | [app/arcbox-cli/src/commands/machine.rs:109-110]() |
| | `machine exec` | Runs a command in the machine (piped or PTY). | [app/arcbox-cli/src/commands/machine.rs:131-132]() |
| | `machine ssh` | Interactive shell access to the machine. | [app/arcbox-cli/src/commands/machine.rs:129-130]() |

The `machine` commands interact with the daemon via the `MachineServiceClient`, utilizing a `UnixConnector` to communicate over the daemon's gRPC Unix socket.

Sources: [app/arcbox-cli/src/commands/boot.rs:12-24](), [app/arcbox-cli/src/commands/machine.rs:27-69](), [app/arcbox-cli/src/commands/machine.rs:107-133]()

---

# Page: OCI Image Handling (arcbox-oci & arcbox-image)

# OCI Image Handling (arcbox-oci & arcbox-image)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/check-tool-updates.yml](.github/workflows/check-tool-updates.yml)
- [app/arcbox-core/src/error.rs](app/arcbox-core/src/error.rs)
- [app/arcbox-core/src/machine_image.rs](app/arcbox-core/src/machine_image.rs)
- [app/arcbox-core/src/macos/disk.rs](app/arcbox-core/src/macos/disk.rs)
- [app/arcbox-core/src/macos/remote.rs](app/arcbox-core/src/macos/remote.rs)
- [app/arcbox-docker-tools/src/lockfile.rs](app/arcbox-docker-tools/src/lockfile.rs)
- [app/arcbox-docker-tools/src/registry.rs](app/arcbox-docker-tools/src/registry.rs)
- [docs/boot-assets.md](docs/boot-assets.md)

</details>



OCI image handling in ArcBox encompasses the lifecycle of container images, from pulling and verifying layers to extracting them into OCI bundles and managing pinned host-side tools. This system ensures that both the guest VM's container runtime (dockerd/containerd) and the host's CLI tools (docker, kubectl) remain synchronized and verified.

## Architecture Overview

The image handling stack is split between the `arcbox-image` crate, which handles high-level registry and store operations, and the `arcbox-oci` logic which manages bundle specifications and layer extraction. A critical component is the `assets.lock` mechanism, which ensures reproducible versions of core tools across both host and guest.

### Image and Tool Flow
The following diagram illustrates how OCI-compatible tools and boot assets are managed and distributed.

**OCI Tool and Asset Distribution**
```mermaid
graph TD
    subgraph "Host Space"
        [assets.lock] --> |"defines"| [LockfileParser]
        [LockfileParser] --> |"provides"| [ToolEntry]
        [Registry] --> |"download_url()"| [Downloader]
        [Downloader] --> |"verify sha256"| [ToolStore]
        [ToolStore] --> |"symlink"| [Host_PATH]
    end

    subgraph "Guest Space"
        [ToolStore] --> |"VirtioFS Mount"| [Guest_FS]
        [Guest_FS] --> |"exec"| [dockerd]
        [Guest_FS] --> |"exec"| [containerd]
    end

    [Host_PATH] -.-> |"abctl docker"| [dockerd]
```
Sources: [app/arcbox-docker-tools/src/lockfile.rs:3-6](), [app/arcbox-docker-tools/src/registry.rs:20-67]()

## The arcbox-image Crate

The `arcbox-image` crate provides the primary interface for interacting with OCI registries and managing local image storage.

### Registry Operations
The `registry` module in `arcbox-docker-tools` handles the construction of download URLs for OCI-compliant tools and determines their artifact formats (e.g., `Tgz` or `Binary`) [app/arcbox-docker-tools/src/registry.rs:1-10]().

*   **URL Construction**: The `download_url` function maps tool names, versions, and architectures to specific upstream endpoints, such as `download.docker.com` or GitHub Releases [app/arcbox-docker-tools/src/registry.rs:20-67]().
*   **Artifact Classification**: The `artifact_format` function identifies whether a tool requires extraction (like the `docker` `.tgz`) or is a bare binary (like `kubectl`) [app/arcbox-docker-tools/src/registry.rs:69-76]().

### Image Store and Extraction
The system manages the local cache of image layers and tools.
*   **Layer Unpacking**: For tools like Docker, the `tgz_inner_path` function identifies the specific binary location within the downloaded archive (e.g., `docker/docker`) [app/arcbox-docker-tools/src/registry.rs:81-86]().
*   **Content Integrity**: Every downloaded artifact is verified against SHA-256 checksums stored in the `assets.lock` file before being placed in the store [app/arcbox-docker-tools/src/lockfile.rs:35-38]().

Sources: [app/arcbox-docker-tools/src/registry.rs:1-86](), [app/arcbox-docker-tools/src/lockfile.rs:35-38]()

## OCI Bundle Creation (arcbox-oci)

Once an image is extracted, `arcbox-oci` (integrated into the runtime crates) converts the image metadata into a standard OCI Runtime Bundle. This bundle consists of a `config.json` and a rootfs directory.

### Key Components
*   **config.rs**: Generates the OCI Runtime Specification (`config.json`). This includes namespace configuration, resource limits, and mount points.
*   **hooks.rs**: Manages OCI lifecycle hooks (prestart, poststart, poststop) used for networking setup or volume mounting.
*   **state.rs**: Tracks the lifecycle state of the container as defined by the OCI spec (creating, created, running, stopped).

## Tool Version Pinning (assets.lock)

ArcBox uses a unified lockfile, `assets.lock`, to prevent version skew between the host CLI and the guest daemons. This ensures that the Docker CLI on macOS and `dockerd` inside the Linux guest are always at the same version [app/arcbox-docker-tools/src/lockfile.rs:3-6]().

### The [[tools]] Section
Each `ToolEntry` in the lockfile defines the version and SHA-256 checksums for both `arm64` and `x86_64` architectures [app/arcbox-docker-tools/src/lockfile.rs:42-48]().

| Tool | Group | Purpose |
| :--- | :--- | :--- |
| `docker` | `Docker` | Main CLI and Guest Daemon [app/arcbox-docker-tools/src/lockfile.rs:29]() |
| `kubectl` | `Kubernetes` | K8s cluster management [app/arcbox-docker-tools/src/lockfile.rs:30]() |
| `pstramp` | `Desktop` | Host-only binaries for the desktop app [app/arcbox-docker-tools/src/lockfile.rs:31]() |

### Implementation Entities
The `arcbox-docker-tools` crate provides the logic to parse and utilize these pins.

**Code Entity Association: Tool Management**
```mermaid
classDiagram
    class AssetsLock {
        +Vec~ToolEntry~ tools
    }
    class ToolEntry {
        +String name
        +ToolGroup group
        +String version
        +sha256_for_arch(arch)
    }
    class Registry {
        +download_url(name, version, arch)
        +artifact_format(name)
        +tgz_inner_path(name)
    }
    
    AssetsLock "1" *-- "many" ToolEntry
    Registry ..> ToolEntry : "resolves URLs for"
```
Sources: [app/arcbox-docker-tools/src/lockfile.rs:14-41](), [app/arcbox-docker-tools/src/registry.rs:20-86]()

## Automated Updates

To ensure security and compatibility, ArcBox includes an automated pipeline to update the pinned tool versions.

1.  **Check Workflow**: The `Check Toolchain Updates` GitHub Action runs weekly [ .github/workflows/check-tool-updates.yml:4-5]().
2.  **Verification**: It executes `cargo xtask release check-tool-updates` which queries upstream sources and computes new SHA-256 checksums [ .github/workflows/check-tool-updates.yml:37]().
3.  **PR Generation**: If updates are found, the workflow automatically creates a pull request with the updated `assets.lock` [ .github/workflows/check-tool-updates.yml:48-63]().

Sources: [ .github/workflows/check-tool-updates.yml:1-63]()

## Boot Assets and Machine Images

While OCI images handle application containers, the VM itself requires a kernel and a base rootfs.

### Boot Assets
Managed via the `arcbox-boot` crate and pinned by `BOOT_ASSET_VERSION` [docs/boot-assets.md:53-55]().
*   **Kernel**: A monolithic Linux kernel with all drivers built-in and no module support (`CONFIG_MODULES=n`) [docs/boot-assets.md:10]().
*   **RootFS**: A minimal, read-only EROFS filesystem [docs/boot-assets.md:11]().
*   **Manifest**: A `manifest.json` file that provides the kernel command line and SHA-256 checksums [docs/boot-assets.md:12]().

### Machine Images
The `MachineImageManager` handles pulling published Linux distro rootfs images from the ArcBox CDN [app/arcbox-core/src/machine_image.rs:1-9]().
*   **Registry**: Images are stored under `<data_dir>/machine-images/<stream>/<version>/` [app/arcbox-core/src/machine_image.rs:186-187]().
*   **Verification**: The manager performs streaming SHA-256 verification and only moves images to the local registry if the digest matches [app/arcbox-core/src/machine_image.rs:6-9]().

### macOS Base Images
For macOS guests, ArcBox uses a chunked restore system for system disks [app/arcbox-core/src/macos/disk.rs:1-12]().
*   **Chunking**: Disks are split into fixed-size, independently decompressible zstd frames [app/arcbox-core/src/macos/disk.rs:3-4]().
*   **Sparse Writing**: The `SparseWriter` writes decompressed bytes at fixed offsets, skipping all-zero blocks to maintain disk holes [app/arcbox-core/src/macos/disk.rs:44-49]().

Sources: [docs/boot-assets.md:5-15](), [app/arcbox-core/src/machine_image.rs:1-9](), [app/arcbox-core/src/macos/disk.rs:1-49]()

---

# Page: Migration & Data Directories

# Migration & Data Directories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-helper/src/error.rs](app/arcbox-helper/src/error.rs)
- [app/arcbox-helper/src/main.rs](app/arcbox-helper/src/main.rs)
- [app/arcbox-helper/src/server.rs](app/arcbox-helper/src/server.rs)
- [app/arcbox-helper/src/server/mutations/cli.rs](app/arcbox-helper/src/server/mutations/cli.rs)
- [app/arcbox-helper/src/server/mutations/dns.rs](app/arcbox-helper/src/server/mutations/dns.rs)
- [app/arcbox-helper/src/server/mutations/route.rs](app/arcbox-helper/src/server/mutations/route.rs)
- [app/arcbox-helper/src/server/mutations/socket.rs](app/arcbox-helper/src/server/mutations/socket.rs)
- [app/arcbox-helper/src/validate/mod.rs](app/arcbox-helper/src/validate/mod.rs)
- [app/arcbox-helper/tests/socket_test.rs](app/arcbox-helper/tests/socket_test.rs)
- [bundle/com.arcboxlabs.desktop.helper.plist](bundle/com.arcboxlabs.desktop.helper.plist)
- [common/arcbox-constants/src/lib.rs](common/arcbox-constants/src/lib.rs)
- [common/arcbox-constants/src/paths.rs](common/arcbox-constants/src/paths.rs)
- [docs/data-directories.md](docs/data-directories.md)

</details>



ArcBox provides a robust migration system to facilitate the transition from other Docker Desktop alternatives and a structured filesystem layout to ensure data persistence, security, and easy maintenance. This page provides a high-level overview of how ArcBox handles external data imports and where it stores its internal state on the host and guest systems.

## Migration from Docker Desktop & OrbStack

The migration system is designed to lower the barrier to entry for users moving from existing container solutions. It uses a planning and execution model to safely move images, containers, volumes, and network configurations into the ArcBox environment.

The core logic resides in the `arcbox-migration` crate, which identifies source installations (such as Docker Desktop or OrbStack) and generates a structured `MigrationPlan`.

### Migration Workflow
1.  **Source Detection**: The system identifies existing container runtimes using `DockerDesktopSource` or `OrbStackSource`.
2.  **Planning**: A `MigrationPlanner` analyzes the source and generates a plan containing `ImagePlan`, `ContainerPlan`, `VolumePlan`, and `NetworkPlan`.
3.  **Execution**: The `MigrationExecutor` processes the plan, utilizing a `DockerCliRunner` to perform the actual data transfer and registration within ArcBox.
4.  **Reporting**: Progress is streamed back to the user via `MigrationStage` updates, which can be monitored through the CLI or Desktop UI.

For details, see [Migration from Docker Desktop & OrbStack](#11.1).

### Migration System Architecture

This diagram illustrates the relationship between the migration logic and the underlying gRPC service.

```mermaid
graph TD
    subgraph "abctl"["abctl (CLI)"]
        CLI_M["migrate subcommand"]
    end

    subgraph "arcbox-api"["arcbox-api (MigrationServiceImpl)"]
        MS["MigrationService"]
        MP["MigrationPlanner"]
        ME["MigrationExecutor"]
    end

    subgraph "ExternalSources"["External Sources"]
        DD["DockerDesktopSource"]
        OS["OrbStackSource"]
    end

    CLI_M --> MS
    MS --> MP
    MP -.-> DD
    MP -.-> OS
    MS --> ME
    ME --> DD
    ME --> OS
```
Sources: [docs/data-directories.md:7-9](), [app/arcbox-api/src/lib.rs:33-33]() (Note: Migration implementation details are encapsulated in the `arcbox-migration` crate referenced by the API layer).

---

## Data Directories & Filesystem Layout

ArcBox follows a strict organizational structure for its files, separating user data, runtime state, and privileged system components. The primary root for user-specific data is `~/.arcbox/`, which is resolved based on the current `ArcboxProfile` [common/arcbox-constants/src/paths.rs:112-120]().

### Host Filesystem Layout (`~/.arcbox/`)

| Directory | Purpose | Creator |
| :--- | :--- | :--- |
| `run/` | Volatile runtime state (Unix sockets, PID files) | `arcbox-daemon` [docs/data-directories.md:22-31]() |
| `log/` | Component logs (JSON for host, text for guest) | `arcbox-logging` [docs/data-directories.md:32-45]() |
| `data/` | Persistent VM images, container metadata, and volumes | `arcbox-core` [docs/data-directories.md:49-61]() |
| `boot/` | Cached kernel and EROFS rootfs assets | `arcbox-daemon` [docs/data-directories.md:62-71]() |
| `runtime/` | Guest binaries (dockerd, containerd) exposed via VirtioFS | `arcbox-daemon` [docs/data-directories.md:76-84]() |
| `bin/` | User executables and symlinks (abctl, arcbox-agent) | `abctl setup` [docs/data-directories.md:85-94]() |

### Privileged and System Paths
Beyond the home directory, ArcBox manages several paths that require root privileges, handled by the `arcbox-helper` [common/arcbox-constants/src/paths.rs:40-49]():
*   **Helper Binary**: `/usr/local/libexec/arcbox-helper` [common/arcbox-constants/src/paths.rs:42-42]()
*   **LaunchDaemon**: `/Library/LaunchDaemons/com.arcboxlabs.desktop.helper.plist` [common/arcbox-constants/src/paths.rs:44-44]()
*   **Docker Socket**: `/var/run/docker.sock` (Symlink to user's `run/docker.sock`) [app/arcbox-helper/src/server/mutations/socket.rs:13-18]()
*   **DNS Resolver**: `/etc/resolver/arcbox.local` [app/arcbox-helper/src/server/mutations/dns.rs:11-16]()

For details, see [Data Directories & Filesystem Layout](#11.2).

### Filesystem Entity Mapping

This diagram bridges the natural language directory names to the constant definitions and resolution logic used in the code.

```mermaid
graph LR
    subgraph "CodeEntities"["Code Entities (arcbox-constants)"]
        AP["ArcboxProfile::default_data_dir()"]
        P_PRIV_H["privileged::HELPER_BINARY"]
        P_PRIV_S["privileged::DOCKER_SOCKET"]
        P_GUEST_D["DOCKER_DATA_MOUNT_POINT"]
    end

    subgraph "FilesystemSpace"["Filesystem Space"]
        DIR_ROOT["~/.arcbox/"]
        FILE_HELP["/usr/local/libexec/arcbox-helper"]
        FILE_SOCK["/var/run/docker.sock"]
        DIR_GUEST["/var/lib/docker (Guest)"]
    end

    AP --> DIR_ROOT
    P_PRIV_H --- FILE_HELP
    P_PRIV_S --- FILE_SOCK
    P_GUEST_D --- DIR_GUEST
```
Sources: [common/arcbox-constants/src/paths.rs:4-4](), [common/arcbox-constants/src/paths.rs:42-48](), [common/arcbox-constants/src/paths.rs:112-120](), [docs/data-directories.md:13-17]()

---

## Component Lifecycle & Cleanup

The filesystem layout is central to the uninstallation and maintenance processes. The `abctl uninstall` command performs a sequenced teardown of these directories, including stopping LaunchAgents and removing privileged symlinks.

### Security and Validation
The `arcbox-helper` performs strict validation on all paths before mutation to prevent symbolic link attacks or unauthorized file access. It uses specialized types like `CliTarget` and `SocketTarget` to ensure that targets are "ArcBox-owned" [app/arcbox-helper/src/validate/mod.rs:7-16](). For instance, it will refuse to replace a symlink at `/usr/local/bin/docker` if it does not point to a valid ArcBox app bundle [app/arcbox-helper/src/server/mutations/cli.rs:71-76]().

### Guest Persistence
Inside the Linux guest VM, persistent data is stored on dedicated Btrfs subvolumes on the secondary disk (`/dev/vdb`), which are mounted at standard locations like `/var/lib/docker` and `/var/lib/containerd` [common/arcbox-constants/src/paths.rs:1-18]().

Sources: [app/arcbox-helper/src/server/mutations/cli.rs:24-27](), [app/arcbox-helper/src/server/mutations/socket.rs:20-23](), [docs/data-directories.md:1-10](), [common/arcbox-constants/src/paths.rs:1-18]()

---

# Page: Migration from Docker Desktop & OrbStack

# Migration from Docker Desktop & OrbStack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-cli/src/commands/docker.rs](app/arcbox-cli/src/commands/docker.rs)
- [app/arcbox-cli/src/commands/internal.rs](app/arcbox-cli/src/commands/internal.rs)
- [app/arcbox-cli/src/commands/mod.rs](app/arcbox-cli/src/commands/mod.rs)
- [app/arcbox-cli/src/commands/setup.rs](app/arcbox-cli/src/commands/setup.rs)
- [app/arcbox-cli/src/commands/symlink.rs](app/arcbox-cli/src/commands/symlink.rs)
- [app/arcbox-cli/src/commands/top.rs](app/arcbox-cli/src/commands/top.rs)
- [app/arcbox-cli/src/main.rs](app/arcbox-cli/src/main.rs)
- [app/arcbox-daemon/src/self_setup/cli_tools.rs](app/arcbox-daemon/src/self_setup/cli_tools.rs)
- [app/arcbox-helper/src/error.rs](app/arcbox-helper/src/error.rs)
- [app/arcbox-helper/src/main.rs](app/arcbox-helper/src/main.rs)
- [app/arcbox-helper/src/server.rs](app/arcbox-helper/src/server.rs)
- [app/arcbox-helper/src/server/mutations/cli.rs](app/arcbox-helper/src/server/mutations/cli.rs)
- [app/arcbox-helper/src/server/mutations/dns.rs](app/arcbox-helper/src/server/mutations/dns.rs)
- [app/arcbox-helper/src/server/mutations/route.rs](app/arcbox-helper/src/server/mutations/route.rs)
- [app/arcbox-helper/src/server/mutations/socket.rs](app/arcbox-helper/src/server/mutations/socket.rs)
- [app/arcbox-helper/tests/socket_test.rs](app/arcbox-helper/tests/socket_test.rs)
- [common/arcbox-constants/src/lib.rs](common/arcbox-constants/src/lib.rs)
- [common/arcbox-constants/src/paths.rs](common/arcbox-constants/src/paths.rs)

</details>



The migration system in ArcBox is designed to facilitate the transition of containerized workloads from existing local runtimes (Docker Desktop and OrbStack) into ArcBox. This is handled primarily by the `arcbox-migration` crate and exposed via the `abctl migrate` subcommand. The system uses a planning-execution model to identify resources, generate a migration plan, and execute it using a combination of direct API interactions and CLI runners.

### System Architecture & Data Flow

The migration process follows a structured pipeline: Source Detection → Migration Planning → Execution → Progress Reporting.

#### Migration Process Flow
Title: Migration Pipeline Flow
```mermaid
graph TD
    subgraph "SourceSpace [Detection]"
        A["DockerDesktopSource"]
        B["OrbStackSource"]
    end

    subgraph "PlanningSpace [arcbox-migration]"
        C["MigrationPlanner"]
        D["MigrationPlan"]
    end

    subgraph "ExecutionSpace [abctl/daemon]"
        E["MigrationExecutor"]
        F["DockerCliRunner"]
        G["MigrationService"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    F --> |"pull/push"| H["Docker Engine"]
    G --> |"gRPC"| I["arcbox-daemon"]
```
Sources: [app/arcbox-cli/src/commands/migrate.rs:1-10](), [app/arcbox-cli/src/main.rs:72-72]()

---

### Core Entities

#### MigrationPlanner
The `MigrationPlanner` is responsible for scanning the source environment and generating a `MigrationPlan`. It categorizes resources into four primary plans:
*   **ImagePlan**: List of OCI images to be migrated.
*   **ContainerPlan**: Metadata and configuration for containers to be recreated.
*   **VolumePlan**: Persistent data volumes to be transferred.
*   **NetworkPlan**: Custom bridge or overlay networks to be replicated.

#### MigrationExecutor
The `MigrationExecutor` consumes the `MigrationPlan` and coordinates the actual data movement. It manages the `MigrationStage` state machine to report progress back to the user or the Desktop UI.

#### Source Detection
Sources are detected based on the presence of specific Unix sockets or configuration files:
*   **DockerDesktopSource**: Targets the default Docker Desktop socket (usually `/var/run/docker.sock`).
*   **OrbStackSource**: Targets OrbStack-specific contexts and sockets.

Sources: [app/arcbox-cli/src/commands/migrate.rs:1-60](), [app/arcbox-cli/src/commands/mod.rs:126-128]()

---

### Implementation Details

The migration logic is split between the CLI (for orchestration) and the `arcbox-api` crate (for daemon-side state management).

#### CLI Migration Subcommand
The `abctl migrate` command provides the user interface for initiating and monitoring migrations.

| Subcommand | Function |
| :--- | :--- |
| `plan` | Scans the source and prints a JSON or table summary of what will be moved. |
| `run` | Executes the migration plan. |
| `status` | Checks the progress of an active migration via the `MigrationService`. |

Sources: [app/arcbox-cli/src/commands/mod.rs:126-128](), [app/arcbox-cli/src/commands/migrate.rs:1-60]()

#### Migration gRPC Service
The `MigrationService` (defined in `api.proto`) allows remote clients to trigger and observe migrations.

Title: Migration Service Entity Mapping
```mermaid
classDiagram
    class MigrationService {
        +StartMigration(StartMigrationRequest)
        +GetMigrationStatus(Empty)
        +WatchMigrationProgress(Empty)
    }
    class MigrationServiceImpl {
        -shared_runtime: Arc~SharedRuntime~
        +start_migration()
        +get_migration_status()
    }
    class MigrationPlan {
        +images: List~ImagePlan~
        +containers: List~ContainerPlan~
        +volumes: List~VolumePlan~
    }
    MigrationService <|-- MigrationServiceImpl : "Implements"
    MigrationServiceImpl --> MigrationPlan : "Executes"
```
Sources: [app/arcbox-cli/src/commands/mod.rs:17-43](), [app/arcbox-cli/src/main.rs:72-72]()

---

### Docker CLI Integration

A critical part of migration is ensuring the `docker` command itself points to ArcBox. This is handled by the `DockerContextManager` and privileged symlink mutations.

#### Context Management
ArcBox creates a Docker context (e.g., `arcbox` or `arcbox-dev`) that points to the ArcBox Unix socket.

*   **Profile Selection**: The context name is derived from the `ArcboxProfile` [common/arcbox-constants/src/paths.rs:81-88]().
*   **Path 1 (CLI)**: `abctl docker enable` uses `DockerContextManager` to set the context as default [app/arcbox-cli/src/commands/docker.rs:1-69]().
*   **Path 2 (Internal)**: During `brew-postflight`, the `setup_docker_context` function ensures the context is created immediately after installation [app/arcbox-cli/src/commands/internal.rs:145-148]().

#### Tool Symlinking
To ensure tools like `docker-compose` and `docker-buildx` are available, ArcBox manages symlinks in `/usr/local/bin/`.

*   **is_arcbox_owned**: A safety check that ensures ArcBox only modifies symlinks pointing into an ArcBox app bundle (`.app/Contents/MacOS/xbin/`) [common/arcbox-constants/src/paths.rs:183-190]().
*   **link/unlink**: Functions in `arcbox-helper` that perform the privileged mutation of `/usr/local/bin/` [app/arcbox-helper/src/server/mutations/cli.rs:20-27]().
*   **Slot Validation**: The `prepare_symlink_slot` function ensures foreign symlinks are not overwritten [app/arcbox-helper/src/server/mutations/cli.rs:88-110]().

#### Socket Redirection
The privileged helper also manages the global `/var/run/docker.sock` symlink.
*   **link**: Creates a symlink from `/var/run/docker.sock` to the profile-specific socket [app/arcbox-helper/src/server/mutations/socket.rs:16-18]().
*   **Safety**: If the socket is a real file (held by Docker Desktop), it returns `HelperError::DockerSocketOccupied` [app/arcbox-helper/src/server/mutations/socket.rs:31-32]().

Sources: [app/arcbox-constants/src/paths.rs:147-168](), [app/arcbox-helper/src/server/mutations/cli.rs:1-45](), [app/arcbox-helper/src/server/mutations/socket.rs:1-54](), [app/arcbox-cli/src/commands/internal.rs:50-81]()

---

# Page: Data Directories & Filesystem Layout

# Data Directories & Filesystem Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-cli/Cargo.toml](app/arcbox-cli/Cargo.toml)
- [app/arcbox-cli/src/commands/daemon.rs](app/arcbox-cli/src/commands/daemon.rs)
- [app/arcbox-cli/src/commands/disk.rs](app/arcbox-cli/src/commands/disk.rs)
- [app/arcbox-core/src/config.rs](app/arcbox-core/src/config.rs)
- [app/arcbox-daemon/Cargo.toml](app/arcbox-daemon/Cargo.toml)
- [app/arcbox-daemon/src/context.rs](app/arcbox-daemon/src/context.rs)
- [app/arcbox-daemon/src/main.rs](app/arcbox-daemon/src/main.rs)
- [app/arcbox-daemon/src/shutdown.rs](app/arcbox-daemon/src/shutdown.rs)
- [app/arcbox-daemon/src/startup/assets.rs](app/arcbox-daemon/src/startup/assets.rs)
- [app/arcbox-daemon/src/startup/lock.rs](app/arcbox-daemon/src/startup/lock.rs)
- [app/arcbox-daemon/src/startup/mod.rs](app/arcbox-daemon/src/startup/mod.rs)
- [app/arcbox-daemon/src/startup/pipeline.rs](app/arcbox-daemon/src/startup/pipeline.rs)
- [app/arcbox-daemon/src/startup/resource_cleanup.rs](app/arcbox-daemon/src/startup/resource_cleanup.rs)
- [app/arcbox-helper/src/error.rs](app/arcbox-helper/src/error.rs)
- [app/arcbox-helper/src/main.rs](app/arcbox-helper/src/main.rs)
- [app/arcbox-helper/src/server.rs](app/arcbox-helper/src/server.rs)
- [app/arcbox-helper/src/server/mutations/cli.rs](app/arcbox-helper/src/server/mutations/cli.rs)
- [app/arcbox-helper/src/server/mutations/dns.rs](app/arcbox-helper/src/server/mutations/dns.rs)
- [app/arcbox-helper/src/server/mutations/route.rs](app/arcbox-helper/src/server/mutations/route.rs)
- [app/arcbox-helper/src/server/mutations/socket.rs](app/arcbox-helper/src/server/mutations/socket.rs)
- [app/arcbox-helper/src/validate/mod.rs](app/arcbox-helper/src/validate/mod.rs)
- [app/arcbox-helper/tests/socket_test.rs](app/arcbox-helper/tests/socket_test.rs)
- [bundle/com.arcboxlabs.desktop.helper.plist](bundle/com.arcboxlabs.desktop.helper.plist)
- [common/arcbox-constants/src/lib.rs](common/arcbox-constants/src/lib.rs)
- [common/arcbox-constants/src/paths.rs](common/arcbox-constants/src/paths.rs)
- [docs/daemon-lifecycle.md](docs/daemon-lifecycle.md)
- [docs/data-directories.md](docs/data-directories.md)

</details>



ArcBox manages a structured hierarchy of directories and files across the host macOS system and the Linux guest VM. This layout is designed to support unprivileged execution for the daemon while delegating specific root-level mutations to a privileged helper.

## Host Filesystem Layout

The primary entry point for host-side path resolution is the `HostLayout` struct, which defines the `~/.arcbox/` hierarchy.

### 1. User Data Root (`~/.arcbox/`)
The default data directory is resolved by `ArcboxProfile::default_data_dir()` to `~/.arcbox/` (or `~/.arcbox-dev` for the development profile), falling back to `/var/lib/arcbox` if `$HOME` is unset [common/arcbox-constants/src/paths.rs:112-121]().

| Path | Purpose | Component |
| :--- | :--- | :--- |
| `run/` | Runtime state (sockets, PIDs, locks) | `arcbox-daemon` |
| `log/` | Centralized logs for daemon and agent | `arcbox-daemon` |
| `data/` | Persistent VM and container data | `arcbox-daemon` |
| `boot/` | Versioned Linux kernel and EROFS rootfs | `arcbox-daemon` |
| `runtime/` | Guest binaries (dockerd, containerd, etc.) | `arcbox-daemon` |
| `bin/` | CLI symlinks and the guest agent binary | `abctl` / `arcbox-daemon` |
| `shell/` | Shell initialization scripts (`init.zsh`, etc.) | `abctl setup` |
| `completions/` | Shell completion files | `abctl setup` |

Sources: [common/arcbox-constants/src/paths.rs:112-121](), [app/arcbox-daemon/src/startup/mod.rs:51-64](), [docs/data-directories.md:13-114]()

### 2. Runtime State & IPC (`~/.arcbox/run/`)
The `run/` directory contains ephemeral files used for process synchronization and communication. Access to this directory is restricted to the owner (`0o700`) to ensure only the user can interact with the Docker and gRPC sockets [app/arcbox-daemon/src/startup/mod.rs:56-61]().

*   **`daemon.lock`**: An `flock(2)`-based lock file. It is deliberately kept on disk after exit; the lock is released automatically by the kernel, and the file is reused by the next daemon instance [app/arcbox-daemon/src/shutdown.rs:140-143]().
*   **`docker.sock`**: The Unix socket where the daemon's Docker API server listens [app/arcbox-daemon/src/main.rs:29]().
*   **`arcbox.sock`**: The gRPC API socket used by `abctl` and the desktop app [app/arcbox-daemon/src/main.rs:33]().

Sources: [app/arcbox-daemon/src/startup/mod.rs:51-64](), [app/arcbox-daemon/src/shutdown.rs:131-143]()

### 3. Privileged Paths (Root Access)
ArcBox manages several paths that require root privileges via the `arcbox-helper`.

*   **`/usr/local/libexec/arcbox-helper`**: The privileged helper binary [common/arcbox-constants/src/paths.rs:42]().
*   **`/Library/LaunchDaemons/com.arcboxlabs.desktop.helper.plist`**: The launchd configuration for the helper [common/arcbox-constants/src/paths.rs:44]().
*   **`/var/run/arcbox-helper.sock`**: Socket-activated IPC for the helper [common/arcbox-constants/src/paths.rs:46]().
*   **`/var/run/docker.sock`**: A symlink to `~/.arcbox/run/docker.sock` created by the helper to satisfy legacy tools [app/arcbox-helper/src/server/mutations/socket.rs:13-18]().
*   **`/usr/local/bin/`**: Contains symlinks for `docker`, `docker-compose`, etc., pointing into the ArcBox app bundle [app/arcbox-helper/src/server/mutations/cli.rs:16-27]().

Sources: [common/arcbox-constants/src/paths.rs:40-49](), [app/arcbox-helper/src/server/mutations/socket.rs:13-18](), [app/arcbox-helper/src/server/mutations/cli.rs:1-27]()

## Code Entity Mapping: HostLayout

The following diagram illustrates how the `HostLayout` code entity maps to the physical filesystem and the components that interact with it.

### Host Path Resolution & Ownership
```mermaid
graph TD
    subgraph "Code Entity Space"
        HL["HostLayout (struct)"]
        HL_new["HostLayout::for_profile()"]
        HL_resolve["HostLayout::resolve_for_profile_from_env()"]
    end

    subgraph "Filesystem Space (~/.arcbox/)"
        D_ROOT["data_dir (~/.arcbox)"]
        D_RUN["run_dir (run/)"]
        D_LOG["log_dir (log/)"]
        D_DATA["data_subdir (data/)"]
        
        S_DOCKER["docker_socket (docker.sock)"]
        S_GRPC["grpc_socket (arcbox.sock)"]
        F_LOCK["lock_file (daemon.lock)"]
        L_DAEMON["daemon_log (daemon.log)"]
    end

    HL_resolve --> HL
    HL_new --> HL
    
    HL -->|"PathBuf"| D_ROOT
    D_ROOT --> D_RUN
    D_ROOT --> D_LOG
    D_ROOT --> D_DATA
    
    D_RUN --> S_DOCKER
    D_RUN --> S_GRPC
    D_RUN --> F_LOCK
    D_LOG --> L_DAEMON

    subgraph "Components"
        CLI["abctl"]
        DAEMON["arcbox-daemon"]
    end

    CLI -.->|"calls resolve()"| HL_resolve
    DAEMON -.->|"calls resolve()"| HL_resolve
```
Sources: [common/arcbox-constants/src/paths.rs:112-121](), [app/arcbox-daemon/src/startup/mod.rs:38-42](), [app/arcbox-cli/src/commands/daemon.rs:124-127]()

## Guest VM Filesystem Layout

The Linux guest uses a combination of a read-only EROFS root filesystem and a persistent Btrfs data volume.

### 1. VirtioFS Mounts
The host shares specific directories with the guest via VirtioFS.

*   **`/arcbox/runtime/bin`**: Maps to `~/.arcbox/runtime/bin/`. Contains `dockerd`, `containerd`, and `runc` [common/arcbox-constants/src/paths.rs:37-38]().
*   **`/arcbox/bin/vm-agent`**: Maps to `~/.arcbox/bin/vm-agent`. Used for sandbox microVM initialization [app/arcbox-daemon/src/startup/assets.rs:136-147]().

### 2. Persistent Storage (Btrfs)
The secondary disk (`/dev/vdb`) is formatted with Btrfs and divided into subvolumes for different runtimes.

| Guest Path | Subvolume | Purpose |
| :--- | :--- | :--- |
| `/var/lib/docker` | `@docker` | Docker images and containers [common/arcbox-constants/src/paths.rs:4]() |
| `/var/lib/containerd` | `@containerd` | Containerd state [common/arcbox-constants/src/paths.rs:9]() |
| `/var/lib/rancher/k3s` | `@k3s` | K3s data [common/arcbox-constants/src/paths.rs:12]() |

Sources: [common/arcbox-constants/src/paths.rs:1-38](), [app/arcbox-daemon/src/startup/assets.rs:136-147]()

## App Bundle & Seeding Logic

When ArcBox is distributed as a macOS App Bundle (`ArcBox.app`), it contains a pre-packaged set of assets to enable offline first-run.

### Bundle Structure
```text
ArcBox.app/Contents/
├── MacOS/ArcBox             # Main Desktop App
├── Frameworks/daemon.app/   # Bundled Daemon
├── Resources/
│   ├── assets/{version}/    # kernel, rootfs.erofs, manifest.json
│   ├── runtime/             # dockerd, containerd, runc
│   └── bin/arcbox-agent     # Linux agent binary
└── MacOS/xbin/              # Docker CLI tools (docker, compose)
```
Sources: [app/arcbox-daemon/src/startup/assets.rs:68-101](), [common/arcbox-constants/src/paths.rs:147-152]()

### Seeding Data Flow
The `seed_from_bundle` function detects if the daemon is running from a bundle and copies assets to `~/.arcbox/` if they are missing or different.

```mermaid
graph TD
    subgraph "App Bundle (Source)"
        B_ASSETS["Resources/assets/"]
        B_RUNTIME["Resources/runtime/"]
        B_AGENT["Resources/bin/arcbox-agent"]
    end

    subgraph "Data Seeding (arcbox-daemon)"
        SFB["seed_from_bundle()"]
        SDF["seed_dir_files()"]
        SDR["seed_dir_recursive()"]
        CIFC["copy_if_changed()"]
    end

    subgraph "Host Home (Destination)"
        H_BOOT["~/.arcbox/boot/"]
        H_RUNTIME["~/.arcbox/runtime/"]
        H_BIN["~/.arcbox/bin/arcbox-agent"]
    end

    B_ASSETS --> SFB
    B_RUNTIME --> SFB
    B_AGENT --> SFB

    SFB --> SDF
    SFB --> SDR
    SFB --> CIFC

    SDF -->|"copies manifest/kernel"| H_BOOT
    SDR -->|"copies binaries"| H_RUNTIME
    CIFC -->|"copies agent"| H_BIN
```
Sources: [app/arcbox-daemon/src/startup/assets.rs:102-150](), [app/arcbox-daemon/src/startup/assets.rs:190-205]()

## Configuration Management

ArcBox loads configuration from multiple levels of the filesystem using the `figment` library [app/arcbox-core/src/config.rs:40-43]().

1.  **Environment Variables**: `ARCBOX_*` (Highest priority) [app/arcbox-core/src/config.rs:116]().
2.  **User Config**: `~/.config/arcbox/config.toml` [app/arcbox-core/src/config.rs:115]().
3.  **System Config**: `/etc/arcbox/config.toml` [app/arcbox-core/src/config.rs:114]().
4.  **Default Values**: Hardcoded defaults based on the `ArcboxProfile` [app/arcbox-core/src/config.rs:113]().

Sources: [app/arcbox-core/src/config.rs:92-119](), [app/arcbox-core/src/config.rs:5-8]()

---

# Page: CI/CD, Testing & Release

# CI/CD, Testing & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-api-e2e.yml](.github/workflows/docker-api-e2e.yml)
- [.github/workflows/release-fleet-agent.yml](.github/workflows/release-fleet-agent.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [app/arcbox-api/README.md](app/arcbox-api/README.md)
- [app/arcbox-helper/src/server/fs_root.rs](app/arcbox-helper/src/server/fs_root.rs)
- [app/arcbox-helper/tests/e2e_fs_test.rs](app/arcbox-helper/tests/e2e_fs_test.rs)
- [fleet/arcbox-fleet-control-proto/buf.yaml](fleet/arcbox-fleet-control-proto/buf.yaml)
- [release-please-config.json](release-please-config.json)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/README.md](xtask/README.md)
- [xtask/src/commands/dev.rs](xtask/src/commands/dev.rs)
- [xtask/src/commands/macos.rs](xtask/src/commands/macos.rs)
- [xtask/src/commands/mod.rs](xtask/src/commands/mod.rs)
- [xtask/src/commands/release.rs](xtask/src/commands/release.rs)
- [xtask/src/commands/release/check_tool_updates.rs](xtask/src/commands/release/check_tool_updates.rs)
- [xtask/src/commands/release/fleet_asset.rs](xtask/src/commands/release/fleet_asset.rs)
- [xtask/src/commands/release/package_tarball.rs](xtask/src/commands/release/package_tarball.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



This page provides a high-level overview of the ArcBox automated pipelines, testing infrastructure, and release processes. The project utilizes GitHub Actions for continuous integration, cross-platform builds (macOS host and Linux guest), and automated code signing to ensure a seamless distribution of the ArcBox runtime.

## Automated Pipelines (CI/CD)

ArcBox employs a multi-track CI/CD strategy to handle the complexities of a macOS-based host application interacting with a Linux-based guest agent and a fleet management system.

### Continuous Integration
The primary CI workflow ensures code quality through standard Rust linting and unit testing. Due to the requirement for `Virtualization.framework`, these jobs run on Apple Silicon runners (`macos-26`) [.github/workflows/ci.yml:51]().
*   **Validation**: Runs `cargo fmt` and `cargo clippy` across the workspace, excluding the guest agent which requires cross-compilation [.github/workflows/ci.yml:80-89]().
*   **Proto Compatibility**: Uses `buf` to ensure that `arcbox-protocol` and `arcbox-fleet-control-proto` evolution remains wire-compatible and additive-only [.github/workflows/ci.yml:18-48](), [.github/workflows/ci.yml:118-144]().
*   **Testing**: Executes `cargo test` for all crates except the guest agent [.github/workflows/ci.yml:95]().
*   **Ad-hoc Signing**: For smoke testing within CI, the `arcbox-daemon` is signed with an ad-hoc signature and development entitlements [.github/workflows/ci.yml:97-101]().

### Release Pipelines
The release process is split into two independent tracks managed by `release-please` automation [.github/workflows/release-please.yml:1-30]():
1.  **Main Release**: Triggered by `v*` tags [.github/workflows/release.yml:1-6](). It builds macOS ARM64 host binaries (`abctl`, `arcbox-daemon`, `arcbox-helper`) and cross-compiles the guest agent (`arcbox-agent`) for `aarch64-unknown-linux-musl` [.github/workflows/release.yml:117-201]().
2.  **Fleet Agent Release**: Triggered by `fleet-agent-v*` tags [.github/workflows/release-fleet-agent.yml:1-13](). It builds and signs `arcbox-fleet-agent` for both macOS (ARM64/Intel) and Linux (AMD64/ARM64 musl) [.github/workflows/release-fleet-agent.yml:49-210]().

For details, see [CI/CD & Release Pipeline](#12.1).

**Sources:** [.github/workflows/ci.yml](), [.github/workflows/release.yml](), [.github/workflows/release-please.yml](), [.github/workflows/release-fleet-agent.yml]()

---

## Testing Infrastructure

ArcBox testing is divided into unit tests, integration tests for the virtualization stack, and end-to-end (E2E) compatibility tests.

### Docker API Compatibility
A dedicated workflow validates the `arcbox-daemon`'s Docker-compatible API. It starts the daemon in a headless mode (without a VM) to verify that HTTP endpoints respond correctly to standard Docker CLI requests [.github/workflows/docker-api-e2e.yml:53-58]().
*   **Endpoints Verified**: `/_ping`, `/version`, `/info`, and CRUD operations for `/volumes` and `/networks` [.github/workflows/docker-api-e2e.yml:75-184]().
*   **Tooling**: Validates interoperability with the official `docker` CLI tool [.github/workflows/docker-api-e2e.yml:186-202]().

### Development Orchestration (xtask)
The `xtask` crate serves as the repository-level automation entrypoint [xtask/README.md:1-6](). It provides commands for:
*   **Boot Assets**: Preparing `boot-assets/dev` from local checkouts or releases [xtask/src/main.rs:72-75](), [xtask/src/main.rs:129-130]().
*   **E2E Runner**: A stress runner for repeated E2E tests with artifact capture [xtask/src/main.rs:30-46]().
*   **Packaging**: The `package-tarball` command aggregates host and agent binaries into a signed distribution archive [xtask/src/commands/release/package_tarball.rs:10-67]().

For details, see [Test Infrastructure & E2E Testing](#12.2).

**Sources:** [.github/workflows/docker-api-e2e.yml](), [xtask/README.md](), [xtask/src/main.rs](), [xtask/src/commands/release/package_tarball.rs]()

---

## Code Signing & Security

Because ArcBox interacts with low-level system APIs and the macOS Hypervisor, all host binaries must be signed with specific identities and entitlements.

| Binary | Identifier | Entitlements | Role |
| :--- | :--- | :--- | :--- |
| `arcbox-daemon` | `com.arcboxlabs.desktop.daemon` | `arcbox.entitlements` | Required for `Virtualization.framework` [Makefile:83-88](). |
| `arcbox-helper` | `com.arcboxlabs.desktop.helper` | Standard | Privileged operations (routes, DNS) [Makefile:100-103](). |
| `abctl` | `com.arcboxlabs.desktop.cli` | Standard | User-facing CLI [Makefile:104-107](). |
| `arcbox-fleet-agent` | `com.arcboxlabs.fleet.agent` | Standard | Fleet runner service [.github/workflows/release-fleet-agent.yml:127-133](). |

The release pipeline automates the certificate import into a temporary keychain and signs binaries using the "Developer ID Application: ArcBox, Inc." identity [.github/workflows/release.yml:149-178]().

**Sources:** [Makefile](), [.github/workflows/release.yml](), [.github/workflows/release-fleet-agent.yml]()

---

## Code Entity Mapping

The following diagrams illustrate the relationship between CI/CD workflows and the resulting code artifacts.

### Build Artifact Flow
This diagram maps the `release.yml` and `release-fleet-agent.yml` jobs to the specific Cargo packages they produce.

```mermaid
graph TD
    subgraph "GitHub Actions Pipelines"
        MAIN_RELEASE["release.yml"]
        FLEET_RELEASE["release-fleet-agent.yml"]
    end

    subgraph "Cargo Workspace Packages"
        DAEMON_PKG["arcbox-daemon"]
        HELPER_PKG["arcbox-helper"]
        CLI_PKG["arcbox-cli"]
        AGENT_PKG["arcbox-agent"]
        FLEET_PKG["arcbox-fleet-agent"]
    end

    subgraph "Final Artifacts"
        MACOS_BUNDLE["arcbox-darwin-arm64.tar.gz"]
        LINUX_BIN["arcbox-fleet-agent-linux-musl"]
    end

    MAIN_RELEASE --> DAEMON_PKG
    MAIN_RELEASE --> HELPER_PKG
    MAIN_RELEASE --> CLI_PKG
    MAIN_RELEASE --> AGENT_PKG
    
    FLEET_RELEASE --> FLEET_PKG

    DAEMON_PKG --> MACOS_BUNDLE
    HELPER_PKG --> MACOS_BUNDLE
    CLI_PKG --> MACOS_BUNDLE
    AGENT_PKG --> MACOS_BUNDLE
    
    FLEET_PKG --> LINUX_BIN
```
**Sources:** [.github/workflows/release.yml:117-201](), [.github/workflows/release-fleet-agent.yml:49-154](), [xtask/src/commands/release/package_tarball.rs:17-36]()

### Test Harness Integration
This diagram bridges the E2E testing logic to the internal helper components that facilitate sandboxed testing.

```mermaid
graph LR
    subgraph "E2E Test Suite"
        E2E_FS["e2e_fs_test.rs"]
        FIXTURE["HelperFixture"]
    end

    subgraph "System Entities"
        HELPER_BIN["arcbox-helper (debug)"]
        TEST_ROOT["ARCBOX_HELPER_TEST_ROOT"]
    end

    subgraph "Helper Logic"
        FS_ROOT["FsRoot (server/fs_root.rs)"]
        CLIENT["arcbox-helper::client::Client"]
    end

    E2E_FS --> FIXTURE
    FIXTURE -- spawns --> HELPER_BIN
    FIXTURE -- configures --> TEST_ROOT
    HELPER_BIN -- uses --> FS_ROOT
    E2E_FS -- talks via --> CLIENT
    CLIENT -- RPC --> HELPER_BIN
```
**Sources:** [app/arcbox-helper/tests/e2e_fs_test.rs:27-88](), [app/arcbox-helper/src/server/fs_root.rs]()

---

# Page: CI/CD & Release Pipeline

# CI/CD & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-api-e2e.yml](.github/workflows/docker-api-e2e.yml)
- [.github/workflows/release-fleet-agent.yml](.github/workflows/release-fleet-agent.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [app/arcbox-api/README.md](app/arcbox-api/README.md)
- [app/arcbox-helper/src/server/fs_root.rs](app/arcbox-helper/src/server/fs_root.rs)
- [app/arcbox-helper/tests/e2e_fs_test.rs](app/arcbox-helper/tests/e2e_fs_test.rs)
- [fleet/arcbox-fleet-control-proto/buf.yaml](fleet/arcbox-fleet-control-proto/buf.yaml)
- [release-please-config.json](release-please-config.json)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/README.md](xtask/README.md)
- [xtask/src/commands/dev.rs](xtask/src/commands/dev.rs)
- [xtask/src/commands/macos.rs](xtask/src/commands/macos.rs)
- [xtask/src/commands/mod.rs](xtask/src/commands/mod.rs)
- [xtask/src/commands/release.rs](xtask/src/commands/release.rs)
- [xtask/src/commands/release/check_tool_updates.rs](xtask/src/commands/release/check_tool_updates.rs)
- [xtask/src/commands/release/fleet_asset.rs](xtask/src/commands/release/fleet_asset.rs)
- [xtask/src/commands/release/package_tarball.rs](xtask/src/commands/release/package_tarball.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



The ArcBox CI/CD infrastructure manages the automated lifecycle of the project, from linting and unit testing to the complex cross-compilation and code-signing requirements of macOS system software. The pipeline is split across several GitHub Actions workflows that handle host-side macOS binaries, Linux guest agents, and Docker API compatibility verification.

## Workflow Overview

The repository utilizes several primary workflows to maintain code quality and automate releases:

| Workflow | File | Trigger | Purpose |
|:---|:---|:---|:---|
| **CI** | `ci.yml` | Push/PR to `master`, `develop` | Linting, unit tests, and ad-hoc signed smoke tests. |
| **Docker API E2E** | `docker-api-e2e.yml` | Manual (`workflow_dispatch`) | Validates Docker Engine API compatibility (v1.24–v1.43). |
| **Release Build** | `release.yml` | Tag `v*` | Multi-track build for host binaries, guest agents, and crates.io publishing. |
| **Fleet Agent Release** | `release-fleet-agent.yml` | Tag `fleet-agent-v*` | Independent release track for the fleet-agent binary. |
| **Release Please** | `release-please.yml` | Push to `master` | Automated versioning, changelogs, and `Cargo.lock` maintenance. |

Sources: [.github/workflows/ci.yml:1-7](), [.github/workflows/release.yml:1-6](), [.github/workflows/docker-api-e2e.yml:1-6](), [.github/workflows/release-fleet-agent.yml:10-14](), [.github/workflows/release-please.yml:1-6]()

## Continuous Integration (CI)

The `ci.yml` workflow ensures that every change meets the project's standards. Because ArcBox relies on macOS-specific frameworks (Virtualization, Hypervisor), the primary CI job runs on `macos-26` (Apple Silicon) runners [.github/workflows/ci.yml:51]().

### Verification Steps
1.  **Proto Compatibility**: Checks for breaking changes in the control-plane wire contract using `buf` [.github/workflows/ci.yml:18-48]().
2.  **Linting**: Runs `cargo fmt --check` and `cargo clippy` across the workspace, excluding the Linux-specific `arcbox-agent` [.github/workflows/ci.yml:80-89]().
3.  **Swift Shim Linting**: Uses `swift-format` on the `virt/arcbox-vz/shim` directory [.github/workflows/ci.yml:82-83]().
4.  **Testing**: Executes `cargo test` for the host workspace [.github/workflows/ci.yml:94-95]().
5.  **Ad-hoc Signing**: Since `arcbox-daemon` requires specific entitlements to access `Virtualization.framework`, the CI pipeline performs ad-hoc signing using `bundle/arcbox.dev.entitlements` to allow smoke testing of the binary [.github/workflows/ci.yml:97-101]().
6.  **Smoke Tests**: Validates that `abctl`, `arcbox-daemon`, and `arcbox-helper` can at least execute `--help` without crashing [.github/workflows/ci.yml:103-110]().

Sources: [.github/workflows/ci.yml:18-110]()

## Release Pipeline & Code Signing

The `release.yml` workflow implements a multi-track build process to produce the final artifacts required for distribution.

### Track 1: macOS Host Binaries
This track builds the core management components (`abctl`, `arcbox-daemon`, `arcbox-helper`) for ARM64 macOS [.github/workflows/release.yml:117-120]().
*   **Certificate Management**: Imports the "Developer ID Application" certificate into a temporary keychain using `security import` [.github/workflows/release.yml:149-178]().
*   **Provisioning**: Installs the provisioning profile required for the daemon's restricted entitlements [.github/workflows/release.yml:179-181]().
*   **Production Signing**: Applies the `com.apple.security.virtualization` and `com.apple.vm.networking` entitlements to the daemon [.github/workflows/release.yml:195-201]().

### Track 2: Linux Guest Agent (musl)
The `arcbox-agent` and `vm-agent` must run inside the Linux guest VM. They are cross-compiled from a Linux runner to `aarch64-unknown-linux-musl` using the `musl-cross-make` toolchain [.github/workflows/release.yml:251-271](). This ensures a static binary that can run on the EROFS rootfs without external library dependencies [.github/workflows/release.yml:304-307]().

### Track 3: Packaging
The final stage uses `cargo xtask release package-tarball` to collect the signed host binaries and the guest agents into a single `.tar.gz` distribution with a matching `.sha256` checksum [.github/workflows/release.yml:333-356](). The `xtask` logic ensures that binaries retain `0755` permissions while bundle files stay `0644` [xtask/src/commands/release/package_tarball.rs:17-60]().

### Track 4: Crates.io Publishing
The workflow publishes the entire workspace (excluding `arcbox-hv`) to crates.io [.github/workflows/release.yml:59-61](). Due to rate-limiting on bulk updates, it uses a retry loop with backoff [.github/workflows/release.yml:101-112]().

### Code Entity Relationship: Release Pipeline
The following diagram illustrates the flow from source code to signed artifacts.

Title: Release Artifact Generation Flow
```mermaid
graph TD
    subgraph "Source_Code"
        A["arcbox-daemon"]
        B["arcbox-helper"]
        C["abctl"]
        D["arcbox-agent"]
    end

    subgraph "Build_Environment"
        MACOS["macos-26 Runner"]
        LINUX["ubuntu-latest Runner"]
        MUSL["aarch64-linux-musl-gcc"]
    end

    subgraph "Signing_Assets"
        CERT["Developer ID Certificate"]
        ENT["arcbox.entitlements"]
        PROF["Provisioning Profile"]
    end

    A -- "cargo build --release" --> DAEMON_BIN["arcbox-daemon (Unsigned)"]
    B -- "cargo build --release" --> HELPER_BIN["arcbox-helper (Unsigned)"]
    C -- "cargo build --release" --> ABCTL_BIN["abctl (Unsigned)"]
    D -- "cargo build --target musl" --> AGENT_BIN["arcbox-agent (Static)"]

    DAEMON_BIN -- "codesign + ENT + PROF" --> DAEMON_SIGNED["arcbox-daemon (Signed)"]
    HELPER_BIN -- "codesign" --> HELPER_SIGNED["arcbox-helper (Signed)"]
    ABCTL_BIN -- "codesign" --> ABCTL_SIGNED["abctl (Signed)"]

    DAEMON_SIGNED --> RELEASE["xtask release package-tarball"]
    HELPER_SIGNED --> RELEASE
    ABCTL_SIGNED --> RELEASE
    AGENT_BIN --> RELEASE
    RELEASE --> FINAL_PKG["arcbox-darwin-arm64.tar.gz"]
```
Sources: [.github/workflows/release.yml:117-201](), [.github/workflows/release.yml:251-307](), [xtask/src/commands/release/package_tarball.rs:17-60]()

## Docker API E2E Testing

The `docker-api-e2e.yml` workflow validates the `arcbox-docker` compatibility with the standard Docker Engine API. It starts a "headless" `arcbox-daemon` (without a VM) and uses `curl` to verify various endpoints [.github/workflows/docker-api-e2e.yml:48-57]().

### Tested Endpoints
*   **System**: `/_ping`, `/version`, `/info` [.github/workflows/docker-api-e2e.yml:75-94]()
*   **Containers**: `/v1.43/containers/json` (including boolean query param variations like `all=true` vs `all=1`) [.github/workflows/docker-api-e2e.yml:95-116]()
*   **Volumes/Networks**: Validates CRUD operations for volumes and networks [.github/workflows/docker-api-e2e.yml:132-184]()
*   **CLI Compatibility**: Installs the official `docker` CLI and runs `docker version` and `docker info` against the ArcBox socket [.github/workflows/docker-api-e2e.yml:186-201]()

Sources: [.github/workflows/docker-api-e2e.yml:75-201]()

## Release Automation (Release Please)

ArcBox uses `release-please` to automate versioning and changelog generation.

*   **Trigger**: On every push to the `master` branch [.github/workflows/release-please.yml:3-6]().
*   **Cargo.lock Synchronization**: After `release-please` creates a release PR, a secondary step runs `cargo update --workspace` to ensure the `Cargo.lock` is synchronized with the new version in `Cargo.toml`, allowing the release to build with `--locked` [.github/workflows/release-please.yml:31-65]().
*   **Downstream Updates**: Once a release is created, the workflow automatically creates a PR in the `arcbox-desktop` repository to bump the `arcbox.version` file [.github/workflows/release-please.yml:71-117]().

### Release Workflow Coordination
This diagram shows the interaction between the release automation and the build pipelines.

Title: Release Automation and Build Coordination
```mermaid
graph TD
    PUSH["git push to master"] --> RP["release-please-action"]
    RP -- "Create Release PR" --> PR["Release PR (vX.Y.Z)"]
    PR -- "Secondary Step" --> LOCK["cargo update --workspace"]
    LOCK -- "Commit" --> PR
    PR -- "Merge" --> TAG["git tag vX.Y.Z"]
    TAG -- "Trigger" --> RB["release.yml (Release Build)"]
    RB -- "Track 1" --> MACOS_B["macOS ARM64 Build & Sign"]
    RB -- "Track 2" --> LINUX_B["Linux musl Cross-Compile"]
    RB -- "Track 3" --> PKG["xtask package-tarball"]
    RB -- "Track 4" --> CRATES["cargo publish --workspace"]
    RB -- "Finish" --> GHR["GitHub Release with Assets"]
    GHR -- "Trigger" --> DSK["Update arcbox-desktop version"]
```
Sources: [.github/workflows/release-please.yml:9-117](), [.github/workflows/release.yml:3-6](), [release-please-config.json:1-44]()

## Development Makefile and xtask

The `Makefile` and `xtask` crate provide the local interface to the CI/CD logic.

*   **Signing**: The `Makefile` provides `sign-daemon` and `sign-all` targets that wrap `codesign` with the correct identifiers and entitlements [Makefile:76-110]().
*   **Local Dev**: `cargo xtask macos dev` builds and signs the daemon for local testing [xtask/src/commands/macos.rs:1-10]().
*   **Tool Updates**: `cargo xtask release check-tool-updates` automates the rotation of pinned versions in `assets.lock` [xtask/src/commands/release/check_tool_updates.rs:1-10]().

Sources: [Makefile:1-177](), [xtask/src/main.rs:1-215](), [xtask/README.md:1-75]()

---

# Page: Test Infrastructure & E2E Testing

# Test Infrastructure & E2E Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/system.rs](app/arcbox-api/src/system.rs)
- [app/arcbox-api/tests/icon_test.rs](app/arcbox-api/tests/icon_test.rs)
- [internal-docs/plans/network-fault-e2e.md](internal-docs/plans/network-fault-e2e.md)
- [internal-docs/plans/network-workload-e2e.md](internal-docs/plans/network-workload-e2e.md)
- [rpc/arcbox-protocol/proto/api.proto](rpc/arcbox-protocol/proto/api.proto)
- [tests/e2e/Cargo.toml](tests/e2e/Cargo.toml)
- [tests/e2e/README.md](tests/e2e/README.md)
- [tests/e2e/src/bin/hv_e2e.rs](tests/e2e/src/bin/hv_e2e.rs)
- [tests/e2e/src/boot_assets.rs](tests/e2e/src/boot_assets.rs)
- [tests/e2e/src/daemon.rs](tests/e2e/src/daemon.rs)
- [tests/e2e/src/docker.rs](tests/e2e/src/docker.rs)
- [tests/e2e/src/lib.rs](tests/e2e/src/lib.rs)
- [tests/e2e/src/net_fixtures.rs](tests/e2e/src/net_fixtures.rs)
- [tests/e2e/src/scenario.rs](tests/e2e/src/scenario.rs)
- [tests/e2e/tests/egress_throughput.rs](tests/e2e/tests/egress_throughput.rs)
- [tests/e2e/tests/idle_balloon.rs](tests/e2e/tests/idle_balloon.rs)
- [tests/e2e/tests/network_fault.rs](tests/e2e/tests/network_fault.rs)
- [tests/e2e/tests/network_workload.rs](tests/e2e/tests/network_workload.rs)
- [tests/e2e/tests/reconciler_teardown.rs](tests/e2e/tests/reconciler_teardown.rs)
- [tests/fex/README.md](tests/fex/README.md)
- [tests/fex/validate-fex.sh](tests/fex/validate-fex.sh)
- [virt/arcbox-hypervisor/tests/dirty_tracking_test.rs](virt/arcbox-hypervisor/tests/dirty_tracking_test.rs)
- [virt/arcbox-hypervisor/tests/snapshot_test.rs](virt/arcbox-hypervisor/tests/snapshot_test.rs)
- [virt/arcbox-hypervisor/tests/vcpu_e2e_test.rs](virt/arcbox-hypervisor/tests/vcpu_e2e_test.rs)
- [virt/arcbox-hypervisor/tests/vcpu_integration_test.rs](virt/arcbox-hypervisor/tests/vcpu_integration_test.rs)
- [virt/arcbox-virtio/tests/integration_tests.rs](virt/arcbox-virtio/tests/integration_tests.rs)
- [virt/arcbox-vm/examples/sandbox-smoke.rs](virt/arcbox-vm/examples/sandbox-smoke.rs)

</details>



ArcBox utilizes a multi-layered testing strategy ranging from low-level hypervisor integration tests to full end-to-end (E2E) workflows that exercise the entire stack, including the macOS `Virtualization.framework`, the guest agent, and the Docker compatibility layer.

## Test Harness & E2E Infrastructure

The E2E infrastructure is designed to validate the system in an environment as close to production as possible. This includes orchestrating the `arcbox-daemon`, managing temporary data directories, and verifying guest-side operations via vsock and the Docker API.

### Test Environment Orchestration
The `arcbox-e2e` crate provides the core harness for high-level validation. It utilizes `DaemonHandle` to spawn a signed `arcbox-daemon` under an isolated `--data-dir` [tests/e2e/src/daemon.rs:15-17](). This ensures that tests never interfere with a user's primary `~/.arcbox` installation [tests/e2e/README.md:31-35]().

Key components of the E2E harness:
*   **DaemonHandle**: Manages the lifecycle of the daemon under test, waiting for readiness on the `WatchSetupStatus` gRPC stream [tests/e2e/src/daemon.rs:15-19]().
*   **TestContext**: Encapsulates the temporary workspace, versioning, and cleanup logic for a test run [tests/e2e/src/boot_assets.rs:65-76]().
*   **RunMetrics**: Records phase timings (e.g., `daemon_ready`, `docker_pull`) and exports them as JSON for trend analysis [tests/e2e/src/metrics.rs:16-17]().
*   **Entitlement Signing**: The `signing::ensure_signed` fixture idempotently signs test binaries with the `com.apple.security.virtualization` entitlement required for macOS [tests/e2e/README.md:13-16]().

### Boot Asset Integration Testing
The `boot_assets` test suite serves as the primary functional gate. It verifies that the daemon can seed assets, boot the VM, and reach the `arcbox-agent` [tests/e2e/src/boot_assets.rs:170-203]().

| Test Phase | Description | Source |
| :--- | :--- | :--- |
| **Asset Seeding** | Verifies the daemon correctly populates the `boot/` directory from the bundle or CDN. | [tests/e2e/src/boot_assets.rs:20-22]() |
| **VM Readiness** | Monitors `WatchSetupStatus` until the VM reaches the `Running` state. | [tests/e2e/src/boot_assets.rs:20-22]() |
| **Docker API** | Executes `docker run` commands against the daemon's Unix socket using `DOCKER_HOST`. | [tests/e2e/src/docker.rs:106-112]() |
| **Virtio Debug** | On failure, captures a snapshot of virtio queue indices and kick counters. | [tests/e2e/src/boot_assets.rs:195-200]() |

**Sources:** [tests/e2e/src/daemon.rs:15-19](), [tests/e2e/src/boot_assets.rs:1-203](), [tests/e2e/README.md:1-138]()

---

## Network Workload & Fault Suites

The network testing infrastructure asserts the datapath under realistic developer workloads and synthetic faults to prevent regressions like "zombie flows" (where a connection hangs indefinitely after an upstream failure).

### Network Fixtures
The `net_fixtures.rs` module provides in-process origins and sinks that bind to `127.0.0.1:0`. The guest reaches these at `10.0.2.1:<port>` via the `TcpBridge` gateway translation [tests/e2e/src/net_fixtures.rs:5-8]().

*   **BlobServer**: An HTTP origin serving large streams of zeroes to measure egress throughput [tests/e2e/src/net_fixtures.rs:50-53]().
*   **ChaosOrigin**: Injects faults by serving a partial body and then sending a TCP `RST` via `SO_LINGER` [tests/e2e/src/net_fixtures.rs:135-145]().
*   **SlowSink**: A raw TCP reader with scriptable pauses to force host-side socket buffers to fill and trigger `WouldBlock` in the daemon [tests/e2e/src/net_fixtures.rs:182-186]().

### Workload Matrix (W1–W14)
The `network_workload.rs` suite drives the datapath with specific traffic shapes [tests/e2e/tests/network_workload.rs:1-31]():
*   **W2 Upload**: 256 MiB guest-to-host transfer against a paused reader to test retransmit recovery [tests/e2e/tests/network_workload.rs:56-68]().
*   **W3 Burst**: 64 concurrent downloads to stress per-flow fairness and connection setup [tests/e2e/tests/network_workload.rs:71-73]().
*   **W4 Churn**: 500 sequential fresh-connection requests to detect state leaks [tests/e2e/tests/network_workload.rs:78-80]().
*   **W14 Docker Build**: Validates context upload over vsock and `RUN`-step networking in a single compound flow [tests/e2e/tests/network_workload.rs:96-101]().

**Sources:** [tests/e2e/src/net_fixtures.rs:1-186](), [tests/e2e/tests/network_workload.rs:1-140](), [tests/e2e/tests/network_fault.rs:1-52]()

---

## Hypervisor & VMM Integration Tests

Low-level tests in `virt/` target the abstraction layer between Rust and the underlying hypervisor (macOS `Virtualization.framework` or Linux KVM).

### vCPU Lifecycle & Execution
Tests in `vcpu_e2e_test.rs` and `vcpu_integration_test.rs` verify that `DarwinVm` and `DarwinVcpu` manage hardware state correctly.
*   **Managed Execution**: Verifies that the framework handles the run loop for managed VMs [virt/arcbox-hypervisor/tests/vcpu_integration_test.rs:151-178]().
*   **Register Independence**: Ensures setting registers on one vCPU does not affect others [virt/arcbox-hypervisor/tests/vcpu_integration_test.rs:183-217]().

### Custom VMM Probe (hv_e2e)
The `hv_e2e` binary is a standalone probe that drives the `arcbox-hv` backend directly without the daemon. It validates:
*   **Vsock Agent RPC**: Basic communication with the guest agent.
*   **DAX & VirtioFS**: Memory mapping and filesystem access.
*   **Pause/Resume**: Hypervisor-level state suspension.

**Sources:** [virt/arcbox-hypervisor/tests/vcpu_integration_test.rs:25-217](), [tests/e2e/src/bin/hv_e2e.rs:1-50](), [tests/e2e/README.md:56-61]()

---

## Technical Data Flow: E2E Test Execution

This diagram illustrates how the `arcbox-e2e` harness orchestrates the daemon and fixtures to validate the network datapath.

Title: E2E Network Workload Workflow
```mermaid
sequenceDiagram
    participant H as "arcbox-e2e Harness"
    participant D as "arcbox-daemon"
    participant F as "net_fixtures (BlobServer)"
    participant G as "Guest Container"

    H->>F: Spawn BlobServer (bind 127.0.0.1:0)
    H->>D: Start Daemon (ARCBOX_DNS_PORT=random)
    D->>D: Wait for Agent Ready
    H->>G: docker run (wget http://10.0.2.1:PORT)
    G->>D: TCP SYN (Guest eth0)
    D->>D: TcpBridge: Translate 10.0.2.1 -> 127.0.0.1
    D->>F: Connect to Host Fixture
    F-->>D: HTTP Response Data
    D-->>G: Forward Data to Guest
    G-->>H: Exit Code 0
    H->>F: Verify timings() & reset
```

**Sources:** [tests/e2e/src/scenario.rs:30-99](), [tests/e2e/src/net_fixtures.rs:87-128](), [tests/e2e/tests/network_workload.rs:113-140]()

---

## Code Entity Map: Test Infrastructure

This diagram maps the testing suites and fixtures to the core system components they validate.

Title: Testing Infrastructure Mapping
```mermaid
graph TD
    subgraph "E2E Harness (tests/e2e)"
        DH["DaemonHandle"]
        TC["TestContext"]
        NF["net_fixtures.rs"]
    end

    subgraph "Daemon API (app/arcbox-api)"
        SYS["SystemServiceImpl"]
        STATS["StatsService"]
    end

    subgraph "VMM Layer (virt/)"
        HV_P["hv_e2e probe"]
        VCPU_T["vcpu_e2e_test.rs"]
        VMM["arcbox_vmm::VmBuilder"]
    end

    DH -->|Watches| SYS
    TC -->|Orchestrates| VMM
    NF -->|Validates| D_NET["arcbox-net datapath"]
    HV_P -->|Drives| VMM
    VCPU_T -->|Tests| V_HV["arcbox-hv / arcbox-vz"]
    
    subgraph "External Suites"
        FEX["tests/fex/validate-fex.sh"]
        D_CLI["scripts/docker-cli-e2e.sh"]
    end
    
    FEX -->|Validates| D_NET
    D_CLI -->|Tests| D_DOCKER["arcbox-docker"]
```

**Sources:** [tests/e2e/src/lib.rs:1-30](), [tests/e2e/src/daemon.rs:15-19](), [virt/arcbox-hypervisor/tests/vcpu_e2e_test.rs:108-180](), [tests/fex/README.md:26-28]()

---

# Page: Fleet Agent (arcbox-fleet-agent)

# Fleet Agent (arcbox-fleet-agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [fleet/CHANGELOG.md](fleet/CHANGELOG.md)
- [fleet/arcbox-fleet-agent/Cargo.toml](fleet/arcbox-fleet-agent/Cargo.toml)
- [fleet/arcbox-fleet-agent/src/attach.rs](fleet/arcbox-fleet-agent/src/attach.rs)
- [fleet/arcbox-fleet-agent/src/config.rs](fleet/arcbox-fleet-agent/src/config.rs)
- [fleet/arcbox-fleet-agent/src/control/client.rs](fleet/arcbox-fleet-agent/src/control/client.rs)
- [fleet/arcbox-fleet-agent/src/control/image.rs](fleet/arcbox-fleet-agent/src/control/image.rs)
- [fleet/arcbox-fleet-agent/src/control/lifecycle.rs](fleet/arcbox-fleet-agent/src/control/lifecycle.rs)
- [fleet/arcbox-fleet-agent/src/control/mod.rs](fleet/arcbox-fleet-agent/src/control/mod.rs)
- [fleet/arcbox-fleet-agent/src/control/settings.rs](fleet/arcbox-fleet-agent/src/control/settings.rs)
- [fleet/arcbox-fleet-agent/src/credentials.rs](fleet/arcbox-fleet-agent/src/credentials.rs)
- [fleet/arcbox-fleet-agent/src/docker.rs](fleet/arcbox-fleet-agent/src/docker.rs)
- [fleet/arcbox-fleet-agent/src/enroll.rs](fleet/arcbox-fleet-agent/src/enroll.rs)
- [fleet/arcbox-fleet-agent/src/fsutil.rs](fleet/arcbox-fleet-agent/src/fsutil.rs)
- [fleet/arcbox-fleet-agent/src/host.rs](fleet/arcbox-fleet-agent/src/host.rs)
- [fleet/arcbox-fleet-agent/src/main.rs](fleet/arcbox-fleet-agent/src/main.rs)
- [fleet/arcbox-fleet-agent/src/runner.rs](fleet/arcbox-fleet-agent/src/runner.rs)
- [fleet/arcbox-fleet-agent/src/settings.rs](fleet/arcbox-fleet-agent/src/settings.rs)
- [fleet/arcbox-fleet-agent/src/state.rs](fleet/arcbox-fleet-agent/src/state.rs)
- [fleet/arcbox-fleet-agent/tests/control.rs](fleet/arcbox-fleet-agent/tests/control.rs)
- [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto](fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto)
- [fleet/arcbox-fleet-proto/buf.yaml](fleet/arcbox-fleet-proto/buf.yaml)
- [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto](fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto)
- [fleet/arcbox-fleet-proto/src/lib.rs](fleet/arcbox-fleet-proto/src/lib.rs)

</details>



The **ArcBox Fleet Agent** is a cross-platform distributed runner system designed to enroll macOS and Linux hosts into a central Fleet Gateway to execute GitHub Actions jobs. It serves as the bridge between the GitHub Actions control plane and the local compute resources, providing isolated execution environments through Docker containers, macOS Virtual Machines, or native host processes.

The subsystem is implemented as a standalone binary, `arcbox-fleet-agent`, which can operate in a headless "quick" mode for farm deployments or as a long-running service with a local gRPC control plane for desktop-managed environments [fleet/arcbox-fleet-agent/src/main.rs:1-21]().

### System Context

The Fleet Agent sits at the edge of the ArcBox ecosystem, interacting with the central Gateway via the `fleet.v1` protocol and exposing a local management interface via `fleet.control.v1`.

```mermaid
graph TD
    subgraph "Cloud / Central"
        GW["Fleet Gateway"]
    end

    subgraph "Host Machine (macOS/Linux)"
        Agent["arcbox-fleet-agent"]
        Sock["agent.sock (Local gRPC)"]
        CLI["abctl / fleet-agent CLI"]
        
        subgraph "Execution Backends"
            Docker["Docker Container"]
            VM["macOS VM (arcbox-daemon)"]
            Host["Native Host Process"]
            WSL["WSL2 Interop (Windows)"]
        end
    end

    CLI -- "Control RPCs" --> Sock
    Sock --> Agent
    Agent -- "Attach (Bi-directional Stream)" --> GW
    Agent -- "Spawn" --> Docker
    Agent -- "Spawn" --> VM
    Agent -- "Spawn" --> Host
    Agent -- "Spawn" --> WSL

    style Agent stroke-width:4px
```
Sources: [fleet/arcbox-fleet-agent/src/main.rs:1-21](), [fleet/arcbox-fleet-agent/src/attach.rs:1-7](), [fleet/arcbox-fleet-agent/src/runner.rs:1-17]()

### Core Components

The agent's functionality is partitioned into several key architectural pillars:

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Agent Supervisor** | The central control plane within the process; manages enrollment state and the attachment loop. | `AgentSupervisor` [fleet/arcbox-fleet-agent/src/control/mod.rs:69](), `State` [fleet/arcbox-fleet-agent/src/control/mod.rs:156]() |
| **Runner Supervisor** | The admission authority; decides whether to accept or reject job offers based on host load. | `RunnerSupervisor` [fleet/arcbox-fleet-agent/src/runner.rs:148](), `JobSlot` [fleet/arcbox-fleet-agent/src/runner.rs:65]() |
| **Attachment Loop** | A durable outbound gRPC stream to the gateway with exponential backoff and heartbeating. | `attach::run` [fleet/arcbox-fleet-agent/src/attach.rs:160](), `HEARTBEAT_INTERVAL` [fleet/arcbox-fleet-agent/src/attach.rs:34]() |
| **Reactive State** | A single source of truth for agent status, observable via `tokio::sync::watch`. | `AgentState` [fleet/arcbox-fleet-agent/src/state.rs:127](), `AgentStateSnapshot` [fleet/arcbox-fleet-agent/src/state.rs:10]() |
| **Credential Store** | Secure persistence of the machine token using macOS Keychain or Linux file-based storage. | `Credential` [fleet/arcbox-fleet-agent/src/credentials.rs:14](), `KeychainStore` [fleet/arcbox-fleet-agent/src/credentials.rs:120]() |

### Operational Modes

The agent supports two primary modes of execution defined in `src/main.rs`:

1.  **Serve Mode**: The standard mode for managed desktops. It exposes `agent.sock` [fleet/arcbox-fleet-agent/src/control/mod.rs:67-73]() and allows external tools (like the ArcBox Desktop App) to drive the `Enroll`, `Drain`, and `Unenroll` lifecycles.
2.  **Quick Mode**: Designed for headless/farm deployments. It performs "socketless" actions where the enrollment token is provided directly via CLI, and the agent attaches immediately without exposing a local control API [fleet/arcbox-fleet-agent/src/main.rs:82-84]().

For details on the internal task orchestration and backend execution, see **[Fleet Agent Architecture & Lifecycle (#13.1)]**.

### Communication & Protocols

The agent utilizes two distinct Protobuf-based gRPC interfaces:

*   **Fleet Protocol (`fleet.v1`)**: The "Northbound" API used to communicate with the Fleet Gateway. It includes the `Attach` bi-directional stream for job dispatching and heartbeats [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto]().
*   **Control Protocol (`fleet.control.v1`)**: The "Southbound" API exposed on a local Unix Domain Socket (`agent.sock`). This allows local clients to query the `AgentStateSnapshot` and modify `AgentSettings` [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto]().

For details on message structures and the JIT (Just-In-Time) configuration flow, see **[Fleet Protocol & Control Plane API (#13.2)]**.

### Code Mapping: Gateway Interaction

This diagram bridges the natural language concept of "Gateway Connection" to the specific code entities that implement the durable streaming logic.

```mermaid
sequenceDiagram
    participant AG as AgentSupervisor
    participant AL as attach::run
    participant RS as RunnerSupervisor
    participant GW as FleetGatewayService

    AG->>AL: spawn(CancellationToken)
    loop Exponential Backoff
        AL->>GW: Attach(AttachRequest)
        GW-->>AL: Stream<AttachResponse>
        Note over AL,GW: Bidirectional gRPC Stream
        
        par Heartbeat
            AL->>GW: Msg::Heartbeat
        and Job Dispatch
            GW->>AL: Msg::ProvisionRunner
            AL->>RS: handle_offer(ProvisionRunner)
            RS-->>AL: Msg::RunnerAccepted / Rejected
            AL->>GW: AttachRequest(Verdict)
        end
    end
```
Sources: [fleet/arcbox-fleet-agent/src/attach.rs:160-170](), [fleet/arcbox-fleet-agent/src/runner.rs:148-154](), [fleet/arcbox-fleet-agent/src/control/mod.rs:115-120]()

### Admission Control & Backends

The agent acts as the final admission authority. It does not have a fixed number of "slots"; instead, it gates job acceptance on live host telemetry [fleet/arcbox-fleet-agent/src/runner.rs:15-17]():
*   **Load Ceiling**: Rejects if 1-minute load average per core exceeds `load_ceiling` (default 0.9) [fleet/arcbox-fleet-agent/src/config.rs:40]().
*   **Memory Floor**: Rejects if available RAM falls below `mem_floor_mib` (default 2048 MiB) [fleet/arcbox-fleet-agent/src/config.rs:42]().

Jobs are routed to backends based on advertised capabilities:
*   `BACKEND_DOCKER`: Linux jobs in containers [fleet/arcbox-fleet-agent/src/main.rs:4-6]().
*   `BACKEND_VM`: macOS jobs in disposable VMs via `arcbox-daemon` [fleet/arcbox-fleet-agent/src/runner.rs:10-12]().
*   `BACKEND_HOST_RUNNER`: Native execution for the host platform [fleet/arcbox-fleet-agent/src/runner.rs:12-14]().

Sources: [fleet/arcbox-fleet-agent/src/runner.rs:1-17](), [fleet/arcbox-fleet-agent/src/config.rs:39-46]()

---

# Page: Fleet Agent Architecture & Lifecycle

# Fleet Agent Architecture & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fleet/arcbox-fleet-agent/src/attach.rs](fleet/arcbox-fleet-agent/src/attach.rs)
- [fleet/arcbox-fleet-agent/src/backends.rs](fleet/arcbox-fleet-agent/src/backends.rs)
- [fleet/arcbox-fleet-agent/src/config.rs](fleet/arcbox-fleet-agent/src/config.rs)
- [fleet/arcbox-fleet-agent/src/control/client.rs](fleet/arcbox-fleet-agent/src/control/client.rs)
- [fleet/arcbox-fleet-agent/src/control/image.rs](fleet/arcbox-fleet-agent/src/control/image.rs)
- [fleet/arcbox-fleet-agent/src/control/lifecycle.rs](fleet/arcbox-fleet-agent/src/control/lifecycle.rs)
- [fleet/arcbox-fleet-agent/src/control/mod.rs](fleet/arcbox-fleet-agent/src/control/mod.rs)
- [fleet/arcbox-fleet-agent/src/control/settings.rs](fleet/arcbox-fleet-agent/src/control/settings.rs)
- [fleet/arcbox-fleet-agent/src/credentials.rs](fleet/arcbox-fleet-agent/src/credentials.rs)
- [fleet/arcbox-fleet-agent/src/docker.rs](fleet/arcbox-fleet-agent/src/docker.rs)
- [fleet/arcbox-fleet-agent/src/enroll.rs](fleet/arcbox-fleet-agent/src/enroll.rs)
- [fleet/arcbox-fleet-agent/src/fsutil.rs](fleet/arcbox-fleet-agent/src/fsutil.rs)
- [fleet/arcbox-fleet-agent/src/host.rs](fleet/arcbox-fleet-agent/src/host.rs)
- [fleet/arcbox-fleet-agent/src/main.rs](fleet/arcbox-fleet-agent/src/main.rs)
- [fleet/arcbox-fleet-agent/src/mock_daemon.rs](fleet/arcbox-fleet-agent/src/mock_daemon.rs)
- [fleet/arcbox-fleet-agent/src/runner.rs](fleet/arcbox-fleet-agent/src/runner.rs)
- [fleet/arcbox-fleet-agent/src/service.rs](fleet/arcbox-fleet-agent/src/service.rs)
- [fleet/arcbox-fleet-agent/src/settings.rs](fleet/arcbox-fleet-agent/src/settings.rs)
- [fleet/arcbox-fleet-agent/src/state.rs](fleet/arcbox-fleet-agent/src/state.rs)
- [fleet/arcbox-fleet-agent/src/update.rs](fleet/arcbox-fleet-agent/src/update.rs)
- [fleet/arcbox-fleet-agent/src/vm.rs](fleet/arcbox-fleet-agent/src/vm.rs)
- [fleet/arcbox-fleet-agent/tests/control.rs](fleet/arcbox-fleet-agent/tests/control.rs)
- [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto](fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto)
- [fleet/arcbox-fleet-proto/buf.yaml](fleet/arcbox-fleet-proto/buf.yaml)
- [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto](fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto)
- [fleet/arcbox-fleet-proto/src/lib.rs](fleet/arcbox-fleet-proto/src/lib.rs)

</details>



The `arcbox-fleet-agent` is a standalone binary for macOS and Linux that enrolls host machines into the ArcBox Fleet gateway to execute GitHub Actions jobs [fleet/arcbox-fleet-agent/src/main.rs:1-7](). It manages the full lifecycle of a runner—from credential exchange and persistent attachment to job admission control and multi-backend execution.

## Execution Modes

The agent supports two primary modes of operation to accommodate both managed desktop environments and headless "runner farm" deployments.

| Mode | Command | Description |
| :--- | :--- | :--- |
| **Serve** | `serve` | Starts the local control-plane API on `agent.sock`. Allows dynamic enrollment/unenrollment via the Desktop app or CLI while the process is running [fleet/arcbox-fleet-agent/src/main.rs:17-20](). |
| **Quick** | `quick run` | Socketless mode for headless environments. Requires a pre-existing credential from `quick enroll` and does not expose a control socket [fleet/arcbox-fleet-agent/src/main.rs:15-16](). |

**Sources:** [fleet/arcbox-fleet-agent/src/main.rs:15-20](), [fleet/arcbox-fleet-agent/src/main.rs:85-93]()

## Agent Architecture & Component Relationship

The agent is built around a reactive state container and a supervisor model that separates the durable gateway connection from the ephemeral job execution.

### Component Map
The following diagram maps high-level system responsibilities to their implementing code entities.

**Diagram: Fleet Agent Entity Mapping**
```mermaid
graph TD
    subgraph "Control Plane (Local)"
        "AgentSupervisor"["AgentSupervisor (control/mod.rs)"]
        "LifecycleService"["LifecycleService (control/lifecycle.rs)"]
        "SettingsStore"["SettingsStore (settings.rs)"]
    end

    subgraph "Reactive State"
        "AgentState"["AgentState (state.rs)"]
        "Snapshot"["AgentStateSnapshot (proto)"]
    end

    subgraph "Communication"
        "AttachLoop"["attach::run (attach.rs)"]
        "GatewayClient"["FleetGatewayServiceClient (proto)"]
    end

    subgraph "Execution"
        "RunnerSupervisor"["RunnerSupervisor (runner.rs)"]
        "Backends"["Backends (backends.rs)"]
    end

    "LifecycleService" -- "drives" --> "AgentSupervisor"
    "AgentSupervisor" -- "manages" --> "AttachLoop"
    "AttachLoop" -- "reuses" --> "RunnerSupervisor"
    "RunnerSupervisor" -- "queries" --> "AgentState"
    "AgentState" -- "notifies" --> "Snapshot"
    "RunnerSupervisor" -- "dispatches to" --> "Backends"
```
**Sources:** [fleet/arcbox-fleet-agent/src/control/mod.rs:69-72](), [fleet/arcbox-fleet-agent/src/state.rs:127-130](), [fleet/arcbox-fleet-agent/src/attach.rs:160-170](), [fleet/arcbox-fleet-agent/src/runner.rs:148-150]()

---

## AgentState: Reactive State Container

`AgentState` is a thread-safe, reactive container using `tokio::sync::watch` to broadcast state changes [fleet/arcbox-fleet-agent/src/state.rs:1-5](). It holds the `AgentStateSnapshot`, which includes:
* **Enrollment Status**: `Unenrolled`, `Attaching`, `Attached`, etc [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:116-136]().
* **In-Flight Jobs**: List of currently executing job IDs and architectures [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:155-159]().
* **Telemetry**: Live host load and memory metrics [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:168-173]().
* **Settings**: Reconciliation between `current` (active) and `target` (desired) configuration [fleet/arcbox-fleet-agent/src/state.rs:142-162]().

**Sources:** [fleet/arcbox-fleet-agent/src/state.rs:1-15](), [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:175-188]()

---

## The Attach Loop & Lifecycle

The `attach::run` function maintains a durable bidirectional gRPC stream to the Fleet gateway [fleet/arcbox-fleet-agent/src/attach.rs:1-2]().

### Lifecycle Flow
1. **Connect**: Establishes a TLS connection to the gateway using the `x-arcbox-machine-token` header [fleet/arcbox-fleet-agent/src/attach.rs:42-59]().
2. **Handshake**: Sends an `Attach` message containing the agent version and host capabilities [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto:149-160]().
3. **Heartbeat**: Sends `HostTelemetry` every 15 seconds [fleet/arcbox-fleet-agent/src/attach.rs:34]().
4. **Reconnect**: On transport failure, it implements exponential backoff (1s to 60s) [fleet/arcbox-fleet-agent/src/attach.rs:39-40]().
5. **Self-Update**: If the gateway returns `AgentUpdateRequired`, the loop triggers a binary swap and re-execs the process [fleet/arcbox-fleet-agent/src/attach.rs:67-74]().

**Sources:** [fleet/arcbox-fleet-agent/src/attach.rs:1-46](), [fleet/arcbox-fleet-agent/src/attach.rs:160-170](), [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto:13-21]()

---

## RunnerSupervisor & Admission Control

The `RunnerSupervisor` acts as the local admission authority [fleet/arcbox-fleet-agent/src/runner.rs:1-3](). Unlike traditional runners, capacity is not a fixed number; it is calculated per-offer based on host health.

### Admission Logic
When a `ProvisionRunner` offer arrives, the supervisor checks:
* **Load Ceiling**: Rejects if 1-minute load average per core exceeds `load_ceiling` (default 0.9) [fleet/arcbox-fleet-agent/src/config.rs:40](), [fleet/arcbox-fleet-agent/src/runner.rs:15-16]().
* **Memory Floor**: Rejects if available memory is below `mem_floor_mib` (default 2048 MiB) [fleet/arcbox-fleet-agent/src/config.rs:42]().
* **Duplicate Detection**: Parks redelivered offers if a job with the same ID is already starting [fleet/arcbox-fleet-agent/src/runner.rs:65-83]().

**Sources:** [fleet/arcbox-fleet-agent/src/runner.rs:1-17](), [fleet/arcbox-fleet-agent/src/config.rs:40-42](), [fleet/arcbox-fleet-agent/src/runner.rs:148-163]()

---

## Job Execution Backends

The agent dispatches jobs to different backends based on advertised `Capability` [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto:114-120]().

| Backend | Code Entity | Platform | Isolation |
| :--- | :--- | :--- | :--- |
| `BACKEND_DOCKER` | `DockerRunner` | Linux / macOS | Container (Bollard/Docker API) [fleet/arcbox-fleet-agent/src/docker.rs:3-5]() |
| `BACKEND_VM` | `VmRunner` | macOS | Disposable Guest VM via `arcbox-daemon` [fleet/arcbox-fleet-agent/src/vm.rs]() |
| `BACKEND_HOST_RUNNER` | `InteropRunner` | Linux / macOS | Process-level (Host `run.sh`) [fleet/arcbox-fleet-agent/src/main.rs:6-7]() |

### WSL Interop
On Windows hosts running the agent inside WSL2, the `InteropRunner` can execute jobs across the boundary using the `windows_runner_script` (e.g., `C:\actions-runner\run.cmd`) [fleet/arcbox-fleet-agent/src/config.rs:113-117]().

**Sources:** [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto:104-109](), [fleet/arcbox-fleet-agent/src/docker.rs:1-5](), [fleet/arcbox-fleet-agent/src/config.rs:113-117]()

---

## Credential Store

Machine credentials (`machine_id` and `machine_token`) are persisted to survive reboots [fleet/arcbox-fleet-agent/src/credentials.rs:1-3]().

* **macOS Keychain**: Uses the `login` Keychain. The item is scoped to the agent binary, preventing other processes from reading it without user interaction [fleet/arcbox-fleet-agent/src/credentials.rs:4-8]().
* **Linux File**: Stored as an owner-only (`0600`) JSON file in the data directory [fleet/arcbox-fleet-agent/src/credentials.rs:31-32]().

**Sources:** [fleet/arcbox-fleet-agent/src/credentials.rs:1-11](), [fleet/arcbox-fleet-agent/src/credentials.rs:30-36](), [fleet/arcbox-fleet-agent/src/credentials.rs:111-115]()

---

## AgentSupervisor Control Plane

In `serve` mode, the `AgentSupervisor` manages the high-level transitions of the agent's relationship with the gateway [fleet/arcbox-fleet-agent/src/control/mod.rs:1-6]().

**Diagram: Control Plane Logic Flow**
```mermaid
sequenceDiagram
    participant CLI as abctl fleet
    participant L as LifecycleService (gRPC)
    participant S as AgentSupervisor
    participant A as AttachLoop (Task)
    participant G as Fleet Gateway

    CLI->>L: Enroll(token)
    L->>S: enroll(token)
    S->>G: Enroll RPC (Unauthenticated)
    G-->>S: Credential (machine_token)
    S->>S: Persist to CredentialStore
    S->>A: Start Attach Task
    A->>G: Attach Stream (Authenticated)
    G-->>A: AttachAccepted
    A->>S: Update AgentState -> Attached
```

**Key Responsibilities:**
* **Enrollment Race Prevention**: Ensures only one enrollment or unenrollment occurs at a time via internal locking [fleet/arcbox-fleet-agent/src/control/mod.rs:148-152]().
* **Graceful Unenroll**: Calls the gateway to revoke the token, cancels the attach task, and clears local storage [fleet/arcbox-fleet-agent/src/enroll.rs:115-143]().
* **Drain/Resume**: Toggles the `draining` flag in `AgentState`, which `RunnerSupervisor` consults before accepting new offers [fleet/arcbox-fleet-agent/src/runner.rs:154-163]().

**Sources:** [fleet/arcbox-fleet-agent/src/control/mod.rs:1-32](), [fleet/arcbox-fleet-agent/src/control/mod.rs:148-161](), [fleet/arcbox-fleet-agent/src/enroll.rs:115-143]()

---

# Page: Fleet Protocol & Control Plane API

# Fleet Protocol & Control Plane API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fleet/arcbox-fleet-agent/src/attach.rs](fleet/arcbox-fleet-agent/src/attach.rs)
- [fleet/arcbox-fleet-agent/src/config.rs](fleet/arcbox-fleet-agent/src/config.rs)
- [fleet/arcbox-fleet-agent/src/control/client.rs](fleet/arcbox-fleet-agent/src/control/client.rs)
- [fleet/arcbox-fleet-agent/src/control/image.rs](fleet/arcbox-fleet-agent/src/control/image.rs)
- [fleet/arcbox-fleet-agent/src/control/lifecycle.rs](fleet/arcbox-fleet-agent/src/control/lifecycle.rs)
- [fleet/arcbox-fleet-agent/src/control/mod.rs](fleet/arcbox-fleet-agent/src/control/mod.rs)
- [fleet/arcbox-fleet-agent/src/control/settings.rs](fleet/arcbox-fleet-agent/src/control/settings.rs)
- [fleet/arcbox-fleet-agent/src/credentials.rs](fleet/arcbox-fleet-agent/src/credentials.rs)
- [fleet/arcbox-fleet-agent/src/docker.rs](fleet/arcbox-fleet-agent/src/docker.rs)
- [fleet/arcbox-fleet-agent/src/enroll.rs](fleet/arcbox-fleet-agent/src/enroll.rs)
- [fleet/arcbox-fleet-agent/src/fsutil.rs](fleet/arcbox-fleet-agent/src/fsutil.rs)
- [fleet/arcbox-fleet-agent/src/host.rs](fleet/arcbox-fleet-agent/src/host.rs)
- [fleet/arcbox-fleet-agent/src/main.rs](fleet/arcbox-fleet-agent/src/main.rs)
- [fleet/arcbox-fleet-agent/src/runner.rs](fleet/arcbox-fleet-agent/src/runner.rs)
- [fleet/arcbox-fleet-agent/src/settings.rs](fleet/arcbox-fleet-agent/src/settings.rs)
- [fleet/arcbox-fleet-agent/src/state.rs](fleet/arcbox-fleet-agent/src/state.rs)
- [fleet/arcbox-fleet-agent/tests/control.rs](fleet/arcbox-fleet-agent/tests/control.rs)
- [fleet/arcbox-fleet-control-proto/Cargo.toml](fleet/arcbox-fleet-control-proto/Cargo.toml)
- [fleet/arcbox-fleet-control-proto/build.rs](fleet/arcbox-fleet-control-proto/build.rs)
- [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto](fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto)
- [fleet/arcbox-fleet-proto/Cargo.toml](fleet/arcbox-fleet-proto/Cargo.toml)
- [fleet/arcbox-fleet-proto/buf.yaml](fleet/arcbox-fleet-proto/buf.yaml)
- [fleet/arcbox-fleet-proto/build.rs](fleet/arcbox-fleet-proto/build.rs)
- [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto](fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto)
- [fleet/arcbox-fleet-proto/src/lib.rs](fleet/arcbox-fleet-proto/src/lib.rs)

</details>



The ArcBox Fleet subsystem utilizes two distinct gRPC protocol layers to manage distributed GitHub Actions runners. The **Fleet Protocol** (`fleet.v1`) defines the wide-area communication between the `arcbox-fleet-agent` and the central `FleetGatewayService`. The **Control Plane API** (`fleet.control.v1`) defines the local-only interface exposed via `agent.sock`, allowing the ArcBox Desktop app and CLI to manage the agent's lifecycle, settings, and image pipeline.

## 1. Fleet Protocol (fleet.v1)

The `FleetGatewayService` is the primary interface for machines to join the fleet and receive job offers. It is designed for outbound-only connectivity from NAT'd environments [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto:5-7]().

### Enrollment & Attachment Flow
1.  **Enroll**: The agent exchanges a multi-use `enrollment_token` for a unique `machine_id` and a long-lived `machine_token` [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto:35-58]().
2.  **Attach**: A bidirectional stream authenticated via the `x-arcbox-machine-token` metadata header [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto:13-21]().
3.  **Heartbeat**: Periodic telemetry reports (CPU load, memory availability) sent to the gateway [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto:124-129]().

### Provisioning Flow: Offer & Verdict
The gateway dispatches jobs via `ProvisionRunner` messages. The agent acts as the admission authority, evaluating host load against `load_ceiling` and `mem_floor_mib` before accepting [fleet/arcbox-fleet-agent/src/runner.rs:1-7]().

**Diagram: Provisioning State Machine**
```mermaid
sequenceDiagram
    participant G as Fleet Gateway
    participant S as RunnerSupervisor
    participant B as Backend (Docker/VM/Host)

    G->>S: ProvisionRunner (offer_token, jit_config)
    S->>S: check_admission(load, mem)
    alt Admission::Accept
        S->>B: Start Runner (JIT Config)
        S->>G: RunnerAccepted (offer_token)
    else Admission::Reject
        S->>G: RunnerRejected (reason)
    end
    B-->>S: Exit Code
    S->>G: RunnerExited (hint)
```
**Sources:** [fleet/arcbox-fleet-agent/src/runner.rs:43-57](), [fleet/arcbox-fleet-agent/src/runner.rs:148-163](), [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto:131-141]()

## 2. Local Control Plane API (fleet.control.v1)

The agent exposes a gRPC server on a Unix domain socket at `~/.arcbox/fleet/agent.sock` [fleet/arcbox-fleet-agent/src/control/mod.rs:1-6](). This socket is restricted to `0600` permissions to ensure only the host user can control the runner [fleet/arcbox-fleet-agent/src/control/mod.rs:84-87]().

### Key Services
*   **`FleetLifecycleService`**: Manages `Enroll`, `Unenroll`, `Drain`, and `Resume` [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:11-36]().
*   **`FleetStateService`**: Provides a server-streaming `Watch` method that pushes `AgentStateSnapshot` updates whenever the internal state changes [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:102-106]().
*   **`FleetSettingsService`**: Manages persisted configuration like `gateway` URI, `docker_mode`, and `load_ceiling` [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:193-196]().
*   **`FleetImageService`**: Orchestrates the preparation of runner images (Linux OCI or macOS base images) [fleet/arcbox-fleet-agent/src/control/mod.rs:101-109]().

### Agent State Snapshot
The `AgentStateSnapshot` is the reactive core of the agent. It synchronizes the gateway's view of the machine with the local control plane [fleet/arcbox-fleet-agent/src/state.rs:1-5]().

| Field | Description | Source |
| :--- | :--- | :--- |
| `enrollment` | Enum: `Unenrolled`, `Attaching`, `Attached`, `Detached`, `Rejected`, `Updating`. | [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:116-136]() |
| `draining` | Boolean indicating if the agent is finishing jobs before stopping. | [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:179]() |
| `recent_verdicts` | A ring buffer of the last 20 admission decisions. | [fleet/arcbox-fleet-agent/src/state.rs:22-22]() |
| `telemetry` | Current host load and memory metrics. | [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:186]() |

**Sources:** [fleet/arcbox-fleet-agent/src/state.rs:127-188](), [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:175-188]()

## 3. Image Preparation Pipeline

The Fleet Agent implements a "target → current" promotion model for runner images. This allows the agent to download and verify new images in the background without interrupting active jobs.

1.  **Target Setting**: A client calls `UpdateSettings` to set a new `linux_runner_image` or `macos_runner_image` target [fleet/arcbox-fleet-agent/src/control/settings.rs:77-79]().
2.  **Prepare**: The client calls `FleetImageService.Prepare`. The agent pulls the target image via the appropriate backend (e.g., `DockerRunner` for Linux) [fleet/arcbox-fleet-agent/src/control/image.rs]().
3.  **Promotion**: Once the pull and verification succeed, the `target` value is promoted to `current` in the `AgentState` [fleet/arcbox-fleet-agent/src/control/settings.rs:75-76]().

**Diagram: Image Promotion Logic**
```mermaid
graph TD
    subgraph "AgentState (InMemory)"
        T["Target Image Setting"]
        C["Current Image Setting"]
    end

    API["FleetSettingsService.UpdateSettings"] -->|Update| T
    IMG["FleetImageService.Prepare"] -->|Verify & Pull| B["Backend (Docker/VM)"]
    B -->|Success| P["Promote Target to Current"]
    P -->|Update| C
```
**Sources:** [fleet/arcbox-fleet-agent/src/control/settings.rs:75-99](), [fleet/arcbox-fleet-agent/src/state.rs:142-162]()

## 4. Reconnect & Backoff Logic

The `Attach` stream is managed by a durable loop in `attach.rs`. It handles transport failures, gateway-initiated evictions, and mandatory self-updates [fleet/arcbox-fleet-agent/src/attach.rs:1-7]().

*   **Exponential Backoff**: Reconnects start at 1s and scale to 60s [fleet/arcbox-fleet-agent/src/attach.rs:39-40]().
*   **JIT Config Integrity**: If a connection drops, the `RunnerSupervisor` preserves in-flight jobs. Verdicts for jobs that finish during a disconnect are queued in `egress_rx` and delivered upon the next successful `Attach` [fleet/arcbox-fleet-agent/src/attach.rs:148-153]().
*   **Agent Updates**: If the gateway returns an `AgentUpdate` (version mismatch), the agent enters the `ENROLLMENT_UPDATING` state, performs a self-update, and re-executes the binary [fleet/arcbox-fleet-agent/src/attach.rs:67-82]().

**Diagram: Attach Loop & State Transitions**
```mermaid
stateDiagram-v2
    [*] --> Unenrolled
    Unenrolled --> Enrolling: FleetLifecycleService.Enroll
    Enrolling --> Attaching: Credential Persisted
    Attaching --> Attached: AttachAccepted
    Attached --> Attaching: Transport Error (Backoff)
    Attached --> Updating: AgentUpdate Pushed
    Updating --> [*]: Re-exec Binary
    Attached --> Detached: participate = false
    Detached --> Attaching: participate = true
```
**Sources:** [fleet/arcbox-fleet-agent/src/attach.rs:160-200](), [fleet/arcbox-fleet-agent/src/control/mod.rs:148-162](), [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto:116-136]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [app/AGENTS.md](app/AGENTS.md)
- [app/arcbox-api/src/grpc/snapshot.rs](app/arcbox-api/src/grpc/snapshot.rs)
- [app/arcbox-cli/README.md](app/arcbox-cli/README.md)
- [common/splicetcp/Cargo.toml](common/splicetcp/Cargo.toml)
- [common/splicetcp/README.md](common/splicetcp/README.md)
- [common/splicetcp/src/direct_rx.rs](common/splicetcp/src/direct_rx.rs)
- [common/splicetcp/src/tcp_bridge/fast_path.rs](common/splicetcp/src/tcp_bridge/fast_path.rs)
- [common/splicetcp/src/tcp_bridge/handshake.rs](common/splicetcp/src/tcp_bridge/handshake.rs)
- [common/splicetcp/src/tcp_bridge/mod.rs](common/splicetcp/src/tcp_bridge/mod.rs)
- [common/splicetcp/src/tcp_bridge/tests.rs](common/splicetcp/src/tcp_bridge/tests.rs)
- [fleet/CHANGELOG.md](fleet/CHANGELOG.md)
- [fleet/arcbox-fleet-agent/Cargo.toml](fleet/arcbox-fleet-agent/Cargo.toml)
- [fleet/arcbox-fleet-agent/src/attach.rs](fleet/arcbox-fleet-agent/src/attach.rs)
- [fleet/arcbox-fleet-agent/src/config.rs](fleet/arcbox-fleet-agent/src/config.rs)
- [fleet/arcbox-fleet-agent/src/control/client.rs](fleet/arcbox-fleet-agent/src/control/client.rs)
- [fleet/arcbox-fleet-agent/src/control/image.rs](fleet/arcbox-fleet-agent/src/control/image.rs)
- [fleet/arcbox-fleet-agent/src/control/lifecycle.rs](fleet/arcbox-fleet-agent/src/control/lifecycle.rs)
- [fleet/arcbox-fleet-agent/src/control/mod.rs](fleet/arcbox-fleet-agent/src/control/mod.rs)
- [fleet/arcbox-fleet-agent/src/control/settings.rs](fleet/arcbox-fleet-agent/src/control/settings.rs)
- [fleet/arcbox-fleet-agent/src/credentials.rs](fleet/arcbox-fleet-agent/src/credentials.rs)
- [fleet/arcbox-fleet-agent/src/docker.rs](fleet/arcbox-fleet-agent/src/docker.rs)
- [fleet/arcbox-fleet-agent/src/enroll.rs](fleet/arcbox-fleet-agent/src/enroll.rs)
- [fleet/arcbox-fleet-agent/src/fsutil.rs](fleet/arcbox-fleet-agent/src/fsutil.rs)
- [fleet/arcbox-fleet-agent/src/host.rs](fleet/arcbox-fleet-agent/src/host.rs)
- [fleet/arcbox-fleet-agent/src/main.rs](fleet/arcbox-fleet-agent/src/main.rs)
- [fleet/arcbox-fleet-agent/src/runner.rs](fleet/arcbox-fleet-agent/src/runner.rs)
- [fleet/arcbox-fleet-agent/src/settings.rs](fleet/arcbox-fleet-agent/src/settings.rs)
- [fleet/arcbox-fleet-agent/src/state.rs](fleet/arcbox-fleet-agent/src/state.rs)
- [fleet/arcbox-fleet-agent/tests/control.rs](fleet/arcbox-fleet-agent/tests/control.rs)
- [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto](fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto)
- [fleet/arcbox-fleet-proto/buf.yaml](fleet/arcbox-fleet-proto/buf.yaml)
- [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto](fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto)
- [fleet/arcbox-fleet-proto/src/lib.rs](fleet/arcbox-fleet-proto/src/lib.rs)
- [guest/arcbox-agent/Cargo.toml](guest/arcbox-agent/Cargo.toml)
- [guest/arcbox-agent/src/agent/linux/btrfs.rs](guest/arcbox-agent/src/agent/linux/btrfs.rs)
- [guest/arcbox-agent/src/dns.rs](guest/arcbox-agent/src/dns.rs)
- [guest/arcbox-agent/src/dns_server.rs](guest/arcbox-agent/src/dns_server.rs)
- [guest/arcbox-agent/src/docker_events.rs](guest/arcbox-agent/src/docker_events.rs)
- [guest/arcbox-agent/src/init.rs](guest/arcbox-agent/src/init.rs)
- [guest/arcbox-agent/src/lib.rs](guest/arcbox-agent/src/lib.rs)
- [guest/arcbox-agent/src/main.rs](guest/arcbox-agent/src/main.rs)
- [guest/arcbox-agent/src/sandbox.rs](guest/arcbox-agent/src/sandbox.rs)
- [guest/arcbox-agent/src/supervisor.rs](guest/arcbox-agent/src/supervisor.rs)
- [tests/e2e/AGENTS.md](tests/e2e/AGENTS.md)
- [virt/AGENTS.md](virt/AGENTS.md)
- [virt/arcbox-net-inject/Cargo.toml](virt/arcbox-net-inject/Cargo.toml)
- [virt/arcbox-net-inject/src/inject.rs](virt/arcbox-net-inject/src/inject.rs)
- [virt/arcbox-net-inject/src/inline_conn.rs](virt/arcbox-net-inject/src/inline_conn.rs)
- [virt/arcbox-virtio-blk/AGENTS.md](virt/arcbox-virtio-blk/AGENTS.md)
- [virt/arcbox-vmm/AGENTS.md](virt/arcbox-vmm/AGENTS.md)
- [virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs](virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/inline_sink.rs](virt/arcbox-vmm/src/vmm/darwin_hv/inline_sink.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs](virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs](virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs)
- [virt/arcbox-vmm/src/vmm/mod.rs](virt/arcbox-vmm/src/vmm/mod.rs)
- [virt/arcbox-vz/README.md](virt/arcbox-vz/README.md)
- [xtask/AGENTS.md](xtask/AGENTS.md)

</details>



This glossary defines the technical terms, abbreviations, and domain-specific concepts used throughout the ArcBox codebase. It serves as a reference for onboarding engineers to understand the mapping between high-level architectural concepts and their concrete implementations.

## Core System Concepts

### Three-Tier Runtime Model
ArcBox operates on a tiered architecture that separates the host environment from the guest workloads.
*   **Machine (L1):** The primary Linux Virtual Machine managed by `arcbox-daemon`. It runs the `arcbox-agent` as PID 1 and hosts the container runtimes.
*   **Sandbox (L2):** MicroVMs (based on Firecracker) launched *inside* the Machine tier for high-density, isolated execution of untrusted code or AI agents.
*   **Container (L3):** Standard OCI containers (Docker/Kubernetes) running within the Machine tier.

### HostLayout
A central structure in `arcbox-constants` that defines the standard filesystem hierarchy for ArcBox on the host (typically under `~/.arcbox`). It resolves paths for sockets, logs, and data directories.
*   **Implementation:** `HostLayout` in [common/arcbox-constants/src/paths.rs:25-130]().
*   **Key Paths:**
    *   `run/`: Unix sockets for Docker (`docker.sock`) and gRPC (`arcbox-grpc.sock`).
    *   `log/`: Logs for the daemon, agent, and helper.
    *   `data/`: Persistent VM state and disk images.

### SetupPhase
A state machine used during `arcbox-daemon` startup to track and report the progress of the system initialization to clients (like the CLI or Desktop app).
*   **Implementation:** `SetupPhase` enum in [rpc/arcbox-protocol/proto/api.proto]() (generated) and used in [app/arcbox-daemon/src/main.rs:107-127]().

---

## Virtualization & Hardware Emulation

### VMM (Virtual Machine Monitor)
The orchestration layer that manages the lifecycle of a Virtual Machine. It abstracts platform-specific hypervisors (Apple Virtualization.framework or Hypervisor.framework on macOS, KVM on Linux).
*   **Code Entity:** `Vmm` struct in [virt/arcbox-vmm/src/vmm/mod.rs:63-180]().
*   **Backends:**
    *   `darwin`: Virtualization.framework managed execution [virt/arcbox-vmm/src/vmm/darwin.rs]().
    *   `darwin_hv`: Custom Hypervisor.framework implementation for full control over VirtIO [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:1-16]().
    *   `linux`: KVM backend for Linux hosts [virt/arcbox-vmm/src/vmm/linux.rs]().

### VirtIO Devices
Standardized paravirtualized devices used by the VM for high-performance I/O.
*   **VirtioFS:** Provides shared filesystem access between host and guest. Implementation: [virt/arcbox-virtio/src/fs.rs:1-20]().
*   **VirtioNet:** Network interface emulation. In ArcBox, this often connects to a user-space TCP/IP stack (`smoltcp`).
*   **VirtioBlk:** Block device emulation for the rootfs (EROFS) and data disks (Btrfs). Implementation: [virt/arcbox-virtio/src/blk.rs:1-15]().

### Rosetta x86_64 Translation
A feature on Apple Silicon that allows the Linux guest to execute x86_64 binaries with near-native performance.
*   **Implementation:** Registered via `binfmt_misc` during guest initialization in [guest/arcbox-agent/src/init.rs:108-112]().

### System Entity Mapping: Virtualization Stack
The following diagram bridges the high-level virtualization concepts to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Host Code Space (Rust)"
        Daemon["arcbox-daemon"] -- "builds" --> VBuilder["VmBuilder (arcbox-vmm)"]
        VBuilder -- "configures" --> VmmEntity["Vmm (virt/arcbox-vmm/src/vmm/mod.rs)"]
        VmmEntity -- "uses" --> DVm["DarwinVm (arcbox-hypervisor)"]
        VmmEntity -- "uses" --> HvVcpu["HvVcpu (arcbox-hv)"]
        
        subgraph "Hardware Emulation (VirtIO)"
            VmmEntity -- "manages" --> VFS["VirtioFileSystem (virt/arcbox-virtio/src/fs.rs)"]
            VmmEntity -- "manages" --> VNet["VirtioNet (virt/arcbox-virtio/src/net.rs)"]
            VmmEntity -- "manages" --> VBlk["VirtioBlock (virt/arcbox-virtio/src/blk.rs)"]
        end
    end

    subgraph "Guest Space (Linux)"
        Agent["arcbox-agent (PID 1)"]
        Kernel["Linux Kernel (arcbox-boot)"]
    end

    VmmEntity -- "boots" --> Kernel
    Kernel -- "runs" --> Agent
```
*Sources: [virt/arcbox-vmm/src/vmm/mod.rs:63-180](), [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:1-16](), [guest/arcbox-agent/src/init.rs:30-115]()*

---

## Networking Domain

### User-Space Datapath
ArcBox routes guest traffic through a user-space process (`arcbox-net`) using a `socketpair`. This allows for fine-grained control over DNS and NAT without requiring root privileges.
*   **Code Entity:** `NetworkDatapath` in [virt/arcbox-net/src/darwin/datapath_loop.rs:69-94]().

### TcpBridge & Fast-Path
The component responsible for managing the mapping between guest TCP connections and host-side sockets. It handles the "SYN gate" logic to promote connections to a zero-copy fast-path.
*   **Implementation:** `TcpBridge` in [common/splicetcp/src/tcp_bridge/mod.rs]().
*   **Fast-Path:** Intercepts guest frames and splices them directly to host streams. Implementation: [common/splicetcp/src/tcp_bridge/fast_path.rs:77-119]().

---

## Guest Operations

### ArcBox Agent (`arcbox-agent`)
The binary running inside the Linux guest. When running as PID 1, it performs system initialization and handles RPC requests from the host.
*   **Initialization:** `init_system` mounts tmpfs layers and configures networking [guest/arcbox-agent/src/init.rs:30-115]().
*   **RPC Handler:** Processes requests over `vsock`. Implementation: [guest/arcbox-agent/src/rpc.rs:1-100]().

### Fleet Agent (`arcbox-fleet-agent`)
A standalone binary for macOS and Linux that enrolls with a Fleet gateway to run GitHub Actions jobs.
*   **Implementation:** [fleet/arcbox-fleet-agent/src/main.rs:1-21]().
*   **Attach Loop:** Manages the bidirectional stream to the gateway with exponential backoff [fleet/arcbox-fleet-agent/src/attach.rs:160-165]().

### Fleet Control-Plane
A local gRPC server (`agent.sock`) that allows the CLI or Desktop app to drive the fleet agent's lifecycle (enroll, drain, resume, unenroll).
*   **Implementation:** `serve` function in [fleet/arcbox-fleet-agent/src/control/mod.rs:67-113]().

### Guest Entity Mapping: Fleet & RPC
This diagram illustrates the control flow for the Fleet subsystem.

```mermaid
graph LR
    subgraph "Control Plane (Local)"
        CLI["arcbox-fleet-agent CLI"] -- "gRPC" --> CtrlServer["control::serve (fleet/arcbox-fleet-agent/src/control/mod.rs)"]
        CtrlServer -- "manages" --> Supervisor["AgentSupervisor"]
    end

    subgraph "Gateway Communication"
        Supervisor -- "spawns" --> AttachLoop["attach::run (fleet/arcbox-fleet-agent/src/attach.rs)"]
        AttachLoop -- "bidirectional gRPC" --> Gateway["Fleet Gateway"]
    end

    subgraph "Job Execution"
        AttachLoop -- "dispatches" --> RunnerSup["RunnerSupervisor (fleet/arcbox-fleet-agent/src/runner.rs)"]
        RunnerSup -- "executes" --> Docker["DockerRunner"]
        RunnerSup -- "executes" --> VM["VmRunner"]
    end
```
*Sources: [fleet/arcbox-fleet-agent/src/main.rs:78-118](), [fleet/arcbox-fleet-agent/src/control/mod.rs:67-113](), [fleet/arcbox-fleet-agent/src/attach.rs:160-165]()*

---

## Domain Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **CID** | Context ID | The address of a VM in the `vsock` protocol (Host=2, Guest=3) [virt/arcbox-vmm/src/vmm/mod.rs:56](). |
| **GIC** | Generic Interrupt Controller | ARM hardware interrupt controller emulated in `darwin_hv` [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:14-15](). |
| **SPI** | Shared Peripheral Interrupt | Interrupt lines used for VirtIO devices in GIC [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:89-91](). |
| **WFI** | Wait For Interrupt | CPU instruction that parks a vCPU until an interrupt arrives [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:51-55](). |
| **EROFS** | Enhanced Read-Only File System | Immutable format for the guest rootfs [guest/arcbox-agent/src/init.rs:3-10](). |
| **JIT** | Just-In-Time | Used in Fleet for runner configuration (`--jitconfig`) [fleet/arcbox-fleet-agent/src/main.rs:7](). |

*Sources: [virt/arcbox-vmm/src/vmm/mod.rs:1-180](), [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:1-100](), [fleet/arcbox-fleet-agent/src/main.rs:1-21]()*