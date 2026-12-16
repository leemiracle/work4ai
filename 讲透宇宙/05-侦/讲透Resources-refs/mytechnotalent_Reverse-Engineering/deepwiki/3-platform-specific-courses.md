<!-- source: DeepWiki mcp.deepwiki.com · repo mytechnotalent/Reverse-Engineering · page 3 Platform-Specific Courses · fetched 2026-11-16 -->

# Platform-Specific Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an overview of the platform-specific courses available in the Reverse-Engineering repository. Unlike architecture-specific courses (covered in [Architecture-Specific Courses](#2)) which focus on instruction sets and assembly language for specific processor architectures, these courses focus on specific operating systems, embedded platforms, and programming languages. They provide specialized knowledge for reverse engineering in particular environments.

## Overview of Platform-Specific Courses

The platform-specific courses are organized into three main categories:

```mermaid
graph TD
    PS["Platform-Specific Courses"] --> ES["Embedded Systems Courses"]
    PS --> LS["Language-Specific Courses"]
    PS --> WH["Windows Hacking Course"]
    
    ES --> PH["Pico Hacking<br>Raspberry Pi Pico W"]
    ES --> EA["Embedded Assembler<br>STM32F401CCU6"]
    ES --> EH["Embedded Hacking<br>Raspberry Pi Pico W"]
    ES --> HB["Hacking Bits<br>ATmega328P"]
    ES --> RP23["RP2350 Driver Courses<br>ARM & RISC-V"]
    
    LS --> GH["Go Hacking<br>x64 Architecture"]
    LS --> RH["Rust Hacking<br>x64 Architecture"]
    LS --> EW["Embedded Wasm<br>Bare-Metal RP2350"]
    
    WH --> WHA["Windows API<br>x86/x64 Assembly"]
```

Sources: [README.md:1013-1659](), [README.md:1271-1410](), [README.md:1117-1267](), [README.md:84-94]()

## Embedded Systems Courses

The embedded systems courses focus on reverse engineering techniques specific to embedded platforms including microcontrollers and IoT devices. These courses cover both debugging and hacking of firmware and provide hands-on experience with real hardware.

