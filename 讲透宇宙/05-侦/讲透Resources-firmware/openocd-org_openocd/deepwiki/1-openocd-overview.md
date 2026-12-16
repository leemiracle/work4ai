<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · page 1 OpenOCD Overview · fetched 2026-11-16 -->

# OpenOCD Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS](NEWS)
- [configure.ac](configure.ac)
- [contrib/60-openocd.rules](contrib/60-openocd.rules)
- [contrib/list_example.c](contrib/list_example.c)
- [doc/openocd.texi](doc/openocd.texi)
- [src/flash/startup.tcl](src/flash/startup.tcl)
- [src/helper/binarybuffer.c](src/helper/binarybuffer.c)
- [src/helper/binarybuffer.h](src/helper/binarybuffer.h)
- [src/helper/command.c](src/helper/command.c)
- [src/helper/command.h](src/helper/command.h)
- [src/helper/list.h](src/helper/list.h)
- [src/helper/log.c](src/helper/log.c)
- [src/helper/log.h](src/helper/log.h)
- [src/helper/options.c](src/helper/options.c)
- [src/helper/startup.tcl](src/helper/startup.tcl)
- [src/jtag/drivers/Makefile.am](src/jtag/drivers/Makefile.am)
- [src/jtag/interface.c](src/jtag/interface.c)
- [src/jtag/interface.h](src/jtag/interface.h)
- [src/jtag/interfaces.c](src/jtag/interfaces.c)
- [src/jtag/interfaces.h](src/jtag/interfaces.h)
- [src/jtag/startup.tcl](src/jtag/startup.tcl)
- [src/openocd.c](src/openocd.c)
- [src/server/startup.tcl](src/server/startup.tcl)
- [src/target/startup.tcl](src/target/startup.tcl)
- [tcl/target/gigadevice/gd32e23x.cfg](tcl/target/gigadevice/gd32e23x.cfg)
- [tcl/target/gigadevice/gd32vf103.cfg](tcl/target/gigadevice/gd32vf103.cfg)

</details>



OpenOCD (Open On-Chip Debugger) is an open-source software tool that provides debugging, in-system programming, and boundary-scan testing for embedded systems. It acts as a bridge between your computer and various debug adapters which connect to a wide range of target devices. OpenOCD enables users to control and communicate with embedded target systems for debugging, programming, and testing purposes.

## Purpose and Scope

This document provides a high-level overview of OpenOCD's architecture, its key components, and how these components interact with each other. It serves as an entry point for understanding the OpenOCD system as a whole. For more detailed information about specific subsystems, please refer to the corresponding wiki pages.

## Architecture Overview

