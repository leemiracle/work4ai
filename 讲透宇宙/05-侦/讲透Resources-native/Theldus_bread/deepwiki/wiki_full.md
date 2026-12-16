# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dbg.asm](dbg.asm)
- [gdb.c](gdb.c)

</details>



BREAD (BIOS Reverse Engineering & Advanced Debugger) is an injectable real-mode x86 debugger paired with a Linux GDB bridge [README.md:4, README.md:21]. It enables live debugging of legacy BIOS, bootloaders, and real-mode DOS applications on bare-metal hardware via a serial cable [README.md:4, README.md:9]. 

Sources: `README.md:1-10`, `gdb.c:37-43`

---

## Architecture and Component Overview

The BREAD architecture is partitioned into two primary components: a target-side bare-metal debugging stub written in 16-bit real-mode assembly (`dbg.asm`), and a host-side bridge program written in C running on Linux (`gdb.c`, `net.c`, `main.c`) [README.md:20-25]. The host bridge translates standard GDB Remote Serial Protocol (RSP) packets received over TCP into a compact binary protocol transmitted over a serial link [README.md:25].

### System Architecture and Code Entity Mapping

```mermaid
graph TD
    UserGDB["GDB Client"] -->|TCP RSP| NetLayer["Network & Socket Layer (net.c)"]
    NetLayer --> BridgeCore["GDB Protocol Translation (gdb.c)"]
    BridgeCore -->|Compact Serial Protocol| SerialPort["Host Serial Interface (net.c)"]
    SerialPort -->|COM1 Serial Cable| TargetUART["Target UART Handler (dbg.asm:handler_int4_com1)"]
    TargetUART --> TargetStub["Real-Mode Stub (dbg.asm:_start)"]
    TargetStub --> InterruptHandlers["IDT Handlers (dbg.asm:handler_int1)"]
```
*Sources: `README.md:20-34`, `gdb.c:40-62`, `dbg.asm:23-96`*

Sources: `README.md:20-34`, `gdb.c:40-62`, `dbg.asm:23-96`

---

## Core Capabilities and GDB Integration

BREAD implements a GDB stub subset that exposes standard debugging features to the user, including memory inspection, register reads and writes, single-stepping, execution continuation, and hardware breakpoints or watchpoints [README.md:36-44, gdb.c:50-60]. Because raw binaries lack symbol information, BREAD provides auxiliary tooling like `symbolify.py` to inject text-based symbol tables into minimal ELF files for GDB symbol resolution [README.md:60-63].

### Debugger Event Loop and Code Mapping

```mermaid
graph TD
    GDBCommand["GDB Packet Request"] --> ParsePacket["gdb.c:packet_parse"]
    ParsePacket --> TranslateCmd["gdb.c:send_gdb_cmd"]
    TranslateCmd --> SerialSend["net.c:send_all"]
    SerialSend --> ComHandler["dbg.asm:handler_int4_com1"]
    ComHandler --> StateMachine["dbg.asm:read_uart"]
    StateMachine --> Int1Handler["dbg.asm:handler_int1"]
    Int1Handler --> StopMsg["gdb.c:send_gdb_halt_reason"]
```
*Sources: `gdb.c:183-242`, `dbg.asm:196-292`, `net.c:1-50`*

Sources: `README.md:36-63`, `gdb.c:183-242`, `dbg.asm:196-292`

---

## Child Pages Reference

For detailed instructions and lower-level specifications, consult the following child pages:

