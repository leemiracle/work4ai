<!-- source: DeepWiki mcp.deepwiki.com · repo kata-containers/kata-containers · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/Developer-Guide.md](docs/Developer-Guide.md)
- [docs/README.md](docs/README.md)
- [docs/Toolchain-Guidance.md](docs/Toolchain-Guidance.md)
- [docs/Upgrading.md](docs/Upgrading.md)
- [docs/design/architecture/README.md](docs/design/architecture/README.md)
- [docs/design/architecture/background.md](docs/design/architecture/background.md)
- [docs/design/architecture/example-command.md](docs/design/architecture/example-command.md)
- [docs/design/architecture/guest-assets.md](docs/design/architecture/guest-assets.md)
- [docs/design/architecture/history.md](docs/design/architecture/history.md)
- [docs/design/architecture/storage.md](docs/design/architecture/storage.md)
- [docs/design/virtualization.md](docs/design/virtualization.md)
- [docs/how-to/containerd-kata.md](docs/how-to/containerd-kata.md)
- [docs/how-to/how-to-import-kata-logs-with-fluentd.md](docs/how-to/how-to-import-kata-logs-with-fluentd.md)
- [docs/how-to/how-to-use-kata-containers-with-firecracker.md](docs/how-to/how-to-use-kata-containers-with-firecracker.md)
- [docs/how-to/how-to-use-virtio-fs-with-kata.md](docs/how-to/how-to-use-virtio-fs-with-kata.md)
- [docs/hypervisors.md](docs/hypervisors.md)
- [docs/install/README.md](docs/install/README.md)
- [docs/install/minikube-installation-guide.md](docs/install/minikube-installation-guide.md)
- [docs/quick-start-guide.md](docs/quick-start-guide.md)
- [docs/threat-model/threat-model-boundaries.svg](docs/threat-model/threat-model-boundaries.svg)
- [docs/threat-model/threat-model.md](docs/threat-model/threat-model.md)
- [docs/use-cases/using-Intel-QAT-and-kata.md](docs/use-cases/using-Intel-QAT-and-kata.md)
- [docs/use-cases/using-Intel-SGX-and-kata.md](docs/use-cases/using-Intel-SGX-and-kata.md)
- [docs/use-cases/using-SRIOV-and-kata.md](docs/use-cases/using-SRIOV-and-kata.md)
- [src/agent/README.md](src/agent/README.md)
- [src/runtime-rs/README.md](src/runtime-rs/README.md)
- [src/runtime-rs/crates/shim-ctl/README.md](src/runtime-rs/crates/shim-ctl/README.md)
- [src/runtime-rs/docs/images/crate-overview.drawio](src/runtime-rs/docs/images/crate-overview.drawio)
- [src/runtime-rs/docs/images/crate-overview.svg](src/runtime-rs/docs/images/crate-overview.svg)
- [src/runtime/README.md](src/runtime/README.md)
- [src/runtime/virtcontainers/README.md](src/runtime/virtcontainers/README.md)
- [src/tools/agent-ctl/README.md](src/tools/agent-ctl/README.md)
- [tests/README.md](tests/README.md)
- [tools/osbuilder/rootfs-builder/README.md](tools/osbuilder/rootfs-builder/README.md)
- [tools/packaging/kernel/README.md](tools/packaging/kernel/README.md)
- [utils/README.md](utils/README.md)

</details>



