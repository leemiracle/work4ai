<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 6 Guest Agent (arcbox-agent) · fetched 2026-11-16 -->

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

