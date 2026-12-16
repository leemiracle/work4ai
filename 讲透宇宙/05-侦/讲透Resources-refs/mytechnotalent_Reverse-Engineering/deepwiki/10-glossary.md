<!-- source: DeepWiki mcp.deepwiki.com · repo mytechnotalent/Reverse-Engineering · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe)
- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64)
- [0x0011-createfile-x64 Debug/0x0011-createfile.exe](0x0011-createfile-x64 Debug/0x0011-createfile.exe)
- [0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64](0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe](0x0012-writefile-x64 Debug/0x0012-writefile.exe)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64](0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2](0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.til](0x0012-writefile-x64 Debug/0x0012-writefile.exe.til)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [dynamic RE schematic.fzz](dynamic RE schematic.fzz)
- [dynamic RE schematic.png](dynamic RE schematic.png)
- [oled and button schematic.fzz](oled and button schematic.fzz)
- [oled and button schematic.png](oled and button schematic.png)
- [reversing-for-everyone.pdf](reversing-for-everyone.pdf)
- [static RE schematic.fzz](static RE schematic.fzz)
- [static RE schematic.png](static RE schematic.png)

</details>



This glossary provides definitions for codebase-specific terminology, domain concepts, and technical jargon used throughout the `Reverse-Engineering` repository. It serves as a reference for onboarding engineers to understand the relationship between architectural concepts and their implementation in the provided tutorials and tools.

## Core Domain Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Static Analysis** | The process of analyzing a binary without executing it, often using tools like IDA Pro to examine the instruction flow. | [README.md:105-108]() |
| **Dynamic Analysis** | The process of analyzing a binary while it is running, typically using a debugger (GDB, x64dbg) to observe memory and register changes. | [README.md:105-108]() |
| **PE (Portable Executable)** | The standard file format for executables, object code, and DLLs in Windows. Examples in this repo include x86 and x64 variants. | [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:1-3]() |
| **Calling Convention** | A scheme for how functions receive parameters and return results (e.g., `__stdcall` for Windows x86 API, `fastcall` for x64). | [README.md:165-167]() |
| **Shadow Stack** | A mechanism used in x64 calling conventions where space is reserved on the stack for the first four registers (RCX, RDX, R8, R9). | [README.md:72-72]() |

### Code Entity Space: Windows API Mapping
The following diagram bridges the natural language Windows API concepts to the specific binary and analysis files found in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["File Creation"]
        B["File Writing"]
        C["GUI Alerts"]
    end

    subgraph "Code Entity Space"
        A --> CF["0x0011-createfile.exe"]
        B --> WF["0x0012-writefile.exe"]
        C --> HW["0x0001-hello_world-x86.exe"]
        
        CF -.-> IDACF["0x0011-createfile.exe.i64"]
        WF -.-> IDAWF["0x0012-writefile.exe.i64"]
        HW -.-> IDAHW["0x0001-hello_world-x86.exe.i64"]
    end
```
**Sources:** [0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64:1-5](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64:1-5](), [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64:1-5]()

---

## Architecture-Specific Jargon

### x86 / x64
*   **General-purpose Registers**: EAX, EBX, ECX, EDX (x86) and RAX, RBX, RCX, RDX (x64) used for arithmetic and data movement [README.md:145-148]().
*   **Instruction Pointer**: `EIP` (x86) or `RIP` (x64), which holds the memory address of the next instruction to execute [README.md:155-158]().
*   **Segment Registers**: CS, DS, SS, ES, FS, GS used to point to segments of memory [README.md:150-153]().

### ARM-32 / ARM-64
*   **CPSR (Current Program Status Register)**: Holds condition flags and control bits for the current processor state [README.md:214-217]().
*   **Link Register (LR)**: Holds the return address when a subroutine is called [README.md:219-222]().
*   **AAPCS**: Procedure Call Standard for the ARM 64-bit Architecture, defining register usage and stack alignment [README.md:73-73]().

### RISC-V
*   **Hazard3**: The specific RISC-V core used in the RP2350 (Raspberry Pi Pico 2) [README.md:83-83]().
*   **rv32ic**: The RISC-V 32-bit instruction set with "C" (Compressed) instruction support [README.md:2.5-2.5]().

---

## Embedded Systems Concepts

### Microcontroller Peripherals
*   **GPIO (General Purpose Input/Output)**: Pins used to interact with buttons, LEDs, and other hardware [README.md:86-89]().
*   **UART (Universal Asynchronous Receiver-Transmitter)**: A hardware communication protocol used for serial data transfer [README.md:84-85]().
*   **I2C (Inter-Integrated Circuit)**: A synchronous, multi-master, multi-slave, packet switched, single-ended, serial communication bus used for the OLED display [oled and button schematic.fzz:1-11]().

### Hardware-to-Software Interface
The following diagram maps physical hardware components described in schematics to the driver logic in the codebase.

```mermaid
graph LR
    subgraph "Hardware Space (Fritzing)"
        PICO["RP2350/Pico"]
        OLED["OLED 128x64 I2C"]
        BTN["Rotary Encoder/Button"]
    end

    subgraph "Software Space (Drivers)"
        PICO --> UART_DRV["RP2350 UART Driver"]
        OLED --> I2C_BUS["I2C Communication Layer"]
        BTN --> BTN_DRV["RP2350 Button Driver"]
    end

    subgraph "Code Entities"
        UART_DRV --- U_SRC["Lesson 84: UART Driver Course"]
        BTN_DRV --- B_SRC["Lesson 88: Button Driver Course"]
    end
```
**Sources:** [README.md:84-89](), [oled and button schematic.fzz:1-15](), [oled and button schematic.png:1-14]()

---

## Tool-Specific Vocabulary

*   **IDA Pro (.i64)**: The primary tool for static analysis. The `.i64` files in the repository are IDA database files containing comments, renamed functions, and cross-references for analyzed binaries [0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64:1-5]().
*   **Fritzing (.fzz)**: An open-source hardware design tool. The `.fzz` files contain the breadboard layouts and schematics for the Pico hacking projects [oled and button schematic.fzz:1-10]().
*   **GDB (GNU Debugger)**: Used for dynamic analysis of Linux/ARM binaries to examine memory and instructions [README.md:135-138]().
*   **Embassy**: An asynchronous runtime for embedded Rust used in the Pico W and micro:bit courses [README.md:78-79]().

## Security and AI Terminology

*   **Agentic AI Security**: Research into the security implications of AI agents using protocols like MCP (Model Context Protocol) [README.md:9.2-9.2]().
*   **HNN (Hacking Neural Networks)**: Techniques for reverse engineering machine learning models to identify vulnerabilities or modify behavior [README.md:9.1-9.1]().
*   **CTF (Capture The Flag)**: Hacking challenges (0x00001 through 0x00009) designed to test reverse engineering skills across different platforms [README.md:46-56]().

**Sources:** [README.md:1-200](), [reversing-for-everyone.pdf:1-15](), [oled and button schematic.fzz:1-46]()