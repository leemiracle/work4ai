<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 15 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/smolvm-agent/Cargo.toml](crates/smolvm-agent/Cargo.toml)
- [crates/smolvm-checkpoint/src/store.rs](crates/smolvm-checkpoint/src/store.rs)
- [crates/smolvm-network/Cargo.toml](crates/smolvm-network/Cargo.toml)
- [crates/smolvm-network/src/dns.rs](crates/smolvm-network/src/dns.rs)
- [crates/smolvm-pack/Cargo.toml](crates/smolvm-pack/Cargo.toml)
- [crates/smolvm-pack/src/assets.rs](crates/smolvm-pack/src/assets.rs)
- [crates/smolvm-pack/src/extract.rs](crates/smolvm-pack/src/extract.rs)
- [crates/smolvm-pack/src/format.rs](crates/smolvm-pack/src/format.rs)
- [crates/smolvm-protocol/Cargo.toml](crates/smolvm-protocol/Cargo.toml)
- [crates/smolvm-registry/Cargo.toml](crates/smolvm-registry/Cargo.toml)
- [crates/smolvm-smolfile/Cargo.toml](crates/smolvm-smolfile/Cargo.toml)
- [docs/docker-in-machine/README.md](docs/docker-in-machine/README.md)
- [docs/incremental-checkpoints.md](docs/incremental-checkpoints.md)
- [docs/mac-to-linux.md](docs/mac-to-linux.md)
- [src/agent/fork.rs](src/agent/fork.rs)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)
- [src/portable_checkpoint.rs](src/portable_checkpoint.rs)
- [tests/test_pack.sh](tests/test_pack.sh)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used in `smolvm`. It serves as a technical reference for onboarding engineers to understand how natural language concepts map to specific code entities and implementations across the codebase repository.

Sources: [README.md:1-20](), [AGENTS.md:1-50]()

## Core Concepts

### Agent (`smolvm-agent`)
The guest-side init process and control daemon. It runs as PID 1 inside the microVM and handles critical boot-time operations before listening for host requests on a vsock channel [README.md:1-20]().
*   **Implementation:** `crates/smolvm-agent/src/main.rs:1-50` [crates/smolvm-agent/src/main.rs:1-50]()
*   **Key Functions:** Storage mounting and OCI container bootstrapping [crates/smolvm-agent/Cargo.toml:15-20]().
*   **Communication:** Listens on vsock port `6000` via protocol bindings in `smolvm-protocol` [crates/smolvm-protocol/Cargo.toml:1-14]().

Sources: [README.md:1-20](), [crates/smolvm-agent/Cargo.toml:1-30](), [crates/smolvm-protocol/Cargo.toml:1-14]()

### AgentManager
The host-side lifecycle coordinator. It manages the underlying VMM process, handles configuration persistence, and provides methods to interact with a specific VM instance [AGENTS.md:1-50]().
*   **Implementation:** `src/agent/manager.rs:1-30` [src/agent/manager.rs:1-30]()
*   **Key Function:** `vm_data_dir(name)` derives the unique hash-based data directory for a named instance to keep socket paths within kernel limits (~104 bytes) [src/agent/manager.rs:187-200]().

Sources: [AGENTS.md:1-50](), [src/agent/manager.rs:1-200]()

### libkrun / libkrunfw
The Virtual Machine Monitor (VMM) library and its bundled Linux kernel firmware that power `smolvm` [AGENTS.md:7-12]().
*   **FFI Bindings:** Defined for direct interaction with the dynamic library via `libloading` [Cargo.toml:62-64]().
*   **Library Discovery:** `find_lib_dir()` searches for the dynamic library in distribution and development paths, including `$SMOLVM_LIB_DIR` [Cargo.toml:62-64]().

Sources: [AGENTS.md:7-12](), [Cargo.toml:62-64]()

### CUDA Remoting & Shared Daemon
A system for proxying CUDA Driver API calls from the guest to the host.
*   **CUDA Daemon:** A shared process holding a primary GPU context to allow forked VMs to reuse device memory [Cargo.toml:6-11]().
*   **Implementation:** Managed via the `smolvm-cuda` crate and related shims [Cargo.toml:6-11]().

Sources: [Cargo.toml:6-11]()

### Fork Pools & AI Orchestration
A mechanism for maintaining a pool of "held" forked VMs (clones) to serve dense AI workloads with sub-second latency [README.md:83-96]().
*   **ForkPoolController:** The reconciliation loop managing pool size and health [src/agent/fork.rs:55-74]().
*   **Lease:** A temporary reservation of a forked VM by a client [src/agent/fork.rs:55-74]().

