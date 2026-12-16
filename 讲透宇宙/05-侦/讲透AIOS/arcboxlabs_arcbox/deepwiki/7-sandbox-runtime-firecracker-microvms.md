<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 7 Sandbox Runtime (Firecracker microVMs) · fetched 2026-11-16 -->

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