OpenOCD's architecture consists of five major subsystems that work together to provide debugging, programming, and boundary-scan capabilities. The relative importance and complexity of each subsystem is reflected in their interdependencies and the amount of code dedicated to each.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        GDB[GDB Client]
        TELNET[Telnet Client]
        TCL_CLIENT[TCL Scripts/CLI]
    end
    
    subgraph "Server Framework"
        SERVER[server.c<br/>Main Event Loop]
        GDB_SRV[gdb_server.c<br/>GDB Protocol Handler]
        TELNET_SRV[telnet_server.c<br/>Telnet Interface]
        TCL_SRV[tcl_server.c<br/>TCL Interface]
    end
    
    subgraph "Command System"
        CMD[command.c<br/>Jim Tcl Interpreter<br/>Command Dispatch]
        LOG[log.c<br/>Logging System]
        OPTS[options.c<br/>CLI Parser]
    end
    
    subgraph "JTAG Transport"
        JTAG_CORE[jtag.c/core.c<br/>TAP Management<br/>Command Queue]
        JTAG_TCL[jtag/tcl.c<br/>JTAG Commands]
        SVF[svf.c/xsvf.c<br/>Vector Players]
        DRIVERS[Adapter Drivers<br/>FTDI, ST-Link, etc.]
    end
    
    subgraph "Target Management"
        TARGET[target.c<br/>Generic Target API<br/>State Machine<br/>Events]
        TARGET_TYPES[Target Implementations<br/>Cortex-M, Cortex-A<br/>ARM7/9, RISC-V, etc.]
        BREAKPOINTS[breakpoints.c<br/>BP/WP Management]
    end
    
    subgraph "Flash Programming"
        FLASH_CORE[flash/nor/core.c<br/>Flash Operations API]
        FLASH_TCL[flash/nor/tcl.c<br/>Flash Commands]
        FLASH_DRIVERS[Flash Drivers<br/>STM32, LPC, CFI, etc.]
    end
    
    GDB --> GDB_SRV
    TELNET --> TELNET_SRV
    TCL_CLIENT --> TCL_SRV
    
    GDB_SRV --> SERVER
    TELNET_SRV --> SERVER
    TCL_SRV --> SERVER
    
    SERVER --> CMD
    
    CMD --> TARGET
    CMD --> JTAG_CORE
    CMD --> FLASH_CORE
    CMD --> LOG
    
    TARGET --> TARGET_TYPES
    TARGET --> BREAKPOINTS
    
    TARGET_TYPES --> JTAG_CORE
    
    JTAG_CORE --> JTAG_TCL
    JTAG_CORE --> SVF
    JTAG_CORE --> DRIVERS
    
    FLASH_CORE --> FLASH_TCL
    FLASH_CORE --> FLASH_DRIVERS
    FLASH_CORE --> TARGET
