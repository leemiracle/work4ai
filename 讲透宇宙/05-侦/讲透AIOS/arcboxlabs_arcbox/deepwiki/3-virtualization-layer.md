<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 3 Virtualization Layer · fetched 2026-11-16 -->

# Virtualization Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guest/arcbox-agent/src/agent/linux/btrfs.rs](guest/arcbox-agent/src/agent/linux/btrfs.rs)
- [virt/arcbox-hv/Cargo.toml](virt/arcbox-hv/Cargo.toml)
- [virt/arcbox-hv/src/error.rs](virt/arcbox-hv/src/error.rs)
- [virt/arcbox-hv/src/exit.rs](virt/arcbox-hv/src/exit.rs)
- [virt/arcbox-hv/src/ffi.rs](virt/arcbox-hv/src/ffi.rs)
- [virt/arcbox-hv/src/gic.rs](virt/arcbox-hv/src/gic.rs)
- [virt/arcbox-hv/src/lib.rs](virt/arcbox-hv/src/lib.rs)
- [virt/arcbox-hv/src/memory.rs](virt/arcbox-hv/src/memory.rs)
- [virt/arcbox-hv/src/vcpu.rs](virt/arcbox-hv/src/vcpu.rs)
- [virt/arcbox-hv/src/vm.rs](virt/arcbox-hv/src/vm.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs](virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs](virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs](virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs)
- [virt/arcbox-vmm/src/vmm/mod.rs](virt/arcbox-vmm/src/vmm/mod.rs)
- [virt/arcbox-vz/AGENTS.md](virt/arcbox-vz/AGENTS.md)
- [virt/arcbox-vz/examples/macos_install.rs](virt/arcbox-vz/examples/macos_install.rs)
- [virt/arcbox-vz/examples/macos_latest_url.rs](virt/arcbox-vz/examples/macos_latest_url.rs)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Errors.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Errors.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Exports.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Exports.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Installer.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Installer.swift)
- [virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Lifecycle.swift](virt/arcbox-vz/shim/Sources/ArcBoxVZShim/Lifecycle.swift)
- [virt/arcbox-vz/src/configuration/mac.rs](virt/arcbox-vz/src/configuration/mac.rs)
- [virt/arcbox-vz/src/configuration/vm_config.rs](virt/arcbox-vz/src/configuration/vm_config.rs)
- [virt/arcbox-vz/src/restore.rs](virt/arcbox-vz/src/restore.rs)
- [virt/arcbox-vz/src/shim_ffi.rs](virt/arcbox-vz/src/shim_ffi.rs)
- [virt/arcbox-vz/src/vm.rs](virt/arcbox-vz/src/vm.rs)

</details>



