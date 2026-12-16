<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 9 Peripheral Support · fetched 2026-11-16 -->

# Peripheral Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cpufreq.c](src/cpufreq.c)
- [src/cpufreq.h](src/cpufreq.h)
- [src/hv_vuart.c](src/hv_vuart.c)
- [src/iodev.c](src/iodev.c)
- [src/iodev.h](src/iodev.h)
- [src/pcie.c](src/pcie.c)
- [src/pcie.h](src/pcie.h)
- [src/pmgr.c](src/pmgr.c)
- [src/pmgr.h](src/pmgr.h)
- [src/uartproxy.c](src/uartproxy.c)
- [src/usb.c](src/usb.c)
- [src/usb.h](src/usb.h)
- [src/usb_dwc3.c](src/usb_dwc3.c)
- [src/usb_dwc3.h](src/usb_dwc3.h)
- [src/usb_types.h](src/usb_types.h)

</details>



This page provides an overview of how m1n1 interacts with and manages peripheral devices on Apple Silicon. It covers memory-mapped I/O (MMIO), the I/O device abstraction layer (`iodev`), peripheral discovery via the Apple Device Tree (ADT), and high-level management of hardware like USB, PCIe, and CPU frequency clusters.

For detailed implementation of specific controllers and protocols, see:
* [USB and I/O Device Management](#9.1) — USB DWC3, UART, PCIe, PMGR, I2C, SPI, SPMI.
* [Coprocessors and Specialized Hardware](#9.2) — ASC/RTKit, ISP, AOP, Audio, SMC, SEP.

## Overview of Peripheral Support

In m1n1, a "peripheral" is a hardware component external to the CPU cores but integrated into the SoC. These range from simple UARTs to complex subsystems like the PCIe controller or the Always-On Processor (AOP).

m1n1 interacts with peripherals through three primary layers:
1.  **Memory-Mapped I/O (MMIO)**: Direct register access via defined physical address ranges.
2.  **I/O Device Abstraction (`iodev`)**: A standardized C interface for stream-like devices (UARTs, USB serial, framebuffers).
3.  **Power & Clock Management (PMGR)**: Managing the power state and clock gating for peripherals before they can be accessed.

### Peripheral Abstraction Hierarchy

The following diagram bridges the logical concept of a "Device" to the specific code structures used in m1n1.

**Diagram: Peripheral Software Stack**
```mermaid
graph TD
    subgraph "Logic Space"
        User["Proxy / Console"]
    end

    subgraph "Code Entity Space (iodev.h / iodev.c)"
        IODev["struct iodev"]
        Ops["struct iodev_ops"]
        ID["iodev_id_t (IODEV_UART, IODEV_USB0...)"]
    end

    subgraph "Driver Space"
        UART["src/uart.c"]
        USB["src/usb_dwc3.c"]
        VUART["src/hv_vuart.c"]
        PCIe["src/pcie.c"]
    end

    subgraph "Hardware Space"
        Regs["MMIO Registers"]
        PM["PMGR (src/pmgr.c)"]
    end

    User --> ID
    ID --> IODev
    IODev --> Ops
    Ops --> UART
    Ops --> USB
    Ops --> VUART
    UART --> Regs
    USB --> Regs
    PCIe --> Regs
    UART -.-> PM
    USB -.-> PM
    PCIe -.-> PM
```
Sources: [src/iodev.h:12-44](), [src/iodev.c:26-32](), [src/pmgr.c:196-208]()

## Memory-Mapped I/O and PMGR

Peripherals are mapped into the physical address space. Accessing them usually requires enabling their power domain via the Power Management (PMGR) subsystem.

*   **MMIO Mapping**: The MMU maps peripheral regions (ARM-IO) using specific attributes like `Device-nGnRnE` to ensure strict ordering and no caching.
*   **Power Management**: The `pmgr.c` driver parses the ADT to find "clock-gates" and power domains. Functions like `pmgr_power_enable()` [src/pmgr.c:196-201]() or `pmgr_adt_power_enable()` [src/pmgr.c:267-275]() are used to wake up hardware before initialization.
*   **Recursive Powering**: `pmgr_set_mode_recursive()` handles dependencies where one device requires its parent power domain to be active [src/pmgr.c:151-194]().

Sources: [src/pmgr.c:84-96](), [src/pmgr.h:13-26]()

## I/O Device Abstraction (iodev)

The `iodev` system provides a unified interface for data streams. This allows the m1n1 proxy or console to work over UART, USB, or even a virtualized UART in the hypervisor without changing the core logic.

| Function | Description | Source |
| :--- | :--- | :--- |
| `iodev_read` | Reads data from the device buffer | [src/iodev.c:82-93]() |
| `iodev_write` | Writes data to the device | [src/iodev.c:95-106]() |
| `iodev_can_read` | Polls if data is available | [src/iodev.c:56-67]() |
| `iodev_handle_events` | Processes internal device IRQs/buffers | [src/iodev.c:261-275]() |

### Device Registration
Devices are registered in a global array `iodevs` [src/iodev.c:26-32](). Standard IDs include `IODEV_UART`, `IODEV_USB_VUART`, and `IODEV_FB` (framebuffer) [src/iodev.h:12-21]().

Sources: [src/iodev.h:28-36](), [src/iodev.c:39-54]()

## Key Peripheral Subsystems

### USB and PCIe
m1n1 supports the Synopsys DWC3 USB controller, primarily used for the `uartproxy` interface over USB-C.
*   **USB**: Initialized via `usb_dwc3_init()` [src/usb_dwc3.c:172](). It relies on DART (Apple's IOMMU) for DMA [src/usb.c:65-85]().
*   **PCIe**: The PCIe driver [src/pcie.c]() handles the complex sequence of PHY bringup, LTSSM state transitions, and link training for NVMe or Wi-Fi controllers. It uses specific fuse bits for different SoC generations like T8103 or T6000 [src/pcie.c:113-135]().

**Diagram: USB Bringup Flow**
```mermaid
sequenceDiagram
    participant U as usb.c
    participant P as pmgr.c
    participant D as dart.c
    participant W as usb_dwc3.c

    U->>P: pmgr_adt_power_enable(ATC/DRD/DART)
    U->>D: dart_init_adt()
    U->>U: usb_phy_bringup()
    U->>W: usb_dwc3_init(regs, dart)
    W->>W: dwc3_core_init()
```
Sources: [src/usb.c:126-160](), [src/usb.c:162-173](), [src/usb_dwc3.c:96-136]()

### Virtual UART (vUART)
Used primarily within the hypervisor, the vUART emulates a Samsung-style UART [src/hv_vuart.c:80-134](). It redirects guest UART access to an m1n1 `iodev`, allowing guest logs to be captured via the USB proxy [src/hv_vuart.c:97-100]().

Sources: [src/hv_vuart.c:144-150](), [src/iodev.h:16-16]()

### CPU Frequency (cpufreq)
m1n1 manages CPU cluster P-states (performance states) and features. This involves writing to cluster-specific registers to set desired frequencies and enabling features like APSC (Apple Power State Control) [src/cpufreq.c:132-157]().

Sources: [src/cpufreq.c:80-130](), [src/cpufreq.c:172-217]()

### Specialized Coprocessors
Many Apple peripherals are not directly controlled by the CPU but via coprocessors (like the ASC). m1n1 provides the `RTKit` and `ASC` frameworks to load firmware and communicate with these units (e.g., for GPU or Audio).

For more details, see [Coprocessors and Specialized Hardware](#9.2).

---

