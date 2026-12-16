# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [src/acpi-tables/Cargo.toml](src/acpi-tables/Cargo.toml)
- [src/clippy-tracing/Cargo.toml](src/clippy-tracing/Cargo.toml)
- [src/cpu-template-helper/Cargo.toml](src/cpu-template-helper/Cargo.toml)
- [src/firecracker/Cargo.toml](src/firecracker/Cargo.toml)
- [src/jailer/Cargo.toml](src/jailer/Cargo.toml)
- [src/log-instrument-macros/Cargo.toml](src/log-instrument-macros/Cargo.toml)
- [src/rebase-snap/Cargo.toml](src/rebase-snap/Cargo.toml)
- [src/seccompiler/Cargo.toml](src/seccompiler/Cargo.toml)
- [src/snapshot-editor/Cargo.toml](src/snapshot-editor/Cargo.toml)
- [src/utils/Cargo.toml](src/utils/Cargo.toml)
- [src/vmm/Cargo.toml](src/vmm/Cargo.toml)

</details>



## Purpose and Scope

This document provides a high-level introduction to Firecracker, its purpose as a Virtual Machine Monitor (VMM), key features, and architectural design. It serves as an entry point for understanding the Firecracker codebase and ecosystem.

For detailed information about specific subsystems, see:
- Project structure and build system: [Project Structure](#2)
- Detailed architecture: [Architecture](#3)
- Security model: [Security](#6)
- API reference: [API Reference](#8)
- Development workflow: [Development Guide](#9)

Sources: [README.md:1-184](), [src/firecracker/Cargo.toml:1-53]()

## What is Firecracker

Firecracker is an open source virtualization technology purpose-built for creating and managing secure, multi-tenant container and function-based services. It runs workloads in lightweight virtual machines, called **microVMs**, which combine the security and isolation properties of hardware virtualization with the speed and flexibility of containers [README.md:12-20]().

Key characteristics:
- **Fast boot time**: Minimalist design excludes unnecessary devices to decrease startup time [README.md:21-28]().
- **Small memory footprint**: Reduces the memory footprint of each microVM to less than 5 MiB [README.md:25-27]().
- **One process per microVM**: Each Firecracker process manages exactly one microVM [README.md:93-94]().
- **KVM-based**: Uses the Linux Kernel Virtual Machine (KVM) to create and run microVMs [README.md:23-24]().
- **Minimalist design**: Excludes non-essential functionality to reduce attack surface area. Emulated devices include virtio-net, virtio-block, virtio-vsock, virtio-balloon, virtio-rng, virtio-pmem, and a serial console [README.md:98-122]().

Firecracker was developed at Amazon Web Services to accelerate the speed and efficiency of services like AWS Lambda and AWS Fargate [README.md:33-35]().

Sources: [README.md:12-39](), [src/firecracker/Cargo.toml:7-9]()

## Process Architecture

Each Firecracker process encapsulates exactly one microVM with a specific threading model.

Title: Firecracker Process Threading Model
```mermaid
graph TB
    subgraph "Single_Firecracker_Process"
        [ApiServer] --> [ApiServerAdapter]
        [ApiServerAdapter] -.->|VmmAction| [VmmThread]
        
        subgraph "VMM_Execution_Context"
            [VmmThread] -- "manages" --> [Vmm_Struct]
            [VmmThread] -- "runs" --> [EventManager]
        end
        
        subgraph "vCPU_Context"
            [vCPU_Thread_1] -- "KvmVcpu::run()" --> [Guest_Context_1]
            [vCPU_Thread_2] -- "KvmVcpu::run()" --> [Guest_Context_2]
            [vCPU_Thread_N] -- "KvmVcpu::run()" --> [Guest_Context_N]
        end
    end
    
    subgraph "Host_Resources"
        [KVM_Device] -- "/dev/kvm" --> [vCPU_Context]
        [Unix_Socket] -- "--api-sock" --> [ApiServer]
        [TAP_Device] <--> [VMM_Execution_Context]
        [Block_Files] <--> [VMM_Execution_Context]
    end
```

**Thread responsibilities:**
- **API Thread**: Handles HTTP requests via a Unix domain socket. It uses `ApiServer` to listen for requests and communicates with the VMM thread via `VmmAction` enums [README.md:93-98]().
- **VMM Thread**: Runs the `EventManager` epoll loop [src/firecracker/Cargo.toml:25](). It performs device emulation (VirtIO), handles metrics/logging, and manages the microVM lifecycle via the `Vmm` struct [src/vmm/Cargo.toml:2-3]().
- **vCPU Threads**: Execute guest code via KVM ioctls. There is one thread per configured vCPU [README.md:101]().

Sources: [src/firecracker/Cargo.toml:23-35](), [src/vmm/Cargo.toml:33-59](), [README.md:93-101]()

## Core Components

### Binary Artifacts

The Firecracker workspace produces several specialized binaries:

| Binary | Purpose |
|--------|---------|
| `firecracker` | The main VMM process [src/firecracker/Cargo.toml:2-16](). |
| `jailer` | Sandbox launcher that applies namespaces/cgroups and drops privileges [src/jailer/Cargo.toml:6-8](). |
| `seccompiler-bin` | Compiles JSON seccomp filters into BPF [src/seccompiler/Cargo.toml:13-16](). |
| `cpu-template-helper` | Tool for creating and modifying CPU templates [src/cpu-template-helper/Cargo.toml:8-10](). |
| `snapshot-editor` | Tool for inspecting and modifying snapshot files [src/snapshot-editor/Cargo.toml:8-10](). |

Sources: [src/firecracker/Cargo.toml:1-20](), [src/jailer/Cargo.toml:1-12](), [src/seccompiler/Cargo.toml:1-16](), [src/cpu-template-helper/Cargo.toml:1-10](), [src/snapshot-editor/Cargo.toml:1-10]()

### VMM Core Architecture

Title: Firecracker Initialization and VMM Construction
```mermaid
graph TB
    [main_exec] -- "1. Init" --> [Logger]
    [main_exec] -- "2. Setup" --> [PanicHook]
    [main_exec] -- "3. Parse" --> [ArgParser]
    
    [main_exec] --> [api_decision{api-sock?}]
    
    [api_decision] -- "Yes" --> [run_with_api]
    
    [run_with_api] --> [HttpServer]
    [run_with_api] --> [VmmAction_Channel]
    
    [VmmAction_Channel] --> [PrebootApiController]
    [PrebootApiController] --> [VmmBuilder]
    
    [VmmBuilder] --> [Vmm_Struct]
    [Vmm_Struct] --> [EventManager]
```

Initialization logic coordinates several subsystems:
1. **Logging & Metrics**: Firecracker supports periodic metrics collection and optional fields like `emit_id` (instance ID) and `properties` (operator-defined key-value pairs) [CHANGELOG.md:15-19]().
2. **Panic Handling**: A deadlock fix in the logger ensures that signal handlers logging during an existing log operation do not hang the VMM [CHANGELOG.md:107-115]().
3. **Configuration**: Firecracker supports booting `bzImage` guest kernels on x86_64 in addition to uncompressed `vmlinux` ELF images [CHANGELOG.md:29-32]().

Sources: [src/firecracker/Cargo.toml:23-35](), [CHANGELOG.md:15-32](), [CHANGELOG.md:107-115]()

## API-Driven Lifecycle

Firecracker exposes a RESTful API over a Unix domain socket [README.md:93-98]().

**Key API Operations:**
- **Configuration**: Set vCPU count, memory size, and CPU templates [README.md:100-103](). Memory configuration supports `Transparent` huge pages via `madvise(MADV_HUGEPAGE)`, requiring memory to be a multiple of 2MB [CHANGELOG.md:20-24]().
- **Resources**: Add network interfaces (supporting MTU advertisement), block devices, and vsock channels [README.md:104-115](), [CHANGELOG.md:55-58]().
- **Actions**: Start the microVM, or trigger a block device re-scan/PATCH for live updates [README.md:107-122]().
- **Lifecycle**: Pause and Resume the VM for snapshotting [README.md:121-122]().

Sources: [README.md:93-122](), [CHANGELOG.md:20-58]()

## Device Emulation Model

Firecracker implements a minimalist set of VirtIO devices to ensure a small attack surface and high performance.

- **Virtio-Net**: Network interface with rate limiting and TAP backend support [README.md:104-111]().
- **Virtio-Block**: Supports `VIRTIO_BLK_F_BLK_SIZE` and `VIRTIO_BLK_F_TOPOLOGY` features, with caching strategies like Unsafe/Writeback [CHANGELOG.md:55-58]().
- **Virtio-Vsock**: Features an optimized host-to-guest throughput via full stream draining and a fix for RX delivery after pause/resume cycles [CHANGELOG.md:74-106]().
- **Virtio-Balloon**: Dynamic memory reclamation with statistics polling [README.md:118]().
- **Virtio-Pmem**: Persistent memory with rate limiting [CHANGELOG.md:53-54]().
- **Virtio-Rng**: Entropy device [README.md:116]().
- **Virtio-Mem**: Memory hotplug support [README.md:118]().
- **Virtio Device Reset**: Added support for the virtio device reset mechanism [CHANGELOG.md:13-14]().

Sources: [README.md:98-122](), [CHANGELOG.md:13-106]()

## Snapshot and Restore

Firecracker supports creating snapshots of a running microVM and restoring from them.

- **Snapshot Creation**: The `PUT /snapshot/create` API includes a `sync_snapshot_files` field (defaulting to `true`) to control `fsync` behavior for durability vs speed [CHANGELOG.md:37-45]().
- **Snapshot Restoration**: The `PUT /snapshot/load` API allows selecting `huge_pages` configuration (`None`, `Transparent`, or `2M`) for the restored microVM [CHANGELOG.md:33-36]().
- **Memory Backends**: Supports File and Uffd (userfaultfd) backends for lazy loading [docs/snapshotting/snapshot-support.md:78-87]().

Sources: [CHANGELOG.md:33-45](), [docs/snapshotting/snapshot-support.md:78-87]()

## Security Architecture

Firecracker's security model is based on a defense-in-depth approach:

1. **Isolation**: KVM provides hardware-level isolation [README.md:23-24]().
2. **Jailer**: The `jailer` binary enforces a sandbox using `chroot`, namespaces, and cgroups [README.md:129-131](). It includes a TOCTOU race fix for aarch64 CPU cache file ownership [CHANGELOG.md:82-84]().
3. **Seccomp**: Each thread is restricted by a custom BPF filter compiled by `seccompiler` [src/seccompiler/Cargo.toml:6-8]().
4. **Rate Limiting**: I/O and network operations are governed by token-bucket rate limiters [README.md:110-111]().

Sources: [README.md:123-131](), [CHANGELOG.md:82-84](), [src/seccompiler/Cargo.toml:6-8]()

## Tested Platforms

Firecracker is tested on a variety of bare-metal instances:

| Architecture | Host CPU Examples | Host Kernels |
| :--- | :--- | :--- |
| **x86_64** | Intel (Cascade Lake, Ice Lake, Sapphire Rapids, Granite Rapids), AMD (Milan, Genoa) | 5.10, 6.1, 6.18 [README.md:133-147](), [CHANGELOG.md:25-28]() |
| **aarch64** | AWS Graviton 2, 3, 4, 5 (m9g.metal-48xl) | 5.10, 6.1, 6.18 [README.md:148-151](), [CHANGELOG.md:53-54]() |

Firecracker supports `KVM_CAP_ARM_WRITABLE_IMP_ID_REGS` on aarch64 (Linux 6.15+) for custom CPU templates [CHANGELOG.md:46-52]().

Sources: [README.md:133-151](), [CHANGELOG.md:25-54](), [docs/getting-started.md:20-23]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/monitor_libseccomp_releases.yml](.github/workflows/monitor_libseccomp_releases.yml)
- [Cargo.lock](Cargo.lock)
- [rust-toolchain.toml](rust-toolchain.toml)
- [src/acpi-tables/Cargo.toml](src/acpi-tables/Cargo.toml)
- [src/clippy-tracing/Cargo.toml](src/clippy-tracing/Cargo.toml)
- [src/cpu-template-helper/Cargo.toml](src/cpu-template-helper/Cargo.toml)
- [src/firecracker/Cargo.toml](src/firecracker/Cargo.toml)
- [src/jailer/Cargo.toml](src/jailer/Cargo.toml)
- [src/log-instrument-macros/Cargo.toml](src/log-instrument-macros/Cargo.toml)
- [src/rebase-snap/Cargo.toml](src/rebase-snap/Cargo.toml)
- [src/seccompiler/Cargo.toml](src/seccompiler/Cargo.toml)
- [src/snapshot-editor/Cargo.toml](src/snapshot-editor/Cargo.toml)
- [src/utils/Cargo.toml](src/utils/Cargo.toml)
- [src/vmm/Cargo.toml](src/vmm/Cargo.toml)
- [tools/devctr/Dockerfile](tools/devctr/Dockerfile)
- [tools/devctr/poetry.lock](tools/devctr/poetry.lock)
- [tools/devctr/pyproject.toml](tools/devctr/pyproject.toml)
- [tools/devtool](tools/devtool)

</details>



This document provides a high-level overview of the Firecracker repository organization, its Cargo workspace architecture, and the relationships between its various components.

---

## Repository Overview

Firecracker is organized as a Cargo workspace. The root `Cargo.toml` defines the workspace members, shared linting rules, and build profiles. Most core functionality resides in the `src/` directory, which contains a mix of binary crates (executable tools) and library crates (reusable logic).

**High-Level Repository Structure:**

```
firecracker/
├── Cargo.toml                    # Workspace definition
├── Cargo.lock                    # Dependency lock file [Cargo.lock:1-4]
├── src/                          # All crates
│   ├── firecracker/             # Main VMM binary & API server [src/firecracker/Cargo.toml:1-10]
│   ├── jailer/                  # Security isolation wrapper [src/jailer/Cargo.toml:1-12]
│   ├── vmm/                     # Core VMM logic (Library) [src/vmm/Cargo.toml:1-7]
│   ├── seccompiler/             # Seccomp filter compiler [src/seccompiler/Cargo.toml:1-16]
│   ├── cpu-template-helper/     # CPU configuration utility [src/cpu-template-helper/Cargo.toml:1-10]
│   ├── snapshot-editor/         # Snapshot manipulation tool [src/snapshot-editor/Cargo.toml:1-10]
│   ├── rebase-snap/             # Snapshot rebasing tool [src/rebase-snap/Cargo.toml:1-2]
│   ├── utils/                   # Shared internal utilities [src/utils/Cargo.toml:1-2]
│   ├── acpi-tables/             # ACPI table generation [src/acpi-tables/Cargo.toml:1-2]
│   ├── clippy-tracing/          # Tooling for tracing instrumentation [src/clippy-tracing/Cargo.toml:1-10]
│   ├── log-instrument/          # Instrumentation for tracing [src/vmm/Cargo.toml:41]
│   └── log-instrument-macros/   # Macros for tracing [src/log-instrument-macros/Cargo.toml:1-7]
├── tools/                        # Development and CI scripts [tools/devtool:1-21]
└── tests/                       # Integration and performance tests
```

**Sources:** [src/firecracker/Cargo.toml:1-10](), [Cargo.lock:1-4](), [src/vmm/Cargo.toml:1-7](), [src/jailer/Cargo.toml:1-12](), [src/utils/Cargo.toml:1-2](), [tools/devtool:1-21]()

---

## Workspace and Crates

The Firecracker workspace uses a modular architecture where the `firecracker` binary acts as an orchestrator for the `vmm` library.

### Core Components
- **`firecracker`**: The primary executable. It manages the HTTP API server and the lifecycle of the microVM. It depends heavily on the `vmm` crate [src/firecracker/Cargo.toml:34]().
- **`vmm`**: The "engine" of Firecracker. It handles KVM interactions via `kvm-ioctls` [src/vmm/Cargo.toml:37](), device emulation (VirtIO), and guest memory management [src/vmm/Cargo.toml:54-57]().
- **`jailer`**: A specialized security binary used to sandbox the Firecracker process by applying cgroup/namespace isolation and dropping privileges [src/jailer/Cargo.toml:6]().

### Supporting Utilities
- **`seccompiler`**: Compiles multi-threaded seccomp-bpf filters expressed as JSON into raw BPF programs [src/seccompiler/Cargo.toml:6]().
- **`snapshot-editor` & `rebase-snap`**: Tools for managing and manipulating microVM state files and memory snapshots [src/snapshot-editor/Cargo.toml:1-10]().
- **`cpu-template-helper`**: A utility for modifying and validating CPU configuration templates [src/cpu-template-helper/Cargo.toml:1-10]().
- **`clippy-tracing`**: A tool to assist with the instrumentation of the codebase for tracing purposes by parsing spans [src/clippy-tracing/Cargo.toml:1-10]().

For a detailed breakdown of every crate and their specific roles, see **[Workspace and Crates](#2.1)**.

**Sources:** [src/vmm/Cargo.toml:1-60](), [src/firecracker/Cargo.toml:1-40](), [src/jailer/Cargo.toml:1-12](), [src/seccompiler/Cargo.toml:1-16](), [src/clippy-tracing/Cargo.toml:1-10]()

---

## Build System and Development Environment

Firecracker is built using the Rust toolchain, targeting `x86_64` and `aarch64` architectures.

### Development Tools
- **`devtool`**: A bash-based wrapper script [tools/devtool:1-21]() that manages a Docker-based development container (`fcuvm`) [tools/devtool:68-76](). It provides commands for building (`./devtool build`) and testing (`./devtool test`) in a consistent environment.
- **`devctr`**: The Docker environment definition [tools/devctr/Dockerfile:1-30](). It includes multi-stage builds for dependencies like `qemu-builder` for vhost-user-blk [tools/devctr/Dockerfile:50-68](), `libseccomp-builder` for musl-static support [tools/devctr/Dockerfile:73-90](), and `iperf3-vsock` [tools/devctr/Dockerfile:95-100]().
- **Seccompiler Integration**: The `firecracker` crate uses a build script [src/firecracker/Cargo.toml:6]() to invoke `seccompiler` as a build dependency [src/firecracker/Cargo.toml:38]().
- **Guest Support**: The system supports booting uncompressed ELF (`vmlinux`) and `bzImage` kernel artifacts [src/vmm/Cargo.toml:39]().

For details on setting up your environment and the nuances of `musl` vs `gnu` builds, see **[Build System and Development Environment](#2.2)**.

**Sources:** [tools/devtool:1-100](), [tools/devctr/Dockerfile:1-155](), [src/firecracker/Cargo.toml:6-38](), [src/vmm/Cargo.toml:39]()

---

## Component Interaction

The following diagram illustrates how the major code entities across different crates interact during the runtime of a microVM.

**System Entity Mapping:**

```mermaid
graph TD
    subgraph "Host_OS"
        J["jailer_bin<br/>src/jailer/Cargo.toml"]
        FC_BIN["firecracker_bin<br/>src/firecracker/Cargo.toml"]
        DEV_CTR["fcuvm_container<br/>tools/devctr/Dockerfile"]
    end

    subgraph "Crate_firecracker"
        HTTP["micro_http<br/>src/firecracker/Cargo.toml"]
        SEC_BUILD["seccompiler_build_dep<br/>src/firecracker/build.rs"]
    end

    subgraph "Crate_vmm"
        VMM_STRUCT["Vmm_struct<br/>src/vmm/src/lib.rs"]
        KVM_IO["kvm-ioctls<br/>src/vmm/Cargo.toml"]
        VIRTIO["virtio_devices<br/>src/vmm/Cargo.toml"]
    end

    DEV_CTR -- "provides_env_for" --> FC_BIN
    J -- "sandboxes" --> FC_BIN
    FC_BIN -- "instantiates" --> VMM_STRUCT
    FC_BIN -- "serves_api_via" --> HTTP
    SEC_BUILD -- "compiles_filters_for" --> FC_BIN
    VMM_STRUCT -- "calls" --> KVM_IO
    VMM_STRUCT -- "manages" --> VIRTIO
```

**Sources:** [src/firecracker/Cargo.toml:15-38](), [src/vmm/Cargo.toml:33-59](), [src/jailer/Cargo.toml:1-12](), [tools/devctr/Dockerfile:1-30]()

---

## Crate Dependency Architecture

This diagram shows the internal dependency flow between the primary workspace members.

**Internal Dependency Flow:**

```mermaid
graph BT
    subgraph "Application_Layer"
        FIRECRACKER["crate:firecracker"]
        JAILER["crate:jailer"]
        CPUTH["crate:cpu-template-helper"]
        SNAP_ED["crate:snapshot-editor"]
    end

    subgraph "Logic_Layer"
        VMM["crate:vmm"]
        SEC["crate:seccompiler"]
    end

    subgraph "Foundation_Layer"
        UTILS["crate:utils"]
        ACPI["crate:acpi-tables"]
        LOG_INST["crate:log-instrument"]
    end

    FIRECRACKER --> VMM
    FIRECRACKER --> UTILS
    CPUTH --> VMM
    SNAP_ED --> VMM
    VMM --> UTILS
    VMM --> ACPI
    VMM --> LOG_INST
    JAILER --> UTILS
    SEC --> UTILS
    FIRECRACKER -- "build-dep" --> SEC
```

**Sources:** [src/firecracker/Cargo.toml:23-38](), [src/vmm/Cargo.toml:19-50](), [src/jailer/Cargo.toml:17-24](), [src/cpu-template-helper/Cargo.toml:15-25](), [src/snapshot-editor/Cargo.toml:15-25]()

---

# Page: Workspace and Crates

# Workspace and Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [THIRD-PARTY](THIRD-PARTY)
- [src/acpi-tables/Cargo.toml](src/acpi-tables/Cargo.toml)
- [src/clippy-tracing/Cargo.toml](src/clippy-tracing/Cargo.toml)
- [src/cpu-template-helper/Cargo.toml](src/cpu-template-helper/Cargo.toml)
- [src/cpu-template-helper/build.rs](src/cpu-template-helper/build.rs)
- [src/cpu-template-helper/src/utils/mock_kernel/main.c](src/cpu-template-helper/src/utils/mock_kernel/main.c)
- [src/firecracker/Cargo.toml](src/firecracker/Cargo.toml)
- [src/jailer/Cargo.toml](src/jailer/Cargo.toml)
- [src/log-instrument-macros/Cargo.toml](src/log-instrument-macros/Cargo.toml)
- [src/log-instrument/Cargo.toml](src/log-instrument/Cargo.toml)
- [src/rebase-snap/Cargo.toml](src/rebase-snap/Cargo.toml)
- [src/seccompiler/Cargo.toml](src/seccompiler/Cargo.toml)
- [src/snapshot-editor/Cargo.toml](src/snapshot-editor/Cargo.toml)
- [src/utils/Cargo.toml](src/utils/Cargo.toml)
- [src/vmm/Cargo.toml](src/vmm/Cargo.toml)

</details>



## Purpose and Scope

This document provides a comprehensive breakdown of the Firecracker Cargo workspace organization, detailing all crates, their purposes, dependencies, and relationships. It covers the primary crates (`firecracker`, `vmm`, `jailer`, `seccompiler`, `cpu-template-helper`, `snapshot-editor`, `rebase-snap`, `acpi-tables`) and supporting libraries. For information about the build system and development environment setup, see [Build System and Development Environment](#2.2). For architectural details about how these components interact at runtime, see [Core Runtime Architecture](#3.1).

---

## Workspace Structure

The Firecracker repository is organized as a Cargo workspace containing multiple interdependent crates. The workspace is defined at the repository root and includes both user-facing binaries and internal libraries.

### Workspace Organization Diagram

```mermaid
graph TB
    subgraph "WorkspaceRoot"["Workspace Root"]
        WorkspaceLock["Cargo.lock<br/>(dependency lock)"]
    end
    
    subgraph "PrimaryBinaries"["Primary Binaries"]
        Firecracker["firecracker<br/>src/firecracker/<br/>Main microVM binary"]
        Jailer["jailer<br/>src/jailer/<br/>Process isolation"]
        Seccompiler["seccompiler<br/>src/seccompiler/<br/>BPF compiler"]
    end
    
    subgraph "UtilityBinaries"["Utility Binaries"]
        CPUHelper["cpu-template-helper<br/>src/cpu-template-helper/<br/>CPU config tool"]
        SnapEditor["snapshot-editor<br/>src/snapshot-editor/<br/>Snapshot manipulation"]
        RebaseSnap["rebase-snap<br/>src/rebase-snap/<br/>Snapshot rebasing"]
    end
    
    subgraph "CoreLibraries"["Core Libraries"]
        VMM["vmm<br/>src/vmm/<br/>Virtual Machine Monitor"]
        Utils["utils<br/>src/utils/<br/>Shared utilities"]
        ACPITables["acpi_tables<br/>src/acpi-tables/<br/>ACPI generation"]
    end
    
    subgraph "SupportLibraries"["Support Libraries"]
        LogInstrument["log-instrument<br/>src/log-instrument/<br/>Tracing support"]
        LogMacros["log-instrument-macros<br/>src/log-instrument-macros/<br/>Proc macros"]
    end
    
    subgraph "DevelopmentTools"["Development Tools"]
        ClippyTracing["clippy-tracing<br/>src/clippy-tracing/<br/>Linting tool"]
    end
    
    Firecracker -.->|depends on| VMM
    Firecracker -.->|depends on| Utils
    Jailer -.->|depends on| Utils
    CPUHelper -.->|depends on| VMM
    SnapEditor -.->|depends on| VMM
    SnapEditor -.->|depends on| Utils
    RebaseSnap -.->|depends on| Utils
    VMM -.->|depends on| ACPITables
    VMM -.->|depends on| Utils
    LogInstrument -.->|depends on| LogMacros
```

**Sources:** [Cargo.lock:1-8](), [src/firecracker/Cargo.toml:33-34](), [src/jailer/Cargo.toml:24](), [src/vmm/Cargo.toml:19-50]()

---

## Primary Binaries

### firecracker

The main Firecracker binary implements the microVM runtime, providing the HTTP API server and orchestrating the VMM library. It handles the initial process setup, including signal handlers and the panic hook.

| Property | Value |
|----------|-------|
| **Package Name** | `firecracker` |
| **Version** | `1.17.0-dev` |
| **Path** | `src/firecracker/` |
| **Binary Name** | `firecracker` |
| **Edition** | 2024 |
| **Build Script** | `build.rs` (compiles seccomp filters) |

**Key Dependencies:**
- `vmm` - Core VMM library [src/firecracker/Cargo.toml:34]()
- `utils` - Shared utilities [src/firecracker/Cargo.toml:33]()
- `micro_http` - HTTP server implementation [src/firecracker/Cargo.toml:28]()
- `event-manager` - Event loop management [src/firecracker/Cargo.toml:25]()
- `seccompiler` - Build-time seccomp filter compilation [src/firecracker/Cargo.toml:38]()
- `serde`/`serde_json` - Serialization for API [src/firecracker/Cargo.toml:29-31]()

**Features:**
- `tracing` - Enables function-level tracing via `log-instrument` [src/firecracker/Cargo.toml:19]()
- `gdb` - Enables GDB debugging support via `vmm/gdb` [src/firecracker/Cargo.toml:21]()
- `fuzzing` - Enables fuzzing support [src/firecracker/Cargo.toml:20]()

**Examples:**
The crate includes multiple examples in `src/firecracker/examples/`:
- `uffd_malicious_handler` - Demonstrates malicious userfaultfd handler [src/firecracker/Cargo.toml:55-56]()
- `seccomp_jailer` - Jailer seccomp filter [src/firecracker/Cargo.toml:71-72]()

**Sources:** [src/firecracker/Cargo.toml:1-80]()

### jailer

The jailer binary establishes security isolation boundaries before executing Firecracker, implementing chroot jails, namespace isolation, cgroups, and privilege dropping.

| Property | Value |
|----------|-------|
| **Package Name** | `jailer` |
| **Version** | `1.17.0-dev` |
| **Path** | `src/jailer/` |
| **Binary Name** | `jailer` |
| **Edition** | 2024 |

**Key Dependencies:**
- `utils` - Shared utilities [src/jailer/Cargo.toml:24]()
- `vmm-sys-util` - System utility wrappers [src/jailer/Cargo.toml:22]()
- `libc` - Low-level system calls [src/jailer/Cargo.toml:18]()

**Sources:** [src/jailer/Cargo.toml:1-27]()

### seccompiler

The seccompiler provides both a library and binary for compiling multi-threaded seccomp-bpf filters expressed as JSON into raw BPF programs [src/seccompiler/Cargo.toml:6]().

| Property | Value |
|----------|-------|
| **Package Name** | `seccompiler` |
| **Version** | `1.17.0-dev` |
| **Path** | `src/seccompiler/` |
| **Binary Name** | `seccompiler-bin` |
| **Edition** | 2024 |

**Key Dependencies:**
- `bitcode` - Binary serialization [src/seccompiler/Cargo.toml:19]()
- `clap` - Command-line argument parsing [src/seccompiler/Cargo.toml:20]()
- `serde`/`serde_json` - JSON filter specification parsing [src/seccompiler/Cargo.toml:23-24]()
- `zerocopy` - Zero-copy type conversions [src/seccompiler/Cargo.toml:26]()

**Sources:** [src/seccompiler/Cargo.toml:1-29]()

---

## Utility Binaries

### cpu-template-helper

A utility for generating and manipulating CPU templates, which define CPU feature sets for microVMs.

| Property | Value |
|----------|-------|
| **Package Name** | `cpu-template-helper` |
| **Version** | `1.17.0-dev` |
| **Path** | `src/cpu-template-helper/` |
| **Binary Name** | `cpu-template-helper` |
| **Edition** | 2024 |

**Key Dependencies:**
- `vmm` - Access to CPU template logic [src/cpu-template-helper/Cargo.toml:24]()
- `clap` - Command-line interface [src/cpu-template-helper/Cargo.toml:16]()
- `serde`/`serde_json` - Template serialization [src/cpu-template-helper/Cargo.toml:20-21]()

**Sources:** [src/cpu-template-helper/Cargo.toml:1-28]()

### snapshot-editor

A tool for inspecting and modifying Firecracker snapshot files without booting a microVM.

| Property | Value |
|----------|-------|
| **Package Name** | `snapshot-editor` |
| **Version** | `1.17.0-dev` |
| **Path** | `src/snapshot-editor/` |
| **Binary Name** | `snapshot-editor` |
| **Edition** | 2024 |

**Key Dependencies:**
- `vmm` - Snapshot serialization formats [src/snapshot-editor/Cargo.toml:24]()
- `fc_utils` - Aliased `utils` package [src/snapshot-editor/Cargo.toml:19]()
- `clap` - Command-line interface [src/snapshot-editor/Cargo.toml:16]()

**Sources:** [src/snapshot-editor/Cargo.toml:1-31]()

### rebase-snap

A utility for rebasing diff snapshots onto new base snapshots, enabling snapshot chaining and optimization.

| Property | Value |
|----------|-------|
| **Package Name** | `rebase-snap` |
| **Version** | `1.17.0-dev` |
| **Path** | `src/rebase-snap/` |
| **Binary Name** | `rebase-snap` |
| **Edition** | 2024 |

**Key Dependencies:**
- `utils` - Shared utilities [src/rebase-snap/Cargo.toml:22]()
- `vmm-sys-util` - System utility wrappers [src/rebase-snap/Cargo.toml:20]()

**Sources:** [src/rebase-snap/Cargo.toml:1-25]()

---

## Core Libraries

### vmm

The Virtual Machine Monitor library is the heart of Firecracker, implementing device emulation, vCPU management, snapshot support, and all core virtualization logic.

| Property | Value |
|----------|-------|
| **Package Name** | `vmm` |
| **Version** | `0.1.0` |
| **Path** | `src/vmm/` |
| **Type** | Library only |
| **Edition** | 2024 |

**Key Dependencies:**

**KVM and Virtualization:**
- `kvm-bindings` - KVM API bindings [src/vmm/Cargo.toml:36]()
- `kvm-ioctls` - Safe KVM ioctl wrappers [src/vmm/Cargo.toml:37]()
- `vm-memory` - Guest memory management [src/vmm/Cargo.toml:54]()
- `vm-allocator` - Resource allocation [src/vmm/Cargo.toml:53]()
- `linux-loader` - Kernel loading (including `bzImage` support) [src/vmm/Cargo.toml:39]()

**Device Emulation:**
- `vm-superio` - Super I/O device emulation [src/vmm/Cargo.toml:58]()
- `vhost` - Vhost-user frontend support [src/vmm/Cargo.toml:52]()
- `acpi_tables` - ACPI table generation [src/vmm/Cargo.toml:19]()

**Serialization and Persistence:**
- `serde`/`serde_json` - Configuration and snapshot serialization [src/vmm/Cargo.toml:45-46]()
- `bitcode` - Binary snapshot format [src/vmm/Cargo.toml:23]()

**Features:**
- `tracing` - Function-level tracing via `log-instrument` [src/vmm/Cargo.toml:13]()
- `gdb` - GDB remote debugging support [src/vmm/Cargo.toml:14]()
- `fuzzing` - Feature flag for fuzzing [src/vmm/Cargo.toml:15]()

**Benchmarks:**
The VMM crate includes four benchmark suites:
- `cpu_templates`, `queue`, `block_request`, `memory_access` [src/vmm/Cargo.toml:71-85]()

**Sources:** [src/vmm/Cargo.toml:1-88]()

### utils

A shared utility library providing common functionality used across multiple Firecracker crates.

| Property | Value |
|----------|-------|
| **Package Name** | `utils` |
| **Version** | `0.1.0` |
| **Path** | `src/utils/` |
| **Type** | Library only |
| **Edition** | 2024 |

**Sources:** [src/utils/Cargo.toml:1-21]()

### acpi_tables

A library for generating ACPI tables for the guest microVM.

| Property | Value |
|----------|-------|
| **Package Name** | `acpi_tables` |
| **Version** | `0.1.0` |
| **Path** | `src/acpi-tables/` |
| **Type** | Library only |

**Key Dependencies:**
- `vm-memory` - Memory operations [src/acpi-tables/Cargo.toml:18]()
- `zerocopy` - Zero-copy type definitions [src/acpi-tables/Cargo.toml:19]()

**Sources:** [src/acpi-tables/Cargo.toml:1-22](), [Cargo.lock:6-13]()

---

## Support Libraries

### log-instrument-macros

A procedural macro library providing the `#[log_instrument]` attribute macro for automatic function tracing.

| Property | Value |
|----------|-------|
| **Package Name** | `log-instrument-macros` |
| **Version** | `0.1.0` |
| **Path** | `src/log-instrument-macros/` |
| **Type** | Procedural macro library |
| **Edition** | 2024 |

**Sources:** [src/log-instrument-macros/Cargo.toml:1-19]()

---

## Development Tools

### clippy-tracing

A development tool for enforcing tracing attribute usage and analyzing tracing coverage across the codebase.

| Property | Value |
|----------|-------|
| **Package Name** | `clippy-tracing` |
| **Version** | `0.1.0` |
| **Path** | `src/clippy-tracing/` |
| **Binary Name** | `clippy-tracing` |
| **Edition** | 2024 |

**Sources:** [src/clippy-tracing/Cargo.toml:1-24]()

---

## Dependency Relationships

### Crate Dependency Graph

```mermaid
graph TB
    subgraph "Binaries"
        firecracker["firecracker<br/>(main binary)"]
        jailer["jailer<br/>(isolation)"]
        seccompilerBin["seccompiler-bin<br/>(CLI tool)"]
        cpuHelper["cpu-template-helper<br/>(CPU config)"]
        snapEditor["snapshot-editor<br/>(snapshot tool)"]
        rebaseSnap["rebase-snap<br/>(snapshot rebase)"]
    end
    
    subgraph "CoreLibraries"["Core Libraries"]
        vmm["vmm<br/>(VMM library)"]
        utils["utils<br/>(shared utils)"]
        seccompiler["seccompiler<br/>(library)"]
    end
    
    subgraph "SupportLibraries"["Support Libraries"]
        acpiTables["acpi_tables<br/>(ACPI generation)"]
        logInstrument["log-instrument<br/>(tracing)"]
    end
    
    firecracker -->|runtime| vmm
    firecracker -->|runtime| utils
    firecracker -->|build-time| seccompiler
    
    jailer -->|runtime| utils
    
    cpuHelper -->|runtime| vmm
    
    snapEditor -->|runtime| vmm
    snapEditor -->|runtime| utils
    
    rebaseSnap -->|runtime| utils
    
    vmm -->|runtime| acpiTables
    vmm -->|runtime| utils
    
    vmm -.->|optional| logInstrument
```

**Sources:** [src/firecracker/Cargo.toml:33-38](), [src/vmm/Cargo.toml:19-50](), [src/jailer/Cargo.toml:22-24](), [src/cpu-template-helper/Cargo.toml:24-25](), [src/snapshot-editor/Cargo.toml:19-25](), [src/rebase-snap/Cargo.toml:20-22]()

---

## Workspace Features and Optional Dependencies

### Feature Flags

Firecracker crates support optional feature flags for debugging and instrumentation:

| Crate | Feature | Purpose |
|-------|---------|---------|
| `firecracker` | `tracing` | Function-level tracing [src/firecracker/Cargo.toml:19]() |
| `firecracker` | `gdb` | GDB debugging support [src/firecracker/Cargo.toml:21]() |
| `firecracker` | `fuzzing` | Fuzzing support [src/firecracker/Cargo.toml:20]() |
| `vmm` | `tracing` | Function-level tracing [src/vmm/Cargo.toml:13]() |
| `vmm` | `gdb` | GDB stub for debugging [src/vmm/Cargo.toml:14]() |
| `vmm` | `fuzzing` | Fuzzing support [src/vmm/Cargo.toml:15]() |
| `utils` | `tracing` | Function-level tracing [src/utils/Cargo.toml:12]() |

**Sources:** [src/firecracker/Cargo.toml:19-21](), [src/vmm/Cargo.toml:13-15](), [src/utils/Cargo.toml:12]()

---

## Version Management

### Unified Versioning

Most Firecracker binary crates share a unified version number:

- **Main Crates:** `1.17.0-dev`
  - `firecracker` [src/firecracker/Cargo.toml:3]()
  - `jailer` [src/jailer/Cargo.toml:3]()
  - `seccompiler` [src/seccompiler/Cargo.toml:3]()
  - `cpu-template-helper` [src/cpu-template-helper/Cargo.toml:3]()
  - `snapshot-editor` [src/snapshot-editor/Cargo.toml:3]()
  - `rebase-snap` [src/rebase-snap/Cargo.toml:3]()

- **Internal Libraries:** `0.1.0`
  - `vmm` [src/vmm/Cargo.toml:3]()
  - `utils` [src/utils/Cargo.toml:3]()
  - `acpi_tables` [src/acpi-tables/Cargo.toml:3]()

**Sources:** [src/firecracker/Cargo.toml:3](), [src/jailer/Cargo.toml:3](), [src/vmm/Cargo.toml:3](), [src/utils/Cargo.toml:3]()

---

## Rust Edition

All crates in the Firecracker workspace use **Rust Edition 2024**.

**Sources:** [src/firecracker/Cargo.toml:5](), [src/vmm/Cargo.toml:5](), [src/jailer/Cargo.toml:5](), [src/seccompiler/Cargo.toml:5](), [src/utils/Cargo.toml:5]()

---

## Summary

The Firecracker workspace consists of:

- **3 Primary Binaries:** `firecracker` (main runtime), `jailer` (security isolation), `seccompiler` (BPF compilation).
- **3 Utility Binaries:** `cpu-template-helper`, `snapshot-editor`, `rebase-snap`.
- **3 Core Libraries:** `vmm` (VMM implementation), `utils` (shared utilities), `acpi_tables` (ACPI generation).
- **Support Libraries:** `log-instrument`, `log-instrument-macros`.

The `vmm` crate is the core library containing virtualization logic, while the `firecracker` binary provides the API interface and handles initialization. The `jailer` provides defense-in-depth security through process isolation. All crates use Rust Edition 2024.

---

# Page: Build System and Development Environment

# Build System and Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/monitor_libseccomp_releases.yml](.github/workflows/monitor_libseccomp_releases.yml)
- [resources/guest_configs/ci.config](resources/guest_configs/ci.config)
- [resources/guest_configs/microvm-kernel-ci-aarch64-5.10.config](resources/guest_configs/microvm-kernel-ci-aarch64-5.10.config)
- [resources/guest_configs/microvm-kernel-ci-aarch64-6.1.config](resources/guest_configs/microvm-kernel-ci-aarch64-6.1.config)
- [resources/guest_configs/microvm-kernel-ci-aarch64-6.18.config](resources/guest_configs/microvm-kernel-ci-aarch64-6.18.config)
- [resources/guest_configs/microvm-kernel-ci-x86_64-5.10-no-acpi.config](resources/guest_configs/microvm-kernel-ci-x86_64-5.10-no-acpi.config)
- [resources/guest_configs/microvm-kernel-ci-x86_64-5.10.config](resources/guest_configs/microvm-kernel-ci-x86_64-5.10.config)
- [resources/guest_configs/microvm-kernel-ci-x86_64-6.1.config](resources/guest_configs/microvm-kernel-ci-x86_64-6.1.config)
- [resources/guest_configs/microvm-kernel-ci-x86_64-6.18.config](resources/guest_configs/microvm-kernel-ci-x86_64-6.18.config)
- [resources/guest_configs/nvme.config](resources/guest_configs/nvme.config)
- [resources/rebuild.sh](resources/rebuild.sh)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/integration_tests/security/test_fips.py](tests/integration_tests/security/test_fips.py)
- [tools/devctr/Dockerfile](tools/devctr/Dockerfile)
- [tools/devctr/poetry.lock](tools/devctr/poetry.lock)
- [tools/devctr/pyproject.toml](tools/devctr/pyproject.toml)
- [tools/devtool](tools/devtool)
- [tools/setup-ci-artifacts.sh](tools/setup-ci-artifacts.sh)

</details>



## Purpose and Scope

This page documents Firecracker's Docker-based development environment, the `devtool` build orchestration script, and the dependency management strategy that ensures reproducible builds across different host systems. It details how the Rust toolchain is pinned, how `musl` vs `gnu` targets are handled, and the implementation of the development container (`devctr`). It also covers the guest resource generation pipeline for kernels (including `vmlinux` and `bzImage`) and root filesystems.

---

## Development Container Architecture

Firecracker uses a Docker-based development environment to ensure consistent builds and tests across different host systems. The development container (`devctr`) provides a reproducible environment with pinned versions of all build tools, compilers, and dependencies.

### Container Image Management

The container image is versioned and hosted on AWS ECR. The current version is specified in `DEVCTR_IMAGE_TAG` within the `devtool` script.

**Code Entity Mapping: Dev Environment Setup**

```mermaid
graph TB
    subgraph "Host_System"
        DEVTOOL["devtool Script<br/>tools/devtool"]
        HOST_SRC["Source Code<br/>bind-mounted"]
        HOST_BUILD["build/ Directory<br/>bind-mounted"]
        CARGO_REG["CARGO_REGISTRY_DIR<br/>build/cargo_registry"]
    end
    
    subgraph "Docker_Registry"
        ECR["public.ecr.aws/firecracker/fcuvm:v93<br/>DEVCTR_IMAGE"]
    end
    
    subgraph "Development_Container"
        RUST["Rust Toolchain 1.97.0<br/>rust-toolchain.toml"]
        PYTHON["Python 3.12 + Poetry<br/>pyproject.toml"]
        BUILD_TOOLS["Build Tools<br/>gcc, clang, cmake"]
        TEST_TOOLS["Test Tools<br/>qemu, crosvm, iperf3"]
    end
    
    DEVTOOL -->|"docker pull"| ECR
    DEVTOOL -->|"docker run --rm"| RUST
    HOST_SRC -->|"CTR_FC_ROOT_DIR<br/>/firecracker"| RUST
    HOST_BUILD -->|"CTR_FC_BUILD_DIR<br/>/firecracker/build"| RUST
    CARGO_REG -->|"volume mount"| RUST
```

**Sources:** [tools/devtool:68-76](), [tools/devtool:83-116](), [tools/devctr/Dockerfile:1-30]()

| Variable | Value | Purpose |
|----------|-------|---------|
| `DEVCTR_IMAGE_NO_TAG` | `public.ecr.aws/firecracker/fcuvm` | Base image name [tools/devtool:68]() |
| `DEVCTR_IMAGE_TAG` | `v93` | Version tag [tools/devtool:71]() |
| `DEVCTR_IMAGE` | Combined name:tag | Full image identifier [tools/devtool:76]() |

### Container Build Process

The development container is built from `tools/devctr/Dockerfile` using a multi-stage build process to minimize final image size and separate build-time dependencies.

```mermaid
graph TB
    BASE["base-image<br/>public.ecr.aws/lts/ubuntu:24.04"]
    
    subgraph "Parallel_Builders"
        QEMU["qemu-builder<br/>vhost-user-blk binary"]
        LIBSEC["libseccomp-builder<br/>Static musl build"]
        IPERF["iperf3-builder<br/>Static vsock binary"]
        GITSEC["git-secrets-builder"]
    end
    
    subgraph "Sequential_Base_Chain"
        APT["apt-base<br/>Essential build tools"]
        PYDEPS["python-deps<br/>Poetry virtualenv"]
        RUSTCHAIN["rust-toolchain<br/>Rustup 1.97.0"]
    end
    
    subgraph "Final_Dev_Container"
        DEVCTR["devctr Stage<br/>Kani, nightly, tools"]
    end
    
    BASE --> QEMU
    BASE --> LIBSEC
    BASE --> IPERF
    BASE --> GITSEC
    BASE --> APT
    APT --> PYDEPS
    PYDEPS --> RUSTCHAIN
    RUSTCHAIN --> DEVCTR
    QEMU -.->|"COPY --from"| DEVCTR
    LIBSEC -.->|"COPY --from"| DEVCTR
```

**Sources:** [tools/devctr/Dockerfile:1-29](), [tools/devctr/Dockerfile:34-181]()

Key components installed in the container:

| Component | Version | Purpose |
|-----------|---------|---------|
| Rust Toolchain | 1.97.0 | Primary build toolchain [rust-toolchain.toml:14]() |
| Python | 3.12 | Integration tests and tooling [tools/devctr/pyproject.toml:32]() |
| QEMU | 8.1.1 | vhost-user-blk backend for testing [tools/devctr/Dockerfile:52]() |
| libseccomp | v2.6.1 | Static library for seccomp filters [tools/devctr/Dockerfile:74]() |
| iperf3-vsock | 9245f9a | Network performance testing [tools/devctr/Dockerfile:97]() |

---

## The devtool Script

The `devtool` script located at `tools/devtool` is the primary interface for building, testing, and interacting with Firecracker's development environment. It handles Docker orchestration transparently.

### devtool Command Structure

```mermaid
graph LR
    DEVTOOL["./devtool"]
    
    subgraph "Build_Commands"
        BUILD["build<br/>--release --libc musl|gnu"]
    end
    
    subgraph "Test_Commands"
        TEST["test<br/>-- pytest args"]
    end
    
    subgraph "Development_Commands"
        SHELL["shell<br/>Interactive bash"]
    end
    
    DEVTOOL --> BUILD
    DEVTOOL --> TEST
    DEVTOOL --> SHELL
```

**Sources:** [tools/devtool:13-56]()

### Container Execution Model

The script orchestrates Docker container execution with specific bind mounts to persist build artifacts and caches on the host.

| Host Path | Container Path | Purpose |
|-----------|----------------|---------|
| `FC_ROOT_DIR` | `/firecracker` | Source code (read-write) [tools/devtool:109]() |
| `CARGO_REGISTRY_DIR` | Host-side cache | Cargo crate cache [tools/devtool:98]() |
| `CARGO_TARGET_DIR` | `/firecracker/build/cargo_target` | Build artifacts [tools/devtool:116]() |
| `KERNEL_DIR` | `/firecracker/.kernel` | Guest kernel sources [tools/devtool:132]() |

**Sources:** [tools/devtool:83-116]()

---

## Cargo Workspace Structure

Firecracker uses a Cargo workspace to manage multiple related crates, allowing shared dependencies and atomic builds.

### Build Targets and libc Flavors

Firecracker supports both `musl` and `gnu` targets, though production releases are strictly `musl`-based for static linking.

| Target Triple | libc | Use Case |
|---------------|------|----------|
| `x86_64-unknown-linux-musl` | musl | Production x86 builds (default) [rust-toolchain.toml:15]() |
| `aarch64-unknown-linux-musl` | musl | Production ARM64 builds [rust-toolchain.toml:15]() |

**Sources:** [rust-toolchain.toml:15]()

---

## Dependency Management

Firecracker employs strict dependency pinning across Rust and Python to ensure reproducible builds.

### Rust Toolchain Pinning

The Rust toolchain version is specified in `rust-toolchain.toml`. This ensures that even if a host has a different version, Cargo will download the correct one for A/B testing or CI validation.

```toml
[toolchain]
channel = "1.97.0"
targets = ["x86_64-unknown-linux-musl", "aarch64-unknown-linux-musl"]
profile = "minimal"
```

**Sources:** [rust-toolchain.toml:13-16]()

### Python Dependencies (Poetry)

Python dependencies for integration tests are managed by Poetry and locked in `tools/devctr/poetry.lock`.

| Dependency | Version | Purpose |
|------------|---------|---------|
| `pytest` | `>=8,<10` | Core test runner [tools/devctr/pyproject.toml:26]() |
| `requests` | `^2.32.4` | HTTP client for API tests [tools/devctr/pyproject.toml:34]() |
| `numpy` | `^2.3.4` | Performance data analysis [tools/devctr/pyproject.toml:21]() |

**Sources:** [tools/devctr/pyproject.toml:1-41](), [tools/devctr/poetry.lock:1-12]()

---

## Guest Artifact Rebuilding

The `resources/rebuild.sh` script generates guest kernels and root filesystems for integration tests.

### Kernel Build Process

The script supports building kernels for both `x86_64` and `aarch64`. For `x86_64`, it generates both uncompressed `vmlinux` (ELF) and compressed `bzImage` artifacts.

**Code Entity Mapping: Guest Kernel Pipeline**

```mermaid
graph TB
    REBUILD["rebuild.sh"]
    
    subgraph "Function_Entities"
        CLONE["clone_amazon_linux_repo"]
        GET_TAG["get_tag"]
        BUILD_AL["build_al_kernel"]
    end
    
    subgraph "Output_Artifacts"
        VMLINUX["vmlinux-VERSION"]
        BZIMAGE["bzImage-VERSION (x86_64)"]
        CONFIG["vmlinux-VERSION.config"]
    end
    
    REBUILD --> CLONE
    CLONE --> GET_TAG
    GET_TAG --> BUILD_AL
    BUILD_AL --> VMLINUX
    BUILD_AL --> BZIMAGE
    BUILD_AL --> CONFIG
```

**Sources:** [resources/rebuild.sh:127-189]()

*   **x86_64:** Builds `vmlinux` and `bzImage` by setting `target="vmlinux bzImage"` [resources/rebuild.sh:153-155]().
*   **aarch64:** Builds a PE `Image` [resources/rebuild.sh:157-160]().
*   **Patching:** Applies version-specific patches from `resources/patches/` before compilation using `git apply` [resources/rebuild.sh:144-148]().
*   **FIPS Support:** CI kernels (except 5.10) are verified for FIPS mode compatibility in integration tests [tests/integration_tests/security/test_fips.py:22-24]().

### Rootfs Generation

The script uses `build_ci_rootfs` to create Squashfs images for testing [resources/rebuild.sh:52-57](). It also generates an `initramfs.cpio` containing a basic busybox environment for fast boot tests [resources/rebuild.sh:61-96](). The `tools/setup-ci-artifacts.sh` script is used to inject SSH keys into these rootfs images and convert Squashfs to writable ext4 images for specific test scenarios [tools/setup-ci-artifacts.sh:19-42]().

### Debug Information Handling

Firecracker uses a "strip-and-split" strategy for debug information. The `vmlinux_split_debuginfo` function extracts symbols to a separate `.debug` file and adds a `gnu-debuglink` to the stripped binary [resources/rebuild.sh:213-225]().

---

## Development Workflows

### Common Development Tasks

**Build debug binaries:**
```bash
./devtool build
```
**Sources:** [tools/devtool:13]()

**Build release binaries:**
```bash
./devtool build --release
```
**Sources:** [tools/devtool:44]()

**Run the test battery:**
```bash
./devtool test
```
**Sources:** [tools/devtool:15]()

**Enter the container shell:**
```bash
./devtool shell
```
**Sources:** [tools/devtool:17]()

### Artifact Retrieval
The `devtool` script can automatically retrieve the newest artifacts from S3 using `get_newest_s3_artifacts` which queries the `firecracker-ci` bucket and returns the most recent path based on `LastModified` metadata [tools/devtool:150-168](). Local storage is managed via `get_local_artifacts_path` [tools/devtool:172-175]().

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



This page provides a high-level architectural overview of Firecracker's design, focusing on the main processes, core components, and their interactions during runtime. It serves as a roadmap for understanding how the VMM orchestrates virtualization, device management, and security isolation.

## Process Architecture

Firecracker's runtime consists of two main processes that work together to provide secure microVM execution:

### Dual-Process Model

```mermaid
graph TB
    subgraph "Host_Environment"
        [USER_TOOL]("User/Management Tool")
        [JAILER_BIN]("jailer binary<br/>src/jailer/")
        [FC_BIN]("firecracker binary<br/>src/firecracker/")
    end
    
    subgraph "Guest_Environment"
        [GUEST_OS]("Guest OS & Applications")
    end
    
    subgraph "Linux_Kernel"
        [KVM_DEV]("/dev/kvm<br/>KVM Hypervisor")
        [SECCOMP_MOD]("Seccomp BPF Filters<br/>src/vmm/src/seccomp/")
        [CGROUPS_MOD]("cgroups v1/v2<br/>CPU/Memory Limits")
        [NAMESPACES_MOD]("Namespaces<br/>PID, Net, Mount")
    end
    
    [USER_TOOL] -->|"HTTP over Unix Socket"| [FC_BIN]
    [USER_TOOL] -->|"exec with --id, --chroot"| [JAILER_BIN]
    [JAILER_BIN] -->|"execve() into"| [FC_BIN]
    [JAILER_BIN] -->|"apply_filter()"| [SECCOMP_MOD]
    [JAILER_BIN] -->|"cgroup_write()"| [CGROUPS_MOD]  
    [JAILER_BIN] -->|"chroot(), setns()"| [NAMESPACES_MOD]
    
    [FC_BIN] -->|"KVM ioctls<br/>ioctl(KVM_CREATE_VM)"| [KVM_DEV]
    [KVM_DEV] -->|"Hardware-assisted<br/>virtualization"| [GUEST_OS]
    
    [SECCOMP_MOD] -->|"Filter syscalls"| [FC_BIN]
    [CGROUPS_MOD] -->|"Enforce limits"| [FC_BIN]
    [NAMESPACES_MOD] -->|"Isolate resources"| [FC_BIN]
```

**Jailer Process**: The `jailer` binary is a security wrapper that establishes isolation boundaries before `execve()` into the Firecracker process. Key responsibilities include creating namespaces, chrooting, and dropping privileges [README.md:129-132](). It handles platform-specific fixes, such as the aarch64 TOCTOU race fix for CPU cache file ownership [CHANGELOG.md:82-84]().

**Firecracker Process**: The main VMM process that runs within the jailer's security constraints. It initializes the `EventManager` for event-driven operation [src/vmm/src/lib.rs:170-171](), sets up the HTTP API server over a Unix domain socket [src/firecracker/swagger/firecracker.yaml:1-20](), and creates the `Vmm` struct which manages the KVM interface, devices, and vCPUs [src/vmm/src/lib.rs:218-245]().

**Sources:** [docs/prod-host-setup.md:85-114](), [docs/design.md:71-80](), [src/vmm/src/lib.rs:8-10](), [CHANGELOG.md:82-84]()

## VMM Internal Architecture

The Firecracker process is built around a central `Vmm` struct that coordinates all virtualization activities:

### Core VMM Structure

```mermaid
graph TB
    subgraph "Firecracker_Process"
        [MAIN_RS]("main()<br/>src/firecracker/src/main.rs")
        [API_ADAPTER]("ApiServerAdapter<br/>src/firecracker/src/api_server_adapter.rs")
        [EVENT_MGR]("EventManager<br/>src/vmm/src/lib.rs")
        [VMM_STRUCT]("Vmm struct<br/>src/vmm/src/lib.rs")
        
        subgraph "Vmm_Fields"
            [INSTANCE_INFO]("instance_info: InstanceInfo")
            [VM_OBJ]("vm: Vm")
            [DEV_MGR]("device_manager: DeviceManager")
            [VCPU_HANDLES]("vcpus_handles: Mutex&lt;Vec&lt;VcpuHandle&gt;&gt;")
        end
        
        subgraph "DeviceManager_Components"
            [MMIO_MGR]("MMIOVirtioDevices<br/>src/vmm/src/device_manager/mmio.rs")
            [PCI_MGR]("PciManager")  
        end
        
        subgraph "VirtIO_Device_Registry"
            [VIRTIO_NET]("Net")
            [VIRTIO_BLOCK]("Block")
            [VIRTIO_VSOCK]("Vsock")
            [VIRTIO_BALLOON]("Balloon")
        end
    end
    
    [MAIN_RS] -->|"EventManager::new()"| [EVENT_MGR]
    [MAIN_RS] -->|"ApiServerAdapter::new()"| [API_ADAPTER]
    [API_ADAPTER] -->|"Manages lifecycle"| [VMM_STRUCT]
    
    [VMM_STRUCT] --> [INSTANCE_INFO]
    [VMM_STRUCT] --> [VM_OBJ]
    [VMM_STRUCT] --> [DEV_MGR]  
    [VMM_STRUCT] --> [VCPU_HANDLES]
    
    [DEV_MGR] --> [MMIO_MGR]
    [DEV_MGR] --> [PCI_MGR]
    
    [MMIO_MGR] --> [VIRTIO_NET]
    [MMIO_MGR] --> [VIRTIO_BLOCK]
    [MMIO_MGR] --> [VIRTIO_VSOCK]
    [MMIO_MGR] --> [VIRTIO_BALLOON]
```

The `Vmm` struct acts as the central coordinator. Each Firecracker process encapsulates exactly one microVM [src/vmm/src/lib.rs:8-10]().

| Component | Role | Source |
|-------|------|---------|
| **API Thread** | Responsible for the HTTP API server and control plane; not in the fast path. | [docs/design.md:72-73]() |
| **VMM Thread** | Exposes the machine model, MMDS, and VirtIO devices via an event loop. | [docs/design.md:73-76]() |
| **vCPU Threads** | Created via KVM; run the `KVM_RUN` main loop for guest execution. | [docs/design.md:77-79]() |
| **Device Manager** | Manages `MMIOVirtioDevices` and `PciManager` for device registration. | [src/vmm/src/device_manager/mmio.rs:123-126](), [src/vmm/src/lib.rs:125-125]() |

**Sources:** [src/vmm/src/lib.rs:218-245](), [src/vmm/src/builder.rs:143-148](), [docs/design.md:71-80]()

## Component Interaction Patterns

Firecracker uses an event-driven architecture built around an `EventManager` for coordinating asynchronous operations:

### Event-Driven Communication Model

```mermaid
graph TB
    subgraph "API_Layer"
        [API_REQ]("HTTP API Request<br/>Unix Domain Socket")
        [VMM_ACTION]("VmmAction enum<br/>src/vmm/src/rpc_interface.rs")
        [API_CONTROLLER]("Preboot/RuntimeApiController")
    end
    
    subgraph "Event_Management" 
        [EVENT_MANAGER]("EventManager<br/>src/vmm/src/lib.rs")
        [EPOLL_LOOP]("Linux epoll")
    end
    
    subgraph "Device_Event_Handling"
        [DUMBO_STACK]("Dumbo Network Stack<br/>src/vmm/src/dumbo/mod.rs")
        [VIRTIO_MODELS]("VirtIO Device Models")
    end
    
    subgraph "vCPU_Communication"
        [VCPU_THREAD]("Vcpu Thread<br/>src/vmm/src/vstate/vcpu.rs")
    end
    
    [API_REQ] -->|"Deserialize to"| [VMM_ACTION]
    [VMM_ACTION] --> [API_CONTROLLER]
    
    [EVENT_MANAGER] --> [EPOLL_LOOP]
    [EPOLL_LOOP] -->|"Process I/O"| [VIRTIO_MODELS]
    [EPOLL_LOOP] -->|"MMDS traffic"| [DUMBO_STACK]
    
    [VCPU_THREAD] -->|"Synchronous I/O"| [VIRTIO_MODELS]
```

**Event-Driven Model**: The VMM thread handles the machine model and VirtIO devices using an event-driven loop via the `EventManager` [src/vmm/src/lib.rs:170-171](). This loop processes events for devices like `Vsock`, which now implements host-stream draining for improved throughput [CHANGELOG.md:94-100]().

**API Request Flow**: Users interact with the Firecracker API to configure the microVM via `VmmAction` variants, such as `ConfigureBootSource` or `LoadSnapshot`, before issuing the `StartMicroVm` command [src/vmm/src/rpc_interface.rs:53-131]().

**vCPU Communication**: `Vcpu` threads execute synchronous I/O and memory-mapped I/O operations which trigger events handled by device models [src/vmm/src/vstate/vcpu.rs:1-20]().

**Sources:** [src/vmm/src/rpc_interface.rs:53-152](), [src/vmm/src/lib.rs:126-130](), [docs/design.md:71-80](), [CHANGELOG.md:94-100]()

## Data Flow Architecture: MMDS Example

The MicroVM Metadata Service (MMDS) illustrates how data flows between the host API and the guest:

```mermaid
graph TB
    subgraph "Host_Side"
        [PUT_MMDS]("PUT /mmds")
        [MMDS_DATASTORE]("Mmds Datastore<br/>src/vmm/src/mmds/data_store.rs")
    end
    
    subgraph "VMM_Internal"
        [MMDS_BACKEND]("MMDS Backend<br/>src/vmm/src/mmds/mod.rs")
        [DUMBO_NET]("Dumbo Network Stack<br/>src/vmm/src/dumbo/mod.rs")
    end
    
    subgraph "Guest_Side"
        [GUEST_REQ]("GET http://169.254.169.254/")
        [VIRTIO_NET_DRV]("virtio-net driver")
    end
    
    [PUT_MMDS] --> [MMDS_BACKEND]
    [MMDS_BACKEND] --> [MMDS_DATASTORE]
    [GUEST_REQ] --> [VIRTIO_NET_DRV]
    [VIRTIO_NET_DRV] --> [DUMBO_NET]
    [DUMBO_NET] --> [MMDS_DATASTORE]
    [MMDS_DATASTORE] --> [DUMBO_NET]
    [DUMBO_NET] --> [VIRTIO_NET_DRV]
```

**MMDS Components**:
- **Backend**: Part of the RPC interface; handles `PutMMDS` and `PatchMMDS` requests from the host [src/vmm/src/rpc_interface.rs:99-104]().
- **Data Store**: A structure representing the JSON metadata, now supporting versions V1 and V2 [src/vmm/src/mmds/data_store.rs:15-16]().
- **Dumbo**: A minimalist HTTP/TCP/IPv4 stack that intercepts guest traffic heading to the MMDS IP [src/vmm/src/lib.rs:85-85]().

**Sources:** [src/vmm/src/rpc_interface.rs:99-104](), [src/vmm/src/resources.rs:127-132](), [src/vmm/src/lib.rs:148-148]()

## Detailed Sub-Architectures

For deeper dives into specific architectural areas, refer to the following child pages:

- [Core Runtime Architecture](#3.1) — Explains the one-process-per-microVM model, threading architecture (API, VMM, vCPU threads), and KVM integration. Also covers supported boot formats like `vmlinux`, `bzImage` [CHANGELOG.md:29-32](), and `PVH`.
- [VMM Core and Builder](#3.2) — Details the `Vmm` struct, builder pattern for microVM construction using `build_microvm_for_boot` [src/vmm/src/builder.rs:143-143](), and resource initialization.
- [MicroVM Lifecycle](#3.3) — Documents the complete lifecycle: spawn, configure, start, pause, resume, snapshot, restore, and termination.
- [API Server and RPC Interface](#3.4) — Explains the Unix socket API, `VmmAction` enum [src/vmm/src/rpc_interface.rs:53-53](), and API state enforcement.
- [Event-Driven Runtime](#3.5) — Details the `EventManager`, `epoll` loop, event subscribers, and event handling patterns.
- [Memory Management](#3.6) — Explains guest memory allocation, huge pages (`None`, `2M`, and `Transparent` modes via `madvise(MADV_HUGEPAGE)`) [CHANGELOG.md:20-24](), and memory backends [src/vmm/src/persist.rs:39-40]().

---

# Page: Core Runtime Architecture

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/firecracker/src/api_server_adapter.rs](src/firecracker/src/api_server_adapter.rs)
- [src/firecracker/src/main.rs](src/firecracker/src/main.rs)
- [src/firecracker/src/metrics.rs](src/firecracker/src/metrics.rs)
- [src/vmm/src/acpi/mod.rs](src/vmm/src/acpi/mod.rs)
- [src/vmm/src/arch/aarch64/fdt.rs](src/vmm/src/arch/aarch64/fdt.rs)
- [src/vmm/src/arch/aarch64/layout.rs](src/vmm/src/arch/aarch64/layout.rs)
- [src/vmm/src/arch/aarch64/mod.rs](src/vmm/src/arch/aarch64/mod.rs)
- [src/vmm/src/arch/aarch64/regs.rs](src/vmm/src/arch/aarch64/regs.rs)
- [src/vmm/src/arch/aarch64/vcpu.rs](src/vmm/src/arch/aarch64/vcpu.rs)
- [src/vmm/src/arch/mod.rs](src/vmm/src/arch/mod.rs)
- [src/vmm/src/arch/x86_64/layout.rs](src/vmm/src/arch/x86_64/layout.rs)
- [src/vmm/src/arch/x86_64/mod.rs](src/vmm/src/arch/x86_64/mod.rs)
- [src/vmm/src/arch/x86_64/mptable.rs](src/vmm/src/arch/x86_64/mptable.rs)
- [src/vmm/src/arch/x86_64/regs.rs](src/vmm/src/arch/x86_64/regs.rs)
- [src/vmm/src/arch/x86_64/vcpu.rs](src/vmm/src/arch/x86_64/vcpu.rs)
- [src/vmm/src/arch/x86_64/xstate.rs](src/vmm/src/arch/x86_64/xstate.rs)
- [src/vmm/src/vstate/kvm.rs](src/vmm/src/vstate/kvm.rs)
- [src/vmm/src/vstate/vcpu.rs](src/vmm/src/vstate/vcpu.rs)
- [tests/integration_tests/build/test_coverage.py](tests/integration_tests/build/test_coverage.py)

</details>



## Purpose and Scope

This document describes Firecracker's core runtime architecture, focusing on the one-process-per-microVM model, threading architecture, and KVM integration. It explains how a single Firecracker process encapsulates one microVM and orchestrates execution across multiple specialized threads. It also details the supported boot formats including `vmlinux`, `bzImage`, and PVH.

For information about the VMM struct and builder pattern, see [VMM Core and Builder](3.2). For details on the microVM lifecycle and state transitions, see [MicroVM Lifecycle](3.3). For API design and request handling, see [API Server and RPC Interface](3.4).

---

## One Process Per MicroVM Model

Firecracker implements a strict **one-process-per-microVM** isolation model. Each Firecracker process encapsulates exactly one microVM, providing a strong security boundary and simplifying resource management.

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Process Isolation** | Each microVM runs in a separate Linux process with its own address space. |
| **Resource Ownership** | All threads, file descriptors, and memory belong to a single microVM. |
| **Security Boundary** | Process boundaries enforce isolation between microVMs. |
| **Lifecycle** | Process termination destroys the microVM completely. |
| **No Multiplexing** | No process-level sharing between microVMs. |

### Architecture Diagram

```mermaid
graph TB
    subgraph Host["Host System"]
        KVM["/dev/kvm<br/>KVM Device"]
        TAP1["TAP Device<br/>tap0"]
        TAP2["TAP Device<br/>tap1"]
        Block1["Block File<br/>rootfs.ext4"]
        Block2["Block File<br/>data.img"]
    end
    
    subgraph Process1["Firecracker Process 1<br/>(PID 1000)<br/>MicroVM 1"]
        API1["API Thread"]
        VMM1["VMM Thread"]
        VCPU1_1["vCPU Thread 0"]
        VCPU1_2["vCPU Thread 1"]
    end
    
    subgraph Process2["Firecracker Process 2<br/>(PID 2000)<br/>MicroVM 2"]
        API2["API Thread"]
        VMM2["VMM Thread"]
        VCPU2_1["vCPU Thread 0"]
    end
    
    Process1 --> KVM
    Process2 --> KVM
    Process1 --> TAP1
    Process2 --> TAP2
    Process1 --> Block1
    Process2 --> Block2
```

**Sources:** [src/firecracker/src/main.rs:159-170](), [src/firecracker/src/api_server_adapter.rs:50-81]()

---

## Threading Architecture

Each Firecracker process runs multiple threads with distinct responsibilities. This architecture separates control plane operations from data plane execution and isolates potentially malicious guest code in vCPU threads.

### Thread Model Overview

```mermaid
graph TB
    subgraph Firecracker["Firecracker Process"]
        subgraph ControlPlane["Control Plane"]
            API["API Thread<br/>ApiServer<br/>HttpServer"]
        end
        
        subgraph DataPlane["Data Plane"]
            VMM_T["VMM Thread<br/>Main Thread<br/>EventManager Loop"]
        end
        
        subgraph GuestExecution["Guest Execution"]
            VCPU0["vCPU Thread 0<br/>Vcpu Handle<br/>KVM_RUN Loop"]
            VCPU1["vCPU Thread 1<br/>Vcpu Handle<br/>KVM_RUN Loop"]
        end
    end
    
    UnixSocket["Unix Socket<br/>/run/firecracker.socket"]
    EventFd["EventFd<br/>api_event_fd"]
    
    UnixSocket --> API
    API --> EventFd
    EventFd --> VMM_T
    
    VCPU0 -.->|"VM Exit"| VMM_T
    VCPU1 -.->|"VM Exit"| VMM_T
    
    VMM_T -.->|"Device Emulation"| VCPU0
    VMM_T -.->|"Device Emulation"| VCPU1
```

**Sources:** [src/firecracker/src/api_server_adapter.rs:161-174](), [src/firecracker/src/main.rs:51-51]()

### Thread Responsibilities

| Thread | Purpose | Trust Level | Seccomp Filter |
|--------|---------|-------------|----------------|
| API Thread | Handle HTTP API requests, configuration | Trusted | `api` filter |
| VMM Thread | Device emulation, event loop, I/O | Semi-Trusted | `vmm` filter |
| vCPU Threads | Execute guest code via KVM | Untrusted | `vcpu` filter |

**Sources:** [src/firecracker/src/api_server_adapter.rs:175-182](), [src/firecracker/src/main.rs:172-188]()

---

## API Thread

The API thread runs the `HttpServer` and handles all control plane operations. It is isolated from the data plane and communicates with the VMM thread via asynchronous notifications.

### Responsibilities

- Listen on Unix domain socket, defaulting to `/run/firecracker.socket` [src/firecracker/src/main.rs:51-51]().
- Parse and validate HTTP API requests via `ApiServer` [src/firecracker/src/api_server_adapter.rs:22-22]().
- Return responses to API clients via `ApiResponse` [src/firecracker/src/api_server_adapter.rs:12-15]().

### Channel Communication

The API thread communicates with the VMM thread using Rust MPSC channels and `EventFd` for notification:

- **ApiRequest**: Enum defining all supported control operations sent to the VMM [src/firecracker/src/api_server_adapter.rs:12-15]().
- **api_event_fd**: An `EventFd` (specifically `EFD_SEMAPHORE`) used to notify the `EventManager` in the VMM thread of pending actions [src/firecracker/src/api_server_adapter.rs:168-174]().

**Sources:** [src/firecracker/src/api_server_adapter.rs:161-174](), [src/firecracker/src/api_server_adapter.rs:43-49]()

---

## VMM Thread

The VMM thread is the main thread of the Firecracker process. It runs the event loop, performs device emulation, and handles I/O operations.

### Responsibilities

- Run the `EventManager` epoll loop [src/firecracker/src/api_server_adapter.rs:69-76]().
- Process API requests via `ApiServerAdapter` which implements `MutEventSubscriber` [src/firecracker/src/api_server_adapter.rs:121-146]().
- Handle microVM shutdown and exit code propagation [src/firecracker/src/api_server_adapter.rs:78-83]().

### Event-Driven Architecture

The VMM thread uses an event-driven model based on Linux `epoll`:

```mermaid
graph TB
    subgraph VMMThread["VMM Thread (Main Thread)"]
        EventManager["EventManager<br/>run() Loop"]
        
        subgraph Subscribers["MutEventSubscriber"]
            APIAdapter["ApiServerAdapter<br/>process()"]
        end
    end
    
    APIEventFd["api_event_fd"]
    
    APIEventFd -->|"EPOLLIN"| EventManager
    EventManager --> APIAdapter
```

**Sources:** [src/firecracker/src/api_server_adapter.rs:121-146](), [src/firecracker/src/api_server_adapter.rs:69-76]()

---

## vCPU Threads

vCPU threads are responsible for executing guest code. Each vCPU in the guest is mapped to exactly one thread in the host process [src/vstate/vcpu.rs:182-187]().

### The KVM_RUN Loop
The core of a vCPU thread is a loop that calls `KVM_RUN`. When a "VM Exit" occurs (e.g., the guest performs I/O), the `kvm_vcpu.run()` call returns, and Firecracker handles the exit reason [src/vstate/vcpu.rs:112-119]().

### Kicking vCPUs
Firecracker uses real-time signals (`SIGRTMIN`) to "kick" vCPUs out of guest mode when the VMM needs to perform an action (like pausing or snapshotting) [src/vstate/vcpu.rs:32-33](), [src/vstate/vcpu.rs:124-132]().

**Sources:** [src/vmm/src/vstate/vcpu.rs:90-119](), [src/vmm/src/vstate/vcpu.rs:182-200]()

---

## KVM Integration

Firecracker uses the Linux KVM (Kernel-based Virtual Machine) subsystem for hardware-accelerated virtualization.

### Core KVM Wrappers

| Struct | File | Description |
|--------|------|-------------|
| `Kvm` | `src/vmm/src/arch/[arch]/kvm.rs` | Architecture-specific wrapper for KVM capabilities [src/vmm/src/arch/mod.rs:17-17](), [src/vmm/src/arch/mod.rs:33-33](). |
| `KvmVm` | `src/vmm/src/vstate/vm.rs` | Wrapper for the VM file descriptor and memory mapping [src/vmm/src/vstate/vcpu.rs:30-30](). |
| `Vcpu` | `src/vmm/src/vstate/vcpu.rs` | Wrapper for individual vCPU execution and signaling [src/vmm/src/vstate/vcpu.rs:91-108](). |

### Architecture-Specific Integration
- **x86_64**: Manages CPUID, MSRs (Model Specific Registers), and interrupt controllers like the LAPIC [src/vmm/src/arch/x86_64/vcpu.rs:121-139]().
- **aarch64**: Manages system registers (e.g., `MPIDR_EL1`) and creates the Flattened Device Tree (FDT) to describe hardware to the guest [src/vmm/src/arch/aarch64/fdt.rs:68-113](), [src/vmm/src/arch/aarch64/regs.rs:83-85]().

**Sources:** [src/vmm/src/vstate/vcpu.rs:90-108](), [src/vmm/src/arch/x86_64/vcpu.rs:168-176](), [src/vmm/src/arch/aarch64/vcpu.rs:130-155]()

---

## Supported Boot Formats

Firecracker supports multiple guest kernel image formats and boot protocols, ensuring compatibility with standard Linux builds and optimized cloud-native formats.

### 1. Uncompressed ELF (vmlinux)
The primary boot format. Firecracker parses the ELF headers to locate the entry point and load segments directly into guest memory [src/vmm/src/arch/x86_64/mod.rs:63-63]().

### 2. bzImage (x86_64)
Firecracker supports booting `bzImage` guest kernels on x86_64. The kernel image format is detected automatically. It requires a 64-bit entry point within the `bzImage` [src/vmm/src/arch/x86_64/mod.rs:100-101]().

### 3. PVH Direct Boot
Firecracker supports the PVH (Paravirtualized Hardware) boot protocol via `PvhBootConfigurator` [src/vmm/src/arch/x86_64/mod.rs:59-59](). This provides a lightweight, fast-booting alternative to legacy BIOS/UEFI boot protocols.

### Implementation Logic

The boot process is orchestrated in `configure_system_for_boot` for each architecture.

| Feature | Entity | Location |
|---------|--------|----------|
| ELF Loader | `ElfLoader` | [src/vmm/src/arch/x86_64/mod.rs:63-63]() |
| bzImage Loader | `BzImageLoader` | [src/vmm/src/arch/x86_64/mod.rs:62-62]() |
| PVH Support | `PvhBootConfigurator` | [src/vmm/src/arch/x86_64/mod.rs:59-59]() |
| AArch64 PE Loader | `PE` (Loader) | [src/vmm/src/arch/aarch64/mod.rs:23-23]() |

**Sources:** [src/vmm/src/arch/x86_64/mod.rs:58-68](), [src/vmm/src/arch/aarch64/mod.rs:92-102](), [src/vmm/src/arch/mod.rs:85-102]()

---

# Page: VMM Core and Builder

# VMM Core and Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/arch/aarch64/vm.rs](src/vmm/src/arch/aarch64/vm.rs)
- [src/vmm/src/arch/x86_64/vm.rs](src/vmm/src/arch/x86_64/vm.rs)
- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/acpi.rs](src/vmm/src/device_manager/acpi.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/devices/acpi/vmclock.rs](src/vmm/src/devices/acpi/vmclock.rs)
- [src/vmm/src/devices/acpi/vmgenid.rs](src/vmm/src/devices/acpi/vmgenid.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/src/vstate/resources.rs](src/vmm/src/vstate/resources.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)
- [tests/integration_tests/functional/test_max_devices.py](tests/integration_tests/functional/test_max_devices.py)

</details>



This page documents the central `Vmm` struct, the builder pattern for VM construction, the `VmResources` configuration store, and the orchestration logic that ties these components together. For information about the complete VM lifecycle state transitions, see [MicroVM Lifecycle](3.3). For API-level interactions, see [3.4 API Server and RPC Interface]().

## Purpose and Scope

The VMM Core represents the heart of Firecracker's virtual machine monitor. It consists of:

- **`Vmm` struct** - The central orchestrator that owns and manages all VM resources [src/vmm/src/lib.rs:294-314]().
- **`VmResources`** - A configuration store holding device configurations before VM instantiation [src/vmm/src/resources.rs:107-141]().
- **Builder functions** - Factory functions that construct a `Vmm` from `VmResources` configurations [src/vmm/src/builder.rs:143-148]().

This page focuses on the construction and structure of these components. Runtime operations like pause/resume and device management are covered in subsequent pages.

## Core Components Overview

The following diagram bridges the natural language concepts of the boot process to the specific code entities involved.

### Boot Orchestration Flow
```mermaid
graph TB
    subgraph "Pre-Boot Phase"
        API["PrebootApiController [src/vmm/src/rpc_interface.rs]"]
        VMRES["VmResources [src/vmm/src/resources.rs:108]"]
        
        API -->|"configures"| VMRES
    end
    
    subgraph "Builder Module [src/vmm/src/builder.rs]"
        BUILD_BOOT["build_microvm_for_boot() [src/vmm/src/builder.rs:143]"]
        BUILD_AND_BOOT["build_and_boot_microvm() [src/vmm/src/builder.rs:378]"]
        BUILD_SNAP["build_microvm_from_snapshot() [src/vmm/src/builder.rs:436]"]
        
        BUILD_AND_BOOT -->|"calls"| BUILD_BOOT
        BUILD_AND_BOOT -->|"then calls"| RESUME["vmm.resume_vm() [src/vmm/src/lib.rs:436]"]
    end
    
    subgraph "VMM Core [src/vmm/src/lib.rs]"
        VMM["Vmm struct [src/vmm/src/lib.rs:294]"]
        VM["Vm (KVM wrapper) [src/vmm/src/vstate/vm.rs:116]"]
        DEVMGR["DeviceManager [src/vmm/src/device_manager/mod.rs:120]"]
        VCPUS["Vec<VcpuHandle> [src/vmm/src/lib.rs:309]"]
        
        VMM -->|"owns"| VM
        VMM -->|"owns"| DEVMGR
        VMM -->|"owns"| VCPUS
    end
    
    VMRES -->|"consumed by"| BUILD_BOOT
    VMRES -->|"consumed by"| BUILD_SNAP
    
    BUILD_BOOT -->|"produces"| VMM
    BUILD_SNAP -->|"produces"| VMM
    
    VMM -->|"registered with"| EVMGR["EventManager [src/vmm/src/lib.rs:171]"]
```
**Sources:** [src/vmm/src/builder.rs:143-151](), [src/vmm/src/lib.rs:294-314](), [src/vmm/src/resources.rs:108-141](), [src/vmm/src/builder.rs:378-392](), [src/vmm/src/builder.rs:436-548](), [src/vmm/src/lib.rs:171](), [src/vmm/src/device_manager/mod.rs:120]()

## The Vmm Struct

The `Vmm` struct is the central orchestrator of Firecracker. It owns all VM resources and coordinates their interactions.

### Structure Definition

| Field | Type | Purpose |
|-------|------|---------|
| `instance_info` | `InstanceInfo` | VM state and metadata (Running, Paused, etc.) [src/vmm/src/lib.rs:297]() |
| `shutdown_exit_code` | `Option<FcExitCode>` | Exit code when VM stops [src/vmm/src/lib.rs:301]() |
| `kvm` | `Kvm` | KVM subsystem handle with capabilities [src/vmm/src/lib.rs:303]() |
| `vm` | `Arc<Vm>` | KVM VM wrapper with memory and resources [src/vmm/src/lib.rs:305]() |
| `uffd` | `Option<Uffd>` | Userfaultfd for on-demand page loading [src/vmm/src/lib.rs:307]() |
| `vcpus_handles` | `Vec<VcpuHandle>` | Handles to vCPU threads [src/vmm/src/lib.rs:309]() |
| `vcpus_exit_evt` | `EventFd` | Event signaled when any vCPU exits [src/vmm/src/lib.rs:311]() |
| `device_manager` | `DeviceManager` | Manages all peripheral devices [src/vmm/src/lib.rs:313]() |

**Sources:** [src/vmm/src/lib.rs:294-314]()

### Key Responsibilities

```mermaid
graph LR
    VMM["Vmm [src/vmm/src/lib.rs:294]"]
    
    VMM -->|"pause_vm() [src/vmm/src/lib.rs:379]"| PAUSE["Send VcpuEvent::Pause to vCPUs"]
    VMM -->|"resume_vm() [src/vmm/src/lib.rs:436]"| RESUME["Send VcpuEvent::Resume to vCPUs"]
    VMM -->|"save_state() [src/vmm/src/persist.rs:174]"| SAVE["Collect state from vCPUs, VM, devices"]
    VMM -->|"stop() [src/vmm/src/lib.rs:524]"| STOP["Send VcpuEvent::Finish to vCPUs"]
    
    PAUSE -->|"wait for"| RESP_P["VcpuResponse::Paused"]
    RESUME -->|"wait for"| RESP_R["VcpuResponse::Resumed"]
    SAVE -->|"wait for"| RESP_S["VcpuResponse::SavedState"]
```
**Sources:** [src/vmm/src/lib.rs:379-422](), [src/vmm/src/lib.rs:436-462](), [src/vmm/src/persist.rs:174-188](), [src/vmm/src/lib.rs:524-541]()

## VmResources Configuration Store

`VmResources` acts as a pre-boot configuration repository. It accumulates device configurations through API calls before VM construction.

### Structure

| Component | Type | Description |
|-----------|------|-------------|
| `machine_config` | `MachineConfig` | vCPU count, memory size, SMT, and CPU template [src/vmm/src/resources.rs:110]() |
| `boot_source` | `BootSource` | Kernel file, command line, and initrd [src/vmm/src/resources.rs:112]() |
| `block` | `BlockBuilder` | Block device configurations [src/vmm/src/resources.rs:113]() |
| `vsock` | `VsockBuilder` | Vsock device configuration [src/vmm/src/resources.rs:116]() |
| `balloon` | `BalloonBuilder` | Balloon device configuration [src/vmm/src/resources.rs:118]() |
| `net_builder` | `NetBuilder` | Network interface configurations [src/vmm/src/resources.rs:120]() |
| `mmds` | `Option<Arc<Mutex<Mmds>>>` | MicroVM Metadata Service data store [src/vmm/src/resources.rs:130]() |

**Sources:** [src/vmm/src/resources.rs:108-141]()

## Builder Pattern for VM Construction

Firecracker uses a builder pattern with three main entry points, each serving a different use case.

### Build Functions Overview

1.  **`build_microvm_for_boot()`**: The primary builder for creating a new VM from configuration. It produces a `Vmm` in the `Paused` state [src/vmm/src/builder.rs:143-151]().
2.  **`build_and_boot_microvm()`**: A convenience wrapper that builds and immediately resumes the VM [src/vmm/src/builder.rs:378-392]().
3.  **`build_microvm_from_snapshot()`**: Reconstructs a `Vmm` from a saved snapshot [src/vmm/src/builder.rs:436-548]().

### Construction Steps (build_microvm_for_boot)

The builder follows a strict sequence to ensure resources are initialized correctly:

- **Memory Allocation**: Allocates guest memory regions based on `MachineConfig` [src/vmm/src/builder.rs:158-160]().
- **KVM Initialization**: Creates the `Kvm` instance and registers memory regions [src/vmm/src/builder.rs:175-178]().
- **vCPU Creation**: Creates the requested number of vCPU objects via `vm.create_vcpus()` [src/vmm/src/builder.rs:179]().
- **Device Management**: Initializes the `DeviceManager` and attaches all configured virtio and legacy devices [src/vmm/src/builder.rs:194-281]().
- **Kernel Loading**: Loads the guest kernel into guest memory via `load_kernel()` [src/vmm/src/builder.rs:203-204]().
- **System Configuration**: Performs architecture-specific setup via `configure_system_for_boot()` [src/vmm/src/builder.rs:305-315]().
- **vCPU Threading**: Spawns the vCPU threads in a paused state [src/vmm/src/builder.rs:338-347]().

**Sources:** [src/vmm/src/builder.rs:143-369]()

## Snapshot Restoration

Restoring from a snapshot bypasses the standard boot flow and uses `MicrovmState` to rehydrate the VM.

```mermaid
graph TD
    SNAP["Snapshot Files (State + Memory)"]
    
    subgraph "Restoration Logic [src/vmm/src/builder.rs:436]"
        LOAD_MEM["Restore Memory (GuestMemoryMmap) [src/vmm/src/builder.rs:449]"]
        RESTORE_KVM["Restore KVM VM State [src/vmm/src/builder.rs:472]"]
        RESTORE_VCPUS["Restore vCPU Registers/State [src/vmm/src/builder.rs:487]"]
        RESTORE_DEVS["Restore Device States [src/vmm/src/builder.rs:507]"]
    end
    
    SNAP --> LOAD_MEM
    LOAD_MEM --> RESTORE_KVM
    RESTORE_KVM --> RESTORE_VCPUS
    RESTORE_VCPUS --> RESTORE_DEVS
    RESTORE_DEVS --> VMM_PAUSED["Vmm (Paused)"]
```
**Sources:** [src/vmm/src/builder.rs:436-548](), [src/vmm/src/persist.rs:91-102]()

### Restoration Order
The order of restoration is critical for correctness:
1.  **Memory**: Must be mapped first so devices and vCPUs can access it [src/vmm/src/builder.rs:449]().
2.  **vCPUs**: KVM requires vCPUs to exist before certain VM states are restored [src/vmm/src/builder.rs:479-487]().
3.  **Devices**: Devices are restored and re-attached to the bus, which involves rehydrating their internal states from `DeviceStates` [src/vmm/src/builder.rs:507-513]().

**Sources:** [src/vmm/src/builder.rs:436-548]()

## Resource Allocation and Memory

Firecracker manages guest resources through the `ResourceAllocator` and the `builder` logic to map configuration to physical layouts.

- **Resource Allocator**: The `ResourceAllocator` manages GSIs (Global System Interrupts) and MMIO address space [src/vmm/src/vstate/resources.rs:43-56](). It provides separate pools for legacy GSIs and MSI GSIs [src/vmm/src/vstate/resources.rs:70-72]().
- **Legacy and MSI GSIs**: Legacy GSIs are allocated in the range `GSI_LEGACY_START` to `GSI_LEGACY_END`, while MSI GSIs use `GSI_MSI_START` to `GSI_MSI_END` [src/vmm/src/vstate/resources.rs:70-72]().
- **MMIO Space**: The allocator partitions memory into 32-bit and 64-bit MMIO regions [src/vmm/src/vstate/resources.rs:73-82]().
- **DRAM Regions**: Primary guest memory allocated at boot based on `mem_size_mib` [src/vmm/src/builder.rs:158-160]().
- **Memory Hotplug**: If enabled, a specific region is reserved for `virtio-mem`, initialized via `VirtioMem` [src/vmm/src/builder.rs:180-192]().
- **MMIO Gap**: The `DeviceManager` ensures that virtio-over-MMIO devices are registered within the allocated MMIO ranges [src/vmm/src/device_manager/mmio.rs:175-186]().

**Sources:** [src/vmm/src/builder.rs:158-192](), [src/vmm/src/vstate/resources.rs:43-91](), [src/vmm/src/device_manager/mmio.rs:175-186]()

## Error Handling

The builder and VMM core define comprehensive error types for different failure modes:

- **`StartMicrovmError`**: Errors encountered during the construction or boot process, such as `MissingKernelConfig`, `AttachDevice`, or `AllocateResources` failures [src/vmm/src/builder.rs:67-128]().
- **`VmmError`**: Runtime errors, including communication failures with vCPU threads or device configuration errors [src/vmm/src/lib.rs:203-257]().

**Sources:** [src/vmm/src/builder.rs:67-128](), [src/vmm/src/lib.rs:203-257]()

---

# Page: MicroVM Lifecycle

# MicroVM Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)
- [tests/framework/utils_vsock.py](tests/framework/utils_vsock.py)
- [tests/host_tools/vsock_helper.c](tests/host_tools/vsock_helper.c)
- [tests/integration_tests/functional/test_pause_resume.py](tests/integration_tests/functional/test_pause_resume.py)
- [tests/integration_tests/functional/test_vsock.py](tests/integration_tests/functional/test_vsock.py)

</details>



This page documents the complete lifecycle of a Firecracker microVM from process creation through termination, including configuration, boot, runtime state transitions, snapshotting, and restoration. It covers the state machine, API interactions, and key code paths for each lifecycle phase.

For details on the API server architecture and request handling, see [API Server and RPC Interface](3.4). For snapshot file formats and memory backends, see [Snapshot System](5). For security boundaries enforced during the lifecycle, see [6. Security].

---

## Lifecycle Overview

A Firecracker microVM progresses through distinct phases, each governed by specific API controllers and state constraints. The lifecycle can be divided into two major paths:

**Fresh Boot Path**: Process spawn → Configuration → Build → Start → Runtime operations → Termination

**Snapshot Restore Path**: Process spawn → Load snapshot → Resume (optional) → Runtime operations → Termination

The `VmState` enum tracks the current state, enforcing strict transitions and preventing invalid operations [src/vmm/src/vmm_config/instance_info.rs:49]().

Sources: [src/vmm/src/vmm_config/instance_info.rs:49](), [src/vmm/src/rpc_interface.rs:50-149](), [src/vmm/src/builder.rs:65-128]()

---

## State Machine

The microVM state machine is managed within the `Vmm` struct, primarily transitioning between `NotStarted`, `Paused`, and `Running`.

### MicroVM State Transitions
```mermaid
stateDiagram-v2
    [*] --> NotStarted: "spawn()"
    
    state NotStarted {
        [*] --> PrebootConfiguration
        PrebootConfiguration: "PrebootApiController active"
        PrebootConfiguration: "PUT /boot-source"
        PrebootConfiguration: "PUT /drives"
        PrebootConfiguration: "PUT /network-interfaces"
        PrebootConfiguration: "PUT /machine-config"
    }
    
    NotStarted --> Paused: "PUT /actions {InstanceStart}"
    
    state Paused {
        [*] --> ReadyToResume
        ReadyToResume: "vCPUs created but not running"
        ReadyToResume: "Can create snapshots"
        ReadyToResume --> Snapshotting: "PUT /snapshot/create"
        Snapshotting: "save_state() + memory dump"
        Snapshotting --> ReadyToResume: "Snapshot complete"
    }
    
    Paused --> Running: "PUT /vm {state: Resumed}"
    
    state Running {
        [*] --> Executing
        Executing: "RuntimeApiController active"
        Executing: "vCPUs executing guest code"
        Executing: "PATCH /drives"
        Executing: "PATCH /network-interfaces"
        Executing: "PATCH /balloon"
    }
    
    Running --> Paused: "PUT /vm {state: Paused}"
    
    Paused --> [*]: "Process termination"
    Running --> [*]: "Process termination"
    
    note right of NotStarted
        build_microvm_for_boot()
        - Allocates guest memory
        - Creates vCPUs
        - Attaches devices
        - Applies seccomp filters
    end note
    
    note right of Running
        resume_vm()
        - Sends VcpuEvent::Resume
        - Waits for VcpuResponse::Resumed
        - Updates state to Running
    end note
    
    note right of Paused
        pause_vm()
        - Sends VcpuEvent::Pause
        - Waits for VcpuResponse::Paused
        - State allows snapshot creation
    end note
```

**State Transition Functions**:
- `NotStarted → Paused`: [src/vmm/src/builder.rs:143-148]() (`build_microvm_for_boot`)
- `Paused → Running`: [src/vmm/src/lib.rs:379-400]() (`resume_vm`)
- `Running → Paused`: [src/vmm/src/lib.rs:403-422]() (`pause_vm`)
- Snapshot creation: [src/vmm/src/persist.rs:169-191]() (`create_snapshot`)

Sources: [src/vmm/src/lib.rs:379-422](), [src/vmm/src/builder.rs:143-148](), [src/vmm/src/vmm_config/instance_info.rs:49]()

---

## Phase 1: Process Spawn and Initialization

The lifecycle begins when the Firecracker process is spawned. The process initializes fundamental resources before accepting API requests.

### Process Initialization Flow
```mermaid
graph TB
    Start["Process Start"] --> ParseArgs["Parse Command Line Args"]
    ParseArgs --> InitLogger["Initialize Logger"]
    InitLogger --> JailerCheck{"Jailed?"}
    
    JailerCheck -->|"Yes"| JailerSetup["Jailer Process Setup"]
    JailerCheck -->|"No"| DirectStart["Direct Start"]
    
    JailerSetup --> ExecFirecracker["exec() firecracker binary"]
    DirectStart --> InitVmm["Initialize VMM Context"]
    ExecFirecracker --> InitVmm
    
    InitVmm --> CreateApiServer["Create API Server"]
    CreateApiServer --> CreateControllers["Create API Controllers"]
    CreateControllers --> EventLoop["Enter Event Loop<br/>EventManager::run()"]
```

**Key Components Initialized**:

| Component | Purpose | Code Entity | Code Reference |
|-----------|---------|-------------|----------------|
| `InstanceInfo` | Tracks VM ID, state, version | `struct InstanceInfo` | [src/vmm/src/vmm_config/instance_info.rs:49]() |
| `VmResources` | Stores device configurations | `struct VmResources` | [src/vmm/src/resources.rs:108-141]() |
| `EventManager` | Manages epoll event loop | `type EventManager` | [src/vmm/src/lib.rs:171-171]() |
| `VmmAction` | Enum for API command routing | `enum VmmAction` | [src/vmm/src/rpc_interface.rs:53-149]() |

Sources: [src/vmm/src/resources.rs:108-141](), [src/vmm/src/lib.rs:171-171](), [src/vmm/src/vmm_config/instance_info.rs:49]()

---

## Phase 2: Configuration (PrebootApiController)

During the `NotStarted` state, the `PrebootApiController` accepts configuration API calls to define the microVM's resources via `VmResources`.

### Configuration Data Flow
```mermaid
graph LR
    subgraph "PrebootApiController"
        ApiRequest["API Request"] --> ActionRouter["VmmAction Router"]
        
        ActionRouter --> BootSource["ConfigureBootSource"]
        ActionRouter --> Drive["InsertBlockDevice"]
        ActionRouter --> Net["InsertNetworkDevice"]
        ActionRouter --> StartAction["StartMicroVm"]
        
        BootSource --> VmResources["VmResources"]
        Drive --> VmResources
        Net --> VmResources
        
        VmResources --> Validation["Validate Configuration"]
        
        StartAction --> BuildTrigger["Trigger Build"]
    end
```

**Configuration Actions**:

| VmmAction | Effect | Code Reference |
|-----------|--------|----------------|
| `ConfigureBootSource` | Sets kernel path and cmdline | [src/vmm/src/rpc_interface.rs:56-56]() |
| `InsertBlockDevice` | Adds/Updates block device config | [src/vmm/src/rpc_interface.rs:86-86]() |
| `InsertNetworkDevice` | Adds/Updates network device config | [src/vmm/src/rpc_interface.rs:94-94]() |
| `StartMicroVm` | Triggers build and boot | [src/vmm/src/rpc_interface.rs:131-131]() |

Sources: [src/vmm/src/rpc_interface.rs:53-149](), [src/vmm/src/resources.rs:108-141]()

---

## Phase 3: Build and Start (Paused State)

When `StartMicroVm` is triggered, `build_microvm_for_boot()` constructs the microVM.

**Build Steps** ([src/vmm/src/builder.rs:143-148]()):

1. **Allocate Guest Memory**: `vm_resources.allocate_guest_memory()` creates the `GuestMemoryMmap` [src/vmm/src/builder.rs:158-160]().
2. **Initialize KVM**: Create `Kvm` handle [src/vmm/src/builder.rs:175-175]().
3. **Initialize KvmVm**: The VM object is created, and vCPUs are initialized via architecture-specific calls [src/vmm/src/vstate/vm.rs:138-175]().
4. **Memory Registration**: Register DRAM regions with KVM.
5. **Device Manager**: Initialize `DeviceManager` and attach configured virtio devices [src/vmm/src/builder.rs:27-30]().
6. **Load Kernel**: Load the guest kernel into memory via `load_kernel()` [src/vmm/src/builder.rs:21-21]().
7. **System Configuration**: Configure platform-specific boot parameters via `configure_system_for_boot()` [src/vmm/src/builder.rs:21-21]().

The resulting microVM and vCPUs start in the **paused** state. `Vmm::resume_vm()` must be called to begin execution [src/vmm/src/builder.rs:140-142]().

Sources: [src/vmm/src/builder.rs:143-179](), [src/vmm/src/vstate/vm.rs:138-175](), [src/vmm/src/lib.rs:168-168]()

---

## Phase 4: Resume to Running State

Transitioning to `Running` requires signaling vCPU threads through the internal `Vmm` state management.

### Resume Execution Flow
```mermaid
graph TB
    ApiCall["PUT /vm {state: Resumed}"] --> RuntimeCtrl["RuntimeApiController"]
    RuntimeCtrl --> ResumeVm["Vmm::resume_vm()"]
    
    ResumeVm --> KickDevices["DeviceManager::kick_virtio_devices()"]
    KickDevices --> SendEvents["Send VcpuEvent::Resume to all vCPUs"]
    
    SendEvents --> vCPU["VcpuHandle::send_event()"]
    vCPU --> UpdateState["Set state = VmState::Running"]
```

**Resume Flow** ([src/vmm/src/lib.rs:379-400]()):
1. **Kick Devices**: Signal virtio devices to process queues [src/vmm/src/lib.rs:380-380]().
2. **Signal vCPUs**: Send `VcpuEvent::Resume` to all vCPU handles [src/vmm/src/lib.rs:383-386]().
3. **Wait for Acknowledge**: Wait for `VcpuResponse::Resumed` from each vCPU thread [src/vmm/src/lib.rs:389-396]().

Sources: [src/vmm/src/lib.rs:379-400](), [src/vmm/src/vstate/vcpu.rs:167-167]()

---

## Phase 5: Pause and Snapshot Creation

Snapshots can only be created when the VM is in the `Paused` state, as enforced by state checks [src/vmm/tests/integration_tests.rs:173-192]().

**Snapshot Creation Flow** ([src/vmm/src/persist.rs:169-191]()):
1. **Pause VM**: Ensure vCPUs are not running via `pause_vm()` [src/vmm/src/lib.rs:403-422]().
2. **Save State**: `vmm.save_state()` captures `MicrovmState` including `VmInfo`, `KvmState`, `VmState`, and `DevicesState` [src/vmm/src/persist.rs:174-176]().
3. **Write State File**: Serialize `MicrovmState` to the snapshot file using `snapshot_state_to_file()` [src/vmm/src/persist.rs:178-178]().
4. **Dump Memory**: Write guest memory contents to the memory file via `snapshot_memory_to_file()` [src/vmm/src/persist.rs:185-185]().
5. **Dirty Tracking**: For differential snapshots, virtio queue memory is marked dirty to ensure consistency [src/vmm/src/persist.rs:190-192]().

Sources: [src/vmm/src/persist.rs:169-191](), [src/vmm/src/lib.rs:403-422](), [src/vmm/tests/integration_tests.rs:173-192]()

---

## Phase 6: Snapshot Restoration

Restoring a VM bypasses the `NotStarted` configuration phase and uses `LoadSnapshotParams` via the `LoadSnapshot` action [src/vmm/src/rpc_interface.rs:98-98]().

**Restoration Steps**:
1. **Load State**: Deserialize `MicrovmState` from the snapshot file [src/vmm/src/persist.rs:91-102]().
2. **Memory Mapping**: Map the memory file into the process address space.
3. **Restore Devices**: Reconstruct devices from `DeviceStates` [src/vmm/src/device_manager/persist.rs:127-147]().
4. **vCPU Setup**: Restore vCPU registers and states from `vcpu_states` [src/vmm/src/persist.rs:99-99]().

Sources: [src/vmm/src/persist.rs:91-145](), [src/vmm/src/device_manager/persist.rs:127-147](), [src/vmm/src/rpc_interface.rs:95-98]()

---

## Phase 7: Termination

Termination involves stopping all threads, flushing metrics, and exiting the process with an appropriate exit code.

**Cleanup Implementation**:
1. **Stop vCPUs**: Send `VcpuEvent::Finish` to all vCPU threads [src/vmm/src/lib.rs:167-167]().
2. **Join Threads**: Wait for vCPU threads to terminate.
3. **Metrics**: Flush final metrics via `METRICS.write()` [src/vmm/src/signal_handler.rs:24-26]().
4. **Exit**: The process exits with a code such as `FcExitCode::Ok` [src/vmm/src/signal_handler.rs:28-29]().

Sources: [src/vmm/src/vstate/vcpu.rs:167-167](), [src/vmm/src/signal_handler.rs:22-29](), [src/vmm/src/lib.rs:167-168]()

---

## Summary Table: Lifecycle Phases

| Phase | State | Active Controller | Key Function |
|-------|-------|-------------------|--------------|
| **Configure** | `NotStarted` | `PrebootApiController` | `VmResources` configuration methods |
| **Build** | `NotStarted` → `Paused` | `PrebootApiController` | `build_microvm_for_boot` [src/vmm/src/builder.rs:143]() |
| **Resume** | `Paused` → `Running` | `RuntimeApiController` | `Vmm::resume_vm` [src/vmm/src/lib.rs:379]() |
| **Pause** | `Running` → `Paused` | `RuntimeApiController` | `Vmm::pause_vm` [src/vmm/src/lib.rs:403]() |
| **Snapshot** | `Paused` | `RuntimeApiController` | `create_snapshot` [src/vmm/src/persist.rs:169]() |
| **Restore** | `NotStarted` → `Paused` | `PrebootApiController` | `LoadSnapshot` action [src/vmm/src/rpc_interface.rs:98]() |
| **Terminate** | Any → None | N/A | `exit_with_code` [src/vmm/src/signal_handler.rs:22]() |

Sources: [src/vmm/src/lib.rs:379-422](), [src/vmm/src/rpc_interface.rs:53-149](), [src/vmm/src/builder.rs:143-179](), [src/vmm/src/persist.rs:169-191](), [src/vmm/src/signal_handler.rs:22-29]()

---

# Page: API Server and RPC Interface

# API Server and RPC Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/firecracker/src/api_server/mod.rs](src/firecracker/src/api_server/mod.rs)
- [src/firecracker/src/api_server_adapter.rs](src/firecracker/src/api_server_adapter.rs)
- [src/firecracker/src/lib.rs](src/firecracker/src/lib.rs)
- [src/firecracker/src/main.rs](src/firecracker/src/main.rs)
- [src/firecracker/src/metrics.rs](src/firecracker/src/metrics.rs)
- [tests/integration_tests/build/test_coverage.py](tests/integration_tests/build/test_coverage.py)

</details>



## Purpose and Scope

This document describes Firecracker's HTTP API server and its internal RPC (Remote Procedure Call) interface. The API server provides a REST-like HTTP interface over a Unix domain socket, which is translated into internal RPC messages that configure and control the microVM. This page focuses on the architecture and data flow of the API layer, not the specific HTTP endpoints themselves.

## Overview

Firecracker's API server operates on a Unix domain socket (default: `/run/firecracker.socket`) and accepts HTTP requests with JSON payloads [[src/firecracker/src/main.rs:51-51](), [src/firecracker/src/main.rs:160-164]()]. These requests are converted into strongly-typed `VmmAction` enum variants that represent all possible operations [[src/firecracker/src/api_server/mod.rs:127-133]()]. The system enforces a strict state machine: **pre-boot configuration** is handled by `PrebootApiController`, while **runtime operations** are handled by `RuntimeApiController` [[src/firecracker/src/api_server_adapter.rs:12-15](), [src/firecracker/src/api_server_adapter.rs:47-47]()].

The API server runs in a separate thread from the VMM and vCPU threads, communicating via channels and event file descriptors [[src/firecracker/src/api_server_adapter.rs:153-174]()]. This design ensures the control plane never interferes with the data plane (device emulation and guest execution).

**Key Components:**
- **API Server Thread**: Listens on Unix socket, parses HTTP requests into `VmmAction` variants [[src/firecracker/src/api_server/mod.rs:92-119]()].
- **PrebootApiController**: Validates and applies pre-boot configuration (devices, memory, vCPUs).
- **RuntimeApiController**: Handles runtime operations (pause/resume, snapshots, device updates) [[src/firecracker/src/api_server_adapter.rs:65-65]()].
- **ApiServerAdapter**: Event-driven bridge between API server thread and VMM event loop [[src/firecracker/src/api_server_adapter.rs:43-49]()].
- **HttpServer**: The underlying micro-http server implementation [[src/firecracker/src/api_server/mod.rs:15-15]()].

Sources: [src/firecracker/src/main.rs:51-164](), [src/firecracker/src/api_server_adapter.rs:43-174](), [src/firecracker/src/api_server/mod.rs:1-133]()

## Architecture and Request Flow

### API Data Flow and Component Association

```mermaid
graph TB
    subgraph "API_Server_Thread"
        UnixSocket["Unix_Socket<br/>/run/firecracker.socket"]
        HttpServer["HttpServer (micro_http)<br/>Parses_HTTP/JSON"]
        ApiServer["ApiServer<br/>Converts_to_VmmAction"]
    end
    
    subgraph "Channel_Communication"
        ToApiChan["to_api: Sender&lt;ApiResponse&gt;"]
        FromApiChan["from_api: Receiver&lt;ApiRequest&gt;"]
        ApiEventFd["api_event_fd: EventFd<br/>Signals_new_request"]
    end
    
    subgraph "VMM_Thread_(Event_Loop)"
        ApiAdapter["ApiServerAdapter<br/>MutEventSubscriber"]
        RuntimeCtrl["RuntimeApiController<br/>Handles_Runtime_State"]
        Vmm["Arc&lt;Mutex&lt;Vmm&gt;&gt;<br/>VMM_instance"]
    end
    
    UnixSocket -->|"HTTP_Request"| HttpServer
    HttpServer -->|"Parse_JSON"| ApiServer
    ApiServer -->|"Box&lt;VmmAction&gt;"| FromApiChan
    ApiServer -->|"write(1)"| ApiEventFd
    
    ApiEventFd -->|"EPOLLIN_event"| ApiAdapter
    ApiAdapter -->|"try_recv()"| FromApiChan
    
    ApiAdapter -->|"Runtime_requests"| RuntimeCtrl
    RuntimeCtrl -->|"Pause/Resume/Update"| Vmm
    
    ApiAdapter -->|"Box&lt;Result&gt;"| ToApiChan
    ToApiChan -->|"Response"| ApiServer
    ApiServer -->|"HTTP_Response"| UnixSocket
```

**Request Processing Flow:**

1. **HTTP Request Arrives**: Client sends HTTP request to Unix socket.
2. **Parse & Convert**: `HttpServer` parses JSON body; `ApiServer::handle_request` converts it to a `VmmAction` [[src/firecracker/src/api_server/mod.rs:122-145]()].
3. **Channel Send**: Action sent to VMM thread via `api_request_sender`; `to_vmm_fd` (an `EventFd`) is written to wake the event loop [[src/firecracker/src/api_server/mod.rs:171-174]()].
4. **Event Loop Processes**: `ApiServerAdapter::process()` receives `EventSet::IN` on the `api_event_fd`, reads the action from the channel, and stores it in `self.request` [[src/firecracker/src/api_server_adapter.rs:123-139]()].
5. **Controller Dispatch**: `ApiServerAdapter::handle_request` calls the `RuntimeApiController` to execute the action [[src/firecracker/src/api_server_adapter.rs:96-99]()].
6. **Execution**: The controller interacts with the `Vmm` instance or configuration resources [[src/firecracker/src/api_server_adapter.rs:87-94]()].
7. **Response**: Result sent back via `to_api` channel, and the `ApiServer` thread sends the HTTP response back to the client [[src/firecracker/src/api_server/mod.rs:175-182]()].

Sources: [src/firecracker/src/api_server/mod.rs:92-182](), [src/firecracker/src/api_server_adapter.rs:87-150]()

## VmmAction Enum: API Request Types

The `VmmAction` enum is the central abstraction representing all possible API operations. Each variant corresponds to one or more API endpoints and carries the necessary configuration data [[src/firecracker/src/api_server/mod.rs:23-23]()].

### VmmAction Entity Mapping

```mermaid
graph TB
    VmmAction["VmmAction_enum"]
    
    subgraph "Lifecycle_Actions"
        StartVM["StartMicroVm"]
        Pause["Pause"]
        Resume["Resume"]
        SendCtrl["SendCtrlAltDel"]
    end
    
    subgraph "Resource_Actions"
        ConfigBoot["ConfigureBootSource"]
        InsertBlock["InsertBlockDevice"]
        UpdateBlock["UpdateBlockDevice"]
        InsertNet["InsertNetworkDevice"]
        UpdateNet["UpdateNetworkInterface"]
    end
    
    subgraph "Snapshot_Actions"
        CreateSnap["CreateSnapshot"]
        LoadSnap["LoadSnapshot"]
    end
    
    VmmAction --> StartVM
    VmmAction --> Pause
    VmmAction --> Resume
    VmmAction --> ConfigBoot
    VmmAction --> CreateSnap
    VmmAction --> LoadSnap
```

**Action Categories:**

| Category | Key Actions | Enforced State |
|----------|-------------|----------------|
| **Lifecycle** | `StartMicroVm`, `Pause`, `Resume` | `Pause`/`Resume` requires microVM to be started. |
| **Configuration** | `ConfigureBootSource`, `InsertBlockDevice`, `InsertNetworkDevice` | Mostly pre-boot. |
| **Snapshots** | `CreateSnapshot`, `LoadSnapshot` | `CreateSnapshot` requires `Paused` state [[src/firecracker/src/api_server/mod.rs:163-167]()]. |
| **Updates** | `UpdateBlockDevice`, `UpdateNetworkInterface` | Runtime [[src/firecracker/src/api_server/mod.rs:168-168]()]. |

Sources: [src/firecracker/src/api_server/mod.rs:147-169](), [src/firecracker/src/api_server_adapter.rs:96-118]()

## ApiServerAdapter: Event-Driven Request Processing

The `ApiServerAdapter` is a `MutEventSubscriber` that bridges the API server thread and the VMM event loop [[src/firecracker/src/api_server_adapter.rs:121-121]()]. It listens for events on `api_event_fd` and processes queued API requests [[src/firecracker/src/api_server_adapter.rs:145-150]()].

**Pause Mode Handling:**

When the microVM is paused via the API, the `ApiServerAdapter` enters a mode where it performs blocking `recv()` calls on the `from_api` channel [[src/firecracker/src/api_server_adapter.rs:106-117]()]. This effectively freezes the event loop (including metrics and device timers) until a `Resume` action is received, as the thread does not return to the `EventManager`.

```rust
if request_is_pause {
    loop {
        let req = self.from_api.recv().expect("Error receiving API request.");
        let req_is_resume = *req == VmmAction::Resume;
        self._handle_request(*req, event_manager);
        if req_is_resume {
            break;
        }
    }
}
```
[src/firecracker/src/api_server_adapter.rs:106-117]()

Sources: [src/firecracker/src/api_server_adapter.rs:87-120]()

## Periodic Metrics Integration

The API server thread reports process start times, but periodic metrics flushing is handled within the `EventManager` loop by the `PeriodicMetrics` subscriber [[src/firecracker/src/metrics.rs:17-21]()]. It uses a `TimerFd` to trigger a flush every 60 seconds (by default) [[src/firecracker/src/metrics.rs:13-13](), [src/firecracker/src/metrics.rs:34-42]()].

If the `ApiServerAdapter` is in the "Pause" loop, these periodic metrics will not be written until the VM is resumed, as the `PeriodicMetrics::process` function will not be called by the blocked event loop [[src/firecracker/src/api_server_adapter.rs:108-108]()].

Sources: [src/firecracker/src/metrics.rs:12-86](), [src/firecracker/src/api_server_adapter.rs:106-117]()

## Key Code Entities Reference

| Entity | Purpose | File |
|--------|---------|------|
| `ApiServer` | Handles HTTP/JSON parsing and communication with VMM thread. | [src/firecracker/src/api_server/mod.rs:30-38]() |
| `ApiServerAdapter` | Bridges API thread to VMM EventManager. | [src/firecracker/src/api_server_adapter.rs:43-49]() |
| `HttpServer` | Micro-HTTP server implementation. | [src/firecracker/src/api_server/mod.rs:15-15]() |
| `RuntimeApiController` | Executes actions against the running `Vmm` instance. | [src/firecracker/src/api_server_adapter.rs:47-47]() |
| `VmmAction` | Enum defining the RPC interface between API and VMM. | [src/firecracker/src/api_server/mod.rs:23-23]() |
| `PeriodicMetrics` | Subscriber for periodic metrics flushing. | [src/firecracker/src/metrics.rs:17-21]() |

Sources: [src/firecracker/src/api_server/mod.rs:1-185](), [src/firecracker/src/api_server_adapter.rs:1-150](), [src/firecracker/src/metrics.rs:12-86]()

---

# Page: Event-Driven Runtime

# Event-Driven Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/firecracker/src/api_server_adapter.rs](src/firecracker/src/api_server_adapter.rs)
- [src/firecracker/src/main.rs](src/firecracker/src/main.rs)
- [src/firecracker/src/metrics.rs](src/firecracker/src/metrics.rs)
- [src/vmm/src/devices/mod.rs](src/vmm/src/devices/mod.rs)
- [src/vmm/src/devices/virtio/balloon/event_handler.rs](src/vmm/src/devices/virtio/balloon/event_handler.rs)
- [src/vmm/src/devices/virtio/block/virtio/event_handler.rs](src/vmm/src/devices/virtio/block/virtio/event_handler.rs)
- [src/vmm/src/devices/virtio/mem/event_handler.rs](src/vmm/src/devices/virtio/mem/event_handler.rs)
- [src/vmm/src/devices/virtio/net/event_handler.rs](src/vmm/src/devices/virtio/net/event_handler.rs)
- [src/vmm/src/devices/virtio/net/test_utils.rs](src/vmm/src/devices/virtio/net/test_utils.rs)
- [src/vmm/src/devices/virtio/pmem/event_handler.rs](src/vmm/src/devices/virtio/pmem/event_handler.rs)
- [src/vmm/src/devices/virtio/pmem/metrics.rs](src/vmm/src/devices/virtio/pmem/metrics.rs)
- [src/vmm/src/devices/virtio/rng/event_handler.rs](src/vmm/src/devices/virtio/rng/event_handler.rs)
- [src/vmm/src/devices/virtio/test_utils.rs](src/vmm/src/devices/virtio/test_utils.rs)
- [src/vmm/src/vmm_config/pmem.rs](src/vmm/src/vmm_config/pmem.rs)
- [tests/integration_tests/build/test_coverage.py](tests/integration_tests/build/test_coverage.py)

</details>



The Event-Driven Runtime is Firecracker's asynchronous I/O and event processing system that coordinates communication between the VMM, virtual devices, vCPUs, and external API requests. It provides a single-threaded, epoll-based event loop that multiplexes I/O operations and enables efficient, non-blocking device emulation.

## Purpose and Architecture

The event-driven runtime enables Firecracker to handle multiple concurrent operations within a single VMM thread without blocking. All device emulation, I/O processing, and coordination happens in this thread using an epoll-based event loop. This includes:
- Device I/O operations (network packets, block requests, entropy generation, pmem flushes).
- vCPU exit notifications via `vcpus_exit_evt`.
- API server requests over Unix domain sockets [src/firecracker/src/main.rs:159-163]().
- Periodic metrics flushing [src/firecracker/src/metrics.rs:12-13]().
- Rate limiter timer expirations for network, block, entropy, and pmem devices.

The VMM thread never blocks on I/O; all file descriptors are set to non-blocking mode and multiplexed through the `EventManager` [src/firecracker/src/api_server_adapter.rs:69-72]().

**Threading Model Overview**

| Thread | Purpose | Event Processing |
|--------|---------|------------------|
| VMM thread | Device emulation, event loop | Runs `EventManager::run()` [src/firecracker/src/api_server_adapter.rs:71-72]() |
| vCPU threads (N) | Execute guest code via `KVM_RUN` | Signal exits via `vcpus_exit_evt` |
| API server thread | HTTP API over Unix socket | Sends `ApiRequest` via channels [src/firecracker/src/api_server_adapter.rs:172-174]() |

Sources: [src/firecracker/src/main.rs:159-163](), [src/firecracker/src/api_server_adapter.rs:69-85](), [src/firecracker/src/metrics.rs:12-13]()

**EventManager Entity Space**

```mermaid
graph TB
    subgraph "Code Entity Space"
        EM["EventManager [src/firecracker/src/main.rs:43]"]
        ASA["ApiServerAdapter [src/firecracker/src/api_server_adapter.rs:43]"]
        PM["PeriodicMetrics [src/firecracker/src/metrics.rs:17]"]
        
        EM -->|manages| ASA
        EM -->|manages| PM
    end
    
    subgraph "Core Interface"
        MES["MutEventSubscriber trait [src/firecracker/src/api_server_adapter.rs:10]"]
    end
    
    subgraph "Implementors"
        NET["Net [src/vmm/src/devices/virtio/net/event_handler.rs:83]"]
        BALLOON["Balloon [src/vmm/src/devices/virtio/balloon/event_handler.rs:102]"]
        PMEM["Pmem [src/vmm/src/devices/virtio/pmem/event_handler.rs:61]"]
        ENTROPY["Entropy [src/vmm/src/devices/virtio/rng/event_handler.rs:62]"]
    end
    
    ASA -.->|implements| MES
    PM -.->|implements| MES
    NET -.->|implements| MES
    BALLOON -.->|implements| MES
    PMEM -.->|implements| MES
    ENTROPY -.->|implements| MES
```

Sources: [src/firecracker/src/main.rs:43-43](), [src/firecracker/src/api_server_adapter.rs:10-10](), [src/firecracker/src/api_server_adapter.rs:43-43](), [src/firecracker/src/metrics.rs:17-17](), [src/vmm/src/devices/virtio/net/event_handler.rs:83-83](), [src/vmm/src/devices/virtio/balloon/event_handler.rs:102-102](), [src/vmm/src/devices/virtio/pmem/event_handler.rs:61-61](), [src/vmm/src/devices/virtio/rng/event_handler.rs:62-62]()

## EventManager and MutEventSubscriber

The `EventManager` manages file descriptors using Linux's `epoll` mechanism. It relies on the `MutEventSubscriber` trait to define how components react to I/O readiness.

**Key Components**

| Component | Role | Location |
|-----------|------|----------|
| `MutEventSubscriber` | Trait defining `init()` and `process()` for subscribers | [src/firecracker/src/api_server_adapter.rs:10-10]() |
| `EventOps` | Interface to add/remove FDs from the epoll set | [src/firecracker/src/api_server_adapter.rs:10-10]() |
| `Events` | Wrapper for epoll events and associated data | [src/firecracker/src/api_server_adapter.rs:10-10]() |

The `process()` method is called when an event is triggered on a registered FD. For example, `ApiServerAdapter::process` handles notifications from the API thread by checking if the source matches `api_event_fd` [src/firecracker/src/api_server_adapter.rs:121-143]().

Sources: [src/firecracker/src/api_server_adapter.rs:10-10](), [src/firecracker/src/api_server_adapter.rs:121-143]()

## Event Handling Patterns

VirtIO devices and other components register with the `EventManager` during initialization or activation.

**VirtIO Device Event Logic (e.g., Net)**

1. **Initialization**: The device registers an `activate_evt` with the `EventManager` via the `init()` trait method [src/vmm/src/devices/virtio/net/event_handler.rs:130-140]().
2. **Activation**: Once the guest driver is ready, the device is activated. The `process()` method handles `PROCESS_ACTIVATE`, which consumes the activation event and then registers runtime events like VirtQueues and Rate Limiters [src/vmm/src/devices/virtio/net/event_handler.rs:68-80]().
3. **Runtime Processing**: The `EventManager` detects readiness on queue FDs and calls `process()`. The device then matches the event `data()` to internal constants like `PROCESS_VIRTQ_RX` or `PROCESS_TAP_RX` [src/vmm/src/devices/virtio/net/event_handler.rs:99-106]().

**Data Flow: API Request to VMM**

```mermaid
sequenceDiagram
    participant API as ApiServer (HTTP Thread)
    participant ASA as ApiServerAdapter (VMM Thread)
    participant EM as EventManager Loop
    participant RC as RuntimeApiController
    
    API->>ASA: Send ApiRequest via Channel
    API->>ASA: Signal api_event_fd [src/firecracker/src/api_server_adapter.rs:168]
    Note over EM: epoll_wait() returns
    EM->>ASA: process(Events, EventOps) [src/firecracker/src/api_server_adapter.rs:121]
    ASA->>ASA: handle_request()
    ASA->>RC: handle_request(VmmAction) [src/firecracker/src/api_server_adapter.rs:88]
    ASA->>API: Send ApiResponse via Channel
```

Sources: [src/firecracker/src/api_server_adapter.rs:43-120](), [src/vmm/src/devices/virtio/net/event_handler.rs:12-56]()

## Event Sources and File Descriptors

The `EventManager` monitors various file descriptor types. Each subscriber registers one or more FDs:

| Source | File Descriptor Type | Event Type | Purpose |
|--------|----------------|------------|---------|
| VirtIO Queues | `EventFd` | `EventSet::IN` | Guest-to-host notifications [src/vmm/src/devices/virtio/net/event_handler.rs:21-34]() |
| Rate Limiters | `TimerFd` | `EventSet::IN` | Token bucket replenishment [src/vmm/src/devices/virtio/net/event_handler.rs:35-48]() |
| Metrics Timer | `TimerFd` | `EventSet::IN` | Periodic metrics flushing [src/firecracker/src/metrics.rs:81-86]() |
| TAP Device | `File` (Network) | `EventSet::IN \| EDGE_TRIGGERED` | Host-to-guest traffic [src/vmm/src/devices/virtio/net/event_handler.rs:49-55]() |
| Pmem Queue | `EventFd` | `EventSet::IN` | Guest-to-host flush requests [src/vmm/src/devices/virtio/pmem/event_handler.rs:16-22]() |
| Entropy Queue | `EventFd` | `EventSet::IN` | Guest-to-host entropy requests [src/vmm/src/devices/virtio/rng/event_handler.rs:17-23]() |

Sources: [src/vmm/src/devices/virtio/net/event_handler.rs:20-56](), [src/firecracker/src/metrics.rs:81-86](), [src/vmm/src/devices/virtio/pmem/event_handler.rs:15-30](), [src/vmm/src/devices/virtio/rng/event_handler.rs:16-31]()

## Performance and Optimizations

Firecracker implements several optimizations to reduce event loop overhead:

- **Edge Triggering**: The TAP device uses `EventSet::EDGE_TRIGGERED` to minimize epoll wakeups [src/vmm/src/devices/virtio/net/event_handler.rs:52]().
- **Queue Draining**: When a device is not yet activated, it drains pending queue events to prevent the event loop from spinning on unhandled notifications [src/vmm/src/devices/virtio/net/event_handler.rs:118](), [src/vmm/src/devices/virtio/pmem/event_handler.rs:82]().
- **Periodic Metrics**: Metrics are written every 60,000ms by default to balance observability with I/O overhead [src/firecracker/src/metrics.rs:13]().

Sources: [src/vmm/src/devices/virtio/net/event_handler.rs:49-55](), [src/vmm/src/devices/virtio/net/event_handler.rs:118-118](), [src/firecracker/src/metrics.rs:13-13]()

## Metrics and Error Handling

Metrics are updated during event processing. If an event fails, devices report the failure via specialized functions.

| Component | Metric/Action | Source |
|-----------|---------------|--------|
| Net | `net_iface_metrics.event_fails.inc()` | [src/vmm/src/devices/mod.rs:28-34]() |
| Metrics | `METRICS.logger.missed_metrics_count.inc()` | [src/firecracker/src/metrics.rs:45-48]() |
| Balloon | `report_balloon_event_fail` | [src/vmm/src/devices/virtio/balloon/event_handler.rs:119-136]() |

Firecracker also uses a `PeriodicMetrics` subscriber to flush metrics to the configured sink every 60 seconds by default [src/firecracker/src/metrics.rs:12-18]().

Sources: [src/vmm/src/devices/mod.rs:28-34](), [src/firecracker/src/metrics.rs:12-18](), [src/vmm/src/devices/virtio/balloon/event_handler.rs:119-136]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hugepages.md](docs/hugepages.md)
- [src/vmm/src/devices/virtio/block/virtio/io/async_io.rs](src/vmm/src/devices/virtio/block/virtio/io/async_io.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/mod.rs](src/vmm/src/devices/virtio/block/virtio/io/mod.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/sync_io.rs](src/vmm/src/devices/virtio/block/virtio/io/sync_io.rs)
- [src/vmm/src/devices/virtio/block/virtio/request.rs](src/vmm/src/devices/virtio/block/virtio/request.rs)
- [src/vmm/src/devices/virtio/queue.rs](src/vmm/src/devices/virtio/queue.rs)
- [src/vmm/src/devices/virtio/vhost_user.rs](src/vmm/src/devices/virtio/vhost_user.rs)
- [src/vmm/src/test_utils/mod.rs](src/vmm/src/test_utils/mod.rs)
- [src/vmm/src/vmm_config/boot_source.rs](src/vmm/src/vmm_config/boot_source.rs)
- [src/vmm/src/vmm_config/machine_config.rs](src/vmm/src/vmm_config/machine_config.rs)
- [src/vmm/src/vstate/memory.rs](src/vmm/src/vstate/memory.rs)
- [tests/framework/utils_uffd.py](tests/framework/utils_uffd.py)
- [tests/integration_tests/functional/test_uffd.py](tests/integration_tests/functional/test_uffd.py)
- [tests/integration_tests/performance/test_huge_pages.py](tests/integration_tests/performance/test_huge_pages.py)

</details>



## Purpose and Scope

This page documents Firecracker's guest memory management system, including how guest physical memory is allocated, organized into regions, registered with KVM, and persisted during snapshot operations. It covers the memory data structures, allocation strategies (including standard, huge pages, and transparent huge pages), KVM slot management, dirty page tracking, and memory backends used for snapshot restoration.

---

## Guest Memory Architecture

Firecracker manages guest physical memory using the `vm-memory` crate's abstractions, wrapped in Firecracker-specific types. The core data structure is `GuestMemoryMmap`, a collection of memory regions that represent the guest's physical address space.

### Core Types

```mermaid
graph TB
    Vm["KvmVm<br/>(vstate/vm.rs)"]
    GuestMemoryMmap["GuestMemoryMmap<br/>(vstate/memory.rs)"]
    GuestRegionMmapExt["GuestRegionMmapExt<br/>(vstate/memory.rs)"]
    RawGuestRegionMmap["RawGuestRegionMmap<br/>(vstate/memory.rs)"]
    KvmSlot["kvm_userspace_memory_region<br/>(kvm_bindings)"]
    
    Vm -->|"guest_memory"| GuestMemoryMmap
    GuestMemoryMmap -->|"contains"| GuestRegionMmapExt
    GuestRegionMmapExt -->|"inner"| RawGuestRegionMmap
    GuestRegionMmapExt -->|"tracks"| KvmSlot
    
    Vm -->|"next_kvm_slot: AtomicU32"| SlotMgmt["KVM Slot Management"]
```

**Sources:** [src/vmm/src/vstate/memory.rs:38-38](), [src/vmm/src/vstate/memory.rs:110-113](), [src/vmm/src/vstate/vm.rs:51-64]()

### Memory Region Extension

Firecracker extends basic memory regions with additional metadata through `GuestRegionMmapExt`. This is necessary because Firecracker may split a single large memory region into multiple KVM slots (especially for hotpluggable memory).

| Field | Type | Purpose |
|-------|------|---------|
| `inner` | `MmapRegion<AS>` | The wrapped `vm-memory` region |
| `region_type` | `GuestRegionType` | Distinguishes DRAM from hotpluggable memory |
| `slot_from` | `u32` | The starting KVM slot number assigned to this region |
| `slot_size` | `usize` | Size of each slot (for hotpluggable regions) |
| `plugged` | `Mutex<BitVec>` | Tracks which slots are currently plugged into KVM |

**Sources:** [src/vmm/src/vstate/memory.rs:98-105]()

---

## Memory Region Types

Firecracker supports two types of memory regions defined in the `GuestRegionType` enum.

### DRAM Regions

DRAM regions represent the primary guest memory, specified by the `mem_size_mib` configuration parameter. These regions:
- Are allocated and registered during VM initialization.
- Use a single KVM memory slot per region (unless split).
- Support anonymous, file, or memfd-backed memory.
- Default size is 128 MiB.

**Sources:** [src/vmm/src/vstate/memory.rs:100-102](), [src/vmm/src/vmm_config/machine_config.rs:10-10](), [src/vmm/src/vmm_config/machine_config.rs:164-177]()

### Hotpluggable Regions

Hotpluggable regions support dynamic memory size changes via the `virtio-mem` device. These regions:
- Are divided into multiple fixed-size slots.
- Allow gradual plugging/unplugging at runtime via KVM slot management.
- Use a `BitVec` to track the "plugged" status of individual blocks.

**Sources:** [src/vmm/src/vstate/memory.rs:103-105]()

---

## Huge Pages Support

Firecracker supports backing guest memory with huge pages to reduce TLB pressure and improve performance.

### Huge Page Configuration

The `HugePageConfig` enum defines the available configurations.

| Variant | Mode | Page Size | Mechanism |
|---------|------|-----------|-----------|
| `None` | Default | 4 KiB | Standard host pages |
| `Transparent` | THP | ~2 MiB* | `madvise(MADV_HUGEPAGE)` |
| `Hugetlbfs2M` | 2M | 2 MiB | `libc::MAP_HUGETLB` |

\* THP size depends on architecture and kernel configuration.

**Sources:** [src/vmm/src/vmm_config/machine_config.rs:36-45](), [src/vmm/src/vmm_config/machine_config.rs:88-93]()

### Implementation Details

1.  **Alignment**: Guest memory is aligned to 2 MiB (`GUEST_MEMORY_ALIGNMENT`) to enable huge page optimizations. [src/vmm/src/vstate/memory.rs:42-42]()
2.  **Allocation**: The `RawGuestRegionMmap::allocate_protected` function handles the alignment by over-allocating and then trimming the head and tail via `munmap`. [src/vmm/src/vstate/memory.rs:131-161]()
3.  **Transparent Huge Pages (THP)**: When `huge_pages` is set to `Transparent`, Firecracker calls `madvise` with `MADV_HUGEPAGE` on the allocated guest memory. [src/vmm/src/vmm_config/machine_config.rs:75-80]()
4.  **Hugetlbfs**: When set to `2M`, Firecracker uses `MAP_HUGETLB | MAP_HUGE_2MB` flags during `mmap`. [src/vmm/src/vmm_config/machine_config.rs:66-71]()

**Sources:** [src/vmm/src/vstate/memory.rs:42-42](), [src/vmm/src/vstate/memory.rs:131-161](), [src/vmm/src/vmm_config/machine_config.rs:66-80]()

---

## Dirty Page Tracking

Dirty page tracking is critical for supporting differential snapshots.

### KVM Integration

When `track_dirty_pages` is enabled in `MachineConfig`, Firecracker sets the `KVM_MEM_LOG_DIRTY_PAGES` flag on memory regions registered with KVM.

**Sources:** [src/vmm/src/vstate/memory.rs:17-17](), [src/vmm/src/vmm_config/machine_config.rs:127-127]()

---

## Memory Snapshotting and Persistence

Firecracker persists microVM state as two separate objects: the guest memory file and the microVM state file.

### Snapshot Format

The guest memory file contains the microVM memory saved as a dump of all pages. The microVM state file uses the `bitcode` format for serialization.

**Sources:** [src/vmm/src/vmm_config/boot_source.rs:151-158]()

### Memory Backends for Restore

When restoring from a snapshot, Firecracker supports different backends:

1.  **File Backend**: Maps the memory snapshot file directly using `MAP_PRIVATE`.
2.  **UFFD (userfaultfd) Backend**: Enables lazy loading of memory pages. Firecracker connects to an external Unix Domain Socket (UDS) to coordinate page fault handling with a separate handler process (`UffdHandler`).
3.  **Validation**: Firecracker validates the socket connection; failure to connect results in a `Load snapshot error`.

**Sources:** [tests/integration_tests/functional/test_uffd.py:47-52](), [tests/framework/utils_uffd.py:17-30](), [tests/integration_tests/functional/test_uffd.py:74-78]()

---

## Implementation Diagram: Memory Component Interaction

```mermaid
graph TD
    subgraph "VMM Process Space"
        MC["MachineConfig<br/>(vmm_config/machine_config.rs)"]
        GMM["GuestMemoryMmap<br/>(vstate/memory.rs)"]
        GME["GuestRegionMmapExt<br/>(vstate/memory.rs)"]
        RG["RawGuestRegionMmap<br/>(vstate/memory.rs)"]
        VM["KvmVm<br/>(vstate/vm.rs)"]
    end

    subgraph "KVM Space"
        KMR["kvm_userspace_memory_region<br/>(kvm_bindings)"]
    end

    MC -->|"defines size & huge_pages"| GMM
    VM -->|"owns"| GMM
    GMM -->|"composed of"| GME
    GME -->|"inner"| RG
    RG -->|"mapped to"| KMR
    
    GME -->|"dirty tracking"| KMR
```

**Sources:** [src/vmm/src/vstate/memory.rs:38-38](), [src/vmm/src/vstate/memory.rs:98-113](), [src/vmm/src/vmm_config/machine_config.rs:106-135](), [src/vmm/src/vstate/vm.rs:51-64]()

## Memory Allocation and Registration Flow

```mermaid
sequenceDiagram
    participant API as API Server
    participant Builder as VmmBuilder
    participant Mem as vstate::memory
    participant KVM as KVM Kernel Module

    API->>Builder: Set MachineConfig (mem_size, huge_pages)
    Builder->>Mem: Allocate RawGuestRegionMmap
    Mem->>Mem: allocate_protected(requested_size, hugetlb_flags)
    Note over Mem: Handles 2MiB Alignment
    Mem->>Mem: madvise(MADV_HUGEPAGE) if Transparent
    Builder->>KVM: KVM_SET_USER_MEMORY_REGION (via VmFd)
    Note right of KVM: Maps Guest Phys -> Host Virt
```

**Sources:** [src/vmm/src/vstate/memory.rs:131-161](), [src/vmm/src/vmm_config/machine_config.rs:75-80](), [src/vmm/src/vstate/vm.rs:51-64]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/devices/virtio/balloon/device.rs](src/vmm/src/devices/virtio/balloon/device.rs)
- [src/vmm/src/devices/virtio/block/device.rs](src/vmm/src/devices/virtio/block/device.rs)
- [src/vmm/src/devices/virtio/block/vhost_user/device.rs](src/vmm/src/devices/virtio/block/vhost_user/device.rs)
- [src/vmm/src/devices/virtio/block/virtio/device.rs](src/vmm/src/devices/virtio/block/virtio/device.rs)
- [src/vmm/src/devices/virtio/device.rs](src/vmm/src/devices/virtio/device.rs)
- [src/vmm/src/devices/virtio/mem/device.rs](src/vmm/src/devices/virtio/mem/device.rs)
- [src/vmm/src/devices/virtio/mem/persist.rs](src/vmm/src/devices/virtio/mem/persist.rs)
- [src/vmm/src/devices/virtio/net/device.rs](src/vmm/src/devices/virtio/net/device.rs)
- [src/vmm/src/devices/virtio/pmem/device.rs](src/vmm/src/devices/virtio/pmem/device.rs)
- [src/vmm/src/devices/virtio/pmem/persist.rs](src/vmm/src/devices/virtio/pmem/persist.rs)
- [src/vmm/src/devices/virtio/rng/device.rs](src/vmm/src/devices/virtio/rng/device.rs)
- [src/vmm/src/devices/virtio/transport/mmio.rs](src/vmm/src/devices/virtio/transport/mmio.rs)
- [src/vmm/src/devices/virtio/vsock/device.rs](src/vmm/src/devices/virtio/vsock/device.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



This document provides an overview of the major functional components that comprise Firecracker's microVM implementation. It describes the central orchestration layer, device management infrastructure, resource configuration, and persistence mechanisms. This overview establishes the foundation for understanding the detailed subsystems documented in child pages.

For detailed information about specific subsystems:
- Virtual Machine Monitor internals and KVM interaction: see [Virtual Machine Monitor (VMM)](#4.1)
- Device lifecycle and attachment: see [Device Manager](#4.2)
- VirtIO device implementation: see [VirtIO Device Framework](#4.3)
- Snapshot creation and restoration: see [Snapshot System](#5)

## Component Architecture Overview

Firecracker's core is organized around several key components that work together to provide microVM functionality. The central orchestrator is the `Vmm` struct, which coordinates between the API layer, device management, and KVM virtualization.

**Diagram: Core Component Structure and Relationships**

```mermaid
graph TB
    subgraph APIControllers["API Controllers"]
        PrebootCtrl["PrebootApiController<br/>(rpc_interface.rs)"]
        RuntimeCtrl["RuntimeApiController<br/>(rpc_interface.rs)"]
    end
    
    subgraph ResourceConfig["Resource Configuration"]
        VmRes["VmResources<br/>(resources.rs:108-141)"]
        MachineConfig["machine_config:<br/>MachineConfig"]
        BootSource["boot_source:<br/>BootSource"]
        BlockBuilder["block:<br/>BlockBuilder"]
        NetBuilder["net_builder:<br/>NetBuilder"]
    end
    
    subgraph VMMCore["VMM Core"]
        Vmm["Vmm<br/>(lib.rs:296-314)"]
        InstanceInfo["instance_info:<br/>InstanceInfo"]
    end
    
    subgraph VMAbstraction["VM Abstraction"]
        Vm["Vm<br/>(vstate/vm.rs)"]
        KvmVm["KvmVm<br/>(vstate/vm.rs:138-175)"]
        GuestMem["guest_memory:<br/>GuestMemoryMmap"]
    end
    
    subgraph DeviceManagement["Device Management"]
        DevMgr["DeviceManager<br/>(device_manager/mod.rs:117-127)"]
        MMIODevMgr["mmio_devices:<br/>MMIOVirtioDevices"]
        PortIODevMgr["legacy_devices:<br/>PortIODeviceManager<br/>(x86_64)"]
        ACPIDevMgr["acpi_devices:<br/>ACPIDeviceManager"]
        PciMngr["pci_devices:<br/>PciDevices"]
    end
    
    subgraph VCPUManagement["vCPU Management"]
        VcpuHandles["vcpus_handles:<br/>Vec&lt;VcpuHandle&gt;"]
        Vcpu["Vcpu<br/>(vstate/vcpu.rs)"]
        VcpuThread["vCPU Threads"]
    end
    
    subgraph BuilderModule["Builder Module"]
        BuildFunc["build_microvm_for_boot()<br/>(builder.rs:143-366)"]
        BuildSnapshot["build_microvm_from_snapshot()<br/>(builder.rs:433-545)"]
    end
    
    PrebootCtrl --> VmRes
    RuntimeCtrl --> Vmm
    
    BuildFunc --> Vmm
    BuildSnapshot --> Vmm
    
    VmRes --> MachineConfig
    VmRes --> BootSource
    VmRes --> BlockBuilder
    VmRes --> NetBuilder
    
    Vmm --> InstanceInfo
    Vmm --> Vm
    Vmm --> DevMgr
    Vmm --> VcpuHandles
    
    Vm --> KvmVm
    KvmVm --> GuestMem
    
    DevMgr --> MMIODevMgr
    DevMgr --> ACPIDevMgr
    DevMgr --> PortIODevMgr
    DevMgr --> PciMngr
    
    VcpuHandles --> Vcpu
    Vcpu --> VcpuThread
```

**Sources:** [src/vmm/src/lib.rs:296-314](), [src/vmm/src/builder.rs:143-366](), [src/vmm/src/device_manager/mod.rs:117-127](), [src/vmm/src/resources.rs:108-141]()

## Central Orchestrator: Vmm

The `Vmm` struct is Firecracker's central orchestrator, managing the microVM lifecycle and coordinating between all subsystems.

### Vmm Structure

| Field | Type | Purpose |
|-------|------|---------|
| `instance_info` | `InstanceInfo` | VM state and metadata (ID, version, state) [src/vmm/src/lib.rs:298-298]() |
| `kvm` | `Kvm` | KVM context and capabilities [src/vmm/src/lib.rs:303-303]() |
| `vm` | `Vm` | VM abstraction (KVM-backed) [src/vmm/src/lib.rs:305-305]() |
| `vcpus_handles` | `Mutex<Vec<VcpuHandle>>` | Handles to vCPU threads [src/vmm/src/lib.rs:308-308]() |
| `vcpus_exit_evt` | `EventFd` | Signal for vCPU exit events [src/vmm/src/lib.rs:310-310]() |
| `device_manager` | `DeviceManager` | Manages all peripheral devices [src/vmm/src/lib.rs:312-312]() |

**Sources:** [src/vmm/src/lib.rs:296-314](), [src/vmm/src/vstate/vm.rs:138-175]()

### Key Vmm Operations

The `Vmm` struct provides methods for runtime control and state management. For details, see [Virtual Machine Monitor (VMM)](#4.1).

```mermaid
graph LR
    subgraph LifecycleControl["Lifecycle Control"]
        ResumeVm["resume_vm()"]
        PauseVm["pause_vm()"]
        Stop["stop()"]
    end
    
    subgraph StateManagement["State Management"]
        SaveState["save_state()"]
        SaveVcpuStates["save_vcpu_states()"]
        DumpCpuConfig["dump_cpu_config()"]
    end
    
    subgraph DeviceOperations["Device Operations"]
        UpdateBlock["update_block_device_path()"]
        UpdateNetRL["update_net_rate_limiters()"]
    end
    
    subgraph VCPUCommunication["vCPU Communication"]
        StartVcpus["start_vcpus()"]
        SendEvent["VcpuHandle::send_event()"]
    end
    
    ResumeVm --> SendEvent
    PauseVm --> SendEvent
    
    SaveState --> SaveVcpuStates
    SaveVcpuStates --> SendEvent
```

**Sources:** [src/vmm/src/lib.rs:378-422](), [src/vmm/src/lib.rs:436-490](), [src/vmm/src/lib.rs:520-645]()

## VM Resource Configuration: VmResources

The `VmResources` struct holds all device configurations and settings that define a microVM's characteristics before and during execution.

### Builder Pattern for Devices

Each device type uses a builder pattern to accumulate configuration before VM creation. For details, see [VirtIO Device Framework](#4.3).

| Builder | Type | Purpose |
|---------|------|---------|
| `block` | `BlockBuilder` | Block device configurations [src/vmm/src/resources.rs:114-114]() |
| `net_builder` | `NetBuilder` | Network interface configurations [src/vmm/src/resources.rs:120-120]() |
| `balloon` | `BalloonBuilder` | Memory balloon device [src/vmm/src/resources.rs:118-118]() |
| `vsock` | `VsockBuilder` | Vsock device for host communication [src/vmm/src/resources.rs:116-116]() |
| `entropy` | `EntropyDeviceBuilder` | RNG device [src/vmm/src/resources.rs:122-122]() |
| `pmem` | `PmemBuilder` | Persistent memory devices [src/vmm/src/resources.rs:124-124]() |

**Sources:** [src/vmm/src/resources.rs:108-141](), [src/vmm/src/vmm_config/drive.rs:87-94]()

## Builder Module: VM Construction

The `builder` module contains functions that construct a `Vmm` from `VmResources` configuration. It orchestrates the creation of KVM structures, device attachment, and vCPU initialization.

### Build Flow: Boot Path

```mermaid
graph TD
    Start["build_microvm_for_boot()<br/>(builder.rs:143)"]
    AllocMem["allocate_guest_memory()"]
    CreateKvm["Kvm::new()"]
    CreateVm["KvmVm::new()"]
    CreateVcpus["vm.create_vcpus()"]
    RegMemory["vm.register_dram_memory_regions()"]
    
    CreateDevMgr["DeviceManager::new()"]
    LoadKernel["load_kernel()"]
    
    AttachDevices["attach_devices()"]
    ConfigureSystem["configure_system_for_boot()"]
    
    CreateVmm["Vmm { ... }"]
    
    Start --> AllocMem
    AllocMem --> CreateKvm
    CreateKvm --> CreateVm
    CreateVm --> CreateVcpus
    CreateVcpus --> RegMemory
    
    RegMemory --> CreateDevMgr
    CreateDevMgr --> LoadKernel
    
    LoadKernel --> AttachDevices
    AttachDevices --> ConfigureSystem
    ConfigureSystem --> CreateVmm
```

**Sources:** [src/vmm/src/builder.rs:143-366](), [src/vmm/src/vstate/vm.rs:138-175]()

### Build Flow: Snapshot Restore Path

For details on the restoration process, see [Snapshot Restoration](#5.2).

```mermaid
graph TD
    LoadSnapshot["restore_from_snapshot()<br/>(persist.rs:344)"]
    BuildFromSnapshot["build_microvm_from_snapshot()<br/>(builder.rs:433)"]
    CreateKvm2["Kvm::new()"]
    CreateVm2["KvmVm::new()"]
    CreateVcpus2["vm.create_vcpus()"]
    RestoreMem["vm.restore_memory_regions()"]
    
    RestoreVcpuState["vcpu.restore_state()"]
    RestoreVmState["vm.restore_state()"]
    RestoreDevices["DeviceManager::restore()"]
    
    CreateVmm2["Vmm { ... }"]
    
    LoadSnapshot --> BuildFromSnapshot
    BuildFromSnapshot --> CreateKvm2
    CreateKvm2 --> CreateVm2
    CreateVm2 --> CreateVcpus2
    CreateVcpus2 --> RestoreMem
    
    RestoreMem --> RestoreVcpuState
    RestoreVcpuState --> RestoreVmState
    RestoreVmState --> RestoreDevices
    
    RestoreDevices --> CreateVmm2
```

**Sources:** [src/vmm/src/persist.rs:344-432](), [src/vmm/src/builder.rs:433-545]()

## Device Management

The `DeviceManager` struct coordinates the lifecycle of all peripheral devices across multiple transport mechanisms (MMIO, PIO, PCI, ACPI). For details, see [Device Manager](#4.2).

### DeviceManager Structure

```mermaid
graph TB
    DeviceManager["DeviceManager<br/>(device_manager/mod.rs:120-130)"]
    
    DeviceManager --> MMIODevMgr["mmio_platform_devices:<br/>MMIOPlatformDevices<br/>(mmio.rs)"]
    DeviceManager --> PortIODevMgr["legacy_devices:<br/>PortIODeviceManager<br/>(x86_64 only)<br/>(legacy.rs:30-35)"]
    DeviceManager --> ACPIDevMgr["acpi_devices:<br/>ACPIDeviceManager<br/>(acpi.rs)"]
    DeviceManager --> VirtioDevices["virtio_devices:<br/>VirtioDevices"]
    
    VirtioDevices --> MMIOVirtio["mmio_devices:<br/>MMIOVirtioDevices<br/>(mmio.rs:124-136)"]
    
    PortIODevMgr --> Serial["stdio_serial:<br/>Arc&lt;Mutex&lt;SerialDevice&gt;&gt;"]
    PortIODevMgr --> I8042["i8042:<br/>Arc&lt;Mutex&lt;I8042Device&gt;&gt;"]
    
    ACPIDevMgr --> VMGenID["vmgenid: VmGenId"]
    ACPIDevMgr --> VMClock["vmclock: VmClock"]
```

**Sources:** [src/vmm/src/device_manager/mod.rs:120-130](), [src/vmm/src/device_manager/mmio.rs:124-136](), [src/vmm/src/device_manager/legacy.rs:30-35]()

## API Controllers

Firecracker provides API controllers for different lifecycle phases. For details, see [API Server and RPC Interface](#3.4).

### API Request Handling

API requests are encapsulated in the `VmmAction` enum [src/vmm/src/rpc_interface.rs:53-145]().

- **Pre-boot Actions**: Actions like `ConfigureBootSource`, `InsertBlockDevice`, and `StartMicroVm` [src/vmm/src/rpc_interface.rs:56-131]().
- **Runtime Actions**: Actions like `Pause`, `Resume`, and `CreateSnapshot` [src/vmm/src/rpc_interface.rs:67-108]().

**Sources:** [src/vmm/src/rpc_interface.rs:53-145]()

## Persistence: Snapshot and Restore

The persistence subsystem enables saving and restoring microVM state through the `Persist` trait and related structures. For details, see [Snapshot System](#5).

### MicrovmState Structure

```mermaid
graph TB
    MicrovmState["MicrovmState<br/>(persist.rs:91-102)"]
    
    MicrovmState --> VmInfo["vm_info: VmInfo<br/>(persist.rs:51-62)"]
    MicrovmState --> KvmState["kvm_state: KvmState"]
    MicrovmState --> VmState["vm_state: VmState"]
    MicrovmState --> VcpuStates["vcpu_states:<br/>Vec&lt;VcpuState&gt;"]
    MicrovmState --> DeviceStates["device_states: DevicesState"]
```

**Sources:** [src/vmm/src/persist.rs:51-102](), [src/vmm/src/device_manager/persist.rs:115-132]()

### Persist Trait

The `Persist` trait defines how components save and restore their state [src/vmm/src/persist.rs:189-193]().

Key implementations:
- `Vmm::save_state()` orchestrates saving all components [src/vmm/src/lib.rs:436-490]().
- `ACPIDeviceManager` implements `Persist` for ACPI devices [src/vmm/src/device_manager/persist.rs:189-193]().

## VM and KVM Abstraction Layer

The `Vm` enum and `KvmVm` struct wrap KVM file descriptors and provide architecture-specific VM operations.

```mermaid
graph TB
    Vm["Vm enum<br/>(vstate/vm.rs:116-120)"]
    KvmVm["KvmVm<br/>(vstate/vm.rs:138-175)"]
    
    Vm --> KvmVm
    KvmVm --> Kvm["kvm: Kvm"]
    KvmVm --> GuestMem["guest_memory: GuestMemoryMmap"]
```

**Sources:** [src/vmm/src/vstate/vm.rs:116-175]()

## vCPU Management

Each vCPU runs in its own thread, managed through `VcpuHandle` structures. The VMM communicates with vCPUs via `VcpuEvent` messages sent through channels.

**Sources:** [src/vmm/src/lib.rs:308-308](), [src/vmm/src/vstate/vcpu.rs:167-168]()

---

# Page: Virtual Machine Monitor (VMM)

# Virtual Machine Monitor (VMM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/arch/aarch64/vm.rs](src/vmm/src/arch/aarch64/vm.rs)
- [src/vmm/src/arch/x86_64/vm.rs](src/vmm/src/arch/x86_64/vm.rs)
- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/acpi.rs](src/vmm/src/device_manager/acpi.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/devices/acpi/vmclock.rs](src/vmm/src/devices/acpi/vmclock.rs)
- [src/vmm/src/devices/acpi/vmgenid.rs](src/vmm/src/devices/acpi/vmgenid.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/src/vstate/resources.rs](src/vmm/src/vstate/resources.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)
- [tests/integration_tests/functional/test_max_devices.py](tests/integration_tests/functional/test_max_devices.py)

</details>



The VMM (Virtual Machine Monitor) is the core component of Firecracker that orchestrates the creation, configuration, and execution of microVMs. It manages the VM lifecycle, coordinates vCPU threads, handles device emulation, and provides state management including snapshot/restore capabilities. This page focuses on the `Vmm` struct itself and its control interfaces.

## Core VMM Structure

The `Vmm` struct represents a single running microVM instance. Each Firecracker process manages exactly one `Vmm`, implementing a one-process-per-microVM model.

Title: VMM Struct Architecture
```mermaid
graph TB
    subgraph "Vmm Struct"
        InstanceInfo["instance_info: InstanceInfo<br/>State: Running/Paused<br/>VMM version, ID"]
        ShutdownCode["shutdown_exit_code: Option&lt;FcExitCode&gt;<br/>Exit status"]
        Kvm["kvm: Kvm<br/>KVM context"]
        Vm["vm: Vm<br/>Guest VM (memory, IRQs, buses)"]
        Uffd["uffd: Option&lt;Uffd&gt;<br/>Userfaultfd for lazy loading"]
        VcpuHandles["vcpus_handles: Vec&lt;VcpuHandle&gt;<br/>Handles to vCPU threads"]
        VcpusExitEvt["vcpus_exit_evt: EventFd<br/>Signals VMM teardown"]
        DevMgr["device_manager: DeviceManager<br/>MMIO/PCI device registry"]
    end
    
    Vmm["Vmm"] --> InstanceInfo
    Vmm --> ShutdownCode
    Vmm --> Kvm
    Vmm --> Vm
    Vmm --> Uffd
    Vmm --> VcpuHandles
    Vmm --> VcpusExitEvt
    Vmm --> DevMgr
    
    VcpuHandles -.->|"send_event()<br/>VcpuEvent"| VcpuThreads["vCPU Threads"]
    VcpuThreads -.->|"write()"| VcpusExitEvt
    VcpusExitEvt -.->|"triggers"| Shutdown["stop()"]
    
    Vm --> GuestMem["guest_memory: GuestMemoryMmap"]
    Vm --> MmioBus["mmio_bus: Arc&lt;Bus&gt;"]
    Vm --> Resources["resource_allocator: ResourceAllocator"]
```
Sources: [src/vmm/src/lib.rs:294-314]()

The `Vmm` struct maintains:

| Field | Type | Purpose |
|-------|------|---------|
| `instance_info` | `InstanceInfo` | VM state (Running/Paused), version, ID [src/vmm/src/lib.rs:296]() |
| `shutdown_exit_code` | `Option<FcExitCode>` | Exit code when VM terminates [src/vmm/src/lib.rs:298]() |
| `kvm` | `Kvm` | KVM context with capability information [src/vmm/src/lib.rs:300]() |
| `vm` | `Vm` | Guest VM containing memory, buses, IRQs [src/vmm/src/lib.rs:302]() |
| `uffd` | `Option<Uffd>` | Userfaultfd for snapshot restore [src/vmm/src/lib.rs:304]() |
| `vcpus_handles` | `Vec<VcpuHandle>` | Communication channels to vCPU threads [src/vmm/src/lib.rs:306]() |
| `vcpus_exit_evt` | `EventFd` | Written by vCPUs to signal exit [src/vmm/src/lib.rs:308]() |
| `device_manager` | `DeviceManager` | Registry of MMIO/PCI devices [src/vmm/src/lib.rs:310]() |

Sources: [src/vmm/src/lib.rs:294-314]()

## VMM Lifecycle and Builder Pattern

The VMM is constructed through a builder pattern that separates configuration from execution. Two primary paths exist: building a new microVM from configuration, or restoring from a snapshot.

### Building a New MicroVM

Title: build_microvm_for_boot Flow
```mermaid
graph TB
    Start["VmResources<br/>(boot, devices, machine config)"] --> BuildMicrovm["build_microvm_for_boot()"]
    
    BuildMicrovm --> CreateKvm["Kvm::new()<br/>Create KVM context"]
    CreateKvm --> CreateVm["KvmVm::new()<br/>Create VM FD"]
    CreateVm --> CreateVcpus["vm.create_vcpus()<br/>Create vCPU FDs"]
    CreateVcpus --> AllocMemory["allocate_guest_memory()<br/>DRAM regions"]
    
    AllocMemory --> AllocVirtioMem["allocate_virtio_mem_address()<br/>(if memory_hotplug)"]
    AllocVirtioMem --> RegisterMem["vm.register_dram_memory_regions()"]
    
    RegisterMem --> CreateDevMgr["DeviceManager::new()"]
    CreateDevMgr --> LoadKernel["load_kernel()<br/>Get entry_point"]
    LoadKernel --> LoadInitrd["InitrdConfig::from_config()"]
    
    LoadInitrd --> AttachDevices["Attach devices:<br/>- boot_timer<br/>- balloon<br/>- block devices<br/>- net devices<br/>- vsock<br/>- entropy<br/>- virtio-mem"]
    
    AttachDevices --> ConfigureSystem["configure_system_for_boot()<br/>- Setup vCPU regs<br/>- Write cmdline<br/>- Setup FDT/ACPI"]
    
    ConfigureSystem --> ConstructVmm["Construct Vmm struct"]
    ConstructVmm --> StartVcpus["vm.start_vcpus()<br/>Spawn vCPU threads"]
    StartVcpus --> ApplySeccomp["Apply seccomp filters"]
    ApplySeccomp --> Subscribe["event_manager.add_subscriber()"]
    Subscribe --> ReturnVmm["Return Arc&lt;Mutex&lt;Vmm&gt;&gt;<br/>(in Paused state)"]
```
Sources: [src/vmm/src/builder.rs:145-366]()

The `build_microvm_for_boot()` function performs these steps:

1. **Validate Configuration** - Ensures kernel config is present [src/vmm/src/builder.rs:154-158]().
2. **Allocate Guest Memory** - Creates memory regions from `mem_size_mib` [src/vmm/src/builder.rs:160-162]().
3. **Initialize KVM** - Creates KVM context with CPU template capabilities [src/vmm/src/builder.rs:168-173]().
4. **Create VM and vCPUs** - Establishes VM FD and vCPU FDs [src/vmm/src/builder.rs:176-177]().
5. **Register Memory** - Maps guest memory into KVM [src/vmm/src/builder.rs:178]().
6. **Allocate Hotplug Memory** - If configured, reserves virtio-mem region [src/vmm/src/builder.rs:182-194]().
7. **Initialize Device Manager** - Creates MMIO device registry [src/vmm/src/builder.rs:196-201]().
8. **Load Kernel** - Reads kernel binary and gets entry point [src/vmm/src/builder.rs:205]().
9. **Attach Devices** - Sequentially attaches all configured devices [src/vmm/src/builder.rs:217-283]().
10. **Configure Boot** - Sets up vCPU registers, cmdline, device tree [src/vmm/src/builder.rs:303-313]().
11. **Construct VMM** - Creates `Vmm` struct with all components [src/vmm/src/builder.rs:315-325]().
12. **Start vCPU Threads** - Spawns vCPU threads in paused state [src/vmm/src/builder.rs:336-345]().
13. **Apply Seccomp** - Installs syscall filters for VMM thread [src/vmm/src/builder.rs:359-364]().

Sources: [src/vmm/src/builder.rs:145-366]()

### Restoring from Snapshot

Title: build_microvm_from_snapshot Flow
```mermaid
graph TB
    Snapshot["snapshot_path<br/>mem_file_path"] --> LoadState["snapshot_state_from_file()<br/>Deserialize MicrovmState"]
    
    LoadState --> Validate["snapshot_state_sanity_check()<br/>- Verify memory regions<br/>- Check CPU vendor"]
    
    Validate --> CreateKvm["Kvm::new()<br/>(from saved kvm_capabilities)"]
    CreateKvm --> CreateVm["KvmVm::new()"]
    CreateVm --> CreateVcpus["vm.create_vcpus()<br/>(from saved vcpu_count)"]
    
    CreateVcpus --> RestoreMem["guest_memory_from_file() or<br/>guest_memory_from_uffd()"]
    
    RestoreMem --> RestoreMemRegions["vm.register_memory_regions()"]
    RestoreMemRegions --> ScaleTSC["Scale TSC (x86_64)<br/>if snapshot tsc_khz differs"]
    
    ScaleTSC --> RestoreVcpuState["Restore vCPU state:<br/>- KVM registers<br/>- MP state"]
    
    RestoreVcpuState --> RestoreVmState["vm.restore_state()<br/>- VGIC/IOAPIC<br/>- Clock state"]
    
    RestoreVmState --> RestoreDevices["DeviceManager::restore()<br/>- Virtio devices<br/>- MMIO/PCI transport<br/>- ACPI devices"]
    
    RestoreDevices --> ConstructVmm["Construct Vmm struct<br/>(with uffd if used)"]
    ConstructVmm --> StartVcpus["vm.start_vcpus()"]
    StartVcpus --> ApplySeccomp["Apply seccomp filters"]
    ApplySeccomp --> ReturnVmm["Return Arc&lt;Mutex&lt;Vmm&gt;&gt;<br/>(in Paused state)"]
```
Sources: [src/vmm/src/builder.rs:435-546](), [src/vmm/src/persist.rs:345-432]()

The `build_microvm_from_snapshot()` function restores a microVM:

1. **Load Snapshot State** - Deserializes `MicrovmState` from file [src/vmm/src/persist.rs:352]().
2. **Sanity Checks** - Validates memory regions and CPU compatibility [src/vmm/src/persist.rs:395]().
3. **Create KVM/VM** - Uses saved KVM capabilities [src/vmm/src/builder.rs:447-451]().
4. **Load Memory** - Either maps file or uses userfaultfd [src/vmm/src/persist.rs:400-421]().
5. **Restore vCPU State** - Sets registers, TSC frequency [src/vmm/src/builder.rs:460-480]().
6. **Restore VM State** - Restores interrupt controllers, clocks [src/vmm/src/builder.rs:485-491]().
7. **Restore Devices** - Reconstructs device states and transport layers [src/vmm/src/builder.rs:498-512]().
8. **Start vCPU Threads** - Spawns threads with restored state [src/vmm/src/builder.rs:526-532]().

Sources: [src/vmm/src/builder.rs:435-546](), [src/vmm/src/persist.rs:345-432]()

## VMM Control Methods

The `Vmm` struct exposes methods for controlling the microVM lifecycle and querying state.

### State Transition Methods

Title: VMM State Transitions
```mermaid
stateDiagram-v2
    [*] --> Paused: build_microvm_for_boot()
    Paused --> Running: resume_vm()
    Running --> Paused: pause_vm()
    Running --> [*]: stop()
    Paused --> [*]: stop()
    
    note right of Paused
        vcpus_handles.send_event(VcpuEvent::Pause)
        Wait for VcpuResponse::Paused
        instance_info.state = VmState::Paused
    end note
    
    note right of Running
        device_manager.kick_virtio_devices()
        vcpus_handles.send_event(VcpuEvent::Resume)
        Wait for VcpuResponse::Resumed
        instance_info.state = VmState::Running
    end note
```
Sources: [src/vmm/src/lib.rs:378-422]()

| Method | Purpose | State Requirement |
|--------|---------|-------------------|
| `resume_vm()` | Transitions vCPUs from Paused to Running | Paused [src/vmm/src/lib.rs:378]() |
| `pause_vm()` | Transitions vCPUs from Running to Paused | Running [src/vmm/src/lib.rs:403]() |
| `stop()` | Sets shutdown exit code and breaks event loop | Any [src/vmm/src/lib.rs:425]() |
| `save_state()` | Captures microVM state for snapshot | Paused [src/vmm/src/lib.rs:436]() |

Sources: [src/vmm/src/lib.rs:378-467]()

#### resume_vm() Implementation

```rust
pub fn resume_vm(&mut self) -> Result<(), VmmError>
```

1. Kicks all virtio devices to process pending queue notifications [src/vmm/src/lib.rs:380]().
2. Sends `VcpuEvent::Resume` to all vCPU threads [src/vmm/src/lib.rs:383-386]().
3. Waits for `VcpuResponse::Resumed` from each thread (30s timeout) [src/vmm/src/lib.rs:389-396]().
4. Updates `instance_info.state` to `VmState::Running` [src/vmm/src/lib.rs:398]().

Sources: [src/vmm/src/lib.rs:379-400]()

#### pause_vm() Implementation

```rust
pub fn pause_vm(&mut self) -> Result<(), VmmError>
```

1. Sends `VcpuEvent::Pause` to all vCPU threads [src/vmm/src/lib.rs:405-408]().
2. Waits for `VcpuResponse::Paused` from each thread (30s timeout) [src/vmm/src/lib.rs:411-418]().
3. Updates `instance_info.state` to `VmState::Paused` [src/vmm/src/lib.rs:420]().

Sources: [src/vmm/src/lib.rs:403-422]()

### Device Update Methods

The VMM provides methods for runtime device configuration updates:

| Method | Purpose | Device Type |
|--------|---------|-------------|
| `update_block_device_path()` | Changes backing file for block device | Block [src/vmm/src/lib.rs:525]() |
| `update_block_rate_limiter()` | Modifies I/O rate limits | Block [src/vmm/src/lib.rs:545]() |
| `update_net_rate_limiters()` | Modifies RX/TX rate limits | Net [src/vmm/src/lib.rs:563]() |
| `update_balloon_config()` | Changes balloon target size | Balloon [src/vmm/src/lib.rs:582]() |
| `update_balloon_stats_config()` | Changes stats polling interval | Balloon [src/vmm/src/lib.rs:596]() |
| `update_memory_hotplug_size()` | Changes requested memory size | VirtioMem [src/vmm/src/lib.rs:622]() |

Sources: [src/vmm/src/lib.rs:525-628]()

## Event-Driven Architecture

The VMM implements `MutEventSubscriber` to participate in the event-driven runtime. It monitors the `vcpus_exit_evt` EventFd for vCPU termination signals.

Title: VMM Event Processing
```mermaid
graph TB
    EventManager["EventManager<br/>(epoll loop)"] -->|"add_subscriber(vmm)"| VmmSubscriber["Vmm as MutEventSubscriber"]
    
    VmmSubscriber -->|"init()"| Register["ops.add(Events::new(<br/>&vcpus_exit_evt, EventSet::IN))"]
    
    subgraph "vCPU Threads"
        Vcpu1["vCPU Thread 0"]
        Vcpu2["vCPU Thread 1"]
        VcpuN["vCPU Thread N"]
    end
    
    Vcpu1 -.->|"write() on exit"| ExitEvt["vcpus_exit_evt: EventFd"]
    Vcpu2 -.->|"write() on exit"| ExitEvt
    VcpuN -.->|"write() on exit"| ExitEvt
    
    ExitEvt -->|"EPOLLIN"| EventManager
    EventManager -->|"process()"| VmmProcess["Vmm::process()"]
    
    VmmProcess --> ReadEvt["vcpus_exit_evt.read()"]
    ReadEvt --> QueryVcpus["Query each vcpu_handle<br/>for exit status"]
    QueryVcpus --> CheckResp["Check VcpuResponse::Exited(code)"]
    CheckResp --> Stop["stop(exit_code)"]
    Stop --> SetShutdown["shutdown_exit_code = Some(code)"]
```
Sources: [src/vmm/src/lib.rs:721-762]()

### Event Processing

The `process()` method is called when `vcpus_exit_evt` becomes readable:

1. Read the eventfd to acknowledge the event [src/vmm/src/lib.rs:729]().
2. Iterate through all `vcpus_handles` [src/vmm/src/lib.rs:733]().
3. Drain pending responses from each vCPU's channel [src/vmm/src/lib.rs:736]().
4. Look for `VcpuResponse::Exited(status)` [src/vmm/src/lib.rs:737]().
5. Prioritize error exit codes over `FcExitCode::Ok` [src/vmm/src/lib.rs:740-743]().
6. Call `stop(exit_code)` to signal shutdown [src/vmm/src/lib.rs:751]().

Sources: [src/vmm/src/lib.rs:723-755]()

## Snapshot and Restore

The VMM supports snapshotting (saving state) and restoring (loading state) for migration and fast boot scenarios.

### Snapshot Creation

Title: create_snapshot Logic
```mermaid
graph TB
    API["VmmAction::CreateSnapshot"] --> CheckPaused["Verify VM is Paused"]
    CheckPaused --> SaveDevices["vmm.save_state()<br/>- device_manager.save()"]
    
    SaveDevices --> SaveVcpus["save_vcpu_states()<br/>Send VcpuEvent::SaveState"]
    SaveVcpus --> WaitVcpu["Wait for VcpuResponse::SavedState"]
    WaitVcpu --> SaveKvm["kvm.save_state()<br/>kvm_capabilities"]
    
    SaveKvm --> SaveVm["vm.save_state()<br/>- Memory regions<br/>- IRQ chip state<br/>- Clock state"]
    
    SaveVm --> ConstructState["Construct MicrovmState:<br/>- vm_info<br/>- kvm_state<br/>- vm_state<br/>- vcpu_states<br/>- device_states"]
    
    ConstructState --> SerializeSnap["snapshot_state_to_file()<br/>Serialize to snapshot file"]
    SerializeSnap --> SnapshotMemory["vm.snapshot_memory_to_file()<br/>Full or Diff snapshot"]
    
    SnapshotMemory --> MarkQueues["device_manager.mark_virtio_queue_memory_dirty()"]
```
Sources: [src/vmm/src/lib.rs:436-467](), [src/vmm/src/persist.rs:166-187]()

The `save_state()` method constructs a `MicrovmState`:

```rust
pub struct MicrovmState {
    pub vm_info: VmInfo,          // Machine config, boot source
    pub kvm_state: KvmState,       // KVM capabilities
    pub vm_state: VmState,         // VM FD state (IRQs, clocks, memory)
    pub vcpu_states: Vec<VcpuState>, // vCPU registers, MP state
    pub device_states: DevicesState, // All device states
}
```
Sources: [src/vmm/src/persist.rs:88-99]()

Order of operations is critical:
1. Device states saved **before** KVM state to capture any interrupts devices may send [src/vmm/src/lib.rs:439-442]().
2. vCPU states captured with `VcpuEvent::SaveState` to ensure consistency [src/vmm/src/lib.rs:469-495]().
3. Virtio queues marked dirty after memory snapshot to account for queue updates [src/vmm/src/persist.rs:183-184]().

Sources: [src/vmm/src/lib.rs:436-467](), [src/vmm/src/persist.rs:166-187]()

## API Controllers

The VMM is controlled through two API controller types that enforce lifecycle constraints.

### PrebootApiController

Accumulates configuration in `VmResources` until `StartMicroVm` action triggers VMM construction.

**Allowed Actions:**
- `ConfigureBootSource` - Set kernel, cmdline, initrd [src/vmm/src/rpc_interface.rs:56]()
- `ConfigureLogger` - Initialize logging [src/vmm/src/rpc_interface.rs:59]()
- `ConfigureMetrics` - Setup metrics [src/vmm/src/rpc_interface.rs:62]()
- `InsertBlockDevice` - Add block devices [src/vmm/src/rpc_interface.rs:86]()
- `InsertNetworkDevice` - Add network devices [src/vmm/src/rpc_interface.rs:94]()
- `SetBalloonDevice` - Configure balloon [src/vmm/src/rpc_interface.rs:112]()
- `SetVsockDevice` - Configure vsock [src/vmm/src/rpc_interface.rs:118]()
- `SetEntropyDevice` - Configure RNG [src/vmm/src/rpc_interface.rs:121]()
- `SetMemoryHotplugDevice` - Configure virtio-mem [src/vmm/src/rpc_interface.rs:126]()
- `LoadSnapshot` - Restore from snapshot (alternative to StartMicroVm) [src/vmm/src/rpc_interface.rs:98]()
- `StartMicroVm` - Build and boot the microVM [src/vmm/src/rpc_interface.rs:131]()

Sources: [src/vmm/src/rpc_interface.rs:53-151]()

### RuntimeApiController

Handles post-boot runtime operations. The VMM must already be built and running or paused.

**Allowed Actions:**
- `Pause` - Pause all vCPUs [src/vmm/src/rpc_interface.rs:102]()
- `Resume` - Resume all vCPUs [src/vmm/src/rpc_interface.rs:108]()
- `CreateSnapshot` - Save state (requires Paused state) [src/vmm/src/rpc_interface.rs:67]()
- `UpdateBalloon` - Change balloon target size [src/vmm/src/rpc_interface.rs:137]()
- `UpdateBalloonStatistics` - Change stats polling interval [src/vmm/src/rpc_interface.rs:139]()
- `UpdateMemoryHotplugSize` - Request memory size change [src/vmm/src/rpc_interface.rs:129]()
- `GetBalloonConfig` - Query balloon configuration [src/vmm/src/rpc_interface.rs:69]()
- `GetBalloonStats` - Query balloon statistics [src/vmm/src/rpc_interface.rs:71]()
- `GetMemoryHotplugStatus` - Query virtio-mem status [src/vmm/src/rpc_interface.rs:123]()
- `FlushMetrics` - Force metrics write [src/vmm/src/rpc_interface.rs:83]()

Sources: [src/vmm/src/rpc_interface.rs:53-151]()

## Thread Communication

The VMM communicates with vCPU threads through message passing channels.

Title: VMM-vCPU Thread Communication
```mermaid
graph LR
    subgraph "VMM Thread"
        Vmm["Vmm struct"]
        VcpuHandles["vcpus_handles: Vec&lt;VcpuHandle&gt;"]
    end
    
    subgraph "vCPU Thread 0"
        Vcpu0["Vcpu::run()"]
        EventRecv0["event_receiver:<br/>Receiver&lt;VcpuEvent&gt;"]
        RespSend0["response_sender:<br/>Sender&lt;VcpuResponse&gt;"]
    end
    
    subgraph "vCPU Thread 1"
        Vcpu1["Vcpu::run()"]
        EventRecv1["event_receiver:<br/>Receiver&lt;VcpuEvent&gt;"]
        RespSend1["response_sender:<br/>Sender&lt;VcpuResponse&gt;"]
    end
    
    Vmm --> VcpuHandles
    VcpuHandles -->|"send_event()"| EventRecv0
    VcpuHandles -->|"send_event()"| EventRecv1
    
    EventRecv0 -.->|"VcpuEvent::Pause<br/>VcpuEvent::Resume<br/>VcpuEvent::SaveState"| Vcpu0
    EventRecv1 -.->|"VcpuEvent::Pause<br/>VcpuEvent::Resume<br/>VcpuEvent::SaveState"| Vcpu1
    
    Vcpu0 -.->|"VcpuResponse::Paused<br/>VcpuResponse::Resumed<br/>VcpuResponse::SavedState"| RespSend0
    Vcpu1 -.->|"VcpuResponse::Paused<br/>VcpuResponse::Resumed<br/>VcpuResponse::SavedState"| RespSend1
    
    RespSend0 -->|"response_receiver()"| VcpuHandles
    RespSend1 -->|"response_receiver()"| VcpuHandles
```
Sources: [src/vmm/src/lib.rs:309, 383-396]()

### Message Protocol

**VcpuEvent** (VMM → vCPU):
- `Pause` - Stop running guest code, enter paused loop
- `Resume` - Exit paused loop, return to KVM_RUN
- `SaveState` - Capture vCPU registers and return state
- `DumpCpuConfig` - Return CPU configuration
- `Finish` - Exit thread cleanly

**VcpuResponse** (vCPU → VMM):
- `Paused` - Acknowledged pause event
- `Resumed` - Acknowledged resume event
- `SavedState(Box<VcpuState>)` - vCPU state captured
- `Exited(FcExitCode)` - Thread exiting with status
- `Error(VcpuError)` - Operation failed

Sources: [src/vmm/src/vstate/vcpu.rs:167]()

### Timeout Handling

All synchronous vCPU operations use a 30-second timeout:

```rust
pub const RECV_TIMEOUT_SEC: Duration = Duration::from_secs(30);

handle.response_receiver().recv_timeout(RECV_TIMEOUT_SEC)
```
This timeout detects vCPU thread deadlocks or hangs. If timeout occurs, operations return error [src/vmm/src/lib.rs:195, 389-396, 411-418]().

Sources: [src/vmm/src/lib.rs:195, 389-396, 411-418]()

## Integration Points

The VMM integrates with several other major subsystems:

| Component | Relationship | Key Interactions |
|-----------|--------------|------------------|
| **DeviceManager** | Owns device registry | `device_manager.save()`, `with_virtio_device()` [src/vmm/src/lib.rs:310]() |
| **Vm** | Contained reference (`Vm`) | Memory access, IRQ registration, KVM FD [src/vmm/src/lib.rs:302]() |
| **vCPU threads** | Spawned and controlled | Message passing via `VcpuHandle` [src/vmm/src/lib.rs:306]() |
| **EventManager** | Subscriber relationship | Monitors `vcpus_exit_evt` [src/vmm/src/lib.rs:721]() |
| **KVM** | Owns KVM context | Capability checks, VM creation [src/vmm/src/lib.rs:300]() |
| **VmResources** | Configuration source | Used during build, updated via API [src/vmm/src/builder.rs:147]() |

Sources: [src/vmm/src/lib.rs:294-314]()

### Memory Access Pattern

Title: Memory Sharing Architecture
```mermaid
graph TB
    Vmm["Vmm"] -->|"vm: Vm"| Vm["Vm"]
    Vm -->|"KvmVm::guest_memory()"| GuestMem["GuestMemoryMmap"]
    
    DevMgr["device_manager"] -->|"vm: Arc&lt;KvmVm&gt;"| KvmVm
    VcpuThread["vCPU Thread"] -->|"vm: Arc&lt;KvmVm&gt;"| KvmVm
    
    GuestMem --> Region1["GuestRegionMmap<br/>(DRAM region 0)"]
    GuestMem --> Region2["GuestRegionMmap<br/>(DRAM region 1)"]
    GuestMem --> Region3["GuestRegionMmap<br/>(Hotplug region)"]
    
    Region1 -->|"as_ptr(), len()"| HostMapping1["Host memory mapping"]
    Region2 -->|"as_ptr(), len()"| HostMapping2["Host memory mapping"]
    Region3 -->|"mmap(), size()"| HostMapping3["Host memory mapping"]
```
Sources: [src/vmm/src/lib.rs:302](), [src/vmm/src/vstate/vm.rs:62-83]()

All components share access to the `GuestMemoryMmap` via the `Vm` abstraction. This ensures a consistent memory view across the VMM thread, vCPU threads, and device emulation. The memory is typically initialized via `register_dram_memory_regions` [src/vmm/src/builder.rs:178]().

Sources: [src/vmm/src/lib.rs:302](), [src/vmm/src/vstate/vm.rs:62-83]()

---

# Page: Device Manager

# Device Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/pci_mngr.rs](src/vmm/src/device_manager/pci_mngr.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/devices/pci/pci_segment.rs](src/vmm/src/devices/pci/pci_segment.rs)
- [src/vmm/src/devices/virtio/transport/pci/device.rs](src/vmm/src/devices/virtio/transport/pci/device.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/pci/bus.rs](src/vmm/src/pci/bus.rs)
- [src/vmm/src/pci/configuration.rs](src/vmm/src/pci/configuration.rs)
- [src/vmm/src/pci/mod.rs](src/vmm/src/pci/mod.rs)
- [src/vmm/src/pci/msix.rs](src/vmm/src/pci/msix.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/src/vstate/bus.rs](src/vmm/src/vstate/bus.rs)
- [src/vmm/src/vstate/interrupts.rs](src/vmm/src/vstate/interrupts.rs)
- [src/vmm/src/vstate/vm.rs](src/vmm/src/vstate/vm.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



The Device Manager is Firecracker's central orchestrator for peripheral device lifecycle management. It coordinates device attachment, resource allocation (IRQs, MMIO address ranges, PCI BARs), and device state persistence across MMIO, PCI, and legacy I/O transports. The Device Manager handles VirtIO devices (block, network, vsock, balloon, entropy, pmem, virtio-mem), ACPI devices (VMGenID, VMClock), and platform-specific legacy devices (serial console, RTC, i8042 keyboard).

For VirtIO device implementations and queue processing, see [VirtIO Device Framework](#4.3). For snapshot/restore of device state, see [Snapshot System](#5). For the overall VMM architecture, see [Architecture](#3).

## Device Manager Structure

The `DeviceManager` aggregates specialized sub-managers that handle different device categories and transport mechanisms.

Title: Device Manager Code Entity Space
```mermaid
graph TB
    subgraph "DeviceManager"
        DM["DeviceManager<br/>[device_manager/mod.rs:120]"]
        
        subgraph "Sub-Managers"
            MMIO["MMIOVirtioDevices<br/>[device_manager/mmio.rs:124]"]
            ACPI["ACPIDeviceManager<br/>[device_manager/acpi.rs:25]"]
            PCI["PciDevices<br/>[device_manager/pci_mngr.rs:47]"]
            LEGACY_X86["PortIODeviceManager<br/>[device_manager/legacy.rs:30]"]
            MMIO_PLAT["MMIOPlatformDevices<br/>[device_manager/mmio.rs:220]"]
        end
        
        DM --> MMIO
        DM --> ACPI
        DM --> PCI
        DM --> LEGACY_X86
        DM --> MMIO_PLAT
    end
    
    subgraph "MMIO Transport"
        MMIO --> VIRTIO_MMIO["virtio_devices: HashMap<VirtioDeviceId, MMIODevice><br/>[device_manager/mmio.rs:126]"]
        MMIO --> DSDT["dsdt_data: Vec<u8><br/>(x86_64 order tracking)<br/>[device_manager/mmio.rs:135]"]
    end
    
    subgraph "PCI Transport"
        PCI --> PCI_SEG["pci_segment: PciSegment<br/>[device_manager/pci_mngr.rs:49]"]
        PCI --> VIRTIO_PCI["virtio_devices: HashMap<VirtioDeviceId, Arc<Mutex<VirtioPciDevice>>><br/>[device_manager/pci_mngr.rs:51]"]
    end
    
    subgraph "ACPI Devices"
        ACPI --> VMGENID["vmgenid: Option<VmGenId><br/>[device_manager/acpi.rs:27]"]
        ACPI --> VMCLOCK["vmclock: Option<VmClock><br/>[device_manager/acpi.rs:29]"]
    end
```

**Sources:** [src/vmm/src/device_manager/mod.rs:118-130](), [src/vmm/src/device_manager/mmio.rs:123-136](), [src/vmm/src/device_manager/pci_mngr.rs:46-52](), [src/vmm/src/device_manager/legacy.rs:29-35]()

## Device Manager Creation and Initialization

The Device Manager is created during microVM boot and initialized with platform-specific devices.

Title: Device Manager Initialization Sequence
```mermaid
sequenceDiagram
    participant Builder as build_microvm_for_boot
    participant DM as DeviceManager
    participant MMIO as MMIOVirtioDevices
    participant Legacy as PortIODeviceManager
    participant ACPI as ACPIDeviceManager
    participant VM as VmCommon
    
    Builder->>DM: setup_serial_device(...)
    DM->>DM: EventManager::add_subscriber(serial)
    
    alt x86_64
        Builder->>DM: create_legacy_devices(...)
        DM->>Legacy: register_devices(vm)
        Legacy->>VM: pio_bus.insert(serial, 0x3f8, 0x8)
        Legacy->>VM: pio_bus.insert(i8042, 0x060, 0x5)
        Legacy->>VM: register_irq(serial_evt, 4)
        Legacy->>VM: register_irq(kbd_evt, 1)
    end
    
    Builder->>ACPI: ACPIDeviceManager::new(...)
```

**Sources:** [src/vmm/src/device_manager/mod.rs:149-176](), [src/vmm/src/device_manager/legacy.rs:55-85](), [src/vmm/src/vstate/vm.rs:65-86]()

The initialization process differs by architecture:

| Architecture | Legacy Devices | Serial Console | I/O Bus |
|--------------|---------------|----------------|---------|
| x86_64 | I8042 keyboard, Serial | Port I/O (0x3F8) | Port I/O Bus (`pio_bus`) |
| aarch64 | RTC, Serial | MMIO (0x40000000) | MMIO Bus (`mmio_bus`) |

**Sources:** [src/vmm/src/device_manager/legacy.rs:38-52](), [src/vmm/src/device_manager/mod.rs:179-186]()

## Device Attachment Flow

Devices are attached to the microVM through a multi-stage process involving resource allocation, bus registration, and IRQ setup.

Title: Device Attachment Process
```mermaid
graph TB
    START["attach_virtio_device<br/>[device_manager/mod.rs:349]"]
    
    subgraph "Resource Allocation"
        ALLOC_RES["allocate_mmio_resources<br/>[device_manager/mmio.rs:164]"]
        ALLOC_GSI["allocate_gsi_legacy<br/>[vstate/resources.rs]"]
        ALLOC_ADDR["mmio32_memory.allocate<br/>[device_manager/mmio.rs:175]"]
    end
    
    subgraph "Transport Creation"
        CREATE_MMIO["MmioTransport::new<br/>[devices/virtio/transport/mmio.rs]"]
        CREATE_PCI["VirtioPciDevice::new<br/>[devices/virtio/transport/pci/device.rs:142]"]
    end
    
    subgraph "Registration"
        REG_BUS["vm.mmio_bus.insert<br/>[device_manager/mmio.rs:215]"]
        REG_PCI["pci_bus.add_device<br/>[device_manager/pci_mngr.rs:109]"]
        REG_IRQ["vm.register_irqfd<br/>[device_manager/mmio.rs:211]"]
        REG_IOEVENT["vm.fd.register_ioevent<br/>[device_manager/mmio.rs:207]"]
    end
    
    START --> ALLOC_RES
    ALLOC_RES --> ALLOC_GSI
    ALLOC_RES --> ALLOC_ADDR
    ALLOC_GSI --> CREATE_MMIO
    ALLOC_ADDR --> CREATE_MMIO
    ALLOC_GSI --> CREATE_PCI
    
    CREATE_MMIO --> REG_BUS
    CREATE_MMIO --> REG_IRQ
    CREATE_MMIO --> REG_IOEVENT
    CREATE_PCI --> REG_PCI
```

**Sources:** [src/vmm/src/device_manager/mod.rs:349-382](), [src/vmm/src/device_manager/mmio.rs:164-186](), [src/vmm/src/device_manager/pci_mngr.rs:122-152]()

### MMIO Device Attachment

MMIO devices use a standardized address range and IRQ allocation scheme:

Title: MMIO Resource Mapping
```mermaid
graph LR
    subgraph "Resource Allocator"
        GSI["GSI Allocation<br/>allocate_gsi_legacy<br/>[device_manager/mmio.rs:169]"]
        ADDR["MMIO Address<br/>4KB aligned<br/>[device_manager/mmio.rs:175]"]
    end
    
    subgraph "MMIODeviceInfo"
        INFO["MMIODeviceInfo {<br/>  addr: u64,<br/>  len: u64,<br/>  gsi: Option<u32><br/>}<br/>[device_manager/mmio.rs:68]"]
    end
    
    subgraph "Device Registration"
        MMIO_BUS["vm.mmio_bus.insert<br/>[device_manager/mmio.rs:215]"]
        KVM_IRQ["vm.register_irqfd<br/>[device_manager/mmio.rs:211]"]
        KVM_IOEVENT["vm.fd.register_ioevent<br/>[device_manager/mmio.rs:207]"]
    end
    
    GSI --> INFO
    ADDR --> INFO
    INFO --> MMIO_BUS
    INFO --> KVM_IRQ
    INFO --> KVM_IOEVENT
```

**Sources:** [src/vmm/src/device_manager/mmio.rs:68-75](), [src/vmm/src/device_manager/mmio.rs:164-186](), [src/vmm/src/device_manager/mmio.rs:189-218]()

Each MMIO VirtIO device:
- Receives a 4KB (`MMIO_LEN = 0x1000`) memory-mapped region [src/vmm/src/device_manager/mmio.rs:64]().
- Gets assigned a single GSI (Global System Interrupt) for notifications [src/vmm/src/device_manager/mmio.rs:171]().
- Has per-queue IOEVENTs registered at the notification register offset [src/vmm/src/device_manager/mmio.rs:207]().
- Is inserted into the MMIO bus at its allocated address [src/vmm/src/device_manager/mmio.rs:215]().

## Device Transports

Firecracker supports three device transport mechanisms: MMIO, PCI, and Legacy I/O.

### MMIO Transport Architecture

MMIO register offsets follow the VirtIO 1.0 specification. The `MmioTransport` struct manages the interaction between the guest MMIO access and the underlying `VirtioDevice`.

Title: MMIO Transport Data Flow
```mermaid
graph TB
    subgraph "Guest Access"
        GUEST["Guest OS"]
        VCPU["vCPU Thread"]
    end
    
    subgraph "KVM Exit Handling"
        EXIT["KVM_EXIT_MMIO"]
        MMIO_BUS["vm.mmio_bus<br/>[vstate/bus.rs:77]"]
    end
    
    subgraph "MMIO Device"
        TRANSPORT["MmioTransport<br/>[devices/virtio/transport/mmio.rs]"]
        DEVICE["Arc<Mutex<dyn VirtioDevice>>"]
    end
    
    subgraph "Notifications"
        IRQ_EVT["IrqTrigger<br/>[device_manager/mmio.rs:34]"]
        QUEUE_EVT["IoEventAddress"]
    end
    
    GUEST --> VCPU
    VCPU --> EXIT
    EXIT --> MMIO_BUS
    MMIO_BUS --> TRANSPORT
    TRANSPORT --> DEVICE
    
    TRANSPORT -.trigger.-> QUEUE_EVT
    DEVICE -.signal.-> IRQ_EVT
```

**Sources:** [src/vmm/src/device_manager/mmio.rs:34](), [src/vmm/src/vstate/vm.rs:77](), [src/vmm/src/device_manager/mmio.rs:157-158]()

### PCI Transport Architecture

PCIe support allows VirtIO devices to be presented via the PCI bus. The `PciDevices` manager handles the allocation of SBDFs (Segment/Bus/Device/Function) and MSI-X vectors.

| Component | Responsibility | Source |
|-----------|----------------|--------|
| `PciSegment` | Manages a single PCIe segment (Segment 0) | [src/vmm/src/devices/pci/pci_segment.rs:30]() |
| `VirtioPciDevice` | Bridges VirtIO device to PCI transport | [src/vmm/src/devices/virtio/transport/pci/device.rs:29]() |
| `MsixConfig` | Manages MSI-X interrupt vectors for a device | [src/vmm/src/pci/msix.rs:136]() |
| `PciBus` | Handles device discovery and configuration | [src/vmm/src/pci/bus.rs:79]() |

**Sources:** [src/vmm/src/device_manager/pci_mngr.rs:47-52](), [src/vmm/src/device_manager/pci_mngr.rs:122-152](), [src/vmm/src/devices/pci/pci_segment.rs:67-104]()

PCI BAR allocation for VirtIO-PCI devices:
- **BAR0**: Used for VirtIO configuration (Common, Notify, ISR, Device, and MSI-X) [src/vmm/src/devices/virtio/transport/pci/device.rs:49]().
- **Common Config**: Offset 0x0000, Size 56 bytes [src/vmm/src/devices/virtio/transport/pci/device.rs:208-209]().
- **ISR Config**: Offset 0x2000, Size 1 byte [src/vmm/src/devices/virtio/transport/pci/device.rs:210-211]().
- **Device Config**: Offset 0x4000 [src/vmm/src/devices/virtio/transport/pci/device.rs:212]().
- **Notification**: Offset 0x6000 [src/vmm/src/devices/virtio/transport/pci/device.rs:214]().
- **MSI-X Table**: Offset 0x8000 [src/vmm/src/devices/virtio/transport/pci/device.rs:216]().

## Resource Allocation

The `ResourceAllocator` manages the physical and virtual resource pools, such as memory addresses and GSIs. It is shared across the VMM and accessed via the `VmCommon` structure.

| Resource Type | Manager | Policy | Source |
|---------------|---------|--------|--------|
| **Legacy GSI** | `allocate_gsi_legacy` | Incremental allocation | [src/vmm/src/vstate/resources.rs]() |
| **32-bit MMIO** | `allocate` on `mmio32_memory` | First-fit / Match | [src/vmm/src/device_manager/mmio.rs:175-179]() |
| **64-bit MMIO** | `allocate` on `mmio64_memory` | PCI BAR allocation | [src/vmm/src/device_manager/pci_mngr.rs:147]() |

**Sources:** [src/vmm/src/device_manager/mmio.rs:164-186](), [src/vmm/src/device_manager/pci_mngr.rs:142-147](), [src/vmm/src/vstate/vm.rs:75]()

## Device State Management

### Snapshot and Restore

Device state persistence enables snapshot/restore functionality. The `DeviceStates` struct holds the serialized state of all managed devices.

Title: Device Persistence Map
```mermaid
graph TB
    subgraph "DeviceStates [device_manager/persist.rs:115]"
        DS["DeviceStates"]
        BLOCKS["block_devices: Vec<VirtioDeviceState<BlockState>>"]
        NETS["net_devices: Vec<VirtioDeviceState<NetState>>"]
        VSOCK["vsock_device: Option<VirtioDeviceState<VsockState>>"]
        ENTROPY["entropy_device: Option<VirtioDeviceState<EntropyState>>"]
    end
    
    subgraph "VirtioDeviceState<T> [device_manager/persist.rs:96]"
        VDS["VirtioDeviceState"]
        DEV_ID["device_id: String"]
        T_STATE["transport_state: MmioTransportState"]
        INFO["device_info: MMIODeviceInfo"]
        STATE["device_state: T"]
    end
    
    DS --> BLOCKS
    DS --> NETS
    DS --> VSOCK
    BLOCKS --> VDS
    NETS --> VDS
```

**Sources:** [src/vmm/src/device_manager/persist.rs:95-105](), [src/vmm/src/device_manager/persist.rs:115-132]()

## ACPI Device Management

The `ACPIDeviceManager` handles devices that communicate platform events to the guest via ACPI.

### VMGenID (Virtual Machine Generation ID)
Provides a 128-bit ID in guest memory that changes whenever the VM is restored from a snapshot, allowing the guest to reseed its PRNG. Managed via `VMGenIDState` during persistence [src/vmm/src/device_manager/persist.rs:174]().

### VMClock
Provides a standardized way for the guest to discover clock synchronization information and handles post-restore clock updates. Managed via `VmClockState` [src/vmm/src/device_manager/persist.rs:175]().

**Sources:** [src/vmm/src/device_manager/acpi.rs:25-30](), [src/vmm/src/device_manager/persist.rs:173-176]()

## Device Hotplugging

Firecracker supports hot-unplugging of PCI VirtIO devices via the `DELETE` API requests. This is managed by the `PciDevices` manager which coordinates the removal from both the PCI bus and the MMIO bus used for the configuration BAR.

Title: PCI Device Detach Sequence
```mermaid
sequenceDiagram
    participant API as VmmAction::DetachDevice
    participant PCI as PciDevices
    participant Bus as Bus (MMIO/PCI)
    participant EV as EventManager
    
    API->>PCI: detach_pci_virtio_device(vm, id, event_manager)
    PCI->>PCI: unregister_notification_ioevents(vm)
    PCI->>Bus: vm.common.mmio_bus.remove(bar_addr)
    PCI->>Bus: pci_bus.remove_device(sbdf_device)
    PCI->>EV: event_manager.remove_subscriber(sub_id)
```

**Sources:** [src/vmm/src/device_manager/pci_mngr.rs:168-201]()

## Error Handling

The Device Manager defines specific error types for lifecycle operations:

| Error Type | Scope | Source |
|------------|-------|--------|
| `DeviceManagerCreateError` | Initial manager construction | [src/vmm/src/device_manager/mod.rs:78]() |
| `AttachDeviceError` | Adding a device to the system | [src/vmm/src/device_manager/mod.rs:92]() |
| `MmioError` | MMIO-specific registration failures | [src/vmm/src/device_manager/mmio.rs:39]() |
| `PciManagerError` | PCI-specific resource failures | [src/vmm/src/device_manager/pci_mngr.rs:55]() |

**Sources:** [src/vmm/src/device_manager/mod.rs:78-88](), [src/vmm/src/device_manager/mod.rs:92-109](), [src/vmm/src/device_manager/mmio.rs:39-57](), [src/vmm/src/device_manager/pci_mngr.rs:55-68]()

---

# Page: VirtIO Device Framework

# VirtIO Device Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/device_manager/pci_mngr.rs](src/vmm/src/device_manager/pci_mngr.rs)
- [src/vmm/src/devices/pci/pci_segment.rs](src/vmm/src/devices/pci/pci_segment.rs)
- [src/vmm/src/devices/virtio/balloon/device.rs](src/vmm/src/devices/virtio/balloon/device.rs)
- [src/vmm/src/devices/virtio/block/device.rs](src/vmm/src/devices/virtio/block/device.rs)
- [src/vmm/src/devices/virtio/block/vhost_user/device.rs](src/vmm/src/devices/virtio/block/vhost_user/device.rs)
- [src/vmm/src/devices/virtio/block/virtio/device.rs](src/vmm/src/devices/virtio/block/virtio/device.rs)
- [src/vmm/src/devices/virtio/device.rs](src/vmm/src/devices/virtio/device.rs)
- [src/vmm/src/devices/virtio/iov_deque.rs](src/vmm/src/devices/virtio/iov_deque.rs)
- [src/vmm/src/devices/virtio/mem/device.rs](src/vmm/src/devices/virtio/mem/device.rs)
- [src/vmm/src/devices/virtio/mem/persist.rs](src/vmm/src/devices/virtio/mem/persist.rs)
- [src/vmm/src/devices/virtio/mod.rs](src/vmm/src/devices/virtio/mod.rs)
- [src/vmm/src/devices/virtio/net/device.rs](src/vmm/src/devices/virtio/net/device.rs)
- [src/vmm/src/devices/virtio/persist.rs](src/vmm/src/devices/virtio/persist.rs)
- [src/vmm/src/devices/virtio/pmem/device.rs](src/vmm/src/devices/virtio/pmem/device.rs)
- [src/vmm/src/devices/virtio/pmem/persist.rs](src/vmm/src/devices/virtio/pmem/persist.rs)
- [src/vmm/src/devices/virtio/rng/device.rs](src/vmm/src/devices/virtio/rng/device.rs)
- [src/vmm/src/devices/virtio/transport/mmio.rs](src/vmm/src/devices/virtio/transport/mmio.rs)
- [src/vmm/src/devices/virtio/transport/pci/device.rs](src/vmm/src/devices/virtio/transport/pci/device.rs)
- [src/vmm/src/devices/virtio/vsock/device.rs](src/vmm/src/devices/virtio/vsock/device.rs)
- [src/vmm/src/pci/bus.rs](src/vmm/src/pci/bus.rs)
- [src/vmm/src/pci/configuration.rs](src/vmm/src/pci/configuration.rs)
- [src/vmm/src/pci/mod.rs](src/vmm/src/pci/mod.rs)
- [src/vmm/src/pci/msix.rs](src/vmm/src/pci/msix.rs)
- [src/vmm/src/vstate/bus.rs](src/vmm/src/vstate/bus.rs)
- [src/vmm/src/vstate/interrupts.rs](src/vmm/src/vstate/interrupts.rs)
- [src/vmm/src/vstate/vm.rs](src/vmm/src/vstate/vm.rs)

</details>



This page documents the core VirtIO device framework used by all virtio devices in Firecracker. The framework provides the `VirtioDevice` trait, `Queue` abstraction for virtqueue management, and transport implementations for MMIO and PCI.

## Framework Overview

The VirtIO device framework abstracts the VirtIO specification into reusable Rust components. All virtio devices in Firecracker share this common infrastructure for queue management, memory access, and guest-host communication.

### Framework Component Architecture

```mermaid
graph TB
    subgraph "VirtioDevice Trait [src/vmm/src/devices/virtio/device.rs]"
        TRAIT["VirtioDevice<br/>Common interface for all devices"]
        FEATURES["avail_features()<br/>acked_features()"]
        QUEUES["queues()<br/>queue_events()"]
        CONFIG["read_config()<br/>write_config()"]
        ACTIVATE["activate()"]
        RESET["_reset()"]
    end
    
    subgraph "Queue Framework [src/vmm/src/devices/virtio/queue.rs]"
        QUEUE["Queue struct<br/>Manages virtqueue rings"]
        POP["pop() -> DescriptorChain"]
        ADD_USED["add_used(index, len)"]
    end
    
    subgraph "Transport Layers [src/vmm/src/devices/virtio/transport/]"
        MMIO["MmioTransport<br/>Legacy-compatible MMIO"]
        PCI["VirtioPciDevice<br/>Modern PCI transport"]
    end
    
    subgraph "Device Implementations"
        NET["Net device"]
        BLOCK["Block device"]
        VSOCK["Vsock device"]
        RNG["Entropy device"]
        MEM["Mem device"]
        PMEM["Pmem device"]
    end
    
    TRAIT --> NET
    TRAIT --> BLOCK
    TRAIT --> VSOCK
    TRAIT --> RNG
    TRAIT --> MEM
    TRAIT --> PMEM
    
    NET --> QUEUE
    BLOCK --> QUEUE
    VSOCK --> QUEUE
    RNG --> QUEUE
    MEM --> QUEUE
    PMEM --> QUEUE
    
    MMIO --> TRAIT
    PCI --> TRAIT
```

Sources: [src/vmm/src/devices/virtio/device.rs:83-202](), [src/vmm/src/devices/virtio/transport/mmio.rs:53-65](), [src/vmm/src/devices/virtio/net/device.rs:20-37](), [src/vmm/src/devices/virtio/block/device.rs:119-121](), [src/vmm/src/devices/virtio/rng/device.rs:16-16](), [src/vmm/src/devices/virtio/mem/device.rs:15-15](), [src/vmm/src/devices/virtio/pmem/device.rs:16-16]()

## VirtioDevice Trait

The `VirtioDevice` trait at [src/vmm/src/devices/virtio/device.rs:83-217]() defines the interface all virtio devices must implement. It abstracts device-specific behavior while providing uniform queue and configuration management.

### Device Type Mapping

Each device implementation maps to a `VirtioDeviceType` enum value, which corresponds to standard VirtIO IDs defined in `virtio_ids.rs`.

| Device | Enum Variant | ID Value |
|--------|--------------|----------|
| Network | `Net` | 1 |
| Block | `Block` | 2 |
| Entropy | `Rng` | 4 |
| Balloon | `Balloon` | 5 |
| Vsock | `Vsock` | 19 |
| Memory | `Mem` | 24 |
| Persistent Memory | `Pmem` | 22 |

Sources: [src/vmm/src/devices/virtio/device.rs:63-72](), [src/vmm/src/devices/virtio/device.rs:83-111]()

## Queue Abstraction

The `Queue` struct manages the VirtIO virtqueue specification. Each queue facilitates guest-host communication via shared memory rings. Firecracker also provides `IoVecBufferMut` at [src/vmm/src/devices/virtio/iovec.rs:360-362]() (and similar variants like those used in `Net` [src/vmm/src/devices/virtio/net/device.rs:112-123]()) to handle scatter-gather I/O by parsing `DescriptorChain` objects from these queues.

For details on queue mechanics and ring processing, see [VirtIO Queue Processing](#4.3.1).

Sources: [src/vmm/src/devices/virtio/net/device.rs:112-123](), [src/vmm/src/devices/virtio/rng/device.rs:64-64](), [src/vmm/src/devices/virtio/queue.rs:20-21]()

## Transport Layers

Firecracker supports both MMIO and PCI transport layers for VirtIO devices.

### MMIO Transport
The `MmioTransport` at [src/vmm/src/devices/virtio/transport/mmio.rs:53-65]() implements the transport for devices using memory-mapped I/O. It handles register access for feature negotiation and queue configuration. It manages the `device_status` state machine and transitions to `DRIVER_OK` to trigger device activation [src/vmm/src/devices/virtio/transport/mmio.rs:165-197]().

### PCI Transport
The `VirtioPciDevice` provides a modern PCI transport layer [src/vmm/src/devices/virtio/transport/pci/device.rs:28-30](). It manages PCI capabilities and MSI-X interrupts. PCI devices are integrated into the `PciDevices` manager [src/vmm/src/device_manager/pci_mngr.rs:47-52]() for hotplug support (e.g., for block and network devices).

### Transport Code Mapping

```mermaid
graph TD
    subgraph "MMIO Transport [src/vmm/src/devices/virtio/transport/mmio.rs]"
        MMIO["MmioTransport<br/>Struct managing MMIO registers"]
        STATUS["set_device_status()<br/>Drives state machine"]
        RESET["reset()<br/>Handles device reset"]
    end

    subgraph "PCI Transport [src/vmm/src/devices/virtio/transport/pci/device.rs]"
        PCI["VirtioPciDevice<br/>Modern PCI transport"]
        MSIX["MsixConfig<br/>MSI-X interrupt management"]
    end

    subgraph "Device Interaction"
        DEV_TRAIT["VirtioDevice Trait<br/>Interface for activation/reset"]
    end

    MMIO --> DEV_TRAIT
    PCI --> DEV_TRAIT
    STATUS --> DEV_TRAIT
```

Sources: [src/vmm/src/devices/virtio/transport/mmio.rs:53-65](), [src/vmm/src/devices/virtio/transport/mmio.rs:165-197](), [src/vmm/src/devices/virtio/transport/mmio.rs:144-156](), [src/vmm/src/devices/virtio/transport/pci/device.rs:28-30]()

## Device Implementations

Firecracker implements several VirtIO device types:

- **Network Devices**: Implementation of `virtio-net` with TAP backends and rate limiting. See [Network Devices](#4.3.2).
- **Block Devices**: Implementation of `virtio-block` supporting Sync, Async (io_uring), and Vhost-User backends [src/vmm/src/devices/virtio/block/device.rs:26-29](). See [Block Devices](#4.3.3).
- **Vsock and Other Devices**: Includes `virtio-vsock` for host-guest communication [src/vmm/src/devices/virtio/vsock/device.rs:62-82](), Balloon for memory management [src/vmm/src/devices/virtio/balloon/device.rs:132-146](), Entropy (RNG) [src/vmm/src/devices/virtio/rng/device.rs:50-65](), Memory (virtio-mem) [src/vmm/src/devices/virtio/mem/device.rs:78-95](), and Persistent Memory (Pmem) [src/vmm/src/devices/virtio/pmem/device.rs:84-88](). See [Vsock and Other Devices](#4.3.4).

## VirtIO Device Reset Support

Firecracker supports the VirtIO device reset mechanism. This allows the guest driver to reset a device to its initial state without restarting the entire microVM. The `VirtioDevice` trait defines a `_reset()` method [src/vmm/src/devices/virtio/device.rs:201-201]() which implementations use to clear their internal state, such as stopping active I/O or clearing queues. The `MmioTransport` triggers this when the guest writes `0` to the `Status` register [src/vmm/src/devices/virtio/transport/mmio.rs:181-188]().

Sources: [src/vmm/src/devices/virtio/device.rs:201-201](), [src/vmm/src/devices/virtio/transport/mmio.rs:181-188]()

## Device Persistence

Devices in Firecracker support snapshotting via the `Persist` trait [src/vmm/src/device_manager/pci_mngr.rs:39-39](). The framework provides state structures to capture device configuration, negotiated features, and queue states.

- `BlockState`: Captures block device configuration and backend state [src/vmm/src/devices/virtio/block/device.rs:10-10]().
- `Pmem` Persistence: Pmem devices handle persistence of memory region allocations [src/vmm/src/devices/virtio/pmem/device.rs:107-110]().

For details on how device state is serialized, see [Device Persistence](#4.3.5).

Sources: [src/vmm/src/devices/virtio/block/device.rs:10-10](), [src/vmm/src/devices/virtio/pmem/device.rs:107-110](), [src/vmm/src/device_manager/pci_mngr.rs:39-39]()

---

# Page: VirtIO Queue Processing

# VirtIO Queue Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/benches/block_request.rs](src/vmm/benches/block_request.rs)
- [src/vmm/benches/queue.rs](src/vmm/benches/queue.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/async_io.rs](src/vmm/src/devices/virtio/block/virtio/io/async_io.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/mod.rs](src/vmm/src/devices/virtio/block/virtio/io/mod.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/sync_io.rs](src/vmm/src/devices/virtio/block/virtio/io/sync_io.rs)
- [src/vmm/src/devices/virtio/block/virtio/request.rs](src/vmm/src/devices/virtio/block/virtio/request.rs)
- [src/vmm/src/devices/virtio/iovec.rs](src/vmm/src/devices/virtio/iovec.rs)
- [src/vmm/src/devices/virtio/queue.rs](src/vmm/src/devices/virtio/queue.rs)
- [src/vmm/src/devices/virtio/vhost_user.rs](src/vmm/src/devices/virtio/vhost_user.rs)
- [src/vmm/src/devices/virtio/vsock/csm/connection.rs](src/vmm/src/devices/virtio/vsock/csm/connection.rs)
- [src/vmm/src/devices/virtio/vsock/csm/txbuf.rs](src/vmm/src/devices/virtio/vsock/csm/txbuf.rs)
- [src/vmm/src/devices/virtio/vsock/event_handler.rs](src/vmm/src/devices/virtio/vsock/event_handler.rs)
- [src/vmm/src/devices/virtio/vsock/mod.rs](src/vmm/src/devices/virtio/vsock/mod.rs)
- [src/vmm/src/devices/virtio/vsock/packet.rs](src/vmm/src/devices/virtio/vsock/packet.rs)
- [src/vmm/src/devices/virtio/vsock/test_utils.rs](src/vmm/src/devices/virtio/vsock/test_utils.rs)
- [src/vmm/src/devices/virtio/vsock/unix/muxer.rs](src/vmm/src/devices/virtio/vsock/unix/muxer.rs)
- [src/vmm/src/test_utils/mod.rs](src/vmm/src/test_utils/mod.rs)
- [src/vmm/src/vstate/memory.rs](src/vmm/src/vstate/memory.rs)

</details>



## Purpose and Scope

This document details the low-level mechanics of VirtIO queue processing in Firecracker, including queue structure, descriptor chains, available/used rings, and event notification mechanisms via `eventfd`. This covers how guest and host communicate through shared memory structures to transfer data for VirtIO devices using the `vmm` crate implementation.

For higher-level information about VirtIO device types and their configuration, see [VirtIO Device Framework](#4.3). For network-specific processing, see [Network Devices](#4.3.2). For block device I/O, see [Block Devices](#4.3.3).

---

## VirtIO Queue Architecture

VirtIO queues are the fundamental communication mechanism between the guest operating system and VirtIO devices in Firecracker. Each VirtIO device (net, block, vsock, balloon, etc.) uses one or more queues to transfer requests and responses. The queue is a shared memory structure that enables efficient, lock-free communication between guest and host.

### Queue Components

A VirtIO split virtqueue consists of three main memory structures defined in the `Queue` struct [src/vmm/src/devices/virtio/queue.rs:200-231]():

1.  **Descriptor Table**: An array of `Descriptor` structs [src/vmm/src/devices/virtio/queue.rs:66-71](), each pointing to a guest memory buffer.
2.  **Available Ring**: Written by the guest driver to indicate which descriptor chains are ready for processing.
3.  **Used Ring**: Written by the device (VMM) using `UsedElement` structs [src/vmm/src/devices/virtio/queue.rs:82-85]() to indicate which descriptor chains have been processed.

```mermaid
graph TB
    subgraph "GuestMemorySpace"
        DescTable["Descriptor Table<br/>[desc0, desc1, ..., descN]<br/>Each Descriptor: {addr, len, flags, next}"]
        AvailRing["Available Ring<br/>{flags, idx, ring[...]}"]
        UsedRing["Used Ring<br/>{flags, idx, ring[...]}"]
        
        Buffer1["Guest Buffer 1"]
        Buffer2["Guest Buffer 2"]
        BufferN["Guest Buffer N"]
    end
    
    subgraph "GuestDriver (vCPU Thread)"
        GuestWrite["1. Write Descriptor structs<br/>2. Update avail_idx<br/>3. Notify via MMIO write"]
    end
    
    subgraph "VMM (VMM Thread)"
        HostRead["1. Check AvailRing idx<br/>2. Process DescriptorChain<br/>3. Update UsedRing idx<br/>4. Inject VirtioInterrupt"]
    end
    
    GuestWrite -->|"Populate"| DescTable
    GuestWrite -->|"Update"| AvailRing
    DescTable -->|"Points to"| Buffer1
    DescTable -->|"Points to"| Buffer2
    DescTable -->|"Points to"| BufferN
    
    AvailRing -->|"References"| DescTable
    HostRead -->|"Read"| AvailRing
    HostRead -->|"Access via"| DescTable
    HostRead -->|"Update"| UsedRing
```

**Diagram: VirtIO Split Virtqueue Structure**

Sources: [src/vmm/src/devices/virtio/queue.rs:66-85](), [src/vmm/src/devices/virtio/queue.rs:200-231]()

---

## Descriptor Chains and I/O Vectors

### Descriptor Structure

Each descriptor in the descriptor table describes a single memory buffer. Descriptors can be chained together using the `VIRTQ_DESC_F_NEXT` flag [src/vmm/src/devices/virtio/queue.rs:16]() to represent a scatter-gather list for a single I/O operation. Firecracker represents these using the `DescriptorChain` struct [src/vmm/src/devices/virtio/queue.rs:92-113]().

A `Descriptor` contains:
*   **addr**: 64-bit guest physical address of the buffer [src/vmm/src/devices/virtio/queue.rs:67]().
*   **len**: 32-bit length of the buffer in bytes [src/vmm/src/devices/virtio/queue.rs:68]().
*   **flags**: 16-bit flags (NEXT, WRITE) [src/vmm/src/devices/virtio/queue.rs:69]().
*   **next**: 16-bit index of the next descriptor (if NEXT flag is set) [src/vmm/src/devices/virtio/queue.rs:70]().

### IoVec Abstractions

Firecracker provides safe wrappers for handling these descriptors to perform I/O:
*   `IoVecBuffer`: A wrapper of a `Vec<libc::iovec>` used for reading from guest memory [src/vmm/src/devices/virtio/iovec.rs:41-46]().
*   `IoVecBufferMut`: A specialized version for writing to guest memory [src/vmm/src/devices/virtio/iovec.rs:223-228]().
*   `IovDeque`: A ring buffer for `iovec` objects that ensures memory safety for `readv`/`writev` operations [src/vmm/src/devices/virtio/iovec.rs:14]().

```mermaid
graph LR
    subgraph "DescriptorTable"
        D0["Descriptor 0<br/>addr=0x1000<br/>len=4096<br/>flags=VIRTQ_DESC_F_NEXT<br/>next=5"]
        D5["Descriptor 5<br/>addr=0x2000<br/>len=8192<br/>flags=VIRTQ_DESC_F_NEXT+VIRTQ_DESC_F_WRITE<br/>next=12"]
        D12["Descriptor 12<br/>addr=0x3000<br/>len=4096<br/>flags=VIRTQ_DESC_F_WRITE<br/>next=N/A"]
    end
    
    D0 -->|"Chain link"| D5
    D5 -->|"Chain link"| D12
    
    subgraph "CodeEntities"
        DC["DescriptorChain"]
        IVB["IoVecBuffer"]
        IVBM["IoVecBufferMut"]
    end

    DC -.->|"head index"| D0
    IVB -.->|"load_descriptor_chain()"| DC
    IVBM -.->|"append_descriptor_chain()"| DC
```

**Diagram: Mapping Descriptor Chains to Code Entities**

Sources: [src/vmm/src/devices/virtio/queue.rs:92-113](), [src/vmm/src/devices/virtio/iovec.rs:58-92](), [src/vmm/src/devices/virtio/iovec.rs:239-273]()

---

## Available and Used Rings

### Ring Processing Flow

The interaction between the Guest Driver and the VMM follows the standard VirtIO split virtqueue protocol. The VMM pops descriptors using `Queue::pop()` [src/vmm/src/devices/virtio/queue.rs:276]() and adds them back to the used ring using `Queue::add_used()` [src/vmm/src/devices/virtio/queue.rs:326]().

```mermaid
sequenceDiagram
    participant GD as Guest Driver
    participant AR as Available Ring
    participant VMM as VMM Device Thread
    participant UR as Used Ring
    
    Note over GD: Prepare DescriptorChain
    GD->>AR: Write head index to ring[avail.idx % size]
    GD->>AR: Increment avail.idx (atomic fence)
    GD->>VMM: Kick via EventFd (ioeventfd)
    
    Note over VMM: Woken by EventManager
    VMM->>VMM: Queue::pop()
    VMM->>AR: Read avail_idx
    VMM->>AR: Read ring[last_avail_idx % size]
    Note over VMM: Device-specific processing
    
    VMM->>VMM: Queue::add_used(index, len)
    VMM->>UR: Write UsedElement to ring[used.idx % size]
    VMM->>UR: Increment used_idx (atomic fence)
    VMM->>GD: Inject VirtioInterrupt (irqfd)
```

**Diagram: Available and Used Ring Processing Flow**

Sources: [src/vmm/src/devices/virtio/queue.rs:276-350](), [src/vmm/src/devices/virtio/vhost_user.rs:17-18]()

---

## Event Notification

Firecracker uses `eventfd` for efficient signaling between the guest and host.

### ioeventfd (Guest-to-Host)

The guest notifies the VMM of new requests by writing to a notification register (e.g., in MMIO).
*   **Mechanism**: KVM intercepts the MMIO write and signals an `EventFd` [src/vmm/src/devices/virtio/vhost_user.rs:15]().
*   **Registration**: These events are registered with the `EventManager` during device activation [src/vmm/src/devices/virtio/vsock/event_handler.rs:138-167]().

### Event Handling in Code

VirtIO devices implement event handling in the VMM thread, often using data markers for epoll [src/vmm/src/devices/virtio/vsock/event_handler.rs:43-47]().

| Event Type | Handler Function | Logic |
| :--- | :--- | :--- |
| RX Queue Event | `handle_rxq_event` | Processes incoming packets/data [src/vmm/src/devices/virtio/vsock/event_handler.rs:49]() |
| TX Queue Event | `handle_txq_event` | Processes outgoing packets/data [src/vmm/src/devices/virtio/vsock/event_handler.rs:69]() |
| Event Queue Event | `handle_evq_event` | Processes device-specific events (e.g. transport reset) [src/vmm/src/devices/virtio/vsock/event_handler.rs:95]() |

Sources: [src/vmm/src/devices/virtio/vsock/event_handler.rs:49-120](), [src/vmm/src/devices/virtio/vhost_user.rs:118-128]()

---

## Example: Vsock Packet Processing

The `VsockPacketTx` and `VsockPacketRx` structs wrap descriptor chains to provide vsock-specific accessors.

1.  **Parsing**: The VMM calls `VsockPacketTx::parse()` to validate a descriptor chain from the guest [src/vmm/src/devices/virtio/vsock/packet.rs:218]().
2.  **Header Access**: The 44-byte `VsockPacketHeader` [src/vmm/src/devices/virtio/vsock/packet.rs:179]() is mirrored in hypervisor memory to minimize guest memory accesses.
3.  **Data Transfer**: Data is read from or written to the `IoVecBuffer` using `read_volatile_at` or `write_volatile_at` [src/vmm/src/devices/virtio/iovec.rs:168-201]().

```mermaid
graph TD
    subgraph "VsockLogic"
        Muxer["VsockMuxer"]
        Conn["VsockConnection"]
        Pkt["VsockPacketTx / VsockPacketRx"]
    end

    subgraph "VirtIOCore"
        Queue["Queue"]
        Chain["DescriptorChain"]
        Mem["GuestMemoryMmap"]
    end

    Muxer -->|"recv_pkt()"| Pkt
    Conn -->|"send_pkt()"| Pkt
    Pkt -->|"parse(mem, chain)"| Chain
    Chain -->|"belongs to"| Queue
    Pkt -->|"read/write"| Mem
```

**Diagram: Vsock Packet Processing Data Flow**

Sources: [src/vmm/src/devices/virtio/vsock/unix/muxer.rs:125-145](), [src/vmm/src/devices/virtio/vsock/packet.rs:189-216](), [src/vmm/src/devices/virtio/vsock/csm/connection.rs:108-126]()

---

## Key Implementation Entities

| Struct/Trait | Purpose | Location |
| :--- | :--- | :--- |
| `Queue` | Core VirtIO queue state and ring management. | [src/vmm/src/devices/virtio/queue.rs:200]() |
| `DescriptorChain` | Iterator over a chain of VirtIO descriptors. | [src/vmm/src/devices/virtio/queue.rs:92]() |
| `IoVecBuffer` | Safe abstraction for read-only guest buffers. | [src/vmm/src/devices/virtio/iovec.rs:41]() |
| `IoVecBufferMut` | Safe abstraction for writable guest buffers. | [src/vmm/src/devices/virtio/iovec.rs:223]() |
| `VsockPacketHeader` | C-packed representation of a vsock packet header. | [src/vmm/src/devices/virtio/vsock/packet.rs:50]() |
| `VhostUserHandleBackend` | Interface for vhost-user backend operations. | [src/vmm/src/devices/virtio/vhost_user.rs:64]() |

Sources: [src/vmm/src/devices/virtio/queue.rs](), [src/vmm/src/devices/virtio/iovec.rs](), [src/vmm/src/devices/virtio/vsock/packet.rs](), [src/vmm/src/devices/virtio/vhost_user.rs]()

---

# Page: Network Devices

# Network Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/seccomp/aarch64-unknown-linux-musl.json](resources/seccomp/aarch64-unknown-linux-musl.json)
- [resources/seccomp/x86_64-unknown-linux-musl.json](resources/seccomp/x86_64-unknown-linux-musl.json)
- [src/vmm/src/devices/virtio/balloon/device.rs](src/vmm/src/devices/virtio/balloon/device.rs)
- [src/vmm/src/devices/virtio/block/device.rs](src/vmm/src/devices/virtio/block/device.rs)
- [src/vmm/src/devices/virtio/block/vhost_user/device.rs](src/vmm/src/devices/virtio/block/vhost_user/device.rs)
- [src/vmm/src/devices/virtio/block/virtio/device.rs](src/vmm/src/devices/virtio/block/virtio/device.rs)
- [src/vmm/src/devices/virtio/device.rs](src/vmm/src/devices/virtio/device.rs)
- [src/vmm/src/devices/virtio/mem/device.rs](src/vmm/src/devices/virtio/mem/device.rs)
- [src/vmm/src/devices/virtio/mem/persist.rs](src/vmm/src/devices/virtio/mem/persist.rs)
- [src/vmm/src/devices/virtio/net/device.rs](src/vmm/src/devices/virtio/net/device.rs)
- [src/vmm/src/devices/virtio/net/mod.rs](src/vmm/src/devices/virtio/net/mod.rs)
- [src/vmm/src/devices/virtio/net/tap.rs](src/vmm/src/devices/virtio/net/tap.rs)
- [src/vmm/src/devices/virtio/pmem/device.rs](src/vmm/src/devices/virtio/pmem/device.rs)
- [src/vmm/src/devices/virtio/pmem/persist.rs](src/vmm/src/devices/virtio/pmem/persist.rs)
- [src/vmm/src/devices/virtio/rng/device.rs](src/vmm/src/devices/virtio/rng/device.rs)
- [src/vmm/src/devices/virtio/transport/mmio.rs](src/vmm/src/devices/virtio/transport/mmio.rs)
- [src/vmm/src/devices/virtio/vsock/device.rs](src/vmm/src/devices/virtio/vsock/device.rs)
- [src/vmm/src/vmm_config/mod.rs](src/vmm/src/vmm_config/mod.rs)
- [src/vmm/src/vmm_config/net.rs](src/vmm/src/vmm_config/net.rs)

</details>



## Purpose and Scope

This document describes the `virtio-net` network device implementation in Firecracker, including its configuration, TAP backend integration, rate limiting mechanisms, and internal data flow. It details how Firecracker handles Ethernet frame exchange between the guest and the host, including MTU advertisement and RX/TX buffer management.

---

## Architecture Overview

Firecracker implements `virtio-net` devices using a TAP (network tunnel) backend on the host. Each network device connects the guest to a TAP interface, enabling Layer 2 Ethernet frame exchange. The implementation includes configurable rate limiters for both receive (RX) and transmit (TX) paths to prevent resource exhaustion and provide multi-tenant isolation.

### Network Device Architecture

```mermaid
graph TB
    subgraph "Guest VM"
        GuestDriver["virtio-net Driver"]
        GuestStack["Network Stack"]
    end
    
    subgraph "VMM Device Layer"
        NetDevice["Net Struct<br/>(src/vmm/src/devices/virtio/net/device.rs)"]
        RxRateLimiter["rx_rate_limiter<br/>(RateLimiter)"]
        TxRateLimiter["tx_rate_limiter<br/>(RateLimiter)"]
        VirtioQueue["VirtIO Queues<br/>(RX_INDEX, TX_INDEX)"]
        RxBuffers["RxBuffers<br/>(src/vmm/src/devices/virtio/net/device.rs)"]
    end
    
    subgraph "Host Backend"
        TapDevice["Tap Struct<br/>(src/vmm/src/devices/virtio/net/tap.rs)"]
        HostNetwork["Host TAP Interface"]
    end
    
    subgraph "Configuration"
        NetworkInterfaceConfig["NetworkInterfaceConfig<br/>iface_id, host_dev_name"]
        NetBuilder["NetBuilder<br/>build(), create_net()"]
    end
    
    GuestDriver --> VirtioQueue
    VirtioQueue --> RxBuffers
    RxBuffers --> NetDevice
    NetDevice --> RxRateLimiter
    NetDevice --> TxRateLimiter
    NetDevice --> TapDevice
    TapDevice --> HostNetwork
    
    NetworkInterfaceConfig --> NetBuilder
    NetBuilder --> NetDevice
    
    GuestStack --> GuestDriver
```

**Sources:** [src/vmm/src/vmm_config/net.rs:20-138](), [src/vmm/src/devices/virtio/net/device.rs:113-124](), [src/vmm/src/devices/virtio/net/tap.rs:115-151]()

---

## Configuration and MTU Advertisement

### NetworkInterfaceConfig

The `NetworkInterfaceConfig` structure represents the strongly typed equivalent of the JSON body from network interface related API requests [src/vmm/src/vmm_config/net.rs:18-20]().

| Field | Type | Description |
|-------|------|-------------|
| `iface_id` | `String` | Unique identifier for the network interface [src/vmm/src/vmm_config/net.rs:22](). |
| `host_dev_name` | `String` | Host level path (name) for the guest network interface [src/vmm/src/vmm_config/net.rs:24](). |
| `guest_mac` | `Option<MacAddr>` | MAC address visible to the guest [src/vmm/src/vmm_config/net.rs:26](). |
| `mtu` | `Option<u16>` | Maximum Transmission Unit to advertise to the guest [src/vmm/src/vmm_config/net.rs:28](). |
| `rx_rate_limiter` | `Option<RateLimiterConfig>` | Rate limiter for received packets [src/vmm/src/vmm_config/net.rs:30](). |
| `tx_rate_limiter` | `Option<RateLimiterConfig>` | Rate limiter for transmitted packets [src/vmm/src/vmm_config/net.rs:32](). |

**Sources:** [src/vmm/src/vmm_config/net.rs:18-33]()

### MTU Support

Firecracker supports MTU advertisement to the guest via the `VIRTIO_NET_F_MTU` feature flag [src/vmm/src/devices/virtio/net/device.rs:25](). The MTU value is stored in the `ConfigSpace` struct at offset 10 [src/vmm/src/devices/virtio/net/device.rs:97]().

```rust
#[repr(C)]
pub struct ConfigSpace {
    pub guest_mac: MacAddr,
    // Padding fields to match the virtio_net_config layout:
    _status: u16,
    _max_virtqueue_pairs: u16,
    pub mtu: u16, // offset 10: mtu (u16, advertised via VIRTIO_NET_F_MTU)
}
```
**Sources:** [src/vmm/src/devices/virtio/net/device.rs:89-98]()

---

## NetBuilder and Device Construction

The `NetBuilder` manages the list of network devices during the microVM configuration phase [src/vmm/src/vmm_config/net.rs:81-84]().

### Key Implementation Details

- **`NetBuilder::build()`**: Validates that the requested `guest_mac` is not already in use by another interface [src/vmm/src/vmm_config/net.rs:111-125](). If the `iface_id` matches an existing device, it replaces the old configuration [src/vmm/src/vmm_config/net.rs:128-134]().
- **`NetBuilder::create_net()`**: Instantiates the `Net` struct by calling `Net::new()`. This involves opening the TAP device on the host and initializing the `RateLimiter` instances [src/vmm/src/vmm_config/net.rs:144-166]().
- **Resource Uniqueness**: `NetBuilder` maintains a internal list of `Arc<Mutex<Net>>` to track built devices [src/vmm/src/vmm_config/net.rs:83]().

**Sources:** [src/vmm/src/vmm_config/net.rs:81-176]()

---

## Implementation Details: TAP and RxBuffers

### TAP Interface Management

The `Tap` struct provides an abstraction over the Linux TAP interface. It uses the `TUNSETIFF` ioctl to create or open a named interface and enables `IFF_VNET_HDR` to allow passing VirtIO network headers between the kernel and Firecracker [src/vmm/src/devices/virtio/net/tap.rs:137-144]().

- **Header Management**: Network devices use `virtio_net_hdr_v1` [src/vmm/src/devices/virtio/net/device.rs:25](). The length is determined by `vnet_hdr_len()` [src/vmm/src/devices/virtio/net/device.rs:52-54]().
- **I/O Operations**: Data transfer uses `libc::writev` for TX and `libc::readv` for RX to avoid unnecessary memory copies [src/vmm/src/devices/virtio/net/tap.rs:184-210]().

### RX Buffer Management

The `RxBuffers` struct maintains the map of guest-provided memory for receiving frames [src/vmm/src/devices/virtio/net/device.rs:113-124]().

- **`add_buffer()`**: Appends a new `DescriptorChain` from the guest's RX queue to the internal `iovec` [src/vmm/src/devices/virtio/net/device.rs:152-165](). It verifies that the buffer size is sufficient [src/vmm/src/devices/virtio/net/device.rs:159-162]().
- **`mark_used()`**: Updates the used ring of the VirtIO queue after data has been written into the buffers, indicating to the guest that new packets are available [src/vmm/src/devices/virtio/net/device.rs:180-191]().

**Sources:** [src/vmm/src/devices/virtio/net/device.rs:113-191](), [src/vmm/src/devices/virtio/net/tap.rs:115-210]()

---

## Rate Limiting Mechanism

Network devices support independent rate limiting for RX and TX paths using a token bucket algorithm provided by the `RateLimiter` crate [src/vmm/src/devices/virtio/net/device.rs:45]().

### I/O Throttling Flow

```mermaid
sequenceDiagram
    participant Tap as "Host TAP"
    participant Net as "Net Device"
    participant RL as "RateLimiter"
    participant Queue as "VirtIO Queue"

    Note over Net,RL: RX Path Example
    Tap->>Net: Packet Available
    Net->>RL: consume(bytes, ops)
    alt Budget Available
        RL-->>Net: Allowed
        Net->>Queue: Push to Guest
    else Throttled
        RL-->>Net: Denied
        Net->>Net: Register TimerFd
        Note right of Net: Stop processing until refill
    end
```

The `RateLimiter` consumes tokens for both the number of operations (`TokenType::Ops`) and the number of bytes (`TokenType::Bytes`) [src/vmm/src/devices/virtio/rng/device.rs:101-110](). If a request exceeds the current budget, the device stops processing the queue and sets a `TimerFd` to wake up once the bucket has refilled.

**Sources:** [src/vmm/src/devices/virtio/net/device.rs:45](), [src/vmm/src/vmm_config/net.rs:30-32](), [src/vmm/src/devices/virtio/rng/device.rs:101-110]()

---

## Seccomp Filtering

The network device requires specific system calls to interact with the host TAP backend. These are strictly enforced by the VMM seccomp filters.

| Syscall | Purpose |
|---------|---------|
| `readv` | Reading multiple descriptors from TAP into guest memory [resources/seccomp/x86_64-unknown-linux-musl.json:39-41]() |
| `writev` | Writing guest descriptor chains to the TAP device [resources/seccomp/x86_64-unknown-linux-musl.json:35-37]() |

**Sources:** [resources/seccomp/x86_64-unknown-linux-musl.json:35-41](), [resources/seccomp/aarch64-unknown-linux-musl.json:35-41]()

---

# Page: Block Devices

# Block Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/devices/virtio/balloon/device.rs](src/vmm/src/devices/virtio/balloon/device.rs)
- [src/vmm/src/devices/virtio/block/device.rs](src/vmm/src/devices/virtio/block/device.rs)
- [src/vmm/src/devices/virtio/block/vhost_user/device.rs](src/vmm/src/devices/virtio/block/vhost_user/device.rs)
- [src/vmm/src/devices/virtio/block/virtio/device.rs](src/vmm/src/devices/virtio/block/virtio/device.rs)
- [src/vmm/src/devices/virtio/device.rs](src/vmm/src/devices/virtio/device.rs)
- [src/vmm/src/devices/virtio/mem/device.rs](src/vmm/src/devices/virtio/mem/device.rs)
- [src/vmm/src/devices/virtio/mem/persist.rs](src/vmm/src/devices/virtio/mem/persist.rs)
- [src/vmm/src/devices/virtio/net/device.rs](src/vmm/src/devices/virtio/net/device.rs)
- [src/vmm/src/devices/virtio/pmem/device.rs](src/vmm/src/devices/virtio/pmem/device.rs)
- [src/vmm/src/devices/virtio/pmem/persist.rs](src/vmm/src/devices/virtio/pmem/persist.rs)
- [src/vmm/src/devices/virtio/rng/device.rs](src/vmm/src/devices/virtio/rng/device.rs)
- [src/vmm/src/devices/virtio/transport/mmio.rs](src/vmm/src/devices/virtio/transport/mmio.rs)
- [src/vmm/src/devices/virtio/vsock/device.rs](src/vmm/src/devices/virtio/vsock/device.rs)
- [src/vmm/src/io_uring/mod.rs](src/vmm/src/io_uring/mod.rs)
- [src/vmm/src/io_uring/operation/cqe.rs](src/vmm/src/io_uring/operation/cqe.rs)
- [src/vmm/src/io_uring/operation/mod.rs](src/vmm/src/io_uring/operation/mod.rs)
- [src/vmm/src/io_uring/operation/sqe.rs](src/vmm/src/io_uring/operation/sqe.rs)
- [src/vmm/src/io_uring/probe.rs](src/vmm/src/io_uring/probe.rs)
- [src/vmm/src/io_uring/queue/completion.rs](src/vmm/src/io_uring/queue/completion.rs)
- [src/vmm/src/io_uring/queue/submission.rs](src/vmm/src/io_uring/queue/submission.rs)
- [src/vmm/src/io_uring/restriction.rs](src/vmm/src/io_uring/restriction.rs)
- [src/vmm/tests/devices.rs](src/vmm/tests/devices.rs)
- [src/vmm/tests/io_uring.rs](src/vmm/tests/io_uring.rs)
- [tests/framework/utils_drive.py](tests/framework/utils_drive.py)
- [tests/host_tools/cpu_load.py](tests/host_tools/cpu_load.py)
- [tests/host_tools/metrics.py](tests/host_tools/metrics.py)
- [tests/integration_tests/functional/test_drive_vhost_user.py](tests/integration_tests/functional/test_drive_vhost_user.py)
- [tests/integration_tests/functional/test_drive_virtio.py](tests/integration_tests/functional/test_drive_virtio.py)
- [tests/integration_tests/performance/test_vhost_user_metrics.py](tests/integration_tests/performance/test_vhost_user_metrics.py)

</details>



This document covers Firecracker's block device implementations, including both VirtIO and vhost-user variants. Block devices provide virtual storage to guest VMs through emulation of VirtIO block devices. For network device implementations, see [Network Devices](4.3.2), and for other VirtIO device types, see [Vsock and Other Devices](4.3.4).

## Block Device Architecture

Firecracker supports two types of block devices: native VirtIO block devices that handle I/O directly within the VMM process, and vhost-user block devices that delegate I/O operations to external backend processes. The `Block` enum [src/vmm/src/devices/virtio/block/device.rs:26-29]() serves as the common interface.

Firecracker recently added support for advanced VirtIO features including `VIRTIO_BLK_F_BLK_SIZE` and `VIRTIO_BLK_F_TOPOLOGY` [src/vmm/src/devices/virtio/block/virtio/device.rs:31-34](). These allow the guest to optimize I/O by understanding the physical and logical block characteristics of the host storage.

```mermaid
graph TB
    subgraph "Block Device Interface [src/vmm/src/devices/virtio/block/device.rs]"
        BlockEnum["Block enum"]
        BlockEnum -->|"Virtio variant"| VirtioBlock["VirtioBlock"]
        BlockEnum -->|"VhostUser variant"| VhostUserBlock["VhostUserBlock"]
    end
    
    subgraph "VirtIO Implementation [src/vmm/src/devices/virtio/block/virtio/device.rs]"
        VirtioBlock --> DiskProperties["DiskProperties"]
        VirtioBlock --> FileEngine["FileEngine"]
        VirtioBlock --> RateLimiter["RateLimiter"]
        DiskProperties --> HostFile["Host backing file"]
    end
    
    subgraph "Vhost-User Implementation [src/vmm/src/devices/virtio/block/vhost_user/device.rs]"  
        VhostUserBlock --> VhostHandle["VhostUserHandleImpl"]
        VhostUserBlock --> UnixSocket["Unix socket"]
        VhostHandle --> BackendProcess["External backend process"]
    end
    
    subgraph "Guest Interface [src/vmm/src/devices/virtio/queue.rs]"
        VirtioQueue["Queue"] --> BlockEnum
        GuestDriver["Guest block driver"] --> VirtioQueue
    end
```

Sources: [src/vmm/src/devices/virtio/block/device.rs:26-32](), [src/vmm/src/devices/virtio/block/virtio/device.rs:244-269](), [src/vmm/src/devices/virtio/block/vhost_user/device.rs:112-135](), [src/vmm/src/devices/virtio/queue.rs:199-215]()

## VirtIO Block Device Implementation

The `VirtioBlock` struct in [src/vmm/src/devices/virtio/block/virtio/device.rs]() implements native block device functionality. It handles I/O requests directly by reading from and writing to backing files on the host filesystem using a `FileEngine`.

### Core Structure

```mermaid
graph TB
    subgraph "VirtioBlock struct components [src/vmm/src/devices/virtio/block/virtio/device.rs]"
        VirtioBlock["VirtioBlock"]
        VirtioBlock --> id["id: String"]
        VirtioBlock --> DiskProps["disk: DiskProperties"]
        VirtioBlock --> ConfigSpace["config_space: ConfigSpace"]
        VirtioBlock --> Queues["queues: Vec<Queue>"]
        VirtioBlock --> QueueEvents["queue_evts: Vec<EventFd>"]
        VirtioBlock --> DevState["device_state: DeviceState"]
        VirtioBlock --> RateLimit["rate_limiter: RateLimiter"]
        
        DiskProps --> FilePath["file_path: String"]
        DiskProps --> FileEngine["file_engine: FileEngine"]
        DiskProps --> NSectors["nsectors: u64"]
        DiskProps --> ImageId["image_id: [u8; 20]"]
        
        ConfigSpace --> Capacity["capacity: u64"]
    end
```

Sources: [src/vmm/src/devices/virtio/block/virtio/device.rs:244-269](), [src/vmm/src/devices/virtio/block/virtio/device.rs:56-61](), [src/vmm/src/devices/virtio/block/virtio/device.rs:164-166]()

### File Engine Types

The block device supports two I/O processing modes through the `FileEngine` abstraction:

| Engine Type | Implementation | Use Case | Performance Characteristics |
|-------------|----------------|----------|----------------------------|
| `FileEngineType::Sync` | Blocking system calls | Default mode, stable | Simpler code path, thread blocking on I/O |
| `FileEngineType::Async` | `io_uring`-based | High-throughput scenarios | Non-blocking, kernel polling, higher CPU efficiency |

The engine type is specified via the `FileEngineType` enum [src/vmm/src/devices/virtio/block/virtio/device.rs:46-52]() and determines the execution path for operations like `read`, `write`, and `flush`. Firecracker ensures `io_uring` support by checking for required opcodes [src/vmm/src/io_uring/mod.rs:29]().

Sources: [src/vmm/src/devices/virtio/block/virtio/device.rs:46-52](), [src/vmm/src/io_uring/mod.rs:29]()

### Request Processing Flow

Block I/O requests are processed through `process_virtio_queues()`, which iterates over available descriptor chains [src/vmm/src/devices/virtio/block/virtio/device.rs:361-365]():

```mermaid
sequenceDiagram
    participant EventLoop as "EventManager"
    participant Device as "VirtioBlock"
    participant Queue as "Queue"
    participant RateLimit as "RateLimiter"
    participant FileEng as "FileEngine"
    participant Host as "Host File"
    
    EventLoop->>Device: process_virtio_queues()
    Device->>Queue: pop()
    Queue-->>Device: DescriptorChain
    
    Device->>Device: parse_request(mem, head)
    Note over Device: Creates VirtioBlockRequest
    
    Device->>RateLimit: consume(bytes, Ops/Bytes tokens)
    alt Rate limited
        RateLimit-->>Device: false
        Device->>Queue: undo_pop()
        Note over Device: Request left in queue
    else Tokens available
        RateLimit-->>Device: true
        Device->>FileEng: read()/write()/flush()
        
        alt FileEngine::Async
            FileEng->>Host: io_uring submit
            FileEng-->>Device: Submitted
        else FileEngine::Sync
            FileEng->>Host: pread/pwrite/fsync
            Host-->>FileEng: Immediate return
            FileEng-->>Device: Executed
        end
        
        Device->>Queue: add_used(index, bytes)
        Device->>Device: signal_used_queue()
    end
```

Sources: [src/vmm/src/devices/virtio/block/virtio/device.rs:361-420](), [src/vmm/src/devices/virtio/block/device.rs:83-88]()

## Live Updates and Configuration

Firecracker supports live updates to block devices via the `PATCH /drives` API endpoint. This allows changing the backing file or updating rate limiter settings without restarting the microVM.

### Update Disk Image
The `update_disk_image` method [src/vmm/src/devices/virtio/block/device.rs:53-60]() allows switching the host file backing a VirtIO block device. This triggers `DiskProperties::update` [src/vmm/src/devices/virtio/block/virtio/device.rs:112-128](), which opens the new file, validates its size, and updates the `FileEngine` to point to the new file descriptor.

### Block Caching Strategies
Caching is configured via `CacheType` [src/vmm/src/devices/virtio/block/vhost_user/device.rs:127]():
*   **Writeback**: Advertises `VIRTIO_BLK_F_FLUSH` [src/vmm/src/devices/virtio/block/vhost_user/device.rs:170](). The guest is responsible for sending flush requests to ensure data persistence.
*   **Unsafe**: Flushes from the guest are ignored or not advertised, improving performance at the risk of data loss on host failure.

Sources: [src/vmm/src/devices/virtio/block/device.rs:53-75](), [src/vmm/src/devices/virtio/block/virtio/device.rs:112-128](), [src/vmm/src/devices/virtio/block/vhost_user/device.rs:169-171]()

## Vhost-User Block Device Implementation  

The `VhostUserBlock` struct delegates I/O to external backends using the vhost-user protocol over a Unix socket. The implementation uses a `VhostUserHandleImpl` [src/vmm/src/devices/virtio/block/vhost_user/device.rs:132]() to manage the protocol frontend. Firecracker can interact with external backends like QEMU or Crosvm for vhost-user-blk [tests/framework/utils_drive.py:20-25]().

```mermaid
graph TB
    subgraph "VhostUserBlock Components [src/vmm/src/devices/virtio/block/vhost_user/device.rs]"
        VhostUserStruct["VhostUserBlockImpl"]
        VhostUserStruct --> VhostHandle["vu_handle: VhostUserHandleImpl"]
        VhostUserStruct --> DeviceQueues["queues: Vec<Queue>"]
        VhostUserStruct --> ConfigSpace["config_space: Vec<u8>"]
    end
    
    subgraph "Vhost-User Protocol [src/vmm/src/devices/virtio/vhost_user.rs]"
        VhostHandle --> Frontend["Frontend"]
        Frontend --> UnixSocket["Unix domain socket"]
    end
```

Sources: [src/vmm/src/devices/virtio/block/vhost_user/device.rs:112-135](), [src/vmm/src/devices/virtio/block/device.rs:28](), [tests/framework/utils_drive.py:20-25]()

## Device Hotplugging

Firecracker supports VirtIO device hotplugging and hot-unplugging. Block devices can be added after the VM has started or removed via `DELETE` requests. The `MmioTransport` [src/vmm/src/devices/virtio/transport/mmio.rs:53]() manages the interaction between the VMM and the guest driver for these events, including signaling interrupts for configuration changes via `VirtioInterruptType::Config` [src/vmm/src/devices/virtio/transport/mmio.rs:30]().

Sources: [src/vmm/src/devices/virtio/transport/mmio.rs:53-86](), [src/vmm/src/devices/virtio/device.rs:188-192](), [src/vmm/src/devices/virtio/transport/mmio.rs:30]()

## Persistence and Snapshots

Block devices support serialization for snapshot functionality. The `Block` enum implements `VirtioDevice`, which includes `prepare_save()` [src/vmm/src/devices/virtio/block/device.rs:224-229]().

| Device Type | Snapshot Support | State Tracked |
|-------------|------------------|---------------|
| `VirtioBlock` | Full | Queue state, `DiskProperties`, `RateLimiter` |
| `VhostUserBlock` | Partial | Protocol features, config space |

Sources: [src/vmm/src/devices/virtio/block/device.rs:210-216](), [src/vmm/src/devices/virtio/block/device.rs:224-230]()

---

# Page: Vsock and Other Devices

# Vsock and Other Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/memory-hotplug.md](docs/memory-hotplug.md)
- [src/firecracker/src/api_server/request/hotplug/memory.rs](src/firecracker/src/api_server/request/hotplug/memory.rs)
- [src/vmm/src/devices/legacy/rtc_pl031.rs](src/vmm/src/devices/legacy/rtc_pl031.rs)
- [src/vmm/src/devices/legacy/serial.rs](src/vmm/src/devices/legacy/serial.rs)
- [src/vmm/src/devices/virtio/balloon/device.rs](src/vmm/src/devices/virtio/balloon/device.rs)
- [src/vmm/src/devices/virtio/block/device.rs](src/vmm/src/devices/virtio/block/device.rs)
- [src/vmm/src/devices/virtio/block/vhost_user/device.rs](src/vmm/src/devices/virtio/block/vhost_user/device.rs)
- [src/vmm/src/devices/virtio/block/virtio/device.rs](src/vmm/src/devices/virtio/block/virtio/device.rs)
- [src/vmm/src/devices/virtio/device.rs](src/vmm/src/devices/virtio/device.rs)
- [src/vmm/src/devices/virtio/iovec.rs](src/vmm/src/devices/virtio/iovec.rs)
- [src/vmm/src/devices/virtio/mem/device.rs](src/vmm/src/devices/virtio/mem/device.rs)
- [src/vmm/src/devices/virtio/mem/metrics.rs](src/vmm/src/devices/virtio/mem/metrics.rs)
- [src/vmm/src/devices/virtio/mem/mod.rs](src/vmm/src/devices/virtio/mem/mod.rs)
- [src/vmm/src/devices/virtio/mem/persist.rs](src/vmm/src/devices/virtio/mem/persist.rs)
- [src/vmm/src/devices/virtio/mem/request.rs](src/vmm/src/devices/virtio/mem/request.rs)
- [src/vmm/src/devices/virtio/net/device.rs](src/vmm/src/devices/virtio/net/device.rs)
- [src/vmm/src/devices/virtio/pmem/device.rs](src/vmm/src/devices/virtio/pmem/device.rs)
- [src/vmm/src/devices/virtio/pmem/persist.rs](src/vmm/src/devices/virtio/pmem/persist.rs)
- [src/vmm/src/devices/virtio/rng/device.rs](src/vmm/src/devices/virtio/rng/device.rs)
- [src/vmm/src/devices/virtio/transport/mmio.rs](src/vmm/src/devices/virtio/transport/mmio.rs)
- [src/vmm/src/devices/virtio/vsock/csm/connection.rs](src/vmm/src/devices/virtio/vsock/csm/connection.rs)
- [src/vmm/src/devices/virtio/vsock/csm/txbuf.rs](src/vmm/src/devices/virtio/vsock/csm/txbuf.rs)
- [src/vmm/src/devices/virtio/vsock/device.rs](src/vmm/src/devices/virtio/vsock/device.rs)
- [src/vmm/src/devices/virtio/vsock/event_handler.rs](src/vmm/src/devices/virtio/vsock/event_handler.rs)
- [src/vmm/src/devices/virtio/vsock/mod.rs](src/vmm/src/devices/virtio/vsock/mod.rs)
- [src/vmm/src/devices/virtio/vsock/packet.rs](src/vmm/src/devices/virtio/vsock/packet.rs)
- [src/vmm/src/devices/virtio/vsock/test_utils.rs](src/vmm/src/devices/virtio/vsock/test_utils.rs)
- [src/vmm/src/devices/virtio/vsock/unix/muxer.rs](src/vmm/src/devices/virtio/vsock/unix/muxer.rs)
- [src/vmm/src/utils/mod.rs](src/vmm/src/utils/mod.rs)
- [src/vmm/src/vmm_config/memory_hotplug.rs](src/vmm/src/vmm_config/memory_hotplug.rs)
- [tests/host_tools/vmclock-abi.h](tests/host_tools/vmclock-abi.h)
- [tests/host_tools/vmclock.c](tests/host_tools/vmclock.c)
- [tests/integration_tests/functional/test_vmclock.py](tests/integration_tests/functional/test_vmclock.py)

</details>



## Purpose and Scope

This page documents the Vsock device, Balloon device, Memory Hotplug (`virtio-mem`), Entropy (RNG) device, Persistent Memory (`virtio-pmem`), and legacy devices implemented in Firecracker. For network devices, see [Network Devices](4.3.2). For block devices, see [Block Devices](4.3.3). For general VirtIO framework concepts, see [VirtIO Device Framework](4.3).

This page covers:
- **Vsock device**: AF_VSOCK communication between guest and host via Unix domain sockets, including throughput optimizations and UDS path overriding.
- **Balloon device**: Dynamic memory reclamation from the guest via PFN reporting.
- **Virtio-mem**: Memory hotplugging and resizing support using KVM memory slots.
- **Entropy (RNG) device**: Cryptographically secure random data for guests with rate limiting.
- **Virtio-pmem**: Persistent memory support with rate limiting and RAII-based memory slot management.
- **Legacy Devices**: Serial (UART) with rate limiting and i8042 (keyboard controller).
- **ACPI Devices**: VMGenID and VMClock for guest time and state management.
- **Virtio Reset**: Support for `VIRTIO_F_VERSION_1` compliant device resets.

---

## Vsock Device

### Overview

The Vsock device bridges guest `AF_VSOCK` sockets to host `AF_UNIX` sockets. It implements the `virtio-vsock` specification to enable high-performance communication between the microVM and host processes.

**Device ID**: `VSOCK_DEV_ID = "vsock"` [src/vmm/src/devices/virtio/vsock/mod.rs:41]()  
**Queues**: 
- `RXQ_INDEX = 0`: Host-to-guest data [src/vmm/src/devices/virtio/vsock/device.rs:44]()
- `TXQ_INDEX = 1`: Guest-to-host data [src/vmm/src/devices/virtio/vsock/device.rs:45]()
- `EVQ_INDEX = 2`: Event notifications [src/vmm/src/devices/virtio/vsock/device.rs:46]()

### Architecture and Data Flow

The `Vsock` device relies on a `VsockBackend` (typically `VsockUnixBackend`) to handle the host-side Unix Domain Sockets (UDS). The `VsockMuxer` within the backend handles the mapping between CID/Port pairs and host FDs.

**Vsock Code Entity Space**
```mermaid
graph TB
    subgraph "Vsock[B]" ["Vsock<B: VsockBackend>"]
        BACKEND["backend: B (VsockUnixBackend)"]
        QUEUES["queues: Vec<VirtQueue>"]
        EVT_FD["activate_evt: EventFd"]
        RX_PKT["rx_packet: VsockPacketRx"]
        TX_PKT["tx_packet: VsockPacketTx"]
    end

    subgraph "VsockUnixBackend" ["VsockUnixBackend"]
        MUXER["muxer: VsockMuxer"]
    end

    subgraph "VsockMuxer" ["VsockMuxer"]
        CONN_MAP["conn_map: HashMap<ConnMapKey, MuxerConnection>"]
        RX_Q["rxq: MuxerRxQ"]
        LISTENER_MAP["listener_map: HashMap<RawFd, EpollListener>"]
    end

    subgraph "Packet Handling" ["Vsock Packet Objects"]
        VP_TX["VsockPacketTx"]
        VP_RX["VsockPacketRx"]
    end

    BACKEND --> MUXER
    MUXER --> CONN_MAP
    MUXER --> RX_Q
    MUXER --> LISTENER_MAP
    VP_TX -- "parse()" --> BACKEND
    BACKEND -- "recv_pkt()" --> VP_RX
```
Sources: [src/vmm/src/devices/virtio/vsock/device.rs:62-82](), [src/vmm/src/devices/virtio/vsock/packet.rs:189-197](), [src/vmm/src/devices/virtio/vsock/unix/muxer.rs:84-117]()

### Multiplexing and Connection State
The `VsockMuxer` manages multiple concurrent connections using a `ConnMapKey` (local_port, peer_port) [src/vmm/src/devices/virtio/vsock/unix/muxer.rs:53-57](). It uses a nested epoll loop to route events between the host Unix sockets and the VirtIO queues. Host-initiated connections are accepted via a `UnixListener` [src/vmm/src/devices/virtio/vsock/unix/muxer.rs:98-99]().

**Key Functions**:
- `Vsock::process_rx()`: Fetches data from the backend into `VsockPacketRx` and places it into guest RX buffers. It includes an optimization that drains the backend stream as much as possible to fill guest buffers [src/vmm/src/devices/virtio/vsock/device.rs:160-207]().
- `Vsock::process_tx()`: Iterates through the TX queue, parses `VsockPacketTx` from guest memory, and forwards it to the backend [src/vmm/src/devices/virtio/vsock/device.rs:209-259]().
- `VsockPacketTx::parse()`: Validates descriptor chains and populates the header [src/vmm/src/devices/virtio/vsock/packet.rs:212-250]().
- `handle_txq_event()`: Triggered by the EventManager when the guest writes to the TX queue [src/vmm/src/devices/virtio/vsock/event_handler.rs:69-93]().

### Snapshot Restore and UDS Path Overriding
On snapshot restore, the `Vsock` device state is restored. Firecracker supports persisting the vsock configuration and state, including the backend's UDS path. During restoration, the UDS path can be updated to reflect the new environment on the host [src/vmm/src/devices/virtio/vsock/persist.rs:1-100](). To ensure correctness after pause/resume, the device includes a fix for the RX path to correctly resume processing pending packets [src/vmm/src/devices/virtio/vsock/device.rs:160-164]().

---

## Balloon Device

### Overview
The VirtIO balloon device allows the VMM to reclaim memory from the guest (inflation) or return it (deflation). It works by having the guest driver allocate pages and provide their addresses to the VMM.

**Queue Indices**:
- `INFLATE_INDEX = 0` [src/vmm/src/devices/virtio/balloon/mod.rs:18]()
- `DEFLATE_INDEX = 1` [src/vmm/src/devices/virtio/balloon/mod.rs:19]()
- `STATS_INDEX = 2` [src/vmm/src/devices/virtio/balloon/mod.rs:20]()

### Implementation Details
When the balloon inflates, the VMM receives Page Frame Numbers (PFNs) from the guest via the inflate queue. Firecracker uses `madvise(MADV_DONTNEED)` on the corresponding host memory to release the physical pages back to the host OS. The device supports `deflate_on_oom`, allowing the guest to reclaim ballooned memory under pressure [src/vmm/src/devices/virtio/balloon/device.rs:133-140]().

**Key Functions**:
- `Balloon::process_stats()`: Updates memory statistics if `VIRTIO_BALLOON_F_STATS_VQ` is enabled. Firecracker caps the stats descriptor length to `MAX_STATS_DESC_LEN` (calculated from `MAX_STATS_TAGS = 256`) to prevent unbounded iteration [src/vmm/src/devices/virtio/balloon/device.rs:47-51]().
- `compact_page_frame_numbers()`: Optimizes memory operations by grouping contiguous PFNs [src/vmm/src/devices/virtio/balloon/util.rs:16]().

Sources: [src/vmm/src/devices/virtio/balloon/device.rs:67-71](), [src/vmm/src/devices/virtio/balloon/device.rs:149-185]()

---

## Memory Hotplug (Virtio-mem)

### Overview
`virtio-mem` provides a flexible memory hotplug mechanism. It manages a large guest memory region divided into small blocks that can be plugged/unplugged dynamically.

**Device Structure**: `VirtioMem` [src/vmm/src/devices/virtio/mem/device.rs:78-95]()  
**State Tracking**: Uses a `BitVec` named `plugged_blocks` to track which memory segments are currently available to the guest [src/vmm/src/devices/virtio/mem/device.rs:93]().

### Request Processing
The guest sends requests via the `MEM_QUEUE` (index 0). Supported requests include `PLUG`, `UNPLUG`, and `UNPLUG ALL`. Firecracker updates the KVM memory slots dynamically to reflect the plugged state [src/vmm/src/devices/virtio/mem/device.rs:22-26]().

**Virtio-mem Interaction**
```mermaid
sequenceDiagram
    participant Guest as Guest Virtio-mem Driver
    participant VMM as VirtioMem Device
    participant KVM as KVM Kernel Module

    Guest->>VMM: VIRTIO_MEM_REQ_PLUG (Range)
    Note over VMM: Update plugged_blocks BitVec
    VMM->>KVM: KVM_SET_USER_MEMORY_REGION (Update Slot)
    VMM-->>Guest: VIRTIO_MEM_RESP_ACK
```
Sources: [src/vmm/src/devices/virtio/mem/device.rs:113-140](), [src/vmm/src/devices/virtio/mem/request.rs:10-50]()

---

## Entropy Device (Virtio-rng)

### Overview
The `Entropy` device provides high-quality random numbers to the guest, sourced from the host's entropy pool using `aws_lc_rs::rand`.

**Implementation**: The device fills guest-provided buffers with random bytes. To keep host memory usage bounded, it caps the per-request allocation to `MAX_ENTROPY_BYTES` (64 KiB) [src/vmm/src/devices/virtio/rng/device.rs:35]().
**Rate Limiting**: It includes a `RateLimiter` to prevent a guest from exhausting host entropy or consuming excessive CPU [src/vmm/src/devices/virtio/rng/device.rs:62]().

**Key Function**:
- `Entropy::process_entropy_queue()`: Pops descriptors, applies rate limiting, and calls `handle_one()` to fill buffers [src/vmm/src/devices/virtio/rng/device.rs:139-178]().

Sources: [src/vmm/src/devices/virtio/rng/device.rs:50-65](), [src/vmm/src/devices/virtio/rng/device.rs:118-137]()

---

## Persistent Memory (Virtio-pmem)

### Overview
`VirtioPmem` provides a memory-mapped file to the guest as a persistent memory device.

**Device Structure**: `Pmem` [src/vmm/src/devices/virtio/pmem/device.rs:211-228]()  
**Mechanism**: The host file is mmap'd into the guest's physical address space via `PmemMmap` [src/vmm/src/devices/virtio/pmem/device.rs:172-176](). The guest uses the virtio-pmem protocol primarily for flush operations (`VIRTIO_PMEM_REQ_TYPE_FLUSH`) to ensure data persistence [src/vmm/src/devices/virtio/pmem/device.rs:66]().

**Memory Mapping and RAII**:
- `GuestPmemRegion`: RAII wrapper for guest address allocation in the `past_mmio64` range [src/vmm/src/devices/virtio/pmem/device.rs:84-88]().
- `KvmMemSlot`: RAII wrapper that manages the KVM user memory region for the pmem device via `set_user_memory_region` [src/vmm/src/devices/virtio/pmem/device.rs:126-155]().
- `RateLimiter`: Throttles flush requests to prevent I/O storms [src/vmm/src/devices/virtio/pmem/device.rs:225]().

Sources: [src/vmm/src/devices/virtio/pmem/device.rs:91-104](), [src/vmm/src/devices/virtio/pmem/device.rs:132-154]()

---

## ACPI Devices (VMGenID and VMClock)

### VMGenID
The VM Generation ID device provides a unique 128-bit identifier to the guest. This ID changes whenever the VM is restored from a snapshot, allowing the guest to detect "time-travel" or cloning events.

### VMClock
The `VmClock` device provides the guest with precise host clock information (UTC, TAI, Leap Seconds), helping to mitigate clock drift after a VM is paused or restored. It is implemented as an ACPI device and verified via functional tests [tests/integration_tests/functional/test_vmclock.py:1-50]().

---

## Legacy Devices

### Serial (UART)
Implements a standard 16550A UART.
- **Implementation**: `SerialWrapper` wraps the `vm_superio::Serial` implementation [src/vmm/src/devices/legacy/serial.rs:190-195]().
- **Rate Limiting**: Supports bandwidth throttling for serial output via `TokenBucket` to prevent log flooding [src/vmm/src/devices/legacy/serial.rs:138-142]().

### Keyboard Controller (i8042)
Minimal i8042 device used primarily for guest-initiated resets via the reset register [src/vmm/src/devices/legacy/i8042.rs:16]().

---

## Virtio Device Reset Support

Firecracker supports the standard VirtIO device reset mechanism. When a driver writes 0 to the `DeviceStatus` register, the transport calls the `VirtioDevice::reset()` method [src/vmm/src/devices/virtio/transport/mmio.rs:183-187]().

**Reset Logic**:
1. The transport calls `VirtioDevice::reset()`.
2. The device implementation (e.g., `Block`, `Net`, `Vsock`) performs backend-specific cleanup.
3. If successful, the transport resets its internal state (features, queues) [src/vmm/src/devices/virtio/transport/mmio.rs:144-156]().

---

## Helper Structures: IoVecBuffer

VirtIO devices use `IoVecBuffer` and `IoVecBufferMut` to manage scattered guest memory buffers efficiently without unnecessary copying.

- `IoVecBuffer`: A wrapper around `Vec<libc::iovec>` used for `readv`/`writev` [src/vmm/src/devices/virtio/iovec.rs:41-46]().
- `load_descriptor_chain()`: Populates the `iovec` array from a VirtIO `DescriptorChain` by mapping guest addresses to host pointers using `get_slice` and `ptr_guard_mut` [src/vmm/src/devices/virtio/iovec.rs:58-92]().
- `IoVecBufferMut`: Similar to `IoVecBuffer` but for writable guest memory, used extensively in `RxBuffers` for networking [src/vmm/src/devices/virtio/net/device.rs:112-123]().

Sources: [src/vmm/src/devices/virtio/iovec.rs:19-32](), [src/vmm/src/devices/virtio/vsock/packet.rs:189-197]()

---

# Page: Device Persistence

# Device Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/devices/virtio/balloon/mod.rs](src/vmm/src/devices/virtio/balloon/mod.rs)
- [src/vmm/src/devices/virtio/balloon/persist.rs](src/vmm/src/devices/virtio/balloon/persist.rs)
- [src/vmm/src/devices/virtio/block/mod.rs](src/vmm/src/devices/virtio/block/mod.rs)
- [src/vmm/src/devices/virtio/block/persist.rs](src/vmm/src/devices/virtio/block/persist.rs)
- [src/vmm/src/devices/virtio/block/virtio/persist.rs](src/vmm/src/devices/virtio/block/virtio/persist.rs)
- [src/vmm/src/devices/virtio/block/virtio/test_utils.rs](src/vmm/src/devices/virtio/block/virtio/test_utils.rs)
- [src/vmm/src/devices/virtio/iov_deque.rs](src/vmm/src/devices/virtio/iov_deque.rs)
- [src/vmm/src/devices/virtio/mod.rs](src/vmm/src/devices/virtio/mod.rs)
- [src/vmm/src/devices/virtio/net/persist.rs](src/vmm/src/devices/virtio/net/persist.rs)
- [src/vmm/src/devices/virtio/persist.rs](src/vmm/src/devices/virtio/persist.rs)
- [src/vmm/src/devices/virtio/rng/persist.rs](src/vmm/src/devices/virtio/rng/persist.rs)
- [src/vmm/src/devices/virtio/vsock/persist.rs](src/vmm/src/devices/virtio/vsock/persist.rs)
- [src/vmm/src/vmm_config/balloon.rs](src/vmm/src/vmm_config/balloon.rs)
- [src/vmm/src/vmm_config/vsock.rs](src/vmm/src/vmm_config/vsock.rs)

</details>



Device persistence enables Firecracker microVMs to save and restore the complete state of all virtual devices, supporting snapshot/restore operations for live migration, fast startup, and disaster recovery. This document describes the architecture and implementation of device state serialization/deserialization.

For information about the overall snapshot system including memory and vCPU state, see [Snapshot System](#5). For details about specific VirtIO device implementations, see [VirtIO Device Framework](#4.3).

## Overview

Device persistence in Firecracker is built around the `Persist` trait, which provides a generic interface for saving and restoring device state. Each virtual device implements this trait to serialize its configuration, runtime state, and queue state into a format that can be written to disk and later restored in a different Firecracker process.

**Key Characteristics:**
- **Serialization-based**: Uses binary serialization of state structures via the `bitcode` crate [src/vmm/src/devices/virtio/net/persist.rs:158-158]().
- **Type-safe**: Each device type has its own strongly-typed state structure (e.g., `NetState` [src/vmm/src/devices/virtio/net/persist.rs:36-45](), `BalloonState` [src/vmm/src/devices/virtio/balloon/persist.rs:99-106](), `VsockState` [src/vmm/src/devices/virtio/vsock/persist.rs:18-24](), `VirtioBlockState` [src/vmm/src/devices/virtio/block/virtio/persist.rs:55-66]()).
- **Transport-aware**: Captures both device-specific state and transport-specific state (e.g., `MmioTransportState` [src/vmm/src/devices/virtio/persist.rs:195-204]()).
- **Manager Integration**: The `DeviceManager` coordinates the persistence of both MMIO and legacy devices.

Sources: [src/vmm/src/devices/virtio/net/persist.rs:36-45](), [src/vmm/src/devices/virtio/balloon/persist.rs:99-106](), [src/vmm/src/devices/virtio/vsock/persist.rs:18-24](), [src/vmm/src/devices/virtio/persist.rs:195-204](), [src/vmm/src/devices/virtio/block/virtio/persist.rs:55-66]()

## The Persist Trait

The `Persist` trait is the core abstraction for device state management. It defines how a device transforms itself into a serializable `State` and how it is reconstructed using `ConstructorArgs` [src/vmm/src/devices/virtio/persist.rs:18-18]().

Title: Persist Trait and Implementations
```mermaid
classDiagram
    class Persist {
        <<trait>>
        +type State
        +type ConstructorArgs
        +type Error
        +save() State
        +restore(args, state) Result~Self, Error~
    }
    
    class Net {
        +save() NetState
        +restore(NetConstructorArgs, NetState)
    }
    
    class Balloon {
        +save() BalloonState
        +restore(BalloonConstructorArgs, BalloonState)
    }
    
    class Vsock {
        +save() VsockFrontendState
        +restore(VsockConstructorArgs, VsockFrontendState)
    }

    class VirtioBlock {
        +save() VirtioBlockState
        +restore(BlockConstructorArgs, VirtioBlockState)
    }

    Persist <|-- Net
    Persist <|-- Balloon
    Persist <|-- Vsock
    Persist <|-- VirtioBlock
```

**Trait Components:**
- `State`: Associated type defining the serializable state structure (must implement `Serialize` and `Deserialize`).
- `ConstructorArgs`: Arguments needed to reconstruct the device from state, typically including a pointer to guest memory (`GuestMemoryMmap`) [src/vmm/src/devices/virtio/net/persist.rs:49-54](), [src/vmm/src/devices/virtio/block/persist.rs:28-30]().
- `Error`: Device-specific error type for persistence operations (e.g., `NetPersistError` [src/vmm/src/devices/virtio/net/persist.rs:58-69]()).
- `save()`: Captures current device state into the `State` struct.
- `restore()`: Reconstructs the device instance from a saved state and constructor arguments.

Sources: [src/vmm/src/devices/virtio/net/persist.rs:49-54](), [src/vmm/src/devices/virtio/net/persist.rs:71-94](), [src/vmm/src/devices/virtio/balloon/persist.rs:115-137](), [src/vmm/src/devices/virtio/block/persist.rs:28-30](), [src/vmm/src/devices/virtio/persist.rs:69-72]()

## Device State Structures

### VirtioDeviceState
This structure encapsulates common VirtIO state across all device types [src/vmm/src/devices/virtio/persist.rs:118-129]():
- `device_type`: The `VirtioDeviceType` (Net, Block, etc.) [src/vmm/src/devices/virtio/persist.rs:120-120]().
- `avail_features` / `acked_features`: Feature negotiation bitmasks [src/vmm/src/devices/virtio/persist.rs:122-124]().
- `queues`: A `Vec<QueueState>` representing the descriptor rings and indices [src/vmm/src/devices/virtio/persist.rs:126-126]().
- `activated`: Boolean flag indicating if the device was running [src/vmm/src/devices/virtio/persist.rs:128-128]().

### QueueState
Persists the runtime state of a VirtIO queue [src/vmm/src/devices/virtio/persist.rs:34-58]():
- `max_size` and `size`: Ring capacities [src/vmm/src/devices/virtio/persist.rs:36-38]().
- `desc_table`, `avail_ring`, `used_ring`: Guest physical addresses [src/vmm/src/devices/virtio/persist.rs:45-51]().
- `next_avail`, `next_used`: Current indices in the rings [src/vmm/src/devices/virtio/persist.rs:53-54]().

Sources: [src/vmm/src/devices/virtio/persist.rs:34-58](), [src/vmm/src/devices/virtio/persist.rs:118-129]()

## Save and Restore Flows

Title: VirtIO Device Restoration Logic (Code Entity Space)
```mermaid
sequenceDiagram
    participant VMM as "VmmBuilder"
    participant VSTATE as "VirtioDeviceState"
    participant DEV as "Device::restore"
    participant QUEUE as "Queue::restore"
    participant MEM as "GuestMemoryMmap"

    Note over VMM, MEM: Restore process for VirtIO Device
    VMM->>VSTATE: "build_queues_checked(mem, type, num, size)"
    loop For each QueueState
        VSTATE->>QUEUE: "Queue::restore(args, queue_state)"
        QUEUE->>MEM: "initialize(mem) if activated"
        MEM-->>QUEUE: "Host Pointers (desc_table_ptr, etc)"
        QUEUE-->>VSTATE: "Restored Queue Instance"
    end
    VSTATE-->>DEV: "Vec<Queue>"
    DEV->>DEV: "Apply features and runtime state"
```

**Key Logic:**
- **Sanity Checking**: `build_queues_checked` verifies that the restored state matches expected device types and queue counts [src/vmm/src/devices/virtio/persist.rs:145-161]().
- **Memory Mapping**: During `Queue::restore`, if the device was activated, the guest physical addresses are translated into host virtual pointers using the `GuestMemoryMmap` [src/vmm/src/devices/virtio/persist.rs:109-111]().

Sources: [src/vmm/src/devices/virtio/persist.rs:88-114](), [src/vmm/src/devices/virtio/persist.rs:145-191]()

## Device-Specific Persistence Details

### Network Device (`Net`)
- **State Components**: Persists `id`, `tap_if_name`, and configuration space (MAC, MTU) [src/vmm/src/devices/virtio/net/persist.rs:77-88]().
- **Rate Limiters**: Captures the state of both RX and TX token buckets using `RateLimiterState` [src/vmm/src/devices/virtio/net/persist.rs:80-81]().
- **MMDS**: The `MmdsNetworkStackState` is persisted to maintain metadata service connectivity [src/vmm/src/devices/virtio/net/persist.rs:42-42]().

### Block Device (`VirtioBlock`)
- **File Engine**: Persists the I/O engine type (`Sync` or `Async`) as `FileEngineTypeState` [src/vmm/src/devices/virtio/block/virtio/persist.rs:25-33]().
- **Disk Topology**: Saves block size and physical topology information [src/vmm/src/devices/virtio/block/virtio/persist.rs:64-65]().
- **Caching**: Persists the `CacheType` (Unsafe or Writeback) [src/vmm/src/devices/virtio/block/virtio/persist.rs:58-58]().

### Balloon Device (`Balloon`)
- **Config Space**: Saves `num_pages` (target) and `actual_pages` [src/vmm/src/devices/virtio/balloon/persist.rs:21-24]().
- **Statistics**: Persists `BalloonStatsState`, covering memory metrics like swap, faults, and free memory [src/vmm/src/devices/virtio/balloon/persist.rs:29-46]().
- **Timer Restoration**: If statistics polling was active, the `stats_timer` is re-armed during restoration [src/vmm/src/devices/virtio/balloon/persist.rs:194-196]().

### Vsock Device
- **Backend Persistence**: `VsockUnixBackend` persists the `uds_path` and `local_port_last` [src/vmm/src/devices/virtio/vsock/persist.rs:41-46]().
- **RX Gate State**: Persists `pending_event_ack` to ensure the RX delivery gate state is maintained across snapshots [src/vmm/src/devices/virtio/vsock/persist.rs:36-36]().

Sources: [src/vmm/src/devices/virtio/net/persist.rs:76-89](), [src/vmm/src/devices/virtio/block/virtio/persist.rs:73-87](), [src/vmm/src/devices/virtio/balloon/persist.rs:120-132](), [src/vmm/src/devices/virtio/vsock/persist.rs:94-100]()

---

# Page: Snapshot System

# Snapshot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/snapshot/crc.rs](src/vmm/src/snapshot/crc.rs)
- [src/vmm/src/snapshot/mod.rs](src/vmm/src/snapshot/mod.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



## Purpose and Scope

This document describes Firecracker's snapshot system, which enables serializing a running microVM's complete state to disk and later restoring it in a new Firecracker process. The snapshot system captures guest memory, vCPU state, KVM state, and emulated device state, allowing for fast microVM cloning and migration.

For information about the API endpoints used to create and load snapshots, see [Snapshot APIs](#8.5). For details about the VMM builder patterns used during restoration, see [VMM Core and Builder](#3.2).

---

## Architecture Overview

The snapshot system consists of three main subsystems: state serialization, memory persistence, and VM restoration. State serialization captures the microVM configuration and device states into a microVM state file using the `bitcode` format [src/vmm/src/snapshot/mod.rs:9-11](). Memory persistence saves guest memory to a separate file using either full or differential strategies [src/vmm/src/persist.rs:189-193]().

### Snapshot Components and File Structure

```mermaid
graph TB
    subgraph "Snapshot Artifacts"
        VmStateFile["VmStateFile<br/>(magic_id, version, state, crc)"]
        MemFile["MemFile<br/>(guest memory dump)"]
    end
    
    subgraph "MicrovmState [src/vmm/src/persist.rs:91]"
        VmInfo["VmInfo [src/vmm/src/persist.rs:51]<br/>mem_size_mib<br/>smt<br/>cpu_template<br/>boot_source<br/>huge_pages"]
        KvmState["KvmState [src/vmm/src/vstate/kvm.rs]<br/>kvm_cap_modifiers"]
        VmState["VmState [src/vmm/src/vstate/vm.rs]<br/>memory regions<br/>architecture state"]
        VcpuStates["Vec&lt;VcpuState&gt;<br/>register state<br/>per-vCPU config"]
        DeviceStates["DeviceStates [src/vmm/src/device_manager/persist.rs:115]<br/>block_devices<br/>net_devices<br/>vsock_device<br/>balloon_device<br/>entropy_device<br/>pmem_devices"]
    end
    
    VmStateFile --> VmInfo
    VmStateFile --> KvmState
    VmStateFile --> VmState
    VmStateFile --> VcpuStates
    VmStateFile --> DeviceStates
    
    MemFile -.->|referenced by| VmState
```

**Sources:** [src/vmm/src/persist.rs:88-102](), [src/vmm/src/device_manager/persist.rs:115-132](), [src/vmm/src/snapshot/mod.rs:11-21](), [src/vmm/src/snapshot/mod.rs:74-80]()

---

## Snapshot Creation Flow

Creating a snapshot requires the microVM to be in the `Paused` state [src/vmm/src/rpc_interface.rs:65-67](). The creation process results in two primary files: the guest memory file and the microVM state file [src/vmm/src/persist.rs:168-194]().

### Create Snapshot Execution Path

```mermaid
graph TB
    VmmAction["VmmAction::CreateSnapshot<br/>(rpc_interface.rs:67)"]
    CreateSnapshotParams["CreateSnapshotParams [src/vmm/src/vmm_config/snapshot.rs:46]<br/>(snapshot_path, mem_file_path, snapshot_type)"]
    
    subgraph "VMM Persistence Logic"
        create_snapshot["create_snapshot() [src/vmm/src/persist.rs:169]"]
        VmmSaveState["Vmm::save_state() [src/vmm/src/lib.rs]"]
        snapshot_memory_to_file["KvmVm::snapshot_memory_to_file() [src/vmm/src/vstate/vm.rs]"]
        snapshot_state_to_file["snapshot_state_to_file() [src/vmm/src/persist.rs:252]"]
    end
    
    VmmAction --> CreateSnapshotParams
    VmmAction --> create_snapshot
    create_snapshot --> VmmSaveState
    create_snapshot --> snapshot_memory_to_file
    create_snapshot --> snapshot_state_to_file
```

**Sources:** [src/vmm/src/rpc_interface.rs:65-67](), [src/vmm/src/persist.rs:169-194](), [src/vmm/src/persist.rs:252-264](), [src/vmm/src/vmm_config/snapshot.rs:46-53]()

### Snapshot Types: Full vs Diff

Firecracker supports two snapshot types specified via `SnapshotType`:

| Type | Memory Contents | Requirement |
|------|----------------|-------------|
| `Full` | All guest memory pages | Default mode |
| `Diff` | Only dirty pages since last snapshot | `track_dirty_pages` must be enabled |

**Sources:** [src/vmm/src/vmm_config/snapshot.rs:14-21](), [src/vmm/src/persist.rs:189-193]()

For details, see [Snapshot Creation](#5.1).

---

## Snapshot Restoration Flow

Restoring a snapshot creates a new Firecracker process and rebuilds the microVM from serialized state. Firecracker performs basic sanity checks and CRC verification on the state file before loading [src/vmm/src/snapshot/mod.rs:182-206]().

### Restore Snapshot Execution Path

```mermaid
graph TB
    LoadSnapshotParams["LoadSnapshotParams [src/vmm/src/vmm_config/snapshot.rs:93]<br/>(snapshot_path, mem_backend, resume_vm)"]
    VmmAction["VmmAction::LoadSnapshot<br/>(rpc_interface.rs:98)"]
    
    subgraph "VMM Reconstruction Logic"
        restore_from_snapshot["restore_from_snapshot() [src/vmm/src/persist.rs:279]"]
        SnapshotLoad["Snapshot::load() [src/vmm/src/snapshot/mod.rs:182]"]
        build_microvm_from_snapshot["build_microvm_from_snapshot() [src/vmm/src/builder.rs:232]"]
        PersistRestore["Persist::restore() [src/vmm/src/snapshot/persist.rs]"]
    end
    
    LoadSnapshotParams --> VmmAction
    VmmAction --> restore_from_snapshot
    restore_from_snapshot --> SnapshotLoad
    restore_from_snapshot --> build_microvm_from_snapshot
    build_microvm_from_snapshot --> PersistRestore
```

**Sources:** [src/vmm/src/rpc_interface.rs:95-98](), [src/vmm/src/persist.rs:279-310](), [src/vmm/src/builder.rs:232-250](), [src/vmm/src/snapshot/mod.rs:182-206]()

For details, see [Snapshot Restoration](#5.2).

---

## Memory Backend Strategies

Firecracker supports two memory backend types for snapshot restoration, optimizing for different latency and resource requirements.

### Memory Backend Comparison

| Backend Type | Implementation | Runtime Semantics |
|-------------|----------------|-------------------|
| `File` | `MAP_PRIVATE` mmap | Standard file-backed mapping [src/vmm/src/vmm_config/snapshot.rs:30]() |
| `Uffd` | `userfaultfd` | On-demand page fetching from external handler [src/vmm/src/vmm_config/snapshot.rs:32]() |

**Sources:** [src/vmm/src/vmm_config/snapshot.rs:29-34](), [src/vmm/src/persist.rs:104-128]()

### Uffd Backend Architecture

The `Uffd` (userfaultfd) backend allows an external process to handle page faults.
- Firecracker connects to a Unix Domain Socket provided by the page fault handler [src/vmm/src/persist.rs:10-11]().
- The microVM state includes `GuestRegionUffdMapping` to help the handler locate memory contents [src/vmm/src/persist.rs:113-128]().

**Sources:** [src/vmm/src/persist.rs:17-18](), [src/vmm/src/persist.rs:113-128]()

For details, see [Memory Backends](#5.3).

---

## Versioning and Compatibility

Firecracker snapshots include version information to ensure the binary can safely deserialize the state [src/vmm/src/snapshot/mod.rs:74-80](). The format uses a `MAJOR.MINOR.PATCH` versioning scheme [src/vmm/src/snapshot/mod.rs:32]().

### Compatibility Constraints

- **Snapshot Version**: The current supported snapshot version is `11.0.0` [src/vmm/src/persist.rs:166]().
- **Magic ID**: Snapshots are architecture-specific, identified by a unique `SNAPSHOT_MAGIC_ID` for x86_64 (`0x0710_1984_8664_0000`) and aarch64 (`0x0710_1984_AAAA_0000`) [src/vmm/src/snapshot/mod.rs:40-44]().
- **CPU Templates**: To ensure cross-instance compatibility, CPU features should be normalized using CPU templates [src/vmm/src/persist.rs:57]().

For details, see [Cross-Instance and Cross-Kernel Compatibility](#5.4).

---

## Device State Persistence

All Firecracker devices implement the `Persist` trait, which defines the `State` type and `save`/`restore` methods [src/vmm/src/snapshot/mod.rs:38]().

### Restorable Device States
Firecracker persists the state of all virtualized components:
- **Virtio Devices**: Block, Net, Vsock, Balloon, Entropy, Pmem, and VirtioMem [src/vmm/src/device_manager/persist.rs:115-132]().
- **Platform Devices**: Serial (UART) and RTC [src/vmm/src/device_manager/persist.rs:180-187]().
- **ACPI Devices**: VMGenID and VmClock [src/vmm/src/device_manager/persist.rs:173-176]().

**Sources:** [src/vmm/src/device_manager/persist.rs:115-132](), [src/vmm/src/device_manager/persist.rs:189-206]()

---

# Page: Snapshot Creation

# Snapshot Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/firecracker/src/api_server/request/snapshot.rs](src/firecracker/src/api_server/request/snapshot.rs)
- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/src/vmm_config/snapshot.rs](src/vmm/src/vmm_config/snapshot.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



## Purpose and Scope

This document describes the **snapshot creation** process in Firecracker, including the mechanisms for capturing microVM state, the types of snapshots supported, and the file formats produced. For information about restoring snapshots and resuming microVMs from snapshot files, see [Snapshot Restoration](./5.2). For details on memory backend configurations during snapshot loading, see [Memory Backends](./5.3).

Snapshot creation allows a running microVM to be serialized to disk while in the `Paused` state, producing files that can later be used to restore the microVM to the exact same point in execution. This capability enables use cases such as rapid scaling, disaster recovery, and workload migration.

---

## Snapshot Creation Overview

Firecracker snapshots capture the complete state of a microVM at a specific point in time. The snapshot creation process produces multiple independent files:

| File Type | Description | Management |
|-----------|-------------|------------|
| **VM State File** | Serialized microVM configuration and device states | Created by Firecracker |
| **Memory File** | Guest memory contents (full or differential) | Created by Firecracker |
| **Disk Files** | Block device backing files | Managed by user |

The microVM must be in the `Paused` state during snapshot creation to ensure consistency [src/vmm/src/persist.rs:174-176](). Firecracker enforces this requirement; attempting to save state while the VM is running results in a `MicrovmStateError::NotAllowed` error [src/vmm/tests/integration_tests.rs:182-186]().

A critical flag during creation is `sync_snapshot_files`. When set to `true` (the default), Firecracker will `fsync` the snapshot state and guest memory files to ensure data is committed to the underlying storage [src/vmm/src/vmm_config/snapshot.rs:50-59](). Note that activated virtio-block devices are always fsync'd regardless of this flag [src/vmm/src/vmm_config/snapshot.rs:51-51]().

**Sources:** [src/vmm/src/persist.rs:174-176](), [src/vmm/tests/integration_tests.rs:182-186](), [src/vmm/src/vmm_config/snapshot.rs:41-59]()

---

## Snapshot Types

Firecracker supports two types of snapshots, controlled by the `SnapshotType` enum [src/vmm/src/vmm_config/snapshot.rs:16-23]():

### Full Snapshots
Full snapshots capture the complete guest memory regardless of which pages have been modified [src/vmm/src/vmm_config/snapshot.rs:21-22]().

- **Implementation**: The VMM iterates over all guest memory regions and writes them linearly to the memory file via `snapshot_memory_to_file` [src/vmm/src/persist.rs:189-193]().

### Diff (Differential) Snapshots
Diff snapshots capture only memory pages that have been modified since the microVM was started or since the last snapshot [src/vmm/src/vmm_config/snapshot.rs:18-19]().

- **Prerequisites**: `track_dirty_pages` must be enabled when the microVM is loaded [src/vmm/src/vmm_config/snapshot.rs:113-114]().
- **Implementation**: Firecracker retrieves the dirty bitmap from KVM via `get_dirty_bitmap` [src/vmm/tests/integration_tests.rs:152-159]() and serializes only the pages marked as dirty.

**Sources:** [src/vmm/src/vmm_config/snapshot.rs:16-23](), [src/vmm/src/persist.rs:189-193](), [src/vmm/tests/integration_tests.rs:152-159](), [src/vmm/src/vmm_config/snapshot.rs:113-114]()

---

## Snapshot File Formats

### VM State File Format
The VM state file is a serialized `MicrovmState` struct [src/vmm/src/persist.rs:91-102](). It includes a versioning mechanism using `semver::Version` [src/vmm/src/persist.rs:166-166](). The current version is defined by `SNAPSHOT_VERSION`, currently `11.0.0` [src/vmm/src/persist.rs:166-166]().

### Memory File Format
Memory files contain guest memory pages:
- **Full Snapshot**: A raw dump of the guest's physical address space.
- **Diff Snapshot**: A representation containing only modified pages. 

**Sources:** [src/vmm/src/persist.rs:91-102](), [src/vmm/src/persist.rs:166-166]()

---

## Snapshot Creation Process Flow

The snapshot creation is triggered via the API and handled by the `VmmAction::CreateSnapshot` handler [src/vmm/src/rpc_interface.rs:67-67]().

**Snapshot Data Flow**
```mermaid
sequenceDiagram
    participant API as "API Server"
    participant VMM as "Vmm (src/vmm/src/lib.rs)"
    participant Persist as "persist.rs"
    participant KVM as "KVM (Kernel)"
    
    API->>VMM: "VmmAction::CreateSnapshot(params)"
    VMM->>VMM: "Check State == Paused"
    VMM->>Persist: "create_snapshot(vmm, vm_info, params)"
    Persist->>VMM: "vmm.save_state(vm_info)"
    VMM->>KVM: "Retrieve vCPU and VM registers/clock"
    Persist->>Persist: "snapshot_state_to_file(microvm_state)"
    
    alt "Full Snapshot"
        Persist->>KVM: "kvm_vm.snapshot_memory_to_file(Full)"
    else "Diff Snapshot"
        Persist->>KVM: "kvm_vm.get_dirty_bitmap()"
        Persist->>KVM: "kvm_vm.snapshot_memory_to_file(Diff)"
    end
    
    Persist->>VMM: "Mark Virtio Queues as dirty"
```

**Sources:** [src/vmm/src/rpc_interface.rs:67-67](), [src/vmm/src/persist.rs:169-195](), [src/vmm/tests/integration_tests.rs:188-191]()

---

## State Serialization Components

### MicrovmState Structure
The `MicrovmState` struct aggregates all necessary data to reconstruct the microVM [src/vmm/src/persist.rs:91-102]().

**System Concepts to Code Entities**
```mermaid
graph TB
    subgraph "Code Entity Space"
        MVS["MicrovmState (src/vmm/src/persist.rs)"]
        VMI["VmInfo (src/vmm/src/persist.rs)"]
        KVS["KvmState (src/vmm/src/vstate/kvm.rs)"]
        VMS["VmState (src/vmm/src/vstate/vm.rs)"]
        VCS["Vec<VcpuState> (src/vmm/src/vstate/vcpu.rs)"]
        DS["DevicesState (src/vmm/src/device_manager/persist.rs)"]
    end

    subgraph "System Concepts"
        Metadata["Memory Size, CPU Template, Boot Config"]
        KvmGlobal["Global KVM Capabilities/State"]
        VmKvm["IRQ Chip, PIT, Clock State"]
        CpuRegs["vCPU Registers, MSRs, FPU"]
        Devs["Virtio Device Configs & Ring Positions"]
    end

    MVS --> VMI
    MVS --> KVS
    MVS --> VMS
    MVS --> VCS
    MVS --> DS

    VMI -.-> Metadata
    KVS -.-> KvmGlobal
    VMS -.-> VmKvm
    VCS -.-> CpuRegs
    DS -.-> Devs
```

**Sources:** [src/vmm/src/persist.rs:51-62](), [src/vmm/src/persist.rs:91-102](), [src/vmm/src/device_manager/persist.rs:115-132]()

### Device Persistence
Each device type (Block, Net, Vsock, etc.) implements state serialization through specific state structs like `BlockState` or `NetState` [src/vmm/src/device_manager/persist.rs:115-132](). The `Persist` trait defines how these components save and restore themselves [src/vmm/src/builder.rs:48-48]().

For MMIO devices, Firecracker saves the `MMIODeviceInfo` (address, length, GSI) alongside the internal device state [src/vmm/src/device_manager/persist.rs:96-105]().

**Sources:** [src/vmm/src/builder.rs:48-48](), [src/vmm/src/device_manager/persist.rs:96-105](), [src/vmm/src/device_manager/persist.rs:115-132]()

---

## Key Code Entities Reference

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `MicrovmState` | [src/vmm/src/persist.rs:91]() | Root serialization structure for the VM state. |
| `create_snapshot` | [src/vmm/src/persist.rs:169]() | Orchestrates the saving of memory and state to files. |
| `SnapshotType` | [src/vmm/src/vmm_config/snapshot.rs:16]() | Enum defining `Full` or `Diff` memory capture. |
| `VmInfo` | [src/vmm/src/persist.rs:51]() | Captures static configuration like `mem_size_mib` and `cpu_template`. |
| `track_dirty_pages` | [src/vmm/src/vmm_config/snapshot.rs:114]() | Configuration flag enabling KVM dirty logging. |
| `sync_snapshot_files`| [src/vmm/src/vmm_config/snapshot.rs:53]() | Flag to trigger `fsync` on output snapshot files. |

**Sources:** [src/vmm/src/persist.rs](), [src/vmm/src/vmm_config/snapshot.rs]()

---

# Page: Snapshot Restoration

# Snapshot Restoration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hugepages.md](docs/hugepages.md)
- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/boot_source.rs](src/vmm/src/vmm_config/boot_source.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/src/vmm_config/machine_config.rs](src/vmm/src/vmm_config/machine_config.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)
- [tests/framework/utils_uffd.py](tests/framework/utils_uffd.py)
- [tests/integration_tests/functional/test_uffd.py](tests/integration_tests/functional/test_uffd.py)
- [tests/integration_tests/performance/test_huge_pages.py](tests/integration_tests/performance/test_huge_pages.py)

</details>



## Purpose and Scope

This page documents the snapshot restoration process in Firecracker, which reconstructs a running microVM from a previously saved snapshot. Restoration involves loading the snapshot state, validating its compatibility, restoring guest memory, reconstructing VM and device states, and handling security mechanisms like `VMGenID` to notify the guest of the restore event. It also covers the `clock_realtime` flag for `kvm-clock` users and the `huge_pages` field in the restoration API.

For information about creating snapshots, see page 5.1. For details about memory backend implementations (File and Uffd), see page 5.3. For snapshot version compatibility, see page 5.4.

---

## Restoration Process Overview

Snapshot restoration is the inverse operation of snapshot creation. The process loads a serialized `MicrovmState` from disk, validates it for compatibility with the current host and Firecracker version, restores guest memory from a backing file, reconstructs KVM VM state and vCPU states, recreates all devices, and optionally resumes the microVM to a running state.

**Snapshot Restoration Flow Diagram**

```mermaid
graph TB
    Client["API Client"]
    API["PrebootApiController"]
    RestoreFn["restore_from_snapshot()"]
    ValidateFn["snapshot_state_sanity_check()"]
    MemBackend["Memory Backend<br/>(File or Uffd)"]
    Builder["build_microvm_from_snapshot()"]
    VMM["Vmm"]
    
    Client -->|"PUT /snapshot/load<br/>LoadSnapshotParams"| API
    API --> RestoreFn
    RestoreFn --> ValidateFn
    ValidateFn -->|"Valid"| MemBackend
    MemBackend -->|"guest_memory"| Builder
    Builder -->|"Restored Vmm<br/>(Paused state)"| VMM
    
    subgraph LoadSnapshotParams["LoadSnapshotParams"]
        SnapshotPath["snapshot_path<br/>(vmstate file)"]
        MemPath["mem_backend.backend_path<br/>(memory file)"]
        BackendType["mem_backend.backend_type<br/>(File or Uffd)"]
        ResumeVM["resume_vm<br/>(bool)"]
        ClockRealtime["enable_clock_realtime<br/>(bool)"]
        HugePages["huge_pages<br/>(None/2M/Transparent)"]
    end
```

**Sources:** [src/vmm/src/persist.rs:345-432](), [src/vmm/src/rpc_interface.rs:92-95](), [src/vmm/src/vmm_config/snapshot.rs:68-88]()

---

## Entry Points and API

The snapshot load operation is exposed through the HTTP API via `PUT /snapshot/load`. The `PrebootApiController` handles this request before the microVM is started.

| API Method | Endpoint | Parameters | Description |
|------------|----------|------------|-------------|
| PUT | `/snapshot/load` | `LoadSnapshotParams` | Loads a microVM from snapshot files |

The `LoadSnapshotParams` structure specifies:
- `snapshot_path`: Path to the vmstate file containing serialized `MicrovmState`. [src/vmm/src/vmm_config/snapshot.rs:69-71]()
- `mem_backend`: Memory backend configuration (path and type). [src/vmm/src/vmm_config/snapshot.rs:73-73]()
- `resume_vm`: Whether to automatically resume after restoration. [src/vmm/src/vmm_config/snapshot.rs:79-79]()
- `enable_clock_realtime`: If true, the `kvm-clock` is updated with the host's current wall clock time during restoration. [src/vmm/src/vmm_config/snapshot.rs:84-84]()
- `network_overrides`: Optional TAP device name overrides for network interfaces. [src/vmm/src/vmm_config/snapshot.rs:81-81]()
- `track_dirty_pages`: Enable dirty page tracking in restored VM. [src/vmm/src/vmm_config/snapshot.rs:76-76]()
- `huge_pages`: Optional override for memory page size (None, 2M, or Transparent). [src/vmm/src/vmm_config/snapshot.rs:87-87]()

**Sources:** [src/vmm/src/rpc_interface.rs:92-95](), [src/vmm/src/vmm_config/snapshot.rs:68-88](), [src/vmm/src/persist.rs:345-432]()

---

## Restoration Flow

### Step 1: Load Snapshot State

The restoration process begins by loading the `MicrovmState` from the snapshot file. The snapshot file contains a versioned, bincode-serialized state structure.

**Snapshot State Loading Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant API as PrebootApiController
    participant File as Snapshot File
    participant Snapshot as Snapshot::load()
    
    Client->>API: PUT /snapshot/load
    API->>File: Open snapshot_path
    File-->>API: File handle
    API->>Snapshot: load(&mut reader)
    Snapshot->>Snapshot: Deserialize MicrovmState
    Snapshot-->>API: MicrovmState
    
    Note over API: Apply network_overrides<br/>if provided
```

The `Snapshot::load()` function reads the snapshot file and deserializes it, handling version checking against `SNAPSHOT_VERSION`. [src/vmm/src/persist.rs:166-166]()

**Sources:** [src/vmm/src/persist.rs:166-166](), [src/vmm/src/persist.rs:445-452]()

### Step 2: Validation Phase

Before proceeding with restoration, the snapshot state undergoes sanity checks to ensure compatibility via `snapshot_state_sanity_check()`. [src/vmm/src/persist.rs:281-320]()

**Snapshot Validation Flow**

```mermaid
graph TB
    State["MicrovmState"]
    Check1["Check memory regions<br/>exist"]
    Check2["Check DRAM region<br/>exists"]
    Check3["Check DRAM has single<br/>plugged slot"]
    Check4["Validate CPU vendor<br/>(x86_64)"]
    Check5["Validate CPU manufacturer<br/>(aarch64)"]
    Success["Validation Success"]
    Error["SnapShotStateSanityCheckError"]
    
    State --> Check1
    Check1 -->|"regions.is_empty()"| Error
    Check1 -->|"has regions"| Check2
    Check2 -->|"no DRAM"| Error
    Check2 -->|"has DRAM"| Check3
    Check3 -->|"invalid slots"| Error
    Check3 -->|"valid"| Check4
    Check4 --> Check5
    Check5 --> Success
```

The `snapshot_state_sanity_check()` function performs validations on the `MicrovmState` to ensure the host can support the restored guest configuration.

**Sources:** [src/vmm/src/persist.rs:281-320]()

### Step 3: Memory Region Restoration and Huge Pages

After validation, guest memory is restored using one of two backends: **File** or **Uffd** (userfaultfd). The choice depends on the `mem_backend.backend_type` parameter. [src/vmm/src/vmm_config/snapshot.rs:29-34]()

Firecracker allows overriding the `huge_pages` configuration during restoration. If `LoadSnapshotParams.huge_pages` is provided, it replaces the configuration saved in the snapshot. [src/vmm/src/persist.rs:388-396]()

#### Huge Page Configurations
- `None`: Standard 4K pages.
- `2M`: Back guest memory by 2MB hugetlbfs pages. [src/vmm/src/vmm_config/machine_config.rs:44-44]()
- `Transparent`: Use `madvise(MADV_HUGEPAGE)` for transparent huge pages. [src/vmm/src/vmm_config/machine_config.rs:41-41]()

**Sources:** [src/vmm/src/vmm_config/machine_config.rs:36-45](), [src/vmm/src/persist.rs:388-396]()

#### File Backend Restoration

The File backend maps the memory file directly into the Firecracker process address space using `mmap()`.

**File Backend Memory Restoration**

```mermaid
graph LR
    MemFile["Memory File<br/>(mem_file_path)"]
    GuestMemState["GuestMemoryState<br/>(from vmstate)"]
    FileOpen["Open memory file"]
    MapRegions["memory::snapshot_file()"]
    GuestMem["Vec&lt;GuestRegionMmap&gt;"]
    
    MemFile --> FileOpen
    GuestMemState --> MapRegions
    FileOpen --> MapRegions
    MapRegions -->|"mmap regions"| GuestMem
```

The `guest_memory_from_file()` function opens the memory file and maps the regions as defined in the `GuestMemoryState`. [src/vmm/src/persist.rs:465-473]()

**Sources:** [src/vmm/src/persist.rs:465-473]()

#### Uffd Backend Restoration

The Uffd backend creates anonymous memory regions and sets up a `userfaultfd` handler to populate pages on-demand.

**Uffd Backend Setup Sequence**

```mermaid
sequenceDiagram
    participant FC as Firecracker
    participant UFFD as UffdBuilder
    participant Kernel as Linux Kernel
    participant Handler as Page Fault Handler
    
    FC->>FC: Create anonymous guest memory
    FC->>UFFD: create()
    UFFD-->>FC: Uffd object
    
    loop For each memory region
        FC->>UFFD: register(region.as_ptr(), size)
        UFFD->>Kernel: Register memory range
    end
    
    FC->>Handler: Send UDS with mappings + uffd
    Handler-->>FC: Connection established
    
    Note over FC,Handler: Uffd FD kept open in Firecracker<br/>Handler can now serve page faults
```

The `guest_memory_from_uffd()` function handles the handshake with an external process to manage memory page faults. [src/vmm/src/persist.rs:490-522]()

**Sources:** [src/vmm/src/persist.rs:490-522](), [src/vmm/src/persist.rs:547-598](), [src/vmm/src/persist.rs:17-17]()

### Step 4: VM and vCPU State Restoration

The function `build_microvm_from_snapshot()` reconstructs the VM and vCPUs using the deserialized state. [src/vmm/src/builder.rs:433-545]()

**VM and vCPU Reconstruction Flow**

```mermaid
graph TB
    Input["MicrovmState +<br/>guest_memory"]
    CreateKvm["Kvm::new()"]
    CreateVm["KvmVm::new()"]
    CreateVcpus["vm.create_vcpus()"]
    RestoreMem["vm.register_dram_memory_regions()"]
    
    subgraph VcpuRestore["vCPU State Restoration"]
        ScaleTSC["Scale TSC frequency<br/>(x86_64)"]
        RestoreVcpuState["vcpu.restore_state()"]
    end
    
    subgraph VmRestore["VM State Restoration"]
        RestoreVmState["vm.restore_state()"]
        ClockFlag["Apply clock_realtime<br/>to kvm-clock"]
    end
    
    Input --> CreateKvm
    CreateKvm --> CreateVm
    CreateVm --> CreateVcpus
    CreateVcpus --> RestoreMem
    RestoreMem --> ScaleTSC
    ScaleTSC --> RestoreVcpuState
    RestoreVcpuState --> RestoreVmState
    RestoreVmState --> ClockFlag
```

**Sources:** [src/vmm/src/builder.rs:433-545]()

### Step 5: Device Restoration

Device restoration recreates all devices from their saved states. This is handled by `DeviceManager::restore()`.

**Device Restoration Hierarchy**

```mermaid
graph TB
    DeviceStates["DeviceStates<br/>(from snapshot)"]
    
    subgraph MMIODevices["MMIO Device Restoration"]
        MMIOBlocks["Block devices<br/>VirtioDeviceState&lt;BlockState&gt;"]
        MMIONets["Network devices<br/>VirtioDeviceState&lt;NetState&gt;"]
        MMIOVsock["Vsock device<br/>VirtioDeviceState&lt;VsockState&gt;"]
        MMIOBalloon["Balloon device<br/>VirtioDeviceState&lt;BalloonState&gt;"]
        MMIOEntropy["Entropy device<br/>VirtioDeviceState&lt;EntropyState&gt;"]
        MMIOPmem["Pmem devices<br/>VirtioDeviceState&lt;PmemState&gt;"]
        MMIOMem["Memory device<br/>VirtioDeviceState&lt;VirtioMemState&gt;"]
    end
    
    subgraph ACPIDevices["ACPI Device Restoration"]
        VMGenID["VmGenId device<br/>VMGenIDState"]
        VMClock["VmClock device<br/>(x86_64)"]
    end
    
    DeviceStates --> MMIOBlocks
    DeviceStates --> MMIONets
    DeviceStates --> MMIOVsock
    DeviceStates --> MMIOBalloon
    DeviceStates --> MMIOEntropy
    DeviceStates --> MMIOPmem
    DeviceStates --> MMIOMem
    
    DeviceStates --> VMGenID
    DeviceStates --> VMClock
```

The `DeviceManager` uses the `Persist` trait to restore each device's internal state. [src/vmm/src/device_manager/persist.rs:175-187]()

**Sources:** [src/vmm/src/device_manager/persist.rs:126-146](), [src/vmm/src/device_manager/persist.rs:175-187](), [src/vmm/src/device_manager/persist.rs:362-565]()

---

## VMGenID Handling

`VMGenID` notifies the guest OS when a snapshot has been restored, allowing it to reseed its random number generator.

**VMGenID Update Sequence on Restore**

```mermaid
sequenceDiagram
    participant DevMgr as DeviceManager::restore()
    participant VMGenID as VmGenId device
    participant KVM
    participant Guest as Guest OS
    
    DevMgr->>VMGenID: restore(vm, state)
    VMGenID->>VMGenID: Generate new UUID
    VMGenID->>VMGenID: Write to memory
    DevMgr->>VMGenID: activate_vmgenid(vm)
    VMGenID->>KVM: Inject interrupt
    KVM->>Guest: Deliver interrupt
    Guest->>Guest: Read new generation ID
    Guest->>Guest: Reseed PRNG
    
    Note over Guest: Kernel emits:<br/>"random: crng reseeded due to<br/>virtual machine fork"
```

**Sources:** [src/vmm/src/device_manager/persist.rs:187-200](), [tests/integration_tests/functional/test_snapshot_basic.py:37-46]()

---

## Resume Behavior

After restoration, the microVM is in the `Paused` state.

### Option 1: Auto-Resume on Load

Set `resume_vm: true` in `LoadSnapshotParams`. [src/vmm/src/vmm_config/snapshot.rs:79-79]()

**Auto-Resume Flow**

```mermaid
graph LR
    Load["restore_from_snapshot()"]
    Build["build_microvm_from_snapshot()"]
    Resume["vmm.resume_vm()"]
    Running["VmState::Running"]
    
    Load --> Build
    Build -->|"resume_vm == true"| Resume
    Resume --> Running
```

### Option 2: Manual Resume

Set `resume_vm: false` and call `PATCH /vm` separately.

**Manual Resume Flow**

```mermaid
graph LR
    Load["restore_from_snapshot()"]
    Build["build_microvm_from_snapshot()"]
    Paused["VmState::Paused"]
    Client["API Client"]
    Resume["PATCH /vm<br/>state: Resumed"]
    Running["VmState::Running"]
    
    Load --> Build
    Build -->|"resume_vm == false"| Paused
    Client -->|"Later"| Resume
    Resume --> Running
```

**Sources:** [src/vmm/src/rpc_interface.rs:92-95](), [src/vmm/src/vmm_config/snapshot.rs:79-79]()

---

## CPU Compatibility Validation

Firecracker validates CPU vendor/manufacturer compatibility between the snapshot and host.

### x86_64: Vendor ID Check

**x86_64 CPU Vendor Validation**

```mermaid
graph TB
    Snapshot["Snapshot CPU vendor<br/>(from CPUID)"]
    Host["Host CPU vendor<br/>(from KVM)"]
    Compare["Compare vendor IDs"]
    Match["Vendor IDs match<br/>Log info"]
    Mismatch["Vendor IDs differ<br/>Log warning"]
    
    Snapshot --> Compare
    Host --> Compare
    Compare -->|"Equal"| Match
    Compare -->|"Not equal"| Mismatch
```

**Sources:** [src/vmm/src/persist.rs:24-27](), [src/vmm/src/persist.rs:198-230]()

### aarch64: Manufacturer ID Check

**aarch64 CPU Manufacturer Validation**

```mermaid
graph TB
    Snapshot["Snapshot manufacturer ID<br/>(from MIDR_EL1)"]
    Host["Host manufacturer ID<br/>(from sysfs)"]
    Compare["Compare manufacturer IDs"]
    Match["IDs match<br/>Log info"]
    Mismatch["IDs differ<br/>Log warning"]
    
    Snapshot --> Compare
    Host --> Compare
    Compare -->|"Equal"| Match
    Compare -->|"Not equal"| Mismatch
```

**Sources:** [src/vmm/src/persist.rs:20-21](), [src/vmm/src/persist.rs:233-266]()

---

## Integration with VmResources

The restoration process updates `VmResources` to reflect the restored microVM configuration.

**VmResources Update from Snapshot**

```mermaid
graph LR
    Snapshot["MicrovmState.vm_info"]
    Resources["VmResources"]
    
    Snapshot -->|"vcpu_count"| Resources
    Snapshot -->|"mem_size_mib"| Resources
    Snapshot -->|"smt"| Resources
    Snapshot -->|"cpu_template"| Resources
    Snapshot -->|"huge_pages"| Resources
    Snapshot -->|"boot_source"| Resources
```

**Sources:** [src/vmm/src/persist.rs:51-62](), [src/vmm/src/persist.rs:64-74](), [src/vmm/src/resources.rs:107-141]()

---

## Testing

Snapshot restoration is extensively tested across various scenarios:

| Test | Purpose | File |
|------|---------|------|
| `test_build_microvm` | Verify built microVM is in Paused state | [src/vmm/tests/integration_tests.rs:97-104]() |
| `test_pause_resume_microvm` | Verify manual pause/resume cycles | [src/vmm/tests/integration_tests.rs:128-137]() |
| `test_disallow_snapshots_without_pausing` | Enforcement of Paused state for snapshots | [src/vmm/tests/integration_tests.rs:173-192]() |
| `test_hugetlbfs_snapshot` | Test restoration with 2MB huge pages | [tests/integration_tests/performance/test_huge_pages.py:75-108]() |
| `test_snapshot_huge_pages_override` | Test overriding huge pages during restore | [tests/integration_tests/performance/test_huge_pages.py:109-153]() |
| `test_resume` | Integration test for auto-resume vs manual resume | [tests/integration_tests/functional/test_snapshot_basic.py:69-89]() |

**Sources:** [src/vmm/tests/integration_tests.rs](), [tests/integration_tests/performance/test_huge_pages.py](), [tests/integration_tests/functional/test_snapshot_basic.py]()

---

# Page: Memory Backends

# Memory Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hugepages.md](docs/hugepages.md)
- [src/firecracker/examples/uffd/fault_all_handler.rs](src/firecracker/examples/uffd/fault_all_handler.rs)
- [src/firecracker/examples/uffd/malicious_handler.rs](src/firecracker/examples/uffd/malicious_handler.rs)
- [src/firecracker/examples/uffd/on_demand_handler.rs](src/firecracker/examples/uffd/on_demand_handler.rs)
- [src/firecracker/examples/uffd/uffd_utils.rs](src/firecracker/examples/uffd/uffd_utils.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/async_io.rs](src/vmm/src/devices/virtio/block/virtio/io/async_io.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/mod.rs](src/vmm/src/devices/virtio/block/virtio/io/mod.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/sync_io.rs](src/vmm/src/devices/virtio/block/virtio/io/sync_io.rs)
- [src/vmm/src/devices/virtio/block/virtio/request.rs](src/vmm/src/devices/virtio/block/virtio/request.rs)
- [src/vmm/src/devices/virtio/queue.rs](src/vmm/src/devices/virtio/queue.rs)
- [src/vmm/src/devices/virtio/vhost_user.rs](src/vmm/src/devices/virtio/vhost_user.rs)
- [src/vmm/src/test_utils/mod.rs](src/vmm/src/test_utils/mod.rs)
- [src/vmm/src/vmm_config/boot_source.rs](src/vmm/src/vmm_config/boot_source.rs)
- [src/vmm/src/vmm_config/machine_config.rs](src/vmm/src/vmm_config/machine_config.rs)
- [src/vmm/src/vstate/memory.rs](src/vmm/src/vstate/memory.rs)
- [tests/framework/utils_uffd.py](tests/framework/utils_uffd.py)
- [tests/integration_tests/functional/test_uffd.py](tests/integration_tests/functional/test_uffd.py)
- [tests/integration_tests/performance/test_huge_pages.py](tests/integration_tests/performance/test_huge_pages.py)

</details>



This page details the memory backend implementations in Firecracker, specifically focusing on how guest memory is populated during snapshot restoration. Memory backends define the relationship between the guest's physical address space and the host's virtual memory, including support for standard 4K pages, 2MB huge pages, Transparent Huge Pages (THP), and lazy loading via `userfaultfd`.

## Overview

Firecracker supports two primary memory backend types for snapshot restoration. These are configured via the `mem_backend` field in the `LoadSnapshotParams` structure, which contains a `MemBackendConfig` specifying the `backend_type` and `backend_path`.

| Backend | Type | Mechanism | Key Feature |
|---------|------|-----------|-------------|
| **File** | `MemBackendType::File` | `mmap(MAP_PRIVATE)` | Copy-on-write from a file |
| **Uffd** | `MemBackendType::Uffd` | `userfaultfd` | Lazy loading via external process |

Sources: [src/vmm/src/vstate/memory.rs:8-23](), [tests/integration_tests/functional/test_uffd.py:53-56]()

## Memory Backend Implementation Flow

The following diagram illustrates how the VMM selects and initializes the memory backend during the snapshot restoration process.

### Restoration Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "API_Config_Space"
        LoadReq["LoadSnapshotParams<br/>mem_backend: MemBackendConfig"]
    end

    subgraph "VMM_Persist_Logic"
        BackendType{"backend_type"}
        FileFlow["guest_memory_from_file()"]
        UffdFlow["guest_memory_from_uffd()"]
        CreateMem["create_guest_memory()"]
        Handshake["send_uffd_handshake()"]
    end

    subgraph "Memory_Subsystem"
        MmapRegion["MmapRegion"]
        HugePageConfig["HugePageConfig"]
        GuestMemoryMmap["GuestMemoryMmap"]
        GuestRegionMmapExt["GuestRegionMmapExt"]
        RawGuestRegion["RawGuestRegionMmap"]
    end

    LoadReq --> BackendType
    BackendType -->|"File"| FileFlow
    BackendType -->|"Uffd"| UffdFlow
    
    FileFlow --> MmapRegion
    UffdFlow --> CreateMem
    CreateMem --> HugePageConfig
    CreateMem --> RawGuestRegion
    UffdFlow --> Handshake
    
    MmapRegion --> GuestMemoryMmap
    GuestMemoryMmap --> GuestRegionMmapExt
    Handshake -->|"UnixStream"| ExternalHandler["External_Handler_Process"]
```
Sources: [src/vmm/src/vmm_config/machine_config.rs:35-45](), [src/vmm/src/vstate/memory.rs:38-42](), [src/vmm/src/vstate/memory.rs:110-113](), [tests/integration_tests/functional/test_uffd.py:89-109]()

## File Backend

The File backend maps the guest memory snapshot file directly into the Firecracker process address space.

### MAP_PRIVATE Semantics
When using the File backend, Firecracker performs a `MAP_PRIVATE` mapping. This ensures:
1. **Lazy Loading:** Pages are loaded from disk into RAM only when accessed by the guest.
2. **Copy-on-Write (CoW):** Any writes by the guest are stored in private RAM pages; the original snapshot file on disk remains unmodified.

### Implementation and Constraints
Firecracker aligns guest memory to 2 MiB boundaries (`GUEST_MEMORY_ALIGNMENT`) to enable host kernel optimizations [src/vmm/src/vstate/memory.rs:40-42](). This is handled by `RawGuestRegionMmap::allocate_protected`, which rounds the requested size up to the page size and performs trimming to ensure alignment [src/vmm/src/vstate/memory.rs:131-160]().

**Critical Constraint:** The File backend **cannot** be used when `HugePageConfig` is set to `Hugetlbfs2M` for snapshots. Snapshots of microVMs backed with huge pages can only be restored via UFFD [docs/hugepages.md:65-67]().

Sources: [src/vmm/src/vmm_config/machine_config.rs:47-71](), [src/vmm/src/vstate/memory.rs:40-45](), [src/vmm/src/vstate/memory.rs:131-160](), [docs/hugepages.md:65-67]()

## Uffd (userfaultfd) Backend

The Uffd backend enables "Lazy Loading" by delegating page fault handling to an external process. This is the required backend for huge page support during restoration.

### Data Flow and Handshake
When `Uffd` is selected, Firecracker creates anonymous memory regions and registers them with the Linux kernel's `userfaultfd` subsystem. It then hands over control to an external handler via a Unix Domain Socket using `ScmSocket` for file descriptor passing [src/firecracker/examples/uffd/uffd_utils.rs:22-22]().

### Code Entity Space: Uffd Handshake
```mermaid
sequenceDiagram
    participant FC as Firecracker_VMM
    participant EH as External_Handler_uffd_handler
    participant K as Linux_Kernel

    FC->>FC: create_guest_memory(HugePageConfig)
    FC->>K: uffd_register(GuestMemoryRegion)
    FC->>EH: UnixStream::connect(backend_path)
    Note over FC,EH: Handshake via ScmSocket
    FC->>EH: recv_with_fd() + JSON(GuestRegionUffdMapping)
    
    Note over EH: UffdHandler starts loop
    EH->>K: read_event()
    
    K->>EH: UFFD_EVENT_PAGEFAULT
    EH->>EH: serve_pf()
    EH->>EH: populate_from_file()
    EH->>K: uffd.copy(src, dst, len)
    K->>FC: Page populated in Guest Memory
```
Sources: [src/firecracker/examples/uffd/uffd_utils.rs:32-57](), [src/firecracker/examples/uffd/uffd_utils.rs:60-75](), [src/firecracker/examples/uffd/uffd_utils.rs:147-162](), [src/firecracker/examples/uffd/uffd_utils.rs:164-180]()

### GuestRegionUffdMapping
To coordinate with the external handler, Firecracker sends a JSON-serialized list of `GuestRegionUffdMapping` structures [src/firecracker/examples/uffd/uffd_utils.rs:32-42]().

```rust
pub struct GuestRegionUffdMapping {
    pub base_host_virt_addr: u64,
    pub size: usize,
    pub offset: u64,
    pub page_size: usize,
}
```
*   `base_host_virt_addr`: Base host virtual address where the guest memory contents should be populated [src/firecracker/examples/uffd/uffd_utils.rs:33-35]().
*   `size`: Region size [src/firecracker/examples/uffd/uffd_utils.rs:37]().
*   `offset`: Offset in the backend file/buffer where the region contents are [src/firecracker/examples/uffd/uffd_utils.rs:38-39]().
*   `page_size`: The configured page size for this memory region [src/firecracker/examples/uffd/uffd_utils.rs:40-41]().

Sources: [src/firecracker/examples/uffd/uffd_utils.rs:32-42]()

### Lazy Loading Implementation
The external handler (e.g., `on_demand_handler.rs`) waits for page fault events via `Uffd::read_event()` [src/firecracker/examples/uffd/uffd_utils.rs:130-132](). When a vCPU thread accesses a page not yet present, the kernel freezes that thread and sends an event to the handler. The handler identifies the region using `GuestRegionUffdMapping::contains()` [src/firecracker/examples/uffd/uffd_utils.rs:45-49](), calculates the source offset in the backing buffer [src/firecracker/examples/uffd/uffd_utils.rs:165-166](), and uses `uffd.copy()` to resolve the fault [src/firecracker/examples/uffd/uffd_utils.rs:169-170]().

Sources: [src/firecracker/examples/uffd/uffd_utils.rs:147-180](), [src/firecracker/examples/uffd/uffd_utils.rs:164-180]()

## Huge Page Support

Firecracker supports three `HugePageConfig` modes to back guest memory [src/vmm/src/vmm_config/machine_config.rs:35-45]():

1.  **None**: Back guest memory by standard 4K pages [src/vmm/src/vmm_config/machine_config.rs:38-39]().
2.  **Transparent**: Use `madvise(MADV_HUGEPAGE)` for Transparent Huge Pages (THP) [src/vmm/src/vmm_config/machine_config.rs:40-41](). This returns `libc::MADV_HUGEPAGE` via `madvise_flags()` [src/vmm/src/vmm_config/machine_config.rs:75-80]().
3.  **Hugetlbfs2M**: Back guest memory by 2MB `hugetlbfs` pages [src/vmm/src/vmm_config/machine_config.rs:42-44](). This adds `libc::MAP_HUGETLB | libc::MAP_HUGE_2MB` to `mmap` flags [src/vmm/src/vmm_config/machine_config.rs:66-71]().

### Implementation in Backends
*   **Memory Allocation**: Firecracker uses `RawGuestRegionMmap::allocate_protected` which aligns mappings to `GUEST_MEMORY_ALIGNMENT` (2 MiB) [src/vmm/src/vstate/memory.rs:116-134]().
*   **Snapshot Restore**: 
    *   **File Backend**: Only compatible with `HugePageConfig::None`.
    *   **Uffd Backend**: Required for `Hugetlbfs2M`. The `GuestRegionUffdMapping` informs the handler of the `page_size` (2 MiB) to ensure `uffd.copy` operations are correctly aligned [src/firecracker/examples/uffd/uffd_utils.rs:40-41]().

Sources: [src/vmm/src/vmm_config/machine_config.rs:35-94](), [src/vmm/src/vstate/memory.rs:116-134](), [tests/integration_tests/performance/test_huge_pages.py:61-72](), [docs/hugepages.md:1-55]()

## Dirty Page Tracking

Firecracker supports dirty page tracking for incremental snapshots, enabled via `track_dirty_pages` in `MachineConfig` [src/vmm/src/vmm_config/machine_config.rs:127]().

1.  **Mechanism**: Firecracker uses `KVM_MEM_LOG_DIRTY_PAGES` to instruct the kernel to track writes to guest memory [src/vmm/src/vstate/memory.rs:17-17]().
2.  **Snapshotting**: During a differential snapshot, Firecracker retrieves the dirty bitmap from KVM and only saves the modified pages to the snapshot file.
3.  **Limitations**: Enabling dirty page tracking negates huge page performance benefits because KVM establishes guest page tables at 4K granularity even if the host uses huge mappings [docs/hugepages.md:76-79]().

Sources: [src/vmm/src/vmm_config/machine_config.rs:125-127](), [src/vmm/src/vstate/memory.rs:16-18](), [docs/hugepages.md:76-79]()

## Summary of Key Components

| Entity | File Path | Role |
|--------|-----------|------|
| `MachineConfig` | [src/vmm/src/vmm_config/machine_config.rs:108-135]() | Holds memory configuration including `mem_size_mib`, `track_dirty_pages`, and `huge_pages`. |
| `HugePageConfig` | [src/vmm/src/vmm_config/machine_config.rs:36-45]() | Defines page size (4K vs 2M) and associated `mmap` or `madvise` flags. |
| `UffdHandler` | [src/firecracker/examples/uffd/uffd_utils.rs:52-57]() | Manages `userfaultfd` registration and event loop for lazy loading in the external process. |
| `GuestRegionUffdMapping` | [src/firecracker/examples/uffd/uffd_utils.rs:32-42]() | Describes the mapping between host virtual addresses and snapshot file offsets for UFFD handlers. |
| `RawGuestRegionMmap` | [src/vmm/src/vstate/memory.rs:110-113]() | Handles low-level memory allocation and alignment for guest regions. |

Sources: [src/firecracker/examples/uffd/uffd_utils.rs:32-57](), [src/vmm/src/vmm_config/machine_config.rs:36-135](), [src/vmm/src/vstate/memory.rs:110-113]()

---

# Page: Cross-Instance and Cross-Kernel Compatibility

# Cross-Instance and Cross-Kernel Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cpu_templates/boot-protocol.md](docs/cpu_templates/boot-protocol.md)
- [docs/cpu_templates/cpu-templates.md](docs/cpu_templates/cpu-templates.md)
- [docs/cpu_templates/schema.json](docs/cpu_templates/schema.json)
- [docs/network-performance.md](docs/network-performance.md)
- [docs/snapshotting/handling-page-faults-on-snapshot-resume.md](docs/snapshotting/handling-page-faults-on-snapshot-resume.md)
- [docs/snapshotting/versioning.md](docs/snapshotting/versioning.md)
- [tests/integration_tests/functional/test_concurrency.py](tests/integration_tests/functional/test_concurrency.py)
- [tests/integration_tests/functional/test_snapshot_phase1.py](tests/integration_tests/functional/test_snapshot_phase1.py)
- [tests/integration_tests/functional/test_snapshot_restore_cross_kernel.py](tests/integration_tests/functional/test_snapshot_restore_cross_kernel.py)
- [tests/integration_tests/security/test_nv.py](tests/integration_tests/security/test_nv.py)

</details>



## Purpose and Scope

This page describes Firecracker's snapshot compatibility guarantees across different AWS instance types, guest kernel versions, and host kernel versions. It covers which snapshot restore combinations are supported, how compatibility is tested, and the technical implementation of snapshot versioning and state management.

For details on creating and restoring snapshots, see [Snapshot Creation](#5.1) and [Snapshot Restoration](#5.2). For information on memory backend options during restoration, see [Memory Backends](#5.3).

---

## Snapshot Version Compatibility

### Snapshot Format Versions

Firecracker snapshots contain a version identifier that determines format compatibility. The snapshot version is independent of the Firecracker binary version and evolves separately to maintain backward compatibility. Firecracker uses the `serde` crate along with the `bitcode` format to serialize its state [docs/snapshotting/versioning.md:9-11]().

**MicroVM State File Format:**

| Field    | Bits | Description                                               |
| -------- | ---- | --------------------------------------------------------- |
| magic_id | 64   | Firecracker snapshot and architecture (x86_64/aarch64).   |
| version  | M    | The snapshot data format version (`MAJOR.MINOR.PATCH`)    |
| state    | N    | Bitcode blob containing the microVM state.                |
| crc      | 64   | Optional CRC64 sum of magic_id, version and state fields. |

The snapshot format version is of the form `MAJOR.MINOR.PATCH` [docs/snapshotting/versioning.md:52-54](). Because the `bitcode` encoding does not allow for certain backward compatible changes in state structures, every change in the microVM state description results in a bump of the `MAJOR` version [docs/snapshotting/versioning.md:58-61]().

### Version Compatibility Rules

1. A Firecracker binary can restore snapshots created by the same or older snapshot versions it supports [docs/snapshotting/versioning.md:13-15]().
2. The snapshot version is validated during `PUT /snapshot/load`. 
3. Firecracker versions declare support for a specific snapshot data format version [docs/snapshotting/versioning.md:11-12]().

Sources: [docs/snapshotting/versioning.md:9-64]()

---

## Cross-Instance Type Compatibility

### Overview

Cross-instance compatibility refers to the ability to create a snapshot on one host and restore it on another with a different CPU model. Snapshots are not compatible across CPU architectures (x86_64 vs aarch64) and even across different CPU models unless the features exposed to the guest are identical [docs/snapshotting/versioning.md:124-130]().

### Supported Instance Combinations

**Instance Compatibility Constraints:**

- **Architecture boundaries**: ARM snapshots cannot be restored on x86_64 instances and vice versa [docs/snapshotting/versioning.md:124-127]().
- **Vendor boundaries**: AMD and Intel snapshots are not cross-restorable [docs/snapshotting/versioning.md:132-132]().
- **CPU Model Invariance**: Snapshots are compatible only if the CPU features exposed to the guest are an invariant when saving and restoring [docs/snapshotting/versioning.md:127-130]().

**CPU Template Relationship**
```mermaid
graph TB
    subgraph "Code Entity Space"
        CPUT["CpuTemplate (Static/Custom)"]
        VMMB["VmmBuilder"]
        MSR["msr_modifiers"]
        CPUID["cpuid_modifiers"]
        REGS["reg_modifiers (aarch64)"]
        KVM_CAP["kvm_capabilities"]
    end

    subgraph "Natural Language Space"
        HET["Heterogeneous Fleet"]
        HOM["Homogeneous Feature Set"]
        SNAP["Snapshot State"]
    end

    CPUT -->|"Normalizes"| HET
    HET -->|"Becomes"| HOM
    VMMB -->|"Configures"| CPUT
    CPUT -->|"Contains"| MSR
    CPUT -->|"Contains"| CPUID
    CPUT -->|"Contains"| REGS
    CPUT -->|"Contains"| KVM_CAP
    HOM -->|"Serialized to"| SNAP
```

### CPU Template Considerations

CPU templates (e.g., `T2CL`, `T2A`, `V1N1`, `V1N1`) allow representing a heterogeneous fleet as a homogeneous one by masking specific features [docs/cpu_templates/cpu-templates.md:14-17](). Firecracker supports both Static templates (built-in) and Custom templates (JSON-defined) [docs/cpu_templates/cpu-templates.md:32-38](). 

Custom templates allow fine-grained control over `kvm_capabilities`, `cpuid_modifiers`, `msr_modifiers`, and `reg_modifiers` [docs/cpu_templates/schema.json:7-114](). Note that static CPU templates are deprecated as of v1.5.0 in favor of custom templates [docs/cpu_templates/cpu-templates.md:39-46](). 

On aarch64, modifying implementation ID registers like `MIDR_EL1` requires a host kernel with `KVM_CAP_ARM_WRITABLE_IMP_ID_REGS` (Linux 6.15+) [docs/cpu_templates/cpu-templates.md:50-57]().

Sources: [docs/snapshotting/versioning.md:124-139](), [docs/cpu_templates/cpu-templates.md:1-100](), [docs/cpu_templates/schema.json:7-114]()

---

## Cross-Kernel Compatibility

### Guest Kernel Version Compatibility

Firecracker is tested for restoration across different guest kernel versions. The testing infrastructure uses a "Phase 1" and "Phase 2" approach:
1. **Phase 1**: `test_snapshot_phase1` creates snapshots using various guest kernels and CPU templates, populating state like MMDS and recording `CLOCK_MONOTONIC` [tests/integration_tests/functional/test_snapshot_phase1.py:32-113]().
2. **Phase 2**: `test_snap_restore_from_artifacts` restores those snapshots and verifies device state [tests/integration_tests/functional/test_snapshot_restore_cross_kernel.py:102-113]().

### Host Kernel Version Compatibility

The host kernel version affects snapshot compatibility, particularly for KVM state semantics and Userfaultfd (UFFD) availability.

**Host Kernel Compatibility Rules:**
1. **Same-kernel guarantee**: Snapshots can be saved and restored on the same kernel version without issues [docs/snapshotting/versioning.md:88-89]().
2. **Cross-kernel instability**: Operations across different host kernels are considered unstable as saved KVM state might have different semantics [docs/snapshotting/versioning.md:92-95]().
3. **UFFD Implementation**: UFFD creation differs between host kernels. Kernel 5.10 uses the `userfaultfd` syscall, while Kernel 6.1 uses the `/dev/userfaultfd` device [docs/snapshotting/handling-page-faults-on-snapshot-resume.md:27-35]().

**Kernel Compatibility Flow**
```mermaid
graph TD
    subgraph "Snapshot Source (Host)"
        SrcK["Host Kernel (e.g., Linux 5.10)"]
    end
    
    subgraph "Restore Target (Host)"
        DstK_Same["Host Kernel (Linux 5.10)"]
        DstK_Diff["Host Kernel (Linux 6.1)"]
    end
    
    SrcK -->|"Supported"| DstK_Same
    SrcK -.->|"Unstable (Operational Risk)"| DstK_Diff
```

Sources: [docs/snapshotting/versioning.md:86-95](), [tests/integration_tests/functional/test_snapshot_phase1.py:32-113](), [tests/integration_tests/functional/test_snapshot_restore_cross_kernel.py:102-113](), [docs/snapshotting/handling-page-faults-on-snapshot-resume.md:27-35]()

---

## Testing Infrastructure

### Verification Steps

During `test_snap_restore_from_artifacts`, the following components are validated:
- **Clock Monotonic**: Verifies `CLOCK_MONOTONIC` did not jump forward significantly across the snapshot via `_check_guest_monotonic_did_not_jump`, which would indicate a `kvm-clock` regression [tests/integration_tests/functional/test_snapshot_restore_cross_kernel.py:31-45]().
- **MMDS**: Ensures Metadata Service V2 tokens and data stores persist via `_test_mmds` [tests/integration_tests/functional/test_snapshot_restore_cross_kernel.py:65-85]().
- **Devices**: Validates Balloon (memory inflation/deflation), Vsock (connectivity), Block (I/O integrity via `fio`), and Entropy [tests/integration_tests/functional/test_snapshot_restore_cross_kernel.py:148-161]().

**Cross-Kernel Verification Diagram**
```mermaid
sequenceDiagram
    participant P1 as "Phase 1 (test_snapshot_phase1)"
    participant S3 as "Artifact Storage"
    participant P2 as "Phase 2 (test_snap_restore_from_artifacts)"
    
    P1->>P1: "Record CLOCK_MONOTONIC to /tmp/monotonic-before"
    P1->>S3: "Upload Snapshot Artifacts"
    S3->>P2: "Download Artifacts"
    P2->>P2: "vm.restore_from_path(snapshot_dir)"
    P2->>P2: "vm.resume()"
    Note over P2: "Check Monotonic Delta"
    P2->>P2: "Compare /tmp/monotonic-before vs current time.monotonic()"
```

Sources: [tests/integration_tests/functional/test_snapshot_restore_cross_kernel.py:31-161](), [tests/integration_tests/functional/test_snapshot_phase1.py:101-113]()

---

## Limitations and Guarantees

### Known Limitations

1. **External Resources**: The microVM state file links resources by name/path. Tap devices, block devices, and vsock UDS paths must match their original names and locations [docs/snapshotting/versioning.md:104-122]().
2. **Excluded State**: Serial emulation and vsock backend states (the actual host-side socket connections) are not part of the microVM state file and are not persisted [docs/snapshotting/versioning.md:33-35]().
3. **Nested Virtualization**: CPU templates are configured to ensure VMX/SVM are not present in the guest to prevent nested virtualization [tests/integration_tests/security/test_nv.py:4-17]().
4. **Userfaultfd Crashes**: If a custom page fault handler process crashes while Firecracker is resuming, Firecracker will hang indefinitely waiting for the page to be made available [docs/snapshotting/handling-page-faults-on-snapshot-resume.md:141-148]().

### Implementation Details

The persistence logic is implemented in the `snapshot` crate. All Firecracker devices that support state preservation implement the `Persist` trait [docs/snapshotting/versioning.md:142-146]().

Sources: [docs/snapshotting/versioning.md:33-146](), [tests/integration_tests/security/test_nv.py:4-25](), [docs/snapshotting/handling-page-faults-on-snapshot-resume.md:141-150]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/jailer.md](docs/jailer.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [src/jailer/src/cgroup.rs](src/jailer/src/cgroup.rs)
- [src/jailer/src/chroot.rs](src/jailer/src/chroot.rs)
- [src/jailer/src/env.rs](src/jailer/src/env.rs)
- [src/jailer/src/main.rs](src/jailer/src/main.rs)
- [src/jailer/src/resource_limits.rs](src/jailer/src/resource_limits.rs)
- [src/utils/src/arg_parser.rs](src/utils/src/arg_parser.rs)
- [src/utils/src/time.rs](src/utils/src/time.rs)
- [src/utils/src/validators.rs](src/utils/src/validators.rs)

</details>



## Purpose and Scope

This document provides an overview of Firecracker's comprehensive security model and isolation mechanisms. It covers the architectural components that implement security boundaries, process isolation, resource controls, and attack surface reduction. Firecracker is purpose-built for multi-tenant workloads, combining the security of hardware virtualization with the speed of containers [README.md:7-19]().

For detailed implementation of process isolation and sandboxing, see [Jailer](#6.1). For the layered security model and trust boundaries, see [Security Architecture and Threat Model](#6.2). For system call filtering policies, see [Seccomp Filtering](#6.3). For resource exhaustion prevention, see [Rate Limiting and Resource Control](#6.4).

## Security Architecture Overview

Firecracker implements a multi-layered security model centered around the `jailer` binary, which provides comprehensive isolation for the Firecracker VMM process. The security architecture combines several Linux security primitives—including cgroups, namespaces, and seccomp—to create strong isolation boundaries before executing the `firecracker` binary [docs/jailer.md:109-155]().

**Diagram: Multi-Layer Security Architecture**

```mermaid
graph TB
    subgraph HOST["Host Environment"]
        HOST_KERNEL["Linux Kernel<br/>KVM, cgroups, namespaces, seccomp"]
    end
    
    subgraph JAILER_PROC["jailer binary"]
        JAILER_MAIN["main() in src/jailer/src/main.rs"]
        ENV_STRUCT["Env struct in src/jailer/src/env.rs"]
        ENV_RUN["Env::run()"]
    end
    
    subgraph ISOLATION["Isolation Layer"]
        CHROOT_MOD["chroot() / pivot_root()<br/>src/jailer/src/chroot.rs"]
        CGROUP_MOD["CgroupConfiguration<br/>src/jailer/src/cgroup.rs"]
        RLIMITS_MOD["ResourceLimits::install()<br/>src/jailer/src/resource_limits.rs"]
        NETNS_JOIN["Env::join_netns()<br/>CLONE_NEWNET"]
    end
    
    subgraph FC_PROC["firecracker binary"]
        FC_BIN["firecracker process<br/>uid/gid dropped"]
        SECCOMP_FILTERS["apply_filter()<br/>src/vmm/src/seccomp.rs"]
    end
    
    subgraph DEVICES["Device Nodes"]
        DEV_KVM["/dev/kvm"]
        DEV_TUN["/dev/net/tun"]
    end
    
    subgraph GUEST["Guest VM"]
        GUEST_OS["Guest OS<br/>isolated via KVM"]
    end
    
    JAILER_MAIN --> ENV_STRUCT
    ENV_STRUCT --> ENV_RUN
    ENV_RUN --> CHROOT_MOD
    ENV_RUN --> CGROUP_MOD
    ENV_RUN --> RLIMITS_MOD
    ENV_RUN --> NETNS_JOIN
    ENV_RUN --> FC_BIN
    
    FC_BIN --> SECCOMP_FILTERS
    SECCOMP_FILTERS --> GUEST_OS
    
    HOST_KERNEL -.->|enforces| CHROOT_MOD
    HOST_KERNEL -.->|enforces| CGROUP_MOD
    HOST_KERNEL -.->|enforces| SECCOMP_FILTERS
```

Sources: [docs/jailer.md:109-155](), [README.md:125-132](), [src/jailer/src/env.rs:158-170]()

## Key Security Components

### Jailer Process Isolation

The `jailer` binary serves as the primary security enforcement mechanism. It sets up a restricted environment before `exec`-ing the Firecracker VMM [docs/jailer.md:5-9](). It enforces a strict folder hierarchy, drops privileges to a dedicated non-privileged UID/GID, and ensures that only necessary device nodes (like `/dev/kvm` and `/dev/net/tun`) are available within the jail [src/jailer/src/env.rs:30-48]().

**Diagram: Jailer Execution Flow and Code Entities**

```mermaid
flowchart TB
    START["main() in src/jailer/src/main.rs"]
    ENV_NEW["Env::new() in src/jailer/src/env.rs"]
    
    subgraph ENV_RUN_DETAILS["Env::run() Logic"]
        INSTALL_RLIMITS["ResourceLimits::install()<br/>src/jailer/src/resource_limits.rs"]
        SETUP_CGROUPS["CgroupConfigurationBuilder::new()<br/>src/jailer/src/cgroup.rs"]
        CHROOT_CALL["chroot() in src/jailer/src/chroot.rs"]
        EXEC_CMD["Command::exec()<br/>Drop privileges"]
    end
    
    START --> ENV_NEW
    ENV_NEW --> ENV_RUN_DETAILS
```

For detailed information on the jailer's implementation, including the TOCTOU race fix for aarch64 CPU cache files [CHANGELOG.md:82-84](), see [Jailer](#6.1).

Sources: [docs/jailer.md:109-155](), [src/jailer/src/main.rs:159-175](), [src/jailer/src/env.rs:158-170]()

### System Call Filtering (Seccomp)

Firecracker uses advanced, thread-specific seccomp-bpf filters to minimize the host attack surface [README.md:128-128](). Filters are applied to the API thread, the VMM thread, and each vCPU thread independently. This ensures that if one thread is compromised, its ability to interact with the host kernel is strictly limited to the required minimum.

**Table: Seccomp Thread Categories**

| Thread Category | Responsibility |
| :--- | :--- |
| **API Thread** | Handles RESTful HTTP requests via Unix Socket [README.md:93-96](). |
| **VMM Thread** | Manages device emulation, metrics, and event handling. |
| **vCPU Thread** | Executes guest code via KVM; considered untrusted [FAQ.md:104-107](). |

For details on how filters are generated and applied via the `seccompiler` tool, see [Seccomp Filtering](#6.3).

Sources: [README.md:128-128](), [src/firecracker/src/main.rs:1-20](), [Cargo.toml:12-12]()

### Resource Controls and Rate Limiting

To prevent Denial of Service (DoS) attacks and ensure fair resource sharing, Firecracker implements:

1.  **Cgroups**: The jailer places the process into `cgroup v1` or `v2` hierarchies to bound memory and CPU usage [docs/jailer.md:39-51]().
2.  **Resource Limits**: Enforced via `setrlimit`, including `fsize` (maximum file size) and `no-file` (maximum file descriptors) [src/jailer/src/resource_limits.rs:1-20]().
3.  **VirtIO Rate Limiters**: Implemented using a token bucket algorithm to throttle bandwidth and operations for Net, Block, Pmem, and Serial devices [README.md:110-111]().
4.  **Logging Throttling**: Supports per-callsite rate limiting for log messages to prevent log-induced resource exhaustion [CHANGELOG.md:15-19]().

For documentation on rate limiter configuration, see [Rate Limiting and Resource Control](#6.4).

Sources: [docs/jailer.md:79-93](), [src/jailer/src/cgroup.rs:134-152](), [CHANGELOG.md:107-115]()

## Security Boundaries

Firecracker identifies critical trust boundaries in its threat model:

*   **Guest-to-VMM**: The primary boundary. Firecracker minimizes guest-facing functionality (only ~6 emulated devices) to reduce attack surface [FAQ.md:53-66]().
*   **VMM-to-Host**: The secondary boundary. The VMM is restricted by the jailer's sandbox and seccomp filters.
*   **Snapshot Integrity**: Firecracker performs basic sanity checks (64-bit CRC) on VM state files but assumes the host environment and snapshot files are trusted [docs/snapshotting/snapshot-support.md:93-108]().

For a deep dive into the threat containment model, see [Security Architecture and Threat Model](#6.2).

Sources: [FAQ.md:53-66](), [docs/snapshotting/snapshot-support.md:93-108](), [README.md:21-31]()

---

# Page: Jailer

# Jailer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jailer.md](docs/jailer.md)
- [src/jailer/src/cgroup.rs](src/jailer/src/cgroup.rs)
- [src/jailer/src/chroot.rs](src/jailer/src/chroot.rs)
- [src/jailer/src/env.rs](src/jailer/src/env.rs)
- [src/jailer/src/main.rs](src/jailer/src/main.rs)
- [src/jailer/src/resource_limits.rs](src/jailer/src/resource_limits.rs)
- [src/utils/src/arg_parser.rs](src/utils/src/arg_parser.rs)
- [src/utils/src/time.rs](src/utils/src/time.rs)
- [src/utils/src/validators.rs](src/utils/src/validators.rs)
- [tests/framework/defs.py](tests/framework/defs.py)
- [tests/framework/jailer.py](tests/framework/jailer.py)
- [tests/host_tools/cargo_build.py](tests/host_tools/cargo_build.py)
- [tests/integration_tests/functional/test_api_server.py](tests/integration_tests/functional/test_api_server.py)
- [tests/integration_tests/functional/test_cmd_line_start.py](tests/integration_tests/functional/test_cmd_line_start.py)
- [tests/integration_tests/security/test_custom_seccomp.py](tests/integration_tests/security/test_custom_seccomp.py)
- [tests/integration_tests/security/test_jail.py](tests/integration_tests/security/test_jail.py)
- [tests/integration_tests/security/test_seccomp.py](tests/integration_tests/security/test_seccomp.py)

</details>



## Overview

The Jailer is a mandatory security component that isolates Firecracker processes within a hardened execution environment. It creates a multi-layered security boundary using Linux kernel primitives before `exec`'ing into the Firecracker binary. The Jailer is specifically designed for Firecracker and must be used with a statically-linked Firecracker binary (musl-based) of the same version. [docs/jailer.md:5-11]()

**Key Responsibilities:**
- Establish cgroup resource limits (v1 or v2). [src/jailer/src/cgroup.rs:133-152]()
- Create isolated namespaces (Mount, PID, Network). [src/jailer/src/chroot.rs:19-25](), [src/jailer/src/env.rs:80-105](), [src/jailer/src/env.rs:422-435]()
- Build a chroot jail with controlled filesystem access via `pivot_root`. [src/jailer/src/chroot.rs:70-81]()
- Create necessary device nodes (`/dev/kvm`, `/dev/net/tun`, `/dev/urandom`, `/dev/userfaultfd`). [src/jailer/src/env.rs:30-59]()
- Drop privileges to a non-root user/group. [src/jailer/src/env.rs:503-519]()
- Apply resource limits via `setrlimit()`. [src/jailer/src/resource_limits.rs:93-115]()
- Exec into Firecracker with isolation parameters. [src/jailer/src/env.rs:503-519]()

Sources: [src/jailer/src/main.rs:1-23](), [docs/jailer.md:1-11]()

---

## Architecture

### Core Components

The Jailer is implemented as a standalone binary with the following module structure:

```mermaid
graph TB
    Main["main.rs<br/>Entry Point"]
    
    subgraph "Core Execution"
        Env["env::Env<br/>Main orchestrator"]
        ArgParser["arg_parser::ArgParser<br/>CLI parsing"]
    end
    
    subgraph "Isolation Subsystems"
        Cgroup["cgroup::CgroupConfiguration<br/>Resource limits"]
        Chroot["chroot::chroot()<br/>Filesystem isolation"]
        ResLimit["resource_limits::ResourceLimits<br/>setrlimit() wrapper"]
    end
    
    subgraph "Execution Target"
        Firecracker["Firecracker Binary<br/>Exec'd with --id"]
    end
    
    Main --> ArgParser
    ArgParser --> Env
    Env --> Cgroup
    Env --> Chroot
    Env --> ResLimit
    Env -->|"exec()"| Firecracker
    
    Env --> Namespace["Namespace setup<br/>CLONE_NEWPID, setns()"]
    Env --> Devices["Device creation<br/>mknod(), chown()"]
    Env --> PrivDrop["Privilege drop<br/>setuid(), setgid()"]
```

Sources: [src/jailer/src/main.rs:17-23](), [src/jailer/src/env.rs:118-134]()

### Env Struct

The `Env` struct is the central orchestrator that holds all configuration and performs the isolation setup sequence:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `String` | Unique VM identifier (alphanumeric + hyphens, max 64 chars). [src/utils/src/validators.rs:19-33]() |
| `chroot_dir` | `PathBuf` | Full path to chroot jail: `<base>/<exec_name>/<id>/root`. [src/jailer/src/env.rs:166-170]() |
| `exec_file_path` | `PathBuf` | Path to Firecracker binary to exec. [src/jailer/src/env.rs:154-154]() |
| `uid` / `gid` | `u32` | Target user/group ID for privilege drop. [src/jailer/src/env.rs:122-123]() |
| `netns` | `Option<String>` | Path to network namespace to join. [src/jailer/src/env.rs:124-124]() |
| `daemonize` | `bool` | Whether to daemonize via double-fork. [src/jailer/src/env.rs:125-125]() |
| `new_pid_ns` | `bool` | Whether to create new PID namespace via `clone()`. [src/jailer/src/env.rs:126-126]() |
| `cgroup_conf` | `Option<CgroupConfiguration>` | Cgroup v1/v2 configuration. [src/jailer/src/env.rs:131-131]() |
| `resource_limits` | `ResourceLimits` | File size and FD limits. [src/jailer/src/env.rs:132-132]() |
| `uffd_dev_minor` | `Option<u32>` | Minor device number for userfaultfd. [src/jailer/src/env.rs:133-133]() |

Sources: [src/jailer/src/env.rs:118-134]()

---

## Command Line Interface

### Argument Parsing

The Jailer uses `ArgParser` to define and parse command-line arguments. [src/jailer/src/main.rs:162-230]()

**Required Arguments:**
- `--id <id>`: Unique VM identifier. [src/jailer/src/main.rs:162-166]()
- `--exec-file <path>`: Path to Firecracker binary. [src/jailer/src/main.rs:168-172]()
- `--uid <uid>`: User ID to drop privileges to. [src/jailer/src/main.rs:174-178]()
- `--gid <gid>`: Group ID to drop privileges to. [src/jailer/src/main.rs:180-184]()

**Optional Arguments:**
- `--chroot-base-dir <path>`: Base directory for jails (default: `/srv/jailer`). [src/jailer/src/main.rs:186-191]()
- `--cgroup-version <1|2>`: Cgroup version (default: `1`). [src/jailer/src/main.rs:205-210]()
- `--cgroup <file=value>`: Cgroup property to set (repeatable). [src/jailer/src/main.rs:199-203]()
- `--parent-cgroup <path>`: Parent cgroup relative path. [src/jailer/src/main.rs:212-217]()
- `--netns <path>`: Network namespace path. [src/jailer/src/main.rs:193-197]()
- `--resource-limit <resource=value>`: Resource limits (repeatable). [src/jailer/src/main.rs:219-223]()
- `--daemonize`: Daemonize the process. [src/jailer/src/main.rs:225-226]()
- `--new-pid-ns`: Create new PID namespace. [src/jailer/src/main.rs:228-229]()
- `--`: Arguments after this are forwarded to Firecracker. [docs/jailer.md:101-107]()

Sources: [src/jailer/src/main.rs:162-230](), [docs/jailer.md:14-30]()

---

## Execution Flow

### Main Execution Sequence

The Jailer performs a carefully ordered sequence of operations to establish isolation before exec'ing Firecracker. [src/jailer/src/env.rs:613-741]()

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "main_exec()"
    participant Sanitize as "sanitize_process()"
    participant Env as "Env::new()"
    participant Run as "Env::run()"
    participant FC as "Firecracker"
    
    CLI->>Main: argv
    Main->>Sanitize: Close FDs, clean env vars
    Sanitize-->>Main: Process sanitized
    
    Main->>Env: Parse arguments
    Env-->>Main: Env instance
    
    Main->>Run: Execute isolation setup
    
    Note over Run: 1. Copy exec file to chroot
    Note over Run: 2. Join netns (if specified)
    Note over Run: 3. Install resource limits
    Note over Run: 4. Setup cgroups
    Note over Run: 5. Open /dev/null (if daemonize)
    Note over Run: 6. Copy CPU info (aarch64)
    Note over Run: 7. chroot() into jail
    Note over Run: 8. Create folder hierarchy
    Note over Run: 9. mknod device nodes
    Note over Run: 10. chown all to uid:gid
    Note over Run: 11. Double-fork (if daemonize)
    Note over Run: 12. clone() (if new_pid_ns)
    
    Run->>FC: exec() with uid:gid
    FC-->>Run: Never returns (on success)
```

Sources: [src/jailer/src/main.rs:321-355](), [src/jailer/src/env.rs:613-741]()

### Detailed run() Method Flow

```mermaid
graph TB
    Start["Env::run()"]
    
    CopyExec["copy_exec_to_chroot()<br/>Copy Firecracker binary"]
    JoinNetns{"netns<br/>present?"}
    JoinNs["join_netns()<br/>setns(fd, CLONE_NEWNET)"]
    
    ResLimits["resource_limits.install()<br/>setrlimit()"]
    
    Cgroups{"cgroup_conf<br/>present?"}
    SetupCg["setup() cgroups<br/>Create dirs, write values, attach PID"]
    
    Daemonize{"daemonize?"}
    OpenDevNull["Open /dev/null"]
    
    Arch{"aarch64?"}
    CopyCache["copy_cache_info()"]
    CopyMidr["copy_midr_el1_info()"]
    
    Chroot["chroot::chroot()<br/>unshare, pivot_root, chroot"]
    
    SetupFolders["Setup folder hierarchy<br/>/, /dev, /dev/net, /run"]
    
    MknodDev["Create device nodes<br/>/dev/kvm, /dev/net/tun, /dev/urandom"]
    
    Uffd{"uffd_dev_minor<br/>present?"}
    MknodUffd["Create /dev/userfaultfd"]
    
    DaemonizeFork{"daemonize?"}
    DoubleFork["Double-fork + setsid()<br/>Redirect stdio to /dev/null"]
    
    NewPidNs{"new_pid_ns?"}
    ClonePid["exec_into_new_pid_ns()<br/>clone(CLONE_NEWPID)"]
    ExecCmd["exec_command()<br/>Drop uid:gid, exec()"]
    
    Start --> CopyExec
    CopyExec --> JoinNetns
    JoinNetns -->|Yes| JoinNs
    JoinNetns -->|No| ResLimits
    JoinNs --> ResLimits
    
    ResLimits --> Cgroups
    Cgroups -->|Yes| SetupCg
    Cgroups -->|No| Daemonize
    SetupCg --> Daemonize
    
    Daemonize -->|Yes| OpenDevNull
    Daemonize -->|No| Arch
    OpenDevNull --> Arch
    
    Arch -->|Yes| CopyCache
    Arch -->|No| Chroot
    CopyCache --> CopyMidr
    CopyMidr --> Chroot
    
    Chroot --> SetupFolders
    SetupFolders --> MknodDev
    MknodDev --> Uffd
    
    Uffd -->|Yes| MknodUffd
    Uffd -->|No| DaemonizeFork
    MknodUffd --> DaemonizeFork
    
    DaemonizeFork -->|Yes| DoubleFork
    DaemonizeFork -->|No| NewPidNs
    DoubleFork --> NewPidNs
    
    NewPidNs -->|Yes| ClonePid
    NewPidNs -->|No| ExecCmd
    ClonePid --> ExecCmd
```

Sources: [src/jailer/src/env.rs:613-741]()

---

## Isolation Mechanisms

### Cgroup Management

The Jailer supports both cgroup v1 and v2 through a unified interface. Cgroups enforce resource limits on the Firecracker process. [src/jailer/src/cgroup.rs:133-152]()

**Cgroup Configuration Structure:**

```mermaid
graph TB
    CgroupConf["CgroupConfiguration<br/>enum"]
    
    V1["V1(HashMap&lt;String, CgroupV1&gt;)<br/>Controller-based hierarchy"]
    V2["V2(HashMap&lt;String, CgroupV2&gt;)<br/>Unified hierarchy"]
    
    CgroupConf --> V1
    CgroupConf --> V2
    
    subgraph "CgroupV1"
        V1Base["CgroupBase<br/>properties, location"]
        V1Depth["cg_parent_depth<br/>Nested hierarchy depth"]
        V1Base --> InheritParent["inherit_from_parent()<br/>Propagate values from parent"]
    end
    
    subgraph "CgroupV2"
        V2Base["CgroupBase<br/>properties, location"]
        V2Controllers["available_controllers<br/>Detected from cgroup.controllers"]
        V2Base --> SubtreeCtrl["write_all_subtree_control()<br/>Enable controllers recursively"]
    end
    
    V1 --> V1Base
    V1 --> V1Depth
    V2 --> V2Base
    V2 --> V2Controllers
```

Sources: [src/jailer/src/cgroup.rs:133-242]()

### Namespace Isolation

The Jailer can create or join multiple Linux namespaces:

| Namespace | When Created | Method | Purpose |
|-----------|--------------|--------|---------|
| **Mount** | Always | `unshare(libc::CLONE_NEWNS)` in `chroot()` | Isolate filesystem mounts. [src/jailer/src/chroot.rs:23-25]() |
| **PID** | `--new-pid-ns` | `clone(NULL, libc::CLONE_NEWPID)` | Isolate process tree; Firecracker becomes init (PID 1). [src/jailer/src/env.rs:85-105]() |
| **Network** | `--netns <path>` | `libc::setns(fd, libc::CLONE_NEWNET)` | Join existing network namespace. [src/jailer/src/env.rs:422-435]() |

**PID Namespace Creation:**

When `--new-pid-ns` is specified, the Jailer uses a raw `clone()` syscall with `CLONE_NEWPID` to spawn Firecracker into a new PID namespace. [src/jailer/src/env.rs:85-105]()

Sources: [src/jailer/src/env.rs:328-383](), [src/jailer/src/env.rs:85-105]()

### Chroot Jail Construction

The `chroot()` function establishes a hardened jail using modern Linux mount semantics, specifically `pivot_root`. [src/jailer/src/chroot.rs:19-101]()

**Chroot Setup Steps:**

```mermaid
graph TB
    Start["chroot(path)"]
    
    Unshare["unshare(CLONE_NEWNS)<br/>Enter new mount namespace"]
    
    MountSlave["mount(NULL, '/', NULL,<br/>MS_SLAVE | MS_REC, NULL)<br/>Change propagation to SLAVE"]
    
    BindMount["mount(path, path, NULL,<br/>MS_BIND | MS_REC, NULL)<br/>Bind mount jail over itself"]
    
    Chdir["set_current_dir(path)<br/>Change to jail directory"]
    
    MkdirOld["mkdir('old_root')<br/>Create pivot_root target"]
    
    PivotRoot["syscall(SYS_pivot_root,<br/>'.', 'old_root')<br/>Swap root and old_root"]
    
    ChdirRoot["chdir('/')<br/>Ensure in new root"]
    
    Umount["umount2('old_root', MNT_DETACH)<br/>Detach old root"]
    
    Rmdir["rmdir('old_root')<br/>Remove old_root dir"]
    
    End["Jailed in new root"]
    
    Start --> Unshare
    Unshare --> MountSlave
    MountSlave --> BindMount
    BindMount --> Chdir
    Chdir --> MkdirOld
    MkdirOld --> PivotRoot
    PivotRoot --> ChdirRoot
    ChdirRoot --> Umount
    Umount --> Rmdir
    Rmdir --> End
```

Sources: [src/jailer/src/chroot.rs:19-101]()

### Resource Limits

Resource limits are enforced via `setrlimit()` syscalls. [src/jailer/src/resource_limits.rs:104-115]()

| Resource | Argument | Default | Purpose |
|----------|----------|---------|---------|
| `RLIMIT_FSIZE` | `--resource-limit fsize=<bytes>` | Unlimited | Max file size created by process. [src/jailer/src/resource_limits.rs:14-14]() |
| `RLIMIT_NOFILE` | `--resource-limit no-file=<count>` | 2048 | Max number of open FDs. [src/jailer/src/resource_limits.rs:12-16]() |

Sources: [src/jailer/src/resource_limits.rs:18-90](), [src/jailer/src/env.rs:622-623]()

### Privilege Dropping

After isolation setup, the Jailer drops privileges by using the `uid()` and `gid()` methods of `std::process::Command` before the final `exec`. [src/jailer/src/env.rs:503-519]()

---

## aarch64 Specific Isolation

### CPU Cache Info Race Fix (TOCTOU)

On aarch64, Firecracker requires access to CPU cache information (e.g., `/sys/devices/system/cpu/cpu0/cache`). The jailer copies this information into the jail. To prevent a Time-of-Check to Time-of-Use (TOCTOU) race condition where a malicious actor could replace the cache file with a symlink after validation but before ownership change, the jailer uses `O_NOFOLLOW` and `fchown`. [src/jailer/src/env.rs:138-156]()

The function `create_owned_file_with_data` ensures that the file is created exclusively and ownership is changed via the file descriptor (`fchown`), preventing symlink attacks. [src/jailer/src/env.rs:145-156]()

Sources: [src/jailer/src/env.rs:138-156]()

---

## Chroot Directory Structure

### Directory Hierarchy

The Jailer creates a specific directory structure for each jailed instance. [src/jailer/src/env.rs:60-67]()

```
<chroot_base>/                    (default: /srv/jailer)
└── <exec_file_name>/             (e.g., "firecracker")
    └── <id>/                     (unique instance ID)
        ├── root/                 (chroot jail root)
        │   ├── firecracker       (copied executable)
        │   ├── firecracker.pid   (PID file, if --new-pid-ns)
        │   ├── dev/
        │   │   ├── kvm           (mknod: 10, 232)
        │   │   ├── urandom       (mknod: 1, 9)
        │   │   ├── userfaultfd   (mknod: 10, dynamic minor)
        │   │   └── net/
        │   │       └── tun       (mknod: 10, 200)
        │   ├── run/              (for API socket)
```

Sources: [src/jailer/src/env.rs:60-66](), [docs/jailer.md:117-191]()

### Device Node Creation

The Jailer creates device nodes using `mknod()` with specific major/minor numbers. [src/jailer/src/env.rs:30-59]()

| Device | Path | Major | Minor | Purpose |
|--------|------|-------|-------|---------|
| `/dev/kvm` | Fixed | 10 | 232 | KVM interface. [src/jailer/src/env.rs:33-35]() |
| `/dev/net/tun` | Fixed | 10 | 200 | TAP device creation. [src/jailer/src/env.rs:39-41]() |
| `/dev/urandom` | Fixed | 1 | 9 | Entropy source. [src/jailer/src/env.rs:45-47]() |
| `/dev/userfaultfd` | Dynamic | 10 | Parsed | Snapshot restore. [src/jailer/src/env.rs:57-58]() |

Sources: [src/jailer/src/env.rs:33-58](), [src/jailer/src/env.rs:405-420](), [src/jailer/src/env.rs:650-677]()

---

## Daemonization

When `--daemonize` is specified, the Jailer uses the double-fork method to create a daemon process. [src/jailer/src/env.rs:682-732]()

```mermaid
sequenceDiagram
    participant Parent as "Jailer Parent"
    participant Child as "Jailer Child"
    participant GrandChild as "Jailer GrandChild"
    participant FC as "Firecracker"
    
    Note over Parent: Open /dev/null before chroot
    Parent->>Child: fork()
    Parent->>Parent: exit(0)
    
    Child->>Child: setsid()<br/>New session
    
    Child->>GrandChild: fork()
    Child->>Child: exit(0)
    
    GrandChild->>GrandChild: dup2(dev_null_fd, STDIN/OUT/ERR)
    GrandChild->>FC: exec(firecracker)
```

Sources: [src/jailer/src/env.rs:631-635](), [src/jailer/src/env.rs:682-732](), [docs/jailer.md:94-95]()

---

## Process Sanitization

Before isolation setup, the Jailer sanitizes the process to prevent information leakage. [src/jailer/src/main.rs:253-295]()

### File Descriptor Cleanup

The Jailer closes all inherited file descriptors except standard I/O (0, 1, 2). It uses the `close_range` syscall if available (Linux >= 5.9). [src/jailer/src/main.rs:260-280]()

Sources: [src/jailer/src/main.rs:253-295]()

---

## Implementation Notes

### Safety Considerations

The Jailer makes extensive use of `unsafe` blocks for syscalls. [src/jailer/src/env.rs:74-78](), [src/jailer/src/env.rs:87-104]()

- `libc::dup2()`: Safe because parameters are valid file descriptors.
- `libc::clone()`: Safe because stack pointer and flags are valid.
- `libc::syscall(libc::SYS_pivot_root, ...)`: Safe because paths are valid CStr.

Sources: [src/jailer/src/env.rs:74-78](), [src/jailer/src/env.rs:87-104]()

### Cgroup Version Detection

The Jailer automatically detects cgroup mount points by parsing `/proc/mounts` using a regex that captures the version and mount options. [src/jailer/src/cgroup.rs:42-82]()

Sources: [src/jailer/src/cgroup.rs:35-91]()

---

## Summary

The Jailer implements defense-in-depth by layering multiple isolation mechanisms before exec'ing Firecracker:

1. **Process Sanitization**: Close inherited FDs, clear environment. [src/jailer/src/main.rs:253-295]()
2. **Filesystem Isolation**: Chroot jail with controlled device nodes. [src/jailer/src/chroot.rs:19-101]()
3. **Resource Isolation**: Cgroups for CPU, memory, I/O limits. [src/jailer/src/cgroup.rs:133-152]()
4. **Namespace Isolation**: PID and network namespace separation. [src/jailer/src/env.rs:85-105](), [src/jailer/src/env.rs:422-435]()
5. **Resource Limits**: Hard limits on files and file descriptors. [src/jailer/src/resource_limits.rs:93-115]()
6. **Privilege Dropping**: Run as non-root user/group. [src/jailer/src/env.rs:503-519]()

Sources: [src/jailer/src/env.rs:613-741](), [docs/jailer.md:1-11]()

---

# Page: Security Architecture and Threat Model

# Security Architecture and Threat Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api_requests/block-io-engine.md](docs/api_requests/block-io-engine.md)
- [docs/api_requests/block-vhost-user.md](docs/api_requests/block-vhost-user.md)
- [docs/design.md](docs/design.md)
- [docs/jailer.md](docs/jailer.md)
- [docs/prod-host-setup.md](docs/prod-host-setup.md)
- [src/jailer/src/cgroup.rs](src/jailer/src/cgroup.rs)
- [src/jailer/src/chroot.rs](src/jailer/src/chroot.rs)
- [src/jailer/src/env.rs](src/jailer/src/env.rs)
- [src/jailer/src/main.rs](src/jailer/src/main.rs)
- [src/jailer/src/resource_limits.rs](src/jailer/src/resource_limits.rs)
- [src/utils/src/arg_parser.rs](src/utils/src/arg_parser.rs)
- [src/utils/src/time.rs](src/utils/src/time.rs)
- [src/utils/src/validators.rs](src/utils/src/validators.rs)

</details>



## Purpose and Scope

This document describes Firecracker's security architecture, threat model, and defense-in-depth mechanisms that enable secure multi-tenant workload execution. It details the isolation boundaries, privilege separation, and attack surface reduction techniques implemented in Firecracker.

For operational security recommendations and host configuration, see the [Production Host Setup documentation](docs/prod-host-setup.md:1-10)(). For the Jailer tool specifically, see [Jailer](#layer-1-jailer-setup-and-isolation). For seccomp filter details, see [Seccomp Filtering](#layer-21-seccomp-filtering-details).

## Threat Model

Firecracker's threat model assumes:

**Trusted Components:**
- Host operating system and kernel [docs/prod-host-setup.md:3-6]().
- Firecracker binary and Jailer binary [docs/jailer.md:5-10]().
- Host filesystem and storage [docs/prod-host-setup.md:99-103]().
- API communication channel (Unix socket) [docs/jailer.md:61-62]().

**Untrusted Components:**
- Guest operating system and all guest userspace code [docs/design.md:83-85]().
- Guest vCPU threads (considered malicious once started) [docs/design.md:83-85]().
- Guest-accessible device emulation paths [docs/design.md:83-85]().
- Any data originating from the guest [docs/prod-host-setup.md:46-51]().

**Threat Scenarios:**
- **Guest Escape**: Malicious guest code attempts to break VM isolation to access host resources or other guests [docs/design.md:81-93]().
- **Resource Exhaustion**: Guest attempts to consume unbounded host CPU, memory, disk, or network resources [docs/prod-host-setup.md:110-117]().
- **Side Channel Attacks**: Guest attempts to extract information from other tenants via hardware side channels [docs/design.md:81-93]().
- **Host Compromise via Guest**: Guest exploits vulnerabilities in device emulation or KVM to compromise the host [docs/design.md:81-93]().
- **Denial of Service**: Guest attempts to make the host or other guests unavailable [docs/prod-host-setup.md:81-84]().

Sources: [docs/design.md:81-93](), [docs/prod-host-setup.md:1-10](), [docs/jailer.md:5-10]()

## Defense-in-Depth Security Layers

Firecracker implements multiple nested security boundaries to contain threats:

```mermaid
graph TB
    subgraph Layer0["Layer 0: Host Kernel + KVM"]
        HostKernel["Host Linux Kernel"]
        KVMModule["KVM Module<br/>Hardware Virtualization"]
        EPT["Extended Page Tables<br/>Memory Isolation"]
    end
    
    subgraph Layer1["Layer 1: Jailer (Privileged Setup)"]
        JailerBinary["jailer binary<br/>Runs as root initially"]
        CreateCgroups["cgroup setup<br/>Resource limits"]
        CreateNamespaces["namespace setup<br/>PID/Net/Mount/IPC"]
        SetupChroot["chroot jail<br/>Filesystem isolation"]
        DropPrivileges["Drop privileges<br/>setuid/setgid to unique UID"]
    end
    
    subgraph Layer2["Layer 2: Firecracker Process (Unprivileged)"]
        FCProcess["firecracker binary<br/>Unprivileged UID/GID"]
        SeccompFilters["Seccomp BPF filters<br/>Per-thread syscall whitelists"]
        RateLimiters["Rate limiters<br/>Token bucket algorithm"]
        ResourceLimits["rlimits<br/>FD/memory constraints"]
    end
    
    subgraph Layer3["Layer 3: KVM Virtualization Boundary"]
        KVMAPI["KVM_CREATE_VM<br/>KVM_CREATE_VCPU<br/>KVM_SET_USER_MEMORY_REGION"]
        MMIOTraps["MMIO/PIO traps<br/>VM exits to VMM"]
        MemoryMapping["Guest memory mapping<br/>Isolated address space"]
    end
    
    subgraph Layer4["Layer 4: vCPU Threads (Untrusted)"]
        VCPUThreads["vCPU threads<br/>Execute guest code via KVM_RUN"]
        GuestCode["Guest kernel + userspace<br/>Fully untrusted"]
    end
    
    HostKernel --> KVMModule
    KVMModule --> EPT
    
    JailerBinary --> CreateCgroups
    JailerBinary --> CreateNamespaces
    JailerBinary --> SetupChroot
    JailerBinary --> DropPrivileges
    
    DropPrivileges --> FCProcess
    
    FCProcess --> SeccompFilters
    FCProcess --> RateLimiters
    FCProcess --> ResourceLimits
    
    FCProcess --> KVMAPI
    KVMAPI --> MMIOTraps
    KVMAPI --> MemoryMapping
    
    MMIOTraps --> VCPUThreads
    MemoryMapping --> VCPUThreads
    VCPUThreads --> GuestCode
    
    CreateCgroups -.->|Constrains| FCProcess
    CreateNamespaces -.->|Isolates| FCProcess
    SetupChroot -.->|Jails| FCProcess
```

**Defense-in-Depth Security Layers**

Each layer provides independent security guarantees. Compromise of one layer does not immediately compromise outer layers.

Sources: [docs/design.md:81-93](), [docs/prod-host-setup.md:85-168](), [docs/jailer.md:111-155]()

## Layer 1: Jailer Setup and Isolation

The `jailer` binary establishes the initial security boundaries before executing Firecracker. It runs with elevated privileges to create isolation mechanisms, then drops privileges completely.

```mermaid
sequenceDiagram
    participant Root as Root Process
    participant Jailer as "jailer::main"
    participant Env as "jailer::env::Env"
    participant Chroot as "jailer::chroot"
    participant Cgroups as "jailer::cgroup"
    participant FC as firecracker binary
    
    Root->>Jailer: Execute as root
    Jailer->>Env: Env::new(arguments)
    Note over Env: Validates ID, paths, UID/GID
    
    Jailer->>Cgroups: CgroupConfigurationBuilder::new()
    Note over Cgroups: /sys/fs/cgroup/<br/>Set CPU/memory/IO limits
    
    Jailer->>Jailer: libc::unshare(CLONE_NEWNS)
    
    Jailer->>Chroot: chroot::chroot(jail_path)
    Note over Chroot: Restricted filesystem view via pivot_root
    
    Jailer->>Jailer: libc::setresuid(uid) / libc::setresgid(gid)
    Note over Jailer: Drop all privileges
    
    Jailer->>FC: libc::execve("firecracker", ...)
```

**Jailer Execution Flow**

### Jailer Command Line

The jailer is invoked with isolation parameters [docs/jailer.md:14-30]():

```bash
jailer --id <unique-vm-id> \
       --uid <unprivileged-uid> \
       --gid <unprivileged-gid> \
       --exec-file /path/to/firecracker \
       --chroot-base-dir /srv/jailer \
       --netns /var/run/netns/my_netns \
       --cgroup-version <cgroup_version> \
       --cgroup cpu.shares=10 \
       --cgroup memory.limit_in_bytes=134217728 \
       --resource-limit no-file=1024 \
       -- --api-sock /run/firecracker.socket
```

### Isolation Mechanisms

| Mechanism | Purpose | Configuration |
|-----------|---------|---------------|
| **chroot / pivot_root** | Filesystem isolation | `--chroot-base-dir`, creates `<chroot_base>/<exec_name>/<id>/root` [docs/jailer.md:117-119](). Uses `pivot_root` for hardening [src/jailer/src/chroot.rs:17-19](). |
| **cgroups v1/v2** | Resource limits (CPU, memory, I/O) | `--cgroup` parameters [docs/jailer.md:43-51](). Handled by `CgroupConfigurationBuilder` [src/jailer/src/cgroup.rs:135-140](). |
| **PID namespace** | Process isolation | `--new-pid-ns` (uses `libc::SYS_clone` with `CLONE_NEWPID`) [src/jailer/src/env.rs:85-105](). |
| **Network namespace** | Network isolation | `--netns <path>` (uses `libc::setns`) [src/jailer/src/main.rs:136](). |
| **Mount namespace** | Mount point isolation | Created via `libc::unshare(libc::CLONE_NEWNS)` [src/jailer/src/chroot.rs:20-25](). |
| **rlimits** | Process resource limits | `--resource-limit` (e.g., `no-file`, `fsize`) [docs/jailer.md:79-84](). Installed via `ResourceLimits::install()` [src/jailer/src/resource_limits.rs:92-102](). |

### Unique UID/GID per microVM

For maximum isolation, each microVM should run with a unique UID/GID combination [docs/prod-host-setup.md:105-108](). This prevents file access between different microVM processes even if other isolation layers are breached. In the `jailer` implementation, the `Env` struct holds the `uid` and `gid` which are used during the privilege dropping phase [src/jailer/src/env.rs:118-134]().

Sources: [docs/jailer.md](), [docs/prod-host-setup.md:85-116](), [src/jailer/src/env.rs:118-134](), [src/jailer/src/main.rs:24-155](), [src/jailer/src/chroot.rs:17-101](), [src/jailer/src/resource_limits.rs:92-102]()

## Layer 2: Firecracker Process Security

After the jailer drops privileges, the Firecracker process runs completely unprivileged with multiple additional constraints.

### Thread Architecture and Security Domains

```mermaid
graph TB
    subgraph APIThread["API Thread<br/>(Never in fast path)"]
        APIServer["ApiServer<br/>Unix socket listener"]
    end
    
    subgraph VMMThread["VMM Thread<br/>(Device emulation)"]
        EventManager["EventManager<br/>epoll event loop"]
        VirtioDevice["VirtioDevice<br/>Block/Net/Vsock"]
        RateLimiter["RateLimiter<br/>Token buckets"]
    end
    
    subgraph VCPUThreads["vCPU Threads<br/>(Untrusted)"]
        VCPU1["Vcpu::run_emulation() loop"]
    end
    
    subgraph SecurityBoundaries["Security Boundaries"]
        SeccompBPF["Seccomp BPF programs"]
    end
    
    APIServer -.->|Internal Communication| EventManager
    EventManager --> VirtioDevice
    VirtioDevice --> RateLimiter
    
    VirtioDevice -.->|Event Notification| VCPU1
    
    SeccompBPF -.->|Enforces on| APIThread
    SeccompBPF -.->|Enforces on| VMMThread
    SeccompBPF -.->|Enforces on| VCPUThreads
```

**Firecracker Thread Security Model**

### Thread Seccomp Filters

Each thread type has a tailored seccomp filter that whitelists only necessary syscalls [docs/prod-host-setup.md:13-18]():

| Thread Type | Filter Scope | Key Allowed Syscalls |
|-------------|--------------|----------------------|
| **API** | Most permissive | `accept4`, `recvfrom`, `sendto`, `epoll_wait`, `read`, `write`, `open` |
| **VMM** | Medium restrictive | `epoll_wait`, `read`, `write`, `writev`, `io_uring_enter` (for Async IO), `futex` |
| **vCPU** | Most restrictive | `ioctl` (KVM only), `futex`, `sigaltstack` |

**Default Behavior**: Firecracker uses built-in seccomp filters by default. The `--seccomp-filter` or `--no-seccomp` flags (strongly discouraged) modify this behavior [docs/prod-host-setup.md:23-24]().

Sources: [docs/prod-host-setup.md:13-24](), [docs/design.md:81-93]()

## Layer 2.1: Seccomp Filtering Details

Seccomp-BPF (Berkeley Packet Filter) provides syscall filtering at the kernel level. Firecracker applies filters immediately after thread creation, before any untrusted code executes.

### Violation Handling

When a filtered syscall is attempted:
1. Kernel immediately sends `SIGSYS` to the thread [docs/prod-host-setup.md:71-73]().
2. Firecracker's signal handler logs the violation [docs/prod-host-setup.md:71-73]().
3. Process terminates (custom signal handlers write logs and flush metrics, though they are not async-signal-safe) [docs/prod-host-setup.md:74-80]().

Sources: [docs/prod-host-setup.md:13-24](), [docs/prod-host-setup.md:71-84]()

## Layer 2.2: Resource Control and Rate Limiting

### Token Bucket Rate Limiters

Firecracker's device-level rate limiters use a dual token bucket algorithm to control bandwidth (bytes/sec) and operations (ops/sec) [docs/design.md:131-144](). These are used for block devices, network interfaces, and persistent memory devices.

```mermaid
graph LR
    subgraph RateLimiter["TokenBucket"]
        Bandwidth["size: bytes<br/>refill_rate: bytes/ms"]
        Ops["size: count<br/>refill_rate: ops/ms"]
    end
    
    subgraph Request["I/O Request"]
        Data["Payload Size"]
        Op["1 Operation"]
    end
    
    Request -->|Check| RateLimiter
    RateLimiter -->|Tokens Available| Process["Allow Request"]
    RateLimiter -->|No Tokens| Queue["Throttle/Wait for Refill"]
```

**Rate Limiter Token Bucket Logic**

### Additional Resource Limits

| Limit Type | Mechanism | Configuration | Purpose |
|------------|-----------|---------------|---------|
| **File Descriptors** | `setrlimit(RLIMIT_NOFILE)` | Jailer `--resource-limit no-file=1024` | Prevent FD exhaustion [docs/jailer.md:83-84](). Defaults to 2048 if not set [src/jailer/src/resource_limits.rs:12](). |
| **File Size** | `setrlimit(RLIMIT_FSIZE)` | Jailer `--resource-limit fsize=<bytes>` | Limit disk writes [docs/jailer.md:83-84](). |

Sources: [docs/prod-host-setup.md:118-166](), [docs/jailer.md:79-84](), [src/jailer/src/resource_limits.rs:12-24](), [src/jailer/src/env.rs:132]()

## Layer 3: KVM Virtualization Boundary

The KVM hypervisor provides hardware-enforced isolation between guest and host.

### KVM Memory Isolation

Guest memory is isolated using hardware virtualization features (EPT on Intel, NPT on AMD). Firecracker uses `KVM_SET_USER_MEMORY_REGION` to map guest physical memory to the Firecracker process's virtual address space [docs/design.md:71-80]().

Sources: [docs/design.md:81-93](), [src/jailer/src/env.rs:30-35]()

## Layer 4: vCPU Threads - Untrusted Execution

Once a vCPU thread begins executing guest code via `KVM_RUN`, it is treated as **completely untrusted**.

### CPU Hardening and Templates

Firecracker uses CPU templates to normalize the CPUID and MSR features exposed to the guest, masking out host-specific features and reducing the attack surface [docs/design.md:118-121]().

Sources: [docs/design.md:118-121]()

## Vhost-User Security Considerations

When using the vhost-user block device (developer preview), guest memory must be shared with an external backend process via `memfd_create` and `MAP_SHARED` [docs/api_requests/block-vhost-user.md:111-116]().

- **Memory Exposure**: Any process with access to Firecracker's `procfs` tree can map the `memfd` and observe guest memory [docs/api_requests/block-vhost-user.md:120-135]().
- **Backend Isolation**: Backends interact with guest Virtio queues and should be jailed independently to prevent guest-to-backend-to-host escapes [docs/api_requests/block-vhost-user.md:150-156]().

Sources: [docs/api_requests/block-vhost-user.md:109-159]()

## Production Security Checklist

- [ ] **Always use Jailer**: Never run Firecracker directly in production [docs/prod-host-setup.md:87-91]().
- [ ] **Unique UID/GID**: Allocate unique UID/GID for each microVM instance [docs/prod-host-setup.md:105-108]().
- [ ] **Seccomp Filters**: Use default built-in filters; do not use `--no-seccomp` [docs/prod-host-setup.md:20-24]().
- [ ] **Resource Limits**: Configure CPU, memory, and I/O limits via jailer/cgroups [docs/prod-host-setup.md:110-116]().
- [ ] **Serial Device**: Disable in guest kernel with `8250.nr_uarts=0` and use rate limiting if enabled [docs/prod-host-setup.md:37-40]().
- [ ] **Log Management**: Use bounded log storage (e.g., `journald` or `logrotate`) [docs/prod-host-setup.md:46-54]().

Sources: [docs/prod-host-setup.md:1-166]()

---

# Page: Seccomp Filtering

# Seccomp Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/seccomp.md](docs/seccomp.md)
- [docs/seccompiler.md](docs/seccompiler.md)
- [resources/seccomp/aarch64-unknown-linux-musl.json](resources/seccomp/aarch64-unknown-linux-musl.json)
- [resources/seccomp/x86_64-unknown-linux-musl.json](resources/seccomp/x86_64-unknown-linux-musl.json)
- [src/firecracker/examples/seccomp/jailer.rs](src/firecracker/examples/seccomp/jailer.rs)
- [src/firecracker/examples/seccomp/panic.rs](src/firecracker/examples/seccomp/panic.rs)
- [src/firecracker/src/seccomp.rs](src/firecracker/src/seccomp.rs)
- [src/seccompiler/src/lib.rs](src/seccompiler/src/lib.rs)
- [src/vmm/src/devices/virtio/net/mod.rs](src/vmm/src/devices/virtio/net/mod.rs)
- [src/vmm/src/devices/virtio/net/tap.rs](src/vmm/src/devices/virtio/net/tap.rs)
- [src/vmm/src/seccomp.rs](src/vmm/src/seccomp.rs)

</details>



## Purpose and Scope

This document describes Firecracker's seccomp-bpf (Berkeley Packet Filter) filtering system, which restricts the host system calls Firecracker can use. Seccomp filtering provides defense-in-depth by reducing the kernel attack surface exposed to each thread based on its operational requirements [docs/seccomp.md:1-5]().

For information about the outer isolation boundary (cgroups, namespaces, chroot), see [Security Architecture and Threat Model](#6.2).

## Architecture Overview

Firecracker implements thread-specific seccomp filters that enforce syscall whitelists tailored to each thread's role [docs/seccomp.md:7-12](). The system uses distinct filter profiles defined in JSON resources:

| Thread Type | Filter Profile | Primary Purpose | Syscall Scope |
|------------|---------------|-----------------|---------------|
| VMM Thread | `vmm` | Event loop, device emulation, VM management | Broadest whitelist (file I/O, networking, KVM ioctls) |
| vCPU Threads | `vcpu` | Guest code execution | Minimal whitelist (mostly `KVM_RUN` ioctl) |
| API Thread | `api` | HTTP API server | Network-oriented syscalls |

The filters are compiled from JSON definitions at build or launch time into BPF bytecode [docs/seccompiler.md:5-8](). At runtime, each thread applies its corresponding filter using the `prctl` and `seccomp` syscalls [src/vmm/src/seccomp.rs:112-133]().

Sources: [resources/seccomp/x86_64-unknown-linux-musl.json:2-5](), [resources/seccomp/aarch64-unknown-linux-musl.json:2-5](), [docs/seccomp.md:7-12](), [docs/seccompiler.md:3-7](), [src/vmm/src/seccomp.rs:112-133]()

### Thread-to-Filter Association

The following diagram bridges the logical thread roles to the code entities that manage their respective seccomp filters.

```mermaid
graph TB
    subgraph "Thread Categories"
        VMMThread["VMM Thread<br/>(vmm category)"]
        APIThread["API Thread<br/>(api category)"]
        VCPUThread["vCPU Thread<br/>(vcpu category)"]
    end
    
    subgraph "BpfThreadMap (HashMap<String, Arc<BpfProgram>>)"
        VMM_BPF["'vmm' -> Arc<Vec<u64>>"]
        VCPU_BPF["'vcpu' -> Arc<Vec<u64>>"]
        API_BPF["'api' -> Arc<Vec<u64>>"]
    end
    
    VMMThread -->|"applies"| VMM_BPF
    APIThread -->|"applies"| API_BPF
    VCPUThread -->|"applies"| VCPU_BPF
    
    VMM_BPF -.->|"prctl(PR_SET_NO_NEW_PRIVS)"| Kernel["/Linux Kernel/"]
    VCPU_BPF -.->|"syscall(SYS_seccomp, ...)"| Kernel
    API_BPF -.->|"apply_filter()"| Kernel
```

**Diagram: Thread-Specific Seccomp Filter Assignment**

Sources: [src/vmm/src/seccomp.rs:26-26](), [src/firecracker/src/seccomp.rs:10-10](), [docs/seccomp.md:7-12](), [src/vmm/src/seccomp.rs:94-137]()

## Seccompiler Tooling

Firecracker uses a specialized tool called `seccompiler` to transform human-readable JSON filter definitions into optimized BPF bytecode [docs/seccompiler.md:5-8]().

### Seccompiler-bin
`seccompiler-bin` is the executable that performs the compilation. It supports target-specific architectures (`x86_64`, `aarch64`) and can output a serialized binary format (bitcode) or raw BPF bytecode per thread using the `--split-output` flag [docs/seccompiler.md:18-35]().

Sources: [docs/seccompiler.md:5-11](), [docs/seccompiler.md:18-35](), [src/seccompiler/src/lib.rs:60-66]()

### Compilation Logic
The compilation process in `src/seccompiler/src/lib.rs` involves:
1. **Parsing**: Deserializing the JSON into a `BpfJson` structure [src/seccompiler/src/lib.rs:72-73]().
2. **Context Initialization**: Using `seccomp_init` to create a libseccomp context with a `default_action` (e.g., `Trap`) [src/seccompiler/src/lib.rs:90-100]().
3. **Rule Addition**: Iterating through syscalls and adding rules. If arguments are specified, `seccomp_rule_add_array` is used to enforce parameter checks [src/seccompiler/src/lib.rs:110-159]().
4. **Export**: Exporting the resulting BPF instructions to a memory file descriptor (`memfd`) and then reading them into a `BTreeMap<String, Vec<u64>>` [src/seccompiler/src/lib.rs:162-183]().

Sources: [src/seccompiler/src/lib.rs:60-184](), [docs/seccompiler.md:42-53]()

## JSON Filter Format

The JSON schema maps thread categories to filter objects. Each filter object contains a `default_action`, a `filter_action` (usually `allow`), and an array of `filter` rules [docs/seccompiler.md:80-98]().

### Syscall Rules and Arguments
A `SyscallRule` can optionally include an `args` array for parameter filtering [docs/seccompiler.md:121-138](). Each condition in `args` specifies:
- `index`: The 0-based argument index [docs/seccompiler.md:153-153]().
- `type`: `dword` (4 bytes) or `qword` (8 bytes) [docs/seccompiler.md:154-155]().
- `op`: Comparison operator (`eq`, `ge`, `gt`, `le`, `lt`, `masked_eq`, `ne`) [docs/seccompiler.md:156-157]().
- `val`: The integer value to compare against [docs/seccompiler.md:158-158]().

Sources: [docs/seccompiler.md:70-138](), [docs/seccompiler.md:151-178]()

### Example: Network Tap and Syscall Arguments
In the VMM thread, network operations are restricted. For instance, `writev` is allowed for the VirtIO net device to write to a tap interface [resources/seccomp/x86_64-unknown-linux-musl.json:35-37](). This syscall is used by `Tap::write_iovec` [src/vmm/src/devices/virtio/net/tap.rs:184-195](). Argument filtering is often used for `accept4` to ensure `SOCK_CLOEXEC` is set [resources/seccomp/x86_64-unknown-linux-musl.json:121-132]().

```mermaid
graph LR
    subgraph "SyscallRule (JSON Entity)"
        Name["'syscall': 'accept4'"]
        Comment["'comment': 'Called to accept vsock connections'"]
        subgraph "Condition (args array)"
            Idx["'index': 3"]
            Type["'type': 'dword'"]
            Op["'op': 'eq'"]
            Val["'val': 524288"]
        end
    end
    
    Name --> Comment
    Name --> Condition
    Condition --> Idx
    Condition --> Type
    Condition --> Op
    Condition --> Val
```

**Diagram: Structure of a Syscall Argument Filter Condition**

Sources: [docs/seccompiler.md:121-138](), [resources/seccomp/x86_64-unknown-linux-musl.json:121-132]()

## Implementation and Data Flow

The VMM applies filters during its construction phase. The `Vmm` struct and its associated threads are configured with these filters before they begin processing guest instructions or API requests [docs/seccomp.md:7-12]().

### Key Functions and Data Types
- **`BpfThreadMap`**: A `HashMap<String, Arc<BpfProgram>>` associating thread categories to their respective BPF programs [src/vmm/src/seccomp.rs:26-26]().
- **`deserialize_binary`**: Reads serialized BPF filters from a reader, enforcing size limits to prevent DoS [src/vmm/src/seccomp.rs:49-70]().
- **`apply_filter`**: Installs a BPF program for the current thread using `prctl(PR_SET_NO_NEW_PRIVS)` and `syscall(SYS_seccomp, SECCOMP_SET_MODE_FILTER)` [src/vmm/src/seccomp.rs:94-137]().
- **`get_filters`**: High-level function that returns filters based on `SeccompConfig` (None, Advanced, or Custom) [src/firecracker/src/seccomp.rs:56-62]().

### Per-Thread Application
Each Firecracker thread is responsible for loading its specific BPF program:
- **VMM Thread**: Handles global VM state and MMIO. It allows `epoll_ctl` and `epoll_pwait` for its event loop [resources/seccomp/x86_64-unknown-linux-musl.json:11-15]().
- **vCPU Threads**: Restricted primarily to `ioctl` calls for KVM interactions and synchronization via `futex` [resources/seccomp/x86_64-unknown-linux-musl.json:154-206]().
- **API Thread**: Restricted to syscalls needed for the HTTP server and Unix socket communication [docs/seccomp.md:11-11]().

Sources: [docs/seccomp.md:7-12](), [resources/seccomp/x86_64-unknown-linux-musl.json:11-206](), [src/vmm/src/seccomp.rs:49-137](), [src/firecracker/src/seccomp.rs:56-62]()

## Performance and Limits

To prevent Denial of Service (DoS) attacks via overly large binary filters, both the `seccompiler` library and the VMM enforce a `DESERIALIZATION_BYTES_LIMIT` of 100,000 bytes during deserialization [src/seccompiler/src/lib.rs:23](), [src/vmm/src/seccomp.rs:12-12](). This is sufficient given that the maximum length of a BPF filter allowed by the kernel is 4096 instructions per thread (`BPF_MAX_LEN`) [src/vmm/src/seccomp.rs:82-82]().

Sources: [src/seccompiler/src/lib.rs:19-23](), [src/vmm/src/seccomp.rs:12-12](), [src/vmm/src/seccomp.rs:82-82]()

---

# Page: Rate Limiting and Resource Control

# Rate Limiting and Resource Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/formal-verification.md](docs/formal-verification.md)
- [src/vmm/src/rate_limiter/mod.rs](src/vmm/src/rate_limiter/mod.rs)
- [src/vmm/src/rate_limiter/persist.rs](src/vmm/src/rate_limiter/persist.rs)
- [tests/integration_tests/functional/test_topology.py](tests/integration_tests/functional/test_topology.py)
- [tests/integration_tests/performance/test_drive_rate_limiter.py](tests/integration_tests/performance/test_drive_rate_limiter.py)
- [tests/integration_tests/performance/test_rate_limiter.py](tests/integration_tests/performance/test_rate_limiter.py)
- [tests/integration_tests/test_kani.py](tests/integration_tests/test_kani.py)

</details>



Firecracker provides mechanisms to control resource consumption by microVMs to prevent resource exhaustion and ensure fair sharing of host resources. This is achieved through two complementary systems: **Rate Limiters** (based on token buckets) for VirtIO and legacy devices, and **Resource Exhaustion Prevention** via per-callsite log throttling and guest-facing service protections.

## Rate Limiting Architecture

Rate limiters in Firecracker apply to individual devices (Block, Network, Pmem, and Serial) and are enforced during I/O processing. They throttle bandwidth (bytes per second) and operations (IOPS or packets per second) using a token bucket algorithm.

### Rate Limiter Overview

```mermaid
graph TB
    subgraph "Guest Space"
        GUEST["Guest OS"]
    end

    subgraph "Code Entity Space (Device Implementations)"
        GUEST --> VIRTIO_NET["Net (src/vmm/src/devices/virtio/net/mod.rs)"]
        GUEST --> VIRTIO_BLK["Block (src/vmm/src/devices/virtio/block/mod.rs)"]
        GUEST --> VIRTIO_PMEM["Pmem (src/vmm/src/devices/virtio/pmem/mod.rs)"]
        GUEST --> SERIAL["Serial (src/vmm/src/devices/legacy/serial.rs)"]
    end
    
    subgraph "Resource Control"
        VIRTIO_NET --> RX_RL["RX RateLimiter"]
        VIRTIO_NET --> TX_RL["TX RateLimiter"]
        VIRTIO_BLK --> BLK_RL["RateLimiter"]
        VIRTIO_PMEM --> PMEM_RL["RateLimiter"]
        SERIAL --> SER_RL["RateLimiter"]
        
        RX_RL --> TB_RX["TokenBucket (bandwidth & ops)"]
        TX_RL --> TB_TX["TokenBucket (bandwidth & ops)"]
        BLK_RL --> TB_BLK["TokenBucket (bandwidth & ops)"]
    end
    
    subgraph "Enforcement"
        TB_RX --> TFD1["utils::time::TimerFd"]
        TB_TX --> TFD2["utils::time::TimerFd"]
        TB_BLK --> TFD3["utils::time::TimerFd"]
    end
```
**Sources:** [src/vmm/src/rate_limiter/mod.rs:56-76](), [src/vmm/src/vmm_config/net.rs:21-34](), [src/vmm/src/vmm_config/drive.rs:21-40](), [src/vmm/src/vmm_config/pmem.rs:16-24](), [src/vmm/src/vmm_config/serial.rs:16-18]()

## Token Bucket Implementation

The core logic resides in the `TokenBucket` struct. It implements a variant where tokens are replenished over time based on elapsed nanoseconds.

### Key Data Structures

| Entity | Code Symbol | Description |
|---|---|---|
| **Live Bucket** | `TokenBucket` | Stateful object managing budget and refills. [src/vmm/src/rate_limiter/mod.rs:56-76]() |
| **Bucket State** | `TokenBucketState` | Serializable state for persistence. [src/vmm/src/rate_limiter/persist.rs:16-22]() |
| **Reduction Result** | `BucketReduction` | Enum describing the outcome of a consumption attempt. [src/vmm/src/rate_limiter/mod.rs:43-51]() |
| **Configuration** | `TokenBucketConfig` | Stateless JSON-compatible configuration. [src/vmm/src/vmm_config/mod.rs:68-76]() |

### Refill Logic
Firecracker avoids floating point math for refills by pre-processing the refill rate using the Greatest Common Divisor (`gcd`) of the size and refill time [src/vmm/src/rate_limiter/mod.rs:31-40]().

The `auto_replenish` function calculates tokens to add based on the time delta since `last_update` [src/vmm/src/rate_limiter/mod.rs:122-130](). To minimize dropping tokens at high frequencies, the implementation carries over fractional token generation time to the next call by adjusting `last_update` precisely [src/vmm/src/rate_limiter/mod.rs:145-157]().

```rust
// Formula for computing current refill amount:
// refill_token_count = (delta_time * size) / (complete_refill_time_ms * 1_000_000)
```
**Sources:** [src/vmm/src/rate_limiter/mod.rs:92-93](), [src/vmm/src/rate_limiter/mod.rs:143-143](), [src/vmm/src/rate_limiter/mod.rs:154-157]()

## I/O Throttling Flow

When a device attempts I/O, it calls a consumption method on the `RateLimiter`. If the bucket is empty, the `RateLimiter` arms a `TimerFd` to notify the EventManager when tokens are replenished.

### Consumption Logic Diagram

```mermaid
sequenceDiagram
    participant DEV as "VirtioDevice (e.g., Block)"
    participant RL as "rate_limiter::RateLimiter"
    participant TB as "rate_limiter::TokenBucket"
    participant TFD as "utils::time::TimerFd"

    DEV->>RL: consume(bytes, ops)
    RL->>TB: reduce(bytes)
    alt "Sufficient Tokens"
        TB-->>RL: BucketReduction::Success
        RL-->>DEV: "Proceed with I/O"
    else "Insufficient Tokens"
        TB-->>RL: BucketReduction::Failure
        RL->>TFD: arm(REFILL_TIMER_DURATION)
        RL-->>DEV: "Stop processing (Throttled)"
    end
    
    Note over TFD: "After REFILL_TIMER_DURATION (100ms)..."
    TFD-->>RL: "Timer Event (epoll)"
    RL->>TB: auto_replenish()
    RL-->>DEV: "Resume queue processing"
```
**Sources:** [src/vmm/src/rate_limiter/mod.rs:44-51](), [src/vmm/src/rate_limiter/mod.rs:20-20](), [src/vmm/src/rate_limiter/mod.rs:122-125]()

### Device Throttling Specifics
- **Network**: Throttles both RX and TX packages independently using separate `RateLimiter` instances [src/vmm/src/vmm_config/net.rs:31-33](). Integration tests verify these limits using `iperf3` [tests/integration_tests/performance/test_rate_limiter.py:10-25]().
- **Block**: Throttles total bandwidth and IOPS for disk access [src/vmm/src/vmm_config/drive.rs:39-40](). Limits can be updated live via `PATCH /drives` [tests/integration_tests/performance/test_drive_rate_limiter.py:70-76]().
- **Serial**: Throttles output to prevent guest flooding of host logs. If the rate limit is exceeded, bytes are dropped and the `rate_limiter_dropped_bytes` metric is incremented [src/vmm/src/devices/legacy/serial.rs:161-171]().
- **Entropy**: Limits the rate at which entropy can be pulled from the host to prevent host resource depletion [src/vmm/src/vmm_config/entropy.rs:17-20]().

**Sources:** [src/vmm/src/vmm_config/net.rs:149-156](), [src/vmm/src/vmm_config/entropy.rs:54-57](), [src/vmm/src/devices/legacy/serial.rs:161-171](), [tests/integration_tests/performance/test_drive_rate_limiter.py:70-76]()

## Resource Control & Persistence

Firecracker supports saving and restoring the state of rate limiters during snapshot operations. This ensures that a microVM cannot bypass rate limits by being snapshotted and restored.

### Persistence Entities

The `Persist` trait is implemented for both `TokenBucket` and `RateLimiter` in `src/vmm/src/rate_limiter/persist.rs`.

- **TokenBucketState**: Saves `size`, `one_time_burst`, `refill_time`, `budget`, and `elapsed_ns` (time since last update) [src/vmm/src/rate_limiter/persist.rs:16-22]().
- **RateLimiterState**: Aggregates the states of the `ops` and `bandwidth` buckets [src/vmm/src/rate_limiter/persist.rs:59-62]().

When restoring, the `last_update` timestamp is reconstructed by subtracting the saved `elapsed_ns` from the current time [src/vmm/src/rate_limiter/persist.rs:42-44]().

**Sources:** [src/vmm/src/rate_limiter/persist.rs:24-55](), [src/vmm/src/rate_limiter/persist.rs:64-94]()

## Resource Exhaustion Prevention

Firecracker employs several host-level and service-level controls to prevent resource exhaustion from guest-triggerable actions.

### Per-Callsite Log Rate Limiting
To prevent a malicious guest from causing host disk exhaustion or high CPU usage via log flooding, Firecracker implements a lock-free, per-callsite rate limiter for logging.

- **Algorithm**: It uses the Generic Cell Rate Algorithm (GCRA) stored in a single `AtomicU64` [src/vmm/src/logger/rate_limited.rs:12-19]().
- **State Layout**: The 64-bit state packs a 40-bit Theoretical Arrival Time (`tat_ms`) and a 24-bit saturating count of suppressed messages [src/vmm/src/logger/rate_limited.rs:15-19]().
- **Macros**: Guest-triggerable paths must use rate-limited macros which invoke `__log_rate_limited_impl!` [src/vmm/src/logger/mod.rs:102-113]().

```mermaid
graph LR
    subgraph "Log Macro Call Site"
        STATIC_RL["static LIMITER: DefaultLogRateLimiter"]
    end
    
    CALL["log macro call"] --> CHECK["LIMITER.check_maybe_suppressed()"]
    CHECK -->|Allowed| EMIT["log::log!()"]
    CHECK -->|Suppressed| METRIC["Inc rate_limited_log_count"]
    
    EMIT --> RESET_S["Clear suppressed count"]
    METRIC --> INC_S["Increment suppressed count"]
```
**Sources:** [src/vmm/src/logger/rate_limited.rs:106-112](), [src/vmm/src/logger/rate_limited.rs:151-184](), [src/vmm/src/logger/mod.rs:102-113]()

### Formal Verification (Kani)
Critical components like the `RateLimiter` and `TokenBucket` are subject to formal verification using **Kani** to ensure they handle arbitrary (potentially malicious) guest input safely without panics or overflows [docs/formal-verification.md:13-23]().

Verified properties include:
- **Integer Overflows**: Proving that refill calculations do not overflow when converting milliseconds to nanoseconds [src/vmm/src/rate_limiter/mod.rs:96-98](), [docs/formal-verification.md:110-117]().
- **Greatest Common Divisor (GCD)**: Ensuring the `gcd` function always returns a non-zero value and correctly finds factors to simplify refill fractions [src/vmm/src/rate_limiter/mod.rs:24-40]().
- **Valid Construction**: Harnesses for `TokenBucket::new` verify that the bucket is only created with valid parameters (non-zero size and refill time) [src/vmm/src/rate_limiter/mod.rs:88-91](), [docs/formal-verification.md:69-79]().

**Sources:** [src/vmm/src/rate_limiter/mod.rs:24-40](), [docs/formal-verification.md:60-65](), [tests/integration_tests/test_kani.py:27-41]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline_sanitizers.py](.buildkite/pipeline_sanitizers.py)
- [docs/ballooning.md](docs/ballooning.md)
- [docs/initrd.md](docs/initrd.md)
- [docs/snapshotting/network-for-clones.md](docs/snapshotting/network-for-clones.md)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/framework/artifacts.py](tests/framework/artifacts.py)
- [tests/framework/microvm.py](tests/framework/microvm.py)
- [tests/framework/microvm_helpers.py](tests/framework/microvm_helpers.py)
- [tests/framework/properties.py](tests/framework/properties.py)
- [tests/framework/utils.py](tests/framework/utils.py)
- [tests/framework/utils_imdsv2.py](tests/framework/utils_imdsv2.py)
- [tests/framework/vm_config.json](tests/framework/vm_config.json)
- [tests/host_tools/network.py](tests/host_tools/network.py)
- [tests/host_tools/udp_offload.py](tests/host_tools/udp_offload.py)
- [tests/integration_tests/build/test_sanitizers.py](tests/integration_tests/build/test_sanitizers.py)
- [tests/integration_tests/functional/test_api.py](tests/integration_tests/functional/test_api.py)
- [tests/integration_tests/functional/test_balloon.py](tests/integration_tests/functional/test_balloon.py)
- [tests/integration_tests/functional/test_cmd_line_parameters.py](tests/integration_tests/functional/test_cmd_line_parameters.py)
- [tests/integration_tests/functional/test_metrics.py](tests/integration_tests/functional/test_metrics.py)
- [tests/integration_tests/functional/test_mmds.py](tests/integration_tests/functional/test_mmds.py)
- [tests/integration_tests/functional/test_net.py](tests/integration_tests/functional/test_net.py)
- [tests/integration_tests/functional/test_snapshot_basic.py](tests/integration_tests/functional/test_snapshot_basic.py)
- [tools/sandbox.py](tools/sandbox.py)
- [tools/test.sh](tools/test.sh)

</details>



The Firecracker testing framework provides a Python-based infrastructure for writing integration and performance tests. It centers around the `Microvm` abstraction, which encapsulates the lifecycle of a Firecracker microVM instance, including spawning with the jailer, configuring via API, starting, snapshotting, and cleanup. The framework is built on `pytest` and provides fixtures, utilities, and helpers that make it easy to test various aspects of Firecracker functionality.

The testing system is designed to run inside a Docker container via the `tools/devtool` script, which handles artifact downloads and environment setup [tests/README.md:8-11]().

For details on specific areas, see the child pages:
- [Test Infrastructure](#7.1) — Detailed view of the `Microvm` class, `JailerContext`, and core fixtures.
- [Integration Tests](#7.2) — API testing patterns, functional tests, and device validation.
- [Performance Testing](#7.3) — Infrastructure for metrics collection and benchmarks.
- [A/B Testing and Regression Detection](#7.4) — Statistical analysis of performance across revisions.
- [CI/CD Pipelines](#7.5) — Buildkite pipeline generation and PR validation.
- [Code Coverage and Quality Tools](#7.6) — Style checking, coverage, and static analysis.

## Core Test Abstractions

The testing framework provides several key abstractions that associate high-level test logic with specific code entities.

### Microvm Class

The `Microvm` class ([tests/framework/microvm.py:195-203]()) is the central abstraction. It manages the Firecracker process, the API client, and jailed resources. It includes a `MicrovmHelpers` instance accessible via the `help` property for interactive debugging and guest setup [tests/framework/microvm.py:322-326]().

Title: Microvm Class Structure
```mermaid
graph TB
    subgraph "Microvm_Class_Structure"
        Microvm["<b>Microvm</b><br/>tests/framework/microvm.py"]
        
        subgraph "Core_Attributes"
            ID["_microvm_id<br/>unique identifier"]
            API["api: Api<br/>framework/http_api.py"]
            JAILER["jailer: JailerContext<br/>framework/jailer.py"]
            SSH["ssh: SSHConnection<br/>host_tools/network.py"]
            HELP["help: MicrovmHelpers<br/>framework/microvm_helpers.py"]
        end
        
        subgraph "Lifecycle_Methods"
            SPAWN["spawn()<br/>starts jailer+FC"]
            CONFIG["basic_config()<br/>PUT /machine-config"]
            START["start()<br/>InstanceStart action"]
            KILL["kill()<br/>SIGKILL + cleanup"]
        end
        
        subgraph "Snapshot_Operations"
            SNAP_FULL["snapshot_full()<br/>PUT /snapshot/create"]
            RESTORE["restore_from_snapshot()<br/>PUT /snapshot/load"]
        end
        
        Microvm --> ID
        Microvm --> API
        Microvm --> JAILER
        Microvm --> SSH
        Microvm --> HELP
        Microvm --> SPAWN
        Microvm --> CONFIG
        Microvm --> START
        Microvm --> KILL
        Microvm --> SNAP_FULL
        Microvm --> RESTORE
    end
```

**Sources**: [tests/framework/microvm.py:195-216](), [tests/framework/microvm.py:448-528](), [tests/framework/microvm.py:578-658](), [tests/framework/microvm_helpers.py:53-67]()

### Snapshot Abstraction

The `Snapshot` dataclass ([tests/framework/microvm.py:92-101]()) encapsulates a Firecracker snapshot, including its memory file, VM state, and disk paths. It provides methods like `rebase_snapshot` ([tests/framework/microvm.py:103-117]()) to handle differential snapshot chains. The `SnapshotType` enum defines supported modes such as `FULL`, `DIFF`, and `DIFF_MINCORE` [tests/framework/microvm.py:50-55]().

**Sources**: [tests/framework/microvm.py:50-185]()

## Pytest Integration and Fixtures

The framework leverages `pytest` fixtures defined in `tests/conftest.py` to provide reusable components. This includes handling artifact selection for guest kernels and rootfs images [tests/conftest.py:35-41]().

| Fixture | Scope | Purpose | Source |
|---------|-------|---------|--------|
| `microvm_factory` | Function | Creates and tracks `Microvm` instances for cleanup. | [tests/conftest.py:358-421]() |
| `uvm_plain` | Function | A spawned but unconfigured microVM. | [tests/conftest.py:534-541]() |
| `uvm_nano` | Function | A pre-configured (2 vCPU, 256MB) and started microVM. | [tests/conftest.py:544-564]() |
| `netns_factory` | Session | Manages network namespace pooling. | [tests/conftest.py:321-354]() |
| `reap_orphans` | Function | Reaps orphaned descendants after each test using `PR_SET_CHILD_SUBREAPER`. | [tests/conftest.py:147-155]() |

**Sources**: [tests/conftest.py:1-709](), [tests/framework/artifacts.py:55-72]()

## Network and SSH Infrastructure

The `SSHConnection` class ([tests/host_tools/network.py:20-30]()) manages communication with guest VMs using a persistent `ControlMaster` connection initialized in `_init_connection` ([tests/host_tools/network.py:99-141]()). It allows executing commands in the guest via `run()` [tests/host_tools/network.py:199-222]().

Title: Network Space Mapping
```mermaid
graph LR
    subgraph "Network_Space_Mapping"
        TEST["Pytest Function"]
        SSH_CONN["SSHConnection<br/>host_tools/network.py"]
        NETNS["NetNs<br/>host_tools/network.py"]
        TAP["Tap<br/>host_tools/network.py"]
        GUEST["Guest OS"]

        TEST -->|calls run()| SSH_CONN
        SSH_CONN -->|executes in| NETNS
        NETNS -->|contains| TAP
        TAP -->|connects to| GUEST
    end
```

**Sources**: [tests/host_tools/network.py:20-222](), [tests/host_tools/network.py:257-348]()

## Memory Monitoring

The framework provides tools to measure the memory utilization of the Firecracker process. `get_resident_memory` ([tests/framework/utils.py:136-146]()) returns current memory utilization in KiB, including used HugeTLBFS. Additionally, `MemoryMonitor` ([tests/host_tools/memory.py:26-31]()) tracks overhead by excluding guest memory regions based on the architecture's physical memory layout.

**Sources**: [tests/framework/utils.py:136-146](), [tests/host_tools/memory.py:26-167](), [tests/framework/microvm.py:211-217]()

## Jailer Integration

The `JailerContext` class ([tests/framework/jailer.py:21-41]()) manages the sandbox environment. It handles the creation of jailed resources via `jailed_path` ([tests/framework/jailer.py:146-174]()) and constructs the parameter list for the jailer binary in `construct_param_list` ([tests/framework/jailer.py:85-130]()).

**Sources**: [tests/framework/jailer.py:21-181](), [tests/framework/microvm.py:209-212]()

## Test Organization and Execution

Integration tests are located in `tests/integration_tests/` and are categorized by focus:
- `functional/`: Correctness of API and features (e.g., `test_api.py` [tests/integration_tests/functional/test_api.py:3-6](), `test_mmds.py` [tests/integration_tests/functional/test_mmds.py:3-30]()).
- `performance/`: Benchmarks for boot time, network, and block I/O.
- `security/`: Seccomp, jailer isolation, and vulnerability checks.
- `build/`: Sanitizer runs (e.g., `test_sanitizers.py` [tests/integration_tests/build/test_sanitizers.py:1-10]()).

### Rust Integration Tests
Alongside pytest, the `vmm` crate includes native-Rust integration tests in `src/vmm/tests/` [tests/README.md:104-108](). These exercise the programmatic API without the HTTP server and are executed via `cargo test --test integration_tests` [tests/README.md:113-114]().

### Sanitizers
Firecracker supports running Rust integration tests under sanitizers (e.g., AddressSanitizer) to detect memory safety issues [tests/README.md:143-150](). These are orchestrated by the `pipeline_sanitizers.py` Buildkite generator [.buildkite/pipeline_sanitizers.py:1-10]().

### Interactive Debugging
The `tools/sandbox.py` script allows developers to launch a microVM into an IPython REPL for interactive testing and debugging [tools/sandbox.py:7-20](). It supports attaching `gdbserver` or `lldbserver` to the Firecracker process via `MicrovmHelpers` [tests/framework/microvm_helpers.py:81-106]().

**Sources**: [tests/README.md:104-150](), [tools/sandbox.py:1-157](), [tests/framework/microvm_helpers.py:81-106]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/firecracker/src/api_server/request/balloon.rs](src/firecracker/src/api_server/request/balloon.rs)
- [tests/conftest.py](tests/conftest.py)
- [tests/framework/artifacts.py](tests/framework/artifacts.py)
- [tests/framework/defs.py](tests/framework/defs.py)
- [tests/framework/http_api.py](tests/framework/http_api.py)
- [tests/framework/jailer.py](tests/framework/jailer.py)
- [tests/framework/microvm.py](tests/framework/microvm.py)
- [tests/framework/swagger_validator.py](tests/framework/swagger_validator.py)
- [tests/framework/utils.py](tests/framework/utils.py)
- [tests/framework/vm_config.json](tests/framework/vm_config.json)
- [tests/host_tools/cargo_build.py](tests/host_tools/cargo_build.py)
- [tests/host_tools/network.py](tests/host_tools/network.py)
- [tests/integration_tests/functional/test_api.py](tests/integration_tests/functional/test_api.py)
- [tests/integration_tests/functional/test_api_server.py](tests/integration_tests/functional/test_api_server.py)
- [tests/integration_tests/functional/test_balloon.py](tests/integration_tests/functional/test_balloon.py)
- [tests/integration_tests/functional/test_cmd_line_parameters.py](tests/integration_tests/functional/test_cmd_line_parameters.py)
- [tests/integration_tests/functional/test_cmd_line_start.py](tests/integration_tests/functional/test_cmd_line_start.py)
- [tests/integration_tests/functional/test_hotplug.py](tests/integration_tests/functional/test_hotplug.py)
- [tests/integration_tests/functional/test_metrics.py](tests/integration_tests/functional/test_metrics.py)
- [tests/integration_tests/functional/test_mmds.py](tests/integration_tests/functional/test_mmds.py)
- [tests/integration_tests/functional/test_net.py](tests/integration_tests/functional/test_net.py)
- [tests/integration_tests/functional/test_snapshot_basic.py](tests/integration_tests/functional/test_snapshot_basic.py)
- [tests/integration_tests/security/test_custom_seccomp.py](tests/integration_tests/security/test_custom_seccomp.py)
- [tests/integration_tests/security/test_jail.py](tests/integration_tests/security/test_jail.py)
- [tests/integration_tests/security/test_seccomp.py](tests/integration_tests/security/test_seccomp.py)

</details>



## Purpose and Scope

This page documents the core test infrastructure that enables integration testing for Firecracker. It covers the foundational classes, pytest fixtures, and utilities that tests use to spawn, configure, and interact with microVMs. For information about running specific types of tests, see [Integration Tests](7.2). For performance testing specifics, see [Performance Testing](7.3). For CI/CD pipeline configuration, see [CI/CD Pipelines](7.5).

The test infrastructure is built around `pytest` and provides high-level abstractions for managing microVM lifecycles, network namespaces, jailer contexts, and snapshot operations. Tests import fixtures that automatically handle resource setup and teardown, enabling simple test authoring.

---

## Core Test Classes

### Microvm Class

The `Microvm` class is the central abstraction for managing a Firecracker microVM during testing. Each instance represents a single microVM with its associated resources, API client, jailer context, and lifecycle management.

**Key Responsibilities:**
- **Lifecycle Management**: Spawn, configure, start, pause, resume, and kill microVMs [tests/framework/microvm.py:195-203]().
- **API Access**: HTTP API client for configuration and control operations [tests/framework/microvm.py:236-237]().
- **Resource Tracking**: Manages kernel, rootfs, network interfaces, block devices, and vhost-user backends [tests/framework/microvm.py:217-260]().
- **SSH Access**: Provides SSH connections to guest for command execution [tests/framework/microvm.py:1003-1025]().
- **Jailer Integration**: Coordinates with `JailerContext` for security isolation [tests/framework/microvm.py:209-212]().
- **Snapshot Operations**: Creates and restores full and differential snapshots [tests/framework/microvm.py:1143-1250]().
- **Metrics Collection**: Monitors memory usage and API response times [tests/framework/microvm.py:421-460]().

**MicroVM Lifecycle and Internal State**
```mermaid
graph TB
    subgraph "Microvm Class Lifecycle [tests/framework/microvm.py]"
        Init["Microvm.__init__()<br/>Setup paths & jailer"]
        Spawn["Microvm.spawn()<br/>Start jailer & FC process"]
        BasicConfig["Microvm.basic_config()<br/>Configure CPU/mem/devices"]
        Start["Microvm.start()<br/>Boot guest kernel"]
        Running["Running State<br/>SSH available"]
        Pause["Microvm.pause()<br/>Suspend execution"]
        Resume["Microvm.resume()<br/>Resume execution"]
        Snapshot["Microvm.make_snapshot()<br/>Create snapshot files"]
        Kill["Microvm.kill()<br/>Cleanup resources"]
        
        Init --> Spawn
        Spawn --> BasicConfig
        BasicConfig --> Start
        Start --> Running
        Running --> Pause
        Pause --> Snapshot
        Pause --> Resume
        Resume --> Running
        Running --> Kill
    end
    
    subgraph "Microvm Internal State Objects"
        API["Api [framework/http_api.py]<br/>HTTP client<br/>self.api"]
        Jailer["JailerContext [framework/jailer.py]<br/>Security isolation<br/>self.jailer"]
        NetNS["NetNs [host_tools/network.py]<br/>Network namespace<br/>self.netns"]
        Ifaces["Network interfaces<br/>self.iface dict"]
        Disks["Block devices<br/>self.disks dict"]
        SSH["SSHConnection [host_tools/network.py]<br/>self._connections list"]
        Monitors["FCMetricsMonitor / MemoryMonitor<br/>self.monitors list"]
    end
    
    Microvm --> API
    Microvm --> Jailer
    Microvm --> NetNS
    Microvm --> Ifaces
    Microvm --> Disks
    Microvm --> SSH
    Microvm --> Monitors
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `spawn()` | Start Firecracker process via jailer, initialize API socket [tests/framework/microvm.py:591-683]() |
| `basic_config()` | Configure CPU count, memory, kernel, rootfs [tests/framework/microvm.py:685-763]() |
| `start()` | Boot the microVM (sends `InstanceStart` action) [tests/framework/microvm.py:765-783]() |
| `add_net_iface()` | Attach network interface with TAP backend [tests/framework/microvm.py:903-936]() |
| `pause()` / `resume()` | Pause and resume VM execution [tests/framework/microvm.py:1094-1133]() |
| `make_snapshot()` | Create snapshot (Full/Diff) with memory and vmstate [tests/framework/microvm.py:1143-1250]() |
| `kill()` | Stop Firecracker, cleanup resources, validate metrics [tests/framework/microvm.py:1301-1377]() |

Sources: [tests/framework/microvm.py:195-1377]()

---

### MicroVMFactory Class

`MicroVMFactory` creates and manages multiple `Microvm` instances within a test session. It handles resource allocation (network namespaces, unique IDs) and ensures proper cleanup even if tests fail.

**MicroVMFactory Pattern**
```mermaid
graph LR
    subgraph "MicroVMFactory Implementation [tests/framework/microvm.py]"
        Factory["MicroVMFactory<br/>Manages VM pool"]
        Build["MicroVMFactory.build()<br/>Create from kernel/rootfs"]
        BuildSnap["MicroVMFactory.build_from_snapshot()<br/>Restore from snapshot"]
        Kill["MicroVMFactory.kill()<br/>Cleanup all VMs"]
    end
    
    Factory --> Build
    Factory --> BuildSnap
    Factory --> Kill
    
    Build --> VM1["Microvm instance 1"]
    Build --> VM2["Microvm instance 2"]
    BuildSnap --> VM3["Microvm restored instance"]
    
    VM1 --> Kill
    VM2 --> Kill
    VM3 --> Kill
```

**Factory Methods:**

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `build()` | `kernel`, `rootfs`, `pci` | `Microvm` | Create fresh microVM with kernel and rootfs [tests/framework/microvm.py:1411-1444]() |
| `build_from_snapshot()` | `snapshot`, `resume_vm`, `mem_backend` | `Microvm` | Restore microVM from snapshot [tests/framework/microvm.py:1454-1490]() |
| `kill()` | - | - | Kill all managed microVMs [tests/framework/microvm.py:1495-1505]() |

Sources: [tests/framework/microvm.py:1380-1505]()

---

### Snapshot Class

The `Snapshot` dataclass encapsulates all files and metadata needed to restore a microVM from a snapshot. It supports both Full and Diff snapshot types and provides operations for rebasing and copying.

**Snapshot Structure**
```mermaid
graph TB
    subgraph "Snapshot Entity [tests/framework/microvm.py]"
        Snap["@dataclass Snapshot"]
        VMState["vmstate: Path<br/>Device states + config"]
        Mem["mem: Path<br/>Guest memory pages"]
        NetIfaces["net_ifaces: list[NetIfaceConfig]"]
        Disks["disks: dict<br/>Block device paths"]
        SSHKey["ssh_key: Path<br/>Guest SSH key"]
        Type["snapshot_type: SnapshotType<br/>FULL/DIFF/DIFF_MINCORE"]
        Meta["meta: dict<br/>Additional metadata"]
    end
    
    Snap --> VMState
    Snap --> Mem
    Snap --> NetIfaces
    Snap --> Disks
    Snap --> SSHKey
    Snap --> Type
    Snap --> Meta
    
    subgraph "Snapshot Code Entities"
        Rebase["Snapshot.rebase_snapshot()<br/>Merge diff onto base"]
        Copy["Snapshot.copy_to_chroot()<br/>Move to jail"]
        Save["Snapshot.save_to()<br/>Serialize to snapshot.json"]
        Load["Snapshot.load_from()<br/>Deserialize from snapshot.json"]
    end
    
    Snap --> Rebase
    Snap --> Copy
    Snap --> Save
    Snap --> Load
```

**Snapshot Types:**

| Type | Description | Memory Contents | Rebasing Required |
|------|-------------|-----------------|-------------------|
| `SnapshotType.FULL` | Complete snapshot | All guest memory pages | No [tests/framework/microvm.py:76-77]() |
| `SnapshotType.DIFF` | Incremental snapshot | Only dirty pages | Yes [tests/framework/microvm.py:78-79]() |
| `SnapshotType.DIFF_MINCORE` | Diff with mincore optimization | Dirty pages via mincore | Yes [tests/framework/microvm.py:78-79]() |

Sources: [tests/framework/microvm.py:51-185]()

---

### JailerContext Class

`JailerContext` encapsulates jailer configuration and provides helper functions for setting up the isolated execution environment. Each `Microvm` has an associated `JailerContext`.

**JailerContext Configuration**
```mermaid
graph TB
    subgraph "JailerContext Configuration [tests/framework/jailer.py]"
        JC["JailerContext"]
        ID["jailer_id: str<br/>Unique microVM ID"]
        ExecFile["exec_file: Path<br/>Firecracker binary"]
        UID["uid: int = 1234<br/>Unprivileged user"]
        GID["gid: int = 1234<br/>Unprivileged group"]
        ChrootBase["chroot_base: Path<br/>/srv/jailer"]
        NetNS["netns: NetNs<br/>Network namespace"]
        Daemonize["daemonize: bool = True<br/>Fork to background"]
        NewPIDNS["new_pid_ns: bool = False<br/>PID namespace isolation"]
        ExtraArgs["extra_args: dict<br/>Firecracker arguments"]
    end
    
    JC --> ID
    JC --> ExecFile
    JC --> UID
    JC --> GID
    JC --> ChrootBase
    JC --> NetNS
    JC --> Daemonize
    JC --> NewPIDNS
    JC --> ExtraArgs
    
    subgraph "Path Helper Functions"
        ChrootPath["JailerContext.chroot_path()<br/>/base/firecracker/id/root"]
        APISocket["JailerContext.api_socket_path()<br/>/base/.../run/firecracker.socket"]
        JailedPath["JailerContext.jailed_path(file)<br/>Hardlink into jail"]
    end
    
    JC --> ChrootPath
    JC --> APISocket
    JC --> JailedPath
```

**Directory Structure:**

The jailer creates a chroot hierarchy as defined in [tests/framework/jailer.py:134-145](). It uses `jailed_path` to link or copy resources into the jail, ensuring the unprivileged User ID/Group ID can access them [tests/framework/jailer.py:146-174]().

Sources: [tests/framework/jailer.py:21-180]()

---

## Pytest Fixtures Architecture

The test infrastructure uses pytest fixtures extensively to provide reusable test components. Fixtures handle resource setup/teardown automatically.

### Key Fixtures

- **`microvm_factory`**: Provides a `MicroVMFactory` instance. On test failure, it automatically flushes metrics and creates post-failure snapshots to aid debugging [tests/conftest.py:350-413]().
- **`uvm_plain`**: Returns a `Microvm` instance that has been spawned but not configured [tests/conftest.py:538-550]().
- **`uvm_nano`**: Returns a `Microvm` instance with a standard 2vCPU, 256MB RAM configuration ready to boot [tests/conftest.py:560-575]().
- **`uvm_any`**: Parameterized fixture used in network and device tests that yields either a freshly booted VM or one restored from a snapshot [tests/conftest.py:642-658]().
- **`reap_orphans`**: Automatically reaps orphaned processes (like Firecracker when the jailer exits) at the end of each test [tests/conftest.py:147-155]().
- **`reap_orphaned_children`**: Function called to wait for Firecracker PIDs directly, avoiding pidfd notification races [tests/conftest.py:63-78]().

Sources: [tests/conftest.py:217-709]()

---

## Test Utilities

### SSH and Network Utilities

The `Microvm` class provides SSH access to the guest through the `ssh` cached property [tests/framework/microvm.py:1003-1025](), which returns an `SSHConnection` object [tests/host_tools/network.py:20-211]().

**SSH Connection Capabilities:**
- **Command Execution**: `run()` and `check_output()` for guest-side operations using a persistent ControlMaster connection [tests/host_tools/network.py:191-205]().
- **File Transfer**: `scp_put()` and `scp_get()` for moving artifacts between host and guest [tests/host_tools/network.py:80-92]().
- **Liveness Checks**: Automatic retries using `/bin/true` during boot to wait for the SSH server to become available [tests/host_tools/network.py:94-147]().

### Build and Binary Utilities

The `host_tools.cargo_build` module manages Rust binary compilation and retrieval from `DEFAULT_BINARY_DIR`.

| Function | Purpose |
|----------|---------|
| `get_binary(name)` | Get path to built binary (e.g., `firecracker`, `snapshot-editor`) [tests/host_tools/cargo_build.py:68-75]() |
| `cargo(subcommand)` | Wrapper for executing cargo commands for building/testing [tests/host_tools/cargo_build.py:22-39]() |
| `run_seccompiler_bin()` | Compile JSON seccomp filters into BPF format [tests/host_tools/cargo_build.py:81-108]() |
| `run_snap_editor_rebase()` | Use `snapshot-editor` to rebase memory snapshots [tests/host_tools/cargo_build.py:110-122]() |
| `build_gdb()` | Builds Firecracker with the `gdb` feature enabled [tests/host_tools/cargo_build.py:144-153]() |
| `build_fuzzing()` | Builds Firecracker with the `fuzzing` feature enabled [tests/host_tools/cargo_build.py:156-167]() |

### Metrics and Monitoring

- **`MemoryMonitor`**: Tracks resident set size (RSS) and HugeTLBFS usage of the VMM process, excluding guest memory regions [tests/framework/microvm.py:421-460]().
- **`FCMetricsMonitor`**: Periodically flushes and parses Firecracker's internal metrics via the metrics FIFO/socket [tests/framework/microvm.py:455-460]().
- **API Timing**: Validates that API response times do not exceed `MAX_API_CALL_DURATION_MS` (700ms) [tests/framework/defs.py:35]().

Sources: [tests/framework/microvm.py:1-1505](), [tests/conftest.py:1-709](), [tests/framework/jailer.py:1-248](), [tests/host_tools/cargo_build.py:1-167](), [tests/host_tools/network.py:20-211]()

---

# Page: Integration Tests

# Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/signal_handler.rs](src/vmm/src/signal_handler.rs)
- [tests/conftest.py](tests/conftest.py)
- [tests/framework/artifacts.py](tests/framework/artifacts.py)
- [tests/framework/microvm.py](tests/framework/microvm.py)
- [tests/framework/utils.py](tests/framework/utils.py)
- [tests/framework/utils_vsock.py](tests/framework/utils_vsock.py)
- [tests/framework/vm_config.json](tests/framework/vm_config.json)
- [tests/host_tools/network.py](tests/host_tools/network.py)
- [tests/host_tools/vsock_helper.c](tests/host_tools/vsock_helper.c)
- [tests/integration_tests/functional/test_api.py](tests/integration_tests/functional/test_api.py)
- [tests/integration_tests/functional/test_balloon.py](tests/integration_tests/functional/test_balloon.py)
- [tests/integration_tests/functional/test_cmd_line_parameters.py](tests/integration_tests/functional/test_cmd_line_parameters.py)
- [tests/integration_tests/functional/test_error_code.py](tests/integration_tests/functional/test_error_code.py)
- [tests/integration_tests/functional/test_kernel_cmdline.py](tests/integration_tests/functional/test_kernel_cmdline.py)
- [tests/integration_tests/functional/test_metrics.py](tests/integration_tests/functional/test_metrics.py)
- [tests/integration_tests/functional/test_mmds.py](tests/integration_tests/functional/test_mmds.py)
- [tests/integration_tests/functional/test_net.py](tests/integration_tests/functional/test_net.py)
- [tests/integration_tests/functional/test_pause_resume.py](tests/integration_tests/functional/test_pause_resume.py)
- [tests/integration_tests/functional/test_serial_io.py](tests/integration_tests/functional/test_serial_io.py)
- [tests/integration_tests/functional/test_shut_down.py](tests/integration_tests/functional/test_shut_down.py)
- [tests/integration_tests/functional/test_signals.py](tests/integration_tests/functional/test_signals.py)
- [tests/integration_tests/functional/test_snapshot_basic.py](tests/integration_tests/functional/test_snapshot_basic.py)
- [tests/integration_tests/functional/test_vsock.py](tests/integration_tests/functional/test_vsock.py)
- [tests/integration_tests/performance/test_initrd.py](tests/integration_tests/performance/test_initrd.py)

</details>



## Purpose and Scope

Integration tests validate Firecracker's functionality through end-to-end testing of API operations, device behavior, and snapshot/restore workflows. Located in `tests/integration_tests/functional/`, these tests exercise the complete microVM lifecycle from configuration through execution, using the pytest framework with the `Microvm` abstraction layer.

This document focuses on primary test categories:

- **API Integration Tests**: Validation of REST API operations, state transitions, and error handling [tests/integration_tests/functional/test_api.py:3-31]().
- **Snapshot Tests**: Full and differential snapshot creation, restoration, and cross-version compatibility [tests/integration_tests/functional/test_snapshot_basic.py:3-13]().
- **Device Tests**: VirtIO device functionality including vsock, balloon, serial, and block devices [tests/integration_tests/functional/test_vsock.py:3-14](), [tests/integration_tests/functional/test_balloon.py:3-14](), [tests/integration_tests/functional/test_serial_io.py:3-14]().
- **Boot Protocol Tests**: Support for various kernel formats including uncompressed ELF and bzImage boot protocols [tests/integration_tests/functional/test_api.py:51-53]().

For test infrastructure details (fixtures, `Microvm` class, utilities), see [7.1 Test Infrastructure](7.1). For performance testing, see [7.3 Performance Testing](7.3).

Sources: [tests/integration_tests/functional/test_api.py:3-31](), [tests/integration_tests/functional/test_snapshot_basic.py:3-13](), [tests/integration_tests/functional/test_vsock.py:3-14](), [tests/integration_tests/functional/test_balloon.py:3-14](), [tests/integration_tests/functional/test_serial_io.py:3-14]()

## Test Organization

Integration tests are organized into functional categories under `tests/integration_tests/functional/`.

**Diagram: Integration Test Categories**

```mermaid
graph TB
    subgraph "API_Tests[API Integration Tests]"
        API_LIFECYCLE["test_api.py<br/>test_api_happy_start()<br/>test_api_put_update_pre_boot()"]
        API_DRIVE["test_drive_io_engine()<br/>test_api_put_update_pre_boot()"]
        API_NET["test_net_api_put_update_pre_boot()"]
    end
    
    subgraph "Snapshot_Tests[Snapshot Tests]"
        SNAP_BASIC["test_snapshot_basic.py<br/>test_resume()<br/>test_snapshot_current_version()"]
        SNAP_CYCLE["test_cycled_snapshot_restore()<br/>test_patch_drive_snapshot()"]
    end
    
    subgraph "Device_Tests[Device Tests]"
        VSOCK["test_vsock.py<br/>test_vsock()<br/>test_vsock_epipe()<br/>test_vsock_transport_reset_h2g()"]
        BALLOON["test_balloon.py<br/>test_rss_memory_lower()<br/>test_inflate_reduces_free()"]
        SERIAL["test_serial_io.py<br/>test_serial_after_snapshot()<br/>test_serial_dos()"]
    end
    
    subgraph "State_Tests[State Management]"
        PAUSE["test_pause_resume.py<br/>test_pause_resume()"]
    end
    
    API_LIFECYCLE --> API_DRIVE
    API_DRIVE --> API_NET
    
    SNAP_BASIC --> SNAP_CYCLE
    
    VSOCK --> BALLOON
    BALLOON --> SERIAL
    
    PAUSE --> SNAP_BASIC
```

**Test Files and Coverage:**

| Test File | Primary Focus | Key Operations Tested |
|-----------|--------------|----------------------|
| `test_api.py` | REST API validation | PUT/GET on boot-source, machine-config, drives, and network [tests/integration_tests/functional/test_api.py:32-206]() |
| `test_snapshot_basic.py` | Snapshot/restore | Full/diff snapshots, restore, and `sync_snapshot_files` [tests/integration_tests/functional/test_snapshot_basic.py:59-181]() |
| `test_vsock.py` | VirtIO vsock | Host/guest connections, transport reset, and SIGPIPE handling [tests/integration_tests/functional/test_vsock.py:42-206]() |
| `test_balloon.py` | VirtIO balloon | Memory reclamation, RSS monitoring, and deflate-on-OOM [tests/integration_tests/functional/test_balloon.py:96-153]() |
| `test_serial_io.py` | Serial Console | I/O after snapshot, DoS protection, and non-blocking writes [tests/integration_tests/functional/test_serial_io.py:24-228]() |

Sources: [tests/integration_tests/functional/test_api.py:3-31](), [tests/integration_tests/functional/test_snapshot_basic.py:3-13](), [tests/integration_tests/functional/test_vsock.py:3-14](), [tests/integration_tests/functional/test_balloon.py:3-14](), [tests/integration_tests/functional/test_serial_io.py:3-14]()

## API Integration Tests

The `test_api.py` module validates REST API operations, state enforcement, and error handling across Firecracker endpoints [tests/integration_tests/functional/test_api.py:3]().

### API State Enforcement

Firecracker enforces strict state transitions between pre-boot and post-boot phases, validated through negative test cases.

**Diagram: API Configuration to Code Entity Mapping**

```mermaid
graph LR
    subgraph "API_JSON_Configuration[API JSON Configuration]"
        API_BOOT["/boot-source"]
        API_DRIVE["/drives"]
        API_NET["/network-interfaces"]
        API_MACHINE["/machine-config"]
    end
    
    subgraph "Framework_API_Wrapper[tests/framework/http_api.py]"
        API_OBJ["Api class"]
        BOOT_EP["api.boot"]
        DRIVE_EP["api.drive"]
        NET_EP["api.network"]
        MACH_EP["api.machine_config"]
    end

    subgraph "Microvm_Helper[tests/framework/microvm.py]"
        UVM["Microvm class"]
        BASIC_CFG["basic_config()"]
        ADD_DRIVE["add_drive()"]
    end
    
    API_BOOT --> BOOT_EP
    API_DRIVE --> DRIVE_EP
    API_NET --> NET_EP
    API_MACHINE --> MACH_EP

    BOOT_EP --> BASIC_CFG
    DRIVE_EP --> ADD_DRIVE
    MACH_EP --> BASIC_CFG
    
    BASIC_CFG --> UVM
    ADD_DRIVE --> UVM
```

**Test Pattern: Pre-Boot Configuration**
From [tests/integration_tests/functional/test_api.py:86-182]():
- Validates that `PUT` updates to `boot-source`, `drives`, and `machine-config` are allowed before boot.
- Checks that invalid paths for kernels or rootfs return errors [tests/integration_tests/functional/test_api.py:108-128]().
- Validates machine configuration fields like `vcpu_count`, `mem_size_mib`, and `cpu_template` [tests/integration_tests/functional/test_api.py:153-181]().

**Test Pattern: Post-Boot Restrictions**
Constants used for validation [tests/integration_tests/functional/test_api.py:29-34]():
- `NOT_SUPPORTED_BEFORE_START`: `"The requested operation is not supported before starting the microVM."`
- `NOT_SUPPORTED_AFTER_START`: `"The requested operation is not supported after starting the microVM"`

**bzImage Boot Test**
The `test_api_happy_start` test validates that the microVM boots successfully, specifically checking for PVH boot protocol usage when supported [tests/integration_tests/functional/test_api.py:51-53]().

Sources: [tests/integration_tests/functional/test_api.py:24-182](), [tests/framework/microvm.py:204-216](), [tests/framework/http_api.py:37]()

## Snapshot Integration Tests

The `test_snapshot_basic.py` module validates snapshot creation, restoration, and compatibility [tests/integration_tests/functional/test_snapshot_basic.py:3]().

### Snapshot Creation and Restoration

**Diagram: Snapshot Life-cycle in Code**

```mermaid
graph TB
    subgraph "Functional_Tests[tests/integration_tests/functional/test_snapshot_basic.py]"
        TEST_RESUME["test_resume()"]
        TEST_SYNC["test_sync_snapshot_files()"]
        TEST_VER["test_snapshot_current_version()"]
    end
    
    subgraph "Framework_Entities[tests/framework/microvm.py]"
        SNAP_CLASS["Snapshot class"]
        SNAP_SAVE["Snapshot.save_to()"]
        SNAP_LOAD["Snapshot.load_from()"]
        FC_SNAP_FULL["Microvm.snapshot_full()"]
        FC_RESTORE["Microvm.restore_from_snapshot()"]
    end
    
    subgraph "Host_Tools[tests/host_tools/cargo_build.py]"
        SNAP_ED["run_snap_editor_rebase()"]
        REBASE_BIN["run_rebase_snap_bin()"]
    end
    
    TEST_RESUME --> FC_RESTORE
    TEST_SYNC --> FC_SNAP_FULL
    TEST_VER --> FC_SNAP_FULL
    
    FC_SNAP_FULL --> SNAP_CLASS
    FC_RESTORE --> SNAP_LOAD
    SNAP_CLASS --> SNAP_SAVE
    SNAP_ED --> REBASE_BIN
```

**Snapshot Operation Summary:**

| Operation | Framework Method | Description |
|-----------|------------------|-------------|
| Create Snapshot | `vm.make_snapshot(type)` | Captures VM state and memory [tests/integration_tests/functional/test_snapshot_basic.py:147-152]() |
| Load Snapshot | `vm.restore_from_snapshot()` | Performs `PUT /snapshot/load` via API [tests/integration_tests/functional/test_snapshot_basic.py:83]() |
| Verify Version | `--describe-snapshot` | Validates snapshot version compatibility using Firecracker binary [tests/integration_tests/functional/test_snapshot_basic.py:196-200]() |
| Durability Check | `sync_snapshot_files` | Verifies that memory files are byte-identical regardless of the `sync_snapshot_files` flag [tests/integration_tests/functional/test_snapshot_basic.py:127-177]() |
| VMGenID Check | `check_vmgenid_update_count` | Verifies kernel reseeds CRNG on resume via `DMESG_VMGENID_RESUME` [tests/integration_tests/functional/test_snapshot_basic.py:43-49]() |

Sources: [tests/integration_tests/functional/test_snapshot_basic.py:3-200](), [tests/framework/microvm.py:92-184](), [tests/host_tools/cargo_build.py:110-133]()

## Device and Subsystem Tests

### VSocket Device Tests

The `test_vsock.py` module validates bidirectional communication between host and guest [tests/integration_tests/functional/test_vsock.py:5-14]().

- **Bidirectional Connectivity**: Validates guest-initiated and host-initiated connections using `HostEchoWorker` and `check_vsock_device` [tests/integration_tests/functional/test_vsock.py:76-88]().
- **SIGPIPE Handling**: A negative test ensuring Firecracker does not exit when a UDS socket is closed with data in flight, checking the `sigpipe` signal metric [tests/integration_tests/functional/test_vsock.py:118-127]().
- **Transport Reset**: Validates that vsock connections are reset after snapshot restore, forcing clients to re-establish connectivity [tests/integration_tests/functional/test_vsock.py:201-206]().
- **Pause/Resume RX Fix**: `test_vsock_bare_pause_resume` ensures that new host-initiated connections work after a bare pause/resume cycle, confirming the fix for the TRANSPORT_RESET RX gate [tests/integration_tests/functional/test_vsock.py:158-198]().

### Balloon Device Tests

The `test_balloon.py` module validates memory management through the virtio-balloon device [tests/integration_tests/functional/test_balloon.py:3]().

- **RSS Monitoring**: `_test_rss_memory_lower` verifies that inflating the balloon reduces the Firecracker process's Resident Set Size (RSS) after guest memory is dirtied by `make_guest_dirty_memory` [tests/integration_tests/functional/test_balloon.py:80-109]().
- **Guest Memory Stats**: `test_inflate_reduces_free` uses the `MeminfoGuest` utility to confirm that the guest OS reports less free memory when the balloon is inflated [tests/integration_tests/functional/test_balloon.py:134-166]().
- **Deflate on OOM**: Verifies the `deflate_on_oom` policy by creating memory pressure in the guest and checking if `actual_mib` decreases [tests/integration_tests/functional/test_balloon.py:170-212]().

### Serial Console Tests

The `test_serial_io.py` module validates the behavior of the serial console under various conditions [tests/integration_tests/functional/test_serial_io.py:3]().

- **Snapshot Persistence**: `test_serial_after_snapshot` ensures the shell prompt is reachable after restoration [tests/integration_tests/functional/test_serial_io.py:24-61]().
- **Active TX Snapshot**: `test_serial_active_tx_snapshot` validates that a guest actively transmitting (e.g., `cat /dev/zero`) can be snapshotted and resumed without losing the console [tests/integration_tests/functional/test_serial_io.py:67-113]().
- **DoS Protection**: `test_serial_dos` verifies that flooding the serial console does not cause Firecracker memory usage to grow unbounded [tests/integration_tests/functional/test_serial_io.py:161-190]().
- **Non-blocking Writes**: `test_serial_block` ensures that the vCPU thread is never blocked even if the stdout consumer (e.g., `screen`) is stopped [tests/integration_tests/functional/test_serial_io.py:193-228]().

Sources: [tests/integration_tests/functional/test_vsock.py:5-206](), [tests/integration_tests/functional/test_balloon.py:80-212](), [tests/integration_tests/functional/test_serial_io.py:24-228](), [tests/framework/utils_vsock.py:25-90]()

---

# Page: Performance Testing

# Performance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/firecracker/src/api_server/request/machine_configuration.rs](src/firecracker/src/api_server/request/machine_configuration.rs)
- [tests/framework/utils_iperf.py](tests/framework/utils_iperf.py)
- [tests/integration_tests/functional/test_huge_pages.py](tests/integration_tests/functional/test_huge_pages.py)
- [tests/integration_tests/functional/test_logging.py](tests/integration_tests/functional/test_logging.py)
- [tests/integration_tests/functional/test_pmem.py](tests/integration_tests/functional/test_pmem.py)
- [tests/integration_tests/functional/test_snapshot_not_losing_dirty_pages.py](tests/integration_tests/functional/test_snapshot_not_losing_dirty_pages.py)
- [tests/integration_tests/performance/test_balloon.py](tests/integration_tests/performance/test_balloon.py)
- [tests/integration_tests/performance/test_block.py](tests/integration_tests/performance/test_block.py)
- [tests/integration_tests/performance/test_boottime.py](tests/integration_tests/performance/test_boottime.py)
- [tests/integration_tests/performance/test_hotplug_memory.py](tests/integration_tests/performance/test_hotplug_memory.py)
- [tests/integration_tests/performance/test_memory_overhead.py](tests/integration_tests/performance/test_memory_overhead.py)
- [tests/integration_tests/performance/test_network.py](tests/integration_tests/performance/test_network.py)
- [tests/integration_tests/performance/test_process_startup_time.py](tests/integration_tests/performance/test_process_startup_time.py)
- [tests/integration_tests/performance/test_snapshot.py](tests/integration_tests/performance/test_snapshot.py)
- [tests/integration_tests/performance/test_vsock.py](tests/integration_tests/performance/test_vsock.py)

</details>



This document covers Firecracker's comprehensive performance testing infrastructure, including automated benchmarks, metrics collection systems, and specialized monitors for resource utilization. Performance testing ensures that microVM boot times, I/O throughput, network latency, and resource overhead remain within acceptable bounds across code changes.

For information about functional integration testing, see [Integration Tests](#7.2). For A/B testing and CI/CD pipeline details, see [A/B Testing and Regression Detection](#7.4).

## Performance Testing Architecture

The performance testing system consists of several interconnected components that measure, compare, and validate Firecracker's performance characteristics.

### Performance Testing Logic Flow
```mermaid
graph TB
    subgraph "Python Integration Framework"
        PYTEST["pytest Framework"]
        PERF_SUITES["tests/integration_tests/performance/"]
        METRICS_HOST["framework/utils.py"]
        IPERF_UTIL["framework/utils_iperf.py<br/>IPerf3Test"]
    end
    
    subgraph "Firecracker Runtime"
        VMM_METRICS["src/vmm/src/logger/metrics.rs<br/>METRICS Static"]
        BOOT_TIMER_DEV["test_boottime.py<br/>launch_vm_with_boot_timer()"]
    end
    
    subgraph "Measurement Logic"
        BOOT_MEASURE["get_boottime_device_info()<br/>Regex Log Parsing"]
        STARTUP_MEASURE["_test_startup_time()<br/>Process Start Latency"]
        MEM_MEASURE["test_memory_overhead.py<br/>psutil mapping"]
    end

    PERF_SUITES -->|"uses"| VMM_METRICS
    PERF_SUITES -->|"orchestrates"| IPERF_UTIL
    PERF_SUITES -->|"configures"| VMM_METRICS
    
    BOOT_TIMER_DEV -->|"triggers"| BOOT_MEASURE
    VMM_METRICS -->|"emits"| STARTUP_MEASURE
    PERF_SUITES -->|"samples"| MEM_MEASURE
```
Sources: [tests/integration_tests/performance/test_boottime.py:102-143](), [tests/framework/utils_iperf.py:13-39](), [tests/integration_tests/performance/test_memory_overhead.py:73-97]()

## Metrics Collection Framework

Firecracker features a built-in metrics system that flushes JSON-formatted data periodically or on-demand via the API. The framework provides structured data for identifying regressions in throughput, latency, and resource usage.

### Metrics Implementation
The VMM uses specialized structures to track performance data. In the API layer, metrics are incremented for every request type to track load and failure rates. [src/firecracker/src/api_server/request/machine_configuration.rs:12-20]()

The API server tracks specific startup metrics:
*   `process_startup_time_us`: Measures the wall-clock time from process start to socket bind. [tests/integration_tests/performance/test_process_startup_time.py:67-67]()
*   `process_startup_time_cpu_us`: Measures the CPU time consumed during the same interval. [tests/integration_tests/performance/test_process_startup_time.py:68-68]()

### Key Metrics Categories
| Component | Key Metrics Tracked |
|-----------|---------------------|
| `api_server` | Process startup times (Wall-clock and CPU). [tests/integration_tests/performance/test_process_startup_time.py:67-68]() |
| `latencies_us` | Snapshot operation latencies, including `load_snapshot`. [tests/integration_tests/performance/test_snapshot.py:137-140]() |
| `memory_hotplug` | Success/failure counts for `plug_fails`, `unplug_fails`, and `unplug_discard_fails`. [tests/integration_tests/performance/test_hotplug_memory.py:169-177]() |
| `block` | Bandwidth (`bw_read`/`bw_write`) and completion latency (`clat_read`/`clat_write`). [tests/integration_tests/performance/test_block.py:88-102]() |

Sources: [tests/integration_tests/performance/test_process_startup_time.py:67-68](), [tests/integration_tests/performance/test_snapshot.py:137-140](), [tests/integration_tests/performance/test_hotplug_memory.py:169-177](), [tests/integration_tests/performance/test_block.py:88-102]()

## Boot Time Performance

The boot time testing framework measures microVM initialization and guest boot performance using a specialized "boot-timer" device and log analysis.

### Measurement Methods
1.  **Boot Timer Device**: Triggered by the jailer `--boot-timer` flag. The test parses logs for `Guest-boot-time` using regex to extract microseconds and CPU microseconds. [tests/integration_tests/performance/test_boottime.py:24-49]()
2.  **Firecracker Log Events**: The framework parses timestamps for `event_start` and `event_end` tags in the Firecracker logs to calculate durations for internal VMM tasks like `build microvm for boot`. [tests/integration_tests/performance/test_boottime.py:52-68]()
3.  **Systemd Analyze**: For VMs with a full userspace, `systemd-analyze` is called via SSH to retrieve kernel and userspace startup times. [tests/integration_tests/performance/test_boottime.py:71-99]()

### Boot Measurement Sequence
```mermaid
sequenceDiagram
    participant T as test_boottime.py
    participant V as Microvm Instance
    participant L as Firecracker Logs
    
    T->>V: spawn() with --boot-timer
    V->>L: event_start: build microvm for boot
    V->>V: Guest Kernel Init
    V->>L: Guest-boot-time = X us
    T->>L: find_events(log_data)
    T->>T: get_boottime_device_info()
    T->>V: ssh "systemd-analyze"
    V-->>T: kernel + userspace timings
```
Sources: [tests/integration_tests/performance/test_boottime.py:102-143](), [tests/integration_tests/performance/test_boottime.py:163-220]()

## Process Startup Performance

`test_process_startup_time.py` validates that the Firecracker process reaches a ready state (API socket bound) within defined limits. This is tested under various security and environment configurations:
*   **New PID Namespace**: Startup with the jailer `new_pid_ns = True`. [tests/integration_tests/performance/test_process_startup_time.py:19-28]()
*   **Daemonization**: Startup when the jailer detaches Firecracker from the controlling terminal. [tests/integration_tests/performance/test_process_startup_time.py:31-38]()
*   **Custom Seccomp**: Startup latency when loading custom BPF filters via the `seccomp-filter` jailer argument. [tests/integration_tests/performance/test_process_startup_time.py:42-50]()

Sources: [tests/integration_tests/performance/test_process_startup_time.py:19-51]()

## Resource Monitoring

### Memory Overhead Monitoring
Firecracker tracks memory overhead using `psutil` to inspect the VMM process memory maps. The logic differentiates between guest memory regions and VMM-specific overhead. [tests/integration_tests/performance/test_memory_overhead.py:73-90]()

*   **Binary RSS**: Resident set size of the mappings originating from the Firecracker binary. [tests/integration_tests/performance/test_memory_overhead.py:83-85]()
*   **Overhead RSS**: Total RSS excluding the guest memory regions (accounting for the memory gap on x86_64, `X86_MEMORY_GAP_START = 3072MB`). [tests/integration_tests/performance/test_memory_overhead.py:26-27](), [tests/integration_tests/performance/test_memory_overhead.py:87-89]()

### I/O and Network Throughput
Throughput tests for Network and Vsock use the `IPerf3Test` class to orchestrate benchmarks between the host and the guest. [tests/framework/utils_iperf.py:13-39]()

The execution flow involves:
1.  Spawning `iperf3` servers on the host, pinned to specific physical CPUs using `--affinity`. [tests/framework/utils_iperf.py:44-51]()
2.  Spawning `iperf3` clients within the guest via SSH, pinned to vCPUs. [tests/framework/utils_iperf.py:89-103]()
3.  Simultaneously tracking host CPU utilization for the Firecracker process using `track_cpu_utilization`. [tests/framework/utils_iperf.py:58-64]()

### IPerf3 Test Execution
```mermaid
graph LR
    subgraph "IPerf3Test.run_test()"
        H_SRV["Host: iperf3 -sD (Server)"]
        G_CLI["Guest: iperf3 -c (Client)"]
        CPU_TRK["track_cpu_utilization(fc_pid)"]
        COLL["emit_iperf3_metrics()"]
    end

    H_SRV --- G_CLI
    G_CLI --> CPU_TRK
    CPU_TRK --> COLL
    G_CLI --> COLL
```
Sources: [tests/framework/utils_iperf.py:40-80](), [tests/framework/utils_iperf.py:130-157]()

### Snapshot Performance
Snapshot performance is evaluated across two primary dimensions:
*   **Restore Latency**: The time required for the `load_snapshot` API call to complete, extracted from the `latencies_us` metrics block. [tests/integration_tests/performance/test_snapshot.py:103-143]()
*   **Post-Restore Latency**: The latency of the first memory accesses inside the guest after restoration. This test uses a `fast_page_fault_helper` in the guest and supports various UFFD (Userfaultfd) handlers (`on_demand`, `fault_all`). [tests/integration_tests/performance/test_snapshot.py:151-201]()
*   **Reliability**: Ensuring differential snapshots function correctly even after transient errors like "No space left on device". [tests/integration_tests/functional/test_snapshot_not_losing_dirty_pages.py:30-65]()

Sources: [tests/integration_tests/performance/test_snapshot.py:36-101](), [tests/integration_tests/performance/test_snapshot.py:151-201](), [tests/integration_tests/functional/test_snapshot_not_losing_dirty_pages.py:30-65]()

---

# Page: A/B Testing and Regression Detection

# A/B Testing and Regression Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/common.py](.buildkite/common.py)
- [.buildkite/pipeline_cpu_template.py](.buildkite/pipeline_cpu_template.py)
- [.buildkite/pipeline_cross.py](.buildkite/pipeline_cross.py)
- [.buildkite/pipeline_perf.py](.buildkite/pipeline_perf.py)
- [.buildkite/pipeline_pr.py](.buildkite/pipeline_pr.py)
- [.buildkite/pipeline_pr_no_block.py](.buildkite/pipeline_pr_no_block.py)
- [src/vmm/benches/cpu_templates.rs](src/vmm/benches/cpu_templates.rs)
- [tests/framework/ab_test.py](tests/framework/ab_test.py)
- [tests/integration_tests/performance/test_mmds.py](tests/integration_tests/performance/test_mmds.py)
- [tools/ab_plot.py](tools/ab_plot.py)
- [tools/ab_test.py](tools/ab_test.py)

</details>



This page covers Firecracker's automated performance comparison system and continuous integration pipelines. The A/B testing framework enables statistical performance regression detection across git revisions, while the CI/CD system orchestrates builds, tests, and deployments.

For performance test implementation details, see [Performance Testing](#7.3). For integration test framework architecture, see [Test Infrastructure](#7.1).

## A/B Testing Framework Architecture

Firecracker's A/B testing system performs automated performance comparisons between two versions of the codebase, typically comparing a baseline revision against a proposed change. The framework uses statistical analysis to detect performance regressions with configurable significance thresholds.

### Core A/B Test Components

```mermaid
graph TB
    subgraph "A/B Test Execution (Code Space)"
        ABTOOL["tools/ab_test.py<br/>Main A/B test runner"]
        COLLECT["collect_data()<br/>Test execution & data collection"]
        ANALYZE["analyze_data()<br/>Statistical analysis"]
        PLOT["tools/ab_plot.py<br/>Visualization"]
    end
    
    subgraph "Test Framework Integration"
        GITAB["git_ab_test()<br/>tests/framework/ab_test.py"]
        HOSTAB["git_ab_test_host_command()<br/>Revision comparison"]
    end
    
    subgraph "Statistical Engine"
        PERMTEST["check_regression()<br/>Permutation test"]
        SCIPY["scipy.stats.permutation_test"]
        METRICS["metrics.json<br/>Metrics data"]
    end
    
    ABTOOL --> COLLECT
    COLLECT --> ANALYZE
    ANALYZE --> PERMTEST
    PERMTEST --> SCIPY
    
    GITAB --> ABTOOL
    HOSTAB --> GITAB
    
    METRICS --> ANALYZE
    ANALYZE --> PLOT
```

The `ab_test.py` script coordinates the entire A/B testing process for performance metrics. It executes tests against two different Firecracker binaries and performs statistical regression analysis on the collected data [tools/ab_test.py:4-17](). For functional A/B testing (e.g., security audits), the `tests/framework/ab_test.py` provides utilities to compare command outputs across git revisions [tests/framework/ab_test.py:52-79]().

Sources: [tools/ab_test.py:4-17](), [tests/framework/ab_test.py:52-79](), [tests/framework/ab_test.py:117-135]()

### Metrics Processing and Data Collection

A/B tests extract performance metrics from `metrics.json` files generated during integration tests. The `load_data_series` function recursively collects these files and parses dimensions to identify corresponding data points between A and B runs [tools/ab_test.py:149-169]().

The system uses `frozenset` of dimension key-value pairs to match test scenarios between A and B runs [tools/ab_test.py:157-158](). This ensures that comparisons are only performed between identical configurations (e.g., same instance type, vCPU count, and guest kernel). Specific volatile metrics, such as `cpu_utilization`, are ignored during data loading to reduce noise [tools/ab_test.py:162-163]().

Sources: [tools/ab_test.py:149-169](), [tools/ab_plot.py:77-98]()

### Statistical Regression Detection

The `check_regression` function implements a permutation test using `scipy.stats.permutation_test` to determine if performance differences between two sample sets are statistically significant [tools/ab_plot.py:28-47](). This non-parametric test is robust against non-normal distributions common in performance measurements.

```mermaid
graph TB
    subgraph "Input Data"
        SAMPLEA["A samples<br/>Baseline performance"]
        SAMPLEB["B samples<br/>Test performance"] 
    end
    
    subgraph "Permutation Test (check_regression)"
        STATISTIC["Mean difference<br/>lambda x, y: stat(y) - stat(x)"]
        PERMUTE["scipy.stats.permutation_test<br/>n_resamples=9999"]
        PVALUE["P-value calculation"]
    end
    
    subgraph "Regression Analysis (ab_test.py)"
        THRESHOLD["Significance threshold<br/>--significance"]
        STRENGTH["Absolute strength<br/>--absolute-strength"]
        NOISE["Noise threshold<br/>--noise-threshold"]
    end
    
    SAMPLEA --> STATISTIC
    SAMPLEB --> STATISTIC
    STATISTIC --> PERMUTE
    PERMUTE --> PVALUE
    PVALUE --> THRESHOLD
    STATISTIC --> STRENGTH
```

The algorithm handles unit conversions for pretty-printing results using `reduce_value` and `format_with_reduced_unit` [tools/ab_test.py:87-117](). It supports a wide range of units including time (Seconds to Microseconds), size (Bytes to Terabytes), and throughput (Bits/Second to Terabits/Second) [tools/ab_test.py:34-84]().

Sources: [tools/ab_plot.py:28-47](), [tools/ab_test.py:34-84](), [tools/ab_test.py:87-117]()

## CI/CD Integration

Firecracker uses Buildkite for continuous integration with dynamically generated pipelines. The system is designed to handle complex matrices of instance types and architectures.

### Functional A/B Tests

Functional A/B tests compare the behavior of a PR branch against its target branch (e.g., `main`). This is used for tests where the ground truth is volatile or external, such as `cargo audit` [tests/framework/ab_test.py:4-23]().

*   **Logic**: If the PR environment is detected via `global_props.buildkite_pr`, the test runs twice (A and B revisions) and compares the output [tests/framework/ab_test.py:106-108]().
*   **Comparators**: Utilities like `set_did_not_grow_comparator` allow checking that a PR does not introduce new issues (e.g., new vulnerable dependencies) while allowing existing ones to persist if they were already in the base branch [tests/framework/ab_test.py:137-145]().

Sources: [tests/framework/ab_test.py:4-23](), [tests/framework/ab_test.py:106-108](), [tests/framework/ab_test.py:137-145]()

### Performance Pipeline Orchestration

The Buildkite performance pipeline is generated dynamically by `.buildkite/pipeline_perf.py`. It defines a set of standard performance tests and their resource requirements [ .buildkite/pipeline_perf.py:18-100]().

| Test Name | Target Script | CPU Pinning / Memory Node |
| :--- | :--- | :--- |
| `virtio-block-sync` | `test_block.py::test_block_performance` | `-c 1-10 -m 0` |
| `network` | `test_network.py` | `-c 1-10 -m 0` |
| `snapshot-latency` | `test_snapshot.py::test_restore_latency` | `-c 1-12 -m 0` |
| `mmds` | `test_mmds.py` | `-c 1-10 -m 0` |

To ensure measurement stability, performance tests are scheduled on dedicated Buildkite agents using the `ag=1` agent tag, ensuring no two performance tests run on the same physical instance simultaneously [.buildkite/pipeline_perf.py:127-128]().

Sources: [.buildkite/pipeline_perf.py:18-100](), [.buildkite/pipeline_perf.py:127-128]()

### Cross-Instance and Cross-Kernel Testing

Firecracker performs regression detection for snapshot restoration across different host kernel versions and instance types. The `.buildkite/pipeline_cross.py` script generates a matrix of `snapshot-create` and `snapshot-restore` steps [ .buildkite/pipeline_cross.py:5-10]().

*   **Snapshot Creation**: Snapshots are generated on a source instance/kernel and uploaded as Buildkite artifacts [.buildkite/pipeline_cross.py:33-43]().
*   **Snapshot Restoration**: The pipeline attempts to restore these snapshots on target instances. The system enforces support rules, such as preventing restoration from a newer host kernel to an older one [.buildkite/pipeline_cross.py:105-107]().

Sources: [.buildkite/pipeline_cross.py:33-43](), [.buildkite/pipeline_cross.py:105-107]()

## Known Performance Variance Patterns

The system maintains an `IGNORED` list of test patterns known to exhibit high variance, preventing these from causing false regression alerts [tools/ab_test.py:119-135](). This includes:
*   Block latencies (`clat_read`, `clat_write`) when using the `libaio` engine (async submission) [tools/ab_test.py:121-123]().
*   Specific boot time metrics like `resume_time` [tools/ab_test.py:125]().
*   Memory hotplug metrics (excluding `total_time`), such as `api_time` and `fc_time` [tools/ab_test.py:127-134]().

Specific tests like MMDS performance are configured with a high number of iterations (`max_iterations: 30`) and a decorrelation period (`ITERATION_PERIOD = 0.100`) to spread datapoint collection over a longer period and minimize system noise impact [.buildkite/pipeline_perf.py:93-98](), [tests/integration_tests/performance/test_mmds.py:15-22]().

Sources: [tools/ab_test.py:119-135](), [.buildkite/pipeline_perf.py:93-98](), [tests/integration_tests/performance/test_mmds.py:15-22]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/common.py](.buildkite/common.py)
- [.buildkite/pipeline_cpu_template.py](.buildkite/pipeline_cpu_template.py)
- [.buildkite/pipeline_cross.py](.buildkite/pipeline_cross.py)
- [.buildkite/pipeline_perf.py](.buildkite/pipeline_perf.py)
- [.buildkite/pipeline_pr.py](.buildkite/pipeline_pr.py)
- [.buildkite/pipeline_pr_no_block.py](.buildkite/pipeline_pr_no_block.py)
- [.github/workflows/deny_dirty_cargo_locks.yml](.github/workflows/deny_dirty_cargo_locks.yml)
- [.github/workflows/dependency_modification_check.yml](.github/workflows/dependency_modification_check.yml)
- [.github/workflows/send_pr_notification.yml](.github/workflows/send_pr_notification.yml)
- [.github/workflows/send_release_notification.yml](.github/workflows/send_release_notification.yml)
- [.github/workflows/trigger_ab_tests.yml](.github/workflows/trigger_ab_tests.yml)
- [src/vmm/benches/cpu_templates.rs](src/vmm/benches/cpu_templates.rs)
- [tests/framework/ab_test.py](tests/framework/ab_test.py)
- [tests/integration_tests/performance/test_mmds.py](tests/integration_tests/performance/test_mmds.py)
- [tools/ab_test.py](tools/ab_test.py)

</details>



## Overview

This document describes Firecracker's CI/CD pipeline system, which uses Buildkite to orchestrate automated testing, performance validation, and release processes. The pipeline generation framework is implemented in Python and produces JSON pipeline definitions that Buildkite executes on EC2 metal instances.

For information about the testing framework and test infrastructure that these pipelines execute, see [Testing Framework](#7) and [Test Infrastructure](#7.1). For details on A/B testing methodology and statistical analysis, see [A/B Testing and Regression Detection](#7.4).

**Scope**: This page covers pipeline generation scripts in `.buildkite/`, the `BKPipeline` framework, artifact management, and integration with Buildkite. It does not cover the pytest test code itself or devtool wrapper functionality.

Sources: [.buildkite/common.py:4-6](), [.buildkite/pipeline_pr.py:5-6](), [.buildkite/pipeline_perf.py:5]()

## Pipeline Generation Framework

### BKPipeline Class

The `BKPipeline` class in `.buildkite/common.py` provides a high-level abstraction for constructing Buildkite pipeline JSON. It handles common patterns like instance/platform matrix expansion, artifact downloading, dependency management, and build sharing.

**Natural Language to Code Entity Space: Pipeline Generation**

Title: Pipeline Orchestration Components
```mermaid
graph TB
    subgraph "Pipeline Generator Scripts (Natural Language Space)"
        PR["pipeline_pr.py<br/>PR validation"]
        Perf["pipeline_perf.py<br/>Performance tests"]
        CPU["pipeline_cpu_template.py<br/>CPU template tests"]
        Cross["pipeline_cross.py<br/>Cross-instance tests"]
        NoBlock["pipeline_pr_no_block.py<br/>Optional tests"]
    end
    
    subgraph "BKPipeline Class (Code Entity Space)"
        BKPipeline["BKPipeline class<br/>[.buildkite/common.py:248]"]
        BuildStep["BKPipeline.__init__(with_build_step=True)<br/>[.buildkite/common.py:252]"]
        GroupStep["BKPipeline.build_group()<br/>[.buildkite/common.py:365]"]
        DevtoolTest["BKPipeline.devtool_test()<br/>[.buildkite/common.py:393]"]
    end
    
    subgraph "Configuration Entities"
        Instances["DEFAULT_INSTANCES<br/>[.buildkite/common.py:18]"]
        Platforms["DEFAULT_PLATFORMS<br/>[.buildkite/common.py:35]"]
        CommonParser["COMMON_PARSER<br/>[.buildkite/common.py:199]"]
    end
    
    subgraph "Output"
        JSON["Pipeline JSON<br/>BKPipeline.to_json()"]
    end
    
    PR --> BKPipeline
    Perf --> BKPipeline
    CPU --> BKPipeline
    Cross --> BKPipeline
    NoBlock --> BKPipeline
    
    BKPipeline --> BuildStep
    BKPipeline --> GroupStep
    BKPipeline --> DevtoolTest
    
    CommonParser --> BKPipeline
    Instances --> BKPipeline
    Platforms --> BKPipeline
    
    BKPipeline --> JSON
```

**BKPipeline Initialization and Core Methods**

The `BKPipeline` class constructor automatically creates a shared build step if `with_build_step=True` [[.buildkite/common.py:252-258]](). This build compiles Firecracker once and uploads it as a tarball artifact that all subsequent test steps download [[.buildkite/common.py:303-342]]().

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `__init__` | Initialize pipeline with defaults | `with_build_step`, `priority`, `agents`, `retry` [[.buildkite/common.py:248-268]]() |
| `build_group` | Create test group across instances × platforms | `label`, `command`, `instances`, `platforms` [[.buildkite/common.py:365-381]]() |
| `build_group_per_arch` | Create test group for x86_64 and aarch64 only | `label`, `command`, `set_key` [[.buildkite/common.py:383-391]]() |
| `add_step` | Add raw step to pipeline | `step`, `depends_on_build` [[.buildkite/common.py:344-354]]() |
| `devtool_test` | Generate `devtool test` command | `devtool_opts`, `pytest_opts` [[.buildkite/common.py:393-410]]() |
| `devtool_download_artifacts` | Generate artifact download command | `artifacts` [[.buildkite/common.py:412-416]]() |
| `to_json` | Serialize pipeline to JSON | - [[.buildkite/common.py:421-423]]() |

Sources: [.buildkite/common.py:248-423](), [.buildkite/common.py:18-32]()

### Instance and Platform Matrix

The framework supports testing across multiple EC2 instance types and kernel versions. The `group` function in `common.py` expands a single logical test step into multiple physical steps, one for each (instance, platform) combination [[.buildkite/common.py:76-100]]().

Title: Matrix Expansion Logic
```mermaid
graph LR
    subgraph "Input"
        LogicalStep["Logical Step<br/>label='functional'<br/>command='pytest ...'"]
    end
    
    subgraph "Matrix Expansion (common.py: group)"
        Instances["DEFAULT_INSTANCES<br/>- m5n.metal<br/>- m6i.metal<br/>- m6a.metal<br/>- m7g.metal"]
        Platforms["DEFAULT_PLATFORMS<br/>- (al2, linux_5.10)<br/>- (al2023, linux_6.1)<br/>- (al2023, linux_6.18)"]
    end
    
    subgraph "Output Steps"
        S1["functional-m5n.metal-al2-linux_5.10"]
        S2["functional-m5n.metal-al2023-linux_6.1"]
        S3["functional-m6i.metal-al2-linux_5.10"]
        S4["..."]
        S5["functional-m7g.metal-al2023-linux_6.18"]
    end
    
    LogicalStep --> Instances
    LogicalStep --> Platforms
    Instances --> S1
    Instances --> S2
    Instances --> S3
    Instances --> S4
    Platforms --> S1
    Platforms --> S2
    Platforms --> S3
    Platforms --> S4
    Instances --> S5
    Platforms --> S5
```

Sources: [.buildkite/common.py:76-100](), [.buildkite/common.py:18-39]()

### Shared Build Pattern

The `shared_build` function implements a "build once, test many times" pattern. It handles three scenarios:

1. **Nightly pipeline**: Compile HEAD of main [[.buildkite/common.py:241-243]]().
2. **PR pipeline**: Compile HEAD of main (revision A) and HEAD of PR branch (revision B) [[.buildkite/common.py:235-240]]().
3. **A/B-test pipeline**: Compile revisions specified in `REVISION_A` and `REVISION_B` environment variables [[.buildkite/common.py:228-234]]().

The build artifact is given a unique key (using `random_str(k=8)`) which is referenced by all dependent test steps via the `depends_on` field [[.buildkite/common.py:209-211]](), [[.buildkite/common.py:327]](). The `BKPipeline` class automatically injects artifact download and extraction commands at the beginning of each test step when a shared build is present [[.buildkite/common.py:303-342]]().

Sources: [.buildkite/common.py:219-246](), [.buildkite/common.py:303-342](), [.buildkite/common.py:209-211]()

## Pipeline Types

### PR Pipeline (pipeline_pr.py)

The PR pipeline runs on every pull request and performs comprehensive validation. It conditionally executes steps based on changed files to optimize CI time.

**Key Features**:
- **Style check**: Runs `./tools/devtool -y checkstyle` without depending on the build step [[.buildkite/pipeline_pr.py:32-38]]().
- **Conditional execution**: Uses `get_changed_files` [[.buildkite/common.py:103]]() and `run_all_tests` [[.buildkite/common.py:118]]() to determine which tests to run [[.buildkite/pipeline_pr.py:88-110]]().
- **Documentation-only changes**: If only `.md` files changed, `with_build_step` is set to false [[.buildkite/pipeline_pr.py:23-30]]().
- **Kani Verification**: Runs formal verification via `test_kani.py` if Rust files or lockfiles change [[.buildkite/pipeline_pr.py:70-87]]().
- **Sanity Builds**: Triggers `dev-container-sanity-build` if Dockerfiles change [[.buildkite/pipeline_pr.py:40-45]]() or `ci-artifacts-sanity-build` if guest resources change via `ci_artifacts_change_mode` [[.buildkite/common.py:132]](), [[.buildkite/pipeline_pr.py:50-58]]().
- **Parallel execution**: Functional tests run with `-n 16 --dist worksteal` [[.buildkite/pipeline_pr.py:98]]().

Sources: [.buildkite/pipeline_pr.py:1-111](), [.buildkite/common.py:103-129]()

### Performance Pipeline (pipeline_perf.py)

The performance pipeline orchestrates A/B testing between two Firecracker revisions. Each test is pinned to specific NUMA nodes to ensure consistent performance measurements.

**NUMA Pinning**: The `devtool_opts` parameter (e.g., `-c 1-10 -m 0`) restricts the docker container's CPUs to specific cores and memory nodes [[.buildkite/pipeline_perf.py:13-17]](). Core 0 is excluded as the OS uses it for housekeeping tasks [[.buildkite/pipeline_perf.py:15-16]]().

**Performance Test Dictionary Structure**:

| Test | Label | Tests | devtool_opts |
|------|-------|-------|--------------|
| `virtio-block-sync` | `virtio-block-sync` | `test_block.py::test_block_performance -k 'not Async'` | `-c 1-10 -m 0` [[.buildkite/pipeline_perf.py:19-23]]() |
| `network` | `network` | `integration_tests/performance/test_network.py` | `-c 1-10 -m 0` [[.buildkite/pipeline_perf.py:40-44]]() |
| `mmds` | `mmds` | `integration_tests/performance/test_mmds.py` | `-c 1-10 -m 0` [[.buildkite/pipeline_perf.py:89-92]]() |
| `boottime` | `boottime` | `test_boottime.py::test_boottime` | `-c 1-10 -m 0` [[.buildkite/pipeline_perf.py:73-77]]() |

Sources: [.buildkite/pipeline_perf.py:18-100](), [.buildkite/pipeline_perf.py:13-17]()

### CPU Template Pipeline (pipeline_cpu_template.py)

This pipeline tests CPU template functionality, including snapshot creation/restoration across different CPU configurations and instance types.

**Snapshot Test Flow**:
1. **Create Phase**: Generate snapshots on each (instance, OS, kernel) combination using `group_snapshot_restore` [[.buildkite/pipeline_cpu_template.py:87-99]]().
2. **Wait**: Buildkite barrier ensures all snapshots are created before restoration via the `depends_on` field [[.buildkite/pipeline_cpu_template.py:140]]().
3. **Restore Phase**: Restore snapshots on same and cross-instance combinations, downloading artifacts from the create phase [[.buildkite/pipeline_cpu_template.py:111-137]]().

Sources: [.buildkite/pipeline_cpu_template.py:79-142](), [.buildkite/pipeline_cpu_template.py:44-75]()

### Cross-Instance Snapshot Pipeline (pipeline_cross.py)

This pipeline validates snapshot compatibility across different instance types and kernel versions [[.buildkite/pipeline_cross.py:5-10]]().

**Kernel Version Constraints**:
- Restoring older → newer kernel: **Supported**.
- Restoring newer → older kernel: **Not supported** [[.buildkite/pipeline_cross.py:105-106]]().
- Same instance, same kernel: **Skipped** (already tested in integration tests) [[.buildkite/pipeline_cross.py:103-104]]().
- Adjacent kernel versions: Restores between `linux_5.10` and `linux_6.18` are skipped to only test adjacent versions [[.buildkite/pipeline_cross.py:109-110]]().

Sources: [.buildkite/pipeline_cross.py:93-111](), [.buildkite/pipeline_cross.py:33-43]()

## A/B Testing Orchestration

### Automated Performance Regression Detection

Firecracker uses GitHub Actions to automatically trigger Buildkite A/B performance tests when performance-sensitive files (Rust code, Cargo files, seccomp filters) are modified [[.github/workflows/trigger_ab_tests.yml:25-34]]().

**Natural Language to Code Entity Space: A/B Trigger**

Title: A/B Performance Trigger Flow
```mermaid
graph TB
    subgraph "GitHub Action (Natural Language Space)"
        Merge["PR Merged to Main"]
        CheckFiles["Check for .rs, .toml, .lock, .cargo/config"]
        CheckSeccomp["Check resources/seccomp/*"]
    end
    
    subgraph "Trigger Logic (Code Entity Space)"
        DiffCmd["git diff --name-only github.event.before..github.event.after<br/>[.github/workflows/trigger_ab_tests.yml:30]"]
        SchedVar["should_schedule_ab_test=1<br/>[.github/workflows/trigger_ab_tests.yml:32]"]
        BKApi["curl -X POST /performance-a-b-tests/builds<br/>[.github/workflows/trigger_ab_tests.yml:36]"]
    end
    
    subgraph "Buildkite Pipeline"
        REVA["REVISION_A = os.environ.get('REVISION_A')<br/>[.buildkite/pipeline_perf.py:102]"]
        REVB["REVISION_B = os.environ.get('REVISION_B')<br/>[.buildkite/pipeline_perf.py:103]"]
        ABFlag["devtool_opts += ' --ab'<br/>[.buildkite/pipeline_perf.py:149]"]
    end
    
    Merge --> CheckFiles
    Merge --> CheckSeccomp
    CheckFiles --> DiffCmd
    CheckSeccomp --> DiffCmd
    DiffCmd --> SchedVar
    SchedVar --> BKApi
    BKApi --> REVA
    BKApi --> REVB
    REVA --> ABFlag
    REVB --> ABFlag
```

Sources: [.github/workflows/trigger_ab_tests.yml:1-47](), [.buildkite/pipeline_perf.py:102-154]()

## Build and Artifact Management

### Shared Build Artifacts

The `shared_build` function in `BKPipeline` implements build artifact sharing [[.buildkite/common.py:219-246]](). It generates build commands using `ab_revision_build` which invokes `./tools/devtool -y build --rev {revision} --release` [[.buildkite/common.py:214-217]]().

**Random String Generation**: The tarball name includes `random_str(k=8)` to create a unique identifier for the build artifacts within a specific Buildkite run [[.buildkite/common.py:209-211]]().

Sources: [.buildkite/common.py:219-246](), [.buildkite/common.py:356-359]()

### Binary Directory Override

The `--binary-dir` parameter allows running tests with pre-built binaries located on the local filesystem, bypassing the shared build download mechanism [[.buildkite/common.py:200-229]]().

Sources: [.buildkite/common.py:393-410](), [.buildkite/common.py:200-229]()

## Advanced Features

### Kernel Version Pinning

The performance pipeline supports pinning tests to specific kernel versions. The logic expands the matrix for all defined platforms [[.buildkite/pipeline_perf.py:171-172]](). The `group` helper handles template variable interpolation for `{instance}`, `{os}`, and `{kv}` [[.buildkite/common.py:90-95]]().

Sources: [.buildkite/common.py:87-98](), [.buildkite/pipeline_perf.py:171-172]()

### Retry Configuration

Pipeline retry behavior is configured through the `retry` parameter in `BKPipeline` [[.buildkite/common.py:262-268]](). For performance tests, heavy post-failure dumps are enabled via `FC_TEST_DUMP_ON_FAILURE` to triage flakes [[.buildkite/pipeline_perf.py:132]](). The PR pipeline sets a default timeout of 45 minutes [[.buildkite/pipeline_pr.py:28]]().

Sources: [.buildkite/common.py:262-268](), [.buildkite/pipeline_perf.py:123-133](), [.buildkite/pipeline_pr.py:28]()

---

# Page: Code Coverage and Quality Tools

# Code Coverage and Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deny.toml](deny.toml)
- [rustfmt.toml](rustfmt.toml)
- [src/firecracker/src/api_server_adapter.rs](src/firecracker/src/api_server_adapter.rs)
- [src/firecracker/src/main.rs](src/firecracker/src/main.rs)
- [src/firecracker/src/metrics.rs](src/firecracker/src/metrics.rs)
- [tests/framework/utils_repo.py](tests/framework/utils_repo.py)
- [tests/integration_tests/build/test_clippy.py](tests/integration_tests/build/test_clippy.py)
- [tests/integration_tests/build/test_coverage.py](tests/integration_tests/build/test_coverage.py)
- [tests/integration_tests/build/test_dependencies.py](tests/integration_tests/build/test_dependencies.py)
- [tests/integration_tests/build/test_unittests.py](tests/integration_tests/build/test_unittests.py)
- [tests/integration_tests/security/test_sec_audit.py](tests/integration_tests/security/test_sec_audit.py)
- [tests/integration_tests/style/test_gitlint.py](tests/integration_tests/style/test_gitlint.py)
- [tests/integration_tests/style/test_licenses.py](tests/integration_tests/style/test_licenses.py)
- [tests/integration_tests/style/test_markdown.py](tests/integration_tests/style/test_markdown.py)
- [tests/integration_tests/style/test_python.py](tests/integration_tests/style/test_python.py)
- [tests/integration_tests/style/test_repo.py](tests/integration_tests/style/test_repo.py)
- [tests/integration_tests/style/test_rust.py](tests/integration_tests/style/test_rust.py)
- [tests/integration_tests/style/test_swagger.py](tests/integration_tests/style/test_swagger.py)
- [tests/pyproject.toml](tests/pyproject.toml)

</details>



This document covers Firecracker's comprehensive code quality tooling, including code coverage measurement, static analysis for security validation, style checking, and build quality verification. These tools integrate into CI/CD pipelines to maintain high code quality standards and prevent regressions.

For information about the broader testing framework, see [7. Test Infrastructure](). For A/B testing and performance regression detection, see [7.4. A/B Testing and Regression Detection]().

## Overview of Quality Tools

Firecracker employs multiple automated quality assurance tools that run during development and in continuous integration:

| Tool Category | Purpose | Invocation |
|--------------|---------|------------|
| Code Coverage | Track test execution coverage | `test_coverage.py`, uploaded to Codecov |
| Static Analysis | Validate seccomp rules against syscalls | `test_seccomp_no_redundant_rules.py` |
| Style Checking | Enforce code formatting standards | `devtool checkstyle` |
| Build Verification | Cross-architecture compilation checks | `devtool checkbuild` |
| Format Tools | Auto-format code to standards | `devtool fmt` |
| Dependency Audit | Check for license compatibility and security | `test_dependency_licenses` using `cargo deny` |
| Security Audit | Check for vulnerable dependencies | `test_cargo_audit` using `cargo deny` |

Sources: [tests/integration_tests/style/test_licenses.py:129-152](), [tests/integration_tests/security/test_sec_audit.py:22-59](), [tests/integration_tests/build/test_dependencies.py:8-12]()

## Coverage Measurement System

Firecracker's code coverage system is implemented as a comprehensive test that measures code execution during the entire test suite run. The system uses LLVM's instrumentation-based coverage collection combined with the `grcov` tool for report generation.

### Coverage Workflow Architecture

Title: "Coverage Collection and Processing Flow"
```mermaid
graph TB
    subgraph "CoverageTestExecution [tests/integration_tests/build/test_coverage.py]"
        test_coverage["test_coverage()"]
        cargo_test["cargo test --all"]
        rustflags["RUSTFLAGS=-Cinstrument-coverage"]
        profile_file["LLVM_PROFILE_FILE=coverage-%p-%m.profraw"]
    end
    
    subgraph "PlatformDetection [host_tools/proc.py]"
        proc_model["PROC_MODEL = proc.proc_type()"]
        vendor_detect["VENDOR (Intel/AMD/ARM)"]
        arch_detect["ARCH (x86_64/aarch64)"]
        target_select["TARGET = {ARCH}-unknown-linux-gnu"]
    end
    
    subgraph "CoverageReportGeneration [grcov]"
        grcov_cmd["grcov command"]
        binary_path["--binary-path ./build/cargo_target/{TARGET}/debug/"]
        exclusions["--ignore patterns"]
        lcov_output["coverage.lcov output"]
    end
    
    subgraph "CoverageUpload [codecov]"
        codecov_check["CODECOV_TOKEN check"]
        buildkite_vars["BUILDKITE_PULL_REQUEST/BRANCH"]
        codecov_upload["codecov -Z -f coverage.lcov"]
    end
    
    test_coverage --> cargo_test
    cargo_test --> rustflags
    cargo_test --> profile_file
    
    test_coverage --> proc_model
    proc_model --> vendor_detect
    vendor_detect --> arch_detect
    arch_detect --> target_select
    
    cargo_test --> grcov_cmd
    target_select --> binary_path
    grcov_cmd --> exclusions
    grcov_cmd --> lcov_output
    
    lcov_output --> codecov_check
    codecov_check --> buildkite_vars
    buildkite_vars --> codecov_upload
```

The coverage system is orchestrated by the `test_coverage` function which coordinates platform detection, test execution with instrumentation, and report generation [tests/integration_tests/build/test_coverage.py:38-112]().

### Coverage Data Generation

Coverage data collection uses LLVM's instrumentation-based profiling system. The test runner configures specific environment variables to enable coverage collection during test execution.

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `RUSTFLAGS` | `-Cinstrument-coverage` | Enable LLVM coverage instrumentation |
| `LLVM_PROFILE_FILE` | `coverage-%p-%m.profraw` | Profile output file pattern |
| `--test-threads` | `1` | Single-threaded execution for consistent profiling |
| `--target` | `{ARCH}-unknown-linux-gnu` | GNU toolchain for profiling support |

The system specifically uses GNU toolchains rather than MUSL because profiling with `aarch64-unknown-linux-musl` is currently unsupported in the Rust toolchain [tests/integration_tests/build/test_coverage.py:31-34]().

Sources: [tests/integration_tests/build/test_coverage.py:31-52](), [tests/integration_tests/build/test_unittests.py:12-16]()

## Style and Static Analysis Tools

Firecracker enforces strict style and quality standards through several automated checks.

### Rust Style and Quality
*   **rustfmt**: Enforces consistent code formatting across the workspace [tests/integration_tests/style/test_rust.py:18-25](). Configuration is found in `rustfmt.toml`.
*   **clippy**: Performs static analysis to catch common mistakes and enforce idiomatic Rust. It is executed against both `gnu` and `musl` targets.
*   **cargo-sort**: Ensures that `Cargo.toml` dependencies are alphabetically ordered to prevent merge conflicts [tests/integration_tests/style/test_rust.py:9-16]().
*   **Unused Metrics**: A custom check (`test_rust_order`) uses `find_unused_metrics` to verify that every metric defined in `metrics.rs` files is actually incremented in the code [tests/integration_tests/style/test_rust.py:27-42]().
*   **Unused Dependencies**: Uses `cargo udeps` with the nightly toolchain to find unused crates in `Cargo.toml` [tests/integration_tests/build/test_dependencies.py:8-12]().

### Python Style and Quality
*   **black**: Enforces a consistent code style for the testing framework and tools using `tests/pyproject.toml` [tests/integration_tests/style/test_python.py:11-24]().
*   **isort**: Automatically sorts Python imports [tests/integration_tests/style/test_python.py:11-24]().
*   **pylint**: Performs deep static analysis on Python code using project-specific configurations in `tests/pyproject.toml` [tests/integration_tests/style/test_python.py:26-40]().

### Repository and Documentation Quality
*   **Markdown Formatting**: Validates `.md` files using `mdformat`.
*   **Git Commit Style**: Uses `gitlint` to enforce commit message standards [tests/integration_tests/style/test_gitlint.py:11-21]().
*   **Swagger/OpenAPI Validation**: Validates the Firecracker API specification against the OpenAPI standard.
*   **YAML/Changelog Validation**: Ensures all YAML files are valid and `CHANGELOG.md` follows the "Keep a Changelog" format.

### License and Security Compliance
Firecracker enforces license headers on all source files (`.rs`, `.py`, `.sh`, `.c`). The `test_for_valid_licenses` function validates headers against approved copyright holders including Amazon, Chromium, Alibaba, Intel, Rivos, and Oracle [tests/integration_tests/style/test_licenses.py:112-127]().

Dependency auditing is performed via:
*   **cargo deny**: Audits third-party dependencies for license compatibility and security bans [tests/integration_tests/style/test_licenses.py:129-152](). Configuration is managed in `deny.toml`, which explicitly allows licenses like `Apache-2.0`, `MIT`, and `BSD-3-Clause` [deny.toml:9-18]().
*   **cargo audit**: Checks for crates with known security vulnerabilities [tests/integration_tests/security/test_sec_audit.py:22-59](). It uses `cargo deny check advisories` under the hood [tests/integration_tests/security/test_sec_audit.py:57]().

Sources: [tests/integration_tests/style/test_rust.py:9-42](), [tests/integration_tests/style/test_python.py:11-40](), [tests/integration_tests/style/test_licenses.py:1-152](), [tests/integration_tests/security/test_sec_audit.py:22-59](), [deny.toml:1-22]()

## A/B Testing and Regression Detection

Firecracker uses A/B testing to detect security changes that lack a static "ground truth". This is particularly useful for `cargo audit` where external factors (newly published vulnerabilities) could block PRs.

Title: "Security A/B Testing Workflow"
```mermaid
graph LR
    subgraph "ABTestExecution [tests/framework/ab_test.py]"
        git_ab_test["git_ab_test_host_command_if_pr()"]
        rev_a["Revision A (Target Branch)"]
        rev_b["Revision B (PR Head)"]
    end

    subgraph "VulnerabilityAnalysis [tests/integration_tests/security/test_sec_audit.py]"
        audit_cmd["cargo deny check advisories"]
        v_set["set_of_vulnerabilities()"]
    end

    subgraph "RegressionDetection"
        compare["set_did_not_grow_comparator()"]
        alert["Fail if B > A"]
    end

    git_ab_test --> rev_a
    git_ab_test --> rev_b
    rev_a --> audit_cmd
    rev_b --> audit_cmd
    audit_cmd --> v_set
    v_set --> compare
    compare --> alert
```

The `git_ab_test_host_command_if_pr` utility facilitates this by executing a command on both the current PR branch and the target branch to compare results [tests/integration_tests/security/test_sec_audit.py:56-59](). For security audits, the `set_did_not_grow_comparator` ensures that a PR does not introduce new vulnerabilities compared to the base branch [tests/integration_tests/security/test_sec_audit.py:10-13]().

Title: "Quality Tool Entity Mapping"
```mermaid
classDiagram
    class "CargoDeny" {
        +check_licenses()
        +check_bans()
        +check_advisories()
        +deny_toml
    }
    class "CargoUdeps" {
        +check_unused_deps()
    }
    class "StyleTests" {
        +test_rust_style()
        +test_python_style()
        +test_for_valid_licenses()
        +test_unused_metrics()
    }
    class "CoverageTest" {
        +test_coverage()
        +grcov()
    }
    "StyleTests" ..> "CargoDeny" : "uses for license check"
    "StyleTests" ..> "CargoUdeps" : "uses for dependency check"
    "StyleTests" ..> "PeriodicMetrics" : "validates via test_unused_metrics"
```

Sources: [tests/integration_tests/security/test_sec_audit.py:22-59](), [tests/integration_tests/style/test_licenses.py:129-152](), [tests/integration_tests/style/test_rust.py:27-42](), [src/firecracker/src/metrics.rs:17-32]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [SPECIFICATION.md](SPECIFICATION.md)
- [docs/api_requests/actions.md](docs/api_requests/actions.md)
- [docs/api_requests/patch-network-interface.md](docs/api_requests/patch-network-interface.md)
- [docs/device-api.md](docs/device-api.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/logger.md](docs/logger.md)
- [docs/metrics.md](docs/metrics.md)
- [docs/mmds/mmds-design.md](docs/mmds/mmds-design.md)
- [docs/mmds/mmds-user-guide.md](docs/mmds/mmds-user-guide.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [src/firecracker/swagger/firecracker.yaml](src/firecracker/swagger/firecracker.yaml)

</details>



This document provides a complete reference for the Firecracker REST API. It covers the API architecture, all available endpoints, request/response formats, and operational semantics. For information about higher-level architecture concepts, see [Architecture](#3). For practical usage examples, see [Getting Started](#9.1).

## API Overview

Firecracker exposes a RESTful HTTP API over a Unix domain socket. The API is the sole control interface for configuring, starting, and managing microVMs [src/firecracker/swagger/firecracker.yaml:3-7](). All configuration operations are performed through synchronous HTTP requests, with the API server running in a dedicated thread separate from the VMM and vCPU threads.

### Design Principles

- **Unix Socket Only**: API communication occurs exclusively over Unix domain sockets for security and simplicity. No TCP/IP networking is exposed [src/firecracker/swagger/firecracker.yaml:7-20]().
- **Synchronous Operations**: All API requests are processed synchronously and return success/failure immediately [src/firecracker/swagger/firecracker.yaml:43-44]().
- **Pre-boot vs Runtime**: API endpoints are divided into pre-boot configuration (before machine startup) and runtime operations (after boot). For example, `/balloon` supports `PUT` only pre-boot but `PATCH` at runtime [src/firecracker/swagger/firecracker.yaml:80-110]().
- **Idempotent Where Possible**: Many operations, such as configuring network interfaces or drives, are idempotent before the VM starts.
- **Single VM per Process**: Each Firecracker process manages exactly one microVM through one API socket [SPECIFICATION.md:13-17]().

Sources: [src/firecracker/swagger/firecracker.yaml:1-25](), [SPECIFICATION.md:1-23](), [src/firecracker/swagger/firecracker.yaml:80-110]()

## API Architecture

For details, see [API Architecture](#8.1).

### Communication Model

The API server parses HTTP requests and converts them into internal commands. These commands are sent to the VMM thread for execution via a channel.

**VMM Action Handling Diagram**
```mermaid
graph TB
    Client["Client Process<br/>(curl, SDK)"]
    UnixSocket["Unix Domain Socket<br/>/tmp/firecracker.socket"]
    APIThread["HttpServer Thread"]
    
    subgraph "VMM Thread (EventManager)"
        VmmAction["VmmAction Enum<br/>(src/vmm/src/rpc_interface.rs)"]
        Preboot["PrebootApiController"]
        Runtime["RuntimeApiController"]
        VMM["Vmm Struct<br/>(src/vmm/src/lib.rs)"]
    end

    Client -->|"HTTP/1.1"| UnixSocket
    UnixSocket --> APIThread
    APIThread -->|"VmmAction (Channel)"| VmmAction
    VmmAction -->|"handle_request()"| Preboot
    VmmAction -->|"handle_request()"| Runtime
    Preboot --> VMM
    Runtime --> VMM
```

Sources: [src/firecracker/swagger/firecracker.yaml:3-17](), [SPECIFICATION.md:20-23](), [src/vmm/src/lib.rs:1-10]()

### Request/Response Format

All requests use JSON payloads with `Content-Type: application/json`. Responses return standard HTTP status codes [src/firecracker/swagger/firecracker.yaml:21-24]().

| Status Code | Meaning |
|------------|---------|
| 200 | Success with response body [src/firecracker/swagger/firecracker.yaml:32-35]() |
| 204 | Success with no response body [src/firecracker/swagger/firecracker.yaml:52-53]() |
| 400 | Bad Request - invalid parameters or state [src/firecracker/swagger/firecracker.yaml:54-57]() |
| 500 | Internal Server Error [src/firecracker/swagger/firecracker.yaml:58-61]() |

Sources: [src/firecracker/swagger/firecracker.yaml:1-61]()

### API State Machine

The Firecracker API enforces strict state transitions. Certain endpoints are only available before the VM starts, while others are runtime-only [docs/device-api.md:1-13]().

**API Endpoint Availability**
```mermaid
stateDiagram-v2
    [*] --> NotStarted: Process Start
    NotStarted --> Running: InstanceStart (PUT /actions)
    Running --> Paused: Pause (PATCH /vm)
    Paused --> Running: Resume (PATCH /vm)
    Running --> Exit: Guest Shutdown / Reset
    
    note left of NotStarted
        Allowed:
        /boot-source
        /machine-config
        /drives (PUT)
        /network-interfaces (PUT)
        /snapshot/load
    end note
    
    note right of Running
        Allowed:
        /mmds (PATCH)
        /balloon (PATCH)
        /drives (PATCH)
        /network-interfaces (PATCH)
        /vm (Pause)
    end note
```

Sources: [docs/device-api.md:15-35](), [src/firecracker/swagger/firecracker.yaml:80-110](), [docs/api_requests/actions.md:9-12]()

## MicroVM Lifecycle APIs

For details, see [MicroVM Lifecycle APIs](#8.2).

- **`/actions`**: Used for one-time triggers like `InstanceStart` (booting the VM), `FlushMetrics`, or `SendCtrlAltDel` (graceful reboot/shutdown on x86) [docs/api_requests/actions.md:9-34]().
- **`/vm`**: Manages the runtime state of the microVM, specifically allowing `Pause` and `Resume` operations to halt or restart vCPU execution [docs/device-api.md:31]().

Sources: [docs/api_requests/actions.md:1-63](), [src/firecracker/swagger/firecracker.yaml:41-62]()

## Configuration APIs

For details, see [Configuration APIs](#8.3).

- **`/boot-source`**: Defines the kernel image path (supporting ELF, `bzImage` on x86_64, and PVH), optional initrd, and the kernel command line (`boot_args`) [docs/device-api.md:45-47](), [CHANGELOG.md:29-32]().
- **`/machine-config`**: Configures the number of vCPUs, memory size (MiB), SMT status, and `huge_pages` (None/2M/Transparent) [docs/device-api.md:24](), [CHANGELOG.md:20-24]().
- **`/cpu-config`**: Allows applying modifiers to CPUID, MSRs, or registers to customize guest-visible CPU features [docs/device-api.md:48-50]().

Sources: [docs/device-api.md:45-51](), [src/firecracker/swagger/firecracker.yaml:26-40](), [CHANGELOG.md:20-32]()

## Device Configuration APIs

For details, see [Device Configuration APIs](#8.4).

- **`/drives/{id}`**: Configures VirtIO-Block or vhost-user-block devices. Supports live updates via `PATCH` for rate limiting and host path changes. Now supports `VIRTIO_BLK_F_BLK_SIZE` and `VIRTIO_BLK_F_TOPOLOGY` [docs/device-api.md:56-62](), [CHANGELOG.md:55-58]().
- **`/network-interfaces/{id}`**: Configures VirtIO-Net devices, including host TAP interface and rate limiters. Supports `PATCH` for rate limit updates [docs/api_requests/patch-network-interface.md:1-32]().
- **`/vsock`**: Configures the VirtIO-Vsock device. Includes host-to-guest throughput optimizations and RX fixes for pause/resume cycles [docs/device-api.md:32](), [CHANGELOG.md:74-81](), [CHANGELOG.md:94-106]().
- **`/balloon`**: Configures dynamic memory reclamation and statistics via VirtIO-Balloon [src/firecracker/swagger/firecracker.yaml:63-130]().
- **`/pmem`**: Configures VirtIO-Pmem devices for persistent memory [docs/device-api.md:34]().
- **`/entropy`**: Configures VirtIO-RNG device [docs/device-api.md:33]().
- **`/serial`**: Configures the 8250 serial device with optional rate limiting [docs/device-api.md:35]().
- **PCI Support**: Enabled via `--enable-pci` flag, allowing VirtIO devices to use PCI transport for higher throughput [docs/getting-started.md:210-216]().

Sources: [docs/device-api.md:17-35](), [src/firecracker/swagger/firecracker.yaml:63-130](), [docs/api_requests/patch-network-interface.md:1-56](), [CHANGELOG.md:55-106]()

## Snapshot APIs

For details, see [Snapshot APIs](#8.5).

- **`/snapshot/create`**: Creates a snapshot of a `Paused` microVM. Includes an optional `sync_snapshot_files` field to control `fsync` behavior for faster creation [docs/device-api.md:52-55](), [CHANGELOG.md:37-45]().
- **`/snapshot/load`**: Loads a microVM from a snapshot. Now includes a `huge_pages` field to select host page configuration during restoration [docs/device-api.md:65-68](), [CHANGELOG.md:33-36]().

Sources: [docs/device-api.md:29-30](), [docs/device-api.md:52-68](), [CHANGELOG.md:33-45]()

## MMDS (Metadata Service)

For details, see [MMDS (Metadata Service)](#8.6).

The MicroVM Metadata Service (MMDS) provides a local JSON data store accessible to the guest. It consists of a backend (API), a `Mmds` data store, and the *Dumbo* network stack [docs/mmds/mmds-design.md:1-7]().
- **`/mmds`**: Interface to `GET`, `PUT`, or `PATCH` the JSON content in the store [src/vmm/src/mmds/data_store.rs:138-165]().
- **`/mmds/config`**: Configures the MMDS version (`V1` or `V2`), IPv4 address, and which network interfaces can access the service [docs/mmds/mmds-user-guide.md:42-73]().

Sources: [docs/mmds/mmds-design.md:1-51](), [src/vmm/src/mmds/data_store.rs:12-21](), [docs/mmds/mmds-user-guide.md:7-105]()

## Metrics and Logging APIs

For details, see [Metrics and Logging APIs](#8.7).

- **`/logger`**: Configures the destination (named pipe or file) and level for Firecracker's internal logs [docs/device-api.md:23]().
- **`/metrics`**: Configures the destination for periodic JSON metrics. Supports new optional fields: `emit_id` (instance ID emission) and `properties` (operator-defined key-value pairs) [docs/metrics.md:3-6](), [CHANGELOG.md:15-19]().
- **Flush Metrics**: Triggered via `PUT /actions` with `FlushMetrics` action type [docs/api_requests/actions.md:22-32]().

Sources: [docs/metrics.md:1-88](), [SPECIFICATION.md:57-60](), [docs/api_requests/actions.md:22-32](), [CHANGELOG.md:15-19]()

---

# Page: API Architecture

# API Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPECIFICATION.md](SPECIFICATION.md)
- [docs/api_requests/actions.md](docs/api_requests/actions.md)
- [docs/api_requests/patch-network-interface.md](docs/api_requests/patch-network-interface.md)
- [docs/device-api.md](docs/device-api.md)
- [docs/logger.md](docs/logger.md)
- [docs/metrics.md](docs/metrics.md)
- [docs/mmds/mmds-design.md](docs/mmds/mmds-design.md)
- [docs/mmds/mmds-user-guide.md](docs/mmds/mmds-user-guide.md)
- [src/firecracker/src/api_server/mod.rs](src/firecracker/src/api_server/mod.rs)
- [src/firecracker/src/lib.rs](src/firecracker/src/lib.rs)
- [src/firecracker/swagger/firecracker.yaml](src/firecracker/swagger/firecracker.yaml)

</details>



## Purpose and Scope

This document describes the architecture of Firecracker's REST API, including its design principles, request handling mechanisms, threading model, and state management. The API provides the control plane interface for configuring and managing microVMs through HTTP requests over a Unix socket.

## Design Principles

Firecracker's API architecture is built around several core principles:

1.  **Unix Socket Interface**: The API is accessible through HTTP calls on a Unix Domain Socket [src/firecracker/swagger/firecracker.yaml:7-7](). This provides isolation and eliminates network attack surface.
2.  **Synchronous Processing**: API actions are created and executed synchronously [src/firecracker/swagger/firecracker.yaml:43-44](). The API thread sends a request to the VMM and blocks until a response is received via a channel [src/firecracker/src/api_server/mod.rs:171-175]().
3.  **State-Based Access Control**: Operations are restricted based on the microVM lifecycle state. For example, balloon devices can be created before startup but only updated after [src/firecracker/swagger/firecracker.yaml:83-84]().
4.  **Thread Isolation**: The API thread is isolated from the VMM and vCPU threads. It handles HTTP framing and JSON parsing before communicating with the VMM thread via Rust channels [src/firecracker/src/api_server/mod.rs:30-38]().
5.  **Metrics Integration**: Every API request type is tracked via the metrics system [src/firecracker/src/api_server/mod.rs:152-169](). Firecracker includes per-callsite rate limiting for log messages to prevent the API or VMM from flooding logs [SPECIFICATION.md:57-60]().

Sources: [src/firecracker/swagger/firecracker.yaml:1-15](), [src/firecracker/src/api_server/mod.rs:1-26](), [src/firecracker/src/api_server/mod.rs:171-185](), [SPECIFICATION.md:20-23](), [SPECIFICATION.md:57-60]()

## Request/Response Flow

The following diagram illustrates how API requests flow from the HTTP client through to VMM operations:

Title: API Request Flow and Code Entities
```mermaid
graph TB
    subgraph "ExternalSpace" ["External Space"]
        Client["HTTP Client"]
        UnixSocket["Unix Socket<br/>(AF_UNIX)"]
    end

    subgraph "ApiThreadSpace" ["API Thread Space"]
        HttpServer["HttpServer<br/>micro_http::HttpServer"]
        ApiServer["ApiServer::run()<br/>src/firecracker/src/api_server/mod.rs"]
        ToVmm["api_request_sender (mpsc::Sender)"]
        FromVmm["vmm_response_receiver (mpsc::Receiver)"]
    end
    
    subgraph "VmmThreadSpace" ["VMM Thread Space"]
        VmmAction["VmmAction (Enum)<br/>vmm::rpc_interface::VmmAction"]
        VmmObj["Vmm Struct<br/>vmm::Vmm"]
        ToVmmFd["to_vmm_fd (EventFd)"]
    end

    Client -->|"HTTP PUT /actions"| UnixSocket
    UnixSocket --> HttpServer
    HttpServer --> ApiServer
    ApiServer -->|"handle_request()"| ApiServer
    ApiServer -->|"send(VmmAction)"| ToVmm
    ToVmm -.->|"to_vmm_fd.write(1)"| ToVmmFd
    ToVmmFd -.->|"EventManager Loop"| VmmObj
    VmmObj -->|"ApiResponse"| FromVmm
    FromVmm --> ApiServer
    ApiServer --> Client
```

Sources: [src/firecracker/src/api_server/mod.rs:30-38](), [src/firecracker/src/api_server/mod.rs:92-119](), [src/firecracker/src/api_server/mod.rs:171-185](), [src/firecracker/swagger/firecracker.yaml:7-7]()

### Key Components

| Component | Type | Responsibility |
|-----------|------|----------------|
| `HttpServer` | `struct` | Low-level HTTP server from `micro-http` that handles Unix socket connections and epoll [src/firecracker/src/api_server/mod.rs:66-72](). |
| `ApiServer` | `struct` | Manages the API thread loop, request parsing, and communication with the VMM thread [src/firecracker/src/api_server/mod.rs:30-38](). |
| `ParsedRequest` | `struct` | Intermediate representation of a validated and parsed API request [src/firecracker/src/api_server/mod.rs:127-139](). |
| `VmmAction` | `enum` | Defines all possible operations the API can request from the VMM core [src/firecracker/src/api_server/mod.rs:23-23](). |
| `to_vmm_fd` | `EventFd` | Used to notify the VMM thread's `EventManager` that a new request is pending in the channel [src/firecracker/src/api_server/mod.rs:174-174](). |

Sources: [src/firecracker/src/api_server/mod.rs:30-38](), [src/firecracker/src/api_server/mod.rs:122-145](), [src/firecracker/src/api_server/mod.rs:171-185]()

## API Parsing and Validation

Firecracker uses a Swagger-defined interface [src/firecracker/swagger/firecracker.yaml:1-8](). Requests are parsed into a `VmmAction` enum which represents the intent of the API call.

Title: API Routing and Action Mapping
```mermaid
graph LR
    subgraph "HttpEndpoints" ["HTTP Endpoints"]
        R_Boot["PUT /boot-source"]
        R_Drive["PUT /drives/{id}"]
        R_Action["PUT /actions"]
        R_Snap["PUT /snapshot/create"]
        R_Mmds["PUT /mmds"]
    end

    subgraph "VmmActionEnum" ["VmmAction Enum"]
        V_Boot["SetBootSource"]
        V_Drive["InsertBlockDevice"]
        V_Start["InstanceStart"]
        V_Snap["CreateSnapshot"]
        V_Mmds["PutMmds"]
    end

    R_Boot --> V_Boot
    R_Drive --> V_Drive
    R_Action -->|"action_type"| V_Start
    R_Snap --> V_Snap
    R_Mmds --> V_Mmds
```

Sources: [src/firecracker/swagger/firecracker.yaml:41-51](), [src/firecracker/swagger/firecracker.yaml:236-245](), [docs/device-api.md:17-35]()

## Synchronous Request Handling

While Firecracker is internally event-driven, the API presents a synchronous interface. When a request is received:
1. The `ApiServer` thread parses the `micro_http::Request` [src/firecracker/src/api_server/mod.rs:127-127]().
2. It sends a `VmmAction` to the VMM thread via `api_request_sender` [src/firecracker/src/api_server/mod.rs:171-173]().
3. It signals the VMM thread by writing to `to_vmm_fd` [src/firecracker/src/api_server/mod.rs:174-174]().
4. The API thread blocks on `vmm_response_receiver.recv()` until the VMM completes the task [src/firecracker/src/api_server/mod.rs:175-175]().
5. The result is converted back to a `micro_http::Response` and sent to the client [src/firecracker/src/api_server/mod.rs:176-176]().

Sources: [src/firecracker/src/api_server/mod.rs:92-119](), [src/firecracker/src/api_server/mod.rs:171-185]()

## Metadata Service (MMDS) Integration

The MMDS is a special component accessible both via the API (host-side) and a minimalist network stack (guest-side) [docs/mmds/mmds-design.md:3-7]().
- **Host Access**: Users use `PUT` or `PATCH` on `/mmds` to modify the data store [docs/mmds/mmds-design.md:11-14]().
- **Data Integrity**: The MMDS data store enforces a size limit (default 51200 bytes) to prevent resource exhaustion [docs/mmds/mmds-design.md:46-48]().
- **Guest Access**: Guest applications access MMDS via a configured IPv4 address (default `169.254.169.254`) [docs/mmds/mmds-user-guide.md:61-62](). The *Dumbo* network stack handles these requests [docs/mmds/mmds-design.md:69-70]().

Sources: [docs/mmds/mmds-design.md:1-52](), [docs/mmds/mmds-design.md:69-90](), [docs/mmds/mmds-user-guide.md:58-62]()

## Error Responses

Firecracker returns standardized JSON error responses defined in the Swagger specification [src/firecracker/swagger/firecracker.yaml:36-39](). 
- **400 Bad Request**: Used for validation failures, bad input, or invalid state transitions (e.g., configuring boot source after VM start) [src/firecracker/swagger/firecracker.yaml:54-57]().
- **Internal Server Error**: The default response when the VMM or API server encounters an unhandled failure [src/firecracker/swagger/firecracker.yaml:58-61]().

Sources: [src/firecracker/swagger/firecracker.yaml:31-39](), [src/firecracker/swagger/firecracker.yaml:54-61](), [docs/device-api.md:10-13]()

---

# Page: MicroVM Lifecycle APIs

# MicroVM Lifecycle APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPECIFICATION.md](SPECIFICATION.md)
- [docs/api_requests/actions.md](docs/api_requests/actions.md)
- [docs/api_requests/patch-network-interface.md](docs/api_requests/patch-network-interface.md)
- [docs/device-api.md](docs/device-api.md)
- [docs/logger.md](docs/logger.md)
- [docs/metrics.md](docs/metrics.md)
- [docs/mmds/mmds-design.md](docs/mmds/mmds-design.md)
- [docs/mmds/mmds-user-guide.md](docs/mmds/mmds-user-guide.md)
- [src/firecracker/swagger/firecracker.yaml](src/firecracker/swagger/firecracker.yaml)
- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



This page documents the REST API endpoints and operations that control the lifecycle of a Firecracker microVM: starting, pausing, resuming, and gracefully stopping the guest. These APIs manage state transitions after the microVM has been configured.

For pre-boot configuration of the microVM (boot source, machine config, devices), see [Configuration APIs](#8.3) and [Device Configuration APIs](#8.4). For creating and restoring snapshots, see [Snapshot APIs](#8.5).

## Overview

Firecracker exposes lifecycle control through primary API resources that map to the internal `VmmAction` enum [src/vmm/src/rpc_interface.rs:53-145]().

- **`/actions`**: Executes synchronous actions like starting the microVM or sending keyboard events [src/vmm/src/rpc_interface.rs:131-135]().
- **`/vm`**: Controls runtime state transitions such as pausing or resuming the microVM [src/vmm/src/rpc_interface.rs:102-108]().
- **`/`**: Returns general information about the instance, including its current state via the `InstanceInfo` struct [src/vmm/src/vmm_config/instance_info.rs:49]().

The Firecracker process enforces strict state transition rules. These are handled by the `RuntimeApiController` and `PrebootApiController` which process `VmmAction` variants [src/vmm/src/rpc_interface.rs:53-145]().

Sources: [src/vmm/src/rpc_interface.rs:50-145](), [src/vmm/src/vmm_config/instance_info.rs:49]()

## MicroVM Lifecycle State Machine

The microVM state is tracked using the `VmState` enum [src/vmm/src/vmm_config/instance_info.rs:43-49]().

Title: MicroVM State Transitions
```mermaid
stateDiagram-v2
    [*] --> Uninitialized: "Firecracker Process Start"
    
    Uninitialized --> Starting: "PUT /actions {action_type: InstanceStart}"
    Uninitialized --> Paused: "PUT /snapshot/load"
    
    Starting --> Running: "Vmm::resume_vm()"
    Running --> Paused: "PATCH /vm {state: Paused}"
    Paused --> Running: "PATCH /vm {state: Resumed}"
    
    Running --> [*]: "Guest Shutdown / Exit"
    Paused --> [*]: "Process Termination"
    
    note right of Uninitialized
        Code: "VmState::Uninitialized"
        - Resources being configured
        - vCPUs not yet spawned
    end note
    
    note right of Running
        Code: "VmState::Running"
        - vCPU threads executing
        - EventManager processing I/O
    end note
    
    note right of Paused
        Code: "VmState::Paused"
        - vCPUs halted via signals
        - Required for snapshot creation
    end note
```

**State Transition Rules:**

| Current State | Allowed Operations | Forbidden Operations |
|--------------|-------------------|---------------------|
| `Uninitialized` | Configuration (PUT), `StartMicroVm`, `LoadSnapshot` | `Pause`, `Resume`, `CreateSnapshot` |
| `Running` | `Pause`, `SendCtrlAltDel` | `StartMicroVm`, `LoadSnapshot`, `CreateSnapshot` |
| `Paused` | `Resume`, `CreateSnapshot` | `StartMicroVm`, `LoadSnapshot` |

Sources: [src/vmm/src/vmm_config/instance_info.rs:43-49](), [src/vmm/src/rpc_interface.rs:53-145](), [src/vmm/tests/integration_tests.rs:175-194]()

## Starting the MicroVM

### InstanceStart Action

The `StartMicroVm` action transitions the microVM from `Uninitialized` to `Running`. This triggers the building of the VMM and the activation of vCPUs [src/vmm/src/rpc_interface.rs:131-131]().

**Implementation Detail:**
The entry point for this operation is `build_microvm_for_boot` [src/vmm/src/builder.rs:143-148](). It allocates guest memory [src/vmm/src/builder.rs:158-160](), initializes KVM [src/vmm/src/builder.rs:175-178](), and constructs the `Vmm` struct. The vCPUs start in a paused state and are explicitly resumed to begin execution [src/vmm/src/builder.rs:140-142]().

Sources: [src/vmm/src/rpc_interface.rs:131-131](), [src/vmm/src/builder.rs:141-180]()

## Pausing and Resuming the MicroVM

### Pausing

Pausing halts all vCPU execution. This is a prerequisite for operations like creating a consistent snapshot [src/vmm/src/rpc_interface.rs:102-102]().

**Implementation:**
The `Vmm::pause_vm` method iterates through all vCPUs and sends a `VcpuEvent::Pause` signal [src/vmm/src/lib.rs:773-785](). Each vCPU thread handles this signal by entering a wait loop [src/vmm/src/vstate/vcpu.rs:364-370]().

### Resuming

Resuming restarts vCPU execution from the `Paused` state [src/vmm/src/rpc_interface.rs:108-108]().

**Implementation:**
The `Vmm::resume_vm` method sends a `VcpuEvent::Resume` signal to all vCPU handles [src/vmm/src/lib.rs:787-802](). This breaks the wait loop in the vCPU threads, allowing them to re-enter the KVM run loop.

Sources: [src/vmm/src/lib.rs:773-802](), [src/vmm/src/rpc_interface.rs:102-108]()

## Graceful Shutdown

### SendCtrlAltDel Action (x86_64 only)

Firecracker supports injecting a `Ctrl+Alt+Del` sequence into the guest via the i8042 keyboard controller emulation [src/vmm/src/rpc_interface.rs:134-135]().

**Implementation:**
This action calls `Vmm::send_ctrl_alt_del` [src/vmm/src/lib.rs:818-823](). It uses the `DeviceManager` to locate the i8042 device and triggers the keyboard sequence. This is only supported on x86_64 architectures [src/vmm/src/rpc_interface.rs:134-135]().

Sources: [src/vmm/src/lib.rs:818-823](), [src/vmm/src/rpc_interface.rs:131-135]()

## Lifecycle API Entity Map

This diagram maps the API requests to the core VMM structures and functions that process them.

Title: Lifecycle API to Code Entity Mapping
```mermaid
flowchart LR
    subgraph "REST API"
        PUT_A["PUT /actions"]
        PATCH_V["PATCH /vm"]
    end

    subgraph "firecracker::api_server"
        RA["parse_put_actions()"]
        RV["parse_patch_vm()"]
    end

    subgraph "vmm::rpc_interface"
        VA["VmmAction Enum"]
        RAC["RuntimeApiController"]
        PAC["PrebootApiController"]
    end

    subgraph "vmm::core"
        VMM_S["struct Vmm"]
        BUILD["builder::build_microvm_for_boot()"]
    end

    PUT_A --> RA
    PATCH_V --> RV
    RA --> VA
    RV --> VA
    VA --> RAC
    VA --> PAC
    PAC --> BUILD
    RAC --> VMM_S
    BUILD --> VMM_S
```

Sources: [src/vmm/src/rpc_interface.rs:53-145](), [src/vmm/src/builder.rs:143-148]()

## State Querying

### Describe Instance

Returns the current runtime status and version of the Firecracker microVM [src/vmm/src/rpc_interface.rs:79-79]().

**Implementation:**
The `VmmAction::GetVmInstanceInfo` returns the `InstanceInfo` struct [src/vmm/src/vmm_config/instance_info.rs:49](). This contains the `id`, `state`, `vmm_version`, and `app_name` [src/vmm/src/vmm_config/instance_info.rs:49]().

Sources: [src/vmm/src/rpc_interface.rs:78-81](), [src/vmm/src/vmm_config/instance_info.rs:49]()

## Lifecycle Data Flow: Snapshot Creation

Creating a snapshot requires the VM to be in a `Paused` state to ensure data consistency [src/vmm/src/persist.rs:174-177]().

Title: Snapshot Creation Data Flow
```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant RAC as "RuntimeApiController"
    participant VMM as "Vmm Struct"
    participant Persist as "persist.rs"

    Client->>RAC: VmmAction::Pause
    RAC->>VMM: pause_vm()
    VMM-->>RAC: OK (vCPUs Paused)
    Client->>RAC: VmmAction::CreateSnapshot(params)
    RAC->>Persist: create_snapshot(vmm, vm_info, params)
    Persist->>VMM: save_state()
    VMM-->>Persist: MicrovmState
    Persist->>Persist: snapshot_state_to_file()
    Persist-->>RAC: Success
    RAC-->>Client: 204 No Content
```

Sources: [src/vmm/src/persist.rs:169-183](), [src/vmm/src/lib.rs:773-785](), [src/vmm/src/rpc_interface.rs:65-67]()

---

# Page: Configuration APIs

# Configuration APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPECIFICATION.md](SPECIFICATION.md)
- [docs/api_requests/actions.md](docs/api_requests/actions.md)
- [docs/api_requests/patch-network-interface.md](docs/api_requests/patch-network-interface.md)
- [docs/device-api.md](docs/device-api.md)
- [docs/hugepages.md](docs/hugepages.md)
- [docs/logger.md](docs/logger.md)
- [docs/metrics.md](docs/metrics.md)
- [docs/mmds/mmds-design.md](docs/mmds/mmds-design.md)
- [docs/mmds/mmds-user-guide.md](docs/mmds/mmds-user-guide.md)
- [src/firecracker/swagger/firecracker.yaml](src/firecracker/swagger/firecracker.yaml)
- [src/vmm/src/vmm_config/boot_source.rs](src/vmm/src/vmm_config/boot_source.rs)
- [src/vmm/src/vmm_config/machine_config.rs](src/vmm/src/vmm_config/machine_config.rs)
- [tests/framework/utils_uffd.py](tests/framework/utils_uffd.py)
- [tests/integration_tests/functional/test_uffd.py](tests/integration_tests/functional/test_uffd.py)
- [tests/integration_tests/performance/test_huge_pages.py](tests/integration_tests/performance/test_huge_pages.py)

</details>



## Purpose and Scope

This page documents the foundational configuration APIs that define the microVM's boot parameters and resource allocation before it starts. These APIs cover:

- **Boot Source** (`/boot-source`) - kernel image (vmlinux, bzImage, PVH), initrd, and boot arguments.
- **Machine Configuration** (`/machine-config`) - vCPU count, memory size, SMT, and huge page settings (None, 2M, Transparent).
- **CPU Configuration** (`/cpu-config`) - custom CPU templates and feature modifiers.

These are pre-boot configuration endpoints that must be called before starting the microVM via the `InstanceStart` action.

**Sources:** [src/vmm/src/vmm_config/boot_source.rs:26-34](), [src/vmm/src/vmm_config/machine_config.rs:108-135]()

---

## Configuration API Overview

```mermaid
graph TB
    subgraph "Pre-Boot Configuration Phase"
        [NotStarted] -- "PUT /boot-source" --> [BootSourceConfig]
        [NotStarted] -- "PUT /machine-config" --> [MachineConfig]
        [NotStarted] -- "PUT /cpu-config" --> [CustomCpuTemplate]
        
        [BootSourceConfig] -.-> [VmmResources]
        [MachineConfig] -.-> [VmmResources]
        [CustomCpuTemplate] -.-> [VmmResources]
    end
    
    subgraph "State Validation"
        [VmmResources] -- "VmmAction::InstanceStart" --> [Running]
        [Running] -- "Config PUT" --> [Error_400]
    end
```

**Diagram: Configuration API Lifecycle and Constraints**

The configuration APIs enforce strict state-based access control. Most parameters cannot be modified once the microVM has started.

| Endpoint | Method | Pre-Boot | Post-Boot | Implementation Struct |
|----------|--------|----------|-----------|-----------------------|
| `/boot-source` | PUT | ✓ Required | ✗ Error | `BootSourceConfig` [src/vmm/src/vmm_config/boot_source.rs:24-34]() |
| `/machine-config` | PUT/PATCH | ✓ Allowed | ✗ Error | `MachineConfig` [src/vmm/src/vmm_config/machine_config.rs:108-135]() |
| `/cpu-config` | PUT | ✓ Allowed | ✗ Error | `CustomCpuTemplate` [src/vmm/src/vmm_config/machine_config.rs:7-7]() |

**Sources:** [src/vmm/src/vmm_config/machine_config.rs:108-135](), [src/vmm/src/vmm_config/boot_source.rs:24-34](), [src/firecracker/swagger/firecracker.yaml:80-129]()

---

## Boot Source API

### Endpoint: `PUT /boot-source`

The boot source defines the kernel image to boot and optional boot parameters. This is a **required** configuration before starting the microVM.

#### Supported Boot Modes
Firecracker supports three primary boot formats:
1. **vmlinux**: Uncompressed ELF kernel image.
2. **bzImage**: Compressed kernel image (supported on x86_64).
3. **PVH**: Direct boot mode for kernels supporting the PVH entry point.

#### Implementation Details

The `BootSourceConfig` struct [src/vmm/src/vmm_config/boot_source.rs:24-34]() stores the user input. Firecracker uses `BootConfig::new()` [src/vmm/src/vmm_config/boot_source.rs:92-117]() to validate the paths and command line length. If `boot_args` is omitted, `DEFAULT_KERNEL_CMDLINE` [src/vmm/src/vmm_config/boot_source.rs:19-20]() is applied.

```mermaid
sequenceDiagram
    participant Client
    participant API as "ApiServer"
    participant VMM as "VmmAction"
    participant BC as "BootConfig"
    
    Client->>API: PUT /boot-source
    API->>VMM: ConfigureBootSource(BootSourceConfig)
    VMM->>BC: new(BootSourceConfig)
    alt Valid Paths
        BC-->>VMM: BootConfig { kernel_file, cmdline, ... }
        VMM-->>API: Success
        API-->>Client: 204 No Content
    else Invalid Path
        BC-->>VMM: BootSourceConfigError::InvalidKernelPath
        VMM-->>API: Error
        API-->>Client: 400 Bad Request
    end
```

**Diagram: Boot Source Validation Flow**

**Sources:** [src/vmm/src/vmm_config/boot_source.rs:19-117](), [src/firecracker/swagger/firecracker.yaml:412-452]()

---

## Machine Configuration API

### Endpoint: `PUT /machine-config` and `PATCH /machine-config`

The machine configuration defines fundamental VM resources. Firecracker limits the maximum vCPUs to 32 via `MAX_SUPPORTED_VCPUS` [src/vmm/src/vmm_config/machine_config.rs:13]().

#### Huge Page Support

Firecracker supports three modes for backing guest memory via `HugePageConfig` [src/vmm/src/vmm_config/machine_config.rs:35-45]():
- **None**: Standard 4K pages [src/vmm/src/vmm_config/machine_config.rs:38-39]().
- **2M**: Back guest memory by 2MB hugetlbfs pages using `MAP_HUGETLB` [src/vmm/src/vmm_config/machine_config.rs:42-44]().
- **Transparent**: Use `madvise(MADV_HUGEPAGE)` for Transparent Huge Pages (THP) [src/vmm/src/vmm_config/machine_config.rs:40-41]().

#### Fields

| Field | Type | Required (PUT) | Default | Description |
|-------|------|----------------|---------|-------------|
| `vcpu_count` | u8 | Yes | 1 | Number of vCPUs (1-32) [src/vmm/src/vmm_config/machine_config.rs:110]() |
| `mem_size_mib` | usize | Yes | 128 | Memory size in MiB [src/vmm/src/vmm_config/machine_config.rs:112]() |
| `smt` | bool | No | `false` | Simultaneous multithreading [src/vmm/src/vmm_config/machine_config.rs:115]() |
| `huge_pages` | enum | No | `"None"` | `None`, `2M`, or `Transparent` [src/vmm/src/vmm_config/machine_config.rs:130]() |
| `track_dirty_pages` | bool | No | `false` | Enable dirty page tracking for snapshots [src/vmm/src/vmm_config/machine_config.rs:127]() |

#### Validation Rules

- **Memory Alignment**: For `2M` and `Transparent` configs, the memory size must be a multiple of 2MiB to ensure kernel optimizations and page alignment [src/vmm/src/vmm_config/machine_config.rs:50-62]().
- **SMT on aarch64**: Enabling SMT on ARM architecture is not supported and returns `MachineConfigError::SmtNotSupported` [src/vmm/src/vmm_config/machine_config.rs:27-29]().
- **vCPU Count**: Must be > 0 and <= 32. If SMT is enabled, the count must be 1 or an even number [src/vmm/src/vmm_config/machine_config.rs:23-24]().

**Sources:** [src/vmm/src/vmm_config/machine_config.rs:13-135](), [tests/integration_tests/performance/test_huge_pages.py:61-74]()

---

## CPU Configuration API

### Endpoint: `PUT /cpu-config`

The CPU configuration API allows applying `CustomCpuTemplate` modifiers for CPUID, MSRs, and ARM registers.

```mermaid
graph LR
    subgraph "CPU Configuration Space"
        MC["MachineConfig.cpu_template"]
        CC["PUT /cpu-config"]
        VMMR["VmmResources"]
    end
    
    MC -- "Static Templates (deprecated)" --> VMMR
    CC -- "CustomCpuTemplate (JSON)" --> VMMR
    VMMR -- "apply_template()" --> KVM["KVM_SET_CPUID2 / KVM_SET_MSRS"]
```

**Diagram: CPU Configuration Entity Space**

Static CPU templates (e.g., C3, T2, V1N1) are handled within `MachineConfig` via the `cpu_template` field [src/vmm/src/vmm_config/machine_config.rs:124](). However, fine-grained control is provided via the dedicated `/cpu-config` endpoint which accepts a `CustomCpuTemplate` [src/firecracker/swagger/firecracker.yaml:454-486]().

**Sources:** [src/vmm/src/vmm_config/machine_config.rs:108-124](), [src/firecracker/swagger/firecracker.yaml:454-486]()

---

## Snapshot Configuration Interaction

When resuming from a snapshot, configuration is partially handled via `/snapshot/load`.

### Userfaultfd (UFFD) Backend

If the snapshot is loaded with a `Uffd` memory backend, Firecracker connects to a Unix Domain Socket provided in `backend_path` [tests/integration_tests/functional/test_uffd.py:43-56](). An external process (`UffdHandler`) must be listening on this socket to serve page faults [tests/framework/utils_uffd.py:17-31]().

```mermaid
sequenceDiagram
    participant API as "api.snapshot_load"
    participant VMM as "Vmm"
    participant UFFD as "UffdHandler"
    
    API->>VMM: PUT(mem_backend: Uffd, path)
    VMM->>UFFD: Connect to UDS Socket
    alt Connection Success
        UFFD-->>VMM: Ready
        VMM-->>API: 204 No Content
    else Connection Refused
        VMM-->>API: Error (os error 111)
    end
```

**Diagram: UFFD Backend Connection Flow**

**Sources:** [tests/integration_tests/functional/test_uffd.py:39-85](), [tests/framework/utils_uffd.py:17-58]()

---

# Page: Device Configuration APIs

# Device Configuration APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPECIFICATION.md](SPECIFICATION.md)
- [docs/api_requests/actions.md](docs/api_requests/actions.md)
- [docs/api_requests/patch-network-interface.md](docs/api_requests/patch-network-interface.md)
- [docs/device-api.md](docs/device-api.md)
- [docs/logger.md](docs/logger.md)
- [docs/memory-hotplug.md](docs/memory-hotplug.md)
- [docs/metrics.md](docs/metrics.md)
- [docs/mmds/mmds-design.md](docs/mmds/mmds-design.md)
- [docs/mmds/mmds-user-guide.md](docs/mmds/mmds-user-guide.md)
- [src/firecracker/src/api_server/request/hotplug/memory.rs](src/firecracker/src/api_server/request/hotplug/memory.rs)
- [src/firecracker/swagger/firecracker.yaml](src/firecracker/swagger/firecracker.yaml)
- [src/vmm/src/devices/virtio/mem/metrics.rs](src/vmm/src/devices/virtio/mem/metrics.rs)
- [src/vmm/src/devices/virtio/mem/mod.rs](src/vmm/src/devices/virtio/mem/mod.rs)
- [src/vmm/src/devices/virtio/mem/request.rs](src/vmm/src/devices/virtio/mem/request.rs)
- [src/vmm/src/utils/mod.rs](src/vmm/src/utils/mod.rs)
- [src/vmm/src/vmm_config/memory_hotplug.rs](src/vmm/src/vmm_config/memory_hotplug.rs)
- [src/vmm/src/vmm_config/mod.rs](src/vmm/src/vmm_config/mod.rs)
- [src/vmm/src/vmm_config/net.rs](src/vmm/src/vmm_config/net.rs)

</details>



## Purpose and Scope

This page documents the REST API endpoints for configuring virtual devices in Firecracker microVMs. These endpoints control how the guest VM interacts with storage, networking, memory, and entropy resources. Firecracker supports pre-boot configuration for all devices and runtime updates (hotplugging/patching) for specific device types.

For VM lifecycle management (start/pause/resume), see [8.2 MicroVM Lifecycle APIs](). For boot and CPU configuration, see [8.3 Configuration APIs](). For device implementation details, see [4.3 VirtIO Device Framework]().

---

## API Endpoints Overview

Firecracker exposes device configuration endpoints via its Unix socket API [src/firecracker/swagger/firecracker.yaml:7](). The configuration is managed by the `VmResources` struct, which acts as a container for all device builders and configurations.

| Endpoint | Methods | Purpose | Pre-Boot | Post-Boot |
|----------|---------|---------|----------|-----------|
| `/drives/{id}` | PUT, PATCH, DELETE | Block devices (Virtio/Vhost) | PUT | PATCH/DELETE/PUT (Hotplug) |
| `/network-interfaces/{id}` | PUT, PATCH | Network interfaces (TAP) | PUT | PATCH only |
| `/vsock` | PUT | AF_VSOCK configuration | PUT | Not allowed |
| `/balloon` | PUT, PATCH, GET | Memory ballooning | PUT | PATCH, GET |
| `/balloon/statistics` | GET, PATCH | Balloon statistics | Not allowed | GET, PATCH |
| `/memory-hotplug` | PUT, PATCH, GET | Virtio-mem configuration | PUT | PATCH, GET |
| `/entropy` | PUT | Virtio-rng device | PUT | Not allowed |
| `/pmem/{id}` | PUT, PATCH, DELETE | Persistent memory | PUT | PATCH/DELETE/PUT (Hotplug) |
| `/serial` | PUT | Serial console rate limiting | PUT | Not allowed |

**Key Characteristics:**
- **Pre-boot operations**: Use `PUT` to initialize devices.
- **Post-boot updates**: Use `PATCH` to modify runtime parameters like rate limiters [src/vmm/src/vmm_config/net.rs:55-64]().
- **Hotplugging**: Use `PUT` (to add) and `DELETE` (to remove) on `/drives` and `/pmem` after boot.
- **Rate Limiting**: Applied via `RateLimiterConfig` [src/vmm/src/vmm_config/mod.rs:94-101]() to block, net, pmem, and serial devices.

Sources: [src/firecracker/swagger/firecracker.yaml:63-360](), [src/vmm/src/vmm_config/mod.rs:42-46](), [src/vmm/src/vmm_config/net.rs:21-34](), [docs/device-api.md:17-35]()

---

## Device Configuration State Machine

```mermaid
stateDiagram-v2
    [*] --> NotStarted: "MicroVM spawned"
    
    state NotStarted {
        [*] --> ConfiguringDevices
        ConfiguringDevices --> ConfiguringDevices: "PUT /drives<br/>PUT /network-interfaces<br/>PUT /vsock<br/>PUT /balloon<br/>PUT /entropy<br/>PUT /pmem<br/>PUT /serial"
    }
    
    NotStarted --> Running: "InstanceStart (PUT /actions)"
    
    state Running {
        [*] --> RuntimeModification
        RuntimeModification --> RuntimeModification: "PATCH /drives/{id}<br/>PATCH /network-interfaces/{id}<br/>PATCH /balloon<br/>PATCH /balloon/statistics<br/>PATCH /pmem/{id}"
        RuntimeModification --> Hotplugging: "PUT /drives/{id} (new ID)<br/>PUT /pmem/{id} (new ID)"
        RuntimeModification --> HotUnplugging: "DELETE /drives/{id}<br/>DELETE /pmem/{id}"
    }
```

**State Transition Rules:**
- **Pre-boot PUT**: Updates the internal configuration before the VM starts [src/firecracker/swagger/firecracker.yaml:83-84]().
- **Post-boot PATCH**: Triggers an update to the active device [src/firecracker/swagger/firecracker.yaml:108-109]().
- **Hotplugging**: Requires PCI transport to be enabled. New devices appear on the PCI bus and require a guest-side scan.
- **Hot-unplugging**: The host removes the device from the VMM via `DELETE` requests [docs/device-api.md:21-35]().

Sources: [src/firecracker/swagger/firecracker.yaml:80-129](), [docs/api_requests/actions.md:9-12]()

---

## Block Device Configuration (`/drives`)

Firecracker supports standard VirtIO block devices and `vhost-user-block`. 

### Caching and Live Updates
Firecracker supports block caching strategies: `Unsafe` and `Writeback` [src/firecracker/swagger/firecracker.yaml:500-502](). The `PATCH /drives/{id}` endpoint allows live updates to the `path_on_host` and `rate_limiter` while the microVM is running.

**New Virtio-Block Features:**
- **VIRTIO_BLK_F_BLK_SIZE**: Allows specifying a custom block size.
- **VIRTIO_BLK_F_TOPOLOGY**: Advertises physical block size and alignment to the guest.

| Field | Description |
|-------|-------------|
| `drive_id` | Unique ID for the drive [docs/device-api.md:57](). |
| `is_root_device` | If true, used as the root partition [docs/device-api.md:59](). |
| `cache_type` | `Unsafe` or `Writeback` [src/firecracker/swagger/firecracker.yaml:500](). |
| `rate_limiter` | Throttles IOPS and Bandwidth [docs/device-api.md:62](). |

Sources: [src/firecracker/swagger/firecracker.yaml:467-512](), [docs/device-api.md:56-62]()

---

## Network Interface Configuration (`/network-interfaces`)

Network interfaces bridge to host TAP devices. The `NetBuilder` handles device creation and MAC address conflict detection [src/vmm/src/vmm_config/net.rs:106-125]().

### Configuration Structure

- **MTU**: Maximum Transmission Unit advertised via `VIRTIO_NET_F_MTU` [src/vmm/src/vmm_config/net.rs:28-29]().
- **Rate Limiting**: Independent `RateLimiterConfig` for RX and TX [src/vmm/src/vmm_config/net.rs:30-33]().
- **MMDS**: Network interfaces can be configured to allow access to the microVM Metadata Service [docs/mmds/mmds-user-guide.md:9-13]().

Sources: [src/vmm/src/vmm_config/net.rs:20-33](), [src/firecracker/swagger/firecracker.yaml:560-590](), [docs/mmds/mmds-user-guide.md:27-40]()

---

## Persistent Memory (`/pmem`)

The `virtio-pmem` device maps a host file into the guest address space.

### Implementation and API

```mermaid
graph LR
    subgraph "Pmem Configuration Entity Mapping"
        API_PUT["PUT /pmem/{id}"] --> PmemConfig["PmemConfig Struct<br/>src/vmm/src/vmm_config/pmem.rs"]
        PmemConfig --> Pmem_Dev["Pmem Device Struct"]
        Pmem_Dev --> RateLimiter["RateLimiter<br/>src/vmm/src/rate_limiter/mod.rs"]
    end
```

**Key Features:**
- **Rate Limiting**: Throttles `flush` operations to prevent host disk saturation [docs/device-api.md:34]().
- **Hotplug**: Supports adding pmem devices at runtime via `PUT` and removing them via `DELETE`.

Sources: [src/vmm/src/vmm_config/mod.rs:32-33](), [src/firecracker/swagger/firecracker.yaml:630-660](), [docs/device-api.md:34]()

---

## Balloon and Memory Hotplug

- **Balloon (`/balloon`)**: Controls guest memory via `virtio-balloon`. Supports statistics polling and free page hinting [src/firecracker/swagger/firecracker.yaml:63-129]().
- **Memory Hotplug (`/memory-hotplug`)**: Uses `virtio-mem` to dynamically add/remove memory regions in units of `block_size_mib` [src/vmm/src/vmm_config/memory_hotplug.rs:38-47]().

### Memory Hotplug (`virtio-mem`)
The configuration defines the total size available for hotplugging and the granularity of operations.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `block_size_mib` | 2 MiB | Smallest unit the guest can hot(un)plug [src/vmm/src/vmm_config/memory_hotplug.rs:41-43](). |
| `slot_size_mib` | 128 MiB | Smallest unit the host can (de)attach memory [src/vmm/src/vmm_config/memory_hotplug.rs:44-46](). |

Sources: [src/firecracker/swagger/firecracker.yaml:63-226](), [src/vmm/src/vmm_config/memory_hotplug.rs:38-47](), [src/vmm/src/devices/virtio/mem/mod.rs:16-17]()

---

## Device Management (Hotplug/Unplug)

Firecracker supports PCI-based hotplug for block and pmem devices.

### Data Flow for Hotplug

```mermaid
sequenceDiagram
    participant API as API Server
    participant NetBuilder as NetBuilder/BlockBuilder
    participant Device as VirtioDevice
    
    API->>NetBuilder: build(NetworkInterfaceConfig)
    NetBuilder->>NetBuilder: create_net(cfg)
    NetBuilder->>Device: Net::new(...)
    Device-->>API: Result<Arc<Mutex<Net>>>
    Note over API, Device: Device registered in VMM
```

**Unplugging (`DELETE`):**
1. **Host Deletion**: `DELETE /drives/{id}` or `DELETE /pmem/{id}` removes the device from the Firecracker process configuration.
2. **Guest Removal**: The guest OS should be notified or configured to handle the removal of the underlying PCI device.

Sources: [src/vmm/src/vmm_config/net.rs:106-145](), [docs/device-api.md:21-35]()

---

## Entropy, Vsock, and Serial

- **Entropy (`/entropy`)**: Configures the `virtio-rng` device to provide entropy to the guest [docs/device-api.md:33]().
- **Vsock (`/vsock`)**: Configures the `virtio-vsock` device for host-guest communication. Supports improved host-to-guest throughput via stream draining and RX fixes after pause/resume.
- **Serial (`/serial`)**: Configures the serial console with optional `RateLimiterConfig` to prevent host log flooding [docs/device-api.md:35]().

Sources: [src/vmm/src/vmm_config/mod.rs:18-38](), [docs/device-api.md:32-35](), [src/firecracker/swagger/firecracker.yaml:340-360]()

---

# Page: Snapshot APIs

# Snapshot APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPECIFICATION.md](SPECIFICATION.md)
- [docs/api_requests/actions.md](docs/api_requests/actions.md)
- [docs/api_requests/patch-network-interface.md](docs/api_requests/patch-network-interface.md)
- [docs/device-api.md](docs/device-api.md)
- [docs/logger.md](docs/logger.md)
- [docs/metrics.md](docs/metrics.md)
- [docs/mmds/mmds-design.md](docs/mmds/mmds-design.md)
- [docs/mmds/mmds-user-guide.md](docs/mmds/mmds-user-guide.md)
- [src/firecracker/src/api_server/request/snapshot.rs](src/firecracker/src/api_server/request/snapshot.rs)
- [src/firecracker/swagger/firecracker.yaml](src/firecracker/swagger/firecracker.yaml)
- [src/vmm/src/vmm_config/snapshot.rs](src/vmm/src/vmm_config/snapshot.rs)

</details>



## Overview

This page documents the REST API endpoints for creating and loading Firecracker microVM snapshots. Snapshots enable saving the complete state of a running microVM to disk and restoring it later, supporting use cases such as fast boot, live migration, and fleet oversubscription.

A Firecracker microVM snapshot consists of multiple components:
- The microVM state file (emulated HW state and KVM state).
- The guest memory file.
- Zero or more disk files (managed by the user).

Sources: [src/firecracker/swagger/firecracker.yaml:705-756](), [src/vmm/src/vmm_config/snapshot.rs:38-54]()

---

## API Endpoints

### Create Snapshot Endpoint

**Route:** `PUT /snapshot/create`

**State Requirements:** 
- MicroVM must be in `Paused` state. [src/firecracker/src/api_server/request/snapshot.rs:46-53]()
- Handled by `RuntimeApiController`.

**Request Body (`CreateSnapshotParams`):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `snapshot_path` | String | Yes | Absolute path where VM state file will be saved. [src/vmm/src/vmm_config/snapshot.rs:47]() |
| `mem_file_path` | String | Yes | Absolute path where memory file will be saved. [src/vmm/src/vmm_config/snapshot.rs:49]() |
| `snapshot_type` | String | No | Either "Full" (default) or "Diff". [src/vmm/src/vmm_config/snapshot.rs:45]() |
| `sync_snapshot_files` | Boolean | No | Whether to fsync the snapshot state and memory files (default: true). [src/vmm/src/vmm_config/snapshot.rs:53]() |

**Key Behaviors:**
1. **Pause Requirement:** The VM must be transitioned to the `Paused` state via `PATCH /vm` before calling this endpoint. [src/firecracker/src/api_server/request/snapshot.rs:49-52]()
2. **File Syncing:** The `sync_snapshot_files` flag controls whether Firecracker explicitly calls `fsync` on the state and memory files. Activated virtio-block devices are always fsync'd regardless of this setting. [src/vmm/src/vmm_config/snapshot.rs:50-53]()
3. **Diff Snapshots:** Diff snapshots save only dirty pages. This requires `track_dirty_pages=true` to have been set at load/boot time. [src/vmm/src/vmm_config/snapshot.rs:114-115]()

Sources: [src/vmm/src/vmm_config/snapshot.rs:38-59](), [src/firecracker/src/api_server/request/snapshot.rs:55-60](), [src/firecracker/swagger/firecracker.yaml:705-756]()

---

### Load Snapshot Endpoint

**Route:** `PUT /snapshot/load`

**State Requirements:**
- Can only be called on a fresh Firecracker process before any microVM configuration or boot.
- Handled by `PrebootApiController`.

**Request Body (`LoadSnapshotConfig`):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `snapshot_path` | String | Yes | Path to VM state file. [src/vmm/src/vmm_config/snapshot.rs:135]() |
| `mem_backend` | Object | Yes* | Memory backend configuration (File or Uffd). [src/vmm/src/vmm_config/snapshot.rs:143]() |
| `mem_file_path` | String | Yes* | Path to memory file (deprecated in favor of `mem_backend`). [src/vmm/src/vmm_config/snapshot.rs:139]() |
| `resume_vm` | Boolean | No | Whether to resume VM immediately (default: false). [src/vmm/src/vmm_config/snapshot.rs:153]() |
| `track_dirty_pages` | Boolean | No | Enable KVM dirty page tracking after restore. [src/vmm/src/vmm_config/snapshot.rs:150]() |
| `network_overrides` | Array | No | Override TAP device names for restored interfaces. [src/vmm/src/vmm_config/snapshot.rs:156]() |
| `vsock_override` | Object | No | Override the host UDS path for vsock. [src/vmm/src/vmm_config/snapshot.rs:159]() |
| `clock_realtime` | Boolean | No | [x86_64] Advance kvmclock by elapsed wall-clock time. [src/vmm/src/vmm_config/snapshot.rs:162]() |
| `huge_pages` | String | No | Select huge-page config (Snapshot, None, Transparent, 2M). [src/vmm/src/vmm_config/snapshot.rs:165]() |

\* Either `mem_backend` or `mem_file_path` must be provided, but not both. [src/firecracker/src/api_server/request/snapshot.rs:65-79]()

**Key Behaviors:**
1. **Huge Pages:** The `huge_pages` field allows users to override the memory mapping strategy during restore. Options include `None`, `Transparent` (using `MADV_HUGEPAGE`), or `2M` (hugetlbfs). By default (`Snapshot`), it reuses the configuration serialized in the snapshot. [src/vmm/src/vmm_config/snapshot.rs:79-103]()
2. **Resource Overrides:** `network_overrides` and `vsock_override` allow mapping guest resources to new host resources (TAP devices or UDS paths) that differ from the original snapshot environment. [src/vmm/src/vmm_config/snapshot.rs:61-76]()
3. **KVM Clock Realtime:** The `clock_realtime` flag (x86_64 only) passes `KVM_CLOCK_REALTIME` to `KVM_SET_CLOCK` on restore. [src/vmm/src/vmm_config/snapshot.rs:122-125]() This advances the guest `kvmclock` by the wall-clock time elapsed since the snapshot was taken. [src/vmm/src/vmm_config/snapshot.rs:122-125]()

Sources: [src/vmm/src/vmm_config/snapshot.rs:79-166](), [src/firecracker/src/api_server/request/snapshot.rs:62-127](), [src/firecracker/swagger/firecracker.yaml:758-820]()

---

## Code Entity Mapping

The following diagram maps the REST API request structures to the internal VMM configuration and action enums.

### API to Code Entity Mapping
```mermaid
classDiagram
    class LoadSnapshotConfig {
        +PathBuf snapshot_path
        +Option~PathBuf~ mem_file_path
        +Option~MemBackendConfig~ mem_backend
        +bool track_dirty_pages
        +bool resume_vm
        +Vec~NetworkOverride~ network_overrides
        +Option~VsockOverride~ vsock_override
        +bool clock_realtime
        +SnapshotLoadHugePageConfig huge_pages
    }
    class LoadSnapshotParams {
        +PathBuf snapshot_path
        +MemBackendConfig mem_backend
        +bool track_dirty_pages
        +bool resume_vm
        +Vec~NetworkOverride~ network_overrides
        +Option~VsockOverride~ vsock_override
        +bool clock_realtime
        +SnapshotLoadHugePageConfig huge_pages
    }
    class CreateSnapshotParams {
        +SnapshotType snapshot_type
        +PathBuf snapshot_path
        +PathBuf mem_file_path
        +bool sync_snapshot_files
    }
    class VmmAction {
        <<enumeration>>
        CreateSnapshot(CreateSnapshotParams)
        LoadSnapshot(LoadSnapshotParams)
        Pause
        Resume
    }

    LoadSnapshotConfig ..> LoadSnapshotParams : "parsed_into by parse_put_snapshot_load()"
    LoadSnapshotParams --* VmmAction : "VmmAction::LoadSnapshot"
    CreateSnapshotParams --* VmmAction : "VmmAction::CreateSnapshot"
```
Sources: [src/vmm/src/vmm_config/snapshot.rs:38-54](), [src/vmm/src/vmm_config/snapshot.rs:105-128](), [src/vmm/src/vmm_config/snapshot.rs:131-166](), [src/firecracker/src/api_server/request/snapshot.rs:105-127]()

---

## Memory Backends

Firecracker supports two methods for guest memory population during restoration:

### File Backend
Maps the memory snapshot file directly into the guest address space.
- **Backend Type:** `File` [src/vmm/src/vmm_config/snapshot.rs:33]()
- **Implementation:** If `mem_file_path` is used (deprecated), Firecracker internally constructs a `MemBackendConfig` with type `File`. [src/firecracker/src/api_server/request/snapshot.rs:95-102]()

### Uffd Backend
Uses the Linux `userfaultfd` mechanism to delegate page fault handling to an external process.
- **Backend Type:** `Uffd` [src/vmm/src/vmm_config/snapshot.rs:35]()
- **Requirement:** A custom page-fault handler process must be listening for the UFFD set up by Firecracker. [src/vmm/src/vmm_config/snapshot.rs:28-29]()

Sources: [src/vmm/src/vmm_config/snapshot.rs:25-36](), [src/firecracker/src/api_server/request/snapshot.rs:93-103]()

---

## Snapshot Lifecycle Data Flow

The diagram below illustrates the sequence of operations for creating a snapshot.

### Snapshot Creation Data Flow
```mermaid
sequenceDiagram
    participant Client
    participant API as "api_server::request::snapshot"
    participant VMM as "vmm::rpc_interface::VmmAction"
    participant State as "vmm_config::snapshot::VmState"

    Client->>API: PATCH /vm {state: "Paused"}
    API->>API: "parse_patch_vm_state()"
    API->>VMM: VmmAction::Pause
    VMM->>State: Transition to "Paused"
    State-->>Client: 204 No Content

    Client->>API: PUT /snapshot/create {snapshot_path, mem_file_path, sync_snapshot_files}
    API->>API: "parse_put_snapshot_create()"
    API->>VMM: VmmAction::CreateSnapshot(CreateSnapshotParams)
    Note over VMM: Serialize Device States<br/>Dump Guest Memory<br/>Optional Fsync
    VMM-->>Client: 204 No Content
```
Sources: [src/firecracker/src/api_server/request/snapshot.rs:46-60](), [src/vmm/src/vmm_config/snapshot.rs:41-54](), [src/firecracker/swagger/firecracker.yaml:705-756]()

---

## Best Practices

### Resource Overrides
When restoring a snapshot on a different host or in a different environment, use `network_overrides` and `vsock_override` to ensure the guest is connected to the correct host resources. 
- **Vsock:** The `uds_path` can be changed to point to a new Unix Domain Socket on the destination host. [src/vmm/src/vmm_config/snapshot.rs:71-76]()
- **Network:** The `host_dev_name` maps the guest interface ID to a specific TAP device on the host. [src/vmm/src/vmm_config/snapshot.rs:61-69]()

### Clock Management
For guests using `kvm-clock`, always evaluate the need for `clock_realtime`. Enabling this flag ensures the guest's system time accounts for the duration the VM was snapshotted/paused, which is critical for time-sensitive applications and protocols like TLS. [src/vmm/src/vmm_config/snapshot.rs:122-125]()

Sources: [src/vmm/src/vmm_config/snapshot.rs:61-76](), [src/vmm/src/vmm_config/snapshot.rs:122-125](), [src/firecracker/src/api_server/request/snapshot.rs:112-115]()

---

# Page: MMDS (Metadata Service)

# MMDS (Metadata Service)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/dumbo/mod.rs](src/vmm/src/dumbo/mod.rs)
- [src/vmm/src/dumbo/pdu/arp.rs](src/vmm/src/dumbo/pdu/arp.rs)
- [src/vmm/src/dumbo/pdu/ethernet.rs](src/vmm/src/dumbo/pdu/ethernet.rs)
- [src/vmm/src/dumbo/pdu/ipv4.rs](src/vmm/src/dumbo/pdu/ipv4.rs)
- [src/vmm/src/dumbo/pdu/mod.rs](src/vmm/src/dumbo/pdu/mod.rs)
- [src/vmm/src/dumbo/pdu/tcp.rs](src/vmm/src/dumbo/pdu/tcp.rs)
- [src/vmm/src/dumbo/tcp/connection.rs](src/vmm/src/dumbo/tcp/connection.rs)
- [src/vmm/src/dumbo/tcp/endpoint.rs](src/vmm/src/dumbo/tcp/endpoint.rs)
- [src/vmm/src/dumbo/tcp/handler.rs](src/vmm/src/dumbo/tcp/handler.rs)
- [src/vmm/src/dumbo/tcp/mod.rs](src/vmm/src/dumbo/tcp/mod.rs)
- [src/vmm/src/mmds/data_store.rs](src/vmm/src/mmds/data_store.rs)
- [src/vmm/src/mmds/mod.rs](src/vmm/src/mmds/mod.rs)
- [src/vmm/src/mmds/ns.rs](src/vmm/src/mmds/ns.rs)
- [src/vmm/src/mmds/persist.rs](src/vmm/src/mmds/persist.rs)
- [src/vmm/src/mmds/token.rs](src/vmm/src/mmds/token.rs)
- [src/vmm/src/mmds/token_headers.rs](src/vmm/src/mmds/token_headers.rs)
- [src/vmm/src/vmm_config/mmds.rs](src/vmm/src/vmm_config/mmds.rs)

</details>



## Purpose and Scope

This document describes the Firecracker MicroVM Metadata Service (MMDS), a mutable data store used for sharing information between host and guests in a secure and efficient manner. MMDS enables hosts to provide structured configuration data to guests through a well-defined HTTP interface accessible at a link-local IPv4 address.

## Overview

The MMDS is a lightweight HTTP service exposed to the guest over virtual network interfaces. It allows the host to provide structured JSON data to the guest, which can be retrieved via HTTP requests to a configurable IPv4 address (default: `169.254.169.254`).

**Key Characteristics:**
- **Guest-facing**: Accessible via HTTP/TCP/IPv4 over `virtio-net` devices.
- **Mutable**: Data can be updated at runtime via the Firecracker API `/mmds` endpoint.
- **Authentication**: Supports Version 1 (deprecated, unauthenticated) and Version 2 (token-based) protocols [src/vmm/src/mmds/data_store.rs:24-31]().
- **Resource Constraints**: Supports a configurable data store size limit (default 51,200 bytes) [src/vmm/src/mmds/data_store.rs:69-75]().
- **IMDS Compatibility**: Can be configured for AWS EC2 IMDS compatibility [src/vmm/src/vmm_config/mmds.rs:21-23]().

Sources: [src/vmm/src/vmm_config/mmds.rs:11-24](), [src/vmm/src/mmds/data_store.rs:14-31](), [src/vmm/src/mmds/data_store.rs:69-75]()

## Architecture and Components

The MMDS implementation consists of three logical components: the API backend, the global data store, and the internal network stack (Dumbo).

### Component Interaction

Title: MMDS Component Interaction and Code Entities
```mermaid
graph TB
    subgraph "Host Context (API Server)"
        API["PUT/PATCH /mmds<br/>src/vmm/src/mmds/mod.rs"]
        MmdsConfig["MmdsConfig Struct<br/>src/vmm/src/vmm_config/mmds.rs"]
    end
    
    subgraph "VMM Core (Global State)"
        MmdsStruct["Mmds Struct<br/>src/vmm/src/mmds/data_store.rs"]
        DataStoreValue["serde_json::Value<br/>(The Metadata)"]
        TokenAuth["TokenAuthority<br/>src/vmm/src/mmds/token.rs"]
    end

    subgraph "Guest Context (Dumbo Stack)"
        MmdsNs["MmdsNetworkStack<br/>src/vmm/src/mmds/ns.rs"]
        TcpHandler["TcpIPv4Handler<br/>src/vmm/src/dumbo/tcp/handler.rs"]
        Endpoint["Endpoint Struct<br/>src/vmm/src/dumbo/tcp/endpoint.rs"]
    end
    
    API -->|Updates| MmdsStruct
    MmdsConfig -->|Initializes| MmdsStruct
    MmdsStruct -->|Contains| DataStoreValue
    MmdsStruct -->|Uses| TokenAuth
    
    MmdsNs -->|TCP Logic| TcpHandler
    TcpHandler -->|Connection State| Endpoint
    MmdsNs -->|Calls| convert_to_response["convert_to_response()<br/>src/vmm/src/mmds/mod.rs"]
    convert_to_response -->|Queries| MmdsStruct
```

The network stack (Dumbo) intercepts frames from the guest. The `MmdsNetworkStack` uses `is_mmds_frame` to check if an incoming frame is an ARP or IPv4 frame destined for the MMDS service [src/vmm/src/mmds/ns.rs:124-134]().

Sources: [src/vmm/src/mmds/mod.rs:112-145](), [src/vmm/src/mmds/data_store.rs:14-22](), [src/vmm/src/vmm_config/mmds.rs:11-24](), [src/vmm/src/mmds/ns.rs:124-134]()

## MMDS Versions and Token Authentication

MMDS supports two protocol versions, configured via the `/mmds-config` endpoint [src/vmm/src/vmm_config/mmds.rs:13-24]().

### Protocol Comparison

| Feature | MMDS V1 | MMDS V2 |
| :--- | :--- | :--- |
| **Authentication** | None (Optional Token) | Session Token Required |
| **Token Endpoint** | N/A | `PUT /latest/api/token` [src/vmm/src/mmds/token.rs:31]() |
| **Security** | Minimal | AES-256-GCM Encrypted Tokens |
| **Token Validation** | Checks if present but doesn't enforce [src/vmm/src/mmds/mod.rs:147-163]() | Enforced [src/vmm/src/mmds/mod.rs:165-197]() |

### Token Authority
The `TokenAuthority` struct handles the lifecycle of session tokens [src/vmm/src/mmds/token.rs:52-58]().
- **Encryption**: Uses `AES_256_GCM` (via `aws-lc-rs`) with a randomized nonce [src/vmm/src/mmds/token.rs:8-10]().
- **TTL**: Tokens have a configurable Time-to-Live between `MIN_TOKEN_TTL_SECONDS` (1) and `MAX_TOKEN_TTL_SECONDS` (21,600) [src/vmm/src/mmds/token.rs:25-28]().
- **Validation**: The `is_valid` function checks token length against `TOKEN_LENGTH_LIMIT` (70), decodes base64, decrypts the expiry, and compares it against the monotonic clock [src/vmm/src/mmds/token.rs:138-158]().

Sources: [src/vmm/src/mmds/token.rs:25-158](), [src/vmm/src/mmds/mod.rs:147-197](), [src/vmm/src/mmds/token_headers.rs:8-28]()

## Configuration and Data Management

### Initialization Flow

Title: MMDS Initialization and Data Flow
```mermaid
sequenceDiagram
    participant API as API Server
    participant VMM as Vmm Config
    participant DS as Mmds (Data Store)
    participant NS as MmdsNetworkStack

    API->>VMM: PUT /mmds-config
    VMM->>DS: set_version(MmdsVersion)
    VMM->>DS: set_imds_compat(bool)
    
    API->>DS: PUT /mmds (JSON Data)
    DS->>DS: put_data(Value)
    Note right of DS: Validates data_store_limit
    
    API->>DS: PATCH /mmds (Patch Data)
    DS->>DS: patch_data(Value)
    Note right of DS: json_patch() recursive merge
```

### Data Operations
- **PUT /mmds**: Replaces the entire data store with a new JSON object [src/vmm/src/mmds/data_store.rs:139-150]().
- **PATCH /mmds**: Performs a JSON Merge Patch ([RFC 7396](https://tools.ietf.org/html/rfc7396)) to partially update metadata using the `json_patch` function [src/vmm/src/mmds/mod.rs:72-96]().
- **Sanitization**: URIs are sanitized to correct JSON pointer values by deduping slashes via `sanitize_uri` [src/vmm/src/mmds/mod.rs:99-109]().

Sources: [src/vmm/src/mmds/mod.rs:72-109](), [src/vmm/src/mmds/data_store.rs:139-165](), [src/vmm/src/vmm_config/mmds.rs:11-24]()

## Guest Access and IMDS Compatibility

Guests access MMDS via standard HTTP calls. The service supports an `imds_compat` mode to mirror AWS EC2 Instance Metadata Service behavior [src/vmm/src/vmm_config/mmds.rs:21-23]().

### Dumbo: Minimalist Network Stack
The guest's HTTP requests are handled by the `Dumbo` stack, which implements a subset of TCP/IP:
- **TCP Connection**: Managed by the `Endpoint` struct, which handles the local side of HTTP over TCP [src/vmm/src/dumbo/tcp/endpoint.rs:47-69]().
- **Resource Limits**: The receive buffer `RCV_BUF_MAX_SIZE` is capped at 2500 bytes to bound memory usage [src/vmm/src/dumbo/tcp/endpoint.rs:40-42]().
- **TCP Flags**: Supports standard flags like `SYN`, `ACK`, `FIN`, and `RST` via `Flags` bitflags [src/vmm/src/dumbo/pdu/tcp.rs:53-80]().
- **IPv4 Processing**: `IPv4Packet` handles parsing and validation of IP headers, including protocol verification (TCP is required) [src/vmm/src/dumbo/pdu/ipv4.rs:83-120]().

### Compatibility Headers
In IMDS mode, MMDS recognizes specific headers for token management defined in `token_headers.rs` [src/vmm/src/mmds/token_headers.rs:8-16]():
- `X-metadata-token`
- `X-aws-ec2-metadata-token`
- `X-metadata-token-ttl-seconds`
- `X-aws-ec2-metadata-token-ttl-seconds`

Sources: [src/vmm/src/dumbo/tcp/endpoint.rs:40-137](), [src/vmm/src/dumbo/pdu/tcp.rs:53-80](), [src/vmm/src/dumbo/pdu/ipv4.rs:83-120](), [src/vmm/src/mmds/token_headers.rs:8-28]()

## Persistence and Snapshots

MMDS state handling during snapshot/restore operations is defined by the `Persist` trait implementation for `MmdsNetworkStack` [src/vmm/src/mmds/persist.rs:24-48]().

- **MmdsConfig**: The configuration (version, IPv4, network interfaces, IMDS compatibility) is persisted as part of the VMM state [src/vmm/src/vmm_config/mmds.rs:11-24]().
- **MmdsNetworkStackState**: Persists the MAC address, IPv4 address, and the local TCP port [src/vmm/src/mmds/persist.rs:18-22]().
- **Restoration**: The `restore` function re-initializes the network stack using the saved state and a reference to the MMDS data store [src/vmm/src/mmds/persist.rs:40-47]().
- **Data Store**: While the `Mmds` structure is not explicitly shown in `persist.rs`, the network stack restoration takes an `Arc<Mutex<Mmds>>` as a constructor argument [src/vmm/src/mmds/persist.rs:26]().

Sources: [src/vmm/src/mmds/persist.rs:18-48](), [src/vmm/src/vmm_config/mmds.rs:11-24]()

## Metrics

MMDS emits telemetry via the Firecracker metrics system [src/vmm/src/mmds/mod.rs:21](). Key counters include:
- `rx_no_token`: Incremented when a request is missing a required token [src/vmm/src/mmds/mod.rs:173]().
- `rx_invalid_token`: Incremented when a provided token is invalid or expired [src/vmm/src/mmds/mod.rs:188]().
- `rx_bad_eth`: Incremented when a malformed Ethernet frame is received [src/vmm/src/mmds/ns.rs:152]().
- `connections_created`: Tracks successful TCP connection establishments [src/vmm/src/mmds/ns.rs:187]().

Sources: [src/vmm/src/mmds/mod.rs:147-197](), [src/vmm/src/mmds/ns.rs:150-195]()

---

# Page: Metrics and Logging APIs

# Metrics and Logging APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPECIFICATION.md](SPECIFICATION.md)
- [docs/api_requests/actions.md](docs/api_requests/actions.md)
- [docs/api_requests/patch-network-interface.md](docs/api_requests/patch-network-interface.md)
- [docs/device-api.md](docs/device-api.md)
- [docs/logger.md](docs/logger.md)
- [docs/metrics.md](docs/metrics.md)
- [docs/mmds/mmds-design.md](docs/mmds/mmds-design.md)
- [docs/mmds/mmds-user-guide.md](docs/mmds/mmds-user-guide.md)
- [src/firecracker/src/api_server/parsed_request.rs](src/firecracker/src/api_server/parsed_request.rs)
- [src/firecracker/swagger/firecracker.yaml](src/firecracker/swagger/firecracker.yaml)
- [src/vmm/src/devices/legacy/mod.rs](src/vmm/src/devices/legacy/mod.rs)
- [src/vmm/src/devices/virtio/block/virtio/metrics.rs](src/vmm/src/devices/virtio/block/virtio/metrics.rs)
- [src/vmm/src/devices/virtio/net/metrics.rs](src/vmm/src/devices/virtio/net/metrics.rs)
- [src/vmm/src/devices/virtio/vhost_user_metrics.rs](src/vmm/src/devices/virtio/vhost_user_metrics.rs)
- [src/vmm/src/logger/logging.rs](src/vmm/src/logger/logging.rs)
- [src/vmm/src/logger/metrics.rs](src/vmm/src/logger/metrics.rs)
- [src/vmm/src/logger/mod.rs](src/vmm/src/logger/mod.rs)
- [src/vmm/src/logger/rate_limited.rs](src/vmm/src/logger/rate_limited.rs)
- [src/vmm/src/vmm_config/metrics.rs](src/vmm/src/vmm_config/metrics.rs)
- [tests/host_tools/fcmetrics.py](tests/host_tools/fcmetrics.py)
- [tests/host_tools/memory.py](tests/host_tools/memory.py)

</details>



## Purpose and Scope

This document describes Firecracker's APIs for configuring logging and metrics collection. These APIs enable users to:

1.  Configure log output destinations, verbosity levels, and formatting via the `/logger` endpoint.
2.  Configure metrics collection and emission to files or FIFOs via the `/metrics` endpoint.
3.  Trigger on-demand metrics flushing via the `/actions` endpoint.
4.  Integrate with external monitoring systems using the standardized JSON metrics format.
5.  Manage log volume through per-callsite rate limiting.
6.  Attribute metrics to specific instances and customers using optional `emit_id` and `properties` fields.

Logger and metrics configuration are process-level settings that must be configured before or immediately after starting the Firecracker process. Neither configuration is persisted across snapshots.

Sources: [src/firecracker/src/api_server/parsed_request.rs:103-106](), [src/vmm/src/logger/metrics.rs:7-9](), [src/vmm/src/logger/logging.rs:48-52](), [docs/metrics.md:7-9]()

---

## Logger Configuration API

### Overview

The `/logger` endpoint (PUT) configures Firecracker's logging behavior. This endpoint can be called before the microVM starts. Logger settings control where logs are written, what detail level is captured, and how log entries are formatted.

### Configuration Fields

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `log_path` | string | Yes | Path to file, FIFO, or named pipe for log output. |
| `level` | string | No | Log level: `Error`, `Warning`, `Info`, `Debug` (case-insensitive). Defaults to `Info` [src/vmm/src/logger/logging.rs:20](). |
| `show_level` | boolean | No | Whether to include log level in each entry. Defaults to `false`. |
| `show_log_origin` | boolean | No | Whether to include source file path and line number. Defaults to `false`. |
| `module` | string | No | The module to filter logs by [src/vmm/src/logger/logging.rs:200](). |

### Implementation and Data Flow

The API request is parsed by `parse_put_logger` [src/firecracker/src/api_server/parsed_request.rs:103](). The configuration is applied to the global `LOGGER` instance [src/vmm/src/logger/logging.rs:29](). Firecracker uses `FcLineWriter`, which is an alias for `std::io::LineWriter<std::fs::File>` [src/vmm/src/logger/mod.rs:32]().

### Per-Callsite Rate Limiting

To prevent log flooding, especially from guest-triggerable events, Firecracker implements a per-callsite, lock-free rate limiter [src/vmm/src/logger/rate_limited.rs:4-8]().

*   **Algorithm**: Uses the Generic Cell Rate Algorithm (GCRA) stored in a single `AtomicU64` [src/vmm/src/logger/rate_limited.rs:12-19]().
*   **Default Config**: 10 messages per 5-second refill period (`DEFAULT_BURST` and `DEFAULT_REFILL_TIME_MS`) [src/vmm/src/logger/rate_limited.rs:46-50]().
*   **Macros**: Callers use `error!`, `warn!`, and `info!` for rate-limited logging, while `*_unrestricted!` variants bypass limits for critical host-side paths [src/vmm/src/logger/mod.rs:120-152]().
*   **Tracking**: Suppressed messages are tracked via the `rate_limited_log_count` metric [src/vmm/src/logger/rate_limited.rs:172-174](). When logging resumes after suppression, a summary report is emitted [src/vmm/src/logger/rate_limited.rs:175-178]().

Title: Logger Initialization and API Configuration
```mermaid
graph TD
    subgraph "Process Start"
        Main["main()"]
        EarlyInit["LOGGER.init()"]
    end

    subgraph "API Server Space"
        Route["PUT /logger"]
        Parser["parse_put_logger()"]
        Action["VmmAction::ConfigureLogger"]
    end

    subgraph "VMM Core Space"
        VmmObj["Vmm Struct"]
        LoggerGlobal["vmm::logger::logging::LOGGER"]
        LineWriter["FcLineWriter"]
        RateLimiter["LogRateLimiter (AtomicU64)"]
    end

    Main --> EarlyInit
    EarlyInit --> LoggerGlobal
    Route --> Parser
    Parser --> Action
    Action --> VmmObj
    VmmObj -->|"Update"| LoggerGlobal
    LoggerGlobal -->|"Uses"| RateLimiter
    LoggerGlobal -->|"Writes to"| LineWriter
```
Sources: [src/vmm/src/logger/logging.rs:29-36](), [src/vmm/src/logger/rate_limited.rs:63-68](), [src/firecracker/src/api_server/parsed_request.rs:103](), [src/vmm/src/logger/mod.rs:120-152]()

---

## Metrics Configuration API

### Overview

The `/metrics` endpoint (PUT) configures where Firecracker writes operational and performance metrics. Metrics are emitted periodically (every 60 seconds) as JSON-formatted data [src/vmm/src/logger/metrics.rs:7-9]().

### Configuration Fields

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `metrics_path` | string | Yes | Path to file or FIFO for metrics output. |
| `emit_id` | boolean | No | Emit microVM instance ID as a top-level `id` field. Defaults to `false`. |
| `properties` | object | No | Operator-defined key-value pairs emitted as a top-level `properties` field. |

### Implementation Details

The API request is handled by `parse_put_metrics` [src/firecracker/src/api_server/parsed_request.rs:106](). The system uses a global `METRICS` singleton [src/vmm/src/logger/metrics.rs:92-93](). Initialization involves opening the file via `open_file_nonblock` and calling `METRICS.init()` [src/vmm/src/vmm_config/metrics.rs:34-41]().

If `emit_id` is enabled, the instance ID (provided via `--id` or defaulting to `anonymous-instance`) is emitted [src/vmm/src/vmm_config/metrics.rs:43-45](). Custom properties are stored in a `BTreeMap` and serialized in each flush [src/vmm/src/vmm_config/metrics.rs:47-52]().

Sources: [src/vmm/src/vmm_config/metrics.rs:15-24](), [src/vmm/src/logger/metrics.rs:34-37](), [docs/metrics.md:59-70]()

---

## Metrics Architecture and Emission

### Metrics Types

Firecracker implements two primary types of metrics to ensure efficient, lockless collection:

1.  **Shared Incremental Metrics (`SharedIncMetric`)**: Used for counters. It stores two values (current and previous) and computes the delta between them each time a flush occurs to avoid a separate reset write [src/vmm/src/logger/metrics.rs:53-67]().
2.  **Shared Store Metrics (`SharedStoreMetric`)**: Used for persistent values that are not intended to act as counters (e.g., process startup time) [src/vmm/src/logger/metrics.rs:55-56]().

### Periodic Metrics Collection

Metrics are flushed in JSON format every 60 seconds [src/vmm/src/logger/metrics.rs:7](). The `Metrics` struct provides a `write()` method that uses `serde` to serialize the metrics to the destination provided during initialization [src/vmm/src/logger/metrics.rs:132-151](). Users can also trigger an immediate flush via the `FlushMetrics` action [docs/api_requests/actions.md:22-32]().

Title: Metrics Collection and Serialization Flow
```mermaid
graph LR
    subgraph "Metric Sources (Code Entities)"
        Net["net::metrics::METRICS"]
        Blk["block::virtio::metrics"]
        Ball["balloon::metrics"]
        Vhost["vhost_user_metrics::METRICS"]
        Serial["legacy::serial::METRICS"]
    end

    subgraph "Collection Engine"
        Global["vmm::logger::metrics::METRICS"]
        WriteFn["METRICS.write()"]
        AppMetrics["FirecrackerMetrics struct"]
        InstanceId["InstanceIdField"]
        Props["MetricsProperties"]
    end

    subgraph "Output"
        JSON["serde_json::to_writer"]
        Dest["FcLineWriter (File/FIFO)"]
    end

    Net --> Global
    Blk --> Global
    Ball --> Global
    Vhost --> Global
    Serial --> Global
    Global --> AppMetrics
    Global --> InstanceId
    Global --> Props
    WriteFn -->|"Serializes"| AppMetrics
    AppMetrics -->|"serde_json"| JSON
    JSON --> Dest
```
Sources: [src/vmm/src/logger/metrics.rs:92-103](), [src/vmm/src/logger/metrics.rs:132-151](), [src/vmm/src/devices/virtio/net/metrics.rs:116-118](), [src/vmm/src/devices/virtio/vhost_user_metrics.rs:113-115]()

---

## Metrics JSON Format

The metrics output is a single JSON line per flush. The schema includes a `utc_timestamp_ms` field followed by component-specific objects.

### Metrics Schema Components

| Component | Key Metrics | Source File |
| :--- | :--- | :--- |
| `api_server` | `process_startup_time_us`, `process_startup_time_cpu_us` | [tests/host_tools/fcmetrics.py:133-134]() |
| `block` | `read_bytes`, `write_bytes`, `flush_count`, `read_agg` | [tests/host_tools/fcmetrics.py:87-101]() |
| `net` | `rx_packets_count`, `tx_packets_count`, `tap_write_agg` | [tests/host_tools/fcmetrics.py:113-128]() |
| `vhost_user_*` | `activate_fails`, `init_time_us`, `activate_time_us` | [src/vmm/src/devices/virtio/vhost_user_metrics.rs:132-143]() |
| `balloon` | `inflate_count`, `deflate_count`, `stats_updates_count` | [tests/host_tools/fcmetrics.py:138-141]() |
| `logger` | `missed_log_count`, `rate_limited_log_count`, `metrics_fails` | [tests/host_tools/fcmetrics.py:183-186]() |

### Optional Fields
*   **`id`**: When `emit_id` is true, this top-level field contains the microVM instance ID [docs/metrics.md:59-64]().
*   **`properties`**: When `properties` are provided, this top-level field contains a map of key-value pairs [docs/metrics.md:66-69]().

### Per-Device Metrics
Firecracker supports granular metrics for multi-device types:
*   **Network**: Each interface (e.g., `net_eth0`) has its own metrics. An aggregate `net` object is provided for backward compatibility [src/vmm/src/devices/virtio/net/metrics.rs:12-49]().
*   **Vhost-User**: Metrics are emitted per device using the format `vhost_user_{mod}_{id}` (e.g., `vhost_user_block_drv0`) [src/vmm/src/devices/virtio/vhost_user_metrics.rs:36-42]().

Sources: [src/vmm/src/logger/metrics.rs:12-29](), [tests/host_tools/fcmetrics.py:130-180](), [docs/metrics.md:108-117]()

---

## Operational Considerations

### Data Integrity and Lost Data
If the output pipes or files return errors during writes, Firecracker increments missed count metrics.
*   **Logs**: If `write_all` fails, `METRICS.logger.missed_log_count` is incremented [src/vmm/src/logger/logging.rs:179-181]().
*   **Metrics**: If the metrics system cannot write to the buffer, `missed_metrics_count` is tracked [tests/host_tools/fcmetrics.py:182]().

### Limitations
*   **Lockless Updates**: Metric updates are lockless using atomics to minimize overhead on the hot path [src/vmm/src/logger/metrics.rs:44-47]().
*   **Flush Locking**: The `write()` operation requires a `Mutex` lock over the `metrics_buf` to ensure thread safety during serialization [src/vmm/src/logger/metrics.rs:138-142]().
*   **Buffer Only**: Metrics are only written to buffers (files/FIFOs); there is no internal real-time streaming [src/vmm/src/logger/metrics.rs:40]().

Sources: [src/vmm/src/logger/metrics.rs:39-67](), [src/vmm/src/logger/logging.rs:176-182](), [src/vmm/src/vmm_config/metrics.rs:34-41]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/monitor_libseccomp_releases.yml](.github/workflows/monitor_libseccomp_releases.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tools/devctr/Dockerfile](tools/devctr/Dockerfile)
- [tools/devctr/poetry.lock](tools/devctr/poetry.lock)
- [tools/devctr/pyproject.toml](tools/devctr/pyproject.toml)
- [tools/devtool](tools/devtool)

</details>



This document provides a practical guide for developers working on Firecracker. It covers the development environment setup, build process, testing infrastructure, and common development workflows. The guide focuses on using the containerized development environment via the `devtool` wrapper script, which is the recommended approach for both local development and CI/CD.

For specific topics, see the following pages:
- [Getting Started](#9.1) — Quick start guide for building and running Firecracker locally.
- [Working with devtool](#9.2) — Complete guide to devtool commands, container usage, and development workflow.
- [Running Tests](#9.3) — Guide to running unit tests, integration tests, and debugging test failures.
- [Building Firecracker](#9.4) — Detailed build instructions, cross-compilation, release vs debug builds, and artifact management.
- [CPU Templates and Architecture Support](#9.5) — Explain CPU templates (C3, T2, T2CL, T2S, T2A, V1N1), custom templates, x86_64/aarch64 differences, CPUID normalization, MSR configuration, aarch64 `KVM_CAP_ARM_WRITABLE_IMP_ID_REGS` support, and AWS Graviton5 support.
- [GDB Debugging, Formal Verification, and Tracing](#9.6) — Explain the GDB remote debugging feature for guest kernels (`gdb` feature flag, `gdb_socket_path`), Kani-based formal verification harnesses for critical components, instrumentation-based tracing via `log-instrument` and `clippy-tracing`, and the `fuzzing` feature flag.

## Development Environment Philosophy

Firecracker uses a **containerized development environment** to ensure reproducibility and consistency across different host systems. All build and test operations are executed inside a Docker container (`devctr`) with pinned dependencies, eliminating "works on my machine" problems.

The development container approach provides:
- **Reproducible builds** — Same toolchain versions (Rust 1.82.0) across all environments. [rust-toolchain.toml:1-2]()
- **Dependency isolation** — All build tools, testing frameworks, and utilities are containerized. [tools/devctr/Dockerfile:113-156]()
- **Host independence** — Works identically on any Linux system with Docker installed. [tools/devtool:24-35]()
- **CI/CD parity** — Local builds use the same environment as CI pipelines. [tools/devtool:137-139]()

Sources: [tools/devtool:1-100](), [tools/devctr/Dockerfile:1-200](), [rust-toolchain.toml:1-2]()

## The devtool Wrapper Script

The `devtool` script at [tools/devtool:1-187]() is the primary interface for all development operations. It wraps Docker operations and provides a consistent CLI for building, testing, and maintaining Firecracker.

### devtool Architecture

Title: devtool Host-to-Container Mapping
```mermaid
graph TB
    subgraph "Host_System"
        [Developer] -->|"./devtool build"| [DevtoolScript]
        [DevtoolScript] -->|"docker run"| [Docker_Daemon]
        
        subgraph "Host_Filesystem"
            [FC_ROOT_DIR]
            [FC_BUILD_DIR]
            [CARGO_REGISTRY_DIR]
            [CARGO_GIT_REGISTRY_DIR]
            [CARGO_TARGET_DIR]
        end
    end
    
    subgraph "Development_Container_devctr"
        [ContainerFS]
        
        subgraph "Bind_Mounts"
            [CTR_FC_ROOT_DIR]
            [CTR_FC_BUILD_DIR]
            [CTRCargoReg]
            [CTRCargoGit]
        end
        
        subgraph "Toolchain"
            [Rust_1.82.0]
            [Python_3.12]
            [BuildTools]
        end
        
        subgraph "Commands"
            [cargo_build]
            [pytest]
            [checkstyle]
        end
    end
    
    [FC_ROOT_DIR] -.->|"bind mount"| [CTR_FC_ROOT_DIR]
    [FC_BUILD_DIR] -.->|"bind mount"| [CTR_FC_BUILD_DIR]
    
    [DevtoolScript] -->|"run_devctr()"| [cargo_build]
    [DevtoolScript] -->|"run_devctr()"| [pytest]
    
    [cargo_build] -->|"outputs to"| [CTR_FC_BUILD_DIR]
```

**devtool Key Functions and Variables:**

| Variable/Function | Purpose | Default Value |
|------------------|---------|---------------|
| `DEVCTR_IMAGE` | Development container image | `public.ecr.aws/firecracker/fcuvm:v93` [tools/devtool:71-76]() |
| `FC_ROOT_DIR` | Firecracker source root on host | `$(dirname devtool)/..` [tools/devtool:83]() |
| `FC_BUILD_DIR` | Build output directory | `${FC_ROOT_DIR}/build` [tools/devtool:86]() |
| `CARGO_TARGET_DIR` | Cargo target directory | `${FC_BUILD_DIR}/cargo_target` [tools/devtool:106]() |
| `ensure_docker()` | Validates Docker availability | [tools/devtool:181-187]() |

Sources: [tools/devtool:67-138](), [tools/devtool:181-187]()

## Development Container Contents

The development container (`devctr`) is built via a multi-stage Dockerfile based on Ubuntu 24.04. [tools/devctr/Dockerfile:1-34]()

### Installed Components

**Rust Toolchain:**
- Rust 1.82.0 (pinned via `rust-toolchain.toml`). [rust-toolchain.toml:1-2]()
- Targets: `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-musl`. [tools/devtool:135]()
- Components: Includes `kani` for formal verification. [tools/devctr/Dockerfile:28]()

**Python Environment:**
- Python 3.12 with Poetry. [tools/devctr/Dockerfile:143-181](), [tools/devctr/pyproject.toml:32]()
- Testing: `pytest`, `pytest-timeout`, `pytest-xdist`, `pytest-repeat`, `pytest-rerunfailures`. [tools/devctr/pyproject.toml:26-31]()
- Analysis: `numpy`, `pandas`, `scipy`, `seaborn`. [tools/devctr/pyproject.toml:21-37]()
- Linting: `black`, `isort`, `pylint`, `gitlint`. [tools/devctr/pyproject.toml:10-25]()
- API: `requests`, `requests-unixsocket2`, `openapi-spec-validator`. [tools/devctr/pyproject.toml:22-35]()

**Build Tools:**
- C/C++: `gcc`, `clang`, `musl-tools`, `cmake`, `make`. [tools/devctr/Dockerfile:37-150]()
- Debugging: `gdb`, `gdbserver`, `strace`, `trace-cmd`. [tools/devctr/Dockerfile:122-154]()

**System Utilities:**
- Networking: `iperf3`, `socat`, `iproute2`, `iptables`. [tools/devctr/Dockerfile:138-140]()
- Storage: `squashfs-tools`, `zstd`, `fdisk`. [tools/devctr/Dockerfile:138-147]()
- Virtualization: `qemu` (vhost-user-blk backend), `iperf3-vsock`. [tools/devctr/Dockerfile:50-100]()

Sources: [tools/devctr/Dockerfile:1-220](), [tools/devctr/pyproject.toml:1-47](), [rust-toolchain.toml:1-2]()

## Common Development Workflows

### Workflow: Build and Test Locally

Title: Local Development Lifecycle
```mermaid
graph TB
    [Developer] --> [Check_Docker]
    [Check_Docker] -->|"ensure_docker()"| [PullContainer]
    [PullContainer] --> [Build]
    [Build] --> [CargoBuild]
    [CargoBuild] --> [Test]
    [Test] --> [PyTestRun]
    [PyTestRun] --> [Results]
```

**Command Examples:**

```bash
# Build debug binaries (musl libc)
./tools/devtool build

# Build release binaries
./tools/devtool build --release

# Run all integration tests
./tools/devtool test

# Run specific test file
./tools/devtool test -- tests/integration_tests/functional/test_api.py

# Open shell in container for manual work
./tools/devtool shell
```

Sources: [tools/devtool:1-56]()

### Workflow: Code Quality Checks

Firecracker enforces strict style and quality checks using both Rust and Python tools.

```bash
# Run style checks (Rust fmt/clippy + Python linting)
./tools/devtool checkstyle

# Check compilation for a specific architecture
./tools/devtool checkbuild --arch aarch64
```

Sources: [tools/devctr/Dockerfile:158-168](), [tools/devctr/pyproject.toml:10-25]()

## Directory Structure and Build Artifacts

### Host Filesystem Layout

```
firecracker/
├── tools/
│   ├── devtool              # Main development script
│   ├── devctr/              # Container definition
│   │   ├── Dockerfile
│   │   ├── poetry.lock
│   │   └── pyproject.toml
├── build/                   # Created by devtool
│   ├── cargo_target/        # Cargo build outputs
│   ├── cargo_registry/      # Cached crates.io dependencies
│   └── artifacts/           # Downloaded kernels and rootfs
├── src/                     # Source code (workspace members)
├── tests/
│   └── integration_tests/   # Pytest integration tests
└── Cargo.toml               # Workspace configuration
```

Sources: [tools/devtool:78-123](), [Cargo.toml:1-15]()

### Build Artifacts Path Resolution

Built binaries are placed in the `build/` directory, separated by target architecture and build profile.

```bash
# Default path for x86_64 debug build:
build/cargo_target/x86_64-unknown-linux-musl/debug/firecracker
```

Sources: [tools/devtool:105-117](), [README.md:57-58]()

## Build Process Details

### Compilation Targets

Firecracker primarily targets `musl` for production releases to ensure static linking and minimal dependencies. The `jailer` specifically requires static compilation to work correctly. [Cargo.toml:3-6]()

### Artifacts Management

Testing Firecracker requires guest kernel images and root file systems. The `devtool` script provides functions to fetch these from S3. [tools/devtool:150-168]()

```bash
# Query and download newest artifacts from S3
./tools/devtool download_ci_artifacts
```

Sources: [tools/devtool:146-173](), [docs/getting-started.md:101-148]()

## Quick Reference Card

### Essential Commands

| Command | Purpose | Notes |
|---------|---------|-------|
| `./tools/devtool build` | Build Firecracker + Jailer | Default: debug/musl [tools/devtool:41-45]() |
| `./tools/devtool test` | Run integration tests | Requires Docker [tools/devtool:47-50]() |
| `./tools/devtool shell` | Interactive container shell | Mounts root to `/firecracker` [tools/devtool:52-53]() |
| `./tools/devtool checkstyle` | Verify linting/formatting | Runs black, pylint, isort, etc. |

Sources: [tools/devtool:1-56]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.python-version](.python-version)
- [CHANGELOG.md](CHANGELOG.md)
- [CHARTER.md](CHARTER.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/dev-machine-setup.md](docs/dev-machine-setup.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)

</details>



## Purpose and Scope

This guide provides a quick start for developers who want to build and run Firecracker locally from source. It covers the essential prerequisites, cloning the repository, building binaries using `devtool`, and preparing the guest resources (kernel and rootfs) required to launch a microVM.

For detailed information about the `devtool` commands and workflow, see [Working with devtool](9.2). For comprehensive build options including cross-compilation and release builds, see [Building Firecracker](9.4). To run the test suite, see [Running Tests](9.3).

## Prerequisites

### System Requirements

Firecracker development requires:

- **Docker**: The build system runs inside a development container image [README.md:47-49]().
- **bash**: The `devtool` wrapper script and build commands require bash [README.md:48-48]().
- **KVM**: Firecracker requires read/write access to `/dev/kvm` [docs/getting-started.md:27-28]().
- **Hardware**: Firecracker is validated on specific architectures (x86_64 and aarch64) and host/guest kernel combinations [README.md:133-151](), [docs/kernel-policy.md:24-38]().
- **Architecture**: Host and guest must share the same CPU architecture; Firecracker does not support cross-architecture emulation [FAQ.md:102-108]().

### Verifying Environment

You can check if your system meets the requirements by running the environment check tool:

```bash
./firecracker/tools/devtool checkenv
```
[docs/getting-started.md:8-9]()

Ensure your user has permissions to access `/dev/kvm`. You can grant Read+Write access via ACLs or by adding the user to the `kvm` group [docs/getting-started.md:43-74](). Verify access with:

```bash
[ -r /dev/kvm ] && [ -w /dev/kvm ] && echo "OK" || echo "FAIL"
```
[docs/getting-started.md:80-84]()

**Sources**: [README.md:47-55](), [docs/getting-started.md:8-85](), [FAQ.md:102-108](), [docs/kernel-policy.md:24-38]()

## Quick Start: Building Firecracker

### Step 1: Clone the Repository

```bash
git clone https://github.com/firecracker-microvm/firecracker
cd firecracker
```
[README.md:51-52]()

### Step 2: Build the Binaries

The simplest build command uses the development container to produce binaries:

```bash
tools/devtool build
```
[README.md:53]()

By default, this produces **debug** binaries for the `musl` target. It is also possible to build for `gnu` by passing `-l gnu` [docs/getting-started.md:186-191](). The project uses a Cargo workspace defined in the root directory [Cargo.toml:1-2]().

### Step 3: Verify the Build

After a successful build, the binaries are placed in the build directory:

```bash
toolchain="$(uname -m)-unknown-linux-musl"
# Binary location: build/cargo_target/${toolchain}/debug/firecracker
```
[README.md:54-58]()

Key binaries produced:
- `firecracker`: The microVM Virtual Machine Monitor [README.md:57-58]().
- `jailer`: Used for production isolation (not required for this quick start) [docs/getting-started.md:88-92]().

**Sources**: [README.md:41-60](), [docs/getting-started.md:172-195](), [Cargo.toml:1-15]()

## Understanding the Build System

### Build Architecture

The following diagram illustrates the relationship between the host system and the containerized build environment managed by `devtool`.

**Build Data Flow (Code Entity Space)**
```mermaid
flowchart TB
    subgraph "Host_System"
        [Devtool]("tools/devtool")
        [Docker]("Docker_Daemon")
        [Source]("firecracker_src/")
    end
    
    subgraph "dev_container"
        direction TB
        [Cargo]("cargo")
        [Musl]("musl-tools")
        [Libseccomp]("libseccomp-builder")
    end
    
    [Devtool] -->|"1. Start/Exec"| [Docker]
    [Docker] -->|"2. Mount_Source"| [Source]
    [Cargo] -->|"3. Build_Artifacts"| [Target]("build/cargo_target/")
    [Target] -->|"4. Output"| [Binary]("firecracker_binary")
```
**Sources**: [README.md:47-58](), [docs/getting-started.md:172-195]()

### Security Isolation Logic

Firecracker utilizes advanced, thread-specific seccomp filters for security [README.md:128-128](). The `jailer` binary sets up the execution environment before starting Firecracker [docs/getting-started.md:88-92]().

**Security Isolation Logic (Code Entity Space)**
```mermaid
flowchart LR
    [Jailer]("jailer_binary")
    [FC]("firecracker_process")
    [Seccomp]("seccomp_filters")
    [KVM]("/dev/kvm")

    [Jailer] -->|"1. Setup_Isolation"| [FC]
    [FC] -->|"2. Apply_Filters"| [Seccomp]
    [FC] -->|"3. Virtualize"| [KVM]
```
**Sources**: [README.md:125-131](), [docs/getting-started.md:88-92]()

## Preparing Guest Resources

To launch a microVM, you need a guest kernel and a root filesystem image.

### Guest Kernel
Firecracker supports uncompressed ELF kernel images (`vmlinux`) on x86_64 and PE formatted images (`Image`) on aarch64 [docs/rootfs-and-kernel-setup.md:7-9](). On x86_64, `bzImage` is also supported and detected automatically [CHANGELOG.md:29-32](), [docs/rootfs-and-kernel-setup.md:13-16](). Supported versions include 5.10, 6.1, and 6.18 [CHANGELOG.md:25-28](), [docs/kernel-policy.md:32-37](). You can build CI-validated kernels using:
```bash
./tools/devtool build_ci_artifacts kernels 6.1
```
[docs/rootfs-and-kernel-setup.md:73-74]()

### Root Filesystem (rootfs)
A rootfs is typically an `ext4` filesystem image hosting an init system [docs/rootfs-and-kernel-setup.md:86-88](). You can download and prepare an Ubuntu-based rootfs from the Firecracker CI:
1. Download the squashfs image [docs/getting-started.md:126-126]().
2. Patch it with SSH keys for access [docs/getting-started.md:130-133]().
3. Create the `ext4` image using `mkfs.ext4` [docs/getting-started.md:136-137]().

**Sources**: [docs/rootfs-and-kernel-setup.md:1-190](), [docs/kernel-policy.md:1-180](), [docs/getting-started.md:101-148](), [CHANGELOG.md:25-32]()

## Running Firecracker

### Starting the VMM
Run Firecracker by specifying an API Unix domain socket. Using `--enable-pci` is recommended for higher throughput and lower latency for VirtIO devices [docs/getting-started.md:210-217]().
```bash
sudo ./firecracker --api-sock /tmp/firecracker.socket --enable-pci
```
[docs/getting-started.md:210-211]()

### Basic Configuration via API
Firecracker exposes a REST API for configuration [README.md:93-97]().
1. **Boot Source**: Set the kernel image and boot arguments (e.g., `console=ttyS0 reboot=k panic=1 nomodule`) [FAQ.md:131-133]().
2. **Drives**: Add the rootfs `ext4` file as a block device [README.md:105-106](). Firecracker now supports `VIRTIO_BLK_F_BLK_SIZE` and `VIRTIO_BLK_F_TOPOLOGY` features [CHANGELOG.md:55-58]().
3. **Network**: Configure a TUN/TAP interface for connectivity [docs/network-setup.md:141-150](). Firecracker supports only a TUN/TAP network backend with no multi-queue support [docs/network-setup.md:9-10]().
4. **Start**: Issue the start command to boot the microVM.

**Sources**: [docs/getting-started.md:197-251](), [README.md:93-122](), [FAQ.md:115-133](), [docs/network-setup.md:1-150](), [CHANGELOG.md:55-58]()

---

# Page: Working with devtool

# Working with devtool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/monitor_libseccomp_releases.yml](.github/workflows/monitor_libseccomp_releases.yml)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tools/bump-version.sh](tools/bump-version.sh)
- [tools/devctr/Dockerfile](tools/devctr/Dockerfile)
- [tools/devctr/ctr_gitconfig](tools/devctr/ctr_gitconfig)
- [tools/devctr/poetry.lock](tools/devctr/poetry.lock)
- [tools/devctr/pyproject.toml](tools/devctr/pyproject.toml)
- [tools/devtool](tools/devtool)
- [tools/functions](tools/functions)
- [tools/gh_release.py](tools/gh_release.py)
- [tools/release-notes.py](tools/release-notes.py)
- [tools/release-prepare.sh](tools/release-prepare.sh)
- [tools/release-tag.sh](tools/release-tag.sh)
- [tools/release.sh](tools/release.sh)

</details>



## Purpose and Scope

This document provides a comprehensive guide to using `devtool`, Firecracker's primary development tool. It covers the command-line interface, Docker container workflow, build configurations, and development environment implementation. `devtool` is a bash script located at [tools/devtool:1-80]() that orchestrates development tasks inside Docker containers, ensuring reproducible builds and consistent test environments across different host systems.

**Sources:** [tools/devtool:1-80]()

## Architecture Overview

### Container-Based Development Workflow

```mermaid
graph TB
    subgraph "Host_System"
        DEV["devtool Script<br/>/tools/devtool"]
        HOST_SRC["Source Directory<br/>FC_ROOT_DIR"]
        HOST_BUILD["Build Directory<br/>build/"]
        HOST_CARGO_REG["Cargo Registry<br/>build/cargo_registry"]
        HOST_CARGO_GIT["Cargo Git Registry<br/>build/cargo_git_registry"]
        HOST_CARGO_TARGET["Cargo Target<br/>build/cargo_target"]
    end
    
    subgraph "Docker_Image"
        IMG["fcuvm:v93<br/>Ubuntu 24.04"]
        RUST["Rust Toolchain<br/>1.97.0"]
        PYTHON["Python Environment<br/>Poetry + venv"]
        TOOLS["Build Tools<br/>gcc, musl, cargo, etc"]
    end
    
    subgraph "Running_Container"
        CTR_SRC["Bind Mount<br/>/firecracker"]
        CTR_BUILD["Bind Mount<br/>/firecracker/build"]
        CTR_CARGO_REG["Bind Mount<br/>/usr/local/rust/registry"]
        CTR_CARGO_GIT["Bind Mount<br/>/usr/local/rust/git"]
        CMD["Command Execution<br/>cargo build, pytest, etc"]
    end
    
    DEV -->|"docker run"| IMG
    IMG -->|"spawns"| CTR_SRC
    HOST_SRC -->|"bind-mount"| CTR_SRC
    HOST_BUILD -->|"bind-mount"| CTR_BUILD
    HOST_CARGO_REG -->|"bind-mount"| CTR_CARGO_REG
    HOST_CARGO_GIT -->|"bind-mount"| CTR_CARGO_GIT
    
    CTR_SRC --> CMD
    CMD --> CTR_BUILD
    CMD --> CTR_CARGO_REG
    
    RUST -.-> CMD
    PYTHON -.-> CMD
    TOOLS -.-> CMD
```

**Key Environment Variables and Paths**

| Variable | Value | Purpose |
|----------|-------|---------|
| `DEVCTR_IMAGE` | `public.ecr.aws/firecracker/fcuvm:v93` | Development container image [tools/devtool:68-76]() |
| `FC_ROOT_DIR` | `$(pwd)` on host | Firecracker source root [tools/devtool:83-83]() |
| `CTR_FC_ROOT_DIR` | `/firecracker` | Container mount point [tools/devtool:109-109]() |
| `CARGO_TARGET_DIR` | `build/cargo_target` | Cargo build artifacts [tools/devtool:106-106]() |

**Sources:** [tools/devtool:67-134]()

## Prerequisites

Before using `devtool`, ensure:

1. **Docker is installed and running** - `devtool` automatically checks for Docker availability via `ensure_docker()` [tools/devtool:181-183]().
2. **User has Docker permissions** - The script verifies that the user is part of the `docker` group or has permission to run containers [tools/devtool:184-187]().
3. **Sufficient disk space** - Container image and builds require several GB for artifacts stored in `build/` [tools/devtool:33-35]().

**Sources:** [tools/devtool:33-35](), [tools/devtool:181-194]()

## Core Commands

### build - Build Firecracker Binaries

Compiles Firecracker binaries inside the development container using the Rust build system.

**Syntax:**
```bash
./tools/devtool build [--debug|--release] [-l|--libc musl|gnu] [--ssh-keys PUB PRIV] [--] [cargo args]
```

**Options:**

| Option | Default | Description |
|--------|---------|-------------|
| `--debug` | Yes | Build debug binaries with symbols [tools/devtool:42-43]() |
| `--release` | No | Build optimized release binaries [tools/devtool:44-45]() |
| `--libc musl` | `musl` | Link against musl (static) [tools/devtool:135-135]() |
| `--libc gnu` | - | Link against glibc (dynamic) |
| `--ssh-keys PUB PRIV` | - | Mount SSH keys for git authentication [tools/devtool:125-130]() |

**Build Artifacts:**

```mermaid
graph LR
    BUILD["devtool build"]
    
    subgraph "Target_Selection"
        PROFILE["Profile Selection<br/>debug or release"]
        LIBC["Libc Selection<br/>musl or gnu"]
    end
    
    subgraph "Cargo_Invocation"
        CARGO["cargo build"]
    end
    
    subgraph "Artifacts"
        FC["firecracker<br/>Main VMM binary"]
        JAILER["jailer<br/>Security wrapper"]
        SECCOMPILER["seccompiler-bin<br/>Filter compiler"]
    end
    
    BUILD --> PROFILE
    BUILD --> LIBC
    PROFILE --> CARGO
    LIBC --> CARGO
    CARGO --> FC
    CARGO --> JAILER
    CARGO --> SECCOMPILER
```

**Output Locations:**
Binaries are placed under `build/debug/` or `build/release/` depending on the flags used [tools/devtool:13-16]().

**Sources:** [tools/devtool:13-16](), [tools/devtool:41-46](), [tools/devtool:125-135]()

### test - Run Integration Tests

Executes the integration test suite using `pytest` inside a privileged container [tools/devtool:48-50]().

**Syntax:**
```bash
./tools/devtool test [--] [pytest args]
```

The container includes specialized tools for testing:
- `iperf3-vsock`: Built from source for vsock performance testing [tools/devctr/Dockerfile:95-100]().
- `vhost-user-blk`: QEMU-based backend for testing block device virtualization [tools/devctr/Dockerfile:50-68]().
- `libseccomp`: Static musl version for seccomp filter generation [tools/devctr/Dockerfile:73-90]().

**Sources:** [tools/devtool:48-50](), [tools/devctr/Dockerfile:50-100]()

### shell - Interactive Development Container

Opens a bash shell inside the development container for manual operations [tools/devtool:52-53]().

**Syntax:**
```bash
./tools/devtool shell
```

**Bind Mounts Available in Shell:**

| Host Path | Container Path | Purpose |
|-----------|----------------|---------|
| `$FC_ROOT_DIR` | `/firecracker` | Source code [tools/devtool:109-109]() |
| `build/cargo_registry` | `/usr/local/rust/registry` | Cargo crate cache [tools/devtool:98-98]() |
| `build/cargo_git_registry` | `/usr/local/rust/git` | Cargo git dependencies [tools/devtool:103-103]() |

**Sources:** [tools/devtool:52-53](), [tools/devtool:98-109]()

## Development Container Implementation

### Dockerfile Structure and Builders

The development container is defined in [tools/devctr/Dockerfile]() using a multi-stage build process [tools/devctr/Dockerfile:1-29]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        BASE["Base Ubuntu OS"]
        RUST_ENV["Rust Development Environment"]
        PY_ENV["Python Testing Environment"]
        STATIC_LIBS["Static Build Dependencies"]
    end

    subgraph "Code_Entity_Space"
        UBUNTU["FROM public.ecr.aws/lts/ubuntu:24.04 AS base-image"]
        TOOLCHAIN["rust-toolchain.toml"]
        POETRY["poetry.lock / pyproject.toml"]
        QEMU_BLD["FROM base-image AS qemu-builder"]
        SECCOMP_BLD["FROM base-image AS libseccomp-builder"]
        IPERF_BLD["FROM base-image AS iperf3-builder"]
    end

    BASE --> UBUNTU
    RUST_ENV --> TOOLCHAIN
    PY_ENV --> POETRY
    STATIC_LIBS --> QEMU_BLD
    STATIC_LIBS --> SECCOMP_BLD
    STATIC_LIBS --> IPERF_BLD
```

**Key Components:**
- **Rust Toolchain**: Version `1.97.0` with `x86_64` and `aarch64` musl targets [rust-toolchain.toml:14-15]().
- **Python Environment**: Python 3.12 managed via Poetry [tools/devctr/pyproject.toml:32](). Key dependencies include `pytest`, `aws-embedded-metrics`, and `requests-unixsocket2` [tools/devctr/pyproject.toml:9-35]().
- **System Packages**: Essential build tools like `musl-tools`, `clang`, `cmake`, and `libssl-dev` [tools/devctr/Dockerfile:119-150]().

**Sources:** [rust-toolchain.toml:13-17](), [tools/devctr/Dockerfile:1-150](), [tools/devctr/pyproject.toml:9-35]()

### Artifact Management

`devtool` includes functions for managing CI artifacts stored in S3.

- **`get_newest_s3_artifacts`**: Uses `aws s3api` to find the most recent kernel and rootfs images in the `firecracker-ci` bucket by querying objects containing "vmlinux" and sorting by `LastModified` [tools/devtool:150-168]().
- **`get_local_artifacts_path`**: Determines the local cache location for downloaded S3 artifacts under `build/artifacts` [tools/devtool:172-175]().

**Sources:** [tools/devtool:150-175]()

## Release Workflow

The development workflow includes automated scripts for preparing and tagging releases.

### Release Preparation
The [tools/release-prepare.sh]() script automates the chore of version bumping:
1. Validates the version format [tools/functions:115-127]().
2. Updates version strings in `firecracker.yaml` and `Cargo.toml` files [tools/bump-version.sh:33-55]().
3. Refreshes `Cargo.lock` by running `cargo check` [tools/bump-version.sh:60-63]().
4. Updates `CHANGELOG.md` and `CREDITS.md` [tools/release-prepare.sh:52-57]().

### Artifact Generation
The [tools/release.sh]() script handles the final binary builds:
- Builds for `x86_64-unknown-linux-musl` or `aarch64-unknown-linux-musl` [tools/release.sh:108-110]().
- Strips debug information and creates separate `.debug` artifacts for release profiles [tools/release.sh:46-55]().
- Verifies static linking [tools/release.sh:147-155]().
- Creates a release directory (e.g., `release-v1.4.0-x86_64`) containing binaries, seccomp filters, and arch-independent assets like `LICENSE` and `firecracker.yaml` [tools/release.sh:167-184]().

**Sources:** [tools/release-prepare.sh:1-99](), [tools/release.sh:1-188](), [tools/bump-version.sh:1-63]()

---

# Page: Running Tests

# Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline_sanitizers.py](.buildkite/pipeline_sanitizers.py)
- [docs/ballooning.md](docs/ballooning.md)
- [docs/initrd.md](docs/initrd.md)
- [docs/snapshotting/network-for-clones.md](docs/snapshotting/network-for-clones.md)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/framework/artifacts.py](tests/framework/artifacts.py)
- [tests/framework/microvm.py](tests/framework/microvm.py)
- [tests/framework/microvm_helpers.py](tests/framework/microvm_helpers.py)
- [tests/framework/properties.py](tests/framework/properties.py)
- [tests/framework/utils.py](tests/framework/utils.py)
- [tests/framework/utils_imdsv2.py](tests/framework/utils_imdsv2.py)
- [tests/framework/vm_config.json](tests/framework/vm_config.json)
- [tests/host_tools/network.py](tests/host_tools/network.py)
- [tests/host_tools/udp_offload.py](tests/host_tools/udp_offload.py)
- [tests/integration_tests/build/test_sanitizers.py](tests/integration_tests/build/test_sanitizers.py)
- [tests/integration_tests/functional/test_api.py](tests/integration_tests/functional/test_api.py)
- [tests/integration_tests/functional/test_balloon.py](tests/integration_tests/functional/test_balloon.py)
- [tests/integration_tests/functional/test_cmd_line_parameters.py](tests/integration_tests/functional/test_cmd_line_parameters.py)
- [tests/integration_tests/functional/test_metrics.py](tests/integration_tests/functional/test_metrics.py)
- [tests/integration_tests/functional/test_mmds.py](tests/integration_tests/functional/test_mmds.py)
- [tests/integration_tests/functional/test_net.py](tests/integration_tests/functional/test_net.py)
- [tests/integration_tests/functional/test_snapshot_basic.py](tests/integration_tests/functional/test_snapshot_basic.py)
- [tests/pytest.ini](tests/pytest.ini)
- [tools/sandbox.py](tools/sandbox.py)
- [tools/test.sh](tools/test.sh)

</details>



This page explains how to run Firecracker's test suite, including unit tests, integration tests, and specialized tests for performance and code quality. For information about building Firecracker, see [9.4 Building Firecracker](). For details on the A/B testing system used for performance regression detection, see [7.4 A/B Testing and Regression Detection]().

## Test Types

Firecracker's test suite comprises several categories of tests executed through different mechanisms:

| Test Type | Location | Runner | Purpose |
|-----------|----------|--------|---------|
| **Unit Tests** | Inline in Rust source files | `cargo test` | Test individual Rust functions and modules. |
| **Integration Tests** | `tests/integration_tests/` | `pytest` | Test complete microVM functionality via the REST API [tests/README.md:106-107](). |
| **Rust Integration Tests** | `src/vmm/tests/` | `cargo test` | Exercise programmatic VMM API without the HTTP server [tests/README.md:108-112](). |
| **Performance Tests** | `tests/integration_tests/performance/` | `pytest` | Measure and track performance metrics like boot time [tests/README.md:20-22](). |
| **Build/Style Tests** | `tests/integration_tests/build/` | `pytest` | Verify compilation, dependencies, and sanitizers [tests/README.md:143-150](). |

Sources: [tests/README.md:1-112](), [tests/conftest.py:4-20](), [tests/README.md:143-150]()

## Running Tests with devtool

The `devtool` script provides a unified interface for running all test types inside a Docker development container. It handles the orchestration of building binaries, downloading artifacts from S3, and invoking the test runner [tests/README.md:8-11]().

```bash
# Run all integration tests (builds Firecracker first)
./tools/devtool -y test

# Run specific test file or function
./tools/devtool -y test -- integration_tests/functional/test_api.py::test_api_happy_start

# Run tests matching a pattern (e.g., using -k for substrings)
./tools/devtool -y test -- -k "1024" integration_tests/performance/test_boottime.py
```

### Test Command Options

Arguments after `--` are passed directly to `pytest`. Pytest hooks in `conftest.py` handle custom options like `--binary-dir` [tests/conftest.py:86-90]() and `--custom-cpu-template` [tests/conftest.py:92-98](). Environment variables tweak runtime behavior [tests/README.md:72-88]():
- `FC_TEST_DUMP_ON_FAILURE=1`: Collects memory snapshots and chroot files on failure [tests/README.md:79-84]().
- `FC_TEST_DEVELOPMENT_ENVIRONMENT=1`: Skips environment-specific host configuration tests [tests/README.md:85-88]().

Sources: [tests/README.md:8-88](), [tests/conftest.py:84-98]()

## Test Execution Flow

```mermaid
graph TB
    subgraph "Host_System"
        DevtoolCmd["./devtool test"]
    end
    
    subgraph "devtool_Script"
        ParseArgs["Parse command line args"]
        BuildFC["Build Firecracker"]
        RunContainer["docker run<br/>DEVCTR_IMAGE"]
    end
    
    subgraph "Development_Container"
        PytestExec["pytest execution<br/>conftest.py"]
        
        subgraph "pytest_Session"
            CollectTests["Collect tests"]
            RunTests["Execute tests<br/>Microvm fixture"]
            RecordMetrics["pytest_runtest_logreport"]
        end
    end
    
    subgraph "Test_Execution"
        SpawnVM["Microvm.spawn()"]
        BasicConfig["Microvm.basic_config()"]
        StartVM["Microvm.start()"]
        TestLogic["Execute assertions"]
        CleanupVM["Microvm.kill()"]
    end
    
    DevtoolCmd --> ParseArgs
    ParseArgs --> BuildFC
    BuildFC --> RunContainer
    
    RunContainer --> PytestExec
    
    PytestExec --> CollectTests
    CollectTests --> RunTests
    RunTests --> RecordMetrics
    
    RunTests --> SpawnVM
    SpawnVM --> BasicConfig
    BasicConfig --> StartVM
    StartVM --> TestLogic
    TestLogic --> CleanupVM
```

**Diagram: End-to-End Test Execution Flow**

This diagram shows how tests execute from the `devtool` command through the development container to individual test cases using the `Microvm` class [tests/framework/microvm.py:195-202]().

Sources: [tests/README.md:8-18](), [tests/conftest.py:157-201](), [tests/framework/microvm.py:195-215]()

## Running Unit and Rust Integration Tests

Rust integration tests in `src/vmm/tests/` run in separate processes to exercise the programmatic API [tests/README.md:119-121]().

```bash
# Run Rust integration tests only
cargo test --test integration_tests --all
```

Sources: [tests/README.md:104-121]()

## Integration Test Infrastructure

The integration test suite relies on a set of Python classes and fixtures to manage the lifecycle of microVMs and their host environment.

### Key Infrastructure Components

| Entity | File Path | Role |
|--------|-----------|------|
| `Microvm` | `tests/framework/microvm.py` | Primary class representing a Firecracker process [tests/framework/microvm.py:195](). Manages `spawn()`, `start()`, and `kill()`. |
| `Snapshot` | `tests/framework/microvm.py` | Manages VM state and memory files for snapshot/restore [tests/framework/microvm.py:92](). |
| `SSHConnection` | `tests/host_tools/network.py` | Encapsulates functionality for guest SSH interaction using `ControlMaster` [tests/host_tools/network.py:20-30](). |
| `JailerContext` | `tests/framework/jailer.py` | Manages the chroot environment and parameters for the `jailer` binary. |
| `CmdBuilder` | `tests/framework/utils.py` | Generic utility for constructing command line arguments for subprocesses [tests/framework/utils.py:214-217](). |

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Test Case Definition"["Test Case Definition"]
        "VM Lifecycle Management"["VM Lifecycle Management"]
        "Guest Communication"["Guest Communication"]
        "Snapshot Persistence"["Snapshot Persistence"]
        "Isolation"["Isolation"]
    end

    subgraph "Code_Entity_Space"
        PytestFunc["pytest function<br/>test_api_happy_start"]
        MicroVMClass["class Microvm<br/>microvm.py"]
        SnapshotClass["class Snapshot<br/>microvm.py"]
        SSHConn["class SSHConnection<br/>network.py"]
        JailerCtx["class JailerContext<br/>microvm.py"]
    end

    "Test Case Definition" -.-> PytestFunc
    "VM Lifecycle Management" -.-> MicroVMClass
    "Guest Communication" -.-> SSHConn
    "Snapshot Persistence" -.-> SnapshotClass
    "Isolation" -.-> JailerCtx

    PytestFunc --> MicroVMClass
    MicroVMClass --> SSHConn
    MicroVMClass --> SnapshotClass
```

**Diagram: Bridge between Testing Concepts and Code Entities**

Sources: [tests/framework/microvm.py:92-102](), [tests/framework/microvm.py:195-215](), [tests/host_tools/network.py:20-33](), [tests/integration_tests/functional/test_api.py:38-49]()

## Debugging Test Failures

### Viewing Test Output
Output is captured by default and printed on failure [tests/README.md:91-93](). To see real-time output, use the `-s` flag [tests/README.md:94-95]().

### Resource Cleanup
The `reap_orphans` fixture ensures that orphaned Firecracker processes (after jailer exits) are reaped to prevent resource leaks [tests/conftest.py:147-155](). This uses `PR_SET_CHILD_SUBREAPER` to handle reparenting [tests/conftest.py:53-60]().

### Memory and Metrics Monitoring
- **FCMetricsMonitor**: Used by `Microvm` to track internal VMM metrics [tests/framework/microvm.py:44]().
- **CloudWatch Metrics**: The `pytest_runtest_logreport` hook publishes results and dimensions like `cpu_model` and `host_kernel` to CloudWatch [tests/conftest.py:157-201]().
- **Subreaper**: The framework calls `prctl(PR_SET_CHILD_SUBREAPER, 1, ...)` to ensure it can `waitpid()` on Firecracker even if the jailer parent exits [tests/conftest.py:53-60]().

### Specialized Debugging Features
- **Ballooning**: Tests verify RSS reduction via `test_rss_memory_lower` [tests/integration_tests/functional/test_balloon.py:113-130]() and `deflate_on_oom` behavior [tests/integration_tests/functional/test_deflate_on_oom.py:170-184]().
- **Snapshot Debugging**: The `Snapshot` class provides `save_to` [tests/framework/microvm.py:155-179]() and `load_from` [tests/framework/microvm.py:141-153]() to inspect VM state. Tests like `test_sync_snapshot_files` compare snapshot contents for byte-identity [tests/integration_tests/functional/test_snapshot_basic.py:127-177]().
- **Network Tracing**: `test_tap_mtu_advertised_to_guest` verifies `VIRTIO_NET_F_MTU` propagation [tests/integration_tests/functional/test_net.py:139-182](), while `test_device_reset` exercises the virtio-net reset mechanism [tests/integration_tests/functional/test_net.py:183-205]().

Sources: [tests/conftest.py:53-201](), [tests/framework/microvm.py:44-179](), [tests/integration_tests/functional/test_balloon.py:113-130](), [tests/integration_tests/functional/test_snapshot_basic.py:127-177](), [tests/integration_tests/functional/test_net.py:139-205](), [tests/README.md:91-95]()

---

# Page: Building Firecracker

# Building Firecracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/monitor_libseccomp_releases.yml](.github/workflows/monitor_libseccomp_releases.yml)
- [resources/guest_configs/ci.config](resources/guest_configs/ci.config)
- [resources/guest_configs/microvm-kernel-ci-aarch64-5.10.config](resources/guest_configs/microvm-kernel-ci-aarch64-5.10.config)
- [resources/guest_configs/microvm-kernel-ci-aarch64-6.1.config](resources/guest_configs/microvm-kernel-ci-aarch64-6.1.config)
- [resources/guest_configs/microvm-kernel-ci-x86_64-5.10-no-acpi.config](resources/guest_configs/microvm-kernel-ci-x86_64-5.10-no-acpi.config)
- [resources/guest_configs/microvm-kernel-ci-x86_64-5.10.config](resources/guest_configs/microvm-kernel-ci-x86_64-5.10.config)
- [resources/guest_configs/microvm-kernel-ci-x86_64-6.1.config](resources/guest_configs/microvm-kernel-ci-x86_64-6.1.config)
- [resources/guest_configs/nvme.config](resources/guest_configs/nvme.config)
- [resources/rebuild.sh](resources/rebuild.sh)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/integration_tests/security/test_fips.py](tests/integration_tests/security/test_fips.py)
- [tools/bump-version.sh](tools/bump-version.sh)
- [tools/devctr/Dockerfile](tools/devctr/Dockerfile)
- [tools/devctr/ctr_gitconfig](tools/devctr/ctr_gitconfig)
- [tools/devctr/poetry.lock](tools/devctr/poetry.lock)
- [tools/devctr/pyproject.toml](tools/devctr/pyproject.toml)
- [tools/devtool](tools/devtool)
- [tools/functions](tools/functions)
- [tools/gh_release.py](tools/gh_release.py)
- [tools/release-notes.py](tools/release-notes.py)
- [tools/release-prepare.sh](tools/release-prepare.sh)
- [tools/release-tag.sh](tools/release-tag.sh)
- [tools/release.sh](tools/release.sh)
- [tools/setup-ci-artifacts.sh](tools/setup-ci-artifacts.sh)

</details>



This document provides detailed instructions for building Firecracker binaries from source. It covers the build system architecture, compilation options, cross-compilation, and artifact management.

For instructions on running the build commands, see [Working with devtool](#9.2). For information about the development environment setup, see [Build System and Development Environment](#2.2).

---

## Build System Overview

Firecracker uses a containerized build system orchestrated by the `devtool` script. All builds occur inside a Docker container with pinned dependencies, ensuring reproducibility across different host environments.

### Build Architecture

```mermaid
graph TB
    Host["Host Environment"]
    Devtool["devtool script<br/>[tools/devtool:1-136]()"]
    Docker["Docker Engine"]
    
    Container["Development Container<br/>public.ecr.aws/firecracker/fcuvm:v93"]
    Dockerfile["Dockerfile<br/>[tools/devctr/Dockerfile:1-200]()"]
    
    RustToolchain["Rust Toolchain 1.97.0<br/>[rust-toolchain.toml:14]()"]
    CargoWorkspace["Cargo Workspace"]
    
    ReleaseScript["release.sh<br/>[tools/release.sh:1-188]()"]
    
    BuildDir["build/ directory<br/>[tools/devtool:86]()"]
    CargoTarget["cargo_target/<br/>[tools/devtool:106]()"]
    CargoRegistry["cargo_registry/<br/>[tools/devtool:98]()"]
    
    Binaries["Compiled Binaries<br/>firecracker, jailer, etc."]
    
    Host --> Devtool
    Devtool --> Docker
    Docker --> Container
    
    Dockerfile -.->|"defines"| Container
    Container --> RustToolchain
    Container --> CargoWorkspace
    
    Devtool -->|"invokes"| ReleaseScript
    ReleaseScript --> CargoWorkspace
    
    CargoWorkspace --> BuildDir
    BuildDir --> CargoTarget
    BuildDir --> CargoRegistry
    
    CargoTarget --> Binaries
```

**Sources**: [tools/devtool:1-136](), [tools/devctr/Dockerfile:1-200](), [rust-toolchain.toml:14](), [tools/release.sh:136-137]()

### Key Build Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `devtool` | [tools/devtool:1-136]() | Main build orchestration script |
| Development Container | `public.ecr.aws/firecracker/fcuvm:v93` | Isolated build environment [tools/devtool:68-76]() |
| Dockerfile | [tools/devctr/Dockerfile:1-200]() | Container image definition with multi-stage builders |
| `release.sh` | [tools/release.sh:1-188]() | Internal build script invoked for release artifact management |
| Rust Toolchain | [rust-toolchain.toml:1-17]() | Specifies Rust 1.97.0 and musl targets |

**Sources**: [tools/devtool:68-76](), [tools/devctr/Dockerfile:34](), [rust-toolchain.toml:14](), [tools/release.sh:125-132]()

---

## Build Invocation

### Basic Build Commands

The build process is typically triggered via `./devtool build`. This command manages the Docker lifecycle and executes the Rust compiler within the container.

| Option | Values | Default | Description |
|--------|--------|---------|-------------|
| `--release` | - | No | Build optimized release binaries [tools/devtool:44]() |
| `--libc` | `musl`, `gnu` | `musl` | Choose libc implementation [tools/release.sh:64]() |

**Sources**: [tools/devtool:41-46](), [tools/release.sh:63-99]()

### Build Profile Configuration

```mermaid
graph LR
    BuildCommand["devtool build"]
    
    DebugProfile["Debug Profile<br/>PROFILE=dev"]
    ReleaseProfile["Release Profile<br/>PROFILE=release"]
    
    MuslTarget["musl Target<br/>{arch}-unknown-linux-musl"]
    GnuTarget["gnu Target<br/>{arch}-unknown-linux-gnu"]
    
    DebugBinaries["build/cargo_target/<br/>{target}/debug/"]
    ReleaseBinaries["build/cargo_target/<br/>{target}/release/"]
    
    BuildCommand --> DebugProfile
    BuildCommand --> ReleaseProfile
    
    DebugProfile --> MuslTarget
    DebugProfile --> GnuTarget
    ReleaseProfile --> MuslTarget
    ReleaseProfile --> GnuTarget
    
    MuslTarget --> DebugBinaries
    MuslTarget --> ReleaseBinaries
    
    DebugBinaries --> FirecrackerBin["firecracker"]
    DebugBinaries --> JailerBin["jailer"]
    
    ReleaseBinaries --> FirecrackerRel["firecracker"]
    ReleaseBinaries --> JailerRel["jailer"]
```

**Sources**: [tools/release.sh:105-110](), [tools/release.sh:121-123](), [tools/release.sh:136-145]()

---

## Cargo Workspace Structure

Firecracker uses a Cargo workspace to manage its internal crates and tools.

### Workspace Crates and Artifacts

The `release.sh` script identifies the primary artifacts produced by the workspace.

| Crate / Artifact | Source Path | Description |
|-----------------|-------------|-------------|
| `firecracker` | `src/firecracker` | Main VMM binary |
| `jailer` | `src/jailer` | Process isolation tool (musl only) |
| `seccompiler-bin` | `src/seccompiler` | Seccomp filter compiler |
| `rebase-snap` | `src/rebase-snap` | Snapshot rebasing tool |
| `cpu-template-helper` | `src/cpu-template-helper` | CPU configuration utility |
| `snapshot-editor` | `src/snapshot-editor` | Snapshot manipulation tool |

**Sources**: [tools/release.sh:125-132](), [tools/release.sh:58]()

### Crate Compilation Logic

When building with GNU libc, the `jailer` crate is explicitly excluded because it requires static linking features provided by musl.

```bash
# From tools/release.sh:127-132
if [ "$LIBC" == "gnu" ]; then
    # Don't build jailer. See commit 3bf285c8f
    echo "Not building jailer because glibc selected instead of musl"
    CARGO_OPTS+=" --exclude jailer"
    ARTIFACTS=(firecracker seccompiler-bin rebase-snap cpu-template-helper snapshot-editor)
fi
```

**Sources**: [tools/release.sh:127-132]()

---

## Target Platforms and libc Variants

### Supported Build Targets

Firecracker supports both `x86_64` and `aarch64` architectures with a primary focus on `musl`.

| Target Triple | Architecture | libc | Linking |
|---------------|-------------|------|---------|
| `x86_64-unknown-linux-musl` | x86_64 | musl | Static/Static-PIE |
| `aarch64-unknown-linux-musl` | aarch64 | musl | Statically linked |
| `x86_64-unknown-linux-gnu` | x86_64 | glibc | Dynamic |

**Sources**: [rust-toolchain.toml:15](), [tools/release.sh:147-155]()

### Linking Verification

The release script performs a post-build check to ensure binaries are correctly linked when using the release profile.

```bash
# From tools/release.sh:150-155
binary_format=$(file $CARGO_TARGET_DIR/firecracker)
if [[ "$PROFILE" = "release"
        && "$binary_format" != *"statically linked"*
        && "$binary_format" != *"static-pie linked"* ]]; then
    die "Binary not statically linked: $binary_format"
fi
```

**Sources**: [tools/release.sh:150-155]()

---

## Development Container

The development container provides all necessary system headers and tools for cross-compilation and static linking. It is built using a multi-stage process to optimize build time and image size.

### Multi-Stage Build Architecture

The `Dockerfile` utilizes parallel builders to construct specialized components before assembling the final `devctr` image.

```mermaid
graph TD
    Base["base-image (Ubuntu 24.04)<br/>[tools/devctr/Dockerfile:34]()"]
    
    QemuBuilder["qemu-builder<br/>[tools/devctr/Dockerfile:50]()"]
    SeccompBuilder["libseccomp-builder (musl static)<br/>[tools/devctr/Dockerfile:73]()"]
    IperfBuilder["iperf3-builder (vsock)<br/>[tools/devctr/Dockerfile:95]()"]
    SecretsBuilder["git-secrets-builder<br/>[tools/devctr/Dockerfile:105]()"]
    
    AptBase["apt-base<br/>[tools/devctr/Dockerfile:113]()"]
    PyDeps["python-deps<br/>[tools/devctr/Dockerfile:181]()"]
    RustToolchain["rust-toolchain<br/>[tools/devctr/Dockerfile:192]()"]
    
    DevCtr["devctr (Final Image)<br/>[tools/devctr/Dockerfile:1-30]()"]
    
    Base --> QemuBuilder
    Base --> SeccompBuilder
    Base --> IperfBuilder
    Base --> SecretsBuilder
    Base --> AptBase
    
    AptBase --> PyDeps
    PyDeps --> RustToolchain
    
    QemuBuilder --> DevCtr
    SeccompBuilder --> DevCtr
    IperfBuilder --> DevCtr
    SecretsBuilder --> DevCtr
    RustToolchain --> DevCtr
```

**Sources**: [tools/devctr/Dockerfile:1-30](), [tools/devctr/Dockerfile:34-200]()

### Container Environment

| Component | Version | Purpose |
|-----------|---------|---------|
| Base Image | Ubuntu 24.04 | Operating system base [tools/devctr/Dockerfile:34]() |
| Rust Toolchain | 1.97.0 | Compiler and standard library [rust-toolchain.toml:14]() |
| libseccomp | v2.6.1 | Static library for seccomp support [tools/devctr/Dockerfile:74]() |
| QEMU | 8.1.1 | vhost-user-blk backend for testing [tools/devctr/Dockerfile:52]() |

**Sources**: [tools/devctr/Dockerfile:1-155](), [rust-toolchain.toml:1-17]()

---

## Artifact Management and Releases

### Release Directory Structure

When `./tools/release.sh --make-release` is executed, it organizes binaries and supporting files for distribution.

```
release-v{version}-{arch}/
├── firecracker-v{version}-{arch}
├── jailer-v{version}-{arch}
├── seccompiler-bin-v{version}-{arch}
├── seccomp-filter-v{version}-{arch}.json
├── firecracker_spec-v{version}.yaml
├── {CPU_TEMPLATE}-v{version}.json
├── LICENSE
├── NOTICE
├── THIRD-PARTY
└── SHA256SUMS
```

**Sources**: [tools/release.sh:166-188]()

### Artifact Preparation Steps

1. **Version Detection**: The script reads the version from the workspace using `cargo pkgid`. [tools/release.sh:58]()
2. **Binary Stripping**: In release mode, debug info is stripped and moved to `.debug` files using `objcopy`. [tools/release.sh:46-55]()
3. **Static Assets**: Arch-independent files like the Swagger specification (`firecracker.yaml`) and CPU templates (C3, T2, T2S, T2CL, T2A, V1N1) are copied. [tools/release.sh:178-183]()
4. **Checksumming**: A `SHA256SUMS` file is generated for all artifacts in the release directory. [tools/release.sh:187]()

**Sources**: [tools/release.sh:46-59](), [tools/release.sh:139-143](), [tools/release.sh:177-188]()

---

## Guest Artifacts (Kernels and Rootfs)

Firecracker provides scripts to build the guest kernels and root filesystems used in CI and testing.

### Kernel Build Process

The `resources/rebuild.sh` script automates building Amazon Linux kernels for microVMs. It supports various kernel versions and architectures, including generating `bzImage` for x86_64.

```mermaid
graph TD
    Config["Guest Config<br/>[resources/guest_configs/*.config]()"]
    ALRepo["Amazon Linux Repo<br/>[resources/rebuild.sh:98]()"]
    Patches["Kernel Patches<br/>[resources/rebuild.sh:144]()"]
    
    BuildAL["build_al_kernel()<br/>[resources/rebuild.sh:127]()"]
    
    Vmlinux["vmlinux binary<br/>[resources/rebuild.sh:176]()"]
    BzImage["bzImage (x86_64)<br/>[resources/rebuild.sh:178]()"]
    DebugInfo["vmlinux.debug<br/>[resources/rebuild.sh:213]()"]
    
    Config --> BuildAL
    ALRepo --> BuildAL
    Patches --> BuildAL
    BuildAL --> Vmlinux
    BuildAL --> BzImage
    BuildAL --> DebugInfo
```

**Sources**: [resources/rebuild.sh:127-189](), [resources/rebuild.sh:213-225]()

### Rootfs and Initramfs

The build system can also generate squashfs root filesystems and CPIO initramfs images.

1. **Initramfs**: Built using `busybox-static` and a custom `init` script that reports boot time via MMIO (address `0xc0000000` for x86_64, `0x40000000` for aarch64). [resources/rebuild.sh:61-96]()
2. **CI Rootfs**: Built from base Docker images (Ubuntu/AL2023) using `mksquashfs` with `zstd` compression. [resources/rebuild.sh:52-57](), [tools/functions:147-193]()
3. **SSH Setup**: The `tools/setup-ci-artifacts.sh` script injects host SSH keys into the rootfs and converts squashfs images to writable ext4 images for testing. [tools/setup-ci-artifacts.sh:14-42]()

**Sources**: [resources/rebuild.sh:61-96](), [tools/functions:147-193](), [tools/setup-ci-artifacts.sh:1-45]()

---

## Build Troubleshooting

### Common Failure Points

| Failure | Cause | Mitigation |
|---------|-------|------------|
| Static Link Check | Binary contains dynamic links in release mode | Ensure `musl-gcc` and static `libseccomp` are used [tools/release.sh:150-155]() |
| S3 Artifacts | Cannot find newest artifacts in S3 | Check AWS CLI configuration and bucket access [tools/devtool:150-168]() |
| Docker Permissions | User cannot access Docker daemon | Add user to the `docker` group [tools/devtool:181-187]() |
| Kernel Patches | Patchset version mismatch | Ensure patch directories match the kernel version [resources/rebuild.sh:144-148]() |

**Sources**: [tools/release.sh:150-155](), [tools/devtool:150-168](), [tools/devtool:181-187](), [resources/rebuild.sh:144-148]()

---

# Page: CPU Templates and Architecture Support

# CPU Templates and Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cpu_templates/cpu-template-helper.md](docs/cpu_templates/cpu-template-helper.md)
- [docs/cpu_templates/cpuid-normalization.md](docs/cpu_templates/cpuid-normalization.md)
- [src/acpi-tables/src/aml.rs](src/acpi-tables/src/aml.rs)
- [src/cpu-template-helper/src/main.rs](src/cpu-template-helper/src/main.rs)
- [src/cpu-template-helper/src/template/dump/mod.rs](src/cpu-template-helper/src/template/dump/mod.rs)
- [src/cpu-template-helper/src/template/dump/x86_64.rs](src/cpu-template-helper/src/template/dump/x86_64.rs)
- [src/cpu-template-helper/src/utils/aarch64.rs](src/cpu-template-helper/src/utils/aarch64.rs)
- [src/cpu-template-helper/src/utils/mod.rs](src/cpu-template-helper/src/utils/mod.rs)
- [src/cpu-template-helper/src/utils/x86_64.rs](src/cpu-template-helper/src/utils/x86_64.rs)
- [src/vmm/src/acpi/x86_64.rs](src/vmm/src/acpi/x86_64.rs)
- [src/vmm/src/arch/aarch64/cache_info.rs](src/vmm/src/arch/aarch64/cache_info.rs)
- [src/vmm/src/arch/x86_64/cpu_model.rs](src/vmm/src/arch/x86_64/cpu_model.rs)
- [src/vmm/src/arch/x86_64/msr.rs](src/vmm/src/arch/x86_64/msr.rs)
- [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs](src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs)
- [src/vmm/src/cpu_config/aarch64/mod.rs](src/vmm/src/cpu_config/aarch64/mod.rs)
- [src/vmm/src/cpu_config/templates.rs](src/vmm/src/cpu_config/templates.rs)
- [src/vmm/src/cpu_config/templates_serde.rs](src/vmm/src/cpu_config/templates_serde.rs)
- [src/vmm/src/cpu_config/x86_64/cpuid/amd/normalize.rs](src/vmm/src/cpu_config/x86_64/cpuid/amd/normalize.rs)
- [src/vmm/src/cpu_config/x86_64/cpuid/common.rs](src/vmm/src/cpu_config/x86_64/cpuid/common.rs)
- [src/vmm/src/cpu_config/x86_64/cpuid/intel/normalize.rs](src/vmm/src/cpu_config/x86_64/cpuid/intel/normalize.rs)
- [src/vmm/src/cpu_config/x86_64/cpuid/mod.rs](src/vmm/src/cpu_config/x86_64/cpuid/mod.rs)
- [src/vmm/src/cpu_config/x86_64/cpuid/normalize.rs](src/vmm/src/cpu_config/x86_64/cpuid/normalize.rs)
- [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs](src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs)
- [src/vmm/src/cpu_config/x86_64/mod.rs](src/vmm/src/cpu_config/x86_64/mod.rs)
- [src/vmm/src/cpu_config/x86_64/test_utils.rs](src/vmm/src/cpu_config/x86_64/test_utils.rs)
- [tests/framework/utils_cpu_templates.py](tests/framework/utils_cpu_templates.py)
- [tests/framework/utils_cpuid.py](tests/framework/utils_cpuid.py)
- [tests/integration_tests/functional/test_cpu_features_aarch64.py](tests/integration_tests/functional/test_cpu_features_aarch64.py)
- [tests/integration_tests/functional/test_cpu_features_host_vs_guest.py](tests/integration_tests/functional/test_cpu_features_host_vs_guest.py)
- [tests/integration_tests/functional/test_cpu_features_x86_64.py](tests/integration_tests/functional/test_cpu_features_x86_64.py)
- [tests/integration_tests/functional/test_cpu_template_helper.py](tests/integration_tests/functional/test_cpu_template_helper.py)
- [tests/integration_tests/functional/test_rng.py](tests/integration_tests/functional/test_rng.py)
- [tests/integration_tests/security/test_vulnerabilities.py](tests/integration_tests/security/test_vulnerabilities.py)

</details>



## Purpose and Scope

This document explains Firecracker's CPU template system, which controls the CPU features exposed to guest microVMs. CPU templates serve two primary purposes: (1) ensuring snapshot compatibility across different processor generations, and (2) selectively enabling or disabling CPU features for security, performance, or compatibility reasons. This document covers built-in template types, custom template creation, architecture-specific differences between x86_64 and aarch64, CPUID normalization, MSR configuration, and the `cpu-template-helper` tool.

For information about snapshotting and cross-instance compatibility, see [Cross-Instance and Cross-Kernel Compatibility](). For API usage of CPU templates, see [Configuration APIs]().

---

## Overview of CPU Templates

### What CPU Templates Control

CPU templates modify the CPU features and capabilities exposed to guest microVMs by manipulating:

- **x86_64**: CPUID leaves, MSRs (Model-Specific Registers), and KVM capabilities [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:119-132]().
- **aarch64**: ARM system registers, vCPU features, and KVM capabilities [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:35-48]().

Templates ensure that a microVM sees a consistent CPU feature set regardless of the underlying physical processor, enabling safe snapshot migration between different CPU models within a supported family.

### Template Types

Firecracker provides two types of CPU templates via the `CpuTemplateType` enum [src/vmm/src/cpu_config/templates.rs:57-62]():

| Template Type | Description | Use Case |
|--------------|-------------|----------|
| **Static Templates** | Pre-defined templates (C3, T2, T2CL, T2S, T2A, V1N1) | Standard configurations for common AWS instance types. |
| **Custom Templates** | User-defined JSON specifications | Advanced users requiring specific CPU feature configurations. |

Sources: [src/vmm/src/cpu_config/templates.rs:55-62](), [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:55-60]()

---

## Architecture: CPU Template System

### CPU Template Data Flow and Implementation

Title: CPU Template Data Flow and Implementation
```mermaid
graph TB
    subgraph "Configuration Phase"
        API["PUT /cpu-config"]
        Parser["GetCpuTemplate::get_cpu_template()"]
        Validator["StaticCpuTemplate::get_supported_cpu_models()"]
    end
    
    subgraph "VMM Core"
        VmResources["vmm::resources::VmResources"]
        CpuConfig["vmm::cpu_config::templates::CpuConfiguration"]
        Builder["vmm::builder::build_microvm_for_boot()"]
    end
    
    subgraph "KVM Layer - x86_64"
        CpuidNorm["vmm::cpu_config::x86_64::cpuid::normalize::Cpuid::normalize()"]
        MsrConfig["vmm::arch::x86_64::msr::MsrRange"]
    end
    
    subgraph "KVM Layer - aarch64"
        RegConfig["vmm::cpu_config::aarch64::RegisterModifier"]
        VcpuFeatures["vmm::cpu_config::aarch64::VcpuFeatures"]
    end
    
    subgraph "vCPU Initialization"
        VcpuSetup["vmm::vCPU::configure_vcpu()"]
        GuestCpu["Guest CPU Environment"]
    end
    
    API --> Parser
    Parser --> Validator
    Validator --> VmResources
    
    VmResources --> CpuConfig
    CpuConfig --> Builder
    
    Builder --> CpuidNorm
    Builder --> MsrConfig
    
    Builder --> RegConfig
    Builder --> VcpuFeatures
    
    CpuidNorm --> VcpuSetup
    MsrConfig --> VcpuSetup
    RegConfig --> VcpuSetup
    VcpuFeatures --> VcpuSetup
    
    VcpuSetup --> GuestCpu
```

**Description**: This diagram shows how CPU templates flow from API configuration through validation and into the KVM layer. The `VmmBuilder` applies templates during vCPU initialization. x86_64 uses CPUID/MSR manipulation, while aarch64 uses register and feature bit configuration.

Sources: [src/vmm/src/cpu_config/x86_64/cpuid/normalize.rs:160-188](), [src/vmm/src/cpu_config/templates.rs:50-53](), [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:22-67](), [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:19-32]()

---

## Built-in Static Templates

### Template Naming and Purpose

Static templates normalize CPU features across processor generations within specific families. For x86_64, these are defined in `StaticCpuTemplate` [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:18]():

| Template | Architecture | Target Processors | Primary Use Case |
|----------|-------------|-------------------|------------------|
| **C3** | x86_64 | Intel (Haswell, Broadwell, Skylake) | Normalize features for C3 instance family [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:46-56](). |
| **T2** | x86_64 | Intel (Haswell, Broadwell) | Normalize features for T2 instance family [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:57](). |
| **T2CL** | x86_64 | Intel Cascade Lake | T2 on Cascade Lake processors [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:59](). |
| **T2S** | x86_64 | Intel Skylake | T2 on Skylake processors [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:58](). |
| **T2A** | x86_64 | AMD Milan/Genoa | T2 equivalent for AMD [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:60](). |
| **V1N1** | aarch64 | ARM Neoverse V1/N1 | Normalize features for ARM [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:25](). |

### CPU Model Validation

Firecracker validates that the requested template is compatible with the host CPU vendor and model. For x86_64, `get_vendor_id_from_host()` is used to ensure the template matches the physical hardware [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:34-38](). The `CpuModel::get_cpu_model()` function checks for specific family/model/stepping compatibility [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:40-43]().

Sources: [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:22-67](), [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:19-32]()

---

## Custom CPU Templates

### Custom Template Structure

Custom templates allow fine-grained control over CPU features through JSON specifications. Firecracker uses `RegisterValueFilter<V>` to apply bit-mapped changes to registers, where `filter` defines which bits to modify and `value` defines their new state [src/vmm/src/cpu_config/templates.rs:159-178]().

#### x86_64 Custom Template Structure
x86_64 templates modify CPUID leaves and MSRs [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:121-132]().

```json
{
  "cpuid_modifiers": [
    {
      "leaf": "0x1",
      "subleaf": "0x0",
      "flags": 0,
      "modifiers": [
        {
          "register": "eax",
          "bitmap": "0bxxxx0000xxxx1111xxxx0000xxxx1111"
        }
      ]
    }
  ],
  "msr_modifiers": [
    {
      "addr": "0x10a",
      "bitmap": "0bxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx1"
    }
  ]
}
```

#### aarch64 Custom Template Structure
aarch64 templates modify ARM registers and vCPU features via `VcpuFeatures` [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:90-96]() and `RegisterModifier` [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:101-111]().

Sources: [src/vmm/src/cpu_config/templates.rs:159-178](), [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:121-132](), [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:35-48]()

---

## Architecture-Specific Implementation

### x86_64: CPUID and MSRs

#### CPUID Normalization
The `Cpuid::normalize` function ensures the guest sees correct topology and feature information regardless of the host's raw CPUID [src/vmm/src/cpu_config/x86_64/cpuid/normalize.rs:160-188]().

1. **Vendor ID**: Pass-through from the host via Leaf 0x0 [src/vmm/src/cpu_config/x86_64/cpuid/normalize.rs:192-205]().
2. **Feature Information (Leaf 0x1)**: Sets `Initial APIC ID`, `CLFLUSH line size`, and `Max CPUs per package` [src/vmm/src/cpu_config/x86_64/cpuid/normalize.rs:39-50]().
3. **Extended Topology (Leaf 0xB)**: Configures logical processor counts and right-shift bits for thread/core enumeration [src/vmm/src/cpu_config/x86_64/cpuid/normalize.rs:64-73]().
4. **Intel Specifics**: Includes `Deterministic Cache Parameters` (Leaf 0x4) to handle cache sharing between logical threads [src/vmm/src/cpu_config/x86_64/cpuid/intel/normalize.rs:84-156]().
5. **AMD Specifics**: Updates `TopologyExtensions` and `Cache Topology Information` (Leaf 0x8000001D/0x8000001E) [src/vmm/src/cpu_config/x86_64/cpuid/amd/normalize.rs:107-113]().

Sources: [src/vmm/src/cpu_config/x86_64/cpuid/normalize.rs:160-188](), [docs/cpu_templates/cpuid-normalization.md:12-53](), [src/vmm/src/cpu_config/x86_64/cpuid/intel/normalize.rs:84-156]()

#### MSR Configuration
Firecracker manages Model-Specific Registers to control architectural features and mitigations.

- **Serializable MSRs**: A subset of MSRs (e.g., `IA32_TSC`, `IA32_APICBASE`, `IA32_SPEC_CTRL`) are tracked for snapshot persistence [src/vmm/src/arch/x86_64/msr.rs:140-175]().
- **Architectural Capabilities**: `MSR_IA32_ARCH_CAPABILITIES` (0x10a) is used to signal hardware mitigations like `RDCL_NO` (Rogue Data Cache Load) or `MDS_NO` (Microarchitectural Data Sampling) [src/vmm/src/arch/x86_64/msr.rs:58-60](), [src/vmm/src/arch/x86_64/msr.rs:64-123]().

Sources: [src/vmm/src/arch/x86_64/msr.rs:58-60](), [src/vmm/src/arch/x86_64/msr.rs:64-123](), [src/vmm/src/arch/x86_64/msr.rs:140-175]()

### aarch64: Implementation Details

#### AWS Graviton5 Support
Firecracker supports AWS Graviton5 instances (e.g., `m9g.metal-48xl`) which utilize the ARM Neoverse V3 core [tests/integration_tests/functional/test_cpu_features_aarch64.py:32-34](). On these instances, Firecracker enables advanced features like `afp` (Alternate Floating Point) and `ecv` (Enhanced Counter Virtualization) [tests/integration_tests/functional/test_cpu_features_aarch64.py:34]().

#### Writable ID Registers
Firecracker leverages `KVM_CAP_ARM_WRITABLE_IMP_ID_REGS` on supported kernels (6.1+) to allow userspace to modify implementation-defined ARM ID registers [tests/framework/utils_cpu_templates.py:34-35](). This is crucial for the `V1N1` template, allowing a Neoverse V1 host to masquerade as a Neoverse N1 guest for software compatibility.

Sources: [tests/integration_tests/functional/test_cpu_features_aarch64.py:32-75](), [tests/framework/utils_cpu_templates.py:34-37]()

---

## The cpu-template-helper Tool

### Purpose and Capabilities
The `cpu-template-helper` binary assists in creating and verifying custom CPU templates by dumping current configurations and comparing fingerprints [src/cpu-template-helper/src/main.rs:14-34]().

Title: cpu-template-helper CLI to Internal Components
```mermaid
graph LR
    subgraph "cpu-template-helper::Command"
        Dump["Template::Dump"]
        Strip["Template::Strip"]
        Verify["Template::Verify"]
        Fingerprint["Fingerprint::Dump/Compare"]
    end

    subgraph "VMM Code Entities"
        VmmStruct["vmm::Vmm"]
        Resources["vmm::resources::VmResources"]
        Builder["vmm::builder::build_microvm_for_boot"]
    end

    Dump --> Builder
    Dump --> VmmStruct
    Verify --> Resources
    Fingerprint --> VmmStruct
```

**Key Commands**:
- **`template dump`**: Dumps guest CPU configuration (CPUID/MSRs/Regs) in the JSON custom CPU template format [src/cpu-template-helper/src/main.rs:56-66]().
- **`template strip`**: Removes common entries shared between multiple template files to create a base template [src/cpu-template-helper/src/main.rs:68-75]().
- **`fingerprint dump`**: Captures host-related info (kernel version, CPU model) and guest CPU config [src/cpu-template-helper/src/main.rs:89-100]().
- **`fingerprint compare`**: Compares two fingerprint files to detect architectural changes or regressions [src/cpu-template-helper/src/main.rs:102-119]().

Sources: [src/cpu-template-helper/src/main.rs:44-119](), [src/cpu-template-helper/src/utils/mod.rs:111-147]()

---

## Summary of Architecture Support

| Feature | x86_64 | aarch64 |
|---------|--------|---------|
| **Normalization** | CPUID Leaves 0x1, 0xB, 0x80000006, etc. [docs/cpu_templates/cpuid-normalization.md:14-27]() | System Registers & vCPU Features [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:35-48]() |
| **Control Mechanism** | MSRs & CPUID Bitmaps [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:121-132]() | vCPU Feature Bits & Reg Bitmaps [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:90-111]() |
| **Static Templates** | C3, T2, T2CL, T2S, T2A [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:45-60]() | V1N1 [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:25]() |
| **Key Instances** | m5.metal, m6i.metal, c7a.metal | m6g.metal, m7g.metal, m9g.metal [tests/framework/utils_cpuid.py:48-53]() |

Sources: [src/vmm/src/cpu_config/templates.rs:5-20](), [src/vmm/src/cpu_config/x86_64/custom_cpu_template.rs:22-67](), [src/vmm/src/cpu_config/aarch64/custom_cpu_template.rs:19-32](), [tests/framework/utils_cpuid.py:48-53]()

---

# Page: GDB Debugging, Formal Verification, and Tracing

# GDB Debugging, Formal Verification, and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/formal-verification.md](docs/formal-verification.md)
- [src/clippy-tracing/src/main.rs](src/clippy-tracing/src/main.rs)
- [src/clippy-tracing/tests/integration_tests.rs](src/clippy-tracing/tests/integration_tests.rs)
- [src/firecracker/examples/seccomp/harmless.rs](src/firecracker/examples/seccomp/harmless.rs)
- [src/firecracker/examples/seccomp/malicious.rs](src/firecracker/examples/seccomp/malicious.rs)
- [src/firecracker/tests/verify_dependencies.rs](src/firecracker/tests/verify_dependencies.rs)
- [src/vmm/benches/memory_access.rs](src/vmm/benches/memory_access.rs)
- [src/vmm/src/gdb/arch/aarch64.rs](src/vmm/src/gdb/arch/aarch64.rs)
- [src/vmm/src/gdb/arch/mod.rs](src/vmm/src/gdb/arch/mod.rs)
- [src/vmm/src/gdb/arch/x86.rs](src/vmm/src/gdb/arch/x86.rs)
- [src/vmm/src/gdb/event_loop.rs](src/vmm/src/gdb/event_loop.rs)
- [src/vmm/src/gdb/mod.rs](src/vmm/src/gdb/mod.rs)
- [src/vmm/src/gdb/target.rs](src/vmm/src/gdb/target.rs)
- [src/vmm/src/rate_limiter/mod.rs](src/vmm/src/rate_limiter/mod.rs)
- [src/vmm/src/rate_limiter/persist.rs](src/vmm/src/rate_limiter/persist.rs)
- [tests/integration_tests/test_kani.py](tests/integration_tests/test_kani.py)

</details>



This page documents the advanced debugging and verification capabilities in Firecracker, specifically the GDB remote debugging stub for guest kernel inspection, Kani-based formal verification for critical components, and instrumentation-based tracing.

## 1. GDB Remote Debugging

Firecracker supports debugging the guest kernel via the GDB remote serial protocol (RSP). This feature is gated behind the `gdb` Cargo feature and is used to step through guest code, inspect registers, and diagnose boot issues.

### 1.1 Architecture and Implementation

The GDB implementation is based on the `gdbstub` crate and provides a bridge between GDB RSP packets and the internal VMM state.

#### Key Components
*   **`FirecrackerTarget`**: The central struct implementing `gdbstub::target::Target`. It manages vCPU states, hardware breakpoints, and software breakpoints [src/vmm/src/gdb/target.rs:117-143]().
*   **`VcpuState`**: Tracks per-vCPU debug status, such as whether a vCPU is currently `paused`, has a `single_step` flag enabled, or has a pending `resume_action` [src/vmm/src/gdb/target.rs:44-58]().
*   **`gdb_thread`**: Kickstarts the debugging process by configuring KVM for debugging, binding a `UnixListener` to the `socket_addr`, and spawning the GDB event loop thread [src/vmm/src/gdb/mod.rs:35-68]().
*   **`gdb_event`**: A channel (`Receiver<usize>`) used by vCPU threads to notify the GDB thread when they have been paused due to a debug event [src/vmm/src/gdb/target.rs:127-128]().

### 1.2 Data Flow: GDB Breakpoint Handling

The following diagram illustrates how a GDB request to set a breakpoint flows from the client to the KVM layer via the `FirecrackerTarget`.

**GDB Breakpoint Setup Flow**
```mermaid
sequenceDiagram
    participant GDB as "GDB Client"
    participant Stub as "gdb_thread (event_loop)"
    participant Target as "FirecrackerTarget"
    participant VMM as "Vmm (Arc<Mutex<Vmm>>)"
    participant KVM as "KVM (VcpuFd)"

    GDB->>Stub: "Z0 (Insert SW Breakpoint)"
    Stub->>Target: "handle_sw_breakpoint()"
    Target->>VMM: "Lock VMM"
    Target->>Target: "translate_gva()"
    Target->>KVM: "set_guest_debug() (via vcpu_set_debug)"
    Target->>VMM: "Unlock VMM"
    Stub->>GDB: "OK"
```
Sources: [src/vmm/src/gdb/target.rs:117-143](), [src/vmm/src/gdb/mod.rs:35-68](), [src/vmm/src/gdb/arch/aarch64.rs:159-184]()

### 1.3 Architecture-Specific Support

Register access and address translation are architecture-dependent. On AArch64, the stub performs a manual page table walk to translate Guest Virtual Addresses (GVA) to Guest Physical Addresses (GPA) for breakpoint placement, specifically checking for 4KB page grains and `TTBR1_EL1` base registers [src/vmm/src/gdb/arch/aarch64.rs:83-156]().

| Feature | x86_64 | AArch64 |
| :--- | :--- | :--- |
| **Instruction Pointer** | `regs.rip` | `PC_REG_ID` [src/vmm/src/gdb/arch/aarch64.rs:34-51]() |
| **SW Breakpoint** | `0xCC` (INT3) | `[0, 0, 32, 212]` (BRK #0) [src/vmm/src/gdb/arch/aarch64.rs:25-31]() |
| **GVA Translation** | CR3-based walk | TTBR1_EL1-based walk [src/vmm/src/gdb/arch/aarch64.rs:83-156]() |
| **Debug Control** | `KVM_GUESTDBG_SINGLESTEP` | `KVM_GUESTDBG_SINGLESTEP` + IRQ Masking [src/vmm/src/gdb/arch/aarch64.rs:185-200]() |

Sources: [src/vmm/src/gdb/arch/aarch64.rs:1-200](), [src/vmm/src/gdb/target.rs:1-100]()

## 2. Formal Verification with Kani

Firecracker uses the **Kani Rust Verifier** to prove safety properties in critical components. Kani is a bit-precise model checker that ensures the absence of panics, overflows, and memory safety violations by exploring all possible execution paths [docs/formal-verification.md:13-22]().

### 2.1 Verification Harnesses

Verification is performed via harnesses annotated with `#[kani::proof]`. These use symbolic values (`kani::any()`) to represent a range of possible inputs rather than concrete test cases [docs/formal-verification.md:68-81](). The CI pipeline runs these harnesses with specific flags like `-Z stubbing`, `-Z function-contracts`, and `-Z restrict-vtable` to manage complexity and memory requirements [tests/integration_tests/test_kani.py:31-38]().

### 2.2 Critical Verified Components

1.  **Rate Limiter**: Verification of `TokenBucket` logic ensures that token refills do not overflow. Kani found issues where millisecond-to-nanosecond conversions could overflow `u64` for very large refill times [docs/formal-verification.md:110-117](). The `gcd` function in the rate limiter also uses Kani attributes to ensure it never returns zero and maintains mathematical properties [src/vmm/src/rate_limiter/mod.rs:25-31]().
2.  **MMDS Stack**: Kani is used for the TCP/IP stack powering the microVM Metadata Service (MMDS) to ensure safe handling of untrusted guest frames [docs/formal-verification.md:24-26]().
3.  **Memory Safety**: Proofs ensure the absence of buffer overruns and use-after-frees in components interacting directly with guest memory [docs/formal-verification.md:13-16]().

**Kani Verification Architecture**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Harness["#[kani::proof] verify_token_bucket_new"]
        Logic["TokenBucket::new()"]
        KaniAny["kani::any()"]
    end

    subgraph "Verification Engine"
        CargoKani["cargo kani --workspace"]
        Stubbing["-Z stubbing"]
        Contracts["-Z function-contracts"]
    end

    Harness --> Logic
    Harness --> KaniAny
    CargoKani --> Harness
    Stubbing -.->|Overrides functions| Logic
    Contracts -.->|Checks invariants| Logic
```
Sources: [tests/integration_tests/test_kani.py:31-39](), [docs/formal-verification.md:68-79](), [src/vmm/src/rate_limiter/mod.rs:25-40]()

## 3. Tracing, Fuzzing, and Instrumentation

Firecracker incorporates several tools for runtime observability and automated bug finding.

### 3.1 Instrumentation-based Tracing
Firecracker utilizes `clippy-tracing` and `log-instrument` to maintain observability without manual boilerplate.
*   **`clippy-tracing`**: A tool that can automatically `Fix`, `Strip`, or `Check` for the presence of `#[tracing::instrument]` (or a custom wrapper like `#[log_instrument::instrument]`) on functions across the workspace [src/clippy-tracing/src/main.rs:45-54]().
*   **`FixVisitor`**: Iterates through the AST to insert `#[log_instrument::instrument]` or `#[cfg_attr(feature = "tracing", log_instrument::instrument)]` based on configuration [src/clippy-tracing/src/main.rs:147-183]().

### 3.2 Fuzzing and Dependency Verification
*   **Fuzzing Feature**: The `fuzzing` feature flag enables deterministic behaviors required for fuzz testing, such as deterministic TCP ISNs and inline processing of virtio-balloon statistics to prevent asynchronous interference during test runs.
*   **Dependency Safety**: Firecracker includes tests to ensure dependencies do not use comparison requirements (e.g., `>=`), enforcing caret requirements for build stability [src/firecracker/tests/verify_dependencies.rs:13-43]().

### 3.3 Benchmarking and Performance Tracing
Performance critical paths, such as memory access and page faults, are tracked using `criterion` benchmarks. This allows developers to measure the overhead of features like HugePages (`Hugetlbfs2M`) on guest memory performance [src/vmm/benches/memory_access.rs:10-60]().

**Instrumentation Data Flow**
```mermaid
graph LR
    subgraph "Development Phase"
        Source["Rust Source Code"]
        ClippyTracing["clippy-tracing --action fix"]
    end

    subgraph "Runtime Phase"
        Instrumented["#[log_instrument::instrument]"]
        TracingCrate["tracing/log-instrument"]
        Output["VMM Logs/Traces"]
    end

    Source --> ClippyTracing
    ClippyTracing --> Instrumented
    Instrumented --> TracingCrate
    TracingCrate --> Output
```
Sources: [src/clippy-tracing/src/main.rs:185-200](), [src/clippy-tracing/tests/integration_tests.rs:95-101]()

Sources: [src/clippy-tracing/src/main.rs:1-100](), [tests/integration_tests/test_kani.py:1-42](), [src/vmm/benches/memory_access.rs:1-70](), [src/vmm/src/rate_limiter/mod.rs:25-40]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.mailmap](.mailmap)
- [.python-version](.python-version)
- [CHARTER.md](CHARTER.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CREDITS.md](CREDITS.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [docs/RELEASE_POLICY.md](docs/RELEASE_POLICY.md)
- [docs/api-change-runbook.md](docs/api-change-runbook.md)
- [docs/dev-machine-setup.md](docs/dev-machine-setup.md)
- [docs/images/api_change_flowchart.png](docs/images/api_change_flowchart.png)
- [tools/update-credits.sh](tools/update-credits.sh)

</details>



This document provides guidelines and instructions for contributing to the Firecracker project. It covers development environment setup, code style guidelines, testing requirements, release policies, and the pull request process to help new contributors get started effectively.

## Contribution Workflow

Firecracker uses the “fork-and-pull” development model. To contribute, follow these steps:

1.  **Fork and Branch**: Create a fork of the repository and create a branch with a meaningful name for your contribution [CONTRIBUTING.md:26-28]().
2.  **Implementation**: Develop your changes ensuring they meet all quality standards, including documentation for all public functions [CONTRIBUTING.md:29-30](), [CONTRIBUTING.md:89-90]().
3.  **Pull Request**: Create a PR against the `main` branch. Prefix the title with `[RFC]` if you are seeking high-level feedback before final implementation [CONTRIBUTING.md:31-32](), [CONTRIBUTING.md:43-52]().
4.  **Review**: Obtain at least two approvals from [maintainers](MAINTAINERS.md) [CONTRIBUTING.md:33-35](). The maintainers are a dedicated team within Amazon [MAINTAINERS.md:3-14]().
5.  **Merge**: Once approved and all CI checks pass, a maintainer will merge the PR [CONTRIBUTING.md:39-40]().

### Contribution Quality Standards

| Standard | Requirement | Reference |
| :--- | :--- | :--- |
| **Logical Changes** | Separate each logical change into its own commit. | [CONTRIBUTING.md:79-79]() |
| **Testing** | Must pass all unit, style, and integration tests. | [CONTRIBUTING.md:80-83]() |
| **Coverage** | Unit test coverage must increase the overall project code coverage. | [CONTRIBUTING.md:85-85]() |
| **Unsafe Code** | Discouraged. Requires `JUSTIFICATION` and `SAFETY` comments. | [CONTRIBUTING.md:105-116]() |
| **Error Handling** | Avoid `unwrap()`. Prefer propagating errors or using `expect()`. | [CONTRIBUTING.md:131-134]() |
| **DCO** | All commits must be signed off (`git commit -s`). | [CONTRIBUTING.md:160-165]() |
| **Commit Messages** | Max 72 characters for title and body lines. | [CONTRIBUTING.md:91-103]() |

Sources: [CONTRIBUTING.md:21-173](), [MAINTAINERS.md:1-14](), [.github/pull_request_template.md:16-34]()

## Development Environment Setup

### Using devtool

Firecracker provides a `devtool` script that creates a consistent development environment using Docker containers. This tool abstracts the complexity of managing cross-compilation toolchains and testing dependencies.

**devtool Container Architecture**

```mermaid
flowchart TB
    subgraph "Host_System"
        DevtoolBash["tools/devtool<br/>Bash orchestrator"]
        FCRootDir["FC_ROOT_DIR<br/>Repository root"]
    end
    
    subgraph "Docker_Image_DEVCTR_IMAGE"
        ImageName["public.ecr.aws/firecracker/fcuvm"]
        
        subgraph "Installed_Tools"
            RustVersion["Rust Toolchain<br/>rust-toolchain.toml"]
            Targets["x86_64/aarch64-unknown-linux-musl"]
            PyTest["pytest<br/>Integration Framework"]
        end
    end
    
    subgraph "Key_Actions"
        CheckBuild["checkbuild --all<br/>Verify all architectures"]
        CheckStyle["checkstyle<br/>Run linters"]
        Fmt["fmt<br/>Auto-format code"]
    end
    
    DevtoolBash -->|"orchestrates"| CheckBuild
    DevtoolBash -->|"orchestrates"| CheckStyle
    CheckBuild -->|"docker run"| ImageName
    CheckStyle -->|"docker run"| ImageName
    Fmt -->|"docker run"| ImageName
```

Sources: [CONTRIBUTING.md:64-75](), [docs/dev-machine-setup.md:1-10]()

### Hardware Requirements

Firecracker requires KVM for resource virtualization. Development environments must be:
*   **Bare-metal**: Such as AWS `.metal` instances (e.g., `c5.metal`) [docs/dev-machine-setup.md:64-82]().
*   **Nested Virtualization**: VMs that support nested KVM, such as GCP N1/N2 instances with nested virtualization enabled or VMware Fusion on macOS [docs/dev-machine-setup.md:18-53](), [docs/dev-machine-setup.md:113-171]().

Sources: [docs/dev-machine-setup.md:3-9](), [docs/dev-machine-setup.md:64-109]()

## Code Style and Automated Checks

Quality and style standards are enforced automatically. You can set up a git pre-commit hook to run these locally to avoid CI failures [CONTRIBUTING.md:59-68]().

### Style Enforcement and Quality Mapping

```mermaid
flowchart LR
    subgraph "Natural_Language_Policy"
        P1["Alphabetical Dependencies"]
        P2["Rust Formatting"]
        P3["License Acceptance"]
        P4["Sign-off (DCO)"]
        P5["Commit Message Format"]
    end

    subgraph "Code_Entity_Space"
        S1["devtool checkstyle"]
        S2["devtool fmt"]
        S3["PR Template Checklist"]
        S4["DCO Sign-off"]
        S5["Commit Message Rules"]
    end

    P1 -.-> S1
    P2 -.-> S2
    P3 -.-> S3
    P4 -.-> S4
    P5 -.-> S5
    
    S1 -->|"runs"| CargoSort["cargo-sort"]
    S1 -->|"runs"| Clippy["cargo clippy"]
    S2 -->|"runs"| CargoFmt["cargo fmt"]
    S4 -->|"checked by"| GitS["git commit -s"]
    S5 -->|"enforced by"| GitLint["72 char limit"]
```

### Key Style Rules
*   **Rust Formatting**: Code must be formatted using the project's rustfmt configuration [CONTRIBUTING.md:72-75]().
*   **Unsafe Usage**: Usage of `unsafe` is heavily discouraged and requires quantifiable justification (e.g., benchmarks) and a safety comment explaining why Undefined Behavior (UB) is impossible [CONTRIBUTING.md:105-116]().
*   **Panic Prevention**: Avoid `Option::unwrap` and `Result::unwrap`. Prefer propagating errors using the `?` operator or providing context with `expect()` [CONTRIBUTING.md:131-134]().
*   **Commit Signatures**: Each commit must be signed off to acknowledge the Apache 2.0 license and Developer Certificate of Origin [CONTRIBUTING.md:160-173]().

Sources: [CONTRIBUTING.md:57-173](), [.github/pull_request_template.md:21-22]()

## Release and API Policy

Firecracker follows [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) [docs/RELEASE_POLICY.md:9-12]().

### Release Lifecycle
The maintainers provide patch releases for critical bugs and security issues for [docs/RELEASE_POLICY.md:45-53]():
*   The last two `vMAJOR.MINOR` releases for up to 1 year from release date.
*   Any `vMAJOR.MINOR` release for at least 6 months from release date.
*   The latest `MINOR` for each `vMAJOR` for 1 year since release date.

### API Versioning and Deprecation
The API version is equivalent to the binary version [docs/RELEASE_POLICY.md:11-12]().

| Change Category | Version Increment | Policy |
| :--- | :--- | :--- |
| **Breaking Change** | `MAJOR` | Required for removing API elements or changing existing functionality [docs/RELEASE_POLICY.md:30-37](). |
| **New Feature** | `MINOR` | Adding new APIs or functionality in a backwards-compatible way [docs/RELEASE_POLICY.md:23-29](). |
| **Bug Fix** | `PATCH` | Backwards-compatible fixes that do not change behavior [docs/RELEASE_POLICY.md:20-22](). |
| **Deprecation** | N/A | Elements remain supported until the next `MAJOR` version [docs/RELEASE_POLICY.md:126-132](). |

### API Change Triaging
Changes are categorized as *breaking* or *non-breaking* to maintain compatibility for user-generated clients [docs/api-change-runbook.md:24-25]().

**Breaking Changes (MAJOR)**:
*   Adding a new mandatory endpoint or HTTP method [docs/api-change-runbook.md:36-36]().
*   Removing an endpoint/method [docs/api-change-runbook.md:37-37]().
*   Adding mandatory request fields/headers [docs/api-change-runbook.md:38-38]().

**Non-Breaking Changes (MINOR)**:
*   Deprecating an endpoint/field [docs/api-change-runbook.md:51-51]().
*   Adding optional request headers/fields [docs/api-change-runbook.md:53-53]().
*   Changing metrics output format [docs/api-change-runbook.md:59-59]().

### Deprecation Strategy
When changing an endpoint, Firecracker typically creates a versioned clone (e.g., appending `/v2` to the URI) and marks the old one as deprecated [docs/api-change-runbook.md:131-138](). Deprecated elements are supported until the next major version release [docs/api-change-runbook.md:74-75]().

### Developer Preview
A feature is in developer preview if marked in the roadmap or release notes [docs/RELEASE_POLICY.md:137-141](). These features should not be used in production [docs/RELEASE_POLICY.md:142-142]().

Sources: [docs/RELEASE_POLICY.md:1-142](), [docs/api-change-runbook.md:1-157](), [.github/pull_request_template.md:29-30]()

## Testing and Code Ownership

Every PR must include testing that validates the changes.

*   **Unit Tests**: Must increase overall project code coverage [CONTRIBUTING.md:85-85]().
*   **Integration Tests**: Required for any new functionality [CONTRIBUTING.md:87-87]().
*   **Architecture Support**: PRs must pass build checks on all supported architectures (x86_64 and aarch64) using `tools/devtool checkbuild --all` [ .github/pull_request_template.md:19-20]().

### Code Owners
Specific areas of the repository have designated owners for review [ .github/CODEOWNERS:1-17]():
*   **Policy and Legal Documents**: `**/*policy*.md`, `LICENSE`, `NOTICE` are owned by `@Manciukic`, `@micz010`, and `@marco-marangoni`.
*   **Security**: `SECURITY.md` and `.cargo/audit.toml` are also covered by the same owners.

Sources: [CONTRIBUTING.md:77-90](), [MAINTAINERS.md:1-14](), [.github/CODEOWNERS:1-16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [src/acpi-tables/Cargo.toml](src/acpi-tables/Cargo.toml)
- [src/clippy-tracing/Cargo.toml](src/clippy-tracing/Cargo.toml)
- [src/cpu-template-helper/Cargo.toml](src/cpu-template-helper/Cargo.toml)
- [src/firecracker/Cargo.toml](src/firecracker/Cargo.toml)
- [src/jailer/Cargo.toml](src/jailer/Cargo.toml)
- [src/log-instrument-macros/Cargo.toml](src/log-instrument-macros/Cargo.toml)
- [src/rebase-snap/Cargo.toml](src/rebase-snap/Cargo.toml)
- [src/seccompiler/Cargo.toml](src/seccompiler/Cargo.toml)
- [src/snapshot-editor/Cargo.toml](src/snapshot-editor/Cargo.toml)
- [src/utils/Cargo.toml](src/utils/Cargo.toml)
- [src/vmm/Cargo.toml](src/vmm/Cargo.toml)
- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/devices/virtio/balloon/device.rs](src/vmm/src/devices/virtio/balloon/device.rs)
- [src/vmm/src/devices/virtio/block/device.rs](src/vmm/src/devices/virtio/block/device.rs)
- [src/vmm/src/devices/virtio/block/vhost_user/device.rs](src/vmm/src/devices/virtio/block/vhost_user/device.rs)
- [src/vmm/src/devices/virtio/block/virtio/device.rs](src/vmm/src/devices/virtio/block/virtio/device.rs)
- [src/vmm/src/devices/virtio/device.rs](src/vmm/src/devices/virtio/device.rs)
- [src/vmm/src/devices/virtio/mem/device.rs](src/vmm/src/devices/virtio/mem/device.rs)
- [src/vmm/src/devices/virtio/mem/persist.rs](src/vmm/src/devices/virtio/mem/persist.rs)
- [src/vmm/src/devices/virtio/net/device.rs](src/vmm/src/devices/virtio/net/device.rs)
- [src/vmm/src/devices/virtio/pmem/device.rs](src/vmm/src/devices/virtio/pmem/device.rs)
- [src/vmm/src/devices/virtio/pmem/persist.rs](src/vmm/src/devices/virtio/pmem/persist.rs)
- [src/vmm/src/devices/virtio/rng/device.rs](src/vmm/src/devices/virtio/rng/device.rs)
- [src/vmm/src/devices/virtio/transport/mmio.rs](src/vmm/src/devices/virtio/transport/mmio.rs)
- [src/vmm/src/devices/virtio/vsock/device.rs](src/vmm/src/devices/virtio/vsock/device.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Firecracker project. It serves as a technical reference for engineers to map high-level concepts to specific Rust structs and implementation files.

## Core System Concepts

### MicroVM
The fundamental unit of isolation in Firecracker. Unlike a traditional VM, a microVM is designed for minimal overhead and fast boot times by stripping away legacy hardware emulation. In the codebase, a microVM's runtime state is primarily encapsulated by the `Vmm` struct [src/vmm/src/lib.rs:125-126]().

### VMM (Virtual Machine Monitor)
The core engine that leverages the Linux Kernel-based Virtual Machine (KVM) to run a single lightweight microVM [src/vmm/src/lib.rs:8-10]().
*   **Implementation**: `Vmm` struct in `src/vmm/src/lib.rs`.
*   **Role**: Orchestrates vCPU threads, handles API requests via `VmmAction`, and manages the `DeviceManager` [src/vmm/src/lib.rs:125-151]().

### Jailer
A security wrapper binary that sets up a restrictive execution environment for the Firecracker process. It applies `chroot`, `cgroups`, and namespaces before dropping privileges and executing the Firecracker binary [src/firecracker/Cargo.toml:1-5]().
*   **TOCTOU Fix**: Includes a fix for a Time-of-Check to Time-of-Use race in the aarch64 jailer when setting ownership of CPU cache and `MIDR_EL1` information files copied into the chroot [CHANGELOG.md:82-84]().

### API Server
An HTTP server listening on a Unix Domain Socket that allows external configuration and control of the microVM. It converts HTTP requests into `VmmAction` enums for the VMM to process [src/vmm/src/rpc_interface.rs:50-53]().

## Architectural Components

### EventManager
A wrapper around `epoll` used to handle asynchronous events from devices, the API server, and timers.
*   **Type Alias**: `type EventManager = BaseEventManager<Arc<Mutex<dyn MutEventSubscriber>>>;` [src/vmm/src/lib.rs:171-171]().
*   **Source**: The `event-manager` crate [src/vmm/src/lib.rs:33-33]().

### DeviceManager
The component responsible for managing the lifecycle and resource allocation (MMIO addresses, IRQs) for all virtual devices.
*   **Implementation**: `MMIODeviceManager` (referred to as `DeviceManager` in the builder) [src/vmm/src/builder.rs:27-30]().
*   **Resource Allocation**: Uses `ResourceAllocator` to manage the 32-bit MMIO memory space and GSIs (Global System Interrupts) [src/vmm/src/device_manager/mmio.rs:164-186]().

### Vcpu (Virtual CPU)
A thread in the host process that executes guest code. Firecracker creates one host thread per vCPU.
*   **Implementation**: `Vcpu` struct [src/vmm/src/lib.rs:167-167]().
*   **Lifecycle**: vCPUs are created and started via `KvmVm::create_vcpus` [src/vmm/src/builder.rs:179-179]().

### GuestMemory
The abstraction for the physical memory seen by the guest. Firecracker uses `vm-memory` to map host file-backed memory into the guest address space.
*   **Implementation**: `GuestMemoryMmap` [src/vmm/src/lib.rs:164-164]().
*   **Transparent Huge Pages**: A configuration option where Firecracker uses `madvise(MADV_HUGEPAGE)` to enable THP for guest memory. Guest memory must be a multiple of 2MB for this option [CHANGELOG.md:20-24]().

## Code Entity Mapping

The following diagram illustrates how high-level microVM components map to specific structs and modules within the `vmm` crate.

**MicroVM Component Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        [A] ["MicroVM Instance"]
        [B] ["Virtual CPU"]
        [C] ["Memory"]
        [D] ["Virtual Device"]
        [E] ["Control Plane"]
        [F] ["Boot Loader"]
    end

    subgraph "Code_Entity_Space_vmm_crate"
        [A1] ["struct Vmm"]
        [B1] ["struct Vcpu"]
        [C1] ["struct GuestMemoryMmap"]
        [D1] ["trait VirtioDevice"]
        [D2] ["struct MmioTransport"]
        [E1] ["enum VmmAction"]
        [E2] ["type EventManager"]
        [F1] ["mod arch::load_kernel"]
    end

    [A] --- [A1]
    [B] --- [B1]
    [C] --- [C1]
    [D] --- [D1]
    [D] --- [D2]
    [E] --- [E1]
    [E] --- [E2]
    [F] --- [F1]
```
Sources: [src/vmm/src/lib.rs:125-171](), [src/vmm/src/builder.rs:21-21](), [src/vmm/src/rpc_interface.rs:50-144]()

## Boot and Configuration Terms

### bzImage Boot
Firecracker supports booting compressed `bzImage` guest kernels on x86_64, in addition to uncompressed ELF (`vmlinux`) images. The kernel image format is detected automatically [CHANGELOG.md:29-32]().

### PVH Boot Mode
A direct boot mode for x86_64 that bypasses legacy BIOS/real-mode entry points, allowing for faster and more secure kernel initialization. Firecracker supports this via the `linux-loader` crate integration.

### PATCH /drives Live Update
An API operation that allows updating the backing file or rate limiter configuration of an existing block device while the microVM is running [src/vmm/src/rpc_interface.rs:84-86]().

### KVM_CAP_ARM_WRITABLE_IMP_ID_REGS
An aarch64 capability enabled when the host kernel offers it (Linux 6.15+). It allows custom CPU templates to modify implementation ID registers like `MIDR_EL1`, `REVIDR_EL1`, and `AIDR_EL1` [CHANGELOG.md:46-52]().

### AWS Graviton5 Support
Official support for AWS Graviton5 (m9g.metal-48xl) instances, ensuring compatibility with the latest ARM-based hardware [CHANGELOG.md:53-54]().

## Snapshot and Persistence Terms

### Snapshot
A serialized representation of the microVM state, including memory and device registers, used for fast cloning or restoration.
*   **MicrovmState**: The top-level container for all serialized state, including `VmInfo`, `KvmState`, and `DevicesState` [src/vmm/src/persist.rs:91-102]().
*   **Version**: Snapshots are versioned to ensure compatibility. The current version is `11.0.0` [src/vmm/src/persist.rs:166-166]().
*   **sync_snapshot_files**: An optional field in `PUT /snapshot/create` (default `true`) that controls whether state and memory files are `fsync`'d before the request returns [CHANGELOG.md:37-45]().
*   **huge_pages in Snapshot Load**: The `huge_pages` field in `PUT /snapshot/load` allows a restored microVM to reuse the snapshot's page configuration or select `None`, `Transparent`, or `2M` [CHANGELOG.md:33-36]().

### Diff Snapshot
A snapshot that only contains the memory pages modified (dirty) since the last snapshot. This is enabled via `track_dirty_pages` [src/vmm/src/persist.rs:189-193]().

### UFFD (Userfaultfd)
A Linux kernel feature used for lazy-loading guest memory from a snapshot. Firecracker can delegate page fault handling to an external process.
*   **Mapping**: Defined by `GuestRegionUffdMapping` [src/vmm/src/persist.rs:113-128]().

## Device-Specific Jargon

### Virtio Device Reset
Support for the guest to reset a virtio device, returning it to an uninitialized state [CHANGELOG.md:13-14]().

### Block Caching Strategies
Firecracker block devices support different host-side caching behaviors:
*   **Unsafe**: Fsync requests from the guest are ignored, providing maximum performance at the risk of data loss on host crash.
*   **Writeback**: Fsync requests are honored, ensuring data is flushed to physical storage.

### Block Device Features
*   **VIRTIO_BLK_F_BLK_SIZE**: Allows the device to report a specific block size to the guest [CHANGELOG.md:55-58]().
*   **VIRTIO_BLK_F_TOPOLOGY**: Allows the device to report physical block size and alignment to the guest [CHANGELOG.md:55-58]().

### Vsock Optimizations and Fixes
*   **Stream Draining**: The vsock device now drains the host stream fully across successive RX operations instead of one packet per event loop iteration, improving throughput by up to ~44% [CHANGELOG.md:94-103]().
*   **RX Fix after Pause/Resume**: Fixes a bug where host-to-guest delivery was suppressed after a pause/resume cycle due to the `TRANSPORT_RESET` gate being incorrectly armed [CHANGELOG.md:74-81]().

## Metrics and Logging

### emit_id
An optional metrics field that, when enabled, includes the microVM instance ID under a top-level `id` field in the metrics JSON output [CHANGELOG.md:15-18]().

### properties
An optional metrics field that allows operators to define custom key-value pairs to be emitted under a top-level `properties` field in metrics [CHANGELOG.md:15-18]().

## Data Flow: API to VMM

This diagram shows the path an external command takes from the Unix Socket to the internal VMM state.

**API Request Data Flow**
```mermaid
sequenceDiagram
    participant [U] as "Unix_Socket"
    participant [AS] as "ApiServer"
    participant [EM] as "EventManager"
    participant [V] as "Vmm"

    [U]->>[AS]: PATCH /drives/rootfs
    [AS]->>[AS]: Parse JSON to BlockDeviceUpdateConfig
    [AS]->>[EM]: Enqueue VmmAction::InsertBlockDevice
    [EM]->>[V]: vmm.handle_action(InsertBlockDevice)
    [V]->>[V]: DeviceManager::update_block_device()
    [V]-->>[AS]: Success/Failure
    [AS]-->>[U]: HTTP 204 No Content
```
Sources: [src/vmm/src/rpc_interface.rs:50-144](), [src/vmm/src/lib.rs:170-172](), [src/vmm/src/builder.rs:32-32]()

## Resource Management Table

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **Boot Source** | `BootSourceConfig` | Configures kernel path, initrd, and boot arguments [src/vmm/src/persist.rs:59-59](). |
| **Drive** | `BlockDeviceConfig` | Configuration for a backing file to be used as a virtio-blk device [src/vmm/src/rpc_interface.rs:32-32](). |
| **Rate Limiter** | `RateLimiter` | Throttles IOPS or bandwidth. Now supports per-callsite log rate limiting [CHANGELOG.md:107-115](). |
| **CPU Template** | `StaticCpuTemplate` | A collection of CPUID and MSR overrides to provide a specific CPU model to the guest [src/vmm/src/persist.rs:57-57](). |
| **VMClock** | `VmClock` | ACPI device providing snapshot safety and userspace notifications of loading snapshots [src/vmm/src/device_manager/persist.rs:16-16](). |

Sources: [src/vmm/src/rpc_interface.rs:50-144](), [src/vmm/src/persist.rs:51-62](), [CHANGELOG.md:13-115]()