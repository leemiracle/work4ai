<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 12 Platform Support · fetched 2026-11-16 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/rosetta.rs](crates/smolvm-agent/src/rosetta.rs)
- [src/platform/linux.rs](src/platform/linux.rs)
- [src/platform/macos.rs](src/platform/macos.rs)
- [src/platform/traits.rs](src/platform/traits.rs)
- [src/vm/rosetta.rs](src/vm/rosetta.rs)

</details>



smolvm provides cross-platform virtualization by abstracting over host-specific hypervisors and filesystem behaviors. While the core control plane and guest protocol remain unified across operating systems, the low-level VMM invocation and resource management diverge to handle the unique requirements of macOS (`Hypervisor.framework`), Linux (`KVM`), and Windows (`WHP`).

For a deeper dive into platform-specific configurations, permissions, and sandbox hardening, see [macOS, Linux and Windows Host Specifics](#12.1). For details on pre-compiled shared objects and submodule provenance tracking, see [Bundled Native Libraries and Provenance](#12.2).

Sources: [src/platform/traits.rs:1-91](), [src/platform/macos.rs:1-135](), [src/platform/linux.rs:1-156]()

## Platform Abstraction Layer

The codebase uses a trait-based abstraction to handle platform differences cleanly. The `VmExecutor` trait defines how execution commands and environment mounts are prepared, while `RosettaSupport` handles architecture translation on Apple Silicon.

### Key Abstraction Entities

| Entity | Role | File |
|:---|:---|:---|
| `VmExecutor` | Trait for building execution commands and defining search paths. | [src/platform/traits.rs:17-63]() |
| `RosettaSupport` | Trait for detecting and configuring x86_64 emulation. | [src/platform/traits.rs:70-91]() |
| `MacOsExecutor` | macOS implementation; handles manual virtiofs mounting. | [src/platform/macos.rs:20-88]() |
| `LinuxExecutor` | Linux implementation; relies on kernel auto-mounting. | [src/platform/linux.rs:78-135]() |

Sources: [src/platform/traits.rs:1-91](), [src/platform/macos.rs:1-135](), [src/platform/linux.rs:1-156]()

### System-to-Code Mapping: VM Launch Prep

The following diagram illustrates how the `VmExecutor` trait bridges natural platform requirements to specific code entities.

**Diagram: Platform Execution Bridge**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A[""Mount host folders on macOS""]
        B[""Run x86 on Apple Silicon""]
        C[""Access KVM on Linux""]
    end

    subgraph "Code_Entity_Space"
        D[""MacOsExecutor::build_exec_command""]
        E[""write_mount_script""]
        F[""MacOsRosetta::is_available""]
        G[""check_kvm_available""]
        H[""LinuxExecutor::build_exec_command""]
    end

    A --> D
    D --> E
    B --> F
    C --> G
    C --> H
```
Sources: [src/platform/traits.rs:40-46](), [src/platform/macos.rs:22-33](), [src/platform/linux.rs:23-25]()

---

## Host Specifics Overview

Host environments require distinct initialization sequences, hypervisor bindings, and permission setups. 

- **macOS**: Utilizes Apple's `Hypervisor.framework` via `libkrun`. Because the macOS guest kernel does not auto-mount virtiofs devices, `MacOsExecutor` generates a mount helper script [src/platform/macos.rs:23-40](). It also supports running x86_64 Linux containers on Apple Silicon via Rosetta 2 translation (`MacOsRosetta`) [src/vm/rosetta.rs:1-4](), and leverages APFS `clonefile` for rapid zero-copy storage provisioning.
- **Linux**: Utilizes kernel-based virtualization (`KVM`). The host implementation verifies `/dev/kvm` read/write permissions [src/platform/linux.rs:26-41](), applies Seccomp-BPF and Landlock security sandboxing, and relies on kernel auto-mounting for virtiofs [src/platform/linux.rs:81-91]().
- **Windows**: Utilizes the Windows Hypervisor Platform (`WHP`) and manages DLL resolution dynamically to load `krun.dll` [lib/windows-x86_64/krun.dll:1-3]().

For detailed coverage of hypervisor setup, host permissions, cgroups, idmapped mounts, and wrapper scripts, see [macOS, Linux and Windows Host Specifics](#12.1).

Sources: [src/platform/macos.rs:20-63](), [src/platform/linux.rs:26-91](), [src/vm/rosetta.rs:1-4]()

---

## Bundled Native Libraries and Provenance

smolvm packages pre-compiled native shared objects (`libkrun`, `libkrunfw`, MoltenVK, libepoxy, virglrenderer) across target architectures to streamline installation and deployment. 

The exact source commits of `libkrun` and `libkrunfw` are recorded in `.provenance` stamping files alongside binaries in the `lib/` directory. Continuous integration workflows verify these artifacts against pinned submodules to ensure binary reproducibility and platform stability.

For details on the `lib/` layout, Git LFS tracking, provenance scripts, and compilation workflows, see [Bundled Native Libraries and Provenance](#12.2).

Sources: [src/platform/traits.rs:1-91]()

---

## Command Preparation Data Flow

The following diagram shows how `build_exec_command` transforms a user request into platform-specific arguments for the VMM backend.

**Diagram: Command Preparation Data Flow**
```mermaid
graph LR
    subgraph "Input"
        CMD[""User Command (VecString)""]
        MNT[""Mounts (VecTagPath)""]
    end

    subgraph "Trait_VmExecutor"
        direction TB
        MAC[""MacOsExecutor""]
        LIN[""LinuxExecutor""]
    end

    subgraph "Output_FFI_Ready"
        EP[""exec_path (CString)""]
        AV[""argv (const_char_ptr)""]
    end

    CMD & MNT --> MAC
    CMD & MNT --> LIN
    
    MAC -- "GeneratesMountScript" --> EP
    LIN -- "DirectBinaryPath" --> EP
    MAC & LIN --> AV
```
Sources: [src/platform/traits.rs:40-46](), [src/platform/macos.rs:40-63](), [src/platform/linux.rs:100-114]()

---

## Summary Table: Platform Differences

| Feature | macOS (ARM64/x86_64) | Linux (ARM64/x86_64) | Windows (x86_64) |
|:---|:---|:---|:---|
| **Hypervisor** | Hypervisor.framework | KVM | WHP |
| **Virtiofs** | Manual via `write_mount_script` | Kernel Auto-mount | DLL/Library Path dependent |
| **Emulation** | Rosetta 2 (`MacOsRosetta`) | N/A | N/A |
| **Dylib Ext** | `.dylib` [src/platform/macos.rs:76-78]() | `.so` [src/platform/linux.rs:121-123]() | `.dll` |
| **Search Paths** | Homebrew/Local [src/platform/macos.rs:80-87]() | System Libs [src/platform/linux.rs:125-134]() | `krun.dll` location |
| **GPU Acceleration** | MoltenVK/virglrenderer | Native KVM/VirGL | N/A |

Sources: [src/platform/macos.rs:65-87](), [src/platform/linux.rs:117-134](), [src/platform/traits.rs:52-62]()

---

