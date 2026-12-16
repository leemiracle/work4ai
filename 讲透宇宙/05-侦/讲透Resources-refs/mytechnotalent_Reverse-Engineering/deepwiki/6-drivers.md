<!-- source: DeepWiki mcp.deepwiki.com · repo mytechnotalent/Reverse-Engineering · page 6 Drivers · fetched 2026-11-16 -->

# Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the driver implementations included in the Reverse-Engineering repository. These drivers function as low-level interface software for various microcontrollers, primarily focusing on the ATmega328P (8-bit AVR) and STM32F4 (32-bit ARM Cortex-M4) architectures. The repository also includes modern driver courses for the RP2350 (ARM and RISC-V). These drivers demonstrate hardware control for peripherals such as UART, GPIO (Blink/Button), and displays, bridging the gap between high-level logic and register-level hardware manipulation.

For detailed implementation specifics, refer to the child pages:
- [ATmega328P Drivers](#6.1) — Details on 8-bit AVR assembly drivers for GPIO and UART.
- [STM32F4 Drivers](#6.2) — Details on 32-bit ARM drivers and the Embedded Assembler course content.

## Driver Ecosystem Overview

The repository organizes drivers by architecture and peripheral type. Recent additions include comprehensive driver courses for the RP2350 microcontroller, supporting both its ARM and RISC-V cores.

```mermaid
graph TD
    subgraph "Code Entity Space"
        DRV_ROOT["Drivers & Driver Courses"]
        AVR_DRV["AVR Drivers"]
        STM_DRV["STM32F4 Drivers"]
        RP_DRV["RP2350 Drivers"]
        WASM_DRV["Embedded Wasm Drivers"]
    end

    subgraph "Hardware/Platform Space"
        ATmega328P["ATmega328P (8-bit)"]
        STM32F4_HW["STM32F4 (ARM-32)"]
        RP2350_HW["RP2350 (ARM/RISC-V)"]
    end

    DRV_ROOT --> AVR_DRV
    DRV_ROOT --> STM_DRV
    DRV_ROOT --> RP_DRV
    DRV_ROOT --> WASM_DRV

    AVR_DRV -.-> ATmega328P
    STM_DRV -.-> STM32F4_HW
    RP_DRV -.-> RP2350_HW
    
    class DRV_ROOT,AVR_DRV,STM_DRV,RP_DRV,WASM_DRV emphasis
```
Sources: [README.md:80-94]()

## Driver Architectures

The drivers are implemented across different languages and execution environments, ranging from pure assembly to WebAssembly (Wasm).

### ATmega328P Drivers
These drivers focus on the 8-bit AVR architecture. They are primarily written in AVR assembly to demonstrate direct register control of the ATmega328P's peripherals.
- **GPIO**: Basic pin manipulation for blinking LEDs and reading inputs.
- **UART**: Serial communication for debugging and data transfer.
- **I2C/SSD1306**: Interfacing with OLED displays.

For details, see [ATmega328P Drivers](#6.1).
Sources: [README.md:3-3](), [README.md:80-80]()

### STM32F4 Drivers
Targeting the ARM Cortex-M4, these drivers are part of the "Embedded Assembler Course". They cover more complex 32-bit peripheral management, including nested interrupts and persistent storage.
- **Flash Driver**: Persistent data storage in internal flash.
- **Interrupts**: Handling button presses via hardware interrupts.
- **LoRa**: Wireless communication using UART-based LoRa modules.

For details, see [STM32F4 Drivers](#6.2).
Sources: [README.md:80-81]()

### RP2350 Drivers (ARM & RISC-V)
The repository features specialized driver courses for the RP2350, providing parallel implementations for both the ARM and RISC-V architectures.
- **UART Driver**: `RP2350 UART Driver Course` [README.md:84-85]()
- **Blink Driver**: `RP2350 Blink Driver Course` [README.md:86-87]()
- **Button Driver**: `RP2350 Button Driver Course` [README.md:88-89]()

### WebAssembly (Wasm) Drivers
A unique section of the repository explores "Bare-Metal Wasm", where drivers are implemented to run within a Wasm environment on microcontrollers.
- **UART Echo**: `Embedded Wasm UART Echo Course` [README.md:91-91]()
- **Blinky**: `Embedded Wasm Blinky Course` [README.md:92-92]()
- **Servo**: `Embedded Wasm Servo Course` [README.md:94-94]()

## Driver Implementation Map

The following diagram maps the logical driver types to the specific course entities and architectures found in the codebase.

```mermaid
graph LR
    subgraph "Peripheral Logic"
        UART["UART/Serial"]
        GPIO["GPIO (Blink/Button)"]
        DISP["Display/OLED"]
    end

    subgraph "Course Entities"
        AVR_ASM["AVR Assembly Drivers"]
        STM_EMB["Embedded Assembler Course"]
        RP_ARM["RP2350 ARM Drivers"]
        RP_RV["RP2350 RISC-V Drivers"]
        WASM_EMB["Embedded Wasm Drivers"]
    end

    UART --- AVR_ASM
    UART --- RP_ARM
    UART --- RP_RV
    UART --- WASM_EMB

    GPIO --- AVR_ASM
    GPIO --- STM_EMB
    GPIO --- RP_ARM
    GPIO --- RP_RV
    GPIO --- WASM_EMB

    DISP --- AVR_ASM
    DISP --- STM_EMB
```
Sources: [README.md:80-94]()

## Summary Table

| Architecture | Language/Format | Key Peripherals | Related Course |
|--------------|-----------------|-----------------|----------------|
| **AVR (8-bit)** | Assembly | UART, GPIO, SSD1306 | Embedded Assembler |
| **ARM-32** | Assembly/C | Flash, LoRa, Interrupts | Embedded Hacking |
| **RP2350 (ARM)** | C/Assembly | UART, Blink, Button | RP2350 Driver Course |
| **RISC-V** | C/Assembly | UART, Blink, Button | RP2350 RISC-V Course |
| **Wasm** | WebAssembly | UART, Servo, Blink | Embedded Wasm Course |

Sources: [README.md:80-94]()

---