For details, see [Embedded Systems Courses](#3.1).

### Embedded Systems Course Progression

```mermaid
graph LR
    Start["Start Learning"] --> Basic["Basic Concepts"]
    Basic --> Choose["Choose Hardware"]
    
    Choose --> PicoW["RP2040 / RP2350"]
    Choose --> STM32["STM32F401CCU6"]
    Choose --> ATmega["ATmega328P"]
    
    PicoW --> PH["Pico Hacking Course<br>MicroPython"]
    PicoW --> EH["Embedded Hacking Course<br>C/C++"]
    PicoW --> RP23D["RP2350 Driver Courses<br>ARM/RISC-V"]
    
    STM32 --> EA["Embedded Assembler Course<br>ARM Assembly"]
    
    ATmega --> HB["Hacking Bits Course<br>AVR C/Assembly"]
    
    RP23D --> UART["UART Driver"]
    RP23D --> BLINK["Blink Driver"]
    RP23D --> BTN["Button Driver"]
```

Sources: [README.md:1013-1114](), [README.md:1416-1471](), [README.md:1476-1659](), [README.md:1664-1715](), [README.md:84-89]()

### Key Embedded Platforms
*   **Pico Hacking/Embedded Hacking**: Focuses on the Raspberry Pi Pico (RP2040) using MicroPython and C/C++. [README.md:1013-1114](), [README.md:1476-1659]()
*   **RP2350 Driver Courses**: Deep dive into hardware abstraction for the new RP2350 chip, supporting both ARM and RISC-V (Hazard3) architectures. [README.md:84-89]()
*   **Embedded Assembler**: Focuses on STM32F401CCU6 and ARM assembly programming, including interrupt handling and ELF analysis. [README.md:1416-1471]()
*   **Hacking Bits**: Focuses on the ATmega328P (AVR), bridging electronics fundamentals with driver development. [README.md:1664-1715]()

## Language-Specific Courses

The language-specific courses focus on reverse engineering applications written in modern programming languages. These courses are valuable for understanding how higher-level language constructs translate to machine code.

For details, see [Language-Specific Courses](#3.2).

### Language Course Structure

```mermaid
graph LR
    LS["Language-Specific Courses"] --> GH["Go Hacking"]
    LS --> RH["Rust Hacking"]
    LS --> WASM["WebAssembly"]
    
    GH --> GH1["Primitive Types"]
    GH --> GH2["Control Flow"]
    
    RH --> RH1["Scalar/Compound Types"]
    RH --> RH2["Embassy Async Rust"]
    
    WASM --> W1["Bare-Metal Wasm"]
    WASM --> W2["RP2350 UART/Blinky"]
```

Sources: [README.md:1271-1331](), [README.md:1336-1410](), [README.md:90-94]()

### Key Language Topics
*   **Go Hacking**: Analysis of Go's runtime, memory management, and primitive types on x64. [README.md:1271-1331]()
*   **Rust Hacking**: Covers ownership, scalar/compound types, and control flow. Includes **Embedded Rust** using the Embassy async runtime for microcontrollers like the micro:bit. [README.md:1336-1410](), [README.md:78-79]()
*   **WebAssembly (Wasm)**: Exploration of bare-metal Wasm on the RP2350, covering UART Echo, Blinky, and Servo control. [README.md:90-94]()

## Windows Hacking Course

The Windows Hacking Course focuses on reverse engineering Windows applications, with particular emphasis on the Windows API and its implementation in both x86 and x64 environments.

For details, see [Windows Hacking Course](#3.3).

### Windows API Course Structure

```mermaid
graph TD
    WH["Windows Hacking Course"] --> WPDF["Hacking_Windows.pdf"]
    WH --> WHI["Introduction<br>MessageBoxA"]
    WH --> WHD["Directory Ops<br>CreateDirectoryW"]
    WH --> WHF["File Management<br>CreateFileW/WriteFile"]
    
    WHI --> WHI86["x86 Assembly"]
    WHI --> WHI64["x64 Assembly"]
    
    WHD --> WHD86["x86 Debugging"]
    WHD --> WHD64["x64 Debugging"]
```

Sources: [README.md:13-17](), [README.md:1117-1267]()

### Windows API Function Coverage
The course systematically covers major Windows API functions (e.g., `MessageBoxA`, `CreateDirectoryW`, `CopyFileW`, `WriteFile`) using a consistent approach of debugging and then hacking the implementation in both x86 and x64 assembly. [README.md:1117-1267]()

## Integration with Learning Paths

The platform-specific courses integrate with the architecture-specific courses to provide a comprehensive reverse engineering education.

```mermaid
flowchart LR
    Start([Begin Learning]) --> Basics["Basic RE Concepts"]
    Basics --> Choose["Choose Learning Path"]
    
    Choose --> Arch["Architecture Path"]
    Choose --> Platform["Platform Path"]
    
    Arch --> X86["x86 / x64"]
    Arch --> ARM["ARM-32 / ARM-64"]
    Arch --> RISCV["RISC-V"]
    
    Platform --> Embedded["Embedded Systems"]
    Platform --> Languages["Languages"]
    Platform --> Windows["Windows API"]
    
    Embedded -.-> RISCV
    Embedded -.-> ARM
    Windows -.-> X86
    Languages -.-> X86
```

Sources: [README.md:68-94](), [README.md:1013-1659]()

## Summary

The platform-specific courses in the Reverse-Engineering repository provide targeted knowledge for reverse engineering in specific environments, complementing the low-level architecture courses with practical application on Windows, modern languages, and various embedded microcontrollers.

Sources: [README.md:1013-1659](), [README.md:1271-1410](), [README.md:1117-1267]()

---

