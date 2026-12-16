<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 6 Machine Models · fetched 2026-11-16 -->

# Machine Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/core/machine.c](hw/core/machine.c)
- [hw/i386/pc.c](hw/i386/pc.c)
- [hw/i386/pc_piix.c](hw/i386/pc_piix.c)
- [hw/i386/pc_q35.c](hw/i386/pc_q35.c)
- [hw/intc/xics.c](hw/intc/xics.c)
- [hw/intc/xics_kvm.c](hw/intc/xics_kvm.c)
- [hw/intc/xics_spapr.c](hw/intc/xics_spapr.c)
- [hw/mem/pc-dimm.c](hw/mem/pc-dimm.c)
- [hw/pci-host/pam.c](hw/pci-host/pam.c)
- [hw/pci-host/piix.c](hw/pci-host/piix.c)
- [hw/pci-host/q35.c](hw/pci-host/q35.c)
- [hw/pci/pcie_host.c](hw/pci/pcie_host.c)
- [hw/ppc/spapr.c](hw/ppc/spapr.c)
- [hw/ppc/spapr_cpu_core.c](hw/ppc/spapr_cpu_core.c)
- [hw/ppc/spapr_events.c](hw/ppc/spapr_events.c)
- [hw/ppc/spapr_hcall.c](hw/ppc/spapr_hcall.c)
- [hw/ppc/spapr_iommu.c](hw/ppc/spapr_iommu.c)
- [hw/ppc/spapr_pci.c](hw/ppc/spapr_pci.c)
- [hw/ppc/spapr_pci_vfio.c](hw/ppc/spapr_pci_vfio.c)
- [hw/ppc/spapr_rtas.c](hw/ppc/spapr_rtas.c)
- [hw/ppc/spapr_vio.c](hw/ppc/spapr_vio.c)
- [include/hw/boards.h](include/hw/boards.h)
- [include/hw/i386/pc.h](include/hw/i386/pc.h)
- [include/hw/mem/pc-dimm.h](include/hw/mem/pc-dimm.h)
- [include/hw/pci-host/pam.h](include/hw/pci-host/pam.h)
- [include/hw/pci-host/q35.h](include/hw/pci-host/q35.h)
- [include/hw/pci-host/spapr.h](include/hw/pci-host/spapr.h)
- [include/hw/pci/pcie_host.h](include/hw/pci/pcie_host.h)
- [include/hw/ppc/spapr.h](include/hw/ppc/spapr.h)
- [include/hw/ppc/spapr_cpu_core.h](include/hw/ppc/spapr_cpu_core.h)
- [include/hw/ppc/spapr_vio.h](include/hw/ppc/spapr_vio.h)
- [include/hw/ppc/xics.h](include/hw/ppc/xics.h)
- [include/sysemu/numa.h](include/sysemu/numa.h)
- [numa.c](numa.c)
- [stubs/qmp_pc_dimm_device_list.c](stubs/qmp_pc_dimm_device_list.c)

</details>



## Introduction and Purpose

