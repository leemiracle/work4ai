<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 4 Core Components · fetched 2026-11-16 -->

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

