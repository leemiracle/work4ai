<!-- source: DeepWiki mcp.deepwiki.com · repo superradcompany/microsandbox · page 2 Architecture & Core Subsystems · fetched 2026-11-16 -->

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

