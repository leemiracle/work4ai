<!-- source: DeepWiki mcp.deepwiki.com · repo Theldus/bread · page 2 Target-Side Debugger (dbg.asm) · fetched 2026-11-16 -->

# Target-Side Debugger (dbg.asm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [constants.inc](constants.inc)
- [dbg.asm](dbg.asm)

</details>



## Purpose and Scope

This page provides a high-level overview of the target-side debugger (`dbg.asm`), a bare-metal real-mode x86 assembly stub that executes directly on the debugged machine [dbg.asm:23-24](). It intercepts hardware debug exceptions, manages single-stepping via the Trap Flag, programs hardware debug registers (`DR0`–`DR7`), and communicates with the host-side bridge over a serial port (UART COM1) using a compact binary protocol [dbg.asm:45-116, dbg.asm:196-279]().

As a parent page, this document outlines the major architectural components of the target stub. For deep technical details, implementation specifics, and code-level breakdowns, refer to the child pages linked throughout.

Sources: `dbg.asm:23-24`, `dbg.asm:45-116`, `dbg.asm:196-279`

---

## Target Stub Architecture

The following diagram bridges natural language concepts of the target debugger to the exact assembly routines and data structures defined in `dbg.asm` and `constants.inc`.

```mermaid
graph TD
    subgraph Initialization ["Target Initialization (_start)"]
        A[_start] -->|Saves IDT & patches| B[IDT_Patching]
        B -->|Configures ports| C[setup_uart]
        B -->|Configures PIC| D[setup_pic]
    end

    subgraph Interrupts ["Exception & Serial Handlers"]
        E[handler_int1] -->|Debug/Trap Exception| F[send_stop_msg]
        G[handler_int4_com1] -->|COM1 Serial Interrupt| H[read_uart]
    end

    subgraph StateMachine ["Serial Command State Machine"]
        H -->|Incoming byte| I[STATE_DEFAULT]
        I -->|Dispatches command| J[STATE_READ_MEM]
        I -->|Dispatches command| K[STATE_WRITE_MEM]
        I -->|Dispatches command| L[STATE_REG_WRITE_PARAMS]
    end

    subgraph Hardware ["Hardware Control"]
        M[disable_hw_breakpoints] -->|Clears DR0-DR7| N[DR7_LE_GE]
        O[STOP_OPC] -->|Instruction Patching| P[hlt_jmp_sequence]
    end

    Initialization --> Interrupts
    Interrupts --> StateMachine
    StateMachine --> Hardware
```
*Figure 2.1: Architectural mapping of `dbg.asm` subsystems to underlying code entities.*

Sources: `dbg.asm:45-116`, `dbg.asm:84-91`, `dbg.asm:196-279`, `constants.inc:130-137`

---

## Sub-Topics and Child Pages

### 2.1. Initialization and Interrupt Handlers
The entry point `_start` sets up the segment registers, validates the base address of the Interrupt Descriptor Table (`idtptr`), and dynamically patches interrupt vector `1` (`handler_int1`) for debug exceptions and vector `36` (`handler_int4_com1`) for serial communication [dbg.asm:45-96](). It configures the Programmable Interrupt Controller (`setup_pic`) and enables the x86 Trap Flag (`EFLAGS_TF`) to initiate single-stepping control [dbg.asm:94-116]().

For details, see [Initialization and Interrupt Handlers](#2.1).

Sources: `dbg.asm:45-116`

### 2.2. Serial Command State Machine
The core command dispatcher resides in `handler_int4_com1` (and is also entered via polling mode) [dbg.asm:266-295](). It reads incoming bytes from the UART Receiver Buffer (`UART_RB`), tracks command execution states via `state` variables (such as `STATE_DEFAULT`, `STATE_READ_MEM`, `STATE_WRITE_MEM`, and `STATE_REG_WRITE_PARAMS`), and uses helper macros like `define_start_and_params_state` to parse parameters and execute commands [constants.inc:42-64, constants.inc:230-237]().

For details, see [Serial Command State Machine](#2.2).

Sources: `dbg.asm:266-295`, `constants.inc:42-64`, `constants.inc:230-237`

### 2.3. Breakpoints and Watchpoints on Hardware
Hardware breakpoints and watchpoints rely on x86 debug registers (`DR0` through `DR7`) configured via bitmasks such as `DR7_LE_GE` and `DR7_L0` [constants.inc:130-137](). Additionally, software breakpoints employ instruction patching using `STOP_OPC` (`0x90fdebf4`), which embeds a `hlt` instruction combined with a infinite jump `jmp` loop to safely trap execution [dbg.asm:235-237, constants.inc:207-210]().

For details, see [Breakpoints and Watchpoints on Hardware](#2.3).

Sources: `constants.inc:130-137`, `constants.inc:207-210`, `dbg.asm:235-237`

### 2.4. Constants, Macros and Stack Layout (`constants.inc`)
`constants.inc` defines essential hardware port constants (such as `UART_BASE` at `0x3F8` and `PIC1` at `0x20`), bit flags for `EFLAGS` and `DR7`, protocol message opcodes (`MSG_READ_MEM`, `MSG_WRITE_MEM`, `MSG_CONTINUE`, etc.), and stack frame offset layouts (`push_regs`/`pop_regs` offsets like `EDI_OFF`, `EIP_OFF`, and `CS_OFF`) [constants.inc:42-236]().

For details, see [Constants, Macros and Stack Layout (constants.inc)](#2.4).

Sources: `constants.inc:42-237`

---

## Execution Flow and State Transitions

The sequence below illustrates how serial bytes trigger state transitions and interrupt responses within the target stub.

```mermaid
graph LR
    A[UART_Byte_Arrives] -->|Triggers| B[handler_int4_com1]
    B -->|Reads LSR/RB| C{state == STATE_DEFAULT?}
    C -->|Yes| D[Parse Opcode MSG_*]
    C -->|No| E[Gather Parameters via define_start_and_params_state]
    D -->|MSG_READ_MEM| F[Execute Read & Reply]
    D -->|MSG_WRITE_MEM| G[Transition to STATE_WRITE_MEM]
    D -->|MSG_CONTINUE| H[Restore Flags & IRET]
```
*Figure 2.2: Flowchart depicting serial command ingestion and state dispatch.*

Sources: `dbg.asm:274-295`, `constants.inc:42-64`, `constants.inc:212-227`

---

