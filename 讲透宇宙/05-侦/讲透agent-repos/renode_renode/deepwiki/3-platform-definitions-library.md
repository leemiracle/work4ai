<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · page 3 Platform Definitions Library · fetched 2026-11-19 -->

# Platform Definitions Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/boards/quark_c1000-cc2520.repl](platforms/boards/quark_c1000-cc2520.repl)
- [platforms/boards/sam4s_xplained.repl](platforms/boards/sam4s_xplained.repl)
- [platforms/boards/stm32f072b_discovery.repl](platforms/boards/stm32f072b_discovery.repl)
- [platforms/cpus/egis_et171.repl](platforms/cpus/egis_et171.repl)
- [platforms/cpus/nrf52840.repl](platforms/cpus/nrf52840.repl)
- [platforms/cpus/opentitan-earlgrey-cw310.repl](platforms/cpus/opentitan-earlgrey-cw310.repl)
- [platforms/cpus/opentitan-earlgrey.repl](platforms/cpus/opentitan-earlgrey.repl)
- [platforms/cpus/quark-c1000.repl](platforms/cpus/quark-c1000.repl)
- [platforms/cpus/renesas_rz_g2l.repl](platforms/cpus/renesas_rz_g2l.repl)
- [platforms/cpus/sam4s.repl](platforms/cpus/sam4s.repl)
- [platforms/cpus/sam4s16c.repl](platforms/cpus/sam4s16c.repl)
- [platforms/cpus/stm32f0.repl](platforms/cpus/stm32f0.repl)
- [platforms/cpus/stm32f103.repl](platforms/cpus/stm32f103.repl)
- [platforms/cpus/stm32f4.repl](platforms/cpus/stm32f4.repl)
- [platforms/cpus/stm32f412.repl](platforms/cpus/stm32f412.repl)
- [platforms/cpus/stm32f429.repl](platforms/cpus/stm32f429.repl)
- [platforms/cpus/stm32f746.repl](platforms/cpus/stm32f746.repl)
- [platforms/cpus/stm32g0.repl](platforms/cpus/stm32g0.repl)
- [platforms/cpus/stm32h743.repl](platforms/cpus/stm32h743.repl)
- [platforms/cpus/stm32l071.repl](platforms/cpus/stm32l071.repl)
- [platforms/cpus/stm32l151.repl](platforms/cpus/stm32l151.repl)
- [platforms/cpus/stm32l552.repl](platforms/cpus/stm32l552.repl)
- [platforms/cpus/stm32wba52.repl](platforms/cpus/stm32wba52.repl)
- [scripts/pydev/tzc400_gatekeeper.py](scripts/pydev/tzc400_gatekeeper.py)
- [scripts/single-node/nrf52840.resc](scripts/single-node/nrf52840.resc)
- [scripts/single-node/opentitan-earlgrey.resc](scripts/single-node/opentitan-earlgrey.resc)
- [tests/peripherals/AndesATCGPIO100.robot](tests/peripherals/AndesATCGPIO100.robot)
- [tests/peripherals/AndesATCPIT100.robot](tests/peripherals/AndesATCPIT100.robot)
- [tests/peripherals/AndesATCRTC100.robot](tests/peripherals/AndesATCRTC100.robot)
- [tests/peripherals/AndesNCEPLIC100.robot](tests/peripherals/AndesNCEPLIC100.robot)
- [tests/peripherals/LSM330.robot](tests/peripherals/LSM330.robot)
- [tests/platforms/NRF52840.robot](tests/platforms/NRF52840.robot)
- [tests/platforms/OpenTitan-EarlGrey.robot](tests/platforms/OpenTitan-EarlGrey.robot)
- [tests/platforms/SAM4S_XPLAINED.robot](tests/platforms/SAM4S_XPLAINED.robot)
- [tests/platforms/STM32F072b.robot](tests/platforms/STM32F072b.robot)
- [tests/platforms/egis_et171.robot](tests/platforms/egis_et171.robot)
- [tests/tests.yaml](tests/tests.yaml)
- [tests/unit-tests/external-mmu.py](tests/unit-tests/external-mmu.py)
- [tests/unit-tests/external-mmu.robot](tests/unit-tests/external-mmu.robot)
- [tests/unit-tests/gdb/armv8.robot](tests/unit-tests/gdb/armv8.robot)
- [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot](tests/unit-tests/gdb/gdb_reverse_execution_resd.robot)
- [tests/unit-tests/hst-delayed-cpu-registration.robot](tests/unit-tests/hst-delayed-cpu-registration.robot)