Sources: [README.md:83-96](), [src/agent/fork.rs:55-74]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **agent rootfs** | The minimal root filesystem for the `smolvm-agent` that is baked into the VM image. | `crates/smolvm-agent/Cargo.toml:1-12` [crates/smolvm-agent/Cargo.toml:1-12]() |
| **CIDR** | Network address notation used for egress filtering. | `Cargo.toml:122-122` [Cargo.toml:122-122]() |
| **cohort** | A batch of rollout requests processed together by the rollout engine. | `Cargo.toml:114-116` [Cargo.toml:114-116]() |
| **crane** | A tool used by the agent for managing OCI images without a daemon. | `crates/smolvm-agent/Cargo.toml:15-20` [crates/smolvm-agent/Cargo.toml:15-20]() |
| **crun** | A lightweight OCI runtime used inside the guest to spawn containers. | `crates/smolvm-agent/Cargo.toml:15-20` [crates/smolvm-agent/Cargo.toml:15-20]() |
| **CUDA remoting** | The overall system for proxying CUDA API calls from the guest to the host. | `Cargo.toml:6-11` [Cargo.toml:6-11]() |
| **deferred ops** | CUDA commands queued in the guest shim and flushed in batches to reduce vsock overhead. | `crates/smolvm-cuda-guest/Cargo.toml:1-10` [crates/smolvm-cuda-guest/Cargo.toml:1-10]() |
| **device adapter** | A component in the rollout engine responsible for translating rollout requests into device-specific operations. | `src/portable_checkpoint.rs:34-42` [src/portable_checkpoint.rs:34-42]() |
| **DiskVersion** | A schema version for storage disks to ensure forward compatibility. | `src/portable_checkpoint.rs:24-33` [src/portable_checkpoint.rs:24-33]() |
| **forkpoint** | The specific state of a VM (memory, disk, processes) from which new clones can be created. | `src/agent/fork.rs:30-36` [src/agent/fork.rs:30-36]() |
| **ForkSourceLock** | Cross-process guard for one source machine's fork or checkpoint transaction. | `src/agent/fork.rs:55-74` [src/agent/fork.rs:55-74]() |
| **golden/clone** | A "golden" VM is the source from which "clone" VMs are forked. | `README.md:86-90` [README.md:86-90]() |
| **GPA** | Guest Physical Address; used in zero-copy CUDA memory transfers. | `Cargo.toml:6-11` [Cargo.toml:6-11]() |
| **held fork** | A VM that has been forked and is kept in a paused state, ready to be quickly resumed as a clone. | `src/agent/fork.rs:55-74` [src/agent/fork.rs:55-74]() |
| **idmapped mount** | A Linux kernel feature used for user namespace isolation, allowing different UIDs/GIDs inside and outside the VM. | `crates/smolvm-agent/Cargo.toml:47-52` [crates/smolvm-agent/Cargo.toml:47-52]() |
| **Landlock** | Linux security module used to restrict filesystem access for the VMM process. | `Cargo.toml:127-131` [Cargo.toml:127-131]() |
| **lease** | A temporary reservation of a forked VM by a client from a fork pool. | `src/agent/fork.rs:55-74` [src/agent/fork.rs:55-74]() |
| **libkrunfw** | The firmware component of `libkrun`, containing the Linux kernel. | `src/portable_checkpoint.rs:34-37` [src/portable_checkpoint.rs:34-37]() |
| **lineage token** | A unique ID used by forked CUDA sessions to recover state (e.g., cuBLAS descriptors). | `Cargo.toml:6-11` [Cargo.toml:6-11]() |
| **overlayfs** | A union filesystem used in the guest to combine read-only OCI layers with a writable upper layer. | `crates/smolvm-agent/Cargo.toml:47-52` [crates/smolvm-agent/Cargo.toml:47-52]() |
| **RecordState** | An enum used in the SQLite database to track the lifecycle state of a VM. | `src/portable_checkpoint.rs:8-10` [src/portable_checkpoint.rs:8-10]() |
| **ReservationGuard** | A mechanism to prevent concurrent operations on the same VM resource, ensuring atomicity. | `src/agent/fork.rs:55-74` [src/agent/fork.rs:55-74]() |
| **Seccomp-BPF** | Linux security mechanism used to restrict the system calls available to the VMM process. | `Cargo.toml:127-131` [Cargo.toml:127-131]() |
| **SecretRef** | A reference to a secret that is resolved and injected into the VM at launch time. | `Cargo.toml:84-86` [Cargo.toml:84-86]() |
| **skill packet** | A task-oriented documentation unit in the `docs/` tree. | `README.md:34-35` [README.md:34-35]() |
| **smolcheckpoint** | A portable artifact (`.smolcheckpoint` file) containing a full VM snapshot. | `src/portable_checkpoint.rs:1-10` [src/portable_checkpoint.rs:1-10]() |
| **smolmachine** | A single-file executable (`.smolmachine` file) that bundles a VM image and the `smolvm` runtime. | `README.md:100-101` [README.md:100-101]() |
| **SMOLPACK** | A magic footer format used in `.smolmachine` binaries to identify and locate embedded assets. | `crates/smolvm-pack/src/format.rs:1-10` [crates/smolvm-pack/src/format.rs:1-10]() |
| **TSI** | Transparent Socket Impersonation; allows guest networking to be handled by the host. | `Cargo.toml:45-46` [Cargo.toml:45-46]() |
| **Venus** | The Vulkan-over-virtio-gpu implementation, enabling 3D graphics in the guest. | `Cargo.toml:47-48` [Cargo.toml:47-48]() |
| **virtiofs** | The mechanism for mounting host directories into the guest. | `src/portable_checkpoint.rs:38-41` [src/portable_checkpoint.rs:38-41]() |
| **VMM** | Virtual Machine Monitor; the software that creates and runs virtual machines (`libkrun`). | `Cargo.toml:24-31` [Cargo.toml:24-31]() |
| **vsock** | The point-to-point communication channel between host and guest. | `crates/smolvm-protocol/Cargo.toml:1-10` [crates/smolvm-protocol/Cargo.toml:1-10]() |

