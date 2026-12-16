<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 3 Sandbox System · fetched 2026-11-13 -->

# Sandbox System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/exoharness/Cargo.toml](crates/exoharness/Cargo.toml)
- [crates/exoharness/src/sandbox.rs](crates/exoharness/src/sandbox.rs)
- [crates/exoharness/src/sandbox_provider/mod.rs](crates/exoharness/src/sandbox_provider/mod.rs)
- [crates/exoharness/src/sandbox_provider/process_bridge.rs](crates/exoharness/src/sandbox_provider/process_bridge.rs)
- [website/docs-src/concepts/sandboxes.md](website/docs-src/concepts/sandboxes.md)
- [website/docs-src/getting-started/sandboxed-conversation.md](website/docs-src/getting-started/sandboxed-conversation.md)

</details>



The **Sandbox System** is the execution substrate of the `exo` project, providing isolated environments where agents can execute shell commands, run code, and manage filesystems. It is designed to be provider-agnostic, allowing agents to operate seamlessly across local Docker containers, remote cloud environments, or microVMs.

## Core Abstractions

The system is built around a trait-based architecture that decouples the request for a sandbox from the specific technology used to provision it.

### ManagedSandboxBackend
The `ManagedSandboxBackend` trait defines the interface for creating or restoring sandboxes. It is responsible for taking a `SandboxRequest` and returning a `ManagedSandboxHandle`.
[crates/exoharness/src/sandbox.rs:171-184]() (Note: Interface details are defined in the trait implementation block).

### ManagedSandboxHandle
A `ManagedSandboxHandle` represents a running instance of a sandbox. It provides methods for executing commands (`exec`), starting long-running processes (`start_process`), and capturing the current state (`snapshot`).
[crates/exoharness/src/sandbox.rs:144-168]()

### Sandbox Specification
Sandboxes are defined by a `SandboxSpec`, which includes:
*   **Image**: The base environment (e.g., a Docker image or VM rootfs).
*   **Mounts**: Host paths mapped into the guest environment.
*   **Durable Filesystems**: Persistent storage that survives sandbox restarts.
*   **Network Policy**: Whether the sandbox has internet access.
[crates/exoharness/src/sandbox.rs:80-88]()

## System Architecture

The following diagram illustrates how the Sandbox System bridges high-level agent requests to low-level provider implementations.

### Sandbox Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Run this code in a container'"]
        B["'Save my progress'"]
    end

    subgraph "Code Entity Space (crates/exoharness/src/sandbox.rs)"
        C["SandboxRequest"]
        D["ManagedSandboxBackend"]
        E["ManagedSandboxHandle"]
        F["SnapshotPayload"]
        G["SandboxCommand"]
    end

    subgraph "Providers (crates/exoharness/src/sandbox_provider/)"
        H["CliContainerSandboxBackend (Docker)"]
        I["DaytonaSandboxBackend"]
        J["FirecrackerSandboxBackend"]
        K["SmolvmSandboxBackend"]
    end

    A --> C
    C --> D
    D -- "acquire()" --> E
    E -- "exec(SandboxCommand)" --> G
    B -- "snapshot()" --> E
    E -- "produces" --> F
    D -. "implemented by" .-> H
    D -. "implemented by" .-> I
    D -. "implemented by" .-> J
    D -. "implemented by" .-> K
