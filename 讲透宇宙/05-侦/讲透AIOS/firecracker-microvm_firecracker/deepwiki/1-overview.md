<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 1 Overview · fetched 2026-11-16 -->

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

