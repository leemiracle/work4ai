<!-- source: DeepWiki mcp.deepwiki.com · repo kata-containers/kata-containers · page 1 Overview · fetched 2026-11-16 -->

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

