<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/main.rs](crates/smolvm-agent/src/main.rs)
- [crates/smolvm-agent/src/oci.rs](crates/smolvm-agent/src/oci.rs)
- [crates/smolvm-agent/src/storage.rs](crates/smolvm-agent/src/storage.rs)
- [crates/smolvm-protocol/src/guest_env.rs](crates/smolvm-protocol/src/guest_env.rs)
- [crates/smolvm-protocol/src/lib.rs](crates/smolvm-protocol/src/lib.rs)
- [src/agent/client.rs](src/agent/client.rs)
- [src/agent/launcher.rs](src/agent/launcher.rs)
- [src/agent/launcher_dynamic.rs](src/agent/launcher_dynamic.rs)
- [src/agent/manager.rs](src/agent/manager.rs)
- [src/agent/mod.rs](src/agent/mod.rs)

</details>



The `smolvm` architecture is designed for high-performance, OCI-native microVM execution [src/agent/manager.rs:1-5](). It implements a **Host-Guest split** model where a host-side manager (`AgentManager`) supervises a specialized guest init process (`smolvm-agent`) running inside a microVM [src/agent/manager.rs:3-5]().

The system relies on `libkrun` as the Virtual Machine Monitor (VMM), providing a hardware-accelerated virtualization layer that abstracts platform-specific hypervisors: **Hypervisor.framework** on macOS, **KVM** on Linux, and **Windows Hypervisor Platform (WHP)** on Windows [src/agent/launcher.rs:1-15]().

---

### Diagram: Host and Guest Code Entity Mapping

```mermaid
graph TD
    subgraph Host["Host Space"]
        CLI["CliCommandHandler"] --> AM["AgentManager<br/>[src/agent/manager.rs]"]
        AM --> Launcher["launch_agent_vm<br/>[src/agent/launcher.rs]"]
        Launcher --> KF["KrunFunctions<br/>[src/agent/krun.rs]"]
        Launcher --> AC["AgentClient<br/>[src/agent/client.rs]"]
    end

    subgraph Guest["MicroVM (Guest Space)"]
        Agent["SmolvmAgent<br/>[crates/smolvm-agent/src/main.rs]"] --> Crun["CrunCommand<br/>[crates/smolvm-agent/src/crun.rs]"]
        Crun --> Container["ContainerWorkload"]
    end

    AC -- "vsock (Port 6000)" --> Agent
    KF -- "libkrun FFI" --> Guest
```
Sources: [src/agent/manager.rs:1-5](), [src/agent/launcher.rs:1-25](), [src/agent/client.rs:1-10](), [crates/smolvm-agent/src/main.rs:1-10]()

---

## The Host-Guest Split

`smolvm` separates management logic from the execution environment:

1. **Host Side**: Responsible for image management, storage provisioning, network policy enforcement, and VM lifecycle tracking. The `AgentManager` [src/agent/manager.rs:1-5]() serves as the primary controller, managing VM states and supervising child processes.
2. **Guest Side**: The `smolvm-agent` acts as the `init` process (PID 1) inside the microVM [crates/smolvm-agent/src/main.rs:1-10](). It receives framed requests over a `vsock` channel to pull OCI images via `crane`, configure storage overlays, and execute containerized workloads using `crun` [crates/smolvm-agent/src/storage.rs:1-10]().

