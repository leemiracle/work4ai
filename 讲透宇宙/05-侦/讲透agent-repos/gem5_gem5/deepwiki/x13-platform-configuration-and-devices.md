<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page Platform Configuration and Devices · fetched 2026-11-19 -->

# Platform Configuration and Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/fastmodel/common/signal_sender.hh](src/arch/arm/fastmodel/common/signal_sender.hh)
- [src/arch/x86/X86LocalApic.py](src/arch/x86/X86LocalApic.py)
- [src/arch/x86/interrupts.cc](src/arch/x86/interrupts.cc)
- [src/arch/x86/interrupts.hh](src/arch/x86/interrupts.hh)
- [src/arch/x86/intmessage.hh](src/arch/x86/intmessage.hh)
- [src/dev/Device.py](src/dev/Device.py)
- [src/dev/SConscript](src/dev/SConscript)
- [src/dev/arm/GenericTimer.py](src/dev/arm/GenericTimer.py)
- [src/dev/arm/Gic.py](src/dev/arm/Gic.py)
- [src/dev/arm/RealView.py](src/dev/arm/RealView.py)
- [src/dev/arm/SConscript](src/dev/arm/SConscript)
- [src/dev/arm/VirtIOMMIO.py](src/dev/arm/VirtIOMMIO.py)
- [src/dev/arm/amba_device.cc](src/dev/arm/amba_device.cc)
- [src/dev/arm/amba_device.hh](src/dev/arm/amba_device.hh)
- [src/dev/arm/amba_fake.cc](src/dev/arm/amba_fake.cc)
- [src/dev/arm/amba_fake.hh](src/dev/arm/amba_fake.hh)
- [src/dev/arm/base_gic.cc](src/dev/arm/base_gic.cc)
- [src/dev/arm/base_gic.hh](src/dev/arm/base_gic.hh)
- [src/dev/arm/generic_timer.cc](src/dev/arm/generic_timer.cc)
- [src/dev/arm/generic_timer.hh](src/dev/arm/generic_timer.hh)
- [src/dev/arm/generic_timer_miscregs_types.hh](src/dev/arm/generic_timer_miscregs_types.hh)
- [src/dev/arm/gic_v2.cc](src/dev/arm/gic_v2.cc)
- [src/dev/arm/gic_v2.hh](src/dev/arm/gic_v2.hh)
- [src/dev/arm/gic_v3.cc](src/dev/arm/gic_v3.cc)
- [src/dev/arm/gic_v3.hh](src/dev/arm/gic_v3.hh)
- [src/dev/arm/gic_v3_cpu_interface.cc](src/dev/arm/gic_v3_cpu_interface.cc)
- [src/dev/arm/gic_v3_cpu_interface.hh](src/dev/arm/gic_v3_cpu_interface.hh)
- [src/dev/arm/gic_v3_distributor.cc](src/dev/arm/gic_v3_distributor.cc)
- [src/dev/arm/gic_v3_distributor.hh](src/dev/arm/gic_v3_distributor.hh)
- [src/dev/arm/gic_v3_redistributor.cc](src/dev/arm/gic_v3_redistributor.cc)
- [src/dev/arm/gic_v3_redistributor.hh](src/dev/arm/gic_v3_redistributor.hh)
- [src/dev/arm/kmi.cc](src/dev/arm/kmi.cc)
- [src/dev/arm/kmi.hh](src/dev/arm/kmi.hh)
- [src/dev/arm/pl011.cc](src/dev/arm/pl011.cc)
- [src/dev/arm/pl011.hh](src/dev/arm/pl011.hh)
- [src/dev/arm/pl111.cc](src/dev/arm/pl111.cc)
- [src/dev/arm/pl111.hh](src/dev/arm/pl111.hh)
- [src/dev/arm/rtc_pl031.cc](src/dev/arm/rtc_pl031.cc)
- [src/dev/arm/rv_ctrl.cc](src/dev/arm/rv_ctrl.cc)
- [src/dev/arm/rv_ctrl.hh](src/dev/arm/rv_ctrl.hh)
- [src/dev/arm/timer_cpulocal.cc](src/dev/arm/timer_cpulocal.cc)
- [src/dev/arm/timer_cpulocal.hh](src/dev/arm/timer_cpulocal.hh)
- [src/dev/arm/timer_sp804.cc](src/dev/arm/timer_sp804.cc)
- [src/dev/arm/timer_sp804.hh](src/dev/arm/timer_sp804.hh)
- [src/dev/arm/vio_mmio.cc](src/dev/arm/vio_mmio.cc)
- [src/dev/arm/vio_mmio.hh](src/dev/arm/vio_mmio.hh)
- [src/dev/baddev.cc](src/dev/baddev.cc)
- [src/dev/dma_device.cc](src/dev/dma_device.cc)
- [src/dev/dma_device.hh](src/dev/dma_device.hh)
- [src/dev/i2c/bus.cc](src/dev/i2c/bus.cc)
- [src/dev/intpin.hh](src/dev/intpin.hh)
- [src/dev/platform.cc](src/dev/platform.cc)
- [src/dev/reg_bank.hh](src/dev/reg_bank.hh)
- [src/dev/reg_bank.test.cc](src/dev/reg_bank.test.cc)
- [src/dev/serial/uart8250.cc](src/dev/serial/uart8250.cc)
- [src/dev/serial/uart8250.hh](src/dev/serial/uart8250.hh)
- [src/dev/x86/Cmos.py](src/dev/x86/Cmos.py)
- [src/dev/x86/I8042.py](src/dev/x86/I8042.py)
- [src/dev/x86/I82094AA.py](src/dev/x86/I82094AA.py)
- [src/dev/x86/I8254.py](src/dev/x86/I8254.py)
- [src/dev/x86/I8259.py](src/dev/x86/I8259.py)
- [src/dev/x86/cmos.cc](src/dev/x86/cmos.cc)
- [src/dev/x86/cmos.hh](src/dev/x86/cmos.hh)
- [src/dev/x86/i8042.cc](src/dev/x86/i8042.cc)
- [src/dev/x86/i8042.hh](src/dev/x86/i8042.hh)
- [src/dev/x86/i82094aa.cc](src/dev/x86/i82094aa.cc)
- [src/dev/x86/i82094aa.hh](src/dev/x86/i82094aa.hh)
- [src/dev/x86/i8237.cc](src/dev/x86/i8237.cc)
- [src/dev/x86/i8237.hh](src/dev/x86/i8237.hh)
- [src/dev/x86/i8254.cc](src/dev/x86/i8254.cc)
- [src/dev/x86/i8254.hh](src/dev/x86/i8254.hh)
- [src/dev/x86/i8259.cc](src/dev/x86/i8259.cc)
- [src/dev/x86/i8259.hh](src/dev/x86/i8259.hh)
- [src/dev/x86/intdev.hh](src/dev/x86/intdev.hh)
- [src/dev/x86/speaker.cc](src/dev/x86/speaker.cc)
- [src/dev/x86/speaker.hh](src/dev/x86/speaker.hh)