```

Sources: [src/openocd.c:236-251](), [src/server/server.c:38-56](), [src/helper/command.c:1-31](), [src/jtag/jtag.h:13-57](), [src/target/target.h:119-213](), [src/flash/nor/core.h:1-40]()

### The Five Major Subsystems

#### 1. Command System (command.c, Jim Tcl Integration)

The command system is the central coordination point for OpenOCD. It uses the Jim Tcl interpreter to provide a flexible scripting environment and command dispatch mechanism.

- **Key Components:**
  - Jim Tcl interpreter integration [src/helper/command.c:86-101]()
  - Command registration and dispatch [src/helper/command.c:167-212]()
  - Command mode management (CONFIG vs EXEC) [src/helper/command.h:39-44]()
  - Command context management [src/helper/command.h:52-67]()

- **Command Execution:** Commands flow through `command_run_line()` [src/helper/command.c:497-551](), which evaluates Tcl scripts and dispatches to registered handlers via `jim_command_dispatch()` [src/helper/command.c:39-43]().

For more details, see [Application Lifecycle and Command System](#2.1).

Sources: [src/helper/command.c:1-100](), [src/helper/command.h:39-44]()

#### 2. Server Framework (server.c, Event Loop)

The server framework provides the main event loop and manages client connections. It coordinates between different protocol servers (GDB, Telnet, TCL) and the command system.

- **Key Components:**
  - Main event loop `server_loop()` [src/server/server.c:313-400]()
  - Connection management [src/server/server.c:57-154]()
  - GDB Remote Serial Protocol implementation [src/server/gdb_server.c:44-106]()
  - Telnet server [src/server/telnet_server.c:23-56]()
  - TCL server [src/server/tcl_server.c:12-40]()

- **Service Architecture:** Each service type (GDB, Telnet, TCL) implements callbacks for `new_connection`, `input`, and `connection_closed` [src/server/server.h:27-52]().

For more details, see [Server Framework and Client Interfaces](#2.2).

Sources: [src/server/server.c:1-100]()

#### 3. JTAG Transport (jtag.c/core.c, TAP State Machine)

The JTAG transport layer manages the Test Access Port (TAP) state machine and provides a command queue for JTAG/SWD operations. It abstracts hardware adapter differences.

- **Key Components:**
  - TAP state machine management [src/jtag/core.c:353-596]()
  - Command queue execution [src/jtag/core.c:1416-1502]()
  - IR/DR scan operations [src/jtag/core.c:362-482]()
  - Adapter driver abstraction [src/jtag/interface.h:1-50]()
  - SVF/XSVF file format support [src/svf/svf.c:1-50](), [src/xsvf/xsvf.c:1-50]()

- **TAP Management:** All JTAG operations maintain the current TAP state in `cmd_queue_cur_state` [src/jtag/jtag.h:77]() and use state transition functions [src/jtag/core.c:523-596]().

For more details, see [JTAG and Debug Transport Layer](#3).

Sources: [src/jtag/jtag.h:13-57](), [src/jtag/core.c:1-100]()

#### 4. Target Management (target.c, Polymorphic Target Interface)

The target management subsystem provides a generic API for controlling target CPUs through a polymorphic `target_type` interface. It manages target state, breakpoints, watchpoints, and register access.

- **Key Components:**
  - Generic target API [src/target/target.c:486-763]()
  - Target state machine [src/target/target.h:55-62]()
  - Polymorphic `target_type` interface [src/target/target_type.h:26-100]()
  - Target implementations (Cortex-M, Cortex-A, ARM7/9, etc.) [src/target/target.c:73-113]()
  - Breakpoint and watchpoint management [src/target/breakpoints.c:40-350]()
  - Register cache architecture [src/target/register.c:1-50]()
  - Algorithm execution (flash loaders) [src/target/target.c:783-895]()

- **Target Structure:** Each target is represented by a `struct target` [src/target/target.h:119-213]() which includes state information, register cache, breakpoint lists, and a pointer to its `target_type` implementation.

For more details, see [Target Support](#4).

Sources: [src/target/target.h:119-213](), [src/target/target.c:1-150]()

#### 5. Flash Programming (flash/nor/core.c, Driver Interface)

The flash programming subsystem manages flash memory operations across diverse flash types and manufacturers through a driver-based architecture.

- **Key Components:**
  - Flash bank abstraction [src/flash/nor/core.h:1-40]()
  - Flash operation orchestration (`flash_write_unlock_verify`) [src/flash/nor/core.c:500-700]()
  - Driver interface [src/flash/nor/driver.h:1-50]()
  - Flash drivers (STM32, LPC, CFI, etc.) [src/flash/nor/Makefile.am:20-80]()
  - Algorithm-based programming [src/target/target.c:940-1091]()

- **Flash Operations:** Flash programming typically involves: probe (device detection), erase (sector/mass), write (with padding/alignment), and verify operations.

For more details, see [Flash Programming](#5).

Sources: [src/flash/nor/core.h:1-40](), [src/flash/nor/core.c:1-100]()

## Initialization and Startup

When OpenOCD starts, it follows a well-defined initialization sequence coordinated by `openocd_thread()` [src/openocd.c:282-322](). The process transitions from configuration mode to execution mode after the `init` command.

### Startup Sequence

```mermaid
sequenceDiagram
    participant Main as main()<br/>openocd.c
    participant Setup as setup_command_handler()<br/>openocd.c:253
    participant Thread as openocd_thread()<br/>openocd.c:282
    participant Init as handle_init_command()<br/>openocd.c:108
    participant Server as Server Framework<br/>server.c
    
    Main->>Setup: Create command context
    Setup->>Setup: command_init(openocd_startup_tcl)
    Setup->>Setup: Register all subsystem commands
    Note over Setup: Command registrants array<br/>openocd.c:236-251
    
    Main->>Thread: Start main thread
    Thread->>Thread: parse_cmdline_args()
    Thread->>Thread: parse_config_file()
    Note over Thread: CONFIG mode:<br/>Process configuration files
    
    Thread->>Init: Execute "init" command
    
    Init->>Init: command_run_line("target init")
    Init->>Init: adapter_init(CMD_CTX)
    Note over Init: Initialize debug adapter
    
    Init->>Init: command_run_line("transport init")
    Note over Init: Verify TAPs/devices
    
    Init->>Init: command_run_line("dap init")
    Init->>Init: target_examine()
    Note over Init: Examine all targets
    
    Init->>Init: command_run_line("flash init")
    Init->>Init: command_run_line("nand init")
    Init->>Init: command_run_line("pld init")
    Init->>Init: command_run_line("tpiu init")
    
    Note over Init: Switch to EXEC mode
    
    Init->>Server: gdb_target_add_all(all_targets)
    Init->>Init: target_register_event_callback()
    
    Thread->>Server: server_loop(CMD_CTX)
    Note over Server: Main event loop:<br/>Poll targets, service connections