For details on the guest implementation, see [Guest Agent (smolvm-agent)](#2.3). For details on the host-side manager, see [AgentManager and VM Lifecycle](#2.2).

Sources: [src/agent/manager.rs:1-5](), [crates/smolvm-agent/src/main.rs:1-10](), [crates/smolvm-agent/src/storage.rs:1-10]()

---

## libkrun VMM Integration

`smolvm` uses `libkrun` to handle the complexities of VM creation and hardware emulation [src/agent/launcher.rs:1-15](). This integration allows `smolvm` to:
* Use **virtiofs** for high-performance host-to-guest file sharing [src/agent/launcher.rs:1-20]().
* Implement network services and port mapping via virtual network runtime components [src/agent/launcher.rs:18-22]().
* Leverage **libkrunfw**, an embedded Linux kernel payload located dynamically via `find_lib_dir` [src/agent/launcher.rs:157-170]().

The integration is implemented via FFI calls encapsulated in the `KrunFunctions` struct [src/agent/launcher_dynamic.rs:33-35](), utilizing functions such as `create_ctx`, `add_disk2`, `add_virtiofs`, and `start_enter`.

| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| `libkrun` | VMM logic and device emulation | `KrunFunctions` [src/agent/launcher_dynamic.rs:33-35]() |
| `libkrunfw` | Minimalist Linux kernel payload | Located by `find_lib_dir` [src/agent/launcher.rs:157-170]() |
| Launcher Subsystem | Isolation container for FFI state | `launch_agent_vm` [src/agent/launcher.rs:1-25]() |

For details on the FFI and boot sequence, see [VM Launch Pipeline and libkrun Integration](#2.1).

Sources: [src/agent/launcher.rs:1-25](), [src/agent/launcher.rs:157-170](), [src/agent/launcher_dynamic.rs:33-35]()

---

### Diagram: Agent Bootstrap and Connection Lifecycle Sequence

```mermaid
sequenceDiagram
    participant AM as "AgentManager<br/>[src/agent/manager.rs]"
    participant Launcher as "Launcher Subsystem<br/>[src/agent/launcher.rs]"
    participant AGENT as "SmolvmAgent (PID 1)<br/>[crates/smolvm-agent/src/main.rs]"

    AM->>Launcher: "Spawn VM Subprocess"
    Launcher->>AGENT: "Boot Kernel + Init (libkrunfw)"
    AGENT->>AGENT: "Mount storage disk & setup rootfs"
    AGENT->>AGENT: "Start vsock listener (Port 6000)"
    AGENT->>AGENT: "Write readiness marker"
    AM->>AGENT: "AgentClient::connect() [src/agent/client.rs]"
    AM->>AGENT: "Send Envelope (PROTOCOL_VERSION = 1)"
    AGENT-->>AM: "Return AgentResponse"
    Note over AM,AGENT: "VM State = Running"
```
Sources: [src/agent/manager.rs:1-15](), [src/agent/launcher.rs:1-25](), [crates/smolvm-agent/src/main.rs:1-15]()

---

## Communication and Lifecycle

### vsock Control Channel
The host communicates with the guest via a `vsock` socket [crates/smolvm-protocol/src/lib.rs:8-15](). On the host, this communication is managed through `AgentClient` [src/agent/client.rs:1-5](). The protocol frames messages with a 4-byte big-endian length header followed by a JSON payload [crates/smolvm-protocol/src/lib.rs:8-15]().

### AgentManager and State Tracking
The `AgentManager` tracks VM lifecycle state and supervises VMM child processes while verifying guest readiness by polling for the agent ready marker [src/agent/manager.rs:1-15]().

For details on protocol framing and message types, see [Host-Guest Protocol and AgentClient](#2.4). For details on lifecycle supervision, named VM directories, and zombie recovery, see [AgentManager and VM Lifecycle](#2.2).

Sources: [src/agent/manager.rs:1-15](), [src/agent/client.rs:1-5](), [crates/smolvm-protocol/src/lib.rs:8-15]()

---

## Major Subsystems

* **[VM Launch Pipeline and libkrun Integration](#2.1)**: Deep dive into libkrun/libkrunfw FFI, `krun_create_ctx`/`krun_start_enter` sequence, virtiofs mounts, and launch configurations [src/agent/launcher.rs:1-25]().
* **[AgentManager and VM Lifecycle](#2.2)**: How the host-side `AgentManager` supervises VM processes, provisions storage/overlay disks, and handles readiness polling [src/agent/manager.rs:1-15]().
* **[Guest Agent (smolvm-agent)](#2.3)**: Guest-side init process, vsock listener on port 6000, OCI image pulling, and crun invocation [crates/smolvm-agent/src/main.rs:1-10]().
* **[Host-Guest Protocol and AgentClient](#2.4)**: The `smolvm-protocol` crate message types, 4-byte length-prefixed framing, and `AgentClient` methods [src/agent/client.rs:1-10]().
* **[VM Forking and Snapshot Mechanics](#2.5)**: Control socket protocol for pause/resume/checkpoint/FORK, memfd-backed RAM snapshots, and qcow2 copy-on-write disk overlays.
* **[Portable Checkpoints (.smolcheckpoint)](#2.6)**: Portable checkpoint subsystem capture/restore APIs, artifact layout, and cross-host migration constraints.
* **[Credential Substitution and Interception](#2.7)**: The `smolvm-credentials` crate, SecretRef resolution, MITM CA, and TLS SNI routing.

Sources: [src/agent/manager.rs:1-15](), [src/agent/launcher.rs:1-25](), [src/agent/client.rs:1-10](), [crates/smolvm-agent/src/main.rs:1-10]()

---

