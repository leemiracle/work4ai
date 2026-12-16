<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 14 Glossary · fetched 2026-11-16 -->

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