```

Sources: [src/openocd.c:108-182](), [src/openocd.c:253-276](), [src/openocd.c:282-322]()

### Command Mode Transitions

OpenOCD operates in two distinct command modes:

| Mode | Description | Active During |
|------|-------------|---------------|
| `COMMAND_CONFIG` | Configuration commands allowed | Startup, before `init` |
| `COMMAND_EXEC` | Runtime/execution commands allowed | After `init`, during operation |

Commands are registered with a mode specifier [src/helper/command.h:39-44]() that determines when they can be executed. The mode is checked by `command_can_run()` [src/helper/command.c:400-422]() before dispatching commands.

Sources: [src/helper/command.h:39-44](), [src/helper/command.c:400-422](), [src/openocd.c:108-182]()

## Command System Architecture

OpenOCD uses the Jim Tcl interpreter for command processing, providing a powerful scripting environment with integrated command dispatch. The command system serves as the central coordination point for all OpenOCD operations.

### Jim Tcl Integration and Command Dispatch

```mermaid
graph TB
    subgraph "Command Sources"
        CONFIG_FILE[Configuration Files<br/>*.cfg]
        CLI_ARGS[Command-Line Args<br/>-c option]
        TELNET_CMD[Telnet Input]
        TCL_CONN[TCL Server Input]
        GDB_MON[GDB Monitor Commands]
    end
    
    subgraph "Command Processing"
        CMD_RUN[command_run_line()<br/>command.c:497]
        JIM_EVAL[Jim_Eval_Named()<br/>Jim Tcl Interpreter]
        CMD_DISPATCH[jim_command_dispatch()<br/>command.c:39]
        CMD_CAN_RUN[command_can_run()<br/>Mode Check<br/>command.c:400]
    end
    
    subgraph "Command Handlers"
        JTAG_CMDS[JTAG Commands<br/>jtag/tcl.c]
        TARGET_CMDS[Target Commands<br/>target.c]
        FLASH_CMDS[Flash Commands<br/>flash/nor/tcl.c]
        SERVER_CMDS[Server Commands<br/>server.c]
        OTHER_CMDS[Other Subsystem<br/>Commands]
    end
    
    subgraph "Execution Context"
        CMD_CTX[command_context<br/>Current mode<br/>Current target<br/>Output handler]
        ASSOC_DATA[Jim Associated Data<br/>"context"]
    end
    
    CONFIG_FILE --> CMD_RUN
    CLI_ARGS --> CMD_RUN
    TELNET_CMD --> CMD_RUN
    TCL_CONN --> CMD_RUN
    GDB_MON --> CMD_RUN
    
    CMD_RUN --> JIM_EVAL
    JIM_EVAL --> CMD_DISPATCH
    CMD_DISPATCH --> CMD_CAN_RUN
    
    CMD_CAN_RUN --> JTAG_CMDS
    CMD_CAN_RUN --> TARGET_CMDS
    CMD_CAN_RUN --> FLASH_CMDS
    CMD_CAN_RUN --> SERVER_CMDS
    CMD_CAN_RUN --> OTHER_CMDS
    
    CMD_RUN -.uses.-> CMD_CTX
    CMD_DISPATCH -.uses.-> CMD_CTX
    JIM_EVAL -.stores/retrieves.-> ASSOC_DATA