</details>



## Purpose and Scope

This document describes ISA-specific platform creation for ARM, x86, and RISC-V architectures in full system simulation mode. It covers device models, interrupt controller configuration (GIC, IOAPIC/LAPIC), firmware setup (bootloaders, BIOS), and platform-specific device attachment mechanisms.

For information about syscall emulation mode, see [7.1.1](). For memory system configuration, see [5](). For workload-level configuration details, see page [7.2]().

## Platform Selection

### Platform Classes

Platforms in gem5 represent complete hardware systems with predefined memory maps, device sets, and architectural features. The platform is selected via the `--machine-type` command-line option or by directly instantiating a platform class in Python configuration scripts.

**Platform Class Hierarchy**
```mermaid
graph TD
    UserScript["User Configuration Script<br/>configs/example/arm/fs_bigLITTLE.py"]
    PlatformList["ObjectList.platform_list<br/>configs/common/ObjectList.py"]
    
    subgraph "ARM Platforms"
        VExpress["VExpress_GEM5_V1<br/>VExpress_GEM5_V2"]
        VExpressFastmodel["VExpress_GEM5_Foundation"]
        RealView["RealView_PBX<br/>RealView_EB"]
    end
    
    subgraph "x86 Platforms"
        PC["Pc<br/>Standard PC platform"]
    end
    
    subgraph "RISC-V Platforms"
        RiscvBare["Bare metal platforms"]
    end
    
    UserScript -->|"Instantiate"| VExpress
    UserScript -->|"Instantiate"| PC
    
    VExpress -->|"Inherits"| RealView_Base["RealView<br/>src/dev/arm/RealView.py"]
    RealView_Base -->|"Inherits"| PlatformBase["Platform<br/>src/dev/Device.py"]
```