</details>



Renode includes an extensive library of pre-built platform definitions covering 100+ hardware platforms across multiple architectures. These definitions are located in the `platforms/` directory and provide ready-to-use emulation targets for popular microcontrollers, SoCs, and development boards. The library spans ARM Cortex-M, Cortex-A, Cortex-R, RISC-V, x86, and other architectures, enabling emulation from simple 8-bit microcontrollers to complex multi-core heterogeneous systems.

For information about the REPL file format used in these definitions, see [REPL Language Syntax](#2.2.1). For details on how these files are processed, see [Platform Creation Pipeline](#2.2.2).

## Library Organization

The platform definitions library is organized into two primary directories:

**Platform Library Organization:**

| Directory | Purpose | Contents |
|-----------|---------|----------|
| `platforms/cpus/` | SoC/MCU definitions | Core platform files defining CPU, memory, and standard peripherals |
| `platforms/boards/` | Development board configurations | Board-specific additions (sensors, displays, external components) |
| `scripts/single-node/` | Ready-to-run scripts | Complete `.resc` scripts that load platforms and binaries |

The `cpus/` directory contains the foundational platform definitions that model the silicon itself. Board definitions in `boards/` extend these with external components present on specific development kits. Scripts in `scripts/single-node/` provide complete examples showing how to instantiate and configure platforms for specific use cases.

**Sources:** [platforms/cpus/stm32f4.repl:1](), [platforms/cpus/nrf52840.repl:1](), [platforms/cpus/sam4s.repl:1](), [scripts/single-node/opentitan-earlgrey.resc:1-32](), [scripts/single-node/nrf52840.resc:1-11]()

## Platform Architecture Coverage

Renode's platform library spans multiple processor architectures and vendors:

```mermaid
graph TB
    subgraph "ARM_Cortex_M_Microcontrollers"
        STM32["STM32 Family<br/>platforms/cpus/stm32*.repl<br/>F0, F1, F4, F7, H7<br/>G0, L0, L5, WBA"]
        Nordic["Nordic Semiconductor<br/>platforms/cpus/nrf52840.repl<br/>Cortex-M4 + Radio"]
        SAM["Microchip SAM<br/>platforms/cpus/sam4s.repl<br/>Cortex-M4 + PDC"]
        Renesas_M["Renesas RA<br/>RA4M1, RA6M5, RA8M1<br/>Cortex-M33"]
    end
    
    subgraph "ARM_Cortex_A_Application_Processors"
        Zynq["Xilinx ZynqMP<br/>platforms/cpus/zynqmp.repl<br/>4x Cortex-A53 + 2x Cortex-R5F"]
        RZ_G2L["Renesas RZ/G2L<br/>platforms/cpus/renesas_rz_g2l.repl<br/>2x Cortex-A55 + Cortex-M33"]
        Versatile["ARM Versatile<br/>Cortex-A9<br/>GIC + PL011"]
    end
    
    subgraph "RISC_V"
        OpenTitan["OpenTitan EarlGrey<br/>platforms/cpus/opentitan-earlgrey.repl<br/>Ibex rv32imcb + Security"]
        Egis["Egis ET171<br/>platforms/cpus/egis_et171.repl<br/>Andes rv32gc_xandes"]
        SiFive["SiFive Cores<br/>FE310, FU540, FU740<br/>RV32/RV64"]
    end
    
    subgraph "x86_and_Other"
        Quark["Intel Quark C1000<br/>platforms/cpus/quark-c1000.repl<br/>x86 Lakemont"]
        MSP430["MSP430X<br/>16-bit MCU"]
    end
```

**Sources:** [platforms/cpus/stm32f4.repl:1](), [platforms/cpus/nrf52840.repl:1](), [platforms/cpus/sam4s.repl:1](), [platforms/cpus/renesas_rz_g2l.repl:1](), [platforms/cpus/opentitan-earlgrey.repl:1](), [platforms/cpus/egis_et171.repl:1](), [platforms/cpus/quark-c1000.repl:1]()

## Using Platform Definitions

Platform definitions are loaded in Renode using commands in `.resc` scripts or interactively via the Monitor:

**Loading a Platform:**
```
mach create "myMachine"
machine LoadPlatformDescription @platforms/cpus/stm32f4.repl
```

**Including Additional Components:**
```
machine LoadPlatformDescriptionFromString "led: Miscellaneous.LED @ gpio0 13"
```

**Loading with Script:**
```
include @scripts/single-node/nrf52840.resc
```

Complete platform initialization typically involves:
1. Creating a machine instance
2. Loading the platform definition (`.repl` file)
3. Loading firmware binary (ELF, HEX, BIN)
4. Configuring peripherals (optional)
5. Starting emulation

**Sources:** [scripts/single-node/nrf52840.resc:1-11](), [scripts/single-node/opentitan-earlgrey.resc:5-30](), [tests/platforms/NRF52840.robot:60-66]()

## Platform Testing

Each platform in the library has corresponding test suites in `tests/` that validate functionality:

**Test Coverage by Platform Type:**

| Test Directory | Platform Coverage | Purpose |
|----------------|-------------------|---------|
| `tests/platforms/` | Board-level tests | Complete boot sequences, peripherals, applications |
| `tests/peripherals/` | Individual peripheral tests | Sensor models, DMA, network controllers |
| `tests/unit-tests/` | Architecture features | CPU instructions, GDB, MPU/MMU, atomics |

Platform tests use Robot Framework with Renode-specific keywords to verify:
- Successful boot and initialization sequences
- UART output validation against expected patterns
- Peripheral operation (GPIO, timers, I2C, SPI)
- Multi-core communication and synchronization
- Operating system behavior (Zephyr, Linux, FreeRTOS)

**Example Platform Test Structure:**
```
tests/platforms/NRF52840.robot          # NRF52840 platform tests
tests/platforms/STM32F4_Discovery.robot # STM32F4 board tests
tests/platforms/OpenTitan-EarlGrey.robot # OpenTitan security tests
tests/platforms/Renesas_RZ_G2L.robot    # RZ/G2L multi-core tests
```

**Sources:** [tests/tests.yaml:7-249](), [tests/platforms/NRF52840.robot:1-307](), [tests/platforms/OpenTitan-EarlGrey.robot:1-328](), [tests/platforms/STM32F072b.robot:1-87]()

## Platform Family Overview

The library is organized around major platform families, each with distinct characteristics:

```mermaid
graph TB
    subgraph "STM32_Family"
        STM32_Core["STM32 Common Components<br/>platforms/cpus/stm32f4.repl<br/>NVIC, STM32_GPIOPort, STM32_Timer<br/>STM32F7_USART, STM32_UART"]
        STM32_F4["STM32F4 Series<br/>Cortex-M4, 192KB RAM, 2MB Flash<br/>ETH, CAN, DMA2D"]
        STM32_F7["STM32F7 Series<br/>Cortex-M7, 384KB RAM<br/>LTDC, DCMI, Crypto"]
        STM32_H7["STM32H7 Series<br/>Cortex-M7 @ 480MHz<br/>Dual-bank Flash, MDMA"]
        STM32_L["STM32L Low-Power<br/>L071, L151, L552<br/>RTC, LCD, Low-power"]
        STM32_WBA["STM32WBA Wireless<br/>Cortex-M33, Bluetooth LE<br/>2.4GHz Radio"]
    end
    
    subgraph "Nordic_nRF52"
        NRF52_Core["NRF52840 Platform<br/>platforms/cpus/nrf52840.repl<br/>Cortex-M4 @ 64MHz"]
        NRF52_Radio["NRF52840_Radio<br/>Bluetooth 5, 802.15.4<br/>-96 dBm sensitivity"]
        NRF52_DMA["EasyDMA Support<br/>NRF52840_UART, NRF52840_SPI<br/>Zero-copy transfers"]
    end
    
    subgraph "Multi_Core_SoCs"
        ZynqMP["Xilinx ZynqMP<br/>platforms/cpus/zynqmp.repl<br/>4x Cortex-A53 + 2x Cortex-R5F<br/>ARM_GenericInterruptController"]
        RZ_G2L_MC["Renesas RZ/G2L<br/>platforms/cpus/renesas_rz_g2l.repl<br/>2x Cortex-A55 + Cortex-M33<br/>RenesasRZG_MHU"]
    end
    
    STM32_Core --> STM32_F4
    STM32_Core --> STM32_F7
    STM32_Core --> STM32_H7
    STM32_Core --> STM32_L
    STM32_Core --> STM32_WBA
    
    NRF52_Core --> NRF52_Radio
    NRF52_Core --> NRF52_DMA
```

**Sources:** [platforms/cpus/stm32f4.repl:1-317](), [platforms/cpus/stm32f746.repl:1-320](), [platforms/cpus/stm32h743.repl:1-500](), [platforms/cpus/stm32l071.repl:1-242](), [platforms/cpus/stm32wba52.repl:1-167](), [platforms/cpus/nrf52840.repl:1-120](), [platforms/cpus/renesas_rz_g2l.repl:1-379]()

## STM32 Family Platforms

The STM32 family represents the most extensive platform coverage in Renode, with support for multiple series spanning Cortex-M0 through Cortex-M7:

**STM32 Series Coverage:**

| Series | CPU Core | Key Features | Example Platform |
|--------|----------|--------------|------------------|
| STM32F0 | Cortex-M0 | Entry-level, CAN, USB | `stm32f0.repl`, `stm32f072b.repl` |
| STM32F1 | Cortex-M3 | Classic series, CAN, USB | `stm32f103.repl` |
| STM32F4 | Cortex-M4F | Ethernet, Camera, Crypto | `stm32f4.repl`, `stm32f429.repl` |
| STM32F7 | Cortex-M7 | High-performance, LTDC, ETH | `stm32f746.repl` |
| STM32H7 | Cortex-M7 | Dual-bank, high-speed, MDMA | `stm32h743.repl` |
| STM32G0 | Cortex-M0+ | Low-power, USB-C PD | `stm32g0.repl` |
| STM32L0/L5 | Cortex-M0+/M33 | Ultra-low-power, LCD | `stm32l071.repl`, `stm32l552.repl` |
| STM32WBA | Cortex-M33 | Bluetooth LE, 2.4GHz radio | `stm32wba52.repl` |

All STM32 platforms share common peripheral implementations:
- `STM32_GPIOPort` with configurable alternate functions
- `STM32_Timer` with multiple channels and PWM
- `STM32F7_USART` with DMA and hardware flow control
- `STM32_UART` for basic UART functionality
- `STM32DMA` and `STM32LDMA` for data movement
- `STM32F4_I2C` and `STM32F7_I2C` for I²C bus masters

For detailed STM32 platform documentation, see [STM32 Family Platforms](#3.1).

**Sources:** [platforms/cpus/stm32f4.repl:1-317](), [platforms/cpus/stm32f0.repl:1-243](), [platforms/cpus/stm32f103.repl:1-176](), [platforms/cpus/stm32f746.repl:1-320](), [platforms/cpus/stm32h743.repl:1-500](), [platforms/cpus/stm32g0.repl:1-243](), [platforms/cpus/stm32l071.repl:1-242](), [platforms/cpus/stm32l552.repl:1-206](), [platforms/cpus/stm32wba52.repl:1-167]()

## Nordic NRF52840 Platform

The NRF52840 is a Bluetooth Low Energy and 802.15.4 capable Cortex-M4 platform with extensive wireless features:

**NRF52840 Key Components:**

```mermaid
graph TB
    nrf_cpu["cpu: CPU.CortexM<br/>cpuType: cortex-m4<br/>platforms/cpus/nrf52840.repl:4-6"]
    nrf_radio["radio: Wireless.NRF52840_Radio<br/>@ sysbus 0x40001000<br/>Bluetooth 5, 802.15.4"]
    nrf_uart["uart0-1: UART.NRF52840_UART<br/>easyDMA: true<br/>DMA-enabled transfers"]
    nrf_gpio["gpio0-1: GPIOPort.NRF52840_GPIO<br/>32 pins per port"]
    nrf_gpiote["gpiote: NRF52840_GPIOTasksEvents<br/>GPIO event system<br/>PPI integration"]
    nrf_i2s["i2s: Sound.NRF52840_I2S<br/>Audio streaming"]
    nrf_pdm["pdm: Sound.NRF52840_PDM<br/>Digital microphone"]
    
    nrf_cpu --> nrf_radio
    nrf_cpu --> nrf_uart
    nrf_cpu --> nrf_gpio
    nrf_gpio --> nrf_gpiote
    nrf_cpu --> nrf_i2s
    nrf_cpu --> nrf_pdm
```

The NRF52840 platform emphasizes:
- **Wireless connectivity** through `NRF52840_Radio` supporting BLE and Thread
- **EasyDMA** functionality in UART, SPI, I2S for zero-CPU-overhead transfers
- **PPI (Programmable Peripheral Interconnect)** via `NRF52840_PPI` for autonomous peripheral interaction
- **Audio capabilities** with I2S and PDM peripherals

For detailed NRF52840 documentation, see [Nordic NRF52840](#3.2).

**Sources:** [platforms/cpus/nrf52840.repl:1-120](), [tests/platforms/NRF52840.robot:1-307]()

## Microchip SAM Family

The SAM family uses PDC (Peripheral DMA Controller) for efficient data transfers and features unique peripheral architectures:

**SAM4S Platform Components:**

| Component | Class | Address | Features |
|-----------|-------|---------|----------|
| CPU | `CPU.CortexM` (cortex-m4) | - | 120MHz operation |
| USART | `UART.SAM_USART` | 0x40024000+ | PDC-enabled serial |
| TC | `Timers.SAM_TC` | 0x40010000+ | 3-channel timer/counter blocks |
| PIO | `GPIOPort.SAM4S_PIO` | 0x400E0E00+ | Parallel I/O controller |
| ADC | `Analog.SAM4S_ADC` | 0x40038000 | 12-bit, multi-channel |
| TWI | `I2C.SAM4S_TWI` | 0x40018000+ | Two-Wire Interface (I²C) |
| EEFC | `Miscellaneous.SAM4S_EEFC` | 0x400E0A00 | Embedded Flash Controller |

The SAM platform's `enablePdc: true` property enables Peripheral DMA Controller functionality for UARTs, allowing autonomous data transfers without CPU intervention.

For detailed SAM family documentation, see [Microchip SAM Family](#3.3).

**Sources:** [platforms/cpus/sam4s.repl:1-129]()

## Multi-Core Heterogeneous Platforms

Renode supports complex multi-core systems with heterogeneous architectures, demonstrating advanced platform modeling:

### Xilinx ZynqMP

The ZynqMP platform combines application processors with real-time cores:

**ZynqMP Architecture:**
- **4× Cortex-A53 @ 1.2GHz** (Application Processing Unit)
- **2× Cortex-R5F @ 533MHz** (Real-Time Processing Unit)
- **ARM_GenericInterruptController** (GICv2) for interrupt distribution
- **256KB On-Chip Memory** shared between cores
- **DDR memory** at 0x00000000 (up to 2GB)

```mermaid
graph TB
    subgraph "Application_Processing_Unit"
        a53_0["cpu0: CPU.ARMv8A<br/>cortex-a53<br/>hartId: 0"]
        a53_1["cpu1: CPU.ARMv8A<br/>cortex-a53<br/>hartId: 1"]
        a53_2["cpu2: CPU.ARMv8A<br/>cortex-a53<br/>hartId: 2"]
        a53_3["cpu3: CPU.ARMv8A<br/>cortex-a53<br/>hartId: 3"]
    end
    
    subgraph "Real_Time_Processing_Unit"
        r5_0["r5_0: CPU.ARMv7R<br/>cortex-r5f<br/>TCM memory"]
        r5_1["r5_1: CPU.ARMv7R<br/>cortex-r5f<br/>TCM memory"]
    end
    
    subgraph "Interconnect"
        gic["gic: ARM_GenericInterruptController<br/>GICv2 with 256 sources<br/>Distributor + CPU interfaces"]
        ocm["ocm: Memory.MappedMemory<br/>@ 0xFFFC0000<br/>256KB shared OCM"]
    end
    
    a53_0 --> gic
    a53_1 --> gic
    a53_2 --> gic
    a53_3 --> gic
    r5_0 --> gic
    r5_1 --> gic
    
    a53_0 --> ocm
    r5_0 --> ocm
```

For detailed ZynqMP documentation, see [Xilinx ZynqMP](#3.4).

**Sources:** [tests/platforms/zynqmp.robot:1-85]()

### Renesas RZ/G2L

The RZ/G2L is a heterogeneous platform combining Cortex-A55, Cortex-M33, and extensive peripheral integration:

**RZ/G2L Architecture:**
- **2× Cortex-A55** (Application cores)
- **1× Cortex-M33** (Real-time core)
- **RenesasRZG_MHU** (Message Handling Unit) for inter-core communication
- **Multiple address spaces** per CPU with TrustZone support
- **Shared peripherals** visible to all cores with security domains

The platform demonstrates advanced multi-registration:
```
scif0: SCI.RenesasRZG_SCIFA @ {
    sysbus new Bus.BusPointRegistration { address: 0x01004B800; cluster: cluster };
    sysbus new Bus.BusPointRegistration { address: 0x4004B800; cpu: cpu_m33 };  // Non-secure
    sysbus new Bus.BusPointRegistration { address: 0x5004B800; cpu: cpu_m33 }   // Secure
}
```

Each peripheral is accessible from different CPU contexts at different addresses, modeling the hardware's memory protection and TrustZone architecture.

For detailed RZ/G2L documentation, see [Renesas RZ/G2L](#3.5).

**Sources:** [platforms/cpus/renesas_rz_g2l.repl:1-379](), [tests/platforms/Renesas_RZ_G2L.robot:1-250]()

## OpenTitan EarlGrey Platform

OpenTitan is an open-source silicon root-of-trust platform emphasizing security and cryptographic features:

**OpenTitan EarlGrey Components:**

| Component | Class | Features |
|-----------|-------|----------|
| CPU | `CPU.IbexRiscV32` (rv32imacb) | Ibex RISC-V core with bit manipulation |
| ROM Controller | `OpenTitan_ROMController` | Scrambled ROM with integrity checking |
| Flash Controller | `OpenTitan_FlashController` | Multi-region flash with scrambling |
| KMAC | `OpenTitan_KMAC` | SHA-3/SHAKE/cSHAKE accelerator |
| AES | `OpenTitan_AES` | Hardware AES-128/192/256 |
| HMAC | `OpenTitan_HMAC` | HMAC-SHA256 engine |
| Key Manager | `OpenTitan_KeyManager` | Hierarchical key derivation |
| CSRNG | `OpenTitan_CSRNG` | Cryptographically secure RNG |
| Alert Handler | `OpenTitan_AlertHandler` | System-wide alert management |
| OTP Controller | `OpenTitan_OneTimeProgrammableMemoryController` | Fuse values and secrets |
| Life Cycle Controller | `OpenTitan_LifeCycleController` | Device lifecycle management |
| OTBN | `OpenTitan_BigNumberAccelerator` | Cryptographic coprocessor |

OpenTitan platforms model complex security architectures with extensive cryptographic acceleration. The platform includes 184 interrupt sources routed through a PLIC with multiple privilege levels.

For detailed OpenTitan documentation, see [OpenTitan EarlGrey](#3.6).

**Sources:** [platforms/cpus/opentitan-earlgrey.repl:1-331](), [tests/platforms/OpenTitan-EarlGrey.robot:1-328]()

## RISC-V Platforms

Beyond OpenTitan, Renode includes several RISC-V platforms demonstrating the architecture's diversity:

**RISC-V Platform Examples:**

```mermaid
graph TB
    subgraph "Andes_Cores"
        et171["Egis ET171<br/>platforms/cpus/egis_et171.repl<br/>rv32gc_xandes<br/>AndesATCPIT100, AndesATCGPIO100"]
    end
    
    subgraph "SiFive_Cores"
        fe310["SiFive FE310<br/>rv32imac<br/>PLIC, PRCI, GPIO"]
        fu540["SiFive FU540<br/>rv64gc<br/>U54 cores + S7 core"]
    end
    
    subgraph "LiteX_Platforms"
        vexriscv["LiteX VexRiscv<br/>Configurable RISC-V<br/>Litex SoC builder"]
    end
```

The Egis ET171 platform demonstrates vendor-specific RISC-V extensions with Andes custom peripherals:
- `AndesATCPIT100` - Programmable Interval Timer
- `AndesATCGPIO100` - GPIO controller
- `AndesATCWDT200_Watchdog` - Watchdog timer
- `AndesATCRTC100` - Real-time clock
- `AndesNCEPLIC100` - PLIC variant with 1023 sources

For additional platform documentation, see [Other Supported Platforms](#3.7).

**Sources:** [platforms/cpus/egis_et171.repl:1-83](), [tests/platforms/egis_et171.robot:1-34](), [tests/peripherals/AndesATCPIT100.robot:1-83](), [tests/peripherals/AndesATCGPIO100.robot:1-37]()

## Intel Quark x86 Platform

The Quark C1000 demonstrates x86 architecture support in Renode with a Lakemont core:

**Quark C1000 Platform:**
- **CPU:** x86 Lakemont core (32-bit, no segmentation)
- **Memory:** 8KB SRAM, 384KB ROM
- **Peripherals:** GPIO, UART (NS16550 compatible), I2C, SPI
- **Timers:** HPET (High Precision Event Timer)

The platform models Intel's ultra-low-power x86 microcontroller targeting IoT applications. It uses standard x86-compatible peripherals like NS16550 UART while providing microcontroller-style integration.

**Sources:** [platforms/cpus/quark-c1000.repl:1-83](), [tests/platforms/QuarkC1000.robot:1-50]()

## Platform Inheritance and Extension

The platform library extensively uses inheritance to reduce duplication:

**Inheritance Examples:**

```mermaid
graph TB
    subgraph "STM32_Inheritance_Chain"
        stm32f4_base["platforms/cpus/stm32f4.repl<br/>Base STM32F4 platform<br/>All common peripherals"]
        stm32f429["platforms/cpus/stm32f429.repl<br/>using ./stm32f4.repl<br/>+ LTDC display controller"]
        stm32f412["platforms/cpus/stm32f412.repl<br/>using ./stm32f4.repl<br/>Modified timer frequencies"]
    end
    
    stm32f4_base --> stm32f429
    stm32f4_base --> stm32f412
```

Child platforms use the `using` directive to include parent definitions:
```
using "./stm32f4.repl"

ltdc: Video.STM32LTDC @ sysbus 0x40016800
    -> nvic@88
```

This pattern allows:
- **Property override:** Change frequencies, sizes, or configurations
- **Component addition:** Add peripherals not in the base platform
- **Component removal:** Shadow unwanted components (advanced)

**Sources:** [platforms/cpus/stm32f429.repl:1-12](), [platforms/cpus/stm32f412.repl:1-39]()

## Platform Usage in Tests

Platform descriptions are loaded in test scripts using the `LoadPlatformDescription` or `LoadPlatformDescriptionFromString` commands:

**From File:**
```robot
Execute Command    machine LoadPlatformDescription @platforms/cpus/nrf52840.repl
```

**Inline Definition:**
```robot
${PLATFORM}=  SEPARATOR=
...  """
...  using "platforms/cpus/nrf52840.repl"
...  
...  adxl372: Sensors.ADXL372 @ spi2
...  
...  gpio0:
...      22 -> adxl372@0 // CS
...  """

Execute Command    machine LoadPlatformDescriptionFromString ${PLATFORM}
```

**Sources:** [tests/platforms/NRF52840.robot:60-66](), [tests/platforms/NRF52840.robot:28-36](), [tests/platforms/STM32F072b.robot:9-15]()

## Platform-Specific Peripheral Models

Different platform families require specific peripheral implementations:

| Peripheral Type | STM32F4 | STM32F7/L0 | STM32H7 | NRF52840 | SAM4S |
|----------------|---------|------------|---------|----------|--------|
| UART | `STM32_UART` | `STM32F7_USART` | `STM32F7_USART` | `NRF52840_UART` | `SAM_USART` |
| I2C | `STM32F4_I2C` | `STM32F7_I2C` | `STM32F7_I2C` | `NRF52840_I2C` | `SAM4S_TWI` |
| SPI | `STM32SPI` | `STM32SPI` | `STM32H7_SPI` | `NRF52840_SPI` | `SAM_SPI` |
| GPIO | `STM32_GPIOPort` | `STM32_GPIOPort` | `STM32_GPIOPort` | `NRF52840_GPIO` | `SAM4S_PIO` |
| Timer | `STM32_Timer` | `STM32_Timer` | `STM32_Timer` | `NRF52840_Timer` | `SAM_TC` |
| ADC | `STM32F0_ADC` | `STM32F0_ADC` | `STM32F0_ADC` | N/A | `SAM4S_ADC` |

**Sources:** [platforms/cpus/stm32f4.repl:16-147](), [platforms/cpus/stm32h743.repl:193-244](), [platforms/cpus/nrf52840.repl:8-59](), [platforms/cpus/sam4s.repl:35-108]()

## Multi-Region Peripheral Mapping

Complex peripherals may require multiple address regions:

```
ethernet: Network.SynopsysDWCEthernetQualityOfService @ {
    sysbus 0x40028000;
    sysbus new Bus.BusMultiRegistration { address: 0x40028C00; size: 0x200; region: "mtl" };
    sysbus new Bus.BusMultiRegistration { address: 0x40029000; size: 0x200; region: "dma" }
}
    systemClockFrequency: 50000000
    -> nvic@61
```

The `BusMultiRegistration` allows named regions within the peripheral's address space.

**Sources:** [platforms/cpus/stm32h743.repl:369-377]()

## Python Peripheral Stubs

For peripherals not yet implemented, Python stubs can provide minimal functionality:

```
rcc: Python.PythonPeripheral @ sysbus 0x40021000
    size: 0x400
    initable: true
    script: '''
if request.IsInit:
    lastVal = 0
elif request.IsRead:
    lastVal = 1 - lastVal
    request.Value = lastVal * 0xFFFFFFFF
'''
```

This pattern is useful for clock/reset controllers where software only needs to see expected register values.

**Sources:** [platforms/cpus/stm32f0.repl:173-191](), [platforms/cpus/stm32g0.repl:194-237]()

## Tagged Memory Regions

The `Tag` directive creates named memory regions for unimplemented peripherals:

```
sysbus:
    init:
        Tag <0x40000000, 0x4000> "HSMCI"
        Tag <0x40004000, 0x4000> "SSC"
        Tag <0x40020000, 0x4000> "PWM"
```

Tagged regions log accesses at the debug level and can optionally return fixed values:

```
Tag <0x100000a0, 0x100000a3> "DEVICEADDRTYPE" 0x1
Tag <0x100000a4, 0x100000a7> "DEVICEADDR[0]" 0xAABBCCDD
```

**Sources:** [platforms/cpus/sam4s.repl:110-129](), [platforms/cpus/nrf52840.repl:116-119]()

---