```

Sources: [src/helper/command.c:86-101](), [src/helper/command.c:497-551](), [src/helper/command.c:39-43]()

### Command Registration

Commands are registered by subsystems during initialization using `register_commands()` [src/helper/command.c:214-258](). Each command is described by a `command_registration` structure that specifies:

- Command name and usage
- Handler function pointer
- Execution mode (CONFIG, EXEC, or ANY)
- Help text
- Chained sub-commands

The registration creates a Jim Tcl command via `Jim_CreateCommand()` [src/helper/command.c:200-208]() with `jim_command_dispatch()` [src/helper/command.c:39-43]() as the handler.

### Command Execution Flow

1.  **Input Reception:** Command text arrives from various sources
2.  **Line Processing:** `command_run_line()` [src/helper/command.c:497-551]() sets up context
3.  **Tcl Evaluation:** `Jim_Eval_Named()` parses and evaluates the command
4.  **Dispatch:** `jim_command_dispatch()` [src/helper/command.c:39-43]() routes to appropriate handler
5.  **Mode Check:** `command_can_run()` [src/helper/command.c:400-422]() validates command mode
6.  **Execution:** Command handler executes via `jim_exec_command()` [src/helper/command.c:424-495]()
7.  **Result Return:** Result passed back through the chain to the client

For more details, see [Application Lifecycle and Command System](#2.1) and [Tcl Scripting Interface](#1.2).

Sources: [src/helper/command.c:214-258](), [src/helper/command.c:497-551](), [src/helper/command.c:39-43]()

## Server Interfaces

OpenOCD provides several server interfaces for external tools to connect:

```mermaid
graph TD
    Servers["Server Subsystem"] --> GDB["GDB Server"]
    Servers --> Telnet["Telnet Server"]
    Servers --> TCL["TCL Server"]
    
    GDB --> |"Debug Protocol"| GDBClient["GDB Client"]
    Telnet --> |"Command Line"| TelnetClient["Telnet Client"]
    TCL --> |"TCL Interface"| TCLClient["TCL Client"]
    
    classDef server fill:#f5f5f5,stroke:#333,stroke-width:1px
    class GDB,Telnet,TCL server
```

-   **GDB Server**: Implements the GDB Remote Serial Protocol, allowing GDB to connect for debugging
-   **Telnet Server**: Provides a command-line interface for direct user interaction
-   **TCL Server**: Allows TCL clients to connect and control OpenOCD

For more details, see [Server Framework and Client Interfaces](#2.2).

Sources: [src/server/gdb_server.c:44-60](), [src/server/server.c:38-56](), [src/server/telnet_server.c:23-33]()

## JTAG/Adapter Interface Architecture

The JTAG/Adapter subsystem provides an abstraction layer between the high-level debugging operations and the physical hardware interfaces:

```mermaid
graph TD
    Core["JTAG/SWD Core"] --> |"Interface Abstraction"| Driver["Adapter Driver API"]
    
    Driver --> JTAGInt["JTAG Interface"]
    Driver --> SWDInt["SWD Interface"]
    
    Driver --> |"Hardware Implementations"| Adapters["Hardware Adapters"]
    
    Adapters --> STLink["ST-Link"]
    Adapters --> JLink["J-Link"]
    Adapters --> FTDI["FTDI"]
    Adapters --> CMSIS["CMSIS-DAP"]
    Adapters --> Other["Other Adapters"]
    
    JTAGInt --> StateMachine["TAP State Machine"]
    JTAGInt --> Ops["JTAG Operations"]
    
    SWDInt --> SWDOps["SWD Operations"]
    
    classDef core fill:#f5f5f5,stroke:#333,stroke-width:1px
    class Core,Driver,JTAGInt,SWDInt core