**Sources:** [src/dev/arm/RealView.py:79-110](), [configs/example/arm/fs_bigLITTLE.py:134-152](), [configs/example/arm/baremetal.py:115-123]()

### Platform Instantiation in Configuration Scripts

Modern configuration scripts like `fs_bigLITTLE.py` use `ObjectList` to dynamically resolve platform classes based on the `--machine-type` parameter.

```mermaid
graph TB
    Input["Function Parameters:<br/>machine_type, kernel, disks"]
    
    Lookup["platform_class =<br/>ObjectList.platform_list.get(machine_type)"]
    
    Create["sys.realview = platform_class()<br/>Platform instance created"]
    
    AttachDisks["sys.realview.setupBootLoader()<br/>Configure boot ROM/firmware"]
    
    Input --> Lookup
    Lookup --> Create
    Create --> AttachDisks
```

**Sources:** [configs/example/arm/fs_bigLITTLE.py:143-152](), [src/dev/arm/RealView.py:790-810]()

## Device Configuration

### DMA and PIO Devices

gem5 categorizes devices into Programmed I/O (PIO) and Direct Memory Access (DMA) models. 

- **PioDevice**: Responds to memory-mapped I/O requests from the CPU.
- **DmaDevice**: Initiates memory requests to the system memory via a `DmaPort`.

**DMA Implementation Detail**
The `DmaPort` handles the translation of high-level DMA actions into gem5 memory packets. It uses a `DmaReqState` to track in-flight transactions and ensure completion events are triggered only when all bytes are transferred.

```mermaid
graph LR
    DmaDev["DmaDevice<br/>src/dev/dma_device.hh"]
    DmaPort["DmaPort<br/>src/dev/dma_device.cc"]
    DmaState["DmaReqState<br/>Tracks bytes and completion"]
    
    DmaDev -->|"dmaAction()"| DmaPort
    DmaPort -->|"manages"| DmaState
    DmaState -->|"creates"| Packet["PacketPtr<br/>Memory Request"]
```

**Sources:** [src/dev/dma_device.cc:59-126](), [src/dev/dma_device.hh:162-172]()

### ARM RealView Platform Devices

The `RealView` platform (and its variants like `VExpress_GEM5`) defines a collection of AMBA-compliant devices.

| Class Name | Type | Description |
|------------|------|-------------|
| `AmbaPioDevice` | PIO | Base class for AMBA peripherals with an `amba_id` [src/dev/arm/RealView.py:112-118]() |
| `AmbaIntDevice` | Interrupt | Base class for AMBA peripherals that generate interrupts [src/dev/arm/RealView.py:121-129]() |
| `AmbaDmaDevice` | DMA | Base class for AMBA peripherals that perform DMA [src/dev/arm/RealView.py:132-143]() |
| `Pl011` | UART | Standard ARM serial port [src/dev/arm/RealView.py:79-86]() |
| `Sp804` | Timer | Dual-timer module [src/dev/arm/RealView.py:79-86]() |
| `HDLcd` | Display | High-definition LCD controller [src/dev/arm/RealView.py:79-86]() |
| `GenericTimer` | Timer | ARM architectural system counter and timers [src/dev/arm/generic_timer.cc:68-89]() |

**Sources:** [src/dev/arm/RealView.py:112-143](), [src/dev/arm/generic_timer.cc:68-132]()

## Interrupt Controllers

### ARM Generic Interrupt Controller (GIC)

The GIC model in gem5 supports V2 and V3 specifications. It is responsible for distributing interrupts to the correct CPU cores.

