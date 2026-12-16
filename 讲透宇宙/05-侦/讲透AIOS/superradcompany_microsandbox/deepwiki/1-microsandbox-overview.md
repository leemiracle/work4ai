<!-- source: DeepWiki mcp.deepwiki.com · repo superradcompany/microsandbox · page 1 Microsandbox Overview · fetched 2026-11-16 -->

# Microsandbox Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [docs/changelog/2026-07-05.mdx](docs/changelog/2026-07-05.mdx)
- [docs/getting-started/introduction.mdx](docs/getting-started/introduction.mdx)
- [docs/getting-started/quickstart.mdx](docs/getting-started/quickstart.mdx)
- [docs/sandboxes/lifecycle.mdx](docs/sandboxes/lifecycle.mdx)
- [docs/sandboxes/secrets.mdx](docs/sandboxes/secrets.mdx)
- [sdk/node-ts/npm/darwin-arm64/package.json](sdk/node-ts/npm/darwin-arm64/package.json)
- [sdk/node-ts/npm/linux-arm64-gnu/package.json](sdk/node-ts/npm/linux-arm64-gnu/package.json)
- [sdk/node-ts/npm/linux-x64-gnu/package.json](sdk/node-ts/npm/linux-x64-gnu/package.json)
- [sdk/node-ts/package.json](sdk/node-ts/package.json)

</details>



Microsandbox is a high-performance execution engine designed to run AI agents and untrusted code within hardware-isolated environments [README.md:28-32](). It leverages microVM technology to provide the security of a virtual machine with the startup speed of a container [README.md:33-36]().

By wrapping `msb_krun` (a `libkrun`-based VMM), Microsandbox creates lightweight virtual machines that boot in under 100ms [README.md:36](). It is specifically architected to serve as an **embedded runtime**: it runs as a child process of your application with no long-running daemon or root privileges required [README.md:37](), [docs/getting-started/quickstart.mdx:21]().

### Why Microsandbox?

Traditional isolation methods often force a trade-off between security and performance. Microsandbox addresses these by utilizing hardware-level virtualization rather than shared-kernel namespaces [docs/getting-started/introduction.mdx:7-9]().

| Feature | Microsandbox | Traditional Containers (Docker) | Traditional VMs |
| :--- | :--- | :--- | :--- |
| **Isolation** | Hardware-level (KVM/HVF/WHP) [README.md:32](), [docs/getting-started/quickstart.mdx:8-9]() | Process-level (Namespaces) [docs/getting-started/introduction.mdx:23]() | Full Hardware Virtualization |
| **Kernel** | Separate Guest Kernel per Sandbox [docs/getting-started/introduction.mdx:9]() | Shared Host Kernel [docs/getting-started/introduction.mdx:23]() | Full Guest OS Kernel |
| **Startup** | < 100ms [README.md:36]() | 50-150ms | 10s - 60s |
| **Runtime Model** | Embedded (No Daemon) [README.md:37]() | Daemon-based (dockerd) | Hypervisor-managed |

**Sources:** [README.md:28-40](), [docs/getting-started/introduction.mdx:7-11](), [docs/getting-started/quickstart.mdx:7-9]()

---

### System Architecture & Code Entities

The system follows an embedded process model. When an SDK calls `Sandbox::create()`, it initiates the VMM lifecycle directly from the application process [README.md:129](), [docs/getting-started/quickstart.mdx:140-145]().

#### High-Level Data Flow
The following diagram illustrates how a request moves from an SDK into a secure execution environment.

```mermaid
graph TD
    subgraph "ApplicationProcess"
        A["SDK (Rust/TS/Python/Go)"] -- "Sandbox::builder()" --> B["SandboxBuilder"]
        B -- "create()" --> C["Sandbox"]
    end

    subgraph "HostRuntimeLayer"
        C -- "Spawn" --> D["msb_krun / libkrun"]
        D -- "virtio-console" --> E["AgentRelay"]
    end

    subgraph "IsolatedMicroVM"
        D -- "Boot" --> F["GuestKernel (libkrunfw)"]
        F -- "PID 1" --> G["agentd"]
        E -- "CBOR Protocol" --> G
        G -- "exec / fs / net" --> H["UserCode / Agent"]
    end
    
    style C font-weight:bold
    style G font-weight:bold
```
**Sources:** [docs/getting-started/quickstart.mdx:140-145](), [Cargo.toml:5-21](), [README.md:129-130]()

