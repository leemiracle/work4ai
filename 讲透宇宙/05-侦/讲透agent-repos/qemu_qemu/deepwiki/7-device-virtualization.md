<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 7 Device Virtualization · fetched 2026-11-19 -->

# Device Virtualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/spdm.rst](docs/specs/spdm.rst)
- [hw/block/virtio-blk.c](hw/block/virtio-blk.c)
- [hw/char/virtio-serial-bus.c](hw/char/virtio-serial-bus.c)
- [hw/net/virtio-net.c](hw/net/virtio-net.c)
- [hw/pci-bridge/gen_pcie_root_port.c](hw/pci-bridge/gen_pcie_root_port.c)
- [hw/pci-bridge/i82801b11.c](hw/pci-bridge/i82801b11.c)
- [hw/pci-bridge/ioh3420.c](hw/pci-bridge/ioh3420.c)
- [hw/pci-bridge/pci_bridge_dev.c](hw/pci-bridge/pci_bridge_dev.c)
- [hw/pci-bridge/pcie_pci_bridge.c](hw/pci-bridge/pcie_pci_bridge.c)
- [hw/pci-bridge/pcie_root_port.c](hw/pci-bridge/pcie_root_port.c)
- [hw/pci-bridge/xio3130_downstream.c](hw/pci-bridge/xio3130_downstream.c)
- [hw/pci-bridge/xio3130_upstream.c](hw/pci-bridge/xio3130_upstream.c)
- [hw/pci/pci.c](hw/pci/pci.c)
- [hw/pci/pci_bridge.c](hw/pci/pci_bridge.c)
- [hw/pci/pci_host.c](hw/pci/pci_host.c)
- [hw/pci/pcie.c](hw/pci/pcie.c)
- [hw/pci/pcie_aer.c](hw/pci/pcie_aer.c)
- [hw/pci/pcie_doe.c](hw/pci/pcie_doe.c)
- [hw/pci/pcie_port.c](hw/pci/pcie_port.c)
- [hw/pci/pcie_sriov.c](hw/pci/pcie_sriov.c)
- [hw/pci/shpc.c](hw/pci/shpc.c)
- [hw/pci/trace-events](hw/pci/trace-events)
- [hw/s390x/virtio-ccw.c](hw/s390x/virtio-ccw.c)
- [hw/s390x/virtio-ccw.h](hw/s390x/virtio-ccw.h)
- [hw/scsi/virtio-scsi-dataplane.c](hw/scsi/virtio-scsi-dataplane.c)
- [hw/scsi/virtio-scsi.c](hw/scsi/virtio-scsi.c)
- [hw/virtio/virtio-balloon.c](hw/virtio/virtio-balloon.c)
- [hw/virtio/virtio-blk-pci.c](hw/virtio/virtio-blk-pci.c)
- [hw/virtio/virtio-bus.c](hw/virtio/virtio-bus.c)
- [hw/virtio/virtio-mmio.c](hw/virtio/virtio-mmio.c)
- [hw/virtio/virtio-pci.c](hw/virtio/virtio-pci.c)
- [hw/virtio/virtio.c](hw/virtio/virtio.c)
- [include/hw/pci-host/dino.h](include/hw/pci-host/dino.h)
- [include/hw/pci/pci.h](include/hw/pci/pci.h)
- [include/hw/pci/pci_bridge.h](include/hw/pci/pci_bridge.h)
- [include/hw/pci/pci_bus.h](include/hw/pci/pci_bus.h)
- [include/hw/pci/pci_device.h](include/hw/pci/pci_device.h)
- [include/hw/pci/pci_host.h](include/hw/pci/pci_host.h)
- [include/hw/pci/pcie.h](include/hw/pci/pcie.h)
- [include/hw/pci/pcie_aer.h](include/hw/pci/pcie_aer.h)
- [include/hw/pci/pcie_doe.h](include/hw/pci/pcie_doe.h)
- [include/hw/pci/pcie_port.h](include/hw/pci/pcie_port.h)
- [include/hw/pci/pcie_regs.h](include/hw/pci/pcie_regs.h)
- [include/hw/pci/pcie_sriov.h](include/hw/pci/pcie_sriov.h)
- [include/hw/pci/shpc.h](include/hw/pci/shpc.h)
- [include/hw/virtio/virtio-balloon.h](include/hw/virtio/virtio-balloon.h)
- [include/hw/virtio/virtio-blk.h](include/hw/virtio/virtio-blk.h)
- [include/hw/virtio/virtio-bus.h](include/hw/virtio/virtio-bus.h)
- [include/hw/virtio/virtio-mmio.h](include/hw/virtio/virtio-mmio.h)
- [include/hw/virtio/virtio-net.h](include/hw/virtio/virtio-net.h)
- [include/hw/virtio/virtio-pci.h](include/hw/virtio/virtio-pci.h)
- [include/hw/virtio/virtio-scsi.h](include/hw/virtio/virtio-scsi.h)
- [include/hw/virtio/virtio-serial.h](include/hw/virtio/virtio-serial.h)
- [include/hw/virtio/virtio.h](include/hw/virtio/virtio.h)
- [include/standard-headers/linux/virtio_balloon.h](include/standard-headers/linux/virtio_balloon.h)