```
**Sources:** [crates/exoharness/src/sandbox.rs:80-115](), [crates/exoharness/src/sandbox.rs:122-125](), [crates/exoharness/src/sandbox_provider/mod.rs:70-93]()

## Execution Modes

The system supports two primary execution patterns:

1.  **Warm Execution**: A persistent sandbox (usually a container or VM) is kept running. Commands are executed inside this existing environment via `exec`. This is the default for most coding agents to maintain state between turns.
2.  **One-Shot Execution**: A sandbox is provisioned specifically for a single task and destroyed immediately after. This is specifically optimized in the `SmolvmSandboxBackend`.
[crates/exoharness/src/sandbox_provider/mod.rs:154-154]()
3.  **Durable Filesystems**: Sandboxes can mount persistent volumes that ensure data survives even if the underlying container is rotated.
[crates/exoharness/src/sandbox.rs:85-85]()

## Snapshot and Restore Mechanism

One of the most powerful features of the `exo` sandbox system is the ability to perform "Time Travel." By capturing a `SnapshotPayload`, the system can record the exact state of the filesystem and environment at a specific point in the event log.

*   **SnapshotFormat**: Identifies the format (e.g., `DockerImageTar`, `DaytonaRef`, `SmolvmMachinePack`, `FirecrackerHostRef`).
[crates/exoharness/src/sandbox.rs:137-151]()
*   **Teleportation**: Because snapshots are treated as opaque blobs with a `format` tag, the system can potentially "teleport" a state from one provider to another if a bridge exists.

For details on the snapshot pipeline and REPL commands like `/snapshot` and `/rewind`, see [Sandbox Snapshots and Time Travel](#3.2).

**Sources:** [crates/exoharness/src/sandbox.rs:117-151](), [crates/exoharness/src/sandbox.rs:165-180]()

## Supported Providers

The system supports a wide array of backends, configured via the provider registry.

| Provider | Type | Implementation |
| :--- | :--- | :--- |
| **Docker / AppleContainer** | Local | `CliContainerSandboxBackend` |
| **Local Process** | Local | `process_bridge` (via Python bridge) |
| **Firecracker** | Local VM | `FirecrackerSandboxBackend` |
| **SmolVM** | Local VM | `SmolvmSandboxBackend` |
| **Daytona** | Remote | `DaytonaSandboxBackend` |
| **E2B** | Remote | `E2bSandboxBackend` |
| **Vercel** | Remote | `VercelSandboxBackend` |

For details on configuring these providers, see [Sandbox Providers](#3.1). For microVM-specific details, see [Firecracker and SmolVM Providers](#3.4).

**Sources:** [crates/exoharness/src/sandbox_provider/mod.rs:70-160](), [crates/exoharness/src/sandbox_provider/process_bridge.rs:20-142](), [website/docs-src/concepts/sandboxes.md:15-24]()

## Sandbox Containers

Agents typically run inside specialized Docker images tailored for development tasks. The system uses default images for different providers, such as `daytonaio/sandbox:0.8.0` for Daytona or `node24` for Vercel.

For a catalog of available images and how to customize them, see [Sandbox Containers](#3.3).

**Sources:** [crates/exoharness/src/sandbox_provider/mod.rs:21-21](), [crates/exoharness/src/sandbox_provider/mod.rs:65-65]()

## Sandbox Lifecycle Logic

The lifecycle of a sandbox is often tied to its **Scope**:
*   **Conversation Scope**: A fresh sandbox is created for every conversation.
*   **Agent Scope**: A single sandbox is shared across all conversations for a specific agent, allowing for persistent tool installations and configurations.
[website/docs-src/concepts/sandboxes.md:42-49]()

### Lifecycle Sequence
```mermaid
sequenceDiagram
    participant H as HarnessExecutor
    participant B as ManagedSandboxBackend
    participant S as ManagedSandboxHandle

    H->>B: acquire(SandboxRequest)
    B-->>S: Create/Attach Instance
    H->>S: exec(SandboxCommand)
    S-->>H: SandboxCommandOutput
    Note over H,S: Optional: Snapshot for Time Travel
    H->>S: snapshot()
    S-->>H: SnapshotPayload (Bytes + Format)
    H->>S: stop()
```
**Sources:** [crates/exoharness/src/sandbox.rs:91-115](), [crates/exoharness/src/sandbox.rs:171-184](), [website/docs-src/concepts/sandboxes.md:50-57]()

---

