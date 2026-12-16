<!-- source: DeepWiki mcp.deepwiki.com · repo Theldus/bread · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [constants.inc](constants.inc)
- [dbg.asm](dbg.asm)
- [gdb.c](gdb.c)

</details>



This leaf page provides comprehensive technical definitions for BREAD-specific terms, architectural components, communication protocols, hardware interfaces, and assembly/C implementation constants. Each entry includes code pointers and functional descriptions.

---

## Architectural & System Terms

### Bridge
The host-side C application running on Linux that acts as a translation layer between GDB (using the GDB Remote Serial Protocol over TCP sockets) and the BREAD compact serial protocol.
- **Implementation**: Defined across `gdb.c` [gdb.c:1-262](), `net.c`, and `main.c`.
- **Sources**: `README.md:20-34`, `gdb.c:1-262`

### Stub
The target-side, bare-metal 16-bit real-mode assembly debugger (`dbg.asm`) injected into BIOS ROM or executable binaries. It handles CPU exceptions, manages hardware breakpoints, and interfaces directly with the UART and PIC.
- **Implementation**: Defined in `dbg.asm` [dbg.asm:23-116]().
- **Sources**: `README.md:20-24`, `dbg.asm:23-116`

### UART
Universal Asynchronous Receiver-Transmitter. Configured at base port `0x3F8` (`UART_BASE`) with a baud rate of 115200 to handle serial communication between the target machine and the host bridge.
- **Implementation**: Port definitions and divisor calculations are located in `constants.inc` [constants.inc:158-193]().
- **Sources**: `constants.inc:158-193`

### PIC
Programmable Interrupt Controller (Intel 8259). Master (`PIC1` at `0x20`) and slave (`PIC2` at `0xA0`) controllers. The master PIC is configured to receive hardware interrupts from COM1 (`handler_int4_com1`), requiring an End-of-Interrupt (EOI) command (`0x20`) upon handling.
- **Implementation**: Constants in `constants.inc` [constants.inc:195-202](); EOI handling in `dbg.asm` [dbg.asm:274-279]().
- **Sources**: `constants.inc:195-202`, `dbg.asm:274-279`

### IDT
Interrupt Descriptor Table. The stub saves the original IDT pointer via `sidt` and patches interrupt vector `1` (`handler_int1`) for debug exceptions and vector `36` (`handler_int4_com1`) for serial interrupts.
- **Implementation**: IDT setup and patching logic in `dbg.asm` [dbg.asm:53-96]().
- **Sources**: `dbg.asm:53-96`

---

## Hardware & Debugging Registers

### DR0-DR7
x86 Debug Registers. BREAD utilizes `DR7` for hardware breakpoint and watchpoint control configuration (`DR7_LE_GE`, `DR7_L0`, etc.).
- **Implementation**: Constants defined in `constants.inc` [constants.inc:130-136](); initialization in `dbg.asm` [dbg.asm:98-100]().
- **Sources**: `constants.inc:130-136`, `dbg.asm:98-100`

---

## Opcodes & Protocol Constants

### STOP_OPC
A special instruction patch sequence (`0x90fdebf4`) consisting of `nop` (`0x90`), `hlt` (`0xf4`), and a self-jumping loop `jmp $` (`0xeb 0xfd`). Used in non-polling mode to trap execution flow when a breakpoint or stop event is hit.
- **Implementation**: Defined in `constants.inc` [constants.inc:207-210](); patched into memory in `gdb.c` [gdb.c:133-136]() and `dbg.asm`.
- **Sources**: `constants.inc:207-210`, `gdb.c:133-136`

### MSG_* Opcodes
Compact binary command opcodes sent over the serial link between the bridge and the target stub (e.g., `MSG_SINGLE_STEP`, `MSG_READ_MEM`, `MSG_CONTINUE`, `MSG_WRITE_MEM`).
- **Implementation**: Defined in `constants.inc` [constants.inc:215-227](); parsed and dispatched in `gdb.c` and `dbg.asm`.
- **Sources**: `constants.inc:215-227`

### STATE_*
State machine identifiers tracking command parsing and execution states on both the target (`dbg.asm`) and host (`gdb.c`) sides (e.g., `STATE_DEFAULT`, `STATE_READ_MEM`, `STATE_WRITE_MEM`, `STATE_SW_BREAKPOINT`).
- **Implementation**: Constants defined in `constants.inc` [constants.inc:230-236]() and `gdb.c` [gdb.c:51-60]().
- **Sources**: `constants.inc:230-236`, `gdb.c:50-60`

---

## Macros & Utility Functions

### TO_PHYS
A C preprocessor macro used by the host bridge to convert a real-mode segment:offset pair (`SEG:OFF`) into a linear 32-bit physical address.
- **Implementation**: Defined in `gdb.c` [gdb.c:37-39]().
- **Sources**: `gdb.c:37-39`

### Polling vs Interrupt Mode
Execution modes determined by the presence or absence of the `UART_POLLING` build flag. In polling mode, the target busy-waits on the UART Line Status Register (`UART_LSR`). In interrupt mode, serial input triggers hardware interrupt `IRQ4` via the PIC.
- **Implementation**: Controlled via `Makefile` build flags and conditional assembly blocks in `dbg.asm` [dbg.asm:88-96]().
- **Sources**: `dbg.asm:88-96`, `README.md`

### Symbolify
A Python companion tool (`symbolify.py`) that parses text files containing address-to-label mappings (such as `symbols/ami_ipm41d3.txt`) and generates a minimal ELF symbol file loadable into GDB via `add-symbol-file`.
- **Implementation**: Described and utilized per `README.md` [README.md:60-98]().
- **Sources**: `README.md:60-98`

### Warm Reboot
A debugging technique where the CPU execution state is reset by jumping to the real-mode reset vector (`F000:FFF0`), allowing debugging of BIOS initialization paths while BREAD remains resident in ROM/RAM.
- **Implementation**: Described in `README.md` [README.md:109-110]().
- **Sources**: `README.md:109-110`

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Bridge & Stub)
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Bridge"]
        B["Target Stub"]
        C["UART Interface"]
    end

    subgraph Code_Entity_Space
        D["gdb.c / net.c"]
        E["dbg.asm"]
        F["constants.inc"]
    end

    A -->|"implemented by"| D
    B -->|"implemented by"| E
    C -->|"configured by"| F
```
Sources: `README.md:20-34`, `gdb.c:1-262`, `dbg.asm:23-116`, `constants.inc:158-193`

### Diagram 2: Protocol & State Machine Flow
```mermaid
graph TD
    subgraph Protocol_Mapping
        G["GDB RSP Client"] -->|"TCP"| H["bridge: gdb_fd"]
        H -->|"Serial Protocol MSG_*"| I["stub: handler_int4_com1"]
        I -->|"State Transition STATE_*"| J["dbg.asm State Machine"]
    end
```
Sources: `gdb.c:1-262`, `dbg.asm:274-299`, `constants.inc:215-236`