The ArcBox Virtualization Layer is a multi-platform stack responsible for the lifecycle, execution, and hardware emulation of virtual machines. It abstracts the underlying host hypervisor (Apple's **Virtualization.framework** or **Hypervisor.framework** on macOS and **KVM** on Linux) into a unified interface.

The stack is divided into three primary functional areas:
1.  **Low-Level Bindings**: `arcbox-vz` (Swift/Rust hybrid for Virtualization.framework) [virt/arcbox-vz/src/lib.rs:1-10]() and `arcbox-hv` (Direct Hypervisor.framework bindings) [virt/arcbox-hv/src/lib.rs:1-6]().
2.  **`arcbox-vmm`**: The high-level orchestrator that manages VM state, device attachment, and platform-specific initialization [virt/arcbox-vmm/src/vmm/mod.rs:3-8]().
3.  **VirtIO Emulation**: A collection of emulated devices (Block, Net, FS, Console) following the VirtIO specification, integrated into the VMM [virt/arcbox-vmm/src/vmm/mod.rs:75-80]().

### System Architecture & Code Entities

The following diagram maps the virtualization concepts to their corresponding implementations in the codebase.

**Virtualization Entity Mapping**
```mermaid
graph TD
    subgraph "arcbox-vmm (Orchestration)"
        VMM["Vmm [virt/arcbox-vmm/src/vmm/mod.rs]"]
        DevMgr["DeviceManager [virt/arcbox-vmm/src/device.rs]"]
    end

    subgraph "arcbox-vz (macOS Managed)"
        VZVM["VirtualMachine [virt/arcbox-vz/src/vm.rs]"]
        VZConfig["VirtualMachineConfiguration [virt/arcbox-vz/src/configuration/vm_config.rs]"]
        Shim["ArcBoxVZShim [virt/arcbox-vz/src/shim_ffi.rs]"]
    end

    subgraph "arcbox-hv (macOS Custom)"
        HVVM["HvVm [virt/arcbox-hv/src/vm.rs]"]
        HVVcpu["HvVcpu [virt/arcbox-hv/src/vcpu.rs]"]
        GIC["Gic [virt/arcbox-hv/src/gic.rs]"]
    end

    VMM -->|Uses| VZVM
    VMM -->|Uses| HVVM
    VZVM -->|Calls| Shim
    HVVM -->|Manages| HVVcpu
    VMM -->|Attaches| DevMgr
```
**Sources:** [virt/arcbox-vmm/src/vmm/mod.rs:63-90](), [virt/arcbox-vz/src/vm.rs:65-68](), [virt/arcbox-hv/src/lib.rs:21-24]()

---

### Hypervisor Abstraction

ArcBox supports two distinct execution modes on macOS and a standard KVM path on Linux.

*   **macOS Managed (`arcbox-vz`)**: Wraps Apple's `Virtualization.framework` using a Swift shim (`ArcBoxVZShim`) to handle complex ObjC/Swift lifecycles safely from Rust [virt/arcbox-vz/src/shim_ffi.rs:1-9](). It provides high-level abstractions for `VZVirtualMachine` [virt/arcbox-vz/src/vm.rs:65-68]() and configuration [virt/arcbox-vz/src/configuration/vm_config.rs:19-29]().
*   **macOS Custom (`arcbox-hv`)**: Provides direct `Hypervisor.framework` bindings for ARM64 [virt/arcbox-hv/src/lib.rs:1-7](). This allows ArcBox to implement a custom VMM loop with manual vCPU execution [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:162-170]() and GICv3 interrupt injection [virt/arcbox-hv/src/gic.rs:12-15]().
*   **Linux (KVM)**: Uses the standard KVM interface for manual VM construction, implemented in the VMM's Linux backend [virt/arcbox-vmm/src/vmm/mod.rs:28-29]().

For details, see [Hypervisor Abstraction (arcbox-vz & arcbox-hv)](#3.1).

---

### Virtual Machine Monitor (VMM)

The `Vmm` struct manages the complete lifecycle of a virtual machine, including vCPUs, memory, and devices [virt/arcbox-vmm/src/vmm/mod.rs:40-43](). It supports platform-specific initialization paths:
*   **`darwin`**: Managed execution via `arcbox-vz` [virt/arcbox-vmm/src/vmm/mod.rs:24-25]().
*   **`darwin_hv`**: Custom execution using `Hypervisor.framework` [virt/arcbox-vmm/src/vmm/mod.rs:26-27]().
*   **`linux`**: KVM-based execution [virt/arcbox-vmm/src/vmm/mod.rs:28-29]().

The VMM coordinates device discovery via FDT (Flattened Device Tree) for manual backends [virt/arcbox-vmm/src/vmm/darwin_hv/mod.rs:129-139]() and dispatches MMIO traps to the `DeviceManager` [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:6-7]().

For details, see [Virtual Machine Monitor (arcbox-vmm)](#3.2).

---

### VirtIO Devices & VirtioFS

ArcBox utilizes VirtIO for high-performance I/O. On macOS Managed mode, these are provided by the framework [virt/arcbox-vz/src/configuration/vm_config.rs:3-7](). In custom modes, ArcBox provides its own emulations.

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Storage** | `StorageDeviceConfiguration` | Disk image attachments (Raw/IPSW) [virt/arcbox-vz/src/configuration/vm_config.rs:119-123](). |
| **Network** | `NetworkDeviceConfiguration` | NAT or FileHandle (socketpair) attachments [virt/arcbox-vz/src/shim_ffi.rs:77-87](). |
| **File System** | `VirtioFileSystemDeviceConfiguration` | VirtioFS shares for host directories and Rosetta [virt/arcbox-vz/src/configuration/vm_config.rs:161-167](). |
| **Balloon** | `MemoryBalloonDeviceConfiguration` | Dynamic memory reclamation [virt/arcbox-vz/src/configuration/vm_config.rs:175-181](). |

**HVC Fast-Path Block I/O**
In the custom `darwin_hv` path, ArcBox implements a vendor-specific HVC (Hypervisor Call) mechanism to bypass VirtIO queue overhead for block I/O.

```mermaid
sequenceDiagram
    participant G as Guest Driver
    participant V as Vmm [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs]
    participant H as HvcBlk [virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs]
    participant F as Host Filesystem

    G->>V: HVC ARCBOX_HVC_BLK_READ
    V->>H: handle_hvc_blk_io(is_write: false)
    H->>H: Translate GPA to Host Pointer
    H->>F: libc::pread(raw_fd, host_ptr, ...)
    F-->>H: Bytes Read
    H-->>V: Return bytes in X0
    V-->>G: Resume Guest
```
**Sources:** [virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs:13-39](), [virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs:14-17]()

For details, see [VirtIO Devices & VirtioFS](#3.3).

---

### Memory Management & Ballooning

ArcBox uses `MemoryBalloonDevice` to dynamically adjust guest memory [virt/arcbox-vz/src/device/mod.rs](). The agent inside the guest manages Btrfs subvolumes for persistent data (`@docker`, `@containerd`, etc.) on the primary data volume [guest/arcbox-agent/src/agent/linux/btrfs.rs:3-7](). It performs safety checks to ensure the block device size matches the filesystem to prevent corruption during engine switches [guest/arcbox-agent/src/agent/linux/btrfs.rs:71-85]().

**Sources:**
* `virt/arcbox-vmm/src/vmm/mod.rs`
* `virt/arcbox-vz/src/vm.rs`
* `virt/arcbox-hv/src/lib.rs`
* `virt/arcbox-vmm/src/vmm/darwin_hv/vcpu_loop.rs`
* `virt/arcbox-vmm/src/vmm/darwin_hv/hvc_blk.rs`
* `guest/arcbox-agent/src/agent/linux/btrfs.rs`

---

