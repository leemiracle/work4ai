<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 1 ArcBox Overview · fetched 2026-11-16 -->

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

