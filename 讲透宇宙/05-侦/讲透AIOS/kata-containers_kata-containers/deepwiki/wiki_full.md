# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/Developer-Guide.md](docs/Developer-Guide.md)
- [docs/Limitations.md](docs/Limitations.md)
- [docs/README.md](docs/README.md)
- [docs/Release-Process.md](docs/Release-Process.md)
- [docs/Toolchain-Guidance.md](docs/Toolchain-Guidance.md)
- [docs/Upgrading.md](docs/Upgrading.md)
- [docs/design/VSocks.md](docs/design/VSocks.md)
- [docs/design/architecture/kubernetes.md](docs/design/architecture/kubernetes.md)
- [docs/design/kata-design-requirements.md](docs/design/kata-design-requirements.md)
- [docs/design/vcpu-handling-runtime-go.md](docs/design/vcpu-handling-runtime-go.md)
- [docs/design/vcpu-handling-runtime-rs.md](docs/design/vcpu-handling-runtime-rs.md)
- [docs/design/virtualization.md](docs/design/virtualization.md)
- [docs/how-to/containerd-kata.md](docs/how-to/containerd-kata.md)
- [docs/how-to/how-to-import-kata-logs-with-fluentd.md](docs/how-to/how-to-import-kata-logs-with-fluentd.md)
- [docs/how-to/how-to-use-k8s-with-containerd-and-kata.md](docs/how-to/how-to-use-k8s-with-containerd-and-kata.md)
- [docs/how-to/how-to-use-k8s-with-crio-and-kata.md](docs/how-to/how-to-use-k8s-with-crio-and-kata.md)
- [docs/how-to/how-to-use-kata-containers-with-firecracker.md](docs/how-to/how-to-use-kata-containers-with-firecracker.md)
- [docs/how-to/how-to-use-the-kata-agent-policy.md](docs/how-to/how-to-use-the-kata-agent-policy.md)
- [docs/how-to/how-to-use-virtio-fs-with-kata.md](docs/how-to/how-to-use-virtio-fs-with-kata.md)
- [docs/how-to/privileged.md](docs/how-to/privileged.md)
- [docs/how-to/service-mesh.md](docs/how-to/service-mesh.md)
- [docs/hypervisors.md](docs/hypervisors.md)
- [docs/install/README.md](docs/install/README.md)
- [docs/install/minikube-installation-guide.md](docs/install/minikube-installation-guide.md)
- [docs/quick-start-guide.md](docs/quick-start-guide.md)
- [docs/threat-model/threat-model-boundaries.svg](docs/threat-model/threat-model-boundaries.svg)
- [docs/threat-model/threat-model.md](docs/threat-model/threat-model.md)
- [docs/use-cases/using-Intel-QAT-and-kata.md](docs/use-cases/using-Intel-QAT-and-kata.md)
- [docs/use-cases/using-Intel-SGX-and-kata.md](docs/use-cases/using-Intel-SGX-and-kata.md)
- [docs/use-cases/using-SRIOV-and-kata.md](docs/use-cases/using-SRIOV-and-kata.md)
- [src/runtime-rs/README.md](src/runtime-rs/README.md)
- [src/runtime-rs/crates/shim-ctl/README.md](src/runtime-rs/crates/shim-ctl/README.md)
- [src/runtime-rs/docs/images/crate-overview.drawio](src/runtime-rs/docs/images/crate-overview.drawio)
- [src/runtime-rs/docs/images/crate-overview.svg](src/runtime-rs/docs/images/crate-overview.svg)
- [src/runtime/README.md](src/runtime/README.md)
- [src/runtime/virtcontainers/README.md](src/runtime/virtcontainers/README.md)
- [src/tools/genpolicy/genpolicy-auto-generated-policy-details.md](src/tools/genpolicy/genpolicy-auto-generated-policy-details.md)
- [src/tools/genpolicy/samples/pod-one-container.yaml](src/tools/genpolicy/samples/pod-one-container.yaml)
- [tests/README.md](tests/README.md)
- [tools/osbuilder/rootfs-builder/README.md](tools/osbuilder/rootfs-builder/README.md)
- [tools/packaging/kernel/README.md](tools/packaging/kernel/README.md)
- [tools/packaging/release/README.md](tools/packaging/release/README.md)
- [utils/README.md](utils/README.md)

</details>



Kata Containers is an open-source project and community working to build a standard implementation of lightweight Virtual Machines (VMs) that feel and perform like containers, but provide the workload isolation and security advantages of VMs [README.md:18-21](). This repository contains the code for Kata Containers 2.0 and newer releases [README.md:10-11]().

## System Purpose and Scope

The primary goal of Kata Containers is to provide a secure container runtime where each container or pod runs within its own hardware-isolated VM [docs/Limitations.md:12-14](). This architecture provides a second layer of defense using hardware virtualization technology [docs/design/architecture/README.md:5-10]().

### Platform Support
Kata Containers runs on 64-bit systems supporting the following technologies:
| Architecture | Virtualization technology |
|--------------|---------------------------|
| `x86_64`, `amd64` | Intel VT-x, AMD SVM |
| `aarch64` (`arm64`) | ARM Hyp |
| `ppc64le` | IBM Power |
| `s390x` | IBM Z & LinuxONE SIE |

Sources: [README.md:30-38]()

## High-Level Architecture

The system follows a "shim v2" architecture, which allows a container manager (like `containerd` or `CRI-O`) to communicate with a single runtime instance per Pod [docs/design/architecture/README.md:47-52]().

### Structural Overview: Code to System Mapping

The following diagram bridges the high-level system components to their specific implementation locations and key entities within the codebase.

```mermaid
flowchart TD
    subgraph "Host Space"
        subgraph "Runtime Implementations"
            GoRuntime["src/runtime (Go)"]
            RustRuntime["src/runtime-rs (Rust)"]
        end
        
        ShimV2["containerd-shim-kata-v2"]
        VMM["Hypervisor / VMM"]
        
        GoRuntime --> |builds| ShimV2
        RustRuntime --> |builds| ShimV2
    end

    subgraph "Guest VM Space"
        Agent["src/agent (Kata Agent)"]
        Kernel["Guest Kernel"]
        RootFS["Guest Image / Rootfs"]
        
        Agent --> |manages| Workload["Container Workload"]
    end

    ShimV2 --> |executes| VMM
    VMM --> |boots| Kernel
    Kernel --> |mounts| RootFS
    ShimV2 <--> |ttRPC over VSOCK| Agent
```

Sources: [README.md:120-125](), [src/runtime/README.md:20-24](), [src/agent/README.md:5-13](), [docs/design/architecture/README.md:79-88]()

## Main Components

### 1. Runtimes
Kata Containers provides two primary runtime implementations that act as the `containerd-shim-v2`:
*   **Go Runtime**: The mature implementation located in `src/runtime`. It leverages the `virtcontainers` package to provide an OCI-compliant runtime [src/runtime/README.md:18-24]().
*   **Rust Runtime (`runtime-rs`)**: A Rust-based implementation located in `src/runtime-rs`, designed for performance and memory safety [README.md:123]().

### 2. Kata Agent
The `kata-agent` is a long-running process that runs inside the guest VM [src/agent/README.md:5-7](). It is responsible for:
*   Managing the lifecycle of containers inside the VM [src/agent/README.md:12-13]().
*   Communicating with the runtime via a ttRPC-based API protocol [src/agent/README.md:61]().
*   Configuring the guest environment based on kernel command-line options like `agent.log` or `agent.devmode` [src/agent/README.md:119-127]().

### 3. Hypervisors and VMMs
Kata supports multiple hypervisors to create the VM boundary:
*   **QEMU**: Full-featured hypervisor with broad architecture support [docs/design/virtualization.md:37-45]().
*   **Cloud Hypervisor**: A Rust-based VMM focused on cloud workloads [docs/design/virtualization.md:91-95]().
*   **Firecracker**: Minimalist VMM for serverless/function-as-a-service use cases [docs/how-to/how-to-use-kata-containers-with-firecracker.md:1-3]().
*   **Dragonball**: An optional built-in VMM optimized for container workloads [README.md:125]().

Sources: [README.md:116-145](), [docs/design/virtualization.md:131-138](), [docs/how-to/how-to-use-kata-containers-with-firecracker.md:1-3]()

## Data Flow: Container Creation

The following diagram maps the logical flow of container creation to the specific code entities involved in the process.

```mermaid
sequenceDiagram
    participant CRI as containerd (CRI)
    participant Shim as containerd-shim-kata-v2 (src/runtime)
    participant VMM as Hypervisor (QEMU/CLH/Dragonball)
    participant Agent as kata-agent (src/agent)

    CRI->>Shim: CreateTask (Shim V2 API)
    Note over Shim: Load configuration.toml
    Shim->>VMM: Launch VM (virtcontainers/hypervisor.go)
    VMM->>Agent: Boot Guest (Kernel + Rootfs)
    Shim->>Agent: CreateSandbox (ttRPC /protocols/protos)
    Agent->>Agent: Setup Guest Namespaces
    Shim->>Agent: CreateContainer
    Agent->>Agent: Start Workload Process
    Agent-->>Shim: Success
    Shim-->>CRI: Task Created
```

Sources: [docs/design/architecture/README.md:150-166](), [src/agent/README.md:61-64](), [src/runtime/README.md:43-48]()

## Key Technical Concepts

### Configuration
The system is configured via a single `configuration.toml` file, which includes sections for the runtime, agent, and hypervisor [README.md:81-85](). The runtime looks for this file in prioritized locations, including `/etc/kata-containers/configuration.toml` and `/usr/share/defaults/kata-containers/configuration.toml` [src/runtime/README.md:118-125]().

### Guest Assets
To boot the VM, Kata requires:
*   **Guest Kernel**: A Linux kernel optimized for fast boot [README.md:136](). The `build-kernel.sh` script in `tools/packaging/kernel` automates the kernel build process [tools/packaging/kernel/README.md:3-5]().
*   **Guest Image**: Either an `initrd` or a `rootfs` image containing the `kata-agent` [docs/Developer-Guide.md:68-75]().

### Networking and Storage
*   **Networking**: Kata typically uses `virtio-net` for VM networking [docs/design/virtualization.md:49](). Host networking is generally not supported due to the VM boundary [docs/Limitations.md:105-110]().
*   **Storage**: Filesystem sharing is often handled via `virtio-fs` or `virtio-9p` [docs/design/virtualization.md:50]().

Sources: [src/runtime/README.md:43-48](), [docs/Developer-Guide.md:88-91](), [docs/design/virtualization.md:46-53](), [tools/packaging/kernel/README.md:3-5]()

## Developer Tooling

The repository includes several utilities for developers:
*   `kata-runtime check`: Determines if the host system is capable of running Kata Containers [README.md:42-48]().
*   `kata-ctl`: Provides advanced commands and debug facilities [README.md:140]().
*   `agent-ctl`: Allows low-level access for testing the agent API directly [README.md:141]().
*   `kata-monitor`: A daemon for collecting metrics [src/runtime/README.md:13]().

Sources: [README.md:133-145](), [src/runtime/README.md:9-14]()

---

# Page: Architecture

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

# Page: Agent

# Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/architecture/README.md](docs/design/architecture/README.md)
- [docs/design/architecture/background.md](docs/design/architecture/background.md)
- [docs/design/architecture/example-command.md](docs/design/architecture/example-command.md)
- [docs/design/architecture/guest-assets.md](docs/design/architecture/guest-assets.md)
- [docs/design/architecture/history.md](docs/design/architecture/history.md)
- [docs/design/architecture/storage.md](docs/design/architecture/storage.md)
- [src/agent/Cargo.toml](src/agent/Cargo.toml)
- [src/agent/README.md](src/agent/README.md)
- [src/agent/policy/Cargo.toml](src/agent/policy/Cargo.toml)
- [src/agent/policy/src/policy.rs](src/agent/policy/src/policy.rs)
- [src/agent/rustjail/Cargo.toml](src/agent/rustjail/Cargo.toml)
- [src/agent/rustjail/src/cgroups/fs/mod.rs](src/agent/rustjail/src/cgroups/fs/mod.rs)
- [src/agent/rustjail/src/cgroups/mock.rs](src/agent/rustjail/src/cgroups/mock.rs)
- [src/agent/rustjail/src/cgroups/mod.rs](src/agent/rustjail/src/cgroups/mod.rs)
- [src/agent/rustjail/src/cgroups/systemd/cgroups_path.rs](src/agent/rustjail/src/cgroups/systemd/cgroups_path.rs)
- [src/agent/rustjail/src/cgroups/systemd/common.rs](src/agent/rustjail/src/cgroups/systemd/common.rs)
- [src/agent/rustjail/src/cgroups/systemd/dbus_client.rs](src/agent/rustjail/src/cgroups/systemd/dbus_client.rs)
- [src/agent/rustjail/src/cgroups/systemd/interface/system.rs](src/agent/rustjail/src/cgroups/systemd/interface/system.rs)
- [src/agent/rustjail/src/cgroups/systemd/manager.rs](src/agent/rustjail/src/cgroups/systemd/manager.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/cpu.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/cpu.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/cpuset.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/cpuset.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/memory.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/memory.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/pids.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/pids.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/transformer.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/transformer.rs)
- [src/agent/rustjail/src/container.rs](src/agent/rustjail/src/container.rs)
- [src/agent/rustjail/src/lib.rs](src/agent/rustjail/src/lib.rs)
- [src/agent/rustjail/src/mount.rs](src/agent/rustjail/src/mount.rs)
- [src/agent/rustjail/src/process.rs](src/agent/rustjail/src/process.rs)
- [src/agent/rustjail/src/seccomp.rs](src/agent/rustjail/src/seccomp.rs)
- [src/agent/rustjail/src/validator.rs](src/agent/rustjail/src/validator.rs)
- [src/agent/src/confidential_data_hub/mod.rs](src/agent/src/confidential_data_hub/mod.rs)
- [src/agent/src/config.rs](src/agent/src/config.rs)
- [src/agent/src/device/block_device_handler.rs](src/agent/src/device/block_device_handler.rs)
- [src/agent/src/device/mod.rs](src/agent/src/device/mod.rs)
- [src/agent/src/device/network_device_handler.rs](src/agent/src/device/network_device_handler.rs)
- [src/agent/src/device/nvdimm_device_handler.rs](src/agent/src/device/nvdimm_device_handler.rs)
- [src/agent/src/device/scsi_device_handler.rs](src/agent/src/device/scsi_device_handler.rs)
- [src/agent/src/device/vfio_device_handler.rs](src/agent/src/device/vfio_device_handler.rs)
- [src/agent/src/linux_abi.rs](src/agent/src/linux_abi.rs)
- [src/agent/src/main.rs](src/agent/src/main.rs)
- [src/agent/src/mount.rs](src/agent/src/mount.rs)
- [src/agent/src/namespace.rs](src/agent/src/namespace.rs)
- [src/agent/src/netlink.rs](src/agent/src/netlink.rs)
- [src/agent/src/policy.rs](src/agent/src/policy.rs)
- [src/agent/src/rpc.rs](src/agent/src/rpc.rs)
- [src/agent/src/sandbox.rs](src/agent/src/sandbox.rs)
- [src/agent/src/signal.rs](src/agent/src/signal.rs)
- [src/agent/src/storage/bind_watcher_handler.rs](src/agent/src/storage/bind_watcher_handler.rs)
- [src/agent/src/storage/block_handler.rs](src/agent/src/storage/block_handler.rs)
- [src/agent/src/storage/ephemeral_handler.rs](src/agent/src/storage/ephemeral_handler.rs)
- [src/agent/src/storage/fs_handler.rs](src/agent/src/storage/fs_handler.rs)
- [src/agent/src/storage/image_pull_handler.rs](src/agent/src/storage/image_pull_handler.rs)
- [src/agent/src/storage/local_handler.rs](src/agent/src/storage/local_handler.rs)
- [src/agent/src/storage/mod.rs](src/agent/src/storage/mod.rs)
- [src/agent/src/storage/multi_layer_erofs.rs](src/agent/src/storage/multi_layer_erofs.rs)
- [src/agent/src/uevent.rs](src/agent/src/uevent.rs)
- [src/agent/src/watcher.rs](src/agent/src/watcher.rs)
- [src/agent/vsock-exporter/Cargo.toml](src/agent/vsock-exporter/Cargo.toml)
- [src/agent/vsock-exporter/src/lib.rs](src/agent/vsock-exporter/src/lib.rs)
- [src/libs/pod-resources-rs/Cargo.toml](src/libs/pod-resources-rs/Cargo.toml)
- [src/libs/pod-resources-rs/proto/pod_resources.proto](src/libs/pod-resources-rs/proto/pod_resources.proto)
- [src/libs/pod-resources-rs/src/lib.rs](src/libs/pod-resources-rs/src/lib.rs)
- [src/libs/pod-resources-rs/src/pod_resources/mod.rs](src/libs/pod-resources-rs/src/pod_resources/mod.rs)
- [src/libs/pod-resources-rs/src/pod_resources/v1.rs](src/libs/pod-resources-rs/src/pod_resources/v1.rs)
- [src/tools/agent-ctl/README.md](src/tools/agent-ctl/README.md)
- [src/tools/genpolicy/.gitignore](src/tools/genpolicy/.gitignore)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/container_image/pod.yaml](src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/container_image/pod.yaml)
- [tests/integration/kubernetes/k8s-policy-hard-coded.bats](tests/integration/kubernetes/k8s-policy-hard-coded.bats)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-hard-coded.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-hard-coded.yaml)

</details>



The Kata Agent is a critical component in the Kata Containers architecture. It runs inside the guest VM and acts as the container management service, bridging the host Kata runtime and the container workloads inside the VM. Its responsibilities include handling container lifecycle operations, managing container namespaces and cgroups, dealing with device hotplug events, and supporting confidential computing features.

---

## Overview

The Kata Agent runs as PID 1 inside the guest VM, implementing the OCI (Open Container Initiative) runtime specification for containers. It listens for RPC calls from the Kata Runtime over a lightweight RPC mechanism called ttrpc, transmitted via a vsock connection.

At a high level, the Kata Agent:

- Receives OCI container commands and specifications from the runtime.
- Manages sandbox-level state including the containers in the VM, network, mounts, and namespaces.
- Performs container lifecycle actions (create, start, exec, kill, delete).
- Configures device hotplug and storage.
- Enforces guest policy when enabled.
- Supports confidential computing components integration.

```mermaid
flowchart TD
    subgraph "Host"
        Runtime["Kata Runtime"]
    end
    
    subgraph "Guest VM"
        Agent["Kata Agent (PID 1)"]
        Container1["Container 1"]
        Container2["Container 2"]
        
        Agent -->|Manages| Container1
        Agent -->|Manages| Container2
    end
    
    Runtime <-->|"ttrpc over vsock"| Agent
```

**Sources:**

- [src/agent/src/main.rs:116-122]() (AGENT_CONFIG and initialization)
- [src/agent/src/main.rs:200-226]() (Agent initialization as init)
- [src/agent/src/rpc.rs:191-195]() (AgentService struct definition)

---

## Architecture

The Kata Agent is written in Rust, structured into modular components that collectively provide container and sandbox management functionality.

Key components:

- **AgentService (rpc.rs)**: Exposes the ttrpc RPC interface, dispatching container and sandbox operations.
- **Sandbox (sandbox.rs)**: Maintains the VM sandbox state - containers, network, namespaces, mounts.
- **LinuxContainer (rustjail/src/container.rs)**: Implements OCI Linux container runtime primitives.
- **Process (rustjail/src/process.rs)**: Wraps container processes and lifecycle management.
- **Mount (mount.rs, rustjail/src/mount.rs)**: Provides mount and filesystem management utilities.
- **Network (network.rs, netlink.rs)**: Manages guest network interfaces, IPs, routes.
- **Storage (storage/mod.rs)**: Storage and ephemeral mount management.
- **Cgroups (rustjail/src/cgroups/fs/mod.rs, rustjail/src/cgroups/mod.rs)**: Manages cgroup resource controls.

```mermaid
flowchart TD
    AgentService["AgentService\n(src/rpc.rs)"]
    Sandbox["Sandbox\n(src/sandbox.rs)"]
    LinuxContainer["LinuxContainer\n(rustjail/src/container.rs)"]
    Process["Process\n(rustjail/src/process.rs)"]
    Mount["Mount\n(src/mount.rs, rustjail/src/mount.rs)"]
    Network["Network\n(src/network.rs, src/netlink.rs)"]
    Storage["Storage\n(src/storage/mod.rs)"]
    Cgroups["Cgroups\n(rustjail/src/cgroups/fs/mod.rs)"]

    AgentService --> Sandbox
    Sandbox --> LinuxContainer
    LinuxContainer --> Process
    LinuxContainer --> Mount
    LinuxContainer --> Cgroups
    Sandbox --> Network
    Sandbox --> Storage
```

**Sources:**

- [src/agent/src/rpc.rs:191-195]()
- [src/agent/src/sandbox.rs:115-139]()
- [src/agent/rustjail/src/container.rs:200-270]()
- [src/agent/rustjail/src/process.rs:70-110]()

---

## Core Components

### AgentService

The `AgentService` struct is the main RPC service interface implemented in `src/rpc.rs`. Through ttrpc, it offers RPC methods used by the Kata runtime to operate containers inside the VM.

It supports major container operations such as:

| Method                | Description                                            | Source                      |
|-----------------------|--------------------------------------------------------|-----------------------------|
| `do_create_container` | Creates and initializes a new container.               | [src/agent/src/rpc.rs:199-354]()  |
| `do_start_container`  | Starts the container's init process.                    | [src/agent/src/rpc.rs:357-380]()  |
| `do_remove_container` | Stops and deletes the container, cleaning resources.   | [src/agent/src/rpc.rs:382-423]()  |
| `do_exec_process`     | Runs an additional process in an existing container.   | [src/agent/src/rpc.rs:425-458]()  |
| `do_update_interface` | Updates network interfaces dynamically inside guest.   | [src/agent/src/rpc.rs:556-574]()  |

Additionally, the service manages sandbox-wide features like storage and device hotplug events, uevents, and sandbox lifecycle.

**Sources:**

- [src/agent/src/rpc.rs:191-195]()
- [src/agent/src/rpc.rs:752-816]()

### Sandbox

The `Sandbox` struct (in `src/sandbox.rs`) represents the VM-level sandbox grouping of containers. It manages:

- A map of containers (`HashMap<String, LinuxContainer>`).
- Shared namespaces for UTS, IPC, and optionally PID namespace.
- VM-level network interfaces and routing.
- Storage devices state.
- Device and uevent watchers.
- PCI device mappings.

It maintains internal state and APIs for managing container lifecycles and updating sandbox-level configuration.

```mermaid
classDiagram
class Sandbox {
    +id: String
    +containers: HashMap~String, LinuxContainer~
    +network: Network
    +shared_utsns: Namespace
    +shared_ipcns: Namespace
    +sandbox_pidns: Option~Namespace~
    +storages: HashMap~String, StorageState~
    +add_sandbox_storage(path: &str, shared: bool) async -> StorageState
    +update_sandbox_storage(path: &str, device: Arc<dyn StorageDevice>) -> Result<Arc<dyn StorageDevice>, Arc<dyn StorageDevice>>
}
```

**Sources:**

- [src/agent/src/sandbox.rs:115-139]()
- [src/agent/src/sandbox.rs:181-215]()

### LinuxContainer and rustjail

The `LinuxContainer` struct (from `rustjail/src/container.rs`) implements container runtime primitives adhering to OCI specs. It manages:

- Container namespaces.
- Mount points.
- Cgroups resource controls.
- Execution of container init and exec processes.
- Selinux and seccomp configuration.

The `rustjail` crate encapsulates lower-level container runtime functionalities used by the agent internally.

**Sources:**

- [src/agent/rustjail/src/container.rs:255-270]()
- [src/agent/rustjail/src/container.rs:300-340]()

---

## Container Lifecycle

Container lifecycle operations are initiated by the Kata Runtime and executed inside the VM via ttrpc calls handled by `AgentService`. Typical lifecycle operations:

```mermaid
sequenceDiagram
    participant Runtime as Host Runtime
    participant AS as AgentService (Agent)
    participant SB as Sandbox
    participant LC as LinuxContainer
    
    Runtime->>AS: CreateContainer(Spec)
    AS->>SB: add_storages()
    AS->>SB: add_devices()
    AS->>LC: new(id, config)
    AS-->>Runtime: Success

    Runtime->>AS: StartContainer(id)
    AS->>LC: start()
    LC->>LC: exec() container init process
    AS-->>Runtime: Success
```

On create, the sandbox registers storage and devices, then initializes the container environment. On start, the container init process is executed, bringing the container live.

**Sources:**

- [src/agent/src/rpc.rs:199-354]()
- [src/agent/src/rpc.rs:357-380]()

---

## Resource and Device Management

### Storage and Mounts

The Kata Agent handles a variety of storage backends and mounting strategies, including block devices and ephemeral mounts.

- `baremount` wraps the Linux mount syscall and ensures idempotent mounting (no redundant mounts).
- The `init_rootfs` function prepares the root filesystem for containers according to OCI specs.

```mermaid
flowchart TD
    Mount["Mount (src/mount.rs)"]
    Baremount["baremount()"]
    RootFSPrep["init_rootfs() (rustjail/src/mount.rs)"]

    AgentService --> Mount
    Mount --> Baremount
    Mount --> RootFSPrep
```

**Sources:**

- [src/agent/src/mount.rs:67-122]()
- [src/agent/rustjail/src/mount.rs:167-229]()
- [src/agent/src/storage/mod.rs]()

### Networking

Networking inside the guest is managed through the `rtnetlink` crate and the agent adds/removes guest IP addresses, routes, and updates interfaces.

- `update_interface(iface: &Interface)` finds guest interfaces via hardware address, can rename and bring up/down the link, and configure IP addresses.
- Guest DNS is set up via `setup_guest_dns()`.

**Sources:**

- [src/agent/src/netlink.rs:100-200]()
- [src/agent/src/network.rs:73-73]()

### Cgroups

The Kata agent supports cgroup resource management through integration with the linux cgroups subsystem.

- Supports both systemd and filesystem cgroups.
- Manages resources like CPU, memory, blkio, hugepages and devices.
- Can freeze/unfreeze (pause) containers using freezer cgroup.

```mermaid
flowchart TD
    Cgroups["Cgroups Manager (rustjail/src/cgroups/fs/mod.rs)"]
    LinuxContainer --> Cgroups
    AgentService --> LinuxContainer
```

**Sources:**

- [src/agent/rustjail/src/cgroups/fs/mod.rs:50-140]()
- [src/agent/rustjail/src/container.rs:26-30]()

---

## Confidential Computing Features

The Kata Agent integrates extensible support for Confidential Containers (CoCo) and guest components related to confidential computing.

- Guest components such as *attestation-agent*, *confidential-data-hub*, and *api-server-rest* are launched by the agent as child processes (configured in `src/main.rs`).
- Enforcement of OPA-based guest policies is optionally enabled via the `agent-policy` feature to control RPC requests.
- Secure storage integrity checks and specialized device handling are included.
- These features are key for confidential containers supporting TEEs like Intel TDX, AMD SNP, SEV.

```mermaid
flowchart TD
    Agent["Kata Agent"]
    AttestationAgent["attestation-agent"]
    CDH["confidential-data-hub"]
    ApiServer["api-server-rest"]

    Agent --> AttestationAgent
    Agent --> CDH
    Agent --> ApiServer

    Agent --|Policy Enforcement|--> OPA_Policy["OPA Policy Engine (agent-policy feature)"]
```

**Sources:**

- [src/agent/src/main.rs:85-108]()
- [src/agent/src/rpc.rs:87-88]()
- [src/agent/src/rpc.rs:178-180]()
- [src/agent/src/config.rs:114-150]()

---

## Configuration

Configuration of the Kata Agent is driven by the `AgentConfig` struct (defined in `src/config.rs`), which reads settings from the kernel command line and environment variables.

Key configuration options include:

| Key                            | Description                                  | Source                    |
|--------------------------------|----------------------------------------------|---------------------------|
| `agent.log`                    | Sets the guest logging level                  | [src/agent/src/config.rs] |
| `agent.server_addr`            | Address for agent to bind ttrpc server       | [src/agent/src/config.rs] |
| `agent.debug_console`          | Enables debug console on configured vsock    | [src/agent/src/config.rs] |
| `agent.mem_agent_enable`       | Enables guest memory agent                     | [src/agent/src/config.rs] |
| `agent.secure_storage_integrity` | Enables integrity for secure storage       | [src/agent/src/config.rs] |

The global agent configuration instance is created and initialized during agent startup from `/proc/cmdline`.

**Sources:**

- [src/agent/src/config.rs:125-170]()
- [src/agent/src/main.rs:116-122]()

---

## Error Handling and Logging

The Kata Agent uses the `slog` structured logging crate to produce structured logs with dynamic log level control. Logs can be redirected over vsock ports for host-side collection.

- Agent logging is initialized in `main.rs` and logs can be sent over configured vsock ports.
- RPC error handling maps internal errors to ttrpc/gRPC standard error codes (e.g. NOT_FOUND, INVALID_ARGUMENT) for consistent error propagation to clients.
- Helper functions transform local errors into ttrpc errors with descriptive messages.

**Sources:**

- [src/agent/src/main.rs:163-185]()
- [src/agent/src/rpc.rs:141-153]()

---

This concludes the comprehensive technical summary of the Kata Agent component in Kata Containers. For detailed code-level reading, browsing the cited source files is recommended to understand implementation specifics, data flow, and internal function coordination.

---

# Additional Mermaid Diagram: System names to Code Entities

```mermaid
flowchart TD
    runtime["Kata Runtime (host)"]
    vsock["vsock"]
    ttrpc["ttrpc"]
    agent["Agent (src/main.rs)"]
    rpc_service["AgentService (src/rpc.rs)"]
    sandbox["Sandbox (src/sandbox.rs)"]
    container["LinuxContainer (rustjail/src/container.rs)"]
    proc["Process (rustjail/src/process.rs)"]
    mount["Mount Utilities (src/mount.rs, rustjail/src/mount.rs)"]
    network["Network/Netlink (src/network.rs, src/netlink.rs)"]
    storage["Storage (src/storage/mod.rs)"]
    cgroups["Cgroups Manager (rustjail/src/cgroups/fs/mod.rs)"]
    policy["OPA Policy (agent-policy feature)"]
    coco_comp["Confidential Components (src/main.rs)"]

    runtime -->|RPC via ttrpc over vsock| agent
    agent --> rpc_service
    rpc_service --> sandbox
    sandbox --> container
    container --> proc
    container --> mount
    sandbox --> network
    sandbox --> storage
    container --> cgroups
    rpc_service -->|Enforce| policy
    agent --> coco_comp
```

# Summary Table of Key Source files

| File Path                          | Purpose                                               |
|----------------------------------|-------------------------------------------------------|
| `src/agent/src/main.rs`           | Agent startup, main program logic                    |
| `src/agent/src/rpc.rs`            | RPC service interface and container lifecycle logic  |
| `src/agent/src/sandbox.rs`        | Sandbox container state management                    |
| `src/agent/rustjail/src/container.rs` | OCI container runtime primitives implementation       |
| `src/agent/rustjail/src/process.rs`   | Process lifecycle inside containers                   |
| `src/agent/src/mount.rs`           | Mount utility functions                               |
| `src/agent/rustjail/src/mount.rs`  | Rootfs and mount preparations                         |
| `src/agent/src/netlink.rs`         | Network management via rtnetlink                      |
| `src/agent/src/network.rs`         | Guest network setup and DNS configuration             |
| `src/agent/src/storage/mod.rs`     | Storage and ephemeral mount management                |
| `src/agent/rustjail/src/cgroups/fs/mod.rs` | Cgroups management and resource enforcement           |
| `src/agent/src/config.rs`          | Agent configuration parsing and state                 |
| `src/agent/src/rpc.rs`             | RPC error handling and policy enforcement             |

**Sources:** Aggregate from all citations above.

---

# Page: Runtime (Go Implementation)

# Runtime (Go Implementation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how-to/how-to-set-sandbox-config-kata.md](docs/how-to/how-to-set-sandbox-config-kata.md)
- [src/runtime/Makefile](src/runtime/Makefile)
- [src/runtime/cmd/kata-monitor/main.go](src/runtime/cmd/kata-monitor/main.go)
- [src/runtime/cmd/kata-runtime/factory.go](src/runtime/cmd/kata-runtime/factory.go)
- [src/runtime/cmd/kata-runtime/kata-check_amd64.go](src/runtime/cmd/kata-runtime/kata-check_amd64.go)
- [src/runtime/cmd/kata-runtime/kata-env.go](src/runtime/cmd/kata-runtime/kata-env.go)
- [src/runtime/cmd/kata-runtime/kata-env_test.go](src/runtime/cmd/kata-runtime/kata-env_test.go)
- [src/runtime/cmd/kata-runtime/kata-exec.go](src/runtime/cmd/kata-runtime/kata-exec.go)
- [src/runtime/config/configuration-clh.toml.in](src/runtime/config/configuration-clh.toml.in)
- [src/runtime/config/configuration-fc.toml.in](src/runtime/config/configuration-fc.toml.in)
- [src/runtime/config/configuration-qemu-coco-dev.toml.in](src/runtime/config/configuration-qemu-coco-dev.toml.in)
- [src/runtime/config/configuration-qemu-nvidia-gpu-snp.toml.in](src/runtime/config/configuration-qemu-nvidia-gpu-snp.toml.in)
- [src/runtime/config/configuration-qemu-nvidia-gpu-tdx.toml.in](src/runtime/config/configuration-qemu-nvidia-gpu-tdx.toml.in)
- [src/runtime/config/configuration-qemu-nvidia-gpu.toml.in](src/runtime/config/configuration-qemu-nvidia-gpu.toml.in)
- [src/runtime/config/configuration-qemu-se.toml.in](src/runtime/config/configuration-qemu-se.toml.in)
- [src/runtime/config/configuration-qemu-snp.toml.in](src/runtime/config/configuration-qemu-snp.toml.in)
- [src/runtime/config/configuration-qemu-tdx.toml.in](src/runtime/config/configuration-qemu-tdx.toml.in)
- [src/runtime/config/configuration-qemu.toml.in](src/runtime/config/configuration-qemu.toml.in)
- [src/runtime/config/configuration-stratovirt.toml.in](src/runtime/config/configuration-stratovirt.toml.in)
- [src/runtime/pkg/containerd-shim-v2/container.go](src/runtime/pkg/containerd-shim-v2/container.go)
- [src/runtime/pkg/containerd-shim-v2/container_test.go](src/runtime/pkg/containerd-shim-v2/container_test.go)
- [src/runtime/pkg/containerd-shim-v2/create.go](src/runtime/pkg/containerd-shim-v2/create.go)
- [src/runtime/pkg/containerd-shim-v2/create_test.go](src/runtime/pkg/containerd-shim-v2/create_test.go)
- [src/runtime/pkg/containerd-shim-v2/event_forwarder.go](src/runtime/pkg/containerd-shim-v2/event_forwarder.go)
- [src/runtime/pkg/containerd-shim-v2/event_forwarder_test.go](src/runtime/pkg/containerd-shim-v2/event_forwarder_test.go)
- [src/runtime/pkg/containerd-shim-v2/exec.go](src/runtime/pkg/containerd-shim-v2/exec.go)
- [src/runtime/pkg/containerd-shim-v2/metrics.go](src/runtime/pkg/containerd-shim-v2/metrics.go)
- [src/runtime/pkg/containerd-shim-v2/metrics_test.go](src/runtime/pkg/containerd-shim-v2/metrics_test.go)
- [src/runtime/pkg/containerd-shim-v2/service.go](src/runtime/pkg/containerd-shim-v2/service.go)
- [src/runtime/pkg/device/api/mockDeviceReceiver.go](src/runtime/pkg/device/api/mockDeviceReceiver.go)
- [src/runtime/pkg/device/config/config_test.go](src/runtime/pkg/device/config/config_test.go)
- [src/runtime/pkg/device/config/pmem.go](src/runtime/pkg/device/config/pmem.go)
- [src/runtime/pkg/device/config/pmem_test.go](src/runtime/pkg/device/config/pmem_test.go)
- [src/runtime/pkg/device/const.go](src/runtime/pkg/device/const.go)
- [src/runtime/pkg/device/drivers/generic_test.go](src/runtime/pkg/device/drivers/generic_test.go)
- [src/runtime/pkg/device/manager/manager_test.go](src/runtime/pkg/device/manager/manager_test.go)
- [src/runtime/pkg/govmm/qemu/qemu.go](src/runtime/pkg/govmm/qemu/qemu.go)
- [src/runtime/pkg/govmm/qemu/qemu_arch_base_test.go](src/runtime/pkg/govmm/qemu/qemu_arch_base_test.go)
- [src/runtime/pkg/govmm/qemu/qemu_s390x_test.go](src/runtime/pkg/govmm/qemu/qemu_s390x_test.go)
- [src/runtime/pkg/govmm/qemu/qemu_test.go](src/runtime/pkg/govmm/qemu/qemu_test.go)
- [src/runtime/pkg/govmm/qemu/qmp.go](src/runtime/pkg/govmm/qemu/qmp.go)
- [src/runtime/pkg/govmm/qemu/qmp_test.go](src/runtime/pkg/govmm/qemu/qmp_test.go)
- [src/runtime/pkg/hypervisors/hypervisor_state.go](src/runtime/pkg/hypervisors/hypervisor_state.go)
- [src/runtime/pkg/kata-monitor/cri.go](src/runtime/pkg/kata-monitor/cri.go)
- [src/runtime/pkg/kata-monitor/metrics.go](src/runtime/pkg/kata-monitor/metrics.go)
- [src/runtime/pkg/kata-monitor/metrics_test.go](src/runtime/pkg/kata-monitor/metrics_test.go)
- [src/runtime/pkg/kata-monitor/monitor.go](src/runtime/pkg/kata-monitor/monitor.go)
- [src/runtime/pkg/kata-monitor/pprof.go](src/runtime/pkg/kata-monitor/pprof.go)
- [src/runtime/pkg/kata-monitor/pprof_test.go](src/runtime/pkg/kata-monitor/pprof_test.go)
- [src/runtime/pkg/kata-monitor/sandbox_cache.go](src/runtime/pkg/kata-monitor/sandbox_cache.go)
- [src/runtime/pkg/kata-monitor/sandbox_cache_test.go](src/runtime/pkg/kata-monitor/sandbox_cache_test.go)
- [src/runtime/pkg/kata-monitor/shim_client.go](src/runtime/pkg/kata-monitor/shim_client.go)
- [src/runtime/pkg/katatestutils/utils.go](src/runtime/pkg/katatestutils/utils.go)
- [src/runtime/pkg/katautils/config-settings.go.in](src/runtime/pkg/katautils/config-settings.go.in)
- [src/runtime/pkg/katautils/config.go](src/runtime/pkg/katautils/config.go)
- [src/runtime/pkg/katautils/config_test.go](src/runtime/pkg/katautils/config_test.go)
- [src/runtime/pkg/katautils/create.go](src/runtime/pkg/katautils/create.go)
- [src/runtime/pkg/oci/utils.go](src/runtime/pkg/oci/utils.go)
- [src/runtime/pkg/oci/utils_test.go](src/runtime/pkg/oci/utils_test.go)
- [src/runtime/pkg/utils/utils.go](src/runtime/pkg/utils/utils.go)
- [src/runtime/pkg/utils/utils_test.go](src/runtime/pkg/utils/utils_test.go)
- [src/runtime/protocols/cache/cache.pb.go](src/runtime/protocols/cache/cache.pb.go)
- [src/runtime/protocols/cache/cache.proto](src/runtime/protocols/cache/cache.proto)
- [src/runtime/protocols/cache/cache_grpc.pb.go](src/runtime/protocols/cache/cache_grpc.pb.go)
- [src/runtime/virtcontainers/agent.go](src/runtime/virtcontainers/agent.go)
- [src/runtime/virtcontainers/api.go](src/runtime/virtcontainers/api.go)
- [src/runtime/virtcontainers/api_test.go](src/runtime/virtcontainers/api_test.go)
- [src/runtime/virtcontainers/clh.go](src/runtime/virtcontainers/clh.go)
- [src/runtime/virtcontainers/clh_test.go](src/runtime/virtcontainers/clh_test.go)
- [src/runtime/virtcontainers/container.go](src/runtime/virtcontainers/container.go)
- [src/runtime/virtcontainers/documentation/api/1.0/api.md](src/runtime/virtcontainers/documentation/api/1.0/api.md)
- [src/runtime/virtcontainers/factory/cache/cache_test.go](src/runtime/virtcontainers/factory/cache/cache_test.go)
- [src/runtime/virtcontainers/factory/direct/direct_test.go](src/runtime/virtcontainers/factory/direct/direct_test.go)
- [src/runtime/virtcontainers/factory/factory.go](src/runtime/virtcontainers/factory/factory.go)
- [src/runtime/virtcontainers/factory/factory_darwin.go](src/runtime/virtcontainers/factory/factory_darwin.go)
- [src/runtime/virtcontainers/factory/factory_linux.go](src/runtime/virtcontainers/factory/factory_linux.go)
- [src/runtime/virtcontainers/factory/factory_test.go](src/runtime/virtcontainers/factory/factory_test.go)
- [src/runtime/virtcontainers/factory/grpccache/grpccache.go](src/runtime/virtcontainers/factory/grpccache/grpccache.go)
- [src/runtime/virtcontainers/factory/template/template.go](src/runtime/virtcontainers/factory/template/template.go)
- [src/runtime/virtcontainers/factory/template/template_darwin.go](src/runtime/virtcontainers/factory/template/template_darwin.go)
- [src/runtime/virtcontainers/factory/template/template_linux.go](src/runtime/virtcontainers/factory/template/template_linux.go)
- [src/runtime/virtcontainers/factory/template/template_test.go](src/runtime/virtcontainers/factory/template/template_test.go)
- [src/runtime/virtcontainers/fc.go](src/runtime/virtcontainers/fc.go)
- [src/runtime/virtcontainers/fs_share.go](src/runtime/virtcontainers/fs_share.go)
- [src/runtime/virtcontainers/fs_share_darwin.go](src/runtime/virtcontainers/fs_share_darwin.go)
- [src/runtime/virtcontainers/fs_share_linux.go](src/runtime/virtcontainers/fs_share_linux.go)
- [src/runtime/virtcontainers/fs_share_linux_test.go](src/runtime/virtcontainers/fs_share_linux_test.go)
- [src/runtime/virtcontainers/hypervisor.go](src/runtime/virtcontainers/hypervisor.go)
- [src/runtime/virtcontainers/hypervisor_darwin.go](src/runtime/virtcontainers/hypervisor_darwin.go)
- [src/runtime/virtcontainers/hypervisor_linux.go](src/runtime/virtcontainers/hypervisor_linux.go)
- [src/runtime/virtcontainers/implementation.go](src/runtime/virtcontainers/implementation.go)
- [src/runtime/virtcontainers/interfaces.go](src/runtime/virtcontainers/interfaces.go)
- [src/runtime/virtcontainers/kata_agent.go](src/runtime/virtcontainers/kata_agent.go)
- [src/runtime/virtcontainers/kata_agent_test.go](src/runtime/virtcontainers/kata_agent_test.go)
- [src/runtime/virtcontainers/mock_agent.go](src/runtime/virtcontainers/mock_agent.go)
- [src/runtime/virtcontainers/mock_hypervisor.go](src/runtime/virtcontainers/mock_hypervisor.go)
- [src/runtime/virtcontainers/mock_hypervisor_test.go](src/runtime/virtcontainers/mock_hypervisor_test.go)
- [src/runtime/virtcontainers/mount.go](src/runtime/virtcontainers/mount.go)
- [src/runtime/virtcontainers/mount_linux_test.go](src/runtime/virtcontainers/mount_linux_test.go)
- [src/runtime/virtcontainers/mount_test.go](src/runtime/virtcontainers/mount_test.go)
- [src/runtime/virtcontainers/network.go](src/runtime/virtcontainers/network.go)
- [src/runtime/virtcontainers/network_darwin.go](src/runtime/virtcontainers/network_darwin.go)
- [src/runtime/virtcontainers/network_linux.go](src/runtime/virtcontainers/network_linux.go)
- [src/runtime/virtcontainers/network_linux_test.go](src/runtime/virtcontainers/network_linux_test.go)
- [src/runtime/virtcontainers/network_test.go](src/runtime/virtcontainers/network_test.go)
- [src/runtime/virtcontainers/persist.go](src/runtime/virtcontainers/persist.go)
- [src/runtime/virtcontainers/persist/api/config.go](src/runtime/virtcontainers/persist/api/config.go)
- [src/runtime/virtcontainers/persist/fs/fs.go](src/runtime/virtcontainers/persist/fs/fs.go)
- [src/runtime/virtcontainers/pkg/annotations/annotations.go](src/runtime/virtcontainers/pkg/annotations/annotations.go)
- [src/runtime/virtcontainers/pkg/rootless/rootless.go](src/runtime/virtcontainers/pkg/rootless/rootless.go)
- [src/runtime/virtcontainers/pkg/rootless/rootless_linux.go](src/runtime/virtcontainers/pkg/rootless/rootless_linux.go)
- [src/runtime/virtcontainers/pkg/rootless/rootless_test.go](src/runtime/virtcontainers/pkg/rootless/rootless_test.go)
- [src/runtime/virtcontainers/pkg/vcmock/mock.go](src/runtime/virtcontainers/pkg/vcmock/mock.go)
- [src/runtime/virtcontainers/pkg/vcmock/mock_test.go](src/runtime/virtcontainers/pkg/vcmock/mock_test.go)
- [src/runtime/virtcontainers/pkg/vcmock/sandbox.go](src/runtime/virtcontainers/pkg/vcmock/sandbox.go)
- [src/runtime/virtcontainers/pkg/vcmock/types.go](src/runtime/virtcontainers/pkg/vcmock/types.go)
- [src/runtime/virtcontainers/qemu.go](src/runtime/virtcontainers/qemu.go)
- [src/runtime/virtcontainers/qemu_amd64.go](src/runtime/virtcontainers/qemu_amd64.go)
- [src/runtime/virtcontainers/qemu_amd64_test.go](src/runtime/virtcontainers/qemu_amd64_test.go)
- [src/runtime/virtcontainers/qemu_arch_base.go](src/runtime/virtcontainers/qemu_arch_base.go)
- [src/runtime/virtcontainers/qemu_arch_base_test.go](src/runtime/virtcontainers/qemu_arch_base_test.go)
- [src/runtime/virtcontainers/qemu_arm64.go](src/runtime/virtcontainers/qemu_arm64.go)
- [src/runtime/virtcontainers/qemu_arm64_test.go](src/runtime/virtcontainers/qemu_arm64_test.go)
- [src/runtime/virtcontainers/qemu_ppc64le.go](src/runtime/virtcontainers/qemu_ppc64le.go)
- [src/runtime/virtcontainers/qemu_ppc64le_test.go](src/runtime/virtcontainers/qemu_ppc64le_test.go)
- [src/runtime/virtcontainers/qemu_s390x.go](src/runtime/virtcontainers/qemu_s390x.go)
- [src/runtime/virtcontainers/qemu_s390x_test.go](src/runtime/virtcontainers/qemu_s390x_test.go)
- [src/runtime/virtcontainers/qemu_test.go](src/runtime/virtcontainers/qemu_test.go)
- [src/runtime/virtcontainers/sandbox.go](src/runtime/virtcontainers/sandbox.go)
- [src/runtime/virtcontainers/sandbox_test.go](src/runtime/virtcontainers/sandbox_test.go)
- [src/runtime/virtcontainers/stratovirt.go](src/runtime/virtcontainers/stratovirt.go)
- [src/runtime/virtcontainers/types/dan.go](src/runtime/virtcontainers/types/dan.go)
- [src/runtime/virtcontainers/virtcontainers_test.go](src/runtime/virtcontainers/virtcontainers_test.go)
- [src/runtime/virtcontainers/vm.go](src/runtime/virtcontainers/vm.go)
- [tests/integration/kubernetes/k8s-hostpath-volume.bats](tests/integration/kubernetes/k8s-hostpath-volume.bats)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-hostpath-kmsg.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-hostpath-kmsg.yaml)

</details>



This page documents the Go implementation of the Kata Containers runtime, which is responsible for managing the lifecycle of containers, connecting with hypervisors, and orchestrating the necessary components to create secure and isolated container environments. For information about the Rust implementation, see [Runtime-RS (Rust Implementation)](2.3).

## Overview

The Kata Containers runtime (Go implementation) provides a layer between container managers (like containerd or CRI-O) and hypervisors to run containers within lightweight virtual machines. It implements the OCI (Open Container Initiative) runtime specification, allowing containerized applications to run in isolated VMs without modifying existing container workloads.

```mermaid
flowchart TD
    subgraph "Container Manager"
        CM["containerd/CRI-O"]
    end

    subgraph "Kata Runtime (Go)"
        KR["kata-runtime"]
        VC["virtcontainers"]
        KA["kata-agent client"]
    end

    subgraph "Virtualization"
        HV["Hypervisor\n(QEMU/Cloud Hypervisor/Firecracker)"]
        VM["VM"]
        Agent["kata-agent"]
    end

    CM -->|OCI commands| KR
    KR -->|Uses| VC
    VC -->|Manages| HV
    HV -->|Creates| VM
    VC -->|Communicates via| KA
    KA -.->|gRPC| Agent
```

Sources: [src/runtime/virtcontainers/sandbox.go:7-101](), [src/runtime/virtcontainers/hypervisor.go:1-100](), [src/runtime/virtcontainers/kata_agent.go:1-100]().

## Key Components

### Hypervisor Abstraction

The runtime provides an abstraction layer that allows it to support multiple hypervisors through a common interface.

```mermaid
classDiagram
    class Hypervisor {
        <<interface>>
        +CreateVM(ctx, id, network, hypervisorConfig)
        +StartVM(ctx, timeout)
        +StopVM(ctx, force)
        +PauseVM(ctx)
        +ResumeVM(ctx)
        +GetVMConsole(ctx, id)
        +ResizeMemory(ctx, reqMemMB, memoryBlockSizeMB, probe)
        +ResizeVCPUs(ctx, reqVCPUs)
        +HypervisorConfig()
        +Capabilities(ctx)
    }

    class qemu {
        -arch: qemuArch
        -virtiofsDaemon: VirtiofsDaemon
        -ctx: context.Context
        -fds: []*os.File
        -id: string
        -state: QemuState
        +qmpMonitorCh: qmpChannel
        +qemuConfig: govmmQemu.Config
        +config: HypervisorConfig
    }

    class cloudHypervisor {
        -console: console.Console
        -virtiofsDaemon: VirtiofsDaemon
        -ctx: context.Context
        -netDevices: *[]NetConfig
        -netDevicesFiles: map[string][]*os.File
        -APIClient: clhClient
        -vmconfig: VmConfig
        -state: CloudHypervisorState
        -config: HypervisorConfig
    }

    class firecracker {
        -console: console.Console
        -ctx: context.Context
        -pendingDevices: []firecrackerDevice
        -firecrackerd: *exec.Cmd
        -connection: *client.FirecrackerAPI
        -id: string
    }

    Hypervisor <|-- qemu
    Hypervisor <|-- cloudHypervisor
    Hypervisor <|-- firecracker
```

Sources: [src/runtime/virtcontainers/hypervisor.go:33-100](), [src/runtime/virtcontainers/qemu.go:93-124](), [src/runtime/virtcontainers/clh.go:252-266](), [src/runtime/virtcontainers/fc.go:139-165]().

### Sandbox Management

The sandbox is a key abstraction that represents an isolated environment containing one or more containers. It manages the VM lifecycle and provides a common interface for container operations.

```mermaid
classDiagram
    class Sandbox {
        -ctx: context.Context
        -id: string
        -hypervisor: Hypervisor
        -agent: agent
        -network: Network
        -containers: map[string]*Container
        -config: *SandboxConfig
        -state: types.SandboxState
        +ID() string
        +Annotations(key) (string, error) 
        +CreateContainer(ContainerConfig) (VCContainer, error)
        +DeleteContainer(containerID) (VCContainer, error)
        +StartContainer(containerID) (VCContainer, error)
        +StopContainer(containerID, force) (VCContainer, error)
        +StatusContainer(containerID) (ContainerStatus, error)
        +Status() SandboxStatus
    }

    class Container {
        -id: string
        -sandbox: *Sandbox
        -rootFs: vc.RootFs
        -config: ContainerConfig
        -state: types.ContainerState
        -process: Process
        +ID() string
        +wait(ctx, processID) (int32, error)
        +start(ctx) error
        +stop(ctx, force) error
    }

    class kataAgent {
        -ctx: context.Context
        -vmSocket: interface{}
        -client: *AgentClient
        -state: KataAgentState
        -reqHandlers: map[string]reqFunc
        -kmodules: []string
        +createSandbox(ctx, sandbox) error
        +createContainer(ctx, sandbox, container) error
        +startContainer(ctx, sandbox, container) error
    }

    Sandbox "1" *-- "many" Container : contains
    Sandbox "1" *-- "1" kataAgent : uses
```

Sources: [src/runtime/virtcontainers/sandbox.go:105-189](), [src/runtime/virtcontainers/container.go:69-100](), [src/runtime/virtcontainers/kata_agent.go:140-180]().

### Configuration System

Kata Containers uses a TOML-based configuration system that allows customization of various aspects of the runtime. The configuration files are typically located in `src/runtime/config/`.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        CF["configuration.toml"]
        QC["configuration-qemu.toml.in"]
        CC["configuration-clh.toml.in"]
        FC["configuration-fc.toml"]
    end

    subgraph "Configuration Structures"
        TC["tomlConfig struct"]
        HC["HypervisorConfig struct"]
        AC["agent struct"]
        RC["runtime struct"]
    end

    subgraph "Runtime Loading"
        LS["LoadConfiguration()"]
    end

    CF --> LS
    QC --> LS
    CC --> LS
    FC --> LS
    
    LS --> TC
    TC --> HC
    TC --> AC
    TC --> RC
    
    HC --> |Used by| Hypervisor["Hypervisor implementations"]
    AC --> |Used by| Agent["Agent communication"]
    RC --> |Used by| Runtime["Runtime components"]
```

Sources: [src/runtime/pkg/katautils/config.go:70-173](), [src/runtime/virtcontainers/hypervisor.go:312-394](), [src/runtime/config/configuration-clh.toml.in](), [src/runtime/config/configuration-qemu.toml.in]().

## Runtime Workflow

### Container Lifecycle

The following diagram illustrates the flow of creating and starting a container in Kata Containers:

```mermaid
sequenceDiagram
    participant CM as Container Manager
    participant KR as kata-runtime
    participant SB as Sandbox
    participant HV as Hypervisor
    participant AG as Kata Agent

    CM->>KR: Create Sandbox
    KR->>SB: createSandbox()
    SB->>HV: CreateVM()
    HV-->>SB: VM Created
    SB->>AG: createSandbox()
    AG-->>SB: Sandbox Created
    
    CM->>KR: Create Container
    KR->>SB: CreateContainer()
    SB->>AG: createContainer()
    AG-->>SB: Container Created
    
    CM->>KR: Start Container
    KR->>SB: StartContainer()
    SB->>AG: startContainer()
    AG-->>SB: Container Started
    SB-->>KR: Success
    KR-->>CM: Success
```

Sources: [src/runtime/virtcontainers/sandbox.go:508-554](), [src/runtime/virtcontainers/container.go:1-36]().

### Hypervisor Startup Process

The process of starting a VM through the hypervisor abstraction:

```mermaid
flowchart TD
    Start["Start VM Request"] --> Setup["Setup hypervisor configuration"]
    Setup --> CreateDevices["Build devices (kernel, console, storage)"]
    CreateDevices --> LaunchHypervisor["Launch hypervisor process"]
    LaunchHypervisor --> BootVM["Boot virtual machine"]
    BootVM --> ConnectAgent["Connect to Kata Agent"]
    ConnectAgent --> Ready["VM Ready"]
```

Sources: [src/runtime/virtcontainers/qemu.go:543-715](), [src/runtime/virtcontainers/clh.go:680-734]().

## Hypervisor Implementations

The Go runtime supports multiple hypervisors through its abstraction layer. Each implementation must satisfy the `Hypervisor` interface.

### QEMU

QEMU is the default and most mature hypervisor implementation. It provides full VM virtualization and supports most features. The `qemu` struct [src/runtime/virtcontainers/qemu.go:93-124]() implements the `Hypervisor` interface.

```mermaid
flowchart TD
    QemuHypervisor["qemu.go"] --> SetupQemu["setup()"]
    SetupQemu --> CreateQemuCmd["LaunchQemu()"]
    CreateQemuCmd --> LaunchQemu["os/exec.Command"]
    LaunchQemu --> SetupQMP["qmpChannel"]
    SetupQMP --> QMPCapabilities["QMP.ExecuteQMPCapabilities()"]
    QMPCapabilities --> VMready["VM ready"]
```

Sources: [src/runtime/virtcontainers/qemu.go:249-300](), [src/runtime/pkg/govmm/qemu/qemu.go:7-13]().

### Cloud Hypervisor

Cloud Hypervisor (CLH) is a Rust-based hypervisor optimized for cloud workloads. The `cloudHypervisor` struct [src/runtime/virtcontainers/clh.go:252-266]() implements the `Hypervisor` interface.

```mermaid
flowchart TD
    CLH["clh.go"] --> SetupCLH["setConfig()"]
    SetupCLH --> CreateSocket["clhAPISocket"]
    CreateSocket --> LaunchCLH["StartVM()"]
    LaunchCLH --> ConnectAPISocket["clhClient interface"]
    ConnectAPISocket --> CreateVMAPI["CreateVM()"]
    CreateVMAPI --> BootVMAPI["BootVM()"]
    BootVMAPI --> VMready["VM ready"]
```

Sources: [src/runtime/virtcontainers/clh.go:680-734](), [src/runtime/virtcontainers/clh.go:97-117]().

### Firecracker

Firecracker is a lightweight VMM focused on serverless/FaaS scenarios. The `firecracker` struct [src/runtime/virtcontainers/fc.go:139-165]() implements the `Hypervisor` interface.

```mermaid
flowchart TD
    FC["fc.go"] --> SetupFC["setConfig()"]
    SetupFC --> CreateJail["Setup Jailer"]
    CreateJail --> LaunchFC["firecrackerd os/exec.Cmd"]
    LaunchFC --> ConnectAPI["FirecrackerAPI client"]
    ConnectAPI --> SetMachine["PutMachineConfiguration"]
    SetMachine --> StartInstance["InstanceStart"]
    StartInstance --> VMready["VM ready"]
```

Sources: [src/runtime/virtcontainers/fc.go:190-226](), [src/runtime/virtcontainers/fc.go:30-33]().

## Key Data Structures

### Hypervisor Configuration

The `HypervisorConfig` struct defines all the parameters needed to configure a hypervisor:

```mermaid
classDiagram
    class HypervisorConfig {
        +KernelPath string
        +ImagePath string
        +InitrdPath string
        +RootfsType string
        +FirmwarePath string
        +HypervisorPath string
        +BlockDeviceDriver string
        +NumVCPUsF float32
        +MemorySize uint32
        +DefaultMaxVCPUs uint32
        +DefaultBridges uint32
        +HugePages bool
        +IOMMU bool
        +Debug bool
        +SharedFS string
        +VirtioFSDaemon string
        +QgsPort uint32
        +SnpIdBlock string
        +SnpIdAuth string
        +SnpGuestPolicy *uint64
        +MemOffset uint64
        +SGXEPCSize int64
        +DisableImageNvdimm bool
        +ConfidentialGuest bool
        +LegacySerial bool
    }
```

Sources: [src/runtime/virtcontainers/hypervisor.go:312-394](), [src/runtime/virtcontainers/qemu_amd64.go:136-142](), [src/runtime/virtcontainers/qemu_arch_base.go:24-25]().

### Sandbox Configuration

The `SandboxConfig` struct defines the configuration for a sandbox:

```mermaid
classDiagram
    class SandboxConfig {
        +Annotations map[string]string
        +GuestSeLinuxLabel string
        +HypervisorType HypervisorType
        +ID string
        +Hostname string
        +SandboxBindMounts []string
        +Experimental []exp.Feature
        +Containers []ContainerConfig
        +Volumes []types.Volume
        +NetworkConfig NetworkConfig
        +AgentConfig KataAgentConfig
        +HypervisorConfig HypervisorConfig
        +ShmSize uint64
        +SandboxResources SandboxResourceSizing
        +VfioMode config.VFIOModeType
        +StaticResourceMgmt bool
        +SharePidNs bool
        +SystemdCgroup bool
        +SandboxCgroupOnly bool
        +DisableGuestSeccomp bool
        +EmptyDirMode string
        +EnableVCPUsPinning bool
        +CreateContainerTimeout uint64
        +ForceGuestPull bool
        +KubeletRootDir string
    }
```

Sources: [src/runtime/virtcontainers/sandbox.go:133-203]().

## Agent Communication

The runtime communicates with the Kata Agent running inside the VM using gRPC (or ttrpc) over vsock:

```mermaid
flowchart LR
    subgraph "Host System"
        Runtime["kataAgent struct"]
        AgentClient["kataclient.AgentServiceClient"]
    end
    
    subgraph "Guest VM"
        vsock["vsock (AF_VSOCK)"]
        KataAgent["kata-agent (Rust/Go)"]
        Containers["OCI Containers"]
    end
    
    Runtime --> AgentClient
    AgentClient --> |gRPC over vsock| vsock
    vsock --> KataAgent
    KataAgent --> Containers
```

Sources: [src/runtime/virtcontainers/kata_agent.go:140-180](), [src/runtime/virtcontainers/kata_agent_test.go:51-73]().

## Key Runtime Features

### Resource Management

The runtime manages resources (CPU, memory) for containers through `virtcontainers` and hypervisor-specific calls. The `SandboxResourceSizing` struct [src/runtime/virtcontainers/sandbox.go:121-130]() defines the resource requirements for a sandbox.

```mermaid
flowchart TD
    ResourceConfig["SandboxResourceSizing"] --> HypervisorHandling["Hypervisor interface"]
    HypervisorHandling --> VMResources["VM Resource Allocation"]
    
    VMResources --> CPUResources["ResizeVCPUs()"]
    VMResources --> MemoryResources["ResizeMemory()"]
    
    CPUResources --> Hotplug["HotpluggedVCPUs"]
    MemoryResources --> MemHotplug["HotpluggedMemory"]
```

Sources: [src/runtime/virtcontainers/sandbox.go:121-130](), [src/runtime/virtcontainers/qemu.go:78-89]().

### Networking

Kata Containers supports networking by passing network interfaces into the VM. The `NetworkConfig` struct [src/runtime/virtcontainers/sandbox.go:160]() defines the network configuration for a sandbox.

```mermaid
flowchart TD
    NetworkConfig["NetworkConfig struct"] --> NetModels["Endpoint interface"]
    
    NetModels --> Veth["VethEndpoint"]
    NetModels --> Tap["TapEndpoint"]
    NetModels --> MacVTap["MacVTapEndpoint"]
    
    Veth --> HV["Hypervisor.appendNetwork()"]
```

Sources: [src/runtime/virtcontainers/sandbox.go:160](), [src/runtime/virtcontainers/qemu_arch_base.go:103-104]().

## Integration with Container Managers

The Go runtime integrates with container managers through the containerd shim v2 interface. This shim acts as an intermediary, translating containerd's requests into Kata-specific operations.

```mermaid
flowchart LR
    subgraph "Container Managers"
        Containerd["containerd"]
        CRIO["CRI-O"]
    end
    
    subgraph "Kata Go Runtime"
        Shim["containerd-shim-kata-v2"]
        VC["virtcontainers package"]
    end
    
    Containerd --> |Shim V2 API| Shim
    CRIO --> |OCI CLI| Shim
    
    Shim --> VC
    VC --> |Manages VMs| VM["Hypervisor Process"]
```

Sources: [src/runtime/pkg/containerd-shim-v2/create.go:1-50](), [src/runtime/virtcontainers/api.go:1-100]().

## Conclusion

The Kata Containers Go runtime implementation provides a robust framework for running containers in lightweight VMs. Through its hypervisor abstraction layer and the `virtcontainers` package, it supports multiple hypervisors while presenting a consistent interface to container managers. The runtime's architecture enables strong isolation between containers while maintaining compatibility with the OCI specification.

---

# Page: Runtime-RS (Rust Implementation)

# Runtime-RS (Rust Implementation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/src/passfd_io.rs](src/agent/src/passfd_io.rs)
- [src/libs/kata-sys-util/src/k8s.rs](src/libs/kata-sys-util/src/k8s.rs)
- [src/libs/shim-interface/Cargo.toml](src/libs/shim-interface/Cargo.toml)
- [src/libs/shim-interface/src/lib.rs](src/libs/shim-interface/src/lib.rs)
- [src/libs/shim-interface/src/shim_mgmt/client.rs](src/libs/shim-interface/src/shim_mgmt/client.rs)
- [src/libs/test-utils/Cargo.toml](src/libs/test-utils/Cargo.toml)
- [src/libs/test-utils/src/lib.rs](src/libs/test-utils/src/lib.rs)
- [src/runtime-rs/Makefile](src/runtime-rs/Makefile)
- [src/runtime-rs/config/configuration-dragonball.toml.in](src/runtime-rs/config/configuration-dragonball.toml.in)
- [src/runtime-rs/config/configuration-qemu-coco-dev-runtime-rs.toml.in](src/runtime-rs/config/configuration-qemu-coco-dev-runtime-rs.toml.in)
- [src/runtime-rs/config/configuration-qemu-nvidia-gpu-runtime-rs.toml.in](src/runtime-rs/config/configuration-qemu-nvidia-gpu-runtime-rs.toml.in)
- [src/runtime-rs/config/configuration-qemu-nvidia-gpu-snp-runtime-rs.toml.in](src/runtime-rs/config/configuration-qemu-nvidia-gpu-snp-runtime-rs.toml.in)
- [src/runtime-rs/config/configuration-qemu-nvidia-gpu-tdx-runtime-rs.toml.in](src/runtime-rs/config/configuration-qemu-nvidia-gpu-tdx-runtime-rs.toml.in)
- [src/runtime-rs/config/configuration-qemu-runtime-rs.toml.in](src/runtime-rs/config/configuration-qemu-runtime-rs.toml.in)
- [src/runtime-rs/config/configuration-qemu-se-runtime-rs.toml.in](src/runtime-rs/config/configuration-qemu-se-runtime-rs.toml.in)
- [src/runtime-rs/config/configuration-qemu-snp-runtime-rs.toml.in](src/runtime-rs/config/configuration-qemu-snp-runtime-rs.toml.in)
- [src/runtime-rs/config/configuration-qemu-tdx-runtime-rs.toml.in](src/runtime-rs/config/configuration-qemu-tdx-runtime-rs.toml.in)
- [src/runtime-rs/config/configuration-rs-fc.toml.in](src/runtime-rs/config/configuration-rs-fc.toml.in)
- [src/runtime-rs/crates/agent/Cargo.toml](src/runtime-rs/crates/agent/Cargo.toml)
- [src/runtime-rs/crates/agent/src/kata/agent.rs](src/runtime-rs/crates/agent/src/kata/agent.rs)
- [src/runtime-rs/crates/agent/src/kata/trans.rs](src/runtime-rs/crates/agent/src/kata/trans.rs)
- [src/runtime-rs/crates/agent/src/lib.rs](src/runtime-rs/crates/agent/src/lib.rs)
- [src/runtime-rs/crates/agent/src/types.rs](src/runtime-rs/crates/agent/src/types.rs)
- [src/runtime-rs/crates/hypervisor/Cargo.toml](src/runtime-rs/crates/hypervisor/Cargo.toml)
- [src/runtime-rs/crates/hypervisor/ch-config/Cargo.toml](src/runtime-rs/crates/hypervisor/ch-config/Cargo.toml)
- [src/runtime-rs/crates/hypervisor/src/ch/mod.rs](src/runtime-rs/crates/hypervisor/src/ch/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/device/driver/virtio_fs.rs](src/runtime-rs/crates/hypervisor/src/device/driver/virtio_fs.rs)
- [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs](src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs)
- [src/runtime-rs/crates/hypervisor/src/dragonball/mod.rs](src/runtime-rs/crates/hypervisor/src/dragonball/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/lib.rs](src/runtime-rs/crates/hypervisor/src/lib.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs](src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/inner.rs](src/runtime-rs/crates/hypervisor/src/qemu/inner.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/mod.rs](src/runtime-rs/crates/hypervisor/src/qemu/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs](src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs)
- [src/runtime-rs/crates/hypervisor/src/utils.rs](src/runtime-rs/crates/hypervisor/src/utils.rs)
- [src/runtime-rs/crates/persist/Cargo.toml](src/runtime-rs/crates/persist/Cargo.toml)
- [src/runtime-rs/crates/persist/src/lib.rs](src/runtime-rs/crates/persist/src/lib.rs)
- [src/runtime-rs/crates/resource/Cargo.toml](src/runtime-rs/crates/resource/Cargo.toml)
- [src/runtime-rs/crates/resource/src/block_device.rs](src/runtime-rs/crates/resource/src/block_device.rs)
- [src/runtime-rs/crates/resource/src/cdi_devices/container_device.rs](src/runtime-rs/crates/resource/src/cdi_devices/container_device.rs)
- [src/runtime-rs/crates/resource/src/cdi_devices/mod.rs](src/runtime-rs/crates/resource/src/cdi_devices/mod.rs)
- [src/runtime-rs/crates/resource/src/coco_data/initdata.rs](src/runtime-rs/crates/resource/src/coco_data/initdata.rs)
- [src/runtime-rs/crates/resource/src/coco_data/initdata_block.rs](src/runtime-rs/crates/resource/src/coco_data/initdata_block.rs)
- [src/runtime-rs/crates/resource/src/coco_data/mod.rs](src/runtime-rs/crates/resource/src/coco_data/mod.rs)
- [src/runtime-rs/crates/resource/src/lib.rs](src/runtime-rs/crates/resource/src/lib.rs)
- [src/runtime-rs/crates/resource/src/manager.rs](src/runtime-rs/crates/resource/src/manager.rs)
- [src/runtime-rs/crates/resource/src/manager_inner.rs](src/runtime-rs/crates/resource/src/manager_inner.rs)
- [src/runtime-rs/crates/resource/src/rootfs/block_rootfs.rs](src/runtime-rs/crates/resource/src/rootfs/block_rootfs.rs)
- [src/runtime-rs/crates/resource/src/rootfs/erofs_rootfs.rs](src/runtime-rs/crates/resource/src/rootfs/erofs_rootfs.rs)
- [src/runtime-rs/crates/resource/src/rootfs/mod.rs](src/runtime-rs/crates/resource/src/rootfs/mod.rs)
- [src/runtime-rs/crates/resource/src/rootfs/nydus_rootfs.rs](src/runtime-rs/crates/resource/src/rootfs/nydus_rootfs.rs)
- [src/runtime-rs/crates/resource/src/rootfs/share_fs_rootfs.rs](src/runtime-rs/crates/resource/src/rootfs/share_fs_rootfs.rs)
- [src/runtime-rs/crates/resource/src/share_fs/mod.rs](src/runtime-rs/crates/resource/src/share_fs/mod.rs)
- [src/runtime-rs/crates/resource/src/share_fs/share_virtio_fs.rs](src/runtime-rs/crates/resource/src/share_fs/share_virtio_fs.rs)
- [src/runtime-rs/crates/resource/src/share_fs/share_virtio_fs_inline.rs](src/runtime-rs/crates/resource/src/share_fs/share_virtio_fs_inline.rs)
- [src/runtime-rs/crates/resource/src/share_fs/share_virtio_fs_standalone.rs](src/runtime-rs/crates/resource/src/share_fs/share_virtio_fs_standalone.rs)
- [src/runtime-rs/crates/resource/src/share_fs/utils.rs](src/runtime-rs/crates/resource/src/share_fs/utils.rs)
- [src/runtime-rs/crates/resource/src/share_fs/virtio_fs_share_mount.rs](src/runtime-rs/crates/resource/src/share_fs/virtio_fs_share_mount.rs)
- [src/runtime-rs/crates/resource/src/volume/default_volume.rs](src/runtime-rs/crates/resource/src/volume/default_volume.rs)
- [src/runtime-rs/crates/resource/src/volume/ephemeral_volume.rs](src/runtime-rs/crates/resource/src/volume/ephemeral_volume.rs)
- [src/runtime-rs/crates/resource/src/volume/hugepage.rs](src/runtime-rs/crates/resource/src/volume/hugepage.rs)
- [src/runtime-rs/crates/resource/src/volume/mod.rs](src/runtime-rs/crates/resource/src/volume/mod.rs)
- [src/runtime-rs/crates/resource/src/volume/share_fs_volume.rs](src/runtime-rs/crates/resource/src/volume/share_fs_volume.rs)
- [src/runtime-rs/crates/resource/src/volume/shm_volume.rs](src/runtime-rs/crates/resource/src/volume/shm_volume.rs)
- [src/runtime-rs/crates/runtimes/Cargo.toml](src/runtime-rs/crates/runtimes/Cargo.toml)
- [src/runtime-rs/crates/runtimes/common/Cargo.toml](src/runtime-rs/crates/runtimes/common/Cargo.toml)
- [src/runtime-rs/crates/runtimes/common/src/message.rs](src/runtime-rs/crates/runtimes/common/src/message.rs)
- [src/runtime-rs/crates/runtimes/common/src/sandbox.rs](src/runtime-rs/crates/runtimes/common/src/sandbox.rs)
- [src/runtime-rs/crates/runtimes/linux_container/Cargo.toml](src/runtime-rs/crates/runtimes/linux_container/Cargo.toml)
- [src/runtime-rs/crates/runtimes/src/lib.rs](src/runtime-rs/crates/runtimes/src/lib.rs)
- [src/runtime-rs/crates/runtimes/src/manager.rs](src/runtime-rs/crates/runtimes/src/manager.rs)
- [src/runtime-rs/crates/runtimes/src/shim_mgmt/handlers.rs](src/runtime-rs/crates/runtimes/src/shim_mgmt/handlers.rs)
- [src/runtime-rs/crates/runtimes/src/shim_mgmt/mod.rs](src/runtime-rs/crates/runtimes/src/shim_mgmt/mod.rs)
- [src/runtime-rs/crates/runtimes/src/shim_mgmt/server.rs](src/runtime-rs/crates/runtimes/src/shim_mgmt/server.rs)
- [src/runtime-rs/crates/runtimes/virt_container/Cargo.toml](src/runtime-rs/crates/runtimes/virt_container/Cargo.toml)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/container.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/container.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/container_inner.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/container_inner.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/binary_io.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/binary_io.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/container_io.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/container_io.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/mod.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/mod.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/passfd_io.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/passfd_io.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/shim_io.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/io/shim_io.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/manager.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/manager.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/mod.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/mod.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/process.rs](src/runtime-rs/crates/runtimes/virt_container/src/container_manager/process.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/lib.rs](src/runtime-rs/crates/runtimes/virt_container/src/lib.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs](src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs)
- [src/runtime-rs/crates/runtimes/wasm_container/Cargo.toml](src/runtime-rs/crates/runtimes/wasm_container/Cargo.toml)
- [src/runtime-rs/crates/service/Cargo.toml](src/runtime-rs/crates/service/Cargo.toml)
- [src/runtime-rs/crates/service/src/event.rs](src/runtime-rs/crates/service/src/event.rs)
- [src/runtime-rs/crates/service/src/lib.rs](src/runtime-rs/crates/service/src/lib.rs)
- [src/runtime-rs/crates/service/src/manager.rs](src/runtime-rs/crates/service/src/manager.rs)
- [src/runtime-rs/crates/service/src/sandbox_service.rs](src/runtime-rs/crates/service/src/sandbox_service.rs)
- [src/runtime-rs/crates/shim-ctl/Cargo.toml](src/runtime-rs/crates/shim-ctl/Cargo.toml)
- [src/runtime-rs/crates/shim/Cargo.toml](src/runtime-rs/crates/shim/Cargo.toml)
- [src/runtime-rs/crates/shim/src/core_sched.rs](src/runtime-rs/crates/shim/src/core_sched.rs)
- [src/runtime-rs/crates/shim/src/lib.rs](src/runtime-rs/crates/shim/src/lib.rs)
- [src/runtime-rs/crates/shim/src/shim_delete.rs](src/runtime-rs/crates/shim/src/shim_delete.rs)
- [src/runtime-rs/crates/shim/src/shim_run.rs](src/runtime-rs/crates/shim/src/shim_run.rs)
- [src/runtime-rs/tests/utils/Cargo.toml](src/runtime-rs/tests/utils/Cargo.toml)

</details>



Runtime-RS is the Rust implementation of the Kata Containers runtime, serving as a memory-safe alternative to the original Go implementation. This component acts as the interface between container managers (like containerd) and virtual machines that run containers in the Kata Containers ecosystem. For information about the original Go runtime implementation, see [Runtime (Go Implementation)](#2.2).

## Architecture Overview

Runtime-RS follows a modular architecture with a clear separation of concerns. It provides abstraction layers around various hypervisors and implements the containerd shim v2 API for container management.

**Runtime-RS High-Level Architecture**
```mermaid
flowchart TD
    ContainerEngine["containerd"]
    ShimV2["containerd-shim-kata-v2"]
    Service["TaskService"]
    Runtime["VirtContainer Runtime"]
    Hypervisor["Hypervisor Abstraction"]
    QEMU["QEMU"]
    CH["Cloud Hypervisor"]
    DB["Dragonball"]
    FC["Firecracker"]
    Agent["Kata Agent"]
    
    ContainerEngine -- "OCI requests" --> ShimV2
    ShimV2 -- "Task operations" --> Service
    Service -- "Runtime operations" --> Runtime
    Runtime -- "VM operations" --> Hypervisor
    Hypervisor -- "Specific operations" --> QEMU
    Hypervisor -- "Specific operations" --> CH
    Hypervisor -- "Specific operations" --> DB
    Hypervisor -- "Specific operations" --> FC
    Runtime -- "Container operations" --> Agent
```

Sources: [src/runtime-rs/Makefile:15-16](), [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs:93-104](), [src/runtime-rs/crates/hypervisor/src/lib.rs]()

## Crate Structure

The code is organized into several Rust crates, each with specific responsibilities. The build system manages these via a workspace.

**Runtime-RS Crate Structure**
```mermaid
classDiagram
    class shim {
        "Main entry point"
        "containerd-shim-v2 implementation"
    }
    
    class service {
        "TaskService implementation"
        "Handles containerd task API"
    }
    
    class runtimes {
        "Concrete runtime implementations"
    }
    
    class hypervisor {
        "Hypervisor abstraction layer"
        "Multiple VMM implementations"
    }
    
    class agent {
        "Agent communication"
    }
    
    class resource {
        "Resource management"
    }
    
    class persist {
        "State persistence"
    }
    
    class common {
        "Shared utilities"
    }
    
    class kata_types {
        "Common type definitions"
        "Configuration structures"
    }
    
    shim --> service
    service --> runtimes
    runtimes --> hypervisor
    runtimes --> agent
    runtimes --> resource
    runtimes --> common
    hypervisor --> kata_types
    agent --> kata_types
    resource --> kata_types
    common --> kata_types
```

Sources: [src/runtime-rs/crates/runtimes/Cargo.toml](), [src/runtime-rs/crates/hypervisor/Cargo.toml](), [src/runtime-rs/crates/resource/Cargo.toml]()

The following table shows the key crates and their responsibilities:

| Crate | Responsibility |
|-------|---------------|
| `shim` | Implements the containerd shim v2 API entry point |
| `service` | Implements the containerd task service API |
| `runtimes` | Core container runtime implementation (e.g., `virt_container`) |
| `hypervisor` | Abstraction around different VMM technologies (QEMU, Cloud Hypervisor, etc.) |
| `agent` | Communication with the Kata Agent in the guest via gRPC/ttrpc |
| `resource` | Resource management (cgroups, network, block, share-fs) |
| `persist` | Handling state persistence across restarts |
| `common` | Shared utilities used across components |
| `kata-types` | Common type definitions and configuration |

## Hypervisor Abstraction

The hypervisor abstraction is a core feature of Runtime-RS, allowing it to support multiple hypervisors through a common trait interface.

**Hypervisor Trait Interface**
```mermaid
classDiagram
    class Hypervisor {
        <<trait>>
        +prepare_vm(id, netns, annotations)
        +start_vm(timeout)
        +stop_vm()
        +wait_vm()
        +pause_vm()
        +resume_vm()
        +save_vm()
        +resize_vcpu(old_vcpus, new_vcpus)
        +resize_memory(new_mem_mb)
        +add_device(device)
        +remove_device(device)
        +update_device(device)
        +get_agent_socket()
        +disconnect()
        +hypervisor_config()
        +get_thread_ids()
        +get_pids()
        +get_vmm_master_tid()
        +get_ns_path()
        +cleanup()
        +check()
        +get_jailer_root()
        +capabilities()
        +get_hypervisor_metrics()
    }
```

Sources: [src/runtime-rs/crates/hypervisor/src/lib.rs:114-162]()

### Supported Hypervisors

Runtime-RS supports multiple hypervisors, each implemented as a concrete type that implements the `Hypervisor` trait:

**Hypervisor Implementations**
```mermaid
classDiagram
    class Hypervisor {
        <<trait>>
    }
    
    class Qemu {
        +new() Qemu
    }
    
    class Dragonball {
        +new() Dragonball
    }
    
    class CloudHypervisor {
        +new() CloudHypervisor
    }
    
    class Firecracker {
        +new() Firecracker
    }
    
    Hypervisor <|.. Qemu
    Hypervisor <|.. Dragonball
    Hypervisor <|.. CloudHypervisor
    Hypervisor <|.. Firecracker
```

Sources: [src/runtime-rs/crates/hypervisor/src/qemu/inner.rs:54-66](), [src/runtime-rs/crates/hypervisor/src/ch/inner_hypervisor.rs:60](), [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs:28-33]()

| Hypervisor | Description | Key Features |
|------------|-------------|--------------|
| QEMU | General-purpose virtualization | Mature, flexible, wide platform support [src/runtime-rs/crates/hypervisor/src/qemu/mod.rs]() |
| Dragonball | Built-in VMM for Kata | Optimized for Kata, performance-focused library VMM [src/runtime-rs/crates/hypervisor/src/dragonball/mod.rs]() |
| Cloud Hypervisor | Modern cloud-focused VMM | Fast boot, low memory overhead, Rust-based [src/runtime-rs/crates/hypervisor/src/ch/inner_hypervisor.rs:60]() |
| Firecracker | Lightweight VMM | Minimal attack surface, serverless focus [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs:28]() |

## QEMU Implementation

The QEMU implementation consists of an inner management struct, a command line generator, and a QMP (QEMU Machine Protocol) client.

**QEMU Implementation Structure**
```mermaid
classDiagram
    class Qemu {
        -inner: Arc<RwLock<QemuInner>>
    }

    class QemuInner {
        -id: String
        -qemu_process: Mutex<Option<Child>>
        -qmp: Option<Qmp>
        -config: HypervisorConfig
        -devices: Vec<DeviceType>
        +prepare_vm(id, netns)
        +start_vm(timeout)
    }

    class QemuCmdLine {
        +new(id, config)
        +add_virtiofs_share(...)
        +add_vsock(...)
        +add_block_device(...)
        +add_network_device(...)
    }

    class Qmp {
        -qmp: qapi::Qmp
        +hotplug_vcpus(count)
        +execute_migration(uri)
    }

    Qemu --> QemuInner
    QemuInner --> QemuCmdLine : uses
    QemuInner --> Qmp : uses
```

Sources: [src/runtime-rs/crates/hypervisor/src/qemu/inner.rs:54-66](), [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:107-112](), [src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs:39-58]()

### Command Line Generation
The `QemuCmdLine` struct follows a builder-like pattern to construct the complex QEMU command line. It uses a 1:1 mapping between QEMU switches and internal structs like `Netdev` or `DeviceVirtioNet` [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:97-112]().

## Resource Management

The `ResourceManager` is responsible for handling host-side resources and mapping them into the guest.

**Resource Management Data Flow**
```mermaid
flowchart LR
    RM["ResourceManagerInner"]
    DM["DeviceManager"]
    NI["Network"]
    SF["ShareFs"]
    
    RM --> DM
    RM --> NI
    RM --> SF
    
    DM -- "handles" --> Block["Block Devices"]
    DM -- "handles" --> VFIO["VFIO Devices"]
    NI -- "handles" --> Net["TAP/Vhost-net"]
    SF -- "handles" --> VFS["Virtio-FS"]
```

Sources: [src/runtime-rs/crates/resource/src/manager_inner.rs:48-63](), [src/runtime-rs/crates/resource/src/manager_inner.rs:144-196]()

Key components:
- **DeviceManager**: Manages device topology and hotplugging via the hypervisor trait [src/runtime-rs/crates/resource/src/manager_inner.rs:75-78]().
- **Network**: Handles network namespace transitions and interface setup [src/runtime-rs/crates/resource/src/manager_inner.rs:176-180]().
- **ShareFs**: Manages host-to-guest file sharing (typically via `virtio-fs`) [src/runtime-rs/crates/resource/src/manager_inner.rs:150-175]().

## Container and Sandbox Lifecycle

The `VirtSandbox` struct represents the Kata Sandbox (VM), while `Container` manages individual container instances within that sandbox.

**Sandbox and Container Management**
```mermaid
classDiagram
    class VirtSandbox {
        -sid: String
        -agent: Arc<dyn Agent>
        -hypervisor: Arc<dyn Hypervisor>
        -resource_manager: Arc<ResourceManager>
        +start_sandbox()
        +stop_sandbox()
    }

    class Container {
        -container_id: ContainerID
        -spec: oci::Spec
        -inner: Arc<RwLock<ContainerInner>>
        +create(spec)
        +start()
    }

    class ContainerInner {
        -init_process: Process
        -rootfs: Vec<Rootfs>
        -volumes: Vec<Volume>
    }

    VirtSandbox "1" *-- "many" Container
    Container --> ContainerInner
```

Sources: [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs:93-104](), [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/container.rs:44-54](), [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/container.rs:100-102]()

### Creation Flow
1. **Sandbox Creation**: `VirtSandbox::new` initializes the hypervisor and resource manager [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs:123-146]().
2. **VM Preparation**: `prepare_for_start_sandbox` configures sockets, networking, and share-fs [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs:161-208]().
3. **Container Setup**: `Container::create` amends the OCI spec, handles rootfs mounts, and configures volumes [src/runtime-rs/crates/runtimes/virt_container/src/container_manager/container.rs:100-180]().

## Configuration System

Configuration is loaded from TOML files and can be overridden by OCI annotations.

| Configuration Component | Role |
|-------------------------|------|
| `HypervisorConfig` | Defines VMM path, kernel, image, and resource defaults [src/libs/kata-types/src/config/hypervisor/mod.rs:219-288]() |
| `BootInfo` | Kernel path, initrd, and boot parameters [src/libs/kata-types/src/config/hypervisor/mod.rs:307-330]() |
| `MemoryInfo` | Default memory size and hotplug limits [src/libs/kata-types/src/config/hypervisor/mod.rs:411-430]() |

Sources: [src/libs/kata-types/src/config/hypervisor/mod.rs](), [src/runtime-rs/crates/runtimes/src/manager.rs:174-181]()

### Annotations
Runtime-RS looks for specific annotations with the prefix `io.katacontainers.config.` to override TOML settings at runtime, such as `io.katacontainers.config.hypervisor.path` [src/libs/kata-types/src/annotations/mod.rs:38-42](), [src/libs/kata-types/src/annotations/mod.rs:85-88]().

## Confidential Computing (CoCo)

Runtime-RS supports confidential guests through specialized protection devices (TDX, SEV-SNP).

**Protection Device Configuration**
```mermaid
flowchart TD
    Config["HypervisorConfig"]
    Prot["ProtectionDeviceConfig"]
    TDX["TdxConfig"]
    SNP["SevSnpConfig"]
    
    Config -- "defines" --> Prot
    Prot -- "can be" --> TDX
    Prot -- "can be" --> SNP
```

Sources: [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs:39](), [src/runtime-rs/crates/hypervisor/src/qemu/inner.rs:165-184](), [src/libs/kata-sys-util/src/protection.rs:28-49]()

- **TDX**: Configures the VM with Intel Trust Domain Extensions [src/runtime-rs/crates/hypervisor/src/qemu/inner.rs:183-184]().
- **SEV-SNP**: Configures the VM with AMD Secure Nested Paging, including `cbitpos` and firmware path [src/runtime-rs/crates/hypervisor/src/qemu/inner.rs:166-181]().
- **InitData**: Handles the injection of confidential computing initialization data [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs:198-208]().

---

# Page: Dragonball VMM

# Dragonball VMM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dragonball/Cargo.toml](src/dragonball/Cargo.toml)
- [src/dragonball/src/address_space_manager.rs](src/dragonball/src/address_space_manager.rs)
- [src/dragonball/src/api/v1/mod.rs](src/dragonball/src/api/v1/mod.rs)
- [src/dragonball/src/api/v1/vmm_action.rs](src/dragonball/src/api/v1/vmm_action.rs)
- [src/dragonball/src/config_manager.rs](src/dragonball/src/config_manager.rs)
- [src/dragonball/src/device_manager/blk_dev_mgr.rs](src/dragonball/src/device_manager/blk_dev_mgr.rs)
- [src/dragonball/src/device_manager/console_manager.rs](src/dragonball/src/device_manager/console_manager.rs)
- [src/dragonball/src/device_manager/fs_dev_mgr.rs](src/dragonball/src/device_manager/fs_dev_mgr.rs)
- [src/dragonball/src/device_manager/mod.rs](src/dragonball/src/device_manager/mod.rs)
- [src/dragonball/src/device_manager/vfio_dev_mgr/mod.rs](src/dragonball/src/device_manager/vfio_dev_mgr/mod.rs)
- [src/dragonball/src/device_manager/vfio_dev_mgr/pci_vfio.rs](src/dragonball/src/device_manager/vfio_dev_mgr/pci_vfio.rs)
- [src/dragonball/src/device_manager/vsock_dev_mgr.rs](src/dragonball/src/device_manager/vsock_dev_mgr.rs)
- [src/dragonball/src/error.rs](src/dragonball/src/error.rs)
- [src/dragonball/src/lib.rs](src/dragonball/src/lib.rs)
- [src/dragonball/src/test_utils.rs](src/dragonball/src/test_utils.rs)
- [src/dragonball/src/vcpu/aarch64.rs](src/dragonball/src/vcpu/aarch64.rs)
- [src/dragonball/src/vcpu/mod.rs](src/dragonball/src/vcpu/mod.rs)
- [src/dragonball/src/vcpu/vcpu_impl.rs](src/dragonball/src/vcpu/vcpu_impl.rs)
- [src/dragonball/src/vcpu/vcpu_manager.rs](src/dragonball/src/vcpu/vcpu_manager.rs)
- [src/dragonball/src/vcpu/x86_64.rs](src/dragonball/src/vcpu/x86_64.rs)
- [src/dragonball/src/vm/aarch64.rs](src/dragonball/src/vm/aarch64.rs)
- [src/dragonball/src/vm/kernel_config.rs](src/dragonball/src/vm/kernel_config.rs)
- [src/dragonball/src/vm/mod.rs](src/dragonball/src/vm/mod.rs)
- [src/dragonball/src/vm/x86_64.rs](src/dragonball/src/vm/x86_64.rs)
- [src/runtime-rs/crates/agent/src/kata/mod.rs](src/runtime-rs/crates/agent/src/kata/mod.rs)
- [src/runtime-rs/crates/agent/src/log_forwarder.rs](src/runtime-rs/crates/agent/src/log_forwarder.rs)
- [src/runtime-rs/crates/agent/src/sock/hybrid_vsock.rs](src/runtime-rs/crates/agent/src/sock/hybrid_vsock.rs)
- [src/runtime-rs/crates/agent/src/sock/mod.rs](src/runtime-rs/crates/agent/src/sock/mod.rs)
- [src/runtime-rs/crates/agent/src/sock/remote.rs](src/runtime-rs/crates/agent/src/sock/remote.rs)
- [src/runtime-rs/crates/agent/src/sock/vsock.rs](src/runtime-rs/crates/agent/src/sock/vsock.rs)
- [src/runtime-rs/crates/hypervisor/src/device/device_manager.rs](src/runtime-rs/crates/hypervisor/src/device/device_manager.rs)
- [src/runtime-rs/crates/hypervisor/src/device/driver/mod.rs](src/runtime-rs/crates/hypervisor/src/device/driver/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/device/driver/vfio.rs](src/runtime-rs/crates/hypervisor/src/device/driver/vfio.rs)
- [src/runtime-rs/crates/hypervisor/src/device/driver/vhost_user_blk.rs](src/runtime-rs/crates/hypervisor/src/device/driver/vhost_user_blk.rs)
- [src/runtime-rs/crates/hypervisor/src/device/driver/vhost_user_net.rs](src/runtime-rs/crates/hypervisor/src/device/driver/vhost_user_net.rs)
- [src/runtime-rs/crates/hypervisor/src/device/driver/virtio_blk_modern.rs](src/runtime-rs/crates/hypervisor/src/device/driver/virtio_blk_modern.rs)
- [src/runtime-rs/crates/hypervisor/src/device/driver/virtio_vsock.rs](src/runtime-rs/crates/hypervisor/src/device/driver/virtio_vsock.rs)
- [src/runtime-rs/crates/hypervisor/src/device/mod.rs](src/runtime-rs/crates/hypervisor/src/device/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/device/pci_path.rs](src/runtime-rs/crates/hypervisor/src/device/pci_path.rs)
- [src/runtime-rs/crates/hypervisor/src/dragonball/inner_device.rs](src/runtime-rs/crates/hypervisor/src/dragonball/inner_device.rs)
- [src/runtime-rs/crates/hypervisor/src/dragonball/inner_hypervisor.rs](src/runtime-rs/crates/hypervisor/src/dragonball/inner_hypervisor.rs)
- [src/runtime-rs/crates/hypervisor/src/dragonball/vmm_instance.rs](src/runtime-rs/crates/hypervisor/src/dragonball/vmm_instance.rs)
- [src/runtime-rs/crates/hypervisor/src/firecracker/inner.rs](src/runtime-rs/crates/hypervisor/src/firecracker/inner.rs)
- [src/runtime-rs/crates/hypervisor/src/firecracker/inner_hypervisor.rs](src/runtime-rs/crates/hypervisor/src/firecracker/inner_hypervisor.rs)
- [src/runtime-rs/crates/hypervisor/src/firecracker/mod.rs](src/runtime-rs/crates/hypervisor/src/firecracker/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/remote/inner.rs](src/runtime-rs/crates/hypervisor/src/remote/inner.rs)
- [src/runtime-rs/crates/hypervisor/src/remote/mod.rs](src/runtime-rs/crates/hypervisor/src/remote/mod.rs)

</details>





Dragonball is a lightweight Virtual Machine Manager (VMM) built for Kata Containers. It is implemented in Rust and based on the Linux Kernel-based Virtual Machine (KVM) which is optimized for container workloads to provide secure isolation with minimal overhead [src/dragonball/src/lib.rs:5-7]().

## Overview

Dragonball serves as a library-style VMM within the Kata Containers ecosystem. It offers a modular architecture where device virtualization, CPU management, and memory handling are decoupled into specialized managers.

```mermaid
flowchart TD
    subgraph "Dragonball VMM Architecture"
        Vmm["Vmm (src/dragonball/src/vmm.rs)"]
        VmmAction["VmmAction (src/dragonball/src/api/v1/vmm_action.rs)"]
        EventMgr["EventManager (src/dragonball/src/event_manager.rs)"]
        
        subgraph "Virtual Machine (src/dragonball/src/vm/mod.rs)"
            VM["Vm Struct"]
            AddressSpaceMgr["AddressSpaceMgr (src/dragonball/src/address_space_manager.rs)"]
            DeviceManager["DeviceManager (src/dragonball/src/device_manager/mod.rs)"]
            ResourceManager["ResourceManager (src/dragonball/src/resource_manager.rs)"]
            VcpuManager["VcpuManager (src/dragonball/src/vcpu/vcpu_manager.rs)"]
        end
        
        VmmAction -- "Triggers" --> Vmm
        Vmm --- EventMgr
        Vmm --- VM
        
        VM --- AddressSpaceMgr
        VM --- DeviceManager
        VM --- ResourceManager
        VM --- VcpuManager
        
        VcpuManager --- Vcpu1["Vcpu (src/dragonball/src/vcpu/vcpu_impl.rs)"]
        
        DeviceManager --- BlockDevMgr["BlockDeviceMgr (src/dragonball/src/device_manager/blk_dev_mgr.rs)"]
        DeviceManager --- NetDevMgr["NetworkDeviceMgr (src/dragonball/src/device_manager/net_dev_mgr.rs)"]
        DeviceManager --- FsDevMgr["FsDeviceMgr (src/dragonball/src/device_manager/fs_dev_mgr.rs)"]
        DeviceManager --- VsockDevMgr["VsockDeviceMgr (src/dragonball/src/device_manager/vsock_dev_mgr.rs)"]
        DeviceManager --- VfioDevMgr["VfioDeviceMgr (src/dragonball/src/device_manager/vfio_dev_mgr/mod.rs)"]
    end
```
Sources: [src/dragonball/src/vmm.rs:37-47](), [src/dragonball/src/vm/mod.rs:186-214](), [src/dragonball/src/lib.rs:5-7]()

## Architecture Components

### VMM Core and API Interface
The `Vmm` struct acts as the top-level coordinator. It processes `VmmAction` requests, which represent the public interface of the VMM [src/dragonball/src/api/v1/vmm_action.rs:158-160]().

Key Actions in `VmmAction`:
*   `ConfigureBootSource`: Sets up the kernel and boot parameters [src/dragonball/src/api/v1/vmm_action.rs:162-162]().
*   `StartMicroVm`: Launches the VM instance [src/dragonball/src/api/v1/vmm_action.rs:165-165]().
*   `InsertBlockDevice` / `InsertNetworkDevice`: Dynamically adds virtio devices [src/dragonball/src/api/v1/vmm_action.rs:178-181]().

Sources: [src/dragonball/src/api/v1/vmm_action.rs:158-263](), [src/dragonball/src/vmm.rs:37-47]()

### Virtual Machine (VM) Instance
The `Vm` struct manages the state and resources of a single virtual machine. It holds references to the KVM file descriptors (`VmFd`), memory layouts, and all subsystem managers [src/dragonball/src/vm/mod.rs:177-205]().

**VM Configuration (`VmConfigInfo`):**
Defines the VM's footprint, including `vcpu_count`, `mem_size_mib`, and `cpu_topology` [src/dragonball/src/vm/mod.rs:127-151]().

Sources: [src/dragonball/src/vm/mod.rs:127-151](), [src/dragonball/src/vm/mod.rs:177-205]()

## Device Management Subsystem

The `DeviceManager` coordinates various specialized device managers. It handles both legacy devices (like COM ports) and modern Virtio/Vfio devices [src/dragonball/src/device_manager/mod.rs:4-29]().

### Virtio Device Implementations
Dragonball supports a wide range of Virtio devices, often utilizing `dbs-virtio-devices` as a backend [src/dragonball/Cargo.toml:26-28]().

| Device Manager | Implementation File | Supported Backends |
| :--- | :--- | :--- |
| `BlockDeviceMgr` | `src/dragonball/src/device_manager/blk_dev_mgr.rs` | Virtio-blk, Vhost-user-blk, Local Files [src/dragonball/src/device_manager/blk_dev_mgr.rs:9-28]() |
| `NetworkDeviceMgr` | `src/dragonball/src/device_manager/net_dev_mgr.rs` | Virtio-net, Vhost-net, Vhost-user-net [src/dragonball/src/device_manager/mod.rs:98-104]() |
| `FsDeviceMgr` | `src/dragonball/src/device_manager/fs_dev_mgr.rs` | Virtio-fs, Vhost-user-fs [src/dragonball/src/device_manager/mod.rs:108-110]() |
| `VsockDeviceMgr` | `src/dragonball/src/device_manager/vsock_dev_mgr.rs` | Virtio-vsock [src/dragonball/src/device_manager/mod.rs:80-84]() |
| `MemDeviceMgr` | `src/dragonball/src/device_manager/mem_dev_mgr.rs` | Virtio-mem [src/dragonball/src/device_manager/mod.rs:118-120]() |
| `BalloonDeviceMgr` | `src/dragonball/src/device_manager/balloon_dev_mgr.rs` | Virtio-balloon [src/dragonball/src/device_manager/mod.rs:124-126]() |
| `VfioDeviceMgr` | `src/dragonball/src/device_manager/vfio_dev_mgr/mod.rs` | PCI/MMIO Passthrough [src/dragonball/src/device_manager/mod.rs:130-132]() |

Sources: [src/dragonball/src/device_manager/mod.rs:80-132](), [src/dragonball/src/device_manager/blk_dev_mgr.rs:9-28]()

## vCPU Management

The `VcpuManager` handles the lifecycle of virtual CPUs, including bootstrap and hotplug operations [src/dragonball/src/vcpu/vcpu_manager.rs:11-12]().

### vCPU Lifecycle and States
Each vCPU runs in its own thread and is managed via a `VcpuHandle` [src/dragonball/src/vcpu/vcpu_manager.rs:197-202](). The manager can pause, resume, or exit all vCPUs simultaneously [src/dragonball/src/vcpu/vcpu_impl.rs:190-198]().

```mermaid
stateDiagram-v2
    [*] --> Created: VcpuManager::create_boot_vcpus()
    Created --> Running: Vcpu::run()
    Running --> Paused: VcpuEvent::Pause
    Paused --> Running: VcpuEvent::Resume
    Running --> Exited: VcpuEvent::Exit
    Exited --> [*]
```
Sources: [src/dragonball/src/vcpu/vcpu_impl.rs:190-198](), [src/dragonball/src/vcpu/vcpu_manager.rs:209-234]()

## Memory and Address Space

Dragonball uses an `AddressSpaceMgr` to manage the guest's physical address space [src/dragonball/src/address_space_manager.rs:4-16](). It differentiates between:
1.  **Guest Memory**: The RAM available to the guest OS [src/dragonball/src/address_space_manager.rs:14-16]().
2.  **MMIO Regions**: Memory-mapped I/O ranges for virtio devices or passthrough BARs [src/dragonball/src/address_space_manager.rs:9-11]().

It supports `GuestMemoryAtomic` for features like `virtio-fs` that require thread-safe memory access [src/dragonball/src/address_space_manager.rs:56-58]().

Sources: [src/dragonball/src/address_space_manager.rs:4-63](), [src/dragonball/Cargo.toml:75-79]()

## Architecture Specifics (x86_64 vs aarch64)

Dragonball provides architecture-specific implementations for VM initialization and system configuration.

### aarch64 Initialization
On aarch64, the sequence is strict: vCPUs must be created before the Interrupt Controller (GIC) is initialized [src/dragonball/src/vm/aarch64.rs:90-93]().
1.  Load Kernel [src/dragonball/src/vm/aarch64.rs:94-94]().
2.  Create boot vCPUs [src/dragonball/src/vm/aarch64.rs:95-98]().
3.  Setup GIC (Generic Interrupt Controller) [src/dragonball/src/vm/aarch64.rs:99-99]().
4.  Setup PMU (Performance Monitoring Unit) [src/dragonball/src/vm/aarch64.rs:100-100]().
5.  Initialize Devices and FDT (Flattened Device Tree) [src/dragonball/src/vm/aarch64.rs:101-177]().

Sources: [src/dragonball/src/vm/aarch64.rs:29-180](), [src/dragonball/src/vcpu/vcpu_impl.rs:164-183]()

## Integration as a Library VMM

Dragonball is designed to be embedded directly into the Kata Containers runtime (specifically `runtime-rs`). It exposes a clean API through the `Vmm` and `VmmAction` types, allowing the runtime to manage sandboxes without spawning external VMM processes.

The `runtime-rs` hypervisor crate provides an `Hypervisor` trait [src/runtime-rs/crates/hypervisor/src/device/mod.rs:72-99]() which `DragonballInner` implements [src/runtime-rs/crates/hypervisor/src/dragonball/inner_hypervisor.rs:20-20](). This allows `runtime-rs` to interact with Dragonball in a standardized way, abstracting the underlying VMM implementation.

The `DeviceManager` in `runtime-rs` [src/runtime-rs/crates/hypervisor/src/device/device_manager.rs:103-107]() manages devices for the hypervisor. When adding a device, it calls the `add_device` method on the underlying hypervisor implementation, which for Dragonball is `DragonballInner::add_device` [src/runtime-rs/crates/hypervisor/src/dragonball/inner_device.rs:41-41](). This method then translates the generic `DeviceType` into Dragonball-specific device configurations and calls the appropriate Dragonball VMM API to hotplug the device.

```mermaid
sequenceDiagram
    participant R as "runtime-rs"
    participant DM as "runtime-rs::DeviceManager"
    participant H as "runtime-rs::Hypervisor (trait)"
    participant DB as "DragonballInner (implements Hypervisor)"
    participant DB_VMM as "Dragonball VMM Core"

    R->>DM: add_device(device_id, DeviceType)
    DM->>H: attach(device_id, pcie_topo, self)
    H->>DB: add_device(DeviceType)
    DB->>DB_VMM: VmmAction::InsertBlockDevice(...)
    DB_VMM-->>DB: Device hotplugged
    DB-->>H: Ok(DeviceType)
    H-->>DM: Ok(())
    DM-->>R: Ok(())
```
Sources: [src/runtime-rs/crates/hypervisor/src/device/mod.rs:72-99](), [src/runtime-rs/crates/hypervisor/src/dragonball/inner_hypervisor.rs:20-20](), [src/runtime-rs/crates/hypervisor/src/device/device_manager.rs:103-107](), [src/runtime-rs/crates/hypervisor/src/dragonball/inner_device.rs:41-41]()

### Error Handling
The VMM uses a hierarchical error system:
*   `VmmActionError`: High-level errors returned to the API caller [src/dragonball/src/api/v1/vmm_action.rs:61-154]().
*   `StartMicroVmError`: Specific errors encountered during the boot sequence [src/dragonball/src/error.rs:97-194]().
*   Subsystem errors: `DeviceMgrError`, `VcpuManagerError`, `AddressManagerError` [src/dragonball/src/device_manager/mod.rs:145-212](), [src/dragonball/src/vcpu/vcpu_manager.rs:50-126](), [src/dragonball/src/address_space_manager.rs:81-175]().

Sources: [src/dragonball/src/error.rs:34-194](), [src/dragonball/src/api/v1/vmm_action.rs:61-154]()

---

# Page: Confidential Containers and Security

# Confidential Containers and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push-oras-tarball-cache.yaml](.github/workflows/push-oras-tarball-cache.yaml)
- [src/agent/policy/Cargo.toml](src/agent/policy/Cargo.toml)
- [src/agent/policy/src/policy.rs](src/agent/policy/src/policy.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/cpu.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/cpu.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/cpuset.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/cpuset.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/memory.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/memory.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/pids.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/pids.rs)
- [src/agent/rustjail/src/cgroups/systemd/subsystem/transformer.rs](src/agent/rustjail/src/cgroups/systemd/subsystem/transformer.rs)
- [src/agent/rustjail/src/seccomp.rs](src/agent/rustjail/src/seccomp.rs)
- [src/agent/src/initdata.rs](src/agent/src/initdata.rs)
- [src/agent/src/policy.rs](src/agent/src/policy.rs)
- [src/agent/testdata/initdata.img](src/agent/testdata/initdata.img)
- [src/libs/kata-sys-util/src/protection.rs](src/libs/kata-sys-util/src/protection.rs)
- [src/libs/kata-types/src/config/hypervisor/rate_limiter.rs](src/libs/kata-types/src/config/hypervisor/rate_limiter.rs)
- [src/libs/kata-types/src/initdata.rs](src/libs/kata-types/src/initdata.rs)
- [src/libs/pod-resources-rs/Cargo.toml](src/libs/pod-resources-rs/Cargo.toml)
- [src/libs/pod-resources-rs/proto/pod_resources.proto](src/libs/pod-resources-rs/proto/pod_resources.proto)
- [src/libs/pod-resources-rs/src/lib.rs](src/libs/pod-resources-rs/src/lib.rs)
- [src/libs/pod-resources-rs/src/pod_resources/mod.rs](src/libs/pod-resources-rs/src/pod_resources/mod.rs)
- [src/libs/pod-resources-rs/src/pod_resources/v1.rs](src/libs/pod-resources-rs/src/pod_resources/v1.rs)
- [src/runtime-rs/crates/hypervisor/ch-config/src/ch_api.rs](src/runtime-rs/crates/hypervisor/ch-config/src/ch_api.rs)
- [src/runtime-rs/crates/hypervisor/ch-config/src/convert.rs](src/runtime-rs/crates/hypervisor/ch-config/src/convert.rs)
- [src/runtime-rs/crates/hypervisor/ch-config/src/errors.rs](src/runtime-rs/crates/hypervisor/ch-config/src/errors.rs)
- [src/runtime-rs/crates/hypervisor/ch-config/src/lib.rs](src/runtime-rs/crates/hypervisor/ch-config/src/lib.rs)
- [src/runtime-rs/crates/hypervisor/src/ch/inner.rs](src/runtime-rs/crates/hypervisor/src/ch/inner.rs)
- [src/runtime-rs/crates/hypervisor/src/ch/inner_device.rs](src/runtime-rs/crates/hypervisor/src/ch/inner_device.rs)
- [src/runtime-rs/crates/hypervisor/src/ch/inner_hypervisor.rs](src/runtime-rs/crates/hypervisor/src/ch/inner_hypervisor.rs)
- [src/tools/genpolicy/.gitignore](src/tools/genpolicy/.gitignore)
- [src/tools/genpolicy/Cargo.toml](src/tools/genpolicy/Cargo.toml)
- [src/tools/genpolicy/Makefile](src/tools/genpolicy/Makefile)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-aks-cbl-mariner-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-aks-cbl-mariner-drop-in.json)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-aks-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-aks-drop-in.json)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-drop-in.json)
- [src/tools/genpolicy/genpolicy-settings.json](src/tools/genpolicy/genpolicy-settings.json)
- [src/tools/genpolicy/rules.rego](src/tools/genpolicy/rules.rego)
- [src/tools/genpolicy/src/config_map.rs](src/tools/genpolicy/src/config_map.rs)
- [src/tools/genpolicy/src/cronjob.rs](src/tools/genpolicy/src/cronjob.rs)
- [src/tools/genpolicy/src/daemon_set.rs](src/tools/genpolicy/src/daemon_set.rs)
- [src/tools/genpolicy/src/deployment.rs](src/tools/genpolicy/src/deployment.rs)
- [src/tools/genpolicy/src/job.rs](src/tools/genpolicy/src/job.rs)
- [src/tools/genpolicy/src/lib.rs](src/tools/genpolicy/src/lib.rs)
- [src/tools/genpolicy/src/list.rs](src/tools/genpolicy/src/list.rs)
- [src/tools/genpolicy/src/main.rs](src/tools/genpolicy/src/main.rs)
- [src/tools/genpolicy/src/mount_and_storage.rs](src/tools/genpolicy/src/mount_and_storage.rs)
- [src/tools/genpolicy/src/no_policy.rs](src/tools/genpolicy/src/no_policy.rs)
- [src/tools/genpolicy/src/pod.rs](src/tools/genpolicy/src/pod.rs)
- [src/tools/genpolicy/src/policy.rs](src/tools/genpolicy/src/policy.rs)
- [src/tools/genpolicy/src/registry.rs](src/tools/genpolicy/src/registry.rs)
- [src/tools/genpolicy/src/registry_containerd.rs](src/tools/genpolicy/src/registry_containerd.rs)
- [src/tools/genpolicy/src/replica_set.rs](src/tools/genpolicy/src/replica_set.rs)
- [src/tools/genpolicy/src/replication_controller.rs](src/tools/genpolicy/src/replication_controller.rs)
- [src/tools/genpolicy/src/secret.rs](src/tools/genpolicy/src/secret.rs)
- [src/tools/genpolicy/src/settings.rs](src/tools/genpolicy/src/settings.rs)
- [src/tools/genpolicy/src/stateful_set.rs](src/tools/genpolicy/src/stateful_set.rs)
- [src/tools/genpolicy/src/utils.rs](src/tools/genpolicy/src/utils.rs)
- [src/tools/genpolicy/src/yaml.rs](src/tools/genpolicy/src/yaml.rs)
- [src/tools/genpolicy/tests/policy/main.rs](src/tools/genpolicy/tests/policy/main.rs)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/generate_name/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/generate_name/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/gid/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/gid/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/network_namespace/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/network_namespace/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/fsgroup/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/fsgroup/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/runas/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/runas/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/supplemental_groups/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/supplemental_groups/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/sysctls/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/sysctls/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/config_map/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/config_map/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/container_image/pod.yaml](src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/container_image/pod.yaml)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/container_image/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/container_image/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/emptydir/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/emptydir/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/state/createcontainer/testcases.json](src/tools/genpolicy/tests/policy/testdata/state/createcontainer/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/state/execprocess/testcases.json](src/tools/genpolicy/tests/policy/testdata/state/execprocess/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/state/execprocessdeployment/testcases.json](src/tools/genpolicy/tests/policy/testdata/state/execprocessdeployment/testcases.json)
- [src/tools/kata-ctl/src/arch/mod.rs](src/tools/kata-ctl/src/arch/mod.rs)
- [src/tools/kata-ctl/src/arch/powerpc64/mod.rs](src/tools/kata-ctl/src/arch/powerpc64/mod.rs)
- [tests/integration/kubernetes/confidential_kbs.sh](tests/integration/kubernetes/confidential_kbs.sh)
- [tests/integration/kubernetes/k8s-confidential-attestation.bats](tests/integration/kubernetes/k8s-confidential-attestation.bats)
- [tests/integration/kubernetes/k8s-guest-pull-image-authenticated.bats](tests/integration/kubernetes/k8s-guest-pull-image-authenticated.bats)
- [tests/integration/kubernetes/k8s-guest-pull-image-encrypted.bats](tests/integration/kubernetes/k8s-guest-pull-image-encrypted.bats)
- [tests/integration/kubernetes/k8s-guest-pull-image-signature.bats](tests/integration/kubernetes/k8s-guest-pull-image-signature.bats)
- [tests/integration/kubernetes/k8s-liveness-probes.bats](tests/integration/kubernetes/k8s-liveness-probes.bats)
- [tests/integration/kubernetes/k8s-policy-hard-coded.bats](tests/integration/kubernetes/k8s-policy-hard-coded.bats)
- [tests/integration/kubernetes/k8s-sealed-secret.bats](tests/integration/kubernetes/k8s-sealed-secret.bats)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-hard-coded.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-hard-coded.yaml)
- [tools/packaging/kata-deploy/local-build/kata-deploy-copy-libseccomp-installer.sh](tools/packaging/kata-deploy/local-build/kata-deploy-copy-libseccomp-installer.sh)
- [tools/packaging/scripts/download-with-oras-cache.sh](tools/packaging/scripts/download-with-oras-cache.sh)
- [tools/packaging/scripts/populate-oras-tarball-cache.sh](tools/packaging/scripts/populate-oras-tarball-cache.sh)
- [tools/packaging/static-build/agent/Dockerfile](tools/packaging/static-build/agent/Dockerfile)
- [tools/packaging/static-build/agent/build-static-agent.sh](tools/packaging/static-build/agent/build-static-agent.sh)
- [tools/packaging/static-build/agent/build.sh](tools/packaging/static-build/agent/build.sh)
- [tools/packaging/static-build/busybox/Dockerfile](tools/packaging/static-build/busybox/Dockerfile)
- [tools/packaging/static-build/busybox/build-static-busybox.sh](tools/packaging/static-build/busybox/build-static-busybox.sh)
- [tools/packaging/static-build/busybox/build.sh](tools/packaging/static-build/busybox/build.sh)
- [tools/packaging/static-build/busybox/busybox.nvidia.fragment](tools/packaging/static-build/busybox/busybox.nvidia.fragment)
- [tools/packaging/static-build/pause-image/Dockerfile](tools/packaging/static-build/pause-image/Dockerfile)
- [tools/packaging/static-build/pause-image/build-static-pause-image.sh](tools/packaging/static-build/pause-image/build-static-pause-image.sh)
- [tools/packaging/static-build/pause-image/build.sh](tools/packaging/static-build/pause-image/build.sh)
- [tools/packaging/static-build/shim-v2/Dockerfile](tools/packaging/static-build/shim-v2/Dockerfile)
- [tools/packaging/static-build/tools/Dockerfile](tools/packaging/static-build/tools/Dockerfile)
- [tools/packaging/static-build/tools/build-static-tools.sh](tools/packaging/static-build/tools/build-static-tools.sh)
- [tools/packaging/static-build/tools/build.sh](tools/packaging/static-build/tools/build.sh)

</details>



This page describes the confidential computing features of Kata Containers. It covers the mechanisms used to ensure the integrity and confidentiality of workloads running within Trusted Execution Environments (TEEs), including policy enforcement, attestation, and secure image management.

## Agent Policy Enforcement

Kata Containers utilizes an Open Policy Agent (OPA) based enforcement mechanism within the guest VM to restrict the actions the `kata-agent` can perform. This prevents a compromised host or malicious runtime from manipulating the guest workload.

### genpolicy Tool
The `genpolicy` tool is a Rust-based utility used to automatically generate Rego-based policies from Kubernetes YAML resources (Pods, Deployments, etc.) [src/tools/genpolicy/src/main.rs]() [src/tools/genpolicy/src/yaml.rs:143-240](). It maps Kubernetes-level abstractions to low-level OCI and agent-request constraints.

- **Data Sources**: It pulls container image metadata (command, entrypoint, env, users) from OCI registries to ensure the policy matches the actual container content [src/tools/genpolicy/src/registry.rs:134-139]().
- **Policy Mapping**: It converts K8s resources into an `AgentPolicy` structure [src/tools/genpolicy/src/policy.rs:31-47]().
- **Output**: The tool generates a `rules.rego` file and a `policy_data` JSON object containing allowed container specs, storage mounts, and devices [src/tools/genpolicy/src/policy.rs:51-71](). The `genpolicy-settings.json` file provides default OCI specifications and volume configurations for various container types (e.g., `pause_container`, `other_container`) and volume types (e.g., `emptyDir`, `configMap`) [src/tools/genpolicy/genpolicy-settings.json:2-214]().

### Rego Rules and Enforcement
The `kata-agent` embeds an OPA engine (or a compatible evaluator like `regorus`) to validate incoming gRPC requests against the loaded policy [src/tools/genpolicy/rules.rego:5-11](). The `rules.rego` file defines default behaviors for various agent requests, typically denying actions that could compromise confidentiality or integrity unless explicitly allowed by the generated policy [src/tools/genpolicy/rules.rego:16-57]().

| Request Type | Default Behavior | Description |
|--------------|------------------|-------------|
| `CreateContainerRequest` | `false` | Blocked unless the OCI spec matches the generated policy [src/tools/genpolicy/rules.rego:17](). The `allow_create_container_input` rule further restricts container creation by disallowing certain OCI fields like `Hooks`, `Solaris`, `Windows`, and specific `Linux` and `Process` configurations [src/tools/genpolicy/rules.rego:134-162](). |
| `ExecProcessRequest` | `false` | Restricted to specific commands defined at generation time [src/tools/genpolicy/rules.rego:24](). |
| `SetPolicyRequest` | `false` | Prevents runtime modification of the security policy [src/tools/genpolicy/rules.rego:44](). |
| `DestroySandboxRequest`| `true` | Allowed by default to permit cleanup [src/tools/genpolicy/rules.rego:23](). |

**Data Flow: Policy Generation to Enforcement**

```mermaid
graph TD
    K8sYAML[("K8s YAML (Pod/Deployment)")] -- "Input" --> GenpolicyTool[genpolicy tool]
    GenpolicyTool -- "Parses K8s resources" --> K8sResource[K8sResource trait]
    GenpolicyTool -- "Fetches image metadata" --> RegistryContainer[registry::Container]
    GenpolicyTool -- "Applies settings" --> Settings[genpolicy-settings.json]

    subgraph Policy Generation
        GenpolicyTool -- "Generates" --> RegoRules[rules.rego]
        GenpolicyTool -- "Generates" --> PolicyData[policy_data JSON]
    end

    RegoRules & PolicyData -- "Embedded in InitData" --> InitData[InitData]
    InitData -- "Passed to VMM" --> VMM[Hypervisor (e.g., Cloud Hypervisor)]
    VMM -- "Boot" --> KataAgent[kata-agent (Guest VM)]

    subgraph Policy Enforcement
        KataAgent -- "Loads policy" --> OPAEngine[OPA Engine (regorus)]
        KataRuntime[kata-runtime (Host)] -- "gRPC Request (e.g., CreateContainerRequest)" --> KataAgent
        KataAgent -- "Evaluates request" --> OPAEngine
        OPAEngine -- "Decision (Allowed/Denied)" --> KataAgent
        KataAgent -- "Allowed" --> ExecuteContainer[Execute Container]
        KataAgent -- "Denied" --> RejectRequest[Reject Request]
    end

    style GenpolicyTool fill:#f9f,stroke:#333,stroke-width:2px
    style RegoRules fill:#ccf,stroke:#333,stroke-width:2px
    style PolicyData fill:#ccf,stroke:#333,stroke-width:2px
    style InitData fill:#cfc,stroke:#333,stroke-width:2px
    style KataAgent fill:#fcf,stroke:#333,stroke-width:2px
    style OPAEngine fill:#ffc,stroke:#333,stroke-width:2px
    style KataRuntime fill:#cff,stroke:#333,stroke-width:2px
    style K8sResource fill:#eee,stroke:#333,stroke-width:1px
    style RegistryContainer fill:#eee,stroke:#333,stroke-width:1px
    style Settings fill:#eee,stroke:#333,stroke-width:1px
```
*Sources: [src/tools/genpolicy/src/policy.rs:31-71](), [src/tools/genpolicy/rules.rego:12-61](), [src/agent/policy/Cargo.toml](), [src/tools/genpolicy/src/main.rs](), [src/tools/genpolicy/src/yaml.rs:143-240](), [src/tools/genpolicy/src/registry.rs:134-139](), [src/tools/genpolicy/genpolicy-settings.json:2-214](), [src/tools/genpolicy/rules.rego:16-57](), [src/tools/genpolicy/rules.rego:134-162]()*

---

## TEE Support and Attestation

Kata Containers supports multiple TEE technologies, including Intel TDX, AMD SEV-SNP, and IBM SE [tests/integration/kubernetes/confidential_common.sh:41-45](). The hypervisor configuration (`NamedHypervisorConfig`) includes a `guest_protection_to_use` field to specify the desired TEE [src/runtime-rs/crates/hypervisor/ch-config/src/convert.rs:91-92](). For TDX, specific rootfs settings are enforced, requiring block devices for rootfs and disallowing initrd [src/runtime-rs/crates/hypervisor/ch-config/src/convert.rs:58-89]().

### Key Broker Service (KBS) Integration
The Confidential Containers (CoCo) stack integrates with a Key Broker Service to provide secrets (encryption keys, certificates) only after successful attestation of the guest.

- **Attestation Agent (AA)**: Runs inside the guest to collect hardware evidence (quotes/measurements) [tests/integration/kubernetes/k8s-confidential-attestation.bats:58-60]().
- **Confidential Data Hub (CDH)**: Acts as a proxy for the guest to request resources from the KBS [tests/integration/kubernetes/k8s-confidential-attestation.bats:66-70]().
- **KBC (Key Broker Client)**: Implements the protocol to communicate with specific KBS implementations (e.g., `cc_kbc`) [tests/integration/kubernetes/k8s-confidential-attestation.bats:15](). The `kbs-client` tool is used to interact with the KBS, for example, to set resource policies or upload resource data [tests/integration/kubernetes/confidential_kbs.sh:129-132](). Policies can be set to allow all resources, deny all, or specific resources like GPU0 or CPU0 based on their attestation status [tests/integration/kubernetes/confidential_kbs.sh:55-114]().

**KBS Integration Flow**
```mermaid
graph LR
    subgraph "Guest TEE (TDX/SNP/SE)"
        AA["Attestation Agent (AA)"]
        CDH["Confidential Data Hub (CDH)"]
        Agent["kata-agent"]
    end

    subgraph "External Services"
        KBS["Key Broker Service (Trustee)"]
        AS["Attestation Service"]
        RVPS["Reference Value Provisioning Service"]
    end

    AA -- "1. Request Quote" --> Hardware["TEE Hardware (CPU/PSP)"]
    AA -- "2. Evidence (Quote)" --> KBS
    KBS -- "3. Verify Quote" --> AS
    AS -- "4. Compare with Reference Values" --> RVPS
    RVPS -- "5. Verification Result" --> AS
    AS -- "6. Attestation Result" --> KBS
    KBS -- "7. Secrets (Wrapped)" --> CDH
    CDH -- "8. Keys/Resources" --> Agent

    style AA stroke-dasharray: 5 5
    style KBS stroke-width:2px
```
*Sources: [tests/integration/kubernetes/confidential_kbs.sh:113-116](), [tests/integration/kubernetes/k8s-confidential-attestation.bats:52-60](), [tests/integration/kubernetes/confidential_common.sh:34-49](), [src/runtime-rs/crates/hypervisor/ch-config/src/convert.rs:91-92](), [src/runtime-rs/crates/hypervisor/ch-config/src/convert.rs:58-89](), [tests/integration/kubernetes/confidential_kbs.sh:129-132](), [tests/integration/kubernetes/confidential_kbs.sh:55-114]()*

---

## Secure Image Management

### Guest Pull
To prevent the host from seeing container image contents, Kata supports pulling and decrypting images entirely within the guest VM.
- **Nydus/Snaphotter**: Integration with Nydus allows for lazy pulling and authenticated/encrypted image support [tests/integration/kubernetes/k8s-guest-pull-image-authenticated.bats](), [tests/integration/kubernetes/k8s-guest-pull-image-signature.bats](), [tests/integration/kubernetes/k8s-guest-pull-image-encrypted.bats]().
- **Trusted Storage**: Images can be unpacked into encrypted `tmpfs` or block devices (using `dm-crypt`) managed within the guest [tests/integration/kubernetes/k8s-sealed-secret.bats]().

### Initdata
`initdata` is a mechanism to pass sensitive configuration to the guest agent at boot time in a way that is included in the TEE's initial measurement [src/libs/kata-types/src/initdata.rs]().
- It is often passed via a specialized VMM device or as a base64-encoded annotation `io.katacontainers.config.hypervisor.cc_init_data` [src/tools/genpolicy/src/yaml.rs:29]().
- The agent parses this data during early boot to initialize its security policy before any network or storage operations occur [src/agent/src/policy.rs]().

---

## Security Configuration Table

| Feature | Configuration Key / Annotation | Code Reference |
|---------|-------------------------------|----------------|
| **Agent Policy** | `io.katacontainers.config.agent.policy` | [src/agent/src/policy.rs]() |
| **KBS Address** | `agent.aa_kbc_params` (Kernel Param) | [tests/integration/kubernetes/k8s-confidential-attestation.bats:62]() |
| **Init Data** | `io.katacontainers.config.hypervisor.cc_init_data` | [src/tools/genpolicy/src/yaml.rs:29]() |
| **Guest Pull** | `io.containerd.cri.runtime-handler` | [tests/integration/kubernetes/k8s-guest-pull-image-authenticated.bats]() |
| **TEE Type** | `KATA_HYPERVISOR` (e.g., `qemu-snp`) | [tests/integration/kubernetes/confidential_common.sh:14]() |

*Sources: [src/tools/genpolicy/src/yaml.rs:29](), [tests/integration/kubernetes/confidential_common.sh:14-15](), [tests/integration/kubernetes/k8s-confidential-attestation.bats:54-63](), [src/libs/kata-types/src/initdata.rs](), [src/agent/src/policy.rs](), [tests/integration/kubernetes/k8s-guest-pull-image-authenticated.bats](), [tests/integration/kubernetes/k8s-guest-pull-image-signature.bats](), [tests/integration/kubernetes/k8s-guest-pull-image-encrypted.bats](), [tests/integration/kubernetes/k8s-sealed-secret.bats]()*

---

# Page: Shared Libraries and Protocols

# Shared Libraries and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/editorconfig-checker.yaml](.github/workflows/editorconfig-checker.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/agent/samples/configuration-all-endpoints.toml](src/agent/samples/configuration-all-endpoints.toml)
- [src/libs/README.md](src/libs/README.md)
- [src/libs/kata-sys-util/Cargo.toml](src/libs/kata-sys-util/Cargo.toml)
- [src/libs/kata-sys-util/README.md](src/libs/kata-sys-util/README.md)
- [src/libs/kata-sys-util/src/cpu.rs](src/libs/kata-sys-util/src/cpu.rs)
- [src/libs/kata-sys-util/src/fs.rs](src/libs/kata-sys-util/src/fs.rs)
- [src/libs/kata-sys-util/src/hooks.rs](src/libs/kata-sys-util/src/hooks.rs)
- [src/libs/kata-sys-util/src/lib.rs](src/libs/kata-sys-util/src/lib.rs)
- [src/libs/kata-sys-util/src/mount.rs](src/libs/kata-sys-util/src/mount.rs)
- [src/libs/kata-sys-util/src/numa.rs](src/libs/kata-sys-util/src/numa.rs)
- [src/libs/kata-sys-util/src/validate.rs](src/libs/kata-sys-util/src/validate.rs)
- [src/libs/kata-types/.gitignore](src/libs/kata-types/.gitignore)
- [src/libs/kata-types/Cargo.toml](src/libs/kata-types/Cargo.toml)
- [src/libs/kata-types/src/annotations/dockershim.rs](src/libs/kata-types/src/annotations/dockershim.rs)
- [src/libs/kata-types/src/annotations/mod.rs](src/libs/kata-types/src/annotations/mod.rs)
- [src/libs/kata-types/src/annotations/thirdparty.rs](src/libs/kata-types/src/annotations/thirdparty.rs)
- [src/libs/kata-types/src/config/agent.rs](src/libs/kata-types/src/config/agent.rs)
- [src/libs/kata-types/src/config/default.rs](src/libs/kata-types/src/config/default.rs)
- [src/libs/kata-types/src/config/drop_in.rs](src/libs/kata-types/src/config/drop_in.rs)
- [src/libs/kata-types/src/config/hypervisor/ch.rs](src/libs/kata-types/src/config/hypervisor/ch.rs)
- [src/libs/kata-types/src/config/hypervisor/dragonball.rs](src/libs/kata-types/src/config/hypervisor/dragonball.rs)
- [src/libs/kata-types/src/config/hypervisor/firecracker.rs](src/libs/kata-types/src/config/hypervisor/firecracker.rs)
- [src/libs/kata-types/src/config/hypervisor/mod.rs](src/libs/kata-types/src/config/hypervisor/mod.rs)
- [src/libs/kata-types/src/config/hypervisor/qemu.rs](src/libs/kata-types/src/config/hypervisor/qemu.rs)
- [src/libs/kata-types/src/config/mod.rs](src/libs/kata-types/src/config/mod.rs)
- [src/libs/kata-types/src/config/runtime.rs](src/libs/kata-types/src/config/runtime.rs)
- [src/libs/kata-types/src/config/runtime_vendor.rs](src/libs/kata-types/src/config/runtime_vendor.rs)
- [src/libs/kata-types/tests/test_config.rs](src/libs/kata-types/tests/test_config.rs)
- [src/libs/kata-types/tests/texture/configuration-anno-0.toml](src/libs/kata-types/tests/texture/configuration-anno-0.toml)
- [src/libs/kata-types/tests/texture/configuration-anno-1.toml](src/libs/kata-types/tests/texture/configuration-anno-1.toml)
- [src/libs/mem-agent/.gitignore](src/libs/mem-agent/.gitignore)
- [src/libs/mem-agent/Cargo.toml](src/libs/mem-agent/Cargo.toml)
- [src/libs/mem-agent/src/agent.rs](src/libs/mem-agent/src/agent.rs)
- [src/libs/mem-agent/src/cgroup.rs](src/libs/mem-agent/src/cgroup.rs)
- [src/libs/mem-agent/src/compact.rs](src/libs/mem-agent/src/compact.rs)
- [src/libs/mem-agent/src/lib.rs](src/libs/mem-agent/src/lib.rs)
- [src/libs/mem-agent/src/memcg.rs](src/libs/mem-agent/src/memcg.rs)
- [src/libs/mem-agent/src/mglru.rs](src/libs/mem-agent/src/mglru.rs)
- [src/libs/mem-agent/src/misc.rs](src/libs/mem-agent/src/misc.rs)
- [src/libs/mem-agent/src/proc.rs](src/libs/mem-agent/src/proc.rs)
- [src/libs/mem-agent/src/psi.rs](src/libs/mem-agent/src/psi.rs)
- [src/libs/mem-agent/src/timer.rs](src/libs/mem-agent/src/timer.rs)
- [src/libs/protocols/.gitignore](src/libs/protocols/.gitignore)
- [src/libs/protocols/Cargo.toml](src/libs/protocols/Cargo.toml)
- [src/libs/protocols/build.rs](src/libs/protocols/build.rs)
- [src/libs/protocols/protos/agent.proto](src/libs/protocols/protos/agent.proto)
- [src/libs/protocols/protos/confidential_data_hub.proto](src/libs/protocols/protos/confidential_data_hub.proto)
- [src/libs/protocols/protos/cri-api/api.proto](src/libs/protocols/protos/cri-api/api.proto)
- [src/libs/protocols/protos/csi.proto](src/libs/protocols/protos/csi.proto)
- [src/libs/protocols/protos/health.proto](src/libs/protocols/protos/health.proto)
- [src/libs/protocols/protos/oci.proto](src/libs/protocols/protos/oci.proto)
- [src/libs/protocols/protos/types.proto](src/libs/protocols/protos/types.proto)
- [src/libs/protocols/src/lib.rs](src/libs/protocols/src/lib.rs)
- [src/libs/protocols/src/serde_config.rs](src/libs/protocols/src/serde_config.rs)
- [src/libs/protocols/src/trans.rs](src/libs/protocols/src/trans.rs)
- [src/runtime-rs/crates/resource/src/cpu_mem/cpu.rs](src/runtime-rs/crates/resource/src/cpu_mem/cpu.rs)
- [src/runtime-rs/crates/resource/src/cpu_mem/initial_size.rs](src/runtime-rs/crates/resource/src/cpu_mem/initial_size.rs)
- [src/runtime-rs/tests/texture/configuration-qemu.toml](src/runtime-rs/tests/texture/configuration-qemu.toml)
- [src/runtime/virtcontainers/hypervisor_config_linux.go](src/runtime/virtcontainers/hypervisor_config_linux.go)
- [src/runtime/virtcontainers/pkg/agent/protocols/grpc/agent.pb.go](src/runtime/virtcontainers/pkg/agent/protocols/grpc/agent.pb.go)
- [src/runtime/virtcontainers/pkg/agent/protocols/grpc/csi.pb.go](src/runtime/virtcontainers/pkg/agent/protocols/grpc/csi.pb.go)
- [src/runtime/virtcontainers/pkg/agent/protocols/grpc/health.pb.go](src/runtime/virtcontainers/pkg/agent/protocols/grpc/health.pb.go)
- [src/runtime/virtcontainers/pkg/agent/protocols/grpc/oci.pb.go](src/runtime/virtcontainers/pkg/agent/protocols/grpc/oci.pb.go)
- [src/runtime/virtcontainers/pkg/agent/protocols/types.pb.go](src/runtime/virtcontainers/pkg/agent/protocols/types.pb.go)
- [src/runtime/virtcontainers/pkg/mock/mock.go](src/runtime/virtcontainers/pkg/mock/mock.go)
- [tests/static-checks.sh](tests/static-checks.sh)

</details>





This page documents the shared Rust library crates and protocol definitions that form the backbone of Kata Containers. These components ensure consistency in data types, system utilities, and communication interfaces across the runtime, agent, and various helper tools.

## Shared Rust Libraries

The `src/libs` directory contains several foundational crates used by both `runtime-rs` and the `kata-agent`.

### kata-types
The `kata-types` crate defines the core data structures and constants for Kata Containers. It serves as the single source of truth for configuration schemas and OCI-related type extensions.

*   **Configuration Management**: Implements the `TomlConfig` struct which represents the `configuration.toml` file [src/libs/kata-types/src/config/mod.rs:113-122](). It provides methods to load, adjust, and validate configurations [src/libs/kata-types/src/config/mod.rs:133-206]().
*   **Hypervisor Abstractions**: Defines specific configurations for supported VMMs including QEMU, Dragonball, and Cloud Hypervisor [src/libs/kata-types/src/config/hypervisor/mod.rs:37-68](). It also includes common hypervisor configuration traits like `ConfigPlugin` and `ConfigOps` [src/libs/kata-types/src/config/mod.rs:68-109]().
*   **Annotations**: Centralizes the keys for Kata-specific OCI annotations used to override configurations at runtime [src/libs/kata-types/src/annotations/mod.rs:35-101](). These annotations cover agent, hypervisor, and container resource settings.

Sources: [src/libs/kata-types/src/config/mod.rs:113-122](), [src/libs/kata-types/src/config/mod.rs:133-206](), [src/libs/kata-types/src/config/hypervisor/mod.rs:37-68](), [src/libs/kata-types/src/config/mod.rs:68-109](), [src/libs/kata-types/src/annotations/mod.rs:35-101]()

### kata-sys-util
This crate provides low-level system utilities, abstracting OS-specific operations to ensure safety and portability.

*   **Mount Management**: Helpers for handling mount points and filesystem operations, including bind mounts, remounts, and propagation types [src/libs/kata-sys-util/src/mount.rs:11-22](). It also provides functions to parse `/proc/mounts` [src/libs/kata-sys-util/src/mount.rs:134-161]().
*   **CPU Handling**: Utilities for CPU topology discovery and hotplugging [src/libs/kata-sys-util/src/cpu.rs]().
*   **PCI Management**: Tools for managing PCI devices and guest passthrough.

Sources: [src/libs/kata-sys-util/src/mount.rs:11-22](), [src/libs/kata-sys-util/src/mount.rs:134-161](), [src/libs/kata-sys-util/src/cpu.rs]()

### mem-agent
A specialized library for managing guest memory, particularly focused on memory reclamation and Multi-Gen LRU (MGLRU) optimizations.

*   **MGLRU Control**: Interfaces with the Linux kernel's MGLRU feature to optimize page eviction [src/libs/mem-agent/src/mglru.rs:6-15](). It manages `MGenLRU` instances for different NUMA nodes [src/libs/mem-agent/src/mglru.rs:17-20]().
*   **PSI Monitoring**: Monitors Pressure Stall Information (PSI) to trigger proactive memory compaction or reclamation [src/libs/mem-agent/src/psi.rs](). The `psi` module provides functions to read PSI data from `/proc/pressure` [src/libs/mem-agent/src/psi.rs:10-13]().
*   **Cgroup Integration**: Manages memory settings at the cgroup level within the guest [src/libs/mem-agent/src/memcg.rs:117-121](). It defines `CgroupOptionConfig` and `CgroupConfig` to manage cgroup-specific memory parameters [src/libs/mem-agent/src/memcg.rs:37-43](), [src/libs/mem-agent/src/memcg.rs:117-121]().

Sources: [src/libs/mem-agent/src/mglru.rs:6-15](), [src/libs/mem-agent/src/mglru.rs:17-20](), [src/libs/mem-agent/src/psi.rs](), [src/libs/mem-agent/src/psi.rs:10-13](), [src/libs/mem-agent/src/memcg.rs:117-121](), [src/libs/mem-agent/src/memcg.rs:37-43]()

### Data Flow: Configuration Loading
The following diagram illustrates how `kata-types` processes configuration from disk to an in-memory object.

**Diagram: Configuration Entity Mapping**
```mermaid
graph TD
    subgraph "Disk Space"
        CONF_FILE["/etc/kata-containers/runtime-rs/configuration.toml"]
        DROP_IN["/etc/kata-containers/runtime-rs/configuration.d/*.toml"]
    end

    subgraph "Code Entity Space (kata-types)"
        LOAD_FN["TomlConfig::load_from_file()"]
        LOAD_RAW_FN["TomlConfig::load_raw_from_file()"]
        DROP_IN_LOAD["drop_in::load()"]
        RAW_STRUCT["TomlConfig struct"]
        ADJUST_FN["TomlConfig::adjust_config()"]
        VALIDATE_FN["TomlConfig::validate()"]
    end

    CONF_FILE --> LOAD_RAW_FN
    DROP_IN --> DROP_IN_LOAD
    LOAD_RAW_FN --> DROP_IN_LOAD
    DROP_IN_LOAD --> RAW_STRUCT
    RAW_STRUCT --> ADJUST_FN
    ADJUST_FN --> VALIDATE_FN
```
Sources: [src/libs/kata-types/src/config/mod.rs:126-168](), [src/libs/kata-types/src/config/mod.rs:191-206](), [src/libs/kata-types/src/config/drop_in.rs]()

---

## Protocols and RPC Definitions

Kata Containers uses gRPC and ttrpc (a memory-efficient GRPC subset) for communication between the host-side runtime and the guest-side agent.

### Protocol Definitions
The `src/libs/protocols` crate contains the `.proto` definitions and the generated Rust code used by all components.

*   **agent.proto**: Defines the primary `AgentService` including methods like `CreateSandbox`, `CreateContainer`, and `ExecProcess` [src/libs/protocols/protos/agent.proto](). This file also defines request and response messages for these operations, such as `CreateContainerRequest` [src/runtime/virtcontainers/pkg/agent/protocols/grpc/agent.pb.go:32-59]().
*   **oci.proto**: Defines the OCI-compatible structures passed over the wire, mirroring the OCI runtime specification [src/libs/protocols/protos/oci.proto]().
*   **types.proto**: Common types used across different services, such as `Device`, `Storage`, and `StringUser` [src/libs/protocols/protos/types.proto]().
*   **confidential_data_hub.proto**: Defines services and messages for confidential data handling, relevant for confidential containers [src/libs/protocols/protos/confidential_data_hub.proto]().

Sources: [src/libs/protocols/protos/agent.proto](), [src/runtime/virtcontainers/pkg/agent/protocols/grpc/agent.pb.go:32-59](), [src/libs/protocols/protos/oci.proto](), [src/libs/protocols/protos/types.proto](), [src/libs/protocols/protos/confidential_data_hub.proto]()

### Interaction Model
The runtime acts as a client to the agent's RPC server. The communication usually happens over a AF_VSOCK or AF_UNIX socket. The `protocols` crate provides the necessary serialization/deserialization logic.

**Diagram: Protocol Interaction (Runtime to Agent)**
```mermaid
sequenceDiagram
    participant R as Runtime (Client)
    participant P as protocols crate
    participant A as Kata Agent (Server)

    Note over R, A: Connection via ttrpc over VSOCK
    R->>P: Construct "CreateContainerRequest" (Rust struct)
    P->>P: Serialize via "protobuf" (e.g., `CreateContainerRequest::encode()`)
    R->>A: Send RPC call (ttrpc::Client::call())
    A->>P: Deserialize via "protobuf" (e.g., `CreateContainerRequest::decode()`)
    A->>A: Execute "agent.create_container()" (Agent service handler)
    A->>R: Return "Empty" Response (ttrpc::Response)
```
Sources: [src/libs/protocols/src/lib.rs](), [src/libs/protocols/protos/agent.proto](), [Cargo.lock:59](), [src/libs/protocols/src/trans.rs]()

---

## Summary Table of Shared Crates

| Crate Name | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `kata-types` | Core types, TOML config, and OCI annotations | `serde`, `toml`, `oci-spec`, `regex`, `anyhow` [src/libs/kata-types/Cargo.toml:13-33]() |
| `kata-sys-util` | Safe wrappers for `mount`, `fs`, `cpu`, and `pci` | `nix`, `libc`, `anyhow`, `serde` [src/libs/kata-sys-util/Cargo.toml:14-28]() |
| `protocols` | gRPC/ttrpc definitions for Agent/Runtime communication | `protobuf`, `ttrpc`, `async-trait` [src/libs/protocols/Cargo.toml:13-20]() |
| `logging` | Standardized logging macros and structured output | `slog`, `slog-scope`, `slog-term` |
| `mem-agent` | Guest memory optimization and PSI monitoring | `tokio`, `nix`, `chrono`, `anyhow` [src/libs/mem-agent/Cargo.toml:13-20]() |

Sources: [src/libs/kata-types/Cargo.toml:13-33](), [src/libs/kata-sys-util/Cargo.toml:14-28](), [src/libs/protocols/Cargo.toml:13-20](), [Cargo.toml:138](), [src/libs/mem-agent/Cargo.toml:13-20]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [src/agent/Makefile](src/agent/Makefile)
- [src/dragonball/Makefile](src/dragonball/Makefile)
- [src/libs/Makefile](src/libs/Makefile)
- [src/tools/agent-ctl/Makefile](src/tools/agent-ctl/Makefile)
- [src/tools/kata-ctl/.gitignore](src/tools/kata-ctl/.gitignore)
- [src/tools/kata-ctl/Makefile](src/tools/kata-ctl/Makefile)
- [src/tools/kata-ctl/README.md](src/tools/kata-ctl/README.md)
- [src/tools/kata-ctl/src/ops/version.rs.in](src/tools/kata-ctl/src/ops/version.rs.in)
- [src/tools/trace-forwarder/Makefile](src/tools/trace-forwarder/Makefile)
- [tools/osbuilder/.gitignore](tools/osbuilder/.gitignore)
- [tools/osbuilder/Makefile](tools/osbuilder/Makefile)
- [tools/osbuilder/dracut/add_libs.sh](tools/osbuilder/dracut/add_libs.sh)
- [tools/packaging/.gitignore](tools/packaging/.gitignore)
- [tools/packaging/guest-image/build_image.sh](tools/packaging/guest-image/build_image.sh)
- [tools/packaging/kata-deploy/local-build/Makefile](tools/packaging/kata-deploy/local-build/Makefile)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh)
- [tools/packaging/kernel/build-kernel.sh](tools/packaging/kernel/build-kernel.sh)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in)
- [tools/packaging/kernel/kata_config_version](tools/packaging/kernel/kata_config_version)
- [tools/packaging/kernel/patches/5.16.x/no_patches.txt](tools/packaging/kernel/patches/5.16.x/no_patches.txt)
- [tools/packaging/static-build/kernel/Dockerfile](tools/packaging/static-build/kernel/Dockerfile)
- [tools/packaging/static-build/kernel/build.sh](tools/packaging/static-build/kernel/build.sh)
- [tools/packaging/static-build/kernel/install_yq.sh](tools/packaging/static-build/kernel/install_yq.sh)
- [tools/packaging/static-build/shim-v2/build.sh](tools/packaging/static-build/shim-v2/build.sh)
- [utils.mk](utils.mk)
- [versions.yaml](versions.yaml)

</details>



The Kata Containers build system is responsible for building, packaging, and distributing all components required for Kata Containers to run. This includes the kernel, hypervisors, agent, shim, rootfs images, and supporting utilities. The build system is designed to create reproducible builds across different architectures and environments.

For information about the components being built, see [Architecture](#2) and the related component pages.

## Overview of the Build System Architecture

The Kata Containers build system uses a combination of shell scripts, Makefiles, Docker containers, and configuration files to build components consistently across different environments. 

```mermaid
flowchart TD
    subgraph "Build Configuration"
        VersionsYAML["versions.yaml<br>(Component Versions)"]
    end
    
    subgraph "Main Build Infrastructure"
        MainMakefile["Makefile<br>(Top-level build control)"]
        KataDeployMakefile["tools/packaging/kata-deploy/local-build/Makefile<br>(Build targets)"]
        BinariesScript["kata-deploy-binaries.sh<br>(Main build orchestrator)"]
        
        MainMakefile --> KataDeployMakefile
        KataDeployMakefile --> BinariesScript
    end
    
    subgraph "Component Builders"
        BuildContainers["Docker Build Containers<br>(Isolated build environments)"]
        ComponentScripts["Component-specific build scripts<br>(kernel, agent, qemu, etc.)"]
        
        BinariesScript --> BuildContainers
        BuildContainers --> ComponentScripts
    end
    
    subgraph "Build Artifacts"
        StaticBinaries["Static Binaries<br>(executable components)"]
        GuestImages["Guest Images<br>(rootfs and initrd)"]
        
        ComponentScripts --> StaticBinaries
        ComponentScripts --> GuestImages
    end
    
    VersionsYAML --> BinariesScript
    VersionsYAML --> ComponentScripts
```

Sources: [Makefile:1-38](), [tools/packaging/kata-deploy/local-build/Makefile:1-223](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:1-140](), [versions.yaml:1-215]()

## Version Configuration

At the heart of the build system is the `versions.yaml` file, which defines all component versions, URLs, and dependencies. This single file ensures consistency across all builds and deployments, allowing the project to specify exact versions of all components in one place.

### Version File Structure

The `versions.yaml` is organized into several key sections:

```mermaid
flowchart TD
    VersionsYAML["versions.yaml"] 
    
    subgraph "Section Categories"
        Assets["assets<br>(core components)"]
        Externals["externals<br>(third-party projects)"]
        Languages["languages<br>(programming languages)"]
    end
    
    subgraph "Example Asset Types"
        Hypervisors["hypervisor<br>(qemu, cloud_hypervisor, etc.)"]
        Images["image<br>(guest OS images)"]
        Initrds["initrd<br>(initial ramdisks)"]
        Kernels["kernel<br>(various configurations)"]
    end
    
    VersionsYAML --> Assets
    VersionsYAML --> Externals
    VersionsYAML --> Languages
    
    Assets --> Hypervisors
    Assets --> Images
    Assets --> Initrds
    Assets --> Kernels
```

Sources: [versions.yaml:67-215]()

Example entry from the `versions.yaml` file for the QEMU hypervisor:

```yaml
hypervisor:
  qemu:
    description: "VMM that uses KVM"
    url: "https://github.com/qemu/qemu"
    version: "v11.0.1"
```

Sources: [versions.yaml:83-86]()

The version file is used by all build scripts to determine which versions of components to build, where to fetch them from, and how to validate them.

## Build System Components

### Component Building

The build system handles a wide array of individual components. Each component typically has a dedicated build script located in `tools/packaging/static-build/`. The `kata-deploy-binaries.sh` script acts as the primary orchestrator, defining variables for each builder script such as `agent_builder`, `qemu_builder`, and `kernel_builder`. For example, the `kernel_builder` variable points to `tools/packaging/static-build/kernel/build.sh` [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:36](), which in turn calls `tools/packaging/kernel/build-kernel.sh` [tools/packaging/static-build/kernel/build.sh:20]().

For details, see [Component Building](#3.1).

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:25-46](), [tools/packaging/static-build/kernel/build.sh:20]()

### OS Image Creation

Kata Containers requires specialized guest OS images (rootfs or initrd) for running containers. The `osbuilder` tooling is used to generate these images across multiple Linux distributions (Ubuntu, Mariner) and specialized variants like NVIDIA GPU or confidential guest images. The `build_image.sh` script [tools/packaging/guest-image/build_image.sh:1-222]() orchestrates the image creation process, leveraging the `osbuilder` Makefile [tools/osbuilder/Makefile]() to build different image types and variants.

For details, see [OS Image Creation](#3.2).

Sources: [versions.yaml:108-197](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:44-46](), [tools/packaging/guest-image/build_image.sh:1-222]()

### Versioning and Release Process

The release process is automated via GitHub Actions and orchestrated by release scripts. It relies on the `VERSION` file for the global project version and `versions.yaml` for component-specific pinning. The process includes building multi-arch static tarballs and publishing `kata-deploy` container images.

For details, see [Versioning and Release Process](#3.3).

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:26-27](), [versions.yaml:1-11]()

## Build Process

The build process follows these general steps:

1.  Determine the component version from `versions.yaml`.
2.  Check if a cached build exists (optimization).
3.  Create or use a Docker build container with the necessary dependencies. This is handled by `kata-deploy-binaries-in-docker.sh` [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh:1-153]().
4.  Execute the component-specific build script.
5.  Create a tarball of the component.
6.  Store build artifacts.

### CI/CD Integration

The build system is heavily integrated with GitHub Actions. Workflows like `build-kata-static-tarball-amd64.yaml` define matrices for assets including `agent`, `kernel`, `qemu`, and `virtiofsd`, ensuring that every pull request and release is validated across architectures. The `tools/packaging/kata-deploy/local-build/Makefile` [tools/packaging/kata-deploy/local-build/Makefile:14-90]() defines the `BASE_TARBALLS` and `BASE_SERIAL_TARBALLS` variables, which list the components to be built for each architecture (e.g., `x86_64`, `aarch64`, `s390x`, `ppc64le`).

```mermaid
flowchart TD
    subgraph "CI Workflow [.github/workflows/]"
        AMD64["build-kata-static-tarball-amd64.yaml"]
        ARM64["build-kata-static-tarball-arm64.yaml"]
        S390X["build-kata-static-tarball-s390x.yaml"]
        PPC64LE["build-kata-static-tarball-ppc64le.yaml"]
    end
    
    subgraph "Build Matrix (Makefile targets)"
        AgentTarball["agent-tarball"]
        KernelTarball["kernel-tarball"]
        QemuTarball["qemu-tarball"]
VirtiofsdTarball["virtiofsd-tarball"]
ShimV2GoTarball["shim-v2-go-tarball"]
RootfsImageTarball["rootfs-image-tarball"]
    end
    
    AMD64 --> AgentTarball
    AMD64 --> KernelTarball
    ARM64 --> QemuTarball
    S390X --> VirtiofsdTarball
    PPC64LE --> ShimV2GoTarball
    AMD64 --> RootfsImageTarball
```

Sources: [tools/packaging/kata-deploy/local-build/Makefile:14-90](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh:1-153]()

## Build Artifacts

The build system produces several types of artifacts:

1.  **Component Tarballs**: Individual tarballs for each component (e.g., `kata-static-agent.tar.zst`). These are generated by the `kata-deploy-binaries.sh` script [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:204-234]() and stored in the `destdir` [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:73]().
2.  **Static Tarball**: A combined tarball with all components needed for deployment, named `kata-static.tar.zst` or `kata-go-static.tar.zst` [tools/packaging/kata-deploy/local-build/Makefile:197-209]().
3.  **OCI Images**: Container images used by `kata-deploy` to install the runtime on Kubernetes nodes.

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:73-74](), [tools/packaging/kata-deploy/local-build/Makefile:197-209]()

## Customizing Builds

The build system supports customization through environment variables:

| Environment Variable | Purpose | Default/Example |
| :--- | :--- | :--- |
| `ARCH` | Target architecture | `uname -m` |
| `CONFIDENTIAL_GUEST` | Enable confidential guest support | `no` |
| `KERNEL_DEBUG_ENABLED` | Enable kernel debug symbols | `no` |
| `PUSH_TO_REGISTRY` | Push artifacts to a registry | `no` |
| `RUNTIME_CHOICE` | Select runtime to build (Go, Rust, or both) | `both` |
| `USE_DEVMAPPER` | Enable dm-verity (devicemapper) support | `no` |
| `AGENT_POLICY` | Enable agent policy feature | `yes` |
| `INIT_DATA` | Enable init data feature for agent | `yes` |

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:48-70](), [src/agent/Makefile:29-59]()

---

# Page: Component Building

# Component Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push-oras-tarball-cache.yaml](.github/workflows/push-oras-tarball-cache.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [rust-toolchain.toml](rust-toolchain.toml)
- [src/agent/Makefile](src/agent/Makefile)
- [src/agent/src/initdata.rs](src/agent/src/initdata.rs)
- [src/agent/testdata/initdata.img](src/agent/testdata/initdata.img)
- [src/dragonball/Makefile](src/dragonball/Makefile)
- [src/libs/Makefile](src/libs/Makefile)
- [src/libs/kata-types/src/initdata.rs](src/libs/kata-types/src/initdata.rs)
- [src/libs/protocols/hack/update-generated-proto.sh](src/libs/protocols/hack/update-generated-proto.sh)
- [src/tools/agent-ctl/Makefile](src/tools/agent-ctl/Makefile)
- [src/tools/kata-ctl/.gitignore](src/tools/kata-ctl/.gitignore)
- [src/tools/kata-ctl/Makefile](src/tools/kata-ctl/Makefile)
- [src/tools/kata-ctl/README.md](src/tools/kata-ctl/README.md)
- [src/tools/kata-ctl/src/ops/version.rs.in](src/tools/kata-ctl/src/ops/version.rs.in)
- [src/tools/trace-forwarder/Makefile](src/tools/trace-forwarder/Makefile)
- [tools/osbuilder/.gitignore](tools/osbuilder/.gitignore)
- [tools/osbuilder/Makefile](tools/osbuilder/Makefile)
- [tools/osbuilder/dracut/add_libs.sh](tools/osbuilder/dracut/add_libs.sh)
- [tools/packaging/.gitignore](tools/packaging/.gitignore)
- [tools/packaging/guest-image/build_image.sh](tools/packaging/guest-image/build_image.sh)
- [tools/packaging/kata-deploy/Dockerfile.components](tools/packaging/kata-deploy/Dockerfile.components)
- [tools/packaging/kata-deploy/local-build/Makefile](tools/packaging/kata-deploy/local-build/Makefile)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-build-components-tarballs.sh](tools/packaging/kata-deploy/local-build/kata-deploy-build-components-tarballs.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-copy-libseccomp-installer.sh](tools/packaging/kata-deploy/local-build/kata-deploy-copy-libseccomp-installer.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-copy-yq-installer.sh](tools/packaging/kata-deploy/local-build/kata-deploy-copy-yq-installer.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-merge-builds.sh](tools/packaging/kata-deploy/local-build/kata-deploy-merge-builds.sh)
- [tools/packaging/kernel/build-kernel.sh](tools/packaging/kernel/build-kernel.sh)
- [tools/packaging/kernel/configs/fragments/arm64/base.conf](tools/packaging/kernel/configs/fragments/arm64/base.conf)
- [tools/packaging/kernel/configs/fragments/arm64/crypto.conf](tools/packaging/kernel/configs/fragments/arm64/crypto.conf)
- [tools/packaging/kernel/configs/fragments/arm64/network.conf](tools/packaging/kernel/configs/fragments/arm64/network.conf)
- [tools/packaging/kernel/configs/fragments/build-type/arm-experimental/no.conf](tools/packaging/kernel/configs/fragments/build-type/arm-experimental/no.conf)
- [tools/packaging/kernel/configs/fragments/common/base.conf](tools/packaging/kernel/configs/fragments/common/base.conf)
- [tools/packaging/kernel/configs/fragments/common/cgroup.conf](tools/packaging/kernel/configs/fragments/common/cgroup.conf)
- [tools/packaging/kernel/configs/fragments/common/crypto.conf](tools/packaging/kernel/configs/fragments/common/crypto.conf)
- [tools/packaging/kernel/configs/fragments/common/fs.conf](tools/packaging/kernel/configs/fragments/common/fs.conf)
- [tools/packaging/kernel/configs/fragments/common/lsm.conf](tools/packaging/kernel/configs/fragments/common/lsm.conf)
- [tools/packaging/kernel/configs/fragments/common/netfilter.conf](tools/packaging/kernel/configs/fragments/common/netfilter.conf)
- [tools/packaging/kernel/configs/fragments/common/network.conf](tools/packaging/kernel/configs/fragments/common/network.conf)
- [tools/packaging/kernel/configs/fragments/common/signing/module_signing.conf](tools/packaging/kernel/configs/fragments/common/signing/module_signing.conf)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in)
- [tools/packaging/kernel/configs/fragments/s390/base.conf](tools/packaging/kernel/configs/fragments/s390/base.conf)
- [tools/packaging/kernel/configs/fragments/s390/console.conf](tools/packaging/kernel/configs/fragments/s390/console.conf)
- [tools/packaging/kernel/configs/fragments/s390/crypto.conf](tools/packaging/kernel/configs/fragments/s390/crypto.conf)
- [tools/packaging/kernel/configs/fragments/s390/vfio-ap.conf](tools/packaging/kernel/configs/fragments/s390/vfio-ap.conf)
- [tools/packaging/kernel/configs/fragments/whitelist.conf](tools/packaging/kernel/configs/fragments/whitelist.conf)
- [tools/packaging/kernel/configs/fragments/x86_64/acpi.conf](tools/packaging/kernel/configs/fragments/x86_64/acpi.conf)
- [tools/packaging/kernel/configs/fragments/x86_64/base.conf](tools/packaging/kernel/configs/fragments/x86_64/base.conf)
- [tools/packaging/kernel/configs/fragments/x86_64/crypto.conf](tools/packaging/kernel/configs/fragments/x86_64/crypto.conf)
- [tools/packaging/kernel/configs/fragments/x86_64/mmu.conf](tools/packaging/kernel/configs/fragments/x86_64/mmu.conf)
- [tools/packaging/kernel/configs/fragments/x86_64/network.conf](tools/packaging/kernel/configs/fragments/x86_64/network.conf)
- [tools/packaging/kernel/kata_config_version](tools/packaging/kernel/kata_config_version)
- [tools/packaging/kernel/patches/5.16.x/no_patches.txt](tools/packaging/kernel/patches/5.16.x/no_patches.txt)
- [tools/packaging/kernel/patches/6.12.x/no_patches.txt](tools/packaging/kernel/patches/6.12.x/no_patches.txt)
- [tools/packaging/qemu/patches/10.1.x/no_patches.txt](tools/packaging/qemu/patches/10.1.x/no_patches.txt)
- [tools/packaging/qemu/patches/9.1.x/no_patches.txt](tools/packaging/qemu/patches/9.1.x/no_patches.txt)
- [tools/packaging/qemu/patches/tag_patches/gpu-snp-20250211/0001-git-modules-fix-u-boot-mirrors-change.patch](tools/packaging/qemu/patches/tag_patches/gpu-snp-20250211/0001-git-modules-fix-u-boot-mirrors-change.patch)
- [tools/packaging/qemu/patches/tag_patches/gpu-tdx-20250211/0001-git-modules-fix-u-boot-mirrors-change.patch](tools/packaging/qemu/patches/tag_patches/gpu-tdx-20250211/0001-git-modules-fix-u-boot-mirrors-change.patch)
- [tools/packaging/qemu/patches/tag_patches/v10.1.0/0001-git-modules-fix-u-boot-mirrors-change.patch](tools/packaging/qemu/patches/tag_patches/v10.1.0/0001-git-modules-fix-u-boot-mirrors-change.patch)
- [tools/packaging/qemu/patches/tag_patches/v10.1.1/no_patches.txt](tools/packaging/qemu/patches/tag_patches/v10.1.1/no_patches.txt)
- [tools/packaging/qemu/patches/tag_patches/v9.1.2/no_patches.txt](tools/packaging/qemu/patches/tag_patches/v9.1.2/no_patches.txt)
- [tools/packaging/scripts/apply_patches.sh](tools/packaging/scripts/apply_patches.sh)
- [tools/packaging/scripts/configure-hypervisor.sh](tools/packaging/scripts/configure-hypervisor.sh)
- [tools/packaging/scripts/download-with-oras-cache.sh](tools/packaging/scripts/download-with-oras-cache.sh)
- [tools/packaging/scripts/gen_versions_txt.sh](tools/packaging/scripts/gen_versions_txt.sh)
- [tools/packaging/scripts/lib.sh](tools/packaging/scripts/lib.sh)
- [tools/packaging/scripts/patch_qemu.sh](tools/packaging/scripts/patch_qemu.sh)
- [tools/packaging/scripts/populate-oras-tarball-cache.sh](tools/packaging/scripts/populate-oras-tarball-cache.sh)
- [tools/packaging/static-build/agent/Dockerfile](tools/packaging/static-build/agent/Dockerfile)
- [tools/packaging/static-build/agent/build-static-agent.sh](tools/packaging/static-build/agent/build-static-agent.sh)
- [tools/packaging/static-build/agent/build.sh](tools/packaging/static-build/agent/build.sh)
- [tools/packaging/static-build/busybox/Dockerfile](tools/packaging/static-build/busybox/Dockerfile)
- [tools/packaging/static-build/busybox/build-static-busybox.sh](tools/packaging/static-build/busybox/build-static-busybox.sh)
- [tools/packaging/static-build/busybox/build.sh](tools/packaging/static-build/busybox/build.sh)
- [tools/packaging/static-build/busybox/busybox.nvidia.fragment](tools/packaging/static-build/busybox/busybox.nvidia.fragment)
- [tools/packaging/static-build/cloud-hypervisor/build-static-clh.sh](tools/packaging/static-build/cloud-hypervisor/build-static-clh.sh)
- [tools/packaging/static-build/firecracker/build-static-firecracker.sh](tools/packaging/static-build/firecracker/build-static-firecracker.sh)
- [tools/packaging/static-build/kernel/Dockerfile](tools/packaging/static-build/kernel/Dockerfile)
- [tools/packaging/static-build/kernel/build.sh](tools/packaging/static-build/kernel/build.sh)
- [tools/packaging/static-build/kernel/install_yq.sh](tools/packaging/static-build/kernel/install_yq.sh)
- [tools/packaging/static-build/ovmf/Dockerfile](tools/packaging/static-build/ovmf/Dockerfile)
- [tools/packaging/static-build/ovmf/build-ovmf.sh](tools/packaging/static-build/ovmf/build-ovmf.sh)
- [tools/packaging/static-build/ovmf/build.sh](tools/packaging/static-build/ovmf/build.sh)
- [tools/packaging/static-build/pause-image/Dockerfile](tools/packaging/static-build/pause-image/Dockerfile)
- [tools/packaging/static-build/pause-image/build-static-pause-image.sh](tools/packaging/static-build/pause-image/build-static-pause-image.sh)
- [tools/packaging/static-build/pause-image/build.sh](tools/packaging/static-build/pause-image/build.sh)
- [tools/packaging/static-build/qemu/Dockerfile](tools/packaging/static-build/qemu/Dockerfile)
- [tools/packaging/static-build/qemu/build-base-qemu.sh](tools/packaging/static-build/qemu/build-base-qemu.sh)
- [tools/packaging/static-build/qemu/build-qemu.sh](tools/packaging/static-build/qemu/build-qemu.sh)
- [tools/packaging/static-build/qemu/build-static-qemu.sh](tools/packaging/static-build/qemu/build-static-qemu.sh)
- [tools/packaging/static-build/scripts/qemu-build-post.sh](tools/packaging/static-build/scripts/qemu-build-post.sh)
- [tools/packaging/static-build/shim-v2/Dockerfile](tools/packaging/static-build/shim-v2/Dockerfile)
- [tools/packaging/static-build/shim-v2/build.sh](tools/packaging/static-build/shim-v2/build.sh)
- [tools/packaging/static-build/tools/Dockerfile](tools/packaging/static-build/tools/Dockerfile)
- [tools/packaging/static-build/tools/build-static-tools.sh](tools/packaging/static-build/tools/build-static-tools.sh)
- [tools/packaging/static-build/tools/build.sh](tools/packaging/static-build/tools/build.sh)
- [tools/packaging/static-build/virtiofsd/build-static-virtiofsd.sh](tools/packaging/static-build/virtiofsd/build-static-virtiofsd.sh)
- [tools/packaging/static-build/virtiofsd/build.sh](tools/packaging/static-build/virtiofsd/build.sh)
- [tools/packaging/static-build/virtiofsd/gnu/Dockerfile](tools/packaging/static-build/virtiofsd/gnu/Dockerfile)
- [tools/packaging/static-build/virtiofsd/musl/Dockerfile](tools/packaging/static-build/virtiofsd/musl/Dockerfile)
- [utils.mk](utils.mk)
- [versions.yaml](versions.yaml)

</details>



This document describes how individual components in Kata Containers (kernel, agent, hypervisors, etc.) are built and configured. It explains the build system architecture, the role of version management, and the process for building each component. For information about OS image creation, see [OS Image Creation](3.2).

## Build System Architecture

The Kata Containers build system provides a flexible framework for building both individual components and complete deployable packages. The system relies on a central version management file (`versions.yaml`) and a collection of specialized build scripts for each component.

### Build Orchestration Flow

The orchestration logic is primarily contained within the `kata-deploy-binaries.sh` script, which acts as a coordinator for specialized builders.

Title: Build System Data Flow
```mermaid
flowchart TD
    subgraph "Version Management"
        version["versions.yaml<br>(Component Versions)"]
    end
    
    subgraph "Build Orchestration"
        deploy["kata-deploy-binaries.sh<br>(Build Coordinator)"]
        make["local-build/Makefile<br>(Build Rules)"]
        
        version --> deploy
        make --> deploy
    end
    
    subgraph "Component Builders"
        kernel["build.sh (kernel)"]
        qemu["build-static-qemu.sh"]
        clh["build-static-clh.sh"]
        fc["build-static-firecracker.sh"]
        agent["build.sh (agent)"]
        virtiofsd["build.sh (virtiofsd)"]
        shim["build.sh (shim-v2)"]
        ovmf["build.sh (ovmf)"]
        rootfs["build_image.sh"]
        coco_guest_components["build.sh (coco-guest-components)"]
    end
    
    deploy --> kernel
    deploy --> qemu
    deploy --> clh
    deploy --> fc
    deploy --> agent
    deploy --> virtiofsd
    deploy --> shim
    deploy --> ovmf
    deploy --> rootfs
    deploy --> coco_guest_components
    
    subgraph "Build Artifacts"
        kerneltar["kernel tarball"]
        qemutar["qemu tarball"]
        clhtar["cloud-hypervisor tarball"]
        fctar["firecracker tarball"]
        agenttar["agent tarball"]
        virtiotar["virtiofsd tarball"]
        shimtar["shim-v2 tarball"]
        ovmftar["ovmf tarball"]
        rootfstar["rootfs tarball"]
        cocotar["coco-guest-components tarball"]
    end
    
    kernel --> kerneltar
    qemu --> qemutar
    clh --> clhtar
    fc --> fctar
    agent --> agenttar
    virtiofsd --> virtiotar
    shim --> shimtar
    ovmf --> ovmftar
    rootfs --> rootfstar
    coco_guest_components --> cocotar
    
    subgraph "Final Packaging"
        finalpkg["kata-static.tar.zst"]
    end
    
    kerneltar --> finalpkg
    qemutar --> finalpkg
    clhtar --> finalpkg
    fctar --> finalpkg
    agenttar --> finalpkg
    virtiotar --> finalpkg
    shimtar --> finalpkg
    ovmftar --> finalpkg
    rootfstar --> finalpkg
    cocotar --> finalpkg
```

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:25-43](), [tools/packaging/kata-deploy/local-build/Makefile:21-66](), [tools/packaging/kata-deploy/local-build/Makefile:170-172]()

## Version Management

Kata Containers uses a single YAML file (`versions.yaml`) to specify the versions of all components. This centralized approach ensures compatibility between components and simplifies version updates.

Title: Versions Schema Mapping
```mermaid
classDiagram
    class VersionsYAML {
        +assets
        +externals
        +languages
    }
    
    class Assets {
        +hypervisor
        +image
        +initrd
        +kernel
        +kernel-dragonball-experimental
    }
    
    class HypervisorAssets {
        +cloud_hypervisor
        +firecracker
        +qemu
        +qemu-snp-experimental
        +qemu-tdx-experimental
        +stratovirt
        +openvmm
    }
    
    class Externals {
        +nvrc
        +nvidia
        +virtiofsd
    }

    VersionsYAML --> Assets
    VersionsYAML --> Externals
    Assets --> HypervisorAssets
```

The `versions.yaml` file defines:
1.  **Hypervisor versions**: e.g., Cloud Hypervisor `v51.1` [versions.yaml:76](), QEMU `v11.0.1` [versions.yaml:93](), Firecracker `v1.12.1` [versions.yaml:88](), StratoVirt `v2.3.0` [versions.yaml:108](), OpenVMM `d8c1f25a35d85d7cd2ea762a2a7b2e7328a6fc9d` [versions.yaml:81](). Experimental QEMU versions for SNP and TDX are also specified [versions.yaml:96-103]().
2.  **Kernel version**: e.g., `v6.18.35` [versions.yaml:208](). An experimental Dragonball kernel is also listed [versions.yaml:214]().
3.  **Guest OS versions**: Ubuntu Noble (24.04 LTS) for various architectures and configurations (confidential, NVIDIA GPU) [versions.yaml:115-201](). CBL-Mariner is also supported for x86_64 [versions.yaml:149-151]().
4.  **External dependencies**: e.g., `nvrc` `v0.1.5` [versions.yaml:223](), `virtiofsd` `v1.8.0` [versions.yaml:239]().

Sources: [versions.yaml:67-242]()

## Building Components

### Common Build Process

Most components follow a similar build pattern:
1.  Determine component version from `versions.yaml` [tools/packaging/scripts/lib.sh:31-39]().
2.  Build the component using its specific build script, often within a Docker container to ensure toolchain consistency (e.g., `tools/packaging/static-build/qemu/Dockerfile`). The `kata-deploy-binaries-in-docker.sh` script orchestrates running these builders inside a Docker container [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh:97-146]().
3.  Package the built component as a `.tar.zst` tarball [tools/packaging/scripts/lib.sh:58-60]().

The build process is typically triggered via `make`:
-   **Individual**: `make qemu-tarball` [tools/packaging/kata-deploy/local-build/Makefile:28]()
-   **Complete**: `make kata-tarball` [tools/packaging/kata-deploy/local-build/Makefile:198]()

Sources: [tools/packaging/kata-deploy/local-build/Makefile:173-174](), [tools/packaging/static-build/qemu/Dockerfile:1-59](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh:97-146]()

### Kernel Component

The kernel is built using `tools/packaging/kernel/build-kernel.sh` [tools/packaging/static-build/kernel/build.sh:1-2](). It supports multiple flavors including debug, experimental, and vendor-specific (NVIDIA). The `kata_config_version` file [tools/packaging/kernel/kata_config_version:1]() specifies the Kata Containers specific kernel configuration version.

Title: Kernel Build Logic (build-kernel.sh)
```mermaid
flowchart TD
    start["build-kernel.sh"] --> get_version["get_kernel() / get_git_kernel()"]
    get_version --> apply_patches["Apply Kata Patches"]
    apply_patches --> config["get_kernel_frag_path()"]
    config --> build["make bzImage/Image"]
    build --> install["install_kernel()"]
    
    subgraph "Logic Entities"
        patches["tools/packaging/kernel/patches/"]
        configs["tools/packaging/kernel/configs/fragments/"]
        whitelist["tools/packaging/kernel/configs/fragments/whitelist.conf"]
    end
    
    apply_patches -.-> patches
    config -.-> configs
    config -.-> whitelist
```

The kernel build script provides several critical flags:
-   `-a <arch>`: Target architecture [tools/packaging/kernel/build-kernel.sh:97]().
-   `-g <vendor>`: GPU vendor support (e.g., `nvidia`) [tools/packaging/kernel/build-kernel.sh:105]().
-   `-x`: Enable confidential guest protection [tools/packaging/kernel/build-kernel.sh:116]().
-   `-m`: Enable measured rootfs [tools/packaging/kernel/build-kernel.sh:107]().
-   `-r <ref>`: Enable git mode to download kernel using a specific reference [tools/packaging/kernel/build-kernel.sh:109]().

Sources: [tools/packaging/kernel/build-kernel.sh:1-120](), [tools/packaging/kernel/kata_config_version:1](), [tools/packaging/kernel/build-kernel.sh:133-151](), [tools/packaging/kernel/build-kernel.sh:153-217](), [tools/packaging/kernel/build-kernel.sh:227-239]()

### Hypervisor Components

Kata Containers supports multiple hypervisors, built as static binaries where possible. The `configure-hypervisor.sh` script [tools/packaging/scripts/configure-hypervisor.sh:1-15]() is used to generate the appropriate configure options for QEMU.

| Hypervisor | Makefile Target | Builder Script | Dockerfile |
| :--- | :--- | :--- | :--- |
| **QEMU** | `qemu-tarball` | `build-static-qemu.sh` [tools/packaging/static-build/qemu/build-static-qemu.sh:1-2]() | `tools/packaging/static-build/qemu/Dockerfile` [tools/packaging/static-build/qemu/Dockerfile:1-5]() |
| **Cloud Hypervisor** | `cloud-hypervisor-tarball` | `build-static-clh.sh` [tools/packaging/static-build/cloud-hypervisor/build-static-clh.sh:1-2]() | `tools/packaging/static-build/cloud-hypervisor/Dockerfile` |
| **Firecracker** | `firecracker-tarball` | `build-static-firecracker.sh` [tools/packaging/static-build/firecracker/build-static-firecracker.sh:1-2]() | `tools/packaging/static-build/firecracker/Dockerfile` |
| **StratoVirt** | `stratovirt-tarball` | `build-static-stratovirt.sh` [tools/packaging/static-build/stratovirt/build-static-stratovirt.sh:1-2]() | `tools/packaging/static-build/stratovirt/Dockerfile` |
| **OVMF** | `ovmf-tarball` | `build.sh` [tools/packaging/static-build/ovmf/build.sh:1-2]() | `tools/packaging/static-build/ovmf/Dockerfile` |

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:33-38](), [tools/packaging/kata-deploy/local-build/Makefile:28-30](), [tools/packaging/scripts/configure-hypervisor.sh:1-15](), [tools/packaging/static-build/qemu/Dockerfile:1-59]()

### Agent Component

The `kata-agent` is built using the Rust toolchain. Its Makefile handles features like seccomp and policy enforcement. The `build.sh` script [tools/packaging/static-build/agent/build.sh:1-2]() orchestrates the agent build.

-   **Seccomp**: Controlled by `SECCOMP=yes|no` [src/agent/Makefile:28-34]().
-   **Agent Policy**: Controlled by `AGENT_POLICY=yes|no` [src/agent/Makefile:36-42]().
-   **Init Data**: Controlled by `INIT_DATA=yes|no` [src/agent/Makefile:48-54]().
-   **Device Mapper**: Controlled by `USE_DEVMAPPER=yes|no` [src/agent/Makefile:56-62]().

To build the agent:
```bash
make agent-tarball
```

Sources: [src/agent/Makefile:11-65](), [tools/packaging/kata-deploy/local-build/Makefile:106](), [tools/packaging/static-build/agent/build.sh:1-2]()

### Runtime (Shim v2)

The Go-based runtime (shim-v2) is built using `tools/packaging/static-build/shim-v2/build.sh` [tools/packaging/static-build/shim-v2/build.sh:1-2](). It generates the `kata-shim` binary. The `Makefile` in `src/runtime` [Makefile:12]() is for the Go runtime, while `src/runtime-rs` [Makefile:13]() is for the Rust runtime. The `kata-deploy-binaries.sh` script supports building both `shim-v2-go` and `shim-v2-rust` [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:41]() [tools/packaging/kata-deploy/local-build/Makefile:30-31]().

Sources: [tools/packaging/static-build/shim-v2/build.sh:1-2](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:41](), [tools/packaging/kata-deploy/local-build/Makefile:30-31](), [Makefile:12](), [Makefile:13]()

### `virtiofsd` Component

The `virtiofsd` component is built using `tools/packaging/static-build/virtiofsd/build.sh` [tools/packaging/static-build/virtiofsd/build.sh:1-2](). This script handles the compilation of the `virtiofsd` daemon.

Sources: [tools/packaging/static-build/virtiofsd/build.sh:1-2](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:42]()

### `coco-guest-components` Component

The `coco-guest-components` are built using `tools/packaging/static-build/coco-guest-components/build.sh` [tools/packaging/static-deploy/coco-guest-components/build.sh:1-2](). This component is crucial for confidential computing environments.

Sources: [tools/packaging/static-build/coco-guest-components/build.sh:1-2](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:32]()

## Component Interdependencies

Building certain assets requires others to be present. For example, a confidential rootfs image requires the agent, pause image, and guest components. These dependencies are managed within the `tools/packaging/kata-deploy/local-build/Makefile` [tools/packaging/kata-deploy/local-build/Makefile:253-263]().

Title: Build Dependency Graph (Makefile)
```mermaid
graph LR
    agent_tarball["agent-tarball"]
    pause_image_tarball["pause-image-tarball"]
    coco_guest_components_tarball["coco-guest-components-tarball"]
    kernel_tarball["kernel-tarball"]
    rootfs_image_tarball["rootfs-image-tarball"]
    rootfs_image_confidential_tarball["rootfs-image-confidential-tarball"]
    rootfs_image_coco_extension_tarball["rootfs-image-coco-extension-tarball"]
    rootfs_image_mariner_tarball["rootfs-image-mariner-tarball"]
    rootfs_initrd_tarball["rootfs-initrd-tarball"]
    rootfs_initrd_confidential_tarball["rootfs-initrd-confidential-tarball"]

    agent_tarball --> rootfs_image_tarball
    agent_tarball --> rootfs_image_confidential_tarball
    pause_image_tarball --> rootfs_image_confidential_tarball
    coco_guest_components_tarball --> rootfs_image_confidential_tarball
    kernel_tarball --> rootfs_initrd_confidential_tarball

    pause_image_tarball --> rootfs_image_coco_extension_tarball
    coco_guest_components_tarball --> rootfs_image_coco_extension_tarball

    agent_tarball --> rootfs_image_mariner_tarball

    agent_tarball --> rootfs_initrd_tarball
    agent_tarball --> rootfs_initrd_confidential_tarball
    pause_image_tarball --> rootfs_initrd_confidential_tarball
    coco_guest_components_tarball --> rootfs_initrd_confidential_tarball
    kernel_tarball --> rootfs_initrd_confidential_tarball
```

Sources: [tools/packaging/kata-deploy/local-build/Makefile:253-263]()

## Build Artifacts and CI

The GitHub Actions workflows (e.g., `build-kata-static-tarball-amd64.yaml`) orchestrate the parallel execution of these builds across different architectures (amd64, arm64, s390x, ppc64le).

-   **Parallelism**: Managed via `make all-parallel` which uses `nproc` [tools/packaging/kata-deploy/local-build/Makefile:226]().
-   **Storage**: Artifacts are uploaded to GitHub Actions and eventually pushed to registries like `ghcr.io` or `quay.io` during release [tools/packaging/scripts/lib.sh:131-140](). The `BUILDER_REGISTRY` environment variable [tools/packaging/scripts/lib.sh:9]() specifies the target registry for builder images.

Sources: [tools/packaging/kata-deploy/local-build/Makefile:226](), [tools/packaging/scripts/lib.sh:9](), [tools/packaging/scripts/lib.sh:131-140]()

---

# Page: OS Image Creation

# OS Image Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/runtime/hack/update-generated-runtime-proto.sh](src/runtime/hack/update-generated-runtime-proto.sh)
- [src/runtime/pkg/katatestutils/README.md](src/runtime/pkg/katatestutils/README.md)
- [src/runtime/pkg/katatestutils/constraints.go](src/runtime/pkg/katatestutils/constraints.go)
- [src/runtime/pkg/katatestutils/constraints_api.go](src/runtime/pkg/katatestutils/constraints_api.go)
- [src/runtime/pkg/katatestutils/constraints_test.go](src/runtime/pkg/katatestutils/constraints_test.go)
- [src/runtime/pkg/katautils/logger_test.go](src/runtime/pkg/katautils/logger_test.go)
- [tests/error.sh](tests/error.sh)
- [tools/osbuilder/README.md](tools/osbuilder/README.md)
- [tools/osbuilder/image-builder/Dockerfile](tools/osbuilder/image-builder/Dockerfile)
- [tools/osbuilder/image-builder/image_builder.sh](tools/osbuilder/image-builder/image_builder.sh)
- [tools/osbuilder/initrd-builder/initrd_builder.sh](tools/osbuilder/initrd-builder/initrd_builder.sh)
- [tools/osbuilder/rootfs-builder/alpine/Dockerfile.in](tools/osbuilder/rootfs-builder/alpine/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/alpine/config.sh](tools/osbuilder/rootfs-builder/alpine/config.sh)
- [tools/osbuilder/rootfs-builder/alpine/rootfs_lib.sh](tools/osbuilder/rootfs-builder/alpine/rootfs_lib.sh)
- [tools/osbuilder/rootfs-builder/cbl-mariner/Dockerfile.in](tools/osbuilder/rootfs-builder/cbl-mariner/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/cbl-mariner/config.sh](tools/osbuilder/rootfs-builder/cbl-mariner/config.sh)
- [tools/osbuilder/rootfs-builder/cbl-mariner/rootfs_lib.sh](tools/osbuilder/rootfs-builder/cbl-mariner/rootfs_lib.sh)
- [tools/osbuilder/rootfs-builder/centos/Dockerfile.in](tools/osbuilder/rootfs-builder/centos/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/centos/config.sh](tools/osbuilder/rootfs-builder/centos/config.sh)
- [tools/osbuilder/rootfs-builder/debian/Dockerfile.in](tools/osbuilder/rootfs-builder/debian/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/debian/config.sh](tools/osbuilder/rootfs-builder/debian/config.sh)
- [tools/osbuilder/rootfs-builder/debian/rootfs_lib.sh](tools/osbuilder/rootfs-builder/debian/rootfs_lib.sh)
- [tools/osbuilder/rootfs-builder/nvidia/Dockerfile.in](tools/osbuilder/rootfs-builder/nvidia/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_chroot.sh](tools/osbuilder/rootfs-builder/nvidia/nvidia_chroot.sh)
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh](tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh)
- [tools/osbuilder/rootfs-builder/rootfs.sh](tools/osbuilder/rootfs-builder/rootfs.sh)
- [tools/osbuilder/rootfs-builder/template/Dockerfile.template](tools/osbuilder/rootfs-builder/template/Dockerfile.template)
- [tools/osbuilder/rootfs-builder/template/config_template.sh](tools/osbuilder/rootfs-builder/template/config_template.sh)
- [tools/osbuilder/rootfs-builder/template/rootfs_lib_template.sh](tools/osbuilder/rootfs-builder/template/rootfs_lib_template.sh)
- [tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in](tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/ubuntu/config.sh](tools/osbuilder/rootfs-builder/ubuntu/config.sh)
- [tools/osbuilder/rootfs-builder/ubuntu/rootfs_lib.sh](tools/osbuilder/rootfs-builder/ubuntu/rootfs_lib.sh)
- [tools/osbuilder/scripts/lib.sh](tools/osbuilder/scripts/lib.sh)
- [tools/packaging/kata-deploy/local-build/dockerbuild/Dockerfile](tools/packaging/kata-deploy/local-build/dockerbuild/Dockerfile)
- [tools/packaging/kata-deploy/local-build/dockerbuild/install_oras.sh](tools/packaging/kata-deploy/local-build/dockerbuild/install_oras.sh)
- [tools/packaging/static-build/coco-guest-components/Dockerfile](tools/packaging/static-build/coco-guest-components/Dockerfile)
- [tools/packaging/static-build/coco-guest-components/build-static-coco-guest-components.sh](tools/packaging/static-build/coco-guest-components/build-static-coco-guest-components.sh)
- [tools/packaging/static-build/coco-guest-components/build.sh](tools/packaging/static-build/coco-guest-components/build.sh)
- [utils/kata-manager.sh](utils/kata-manager.sh)

</details>



## Overview

The OS Image Creation system in Kata Containers is responsible for building the guest OS images (rootfs, disk images, and initrds) that run inside Kata Containers VMs. These images provide the minimal operating system environment necessary to run the `kata-agent` and the container workloads. The `osbuilder` tooling supports multiple Linux distributions, architecture cross-compilation, and specialized variants for NVIDIA GPUs and Confidential Containers (CoCo).

## Image Creation Workflow

The Kata Containers OS image creation follows a multi-stage process, typically orchestrated by `build_image.sh` or `kata-deploy-binaries.sh`.

### System Data Flow and Code Entities

The following diagram maps the high-level functional stages to the specific scripts and tools in the codebase.

Title: OS Image Creation Data Flow
```mermaid
flowchart TD
    subgraph "Orchestration Layer"
        KDB["kata-deploy-binaries.sh"] -- calls --> BI["build_image.sh"]
    end

    subgraph "Rootfs Generation"
        BI -- calls --> RS["rootfs.sh"]
        RS -- loads --> RL["rootfs_lib.sh"]
        RS -- source --> NV["nvidia_rootfs.sh"]
        RS -- generates --> RD["Rootfs Directory"]
    end

    subgraph "Artifact Conversion"
        BI -- calls --> IB["image_builder.sh"]
        BI -- calls --> ITB["initrd_builder.sh"]
        IB -- produces --> IMG["Disk Image (.img)"]
        ITB -- produces --> IRD["Initrd (.initrd)"]
    end

    subgraph "Specialized Features"
        NV -- calls --> NC["nvidia_chroot.sh"]
        IB -- uses --> NS["nsdax.gpl.c"]
    end

    RD --> IB
    RD --> ITB
```

Sources:
- [tools/osbuilder/rootfs-builder/rootfs.sh:1-10]()
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:1-8]()
- [tools/osbuilder/image-builder/image_builder.sh:1-12]()
- [tools/osbuilder/initrd-builder/initrd_builder.sh:1-10]()

## Rootfs Building Process

The `rootfs.sh` script is the primary entry point for creating a root filesystem. It supports building directly on the host or within a containerized environment (Docker/Podman).

### Key Functions and Variables
- `build_rootfs()`: A mandatory function that must be implemented in a distribution's `rootfs_lib.sh` to handle package installation via tools like `dnf`, `apt`, or `apk` [tools/osbuilder/scripts/lib.sh:107-151]().
- `AGENT_INIT`: If set to `yes`, the `kata-agent` is configured as the `init` process (PID 1), bypassing traditional init systems like `systemd` [tools/osbuilder/rootfs-builder/rootfs.sh:176-178]().
- `create_summary_file()`: Generates `osbuilder.yaml` inside the rootfs, documenting the versions of the agent, OS, and packages used [tools/osbuilder/scripts/lib.sh:157-224]().

### Distribution Support
Each distribution is defined in `tools/osbuilder/rootfs-builder/<distro>/`.
- `config.sh`: Defines variables like `OS_NAME`, `OS_VERSION`, and `PACKAGES` [tools/osbuilder/rootfs-builder/rootfs.sh:120-120]().
- `rootfs_lib.sh`: Implements the `build_rootfs` logic [tools/osbuilder/rootfs-builder/rootfs.sh:124-124]().
- `Dockerfile.in`: A template used when `USE_DOCKER=1` is specified [tools/osbuilder/scripts/lib.sh:230-266]().

Sources:
- [tools/osbuilder/rootfs-builder/rootfs.sh:120-124]()
- [tools/osbuilder/scripts/lib.sh:107-266]()
- [tools/osbuilder/rootfs-builder/ubuntu/config.sh:1-37]()
- [tools/osbuilder/rootfs-builder/ubuntu/rootfs_lib.sh:1-47]()
- [tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in:1-99]()

## Specialized Image Variants

### NVIDIA GPU Support
When `BUILD_VARIANT` starts with `nvidia-gpu`, `rootfs.sh` sources `nvidia_rootfs.sh` to inject the NVIDIA driver stack into the guest image [tools/osbuilder/rootfs-builder/rootfs.sh:78-78]().

Title: NVIDIA Rootfs Construction
```mermaid
sequenceDiagram
    participant R as rootfs.sh
    participant NR as nvidia_rootfs.sh
    participant NC as nvidia_chroot.sh
    participant B as Build Directory

    R->>NR: source nvidia_rootfs.sh
    NR->>NR: setup_nvidia_gpu_rootfs_stage_one()
    NR->>B: Download NVRC (NVIDIA Runtime)
    NR->>B: Extract precompiled kernel modules
    NR->>NC: chroot into rootfs
    NC->>NC: install_nvidia_ctk()
    NC->>NC: install_nvidia_fabricmanager()
    NC->>NC: install_nvidia_dcgm()
    NC->>NC: cleanup_rootfs()
    NR->>R: Finalize rootfs
```

Sources:
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:78-78]()
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:118-125]()
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:152-158]()
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_chroot.sh:203-208]()

### Confidential Guest Images
Confidential guest support involves several specific configurations:
- `CONFIDENTIAL_GUEST`: Enables building images for TEEs (TDX, SNP, SE) [tools/osbuilder/rootfs-builder/rootfs.sh:35-35]().
- `MEASURED_ROOTFS`: If set to `yes`, `image_builder.sh` sets up `dm-verity` for the root partition [tools/osbuilder/image-builder/image_builder.sh:14-14]().
- `AGENT_POLICY`: Injects an OPA policy (typically `allow-all.rego` by default) into the rootfs to control agent capabilities in confidential environments [tools/osbuilder/rootfs-builder/rootfs.sh:30-30]().
- `COCO_GUEST_COMPONENTS_TARBALL`: Path to a tarball containing confidential guest components, which will be unpacked into the rootfs [tools/osbuilder/rootfs-builder/rootfs.sh:34-34](). The `coco-guest-components` are built using `tools/packaging/static-build/coco-guest-components/build.sh` which leverages a Dockerfile [tools/packaging/static-build/coco-guest-components/Dockerfile]() to build various attester and resource provider components.

Sources:
- [tools/osbuilder/rootfs-builder/rootfs.sh:30-35]()
- [tools/osbuilder/image-builder/image_builder.sh:14-14]()
- [tools/packaging/static-build/coco-guest-components/build.sh:1-72]()
- [tools/packaging/static-build/coco-guest-components/Dockerfile]()

## Converting Rootfs to Bootable Artifacts

### Disk Image Builder (`image_builder.sh`)
The `image_builder.sh` script converts a rootfs directory into a partitioned disk image.
- **Layout**: It creates a multi-MBR structure to support NVDIMM DAX (Direct Access). The first 2MB are reserved for MBR #1 and DAX metadata [tools/osbuilder/image-builder/image_builder.sh:89-106]().
- **DAX Alignment**: Uses `dax_alignment=2` (2MB) to support huge pages in the guest [tools/osbuilder/image-builder/image_builder.sh:49-52]().
- **Filesystems**: Supports `ext4`, `xfs`, and `erofs` [tools/osbuilder/image-builder/image_builder.sh:32-34]().

### Initrd Builder (`initrd_builder.sh`)
The `initrd_builder.sh` script creates a compressed `cpio` archive. This is often used for faster boot times or on architectures like `ppc64le` where `initrd` is the preferred guest boot method.

Sources:
- [tools/osbuilder/image-builder/image_builder.sh:89-106]()
- [tools/osbuilder/image-builder/image_builder.sh:49-52]()
- [tools/osbuilder/image-builder/image_builder.sh:32-34]()
- [tools/osbuilder/initrd-builder/initrd_builder.sh:1-10]()

## Cross-Compilation Support

The OS builder supports cross-compiling images for different target architectures (e.g., building `arm64` images on an `x86_64` host).
- `ARCH`: Specifies the architecture of the guest (e.g., `aarch64`, `s390x`) [tools/osbuilder/rootfs-builder/rootfs.sh:75-75]().
- `USE_DOCKER` / `USE_PODMAN`: If set, the build process is containerized, allowing for multi-platform builds using tools like Docker Buildx [tools/osbuilder/rootfs-builder/rootfs.sh:50-51]().
- `Dockerfile.in` templates for each distribution (e.g., [tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in](), [tools/osbuilder/rootfs-builder/alpine/Dockerfile.in](), [tools/osbuilder/rootfs-builder/centos/Dockerfile.in](), [tools/osbuilder/rootfs-builder/cbl-mariner/Dockerfile.in](), [tools/osbuilder/rootfs-builder/debian/Dockerfile.in](), [tools/osbuilder/rootfs-builder/nvidia/Dockerfile.in]()) are used to set up the build environment with appropriate toolchains (Go, Rust) for the target architecture. For example, `tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in` includes logic to install Go and Rust toolchains for `aarch64`, `ppc64le`, `x86_64`, and `s390x` [tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in:53-80]().

Sources:
- [tools/osbuilder/rootfs-builder/rootfs.sh:50-51]()
- [tools/osbuilder/rootfs-builder/rootfs.sh:75-75]()
- [tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in:53-80]()
- [tools/osbuilder/rootfs-builder/alpine/Dockerfile.in:1-33]()
- [tools/osbuilder/rootfs-builder/centos/Dockerfile.in]()
- [tools/osbuilder/rootfs-builder/cbl-mariner/Dockerfile.in]()
- [tools/osbuilder/rootfs-builder/debian/Dockerfile.in]()
- [tools/osbuilder/rootfs-builder/nvidia/Dockerfile.in]()

## Summary of Key Scripts

| Script | Purpose |
|--------|---------|
| `rootfs.sh` | Core script to build a rootfs directory for a specific distro [tools/osbuilder/rootfs-builder/rootfs.sh:1-13]() |
| `image_builder.sh` | Converts rootfs to a partitioned `.img` file with DAX support [tools/osbuilder/image-builder/image_builder.sh:1-29]() |
| `initrd_builder.sh` | Packs rootfs into a compressed `.initrd` cpio archive [tools/osbuilder/initrd-builder/initrd_builder.sh:1-10]() |
| `nvidia_rootfs.sh` | Logic for installing NVIDIA drivers and DCGM into the rootfs [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:1-21]() |
| `lib.sh` | Provides common utility functions for osbuilder scripts, such as `create_summary_file` and `generate_dockerfile` [tools/osbuilder/scripts/lib.sh:1-15]()

Sources:
- [tools/osbuilder/rootfs-builder/rootfs.sh:1-13]()
- [tools/osbuilder/image-builder/image_builder.sh:1-29]()
- [tools/osbuilder/initrd-builder/initrd_builder.sh:1-10]()
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:1-21]()
- [tools/osbuilder/scripts/lib.sh:1-15]()

---

# Page: Versioning and Release Process

# Versioning and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-kata-static-tarball-amd64.yaml](.github/workflows/build-kata-static-tarball-amd64.yaml)
- [.github/workflows/build-kata-static-tarball-arm64.yaml](.github/workflows/build-kata-static-tarball-arm64.yaml)
- [.github/workflows/build-kata-static-tarball-ppc64le.yaml](.github/workflows/build-kata-static-tarball-ppc64le.yaml)
- [.github/workflows/build-kata-static-tarball-s390x.yaml](.github/workflows/build-kata-static-tarball-s390x.yaml)
- [.github/workflows/ci-devel.yaml](.github/workflows/ci-devel.yaml)
- [.github/workflows/ci-nightly.yaml](.github/workflows/ci-nightly.yaml)
- [.github/workflows/ci-on-push.yaml](.github/workflows/ci-on-push.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/payload-after-push.yaml](.github/workflows/payload-after-push.yaml)
- [.github/workflows/release-amd64.yaml](.github/workflows/release-amd64.yaml)
- [.github/workflows/release-arm64.yaml](.github/workflows/release-arm64.yaml)
- [.github/workflows/release-ppc64le.yaml](.github/workflows/release-ppc64le.yaml)
- [.github/workflows/release-s390x.yaml](.github/workflows/release-s390x.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [VERSION](VERSION)
- [docs/Limitations.md](docs/Limitations.md)
- [docs/Release-Process.md](docs/Release-Process.md)
- [docs/design/VSocks.md](docs/design/VSocks.md)
- [docs/design/architecture/kubernetes.md](docs/design/architecture/kubernetes.md)
- [docs/design/kata-design-requirements.md](docs/design/kata-design-requirements.md)
- [docs/design/vcpu-handling-runtime-go.md](docs/design/vcpu-handling-runtime-go.md)
- [docs/design/vcpu-handling-runtime-rs.md](docs/design/vcpu-handling-runtime-rs.md)
- [docs/how-to/how-to-use-k8s-with-containerd-and-kata.md](docs/how-to/how-to-use-k8s-with-containerd-and-kata.md)
- [docs/how-to/how-to-use-k8s-with-crio-and-kata.md](docs/how-to/how-to-use-k8s-with-crio-and-kata.md)
- [docs/how-to/how-to-use-the-kata-agent-policy.md](docs/how-to/how-to-use-the-kata-agent-policy.md)
- [docs/how-to/privileged.md](docs/how-to/privileged.md)
- [docs/how-to/service-mesh.md](docs/how-to/service-mesh.md)
- [src/tools/genpolicy/genpolicy-auto-generated-policy-details.md](src/tools/genpolicy/genpolicy-auto-generated-policy-details.md)
- [src/tools/genpolicy/samples/pod-one-container.yaml](src/tools/genpolicy/samples/pod-one-container.yaml)
- [tools/packaging/kata-deploy/Dockerfile](tools/packaging/kata-deploy/Dockerfile)
- [tools/packaging/kata-deploy/helm-chart/Makefile](tools/packaging/kata-deploy/helm-chart/Makefile)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/.helmignore](tools/packaging/kata-deploy/helm-chart/kata-deploy/.helmignore)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/Chart.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/Chart.yaml)
- [tools/packaging/kata-deploy/local-build/kata-deploy-build-and-upload-payload.sh](tools/packaging/kata-deploy/local-build/kata-deploy-build-and-upload-payload.sh)
- [tools/packaging/release/README.md](tools/packaging/release/README.md)
- [tools/packaging/release/release.sh](tools/packaging/release/release.sh)

</details>



This document explains how Kata Containers manages versioning and handles the release process. It covers the versioning scheme, key configuration files, and the automated steps involved in creating and publishing releases.

## Versioning System

Kata Containers follows [semantic versioning](http://semver.org/) for all releases.

```
MAJOR.MINOR.PATCH
```

Where:
- **MAJOR**: Increases when adding new features, bug fixes, or both that change behavior (incompatible with previous releases).
- **MINOR**: Increases when adding new features without changing existing behavior.
- **PATCH**: Typically represents bug fixes.

The current version is stored in the `VERSION` file at the root of the repository. This file contains a single line with the version number (e.g., `4.0.0`).

Sources: [VERSION:1-1]()

## Component Versioning

Kata Containers defines versions for all components in a central YAML configuration file called `versions.yaml`. This file serves as the source of truth for versioning across the project, including hypervisors, kernels, and rootfs distributions.

### Diagram: Versioning Structure

```mermaid
flowchart TD
    subgraph "Core_Metadata"
        VERSION_FILE["VERSION file"]
        VERSIONS_YAML["versions.yaml"]
        KATA_CONFIG_VERSION["kata_config_version"]
    end

    subgraph "Component_Definitions"
        ASSETS["assets:
        - hypervisor (qemu, clh, firecracker)
        - kernel (v6.18.15)
        - image (ubuntu, mariner)
        - initrd (alpine, ubuntu)"]
        EXTERNALS["externals:
        - libseccomp
        - cloud-init"]
        LANGUAGES["languages:
        - rust
        - golang"]
    end

    subgraph "Consumer_Scripts"
        DEPLOY_BIN["kata-deploy-binaries.sh"]
        KERNEL_BUILD["build-kernel.sh"]
        RELEASE_SH["release.sh"]
    end

    VERSION_FILE -->|"Sets release tag"| RELEASE_SH
    VERSIONS_YAML -->|"Provides versions to"| DEPLOY_BIN
    VERSIONS_YAML -->|"Provides versions to"| KERNEL_BUILD
    KATA_CONFIG_VERSION -->|"Appended to kernel modules path"| DEPLOY_BIN

    VERSIONS_YAML --- ASSETS
    VERSIONS_YAML --- EXTERNALS
    VERSIONS_YAML --- LANGUAGES
```

Sources: [tools/packaging/release/release.sh:61-61](), [tools/packaging/release/release.sh:71-72](), [tools/packaging/release/release.sh:97-97](), [tools/packaging/release/release.sh:98-98](), [tools/packaging/release/release.sh:99-99](), [tools/packaging/release/release.sh:100-100](), [tools/packaging/release/release.sh:101-101](), [tools/packaging/release/release.sh:102-102]()

### versions.yaml Structure

The `versions.yaml` file contains detailed version information for:

1.  **Assets**: Critical components including:
    *   **Hypervisors**: QEMU, Cloud Hypervisor, Firecracker, and StratoVirt. Each entry includes a `url` and a `version` or `tag`.
    *   **Kernel**: Defines the Linux kernel version and specific variants like `nvidia`.
    *   **Guest OS**: Architecture-specific configurations for `image` and `initrd`, defining the distribution `name` and `version` (e.g., Ubuntu Noble, Alpine 3.22).
2.  **External Dependencies**: Third-party libraries like `libseccomp`. [tools/packaging/release/release.sh:71-72]()
3.  **Kernel Configuration**: The `kata_config_version` file tracks the version of the kernel configuration used, which is used to generate unique kernel module directories.

Sources: [tools/packaging/release/release.sh:71-72]()

## Release Process

The release process is orchestrated by the `release.yaml` workflow and the `release.sh` script.

### Diagram: Release Workflow Implementation

```mermaid
flowchart TD
    subgraph "GitHub_Actions_Entry"
        WF_RELEASE[".github/workflows/release.yaml"]
    end

    subgraph "Release_Script_Functions"
        CREATE_REL["release.sh: _create_new_release"]
        GEN_NOTES["release.sh: _create_our_own_notes"]
        PUB_MULTI["release.sh: _publish_multiarch_manifest"]
        UPLOAD_TAR["release.sh: _upload_kata_static_tarball"]
    end

    subgraph "Build_Artifacts"
        TAR_AMD64["kata-static-amd64.tar.zst"]
        TAR_ARM64["kata-static-arm64.tar.zst"]
        MANIFEST["Multi-arch Manifest (Quay.io/GHCR.io)"]
    end

    WF_RELEASE -->|"Calls"| CREATE_REL
    CREATE_REL -->|"Triggers"| GEN_NOTES
    WF_RELEASE -->|"Calls"| PUB_MULTI
    WF_RELEASE -->|"Calls"| UPLOAD_TAR

    PUB_MULTI -->|"Creates"| MANIFEST
    UPLOAD_TAR -->|"Uploads"| TAR_AMD64
    UPLOAD_TAR -->|"Uploads"| TAR_ARM64
```

Sources: [.github/workflows/release.yaml:1-115](), [tools/packaging/release/release.sh:117-203]()

### Release Process Steps

1.  **Creation**: The `_create_new_release` function uses the `gh` CLI to create a draft release on GitHub. It generates release notes using `_create_our_own_notes`, which includes libseccomp notices and builder image names. [tools/packaging/release/release.sh:117-135]()
2.  **Parallel Asset Building**: Architecture-specific workflows (`release-amd64.yaml`, `release-arm64.yaml`, etc.) are triggered to build static binaries for `amd64`, `arm64`, `s390x`, and `ppc64le`. [.github/workflows/release.yaml:31-82]()
3.  **Multi-arch Manifests**: Once per-arch images are built, `_publish_multiarch_manifest` uses `docker buildx imagetools` to create a single manifest covering all architectures for `kata-deploy` images. [tools/packaging/release/release.sh:149-188]()
4.  **Artifact Upload**:
    *   **Static Tarballs**: Built tarballs are renamed to include the release version and architecture (e.g., `kata-static-4.0.0-amd64.tar.zst`) and uploaded to the GitHub release. [tools/packaging/release/release.sh:191-203]()
    *   **Tools Tarball**: A separate tarball for `kata-tools-static` is also uploaded. [tools/packaging/release/release.sh:205-217]()
    *   **Versions YAML**: The `versions.yaml` file used for the release is uploaded as an artifact. [tools/packaging/release/release.sh:219-226]()
    *   **Vendored Code**: A tarball of the vendored source code is generated and uploaded. [tools/packaging/release/release.sh:228-235]()

Sources: [tools/packaging/release/release.sh:117-235](), [.github/workflows/release.yaml:31-194]()

## Build System Integration

The release process relies on the `Makefile` in `tools/packaging/kata-deploy/local-build/` to orchestrate component builds.

### Build and Packaging Flow

The `kata-deploy-binaries.sh` script is the primary entry point for creating static artifacts. It defines builders for every component:
*   `agent_builder`: `tools/packaging/static-build/agent/build.sh`
*   `kernel_builder`: `tools/packaging/static-build/kernel/build.sh`
*   `qemu_builder`: `tools/packaging/static-build/qemu/build-static-qemu.sh`

The `Makefile` uses these to build specific targets like `agent-tarball`, `kernel-tarball`, and `shim-v2-tarball`.

### Multi-Architecture Artifacts

Artifact building is split across specialized workflows:
*   **AMD64**: Builds `agent`, `hypervisors`, `kernels`, and `rootfs` variants (confidential, mariner, nvidia-gpu). [.github/workflows/build-kata-static-tarball-amd64.yaml:42-64](), [.github/workflows/build-kata-static-tarball-amd64.yaml:160-168]()
*   **ARM64**: Builds core components including `kernel-cca-confidential` and `ovmf`. [.github/workflows/build-kata-static-tarball-arm64.yaml:43-61](), [.github/workflows/build-kata-static-tarball-arm64.yaml:156-164]()
*   **S390X**: Builds a reduced set including `agent`, `coco-guest-components`, `fake-boot-image-se`, `fake-boot-image-se-runtime-rs`, `kernel`, `pause-image`, `qemu`, and `virtiofsd`. [.github/workflows/build-kata-static-tarball-s390x.yaml:44-52](), [.github/workflows/build-kata-static-tarball-s390x.yaml:139-147]()
*   **PPC64LE**: Focuses on `agent`, `kernel`, `qemu`, and `virtiofsd`. [.github/workflows/build-kata-static-tarball-ppc64le.yaml:43-46](), [.github/workflows/build-kata-static-tarball-ppc64le.yaml:148-151]()

Sources: [.github/workflows/build-kata-static-tarball-amd64.yaml:42-64](), [.github/workflows/build-kata-static-tarball-amd64.yaml:160-168](), [.github/workflows/build-kata-static-tarball-arm64.yaml:43-61](), [.github/workflows/build-kata-static-tarball-arm64.yaml:156-164](), [.github/workflows/build-kata-static-tarball-s390x.yaml:44-52](), [.github/workflows/build-kata-static-tarball-s390x.yaml:139-147](), [.github/workflows/build-kata-static-tarball-ppc64le.yaml:43-46](), [.github/workflows/build-kata-static-tarball-ppc64le.yaml:148-151]()

## Release Artifacts Summary

| Artifact Type | Filename Pattern | Registry / Location |
| :--- | :--- | :--- |
| **Static Tarball** | `kata-static-${VER}-${ARCH}.tar.zst` | GitHub Release |
| **Tools Tarball** | `kata-tools-static-${VER}-${ARCH}.tar.zst` | GitHub Release |
| **Deploy Image** | `kata-deploy:${VER}` | `quay.io`, `ghcr.io` |
| **Versions YAML** | `kata-containers-${VER}-versions.yaml` | GitHub Release |
| **Vendor Code** | `kata-containers-${VER}-vendor.tar.gz` | GitHub Release |
| **Libseccomp** | `libseccomp-${VER}.tar.gz` | GitHub Release |

Sources: [tools/packaging/release/release.sh:191-235]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Documentation-Requirements.md](docs/Documentation-Requirements.md)
- [docs/helm-configuration.md](docs/helm-configuration.md)
- [docs/runtime-configuration.md](docs/runtime-configuration.md)
- [mkdocs.yaml](mkdocs.yaml)
- [tests/functional/kata-deploy/kata-deploy-scheduling.bats](tests/functional/kata-deploy/kata-deploy-scheduling.bats)
- [tools/packaging/kata-deploy/binary/Cargo.toml](tools/packaging/kata-deploy/binary/Cargo.toml)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs](tools/packaging/kata-deploy/binary/src/artifacts/install.rs)
- [tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs](tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs)
- [tools/packaging/kata-deploy/binary/src/config.rs](tools/packaging/kata-deploy/binary/src/config.rs)
- [tools/packaging/kata-deploy/binary/src/main.rs](tools/packaging/kata-deploy/binary/src/main.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs](tools/packaging/kata-deploy/binary/src/runtime/containerd.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/crio.rs](tools/packaging/kata-deploy/binary/src/runtime/crio.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/lifecycle.rs](tools/packaging/kata-deploy/binary/src/runtime/lifecycle.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/manager.rs](tools/packaging/kata-deploy/binary/src/runtime/manager.rs)
- [tools/packaging/kata-deploy/binary/src/utils/dbus.rs](tools/packaging/kata-deploy/binary/src/utils/dbus.rs)
- [tools/packaging/kata-deploy/binary/src/utils/logging.rs](tools/packaging/kata-deploy/binary/src/utils/logging.rs)
- [tools/packaging/kata-deploy/binary/src/utils/mod.rs](tools/packaging/kata-deploy/binary/src/utils/mod.rs)
- [tools/packaging/kata-deploy/binary/src/utils/system.rs](tools/packaging/kata-deploy/binary/src/utils/system.rs)
- [tools/packaging/kata-deploy/binary/src/utils/systemd.rs](tools/packaging/kata-deploy/binary/src/utils/systemd.rs)
- [tools/packaging/kata-deploy/binary/src/utils/toml.rs](tools/packaging/kata-deploy/binary/src/utils/toml.rs)
- [tools/packaging/kata-deploy/binary/src/utils/yaml.rs](tools/packaging/kata-deploy/binary/src/utils/yaml.rs)
- [tools/packaging/kata-deploy/helm-chart/README.md](tools/packaging/kata-deploy/helm-chart/README.md)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-monitor.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-monitor.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-gpu.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-gpu.values.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-tee.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-tee.values.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml)

</details>



This page provides a high-level overview of how Kata Containers is deployed in container environments, primarily focusing on Kubernetes. It covers the deployment architecture, supported distributions, and the mechanisms used to integrate Kata as a secure container runtime.

## Deployment Architecture

Kata Containers is typically deployed as a set of artifacts (binaries, kernels, and VM images) on Kubernetes worker nodes. The deployment process automates the installation of these artifacts and the configuration of the host's Container Runtime Interface (CRI) shim (e.g., containerd or CRI-O).

### From Code to Cluster

The following diagram illustrates how the deployment entities defined in the codebase translate to a running environment.

**Diagram: Deployment Entity Mapping**

```mermaid
flowchart TD
    subgraph "Codebase Entities"
        HelmChart["Helm Chart\ntools/packaging/kata-deploy/helm-chart/"]
        DaemonSetTemplate["DaemonSet Template\ntools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml"]
        RuntimeClassTemplate["RuntimeClass Template\ntools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml"]
        KataDeployBinary["kata-deploy Rust Binary\ntools/packaging/kata-deploy/binary/src/main.rs"]
    end

    subgraph "Kubernetes Control Plane"
        RuntimeClassObjects["RuntimeClass Objects\n(kata-qemu, kata-clh, etc.)"]
    end

    subgraph "Worker Node"
        subgraph "Host OS"
            CRIRuntime["CRI Runtime\n(containerd/CRI-O)"]
            Kubelet["Kubelet"]
            KataInstallDir["/opt/kata/\n(binaries, kernels, images)"]
            CRIConfig["CRI Runtime Configuration\n(e.g., /etc/containerd/config.toml)"]
        end
        
        subgraph "Kata Sandbox"
            KataShim["kata-shim-v2"]
            Hypervisor["Hypervisor (VMM)"]
            GuestVM["Guest VM"]
        end
    end

    HelmChart -->|renders| DaemonSetTemplate
    HelmChart -->|renders| RuntimeClassTemplate
    DaemonSetTemplate -->|deploys DaemonSet running| KataDeployBinary
    KataDeployBinary -->|installs artifacts to| KataInstallDir
    KataDeployBinary -->|configures| CRIConfig
    RuntimeClassTemplate -->|creates| RuntimeClassObjects
    Kubelet -->|references| RuntimeClassObjects
    Kubelet -->|calls| CRIRuntime
    CRIRuntime -->|executes| KataShim
    KataShim -->|launches| Hypervisor
    Hypervisor -->|runs| GuestVM
```

Sources:
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml:21-140]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml:5-56]()
- [tools/packaging/kata-deploy/binary/src/main.rs:55-97]()
- [tools/packaging/kata-deploy/binary/src/config.rs:131-131]()

## kata-deploy System

The `kata-deploy` system is the primary vehicle for installing Kata Containers into an existing Kubernetes cluster. It is delivered as a container image containing all necessary Kata components (shims, hypervisors, kernels, and rootfs) and a Rust binary installer.

Key features include:
- **Deployment Modes**: Supports both a long-running `DaemonSet` (default) and a `Job`-based deployment mode. The `DaemonSet` installs Kata on every matching node and reverts it on pod termination [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:1-4](). The `Job` mode uses a dispatcher to create per-node install Jobs, with no always-on component after installation [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:4-10]().
- **Multi-Arch Support**: Supports `amd64`, `arm64`, `s390x`, and `ppc64le` [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl:210-213]() based on the `shims.supportedArches` configuration.
- **Rust Binary Installer**: The core logic for installing, configuring, and cleaning up Kata artifacts on the host is implemented in the `kata-deploy` Rust binary [tools/packaging/kata-deploy/binary/src/main.rs:10-11](). This binary handles artifact extraction, permission setting, and CRI runtime configuration [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:81-129]().
- **Helm Chart**: The deployment is orchestrated via a Helm chart, which allows for extensive configuration of shims, custom runtimes, snapshotters, and Kubernetes distribution specifics [tools/packaging/kata-deploy/helm-chart/README.md:3]().

For details on the installer binary, Helm chart configuration, and artifact management, see [kata-deploy System](#4.1).

## Kubernetes Integration

Kata Containers integrates with Kubernetes via the standard `RuntimeClass` resource. This allows users to specify `runtimeClassName: kata-qemu` (or other variants) in their Pod spec to opt-in to hardware-virtualized isolation.

### Runtime Configuration Highlights
- **RuntimeClasses**: `kata-deploy` automatically creates `RuntimeClass` objects for each enabled shim, including default overheads for CPU and memory [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml:48-87]().
- **CRI Configuration**: The `kata-deploy` binary modifies the `containerd` or `CRI-O` configuration to register Kata runtime handlers. It supports various Kubernetes distributions like K3s, RKE2, k0s, and MicroK8s, adapting to their specific configuration paths and formats [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl:58-90]().
- **Snapshotters**: Integration with snapshotters like `nydus` and `erofs` is supported to optimize image pulling and storage for Kata Containers. This includes setting up proxy plugins and configuring their behavior [tools/packaging/kata-deploy/binary/src/config.rs:23-24](). The `configure_erofs_snapshotter` function [tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs:27-161]() and `configure_nydus_snapshotter` function [tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs:164-170]() handle the specific configuration for these snapshotters.
- **Custom Runtimes**: The Helm chart allows defining custom runtime configurations by overlaying existing shim configurations with user-provided settings, including custom `RuntimeClass` definitions and CRI-specific options [docs/helm-configuration.md:81-114]().

For details on configuring specific Kubernetes distributions (K3s, RKE2, MicroK8s) and snapshotter integration, see [Kubernetes Integration](#4.2).

## Supported Hypervisors and Shims

The deployment system allows enabling or disabling specific hypervisor backends. The following diagram illustrates the relationship between the `kata-deploy` binary, the configured shims, and the underlying hypervisors.

**Diagram: Shim to Hypervisor Mapping**

```mermaid
graph TD
    KD_Binary["kata-deploy Binary\n(tools/packaging/kata-deploy/binary/src/artifacts/install.rs)"]
    
    subgraph "Configured Shims (config.shims_for_arch)"
        ShimQEMU["qemu"]
        ShimCLH["clh"]
        ShimDragonball["dragonball"]
        ShimFC["fc"]
        ShimQEMURS["qemu-runtime-rs"]
        ShimQEMUNvidiaGPU["qemu-nvidia-gpu"]
        ShimQEMUNvidiaGPUSNP["qemu-nvidia-gpu-snp"]
        ShimQEMUNvidiaGPUTDX["qemu-nvidia-gpu-tdx"]
    end

    subgraph "Hypervisors"
        QEMU["QEMU"]
        CloudHypervisor["Cloud Hypervisor (CLH)"]
        Dragonball["Dragonball"]
        Firecracker["Firecracker (FC)"]
    end

    KD_Binary -->|configures| ShimQEMU
    KD_Binary -->|configures| ShimCLH
    KD_Binary -->|configures| ShimDragonball
    KD_Binary -->|configures| ShimFC
    KD_Binary -->|configures| ShimQEMURS
    KD_Binary -->|configures| ShimQEMUNvidiaGPU
    KD_Binary -->|configures| ShimQEMUNvidiaGPUSNP
    KD_Binary -->|configures| ShimQEMUNvidiaGPUTDX

    ShimQEMU -->|uses| QEMU
    ShimCLH -->|uses| CloudHypervisor
    ShimDragonball -->|uses| Dragonball
    ShimFC -->|uses| Firecracker
    ShimQEMURS -->|uses| QEMU
    ShimQEMUNvidiaGPU -->|uses| QEMU
    ShimQEMUNvidiaGPUSNP -->|uses| QEMU
    ShimQEMUNvidiaGPUTDX -->|uses| QEMU
```

The `kata-deploy` binary determines the hypervisor name from the shim name using `get_hypervisor_name()` [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:63-79]().

| Shim Name | Hypervisor / VMM | Primary Use Case |
| :--- | :--- | :--- |
| `qemu` | QEMU | General purpose, high compatibility [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:31]() |
| `clh` | Cloud Hypervisor | Modern, Rust-based VMM [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:22]() |
| `dragonball` | Dragonball | Built-in Kata VMM [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:28]() |
| `fc`, `firecracker` | Firecracker | Serverless, microVM workloads [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:29]() |
| `qemu-runtime-rs` | QEMU | Rust-based runtime implementation [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:43]() |
| `qemu-nvidia-gpu` | QEMU | NVIDIA GPU support [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:36]() |
| `qemu-nvidia-gpu-snp` | QEMU | NVIDIA GPU with AMD SEV-SNP Confidential Computing [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:39]() |
| `qemu-nvidia-gpu-tdx` | QEMU | NVIDIA GPU with Intel TDX Confidential Computing [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:41]() |
| `qemu-se` | QEMU | IBM Secure Execution / SEL Confidential Computing [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:44]() |

Sources:
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:21-50]()
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:63-79]()
- [docs/helm-configuration.md:60-70]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-gpu.values.yaml:44-156]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-tee.values.yaml]()

---

# Page: kata-deploy System

# kata-deploy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [docs/Documentation-Requirements.md](docs/Documentation-Requirements.md)
- [docs/helm-configuration.md](docs/helm-configuration.md)
- [docs/runtime-configuration.md](docs/runtime-configuration.md)
- [mkdocs.yaml](mkdocs.yaml)
- [tests/functional/kata-deploy/gha-run.sh](tests/functional/kata-deploy/gha-run.sh)
- [tests/functional/kata-deploy/kata-deploy-custom-runtimes.bats](tests/functional/kata-deploy/kata-deploy-custom-runtimes.bats)
- [tests/functional/kata-deploy/kata-deploy-scheduling.bats](tests/functional/kata-deploy/kata-deploy-scheduling.bats)
- [tests/functional/kata-deploy/kata-deploy.bats](tests/functional/kata-deploy/kata-deploy.bats)
- [tests/functional/kata-deploy/lib/helm-deploy.bash](tests/functional/kata-deploy/lib/helm-deploy.bash)
- [tests/functional/kata-deploy/run-kata-deploy-tests.sh](tests/functional/kata-deploy/run-kata-deploy-tests.sh)
- [tools/packaging/kata-deploy/binary/Cargo.toml](tools/packaging/kata-deploy/binary/Cargo.toml)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs](tools/packaging/kata-deploy/binary/src/artifacts/install.rs)
- [tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs](tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs)
- [tools/packaging/kata-deploy/binary/src/config.rs](tools/packaging/kata-deploy/binary/src/config.rs)
- [tools/packaging/kata-deploy/binary/src/k8s/client.rs](tools/packaging/kata-deploy/binary/src/k8s/client.rs)
- [tools/packaging/kata-deploy/binary/src/main.rs](tools/packaging/kata-deploy/binary/src/main.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs](tools/packaging/kata-deploy/binary/src/runtime/containerd.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/crio.rs](tools/packaging/kata-deploy/binary/src/runtime/crio.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/lifecycle.rs](tools/packaging/kata-deploy/binary/src/runtime/lifecycle.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/manager.rs](tools/packaging/kata-deploy/binary/src/runtime/manager.rs)
- [tools/packaging/kata-deploy/binary/src/utils/dbus.rs](tools/packaging/kata-deploy/binary/src/utils/dbus.rs)
- [tools/packaging/kata-deploy/binary/src/utils/logging.rs](tools/packaging/kata-deploy/binary/src/utils/logging.rs)
- [tools/packaging/kata-deploy/binary/src/utils/mod.rs](tools/packaging/kata-deploy/binary/src/utils/mod.rs)
- [tools/packaging/kata-deploy/binary/src/utils/system.rs](tools/packaging/kata-deploy/binary/src/utils/system.rs)
- [tools/packaging/kata-deploy/binary/src/utils/systemd.rs](tools/packaging/kata-deploy/binary/src/utils/systemd.rs)
- [tools/packaging/kata-deploy/binary/src/utils/toml.rs](tools/packaging/kata-deploy/binary/src/utils/toml.rs)
- [tools/packaging/kata-deploy/binary/src/utils/yaml.rs](tools/packaging/kata-deploy/binary/src/utils/yaml.rs)
- [tools/packaging/kata-deploy/helm-chart/Makefile](tools/packaging/kata-deploy/helm-chart/Makefile)
- [tools/packaging/kata-deploy/helm-chart/README.md](tools/packaging/kata-deploy/helm-chart/README.md)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/.helmignore](tools/packaging/kata-deploy/helm-chart/kata-deploy/.helmignore)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/Chart.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/Chart.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-cleanup-rbac-job.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-cleanup-rbac-job.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy-install-job.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy-install-job.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy-job-templates.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy-job-templates.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-monitor.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-monitor.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-rbac.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-rbac.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/verification-job.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/verification-job.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-gpu.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-gpu.values.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-tee.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-tee.values.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml)
- [tools/packaging/kata-deploy/job-dispatcher/Cargo.toml](tools/packaging/kata-deploy/job-dispatcher/Cargo.toml)
- [tools/packaging/kata-deploy/job-dispatcher/src/job.rs](tools/packaging/kata-deploy/job-dispatcher/src/job.rs)
- [tools/packaging/kata-deploy/job-dispatcher/src/main.rs](tools/packaging/kata-deploy/job-dispatcher/src/main.rs)
- [tools/packaging/kata-deploy/local-build/kata-deploy-build-and-upload-helm-chart.sh](tools/packaging/kata-deploy/local-build/kata-deploy-build-and-upload-helm-chart.sh)

</details>



## Purpose and Scope

The `kata-deploy` system provides a standardized method for deploying Kata Containers in Kubernetes environments. It automates the installation of Kata Containers binaries, configuration files, and virtual machine artifacts on Kubernetes nodes, configures container runtimes (containerd or CRI-O), creates appropriate `RuntimeClass` objects, and handles cleanup when Kata Containers components need to be removed.

This system has evolved from a shell-script-based installer to a robust Rust-based binary combined with a comprehensive Helm chart for lifecycle management.

## Architecture Overview

The `kata-deploy` system consists of several key components that work together to deploy and manage Kata Containers within a Kubernetes cluster.

```mermaid
flowchart TD
    subgraph "Kubernetes Control Plane"
        Helm["Helm Chart / Manifests"]
        RBAC["RBAC Resources<br/>ServiceAccount, ClusterRole"]
        RuntimeClasses["RuntimeClass Resources<br/>(kata-qemu, kata-clh, etc.)"]
    end
    
    subgraph "Kubernetes Node (DaemonSet Pod)"
        Binary["kata-deploy Rust Binary<br/>/usr/bin/kata-deploy"]
        Artifacts["Kata Artifacts Bundle<br/>/opt/kata-artifacts"]
        NFD["Node Feature Discovery<br/>(Optional Dependency)"]
    end
    
    subgraph "Host Filesystem"
        HostBin["Kata Binaries<br/>/opt/kata/bin"]
        HostConfig["Kata Configurations<br/>/opt/kata/share/defaults"]
        RuntimeConfig["Runtime Configuration<br/>/etc/containerd/config.toml<br/>/etc/crio/crio.conf.d/"]
    end
    
    Helm --> |"Deploys"| Binary
    Binary --> |"1. Install Artifacts"| HostBin
    Binary --> |"2. Configure Runtime"| RuntimeConfig
    Binary --> |"3. Create/Update"| RuntimeClasses
    Binary --> |"4. Label Node"| NFD
```

Sources:
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml:137-140]()
- [tools/packaging/kata-deploy/binary/src/main.rs:1-100]()
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:74-121]()

## Key Components

### The Rust Installer Binary
The core logic of `kata-deploy` is implemented in a Rust binary located at `tools/packaging/kata-deploy/binary`. This binary replaces the legacy shell scripts to provide better error handling, concurrency, and platform support.

Key modules include:
- **`artifacts::install`**: Handles the physical copying of binaries from the container image to the host and sets up directory structures [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:74-121]().
- **`runtime::containerd`**: Manages `containerd` configuration, supporting both legacy `config.toml` edits and modern `config.d` drop-ins [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs:158-162]().
- **`runtime::crio`**: Manages CRI-O configuration via drop-in files in `/etc/crio/crio.conf.d/`.
- **`k8s::runtimeclasses`**: Interacts with the Kubernetes API to ensure `RuntimeClass` objects match the installed shims [tools/packaging/kata-deploy/binary/src/k8s/runtimeclasses.rs:1-50]().

### Helm Chart
The Helm chart provides a high-level interface for configuring the deployment. It manages:
- **Architecture Detection**: Automatically selects the correct shims and default hypervisors based on the node architecture [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl:107-141]().
- **NFD Integration**: If `node-feature-discovery` is enabled, it adds node affinity rules to the `RuntimeClass` to ensure pods only land on nodes with hardware virtualization (VMX/SVM) enabled [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml:64-130]().
- **Confidential Containers (CoCo)**: Configures specialized shims for TDX, SNP, and SE [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml:36-55]().

### Mapping Code Entities to System Functions

The following diagram bridges the high-level installation steps to specific Rust functions and constants in the codebase.

```mermaid
flowchart LR
    subgraph "Rust Binary Logic"
        Install["install_artifacts()"]
        Remove["remove_artifacts()"]
        
        subgraph "Internal Functions"
            ExtractTarballs["extract_component_tarballs()"]
            InstallVersions["install_versions_yaml()"]
            SetExecPerms["set_executable_permissions()"]
            ConfigureShim["configure_shim_config()"]
            InstallCustomRuntimes["install_custom_runtime_configs()"]
            SetupNFD["nfd::setup_nfd_rules()"]
            UpdateRuntimeClassesNFD["runtimeclasses::update_existing_runtimeclasses_for_nfd()"]
        end
    end

    subgraph "Constants & Config"
        AllShims["ALL_SHIMS (const)"]
        DefaultDir["DEFAULT_KATA_INSTALL_DIR"]
    end

    Install --> ExtractTarballs
    Install --> InstallVersions
    Install --> SetExecPerms
    Install --> ConfigureShim
    Install --> InstallCustomRuntimes
    Install --> SetupNFD
    Install --> UpdateRuntimeClassesNFD
    
    ConfigureShim -.-> AllShims
    ExtractTarballs -.-> DefaultDir
```

Sources:
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:19-42]() (ALL_SHIMS)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:74-121]() (install_artifacts)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:108]() (extract_component_tarballs)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:109]() (install_versions_yaml)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:111]() (set_executable_permissions)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:114]() (configure_shim_config)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:119]() (install_custom_runtime_configs)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:123]() (nfd::setup_nfd_rules)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:125]() (runtimeclasses::update_existing_runtimeclasses_for_nfd)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:123-145]() (remove_artifacts)
- [tools/packaging/kata-deploy/binary/src/config.rs:131]() (DEFAULT_KATA_INSTALL_DIR)

## Deployment Workflow

The `kata-deploy` system follows a defined sequence to prepare a node for Kata Containers.

```mermaid
sequenceDiagram
    participant K8s as Kubernetes API
    participant DS as kata-deploy DaemonSet
    participant Bin as kata-deploy Binary
    participant Runtime as Container Runtime (containerd/CRI-O)

    K8s->>DS: Schedule Pod
    DS->>Bin: Execute "kata-deploy install"
    Bin->>Bin: install_artifacts() to host /opt/kata
    Bin->>Bin: write_common_drop_ins()
    Note right of Bin: Generates 10-installation-prefix.toml, etc.
    Bin->>Runtime: configure_containerd_runtime()
    Note right of Runtime: Updates plugins."io.containerd.grpc.v1.cri".containerd.runtimes
    Bin->>K8s: update_existing_runtimeclasses_for_nfd()
    Bin->>Runtime: Signal Restart (if configured)
    Bin->>K8s: Update Node Labels
```

Sources:
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:156-202]() (write_common_drop_ins)
- [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs:89-156]() (write_containerd_runtime_config)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:126]() (NFD update)

## Supported Configuration Options

### Shim and Hypervisor Selection
`kata-deploy` supports a wide array of shims. The list is defined in the binary and can be filtered via the Helm `values.yaml`.

| Shim Name | Hypervisor | Architecture Support |
|-----------|------------|----------------------|
| `qemu` | QEMU | amd64, arm64, s390x, ppc64le |
| `clh` | Cloud Hypervisor | amd64, arm64 |
| `dragonball` | Dragonball | amd64, arm64 |
| `fc` | Firecracker | amd64, arm64 |
| `qemu-runtime-rs` | QEMU (Rust Shim) | amd64, arm64, s390x |

Sources:
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:19-42]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:78-134]()

### Snapshotter Management
The system can configure specialized snapshotters (like `nydus` or `erofs`) per-shim. This is critical for features like image pre-fetching or storage-optimized booting.

```mermaid
flowchart TD
    subgraph "Snapshotter Configuration"
        Mapping["snapshotter_handler_mapping_for_arch (Config)"]
        Value["shim_name:snapshotter_name"]
        BinaryLogic["configure_containerd_runtime()"]
    end
    
    Mapping --> |"Generates String"| Value
    Value --> |"Parsed by"| BinaryLogic
    BinaryLogic --> |"Sets TOML"| Cfg[".plugins.io.containerd.cri.v1.runtime.containerd.runtimes.kata-shim.snapshotter"]
```

Sources:
- [tools/packaging/kata-deploy/binary/src/config.rs:173]() (snapshotter_handler_mapping_for_arch)
- [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs:127-154]()

## Runtime Configuration Details

### containerd Configuration (v2 vs v3)
The installer detects the `containerd` configuration version to apply the correct TOML paths. For `version = 3`, it handles the split between the runtime and images plugins [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs:40-51]().

If `version = 3` is detected:
1. It configures the runtime under `io.containerd.cri.v1.runtime` [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs:29]().
2. It configures the snapshotter mapping under `io.containerd.cri.v1.images` to ensure correct image pulling [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs:142-152]().

### Custom Runtimes
Users can define `custom_runtimes` in the configuration. These receive isolated directories under `share/defaults/kata-containers/custom-runtimes/{handler}/` and inherit standard drop-in configurations (prefix, debug, kernel params) [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:194-203]().

### Deployment Modes (DaemonSet vs Job)
The `kata-deploy` Helm chart supports two deployment modes, configurable via the `deploymentMode` value in `values.yaml` [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:25]():

- **`daemonset` (default)**: A long-running `kata-deploy` DaemonSet pod is deployed on each matching node. This pod installs Kata Containers and keeps it configured. Upon pod termination (e.g., during `helm uninstall`), it reverts the installation. This is the traditional deployment method [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:2-4]().
- **`job`**: This mode introduces a dispatcher Job (`kata-deploy-job-dispatcher`) that runs as a `post-install`/`post-upgrade` hook. This dispatcher dynamically enumerates selected nodes and creates a separate, node-pinned install Job for each. Each per-node Job executes a staged installation pipeline using `initContainers` and then exits. For uninstallation, a `pre-delete` dispatcher runs a reverse cleanup pipeline. This mode avoids a continuously running privileged component on each node [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:5-10]().

The `job` mode's dispatcher is designed to scale better than Helm-rendered per-node Jobs by keeping the Helm release size small and guaranteeing one Job per node, even with parallelism constraints [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:12-17]().

The staged installation pipeline for the `job` mode consists of:
1. **`install-stage-host-check`**: Validates host prerequisites without mutation [tools/packaging/kata-deploy/binary/src/main.rs:61-64]().
2. **`install-stage-artifacts`**: Installs Kata artifacts and configures snapshotters [tools/packaging/kata-deploy/binary/src/main.rs:66-69]().
3. **`install-stage-cri`**: Writes CRI drop-ins, restarts the runtime, and waits for node readiness [tools/packaging/kata-deploy/binary/src/main.rs:71-73]().
4. **`install-stage-label`**: Applies the `katacontainers.io/kata-runtime` node label [tools/packaging/kata-deploy/binary/src/main.rs:75-77]().

The cleanup stages mirror this process in reverse: `cleanup-stage-unlabel`, `cleanup-stage-revert-cri`, and `cleanup-stage-remove-artifacts` [tools/packaging/kata-deploy/binary/src/main.rs:79-86]().

## Build and Packaging

The `kata-deploy` image is built using a multi-stage Dockerfile:
1. **`nydus-binary-downloader`**: Pulls Nydus components [tools/packaging/kata-deploy/Dockerfile:8-23]().
2. **`rust-builder`**: Compiles the `kata-deploy` Rust binary using `musl` for static linking on amd64/arm64 [tools/packaging/kata-deploy/Dockerfile:26-108]().
3. **`artifact-extractor`**: Unpacks the core Kata static binaries (built by the CI/CD pipeline) [tools/packaging/kata-deploy/Dockerfile:110-121]().
4. **`runtime-assembler`**: Uses `ldd` to collect necessary system libraries (like `nsenter`) for architectures that don't support fully static `musl` builds (ppc64le, s390x) [tools/packaging/kata-deploy/Dockerfile:125-190]().

Sources:
- [tools/packaging/kata-deploy/Dockerfile:1-205]()

---

# Page: Kubernetes Integration

# Kubernetes Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-kata-monitor-k8s-tests.yaml](.github/workflows/run-kata-monitor-k8s-tests.yaml)
- [docs/Developer-Guide.md](docs/Developer-Guide.md)
- [docs/Upgrading.md](docs/Upgrading.md)
- [docs/design/composable-vm-images.md](docs/design/composable-vm-images.md)
- [docs/design/virtualization.md](docs/design/virtualization.md)
- [docs/how-to/containerd-kata.md](docs/how-to/containerd-kata.md)
- [docs/how-to/how-to-import-kata-logs-with-fluentd.md](docs/how-to/how-to-import-kata-logs-with-fluentd.md)
- [docs/how-to/how-to-run-kata-containers-with-SE-VMs.md](docs/how-to/how-to-run-kata-containers-with-SE-VMs.md)
- [docs/how-to/how-to-use-kata-containers-with-firecracker.md](docs/how-to/how-to-use-kata-containers-with-firecracker.md)
- [docs/how-to/how-to-use-seccomp-with-runtime-rs.md](docs/how-to/how-to-use-seccomp-with-runtime-rs.md)
- [docs/how-to/how-to-use-virtio-fs-with-kata.md](docs/how-to/how-to-use-virtio-fs-with-kata.md)
- [docs/hypervisors.md](docs/hypervisors.md)
- [docs/install/README.md](docs/install/README.md)
- [docs/install/minikube-installation-guide.md](docs/install/minikube-installation-guide.md)
- [docs/threat-model/threat-model-boundaries.svg](docs/threat-model/threat-model-boundaries.svg)
- [docs/threat-model/threat-model.md](docs/threat-model/threat-model.md)
- [docs/use-cases/using-Intel-QAT-and-kata.md](docs/use-cases/using-Intel-QAT-and-kata.md)
- [docs/use-cases/using-Intel-SGX-and-kata.md](docs/use-cases/using-Intel-SGX-and-kata.md)
- [docs/use-cases/using-SRIOV-and-kata.md](docs/use-cases/using-SRIOV-and-kata.md)
- [src/runtime-rs/config/configuration-qemu-nvidia-cpu-runtime-rs.toml.in](src/runtime-rs/config/configuration-qemu-nvidia-cpu-runtime-rs.toml.in)
- [src/runtime/README.md](src/runtime/README.md)
- [src/runtime/config/configuration-qemu-nvidia-cpu.toml.in](src/runtime/config/configuration-qemu-nvidia-cpu.toml.in)
- [src/runtime/virtcontainers/README.md](src/runtime/virtcontainers/README.md)
- [tests/functional/kata-monitor/gha-run.sh](tests/functional/kata-monitor/gha-run.sh)
- [tests/functional/kata-monitor/kata-monitor-tests.sh](tests/functional/kata-monitor/kata-monitor-tests.sh)
- [tests/functional/kata-monitor/kata-monitor.bats](tests/functional/kata-monitor/kata-monitor.bats)
- [tests/functional/kata-monitor/run-kata-monitor-helm-tests.sh](tests/functional/kata-monitor/run-kata-monitor-helm-tests.sh)
- [tests/integration/cri-containerd/gha-run.sh](tests/integration/cri-containerd/gha-run.sh)
- [tests/integration/cri-containerd/integration-tests.sh](tests/integration/cri-containerd/integration-tests.sh)
- [tests/integration/kubernetes/k8s-nvidia-numa.bats](tests/integration/kubernetes/k8s-nvidia-numa.bats)
- [tests/integration/kubernetes/lib.sh](tests/integration/kubernetes/lib.sh)
- [tests/integration/nydus/gha-run.sh](tests/integration/nydus/gha-run.sh)
- [tests/integration/nydus/nydus-container.yaml](tests/integration/nydus/nydus-container.yaml)
- [tests/integration/nydus/nydus-sandbox.yaml](tests/integration/nydus/nydus-sandbox.yaml)
- [tests/integration/nydus/nydus_tests.sh](tests/integration/nydus/nydus_tests.sh)
- [tests/integration/nydus/nydusd-config.json](tests/integration/nydus/nydusd-config.json)
- [tests/integration/nydus/snapshotter-config.toml](tests/integration/nydus/snapshotter-config.toml)
- [tools/osbuilder/rootfs-builder/README.md](tools/osbuilder/rootfs-builder/README.md)
- [tools/packaging/guest-image/build_se_image.sh](tools/packaging/guest-image/build_se_image.sh)
- [tools/packaging/guest-image/lib_se.sh](tools/packaging/guest-image/lib_se.sh)
- [tools/packaging/kata-deploy/local-build/kata-release-tarball-inputs.sh](tools/packaging/kata-deploy/local-build/kata-release-tarball-inputs.sh)
- [tools/packaging/kata-deploy/shim-components.json](tools/packaging/kata-deploy/shim-components.json)
- [tools/packaging/kernel/README.md](tools/packaging/kernel/README.md)
- [tools/packaging/static-build/qemu/Makefile](tools/packaging/static-build/qemu/Makefile)
- [tools/packaging/static-build/qemu/build-static-qemu-flavour.sh](tools/packaging/static-build/qemu/build-static-qemu-flavour.sh)
- [utils/README.md](utils/README.md)

</details>



This page explains how Kata Containers integrates with Kubernetes, focusing on the `kata-deploy` system, RuntimeClass abstractions, container runtime (CRI) configuration, and advanced storage/snapshotter setups.

## 1. Integration Overview

Kata Containers integrates with Kubernetes via the Container Runtime Interface (CRI). The integration allows Kubernetes to manage hardware-isolated pods as Virtual Machines.

```mermaid
flowchart TD
    subgraph "Kubernetes Control Plane"
        K8sAPI["kube-apiserver"]
        RC["RuntimeClass Object"]
    end

    subgraph "Kubernetes Worker Node"
        Kubelet["kubelet"]
        
        subgraph "CRI Runtime Space"
            CRI["containerd / CRI-O"]
            Shim["containerd-shim-kata-v2"]
        end

        subgraph "Kata VM Space"
            VMM["Hypervisor (QEMU/CLH/Dragonball)"]
            Guest["Guest VM"]
            Agent["kata-agent (RPC Server)"]
        end
    end

    K8sAPI -.-> RC
    Kubelet -- "CRI gRPC" --> CRI
    CRI -- "Load Handler" --> Shim
    Shim -- "Start VM" --> VMM
    VMM --> Guest
    Guest --> Agent
    
    RC -- "spec.handler" --> CRI
```

Sources:
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml:1-50]()
- [tests/integration/kubernetes/gha-run.sh:26-31]()

## 2. RuntimeClasses and Handlers

Kubernetes uses `RuntimeClass` objects to determine which container runtime configuration to use for a specific pod. Kata Containers supports multiple VMMs and configurations through distinct handlers.

### 2.1 Standard RuntimeClasses
The `kata-deploy` system automatically generates several RuntimeClasses based on the enabled shims.

| RuntimeClass Name | VMM Handler | Target Hypervisor |
|-------------------|-------------|-------------------|
| `kata-qemu` | `kata-qemu` | QEMU (Default) |
| `kata-clh` | `kata-clh` | Cloud Hypervisor |
| `kata-dragonball` | `kata-dragonball` | Dragonball (Library VMM) |
| `kata-fc` | `kata-fc` | Firecracker |
| `kata-runtime-rs` | `kata-qemu-runtime-rs` | Rust-based Runtime (QEMU) |

Sources:
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:78-134]()
- [tests/integration/kubernetes/run_kubernetes_tests.sh:44-107]()

### 2.2 Pod Specification
To request Kata Containers, the `runtimeClassName` field must be set in the Pod spec:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: secure-workload
spec:
  runtimeClassName: kata-qemu
  containers:
  - name: nginx
    image: nginx
```

Sources:
- [tests/integration/kubernetes/setup.sh:67-72]()

## 3. Container Runtime Configuration

The integration requires configuring the underlying CRI (containerd or CRI-O) to map handlers to the `containerd-shim-kata-v2` binary and specific configuration files.

### 3.1 containerd Integration
For `containerd`, handlers are defined under `plugins."io.containerd.grpc.v1.cri".containerd.runtimes`. Kata uses the `io.containerd.kata.v2` runtime type.

```mermaid
classDiagram
    class ContainerdConfig {
        +String runtime_type
        +String runtime_path
        +String ConfigPath
        +Boolean privileged_without_host_devices
    }
    class KataShimV2 {
        <<Binary>>
        /opt/kata/bin/containerd-shim-kata-v2
    }
    ContainerdConfig --> KataShimV2 : calls
```
The `containerd` configuration can be dynamically updated, for example, to enable specific snapshotters. The `configure_devmapper` function in `tests/integration/kubernetes/gha-run.sh` demonstrates how `tomlq` is used to modify the `containerd` configuration file (`/etc/containerd/config.toml` or `/var/lib/rancher/k3s/agent/etc/containerd/config.toml.tmpl`) to include `devmapper` settings [tests/integration/kubernetes/gha-run.sh:101-114]().

Sources:
- [tests/integration/kubernetes/gha-run.sh:80-115]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:61-68]()
- [tests/integration/cri-containerd/integration-tests.sh:108-171]()

### 3.2 CRI-O Integration
In `CRI-O`, Kata is configured as a `vm` runtime type, allowing the runtime to handle VM-specific lifecycle requirements like memory overhead and resource labeling.

Sources:
- [tests/integration/kubernetes/gha-run.sh:80-115]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:61-68]()

## 4. Snapshotter Integration

Kata Containers supports advanced snapshotters to optimize image management, especially for Confidential Containers (CoCo) where guest-side image pulling is often required.

### 4.1 Supported Snapshotters
- **Nydus**: An accelerated container image service providing on-demand data pulling. Nydus is often used with confidential containers, where `PULL_TYPE` is set to `guest-pull` [tests/integration/kubernetes/gha-run.sh:201](). The `nydus_tests.sh` script configures `containerd` to use the `nydus` snapshotter and sets `shared_fs = "virtio-fs-nydus"` in the Kata configuration [tests/integration/nydus/nydus_tests.sh:123-130]().
- **Devmapper**: Required for certain VMMs like Firecracker that do not support filesystem-based sharing (virtio-fs). The `configure_devmapper` function handles its setup [tests/integration/kubernetes/gha-run.sh:41-150]().
- **EROFS**: Used for read-only rootfs optimizations. The `EROFS_SNAPSHOTTER_MODE` and `EROFS_MERGE_MODE` environment variables control its behavior [tests/gha-run-k8s-common.sh:45-46]().

### 4.2 Configuration Flow
The snapshotter is configured at the CRI level. For example, setting up `devmapper` involves creating a thin pool and updating the containerd `config.toml`.

```bash
# Example devmapper setup logic in Kata tests
sudo dmsetup create contd-thin-pool \
    --table "0 20971520 thin-pool /dev/loop21 /dev/loop20 512 32768 1 skip_block_zeroing"
```
The `configure_snapshotter` function orchestrates the setup of different snapshotters based on the `SNAPSHOTTER` environment variable [tests/integration/kubernetes/gha-run.sh:152-161]().

Sources:
- [tests/integration/kubernetes/gha-run.sh:41-77]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:43-44]()
- [tests/integration/kubernetes/gha-run.sh:197-199]()
- [tests/integration/kubernetes/gha-run.sh:152-161]()
- [tests/gha-run-k8s-common.sh:45-46]()
- [tests/integration/nydus/nydus_tests.sh:123-130]()

## 5. Multi-Distribution Support

Kata Containers supports a wide variety of Kubernetes distributions and host Operating Systems.

### 5.1 Kubernetes Flavors
The integration logic accounts for path differences across distributions:
- **k3s/RKE2**: Uses `/var/lib/rancher/k3s/agent/etc/containerd/config.toml.tmpl` [tests/integration/kubernetes/gha-run.sh:80-81]().
- **k0s**: Uses `/var/lib/k0s/kubelet` [tests/integration/kubernetes/tests_common.sh:125-127]().
- **Vanilla/kubeadm**: Uses `/etc/containerd/config.toml` [tests/integration/kubernetes/gha-run.sh:83-84]().

### 5.2 Host OS Specializations
- **CBL-Mariner (Azure Linux)**: Supports `KataVmIsolation` for AKS [tests/gha-run-k8s-common.sh:164]().
- **Ubuntu/CentOS**: Standard support for QEMU and Cloud Hypervisor.

Sources:
- [tests/gha-run-k8s-common.sh:158]()
- [tests/integration/kubernetes/tests_common.sh:111-124]()
- [tests/integration/kubernetes/gha-run.sh:80-87]()

## 6. Confidential Containers (CoCo) Integration

For Confidential Computing, the integration extends to include Attestation Services and specialized Guest Pulling.

### 6.1 TEE RuntimeClasses
Specialized handlers enable Trusted Execution Environments (TEE):
- `qemu-tdx`: Intel Trust Domain Extensions.
- `qemu-snp`: AMD SEV-SNP.
- `qemu-se`: IBM Secure Execution (s390x). The `build_se_image.sh` script is used to build the Secure Execution image, which can be either a standalone confidential image or a composable one using a standard initrd [tools/packaging/guest-image/build_se_image.sh:67-72]().

The `run-k8s-tests-on-tee` job in the CI workflow explicitly tests these VMMs [tests/integration/kubernetes/gha-run.sh:197-201](), [tests/integration/kubernetes/tests_common.sh:83-91](), [.github/workflows/run-kata-coco-tests.yaml:62-68]().

### 6.2 Key Broker Service (KBS)
When `KBS=true` is set, the integration deploys a KBS to handle attestation evidence and provide secrets (like filesystem encryption keys) to the guest. The `deploy_coco_kbs` function handles the deployment of the KBS in Kubernetes [tests/integration/kubernetes/gha-run.sh:178-179]().

```mermaid
sequenceDiagram
    participant K8s as Kubernetes
    participant Shim as Kata Shim
    participant Guest as Guest VM (TEE)
    participant KBS as Key Broker Service

    K8s->>Shim: Create Pod (RuntimeClass: kata-qemu-tdx)
    Shim->>Guest: Boot TEE VM
    Guest->>KBS: Request Secret (with Attestation Evidence)
    KBS->>KBS: Verify Evidence
    KBS-->>Guest: Return Secret (e.g., Image Decryption Key)
```

Sources:
- [tests/integration/kubernetes/gha-run.sh:161-163]()
- [tests/integration/kubernetes/tests_common.sh:83-91]()
- [.github/workflows/run-kata-coco-tests.yaml:62-68]()
- [tests/integration/kubernetes/gha-run.sh:178-179]()
- [tools/packaging/guest-image/build_se_image.sh:67-72]()

## 7. Policy Enforcement

In Kubernetes, Kata can enforce an "Agent Policy" which restricts the actions the `kata-agent` can perform inside the VM (e.g., forbidding `exec` or specific volume mounts).

- **genpolicy tool**: Used to generate OPA (Open Policy Agent) policies from Kubernetes YAML files. The `AUTO_GENERATE_POLICY` environment variable can enable this feature [tests/integration/kubernetes/setup.sh:13](), [tests/integration/kubernetes/tests_common.sh:83-85]().
- **Annotations**: The policy is often passed via pod annotations like `io.katacontainers.config.agent.policy`. The `add_annotations_to_yaml` function demonstrates how annotations are added to Kubernetes resources [tests/integration/kubernetes/setup.sh:58-105]().

Sources:
- [tests/integration/kubernetes/tests_common.sh:168-184]()
- [tests/integration/kubernetes/setup.sh:13-15]()
- [tests/integration/kubernetes/setup.sh:43-53]()
- [tests/integration/kubernetes/setup.sh:58-105]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/mkdocs-docs/SKILL.md](.claude/skills/mkdocs-docs/SKILL.md)
- [.github/workflows/basic-ci-amd64.yaml](.github/workflows/basic-ci-amd64.yaml)
- [.github/workflows/basic-ci-s390x.yaml](.github/workflows/basic-ci-s390x.yaml)
- [.github/workflows/build-checks-preview-riscv64.yaml](.github/workflows/build-checks-preview-riscv64.yaml)
- [.github/workflows/build-checks.yaml](.github/workflows/build-checks.yaml)
- [.github/workflows/darwin-tests.yaml](.github/workflows/darwin-tests.yaml)
- [.github/workflows/gatekeeper-skipper.yaml](.github/workflows/gatekeeper-skipper.yaml)
- [.github/workflows/gatekeeper.yaml](.github/workflows/gatekeeper.yaml)
- [.github/workflows/govulncheck.yaml](.github/workflows/govulncheck.yaml)
- [.github/workflows/run-cri-containerd-tests.yaml](.github/workflows/run-cri-containerd-tests.yaml)
- [.github/workflows/run-k8s-tests-on-free-runner.yaml](.github/workflows/run-k8s-tests-on-free-runner.yaml)
- [.github/workflows/run-k8s-tests-on-nvidia-cpu-arm64.yaml](.github/workflows/run-k8s-tests-on-nvidia-cpu-arm64.yaml)
- [.github/workflows/run-kata-monitor-tests.yaml](.github/workflows/run-kata-monitor-tests.yaml)
- [.github/workflows/static-checks.yaml](.github/workflows/static-checks.yaml)
- [ci/darwin-test.sh](ci/darwin-test.sh)
- [tests/common.bash](tests/common.bash)
- [tests/functional/vfio-ap/Dockerfile](tests/functional/vfio-ap/Dockerfile)
- [tests/functional/vfio-ap/run.sh](tests/functional/vfio-ap/run.sh)
- [tests/functional/vfio-ap/sandbox-config.json](tests/functional/vfio-ap/sandbox-config.json)
- [tests/govulncheck-runner.sh](tests/govulncheck-runner.sh)
- [tests/install_rust.sh](tests/install_rust.sh)
- [tests/integration/docker/gha-run.sh](tests/integration/docker/gha-run.sh)
- [tests/integration/nerdctl/gha-run.sh](tests/integration/nerdctl/gha-run.sh)
- [tests/stability/agent_stability_test.sh](tests/stability/agent_stability_test.sh)
- [tests/stability/cassandra_stress.sh](tests/stability/cassandra_stress.sh)
- [tests/stability/gha-run.sh](tests/stability/gha-run.sh)
- [tests/stability/soak_parallel_rm.sh](tests/stability/soak_parallel_rm.sh)
- [tests/stability/stressng.sh](tests/stability/stressng.sh)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-cpu.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-cpu.values.yaml)
- [tools/testing/gatekeeper/jobs.py](tools/testing/gatekeeper/jobs.py)
- [tools/testing/gatekeeper/required-tests.yaml](tools/testing/gatekeeper/required-tests.yaml)
- [tools/testing/gatekeeper/skips.py](tools/testing/gatekeeper/skips.py)

</details>





This document provides an overview of the Kata Containers testing framework, designed to validate functionality, ensure compatibility across multiple architectures and hypervisors, and measure performance. The framework spans static analysis, unit tests, integration tests (Kubernetes and CRI), and performance metrics.

## Overview of Testing Framework

The Kata Containers testing framework is composed of several key components that provide comprehensive validation. These include common shell utilities, integration tests focused on Kubernetes and CRI-containerd, performance/metrics tests, and a robust CI/CD pipeline integrated with GitHub Actions and OpenShift CI.

```mermaid
graph TD
    subgraph "Testing Framework"
        CommonUtils["Common Utilities<br/>tests/common.bash"]
        K8sCommon["K8s Common Functions<br/>tests/integration/kubernetes/tests_common.sh"]
        
        subgraph "Integration Suites"
            K8sTests["Kubernetes BATS Tests<br/>tests/integration/kubernetes/"]
            CRITests["CRI-containerd Tests<br/>tests/integration/cri-containerd/"]
            DockerTests["Docker Tests<br/>tests/integration/docker/"]
            NerdctlTests["Nerdctl Tests<br/>tests/integration/nerdctl/"]
            NydusTests["Nydus Tests<br/>tests/integration/nydus/"]
            StabilityTests["Stability & Stress Tests<br/>tests/stability/"]
            KataMonitorTests["Kata Monitor Tests<br/>tests/functional/kata-monitor/"]
            VfioApTests["VFIO-AP Tests<br/>tests/functional/vfio-ap/"]
        end
        
        subgraph "Metrics & Performance"
            MetricsTests["Performance Tests<br/>tests/metrics/"]
            Checkmetrics["Checkmetrics Tool<br/>cmd/checkmetrics/"]
        end
        
        subgraph "CI/CD Orchestration"
            GHA["GitHub Actions<br/>.github/workflows/"]
            GHARunK8s["K8s GHA Runner<br/>tests/integration/kubernetes/gha-run.sh"]
            GHARunCRI["CRI GHA Runner<br/>tests/integration/cri-containerd/gha-run.sh"]
            GHARunDocker["Docker GHA Runner<br/>tests/integration/docker/gha-run.sh"]
            GHARunNerdctl["Nerdctl GHA Runner<br/>tests/integration/nerdctl/gha-run.sh"]
            GHARunNydus["Nydus GHA Runner<br/>tests/integration/nydus/gha-run.sh"]
            GHARunKataMonitor["Kata Monitor GHA Runner<br/>tests/functional/kata-monitor/gha-run.sh"]
            GHARunVfioAp["VFIO-AP GHA Runner<br/>tests/functional/vfio-ap/run.sh"]
        end
        
        CommonUtils --> IntegrationSuites
        K8sCommon --> K8sTests
        GHARunK8s --> K8sTests
        GHARunCRI --> CRITests
        GHARunDocker --> DockerTests
        GHARunNerdctl --> NerdctlTests
        GHARunNydus --> NydusTests
        GHARunKataMonitor --> KataMonitorTests
        GHARunVfioAp --> VfioApTests

        GHA --> GHARunK8s
        GHA --> GHARunCRI
        GHA --> GHARunDocker
        GHA --> GHARunNerdctl
        GHA --> GHARunNydus
        GHA --> GHARunKataMonitor
        GHA --> GHARunVfioAp

        MetricsTests --> Checkmetrics
    end
```

Sources:
- [tests/common.bash:1-20]()
- [tests/integration/kubernetes/tests_common.sh:1-12]()
- [tests/integration/kubernetes/gha-run.sh:1-20]()
- [tests/integration/cri-containerd/gha-run.sh:1-16]()
- [tests/integration/docker/gha-run.sh:1-16]()
- [tests/integration/nerdctl/gha-run.sh:1-16]()
- [tests/integration/nydus/gha-run.sh:1-16]()
- [tests/functional/kata-monitor/gha-run.sh:1-16]()
- [tests/functional/vfio-ap/run.sh:1-16]()
- [.github/workflows/basic-ci-amd64.yaml:1-20]()
- [.github/workflows/run-kata-monitor-tests.yaml:1-23]()

## Common Testing Utilities

The framework provides shared utilities in `tests/common.bash` and `tests/integration/kubernetes/tests_common.sh` to standardize environment setup, container management, and diagnostic reporting.

### Key Common Utilities

| Function | Purpose | Location |
|----------|---------|----------|
| `die` | Prints an error message and exits with status 1. | [tests/common.bash:38-70]() |
| `warn` | Prints a warning message. | [tests/common.bash:72-75]() |
| `info` | Prints an informational message. | [tests/common.bash:77-80]() |
| `bats_unbuffered_info` | Prints an informational message immediately, bypassing BATS buffering. | [tests/common.bash:82-86]() |
| `setup_genpolicy_registry_auth` | Configures Docker registry authentication for `genpolicy`. | [tests/common.bash:98-123]() |
| `handle_error` | Trap handler for `ERR` signal, logs command that failed. | [tests/common.bash:125-130]() |
| `kubectl_retry` | Wrapper for `kubectl` commands with retry logic. | [tests/common.bash:139-165]() |
| `waitForProcess` | Waits for a command to succeed within a timeout. | [tests/common.bash:167-180]() |
| `waitForCmdWithAbortCmd` | Waits for a command to succeed or an abort command to succeed. | [tests/common.bash:182-198]() |
| `is_a_kata_runtime` | Checks if a given string is a known Kata runtime name. | [tests/common.bash:204-210]() |
| `extract_kata_env` | Extracts Kata component versions and paths from `kata-env`. | [tests/common.bash:213-243]() |
| `setup_common` | Picks a Kata-labeled node and prepares the environment. | [tests/integration/kubernetes/tests_common.sh:53-64]() |
| `get_one_kata_node` | Identifies a worker node with `katacontainers.io/kata-runtime=true`. | [tests/integration/kubernetes/tests_common.sh:72-77]() |
| `is_coco_platform` | Detects if the current hypervisor is a TEE (TDX, SNP, etc). | [tests/integration/kubernetes/tests_common.sh:83-91]() |
| `install_bats` | Automates BATS installation on supported distributions. | [tests/integration/kubernetes/gha-run.sh:123-138]() |

Sources:
- [tests/common.bash:38-243]()
- [tests/integration/kubernetes/tests_common.sh:53-124]()
- [tests/integration/kubernetes/gha-run.sh:123-138]()

## Integration Testing

Integration testing is the core of Kata Containers validation, primarily utilizing the Bash Automated Testing System (BATS). These tests exercise the full stack from Kubernetes YAML definitions down to the hypervisor.

### Kubernetes Integration Tests
The Kubernetes suite, orchestrated by `run_kubernetes_tests.sh`, categorizes tests into "unions" based on host capabilities (e.g., `K8S_TEST_SMALL_HOST_UNION` vs `K8S_TEST_NORMAL_HOST_UNION`). It covers volumes, networking, security contexts, and confidential computing features. For details, see [Integration Tests](#5.1).

### CRI-containerd Tests
The CRI-containerd suite validates the shim v2 interface directly using `crictl` and `cri-integration` tools, bypassing the full Kubernetes control plane when necessary for faster feedback. The `tests/integration/cri-containerd/integration-tests.sh` script handles the setup and execution of these tests, including configuring `containerd` with Kata runtimes and enabling debug logging [tests/integration/cri-containerd/integration-tests.sh:52-73]().

### Docker and Nerdctl Tests
The `tests/integration/docker/gha-run.sh` and `tests/integration/nerdctl/gha-run.sh` scripts provide smoke tests for Docker and Nerdctl environments, respectively. These tests verify basic container functionality with Kata Containers, including network connectivity and multi-network configurations for Nerdctl [tests/integration/nerdctl/gha-run.sh:117-125](). Debugging information, such as Docker runtime configuration and Kata shim logs, can be dumped for diagnostics [tests/integration/docker/gha-run.sh:35-80]().

### Nydus Tests
The `tests/integration/nydus/gha-run.sh` script focuses on testing Kata Containers integration with the Nydus image service. It ensures that Kata can correctly pull and run containers using Nydus snapshotters.

### Stability and Stress Tests
The `tests/stability/gha-run.sh` script orchestrates various stability and stress tests for Kata Containers. This includes soak tests (`soak_parallel_rm.sh`), `stressng` tests (`stressng.sh`), and general scalability tests (`scability_test.sh`). These tests are crucial for identifying resource leaks, race conditions, and performance degradation under heavy load [tests/stability/gha-run.sh:47-55]().

### Kata Monitor Tests
The `tests/functional/kata-monitor/kata-monitor-tests.sh` and `tests/functional/kata-monitor/kata-monitor.bats` scripts validate the functionality of the `kata-monitor` component, which is responsible for monitoring Kata Containers' health and performance. These tests can be run against a `kata-monitor` binary or a container image [tests/functional/kata-monitor/gha-run.sh:16-23]().

### VFIO-AP Tests
The `tests/functional/vfio-ap/run.sh` script provides functional tests for VFIO-AP (Virtual Function I/O - AP) device passthrough, specifically for s390x architecture. It includes setting up mediated devices and testing both coldplug and hotplug scenarios for VFIO devices [tests/functional/vfio-ap/run.sh:56-90]().

```mermaid
sequenceDiagram
    participant GHA as "GHA Workflow"
    participant Runner as "gha-run.sh"
    participant K8s as "run_kubernetes_tests.sh"
    participant BATS as "BATS Suite"
    participant K8sCluster as "K8s Cluster (kubeadm)"

    GHA->>Runner: deploy-k8s (kubeadm)
    Runner->>K8sCluster: Deploy Kubernetes
    GHA->>Runner: deploy-kata
    Runner->>K8sCluster: Deploy Kata via kata-deploy
    GHA->>Runner: run-tests
    Runner->>K8s: Execute test union
    loop Each .bats file
        K8s->>BATS: run_bats_tests
        BATS->>K8sCluster: kubectl apply -f workload.yaml
        K8sCluster-->>BATS: Status / Logs
        BATS->>K8sCluster: kubectl delete
    end
    Runner->>GHA: report-tests
```

Sources:
- [tests/integration/kubernetes/run_kubernetes_tests.sh:30-130]()
- [tests/integration/kubernetes/gha-run.sh:165-220]()
- [tests/integration/cri-containerd/integration-tests.sh:52-73]()
- [tests/integration/docker/gha-run.sh:35-80]()
- [tests/integration/nerdctl/gha-run.sh:117-125]()
- [tests/integration/nydus/gha-run.sh:56-62]()
- [tests/stability/gha-run.sh:47-55]()
- [tests/functional/kata-monitor/gha-run.sh:16-23]()
- [tests/functional/vfio-ap/run.sh:56-90]()
- [.github/workflows/run-k8s-tests-on-free-runner.yaml:120-142]()

## Performance Testing

Performance testing ensures that Kata Containers meets its goals for low overhead and high density. The framework measures boot times, memory footprint, storage I/O, and network throughput.

The `checkmetrics` tool is used to validate these results against defined baselines, failing the CI if a regression is detected. For details, see [Performance Testing](#5.2).

Sources:
- [.github/workflows/run-metrics.yaml:1-50]() (referenced by purpose)
- [tests/integration/kubernetes/gha-run.sh:181-183]() (nydus/erofs usage)

## CI/CD Pipeline

Kata Containers uses a complex CI/CD pipeline to handle the variety of supported architectures (x86_64, arm64, s390x, ppc64le) and hypervisors.

- **Static Checks**: Includes `actionlint`, `govulncheck`, and custom `static-checks` for kernel configurations and protobuf generation. The `static-checks` workflow [.github/workflows/static-checks.yaml:128-187]() runs various checks like `make static-checks` and `govulncheck` [tests/govulncheck-runner.sh:1-10]().
- **Build Checks**: The `.github/workflows/build-checks.yaml` workflow defines a matrix of components (e.g., `agent`, `runtime`, `runtime-rs`, `dragonball`, `genpolicy`) and commands (`make check`, `make test`) to ensure that all components build and pass their unit tests across different environments [.github/workflows/build-checks.yaml:26-83](). A specialized workflow, `.github/workflows/build-checks-preview-riscv64.yaml`, exists for RISC-V architecture [.github/workflows/build-checks-preview-riscv64.yaml:1-146]().
- **Gatekeeper**: A system to skip tests based on the files modified in a PR to optimize resource usage. The `tools/testing/gatekeeper/required-tests.yaml` file defines the required tests and regexps, and `tools/testing/gatekeeper/jobs.py` implements the logic for checking job statuses [tools/testing/gatekeeper/required-tests.yaml:1-10](), [tools/testing/gatekeeper/jobs.py:58-84]().
- **Cloud Integration**: Automated testing on Azure Kubernetes Service (AKS) and various TEE-enabled baremetal runners.
- **Basic CI Workflows**: Workflows like `.github/workflows/basic-ci-amd64.yaml` and `.github/workflows/basic-ci-s390x.yaml` define basic test matrices for different hypervisors and container runtimes (e.g., `containerd-sandboxapi`, `containerd-stability`, `nydus`, `docker`) [tests/common.bash:29-31](), [tests/common.bash:204-210](). These workflows use shared actions to install dependencies, download Kata artifacts, and run tests [tests/integration/cri-containerd/gha-run.sh:18-72](), [tests/integration/docker/gha-run.sh:82-86](), [tests/integration/nerdctl/gha-run.sh:18-59](), [tests/integration/nydus/gha-run.sh:18-54]().

For details, see [CI/CD Pipeline](#5.3).

```mermaid
flowchart TD
    PR["Pull Request"] --> Static["Static Checks<br/>.github/workflows/static-checks.yaml"]
    PR --> Skipper["Gatekeeper Skipper<br/>.github/workflows/gatekeeper-skipper.yaml"]
    Skipper --> Build["Build Assets<br/>.github/workflows/build-kata-static-tarball-amd64.yaml"]
    Build --> BasicCI["Basic CI Tests<br/>.github/workflows/basic-ci-amd64.yaml<br/>.github/workflows/basic-ci-s390x.yaml"]
    Build --> K8sTests["K8s Tests (AKS/TEE)<br/>.github/workflows/run-k8s-tests-on-aks.yaml"]
    Build --> CRITests["CRI Tests<br/>.github/workflows/run-cri-containerd-tests.yaml"]
    Build --> KataMonitorTests["Kata Monitor Tests<br/>.github/workflows/run-kata-monitor-tests.yaml"]
    BasicCI --> Report["Report Results"]
    K8sTests --> Report
    CRITests --> Report
    KataMonitorTests --> Report
```

Sources:
- [.github/workflows/basic-ci-amd64.yaml:1-20]()
- [.github/workflows/basic-ci-s390x.yaml:1-20]()
- [.github/workflows/run-kata-monitor-tests.yaml:1-23]()
- [tests/common.bash:29-31]()
- [tests/common.bash:204-210]()
- [tests/integration/cri-containerd/gha-run.sh:18-72]()
- [tests/integration/docker/gha-run.sh:82-86]()
- [tests/integration/nerdctl/gha-run.sh:18-59]()
- [tests/integration/nydus/gha-run.sh:18-54]()
- [.github/workflows/ci.yaml:50-110]()
- [.github/workflows/static-checks.yaml:128-187]()
- [.github/workflows/build-checks.yaml:26-83]()
- [.github/workflows/build-checks-preview-riscv64.yaml:1-146]()
- [tools/testing/gatekeeper/required-tests.yaml:1-10]()
- [tools/testing/gatekeeper/jobs.py:58-84]()
- [tests/govulncheck-runner.sh:1-10]()

## Child Pages
- [Integration Tests](#5.1) — Detail the integration testing system for Kubernetes environments, including BATS test suites for volumes, CPU/memory, networking, confidential containers, NVIDIA GPU, and policy enforcement.
- [Performance Testing](#5.2) — Explain the performance testing framework and metrics collection for Kata Containers, including density, network, storage, machine learning benchmarks, and the checkmetrics tooling.
- [CI/CD Pipeline](#5.3) — Describe the continuous integration and delivery pipeline for Kata Containers, including GitHub Actions workflows, the gatekeeper system, static checks, build checks, and OpenShift CI integration.

---

# Page: Integration Tests

# Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/basic-ci-amd64.yaml](.github/workflows/basic-ci-amd64.yaml)
- [.github/workflows/basic-ci-s390x.yaml](.github/workflows/basic-ci-s390x.yaml)
- [.github/workflows/run-cri-containerd-tests.yaml](.github/workflows/run-cri-containerd-tests.yaml)
- [.github/workflows/run-k8s-tests-on-aks.yaml](.github/workflows/run-k8s-tests-on-aks.yaml)
- [.github/workflows/run-k8s-tests-on-free-runner.yaml](.github/workflows/run-k8s-tests-on-free-runner.yaml)
- [.github/workflows/run-k8s-tests-on-nvidia-cpu-arm64.yaml](.github/workflows/run-k8s-tests-on-nvidia-cpu-arm64.yaml)
- [.github/workflows/run-kata-coco-tests.yaml](.github/workflows/run-kata-coco-tests.yaml)
- [.github/workflows/run-kata-monitor-tests.yaml](.github/workflows/run-kata-monitor-tests.yaml)
- [src/tools/genpolicy/src/obj_meta.rs](src/tools/genpolicy/src/obj_meta.rs)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/ignored_fields/pod.yaml](src/tools/genpolicy/tests/policy/testdata/createcontainer/ignored_fields/pod.yaml)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/ignored_fields/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/ignored_fields/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/runas/pod.yaml](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/runas/pod.yaml)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/supplemental_groups/pod.yaml](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/supplemental_groups/pod.yaml)
- [tests/common.bash](tests/common.bash)
- [tests/functional/vfio-ap/Dockerfile](tests/functional/vfio-ap/Dockerfile)
- [tests/functional/vfio-ap/run.sh](tests/functional/vfio-ap/run.sh)
- [tests/functional/vfio-ap/sandbox-config.json](tests/functional/vfio-ap/sandbox-config.json)
- [tests/gha-run-k8s-common.sh](tests/gha-run-k8s-common.sh)
- [tests/integration/docker/gha-run.sh](tests/integration/docker/gha-run.sh)
- [tests/integration/kubernetes/confidential_common.sh](tests/integration/kubernetes/confidential_common.sh)
- [tests/integration/kubernetes/confidential_kbs.sh](tests/integration/kubernetes/confidential_kbs.sh)
- [tests/integration/kubernetes/emptydir_common.sh](tests/integration/kubernetes/emptydir_common.sh)
- [tests/integration/kubernetes/gha-run.sh](tests/integration/kubernetes/gha-run.sh)
- [tests/integration/kubernetes/k8s-attach-handlers.bats](tests/integration/kubernetes/k8s-attach-handlers.bats)
- [tests/integration/kubernetes/k8s-confidential-attestation.bats](tests/integration/kubernetes/k8s-confidential-attestation.bats)
- [tests/integration/kubernetes/k8s-confidential.bats](tests/integration/kubernetes/k8s-confidential.bats)
- [tests/integration/kubernetes/k8s-cpu-ns.bats](tests/integration/kubernetes/k8s-cpu-ns.bats)
- [tests/integration/kubernetes/k8s-credentials-secrets.bats](tests/integration/kubernetes/k8s-credentials-secrets.bats)
- [tests/integration/kubernetes/k8s-empty-dirs.bats](tests/integration/kubernetes/k8s-empty-dirs.bats)
- [tests/integration/kubernetes/k8s-file-volume.bats](tests/integration/kubernetes/k8s-file-volume.bats)
- [tests/integration/kubernetes/k8s-guest-pull-image-authenticated.bats](tests/integration/kubernetes/k8s-guest-pull-image-authenticated.bats)
- [tests/integration/kubernetes/k8s-guest-pull-image-encrypted.bats](tests/integration/kubernetes/k8s-guest-pull-image-encrypted.bats)
- [tests/integration/kubernetes/k8s-guest-pull-image-signature.bats](tests/integration/kubernetes/k8s-guest-pull-image-signature.bats)
- [tests/integration/kubernetes/k8s-guest-pull-image.bats](tests/integration/kubernetes/k8s-guest-pull-image.bats)
- [tests/integration/kubernetes/k8s-inotify.bats](tests/integration/kubernetes/k8s-inotify.bats)
- [tests/integration/kubernetes/k8s-job.bats](tests/integration/kubernetes/k8s-job.bats)
- [tests/integration/kubernetes/k8s-liveness-probes.bats](tests/integration/kubernetes/k8s-liveness-probes.bats)
- [tests/integration/kubernetes/k8s-measured-rootfs.bats](tests/integration/kubernetes/k8s-measured-rootfs.bats)
- [tests/integration/kubernetes/k8s-memory.bats](tests/integration/kubernetes/k8s-memory.bats)
- [tests/integration/kubernetes/k8s-nested-configmap-secret.bats](tests/integration/kubernetes/k8s-nested-configmap-secret.bats)
- [tests/integration/kubernetes/k8s-nginx-connectivity.bats](tests/integration/kubernetes/k8s-nginx-connectivity.bats)
- [tests/integration/kubernetes/k8s-number-cpus.bats](tests/integration/kubernetes/k8s-number-cpus.bats)
- [tests/integration/kubernetes/k8s-nvidia-cuda.bats](tests/integration/kubernetes/k8s-nvidia-cuda.bats)
- [tests/integration/kubernetes/k8s-nvidia-nim.bats](tests/integration/kubernetes/k8s-nvidia-nim.bats)
- [tests/integration/kubernetes/k8s-oom.bats](tests/integration/kubernetes/k8s-oom.bats)
- [tests/integration/kubernetes/k8s-plain-ephemeral-data-storage.bats](tests/integration/kubernetes/k8s-plain-ephemeral-data-storage.bats)
- [tests/integration/kubernetes/k8s-pod-quota.bats](tests/integration/kubernetes/k8s-pod-quota.bats)
- [tests/integration/kubernetes/k8s-policy-deployment-sc.bats](tests/integration/kubernetes/k8s-policy-deployment-sc.bats)
- [tests/integration/kubernetes/k8s-policy-deployment.bats](tests/integration/kubernetes/k8s-policy-deployment.bats)
- [tests/integration/kubernetes/k8s-policy-job.bats](tests/integration/kubernetes/k8s-policy-job.bats)
- [tests/integration/kubernetes/k8s-policy-pod.bats](tests/integration/kubernetes/k8s-policy-pod.bats)
- [tests/integration/kubernetes/k8s-policy-pvc.bats](tests/integration/kubernetes/k8s-policy-pvc.bats)
- [tests/integration/kubernetes/k8s-policy-rc.bats](tests/integration/kubernetes/k8s-policy-rc.bats)
- [tests/integration/kubernetes/k8s-projected-volume.bats](tests/integration/kubernetes/k8s-projected-volume.bats)
- [tests/integration/kubernetes/k8s-replication.bats](tests/integration/kubernetes/k8s-replication.bats)
- [tests/integration/kubernetes/k8s-sandbox-vcpus-allocation.bats](tests/integration/kubernetes/k8s-sandbox-vcpus-allocation.bats)
- [tests/integration/kubernetes/k8s-scale-nginx.bats](tests/integration/kubernetes/k8s-scale-nginx.bats)
- [tests/integration/kubernetes/k8s-sealed-secret.bats](tests/integration/kubernetes/k8s-sealed-secret.bats)
- [tests/integration/kubernetes/k8s-shared-volume.bats](tests/integration/kubernetes/k8s-shared-volume.bats)
- [tests/integration/kubernetes/k8s-volume.bats](tests/integration/kubernetes/k8s-volume.bats)
- [tests/integration/kubernetes/k8s_bats_runner.sh](tests/integration/kubernetes/k8s_bats_runner.sh)
- [tests/integration/kubernetes/run_kubernetes_nv_tests.sh](tests/integration/kubernetes/run_kubernetes_nv_tests.sh)
- [tests/integration/kubernetes/run_kubernetes_tests.sh](tests/integration/kubernetes/run_kubernetes_tests.sh)
- [tests/integration/kubernetes/runtimeclass_workloads/confidential/trusted-storage.yaml.in](tests/integration/kubernetes/runtimeclass_workloads/confidential/trusted-storage.yaml.in)
- [tests/integration/kubernetes/runtimeclass_workloads/inotify-configmap-pod.yaml](tests/integration/kubernetes/runtimeclass_workloads/inotify-configmap-pod.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-layered-sc-deployment.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-layered-sc-deployment.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-pod-sc-deployment.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-pod-sc-deployment.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-pod-sc-nobodyupdate-deployment.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-pod-sc-nobodyupdate-deployment.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-pod-sc-supplementalgroups-deployment.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-pod-sc-supplementalgroups-deployment.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-configmap.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-configmap.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-deployment.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-deployment.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-job.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-job.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-pod-pvc.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-pod-pvc.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-pod.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-pod.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-pvc.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-pvc.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-rc.yaml](tests/integration/kubernetes/runtimeclass_workloads/k8s-policy-rc.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/lifecycle-events.yaml](tests/integration/kubernetes/runtimeclass_workloads/lifecycle-events.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/limit-range.yaml](tests/integration/kubernetes/runtimeclass_workloads/limit-range.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/nginx-deployment.yaml](tests/integration/kubernetes/runtimeclass_workloads/nginx-deployment.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/nvidia-cuda-vectoradd.yaml.in](tests/integration/kubernetes/runtimeclass_workloads/nvidia-cuda-vectoradd.yaml.in)
- [tests/integration/kubernetes/runtimeclass_workloads/nvidia-nim-llama-3-1-8b-instruct-tee.yaml.in](tests/integration/kubernetes/runtimeclass_workloads/nvidia-nim-llama-3-1-8b-instruct-tee.yaml.in)
- [tests/integration/kubernetes/runtimeclass_workloads/nvidia-nim-llama-3-1-8b-instruct.yaml.in](tests/integration/kubernetes/runtimeclass_workloads/nvidia-nim-llama-3-1-8b-instruct.yaml.in)
- [tests/integration/kubernetes/runtimeclass_workloads/nvidia-nim-llama-3-2-nv-embedqa-1b-v2-tee.yaml.in](tests/integration/kubernetes/runtimeclass_workloads/nvidia-nim-llama-3-2-nv-embedqa-1b-v2-tee.yaml.in)
- [tests/integration/kubernetes/runtimeclass_workloads/nvidia-nim-llama-3-2-nv-embedqa-1b-v2.yaml.in](tests/integration/kubernetes/runtimeclass_workloads/nvidia-nim-llama-3-2-nv-embedqa-1b-v2.yaml.in)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-burstable.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-burstable.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-confidential-unencrypted.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-confidential-unencrypted.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-custom-dns.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-custom-dns.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-empty-dir-fsgroup.yaml.in](tests/integration/kubernetes/runtimeclass_workloads/pod-empty-dir-fsgroup.yaml.in)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-empty-dir.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-empty-dir.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-guaranteed.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-guaranteed.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-guest-pull-in-trusted-storage.yaml.in](tests/integration/kubernetes/runtimeclass_workloads/pod-guest-pull-in-trusted-storage.yaml.in)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-hugepage.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-hugepage.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-memory-limit.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-memory-limit.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-oom.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-oom.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pod-quota-deployment.yaml](tests/integration/kubernetes/runtimeclass_workloads/pod-quota-deployment.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pv-pod.yaml](tests/integration/kubernetes/runtimeclass_workloads/pv-pod.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/pv-volume.yaml](tests/integration/kubernetes/runtimeclass_workloads/pv-volume.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/redis-master-deployment.yaml](tests/integration/kubernetes/runtimeclass_workloads/redis-master-deployment.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/replication-controller.yaml](tests/integration/kubernetes/runtimeclass_workloads/replication-controller.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/resource-quota.yaml](tests/integration/kubernetes/runtimeclass_workloads/resource-quota.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/tests-namespace.yaml](tests/integration/kubernetes/runtimeclass_workloads/tests-namespace.yaml)
- [tests/integration/kubernetes/runtimeclass_workloads/volume-claim.yaml](tests/integration/kubernetes/runtimeclass_workloads/volume-claim.yaml)
- [tests/integration/kubernetes/setup.sh](tests/integration/kubernetes/setup.sh)
- [tests/integration/kubernetes/tests_common.sh](tests/integration/kubernetes/tests_common.sh)
- [tests/integration/nerdctl/gha-run.sh](tests/integration/nerdctl/gha-run.sh)
- [tests/stability/agent_stability_test.sh](tests/stability/agent_stability_test.sh)
- [tests/stability/cassandra_stress.sh](tests/stability/cassandra_stress.sh)
- [tests/stability/gha-run.sh](tests/stability/gha-run.sh)
- [tests/stability/soak_parallel_rm.sh](tests/stability/soak_parallel_rm.sh)
- [tests/stability/stressng.sh](tests/stability/stressng.sh)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-cpu.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-cpu.values.yaml)

</details>



This page documents the integration testing framework for Kata Containers, focusing on how Kata Containers is tested within Kubernetes environments. These tests validate that Kata functions correctly with container orchestration systems and ensure compatibility across different configurations, hypervisors, and features.

## Testing Framework Overview

The Kata Containers project uses a comprehensive Kubernetes-based integration testing framework to validate functionality and compatibility. Tests are primarily written using BATS (Bash Automated Testing System), which enables writing test cases in bash while providing structured test organization and reporting.

### System Flow and Code Entities

The following diagram illustrates the logical test execution flow to the specific scripts and functions within the codebase.

```mermaid
flowchart TD
    subgraph "Execution Orchestration"
        GHA["gha-run.sh<br/>(Entry point)"]
        RunTests["run-tests()"]
        SetupCommon["setup_common()"]
    end
    
    subgraph "Environment Preparation"
        SetupSH["setup.sh<br/>(Workload Prep)"]
        ResetWorkloads["reset_workloads_work_dir()"]
        GenPolicySettings["create_common_genpolicy_settings()"]
    end

    subgraph "Test Execution"
        RunK8sTests["run_kubernetes_tests.sh"]
        RunBats["run_bats_tests()"]
        TestSuites["*.bats<br/>(Test Logic)"]
    end

    GHA --> RunTests
    RunTests --> SetupSH
    SetupSH --> ResetWorkloads
    ResetWorkloads --> GenPolicySettings
    RunTests --> RunK8sTests
    RunK8sTests --> RunBats
    RunBats --> TestSuites
```
Sources: [tests/integration/kubernetes/gha-run.sh:115](), [tests/integration/kubernetes/run_kubernetes_tests.sh:143](), [tests/integration/kubernetes/setup.sh:37-53](), [tests/integration/kubernetes/tests_common.sh:53-64]()

## Directory Structure

The integration test framework is organized with the following key directories and files:

| Component | Description |
|-----------|-------------|
| `tests/integration/kubernetes/` | Root directory for Kubernetes integration tests. |
| `gha-run.sh` | Main script for GitHub Actions test orchestration, including installation and cleanup [tests/integration/kubernetes/gha-run.sh:1-21](). |
| `run_kubernetes_tests.sh` | Defines test unions (Small, Normal, Attestation) and triggers the BATS runner [tests/integration/kubernetes/run_kubernetes_tests.sh:30-130](). |
| `setup.sh` | Prepares the `runtimeclass_workloads_work` directory and applies annotations [tests/integration/kubernetes/setup.sh:37-157](). |
| `tests_common.sh` | Library of common shell functions for pod management and policy generation [tests/integration/kubernetes/tests_common.sh:1-12]() |
| `confidential_kbs.sh` | Library for interacting with the Confidential Containers Key Broker Service (KBS) [tests/integration/kubernetes/confidential_kbs.sh:1-19](). |

Sources: [tests/integration/kubernetes/gha-run.sh](), [tests/integration/kubernetes/run_kubernetes_tests.sh](), [tests/integration/kubernetes/setup.sh](), [tests/integration/kubernetes/tests_common.sh](), [tests/integration/kubernetes/confidential_kbs.sh]()

## Test Categories and Unions

Tests are grouped into "unions" based on the hardware requirements and the scope of the features being tested. This selection is controlled by the `K8S_TEST_HOST_TYPE` environment variable.

| Union Name | Variable in Code | Scope |
|------------|------------------|-------|
| **Attestation Required** | `K8S_TEST_SMALL_HOST_ATTESTATION_REQUIRED_UNION` | Guest pull (encrypted/signed), confidential attestation [tests/integration/kubernetes/run_kubernetes_tests.sh:37-42](). |
| **Small Host** | `K8S_TEST_SMALL_HOST_UNION` | Volumes, ConfigMaps, Secrets, CPU/PID namespaces, OOM, Probes, Policy [tests/integration/kubernetes/run_kubernetes_tests.sh:44-99](). |
| **Normal Host** | `K8S_TEST_NORMAL_HOST_UNION` | Multi-CPU allocation, Parallel execution, QoS, Scaling [tests/integration/kubernetes/run_kubernetes_tests.sh:101-107](). |

Sources: [tests/integration/kubernetes/run_kubernetes_tests.sh:37-107]()

## Confidential Containers (CoCo) Integration

The integration tests for Confidential Containers validate the end-to-end flow from attestation to secure resource retrieval.

### Data Flow: Attestation and KBS

The following diagram illustrates the interaction between the test suite, the Kubernetes cluster, and the Key Broker Service (KBS).

```mermaid
sequenceDiagram
    participant BATS as k8s-confidential-attestation.bats
    participant KBS as Key Broker Service (KBS)
    participant K8s as Kubernetes (Kata Runtime)
    participant Agent as Kata Agent (Guest)

    BATS->>KBS: kbs_set_resource("default", "aa", "key", "test_key")
    BATS->>K8s: kubectl apply -f attestable-pod.yaml
    K8s->>Agent: Launch Sandbox with CC annotations
    Agent->>KBS: Request Resource (via CDH/Attestation Agent)
    KBS-->>Agent: Attestation Challenge
    Agent->>KBS: Evidence (TEE Quote)
    KBS->>KBS: Verify Evidence vs Reference Values
    KBS-->>Agent: Encrypted Resource ("test_key")
    BATS->>K8s: kubectl logs pod
    BATS->>BATS: grep "test_key" in logs
```
Sources: [tests/integration/kubernetes/k8s-confidential-attestation.bats:51-89](), [tests/integration/kubernetes/confidential_kbs.sh:168-189]()

### Key CoCo Test Suites
- **Guest Image Pull**: Validates pulling images directly inside the guest TEE using `nydus` or `experimental-force-guest-pull` [tests/integration/kubernetes/k8s-guest-pull-image.bats:11-22](). This includes tests for unencrypted images, images exceeding memory limits, and images pulled using trusted storage [tests/integration/kubernetes/k8s-guest-pull-image.bats:38-152]().
- **Attestation**: Tests resource retrieval from KBS using `cc_kbc` and validates OPA policies (Allow/Deny) at the KBS level [tests/integration/kubernetes/k8s-confidential-attestation.bats:66-114](). It also includes tests for affirming policies with and without reference values [tests/integration/kubernetes/k8s-confidential-attestation.bats:123-201]().
- **NVIDIA GPU**: Specialized tests for NVIDIA NIM (NVIDIA Inference Microservices) in TEE environments, including secret unsealing via KBS [tests/integration/kubernetes/k8s-nvidia-nim.bats:115-133](). These tests involve setting up KBS credentials and policies for GPU resources [tests/integration/kubernetes/k8s-nvidia-nim.bats:120-140]().

Sources: [tests/integration/kubernetes/k8s-guest-pull-image.bats](), [tests/integration/kubernetes/k8s-confidential-attestation.bats](), [tests/integration/kubernetes/k8s-nvidia-nim.bats]()

## Policy Enforcement Testing

Kata Containers tests the Agent's ability to enforce OPA (Open Policy Agent) policies. This is critical for Confidential Containers where the host is untrusted.

### Policy Generation Workflow
The `genpolicy` tool is used to automatically generate policies from Kubernetes YAML files.

1.  **Setup**: `create_common_genpolicy_settings` copies default rules and settings [tests/integration/kubernetes/tests_common.sh:171-184]().
2.  **Customization**: `install_genpolicy_drop_ins` applies environment-specific overlays (e.g., AKS, Mariner, NVIDIA) [tests/integration/kubernetes/tests_common.sh:133-166]().
3.  **Execution**: `auto_generate_policy` runs the `genpolicy` binary against a workload YAML to produce a `policy.rego` [tests/integration/kubernetes/tests_common.sh:217-233]().

### Hard-coded vs. Dynamic Policies
-   **Hard-coded**: Tests basic blocking (e.g., `allow-all-except-exec-process.rego`) [tests/integration/kubernetes/setup.sh:30-35]().
-   **Dynamic**: Validates that a policy generated for a specific Pod correctly allows its defined containers but blocks unauthorized `exec` or volume mounts [tests/integration/kubernetes/tests_common.sh:235-252]().

Sources: [tests/integration/kubernetes/setup.sh](), [tests/integration/kubernetes/tests_common.sh]()

## CI/CD Pipeline Integration

Integration tests are triggered via GitHub Actions. The orchestration is handled by `gha-run.sh`, which supports different Kubernetes flavors:

-   **AKS (Azure Kubernetes Service)**: Uses `create-cluster` and `deploy-kata-aks` [tests/gha-run-k8s-common.sh:121-161](). The workflow `.github/workflows/run-k8s-tests-on-aks.yaml` defines the jobs for running tests on AKS [.github/workflows/run-k8s-tests-on-aks.yaml:43-87]().
-   **K3s/kubeadm**: Supports local cluster configuration with `devmapper` snapshotter setup for specialized storage tests [tests/integration/kubernetes/gha-run.sh:41-115]().
-   **Confidential Containers (TEE/Non-TEE)**: Dedicated workflows like `.github/workflows/run-kata-coco-tests.yaml` manage the deployment of KBS and execution of CoCo-specific tests on TEE and non-TEE environments [.github/workflows/run-kata-coco-tests.yaml:53-195]().
-   **NVIDIA GPU**: The `.github/workflows/run-k8s-tests-on-nvidia-gpu.yaml` workflow orchestrates tests on NVIDIA GPU-enabled environments.
-   **IBM Z (zVSI)**: The `.github/workflows/run-k8s-tests-on-zvsi.yaml` workflow handles tests on IBM Z Virtual Server Instances.
-   **PPC64LE**: The `.github/workflows/run-k8s-tests-on-ppc64le.yaml` workflow manages tests on PPC64LE architecture.

### Resource Cleanup
To prevent resource leaks in CI, the `cleanup` function in `run_kubernetes_tests.sh` ensures that node debugger pods are removed [tests/integration/kubernetes/run_kubernetes_tests.sh:14-21](). The `gha-run.sh` script also provides a `cleanup` target to uninstall `kata-deploy` and delete the test namespace [tests/integration/kubernetes/gha-run.sh:297-310]().

Sources: [tests/integration/kubernetes/gha-run.sh](), [tests/gha-run-k8s-common.sh](), [tests/integration/kubernetes/run_kubernetes_tests.sh](), [.github/workflows/run-k8s-tests-on-aks.yaml](), [.github/workflows/run-kata-coco-tests.yaml](), [.github/workflows/run-k8s-tests-on-nvidia-gpu.yaml](), [.github/workflows/run-k8s-tests-on-zvsi.yaml](), [.github/workflows/run-k8s-tests-on-ppc64le.yaml]()

---

# Page: Performance Testing

# Performance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/basic-ci-amd64.yaml](.github/workflows/basic-ci-amd64.yaml)
- [.github/workflows/basic-ci-s390x.yaml](.github/workflows/basic-ci-s390x.yaml)
- [.github/workflows/run-cri-containerd-tests.yaml](.github/workflows/run-cri-containerd-tests.yaml)
- [.github/workflows/run-k8s-tests-on-arm64.yaml](.github/workflows/run-k8s-tests-on-arm64.yaml)
- [.github/workflows/run-k8s-tests-on-free-runner.yaml](.github/workflows/run-k8s-tests-on-free-runner.yaml)
- [.github/workflows/run-k8s-tests-on-nvidia-cpu-arm64.yaml](.github/workflows/run-k8s-tests-on-nvidia-cpu-arm64.yaml)
- [.github/workflows/run-k8s-tests-on-nvidia-gpu.yaml](.github/workflows/run-k8s-tests-on-nvidia-gpu.yaml)
- [.github/workflows/run-k8s-tests-on-ppc64le.yaml](.github/workflows/run-k8s-tests-on-ppc64le.yaml)
- [.github/workflows/run-k8s-tests-on-zvsi.yaml](.github/workflows/run-k8s-tests-on-zvsi.yaml)
- [.github/workflows/run-kata-deploy-tests.yaml](.github/workflows/run-kata-deploy-tests.yaml)
- [.github/workflows/run-kata-monitor-tests.yaml](.github/workflows/run-kata-monitor-tests.yaml)
- [tests/common.bash](tests/common.bash)
- [tests/functional/vfio-ap/Dockerfile](tests/functional/vfio-ap/Dockerfile)
- [tests/functional/vfio-ap/run.sh](tests/functional/vfio-ap/run.sh)
- [tests/functional/vfio-ap/sandbox-config.json](tests/functional/vfio-ap/sandbox-config.json)
- [tests/integration/docker/gha-run.sh](tests/integration/docker/gha-run.sh)
- [tests/integration/nerdctl/gha-run.sh](tests/integration/nerdctl/gha-run.sh)
- [tests/stability/agent_stability_test.sh](tests/stability/agent_stability_test.sh)
- [tests/stability/cassandra_stress.sh](tests/stability/cassandra_stress.sh)
- [tests/stability/gha-run.sh](tests/stability/gha-run.sh)
- [tests/stability/soak_parallel_rm.sh](tests/stability/soak_parallel_rm.sh)
- [tests/stability/stressng.sh](tests/stability/stressng.sh)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-cpu.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-cpu.values.yaml)

</details>



This document describes the performance testing framework for Kata Containers. It covers the architecture of the testing system, available performance test categories, how tests are executed, and how results are validated against baseline expectations using the `checkmetrics` tool.

The performance testing framework is designed to measure various aspects of Kata Containers performance, including density (memory footprint), network throughput, storage I/O, and machine learning inference speeds. These measurements help ensure that code changes don't negatively impact performance and enable continuous optimization.

## Test Architecture

The Kata Containers performance testing framework is built around a collection of shell scripts and supporting tools that run standardized workloads and collect metrics. Results are stored in JSON format and can be compared against baseline expectations.

### Test Framework Components

```mermaid
flowchart TD
    subgraph "Test Execution Framework"
        gha_run["gha-run.sh<br>Test Orchestrator"]
        common_bash["common.bash<br>Shared Utilities"]
        metrics_lib["metrics/lib/common.bash<br>Metrics Utilities"]
        json_lib["json.bash<br>Result Formatter"]
    end

    subgraph "Performance Tests"
        launch_times["launch_times.sh<br>Container Startup Time"]
        memory_usage["memory_usage.sh<br>Memory Footprint"]
        blogbench["blogbench.sh<br>Storage I/O"]
        fio["fio_test.sh<br>Storage Throughput"]
        iperf["k8s-network-metrics-iperf3.sh<br>Network Bandwidth"]
        latency["latency-network.sh<br>Network Latency"]
        tensorflow["tensorflow_nhwc.sh<br>ML Performance"]
    end

    subgraph "Result Validation"
        checkmetrics["checkmetrics<br>Result Validator"]
        baselines["Baseline TOML Files<br>Expected Results"]
    end

    gha_run --> launch_times
    gha_run --> memory_usage
    gha_run --> blogbench
    gha_run --> fio
    gha_run --> iperf
    gha_run --> latency
    gha_run --> tensorflow

    common_bash --> metrics_lib
    metrics_lib --> json_lib

    launch_times --> json_lib
    memory_usage --> json_lib
    blogbench --> json_lib
    fio --> json_lib
    iperf --> json_lib
    latency --> json_lib
    tensorflow --> json_lib

    json_lib --> results["JSON Results"]
    results --> checkmetrics
    baselines --> checkmetrics
    checkmetrics --> validation["Validation Report"]
```

Sources: [tests/metrics/gha-run.sh:1-144](), [tests/metrics/lib/common.bash:1-234](), [tests/metrics/lib/json.bash:1-257]()

### Test Execution Flow

The performance testing system follows a consistent pattern for test execution:

```mermaid
sequenceDiagram
    participant CI as CI/CD System
    participant Orchestrator as gha-run.sh
    participant Test as Individual Test Script
    participant JSON as metrics_json_save (json.bash)
    participant Checkmetrics as checkmetrics (Go Tool)

    CI->>Orchestrator: main(run-test-*)
    Orchestrator->>Orchestrator: install_checkmetrics()
    Orchestrator->>Orchestrator: enabling_hypervisor()
    loop For each test category
        Orchestrator->>Test: bash tests/metrics/...
        Test->>Test: init_env()
        Test->>Test: Run workload (e.g., iperf3, fio)
        Test->>Test: metrics_json_init()
        Test->>JSON: metrics_json_save()
        JSON-->>Test: Writes .json to results/
    end
    Orchestrator->>Checkmetrics: check_metrics()
    Checkmetrics->>Checkmetrics: Compare results vs .toml baselines
    Checkmetrics-->>Orchestrator: Exit Code
    Orchestrator-->>CI: Final Status
```

Sources: [tests/metrics/gha-run.sh:125-143](), [tests/metrics/lib/json.bash:134-177](), [tests/metrics/lib/common.bash:182-203]()

## Performance Test Categories

### Container Density and Memory Footprint
Measures the overhead of the Kata Containers stack (Hypervisor, Shim, and Virtiofsd) compared to the workload.

*   **Host Perspective**: Uses `smem` to calculate Proportional Set Size (PSS) for the hypervisor, shim, and `virtiofsd` processes.
*   **Inside Container**: Measures `MemTotal` and `MemFree` from within the guest to identify memory "lost" to the guest kernel or agent.

**Key functions/variables:**
*   `get_pss_memory()`: Uses `smem` to calculate average PSS across multiple containers [tests/metrics/density/memory_usage.sh:97-137]().
*   `get_pss_memory_virtiofsd()`: Handles special case for `virtiofsd` which forks itself [tests/metrics/density/memory_usage.sh:151-195]().

Sources: [tests/metrics/density/memory_usage.sh:1-250](), [tests/metrics/density/memory_usage_inside_container.sh:1-139]()

### Network Performance
Evaluates throughput, latency, and jitter within Kubernetes environments using `iperf3` and ICMP.

*   **iperf3**: Measures bandwidth, CPU utilization, and parallel connection performance [tests/metrics/network/iperf3_kubernetes/k8s-network-metrics-iperf3.sh:65-173]().
*   **Latency**: Uses `ping` between client and server pods to measure round-trip time [tests/metrics/network/latency_kubernetes/latency-network.sh:31-93]().

Sources: [tests/metrics/network/iperf3_kubernetes/k8s-network-metrics-iperf3.sh:1-275](), [tests/metrics/network/latency_kubernetes/latency-network.sh:1-95]()

### Storage I/O
*   **Blogbench**: Simulates real-world file system stress (reads, writes, creates, deletes) [tests/metrics/storage/blogbench.sh:1-128]().
*   **FIO**: Standard benchmark for sequential and random I/O throughput [tests/metrics/storage/fio_test.sh:1-176]().

Sources: [tests/metrics/storage/blogbench.sh:1-128](), [tests/metrics/storage/fio_test.sh:1-176]()

### Machine Learning
Measures inference throughput for popular models using frameworks like TensorFlow and PyTorch.
*   **Models**: Supports ResNet50, AlexNet, and MobileNet V1 [tests/metrics/machine_learning/README.md:1-89]().
*   **Execution**: Often involves mounting scripts into containers and using trigger files to synchronize start times [tests/metrics/machine_learning/tensorflow_mobilenet_v1_bfloat16_fp32.sh:53-109]().

Sources: [tests/metrics/machine_learning/README.md:1-89](), [tests/metrics/machine_learning/tensorflow_mobilenet_v1_bfloat16_fp32.sh:1-162]()

## Result Validation: checkmetrics

The `checkmetrics` tool is a Go-based utility that validates the generated JSON results against baseline expectations defined in TOML configuration files.

### Configuration Logic
Baselines are defined per hypervisor (e.g., `qemu`, `clh`) to account for different architectural overheads.

| Field | Description |
| :--- | :--- |
| `name` | Metric category (e.g., "boot-times") |
| `checkvar` | JQ path to extract the specific value from the result JSON |
| `midval` | The expected baseline value |
| `minpercent` | Allowed percentage degradation (slower/higher) |
| `maxpercent` | Allowed percentage improvement (faster/lower) |

**Example Baseline (Cloud Hypervisor):**
```toml
[[metric]]
name = "memory-footprint"
checkvar = ".\"memory-footprint\".Results | .[] | .average.Result"
checktype = "mean"
midval = 127220.25
minpercent = 20.0
maxpercent = 20.0
```

Sources: [tests/metrics/cmd/checkmetrics/ci_worker/checkmetrics-json-clh-kata-metric8.toml:24-34](), [tests/metrics/cmd/checkmetrics/ci_worker/checkmetrics-json-qemu-kata-metric8.toml:24-34]()

## CI/CD Pipeline Integration

Performance tests are integrated into the GitHub Actions workflow `run-metrics.yaml`. This workflow runs on bare-metal workers to ensure consistent timing results.

1.  **Deploy Kata**: Uses `kata-deploy` to set up the runtime in a Kubernetes cluster [tests/integration/kubernetes/gha-run.sh:63]().
2.  **Execute Tests**: Iterates through launch times, memory, storage, and network tests [tests/metrics/gha-run.sh:56-122]().
3.  **Validate**: Runs `checkmetrics` to compare the current run's results against the stored baselines [tests/metrics/gha-run.sh:43-50]().
4.  **Archive**: Uploads a tarball of JSON results for later analysis [.github/workflows/run-metrics.yaml:114-124]().

Sources: [.github/workflows/run-metrics.yaml:1-129](), [tests/metrics/gha-run.sh:1-144]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/mkdocs-docs/SKILL.md](.claude/skills/mkdocs-docs/SKILL.md)
- [.editorconfig](.editorconfig)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/PR-wip-checks.yaml](.github/workflows/PR-wip-checks.yaml)
- [.github/workflows/actionlint.yaml](.github/workflows/actionlint.yaml)
- [.github/workflows/build-checks-preview-riscv64.yaml](.github/workflows/build-checks-preview-riscv64.yaml)
- [.github/workflows/build-checks.yaml](.github/workflows/build-checks.yaml)
- [.github/workflows/build-kata-static-tarball-amd64.yaml](.github/workflows/build-kata-static-tarball-amd64.yaml)
- [.github/workflows/build-kata-static-tarball-arm64.yaml](.github/workflows/build-kata-static-tarball-arm64.yaml)
- [.github/workflows/build-kata-static-tarball-ppc64le.yaml](.github/workflows/build-kata-static-tarball-ppc64le.yaml)
- [.github/workflows/build-kata-static-tarball-s390x.yaml](.github/workflows/build-kata-static-tarball-s390x.yaml)
- [.github/workflows/ci-devel.yaml](.github/workflows/ci-devel.yaml)
- [.github/workflows/ci-nightly-riscv.yaml](.github/workflows/ci-nightly-riscv.yaml)
- [.github/workflows/ci-nightly.yaml](.github/workflows/ci-nightly.yaml)
- [.github/workflows/ci-on-push.yaml](.github/workflows/ci-on-push.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/commit-message-check.yaml](.github/workflows/commit-message-check.yaml)
- [.github/workflows/darwin-tests.yaml](.github/workflows/darwin-tests.yaml)
- [.github/workflows/editorconfig-checker.yaml](.github/workflows/editorconfig-checker.yaml)
- [.github/workflows/gatekeeper-skipper.yaml](.github/workflows/gatekeeper-skipper.yaml)
- [.github/workflows/gatekeeper.yaml](.github/workflows/gatekeeper.yaml)
- [.github/workflows/govulncheck.yaml](.github/workflows/govulncheck.yaml)
- [.github/workflows/payload-after-push.yaml](.github/workflows/payload-after-push.yaml)
- [.github/workflows/release-amd64.yaml](.github/workflows/release-amd64.yaml)
- [.github/workflows/release-arm64.yaml](.github/workflows/release-arm64.yaml)
- [.github/workflows/release-ppc64le.yaml](.github/workflows/release-ppc64le.yaml)
- [.github/workflows/release-s390x.yaml](.github/workflows/release-s390x.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/shellcheck_required.yaml](.github/workflows/shellcheck_required.yaml)
- [.github/workflows/static-checks-self-hosted.yaml](.github/workflows/static-checks-self-hosted.yaml)
- [.github/workflows/static-checks.yaml](.github/workflows/static-checks.yaml)
- [ci/README.md](ci/README.md)
- [ci/darwin-test.sh](ci/darwin-test.sh)
- [ci/gh-util.sh](ci/gh-util.sh)
- [ci/install_libseccomp.sh](ci/install_libseccomp.sh)
- [ci/install_yq.sh](ci/install_yq.sh)
- [ci/openshift-ci/README.md](ci/openshift-ci/README.md)
- [ci/openshift-ci/bisect-range.sh](ci/openshift-ci/bisect-range.sh)
- [ci/openshift-ci/cleanup.sh](ci/openshift-ci/cleanup.sh)
- [ci/openshift-ci/cluster/deploy_webhook.sh](ci/openshift-ci/cluster/deploy_webhook.sh)
- [ci/openshift-ci/cluster/install_kata.sh](ci/openshift-ci/cluster/install_kata.sh)
- [ci/openshift-ci/lib.sh](ci/openshift-ci/lib.sh)
- [ci/openshift-ci/peer-pods-azure.sh](ci/openshift-ci/peer-pods-azure.sh)
- [ci/openshift-ci/run_smoke_test.sh](ci/openshift-ci/run_smoke_test.sh)
- [ci/openshift-ci/sample-test-reproducer.sh](ci/openshift-ci/sample-test-reproducer.sh)
- [ci/openshift-ci/test.sh](ci/openshift-ci/test.sh)
- [docs/design/kata-api-design.md](docs/design/kata-api-design.md)
- [docs/design/kata-nydus-design.md](docs/design/kata-nydus-design.md)
- [docs/how-to/how-to-setup-swap-devices-in-guest-kernel.md](docs/how-to/how-to-setup-swap-devices-in-guest-kernel.md)
- [docs/how-to/how-to-use-memory-agent.md](docs/how-to/how-to-use-memory-agent.md)
- [docs/how-to/how-to-use-virtio-fs-nydus-with-kata.md](docs/how-to/how-to-use-virtio-fs-nydus-with-kata.md)
- [docs/how-to/how-to-use-virtio-mem-with-kata.md](docs/how-to/how-to-use-virtio-mem-with-kata.md)
- [docs/how-to/run-kata-with-crictl.md](docs/how-to/run-kata-with-crictl.md)
- [src/libs/protocols/.gitignore](src/libs/protocols/.gitignore)
- [src/libs/protocols/Cargo.toml](src/libs/protocols/Cargo.toml)
- [src/libs/protocols/build.rs](src/libs/protocols/build.rs)
- [src/libs/protocols/protos/confidential_data_hub.proto](src/libs/protocols/protos/confidential_data_hub.proto)
- [src/libs/protocols/protos/cri-api/api.proto](src/libs/protocols/protos/cri-api/api.proto)
- [src/libs/protocols/protos/oci.proto](src/libs/protocols/protos/oci.proto)
- [src/libs/protocols/src/lib.rs](src/libs/protocols/src/lib.rs)
- [src/libs/protocols/src/serde_config.rs](src/libs/protocols/src/serde_config.rs)
- [src/libs/protocols/src/trans.rs](src/libs/protocols/src/trans.rs)
- [tests/govulncheck-runner.sh](tests/govulncheck-runner.sh)
- [tests/install_rust.sh](tests/install_rust.sh)
- [tests/static-checks.sh](tests/static-checks.sh)
- [tools/packaging/kata-deploy/Dockerfile](tools/packaging/kata-deploy/Dockerfile)
- [tools/packaging/kata-deploy/local-build/kata-deploy-build-and-upload-payload.sh](tools/packaging/kata-deploy/local-build/kata-deploy-build-and-upload-payload.sh)
- [tools/packaging/release/release.sh](tools/packaging/release/release.sh)
- [tools/testing/gatekeeper/jobs.py](tools/testing/gatekeeper/jobs.py)
- [tools/testing/gatekeeper/required-tests.yaml](tools/testing/gatekeeper/required-tests.yaml)
- [tools/testing/gatekeeper/skips.py](tools/testing/gatekeeper/skips.py)

</details>





This document describes the continuous integration and delivery pipeline for Kata Containers, detailing how code changes are built, tested, and released. The pipeline is primarily driven by GitHub Actions, supplemented by specialized systems like the Gatekeeper for PR management and OpenShift CI for integration testing.

## Overview

The Kata Containers project uses GitHub Actions for its CI/CD pipeline. The pipeline handles building, testing, and releasing Kata Containers across multiple architectures (`amd64`, `arm64`, `s390x`, `ppc64le`). It enables automated validation of pull requests and facilitates smooth releases.

```mermaid
flowchart TD
    subgraph "CI Triggers"
        PR["Pull Request (ci-on-push.yaml)"]
        Push["Main Push (payload-after-push.yaml)"]
        Nightly["Nightly Runs (ci-nightly.yaml)"]
        ReleaseDispatch["Release Dispatch (release.yaml)"]
    end

    subgraph "Gatekeeper System"
        Skipper["gatekeeper-skipper.yaml"]
        GK["gatekeeper.yaml"]
        JobsPy["jobs.py"]
    end

    subgraph "Build Workflows"
        BuildAMD64["build-kata-static-tarball-amd64.yaml"]
        BuildARM64["build-kata-static-tarball-arm64.yaml"]
        BuildS390X["build-kata-static-tarball-s390x.yaml"]
        BuildPPC64LE["build-kata-static-tarball-ppc64le.yaml"]
    end

    subgraph "Testing Workflows"
        Static["static-checks.yaml"]
        Basic["ci.yaml (basic tests)"]
        CRI["ci.yaml (CRI tests)"]
        K8s["ci.yaml (K8s tests)"]
    end

    PR --> Skipper
    Skipper -- "If not skipped" --> Static
    Skipper -- "If not skipped" --> Basic
    Skipper -- "If not skipped" --> CRI
    Skipper -- "If not skipped" --> K8s
    Static --> GK
    Basic --> GK
    CRI --> GK
    K8s --> GK
    GK --> JobsPy

    Push --> BuildAMD64
    Push --> BuildARM64
    Push --> BuildS390X
    Push --> BuildPPC64LE

    ReleaseDispatch --> BuildAMD64
    ReleaseDispatch --> BuildARM64
    ReleaseDispatch --> BuildS390X
    ReleaseDispatch --> BuildPPC64LE
```

Sources:
- [.github/workflows/ci.yaml:1-50]()
- [.github/workflows/ci-on-push.yaml:1-38]()
- [.github/workflows/gatekeeper-skipper.yaml]()
- [tools/testing/gatekeeper/jobs.py:57-84]()
- [.github/workflows/payload-after-push.yaml:1-7]()
- [.github/workflows/release.yaml:1-4]()

## Gatekeeper and PR Validation

Kata Containers employs a "Gatekeeper" system to manage the complexity of numerous CI checks across different platforms.

### Skipper Logic
The `gatekeeper-skipper.yaml` workflow determines which parts of the CI can be bypassed based on the files modified in a PR. For instance, if only documentation is changed, heavy functional tests may be skipped [tools/testing/gatekeeper/required-tests.yaml:22-24](). The `skipper` job in `ci-on-push.yaml` uses this to decide if `kata-containers-ci-on-push` should run [.github/workflows/ci-on-push.yaml:23-33]().

### Required Tests Mapping
The system uses a configuration file `required-tests.yaml` to map file paths to specific test sets [tools/testing/gatekeeper/required-tests.yaml:16-24]().
- **Always Required**: Commit Message Check, Shellcheck, GHA security analysis, Lint GHA workflows, EditorConfig checker [tools/testing/gatekeeper/required-tests.yaml:3-11]().
- **Conditional**: `static`, `build`, or `test` sets based on path regexps [tools/testing/gatekeeper/required-tests.yaml:19-24](). For example, changes in `.github/workflows/static-checks` trigger the `static` test set [tools/testing/gatekeeper/required-tests.yaml:19-20](). The `test` set includes a wide array of functional tests for different hypervisors and configurations [tools/testing/gatekeeper/required-tests.yaml:44-100]().

### Jobs Checker
The `jobs.py` script acts as a synchronization point. It queries the GitHub API to ensure all required jobs defined in the mapping have reached a terminal state (success/failure) before allowing the PR to proceed [tools/testing/gatekeeper/jobs.py:57-84]().

Sources:
- [tools/testing/gatekeeper/required-tests.yaml:1-137]()
- [tools/testing/gatekeeper/jobs.py:116-161]()
- [.github/workflows/gatekeeper-skipper.yaml]()
- [.github/workflows/ci-on-push.yaml:23-33]()

## Static and Build Checks

Before functional testing, the pipeline executes static analysis and compilation checks.

### Static Checks Workflow
Defined in `.github/workflows/static-checks.yaml`, this workflow includes:
- **Kernel Config Version**: Ensures `kata_config_version` is bumped if kernel files change [.github/workflows/static-checks.yaml:24-48]().
- **Build Checks**: Calls `build-checks.yaml` to verify compilation of various components [.github/workflows/static-checks.yaml:51-56]().
- **Build Checks Depending on KVM**: Runs specific build checks for components like `runtime-rs` that require KVM [.github/workflows/static-checks.yaml:58-100]().
- **`kata-deploy` Binary Build Check**: Performs `cargo fmt`, `cargo clippy`, and `cargo test` for `kata-deploy` and `kata-deploy-job-dispatcher` Rust components [.github/workflows/static-checks.yaml:101-127]().
- **General Static Checks**: Executes `make static-checks` which includes various linters and formatters [.github/workflows/static-checks.yaml:128-186]().
- **Vulnerability Scanning**: Uses `govulncheck` for Go components [.github/workflows/static-checks.yaml:188-191]().
- **Codegen Check**: Verifies that generated code (e.g., protobufs) is up-to-date [.github/workflows/static-checks.yaml:193-201]().

### Build Matrix
The `build-checks.yaml` workflow uses a matrix to verify that all major components compile on the target `instance` [.github/workflows/build-checks.yaml:21-78]().

| Component | Path | Key Dependencies |
|-----------|------|------------------|
| `agent` | `src/agent` | `rust`, `libdevmapper`, `libseccomp`, `protobuf` |
| `runtime` | `src/runtime` | `golang` |
| `runtime-rs` | `src/runtime-rs` | `rust` |
| `dragonball` | `src/dragonball` | `rust` |
| `kata-ctl` | `src/tools/kata-ctl` | `rust` |

Sources:
- [.github/workflows/static-checks.yaml:1-201]()
- [.github/workflows/build-checks.yaml:12-78]()
- [tests/static-checks.sh]()

## Functional Testing Pipeline

Functional tests are executed after the `kata-static-tarball` is built and published as a GitHub artifact. The main CI workflow `ci.yaml` orchestrates these tests [.github/workflows/ci.yaml:50-290]().

### Build Kata Static Tarball Workflows
Separate workflows are called to build static tarballs for each architecture:
- `build-kata-static-tarball-amd64.yaml`: Builds assets like `agent`, `kernel`, `qemu`, `cloud-hypervisor`, `virtiofsd`, `nydus`, `ovmf`, `firecracker`, `busybox`, `coco-guest-components`, `pause-image`, and various kernel flavors (debug, dragonball-experimental, nvidia-gpu, snp-experimental, tdx-experimental) for `amd64` [.github/workflows/build-kata-static-tarball-amd64.yaml:36-67](). It also builds `kata-deploy-binary`, `kata-deploy-job-dispatcher`, and `nydus-snapshotter-for-coco-guest-pull` components [.github/workflows/build-kata-static-tarball-amd64.yaml:159-168]().
- `build-kata-static-tarball-arm64.yaml`: Builds similar assets for `arm64` [.github/workflows/build-kata-static-tarball-arm64.yaml:36-60]().
- `build-kata-static-tarball-s390x.yaml`: Builds `agent`, `coco-guest-components`, `fake-boot-image-se`, `kernel`, `pause-image`, `qemu`, `virtiofsd` for `s390x` [.github/workflows/build-kata-static-tarball-s390x.yaml:36-52]().
- `build-kata-static-tarball-ppc64le.yaml`: Builds `agent`, `kernel`, `qemu`, `virtiofsd` for `ppc64le` [.github/workflows/build-kata-static-tarball-ppc64le.yaml:34-46]().

These workflows use `make "${KATA_ASSET}-tarball"` to build individual components and upload them as GitHub artifacts [.github/workflows/build-kata-static-tarball-amd64.yaml:96-100](). They also handle OCI image attestation if `push-to-registry` is enabled [.github/workflows/build-kata-static-tarball-amd64.yaml:105-141]().

### Basic CI (amd64)
The `ci.yaml` workflow, when called by `ci-on-push.yaml`, runs various tests:
- **Containerd Stability**: Runs `tests/stability/gha-run.sh` to verify Kata under stress for different hypervisors (Cloud Hypervisor, Dragonball, QEMU) and runtime versions (Go, Rust) [tools/testing/gatekeeper/required-tests.yaml:48-57]().
- **Nydus Integration**: Validates support for Nydus accelerated images [tools/testing/gatekeeper/required-tests.yaml:63-68]().
- **CRI Integration**: Uses `integration-tests.sh` to run `crictl` operations against the Kata runtime for various hypervisors and runtime versions [tools/testing/gatekeeper/required-tests.yaml:69-78]().
- **Kubernetes Integration**: Runs Kubernetes tests on AKS and free runners for different configurations [tools/testing/gatekeeper/required-tests.yaml:80-92]().

### Data Flow: From Code to Test Execution
```mermaid
flowchart LR
    subgraph "Code Entity Space"
        AgentProtocols["src/libs/protocols/protos/oci.proto"]
        VersionsYaml["versions.yaml"]
        StaticSh["tests/static-checks.sh"]
        MakeFile["Makefile"]
        GHARunSh["tests/stability/gha-run.sh"]
        IntegrationTestsSh["tests/integration/cri-containerd/integration-tests.sh"]
        InstallYQ["ci/install_yq.sh"]
        InstallRust["tests/install_rust.sh"]
        CargoToml["src/libs/protocols/Cargo.toml"]
        BuildRs["src/libs/protocols/build.rs"]
        LibRs["src/libs/protocols/src/lib.rs"]
        TransRs["src/libs/protocols/src/trans.rs"]
        ConfidentialDataHubProto["src/libs/protocols/protos/confidential_data_hub.proto"]
    end

    subgraph "CI Entity Space"
        StaticChecksWorkflow["static-checks.yaml"]
        BuildChecksWorkflow["build-checks.yaml"]
        BuildTarballWorkflow["build-kata-static-tarball-*.yaml"]
        CIWorkflow["ci.yaml"]
        KataDeployBinaryBuildCheck["kata-deploy-binary-build-check (static-checks.yaml)"]
    end

    StaticChecksWorkflow -- "calls" --> StaticSh
    StaticChecksWorkflow -- "installs" --> InstallYQ
    StaticChecksWorkflow -- "installs" --> InstallRust
    BuildChecksWorkflow -- "reads" --> VersionsYaml
    BuildTarballWorkflow -- "executes" --> MakeFile
    CIWorkflow -- "runs stability tests" --> GHARunSh
    CIWorkflow -- "runs CRI tests" --> IntegrationTestsSh
    
    AgentProtocols -- "checked by" --> StaticChecksWorkflow
    MakeFile -- "builds components" --> BuildTarballWorkflow

    KataDeployBinaryBuildCheck -- "checks" --> CargoToml
    KataDeployBinaryBuildCheck -- "checks" --> BuildRs
    KataDeployBinaryBuildCheck -- "checks" --> LibRs
    KataDeployBinaryBuildCheck -- "checks" --> TransRs
    KataDeployBinaryBuildCheck -- "checks" --> ConfidentialDataHubProto
```

Sources:
- [.github/workflows/ci.yaml:50-290]()
- [.github/workflows/build-kata-static-tarball-amd64.yaml:36-168]()
- [.github/workflows/build-kata-static-tarball-arm64.yaml:36-60]()
- [.github/workflows/build-kata-static-tarball-s390x.yaml:36-52]()
- [.github/workflows/build-kata-static-tarball-ppc64le.yaml:34-46]()
- [tools/testing/gatekeeper/required-tests.yaml:48-92]()
- [ci/install_yq.sh]()
- [tests/install_rust.sh]()
- [src/libs/protocols/Cargo.toml]()
- [src/libs/protocols/build.rs]()
- [src/libs/protocols/src/lib.rs]()
- [src/libs/protocols/src/trans.rs]()
- [src/libs/protocols/protos/confidential_data_hub.proto]()
- [src/libs/protocols/protos/oci.proto]()

## OpenShift CI and Delivery

Kata Containers integrates with OpenShift CI for specialized testing on Red Hat infrastructure.

### OpenShift CI Integration
The `ci/openshift-ci/` directory contains scripts for deploying Kata within OpenShift clusters.
- **Installation**: `install_kata.sh` leverages `helm` to deploy the `kata-deploy` charts onto the cluster [ci/openshift-ci/cluster/install_kata.sh:45-62]().
- **Verification**: It monitors `machineconfigpool` (MCP) updates to ensure the Kata runtime is correctly configured on worker nodes [ci/openshift-ci/cluster/install_kata.sh:105-140]().
- **Smoke Test**: `run_smoke_test.sh` executes basic tests to verify the Kata installation [ci/openshift-ci/run_smoke_test.sh]()

### Continuous Delivery (Payload)
Upon merging to `main`, the `payload-after-push.yaml` workflow triggers to update the CI images used by downstream consumers [.github/workflows/payload-after-push.yaml:1-7]().
- **Multi-arch Asset Builds**: It calls the `build-kata-static-tarball-*.yaml` workflows for `amd64`, `arm64`, `s390x`, and `ppc64le` to build and push assets to registries [.github/workflows/payload-after-push.yaml:14-68]().
- **Publish Kata Deploy/Monitor Images**: It publishes `kata-deploy-ci` and `kata-monitor-ci` images for each architecture to `quay.io` [.github/workflows/payload-after-push.yaml:70-212]().
- **Multi-arch Manifest**: The `publish-multi-arch-images` job in `release.yaml` (which is also used for `payload-after-push.yaml` indirectly for image publishing) runs `release.sh publish-multiarch-manifest` to combine images from `amd64`, `arm64`, `s390x`, and `ppc64le` into a single tag for `kata-deploy` and `kata-deploy-job-dispatcher` [tools/packaging/release/release.sh:150-188](). This is done for both `quay.io` and `ghcr.io` [tools/packaging/release/release.sh:129-131]().
- **Release Workflow**: The `release.yaml` workflow is triggered manually (`workflow_dispatch`) to create a new GitHub release, build and push assets for all architectures, publish multi-arch images, and upload static tarballs to GitHub releases [.github/workflows/release.yaml:1-194](). The `release.sh` script handles creating release notes, tagging, and uploading assets [tools/packaging/release/release.sh:117-202]().

```mermaid
flowchart TD
    subgraph "Delivery Pipeline"
        Merge["Push to main"]
        ReleaseDispatch["Manual Release Trigger"]
        BuildAssets["build-kata-static-tarball-*"]
        PublishDeployImages["publish-kata-deploy-image-*"]
        PublishMonitorImages["publish-kata-monitor-image-*"]
        PublishMultiArchImages["publish-multi-arch-images (release.yaml)"]
        UploadStaticTarball["upload-multi-arch-static-tarball (release.yaml)"]
    end

    Merge --> BuildAssets
    BuildAssets --> PublishDeployImages
    BuildAssets --> PublishMonitorImages

    ReleaseDispatch --> BuildAssets
    BuildAssets --> PublishDeployImages
    BuildAssets --> PublishMonitorImages

    PublishDeployImages --> PublishMultiArchImages
    PublishMonitorImages --> PublishMultiArchImages
    PublishMultiArchImages --> UploadStaticTarball

    subgraph "External Registries"
        Quay["quay.io/kata-containers"]
        GHCR["ghcr.io/kata-containers"]
    end

    PublishMultiArchImages -- "pushes manifest" --> Quay
    PublishMultiArchImages -- "pushes manifest" --> GHCR
    UploadStaticTarball -- "uploads to GitHub Release" --> GitHubReleases["GitHub Releases"]
```

Sources:
- [.github/workflows/payload-after-push.yaml:1-212]()
- [ci/openshift-ci/cluster/install_kata.sh:1-62]()
- [ci/openshift-ci/run_smoke_test.sh]()
- [.github/workflows/release.yaml:1-194]()
- [tools/packaging/release/release.sh:117-202]()
- [tools/packaging/release/release.sh:150-188]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docs/Licensing-strategy.md](docs/Licensing-strategy.md)
- [docs/Unit-Test-Advice.md](docs/Unit-Test-Advice.md)
- [docs/code-pr-advice.md](docs/code-pr-advice.md)
- [docs/how-to/how-to-run-docker-with-kata.md](docs/how-to/how-to-run-docker-with-kata.md)
- [docs/presentations/README.md](docs/presentations/README.md)
- [docs/presentations/unit-testing/README.md](docs/presentations/unit-testing/README.md)
- [docs/presentations/unit-testing/kata-containers-unit-testing.md](docs/presentations/unit-testing/kata-containers-unit-testing.md)
- [src/agent/Makefile](src/agent/Makefile)
- [src/dragonball/Makefile](src/dragonball/Makefile)
- [src/libs/Makefile](src/libs/Makefile)
- [src/tools/agent-ctl/Makefile](src/tools/agent-ctl/Makefile)
- [src/tools/kata-ctl/.gitignore](src/tools/kata-ctl/.gitignore)
- [src/tools/kata-ctl/Makefile](src/tools/kata-ctl/Makefile)
- [src/tools/kata-ctl/README.md](src/tools/kata-ctl/README.md)
- [src/tools/kata-ctl/src/ops/version.rs.in](src/tools/kata-ctl/src/ops/version.rs.in)
- [src/tools/trace-forwarder/Makefile](src/tools/trace-forwarder/Makefile)
- [tools/osbuilder/.gitignore](tools/osbuilder/.gitignore)
- [tools/osbuilder/Makefile](tools/osbuilder/Makefile)
- [tools/osbuilder/dracut/add_libs.sh](tools/osbuilder/dracut/add_libs.sh)
- [tools/packaging/.gitignore](tools/packaging/.gitignore)
- [utils.mk](utils.mk)

</details>



The Kata Containers repository includes a suite of developer-facing tools designed to inspect the runtime environment, exercise the guest agent API, and generate security policies for confidential computing. These tools are primarily written in Rust and are located within the `src/tools/` directory.

### Tooling Overview

The developer tools bridge the gap between the host infrastructure and the guest VM environment. They facilitate debugging, performance monitoring, and security configuration.

| Tool | Primary Purpose | Key Components |
| :--- | :--- | :--- |
| `kata-ctl` | System diagnostics and sandbox operations | `check.rs`, `env_ops.rs`, `volume_ops.rs` |
| `agent-ctl` | Direct interaction with `kata-agent` gRPC/ttrpc | `client.rs`, `ttrpc` |
| `genpolicy` | OPA policy generation for Confidential Containers | `rules.rego`, `policy.rs`, `yaml.rs` |
| `trace-forwarder` | OpenTelemetry tracing for guest components | `Makefile` |
| `log-parser` | Aid in analyzing logs from the Kata runtime | `kata-log-parser` |

#### Code Entity Map: Tooling Distribution
This diagram shows how the developer tools relate to the core Kata components and where their logic resides.

```mermaid
graph TD
    subgraph "Host Space"
        KCTL["kata-ctl (src/tools/kata-ctl)"]
        GPOL["genpolicy (src/tools/genpolicy)"]
        ACTL["agent-ctl (src/tools/agent-ctl)"]
        TF["trace-forwarder (src/tools/trace-forwarder)"]
        LP["log-parser (src/tools/log-parser)"]
    end

    subgraph "Guest VM"
        AGENT["kata-agent (src/agent)"]
        POLICY["OPA Engine (agent-policy feature)"]
    end

    KCTL -- "inspects" --> HOST_OS["Host Kernel/CPU"]
    ACTL -- "ttrpc/vsock" --> AGENT
    GPOL -- "generates" --> REGO["rules.rego"]
    REGO -- "embedded in" --> POLICY
    GPOL -- "pulls" --> REGISTRY["Container Registry"]
    TF -- "forwards traces from" --> AGENT
    LP -- "parses logs from" --> AGENT

    style KCTL stroke-dasharray: 5 5
    style GPOL stroke-dasharray: 5 5
    style ACTL stroke-dasharray: 5 5
    style TF stroke-dasharray: 5 5
    style LP stroke-dasharray: 5 5
```
Sources: [Makefile:18-22](), [src/agent/Makefile:36-42](), [src/tools/kata-ctl/Makefile:10](), [src/tools/agent-ctl/Makefile:12]()

---

### kata-ctl
`kata-ctl` is the primary CLI utility for managing and inspecting the Kata Containers environment. It provides subcommands for checking host compatibility, retrieving environment information, and performing operations on active sandboxes. The tool is implemented in Rust and its build process is defined in its dedicated Makefile [src/tools/kata-ctl/Makefile]().

*   **System Checks**: Validates CPU flags (e.g., VMX/SVM) and KVM usability across different architectures.
*   **Environment Inspection**: Aggregates versioning info, kernel versions, and distribution details.
*   **Sandbox Operations**: Supports `exec` into running sandboxes and volume management.

For details, see [kata-ctl](#6.1).

**Key Entities:**
*   `check_cpu_flags`: Validates required hardware features [src/tools/kata-ctl/src/check.rs:78-85]().
*   `check_kvm_is_usable_generic`: Validates `/dev/kvm` access and API version [src/tools/kata-ctl/src/check.rs:105-160]().
*   `KATA_CTL_VERSION`: Environment variable used to embed version information into the binary [src/tools/kata-ctl/Makefile:22]().

Sources: [src/tools/kata-ctl/src/check.rs:1-160](), [src/tools/kata-ctl/src/ops/version.rs.in:1-10](), [src/tools/kata-ctl/Makefile:1-74]()

---

### agent-ctl and Tracing Tools
`agent-ctl` allows developers to bypass the standard container runtime (CRI) and send requests directly to the `kata-agent` running inside the guest VM. This is essential for testing new agent APIs or debugging low-level communication issues over `vsock`. The `trace-forwarder` and `log-parser` tools complement `agent-ctl` by providing mechanisms for observability.

*   **API Exercising**: Supports sending gRPC/ttrpc messages defined in the Kata protocols.
*   **Tracing**: The `trace-forwarder` tool is included to collect OpenTelemetry data from the guest and forward it to host-based collectors.
*   **Metrics**: The repository also includes tools for exporting vsock-based metrics, such as `vsock-exporter`.

For details, see [agent-ctl and Tracing Tools](#6.2).

**Key Entities:**
*   `ttrpc`: The transport protocol used for agent communication [src/tools/agent-ctl/Makefile:12]().
*   `kata-agent-ctl`: The binary name for the agent controller [src/tools/agent-ctl/Makefile:12]().
*   `trace-forwarder`: A tool listed in the main Makefile [Makefile:20]().

Sources: [src/tools/agent-ctl/Makefile:1-34](), [Makefile:18-21]()

---

### genpolicy Tool
`genpolicy` is a specialized tool for Confidential Containers (CoCo). It automates the creation of Open Policy Agent (OPA) policies by analyzing Kubernetes YAML resources and container images. The `AGENT_POLICY` feature in the `kata-agent` Makefile [src/agent/Makefile:36-42]() indicates the agent's capability to enforce these policies.

*   **Resource Analysis**: Parses `Pod`, `Deployment`, `DaemonSet`, and other K8s types to determine required permissions.
*   **Image Inspection**: Pulls container manifests from registries to extract `User`, `Env`, and `WorkingDir` metadata.
*   **Rego Generation**: Produces a `rules.rego` file that the `kata-agent` uses to enforce security boundaries at runtime.

For details, see [genpolicy Tool](#6.3).

#### Logic Flow: Policy Generation
This diagram maps the `genpolicy` internal logic to the code structures used to process Kubernetes resources.

```mermaid
graph LR
    subgraph "Input Processing"
        YAML["YAML File"] --> YP["yaml::new_k8s_resource"]
        YP --> K8S["Trait: K8sResource"]
    end

    subgraph "Metadata Retrieval"
        K8S --> REG["registry::Container::new"]
        REG -- "fetch" --> OCI["OCI Registry"]
    end

    subgraph "Policy Assembly"
        K8S --> PD["struct PolicyData"]
        REG --> PD
        REGO_BASE["rules.rego"] --> PD
    end

    PD --> OUTPUT["Final Policy (ConfigMap/Annotation)"]

    linkStyle 0,1,2,3,4,5,6,7 stroke-width:2px;
```
Sources: [src/tools/genpolicy/src/yaml.rs:136-218](), [src/tools/genpolicy/src/registry.rs:128-155](), [src/tools/genpolicy/src/policy.rs:49-67]()

**Key Entities:**
*   `K8sResource`: A trait implemented by types like `Pod`, `Deployment`, and `Job` [src/tools/genpolicy/src/yaml.rs:46-113]().
*   `AgentPolicy`: The central structure holding resources, config maps, and Rego rules [src/tools/genpolicy/src/policy.rs:31-47]().
*   `rules.rego`: The default OPA policy definitions [src/tools/genpolicy/rules.rego:1-60]().
*   `AGENT_POLICY`: Makefile variable to enable the policy feature in the agent [src/agent/Makefile:36-42]().

Sources: [src/tools/genpolicy/src/policy.rs:1-100](), [src/tools/genpolicy/src/yaml.rs:1-200](), [src/tools/genpolicy/rules.rego:1-100](), [src/agent/Makefile:36-42]()

---

# Page: kata-ctl

# kata-ctl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libs/kata-types/src/mount.rs](src/libs/kata-types/src/mount.rs)
- [src/runtime-rs/arch/powerpc64le-options.mk](src/runtime-rs/arch/powerpc64le-options.mk)
- [src/runtime-rs/arch/s390x-options.mk](src/runtime-rs/arch/s390x-options.mk)
- [src/runtime/arch/amd64-options.mk](src/runtime/arch/amd64-options.mk)
- [src/runtime/arch/arm64-options.mk](src/runtime/arch/arm64-options.mk)
- [src/runtime/arch/ppc64le-options.mk](src/runtime/arch/ppc64le-options.mk)
- [src/runtime/arch/s390x-options.mk](src/runtime/arch/s390x-options.mk)
- [src/runtime/data/completions/bash/kata-runtime](src/runtime/data/completions/bash/kata-runtime)
- [src/runtime/data/kata-collect-data.sh.in](src/runtime/data/kata-collect-data.sh.in)
- [src/tools/kata-ctl/Cargo.toml](src/tools/kata-ctl/Cargo.toml)
- [src/tools/kata-ctl/src/arch/aarch64/mod.rs](src/tools/kata-ctl/src/arch/aarch64/mod.rs)
- [src/tools/kata-ctl/src/arch/s390x/mod.rs](src/tools/kata-ctl/src/arch/s390x/mod.rs)
- [src/tools/kata-ctl/src/arch/x86_64/mod.rs](src/tools/kata-ctl/src/arch/x86_64/mod.rs)
- [src/tools/kata-ctl/src/args.rs](src/tools/kata-ctl/src/args.rs)
- [src/tools/kata-ctl/src/check.rs](src/tools/kata-ctl/src/check.rs)
- [src/tools/kata-ctl/src/main.rs](src/tools/kata-ctl/src/main.rs)
- [src/tools/kata-ctl/src/ops.rs](src/tools/kata-ctl/src/ops.rs)
- [src/tools/kata-ctl/src/ops/check_ops.rs](src/tools/kata-ctl/src/ops/check_ops.rs)
- [src/tools/kata-ctl/src/ops/env_ops.rs](src/tools/kata-ctl/src/ops/env_ops.rs)
- [src/tools/kata-ctl/src/ops/exec_ops.rs](src/tools/kata-ctl/src/ops/exec_ops.rs)
- [src/tools/kata-ctl/src/ops/factory_ops.rs](src/tools/kata-ctl/src/ops/factory_ops.rs)
- [src/tools/kata-ctl/src/ops/volume_ops.rs](src/tools/kata-ctl/src/ops/volume_ops.rs)
- [src/tools/kata-ctl/src/types.rs](src/tools/kata-ctl/src/types.rs)
- [src/tools/kata-ctl/src/utils.rs](src/tools/kata-ctl/src/utils.rs)

</details>



`kata-ctl` is a Rust-based utility designed for system administrators and developers to manage and inspect the Kata Containers environment. It provides a suite of tools for system requirement checks, environment information gathering, direct volume management, and debugging capabilities such as entering a running sandbox's guest VM.

## Overview and Architecture

`kata-ctl` is structured as a CLI application using `clap` for command parsing [src/tools/kata-ctl/src/args.rs:12-19](). It acts as a client to various Kata components, including the Kata Shim (via its management interface) and the Kata Agent [src/tools/kata-ctl/Cargo.toml:31-35]().

The tool is designed with architecture-specific modules to handle the unique requirements of `x86_64`, `s390x`, and `aarch64` [src/tools/kata-ctl/src/main.rs:12]().

### Component Interaction Diagram

This diagram illustrates how `kata-ctl` interacts with host resources and other Kata components.

"kata-ctl Component Interaction"
```mermaid
graph TD
    subgraph "Host Space"
        KCTL["kata-ctl binary"]
        PROC["/proc and /sys"]
        KVMD["/dev/kvm"]
        VSOCK["/dev/vhost-vsock"]
    end

    subgraph "Sandbox Space"
        SHIM["shim_interface::shim_mgmt::client::MgmtClient"]
        AGENT["agent (Guest VM)"]
    end

    KCTL -- "check/env" --> PROC
    KCTL -- "check_kvm_is_usable_generic()" --> KVMD
    KCTL -- "handle_exec()" --> VSOCK
    KCTL -- "handle_direct_volume()" --> SHIM
    SHIM -- "gRPC/ttrpc" --> AGENT
```
Sources: [src/tools/kata-ctl/src/ops/volume_ops.rs:21-24](), [src/tools/kata-ctl/src/check.rs:112-125](), [src/tools/kata-ctl/src/ops/exec_ops.rs:20-26]()

## Command Implementation

The core logic is divided into "Operations" (`ops`) modules that handle specific CLI subcommands.

### System Checks (`check`)
The `check` command validates if the host system is capable of running Kata Containers. It performs:
- **CPU Checks**: Verifies required flags (e.g., `vmx` for Intel, `sie` for s390x) [src/tools/kata-ctl/src/arch/x86_64/mod.rs:20-21](), [src/tools/kata-ctl/src/arch/s390x/mod.rs:21]().
- **KVM Checks**: Attempts to open `/dev/kvm` and execute `KVM_CREATE_VM` to ensure the hypervisor is usable [src/tools/kata-ctl/src/check.rs:105-155]().
- **Kernel Modules**: Checks for the presence and configuration of modules like `kvm_intel`, `vhost`, and `vhost_vsock` [src/tools/kata-ctl/src/arch/x86_64/mod.rs:55-82]().
- **Release Checks**: Fetches official release information from the Kata Containers GitHub API [src/tools/kata-ctl/src/check.rs:37-42]().

Sources: [src/tools/kata-ctl/src/ops/check_ops.rs:79-116]()

### Environment Inspection (`env`)
The `env` command collects comprehensive host and runtime metadata, returning it in a structured `EnvInfo` format [src/tools/kata-ctl/src/ops/env_ops.rs:212-230]().

| Entity | Code Reference | Description |
| :--- | :--- | :--- |
| `HostInfo` | [src/tools/kata-ctl/src/ops/env_ops.rs:23-40]() | Kernel version, Distro, CPU vendor/model, and Memory. |
| `HypervisorInfo` | [src/tools/kata-ctl/src/ops/env_ops.rs:169-206]() | VMM path, version, and security features like IOMMU. |
| `RuntimeInfo` | [src/tools/kata-ctl/src/ops/env_ops.rs:97-120]() | Shim path, version, and experimental feature flags. |

Sources: [src/tools/kata-ctl/src/ops/env_ops.rs]()

### Volume Operations (`direct-volume`)
This module allows manual management of block volumes assigned directly to Kata sandboxes. It communicates with the Kata Shim via the `MgmtClient` [src/tools/kata-ctl/src/ops/volume_ops.rs:21-26]().

- **Add**: Writes mount info to a path defined by `kata_direct_volume_root_path` [src/libs/kata-types/src/mount.rs:88-90]() [src/tools/kata-ctl/src/ops/volume_ops.rs:102-119]().
- **Stats/Resize**: Sends HTTP requests to the shim's management endpoint (e.g., `DIRECT_VOLUME_RESIZE_URL`) [src/tools/kata-ctl/src/ops/volume_ops.rs:58-99]().

Sources: [src/tools/kata-ctl/src/ops/volume_ops.rs]()

### Sandbox Exec (`exec`)
The `exec` command provides a debug console into the guest VM. It establishes a connection via `AF_VSOCK` or Hybrid VSOCK [src/tools/kata-ctl/src/ops/exec_ops.rs:20-33]().

"Exec Data Flow"
```mermaid
sequenceDiagram
    participant User
    participant KCTL as kata-ctl exec
    participant Shim as shim_interface::shim_mgmt::client::MgmtClient
    participant Agent as agent

    User->>KCTL: sandbox_id + vport
    KCTL->>Shim: GET /agent-url
    Shim-->>KCTL: vsock://CID:Port
    KCTL->>Agent: Connect AF_VSOCK (vport)
    KCTL->>User: Interactive Terminal (RAW mode)
```
Sources: [src/tools/kata-ctl/src/ops/exec_ops.rs:119-178](), [src/tools/kata-ctl/src/ops/exec_ops.rs:201-221]()

## Technical Details

### Architecture-Specific Dispatch
The tool uses a `CHECK_LIST` of `CheckItem` structures defined per architecture [src/tools/kata-ctl/src/arch/x86_64/mod.rs:34-53]().

"Architecture-Specific Check Dispatch"
```mermaid
graph TD
    A[kata-ctl check] --> B{Determine Architecture}
    B -- x86_64 --> C[x86_64::arch_specific::get_checks()]
    B -- s390x --> D[s390x::arch_specific::get_checks()]
    B -- aarch64 --> E[aarch64::arch_specific::get_checks()]
    C --> F{CheckItem List}
    D --> F
    E --> F
    F --> G[handle_builtin_check()]
    G --> H[CheckItem.fp()]
    H --> I[check_cpu(), check_kvm_is_usable(), etc.]
```
Sources: [src/tools/kata-ctl/src/ops/check_ops.rs:35-44](), [src/tools/kata-ctl/src/ops/check_ops.rs:48-51](), [src/tools/kata-ctl/src/arch/x86_64/mod.rs:34-53]()

- **x86_64**: Implements `unrestricted_guest_param_check` parameter validation for the `kvm_intel` module [src/tools/kata-ctl/src/arch/x86_64/mod.rs:156-182](). It also checks for CPU flags like `lm`, `sse4_1`, and `vmx` [src/tools/kata-ctl/src/arch/x86_64/mod.rs:20-21]().
- **s390x**: Checks for the `sie` (Start Interpretive Execution) feature [src/tools/kata-ctl/src/arch/s390x/mod.rs:21](). It also validates the `prot_virt` kernel command line parameter for Secure Execution [src/libs/kata-sys-util/src/protection.rs:191-203]().
- **aarch64**: Validates the existence of `/dev/kvm` and normalizes CPU vendor IDs (e.g., `0x41` to "ARM Limited") [src/tools/kata-ctl/src/arch/aarch64/mod.rs:51-56]().

Sources:
- [src/tools/kata-ctl/src/arch/x86_64/mod.rs]()
- [src/tools/kata-ctl/src/arch/s390x/mod.rs]()
- [src/tools/kata-ctl/src/arch/aarch64/mod.rs]()
- [src/libs/kata-sys-util/src/protection.rs]()

### Cross-Compilation Support
`kata-ctl` handles target-specific dependencies in its `Cargo.toml`. For example, it switches between `native-tls` and `rustls-tls` depending on whether the target is `s390x` [src/tools/kata-ctl/Cargo.toml:62-74]().

Sources: [src/tools/kata-ctl/Cargo.toml]()

### Security and Privilege Management
Many operations (like KVM ioctls or direct volume management) require root privileges. The utility includes a `drop_privs` function using the `privdrop` crate to switch to a non-privileged user (`nobody`) for operations that do not require elevated access [src/tools/kata-ctl/src/utils.rs:13-27]().

Sources: [src/tools/kata-ctl/src/utils.rs:13-27]()

---

# Page: agent-ctl and Tracing Tools

# agent-ctl and Tracing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tracing.md](docs/tracing.md)
- [src/agent/src/watcher.rs](src/agent/src/watcher.rs)
- [src/agent/vsock-exporter/Cargo.toml](src/agent/vsock-exporter/Cargo.toml)
- [src/agent/vsock-exporter/src/lib.rs](src/agent/vsock-exporter/src/lib.rs)
- [src/tools/agent-ctl/Cargo.toml](src/tools/agent-ctl/Cargo.toml)
- [src/tools/agent-ctl/src/client.rs](src/tools/agent-ctl/src/client.rs)
- [src/tools/agent-ctl/src/image.rs](src/tools/agent-ctl/src/image.rs)
- [src/tools/agent-ctl/src/main.rs](src/tools/agent-ctl/src/main.rs)
- [src/tools/agent-ctl/src/types.rs](src/tools/agent-ctl/src/types.rs)
- [src/tools/agent-ctl/src/utils.rs](src/tools/agent-ctl/src/utils.rs)
- [src/tools/agent-ctl/src/vm/mod.rs](src/tools/agent-ctl/src/vm/mod.rs)
- [src/tools/agent-ctl/src/vm/share_fs_utils.rs](src/tools/agent-ctl/src/vm/share_fs_utils.rs)
- [src/tools/agent-ctl/src/vm/vm_ops.rs](src/tools/agent-ctl/src/vm/vm_ops.rs)
- [src/tools/agent-ctl/src/vm/vm_utils.rs](src/tools/agent-ctl/src/vm/vm_utils.rs)
- [src/tools/trace-forwarder/Cargo.toml](src/tools/trace-forwarder/Cargo.toml)
- [src/tools/trace-forwarder/README.md](src/tools/trace-forwarder/README.md)
- [src/tools/trace-forwarder/src/handler.rs](src/tools/trace-forwarder/src/handler.rs)
- [src/tools/trace-forwarder/src/main.rs](src/tools/trace-forwarder/src/main.rs)
- [src/tools/trace-forwarder/src/server.rs](src/tools/trace-forwarder/src/server.rs)
- [src/tools/trace-forwarder/src/tracer.rs](src/tools/trace-forwarder/src/tracer.rs)
- [src/tools/trace-forwarder/src/utils.rs](src/tools/trace-forwarder/src/utils.rs)

</details>



This page documents the specialized utilities used to interact with the Kata Agent, monitor sandbox health, and collect telemetry data. These tools are essential for debugging the guest-host communication channel and gathering performance metrics.

## agent-ctl

`kata-agent-ctl` is a low-level diagnostic tool designed to directly exercise the `kata-agent` ttRPC API from the host. It allows developers to bypass the standard OCI runtime flow to test agent features, validate API behavior, and troubleshoot guest issues.

### Architecture and Implementation

The tool is implemented in Rust and acts as a ttRPC client [src/tools/agent-ctl/Cargo.toml:13-35](). It can connect to the agent via AF_VSOCK or AF_UNIX sockets [src/tools/agent-ctl/src/client.rs:13-13]().

#### Key Components
- **Command Dispatcher**: Maps string command names to internal handler functions [src/tools/agent-ctl/src/client.rs:117-300]().
- **State Management**: Uses an `Options` map to share state (like Sandbox IDs or Container IDs) between sequential commands [src/tools/agent-ctl/src/utils.rs:141-179]().
- **OCI Integration**: Can load OCI `config.json` files to populate `CreateContainerRequest` structures [src/tools/agent-ctl/src/utils.rs:35-40]().

### Command Flow: Natural Language to Code Entity
The following diagram illustrates how a user command (e.g., `CreateSandbox`) traverses the tool to reach the Agent.

**agent-ctl Command Execution Flow**
```mermaid
graph TD
    User["User Command Line"] -- "executes" --> Main["main() src/tools/agent-ctl/src/main.rs"]
    Main -- "parses" --> Client["AgentServiceClient src/tools/agent-ctl/src/client.rs"]
    
    subgraph "Command Mapping"
        Map["AGENT_CMDS Table"] -- "lookup" --> Handler["agent_cmd_sandbox_create"]
    end
    
    Client -- "calls" --> Handler
    Handler -- "serializes" --> Proto["protocols::agent::CreateSandboxRequest"]
    Proto -- "ttRPC" --> Agent["kata-agent (Guest)"]

    style Handler stroke-dasharray: 5 5
```
Sources: [src/tools/agent-ctl/src/client.rs:117-157](), [src/tools/agent-ctl/src/utils.rs:141-213]()

### Supported API Operations
The tool supports nearly the entire `AgentService` and `Health` service definitions, including:
- **Sandbox Lifecycle**: `CreateSandbox`, `DestroySandbox` [src/tools/agent-ctl/src/client.rs:154-162]().
- **Container Lifecycle**: `CreateContainer`, `StartContainer`, `RemoveContainer` [src/tools/agent-ctl/src/client.rs:149-237]().
- **Networking**: `AddARPNeighbors`, `UpdateInterface`, `UpdateRoutes` [src/tools/agent-ctl/src/client.rs:118-285]().
- **Policy**: `SetPolicy` for managing Agent Policy enforcement [src/tools/agent-ctl/src/client.rs:254-258]().

Sources: [src/tools/agent-ctl/src/client.rs:117-300]()

---

## Metrics Collection and Monitoring

Kata Containers provides a multi-layered metrics architecture that aggregates data from the host shim, the guest hypervisor, and the agent.

### kata-monitor
`kata-monitor` is a centralized service that gathers Prometheus metrics from all running shims on a host [src/runtime/pkg/kata-monitor/monitor.go:41-44]().

- **Sandbox Discovery**: It watches the filesystem (typically `/run/vc`) for new sandbox directories using `fsnotify` [src/runtime/pkg/kata-monitor/monitor.go:83-100]().
- **CRI Integration**: It queries the CRI runtime (containerd/CRI-O) to associate Sandbox IDs with Kubernetes metadata like Pod name and namespace [src/runtime/pkg/kata-monitor/cri.go:116-160]().
- **Aggregation**: When a `/metrics` request is received, it concurrently scrapes each shim's management endpoint and merges the results [src/runtime/pkg/kata-monitor/metrics.go:165-205]().

### Shim Management Endpoint
Each shim exposes a management server (usually a Unix socket) that provides:
- **Metrics**: Combines Go runtime metrics with Agent-provided metrics [src/runtime/pkg/containerd-shim-v2/shim_management.go:69-118]().
- **Agent URL**: Returns the socket address for the agent [src/runtime/pkg/containerd-shim-v2/shim_management.go:57-66]().
- **Pprof**: Exposes profiling data for the shim process [src/runtime/pkg/kata-monitor/pprof.go:98-105]().

**Metrics Data Flow**
```mermaid
graph RL
    Prom["Prometheus Server"] -- "GET /metrics" --> KM["kata-monitor"]
    KM -- "gRPC/ttRPC" --> Shim["kata-shim-v2"]
    Shim -- "GetAgentMetrics" --> Agent["kata-agent (Guest)"]
    Agent -- "collects" --> Stats["Guest OS /proc /sys"]
    
    subgraph "Host"
        KM
        Shim
    end
    subgraph "Guest VM"
        Agent
        Stats
    end
```
Sources: [src/runtime/pkg/kata-monitor/metrics.go:74-146](), [src/runtime/pkg/containerd-shim-v2/shim_management.go:94-118]()

---

## Tracing and Telemetry

Kata Containers supports OpenTelemetry (OTEL) for distributed tracing of request lifecycles across the host and guest.

### trace-forwarder
The `trace-forwarder` is a Rust-based tool [src/tools/trace-forwarder/Cargo.toml:1-11]() that runs on the host and is responsible for receiving trace spans from the `kata-agent` (running inside the guest) and forwarding them to an OpenTelemetry collector. It acts as a bridge for telemetry data across the VM boundary.

The `trace-forwarder` listens for incoming connections on a VSOCK port [src/tools/trace-forwarder/src/main.rs:24-26](). It supports both standard VSOCK (for QEMU) and Hybrid VSOCK (for Cloud Hypervisor and Firecracker) [src/tools/trace-forwarder/src/main.rs:59-70](). When using Hybrid VSOCK, it may require root privileges initially to create the necessary socket paths, but then drops privileges [src/tools/trace-forwarder/src/main.rs:80-88]().

The communication protocol involves a header specifying the payload length, followed by the serialized trace span data [src/tools/trace-forwarder/src/handler.rs:19-25](). The `trace-forwarder` uses the `opentelemetry` and `opentelemetry-otlp` crates to create an OTLP trace exporter, which then sends the received spans to a configured OTLP endpoint (e.g., `http://localhost:4317`) [src/tools/trace-forwarder/src/tracer.rs:12-22]().

### vsock-exporter
The `vsock-exporter` is a Rust library used by the `kata-agent` to export OpenTelemetry trace spans over AF_VSOCK [src/agent/vsock-exporter/Cargo.toml:1-4](). It serializes `SpanData` into a byte vector and sends it to the `trace-forwarder` on the host [src/agent/vsock-exporter/src/lib.rs:83-96](). The exporter handles connection management, attempting to reconnect if the VSOCK connection is lost [src/agent/vsock-exporter/src/lib.rs:114-130]().

The `vsock-exporter` uses a simple protocol: a fixed-size header (8 bytes) containing the length of the serialized payload, followed by the payload itself [src/agent/vsock-exporter/src/lib.rs:32-33](). This allows the receiver (the `trace-forwarder`) to know exactly how many bytes to read for each trace span [src/agent/vsock-exporter/src/lib.rs:87-91]().

### Guest Watcher
The Agent includes a `Watcher` subsystem that monitors specific filesystems (like `tmpfs` mounts used for volume sharing) [src/agent/src/watcher.rs:45-60](). While primarily for file synchronization, it generates debug logs and events that are vital for tracing file-passthrough performance [src/agent/src/watcher.rs:180-190]().

**Telemetry Data Flow**
```mermaid
graph TD
    Agent["kata-agent (Guest)"] -- "Generates SpanData" --> VsockExporter["vsock-exporter src/agent/vsock-exporter/src/lib.rs"]
    VsockExporter -- "Serializes & Sends (VSOCK)" --> TraceForwarder["trace-forwarder src/tools/trace-forwarder/src/main.rs"]
    TraceForwarder -- "Creates OTLP Exporter" --> OTLPExporter["opentelemetry-otlp src/tools/trace-forwarder/src/tracer.rs"]
    OTLPExporter -- "Sends (gRPC/HTTP)" --> OTELCollector["OpenTelemetry Collector (Host)"]
    OTELCollector -- "Processes" --> MonitoringSystem["Monitoring System (e.g., Jaeger, Prometheus)"]

    subgraph "Guest VM"
        Agent
        VsockExporter
    end
    subgraph "Host"
        TraceForwarder
        OTLPExporter
        OTELCollector
        MonitoringSystem
    end
```
Sources: [src/agent/vsock-exporter/Cargo.toml:1-22](), [src/agent/vsock-exporter/src/lib.rs:77-97](), [src/tools/trace-forwarder/Cargo.toml:1-33](), [src/tools/trace-forwarder/src/main.rs:24-26](), [src/tools/trace-forwarder/src/handler.rs:19-25](), [src/tools/trace-forwarder/src/tracer.rs:12-22]()

**Telemetry Code Entities**
| Component | Code Path | Role |
| :--- | :--- | :--- |
| `vsock-exporter` | `src/agent/vsock-exporter/` | Transmits metrics/traces via VSOCK |
| `trace-forwarder` | `src/tools/trace-forwarder/` | Receives traces from guest, forwards to OTEL collector |
| `Watcher` | `src/agent/src/watcher.rs` | Monitors filesystem changes in guest |
| `AgentPolicy` | `src/agent/src/policy.rs` | Enforces and logs policy decisions |
| `KataMonitor` | `src/runtime/pkg/kata-monitor/` | Aggregates host/guest telemetry |

Sources: [src/agent/vsock-exporter/Cargo.toml:1-22](), [src/agent/src/watcher.rs:28-43](), [src/tools/trace-forwarder/Cargo.toml:1-33]()

---

# Page: genpolicy Tool

# genpolicy Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/genpolicy/Cargo.toml](src/tools/genpolicy/Cargo.toml)
- [src/tools/genpolicy/Makefile](src/tools/genpolicy/Makefile)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-aks-cbl-mariner-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-aks-cbl-mariner-drop-in.json)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-aks-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-aks-drop-in.json)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-drop-in.json)
- [src/tools/genpolicy/genpolicy-settings.json](src/tools/genpolicy/genpolicy-settings.json)
- [src/tools/genpolicy/rules.rego](src/tools/genpolicy/rules.rego)
- [src/tools/genpolicy/src/config_map.rs](src/tools/genpolicy/src/config_map.rs)
- [src/tools/genpolicy/src/cronjob.rs](src/tools/genpolicy/src/cronjob.rs)
- [src/tools/genpolicy/src/daemon_set.rs](src/tools/genpolicy/src/daemon_set.rs)
- [src/tools/genpolicy/src/deployment.rs](src/tools/genpolicy/src/deployment.rs)
- [src/tools/genpolicy/src/job.rs](src/tools/genpolicy/src/job.rs)
- [src/tools/genpolicy/src/lib.rs](src/tools/genpolicy/src/lib.rs)
- [src/tools/genpolicy/src/list.rs](src/tools/genpolicy/src/list.rs)
- [src/tools/genpolicy/src/main.rs](src/tools/genpolicy/src/main.rs)
- [src/tools/genpolicy/src/mount_and_storage.rs](src/tools/genpolicy/src/mount_and_storage.rs)
- [src/tools/genpolicy/src/no_policy.rs](src/tools/genpolicy/src/no_policy.rs)
- [src/tools/genpolicy/src/pod.rs](src/tools/genpolicy/src/pod.rs)
- [src/tools/genpolicy/src/policy.rs](src/tools/genpolicy/src/policy.rs)
- [src/tools/genpolicy/src/registry.rs](src/tools/genpolicy/src/registry.rs)
- [src/tools/genpolicy/src/registry_containerd.rs](src/tools/genpolicy/src/registry_containerd.rs)
- [src/tools/genpolicy/src/replica_set.rs](src/tools/genpolicy/src/replica_set.rs)
- [src/tools/genpolicy/src/replication_controller.rs](src/tools/genpolicy/src/replication_controller.rs)
- [src/tools/genpolicy/src/secret.rs](src/tools/genpolicy/src/secret.rs)
- [src/tools/genpolicy/src/settings.rs](src/tools/genpolicy/src/settings.rs)
- [src/tools/genpolicy/src/stateful_set.rs](src/tools/genpolicy/src/stateful_set.rs)
- [src/tools/genpolicy/src/utils.rs](src/tools/genpolicy/src/utils.rs)
- [src/tools/genpolicy/src/yaml.rs](src/tools/genpolicy/src/yaml.rs)
- [src/tools/genpolicy/tests/policy/main.rs](src/tools/genpolicy/tests/policy/main.rs)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/generate_name/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/generate_name/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/gid/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/gid/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/network_namespace/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/network_namespace/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/fsgroup/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/fsgroup/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/runas/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/runas/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/supplemental_groups/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/supplemental_groups/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/sysctls/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/sysctls/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/config_map/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/config_map/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/container_image/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/container_image/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/emptydir/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/volumes/emptydir/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/state/createcontainer/testcases.json](src/tools/genpolicy/tests/policy/testdata/state/createcontainer/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/state/execprocess/testcases.json](src/tools/genpolicy/tests/policy/testdata/state/execprocess/testcases.json)
- [src/tools/genpolicy/tests/policy/testdata/state/execprocessdeployment/testcases.json](src/tools/genpolicy/tests/policy/testdata/state/execprocessdeployment/testcases.json)

</details>



The `genpolicy` tool is a utility designed to automate the generation of Rego-based security policies for the Kata Containers agent. These policies are essential for Confidential Containers (CoCo), where the guest environment must be protected against unauthorized host-side requests. The tool consumes Kubernetes YAML files (e.g., Pods, Deployments) and generates a policy that restricts the Kata Agent to only those operations required by the specific workload.

## Architecture and Data Flow

The `genpolicy` tool operates by parsing Kubernetes resources, fetching container image metadata from registries, and merging this information with a set of default rules and user-defined settings.

### System Flow: YAML to Rego Policy

The following diagram illustrates the transformation process from a Kubernetes manifest to an encoded Agent policy.

**Transformation Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        YAML["K8s YAML (Pod/Deployment)"]
        Settings["genpolicy-settings.json"]
        Rules["rules.rego"]
    end

    subgraph "genpolicy Execution"
        Parser["yaml::new_k8s_resource"]
        Registry["registry::Container::new / registry::Container::new_containerd_pull"]
        PolicyGen["policy::AgentPolicy::from_files"]
    end

    subgraph "Output Space"
        Rego["Rego Policy Text"]
        InitData["initdata Annotation"]
    end

    YAML --> Parser
    Parser --> PolicyGen
    Settings --> PolicyGen
    Rules --> PolicyGen
    
    Registry -- "Fetch User/Env/Layers" --> PolicyGen
    PolicyGen --> Rego
    Rego -- "Base64 Encode" --> InitData
```
Sources: [src/tools/genpolicy/src/main.rs:50-57](), [src/tools/genpolicy/src/yaml.rs:136-143](), [src/tools/genpolicy/src/policy.rs:31-47]()

## Core Components

### 1. Kubernetes Resource Parsing
The tool implements a trait `K8sResource` [src/tools/genpolicy/src/yaml.rs:46-113]() for various Kubernetes objects. This allows `genpolicy` to extract security contexts, volume mounts, and container specifications from different controllers.

*   **Supported Resources:** Pod, Deployment, DaemonSet, StatefulSet, Job, CronJob, ReplicaSet, and ReplicationController [src/tools/genpolicy/src/yaml.rs:144-218]().
*   **Implementation:** The function `new_k8s_resource` [src/tools/genpolicy/src/yaml.rs:136]() uses `serde_ignored` to detect unsupported fields in the input YAML, ensuring the generated policy is based on a fully understood specification.

### 2. Registry Interaction
To generate accurate policies, `genpolicy` must know the internal state of the container images (e.g., default User, WorkingDir, and environment variables).

*   **Standard Pull:** Uses `oci_client` to pull manifests and config layers directly from registries [src/tools/genpolicy/src/registry.rs:128-155]().
*   **Containerd Integration:** If a containerd socket is provided via `--containerd-socket-path`, the tool can use the local `ImageServiceClient` to query image status and layers [src/tools/genpolicy/src/registry_containerd.rs:31-55]().
*   **Layer Analysis:** It parses `/etc/passwd` and `/etc/group` within image layers to resolve usernames to UIDs/GIDs [src/tools/genpolicy/src/registry.rs:186-200]().

### 3. Policy Logic (Rego)
The heart of the enforcement is `rules.rego`. This file defines the allow/deny logic for every Kata Agent gRPC call.

| Request Type | Default Action | Logic Summary |
| :--- | :--- | :--- |
| `CreateContainerRequest` | `false` | Validates OCI spec, Mounts, and Devices against `policy_data`. |
| `ExecProcessRequest` | `false` | Restricts execution to specific commands and arguments. |
| `CopyFileRequest` | `false` | Only allows copying files to pre-approved guest paths. |
| `DestroySandboxRequest` | `true` | Generally allowed to ensure cleanup. |
| `StatsContainerRequest` | `true` | Allowed for monitoring. |

Sources: [src/tools/genpolicy/rules.rego:13-52](), [src/tools/genpolicy/rules.rego:60-121]()

## Code Entity Mapping

This diagram bridges the natural language concepts to the specific Rust structs and functions used in the implementation.

**Entity Relationship Diagram**
```mermaid
classDiagram
    class AgentPolicy {
        +resources: Vec<K8sResource>
        +rules: String
        +config: Config
        +from_files(config)
        +export_policy()
    }
    class K8sResource {
        <<trait>>
        +init()
        +get_containers()
        +generate_initdata_anno()
    }
    class PolicyData {
        +containers: Vec<ContainerPolicy>
        +common: CommonData
        +request_defaults: RequestDefaults
    }
    class registry::Container {
        +image: String
        +config_layer: DockerConfigLayer
        +passwd: String
        +new()
        +new_containerd_pull()
    }
    class pod::Pod
    class deployment::Deployment
    class pod::Container

    AgentPolicy "1" *-- "many" K8sResource
    AgentPolicy "1" *-- "1" PolicyData
    K8sResource <|-- pod::Pod
    K8sResource <|-- deployment::Deployment
    pod::Pod "1" *-- "many" pod::Container
    pod::Container "1" *-- "1" registry::Container
```
Sources: [src/tools/genpolicy/src/policy.rs:31-67](), [src/tools/genpolicy/src/yaml.rs:46-113](), [src/tools/genpolicy/src/registry.rs:28-35](), [src/tools/genpolicy/src/registry_containerd.rs:30-37](), [src/tools/genpolicy/src/pod.rs:28-35](), [src/tools/genpolicy/src/deployment.rs:28-35]()

## Configuration and Settings

The tool relies on `genpolicy-settings.json` to define environment-specific defaults that are not present in Kubernetes YAMLs but are required for the OCI spec.

*   **Pause Container:** Defines the OCI spec for the infra/pause container, including standard mounts like `/dev/shm` and `/etc/resolv.conf` [src/tools/genpolicy/genpolicy-settings.json:2-73]().
*   **Volume Drivers:** Maps Kubernetes volume types (e.g., `emptyDir`) to specific storage drivers and mount options used by the Kata Agent [src/tools/genpolicy/genpolicy-settings.json:154-180](). The `mount_and_storage` module handles the logic for generating policy mounts and storage based on these settings [src/tools/genpolicy/src/mount_and_storage.rs:24-78]().
*   **JSON Patching:** Supports "drop-in" configurations in `genpolicy-settings.d/`. These are RFC 6902 JSON Patch documents used to modify the base settings without editing the main file [src/tools/genpolicy/src/settings.rs:87-138]().

## Usage in Confidential Containers

In a Confidential Containers deployment, the generated policy is typically embedded into the `initdata`.

1.  **Generation:** `genpolicy` is run against the workload YAML.
2.  **Annotation:** The tool generates a `kata-containers.io/confidential-container-policy` annotation or includes the policy in the `KATA_ANNO_CFG_HYPERVISOR_INIT_DATA` [src/tools/genpolicy/src/yaml.rs:54-56]().
3.  **Injection:** The runtime passes this policy to the guest during VM initialization.
4.  **Enforcement:** The `kata-agent` initializes its OPA (Open Policy Agent) engine with this Rego text. Every subsequent gRPC request is checked against the policy before execution [src/tools/genpolicy/tests/policy/main.rs:155-162]().

Sources: [src/tools/genpolicy/src/policy.rs:43-46](), [src/tools/genpolicy/src/utils.rs:116-134](), [src/tools/genpolicy/src/yaml.rs:29-32]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/Toolchain-Guidance.md](docs/Toolchain-Guidance.md)
- [docs/how-to/how-to-set-sandbox-config-kata.md](docs/how-to/how-to-set-sandbox-config-kata.md)
- [docs/quick-start-guide.md](docs/quick-start-guide.md)
- [src/agent/Cargo.toml](src/agent/Cargo.toml)
- [src/agent/rustjail/Cargo.toml](src/agent/rustjail/Cargo.toml)
- [src/agent/rustjail/src/container.rs](src/agent/rustjail/src/container.rs)
- [src/agent/rustjail/src/lib.rs](src/agent/rustjail/src/lib.rs)
- [src/agent/rustjail/src/mount.rs](src/agent/rustjail/src/mount.rs)
- [src/agent/rustjail/src/process.rs](src/agent/rustjail/src/process.rs)
- [src/agent/rustjail/src/validator.rs](src/agent/rustjail/src/validator.rs)
- [src/agent/src/config.rs](src/agent/src/config.rs)
- [src/agent/src/main.rs](src/agent/src/main.rs)
- [src/agent/src/mount.rs](src/agent/src/mount.rs)
- [src/agent/src/namespace.rs](src/agent/src/namespace.rs)
- [src/agent/src/netlink.rs](src/agent/src/netlink.rs)
- [src/agent/src/rpc.rs](src/agent/src/rpc.rs)
- [src/agent/src/sandbox.rs](src/agent/src/sandbox.rs)
- [src/agent/src/signal.rs](src/agent/src/signal.rs)
- [src/agent/src/uevent.rs](src/agent/src/uevent.rs)
- [src/runtime-rs/README.md](src/runtime-rs/README.md)
- [src/runtime-rs/crates/hypervisor/src/ch/mod.rs](src/runtime-rs/crates/hypervisor/src/ch/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs](src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs)
- [src/runtime-rs/crates/hypervisor/src/dragonball/mod.rs](src/runtime-rs/crates/hypervisor/src/dragonball/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/lib.rs](src/runtime-rs/crates/hypervisor/src/lib.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs](src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/inner.rs](src/runtime-rs/crates/hypervisor/src/qemu/inner.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/mod.rs](src/runtime-rs/crates/hypervisor/src/qemu/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs](src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs)
- [src/runtime-rs/crates/hypervisor/src/utils.rs](src/runtime-rs/crates/hypervisor/src/utils.rs)
- [src/runtime-rs/crates/runtimes/common/src/message.rs](src/runtime-rs/crates/runtimes/common/src/message.rs)
- [src/runtime-rs/crates/runtimes/src/manager.rs](src/runtime-rs/crates/runtimes/src/manager.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/lib.rs](src/runtime-rs/crates/runtimes/virt_container/src/lib.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs](src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs)
- [src/runtime-rs/crates/shim-ctl/README.md](src/runtime-rs/crates/shim-ctl/README.md)
- [src/runtime-rs/docs/images/crate-overview.drawio](src/runtime-rs/docs/images/crate-overview.drawio)
- [src/runtime-rs/docs/images/crate-overview.svg](src/runtime-rs/docs/images/crate-overview.svg)
- [src/runtime/pkg/katautils/config-settings.go.in](src/runtime/pkg/katautils/config-settings.go.in)
- [src/runtime/pkg/katautils/config.go](src/runtime/pkg/katautils/config.go)
- [src/runtime/pkg/katautils/config_test.go](src/runtime/pkg/katautils/config_test.go)
- [src/runtime/pkg/oci/utils.go](src/runtime/pkg/oci/utils.go)
- [src/runtime/pkg/oci/utils_test.go](src/runtime/pkg/oci/utils_test.go)
- [src/runtime/virtcontainers/clh.go](src/runtime/virtcontainers/clh.go)
- [src/runtime/virtcontainers/clh_test.go](src/runtime/virtcontainers/clh_test.go)
- [src/runtime/virtcontainers/documentation/api/1.0/api.md](src/runtime/virtcontainers/documentation/api/1.0/api.md)
- [src/runtime/virtcontainers/fc.go](src/runtime/virtcontainers/fc.go)
- [src/runtime/virtcontainers/hypervisor.go](src/runtime/virtcontainers/hypervisor.go)
- [src/runtime/virtcontainers/mock_hypervisor.go](src/runtime/virtcontainers/mock_hypervisor.go)
- [src/runtime/virtcontainers/mock_hypervisor_test.go](src/runtime/virtcontainers/mock_hypervisor_test.go)
- [src/runtime/virtcontainers/persist.go](src/runtime/virtcontainers/persist.go)
- [src/runtime/virtcontainers/persist/api/config.go](src/runtime/virtcontainers/persist/api/config.go)
- [src/runtime/virtcontainers/pkg/annotations/annotations.go](src/runtime/virtcontainers/pkg/annotations/annotations.go)
- [src/runtime/virtcontainers/qemu.go](src/runtime/virtcontainers/qemu.go)
- [src/runtime/virtcontainers/vm.go](src/runtime/virtcontainers/vm.go)
- [src/tools/genpolicy/Cargo.toml](src/tools/genpolicy/Cargo.toml)
- [src/tools/genpolicy/Makefile](src/tools/genpolicy/Makefile)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-aks-cbl-mariner-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-aks-cbl-mariner-drop-in.json)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-aks-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-aks-drop-in.json)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-drop-in.json)
- [src/tools/genpolicy/genpolicy-settings.json](src/tools/genpolicy/genpolicy-settings.json)
- [src/tools/genpolicy/rules.rego](src/tools/genpolicy/rules.rego)
- [src/tools/genpolicy/src/lib.rs](src/tools/genpolicy/src/lib.rs)
- [src/tools/genpolicy/src/main.rs](src/tools/genpolicy/src/main.rs)
- [src/tools/genpolicy/src/mount_and_storage.rs](src/tools/genpolicy/src/mount_and_storage.rs)
- [src/tools/genpolicy/src/policy.rs](src/tools/genpolicy/src/policy.rs)
- [src/tools/genpolicy/src/registry.rs](src/tools/genpolicy/src/registry.rs)
- [src/tools/genpolicy/src/registry_containerd.rs](src/tools/genpolicy/src/registry_containerd.rs)
- [src/tools/genpolicy/src/settings.rs](src/tools/genpolicy/src/settings.rs)
- [src/tools/genpolicy/src/utils.rs](src/tools/genpolicy/src/utils.rs)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/fsgroup/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/fsgroup/testcases.json)
- [tests/README.md](tests/README.md)
- [tools/osbuilder/image-builder/Dockerfile](tools/osbuilder/image-builder/Dockerfile)
- [tools/osbuilder/image-builder/image_builder.sh](tools/osbuilder/image-builder/image_builder.sh)
- [tools/osbuilder/initrd-builder/initrd_builder.sh](tools/osbuilder/initrd-builder/initrd_builder.sh)
- [tools/osbuilder/rootfs-builder/alpine/Dockerfile.in](tools/osbuilder/rootfs-builder/alpine/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/centos/Dockerfile.in](tools/osbuilder/rootfs-builder/centos/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/debian/Dockerfile.in](tools/osbuilder/rootfs-builder/debian/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/nvidia/Dockerfile.in](tools/osbuilder/rootfs-builder/nvidia/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_chroot.sh](tools/osbuilder/rootfs-builder/nvidia/nvidia_chroot.sh)
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh](tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh)
- [tools/osbuilder/rootfs-builder/rootfs.sh](tools/osbuilder/rootfs-builder/rootfs.sh)
- [tools/osbuilder/rootfs-builder/template/Dockerfile.template](tools/osbuilder/rootfs-builder/template/Dockerfile.template)
- [tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in](tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/ubuntu/config.sh](tools/osbuilder/rootfs-builder/ubuntu/config.sh)
- [tools/osbuilder/rootfs-builder/ubuntu/rootfs_lib.sh](tools/osbuilder/rootfs-builder/ubuntu/rootfs_lib.sh)
- [tools/osbuilder/scripts/lib.sh](tools/osbuilder/scripts/lib.sh)
- [tools/packaging/guest-image/build_image.sh](tools/packaging/guest-image/build_image.sh)
- [tools/packaging/kata-deploy/binary/Cargo.toml](tools/packaging/kata-deploy/binary/Cargo.toml)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs](tools/packaging/kata-deploy/binary/src/artifacts/install.rs)
- [tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs](tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs)
- [tools/packaging/kata-deploy/binary/src/config.rs](tools/packaging/kata-deploy/binary/src/config.rs)
- [tools/packaging/kata-deploy/binary/src/main.rs](tools/packaging/kata-deploy/binary/src/main.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs](tools/packaging/kata-deploy/binary/src/runtime/containerd.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/crio.rs](tools/packaging/kata-deploy/binary/src/runtime/crio.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/lifecycle.rs](tools/packaging/kata-deploy/binary/src/runtime/lifecycle.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/manager.rs](tools/packaging/kata-deploy/binary/src/runtime/manager.rs)
- [tools/packaging/kata-deploy/binary/src/utils/dbus.rs](tools/packaging/kata-deploy/binary/src/utils/dbus.rs)
- [tools/packaging/kata-deploy/binary/src/utils/logging.rs](tools/packaging/kata-deploy/binary/src/utils/logging.rs)
- [tools/packaging/kata-deploy/binary/src/utils/mod.rs](tools/packaging/kata-deploy/binary/src/utils/mod.rs)
- [tools/packaging/kata-deploy/binary/src/utils/system.rs](tools/packaging/kata-deploy/binary/src/utils/system.rs)
- [tools/packaging/kata-deploy/binary/src/utils/systemd.rs](tools/packaging/kata-deploy/binary/src/utils/systemd.rs)
- [tools/packaging/kata-deploy/binary/src/utils/toml.rs](tools/packaging/kata-deploy/binary/src/utils/toml.rs)
- [tools/packaging/kata-deploy/binary/src/utils/yaml.rs](tools/packaging/kata-deploy/binary/src/utils/yaml.rs)
- [tools/packaging/kata-deploy/helm-chart/README.md](tools/packaging/kata-deploy/helm-chart/README.md)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-monitor.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-monitor.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml)
- [tools/packaging/kata-deploy/local-build/Makefile](tools/packaging/kata-deploy/local-build/Makefile)
- [tools/packaging/kata-deploy/local-build/dockerbuild/Dockerfile](tools/packaging/kata-deploy/local-build/dockerbuild/Dockerfile)
- [tools/packaging/kata-deploy/local-build/dockerbuild/install_oras.sh](tools/packaging/kata-deploy/local-build/dockerbuild/install_oras.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh)
- [tools/packaging/kernel/build-kernel.sh](tools/packaging/kernel/build-kernel.sh)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in)
- [tools/packaging/kernel/kata_config_version](tools/packaging/kernel/kata_config_version)
- [tools/packaging/kernel/patches/5.16.x/no_patches.txt](tools/packaging/kernel/patches/5.16.x/no_patches.txt)
- [tools/packaging/static-build/kernel/Dockerfile](tools/packaging/static-build/kernel/Dockerfile)
- [tools/packaging/static-build/kernel/build.sh](tools/packaging/static-build/kernel/build.sh)
- [tools/packaging/static-build/kernel/install_yq.sh](tools/packaging/static-build/kernel/install_yq.sh)
- [tools/packaging/static-build/shim-v2/build.sh](tools/packaging/static-build/shim-v2/build.sh)
- [versions.yaml](versions.yaml)

</details>





This glossary defines technical terms, jargon, and domain-specific concepts used throughout the Kata Containers codebase. It provides mapping between high-level architectural concepts and the specific Rust and Go entities that implement them.

## Core Concepts

### Sandbox
The top-level execution environment in Kata. In Kubernetes terms, this corresponds to a Pod. It encapsulates one or more containers, a dedicated kernel, and a set of shared namespaces (Network, IPC, UTS).

*   **Go Implementation**: Represented by the `Sandbox` struct in [src/runtime/virtcontainers/hypervisor.go:105-113](). It manages the lifecycle of the VM and the containers within it.
*   **Agent Implementation**: Represented by the `Sandbox` struct in [src/agent/src/sandbox.rs:115-139](). It tracks guest-side resources like mounts, network interfaces, and container processes.

### Agent (kata-agent)
A process running inside the guest VM responsible for managing the container lifecycle and guest environment. It communicates with the host via a `ttrpc` or `gRPC` channel over `vsock`.

*   **Entry Point**: [src/agent/src/main.rs:187-236]() (`real_main`).
*   **Service Definition**: The `AgentService` handles incoming RPC requests from the runtime [src/agent/src/rpc.rs:191-195]().

### Rustjail
A library within the `kata-agent` that handles the low-level Linux container operations (namespaces, cgroups, capabilities) inside the guest VM. It is Kata's equivalent to `runc` but implemented in Rust.

*   **Container Logic**: Managed by `LinuxContainer` [src/agent/rustjail/src/container.rs:32]().
*   **Process Management**: Handled by the `Process` struct [src/agent/rustjail/src/process.rs:34]().

### Hypervisor
The component on the host that creates and manages the Virtual Machine. Kata supports multiple hypervisors including QEMU, Cloud Hypervisor, and Dragonball.

*   **QEMU Generator**: Logic for building QEMU command lines is located in [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:53-60]().
*   **Cloud Hypervisor**: Implemented by the `cloudHypervisor` struct [src/runtime/virtcontainers/clh.go:95]().
*   **Dragonball**: Implemented by the `Dragonball` struct [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs:40]().

Sources: [src/runtime/virtcontainers/hypervisor.go:105-113](), [src/agent/src/sandbox.rs:115-139](), [src/agent/src/main.rs:187-236](), [src/agent/src/rpc.rs:191-195](), [src/agent/rustjail/src/container.rs:32](), [src/agent/rustjail/src/process.rs:34](), [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:53-60](), [src/runtime/virtcontainers/clh.go:95](), [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs:40]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Vsock** | Virtual Socket used for communication between the host and the guest VM. | [src/agent/src/main.rs:28-29]() |
| **ttrpc** | A lightweight GRPC-like protocol used for low-memory environments. | [src/agent/Cargo.toml:13]() |
| **OCI Spec** | Open Container Initiative runtime specification defining how containers should behave. | [src/agent/rustjail/src/container.rs:8-10]() |
| **Rootfs** | The guest operating system image that the VM boots into. | [src/agent/src/mount.rs:23]() |
| **Guest Pull** | The process of pulling container images directly inside the guest VM (used in Confidential Containers). | [tests/integration/kubernetes/k8s-guest-pull-image.bats]() |
| **Dragonball** | Kata's built-in VMM (Virtual Machine Monitor) implemented as a library. | [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs]() |
| **QMP** | QEMU Machine Protocol, a JSON-based protocol for controlling QEMU. | [src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs:11]() |
| **Virtio-fs** | A shared file system that allows the guest to access files on the host. | [src/runtime/virtcontainers/qemu.go:98]() |
| **Jailer** | A process that isolates the hypervisor process from the host system. | [src/runtime/pkg/katautils/config.go:86]() |
| **RuntimeClass** | Kubernetes resource used to select the container runtime configuration. | [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml]() |
| **`versions.yaml`** | A central configuration file that specifies the versions of various components (hypervisors, kernels, images) used in Kata Containers builds. | [versions.yaml:7-34]() |
| **`kata-deploy-binaries.sh`** | A script used in the Kata Containers release process to create a tarball containing static binaries for various components. | [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:113-165]() |
| **`kata_config_version`** | A file specifying the version of the Kata kernel configuration. | [tools/packaging/kernel/kata_config_version:1]()

Sources: [src/agent/src/main.rs:28-29](), [src/agent/Cargo.toml:13](), [src/agent/rustjail/src/container.rs:8-10](), [src/agent/src/mount.rs:23](), [tests/integration/kubernetes/k8s-guest-pull-image.bats](), [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs](), [src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs:11](), [src/runtime/virtcontainers/qemu.go:98](), [src/runtime/pkg/katautils/config.go:86](), [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml](), [versions.yaml:7-34](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:113-165](), [tools/packaging/kernel/kata_config_version:1]()

---

## Component Interaction Diagrams

### Runtime to Agent Communication Flow
This diagram shows how a "Natural Language" request to start a container translates into specific code entities across the Host/Guest boundary.

Title: Container Creation Flow
```mermaid
graph TD
    subgraph Host_Space ["Host (Runtime-RS / Go)"]
        A["StartContainer Request"] --> B["virtcontainers.Sandbox"]
        B --> C["kata_agent.go: StartContainer"]
        C -- "ttrpc over vsock" --> D["Guest Boundary"]
    end

    subgraph Guest_Space ["Guest (kata-agent)"]
        D --> E["rpc.rs: AgentService.start_container"]
        E --> F["sandbox.rs: Sandbox.containers.get()"]
        F --> G["rustjail.LinuxContainer: start()"]
    end
```
Sources: [src/runtime/virtcontainers/hypervisor.go:105-113](), [src/runtime/virtcontainers/qemu.go:95](), [src/agent/src/rpc.rs:191-195](), [src/agent/src/sandbox.rs:115-139](), [src/agent/rustjail/src/container.rs:32]()

### Resource Management Entities
Mapping of system resources to the internal code structures that manage them.

Title: Code Entities for Resource Management
```mermaid
graph LR
    subgraph Storage ["Storage & Mounts"]
        S1["StorageState"] --> S2["src/agent/src/sandbox.rs"]
        M1["InitMount"] --> M2["src/agent/src/mount.rs"]
    end

    subgraph Networking ["Networking"]
        N1["Network"] --> N2["src/agent/src/network.rs"]
        H1["Handle (rtnetlink)"] --> H2["src/agent/src/netlink.rs"]
    end

    subgraph Compute ["CPU & Memory"]
        C1["Smp (QEMU)"] --> C2["src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs"]
        P1["Process"] --> P2["src/agent/rustjail/src/process.rs"]
    end
```
Sources: [src/agent/src/sandbox.rs:65-74](), [src/agent/src/mount.rs:26-31](), [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:153-155](), [src/agent/src/sandbox.rs:120](), [src/agent/src/netlink.rs:11](), [src/agent/rustjail/src/process.rs:34]()

---

## Domain Concepts

### Confidential Containers (CoCo)
A security feature set where the guest VM is encrypted and isolated from the host.
*   **Attestation Agent (AA)**: Manages hardware evidence and secret retrieval. Path: `/usr/local/bin/attestation-agent` [src/agent/src/main.rs:103](). Configuration path: `AA_CONFIG_PATH` [src/agent/src/main.rs:25]().
*   **Confidential Data Hub (CDH)**: Orchestrates storage and resource decryption. Path: `/usr/local/bin/confidential-data-hub` [src/agent/src/main.rs:108](). Configuration path: `CDH_CONFIG_PATH` [src/agent/src/main.rs:25]().
*   **Policy Enforcement**: The agent can enforce OPA policies to restrict what actions the runtime can perform inside the guest [src/agent/src/rpc.rs:101-102](). This feature is enabled by the `agent-policy` cargo feature [src/agent/Cargo.toml:109](). The `genpolicy` tool is used to generate these policies [src/tools/genpolicy/src/policy.rs:19]().
*   **SNP Guest Policy**: Configuration for AMD SEV-SNP guest policy [src/runtime/pkg/katautils/config.go:112]().
*   **TDX Quote Generation Service**: Port for Intel TDX Quote Generation Service [src/runtime/pkg/katautils/config.go:98]().

### Guest Image Building (osbuilder)
The process of creating the root filesystem (`rootfs`) and kernel used by the VM.
*   **`osbuilder`**: The tool used to create rootfs and initrd images [README.md:139]().
*   **`rootfs.sh`**: The main script for building and setting up a rootfs directory based on a specified OS distribution [tools/osbuilder/rootfs-builder/rootfs.sh:147]().
*   **Mounting Logic**: The agent performs a set of "base mounts" (proc, sys, dev) during its init phase [src/agent/src/mount.rs:56-64]().
*   **`INIT_ROOTFS_MOUNTS`**: Defines the initial mounts for the guest rootfs [src/agent/src/mount.rs:56-64]().
*   **NVIDIA GPU Rootfs**: Specific build variants for NVIDIA GPU support are handled by `nvidia_rootfs.sh` [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:78]().

### VMM (Virtual Machine Monitor)
The layer that interfaces with the host kernel (KVM) to run the VM.
*   **QMP (QEMU Machine Protocol)**: The JSON-based protocol used to control QEMU [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:34](). The socket path is defined by `QMP_SOCKET_FILE` [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:36]().
*   **Vhost-user**: A protocol for offloading virtio device processing to a separate process (e.g., `virtiofsd`).
*   **`HypervisorConfig`**: General configuration for hypervisors [src/libs/kata-types/src/config/hypervisor/mod.rs:11]().
*   **`QemuState`**: Stores the state of a QEMU VM [src/runtime/virtcontainers/qemu.go:80-91]().
*   **`clhClient`**: Interface for the Cloud Hypervisor API client [src/runtime/virtcontainers/clh.go:95-126]().

Sources: [src/agent/src/main.rs:25](), [src/agent/src/main.rs:103](), [src/agent/src/main.rs:108](), [src/agent/src/rpc.rs:101-102](), [src/agent/Cargo.toml:109](), [src/tools/genpolicy/src/policy.rs:19](), [src/runtime/pkg/katautils/config.go:112](), [src/runtime/pkg/katautils/config.go:98](), [README.md:139](), [tools/osbuilder/rootfs-builder/rootfs.sh:147](), [src/agent/src/mount.rs:56-64](), [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:78](), [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:34](), [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:36](), [src/libs/kata-types/src/config/hypervisor/mod.rs:11](), [src/runtime/virtcontainers/qemu.go:80-91](), [src/runtime/virtcontainers/clh.go:95-126]()