#### Code Entity Mapping
This diagram maps logical system components to their primary identifiers and crate locations in the Rust workspace.

```mermaid
classDiagram
    class SDK_Entry {
        <<Crate: sdk/rust>>
        Sandbox
        SandboxBuilder
        SandboxFs
    }
    class VMM_Runtime {
        <<Crate: crates/runtime>>
        VmBuilder
        VmConfig
        Config
    }
    class Guest_Agent {
        <<Binary: crates/agentd>>
        agentd
        AgentClient
    }
    class Protocol_Layer {
        <<Crate: crates/protocol>>
        Message
        MessageType
    }
    class Image_Manager {
        <<Crate: crates/image>>
        RegistryClient
        GlobalCache
        PullPolicy
    }

    SDK_Entry ..> VMM_Runtime : "Configures VM"
    VMM_Runtime ..> Guest_Agent : "Relays via virtio-console"
    Guest_Agent ..> Protocol_Layer : "Uses CBOR wire format"
    SDK_Entry ..> Image_Manager : "Pulls OCI Layers"
```
**Sources:** [Cargo.toml:1-44](), [docs/getting-started/quickstart.mdx:140-147](), [README.md:129-130]()

---

### Key Design Principles

*   **Embedded Runtime**: No background services or `systemd` units. The lifecycle of the VM is tied to the application process [README.md:37](), [docs/getting-started/quickstart.mdx:21]().
*   **OCI Compatibility**: Runs standard container images (Docker Hub, GHCR) by stacking layers using `OverlayFS` [README.md:34-35](), [docs/getting-started/quickstart.mdx:142-143]().
*   **Secrets That Can't Leak**: Real credentials never enter the VM. Microsandbox uses placeholders and swaps them at the host-side networking layer during egress [README.md:38](), [docs/sandboxes/secrets.mdx:7-14]().
*   **Hardware-Level Isolation**: Uses KVM (Linux), Hypervisor.framework (macOS Apple Silicon), or WHP (Windows) to ensure hardware-level security boundaries [README.md:32](), [docs/getting-started/quickstart.mdx:8-9]().
*   **Programmable Network Layer**: All traffic flows through a host-side network stack for DNS interception and policy enforcement [docs/getting-started/introduction.mdx:45-48]().
*   **Stateful Management**: Existing sandboxes can be modified (CPU/Memory/Secrets) without recreation [docs/changelog/2026-07-05.mdx:13-20](), [docs/sandboxes/lifecycle.mdx:138-141]().

For details on the specific components, see [Core Concepts & Terminology](#1.2).

---

### Interfaces & Tooling

Microsandbox provides multiple ways to interact with the execution engine:

1.  **Rust SDK**: High-level async API for direct integration [README.md:133-155]().
2.  **TypeScript SDK**: Native bindings for Node.js via NAPI-RS [sdk/node-ts/package.json:22-32]().
3.  **Python SDK**: Async API via PyO3/Maturin [README.md:160-179]().
4.  **Go SDK**: Functional options pattern with CGo FFI [README.md:205-215]().
5.  **CLI (`msb`)**: Management tool for images, volumes, and interactive sessions [README.md:64-113]().
6.  **AI Agent Integrations**: Supports **Agent Skills** and **MCP (Model Context Protocol)** for direct usage with Claude Code, Cursor, and more [README.md:40]().

---

### Next Steps

To begin using or developing for Microsandbox, refer to the following guides:

*   **[Getting Started & Installation](#1.1)**: Step-by-step guide for installing the SDKs and running your first microVM.
*   **[Core Concepts & Terminology](#1.2)**: A conceptual reference for fundamental primitives like `agentd`, `msb_krun`, and `RootfsSource`.
*   **[AI Agents & MCP Integration](#1.3)**: How to integrate Microsandbox with coding agents and MCP clients.

**Sources:** [README.md:44-63](), [docs/getting-started/quickstart.mdx:19-45]()

---