This page documents the machine models in QEMU/PANDA, explaining their architecture, configuration, and relationship to the greater emulation system. Machine models provide complete hardware system emulation, defining the virtual hardware architecture presented to guest operating systems. For information about specific CPU models, see [CPU Emulation](#4).

## Overview of Machine Models

Machine models in QEMU/PANDA represent complete virtual computer systems with various components such as CPUs, memory, buses, and peripherals. Each machine model is implemented as a class derived from `MachineClass` with a corresponding runtime state structure.

### Machine Class Hierarchy

```mermaid
classDiagram
    ObjectClass <|-- MachineClass
    MachineClass <|-- PCMachineClass
    MachineClass <|-- sPAPRMachineClass
    
    class MachineClass {
        +char* family
        +char* name
        +char* desc
        +void init(MachineState*)
        +void reset()
        +int max_cpus
        +ram_addr_t default_ram_size
    }
    
    class PCMachineClass {
        +bool pci_enabled
        +bool kvmclock_enabled
        +unsigned acpi_data_size
        +bool gigabyte_align
    }
    
    class sPAPRMachineClass {
        +bool dr_lmb_enabled
        +bool use_ohci_by_default
        +char* tcg_default_cpu
    }
```

Sources: [include/hw/boards.h:99-154](). [include/hw/i386/pc.h:117-154](). [include/hw/ppc/spapr.h:23-48]().

### Machine State Structure

```mermaid
classDiagram
    Object <|-- MachineState
    MachineState <|-- PCMachineState
    MachineState <|-- sPAPRMachineState
    
    class MachineState {
        +char* accel
        +ram_addr_t ram_size
        +ram_addr_t maxram_size
        +char* kernel_filename
        +char* kernel_cmdline
        +char* initrd_filename
        +char* cpu_model
        +CPUArchIdList* possible_cpus
    }
    
    class PCMachineState {
        +MemoryHotplugState hotplug_memory
        +HotplugHandler* acpi_dev
        +ram_addr_t below_4g_mem_size
        +ram_addr_t above_4g_mem_size
        +PCIBus* bus
    }
    
    class sPAPRMachineState {
        +VIOsPAPRBus* vio_bus
        +uint32_t htab_shift
        +hwaddr rma_size
        +MemoryHotplugState hotplug_memory
        +uint32_t nr_servers
        +ICPState* icps
    }
```

Sources: [include/hw/boards.h:149-189](). [include/hw/i386/pc.h:41-85](). [include/hw/ppc/spapr.h:50-100]().

## Supported Machine Types

QEMU/PANDA supports several machine architectures, each implementing hardware specific to a particular platform.

### PC-based Machines

PC machines emulate standard x86 PC hardware platforms. There are two main variations:

1. **i440FX-based PC** (`pc-i440fx-*`): Classic PC architecture with i440FX northbridge and PIIX southbridge
2. **Q35-based PC** (`pc-q35-*`): Modern PC with Q35 MCH (Memory Controller Hub) and ICH9 southbridge

```mermaid
graph TD
    subgraph "PC Machine Architecture"
        PCMachine["PC Machine State"]
        CPUs["x86 CPUs"]
        MemCtrl["Memory Controller (i440FX/Q35)"]
        PCI["PCI Bus"]
        ISA["ISA Bus"]
        
        PCMachine --> CPUs
        PCMachine --> MemCtrl
        MemCtrl --> PCI
        PCI --> ISA
        
        PCI --> PCI_Devices["PCI Devices:
        - VGA
        - Network
        - Storage
        - etc."]
        
        ISA --> ISA_Devices["ISA Devices:
        - Serial
        - Parallel
        - RTC
        - etc."]
    end
```

Sources: [hw/i386/pc_piix.c:65-303](). [hw/i386/pc_q35.c:55-277]().

### PowerPC pSeries (sPAPR)

The sPAPR machine emulates IBM POWER hardware running logical partitions (LPARs) based on the sPAPR (Simplified PAPR) specification.

```mermaid
graph TD
    subgraph "sPAPR Machine Architecture"
        sPAPR["sPAPR Machine State"]
        PowerCPUs["PowerPC CPUs"]
        XICS["XICS Interrupt Controller"]
        VIO["VIO Bus (Virtual I/O)"]
        
        sPAPR --> PowerCPUs
        sPAPR --> XICS
        sPAPR --> VIO
        
        sPAPR --> PHBs["PCI Host Bridges (PHBs)"]
        PHBs --> PCIBus["PCI Buses"]
        PCIBus --> PCIDevs["PCI Devices"]
        
        VIO --> VIODevs["VIO Devices:
        - Storage
        - Network
        - Serial"]
    end
```

Sources: [hw/ppc/spapr.c:927-1049](). [hw/ppc/spapr_pci.c:75-143]().

## Machine Model Initialization

When QEMU starts, it selects, creates, and initializes a machine based on user configuration. The initialization process involves setting up all components needed for the emulated machine.

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "main()"
    participant MC as "MachineClass"
    participant MS as "MachineState"
    participant CPU as "CPU Initialization"
    participant Mem as "Memory Setup"
    participant Dev as "Device Creation"
    
    CLI->>Main: Parse options
    Main->>MC: Select machine type
    Main->>MS: Create machine instance
    MS->>CPU: Initialize CPUs
    Note over CPU: Create and configure CPUs
    MS->>Mem: Configure memory regions
    Note over Mem: Set up RAM, ROM, MMIO
    MS->>Dev: Create and connect devices
    Note over Dev: PCI/ISA buses, controllers, etc.
    Dev->>MS: Devices initialized
    MS->>Main: Machine ready
```

Sources: [hw/i386/pc_piix.c:65-303](). [hw/ppc/spapr.c:927-1049]().

### PC Machine Initialization 

PC machines initialize in a specific sequence:

1. Memory allocation and segmentation (below/above 4G)
2. CPU initialization
3. PCI host bridge setup (i440FX or Q35)
4. ISA bus creation
5. Interrupt controller initialization
6. Basic PC devices (PIT, RTC, etc.)
7. Storage controller setup (IDE/SATA)
8. Other devices (network, etc.)

Sources: [hw/i386/pc_piix.c:65-303](). [hw/i386/pc.c:436-498]().

### sPAPR Machine Initialization

sPAPR machines follow a different initialization path:

1. Real-mode area (RMA) setup
2. CPU initialization
3. XICS interrupt controller setup
4. Device tree creation
5. Virtual I/O bus setup
6. PCI host bridges (PHBs) creation
7. RTAS (Run-Time Abstraction Services) setup

Sources: [hw/ppc/spapr.c:927-1049](). [hw/ppc/spapr_hcall.c:77-215]().

## Memory Organization in Machine Models

Different machine types organize memory differently based on the hardware they emulate.

### PC Memory Layout

```mermaid
graph TD
    subgraph "PC Memory Layout"
        RAMTotal["Total RAM"]
        
        RAM_below["RAM below 4G"]
        RAM_above["RAM above 4G (if any)"]
        
        MMIO["Memory-Mapped I/O"]
        ACPI["ACPI Tables"]
        BIOS["BIOS/Firmware"]
        
        RAMTotal --- RAM_below
        RAMTotal --- RAM_above
        RAM_below --- MMIO
        RAM_below --- ACPI
        RAM_below --- BIOS
    end
```

Sources: [hw/i386/pc_piix.c:118-147](). [hw/i386/pc_q35.c:87-115]().

### sPAPR Memory Layout

```mermaid
graph TD
    subgraph "sPAPR Memory Layout"
        RAMTotal["Total RAM"]
        
        RMA["Real Mode Area (RMA)"]
        HTAB["Hash Page Table"]
        MMIO["Memory-Mapped I/O"]
        
        RAMTotal --- RMA
        RAMTotal --- HTAB
        RAMTotal --- MMIO
        
        RMA --- FW["Firmware (SLOF)"]
    end
```

Sources: [hw/ppc/spapr.c:284-298](). [hw/ppc/spapr.c:331-379]().

## NUMA Support

Machine models can emulate NUMA (Non-Uniform Memory Access) systems with multiple memory nodes.

```mermaid
graph TD
    Machine["Machine State"]
    NUMA0["NUMA Node 0"]
    NUMA1["NUMA Node 1"]
    CPU0["CPUs 0-3"]
    CPU1["CPUs 4-7"]
    MEM0["Memory Region 0"]
    MEM1["Memory Region 1"]
    
    Machine --> NUMA0
    Machine --> NUMA1
    NUMA0 --> CPU0
    NUMA0 --> MEM0
    NUMA1 --> CPU1
    NUMA1 --> MEM1
```

Sources: [numa.c:56-94](). [hw/i386/pc_piix.c:774-796](). [hw/ppc/spapr.c:305-379]().

## Machine Model Configuration

Machine models are configured through various parameters:

### Common Configuration Properties

| Parameter | Description | Used In |
|-----------|-------------|---------|
| `max_cpus` | Maximum number of CPUs | All machines |
| `ram_size` | Total RAM size | All machines |
| `boot_order` | Boot device order | All machines |
| `kernel_filename` | Direct kernel boot file | All machines |
| `kernel_cmdline` | Kernel command line | All machines |
| `initrd_filename` | Initial RAM disk | All machines |

### PC-Specific Configuration Properties

| Parameter | Description |
|-----------|-------------|
| `max_ram_below_4g` | Maximum RAM below 4GB address |
| `vmport` | VM port support (VMware compatibility) |
| `smm` | System Management Mode |
| `acpi` | ACPI support |

### sPAPR-Specific Configuration Properties

| Parameter | Description |
|-----------|-------------|
| `rma_size` | Real Mode Area size |
| `use_ohci_by_default` | Use USB-OHCI instead of XHCI |
| `kvm_type` | KVM acceleration type |

Sources: [include/hw/boards.h:149-189](). [include/hw/i386/pc.h:87-96](). [include/hw/ppc/spapr.h:50-100]().

## Machine Model Registration Process

Machine models are registered with the type system using a macro-based pattern:

```mermaid
graph TD
    DEFINE_MACHINE["DEFINE_MACHINE macro"]
    type_init["type_init() registration"]
    type_register["type_register_static()"]
    ObjectClass["ObjectClass creation"]
    MachineClass["MachineClass initialization"]
    
    DEFINE_MACHINE --> type_init
    type_init --> type_register
    type_register --> ObjectClass
    ObjectClass --> MachineClass
```

Sources: [include/hw/boards.h:191-206](). [hw/i386/pc_piix.c:419-429](). [hw/i386/pc_q35.c:279-288]().

## Different Machine Versions

Each machine type has multiple versions for compatibility:

```mermaid
graph LR
    subgraph "PC i440FX Machines"
        pc2.5["pc-i440fx-2.5"]
        pc2.6["pc-i440fx-2.6"]
        pc2.7["pc-i440fx-2.7"]
        pc2.8["pc-i440fx-2.8"]
        pc2.9["pc-i440fx-2.9 (alias: pc)"]
    end
    
    subgraph "PC Q35 Machines"
        q2.5["pc-q35-2.5"]
        q2.6["pc-q35-2.6"]
        q2.7["pc-q35-2.7"]
        q2.8["pc-q35-2.8"]
        q2.9["pc-q35-2.9 (alias: q35)"]
    end
```

Sources: [hw/i386/pc_piix.c:440-548](). [hw/i386/pc_q35.c:304-366]().

## Machine Features and Compatibility

Machine models implement feature compatibility based on their version number, allowing newer QEMU versions to maintain compatibility with older machine types.

```mermaid
graph TD
    Machine["Machine Type Definition"]
    VersionFeatures["Version-specific Features"]
    CompatProps["Compat Properties Array"]
    
    Machine --> VersionFeatures
    Machine --> CompatProps
    
    CompatProps --> SetProps["SET_MACHINE_COMPAT Macro"]
    SetProps --> PCCompatArray["PC_COMPAT_x_y Array"]
```

Sources: [include/hw/i386/pc.h:376-832](). [hw/i386/pc_piix.c:440-548]().

## Device Discovery and Hotplug

Machine models provide mechanisms for device discovery and hotplug:

- PC machines use ACPI tables for device discovery and hotplug
- sPAPR machines use the device tree for discovery and RTAS calls for hotplug

```mermaid
graph TD
    subgraph "PC Device Discovery"
        PCMachine["PC Machine"]
        ACPI["ACPI Tables"]
        PCIe["PCIe Hotplug"]
        MemHotplug["Memory Hotplug"]
        PCMachine --> ACPI
        ACPI --> PCIe
        ACPI --> MemHotplug
    end
    
    subgraph "sPAPR Device Discovery"
        sPAPRMachine["sPAPR Machine"]
        DeviceTree["Device Tree"]
        DRC["Dynamic Reconfiguration Connectors"]
        RTAS["RTAS Calls"]
        sPAPRMachine --> DeviceTree
        sPAPRMachine --> DRC
        DRC --> RTAS
    end
```

Sources: [hw/mem/pc-dimm.c:1-32](). [hw/ppc/spapr.c:331-379](). [hw/ppc/spapr.c:585-703]().

## Summary

Machine models in QEMU/PANDA define complete virtual hardware platforms for guest operating systems. They coordinate the initialization and interaction of CPUs, memory, and devices. Each machine type provides a different set of emulated hardware components based on real-world systems.

---