```

The adapter layer supports numerous hardware adapters through a unified API:

| Adapter Type | Examples | Interface Type |
|--------------|----------|----------------|
| USB-based | ST-Link, J-Link, CMSIS-DAP | JTAG, SWD |
| FTDI-based | FTDI FT2232, Olimex ARM-USB-OCD | JTAG |
| Serial | Bus Pirate | JTAG |
| GPIO-based | Raspberry Pi GPIO | JTAG, SWD |

Sources: [src/jtag/jtag.h:13-57](), [src/jtag/interfaces.c:38-174](), [src/jtag/drivers/Makefile.am:20-28](), [configure.ac:129-155]()

For more details, see [JTAG and Debug Transport Layer](#3).

## Target Architecture Support

OpenOCD supports a wide range of target architectures through a modular target subsystem:

```mermaid
graph TD
    TargetAPI["Target API"] --> |"Generic Interface"| CoreTypes["Target Types"]
    
    CoreTypes --> |"ARM Architecture"| ARMCores["ARM Core Support"]
    CoreTypes --> |"MIPS Architecture"| MIPSCores["MIPS Core Support"]
    CoreTypes --> |"RISC-V Architecture"| RISCVCores["RISC-V Core Support"]
    CoreTypes --> |"Other Architectures"| OtherCores["Other Core Support"]
    
    ARMCores --> |"ARMv7-M"| CortexM["Cortex-M"]
    ARMCores --> |"ARMv7-A"| CortexA["Cortex-A"]
    ARMCores --> |"ARMv8"| AArch64["AArch64"]
    ARMCores --> |"Legacy ARM"| ARM7["ARM7/ARM9"]
    
    TargetAPI --> BKPT["Breakpoint Handling"]
    TargetAPI --> MEM["Memory Access"]
    TargetAPI --> REG["Register Access"]
    
    TargetAPI --> RTOS["RTOS Awareness"]
    RTOS --> FreeRTOS["FreeRTOS"]
    RTOS --> Linux["Linux Threads"]
    RTOS --> OtherRTOS["Other RTOS"]
    
    classDef core fill:#f5f5f5,stroke:#333,stroke-width:1px
    class TargetAPI,CoreTypes,ARMCores,RTOS core
```

The target subsystem provides:
- Memory access operations
- Register access operations
- Breakpoint and watchpoint management
- CPU control (run, halt, step, reset)
- RTOS-awareness for thread debugging
- Support for various instruction set architectures

For more details, see [Target Support](#4).

Sources: [src/target/target.h:52-59](), [src/target/target.c:72-112](), [src/target/Makefile.am:39-137]()

## Flash Programming Architecture

OpenOCD includes a comprehensive flash programming subsystem:

```mermaid
graph TD
    FlashSys["Flash Subsystem"] --> FlashBank["Flash Bank API"]
    
    FlashBank --> |"Commands"| FlashCmds["Flash Commands"]
    FlashCmds --> Erase["erase"]
    FlashCmds --> Write["write"]
    FlashCmds --> Verify["verify"]
    
    FlashBank --> |"Implementations"| FlashTypes["Flash Types"]
    FlashTypes --> NORFlash["NOR Flash"]
    FlashTypes --> NANDFlash["NAND Flash"]
    
    NORFlash --> CFI["CFI Flash"]
    NORFlash --> STM32["STM32 Flash"]
    NORFlash --> Other["Other MCU Flash"]
    
    FlashBank --> |"Execution"| FlashExec["Algorithm Execution"]
    FlashExec --> TargetRam["Target RAM"]
    
    classDef core fill:#f5f5f5,stroke:#333,stroke-width:1px
    class FlashSys,FlashBank,FlashTypes core
