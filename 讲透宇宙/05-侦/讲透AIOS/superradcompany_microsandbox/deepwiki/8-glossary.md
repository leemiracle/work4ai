<!-- source: DeepWiki mcp.deepwiki.com · repo superradcompany/microsandbox · page 8 Glossary · fetched 2026-11-16 -->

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