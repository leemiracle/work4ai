<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 6 Machine Platform Emulation · fetched 2026-11-19 -->

# Machine Platform Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/system/arm/sbsa.rst](docs/system/arm/sbsa.rst)
- [docs/system/arm/virt.rst](docs/system/arm/virt.rst)
- [docs/system/s390x/secure-ipl.rst](docs/system/s390x/secure-ipl.rst)
- [hw/acpi/aml-build.c](hw/acpi/aml-build.c)
- [hw/acpi/bios-linker-loader.c](hw/acpi/bios-linker-loader.c)
- [hw/acpi/pci-bridge-stub.c](hw/acpi/pci-bridge-stub.c)
- [hw/acpi/pci-bridge.c](hw/acpi/pci-bridge.c)
- [hw/acpi/pci.c](hw/acpi/pci.c)
- [hw/arm/sbsa-ref.c](hw/arm/sbsa-ref.c)
- [hw/arm/virt-acpi-build.c](hw/arm/virt-acpi-build.c)
- [hw/arm/virt.c](hw/arm/virt.c)
- [hw/core/machine.c](hw/core/machine.c)
- [hw/i386/acpi-build.c](hw/i386/acpi-build.c)
- [hw/i386/pc.c](hw/i386/pc.c)
- [hw/i386/pc_piix.c](hw/i386/pc_piix.c)
- [hw/i386/pc_q35.c](hw/i386/pc_q35.c)
- [hw/s390x/s390-virtio-ccw.c](hw/s390x/s390-virtio-ccw.c)
- [include/hw/acpi/acpi-defs.h](include/hw/acpi/acpi-defs.h)
- [include/hw/acpi/aml-build.h](include/hw/acpi/aml-build.h)
- [include/hw/acpi/bios-linker-loader.h](include/hw/acpi/bios-linker-loader.h)
- [include/hw/acpi/pci.h](include/hw/acpi/pci.h)
- [include/hw/arm/virt.h](include/hw/arm/virt.h)
- [include/hw/i386/pc.h](include/hw/i386/pc.h)
- [include/hw/s390x/s390-virtio-ccw.h](include/hw/s390x/s390-virtio-ccw.h)

</details>



Machine platform emulation in QEMU delivers fully virtual hardware platforms tailored for guest operating systems. Each machine type embodies a complete hardware setup, which includes CPU cores, memory arrangements, chipsets, interrupt controllers, and peripheral devices. QEMU provides machine platforms spanning various CPU architectures including x86 (PC), ARM (virt), PowerPC (sPAPR and PowerNV), RISC-V (virt), LoongArch, and s390x (virtio-ccw).