```

The flash subsystem allows programming of various types of flash memory:
- NOR flash (including CFI, MCU-specific)
- NAND flash
- MCU-specific flash (STM32, LPC, etc.)

Flash operations can be executed via:
- Direct memory-mapped programming
- Target-assisted programming (running algorithms on the target)

For more details, see [Flash Programming](#5).

Sources: [src/target/target.c:782-1088]()

## Example: Command Execution Flow

This example shows how a command flows from GDB through OpenOCD's layers to the target hardware and back.

### Complete Command Flow: GDB "halt" Command

```mermaid
sequenceDiagram
    participant GDB as GDB Client
    participant GDB_SRV as gdb_server.c<br/>GDB Protocol
    participant Server as server.c<br/>Event Loop
    participant Cmd as command.c<br/>Jim Tcl
    participant Target as target.c<br/>Generic API
    participant Impl as Cortex-M<br/>cortex_m.c
    participant DAP as ARM ADI v5<br/>arm_adi_v5.c
    participant JTAG as jtag/core.c<br/>Command Queue
    participant Driver as Adapter Driver<br/>e.g., stlink_usb.c
    participant HW as Target MCU
    
    GDB->>GDB_SRV: vCont packet (stop)
    GDB_SRV->>Server: Connection input ready
    Server->>GDB_SRV: gdb_input() callback
    
    GDB_SRV->>Cmd: command_run_line("halt")
    Cmd->>Cmd: Jim_Eval_Named()
    Cmd->>Target: target_halt(target)
    
    Note over Target: Check target_was_examined()
    Target->>Impl: target->type->halt(target)
    Note over Impl: cortex_m_halt()
    
    Impl->>DAP: mem_ap_write_u32(DHCSR, value)
    Note over DAP: Queue write to Debug Halting<br/>Control and Status Register
    DAP->>DAP: dap_queue_ap_write()
    
    DAP->>JTAG: dap_run()
    JTAG->>JTAG: jtag_execute_queue()
    JTAG->>Driver: adapter->jtag_ops->execute_queue()
    
    Driver->>HW: USB/SWD transactions
    HW-->>Driver: ACK
    Driver-->>JTAG: ERROR_OK
    JTAG-->>DAP: ERROR_OK
    DAP-->>Impl: ERROR_OK
    
    Impl->>Impl: target_call_event_callbacks(TARGET_HALTED)
    Impl-->>Target: ERROR_OK
    Target-->>Cmd: ERROR_OK
    Cmd-->>GDB_SRV: Stop reply packet
```

Sources: [src/server/gdb_server.c:240-345](), [src/helper/command.c:497-551](), [src/target/target.c:516-533](), [src/target/cortex_m.c:500-600](), [src/target/arm_adi_v5.c:600-800](), [src/jtag/core.c:1416-1502]()

### Key Architectural Patterns

**Polymorphic Target Interface:** The generic `target_halt()` [src/target/target.c:516-533]() calls through the `target->type->halt` function pointer, allowing different implementations for different architectures without modifying the generic layer.

**Command Queue Pattern:** JTAG operations are queued (e.g., `mem_ap_write_u32()`) and executed together in batch by `jtag_execute_queue()` [src/jtag/core.c:1416-1502](). This amortizes USB overhead and allows optimization.

**Event Callbacks:** Target state changes trigger event callbacks [src/target/target.c:1831-1867]() that notify interested components (e.g., GDB server, user scripts).

Sources: [src/target/target.c:516-533](), [src/target/target_type.h:26-100](), [src/jtag/core.c:1416-1502](), [src/target/target.c:1831-1867]()

## Conclusion

OpenOCD provides a flexible framework for debugging and programming embedded systems. Its modular architecture allows for support of a wide range of debug adapters and target architectures. The system consists of several key subsystems (command, server, JTAG/adapter, target, and flash) that work together to provide a comprehensive debugging solution.

For more detailed information about specific components, please refer to the corresponding wiki pages:
- For practical guidance on building, installing, and configuring OpenOCD, see [Getting Started and Configuration](#1.1).
- For an explanation of OpenOCD's embedded Jim Tcl interpreter and scripting capabilities, see [Tcl Scripting Interface](#1.2).
- For more on the foundational systems like the command processing and server framework, see [Core Architecture](#2).
- For more on the debug communication stack, see [JTAG and Debug Transport Layer](#3).
- For more on OpenOCD's target abstraction and support for various architectures, see [Target Support](#4).
- For more on OpenOCD's flash programming subsystem, see [Flash Programming](#5).

Sources: [doc/openocd.texi:106-112](), [NEWS:1-35]()

---