This document provides an overview of the architectural design of Kata Containers, describing the key components and their interactions that enable secure container isolation using lightweight virtual machines. For detailed information about specific implementations, see [Runtime (Go Implementation)](#2.2) and [Runtime-RS (Rust Implementation)](#2.3).

## High-Level Overview

Kata Containers provides container-like user experience with VM-level isolation, combining the benefits of containers and traditional VMs. Unlike traditional container runtimes that rely on Linux namespaces for isolation, Kata Containers launches each container or pod within a lightweight VM, providing stronger security boundaries.

```mermaid
flowchart TD
    subgraph "Host_System"["Host System"]
        ContainerManager["Container Manager (e.g., containerd, CRI-O)"] --> |"OCI Runtime API"| KataRuntime["Kata Runtime (shimv2)"]
        KataRuntime --> |"Manages VM lifecycle"| Hypervisor["Hypervisor (e.g., QEMU, Cloud Hypervisor, Dragonball)"]
        Hypervisor --> |"fork/exec"| VMM_Process["VMM Process"]
    end

    subgraph "Guest_VM"["Guest VM"]
        KataAgent["Kata Agent"] --> |"manages"| Container1["Container 1 (process in guest)"]
        KataAgent --> |"manages"| Container2["Container 2 (process in guest)"]
    end

    KataRuntime <--> |"ttrpc/gRPC (virtio-vsock)"| KataAgent
```

Sources:
- [docs/design/architecture/README.md:49-83]()
- [docs/design/virtualization.md:13-19]()
- [src/agent/README.md:59-63]()

## Core Components

### Runtime

The Kata Containers runtime is responsible for managing the lifecycle of containers within virtual machines. It acts as a bridge between container managers and hypervisors. There are two implementations:

1.  **Go implementation (`src/runtime`)**: The original implementation providing a `containerd` shim v2 interface [src/runtime/README.md:11-12](). It uses the `virtcontainers` package to abstract sandbox and container management [src/runtime/README.md:22-23](). For details, see [Runtime (Go Implementation)](#2.2).
2.  **Rust implementation (`src/runtime-rs`)**: A newer implementation focused on performance and safety, utilizing a crate-based architecture for hypervisor and resource management [src/runtime-rs/README.md:1-10](). This is the default and recommended choice since the 4.0.0 release [docs/installation.md:3-6](). For details, see [Runtime-RS (Rust Implementation)](#2.3).

Key responsibilities of the runtime include creating and managing VMs through hypervisors, setting up networking and storage mounts, and relaying OCI commands to the guest agent via the Kata Agent protocols [docs/design/architecture/README.md:157-167]().

Sources:
- [docs/installation.md:3-6]()
- [docs/design/architecture/README.md:157-167]()
- [src/runtime/README.md:11-12]()
- [src/runtime/README.md:22-23]()
- [src/runtime-rs/README.md:1-10]()

### Agent

The Kata Agent (`src/agent`) is a long-running process that runs inside the guest VM. It is responsible for creating and managing the lifecycle of containers within the VM [src/agent/README.md:5-14](). The host runtime communicates with the agent using a ttRPC based API protocol defined by protocol buffers [src/agent/README.md:59-63](). The agent handles tasks such as mounting filesystems, setting up container namespaces, and executing the workload process.

For details, see [Agent](#2.1).

Sources:
- [src/agent/README.md:5-14]()
- [src/agent/README.md:59-63]()

### Hypervisors

Kata Containers supports multiple hypervisors, each with different characteristics and use cases [docs/design/virtualization.md:99-102](). The runtime interacts with these Virtual Machine Monitors (VMMs) to create and manage the guest VMs.

| Hypervisor | Language | Architectures | Type | Key Characteristics |
|---|---|---|---|---|
| **QEMU** | C | x86_64, aarch64, ppc64le, s390x, risc-v | Type 2 (KVM) | Most mature and feature-complete, supports GPU and confidential computing [docs/design/virtualization.md:111-112](). |
| **Cloud Hypervisor** | Rust | x86_64, aarch64 | Type 2 (KVM) | Modern VMM designed for cloud workloads, focuses on performance and security [docs/design/virtualization.md:180-181](). |
| **Firecracker** | Rust | x86_64, aarch64 | Type 2 (KVM) | Minimal and lightweight microVM for serverless functions [docs/design/virtualization.md:197-198](). |
| **Dragonball** | Rust | x86_64, aarch64 | Type 2 (KVM) Built-in | Built-in VMM integrated directly into the Rust runtime, optimized for container workloads with zero IPC overhead [docs/design/virtualization.md:143-148](). |

All supported hypervisors use KVM (Kernel-based Virtual Machine) as the underlying hardware virtualization interface on Linux [docs/design/virtualization.md:109-109]().

For details, see [Dragonball VMM](#2.4).

Sources:
- [docs/design/virtualization.md:99-102]()
- [docs/design/virtualization.md:109-109]()
- [docs/design/virtualization.md:111-112]()
- [docs/design/virtualization.md:143-148]()
- [docs/design/virtualization.md:180-181]()
- [docs/design/virtualization.md:197-198]()

## Sandbox and Container Abstractions

Kata Containers maps container concepts to virtualization technologies using a three-layer model: CRI API Constructs → VM Abstractions → Para-virtualized Devices [docs/design/virtualization.md:35-37]().

```mermaid
classDiagram
    direction LR
    class CRI_API_Constructs {
        <<Layer 1>>
        PodSandbox
        Container
        Network
        Storage
        RuntimeConfig
    }
    class VM_Abstractions {
        <<Layer 2>>
        VirtualMachine
        ProcessInGuestOS
        VirtualNIC
        VirtualBlockDeviceOrFilesystem
        VMResources
    }
    class Para_Virtualized_Devices {
        <<Layer 3>>
        virtio_net
        virtio_block
        virtio_scsi
        virtio_fs
        virtio_vsock
        VFIO
    }

    CRI_API_Constructs --> VM_Abstractions : "translates to"
    VM_Abstractions --> Para_Virtualized_Devices : "realized by"

    CRI_API_Constructs : Pod Sandbox (Isolated execution environment)
    CRI_API_Constructs : Container (Process workload within sandbox)
    VM_Abstractions : Virtual Machine (for Pod Sandbox)
    VM_Abstractions : Process/namespace in guest OS (for Container)
    Para_Virtualized_Devices : virtio-vsock (Agent Communication)
    Para_Virtualized_Devices : virtio-fs (Shared Filesystem)
```

The `Pod Sandbox` is the primary unit of isolation, mapping directly to a Virtual Machine. A `Container` is a process workload running within the guest OS of a sandbox [docs/design/virtualization.md:58-62]().

Sources:
- [docs/design/virtualization.md:35-37]()
- [docs/design/virtualization.md:58-62]()

## Storage and Networking

### Storage Architecture
Kata Containers supports various storage mechanisms to make the container image available to the workload. `virtio-fs` is a key technology for sharing filesystems between the host and guest, providing an overlay filesystem mount point for the container's root filesystem [docs/design/architecture/storage.md:22-27](). For block-based graph drivers, `virtio-scsi` is used to share the workload image [docs/design/architecture/storage.md:16-19](). Additionally, the `devicemapper` snapshotter can directly use underlying block devices for improved I/O performance [docs/design/architecture/storage.md:33-40]().

Sources:
- [docs/design/architecture/storage.md:16-19]()
- [docs/design/architecture/storage.md:22-27]()
- [docs/design/architecture/storage.md:33-40]()

### Networking Architecture
Networking in Kata Containers transparently connects `veth` interfaces (used by container engines) with `TAP` interfaces (used by VMs) using Traffic Control (TC) filters [docs/design/architecture/networking.md:18-22](). This allows the VM to have network connectivity isolated from the host network. Kata Containers also supports network hotplug, allowing dynamic addition and removal of network endpoints and manipulation of the guest route table [docs/design/architecture/networking.md:43-46]().

```mermaid
graph TD
    subgraph "Host Network Namespace"
        ContainerEngine["Container Engine"]
        VETH_Host["veth (host side)"]
        TC_Filter["Traffic Control Filter"]
        TAP_Host["TAP Device (host side)"]
    end

    subgraph "Guest VM"
        TAP_Guest["TAP Device (guest side)"]
        GuestKernel["Guest Kernel"]
        ContainerNetworkNamespace["Container Network Namespace (in guest)"]
        VETH_Guest["veth (guest side)"]
    end

    ContainerEngine --> VETH_Host
    VETH_Host <--> TC_Filter
    TC_Filter <--> TAP_Host
    TAP_Host <--> TAP_Guest
    TAP_Guest --> GuestKernel
    GuestKernel --> ContainerNetworkNamespace
    ContainerNetworkNamespace --> VETH_Guest
```

Sources:
- [docs/design/architecture/networking.md:18-22]()
- [docs/design/architecture/networking.md:43-46]()

## Confidential Containers and Security

Kata Containers provides strong workload isolation using hardware virtualization technology. It integrates with Trusted Execution Environments (TEEs) such as Intel TDX, AMD SEV-SNP, and IBM Secure Execution (SE) to enable Confidential Containers [docs/design/virtualization.md:209-211](). This involves features like hardware-based memory encryption, remote attestation, and policy enforcement within the guest agent. The `genpolicy` tool is used to generate OPA-based agent policies from Kubernetes YAML files, which are then enforced by the agent [docs/design/architecture/README.md:200-202]().

For details, see [Confidential Containers and Security](#2.5).

Sources:
- [docs/design/architecture/README.md:200-202]()
- [docs/design/virtualization.md:209-211]()

## Shared Libraries and Protocols

To facilitate communication and code reuse across its components, Kata Containers utilizes shared libraries and well-defined protocols. The Kata runtime communicates with the Kata agent using a ttRPC based API protocol, which is defined by a set of protocol buffers files [src/agent/README.md:59-63](). These protocol definitions are used to generate bindings for both the Go runtime and the Rust agent. Common Rust library crates (e.g., `kata-types`, `kata-sys-util`, `protocols`, `logging`, `mem-agent`) are also used to share functionality across the Rust-based components.

For details, see [Shared Libraries and Protocols](#2.6).

Sources:
- [src/agent/README.md:59-63]()

---