This page offers a high-level overview of the architecture and organization of machine platform emulation. Detailed technical descriptions of each platform and specific features are provided through child pages referenced herein. For CPU core emulation details, refer to [CPU Architecture Emulation](#4), and for device emulation concepts see [Device Virtualization](#7).

---

## Machine Type Architecture

QEMU’s machine emulation implements an object-oriented design, centering around the `MachineClass` and `MachineState` abstractions. `MachineClass` defines the platform-specific behaviors, properties, and lifecycle callbacks, while `MachineState` captures the runtime state and configuration.

### Machine Class and State Hierarchy

The hierarchy typically has the generic `MachineClass` and `MachineState` at its root, with architecture/platform-specific subclasses extending these:

Title: Machine Platform Class and State Hierarchy
```mermaid
graph TB
    subgraph "Base Implementation (hw/core/machine.c)"
        MachineClass["MachineClass<br/>(platform behavior & properties)"]
        MachineState["MachineState<br/>(runtime machine state)"]
    end
    
    subgraph "Platform-Specific Extensions"
        PCMachineClass["PCMachineClass<br/>(include/hw/i386/pc.h)"]
        PCMachineState["PCMachineState<br/>(include/hw/i386/pc.h)"]

        VirtMachineState["VirtMachineState (ARM)<br/>(hw/arm/virt.c)"]

        SpaprMachineState["SpaprMachineState (PPC)<br/>(include/hw/ppc/spapr.h)"]

        S390MachineClass["S390CcwMachineClass<br/>(hw/s390x/s390-virtio-ccw.c)"]
        S390MachineState["S390CcwMachineState<br/>(hw/s390x/s390-virtio-ccw.c)"]
    end
    
    MachineClass --> PCMachineClass
    MachineClass --> S390MachineClass
    
    MachineState --> PCMachineState
    MachineState --> SpaprMachineState
    MachineState --> VirtMachineState
    MachineState --> S390MachineState
    
    PCMachineClass -.defines.-> PCMachineState
    S390MachineClass -.defines.-> S390MachineState
```

Sources: `[hw/core/machine.c:11-47]()`, `[include/hw/i386/pc.h:24-67]()`, `[hw/arm/virt.c:110-140]()`, `[hw/s390x/s390-virtio-ccw.c:75-93]()`

This design facilitates common code reuse while supporting platform-specific customization. For example, the x86 PC architecture models the machine with `PCMachineClass` and `PCMachineState` `[include/hw/i386/pc.h:24-67]()`, whereas ARM’s virt machine derives from `VirtMachineState` `[hw/arm/virt.c:110-140]()`. PowerPC sPAPR machines extend `MachineState` as `SpaprMachineState`, and s390x uses `S390CcwMachineClass` and `S390CcwMachineState` `[hw/s390x/s390-virtio-ccw.c:75-93]()`.

---

## Platform Initialization Flow

Machine platform initialization follows a roughly common pattern adapted to the needs of each platform:

Title: Machine Initialization and Setup Flow
```mermaid
graph TD
    Start["Machine Initialization<br/>e.g., pc_init1(), pc_q35_init(), virt_machine_init()"]

    CPUInit["CPU Initialization<br/>x86: x86_cpus_init()<br/>s390x: s390_init_cpus()"]
    MemInit["Memory Layout Setup<br/>pc_memory_init(), s390_memory_init(), arm_virt_mem_init()"]
    HostBridgeInit["PCI Host Bridge Setup<br/>Type I440FX / Q35 / pSeries phb"]
    IRQInit["Interrupt Controller Setup<br/>IOAPIC, GIC, XIVE, XICS, PLIC"]
    FirmwareInit["Firmware and Tables Setup<br/>ACPI, Device Tree, RTC initialization"]
    ResetInit["Reset Handler Registration<br/>subsystem_reset(), machine reset hooks"]

    Start --> CPUInit
    CPUInit --> MemInit
    MemInit --> HostBridgeInit
    HostBridgeInit --> IRQInit
    IRQInit --> FirmwareInit
    FirmwareInit --> ResetInit
    ResetInit --> Ready["Machine Platform Ready"]
```

Sources: `[hw/i386/pc_piix.c:100-186]()`, `[hw/s390x/s390-virtio-ccw.c:76-94]()`, `[hw/arm/virt.c:173-180]()`

- **CPU Initialization:** Each machine type sets up its CPUs using platform-specific logic, such as `x86_cpus_init()` for x86, or `s390_init_cpus()` for s390x `[hw/i386/pc_piix.c:187]()`, `[hw/s390x/s390-virtio-ccw.c:76-94]()`.

- **Memory Layout:** Platforms configure guest physical memory regions. For x86, memory is typically split into below/above 4G regions due to PCI hole constraints `[hw/i386/pc_piix.c:155-184]()`. ARM virt employs a fixed memory map partitioning flash, device MMIO, PCIe and RAM `[hw/arm/virt.c:173-180]()`. s390x enforces 1MB alignment of RAM due to hardware constraints `[hw/s390x/s390-virtio-ccw.c:167-176]()`.

- **PCI Host Bridge:** The primary PCI host bridge or chipset is instantiated: i440FX or Q35 for PC, pSeries/phbs for PPC, and others depending on architecture.

- **Interrupt Controllers:** Interrupt routing hardware is created, e.g., I/O APIC on x86, Generic Interrupt Controller (GIC) on ARM, or XIVE/XICS on PowerPC.

- **Firmware Tables and Interfaces:** Machine-specific firmware interfaces and configuration tables such as ACPI and Device Tree blobs are generated and installed `[hw/i386/acpi-build.c:1-201]()`, `[hw/arm/virt-acpi-build.c:1-204]()`.

- **Reset Handlers:** Machines register reset handlers to perform hardware reset on soft reset events `[hw/s390x/s390-virtio-ccw.c:105-127]()`.

---

## Major Machine Platforms

### PC Machine Platform

QEMU's PC machine emulation models standard IBM PC-compatible hardware across i440FX and Q35 chipsets, supporting ACPI generation, south bridges, memory layouts, and device initialization. 

For detailed architecture and device initialization, see [PC Machine Platform](#6.1).

Sources: `[hw/i386/pc.c:1-193]`, `[hw/i386/pc_piix.c:100-186]`, `[hw/i386/pc_q35.c:1-194]`, `[hw/i386/acpi-build.c:1-201]`

---

### PowerPC sPAPR and PowerNV Platforms

The PowerPC sPAPR platform emulates IBM pSeries LPAR management environments, device trees, RTAS, DRCs, hypercalls, and interrupt controllers like XIVE/XICS, alongside the PowerNV baremetal machine.

Refer to [PowerPC sPAPR and PowerNV Platforms](#6.2) for full details.

Sources: `[hw/ppc/spapr.c:75-170]`

---

### ARM Virtual and SoC Platforms

ARM's `virt` machine provides DT/ACPI generation, GIC, and SMMUv3 support, alongside various SoC boards such as ASPEED BMCs, Xilinx ZynqMP/Versal, i.MX, and MPS2/Cortex-M platforms.

See [ARM Virtual and SoC Platforms](#6.3) for comprehensive coverage.

Sources: `[hw/arm/virt.c:1-180]`, `[hw/arm/virt-acpi-build.c:1-204]`

---

### Memory Devices and NUMA

QEMU supports memory hotplug including DIMM and NVDIMM support, `virtio-mem`, NUMA topology configuration, and ACPI integration for memory management.

More details are available in [Memory Devices and NUMA](#6.4).

Sources: `[hw/mem/nvdimm.h]`, `[include/hw/i386/pc.h]`

---

### Other Machine Platforms

QEMU also supports RISC-V virt, LoongArch virt, s390x CCW, MIPS, SPARC, m68k, HPPA and other machine platforms including device trees, interrupt controllers, and boot flows.

Refer to [Other Machine Platforms](#6.5) for platform-specific information.

Sources: `[hw/s390x/s390-virtio-ccw.c:1-216]`

---

## Memory Layout and Platform-Specific Features

Machine platforms define guest physical memory layouts and device address spaces using QEMU’s `MemoryRegion` APIs:

- On x86, RAM is split between below 4G and above 4G to accommodate PCI hole and legacy devices, with configurable limits via machine properties such as `max_ram_below_4g` `[hw/i386/pc_piix.c:155-184]()`, `[hw/i386/pc_q35.c:132-194]()`.

- ARM’s virt platform uses a fixed base map for flash (boot ROM), CPU peripherals, GIC, UARTs, and PCI MMIO `[hw/arm/virt.c:173-180]()`.

- s390x requires RAM regions aligned to 1MB, with additional address space for memory devices `[hw/s390x/s390-virtio-ccw.c:160-213]()`.

Version compatibility layers use global property arrays (e.g., `pc_compat_*`, `hw_compat_*`) to maintain migration safety and hardware behavior consistency across QEMU versions `[hw/core/machine.c:43-60]()`, `[hw/i386/pc.c:77-134]()`.

Sources: `[hw/core/machine.c:43-160]()`, `[hw/i386/pc.c:77-134]()`, `[hw/i386/pc_piix.c:155-184]()`, `[hw/arm/virt.c:173-180]()`, `[hw/s390x/s390-virtio-ccw.c:160-213]()`

---

## Firmware, ACPI, and Device Tree Generation

Emulated platforms present hardware information and configuration to guests typically through ACPI tables and/or Device Tree blobs:

- **ACPI Table Generation:** QEMU programmatically builds ACPI tables describing power management (FADT), PCI hotplug, memory hotplug, TPM, and other devices. For example, in x86 PC these are produced by code in `[hw/i386/acpi-build.c:1-201]()` and `[hw/acpi/aml-build.c:1-233]()`.

- **Device Trees:** ARM virt and PowerPC sPAPR use flattened device trees to describe hardware to guests `[hw/arm/virt.c:1-29]()`.

- Firmware interfaces are exposed through BIOS, UEFI images, or via injected tables and blobs during machine initialization `[hw/core/loader.h]()`.

Sources: `[hw/i386/acpi-build.c:1-201]`, `[hw/arm/virt-acpi-build.c:1-204]`, `[hw/acpi/aml-build.c:1-233]`, `[hw/arm/virt.c:1-29]`

---

## Version Compatibility via Global Properties

To maintain backwards and migration compatibility, QEMU introduces versioned global property tables:

| Property Array            | Description                               | Example Properties                                      |
|--------------------------|-------------------------------------------|---------------------------------------------------------|
| `hw_compat_*`            | Architecture-independent hardware props   | Disable TPM CRB chunk migration, VirtIO queue sizes    |
| `pc_compat_*`            | x86 PC platform specific compatibility    | Legacy multi-node memory, SMI timer defaults            |
| `arm_virt_compat_defaults`| ARM virt platform default compat properties| Adjust `aw-bits` for VirtIO IOMMU                       |

This system allows QEMU to adapt behavior, device properties, and feature flags per version to ensure stability and interoperability `[hw/core/machine.c:43-134]()`, `[hw/i386/pc.c:77-162]()`, `[hw/arm/virt.c:99-114]()`.

Sources: `[hw/core/machine.c:43-134]()`, `[hw/i386/pc.c:77-162]()`, `[hw/arm/virt.c:99-114]()`

---

## Summary

Machine platform emulation in QEMU encapsulates setting up a rich virtual hardware environment including:

- CPUs and topology,
- Memory layout and address space reservation,
- Chipsets and platform buses,
- Interrupt controllers and routing,
- Firmware interface via ACPI/Device Tree,
- Compatibility and versioning mechanisms,
- Platform-specific features and hotplug support.

For concrete implementation details, system architecture, and device initialization flows for each platform, consult the respective sub-pages:

- [PC Machine Platform](#6.1)
- [PowerPC sPAPR and PowerNV Platforms](#6.2)
- [ARM Virtual and SoC Platforms](#6.3)
- [Memory Devices and NUMA](#6.4)
- [Other Machine Platforms](#6.5)

---

**Sources:**  
`[hw/core/machine.c:11-47, 43-106, 124-160]()`  
`[include/hw/i386/pc.h:24-67, 78-130]()`  
`[hw/i386/pc.c:1-193]()`  
`[hw/i386/pc_piix.c:100-186]()`  
`[hw/i386/pc_q35.c:1-194]()`  
`[hw/i386/acpi-build.c:1-201]()`  
`[hw/arm/virt.c:1-180]()`  
`[hw/arm/virt-acpi-build.c:1-204]()`  
`[hw/s390x/s390-virtio-ccw.c:1-216]()`  
`[hw/acpi/aml-build.c:1-233]()`

---

