<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 2 Project Structure · fetched 2026-11-16 -->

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

