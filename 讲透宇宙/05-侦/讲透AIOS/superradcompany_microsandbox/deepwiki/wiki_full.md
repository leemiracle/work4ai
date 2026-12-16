# Page: Microsandbox Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/release-bump.yml](.github/workflows/release-bump.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [crates/utils/lib/lib.rs](crates/utils/lib/lib.rs)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/troubleshooting/linux.mdx](docs/troubleshooting/linux.mdx)
- [docs/troubleshooting/macos.mdx](docs/troubleshooting/macos.mdx)
- [docs/troubleshooting/windows.mdx](docs/troubleshooting/windows.mdx)
- [justfile](justfile)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [scripts/install.sh](scripts/install.sh)
- [sdk/node-ts/scripts/prepare-platform-package.mjs](sdk/node-ts/scripts/prepare-platform-package.mjs)
- [sdk/rust/lib/config/mod.rs](sdk/rust/lib/config/mod.rs)
- [sdk/rust/lib/setup/host.rs](sdk/rust/lib/setup/host.rs)

</details>



This page provides a comprehensive guide to installing `microsandbox`, configuring the host environment, and executing your first isolated workload. `microsandbox` leverages an embedded runtime model where the SDK directly manages the MicroVM lifecycle without requiring a separate background daemon [README.md:28-37]().

## Prerequisites

Before installation, ensure your hardware and operating system support virtualization:

*   **macOS**: Requires Apple Silicon (M1/M2/M3/M4). Intel-based Macs are not supported [README.md:119-119](), [scripts/install.sh:237-239]().
*   **Linux**: Requires KVM support enabled [README.md:120-120](), [DEVELOPMENT.md:11-11]().
*   **Windows**: Requires Windows Hypervisor Platform (WHP) enabled [README.md:121-121]().
*   **Linux Runtime**: Requires glibc 2.39 or newer for pre-built bundles [scripts/install.sh:16-18]().

Sources: [README.md:117-121](), [scripts/install.sh:16-18](), [scripts/install.sh:237-239](), [DEVELOPMENT.md:9-12]()

---

## Installation via Script

The recommended method for installing the `msb` CLI and the necessary system libraries (`libkrunfw`) is the automated installation script.

### macOS and Linux
```bash
curl -fsSL https://install.microsandbox.dev | sh
```

### Windows
```powershell
irm https://install.microsandbox.dev/windows | iex
```

### Installation Logic
The script performs the following steps to set up the environment:
1.  **Platform Detection**: Identifies OS and architecture (e.g., `linux-x86_64`, `darwin-aarch64`) to download the correct assets [scripts/install.sh:220-242]().
2.  **Directory Layout**: Creates an install directory at `~/.microsandbox` (or `$MSB_HOME`) with `bin/`, `lib/`, `cache/`, and `db/` subdirectories [scripts/install.sh:11-13](), [crates/utils/lib/lib.rs:17-30]().
3.  **Asset Retrieval**: Downloads the pre-compiled bundle containing the `msb` binary and `libkrunfw` shared libraries [scripts/install.sh:173-214]().
4.  **Path Configuration**: Creates symlinks in `~/.local/bin` for the `msb` and `microsandbox` commands [scripts/install.sh:112-114]().
5.  **Environment Check**: Users can verify their setup using the `msb doctor` command, which invokes the host diagnosis logic [docs/cli/overview.mdx:31-31](), [sdk/rust/lib/setup/host.rs:209-222]().

Sources: [scripts/install.sh:1-242](), [crates/utils/lib/lib.rs:17-50](), [sdk/rust/lib/setup/host.rs:209-222](), [docs/cli/overview.mdx:28-33]()

---

## SDK Installation

`microsandbox` is designed as an embedded runtime. You add the SDK to your project, and it handles the MicroVM orchestration internally.

### Rust
Add the crate to your `Cargo.toml`:
```bash
cargo add microsandbox
```
The Rust SDK provides the `Sandbox::builder()` entry point for configuring and booting VMs [README.md:133-143]().

### TypeScript / Node.js
Install via npm:
```bash
npm i microsandbox
```
The TypeScript SDK utilizes platform-specific packages (e.g., `darwin-arm64`, `linux-x64-gnu`) to provide the necessary native bindings [README.md:57-57](), [.github/workflows/release.yml:163-193]().

### Python
Install via pip or uv:
```bash
uv add microsandbox
```
The Python SDK uses PyO3 bindings and bundles `msb` and `libkrunfw` within the wheel for supported platforms [README.md:53-53](), [DEVELOPMENT.md:129-129]().

### Go
Get the module:
```bash
go get github.com/superradcompany/microsandbox/sdk/go
```
The Go SDK uses a C-ABI FFI layer (`libmicrosandbox_go_ffi`) to interface with the core runtime [README.md:61-61](), [DEVELOPMENT.md:130-130]().

Sources: [README.md:48-62](), [DEVELOPMENT.md:121-130](), [.github/workflows/release.yml:163-193]()

---

## Running Your First Sandbox

You can create a sandbox and execute code with minimal configuration. The system pulls the image (if not cached), boots the MicroVM, and executes your command.

### Rust Example
```rust
use microsandbox::Sandbox;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let sandbox = Sandbox::builder("my-sandbox")
        .image("python")
        .cpus(1)
        .memory(512)
        .create()
        .await?;

    let output = sandbox
        .exec("python", ["-c", "print('Hello from a microVM!')"])
        .await?;

    println!("{}", output.stdout()?);
    sandbox.stop().await?;
    Ok(())
}
```

### TypeScript Example
```typescript
import { Sandbox } from "microsandbox";

await using sandbox = await Sandbox.builder("my-sandbox")
  .image("python")
  .cpus(1)
  .memory(512)
  .create();

const output = await sandbox.exec("python", [
  "-c",
  "print('Hello from a microVM!')",
]);

console.log(output.stdout());
```

### Python Example
```python
import asyncio
from microsandbox import Sandbox

async def main():
    sandbox = await Sandbox.create(
        "my-sandbox",
        image="python",
        cpus=1,
        memory=512,
    )

    output = await sandbox.exec("python", ["-c", "print('Hello from a microVM!')"])
    print(output.stdout_text)
    await sandbox.stop()

asyncio.run(main())
```

Sources: [README.md:133-203](), [docs/cli/overview.mdx:37-51]()

---

## Under the Hood: Sandbox.create()

When `Sandbox.create()` (or `.create()` on a builder) is called, the system transitions from configuration to a running hardware-isolated environment.

### Execution Lifecycle
The following diagram illustrates the data flow from an SDK call to a running guest agent.

Title: Sandbox Creation Data Flow
```mermaid
sequenceDiagram
    participant SDK as "SDK (sdk/rust)"
    participant Image as "microsandbox-image (crates/image)"
    participant Runtime as "microsandbox-runtime (crates/runtime)"
    participant Guest as "agentd (crates/agentd)"

    SDK->>Image: Resolve & Pull OCI Image
    Image-->>SDK: Rootfs Layout (OverlayFS/Bind)
    SDK->>Runtime: VmBuilder::build(VmConfig)
    Runtime->>Runtime: Init libkrun (KVM/HVF/WHP)
    Runtime->>Guest: Boot Kernel + Start agentd (PID 1)
    Guest-->>SDK: Ready signal via virtio-console
    SDK-->>SDK: Return SandboxHandle
```
Sources: [DEVELOPMENT.md:103-118](), [crates/utils/lib/lib.rs:71-72]()

### Entity Mapping: Natural Language to Code
This diagram maps high-level concepts to specific code entities within the workspace.

Title: Component Mapping
```mermaid
graph TD
    subgraph "HostApplication" ["Host Application"]
        SDK["Sandbox / SandboxBuilder (sdk/rust)"]
        FS["DynFileSystem (crates/filesystem)"]
    end

    subgraph "RuntimeLayer" ["Runtime Layer"]
        KRUN["VmBuilder / VmConfig (crates/runtime)"]
        PROTOCOL["microsandbox-protocol (crates/protocol)"]
    end

    subgraph "GuestVM" ["Guest MicroVM"]
        AGENT["agentd (crates/agentd)"]
    end

    subgraph "Storage" ["Storage (~/.microsandbox)"]
        MSB_BIN["msb (crates/cli)"]
        LIBKRUN["libkrunfw (vendor/libkrunfw)"]
        DB["msb.db (crates/db)"]
    end

    SDK -- "Configures" --> KRUN
    KRUN -- "Spawns" --> AGENT
    SDK -- "Commands (CBOR)" --> AGENT
    AGENT -- "Implements" --> PROTOCOL
    FS -- "Communicates via" --> AGENT
    SDK -- "Persists to" --> DB
    KRUN -- "Links" --> LIBKRUN
    MSB_BIN -- "Manages" --> SDK
```
Sources: [DEVELOPMENT.md:99-120](), [crates/utils/lib/lib.rs:16-53](), [crates/utils/lib/lib.rs:97-98]()

### What happens during `exec`?
The `exec` call provides a secure way to run commands inside the guest:
1.  **Channel**: The SDK sends a CBOR-encoded request over a dedicated `virtio-console` channel defined in `microsandbox-protocol` [DEVELOPMENT.md:106-108]().
2.  **Agent**: `agentd` (PID 1) inside the VM receives the request and manages the process lifecycle [DEVELOPMENT.md:109-109]().
3.  **Isolation**: The command runs inside the hardware-isolated microVM, restricted by the `NetworkPolicy` and `RootfsSource` defined at creation [README.md:32-34]().
4.  **Streaming**: Stdout and Stderr are captured by `agentd` and streamed back to the host via the `microsandbox-agent-client` [DEVELOPMENT.md:108-108]().

Sources: [DEVELOPMENT.md:106-118](), [README.md:28-40](), [crates/utils/lib/lib.rs:71-72]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [crates/agentd/bin/main.rs](crates/agentd/bin/main.rs)
- [crates/agentd/lib/config.rs](crates/agentd/lib/config.rs)
- [crates/agentd/lib/handoff.rs](crates/agentd/lib/handoff.rs)
- [crates/agentd/lib/init.rs](crates/agentd/lib/init.rs)
- [crates/agentd/lib/lib.rs](crates/agentd/lib/lib.rs)
- [crates/agentd/lib/rlimit.rs](crates/agentd/lib/rlimit.rs)
- [crates/agentd/lib/session.rs](crates/agentd/lib/session.rs)
- [crates/cli/lib/commands/create.rs](crates/cli/lib/commands/create.rs)
- [crates/cli/lib/sandbox_cmd.rs](crates/cli/lib/sandbox_cmd.rs)
- [crates/protocol/lib/lib.rs](crates/protocol/lib/lib.rs)
- [crates/runtime/lib/lib.rs](crates/runtime/lib/lib.rs)
- [crates/runtime/lib/startup.rs](crates/runtime/lib/startup.rs)
- [crates/runtime/lib/vm.rs](crates/runtime/lib/vm.rs)

</details>



This page defines the fundamental building blocks of the Microsandbox ecosystem. It explains the relationship between hardware-isolated microVMs, the embedded runtime, and the internal components that facilitate secure code execution for AI agents.

## System Overview

Microsandbox provides the security of a Virtual Machine with the speed of a container. It achieves this by wrapping `msb_krun` (a specialized `libkrun` backend) to manage hardware-accelerated microVMs that run standard OCI images, local directories, or disk images [README.md:28-38](). Unlike traditional VM managers, Microsandbox is an **embedded runtime**; it has no long-running daemon and is designed to be spawned directly by your application process [README.md:37-37]().

### Conceptual to Code Mapping
The following diagram illustrates how high-level user concepts map to internal code entities and data structures.

"Conceptual to Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["Sandbox"]
        B["RootfsSource"]
        C["NetworkPolicy"]
        D["MicroVM"]
        E["Secret"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        A1["struct Sandbox"]
        B1["struct VmConfig"]
        C1["struct NetworkConfig"]
        D1["struct VmBuilder"]
        E1["struct LaunchConfig"]
        
        A2["microsandbox::lib::Sandbox"]
        B2["microsandbox_runtime::vm::VmConfig"]
        C2["microsandbox_runtime::launch::NetworkConfig"]
        D2["msb_krun::VmBuilder"]
        E2["microsandbox_runtime::launch::LaunchConfig"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 --> A2
    B1 --> B2
    C1 --> C2
    D1 --> D2
    E1 --> E2
```
**Sources:** [sdk/rust/lib/lib.rs:1-10](), [crates/runtime/lib/vm.rs:85-157](), [crates/runtime/lib/launch.rs:1-50](), [crates/cli/lib/sandbox_cmd.rs:17-22]()

---

## Core Terminology

### 1. MicroVM
A **MicroVM** is a lightweight virtual machine providing hardware-level isolation using a separate Linux kernel. Microsandbox leverages `libkrun` and `libkrunfw` to boot these VMs in under 100ms [README.md:32-36](). The hypervisor layer is managed via `msb_krun`, which interfaces with KVM on Linux, HVF on macOS Apple Silicon, or WHP on Windows [README.md:119-121]().

### 2. Sandbox
A **Sandbox** is the primary unit of isolation and execution. It represents a running instance of a MicroVM.
- **Lifecycle**: Managed via the `Sandbox` struct and its associated `SandboxBuilder` [README.md:129-130]().
- **Configuration**: The `Config` struct in the runtime crate defines hardware settings, metadata, and lifecycle policies like `idle_timeout_secs` and `max_duration_secs` [crates/runtime/lib/vm.rs:85-157]().
- **Persistence**: Supports detached mode for long-lived sessions [README.md:39-39](). The state is managed through a local database layer using `sea-orm` and SQLite [crates/runtime/lib/vm.rs:18-19](), [crates/runtime/lib/vm.rs:95-97]().

### 3. RootfsSource
The origin of the MicroVM's filesystem, defined in `VmConfig` [crates/runtime/lib/vm.rs:174-212]().
- **OCI**: Standard container images pulled from registries [README.md:34-34]().
- **Bind**: A local host directory used as the root filesystem, managed via `PassthroughFs` [crates/runtime/lib/vm.rs:21-24]().
- **DiskImage**: Booting from block devices using formats like `RAW` or `VMDK` [crates/runtime/lib/vm.rs:191-198]().

### 4. agentd (Guest Init)
The **agentd** is a specialized binary that runs as PID 1 (init) inside the MicroVM [crates/agentd/bin/main.rs:1-4](). It is built as a static Linux/musl binary [DEVELOPMENT.md:109-109]().
- **Initialization**: Performs synchronous setup, mounting filesystems like `/dev`, `/proc`, and `/sys`, and preparing runtime directories under `/.msb` [crates/agentd/lib/init.rs:20-51](), [crates/agentd/lib/init.rs:112-185]().
- **Communication**: Acts as the guest-side endpoint for the Agent Relay Channel, executing commands via `ExecSession` [crates/agentd/lib/session.rs:121-130]().

### 5. Agent Relay Channel
The communication bridge between the host SDK and `agentd` over `virtio-serial` [crates/protocol/lib/lib.rs:1-2]().
- **Protocol**: Uses a custom CBOR-based format [crates/protocol/lib/lib.rs:2-6]().
- **Channel**: The host-side manager is the `AgentRelay` [crates/runtime/lib/vm.rs:42-42](), which connects via the port named `"agent"` [crates/protocol/lib/lib.rs:79-79]().

### 6. NetworkPolicy & Secrets
Defines how the sandbox interacts with the network.
- **smoltcp**: Microsandbox uses the `smoltcp` in-process TCP/IP stack to provide isolated networking [DEVELOPMENT.md:114-114]().
- **Secret Redaction**: Sensitive keys are replaced by placeholders that never enter the VM [README.md:38-38](). The host-side network layer performs placeholder substitution.

### 7. Handoff Init
A mechanism where `agentd` performs initial setup and then hands off PID 1 to another init system (e.g., `systemd` or `openrc`) [crates/agentd/lib/config.rs:85-89](). This allows running full Linux distributions inside the MicroVM [crates/protocol/lib/lib.rs:20-26]().

---

## Data Flow & Execution

The following diagram shows the interaction between the SDK, the host-side runtime, and the guest-side agent during a command execution.

"System Interaction & Execution Flow"
```mermaid
sequenceDiagram
    participant SDK as "SDK (microsandbox)"
    participant RUN as "Runtime (microsandbox-runtime)"
    participant AGENT as "agentd (Guest PID 1)"

    SDK->>RUN: Config::enter() [crates/runtime/lib/vm.rs]
    RUN->>AGENT: Boot MicroVM -> init() [crates/agentd/lib/init.rs]
    AGENT-->>RUN: Report Init Context [crates/agentd/bin/main.rs:54]
    RUN-->>SDK: Ready / Heartbeat [crates/runtime/lib/vm.rs:39]
    SDK->>RUN: MessageType::Exec [crates/protocol/lib/message.rs]
    RUN->>AGENT: ExecRequest [crates/agentd/lib/session.rs]
    AGENT->>AGENT: fork() / execvp() [crates/agentd/lib/session.rs]
    AGENT-->>SDK: SessionOutput (Stdout/Stderr)
    AGENT-->>SDK: SessionOutput::Exited (status code)
```
**Sources:** [crates/runtime/lib/vm.rs:3-6](), [crates/agentd/bin/main.rs:49-61](), [crates/agentd/lib/session.rs:133-145](), [crates/protocol/lib/lib.rs:78-80]()

### Key Data Entities

| Term | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Sandbox** | `struct Sandbox` | High-level handle for interacting with a microVM [README.md:129-130](). |
| **VmConfig** | `struct VmConfig` | Hardware and rootfs specification for the hypervisor [crates/runtime/lib/vm.rs:156-156](). |
| **LaunchConfig** | `struct LaunchConfig` | Bulk configuration passed from SDK to the sandbox process via a dedicated FD [crates/cli/lib/sandbox_cmd.rs:30-33](). |
| **BootParams** | `struct BootParams` | One-shot environment parameters consumed by `agentd` during init [crates/agentd/lib/config.rs:45-89](). |
| **ExecSession** | `struct ExecSession` | Handle for an active process running inside the guest [crates/agentd/lib/session.rs:121-130](). |
| **AgentRelay** | `struct AgentRelay` | Host-side manager for the CBOR communication channel [crates/runtime/lib/vm.rs:42-42](). |

**Sources:** [crates/runtime/lib/vm.rs:85-188](), [crates/agentd/lib/config.rs:45-128](), [crates/agentd/lib/session.rs:121-145](), [crates/cli/lib/sandbox_cmd.rs:28-91]()

---

# Page: AI Agents & MCP Integration

# AI Agents & MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [docs/changelog/2026-07-05.mdx](docs/changelog/2026-07-05.mdx)
- [docs/configuration.mdx](docs/configuration.mdx)
- [docs/getting-started/introduction.mdx](docs/getting-started/introduction.mdx)
- [docs/getting-started/quickstart.mdx](docs/getting-started/quickstart.mdx)
- [docs/sandboxes/lifecycle.mdx](docs/sandboxes/lifecycle.mdx)
- [docs/sandboxes/secrets.mdx](docs/sandboxes/secrets.mdx)
- [examples/python/cloud-backend/main.py](examples/python/cloud-backend/main.py)
- [examples/rust/cloud-backend/bin/main.rs](examples/rust/cloud-backend/bin/main.rs)
- [examples/typescript/cloud-backend/main.ts](examples/typescript/cloud-backend/main.ts)

</details>



Microsandbox is designed to be the primary execution environment for AI coding agents. It provides hardware-isolated, ephemeral environments that agents can control via standard protocols. Integration is achieved through three main paths: **Agent Skills** for direct tool-calling, the **Model Context Protocol (MCP)** for cross-client compatibility, and a **global configuration** system for persistent agent settings.

## Agent Skills

Microsandbox integrates with popular AI coding assistants (Claude Code, Cursor, Codex, Gemini CLI, and GitHub Copilot) via the `skills` infrastructure. This allows agents to spawn and manage their own microVMs as "skills" or "tools" within their native chat interfaces.

Users can add microsandbox capabilities to their agent by running:
```bash
npx skills add superradcompany/skills
```

This command installs a set of tool definitions that map natural language requests (e.g., "Run this python script in a secure sandbox") to microsandbox SDK calls [README.md:40-41]().

### Integration Flow
The data flow from an agent's natural language intent to a running microVM follows this path:

1.  **Intent Recognition**: The agent identifies a need for isolated execution.
2.  **Tool Call**: The agent invokes a microsandbox skill (e.g., `create_sandbox`).
3.  **SDK Execution**: The skill executes `Sandbox::builder()` via the relevant SDK [README.md:129-130]().
4.  **VM Boot**: `msb_krun` (the runtime backend) initializes the microVM in under 100ms [README.md:36-37]().

Sources: [README.md:36-41](), [README.md:129-130]()

## Microsandbox MCP Server (`microsandbox-mcp`)

For any client supporting the **Model Context Protocol (MCP)**, the `microsandbox-mcp` server (located in the `mcp/` directory) acts as a bridge [AGENTS.md:70-73](). It exposes the microsandbox lifecycle, execution, and filesystem APIs as MCP Tools.

### Supported Tool Categories

| Category | Tool Examples | Description |
| :--- | :--- | :--- |
| **Lifecycle** | `create_sandbox`, `stop_sandbox`, `modify_sandbox` | Manage state and resources like CPUs/Memory [docs/sandboxes/lifecycle.mdx:11-22](), [docs/changelog/2026-07-05.mdx:13-15](). |
| **Execution** | `exec_command`, `attach_shell` | Run processes or open interactive PTYs via the host-guest command channel [docs/getting-started/quickstart.mdx:147-151](). |
| **Filesystem** | `read_file`, `write_file`, `ls` | Direct host-to-guest FS operations mediated by the guest agent [AGENTS.md:109-113](). |
| **Persistence** | `create_snapshot`, `list_volumes` | Capture writable overlays or manage persistent storage [README.md:39-40](). |

### MCP-to-Code Mapping
The following diagram illustrates how MCP tool calls are dispatched through the system to the guest agent.

**MCP Tool Dispatch Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Prompt"]
        Agent["AI Agent (Claude/Cursor)"]
    end

    subgraph "HostEntitySpace"
        MCP["microsandbox-mcp (mcp/src/index.ts)"]
        SDK["microsandbox SDK (sdk/rust/lib/lib.rs)"]
        Relay["AgentRelay (crates/runtime/lib/relay.rs)"]
        Log["LogWriter (crates/runtime/lib/relay.rs)"]
    end

    subgraph "GuestEntitySpace (microVM)"
        Agentd["agentd (crates/agentd/lib/lib.rs)"]
        Session["ExecSession (crates/agentd/lib/session.rs)"]
    end

    User -->|"Natural Language"| Agent
    Agent -->|"MCP Tool Call: exec_command"| MCP
    MCP -->|"Sandbox.exec()"| SDK
    SDK -->|"Send Message"| Relay
    Relay -->|"Virtio-Console"| Agentd
    Relay -.->|"Capture Logs"| Log
    Agentd -->|"spawn()"| Session
```
Sources: [AGENTS.md:108-119](), [docs/getting-started/quickstart.mdx:147-151](), [docs/sandboxes/lifecycle.mdx:7-9]()

## Global Configuration (`config.json`)

AI agents and the `msb` CLI share a global configuration file located at `~/.microsandbox/config.json`. This file allows for persistent settings that agents can rely on without explicit configuration in every session [docs/configuration.mdx:7-8]().

### Key Configuration Sections

*   **Sandbox Defaults**: Defines baseline resources for agent-created VMs, such as `cpus`, `memory_mib`, and default `shell` or `workdir` [docs/configuration.mdx:148-154]().
*   **Registry Auth**: Manages OCI registry authentication via `registries.hosts`. Agents use this to pull private images without leaking credentials into the VM [docs/configuration.mdx:173-177]().
*   **Path Overrides**: Configuration for binary locations (e.g., `msb` or `libkrunfw`) and storage directories for `cache`, `volumes`, and `snapshots` [docs/configuration.mdx:109-118]().

### Registry Authentication Flow
Agents pull images using a multi-step resolution process defined in the configuration.

**Registry Auth Resolution**
```mermaid
graph TD
    Start["Request: msb pull ghcr.io/image"]
    SDK_Auth["Check Explicit SDK Auth"]
    Keyring["Check OS Keyring (msb registry login)"]
    Config_JSON["Check config.json (registries.hosts.auth)"]
    Docker_Config["Check ~/.docker/config.json"]
    Anon["Anonymous Pull"]

    Start --> SDK_Auth
    SDK_Auth --"Not Found"--> Keyring
    Keyring --"Not Found"--> Config_JSON
    Config_JSON --"Not Found"--> Docker_Config
    Docker_Config --"Not Found"--> Anon
```
Sources: [docs/configuration.mdx:173-210](), [docs/configuration.mdx:111-112]()

## Host-Guest Communication Protocol

When an agent interacts with a sandbox, the communication is facilitated by `agentd` (the guest init process) using a CBOR-based protocol over a virtio-serial link [AGENTS.md:108-109]().

### Message Handling Loop
The `agentd` main loop handles primary event types for the agent:
1.  **Command Execution**: Processes `exec` and `shell` requests that bypass the network stack [docs/getting-started/quickstart.mdx:149-151]().
2.  **Secret Injection**: If an agent process makes a network request, the host-side stack performs placeholder substitution based on `NetworkPolicy` [docs/sandboxes/secrets.mdx:7-13]().
3.  **Resource Metrics**: Agents can stream live CPU/Memory usage via `msb metrics` or SDK `metrics_stream` [docs/changelog/2026-07-05.mdx:24-31]().

### Secret Protection for Agents
Agents often need to use API keys. Microsandbox uses a "placeholder" system where the real secret never enters the VM [docs/sandboxes/secrets.mdx:7-9]().

| Feature | Implementation |
| :--- | :--- |
| **Placeholder** | `$MSB_<ENV_VAR>` is injected into the guest environment [docs/sandboxes/secrets.mdx:9](). |
| **Network Swap** | Real value is swapped at the network boundary only for `allow_host` destinations [docs/sandboxes/secrets.mdx:13-14](). |
| **Live Rotation** | Secrets can be updated via `msb modify` or SDK `modify()` without restarting the VM [docs/sandboxes/secrets.mdx:105-108](). |

**Agentd Internal Structure**
```mermaid
graph TD
    subgraph "agentd (crates/agentd/lib/lib.rs)"
        MainLoop["run() Loop"]
        Protocol["microsandbox_protocol (CBOR)"]
        SessionMgr["AgentState.sessions"]
        FSHandler["AgentState.fs"]
    end

    subgraph "Guest OS"
        Proc["Guest Child Processes"]
        VFS["Virtio-FS Mounts"]
        Serial["/dev/virtio-ports/agent.0"]
    end

    MainLoop --> Protocol
    Protocol --> SessionMgr
    Protocol --> FSHandler
    SessionMgr --> Proc
    FSHandler --> VFS
    Serial <--> MainLoop
```
Sources: [AGENTS.md:108-114](), [docs/getting-started/quickstart.mdx:140-148](), [docs/sandboxes/secrets.mdx:7-14]()

---

# Page: Architecture & Core Subsystems

# Architecture & Core Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [crates/agentd/Cargo.toml](crates/agentd/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/filesystem/Cargo.toml](crates/filesystem/Cargo.toml)
- [crates/image/Cargo.toml](crates/image/Cargo.toml)
- [crates/network/Cargo.toml](crates/network/Cargo.toml)
- [crates/runtime/Cargo.toml](crates/runtime/Cargo.toml)
- [sdk/node-ts/Cargo.toml](sdk/node-ts/Cargo.toml)
- [sdk/node-ts/npm/darwin-arm64/package.json](sdk/node-ts/npm/darwin-arm64/package.json)
- [sdk/node-ts/npm/linux-arm64-gnu/package.json](sdk/node-ts/npm/linux-arm64-gnu/package.json)
- [sdk/node-ts/npm/linux-x64-gnu/package.json](sdk/node-ts/npm/linux-x64-gnu/package.json)
- [sdk/node-ts/package.json](sdk/node-ts/package.json)

</details>



Microsandbox is organized as a Rust workspace containing several specialized crates. The architecture is designed to decouple high-level orchestration logic from low-level microVM primitives, providing a unified interface for CLI tools, SDKs, and AI agents without requiring a long-running system daemon.

### Workspace Structure

The project is divided into the following core crates within the `crates/` directory:

| Crate | Responsibility |
| :--- | :--- |
| `microsandbox` (SDK) | The primary entry point for the Rust SDK. Orchestrates all other crates and provides the `SandboxBuilder`. [Cargo.toml:68]() |
| `microsandbox-runtime` | Manages the microVM lifecycle using `msb_krun` (libkrun wrapper) and defines the sandbox process entry point. [crates/runtime/Cargo.toml:2-3]() |
| `microsandbox-filesystem` | Implements `OverlayFs`, `PassthroughFs`, and `MemFs` for VM rootfs and volumes via `virtio-fs`. [crates/filesystem/Cargo.toml:2-3]() |
| `microsandbox-image` | Handles OCI image pulling, layer extraction, and content-addressable caching. [crates/image/Cargo.toml:2-3]() |
| `microsandbox-network` | Provides an in-process TCP/IP stack (`smoltcp`) with DNS and TLS interception. [crates/network/Cargo.toml:2-3]() |
| `microsandbox-protocol` | Defines the CBOR-based wire format for Host-Guest communication (exec, fs, heartbeat). [Cargo.toml:77]() |
| `microsandbox-db` | Manages the SQLite schema and Sea-ORM entities for state persistence. [Cargo.toml:70]() |
| `microsandbox-cli` | Implements the `msb` command-line interface. [crates/cli/Cargo.toml:2-3]() |
| `microsandbox-migration` | Handles database schema migrations using `sea-orm-migration`. [Cargo.toml:75]() |
| `microsandbox-agentd` | The guest-side binary (`agentd`) serving as PID 1 and command processor. [Cargo.toml:5]() |

**Sources:** [Cargo.toml:1-45](), [crates/runtime/Cargo.toml:1-12](), [crates/image/Cargo.toml:1-12](), [crates/network/Cargo.toml:1-11]()

---

### High-Level Data Flow

The following diagram illustrates how a request flows from an SDK call through the system to an executing process inside a hardware-isolated VM.

**Diagram: Request Execution Flow**
```mermaid
graph TD
    SDK["microsandbox::SandboxBuilder::create()"] -- "Configures" --> Builder["SandboxBuilder"]
    Builder -- "spawn_sandbox()" --> Launcher["microsandbox_runtime::spawn_sandbox"]
    Launcher -- "fork/exec" --> MSB_SANDBOX["msb sandbox (CLI)"]
    MSB_SANDBOX -- "enter()" --> Runtime["microsandbox_runtime::vm::enter"]
    Runtime -- "VmBuilder" --> Krun["msb_krun::Vm"]
    Krun -- "Boot" --> Kernel["libkrunfw"]
    Kernel -- "PID 1" --> Agent["agentd::main"]
    SDK -- "AgentClient::exec()" --> Proto["microsandbox_protocol (CBOR)"]
    Proto -- "Virtio-Console" --> Agent
    Agent -- "fork/exec" --> Proc["User Process"]
```
**Sources:** [sdk/rust/Cargo.toml:1-10](), [crates/runtime/lib/lib.rs:1-15](), [crates/cli/bin/main.rs:10-15](), [DEVELOPMENT.md:100-120]()

---

### Core Subsystems

#### 1. MicroVM Layer (msb_krun & Runtime)
The foundational layer that interfaces with `libkrun` (via the `msb_krun` crate [Cargo.toml:80]()) to spawn Virtual Machines. It abstracts hardware virtualization into a `VmBuilder` API, handling resource allocation (RAM, VCPUs) and configuring Virtio devices for filesystem sharing and networking. The `microsandbox-runtime` crate manages the `VmConfig` struct and background services like the agent relay.
*For details, see [MicroVM Layer (msb_krun & Runtime)](#2.1).*

#### 2. Guest Agent (agentd) & Host-Guest Protocol
The `agentd` binary is the first process to run inside the VM. It discovers the host communication channel via serial ports and enters a loop to process `microsandbox-protocol` messages. It handles process execution, filesystem operations, and heartbeats using a CBOR-based transport.
*For details, see [Guest Agent (agentd) & Host-Guest Protocol](#2.2).*

#### 3. Filesystem Backends
Microsandbox uses a custom filesystem abstraction (`microsandbox-filesystem`) to provide VMs with their rootfs and volumes. `OverlayFs` allows stacking read-only OCI layers with a writable upper layer, while `PassthroughFs` enables host directory sharing via `virtio-fs`.
*For details, see [Filesystem Backends (OverlayFS, PassthroughFS, MemFS)](#2.3).*

#### 4. OCI Image Management
This subsystem, implemented in `microsandbox-image`, interacts with container registries to pull and cache images. It manages a content-addressable store to track layers and manifests, ensuring that image data is deduplicated across sandboxes.
*For details, see [OCI Image Management](#2.4).*

#### 5. Networking Stack (smoltcp & TLS)
Instead of using traditional bridge networking, Microsandbox implements an in-process network stack using `smoltcp` [crates/network/Cargo.toml:47](). This allows for fine-grained `NetworkPolicy` enforcement, DNS interception, and "Secrets That Can't Leak" via TLS-level placeholder substitution.
*For details, see [Networking Stack (smoltcp, Policy, Secrets, TLS)](#2.5).*

#### 6. Snapshots & Persistence
Microsandbox maintains a SQLite database via `microsandbox-db` [Cargo.toml:70]() and `sqlx` [Cargo.toml:150]() to track the lifecycle of sandboxes. The snapshot subsystem allows capturing the writable state of a sandbox (the `upper.ext4` layer) into a portable artifact for later restoration or forking.
*For details, see [Snapshots & Persistence](#2.6).*

---

### Code Entity Mapping

The following diagram maps high-level architectural concepts to specific structs and modules within the Rust codebase.

**Diagram: System Component Mapping**
```mermaid
classDiagram
    class SDK_Entry {
        "microsandbox::sandbox::SandboxBuilder"
        "microsandbox::sandbox::Sandbox"
    }
    class Orchestration {
        "microsandbox_runtime::vm::VmConfig"
        "microsandbox_agent_client::AgentClient"
    }
    class Guest_Runtime {
        "agentd::main()"
        "microsandbox_protocol::Message"
    }
    class FS_Entities {
        "microsandbox_filesystem::PassthroughFs"
        "microsandbox_filesystem::OverlayFs"
    }
    class Persistence {
        "microsandbox_db::DbPool"
        "microsandbox_migration::Migrator"
    }

    SDK_Entry --> Orchestration : "spawns via runtime"
    Orchestration --> FS_Entities : "configures virtio-fs"
    Orchestration --> Guest_Runtime : "communicates via AgentRelay"
    Orchestration --> Persistence : "persists state"
    FS_Entities --> Guest_Runtime : "provides rootfs"
```
**Sources:** [Cargo.toml:60-84](), [crates/runtime/Cargo.toml:19-33](), [crates/network/Cargo.toml:29-32](), [DEVELOPMENT.md:100-120]()

---

### Next Steps
- Learn how the [MicroVM Layer (msb_krun & Runtime)](#2.1) handles the low-level boot process.
- Explore the [Guest Agent (agentd) & Host-Guest Protocol](#2.2) to understand command execution.
- Read about the [Networking Stack (smoltcp, Policy, Secrets, TLS)](#2.5) to see how secrets are protected.

---

# Page: MicroVM Layer (msb_krun & Runtime)

# MicroVM Layer (msb_krun & Runtime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentd/lib/fs.rs](crates/agentd/lib/fs.rs)
- [crates/agentd/lib/handoff.rs](crates/agentd/lib/handoff.rs)
- [crates/agentd/lib/heartbeat.rs](crates/agentd/lib/heartbeat.rs)
- [crates/agentd/lib/tcp.rs](crates/agentd/lib/tcp.rs)
- [crates/cli/lib/commands/create.rs](crates/cli/lib/commands/create.rs)
- [crates/cli/lib/commands/run.rs](crates/cli/lib/commands/run.rs)
- [crates/cli/lib/sandbox_cmd.rs](crates/cli/lib/sandbox_cmd.rs)
- [crates/db/lib/entity/run.rs](crates/db/lib/entity/run.rs)
- [crates/protocol/lib/heartbeat.rs](crates/protocol/lib/heartbeat.rs)
- [crates/runtime/lib/heartbeat.rs](crates/runtime/lib/heartbeat.rs)
- [crates/runtime/lib/lib.rs](crates/runtime/lib/lib.rs)
- [crates/runtime/lib/startup.rs](crates/runtime/lib/startup.rs)
- [crates/runtime/lib/vm.rs](crates/runtime/lib/vm.rs)
- [sdk/rust/lib/runtime/spawn.rs](sdk/rust/lib/runtime/spawn.rs)
- [sdk/rust/lib/sandbox/builder.rs](sdk/rust/lib/sandbox/builder.rs)
- [sdk/rust/lib/sandbox/config.rs](sdk/rust/lib/sandbox/config.rs)

</details>



The MicroVM layer is the foundational execution engine of `microsandbox`. It leverages `msb_krun`, a specialized wrapper around `libkrun` (which itself wraps `vmm-reference-implementation` and `libkrunfw`), to spawn hardware-isolated, lightweight virtual machines. This layer handles the translation of high-level sandbox configurations into low-level VM parameters, including memory allocation, CPU pinning, and filesystem passthrough via `virtio-fs`.

### Core Entities and Data Flow

The lifecycle of a MicroVM begins with the `Config` and `VmConfig` structs in `microsandbox-runtime`. These are consumed by the `enter()` function, which initializes background services before handing control to `msb_krun`.

#### System Architecture: Configuration to Execution
The following diagram illustrates how natural language concepts are mapped to internal Rust entities and finally to the `msb_krun` / `libkrun` layer.

Title: MicroVM Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'image' / 'rootfs'"]
        B["'volumes'"]
        C["'idle timeout' / 'max duration'"]
        D["'cpus' / 'memory'"]
    end

    subgraph "CodeEntitySpace (microsandbox-runtime)"
        E["vm::VmConfig"]
        F["vm::Config"]
        G["relay::AgentRelay"]
        H["heartbeat::HeartbeatReader"]
        I["console::AgentConsoleBackend"]
    end

    subgraph "FFISpace (msb_krun / libkrun)"
        K["msb_krun::VmBuilder"]
        L["msb_krun::Vm"]
        M["virtio-fs / virtio-blk"]
    end

    A --> E
    B --> E
    C --> F
    D --> E
    F -- "contains" --> E
    F -- "starts" --> G
    F -- "starts" --> H
    E -- "configures" --> K
    K -- "builds" --> L
    L -- "manages" --> M
```
Sources: [crates/runtime/lib/vm.rs:80-157](), [crates/runtime/lib/vm.rs:215-265](), [crates/runtime/lib/vm.rs:30-43]()

---

### The VmConfig and Runtime Configuration

The `Config` struct combines VM hardware settings with sandbox-level metadata and lifecycle policies.

**Key Configuration Parameters:**
- **Hardware**: `vcpus` (u8) and `memory_mib` (u32) define the physical resources allocated to the guest [crates/runtime/lib/vm.rs:176-177](). It also supports hotpluggable limits via `max_cpus` and `max_memory_mib` [crates/runtime/lib/vm.rs:178-182]().
- **Rootfs Sources**: Supports multiple backend types [crates/runtime/lib/vm.rs:183-198]():
    - **Direct Passthrough**: `rootfs_path` for bind-mount roots [crates/runtime/lib/vm.rs:183-183]().
    - **Disk Image**: `rootfs_disk` and `rootfs_disk_format` (e.g., `qcow2`, `raw`) for `virtio-blk` based booting [crates/runtime/lib/vm.rs:192-197]().
    - **OCI Overlay**: `rootfs_vmdk` (descriptor) and `rootfs_upper` (ext4 writable layer) for OCI roots [crates/runtime/lib/vm.rs:185-191]().
- **Lifecycle Policies**: 
    - `idle_timeout_secs`: Automatically shuts down the VM if no activity is detected [crates/runtime/lib/vm.rs:141-141]().
    - `max_duration_secs`: Enforces a hard limit on the total sandbox lifetime [crates/runtime/lib/vm.rs:144-144]().
- **Console & Relay**: `agent_sock_path` facilitates the Unix domain socket communication channel between the host and the guest `agentd` [crates/runtime/lib/vm.rs:113-114]().

Sources: [crates/runtime/lib/vm.rs:80-265]()

---

### Background Services and VMM Entry

The `enter()` function in `microsandbox-runtime` is the entry point for the sandbox process. It sets up the environment before the VMM takes over the thread.

#### Runtime Initialization Flow
1. **Service Startup**: Initializes the `AgentRelay` to handle host-guest communication [crates/runtime/lib/vm.rs:42-42]() and the `HeartbeatReader` to monitor guest liveness [crates/runtime/lib/heartbeat.rs:24-42]().
2. **Console Relay**: Configures `AgentConsoleBackend` and `ConsoleSharedState` to capture and optionally forward VM serial output to the host's stdout [crates/runtime/lib/vm.rs:38-38]().
3. **VMM Configuration**: Uses `msb_krun::VmBuilder` to map the `VmConfig` into a `libkrun` context, including hardware limits and `virtio-fs` mounts [crates/runtime/lib/vm.rs:30-30]().
4. **Execution**: Calls `Vm::enter()`, which transitions the process into the VMM. This call **never returns**; the process calls `_exit()` on guest shutdown [crates/runtime/lib/vm.rs:3-6]().

Title: Sandbox Process Startup Sequence
```mermaid
sequenceDiagram
    participant S as "SDK (spawn_sandbox)"
    participant R as "Runtime::enter"
    participant B as "VmBuilder"
    participant K as "msb_krun (VMM)"
    participant G as "Guest (agentd)"

    S->>R: Exec "msb sandbox" process
    R->>R: Start AgentRelay (Unix Socket)
    R->>R: Start HeartbeatReader & Metrics sampler
    R->>B: new(libkrunfw_path)
    B->>B: set_vcpus / set_memory
    B->>B: add_virtiofs_mounts / add_disks
    R->>K: Vm::enter()
    K->>G: Boot Linux Kernel
    G->>G: agentd starts as PID 1
```
Sources: [crates/runtime/lib/vm.rs:1-6](), [crates/runtime/lib/vm.rs:30-43](), [sdk/rust/lib/runtime/spawn.rs:1-7]()

---

### Heartbeat and Idle Timeout

The `HeartbeatReader` monitors a `heartbeat.json` file written by the guest `agentd` into the shared runtime directory [crates/runtime/lib/heartbeat.rs:3-5]().

- **Guest Side**: `agentd` writes a JSON pulse every second to `/.msb/heartbeat.json` [crates/agentd/lib/heartbeat.rs:13-14](). It uses atomic rename (`heartbeat.tmp` -> `heartbeat.json`) to prevent partial reads [crates/agentd/lib/heartbeat.rs:31-32]().
- **Host Side**: The sandbox process reads this file to detect active sessions including exec sessions, filesystem streams, and TCP streams [crates/runtime/lib/heartbeat.rs:59-80]().
- **Decision Logic**: The `HeartbeatDecision` enum determines if the sandbox is `PendingBoot`, `Active`, or `Idle` based on the `idle_timeout` policy [crates/runtime/lib/heartbeat.rs:46-55](). A sandbox is considered active if `active_exec_sessions > 0` [crates/runtime/lib/heartbeat.rs:146-148]().

Sources: [crates/runtime/lib/heartbeat.rs:1-110](), [crates/agentd/lib/heartbeat.rs:1-35]()

---

### Filesystem Backends and Rootfs Resolution

The runtime supports diverse filesystem strategies through the `microsandbox-filesystem` crate, which provides the `DynFileSystem` trait [crates/runtime/lib/vm.rs:21-21]().

| Backend | Code Entity | Description |
| :--- | :--- | :--- |
| **OverlayFS** | `microsandbox_filesystem::OverlayFs` | Implements COW by stacking read-only layers with a writable upper. |
| **Passthrough** | `microsandbox_filesystem::PassthroughFs` | Direct host directory access via `virtio-fs` [crates/runtime/lib/vm.rs:23-24](). |
| **Block Disk** | `msb_krun::DiskImageFormat` | Boots from a disk image (QCOW2, RAW, VMDK) [crates/runtime/lib/vm.rs:197-213](). |

#### Host-Side Staging
Before spawning, the SDK's `spawn_sandbox` prepares the filesystem environment. Each file bind mount is staged to allow `virtio-fs` to share resources securely. OCI images are resolved to digests to derive VMDK and fsmeta paths from the `GlobalCache` [sdk/rust/lib/runtime/spawn.rs:59-65]().

Sources: [crates/runtime/lib/vm.rs:21-24](), [sdk/rust/lib/runtime/spawn.rs:59-65](), [crates/runtime/lib/vm.rs:197-213]()

---

### Networking and Metrics

The runtime integrates with `microsandbox-network` to provide an in-process TCP/IP stack (`smoltcp`) and policy enforcement.

- **Metrics Sampling**: The `run_metrics_sampler` task periodically collects resource usage if a sample interval is configured [crates/runtime/lib/vm.rs:41-41]().
- **Handoff**: Metrics registry coordinates (shm name, slot, generation) are passed from the host to the runtime via `MetricsSlotHandoff` [crates/runtime/lib/vm.rs:161-169]().
- **Configuration**: The `VmConfig` struct carries the network specification and metrics slot [crates/runtime/lib/vm.rs:208-212]().

Sources: [crates/runtime/lib/vm.rs:161-169](), [crates/runtime/lib/vm.rs:208-212](), [crates/runtime/lib/vm.rs:41-41]()

---

# Page: Guest Agent (agentd) & Host-Guest Protocol

# Guest Agent (agentd) & Host-Guest Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentd/bin/main.rs](crates/agentd/bin/main.rs)
- [crates/agentd/lib/agent.rs](crates/agentd/lib/agent.rs)
- [crates/agentd/lib/config.rs](crates/agentd/lib/config.rs)
- [crates/agentd/lib/init.rs](crates/agentd/lib/init.rs)
- [crates/agentd/lib/lib.rs](crates/agentd/lib/lib.rs)
- [crates/agentd/lib/rlimit.rs](crates/agentd/lib/rlimit.rs)
- [crates/agentd/lib/session.rs](crates/agentd/lib/session.rs)
- [crates/protocol/Cargo.toml](crates/protocol/Cargo.toml)
- [crates/protocol/VERSIONING.md](crates/protocol/VERSIONING.md)
- [crates/protocol/lib/core.rs](crates/protocol/lib/core.rs)
- [crates/protocol/lib/exec.rs](crates/protocol/lib/exec.rs)
- [crates/protocol/lib/lib.rs](crates/protocol/lib/lib.rs)
- [crates/protocol/lib/message.rs](crates/protocol/lib/message.rs)
- [crates/protocol/tests/schema_snapshot.rs](crates/protocol/tests/schema_snapshot.rs)
- [crates/runtime/lib/exec_log.rs](crates/runtime/lib/exec_log.rs)
- [crates/runtime/lib/policy.rs](crates/runtime/lib/policy.rs)
- [crates/runtime/lib/relay.rs](crates/runtime/lib/relay.rs)

</details>



The `agentd` binary is the heart of the microsandbox guest environment. It runs as **PID 1** inside every microVM, serving as both the `init` process and the primary communication bridge to the host via a serial-based RPC protocol.

## 1. Init Sequence & Discovery

When the microVM boots, the kernel executes `agentd` as the init process. Its first responsibility is to prepare the guest environment and establish a communication channel with the host.

### Startup Steps
1.  **Boot Timing**: Captures `CLOCK_BOOTTIME` immediately upon entry in `main()` to track kernel boot duration [crates/agentd/bin/main.rs:24]().
2.  **Configuration**: Reads `MSB_*` environment variables. These are split into `BootParams` (one-shot init data) and `AgentdConfig` (runtime configuration like the default guest user) [crates/agentd/lib/config.rs:43-127]().
3.  **Synchronous Init**: Performs PID 1 initialization via `init::init()` [crates/agentd/lib/init.rs:20-51]().
    *   **Resource Limits**: Applies sandbox-wide baseline `rlimits` [crates/agentd/lib/init.rs:24](), [crates/agentd/lib/rlimit.rs:1-10]().
    *   **Mounting**: Mounts essential filesystems (`/proc`, `/sys`, `/dev`, `/dev/pts`, `/dev/shm`) [crates/agentd/lib/init.rs:112-185]().
    *   **Rootfs Assembly**: If `MSB_BLOCK_ROOT` is set, it mounts the root filesystem (Disk Image or OCI EROFS) and pivots into it [crates/agentd/lib/init.rs:203-209]().
    *   **Volume Mounts**: Applies `virtio-fs` directory/file mounts and `virtio-blk` disk mounts [crates/agentd/lib/init.rs:34-36]().
    *   **Network**: Configures hostname, `/etc/hosts`, and network interfaces [crates/agentd/lib/init.rs:37-45]().
4.  **PID 1 Handoff (Optional)**: If `MSB_HANDOFF_INIT` is specified (e.g., to run `systemd` as PID 1), `agentd` performs setup and forks. The parent execs into the new init, while the child continues as the agent loop [crates/agentd/lib/config.rs:91-112](), [crates/agentd/bin/main.rs:65-70]().
5.  **Serial Discovery**: Discovers the virtio serial port named `agent` [crates/agentd/lib/agent.rs:34](), [crates/protocol/lib/lib.rs:79]().
6.  **Main Loop**: Enters a `tokio` runtime to handle async serial I/O and session management [crates/agentd/bin/main.rs:78-94]().

**Agent Initialization Entity Mapping**
```mermaid
graph TD
    subgraph "Guest Init Space (agentd)"
        MAIN["bin/main.rs"] --> PARSE["BootParams::from_env()"]
        PARSE --> INIT["init::init()"]
        INIT --> MNT["linux::mount_filesystems()"]
        INIT --> NET["network::apply_network_config()"]
        INIT --> RUN_MNT["linux::mount_runtime()"]
    end

    subgraph "Host Communication"
        RUN["agent::run()"] <--> SER["Virtio Serial (/dev/virtio-ports/agent)"]
        SER <--> RELAY["AgentRelay (Host-side)"]
    end

    subgraph "Process Management"
        RUN --> SESSION["ExecSession::spawn()"]
        SESSION --> FORK["libc::fork() / execvp()"]
    end
    
    INIT -.-> RUN
```
**Sources:** [crates/agentd/bin/main.rs:24-97](), [crates/agentd/lib/init.rs:20-51](), [crates/agentd/lib/agent.rs:138-185](), [crates/agentd/lib/config.rs:43-127]()

## 2. The Microsandbox Protocol (CBOR)

Communication between the host and `agentd` uses a framed protocol encoded in **CBOR** over a virtio-serial channel. The wire format consists of a 4-byte length prefix followed by a binary header and the CBOR payload: `[len: u32 BE][id: u32 BE][flags: u8][CBOR(v, t, p)]` [crates/protocol/lib/message.rs:42]().

### Message Types
The protocol is defined in the `microsandbox-protocol` crate. Intermediaries (like the `AgentRelay`) can route frames using the `id` and `flags` in the binary header without parsing CBOR [crates/protocol/lib/message.rs:44-45]().

| Module | Purpose | Key Message Types |
| :--- | :--- | :--- |
| **`core`** | Basic lifecycle and identity. | `Ready`, `Shutdown`, `RelayClientDisconnected`, `Ping`, `Pong` [crates/protocol/lib/message.rs:97-139]() |
| **`exec`** | Process execution and I/O. | `ExecRequest`, `ExecStarted`, `ExecStdin`, `ExecStdout`, `ExecStderr`, `ExecExited`, `ExecFailed` [crates/protocol/lib/message.rs:141-183]() |
| **`fs`** | Filesystem manipulation. | `FsRequest`, `FsResponse`, `FsData` [crates/protocol/lib/message.rs:185-196]() |
| **`tcp`** | Outbound TCP relay. | `TcpConnect`, `TcpConnected`, `TcpData`, `TcpEof`, `TcpClose` [crates/protocol/lib/message.rs:198-216]() |

**Sources:** [crates/protocol/lib/message.rs:12-216](), [crates/protocol/lib/lib.rs:78-107]()

## 3. Session Management & Concurrent Exec

`agentd` supports multiple concurrent execution sessions. The host-side `AgentRelay` assigns non-overlapping correlation ID ranges to SDK clients (step size defined by `AGENT_RELAY_ID_RANGE_STEP`) so they can issue commands without ID collisions [crates/runtime/lib/relay.rs:8-10](), [crates/protocol/lib/lib.rs:107]().

### ExecSession Implementation
The `ExecSession` struct manages the lifecycle of a guest process [crates/agentd/lib/session.rs:121-130]().
*   **PTY Mode**: Uses pseudo-terminals for interactive sessions, allowing for window resizing via `ExecResize` [crates/agentd/lib/session.rs:126](), [crates/protocol/lib/message.rs:178-180]().
*   **Pipe Mode**: Uses standard pipes for non-interactive `stdin`/`stdout`/`stderr` streaming [crates/agentd/lib/session.rs:129]().
*   **Error Classification**: Maps OS `errno` values (e.g., `ENOENT`, `EACCES`) to protocol-level `ExecFailureKind` for host-side reporting [crates/agentd/lib/session.rs:78-93]().

### Data Multiplexing
A background task is spawned for every session to read its output. This data is sent back to the main agent loop via an `unbounded_channel` using the `SessionOutput` enum [crates/agentd/lib/session.rs:133-145](). The main loop in `agent::run` then encodes these as protocol messages and flushes them to the serial port [crates/agentd/lib/agent.rs:159-189]().

**Exec Session Flow**
```mermaid
sequenceDiagram
    participant Host as AgentRelay (Host)
    participant Loop as agent::run (Guest Loop)
    participant Sess as ExecSession (Guest)
    participant Proc as Child Process (PID N)

    Host->>Loop: Message::ExecRequest(ID=10, cmd="sh")
    Loop->>Sess: ExecSession::spawn(10)
    Sess->>Proc: fork() & execvp()
    Loop-->>Host: Message::ExecStarted(ID=10, pid=N)
    
    Proc->>Sess: Stdout/Stderr data
    Sess->>Loop: SessionOutput::Stdout(bytes)
    Loop->>Host: Message::ExecStdout(ID=10, bytes)
    
    Proc->>Loop: SIGCHLD / Exit
    Loop->>Host: Message::ExecExited(ID=10, status)
```
**Sources:** [crates/agentd/lib/session.rs:121-145](), [crates/agentd/lib/agent.rs:159-189](), [crates/runtime/lib/relay.rs:8-26]()

## 4. Filesystem Write Sessions

Filesystem operations are handled via `FsRequest` messages. `agentd` maintains internal state for streaming operations using `FsReadSession` and `FsWriteSession` [crates/agentd/lib/agent.rs:64-71]().

### Write Sessions
Writing files uses `FsWriteSession` to handle streaming data chunks [crates/agentd/lib/agent.rs:67]().
1.  The host initiates a write with an `FsRequest` carrying `MessageType::FsRequest` and the `Write` operation [crates/protocol/lib/message.rs:185-187]().
2.  `agentd` creates a session and opens the target file in `crates/agentd/lib/fs.rs`.
3.  The host streams `FsData` chunks [crates/protocol/lib/message.rs:195-196]().
4.  `agentd` writes chunks to the file and eventually closes it upon completion, sending a final `FsResponse` [crates/protocol/lib/message.rs:191-193]().

**Sources:** [crates/agentd/lib/agent.rs:64-71](), [crates/agentd/lib/fs.rs:33-35](), [crates/protocol/lib/message.rs:185-196]()

## 5. Heartbeats & Health

To detect guest hangs and enforce timeouts, `agentd` implements a heartbeat mechanism.
*   **Interval**: A timer triggers every 1 second (`HEARTBEAT_INTERVAL_SECS`) [crates/agentd/lib/agent.rs:49]().
*   **Activity Tracking**: The `ActivityTracker` increments counters and updates `activity_seq` whenever host/guest messages occur or bytes are moved [crates/agentd/lib/agent.rs:91-125]().
*   **Heartbeat Thread**: A dedicated OS thread (outside the Tokio runtime) periodically writes heartbeat data to ensure the pulse continues even under async executor load [crates/agentd/lib/agent.rs:162-172](). This thread is scheduled independently by the guest kernel [crates/agentd/lib/agent.rs:168-171]().
*   **Host-side Monitoring**: The host-side `HeartbeatReader` (in `crates/runtime`) reads activity updates to decide if the sandbox is `Idle` or `Active` based on the `--idle-timeout` policy [crates/runtime/lib/policy.rs:1-20]().

**Sources:** [crates/agentd/lib/agent.rs:49-172](), [crates/protocol/lib/lib.rs:82-95](), [crates/agentd/lib/heartbeat.rs:1-35]()

---

# Page: Filesystem Backends (OverlayFS, PassthroughFS, MemFS)

# Filesystem Backends (OverlayFS, PassthroughFS, MemFS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/filesystem/lib/backends/dualfs/dir_ops.rs](crates/filesystem/lib/backends/dualfs/dir_ops.rs)
- [crates/filesystem/lib/backends/dualfs/mod.rs](crates/filesystem/lib/backends/dualfs/mod.rs)
- [crates/filesystem/lib/backends/memfs/dir_ops.rs](crates/filesystem/lib/backends/memfs/dir_ops.rs)
- [crates/filesystem/lib/backends/memfs/mod.rs](crates/filesystem/lib/backends/memfs/mod.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/dir_ops.rs](crates/filesystem/lib/backends/passthroughfs/unix/dir_ops.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs](crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/inode.rs](crates/filesystem/lib/backends/passthroughfs/unix/inode.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs](crates/filesystem/lib/backends/passthroughfs/unix/mod.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/tests/test_corrupt_xattr.rs](crates/filesystem/lib/backends/passthroughfs/unix/tests/test_corrupt_xattr.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/tests/test_dir_ops.rs](crates/filesystem/lib/backends/passthroughfs/unix/tests/test_dir_ops.rs)
- [crates/filesystem/lib/backends/passthroughfs/windows/dir_ops.rs](crates/filesystem/lib/backends/passthroughfs/windows/dir_ops.rs)
- [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs](crates/filesystem/lib/backends/passthroughfs/windows/mod.rs)
- [crates/filesystem/lib/backends/passthroughfs/windows/ops.rs](crates/filesystem/lib/backends/passthroughfs/windows/ops.rs)
- [crates/filesystem/lib/backends/passthroughfs/windows/tests.rs](crates/filesystem/lib/backends/passthroughfs/windows/tests.rs)
- [crates/filesystem/lib/backends/shared/dir_snapshot.rs](crates/filesystem/lib/backends/shared/dir_snapshot.rs)
- [crates/network/lib/icmp_relay.rs](crates/network/lib/icmp_relay.rs)
- [crates/runtime/lib/bootstrap_fs.rs](crates/runtime/lib/bootstrap_fs.rs)

</details>



This page details the `crates/filesystem` crate, which provides the pluggable filesystem infrastructure for Microsandbox. It implements several backends—`OverlayFs`, `PassthroughFs`, `MemFs`, and `DualFs`—all unified under the `DynFileSystem` trait. These backends allow the `agentd` (guest init) to interact with host resources via `virtio-fs` while maintaining strict security boundaries, supporting OCI layer stacking, and providing stat virtualization.

## The DynFileSystem Trait

The `DynFileSystem` trait defines the interface for all filesystem backends. It abstracts standard POSIX-like operations (lookup, read, write, getattr, etc.) into a format compatible with the FUSE protocol used by `virtio-fs`. [crates/filesystem/lib/lib.rs:44-48]().

### Key Shared Infrastructure
- **Inode Management**: Shared logic for allocating synthetic 64-bit inode numbers and tracking them via tables. [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:187-191]().
- **Directory Snapshots**: A common mechanism for `readdir` where a point-in-time snapshot is built on the first call to ensure consistency during the handle's lifetime. [crates/filesystem/lib/backends/shared/dir_snapshot.rs:1-30](). This avoids backend-specific cookie semantics like macOS `telldir` values leaking into guest-visible offsets. [crates/filesystem/lib/backends/passthroughfs/unix/dir_ops.rs:3-6]().
- **Stat Virtualization**: Logic to override UID/GID/Mode via extended attributes (`user.msb.override_stat`) or sidecar files, allowing unprivileged host processes to simulate root ownership inside the guest. [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:60-89]().
- **Init Injection**: Every backend automatically injects a synthetic `init.krun` file at the root (`ROOT_INODE`). This file contains the `agentd` binary bytes, allowing the guest to execute its init process directly from the virtio-fs mount. [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs:45-47](), [crates/filesystem/lib/backends/memfs/dir_ops.rs:97-101]().

Sources: [crates/filesystem/lib/lib.rs:44-48](), [crates/filesystem/lib/backends/shared/dir_snapshot.rs:1-30](), [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:60-89](), [crates/filesystem/lib/backends/passthroughfs/unix/dir_ops.rs:3-6](), [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs:45-47](), [crates/filesystem/lib/backends/memfs/dir_ops.rs:97-101]()

---

## PassthroughFs: Host Bind-Mounts

`PassthroughFs` maps a guest directory directly to a host directory. It is the primary backend for "bind" mounts and persistent volumes. [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:1-5](). It supports configurable `StatVirtualization` and `HostPermissions` policies to control how metadata and permissions are mirrored between guest and host. [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:67-111]().

### Stat Virtualization & Security
Since Microsandbox runs as an unprivileged process, it cannot call `chown` or `mknod`. `PassthroughFs` solves this by:
1.  **Xattr Overrides**: Storing the "intended" guest UID/GID/Mode in the `user.msb.override_stat` xattr (on Unix) or Alternative Data Streams (on Windows). [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:60-89](), [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs:51]().
2.  **setattr Emulation**: UID/GID/mode changes are stored in the override xattr rather than calling real host `fchown`/`fchmod`. [crates/filesystem/lib/backends/passthroughfs/windows/ops.rs:35-44]().
3.  **Path Validation**: Validating all guest-provided names to prevent path traversal and protecting the synthetic `init.krun` binary from modification. [crates/filesystem/lib/backends/passthroughfs/windows/ops.rs:217-225]().
4.  **Host Permission Mirroring**: If `HostPermissions::Mirror` is enabled, ordinary `0o777` perm bits are mirrored to the host inode, applying an owner-access floor so the host process never loses access to its own inodes. [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:91-111]().

### Quota Management
`PassthroughFs` supports `quota_bytes` to limit guest-attributable growth. It charges the quota for growth during create or write operations. [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs:186-210](). The first write-intent operation triggers a baseline walk so pre-existing host files are not counted against the guest's quota. [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs:205-209]().

**Title: PassthroughFs Component Interaction**
```mermaid
graph TD
    subgraph "Guest Space (virtio-fs)"
        G["Guest Process"] -- "FUSE Request" --> V["virtio-fs Device"]
    end

    subgraph "Host Space (PassthroughFs)"
        V -- "do_lookup" --> I["Inode Table (MultikeyBTreeMap)"]
        I -- "do_getattr" --> X["Stat Virtualization Logic"]
        X -- "user.msb.override_stat" --> HFS["Host Filesystem"]
        
        V -- "do_read / do_write" --> F["Handle Table (BTreeMap<u64, Arc<HandleData>>)"]
        F -- "write_from / read_to" --> HFS["Host Filesystem"]
        
        V -- "do_mkdir / do_create" --> Q["Quota Manager (DirQuota)"]
        Q -- "quota_charge_growth" --> HFS["Host Filesystem"]
    end

    style G stroke-width:2px
    style HFS stroke-width:2px
```
Sources: [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:182-198](), [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs:144-155](), [crates/filesystem/lib/backends/passthroughfs/windows/ops.rs:22-44](), [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs:186-210](), [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs:102-171]()

---

## OverlayFs: OCI Image Stacking

`OverlayFs` provides copy-on-write (CoW) functionality by stacking multiple read-only "lower" layers (OCI images) and one writable "upper" layer.

### Merged Readdir & Whiteouts
The overlay `readdir` merges entries across all layers: upper first, then lowers (top-down). It handles OCI-style whiteouts:
- **Explicit Whiteouts (`.wh.<filename>`)**: These entries mask lower files.
- **Opaque Directories (`.wh..wh..opq`)**: These markers stop the scanning of lower layers for that directory.

### Copy-Up Logic
When a file in a read-only lower layer is opened for writing or modified, `OverlayFs` performs a "copy-up":
1.  The file is copied from the lower layer to the writable upper layer.
2.  The internal `NodeState` for that inode is updated from `Lower` to `Upper`.
3.  A `copy_up_lock` is used to prevent races during this transition.

---

## MemFs & DualFs

### MemFs (In-Memory)
`MemFs` is a fully in-memory filesystem used for transient data or small `tmpfs` mounts. 
- **Structure**: It manages directory structures using `InodeContent::Directory { children, .. }`. [crates/filesystem/lib/backends/memfs/mod.rs:184-191]().
- **Snapshots**: `do_readdir` builds a point-in-time snapshot on the first call via `build_snapshot`, ensuring stable offsets via the `SnapshotEntry` trait. [crates/filesystem/lib/backends/memfs/dir_ops.rs:197-213](), [crates/filesystem/lib/backends/memfs/dir_ops.rs:219-237]().
- **Init Injection**: Like other backends, it injects the `init.krun` binary at the root (`ROOT_INODE`). [crates/filesystem/lib/backends/memfs/dir_ops.rs:97-101]().

### DualFs (Policy-Based Dispatch)
`DualFs` acts as a proxy that dispatches requests to two different backends (Backend A and Backend B) based on a `DualDispatchPolicy`. [crates/filesystem/lib/backends/dualfs/mod.rs:1-5]().
- **Planning**: For every operation, it computes a `DualDispatchPlan` using the provided policy in `do_opendir`. [crates/filesystem/lib/backends/dualfs/dir_ops.rs:37-62]().
- **MergeReaddir**: It can merge directory listings from both backends into a single view for the guest, filtering out internal staging directories like `.dualfs_staging`. [crates/filesystem/lib/backends/dualfs/dir_ops.rs:29-31]().
- **Node Resolution**: It maintains a guest inode table where nodes can exist on either or both backends. [crates/filesystem/lib/backends/dualfs/dir_ops.rs:73-92]().

**Title: DualFs Dispatch Architecture**
```mermaid
graph TD
    subgraph "DualFs Orchestrator"
        D["do_opendir"] --> P["DualDispatchPolicy::plan"]
        P -- "UseBackendA" --> BA["BackendA (DynFileSystem)"]
        P -- "UseBackendB" --> BB["BackendB (DynFileSystem)"]
        P -- "MergeReaddir" --> S["build_readdir_snapshot"]
        S -- "SnapshotEntry" --> DE["MergedDirEntry"]
    end

    subgraph "Backends"
        BA --> F1["MemFs / PassthroughFs"]
        BB --> F2["MemFs / PassthroughFs"]
    end
```
Sources: [crates/filesystem/lib/backends/dualfs/mod.rs:60-81](), [crates/filesystem/lib/backends/dualfs/dir_ops.rs:37-62](), [crates/filesystem/lib/backends/dualfs/types.rs:1-20]()

---

## Guest Integration: agentd & virtio-fs

The `agentd` binary (running as PID 1 in the guest) interacts with these backends via the `virtio-fs` protocol.

1.  **Mounting**: The host `msb_krun` instance starts the VMM with a `virtio-fs` device. The guest kernel sends FUSE requests over the virtio queue.
2.  **Inode Translation**: The backends map guest-visible synthetic inodes to host-side file descriptors or memory buffers. `PassthroughFs` tracks FUSE inodes and host identity. [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:187-191]().
3.  **Open Flag Translation**: On macOS/Windows hosts, Linux guest open flags (e.g., `O_TRUNC`, `O_APPEND`) are translated to host equivalents to ensure correct behavior. [crates/filesystem/lib/backends/passthroughfs/unix/inode.rs:110-150](), [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs:92-98]().
4.  **Zero-Copy I/O**: Backends use `ZeroCopyWriter` and `ZeroCopyReader` to bridge FUSE buffers directly to host file I/O without intermediate copying. [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs:102-120]().
5.  **Agentd Embedding**: The `agentd` binary is served via the synthetic `init.krun` file. [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs:112-114]().

Sources: [crates/filesystem/lib/backends/passthroughfs/unix/mod.rs:187-191](), [crates/filesystem/lib/backends/passthroughfs/unix/inode.rs:110-150](), [crates/filesystem/lib/backends/passthroughfs/windows/mod.rs:92-98](), [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs:102-120]()

---

# Page: OCI Image Management

# OCI Image Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/lib/commands/image.rs](crates/cli/lib/commands/image.rs)
- [crates/cli/lib/ui.rs](crates/cli/lib/ui.rs)
- [crates/image/lib/archive/docker.rs](crates/image/lib/archive/docker.rs)
- [crates/image/lib/cache/mod.rs](crates/image/lib/cache/mod.rs)
- [crates/image/lib/cache/store.rs](crates/image/lib/cache/store.rs)
- [crates/image/lib/erofs/reader.rs](crates/image/lib/erofs/reader.rs)
- [crates/image/lib/lib.rs](crates/image/lib/lib.rs)
- [crates/image/lib/progress.rs](crates/image/lib/progress.rs)
- [crates/image/lib/registry/client.rs](crates/image/lib/registry/client.rs)
- [docs/cli/image-commands.mdx](docs/cli/image-commands.mdx)
- [docs/images/overview.mdx](docs/images/overview.mdx)
- [docs/sdk/python/images.mdx](docs/sdk/python/images.mdx)
- [docs/sdk/rust/images.mdx](docs/sdk/rust/images.mdx)
- [sdk/python/integration/test_images.py](sdk/python/integration/test_images.py)
- [sdk/python/src/image.rs](sdk/python/src/image.rs)
- [sdk/python/tests/test_image_archive.py](sdk/python/tests/test_image_archive.py)
- [sdk/rust/lib/image/mod.rs](sdk/rust/lib/image/mod.rs)

</details>



Microsandbox utilizes standard Open Container Initiative (OCI) images as the foundation for its MicroVM root filesystems. The `microsandbox-image` crate implements the full lifecycle: pulling from remote registries, platform-specific manifest resolution, concurrent layer extraction into EROFS images, and a content-addressable global cache [crates/image/lib/lib.rs:1-9]().

## Registry Client and Platform Resolution

The `Registry` struct wraps the `oci-client` crate to provide high-level operations like authenticated pulls, platform resolution, and progress streaming [crates/image/lib/registry/client.rs:56-61]().

### Key Capabilities
1.  **Platform Resolution**: Automatically selects the correct image digest for the host architecture. It detects the CPU architecture and maps it to OCI-standard names via the `Platform` type [crates/image/lib/platform.rs:5-40](), [crates/image/lib/registry/client.rs:59-59]().
2.  **Authentication**: Supports `RegistryAuth`, which resolves credentials from the OS credential store, environment variables (`password_env`), or fallback to standard Docker configuration files [docs/cli/image-commands.mdx:157-168](). The CLI provides `msb registry login` to manage these credentials securely [docs/cli/image-commands.mdx:133-156]().
3.  **Concurrency**: The pull pipeline downloads blobs and materializes EROFS layers concurrently. The system uses a semaphore to limit the pipeline to a maximum of 16 concurrently active layer tasks [crates/image/lib/registry/client.rs:49-50](), [crates/image/lib/registry/client.rs:80-88]().

### Code Entity Mapping: Reference Resolution
The following diagram illustrates how a string reference is transformed into internal entities.

Title: Image Reference Resolution
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["'python:3.11-slim'"]
    end

    subgraph "CodeEntitySpace"
        Ref["oci_client::Reference [crates/image/lib/lib.rs:52]"]
        Reg["Registry [crates/image/lib/registry/client.rs:56]"]
        Plat["Platform [crates/image/lib/platform.rs:30]"]
        Auth["oci_client::secrets::RegistryAuth [crates/image/lib/registry/client.rs:58]"]
        
        Input --> Ref
        Ref --> Reg
        Plat --> Reg
        Auth --> Reg
    end
```
Sources: [crates/image/lib/registry/client.rs:56-61](), [crates/image/lib/platform.rs:30-40](), [crates/image/lib/registry/client.rs:135-144]()

## Pull Pipeline and Progress Streaming

Pulling an image involves a multi-step pipeline that provides real-time feedback via `PullProgress` events [crates/image/lib/progress.rs:20-123]().

1.  **Resolving**: The client fetches the manifest or index for the target `Platform` from the registry [crates/image/lib/registry/client.rs:135-179]().
2.  **Locking**: Exclusive file locks are acquired during materialization via `lock_exclusive` and `open_lock_file` to prevent race conditions [crates/image/lib/registry/client.rs:23-26]().
3.  **Downloading**: Layers are fetched from the registry. The system verifies the `Digest` of every downloaded blob to ensure integrity [crates/image/lib/digest.rs:1-50]().
4.  **Materializing**: Compressed layers are converted into EROFS filesystem images [crates/image/lib/registry/client.rs:29-31](). The `MaterializeProgressReader` throttles progress updates to every 256 KiB (`MATERIALIZE_PROGRESS_EMIT_BYTES`) to avoid flooding the event channel [crates/image/lib/registry/client.rs:46-46](), [crates/image/lib/registry/client.rs:104-111]().

### Progress Events
The `pull` method can be monitored via a `PullProgressSender` passed in `PullOptions` [crates/image/lib/registry/client.rs:173-179]().

| Event Type | Description |
| :--- | :--- |
| `Resolving` | Fetching manifest from registry [crates/image/lib/progress.rs:22-25](). |
| `LayerDownloadProgress` | Transferring layer blobs, reporting bytes transferred/total [crates/image/lib/progress.rs:40-49](). |
| `LayerMaterializeProgress` | Unpacking tarballs and writing EROFS images [crates/image/lib/progress.rs:78-85](). |
| `StitchComplete` | Final metadata and VMDK descriptors written [crates/image/lib/progress.rs:114-114](). |

Sources: [crates/image/lib/registry/client.rs:173-179](), [crates/image/lib/progress.rs:20-123](), [crates/image/lib/registry/client.rs:46-50]()

## Global Cache (Content-Addressable Store)

Microsandbox maintains a `GlobalCache` to de-duplicate layers across different images [crates/image/lib/cache/store.rs:56-71]().

*   **Directory Layout**: The cache is organized into subdirectories: `layers/` (per-layer EROFS), `fsmeta/` (merged metadata EROFS), `vmdk/` (VMDK descriptors), and `manifests/` (JSON metadata) [crates/image/lib/cache/store.rs:43-55]().
*   **Content-Addressable**: Layers are identified by their `diff_id`. The `Digest` type handles `sha256:hex` strings and provides path-safe formatting [crates/image/lib/digest.rs:1-50](), [crates/image/lib/cache/store.rs:180-183]().
*   **Metadata**: `CachedImageMetadata` stores the resolved manifest, config, and layer mapping (digest to diff_id) [crates/image/lib/cache/store.rs:75-88]().
*   **PullPolicy**: The `PullPolicy` enum defines `Always` (re-check registry), `IfMissing` (default), or `Never` (local cache only) [docs/images/overview.mdx:15-19]().

### Code Entity Mapping: Cache Operations
Title: Cache Store Architecture
```mermaid
graph TD
    subgraph "GlobalCache [crates/image/lib/cache/store.rs]"
        LD["layers/ {diff_id}.erofs [crates/image/lib/cache/store.rs:20]"]
        MD["manifests/ {sha256}.json [crates/image/lib/cache/store.rs:29]"]
        FD["fsmeta/ {manifest}.erofs [crates/image/lib/cache/store.rs:23]"]
        VD["vmdk/ {manifest}.vmdk [crates/image/lib/cache/store.rs:26]"]
    end

    subgraph "Entities"
        CIM["CachedImageMetadata [crates/image/lib/cache/store.rs:75]"]
        CLM["CachedLayerMetadata [crates/image/lib/cache/store.rs:92]"]
    end

    CIM --> MD
    CLM --> LD
```
Sources: [crates/image/lib/cache/store.rs:19-101](), [docs/images/overview.mdx:203-208]()

## Archive Management (Load/Save)

Microsandbox supports importing and exporting images via standard archives [crates/image/lib/archive/docker.rs:1-70]().

*   **`msb load`**: Ingests Docker `docker save` archives or OCI Image Layouts. It stages blobs into the cache and then runs the EROFS materialization pipeline locally [crates/image/lib/archive/docker.rs:45-50](), [crates/cli/lib/commands/image.rs:83-96]().
*   **`msb save`**: Exports cached images. Since microsandbox stores materialized EROFS layers, `msb save` regenerates tar streams from the cache to produce a standard archive [crates/image/lib/archive/docker.rs:72-82](), [crates/cli/lib/commands/image.rs:99-116]().
*   **Digest Stability**: Note that `msb save` produces semantically equivalent but not byte-identical archives compared to the original registry source, as tar headers may be regenerated [docs/cli/image-commands.mdx:67-67]().

Sources: [crates/image/lib/archive/docker.rs:1-128](), [crates/cli/lib/commands/image.rs:179-180](), [docs/cli/image-commands.mdx:31-68]()

## Database Persistence

While `GlobalCache` owns the on-disk artifacts, the `Image` static namespace in the SDK crates owns the metadata lifecycle within the microsandbox SQLite database [sdk/rust/lib/image/mod.rs:1-5]().

*   **`Image::persist`**: Upserts manifests, configs, and layers into the database after a successful pull [sdk/rust/lib/image/mod.rs:191-195]().
*   **Fast Path**: If an `image_ref` already points to the correct `manifest_digest`, the system skips transactional upserts and only refreshes `last_used_at` for LRU GC [sdk/rust/lib/image/mod.rs:181-190]().
*   **Pruning**: `Image::prune` removes cached image records from the database and returns an `ImagePruneReport` detailing reclaimed disk space and removed artifacts [sdk/rust/lib/image/mod.rs:107-120]().

Sources: [sdk/rust/lib/image/mod.rs:1-203](), [sdk/python/src/image.rs:85-95](), [docs/images/overview.mdx:216-218]()

---

# Page: Networking Stack (smoltcp, Policy, Secrets, TLS)

# Networking Stack (smoltcp, Policy, Secrets, TLS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentd/lib/tls.rs](crates/agentd/lib/tls.rs)
- [crates/cli/lib/commands/modify.rs](crates/cli/lib/commands/modify.rs)
- [crates/image/lib/registry/builder.rs](crates/image/lib/registry/builder.rs)
- [crates/network/lib/builder.rs](crates/network/lib/builder.rs)
- [crates/network/lib/config.rs](crates/network/lib/config.rs)
- [crates/network/lib/conn.rs](crates/network/lib/conn.rs)
- [crates/network/lib/device.rs](crates/network/lib/device.rs)
- [crates/network/lib/dns/forwarder.rs](crates/network/lib/dns/forwarder.rs)
- [crates/network/lib/dns/interceptor.rs](crates/network/lib/dns/interceptor.rs)
- [crates/network/lib/dns/proxies/dot.rs](crates/network/lib/dns/proxies/dot.rs)
- [crates/network/lib/dns/proxies/udp.rs](crates/network/lib/dns/proxies/udp.rs)
- [crates/network/lib/icmp_error.rs](crates/network/lib/icmp_error.rs)
- [crates/network/lib/network.rs](crates/network/lib/network.rs)
- [crates/network/lib/policy/types.rs](crates/network/lib/policy/types.rs)
- [crates/network/lib/proxy.rs](crates/network/lib/proxy.rs)
- [crates/network/lib/secrets/config.rs](crates/network/lib/secrets/config.rs)
- [crates/network/lib/secrets/handler.rs](crates/network/lib/secrets/handler.rs)
- [crates/network/lib/stack.rs](crates/network/lib/stack.rs)
- [crates/network/lib/tls/certgen.rs](crates/network/lib/tls/certgen.rs)
- [crates/network/lib/tls/proxy.rs](crates/network/lib/tls/proxy.rs)
- [crates/network/lib/tls/state.rs](crates/network/lib/tls/state.rs)
- [crates/network/lib/udp_fragments.rs](crates/network/lib/udp_fragments.rs)
- [crates/network/lib/udp_relay.rs](crates/network/lib/udp_relay.rs)
- [docs/networking/dns.mdx](docs/networking/dns.mdx)
- [docs/networking/overview.mdx](docs/networking/overview.mdx)
- [docs/networking/tls.mdx](docs/networking/tls.mdx)
- [docs/sdk/go/networking.mdx](docs/sdk/go/networking.mdx)
- [docs/sdk/python/networking.mdx](docs/sdk/python/networking.mdx)
- [docs/sdk/rust/networking.mdx](docs/sdk/rust/networking.mdx)
- [docs/sdk/typescript/networking.mdx](docs/sdk/typescript/networking.mdx)
- [sdk/python/microsandbox/types.py](sdk/python/microsandbox/types.py)
- [sdk/rust/lib/sandbox/modify.rs](sdk/rust/lib/sandbox/modify.rs)
- [sdk/rust/tests/domain_policy.rs](sdk/rust/tests/domain_policy.rs)
- [sdk/rust/tests/http_connect_secret.rs](sdk/rust/tests/http_connect_secret.rs)

</details>



The `microsandbox-network` crate implements an in-process TCP/IP stack that provides fine-grained control over microVM connectivity. Unlike traditional container networking that relies on host-level TAP devices and bridges, Microsandbox uses `smoltcp` to terminate network traffic directly within the runtime process. This architecture enables features like DNS interception, secret placeholder substitution, and transparent TLS proxying without requiring elevated host privileges. [crates/network/lib/stack.rs:1-6]()

## Network Architecture & smoltcp Integration

Microsandbox integrates `smoltcp` to provide a full-stack network implementation (Ethernet, IPv4/IPv6, TCP, UDP, ICMP) that communicates with the microVM via a virtio-net interface provided by `msb_krun`. [crates/network/lib/stack.rs:1-6]()

### Data Flow: Guest to Host
1.  **Virtio-Net**: The guest kernel sends packets over the virtio-net device managed by `msb_krun`, which are read by the `SmoltcpDevice`. [crates/network/lib/stack.rs:26-26](), [crates/network/lib/stack.rs:149-152]()
2.  **Classification**: Before `smoltcp` processes a frame, `classify_frame` pre-inspects it. This allows the stack to handle non-DNS UDP via a relay and create sockets for TCP SYNs before they reach the stack to prevent auto-RST. [crates/network/lib/stack.rs:59-89](), [crates/network/lib/stack.rs:126-141]()
3.  **Connection Tracking**: The `ConnectionTracker` monitors incoming packets. On TCP SYN detection, it creates a `smoltcp` socket and binds it to the specific destination IP/port. [crates/network/lib/conn.rs:150-164]()
4.  **Host Relay**: Authorized traffic is relayed to standard host OS sockets (e.g., `tokio::net::TcpStream`) via proxy tasks. [crates/network/lib/proxy.rs:1-6](), [crates/network/lib/proxy.rs:148-159]()
5.  **UDP Relay**: Non-DNS UDP datagrams are handled entirely outside `smoltcp` via a dedicated `UdpRelay` to support wildcard port behavior that `smoltcp` lacks. [crates/network/lib/stack.rs:61-63](), [crates/network/lib/udp_relay.rs:1-10]()

**Entity Mapping: Networking Components**
```mermaid
graph TD
    subgraph "Guest VM"
        G_APP["Guest Application"]
        G_KERN["Guest Kernel (TCP/IP)"]
    end

    subgraph "microsandbox-network (Host Process)"
        VNET["SmoltcpDevice (Virtio-Net)"]
        CLASS["classify_frame"]
        TRACKER["ConnectionTracker"]
        SMOL["smoltcp::iface::Interface"]
        PROXY["tcp_proxy_task / tls_proxy_task"]
        POLICY["NetworkPolicy Engine"]
        SECRETS["SecretsHandler"]
        DNS["DnsForwarder"]
        UDP_RELAY["UdpRelay"]
    end

    G_APP --> G_KERN
    G_KERN -->|"Packets"| VNET
    VNET --> CLASS
    CLASS -->|"TCP SYN"| TRACKER
    CLASS -->|"UDP/53"| DNS
    CLASS -->|"Other UDP"| UDP_RELAY
    TRACKER --> SMOL
    SMOL --> PROXY
    PROXY --> POLICY
    PROXY --> SECRETS
    SECRETS -->|"Host Socket"| INTERNET["Public Internet"]
```
Sources: [crates/network/lib/stack.rs:59-89](), [crates/network/lib/proxy.rs:148-159](), [crates/network/lib/conn.rs:51-58](), [crates/network/lib/tls/proxy.rs:65-75]()

---

## Network Policy Enforcement

Connectivity is governed by the `NetworkPolicy` struct, which defines ordered `Rule` sets evaluated in a first-match-wins sequence per direction (`Egress`, `Ingress`, or `Any`). [crates/network/lib/policy/types.rs:36-60]()

| Component | Description |
| :--- | :--- |
| `Direction` | Determines if a rule applies to `Egress` (outbound), `Ingress` (inbound), or `Any`. [crates/network/lib/policy/types.rs:103-115]() |
| `Destination` | Can be a `Cidr`, `Domain`, `DomainSuffix`, or `Group`. [crates/network/lib/policy/types.rs:126-145]() |
| `DestinationGroup` | Pre-defined sets like `Public`, `Private`, `Loopback`, `Metadata` (169.254.169.254), and `Host`. [crates/network/lib/policy/types.rs:156-182]() |
| `Action` | Either `Allow` or `Deny`. [crates/network/lib/policy/types.rs:63-71]() |

### DNS Interception & Rebinding Protection
The stack intercepts DNS traffic to enforce domain-level security:
1.  **DnsInterceptor**: Bridges `smoltcp` UDP sockets to an async `DnsForwarder`. [crates/network/lib/dns/forwarder.rs:3-9]()
2.  **Forwarder Logic**: Parses queries using `hickory-proto`. It applies block lists and chooses upstreams based on `NetworkPolicy`. [crates/network/lib/dns/forwarder.rs:138-154]()
3.  **Rebind Protection**: Prevents DNS rebinding attacks by validating resolved IPs. If an answer resolves a domain to a private/loopback IP when not explicitly allowed, the response is blocked. [crates/network/lib/dns/forwarder.rs:19-23](), [crates/network/lib/dns/common/filter.rs:1-10]()
4.  **DNS-Pinning**: Maintains a cache of observed DNS answers. A connection only matches a domain rule if its destination IP was actually returned as an answer to a prior DNS query for that domain. [crates/network/lib/dns/forwarder.rs:103-107]()
5.  **Host Alias**: Locally synthesizes answers for `host.microsandbox.internal` pointing to the gateway IP. [crates/network/lib/dns/forwarder.rs:64-67](), [crates/network/lib/dns/forwarder.rs:109-112]()

Sources: [crates/network/lib/policy/types.rs:42-182](), [crates/network/lib/dns/forwarder.rs:1-23](), [docs/networking/dns.mdx:1-20]()

---

## Secret Placeholder Substitution

Microsandbox implements a "Zero-Trust Secrets" model where sensitive values never enter the microVM. Credentials stay on the host, and the guest only sees opaque placeholders. [crates/network/lib/secrets/handler.rs:1-5]()

### Implementation Mechanism
1.  **Injection**: The SDK injects secrets as environment variables where the value is a unique placeholder. [crates/network/lib/builder.rs:50-59](), [crates/network/lib/builder.rs:183-201]()
2.  **Interception**: The `SecretsHandler` is initialized for intercepted connections, filtering based on whether the host is authorized to receive the secret via `allowed_hosts`. [crates/network/lib/secrets/handler.rs:68-82]()
3.  **Substitution**: In `intercept_relay`, the proxy scans outbound decrypted plaintext for placeholders. It can substitute in HTTP/1 and HTTP/2 headers (via HPACK decoding/encoding), `Basic` auth, or request bodies. [crates/network/lib/secrets/handler.rs:1-5](), [crates/network/lib/secrets/handler.rs:113-129]()
4.  **Violation Policy**: If a placeholder is detected in traffic to an unauthorized host, a `ViolationAction` (Block, Log, or Terminate) is triggered. [crates/network/lib/secrets/handler.rs:75-76](), [crates/network/lib/secrets/config.rs:15-25]()

Sources: [crates/network/lib/secrets/handler.rs:1-111](), [crates/network/lib/tls/proxy.rs:172-187](), [crates/network/lib/builder.rs:183-201]()

---

## TLS Interception Proxy

To perform secret substitution and domain filtering in encrypted traffic, Microsandbox includes a transparent TLS MITM proxy. [crates/network/lib/tls/proxy.rs:1-6]()

### Proxy Logic & SNI Routing
1.  **SNI Extraction**: The proxy buffers the initial `ClientHello` (up to 16KB) to extract the Server Name Indication (SNI). [crates/network/lib/tls/proxy.rs:31-32](), [crates/network/lib/tls/proxy.rs:114-122]()
2.  **Policy Evaluation**: Applies `Domain` / `DomainSuffix` rules against the SNI before establishing any connection. [crates/network/lib/tls/proxy.rs:142-157]()
3.  **Bypass vs Intercept**: If the SNI matches a bypass pattern (e.g., `should_bypass`), the proxy performs a raw TCP splice (`bypass_relay`). Otherwise, it enters `intercept_relay`. [crates/network/lib/tls/proxy.rs:159-187]()
4.  **MITM Handshake**:
    *   **DomainCert**: Generates a per-domain certificate signed by the internal CA. [crates/network/lib/tls/certgen.rs:31-61]()
    *   **Guest-Facing**: Terminates the guest's TLS connection using `rustls`. [crates/network/lib/tls/proxy.rs:172-187]()
    *   **Server-Facing**: Establishes a new TLS connection to the real server using `tokio-rustls`. [crates/network/lib/tls/proxy.rs:200-204]()

### Guest CA Installation
The guest agent (`agentd`) detects the CA certificate during init. [crates/agentd/lib/tls.rs:56-60]()
*   **Trust Stores**: It copies the CA to distro-specific paths (e.g., `/usr/local/share/ca-certificates/`) and updates the system bundle. [crates/agentd/lib/tls.rs:68-72]()
*   **Environment**: It sets `SSL_CERT_FILE`, `CURL_CA_BUNDLE`, and `NODE_EXTRA_CA_CERTS` so runtimes trust the proxy. [crates/agentd/lib/tls.rs:76-85]()

**TLS Interception Flow**
```mermaid
sequenceDiagram
    participant Guest as Guest Application
    participant Proxy as tls_proxy_task (Host)
    participant State as TlsState (Cache)
    participant Server as Upstream Server

    Guest->>Proxy: TCP SYN (Port 443)
    Proxy->>Guest: TCP SYN-ACK
    Guest->>Proxy: TLS ClientHello (SNI: "api.foo.com")
    Note over Proxy: extract_sni_from_channel
    Proxy->>State: get_or_generate_cert("api.foo.com")
    State-->>Proxy: DomainCert (Signed by MSB CA)
    Proxy->>Guest: TLS ServerHello + Certificate
    Guest->>Proxy: Finished (Encrypted)
    Proxy->>Server: ClientHello (Real SNI)
    Server-->>Proxy: Server Certificate
    Proxy->>Server: Finished
    Note over Proxy: intercept_relay active; SecretsHandler Substitution Enabled
```
Sources: [crates/network/lib/tls/proxy.rs:96-188](), [crates/agentd/lib/tls.rs:53-89](), [crates/network/lib/tls/certgen.rs:31-61]()

---

## Port Publishing & UDP Relay

### Port Publishing
The `PortPublisher` allows mapping host ports to guest ports. [crates/network/lib/publisher.rs:79-84]()
*   **TCP**: Binds a `TcpListener` on the host and forwards to the `smoltcp` stack via `InboundRelay`. [crates/network/lib/publisher.rs:108-114](), [crates/network/lib/publisher.rs:153-163]()
*   **UDP**: Manages host-side `UdpSocket` instances and performs NAT-like mapping to guest ephemeral ports. [crates/network/lib/publisher.rs:119-127](), [crates/network/lib/publisher.rs:137-146]()

### QUIC Blocking & Trust
*   **QUIC Blocking**: When TLS interception is enabled, the stack can block UDP/443 to force fallback to TCP/TLS for inspection, as QUIC is harder to intercept transparently. [crates/network/lib/tls/config.rs:15-25]()
*   **Host CA Trust**: If `trust_host_cas` is enabled, the host's trusted root CAs are shipped into the guest and installed by `agentd`. [crates/agentd/lib/tls.rs:98-115]()

Sources: [crates/network/lib/publisher.rs:1-29](), [crates/agentd/lib/tls.rs:98-115](), [crates/network/lib/tls/config.rs:15-25]()

---

# Page: Snapshots & Persistence

# Snapshots & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/lib/commands/snapshot.rs](crates/cli/lib/commands/snapshot.rs)
- [crates/db/Cargo.toml](crates/db/Cargo.toml)
- [crates/db/lib/connection.rs](crates/db/lib/connection.rs)
- [crates/db/lib/entity/snapshot.rs](crates/db/lib/entity/snapshot.rs)
- [crates/db/lib/lib.rs](crates/db/lib/lib.rs)
- [crates/db/lib/pool.rs](crates/db/lib/pool.rs)
- [crates/db/lib/retry.rs](crates/db/lib/retry.rs)
- [crates/image/lib/snapshot/manifest.rs](crates/image/lib/snapshot/manifest.rs)
- [crates/image/lib/snapshot/mod.rs](crates/image/lib/snapshot/mod.rs)
- [sdk/node-ts/native/snapshot.rs](sdk/node-ts/native/snapshot.rs)
- [sdk/node-ts/src/snapshot-handle.ts](sdk/node-ts/src/snapshot-handle.ts)
- [sdk/rust/lib/error.rs](sdk/rust/lib/error.rs)
- [sdk/rust/lib/snapshot/archive.rs](sdk/rust/lib/snapshot/archive.rs)
- [sdk/rust/lib/snapshot/create.rs](sdk/rust/lib/snapshot/create.rs)
- [sdk/rust/lib/snapshot/mod.rs](sdk/rust/lib/snapshot/mod.rs)
- [sdk/rust/lib/snapshot/store.rs](sdk/rust/lib/snapshot/store.rs)
- [sdk/rust/lib/snapshot/verify.rs](sdk/rust/lib/snapshot/verify.rs)
- [sdk/rust/tests/snapshot_artifact.rs](sdk/rust/tests/snapshot_artifact.rs)

</details>



A snapshot is a portable, on-disk capture of a stopped sandbox's writable filesystem overlay. Microsandbox uses snapshots to enable cold-booting fresh VMs from a pre-configured state, facilitating "forking" workflows for AI agents. Persistence is managed via a combination of a structured filesystem layout for artifacts and a SQLite database for indexing and metadata.

## Snapshot Subsystem Overview

The snapshot subsystem captures the `upper.ext4` file—the writable layer of the OverlayFS used by the microVM—alongside a `SnapshotManifest` that pins the underlying OCI image [sdk/rust/lib/snapshot/mod.rs:1-7]().

### The Snapshot Artifact
A snapshot is stored as a directory containing two primary files:
1.  **`snapshot.json`**: The canonical JSON descriptor (previously `manifest.json`). Its SHA-256 digest over the normalized canonical byte form serves as the snapshot's unique identity [crates/image/lib/snapshot/manifest.rs:1-7]().
2.  **`upper.ext4`**: The raw ext4 disk image representing the sandbox's mutations [crates/image/lib/snapshot/manifest.rs:33-34]().

### Snapshot Creation & Lifecycle
Snapshotting is restricted to **stopped** or **crashed** sandboxes to ensure filesystem consistency [sdk/rust/lib/snapshot/create.rs:66-73](). The `Snapshot::create()` function (exposed via SDK handles) drives the creation process by copying the upper layer and generating a manifest [sdk/rust/lib/snapshot/create.rs:25-46]().

**Snapshot Operation Mapping**
```mermaid
graph TD
    subgraph "User Space"
        CLI["msb snapshot create --from"]
        SDK["SandboxHandle.snapshot()"]
    end

    subgraph "Code Entity Space"
        S_Create["create::create_snapshot"]
        S_Build["create::build_artifact"]
        S_Verify["verify::compute_sparse_integrity"]
        S_Index["store::index_upsert"]
    end

    subgraph "Filesystem Space"
        Upper["upper.ext4"]
        JSON["snapshot.json"]
        Store["~/.microsandbox/snapshots/"]
    end

    CLI --> S_Create
    SDK --> S_Create
    S_Create --> S_Build
    S_Build --> S_Verify
    S_Build -- "atomic rename" --> Store
    S_Build --> JSON
    S_Build --> Upper
    S_Create --> S_Index
```
Sources: [sdk/rust/lib/snapshot/create.rs:25-151](), [sdk/rust/lib/snapshot/mod.rs:94-98](), [crates/image/lib/snapshot/manifest.rs:28-34]()

---

## Snapshot Manifest Format

The `Manifest` struct (aliased as `SnapshotDescriptor`) is the source of truth for a snapshot artifact [crates/image/lib/snapshot/manifest.rs:148-173]().

| Field | Description |
| :--- | :--- |
| **schema** | Version of the manifest format (currently `1`) [crates/image/lib/snapshot/manifest.rs:150-150](). |
| **image** | Pinned `manifest_digest` and the original OCI reference [crates/image/lib/snapshot/manifest.rs:81-87](). |
| **state** | Closed variant for `File` (disk) or `Checkpoint` (resumable) state [crates/image/lib/snapshot/manifest.rs:134-141](). |
| **upper** | Metadata for the `upper.ext4` file, including `size_bytes` and `integrity` [crates/image/lib/snapshot/manifest.rs:92-99](). |
| **integrity** | Content integrity hash, typically `msb-sparse-sha256-v1` [crates/image/lib/snapshot/manifest.rs:104-109](). |
| **parent** | Optional digest of the logical lineage parent for forking [crates/image/lib/snapshot/manifest.rs:159-159](). |

### Content Integrity
Microsandbox uses a specialized hashing algorithm, `msb-sparse-sha256-v1`, to verify snapshots [crates/image/lib/snapshot/manifest.rs:37-37](). This algorithm is "hole-perfect": it hashes data extents but synthesizes zeros for sparse holes, allowing O(data) verification of large, mostly-empty disks [sdk/rust/lib/snapshot/verify.rs:115-136]().

Sources: [crates/image/lib/snapshot/manifest.rs:37-173](), [sdk/rust/lib/snapshot/verify.rs:115-157]()

---

## Persistence Layer (Database)

Microsandbox uses **SQLite** as a local state store, managed via the **sea-orm** ORM. This layer provides fast indexing for sandboxes and snapshots.

### Database Architecture
- **Crate**: `crates/db` handles connection pooling and accessor logic.
- **Connection Strategy**: Splits connections into `DbReadConnection` (multi-connection, WAL mode) and `DbWriteConnection` (single-connection) [crates/db/lib/connection.rs:1-7]().
- **Write Serialization**: Routing all writes through a single-connection pool turns SQLite writer lock contention into an in-process queue, preventing `SQLITE_BUSY` errors [crates/db/lib/connection.rs:35-40]().
- **Retries**: The `DbWriteConnection::transaction` method automatically retries operations on `SQLITE_BUSY` using a `retry_on_busy` helper [crates/db/lib/connection.rs:119-133]().

**Database & Persistence Flow**
```mermaid
graph LR
    subgraph "Database Logic (crates/db)"
        Pool["DbPools"]
        Read["DbReadConnection (WAL)"]
        Write["DbWriteConnection (Single)"]
        Retry["retry_on_busy()"]
    end

    subgraph "Entities (crates/db/lib/entity/)"
        SB_E["sandbox::Entity"]
        SS_E["snapshot_index::Entity"]
    end

    subgraph "Storage"
        SQLite[("msb.db (SQLite)")]
        FS["~/.microsandbox/"]
    end

    Pool -- "manages" --> Read
    Pool -- "manages" --> Write
    Write -- "wraps" --> Retry
    SB_E -- "sea-orm" --> Write
    SS_E -- "sea-orm" --> Write
    Read -- "query" --> SQLite
    Write -- "execute" --> SQLite
    SQLite -- "stored in" --> FS
```
Sources: [crates/db/lib/connection.rs:32-45](), [crates/db/lib/pool.rs:29-32](), [sdk/rust/lib/snapshot/store.rs:109-115]()

---

## Archive Save & Load

Snapshots are made portable via `.tar.zst` bundles [sdk/rust/lib/snapshot/archive.rs:1-5]().

- **Save**: The `save_snapshot` function creates a tarball. It supports `with_parents` to include the full lineage and `with_image` to bundle OCI layers for offline use [sdk/rust/lib/snapshot/archive.rs:127-157]().
- **Sparse Preservation**: The archive format uses GNU sparse entries (type `S`). Only allocated extents are read and archived, ensuring the archive size scales with data written, not the logical disk size [sdk/rust/lib/snapshot/archive.rs:3-5]().
- **Load**: Restores artifacts into the local snapshot store. It re-establishes sparse holes using platform-specific APIs like `punch_hole_aligned` on APFS or `mark_sparse` on NTFS [sdk/rust/lib/snapshot/archive.rs:7-9]().

Sources: [sdk/rust/lib/snapshot/archive.rs:1-157]()

---

## Booting from a Snapshot

When a microVM is created using `--from-snapshot` (CLI) or `from_snapshot()` (SDK), the runtime performs the following:

1.  **Resolution**: `Snapshot::open()` resolves the artifact by name or path and validates the manifest [sdk/rust/lib/snapshot/mod.rs:100-112]().
2.  **Image Validation**: The runtime ensures the OCI image used by the sandbox matches the `manifest_digest` pinned in the snapshot [sdk/rust/lib/snapshot/create.rs:79-83]().
3.  **Layering**: The `upper.ext4` from the snapshot is used as the base writable layer. For a new sandbox instance, this file is typically copied to the sandbox's private directory to serve as its own mutable upper layer [sdk/rust/lib/snapshot/create.rs:88-96]().
4.  **Indexing**: On successful boot or creation, the snapshot is "opportunistically" indexed in the local database if it wasn't already known [sdk/rust/lib/snapshot/store.rs:92-103]().

Sources: [sdk/rust/lib/snapshot/mod.rs:100-112](), [sdk/rust/lib/snapshot/create.rs:79-96](), [sdk/rust/lib/snapshot/store.rs:92-103]()

---

# Page: SDK Reference

# SDK Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sdk/go/sandbox.mdx](docs/sdk/go/sandbox.mdx)
- [docs/sdk/overview.mdx](docs/sdk/overview.mdx)
- [docs/sdk/python/sandbox.mdx](docs/sdk/python/sandbox.mdx)
- [docs/sdk/rust/sandbox.mdx](docs/sdk/rust/sandbox.mdx)
- [docs/sdk/typescript/sandbox.mdx](docs/sdk/typescript/sandbox.mdx)
- [examples/python/README.md](examples/python/README.md)
- [examples/rust/README.md](examples/rust/README.md)
- [examples/typescript/README.md](examples/typescript/README.md)
- [examples/typescript/net-dns/main.ts](examples/typescript/net-dns/main.ts)
- [sdk/go/README.md](sdk/go/README.md)
- [sdk/go/internal/bundle/bundle.go](sdk/go/internal/bundle/bundle.go)
- [sdk/go/internal/bundle/bundle_path.go](sdk/go/internal/bundle/bundle_path.go)
- [sdk/go/setup_test.go](sdk/go/setup_test.go)
- [sdk/go/smoke_test.go](sdk/go/smoke_test.go)
- [sdk/go/volume_test.go](sdk/go/volume_test.go)
- [sdk/rust/README.md](sdk/rust/README.md)
- [sdk/rust/lib/backend/mod.rs](sdk/rust/lib/backend/mod.rs)
- [sdk/rust/lib/lib.rs](sdk/rust/lib/lib.rs)

</details>



The microsandbox SDKs provide a high-level, language-idiomatic interface for managing microVMs. Unlike traditional container runtimes, microsandbox uses an **embedded-runtime model**: there is no central daemon or server process. The SDK directly spawns and manages the microVM as a child process of your application [docs/sdk/overview.mdx:7-8]().

### SDK Architecture Overview

The SDK is built around a fluent `SandboxBuilder` pattern (or language-specific equivalent) that allows for precise configuration of the hardware, filesystem, and network before the VM boots [sdk/rust/lib/sandbox/builder.rs:26-30](). Once created, a `Sandbox` instance provides methods for execution, filesystem access, and lifecycle management [sdk/rust/lib/sandbox/mod.rs:3-6]().

#### SDK to Runtime Entity Mapping

The following diagram illustrates how SDK-level constructs map to the underlying runtime components and the guest agent (`agentd`).

"SDK to Runtime Entity Mapping"
```mermaid
graph TD
    subgraph "SDK_Space_[Host_Process]"
        A["SandboxBuilder"]
        B["Sandbox"]
        C["AgentClient"]
        D["SandboxFsOps"]
        E["ExecHandle"]
    end

    subgraph "Runtime_Space_[Child_Process]"
        F["msb_sandbox_process"]
        G["msb_krun_VMM"]
        H["Agent_Relay_Unix_Socket"]
    end

    subgraph "Guest_Space_[MicroVM]"
        I["agentd_PID_1"]
        J["virtio_console_serial"]
    end

    A -- "builds" --> B
    B -- "spawns" --> F
    F -- "initializes" --> G
    C -- "connects_to" --> H
    H -- "relays_to" --> J
    J -- "commands" --> I
    D -- "uses" --> C
    E -- "uses" --> C
```
Sources: [sdk/rust/lib/sandbox/builder.rs:26-30](), [sdk/rust/lib/sandbox/mod.rs:3-6](), [docs/sdk/overview.mdx:7-8]()

### Core Concepts

#### Embedded Runtime (No Daemon)
Microsandbox does not require a background service. When you call `Sandbox::create()`, the SDK resolves the `msb` binary and spawns a "sandbox process" that encapsulates the Virtual Machine Monitor (VMM). This ensures that sandboxes are strictly tied to the lifecycle of the parent application unless explicitly created in `Detached` mode [docs/sdk/overview.mdx:7-8](), [docs/sdk/python/sandbox.mdx:135-137]().

#### The Sandbox Builder Pattern
Configuration is typically handled via a fluent API or functional options. You can specify:
*   **Resources**: CPUs and Memory [sdk/rust/lib/sandbox/builder.rs:141-163]().
*   **Rootfs**: OCI images, local directories (bind), or disk images [docs/sdk/rust/sandbox.mdx:44-45]().
*   **Environment**: Working directory, shell, and environment variables [docs/sdk/go/sandbox.mdx:46-51]().

#### Guest Communication
Communication with the VM happens over a multiplexed serial channel. The SDK uses an `AgentClient` to send CBOR-encoded messages to the `agentd` process running inside the guest [sdk/rust/lib/lib.rs:25-28]().

### Supported Languages

| Language | Entry Point | Integration Type | Details |
| :--- | :--- | :--- | :--- |
| **Rust** | `Sandbox::builder()` | Native Crate | [Sandbox Lifecycle & Configuration](#3.1) |
| **TypeScript** | `Sandbox.builder()` | NAPI-RS Bindings | [TypeScript / Node.js SDK](#3.6) |
| **Python** | `Sandbox.create()` | PyO3 / Maturin | [Python SDK](#3.7) |
| **Go** | `CreateSandbox()` | CGo / FFI | [Go SDK](#3.8) |

#### SDK Code Entity Association
"SDK Code Entity Association"
```mermaid
classDiagram
    class SandboxBuilder {
        +image(image: String)
        +memory(mib: u32)
        +cpus(count: u8)
        +create() Sandbox
    }
    class Sandbox {
        +exec(cmd: String) ExecOutput
        +shell(cmd: String) ExecOutput
        +fs() SandboxFs
        +stop()
    }
    class SandboxHandle {
        +status() SandboxStatus
        +start()
        +remove()
    }
    SandboxBuilder --> Sandbox : "creates"
    Sandbox --> SandboxHandle : "provides handle via get()"
```
Sources: [docs/sdk/rust/sandbox.mdx:27-31](), [docs/sdk/python/sandbox.mdx:23-27](), [docs/sdk/typescript/sandbox.mdx:30-34]()

### Common Execution Workflow

"SDK Execution Sequence"
```mermaid
sequenceDiagram
    participant App as "Host Application"
    participant SDK as "Microsandbox SDK"
    participant AG as "agentd (Guest)"

    App->>SDK: Sandbox::create("name", image="alpine")
    Note over SDK: Spawns VMM Child Process
    SDK->>AG: Boot Linux Kernel + agentd
    AG-->>SDK: agent relay ready
    SDK-->>App: Sandbox Instance
    
    App->>SDK: sb.exec("echo hello")
    SDK->>AG: Send ExecRequest (CBOR) via AgentClient
    AG->>AG: fork() + execvp("echo")
    AG-->>SDK: ExecEvent (Stdout/Exited)
    SDK-->>App: ExecOutput / ExecHandle
```
Sources: [docs/sdk/overview.mdx:33-116](), [sdk/rust/lib/lib.rs:49-59]()

### SDK Feature Areas

*   **[Sandbox Lifecycle & Configuration](#3.1)**: Documents the `Sandbox` struct and `SandboxBuilder` fluent API for image sources, resource limits, and lifecycle methods like `stop`, `kill`, and `wait` [docs/sdk/rust/sandbox.mdx:1-13]().
*   **[Execution, Streaming, Sessions & Logs](#3.2)**: Documents `exec()`, `shell()`, and `attach()` for interactive sessions, along with `ExecHandle` and the `Logs` API [sdk/rust/lib/lib.rs:49-59]().
*   **[Filesystem API, Volumes & Patches](#3.3)**: Documents `SandboxFs` for host-guest file transfer, persistent `Volume` management, and pre-boot `Patch` operations [docs/sdk/go/sandbox.mdx:156-180]().
*   **[Networking API & Secret Injection](#3.4)**: Documents `NetworkPolicy`, port mapping, and the secure `SecretBuilder` system [docs/sdk/go/sandbox.mdx:207-234]().
*   **[Metrics, Events & Snapshots SDK](#3.5)**: Documents resource observability via `metrics()` and state capture via `Snapshot` handles [sdk/rust/lib/lib.rs:69-73]().
*   **[TypeScript / Node.js SDK](#3.6)**: Details on the Node.js package, NAPI-RS bindings, and platform-specific distributions [docs/sdk/typescript/sandbox.mdx:1-10]().
*   **[Python SDK](#3.7)**: Details on the Python `async` API, PyO3 bindings, and wheel distribution model [docs/sdk/python/sandbox.mdx:1-19]().
*   **[Go SDK](#3.8)**: Documents the Go SDK's functional options pattern and CGo FFI bridge [sdk/go/README.md:1-25]().

Sources: [sdk/rust/lib/lib.rs:1-75](), [docs/sdk/overview.mdx:1-128](), [sdk/go/README.md:1-58]()

---

# Page: Sandbox Lifecycle & Configuration

# Sandbox Lifecycle & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/lib/commands/inspect.rs](crates/cli/lib/commands/inspect.rs)
- [crates/cli/lib/commands/ps.rs](crates/cli/lib/commands/ps.rs)
- [crates/cli/lib/commands/run.rs](crates/cli/lib/commands/run.rs)
- [docs/docs.json](docs/docs.json)
- [docs/sandboxes/labels.mdx](docs/sandboxes/labels.mdx)
- [packages/microsandbox-types/rust/lib/cloud.rs](packages/microsandbox-types/rust/lib/cloud.rs)
- [packages/microsandbox-types/rust/lib/domain.rs](packages/microsandbox-types/rust/lib/domain.rs)
- [packages/microsandbox-types/rust/lib/lib.rs](packages/microsandbox-types/rust/lib/lib.rs)
- [packages/microsandbox-types/rust/lib/typescript.rs](packages/microsandbox-types/rust/lib/typescript.rs)
- [packages/microsandbox-types/typescript/src/cloud.ts](packages/microsandbox-types/typescript/src/cloud.ts)
- [sdk/rust/lib/backend/sandbox.rs](sdk/rust/lib/backend/sandbox.rs)
- [sdk/rust/lib/runtime/spawn.rs](sdk/rust/lib/runtime/spawn.rs)
- [sdk/rust/lib/sandbox/builder.rs](sdk/rust/lib/sandbox/builder.rs)
- [sdk/rust/lib/sandbox/config.rs](sdk/rust/lib/sandbox/config.rs)
- [sdk/rust/lib/sandbox/handle.rs](sdk/rust/lib/sandbox/handle.rs)
- [sdk/rust/lib/sandbox/mod.rs](sdk/rust/lib/sandbox/mod.rs)
- [sdk/rust/lib/sandbox/types.rs](sdk/rust/lib/sandbox/types.rs)

</details>



This page documents the `Sandbox` struct and the `SandboxBuilder` fluent API used to configure, create, and manage the lifecycle of microVMs. Microsandbox uses an embedded-runtime model where the VM runs as a child process of the application, requiring no external daemon.

## Sandbox Configuration & Builder

The `SandboxBuilder` provides a fluent interface for defining a `SandboxConfig` [sdk/rust/lib/sandbox/builder.rs:32-41](). This configuration covers resource limits, root filesystem sources, networking policies, and initialization scripts.

### Code Entity Mapping: Configuration to Runtime
The following diagram illustrates how the `SandboxBuilder` methods populate the `SandboxConfig` which is then consumed by the runtime to spawn the `msb sandbox` process.

"Configuration to Process Mapping"
```mermaid
graph TD
    subgraph "SandboxBuilder [sdk/rust/lib/sandbox/builder.rs]"
        SB_NEW["SandboxBuilder::new(name)"]
        SB_IMG["image(source)"]
        SB_RES["root_disk(size)"]
        SB_REG["RegistryConfigBuilder"]
        SB_CREATE["create()"]
    end

    subgraph "Internal Logic [sdk/rust/lib/sandbox/mod.rs]"
        SB_CREATE --> SPAWN_MODE["Check SpawnMode"]
        SPAWN_MODE --> PULL["Resolve OCI / Pull Image"]
        PULL --> SPAWN["spawn_sandbox()"]
    end

    subgraph "Runtime Layer [sdk/rust/lib/runtime/spawn.rs]"
        SPAWN --> MSB_BIN["msb sandbox (child process)"]
        MSB_BIN --> STARTUP["StartupInfo (JSON PID)"]
        MSB_BIN --> KRUN["msb_krun / libkrun"]
    end

    SB_NEW --> SB_IMG
    SB_IMG --> SB_RES
    SB_RES --> SB_REG
    SB_REG --> SB_CREATE
```
Sources: [sdk/rust/lib/sandbox/builder.rs:78-90](), [sdk/rust/lib/sandbox/builder.rs:115-127](), [sdk/rust/lib/sandbox/builder.rs:150-153](), [sdk/rust/lib/runtime/spawn.rs:1-6](), [sdk/rust/lib/runtime/spawn.rs:105-108]()

### Rootfs Sources
Microsandbox supports three primary methods for providing the guest root filesystem via the `image()` method [sdk/rust/lib/sandbox/builder.rs:117-127]():

| Source Type | `RootfsSource` Variant | Description |
| :--- | :--- | :--- |
| **OCI Image** | `Oci(OciRootfsSource)` | Pulls from registries (Docker Hub, GHCR). Supports `PullPolicy` (Always, IfMissing, Never) [sdk/rust/lib/sandbox/types.rs:137-137](). |
| **Bind Mount** | `Bind(PathBuf)` | Uses a local host directory directly as the root filesystem [sdk/rust/lib/sandbox/types.rs:137-137](). |
| **Disk Image** | `DiskImage` | Boots from `.qcow2`, `.raw`, or `.vmdk` via `virtio-blk`. Supports explicit `fstype` [sdk/rust/lib/sandbox/types.rs:137-137](). |

Sources: [sdk/rust/lib/sandbox/builder.rs:103-127](), [sdk/rust/lib/sandbox/types.rs:135-140](), [sdk/rust/lib/sandbox/config.rs:156-161]()

## Creation & Attachment Modes

Sandboxes are created with a specific `SpawnMode` [sdk/rust/lib/runtime/spawn.rs:176-183]():

1.  **Attached (`SpawnMode::Attached`)**: The parent process keeps the sandbox handle and agent bridge alive. If the parent dies, the sandbox is typically reaped.
2.  **Detached (`SpawnMode::Detached`)**: The sandbox survives after the creating process exits. This is used for CLI workflows like `msb run --detach` [crates/cli/lib/commands/run.rs:40-44]().

### Replacement Logic
The builder supports `replace_existing(true)`, which allows a new sandbox to take the name of an existing one [sdk/rust/lib/sandbox/config.rs:125-132](). If an existing sandbox is active, the runtime stops it and waits for exit before spawning the new microVM. The default timeout for this graceful replacement is 10 seconds [sdk/rust/lib/sandbox/config.rs:44-44]().

## Lifecycle Management Methods

Once a `Sandbox` instance is obtained, it provides methods to control the underlying VM process and guest agent.

"Sandbox Lifecycle State Machine"
```mermaid
stateDiagram-v2
    [*] --> Creating: Sandbox::builder().create()
    Creating --> Running: spawn_sandbox() success
    Running --> Stopping: stop() / kill()
    Running --> Draining: request_drain()
    Draining --> Stopping: all execs finished
    Stopping --> Stopped: process exit
    Stopped --> Running: SandboxHandle::start()
    Stopped --> [*]: SandboxHandle::remove()
```
Sources: [sdk/rust/lib/sandbox/mod.rs:3-6](), [sdk/rust/lib/sandbox/handle.rs:43-56](), [sdk/rust/lib/runtime/spawn.rs:1-6](), [sdk/rust/lib/backend/sandbox.rs:165-169]()

### Key Lifecycle Functions
*   **`stop()`**: Initiates a graceful shutdown. It first attempts to signal the guest agent. Default timeout is 10 seconds [sdk/rust/lib/sandbox/handle.rs:34-34]().
*   **`kill()`**: Forcefully terminates the sandbox process. Default observation timeout is 5 seconds [sdk/rust/lib/sandbox/handle.rs:37-37]().
*   **`wait()`**: Blocks until the sandbox process exits, returning the `ExitStatus` [sdk/rust/lib/sandbox/mod.rs:25-25]().
*   **`detach()`**: Releases the SDK's ownership of the process, allowing it to continue running in the background.
*   **`start()`**: Available on `SandboxHandle`, this boots a stopped sandbox using its persisted configuration [sdk/rust/lib/sandbox/handle.rs:50-51]().

Sources: [sdk/rust/lib/sandbox/handle.rs:31-38](), [sdk/rust/lib/sandbox/mod.rs:3-6](), [sdk/rust/lib/sandbox/handle.rs:113-115]()

## Sandbox Handle & Discovery

The `SandboxHandle` struct allows interacting with sandboxes by name without holding the original active `Sandbox` object [sdk/rust/lib/sandbox/handle.rs:43-56]().

*   **`Sandbox::get(name)`**: Retrieves a `SandboxHandle` for an existing sandbox by looking up its metadata in the local database [sdk/rust/lib/sandbox/handle.rs:149-149]().
*   **`Sandbox::list()`**: Returns a list of `SandboxHandle` objects for all known sandboxes [sdk/rust/lib/sandbox/mod.rs:157-161]().
*   **`status_snapshot()`**: Returns the `SandboxStatus` (Running, Stopped, etc.) as of the time the handle was retrieved [sdk/rust/lib/sandbox/handle.rs:157-162]().

Sources: [sdk/rust/lib/sandbox/handle.rs:52-56](), [sdk/rust/lib/sandbox/mod.rs:157-161](), [sdk/rust/lib/sandbox/handle.rs:157-162]()

## Configuration Policies & Labels

### Resource & Process Policies
*   **Resource Limits**: Set `vcpus` and `memory_mib` via `CloudSandboxResources` [packages/microsandbox-types/rust/lib/cloud.rs:95-110]().
*   **Labels**: Attach `key=value` metadata for organization and bulk operations [docs/sandboxes/labels.mdx:7-14](). Labels are used by fleet commands like `msb stop --label app=engine` [docs/sandboxes/labels.mdx:122-125]().
*   **Log Level**: Configure verbosity via `SandboxLogLevel` [packages/microsandbox-types/rust/lib/cloud.rs:205-234]().

### Modify API
The `modify()` API allows changing configuration on a live or stopped sandbox [docs/sandboxes/labels.mdx:62-64](). Changes are classified by their impact:
*   **Live**: Can be applied immediately (e.g., labels).
*   **Next-start**: Applied the next time the sandbox boots.
*   **Requires-restart**: Requires stopping and starting the VM to take effect [sdk/rust/lib/sandbox/mod.rs:122-128]().

Sources: [docs/sandboxes/labels.mdx:15-58](), [docs/sandboxes/labels.mdx:91-118](), [sdk/rust/lib/sandbox/mod.rs:122-128](), [packages/microsandbox-types/rust/lib/cloud.rs:49-92]()

---

# Page: Execution, Streaming, Sessions & Logs

# Execution, Streaming, Sessions & Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/lib/commands/logs.rs](crates/cli/lib/commands/logs.rs)
- [crates/utils/lib/log_text.rs](crates/utils/lib/log_text.rs)
- [docs/sdk/python/execution.mdx](docs/sdk/python/execution.mdx)
- [docs/sdk/typescript/execution.mdx](docs/sdk/typescript/execution.mdx)
- [sdk/node-ts/native/exec.rs](sdk/node-ts/native/exec.rs)
- [sdk/node-ts/native/sandbox.rs](sdk/node-ts/native/sandbox.rs)
- [sdk/node-ts/native/types.rs](sdk/node-ts/native/types.rs)
- [sdk/node-ts/src/exec.ts](sdk/node-ts/src/exec.ts)
- [sdk/node-ts/src/sandbox.ts](sdk/node-ts/src/sandbox.ts)
- [sdk/node-ts/tests/smoke.test.ts](sdk/node-ts/tests/smoke.test.ts)
- [sdk/node-ts/tests/unit/exec.test.ts](sdk/node-ts/tests/unit/exec.test.ts)
- [sdk/node-ts/tests/unit/native-contract.test.ts](sdk/node-ts/tests/unit/native-contract.test.ts)
- [sdk/python/integration/test_exec.py](sdk/python/integration/test_exec.py)
- [sdk/python/src/exec.rs](sdk/python/src/exec.rs)
- [sdk/python/src/sandbox.rs](sdk/python/src/sandbox.rs)
- [sdk/python/src/sandbox_handle.rs](sdk/python/src/sandbox_handle.rs)
- [sdk/rust/lib/logs/logger.rs](sdk/rust/lib/logs/logger.rs)
- [sdk/rust/lib/logs/mod.rs](sdk/rust/lib/logs/mod.rs)
- [sdk/rust/lib/logs/stream.rs](sdk/rust/lib/logs/stream.rs)
- [sdk/rust/lib/logs/watch.rs](sdk/rust/lib/logs/watch.rs)
- [sdk/rust/tests/log_registry_e2e.rs](sdk/rust/tests/log_registry_e2e.rs)

</details>



This page documents the execution model of microsandbox, covering how processes are spawned, managed, and attached to within a microVM, as well as the comprehensive logging system that captures all sandbox activity.

## Execution Overview

Execution in microsandbox is handled by the `AgentClient`, which communicates with the `agentd` binary running as PID 1 inside the guest MicroVM. Every execution request is assigned a unique correlation ID, allowing multiple concurrent processes to run within a single sandbox.

### Core Execution Methods

The `Sandbox` and `SandboxHandle` classes provide several high-level methods for running commands across the Rust, TypeScript, and Python SDKs.

| Method | Return Type | Description |
| :--- | :--- | :--- |
| `exec()` | `ExecOutput` | Runs a command and collects all output (stdout/stderr) into memory before returning [sdk/node-ts/native/exec.rs:24-29](). |
| `shell()` | `ExecOutput` | Runs a string via the sandbox's configured shell (default `/bin/sh`) [docs/sdk/typescript/execution.mdx:120-132](). |
| `exec_stream()` | `ExecHandle` | Starts a process and returns a handle to stream events (`Stdout`, `Stderr`, `Exited`) [sdk/node-ts/native/exec.rs:41-45](). |
| `exec_with()` | `ExecHandle` | Advanced execution method allowing per-call overrides for `cwd`, `env`, `timeout`, and `rlimits` [docs/sdk/typescript/execution.mdx:71-78](). |
| `attach()` | `i32` | Bridges the host terminal to a guest process via PTY (interactive mode) [docs/sdk/typescript/execution.mdx:152-156](). |

**Sources:** [sdk/node-ts/native/exec.rs:24-51](), [sdk/python/src/exec.rs:15-27](), [docs/sdk/python/execution.mdx:34-48]()

## Process Configuration & Limits

Per-command execution can be customized using an `ExecOptionsBuilder` (TS) or keyword arguments (Python). These settings apply only to the specific call and do not modify the sandbox's persistent configuration [docs/sdk/typescript/execution.mdx:80-93]().

### Resource Limits (rlimits)
Microsandbox supports setting POSIX resource limits for individual processes.
- **Implementation**: Limits are applied to the child process in the guest before the command is executed.
- **Configuration**: Includes limits for address space, core file size, CPU time, data segment size, file size, and number of open files [docs/sdk/python/execution.mdx:105-107]().

### Environment & Working Directory
Each `exec` call can provide specific environment variables and a working directory [docs/sdk/python/execution.mdx:81-92]().
- **User Resolution**: Processes can be run as specific guest users via the `user` parameter [docs/sdk/python/execution.mdx:85-87]().
- **Timeout**: The `timeout` parameter specifies the number of seconds before the host-side handle kills the process [docs/sdk/python/execution.mdx:93-95]().

**Sources:** [docs/sdk/python/execution.mdx:67-108](), [docs/sdk/typescript/execution.mdx:80-93]()

## Streaming & Event Handling

When using streaming execution, the SDK returns an `ExecHandle`. This handle acts as an async iterator or stream that yields events as they occur in the guest [sdk/node-ts/native/exec.rs:31-40]().

### ExecEvent Types
The `ExecEvent` object (or variant) includes:
- `started`: The guest agent successfully forked the process, providing the guest PID [sdk/node-ts/native/exec.rs:213-218]().
- `stdout`: Raw bytes or decoded text from the process stdout [sdk/node-ts/native/exec.rs:219-224]().
- `stderr`: Raw bytes or decoded text from the process stderr [sdk/node-ts/native/exec.rs:225-230]().
- `exited`: The process terminated, providing the exit code [sdk/node-ts/native/exec.rs:231-236]().

### Stdin Piping
If stdin is configured as a pipe, the `ExecHandle` provides an `ExecSink` to write data to the guest process's standard input [sdk/node-ts/native/exec.rs:48-51]().
- **Implementation**: The `write()` method on `ExecSink` sends bytes to the guest [sdk/node-ts/native/exec.rs:192-198]().
- **Closing**: The `close()` method sends an EOF to the guest process [sdk/node-ts/native/exec.rs:201-204]().

**Sources:** [sdk/node-ts/native/exec.rs:128-205](), [sdk/python/src/exec.rs:109-182](), [sdk/node-ts/tests/smoke.test.ts:77-121]()

## Logs API & Relay Tap

Microsandbox captures all sandbox output into an `exec.log` file using a host-side relay tap architecture [crates/cli/lib/commands/logs.rs:1-9]().

### Log Format (JSON Lines)
Logs are stored in a structured JSON Lines format (`exec.log`) to allow efficient parsing and filtering [crates/cli/lib/commands/logs.rs:147-168]().
- `t`: RFC 3339 timestamp [crates/cli/lib/commands/logs.rs:151-151]().
- `s`: Source tag (`stdout`, `stderr`, `output`, or `system`) [crates/cli/lib/commands/logs.rs:154-154]().
- `d`: Decoded body bytes (often base64 encoded in the file) [crates/cli/lib/commands/logs.rs:157-157]().
- `id`: Relay-monotonic session ID for correlating entries to specific `exec` calls [crates/cli/lib/commands/logs.rs:161-162]().

### Log Sources
The system aggregates logs from multiple files depending on the requested `LogSource` [sdk/rust/lib/logs/mod.rs:87-111]():
- `exec.log`: Primary capture for user processes (rotated up to 4 times) [sdk/rust/lib/logs/mod.rs:88-98]().
- `runtime.log`: Host-side runtime diagnostics [sdk/rust/lib/logs/mod.rs:99-104]().
- `kernel.log`: Guest kernel console output [sdk/rust/lib/logs/mod.rs:105-110]().

### Filtering & Follow
The `logs()` and `logStream()` methods support extensive filtering [sdk/node-ts/native/types.rs:117-131]():
- **Tail**: Return only the last N entries [sdk/node-ts/native/types.rs:119-119]().
- **Time Window**: Filter by `sinceMs` and `untilMs` [sdk/node-ts/native/types.rs:122-125]().
- **Follow Mode**: Keep the stream open and yield new entries as they are written to disk [sdk/node-ts/native/types.rs:160-160]().
- **Grep**: The CLI supports regex filtering of log bodies [crates/cli/lib/commands/logs.rs:77-78]().

**Sources:** [crates/cli/lib/commands/logs.rs:41-103](), [sdk/rust/lib/logs/mod.rs:1-68](), [sdk/node-ts/native/types.rs:88-161]()

## Architecture Diagrams

### Execution & Logging Data Flow
This diagram maps the SDK entities to the underlying logging and execution protocol.

```mermaid
graph TD
    subgraph "Host Process (SDK)"
        SB["Sandbox / SandboxHandle"]
        EH["ExecHandle / JsExecHandle"]
        AC["AgentClient (Protocol)"]
    end

    subgraph "Host Storage (Logs)"
        TAP["Relay Tap"]
        ELOG["exec.log (JSONL)"]
        RLOG["runtime.log"]
    end

    subgraph "Guest MicroVM"
        AD["agentd (PID 1)"]
        PROC["User Process"]
    end

    SB -->|exec/execStream| AC
    AC -->|ExecRequest| TAP
    TAP -->|Forward| AD
    AD -->|fork/exec| PROC
    PROC -->|stdout/stderr| AD
    AD -->|ExecEvent| TAP
    TAP -->|Write Entry| ELOG
    TAP -->|Yield Event| EH
    EH -->|Async Iterator| SB
```
**Sources:** [sdk/node-ts/native/exec.rs:128-145](), [crates/cli/lib/commands/logs.rs:1-9](), [sdk/rust/lib/logs/mod.rs:87-111]()

### Log Engine & Source Mapping
This diagram shows how the `LogEngine` aggregates different file formats into a unified `LogEntry` stream.

```mermaid
graph LR
    subgraph "Log Sources"
        F_EXEC["exec.log.N (JSONL)"]
        F_KERN["kernel.log (Text)"]
        F_RUNT["runtime.log (Text)"]
    end

    subgraph "LogEngine / Parser"
        P_JSONL["JsonlParser"]
        P_TEXT["TextParser"]
        COLL["Collector / Sorter"]
    end

    subgraph "SDK / CLI Output"
        ENTRY["LogEntry { t, s, d, id }"]
    end

    F_EXEC --> P_JSONL
    F_KERN --> P_TEXT
    F_RUNT --> P_TEXT
    P_JSONL --> COLL
    P_TEXT --> COLL
    COLL --> ENTRY
```
**Sources:** [sdk/rust/lib/logs/mod.rs:14-55](), [crates/cli/lib/commands/logs.rs:147-168](), [sdk/node-ts/native/types.rs:88-110]()

## Session Management

Every execution is a "session" that can be monitored independently.

- **Correlation IDs**: Every `ExecHandle` exposes an `id` property, which matches the `id` field in the log entries [sdk/node-ts/native/exec.rs:129-134]().
- **PTY Control**: Interactive sessions (TTY) support dynamic window resizing via the `resize(rows, cols)` method on the handle [sdk/node-ts/native/exec.rs:185-188]().
- **Signal Handling**: Processes can be sent POSIX signals (e.g., `SIGTERM`, `SIGKILL`) using `handle.signal(sig)` or `handle.kill()` [sdk/node-ts/native/exec.rs:173-182]().
- **Detached Execution**: Sandboxes can be started in `detached` mode, where the microVM stays alive even if the initiating script exits [sdk/python/src/sandbox.rs:227-237]().

**Sources:** [sdk/node-ts/native/exec.rs:128-189](), [sdk/python/src/exec.rs:109-182](), [sdk/python/src/sandbox.rs:216-240]()

---

# Page: Filesystem API, Volumes & Patches

# Filesystem API, Volumes & Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/lib/commands/copy.rs](crates/cli/lib/commands/copy.rs)
- [crates/cli/lib/commands/copy/host.rs](crates/cli/lib/commands/copy/host.rs)
- [crates/cli/lib/commands/copy/host_windows.rs](crates/cli/lib/commands/copy/host_windows.rs)
- [docs/getting-started/agents.mdx](docs/getting-started/agents.mdx)
- [docs/sandboxes/volumes.mdx](docs/sandboxes/volumes.mdx)
- [docs/sdk/go/filesystem.mdx](docs/sdk/go/filesystem.mdx)
- [docs/sdk/go/secrets.mdx](docs/sdk/go/secrets.mdx)
- [docs/sdk/python/filesystem.mdx](docs/sdk/python/filesystem.mdx)
- [docs/sdk/python/secrets.mdx](docs/sdk/python/secrets.mdx)
- [docs/sdk/python/volumes.mdx](docs/sdk/python/volumes.mdx)
- [docs/sdk/rust/secrets.mdx](docs/sdk/rust/secrets.mdx)
- [docs/sdk/typescript/secrets.mdx](docs/sdk/typescript/secrets.mdx)
- [sdk/python/src/volume.rs](sdk/python/src/volume.rs)
- [sdk/rust/lib/sandbox/attach.rs](sdk/rust/lib/sandbox/attach.rs)
- [sdk/rust/lib/sandbox/exec.rs](sdk/rust/lib/sandbox/exec.rs)
- [sdk/rust/lib/sandbox/fs.rs](sdk/rust/lib/sandbox/fs.rs)
- [sdk/rust/lib/sandbox/ssh.rs](sdk/rust/lib/sandbox/ssh.rs)

</details>



This page documents the filesystem capabilities of microsandbox, covering the high-level `SandboxFs` API for running sandboxes, persistent storage via `Volume` and `VolumeFs`, the pre-boot `Patch` mechanism, and the underlying `FsBackend` extensibility model.

## SandboxFs API

The `SandboxFs` API provides a high-level, async interface for interacting with the guest filesystem while the sandbox is running. It communicates with the `agentd` process inside the VM via the agent relay channel using `microsandbox-protocol` messages. Unlike volumes, which are mounted at boot, this API allows for ad-hoc file manipulation during the sandbox lifecycle.

### Key Functions
| Method | Description |
| :--- | :--- |
| `read_to_string(path)` | Reads a guest file into a UTF-8 string. [docs/sdk/go/filesystem.mdx:73-87]() |
| `write(path, data)` | Writes bytes or a string to a guest path, creating it if it doesn't exist. [docs/sdk/go/filesystem.mdx:111-142]() |
| `list(path)` | Returns a list of `FsEntry` objects containing path, kind, and metadata. [docs/sdk/go/filesystem.mdx:177-213]() |
| `read_stream(path)` | Returns an `FsReadStream` that yields data in chunks for large files. [docs/sdk/go/filesystem.mdx:49-50]() |
| `copy_from_host(src, dst)` | Streams a file from the host filesystem into the guest. [crates/cli/lib/commands/copy.rs:149-157]() |

### Streaming Data Flow
For large files, the API uses `FsReadStream` and `FsWriteSink` to avoid memory exhaustion. The default FFI buffer is 1 MiB; for larger files, the runtime transparently falls back to streaming. [docs/sdk/go/filesystem.mdx:49-50]() Data is transferred in chunks over the `AgentClient`.

Title: Filesystem Streaming Data Flow
```mermaid
sequenceDiagram
    participant SDK as "SandboxFs (SDK)"
    participant Relay as "AgentClient (Host)"
    participant Agent as "agentd (Guest PID 1)"
    participant FS as "Guest Filesystem"
    
    Note over SDK, Relay: FsRequest (op: Read/Write)
    SDK->>Relay: "read_stream('/app/data.bin')"
    Relay->>Agent: "Message { type: FsRequest, data: FsOp::Read }"
    loop "Until EOF"
        Agent->>FS: "read(chunk)"
        FS-->>Agent: "bytes"
        Agent->>Relay: "MessageType::FsResponse (FsData)"
        Relay-->>SDK: "FsReadStream.recv()"
    end
    Relay-->>SDK: "None (EOF)"
```

**Sources:** [docs/sdk/go/filesystem.mdx:6-213](), [crates/cli/lib/commands/copy.rs:1-157]()

---

## Volumes and Mounts

Microsandbox supports four primary mount types via `MountBuilder` and `Volume` entities. These provide direct filesystem access, which is significantly faster than the ad-hoc Filesystem API. [docs/sandboxes/volumes.mdx:7-9]()

### Mount Types
*   **Bind Mounts**: Maps a host directory or file directly into the guest. Changes are reflected on both sides. [docs/sandboxes/volumes.mdx:32-34]()
*   **Named Volumes**: Managed storage stored under `~/.microsandbox/volumes/`. They persist independently of sandboxes. [docs/sandboxes/volumes.mdx:96-98]()
*   **Tmpfs**: Memory-backed filesystems. [docs/sandboxes/volumes.mdx:30-30]()
*   **Disk Images**: Mounts host disk images (`.qcow2`, `.raw`, `.vmdk`) as block devices. [docs/sandboxes/volumes.mdx:29-29]()

### Volume Configuration
Mounts support standard Linux flags such as `readonly` (`ro`), `noexec`, `nosuid`, and `nodev`. [docs/sandboxes/volumes.mdx:11-16]() Named volumes can be directory-backed (via `virtio-fs`) or disk-backed (via `virtio-blk`). [docs/sandboxes/volumes.mdx:98-99]()

### Volume Management
`VolumeHandle` provides a lightweight handle for managing existing volumes, including listing and removal. [sdk/python/src/volume.rs:20-24]() In the SDKs, `Volume.builder()` is used to specify kind, size (for disks), and quotas. [sdk/python/src/volume.rs:33-78]()

**Sources:** [docs/sandboxes/volumes.mdx:7-103](), [sdk/python/src/volume.rs:13-100]()

---

## Rootfs Patches & Bootstrap Scripts

Patches modify the root filesystem *before* VM startup. This allows for configuration injection, such as writing credentials or setting up directory structures, without rebuilding OCI images.

### Supported Operations
The Patch system supports various pre-boot operations:
*   **Text**: Write string content to a path.
*   **Mkdir**: Create directory trees.
*   **Append**: Add data to existing files.
*   **CopyFile / CopyDir**: Transfer host content into the guest root.
*   **Symlink**: Create guest-side symbolic links.
*   **Remove**: Delete guest files or directories.

### Bootstrap Scripts
Sandboxes can execute scripts located in `/.msb/scripts/` during the boot process. These are typically applied as patches to ensure the environment is initialized before the main agent process starts.

**Sources:** [docs/sdk/rust/secrets.mdx:6-25](), [sdk/python/src/volume.rs:146-200]()

---

## Code Entity Space: Volume & Filesystem

This diagram maps SDK types to internal representations for volume management and filesystem access.

Title: Filesystem Code Entity Mapping
```mermaid
classDiagram
    class "Sandbox" as SB {
        +fs() "SandboxFs"
    }
    
    class "SandboxFs" as SFS {
        +read_to_string(path)
        +write(path, data)
        +read_stream(path) "FsReadStream"
    }

    class "Volume" as VOL {
        +builder(name) "VolumeBuilder"
        +create(config) "PyVolume"
        +get(name) "VolumeHandle"
    }

    class "VolumeHandle" as VH {
        +inner "microsandbox::volume::VolumeHandle"
        +remove()
    }

    class "MountConfig" as MC {
        +kind "MountKind"
        +readonly "bool"
        +noexec "bool"
    }

    SB ..> SFS : "provides"
    VOL ..> VH : "returns"
    MC <.. VOL : "factories (bind/named/tmpfs/disk)"
```

**Sources:** [sdk/python/src/volume.rs:13-100](), [docs/sdk/go/filesystem.mdx:13-29]()

---

## FsBackend & Host-Side Operations

The filesystem model allows for extensibility and host-side access to volume data.

### Host-side Volume Access
Named volumes are stored on the host, allowing the SDK to perform host-side I/O (via `VolumeFs`) without starting a MicroVM. This is useful for pre-populating data. [docs/sandboxes/volumes.mdx:96-98]()

### Race-Resistant Copying
The `msb copy` implementation uses race-resistant logic (e.g., `O_NOFOLLOW` and `openat` on Unix) to ensure that copying files out of a potentially compromised guest does not result in symlink attacks on the host. [crates/cli/lib/commands/copy/host.rs:53-66]()

Title: Secure Host Copy Data Flow
```mermaid
graph TD
    subgraph "Host OS"
        A["CopyRoot (Pinned Dir)"] -- "Safe Relative Open" --> B["PendingFile (Temp)"]
        B -- "Atomic Rename" --> C["Final Destination"]
    end
    subgraph "Guest VM"
        D["agentd"] -- "Stream Bytes" --> B
    end
    E["CLI / SDK"] -- "Initialize" --> A
```

**Sources:** [crates/cli/lib/commands/copy/host.rs:35-66](), [crates/cli/lib/commands/copy/host_windows.rs:81-95]()

---

# Page: Networking API & Secret Injection

# Networking API & Secret Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentd/lib/tls.rs](crates/agentd/lib/tls.rs)
- [crates/cli/lib/commands/modify.rs](crates/cli/lib/commands/modify.rs)
- [crates/network/lib/builder.rs](crates/network/lib/builder.rs)
- [crates/network/lib/config.rs](crates/network/lib/config.rs)
- [crates/network/lib/conn.rs](crates/network/lib/conn.rs)
- [crates/network/lib/dns/forwarder.rs](crates/network/lib/dns/forwarder.rs)
- [crates/network/lib/network.rs](crates/network/lib/network.rs)
- [crates/network/lib/policy/types.rs](crates/network/lib/policy/types.rs)
- [crates/network/lib/proxy.rs](crates/network/lib/proxy.rs)
- [crates/network/lib/secrets/config.rs](crates/network/lib/secrets/config.rs)
- [crates/network/lib/secrets/handler.rs](crates/network/lib/secrets/handler.rs)
- [crates/network/lib/tls/proxy.rs](crates/network/lib/tls/proxy.rs)
- [docs/networking/dns.mdx](docs/networking/dns.mdx)
- [docs/networking/overview.mdx](docs/networking/overview.mdx)
- [docs/networking/tls.mdx](docs/networking/tls.mdx)
- [docs/sdk/go/networking.mdx](docs/sdk/go/networking.mdx)
- [docs/sdk/python/networking.mdx](docs/sdk/python/networking.mdx)
- [docs/sdk/rust/networking.mdx](docs/sdk/rust/networking.mdx)
- [docs/sdk/typescript/networking.mdx](docs/sdk/typescript/networking.mdx)
- [sdk/node-ts/src/policy/factories.ts](sdk/node-ts/src/policy/factories.ts)
- [sdk/node-ts/tests/unit/policy.test.ts](sdk/node-ts/tests/unit/policy.test.ts)
- [sdk/python/microsandbox/types.py](sdk/python/microsandbox/types.py)
- [sdk/rust/lib/sandbox/modify.rs](sdk/rust/lib/sandbox/modify.rs)
- [sdk/rust/tests/domain_policy.rs](sdk/rust/tests/domain_policy.rs)
- [sdk/rust/tests/http_connect_secret.rs](sdk/rust/tests/http_connect_secret.rs)

</details>



This page documents the SDK-side networking configuration and the secret injection system. Microsandbox uses an in-process TCP/IP stack (based on `smoltcp`) to provide fine-grained control over sandbox connectivity, including policy enforcement, DNS interception, and transparent secret substitution.

## Networking Configuration

The networking behavior of a sandbox is defined via the `NetworkConfig` struct [crates/network/lib/config.rs:21-69](). Users typically configure this through the `SandboxBuilder` using the `.network()` method which utilizes a fluent `NetworkBuilder` [crates/network/lib/builder.rs:24-29]().

### Network Policy Presets
The `NetworkPolicy` struct defines high-level egress and ingress connectivity rules [crates/network/lib/policy/types.rs:42-60](). SDKs provide static presets for common configurations.

| Policy | Description |
| :--- | :--- |
| `none()` | Fully airgapped; no network interface is created. `exec` and `fs` still work via the relay channel. [docs/sdk/python/networking.mdx:52-67](), [docs/sdk/typescript/networking.mdx:113-119]() |
| `allow_all()` | Unrestricted network access, including private addresses and the host machine. [docs/sdk/python/networking.mdx:102-118](), [docs/sdk/typescript/networking.mdx:121-127]() |
| `from_profiles()` | Composable policy from `"public"`, `"private"`, and `"host"` profiles. [docs/sdk/python/networking.mdx:78-100](), [docs/sdk/typescript/networking.mdx:129-144]() |

**Sources:** [crates/network/lib/policy/types.rs:42-60](), [docs/sdk/python/networking.mdx:52-118](), [docs/sdk/typescript/networking.mdx:113-144]()

### Rule-Based Policies
For granular control, `NetworkPolicy` supports an ordered list of rules evaluated on a first-match-wins basis [crates/network/lib/policy/types.rs:3-21]().

*   **Direction**: `Egress`, `Ingress`, or `Any` [crates/network/lib/policy/types.rs:121-133]().
*   **Action**: `Allow` or `Deny` [crates/network/lib/policy/types.rs:83-89]().
*   **Protocol**: `Tcp`, `Udp`, `Icmpv4`, or `Icmpv6` [sdk/python/microsandbox/types.py:73-78]().
*   **Destination**: Can be a CIDR block, a single IP, a Domain, a Domain Suffix, or a `DestinationGroup` (e.g., `Loopback`, `Private`, `LinkLocal`, `Metadata`, `Multicast`, `Host`) [crates/network/lib/policy/types.rs:144-182]().

**Sources:** [crates/network/lib/policy/types.rs:1-182](), [docs/networking/overview.mdx:85-93]()

### Port Mapping
Microsandbox supports publishing guest ports to the host via the `PortPublisher`.
*   **TCP Ports**: Configured via `port(host_port, guest_port)` [docs/sdk/typescript/networking.mdx:24]().
*   **UDP Ports**: Configured via `port_udp(host_port, guest_port)`.

Mappings bind to `127.0.0.1` (LOCALHOST) on the host by default [docs/networking/overview.mdx:167-168](). Explicit binds are supported via bind address parameters [docs/networking/overview.mdx:203-205]().

**Sources:** [docs/networking/overview.mdx:165-206](), [docs/sdk/typescript/networking.mdx:21-26]()

### DNS Interception and Domain Blocking
The networking stack intercepts DNS queries on the host to enforce domain-level policies [docs/networking/dns.mdx:7-14]().
*   **Domain Blocking**: Deny rules for `Domain` or `DomainSuffix` are enforced at DNS resolution (returns `NXDOMAIN`), TLS SNI inspection, and TCP egress fallback [docs/networking/dns.mdx:30-38]().
*   **Rebinding Protection**: When enabled, the interceptor blocks DNS responses that resolve to unauthorized private/internal IPs [docs/networking/dns.mdx:28-29](), [crates/network/lib/dns/forwarder.rs:19-23]().
*   **Nameservers**: Upstream resolvers can be pinned via the `DNS` configuration [docs/networking/dns.mdx:99-111](). By default, the host's OS resolvers are used [docs/networking/dns.mdx:101-105]().

**Sources:** [docs/networking/dns.mdx:1-163](), [crates/network/lib/dns/forwarder.rs:1-155]()

---

## Secret Injection & Placeholder Substitution

Microsandbox provides a "Secrets That Never Enter the VM" feature. Credentials are replaced with random placeholders in the guest environment. The real values are only swapped in by the host-side TLS proxy during requests to authorized hosts [crates/network/lib/secrets/handler.rs:1-4]().

### Data Flow: Secret Substitution
The following diagram illustrates how a secret is handled from the SDK configuration to a network request.

Title: Secret Substitution Data Flow
```mermaid
graph TD
    subgraph "Host_Space_(SDK/Runtime)"
        [SecretBuilder] --> |"Configures"| [SecretEntry]
        [SecretEntry] --> |"Stored_in"| [SecretsConfig]
        [SecretsConfig] --> |"Injected_into"| [SecretsHandler]
    end

    subgraph "Guest_Space_(MicroVM)"
        [agentd] --> |"Sets_Env"| [Placeholder_Env_Var]
        [App_Process] --> |"Reads"| [Placeholder_Env_Var]
        [App_Process] --> |"Sends_Request_with_Placeholder"| [Guest_Kernel]
    end

    [Guest_Kernel] --> |"Virtio-Net"| [smoltcp_stack]
    [smoltcp_stack] --> |"TlsProxy"| [SecretsHandler]
    [SecretsHandler] --> |"Match_Host_&_Placeholder"| [Real_Secret_Swap]
    [Real_Secret_Swap] --> |"Outgoing_HTTPS"| [Internet_API]
```
**Sources:** [crates/network/lib/secrets/handler.rs:1-111](), [crates/network/lib/secrets/config.rs:15-17](), [crates/network/lib/tls/proxy.rs:23-26]()

### Secret Configuration
Secrets are defined via `SecretBuilder` [sdk/rust/lib/sandbox/modify.rs:70-71](). A configuration includes:
1.  **env**: The environment variable name [sdk/rust/lib/sandbox/modify.rs:178-181]().
2.  **value**: The actual sensitive string.
3.  **placeholder**: Custom placeholder; defaults to `$MSB_<ENV_VAR>`.
4.  **allow_host**: Authorized host patterns for substitution [sdk/rust/lib/sandbox/modify.rs:73-74]().

### TLS Interception
To perform substitution within HTTPS traffic, the stack performs transparent TLS MitM using a `TlsProxy` task [crates/network/lib/tls/proxy.rs:1-6]().
*   **SNI Extraction**: The proxy buffers initial data to extract the Server Name Indication (SNI) from the `ClientHello` [crates/network/lib/tls/proxy.rs:116-122]().
*   **Intercept vs Bypass**: Based on `TlsState`, the proxy decides whether to intercept (MitM) or bypass (plain TCP splice) [crates/network/lib/tls/proxy.rs:159-187]().

**Sources:** [crates/network/lib/tls/proxy.rs:1-188](), [crates/network/lib/secrets/handler.rs:68-111]()

---

## Code Entity Map: Networking Entities

This diagram maps logical networking concepts to the specific structs and builders used in the SDKs and Core.

Title: Networking Entity Relationship
```mermaid
classDiagram
    class NetworkConfig {
        +default_egress: Action
        +default_ingress: Action
        +rules: Vec~Rule~
        +dns: DnsConfig
    }
    class NetworkPolicy {
        +default_egress: Action
        +default_ingress: Action
        +rules: Vec~Rule~
    }
    class SecretsHandler {
        +eligible_for_substitution: Vec~EligibleSecret~
        +http_state: HttpState
        +substitute(data)
    }
    class DnsForwarder {
        +gateway_ips: HashSet~IpAddr~
        +network_policy: NetworkPolicy
        +forward(query)
    }
    class TlsProxyContext {
        +guest_dst: SocketAddr
        +tls_state: TlsState
        +network_policy: NetworkPolicy
    }

    TlsProxyContext --> NetworkPolicy : "evaluates"
    TlsProxyContext --> SecretsHandler : "utilizes"
    DnsForwarder --> NetworkPolicy : "consults"
    NetworkConfig --> NetworkPolicy : "contains"
```
**Sources:** [crates/network/lib/policy/types.rs:42-60](), [crates/network/lib/tls/proxy.rs:41-54](), [crates/network/lib/dns/forwarder.rs:84-109](), [crates/network/lib/secrets/handler.rs:72-111]()

## Implementation Details

### DNS-to-IP Binding
The stack maintains a cache of observed DNS answers in `SharedState`. A connection matches a domain-based policy rule if its destination IP was returned as an answer to a DNS query for that domain [crates/network/lib/dns/forwarder.rs:99-104]().

### Secret Violation Policy
The `ViolationAction` defines behavior when a secret placeholder is sent to an unauthorized host [sdk/python/microsandbox/types.py:98-102]():
*   **BLOCK**: Silently drop the request.
*   **BLOCK_AND_LOG**: Drop the request and emit a host-side warning.
*   **BLOCK_AND_TERMINATE**: Drop the request and shut down the sandbox.
*   **PASSTHROUGH**: Allow the placeholder to be sent as-is [sdk/python/microsandbox/types.py:102]().

**Sources:** [sdk/python/microsandbox/types.py:98-136](), [crates/network/lib/secrets/handler.rs:15-17]()

---

# Page: Metrics, Events & Snapshots SDK

# Metrics, Events & Snapshots SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sdk/go/snapshots.mdx](docs/sdk/go/snapshots.mdx)
- [docs/sdk/python/snapshots.mdx](docs/sdk/python/snapshots.mdx)
- [sdk/go/examples/snapshot-fork/main.go](sdk/go/examples/snapshot-fork/main.go)
- [sdk/go/integration/snapshot_test.go](sdk/go/integration/snapshot_test.go)
- [sdk/go/snapshot.go](sdk/go/snapshot.go)
- [sdk/rust/lib/error.rs](sdk/rust/lib/error.rs)
- [sdk/rust/lib/sandbox/metrics.rs](sdk/rust/lib/sandbox/metrics.rs)
- [sdk/rust/lib/snapshot/archive.rs](sdk/rust/lib/snapshot/archive.rs)
- [sdk/rust/lib/snapshot/create.rs](sdk/rust/lib/snapshot/create.rs)
- [sdk/rust/lib/snapshot/mod.rs](sdk/rust/lib/snapshot/mod.rs)
- [sdk/rust/lib/snapshot/verify.rs](sdk/rust/lib/snapshot/verify.rs)
- [sdk/rust/tests/snapshot_artifact.rs](sdk/rust/tests/snapshot_artifact.rs)

</details>



This section documents the microsandbox APIs for observability, bidirectional communication, and state persistence. These SDK components allow developers to monitor resource utilization, exchange structured data with guest processes, and capture the writable state of a sandbox for later reuse or distribution.

## Metrics API

The Metrics API provides resource utilization data for running sandboxes. The architecture uses a **POSIX shared-memory registry** for sub-millisecond, lock-free metrics access, allowing the SDK to read live performance data without overhead to the guest [sdk/rust/lib/sandbox/metrics.rs:1-6]().

### Implementation Details
The metrics subsystem is built around a shared-memory region where every running sandbox owns a fixed slot [sdk/rust/lib/sandbox/metrics.rs:137-145](). 
1. **Sampling**: The `run_metrics_sampler` background worker in the runtime layer samples the sandbox at a configurable interval.
2. **Writing**: Samples (CPU, memory, disk/net IO) are written into the shared-memory slot using a seqlock pattern to prevent torn reads.
3. **Reading**: The SDK reads these slots directly. Because the registry outlives individual processes, it can preserve the "terminal sample" of a sandbox after it exits, reported as `SandboxMetricsState::Exited` [sdk/rust/lib/sandbox/metrics.rs:70-73]().

On the host, CPU usage is derived by calculating the delta of cumulative vCPU execution time (`vcpu_time_ns`) over the wall-clock sampling window [sdk/rust/lib/sandbox/metrics.rs:30-33]().

### Data Flow: Shared-Memory Metrics
The following diagram illustrates the flow from the VMM to the shared-memory registry and finally to the SDK.

**Metrics Collection and Query Flow**
```mermaid
graph TD
    subgraph "Host Runtime (msb_krun process)"
        A["VMM Counters (CPU/IO)"]
        B["NetworkMetrics Trait"]
        C["run_metrics_sampler"]
        D["MetricsSlotWriter"]
    end

    subgraph "Shared Memory (POSIX SHM)"
        E["Registry Header"]
        F["Slot 1 (Sandbox A)"]
        G["Slot 2 (Sandbox B)"]
    end

    subgraph "SDK / CLI Space"
        H["Sandbox.metrics()"]
        I["msb metrics (CLI)"]
        J["SandboxMetricsReport"]
    end

    A -- "paired_snapshot()" --> C
    B -- "rx/tx_bytes" --> C
    C -- "write_sample()" --> D
    D -- "Atomic/Seqlock Write" --> F
    F -- "LiveMetric read" --> H
    G -- "LiveMetric read" --> I
    H -- "Join with DB Config" --> J
    I -- "Join with DB Config" --> J
```
Sources: [sdk/rust/lib/sandbox/metrics.rs:81-94](), [sdk/rust/lib/sandbox/metrics.rs:137-145]()

### Key Types and Functions
| Entity | Type | Description |
|:---|:---|:---|
| `SandboxMetrics` | `struct` | Resource sample including `cpu_percent`, `memory_bytes`, `net_rx_bytes`, and `upper_used_bytes` [sdk/rust/lib/sandbox/metrics.rs:28-60](). |
| `SandboxMetricsReport` | `struct` | Metrics joined with catalog data (e.g., `cpus` limit) and a `SandboxMetricsState` (`Running`, `Stalled`, `Exited`) [sdk/rust/lib/sandbox/metrics.rs:81-95](). |
| `metrics()` | `method` | Fetches the latest point-in-time snapshot for a `Sandbox` [sdk/rust/lib/sandbox/metrics.rs:108-113](). |
| `metrics_stream()` | `method` | Returns a `MetricsStream` yielding samples at a specified `Duration` [sdk/rust/lib/sandbox/metrics.rs:117-127](). |

Sources: [sdk/rust/lib/sandbox/metrics.rs:28-127]()

---

## Events API (Coming Soon)

The Events API enables structured, bidirectional communication between the host SDK and guest processes.

- **Guest-side**: Processes interact with the agent via a JSON protocol over the Unix socket at `/run/agent.sock`.
- **Host-side**: The SDK provides `emit()` to send events and `on_event()` to subscribe to guest-emitted data via an `EventData` type.
- **Subscription**: Users receive a `Subscription` handle to manage the lifecycle of event listeners.

---

## Snapshot SDK

Snapshots capture the writable state of an OCI-based sandbox (specifically the `upper.ext4` layer) as a portable, content-addressed artifact [sdk/rust/lib/snapshot/mod.rs:1-12]().

### Snapshot Manifest and Format
A snapshot is a directory containing:
- **`upper.ext4`**: The captured writable layer. This is a sparse file to minimize disk usage [sdk/rust/lib/snapshot/archive.rs:3-5]().
- **`snapshot.json`**: The `Manifest` containing the image reference, parent digest, and state metadata [sdk/rust/lib/snapshot/create.rs:7-10]().
- **Integrity**: Every snapshot includes a `SPARSE_SHA256_V1` digest of the `upper.ext4` content, allowing verification of the captured state [sdk/rust/lib/snapshot/verify.rs:8-10]().

### Snapshot Lifecycle
This diagram maps the SDK methods to the underlying storage and builder operations.

**Snapshot Lifecycle**
```mermaid
graph LR
    subgraph "SandboxHandle"
        A["snapshot()"]
    end

    subgraph "Snapshot Logic"
        B["SnapshotBuilder"]
        C["microsandbox_utils::copy::fast_copy"]
        D["Manifest (snapshot.json)"]
    end

    subgraph "Storage"
        E["~/.microsandbox/snapshots/"]
        F[("SQLite: snapshot_index")]
    end

    subgraph "SandboxBuilder"
        G["from_snapshot()"]
    end

    A -- "SnapshotConfig" --> B
    B -- "sparse copy" --> C
    B -- "upsert" --> D
    C --> E
    D --> F
    E -- "rootfs resolution" --> G
```
Sources: [sdk/rust/lib/snapshot/mod.rs:31-56](), [sdk/rust/lib/snapshot/create.rs:25-46](), [sdk/rust/lib/snapshot/create.rs:163-171]()

### API Reference

#### Snapshot Creation
- `Snapshot::create(config)`: Creates a snapshot artifact from a stopped sandbox. It performs an atomic staging and promotion of the directory [sdk/rust/lib/snapshot/create.rs:25-151]().
- `Snapshot::builder(name)`: Fluent API to configure `from_sandbox`, `dest_dir`, and `labels` [sdk/rust/lib/snapshot/mod.rs:75-85]().

#### Snapshot Management
- `Snapshot::list()`: Returns `SnapshotHandle` objects from the local DB index [sdk/rust/lib/snapshot/mod.rs:160-164]().
- `Snapshot::open(path_or_name)`: Loads a snapshot's metadata from disk [sdk/rust/lib/snapshot/mod.rs:108-112]().
- `Snapshot::remove(path_or_name, force)`: Deletes the artifact directory and index row [sdk/rust/lib/snapshot/mod.rs:179-183]().
- `Snapshot.verify()`: Recomputes the sparse integrity hash to detect data corruption [sdk/rust/lib/snapshot/verify.rs:48-85]().

#### Archive Operations (Save/Load)
The SDK supports portable bundles using `.tar.zst` format with hole-perfect sparse file preservation [sdk/rust/lib/snapshot/archive.rs:1-9]().
- `Snapshot.save(name, out, opts)`: Bundles a snapshot, optionally including its parent chain and OCI image artifacts for offline use [sdk/rust/lib/snapshot/archive.rs:127-157]().
- `Snapshot.load(archive, dest_dir)`: Unpacks an archive, restoring sparse files using platform-specific APIs like `punch_hole` to preserve unallocated space [sdk/rust/lib/snapshot/archive.rs:7-9]().

#### Booting from Snapshots
New sandboxes are initialized from a snapshot using the `from_snapshot` builder option. This mounts the snapshot's `upper.ext4` as a lower layer in the new sandbox's OverlayFS stack [sdk/go/integration/snapshot_test.go:99-102](), [sdk/go/examples/snapshot-fork/main.go:85-87]().

Sources: [sdk/rust/lib/snapshot/mod.rs:1-183](), [sdk/rust/lib/snapshot/archive.rs:1-53](), [sdk/rust/lib/snapshot/verify.rs:48-85](), [sdk/go/snapshot.go:16-29]()

---

# Page: TypeScript / Node.js SDK

# TypeScript / Node.js SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/typescript/fs-read-stream/package.json](examples/typescript/fs-read-stream/package.json)
- [packages/agent-client/typescript/package-lock.json](packages/agent-client/typescript/package-lock.json)
- [packages/agent-client/typescript/package.json](packages/agent-client/typescript/package.json)
- [packages/microsandbox-types/typescript/package-lock.json](packages/microsandbox-types/typescript/package-lock.json)
- [packages/microsandbox-types/typescript/package.json](packages/microsandbox-types/typescript/package.json)
- [sdk/node-ts/native/index.d.ts](sdk/node-ts/native/index.d.ts)
- [sdk/node-ts/npm/win32-arm64-msvc/package.json](sdk/node-ts/npm/win32-arm64-msvc/package.json)
- [sdk/node-ts/npm/win32-x64-msvc/package.json](sdk/node-ts/npm/win32-x64-msvc/package.json)
- [sdk/node-ts/package-lock.json](sdk/node-ts/package-lock.json)
- [sdk/node-ts/src/index.ts](sdk/node-ts/src/index.ts)
- [sdk/node-ts/src/internal/napi.ts](sdk/node-ts/src/internal/napi.ts)
- [sdk/python/microsandbox/__init__.py](sdk/python/microsandbox/__init__.py)
- [sdk/python/microsandbox/_microsandbox.pyi](sdk/python/microsandbox/_microsandbox.pyi)

</details>



The Microsandbox TypeScript SDK (`microsandbox`) provides a high-performance, type-safe interface for managing microVMs directly from Node.js. Unlike many cloud-based sandbox solutions, this SDK utilizes a native binding layer (**NAPI-RS**) to embed the microsandbox runtime directly into the Node.js process, eliminating the need for a background daemon.

## Architecture and Native Bindings

The SDK is structured as a hybrid package. The core logic and microVM management are implemented in Rust for performance and security, then exposed to JavaScript via NAPI-RS. The native implementation is loaded via `require("../../native/index.cjs")` in the internal NAPI bridge [sdk/node-ts/src/internal/napi.ts:12-14]().

### Platform-Specific Distribution
To support multiple operating systems and architectures without requiring a local Rust toolchain, the SDK is distributed as a set of platform-specific binary packages. The main `microsandbox` package defines these as `optionalDependencies` [sdk/node-ts/package-lock.json:24-30]().

| Package Name | OS | Architecture | Toolchain |
| :--- | :--- | :--- | :--- |
| `@superradcompany/microsandbox-darwin-arm64` | macOS | arm64 | Apple Silicon |
| `@superradcompany/microsandbox-linux-x64-gnu` | Linux | x64 | glibc |
| `@superradcompany/microsandbox-linux-arm64-gnu` | Linux | arm64 | glibc |
| `@superradcompany/microsandbox-win32-x64-msvc` | Windows | x64 | MSVC |
| `@superradcompany/microsandbox-win32-arm64-msvc` | Windows | arm64 | MSVC |

Sources: [sdk/node-ts/package-lock.json:24-30](), [sdk/node-ts/npm/win32-x64-msvc/package.json:1-17](), [sdk/node-ts/npm/win32-arm64-msvc/package.json:1-17]()

### Installation and Binary Resolution
The SDK includes internal logic to resolve the location of the `msb` binary. It uses the `msbPath()` helper to locate the bundled runtime and passes it to the native layer via `native.setRuntimeMsbPath` [sdk/node-ts/src/internal/napi.ts:1-16](). On Windows, these packages bundle `msb.exe` and `libkrunfw.dll` [sdk/node-ts/npm/win32-x64-msvc/package.json:8-12]().

**Native Package Structure**
```mermaid
graph TD
    subgraph "npm_Registry"
        A["microsandbox_Main"]
        B["@superradcompany/microsandbox-darwin-arm64"]
        C["@superradcompany/microsandbox-win32-x64-msvc"]
        D["@superradcompany/microsandbox-linux-arm64-gnu"]
    end

    subgraph "Local_Installation"
        E["node_modules/microsandbox"]
        F["native/index.cjs_NAPI_Bridge"]
        G["bin/microsandbox.cjs"]
        H["Platform_.node_Binary"]
        I["lib/libkrunfw.dll_or_.so"]
    end

    A -- "optionalDependencies" --> B
    A -- "optionalDependencies" --> C
    A -- "optionalDependencies" --> D
    E -- "internal/napi.ts" --> F
    F -- "require()" --> H
    H -- "linkage" --> I
    G -- "bin entry" --> E
```
Sources: [sdk/node-ts/package-lock.json:24-30](), [sdk/node-ts/src/internal/napi.ts:1-18](), [sdk/node-ts/npm/win32-x64-msvc/package.json:8-12]()

## Core API Reference

### Sandbox Lifecycle
The primary entry point is the `Sandbox` class. Sandboxes are created using a fluent `SandboxBuilder` which provides a type-safe configuration interface [sdk/node-ts/src/index.ts:30-36]().

#### Sandbox.builder(name)
The `NapiSandboxBuilder` allows fine-grained control over the microVM environment [sdk/node-ts/src/internal/napi.ts:155-175]():
- **`image(s)`**: Sets the OCI image reference or host path [sdk/node-ts/src/internal/napi.ts:156-156]().
- **`fromSnapshot(pathOrName)`**: Boot from a snapshot artifact [sdk/node-ts/src/internal/napi.ts:157-157]().
- **`cpus(n)` / `memory(mib)`**: Resource limits for the VM [sdk/node-ts/src/internal/napi.ts:164-167]().
- **`rootDisk(sizeMiB)`**: Configures a managed root disk [sdk/node-ts/src/internal/napi.ts:161-163]().
- **`replace(enabled)`**: Automatically stops and removes any existing sandbox with the same name before creation [sdk/node-ts/src/internal/napi.ts:182-182]().

### Networking and Security
The SDK provides complex builders for network security, mirroring the Rust logic.

- **`NetworkBuilder`**: Configures the overall network stack and policies [sdk/node-ts/src/internal/napi.ts:55-55]().
- **`DnsBuilder`**: Configures DNS interception and **DNS rebinding protection** [sdk/node-ts/native/index.d.ts:81-95]().
- **`SecretBuilder`**: Facilitates secret injection where sensitive values are replaced by placeholders. The host-side proxy performs substitution during network requests [sdk/node-ts/src/internal/napi.ts:53-53]().

### Filesystem and Volumes
The `MountBuilder` defines how the host filesystem or named volumes interact with the guest [sdk/node-ts/src/internal/napi.ts:62-62]().

| Feature | Description |
| :--- | :--- |
| **Named Volumes** | Managed persistent storage that outlives the sandbox [sdk/node-ts/src/internal/napi.ts:44-45](). |
| **VolumeFs** | Host-side access to volume contents [sdk/node-ts/src/index.ts:91-95](). |
| **SandboxFsOps** | Provides a programmatic API (`read`, `write`, `list`) [sdk/node-ts/src/index.ts:74-74](). |

### Execution and Output
Running commands within the sandbox returns an `ExecOutput` object or an `ExecHandle` for streaming I/O.

- **`ExecOutput`**: Provides `stdout()`, `stderr()`, `success`, and `code` status [sdk/node-ts/native/index.d.ts:171-186]().
- **`ExecHandle`**: An async-friendly handle that provides a `recv()` method for `ExecEvent` objects and allows taking the `stdin` stream via `ExecSink` [sdk/node-ts/native/index.d.ts:110-128]().

## Data Flow: Native Integration
The following diagram illustrates how a call in TypeScript traverses the NAPI-RS layer into the Rust runtime.

```mermaid
sequenceDiagram
    participant TS as "TypeScript_App"
    participant NAPI as "internal/napi.ts_Bridge"
    participant Rust_N as "NAPI_RS_Bindings"
    participant Core as "microsandbox_Rust_Runtime"

    TS->>NAPI: Sandbox.create(name, opts)
    NAPI->>Rust_N: SandboxBuilder::create()
    Note over Rust_N: Translates JS options to Rust structs
    Rust_N->>Core: runtime::Sandbox::create()
    Core-->>Rust_N: SandboxHandle
    Rust_N-->>NAPI: NapiSandbox Instance
    NAPI-->>TS: TS Sandbox Object

    TS->>NAPI: sb.exec("ls")
    NAPI->>Rust_N: Sandbox::exec("ls")
    Rust_N->>Core: AgentClient::request(ExecRequest)
    Core-->>Rust_N: ExecOutput
    Rust_N-->>NAPI: ExecOutput Class
    NAPI-->>TS: { stdout(), success }
```
Sources: [sdk/node-ts/src/internal/napi.ts:18-86](), [sdk/node-ts/native/index.d.ts:110-128](), [sdk/node-ts/src/index.ts:179-185]()

## Compatibility and Environments
The SDK is designed for modern Node.js environments and supports CommonJS compatibility via a dedicated bridge [sdk/node-ts/package-lock.json:12-13]().

- **Node.js**: Requires version 22+ (or 20.19+ for specific builds) [sdk/node-ts/package-lock.json:21-23]().
- **Bun**: Supported via the same NAPI-RS binary layer.
- **CommonJS**: Supported via `require('microsandbox')` which points to `bin/microsandbox.cjs` [sdk/node-ts/package-lock.json:12-13]().

Sources:
- [sdk/node-ts/package-lock.json:1-31]()
- [sdk/node-ts/native/index.d.ts:1-186]()
- [sdk/node-ts/src/internal/napi.ts:1-117]()
- [sdk/node-ts/src/index.ts:1-225]()
- [sdk/node-ts/npm/win32-x64-msvc/package.json:1-17]()
- [sdk/node-ts/npm/win32-arm64-msvc/package.json:1-17]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/lib/commands/logs.rs](crates/cli/lib/commands/logs.rs)
- [crates/utils/lib/log_text.rs](crates/utils/lib/log_text.rs)
- [sdk/go/errors.go](sdk/go/errors.go)
- [sdk/go/integration/metrics_test.go](sdk/go/integration/metrics_test.go)
- [sdk/node-ts/README.md](sdk/node-ts/README.md)
- [sdk/node-ts/bin/microsandbox.cjs](sdk/node-ts/bin/microsandbox.cjs)
- [sdk/node-ts/native/error.rs](sdk/node-ts/native/error.rs)
- [sdk/node-ts/native/sandbox.rs](sdk/node-ts/native/sandbox.rs)
- [sdk/node-ts/native/types.rs](sdk/node-ts/native/types.rs)
- [sdk/node-ts/src/sandbox.ts](sdk/node-ts/src/sandbox.ts)
- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/microsandbox/errors.py](sdk/python/microsandbox/errors.py)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/src/error.rs](sdk/python/src/error.rs)
- [sdk/python/src/sandbox.rs](sdk/python/src/sandbox.rs)
- [sdk/python/src/sandbox_handle.rs](sdk/python/src/sandbox_handle.rs)
- [sdk/python/uv.lock](sdk/python/uv.lock)

</details>



The `microsandbox` Python SDK provides high-performance, asynchronous bindings to the microsandbox Rust runtime. It enables the creation and management of hardware-isolated microVMs directly from Python applications, targeting AI agents and untrusted code execution. The SDK is built using **PyO3** and **maturin** to provide a native, type-safe interface with sub-100ms boot times [sdk/python/pyproject.toml:1-3]().

## Distribution & Installation

The SDK is distributed as platform-specific Python wheels (manylinux/macosx) that bundle the necessary native assets:
*   `msb`: The core microsandbox CLI/runtime binary [sdk/python/pyproject.toml:30-31]().
*   `libkrunfw`: The guest kernel and firmware library [sdk/python/README.md:39]().

The `microsandbox` package includes the `install()` and `is_installed()` setup helpers to manage the local environment and verify the presence of bundled assets.

### Path Resolution
At runtime, the SDK automatically detects the bundled binaries. The `maturin` configuration ensures that bundled assets in `microsandbox/_bundled/` are included in the wheel [sdk/python/pyproject.toml:51-57](). To override the resolved `msb` binary (e.g., for local development), the SDK honors the `MSB_PATH` environment variable [sdk/python/README.md:39](). The SDK also provides `set_libkrunfw_path()` to manually specify the location of the firmware library [sdk/python/README.md:39]().

## Core API: Sandbox Lifecycle

The primary entry point is the `Sandbox` class [sdk/python/src/sandbox.rs:25-28](), which provides an `async` API for microVM management.

### Creation and Configuration
Sandboxes are created via the asynchronous `Sandbox.create()` static method [sdk/python/src/sandbox.rs:221-240](). This method uses `sandbox_builder_from_args` to transform Python keyword arguments into a native `SandboxBuilder` [sdk/python/src/helpers.rs:20-23]().

```python
from microsandbox import Sandbox, Network

sandbox = await Sandbox.create(
    "my-sandbox",
    image="alpine",
    cpus=1,
    memory=512,
    network=Network.public_only(),
    replace=True
)
```

### Pull Sessions and Progress
For image pulls requiring progress tracking, `Sandbox.create_with_progress()` returns a `PullSession`. This session acts as an async context manager that streams granular progress events such as `LayerDownloadProgress` and `LayerExtractProgress` from the underlying Rust implementation [sdk/python/README.md:22]().

### Data Flow: Python to Rust MicroVM
The following diagram illustrates how a Python call traverses the binding layer into the Rust runtime.

**Python SDK Execution Flow**
```mermaid
graph TD
    subgraph "Python_Space"
        A["Sandbox.create()"] --> B["sandbox_builder_from_args()"]
        B["sandbox_builder_from_args()"] --> C["pyo3_async_runtimes::tokio"]
    end

    subgraph "Native_Extension_(PyO3/Rust)"
        C["pyo3_async_runtimes::tokio"] --> D["microsandbox::sandbox::SandboxBuilder"]
        D["microsandbox::sandbox::SandboxBuilder"] --> E["builder.create()"]
        E["builder.create()"] --> F["microsandbox::runtime::VmBuilder"]
    end

    subgraph "Hardware_/_KVM"
        F["microsandbox::runtime::VmBuilder"] --> G["MicroVM_(Guest_agentd)"]
    end
```
Sources: [sdk/python/src/sandbox.rs:221-240](), [sdk/python/src/helpers.rs:20-176]()

## Execution and Streaming

The SDK supports several execution modes via the `PySandbox` class:
*   `exec()`: Runs a command and collects all output into a `PyExecOutput` object [sdk/python/src/sandbox.rs:361-370]().
*   `shell()`: Runs a string via the guest's default shell (`/bin/sh -c`) [sdk/python/src/sandbox.rs:372-381]().
*   `exec_stream()`: Returns a `PyExecHandle`, which acts as an **async iterator** yielding events [sdk/python/src/sandbox.rs:408-417]().

### ExecOutput & ExecHandle
`PyExecOutput` provides convenient access to results:
*   `stdout_text` / `stderr_text`: Decoded UTF-8 strings [sdk/python/README.md:76-77]().
*   `exit_code`: The process exit status code [sdk/python/src/sandbox.rs:35]().

`PyExecHandle` allows interaction with a running process:
*   `stdin`: An `ExecSink` used to write bytes to the process.
*   `async for event in handle`: Iterates over process events (Stdout, Stderr, Exited) until termination [sdk/python/README.md:91-99]().

## Filesystem and Volumes

The `PySandboxFs` class provides an asynchronous interface to the guest filesystem, exposed via the `sandbox.fs` property [sdk/python/src/sandbox.rs:309-312]().

### Filesystem Operations
*   **Basic I/O**: `read()`, `write()`, `exists()`, and `stat()` [sdk/python/README.md:106-118]().
*   **Metadata**: `stat()` returns metadata containing `kind` (file/directory/symlink) and `size` [sdk/python/README.md:116-117]().
*   **Streaming**: `read_stream()` handles large files without loading them entirely into memory.

### Persistent Volumes
The SDK manages persistent storage via `Volume` and `VolumeHandle`.
*   `Volume.create(name, quota_mib)`: Provisions a new volume with an optional quota [sdk/python/README.md:125]().
*   `VolumeHandle`: Provides management (stop/start/remove) and status of existing volumes.
*   `VolumeFs`: Allows direct host-side access to the volume filesystem for administrative tasks.

## Networking and Security

The Python SDK uses a rich type system of **frozen dataclasses** and **StrEnums** for network and security configuration [sdk/python/README.md:22]().

### Network Policy
The `Network` class configures the sandbox's networking stack.
*   **Presets**: `Network.public_only()`, `Network.allow_all()`, and `Network.none()` [sdk/python/README.md:153-177]().
*   **Rule-based Policy**: `NetworkPolicy` allows an ordered list of rules evaluated as first-match-wins.
*   **Port Mapping**: Supports publishing TCP and UDP ports from the guest to the host [sdk/python/README.md:174]().

### Secrets and TLS
*   **Secret Injection**: Configures `Secret` entries (environment variables or files) that are substituted by the networking stack to prevent leaks [sdk/python/README.md:187-201]().
*   **Violation Policy**: Defines the action (Block, Log, Terminate) when a secret reaches an unauthorized host.
*   **TLS Configuration**: `TlsConfig` enables TLS interception, SNI routing, and CA certificate management [sdk/python/README.md:240-246]().

**Security Entity Mapping**
```mermaid
classDiagram
    class Network {
        +NetworkPolicy policy
        +dict ports
        +TlsConfig tls
        +ViolationPolicy on_secret_violation
    }
    class NetworkPolicy {
        +Action default_egress
        +Action default_ingress
        +list rules
    }
    class Rule {
        +Action action
        +Direction direction
        +str destination
        +Protocol protocol
    }
    class TlsConfig {
        +bool intercept_all
        +list trusted_cas
    }
    Network *-- NetworkPolicy
    Network *-- TlsConfig
    NetworkPolicy *-- Rule
```
Sources: [sdk/python/src/helpers.rs:136-160](), [sdk/python/README.md:147-246]()

## Type System and Errors

The SDK leverages Python's modern typing features:
*   **Frozen Dataclasses**: Configuration types are immutable [sdk/python/README.md:22]().
*   **StrEnums**: Provide string-based type safety for statuses and policies [sdk/python/README.md:22]().
*   **Type Stubs**: `.pyi` files provide type hints for IDEs while the logic resides in the `_microsandbox` native module [sdk/python/README.md:22]().

### Error Handling
Rust errors are converted to Python exceptions defined in `microsandbox.errors`. This maps internal `MicrosandboxError` variants to appropriate Python exceptions like `SandboxNotFoundError` or `ExecTimeoutError` [sdk/python/src/error.rs:31-82]().

| Python Entity | Purpose |
| :--- | :--- |
| `Sandbox` | Main async entry point for a running VM [sdk/python/src/sandbox.rs:25](). |
| `SandboxHandle` | Lightweight reference to an existing sandbox for management [sdk/python/src/sandbox_handle.rs:18](). |
| `SandboxStopResult` | Result of observing a sandbox in a terminal state [sdk/python/src/sandbox.rs:31](). |
| `ExecOutput` | Result of a finished process execution [sdk/python/src/sandbox.rs:10](). |

Sources: [sdk/python/src/error.rs:31-92](), [sdk/python/src/sandbox.rs:25-60](), [sdk/python/src/sandbox_handle.rs:18-22]()

---

# Page: Go SDK

# Go SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sdk/go/execution.mdx](docs/sdk/go/execution.mdx)
- [docs/sdk/go/images.mdx](docs/sdk/go/images.mdx)
- [sdk/go/README.md](sdk/go/README.md)
- [sdk/go/exec.go](sdk/go/exec.go)
- [sdk/go/exec_test.go](sdk/go/exec_test.go)
- [sdk/go/integration/exec_test.go](sdk/go/integration/exec_test.go)
- [sdk/go/internal/bundle/bundle.go](sdk/go/internal/bundle/bundle.go)
- [sdk/go/internal/bundle/bundle_path.go](sdk/go/internal/bundle/bundle_path.go)
- [sdk/go/internal/ffi/ffi.go](sdk/go/internal/ffi/ffi.go)
- [sdk/go/native/microsandbox_go_ffi.h](sdk/go/native/microsandbox_go_ffi.h)
- [sdk/go/native/src/lib.rs](sdk/go/native/src/lib.rs)
- [sdk/go/options.go](sdk/go/options.go)
- [sdk/go/options_test.go](sdk/go/options_test.go)
- [sdk/go/sandbox.go](sdk/go/sandbox.go)
- [sdk/go/sandbox_options_test.go](sdk/go/sandbox_options_test.go)
- [sdk/go/setup.go](sdk/go/setup.go)
- [sdk/go/setup_test.go](sdk/go/setup_test.go)
- [sdk/go/smoke_test.go](sdk/go/smoke_test.go)
- [sdk/go/volume_test.go](sdk/go/volume_test.go)
- [sdk/python/src/helpers.rs](sdk/python/src/helpers.rs)
- [sdk/rust/lib/backend/mod.rs](sdk/rust/lib/backend/mod.rs)
- [sdk/rust/lib/lib.rs](sdk/rust/lib/lib.rs)

</details>



The Microsandbox Go SDK provides a high-performance, type-safe interface for managing microVM lifecycles and interacting with the guest agent. Unlike traditional container SDKs that communicate with a background daemon, the Go SDK leverages an embedded Rust runtime via a CGo FFI bridge.

## Architecture and FFI Bridge

The SDK is built on a "thin Go, thick Rust" model. The core logic—including the VMM (msb_krun), networking stack (smoltcp), and OCI image management—resides in a shared Rust library (`libmicrosandbox_go_ffi`).

### CGo FFI Bridge (`libmicrosandbox_go_ffi`)
The library is loaded at runtime via `dlopen`/`dlsym` rather than linked at build time [sdk/go/internal/ffi/ffi.go:6-9](). This allows `go build` to succeed without a Rust toolchain. The library bytes are embedded in the Go module (see `internal/bundle`) and extracted to `~/.microsandbox/lib/v<version>/` by the SDK's auto-loader [sdk/go/setup.go:83-103]().

### Boundary Contract
*   **Memory Management**: Go-allocated strings (`C.CString`) are freed by Go. Rust-allocated error strings (JSON documents) or raw agent bytes must be explicitly freed via `msb_free_string` or `msb_agent_free_bytes` [sdk/go/internal/ffi/ffi.go:33-41]().
*   **Concurrency**: All `msb_*` entry points are thread-safe. The Rust side utilizes a multi-threaded **Tokio** runtime and an `RwLock`-protected handle registry [sdk/go/native/src/lib.rs:25-30]().
*   **Handles**: Sandboxes, Exec sessions, and SSH servers are represented by opaque `uint64` handles, mapping to `Arc<T>` pointers in Rust [sdk/go/native/src/lib.rs:105-133]().

### Go SDK Data Flow
The following diagram illustrates how a Go function call traverses the FFI boundary to the Rust runtime.

**FFI Boundary Interaction**
```mermaid
sequenceDiagram
    participant G as "Go (microsandbox.Sandbox)"
    participant F as "CGo FFI (internal/ffi)"
    participant R as "Rust (libmicrosandbox_go_ffi)"
    participant T as "Tokio Runtime"

    G->>F: "Exec(ctx, cmd, opts)"
    F->>F: "JSON Serialize Options"
    F->>R: "msb_sandbox_exec(handle, json_opts)"
    R->>T: "spawn(async exec task)"
    T-->>R: "ExecResult"
    R-->>F: "Return NULL (Success) or char* (Error)"
    F-->>G: "Return *ExecOutput"
```
Sources: [sdk/go/internal/ffi/ffi.go:1-48](), [sdk/go/native/src/lib.rs:1-31](), [sdk/go/sandbox.go:31-44]()

---

## Setup and Installation

### EnsureInstalled()
The SDK provides `EnsureInstalled(ctx, ...)` to manage the runtime environment. It downloads the `msb` binary and `libkrunfw` from GitHub releases if they are missing [sdk/go/setup.go:110-165]().

*   **Embedded FFI**: The FFI bridge library itself is embedded in the Go binary and materializes automatically on first use via `init()` and `autoLoadFFI()` [sdk/go/setup.go:67-103]().
*   **Version Pinning**: The SDK is pinned to a specific `sdkVersion` (e.g., "0.6.8") to ensure compatibility between the Go types and the Rust implementation [sdk/go/setup.go:27-35]().

Sources: [sdk/go/setup.go:1-165]()

---

## Sandbox Lifecycle

### CreateSandbox and Functional Options
The SDK uses the functional options pattern for configuration. `CreateSandbox` translates a `SandboxConfig` struct into a JSON payload for the Rust runtime [sdk/go/sandbox.go:31-44]().

| Option | Description |
| :--- | :--- |
| `WithImage(string)` | Sets the OCI image (e.g., "python:3.12") [sdk/go/options.go:17]() |
| `WithImageDisk(path, fstype)` | Boots from a `.qcow2`, `.raw`, or `.vmdk` image [sdk/go/options.go:18]() |
| `WithFromSnapshot(name)` | Restores sandbox state from a named snapshot [sdk/go/options.go:29]() |
| `WithMemory(mib)` | Sets the initial memory allocation [sdk/go/options.go:30]() |
| `WithReplace()` | Stops/kills existing sandboxes with the same name before boot [sdk/go/options.go:39]() |
| `WithDetached()` | Keeps the VM running after the Go process exits [sdk/go/options.go:48]() |
| `WithRootDisk(config)` | Configures the writable rootfs layer (Managed, Tmpfs, or DiskImage) [sdk/go/options.go:22]() |

### SandboxHandle and Connection
`SandboxHandle` (accessed via `GetSandbox` or `ListSandboxes`) allows interacting with existing VMs. It supports methods like `Start()`, `Stop()`, `Kill()`, and `Snapshot()` [sdk/go/sandbox.go:45-50]().

Sources: [sdk/go/options.go:9-74](), [sdk/go/sandbox.go:1-110](), [sdk/go/internal/ffi/ffi.go:106-126]()

---

## Execution and Streaming

The SDK provides synchronous `Exec` and streaming `ExecStream`.

### ExecHandle
`ExecStream` returns an `ExecHandle`, which provides a channel-like interface to process events.
*   **Recv()**: Blocks until the next `ExecEvent` (Stdout, Stderr, Exited) [sdk/go/native/src/lib.rs:144-150]().
*   **Wait()**: Blocks until the process exits and returns the status [sdk/go/native/src/lib.rs:148]().
*   **Kill() / Signal()**: Controls the remote process via the `ExecControl` channel [sdk/go/native/src/lib.rs:148-151]().

**Exec System Mapping**
```mermaid
graph LR
    subgraph "Go Space"
        S["microsandbox.Sandbox"]
        EH["microsandbox.ExecHandle"]
        ES["microsandbox.ExecSink (io.WriteCloser)"]
    end

    subgraph "Rust FFI (libmicrosandbox_go_ffi)"
        MS_EXEC["msb_sandbox_exec_stream"]
        RECV["msb_exec_recv"]
        STDIN["msb_stdin_write"]
    end

    subgraph "Guest Agent (agentd)"
        PROC["User Process"]
    end

    S -- "ExecStream()" --> MS_EXEC
    EH -- "Recv()" --> RECV
    ES -- "Write()" --> STDIN
    RECV -- "CBOR" --> PROC
    STDIN -- "CBOR" --> PROC
```
Sources: [sdk/go/internal/ffi/ffi.go:127-128](), [sdk/go/native/src/lib.rs:98-163]()

---

## Filesystem and Volumes

### SandboxFs
Accessed via `sandbox.FS()`, this API allows direct file manipulation inside the microVM. It supports `Read`, `Write`, `Mkdir`, `Remove`, and `Stat` operations.

### Volumes and VolumeFs
Volumes provide persistent storage across sandbox restarts.
*   **MountConfig**: Defines how a volume is attached. It includes `QuotaMiB` for enforcing write quotas on bind-mounts or named volumes [sdk/go/options.go:73](), [sdk/go/sandbox.go:138-154]().
*   **VolumeFs**: Provides host-side access to the volume contents even when no sandbox is using it.

Sources: [sdk/go/sandbox.go:137-160](), [sdk/go/options.go:73]()

---

## Networking and Secrets

The Go SDK exposes the `NetworkConfig` and `SecretEntry` structures to define security policies.

*   **NetworkPolicy**: Defines the egress profile. `NetworkConfig` allows fine-grained `PolicyRule` definitions, DNS interception, and domain blocking [sdk/go/options.go:70]().
*   **SecretEntry**: Defines environment variables that are dynamically injected. The SDK supports `Placeholder` substitution and `ViolationAction` (e.g., block request) [sdk/go/options.go:71](), [sdk/go/sandbox.go:165-175]().

Sources: [sdk/go/sandbox.go:161-175](), [sdk/go/options.go:70-71]()

---

## SSH and SFTP

The SSH API allows host-to-guest communication using the SSH protocol without an `sshd` daemon in the guest.

*   **SSH.Connect()**: Establishes an in-process SSH client connection [sdk/go/internal/ffi/ffi.go:130]().
*   **SSH.Server()**: Starts a host-side SSH server that forwards connections to the sandbox [sdk/go/internal/ffi/ffi.go:131]().
*   **SFTP**: The `msb_ssh_client_sftp` entry point provides an SFTP client over the SSH channel [sdk/go/internal/ffi/ffi.go:139]().

Sources: [sdk/go/internal/ffi/ffi.go:130-142](), [sdk/go/native/src/lib.rs:59-61]()

---

## Image Cache API

The `Image` namespace provides management of the local OCI image store via the FFI.

*   **Image.List()**: Lists cached images [sdk/go/internal/ffi/ffi.go:169]().
*   **Image.Inspect()**: Returns detailed metadata [sdk/go/internal/ffi/ffi.go:171]().
*   **Image.Remove()**: Deletes a cached image [sdk/go/internal/ffi/ffi.go:173]().
*   **Image.Load() / Save()**: Handles OCI Image Layout or Docker tarball archives [sdk/go/internal/ffi/ffi.go:177-179]().

Sources: [sdk/go/internal/ffi/ffi.go:169-182]()

---

## Build Tags and Local Development

For developers working on the SDK, the `microsandbox_ffi_path` build tag allows overriding the embedded library to use a local build of `libmicrosandbox_go_ffi` specified via the `MICROSANDBOX_FFI_PATH` environment variable.

Sources: [sdk/go/smoke_test.go:1-14](), [sdk/go/internal/ffi/ffi.go:1-48]()

---

# Page: CLI Reference (msb)

# CLI Reference (msb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/bin/main.rs](crates/cli/bin/main.rs)
- [crates/cli/lib/commands/common.rs](crates/cli/lib/commands/common.rs)
- [crates/cli/lib/commands/self_cmd.rs](crates/cli/lib/commands/self_cmd.rs)
- [crates/db/lib/entity/maintenance_lease.rs](crates/db/lib/entity/maintenance_lease.rs)
- [crates/migration/lib/lib.rs](crates/migration/lib/lib.rs)
- [crates/migration/lib/schema_metadata.rs](crates/migration/lib/schema_metadata.rs)
- [crates/runtime/lib/maintenance.rs](crates/runtime/lib/maintenance.rs)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/cli/sandbox-commands.mdx](docs/cli/sandbox-commands.mdx)
- [docs/sandboxes/overview.mdx](docs/sandboxes/overview.mdx)
- [docs/troubleshooting/linux.mdx](docs/troubleshooting/linux.mdx)
- [docs/troubleshooting/macos.mdx](docs/troubleshooting/macos.mdx)
- [docs/troubleshooting/windows.mdx](docs/troubleshooting/windows.mdx)
- [scripts/install.sh](scripts/install.sh)
- [sdk/node-ts/scripts/prepare-platform-package.mjs](sdk/node-ts/scripts/prepare-platform-package.mjs)
- [sdk/rust/lib/setup/download.rs](sdk/rust/lib/setup/download.rs)

</details>



The `msb` command-line interface is the primary entry point for managing the microsandbox ecosystem. It provides a unified toolset for sandbox lifecycle management, OCI image handling, volume orchestration, and SSH connectivity. Unlike traditional container runtimes, `msb` operates without a persistent background daemon, instead utilizing an embedded runtime model where the CLI process directly manages the MicroVM lifecycle or connects to an existing agent relay.

## Installation & Requirements

The CLI can be installed via a shell script that detects the host platform and architecture.

```bash
curl -fsSL https://install.microsandbox.dev | sh
```

Microsandbox requires hardware virtualization support:
*   **Linux**: KVM must be enabled and accessible. Requires glibc 2.39+ [scripts/install.sh:16-18]().
*   **macOS**: Requires Apple Silicon (M-series chips) for HVF support [scripts/install.sh:236-239]().
*   **Windows**: Requires Windows Hypervisor Platform (WHP) enabled (separate from WSL2's Virtual Machine Platform) [docs/troubleshooting/windows.mdx:25-33]().

The installer writes the runtime to `~/.microsandbox/` and creates command links in `~/.local/bin/` [scripts/install.sh:10-14]().

**Sources:**
- [docs/cli/overview.mdx:10-28]() (Installation and requirements)
- [docs/troubleshooting/windows.mdx:7-23]() (Windows virtualization requirements and `msb doctor`)
- [scripts/install.sh:220-242]() (Platform detection logic)

## Global Options

The following flags are available globally across all `msb` subcommands to control logging verbosity and command discovery.

| Flag | Description |
| :--- | :--- |
| `--tree` | Display the complete command tree with descriptions for all subcommands and flags [crates/cli/bin/main.rs:62-64](). |
| `--error` | Show only error logs. |
| `--warn` | Show warnings and errors. |
| `--info` | Show info, warnings, and errors (default). |
| `--debug` | Show debug output for troubleshooting. |
| `--trace` | Show all output including low-level trace data. |

The CLI uses auto-TTY detection to determine if ANSI color codes and interactive features should be enabled [crates/cli/bin/main.rs:3-6]().

**Sources:**
- [docs/cli/overview.mdx:95-105]() (Global flags list)
- [crates/cli/bin/main.rs:54-71]() (`Cli` struct definition)

## Command Taxonomy

The `msb` CLI organizes functionality into specialized groups. The entry point routes commands to their respective handlers defined in the `Commands` enum [crates/cli/bin/main.rs:74-195]().

### 1. Sandbox Lifecycle
These commands manage the creation, execution, and termination of MicroVMs.
*   **`msb run`**: Creates and runs a command. Without `--name`, the sandbox is ephemeral and removed on exit [docs/cli/sandbox-commands.mdx:8-10]().
*   **`msb create`**: Prepares and boots a sandbox without running a command [docs/cli/sandbox-commands.mdx:130-132]().
*   **`msb start` / `msb stop`**: Resumes or gracefully shuts down sandboxes. `msb stop` defaults to a 10s grace period [docs/cli/sandbox-commands.mdx:141-160]().
*   **`msb exec`**: Runs additional processes inside a running sandbox [crates/cli/bin/main.rs:129-129]().
*   **`msb metrics`**: Shows live resource usage for a running sandbox [crates/cli/bin/main.rs:121-121]().
*   **`msb ps`**: Lists running sandboxes (alias for `msb status`) [crates/cli/bin/main.rs:118-119]().
*   **`msb logs`**: Displays captured stdout/stderr from current or previous sessions [crates/cli/bin/main.rs:135-135]().

For details, see [Sandbox Commands (run, create, exec, start, stop, ls, ps, metrics, inspect, logs, snapshot, rm)](#4.1).

### 2. Image & Volume Management
Handles the local OCI image cache and persistent storage.
*   **`msb pull`**: Downloads images from a registry to the local cache [crates/cli/bin/main.rs:141-142]().
*   **`msb image`**: Subcommands for `ls`, `inspect`, and `rm` on cached images [crates/cli/bin/main.rs:138-139]().
*   **`msb volume`**: Manages named volumes (`create`, `ls`, `rm`) [crates/cli/bin/main.rs:168-170]().
*   **`msb snapshot`**: Manages disk snapshots and state capture [crates/cli/bin/main.rs:172-174]().

For details, see [Image & Volume Commands](#4.2).

### 3. SSH Commands
Microsandbox includes a native SSH subsystem that allows connecting to sandboxes without an SSH daemon inside the guest.
*   **`msb ssh <sandbox>`**: Connects to a sandbox shell [crates/cli/bin/main.rs:153-156]().
*   **`msb ssh authorize`**: Adds public keys to the host-side authorized keys store.
*   **`msb ssh serve`**: Starts a TCP listener for external SSH/SFTP clients.

For details, see [SSH Commands](#4.3).

### 4. System & Self-Management
*   **`msb doctor`**: Checks host virtualization prerequisites (KVM/WHP) [crates/cli/bin/main.rs:182-183]().
*   **`msb self update`**: Updates the `msb` binary and `libkrunfw` to the latest release [crates/cli/lib/commands/self_cmd.rs:72-74]().
*   **`msb self downgrade`**: Reverts to an older release and rolls back local state [crates/cli/lib/commands/self_cmd.rs:76-77]().
*   **`msb self uninstall`**: Removes the installation, including images and database [crates/cli/lib/commands/self_cmd.rs:79-80]().

**Sources:**
- [crates/cli/bin/main.rs:20-47]() (Command group taxonomy)
- [crates/cli/lib/commands/self_cmd.rs:66-81]() (Self subcommands)

## System Component Mapping

The following diagrams bridge the CLI command space to the underlying code entities and internal management modules.

### CLI Command to Code Entity Mapping
This diagram maps user-facing commands to the internal Rust modules and functions that implement them.

```mermaid
graph TD
    subgraph "CLI Layer (crates/cli)"
        MSB_BIN["msb (bin/main.rs)"]
        CMD_RUN["commands::run::RunArgs"]
        CMD_EXEC["commands::exec::ExecArgs"]
        CMD_COMMON["commands::common::resolve_local_backend()"]
    end

    subgraph "Core Logic (microsandbox)"
        SB_BUILDER["microsandbox::sandbox::SandboxBuilder"]
        SB_HANDLE["microsandbox::sandbox::SandboxHandle"]
        LOCAL_BACKEND["microsandbox::backend::LocalBackend"]
    end

    subgraph "Runtime Layer (crates/runtime)"
        MAINTENANCE["maintenance::run_startup_maintenance()"]
    end

    MSB_BIN -->|resolves backend| CMD_COMMON
    CMD_COMMON -->|accesses| LOCAL_BACKEND
    MSB_BIN -->|dispatches| CMD_RUN
    MSB_BIN -->|dispatches| CMD_EXEC
    
    CMD_RUN -->|uses| SB_BUILDER
    SB_BUILDER -->|triggers| MAINTENANCE
    
    CMD_EXEC -->|resolves handle| SB_HANDLE
    SB_HANDLE -->|connects via| AGENT_RELAY["Agent Relay (Serial/Unix Socket)"]
```
**Sources:**
- [crates/cli/lib/commands/common.rs:28-36]() (Backend resolution logic)
- [crates/cli/bin/main.rs:89-93]() (Run and Create command dispatch)
- [crates/runtime/lib/maintenance.rs:159-170]() (Startup maintenance sweep)

### Self-Management & Migration Flow
The `msb self` commands interact with the database migrator and versioned metadata to handle updates and downgrades safely.

```mermaid
graph TD
    subgraph "Self Commands"
        UPDATE["msb self update"]
        DOWNGRADE["msb self downgrade"]
    end

    subgraph "Migration Logic (crates/migration)"
        MIGRATOR["Migrator::migrations()"]
        METADATA["schema_metadata::MIGRATION_METADATA"]
    end

    subgraph "Persistence"
        SQLITE["SQLite (microsandbox.db)"]
    end

    UPDATE -->|checks latest| GITHUB["GitHub Releases"]
    DOWNGRADE -->|inspects| METADATA
    DOWNGRADE -->|plans| ROLLBACK["RollbackPlan"]
    ROLLBACK -->|executes| MIGRATOR
    MIGRATOR -->|modifies| SQLITE
```
**Sources:**
- [crates/cli/lib/commands/self_cmd.rs:91-112]() (Downgrade arguments and plan)
- [crates/migration/lib/lib.rs:35-66]() (Migrator definition and list)
- [crates/migration/lib/schema_metadata.rs:54-181]() (Migration metadata for downgrades)

## Maintenance & Cleanup
Microsandbox uses an embedded runtime model, meaning the CLI process is responsible for its own cleanup.
*   **Startup Maintenance**: On startup, `msb` performs a bounded sweep to clean up leftovers from previous crashed runs [crates/runtime/lib/maintenance.rs:3-7]().
*   **Lease Coordination**: Maintenance uses a `maintenance_lease` table in the SQLite DB to ensure only one process performs a sweep at a time [crates/runtime/lib/maintenance.rs:9-15]().
*   **Ephemeral Cleanup**: Unnamed sandboxes are marked ephemeral; the runtime removes their persisted state automatically on exit [crates/cli/lib/commands/common.rs:51-54]().

**Sources:**
- [crates/runtime/lib/maintenance.rs:35-64]() (Maintenance limits and logic)
- [crates/runtime/lib/maintenance.rs:127-134]() (`InstallExclusiveLease` definition)
- [crates/migration/lib/schema_metadata.rs:18-19]() (Maintenance lease migration ID)

---

# Page: Sandbox Commands (run, create, exec, start, stop, ls, ps, metrics, inspect, logs, snapshot, rm)

# Sandbox Commands (run, create, exec, start, stop, ls, ps, metrics, inspect, logs, snapshot, rm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/bin/main.rs](crates/cli/bin/main.rs)
- [crates/cli/lib/commands/common.rs](crates/cli/lib/commands/common.rs)
- [crates/cli/lib/commands/list.rs](crates/cli/lib/commands/list.rs)
- [crates/cli/lib/commands/run.rs](crates/cli/lib/commands/run.rs)
- [crates/cli/lib/commands/self_cmd.rs](crates/cli/lib/commands/self_cmd.rs)
- [crates/db/lib/entity/maintenance_lease.rs](crates/db/lib/entity/maintenance_lease.rs)
- [crates/migration/lib/lib.rs](crates/migration/lib/lib.rs)
- [crates/migration/lib/schema_metadata.rs](crates/migration/lib/schema_metadata.rs)
- [crates/runtime/lib/maintenance.rs](crates/runtime/lib/maintenance.rs)
- [docs/cli/sandbox-commands.mdx](docs/cli/sandbox-commands.mdx)
- [docs/sandboxes/overview.mdx](docs/sandboxes/overview.mdx)
- [sdk/rust/lib/backend/volume.rs](sdk/rust/lib/backend/volume.rs)
- [sdk/rust/lib/runtime/spawn.rs](sdk/rust/lib/runtime/spawn.rs)
- [sdk/rust/lib/sandbox/builder.rs](sdk/rust/lib/sandbox/builder.rs)
- [sdk/rust/lib/sandbox/config.rs](sdk/rust/lib/sandbox/config.rs)
- [sdk/rust/lib/setup/download.rs](sdk/rust/lib/setup/download.rs)
- [sdk/rust/lib/volume/mod.rs](sdk/rust/lib/volume/mod.rs)

</details>



This page provides a detailed technical reference for the sandbox lifecycle and execution commands in the `msb` CLI. These commands manage the transition from OCI images, local directories, or snapshots into running hardware-isolated MicroVMs.

## Command Architecture and Data Flow

The `msb` CLI is a thin wrapper around the `microsandbox` library. Unlike traditional container runtimes, there is no central daemon; the CLI initiates the MicroVM directly using an embedded runtime model.

### CLI to Core Mapping

The following diagram illustrates how CLI commands map to internal library functions and the eventual spawning of the sandbox process.

"CLI to Library Entity Mapping"
```mermaid
graph TD
    subgraph "CLI Layer (crates/cli)"
        MSB_RUN["msb run"] --> RUN_FN["commands::run::run"]
        MSB_EXEC["msb exec"] --> EXEC_FN["commands::exec::run"]
        MSB_CREATE["msb create"] --> CREATE_FN["commands::create::run"]
        MSB_SELF["msb self"] --> SELF_FN["commands::self_cmd::run"]
    end

    subgraph "Core SDK (crates/microsandbox)"
        RUN_FN --> SB_BUILDER["sandbox::SandboxBuilder"]
        CREATE_FN --> SB_BUILDER
        SB_BUILDER --> SB_CREATE["Sandbox::create()"]
        EXEC_FN --> SB_GET["Sandbox::get()"]
        SB_GET --> SB_CONNECT["SandboxHandle::connect()"]
        SB_CONNECT --> AGENT_RELAY["AgentClient (via Unix Socket)"]
    end

    subgraph "Runtime Process"
        SB_CREATE --> SPAWN_MSB["Command::spawn(msb sandbox ...)"]
        SPAWN_MSB --> MSB_KRUN["msb_krun (VMM)"]
        MSB_KRUN --> GUEST_AGENT["agentd (Guest PID 1)"]
    end
```
Sources: [crates/cli/lib/commands/run.rs:112-125](), [crates/cli/lib/commands/exec.rs:18-19](), [crates/cli/lib/commands/common.rs:28-36](), [crates/cli/lib/commands/self_cmd.rs:58-81](), [sdk/rust/lib/runtime/spawn.rs:1-7]()

## msb run and msb create

`msb run` is the primary command for creating and executing code within a sandbox. `msb create` performs the same initialization and boot sequence but does not execute a command immediately, leaving the sandbox in a `Running` state for future `exec` calls [docs/cli/sandbox-commands.mdx:8-10]().

### Lifecycle Types
1.  **Ephemeral**: If no `--name` is provided, the sandbox is treated as a temporary environment. It is automatically marked ephemeral so the runtime removes its persisted state on exit [crates/cli/lib/commands/run.rs:187-193]().
2.  **Named**: Providing `--name` persists the sandbox configuration and filesystem state. Named sandboxes are reused if they already exist unless `--replace` or `--replace-with-timeout` is used [crates/cli/lib/commands/run.rs:113-122]().
3.  **Detached**: Using `-d` or `--detach` returns control to the shell immediately after the MicroVM boots, printing the sandbox name [crates/cli/lib/commands/run.rs:194-198]().

### Configuration Flags
The `SandboxOpts` struct defines shared configuration for both `run` and `create` [crates/cli/lib/commands/common.rs:50-201]().

| Category | Flags | Description |
| :--- | :--- | :--- |
| **Resources** | `-c`, `-m`, `--max-cpus`, `--max-memory` | Allocate vCPUs and Memory with optional hotplug ceilings [crates/cli/lib/commands/common.rs:56-70](). |
| **Storage** | `-v`, `--mount-dir`, `--mount-disk`, `--tmpfs` | Mount host paths, named volumes, disk images, or in-memory filesystems [crates/cli/lib/commands/common.rs:72-90](). |
| **Network** | `--no-net`, `--net`, `--net-rule` | Control outbound access via profiles or granular rules [docs/cli/sandbox-commands.mdx:59-62](). |
| **Security** | `--secret`, `--security` | Inject host-held secrets or set in-guest security profiles [crates/cli/lib/commands/common.rs:131-133](). |
| **Rootfs Patches** | `--copy`, `--mkdir`, `--rm` | Modify the rootfs before boot (e.g., copying files or hiding paths) [crates/cli/lib/commands/common.rs:154-172](). |

Sources: [docs/cli/sandbox-commands.mdx:41-65](), [crates/cli/lib/commands/run.rs:17-75](), [crates/cli/lib/commands/common.rs:50-201]()

## msb exec

The `exec` command allows running additional processes inside an already running sandbox [crates/cli/lib/commands/exec.rs:18-19]().

### Execution Logic
The CLI automatically detects if `stdin` is a terminal to determine interactive behavior.
*   **Interactive (TTY)**: Uses `attach_with`. This sets the host terminal to raw mode and connects to a PTY session inside the guest via the agent relay.
*   **Non-Interactive**: It reads piped stdin, captures `stdout` and `stderr` as byte buffers, and writes them to the host streams upon completion.
*   **Streaming**: The `--stream` flag enables byte-faithful bidirectional streaming without PTY translation, ideal for JSON lines or binary data.

Sources: [crates/cli/lib/commands/exec.rs:18-73](), [docs/cli/sandbox-commands.mdx:100-112]()

## msb logs

The `logs` command retrieves captured output from the sandbox by reading the `exec.log` JSON Lines file produced by the runtime's relay tap.

*   **Follow Mode**: Streams logs in real-time as they are written to disk (`-f`).
*   **Filtering**: Supports filtering by source (stdout, stderr, system), tail count, and grep patterns.
*   **Format**: The `exec.log` format includes timestamps, source tags, and data.

Sources: [docs/cli/sandbox-commands.mdx:114-135]()

## msb snapshot

Snapshots capture the writable state (the `upper.ext4` layer) of a sandbox for persistence or forking.

*   **Creation**: `msb snapshot create --from <sandbox>` captures the current filesystem state [docs/cli/sandbox-commands.mdx:202-205]().
*   **Booting**: `msb run --from-snapshot <path_or_name>` boots a new sandbox using the snapshot as the initial writable layer [crates/cli/lib/commands/run.rs:28-38]().
*   **Portability**: Supports `save` and `load` of snapshots as `.tar.zst` archives with sparse file preservation [docs/cli/sandbox-commands.mdx:223-230]().

Sources: [docs/cli/sandbox-commands.mdx:202-230](), [crates/cli/lib/commands/run.rs:28-38]()

## Lifecycle and Observability

### State Management
*   **msb start**: Resumes one or more stopped sandboxes. Supports `--label` filtering [docs/cli/sandbox-commands.mdx:141-153]().
*   **msb stop**: Gracefully shuts down the sandbox. Supports `--force` and `-t` (grace period) [docs/cli/sandbox-commands.mdx:155-162]().
*   **msb restart**: Performs a stop-then-start sequence [docs/cli/sandbox-commands.mdx:164-170]().
*   **msb rm**: Deletes a sandbox and its associated storage [docs/cli/sandbox-commands.mdx:195-200]().

### Inspection
*   **msb ls / ps**: Lists sandboxes. `ps` focuses on running status and resource usage [docs/cli/sandbox-commands.mdx:172-180]().
*   **msb metrics**: Provides point-in-time CPU and memory usage from the VMM [docs/cli/sandbox-commands.mdx:182-193]().
*   **msb inspect**: Returns the full configuration and runtime metadata in JSON format [docs/cli/sandbox-commands.mdx:232-243]().

"Sandbox State Transitions"
```mermaid
stateDiagram-v2
    [*] --> Created: msb create
    Created --> Running: msb start
    Running --> Stopped: msb stop
    Running --> Crashed: VMM Exit (!=0)
    Stopped --> Running: msb start
    Stopped --> [*]: msb rm
    Crashed --> Running: msb start
```
Sources: [docs/cli/sandbox-commands.mdx:141-200](), [crates/runtime/lib/maintenance.rs:70-92]()

## Self-Management

The `msb self` subcommand handles the maintenance of the microsandbox installation and prerequisites.

*   **msb self update**: Updates the `msb` binary and `libkrunfw` to the latest release [crates/cli/lib/commands/self_cmd.rs:72-74]().
*   **msb self doctor**: Checks local runtime and host virtualization prerequisites, offering automated fixes for common issues [crates/cli/lib/commands/self_cmd.rs:68-70]().
*   **msb self downgrade**: Rolls back the local state and binary to an older supported release, handling database migration rollbacks [crates/cli/lib/commands/self_cmd.rs:76-77]().
*   **msb self uninstall**: Removes the CLI, runtime assets, and optionally all user data (sandboxes, volumes, cache, logs, secrets) [crates/cli/lib/commands/self_cmd.rs:79-81]().

"Self-Update Data Flow"
```mermaid
graph TD
    subgraph "CLI (crates/cli)"
        SELF_UP["msb self update"] --> DO_UP["commands::self_cmd::update"]
    end

    subgraph "Maintenance (microsandbox_runtime)"
        DO_UP --> LEASE["InstallExclusiveLease::acquire()"]
        LEASE --> DOWNLOAD["Download latest release assets"]
        DOWNLOAD --> VERIFY["Verify checksums"]
        VERIFY --> SWAP["Atomic binary swap"]
    end
```
Sources: [crates/cli/lib/commands/self_cmd.rs:57-81](), [crates/runtime/lib/maintenance.rs:47-53](), [crates/migration/lib/schema_metadata.rs:1-6]()

---

# Page: Image & Volume Commands

# Image & Volume Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/lib/commands/image.rs](crates/cli/lib/commands/image.rs)
- [crates/cli/lib/commands/list.rs](crates/cli/lib/commands/list.rs)
- [crates/cli/lib/commands/pull.rs](crates/cli/lib/commands/pull.rs)
- [crates/cli/lib/commands/registry.rs](crates/cli/lib/commands/registry.rs)
- [crates/cli/lib/ui.rs](crates/cli/lib/ui.rs)
- [crates/image/lib/archive/docker.rs](crates/image/lib/archive/docker.rs)
- [crates/image/lib/auth.rs](crates/image/lib/auth.rs)
- [crates/image/lib/error.rs](crates/image/lib/error.rs)
- [crates/image/lib/lib.rs](crates/image/lib/lib.rs)
- [crates/image/lib/progress.rs](crates/image/lib/progress.rs)
- [docs/cli/image-commands.mdx](docs/cli/image-commands.mdx)
- [docs/images/overview.mdx](docs/images/overview.mdx)
- [sdk/rust/lib/backend/volume.rs](sdk/rust/lib/backend/volume.rs)
- [sdk/rust/lib/volume/mod.rs](sdk/rust/lib/volume/mod.rs)

</details>



This page provides a technical reference for the `msb` CLI commands used to manage OCI images, registry authentication, and persistent named volumes. These commands interface with the `microsandbox` core library to maintain state in the global `~/.microsandbox` directory and orchestrate the MicroVM root filesystem.

## Image Management

The `msb image` and `msb pull` commands manage the lifecycle of OCI-compliant images. Microsandbox uses a content-addressable global cache to store image layers and manifests, which are then used to construct the MicroVM rootfs via `OverlayFs` [docs/images/overview.mdx:9-10]().

### Image Retrieval (`msb pull`)
The `pull` command fetches images from a registry (e.g., Docker Hub, GHCR) and stores them in the local cache.
- **Entry Point**: `run_pull` and `run_pull_inner` in `crates/cli/lib/commands/image.rs` [crates/cli/lib/commands/image.rs:184-204]().
- **Logic**: It utilizes the `Registry` client to fetch manifests and layer blobs [crates/image/lib/lib.rs:56-56]().
- **Cache Verification**: Before pulling, it checks if the image is already present in the `GlobalCache` using `Registry::pull_cached` [crates/cli/lib/commands/image.rs:218-220]().
- **Pull Policy**: Controlled via `PullPolicy`, which supports `Always`, `IfMissing` (default), and `Never` [crates/image/lib/lib.rs:55-55]().
- **Progress Streaming**: Progress events are streamed via `microsandbox_image::progress_channel` and rendered using the `Spinner` and `ProgressBar` UI components [crates/cli/lib/commands/image.rs:239-242](), [crates/cli/lib/ui.rs:29-35]().
- **Database Persistence**: Successfully pulled image metadata is persisted to the local database via `Image::persist` [crates/cli/lib/commands/image.rs:221-223]().

### Image Archive Support (`msb load` / `msb save`)
Microsandbox supports importing and exporting images via tar archives, enabling interoperability with Docker and OCI layouts.
- **Import**: `msb load` (alias for `msb image load`) imports Docker or OCI archives into the local cache [crates/cli/lib/commands/image.rs:43-44](), [docs/cli/image-commands.mdx:31-48](). It uses `ImageLoadOptions` to specify extra tags [crates/image/lib/archive/docker.rs:45-50]().
- **Export**: `msb save` (alias for `msb image save`) exports materialized EROFS layers back into a Docker-compatible or OCI Image Layout archive [crates/cli/lib/commands/image.rs:46-47](), [docs/cli/image-commands.mdx:49-68]().
- **Archive Formats**: Supports `ImageArchiveFormat::Docker` and `ImageArchiveFormat::Oci` [crates/image/lib/archive/docker.rs:54-60]().
- **Semantic Equivalence**: Exported archives are semantically equivalent but not byte-for-byte identical to the original registry image because layer tar streams are regenerated from the materialized EROFS cache [docs/cli/image-commands.mdx:67-68]().

### Image CLI Reference
| Command | Alias | Description |
| :--- | :--- | :--- |
| `msb pull <image>` | - | Pre-pull an image to the local cache [docs/cli/image-commands.mdx:8-16](). |
| `msb image ls` | `msb images` | List all cached images [docs/cli/image-commands.mdx:69-79](). |
| `msb image rm` | `msb rmi` | Remove a cached image and its layers [docs/cli/image-commands.mdx:99-114](). |
| `msb image inspect` | - | Show detailed metadata for a cached image [docs/cli/image-commands.mdx:86-98](). |
| `msb image prune` | - | Remove unused images and dangling artifacts [docs/cli/image-commands.mdx:115-132](). |

**Sources:** [crates/cli/lib/commands/image.rs:31-54](), [crates/cli/lib/commands/image.rs:184-242](), [crates/image/lib/archive/docker.rs:43-83](), [docs/cli/image-commands.mdx:8-132](), [docs/images/overview.mdx:201-218]()

## Registry Authentication (`msb registry`)

Microsandbox supports authenticated pulls from private registries. Credentials are managed via the `msb registry` command group [crates/cli/lib/commands/registry.rs:32-42]().

### Implementation & Credential Storage
- **OS Credential Store**: Microsandbox integrates with native OS credential stores (e.g., Keychain, Windows Credential Manager) via `set_registry_keyring_auth` [crates/cli/lib/commands/registry.rs:87-93]().
- **Auth Resolution Order**:
  1. Explicit SDK auth (`.registry(|r| r.auth(...))`) [docs/images/overview.mdx:65-68]().
  2. OS credential store (Keyring) [docs/cli/image-commands.mdx:164-164]().
  3. `registries.hosts.<host>.auth` config in `~/.microsandbox/config.json` (supports `password_env` or `secret_name`) [docs/cli/image-commands.mdx:159-166]().
  4. Docker credential store/config fallback [docs/cli/image-commands.mdx:167-167]().
  5. Anonymous [docs/cli/image-commands.mdx:168-168]().
- **Password-stdin**: `msb registry login` supports the `--password-stdin` flag to read the token from standard input [crates/cli/lib/commands/registry.rs:194-203]().

### Registry Configuration
Global registry behavior is configured in `~/.microsandbox/config.json`, including:
- **Insecure Registries**: Mark specific hosts to use plain HTTP [docs/images/overview.mdx:116-128]().
- **Custom CA Certs**: Point to a PEM file for self-signed certificates [docs/images/overview.mdx:130-142]().

**Sources:** [crates/cli/lib/commands/registry.rs:83-130](), [docs/cli/image-commands.mdx:133-168](), [docs/images/overview.mdx:57-161](), [crates/image/lib/auth.rs:1-20]()

## Volume Management (`msb volume`)

Volumes provide persistent storage that exists independently of a sandbox's lifecycle. Locally, they are stored under `~/.microsandbox/volumes/<name>/` [sdk/rust/lib/volume/mod.rs:3-5]().

### Volume Operations
- **Creation**: `Volume::create` persists volume metadata in SQLite and prepares the host directory [sdk/rust/lib/volume/mod.rs:98-101]().
- **Backend Abstraction**: Volumes use a `VolumeBackend` trait to support both `LocalBackend` and `CloudBackend` [sdk/rust/lib/backend/volume.rs:165-192]().
- **Volume Handles**: `VolumeHandle` provides a lightweight, DB-row view of a volume for listing and inspection [sdk/rust/lib/volume/mod.rs:58-70]().
- **Volume Filesystem**: `VolumeFs` provides host-side access to volume contents for local volumes [sdk/rust/lib/volume/mod.rs:15-16]().

### Volume Detection in `msb run`
The `-v` or `--volume` flag in `msb run` distinguishes between **bind mounts** and **named volumes**:
1. **Bind Mount**: Detected if the source path exists or starts with a path separator. Mounted via `PassthroughFs`.
2. **Named Volume**: Detected if the source matches a name in the volume database. Microsandbox resolves this to the managed path in `~/.microsandbox/volumes/` [sdk/rust/lib/volume/mod.rs:103-107]().

**Sources:** [sdk/rust/lib/volume/mod.rs:1-120](), [sdk/rust/lib/backend/volume.rs:32-192](), [crates/cli/lib/commands/list.rs:101-114]()

## Architecture Diagrams

### Image Pull & Registry Data Flow
This diagram maps the CLI commands to the underlying `microsandbox_image` crate entities and persistence layers.

```mermaid
graph TD
    subgraph "CLI Space [crates/cli/lib/commands/image.rs]"
        CLI_PULL["run_pull_inner"]
        CLI_LOGIN["run_login [registry.rs]"]
        CLI_LOAD["run_load"]
        UI_SPIN["ui::Spinner"]
    end

    subgraph "Code Entity Space [crates/image/lib/]"
        REGISTRY["Registry Struct [registry.rs]"]
        AUTH_RES["RegistryAuth Enum [auth.rs]"]
        CACHE["GlobalCache Struct [cache.rs]"]
        LOADER["load_archive [archive/docker.rs]"]
        PIPE["PullProgressSender [progress.rs]"]
    end

    subgraph "Persistence Space"
        KEYRING["OS Keyring"]
        CONFIG_JSON["config.json [RegistryAuthEntry]"]
        LAYERS["~/.microsandbox/cache/layers/"]
        DB["SQLite Metadata [Image::persist]"]
    end

    CLI_PULL --> REGISTRY
    CLI_PULL --> DB
    CLI_LOGIN --> KEYRING
    CLI_LOGIN --> CONFIG_JSON
    CLI_LOAD --> LOADER
    REGISTRY --> AUTH_RES
    AUTH_RES --> KEYRING
    REGISTRY --> CACHE
    CACHE --> LAYERS
    REGISTRY --> PIPE
    PIPE -.-> UI_SPIN
```
**Sources:** [crates/cli/lib/commands/image.rs:164-242](), [crates/cli/lib/commands/registry.rs:83-130](), [crates/image/lib/lib.rs:43-57](), [crates/cli/lib/ui.rs:64-91]()

### Volume Backend & Persistence Architecture
This diagram illustrates how the SDK `Volume` entities interact with backends and the database.

```mermaid
graph TD
    subgraph "SDK Entity Space [sdk/rust/lib/volume/]"
        VOL["Volume Struct"]
        VOL_HANDLE["VolumeHandle Struct"]
        VOL_BUILDER["VolumeBuilder"]
    end

    subgraph "Backend Space [sdk/rust/lib/backend/]"
        BE_TRAIT["VolumeBackend Trait"]
        LOCAL_BE["LocalBackend"]
        CLOUD_BE["CloudBackend"]
    end

    subgraph "Persistence Space"
        SQLITE["SQLite [volume_entity]"]
        VOL_DIR["~/.microsandbox/volumes/"]
    end

    VOL_BUILDER --> BE_TRAIT
    BE_TRAIT --> LOCAL_BE
    BE_TRAIT --> CLOUD_BE
    LOCAL_BE --> SQLITE
    LOCAL_BE --> VOL_DIR
    VOL --> BE_TRAIT
    VOL_HANDLE --> BE_TRAIT
```
**Sources:** [sdk/rust/lib/volume/mod.rs:52-120](), [sdk/rust/lib/backend/volume.rs:165-192](), [sdk/rust/lib/volume/mod.rs:33-36]()

## Command Summary Table

| Command | Subcommand | Description |
| :--- | :--- | :--- |
| `msb pull` | - | Pull an image from a registry [docs/cli/image-commands.mdx:8]() |
| `msb image` | `ls`, `rm`, `inspect`, `load`, `save`, `prune` | Manage cached OCI images [crates/cli/lib/commands/image.rs:31-54]() |
| `msb registry` | `login`, `logout`, `ls` | Manage registry authentication [crates/cli/lib/commands/registry.rs:32-42]() |
| `msb volume` | `create`, `ls`, `rm`, `inspect` | Manage persistent named volumes [sdk/rust/lib/volume/mod.rs:81-120]() |

**Sources:** [crates/cli/lib/commands/image.rs:31-54](), [crates/cli/lib/commands/registry.rs:32-42](), [sdk/rust/lib/volume/mod.rs:81-120]()

---

# Page: SSH Commands

# SSH Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/tests/ssh.rs](crates/cli/tests/ssh.rs)
- [docs/cli/ssh-commands.mdx](docs/cli/ssh-commands.mdx)
- [docs/sandboxes/ssh.mdx](docs/sandboxes/ssh.mdx)
- [docs/sdk/go/execution.mdx](docs/sdk/go/execution.mdx)
- [docs/sdk/go/images.mdx](docs/sdk/go/images.mdx)
- [docs/sdk/python/ssh.mdx](docs/sdk/python/ssh.mdx)
- [docs/sdk/rust/ssh.mdx](docs/sdk/rust/ssh.mdx)
- [docs/sdk/typescript/ssh.mdx](docs/sdk/typescript/ssh.mdx)
- [sdk/go/exec.go](sdk/go/exec.go)
- [sdk/go/exec_test.go](sdk/go/exec_test.go)
- [sdk/go/integration/exec_test.go](sdk/go/integration/exec_test.go)
- [sdk/go/native/microsandbox_go_ffi.h](sdk/go/native/microsandbox_go_ffi.h)

</details>



The `msb ssh` command group provides a high-performance, native SSH interface to microsandbox instances. Unlike traditional virtual machines, microsandbox does not run an SSH daemon (`sshd`) inside the guest. Instead, it implements the SSH protocol on the host side and bridges sessions directly to the sandbox's internal command and filesystem channels.

## Overview

The SSH subsystem allows users and external tools (like VS Code, `rsync`, or `sftp`) to interact with sandboxes using standard SSH workflows. This is achieved by:
1.  **Host-side SSH implementation**: The `msb` runtime speaks the SSH wire protocol using the `russh` library [sdk/rust/ssh.mdx:6-9]().
2.  **Channel Bridging**: SSH "shell" and "exec" requests are translated into `agentd` execution sessions [docs/sandboxes/ssh.mdx:7-9]().
3.  **SFTP Support**: SSH "subsystem" requests for SFTP are translated into `microsandbox-protocol` filesystem messages [docs/sandboxes/ssh.mdx:130-132]().

### Data Flow: SSH to Agent Relay

The following diagram illustrates how an SSH client connection is transformed into guest operations.

**SSH Bridge Architecture**
```mermaid
graph TD
    Client["External SSH/SFTP Client"] -- "SSH Protocol (TCP/Stdio)" --> MSB["msb ssh serve / connect"]
    
    subgraph "Host Runtime (msb)"
        SSH_Server["SSH Server (russh)"]
        SSH_Auth["PublicKey Auth (~/.microsandbox/ssh/authorized_keys)"]
        Bridge["SSH Session Bridge"]
        
        SSH_Server --> SSH_Auth
        SSH_Server --> Bridge
    end

    subgraph "MicroVM (Guest Agent)"
        Agent["agentd (PID 1)"]
        FS["Guest Filesystem"]
        Proc["Guest Processes"]
    end

    Bridge -- "Exec Request (CBOR)" --> Agent
    Bridge -- "FS Request (CBOR)" --> Agent
    Agent --> Proc
    Agent --> FS
```
Sources: [docs/sandboxes/ssh.mdx:7-14](), [docs/cli/ssh-commands.mdx:94-100]()

---

## Subcommand Reference

### msb ssh \<sandbox\>
Connects to a sandbox using an in-process native SSH client. If no command is provided, it starts an interactive shell [docs/cli/ssh-commands.mdx:10-18]().

*   **Behavior**: Auto-detects terminal settings from the host environment (`$TERM`) [sdk/rust/ssh.mdx:75-76]().
*   **Remote Commands**: If a command is provided after `--`, it executes that command through the sandbox shell [docs/cli/ssh-commands.mdx:24]().
*   **Collision Handling**: If a sandbox name collides with a subcommand (e.g., `serve`), use `msb ssh --name <sandbox>` [docs/cli/ssh-commands.mdx:23]().

### msb ssh authorize
Adds a public key to the microsandbox authorized keys file located at `~/.microsandbox/ssh/authorized_keys` [docs/cli/ssh-commands.mdx:42]().

*   **Flags**:
    *   `--file PATH`: Read one public key from a file [docs/cli/ssh-commands.mdx:38]().
    *   `--key KEY`: Read one public key from the flag value [docs/cli/ssh-commands.mdx:39]().
    *   `--stdin`: Read one public key from standard input [docs/cli/ssh-commands.mdx:40]().
*   **Security**: The authorized keys file is created with private permissions [docs/cli/ssh-commands.mdx:42]().

### msb ssh serve
Starts a TCP listener or a Stdio proxy that allows external SSH clients (like standard `ssh` or `sftp`) to connect to the sandbox [docs/cli/ssh-commands.mdx:44-52]().

*   **TCP Mode**: Listens on a local port (default: 2222). This allows tools like `scp` and `rsync` to work normally [docs/cli/ssh-commands.mdx:56-57]().
*   **Stdio Mode (`--stdio`)**: Used as a `ProxyCommand` in SSH configs. It communicates over stdin/stdout [docs/cli/ssh-commands.mdx:58]().
*   **Example ProxyCommand**:
    ```sshconfig
    Host my-sandbox.msb
      User root
      ProxyCommand msb ssh serve my-sandbox --stdio
    ```
*   **TCP Forwarding**: Supports local (`-L`) and dynamic (`-D`) forwarding. Forwarded connections originate inside the guest [docs/cli/ssh-commands.mdx:69]().

### msb ssh connect
An explicit alias for the native SSH client session [docs/cli/ssh-commands.mdx:79-82]().

---

## SDK Integration

The SSH subsystem is exposed across all SDKs via a dedicated `ssh()` namespace on the `Sandbox` or `SandboxHandle` objects.

### Code Entity Map
The following diagram maps the SDK and CLI concepts to the underlying implementation entities.

**Command to Entity Mapping**
```mermaid
classDiagram
    class SandboxSshOps {
        +connect() SshClient
        +server() SshServer
        +open_client() SshClient
    }
    class SshClient {
        +exec(command) SshOutput
        +attach() i32
        +sftp() SftpClient
        +close()
    }
    class SshServer {
        +serve(io_stream)
        +serve_connection()
    }
    class SftpClient {
        +read(path)
        +write(path, data)
        +close()
    }
    
    SandboxSshOps ..> SshClient : creates via connect()
    SandboxSshOps ..> SshServer : prepares via server()
    SshClient ..> SftpClient : opens via sftp()
```
Sources: [sdk/rust/ssh.mdx:31-35](), [sdk/rust/ssh.mdx:60-64](), [sdk/rust/ssh.mdx:171-175](), [sdk/typescript/ssh.mdx:24-32](), [sdk/python/ssh.mdx:23-27](), [sdk/go/exec.go:142-144]()

### Native SFTP via Agent Bridge
Microsandbox implements SFTP by intercepting SFTP subsystem requests and translating them into `microsandbox-protocol` filesystem operations.

| SDK Method | Description | Source |
| :--- | :--- | :--- |
| `client.exec()` | Run SSH exec and collect output | [sdk/typescript/ssh.mdx:130-132]() |
| `client.attach()` | Attach local TTY to interactive SSH shell | [sdk/typescript/ssh.mdx:169-171]() |
| `client.sftp()` | Open SFTP session over SSH connection | [sdk/typescript/ssh.mdx:201-205]() |
| `sftp.write()` | Write data to guest filesystem via SFTP | [sdk/rust/ssh.mdx:135-136]() |

### Session and State Management
*   **Host Keys**: A per-sandbox private key (`host_ed25519`) is created in the sandbox directory on the first `serve` call [docs/cli/ssh-commands.mdx:98]().
*   **Authorized Keys**: Public keys allowed to connect are stored in `<MSB_HOME>/ssh/authorized_keys` [docs/cli/ssh-commands.mdx:99]().
*   **In-Process Client**: Native `connect()` calls generate ephemeral Ed25519 client/host key pairs and authenticate over an internal stream [sdk/rust/ssh.mdx:75-76]().

Sources:
- `sdk/rust/ssh.mdx`
- `sdk/typescript/ssh.mdx`
- `sdk/python/ssh.mdx`
- `docs/cli/ssh-commands.mdx`
- `docs/sandboxes/ssh.mdx`
- `crates/cli/tests/ssh.rs`

---

# Page: Security Model

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [crates/agentd/lib/tls.rs](crates/agentd/lib/tls.rs)
- [crates/cli/lib/commands/modify.rs](crates/cli/lib/commands/modify.rs)
- [crates/network/lib/builder.rs](crates/network/lib/builder.rs)
- [crates/network/lib/config.rs](crates/network/lib/config.rs)
- [crates/network/lib/conn.rs](crates/network/lib/conn.rs)
- [crates/network/lib/dns/forwarder.rs](crates/network/lib/dns/forwarder.rs)
- [crates/network/lib/network.rs](crates/network/lib/network.rs)
- [crates/network/lib/policy/types.rs](crates/network/lib/policy/types.rs)
- [crates/network/lib/proxy.rs](crates/network/lib/proxy.rs)
- [crates/network/lib/secrets/config.rs](crates/network/lib/secrets/config.rs)
- [crates/network/lib/secrets/handler.rs](crates/network/lib/secrets/handler.rs)
- [crates/network/lib/tls/proxy.rs](crates/network/lib/tls/proxy.rs)
- [docs/networking/dns.mdx](docs/networking/dns.mdx)
- [docs/networking/overview.mdx](docs/networking/overview.mdx)
- [docs/networking/tls.mdx](docs/networking/tls.mdx)
- [docs/sdk/go/networking.mdx](docs/sdk/go/networking.mdx)
- [docs/sdk/python/networking.mdx](docs/sdk/python/networking.mdx)
- [docs/sdk/rust/networking.mdx](docs/sdk/rust/networking.mdx)
- [docs/sdk/typescript/networking.mdx](docs/sdk/typescript/networking.mdx)
- [sdk/python/microsandbox/types.py](sdk/python/microsandbox/types.py)
- [sdk/rust/lib/sandbox/modify.rs](sdk/rust/lib/sandbox/modify.rs)
- [sdk/rust/tests/domain_policy.rs](sdk/rust/tests/domain_policy.rs)
- [sdk/rust/tests/http_connect_secret.rs](sdk/rust/tests/http_connect_secret.rs)

</details>



Microsandbox is designed to execute **untrusted workloads** (AI agents, user-provided plugins, or automation scripts) while maintaining strict control over the host environment. The security model relies on hardware-level isolation supplemented by a defense-in-depth networking and filesystem stack.

## Trust Boundary

The microsandbox security model defines a clear boundary between the **Trusted Host** and the **Untrusted Guest**.

### The Isolation Hierarchy
1.  **Hardware Hypervisor (The Barrier)**: The strongest layer. On Linux, this is **KVM**; on macOS, it is **Hypervisor.framework** (HVF); on Windows, it is **WHP**. This ensures that the guest CPU and memory are physically isolated from the host [README.md:119-121]().
2.  **`msb_krun` / `libkrun` (The Monitor)**: A specialized VMM (Virtual Machine Monitor) that exposes a minimal set of `virtio` devices (console, network, files, disks) to the guest [README.md:32-37]().
3.  **Guest Agent (`agentd`)**: Runs as PID 1 inside the guest. While it is part of the microsandbox infrastructure, it operates within the untrusted boundary and communicates with the host via a restricted CBOR-based protocol over a serial channel.

### Trust Assumptions
*   **Host is Trusted**: The user's machine, the `msb` binary, and the SDKs are trusted.
*   **Guest is Untrusted**: Any code running inside the VM—even if running as `root`—is considered malicious. A "root" user inside the guest does **not** have root privileges on the host.
*   **Network is Untrusted**: Egress is denied by default to prevent data exfiltration or SSRF attacks [docs/networking/overview.mdx:9-11]().

### Conceptual Security Flow

```mermaid
graph TD
    subgraph "Trusted Host Space"
        SDK["SDK / CLI"]
        Runtime["crates/runtime (VmBuilder)"]
        NetStack["crates/network (smoltcp)"]
        SecretStore["Secret Handling (Host-only)"]
    end

    subgraph "Hardware Isolation Layer"
        Hypervisor["KVM / HVF / WHP"]
    end

    subgraph "Untrusted Guest Space"
        AgentD["crates/agentd (PID 1)"]
        UserCode["Untrusted AI Agent / Script"]
    end

    SDK --> Runtime
    Runtime -- "Spawns" --> Hypervisor
    Hypervisor -- "Encloses" --> AgentD
    AgentD -- "Executes" --> UserCode
    
    UserCode -- "Network Request" --> NetStack
    NetStack -- "Placeholder Swap" --> SecretStore
    SecretStore -- "Clean Request" --> Internet["Public Internet"]
```
**Sources:** [README.md:28-40](), [crates/network/lib/proxy.rs:159-188](), [docs/networking/overview.mdx:7-11]()

## Subsystem Overviews

The security model is implemented across three primary subsystems, each documented in detail on its respective child page.

### 1. Isolation Boundary & Hardening
The core of the sandbox is the microVM. Unlike containers which share the host kernel, microsandbox boots a dedicated kernel for every sandbox.
*   **Virtio Channels**: Communication is limited to specific virtio devices.
*   **Privilege Separation**: Root inside the guest is mapped to a non-privileged process on the host.
*   **Hardening**: Supports dropping Linux capabilities and read-only rootfs mounts.

For details, see [Isolation Boundary & Hardening](#5.1).

### 2. Network Defenses & Secret Handling
All networking is implemented via an in-process TCP/IP stack (`smoltcp`) on the host. The guest has no direct raw socket access to the host's physical network.
*   **Egress Filtering**: Denies private ranges, loopback, and cloud metadata (SSRF protection) by default [crates/network/lib/policy/types.rs:164-188]().
*   **DNS Interception**: Protects against DNS rebinding and TOCTOU attacks by pinning resolutions [docs/networking/dns.mdx:7-14]().
*   **Secret Substitution**: Secrets never enter the VM. The host scans outgoing traffic for placeholders and injects real credentials only when the destination host is verified [crates/network/lib/secrets/handler.rs:1-5]().

For details, see [Network Defenses & Secret Handling](#5.2).

### 3. Filesystem & Image Security
The filesystem model ensures that a sandbox can only see what it is explicitly granted.
*   **Private Root**: The guest rootfs is typically an OCI image or a specific local directory.
*   **Copy-on-Write (CoW)**: Writable layers are isolated per sandbox, ensuring one sandbox cannot corrupt the shared image cache.
*   **Mount Minimization**: Virtio-fs is used to provide fine-grained access to host directories with strict permission mapping.

For details, see [Filesystem & Image Security](#5.3).

## Security Entity Mapping

The following diagram maps high-level security concepts to the specific Rust entities and files that enforce them.

```mermaid
classDiagram
    class NetworkPolicy {
        +default_egress: Action
        +rules: Vec~Rule~
        evaluate_egress()
    }
    class SecretsHandler {
        +eligible_for_substitution: Vec
        substitute(data)
    }
    class DnsForwarder {
        +gateway_ips: HashSet
        forward(query)
    }
    class TlsProxyContext {
        +expected_sni: String
        +tls_state: TlsState
    }

    NetworkPolicy --|> "crates/network/lib/policy/types.rs"
    SecretsHandler --|> "crates/network/lib/secrets/handler.rs"
    DnsForwarder --|> "crates/network/lib/dns/forwarder.rs"
    TlsProxyContext --|> "crates/network/lib/tls/proxy.rs"

    style NetworkPolicy stroke-width:2px
    style SecretsHandler stroke-width:2px
```
**Sources:** [crates/network/lib/policy/types.rs:43-60](), [crates/network/lib/secrets/handler.rs:72-111](), [crates/network/lib/dns/forwarder.rs:84-109](), [crates/network/lib/tls/proxy.rs:41-54]()

## Out of Scope
*   **Side-Channel Attacks**: While hardware isolation is used, protection against advanced CPU side-channels (e.g., Spectre/Meltdown) depends on the host kernel and hardware mitigations.
*   **Host Resource Exhaustion**: While CPU and Memory limits can be set, extreme disk I/O or process spawning on the host side (outside the VM) by the SDK is the responsibility of the host OS.
*   **Image Integrity (Signatures)**: Currently, microsandbox verifies OCI images by digest but does not perform cryptographic signature verification (e.g., Cosign) by default.

---
**Next Steps:**
*   Learn about [Isolation Boundary & Hardening](#5.1)
*   Configure [Network Defenses & Secret Handling](#5.2)
*   Understand [Filesystem & Image Security](#5.3)

---

# Page: Isolation Boundary & Hardening

# Isolation Boundary & Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [crates/agentd/lib/handoff.rs](crates/agentd/lib/handoff.rs)
- [crates/agentd/lib/network.rs](crates/agentd/lib/network.rs)
- [crates/cli/lib/commands/create.rs](crates/cli/lib/commands/create.rs)
- [crates/cli/lib/sandbox_cmd.rs](crates/cli/lib/sandbox_cmd.rs)
- [crates/network/lib/addr.rs](crates/network/lib/addr.rs)
- [crates/network/lib/dns/common/config.rs](crates/network/lib/dns/common/config.rs)
- [crates/network/lib/dns/common/filter.rs](crates/network/lib/dns/common/filter.rs)
- [crates/network/lib/lib.rs](crates/network/lib/lib.rs)
- [crates/network/lib/policy/destination.rs](crates/network/lib/policy/destination.rs)
- [crates/network/lib/shared.rs](crates/network/lib/shared.rs)
- [crates/runtime/lib/lib.rs](crates/runtime/lib/lib.rs)
- [crates/runtime/lib/startup.rs](crates/runtime/lib/startup.rs)
- [crates/runtime/lib/vm.rs](crates/runtime/lib/vm.rs)

</details>



Microsandbox employs a defense-in-depth isolation model centered on hardware-assisted virtualization. Unlike container runtimes that share the host kernel, every microsandbox instance runs within a dedicated microVM with its own kernel, providing a robust boundary between untrusted guest code and the host system.

## Hardware Isolation Model

The primary isolation boundary is enforced by the hardware hypervisor. Microsandbox leverages platform-native hypervisors via `msb_krun` (a `libkrun`-based backend) [crates/runtime/lib/vm.rs:30-30]():

*   **Linux**: KVM (Kernel-based Virtual Machine).
*   **macOS**: Hypervisor.framework (Apple Silicon).
*   **Windows**: Windows Hypervisor Platform (WHP).

This boundary ensures that even if a guest process gains root privileges or exploits the guest kernel, it remains trapped within the VM's hardware-allocated memory and CPU context.

### The Host-Guest Channel Set
Interaction between the host and guest is restricted to a specific set of virtio channels defined during VM construction in `VmBuilder` [crates/runtime/lib/vm.rs:30-30]():

| Channel Type | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Console** | `AgentConsoleBackend` | Relays guest serial output to the host [crates/runtime/lib/vm.rs:38-38](). |
| **Network** | `NetWorker` / `smoltcp` | Provides an isolated TCP/IP stack; no bridge/tap devices on host [crates/network/lib/shared.rs:34-39](). |
| **Filesystem** | `virtio-fs` | Exposes specific host directories or OCI layers to the guest [crates/runtime/lib/vm.rs:21-24](). |
| **Block** | `virtio-blk` | Mounts disk images or writable overlay layers [crates/runtime/lib/vm.rs:197-200](). |

### Logical Data Flow: Hardware Boundary
This diagram illustrates how the `msb_krun` runtime bridges the host and guest while maintaining hardware enforcement.

Title: MicroVM Hardware Isolation Flow
```mermaid
graph TD
    subgraph "Host Space (Trusted)"
        [SDK_CLI] -- "Config" --> [VmBuilder]
        [VmBuilder] -- "Spawn" --> [msb_krun_Runtime]
        [msb_krun_Runtime] -- "virtio-fs" --> [Host_FS]
        [msb_krun_Runtime] -- "smoltcp" --> [Host_Network]
    end

    subgraph "Hypervisor Boundary (Hardware Enforced)"
        [msb_krun_Runtime] -- "KVM/HVF/WHP" --> [Guest_Hardware_Context]
    end

    subgraph "Guest Space (Untrusted)"
        [Guest_Hardware_Context] --> [Guest_Kernel]
        [Guest_Kernel] --> [agentd_PID_1]
        [agentd_PID_1] --> [Untrusted_Process]
    end

    style [Guest_Hardware_Context] stroke-dasharray: 5 5
```
Sources: [crates/runtime/lib/vm.rs:1-30](), [crates/network/lib/shared.rs:32-44](), [README.md:117-121]()

## In-Guest Privilege vs. Host Privilege

A fundamental security property of microsandbox is the decoupling of guest and host identities.
*   **Root inside is not root outside**: The user `root` (UID 0) inside the guest has no special privileges on the host. The `msb sandbox` process itself runs as a standard unprivileged user on the host [crates/cli/lib/sandbox_cmd.rs:1-5]().
*   **Filesystem Mapping**: Files exposed via `virtio-fs` use `PassthroughFs` with `HostPermissions` [crates/runtime/lib/vm.rs:21-24](). The guest's view of the filesystem is restricted to the specific mounts provided during `Sandbox.create()`.

## Hardening Options

Microsandbox provides several knobs to further tighten the security posture of a sandbox.

### 1. Network Hardening
By default, microsandbox uses a deny-by-default egress policy.
*   **SSRF & Rebind Protection**: The DNS forwarder and network stack explicitly block private IP ranges (e.g., `10.0.0.0/8`, `169.254.169.254`) to prevent Server-Side Request Forgery against host-local services or cloud metadata endpoints [crates/network/lib/dns/common/filter.rs:12-35]().
*   **Destination Grouping**: Egress is classified into groups like `Loopback`, `Private`, `Metadata`, and `Public`. Policies can be applied to allow or deny these groups specifically [crates/network/lib/policy/destination.rs:40-60]().

### 2. Filesystem Hardening
*   **Read-Only Mounts**: Mounts can be configured as read-only to prevent the guest from modifying host data.
*   **Isolated Writable Root**: Each sandbox receives a private writable overlay (usually an `ext4` image on `virtio-blk`). Changes made by the guest never propagate back to the shared OCI image cache [crates/runtime/lib/vm.rs:197-200]().
*   **Private Root**: The guest only sees the rootfs and explicitly mounted volumes. It has no visibility into the host's `/etc`, `/home`, or other sensitive paths.

### 3. Resource Constraints
Resource exhaustion is mitigated by strict hardware limits passed to the VMM:
*   **CPU Pinning**: `vcpus` and `max_vcpus` limit the number of logical cores the VM can consume [crates/cli/lib/sandbox_cmd.rs:68-77]().
*   **Memory Limits**: `memory_mib` and `max_memory_mib` define the physical RAM ceiling for the VM [crates/cli/lib/sandbox_cmd.rs:71-81]().

## Hardening Implementation: Network Classifier
The `addr_classify` function is the core of the network hardening logic, ensuring traffic is strictly categorized before policy enforcement.

Title: Network Destination Classification
```mermaid
graph TD
    [IpAddr] --> [addr_classify]
    [addr_classify] -- "169.254.169.254" --> [DestinationGroup::Metadata]
    [addr_classify] -- "127.0.0.1 / ::1" --> [DestinationGroup::Loopback]
    [addr_classify] -- "10.0.0.0/8 / fc00::/7" --> [DestinationGroup::Private]
    [addr_classify] -- "host.microsandbox.internal" --> [DestinationGroup::Host]
    [addr_classify] -- "Otherwise" --> [DestinationGroup::Public]

    subgraph "crates/network/lib/policy/destination.rs"
        [addr_classify]
        [matches_host]
        [is_metadata]
        [is_private]
    end
```
Sources: [crates/network/lib/policy/destination.rs:40-60](), [crates/network/lib/dns/common/filter.rs:12-35](), [crates/network/lib/lib.rs:35-39]()

## Security Configuration Summary

| Feature | Default State | Hardening Benefit |
| :--- | :--- | :--- |
| **Hypervisor** | Enabled | Hardware-level memory and CPU isolation. |
| **Rootfs** | Writable Overlay | Host OCI images remain immutable; guest changes are isolated. |
| **Metadata IP** | Blocked | Prevents SSRF against AWS/GCP/Azure credentials [crates/network/lib/policy/destination.rs:115-123](). |
| **Private Ranges** | Blocked | Prevents guest from scanning the host's local network [crates/network/lib/dns/common/filter.rs:13-22](). |
| **DNS Rebinding** | Protected | Blocks DNS responses pointing to private/loopback IPs [crates/network/lib/dns/common/filter.rs:1-4](). |

Sources: [crates/runtime/lib/vm.rs:1-61](), [crates/cli/lib/sandbox_cmd.rs:112-212](), [crates/network/lib/policy/destination.rs:28-60](), [crates/network/lib/dns/common/filter.rs:12-35]()

---

# Page: Network Defenses & Secret Handling

# Network Defenses & Secret Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentd/lib/tls.rs](crates/agentd/lib/tls.rs)
- [crates/cli/lib/commands/modify.rs](crates/cli/lib/commands/modify.rs)
- [crates/image/lib/registry/builder.rs](crates/image/lib/registry/builder.rs)
- [crates/network/lib/builder.rs](crates/network/lib/builder.rs)
- [crates/network/lib/config.rs](crates/network/lib/config.rs)
- [crates/network/lib/conn.rs](crates/network/lib/conn.rs)
- [crates/network/lib/dns/forwarder.rs](crates/network/lib/dns/forwarder.rs)
- [crates/network/lib/network.rs](crates/network/lib/network.rs)
- [crates/network/lib/policy/types.rs](crates/network/lib/policy/types.rs)
- [crates/network/lib/proxy.rs](crates/network/lib/proxy.rs)
- [crates/network/lib/secrets/config.rs](crates/network/lib/secrets/config.rs)
- [crates/network/lib/secrets/handler.rs](crates/network/lib/secrets/handler.rs)
- [crates/network/lib/tls/certgen.rs](crates/network/lib/tls/certgen.rs)
- [crates/network/lib/tls/proxy.rs](crates/network/lib/tls/proxy.rs)
- [crates/network/lib/tls/state.rs](crates/network/lib/tls/state.rs)
- [docs/networking/dns.mdx](docs/networking/dns.mdx)
- [docs/networking/overview.mdx](docs/networking/overview.mdx)
- [docs/networking/tls.mdx](docs/networking/tls.mdx)
- [docs/sdk/go/networking.mdx](docs/sdk/go/networking.mdx)
- [docs/sdk/python/networking.mdx](docs/sdk/python/networking.mdx)
- [docs/sdk/rust/networking.mdx](docs/sdk/rust/networking.mdx)
- [docs/sdk/typescript/networking.mdx](docs/sdk/typescript/networking.mdx)
- [sdk/python/microsandbox/types.py](sdk/python/microsandbox/types.py)
- [sdk/rust/lib/sandbox/modify.rs](sdk/rust/lib/sandbox/modify.rs)
- [sdk/rust/tests/domain_policy.rs](sdk/rust/tests/domain_policy.rs)
- [sdk/rust/tests/http_connect_secret.rs](sdk/rust/tests/http_connect_secret.rs)

</details>



Microsandbox implements a multi-layered network security subsystem designed to prevent common microVM escape vectors, such as Server-Side Request Forgery (SSRF) and DNS rebinding, while providing a secure mechanism for injecting credentials without exposing them to the untrusted guest filesystem or memory.

## Network Defense Model

The network stack, implemented in `crates/network`, uses an in-process TCP/IP stack (`smoltcp`) to intercept and evaluate every packet before it leaves the host environment. This allows for granular control over egress traffic, even when the guest has root privileges.

### Egress Filtering & Private Ranges
By default, microsandbox follows a "Public Only" egress model. Traffic to the following groups is denied unless explicitly permitted by a `NetworkPolicy`:
*   **Private Ranges**: RFC 1918, RFC 4193 (ULA), and CGN ranges [crates/network/lib/policy/types.rs:179-180]().
*   **Loopback**: The sandbox's own loopback is allowed, but the host's loopback is blocked [crates/network/lib/policy/types.rs:177-178]().
*   **Link-Local**: `169.254.0.0/16` and `fe80::/10` [crates/network/lib/policy/types.rs:183-185]().
*   **Cloud Metadata**: Explicitly blocked at `169.254.169.254` to prevent credential theft in cloud environments [crates/network/lib/policy/types.rs:188-191]().

### DNS Interception & Rebinding Protection
All DNS queries are intercepted by a host-side forwarder [crates/network/lib/dns/forwarder.rs:7-15](). 
*   **Rebinding Protection**: The forwarder inspects upstream responses. If a query for a public domain returns a private IP address, the response is rejected unless an explicit policy rule allows that specific private destination [docs/networking/dns.mdx:28-29]().
*   **Policy Gating**: DNS queries are themselves treated as egress actions. A query for `evil.com` will be denied if a `Domain` or `DomainSuffix` deny rule exists for that name [docs/networking/dns.mdx:18-24]().
*   **NXDOMAIN Synthesis**: When a domain is blocked, the forwarder synthesizes an `NXDOMAIN` response locally, preventing the query from ever reaching an upstream resolver [crates/network/lib/dns/forwarder.rs:15-17]().

### SSRF & TOCTOU Defenses
To prevent Time-of-Check Time-of-Use (TOCTOU) attacks where a guest resolves a domain to a safe IP and then immediately switches it to a malicious one, microsandbox pins resolved hostnames. The `SharedState` maintains a cache that maps IPs to the hostnames that resolved to them [crates/network/lib/dns/forwarder.rs:54-61](). Subsequent TCP connections to that IP are validated against the domain rules using this cached association [crates/network/lib/proxy.rs:198-202]().

### Egress Evaluation Flow

The following diagram illustrates how an outbound connection is evaluated against the `NetworkPolicy`.

**Data Flow: Outbound TCP Connection Evaluation**
```mermaid
graph TD
    Guest["Guest App"] -- "SYN Packet" --> Smol["smoltcp Stack"]
    Smol -- "TCP Proxy" --> Peek["SNI Peeking / Hostname Resolution"]
    Peek -- "Evaluation" --> Policy{"NetworkPolicy::evaluate_egress"}
    
    subgraph Evaluator ["crates/network/lib/policy/evaluator.rs"]
        Policy -- "Match Rule" --> Action["Allow / Deny"]
        Action -- "Deny" --> RST["Send TCP RST to Guest"]
        Action -- "Allow" --> Upstream["Connect Upstream (Tokio)"]
    end
    
    Upstream -- "Established" --> Secrets["SecretsHandler (if intercepted)"]
    Secrets -- "Plaintext Scan" --> Final["Real Server"]
```
Sources: [crates/network/lib/proxy.rs:193-202](), [crates/network/lib/policy/types.rs:36-42](), [crates/network/lib/conn.rs:19-25]()

---

## Secret Handling Model

Microsandbox uses a "Placeholder Substitution" model for secrets. Credentials never enter the microVM's memory or disk. Instead, the guest uses a unique placeholder string, which the host-side proxy replaces with the real secret at the network boundary.

### Placeholder Substitution
When a secret is configured via the SDK, a UUID-based placeholder is generated.
1.  **Environment Injection**: The placeholder (e.g., `MSB_SECRET_XYZ_...`) is injected into the guest's environment variables [crates/network/lib/secrets/config.rs:15-20]().
2.  **Plaintext Scanning**: For TLS-intercepted connections, the `SecretsHandler` scans the decrypted stream for these placeholders [crates/network/lib/secrets/handler.rs:1-4]().
3.  **Substitution**: If the destination host is in the secret's `allowed-hosts` list, the placeholder is replaced with the actual credential (e.g., an API key) before the data is re-encrypted and sent to the server [crates/network/lib/secrets/handler.rs:72-76]().

### Protocol Support
The `SecretsHandler` provides deep inspection for several protocols to ensure `Content-Length` and `HPACK` headers remain valid after substitution:
*   **HTTP/1.1**: Buffers headers and bodies to update `Content-Length` if the substituted secret differs in size from the placeholder [crates/network/lib/secrets/handler.rs:27-28]().
*   **HTTP/2**: Decodes HPACK header blocks and re-encodes them to handle secrets in headers [crates/network/lib/secrets/handler.rs:38-42]().
*   **Generic TCP**: Scans the byte stream using a sliding window for non-HTTP protocols [crates/network/lib/secrets/handler.rs:91-94]().

### Violation Actions
If a guest attempts to send a secret placeholder to a host that is *not* on the `allowed-hosts` list, the `ViolationPolicy` determines the outcome:
*   **Block**: The specific write containing the placeholder is dropped.
*   **BlockAndLog**: The write is dropped, and a security event is logged to the host.
*   **BlockAndTerminate**: The entire sandbox is immediately killed [sdk/python/microsandbox/types.py:98-102]().

### Secret Injection Architecture

This diagram bridges the SDK configuration to the runtime enforcement entities.

**Entity Map: Secret Injection & Substitution**
```mermaid
graph LR
    SDK["SDK: SecretBuilder"] -- "Defines" --> SEntry["SecretEntry"]
    SEntry -- "Stored in" --> SConfig["SecretsConfig"]
    
    subgraph HostRuntime ["crates/network/lib/secrets/"]
        SConfig -- "Used by" --> SHandler["SecretsHandler"]
        SHandler -- "inspects" --> TLSProxy["TlsProxy (MITM)"]
    end
    
    subgraph GuestVM ["MicroVM"]
        Env["ENV: API_KEY=MSB_PLACEHOLDER_123"]
    end
    
    Env -- "Traffic" --> TLSProxy
    TLSProxy -- "Matches SNI" --> SHandler
    SHandler -- "If Host Allowed" --> Replace["Replace MSB_PLACEHOLDER_123 -> REAL_KEY"]
```
Sources: [crates/network/lib/secrets/handler.rs:72-85](), [crates/network/lib/secrets/config.rs:15-20](), [sdk/python/microsandbox/types.py:105-111]()

---

## Implementation Details

### Key Components

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `NetworkPolicy` | [crates/network/lib/policy/types.rs:43-60]() | Stores ordered rules and default actions. |
| `DnsForwarder` | [crates/network/lib/dns/forwarder.rs:84-109]() | Handles query routing, domain blocking, and rebind protection. |
| `TlsProxy` | [crates/network/lib/tls/proxy.rs:41-54]() | Manages MITM termination and re-origination. |
| `SecretsHandler` | [crates/network/lib/secrets/handler.rs:72-111]() | Implements the substitution logic and HTTP/2 framing awareness. |
| `ProxyConnectState` | [crates/network/lib/conn.rs:19-25]() | Tracks connection status to differentiate between policy drops and upstream failures. |

### TLS Interception Proxy
For secret substitution and domain-level filtering of encrypted traffic, microsandbox employs a transparent TLS proxy.
*   **CA Generation**: A unique CA is generated per user/installation and stored in `~/.microsandbox/tls` [crates/network/lib/tls/state.rs:95-99]().
*   **Dynamic Certs**: The proxy generates leaf certificates on-the-fly for requested SNI hostnames, signed by the internal CA [crates/network/lib/tls/state.rs:128-149]().
*   **Bypass**: Specific domains (e.g., for certificate pinning or performance) can be configured to bypass interception, resulting in a raw TCP splice [crates/network/lib/tls/state.rs:152-157]().

Sources: [crates/network/lib/tls/proxy.rs:173-187](), [crates/network/lib/tls/state.rs:29-45](), [crates/network/lib/secrets/handler.rs:1-4]().

---

# Page: Filesystem & Image Security

# Filesystem & Image Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/filesystem/lib/backends/passthroughfs/unix/dir_ops.rs](crates/filesystem/lib/backends/passthroughfs/unix/dir_ops.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs](crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/inode.rs](crates/filesystem/lib/backends/passthroughfs/unix/inode.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/tests/test_corrupt_xattr.rs](crates/filesystem/lib/backends/passthroughfs/unix/tests/test_corrupt_xattr.rs)
- [crates/filesystem/lib/backends/passthroughfs/unix/tests/test_dir_ops.rs](crates/filesystem/lib/backends/passthroughfs/unix/tests/test_dir_ops.rs)
- [crates/image/lib/cache/mod.rs](crates/image/lib/cache/mod.rs)
- [crates/image/lib/cache/store.rs](crates/image/lib/cache/store.rs)
- [crates/image/lib/erofs/reader.rs](crates/image/lib/erofs/reader.rs)
- [crates/image/lib/registry/client.rs](crates/image/lib/registry/client.rs)

</details>



This page documents the microsandbox filesystem security model and image supply chain. The system is designed to provide hardware-isolated microVMs with a private, immutable root filesystem derived from OCI images, complemented by an isolated writable layer and verified image delivery.

## Filesystem Isolation Model

The microsandbox filesystem architecture relies on a "Private Root" principle. Each sandbox is initialized with a root filesystem that is entirely private to that instance, ensuring that guest processes can only see the contents of their assigned image and explicitly defined mounts.

### Key Components

*   **Isolated Writable Root**: Every sandbox utilizes a per-instance Copy-on-Write (CoW) layer (typically an `upper.ext4` image). This layer captures all modifications made by the guest and is never shared between sandboxes or with the host's global cache [crates/runtime/lib/builder.rs:1-50]().
*   **Mount Minimization**: The guest sees a minimal set of virtio-fs mounts. By default, only the root filesystem is mounted. Additional host directories or volumes must be explicitly configured via `MountBuilder` [crates/filesystem/lib/backends/passthroughfs/unix/dir_ops.rs:16-22]().
*   **Private Inode Namespace**: The `PassthroughFs` backend maintains an internal inode table that maps guest-visible inodes to host file descriptors. This mapping is local to the sandbox process, preventing inode leakage between instances [crates/filesystem/lib/backends/passthroughfs/unix/inode.rs:1-18]().

### Directory Snapshotting
To prevent stable handle leakage and ensure consistency during directory enumeration, microsandbox implements point-in-time snapshotting for directory handles. When a guest calls `readdir`, the backend captures the directory state and serves subsequent reads from that stable snapshot [crates/filesystem/lib/backends/passthroughfs/unix/dir_ops.rs:3-7]().

```mermaid
graph TD
    subgraph "Guest Space (MicroVM)"
        G_FS["Guest VFS"]
        G_PROC["Agentd / PID 1"]
    end

    subgraph "Host Space (microsandbox runtime)"
        V_FS["virtio-fs Device"]
        P_FS["PassthroughFs (crates/filesystem)"]
        I_TAB["InodeTable (Internal)"]
        D_SNAP["DirSnapshot (Point-in-time)"]
    end

    G_PROC --> G_FS
    G_FS -->|"FUSE Request"| V_FS
    V_FS --> P_FS
    P_FS --> I_TAB
    P_FS --> D_SNAP
    I_TAB -->|"open_inode_fd"| H_FILES["Host Filesystem"]
```
Sources: [crates/filesystem/lib/backends/passthroughfs/unix/dir_ops.rs:3-15](), [crates/filesystem/lib/backends/passthroughfs/unix/inode.rs:1-18]()

## Image Supply Chain & Security

Microsandbox manages OCI images through a structured pipeline that emphasizes content integrity and isolation from the host's primary container runtime (e.g., Docker/Podman).

### Image Verification & Integrity
*   **Digest Verification**: The system identifies images by their immutable content digests. When pulling or loading an image, microsandbox verifies that the downloaded layers match the manifest digests [crates/image/lib/registry/client.rs:63-69]().
*   **No Signature Checking**: Currently, the system focuses on digest-based integrity. It does not perform OCI signature verification (e.g., Cosign) by default.
*   **Content-Addressable Storage**: All layers are stored in a `GlobalCache` keyed by their `diff_id`. This ensures that if multiple sandboxes use the same base image layer, they reference the same immutable EROFS artifact on the host [crates/image/lib/cache/store.rs:41-55]().

### Global Cache Layout
The `GlobalCache` is located at `~/.microsandbox/cache/` and uses the following structure to maintain isolation and integrity:

| Directory | Purpose | Keyed By |
| :--- | :--- | :--- |
| `layers/` | Per-layer EROFS images | `diff_id` |
| `fsmeta/` | Merged filesystem metadata | `manifest_digest` |
| `manifests/` | Image Config and Manifest JSON | `sha256(image_ref)` |
| `tmp/` | Partial downloads and work dirs | Random/Blob ID |

Sources: [crates/image/lib/cache/store.rs:19-32](), [crates/image/lib/cache/store.rs:41-55]()

## Image Materialization Pipeline

When an image is pulled, it undergoes "materialization" where compressed OCI layers are converted into EROFS (Enhanced Read-Only File System) images. This format is chosen for its high performance and built-in support for immutable metadata.

```mermaid
graph LR
    REG["OCI Registry"] -->|"Pull Layers"| BLOB["Compressed Tarballs"]
    BLOB -->|"Verification"| DIGEST["Digest Check"]
    DIGEST -->|"Materialize"| EROFS["EROFS Artifacts"]
    EROFS -->|"GlobalCache"| CACHE["~/.microsandbox/cache/layers/"]
    
    subgraph "Registry Client (crates/image)"
        R_CLIENT["Registry::pull"]
        R_PIPE["LayerPipeline"]
    end
    
    R_CLIENT --> R_PIPE
    R_PIPE --> EROFS
```
Sources: [crates/image/lib/registry/client.rs:55-61](), [crates/image/lib/registry/client.rs:172-179](), [crates/image/lib/cache/store.rs:111-138]()

### Security Controls in Materialization
1.  **Strict EROFS Reader**: The internal EROFS reader only supports a safe subset of the specification (extended inodes, no compression, no chunks), reducing the attack surface for malicious image artifacts [crates/image/lib/erofs/reader.rs:1-8]().
2.  **Locking**: Exclusive flocking is used during materialization to prevent TOCTOU (Time-of-Check Time-of-Use) attacks where one process might attempt to use a partially written layer [crates/image/lib/cache/store.rs:45-55]().
3.  **Whiteout Handling**: The system correctly handles OCI whiteout files (`.wh.`) during the merge process, ensuring that deleted files in upper layers are truly inaccessible to the guest microVM [crates/image/lib/erofs/reader.rs:45-50]().

## Snapshot Integrity

Snapshots in microsandbox capture the state of a running microVM's writable layer. 

*   **Isolated Upper Layer**: The writable state is stored in an `upper.ext4` file. When a snapshot is created, this file is frozen and packaged with a `SnapshotManifest`.
*   **Manifest Pinning**: The `SnapshotManifest` pins the exact base image digest. If the base image is deleted or modified, the snapshot will refuse to boot unless the exact digest is recovered, preventing state drift [crates/image/lib/registry/client.rs:161-170]().
*   **Sparse File Preservation**: To minimize host disk usage and improve performance, snapshot archives preserve "holes" in sparse files (like the ext4 image), ensuring that security-sensitive metadata remains intact without bloating the artifact size.

## Write Access & Quotas

For writable mounts (Volumes or PassthroughFS), microsandbox implements several host-side protections:

*   **Quota Enforcement**: The `PassthroughFs` backend can enforce size limits. It charges the quota before a write is performed by checking the projected file size against the baseline [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs:149-152]().
*   **Privilege Stripping**: When `HANDLE_KILLPRIV_V2` is negotiated, the filesystem automatically strips `SUID` and `SGID` bits upon file truncation or modification. This prevents a guest from creating or modifying setuid binaries that could be exploited if the mount is shared [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs:73-88]().
*   **Xattr Security**: If extended attributes are enabled, microsandbox uses a specific `OVERRIDE_XATTR_KEY` to store metadata (like synthetic ownership). Corruption of these attributes results in an `EIO` (I/O Error) rather than falling back to unsafe defaults [crates/filesystem/lib/backends/passthroughfs/unix/tests/test_corrupt_xattr.rs:44-58]().

Sources: [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs:128-140](), [crates/filesystem/lib/backends/passthroughfs/unix/file_ops.rs:156-168](), [crates/filesystem/lib/backends/passthroughfs/unix/tests/test_corrupt_xattr.rs:4-10]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sdk/overview.mdx](docs/sdk/overview.mdx)
- [examples/python/README.md](examples/python/README.md)
- [examples/rust/README.md](examples/rust/README.md)
- [examples/typescript/README.md](examples/typescript/README.md)
- [examples/typescript/net-basic/package.json](examples/typescript/net-basic/package.json)
- [examples/typescript/net-dns/main.ts](examples/typescript/net-dns/main.ts)
- [examples/typescript/net-dns/package.json](examples/typescript/net-dns/package.json)
- [examples/typescript/net-policy/package.json](examples/typescript/net-policy/package.json)
- [examples/typescript/net-ports/package.json](examples/typescript/net-ports/package.json)
- [examples/typescript/net-secrets/package.json](examples/typescript/net-secrets/package.json)
- [examples/typescript/net-tls/package.json](examples/typescript/net-tls/package.json)
- [examples/typescript/root-bind/package.json](examples/typescript/root-bind/package.json)
- [examples/typescript/root-block/package.json](examples/typescript/root-block/package.json)
- [examples/typescript/root-oci/package.json](examples/typescript/root-oci/package.json)
- [sdk/rust/README.md](sdk/rust/README.md)

</details>



The `examples/` directory provides a comprehensive suite of demonstrations for the **Rust**, **TypeScript**, **Python**, and **Go** SDKs. These examples serve as functional integration tests and templates for common patterns such as OCI image booting, persistent volumes, and advanced network security policies.

### Prerequisites

Before running examples that utilize local Alpine Linux images or disk images (like `root-bind` or `root-block`), you must initialize the git submodules to populate the necessary assets [examples/rust/README.md:7-7]().

```bash
git submodule update --init --recursive
```

Specific submodules are mapped to example paths, such as `rootfs-alpine` for bind mounts and `qcow2-alpine` for block devices [examples/typescript/README.md:7-7]().

### Execution

Each example is organized into feature-specific directories. The setup and execution commands vary by language:

| Language | How to Run | Requirement |
| :--- | :--- | :--- |
| **Rust** | `cargo run -p <example-name>` | Rust toolchain (2024 edition) [examples/rust/README.md:5-14]() |
| **TypeScript** | `cd examples/typescript/<name> && npm install && npm start` | Node.js >= 22 [examples/typescript/README.md:5-22]() |
| **Python** | `uv run --project sdk/python python examples/python/<name>/main.py` | Python 3.10+, `uv`, `maturin` [examples/python/README.md:5-26]() |
| **Go** | `cd sdk/go/examples/<name> && go run .` | Go 1.22+, CGO enabled [sdk/go/README.md:27-31]() |

For Rust, each example is a standalone binary crate in the workspace [examples/rust/README.md:11-15](). For TypeScript, each example is a standalone Node.js project using `tsx` for execution [examples/typescript/root-oci/package.json:7-13]().

---

### Example Categories

The examples are broadly categorized into two main areas: filesystem/lifecycle management and networking/security.

#### Rootfs & Volume Examples
These examples demonstrate the various ways to provide a root filesystem to a microVM and how to persist data across sandbox restarts.

*   **Root Sources**: Demonstrates booting from OCI images (`root-oci`), local directories (`root-bind`), or QCOW2 disk images (`root-block`) [examples/rust/README.md:30-32]().
*   **Rootfs Patching**: Shows how to use the `Patch` API to modify the filesystem (e.g., creating directories, writing files) before the VM starts [examples/rust/README.md:33-33]().
*   **Persistent Volumes**: Demonstrates the "Writer/Reader" pattern where one sandbox writes data to a named volume and another retrieves it [examples/typescript/README.md:42-42]().
*   **Disk Volumes**: Shows mounting `.qcow2` or `.raw` images at arbitrary guest paths [examples/typescript/README.md:43-43]().

For details, see [Rootfs & Volume Examples](#6.1).

#### Networking, Filesystem & Advanced Examples
These examples cover the in-process networking stack powered by `smoltcp`, including interception and security features, as well as streaming APIs and lifecycle handoffs.

*   **Connectivity & Policies**: Basic outbound HTTP/DNS connectivity (`net-basic`) and restricting traffic using `NetworkPolicy` presets (`net-policy`) [examples/rust/README.md:41-43]().
*   **Interception**: Transparent DNS blocking (`net-dns`), port publishing (`net-ports`), and TLS interception for inspecting encrypted traffic (`net-tls`) [examples/typescript/README.md:49-53]().
*   **Secret Injection**: Demonstrates secret placeholder substitution to prevent sensitive data from entering the VM [examples/typescript/net-secrets/package.json:1-15]().
*   **Streaming & Shell**: Streaming large file reads (`fs-read-stream`), resource metrics (`metrics-stream`), and interactive PTY shell attachment (`shell-attach`) [examples/rust/README.md:38-40]().
*   **Advanced Lifecycle**: Demonstrates forking a new sandbox from a captured snapshot (`snapshot-fork`) and handing PID 1 off to an init system like systemd (`init-handoff`) [examples/typescript/README.md:41-44]().

For details, see [Networking, Filesystem & Advanced Examples](#6.2).

---

### System Mapping: Example to SDK Flow

The following diagram illustrates how an example (e.g., `metrics-stream`) interacts with the SDK and the underlying `agentd` inside the MicroVM.

**Natural Language to Code Entity Space: Execution Flow**

```mermaid
graph TD
    subgraph "Host (SDK Space)"
        A["Example: main.ts / main.rs / main.go"] -- "uses" --> B["SandboxBuilder / CreateSandbox"]
        B -- "calls" --> C["create() / CreateSandbox()"]
        C -- "spawns" --> D["msb_krun / VmBuilder"]
    end

    subgraph "MicroVM (Guest Space)"
        D -- "boots" --> E["agentd (PID 1)"]
        E -- "collects" --> F["/proc stats"]
    end

    A -- "metrics_stream() / MetricsStream()" --> G["MetricsStream"]
    G -- "polls" --> E
    F -- "Data" --> E
    E -- "CBOR Protocol" --> G
```

**Sources:**
- [docs/sdk/overview.mdx:35-114]()
- [examples/rust/README.md:39-39]()
- [examples/typescript/README.md:46-46]()

---

### Directory Structure

The `examples/` directory is mirrored across languages to ensure feature parity.

**Natural Language to Code Entity Space: Repository Layout**

```mermaid
graph LR
    subgraph "examples/"
        direction TB
        subgraph "rust/"
            R_OCI["root-oci"]
            R_NET["net-dns"]
            R_MET["metrics-stream"]
            R_SNAP["snapshot-fork"]
        end

        subgraph "typescript/"
            T_OCI["root-oci"]
            T_NET["net-dns"]
            T_MET["metrics-stream"]
            T_SNAP["snapshot-fork"]
        end

        subgraph "python/"
            P_OCI["root-oci"]
            P_NET["net-dns"]
            P_MET["metrics-stream"]
            P_SNAP["snapshot-fork"]
        end

        subgraph "go/"
            G_OCI["root-oci"]
            G_NET["net-dns"]
            G_MET["metrics-stream"]
            G_SNAP["snapshot-fork"]
        end
    end

    R_OCI -. "Equivalent API" .-> T_OCI
    T_OCI -. "Equivalent API" .-> P_OCI
    P_OCI -. "Equivalent API" .-> G_OCI
    R_NET -. "Equivalent API" .-> T_NET
    R_MET -. "Equivalent API" .-> G_MET
    R_SNAP -. "Equivalent API" .-> T_SNAP
```

**Sources:**
- [examples/rust/README.md:27-46]()
- [examples/typescript/README.md:33-53]()
- [examples/typescript/net-dns/package.json:1-15]()
- [examples/typescript/root-bind/package.json:1-15]()

---

# Page: Rootfs & Volume Examples

# Rootfs & Volume Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/typescript/net-basic/package.json](examples/typescript/net-basic/package.json)
- [examples/typescript/net-dns/package.json](examples/typescript/net-dns/package.json)
- [examples/typescript/net-policy/package.json](examples/typescript/net-policy/package.json)
- [examples/typescript/net-ports/package.json](examples/typescript/net-ports/package.json)
- [examples/typescript/net-secrets/package.json](examples/typescript/net-secrets/package.json)
- [examples/typescript/net-tls/package.json](examples/typescript/net-tls/package.json)
- [examples/typescript/root-bind/package.json](examples/typescript/root-bind/package.json)
- [examples/typescript/root-block/package.json](examples/typescript/root-block/package.json)
- [examples/typescript/root-oci/package.json](examples/typescript/root-oci/package.json)
- [examples/typescript/rootfs-patch/package.json](examples/typescript/rootfs-patch/package.json)
- [examples/typescript/volume-disk/package.json](examples/typescript/volume-disk/package.json)
- [examples/typescript/volume-named/package.json](examples/typescript/volume-named/package.json)

</details>



This page details the various methods for providing a root filesystem (rootfs) to a microsandbox microVM and managing persistent data using volumes. Microsandbox supports booting from OCI images, local directories, and block device images, as well as applying pre-boot patches and mounting persistent named volumes.

## Rootfs Sources

Microsandbox utilizes the `RootfsSource` enum to determine how the guest's primary filesystem is constructed. This configuration is typically passed via the `SandboxBuilder::image()` method in Rust, the `image` property in the TypeScript `Sandbox.create()` options, or the `image` argument in Python.

### 1. OCI Image (`root-oci`)
The most common source is an OCI-compliant container image. Microsandbox pulls the image, extracts layers into a content-addressable `GlobalCache`, and uses `OverlayFs` to create a copy-on-write (CoW) view for the VM.

*   **Implementation**: The `SandboxBuilder` resolves the image string (e.g., `"alpine"`) into an OCI source.
*   **TypeScript Example**: [examples/typescript/root-oci/package.json:1-15]()
*   **Data Flow**: `Image` -> `RegistryClient` -> `GlobalCache` -> `OverlayFs` -> `virtio-fs`.

### 2. Bind Mount (`root-bind`)
This source uses a local directory on the host as the root filesystem. This is particularly useful for development or when using a pre-extracted rootfs (like the `rootfs-alpine` submodule).

*   **Implementation**: Uses a path string that points to a directory.
*   **TypeScript Example**: [examples/typescript/root-bind/package.json:1-15]()
*   **Backend**: Powered by `PassthroughFs`, which maps host directory operations directly to the guest via `virtio-fs`.

### 3. Block Device (`root-block`)
Microsandbox can boot from a raw or QCOW2 disk image. Unlike the other sources that use `virtio-fs` (file-level sharing), this uses `virtio-blk` (block-level sharing). The guest kernel mounts the filesystem directly from the virtual block device.

*   **Implementation**: Uses `Image.disk(path, fstype)` in the SDKs.
*   **TypeScript Example**: [examples/typescript/root-block/package.json:1-15]()
*   **Format Support**: Supports `QCOW2`, `Raw`, and `VMDK`.

### Rootfs Initialization Flow
Title: Rootfs Resolution and Mount Logic
```mermaid
graph TD
    subgraph "Host Space"
        SB["Sandbox::create()"]
        RS["RootfsSource Resolution"]
        GC["GlobalCache (OCI Layers)"]
        PF["PassthroughFs (Local Dir)"]
        BI["Block Image (QCOW2/Raw)"]
    end

    subgraph "MicroVM (Guest)"
        K["Kernel Boot"]
        A["agentd (PID 1)"]
        VFS["virtio-fs mount (/)"]
        VB["virtio-blk mount (/)"]
    end

    SB --> RS
    RS -- "OCI Image" --> GC
    RS -- "Bind Path" --> PF
    RS -- "Image.disk()" --> BI

    GC --> VFS
    PF --> VFS
    BI --> VB
    VFS --> A
    VB --> A
```
Sources: [examples/typescript/root-oci/package.json:10-10](), [examples/typescript/root-bind/package.json:10-10](), [examples/typescript/root-block/package.json:10-10]()

---

## Rootfs Patching (`rootfs-patch`)

The `rootfs-patch` feature allows users to modify the filesystem *after* the rootfs source is prepared but *before* the VM starts. This is ideal for injecting configuration files or credentials without modifying the base image.

### Patch Operations
The `Patch` class (Python/TS) or enum (Rust) defines several operations:
*   **Text**: Write a string to a file (optionally replacing existing content).
*   **Mkdir**: Create directories with specific permissions.
*   **Append**: Append text to an existing file (e.g., `/etc/hosts`).

### Execution Order
1.  The `RootfsSource` is initialized (e.g., the `OverlayFs` is created).
2.  The `SandboxBuilder` iterates through the provided `patches`.
3.  Each patch is applied to the filesystem handle before the VM is launched.

Sources: [examples/typescript/rootfs-patch/package.json:1-15]()

---

## Persistent Named Volumes (`volume-named`)

Volumes provide persistence across sandbox lifecycles. While the rootfs is typically ephemeral (changes are lost when the sandbox is deleted), a `Volume` persists on the host.

### Key Components
*   **Volume.create()**: Used to create a named volume with an optional quota.
*   **Named Mount**: Associates a volume with a specific path inside the guest via the `volumes` mapping.
*   **Volume.remove()**: Explicitly deletes the volume and its data from the host.

### Writer/Reader Pattern
A common pattern involves one sandbox acting as a "writer" to a volume, while another (or a subsequent run) acts as a "reader."

Title: Volume Persistence and Host Access
```mermaid
graph LR
    subgraph "Host Application"
        VH["Volume.create()"]
        VR["Volume.remove()"]
    end

    subgraph "Sandbox A (Writer)"
        MA["volumes: {'/data': Volume.named('my-data')}"]
    end

    subgraph "Sandbox B (Reader)"
        MB["volumes: {'/data': Volume.named('my-data', readonly=True)}"]
    end

    Disk[("Host Storage: ~/.microsandbox/volumes/")]

    VH -- "initializes" --> Disk
    MA -- "write access" --> Disk
    MB -- "read access" --> Disk
    VR -- "deletes" --> Disk
```
Sources: [examples/typescript/volume-named/package.json:1-15](), [examples/typescript/volume-disk/package.json:1-15]()

### TypeScript Example Usage
In the TypeScript SDK, volumes are managed via the `Volume` class and passed to the `volumes` object in `Sandbox.create()`.

```typescript
// Conceptual example based on volume-named
import { Sandbox, Volume } from "microsandbox";

// Create a named volume
const dataVolume = await Volume.create("my-data", { quotaMib: 100 });

// Mount in a sandbox
const sb = await Sandbox.create({
    image: "alpine",
    volumes: {
        "/data": Volume.named("my-data")
    }
});
```
Sources: [examples/typescript/volume-named/package.json:10-10]()

---

## Disk Volumes (`volume-disk`)

The `volume-disk` example demonstrates mounting raw or QCOW2 disk images as non-root volumes. This allows high-performance block storage to be attached to specific mount points within the guest.

*   **Implementation**: Uses `Volume.disk(path, { format, fstype })` in the TypeScript SDK.
*   **Backend**: Attaches a `virtio-blk` device which the `agentd` guest init system mounts to the specified directory.
*   **TypeScript Example**: [examples/typescript/volume-disk/package.json:1-15]()

Title: Block Device vs Filesystem Mounts
```mermaid
graph TD
    subgraph "Host"
        QCOW["disk.qcow2"]
        DIR["/path/to/dir"]
    end

    subgraph "SDK Sandbox Config"
        VM["volumes: { '/mnt/blk': Volume.disk(QCOW), '/mnt/fs': Volume.bind(DIR) }"]
    end

    subgraph "Guest Kernel"
        VBLK["virtio-blk"]
        VFS["virtio-fs"]
    end

    QCOW --> VBLK
    DIR --> VFS
    VBLK -->|mount| M1["/mnt/blk"]
    VFS -->|mount| M2["/mnt/fs"]
```
Sources: [examples/typescript/volume-disk/package.json:10-10](), [examples/typescript/root-block/package.json:10-10]()

---

## Implementation Details

### Host Metadata Persistence
The system tracks volumes and sandbox metadata using a SQLite database. This ensures that volume quotas and paths are correctly resolved across SDK sessions.

### Data Flow Summary
| Feature | Host Entity | Guest Mechanism | Persistence |
| :--- | :--- | :--- | :--- |
| **OCI Image** | `GlobalCache` | `virtio-fs` | Ephemeral (CoW) |
| **Bind Mount** | Host Directory | `virtio-fs` | Persistent (on Host) |
| **Block Image** | QCOW2/Raw File | `virtio-blk` | Persistent (in Image) |
| **Named Volume** | Managed Directory | `virtio-fs` | Persistent (Managed) |

### Prerequisites for Local Examples
To run the `root-bind` and `root-block` examples, the submodules containing the Alpine rootfs and QCOW2 images must be initialized:
`git submodule update --init --recursive`

Sources: [examples/typescript/root-bind/package.json:7-7](), [examples/typescript/root-block/package.json:7-7](), [examples/typescript/net-basic/package.json:7-7](), [examples/typescript/net-dns/package.json:7-7](), [examples/typescript/net-policy/package.json:7-7](), [examples/typescript/net-ports/package.json:7-7](), [examples/typescript/net-secrets/package.json:7-7](), [examples/typescript/net-tls/package.json:7-7]()

---

# Page: Networking, Filesystem & Advanced Examples

# Networking, Filesystem & Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/typescript/init-handoff/package.json](examples/typescript/init-handoff/package.json)
- [examples/typescript/logs-read/package-lock.json](examples/typescript/logs-read/package-lock.json)
- [examples/typescript/net-basic/package.json](examples/typescript/net-basic/package.json)
- [examples/typescript/net-dns/package.json](examples/typescript/net-dns/package.json)
- [examples/typescript/net-policy/package.json](examples/typescript/net-policy/package.json)
- [examples/typescript/net-ports/package.json](examples/typescript/net-ports/package.json)
- [examples/typescript/net-secrets/package.json](examples/typescript/net-secrets/package.json)
- [examples/typescript/net-tls/package.json](examples/typescript/net-tls/package.json)
- [examples/typescript/root-bind/package.json](examples/typescript/root-bind/package.json)
- [examples/typescript/root-block/package.json](examples/typescript/root-block/package.json)
- [examples/typescript/root-oci/package.json](examples/typescript/root-oci/package.json)
- [examples/typescript/shell-attach/package-lock.json](examples/typescript/shell-attach/package-lock.json)
- [examples/typescript/snapshot-fork/package.json](examples/typescript/snapshot-fork/package.json)

</details>



The networking and filesystem subsystems in microsandbox provide sophisticated, in-process control over microVM resources. Networking is powered by a userspace TCP/IP stack (`smoltcp`), while the filesystem API enables high-performance streaming and atomic updates. This page explores examples demonstrating outbound connectivity, network policies, port mapping, DNS/TLS interception, secret handling, resource monitoring, and snapshot forking.

## Networking Architecture & Data Flow

Networking in microsandbox is managed by the `crates/network` crate. Unlike traditional VMs that use TAP devices and kernel bridges, microsandbox handles packets in userspace. This allows for advanced features like DNS interception, TLS proxying, and secret substitution without requiring root privileges.

### Data Flow: Host to Guest Networking

The following diagram illustrates how networking calls from the SDK translate into microVM network state, bridging the SDK's fluent API to the underlying Rust implementation.

**Network Configuration Flow**
```mermaid
graph TD
    subgraph "SDK_Layer [Code_Entity_Space]"
        A["SandboxBuilder"] -- "network_policy()" --> B["NetworkPolicy [crates/network/lib/policy.rs]"]
        A -- "port()" --> C["PublishedPort [crates/network/lib/config.rs]"]
        A -- "secret_env()" --> D["SecretEntry [crates/network/lib/secrets/config.rs]"]
    end

    subgraph "Host_Runtime [crates/network]"
        B --> E["PolicyEngine"]
        C --> F["TcpProxy / UdpRelay"]
        D --> G["SecretManager"]
        E & F & G --> H["SmolStack"]
    end

    subgraph "MicroVM_Guest"
        H -- "VirtIO-Net" --> I["eth0"]
        I --> J["Guest_Applications"]
    end
```
Sources: `crates/network/lib/builder.rs:49-176`(), `crates/network/lib/policy.rs:1-50`(), `crates/network/lib/config.rs:1-40`().

---

## Basic Connectivity & Policies (net-basic, net-policy)

The `net-basic` example demonstrates standard outbound connectivity, including DNS resolution and HTTP requests. The `net-policy` example showcases the different presets available via `NetworkPolicy`.

| Policy | Description | Implementation Detail |
| :--- | :--- | :--- |
| `None` | No network interface is provided to the VM. | `eth0` is not initialized in the guest. |
| `PublicOnly` | Allows outbound to public IPs; blocks private ranges (RFC 1918). | Filtered at the `smoltcp` stack level. |
| `AllowAll` | Full outbound access to both public and private networks. | Standard routing via the host's network. |
| `Rules` | Fine-grained per-domain or per-IP CIDR rules. | Evaluated by the `PolicyEngine` for every connection. |

Sources: `crates/network/lib/policy.rs:10-50`(), `crates/network/lib/builder.rs:89-92`(), `examples/typescript/net-basic/package.json:1-16`(), `examples/typescript/net-policy/package.json:1-16`().

---

## Port Mapping (net-ports)

The `net-ports` example demonstrates how to expose services running inside the microVM to the host. This is analogous to `docker -p`.

### Implementation
In the SDK, you specify a mapping between a host port and a guest port:
- **Rust**: `sb.port(8080, 80)` maps host `127.0.0.1:8080` to guest `80` [crates/network/lib/builder.rs:69-71]().
- **TypeScript**: `ports: [{ host: 8080, guest: 80 }]` [examples/typescript/net-ports/package.json:1-16]().

**Port Mapping Sequence**
```mermaid
sequenceDiagram
    participant H as "Host_Client"
    participant P as "TcpProxy [crates/network/lib/proxy.rs]"
    participant S as "SmolStack"
    participant G as "Guest_Service_(nginx)"

    H->>P: "TCP Connection (Host:8080)"
    P->>S: "Encapsulate Packet"
    S->>G: "Deliver to Guest:80"
    G->>S: "Response Packet"
    S->>P: "Decapsulate"
    P->>H: "TCP Data"
```
Sources: `crates/network/lib/builder.rs:69-86`(), `crates/network/lib/config.rs:50-65`().

---

## DNS & TLS Interception (net-dns, net-tls)

Microsandbox can intercept and manipulate guest traffic for security and observability.

### DNS Interception
The `net-dns` example shows how to block specific domains or suffixes via the `NetworkBuilder`.
- **Domain Blocking**: `builder.block_domain("evil.com")` [crates/network/lib/builder.rs:95-98]().
- **Rebinding Protection**: Prevents DNS-based bypasses of the `PublicOnly` policy [crates/network/lib/builder.rs:107-110]().

### TLS Interception
The `net-tls` example demonstrates Man-in-the-Middle (MITM) inspection. The `TlsState` object manages a transient CA and an LRU cache of generated domain certificates [crates/network/lib/tls/state.rs:25-38](). Configuration is handled via `TlsConfig`, which allows specifying intercepted ports (default 443), bypass domains, and upstream CA trust [crates/network/lib/tls/config.rs:17-51]().

1. **CA Generation**: A transient CA is created or loaded [crates/network/lib/tls/state.rs:65-66]().
2. **On-the-fly Certs**: Certificates are generated for requested domains [crates/network/lib/tls/state.rs:103-116]().
3. **Bypass Patterns**: Specific domains can bypass interception (e.g., `*.google.com`) [crates/network/lib/tls/state.rs:119-127]().
4. **QUIC Blocking**: When active, UDP traffic to intercepted ports is blocked to force fallback to TCP/TLS for inspection [crates/network/lib/tls/config.rs:34-37]().

Sources: `crates/network/lib/builder.rs:113-116`(), `crates/network/lib/tls/state.rs:58-133`(), `crates/network/lib/tls/config.rs:15-77`(), `examples/typescript/net-dns/package.json:1-16`(), `examples/typescript/net-tls/package.json:1-16`().

---

## Secret Injection & Body Substitution (net-secrets)

The `net-secrets` example demonstrates how to use sensitive credentials without them ever entering the microVM memory in plaintext.

1. **Placeholder**: The SDK injects a unique placeholder into the guest environment or files [crates/network/lib/builder.rs:136-152]().
2. **Substitution**: The networking stack scans outbound buffers. If it finds the placeholder, it replaces it with the real value [crates/network/lib/builder.rs:143-146]().
3. **Violation Policy**: If a secret is detected being sent to an unauthorized host, the `ViolationAction` (e.g., `Kill`, `Block`) is triggered [crates/network/lib/builder.rs:155-158]().

Sources: `crates/network/lib/builder.rs:127-158`(), `crates/network/lib/secrets/config.rs:1-30`(), `examples/typescript/net-secrets/package.json:1-16`().

---

## Filesystem & Snapshots (fs-read-stream, snapshot-fork)

### Filesystem Streaming
The `fs-read-stream` example demonstrates the high-performance filesystem API for handling large files.
- **Direct Channel**: The API uses the same underlying agent relay channel as command execution, bypassing the sandbox network.
- **Chunking**: Data is transferred in chunks to prevent memory exhaustion.

### Snapshot Forking
The `snapshot-fork` example demonstrates the ability to create a new sandbox instance from an existing snapshot. This is highly efficient for spawning multiple identical environments from a pre-configured state.
- **API**: Uses the `from_snapshot()` builder method or `--from-snapshot` CLI flag.
- **Data Preservation**: The writable overlay (upper.ext4) is preserved and cloned for the new instance.

Sources: `examples/typescript/snapshot-fork/package.json:1-16`().

---

## Resource Metrics & Interactive Shell (metrics-stream, shell-attach)

### Metrics Streaming
The `metrics-stream` example demonstrates real-time resource monitoring. The `metrics_stream(interval)` method returns a stream of CPU, memory, and disk I/O data.

### Interactive PTY (shell-attach)
The `shell-attach` example allows bridging the host terminal to a shell inside the sandbox using a pseudo-terminal (PTY).

**Interactive Session Flow**
```mermaid
graph LR
    subgraph "Host_Terminal"
        T["Stdin/Stdout"]
    end
    subgraph "SDK_Runtime"
        A["attach_shell() [sdk/rust/src/sandbox.rs]"]
    end
    subgraph "Guest_agentd"
        P["PTY_Master"] -- "fork" --> S["/bin/sh"]
    end
    T <--> A
    A <--> P
```
Sources: `examples/typescript/shell-attach/package-lock.json:8-16`().

---

## Advanced Init & Logs (init-handoff, logs-read)

### Init Handoff
The `init-handoff` example shows how to pass control from the `agentd` guest init to a custom system init like `systemd` or a specific application entrypoint.

### Logs Retrieval
The `logs-read` example demonstrates how to read captured `exec.log` entries from a sandbox handle, even after the sandbox has stopped.
- **Log Sources**: Users can filter by `Stdout`, `Stderr`, `Output` (combined), or `System`.
- **Metadata**: Each `LogEntry` includes a `session_id` to correlate output with specific `exec` calls.

Sources: `examples/typescript/init-handoff/package.json:1-16`(), `examples/typescript/logs-read/package-lock.json:1-16`().

---

# Page: Development & Infrastructure

# Development & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/release-bump.yml](.github/workflows/release-bump.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [crates/utils/lib/lib.rs](crates/utils/lib/lib.rs)
- [justfile](justfile)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [sdk/rust/lib/config/mod.rs](sdk/rust/lib/config/mod.rs)
- [sdk/rust/lib/setup/host.rs](sdk/rust/lib/setup/host.rs)

</details>



This section provides a high-level overview of the development lifecycle, build automation, and infrastructure components that support the **microsandbox** project. It serves as a guide for contributors to understand how the codebase is compiled, tested, and distributed across Linux, macOS, and Windows.

## Build System Overview

The project utilizes `just` (a command runner) to orchestrate a complex build process. Unlike a standard Rust project, microsandbox requires specific native dependencies (`libkrunfw` and `agentd`) to be compiled for specific targets before the main CLI or SDKs can be linked [justfile:84-86](), [.github/workflows/check.yml:183-185]().

### Core Build Artifacts

The build process produces several key components:
- **`msb` CLI**: The primary entry point for users, built from `crates/cli` [justfile:189-195](), [DEVELOPMENT.md:119]().
- **`agentd`**: The in-guest init binary, cross-compiled as a static Linux/musl binary. On Linux, this requires `musl-gcc` [justfile:88-96](). On macOS and Windows, this is performed via Docker-based cross-compilation [justfile:98-109](), [DEVELOPMENT.md:65-70]().
- **`libkrunfw`**: The guest kernel/firmware library, built from the `vendor/libkrunfw` submodule. It requires different linking strategies for Linux (`.so`), macOS (`.dylib`), and Windows (`.dll`) [justfile:157-188](), [crates/utils/lib/lib.rs:173-182]().

### Build & Infrastructure Entity Mapping

The following diagram maps high-level infrastructure concepts to their corresponding code entities and scripts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        B["Build System"]
        L["Kernel Dependency"]
        A["Guest Agent"]
        W["Windows Support"]
        V["Version Management"]
    end

    subgraph "Code Entity Space"
        B -->|Orchestrated by| J["justfile"]
        L -->|Submodule| K["vendor/libkrunfw"]
        A -->|Binary| AG["crates/agentd"]
        W -->|Helper Script| WS["scripts/dev-windows.ps1"]
        V -->|Bump Script| BS["scripts/bump-version.sh"]
    end

    J -->|Task| T1["build-deps"]
    J -->|Task| T2["setup"]
    AG -->|Target| M["x86_64-unknown-linux-musl"]
    WS -->|Task| W1["ensure-libkrunfw"]
    BS -->|Updates| CM["Cargo.toml"]
```
**Sources**: [justfile:1-25](), [DEVELOPMENT.md:82-96](), [scripts/bump-version.sh:1-44]().

For a deep dive into `just` targets and the compilation of native dependencies, see **[Build System & libkrun Compilation](#7.1)**.

---

## CI/CD & Code Quality

Microsandbox employs GitHub Actions to ensure code quality and prevent regressions. The pipelines handle everything from linting to security audits and automated version bumping.

### Automated Checks
- **Check Workflow**: Runs `clippy`, `rustfmt`, and workspace checks across Linux and macOS runners [.github/workflows/check.yml:1-12]().
- **Testing Infrastructure**: Comprehensive tests are executed, including native builds of `agentd` and `libkrunfw` within the CI environment [.github/workflows/test.yml:118-141]().
- **Security Auditing**: The project uses `cargo-audit` and `cargo-deny` to monitor vulnerabilities and license compliance [.github/workflows/check.yml:256-268]().
- **Version Bumping**: A manual `workflow_dispatch` triggers `release-bump.yml`, which uses `scripts/bump-version.sh` to update versions across Cargo manifests, npm `package.json` files, and Go constants [.github/workflows/release-bump.yml:8-15](), [scripts/bump-version.sh:15-32]().

### CI/CD Workflow Logic
The CI pipelines use path filtering to avoid unnecessary builds when only documentation is changed, saving CI minutes [.github/workflows/check.yml:30-43]().

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        W_CHECK["check.yml"]
        W_TEST["test.yml"]
        W_BUMP["release-bump.yml"]
        W_REL["release.yml"]
    end

    subgraph "CI Jobs & Steps"
        W_CHECK -->|Steps| J_CL["clippy"]
        W_TEST -->|Needs| J_BK["build-kernel"]
        W_TEST -->|Needs| J_BA["build-agentd-aarch64"]
        W_BUMP -->|Executes| S_BUMP["bump-version.sh"]
        J_BK -->|Artifact| ART_K["kernel-c-aarch64"]
        J_BA -->|Artifact| ART_A["agentd-aarch64-linux-musl"]
    end

    subgraph "Target Environments"
        T_L64["linux-x86_64"]
        T_LA["linux-aarch64"]
        T_DA["darwin-aarch64"]
    end

    J_CL --> T_L64
    J_CL --> T_LA
    J_CL --> T_DA
```
**Sources**: [.github/workflows/check.yml:1-135](), [.github/workflows/test.yml:1-141](), [.github/workflows/release-bump.yml:1-30]().

For details on the CI workflows and auditing policies, see **[CI/CD Pipelines & Code Quality](#7.2)**.

---

## Distribution & Packaging

The project supports multiple distribution channels, including a direct installer script, Docker images, and language-specific package managers.

### Installation & Packaging
- **Installer Script**: The `install.sh` script (hosted at `install.microsandbox.dev`) automates the download of release bundles from GitHub and configures the environment [README.md:77-82]().
- **Docker**: A Dockerfile is provided to package the `msb` binary and `libkrunfw` into an Ubuntu-based image [AGENTS.md:77-78]().
- **SDK Publishing**: The `release.yml` workflow builds and uploads platform-specific NAPI-RS nodes for TypeScript, Python wheels via `maturin`, and handles the release of other SDK artifacts [.github/workflows/release.yml:155-194]().
- **Self-Update**: The `msb` CLI includes commands for `self update` and `self downgrade` to manage local versions [README.md:109-114]().

### Deployment Flow

```mermaid
graph LR
    subgraph "Release Process"
        RT["Git Tag v*"] -->|Triggers| RW["release.yml"]
    end

    subgraph "Artifacts"
        RW -->|Uploads| GB["GitHub Release Bundles"]
        RW -->|Publishes| NP["npm (microsandbox)"]
        RW -->|Builds| DI["Docker Image (ghcr.io)"]
    end

    subgraph "User Consumption"
        U["Developer"] -->|curl install| GB
        U -->|npm install| NP
        U -->|docker pull| DI
    end
```
**Sources**: [.github/workflows/release.yml:1-204](), [README.md:74-105](), [crates/utils/lib/lib.rs:81-85]().

For details on the installer script, npm platform-specific packages, and the self-update mechanism, see **[Distribution & Packaging](#7.3)**.

---

## Child Pages
- **[Build System & libkrun Compilation](#7.1)**: Details on native compilation, `musl` cross-compilation for `agentd`, and `libkrunfw` build logic across Linux, macOS, and Windows.
- **[CI/CD Pipelines & Code Quality](#7.2)**: Comprehensive guide to GitHub Actions workflows, version bumping scripts, and dependency monitoring.
- **[Distribution & Packaging](#7.3)**: Information on the installer script, Docker packaging, and the automated SDK release process.

---

# Page: Build System & libkrun Compilation

# Build System & libkrun Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.github/workflows/release-bump.yml](.github/workflows/release-bump.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [crates/utils/lib/copy.rs](crates/utils/lib/copy.rs)
- [crates/utils/lib/extent.rs](crates/utils/lib/extent.rs)
- [crates/utils/lib/lib.rs](crates/utils/lib/lib.rs)
- [justfile](justfile)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [sdk/rust/fuzz/.gitignore](sdk/rust/fuzz/.gitignore)
- [sdk/rust/fuzz/Cargo.toml](sdk/rust/fuzz/Cargo.toml)
- [sdk/rust/fuzz/fuzz_targets/unpack_archive.rs](sdk/rust/fuzz/fuzz_targets/unpack_archive.rs)
- [sdk/rust/fuzz/seeds/unpack_archive/dense.tar](sdk/rust/fuzz/seeds/unpack_archive/dense.tar)
- [sdk/rust/fuzz/seeds/unpack_archive/sparse.tar](sdk/rust/fuzz/seeds/unpack_archive/sparse.tar)
- [sdk/rust/lib/config/mod.rs](sdk/rust/lib/config/mod.rs)
- [sdk/rust/lib/setup/host.rs](sdk/rust/lib/setup/host.rs)

</details>



The microsandbox build system manages complex native dependencies, specifically `libkrunfw` and the in-guest `agentd`, while providing a unified interface via `just` to compile the Rust workspace and install components into the local environment.

## Justfile Infrastructure

The `justfile` serves as the primary entry point for development. It handles system dependency installation, git submodule management, and the orchestration of the multi-stage build process.

### System Detection & Prerequisites
The build system automatically detects the host operating system to apply platform-specific logic:
*   **Linux**: Requires `build-essential`, `musl-tools`, `libelf-dev`, and `libcap-ng-dev` [.github/workflows/check.yml:156](), [justfile:52-53](). It builds `agentd` using the local `musl-gcc` toolchain [justfile:89-95]().
*   **macOS**: Requires **Docker Desktop** for cross-compiling the Linux-based `agentd` and building the kernel firmware [justfile:69, 99-108]().
*   **Windows**: Uses `scripts/dev-windows.ps1` to manage MSVC linking and Windows Hypervisor Platform (WHP) prerequisites [justfile:18-19, 111-113]().

### Key Targets
| Target | Description |
| :--- | :--- |
| `setup` | One-time initialization: installs deps, updates submodules, builds `agentd`/`libkrunfw`, and installs to `~/.microsandbox/` [justfile:10, 14, 22-43](). |
| `build-deps` | Builds binary dependencies: `agentd` (guest init) and `libkrunfw` (kernel library) [justfile:85](). |
| `build-libkrunfw` | Compiles the kernel firmware from `vendor/libkrunfw`. On macOS, this runs inside a Docker container [justfile:158-187](). |
| `build-msb` | Compiles the `microsandbox-cli` crate and copies the `msb` binary to `build/` [justfile:191-195](). |
| `install` | Deploys binaries to `~/.microsandbox/bin/` and libraries to `~/.microsandbox/lib/` [justfile:36](). |

### Build Orchestration Diagram

This diagram illustrates how `just` coordinates between Docker, the local compiler, and Cargo to produce the final artifacts.

"Build Orchestration Flow (msb_krun & agentd)"
```mermaid
graph TD
    subgraph "Guest_Space_(Linux/musl)"
        A1["crates/agentd"] -->|cargo_build_--target_musl| B1["build/agentd"]
    end

    subgraph "Kernel_Layer_(libkrunfw)"
        A2["vendor/libkrunfw"] -->|make_/_build_in_docker.sh| B2["build/libkrunfw.so_/_dylib_/_dll"]
    end

    subgraph "Host_Space_(Rust_Workspace)"
        B1 -->|Embedded_Asset| C1["microsandbox-runtime"]
        B2 -->|Linker:_-lkrunfw| C2["microsandbox-runtime"]
        C1 & C2 --> D["cargo_build_-p_microsandbox-cli"]
        D --> E["build/msb"]
    end

    subgraph "Deployment"
        E --> F["just_install"]
        F --> G["~/.microsandbox/bin/msb"]
        B2 --> H["~/.microsandbox/lib/libkrunfw"]
    end
```
Sources: [justfile:85-108](), [justfile:158-187](), [.github/workflows/release.yml:109-115]()

---

## libkrunfw & agentd Compilation

### agentd (In-Guest Init)
The `agentd` binary is the first process (PID 1) executed inside the microVM. It must be a static Linux binary regardless of the host OS.
*   **Linux Build**: Uses `musl-gcc` and the `x86_64-unknown-linux-musl` target [justfile:90-92]().
*   **macOS Build**: Uses a `Dockerfile.agentd` to cross-compile within a container and extracts the binary via `docker cp` [justfile:103-107]().
*   **CI/CD**: `agentd` is cross-compiled for both `aarch64` and `x86_64` targets using `musl-tools` in GitHub Actions [.github/workflows/release.yml:92-151]().

### libkrunfw (Kernel Firmware)
`libkrunfw` bundles the Linux kernel into a shared library.
*   **Versioning**: Tracks `LIBKRUNFW_ABI` ("5") and `LIBKRUNFW_VERSION` ("5.6.1") [justfile:2-3](), [crates/utils/lib/lib.rs:88-91]().
*   **Platform Extensions**:
    *   **Linux**: `libkrunfw.so.5.6.1` [crates/utils/lib/lib.rs:180]().
    *   **macOS**: `libkrunfw.5.dylib` [crates/utils/lib/lib.rs:176]().
    *   **Windows**: `libkrunfw.dll` [crates/utils/lib/lib.rs:178]().

### Data Flow: Component Assembly

"Component Assembly Data Flow"
```mermaid
graph LR
    subgraph "External_&_Submodules"
        KFW["vendor/libkrunfw"]
    end

    subgraph "Justfile_Targets"
        KFW -- "build-libkrunfw" --> KLIB["libkrunfw.so/dylib/dll"]
        AD["crates/agentd"] -- "build-agentd" --> ABIN["agentd_(static)"]
    end

    subgraph "Cargo_Build"
        ABIN -- "build-msb" --> MSB_BIN["build/msb"]
        KLIB -- "LIBRARY_PATH" --> RT["microsandbox-runtime"]
        MSB_BIN -- "depends_on" --> MSB_CLI["microsandbox-cli"]
    end
```
Sources: [justfile:85-108](), [justfile:158-187](), [.github/workflows/release.yml:164-193]()

---

## Environment & Workspace Configuration

### Cargo Workspace Layout
The project is organized as a Cargo workspace. Key crates include:
*   **`microsandbox-runtime`**: Integrates with `msb_krun` (libkrun wrapper) and manages VM lifecycle.
*   **`microsandbox-utils`**: Shared constants for directory layouts (`~/.microsandbox/lib`, `~/.microsandbox/bin`) [crates/utils/lib/lib.rs:17-23]().
*   **`microsandbox-cli`**: Provides the `msb` binary interface [justfile:191-192]().

### Library Loading & Search Paths
`libkrunfw` must be discoverable by the dynamic linker at runtime. The build system checks:
1.  The `build/` directory [justfile:121, 139]().
2.  The user's local install path `~/.microsandbox/lib/` [justfile:126, 144]().
3.  `LIBRARY_PATH` / `LD_LIBRARY_PATH`: On Linux, the `.so` is symlinked to include the ABI version [justfile:167-168]().

### Prebuilt Feature
The `PREBUILT_VERSION` constant in `microsandbox-utils` tracks the published crate version to ensure the SDK and downloaded runtime bundle stay aligned [crates/utils/lib/lib.rs:85]().
*   **Download Logic**: `libkrunfw_download_url` constructs the GitHub release URL based on platform and version [crates/utils/lib/lib.rs:194-206]().
*   **Host Diagnosis**: The `msb doctor` command (backed by `sdk/rust/lib/setup/host.rs`) checks for the existence of these runtime files [sdk/rust/lib/setup/host.rs:209-226]().

"Agentd Injection & Build Logic"
```mermaid
graph TD
    A["cargo_build"] --> B["microsandbox-utils"]
    B --> C{"Check_build/agentd"}
    C -- "Missing/Stale" --> D["just_build-agentd"]
    C -- "Fresh" --> E["Embed/Reference"]
    
    subgraph "Resolution_Order"
        F["MSB_PATH_Env"]
        G["SDK_Runtime_Path"]
        H["Config_File"]
        I["PATH_Lookup"]
    end
    F --> G --> H --> I
```
Sources: [crates/utils/lib/lib.rs:154-171](), [sdk/rust/lib/config/mod.rs:170-175]()

---

## Benchmarking & Performance Tooling

The repository includes tooling for comparing filesystem performance between Microsandbox backends and standard environments.

### Filesystem Benchmarks
*   **`bench_fs.py`**: Measures raw I/O throughput and latency across different filesystem backends.
*   **`bench_fsmeta.py`**: Specifically targets metadata operations like `stat`, `mkdir`, and `readdir`.
*   **Sparse File Preservation**: The `microsandbox-utils` crate provides a `fast_copy` utility that uses `reflink` (zero-copy COW) or a `SEEK_DATA`/`SEEK_HOLE` walk to preserve sparseness during snapshotting [crates/utils/lib/copy.rs:40-69]().

Sources: [justfile:1-3](), [crates/utils/lib/copy.rs:1-23](), [crates/utils/lib/lib.rs:88-91]()

---

# Page: CI/CD Pipelines & Code Quality

# CI/CD Pipelines & Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/release-bump.yml](.github/workflows/release-bump.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/yank.yml](.github/workflows/yank.yml)
- [crates/utils/lib/lib.rs](crates/utils/lib/lib.rs)
- [justfile](justfile)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [sdk/rust/lib/config/mod.rs](sdk/rust/lib/config/mod.rs)
- [sdk/rust/lib/setup/host.rs](sdk/rust/lib/setup/host.rs)

</details>



This page documents the automated workflows and quality assurance policies governing the `microsandbox` codebase. The system relies on GitHub Actions for continuous integration, security auditing, and multi-platform deployment, supplemented by local pre-commit hooks and strict dependency vetting.

## CI Workflow: Tests and Checks

The CI infrastructure is divided into several specialized workflows that handle building the MicroVM stack, running tests, and enforcing code standards.

### Multi-Platform Build & Verification
The `check.yml`, `test.yml`, and `release.yml` workflows manage complex build requirements for Linux (x86_64 and aarch64) and macOS (Apple Silicon). Because `microsandbox` relies on a custom MicroVM stack, CI must compile guest components and hypervisor libraries before running suite tests.

1.  **Kernel Compilation**: Builds `kernel.c` on Linux ARM and x86_64 runners to provide the base for `libkrunfw` linking on macOS [.github/workflows/check.yml:47-112]().
2.  **Guest Agent (`agentd`)**: Compiled as a static `linux-musl` binary (for both `aarch64` and `x86_64`) to ensure it can run as PID 1 inside the microVM regardless of the guest OS [.github/workflows/check.yml:116-179]().
3.  **Artifact Matrix**: Builds the `msb` CLI across three primary targets: `linux-x86_64`, `linux-aarch64`, and `darwin-aarch64` [.github/workflows/release.yml:163-193]().
4.  **libkrunfw Linking**: Handles platform differences by producing `.so` files on Linux and `.dylib` files on macOS [.github/workflows/test.yml:183-204]().
5.  **Change Detection**: All primary CI workflows use `dorny/paths-filter` to skip expensive build jobs if the diff only touches documentation in `docs/**` [.github/workflows/check.yml:30-42](), [.github/workflows/test.yml:30-42]().

### Integration Testing with Isolated Environments
Integration tests for `microsandbox` require special handling because they interact with KVM/HVF and the local filesystem. 

*   **Build Automation**: Local development is standardized via a `justfile` which handles `setup`, `build-deps` (agentd + libkrunfw), and `build-msb` [justfile:9-195]().
*   **Version Consistency**: The `microsandbox-utils` crate maintains `PREBUILT_VERSION` (from `CARGO_PKG_VERSION`) and `LIBKRUNFW_VERSION` to ensure the SDK and downloaded runtime bundle stay aligned [crates/utils/lib/lib.rs:81-92]().
*   **Host Diagnosis**: The `msb doctor` command is backed by `sdk/rust/lib/setup/host.rs`, which runs a suite of `Check` items to verify KVM access and runtime file integrity [sdk/rust/lib/setup/host.rs:21-222]().

**CI Data Flow: Build and Verification**
```mermaid
graph TD
    subgraph "Source_Space"
        VK["vendor/libkrunfw"]
        AD["crates/agentd"]
        MC["microsandbox-cli"]
        UT["microsandbox-utils"]
    end

    subgraph "GitHub_Actions_Workflows"
        VK --> BK["Build kernel.c (check.yml)"]
        BK --> BL["Build libkrunfw (.so/.dylib)"]
        AD --> BA["Build agentd (linux-musl)"]
        MC --> BM["Build msb binary"]
        UT --> PV["PREBUILT_VERSION check"]
    end

    subgraph "Verification_Space"
        DI["diagnose() (host.rs)"]
        IT["Integration Tests (test.yml)"]
        BL --> IT
        BA --> IT
        BM --> IT
        DI --> BM
        PV --> BM
    end

    BL --> LA["Release Assets"]
    BA --> LA
    BM --> LA
```
**Sources:** [.github/workflows/check.yml:47-179](), [.github/workflows/release.yml:163-193](), [justfile:85-195](), [crates/utils/lib/lib.rs:81-92](), [sdk/rust/lib/setup/host.rs:209-222]()

## Release & Versioning Lifecycle

The project uses a structured release process to synchronize versions across the Rust workspace, Node.js SDK, and Python SDK.

*   **Version Bumping**: The `scripts/bump-version.sh` script automates the replacement of version strings in `Cargo.toml` (workspace and path-deps), `package.json` files, and Go constants like `sdkVersion` [scripts/bump-version.sh:91-163]().
*   **Release Automation**: `release-bump.yml` triggers the bump script and opens a "chore: release vX.Y.Z" PR [.github/workflows/release-bump.yml:87-115](). Once merged and tagged, `release.yml` publishes to crates.io, npm, and PyPI.
*   **Yanking**: A dedicated `yank.yml` workflow allows for emergency retraction of versions from crates.io (yank), npm (unpublish/deprecate), and GHCR (tag deletion) [.github/workflows/yank.yml:27-112]().
*   **Dependency Updates**: `dependabot.yml` is configured to group weekly updates for `cargo` and `github-actions` to minimize noise [.github/dependabot.yml:8-27]().

**Release Lifecycle Flow**
```mermaid
graph LR
    subgraph "Development_Phase"
        WD["workflow_dispatch: release-bump.yml"]
        BV["scripts/bump-version.sh"]
        GO["sdkVersion (sdk/go/setup.go)"]
    end

    subgraph "Pull_Request_Phase"
        PR["chore: release vX.Y.Z"]
        CC["cargo check (Refresh Cargo.lock)"]
        NI["npm install (package-lock-only)"]
    end

    subgraph "Distribution_Phase"
        RT["git tag v*"]
        RW["release.yml"]
        CR["crates.io"]
        NP["npm registry"]
        GH["GHCR"]
    end

    WD --> BV
    BV --> GO
    BV --> PR
    PR --> CC
    PR --> NI
    CC --> RT
    NI --> RT
    RT --> RW
    RW --> CR
    RW --> NP
    RW --> GH
```
**Sources:** [scripts/bump-version.sh:1-174](), [.github/workflows/release-bump.yml:1-115](), [.github/workflows/yank.yml:1-113](), [.github/dependabot.yml:1-27](), [sdk/go/setup.go:159-163]()

## Code Quality & Security Gates

Automated checks are enforced to maintain high standards for the multi-language codebase.

### Security & Auditing
*   **Cargo Audit**: Scans for vulnerabilities in the Rust dependency graph via `cargo-audit`.
*   **Cargo Vet**: Enforces the project's supply-chain security policy by requiring audits for new dependencies.
*   **Cargo Deny**: The `deny.toml` configuration manages license compliance and bans problematic crate versions.
*   **Environment Isolation**: CI uses `MSB_HOME` to isolate microsandbox state (db, sandboxes, cache) per process without disturbing the host environment [crates/utils/lib/lib.rs:164-171]().

### Configuration & Health
*   **LocalConfig**: The system health depends on a valid `~/.microsandbox/config.json`, which defines database connection limits, paths for `msb` and `libkrunfw`, and registry authentication [sdk/rust/lib/config/mod.rs:98-125]().
*   **Metrics Registry**: CI and local quality tools monitor the shared-memory registry capacity to ensure observability into concurrent sandboxes [sdk/rust/lib/config/mod.rs:140-147]().
*   **Linting**: Standard `clippy` and `rustfmt` checks are integrated into `check.yml` [.github/workflows/check.yml:183-200]().

**Sources:** [.github/workflows/check.yml:1-20](), [crates/utils/lib/lib.rs:164-171](), [sdk/rust/lib/config/mod.rs:98-147](), [.github/workflows/check.yml:183-200]()

---

# Page: Distribution & Packaging

# Distribution & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/network/lib/backend.rs](crates/network/lib/backend.rs)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/troubleshooting/linux.mdx](docs/troubleshooting/linux.mdx)
- [docs/troubleshooting/macos.mdx](docs/troubleshooting/macos.mdx)
- [docs/troubleshooting/windows.mdx](docs/troubleshooting/windows.mdx)
- [packaging/docker/Dockerfile](packaging/docker/Dockerfile)
- [packaging/winget/README.md](packaging/winget/README.md)
- [packaging/winget/SuperRadCompany.Microsandbox/SuperRadCompany.Microsandbox.installer.yaml](packaging/winget/SuperRadCompany.Microsandbox/SuperRadCompany.Microsandbox.installer.yaml)
- [packaging/winget/SuperRadCompany.Microsandbox/SuperRadCompany.Microsandbox.locale.en-US.yaml](packaging/winget/SuperRadCompany.Microsandbox/SuperRadCompany.Microsandbox.locale.en-US.yaml)
- [packaging/winget/manifests/s/SuperRadCompany/Microsandbox/0.6.0/SuperRadCompany.Microsandbox.installer.yaml](packaging/winget/manifests/s/SuperRadCompany/Microsandbox/0.6.0/SuperRadCompany.Microsandbox.installer.yaml)
- [packaging/winget/manifests/s/SuperRadCompany/Microsandbox/0.6.0/SuperRadCompany.Microsandbox.locale.en-US.yaml](packaging/winget/manifests/s/SuperRadCompany/Microsandbox/0.6.0/SuperRadCompany.Microsandbox.locale.en-US.yaml)
- [packaging/winget/manifests/s/SuperRadCompany/Microsandbox/0.6.0/SuperRadCompany.Microsandbox.yaml](packaging/winget/manifests/s/SuperRadCompany/Microsandbox/0.6.0/SuperRadCompany.Microsandbox.yaml)
- [scripts/install.sh](scripts/install.sh)
- [scripts/smoke/cli/image-archive.sh](scripts/smoke/cli/image-archive.sh)
- [scripts/smoke/cli/split-irqchip-bind-net.sh](scripts/smoke/cli/split-irqchip-bind-net.sh)
- [sdk/go/integration/metrics_test.go](sdk/go/integration/metrics_test.go)
- [sdk/node-ts/bin/microsandbox.cjs](sdk/node-ts/bin/microsandbox.cjs)
- [sdk/node-ts/scripts/prepare-platform-package.mjs](sdk/node-ts/scripts/prepare-platform-package.mjs)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/uv.lock](sdk/python/uv.lock)

</details>



Microsandbox utilizes a multi-layered distribution strategy designed to provide seamless installation for end-users, automated packaging for maintainers, and platform-specific binary distribution for SDK consumers. The system spans shell-based installers, platform-specific Python wheels via `maturin`, and NAPI-RS based npm packages for the TypeScript SDK.

## Distribution Architecture

The distribution flow begins with the compilation of core binaries (`msb`, `agentd`) and libraries (`libkrunfw`) in GitHub Actions, followed by packaging into versioned tarballs and platform-specific artifacts.

### Component Interaction Diagram

This diagram illustrates how the various packaging scripts and distribution endpoints relate to the final installed system.

"Distribution Component Map"
```mermaid
graph TD
    subgraph "Build_&_Packaging_Space"
        GHA["GitHub Actions (release.yml)"]
        MATURIN["maturin build (Python)"]
        NAPI["napi build (Node.js)"]
    end

    subgraph "Delivery_Space"
        IS_URL["install.microsandbox.dev"]
        GH["GitHub Releases (Assets)"]
        PYPI["PyPI (microsandbox)"]
        NPM["npm Registry (@superradcompany/microsandbox)"]
    end

    subgraph "User_Environment"
        IS["install.sh"]
        MSB["msb CLI"]
        PSDK["Python SDK (site-packages)"]
        TSDK["TypeScript SDK (node_modules)"]
    end

    GHA -->|"builds msb/agentd/libkrunfw"| GH
    GHA -->|"triggers maturin"| MATURIN
    GHA -->|"triggers napi-rs"| NAPI
    MATURIN -->|"publishes wheels"| PYPI
    NAPI -->|"publishes platform-pkgs"| NPM
    IS_URL -->|"serves"| IS
    IS -->|"downloads assets from"| GH
    IS -->|"installs to ~/.microsandbox"| MSB
    PYPI -->|"pip install"| PSDK
    NPM -->|"npm install"| TSDK
    MSB -->|"msb self update"| GH
```
**Sources:** [scripts/install.sh:10-14](), [sdk/python/pyproject.toml:1-3](), [sdk/node-ts/scripts/prepare-platform-package.mjs:1-15]()

## Web-Based Installation (`install.sh`)

The primary entry point for CLI users is `https://install.microsandbox.dev`. This URL is served by a Cloudflare Worker that returns the `scripts/install.sh` script [scripts/install.sh:3]().

### Installation Logic
The `install.sh` script performs the following steps:
1.  **Platform Detection**: Identifies the OS (Linux/Darwin) and architecture (x86_64/aarch64) [scripts/install.sh:220-242]().
2.  **Environment Check**: For Linux, it verifies the `glibc` version meets the minimum requirement (2.39) [scripts/install.sh:18]().
3.  **Directory Setup**: Creates `$HOME/.microsandbox/bin` and `$HOME/.microsandbox/lib` [scripts/install.sh:11-13]().
4.  **Download & Extraction**: Fetches the platform-specific tarball from GitHub Releases [scripts/install.sh:10]().
5.  **Symlinking**: Creates symlinks for `msb` and `microsandbox` in `~/.local/bin` via the `link_commands` function [scripts/install.sh:112-129]().

**Sources:** [scripts/install.sh:1-242](), [docs/cli/overview.mdx:13-15]()

## Python SDK Distribution (Wheels)

The Python SDK is distributed as platform-specific wheels built using `maturin` and `PyO3` [sdk/python/pyproject.toml:1-3]().

### Wheel Composition
Microsandbox wheels bundle the native `msb` CLI and `libkrunfw` library directly to ensure the embedded runtime model works without external dependencies.
- **Bundled Assets**: Assets are included in the wheel via the `microsandbox/_bundled/**/*` path [sdk/python/pyproject.toml:55-57]().
- **CLI Entrypoint**: The `msb` and `microsandbox` commands are exposed via `project.scripts` mapping to `microsandbox._cli:main` [sdk/python/pyproject.toml:29-31]().
- **Native Extension**: The core Rust logic is compiled as a native module named `microsandbox._microsandbox` [sdk/python/pyproject.toml:52]().

**Sources:** [sdk/python/pyproject.toml:1-74](), [sdk/python/uv.lock:53-74]()

## TypeScript SDK Distribution (npm)

The TypeScript SDK uses a "wrapper" package pattern with platform-specific optional dependencies.

### Platform Packages
The `prepare-platform-package.mjs` script populates the `npm/<triple>` directories with the necessary binaries [sdk/node-ts/scripts/prepare-platform-package.mjs:2-11]().
- **NAPI Binding**: Copied as `microsandbox.<triple>.node` [sdk/node-ts/scripts/prepare-platform-package.mjs:73-82]().
- **CLI Binary**: The `msb` binary is copied to `bin/` and codesigned on macOS with hypervisor entitlements [sdk/node-ts/scripts/prepare-platform-package.mjs:87-128]().
- **Shared Library**: `libkrunfw` is copied to `lib/` [sdk/node-ts/scripts/prepare-platform-package.mjs:139-162]().

A thin CJS shim (`sdk/node-ts/bin/microsandbox.cjs`) resolves the correct platform package at runtime to forward commands to the bundled `msb` binary [sdk/node-ts/bin/microsandbox.cjs:21-42]().

**Sources:** [sdk/node-ts/scripts/prepare-platform-package.mjs:1-172](), [sdk/node-ts/bin/microsandbox.cjs:1-68]()

## Self-Update & Versioning

The `msb` CLI can update itself via the `msb self update` command [docs/cli/overview.mdx:86]().

### Self-Management Commands
- **Update**: `msb self update` fetches the latest release assets from GitHub [docs/cli/overview.mdx:86]().
- **Downgrade**: `msb self downgrade <version>` allows reverting to a specific older release [docs/cli/overview.mdx:87]().
- **Doctor**: `msb doctor` (alias for `msb self doctor`) checks the integrity of runtime files and host prerequisites [docs/cli/overview.mdx:83-85]().

**Sources:** [docs/cli/overview.mdx:82-89]()

## Windows Distribution

Windows support includes a PowerShell installer, `winget` manifests, and MSVC-targeted SDK packages.

- **WinGet**: Published to the Windows Package Manager Community Repository [packaging/winget/README.md:1-5](). The manifest defines `msb` as a portable command alias and sets `ArchiveBinariesDependOnPath: true` so `msb.exe` can load its adjacent `libkrunfw.dll` [packaging/winget/manifests/s/SuperRadCompany/Microsandbox/0.6.0/SuperRadCompany.Installer.yaml:11]().
- **Dependencies**: Declares a dependency on `Microsoft.VCRedist.2015+` for both x64 and arm64 [packaging/winget/manifests/s/SuperRadCompany/Microsandbox/0.6.0/SuperRadCompany.Installer.yaml:19-25]().
- **PowerShell Installer**: Users can install via `irm https://install.microsandbox.dev/windows | iex` [docs/cli/overview.mdx:18]().

"Code to Distribution Entity Mapping"
```mermaid
graph LR
    subgraph "Code_Entities"
        PREP["prepare-platform-package.mjs"]
        WGET_M["SuperRadCompany.Microsandbox.installer.yaml"]
        INST["scripts/install.sh"]
    end

    subgraph "Distribution_Entities"
        NPM_P["@superradcompany/microsandbox-<triple>"]
        BIN_D["~/.microsandbox/bin/"]
        WGET_R["WinGet Community Repository"]
    end

    PREP -- "populates" --> NPM_P
    INST -- "populates" --> BIN_D
    WGET_M -- "submitted to" --> WGET_R
```

**Sources:** [packaging/winget/README.md:17-23](), [packaging/winget/manifests/s/SuperRadCompany/Microsandbox/0.6.0/SuperRadCompany.Installer.yaml:1-28](), [docs/troubleshooting/windows.mdx:7-21](), [sdk/node-ts/scripts/prepare-platform-package.mjs:66-70]()

## Docker Packaging

A `Dockerfile` is provided for running `msb` within containerized environments (e.g., for CI runners or nested sandboxing).

- **Base Image**: Uses `ubuntu:24.04` [packaging/docker/Dockerfile:1]().
- **Binary Inclusion**: Copies the `msb` binary and `libkrunfw.so` from the `build/` directory based on the `TARGETARCH` argument [packaging/docker/Dockerfile:13-14]().
- **Entrypoint**: Defaults to the `msb` binary [packaging/docker/Dockerfile:16]().

**Sources:** [packaging/docker/Dockerfile:1-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [crates/agentd/bin/main.rs](crates/agentd/bin/main.rs)
- [crates/agentd/lib/config.rs](crates/agentd/lib/config.rs)
- [crates/agentd/lib/init.rs](crates/agentd/lib/init.rs)
- [crates/agentd/lib/lib.rs](crates/agentd/lib/lib.rs)
- [crates/agentd/lib/rlimit.rs](crates/agentd/lib/rlimit.rs)
- [crates/agentd/lib/session.rs](crates/agentd/lib/session.rs)
- [crates/agentd/lib/tls.rs](crates/agentd/lib/tls.rs)
- [crates/cli/lib/commands/modify.rs](crates/cli/lib/commands/modify.rs)
- [crates/network/lib/conn.rs](crates/network/lib/conn.rs)
- [crates/network/lib/network.rs](crates/network/lib/network.rs)
- [crates/network/lib/proxy.rs](crates/network/lib/proxy.rs)
- [crates/network/lib/secrets/config.rs](crates/network/lib/secrets/config.rs)
- [crates/network/lib/secrets/handler.rs](crates/network/lib/secrets/handler.rs)
- [crates/network/lib/tls/proxy.rs](crates/network/lib/tls/proxy.rs)
- [crates/protocol/lib/lib.rs](crates/protocol/lib/lib.rs)
- [sdk/node-ts/npm/darwin-arm64/package.json](sdk/node-ts/npm/darwin-arm64/package.json)
- [sdk/node-ts/npm/linux-arm64-gnu/package.json](sdk/node-ts/npm/linux-arm64-gnu/package.json)
- [sdk/node-ts/npm/linux-x64-gnu/package.json](sdk/node-ts/npm/linux-x64-gnu/package.json)
- [sdk/node-ts/package.json](sdk/node-ts/package.json)
- [sdk/rust/lib/error.rs](sdk/rust/lib/error.rs)
- [sdk/rust/lib/sandbox/modify.rs](sdk/rust/lib/sandbox/modify.rs)
- [sdk/rust/lib/snapshot/archive.rs](sdk/rust/lib/snapshot/archive.rs)
- [sdk/rust/lib/snapshot/create.rs](sdk/rust/lib/snapshot/create.rs)
- [sdk/rust/lib/snapshot/mod.rs](sdk/rust/lib/snapshot/mod.rs)
- [sdk/rust/lib/snapshot/verify.rs](sdk/rust/lib/snapshot/verify.rs)
- [sdk/rust/tests/domain_policy.rs](sdk/rust/tests/domain_policy.rs)
- [sdk/rust/tests/http_connect_secret.rs](sdk/rust/tests/http_connect_secret.rs)
- [sdk/rust/tests/snapshot_artifact.rs](sdk/rust/tests/snapshot_artifact.rs)

</details>



This page defines the fundamental terms, abbreviations, and domain concepts used throughout the Microsandbox codebase. It serves as a technical reference for onboarding engineers to understand the mapping between conceptual names and their implementation in code.

## Core System Entities

The following terms describe the primary structural components of the Microsandbox ecosystem.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **MicroVM** | A lightweight virtual machine instance powered by `libkrun`. These provide hardware-level isolation (KVM on Linux, HVF on macOS, WHP on Windows) with boot times under 100ms. | `VmBuilder` in [crates/runtime/lib/vm.rs:30-30]() |
| **agentd** | The guest init process and daemon running as PID 1 inside every MicroVM. It handles process execution, filesystem mounting, and heartbeat reporting. | [crates/agentd/lib/agent.rs:138-143]() |
| **msb_krun** | A specialized fork/wrapper of `libkrun` that provides the VMM (Virtual Machine Monitor) functionality for Microsandbox, including virtio-fs and networking support. | [Cargo.toml:80-80]() |
| **libkrunfw** | The dynamic library containing the guest kernel and firmware used to boot the microVM. | [sdk/node-ts/npm/linux-x64-gnu/package.json:12-12]() |
| **Sandbox** | The top-level logical unit representing a running or configured MicroVM. Managed via a `SandboxHandle`. | `Sandbox` in [sdk/go/native/src/lib.rs:52-52]() |
| **GlobalCache** | The content-addressable store managed by the SDK for OCI layers and disk images. | [crates/image/Cargo.toml:9-9]() |
| **agent relay** | The communication channel (typically via a virtio-console or serial port) used by `AgentClient` to send CBOR-encoded commands to `agentd`. | [crates/runtime/lib/relay.rs:1-20]() |

**Sources:** [crates/runtime/lib/vm.rs:30-157](), [crates/agentd/lib/agent.rs:138-143](), [README.md:28-41](), [Cargo.toml:80-81]()

## Architecture Mapping: Natural Language to Code

The following diagrams bridge conceptual system components to their specific Rust entities and file locations.

### System Entity Map
```mermaid
graph TD
    subgraph "Host Space (microsandbox SDK & Runtime)"
        SDK["SandboxBuilder"] -- "builds" --> SB["Sandbox Struct"]
        SB -- "spawns" --> RUNTIME["microsandbox-runtime"]
        RUNTIME -- "configures" --> KRUN["msb_krun / libkrun"]
        KRUN -- "manages" --> VMM["VMM (KVM/HVF/WHP)"]
    end

    subgraph "Guest Space (agentd crate)"
        VMM -- "boots" --> KERNEL["Guest Kernel (libkrunfw)"]
        KERNEL -- "starts PID 1" --> AGENTD["agentd (Binary)"]
        AGENTD -- "spawns" --> PROC["Guest Processes"]
    end

    %% Code Entity Links
    SDK_LINK["microsandbox::SandboxBuilder"] -.-> SDK
    SB_LINK["microsandbox::Sandbox"] -.-> SB
    RUNTIME_LINK["microsandbox_runtime::VmBuilder::enter"] -.-> RUNTIME
    AGENTD_LINK["microsandbox_agentd::agent::Agent::run"] -.-> AGENTD
```
**Sources:** [crates/runtime/lib/vm.rs:30-157](), [crates/agentd/lib/agent.rs:138-143](), [sdk/rust/lib/sandbox/builder.rs:1-50]()

### Execution Protocol Map
```mermaid
graph TD
    subgraph "Host Protocol (microsandbox-agent-client)"
        AC["AgentClient"] -- "sends" --> REQ["ExecRequest (CBOR)"]
    end

    subgraph "Guest Dispatch (microsandbox-protocol)"
        REQ -- "received by" --> AGD["agentd::agent::handle_message"]
        AGD -- "creates" --> SESS["agentd::session::ExecSession"]
        SESS -- "calls" --> NIX["nix::pty / Command::spawn"]
    end

    subgraph "Output Flow"
        NIX -- "stdout" --> SO["SessionOutput::Stdout"]
        SO -- "encoded as" --> EV["ExecEvent (CBOR)"]
        EV -- "relayed to" --> AC
    end
```
**Sources:** [crates/agentd/lib/agent.rs:159-188](), [crates/agentd/lib/session.rs:121-130](), [packages/agent-client/rust/src/lib.rs:1-20]()

## Filesystem & Persistence Concepts

### 1. RootfsSource
Defines where the MicroVM's root filesystem originates. Supported types:
*   **OCI**: Standard container images pulled from registries.
*   **Bind**: A direct directory on the host mapped via `PassthroughFs`.
*   **DiskImage**: A block device image (`virtio-blk`), such as a QCOW2 or RAW file.

### 2. Filesystem Backends
Microsandbox implements several `DynFileSystem` backends in `crates/filesystem`:
*   **OverlayFS**: Stacks multiple read-only layers (OCI) with a writable upper layer.
*   **PassthroughFs**: Maps host directories into the guest via `virtio-fs`.
*   **DualFs**: A specialized backend that allows simultaneous access to two underlying filesystems.
*   **MemFs**: An in-memory volatile filesystem.

### 3. Database Entities (sea-orm)
The system state is persisted in SQLite using `sea-orm` entities.
*   **sea-orm entity**: A Rust struct mapping to a database table (e.g., `sandbox`, `volume`). [Cargo.toml:140-145]()

### 4. Snapshots
*   **Snapshot**: A captured state of a stopped sandbox's writable overlay. [sdk/rust/lib/snapshot/mod.rs:1-10]()
*   **SnapshotManifest**: Metadata describing the snapshot (`snapshot.json`), including pinned image digests and filesystem type. [sdk/rust/lib/snapshot/mod.rs:20-30]()
*   **upper.ext4**: The standard filename for the writable filesystem layer (ext4 image) in a snapshot artifact. [sdk/rust/lib/snapshot/archive.rs:1-15]()
*   **from_snapshot**: Builder method to initialize a new sandbox from a previously saved state.

**Sources:** [crates/runtime/lib/vm.rs:18-24](), [crates/filesystem/Cargo.toml:1-10](), [Cargo.toml:140-145](), [sdk/rust/lib/snapshot/mod.rs:1-50]()

## Networking & Security

### 1. smoltcp & NetworkPolicy
Microsandbox uses `smoltcp`, an in-process TCP/IP stack, to provide networking without requiring host-level TUN/TAP devices. [Cargo.toml:122-122]()
*   **NetworkPolicy**: Defines egress/ingress rules and per-rule actions (Allow/Deny/Proxy). [crates/network/lib/policy.rs:1-30]()
*   **DNS Rebinding Protection**: Prevents malicious rebinding by validating resolved IPs against the original policy evaluation.

### 2. DNS & TLS
*   **TLS Interception**: Host-side proxying of TLS traffic to inject secrets or enforce policy based on **SNI** (Server Name Indication). [crates/network/lib/tls/proxy.rs:60-93]()
*   **Secret Placeholder**: A string (e.g., `MSB_SECRET_...`) substituted by the host-side proxy during transmission so real secrets never enter the VM memory. [crates/network/lib/secrets/handler.rs:68-111]()
*   **ViolationAction**: Policy determining what happens if a secret is leaked to an unauthorized host (e.g., Block, Audit). [crates/network/lib/secrets/config.rs:1-20]()

**Sources:** [Cargo.toml:122-122](), [crates/network/lib/tls/proxy.rs:1-100](), [crates/network/lib/secrets/handler.rs:1-111](), [README.md:38-38]()

## Technical Abbreviations & Key Types

| Abbreviation / Type | Full Term | Context |
| :--- | :--- | :--- |
| **CBOR** | Concise Binary Object Representation | Binary serialization format for host-guest protocol. [Cargo.toml:92-92]() |
| **OCI** | Open Container Initiative | Standard for container images. [README.md:34-34]() |
| **virtio-fs** | Virtio Filesystem | High-performance host-guest file sharing. [crates/runtime/lib/vm.rs:21-24]() |
| **virtio-blk** | Virtio Block | Virtualized block device for disk images. |
| **SandboxHandle** | Sandbox Handle | Reference to a sandbox for lifecycle management. [sdk/rust/lib/sandbox/handle.rs:1-20]() |
| **ExecHandle** | Execution Handle | Handle for a streaming command execution. [sdk/rust/lib/sandbox/exec.rs:1-20]() |
| **AgentClient** | Agent Client | Low-level client for talking to `agentd`. [packages/agent-client/rust/src/lib.rs:1-10]() |
| **PullPolicy** | Pull Policy | Determines when to pull OCI images (Always, IfNotPresent, Never). |
| **DiskImageFormat** | Disk Image Format | Supported block formats (QCOW2, RAW). |
| **PyO3 / Maturin** | Python Native Bindings | Tools for building the Python SDK. [sdk/python/Cargo.toml:1-10]() |
| **NAPI-RS** | Node.js Native Bindings | Framework for the TypeScript SDK. [sdk/node-ts/package.json:22-32]() |
| **FsWriteSink** | Filesystem Write Sink | Streaming writer for guest files. |
| **MetricsStream** | Metrics Stream | Interval-based streaming of resource usage. [crates/metrics/lib.rs:1-20]() |
| **VolumeHandle** | Volume Handle | Reference to a persistent storage volume. |
| **MCP server** | Model Context Protocol | Integration for AI agents to control sandboxes. [README.md:40-40]() |
| **Agent Skills** | Agent Skills | Pre-defined toolsets for AI agents. [README.md:40-40]() |
| **EnsureInstalled** | Ensure Installed | SDK helper to download runtime assets. [sdk/go/native/src/lib.rs:1-10]() |
| **VolumeFs** | Volume Filesystem | Host-side access to volume contents. |
| **SSHClient / SSHServer** | SSH Subsystem | In-process SSH support using `russh`. [Cargo.toml:170-171]() |
| **QuotaMiB** | Quota in MiB | Disk space limitation for volumes or mounts. |
| **HandoffInit** | Handoff Init | Mode where `agentd` hands over PID 1 control to another binary. [crates/agentd/lib/init.rs:1-20]() |
| **Marker Labels** | Marker Labels | Special metadata labels used for fleet management. |

**Sources:** [Cargo.toml:1-172](), [README.md:1-125](), [DEVELOPMENT.md:97-140](), [crates/agentd/lib/session.rs:121-146]()