* **[Getting Started and Usage](#1.1)** — Covers building the binaries via the Makefile, launching the bridge CLI, connecting GDB, and configuring polling versus interrupt modes [README.md:111-113, dbg.asm:88].
* **[Deployment Targets (BIOS, DOS, VMs)](#1.2)** — Covers injecting `dbg.asm` into AMI BIOS ROMs or DOS `.COM` executables, managing `ORG` and `CHANGE_HERE` offsets, performing warm reboots, and handling architectural limitations [dbg.asm:24, README.md:100-110].

Sources: `README.md:100-113`, `dbg.asm:23-25`

---

# Page: Getting Started and Usage

# Getting Started and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [main.c](main.c)

</details>



The purpose and scope of this section are to detail the prerequisites, build procedures using the `Makefile`, command-line interface options of the host bridge (`bridge`), execution workflow for connecting GDB, and the configuration differences between polling and interrupt-driven UART modes.

---

## 1. Prerequisites and Build System

Building BREAD requires GNU Make, a C compiler (GCC, Clang, or TCC), NASM, and a Linux environment [README.md:111-113](). 

The build is driven by the root `Makefile`, which compiles the host-side C bridge (`bridge`) and assembles the target-side 16-bit real-mode binaries (`boot.bin`, `dbg.bin`, and the combined `bootable.img`) [Makefile:28-70]().

### Makefile Targets and Configuration Flags

The `Makefile` supports several build variables and targets:

| Target / Variable | Type | Description |
| :--- | :--- | :--- |
| `all` | Target | Builds all binaries: `bridge`, `boot.bin`, `dbg.bin`, and `bootable.img` [Makefile:28-45](). |
| `bridge` | Target | Links object files (`gdb.o`, `main.o`, `net.o`, `util.o`) into the host bridge executable [Makefile:26-58](). |
| `bootable.img` | Target | Concatenates `boot.bin` and `dbg.bin` into a bootable floppy/disk image [Makefile:62-63](). |
| `bochs` | Target | Launches Bochs emulator using `.bochsrc.txt` configuration [Makefile:66-67](). |
| `qemu` | Target | Launches QEMU with KVM enabled, attaching a TCP serial port and GDB stub port [Makefile:68-70](). |
| `UART_POLLING` | Variable | Controls whether UART communication uses polling (`yes`) or interrupts (default: `yes`) [Makefile:36-41](). |
| `VERBOSE` | Variable | Enables verbose logging output when set to `yes` [Makefile:31-33](). |

```mermaid
graph TD
    A["Makefile"] --> B["all"]
    B --> C["bridge"]
    B --> D["bootable.img"]
    D --> E["boot.bin"]
    D --> F["dbg.bin"]
    F --> G["constants.inc"]
    
    C --> H["main.o"]
    C --> I["gdb.o"]
    C --> J["net.o"]
    C --> K["util.o"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Build dependency graph bridging Makefile targets to object files and raw binaries.*

Sources: [Makefile:1-78](), [README.md:111-113]()

---

## 2. Running the Bridge CLI (`main.c`)

The host-side bridge (`bridge`) acts as a protocol translator, converting GDB Remote Serial Protocol (RSP) packets coming from GDB over TCP into a compact binary serial protocol expected by the target debugger (`dbg.asm`) [README.md:20-25]().

### Command-Line Arguments

Argument parsing is handled in `main.c` via `parse_args()` [main.c:56-105](). The CLI supports device mode, socket bridge mode, and custom port configurations:

* `-s`: Enables serial-through-socket mode (`MODE_SOCKET`), listening for a serial stream on a TCP port rather than opening a physical serial device file [main.c:65-67]().
* `-d <path>`: Specifies an alternative path for the serial device (default: `/dev/ttyUSB0`) [main.c:68-70](), [main.c:94-95](). Incompatible with `-s` [main.c:86-93]().
* `-p <port>`: Sets the serial socket port in socket mode (default: `2345`) [main.c:71-74](), [main.c:45]().
* `-g <port>`: Sets the GDB listening port (default: `1234`) [main.c:75-78](), [main.c:46]().
* `-h`: Displays usage instructions [main.c:62-64](), [main.c:111-129]().

```mermaid
graph TD
    Start["main(int argc, char **argv)"] --> Parse["parse_args(argc, argv)"]
    Parse --> CheckMode{"args.mode == MODE_SERIAL?"}
    
    CheckMode -- Yes --> SetupSer["setup_serial(&ser_sv_fd, args.device)<br/>[main.c:142]"]
    CheckMode -- No --> SetupSock["setup_server(&ser_sv_fd, args.serial_port)<br/>[main.c:147]"]
    
    SetupSer --> SetupGDB["setup_server(&gdb_sv_fd, args.gdb_port)<br/>[main.c:152]"]
    SetupSock --> SetupGDB
    
    SetupGDB --> Loop["handle_fds(2, hfds)<br/>[main.c:164]"]

    style Start fill:#fff,stroke:#333,stroke-width:2px
    style Parse fill:#fff,stroke:#333,stroke-width:2px
    style Loop fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Bridge initialization data flow and control structures in `main.c`.*

Sources: [main.c:37-166]()

---

## 3. Execution Flow and Connecting GDB

To successfully initiate a debug session, the components must be started in a specific sequence to ensure the bridge is listening before the target attempts transmission, and that the target is halted at an exception before GDB attaches.

### Startup Sequence
1. **Start the Bridge**: Run the bridge utility with desired parameters:
   ```bash
   ./bridge -d /dev/ttyUSB0 -g 1234
   ```
   The bridge prints an instruction to turn on the debug device and warns **not** to connect GDB yet [main.c:157-159]().
2. **Power On / Reset Target**: Boot the physical hardware or emulator containing `dbg.asm`. The target initializes its serial parameters, hooks interrupt vectors, triggers an initial debug exception (`INT 1`), and waits for communication [README.md:23]().
3. **Connect GDB**: Once the bridge indicates that the target has connected, launch GDB and target the bridge port:
   ```bash
   gdb
   (gdb) target remote localhost:1234
   ```

Sources: [main.c:132-166](), [README.md:20-25]()

---

## 4. Polling vs. Interrupt Mode

Communication between the target stub (`dbg.asm`) and the bridge relies on UART I/O. BREAD supports two operational modes governed at build time:

* **Polling Mode (`UART_POLLING = yes`)**: 
  * Enabled via `UART_POLLING ?= yes` in the `Makefile` [Makefile:36](), which adds `-DUART_POLLING` to both C and assembly compilation flags [Makefile:38-41]().
  * In polling mode, the target explicitly loops and checks the UART status registers (`LSR`) to poll for incoming or outgoing bytes without relying on hardware IRQs. This avoids potential interrupt routing conflicts on legacy or bare-metal hardware where the PIC/UART IRQ mapping may be uninitialized or shared.
* **Interrupt Mode (`UART_POLLING` unset)**:
  * Uses hardware serial interrupts (such as IRQ4 for COM1) handled by routines like `handler_int4_com1` to asynchronously buffer incoming bytes from the serial line.

Sources: [Makefile:30-41]()

---

# Page: Deployment Targets (BIOS, DOS, VMs)

# Deployment Targets (BIOS, DOS, VMs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [boot.asm](boot.asm)
- [dbg.asm](dbg.asm)

</details>



The purpose of this section is to document how the BREAD target-side debugger stub (`dbg.asm`) is injected into various 16-bit real-mode deployment environments, specifically AMI BIOS ROM images and DOS `.COM` executables or bootable sectors. It details origin address adjustments (`ORG`), code cave patching (`CHANGE_HERE`), warm-reboot procedures, and architectural limitations inherent to real-mode debugging.

---

## 1. Injection Mechanisms and Target Formats

BREAD relies on target-agnostic flat binary compilation via NASM (`[BITS 16]`). Depending on the target environment, the binary must be placed at a location where the CPU executes real-mode instructions with a valid stack and interrupt vector table (IDT) available.

For BIOS ROM injection, the debugger stub is merged directly into the ROM image binary at a specific address offset corresponding to a hook or unused code cave within the AMI BIOS modules. For DOS executables or custom bootloaders (such as `boot.asm`), the stub is loaded into memory via standard sector reads and invoked using a far call (`[boot.asm:34-42]()`).

```mermaid
graph TD
    AMIBIOS["AMI_BIOS_ROM"] -->|InjectedAtOffset| DBGASM["dbg.asm"]
    DOSCOM["DOS_.COM_or_boot.asm"] -->|LoadedViaFarCall| BOOTASM["boot.asm"]
    BOOTASM -->|ExecutionJump| DBGASM
    DBGASM -->|AssembledByNASM| FLATBIN["NASM_Flat_Binary"]
```

Sources: `[dbg.asm:23-24](), [boot.asm:34-42](), [README.md:4-10]()`

---

## 2. Origin Adjustment and `CHANGE_HERE` Customization

The target stub is written as a position-dependent or offset-adjusted flat binary. At the beginning of `dbg.asm`, the origin is set:

```nasm
[BITS 16]
[ORG 0x0000] ; >> CHANGE_HERE <<
```
* `[dbg.asm:23-24]()`

When injecting into a ROM or a specific memory segment, `[ORG]` must be modified to match the target segment offset or physical loading address. 

Furthermore, because BREAD intercepts execution and eventually returns control back to the host BIOS or application via a far return (`retf`), any instructions overwritten by the injection process or required to maintain normal execution flow must be preserved at the exit routine:

```nasm
.exit:
	; Restore old registers and flags
	pop ds
	popfd
	popad

	; >> CHANGE_HERE <<
	; Overwritten BIOS instructions below (if any)
	nop
	nop
	nop
	nop

	; Return from caller/BIOS
	retf
```
* `[dbg.asm:135-150]()`

Developers must replace the placeholder `nop` instructions at `[dbg.asm:143-146]` with the exact instruction sequence that was overwritten in the host BIOS or bootloader to ensure seamless hand-off after debugging concludes.

Sources: `[dbg.asm:23-24](), [dbg.asm:135-150]()`

---

## 3. Warm Reboot and BIOS Re-entry

Debugging early-stage BIOS execution presents a fundamental chicken-and-egg problem: BREAD requires initialized system RAM, a functioning stack, and a serial UART controller to operate, which are not available during the earliest cold-boot block execution phases (`[README.md:107-109]()`).

To bypass this limitation, BREAD utilizes a **warm-reboot** technique:
1. The machine is booted normally into an environment where the modified BIOS (containing `dbg.asm`) is active.
2. The debugger initializes its interrupt handlers (`handler_int1`, `handler_int4_com1`), sets up the UART, and arms the trap flag (`[dbg.asm:45-115]()`).
3. To re-debug BIOS initialization routines, a warm reboot is triggered by pointing execution to the reset vector (`F000:FFF0`) (`[README.md:109]()`).
4. Because BREAD is embedded in the ROM, it re-establishes control as soon as execution hits the patched code path, allowing inspection of the BIOS initialization sequence.

*Note*: The code execution path during a warm reboot may diverge from a cold boot due to hardware state retention across resets (`[README.md:109]()`).

```mermaid
graph TD
    INIT["dbg._start"] -->|SetupIDTAndUART| HANDLERS["dbg.handler_int1"]
    HANDLERS -->|ConfigurePIC| COM1["dbg.handler_int4_com1"]
    COM1 -->|ReadyState| WARMREBOOT["Warm_Reboot_F000:FFF0"]
    WARMREBOOT -->|Re-enterBIOS| INIT
```

Sources: `[dbg.asm:45-115](), [README.md:107-110]()`

---

## 4. Real-Mode Limitations and Caveats

Because BREAD runs directly on bare-metal real hardware without a hypervisor abstraction layer, several environmental limitations apply during deployment:

* **Protected-Mode Transitions**: If the debugged code issues a transition into 32-bit or 64-bit protected mode, segment descriptors, IDT structures, and addressing modes change, causing BREAD's real-mode handlers to be bypassed or trigger exceptions (`[README.md:103]()`). Debugging can only resume if the code successfully returns to 16-bit real mode.
* **IDT Modifications**: The target program must not overwrite or re-initialize the Interrupt Descriptor Table base address without updating BREAD's hooked vectors (`[README.md:105]()`).
* **Stack Assumptions**: BREAD's entrypoint (`_start`) and exception handlers (`handler_int1`) immediately push register states (`pushad`, `pushfd`, `push ds`) and rely on an active, valid stack pointer (`[dbg.asm:45-49](), [dbg.asm:196-208]()`). Deploying BREAD prior to stack setup results in unhandled stack faults.

Sources: `[dbg.asm:45-49](), [dbg.asm:196-208](), [README.md:100-110]()`

---

# Page: Target-Side Debugger (dbg.asm)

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

# Page: Initialization and Interrupt Handlers

# Initialization and Interrupt Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dbg.asm](dbg.asm)

</details>



## Purpose and Scope
This page details the initialization sequence, Interrupt Descriptor Table (IDT) patching, Programmable Interrupt Controller (PIC) and UART configuration, and the primary exception/interrupt handlers (`handler_int1` and `handler_int4_com1`) implemented in the target-side bare-metal debugger stub (`dbg.asm`). It covers how the debugger establishes control upon execution entry, hooks real-mode interrupt vectors, manages the x86 Trap Flag (TF) for single-stepping, and processes incoming serial commands.

Sources: `[dbg.asm:1-299]()`

---

## 1. Debugger Entrypoint (`_start`) and Initialization
When the debugger stub is invoked (either via ROM injection, bootloader, or DOS `.COM` execution), execution begins at `_start` [dbg.asm:45] in 16-bit real mode `[BITS 16]` [dbg.asm:23]. 

The initialization sequence proceeds as follows:
1. **Register Preservation**: Saves general-purpose registers via `pushad`, flags via `pushfd`, and the data segment via `push ds` [dbg.asm:46-48].
2. **UART Initialization**: Calls `setup_uart` to configure the serial port for early error reporting [dbg.asm:50-51].
3. **IDT Table Inspection**: Captures the current Real-Mode Interrupt Vector Table using the `sidt [idtptr]` instruction [dbg.asm:53-57]. 
4. **IDT Validation**: Loads `[idt_base]` into `eax` and verifies that the table base address is below `1MB` (`1<<20`) [dbg.asm:60-62]. If the address exceeds `1MB`, it writes an error string (`str_idt_gt1MB_error`) to the serial port and exits [dbg.asm:76-81].
5. **Segment Calculation**: Converts the 32-bit linear base address into a 16-bit segment-offset pair by shifting right by 4 and masking (`0xF000`), configuring `ds` to point directly to the IVT segment [dbg.asm:70-73].

```mermaid
graph TD
    start["_start"] --> push["pushad, pushfd, push ds"]
    push --> uart["call setup_uart"]
    uart --> sidt["sidt [idtptr]"]
    sidt --> check{"idt_base < 1MB?"}
    check -->|No| error[".greater_than_1M_error"]
    error --> uart_err["uart_write_string"]
    uart_err --> exit[".exit"]
    check -->|Yes| calc["Calculate Segment/Offset"]
    calc --> patch[".configure_handlers"]

    sub:Sources
    %% Sources: [dbg.asm:45-82]
```
Sources: `[dbg.asm:45-82]()`

---

## 2. IDT Patching and Interrupt/PIC Setup
Once the IVT segment is isolated, the stub overwrites specific real-mode vector entries to intercept processor exceptions and serial port hardware interrupts:

- **INT 1 (Debug Exception / Single-Step)**: Vector index `1` (`bx + (1 * 4)`) is updated to point to `handler_int1` with code segment `cs` [dbg.asm:84-86].
- **INT 36 (COM1 / IRQ4)**: Unless `UART_POLLING` is defined, vector index `36` (`0x24`, `bx + (36 * 4)`) is pointed to `handler_int4_com1` with code segment `cs` [dbg.asm:88-91].
- **PIC Configuration**: If operating in interrupt mode (`UART_POLLING` undefined), `setup_pic` is invoked to remask/configure the PIC master to receive interrupts from COM1, followed by an `sti` instruction to enable global hardware interrupts [dbg.asm:93-95].

```mermaid
graph TD
    patch[".configure_handlers"] --> int1["Set INT 1 vector to handler_int1"]
    int1 --> poll{"UART_POLLING defined?"}
    poll -->|Yes| dr7["Set DR7 to known value"]
    poll -->|No| int4["Set INT 36 vector to handler_int4_com1"]
    int4 --> pic["call setup_pic"]
    pic --> sti["sti (Enable Interrupts)"]
    sti --> dr7

    sub:Sources
    %% Sources: [dbg.asm:83-101]
```
Sources: `[dbg.asm:83-101]()`

---

## 3. Trap Flag (TF) Usage and Execution Control
To facilitate single-stepping and debugger break-in, the stub manipulates the x86 Trap Flag (`EFLAGS_TF`, bit 8):
- **Backup Flags Modification**: The stack frame saved during `_start` is inspected via `bp = sp`, and `EFLAGS_TF` (and `EFLAGS_IF` if not polling) is set in the saved EFLAGS image (`[bp+2]`) [dbg.asm:102-107].
- **Immediate TF Enable**: The Trap Flag is also enabled immediately for the current execution context by pushing flags (`pushf`), modifying the top of stack to assert `EFLAGS_TF`, and popping (`popf`) [dbg.asm:109-115].
- This forces the CPU to fire an INT 1 debug exception immediately after executing the next instruction.

Sources: `[dbg.asm:98-116]()`

---

## 4. Debug Exception Handler (`handler_int1`)
The `handler_int1` routine manages debug exceptions (INT 1), including single-step traps and hardware breakpoint hits [dbg.asm:196]:

1. **Step Guard**: In interrupt mode (`UART_POLLING` undefined), it checks `[cs:should_step] == 1`. If the CPU woke up spuriously (e.g., from an `hlt` state due to a different interrupt), it ignores the trap and executes `iret` [dbg.asm:199-205].
2. **State Preservation**: Saves all registers via the `push_regs` macro [dbg.asm:207-208].
3. **Stop Reporting**: Calls `send_stop_msg` to transmit register contents and stop reasons to the host bridge [dbg.asm:210-212].
4. **Instruction Patching (Non-Polling)**: 
   - Retrieves the current `EIP` and `CS` from the stack frame [dbg.asm:219-223].
   - Backs them up into `saved_eip` and `saved_cs` [dbg.asm:225-229].
   - Reads the original 4-byte instruction at `[ds:bx]`, stores it in `saved_insn`, and overwrites it with `STOP_OPC` (`hlt` instruction pattern) [dbg.asm:230-236].
   - Transmits the original instruction DWORD over serial [dbg.asm:238-240].
   - Clears `should_step = 0` [dbg.asm:242-244].
5. **Breakpoint & TF Cleanup**: Disables hardware breakpoints via `disable_hw_breakpoints` and clears `EFLAGS_TF` from the stacked EFLAGS image to prevent recursive single-stepping inside halt loops [dbg.asm:246-254].
6. **Polling vs. IRET**: If `UART_POLLING` is active, it jumps directly to `read_uart`; otherwise, it restores registers via `pop_regs` and returns via `iret` [dbg.asm:256-263].

```mermaid
graph TD
    int1["handler_int1"] --> check_step{"UART_POLLING & should_step != 1?"}
    check_step -->|Yes| iret["exit_int1_iret (iret)"]
    check_step -->|No| push["push_regs"]
    push --> send["call send_stop_msg"]
    send --> poll_check{"UART_POLLING defined?"}
    poll_check -->|No| patch["Backup EIP/CS/Insn & patch with STOP_OPC"]
    patch --> dis["disable_hw_breakpoints"]
    poll_check -->|Yes| dis
    dis --> tf_clear["Clear EFLAGS_TF in stack frame"]
    tf_clear --> poll_branch{"UART_POLLING?"}
    poll_branch -->|Yes| read_uart["jmp read_uart"]
    poll_branch -->|No| pop["pop_regs and iret"]

    sub:Sources
    %% Sources: [dbg.asm:196-264]
```
Sources: `[dbg.asm:196-264]()`

---

## 5. Serial COM1 Interrupt Handler (`handler_int4_com1`)
When operating in interrupt-driven mode, incoming data on the serial port triggers IRQ4, which vectors to `handler_int4_com1` [dbg.asm:274]:

1. **Register Save & Acknowledgment**: Saves registers using `push_regs` and sends a Non-Specific End-Of-Interrupt (EOI) command (`0x20`) to the master PIC (`PIC1_COMMAND`) [dbg.asm:275-278].
2. **UART Byte Acquisition (`read_uart`)**:
   - Polls the UART Line Status Register (`UART_LSR`) to check if data is available (bit 0) [dbg.asm:281-283].
   - If no data is present in polling mode, it loops; in interrupt mode, it exits safely via `exit_int4` [dbg.asm:284-288].
   - Reads the received byte from `UART_RB` and stores it in `[cs:byte_read]` [dbg.asm:290-291].
3. **State Machine Dispatch**: Compares `[cs:state]` against `STATE_DEFAULT` to route incoming protocol bytes to the appropriate command handler [dbg.asm:293-299].

```mermaid
graph TD
    int4["handler_int4_com1"] --> push["push_regs"]
    push --> eoi["outbyte PIC1_COMMAND, 0x20"]
    eoi --> read_uart["read_uart: check UART_LSR bit 0"]
    read_uart --> available{"Data available?"}
    available -->|No| check_mode{"UART_POLLING?"}
    check_mode -->|Yes| read_uart
    check_mode -->|No| exit["exit_int4 (pop_regs, iret)"]
    available -->|Yes| read_rb["inputb UART_RB -> [cs:byte_read]"]
    read_rb --> state["Check [cs:state] vs STATE_DEFAULT"]

    sub:Sources
    %% Sources: [dbg.asm:274-299]
```
Sources: `[dbg.asm:274-299]()`

---

# Page: Serial Command State Machine

# Serial Command State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [constants.inc](constants.inc)
- [dbg.asm](dbg.asm)

</details>



The Serial Command State Machine forms the core command dispatcher for the target-side bare-metal debugger stub (`dbg.asm`). It executes within the COM1 serial interrupt handler (`handler_int4_com1`) or the polling loop variant, processing incoming protocol messages from the host-side bridge, managing parameter collection via re-usable assembly macros, and executing target control operations such as memory reads/writes, register modifications, single-stepping, and execution continuation `[dbg.asm:266-299]`, `[constants.inc:42-64]`.

## State Machine Architecture and `STATE_*` Constants

The state machine uses a persistent state variable (`[cs:state]`) stored in the debugger's data segment to track parsing progress across multiple character arrivals from the UART receiver buffer (`UART_RB`) `[dbg.asm:290-295]`. 

The defined states (`STATE_*`) and serial command opcodes (`MSG_*`) orchestrate the protocol interaction between the host bridge and target stub `[constants.inc:216-237]`:

* `STATE_DEFAULT` (`0x01`): The idle state waiting for a primary command opcode from the host `[constants.inc:230]`.
* `STATE_READ_MEM` (`0x02`): Handles memory read extraction parameters `[constants.inc:231]`.
* `STATE_WRITE_MEM` (`0x03`) / `STATE_WRITE_MEM_PARAMS` (`0x04`): Handles memory write requests and parses destination/payload parameters `[constants.inc:232-233]`.
* `STATE_SW_BREAKPOINT` (`0x05`): Manages software breakpoint insertion/removal logic `[constants.inc:234]`.
* `STATE_REG_WRITE_PARAMS` (`0x06`): Collects register index and payload values for target register modification `[constants.inc:235]`.
* `STATE_HW_WATCH` (`0x07`): Configures hardware watchpoints via debug registers `[constants.inc:236]`.

```mermaid
graph TD
    A["handler_int4_com1"] --> B["read_uart"]
    B --> C{"cmp byte [cs:state], STATE_DEFAULT"}
    C -- "Equal" --> D[".default_state dispatch"]
    C -- "Not Equal" --> E[".check_other_states"]
    D --> F{"Received Opcode"}
    F -- "MSG_READ_MEM" --> G[".state_start_read_mem"]
    F -- "MSG_WRITE_MEM" --> H[".state_start_write_mem"]
    F -- "MSG_REG_WRITE" --> I[".state_start_reg_write"]
    F -- "MSG_SINGLE_STEP" --> J["Perform Single Step"]
    F -- "MSG_CONTINUE" --> K["Resume Execution"]
    E --> L{"state == STATE_READ_MEM?"}
    E --> M{"state == STATE_WRITE_MEM_PARAMS?"}
    E --> N{"state == STATE_REG_WRITE_PARAMS?"}
```
Sources: `[dbg.asm:274-299]`, `[constants.inc:228-237]`

## Parameter Gathering Macros

To avoid redundant boilerplate when parsing multi-byte parameters (such as memory addresses, length specifiers, or register values), BREAD utilizes the `define_start_and_params_state` macro `[constants.inc:42-64]`. 

The macro generates two distinct blocks of assembly code:
1. A state-entry label (`.state_start_<name>`) that resets the byte counter (`[cs:byte_counter]`), switches the active state to the target parameter state (`%2`), and returns to the UART read loop `[constants.inc:46-49]`.
2. A parameter-accumulation block (`.state_<name>_params`) that reads incoming bytes from `al`, stores them sequentially into a parameter buffer using `byte_counter` as an index, increments the counter, and compares against the expected length (`%3`) `[constants.inc:54-63]`.

```mermaid
graph TD
    subgraph "Macro Expansion Space"
        M["define_start_and_params_state 3-arg macro"]
    end
    subgraph "Code Entities Generated"
        M --> S1[".state_start_%1"]
        M --> S2[".state_%1_params"]
        S1 --> P1["mov byte [cs:byte_counter], 0"]
        S1 --> P2["mov byte [cs:state], %2"]
        S1 --> P3["jmp read_uart"]
        S2 --> P4["movzx bx, byte [cs:byte_counter]"]
        S2 --> P5["mov byte [cs:read_mem_params+bx], al"]
        S2 --> P6["inc byte [cs:byte_counter]"]
        P6 --> P7{"cmp byte_counter, %3"}
        P7 -- "Equal" --> P8["Jump to state handler .state_%1"]
        P7 -- "Not Equal" --> P9["jmp read_uart"]
    end
```
Sources: `[constants.inc:42-64]`

## Memory Read and Write Handling

Memory interrogation and modification commands are dispatched through `MSG_READ_MEM` (`0xD8`), `MSG_WRITE_MEM` (`0xF8`), and their respective states `[constants.inc:221-223]`, `[constants.inc:231-233]`:

* **Memory Read (`STATE_READ_MEM`)**: Once the bridge supplies target address parameters via the parameter-gathering mechanism, the stub reads the requested physical or linear address range from memory and streams the contents back through the UART transmit pipeline.
* **Memory Write (`STATE_WRITE_MEM_PARAMS`)**: Incoming bytes are buffered until the target address and payload length parameters are fully satisfied. The stub then performs a direct memory copy from the parameter buffer to the destination address specified in the target address space.

Sources: `[constants.inc:42-64]`, `[constants.inc:216-237]`

## Register Write Handling

Register modifications are driven by `MSG_REG_WRITE` (`0xA7`) which transitions the state machine into `STATE_REG_WRITE_PARAMS` via macro expansion `[constants.inc:226]`, `[constants.inc:235]`:
1. The host transmits the register offset index corresponding to the stack layout offsets defined in `constants.inc` (`EDI_OFF`, `EAX_OFF`, `EIP_OFF`, etc.) `[constants.inc:141-156]`.
2. The parameter gathering state collects the target index and the new 32-bit (or 16-bit) value.
3. Upon completion, the state machine indexes into the saved register frame stored on the stack during `push_regs` (`handler_int4_com1` / `handler_int1`), overwriting the backup register slot so that the modified value takes effect when execution resumes via `pop_regs` and `iret` `[dbg.asm:105-120]`, `[dbg.asm:274-279]`.

Sources: `[dbg.asm:274-279]`, `[constants.inc:101-120]`, `[constants.inc:141-156]`

## Single Step and Continue Execution

Execution control commands direct the target CPU to resume execution or advance by a single instruction:

* **Single Step (`MSG_SINGLE_STEP` / `0xC8`)**: Sets the Trap Flag (`EFLAGS_TF`) in the saved EFLAGS image on the stack (`[bp+EFLAGS_OFF]`), allowing the CPU to execute exactly one instruction before immediately trapping back into `handler_int1` `[constants.inc:128]`, `[constants.inc:220]`.
* **Continue (`MSG_CONTINUE` / `0xE8`)**: Clears the Trap Flag and restoration mechanisms, re-enables hardware breakpoints if configured, restores general-purpose registers via `pop_regs`, and executes `iret` to return control to the debugged program `[constants.inc:222]`.

Sources: `[dbg.asm:196-263]`, `[constants.inc:128]`, `[constants.inc:222]`

---

# Page: Breakpoints and Watchpoints on Hardware

# Breakpoints and Watchpoints on Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [constants.inc](constants.inc)
- [dbg.asm](dbg.asm)

</details>



## Purpose and Scope

This page documents the hardware-assisted debugging mechanisms implemented in the BREAD real-mode x86 stub (`dbg.asm`). It details the usage of x86 debug registers (`DR0`-`DR7`), instruction patching via `STOP_OPC`, stop reason codes, and the architectural limitations surrounding breakpoint handling in a bare-metal environment.

---

## Hardware Debug Registers (`DR0`–`DR7`)

The x86 architecture provides debug registers `DR0` through `DR7` to implement hardware breakpoints and watchpoints without modifying target instruction streams. BREAD initializes `DR7` upon startup to a known baseline configuration [dbg.asm:98-100] (`DR7_LE_GE`), which enables local and global exact breakpoint detection (`LE`/`GE` flags) while keeping specific breakpoint channels disabled until requested by the host bridge.

Constants defining debug register masks and bits are located in `constants.inc`:
* `DR7_LE_GE` (`0x700`): Sets local/global exact break flags [constants.inc:130].
* `DR7_LE_GE_L0` (`0x701`): Enables local bit 0 alongside exact break flags [constants.inc:131].
* `DR7_LE2_RW` (`(3<<24)`): Read/write configuration bits for debug channels [constants.inc:132].
* `DR7_LE2_4byte` (`(3<<26)`): Length configuration bits for 4-byte watchpoint regions [constants.inc:133].
* `DR7_L0` (`(1<<0)`) and `DR7_L2` (`(1<<4)`): Local enable bits for specific debug registers [constants.inc:134-135].

When a debug exception or breakpoint triggers, `handler_int1` disables hardware breakpoints to prevent recursive or spurious triggers during exception processing via `disable_hw_breakpoints` [dbg.asm:246-248].

Diagram: Hardware Debug Register Configuration Flow
```mermaid
graph TD
    subcode["dbg.asm"]
    start["_start"] -->|Sets DR7 baseline| dr7_init["mov eax, DR7_LE_GE; mov DR7, eax"]
    dr7_init -->|Enables debug handling| int1["handler_int1"]
    int1 -->|Disables active watchpoints| disable["disable_hw_breakpoints"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `dbg.asm:98-100`, `dbg.asm:246-248`, `constants.inc:130-135`

---

## Instruction Patching and `STOP_OPC`

In non-polling mode or during single-stepping, BREAD intercepts execution flow by dynamically replacing target instruction bytes with a custom multi-byte sequence known as `STOP_OPC` [dbg.asm:215-237]. 

### Definition of `STOP_OPC`
`STOP_OPC` is defined as a 4-byte assembly sequence `0x90fdebf4` in `constants.inc`:
```assembly
STOP_OPC equ 0x90fdebf4 ; (f4) (eb fd) (90)
                        ; f4:    lbl: hlt
                        ; eb fd: jmp lbl
                        ; 90:    nop
```
[constants.inc:207-210]

When `handler_int1` executes, it reads the instruction pointer from the stack frame (`EIP_OFF` and `CS_OFF`), backs up the original instruction bytes into `saved_insn`, and overwrites the target address with `STOP_OPC` [dbg.asm:219-236]. This forces the CPU to halt (`hlt`) in an infinite jump loop (`jmp lbl`), yielding control back to the debugger state machine.

Diagram: Instruction Patching Pipeline
```mermaid
graph TD
    subcode["dbg.asm"]
    int1["handler_int1"] -->|Extracts EIP/CS| stack_read["mov bx, word [bp+EIP_OFF]"]
    stack_read -->|Reads original opcode| backup["mov eax, dword [ds:bx]"]
    backup -->|Saves instruction| save_inst["mov dword [cs:saved_insn], eax"]
    save_inst -->|Patches memory| patch["mov dword [ds:bx], STOP_OPC"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `dbg.asm:215-237`, `constants.inc:207-210`

---

## Stop Reasons and State Reporting

When execution halts due to an exception, single-step trap, or watchpoint trigger, BREAD reports the event back to the host bridge along with register contents. The stop reasons are codified as numeric constants:

* `STOP_REASON_NORMAL` (`10`): Indicates a normal trap or single-step completion [constants.inc:136].
* `STOP_REASON_WATCHPOINT` (`20`): Indicates a data watchpoint or hardware debug register trigger [constants.inc:137].

These constants are transmitted by `send_stop_msg` inside `handler_int1` [dbg.asm:211-212], allowing the host-side GDB bridge to translate the bare-metal stop condition into the appropriate GDB Remote Serial Protocol (RSP) stop packet (e.g., `T05` or signal descriptors).

Sources: `dbg.asm:211-212`, `constants.inc:136-137`

---

## Single-Breakpoint Limitation

BREAD operates under a **single-breakpoint limitation** imposed by real-mode x86 constraints and the limited number of hardware debug registers (`DR0`–`DR3`). 
* Real-mode code execution lacks page-fault-based virtual memory manipulation commonly used by software debuggers to inject arbitrary `INT 3` (`0xCC`) software breakpoints across large memory spaces without hardware constraints.
* Consequently, hardware watchpoints and breakpoints are bound strictly to the physical debug register resources available on x86 processors (`DR0`-`DR3` for addresses, `DR7` for control and mask configuration).
* If multiple breakpoints are requested beyond the hardware register limit, the stub or bridge must manage multiplexing or reject additional breakpoint insertions.

Sources: `dbg.asm:98-100`, `constants.inc:130-137`

---

# Page: Constants, Macros and Stack Layout (constants.inc)

# Constants, Macros and Stack Layout (constants.inc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [constants.inc](constants.inc)

</details>



## Purpose and Scope

The `constants.inc` file serves as the central header for the BREAD target-side stub (`dbg.asm`). It defines all hardware port addresses (UART and PIC), communication protocol opcodes (`MSG_*`), parser state machine identifiers (`STATE_*`), CPU debugging control flags (`EFLAGS_*`, `DR7_*`), and stack frame layout offsets used by register-saving macros (`push_regs` / `pop_regs`). 

By centralizing these definitions, `constants.inc` enables clean separation between the low-level interrupt handlers, serial command state machine, and hardware interaction logic.

Sources: `[constants.inc:1-236]()`

---

## Assembly Macros

The macro layer abstracts repetitive assembly sequences, such as port I/O, state machine byte collection, stack preservation, and debugging hooks.

### State Parameter Collection Macro
`define_start_and_params_state` is a generic NASM macro that configures a state machine transition to read $N$ bytes from the serial line before executing a specific state handler [constants.inc:42-64]().

```nasm
%macro define_start_and_params_state 3
.state_start_%1:
	mov byte [cs:byte_counter], 0
	mov byte [cs:state], %2
	jmp read_uart

.state_%1_params:
	movzx bx, byte [cs:byte_counter]
	mov   byte [cs:read_mem_params+bx], al
	inc   byte [cs:byte_counter]

	cmp byte [cs:byte_counter], %3
	je  .state_%1
	jmp read_uart
%endmacro
```

### Port I/O and Utility Macros
* `outbyte 2`: Writes an 8-bit value to an I/O port using `mov ax, %2`, `mov dx, %1`, and `out dx, al` [constants.inc:72-76]().
* `inputb 1`: Reads an 8-bit value from an I/O port into `al` via `mov dx, %1` and `in al, dx` [constants.inc:83-86]().
* `dbg`: Triggers a Bochs magic breakpoint using `xchg bx, bx` [constants.inc:89-91]().
* `iowait`: Introduces a brief I/O delay by writing to port `0x80` [constants.inc:95-99]().

### Register Push/Pop Macros
`push_regs` and `pop_regs` construct uniform stack frames during interrupt handling (`handler_int1` and `handler_int4_com1`), ensuring that any interrupt handler can jump to shared routines without misaligning the stack [constants.inc:105-120]().

Sources: `[constants.inc:42-120]()`

---

## Stack Frame Layout and Register Offsets

When an interrupt or exception triggers the stub, `push_regs` saves segment registers and general-purpose registers via `pushad` [constants.inc:105-112](). The CPU also pushes `EIP`, `CS`, and `EFLAGS` automatically. 

The following table and diagram define the exact byte offsets from the top of the stack frame (`ESP`) using offset constants defined in `constants.inc` [constants.inc:141-156]().

### Stack Frame Offset Table

| Constant Name | Offset (Bytes) | Register / Field Saved |
| :--- | :--- | :--- |
| `EDI_OFF` | `0` | `EDI` (`pushad`) [constants.inc:141]() |
| `ESI_OFF` | `4` | `ESI` (`pushad`) [constants.inc:142]() |
| `EBP_OFF` | `8` | `EBP` (`pushad`) [constants.inc:143]() |
| `ESP_OFF` | `12` | `ESP` (`pushad`) [constants.inc:144]() |
| `EBX_OFF` | `16` | `EBX` (`pushad`) [constants.inc:145]() |
| `EDX_OFF` | `20` | `EDX` (`pushad`) [constants.inc:146]() |
| `ECX_OFF` | `24` | `ECX` (`pushad`) [constants.inc:147]() |
| `EAX_OFF` | `28` | `EAX` (`pushad`) [constants.inc:148]() |
| `GS_OFF` | `32` | `GS` segment selector [constants.inc:149]() |
| `FS_OFF` | `34` | `FS` segment selector [constants.inc:150]() |
| `ES_OFF` | `36` | `ES` segment selector [constants.inc:151]() |
| `DS_OFF` | `38` | `DS` segment selector [constants.inc:152]() |
| `SS_OFF` | `40` | `SS` segment selector [constants.inc:153]() |
| `EIP_OFF` | `42` | `EIP` (CPU pushed) [constants.inc:154]() |
| `CS_OFF` | `44` | `CS` (CPU pushed) [constants.inc:155]() |
| `EFLAGS_OFF` | `46` | `EFLAGS` (CPU pushed) [constants.inc:156]() |

### Stack Layout Memory Map

```mermaid
graph TD
    subgraph "StackMemorySpace"
        direction BT
        ESP_BOTTOM["High Address: EFLAGS_OFF (+46)"] --> EFLAGS_VAL["EFLAGS"]
        EFLAGS_VAL --> CS_VAL["CS (CS_OFF: 44)"]
        CS_VAL --> EIP_VAL["EIP (EIP_OFF: 42)"]
        EIP_VAL --> SS_VAL["SS (SS_OFF: 40)"]
        SS_VAL --> DS_VAL["DS (DS_OFF: 38)"]
        DS_VAL --> ES_VAL["ES (ES_OFF: 36)"]
        ES_VAL --> FS_VAL["FS (FS_OFF: 34)"]
        FS_VAL --> GS_VAL["GS (GS_OFF: 32)"]
        GS_VAL --> EAX_VAL["EAX (EAX_OFF: 28)"]
        EAX_VAL --> ECX_VAL["ECX (ECX_OFF: 24)"]
        ECX_VAL --> EDX_VAL["EDX (EDX_OFF: 20)"]
        EDX_VAL --> EBX_VAL["EBX (EBX_OFF: 16)"]
        EBX_VAL --> STACK_ESP["ESP (ESP_OFF: 12)"]
        STACK_ESP --> EBP_VAL["EBP (EBP_OFF: 8)"]
        EBP_VAL --> ESI_VAL["ESI (ESI_OFF: 4)"]
        ESI_VAL --> EDI_TOP["Low Address: EDI_OFF (0)"]
    end
```

Sources: `[constants.inc:105-120]`, `[constants.inc:141-156]()`

---

## Hardware Port Constants

### UART Configuration
The UART is configured for COM1 (`0x3F8`) at 115200 baud [constants.inc:160-169]().

```mermaid
graph LR
    subgraph "UART_Ports"
        UART_BASE["UART_BASE (0x3F8)"] --> UART_RB["UART_RB / UART_DLB1 (+0)"]
        UART_BASE --> UART_IER["UART_IER / UART_DLB2 (+1)"]
        UART_BASE --> UART_FCR["UART_FCR (+2)"]
        UART_BASE --> UART_LCR["UART_LCR (+3)"]
        UART_BASE --> UART_MCR["UART_MCR (+4)"]
        UART_BASE --> UART_LSR["UART_LSR (+5)"]
    end
```

* **Baud Rate Calculation**: `UART_DIVISOR` is computed from `UART_CLOCK_SIGNAL` (`1843200`) divided by `(UART_BAUD << 4)` [constants.inc:160-163]().
* **Line Control (`UART_LCR`)**: `UART_LCR_DLA` (`0x80`) enables Divisor Latch Access; `UART_LCR_BPC_8` (`0x3`) sets 8 bits per character [constants.inc:172-173]().
* **Modem Control (`UART_MCR`)**: Configures `UART_MCR_OUT2` (`0x8`), `UART_MCR_RTS` (`0x2`), and `UART_MCR_DTR` (`0x1`) [constants.inc:176-178]().

### PIC Configuration
Master and slave Programmable Interrupt Controller (PIC) ports are defined for interrupt management [constants.inc:197-202]().
* `PIC1` (`0x20`): Master PIC base (`PIC1_COMMAND`, `PIC1_DATA`) [constants.inc:197-200]().
* `PIC2` (`0xA0`): Slave PIC base (`PIC2_COMMAND`, `PIC2_DATA`) [constants.inc:198-202]().

Sources: `[constants.inc:160-202]()`

---

## Protocol Opcodes and State Machine Constants

### Message Opcodes (`MSG_*`)
Communication between the host-side bridge and target stub relies on single-byte opcodes sent over the UART channel [constants.inc:216-226]().

| Opcode Constant | Hex Value | Description |
| :--- | :--- | :--- |
| `MSG_CTRLC` | `0x03` | Interrupt / Ctrl+C signal [constants.inc:224]() |
| `MSG_OK` | `0x04` | Acknowledgment response [constants.inc:225]() |
| `MSG_REG_WRITE` | `0xA7` | Write CPU register [constants.inc:226]() |
| `MSG_ADD_SW_BREAK` | `0xA8` | Insert software breakpoint [constants.inc:216]() |
| `MSG_REM_SW_BREAK` | `0xB8` | Remove software breakpoint [constants.inc:217]() |
| `MSG_ADD_HW_WATCH` | `0xB7` | Add hardware watchpoint [constants.inc:218]() |
| `MSG_REM_HW_WATCH` | `0xC7` | Remove hardware watchpoint [constants.inc:219]() |
| `MSG_SINGLE_STEP` | `0xC8` | Execute single instruction step [constants.inc:220]() |
| `MSG_READ_MEM` | `0xD8` | Read memory block [constants.inc:221]() |
| `MSG_CONTINUE` | `0xE8` | Resume execution [constants.inc:222]() |
| `MSG_WRITE_MEM` | `0xF8` | Write memory block [constants.inc:223]() |

### Parser States (`STATE_*`)
The target serial state machine tracks its current parsing phase using these constants [constants.inc:230-236]().
* `STATE_DEFAULT` (`0x01`): Waiting for a new command opcode [constants.inc:230]().
* `STATE_READ_MEM` (`0x02`): Reading memory parameters [constants.inc:231]().
* `STATE_WRITE_MEM` (`0x03`) & `STATE_WRITE_MEM_PARAMS` (`0x04`): Handling write memory payloads [constants.inc:232-233]().
* `STATE_SW_BREAKPOINT` (`0x05`): Software breakpoint management [constants.inc:234]().
* `STATE_REG_WRITE_PARAMS` (`0x06`): Register write parameter parsing [constants.inc:235]().
* `STATE_HW_WATCH` (`0x07`): Hardware watchpoint configuration [constants.inc:236]().

### Software Breakpoint Instruction (`STOP_OPC`)
`STOP_OPC` is defined as `0x90fdebf4`, which disassembles to a multi-byte sequence (`hlt`, `jmp $`, `nop`) used to trap execution when software breakpoints are hit [constants.inc:207-210]().

Sources: `[constants.inc:207-236]()`

---

## Debugging and CPU Control Bits

CPU control flags and debug registers configure single-stepping and hardware watchpoints/breakpoints [constants.inc:128-138]().

* **EFLAGS Bits**:
  * `EFLAGS_TF` (`1 << 8`): Trap Flag, enables single-step execution exceptions (`#DB`) [constants.inc:128]().
  * `EFLAGS_IF` (`1 << 9`): Interrupt Flag, controls maskable hardware interrupts [constants.inc:129]().
* **DR7 Control Bits**:
  * `DR7_L0` (`1 << 0`) / `DR7_L2` (`1 << 4`): Local breakpoint enable flags for debug registers `DR0` and `DR2` [constants.inc:134-135]().
  * `DR7_LE_GE` (`0x700`) / `DR7_LE_GE_L0` (`0x701`): Local/Global exact breakpoint matching bits [constants.inc:130-131]().
  * `DR7_LE2_RW` (`3 << 24`) / `DR7_LE2_4byte` (`3 << 26`): Watchpoint condition and length configuration masks [constants.inc:132-133]().
* **Stop Reasons**:
  * `STOP_REASON_NORMAL` (`10`): Normal execution stop / breakpoint hit [constants.inc:136]().
  * `STOP_REASON_WATCHPOINT` (`20`): Hardware watchpoint trigger stop [constants.inc:137]().

Sources: `[constants.inc:128-138]()`

---

# Page: Host-Side Bridge

# Host-Side Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdb.c](gdb.c)
- [main.c](main.c)
- [net.c](net.c)

</details>



The host-side bridge is a Linux C program designed to translate the standard GDB Remote Serial Protocol (RSP) into BREAD's custom, compact serial protocol. It acts as an intermediary layer running on the host machine, listening for incoming GDB connections via TCP sockets and communicating with the target machine over a physical serial device (or a bridged socket). 

This page provides a high-level architectural overview of the host bridge components. For deep technical details, refer to the respective child pages linked throughout this document.

---

## 3.1 Entrypoint and CLI Configuration

The application entrypoint initializes execution via `main.c`, which parses command-line options and configures the bridge operation mode (`MODE_SERIAL` or `MODE_SOCKET`) [main.c:31-105](). Depending on the parameters supplied, it sets default ports (e.g., GDB port `1234` and serial socket port `2345`), validates user constraints, wires file descriptors into `handler_fd` structures, and launches the execution flow [main.c:36-166]().

For details, see [Entrypoint and CLI Configuration](#3.1).

```mermaid
graph TD
    A["CLI Arguments"] --> B["parse_args() [main.c:56]"]
    B --> C{{"Mode Check [main.c:86]"}}
    C -->|MODE_SERIAL| D["setup_serial() [main.c:142]"]
    C -->|MODE_SOCKET| E["setup_server() [main.c:147]"]
    B --> F["setup_server() GDB [main.c:152]"]
    D --> G["handle_fds() [main.c:164]"]
    E --> G
    F --> G
```
Sources: `main.c:36-166`

---

## 3.2 Event Loop, Sockets and Serial I/O

Networking and I/O multiplexing are handled by `net.c` and `net.h`. Instead of employing multi-threading, the bridge utilizes a poll-based event loop (`handle_fds`) to monitor file descriptors concurrently [net.c:252-258](). This module provides routines to establish TCP listeners (`setup_server`), configure serial attributes using `termios` (`setup_serial`), guarantee complete writes (`send_all`), and dynamically swap out pending connection file descriptors (`change_handled_fd`) [net.c:73-224]().

For details, see [Event Loop, Sockets and Serial I/O](#3.2).

```mermaid
graph TD
    A["handle_fds() [net.c:252]"] --> B{{"Poll Events [net.c:270]"}}
    B -->|Accept Connection| C["setup_server() [net.c:101]"]
    B -->|Serial Input| D["setup_serial() [net.c:138]"]
    B -->|Write Request| E["send_all() [net.c:73]"]
    B -->|FD Replacement| F["change_handled_fd() [net.c:205]"]
```
Sources: `net.c:73-224`, `net.c:252-258`

---

## 3.3 GDB Remote Protocol Handling

GDB Remote Serial Protocol (RSP) packet parsing, checksum computation, and command dispatching reside in `gdb.c`. This layer translates GDB client commands into BREAD serial opcodes and maps target register layouts (`srm_x86_regs`) into standard GDB register arrays (`sx86_regs`) [gdb.c:99-161](). It also manages memory read/write requests, breakpoint state caches, and stop-reason signaling [gdb.c:195-242]().

For details, see [GDB Remote Protocol Handling](#3.3).

```mermaid
graph TD
    A["GDB Client"] -->|RSP Packet| B["gdb.c Entry"]
    B --> C["send_gdb_cmd() [gdb.c:195]"]
    C --> D["Checksum Validation [gdb.c:203]"]
    D --> E["Command Dispatch"]
    E --> F["x86 Register Mapping [gdb.c:99]"]
```
Sources: `gdb.c:45-242`

---

## 3.4 Utility Layer

Common utility functions and helper macros are provided by `util.c` and `util.h`. This module supplies fundamental routines such as hexadecimal encoding and decoding, string-to-integer conversion (`simple_read_int`), character verification macros (`expect_char`), and robust logging or error termination macros (`errx`).

For details, see [Utility Layer](#3.4).

```mermaid
graph TD
    A["Utility Invocations"] --> B["simple_read_int() [util.c]"]
    A --> C["Hex Encode/Decode [util.c]"]
    A --> D["expect_char [util.h]"]
    A --> E["errx() Logging [util.h]"]
```
Sources: `util.c`, `util.h`

---

# Page: Entrypoint and CLI Configuration

# Entrypoint and CLI Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.c](main.c)

</details>



## Purpose and Scope
This page documents the host-side entrypoint and command-line interface (CLI) configuration implemented in `main.c`. It covers command-line argument parsing via `parse_args`, the distinction between serial device mode and TCP socket mode, port defaults, file descriptor handler wiring (`handler_fd`), and the application startup sequence before entering the event loop.

Sources: `[main.c:1-166]()`

---

## Command-Line Arguments and Configuration (`parse_args`)

The host bridge accepts configurations via command-line flags processed by `parse_args`. Configuration state is maintained in the global `struct args` structure:

```c
struct args
{
	int  mode;
	int  serial_port;
	int  gdb_port;
	char *device;
};
```
Sources: `[main.c:37-48]()`

The following table summarizes the supported CLI options:

| Flag | Argument | Description | Default |
| :--- | :--- | :--- | :--- |
| `-s` | None | Enable socket mode for serial communication instead of a direct device file | Disabled (`MODE_SERIAL`) |
| `-d` | `<path>` | Path to the serial device node | `/dev/ttyUSB0` |
| `-p` | `<port>` | TCP port for serial connection (used when `-s` is active) | `2345` |
| `-g` | `<port>` | TCP port for the GDB RSP server | `1234` |
| `-h` | None | Display usage information and exit | N/A |

Argument parsing is implemented using `getopt` within a `while` loop, processing flags `-h`, `-s`, `-d`, `-p`, and `-g`:

```mermaid
graph TD
    A["main(argc, argv)"] --> B["parse_args(argc, argv)"]
    B --> C["getopt loop"]
    C -->|"-h"| D["usage(argv[0])"]
    C -->|"-s"| E["args.mode = MODE_SOCKET"]
    C -->|"-d"| F["args.device = strdup(optarg)"]
    C -->|"-p"| G["args.serial_port = simple_read_int(...)"]
    C -->|"-g"| H["args.gdb_port = simple_read_int(...)"]
    C -->|Completion| I["Validate Arguments"]
    I -->|"-s" combined with "-d"| J["fprintf(stderr, ...); usage()"]
    I -->|Default serial device| K["args.device = /dev/ttyUSB0"]
    I -->|Port validation failure| L["fprintf(stderr, ...); usage()"]

    subgraph Code_Entities
        B
        D
        E
        F
        G
        H
    end
```
*Figure 1: Command-line parsing and argument validation data flow.*

Sources: `[main.c:56-105]()`, `[main.c:111-129](), [main.c:137]()`

---

## Operational Modes: Serial vs. Socket

The bridge operates in one of two mutually exclusive data transmission modes defined by macros in `main.c`:
- `MODE_SERIAL` (`0`): Connects directly to a physical or emulated serial device node (e.g., `/dev/ttyUSB0`) using `setup_serial`.
- `MODE_SOCKET` (`1`): Binds a listening TCP port via `setup_server` to accept incoming serial streams (useful when piping through an emulator like QEMU or Bochs via TCP sockets).

```mermaid
graph TD
    A["parse_args()"] --> B{args.mode}
    B -->|MODE_SERIAL| C["setup_serial(&ser_sv_fd, args.device)"]
    B -->|MODE_SOCKET| D["setup_server(&ser_sv_fd, args.serial_port)"]
    C --> E["hfds[0].handler = handle_serial_msg"]
    D --> F["hfds[0].handler = handle_accept_serial"]

    subgraph Code_Entities
        C
        D
        E
        F
    end
```
*Figure 2: Operational mode branching during initialization.*

Sources: `[main.c:31-33](), [main.c:139-149]()`

---

## Startup Sequence and `handler_fd` Wiring

Once arguments are validated, `main()` orchestrates the initialization sequence. It configures the serial handler file descriptor (`hfds[0]`) and the GDB server file descriptor (`hfds[1]`) into a `handler_fd` array before handing control over to the polling multiplexer (`handle_fds`).

```c
struct handler_fd hfds[2] = {0};
int ser_sv_fd, gdb_sv_fd;

parse_args(argc, argv);
...
setup_server(&gdb_sv_fd, args.gdb_port);
...
hfds[0].fd = ser_sv_fd;
hfds[1].fd = gdb_sv_fd;
hfds[1].handler = handle_accept_gdb;
handle_fds(2, hfds);
```
Sources: `[main.c:132-165]()`

### Startup Execution Flow

1. **Argument Parsing**: `parse_args` evaluates inputs and establishes target ports and device paths.
2. **Serial Interface Initialization**:
   - If `MODE_SERIAL`, `setup_serial` opens and configures termios attributes for the serial device, assigning `handle_serial_msg` to `hfds[0].handler`.
   - If `MODE_SOCKET`, `setup_server` binds `args.serial_port`, assigning `handle_accept_serial` to `hfds[0].handler`.
3. **GDB Server Initialization**: `setup_server` binds `args.gdb_port` for GDB remote client connections, assigning `handle_accept_gdb` to `hfds[1].handler`.
4. **User Prompts**: Diagnostic instructions are printed to `stdout` depending on the active mode (e.g., instructing the user to turn on the debugged device or connect the serial socket *before* attaching GDB).
5. **Event Loop Entry**: `handle_fds` is invoked with the 2-element `hfds` array to begin polling.

Sources: `[main.c:132-166]()`

---

# Page: Event Loop, Sockets and Serial I/O

# Event Loop, Sockets and Serial I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [net.c](net.c)
- [net.h](net.h)

</details>



## Purpose and Scope
This page documents the network, socket, and serial I/O multiplexing layer implemented in `net.c` and `net.h`. The BREAD host-side bridge acts as an intermediary translating the GDB Remote Serial Protocol (RSP) into a compact binary protocol exchanged with the target-side debug stub (`dbg.asm`). To achieve this efficiently without multi-threading, the bridge utilizes a poll-based event multiplexing loop. This document covers socket initialization, `termios` serial configuration, reliable transmission helpers, file descriptor management, and event handling logic [net.c:1-258](), [net.h:1-42]().

Sources: [net.c:1-258](), [net.h:1-42]()

---

## 1. Multiplexing Model and Event Loop
The bridge avoids threads or complex asynchronous runtimes by employing a synchronous polling multiplexer using POSIX `poll(2)`. The core data structures managing this loop are defined in `net.c` and `net.h`. 

The central abstraction for handling file descriptors is `struct handler_fd`, which binds an integer file descriptor (`fd`) to a callback function pointer (`handler`) [net.h:28-32](). Up to `MAX_FDS` (configured to `4`) descriptors can be tracked simultaneously in the static arrays `pfds` (of type `struct pollfd`) and `hfds` (of type `struct handler_fd`) [net.c:49-54]().

```mermaid
title "Event Loop Multiplexing Architecture"
graph TD
    A["IncomingEvents" ] -->|PolledBy| B["handle_fds(int n, struct handler_fd *hfd_list) (net.c)"]
    B -->|Inspects| C["pfds[] (struct pollfd)"]
    C -->|Matches Active FD| D["hfds[] (struct handler_fd) (net.h)"]
    D -->|Executes Callback| E["handler(struct handler_fd *fd) (net.h)"]
```
*Figure 1: Mapping external I/O events to registered callbacks via `handle_fds`.*

Sources: [net.c:49-55](), [net.c:229-258](), [net.h:28-32]()

---

## 2. TCP Server Socket Setup
When operating in socket mode, the bridge listens for incoming GDB client connections over TCP. The `setup_server()` function prepares a listening socket bound to a user-specified port [net.c:101-125]().

The initialization steps are:
1. Opens a TCP socket using `socket(AF_INET, SOCK_STREAM, 0)` [net.c:106]().
2. Sets the `SO_REUSEADDR` socket option via `setsockopt()` to allow immediate rebinding after termination [net.c:110-111]().
3. Binds the socket to `INADDR_ANY` and the specified `port` (converted to network byte order via `htons`) [net.c:114-121]().
4. Listens for incoming connection requests with a backlog queue size of 1 using `listen(*srv_fd, 1)` [net.c:124]().

Sources: [net.c:101-125]()

---

## 3. Serial Port Configuration and Termios
Communication with the target machine (or an emulator running the debug stub) relies on a serial interface. The `setup_serial()` function opens the designated serial device (e.g., `/dev/ttyUSB0`) and configures it for raw binary I/O at a fixed baud rate (`BAUD_RATE` set to `B115200`) [net.c:47](), [net.c:138-167]().

```mermaid
title "Serial and Socket Setup Workflow"
graph TD
    S["Bridge Startup"] -->|Socket Mode| T["setup_server() (net.c)"]
    S -->|Serial Mode| U["setup_serial() (net.c)"]
    T -->|Binds and Listens| V["Socket FD Ready"]
    U -->|Opens Device & Sets Termios| W["Serial FD Ready"]
    V -->|Client Connects| X["change_handled_fd() (net.c)"]
    W -->|Registers fd| Y["handle_fds() Event Loop"]
    X -->|Replaces Server FD| Y
```
*Figure 2: Initialization flow for server sockets and serial devices.*

The serial port attributes are configured as follows:
* Opens the device with `O_RDWR | O_NOCTTY` to prevent the serial port from becoming the controlling terminal of the process [net.c:143]().
* Retrieves current terminal attributes using `tcgetattr()` and saves them in `savetty` to restore them upon exit via `atexit(restore_tty)` [net.c:147-150](), [net.c:166]().
* Sets input and output baud rates to `BAUD_RATE` using `cfsetispeed()` and `cfsetospeed()` [net.c:151-152]().
* Enables raw mode via `cfmakeraw()` [net.c:153]().
* Configures read behavior: `VMIN = 1` and `VTIME = 10` (1 second timeout), disables two stop bits (`~CSTOPB`), disables hardware flow control (`~CRTSCTS`), and enables local connection and receiver (`CLOCAL | CREAD`) [net.c:156-160]().
* Applies the attributes immediately using `tcsetattr(*sfd, TCSANOW, &tty)` [net.c:162]().

Sources: [net.c:47](), [net.c:128-167]()

---

## 4. Reliable Transmission and File Descriptor Lifecycle
Because standard `write(2)` or `send(2)` system calls can return having written fewer bytes than requested (especially over serial lines or under system load), BREAD implements a reliable wrapper `send_all()` [net.c:73-92]().

```c
ssize_t send_all(int conn, const void *buf, size_t len)
```
* **Parameters**: `conn` (target file descriptor), `buf` (data buffer), `len` (number of bytes to transmit) [net.c:73-74]().
* **Behavior**: Loops continuously, writing remaining buffer segments via `write()` until `len` reaches `0`. Returns `0` on complete success, or `-1` if `conn < 0` or if `write()` returns an error (`-1`) [net.c:79-91]().

### Dynamic File Descriptor Replacement (`change_handled_fd`)
When a GDB client connects to the TCP server socket, the listening socket file descriptor is no longer needed. To maintain the fixed-size poll table without spawning new threads, `change_handled_fd()` replaces the old server file descriptor slot with the newly accepted client connection [net.c:193-224]().

1. Searches the internal `pfds` array for `fd_old` [net.c:209-211]().
2. Closes `fd_old` using `close(fd_old)` [net.c:217]().
3. Overwrites the poll entry with the new file descriptor (`new_hfd->fd`), sets interest events to `POLLIN`, and assigns the new handler routine (`new_hfd->handler`) to the corresponding `hfds` slot [net.c:220-223]().

Sources: [net.c:73-92](), [net.c:193-224]()

---

# Page: GDB Remote Protocol Handling

# GDB Remote Protocol Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdb.c](gdb.c)
- [gdb.h](gdb.h)

</details>



The purpose of this page is to document the host-side GDB remote serial protocol (RSP) handling within `gdb.c`, covering packet parsing, checksum verification, command dispatch, register structure translation, and memory/breakpoint command routing. 

As a PARENT page, this section provides a high-level overview. For deep technical details on serial message handling and stop events, see [Serial Message Handling and Stop Events](#3.3.1).

---

## 1. Packet Parsing State Machine and Checksums

The GDB remote protocol bridge listens for packets originating from GDB clients, parsing them through a state machine defined by `gdb.c` [gdb.c:45-48](). Packets adhere to the standard GDB RSP format: `$data#NN`, where `NN` represents a modulo-256 checksum of the payload [gdb.c:184-187]().

The state machine tracks incoming bytes using specific parsing states:
- `GDB_STATE_START`: Expects the packet start delimiter (`$`).
- `GDB_STATE_CMD`: Accumulates packet payload bytes until the delimiter (`#`).
- `GDB_STATE_CSUM_D1` and `GDB_STATE_CSUM_D2`: Parses the two-character hex checksum.

Responses are formatted and transmitted back to the GDB client via `send_gdb_cmd`, which calculates the checksum and wraps the payload [gdb.c:195-217](). Acknowledgments and unsupported command flags are managed by inline helpers like `send_gdb_ack()` and `send_gdb_unsupported_msg()` [gdb.c:247-257]().

```mermaid
title "GDB Packet Parsing State Machine"
graph TD
    Start["Start State\nGDB_STATE_START"] -->|Get '$'| Cmd["Command Accumulation\nGDB_STATE_CMD"]
    Cmd -->|Get '#'| Csum1["Checksum Digit 1\nGDB_STATE_CSUM_D1"]
    Csum1 -->|Get Hex Char| Csum2["Checksum Digit 2\nGDB_STATE_CSUM_D2"]
    Csum2 -->|Valid Checksum| Dispatch["Command Dispatch"]
    Csum2 -->|Invalid Checksum| Start
```

Sources: `[gdb.c:45-48]`, `[gdb.c:184-257]()`

---

## 2. Command Dispatch and Register Translation

Once a valid packet is fully received and verified, `handle_gdb_msg()` (declared in `gdb.h` [gdb.h:29]()) inspects the command character (e.g., `g`, `G`, `m`, `M`, `c`, `s`, `Z`, `z`) and dispatches it accordingly. 

Because the target executes in real-mode x86 while GDB expects a standard 32-bit register layout, the bridge translates between target-specific register buffers (`struct srm_x86_regs`) and GDB's expected register layout (`struct sx86_regs`) [gdb.c:99-161](). A cached union `ux86_regs` (`x86_regs`) stores these registers to optimize queries and updates [gdb.c:172-177]().

```mermaid
title "Register Translation and Dispatch Architecture"
graph LR
    GDB["GDB Client"] -->|RSP Packet| HGM["handle_gdb_msg\n[gdb.h:29]"]
    HGM -->|Translate| UX86["ux86_regs x86_regs\n[gdb.c:172-177]"]
    UX86 -->|Target Format| SRM["struct srm_x86_regs\n[gdb.c:99-117]"]
    UX86 -->|GDB Format| SX86["struct sx86_regs\n[gdb.c:143-161]"]
    SRM -->|Serial Bridge| Target["Target Stub (dbg.asm)"]
```

Sources: `[gdb.h:28-30]`, `[gdb.c:99-177]()`

---

## 3. Memory and Breakpoint Commands

Memory read (`m`) and write (`M`) requests from GDB are translated into compact serial messages and forwarded to the target stub. Similarly, breakpoint (`Z0`/`z0`) and hardware watchpoint (`Z2`/`z2`, `Z3`/`z3`) requests invoke specific serial opcodes defined in `gdb.c` [gdb.c:50-61]().

Memory dump states are cached using variables such as `dump_buffer`, `last_dump_phys_addr`, and `last_dump_amnt` to streamline repetitive memory inspection requests [gdb.c:76-78](). Breakpoint instruction addresses are tracked via `breakpoint_insn_addr` [gdb.c:81]().

Sources: `[gdb.c:50-82]()`

---

## 4. Serial Message Handling and Stop Events (Child Summary)

The translation layer must also process inbound messages from the target serial line when execution halts. These events include normal breaks, single-step completions, hardware watchpoint hits, and software breakpoint exceptions.

For details on the serial state machine (`serial_handle`), stop data structures (`x86_stop_data`), stop reason reporting (`send_gdb_halt_reason`), and instruction patching during memory reads, see [Serial Message Handling and Stop Events](#3.3.1).

Sources: `[gdb.c:50-70]`, `[gdb.c:126-138]()`

---

# Page: Serial Message Handling and Stop Events

# Serial Message Handling and Stop Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdb.c](gdb.c)

</details>



This page details the serial message state machine, target stop data structures, halt reason reporting, and memory/breakpoint interaction implemented on the host bridge side within `gdb.c`.

---

## 1. Serial Message Handling State Machine (`serial_handle`)

The host bridge communicates with the target-side debug stub (`dbg.asm`) over a serial link. Incoming bytes from the serial file descriptor (`serial_fd`) are processed through a state machine that identifies command headers, register updates, memory reads/writes, single-stepping notifications, and breakpoint/watchpoint management events.

The serial state identifiers are defined as preprocessor macros [gdb.c:50-60]():

| Macro Name | Value | Description |
| :--- | :--- | :--- |
| `SERIAL_STATE_START` | `0x10` | Initial state waiting for command opcodes from target. |
| `SERIAL_STATE_ADD_SW_BREAK` | `0xA8` | Request to add software breakpoint. |
| `SERIAL_STATE_REM_SW_BREAK` | `0xB8` | Request to remove software breakpoint. |
| `SERIAL_STATE_SS` | `0xC8` | Single-step execution notification/command. |
| `SERIAL_STATE_READ_MEM_CMD` | `0xD8` | Memory read command state. |
| `SERIAL_STATE_CONTINUE` | `0xE8` | Continue execution state. |
| `SERIAL_STATE_WRITE_MEM_CMD` | `0xF8` | Memory write command state. |
| `SERIAL_STATE_REG_WRITE` | `0xA7` | Register write request state. |
| `SERIAL_STATE_ADD_HW_WATCH` | `0xB7` | Add hardware watchpoint state. |
| `SERIAL_STATE_REM_HW_WATCH` | `0xC7` | Remove hardware watchpoint state. |
| `SERIAL_MSG_OK` | `0x04` | Acknowledgment message byte. |

### Serial Message State Machine Flow

```mermaid
graph TD
    subg ["Serial Command Routing"]
        A["serial_fd"] --> B["serial_handle"]
        B --> C["SERIAL_STATE_START"]
        C --> D["SERIAL_STATE_ADD_SW_BREAK"]
        C --> E["SERIAL_STATE_REM_SW_BREAK"]
        C --> F["SERIAL_STATE_SS"]
        C --> G["SERIAL_STATE_READ_MEM_CMD"]
        C --> H["SERIAL_STATE_WRITE_MEM_CMD"]
        C --> I["SERIAL_STATE_REG_WRITE"]
        C --> J["SERIAL_STATE_ADD_HW_WATCH"]
        C --> K["SERIAL_STATE_REM_HW_WATCH"]
        C --> L["SERIAL_STATE_CONTINUE"]
    end
```

Sources: [gdb.c:40-62]()

---

## 2. Stop Data Structure (`x86_stop_data`) and Halt Reasons

Whenever the target debugger suspends execution (due to a breakpoint, watchpoint, single-step trap, or user interruption), it transmits a block of stop data back to the host bridge. This payload is captured into `union x86_stop_data` [gdb.c:126-138]().

### Data Layout

The stop data packet includes saved real-mode registers (`struct srm_x86_regs`), the stop reason code, the faulting/stopping address, and saved instruction bytes (when compiled without `UART_POLLING`) [gdb.c:126-138]().

```c
struct srm_x86_regs
{
	uint32_t edi;
	uint32_t esi;
	uint32_t ebp;
	uint32_t esp;
	uint32_t ebx;
	uint32_t edx;
	uint32_t ecx;
	uint32_t eax;
	uint16_t gs;
	uint16_t fs;
	uint16_t es;
	uint16_t ds;
	uint16_t ss;
	uint16_t eip;
	uint16_t cs;
	uint16_t eflags;
} __attribute__((packed));

union x86_stop_data
{
	struct d
	{
		struct   srm_x86_regs x86_regs;
		uint8_t  stop_reason;
		uint32_t stop_addr;
#ifndef UART_POLLING
		uint8_t  saved_insns[4];
#endif
	} __attribute__((packed)) d;
	uint8_t data[sizeof (struct d)];
} x86_stop_data;
```

### Stop Reasons

The bridge recognizes specific stop reason codes sent by the target stub [gdb.c:67-70]():
* `STOP_REASON_NORMAL` (`10`): Triggered by normal software/hardware breakpoints, single-stepping, or manual halts.
* `STOP_REASON_WATCHPOINT` (`20`): Triggered when a debug register (DR0-DR7) watchpoint condition is met.

### Halt Reason Reporting (`send_gdb_halt_reason`)

The function `send_gdb_halt_reason()` translates the target's stop reason into standard GDB Remote Serial Protocol (RSP) stop reply packets [gdb.c:222-242]():

```mermaid
graph TD
    subg ["Stop Event Translation"]
        A["Target Stop Event"] --> B["x86_stop_data"]
        B --> C["stop_reason"]
        C --> D{"stop_reason == STOP_REASON_NORMAL?"}
        D -- Yes --> E["send_gdb_cmd S05"]
        D -- No --> F["snprintf T05watch:stop_addr"]
        F --> G["send_gdb_cmd T05watch..."]
        E --> H["send_gdb_halt_reason"]
        G --> H
    end
```

Sources: [gdb.c:67-138](), [gdb.c:222-242]()

---

## 3. Instruction Patching and Memory Operations

To handle breakpoints and memory inspection safely in real-mode x86, the bridge coordinates memory reads, writes, and address translation.

### Address Translation (`TO_PHYS`)
Real-mode segment-offset pairs are converted to linear physical addresses using the macro [gdb.c:37-38]():
```c
#define TO_PHYS(S,O) (((S) << 4)+(O))
```

### Memory Dumps and Breakpoint Caching
Memory reads and writes interact with a local cache buffer (`dump_buffer`) to optimize packet generation for GDB memory requests (`m` and `M` packets). Software breakpoints utilize `breakpoint_insn_addr` to track active patch locations [gdb.c:75-82](). When instructions are read or modified around breakpoint zones, the bridge ensures original instruction bytes are preserved or restored accordingly via `saved_insns` [gdb.c:133-135]().

Sources: [gdb.c:37-82](), [gdb.c:126-138]()

---

# Page: Utility Layer

# Utility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util.c](util.c)
- [util.h](util.h)

</details>



The utility layer provides fundamental helper functions, memory management buffers, string-to-integer parsers, validation macros, serial transmission wrappers, and logging routines. These utilities are shared across the host-side GDB bridge components (`main.c`, `gdb.c`, `net.c`) to parse incoming GDB Remote Serial Protocol packets and format outgoing binary and ASCII payloads.

Sources: `[util.h:1-120]`, `[util.c:1-213]`

---

## 1. Hexadecimal Encoding and Decoding

GDB Remote Serial Protocol communicates memory contents, register values, and addresses as ASCII-encoded hexadecimal strings. The utility layer manages these transformations via dynamic buffer allocation and nibble-level conversion routines.

* `gbuffer` and `gbuffer_size`: Static internal buffer pointers that hold dynamically allocated memory for GDB message conversions [util.c:31-35].
* `increase_buffer(size_t new_size)`: Checks if `gbuffer_size` is smaller than `new_size`, invoking `realloc` and calling `errx` if allocation fails [util.c:43-55].
* `to_digit(int nibble)`: Inline helper that converts a 4-bit binary nibble (0–15) to its corresponding ASCII hexadecimal character (`0-9`, `a-f`) [util.c:57-69].
* `to_value(int ch)`: Inline helper that converts an ASCII hexadecimal character to its 4-bit integer value, returning `-1` on invalid input [util.c:70-90].
* `encode_hex(const char *data, size_t len)`: Encodes binary input `data` of length `len` into a doubled-size ASCII-hex string stored in `gbuffer` [util.c:105-119].
* `decode_hex(const char *data, size_t len)`: Decodes an ASCII-hex string `data` of length `len` into binary format within `gbuffer` [util.c:132-147].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["encode_hex"] --> B["increase_buffer"]
        B --> C["gbuffer"]
        A --> D["to_digit"]
        E["decode_hex"] --> B
        E --> F["to_value"]
    end

    subgraph "Natural Language Space"
        G["Binary Data Buffer"] -->|Processed by| A
        D -->|Converts Nibble to ASCII| H["Hex ASCII String"]
        H -->|Processed by| E
        F -->|Converts ASCII to Nibble| I["Decoded Binary Buffer"]
    end

    A -.-> G
    E -.-> H
```
*Sources: `[util.c:30-147]`*

Sources: `[util.c:30-147]`

---

## 2. Integer Parsing Utilities

GDB packet payloads frequently encode addresses and lengths in variable-length hexadecimal or decimal text fields. The parsing functions convert these text streams into numeric values.

* `read_int(const char *buff, size_t *len, const char **endptr, int base)`: Parses an integer from `buff` using the specified `base` (10 or 16). It updates the remaining length pointer `*len`, records the first non-numeric character position in `*endptr` if provided, and computes the resulting integer [util.c:164-195].
* `simple_read_int(const char *buf, size_t len, int base)`: A wrapper around `read_int` that ignores length updates and non-digit end pointers, returning the parsed integer directly [util.c:208-212].

Sources: `[util.c:164-212]`

---

## 3. Parsing and Serial Helper Macros

To simplify packet validation during GDB command processing, `util.h` defines assertion macros that check input characters and immediately return on failure.

* `expect_char(c, buf, len)`: Asserts that the character at `*buf` matches `c`. On mismatch, logs an error via `errw`, sends a GDB error packet, and returns `-1`. On match, increments `buf` and decrements `len` [util.h:38-47].
* `expect_char_range(c_start, c_end, buf, len)`: Asserts that the character at `*buf` falls within the inclusive ASCII range `c_start` to `c_end` [util.h:53-63].
* `send_serial_byte(b)`: Wraps `send_all` to transmit an 8-bit integer `b` to `serial_fd` [util.h:65-70].
* `send_serial_word(w)`: Transmits a 16-bit word `w` to `serial_fd` [util.h:72-77].
* `send_serial_dword(dw)`: Transmits a 32-bit double word `dw` to `serial_fd` [util.h:79-84].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        INP["Incoming RSP Packet Buffer"] --> MAC["expect_char"]
        MAC -->|Mismatch| ERR["errw / send_gdb_error"]
        MAC -->|Match| ADV["Advance Buffer Pointer"]
        ADV --> PAR["read_int / simple_read_int"]
    end

    subgraph "Validation Pipeline"
        INP -->|Character Check| MAC
        ERR -->|Abort Operation| RET["Return -1"]
        PAR -->|Numeric Extraction| VAL["Numeric Result"]
    end
```
*Sources: `[util.h:38-63]`, `[util.c:164-212]`*

Sources: `[util.h:38-84]`

---

## 4. Logging and Error Handling Macros

The utility layer standardizes error reporting and conditional verbose tracing across the bridge application.

| Macro Name | Arguments | Behavior | Code Reference |
| :--- | :--- | :--- | :--- |
| `errx` | `__VA_ARGS__` | Prints formatted string to `stderr` and exits with code `1`. | `[util.h:90-95]` |
| `errw` | `__VA_ARGS__` | Prints formatted string to `stderr` and returns `1`. | `[util.h:97-101]` |
| `LOG_CMD_REC` | `__VA_ARGS__` | Conditionally prints debug logs to `stderr` when `VERBOSE` is defined. | `[util.h:103-110]` |
| `ABS` | `N` | Computes the absolute value of `N`. | `[util.h:87]` |
| `MIN` | `x, y` | Returns the minimum of `x` and `y`. | `[util.h:88]` |

Sources: `[util.h:87-110]`

---

# Page: Tooling, Emulation and Repo Config

# Tooling, Emulation and Repo Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bochsrc.txt](.bochsrc.txt)
- [Makefile](Makefile)

</details>



## Overview and Scope

This section provides a high-level overview of BREAD's auxiliary tooling, build orchestration, emulation environments, and symbol translation utilities. BREAD relies on a standard GNU `Makefile` to compile the host-side `bridge` program and assemble the target-side real-mode components [Makefile:28] into bootable images [Makefile:62-63]. For testing and validation without physical hardware, the repository includes configurations for both Bochs and QEMU [Makefile:66-70], bridging target serial I/O over TCP sockets [.bochsrc.txt:12-12]. Additionally, symbol translation scripts convert flat text label maps into ELF symbol files for GDB integration.

- For build targets and compilation flags, see [Build System](#4.1).
- For emulator setups and GDB configurations, see [Emulator Testing (Bochs/QEMU) and GDB Config](#4.2).
- For symbol table generation, see [Symbol Files and symbolify.py](#4.3).

---

## 4.1 Build System

The build system is managed via the top-level `Makefile` [Makefile:1-79]. It compiles the host C source files (`gdb.c`, `main.c`, `net.c`, `util.c`) into the `bridge` executable [Makefile:26,58-59] and invokes `nasm` to build flat binary ROMs and binaries from assembly sources like `dbg.asm` and `boot.asm` [Makefile:52-53]. Conditional compilation flags such as `VERBOSE` [Makefile:31-33] and `UART_POLLING` [Makefile:36-41] configure logging verbosity and serial communication modes across both host and target components. 

The build flow combines the primary bootloader and the debugging stub into a single floppy image `bootable.img` [Makefile:62-63], and provides convenient developer targets for launching emulators (`bochs`, `qemu`) [Makefile:66-70] alongside clean-up routines [Makefile:73-76].

```mermaid
graph TD
    M["Makefile"] -->|CC CFLAGS| B["bridge"]
    M -->|nasm -fbin| D["dbg.bin"]
    M -->|nasm -fbin| BT["boot.bin"]
    BT -->|cat| IMG["bootable.img"]
    D -->|cat| IMG
    IMG -->|bochs target| BO["bochs"]
    IMG -->|qemu target| QM["qemu-system-i386"]
```
*Sources: [Makefile:1-79]*

For details, see [Build System](#4.1).

---

## 4.2 Emulator Testing (Bochs/QEMU) and GDB Config

To test BREAD without dedicated legacy hardware, the project uses emulators configured to emulate x86 real-mode environments with serial port redirection. Bochs is configured via `.bochsrc.txt` [.bochsrc.txt:1-13], mapping `com1` to a socket client listening on `localhost:2345` [.bochsrc.txt:12-12]. Similarly, the `qemu` make target launches `qemu-system-i386` using `bootable.img` as a floppy disk image while exposing a TCP serial interface and a GDB stub port [Makefile:68-70]. Host-side debugging sessions attach directly to these exposed ports using GDB configuration scripts and XML register descriptions.

```mermaid
graph TD
    IMG["bootable.img"] -->|"-fda bootable.img"| Q["qemu-system-i386"]
    IMG -->|"-q -f .bochsrc.txt"| B["bochs"]
    B -->|"com1 socket-client localhost:2345"| BR["bridge"]
    Q -->|"-serial tcp:127.0.0.1:2345"| BR
    BR -->|"-gdb tcp::5678"| G["gdb"]
```
*Sources: [Makefile:68-70], [.bochsrc.txt:1-13]*

For details, see [Emulator Testing (Bochs/QEMU) and GDB Config](#4.2).

---

## 4.3 Symbol Files and symbolify.py

Real-mode x86 assembly lacks native ELF section headers or symbol tables when compiled as flat binaries (`.bin`). To enable symbolic debugging inside GDB, BREAD includes auxiliary tooling like `symbolify.py`. This script converts text-based address-and-label mapping files (such as `symbols/ami_ipm41d3.txt`) into minimal ELF symbol files. These generated symbols can then be loaded by GDB via the `add-symbol-file` command, mapping raw memory addresses back to meaningful routine and variable names during target execution.

```mermaid
graph TD
    TXT["symbols/ami_ipm41d3.txt"] -->|symbolify.py| ELF["Minimal ELF Symbol File"]
    ELF -->|add-symbol-file| GDB["gdb"]
    BR["bridge"] -->|RSP Translate| GDB
```
*Sources: [symbols/ami_ipm41d3.txt]*

For details, see [Symbol Files and symbolify.py](#4.3).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)

</details>



## 1. Purpose and Scope
This page documents the build system configuration for the BREAD project, governed primarily by the `Makefile` [Makefile:1-78]() and auxiliary exclusion rules in `.gitignore` [.gitignore:1-14](). The build system is responsible for compiling the Linux-side host bridge utility (`bridge`), assembling the target-side real-mode debugger (`dbg.bin`), building a bootable floppy/disk image (`bootable.img`), and managing build configurations such as `UART_POLLING` and `VERBOSE` compilation flags.

---

## 2. Makefile Architecture and Build Targets
The `Makefile` uses GNU Make syntax to coordinate the compilation of C source files using `cc` and flat binary assembly using NASM [Makefile:23-54](). 

### Primary Targets
- **`all`**: Builds the complete set of binaries (`bridge`, `boot.bin`, `dbg.bin`, `bootable.img`) [Makefile:28-45]().
- **`bridge`**: Links the host-side components (`gdb.o`, `main.o`, `net.o`, `util.o`) into the final executable [Makefile:26-58]().
- **`%.bin`**: General pattern rule for assembling raw flat binaries from NASM source files using `-fbin` [Makefile:52-53]().
- **`bootable.img`**: Concatenates the bootloader binary (`boot.bin`) and debugger stub binary (`dbg.bin`) to generate a bootable image [Makefile:62-63]().
- **`bochs` / `qemu`**: Emulation targets that spin up Bochs or QEMU using the generated `bootable.img` [Makefile:66-70]().
- **`clean`**: Removes all intermediate object files (`.o`), dependency files (`.d`), generated binaries (`.bin`, `bridge`), and final images (`.img`) [Makefile:73-76]().

```mermaid
graph TD
    A["Makefile"] --> B["C Source Files"]
    A --> C["ASM Source Files"]
    B --> D["bridge"]
    C --> E["boot.bin"]
    C --> F["dbg.bin"]
    E --> G["bootable.img"]
    F --> G["bootable.img"]
    G --> H["bochs target"]
    G --> I["qemu target"]

    subgraph "Code Entity Space"
    D
    E
    F
    G
    end

    Sources: [Makefile:23-70]()
```

---

## 3. Configuration Flags: `UART_POLLING` and `VERBOSE`
The build system supports configuration flags passed via environment variables to customize the communication behavior and output verbosity of both the host bridge and target stub.

- **`VERBOSE`**: When set to `yes`, appends `-DVERBOSE` to `CFLAGS`, enabling detailed debug logs on the host bridge [Makefile:31-33]().
- **`UART_POLLING`**: Enabled by default (`UART_POLLING ?= yes`), appends `-DUART_POLLING` to both `CFLAGS` (host) and `ASMFLAGS` (target). This configures the target stub and host bridge to poll the UART interface rather than relying exclusively on hardware interrupts [Makefile:36-41]().

```mermaid
graph TD
    J["Environment / CLI"] -->|VERBOSE=yes| K["CFLAGS += -DVERBOSE"]
    J -->|UART_POLLING=yes| L["CFLAGS += -DUART_POLLING"]
    J -->|UART_POLLING=yes| M["ASMFLAGS += -DUART_POLLING"]
    
    subgraph "Code Entity Space"
    K
    L
    M
    end

    Sources: [Makefile:31-41]()
```

---

## 4. Dependency Tracking and Clean Artifacts
- **Dependency Generation**: Compilation automatically generates dependency files (`.d`) via `-MMD -MP` flags [Makefile:25](). These are included at the end of the `Makefile` to ensure correct incremental builds [Makefile:78]().
- **Git Ignored Artifacts**: The `.gitignore` file excludes generated temporary files, object files, dependency files, binaries, images, and emulator logs (`bx_enh_dbg.ini`, `bochsout.txt`) to keep the working tree clean [.gitignore:1-14]().

```mermaid
graph TD
    N["Source Files (.c / .asm)"] --> O["Compiler / Assembler"]
    O --> P["Object & Binaries (.o, .bin, .img)"]
    O --> Q["Dependency Files (.d)"]
    Q --> R["Included via -include $(DEP)"]
    
    subgraph "Code Entity Space"
    P
    Q
    R
    end

    Sources: [Makefile:25-78](), [.gitignore:1-14]()
```

---
Sources: [Makefile:1-78](), [.gitignore:1-14]()

---

# Page: Emulator Testing (Bochs/QEMU) and GDB Config

# Emulator Testing (Bochs/QEMU) and GDB Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bochsrc.txt](.bochsrc.txt)
- [.gdbinit](.gdbinit)
- [.i386-32bit.xml](.i386-32bit.xml)
- [.target.xml](.target.xml)
- [boot.asm](boot.asm)

</details>



## Purpose and Scope
This page details the emulation and testing infrastructure for the BREAD debugging environment. It covers the 16-bit real-mode bootloader (`boot.asm`), the Bochs emulator configuration (`.bochsrc.txt`), the GDB client initialization configuration (`.gdbinit`), and the target architecture XML files (`.target.xml` and `.i386-32bit.xml`) that allow GDB to correctly interpret 16-bit x86 (`i8086`) registers, control flags, and memory spaces.

---

## 1. Bootloader Orchestration (`boot.asm`)

The `boot.asm` file implements a standard 512-byte master boot record (MBR) for 16-bit real-mode x86 execution (`[BITS 16]`) [boot.asm:23-24](). It runs when the emulator boots from a floppy image (`bootable.img`) and prepares the environment before transferring control to the debug stub or payload module.

### Initialization and Sector Loading
Upon execution at memory address `0x7C00` (`[ORG 0x7C00]`) [boot.asm:24](), `boot_init` disables interrupts via `cli`, establishes a stack segment (`ss`) below the bootloader workspace, and sets the stack pointer (`sp`) to `4096` [boot.asm:26-31](). 

It then loads 10 disk sectors starting from sector 2 (`cl = 2`) into segment `0x1000` (`es = 0x1000`, `bx = 0x0000`) using BIOS interrupt `0x13` (`read_sectors`) [boot.asm:33-40]() and [boot.asm:47-58](). If a read error occurs (`jc .again`), it resets the disk controller (`xor ax, ax; int 0x13`) and retries indefinitely [boot.asm:52-57]().

Once loaded, execution jumps via a far call to the payload module located at `0x1000:0x0000` [boot.asm:42](). If the module ever returns, the bootloader enters an infinite halt state (`jmp $`) [boot.asm:44-45]().

```mermaid
graph TD
    Start["boot_init [boot.asm:26]"] --> SetupStack["Setup Stack SS:SP [boot.asm:27-31]"]
    SetupStack --> ReadSec["read_sectors int 0x13 [boot.asm:33-39]"]
    ReadSec --> CheckErr{"Carry Set? [boot.asm:52]"}
    CheckErr -->|Yes| ResetDisk["Reset Disk int 0x13 [boot.asm:55-56]"]
    ResetDisk --> ReadSec
    CheckErr -->|No| FarCall["call 0x1000:0x0000 [boot.asm:42]"]
    FarCall --> Hang["jmp $ [boot.asm:44-45]"]
```

Sources: [boot.asm:23-61]()

---

## 2. Bochs Emulation Environment (`.bochsrc.txt`)

Bochs is used for cycle-accurate x86 emulation and hardware debugging. The configuration file `.bochsrc.txt` defines the virtual machine hardware profile.

### Configuration Parameters
* **Memory and CPU**: Allocates 16 megabytes of RAM (`megs: 16`) and emulates an Intel Pentium 4 Willamette processor (`cpu: model=p4_willamette`) [.bochsrc.txt:1-2]().
* **BIOS / VGA**: Points to system BIOS and VGA BIOS images [.bochsrc.txt:3-4]().
* **Storage**: Inserts `bootable.img` as the primary 1.44MB floppy disk (`floppya`) and sets the boot priority to floppy (`boot: a`) [.bochsrc.txt:5-6]().
* **Serial Port & Bridge**: Configures COM1 (`com1`) as enabled, running in socket-client mode, connecting to `localhost:2345` where the BREAD host-side bridge listens [.bochsrc.txt:12]().
* **Debugging**: Enables magic breakpoints (`magic_break: enabled=1`) and X11 GUI debugging (`display_library: x, options="gui_debug"`) [.bochsrc.txt:10-11]().

```mermaid
graph LR
    BochsCPU["Bochs CPU / BIOS [.bochsrc.txt:2-3]"] --> Com1Port["com1 socket-client localhost:2345 [.bochsrc.txt:12]"]
    Com1Port --> HostBridge["BREAD Host-Side Bridge (main.c)"]
    FloppyImg["floppya bootable.img [.bochsrc.txt:5]"] --> BochsBoot["Boot Sector 0x7C00 (boot.asm)"]
```

Sources: [.bochsrc.txt:1-12]()

---

## 3. GDB Client Initialization (`.gdbinit`)

The `.gdbinit` configuration script automates the setup of the GNU Debugger session when connecting to the BREAD host bridge or emulator.

```ini
set confirm off
target remote localhost:1234
set tdesc filename .target.xml
set history save on
set output-radix 16
layout regs
focus cmd
```
[.gdbinit:1-7]()

### Key Settings
* **`target remote localhost:1234`**: Connects GDB to the BREAD Linux GDB bridge socket [.gdbinit:2]().
* **`set tdesc filename .target.xml`**: Loads the custom target description file to override default 32-bit/64-bit architectures with an 16-bit `i8086` core description [.gdbinit:3]().
* **`layout regs` & `focus cmd`**: Automatically opens the register/source TUI layout and focuses the command prompt for usability [.gdbinit:6-7]().

Sources: [.gdbinit:1-7]()

---

## 4. Target Architecture XML Descriptions (`.target.xml` and `.i386-32bit.xml`)

Because GDB defaults to modern 32-bit or 64-bit execution models, BREAD supplies target XML descriptions to inform GDB about the 16-bit real-mode environment (`i8086`).

### Target Layout (`.target.xml`)
The `.target.xml` file specifies the top-level architecture as `i8086` and includes the expanded register and flag features from `.i386-32bit.xml` [.target.xml:1]().

```xml
<?xml version="1.0"?><!DOCTYPE target SYSTEM "gdb-target.dtd"><target><architecture>i8086</architecture><xi:include href=".i386-32bit.xml"/></target>
```
[.target.xml:1]()

### Core Registers and EFLAGS (`.i386-32bit.xml`)
The `.i386-32bit.xml` file describes general-purpose registers (`eax`, `ecx`, `edx`, `ebx`, `esp`, `ebp`, `esi`, `edi`), the instruction pointer (`eip`), segment registers (`cs`, `ss`, `ds`, `es`, `fs`, `gs`), control registers (`cr0`-`cr8`), and processor flags (`eflags`) [.i386-32bit.xml:37-129]().

```xml
  <flags id="i386_eflags" size="4">
	<field name="ID" start="21" end="21"/>
	<field name="VIP" start="20" end="20"/>
	<field name="VIF" start="19" end="19"/>
	<field name="AC" start="18" end="18"/>
	<field name="VM" start="17" end="17"/>
	<field name="RF" start="16" end="16"/>
	<field name="NT" start="14" end="14"/>
	<field name="IOPL" start="12" end="13"/>
	<field name="OF" start="11" end="11"/>
	<field name="DF" start="10" end="10"/>
	<field name="IF" start="9" end="9"/>
	<field name="TF" start="8" end="8"/>
	<field name="SF" start="7" end="7"/>
	<field name="ZF" start="6" end="6"/>
	<field name="AF" start="4" end="4"/>
	<field name="PF" start="2" end="2"/>
	<field name="CF" start="0" end="0"/>
  </flags>
```
[.i386-32bit.xml:12-35]()

```mermaid
graph TD
    GDBClient["GDB Client (.gdbinit)"] --> ReadXML["Read Target XML [.target.xml:1]"]
    ReadXML --> ArchDef["Define Architecture: i8086 [.target.xml:1]"]
    ArchDef --> RegInclude["Include .i386-32bit.xml [.target.xml:1]"]
    RegInclude --> RegMap["Map Core Registers: eax..edi, eip, cs..gs [.i386-32bit.xml:37-54]"]
    RegMap --> FlagMap["Map EFLAGS & CR0..CR4 [.i386-32bit.xml:12-35, 124-129]"]
```

Sources: [.target.xml:1](), [.i386-32bit.xml:11-176]()

---

# Page: Symbol Files and symbolify.py

# Symbol Files and symbolify.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [symbolify.py](symbolify.py)
- [symbols/ami_ipm41d3.txt](symbols/ami_ipm41d3.txt)

</details>



## Purpose and Scope

When debugging raw binary environments such as BIOS ROM images or bare-metal x86 real-mode code without native ELF headers, GDB lacks symbol information (function names, entry points, and global variables). The `symbolify.py` script bridges this gap by parsing plain-text address-to-label mapping files (such as `symbols/ami_ipm41d3.txt`) and compiling them into minimal ELF symbol files. These generated ELF files can then be loaded into GDB via `add-symbol-file`, enabling symbolic debugging over the BREAD GDB bridge.

Sources: `symbolify.py:1-84` [symbolify.py:1-83](), `symbols/ami_ipm41d3.txt:1-181` [symbols/ami_ipm41d3.txt:1-180]()

---

## Script Implementation and Data Flow

The `symbolify.py` utility follows a five-step pipeline to transform text mappings into an ELF symbol container:

1. **Argument Validation & Parsing**: The script expects exactly two arguments (`input_symbols.txt` and `output_elf`) [symbolify.py:30-33](). It reads the input text file line by line, stripping whitespace, filtering out empty lines, and truncating inline comments starting with `#` [symbolify.py:39-46](). Lines containing exactly two tokens (`address` and `symbol_name`) are accumulated into `symbol_data` [symbolify.py:48-51]().
2. **Assembly Stub Generation**: A minimal assembly file (`.asm.s`) containing a standard `.text` section, global `_start` label, and a `nop` instruction is written to disk [symbolify.py:54-63]().
3. **Compilation and Linking**: The GNU assembler (`as`) compiles `.asm.s` into `.asm.o`, and the linker (`ld`) creates a base ELF binary (`output_elf`) configured with a text base address of `0` (`-Ttext=0`) [symbolify.py:65-67]().
4. **Debug Symbol Extraction**: `objcopy --only-keep-debug` isolates the debugging symbols [symbolify.py:69-70]().
5. **Symbol Injection**: The script constructs an `objcopy` command populated with repeated `--add-symbol {symbol_name}=.text:{address}` arguments for every entry in `symbol_data`, updating the target ELF file in-place [symbolify.py:73-81]().

```mermaid
graph TD
    A["sys.argv"] -->|Validate| B["symbolify.py"]
    B -->|ParseText| C["AMI_IPM41D3_Text_File"]
    C -->|ExtractPairs| D["symbol_data_List"]
    B -->|WriteAsm| E[".asm.s"]
    E -->|Assemble| F["as_compiler"]
    F -->|Link| G["ld_linker"]
    G -->|IsolateDebug| H["objcopy_debug"]
    H -->|InjectSymbols| I["output_elf"]
    D -->|AddSymbolArgs| I
```
*Figure 1: `symbolify.py` data flow from text map to ELF output.*

Sources: `symbolify.py:30-84` [symbolify.py:30-83]()

---

## Symbol File Format (`symbols/ami_ipm41d3.txt`)

The `symbols/ami_ipm41d3.txt` file provides reverse-engineered symbol mappings for the PCWare IPM41-D3 AMIBIOS8 ROM image [symbols/ami_ipm41d3.txt:1-18](). 

### File Structure
* **Header Comments**: Document metadata including ROM MD5 hashes, source archive links, module base addresses, and reverse-engineering disclaimers [symbols/ami_ipm41d3.txt:1-25]().
* **Symbol Mappings**: Each entry maps a hexadecimal address to a descriptive symbol name, frequently accompanied by an inline 5-byte instruction signature comment to facilitate identification across different ROM revisions [symbols/ami_ipm41d3.txt:20-26]().
* **Categorized Modules**: Symbols are grouped by functional modules such as `Module 0x1B` (print/keyboard routines, CPU name queries) and `Module 0x18` (Display Manager low-level character printing) [symbols/ami_ipm41d3.txt:29-123]().

### Example Entries
* Reset vector: `0xffff0 resetvector` [symbols/ami_ipm41d3.txt:26-26]()
* Low-level character output: `0xf7608 print_char_in_al` [symbols/ami_ipm41d3.txt:35-35]()
* Display Manager entry point: `0x61b50 dmgr_entry` [symbols/ami_ipm41d3.txt:60-60]()
* Display pixel renderer: `0x63892 dmgr_actual_print_pixels` [symbols/ami_ipm41d3.txt:89-89]()

```mermaid
graph TD
    A["ami_ipm41d3.txt"] -->|LineReader| B["symbolify.py"]
    B -->|SplitTokens| C["address_Hex"]
    B -->|SplitTokens| D["symbol_name_Str"]
    C -->|FormatArg| E["objcopy_AddSymbol"]
    D -->|FormatArg| E
    E -->|ExecuteSubprocess| F["GDB_Compatible_ELF"]
```
*Figure 2: Text symbol ingestion and conversion pipeline.*

Sources: `symbols/ami_ipm41d3.txt:1-181` [symbols/ami_ipm41d3.txt:1-180](), `symbolify.py:39-51` [symbolify.py:39-51]()

---

# Page: Glossary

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