**GICv3 Architecture**
GICv3 is split into several sub-components to handle scalability:
- **Distributor**: Global interrupt management. Implemented by `Gicv3Distributor` [src/dev/arm/gic_v3_distributor.cc:71-94]().
- **Redistributor**: Per-core interrupt management (SGIs and PPIs). Implemented by `Gicv3Redistributor` [src/dev/arm/gic_v3_redistributor.cc:57-80]().
- **CPU Interface**: Interface between the GIC and the CPU core, often implemented via system registers. Implemented by `Gicv3CPUInterface` [src/dev/arm/gic_v3_cpu_interface.cc:58-78]().

```mermaid
graph TD
    subgraph "GICv3 Model Space"
        Gic3["Gicv3<br/>src/dev/arm/gic_v3.hh"]
        Dist["Gicv3Distributor<br/>src/dev/arm/gic_v3_distributor.hh"]
        Redist["Gicv3Redistributor<br/>src/dev/arm/gic_v3_redistributor.hh"]
        CpuIf["Gicv3CPUInterface<br/>src/dev/arm/gic_v3_cpu_interface.hh"]
    end
    
    Gic3 -->|"contains"| Dist
    Gic3 -->|"contains N"| Redist
    Gic3 -->|"contains N"| CpuIf
    
    Redist -->|"notifies"| CpuIf
    CpuIf -->|"triggers"| CPU["BaseCPU"]
```

**Sources:** [src/dev/arm/gic_v3_cpu_interface.cc:58-78](), [src/dev/arm/gic_v3_redistributor.cc:57-80](), [src/dev/arm/Gic.py:160-190]()

### x86 Interrupt Controllers (LAPIC/IOAPIC)

x86 platforms utilize a Local APIC (LAPIC) per core and a system-wide I/O APIC.

- **Local APIC**: Handles per-processor interrupts and IPIs (Inter-Processor Interrupts). It is memory-mapped to a specific PIO address (default `0xFEE00000`). The `X86ISA::Interrupts` class [src/arch/x86/interrupts.hh:78]() implements the LAPIC functionality.
- **I/O APIC**: Receives hardware interrupts from peripherals and routes them to specific LAPICs. Implemented by `I82094AA` [src/dev/x86/i82094aa.hh]().

**LAPIC Address Decoding**
The `X86ISA::Interrupts` class implements the LAPIC functionality, including the decoding of register offsets from the PIO address. The `decodeAddr` function [src/arch/x86/interrupts.cc:84]() maps physical addresses to `ApicRegIndex` values.

```cpp
// From src/arch/x86/interrupts.cc:84-100
ApicRegIndex decodeAddr(Addr paddr) {
    paddr &= ~mask(3);
    switch (paddr) {
      case 0x20: return APIC_ID;
      case 0xB0: return APIC_EOI;
      // ...
    }
}
```

**Sources:** [src/arch/x86/interrupts.cc:84-190](), [src/arch/x86/interrupts.hh:78-193]()

## Firmware and Bootloader Setup

### ARM Bootloader

ARM systems in FS mode require a bootloader to initialize the system and jump to the kernel. gem5 provides a minimal bootloader in `system/arm/bootloader/arm64/boot.S`.

The platform's `setupBootLoader` function configures the memory location of the bootloader and the kernel.

```python
# From configs/example/arm/fs_bigLITTLE.py:176
sys.realview.setupBootLoader(sys, SysPaths.binary, bootloader)
```

**Sources:** [configs/example/arm/fs_bigLITTLE.py:176](), [src/dev/arm/RealView.py:790-810]()

### x86 Firmware

x86 systems typically use a combination of BIOS/UEFI and architectural tables (ACPI, MP Table) to inform the OS about the hardware topology. These tables are generated by gem5 and placed in the guest memory before simulation begins.

**Sources:** [src/arch/x86/interrupts.cc:60-65]()

## Summary of Platform Components

| ISA | Platform Model | Primary Interrupt Controller | Timer Model |
|-----|----------------|-----------------------------|-------------|
| ARM | `RealView` / `VExpress_GEM5` | `GicV2` / `GicV3` | `GenericTimer` |
| x86 | `Pc` | `X86LocalApic` / `I82094AA` | `I8254` (PIT) |
| RISC-V | `RiscvBareMetal` | `PLIC` | `CLINT` |

**Sources:** [src/dev/arm/RealView.py:79-110](), [src/arch/x86/interrupts.hh:78-80](), [src/dev/arm/GenericTimer.py:61-65]()

---