</details>



This page provides a high-level overview of device virtualization in QEMU, covering the different architectural approaches used to present virtual hardware devices to guest operating systems. Device virtualization is the mechanism by which QEMU creates and manages virtual hardware that guests interact with, spanning full device emulation, paravirtualization frameworks, direct hardware assignment, and advanced memory or peripheral buses.

As a parent page, this section introduces the core concepts and links to detailed child pages:
- [VirtIO Paravirtual Devices](#7.1) — Explain the VirtIO framework and devices including `virtio-blk`, `virtio-net`, `virtio-scsi`, `virtio-balloon`, transports (PCI, MMIO, CCW) and vhost/vhost-user/vDPA backends.
- [VFIO Device Assignment](#7.2) — Describe VFIO-based device passthrough including container/iommufd backends, IOMMU emulation (Intel/AMD), interrupt handling, migration and device lifecycle.
- [Storage and Network Device Emulation](#7.3) — Cover emulated storage controllers (IDE/AHCI, SCSI, NVMe, SD, flash) and network adapters (`e1000`/`e1000e`, `igb`, `rtl8139`, `vmxnet3`), including device models and bus interfaces.
- [USB, Audio, Serial and Peripheral Devices](#7.4) — Cover USB host controller and device emulation, audio backends and codecs, chardev backends, input devices, SPI/SSI and `9pfs` file sharing.
- [CXL and Advanced Memory Devices](#7.5) — Explain Compute Express Link (CXL) device emulation including CXL Type 3 memory devices, mailbox commands, and the CXL host bridge.
- [QOM Object Model and qdev](#7.6) — Describe the QEMU Object Model (`qom/object.c`, type registration, properties, interfaces) and the qdev device layer (qdev properties, buses, hotplug), which underpin all device emulation.

## Device Virtualization Approaches

QEMU supports three primary approaches to device virtualization, balancing performance, host-guest isolation, compatibility, and implementation complexity.

### Natural Language to Code Entity Space: Virtualization Approaches
Title: "MappingVirtualizationApproachesToCodeStructures"
```mermaid
graph TB
    Guest["Guest Operating System"]
    
    subgraph "Device Virtualization Approaches"
        Emulated["Emulated Devices<br/>Full hardware emulation"]
        Paravirt["Paravirtual Devices<br/>VirtIO framework"]
        Passthrough["Device Assignment<br/>VFIO passthrough"]
    end
    
    subgraph "QEMU Device Models"
        EmulatedImpl["Legacy Device Emulation<br/>e1000, AHCI, NVMe<br/>hw/net/, hw/block/"]
        VirtIOImpl["VirtIO Devices<br/>hw/virtio/virtio.c<br/>VirtIODevice"]
        VFIOImpl["VFIO Infrastructure<br/>hw/vfio/pci.c<br/>VFIOPCIDevice"]
    end
    
    subgraph "Hardware/Host"
        VirtualHW["Virtual Hardware Registers"]
        HostKernel["Host Kernel VirtIO Backend<br/>hw/virtio/vhost.c / hw/virtio/vhost-user.c"]
        PhysicalHW["Physical Hardware<br/>via IOMMU"]
    end
    
    Guest --> Emulated
    Guest --> Paravirt
    Guest --> Passthrough
    
    Emulated --> EmulatedImpl
    Paravirt --> VirtIOImpl
    Passthrough --> VFIOImpl
    
    EmulatedImpl --> VirtualHW
    VirtIOImpl --> HostKernel
    VFIOImpl --> PhysicalHW
```
Sources: [hw/virtio/virtio.c:161-202](), [include/hw/virtio/virtio.h:148-213]()

### Emulated Devices
Emulated devices provide complete software implementations of standard physical hardware (such as legacy storage controllers or network cards). They allow unmodified guest operating systems to run using standard, vendor-provided drivers. Emulated devices rely heavily on the QEMU Object Model (QOM) and the `qdev` subsystem for initialization, state management, and register-level I/O dispatch.

For details, see [Storage and Network Device Emulation](#7.3), [USB, Audio, Serial and Peripheral Devices](#7.4), and [CXL and Advanced Memory Devices](#7.5).

### Paravirtual Devices (VirtIO)
Paravirtual devices bypass full hardware emulation by utilizing a standardized, virtualization-aware communication layer known as VirtIO. Guest drivers cooperate directly with QEMU via shared memory rings called `VirtQueue` [hw/virtio/virtio.c:123-159]() managed by the core `VirtIODevice` structure [include/hw/virtio/virtio.h:148-213](). This design minimizes overhead and maximizes throughput for storage, networking, and ballooning.

For details, see [VirtIO Paravirtual Devices](#7.1).

### Device Assignment (VFIO)
Device assignment enables a guest operating system to take direct control of a physical host device (such as a GPU or network adapter) via the kernel's VFIO framework. QEMU configures IOMMU address spaces and manages device lifecycle events, while direct memory and interrupt paths bypass host user-space emulation entirely.

For details, see [VFIO Device Assignment](#7.2).

## Device Discovery and Transports

Guests discover available virtual devices through platform-specific enumeration buses and firmware configuration tables (such as ACPI tables or device trees). VirtIO devices, in particular, decouple device logic from the physical transport layer.

### Natural Language to Code Entity Space: Transport Layering
Title: "MappingGuestDiscoveryToTransportProxies"
```mermaid
graph LR
    subgraph "Bus & Transport Space"
        VPCI["VirtIOPCIProxy<br/>hw/virtio/virtio-pci.c"]
        VCCW["VirtioCcwDevice<br/>hw/s390x/virtio-ccw.c"]
        VMMIO["VirtIOMMIOProxy<br/>hw/virtio/virtio-mmio.c"]
    end
    
    subgraph "Core Entity Space"
        VBus["VirtioBusState<br/>hw/virtio/virtio-bus.c"]
        VDev["VirtIODevice<br/>hw/virtio/virtio.c"]
        VFIODev["VFIOPCIDevice<br/>hw/vfio/pci.c"]
    end
    
    Guest_OS["Guest OS"] -- "PCI Probe" --> VPCI
    Guest_OS -- "CCW I/O" --> VCCW
    VPCI -- "virtio_pci_bus_new()" --> VBus
    VCCW -- "virtio_ccw_bus_new()" --> VBus
    VBus -- "virtio_bus_get_device()" --> VDev
    Guest_OS -- "PCI Probe" --> VFIODev
```
Sources: [hw/virtio/virtio-pci.c:54-55](), [hw/s390x/virtio-ccw.c:126-128]()

The primary transport mechanisms include:
- **PCI / PCIe**: The standard transport used across x86 and ARM architectures, implemented via `VirtIOPCIProxy` [hw/virtio/virtio-pci.c:60-71]() and standard PCI configuration spaces [hw/pci/pci.c:87-110]().
- **CCW**: Channel Command Word architecture utilized on s390x mainframes, managed via `VirtioCcwDevice` [hw/s390x/virtio-ccw.c:43-54]().
- **MMIO**: Memory-mapped I/O bindings tailored for embedded and ARM virt platforms.

For details, see [VirtIO Paravirtual Devices](#7.1) and [QOM Object Model and qdev](#7.6).

## Interrupt Handling and Acceleration

High-performance device virtualization requires low-latency signaling paths between the guest, QEMU, and host acceleration backends (such as KVM).

| Mechanism | Description | Code Reference |
|-----------|-------------|----------------|
| **EventNotifier** | Used to signal events between host and guest using `eventfd` descriptors. | [hw/virtio/virtio.c:155-156]() |
| **KVM Irqfd** | Direct kernel-to-kernel interrupt injection path bypassing user-space exits. | [hw/pci/pci.c:146-156]() |
| **vhost / vDPA** | Offloads the VirtIO data plane to the host kernel or dedicated hardware accelerators. | [hw/virtio/virtio.c:27-28]() |

Sources: [hw/virtio/virtio.c:27-28](), [hw/virtio/virtio.c:155-156](), [hw/pci/pci.c:146-156]()

## Live Migration Support

Virtual devices must actively participate during live migration to ensure that runtime state, transaction queues, and device configurations are successfully transferred to the target host. 

- **VirtIO State Serialization**: Transport layers serialize their proxy state and queues using `VMStateDescription` structures (e.g., `vmstate_virtio_pci` [hw/virtio/virtio-pci.c:169-180]()), while core device states are restored via the VirtIO core framework.
- **VFIO Migration**: Hardware passthrough devices rely on vendor driver capabilities and specific migration state machine states to save and restore device contexts.

Sources: [hw/virtio/virtio-pci.c:169-180]()

---