Sources: [Cargo.toml:24-131](), [src/agent/fork.rs:30-74](), [src/portable_checkpoint.rs:1-42](), [crates/smolvm-agent/Cargo.toml:1-52]()

---

## System Architecture Diagrams

### Concept to Code Mapping: VM Lifecycle & Forking
This diagram maps the high-level "Fork Machine" operation to the specific internal entities and FFI calls that execute it.

**VM Forking Flow**
```mermaid
graph TD
    subgraph "Host_Space_smolvm"
        A["lock_fork_source"] --> B["ForkSourceLock"]
        B --> C["vm_data_dir"]
        C --> D["flatten_standalone"]
    end

    subgraph "VMM_Process"
        D --> E["Qcow2_backing_chain"]
    end

    subgraph "Guest_Space_smolvm_agent"
        E --> F["overlayfs"]
    end
```
Sources: [src/agent/fork.rs:55-125](), [src/portable_checkpoint.rs:56-62]()

### Concept to Code Mapping: GPU Remoting
This diagram associates the conceptual "GPU Acceleration" with the physical CUDA daemon and guest shims.

**CUDA Remoting Implementation**
```mermaid
graph LR
    subgraph "Guest_VM"
        A["smolvm_cuda_guest"] --> B["smolvm_cudart_shim"]
        B --> C["smolvm_cuda_shim"]
        C --> D["smolvm_cuda_codegen"]
    end

    subgraph "Host_Process"
        D --> E["smolvm_cuda"]
        E --> F["smolvm_nvml_shim"]
    end
```
Sources: [Cargo.toml:6-11](), [crates/smolvm-agent/Cargo.toml:1-10]()

---

## Internal State Definitions

### Machine States (`AgentState`)
The `AgentManager` tracks the lifecycle of the VM process using internal state abstractions [src/agent/manager.rs:88-108]().
*   **Stopped**: Agent is not running.
*   **Starting**: Agent is starting up and executing its boot sequence.
*   **Running**: Agent is running and ready to accept vsock requests.
*   **Stopping**: Agent is shutting down gracefully.
*   **Implementation:** `src/agent/manager.rs:88-108` [src/agent/manager.rs:88-108]()

Sources: [src/agent/manager.rs:88-108]()

### Record States (`RecordState`)
Used in the SQLite database (`SmolvmDb`) to track persisted machine metadata [src/config.rs:37-70]().
*   **Created**: Entry exists in DB but process hasn't started [src/config.rs:39-41]().
*   **Running**: Process is active (tracked via PID and `pid_start_time`) [src/config.rs:43-46]().
*   **Stopped**: Process has exited [src/config.rs:47-47]().
*   **Paused**: Execution is saved durably; use resume rather than a fresh boot [src/config.rs:48-48]().
*   **Pausing**: A final execution boundary is being saved before stopping [src/config.rs:50-50]().
*   **Failed**: VM crashed or error [src/config.rs:52-52]().
*   **Unreachable**: libkrun VMM process is alive but the guest agent is not responding to vsock pings [src/config.rs:54-60]().
*   **Frozen**: libkrun VMM process is alive but deliberately frozen as a fork base [src/config.rs:61-69]().
*   **Implementation:** `src/config.rs:37-70` [src/config.rs:37-70]()

Sources: [src/config.rs:37-70]()

### Disk Types
`smolvm` differentiates between two primary persistent disk roles:
*   **StorageDisk**: Holds the OCI image cache, layers, and manifests, mounted at `/storage`.
*   **OverlayDisk**: Provides a persistent copy-on-write layer for the VM root filesystem.

Sources: [src/portable_checkpoint.rs:56-62]()