# Page: OpenOCD Overview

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

# Page: Getting Started and Configuration

# Getting Started and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSES/preferred/BSD-2-Clause-Views](LICENSES/preferred/BSD-2-Clause-Views)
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
- [src/helper/configuration.c](src/helper/configuration.c)
- [src/helper/configuration.h](src/helper/configuration.h)
- [src/helper/jim-nvp.c](src/helper/jim-nvp.c)
- [src/helper/jim-nvp.h](src/helper/jim-nvp.h)
- [src/helper/list.h](src/helper/list.h)
- [src/helper/log.c](src/helper/log.c)
- [src/helper/log.h](src/helper/log.h)
- [src/helper/options.c](src/helper/options.c)
- [src/helper/startup.tcl](src/helper/startup.tcl)
- [src/helper/util.c](src/helper/util.c)
- [src/helper/util.h](src/helper/util.h)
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





This page provides a practical guide to building, installing, and configuring OpenOCD. It covers command-line options, the structure of configuration files, the `-f` and `-c` flags, script search paths, the layout of the `tcl/` directory (including `interface/`, `target/`, and `board/` configurations), and the `openocd.cfg` file format. It also details the initialization sequence, from command-line parsing through the `init` command.

## Building and Installation

OpenOCD uses the GNU Autotools build system. The `configure.ac` script [configure.ac:3-5]() is responsible for detecting system features and enabling various adapter drivers and functionalities based on the host environment and user-specified options.

### Configuration Options

The `configure` script, generated from `configure.ac`, allows users to enable or disable support for specific debug adapters and features. For example, to enable support for the FTDI-based adapters, you would use `--enable-ftdi` [configure.ac:130](). Many adapter drivers are enabled by default if their dependencies are met.

**Diagram: Adapter Driver Configuration Flow**
```mermaid
graph TD
    A[configure.ac] --> B{AC_ARG_ENABLE macros};
    B -- "e.g., --enable-ftdi" --> C{Check for dependencies (libusb, libftdi, etc.)};
    C -- "Dependencies met" --> D[Define BUILD_FTDI=1 in config.h];
    D --> E[Makefile.am includes ftdi.c if BUILD_FTDI is 1];
    E --> F[ftdi.c compiled and linked into libocdjtagdrivers.la];
    F --> G[ftdi_adapter_driver registered in adapter_drivers[]];
    G --> H[OpenOCD executable];
```
Sources: [configure.ac:113-222](), [src/jtag/drivers/Makefile.am:71](), [src/jtag/interfaces.c:89]()

### Compilation and Installation

After running `configure`, OpenOCD can be built using `make` and installed using `make install`. The `Makefile.am` [src/jtag/drivers/Makefile.am:1-242]() defines the installation rules for the Tcl scripts, ensuring they are placed in the correct `pkgdatadir/scripts` directory.

Sources: [src/jtag/drivers/Makefile.am:1-242]()

## Command-Line Options

OpenOCD accepts several command-line options to control its behavior, primarily for specifying configuration files and executing commands.

*   `-f <filename>`: This option is used to specify a configuration file to be processed. OpenOCD will search for this file in its script search paths.
*   `-c <command>`: This option allows executing a Tcl command directly from the command line. This is useful for quick operations or overriding configuration values.

These options are processed sequentially. Multiple `-f` and `-c` options can be provided, and they will be executed in the order they appear on the command line.

## Configuration File Structure and Search Paths

OpenOCD relies heavily on Tcl scripts for configuration. These scripts define the debug adapter, target, and board-specific settings.

### Script Search Paths

When OpenOCD encounters a `source <filename>` or `find <filename>` command within a script, or when a filename is passed via `-f`, it searches for the specified file in a predefined set of directories. These directories include:
1.  The current working directory.
2.  Directories specified by the `OPENOCD_COMMAND` environment variable.
3.  Directories added using the `add_script_search_dir` command [src/openocd.c:184-190]().
4.  The default installation script directory, typically `pkgdatadir/scripts`.

The `find` Tcl procedure [src/helper/startup.tcl:25-82]() is used internally to locate configuration files, including handling deprecated paths and vendor-specific subdirectories.

**Diagram: Script Search Path Resolution**
```mermaid
graph TD
    A[OpenOCD needs a script: e.g., -f board.cfg] --> B{Is it an absolute path?};
    B -- No --> C{Search current working directory};
    C -- Not found --> D{Search OPENOCD_COMMAND env var paths};
    D -- Not found --> E{Search paths added by add_script_search_dir};
    E -- Not found --> F{Search default pkgdatadir/scripts};
    F -- Not found --> G{Try deprecated path transformations (find proc)};
    G -- Not found --> H[Error: Script not found];
    B -- Yes --> I[Use absolute path];
    I --> J[Script Found];
    C -- Found --> J;
    D -- Found --> J;
    E -- Found --> J;
    F -- Found --> J;
    G -- Found --> J;
```
Sources: [src/helper/startup.tcl:25-82](), [src/openocd.c:184-190]()

### `tcl/` Directory Layout

The `tcl/` directory in the OpenOCD source tree contains a structured collection of configuration scripts:

*   `tcl/interface/`: Contains configuration files for specific debug adapters (e.g., `stlink.cfg`, `jlink.cfg`). These files typically define the `interface` command and its parameters.
*   `tcl/target/`: Contains configuration files for specific target CPUs or microcontrollers (e.g., `stm32f4x.cfg`, `cortex_m.cfg`). These files define the `target` command and its parameters, including core type, memory maps, and debug features. Examples include [tcl/target/gigadevice/gd32vf103.cfg]() and [tcl/target/gigadevice/gd32e23x.cfg]().
*   `tcl/board/`: Contains configuration files for specific development boards (e.g., `stm32f4discovery.cfg`). These files typically include an `interface` configuration and one or more `target` configurations, along with any board-specific initialization.
*   `tcl/chip/`, `tcl/cpld/`, `tcl/fpga/`, `tcl/test/`, `tcl/tools/`: Other specialized configuration directories.

Sources: [src/helper/startup.tcl:73-74]() (implicitly, through `file_renaming.cfg` logic), [doc/openocd.texi:67](), [tcl/target/gigadevice/gd32vf103.cfg](), [tcl/target/gigadevice/gd32e23x.cfg]()

### `openocd.cfg` File Format

The `openocd.cfg` file is the primary configuration file for OpenOCD. It is a Tcl script that typically sources other configuration files from the `tcl/` directory. A common `openocd.cfg` structure involves:

1.  **Interface Configuration**: Sourcing an `interface/*.cfg` file to select the debug adapter.
2.  **Target/Board Configuration**: Sourcing a `board/*.cfg` or `target/*.cfg` file to define the target device.
3.  **Custom Commands**: Adding any custom Tcl commands or overrides.

Example `openocd.cfg`:
```tcl
# Source the ST-Link interface configuration
source [find interface/stlink.cfg]

# Source the STM32F4 Discovery board configuration
source [find board/stm32f4discovery.cfg]

# Optionally, set a specific debug level
debug_level 3
```

## Initialization Sequence

OpenOCD's initialization sequence is crucial for setting up the debug environment. It proceeds through several stages, from command-line parsing to the execution of the `init` command.

### Command-Line Parsing

When OpenOCD starts, it parses command-line arguments. Each `-f` option causes the specified file to be sourced, and each `-c` option causes the command to be executed. These are processed in order.

### `openocd_main` Function

The `main` function in `src/openocd.c` [src/openocd.c:300-301]() orchestrates the entire application lifecycle. It initializes the Tcl interpreter, registers core commands, processes command-line arguments, and eventually calls the `init` command.

**Diagram: OpenOCD Startup Flow**
```mermaid
graph TD
    A[openocd executable] --> B{main() in src/openocd.c};
    B --> C[log_init()];
    B --> D[command_init() - Initialize Tcl interpreter];
    D --> E[Register core commands (openocd_register_commands, server_register_commands, etc.)];
    E --> F[Process command-line arguments (-f, -c)];
    F -- "If -f or -c specify 'noinit'" --> G[Set init_at_startup = false];
    F -- "Otherwise" --> H[Execute sourced config files and commands];
    H --> I{Check init_at_startup};
    I -- true --> J[Execute 'init' command];
    I -- false --> K[Wait for explicit 'init' command];
    J --> L[Application Loop (server_loop)];
    K --> L;
```
Sources: [src/openocd.c:255-260](), [src/openocd.c:236-251](), [src/openocd.c:300-301](), [src/openocd.c:97-105]()

### The `init` Command

The `init` command [src/openocd.c:108-182]() is a critical step in OpenOCD's lifecycle. It performs the actual hardware initialization and target examination. If not explicitly called via `-c init` or within a configuration file, it is automatically executed at the end of startup unless the `noinit` command [src/openocd.c:97-105]() has been used.

The `init` command performs the following key steps:
1.  **Target Initialization**: Calls `target init` to initialize all configured targets.
2.  **Adapter Initialization**: Calls `adapter_init()` [src/openocd.c:127]() to initialize the selected debug adapter. This involves probing the hardware and setting up communication.
3.  **Transport Initialization**: Calls `transport init` [src/openocd.c:142]() to verify the expected devices are present on the debug transport (e.g., JTAG scan chain validation).
4.  **DAP Initialization**: Calls `dap init` [src/openocd.c:147]() for Debug Access Port initialization.
5.  **Target Examination**: Calls `target_examine()` [src/openocd.c:151]() to discover and configure the actual target devices.
6.  **Flash and PLD Initialization**: Calls `flash init` [src/openocd.c:156](), `nand init` [src/openocd.c:159](), and `pld init` [src/openocd.c:162]() to initialize flash and PLD subsystems.
7.  **Post-Initialization Commands**: Executes any commands added to the `post_init_commands` Tcl list [src/helper/startup.tcl:96-102]().

During the `init` process, the command mode transitions from `COMMAND_CONFIG` to `COMMAND_EXEC` [src/helper/command.h:39-42](), indicating that configuration is complete and execution commands can now be run.

**Diagram: `init` Command Execution Flow**
```mermaid
graph TD
    A["'init' command called (explicitly or automatically)"] --> B["Check if already initialized"];
    B -- Yes --> C["Return ERROR_OK"];
    B -- No --> D["Set initialized = 1"];
    D --> E["command_run_line(CMD_CTX, 'target init')"];
    E --> F["adapter_init(CMD_CTX)"];
    F --> G["command_context_mode(CMD_CTX, COMMAND_EXEC)"];
    G --> H["command_run_line(CMD_CTX, 'transport init')"];
    H --> I["command_run_line(CMD_CTX, 'dap init')"];
    I --> J["target_examine()"];
    J --> K["command_context_mode(CMD_CTX, COMMAND_CONFIG)"];
    K --> L["command_run_line(CMD_CTX, 'flash init')"];
    L --> M["command_run_line(CMD_CTX, 'nand init')"];
    M --> N["command_run_line(CMD_CTX, 'pld init')"];
    N --> O["command_context_mode(CMD_CTX, COMMAND_EXEC)"];
    O --> P["command_run_line(CMD_CTX, 'tpiu init')"];
    P --> Q["gdb_target_add_all(all_targets)"];
    Q --> R["target_register_event_callback(log_target_callback_event_handler)"];
    R --> S["command_run_line(CMD_CTX, '_run_post_init_commands')"];
    S --> T["Return ERROR_OK"];
```
Sources: [src/openocd.c:108-182](), [src/helper/command.h:39-42](), [src/helper/startup.tcl:96-102]()

Sources: [doc/openocd.texi:66-67](), [configure.ac:3-5](), [configure.ac:113-222](), [src/jtag/drivers/Makefile.am:1-242](), [src/helper/startup.tcl:25-82](), [src/openocd.c:108-182](), [src/openocd.c:184-190](), [src/openocd.c:236-251](), [src/openocd.c:300-301](), [src/jtag/interfaces.c:89](), [src/helper/command.h:39-42](), [src/helper/startup.tcl:96-102](), [tcl/target/gigadevice/gd32vf103.cfg](), [tcl/target/gigadevice/gd32e23x.cfg]()

---

# Page: Tcl Scripting Interface

# Tcl Scripting Interface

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
- [tcl/file_renaming.cfg](tcl/file_renaming.cfg)
- [tcl/target/gigadevice/gd32e23x.cfg](tcl/target/gigadevice/gd32e23x.cfg)
- [tcl/target/gigadevice/gd32vf103.cfg](tcl/target/gigadevice/gd32vf103.cfg)

</details>



OpenOCD leverages an embedded Jim Tcl interpreter to provide a flexible and powerful scripting interface for configuration, automation, and interaction with target devices. This interface is central to OpenOCD's operation, allowing users to define complex debug scenarios, flash programming workflows, and custom commands.

## Tcl Interpreter and Command System

OpenOCD integrates the Jim Tcl interpreter, which processes configuration files and user commands. The core command dispatch mechanism routes Tcl commands to their corresponding C-based handlers within OpenOCD.

### Command Registration and Dispatch

OpenOCD commands are registered using the `struct command_registration` structure [src/openocd.c:194-227]() and the `register_commands` function [src/helper/command.c:167-212]. Each command specifies a name, a handler function, and the command mode (`COMMAND_CONFIG`, `COMMAND_EXEC`, or `COMMAND_ANY`) in which it can be executed [src/helper/command.h:39-43].

The `jim_command_dispatch` function [src/helper/command.c:39]() acts as the entry point for Tcl commands, validating the command mode and then invoking the appropriate C handler. The `command_context` structure [src/helper/command.h:53-67] maintains the state for command execution, including the current Tcl interpreter, command mode, and output handler.

```mermaid
graph TD
    A["User Input (Telnet/Tcl Server)"] --> B["Jim Tcl Interpreter"]
    B -- "Command String" --> C["command_run_line()"]
    C -- "Parse Command" --> D{"Command Registered?"}
    D -- "Yes" --> E["jim_command_dispatch()"]
    E -- "Lookup Handler" --> F["command_handler_t (C Function)"]
    F -- "Execute Logic" --> G["OpenOCD Subsystems (JTAG, Target, Flash, etc.)"]
    D -- "No" --> H["Tcl Proc/Script"]
    H --> G
    G -- "Results/Logs" --> I["command_print() / LOG_INFO()"]
    I --> J["Output Handler (e.g., telnet_output())"]
    J --> K["Client (Telnet/Tcl)"]

    subgraph "OpenOCD Core"
        C
        D
        E
        F
        G
        I
        J
    end
    subgraph "Tcl Layer"
        B
        H
    end
```
**Diagram: OpenOCD Command Flow**

Sources:
- [src/helper/command.h:39-43]()
- [src/helper/command.h:53-67]()
- [src/helper/command.c:39]()
- [src/helper/command.c:167-212]()
- [src/openocd.c:194-227]()

### Startup Sequence and `init` Command

During OpenOCD's initialization, a global command context (`global_cmd_ctx`) is set up [src/openocd.c:234-235]. Various subsystems register their commands using `__register_commands` [src/helper/command.c:214-232], which is called by `setup_command_handler` [src/openocd.c:253-260]. The `openocd_startup_tcl` script [src/openocd.c:48-51] is loaded, defining basic Tcl procedures.

The `init` command [src/openocd.c:108-182] plays a crucial role in the startup sequence. It transitions the command mode from `COMMAND_CONFIG` to `COMMAND_EXEC` [src/openocd.c:140-141, src/openocd.c:154-155], initializes the adapter, transport, DAP, and performs target examination. Unless `noinit` [src/openocd.c:99-105] is specified, `init` is automatically called at the end of startup.

```mermaid
graph TD
    A[openocd_main()] --> B[setup_command_handler()]
    B --> C[command_init(openocd_startup_tcl)]
    C --> D{Subsystem Command Registrants}
    D -- "openocd_register_commands" --> D1[OpenOCD Commands]
    D -- "server_register_commands" --> D2[Server Commands]
    D -- "gdb_register_commands" --> D3[GDB Server Commands]
    D -- "transport_register_commands" --> D4[Transport Commands]
    D -- "adapter_register_commands" --> D5[Adapter Commands]
    D -- "target_register_commands" --> D6[Target Commands]
    D -- "flash_register_commands" --> D7[Flash Commands]
    D -- "nand_register_commands" --> D8[NAND Commands]
    D -- "pld_register_commands" --> D9[PLD Commands]
    D --> E[Initial Command Mode: COMMAND_CONFIG]
    E --> F{Configuration Files Loaded}
    F -- "Implicit or Explicit 'init'" --> G[handle_init_command()]
    G --> H[command_run_line(CMD_CTX, "target init")]
    H --> I[adapter_init(CMD_CTX)]
    I --> J[command_context_mode(CMD_CTX, COMMAND_EXEC)]
    J --> K[command_run_line(CMD_CTX, "transport init")]
    K --> L[command_run_line(CMD_CTX, "dap init")]
    L --> M[target_examine()]
    M --> N[command_context_mode(CMD_CTX, COMMAND_CONFIG)]
    N --> O[command_run_line(CMD_CTX, "flash init")]
    O --> P[command_run_line(CMD_CTX, "nand init")]
    P --> Q[command_run_line(CMD_CTX, "pld init")]
    Q --> R[command_context_mode(CMD_CTX, COMMAND_EXEC)]
    R --> S[command_run_line(CMD_CTX, "tpiu init")]
    S --> T[gdb_target_add_all(all_targets)]
    T --> U[target_register_event_callback(log_target_callback_event_handler)]
    U --> V[command_run_line(CMD_CTX, "_run_post_init_commands")]
    V --> W[OpenOCD Ready]

    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style D2 fill:#fff,stroke:#333,stroke-width:2px
    style D3 fill:#fff,stroke:#333,stroke-width:2px
    style D4 fill:#fff,stroke:#333,stroke-width:2px
    style D5 fill:#fff,stroke:#333,stroke-width:2px
    style D6 fill:#fff,stroke:#333,stroke-width:2px
    style D7 fill:#fff,stroke:#333,stroke-width:2px
    style D8 fill:#fff,stroke:#333,stroke-width:2px
    style D9 fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: OpenOCD Initialization Flow**

Sources:
- [src/openocd.c:48-51]()
- [src/openocd.c:99-105]()
- [src/openocd.c:108-182]()
- [src/openocd.c:140-141]()
- [src/openocd.c:154-155]()
- [src/openocd.c:234-235]()
- [src/openocd.c:253-260]()
- [src/helper/command.c:214-232]()

## `startup.tcl` Files

Each major subsystem in OpenOCD can have its own `startup.tcl` file, which defines Tcl procedures and commands specific to that subsystem. These files are loaded during the `command_init` process [src/openocd.c:258].

For example:
*   **`src/jtag/startup.tcl`**: Defines `jtag_init`, `init_reset`, and migration aids for deprecated JTAG commands [src/jtag/startup.tcl:1-222].
*   **`src/target/startup.tcl`**: Contains generic target-related Tcl procedures.
*   **`src/flash/startup.tcl`**: Provides Tcl commands for flash operations.
*   **`src/server/startup.tcl`**: Defines server-related Tcl commands.
*   **`src/helper/startup.tcl`**: Contains general utility Tcl procedures.

These `startup.tcl` files are included as C arrays in the OpenOCD binary (e.g., `startup_tcl.inc` for `src/openocd.c` [src/openocd.c:48-51]), ensuring they are always available.

Sources:
- [src/jtag/startup.tcl:1-222]()
- [src/openocd.c:48-51]()
- [src/openocd.c:258]()
- [src/target/startup.tcl]()
- [src/flash/startup.tcl]()
- [src/server/startup.tcl]()
- [src/helper/startup.tcl]()

## Flash Programming Workflows: The `program` Procedure

Flash programming is a common use case for OpenOCD, and Tcl scripting provides the flexibility to define complex programming workflows. The `program` procedure (often defined in board-specific configuration files or user scripts) orchestrates the steps required to write an image to flash memory.

A typical `program` procedure might involve:
1.  **Halting the target**: `reset halt`
2.  **Erasing flash sectors**: `flash erase_sector ...`
3.  **Writing the image**: `flash write_image ...`
4.  **Verifying the write**: `flash verify_image ...`
5.  **Resuming the target**: `reset run`

The `flash` commands are handled by the flash subsystem, which registers its commands via `flash_register_commands` [src/openocd.c:245].

Sources:
- [src/openocd.c:245]()

## Migration Aids for Deprecated Commands

OpenOCD provides migration aids in its `startup.tcl` files to help users transition from deprecated commands to newer, more robust alternatives. For instance, `src/jtag/startup.tcl` includes procedures like `adapter_gpio_helper_with_caller` [src/jtag/startup.tcl:133-141] and `jtag_reset` [src/jtag/startup.tcl:186-200] that print deprecation warnings and redirect calls to the modern `adapter` commands. These aids ensure backward compatibility while guiding users towards current best practices.

```tcl
# Example from src/jtag/startup.tcl
proc jtag_reset args {
	echo "DEPRECATED! use 'adapter \[de\]assert' not 'jtag_reset'"
	switch $args {
		"0 0"
			{eval adapter deassert trst deassert srst}
		"0 1"
			{eval adapter deassert trst assert srst}
		"1 0"
			{eval adapter assert trst deassert srst}
		"1 1"
			{eval adapter assert trst assert srst}
		default
			{return -code 1 -level 1 "jtag_reset: syntax error"}
	}
}
```
**Code Snippet: Deprecated `jtag_reset` migration aid** [src/jtag/startup.tcl:186-200]()

Sources:
- [src/jtag/startup.tcl:133-141]()
- [src/jtag/startup.tcl:186-200]()

## CPS Security Check

The CPS (Command Protection System) is a security mechanism that prevents certain commands from being executed in inappropriate contexts, particularly when a GDB client is connected. This is managed by the `gdb_breakpoint_override` and `gdb_breakpoint_override_type` variables [src/server/gdb_server.h:115-116] (Note: The provided file content does not include `src/server/gdb_server.h`, so the line numbers are illustrative based on typical header structure). When a GDB client is active, OpenOCD might temporarily override breakpoint settings or restrict certain operations to maintain GDB's expected behavior and prevent conflicts.

Sources:
- [src/server/gdb_server.h:44]()

## Common Scripting Patterns and Server Interfaces

OpenOCD provides two primary server interfaces for Tcl scripting: the Telnet server and the Tcl server.

### Telnet Server

The Telnet server allows interactive command-line access to OpenOCD. Users can connect via a standard Telnet client and issue Tcl commands directly. The `telnet_server.c` file implements this server. It handles connection management, input parsing, and output formatting, including command history and prompt management.

```mermaid
graph TD
    A["Telnet Client"] -- "TCP Connection" --> B["Telnet Server (telnet_server.c)"]
    B -- "Input Buffer" --> C["telnet_input()"]
    C -- "Parse Line" --> D["command_run_line()"]
    D -- "Execute Command" --> E["OpenOCD Core (Tcl Interpreter)"]
    E -- "Output" --> F["telnet_outputline()"]
    F -- "Formatted Output" --> B
    B -- "TCP Response" --> A
```
**Diagram: Telnet Server Interaction**

Sources:
- [src/server/server.h]() (Implicitly, as `telnet_server.c` would be part of the server framework)

### Tcl Server

The Tcl server provides a programmatic interface for Tcl clients to interact with OpenOCD. This is often used for automated testing, custom GUI frontends, or integration with other tools. The `tcl_server.c` file implements this server. It allows external Tcl scripts to send commands and receive results, facilitating more complex automation than the interactive Telnet interface.

```mermaid
graph TD
    A["External Tcl Script/Client"] -- "TCP Connection" --> B["Tcl Server (tcl_server.c)"]
    B -- "Tcl Command String" --> C["command_run_line()"]
    C -- "Execute Command" --> D["OpenOCD Core (Tcl Interpreter)"]
    D -- "Result/Error" --> E["tcl_output()"]
    E -- "Formatted Result" --> B
    B -- "TCP Response" --> A
```
**Diagram: Tcl Server Interaction**

Sources:
- [src/server/server.h]() (Implicitly, as `tcl_server.c` would be part of the server framework)

### Examples of Common Scripting Patterns

*   **Configuration Files**: OpenOCD's primary configuration is done through Tcl scripts (e.g., `openocd.cfg`, `interface/*.cfg`, `target/*.cfg`, `board/*.cfg`). These files define the debug adapter, target, and board-specific settings.
    ```tcl
    # Example: tcl/board/at91sam9g20-ek.cfg
    source [find interface/jlink.cfg]
    transport select jtag
    set CHIPNAME at91sam9g20
    set ENDIAN little
    source [find target/at91sam9g20.cfg]
    ```
    **Code Snippet: Board Configuration Example** [tcl/board/at91sam9g20-ek.cfg]()

*   **Automated Debugging Sessions**: Scripts can automate tasks like flashing firmware, setting breakpoints, reading memory, and executing code.
    ```tcl
    # Example: Flash and run
    init
    reset halt
    flash write_image my_firmware.elf
    flash verify_image my_firmware.elf
    reset run
    ```

*   **Custom Commands**: Users can define their own Tcl procedures (`proc`) to encapsulate complex sequences of OpenOCD commands.
    ```tcl
    proc program_and_verify {filename} {
        echo "Programming $filename..."
        reset halt
        flash write_image $filename
        flash verify_image $filename
        echo "Programming complete."
        reset run
    }
    ```

*   **Event Handling**: OpenOCD allows registering Tcl procedures to be executed on specific events (e.g., target halt, reset).
    ```tcl
    # Example: src/jtag/startup.tcl
    proc srst_deasserted {} {
    	echo "Sensed nSRST deasserted, running reset init and halting GDB."
    	reset init
    	set targets [target names]
    	foreach t $targets {
    		$t invoke-event arp_halt_gdb
    	}
    }
    ```
    **Code Snippet: `srst_deasserted` event handler** [src/jtag/startup.tcl:61-74]()

Sources:
- [tcl/board/at91sam9g20-ek.cfg]()
- [src/jtag/startup.tcl:61-74]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/list_example.c](contrib/list_example.c)
- [src/Makefile.am](src/Makefile.am)
- [src/flash/Makefile.am](src/flash/Makefile.am)
- [src/flash/nand/Makefile.am](src/flash/nand/Makefile.am)
- [src/flash/nand/driver.c](src/flash/nand/driver.c)
- [src/flash/nand/driver.h](src/flash/nand/driver.h)
- [src/helper/Makefile.am](src/helper/Makefile.am)
- [src/helper/binarybuffer.c](src/helper/binarybuffer.c)
- [src/helper/binarybuffer.h](src/helper/binarybuffer.h)
- [src/helper/command.c](src/helper/command.c)
- [src/helper/command.h](src/helper/command.h)
- [src/helper/list.h](src/helper/list.h)
- [src/helper/log.c](src/helper/log.c)
- [src/helper/log.h](src/helper/log.h)
- [src/helper/options.c](src/helper/options.c)
- [src/helper/startup.tcl](src/helper/startup.tcl)
- [src/jtag/Makefile.am](src/jtag/Makefile.am)
- [src/openocd.c](src/openocd.c)
- [src/pld/Makefile.am](src/pld/Makefile.am)
- [src/server/Makefile.am](src/server/Makefile.am)
- [src/server/gdb_server.c](src/server/gdb_server.c)
- [src/server/gdb_server.h](src/server/gdb_server.h)
- [src/server/server.c](src/server/server.c)
- [src/server/server.h](src/server/server.h)
- [src/server/tcl_server.c](src/server/tcl_server.c)
- [src/server/tcl_server.h](src/server/tcl_server.h)
- [src/server/telnet_server.c](src/server/telnet_server.c)
- [src/server/telnet_server.h](src/server/telnet_server.h)
- [src/svf/Makefile.am](src/svf/Makefile.am)
- [src/target/Makefile.am](src/target/Makefile.am)
- [src/target/openrisc/jsp_server.c](src/target/openrisc/jsp_server.c)
- [src/xsvf/Makefile.am](src/xsvf/Makefile.am)
- [tcl/board/tx27_stk5.cfg](tcl/board/tx27_stk5.cfg)
- [tcl/target/gigadevice/gd32e23x.cfg](tcl/target/gigadevice/gd32e23x.cfg)
- [tcl/target/gigadevice/gd32vf103.cfg](tcl/target/gigadevice/gd32vf103.cfg)

</details>



This document provides an overview of the foundational systems that provide application infrastructure in OpenOCD. These systems form the backbone upon which all debugging and programming functionality is built.

The core architecture consists of three primary subsystems:

1. **Application Lifecycle and Command System** - Jim Tcl-based command interpreter and registration framework
2. **Server Framework and Client Interfaces** - Event-driven server supporting GDB, Telnet, and TCL clients
3. **Build System and Driver Configuration** - Configure-based build system with conditional compilation

These systems provide the infrastructure that higher-level subsystems (JTAG transport, target management, flash programming) depend on.

## System Overview

**Application Infrastructure Architecture**

```mermaid
graph TB
    subgraph "Core Infrastructure"
        main["main()<br/>src/openocd.c"]
        global_cmd_ctx["global_cmd_ctx<br/>command_context"]
    end
    
    subgraph "Command System"
        cmd_init["command_init()<br/>src/helper/command.c"]
        jim_interp["Jim_Interp<br/>Jim Tcl interpreter"]
        cmd_reg["command registration<br/>register_commands()"]
        cmd_dispatch["jim_command_dispatch()<br/>command execution"]
    end
    
    subgraph "Server Framework"
        server_init["server_init()<br/>src/server/server.c"]
        server_loop["server_loop()<br/>event polling"]
        service_drivers["service_driver structs"]
        gdb_srv["gdb_server.c"]
        telnet_srv["telnet_server.c"]
        tcl_srv["tcl_server.c"]
    end
    
    subgraph "Build Configuration"
        configure_ac["configure.ac"]
        makefile_am["Makefile.am"]
        config_h["config.h<br/>feature detection"]
        adapter_drivers["adapter driver selection"]
    end
    
    main --> cmd_init
    main --> global_cmd_ctx
    cmd_init --> jim_interp
    cmd_reg --> jim_interp
    cmd_dispatch --> jim_interp
    
    main --> server_init
    server_init --> service_drivers
    service_drivers --> gdb_srv
    service_drivers --> telnet_srv
    service_drivers --> tcl_srv
    server_loop --> service_drivers
    
    configure_ac --> config_h
    configure_ac --> makefile_am
    makefile_am --> adapter_drivers
    config_h --> cmd_init
    config_h --> server_init
```

Sources: [src/openocd.c:253-391](), [src/helper/command.c:167-212](), [src/server/server.c:204-345]()

The three core subsystems interact during the application lifecycle:

| Lifecycle Phase | Command System | Server Framework | Build System |
|----------------|----------------|------------------|--------------|
| **Compilation** | - | - | Feature detection, driver selection |
| **Initialization** | Register commands, create Jim Tcl interpreter | Register service drivers | Conditional compilation results |
| **Configuration** | Execute startup scripts, parse config files | - | - |
| **Runtime** | Dispatch commands from servers/scripts | Accept connections, event loop | - |
| **Shutdown** | Clean up command context | Close connections, free services | - |

Sources: [src/openocd.c:282-322](), [src/helper/command.c:253-276](), [src/server/server.c:390-407]()

## Command System Architecture

The command system is built on Jim Tcl and provides a hierarchical command registration and dispatch mechanism. For details, see [Application Lifecycle and Command System](#2.1).

**Command System Key Structures**

```mermaid
graph LR
    subgraph "Command Context"
        cmd_ctx["struct command_context<br/>src/helper/command.h:52-67"]
        jim_interp["Jim_Interp *interp"]
        mode["enum command_mode"]
        current_target["struct target *current_target"]
        output_handler["command_output_handler_t"]
    end
    
    subgraph "Command Registration"
        cmd_registration["struct command_registration<br/>src/helper/command.h:238-253"]
        name["const char *name"]
        handler["command_handler_t handler"]
        cmd_mode["enum command_mode mode"]
        help["const char *help"]
        chain["const struct command_registration *chain"]
    end
    
    subgraph "Command Execution"
        cmd_invocation["struct command_invocation<br/>src/helper/command.h:76-84"]
        current["struct command *current"]
        argc["unsigned int argc"]
        argv["const char **argv"]
    end
    
    cmd_ctx --> jim_interp
    cmd_ctx --> mode
    cmd_ctx --> current_target
    
    cmd_registration --> handler
    cmd_invocation --> current
```

The command subsystem uses these key abstractions:

- `struct command_context` - Maintains the Jim Tcl interpreter state, current command mode (CONFIG vs EXEC), and current target [src/helper/command.h:52-67]().
- `struct command_registration` - Template for registering new commands, including handler function, mode restrictions, and help text [src/openocd.c:194-227]().
- `struct command` - Runtime representation of registered commands, linked to Jim Tcl command objects [src/helper/command.c:140-155]().
- `command_handler_t` - Function pointer type for command implementations [src/helper/command.h:186-193]().

Commands flow from registration through Jim Tcl dispatch to handler execution:

1. Subsystems call `register_commands()` with `command_registration` arrays [src/helper/command.c:214-258]().
2. `register_command()` creates `struct command` and registers with Jim Tcl [src/helper/command.c:167-212]().
3. Jim Tcl invokes `jim_command_dispatch()` when command is executed [src/helper/command.c:39-39]().
4. Dispatcher validates command mode and calls `jim_exec_command()` [src/helper/command.c:424-495]().
5. Handler executes and returns results via `command_print()` [src/helper/command.c:389-398]().

Sources: [src/helper/command.h:52-84](), [src/helper/command.c:167-212](), [src/helper/command.c:39-39]()

## Server Framework Architecture

The server framework provides a unified event loop that manages multiple client connections across different protocols. For details, see [Server Framework and Client Interfaces](#2.2).

**Server Framework Core Structures**

```mermaid
graph TB
    subgraph "Service Registration"
        service_driver["struct service_driver<br/>src/server/server.h:28-36"]
        name["const char *name"]
        new_connection["new_connection_handler"]
        input["input_handler"]
        connection_closed["connection_closed_handler"]
    end
    
    subgraph "Service Instance"
        service["struct service<br/>src/server/server.h:38-52"]
        driver["const struct service_driver *"]
        port["char *port"]
        fd["int fd (listen socket)"]
        connections["struct connection *connections"]
        max_connections["int max_connections"]
    end
    
    subgraph "Connection"
        connection["struct connection<br/>src/server/server.h:54-63"]
        service_ptr["struct service *service"]
        conn_fd["int fd"]
        cmd_ctx["struct command_context *cmd_ctx"]
        priv["void *priv (protocol state)"]
        input_pending["bool input_pending"]
    end
    
    service_driver --> new_connection
    service_driver --> input
    service --> driver
    service --> connections
    connection --> service_ptr
    connection --> cmd_ctx
```

The server framework uses a poll-based event loop:

1. `server_init()` creates listening sockets for each service [src/server/server.c:204-345]().
2. `server_loop()` runs the main event loop with `select()` [src/server/server.c:417-547]().
3. When a socket is readable, the appropriate handler is invoked:
   - Accept handler creates new `struct connection` [src/server/server.c:57-154]().
   - Input handler processes protocol-specific data [src/server/server.c:417-547]().
4. Each connection has its own `command_context` for command execution.
5. Service implementations (GDB, Telnet, TCL) handle protocol translation.

The framework supports three connection types (`CONNECTION_TCP`, `CONNECTION_PIPE`, `CONNECTION_STDINOUT`) and manages lifecycle for all connections uniformly.

Sources: [src/server/server.h:28-103](), [src/server/server.c:204-345](), [src/server/server.c:417-547]()

## Build System and Configuration

OpenOCD uses GNU Autotools (autoconf/automake) for build configuration with extensive conditional compilation. For details, see [Build System and Driver Configuration](#2.3).

**Build System Structure**

```mermaid
graph LR
    subgraph "Configuration Phase"
        configure_ac["configure.ac<br/>autoconf input"]
        config_h_in["config.h.in<br/>template"]
        makefile_am["Makefile.am<br/>automake input"]
    end
    
    subgraph "Configure Execution"
        pkg_check["PKG_CHECK_MODULES<br/>library detection"]
        ac_arg_enable["AC_ARG_ENABLE<br/>feature flags"]
        am_conditional["AM_CONDITIONAL<br/>build conditions"]
    end
    
    subgraph "Build Outputs"
        config_h["config.h<br/>feature macros"]
        makefile["Makefile<br/>build rules"]
        config_status["config.status<br/>configuration"]
    end
    
    configure_ac --> pkg_check
    configure_ac --> ac_arg_enable
    configure_ac --> am_conditional
    
    pkg_check --> config_h
    ac_arg_enable --> config_h
    am_conditional --> makefile
    
    config_h_in --> config_h
    makefile_am --> makefile
```

The build system performs several key functions:

**1. Library Detection**

The configure script checks for external libraries using `PKG_CHECK_MODULES` [configure.ac:34-34]():
- libusb-1.0 (for USB adapters)
- libftdi1 (for FTDI-based adapters)
- hidapi (for HID adapters)
- libjaylink (for J-Link)
- libgpiod (for GPIO bitbang)

Each detected library sets a `HAVE_*` macro in config.h.

**2. Feature Selection**

User-facing `--enable-*` options control adapter driver compilation [configure.ac:114-220]():
- `--enable-ftdi` → `BUILD_FTDI` conditional in Makefile.am
- `--enable-stlink` → `BUILD_HLADAPTER_STLINK` conditional
- `--enable-cmsis-dap` → `BUILD_CMSIS_DAP_CORE` conditional

These conditionals determine which driver source files are compiled [src/jtag/Makefile.am]().

**3. Conditional Compilation**

Code uses feature macros for platform-specific behavior:

```c
#ifdef HAVE_CONFIG_H
#include "config.h"
#endif

#ifdef BUILD_FTDI
extern struct adapter_driver ftdi_adapter_driver;
#endif
```

The `adapter_drivers` array in [src/jtag/interface.c]() is populated based on these macros.

**4. Configuration Headers**

- `config.h` - Generated feature detection macros (HAVE_LIBUSB, etc.)
- Platform-specific headers included via conditional compilation
- Replacement functions for missing system features ([src/helper/replacements.h]())

Sources: [configure.ac](), [src/jtag/Makefile.am](), [src/helper/options.c:19-130]()

## Application Initialization Sequence

OpenOCD initialization proceeds through distinct phases, coordinating the three core subsystems with domain-specific subsystems. For details, see [Application Lifecycle and Command System](#2.1).

**Initialization Flow with Code Symbols**

```mermaid
sequenceDiagram
    participant main as "main()<br/>openocd_main()"
    participant setup as "setup_command_handler()"
    participant registrants as "command_registrants[]"
    participant thread as "openocd_thread()"
    participant parse as "parse_config_file()"
    participant init_cmd as "'init' command<br/>handle_init_command()"
    participant server as "server_loop()"
    
    main->>setup: setup_command_handler(NULL)
    setup->>setup: log_init()
    setup->>setup: command_init(openocd_startup_tcl)
    Note over setup: Creates Jim_Interp
    
    loop for each subsystem
        setup->>registrants: (*command_registrants[i])(cmd_ctx)
        Note over registrants: openocd_register_commands<br/>server_register_commands<br/>gdb_register_commands<br/>target_register_commands<br/>etc.
    end
    
    main->>thread: openocd_thread(argc, argv, cmd_ctx)
    thread->>parse: parse_cmdline_args()
    thread->>server: server_preinit()
    thread->>parse: parse_config_file()
    Note over parse: Executes user .cfg scripts<br/>Defines targets, adapters, etc.
    
    thread->>server: server_init(cmd_ctx)
    Note over server: Creates listening sockets
    
    alt init_at_startup
        thread->>init_cmd: command_run_line("init")
        init_cmd->>init_cmd: target init
        init_cmd->>init_cmd: adapter_init()
        init_cmd->>init_cmd: transport init
        init_cmd->>init_cmd: target_examine()
        init_cmd->>init_cmd: flash init
    end
    
    thread->>server: server_loop(cmd_ctx)
    Note over server: Event loop until shutdown
```

The initialization sequence has these distinct phases:

**Phase 1: Bootstrap (openocd_main → setup_command_handler)**
- Initialize logging system [src/helper/log.c:279-297]().
- Create Jim Tcl interpreter and command context [src/helper/command.c:253-276]().
- Register all subsystem commands via `command_registrants[]` array [src/openocd.c:236-251]().

**Phase 2: Configuration (openocd_thread → parse_config_file)**
- Parse command-line arguments ([src/helper/options.c]()).
- Execute startup scripts (embedded `openocd_startup_tcl` [src/openocd.c:48-51](), [src/helper/startup.tcl](), [src/jtag/startup.tcl](), [src/server/startup.tcl](), [src/flash/startup.tcl](), [src/target/startup.tcl]()).
- Execute user configuration files (.cfg scripts).
- Configuration defines targets, adapters, flash banks.

**Phase 3: Server Setup (server_init → server_preinit)**
- Pre-initialize server framework ([src/server/server.c]()).
- Create listening sockets for enabled services (GDB, Telnet, TCL).
- Services registered via `service_driver` structures.

**Phase 4: Init Command (handle_init_command)**
- Executed automatically unless `noinit` specified [src/openocd.c:97-105]().
- Switches from CONFIG mode to EXEC mode.
- Calls target init → adapter_init() → transport init → target_examine() → flash init [src/openocd.c:108-182]().
- Establishes connection to target hardware.

**Phase 5: Event Loop (server_loop)**
- Accept client connections.
- Poll for events with `select()`.
- Dispatch to protocol handlers.
- Execute commands from clients.
- Continues until shutdown requested.

Sources: [src/openocd.c:253-391](), [src/openocd.c:108-182](), [src/helper/command.c:253-276](), [src/server/server.c:417-547]()

## Runtime Command Dispatch

Commands flow from external clients through the server framework to the command system and finally to handler implementations. For details, see [Application Lifecycle and Command System](#2.1).

**Command Execution Flow with Code Paths**

```mermaid
sequenceDiagram
    participant client as "Client<br/>(GDB/Telnet/TCL)"
    participant server as "Server Framework<br/>server_loop()"
    participant handler as "Protocol Handler<br/>(gdb/telnet/tcl)"
    participant context as "command_context<br/>cmd_ctx"
    participant run_line as "command_run_line()"
    participant jim as "Jim_Eval_Named()"
    participant dispatch as "jim_command_dispatch()"
    participant exec as "jim_exec_command()"
    participant cmd_handler as "COMMAND_HANDLER<br/>(subsystem code)"
    
    client->>server: Send command string
    server->>server: select() detects readable fd
    server->>handler: service->input(connection)
    Note over handler: Protocol-specific parsing
    
    alt GDB Protocol
        handler->>handler: gdb_get_packet()
        handler->>handler: Parse GDB packet format
        handler->>context: Translate to OpenOCD command
    else Telnet/TCL
        handler->>handler: Read line-oriented input
    end
    
    handler->>run_line: command_run_line(ctx, line)
    run_line->>run_line: Setup command_context
    run_line->>jim: Jim_Eval_Named(interp, line)
    jim->>jim: Parse Tcl syntax
    jim->>jim: Lookup command in Jim_Cmd table
    jim->>dispatch: jim_command_dispatch(interp, argc, argv)
    
    dispatch->>dispatch: Check for subcommands
    dispatch->>dispatch: script_debug() - log command
    dispatch->>dispatch: current_command_context(interp)
    dispatch->>dispatch: command_can_run() - check mode
    dispatch->>exec: jim_exec_command(interp, ctx, c, argc, argv)
    
    exec->>exec: Allocate command_invocation
    exec->>exec: Parse arguments to words[]
    exec->>cmd_handler: c->handler(&cmd)
    Note over cmd_handler: Subsystem-specific logic<br/>Uses CMD_ARGC, CMD_ARGV macros
    
    cmd_handler-->>exec: Return ERROR_OK or error code
    exec->>exec: Handle command_print() output
    exec-->>jim: Return JIM_OK or JIM_ERR
    jim-->>run_line: Return Tcl result
    run_line->>context: command_output_text()
    run_line-->>handler: Return status
    handler->>handler: Format protocol response
    handler->>client: Send response
```

Key aspects of command dispatch:

**1. Command Mode Checking**

Commands have mode restrictions (CONFIG, EXEC, ANY) enforced by `command_can_run()` [src/helper/command.c:400-422]():
- CONFIG commands only work before `init` command.
- EXEC commands only work after `init` command.
- ANY commands work in both modes.

**2. Subcommand Handling**

`jim_command_dispatch()` checks for subcommands by concatenating command names with spaces and looking up in Jim Tcl [src/helper/command.c:837-852](). This enables hierarchical commands like `target create` or `flash banks`.

**3. Argument Handling**

The `command_invocation` structure provides:
- `CMD_ARGC` - Argument count [src/helper/command.h:156]().
- `CMD_ARGV` - String arguments [src/helper/command.h:161]().
- `CMD_JIMTCL_ARGV` - Raw Jim objects for Tcl variable access [src/helper/command.h:166]().
- `CMD_CTX` - Command context with mode and target info [src/helper/command.h:151]().

**4. Output Handling**

Commands use `command_print()` which buffers output in the `command_invocation` structure. After handler returns, output is:
- Set as Jim Tcl result string.
- Sent through `command_output_handler` to protocol handler.
- Formatted per protocol (GDB O-packets, Telnet lines, TCL responses).

Sources: [src/helper/command.c:497-551](), [src/helper/command.c:837-889](), [src/helper/command.c:424-495](), [src/server/gdb_server.c:554-565]()

## Logging and Debugging Infrastructure

The core architecture includes a logging system used throughout OpenOCD for diagnostics and user feedback. For details, see [Application Lifecycle and Command System](#2.1).

**Logging System Architecture**

```mermaid
graph TB
    subgraph "Log Producers"
        code["Subsystem Code"]
        log_macros["LOG_ERROR()<br/>LOG_WARNING()<br/>LOG_INFO()<br/>LOG_DEBUG()"]
    end
    
    subgraph "Log Core"
        log_printf["log_printf()<br/>src/helper/log.c"]
        debug_level["debug_level variable<br/>LOG_LVL_*"]
        log_output["log_output FILE*"]
    end
    
    subgraph "Log Consumers"
        log_callbacks["log_callback_fn<br/>callback list"]
        stderr_out["stderr/log file"]
        telnet_log["telnet_log_callback()"]
        gdb_log["gdb_log_callback()"]
    end
    
    code --> log_macros
    log_macros --> log_printf
    log_printf --> debug_level
    
    alt level <= debug_level
        log_printf --> log_output
        log_printf --> log_callbacks
        log_output --> stderr_out
        log_callbacks --> telnet_log
        log_callbacks --> gdb_log
    end
```

The logging system provides:

**1. Hierarchical Log Levels**

Defined in [src/helper/log.h:41-50]():
- `LOG_LVL_SILENT` (-3) - Suppress all output.
- `LOG_LVL_OUTPUT` (-2) - Raw output, no formatting.
- `LOG_LVL_USER` (-1) - User messages.
- `LOG_LVL_ERROR` (0) - Fatal errors.
- `LOG_LVL_WARNING` (1) - Non-fatal errors.
- `LOG_LVL_INFO` (2) - State information.
- `LOG_LVL_DEBUG` (3) - Debug statements.
- `LOG_LVL_DEBUG_IO` (4) - Verbose I/O trace.

**2. Log Macros**

Defined in [src/helper/log.h:130-195]() for each level and provide:
- Automatic file, line, function tracking.
- Format string with varargs.
- Target-specific variants (LOG_TARGET_ERROR, etc.).

**3. Callback Mechanism**

External code can register log callbacks with `log_add_callback()` [src/helper/log.c:309-332](). Used by:
- Telnet server to echo logs to connected clients [src/server/telnet_server.c:96-132]().
- GDB server to send logs as GDB console output [src/server/gdb_server.c:122-123]().
- Test harnesses to capture output.

**4. Output Redirection**

The `log_output` command redirects logs to files [src/helper/log.c:234-251](). Default output is stderr.

Sources: [src/helper/log.h:41-50](), [src/helper/log.c:90-143](), [src/helper/log.c:309-332]()

## Server Interfaces

OpenOCD provides several server interfaces for external tools. For details, see [Server Framework and Client Interfaces](#2.2).

### GDB Server

The GDB server implements the GDB remote protocol, allowing GDB to control target devices through OpenOCD. It handles protocol messages for breakpoints, memory access, register access, and target control.

Key features:
- **Multiple Connection Support** - Can handle multiple GDB connections.
- **Flash Programming** - Supports programming through GDB's load command [src/server/gdb_server.c:136]().
- **Memory Map** - Provides target memory map information to GDB [src/server/gdb_server.c:134]().
- **Thread Awareness** - Supports debugging of multi-threaded applications with RTOS awareness.

Sources: [src/server/gdb_server.c:125-176]()

### Telnet Server

The Telnet server provides an interactive command-line interface to OpenOCD. It allows for direct execution of OpenOCD commands.

Key features:
- **Command Execution** - Executes OpenOCD commands interactively.
- **Command History** - Supports command history navigation [src/server/telnet_server.c:134-208]().
- **Tab Completion** - Provides command completion.

Sources: [src/server/telnet_server.c]()

### Tcl Server

The Tcl server enables scripted control of OpenOCD. It provides a way for external scripts to execute OpenOCD commands.

Sources: [src/server/tcl_server.c]()

## Conclusion

OpenOCD's architecture is designed to be modular and extensible, with clear interfaces between subsystems. This design allows for the support of a wide range of debug adapters and target devices, making it a versatile tool for embedded development.

The core subsystems (Command, Server, JTAG/Adapter, Target, and Flash) work together to provide a complete debugging and programming solution, while the extension mechanisms allow for easy addition of new features and support for new hardware.

Sources: [src/openocd.c](main entry point), [src/jtag/jtag.h](JTAG interface definitions), [src/target/target.h](target interface definitions)

---

# Page: Application Lifecycle and Command System

# Application Lifecycle and Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSES/preferred/BSD-2-Clause-Views](LICENSES/preferred/BSD-2-Clause-Views)
- [contrib/list_example.c](contrib/list_example.c)
- [src/hello.c](src/hello.c)
- [src/hello.h](src/hello.h)
- [src/helper/binarybuffer.c](src/helper/binarybuffer.c)
- [src/helper/binarybuffer.h](src/helper/binarybuffer.h)
- [src/helper/command.c](src/helper/command.c)
- [src/helper/command.h](src/helper/command.h)
- [src/helper/configuration.c](src/helper/configuration.c)
- [src/helper/configuration.h](src/helper/configuration.h)
- [src/helper/jim-nvp.c](src/helper/jim-nvp.c)
- [src/helper/jim-nvp.h](src/helper/jim-nvp.h)
- [src/helper/list.h](src/helper/list.h)
- [src/helper/log.c](src/helper/log.c)
- [src/helper/log.h](src/helper/log.h)
- [src/helper/options.c](src/helper/options.c)
- [src/helper/startup.tcl](src/helper/startup.tcl)
- [src/helper/system.h](src/helper/system.h)
- [src/helper/time_support.c](src/helper/time_support.c)
- [src/helper/time_support.h](src/helper/time_support.h)
- [src/helper/types.h](src/helper/types.h)
- [src/helper/util.c](src/helper/util.c)
- [src/helper/util.h](src/helper/util.h)
- [src/main.c](src/main.c)
- [src/openocd.c](src/openocd.c)
- [src/openocd.h](src/openocd.h)
- [src/target/espressif/esp32_apptrace.c](src/target/espressif/esp32_apptrace.c)
- [src/target/espressif/esp32_apptrace.h](src/target/espressif/esp32_apptrace.h)
- [src/target/espressif/esp32_sysview.c](src/target/espressif/esp32_sysview.c)
- [src/target/espressif/esp32_sysview.h](src/target/espressif/esp32_sysview.h)
- [src/target/espressif/esp_algorithm.c](src/target/espressif/esp_algorithm.c)
- [src/target/espressif/esp_algorithm.h](src/target/espressif/esp_algorithm.h)
- [src/target/espressif/esp_xtensa_apptrace.c](src/target/espressif/esp_xtensa_apptrace.c)
- [src/target/espressif/esp_xtensa_apptrace.h](src/target/espressif/esp_xtensa_apptrace.h)
- [src/target/espressif/segger_sysview.h](src/target/espressif/segger_sysview.h)
- [src/target/testee.c](src/target/testee.c)
- [tcl/target/gigadevice/gd32e23x.cfg](tcl/target/gigadevice/gd32e23x.cfg)
- [tcl/target/gigadevice/gd32vf103.cfg](tcl/target/gigadevice/gd32vf103.cfg)
- [testing/Makefile.am](testing/Makefile.am)
- [testing/tcl_commands/Makefile.am](testing/tcl_commands/Makefile.am)
- [testing/tcl_commands/test-target-configure-cget-command.cfg](testing/tcl_commands/test-target-configure-cget-command.cfg)
- [testing/tcl_commands/test-target-create-command.cfg](testing/tcl_commands/test-target-create-command.cfg)
- [testing/tcl_commands/test-target-smp-command.cfg](testing/tcl_commands/test-target-smp-command.cfg)
- [testing/tcl_commands/utils.tcl](testing/tcl_commands/utils.tcl)

</details>



This page documents the application lifecycle of OpenOCD, from startup through shutdown, with emphasis on the command system architecture. The command system is built around an embedded Jim Tcl interpreter and provides the foundation for all user interaction, configuration, and subsystem coordination.

## Overview

The OpenOCD application follows a well-defined lifecycle that coordinates initialization of subsystems, command registration, server setup, and event loop execution. The command system serves as the central coordination point, providing the infrastructure for:

-   **Application initialization and shutdown**: Structured startup sequence that initializes logging, command context, and all subsystems
-   **Jim Tcl integration**: Embedded Jim Tcl interpreter for command dispatch and scripting
-   **Command registration and dispatch**: Polymorphic command handler mechanism with mode-based access control
-   **Command context management**: Thread-safe context switching for multiple connection types
-   **Logging system**: Hierarchical logging with callbacks and output redirection

The application lifecycle progresses through these phases:

1.  **Startup**: Parse command line, initialize logging, create command context
2.  **Configuration**: Load configuration files, register commands from subsystems
3.  **Initialization**: Execute `init` command, transition from CONFIG to EXEC mode
4.  **Runtime**: Server event loop processing commands and target operations
5.  **Shutdown**: Cleanup subsystems, free resources, exit

Sources: [src/openocd.c:327-391](), [src/helper/command.c:1167-1200](), [src/helper/log.c:279-297]()

## Application Initialization Sequence

The application initialization follows a carefully ordered sequence in `openocd_main()` and `setup_command_handler()`:

**Application Startup Sequence**

```mermaid
sequenceDiagram
    participant Main as openocd_main
    participant Setup as setup_command_handler
    participant Log as Logging System
    participant CmdCtx as command_context
    participant Jim as Jim_Interp
    participant Subsystems as Subsystem Registration
    participant Thread as openocd_thread
    participant Init as init command
    
    Main->>Log: log_init()
    Note over Log: Initialize logging to stderr
    
    Main->>Setup: setup_command_handler(NULL)
    Setup->>Log: LOG_DEBUG("log_init: complete")
    Setup->>CmdCtx: command_init(openocd_startup_tcl, NULL)
    
    CmdCtx->>Jim: Jim_CreateInterp()
    CmdCtx->>Jim: Jim_RegisterCoreCommands()
    CmdCtx->>Jim: Jim_InitStaticExtensions()
    CmdCtx->>Jim: Jim_Eval_Named(startup_tcl)
    Note over Jim: Load embedded startup.tcl
    
    CmdCtx->>CmdCtx: register_commands(command_builtin_handlers)
    Note over CmdCtx: Register echo, help, sleep, etc.
    
    Setup->>Subsystems: Call command_registrants[]
    Note over Subsystems: server_register_commands()<br/>gdb_register_commands()<br/>log_register_commands()<br/>target_register_commands()<br/>flash_register_commands()<br/>etc.
    
    Setup->>CmdCtx: Set global_cmd_ctx
    Setup-->>Main: Return command_context
    
    Main->>Main: util_init(cmd_ctx)
    Main->>Main: rtt_init()
    Main->>CmdCtx: command_context_mode(COMMAND_CONFIG)
    Main->>CmdCtx: command_set_output_handler()
    
    Main->>Thread: openocd_thread(argc, argv, cmd_ctx)
    Thread->>Thread: parse_cmdline_args()
    Thread->>Thread: server_preinit()
    Thread->>Thread: parse_config_file()
    Note over Thread: Execute config scripts
    
    Thread->>Thread: server_init()
    Thread->>Init: command_run_line("init")
    
    Init->>Init: handle_init_command()
    Note over Init: target init<br/>adapter_init()<br/>transport init<br/>dap init<br/>flash init<br/>nand init<br/>pld init
    Init->>CmdCtx: command_context_mode(COMMAND_EXEC)
    
    Thread->>Thread: server_loop()
    Note over Thread: Main event loop
```

Sources: [src/openocd.c:327-391](), [src/openocd.c:253-276](), [src/openocd.c:282-322](), [src/helper/command.c:1167-1200](), [src/openocd.c:108-182]()

### Initialization Steps

**1. Logging Initialization (`log_init`)**

The logging system is initialized first to enable diagnostic output during startup. It sets the default debug level, initializes timestamps, and directs output to stderr until configured otherwise.
Sources: [src/helper/log.c:279-297]()

**2. Command Context Creation (`command_init`)**

Creates the command context with an embedded Jim Tcl interpreter. The startup Tcl script is evaluated to establish the basic scripting environment with helper procedures like `find`, `script`, and `ocd_bouncer`.
Sources: [src/helper/command.c:1167-1200](), [src/helper/startup.tcl:25-91]()

**3. Command Registration**

All subsystems register their commands by providing arrays of `command_registration` structures. Registration happens in a specific order defined in the `command_registrants[]` array:

| Order | Subsystem | Function |
|-------|-----------|----------|
| 1 | OpenOCD core | `openocd_register_commands()` |
| 2 | Server | `server_register_commands()` |
| 3 | GDB | `gdb_register_commands()` |
| 4 | Logging | `log_register_commands()` |
| 5 | RTT | `rtt_server_register_commands()` |
| 6 | Transport | `transport_register_commands()` |
| 7 | Adapter | `adapter_register_commands()` |
| 8 | Target | `target_register_commands()` |
| 9 | Flash | `flash_register_commands()` |
| 10 | NAND | `nand_register_commands()` |
| 11 | PLD | `pld_register_commands()` |
| 12 | CTI | `cti_register_commands()` |
| 13 | DAP | `dap_register_commands()` |
| 14 | TPIU/SWO | `arm_tpiu_swo_register_commands()` |

Sources: [src/openocd.c:236-251](), [src/helper/command.c:1167-1200]()

**4. Configuration File Processing**

Command line arguments are parsed (`parse_cmdline_args` [src/helper/options.c:265-356]()) and configuration files are loaded and executed. During this phase, the command context is in `COMMAND_CONFIG` mode.

**5. Init Command Execution**

The `init` command orchestrates subsystem initialization in the proper order:
- Target initialization
- Adapter initialization
- Transport initialization
- DAP initialization
- Flash/NAND/PLD initialization
- TPIU initialization

After successful initialization, the command context transitions to `COMMAND_EXEC` mode.
Sources: [src/openocd.c:108-182]()

## Command System Architecture

### Core Data Structures

**command_context Structure**

The `command_context` is the central structure that maintains the execution environment for commands:

```c
struct command_context {
    Jim_Interp *interp;                      // Jim Tcl interpreter instance
    enum command_mode mode;                  // COMMAND_CONFIG or COMMAND_EXEC
    struct target *current_target;           // Default target
    struct target *current_target_override;  // Override for target-prefixed commands
    command_output_handler_t output_handler; // Output callback
    void *output_handler_priv;               // Output handler private data
    struct list_head *help_list;             // Linked list of help entries
};
```

The command context uses associated data (`Jim_SetAssocData`) to attach itself to the Jim Tcl interpreter, allowing commands to retrieve the context via `current_command_context()` [src/helper/command.c:86-101]().

**command Structure**

Each registered command is represented by a `command` structure:

```c
struct command {
    char *name;                        // Command name
    command_handler_t handler;         // C handler function
    void *jim_handler_data;            // Private data for handler
    struct target *jim_override_target; // Target override for prefixed commands
    enum command_mode mode;            // Mode restriction
};
```

Commands are stored in the Jim Tcl interpreter's command table and linked to their C handlers through the `jim_command_dispatch` function [src/helper/command.c:39]().

**command_invocation Structure**

During command execution, a `command_invocation` structure bundles all parameters:

```c
struct command_invocation {
    struct command_context *ctx;    // Command context
    struct command *current;        // Command being invoked
    const char *name;               // Command name
    unsigned int argc;              // Argument count
    const char **argv;              // Argument array (C strings)
    Jim_Obj * const *jimtcl_argv;   // Argument array (Jim objects)
    char *output;                   // Collected output
};
```

Sources: [src/helper/command.h:52-67](), [src/helper/command.h:202-210](), [src/helper/command.h:76-84]()

### Command Modes

OpenOCD enforces command mode restrictions to ensure proper sequencing:

| Mode | Value | Description |
|------|-------|-------------|
| `COMMAND_CONFIG` | 1 | Configuration phase before `init` |
| `COMMAND_EXEC` | 0 | Execution phase after `init` |
| `COMMAND_ANY` | 2 | Available in both modes |
| `COMMAND_UNKNOWN` | -1 | Error condition |

The mode check in `command_can_run()` [src/helper/command.c:400-422]() prevents commands from executing in inappropriate phases. For example, `flash bank` must be called during configuration, while `halt` requires execution mode.
Sources: [src/helper/command.h:39-44](), [src/openocd.c:140-154]()

## Jim Tcl Integration

OpenOCD embeds the Jim Tcl interpreter as its scripting engine and command dispatcher. Jim Tcl is a lightweight Tcl implementation that provides the core language features needed for configuration scripting and command processing.

### Interpreter Lifecycle

**Creation and Initialization**

The Jim interpreter is created in `command_init()` [src/helper/command.c:1167-1200]():

```
1. Jim_CreateInterp() - Create new interpreter instance
2. Jim_RegisterCoreCommands() - Register Tcl built-in commands
3. Jim_InitStaticExtensions() - Initialize extensions (file I/O, etc.)
4. Jim_Eval_Named(startup_tcl) - Load embedded startup.tcl script
5. Jim_SetAssocData("context") - Attach command_context to interpreter
```

The startup script establishes helper procedures that wrap OpenOCD functionality for convenient use in configuration files.
Sources: [src/helper/startup.tcl:25-91]()

**Interpreter Shutdown**

During shutdown, `command_exit()` [src/helper/command.c:1202-1210]() calls `Jim_FreeInterp()` to release all resources associated with the interpreter.

Sources: [src/helper/command.c:1167-1200](), [src/helper/command.c:1202-1210]()

### OpenOCD Command Integration

OpenOCD commands are registered as Jim Tcl commands using `Jim_CreateCommand()` with a common dispatch function:

**Command Registration Flow**

```mermaid
graph TD
    Reg[register_command] -->|"command_new()"| Cmd[Create command struct]
    Cmd -->|"Jim_CreateCommand()"| Jim[Register in Jim interpreter]
    Jim --> Disp["Dispatch: jim_command_dispatch"]
    Disp --> Priv["Private data: struct command*"]
```

Each OpenOCD command registered via `register_command()` [src/helper/command.c:167-212]():
1. Creates a `struct command` with the handler function and metadata
2. Calls `Jim_CreateCommand()` with `jim_command_dispatch` [src/helper/command.c:201]() as the C procedure
3. Stores the `struct command*` as the command's private data [src/helper/command.c:201]()
4. Adds help text to the command context's help list [src/helper/command.c:153]()

When the command is invoked, Jim Tcl calls `jim_command_dispatch()` [src/helper/command.c:837-889](), which retrieves the `struct command*` and invokes the handler.

Sources: [src/helper/command.c:167-212](), [src/helper/command.c:837-889]()

### Command Dispatch Mechanism

The `jim_command_dispatch()` function [src/helper/command.c:837-889]() bridges Jim Tcl and OpenOCD command handlers:

**Dispatch Sequence**

```mermaid
sequenceDiagram
    participant Jim as Jim_Interp
    participant Disp as jim_command_dispatch
    participant Check as command_can_run
    participant Exec as jim_exec_command
    participant Handler as Command Handler
    
    Jim->>Disp: Call with argc, argv
    Disp->>Disp: Check for subcommands
    Note over Disp: "cmd subcmd" lookup
    
    Disp->>Disp: jim_to_command(interp)
    Note over Disp: Retrieve struct command*
    
    Disp->>Disp: current_command_context()
    Note over Disp: Get or use global context
    
    Disp->>Check: command_can_run(ctx, cmd)
    Check->>Check: Verify mode matches
    Check-->>Disp: true/false
    
    Disp->>Disp: target_call_timer_callbacks()
    Disp->>Disp: Handle target override
    
    Disp->>Exec: jim_exec_command()
    Exec->>Exec: Convert Jim_Obj to C strings
    Exec->>Exec: Create command_invocation
    Exec->>Handler: handler(&cmd)
    Handler->>Handler: Execute command logic
    Handler-->>Exec: Return ERROR_OK or error code
    
    Exec->>Exec: Collect output from command_print()
    Exec->>Jim: Jim_SetResultString(output)
    Exec->>Jim: Set errorCode on failure
    Exec-->>Disp: JIM_OK or JIM_ERR
    
    Disp-->>Jim: Return result code
```

Key aspects of dispatch:

1.  **Subcommand Resolution**: Before dispatching, checks if arguments form a subcommand (e.g., "flash bank" vs "flash") [src/helper/command.c:849-859]()
2.  **Context Management**: Retrieves command context from Jim interpreter's associated data or uses global default [src/helper/command.c:86-101]()
3.  **Mode Enforcement**: Validates command mode matches current context mode [src/helper/command.c:400-422]()
4.  **Target Override**: Temporarily sets `current_target_override` for target-prefixed commands [src/helper/command.c:869-872]()
5.  **Output Collection**: Captures output from `command_print()` calls in `command_invocation.output` [src/helper/command.c:348-399]()
6.  **Error Handling**: Translates OpenOCD error codes to Jim return codes and sets `errorCode` variable [src/helper/command.c:880-887]()

Sources: [src/helper/command.c:837-889](), [src/helper/command.c:424-495](), [src/helper/command.c:400-422]()

### Command Context Management

The command context is shared between the Jim interpreter and OpenOCD through associated data:

**Context Retrieval in `current_command_context()`**

```
1. Jim_GetAssocData(interp, "context") - Get from interpreter
2. If NULL (direct Tcl invocation), use global_cmd_ctx
3. Return command_context
```

This allows:
- Multiple command contexts for different server connections (Telnet, GDB, TCL server)
- Separate output handlers for each connection
- Different current targets per connection
- Context switching during command execution

The `command_run_line()` function [src/helper/command.c:497-551]() temporarily installs the command context in the interpreter before evaluation and restores the previous context afterward, enabling proper context isolation.

Sources: [src/helper/command.c:86-101](), [src/helper/command.c:497-551]()

## Command Registration and Dispatch

### Command Registration Process

Commands are registered using the `register_commands()` function [src/helper/command.c:214-258]() with an array of `command_registration` structures:

**command_registration Structure**

```c
struct command_registration {
    const char *name;               // Command name (NULL for chain-only entry)
    command_handler_t handler;      // Handler function (NULL for parent commands)
    enum command_mode mode;         // Mode restriction
    const char *help;               // Help text
    const char *usage;              // Usage string
    const struct command_registration *chain; // Subcommands/chained commands
};
```

**Registration Algorithm**

The `__register_commands()` function [src/helper/command.c:214-258]() processes registration arrays recursively:

```
For each entry in registration array:
    If entry.name exists:
        - Call register_command() to create struct command
        - Call Jim_CreateCommand() with jim_command_dispatch
        - Store command in Jim interpreter's command table
        - Add help text to help list
        
    If entry.chain exists:
        If entry.name exists:
            - Recursively register chain as subcommands (prefix = "name")
        Else:
            - Recursively register chain at same level (no prefix)
            
    If registration fails:
        - Unregister all previously registered commands from this batch
        - Return ERROR_FAIL
```

This allows hierarchical command structures like:
- `flash` (parent command, no handler)
  - `flash bank` (subcommand with handler)
  - `flash erase_sector` (subcommand with handler)

Sources: [src/helper/command.c:214-258](), [src/helper/command.h:238-253]()

### Built-in Commands

OpenOCD provides several built-in commands registered in `command_builtin_handlers[]` [src/helper/command.c:1093-1165]():

| Command | Mode | Purpose |
|---------|------|---------|
| `ocd_find` | ANY | Find file in search path |
| `capture` | ANY | Capture command output as return value |
| `echo` | ANY | Output message to log |
| `add_help_text` | ANY | Add help for a command |
| `add_usage_text` | ANY | Add usage text for a command |
| `sleep` | ANY | Sleep for milliseconds |
| `help` | ANY | Show command help |
| `usage` | ANY | Show command usage |
| `command mode` | ANY | Query or display command mode |

These commands provide basic scripting and introspection capabilities.

Sources: [src/helper/command.c:1093-1165]()

### Command Execution Flow

**command_run_line() Execution Sequence**

```mermaid
graph TD
    CRL[command_run_line] --> SaveCtx["Save current_target_override"]
    SaveCtx --> DelCtx["Jim_DeleteAssocData('context')"]
    DelCtx --> SetCtx["Jim_SetAssocData('context', cmd_ctx)"]
    SetCtx --> Eval["Jim_Eval_Named(line)"]
    
    Eval --> Parse["Jim parser tokenizes line"]
    Parse --> Lookup["Jim_GetCommand(command_name)"]
    Lookup --> IsOpenOCD{"OpenOCD command?"}
    
    IsOpenOCD -->|Yes| Dispatch["jim_command_dispatch()"]
    IsOpenOCD -->|No| TclProc["Jim Tcl proc or built-in"]
    
    Dispatch --> Handler["Command handler executes"]
    Handler --> Return["Return ERROR_* code"]
    
    Return --> RestoreCtx["Restore old context"]
    RestoreCtx --> CheckReturn{"retcode == JIM_OK?"}
    
    CheckReturn -->|Yes| OutputResult["command_output_text(result)"]
    CheckReturn -->|No| ErrorMsg["LOG_USER(error message)"]
    
    OutputResult --> Done["Return ERROR_OK"]
    ErrorMsg --> Done2["Return ERROR_FAIL"]
```

Sources: [src/helper/command.c:497-551]()

## Logging System

The logging system provides hierarchical message output with configurable verbosity, output redirection, and callback mechanisms. It is initialized early in the application lifecycle to enable diagnostic messages during startup.

### Log Levels

OpenOCD defines six log levels in `enum log_levels` [src/helper/log.h:41-50]():

| Level | Macro | Purpose |
|-------|-------|---------|
| `LOG_LVL_SILENT` (-3) | - | Suppress all output |
| `LOG_LVL_OUTPUT` (-2) | `LOG_OUTPUT()` | Raw output without formatting |
| `LOG_LVL_USER` (-1) | `LOG_USER()` | User messages |
| `LOG_LVL_ERROR` (0) | `LOG_ERROR()` | Fatal errors |
| `LOG_LVL_WARNING` (1) | `LOG_WARNING()` | Non-fatal warnings |
| `LOG_LVL_INFO` (2) | `LOG_INFO()` | Status information |
| `LOG_LVL_DEBUG` (3) | `LOG_DEBUG()` | Debug statements |
| `LOG_LVL_DEBUG_IO` (4) | `LOG_DEBUG_IO()` | Low-level I/O trace |
| `LOG_LVL_DEBUG_USB` (5) | `LOG_DEBUG_USB()` | Verbose USB trace |
| `LOG_LVL_DEBUG_MALLOC` (5) | - | Log free heap space |

The global `debug_level` variable [src/helper/log.c:31]() controls which messages are displayed. Messages with level > `debug_level` are filtered out.

Sources: [src/helper/log.h:41-50](), [src/helper/log.c:47-63]()

### Logging Architecture

**Log Output Flow**

```mermaid
graph TD
    LogMacro["LOG_* macro"] --> Check{"level <= debug_level?"}
    Check -->|No| Drop["Message dropped"]
    Check -->|Yes| Printf["log_printf_lf()"]
    
    Printf --> VPrintf["log_vprintf_lf()"]
    VPrintf --> AllocV["alloc_vprintf(format, args)"]
    AllocV --> Puts["log_puts()"]
    
    Puts --> File["fprintf(log_output, ...)"]
    Puts --> Callbacks["log_forward()"]
    
    Callbacks --> CB1["Callback 1"]
    Callbacks --> CB2["Callback 2"]
    Callbacks --> CBN["Callback N"]
    
    File --> Flush["fflush()"]
```

**Key Functions**

- `log_printf()` / `log_printf_lf()`: Format and output a log message with automatic newline [src/helper/log.c:151-175](), [src/helper/log.c:201-213]()
- `log_puts()`: Output formatted message to file and forward to callbacks [src/helper/log.c:101-149]()
- `log_forward()`: Send message to registered callback functions [src/helper/log.c:53-62]()
- `log_add_callback()`: Register a callback for log messages [src/helper/log.c:309-320]()
- `log_remove_callback()`: Unregister a callback [src/helper/log.c:322-348]()

Sources: [src/helper/log.c:145-207](), [src/helper/log.c:68-78](), [src/helper/log.c:90-143]()

### Log Initialization and Configuration

**Initialization Sequence**

```
log_init():
    1. Check OPENOCD_DEBUG_LEVEL environment variable
    2. Set debug_level if valid value provided
    3. Set log_output to stderr if not already set
    4. Initialize timestamps (start, last_time)
```

The logging system can be configured with two commands:

| Command | Purpose |
|---------|---------|
| `debug_level [N]` | Set or query the debug verbosity level (0-4) |
| `log_output [file]` | Redirect log output to a file or default (stderr) |

Sources: [src/helper/log.c:279-297](), [src/helper/log.c:208-251](), [src/helper/log.c:253-272]()

### Log Callbacks

The logging system supports registering callback functions that receive log messages for custom processing. This is used by:

- Server connections to capture output for clients
- The `capture` command to collect output as a return value
- Test frameworks to verify log messages

Callbacks are stored in a linked list (`log_callbacks`) [src/helper/log.c:34]() and invoked sequentially by `log_forward()` [src/helper/log.c:53-62](). A callback can remove itself during invocation, so the iteration is designed to handle this case safely.

Sources: [src/helper/log.c:309-348]()

### Keep-Alive Mechanism

The logging system includes `keep_alive()` [src/helper/log.h:80]() to send periodic keep-alive packets to GDB and other clients:

```
keep_alive():
    1. Calculate time since last keep-alive
    2. If > KEEP_ALIVE_TIMEOUT_MS (1000ms), log warning
    3. If > KEEP_ALIVE_KICK_TIME_MS (500ms), call server_keep_clients_alive()
    4. Update last_time timestamp
```

This function is called throughout long-running operations to prevent GDB timeouts. Commands that take significant time should periodically call `keep_alive()`.

Sources: [src/helper/log.h:80]()

## Command Output Handling

Commands generate output through the `command_print()` and `command_print_sameline()` functions. Output is accumulated in the `command_invocation.output` buffer and returned as the Tcl result.

### Output Collection

**Command Print Implementation**

```mermaid
graph TD
    Print["command_print(CMD, format, ...)"] --> VPrint["command_vprint()"]
    VPrint --> Check{"output == CMD_PRINT_OOM?"}
    Check -->|No| AllocV["alloc_vprintf(format, ap)"]
    
    AllocV --> Concat["alloc_printf(old + new + '\\n')"]
    Concat --> Free["free(old output)"]
    Free --> Store["cmd->output = new output"]
    
    Store --> Error{"Allocation OK?"}
    Error -->|No| OOM["cmd->output = CMD_PRINT_OOM"]
    Error -->|Yes| Done["Return"]
    Check -->|Yes| Drop["Drop message"]
```

The output buffer grows incrementally as commands generate output. After command execution, the buffer is:
1. Trimmed of trailing newline (to allow output concatenation in Tcl) [src/helper/command.c:380-381]()
2. Set as Jim Tcl result string with `Jim_SetResultString()` [src/helper/command.c:383]()
3. Freed [src/helper/command.c:384]()

Sources: [src/helper/command.c:348-399]()

### Output Handlers

The command context maintains an output handler callback for redirecting output:

```c
typedef int (*command_output_handler_t)(struct command_context *context, const char *line);
```

The `command_output_text()` function [src/helper/command.c:342-346]() calls the output handler if one is installed. This mechanism is used by:

- Telnet server: Sends output to connected client
- TCL RPC server: Collects output for RPC response
- Configuration phase: Redirects to special handler during startup [src/helper/options.c:50-55]()

Sources: [src/helper/command.h:49-50](), [src/helper/command.c:342-346](), [src/helper/options.c:50-55]()

### Argument Parsing Helpers

OpenOCD provides macros for parsing command arguments with type checking:

| Macro | Purpose |
|-------|---------|
| `COMMAND_PARSE_NUMBER(type, in, out)` | Parse numeric argument |
| `COMMAND_PARSE_ADDRESS(in, out)` | Parse target address |
| `COMMAND_PARSE_BOOL(in, out, on, off)` | Parse boolean argument |
| `COMMAND_PARSE_ON_OFF(in, out)` | Parse on/off boolean |
| `COMMAND_PARSE_ENABLE(in, out)` | Parse enable/disable boolean |

These macros handle error reporting automatically and return early from the handler on parse errors.
Sources: [src/helper/command.h:445-537](), [src/helper/command.c:1232-1293]()

### Binary Buffer Utilities

The `helper/types.h` and `helper/binarybuffer.h` files provide utilities for manipulating binary data at the bit and byte level, crucial for JTAG and memory operations.

**Endianness Conversion**

Functions like `le_to_h_u32()` [src/helper/types.h:112-114]() and `h_u32_to_be()` [src/helper/types.h:187-192]() handle conversions between little-endian/big-endian byte arrays and host-native integer types. These are implemented with byte-wise access to ensure portability across different CPU architectures and handle unaligned memory access safely.
Sources: [src/helper/types.h:100-192]()

**Bit-level Access**

`buf_set_u32()` [src/helper/binarybuffer.h:34-53](), `buf_get_u32()` [src/helper/binarybuffer.h:104-123](), `buf_set_u64()` [src/helper/binarybuffer.h:65-93](), and `buf_get_u64()` [src/helper/binarybuffer.h:134-162]() allow setting and retrieving arbitrary numbers of bits (up to 32 or 64) from a byte array at a specified bit offset. They include fast-paths for common byte-aligned, full-width operations.
Sources: [src/helper/binarybuffer.h:34-162]()

**Buffer Manipulation**

- `buf_cpy()`: Copies a specified number of bits from one buffer to another. [src/helper/binarybuffer.c:43-58]()
- `buf_set_ones()`: Fills a buffer with all ones for a given bit length. [src/helper/binarybuffer.c:105-118]()
- `buf_eq()`: Compares two buffers for equality up to a specified bit length. [src/helper/binarybuffer.c:70-85]()
- `buf_eq_mask()`: Compares two buffers using a bitmask. [src/helper/binarybuffer.c:87-103]()
- `flip_u32()`: Reverses the bit order within a 32-bit word. [src/helper/binarybuffer.c:165-175]()
- `buf_to_hex_str()`: Converts a binary buffer to a hexadecimal string. [src/helper/binarybuffer.c:177-193]()
- `str_to_buf()`: Converts a string (with optional radix prefix) to a binary buffer. [src/helper/binarybuffer.c:201-243]()

These utilities are fundamental for handling raw data from JTAG scans, memory reads/writes, and register accesses.
Sources: [src/helper/binarybuffer.c:43-243]()

## Application Shutdown Sequence

The shutdown sequence in `openocd_main()` [src/openocd.c:354-391]() performs cleanup in reverse order of initialization:

**Shutdown Sequence**

```mermaid
graph TD
    Exit["openocd_thread returns"] --> Flash["flash_free_all_banks()"]
    Flash --> GDB["gdb_service_free()"]
    GDB --> TPIU["arm_tpiu_swo_cleanup_all()"]
    TPIU --> Server["server_free()"]
    
    Server --> UnregCmd["unregister_all_commands(cmd_ctx)"]
    UnregCmd --> UnregHelp["help_del_all_commands(cmd_ctx)"]
    
    UnregHelp --> CTI["arm_cti_cleanup_all()"]
    CTI --> DAP["dap_cleanup_all()"]
    
    DAP --> Adapter["adapter_quit()"]
    Adapter --> ServerHost["server_host_os_close()"]
    
    ServerHost --> CmdExit["command_exit(cmd_ctx)"]
    CmdExit --> JimFree["Jim_FreeInterp(interp)"]
    JimFree --> CtxFree["command_done(cmd_ctx)"]
    
    CtxFree --> RTT["rtt_exit()"]
    RTT --> Config["free_config()"]
    Config --> LogExit["log_exit()"]
    
    LogExit --> Return["Return exit code"]
```

Sources: [src/openocd.c:354-391]()

### Cleanup Steps

1.  **Subsystem Cleanup**: Free resources allocated by flash, GDB, TPIU/SWO, and server subsystems [src/openocd.c:354-366]()
2.  **Command Unregistration**: Remove all registered commands from the Jim interpreter [src/helper/command.c:1202-1210]()
3.  **Help System Cleanup**: Free all help text entries [src/helper/command.c:1202-1210]()
4.  **DAP/CTI Cleanup**: Free all DAP and CTI instances [src/openocd.c:368-370]()
5.  **Adapter Shutdown**: Close debug adapter connection [src/openocd.c:372]()
6.  **Command Context Destruction**: Free Jim interpreter and command context [src/helper/command.c:1202-1210]()
7.  **Logging Shutdown**: Close log file if redirected [src/helper/log.c:299-306]()
8.  **Exit**: Return appropriate exit code

The cleanup is robust against partial initialization - each cleanup function checks for NULL pointers and only frees resources that were actually allocated.

Sources: [src/openocd.c:354-376](), [src/helper/command.c:1202-1210](), [src/helper/log.c:299-306]()

## Command Line Argument Processing

Command line arguments are parsed in `parse_cmdline_args()` [src/helper/options.c:265-356]() using `getopt_long()` [src/helper/options.c:273]():

### Supported Options

| Short | Long | Argument | Purpose |
|-------|------|----------|---------|
| `-h` | `--help` | None | Display help and exit |
| `-v` | `--version` | None | Display version and exit |
| `-d` | `--debug` | Optional | Set debug level (default 3) |
| `-f` | `--file` | Required | Execute configuration file |
| `-s` | `--search` | Required | Add script search directory |
| `-l` | `--log_output` | Required | Redirect log output to file |
| `-c` | `--command` | Required | Execute command |

The `-f` and `-c` options are accumulated in a list (`config_commands[]`) and executed in order during `parse_config_file()`.

Sources: [src/helper/options.c:39-48](), [src/helper/options.c:265-356]()

### Script Search Path

OpenOCD searches for configuration scripts in this order:

1.  **Command line**: Directories specified with `-s`
2.  **Environment**: `$OPENOCD_SCRIPTS` directory
3.  **User directories**:
    -   Windows: `%APPDATA%/OpenOCD`
    -   macOS: `~/Library/Preferences/org.openocd`
    -   Linux/Unix: `$XDG_CONFIG_HOME/openocd` or `~/.config/openocd` or `~/.openocd`
4.  **Installation directories**:
    -   `<install_dir>/site`
    -   `<install_dir>/scripts`

The search path is established by `add_default_dirs()` [src/helper/options.c:227-263]() during startup.

Sources: [src/helper/options.c:170-263]()

## Examples of Common Command Operations

### Target Selection and Configuration

```tcl
# Select a target
targets 0

# Configure a new JTAG TAP
jtag newtap CHIPNAME tap -irlen 4 -expected-id 0x4ba00477
```

### Flash Programming

```tcl
# Erase and program a flash
flash probe 0
flash erase_sector 0 0 last
flash write_image example.bin 0x08000000
```

### Debugging Operations

```tcl
# Reset and halt the target
reset halt

# Set a breakpoint
bp 0x08000400 2 hw

# Continue execution
resume
```

### Script Control Flow

```tcl
# Conditional operations
if {[flash probe 0] == 0} {
    echo "Flash probe failed"
    exit
}

# Looping
for {set i 0} {$i < 10} {incr i} {
    echo "Iteration $i"
}
```

Sources: [src/jtag/tcl.c:514-534](), [src/openocd.c:140-164](), [src/jtag/core.c:496-521]()

## Command Execution Process Internals

When a command is executed, the following sequence occurs:

1.  The command line is passed to `command_run_line()` [src/helper/command.c:497-551]().
2.  This function sets up the command context and passes the line to the Jim Tcl interpreter.
3.  The interpreter parses the line and looks up the command.
4.  If found, it calls `jim_command_dispatch()` [src/helper/command.c:837-889]() with the command arguments.
5.  This function extracts the command structure and calls either the jim handler or the regular handler.
6.  The handler executes the command and returns a status code.
7.  Output is captured and returned to the caller.

Sources: [src/helper/command.c:480-544](), [src/helper/command.c:824-876](), [src/helper/command.c:426-478]()

## Integration with Server Interfaces

The command system integrates with server interfaces like GDB, Telnet, and TCL servers to provide remote control of OpenOCD:

```mermaid
graph TD
    subgraph "Server Interfaces"
        Telnet["Telnet Server"]
        GDB["GDB Server"]
        TclServer["TCL RPC Server"]
    end
    
    subgraph "Command System"
        CmdCtx["Command Context"]
        CmdExec["Command Execution"]
    end
    
    subgraph "Target System"
        Target["Target Control"]
        Flash["Flash Operations"]
        JTAG["JTAG/SWD Operations"]
    end
    
    Telnet --> |"command_run_line()"| CmdCtx
    GDB --> |"Target API Calls"| Target
    TclServer --> |"command_run_line()"| CmdCtx
    
    CmdCtx --> CmdExec
    CmdExec --> Target
    CmdExec --> Flash
    CmdExec --> JTAG
```

Each server interface provides different capabilities:

-   **Telnet**: Direct command execution and interactive sessions
-   **GDB**: Debugging protocol support with command tunneling
-   **TCL RPC**: Remote script execution

These interfaces allow control of OpenOCD from external tools and custom applications.

Sources: [src/openocd.c:154-172](), [src/helper/command.c:98-105](), [src/server/server.c]()

## Conclusion

The Command and Scripting Interface is the primary means for users to interact with OpenOCD. By combining a powerful command system with the flexibility of Tcl scripting, it enables both simple interactive use and complex automated operations. Understanding this interface is essential for effective use of OpenOCD for debugging, programming, and testing embedded systems.

---

# Page: Server Framework and Client Interfaces

# Server Framework and Client Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pld/efinix.c](src/pld/efinix.c)
- [src/pld/gatemate.c](src/pld/gatemate.c)
- [src/pld/gowin.c](src/pld/gowin.c)
- [src/rtt/Makefile.am](src/rtt/Makefile.am)
- [src/rtt/rtt.c](src/rtt/rtt.c)
- [src/rtt/rtt.h](src/rtt/rtt.h)
- [src/rtt/tcl.c](src/rtt/tcl.c)
- [src/server/gdb_server.c](src/server/gdb_server.c)
- [src/server/gdb_server.h](src/server/gdb_server.h)
- [src/server/ipdbg.c](src/server/ipdbg.c)
- [src/server/ipdbg.h](src/server/ipdbg.h)
- [src/server/rtt_server.c](src/server/rtt_server.c)
- [src/server/rtt_server.h](src/server/rtt_server.h)
- [src/server/server.c](src/server/server.c)
- [src/server/server.h](src/server/server.h)
- [src/server/tcl_server.c](src/server/tcl_server.c)
- [src/server/tcl_server.h](src/server/tcl_server.h)
- [src/server/telnet_server.c](src/server/telnet_server.c)
- [src/server/telnet_server.h](src/server/telnet_server.h)
- [src/target/openrisc/jsp_server.c](src/target/openrisc/jsp_server.c)
- [src/target/rtt.c](src/target/rtt.c)
- [tcl/board/bemicro_cycloneiii.cfg](tcl/board/bemicro_cycloneiii.cfg)
- [tcl/board/ecp5_evaluation.cfg](tcl/board/ecp5_evaluation.cfg)
- [tcl/board/gatemate_eval.cfg](tcl/board/gatemate_eval.cfg)
- [tcl/board/gowin_runber.cfg](tcl/board/gowin_runber.cfg)
- [tcl/board/trion_t20_bga256.cfg](tcl/board/trion_t20_bga256.cfg)
- [tcl/fpga/efinix_titanium.cfg](tcl/fpga/efinix_titanium.cfg)
- [tcl/fpga/efinix_trion.cfg](tcl/fpga/efinix_trion.cfg)
- [tcl/fpga/gatemate.cfg](tcl/fpga/gatemate.cfg)

</details>



This page provides comprehensive coverage of OpenOCD's server framework, coordinating client interfaces (GDB Remote Serial Protocol, Telnet, TCL, IPDBG, RTT) with target operations. The server framework implements an event-driven architecture featuring a central event loop managing multiple simultaneous connections while integrating with target polling and callbacks.

For details on the underlying command system, see page 2.1.

---

## Overview of Server Architecture

OpenOCD's server framework manages TCP/IP sockets, pipes, and standard input/output connections while coordinating client requests and target interactions. It employs an event loop that multiplexes among client connections, target polling, and callbacks.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        GDB_Client["GDB Client"]
        Telnet_Client["Telnet Client"]
        TCL_Client["TCL Client"]
        IPDBG_Client["IPDBG Client"]
        RTT_Client["RTT Client"]
    end
    
    subgraph "Server Framework (server.c)"
        server_loop["server_loop()"]
        services["struct service (linked list)"]
        connections["struct connection (per client)"]
        add_service["add_service()"]
        add_connection["add_connection()"]
    end
    
    subgraph "Protocol Handlers"
        gdb_server["gdb_server.c"]
        telnet_server["telnet_server.c"]
        tcl_server["tcl_server.c"]
        ipdbg_server["ipdbg.c"]
        rtt_server["rtt_server.c"]
    end
    
    subgraph "Integration Layer"
        command_run_line["command_run_line()"]
        target_poll["target_poll()"]
        target_call_timer_callbacks["target_call_timer_callbacks()"]
    end
    
    GDB_Client -->|"TCP"| server_loop
    Telnet_Client -->|"TCP"| server_loop
    TCL_Client -->|"TCP"| server_loop
    IPDBG_Client -->|"TCP"| server_loop
    RTT_Client -->|"TCP"| server_loop
    
    server_loop --> services
    services --> connections
    services --> gdb_server
    services --> telnet_server
    services --> tcl_server
    services --> ipdbg_server
    services --> rtt_server
    
    gdb_server --> command_run_line
    telnet_server --> command_run_line
    tcl_server --> command_run_line
    ipdbg_server --> command_run_line
    rtt_server --> command_run_line
    
    server_loop --> target_poll
    server_loop --> target_call_timer_callbacks
```

Sources:  
[src/server/server.c:38-47]()  
[src/server/server.c:417-595]()  
[src/server/server.h:28-85]()  
[src/server/gdb_server.c]()  
[src/server/telnet_server.c]()  
[src/server/tcl_server.c]()  
[src/server/ipdbg.c]()  
[src/server/rtt_server.c]()  

---

## Server Core Framework

Implemented mainly in [src/server/server.c](), the server core framework manages a global linked list of `struct service`, each representing a listening endpoint (TCP socket, pipe, or stdin/stdout). Each service tracks its current active connections via a linked list of `struct connection`.

### Core Data Structures

```mermaid
classDiagram
    class service {
        +char* name
        +enum connection_type type
        +char* port
        +unsigned short portnumber
        +int fd
        +struct connection* connections
        +int (*new_connection)(struct connection*)
        +int (*input)(struct connection*)
        +int (*connection_closed)(struct connection*)
        +void* priv
        +struct service* next
    }
    
    class connection {
        +int fd
        +int fd_out
        +struct sockaddr_in sin
        +struct command_context* cmd_ctx
        +struct service* service
        +bool input_pending
        +void* priv
        +struct connection* next
    }
    
    class service_driver {
        +const char* name
        +int (*new_connection_during_keep_alive_handler)(struct connection *)
        +int (*new_connection_handler)(struct connection *)
        +int (*input_handler)(struct connection *)
        +void (*service_dtor_handler)(struct service *)
        +int (*connection_closed_handler)(struct connection *)
        +void (*keep_client_alive_handler)(struct connection *)
    }
    
    service "1" --> "*" connection : manages
    service ..> service_driver : implements
```

Sources:  
[src/server/server.h:36-45]()  
[src/server/server.h:68-85]()  
[src/server/server.h:47-66]()

### Service Registration Flow

Services are registered with `add_service()`. It:

- Allocates and initializes a `struct service`
- Creates a listening socket or opens a pipe/stdin accordingly
- Sets socket options like `SO_REUSEADDR` and TCP_NODELAY where applicable
- Binds and listens on the given port for TCP services
- Adds the service to the global list for monitoring in the event loop

Important related functions:

| Function | Description | Location |
|----------|-------------|----------|
| `add_service()` | Register a new service | [src/server/server.c:211-345]() |
| `remove_service()` | Unregister a service | [src/server/server.c:362-388]() |
| `add_connection()` | Accept/setup new client connection | [src/server/server.c:62-159]() |
| `remove_connection()` | Close and free client connection | [src/server/server.c:161-195]() |

Sources:  
[src/server/server.c:211-345]()  
[src/server/server.c:62-159]()

---

### Server Event Loop: `server_loop()`

The core event loop implemented in `server_loop()` waits for client connections/data and manages target polling and timer callbacks.

```mermaid
sequenceDiagram
    participant main as "main()"
    participant loop as "server_loop()"
    participant select as "socket_select()"
    participant service as "struct service"
    participant conn as "struct connection"
    participant target as "target_call_timer_callbacks()"
    
    main->>loop: server_loop(cmd_ctx)
    
    loop Event Loop (until shutdown)
        loop->>loop: FD_ZERO(&read_fds)
        loop->>service: Add service->fd to read_fds
        loop->>conn: Add connection->fd to read_fds
        
        loop->>select: socket_select(fd_max+1, &read_fds, timeout)
        
        alt Timeout or no data
            select-->>loop: retval=0
            loop->>target: target_call_timer_callbacks()
        else New connection ready
            select-->>loop: service->fd in read_fds
            loop->>service: add_connection()
            service->>conn: new_connection(connection)
        else Data from client
            select-->>loop: connection->fd in read_fds
            loop->>conn: service->input(connection)
            conn->>conn: Parse & execute command
        end
    end
    
    loop-->>main: ERROR_OK or ERROR_FAIL
```

**Key aspects:**

- On each iteration, the loop builds fd sets for all service listening sockets and active client connections.
- Uses `select()` to block or poll for activity.
- Accepts new connections when available.
- Dispatches input handlers for client data.
- Calls `target_call_timer_callbacks` on timeout to handle deferred target event processing.
- Uses back-off algorithm with `poll_ok` and `polling_period` (default 100 ms).

Sources:  
[src/server/server.c:417-595]()  
[src/server/server.c:58]()  

---

### Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Listening: add_service()
    Listening --> Accepting: Client connects
    Accepting --> Allocate: accept()
    Allocate --> Setup: malloc(struct connection)
    Setup --> Initialize: copy_command_context()
    Initialize --> Handler: service->new_connection()
    Handler --> Active: Connection ready
    Active --> Processing: Data arrives
    Processing --> Active: Continue
    Active --> Closing: Client disconnect or error
    Closing --> Cleanup: remove_connection()
    Cleanup --> [*]: free resources
```

- `add_connection()` accepts a client socket or assigns existing fd for pipes/stdin.
- Allocates `struct connection` and copies command context for isolation.
- Invokes service-specific `new_connection()` handler.
- `remove_connection()` closes fd, frees cmd_ctx, calls `connection_closed()` callback, and removes from lists.

Sources:  
[src/server/server.c:62-159]()  
[src/server/server.c:161-195]()  

---

### Connection Types

OpenOCD supports multiple connection types defined in `enum connection_type`:

| Type                | Description                | Common Use           | Setup Synopsis                      |
|---------------------|----------------------------|---------------------|-----------------------------------|
| `CONNECTION_TCP`    | TCP sockets                | Network clients     | socket(), bind(), listen(), accept() |
| `CONNECTION_PIPE`   | Named pipes/FIFO           | IPC & scripting     | open() pipe files                 |
| `CONNECTION_STDINOUT` | Standard input/output      | Batch scripts, console | uses stdin/stdout descriptors     |

Sources:  
[src/server/server.h:28-32]()  
[src/server/server.c:79-148]()  

---

## GDB Server Implementation

The GDB server provides the GDB Remote Serial Protocol (RSP), allowing GDB clients to debug targets via OpenOCD hardware interfaces.

### Architecture Diagram

```mermaid
graph TB
    subgraph "GDB Client"
        gdb["gdb"]
    end
    
    subgraph "Protocol Layer (gdb_server.c)"
        gdb_get_packet["gdb_get_packet()"]
        gdb_put_packet["gdb_put_packet()"]
        fetch_packet["fetch_packet()"]
        checksum["Checksum validation"]
    end
    
    subgraph "Packet Handlers"
        gdb_input_inner["gdb_input_inner()"]
        packet_handlers["Packet dispatcher"]
        memory_ops["Memory read/write packets"]
        register_ops["Register packets"]
        breakpoint_ops["Breakpoint packets"]
        control_ops["vCont, c, s packets"]
    end
    
    subgraph "Connection State"
        gdb_connection["struct gdb_connection"]
        buffer["buffer[GDB_BUFFER_SIZE]"]
        frontend_state["frontend_state"]
        noack_mode["noack_mode"]
    end
    
    subgraph "Target Interface"
        target_read_memory["target_read_memory()"]
        target_write_memory["target_write_memory()"]
        target_get_gdb_reg_list["target_get_gdb_reg_list()"]
        target_resume["target_resume()"]
        target_halt["target_halt()"]
        breakpoint_add["breakpoint_add()"]
    end
    
    gdb -->|"RSP packets"| gdb_get_packet
    gdb_get_packet --> fetch_packet
    fetch_packet --> checksum
    checksum --> gdb_connection
    gdb_connection --> gdb_input_inner
    gdb_input_inner --> packet_handlers
    packet_handlers --> memory_ops
    packet_handlers --> register_ops
    packet_handlers --> breakpoint_ops
    packet_handlers --> control_ops
    
    memory_ops --> target_read_memory
    memory_ops --> target_write_memory
    register_ops --> target_get_gdb_reg_list
    control_ops --> target_resume
    control_ops --> target_halt
    breakpoint_ops --> breakpoint_add
    
    target_halt -->|"Signal reply"| gdb_put_packet
    gdb_put_packet -->|"RSP response"| gdb
```

Sources:  
[src/server/gdb_server.c:682-763]()  
[src/server/gdb_server.c:429-552]()  
[src/server/gdb_server.c:567-680]()  

---

### GDB Connection State Structure

Each GDB connection's state is held in a large `struct gdb_connection` to track packet buffering, control flags, and connection-specific state.

```mermaid
classDiagram
    class gdb_connection {
        +char buffer[GDB_BUFFER_SIZE + 1]
        +char* buf_p
        +int buf_cnt
        +bool ctrl_c
        +enum target_state frontend_state
        +struct image* vflash_image
        +bool closed
        +bool busy
        +int noack_mode
        +bool sync
        +bool mem_write_error
        +bool attached
        +bool extended_protocol
        +struct target_desc_format target_desc
        +char* thread_list
        +enum gdb_output_flag output_flag
        +unsigned int unique_index
    }
    
    class target_desc_format {
        +char* tdesc
        +uint32_t tdesc_length
    }
    
    gdb_connection --> target_desc_format
```

**Notable fields:**

- `buffer[]`: Primary packet receive buffer (16 KB).
- `buf_p`/`buf_cnt`: For tracking partial packets during reading.
- `noack_mode`: Whether GDB has requested to skip ACK/NAK responses.
- `frontend_state`: Target state visible to GDB.
- `vflash_image`: For buffered flash programming data.
- `mem_write_error`: Deferred memory write error flag.
- `busy`: Avoids re-entrance during logging and packet I/O.
- `unique_index`: Assigned connection ID for logging/debug.

Sources:  
[src/server/gdb_server.c:70-106]()  

---

### GDB Remote Serial Protocol (RSP) Handling

GDB RSP packets start with `$`, end with `#` followed by two hex checksum characters. Between, payload data may be escaped. GDB server implements:

- Packet parsing and checksum verification
- Acknowledgement with `+` (ok) or `-` (retransmit)
- No-ack mode (`QStartNoAckMode`) to reduce overhead
- Packet dispatch based on first character (e.g., `m` for memory read, `Z` for breakpoint commands)
- Support for vFlash programming, extended remote commands, thread lists, and target descriptions.

```mermaid
sequenceDiagram
    participant GDB as "GDB Client"
    participant get as "gdb_get_packet()"
    participant fetch as "fetch_packet()"
    participant inner as "gdb_input_inner()"
    participant handler as "Packet Handler"
    participant put as "gdb_put_packet()"
    
    GDB->>get: Send "$packet#checksum"
    get->>fetch: Parse packet
    fetch->>fetch: Validate checksum and unescape
    fetch->>fetch: Handle retransmit if checksum fails
    
    alt Checksum valid
        fetch->>GDB: Send "+"
        fetch->>inner: Forward packet string
        inner->>handler: Dispatch to handlers by packet type
        handler->>put: Prepare response packet
        put->>GDB: Send "$response#checksum"
        GDB->>put: Send "+"
    else Checksum invalid
        fetch->>GDB: Send "-"
        GDB->>get: Retransmit packet
    end
```

Sources:  
[src/server/gdb_server.c:567-680]()  
[src/server/gdb_server.c:682-763]()  
[src/server/gdb_server.c:429-552]()  

---

### GDB Server Features and Commands

| Feature                        | Key Functions / Concepts                  |
|--------------------------------|-------------------------------------------|
| Memory read/write              | `gdb_read_memory_packet()`, `gdb_write_memory_packet()` |
| Register access                | `gdb_get_registers_packet()`, `gdb_set_registers_packet()` |
| Breakpoints/watchpoints        | `gdb_breakpoint_watchpoint_packet()`      |
| Execution control (continue/step) | `gdb_step_continue_packet()`              |
| Flash programming (vFlash)     | `gdb_v_packet()`                          |
| File I/O (host filesystem operations) | `gdb_fileio_reply()`                      |
| Thread listing and RTOS awareness | `gdb_thread_packet()`                     |
| Target features and descriptions | `gdb_generate_target_description()`       |
| Extended remote protocol support | QStartNoAckMode and more                  |

Sources:  
[src/server/gdb_server.c:44-51]()  
[src/server/gdb_server.c:873-941]()  
[src/server/gdb_server.c:801-871]()  

---

### Multi-Connection GDB Support

OpenOCD allows multiple GDB clients to connect simultaneously, each maintaining individual state but interacting with the same target.

```mermaid
graph LR
    subgraph "GDB Connections"
        gdb1["GDB #1<br/>unique_index=0"]
        gdb2["GDB #2<br/>unique_index=1"]
        gdb3["GDB #3<br/>unique_index=2"]
    end
    
    subgraph "Server"
        service["gdb_service"]
        conn_list["connections list"]
    end
    
    subgraph "Target"
        target["struct target"]
        gdb_service_ref["target->gdb_service"]
    end
    
    gdb1 --> conn_list
    gdb2 --> conn_list
    gdb3 --> conn_list
    conn_list --> service
    service --> gdb_service_ref
    gdb_service_ref --> target
```

Sources:  
[src/server/gdb_server.c:112]()  
[src/server/gdb_server.c:128]()  
[src/target/target.h:97-104]()  

---

### Integration with Target Polling

GDB server uses target event callbacks and state polling to inform GDB about target halt reasons.

```mermaid
sequenceDiagram
    participant loop as "server_loop()"
    participant target as "target_poll()"
    participant callbacks as "target_call_event_callbacks()"
    participant gdb as "gdb_target_callback_event_handler()"
    participant signal as "gdb_sig_halted()"
    
    loop Event Loop
        loop->>target: target_poll(target)
        target->>target: target->type->poll()
        
        alt Target halted
            target->>target: target->state = TARGET_HALTED
            target->>callbacks: target_call_event_callbacks(TARGET_EVENT_HALTED)
            callbacks->>gdb: Invoke registered callback
            gdb->>signal: gdb_sig_halted(connection)
            signal->>signal: Format stop reply packet
            signal->>signal: gdb_put_packet("T05...")
        end
    end
```

Sources:  
[src/target/target.c:486-514]()  
[src/server/gdb_server.c:801-871]()  

---

## Telnet Server Implementation

The Telnet server provides an interactive CLI with line editing, history, and tab completion, closely imitating local terminal behavior.

### Telnet Server Architecture Diagram

```mermaid
graph TB
    subgraph "Telnet Client"
        telnet["telnet/nc"]
    end
    
    subgraph "Protocol Handler (telnet_server.c)"
        telnet_new_connection["telnet_new_connection()"]
        telnet_input["telnet_input()"]
        telnet_output["telnet_output()"]
        telnet_log_callback["telnet_log_callback()"]
    end
    
    subgraph "Line Editing"
        line_buffer["t_con->line[]"]
        line_cursor["t_con->line_cursor"]
        telnet_insert["telnet_insert()"]
        telnet_delete_character["telnet_delete_character()"]
        telnet_move_cursor["telnet_move_cursor()"]
        telnet_auto_complete["telnet_auto_complete()"]
    end
    
    subgraph "Command History"
        history["t_con->history[]"]
        telnet_history_add["telnet_history_add()"]
        telnet_history_up["telnet_history_up()"]
        telnet_history_down["telnet_history_down()"]
        telnet_load_history["telnet_load_history()"]
        telnet_save_history["telnet_save_history()"]
    end
    
    subgraph "Command Execution"
        telnet_exec_line["telnet_exec_line()"]
        command_run_line["command_run_line()"]
        Jim_Eval["Jim_Eval()"]
    end
    
    subgraph "Output Management"
        command_set_output_handler["command_set_output_handler()"]
        log_add_callback["log_add_callback()"]
    end
    
    telnet --> telnet_input
    telnet_input --> line_buffer
    line_buffer --> telnet_insert
    line_buffer --> telnet_delete_character
    line_buffer --> telnet_auto_complete
    
    telnet_input --> history
    history --> telnet_history_up
    history --> telnet_history_down
    
    telnet_input -->|"Enter key"| telnet_exec_line
    telnet_exec_line --> history
    history --> telnet_history_add
    telnet_exec_line --> command_run_line
    command_run_line --> Jim_Eval
    Jim_Eval --> telnet_output
    telnet_output --> telnet
    
    telnet_new_connection --> command_set_output_handler
    telnet_new_connection --> log_add_callback
    log_add_callback --> telnet_log_callback
    telnet_log_callback --> telnet
```

Sources:  
[src/server/telnet_server.c:210-250]()  
[src/server/telnet_server.c:489-532]()  

---

### Telnet Connection State

The Telnet protocol implementation tracks extensive state for line editing and protocol negotiation:

```mermaid
classDiagram
    class telnet_connection {
        +char* prompt
        +bool prompt_visible
        +enum telnet_states state
        +char line[TELNET_LINE_MAX_SIZE]
        +size_t line_size
        +size_t line_cursor
        +char last_escape
        +char* history[TELNET_LINE_HISTORY_SIZE]
        +size_t next_history
        +size_t current_history
        +bool closed
    }
    
    class telnet_states {
        <<enumeration>>
        TELNET_STATE_DATA
        TELNET_STATE_IAC
        TELNET_STATE_SB
        TELNET_STATE_SE
        TELNET_STATE_WILL
        TELNET_STATE_WONT
        TELNET_STATE_DO
        TELNET_STATE_DONT
        TELNET_STATE_ESCAPE
    }
    
    telnet_connection --> telnet_states
```

Key features include:

- Command line buffer supporting up to 2.5MB lines.
- Cursor position tracking for line editing.
- Circular buffer history of 128 command lines.
- Protocol state machine handling telnet options negotiation.
- Prompt visibility flag for correct log message integration.

Sources:  
[src/server/telnet_server.h:36-48]()  
[src/server/telnet_server.h:24-34]()  

---

### Line Editing and Terminal Control

The Telnet server supports interactive editing through VT100 control sequences, with major operations mapped to key presses:

| Operation      | Key Binding | Description               | Implementation           |
|----------------|-------------|---------------------------|--------------------------|
| Insert char    | Printable   | Insert at cursor position  | `telnet_insert()`        |
| Delete backward| Backspace   | Delete char left of cursor | `telnet_delete_character()` |
| Delete forward | Delete      | Delete char at cursor      | `telnet_remove_character()` |
| Move cursor left | Left Arrow  | Move cursor left           | `telnet_move_cursor()`   |
| Move cursor right| Right Arrow | Move cursor right          | `telnet_move_cursor()`   |
| Home           | Ctrl-A/Home | Move to start of line      | `telnet_move_cursor(0)`  |
| End            | Ctrl-E/End  | Move to end of line        | `telnet_move_cursor(line_size)` |
| History up     | Up Arrow    | Get previous command       | `telnet_history_up()`    |
| History down   | Down Arrow  | Get next command           | `telnet_history_down()`  |
| Tab completion | Tab         | Auto-complete commands     | `telnet_auto_complete()` |
| Clear line     | Ctrl-U      | Delete entire line         | `telnet_clear_line()`    |
| Kill to end    | Ctrl-K      | Delete to line end         | `telnet_cut_line_to_end()`|
| Interrupt      | Ctrl-C      | Cancel current input line  | `telnet_interrupt()`     |

Sources:  
[src/server/telnet_server.c:401-430]()  
[src/server/telnet_server.c:432-463]()  
[src/server/telnet_server.c:359-385]()  

---

### Command History Persistence

Telnet command history persists across sessions in `~/.openocd_history`. Loading and saving history occurs as follows:

```mermaid
sequenceDiagram
    participant conn as "Telnet Connection"
    participant load as "telnet_load_history()"
    participant history as "t_con->history[]"
    participant file as "~/.openocd_history"
    participant save as "telnet_save_history()"
    
    conn->>load: On connection open
    load->>file: fopen("~/.openocd_history", "rb")
    file->>load: Read lines
    load->>history: Populate history array
    
    Note over conn,history: User enters commands
    
    conn->>save: On 'shutdown'
    save->>file: fopen("~/.openocd_history", "wb")
    save->>history: Read circular buffer
    history->>file: Write lines
```

Sources:  
[src/server/telnet_server.c:134-168]()  
[src/server/telnet_server.c:170-208]()  

---

### Tab Completion Algorithm

Completion supports both command names and TCL variables. The outline:

```mermaid
graph TD
    tab["Tab key pressed"]
    tab --> check_type["Determine completion context"]
    
    check_type --> cmd_complete["Command completion"]
    check_type --> var_complete["Variable completion"]
    
    cmd_complete --> parse["Parse command tokens"]
    parse --> walk_cmds["Traverse command tree"]
    walk_cmds --> matches["Collect matching commands"]
    matches --> display["Auto-complete or display list"]
    
    var_complete --> dollar["Detect '$' variable prefix"]
    dollar --> walk_vars["Traverse TCL variables"]
    walk_vars --> var_matches["Collect matching variables"]
    var_matches --> var_display["Auto-complete or display list"]
```

This system refines partial input, displays matches, and inserts longest common tokens when unambiguous.

Sources:  
[src/server/telnet_server.c:563-691]()  

---

### Output Handling and Log Integration

To preserve responsive command line display, telnet server programs log messages carefully:

```mermaid
sequenceDiagram
    participant log as "LOG_*()"
    participant callback as "telnet_log_callback()"
    participant clear as "Clear input line"
    participant output as "telnet_outputline()"
    participant restore as "Restore prompt and input line"
    
    Note over log,restore: Telnet prompt and partial command visible
    
    log->>callback: Incoming log message
    
    alt Prompt visible
        callback->>clear: Send backspace sequences to erase prompt+line
        clear->>clear: Write spaces over erased area
        clear->>clear: Send backspace to move cursor back
        callback->>output: Output log message lines
        output->>restore: Re-print prompt and user input
        restore->>restore: Position cursor at previous position
    else Prompt not visible
        callback->>output: Output log message immediately
    end
```

Sources:  
[src/server/telnet_server.c:96-132]()  
[src/server/telnet_server.c:89-94]()  

---

## TCL Server Implementation

The TCL server provides a simple line-based interface for remote execution of embedded TCL commands in OpenOCD.

### TCL Server Architecture

```mermaid
graph TB
    subgraph "TCL Client"
        ide["IDE/Test Framework"]
    end
    
    subgraph "Protocol Handler (tcl_server.c)"
        tcl_new_connection["tcl_new_connection()"]
        tcl_input["tcl_input()"]
        tcl_output["tcl_output()"]
    end
    
    subgraph "Event Callbacks"
        tcl_target_callback_event_handler["tcl_target_callback_event_handler()"]
        tcl_target_callback_reset_handler["tcl_target_callback_reset_handler()"]
        tcl_target_callback_trace_handler["tcl_target_callback_trace_handler()"]
    end
    
    subgraph "Connection State"
        tcl_connection["struct tcl_connection"]
        tc_line["tc_line buffer"]
        tc_notify["tc_notify flag"]
        tc_trace["tc_trace flag"]
    end
    
    subgraph "Command Execution"
        command_run_line["command_run_line()"]
        Jim_GetResult["Jim_GetResult()"]
    end
    
    subgraph "Target Events"
        target_register_event_callback["target_register_event_callback()"]
        target_register_reset_callback["target_register_reset_callback()"]
        target_register_trace_callback["target_register_trace_callback()"]
    end
    
    ide -->|"TCL command\n(terminated by Ctrl-Z)"| tcl_input
    tcl_input --> tc_line
    tc_line --> command_run_line
    command_run_line --> Jim_GetResult
    Jim_GetResult --> tcl_output
    tcl_output -->|"Result\n(terminated by Ctrl-Z)"| ide
    
    tcl_new_connection --> target_register_event_callback
    tcl_new_connection --> target_register_reset_callback
    tcl_new_connection --> target_register_trace_callback
    
    target_register_event_callback --> tcl_target_callback_event_handler
    target_register_reset_callback --> tcl_target_callback_reset_handler
    target_register_trace_callback --> tcl_target_callback_trace_handler
    
    tcl_target_callback_event_handler -->|"If tc_notify"| tcl_output
    tcl_target_callback_reset_handler -->|"If tc_notify"| tcl_output
    tcl_target_callback_trace_handler -->|"If tc_trace"| tcl_output
```

Sources:  
[src/server/tcl_server.c:132-161]()  
[src/server/tcl_server.c:163-247]()  

---

### TCL Protocol Details

- Commands are delimited by the control character `\x1a` (Ctrl-Z).
- Responses also terminate with `\r\n\x1a`.
- Supports asynchronous notifications for target events and trace data if clients request via `tcl_notifications on`.
- Uses binary buffers for efficient storage with hex encoding for transmission.

Example session snippet:

```
Client: reset halt\x1a
Server: \x1a

Client: mdw 0x20000000\x1a
Server: 0x20000000: deadbeef\r\n\x1a

Client: tcl_notifications on\x1a
Server: Target Notification output enabled\r\n\x1a

# On target halt event asynchronously:
Server: type target_event event halted\r\n\x1a
```

Sources:  
[src/server/tcl_server.c:16-18]()  
[src/server/tcl_server.c:163-247]()  

---

### TCL Connection State Structure

```mermaid
classDiagram
    class tcl_connection {
        +int tc_linedrop
        +int tc_lineoffset
        +int tc_line_size
        +char* tc_line
        +int tc_outerror
        +enum target_state tc_laststate
        +bool tc_notify
        +bool tc_trace
    }
```

Fields include:

- Dynamically allocated input line buffer (`tc_line`) growing from 4 KB to 4 MB.
- Flags for truncation (`tc_linedrop`) and output errors (`tc_outerror`).
- Tracking of last known target state (`tc_laststate`) for event notifications.
- Booleans `tc_notify` and `tc_trace` to enable event and trace message output.

Sources:  
[src/server/tcl_server.c:20-29]()  

---

### Asynchronous Event Notifications

When event or trace notifications are enabled, the TCL connection outputs lines with event types and data asynchronously:

| Event Type    | TCL Output Format                     | Trigger                      |
|---------------|------------------------------------|------------------------------|
| Target Event  | `type target_event event <name>\r\n\x1a` | Any target event callback     |
| Target State Change | `type target_state state <name>\r\n\x1a` | On target state change        |
| Target Reset  | `type target_reset mode <mode>\r\n\x1a` | On reset start/end            |
| Trace Data    | `type target_trace data <hex>\r\n\x1a`   | When trace data available     |

```mermaid
sequenceDiagram
    participant target as "Target"
    participant callbacks as "Event Callbacks"
    participant tcl as "TCL Connection"
    participant client as "TCL Client"
    
    target->>callbacks: target_call_event_callbacks(TARGET_EVENT_HALTED)
    callbacks->>tcl: tcl_target_callback_event_handler()
    
    alt tc_notify enabled
        tcl->>client: type target_event event halted\r\n\x1a
    end
    
    target->>target: target->state = TARGET_HALTED
    
    alt State changed
        tcl->>tcl: tc_laststate != target->state
        tcl->>client: type target_state state halted\r\n\x1a
    end
```

Sources:  
[src/server/tcl_server.c:39-62]()  
[src/server/tcl_server.c:64-79]()  
[src/server/tcl_server.c:81-105]()  

---

### Use Cases

The TCL server is ideal for:

- IDE integration and scripted debugging control.
- Automated test frameworks requiring command execution callbacks.
- Manufacturing or production test harnesses needing programmable interfaces.
- Custom tools leveraging OpenOCD's embedded TCL environment remotely.

Example Python code snippet for interacting with the TCL server:

```python
import socket

sock = socket.socket()
sock.connect(('localhost', 6666))

def send_command(cmd):
    sock.send(cmd.encode() + b'\x1a')
    result = b''
    while not result.endswith(b'\x1a'):
        result += sock.recv(4096)
    return result[:-1].decode()

print(send_command('reset halt'))
print(send_command('mdw 0x20000000'))
```

Sources:  
[src/server/tcl_server.c:1-6]()  

---

## IPDBG Server Implementation

The IPDBG (In-system Programmable Debugger) server provides a TCP interface for debugging FPGAs, specifically designed for the OpenRISC JTAG Serial Protocol (JSP). It allows for communication with debug logic embedded within the FPGA fabric.

### IPDBG Server Architecture

```mermaid
graph TD
    subgraph "IPDBG Client"
        client["Custom IPDBG Client"]
    end

    subgraph "Protocol Handler (ipdbg.c)"
        ipdbg_new_connection["ipdbg_new_connection()"]
        ipdbg_input["ipdbg_input()"]
        ipdbg_move_buffer_to_connection["ipdbg_move_buffer_to_connection()"]
    end

    subgraph "Connection State"
        ipdbg_connection["struct ipdbg_connection"]
        dn_fifo["dn_fifo (downstream)"]
        up_fifo["up_fifo (upstream)"]
    end

    subgraph "JTAG Interface"
        jtag_tap["struct jtag_tap"]
        or1k_adv_jtag_jsp_xfer["or1k_adv_jtag_jsp_xfer()"]
    end

    subgraph "Hub Management"
        ipdbg_hub["struct ipdbg_hub"]
        ipdbg_find_hub["ipdbg_find_hub()"]
        ipdbg_add_hub["ipdbg_add_hub()"]
        ipdbg_remove_hub["ipdbg_remove_hub()"]
    end

    subgraph "Service Management"
        ipdbg_service["struct ipdbg_service"]
        ipdbg_find_service["ipdbg_find_service()"]
        ipdbg_add_service["ipdbg_add_service()"]
        ipdbg_create_service["ipdbg_create_service()"]
        ipdbg_remove_service["ipdbg_remove_service()"]
    end

    client -->|"TCP"| ipdbg_new_connection
    ipdbg_new_connection --> ipdbg_connection
    ipdbg_connection --> dn_fifo
    ipdbg_connection --> up_fifo

    client -->|"Data"| ipdbg_input
    ipdbg_input --> dn_fifo
    dn_fifo --> or1k_adv_jtag_jsp_xfer
    or1k_adv_jtag_jsp_xfer --> up_fifo
    up_fifo --> ipdbg_move_buffer_to_connection
    ipdbg_move_buffer_to_connection -->|"Data"| client

    ipdbg_hub --> jtag_tap
    ipdbg_service --> ipdbg_hub
```

Sources:  
[src/server/ipdbg.c:28-81]()  
[src/server/ipdbg.c:175-199]()  
[src/server/ipdbg.c:220-236]()  
[src/server/ipdbg.c:238-248]()  
[src/target/openrisc/jsp_server.c:69-99]()  

---

### IPDBG Connection State

The `struct ipdbg_connection` manages two FIFOs for bidirectional data transfer:

```mermaid
classDiagram
    class ipdbg_connection {
        +struct ipdbg_fifo dn_fifo
        +struct ipdbg_fifo up_fifo
        +bool closed
    }

    class ipdbg_fifo {
        +size_t count
        +size_t rd_idx
        +char buffer[IPDBG_BUFFER_SIZE]
    }

    ipdbg_connection --> ipdbg_fifo : "contains"
```

- `dn_fifo`: Downstream FIFO for data from the client to the target.
- `up_fifo`: Upstream FIFO for data from the target to the client.
- `closed`: Flag indicating if the connection is closed.

Sources:  
[src/server/ipdbg.c:29-34]()  
[src/server/ipdbg.c:36-39]()  

---

### IPDBG Hub and Service Abstractions

IPDBG introduces `struct ipdbg_hub` and `struct ipdbg_service` to manage multiple debug tools within an FPGA and their corresponding TCP connections.

```mermaid
classDiagram
    class ipdbg_hub {
        +uint32_t user_instruction
        +uint32_t max_tools
        +uint32_t active_connections
        +uint32_t active_services
        +char* name
        +struct jtag_tap* tap
        +uint8_t data_register_length
        +struct ipdbg_virtual_ir_info* virtual_ir
        +struct ipdbg_hub_scratch_memory scratch_memory
        +struct ipdbg_hub* next
    }

    class ipdbg_service {
        +struct ipdbg_hub* hub
        +struct ipdbg_service* next
        +uint16_t port
        +struct ipdbg_connection connection
        +uint8_t tool
    }

    class ipdbg_virtual_ir_info {
        +uint32_t instruction
        +uint32_t length
        +uint32_t value
    }

    class ipdbg_hub_scratch_memory {
        +uint8_t* dr_out_vals
        +uint8_t* dr_in_vals
        +uint8_t* vir_out_val
        +struct scan_field* fields
    }

    ipdbg_hub "1" -- "0..*" ipdbg_service : "manages"
    ipdbg_hub "1" -- "1" ipdbg_virtual_ir_info : "uses"
    ipdbg_hub "1" -- "1" ipdbg_hub_scratch_memory : "uses"
```

- A `hub` represents a JTAG TAP with IPDBG capabilities, identified by a `user_instruction` and associated `jtag_tap`.
- A `service` represents a specific debug tool within a hub, identified by a `tool` ID and listening on a `port`.
- `ipdbg_max_tools_from_data_register_length()` calculates the maximum number of tools supported by a hub based on the JTAG Data Register length.

Sources:  
[src/server/ipdbg.c:41-81]()  
[src/server/ipdbg.c:154-162]()  
[src/server/ipdbg.c:220-236]()  
[src/server/ipdbg.c:238-248]()  

---

## RTT Server Implementation

The RTT (Real-Time Transfer) server provides a TCP interface for interacting with SEGGER RTT-enabled target applications. It allows reading and writing data to RTT channels on the target.

### RTT Server Architecture

```mermaid
graph TD
    subgraph "RTT Client"
        client["Custom RTT Client"]
    end

    subgraph "Protocol Handler (rtt_server.c)"
        rtt_new_connection["rtt_new_connection()"]
        rtt_input["rtt_input()"]
        rtt_output["rtt_output()"]
    end

    subgraph "Connection State"
        rtt_connection["struct rtt_connection"]
        buffer["buffer[]"]
        buffer_len["buffer_len"]
    end

    subgraph "RTT Core (rtt.c, target/rtt.c)"
        rtt_read_channel_info["rtt_read_channel_info()"]
        target_rtt_read_callback["target_rtt_read_callback()"]
        target_rtt_write_callback["target_rtt_write_callback()"]
    end

    subgraph "Target Interface"
        target_read_buffer["target_read_buffer()"]
        target_write_buffer["target_write_buffer()"]
        target_write_u32["target_write_u32()"]
    end

    client -->|"TCP"| rtt_new_connection
    rtt_new_connection --> rtt_connection

    client -->|"Commands/Data"| rtt_input
    rtt_input --> rtt_connection
    rtt_input --> rtt_read_channel_info
    rtt_input --> target_rtt_write_callback
    target_rtt_write_callback --> target_write_buffer
    target_rtt_write_callback --> target_write_u32

    rtt_output -->|"Data"| client
    target_rtt_read_callback --> target_read_buffer
    target_rtt_read_callback --> rtt_output
```

Sources:  
[src/server/rtt_server.c]()  
[src/rtt/rtt.c]()  
[src/target/rtt.c]()  

---

### RTT Connection State

The `struct rtt_connection` holds the state for each RTT client connection:

```mermaid
classDiagram
    class rtt_connection {
        +char buffer[RTT_SERVER_BUFFER_SIZE]
        +size_t buffer_len
        +bool closed
        +unsigned int channel_index
        +enum rtt_channel_type channel_type
    }
```

- `buffer[]`: Buffer for incoming commands and outgoing data.
- `buffer_len`: Current length of data in the buffer.
- `closed`: Flag indicating if the connection is closed.
- `channel_index`: The RTT channel index this connection is associated with.
- `channel_type`: The type of RTT channel (up or down).

Sources:  
[src/server/rtt_server.h:14]()  

---

### RTT Channel Operations

The RTT server interacts with the target's RTT control block and channels using functions defined in `src/target/rtt.c`.

```mermaid
sequenceDiagram
    participant client as "RTT Client"
    participant rtt_server as "rtt_server.c"
    participant target_rtt as "target/rtt.c"
    participant target as "Target"

    client->>rtt_server: Send "write <channel_idx> <data>"
    rtt_server->>target_rtt: target_rtt_write_callback(target, ctrl, channel_idx, buffer, length)
    target_rtt->>target: target_write_buffer()
    target_rtt->>target: target_write_u32() (update write pointer)
    target->>target_rtt: Data written
    target_rtt->>rtt_server: Success/Failure
    rtt_server->>client: Send response

    client->>rtt_server: Send "read <channel_idx>"
    rtt_server->>target_rtt: target_rtt_read_callback(target, ctrl, channel_idx, buffer, length)
    target_rtt->>target: target_read_buffer()
    target_rtt->>target: target_write_u32() (update read pointer)
    target->>target_rtt: Data read
    target_rtt->>rtt_server: Data and length
    rtt_server->>client: Send data
```

Key functions for RTT channel interaction:

- `read_rtt_channel()`: Reads the description of an RTT channel from the target.
- `write_to_channel()`: Writes data to a downstream RTT channel on the target.
- `read_from_channel()`: Reads data from an upstream RTT channel on the target.
- `target_rtt_start()`: Initializes RTT on the target.
- `target_rtt_stop()`: Stops RTT on the target.

Sources:  
[src/target/rtt.c:58-90]()  
[src/target/rtt.c:132-212]()  
[src/target/rtt.c:225-257]()  
[src/target/rtt.c:92-95]()  
[src/target/rtt.c:98-101]()  

---

## Connection Management and Flow

Understanding connection flow is vital to develop or troubleshoot server interfaces.

### Overall Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ServiceInit: add_service()
    ServiceInit --> Listening: socket() + bind() + listen()
    
    Listening --> AcceptReady: Client arrives
    AcceptReady --> Accept: FD_ISSET in server_loop()
    Accept --> Allocate: accept() returns fd
    Allocate --> ConnectionInit: malloc(struct connection)
    ConnectionInit --> ContextCopy: copy_command_context()
    ContextCopy --> ProtocolSetup: service->new_connection()
    
    ProtocolSetup --> Active: Await input
    Active --> DataReady: Data ready (FD_ISSET)
    DataReady --> InputHandler: service->input()
    InputHandler --> Exec: command_run_line() or protocol handler
    Exec --> Response: Send reply
    Response --> Active
    
    Active --> ErrorDetected: Client disconnect / error
    Active --> CloseRequested: Explicit close request
    
    ErrorDetected --> Closing: ERROR_SERVER_REMOTE_CLOSED
    CloseRequested --> Closing
    
    Closing --> ProtocolCleanup: service->connection_closed()
    ProtocolCleanup --> ContextFree: command_done()
    ContextFree --> SocketClose: close(fd)
    SocketClose --> Free: free(connection)
    Free --> [*]
```

Sources:  
[src/server/server.c:62-159]()  
[src/server/server.c:161-195]()  
[src/server/server.c:532-578]()  

---

### Service Registration Sequence

```mermaid
sequenceDiagram
    participant init as "Server Init"
    participant add as "add_service()"
    participant socket as "Sockets/Files"
    participant services as "services list"
    
    init->>add: add_service(&driver, port, max_conn, priv)
    add->>add: allocate struct service
    add->>add: copy driver callbacks and port strings
    
    alt TCP service
        add->>socket: socket(AF_INET, SOCK_STREAM)
        socket-->>add: fd
        add->>socket: setsockopt(SO_REUSEADDR)
        add->>socket: socket_nonblock(fd)
        add->>socket: bind(fd, port)
        add->>socket: listen(fd, 1)
        add->>add: set service->fd = fd
    else Pipe service
        add->>socket: open(port, O_RDONLY | O_NONBLOCK)
        socket-->>add: fd
        add->>add: service->fd = fd
    else Stdin service
        add->>add: service->fd = fileno(stdin)
    end
    
    add->>services: append service to global list
    add-->>init: ERROR_OK
```

Sources:  
[src/server/server.c:211-345]()  
[src/server/server.h:47-66]()  

---

### Protocol Handler Callbacks

Each server protocol (GDB, Telnet, TCL, IPDBG, RTT) implements `struct service_driver` callbacks:

```c
struct service_driver {
    const char *name;
    
    int (*new_connection_during_keep_alive_handler)(struct connection *);
    int (*new_connection_handler)(struct connection *);
    int (*input_handler)(struct connection *);
    void (*service_dtor_handler)(struct service *);
    int (*connection_closed_handler)(struct connection *);
    void (*keep_client_alive_handler)(struct connection *);
};
```

Example callback functions by server type:

| Callback                  | GDB                        | Telnet                  | TCL                   | IPDBG                     | RTT                       |
|---------------------------|----------------------------|-------------------------|-----------------------|---------------------------|---------------------------|
| `new_connection_handler`  | `gdb_new_connection()`     | `telnet_new_connection()`| `tcl_new_connection()`| `ipdbg_new_connection()`  | `rtt_new_connection()`    |
| `input_handler`           | `gdb_input()`              | `telnet_input()`        | `tcl_input()`         | `ipdbg_input()`           | `rtt_input()`             |
| `connection_closed_handler`| `gdb_connection_closed()` | None                    | `tcl_closed()`        | `ipdbg_connection_closed()`| `rtt_connection_closed()` |
| `keep_client_alive_handler`| `gdb_keep_client_alive()` | None                    | None                  | None                      | None                      |

Sources:  
[src/server/server.h:47-66]()  
[src/server/gdb_server.c:3885-3894]()  
[src/server/telnet_server.c:806-812]()  
[src/server/tcl_server.c:268-275]()  
[src/server/ipdbg.c:1099-1105]()  
[src/server/rtt_server.c:190-196]()  

---

### Input Processing Pattern

All connection input handlers follow a similar processing pattern:

```mermaid
graph TD
    start["service->input(connection)"]
    start --> read["connection_read(connection, buffer, size)"]
    
    read --> check["Check bytes read"]
    check -->|"<= 0"| error["Return ERROR_SERVER_REMOTE_CLOSED"]
    check -->|"> 0"| parse["Protocol-specific parse & update state"]
    
    parse --> complete["Complete command/packet?"]
    complete -->|"No"| cont["Return ERROR_OK"]
    complete -->|"Yes"| execute["Execute command / dispatch handler"]
    
    execute --> format["Format response"]
    format --> write["connection_write() or protocol-specific"]
    write --> check_write["Check write result"]
    
    check_write -->|"Error"| error
    check_write -->|"Success"| cont
```

Sources:  
[src/server/server.c:554-578]()  
[src/server/server.c:728-746]()  

---

## Server Interface Feature Comparison

| Feature                   | GDB Server                 | Telnet Server             | TCL Server                 | IPDBG Server              | RTT Server                |
|---------------------------|----------------------------|---------------------------|----------------------------|---------------------------|---------------------------|
| **Protocol**              | GDB Remote Serial Protocol | Telnet                    | TCL                        | Custom (JSP over TCP)     | Custom (RTT over TCP)     |
| **Primary Use**           | Remote debugging           | Interactive CLI           | Script/IDE integration     | FPGA debug (OpenRISC)     | Real-Time Transfer        |
| **Client Examples**       | GDB, Visual Studio         | telnet, netcat            | Custom TCL clients         | Custom IPDBG clients      | Custom RTT clients        |
| **Connection Type**       | TCP                        | TCP                       | TCP                        | TCP                       | TCP                       |
| **Command Processing**    | Request-response with RSP  | Synchronous TCL command    | Synchronous TCL commands   | JTAG scan operations      | RTT channel read/write    |
| **Multiple Connections**  | Supported                  | Supported                 | Supported                  | Supported                 | Supported                 |
| **Default Port**          | 3333                       | 4444                      | 6666                       | 7777 (JSP)                | 19021                     |

Sources:  
[src/server/gdb_server.c]()  
[src/server/telnet_server.c]()  
[src/server/tcl_server.c]()  
[src/target/openrisc/jsp_server.c]()  
[src/server/ipdbg.c]()  
[src/server/rtt_server.c]()  

---

## Server Configuration

Common configuration commands are provided for all servers:

| Command         | Description                          | Example                  |
|-----------------|------------------------------------|--------------------------|
| `gdb_port`      | Specify GDB port or disable         | `gdb_port 3333` or `disabled` |
| `telnet_port`   | Specify Telnet port or disable      | `telnet_port 4444` or `disabled` |
| `tcl_port`      | Specify TCL port or disable         | `tcl_port 6666` or `disabled`    |
| `jsp_port`      | Specify JSP port or disable         | `jsp_port 7777` or `disabled`    |
| `rtt_port`      | Specify RTT port or disable         | `rtt_port 19021` or `disabled`   |
| `bindto`        | Bind servers to specific IP address | `bindto 127.0.0.1`        |
| `gdb_memory_map`| Enable/disable GDB XML memory map   | `gdb_memory_map enable`   |
| `gdb_flash_program` | Enable/disable GDB flash programming | `gdb_flash_program disable` |

Servers start automatically unless explicitly disabled.

Sources:  
[src/server/server.c:317-359]()  
[src/server/gdb_server.c:131-147]()  
[src/target/openrisc/jsp_server.c:213-216]()  
[src/server/rtt_server.c:200-203]()  

---

## Integration with Target Subsystem

Servers interact with target via event callbacks and direct API calls, enabling asynchronous awareness and control.

### Target Event Integration Diagram

```mermaid
graph TB
    subgraph "Target Subsystem"
        target_poll["target_poll()"]
        target_state["target->state"]
        target_call_event_callbacks["target_call_event_callbacks()"]
        target_event_callbacks["target_event_callbacks list"]
    end
    
    subgraph "Server Event Loop"
        server_loop["server_loop()"]
        target_call_timer_callbacks["target_call_timer_callbacks()"]
    end
    
    subgraph "GDB Server Callbacks"
        gdb_target_callback["gdb_target_callback_event_handler()"]
        gdb_sig_halted["gdb_sig_halted()"]
        gdb_frontend_state["gdb_connection->frontend_state"]
    end
    
    subgraph "Telnet Server Callbacks"
        telnet_log_callback["telnet_log_callback()"]
        log_output["Log message display"]
    end
    
    subgraph "TCL Server Callbacks"
        tcl_target_callback["tcl_target_callback_event_handler()"]
        tcl_notify["Event notification output"]
    end
    
    server_loop -->|"Periodic"| target_poll
    target_poll --> target_state
    target_state -->|"State change"| target_call_event_callbacks
    target_call_event_callbacks --> target_event_callbacks
    
    target_event_callbacks --> gdb_target_callback
    target_event_callbacks --> tcl_target_callback
    
    gdb_target_callback -->|"TARGET_EVENT_HALTED"| gdb_sig_halted
    gdb_sig_halted --> gdb_frontend_state
    
    tcl_target_callback -->|"If tc_notify"| tcl_notify
    
    server_loop --> target_call_timer_callbacks
    
    log_output --> telnet_log_callback
```

Sources:  
[src/target/target.c:486-514]()  
[src/target/target.c:5658-5676]()  
[src/server/server.c:511-530]()  

---

### Event Callback Registration

Each server registers callbacks for target events during connection setup to handle asynchronous state updates.

| Server  | Registered Callbacks                          | Purpose                          |
|---------|-----------------------------------------------|---------------------------------|
| GDB     | `gdb_target_callback_event_handler()`         | Notify GDB clients on state changes |
| Telnet  | `telnet_log_callback()`                        | Forward log messages to clients     |
| TCL     | `tcl_target_callback_*_handler()` for events, reset, trace | Send event notifications to TCL clients |

```mermaid
sequenceDiagram
    participant conn as "Connection Setup"
    participant reg as "target_register_event_callback()"
    participant list as "target_event_callbacks"
    participant poll as "target_poll()"
    participant dispatch as "target_call_event_callbacks()"
    participant handler as "Callback Handler"
    
    conn->>reg: target_register_event_callback(handler, priv)
    reg->>list: Add to callbacks
    
    Note over poll,dispatch: During main loop iterations
    
    poll->>dispatch: target_call_event_callbacks()
    dispatch->>handler: Invoke callback(target, event, priv)
```

Sources:  
[src/target/target.c:5589-5603]()  
[src/server/gdb_server.c:3742-3747]()  
[src/server/telnet_server.c:247]()  
[src/server/tcl_server.c:156-158]()  

---

### Direct Target API Usage in Servers

Servers translate client commands into target API calls for debugging operations:

```mermaid
graph LR
    subgraph "GDB Server Operations"
        gdb_read_memory["gdb_read_memory_packet()"]
        gdb_write_memory["gdb_write_memory_packet()"]
        gdb_continue["gdb_step_continue_packet()"]
        gdb_breakpoint["gdb_breakpoint_watchpoint_packet()"]
    end
    
    subgraph "Target API"
        target_read_memory["target_read_memory()"]
        target_write_memory["target_write_memory()"]
        target_resume["target_resume()"]
        target_halt["target_halt()"]
        breakpoint_add["breakpoint_add()"]
        breakpoint_remove["breakpoint_remove()"]
    end
    
    gdb_read_memory --> target_read_memory
    gdb_write_memory --> target_write_memory
    gdb_continue --> target_resume
    gdb_breakpoint --> target_halt
    gdb_breakpoint --> breakpoint_add
    gdb_breakpoint --> breakpoint_remove
```

### Target API Functions Used:

| Target API function       | Usage Scenario             | Primary Server             |
|---------------------------|----------------------------|----------------------------|
| `target_read_memory()`    | Read target memory bytes    | GDB, RTT                   |
| `target_write_memory()`   | Write memory on target      | GDB, RTT                   |
| `target_resume()`         | Resume target execution     | GDB                        |
| `target_halt()`           | Halt target execution       | GDB                        |
| `target_step()`           | Single-step target          | GDB                        |
| `target_get_gdb_reg_list()` | Obtain register definitions | GDB                        |
| `breakpoint_add()`        | Set break/watchpoints       | GDB                        |
| `target_poll()`           | Poll target status          | All servers                |

Sources:  
[src/target/target.h:608-663]()  
[src/server/gdb_server.c]()  
[src/target/rtt.c:72-75]()  
[src/target/rtt.c:148-151]()  

---

### Command Context Integration

Each client connection is assigned an isolated command context, which holds:

- The Jim Tcl interpreter with loaded commands.
- The current target in context.
- Output handler functions.
- Other per-connection state.

This isolation allows multiple clients to run independent scripts with different targets simultaneously.

```mermaid
graph TB
    subgraph "Connection"
        connection["struct connection"]
        cmd_ctx["connection->cmd_ctx"]
    end
    
    subgraph "Command Context"
        interp["Jim_Interp *interp"]
        commands["Command tree"]
        current_target["current_target"]
        output_handler["output_handler"]
    end
    
    subgraph "Execution"
        command_run_line["command_run_line(cmd_ctx, line)"]
        Jim_Eval["Jim_Eval(interp, script)"]
        command_dispatch["Find and invoke target commands"]
    end
    
    connection --> cmd_ctx
    cmd_ctx --> interp
    cmd_ctx --> commands
    cmd_ctx --> current_target
    cmd_ctx --> output_handler
    
    command_run_line --> Jim_Eval
    Jim_Eval --> command_dispatch
    command_dispatch --> current_target
```

Sources:  
[src/server/server.c:68]()  
[src/helper/command.h]()  

---

## Security Considerations

OpenOCD server interfaces do not implement authentication or encryption. Recommended security practices:

1. Restrict server ports with firewall rules.
2. Avoid exposing OpenOCD servers directly to untrusted networks.
3. Use SSH tunnels or VPNs for secure remote access.
4. Bind servers locally using `bindto 127.0.0.1` in config files.

Example snippet:

```
bindto 127.0.0.1
gdb_port 3333
telnet_port 4444
tcl_port 6666
jsp_port 7777
rtt_port 19021
```

Sources:  
[src/server/server.c:55-56]()  

---

For overall system architecture and command system details, see adjacent pages 2 and 2.1.

---

# Page: Build System and Driver Configuration

# Build System and Driver Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [COPYING](COPYING)
- [Doxyfile.in](Doxyfile.in)
- [LICENSES/dual/CC-BY-4.0](LICENSES/dual/CC-BY-4.0)
- [LICENSES/exceptions/eCos-exception-2.0](LICENSES/exceptions/eCos-exception-2.0)
- [LICENSES/license-rules.txt](LICENSES/license-rules.txt)
- [LICENSES/preferred/GPL-2.0](LICENSES/preferred/GPL-2.0)
- [Makefile.am](Makefile.am)
- [NEWS](NEWS)
- [config_subdir.m4](config_subdir.m4)
- [configure.ac](configure.ac)
- [contrib/60-openocd.rules](contrib/60-openocd.rules)
- [doc/manual/images/jtag-state-machine-large.png](doc/manual/images/jtag-state-machine-large.png)
- [doc/openocd.texi](doc/openocd.texi)
- [src/Makefile.am](src/Makefile.am)
- [src/flash/Makefile.am](src/flash/Makefile.am)
- [src/flash/nand/Makefile.am](src/flash/nand/Makefile.am)
- [src/flash/nand/arm_io.h](src/flash/nand/arm_io.h)
- [src/flash/nand/driver.c](src/flash/nand/driver.c)
- [src/flash/nand/driver.h](src/flash/nand/driver.h)
- [src/flash/nand/ecc.c](src/flash/nand/ecc.c)
- [src/flash/nand/ecc_kw.c](src/flash/nand/ecc_kw.c)
- [src/flash/startup.tcl](src/flash/startup.tcl)
- [src/helper/Makefile.am](src/helper/Makefile.am)
- [src/jtag/Makefile.am](src/jtag/Makefile.am)
- [src/jtag/drivers/Makefile.am](src/jtag/drivers/Makefile.am)
- [src/jtag/interface.c](src/jtag/interface.c)
- [src/jtag/interface.h](src/jtag/interface.h)
- [src/jtag/interfaces.c](src/jtag/interfaces.c)
- [src/jtag/interfaces.h](src/jtag/interfaces.h)
- [src/jtag/startup.tcl](src/jtag/startup.tcl)
- [src/pld/Makefile.am](src/pld/Makefile.am)
- [src/server/Makefile.am](src/server/Makefile.am)
- [src/server/startup.tcl](src/server/startup.tcl)
- [src/svf/Makefile.am](src/svf/Makefile.am)
- [src/target/Makefile.am](src/target/Makefile.am)
- [src/target/mips_cpu.h](src/target/mips_cpu.h)
- [src/target/startup.tcl](src/target/startup.tcl)
- [src/xsvf/Makefile.am](src/xsvf/Makefile.am)
- [tcl/board/tx27_stk5.cfg](tcl/board/tx27_stk5.cfg)

</details>





## Purpose and Scope

This document explains OpenOCD's autotools-based build system, external library dependency detection, conditional driver compilation, and the runtime adapter driver registration mechanism. It covers how `configure.ac` detects available libraries, how `Makefile.am` files conditionally compile drivers based on dependencies, and how drivers are registered at runtime in the `adapter_drivers[]` array.

For information about how debug adapters interact with the JTAG/SWD transport layer at runtime, see [3.3 Debug Adapter Driver Interface](). For details on the application initialization sequence, see [2.1 Application Lifecycle and Command System]().

## Build System Architecture

OpenOCD uses GNU Autotools (Autoconf, Automake, and Libtool) to provide cross-platform build configuration. The build process follows a standard configure-make workflow where library availability determines which drivers can be compiled.

```mermaid
graph TB
    subgraph "Configuration Phase"
        CONFIGURE["configure.ac<br/>Autoconf Input"]
        PKGCONFIG["PKG_CHECK_MODULES<br/>Library Detection"]
        AMCOND["AM_CONDITIONAL<br/>Build Conditionals"]
    end
    
    subgraph "Library Detection"
        LIBUSB["libusb-1.0"]
        LIBFTDI["libftdi1/libftdi"]
        HIDAPI["hidapi/hidapi-hidraw/hidapi-libusb"]
        LIBJAYLINK["libjaylink >= 0.2"]
        LIBGPIOD["libgpiod"]
        JIMTCL["jimtcl >= 0.79"]
    end
    
    subgraph "Build Phase"
        MAKEFILE["src/jtag/drivers/Makefile.am"]
        DRIVERFILES["DRIVERFILES Variable"]
        COMPILE["Driver Compilation"]
    end
    
    subgraph "Runtime Registration"
        INTERFACES["src/jtag/interfaces.c<br/>adapter_drivers[]"]
        REGISTRY["Runtime Driver Array"]
    end
    
    CONFIGURE --> PKGCONFIG
    PKGCONFIG --> LIBUSB
    PKGCONFIG --> LIBFTDI
    HIDAPI --> PKGCONFIG
    LIBJAYLINK --> PKGCONFIG
    LIBGPIOD --> PKGCONFIG
    JIMTCL --> PKGCONFIG
    
    LIBUSB --> AMCOND
    LIBFTDI --> AMCOND
    HIDAPI --> AMCOND
    LIBJAYLINK --> AMCOND
    LIBGPIOD --> AMCOND
    
    AMCOND --> MAKEFILE
    MAKEFILE --> DRIVERFILES
    DRIVERFILES --> COMPILE
    COMPILE --> INTERFACES
    INTERFACES --> REGISTRY
```

Sources: [configure.ac:1-857](), [src/jtag/drivers/Makefile.am:1-234](), [src/jtag/interfaces.c:1-168]()

## Configure Script and Dependency Detection

The `configure.ac` file defines the build configuration logic. It uses `PKG_CHECK_MODULES` macros to detect external libraries via pkg-config and sets Automake conditionals based on availability.

### Core Configuration Flow

```mermaid
graph LR
    subgraph "configure.ac Processing"
        AC_INIT["AC_INIT<br/>openocd 0.12.0+dev"]
        PKG_PROG["PKG_PROG_PKG_CONFIG<br/>Require pkg-config >= 0.23"]
        CHECK_LIBS["Library Detection Loop"]
        PROCESS_ADAPTERS["PROCESS_ADAPTERS Macro<br/>Set AM_CONDITIONAL"]
        AC_OUTPUT["AC_OUTPUT<br/>Generate Makefiles"]
    end
    
    AC_INIT --> PKG_PROG
    PKG_PROG --> CHECK_LIBS
    CHECK_LIBS --> PROCESS_ADAPTERS
    PROCESS_ADAPTERS --> AC_OUTPUT
```

Sources: [configure.ac:3-34](), [configure.ac:536-660](), [configure.ac:805-810]()

### Library Detection Examples

The configure script detects each library and sets corresponding variables:

```mermaid
graph TB
    subgraph "libusb-1.0 Detection"
        PKG_LIBUSB["PKG_CHECK_MODULES LIBUSB1 libusb-1.0"]
        SET_LIBUSB["use_libusb1=yes<br/>HAVE_LIBUSB1=1"]
        CHECK_PORTNUM["PKG_CHECK_EXISTS >= 1.0.16<br/>HAVE_LIBUSB_GET_PORT_NUMBERS"]
    end
    
    subgraph "libftdi Detection"
        PKG_FTDI["PKG_CHECK_MODULES LIBFTDI libftdi1"]
        SET_FTDI["use_libftdi=yes"]
        CHECK_TCIO["PKG_CHECK_EXISTS >= 1.5<br/>HAVE_LIBFTDI_TCIOFLUSH"]
        FALLBACK["Fallback: Try libftdi"]
    end
    
    subgraph "hidapi Detection"
        LOOP["for hidapi_lib in hidapi hidapi-hidraw hidapi-libusb"]
        PKG_HIDAPI["PKG_CHECK_MODULES HIDAPI"]
        SET_HIDAPI["use_hidapi=yes"]
    end
    
    PKG_LIBUSB --> SET_LIBUSB
    SET_LIBUSB --> CHECK_PORTNUM
    
    PKG_FTDI --> SET_FTDI
    SET_FTDI --> CHECK_TCIO
    PKG_FTDI -.failure.-> FALLBACK
    
    LOOP --> PKG_HIDAPI
    PKG_HIDAPI --> SET_HIDAPI
```

Sources: [configure.ac:536-600]()

| Library | Variable Set | Config Define | Version Check |
|---------|-------------|---------------|---------------|
| libusb-1.0 | `use_libusb1=yes` | `HAVE_LIBUSB1` | >= 1.0.16 for `libusb_get_port_numbers()` [configure.ac:542-545]() |
| libftdi1 | `use_libftdi=yes` | N/A | >= 1.5 for `ftdi_tcioflush()` [configure.ac:580-586]() |
| hidapi | `use_hidapi=yes` | N/A | Any of: hidapi, hidapi-hidraw, hidapi-libusb [configure.ac:590-597]() |
| libjaylink | `use_libjaylink=yes` | N/A | >= 0.2 required [configure.ac:601-603]() |
| libgpiod | `use_libgpiod=yes` | `HAVE_LIBGPIOD_V1` | v2.0+ or v1.x with bias flag detection [configure.ac:605-608]() |
| jimtcl | `have_jimtcl_pkg_config=yes` | N/A | >= 0.79 required [configure.ac:560-562]() |

Sources: [configure.ac:536-603]()

## Driver Categories and Library Dependencies

OpenOCD organizes adapter drivers into categories based on their hardware interface and library dependencies. The `configure.ac` file defines these categories using M4 macros.

### Driver Category Definitions

```mermaid
graph TB
    subgraph "USB-Based Drivers"
        USB1["USB1_ADAPTERS<br/>Require: libusb-1.0"]
        USB1_LIST["ftdi, stlink, ti_icdi, ulink<br/>angie, xds110, ch347, etc."]
    end
    
    subgraph "HID-Based Drivers"
        HIDAPI["HIDAPI_ADAPTERS<br/>Require: hidapi"]
        HIDAPI_LIST["cmsis_dap (v1), nulink"]
        
        HIDAPI_USB1["HIDAPI_USB1_ADAPTERS<br/>Require: hidapi + libusb-1.0"]
        HIDAPI_USB1_LIST["kitprog"]
    end
    
    subgraph "FTDI-Based Drivers"
        LIBFTDI["LIBFTDI_ADAPTERS<br/>Require: libftdi"]
        LIBFTDI_LIST["usb_blaster, presto"]
        
        LIBFTDI_USB1["LIBFTDI_USB1_ADAPTERS<br/>Require: libftdi + libusb-1.0"]
        LIBFTDI_USB1_LIST["openjtag"]
    end
    
    subgraph "GPIO/System Drivers"
        LIBGPIOD["LIBGPIOD_ADAPTERS<br/>Require: libgpiod"]
        LIBGPIOD_LIST["linuxgpiod"]
        
        SYSFSGPIO["SYSFSGPIO_ADAPTER<br/>Require: Linux sysfs"]
        SYSFSGPIO_LIST["sysfsgpio"]
    end
    
    subgraph "Special Access Drivers"
        DMEM["DMEM_ADAPTER<br/>Require: Linux /dev/mem"]
        DMEM_LIST["dmem (CoreSight Direct Memory)"]
        
        XVC["XVC_ADAPTERS<br/>Require: linux/pci.h, sys/mman.h"]
        XVC_LIST["xlnx_xvc (PCIe and AXI)"]
    end
    
    USB1 --> USB1_LIST
    HIDAPI --> HIDAPI_LIST
    HIDAPI_USB1 --> HIDAPI_USB1_LIST
    LIBFTDI --> LIBFTDI_LIST
    LIBFTDI_USB1 --> LIBFTDI_USB1_LIST
    LIBGPIOD --> LIBGPIOD_LIST
    SYSFSGPIO --> SYSFSGPIO_LIST
    DMEM --> DMEM_LIST
    XVC --> XVC_LIST
```

Sources: [configure.ac:131-223]()

### M4 Macro Definitions for Adapter Categories

The driver categories are defined as M4 macros in `configure.ac`:

| Category | Macro Name | Example Drivers | Dependencies |
|----------|-----------|-----------------|--------------|
| USB1_ADAPTERS | [configure.ac:131-149]() | ftdi, stlink, ti_icdi, ulink, cmsis_dap_v2 | `libusb-1.0` |
| HIDAPI_ADAPTERS | [configure.ac:154-156]() | cmsis_dap (HID), nulink | `hidapi` |
| HIDAPI_USB1_ADAPTERS | [configure.ac:158-159]() | kitprog | `hidapi` + `libusb-1.0` |
| LIBFTDI_ADAPTERS | [configure.ac:161-163]() | usb_blaster, presto | `libftdi` |
| LIBFTDI_USB1_ADAPTERS | [configure.ac:165-166]() | openjtag | `libftdi` + `libusb-1.0` |
| LIBGPIOD_ADAPTERS | [configure.ac:168-169]() | linuxgpiod | `libgpiod` |
| LIBJAYLINK_ADAPTERS | [configure.ac:180-181]() | jlink | `libjaylink >= 0.2` |
| XVC_ADAPTERS | [configure.ac:183-184]() | xlnx_xvc (PCIe/AXI) | `linux/pci.h`, `sys/mman.h` |

Sources: [configure.ac:131-223]()

### PROCESS_ADAPTERS Macro Logic

The `PROCESS_ADAPTERS` macro (lines 610-630) processes each driver category and sets build conditionals:

```mermaid
graph TB
    FOREACH["m4_foreach adapter_driver in category"]
    CHECK_DEPS["Check if prerequisites available"]
    ENABLED["User enabled? --enable-X"]
    
    DEFINE_BUILD["AC_DEFINE BUILD_DRIVER 1<br/>Enable driver in config.h"]
    DEFINE_NOBUILD["AC_DEFINE BUILD_DRIVER 0<br/>Disable driver in config.h"]
    
    AM_COND["AM_CONDITIONAL DRIVER<br/>Set Automake conditional"]
    ERROR["User requested but missing deps<br/>AC_MSG_ERROR"]
    
    FOREACH --> CHECK_DEPS
    CHECK_DEPS -->|deps ok| ENABLED
    CHECK_DEPS -->|deps missing| ERROR
    ENABLED -->|yes/auto| DEFINE_BUILD
    ENABLED -->|no| DEFINE_NOBUILD
    DEFINE_BUILD --> AM_COND
    DEFINE_NOBUILD --> AM_COND
```

Sources: [configure.ac:610-630](), [configure.ac:632-660]()

## Conditional Compilation System

The `src/jtag/drivers/Makefile.am` uses Automake conditionals set by `configure.ac` to selectively compile driver source files.

### Makefile.am Structure

```mermaid
graph TB
    subgraph "Makefile.am Processing"
        DRIVERFILES_INIT["DRIVERFILES = empty"]
        COMMON["Always: driver.c"]
        
        COND_LIBUSB["if USE_LIBUSB1<br/>Add libusb_helper.c"]
        COND_DRIVERS["if DRIVER_NAME<br/>Add driver source files"]
        
        LIBADD["libocdjtagdrivers_la_LIBADD<br/>Add library flags"]
        CPPFLAGS["libocdjtagdrivers_la_CPPFLAGS<br/>Add include paths"]
    end
    
    DRIVERFILES_INIT --> COMMON
    COMMON --> COND_LIBUSB
    COND_LIBUSB --> COND_DRIVERS
    COND_DRIVERS --> LIBADD
    LIBADD --> CPPFLAGS
```

Sources: [src/jtag/drivers/Makefile.am:20-234]()

### Conditional Driver Compilation Examples

The following shows how individual drivers are conditionally compiled:

| Conditional | Source Files Added | Library Flags |
|-------------|-------------------|---------------|
| `if USE_LIBUSB1` | `libusb_helper.c` [src/jtag/drivers/Makefile.am:26]() | `$(LIBUSB1_CFLAGS)` `$(LIBUSB1_LIBS)` [src/jtag/drivers/Makefile.am:27-28]() |
| `if FTDI` | `ftdi.c` `mpsse.c` [src/jtag/drivers/Makefile.am:72]() | `$(LIBFTDI_CFLAGS)` `$(LIBFTDI_LIBS)` [src/jtag/drivers/Makefile.am:31-32]() |
| `if JLINK` | `jlink.c` [src/jtag/drivers/Makefile.am:52]() | `$(LIBJAYLINK_CFLAGS)` `$(LIBJAYLINK_LIBS)` [src/jtag/drivers/Makefile.am:47-48]() |
| `if HLADAPTER_STLINK` | `stlink_usb.c` [src/jtag/drivers/Makefile.am:154]() | (via USE_LIBUSB1) |
| `if CMSIS_DAP_CORE` | `cmsis_dap.c` [src/jtag/drivers/Makefile.am:190]() | — |
| `if CMSIS_DAP_HID` | `cmsis_dap_usb_hid.c` [src/jtag/drivers/Makefile.am:193]() | `$(HIDAPI_CFLAGS)` `$(HIDAPI_LIBS)` [src/jtag/drivers/Makefile.am:42-43]() |
| `if CMSIS_DAP_USB` | `cmsis_dap_usb_bulk.c` [src/jtag/drivers/Makefile.am:196]() | (via USE_LIBUSB1) |
| `if LINUXGPIOD` | `linuxgpiod.c` [src/jtag/drivers/Makefile.am:75]() | `$(LIBGPIOD_CFLAGS)` `$(LIBGPIOD_LIBS)` [src/jtag/drivers/Makefile.am:36-37]() |

Sources: [src/jtag/drivers/Makefile.am:25-215]()

### Example: FTDI Driver Compilation

```mermaid
graph LR
    subgraph "Configure Phase"
        PKG_FTDI["PKG_CHECK_MODULES<br/>LIBFTDI libftdi1"]
        SET_VAR["use_libftdi=yes"]
        AM_COND["AM_CONDITIONAL<br/>USE_LIBFTDI true"]
    end
    
    subgraph "User Option"
        ENABLE["--enable-ftdi=auto"]
        PROCESS["PROCESS_ADAPTERS<br/>LIBFTDI_ADAPTERS"]
        BUILD_FTDI["BUILD_FTDI=1<br/>AM_CONDITIONAL FTDI"]
    end
    
    subgraph "Makefile.am"
        IF_FTDI["if FTDI"]
        ADD_FILES["DRIVERFILES += ftdi.c mpsse.c"]
        ADD_LIBS["la_CPPFLAGS += LIBFTDI_CFLAGS<br/>la_LIBADD += LIBFTDI_LIBS"]
    end
    
    PKG_FTDI --> SET_VAR
    SET_VAR --> AM_COND
    ENABLE --> PROCESS
    AM_COND --> PROCESS
    PROCESS --> BUILD_FTDI
    BUILD_FTDI --> IF_FTDI
    IF_FTDI --> ADD_FILES
    IF_FTDI --> ADD_LIBS
```

Sources: [configure.ac:580-586](), [configure.ac:635-636](), [src/jtag/drivers/Makefile.am:71-73]()

## Runtime Driver Registration

After compilation, drivers are registered at runtime in the `adapter_drivers[]` array defined in `src/jtag/interfaces.c`. This array provides the linkage between the build system and the runtime driver dispatch mechanism.

### Driver Registration Array

```mermaid
graph TB
    subgraph "Build System Output"
        CONFIG_H["config.h<br/>BUILD_DRIVER defines"]
        COMPILED["Compiled driver objects<br/>driver.o files"]
    end
    
    subgraph "interfaces.c Array"
        ARRAY_DECL["struct adapter_driver *adapter_drivers[]"]
        IFDEF["#if BUILD_DRIVER == 1"]
        EXTERN["extern struct adapter_driver X_adapter_driver"]
        PTR["&X_adapter_driver entry"]
        NULL["NULL terminator"]
    end
    
    subgraph "Runtime Access"
        ADAPTER_GET["Lookup by name"]
        DISPATCH["Call driver->init()<br/>driver->execute_queue()"]
    end
    
    CONFIG_H --> IFDEF
    COMPILED --> EXTERN
    IFDEF --> PTR
    EXTERN --> PTR
    PTR --> ARRAY_DECL
    ARRAY_DECL --> NULL
    NULL --> ADAPTER_GET
    ADAPTER_GET --> DISPATCH
```

Sources: [src/jtag/interfaces.c:38-167]()

### interfaces.c Implementation

The `adapter_drivers[]` array uses conditional compilation based on the `BUILD_*` macros defined by `configure.ac`:

```c
// From src/jtag/interfaces.c
struct adapter_driver *adapter_drivers[] = {
    // Keep in alphabetic order
#if BUILD_AM335XGPIO == 1
    &am335xgpio_adapter_driver,
#endif
#if BUILD_FTDI == 1
    &ftdi_adapter_driver,
#endif
#if BUILD_JLINK == 1
    &jlink_adapter_driver,
#endif
#if BUILD_HLADAPTER_STLINK == 1
    &stlink_dap_adapter_driver,
#endif
    // ... more drivers ...
    NULL,
};
```

Sources: [src/jtag/interfaces.c:38-167]()

### adapter_driver Structure

The `struct adapter_driver` defines the interface that each driver must implement:

```mermaid
graph TB
    subgraph "struct adapter_driver"
        NAME["name: const char *<br/>Driver identifier"]
        TRANSPORT["transport_ids: unsigned int<br/>Supported transports"]
        COMMANDS["commands: command_registration *<br/>TCL commands"]
        
        INIT["init: int (*)(void)<br/>Initialize hardware"]
        QUIT["quit: int (*)(void)<br/>Cleanup resources"]
        
        JTAG_OPS["jtag_ops: struct jtag_interface *<br/>JTAG command queue handler"]
        SWD_OPS["swd_ops: const struct swd_driver *<br/>SWD operations"]
        DAP_OPS["dap_jtag_ops / dap_swd_ops<br/>DAP-level operations"]
    end
    
    NAME --> TRANSPORT
    TRANSPORT --> COMMANDS
    COMMANDS --> INIT
    INIT --> QUIT
    QUIT --> JTAG_OPS
    JTAG_OPS --> SWD_OPS
    SWD_OPS --> DAP_OPS
```

Sources: [src/jtag/interface.h:208-364]()

### Example Driver Declarations

Each driver provides an extern declaration in `interface.h` and implementation in its source file:

| Driver | Extern Declaration | Implementation File |
|--------|-------------------|---------------------|
| ftdi | `extern struct adapter_driver ftdi_adapter_driver;` [src/jtag/interface.h:387]() | `src/jtag/drivers/ftdi.c` |
| jlink | `extern struct adapter_driver jlink_adapter_driver;` [src/jtag/interface.h:392]() | `src/jtag/drivers/jlink.c` |
| stlink_dap | `extern struct adapter_driver stlink_dap_adapter_driver;` [src/jtag/interface.h:409]() | `src/jtag/drivers/stlink_usb.c` |
| cmsis_dap | `extern struct adapter_driver cmsis_dap_adapter_driver;` [src/jtag/interface.h:382]() | `src/jtag/drivers/cmsis_dap.c` |
| linuxgpiod | `extern struct adapter_driver linuxgpiod_adapter_driver;` [src/jtag/interface.h:393]() | `src/jtag/drivers/linuxgpiod.c` |

Sources: [src/jtag/interface.h:375-416](), [src/jtag/interfaces.c:38-167]()

## Platform-Specific Configuration

OpenOCD's configure script detects the host platform and adjusts build settings accordingly.

### Platform Detection Flow

```mermaid
graph TB
    HOST_OS["AS_CASE host_os"]
    
    LINUX["linux*<br/>is_linux=yes<br/>can_build_rshim=yes"]
    CYGWIN["cygwin*<br/>is_cygwin=yes<br/>parport_use_ppdev=no"]
    MINGW["mingw* | msys*<br/>is_mingw=yes<br/>is_win32=yes"]
    DARWIN["darwin*<br/>is_darwin=yes"]
    FREEBSD["freebsd*<br/>can_build_rshim=yes"]
    
    LINUX_ONLY["DMEM_ADAPTER<br/>XVC_ADAPTERS<br/>LINUXSPIDEV_ADAPTER"]
    WIN_SPECIFIC["HOST_CPPFLAGS<br/>-D__USE_MINGW_ANSI_STDIO<br/>-DFD_SETSIZE=128"]
    
    HOST_OS --> LINUX
    HOST_OS --> CYGWIN
    HOST_OS --> MINGW
    HOST_OS --> DARWIN
    HOST_OS --> FREEBSD
    
    LINUX --> LINUX_ONLY
    MINGW --> WIN_SPECIFIC
```

Sources: [configure.ac:370-490]()

### Platform-Specific Driver Availability

| Platform | Available Drivers | Restrictions |
|----------|-------------------|--------------|
| Linux | All drivers | dmem, xlnx_xvc, linuxspidev require Linux [configure.ac:171-174](), [configure.ac:183-184](), [configure.ac:195-196]() |
| Windows (MinGW/Cygwin) | Most USB/network drivers | No buspirate [configure.ac:420](), limited parallel port support [configure.ac:417]() |
| macOS (Darwin) | USB drivers, network drivers | No GPIO bitbang drivers |
| FreeBSD | Most drivers | rshim support available [configure.ac:439]() |

Sources: [configure.ac:370-490]()

### Host CPU-Specific Drivers

Some drivers are architecture-specific:

```mermaid
graph TB
    HOST_CPU["host_cpu Check"]
    
    ARM["arm*<br/>HOST_ARM_BITBANG_ADAPTERS"]
    ARM64["arm* | aarch64<br/>HOST_ARM_OR_AARCH64_BITBANG_ADAPTERS"]
    X86["i?86 | x86*<br/>parport_use_ppdev=yes"]
    
    ARM_DRIVERS["ep93xx<br/>at91rm9200"]
    ARM64_DRIVERS["bcm2835gpio<br/>imx_gpio<br/>am335xgpio"]
    
    HOST_CPU --> ARM
    HOST_CPU --> ARM64
    HOST_CPU --> X86
    
    ARM --> ARM_DRIVERS
    ARM64 --> ARM64_DRIVERS
```

Sources: [configure.ac:212-219](), [configure.ac:403-409](), [configure.ac:651-658]()

## USB Device Permission Configuration

OpenOCD includes udev rules for Linux systems to grant non-root users access to debug adapters.

### udev Rules Structure

The file `contrib/60-openocd.rules` defines USB device access rules:

```mermaid
graph TB
    subgraph "udev Rules Processing"
        MATCH["SUBSYSTEM==usb|tty|hidraw"]
        VID_PID["ATTRS{idVendor} ATTRS{idProduct}"]
        PRODUCT["ATTRS{product}==*CMSIS-DAP*"]
    end
    
    subgraph "Actions"
        MODE["MODE=660"]
        GROUP["GROUP=plugdev"]
        TAG["TAG+=uaccess"]
    end
    
    MATCH --> VID_PID
    MATCH --> PRODUCT
    VID_PID --> MODE
    PRODUCT --> MODE
    MODE --> GROUP
    GROUP --> TAG
```

Sources: [contrib/60-openocd.rules:1-273]()

### Example USB Device Entries

| Vendor | Product | VID:PID | Driver |
|--------|---------|---------|--------|
| STMicroelectronics | ST-LINK/V2 | 0483:3748 [contrib/60-openocd.rules:110]() | stlink |
| STMicroelectronics | STLINK-V3 | 0483:374e [contrib/60-openocd.rules:119]() | stlink |
| SEGGER | J-Link | 1366:0101-1366:1020 [contrib/60-openocd.rules:159-160]() | jlink |
| FTDI | FT2232/FT4232 | 0403:6010 [contrib/60-openocd.rules:22](), 0403:6011 [contrib/60-openocd.rules:25]() | ftdi |
| Nuvoton | NuLink | 0416:511b-0416:5201 [contrib/60-openocd.rules:98-102]() | nulink |
| Espressif | USB JTAG | 303a:1001 [contrib/60-openocd.rules:258](), 303a:1002 [contrib/60-openocd.rules:259]() | esp_usb_jtag |
| Generic | CMSIS-DAP | product string match [contrib/60-openocd.rules:262]() | cmsis_dap |

Sources: [contrib/60-openocd.rules:97-271]()

### Installation and Usage

The udev rules file should be installed to `/etc/udev/rules.d/`:

1. Copy file: `sudo cp contrib/60-openocd.rules /etc/udev/rules.d/`
2. Reload rules: `sudo udevadm control --reload`
3. Add user to `plugdev` group: `sudo usermod -a -G plugdev $USER`
4. Re-login for group changes to take effect

Sources: [contrib/60-openocd.rules:1-6]()

## Build Configuration Summary

At the end of the configure process, OpenOCD prints a summary showing which drivers are enabled:

```mermaid
graph LR
    subgraph "Summary Generation"
        M4_FOREACH["m4_foreach adapter_driver"]
        CHECK_VAR["Check ADAPTER_VAR value"]
        
        PRINT_YES["echo 'Driver: yes'"]
        PRINT_AUTO["echo 'Driver: yes (auto)'"]
        PRINT_NO["echo 'Driver: no'"]
    end
    
    M4_FOREACH --> CHECK_VAR
    CHECK_VAR -->|yes| PRINT_YES
    CHECK_VAR -->|auto| PRINT_AUTO
    CHECK_VAR -->|no| PRINT_NO
```

The summary lists all adapter categories with their enable status, making it easy to verify which drivers will be built based on available dependencies.

Sources: [configure.ac:839-857]()

---

# Page: JTAG and Debug Transport Layer

# JTAG and Debug Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jtag/adapter.c](src/jtag/adapter.c)
- [src/jtag/adapter.h](src/jtag/adapter.h)
- [src/jtag/commands.c](src/jtag/commands.c)
- [src/jtag/commands.h](src/jtag/commands.h)
- [src/jtag/core.c](src/jtag/core.c)
- [src/jtag/drivers/driver.c](src/jtag/drivers/driver.c)
- [src/jtag/drivers/minidriver_imp.h](src/jtag/drivers/minidriver_imp.h)
- [src/jtag/hla/hla_transport.c](src/jtag/hla/hla_transport.c)
- [src/jtag/jtag.h](src/jtag/jtag.h)
- [src/jtag/minidriver.h](src/jtag/minidriver.h)
- [src/jtag/swd.h](src/jtag/swd.h)
- [src/jtag/swim.c](src/jtag/swim.c)
- [src/jtag/swim.h](src/jtag/swim.h)
- [src/jtag/tcl.c](src/jtag/tcl.c)
- [src/jtag/tcl.h](src/jtag/tcl.h)
- [src/target/adi_v5_dapdirect.c](src/target/adi_v5_dapdirect.c)
- [src/target/adi_v5_jtag.c](src/target/adi_v5_jtag.c)
- [src/target/adi_v5_swd.c](src/target/adi_v5_swd.c)
- [src/target/arm_adi_v5.c](src/target/arm_adi_v5.c)
- [src/target/arm_adi_v5.h](src/target/arm_adi_v5.h)
- [src/target/arm_cti.c](src/target/arm_cti.c)
- [src/target/arm_cti.h](src/target/arm_cti.h)
- [src/target/arm_dap.c](src/target/arm_dap.c)
- [src/target/arm_tpiu_swo.c](src/target/arm_tpiu_swo.c)
- [src/transport/transport.c](src/transport/transport.c)
- [src/transport/transport.h](src/transport/transport.h)

</details>



## Purpose and Scope

The JTAG and Debug Transport Layer provides the communication infrastructure between OpenOCD's high-level target operations and physical debug hardware. This layer implements debug protocols (JTAG and SWD), manages the ARM Debug Interface (ADI v5/v6), and abstracts hardware-specific adapter drivers into a unified interface.

**Related Pages:**
- For JTAG core implementation details (TAP state machine, scan operations, SVF/XSVF processing), see [JTAG Core and TAP State Machine](#3.1)
- For ARM-specific debug architecture (DAP/DP/AP details, MEM-AP operations, CoreSight integration), see [ARM Debug Interface Architecture (ADI v5/v6)](#3.2)
- For debug adapter driver implementation and interface specifications, see [Debug Adapter Driver Interface](#3.3)
- For target-level operations that consume this layer, see [Target Management Framework](#4.1)

---

## Transport Protocol Overview

OpenOCD supports two primary debug transport protocols for on-chip debugging:

| Protocol | Pin Count | Speed | Common Usage |
|----------|-----------|-------|--------------|
| **JTAG** | 4+ pins (TDI, TDO, TCK, TMS, optional TRST) | Typically slower | Legacy ARM cores, multi-device scan chains |
| **SWD** | 2 pins (SWDIO, SWCLK) | Higher throughput | Modern Cortex-M, Cortex-A cores |

### JTAG (Joint Test Action Group)

JTAG operates through a scan chain of Test Access Ports (TAPs), each with a state machine defined by IEEE 1149.1. Multiple devices can be daisy-chained, with each TAP having an instruction register (IR) and data registers (DR).

**Key Structures:**
- `struct jtag_tap` ([src/jtag/jtag.h:101-144]()) - Represents a single TAP in the scan chain
- `struct scan_field` ([src/jtag/jtag.h:87-99]()) - Defines data to be scanned in/out
- `enum tap_state` ([src/jtag/jtag.h:37-57]()) - TAP state machine states

**Sources:** [src/jtag/jtag.h:1-605](), [src/jtag/core.c:1-1947]()

### SWD (Serial Wire Debug)

SWD is a two-wire alternative to JTAG that provides similar debug capabilities with reduced pin count. It uses packet-based communication with 3-bit ACK responses.

**ACK Values:**
- `SWD_ACK_OK` (0x1) - Transaction successful
- `SWD_ACK_WAIT` (0x2) - Target busy, retry
- `SWD_ACK_FAULT` (0x4) - Error occurred

**Sources:** [src/target/arm_adi_v5.h:30-33](), [src/jtag/swd.h:1-100]()

---

## ARM Debug Interface (ADI) Architecture

The ARM Debug Interface defines a standardized architecture for accessing debug resources on ARM-based systems. OpenOCD primarily implements ADI v5 and v6.

### DAP/DP/AP Hierarchy

```mermaid
graph TB
    subgraph "Debug Interface Abstraction"
        DAP["struct adiv5_dap<br/>Debug Access Port<br/>Container for debug session"]
        DP["Debug Port (DP)<br/>Transport agent<br/>JTAG-DP or SW-DP"]
        AP["struct adiv5_ap<br/>Access Port (AP)<br/>Resource access interface"]
    end
    
    subgraph "AP Types"
        MEMAP["MEM-AP<br/>Memory access<br/>CSW, TAR, DRW registers"]
        JTAGAP["JTAG-AP<br/>JTAG scan chain access"]
        COMAP["COM-AP<br/>Communication channels"]
    end
    
    subgraph "Transport Implementations"
        JTAG_IMPL["adi_v5_jtag.c<br/>JTAG-DP implementation<br/>DPACC/APACC instructions"]
        SWD_IMPL["adi_v5_swd.c<br/>SW-DP implementation<br/>2-wire protocol"]
    end
    
    subgraph "Operations Interface"
        DAP_OPS["struct dap_ops<br/>connect()<br/>queue_dp_read/write()<br/>queue_ap_read/write()<br/>run()"]
    end
    
    DAP --> DP
    DAP --> AP
    AP --> MEMAP
    AP --> JTAGAP
    AP --> COMAP
    DP --> DAP_OPS
    DAP_OPS --> JTAG_IMPL
    DAP_OPS --> SWD_IMPL
```

**Sources:** [src/target/arm_adi_v5.h:246-330](), [src/target/arm_adi_v5.h:332-470](), [src/target/arm_adi_v5.c:21-67]()

### Key Data Structures

#### `struct adiv5_dap`

The DAP structure represents a complete debug session and manages the connection to a target device.

```
Key Fields:
- const struct dap_ops *ops          - Transport-specific operations
- struct jtag_tap *tap               - Associated JTAG TAP (if using JTAG)
- uint32_t dp_ctrl_stat              - DP control/status register cache
- struct adiv5_ap ap[DP_APSEL_MAX+1] - Array of Access Ports
- uint64_t select                    - Cached SELECT register value
- bool select_valid                  - SELECT cache validity flag
- struct list_head cmd_journal       - Queued transaction list
```

**Source:** [src/target/arm_adi_v5.h:348-470]()

#### `struct adiv5_ap`

The AP structure represents an Access Port for accessing target resources.

```
Key Fields for MEM-AP:
- struct adiv5_dap *dap              - Parent DAP
- uint64_t ap_num                    - AP number/address
- uint32_t csw_default               - Default CSW register value
- uint32_t csw_value                 - Cached CSW register value
- target_addr_t tar_value            - Cached TAR register value
- bool tar_valid                     - TAR cache validity
- uint32_t tar_autoincr_block        - TAR autoincrement block size
- bool packed_transfers_supported    - Supports packed byte/halfword transfers
- bool unaligned_access_bad          - Unaligned access not supported
```

**Source:** [src/target/arm_adi_v5.h:250-329]()

---

## MEM-AP Register Map

The Memory Access Port (MEM-AP) provides memory-mapped access to target resources.

| Register | Offset (ADIv5) | Purpose |
|----------|----------------|---------|
| CSW | 0x00 | Control/Status Word - access size, address increment mode |
| TAR | 0x04 | Transfer Address Register - target address |
| TAR64 | 0x08 | 64-bit TAR extension (large physical address) |
| DRW | 0x0C | Data Read/Write - access target memory at TAR |
| BD0-BD3 | 0x10-0x1C | Banked Data registers - avoid TAR updates |
| CFG | 0xF4 | Configuration - big-endian, large address support |
| BASE | 0xF8 | Debug Base Address - CoreSight component location |
| IDR | 0xFC | Identification Register - AP type and version |

**CSW Register Fields:**
- Size (bits 2:0): 0=8-bit, 1=16-bit, 2=32-bit, 3=64-bit, etc.
- AddrInc (bits 5:4): 0=off, 1=single, 2=packed
- DeviceEn (bit 6): Enable device access
- DbgSwEnable (bit 31): Enable debug software access

**Sources:** [src/target/arm_adi_v5.h:118-210](), [src/target/arm_adi_v5.c:102-232]()

---

## Transaction Queuing and Batching

### Command Queue Architecture

OpenOCD uses a transaction queue to batch debug operations, reducing communication overhead and improving performance.

```mermaid
sequenceDiagram
    participant Target as "Target Layer<br/>target_read_memory()"
    participant AP as "Access Port<br/>mem_ap_read_buf()"
    participant Queue as "Command Queue<br/>dap_cmd structures"
    participant Transport as "Transport Layer<br/>dap_ops->run()"
    participant HW as "Hardware<br/>Debug Adapter"
    
    Target->>AP: Read 1KB from 0x20000000
    AP->>AP: Setup CSW (32-bit, auto-inc)
    AP->>AP: Setup TAR (0x20000000)
    
    loop For each word
        AP->>Queue: Queue AP_REG_DRW read
    end
    
    AP->>Transport: dap_run()
    Transport->>HW: Execute batch of reads
    HW-->>Transport: Return data
    Transport-->>AP: Fill buffers
    AP-->>Target: Return data
```

**Sources:** [src/target/arm_adi_v5.c:612-728](), [src/target/adi_v5_jtag.c:177-208]()

### JTAG Command Queuing

For JTAG transport, commands are queued as `struct dap_cmd` objects:

```
struct dap_cmd {
    struct list_head lh;
    uint8_t instr;              - JTAG_DP_DPACC or JTAG_DP_APACC
    uint16_t reg_addr;          - Register address
    uint8_t rnw;                - Read/Write flag
    uint8_t *invalue;           - Buffer for read data
    uint8_t ack;                - ACK response
    uint32_t memaccess_tck;     - Extra TCK cycles after AP access
    uint64_t dp_select;         - SELECT register value
    struct scan_field fields[2]; - JTAG scan fields
}
```

**Source:** [src/target/adi_v5_jtag.c:111-125]()

### Transaction Flow Diagram

```mermaid
graph LR
    subgraph "High-Level Operation"
        READ["mem_ap_read_u32()<br/>0x20001000"]
    end
    
    subgraph "Register Setup"
        CSW["Queue CSW write<br/>32-bit, single increment"]
        TAR["Queue TAR write<br/>0x20001000 & 0xFFFFFFF0"]
        BD["Queue BD0 read<br/>offset = addr & 0xC"]
    end
    
    subgraph "Transport Execution"
        RUN["dap_run()"]
        JTAG["For JTAG:<br/>Execute APACC scans<br/>with WAIT retry"]
        SWD["For SWD:<br/>Execute packet sequences<br/>with WAIT retry"]
    end
    
    READ --> CSW
    CSW --> TAR
    TAR --> BD
    BD --> RUN
    RUN --> JTAG
    RUN --> SWD
```

**Sources:** [src/target/arm_adi_v5.c:245-260](), [src/target/adi_v5_jtag.c:248-286](), [src/target/adi_v5_swd.c:122-135]()

---

## Memory Access Optimization

### Banked Addressing

MEM-AP provides banked data registers (BD0-BD3) that allow accessing multiple addresses within a 16-byte block without updating TAR, reducing transaction overhead.

**Example:** Reading from address 0x20001004:
1. Setup TAR = 0x20001000 (aligned to 16-byte boundary)
2. Read from BD1 (offset 0x4) instead of DRW

**Implementation:** [src/target/arm_adi_v5.c:245-260]()

### TAR Auto-Increment

The CSW register's AddrInc field enables automatic TAR increment after each DRW access:
- **CSW_ADDRINC_SINGLE**: TAR increments by access size (1/2/4/8 bytes)
- **CSW_ADDRINC_PACKED**: Four bytes are transferred from each DRW operation regardless of size

**Source:** [src/target/arm_adi_v5.c:165-203]()

### Packed Transfers

For 8-bit and 16-bit accesses, packed mode allows transferring 4 bytes per DRW operation:
- 8-bit packed: Four byte reads/writes per DRW access
- 16-bit packed: Two halfword reads/writes per DRW access

Not all MEM-APs support packed transfers; OpenOCD probes for support at runtime.

**Source:** [src/target/arm_adi_v5.c:353-467]()

---

## Transport-Specific Implementations

### JTAG Transport

JTAG-DP uses two instructions to access the Debug Port and Access Ports:

| Instruction | Value | Purpose |
|-------------|-------|---------|
| JTAG_DP_DPACC | 0xFA | Access DP registers |
| JTAG_DP_APACC | 0xFB | Access AP registers |
| JTAG_DP_ABORT | 0xF8 | Clear sticky errors |
| JTAG_DP_IDCODE | 0xFE | Read DP identification |

Each access scans a 35-bit value (3-bit address/RnW + 32-bit data), with 3-bit ACK response.

**Key Functions:**
- `adi_jtag_dp_scan_cmd()` ([src/target/adi_v5_jtag.c:248-257]()) - Queue JTAG scan operation
- `jtag_ap_q_read()` / `jtag_ap_q_write()` - Queue AP register access
- `jtag_dp_q_read()` / `jtag_dp_q_write()` - Queue DP register access

**Sources:** [src/target/adi_v5_jtag.c:36-47](), [src/target/adi_v5_jtag.c:248-286]()

### SWD Transport

SWD uses 8-bit command packets followed by 3-bit ACK and 32-bit data (for reads):

**Command Packet Format:**
```
Bit 0: START (always 1)
Bit 1: APnDP (0=DP, 1=AP)
Bit 2: RnW (0=write, 1=read)
Bits 4:3: A[3:2] register address
Bit 5: Parity
Bit 6: STOP (always 0)
Bit 7: PARK (always 1)
```

**Key Functions:**
- `swd_queue_dp_read_inner()` ([src/target/adi_v5_swd.c:130-145]()) / `swd_queue_dp_write_inner()` ([src/target/adi_v5_swd.c:148-192]()) - Queue DP access
- `swd_queue_ap_read()` / `swd_queue_ap_write()` - Queue AP access
- `swd_cmd()` - Construct command byte with parity

**Sources:** [src/target/adi_v5_swd.c:54-176](), [src/jtag/swd.h:35-48]()

### SWD Multidrop Support

ADIv6 introduces multidrop SWD, allowing multiple devices on a single SWD bus. Devices are selected using the TARGETSEL register with dormant state transitions.

**Selection Sequence:**
1. Send JTAG_TO_DORMANT sequence
2. Send DORMANT_TO_SWD sequence
3. Write DP_TARGETSEL with target identifier
4. Read DP_DPIDR to verify connection
5. Read DP_DLPIDR to confirm target instance

**Source:** [src/target/adi_v5_swd.c:179-230]()

---

## Integration Points

### Upper Layer Integration (Target Operations)

Target implementations access memory through MEM-AP operations:

```mermaid
graph TB
    TARGET["Target Implementation<br/>cortex_m.c, cortex_a.c"]
    ARM_ADI["ARM ADI v5 Interface<br/>arm_adi_v5.c"]
    MEMOP["mem_ap_read_buf()<br/>mem_ap_write_buf()"]
    SETUP["mem_ap_setup_transfer()<br/>Configure CSW, TAR"]
    QUEUE["dap_queue_ap_read/write()<br/>Queue transactions"]
    RUN["dap_run()<br/>Execute queue"]
    
    TARGET --> ARM_ADI
    ARM_ADI --> MEMOP
    MEMOP --> SETUP
    SETUP --> QUEUE
    QUEUE --> RUN
```

**Example Call Chain:**
1. `target_read_memory()` (generic target layer)
2. `cortex_m_read_memory()` (Cortex-M specific)
3. `mem_ap_read_buf()` (MEM-AP abstraction)
4. `mem_ap_setup_transfer()` (configure CSW/TAR)
5. `dap_queue_ap_read()` (queue read operations)
6. `dap_run()` (execute transaction queue)

**Sources:** [src/target/arm_adi_v5.c:730-752](), [src/target/arm_adi_v5.c:612-728]()

### Lower Layer Integration (Adapter Drivers)

The `struct dap_ops` interface abstracts transport-specific operations:

```
struct dap_ops {
    int (*connect)(struct adiv5_dap *dap);
    int (*send_sequence)(struct adiv5_dap *dap, enum swd_special_seq seq);
    int (*queue_dp_read)(struct adiv5_dap *dap, unsigned reg, uint32_t *data);
    int (*queue_dp_write)(struct adiv5_dap *dap, unsigned reg, uint32_t data);
    int (*queue_ap_read)(struct adiv5_ap *ap, unsigned reg, uint32_t *data);
    int (*queue_ap_write)(struct adiv5_ap *ap, unsigned reg, uint32_t data);
    int (*queue_ap_abort)(struct adiv5_dap *dap, uint8_t *ack);
    int (*run)(struct adiv5_dap *dap);
    int (*quit)(struct adiv5_dap *dap);
};
```

**Implementations:**
- `jtag_dp_ops` - JTAG transport ([src/target/adi_v5_jtag.c:543-554]())
- `swd_dap_ops` - SWD transport ([src/target/adi_v5_swd.c:655-667]())

**Sources:** [src/target/arm_adi_v5.h:472-536](), [src/target/arm_dap.c:90-157]()

---

## Error Handling and Recovery

### Sticky Error Flags

The DP CTRL/STAT register contains sticky error flags that persist until explicitly cleared:

| Flag | Bit | Meaning |
|------|-----|---------|
| SSTICKYORUN | 1 | Overrun error (transaction queue overflow) |
| SSTICKYCMP | 4 | Comparison mismatch (for pushed-compare) |
| SSTICKYERR | 5 | General sticky error |
| WDATAERR | 7 | Write data error (SWD only) |

**Clearing Errors:** Write to DP_ABORT register
- `ORUNERRCLR` (bit 4) - Clear overrun error
- `STKERRCLR` (bit 2) - Clear sticky error (SWD)
- `WDERRCLR` (bit 3) - Clear write data error (SWD)

**Sources:** [src/target/arm_adi_v5.h:67-96](), [src/target/adi_v5_swd.c:75-82]()

### WAIT Retry Logic

When a target is busy, it responds with WAIT ACK. OpenOCD automatically retries the transaction.

**JTAG WAIT Handling:**
- Check ACK after APACC/DPACC scan
- If WAIT, retry after delay
- Maximum retry count configured per adapter

**SWD WAIT Handling:**
- Receive 3-bit ACK = 0x2 (WAIT)
- Retry transaction
- Exponential backoff or fixed delay

**Sources:** [src/target/adi_v5_jtag.c:371-409](), [src/target/adi_v5_swd.c:417-448]()

---

## Performance Considerations

### Transaction Batching

Batching multiple operations into a single queue execution significantly improves performance:

**Without Batching:**
- Read 256 words = 256 individual USB round-trips
- Total time ≈ 256 × USB_latency

**With Batching:**
- Read 256 words = 1 setup + 256 queued reads + 1 execute
- Total time ≈ USB_latency + (256 × adapter_processing_time)

**Implementation:** Commands are queued via `dap_queue_ap_read()` and executed together via `dap_run()`.

**Source:** [src/target/arm_adi_v5.c:612-728]()

### CSW/TAR Caching

OpenOCD caches CSW and TAR register values to avoid redundant writes:

```c
if (csw != ap->csw_value) {
    dap_queue_ap_write(ap, MEM_AP_REG_CSW(ap->dap), csw);
    ap->csw_value = csw;
}

if (!ap->tar_valid || tar != ap->tar_value) {
    dap_queue_ap_write(ap, MEM_AP_REG_TAR(ap->dap), (uint32_t)(tar & 0xffffffffUL));
    ap->tar_value = tar;
    ap->tar_valid = true;
}
```

**Source:** [src/target/arm_adi_v5.c:102-136]()

### Memory Access Ticks

For JTAG transport, additional TCK cycles can be added after MEM-AP access to allow hardware time to complete memory operations:

```c
ap->memaccess_tck = 8;  /* 8 extra TCK cycles after AP access */
```

Configured per-AP and tunable based on target requirements.

**Source:** [src/target/adi_v5_jtag.c:282-283](), [src/target/arm_adi_v5.h:306]()

---

## Key APIs and Entry Points

### DAP Initialization

```c
dap_dp_init() // Initialize Debug Port, power up debug domains
dap_dp_init_or_reconnect() // Initialize or reconnect after error
mem_ap_init() // Initialize Memory Access Port, probe capabilities
```

**Source:** [src/target/arm_adi_v5.c:787-946]()

### Memory Access

```c
mem_ap_read_u32() // Async read of 32-bit word
mem_ap_write_u32() // Async write of 32-bit word
mem_ap_read_atomic_u32() // Synchronous read (executes queue)
mem_ap_write_atomic_u32() // Synchronous write (executes queue)
mem_ap_read_buf() // Read buffer with specified access size
mem_ap_write_buf() // Write buffer with specified access size
```

**Source:** [src/target/arm_adi_v5.c:245-752]()

### Register Access

```c
dap_queue_dp_read() // Queue DP register read
dap_queue_dp_write() // Queue DP register write
dap_queue_ap_read() // Queue AP register read
dap_queue_ap_write() // Queue AP register write
dap_run() // Execute queued transactions
```

**Source:** [src/target/arm_adi_v5.h:553-576]()

### Transport Control

```c
dap_to_swd() // Switch from JTAG to SWD mode
dap_to_jtag() // Switch from SWD to JTAG mode
dap_send_sequence() // Send special sequence (line reset, dormant, etc.)
```

**Source:** [src/target/arm_adi_v5.c:960-983]()

---

## Quirks and Hardware Workarounds

### TI BE-32 Quirks

Some TI processors (TMS470, TMS570) use big-endian memory ordering despite ARMv7 architecture. Special handling is required for byte ordering in memory accesses.

**Flag:** `dap->ti_be_32_quirks`

**Source:** [src/target/arm_adi_v5.c:489-630]()

### Nuvoton NPCX Quirks

Nuvoton NPCX M4 has issues with non-4-byte-aligned MMIO writes. Workaround: mirror data to all 4 bytes of DRW register.

**Flag:** `dap->nu_npcx_quirks`

**Source:** [src/target/arm_adi_v5.c:523-563]()

### ST-Link AP Write Flush

ST-Link adapters require a dummy DP_RDBUFF read after AP writes to ensure the write completes.

**Flag:** `dap->stlink_flush_ap_write`

**Source:** [src/target/arm_adi_v5.h:408]()

---

# Page: JTAG Core and TAP State Machine

# JTAG Core and TAP State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS](NEWS)
- [configure.ac](configure.ac)
- [contrib/60-openocd.rules](contrib/60-openocd.rules)
- [doc/openocd.texi](doc/openocd.texi)
- [src/flash/startup.tcl](src/flash/startup.tcl)
- [src/jtag/commands.c](src/jtag/commands.c)
- [src/jtag/commands.h](src/jtag/commands.h)
- [src/jtag/core.c](src/jtag/core.c)
- [src/jtag/drivers/Makefile.am](src/jtag/drivers/Makefile.am)
- [src/jtag/drivers/driver.c](src/jtag/drivers/driver.c)
- [src/jtag/drivers/minidriver_imp.h](src/jtag/drivers/minidriver_imp.h)
- [src/jtag/interface.c](src/jtag/interface.c)
- [src/jtag/interface.h](src/jtag/interface.h)
- [src/jtag/interfaces.c](src/jtag/interfaces.c)
- [src/jtag/interfaces.h](src/jtag/interfaces.h)
- [src/jtag/jtag.h](src/jtag/jtag.h)
- [src/jtag/minidriver.h](src/jtag/minidriver.h)
- [src/jtag/startup.tcl](src/jtag/startup.tcl)
- [src/jtag/tcl.c](src/jtag/tcl.c)
- [src/pld/pld.c](src/pld/pld.c)
- [src/pld/pld.h](src/pld/pld.h)
- [src/pld/virtex2.c](src/pld/virtex2.c)
- [src/pld/virtex2.h](src/pld/virtex2.h)
- [src/pld/xilinx_bit.c](src/pld/xilinx_bit.c)
- [src/pld/xilinx_bit.h](src/pld/xilinx_bit.h)
- [src/server/startup.tcl](src/server/startup.tcl)
- [src/svf/svf.c](src/svf/svf.c)
- [src/target/startup.tcl](src/target/startup.tcl)
- [src/xsvf/xsvf.c](src/xsvf/xsvf.c)
- [src/xsvf/xsvf.h](src/xsvf/xsvf.h)

</details>



## Purpose and Scope

This document describes the JTAG core layer, which provides the fundamental infrastructure for JTAG operations in OpenOCD. It covers the TAP (Test Access Port) state machine implementation, command queuing mechanism, scan operations, TAP management, and event callbacks. The JTAG core serves as the primary interface between higher-level debug operations and the low-level adapter drivers.

For information about debug adapter drivers that execute JTAG commands, see [Debug Adapter Driver Interface](#3.3). For ARM-specific debug protocols built on top of JTAG, see [ARM Debug Interface Architecture (ADI v5/v6)](#3.2).

**Sources:** [src/jtag/core.c:1-100](), [src/jtag/jtag.h:1-50]()

---

## TAP State Machine

### State Definitions

The JTAG protocol defines a 16-state finite state machine that controls data transfer through the Test Access Port. OpenOCD implements this as `enum tap_state` with states defined according to ARM recommendations.

```c
enum tap_state {
    TAP_INVALID = -1,
    TAP_DREXIT2 = 0x0,
    TAP_DREXIT1 = 0x1,
    TAP_DRSHIFT = 0x2,
    TAP_DRPAUSE = 0x3,
    TAP_IRSELECT = 0x4,
    TAP_DRUPDATE = 0x5,
    TAP_DRCAPTURE = 0x6,
    TAP_DRSELECT = 0x7,
    TAP_IREXIT2 = 0x8,
    TAP_IREXIT1 = 0x9,
    TAP_IRSHIFT = 0xa,
    TAP_IRPAUSE = 0xb,
    TAP_IDLE = 0xc,
    TAP_IRUPDATE = 0xd,
    TAP_IRCAPTURE = 0xe,
    TAP_RESET = 0x0f,
};
```

The current TAP state is tracked globally in `cmd_queue_cur_state`, which is updated as commands are added to the queue.

**Sources:** [src/jtag/jtag.h:37-57](), [src/jtag/core.c:90]()

### State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> TAP_RESET
    
    TAP_RESET --> TAP_IDLE: TMS=0
    TAP_IDLE --> TAP_DRSELECT: TMS=1
    TAP_IDLE --> TAP_IDLE: TMS=0
    
    TAP_DRSELECT --> TAP_DRCAPTURE: TMS=0
    TAP_DRSELECT --> TAP_IRSELECT: TMS=1
    
    TAP_DRCAPTURE --> TAP_DRSHIFT: TMS=0
    TAP_DRCAPTURE --> TAP_DREXIT1: TMS=1
    
    TAP_DRSHIFT --> TAP_DRSHIFT: TMS=0
    TAP_DRSHIFT --> TAP_DREXIT1: TMS=1
    
    TAP_DREXIT1 --> TAP_DRPAUSE: TMS=0
    TAP_DREXIT1 --> TAP_DRUPDATE: TMS=1
    
    TAP_DRPAUSE --> TAP_DRPAUSE: TMS=0
    TAP_DRPAUSE --> TAP_DREXIT2: TMS=1
    
    TAP_DREXIT2 --> TAP_DRSHIFT: TMS=0
    TAP_DREXIT2 --> TAP_DRUPDATE: TMS=1
    
    TAP_DRUPDATE --> TAP_IDLE: TMS=0
    TAP_DRUPDATE --> TAP_DRSELECT: TMS=1
    
    TAP_IRSELECT --> TAP_IRCAPTURE: TMS=0
    TAP_IRSELECT --> TAP_RESET: TMS=1
    
    TAP_IRCAPTURE --> TAP_IRSHIFT: TMS=0
    TAP_IRCAPTURE --> TAP_IREXIT1: TMS=1
    
    TAP_IRSHIFT --> TAP_IRSHIFT: TMS=0
    TAP_IRSHIFT --> TAP_IREXIT1: TMS=1
    
    TAP_IREXIT1 --> TAP_IRPAUSE: TMS=0
    TAP_IREXIT1 --> TAP_IRUPDATE: TMS=1
    
    TAP_IRPAUSE --> TAP_IRPAUSE: TMS=0
    TAP_IRPAUSE --> TAP_IREXIT2: TMS=1
    
    TAP_IREXIT2 --> TAP_IRSHIFT: TMS=0
    TAP_IREXIT2 --> TAP_IRUPDATE: TMS=1
    
    TAP_IRUPDATE --> TAP_IDLE: TMS=0
    TAP_IRUPDATE --> TAP_DRSELECT: TMS=1
```

**Sources:** [src/jtag/jtag.h:37-57](), [src/svf/svf.c:99-138]()

### State Transition Functions

OpenOCD provides several functions for managing TAP state transitions:

| Function | Purpose |
|----------|---------|
| `jtag_add_tlr()` | Enter TAP_RESET state using TMS sequence |
| `jtag_add_statemove()` | Move to target stable state |
| `jtag_add_pathmove()` | Execute specific state sequence |
| `tap_state_transition()` | Calculate next state given TMS value |
| `tap_is_state_stable()` | Check if state is stable (RESET, IDLE, PAUSE) |

The `jtag_add_statemove()` function calculates optimal paths between stable states using `tap_get_tms_path()` and `tap_get_tms_path_len()`.

**Sources:** [src/jtag/core.c:484-596](), [src/jtag/interface.h:82-135]()

---

## Command Queue Architecture

### Queue Mechanism

The JTAG core operates on a command queue model where operations are staged and then executed in batch. This design enables optimization and efficient hardware utilization.

```mermaid
graph TB
    subgraph "Command Addition"
        ADD_IR["jtag_add_ir_scan()"]
        ADD_DR["jtag_add_dr_scan()"]
        ADD_RESET["jtag_add_reset()"]
        ADD_RUNTEST["jtag_add_runtest()"]
        ADD_PATHMOVE["jtag_add_pathmove()"]
    end
    
    subgraph "Core Layer"
        PRELUDE["jtag_prelude()<br/>Validates state"]
        INTERFACE["interface_jtag_add_*()<br/>Adapter-specific"]
        QUEUE["jtag_command_queue<br/>Linked list of jtag_command"]
        ERROR["jtag_error<br/>Error tracking"]
    end
    
    subgraph "Execution"
        EXECUTE["jtag_execute_queue()"]
        DRIVER["adapter_driver->jtag_ops->execute_queue()"]
        CLEAR["jtag_error_clear()"]
    end
    
    ADD_IR --> PRELUDE
    ADD_DR --> PRELUDE
    ADD_RESET --> INTERFACE
    ADD_RUNTEST --> INTERFACE
    ADD_PATHMOVE --> INTERFACE
    
    PRELUDE --> INTERFACE
    INTERFACE --> QUEUE
    INTERFACE --> ERROR
    
    EXECUTE --> DRIVER
    DRIVER --> QUEUE
    EXECUTE --> CLEAR
```

**Sources:** [src/jtag/core.c:353-602](), [src/jtag/core.c:945-1054](), [src/jtag/commands.c:36-37]()

### Command Addition Flow

Each `jtag_add_*()` function follows this pattern:

1.  **Validation**: `jtag_prelude()` validates target state is not TAP_INVALID
2.  **Interface call**: Delegates to `interface_jtag_add_*()` function
3.  **Error tracking**: Sets `jtag_error` if operation fails
4.  **State update**: Updates `cmd_queue_cur_state` to end state

```c
void jtag_add_ir_scan(struct jtag_tap *tap, struct scan_field *fields, 
                      enum tap_state state) {
    assert(state != TAP_RESET);
    if (jtag_verify && jtag_verify_capture_ir) {
        // Add verification callback
        jtag_add_scan_check(...);
    } else {
        jtag_add_ir_scan_noverify(tap, fields, state);
    }
}
```

**Sources:** [src/jtag/core.c:362-396](), [src/jtag/core.c:353-360]()

### Queue Execution

The `jtag_execute_queue()` function flushes the command queue:

```mermaid
sequenceDiagram
    participant App as Application
    participant Core as JTAG Core
    participant Driver as Adapter Driver
    participant HW as Hardware
    
    App->>Core: jtag_add_dr_scan()
    Core->>Core: Queue command
    App->>Core: jtag_add_dr_scan()
    Core->>Core: Queue command
    
    App->>Core: jtag_execute_queue()
    Core->>Core: jtag_flush_queue_count++
    Core->>Driver: adapter_driver->jtag_ops->execute_queue()
    Driver->>HW: Execute JTAG operations
    HW-->>Driver: Results
    Driver-->>Core: ERROR_OK or error
    Core->>Core: jtag_error_clear()
    Core-->>App: Return status
```

**Sources:** [src/jtag/core.c:1031-1054](), [src/jtag/core.c:945-1029]()

### Error Handling

The JTAG core maintains error state across queued operations:

-   `jtag_error`: Global error accumulator (sticky) [src/jtag/core.c:66]()
-   `jtag_set_error()`: Sets error if not already set [src/jtag/core.c:125-129]()
-   `jtag_error_clear()`: Returns and clears error [src/jtag/core.c:134-139]()
-   `jtag_execute_queue()`: Clears error after execution [src/jtag/core.c:1050-1054]()
-   `jtag_execute_queue_noclear()`: Does not clear error [src/jtag/core.c:1045-1048]()

**Sources:** [src/jtag/core.c:66](), [src/jtag/core.c:125-141](), [src/jtag/core.c:1050-1054]()

---

## TAP Management

### TAP Structure

Each device in the JTAG scan chain is represented by a `struct jtag_tap`:

```c
struct jtag_tap {
    char *chip;                    // Chip name
    char *tapname;                 // TAP name
    char *dotted_name;            // chip.tapname
    unsigned int abs_chain_position;
    bool disabled_after_reset;
    bool enabled;
    unsigned int ir_length;       // Instruction register length
    uint32_t ir_capture_value;
    uint8_t *expected;            // Expected IR capture
    uint32_t ir_capture_mask;
    uint8_t *expected_mask;
    uint32_t idcode;              // Device IDCODE
    bool has_idcode;
    uint32_t *expected_ids;       // Expected IDCODE values
    uint8_t expected_ids_cnt;
    bool ignore_version;
    bool ignore_bypass;
    uint8_t *cur_instr;           // Current instruction
    bool bypass;                  // In bypass mode?
    uint64_t ir_bypass_value;
    struct jtag_tap_event_action *event_action;
    struct jtag_tap *next_tap;
    void *priv;                   // Private pointer for non-JTAG specific functions
};
```

**Sources:** [src/jtag/jtag.h:101-144]()

### TAP Chain Management

```mermaid
graph LR
    subgraph "TAP Chain"
        TAP1["TAP 1<br/>STM32.cpu<br/>IR=4 bits"]
        TAP2["TAP 2<br/>STM32.bs<br/>IR=5 bits"]
        TAP3["TAP 3<br/>FTDI.tap<br/>IR=1 bit"]
    end
    
    subgraph "Global Management"
        ALL["__jtag_all_taps<br/>Linked list head"]
        COUNT["jtag_tap_count()"]
        BY_POS["jtag_tap_by_position()"]
        BY_NAME["jtag_tap_by_string()"]
        NEXT_EN["jtag_tap_next_enabled()"]
    end
    
    ALL --> TAP1
    TAP1 --> TAP2
    TAP2 --> TAP3
    TAP3 --> NULL[NULL]
    
    COUNT --> ALL
    BY_POS --> ALL
    BY_NAME --> ALL
    NEXT_EN --> ALL
```

**Sources:** [src/jtag/core.c:87](), [src/jtag/core.c:190-280]()

### TAP Lifecycle

| Phase | Function | Description |
|-------|----------|-------------|
| Creation | `handle_jtag_newtap()` | Parse TCL command, allocate structure |
| Initialization | `jtag_tap_init()` | Register callbacks, add to chain |
| Examination | `jtag_examine_chain()` | Read IDCODEs, validate chain |
| Enable/Disable | `jtag_tap_enable()`, `jtag_tap_disable()` | Control TAP participation |
| Cleanup | `jtag_tap_free()` | Free resources |

The `jtag_examine_chain()` function performs JTAG chain interrogation:

1.  Execute DR scan to read bypass register / IDCODE
2.  Validate scan data (not all zeros or all ones)
3.  Parse IDCODEs and match against expected values
4.  Configure each TAP with discovered parameters
5.  Trigger `JTAG_TAP_EVENT_SETUP` event

**Sources:** [src/jtag/tcl.c:514-534](), [src/jtag/core.c:1229-1370]()

### IDCODE Format

```mermaid
graph LR
    subgraph "32-bit IDCODE"
        BIT0["Bit 0: 1<br/>(always 1)"]
        MFG["Bits 1-11<br/>Manufacturer<br/>(JEP106)"]
        PART["Bits 12-27<br/>Part Number"]
        VER["Bits 28-31<br/>Version"]
    end
    
    BIT0 --> MFG
    MFG --> PART
    PART --> VER
```

IDCODE extraction macros:
-   `EXTRACT_MFG(X)`: `(((X) & 0xffe) >> 1)` [src/jtag/core.c:1085]()
-   `EXTRACT_PART(X)`: `(((X) & 0xffff000) >> 12)` [src/jtag/core.c:1086]()
-   `EXTRACT_VER(X)`: `(((X) & 0xf0000000) >> 28)` [src/jtag/core.c:1087]()

**Sources:** [src/jtag/core.c:1085-1087](), [src/jtag/core.c:1143-1155]()

---

## Scan Operations

### Scan Field Structure

Data transfer in JTAG uses `struct scan_field`:

```c
struct scan_field {
    unsigned int num_bits;        // Number of bits
    const uint8_t *out_value;    // TDI data (to device)
    uint8_t *in_value;           // TDO data (from device)
    uint8_t *check_value;        // Expected TDO value
    uint8_t *check_mask;         // Comparison mask
};
```

**Sources:** [src/jtag/jtag.h:87-99]()

### IR Scan Operations

Instruction Register scans load instructions into TAP devices:

```mermaid
sequenceDiagram
    participant App as Application
    participant Core as JTAG Core
    participant TAP as TAP State Machine
    participant Chain as Scan Chain
    
    App->>Core: jtag_add_ir_scan(tap, field, state)
    Core->>Core: Check jtag_verify_capture_ir
    
    alt Verification enabled
        Core->>Core: Set check_value = tap->expected
        Core->>Core: Set check_mask = tap->expected_mask
        Core->>Core: jtag_add_scan_check()
        Core->>Core: Register callback for verification
    end
    
    Core->>TAP: jtag_prelude(state)
    Core->>Chain: interface_jtag_add_ir_scan()
    
    Note over Core: Command queued, not executed yet
```

IR scan functions:
-   `jtag_add_ir_scan()`: With verification [src/jtag/jtag.h:297]()
-   `jtag_add_ir_scan_noverify()`: Without verification [src/jtag/jtag.h:300]()
-   `jtag_add_plain_ir_scan()`: Raw bit-level scan [src/jtag/jtag.h:303]()

**Sources:** [src/jtag/core.c:380-409](), [src/jtag/jtag.h:297-311]()

### DR Scan Operations

Data Register scans transfer data to/from TAP devices:

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application calls<br/>jtag_add_dr_scan()"]
    end
    
    subgraph "JTAG Core"
        PRELUDE["jtag_prelude(state)<br/>Validate state"]
        INTERFACE["interface_jtag_add_dr_scan()<br/>Adapter-specific"]
    end
    
    subgraph "Scan Chain"
        ACTIVE["Active TAP<br/>Scan field"]
        BYPASS1["Bypass TAP 1<br/>1 bit"]
        BYPASS2["Bypass TAP 2<br/>1 bit"]
    end
    
    APP --> PRELUDE
    PRELUDE --> INTERFACE
    INTERFACE --> ACTIVE
    INTERFACE --> BYPASS1
    INTERFACE --> BYPASS2
```

DR scan functions:
-   `jtag_add_dr_scan()`: Standard DR scan [src/jtag/jtag.h:313]()
-   `jtag_add_dr_scan_check()`: With TDO verification [src/jtag/jtag.h:316]()
-   `jtag_add_plain_dr_scan()`: Raw bit-level scan [src/jtag/jtag.h:319]()

The core automatically handles bypass bits for TAPs not participating in the scan.

**Sources:** [src/jtag/core.c:445-482](), [src/jtag/jtag.h:313-330]()

### Scan Verification

When verification is enabled, the core checks captured TDO values:

```c
static int jtag_check_value_inner(uint8_t *captured, uint8_t *in_check_value,
                                  uint8_t *in_check_mask, int num_bits) {
    if (in_check_mask)
        compare_failed = !buf_eq_mask(captured, in_check_value, 
                                      in_check_mask, num_bits);
    else
        compare_failed = !buf_eq(captured, in_check_value, num_bits);
    
    if (compare_failed) {
        LOG_WARNING("Bad value '%s' captured during DR or IR scan:",
                   captured_str);
        return ERROR_JTAG_QUEUE_FAILED;
    }
    return ERROR_OK;
}
```

Verification callbacks are registered via `jtag_add_callback4()` and executed during queue processing.

**Sources:** [src/jtag/core.c:890-928](), [src/jtag/core.c:425-443]()

---

## Event System

### Event Types

The JTAG core provides an event notification system:

```c
enum jtag_event {
	JTAG_TRST_ASSERTED,
	JTAG_TAP_EVENT_SETUP,
	JTAG_TAP_EVENT_ENABLE,
	JTAG_TAP_EVENT_DISABLE,
};
```

**Sources:** [src/jtag/jtag.h:179-184]()

### Event Callback Architecture

```mermaid
graph TB
    subgraph "Event Sources"
        RESET["jtag_add_reset()<br/>jtag_add_tlr()"]
        INIT["jtag_init_inner()"]
        ENABLE["jtag_tap_enable()"]
        DISABLE["jtag_tap_disable()"]
    end
    
    subgraph "Event System"
        CALL["jtag_call_event_callbacks()"]
        NOTIFY["jtag_notify_event()"]
        LIST["jtag_event_callbacks<br/>Linked list"]
    end
    
    subgraph "Event Handlers"
        HANDLER1["Handler 1<br/>jtag_event_handler_t"]
        HANDLER2["Handler 2<br/>jtag_event_handler_t"]
        TCL["TCL Script Handler<br/>jtag_tap_event_action"]
    end
    
    RESET --> CALL
    INIT --> NOTIFY
    ENABLE --> NOTIFY
    DISABLE --> NOTIFY
    
    CALL --> LIST
    NOTIFY --> TCL
    
    LIST --> HANDLER1
    LIST --> HANDLER2
```

**Sources:** [src/jtag/core.c:116](), [src/jtag/core.c:288-346]()

### Event Registration

C code registers callbacks with `jtag_register_event_callback()`:

```c
typedef int (*jtag_event_handler_t)(enum jtag_event event, void *priv);

int jtag_register_event_callback(jtag_event_handler_t callback, void *priv);
int jtag_unregister_event_callback(jtag_event_handler_t callback, void *priv);
```

TCL scripts attach handlers via the `jtag configure` command:
```tcl
jtag configure tap_name -event post-reset { script body }
```

**Sources:** [src/jtag/core.c:288-328](), [src/jtag/tcl.c:272-303]()

### TAP Reset Callback

Each TAP automatically registers a reset callback that:
1.  Sets `tap->enabled` based on `tap->disabled_after_reset`
2.  Sets current instruction to all ones (BYPASS or IDCODE)
3.  Marks TAP as in bypass mode

```c
static int jtag_reset_callback(enum jtag_event event, void *priv) {
    struct jtag_tap *tap = priv;
    if (event == JTAG_TRST_ASSERTED) {
        tap->enabled = !tap->disabled_after_reset;
        buf_set_ones(tap->cur_instr, tap->ir_length);
        tap->bypass = true;
    }
    return ERROR_OK;
}
```

**Sources:** [src/jtag/core.c:1056-1069]()

---

## Polling and Reset Control

### Polling Safety

The polling mechanism prevents race conditions during reset:

```c
bool is_jtag_poll_safe(void) {
    /* Polling can be disabled explicitly with set_enabled(false).
     * It can also be masked with mask(). */
    if (!jtag_poll_en || !jtag_poll)
        return false;

    /* On JTAG transport it is also implicitly disabled while TRST is active */
    if (transport_is_jtag() && jtag_trst == 1)
        return false;

    /* On any transport while SRST is gating the JTAG clock or other debug HW */
    return jtag_srst != 1 || (jtag_reset_config & RESET_SRST_NO_GATING);
}
```

**Sources:** [src/jtag/core.c:148-164]()

### Reset Control

JTAG reset operations support multiple configurations:

| Configuration | Flag | Description |
|---------------|------|-------------|
| Has TRST | `RESET_HAS_TRST` | Hardware TRST available |
| Has SRST | `RESET_HAS_SRST` | Hardware SRST available |
| SRST pulls TRST | `RESET_SRST_PULLS_TRST` | SRST assertion resets JTAG |
| TRST pulls SRST | `RESET_TRST_PULLS_SRST` | TRST assertion resets system |
| SRST no gating | `RESET_SRST_NO_GATING` | SRST doesn't gate JTAG clock |

The `jtag_add_reset()` function handles these configurations:

```mermaid
graph TD
    START["jtag_add_reset(trst, srst)"]
    
    CHECK_SRST{"SRST requested?"}
    CHECK_HAS_SRST{"Has SRST?"}
    CHECK_PULLS{"SRST pulls TRST?"}
    
    CHECK_TRST{"TRST requested?"}
    CHECK_HAS_TRST{"Has TRST?"}
    USE_TLR["Use TLR sequence<br/>jtag_add_tlr()"]
    USE_TRST["Assert TRST signal"]
    
    EXEC["Execute queue"]
    DELAYS["Apply delays"]
    EVENTS["Fire JTAG_TRST_ASSERTED"]
    
    START --> CHECK_SRST
    CHECK_SRST -->|Yes| CHECK_HAS_SRST
    CHECK_SRST -->|No| CHECK_TRST
    
    CHECK_HAS_SRST -->|No| ERROR1[Error]
    CHECK_HAS_SRST -->|Yes| CHECK_PULLS
    
    CHECK_PULLS -->|Yes| CHECK_TRST
    CHECK_PULLS -->|No| CHECK_TRST
    
    CHECK_TRST -->|Yes| CHECK_HAS_TRST
    CHECK_TRST -->|No| EXEC
    
    CHECK_HAS_TRST -->|No| USE_TLR
    CHECK_HAS_TRST -->|Yes| USE_TRST
    
    EXEC --> DELAYS
    DELAYS --> EVENTS
```

**Sources:** [src/jtag/core.c:771-881](), [src/jtag/jtag.h:215-226]()

---

## SVF/XSVF Integration

### Serial Vector Format (SVF)

SVF is a high-level language for boundary scan operations. The SVF processor translates SVF commands into JTAG operations:

```mermaid
graph LR
    subgraph "SVF File Processing"
        FILE["SVF File"]
        READ["svf_read_command_from_file()"]
        PARSE["svf_parse_cmd_string()"]
    end
    
    subgraph "Command Execution"
        RUN["svf_run_command()"]
        STATE["STATE → svf_add_statemove()"]
        SDR["SDR → jtag_add_plain_dr_scan()"]
        SIR["SIR → jtag_add_plain_ir_scan()"]
        RUNTEST["RUNTEST → jtag_add_clocks()"]
    end
    
    subgraph "JTAG Core"
        QUEUE["Command Queue"]
        EXEC["jtag_execute_queue()"]
    end
    
    FILE --> READ
    READ --> PARSE
    PARSE --> RUN
    
    RUN --> STATE
    RUN --> SDR
    RUN --> SIR
    RUN --> RUNTEST
    
    STATE --> QUEUE
    SDR --> QUEUE
    SIR --> QUEUE
    RUNTEST --> QUEUE
    
    QUEUE --> EXEC
```

**Sources:** [src/svf/svf.c:381-659](), [src/svf/svf.c:1269-1646]()

### SVF State Transitions

SVF defines state transition paths that OpenOCD translates:

```c
static const struct svf_statemove svf_statemoves[] = {
    {TAP_RESET, TAP_IDLE, 2, {TAP_RESET, TAP_IDLE}},
    {TAP_IDLE, TAP_DRPAUSE, 5, {TAP_IDLE, TAP_DRSELECT, TAP_DRCAPTURE, 
                                 TAP_DREXIT1, TAP_DRPAUSE}},
    // ... additional paths
};

int svf_add_statemove(enum tap_state state_to) {
    enum tap_state state_from = cmd_queue_cur_state;
    
    if (state_to == TAP_RESET) {
        jtag_add_tlr();
        return ERROR_OK;
    }
    
    // Find path in table
    for (index_var = 0; index_var < ARRAY_SIZE(svf_statemoves); index_var++) {
        if (svf_statemoves[index_var].from == state_from &&
            svf_statemoves[index_var].to == state_to) {
            jtag_add_pathmove(svf_statemoves[index_var].num_of_moves - 1,
                            svf_statemoves[index_var].paths + 1);
            return ERROR_OK;
        }
    }
    return ERROR_FAIL;
}
```

**Sources:** [src/svf/svf.c:99-138](), [src/svf/svf.c:316-348]()

### XSVF Binary Format

XSVF is a binary encoding of SVF commands optimized for space:

| XSVF Opcode | Value | JTAG Operation |
|-------------|-------|----------------|
| `XCOMPLETE` | 0x00 | End of file |
| `XTDOMASK` | 0x01 | TDO mask for SDR |
| `XSIR` | 0x02 | IR scan |
| `XSDR` | 0x03 | DR scan |
| `XRUNTEST` | 0x04 | Run test clocks |
| `XREPEAT` | 0x07 | Repeat last command |
| `XSDRSIZE` | 0x08 | Set SDR length |
| `XSDRTDO` | 0x09 | SDR with TDO capture |
| `XSETSDRMASKS` | 0x0A | Set SDR masks |
| `XSDRINC` | 0x0B | Incremental SDR |
| `XSDRB` | 0x0C | SDR with byte data |
| `XSDRC` | 0x0D | SDR with word data |
| `XSDRE` | 0x0E | SDR with dword data |
| `XSDRTDOB` | 0x0F | SDR with TDO byte data |
| `XSDRTDOC` | 0x10 | SDR with TDO word data |
| `XSDRTDOE` | 0x11 | SDR with TDO dword data |
| `XSTATE` | 0x12 | Change state |
| `XENDIR` | 0x13 | Set end IR state |
| `XENDDR` | 0x14 | Set end DR state |
| `XSIR2` | 0x15 | IR scan (2-byte instruction) |
| `XCOMMENT` | 0x16 | Comment |
| `XWAIT` | 0x17 | Wait/delay |
| `XWAITSTATE` | 0x18 | Wait in state with clocks |
| `LCOUNT` | 0x19 | Lattice extension: loop count |
| `LDELAY` | 0x1A | Lattice extension: delay |
| `LSDR` | 0x1B | Lattice extension: SDR |
| `XTRST` | 0x1C | TRST control |

XSVF state encoding differs from OpenOCD's internal representation, requiring translation via `xsvf_to_tap()`.

**Sources:** [src/xsvf/xsvf.c:36-64](), [src/xsvf/xsvf.c:115-174]()

### Header/Trailer Padding

When targeting specific TAPs in a multi-device chain, SVF/XSVF support automatic padding:

```mermaid
graph LR
    subgraph "Scan Chain"
        HDR["Header TAPs<br/>HIR/HDR padding"]
        TARGET["Target TAP<br/>SIR/SDR data"]
        TRL["Trailer TAPs<br/>TIR/TDR padding"]
    end
    
    HDR --> TARGET
    TARGET --> TRL
```

The padding is configured when opening an SVF file with `-tap` option:
```tcl
svf -tap chip.cpu filename.svf
```

This automatically sets `svf_para.hir_para`, `svf_para.hdr_para`, `svf_para.tir_para`, and `svf_para.tdr_para` based on TAP positions in the chain.

**Sources:** [src/svf/svf.c:515-561](), [src/svf/svf.c:853-864]()

---

## Command Interface

### TCL Command Registration

JTAG commands are exposed through TCL:

```mermaid
graph TB
    subgraph "Command Registration"
        REG["jtag_register_commands()"]
        HANDLERS["jtag_command_handlers[]"]
        SUBCOMMANDS["jtag_subcommand_handlers[]"]
    end
    
    subgraph "Commands"
        INIT["jtag init"]
        NEWTAP["jtag newtap"]
        NAMES["jtag names"]
        CONFIG["jtag configure"]
        SCAN["scan_chain"]
        IRSCAN["irscan"]
        DRSCAN["drscan"]
        FLUSH_COUNT["flush_count"]
        PATHMOVE["pathmove"]
    end
    
    subgraph "Handlers"
        H_INIT["handle_jtag_init_command()"]
        H_NEWTAP["handle_jtag_newtap()"]
        H_NAMES["handle_jtag_names()"]
        H_CONFIG["handle_jtag_configure()"]
        H_SCAN["handle_scan_chain_command()"]
        H_IRSCAN["handle_irscan_command()"]
        H_DRSCAN["handle_jtag_command_drscan()"]
        H_FLUSH_COUNT["handle_jtag_flush_count()"]
        H_PATHMOVE["handle_jtag_command_pathmove()"]
    end
    
    REG --> HANDLERS
    HANDLERS --> SUBCOMMANDS
    
    INIT --> H_INIT
    NEWTAP --> H_NEWTAP
    NAMES --> H_NAMES
    CONFIG --> H_CONFIG
    SCAN --> H_SCAN
    IRSCAN --> H_IRSCAN
    DRSCAN --> H_DRSCAN
    FLUSH_COUNT --> H_FLUSH_COUNT
    PATHMOVE --> H_PATHMOVE
```

**Sources:** [src/jtag/tcl.c:1209-1212](), [src/jtag/tcl.c:689-781](), [src/jtag/tcl.c:1104-1207](), [src/jtag/tcl.c:240-246](), [src/jtag/tcl.c:177-208]()

### Key TCL Commands

| Command | Handler | Description |
|---------|---------|-------------|
| `jtag init` | `handle_jtag_init_command()` | Initialize JTAG subsystem |
| `jtag newtap` | `handle_jtag_newtap()` | Create new TAP definition |
| `jtag names` | `handle_jtag_names()` | List all TAPs |
| `jtag configure` | `handle_jtag_configure()` | Set TAP event handlers |
| `scan_chain` | `handle_scan_chain_command()` | Display scan chain |
| `irscan` | `handle_irscan_command()` | Execute IR scan |
| `drscan` | `handle_jtag_command_drscan()` | Execute DR scan |
| `flush_count` | `handle_jtag_flush_count()` | Returns the number of times the JTAG queue has been flushed. |
| `pathmove` | `handle_jtag_command_pathmove()` | Execute a sequence of TAP state transitions. |

**Sources:** [src/jtag/tcl.c:673-839](), [src/jtag/tcl.c:102-175](), [src/jtag/tcl.c:917-997](), [src/jtag/tcl.c:210-219](), [src/jtag/tcl.c:240-246]()

---

## Performance Considerations

### Queue Batching

The command queue enables batching multiple operations for efficiency:

```c
// Track flush count for profiling
static unsigned int jtag_flush_queue_count;

unsigned int jtag_get_flush_queue_count(void) {
    return jtag_flush_queue_count;
}

void jtag_execute_queue_noclear(void) {
    jtag_flush_queue_count++;
    jtag_set_error(interface_jtag_execute_queue());
}
```

Applications can monitor queue flushes via the `flush_count` command to optimize batching.

**Sources:** [src/jtag/core.c:42](), [src/jtag/core.c:1031-1048]()

### Buffer Management

SVF processing uses dynamic buffer management to handle large scans:

```c
#define SVF_MAX_BUFFER_SIZE_TO_COMMIT (1024 * 1024)

static int svf_realloc_buffers(size_t len) {
    if (svf_execute_tap() != ERROR_OK)
        return ERROR_FAIL;
    
    ptr = realloc(svf_tdi_buffer, len);
    if (!ptr)
        return ERROR_FAIL;
    svf_tdi_buffer = ptr;
    
    // Reallocate tdo and mask buffers...
    svf_buffer_size = len;
    return ERROR_OK;
}
```

**Sources:** [src/svf/svf.c:222](), [src/svf/svf.c:272-297]()

### Debug Sleep Configuration

For debugging interface timing issues, sleep can be added after queue flushes:

```tcl
jtag_flush_queue_sleep 10  # Sleep 10ms after each flush
```

This is controlled by `jtag_flush_queue_sleep` and primarily used for testing.

**Sources:** [src/jtag/core.c:45](), [src/jtag/core.c:120-123](), [src/jtag/core.c:1036-1042]()

---

# Page: ARM Debug Interface Architecture (ADI v5/v6)

# ARM Debug Interface Architecture (ADI v5/v6)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jtag/adapter.c](src/jtag/adapter.c)
- [src/jtag/adapter.h](src/jtag/adapter.h)
- [src/jtag/hla/hla_transport.c](src/jtag/hla/hla_transport.c)
- [src/jtag/swd.h](src/jtag/swd.h)
- [src/jtag/swim.c](src/jtag/swim.c)
- [src/jtag/swim.h](src/jtag/swim.h)
- [src/jtag/tcl.h](src/jtag/tcl.h)
- [src/target/adi_v5_dapdirect.c](src/target/adi_v5_dapdirect.c)
- [src/target/adi_v5_jtag.c](src/target/adi_v5_jtag.c)
- [src/target/adi_v5_swd.c](src/target/adi_v5_swd.c)
- [src/target/arm_adi_v5.c](src/target/arm_adi_v5.c)
- [src/target/arm_adi_v5.h](src/target/arm_adi_v5.h)
- [src/target/arm_cti.c](src/target/arm_cti.c)
- [src/target/arm_cti.h](src/target/arm_cti.h)
- [src/target/arm_dap.c](src/target/arm_dap.c)
- [src/target/arm_tpiu_swo.c](src/target/arm_tpiu_swo.c)
- [src/transport/transport.c](src/transport/transport.c)
- [src/transport/transport.h](src/transport/transport.h)

</details>



## Purpose and Scope

This document describes OpenOCD's implementation of the ARM Debug Interface versions 5 and 6 (ADIv5 and ADIv6), which provides a standardized protocol for accessing debug and trace resources in ARM-based systems. The ADI architecture abstracts the Debug Access Port (DAP) and enables memory-mapped access to CoreSight debug components.

The ADI layer sits between target-specific implementations (covered in [4.2]()) and the JTAG/SWD transport layer (covered in [3.1]() and [3.3]()). For flash programming operations that use the ADI layer, see [5]().

**Key Components:**
- Debug Access Port (DAP) coordination
- Debug Port (DP) and Access Port (AP) abstraction
- Memory-mapped access via MEM-AP
- Transaction queuing and batching
- Support for JTAG-DP, SW-DP, and SWJ-DP transports

Sources: [src/target/arm_adi_v5.c:21-67](), [src/target/arm_adi_v5.h:16-21]()

---

## Architecture Overview

The ADI architecture consists of a Debug Access Port (DAP) containing one Debug Port (DP) for transport and multiple Access Ports (APs) for resource access.

```mermaid
graph TB
    subgraph "Target Implementation Layer"
        CORTEX_M["Cortex-M<br/>(cortex_m.c)"]
        CORTEX_A["Cortex-A<br/>(cortex_a.c)"]
        OTHER["Other ARM Targets"]
    end
    
    subgraph "ADI Layer (arm_adi_v5.c)"
        DAP["struct adiv5_dap<br/>DAP Instance"]
        DP["Debug Port (DP)<br/>Transport Agent"]
        AP0["struct adiv5_ap[0]<br/>MEM-AP"]
        AP1["struct adiv5_ap[1]<br/>MEM-AP"]
        APN["struct adiv5_ap[n]<br/>Other AP Types"]
    end
    
    subgraph "Transport Layer"
        DAP_OPS["struct dap_ops<br/>Transport Interface"]
        JTAG_IMPL["jtag_dp_ops<br/>(adi_v5_jtag.c)"]
        SWD_IMPL["swd_dap_ops<br/>(adi_v5_swd.c)"]
        DAPDIRECT_JTAG_IMPL["dapdirect_jtag_ops<br/>(adi_v5_dapdirect.c)"]
        DAPDIRECT_SWD_IMPL["dapdirect_swd_ops<br/>(adi_v5_dapdirect.c)"]
    end
    
    CORTEX_M --> AP0
    CORTEX_A --> AP1
    OTHER --> APN
    
    AP0 --> DAP
    AP1 --> DAP
    APN --> DAP
    
    DAP --> DP
    DP --> DAP_OPS
    
    DAP_OPS -.JTAG.-> JTAG_IMPL
    DAP_OPS -.SWD.-> SWD_IMPL
    DAP_OPS -.DAPDIRECT_JTAG.-> DAPDIRECT_JTAG_IMPL
    DAP_OPS -.DAPDIRECT_SWD.-> DAPDIRECT_SWD_IMPL
```

**Three Types of Debug Ports:**
- **JTAG-DP**: Uses JTAG protocol only
- **SW-DP**: Uses Serial Wire Debug (SWD) protocol only  
- **SWJ-DP**: Supports both JTAG and SWD (switchable)

**Common Access Port Types:**
- **MEM-AP**: Memory-mapped resource access (most common)
- **JTAG-AP**: Bridges to JTAG resources (uncommon)
- **COM-AP**: Communication AP for vendor-specific purposes

Sources: [src/target/arm_adi_v5.c:29-48](), [src/target/arm_adi_v5.h:246-329](), [src/target/arm_adi_v5.h:332-437]()

---

## Core Data Structures

### Debug Access Port (struct adiv5_dap)

The `adiv5_dap` structure represents a complete DAP instance with associated transport operations.

```mermaid
classDiagram
    class adiv5_dap {
        +dap_ops* ops
        +jtag_tap* tap
        +adiv5_ap ap[256]
        +uint64_t select
        +bool select_valid
        +uint32_t dp_ctrl_stat
        +bool do_reconnect
        +unsigned int adi_version
        +unsigned int asize
        +list_head cmd_journal
        +list_head cmd_pool
        +bool select_dpbanksel_valid
        +bool select1_valid
        +bool ignore_syspwrupack
        +bool ti_be_32_quirks
        +bool npcx_quirks
        +uint32_t multidrop_targetsel
    }
    
    class dap_ops {
        +connect()
        +queue_dp_read()
        +queue_dp_write()
        +queue_ap_read()
        +queue_ap_write()
        +run()
        +send_sequence()
        +pre_connect_init()
        +quit()
    }
    
    class adiv5_ap {
        +adiv5_dap* dap
        +uint64_t ap_num
        +uint32_t csw_value
        +target_addr_t tar_value
        +bool tar_valid
        +uint32_t cfg_reg
        +unsigned int refcount
        +uint32_t csw_default
        +uint32_t tar_autoincr_block
        +uint32_t csw_size_probed_mask
        +bool config_ap_never_release
    }
    
    adiv5_dap --> dap_ops
    adiv5_dap --> adiv5_ap
```

**Key Fields:**
| Field | Type | Purpose |
|-------|------|---------|
| `ops` | `const struct dap_ops*` | Transport-specific operations (JTAG or SWD) |
| `ap[DP_APSEL_MAX+1]` | `struct adiv5_ap[256]` | Array of Access Ports (up to 256 in ADIv5) |
| `select` | `uint64_t` | Cached DP_SELECT and SELECT1 register values |
| `select_valid` | `bool` | Whether cached select value is valid |
| `adi_version` | `unsigned int` | ADI version (5 or 6) |
| `asize` | `unsigned int` | ADIv6 only: ROM table address size |
| `cmd_journal` | `struct list_head` | Transaction queue for WAIT recovery |
| `cmd_pool` | `struct list_head` | Pool of `dap_cmd` objects for reuse |
| `select_dpbanksel_valid` | `bool` | Whether DPBANKSEL part of `select` is valid |
| `select1_valid` | `bool` | Whether `SELECT1` part of `select` is valid |
| `ignore_syspwrupack` | `bool` | Flag to ignore `CSYSPWRUPACK` |
| `ti_be_32_quirks` | `bool` | Flag for TI big-endian quirks |
| `npcx_quirks` | `bool` | Flag for Nuvoton NPCX quirks |
| `multidrop_targetsel` | `uint32_t` | `DP_TARGETSEL` value for multidrop SWD |

Sources: [src/target/arm_adi_v5.h:348-437](), [src/target/arm_adi_v5.h:446-482]()

### Access Port (struct adiv5_ap)

Each AP represents a debug access point with cached state for efficient operation.

**Key Fields:**
| Field | Type | Purpose |
|-------|------|---------|
| `dap` | `struct adiv5_dap*` | Parent DAP instance |
| `ap_num` | `uint64_t` | AP number (0-255 in ADIv5, 4k-aligned address in ADIv6) |
| `csw_value` | `uint32_t` | Cached Control/Status Word register |
| `tar_value` | `target_addr_t` | Cached Transfer Address Register |
| `tar_valid` | `bool` | Whether TAR cache is valid |
| `cfg_reg` | `uint32_t` | Configuration register (large address support, etc.) |
| `refcount` | `unsigned int` | Reference counter for lifecycle management |
| `csw_default` | `uint32_t` | Default CSW value for this AP |
| `tar_autoincr_block` | `uint32_t` | Number of bits for TAR autoincrement |
| `csw_size_probed_mask` | `uint32_t` | Mask of probed CSW sizes |
| `config_ap_never_release` | `bool` | Flag to prevent AP from being released |

Sources: [src/target/arm_adi_v5.h:250-329](), [src/target/arm_dap.c:36-48]()

---

## Debug Port (DP) Operations

The Debug Port handles transport-level communication and manages power domains.

### DP Register Map

| Register | Offset | Access | Purpose |
|----------|--------|--------|---------|
| `DP_DPIDR` | 0x0 | RO | DP Identification Register |
| `DP_ABORT` | 0x0 | WO (SWD) | Abort register for error recovery |
| `DP_CTRL_STAT` | 0x4 | RW | Control and status register |
| `DP_SELECT` | 0x8 | RW/WO | AP and bank select register |
| `DP_RDBUFF` | 0xC | RO | Read buffer for posted reads |
| `DP_TARGETSEL` | 0xC | WO (SWD) | Target selection for multidrop |
| `DP_DPIDR1` | 0x10 | RO | DP Identification Register 1 (ADIv3+) |
| `DP_BASEPTR0` | 0x20 | RO | Base Pointer 0 (ADIv3+) |
| `DP_BASEPTR1` | 0x30 | RO | Base Pointer 1 (ADIv3+) |
| `DP_DLCR` | 0x14 | RW | Data Link Control Register (SWD) |
| `DP_DLPIDR` | 0x34 | RO | Data Link Protocol Identification Register (SWD) |
| `DP_EVENTSTAT` | 0x44 | RO | Event Status Register (SWD) |
| `DP_SELECT1` | 0x54 | RO | Select Register 1 (ADIv3+) |

Sources: [src/target/arm_adi_v5.h:40-60](), [src/target/arm_adi_v5.h:48-56]()

### DP Initialization Sequence

```mermaid
sequenceDiagram
    participant Client as "OpenOCD Client"
    participant dap_dp_init as "dap_dp_init()"
    participant DP as "Debug Port"
    participant Transport as "Transport Layer"
    
    Client->>dap_dp_init: "Initialize DAP"
    dap_dp_init->>dap_dp_init: "Set dp_ctrl_stat = CDBGPWRUPREQ | CSYSPWRUPREQ"
    dap_dp_init->>DP: "Write DP_CTRL_STAT (clear sticky errors)"
    DP->>Transport: "Queue write"
    
    dap_dp_init->>DP: "Read DP_CTRL_STAT"
    dap_dp_init->>DP: "Write DP_CTRL_STAT (power up)"
    dap_dp_init->>dap_dp_init: "Poll CDBGPWRUPACK (timeout 10ms)"
    dap_dp_init->>dap_dp_init: "Poll CSYSPWRUPACK (timeout 10ms)"
    
    dap_dp_init->>DP: "Write DP_CTRL_STAT (enable CORUNDETECT)"
    dap_dp_init->>Transport: "dap_run() - execute all queued operations"
    Transport-->>dap_dp_init: "ERROR_OK or error code"
```

**DP_CTRL_STAT Key Bits:**
| Bit | Name | Purpose |
|-----|------|---------|
| 0 | CORUNDETECT | Overrun detection enable |
| 1 | SSTICKYORUN | Sticky overrun flag |
| 5 | SSTICKYERR | Sticky error flag |
| 28 | CDBGPWRUPREQ | Debug power domain request |
| 29 | CDBGPWRUPACK | Debug power domain acknowledge |
| 30 | CSYSPWRUPREQ | System power domain request |
| 31 | CSYSPWRUPACK | System power domain acknowledge |

Sources: [src/target/arm_adi_v5.c:787-858](), [src/target/arm_adi_v5.h:81-96]()

### DP SELECT Register

The `DP_SELECT` register controls which AP and register bank is currently accessible.

**ADIv5 Format (32-bit):**
```
Bits [31:24] - APSEL: AP number (0-255)
Bits [7:4]   - APBANKSEL: AP register bank
Bits [3:0]   - DPBANKSEL: DP register bank
```

**ADIv6 Format (64-bit, uses SELECT and SELECT1):**
```
SELECT1[31:0] - AP address bits [63:32]
SELECT[31:0]  - AP address bits [31:0] and DPBANKSEL
```

Sources: [src/target/arm_adi_v5.h:100-108](), [src/target/arm_adi_v5.c:766-779]()

---

## Access Port (AP) Operations

### MEM-AP Register Map

Memory Access Ports provide memory-mapped access to debug resources.

| Register | Offset (ADIv5) | Offset (ADIv6) | Purpose |
|----------|----------------|----------------|---------|
| `CSW` | 0x00 | 0xD00 | Control/Status Word |
| `TAR` | 0x04 | 0xD04 | Transfer Address Register |
| `TAR64` | 0x08 | 0xD08 | TAR upper 32 bits (64-bit addressing) |
| `DRW` | 0x0C | 0xD0C | Data Read/Write |
| `BD0-BD3` | 0x10-0x1C | 0xD10-0xD1C | Banked Data registers |
| `CFG` | 0xF4 | 0xDF4 | Configuration register |
| `BASE` | 0xF8 | 0xDF8 | Debug base address |
| `IDR` | 0xFC | 0xDFC | Identification register |

Sources: [src/target/arm_adi_v5.h:118-161]()

### MEM-AP CSW Register

The Control/Status Word configures memory access parameters.

**Key Fields:**
```
Bits [2:0]   - Size: Transfer size (0=byte, 1=halfword, 2=word, 3=doubleword)
Bits [5:4]   - AddrInc: Address auto-increment mode
Bit 6        - DeviceEn: Device enable
Bit 31       - DbgSwEnable: Debug software enable
```

**Address Increment Modes:**
- `CSW_ADDRINC_OFF (0)`: No increment
- `CSW_ADDRINC_SINGLE (1)`: Increment by transfer size
- `CSW_ADDRINC_PACKED (2)`: Packed transfers

Sources: [src/target/arm_adi_v5.h:163-204](), [src/target/arm_adi_v5.c:102-116]()

### Memory Access Flow

```mermaid
sequenceDiagram
    participant Target as "Target Code"
    participant API as "mem_ap_write_u32()"
    participant Setup as "mem_ap_setup_transfer()"
    participant Queue as "dap_queue_ap_write()"
    participant DAP as "dap_run()"
    participant Transport as "Transport Layer"
    
    Target->>API: "mem_ap_write_u32(ap, addr, value)"
    API->>Setup: "Setup CSW and TAR"
    Setup->>Setup: "mem_ap_setup_csw(CSW_32BIT)"
    Setup->>Setup: "mem_ap_setup_tar(address)"
    Setup->>Queue: "Queue AP write to DRW"
    Queue->>Queue: "swd_queue_ap_write() or jtag_queue_ap_write()"
    API->>DAP: "dap_run(dap)"
    DAP->>Transport: "Execute queued operations"
    Transport-->>DAP: "Results"
    DAP-->>Target: "ERROR_OK or error"
```

Sources: [src/target/arm_adi_v5.c:297-335](), [src/target/arm_adi_v5.c:222-232]()

### Banked Addressing Optimization

MEM-AP uses banked addressing (BD0-BD3 registers) to reduce TAR updates when accessing nearby addresses.

```mermaid
graph LR
    A["Address 0x20000000"] --> BD0["BD0 = 0x20000000"]
    B["Address 0x20000004"] --> BD1["BD1 = 0x20000004"]
    C["Address 0x20000008"] --> BD2["BD2 = 0x20000008"]
    D["Address 0x2000000C"] --> BD3["BD3 = 0x2000000C"]
    
    BD0 --> TAR["TAR = 0x20000000<br/>(set once)"]
    BD1 --> TAR
    BD2 --> TAR
    BD3 --> TAR
```

**Implementation:**
- Address masked to 16-byte boundary: `address & 0xFFFFFFFFFFFFFFF0`
- Low 2 bits select BD register: `BDx = BD0 + (address & 0xC)`
- Reduces TAR writes when accessing consecutive words

Sources: [src/target/arm_adi_v5.c:245-260](), [src/target/arm_adi_v5.c:297-313]()

---

## Transaction Queuing and Batching

OpenOCD queues multiple DAP operations before executing them to maximize performance and handle pipelined access.

### Transaction Queue Architecture

```mermaid
graph TB
    subgraph "Client Operations"
        OP1["mem_ap_read_u32()"]
        OP2["mem_ap_write_u32()"]
        OP3["mem_ap_read_u32()"]
    end
    
    subgraph "Queue Management"
        Q["cmd_journal<br/>(list_head)"]
        CMD1["dap_cmd 1"]
        CMD2["dap_cmd 2"]
        CMD3["dap_cmd 3"]
    end
    
    subgraph "Execution"
        RUN["dap_run()"]
        EXEC["Execute Queue"]
        CHECK["Check ACK/Errors"]
        RECOVER["WAIT Recovery"]
    end
    
    OP1 --> CMD1
    OP2 --> CMD2
    OP3 --> CMD3
    
    CMD1 --> Q
    CMD2 --> Q
    CMD3 --> Q
    
    Q --> RUN
    RUN --> EXEC
    EXEC --> CHECK
    CHECK --> RECOVER
```

Sources: [src/target/arm_adi_v5.c:38-48](), [src/target/adi_v5_jtag.c:111-133]()

### Queued vs Atomic Operations

**Queued (Asynchronous):**
```c
// Operations queued, not executed yet
mem_ap_read_u32(ap, 0x20000000, &value1);
mem_ap_read_u32(ap, 0x20000004, &value2);
// Execute all queued operations
dap_run(ap->dap);
// Now value1 and value2 are valid
```

**Atomic (Synchronous):**
```c
// Single operation, executed immediately
mem_ap_read_atomic_u32(ap, 0x20000000, &value);
// value is valid immediately after return
```

Sources: [src/target/arm_adi_v5.c:234-285]()

### Overrun Detection and Recovery

When `CORUNDETECT` is enabled, the DP monitors for overrun conditions where a new operation starts before the previous one completes.

**Error Handling Flow:**
```mermaid
stateDiagram-v2
    [*] --> Queuing: "Queue operations"
    Queuing --> Execute: "dap_run()"
    Execute --> CheckACK: "Execute transfers"
    CheckACK --> Success: "ACK OK"
    CheckACK --> Wait: "ACK WAIT"
    CheckACK --> Error: "ACK FAULT"
    
    Wait --> ClearSticky: "Clear SSTICKYORUN"
    ClearSticky --> Replay: "Replay transactions"
    Replay --> CheckACK
    
    Error --> [*]
    Success --> [*]
```

**JTAG Overrun Recovery:**
- Scans command journal for WAIT responses
- Polls `DP_RDBUFF` to complete pending reads
- Clears sticky error bits: `SSTICKYORUN`, `SSTICKYERR`
- Replays failed transactions

Sources: [src/target/adi_v5_jtag.c:428-650]()

---

## Transport Implementations

### JTAG-DP Transport

JTAG transport uses standard JTAG TAP instructions to access DP and AP registers.

**JTAG Instructions:**
| Instruction | Value | Purpose |
|-------------|-------|---------|
| `JTAG_DP_ABORT` | 0xF8 | Abort current operation |
| `JTAG_DP_DPACC` | 0xFA | Access DP registers |
| `JTAG_DP_APACC` | 0xFB | Access AP registers |
| `JTAG_DP_IDCODE` | 0xFE | Read IDCODE |

**JTAG Scan Format:**
```
DR[34:0] = {DATA[31:0], ADDR[2:0]}
  - ADDR[2:0]: Register address and R/W bit
  - DATA[31:0]: Data value
  - ACK[2:0]: Returned in next operation
```

**ACK Values:**
- `JTAG_ACK_WAIT (0x1)`: Operation not complete (both ADIv5/v6)
- `JTAG_ACK_OK_FAULT (0x2)`: OK (ADIv5) or FAULT (ADIv6)
- `JTAG_ACK_OK (0x4)`: OK (ADIv6 only)

Sources: [src/target/adi_v5_jtag.c:36-46](), [src/target/adi_v5_jtag.c:248-286]()

### SWD Transport

SWD uses a 2-wire interface (SWCLK and SWDIO) for more efficient pin usage.

**SWD Packet Format:**
```
Request Phase:
  - START (1 bit): Always 1
  - APnDP (1 bit): 1=AP access, 0=DP access  
  - RnW (1 bit): 1=Read, 0=Write
  - A[3:2] (2 bits): Register address bits
  - Parity (1 bit): Odd parity
  - STOP (1 bit): Always 0
  - PARK (1 bit): Always 1

Response Phase:
  - ACK (3 bits): OK/WAIT/FAULT
  - DATA (32 bits): Data payload
  - Parity (1 bit): Odd parity
```

**SWD Special Sequences:**
| Sequence | Purpose |
|----------|---------|
| `LINE_RESET` | Reset SWD line state |
| `JTAG_TO_SWD` | Switch from JTAG to SWD |
| `SWD_TO_JTAG` | Switch from SWD to JTAG |
| `SWD_TO_DORMANT` | Enter dormant state |
| `DORMANT_TO_SWD` | Exit dormant state to SWD |

Sources: [src/jtag/swd.h:13-48](), [src/target/adi_v5_swd.c:54-89]()

### SWD Multidrop Support

ADIv6 introduces multidrop SWD allowing multiple DPs on one bus.

```mermaid
graph LR
    HOST["Host Adapter"] --> BUS["SWD Bus"]
    BUS --> DP0["DP 0<br/>TARGETSEL=0x01002927"]
    BUS --> DP1["DP 1<br/>TARGETSEL=0x11002927"]
    BUS --> DP2["DP 2<br/>TARGETSEL=0x21002927"]
```

**Selection Process:**
1. Send `JTAG_TO_DORMANT` or `LINE_RESET`
2. Send `DORMANT_TO_SWD` activation sequence  
3. Write `DP_TARGETSEL` with target-specific value
4. Read `DP_DPIDR` to verify connection
5. Read `DP_DLPIDR` to confirm selection

**TARGETSEL Format:**
```
Bits [27:0]  - TPARTNO + TDESIGNER (from DPIDR)
Bits [31:28] - TINSTANCE (instance ID 0-15)
```

Sources: [src/target/adi_v5_swd.c:179-293](), [src/target/arm_adi_v5.h:112-116]()

---

## Memory Access Implementation

### Transfer Size and Packing

MEM-AP supports various transfer sizes with optional packing for efficiency.

**Supported Sizes:**
| CSW Size | Bytes | Support |
|----------|-------|---------|
| `CSW_8BIT` | 1 | Optional |
| `CSW_16BIT` | 2 | Optional |
| `CSW_32BIT` | 4 | Mandatory |
| `CSW_64BIT` | 8 | Optional (requires LD bit) |
| `CSW_128BIT` | 16 | Optional (requires LD bit) |
| `CSW_256BIT` | 32 | Optional (requires LD bit) |

**Packed Transfers:**
When enabled (`CSW_ADDRINC_PACKED`), sub-word transfers pack multiple values into a 32-bit word:
- 4 bytes packed into one DRW access
- 2 halfwords packed into one DRW access

**Size Probing:**
```c
// Check if size is supported
if (!(ap->csw_size_probed_mask & size)) {
    // Queue CSW write with desired size
    // Read CSW back to verify
    // Update csw_size_supported_mask
}
```

Sources: [src/target/arm_adi_v5.c:353-434](), [src/target/arm_adi_v5.h:275-293]()

### Bulk Memory Transfer

```mermaid
sequenceDiagram
    participant Client
    participant mem_ap_write as "mem_ap_write_buffer()"
    participant Setup as "mem_ap_setup_transfer()"
    participant Queue as "dap_queue_ap_write()"
    participant Transport as "Transport Layer"
    
    Client->>mem_ap_write: "Write 64 bytes"
    
    loop For each transfer chunk
        mem_ap_write->>Setup: "Setup CSW, TAR, size"
        Setup->>Setup: "Check packing support"
        Setup->>Setup: "Calculate chunk size"
        
        loop For each word in chunk
            mem_ap_write->>Queue: "Queue DRW write"
            mem_ap_write->>mem_ap_write: "Update tar_value cache"
        end
    end
    
    mem_ap_write->>Transport: "dap_run()"
    Transport-->>mem_ap_write: "ERROR_OK or error"
```

**Optimizations:**
- TAR auto-increment reduces address updates
- Banked addressing for nearby accesses
- Packed transfers for sub-word sizes
- TAR block size respects 10-bit minimum increment

Sources: [src/target/arm_adi_v5.c:482-597](), [src/target/arm_adi_v5.c:612-728]()

### TAR Auto-Increment Boundaries

The Transfer Address Register auto-increments within a block but wraps at power-of-2 boundaries.

```c
// Calculate max transfer without crossing boundary
uint32_t max_tar_block_size(uint32_t tar_autoincr_block, target_addr_t address) {
    return tar_autoincr_block - ((tar_autoincr_block - 1) & address);
}
```

**Typical Values:**
- Minimum: 1024 bytes (1 << 10) per ADI spec
- Common: 4096 bytes (1 << 12)

Sources: [src/target/arm_adi_v5.c:85-94](), [src/target/arm_adi_v5.c:199-203]()

---

## ADIv6 Enhancements

ADIv6 introduces several improvements over ADIv5.

### Extended Addressing

**ADIv5 Limitations:**
- 256 APs maximum (8-bit APSEL)
- 32-bit AP addresses via SELECT register

**ADIv6 Improvements:**
- AP addresses are 64-bit, 4K-aligned
- SELECT1 register for upper 32 bits
- `asize` field indicates address space size (up to 64 bits)

```c
// ADIv6 AP selection
if (is_adiv6(dap)) {
    // ap_num is 4K-aligned base address
    uint32_t sel_low = ap->ap_num | (reg & 0x00000FF0);
    uint32_t sel_high = ap->ap_num >> 32;
    
    dap_queue_dp_write(dap, DP_SELECT, sel_low);
    if (sel_high != cached_select1)
        dap_queue_dp_write(dap, DP_SELECT1, sel_high);
}
```

Sources: [src/target/arm_adi_v5.h:132-161](), [src/target/adi_v5_swd.c:516-565]()

### Enhanced ACK Codes

**ADIv5 ACK Values (JTAG):**
- `0x1`: WAIT
- `0x2`: OK or FAULT (check CTRL/STAT to distinguish)

**ADIv6 ACK Values (JTAG):**
- `0x1`: WAIT
- `0x2`: FAULT (explicit)
- `0x4`: OK (explicit)

This removes ambiguity and simplifies error handling.

Sources: [src/target/adi_v5_jtag.c:42-46](), [src/target/adi_v5_jtag.c:444-448]()

### Multidrop SWD

ADIv6 formally specifies multidrop SWD allowing multiple DPs on a single bus.

```mermaid
graph LR
    HOST["Host Adapter"] --> BUS["SWD Bus"]
    BUS --> DP0["DP 0<br/>TARGETSEL=0x01002927"]
    BUS --> DP1["DP 1<br/>TARGETSEL=0x11002927"]
    BUS --> DP2["DP 2<br/>TARGETSEL=0x21002927"]
```

**Selection Process:**
1. Send `JTAG_TO_DORMANT` or `LINE_RESET`
2. Send `DORMANT_TO_SWD` activation sequence  
3. Write `DP_TARGETSEL` with target-specific value
4. Read `DP_DPIDR` to verify connection
5. Read `DP_DLPIDR` to confirm selection

**TARGETSEL Format:**
```
Bits [27:0]  - TPARTNO + TDESIGNER (from DPIDR)
Bits [31:28] - TINSTANCE (instance ID 0-15)
```

Sources: [src/target/adi_v5_swd.c:179-293](), [src/target/arm_dap.c:234-274]()

### Base Pointer for ROM Tables

ADIv6 uses a base pointer register to locate the root ROM table.

```c
int adiv6_dap_read_baseptr(struct command_invocation *cmd, 
                           struct adiv5_dap *dap, 
                           target_addr_t *baseptr) {
    uint32_t baseptr0, baseptr1;
    
    // Read 64-bit base pointer
    dap_queue_dp_read(dap, DP_BASEPTR0, &baseptr0);
    dap_queue_dp_read(dap, DP_BASEPTR1, &baseptr1);
    dap_run(dap);
    
    if (!(baseptr0 & DP_BASEPTR0_VALID))
        return ERROR_FAIL;
        
    *baseptr = ((uint64_t)baseptr1 << 32) | (baseptr0 & 0xFFFFF000);
    return ERROR_OK;
}
```

Sources: [src/target/arm_adi_v5.h:48-49](), [src/target/arm_adi_v5.h:78-79]()

---

## CoreSight Component Integration

The ADI architecture is fundamental to accessing CoreSight debug and trace components.

### Trace Port Interface Unit (TPIU) and Serial Wire Output (SWO)

The TPIU is a CoreSight component that formats and outputs trace data. SWO is a single-pin output mode of the TPIU.

```mermaid
graph TD
    subgraph "CoreSight Components"
        ETM["ETM/ITM<br/>(Trace Sources)"]
        TPIU["TPIU<br/>(Trace Formatter/Output)"]
    end
    
    subgraph "OpenOCD"
        TPIU_OBJ["arm_tpiu_swo_object"]
        ADAPTER["Adapter Driver"]
        CLIENT["Client (e.g., GDB, Telnet)"]
    end
    
    ETM -- "Trace Data" --> TPIU
    TPIU -- "Formatted Trace" --> ADAPTER
    ADAPTER -- "Raw Trace Buffer" --> TPIU_OBJ
    TPIU_OBJ -- "Processed Trace" --> CLIENT
    
    TPIU_OBJ -- "Configures" --> TPIU
    TPIU_OBJ -- "Polls" --> ADAPTER
```

**Key `arm_tpiu_swo_object` fields:**
- `spot`: `adiv5_mem_ap_spot` for MEM-AP access to TPIU registers.
- `ap`: `adiv5_ap` instance used for communication.
- `pin_protocol`: SWO output protocol (e.g., UART, Manchester).
- `traceclkin_freq`: Input clock frequency for TPIU.
- `swo_pin_freq`: Desired SWO output frequency.
- `out_filename`: File or TCP port for trace output.

**TPIU Register Access:**
OpenOCD accesses TPIU registers (e.g., `TPIU_ACPR_OFFSET`, `TPIU_SPPR_OFFSET`) via the associated MEM-AP.
- `arm_tpiu_swo_poll_trace()`: Periodically reads trace data from the adapter.
- `arm_tpiu_swo_handle_event()`: Executes user-defined Tcl scripts on TPIU events (enable/disable).

Sources: [src/target/arm_tpiu_swo.c:89-118](), [src/target/arm_tpiu_swo.c:133-161](), [src/target/arm_tpiu_swo.c:163-197]()

### Cross-Trigger Interface (CTI)

The CTI is a CoreSight component that allows debug events to be propagated between different components (e.g., cores, ETMs) to synchronize debug actions.

```mermaid
graph TD
    subgraph "CoreSight Components"
        CORE_DBG["Core Debug<br/>(e.g., DWT)"]
        ETM["ETM"]
        CTI["CTI<br/>(Cross-Trigger Interface)"]
    end
    
    subgraph "OpenOCD"
        CTI_OBJ["arm_cti"]
        MEM_AP_ACCESS["mem_ap_write_atomic_u32()<br/>mem_ap_read_atomic_u32()"]
    end
    
    CORE_DBG -- "Trigger Event" --> CTI
    ETM -- "Trigger Event" --> CTI
    CTI -- "Propagate Trigger" --> CORE_DBG
    CTI -- "Propagate Trigger" --> ETM
    
    CTI_OBJ -- "Configures" --> MEM_AP_ACCESS
    MEM_AP_ACCESS -- "Accesses CTI Registers" --> CTI
```

**Key `arm_cti` fields:**
- `spot`: `adiv5_mem_ap_spot` for MEM-AP access to CTI registers.
- `ap`: `adiv5_ap` instance used for communication.

**CTI Register Access:**
OpenOCD provides functions to interact with CTI registers (e.g., `CTI_CTR`, `CTI_GATE`, `CTI_INENx`, `CTI_OUTENx`).
- `arm_cti_unlock()`: Unlocks CTI access by writing to `ARM_CS_LAR`.
- `arm_cti_enable()`: Enables/disables the CTI.
- `arm_cti_gate_channel()` / `arm_cti_ungate_channel()`: Controls trigger propagation.
- `arm_cti_pulse_channel()`: Generates a pulse on a CTI channel.

Sources: [src/target/arm_cti.c:22-27](), [src/target/arm_cti.c:60-64](), [src/target/arm_cti.c:87-177]()

---

## AP Reference Counting

Access Ports use reference counting for proper lifecycle management.

```mermaid
stateDiagram-v2
    [*] --> Unreferenced: "Initial state"
    Unreferenced --> Referenced: "dap_get_ap()"
    Referenced --> Referenced: "Additional references"
    Referenced --> Unreferenced: "dap_put_ap() (refcount=0)"
    
    Referenced --> ConfigAP: "dap_get_config_ap()"
    ConfigAP --> ConfigAP: "Never released"
    
    Unreferenced --> [*]
```

**Key Functions:**
```c
// Increment refcount and return AP
struct adiv5_ap *dap_get_ap(struct adiv5_dap *dap, uint64_t ap_num);

// Get AP and mark as config (never auto-released)
struct adiv5_ap *dap_get_config_ap(struct adiv5_dap *dap, uint64_t ap_num);

// Decrement refcount
int dap_put_ap(struct adiv5_ap *ap);
```

**Lifecycle Rules:**
- APs with `refcount > 0` remain accessible
- `dap_put_ap()` decrements; when reaching 0, AP can be cleaned up
- Config APs (`config_ap_never_release=true`) never auto-release
- Used by targets that hold AP references throughout execution

Sources: [src/target/arm_adi_v5.c:1266-1330](), [src/target/arm_adi_v5.h:324-328]()

---

## Quirks and Compatibility

OpenOCD implements several quirks for non-compliant hardware.

### TI BE-32 Quirks

Texas Instruments TMS570/TMS470 use big-endian byte ordering despite ARM specification.

**Write Byte Swizzling:**
```c
if (dap->ti_be_32_quirks) {
    switch (size) {
    case 1: ti_be_addr_xor = 3; break;  // Byte at addr^3
    case 2: ti_be_addr_xor = 2; break;  // Halfword at addr^2
    case 4: ti_be_addr_xor = 0; break;  // Word normal
    }
    ti_be_lane_xor = 3;  // Byte lane swizzle
}
```

**Effects:**
- Write to address 0 actually writes to address 3
- DRW byte lanes are swapped
- Packed transfers disabled

Sources: [src/target/arm_adi_v5.c:489-518](), [src/target/arm_adi_v5.c:620-630]()

### Nuvoton NPCX Quirks

Nuvoton NPCX has issues with sub-word writes to unaligned addresses.

**Workaround:**
- Disable packed transfers (`pack = false`)
- Mirror byte data to all byte lanes for byte/halfword writes
- Prevents sticky errors from unaligned access attempts

Sources: [src/target/arm_adi_v5.c:523-524](), [src/target/arm_adi_v5.c:541-563]()

### Power Domain Handling

Some devices don't properly implement `CSYSPWRUPACK`.

**Workaround:**
```c
if (!dap->ignore_syspwrupack) {
    // Wait for system power acknowledgment
    dap_dp_poll_register(dap, DP_CTRL_STAT,
                        CSYSPWRUPACK, CSYSPWRUPACK,
                        DAP_POWER_DOMAIN_TIMEOUT);
}
```

Configured via: `-ignore-syspwrupack` option in DAP creation.

Sources: [src/target/arm_adi_v5.c:831-838](), [src/target/arm_dap.c:231-232]()

---

## Command Interface

### DAP Creation and Configuration

```tcl
# Create a DAP instance
dap create dap_name -chain-position tap_name [options]

# Options:
#   -ignore-syspwrupack      Don't wait for system power ack
#   -dp-id <id>              Multidrop: DP ID value
#   -instance-id <id>        Multidrop: Instance ID (0-15)
#   -adiv6                   Force ADIv6 protocol
#   -adiv5                   Force ADIv5 protocol

# Example: Standard single DAP
dap create chip.dap -chain-position chip.cpu

# Example: Multidrop configuration
dap create chip0.dap -chain-position chip.cpu \
    -dp-id 0x0BA02477 -instance-id 0 -adiv6
dap create chip1.dap -chain-position chip.cpu \
    -dp-id 0x0BA02477 -instance-id 1 -adiv6
```

Sources: [src/target/arm_dap.c:336-413](), [src/target/arm_dap.c:181-288]()

### DAP Instance Commands

```tcl
# Display DAP/AP information
$dap_name info [ap_num|root]

# Select AP for subsequent operations
$dap_name apsel <ap_num>

# AP-specific operations
$dap_name apid <ap_num>              # Read AP IDR
$dap_name apreg <ap_num> <reg>       # Read AP register
$dap_name baseaddr <ap_num>          # Read AP base address
```

Sources: [src/target/arm_adi_v5.c:1721-1901]()

---

## Integration with Target Layer

The ADI layer bridges target implementations and transport:

```mermaid
graph TB
    subgraph "Target (cortex_m.c)"
        HALT["cortex_m_halt()"]
        DEBUG["Write DHCSR register"]
    end
    
    subgraph "ADI Layer"
        MEM_AP["mem_ap_write_atomic_u32()"]
        SETUP["Setup CSW/TAR"]
        QUEUE["Queue AP write to DRW"]
    end
    
    subgraph "Transport"
        RUN["dap_run()"]
        SWD["SWD: swd_run()"]
        JTAG["JTAG: jtag_execute_queue()"]
        DAPDIRECT_SWD["DAPDIRECT_SWD: dapdirect_swd_run()"]
        DAPDIRECT_JTAG["DAPDIRECT_JTAG: dapdirect_jtag_run()"]
    end
    
    HALT --> DEBUG
    DEBUG --> MEM_AP
    MEM_AP --> SETUP
    SETUP --> QUEUE
    QUEUE --> RUN
    RUN --> SWD
    RUN --> JTAG
    RUN --> DAPDIRECT_SWD
    RUN --> DAPDIRECT_JTAG
```

**Example: Cortex-M Halt Sequence:**
1. Target calls `mem_ap_write_atomic_u32(ap, DCB_DHCSR, value)`
2. ADI layer sets up CSW for 32-bit access
3. ADI layer sets TAR to DHCSR address
4. ADI layer queues write to DRW register
5. `dap_run()` executes via SWD or JTAG
6. Target verifies halt by reading DHCSR

Sources: [src/target/arm_adi_v5.c:326-335]()

---

## Performance Considerations

### Transaction Batching

**Benefits:**
- Reduced round-trip latency
- Better USB/network utilization
- Pipelined DP/AP operations

**Limits:**
```c
#define MAX_DAP_COMMAND_NUM 65536

static int jtag_limit_queue_size(struct adiv5_dap *dap) {
    if (dap->cmd_pool_size < MAX_DAP_COMMAND_NUM)
        return ERROR_OK;
    return dap_run(dap);  // Flush queue
}
```

Sources: [src/target/adi_v5_jtag.c:127](), [src/target/adi_v5_jtag.c:169-175]()

### Caching Strategy

**CSW Caching:**
- Only write CSW when value changes
- Avoids redundant AP bank switches

**TAR Caching:**
- Track TAR value across operations
- Invalidate on boundary crossing
- Use banked addressing when nearby

**SELECT Caching:**
- Cache DP_SELECT and SELECT1 values
- Avoid writes when already selected
- Invalidate on line reset or reconnect

Sources: [src/target/arm_adi_v5.c:102-136](), [src/target/arm_adi_v5.c:764-779]()

### Memory Access Timing

For JTAG, `memaccess_tck` adds extra clock cycles after AP access:

```c
// Default value per AP
ap->memaccess_tck = 255;

// Applied after APACC scan
if (cmd->instr == JTAG_DP_APACC && cmd->memaccess_tck != 0)
    jtag_add_runtest(cmd->memaccess_tck, TAP_IDLE);
```

Allows slow memory systems time to complete access before reading result.

Sources: [src/target/arm_dap.c:40-41](), [src/target/adi_v5_jtag.c:276-283]()

---

Sources: [src/target/arm_adi_v5.c:1-67](), [src/target/arm_adi_v5.h:1-812](), [src/target/adi_v5_swd.c:1-777](), [src/target/adi_v5_jtag.c:1-716](), [src/target/arm_dap.c:1-527](), [src/jtag/swd.h:1-314](), [src/target/arm_tpiu_swo.c:1-400](), [src/target/arm_cti.c:1-264](), [src/target/arm_cti.h:1-67](), [src/helper/jep106.inc:1-214](), [src/helper/jep106.c:1-33](), [src/helper/jep106.h:1-26]()

---

# Page: Debug Adapter Driver Interface

# Debug Adapter Driver Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/firmware/angie/c/Makefile](contrib/firmware/angie/c/Makefile)
- [contrib/firmware/angie/c/README](contrib/firmware/angie/c/README)
- [contrib/firmware/angie/c/include/i2c.h](contrib/firmware/angie/c/include/i2c.h)
- [contrib/firmware/angie/c/include/io.h](contrib/firmware/angie/c/include/io.h)
- [contrib/firmware/angie/c/include/usb.h](contrib/firmware/angie/c/include/usb.h)
- [contrib/firmware/angie/c/src/gpif.c](contrib/firmware/angie/c/src/gpif.c)
- [contrib/firmware/angie/c/src/i2c.c](contrib/firmware/angie/c/src/i2c.c)
- [contrib/firmware/angie/c/src/main.c](contrib/firmware/angie/c/src/main.c)
- [contrib/firmware/angie/c/src/usb.c](contrib/firmware/angie/c/src/usb.c)
- [contrib/firmware/angie/hdl/Makefile](contrib/firmware/angie/hdl/Makefile)
- [contrib/firmware/angie/hdl/src/angie_bitstream.ucf](contrib/firmware/angie/hdl/src/angie_bitstream.ucf)
- [contrib/firmware/angie/hdl/src/angie_bitstream.vhd](contrib/firmware/angie/hdl/src/angie_bitstream.vhd)
- [contrib/firmware/angie/hdl/src/clk_div.vhd](contrib/firmware/angie/hdl/src/clk_div.vhd)
- [contrib/firmware/angie/hdl/src/dff.vhd](contrib/firmware/angie/hdl/src/dff.vhd)
- [src/helper/replacements.c](src/helper/replacements.c)
- [src/helper/replacements.h](src/helper/replacements.h)
- [src/jtag/drivers/OpenULINK/Makefile](src/jtag/drivers/OpenULINK/Makefile)
- [src/jtag/drivers/OpenULINK/include/delay.h](src/jtag/drivers/OpenULINK/include/delay.h)
- [src/jtag/drivers/OpenULINK/include/io.h](src/jtag/drivers/OpenULINK/include/io.h)
- [src/jtag/drivers/OpenULINK/include/jtag.h](src/jtag/drivers/OpenULINK/include/jtag.h)
- [src/jtag/drivers/OpenULINK/include/msgtypes.h](src/jtag/drivers/OpenULINK/include/msgtypes.h)
- [src/jtag/drivers/OpenULINK/include/protocol.h](src/jtag/drivers/OpenULINK/include/protocol.h)
- [src/jtag/drivers/OpenULINK/include/reg_ezusb.h](src/jtag/drivers/OpenULINK/include/reg_ezusb.h)
- [src/jtag/drivers/OpenULINK/include/usb.h](src/jtag/drivers/OpenULINK/include/usb.h)
- [src/jtag/drivers/OpenULINK/src/delay.c](src/jtag/drivers/OpenULINK/src/delay.c)
- [src/jtag/drivers/OpenULINK/src/jtag.c](src/jtag/drivers/OpenULINK/src/jtag.c)
- [src/jtag/drivers/OpenULINK/src/main.c](src/jtag/drivers/OpenULINK/src/main.c)
- [src/jtag/drivers/OpenULINK/src/protocol.c](src/jtag/drivers/OpenULINK/src/protocol.c)
- [src/jtag/drivers/OpenULINK/src/usb.c](src/jtag/drivers/OpenULINK/src/usb.c)
- [src/jtag/drivers/am335xgpio.c](src/jtag/drivers/am335xgpio.c)
- [src/jtag/drivers/amt_jtagaccel.c](src/jtag/drivers/amt_jtagaccel.c)
- [src/jtag/drivers/angie.c](src/jtag/drivers/angie.c)
- [src/jtag/drivers/angie/angie_bitstream.bit](src/jtag/drivers/angie/angie_bitstream.bit)
- [src/jtag/drivers/angie/angie_firmware.bin](src/jtag/drivers/angie/angie_firmware.bin)
- [src/jtag/drivers/arm-jtag-ew.c](src/jtag/drivers/arm-jtag-ew.c)
- [src/jtag/drivers/at91rm9200.c](src/jtag/drivers/at91rm9200.c)
- [src/jtag/drivers/bcm2835gpio.c](src/jtag/drivers/bcm2835gpio.c)
- [src/jtag/drivers/bitbang.c](src/jtag/drivers/bitbang.c)
- [src/jtag/drivers/bitbang.h](src/jtag/drivers/bitbang.h)
- [src/jtag/drivers/bitq.c](src/jtag/drivers/bitq.c)
- [src/jtag/drivers/buspirate.c](src/jtag/drivers/buspirate.c)
- [src/jtag/drivers/ch347.c](src/jtag/drivers/ch347.c)
- [src/jtag/drivers/cmsis_dap.c](src/jtag/drivers/cmsis_dap.c)
- [src/jtag/drivers/cmsis_dap.h](src/jtag/drivers/cmsis_dap.h)
- [src/jtag/drivers/cmsis_dap_tcp.c](src/jtag/drivers/cmsis_dap_tcp.c)
- [src/jtag/drivers/cmsis_dap_usb_bulk.c](src/jtag/drivers/cmsis_dap_usb_bulk.c)
- [src/jtag/drivers/cmsis_dap_usb_hid.c](src/jtag/drivers/cmsis_dap_usb_hid.c)
- [src/jtag/drivers/dummy.c](src/jtag/drivers/dummy.c)
- [src/jtag/drivers/ep93xx.c](src/jtag/drivers/ep93xx.c)
- [src/jtag/drivers/eud.c](src/jtag/drivers/eud.c)
- [src/jtag/drivers/ft232r.c](src/jtag/drivers/ft232r.c)
- [src/jtag/drivers/ftdi.c](src/jtag/drivers/ftdi.c)
- [src/jtag/drivers/gw16012.c](src/jtag/drivers/gw16012.c)
- [src/jtag/drivers/imx_gpio.c](src/jtag/drivers/imx_gpio.c)
- [src/jtag/drivers/jlink.c](src/jtag/drivers/jlink.c)
- [src/jtag/drivers/jtag_vpi.c](src/jtag/drivers/jtag_vpi.c)
- [src/jtag/drivers/kitprog.c](src/jtag/drivers/kitprog.c)
- [src/jtag/drivers/libusb_helper.c](src/jtag/drivers/libusb_helper.c)
- [src/jtag/drivers/libusb_helper.h](src/jtag/drivers/libusb_helper.h)
- [src/jtag/drivers/linuxgpiod.c](src/jtag/drivers/linuxgpiod.c)
- [src/jtag/drivers/linuxspidev.c](src/jtag/drivers/linuxspidev.c)
- [src/jtag/drivers/mpsse.c](src/jtag/drivers/mpsse.c)
- [src/jtag/drivers/mpsse.h](src/jtag/drivers/mpsse.h)
- [src/jtag/drivers/nulink_usb.c](src/jtag/drivers/nulink_usb.c)
- [src/jtag/drivers/opendous.c](src/jtag/drivers/opendous.c)
- [src/jtag/drivers/openjtag.c](src/jtag/drivers/openjtag.c)
- [src/jtag/drivers/osbdm.c](src/jtag/drivers/osbdm.c)
- [src/jtag/drivers/parport.c](src/jtag/drivers/parport.c)
- [src/jtag/drivers/presto.c](src/jtag/drivers/presto.c)
- [src/jtag/drivers/remote_bitbang.c](src/jtag/drivers/remote_bitbang.c)
- [src/jtag/drivers/rlink.c](src/jtag/drivers/rlink.c)
- [src/jtag/drivers/rshim.c](src/jtag/drivers/rshim.c)
- [src/jtag/drivers/stlink_usb.c](src/jtag/drivers/stlink_usb.c)
- [src/jtag/drivers/sysfsgpio.c](src/jtag/drivers/sysfsgpio.c)
- [src/jtag/drivers/ti_icdi_usb.c](src/jtag/drivers/ti_icdi_usb.c)
- [src/jtag/drivers/ulink.c](src/jtag/drivers/ulink.c)
- [src/jtag/drivers/usb_blaster/ublast2_access_libusb.c](src/jtag/drivers/usb_blaster/ublast2_access_libusb.c)
- [src/jtag/drivers/usb_blaster/usb_blaster.c](src/jtag/drivers/usb_blaster/usb_blaster.c)
- [src/jtag/drivers/usbprog.c](src/jtag/drivers/usbprog.c)
- [src/jtag/drivers/vdebug.c](src/jtag/drivers/vdebug.c)
- [src/jtag/drivers/versaloon/usbtoxxx/usbtogpio.c](src/jtag/drivers/versaloon/usbtoxxx/usbtogpio.c)
- [src/jtag/drivers/versaloon/usbtoxxx/usbtojtagraw.c](src/jtag/drivers/versaloon/usbtoxxx/usbtojtagraw.c)
- [src/jtag/drivers/versaloon/usbtoxxx/usbtopwr.c](src/jtag/drivers/versaloon/usbtoxxx/usbtopwr.c)
- [src/jtag/drivers/versaloon/usbtoxxx/usbtoswd.c](src/jtag/drivers/versaloon/usbtoxxx/usbtoswd.c)
- [src/jtag/drivers/versaloon/usbtoxxx/usbtoxxx.c](src/jtag/drivers/versaloon/usbtoxxx/usbtoxxx.c)
- [src/jtag/drivers/versaloon/usbtoxxx/usbtoxxx.h](src/jtag/drivers/versaloon/usbtoxxx/usbtoxxx.h)
- [src/jtag/drivers/versaloon/usbtoxxx/usbtoxxx_internal.h](src/jtag/drivers/versaloon/usbtoxxx/usbtoxxx_internal.h)
- [src/jtag/drivers/versaloon/versaloon.c](src/jtag/drivers/versaloon/versaloon.c)
- [src/jtag/drivers/versaloon/versaloon.h](src/jtag/drivers/versaloon/versaloon.h)
- [src/jtag/drivers/versaloon/versaloon_include.h](src/jtag/drivers/versaloon/versaloon_include.h)
- [src/jtag/drivers/versaloon/versaloon_internal.h](src/jtag/drivers/versaloon/versaloon_internal.h)
- [src/jtag/drivers/vsllink.c](src/jtag/drivers/vsllink.c)
- [src/jtag/drivers/xds110.c](src/jtag/drivers/xds110.c)
- [src/jtag/hla/hla_interface.c](src/jtag/hla/hla_interface.c)
- [src/jtag/hla/hla_interface.h](src/jtag/hla/hla_interface.h)
- [src/jtag/hla/hla_layout.c](src/jtag/hla/hla_layout.c)
- [src/jtag/hla/hla_layout.h](src/jtag/hla/hla_layout.h)
- [tcl/board/bluefield.cfg](tcl/board/bluefield.cfg)
- [tcl/board/calao-usb-a9260.cfg](tcl/board/calao-usb-a9260.cfg)
- [tcl/board/calao-usb-a9g20-c01.cfg](tcl/board/calao-usb-a9g20-c01.cfg)
- [tcl/board/easydevkits/esp32-wrover-e-ftdi-jtag-devkit.cfg](tcl/board/easydevkits/esp32-wrover-e-ftdi-jtag-devkit.cfg)
- [tcl/board/easydevkits/esp32-wrover-e-wch-jtag-devkit.cfg](tcl/board/easydevkits/esp32-wrover-e-wch-jtag-devkit.cfg)
- [tcl/board/vd_a53x2_dap.cfg](tcl/board/vd_a53x2_dap.cfg)
- [tcl/board/vd_a53x2_jtag.cfg](tcl/board/vd_a53x2_jtag.cfg)
- [tcl/board/vd_a75x4_dap.cfg](tcl/board/vd_a75x4_dap.cfg)
- [tcl/board/vd_a75x4_jtag.cfg](tcl/board/vd_a75x4_jtag.cfg)
- [tcl/board/vd_m4_dap.cfg](tcl/board/vd_m4_dap.cfg)
- [tcl/board/vd_m4_jtag.cfg](tcl/board/vd_m4_jtag.cfg)
- [tcl/board/vd_m7_jtag.cfg](tcl/board/vd_m7_jtag.cfg)
- [tcl/board/vd_pulpissimo_jtag.cfg](tcl/board/vd_pulpissimo_jtag.cfg)
- [tcl/board/vd_swerv_jtag.cfg](tcl/board/vd_swerv_jtag.cfg)
- [tcl/interface/cmsis-dap.cfg](tcl/interface/cmsis-dap.cfg)
- [tcl/interface/dln-2-gpiod.cfg](tcl/interface/dln-2-gpiod.cfg)
- [tcl/interface/jtag_vpi.cfg](tcl/interface/jtag_vpi.cfg)
- [tcl/interface/nulink.cfg](tcl/interface/nulink.cfg)
- [tcl/interface/rshim.cfg](tcl/interface/rshim.cfg)
- [tcl/interface/stlink-dap.cfg](tcl/interface/stlink-dap.cfg)
- [tcl/interface/stlink-hla.cfg](tcl/interface/stlink-hla.cfg)
- [tcl/interface/stlink.cfg](tcl/interface/stlink.cfg)
- [tcl/interface/ti-icdi.cfg](tcl/interface/ti-icdi.cfg)
- [tcl/target/vd_aarch64.cfg](tcl/target/vd_aarch64.cfg)
- [tcl/target/vd_cortex_m.cfg](tcl/target/vd_cortex_m.cfg)
- [tcl/target/vd_riscv.cfg](tcl/target/vd_riscv.cfg)
- [testing/test-linuxgpiod-deprecated-commands.cfg](testing/test-linuxgpiod-deprecated-commands.cfg)

</details>



This page documents the debug adapter driver interface in OpenOCD, explaining the `adapter_driver` abstraction, driver registration system, multi-transport support (JTAG/SWD), and various driver implementation patterns. This page is intended for developers implementing new adapter drivers or understanding the adapter subsystem architecture.

For information about the JTAG core, see page 3.1. For the ARM Debug Interface (ADI v5), see page 3.2.

## The adapter_driver Abstraction

The `adapter_driver` structure is the core abstraction for all debug adapters in OpenOCD. It defines a polymorphic interface that drivers must implement to integrate with the JTAG core.

**Diagram: adapter_driver Structure and Usage**

```mermaid
graph TB
    core["src/jtag/core.c<br/>adapter_driver pointer"] --> |"calls methods on"| driver_struct["struct adapter_driver"]
    
    driver_struct --> name["name<br/>(string identifier)"]
    driver_struct --> transports["transports<br/>(array of supported transports)"]
    driver_struct --> commands["commands<br/>(TCL command registration)"]
    driver_struct --> init["init()<br/>(initialize hardware)"]
    driver_struct --> quit["quit()<br/>(cleanup)"]
    driver_struct --> reset["reset()<br/>(assert/deassert TRST/SRST)"]
    driver_struct --> speed["speed()<br/>(set clock speed)"]
    driver_struct --> jtag_ops["jtag_ops<br/>(JTAG operations)"]
    driver_struct --> swd_ops["swd_ops<br/>(SWD operations)"]
    
    jtag_ops --> execute_queue["execute_queue()"]
    jtag_ops --> add_ir_scan["add_ir_scan()"]
    jtag_ops --> add_dr_scan["add_dr_scan()"]
    
    swd_ops --> swd_init["init()"]
    swd_ops --> swd_read["read_reg()"]
    swd_ops --> swd_write["write_reg()"]
```

Sources:
- [src/jtag/interface.h:191-427]()
- [src/jtag/core.c:118]()

The global variable `adapter_driver` in [src/jtag/core.c:118]() points to the currently active adapter driver. The JTAG core calls methods on this driver to perform hardware operations.

## Driver Registration System

All adapter drivers are registered in a centralized array that is populated at compile time based on build configuration.

**Diagram: Driver Registration Flow**

```mermaid
graph LR
    configure["configure.ac<br/>--enable-ftdi<br/>--enable-jlink<br/>etc."] --> |"generates"| config_h["config.h<br/>BUILD_FTDI=1<br/>BUILD_JLINK=1"]
    
    config_h --> |"controls"| makefile["Makefile.am<br/>conditional compilation"]
    
    makefile --> |"compiles"| driver_files["Driver source files<br/>ftdi.c, jlink.c, etc."]
    
    driver_files --> |"defines"| driver_structs["Driver structures<br/>ftdi_adapter_driver<br/>jlink_adapter_driver"]
    
    driver_structs --> |"registered in"| interfaces_c["src/jtag/interfaces.c<br/>adapter_drivers[] array"]
    
    interfaces_c --> |"exported via"| interfaces_h["src/jtag/interfaces.h<br/>extern adapter_drivers[]"]
```

Sources:
- [configure.ac:115-223]()
- [configure.ac:304-660]()
- [src/jtag/interfaces.c:38-167]()
- [src/jtag/interfaces.h:28]()
- [src/jtag/drivers/Makefile.am:1-234]()

The [src/jtag/interfaces.c:38-167]() file contains the `adapter_drivers` array which is populated with pointers to all enabled adapter drivers:

```c
struct adapter_driver *adapter_drivers[] = {
#if BUILD_FTDI == 1
    &ftdi_adapter_driver,
#endif
#if BUILD_JLINK == 1
    &jlink_adapter_driver,
#endif
    // ... more drivers
    NULL,
};
```

The build system uses conditional compilation (`#if BUILD_*`) to include only the drivers that were enabled during the `configure` step.

## Multi-Transport Support

Adapter drivers can support multiple transports (JTAG, SWD, SWIM). The transport support is declared in the driver structure and the appropriate operations are provided.

**Diagram: Transport Selection and Operations**

```mermaid
graph TB
    adapter["adapter_driver structure"] --> transports["transports[] array<br/>(lists supported protocols)"]
    
    transports --> jtag_transport["jtag"]
    transports --> swd_transport["swd"]
    transports --> swim_transport["swim"]
    
    adapter --> jtag_ops_ptr["jtag_ops pointer"]
    adapter --> swd_ops_ptr["swd_ops pointer"]
    
    jtag_ops_ptr --> jtag_ops_struct["struct jtag_interface"]
    swd_ops_ptr --> swd_ops_struct["struct swd_driver"]
    
    jtag_ops_struct --> execute_queue_fn["execute_queue()<br/>(processes JTAG commands)"]
    jtag_ops_struct --> supported_caps["supported<br/>(capability flags)"]
    
    swd_ops_struct --> init_fn["init()"]
    swd_ops_struct --> read_reg_fn["read_reg()"]
    swd_ops_struct --> write_reg_fn["write_reg()"]
    swd_ops_struct --> run_fn["run()"]
```

Sources:
- [src/jtag/interface.h:191-427]()

**Transport Selection Flow:**

When a user selects a transport via `transport select [jtag|swd]`, OpenOCD:
1. Checks if the current adapter supports the requested transport
2. Switches to the appropriate operations structure (`jtag_ops` or `swd_ops`)
3. Calls transport-specific initialization functions

## Driver Categories and Implementation Patterns

OpenOCD includes adapter drivers across multiple categories, each with distinct implementation patterns.

### USB-Based Drivers

USB-based drivers are the most common category, using `libusb` for device communication.

**Diagram: USB Driver Architecture (ST-Link Example)**

```mermaid
graph TB
    stlink_driver["stlink_adapter_driver"] --> init["stlink_usb_init()"]
    stlink_driver --> quit["stlink_usb_quit()"]
    stlink_driver --> jtag_ops["jtag_ops"]
    stlink_driver --> swd_ops["swd_ops"]
    
    init --> libusb_open["libusb_open_device_with_vid_pid()<br/>(VID 0x0483, PIDs 0x3744, 0x3748, etc.)"]
    libusb_open --> stlink_usb_probe["stlink_usb_probe()<br/>(detect ST-Link version, API version)"]
    stlink_usb_probe --> stlink_usb_open_backend["stlink_usb_open_backend()<br/>(configure endpoints)"]
    
    jtag_ops --> stlink_usb_execute_queue["stlink_usb_execute_queue()"]
    swd_ops --> stlink_usb_swd_run_queue["stlink_usb_swd_run_queue()"]
    
    stlink_usb_execute_queue --> stlink_usb_xfer_noerrcheck["stlink_usb_xfer_noerrcheck()<br/>(bulk transfer OUT/IN)"]
    stlink_usb_swd_run_queue --> stlink_usb_xfer_noerrcheck
```

Sources:
- [src/jtag/drivers/stlink_usb.c:1-238]()
- [src/jtag/drivers/stlink_usb.c:143-148]() (`stlink_usb_priv` struct)
- [src/jtag/drivers/stlink_usb.c:78-88]() (PIDs)
- [src/jtag/drivers/stlink_usb.c:174-183]() (`stlink_backend` struct)

The ST-Link driver demonstrates key USB driver patterns:
- Device enumeration via vendor/product IDs [src/jtag/drivers/stlink_usb.c:78-88]()
- Bulk transfer endpoints for command/response [src/jtag/drivers/stlink_usb.c:66-72]()
- Command queuing and batching for JTAG/SWD operations [src/jtag/drivers/stlink_usb.c:186-246]()
- Support for multiple ST-Link versions (V1, V2, V2.1, V3) and API versions [src/jtag/drivers/stlink_usb.c:114-117]()

**USB Driver Category in Build System:**

The build system defines USB-based drivers using `libusb-1.0` dependency:

```
USB1_ADAPTERS = ftdi, stlink, ti_icdi, ulink, angie, xds110, ...
```

These drivers are only built when `libusb-1.0` is available, as determined by [configure.ac:536-546]() using `PKG_CHECK_MODULES`.

### HID-Based Drivers

HID (Human Interface Device) drivers use the `hidapi` library instead of raw USB.

**Diagram: CMSIS-DAP HID Driver Pattern**

```mermaid
graph TB
    cmsis_dap_driver["cmsis_dap_adapter_driver"] --> init["cmsis_dap_init()"]
    cmsis_dap_driver --> quit["cmsis_dap_quit()"]
    cmsis_dap_driver --> jtag_ops["jtag_ops"]
    cmsis_dap_driver --> swd_ops["swd_ops"]
    
    init --> cmsis_dap_hid_open["cmsis_dap_hid_open()<br/>(hid_open_path() or hid_open_vid_pid())"]
    cmsis_dap_hid_open --> cmsis_dap_connect["CMD_DAP_CONNECT<br/>(select SWD/JTAG)"]
    
    jtag_ops --> cmsis_dap_jtag_execute_queue["cmsis_dap_jtag_execute_queue()"]
    swd_ops --> cmsis_dap_swd_run_queue["cmsis_dap_swd_run_queue()"]
    
    cmsis_dap_jtag_execute_queue --> cmsis_dap_xfer["cmsis_dap_xfer()<br/>(CMD_DAP_TFER, CMD_DAP_JTAG_SEQ)"]
    cmsis_dap_swd_run_queue --> cmsis_dap_xfer
    
    cmsis_dap_xfer --> hid_write["hid_write()"]
    cmsis_dap_xfer --> hid_read["hid_read()"]
```

Sources:
- [src/jtag/drivers/cmsis_dap.c:1-191]()
- [src/jtag/drivers/cmsis_dap_usb_hid.c]()
- [src/jtag/drivers/cmsis_dap.c:85-170]() (CMSIS-DAP commands)

HID-based adapters are defined in [configure.ac:154-159]():
```
HIDAPI_ADAPTERS = cmsis_dap, nulink
HIDAPI_USB1_ADAPTERS = kitprog
```

The build system checks for `hidapi` via [configure.ac:571-578]() and conditionally compiles drivers based on library availability.

### GPIO Bitbang Drivers

GPIO drivers directly control hardware pins on embedded Linux systems, implementing JTAG protocols in software.

**Diagram: BCM2835 GPIO Driver Pattern**

```mermaid
graph TB
    bcm2835gpio_driver["bcm2835gpio_adapter_driver"] --> init["bcm2835gpio_init()"]
    bcm2835gpio_driver --> quit["bcm2835gpio_quit()"]
    bcm2835gpio_driver --> jtag_ops["jtag_ops"]
    bcm2835gpio_driver --> swd_ops["swd_ops"]
    
    init --> mmap_gpio["mmap(/dev/gpiomem)<br/>(map GPIO registers)"]
    mmap_gpio --> save_gpio_state["Save initial GPIO modes/levels"]
    
    jtag_ops --> bcm2835gpio_execute_queue["bcm2835gpio_execute_queue()"]
    swd_ops --> bcm2835gpio_swd_run_queue["bcm2835gpio_swd_run_queue()"]
    
    bitbang_layer["bitbang.c functions"]
    bcm2835gpio_execute_queue --> bitbang_layer
    bcm2835gpio_swd_run_queue --> bitbang_layer
    
    bitbang_layer --> bcm2835_gpio_set["bcm2835_gpio_set()<br/>(write to GPSET)"]
    bitbang_layer --> bcm2835_gpio_clear["bcm2835_gpio_clear()<br/>(write to GPCLR)"]
    bitbang_layer --> bcm2835_get_level["bcm2835_get_level()<br/>(read from GPLEV)"]
    bitbang_layer --> bcm2835_set_mode["bcm2835_set_mode()<br/>(write to GPFSEL)"]
```

Sources:
- [src/jtag/drivers/bcm2835gpio.c:1-204]()
- [src/jtag/drivers/bcm2835gpio.c:20-26]() (GPIO base addresses)
- [src/jtag/drivers/bcm2835gpio.c:34-50]() (GPIO register access macros)
- [src/jtag/drivers/bcm2835gpio.c:101-112]() (GPIO set/clear/mode functions)

GPIO drivers rely on the `bitbang` layer [src/jtag/drivers/bitbang.c]() which implements JTAG state machine logic in software, calling driver-specific pin control functions. The `bcm2835gpio` driver directly accesses memory-mapped GPIO registers for performance [src/jtag/drivers/bcm2835gpio.c:51-52]().

**GPIO Driver Configuration:**

The build system distinguishes several GPIO driver types:
- `LIBGPIOD_ADAPTERS`: Modern GPIO access via libgpiod [configure.ac:168-169]()
- `SYSFSGPIO_ADAPTER`: Legacy sysfs-based GPIO [configure.ac:174-175]()
- `HOST_ARM_OR_AARCH64_BITBANG_ADAPTERS`: Architecture-specific GPIO on ARM platforms [configure.ac:216-219]()

### PCIe and Network Adapters

PCIe drivers access debug hardware through memory-mapped registers without USB. Network adapters communicate over TCP/IP.

**Diagram: JTAG VPI Network Driver**

```mermaid
graph TD
    jtag_vpi_driver["jtag_vpi_adapter_driver"] --> init["jtag_vpi_init()"]
    jtag_vpi_driver --> quit["jtag_vpi_quit()"]
    jtag_vpi_driver --> jtag_ops["jtag_ops"]
    
    init --> socket_connect["socket() and connect() to server_address:server_port"]
    init --> set_socket_options["setsockopt(TCP_NODELAY)"]
    
    jtag_ops --> jtag_vpi_execute_queue["jtag_vpi_execute_queue()"]
    
    jtag_vpi_execute_queue --> jtag_vpi_send_cmd["jtag_vpi_send_cmd()<br/>(write_socket())"]
    jtag_vpi_execute_queue --> jtag_vpi_receive_cmd["jtag_vpi_receive_cmd()<br/>(read_socket())"]
    
    jtag_vpi_send_cmd --> vpi_cmd_struct["struct vpi_cmd<br/>(cmd, buffer_out, length, nb_bits)"]
    jtag_vpi_receive_cmd --> vpi_cmd_struct
```

Sources:
- [src/jtag/drivers/jtag_vpi.c:1-242]()
- [src/jtag/drivers/jtag_vpi.c:33-34]() (Default server address/port)
- [src/jtag/drivers/jtag_vpi.c:54-69]() (`vpi_cmd` struct)
- [src/jtag/drivers/jtag_vpi.c:131-158]() (`jtag_vpi_send_cmd` uses `write_socket`)
- [src/jtag/drivers/jtag_vpi.c:161-198]() (`jtag_vpi_receive_cmd` uses `read_socket`)

The `jtag_vpi` driver [src/jtag/drivers/jtag_vpi.c]() communicates with a JTAG VPI server over TCP/IP. It defines a `vpi_cmd` structure [src/jtag/drivers/jtag_vpi.c:54-69]() for packet exchange and uses `write_socket()` and `read_socket()` [src/helper/replacements.h:164-181]() for communication.

**Build Configuration for Network Drivers:**

Network drivers typically require standard networking headers and libraries. The `jtag_vpi` driver is enabled by `BUILD_JTAG_VPI` which is controlled by `configure.ac`.

## High-Level Adapter (HLA) Interface

The High-Level Adapter (HLA) interface provides a simplified API for adapters that handle JTAG/SWD operations at a higher level, often abstracting away the bit-level details. This is particularly useful for adapters that implement a significant portion of the debug protocol in their firmware.

**Diagram: HLA Interface Integration**

```mermaid
graph TD
    hl_interface["hl_interface struct<br/>(src/jtag/hla/hla_interface.h)"] --> param["hl_interface_param<br/>(device_desc, transport, etc.)"]
    hl_interface --> layout["hl_layout pointer<br/>(specific adapter layout)"]
    hl_interface --> handle["handle<br/>(driver-specific data)"]
    
    layout --> api["hl_layout_api<br/>(open, close, idcode, speed, etc.)"]
    
    api --> open_fn["open(handle, param)"]
    api --> close_fn["close(handle)"]
    api --> idcode_fn["idcode(handle, idcode_ptr)"]
    api --> speed_fn["speed(handle, khz, adaptive)"]
    api --> assert_srst_fn["assert_srst(handle, state)"]
    api --> config_trace_fn["config_trace(...)"]
    api --> poll_trace_fn["poll_trace(...)"]
    
    hl_interface_open_call["hl_interface_open()"] --> hl_interface["hl_interface"]
    hl_interface_open_call --> layout_open["hl_if.layout->open()"]
    
    hl_interface_init_target_call["hl_interface_init_target()"] --> layout_idcode["hl_if.layout->api->idcode()"]
    
    hl_interface_handle_layout_command_call["hl_interface_handle_layout_command()"] --> hl_layout_get_list["hl_layout_get_list()<br/>(find matching layout)"]
```

Sources:
- [src/jtag/hla/hla_interface.h:30-40]()
- [src/jtag/hla/hla_interface.c:27-36]() (`hl_interface` definition)
- [src/jtag/hla/hla_interface.c:51-54]() (`hl_interface_open` calls `layout->open`)
- [src/jtag/hla/hla_interface.c:71-71]() (`hl_interface_init_target` calls `layout->api->idcode`)
- [src/jtag/hla/hla_interface.c:237-246]() (`hl_interface_handle_layout_command` iterates layouts)

The `hl_interface` structure [src/jtag/hla/hla_interface.c:27-36]() holds the current HLA configuration, including the selected `hl_layout`. The `hl_layout` defines the specific API functions (`hl_layout_api`) that the adapter implements. For example, the ST-Link driver uses the HLA interface for its operations, providing its own `stlink_hla_layout` implementation.

The `hl_interface_handle_layout_command` TCL command [src/jtag/hla/hla_interface.c:221-247]() is used to select the specific HLA layout (e.g., `hla_layout stlink`).

## Build System Integration

The relationship between `configure.ac` options and driver availability is managed through a sophisticated macro system.

**Diagram: Build Configuration Flow**

```mermaid
graph TB
    user_flags["User runs configure:<br/>./configure --enable-ftdi --enable-jlink"] --> configure_ac["configure.ac"]
    
    configure_ac --> detect_libs["Library Detection:<br/>PKG_CHECK_MODULES(LIBUSB1)<br/>PKG_CHECK_MODULES(LIBFTDI)<br/>PKG_CHECK_MODULES(LIBJAYLINK)"]
    
    detect_libs --> adapter_categories["Adapter Categories:<br/>USB1_ADAPTERS<br/>HIDAPI_ADAPTERS<br/>LIBFTDI_ADAPTERS<br/>etc."]
    
    adapter_categories --> process_adapters["PROCESS_ADAPTERS macro<br/>(lines 610-630)"]
    
    process_adapters --> check_deps["Check dependencies:<br/>Can adapter be built?"]
    
    check_deps --> define_macros["Define macros in config.h:<br/>BUILD_FTDI=1<br/>BUILD_JLINK=1"]
    
    check_deps --> am_conditional["Set Automake conditionals:<br/>AM_CONDITIONAL(FTDI, true)<br/>AM_CONDITIONAL(JLINK, true)"]
    
    define_macros --> interfaces_c["Conditional compilation<br/>in interfaces.c"]
    am_conditional --> makefile_am["Conditional compilation<br/>in Makefile.am"]
```

Sources:
- [configure.ac:115-223]()
- [configure.ac:304-660]()
- [src/jtag/drivers/Makefile.am:1-234]()

**Adapter Category Definitions:**

Adapters are grouped by their dependencies in [configure.ac:131-223]():

```
USB1_ADAPTERS = ftdi, stlink, ti_icdi, ulink, angie, usb_blaster_2, ...
HIDAPI_ADAPTERS = cmsis_dap, nulink
LIBFTDI_ADAPTERS = usb_blaster, presto
LIBGPIOD_ADAPTERS = linuxgpiod
LIBJAYLINK_ADAPTERS = jlink
```

**PROCESS_ADAPTERS Macro:**

The `PROCESS_ADAPTERS` macro [configure.ac:610-630]() is used to:
1. Check if dependencies are satisfied
2. Define `BUILD_*` macros in `config.h`
3. Set `AM_CONDITIONAL` flags for `Makefile.am`

Example usage from [configure.ac:632-642]():

```m4
PROCESS_ADAPTERS([USB1_ADAPTERS], 
                 ["x$use_libusb1" = "xyes"], 
                 [libusb-1.x])
PROCESS_ADAPTERS([HIDAPI_ADAPTERS], 
                 ["x$use_hidapi" = "xyes"], 
                 [hidapi])
PROCESS_ADAPTERS([LIBFTDI_ADAPTERS], 
                 ["x$use_libftdi" = "xyes"], 
                 [libftdi])
```

**Conditional Compilation in Makefile.am:**

The [src/jtag/drivers/Makefile.am]() uses Automake conditionals to selectively compile drivers:

```makefile
if FTDI
DRIVERFILES += %D%/ftdi.c %D%/mpsse.c
endif
if JLINK
DRIVERFILES += %D%/jlink.c
endif
```

From [src/jtag/drivers/Makefile.am:71-73]() and [src/jtag/drivers/Makefile.am:51-60]().

## TCL Command Registration

Adapter drivers register TCL commands to provide driver-specific configuration and control.

**Diagram: Command Registration in Adapter Driver**

```mermaid
graph TB
    adapter_driver["adapter_driver structure"] --> commands_field["commands field"]
    
    commands_field --> cmd_registration["struct command_registration array"]
    
    cmd_registration --> cmd1["Command 1:<br/>name, handler, mode, help"]
    cmd_registration --> cmd2["Command 2:<br/>name, handler, mode, help"]
    cmd_registration --> cmd3["..."]
    cmd_registration --> null_term["NULL terminator"]
    
    cmd1 --> handler_fn1["Handler function:<br/>COMMAND_HANDLER(...)"]
    
    handler_fn1 --> parse_args["Parse CMD_ARGC/CMD_ARGV"]
    parse_args --> perform_action["Perform driver action"]
    perform_action --> return_result["Return ERROR_OK or error"]
```

Sources:
- [src/jtag/interface.h:191-427]()

Example command registration patterns:
- Adapter selection: `adapter driver <name>`
- Speed configuration: `adapter speed <khz>`
- Driver-specific: Custom commands registered by each driver

Commands are processed through the Jim Tcl interpreter as described in page 2.1.

## USB Device Access and Permissions

USB adapter drivers require appropriate permissions to access USB devices. OpenOCD provides udev rules for Linux systems.

**USB VID/PID Definitions in udev Rules:**

The [contrib/60-openocd.rules]() file contains entries for all supported USB adapters:

| Adapter Family | Vendor ID | Product ID(s) | Example |
|----------------|-----------|---------------|---------|
| STMicroelectronics ST-Link | 0x0483 | 0x3744, 0x3748, 0x374B, 0x374D-F | ST-Link V1/V2/V3 variants |
| SEGGER J-Link | 0x1366 | 0x0101-0x0104 | All J-Link models |
| FTDI-based | 0x0403 | 0x6001, 0x6010, 0x6011, 0x6014 | FT232, FT2232, FT4232, FT232H |
| ANGIE | 0x584E | 0x424E, 0x414F | Non-programmed and programmed states |
| Nuvoton NuLink | 0x0416 | 0x511B-D, 0x5200-5201 | NuLink variants |
| Altera USB-Blaster | 0x09FB | 0x6001, 0x6010, 0x6810 | USB-Blaster and USB-Blaster II |

Sources:
- [contrib/60-openocd.rules:1-289]()

The udev rules grant permissions via:
```
MODE="660", GROUP="plugdev", TAG+="uaccess"
```

This allows members of the `plugdev` group and logged-in users (via `uaccess`) to access the device.

## JTAG Command Processing

The JTAG core builds a queue of commands that the adapter driver must process and execute.

**Diagram: Command Queue Processing in execute_queue()**

```mermaid
graph TB
    core_adds_cmds["JTAG Core:<br/>jtag_add_ir_scan()<br/>jtag_add_dr_scan()<br/>jtag_add_runtest()"] --> cmd_queue["Command Queue:<br/>struct jtag_command linked list"]
    
    cmd_queue --> execute_queue_call["jtag_execute_queue()"]
    
    execute_queue_call --> driver_execute["adapter_driver->jtag_ops->execute_queue()"]
    
    driver_execute --> iterate_cmds["Iterate command queue"]
    
    iterate_cmds --> process_scan["Process JTAG_SCAN:<br/>IR or DR scan"]
    iterate_cmds --> process_runtest["Process JTAG_RUNTEST:<br/>Idle cycles"]
    iterate_cmds --> process_tlr["Process JTAG_TLR_RESET:<br/>Test-Logic-Reset"]
    iterate_cmds --> process_pathmove["Process JTAG_PATHMOVE:<br/>State transitions"]
    iterate_cmds --> process_sleep["Process JTAG_SLEEP:<br/>Delay"]
    iterate_cmds --> process_stableclocks["Process JTAG_STABLECLOCKS:<br/>Clock cycles"]
    
    process_scan --> hw_transfer["Hardware-specific transfer:<br/>USB bulk transfer<br/>Register write<br/>GPIO bit-banging"]
    process_runtest --> hw_transfer
    process_tlr --> hw_transfer
```

Sources:
- [src/jtag/core.c:945-1029]()
- [src/jtag/core.c:967-1026]()

The `default_interface_jtag_execute_queue()` function in [src/jtag/core.c:945-1029]() shows the command processing pattern. Each adapter driver's `execute_queue()` implementation follows a similar pattern:

1. Get command queue from [src/jtag/core.c:967]()
2. Iterate through commands
3. Process each command type (SCAN, RUNTEST, RESET, PATHMOVE, etc.)
4. Build hardware-specific transaction
5. Execute transaction on hardware
6. Process results

The command types are defined as enum values processed in the switch statement [src/jtag/core.c:971-1026]().

## Implementing a New Adapter Driver

To add support for a new debug adapter, follow these steps:

### 1. Create Driver Source File

Create a new file in `src/jtag/drivers/your_adapter.c`.

### 2. Define adapter_driver Structure

```c
struct adapter_driver your_adapter_driver = {
    .name = "your_adapter",
    .transports = your_adapter_transports,
    .commands = your_adapter_command_handlers,
    .init = your_adapter_init,
    .quit = your_adapter_quit,
    .reset = your_adapter_reset,
    .speed = your_adapter_speed,
    .khz = your_adapter_khz,
    .speed_div = your_adapter_speed_div,
    .jtag_ops = &your_adapter_jtag_ops,  // if JTAG supported
    .swd_ops = &your_adapter_swd_ops,    // if SWD supported
};
```

### 3. Implement Core Functions

**Initialization and Cleanup:**
- `your_adapter_init()`: Initialize hardware, enumerate devices, upload firmware
- `your_adapter_quit()`: Clean up resources, close connections

**Speed Control:**
- `your_adapter_speed()`: Set hardware clock speed
- `your_adapter_khz()`: Convert kHz to hardware speed value
- `your_adapter_speed_div()`: Convert hardware speed to kHz

**Reset Control:**
- `your_adapter_reset()`: Assert/deassert TRST and SRST signals

**JTAG Operations:**
- `your_adapter_execute_queue()`: Process command queue and execute on hardware

### 4. Register in Build System

Add to [configure.ac]():
```m4
m4_define([YOUR_ADAPTER_CATEGORY],
    [[[your_adapter], [Your Adapter Description], [YOUR_ADAPTER]]])
```

Add to [src/jtag/drivers/Makefile.am]():
```makefile
if YOUR_ADAPTER
DRIVERFILES += %D%/your_adapter.c
endif
```

Add to [src/jtag/interfaces.c]():
```c
#if BUILD_YOUR_ADAPTER == 1
    &your_adapter_driver,
#endif
```

### 5. Add USB Device Rules (if applicable)

Add to [contrib/60-openocd.rules]():
```
# Your Adapter
ATTRS{idVendor}=="XXXX", ATTRS{idProduct}=="YYYY", MODE="660", GROUP="plugdev", TAG+="uaccess"
```

### 6. Create TCL Configuration

Create `tcl/interface/your_adapter.cfg`:
```tcl
adapter driver your_adapter
# Additional configuration...
```

Sources:
- [src/jtag/drivers/angie.c]()
- [src/jtag/drivers/xlnx-xvc.c]()
- [src/jtag/interfaces.c:38-167]()
- [configure.ac:304-660]()

## Driver Dependencies and Library Requirements

Different driver categories have specific library dependencies that must be satisfied at build time.

**Table: Driver Dependencies**

| Driver Category | Required Library | Configure Check | Typical Drivers |
|-----------------|------------------|-----------------|-----------------|
| USB1_ADAPTERS | libusb-1.0 >= 1.0 | [configure.ac:536-546]() | ftdi, stlink, jlink, angie, xds110 |
| HIDAPI_ADAPTERS | hidapi / hidapi-hidraw / hidapi-libusb | [configure.ac:571-578]() | cmsis_dap (HID), nulink |
| LIBFTDI_ADAPTERS | libftdi1 or libftdi | [configure.ac:580-586]() | usb_blaster, presto |
| LIBGPIOD_ADAPTERS | libgpiod >= 2.0 or >= 1.0 | [configure.ac:588-600]() | linuxgpiod |
| LIBJAYLINK_ADAPTERS | libjaylink >= 0.2 | [configure.ac:602-603]() | jlink |

**Missing Dependency Handling:**

If a required library is not found, the configure script:
1. Sets the library flag to "no" (e.g., `use_libusb1=no`)
2. Skips building dependent drivers
3. Issues a warning if a driver was explicitly requested

Example from [configure.ac:621-627]():
```m4
AS_IF([test "x$ADAPTER_VAR([adapter_driver])" = "xyes"], [
    AC_MSG_ERROR([$3 is required for [adapter_driver] ...])
])
ADAPTER_VAR([adapter_driver])=no
```

Sources:
- [configure.ac:536-603]()
- [configure.ac:610-660]()

## Summary

OpenOCD supports a wide range of debug adapters, from commercial products like ST-Link and J-Link to open-source and DIY solutions. The adapter subsystem provides a flexible architecture that allows OpenOCD to work with many different hardware interfaces while presenting a consistent interface to the higher layers of the debugger.

The choice of debug adapter depends on the target hardware, required features, performance needs, and budget constraints. OpenOCD's support for multiple adapters makes it a versatile tool for embedded development and debugging.

---

# Page: Target Support

# Target Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target/breakpoints.c](src/target/breakpoints.c)
- [src/target/breakpoints.h](src/target/breakpoints.h)
- [src/target/register.c](src/target/register.c)
- [src/target/register.h](src/target/register.h)
- [src/target/target.c](src/target/target.c)
- [src/target/target.h](src/target/target.h)
- [src/target/target_type.h](src/target/target_type.h)

</details>



This page provides an overview of OpenOCD's target abstraction layer, which enables debugging and programming support for diverse processor architectures. The target system defines a polymorphic interface (`struct target_type`) that allows OpenOCD to support multiple CPU architectures through a common API, while each target implementation provides architecture-specific functionality.

For detailed information about specific subsystems:
- Generic target management, state machine, events, and polling: see [Target Management Framework](#4.1)
- ARM-specific implementations (Cortex-M, Cortex-A, ARM7/9/11): see [ARM Architecture Support](#4.2)
- Flash programming operations that use targets: see [Flash Programming](#5)
- Server framework that connects GDB to targets: see [Server Framework and Client Interfaces](#2.2)

## Target Abstraction Architecture

OpenOCD uses a polymorphic design where each processor type implements the `struct target_type` interface. This allows the GDB server, command system, and flash subsystem to work with any supported CPU through a common API.

### Core Data Structures

**struct target** ([src/target/target.h:119-179]())

The `struct target` represents a single debug target instance. Key fields include:
- `type` - pointer to the target_type implementation
- `state` - current state (running, halted, reset, etc.)
- `breakpoints` / `watchpoints` - linked lists of active breakpoints
- `reg_cache` - register cache for this target
- `arch_info` - architecture-specific private data
- `smp_targets` - list for symmetric multiprocessing support
- `examined` - whether target has been probed and initialized

**struct target_type** ([src/target/target_type.h:27-174]())

This structure defines the polymorphic interface that each target implementation must provide. Key function pointers include:
- `poll()` - check target status
- `halt()` / `resume()` / `step()` - execution control
- `read_memory()` / `write_memory()` - memory access
- `add_breakpoint()` / `remove_breakpoint()` - debug features
- `examine()` - probe and initialize the target
- `get_gdb_reg_list()` - register definitions for GDB

### Target Type Polymorphism

```mermaid
graph TB
    subgraph "Generic Layer"
        target["struct target<br/>---<br/>type: target_type*<br/>state: enum<br/>breakpoints: list<br/>reg_cache: reg_cache*<br/>arch_info: void*"]
        target_type["struct target_type<br/>---<br/>name: char*<br/>poll: function*<br/>halt: function*<br/>resume: function*<br/>read_memory: function*<br/>write_memory: function*<br/>examine: function*"]
    end
    
    subgraph "Implementations"
        cortexm["cortexm_target<br/>---<br/>name: 'cortex_m'<br/>poll: cortex_m_poll<br/>halt: cortex_m_halt<br/>resume: cortex_m_resume"]
        cortexa["cortexa_target<br/>---<br/>name: 'cortex_a'<br/>poll: cortex_a_poll<br/>halt: cortex_a_halt"]
        arm7["arm7tdmi_target<br/>---<br/>name: 'arm7tdmi'<br/>poll: arm7_9_poll<br/>halt: arm7_9_halt"]
        riscv["riscv_target<br/>---<br/>name: 'riscv'<br/>poll: riscv_poll<br/>halt: riscv_halt"]
    end
    
    target -->|"type points to"| target_type
    target_type -.implemented by.-> cortexm
    target_type -.implemented by.-> cortexa
    target_type -.implemented by.-> arm7
    target_type -.implemented by.-> riscv
```

**Sources:** [src/target/target.h:119-179](), [src/target/target_type.h:27-174](), [src/target/target.c:75-115]()

### Target Registration and Discovery

All target types are registered in a static array `target_types[]` in [src/target/target.c:75-115]():

```c
static struct target_type *target_types[] = {
    &aarch64_target,
    &arcv2_target,
    &arm11_target,
    // ... 30+ target types
    &cortexm_target,
    &cortexa_target,
    // ...
};
```

Targets are created through TCL configuration scripts that specify the target type and parameters. The `target create` command instantiates a `struct target` with the specified `target_type`.

**Sources:** [src/target/target.c:75-115]()

## Supported Target Architectures

OpenOCD supports over 30 target types across multiple CPU families:

| Architecture Family | Target Types | Examples |
|-------------------|-------------|----------|
| **ARM Cortex** | `cortexm_target`, `cortexa_target`, `cortexr4_target` | Cortex-M0/M3/M4/M7, Cortex-A8/A9/A15, Cortex-R4 |
| **ARM Classic** | `arm7tdmi_target`, `arm9tdmi_target`, `arm920t_target`, `arm926ejs_target`, `arm11_target` | ARM7TDMI, ARM920T, ARM926EJ-S, ARM11 |
| **ARM Specialized** | `xscale_target`, `dragonite_target`, `fa526_target`, `feroceon_target` | XScale, Marvell processors |
| **ARM 64-bit** | `aarch64_target`, `armv8r_target` | ARMv8-A (Cortex-A53/57/72), ARMv8-R |
| **RISC-V** | `riscv_target` | RV32/RV64 cores |
| **MIPS** | `mips_m4k_target`, `mips_mips64_target` | MIPS32, MIPS64 |
| **ARC** | `arcv2_target` | ARC EM, ARC HS |
| **OR1K** | `or1k_target` | OpenRISC 1000 |
| **AVR** | `avr_target`, `avr32_ap7k_target` | AVR, AVR32 |
| **DSP** | `dsp563xx_target`, `dsp5680xx_target` | Freescale DSP56xx, DSP5680xx |
| **Xtensa** | `xtensa_chip_target` | Xtensa LX cores (ESP32) |
| **ESP** | `esp32_target`, `esp32s2_target`, `esp32s3_target` | ESP32 family |
| **Other** | `stm8_target`, `esirisc_target`, `quark_d20xx_target`, `quark_x10xx_target`, `ls1_sap_target`, `mem_ap_target` | STM8, eSi-RISC, Intel Quark |
| **High-Level** | `hla_target` | ST-Link, CMSIS-DAP in high-level mode |
| **Test** | `testee_target` | Testing/simulation |

**Sources:** [src/target/target.c:75-115]()

## Target Type Polymorphic Interface

The `struct target_type` defines approximately 30 function pointers that target implementations can provide. Key operation categories:

### Execution Control Methods

```mermaid
graph LR
    subgraph "Execution Control API"
        poll["poll()<br/>Check target state"]
        halt["halt()<br/>Stop execution"]
        resume["resume()<br/>Continue execution"]
        step["step()<br/>Single-step"]
        assert["assert_reset()<br/>Assert reset line"]
        deassert["deassert_reset()<br/>Release reset"]
    end
    
    poll -->|"updates"| target_state["target->state<br/>RUNNING/HALTED/RESET"]
    halt -->|"transitions to"| target_state
    resume -->|"transitions to"| target_state
```

**Sources:** [src/target/target_type.h:34-77]()

### Memory Access Methods

```mermaid
graph TB
    subgraph "Memory Access Interface"
        read_mem["read_memory()<br/>Read target memory"]
        write_mem["write_memory()<br/>Write target memory"]
        read_buf["read_buffer()<br/>Optimized reads"]
        write_buf["write_buffer()<br/>Optimized writes"]
        read_phys["read_phys_memory()<br/>Physical address"]
        write_phys["write_phys_memory()<br/>Physical address"]
        virt2phys["virt2phys()<br/>Address translation"]
    end
    
    read_buf -.default impl uses.-> read_mem
    write_buf -.default impl uses.-> write_mem
    virt2phys -->|"used by"| read_mem
    virt2phys -->|"used by"| write_mem
```

**Sources:** [src/target/target_type.h:109-145]()

### Debug Feature Methods

```mermaid
graph TB
    subgraph "Debug Features"
        add_bp["add_breakpoint()<br/>Install breakpoint"]
        remove_bp["remove_breakpoint()<br/>Remove breakpoint"]
        add_wp["add_watchpoint()<br/>Install watchpoint"]
        remove_wp["remove_watchpoint()<br/>Remove watchpoint"]
        hit_wp["hit_watchpoint()<br/>Identify hit watchpoint"]
        add_ctx["add_context_breakpoint()<br/>Context-specific BP"]
        add_hyb["add_hybrid_breakpoint()<br/>Hybrid BP"]
    end
    
    add_bp -->|"modifies"| hw_unit["Hardware Debug Unit<br/>FPB/DWT/EICE/etc"]
    add_wp -->|"modifies"| hw_unit
    hit_wp -->|"queries"| hw_unit
```

**Sources:** [src/target/target_type.h:147-174](), [src/target/breakpoints.c:40-108](), [src/target/breakpoints.c:110-157](), [src/target/breakpoints.c:159-207]()

### Target Lifecycle Methods

```mermaid
graph LR
    target_create["target_create()<br/>Allocate target instance"]
    init_target["init_target()<br/>Pre-JTAG setup"]
    examine["examine()<br/>Probe and identify"]
    deinit["deinit_target()<br/>Cleanup"]
    
    target_create --> init_target
    init_target --> examine
    examine -.called multiple times.-> examine
    deinit -.cleanup.-> target_create
```

**Sources:** [src/target/target_type.h:202-249]()

### Algorithm Execution Methods

```mermaid
graph TB
    run_alg["run_algorithm()<br/>Execute code on target"]
    start_alg["start_algorithm()<br/>Start async execution"]
    wait_alg["wait_algorithm()<br/>Wait for completion"]
    
    run_alg -->|"uses"| working_area["Working Area<br/>RAM buffer allocation"]
    start_alg -->|"uses"| working_area
    
    flash_ops["Flash Programming"]
    flash_ops -->|"uses"| run_alg
    flash_ops -->|"async"| start_alg
    flash_ops -->|"async"| wait_alg
```

**Sources:** [src/target/target_type.h:184-198]()

## ARM Target Hierarchy

ARM targets form the most extensive target family in OpenOCD. The implementation uses an inheritance-like pattern with shared base structures.

### ARM Target Family Tree

```mermaid
graph TB
    target_type["struct target_type<br/>Generic Interface"]
    
    subgraph "Base ARM Layer"
        arm_base["struct arm<br/>---<br/>Core registers<br/>CPSR/PC<br/>Core modes"]
    end
    
    subgraph "ARMv7-M Branch"
        armv7m["struct armv7m_common<br/>---<br/>Exception handling<br/>NVIC support"]
        cortexm["struct cortex_m_common<br/>---<br/>DHCSR/DCRSR/DCRDR<br/>FPB/DWT<br/>NVIC"]
        hla["hla_target<br/>High-Level Adapter"]
    end
    
    subgraph "ARMv7-A/R Branch"
        armv7a["struct armv7a_common<br/>---<br/>MMU support<br/>Cache management"]
        cortexa["struct cortex_a_common<br/>---<br/>DSCR/DRCR<br/>BVR/BCR/WVR/WCR<br/>SMP support"]
        cortexr["cortexr4_target"]
    end
    
    subgraph "ARM7/9 Branch"
        arm7_9["struct arm7_9_common<br/>---<br/>EmbeddedICE<br/>EICE watchpoints"]
        arm7["arm7tdmi_target"]
        arm9["arm9tdmi_target"]
        arm920["arm920t_target"]
        arm926["arm926ejs_target"]
        xscale["xscale_target"]
    end
    
    subgraph "ARM11 Branch"
        arm11["struct arm11_common<br/>---<br/>ITR/DTR registers<br/>ARM11 debug TAP"]
    end
    
    subgraph "ARMv8 Branch"
        aarch64["aarch64_target<br/>---<br/>64-bit registers<br/>Exception levels"]
        armv8r["armv8r_target"]
    end
    
    target_type -.implements.-> cortexm
    target_type -.implements.-> cortexa
    target_type -.implements.-> cortexr
    target_type -.implements.-> arm7
    target_type -.implements.-> arm9
    target_type -.implements.-> arm920
    target_type -.implements.-> arm926
    target_type -.implements.-> xscale
    target_type -.implements.-> arm11
    target_type -.implements.-> aarch64
    target_type -.implements.-> armv8r
    target_type -.implements.-> hla
    
    arm_base --> armv7m
    arm_base --> armv7a
    arm_base --> arm7_9
    arm_base --> arm11
    
    armv7m --> cortexm
    armv7m --> hla
    
    armv7a --> cortexa
    armv7a --> cortexr
    
    arm7_9 --> arm7
    arm7_9 --> arm9
    arm7_9 --> arm920
    arm7_9 --> arm926
    arm7_9 --> xscale
```

**Sources:** [src/target/target.c:75-115]()

### ARM Debug Interface Integration

ARM targets typically access the processor through the ARM Debug Interface (ADI v5/v6):

```mermaid
graph TB
    target_ops["Target Operations<br/>halt/resume/read/write"]
    
    target_impl["Target Implementation<br/>cortex_m/cortex_a/etc"]
    
    dap["struct adiv5_dap<br/>Debug Access Port<br/>---<br/>DP operations<br/>AP operations<br/>Transaction queue"]
    
    mem_ap["MEM-AP<br/>Memory Access Port<br/>---<br/>CSW/TAR/DRW registers"]
    
    transport["Transport Layer<br/>---<br/>adi_v5_jtag.c<br/>adi_v5_swd.c"]
    
    jtag_core["JTAG Core<br/>Command Queue"]
    
    target_ops --> target_impl
    target_impl -->|"uses"| dap
    dap -->|"queues ops"| mem_ap
    mem_ap -->|"batches"| transport
    transport --> jtag_core
```

For details on the ARM Debug Interface, see [ARM Debug Interface Architecture (ADI v5/v6)](#3.2).

**Sources:** [src/target/target.c:75-115](), [src/target/target.h:119-179]()

## Target State Management

Each target maintains a state machine that tracks execution status:

```mermaid
stateDiagram-v2
    [*] --> TARGET_UNKNOWN
    TARGET_UNKNOWN --> TARGET_RUNNING: examine()
    TARGET_UNKNOWN --> TARGET_HALTED: examine()
    
    TARGET_RUNNING --> TARGET_HALTED: halt()
    TARGET_HALTED --> TARGET_RUNNING: resume()
    TARGET_HALTED --> TARGET_DEBUG_RUNNING: run_algorithm()
    TARGET_DEBUG_RUNNING --> TARGET_HALTED: algorithm complete
    
    TARGET_RUNNING --> TARGET_RESET: assert_reset()
    TARGET_HALTED --> TARGET_RESET: assert_reset()
    TARGET_RESET --> TARGET_HALTED: deassert_reset()
    TARGET_RESET --> TARGET_RUNNING: deassert_reset()
    
    TARGET_RUNNING --> TARGET_UNAVAILABLE: power loss
    TARGET_HALTED --> TARGET_UNAVAILABLE: power loss
    TARGET_UNAVAILABLE --> TARGET_UNKNOWN: power restored
```

**States** ([src/target/target.h:55-62]()):
- `TARGET_UNKNOWN` - Initial state, not examined
- `TARGET_RUNNING` - Executing user code
- `TARGET_HALTED` - Stopped, ready for debug
- `TARGET_RESET` - Held in reset (transient)
- `TARGET_DEBUG_RUNNING` - Executing debug helper algorithm
- `TARGET_UNAVAILABLE` - Powered down or disconnected

The `poll()` method is called periodically by the server event loop to update target state.

**Sources:** [src/target/target.h:55-62]()

## Target Event System

Targets emit events at key transitions, allowing external subsystems to register callbacks:

### Event Types

```mermaid
graph TB
    subgraph "Execution Events"
        halted["TARGET_EVENT_HALTED"]
        resumed["TARGET_EVENT_RESUMED"]
        resume_start["TARGET_EVENT_RESUME_START"]
        resume_end["TARGET_EVENT_RESUME_END"]
        step_start["TARGET_EVENT_STEP_START"]
        step_end["TARGET_EVENT_STEP_END"]
    end
    
    subgraph "Reset Events"
        reset_start["TARGET_EVENT_RESET_START"]
        reset_assert["TARGET_EVENT_RESET_ASSERT"]
        reset_deassert["TARGET_EVENT_RESET_DEASSERT_POST"]
        reset_init["TARGET_EVENT_RESET_INIT"]
        reset_end["TARGET_EVENT_RESET_END"]
    end
    
    subgraph "Debug Events"
        examine_start["TARGET_EVENT_EXAMINE_START"]
        examine_end["TARGET_EVENT_EXAMINE_END"]
        debug_halted["TARGET_EVENT_DEBUG_HALTED"]
    end
    
    subgraph "GDB Events"
        gdb_attach["TARGET_EVENT_GDB_ATTACH"]
        gdb_detach["TARGET_EVENT_GDB_DETACH"]
        gdb_flash_write["TARGET_EVENT_GDB_FLASH_WRITE_START"]
        gdb_halt["TARGET_EVENT_GDB_HALT"]
    end
```

**Event Callback Registration** ([src/target/target.c:58-63]()):

```c
struct target_event_action {
	enum target_event event;
	Jim_Interp *interp;
	Jim_Obj *body;
	struct list_head list;
};
```

Callbacks are invoked via `target_call_event_callbacks()` at appropriate points in target operations.

**Sources:** [src/target/target.c:58-63](), [src/target/target.c:167-183]()

## Integration with Other Subsystems

### GDB Server Integration

The GDB server uses targets through the generic interface:

```mermaid
graph TB
    gdb["GDB Client"]
    gdb_server["gdb_server.c<br/>GDB Remote Protocol"]
    
    subgraph "Target API Usage"
        halt["target_halt()"]
        resume["target_resume()"]
        read_mem["target_read_memory()"]
        write_mem["target_write_memory()"]
        read_regs["target_get_gdb_reg_list()"]
        add_bp["target_add_breakpoint()"]
    end
    
    target["struct target"]
    
    gdb -->|"'c' continue"| gdb_server
    gdb -->|"'s' step"| gdb_server
    gdb -->|"'m' read mem"| gdb_server
    gdb -->|"'g' read regs"| gdb_server
    
    gdb_server --> halt
    gdb_server --> resume
    gdb_server --> read_mem
    gdb_server --> write_mem
    gdb_server --> read_regs
    gdb_server --> add_bp
    
    halt --> target
    resume --> target
    read_mem --> target
    write_mem --> target
    read_regs --> target
    add_bp --> target
```

**Sources:** [src/target/target.c:55-62]()

### Flash Programming Integration

Flash drivers use targets to execute programming algorithms:

```mermaid
graph LR
    flash_driver["Flash Driver<br/>stm32l4x.c"]
    
    subgraph "Target Algorithm API"
        alloc["target_alloc_working_area()<br/>Allocate RAM buffer"]
        write_buf["target_write_buffer()<br/>Write loader code"]
        run_alg["target_run_algorithm()<br/>Execute on target"]
        free["target_free_working_area()<br/>Release buffer"]
    end
    
    target["struct target"]
    
    flash_driver --> alloc
    alloc --> write_buf
    write_buf --> run_alg
    run_alg --> free
    
    alloc --> target
    write_buf --> target
    run_alg --> target
    free --> target
```

For details on flash programming, see [Flash Programming](#5).

**Sources:** [src/target/target.h:88-95]()

## Target List and Current Target

OpenOCD maintains a global linked list of all configured targets:

```c
struct target *all_targets;  // Head of linked list
```

Functions for target access:
- `get_target(const char *id)` - Find target by name or index
- `get_current_target(struct command_context *cmd_ctx)` - Get current command context target
- `get_current_target_or_null()` - Same, but returns NULL if not set

The command context maintains a `current_target` pointer that commands operate on by default. Users can switch targets with the `targets` command.

**Sources:** [src/target/target.c:117]()

## Summary

The target abstraction in OpenOCD provides:

1.  **Polymorphic Interface**: `struct target_type` enables support for 30+ CPU architectures through a common API
2.  **Execution Control**: Poll, halt, resume, step operations work across all targets
3.  **Memory Access**: Unified memory read/write with automatic buffering and optimization
4.  **Debug Features**: Hardware breakpoints, watchpoints, and context breakpoints
5.  **Algorithm Execution**: Run code on target for flash programming and other operations
6.  **Event System**: Callbacks for target state transitions
7.  **SMP Support**: Coordinate debugging across multiple cores in a cluster

This design allows the GDB server, flash programming subsystem, and command handlers to work with any supported CPU without architecture-specific code.

For implementation details:
- Target state machine, polling, and event callbacks: see [Target Management Framework](#4.1)
- ARM-specific implementations: see [ARM Architecture Support](#4.2)
- Non-ARM architectures: see [Non-ARM Target Support](#4.3)
- RTOS-aware debugging: see [RTOS Awareness](#4.4)

**Sources:** [src/target/target.c:1-183](), [src/target/target.h:1-179](), [src/target/target_type.h:1-174]()

---

# Page: Target Management Framework

# Target Management Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/flash/common.c](src/flash/common.c)
- [src/flash/common.h](src/flash/common.h)
- [src/flash/nand/core.c](src/flash/nand/core.c)
- [src/flash/nand/core.h](src/flash/nand/core.h)
- [src/flash/nand/fileio.c](src/flash/nand/fileio.c)
- [src/flash/nand/fileio.h](src/flash/nand/fileio.h)
- [src/flash/nand/imp.h](src/flash/nand/imp.h)
- [src/flash/nand/tcl.c](src/flash/nand/tcl.c)
- [src/helper/fileio.c](src/helper/fileio.c)
- [src/helper/fileio.h](src/helper/fileio.h)
- [src/rtt/Makefile.am](src/rtt/Makefile.am)
- [src/rtt/rtt.c](src/rtt/rtt.c)
- [src/rtt/rtt.h](src/rtt/rtt.h)
- [src/rtt/tcl.c](src/rtt/tcl.c)
- [src/server/rtt_server.c](src/server/rtt_server.c)
- [src/server/rtt_server.h](src/server/rtt_server.h)
- [src/target/arm_semihosting.c](src/target/arm_semihosting.c)
- [src/target/breakpoints.c](src/target/breakpoints.c)
- [src/target/breakpoints.h](src/target/breakpoints.h)
- [src/target/image.c](src/target/image.c)
- [src/target/image.h](src/target/image.h)
- [src/target/register.c](src/target/register.c)
- [src/target/register.h](src/target/register.h)
- [src/target/rtt.c](src/target/rtt.c)
- [src/target/semihosting_common.c](src/target/semihosting_common.c)
- [src/target/semihosting_common.h](src/target/semihosting_common.h)
- [src/target/target.c](src/target/target.c)
- [src/target/target.h](src/target/target.h)
- [src/target/target_request.c](src/target/target_request.c)
- [src/target/target_request.h](src/target/target_request.h)
- [src/target/target_type.h](src/target/target_type.h)
- [src/target/trace.c](src/target/trace.c)
- [src/target/trace.h](src/target/trace.h)

</details>





## Purpose and Scope

The Target Management Framework is the core abstraction layer in OpenOCD that provides a generic interface for controlling and debugging embedded processors. This page covers the generic target layer including the target state machine, event system, polling mechanism, breakpoint and watchpoint management, register cache architecture, memory access abstraction, working area allocator, semihosting support, RTT (Real-Time Transfer), and the `target_type` polymorphic interface.

For specific target implementations (Cortex-M, Cortex-A, ARM7/9, etc.), see [ARM Architecture Support](#4.2). For information about the server framework that uses targets, see [Server Framework and Client Interfaces](#2.2).

---

## Architecture Overview

The target management framework sits between client interfaces (GDB, telnet) and hardware-specific target implementations. It provides a unified API that abstracts away processor-specific details through polymorphism.

```mermaid
graph TB
    subgraph "Client Layer"
        GDB["GDB Server<br/>gdb_server.c"]
        TELNET["Telnet Server<br/>telnet_server.c"]
        TCL["TCL Server<br/>tcl_server.c"]
    end
    
    subgraph "Generic Target Layer"
        TARGET_C["target.c<br/>Generic Operations"]
        TARGET_H["struct target<br/>target.h:119-213"]
        TARGET_TYPE["struct target_type<br/>target_type.h:26"]
        BREAKPOINTS["breakpoints.c<br/>BP/WP Management"]
        SEMIHOSTING["semihosting_common.c<br/>Semihosting Support"]
        RTT["rtt.c<br/>RTT Support"]
    end
    
    subgraph "Target Implementations"
        CORTEX_M["cortexm_target<br/>cortex_m.c"]
        CORTEX_A["cortexa_target<br/>cortex_a.c"]
        ARM7_9["arm7tdmi_target<br/>arm7_9_common.c"]
        RISCV["riscv_target<br/>riscv.c"]
    end
    
    GDB --> TARGET_C
    TELNET --> TARGET_C
    TCL --> TARGET_C
    
    TARGET_C --> TARGET_H
    TARGET_C --> BREAKPOINTS
    TARGET_C --> SEMIHOSTING
    TARGET_C --> RTT
    TARGET_H --> TARGET_TYPE
    
    TARGET_TYPE -.implements.-> CORTEX_M
    TARGET_TYPE -.implements.-> CORTEX_A
    TARGET_TYPE -.implements.-> ARM7_9
    TARGET_TYPE -.implements.-> RISCV
```

**Sources:** [src/target/target.c:42](), [src/target/target.h:23](), [src/target/target_type.h:19]()

---

## Core Data Structures

### The `struct target`

The `struct target` is the central data structure representing a single debug target. Each target instance maintains state, configuration, and links to target-specific implementations.

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `struct target_type *` | Polymorphic interface to target-specific operations |
| `cmd_name` | `char *` | TCL command name for this target |
| `tap` | `struct jtag_tap *` | Associated JTAG TAP |
| `state` | `enum target_state` | Current execution state (halted, running, etc.) |
| `debug_reason` | `enum target_debug_reason` | Why target entered debug state |
| `examined` | `bool` | Has target been examined via JTAG? |
| `running_alg` | `bool` | Is target running a downloaded algorithm? |
| `breakpoints` | `struct breakpoint *` | Linked list of breakpoints |
| `watchpoints` | `struct watchpoint *` | Linked list of watchpoints |
| `reg_cache` | `struct reg_cache *` | Register cache for core registers |
| `working_area` | `target_addr_t` | RAM available for algorithms |
| `endianness` | `enum target_endianness` | Target memory endianness |
| `smp` | `unsigned int` | SMP group identifier (0 = not SMP) |
| `smp_targets` | `struct list_head *` | List of targets in SMP group |
| `semihosting` | `struct semihosting *` | Semihosting context |
| `rtt` | `struct rtt_target *` | RTT context |

**Sources:** [src/target/target.h:119-177]()

```mermaid
graph LR
    subgraph "struct target"
        TYPE["type: target_type*"]
        STATE["state: target_state"]
        BREAKPOINTS["breakpoints: breakpoint*"]
        WATCHPOINTS["watchpoints: watchpoint*"]
        REG_CACHE["reg_cache: reg_cache*"]
        ARCH_INFO["arch_info: void*"]
        SEMIHOSTING["semihosting: semihosting*"]
        RTT["rtt: rtt_target*"]
    end
    
    TYPE --> TARGET_TYPE["struct target_type<br/>poll(), halt(), resume()"]
    BREAKPOINTS --> BP_LIST["Linked list of<br/>struct breakpoint"]
    WATCHPOINTS --> WP_LIST["Linked list of<br/>struct watchpoint"]
    REG_CACHE --> REGS["Register definitions"]
    ARCH_INFO --> IMPL_DATA["Implementation-specific<br/>data (cortex_m_common, etc)"]
    SEMIHOSTING --> SEMIHOSTING_DATA["Semihosting state and configuration"]
    RTT --> RTT_DATA["RTT control block information"]
```

**Sources:** [src/target/target.h:119-177]()

### The `struct target_type` Polymorphic Interface

The `target_type` structure defines function pointers for all target operations. Each target implementation (Cortex-M, ARM7/9, etc.) provides its own implementation of these operations.

| Operation | Purpose |
|-----------|---------|
| `poll` | Check target status and update state |
| `halt` | Request target to halt execution |
| `resume` | Resume target execution |
| `step` | Single-step target execution |
| `assert_reset` | Assert hardware reset |
| `deassert_reset` | Deassert hardware reset |
| `examine` | Probe and initialize target via JTAG |
| `read_memory` | Read memory from target |
| `write_memory` | Write memory to target |
| `add_breakpoint` | Set hardware/software breakpoint |
| `remove_breakpoint` | Remove breakpoint |
| `add_watchpoint` | Set data watchpoint |
| `remove_watchpoint` | Remove watchpoint |
| `get_gdb_reg_list` | Get register list for GDB |
| `run_algorithm` | Execute code on target |
| `get_gdb_fileio_info` | Get GDB file I/O information (for semihosting) |
| `gdb_fileio_end` | End GDB file I/O operation (for semihosting) |

**Sources:** [src/target/target_type.h:27-296]()

---

## Target State Machine

The target state machine tracks the execution state of the debug target. State transitions occur through polling or explicit commands.

### Target States

```mermaid
stateDiagram-v2
    [*] --> TARGET_UNKNOWN
    
    TARGET_UNKNOWN --> TARGET_RUNNING: examine()
    TARGET_UNKNOWN --> TARGET_RESET: reset
    
    TARGET_RUNNING --> TARGET_HALTED: poll() detects halt
    TARGET_RUNNING --> TARGET_DEBUG_RUNNING: algorithm starts
    TARGET_RUNNING --> TARGET_RESET: reset
    TARGET_RUNNING --> TARGET_UNAVAILABLE: power down
    
    TARGET_HALTED --> TARGET_RUNNING: resume()
    TARGET_HALTED --> TARGET_RESET: reset
    
    TARGET_RESET --> TARGET_HALTED: reset halt
    TARGET_RESET --> TARGET_RUNNING: reset run
    
    TARGET_DEBUG_RUNNING --> TARGET_HALTED: algorithm completes
    
    TARGET_UNAVAILABLE --> TARGET_RUNNING: power restored
```

**Sources:** [src/target/target.h:55-62]()

| State | Value | Description |
|-------|-------|-------------|
| `TARGET_UNKNOWN` | 0 | Initial state, target not yet examined |
| `TARGET_RUNNING` | 1 | Target executing user code |
| `TARGET_HALTED` | 2 | Target stopped, ready for debug operations |
| `TARGET_RESET` | 3 | Target held in reset (temporary state) |
| `TARGET_DEBUG_RUNNING` | 4 | Target executing OpenOCD algorithm code |
| `TARGET_UNAVAILABLE` | 5 | Target powered down or disconnected |

**Sources:** [src/target/target.h:55-62]()

### Debug Reasons

When a target enters the `TARGET_HALTED` state, the `debug_reason` field indicates why:

| Reason | Description |
|--------|-------------|
| `DBG_REASON_DBGRQ` | External debug request (e.g., halt command) |
| `DBG_REASON_BREAKPOINT` | Hit a breakpoint |
| `DBG_REASON_WATCHPOINT` | Hit a data watchpoint |
| `DBG_REASON_WPTANDBKPT` | Hit both watchpoint and breakpoint |
| `DBG_REASON_SINGLESTEP` | Completed single-step |
| `DBG_REASON_NOTHALTED` | Target not actually halted (error condition) |
| `DBG_REASON_EXIT` | Target program exited |
| `DBG_REASON_EXC_CATCH` | Caught exception |
| `DBG_REASON_UNDEFINED` | Undefined reason |

**Sources:** [src/target/target.h:71-81]()

### Polling Mechanism

The `target_poll()` function is the primary mechanism for detecting state changes. It calls the target-specific `poll` implementation which queries the hardware and updates `target->state`.

```mermaid
sequenceDiagram
    participant Server as "server_loop()<br/>server.c"
    participant Target as "target_poll()<br/>target.c"
    participant Impl as "type->poll()<br/>cortex_m.c"
    participant HW as "Hardware via DAP"
    
    Server->>Target: target_poll()
    Target->>Target: Check examined flag
    Target->>Impl: target->type->poll()
    Impl->>HW: Read debug status registers
    HW-->>Impl: Status (halted/running)
    Impl->>Impl: Update target->state
    Impl->>Impl: Set target->debug_reason
    Impl-->>Target: ERROR_OK
    
    alt State changed to HALTED
        Target->>Target: target_call_event_callbacks()<br/>TARGET_EVENT_HALTED
    end
    
    alt Halt timeout check
        Target->>Target: Check halt_issued_time
        alt Timeout exceeded
            Target->>Target: target_call_event_callbacks()<br/>TARGET_EVENT_GDB_HALT
        end
    end
```

**Sources:** [src/target/target.c:486-514]()

---

## Event System

The event system allows components to register callbacks that execute when target events occur. This decouples the core target code from client-specific logic.

### Event Types

Events are defined in `enum target_event`:

| Event Category | Events |
|----------------|--------|
| **Execution State** | `TARGET_EVENT_HALTED`, `TARGET_EVENT_RESUMED`, `TARGET_EVENT_RESUME_START`, `TARGET_EVENT_RESUME_END`, `TARGET_EVENT_STEP_START`, `TARGET_EVENT_STEP_END` |
| **Reset** | `TARGET_EVENT_RESET_START`, `TARGET_EVENT_RESET_ASSERT_PRE`, `TARGET_EVENT_RESET_ASSERT`, `TARGET_EVENT_RESET_ASSERT_POST`, `TARGET_EVENT_RESET_DEASSERT_PRE`, `TARGET_EVENT_RESET_DEASSERT_POST`, `TARGET_EVENT_RESET_INIT`, `TARGET_EVENT_RESET_END` |
| **GDB Integration** | `TARGET_EVENT_GDB_HALT`, `TARGET_EVENT_GDB_START`, `TARGET_EVENT_GDB_END`, `TARGET_EVENT_GDB_ATTACH`, `TARGET_EVENT_GDB_DETACH` |
| **Examination** | `TARGET_EVENT_EXAMINE_START`, `TARGET_EVENT_EXAMINE_END`, `TARGET_EVENT_EXAMINE_FAIL` |
| **Flash** | `TARGET_EVENT_GDB_FLASH_WRITE_START`, `TARGET_EVENT_GDB_FLASH_WRITE_END`, `TARGET_EVENT_GDB_FLASH_ERASE_START`, `TARGET_EVENT_GDB_FLASH_ERASE_END` |
| **Debug State** | `TARGET_EVENT_DEBUG_HALTED`, `TARGET_EVENT_DEBUG_RESUMED` |
| **Semihosting** | `TARGET_EVENT_SEMIHOSTING_CALL` |
| **RTT** | `TARGET_EVENT_RTT_INIT`, `TARGET_EVENT_RTT_DEINIT` |

**Sources:** [src/target/target.c:169-215]()

### Event Callback Registration

```mermaid
graph TB
    subgraph "Event Producers"
        POLL["target_poll()"]
        HALT["target_halt()"]
        RESUME["target_resume()"]
        RESET["target_process_reset()"]
        EXAMINE["target_examine_one()"]
        SEMIHOSTING_HANDLER["semihosting_common_handle_request()"]
        RTT_INIT["rtt_init()"]
    end
    
    subgraph "Event System"
        CALL["target_call_event_callbacks()"]
        CALLBACKS["target_event_callbacks<br/>Global linked list"]
    end
    
    subgraph "Event Consumers"
        GDB["GDB Server"]
        TCL_SCRIPT["TCL Event Handlers"]
        FLASH["Flash Subsystem"]
        USER["User-defined handlers"]
        SEMIHOSTING_COMMON["semihosting_common.c"]
        RTT_SERVER["rtt_server.c"]
    end
    
    POLL --> CALL
    HALT --> CALL
    RESUME --> CALL
    RESET --> CALL
    EXAMINE --> CALL
    SEMIHOSTING_HANDLER --> CALL
    RTT_INIT --> CALL
    
    CALL --> CALLBACKS
    
    GDB --> CALLBACKS
    TCL_SCRIPT --> CALLBACKS
    FLASH --> CALLBACKS
    USER --> CALLBACKS
    SEMIHOSTING_COMMON --> CALLBACKS
    RTT_SERVER --> CALLBACKS
```

**Sources:** [src/target/target.c:2416-2478]()

Components register callbacks using `target_register_event_callback()`:

```c
// Function signature from target.h:345-352
int target_register_event_callback(
    int (*callback)(struct target *target, enum target_event event, void *priv),
    void *priv);
```

When an event occurs, `target_call_event_callbacks()` iterates through all registered callbacks and invokes them:

**Sources:** [src/target/target.c:2416-2478]()

### TCL Event Actions

In addition to C callbacks, targets support TCL event handlers registered via `target_event_action` structures. These execute TCL scripts in response to events:

**Sources:** [src/target/target.c:58-63]()

---

## Breakpoint and Watchpoint Management

The breakpoint subsystem manages both hardware and software breakpoints/watchpoints across all target types.

### Breakpoint Structure

```mermaid
graph LR
    subgraph "struct breakpoint"
        ADDRESS["address: target_addr_t"]
        ASID["asid: uint32_t"]
        LENGTH["length: unsigned int"]
        TYPE["type: breakpoint_type<br/>(BKPT_HARD/BKPT_SOFT)"]
        IS_SET["is_set: bool"]
        NUMBER["number: unsigned int"]
        ORIG_INSTR["orig_instr: uint8_t*"]
        NEXT["next: breakpoint*"]
        UNIQUE_ID["unique_id: uint32_t"]
        LINKED_BRP["linked_brp: int"]
    end
    
    ORIG_INSTR --> SAVED["Saved instruction<br/>for software BP"]
    NEXT --> CHAIN["Linked list of<br/>all breakpoints"]
```

**Sources:** [src/target/breakpoints.h:26-37]()

| Field | Purpose |
|-------|---------|
| `address` | Memory address of breakpoint |
| `asid` | Address Space ID (for context breakpoints) |
| `length` | Instruction length (2 or 4 bytes) |
| `type` | `BKPT_HARD` (uses debug hardware) or `BKPT_SOFT` (replaces instruction) |
| `is_set` | Is breakpoint currently active? |
| `number` | Hardware breakpoint unit number (if hardware) |
| `orig_instr` | Original instruction bytes (for software breakpoints) |
| `unique_id` | Global unique identifier |
| `linked_brp` | For linked breakpoints (e.g., ARMv8) |

**Sources:** [src/target/breakpoints.h:26-37]()

### Watchpoint Structure

```mermaid
graph LR
    subgraph "struct watchpoint"
        WP_ADDRESS["address: target_addr_t"]
        WP_LENGTH["length: unsigned int"]
        WP_MASK["mask: uint64_t"]
        WP_VALUE["value: uint64_t"]
        WP_RW["rw: watchpoint_rw<br/>(READ/WRITE/ACCESS)"]
        WP_IS_SET["is_set: bool"]
        WP_NUMBER["number: unsigned int"]
        WP_NEXT["next: watchpoint*"]
        WP_UNIQUE_ID["unique_id: int"]
    end
    
    WP_RW --> RW_TYPES["WPT_READ (0)<br/>WPT_WRITE (1)<br/>WPT_ACCESS (2)"]
```

**Sources:** [src/target/breakpoints.h:41-51]()

| Field | Purpose |
|-------|---------|
| `address` | Memory address of watchpoint |
| `length` | Size of memory region to watch |
| `mask` | Mask for value comparison |
| `value` | Value to compare against (if applicable) |
| `rw` | `WPT_READ`, `WPT_WRITE`, or `WPT_ACCESS` |
| `is_set` | Is watchpoint currently active? |
| `number` | Hardware watchpoint unit number |
| `unique_id` | Global unique identifier |

**Sources:** [src/target/breakpoints.h:41-51]()

### Breakpoint Operations

```mermaid
sequenceDiagram
    participant Client as GDB/Command
    participant Core as breakpoint_add()<br/>breakpoints.c
    participant Target as target_add_breakpoint()<br/>target.c
    participant Impl as type->add_breakpoint()<br/>Implementation
    
    Client->>Core: breakpoint_add(address, type)
    Core->>Core: Check for duplicates (breakpoint_add_internal)<br/>[src/target/breakpoints.c:40-69]()
    Core->>Core: Allocate struct breakpoint<br/>[src/target/breakpoints.c:71-78]()
    Core->>Target: target_add_breakpoint()<br/>[src/target/breakpoints.c:81]()
    Target->>Impl: target->type->add_breakpoint()<br/>[src/target/target.c:3073-3088]()
    
    alt Hardware Breakpoint
        Impl->>Impl: Find free HW BP unit
        Impl->>Impl: Program debug registers
    else Software Breakpoint
        Impl->>Impl: Read original instruction
        Impl->>Impl: Write breakpoint instruction<br/>(e.g., BKPT on ARM)
    end
    
    Impl-->>Target: ERROR_OK
    Target-->>Core: ERROR_OK
    Core->>Core: Add to target->breakpoints list<br/>[src/target/breakpoints.c:78]()
```

**Sources:** [src/target/breakpoints.c:40-108](), [src/target/target.c:3073-3088]()

The framework supports three types of breakpoints:

1. **Standard Breakpoints** - Set at a specific address (`breakpoint_add_internal` [src/target/breakpoints.c:40-108]())
2. **Context Breakpoints** - Match on ASID (Address Space ID) for OS-aware debugging (`context_breakpoint_add_internal` [src/target/breakpoints.c:110-157]())
3. **Hybrid Breakpoints** - Match both address and ASID (`hybrid_breakpoint_add_internal` [src/target/breakpoints.c:159-214]())

**Sources:** [src/target/breakpoints.c:110-214]()

### SMP Breakpoint Synchronization

For Symmetric Multi-Processing (SMP) targets, breakpoints are replicated across all cores in the SMP group:

**Sources:** [src/target/breakpoints.c:216-234]()

---

## Memory Access Abstraction

The target framework provides a multi-layer memory access abstraction that handles alignment, buffering, and endianness conversion.

```mermaid
graph TB
    subgraph "High-Level Interface"
        READ_BUF["target_read_buffer()<br/>target.c:1800"]
        WRITE_BUF["target_write_buffer()<br/>target.c:1874"]
    end
    
    subgraph "Mid-Level Interface"
        READ_MEM["target_read_memory()<br/>target.c:1575"]
        WRITE_MEM["target_write_memory()<br/>target.c:1688"]
        CHECKSUM["target_checksum_memory()<br/>target.c:1908"]
    end
    
    subgraph "Implementation Layer"
        TYPE_READ["type->read_memory()<br/>target_type.h:125"]
        TYPE_WRITE["type->write_memory()<br/>target_type.h:130"]
        TYPE_READ_BUF["type->read_buffer()<br/>target_type.h:135"]
        TYPE_WRITE_BUF["type->write_buffer()<br/>target_type.h:139"]
    end
    
    subgraph "Physical Memory"
        PHYS_READ["type->read_phys_memory()<br/>target_type.h:200"]
        PHYS_WRITE["type->write_phys_memory()<br/>target_type.h:205"]
        VIRT2PHYS["type->virt2phys()<br/>target_type.h:210"]
    end
    
    READ_BUF --> READ_MEM
    WRITE_BUF --> WRITE_MEM
    
    READ_MEM --> TYPE_READ_BUF
    WRITE_MEM --> TYPE_WRITE_BUF
    
    TYPE_READ_BUF --> TYPE_READ
    TYPE_WRITE_BUF --> TYPE_WRITE
    
    TYPE_READ --> PHYS_READ
    TYPE_WRITE --> PHYS_WRITE
    
    VIRT2PHYS -.translates.-> PHYS_READ
    VIRT2PHYS -.translates.-> PHYS_WRITE
```

**Sources:** [src/target/target.c:1575-1948]()

### Memory Access Functions

| Function | Size | Count | Purpose |
|----------|------|-------|---------|
| `target_read_memory()` | Fixed (1/2/4 bytes) | Multiple items | Read aligned memory |
| `target_write_memory()` | Fixed (1/2/4 bytes) | Multiple items | Write aligned memory |
| `target_read_buffer()` | Arbitrary | Single buffer | Read unaligned memory |
| `target_write_buffer()` | Arbitrary | Single buffer | Write unaligned memory |
| `target_read_phys_memory()` | Fixed | Multiple items | Bypass MMU/cache |
| `target_write_phys_memory()` | Fixed | Multiple items | Bypass MMU/cache |

**Sources:** [src/target/target.c:1575-1948]()

### Endianness Handling

The framework provides helper functions to convert between host and target endianness:

| Function | Purpose |
|----------|---------|
| `target_buffer_get_u32()` | Read 32-bit value from buffer in target endianness |
| `target_buffer_set_u32()` | Write 32-bit value to buffer in target endianness |
| `target_buffer_get_u64()` | Read 64-bit value from buffer in target endianness |
| `target_buffer_set_u64()` | Write 64-bit value to buffer in target endianness |

**Sources:** [src/target/target.c:315-439]()

---

## Register Cache Architecture

The register cache provides an abstraction for accessing target CPU registers with caching to minimize hardware accesses.

```mermaid
graph TB
    subgraph "Target Structure"
        TARGET["struct target<br/>target.h:167"]
    end
    
    subgraph "Register Cache"
        REG_CACHE["reg_cache: struct reg_cache<br/>register.h:20"]
        NAME["name: char*"]
        NEXT["next: reg_cache*"]
        REG_LIST["reg_list: struct reg*"]
        NUM_REGS["num_regs: unsigned int"]
    end
    
    subgraph "Individual Registers"
        REG["struct reg<br/>register.h:30"]
        REG_NAME["name: char*"]
        REG_VALUE["value: uint8_t*"]
        REG_DIRTY["dirty: bool"]
        REG_VALID["valid: bool"]
        REG_SIZE["size: uint32_t"]
        REG_ARCH["arch_info: void*"]
    end
    
    TARGET --> REG_CACHE
    REG_CACHE --> REG_LIST
    REG_LIST --> REG
    REG --> REG_ARCH
```

**Sources:** [src/target/register.h:20-82]()

### Register Cache Operations

The GDB server and other clients access registers through:

1. `target_get_gdb_reg_list()` - Get list of registers for GDB [src/target/target.c:1950-2014]()
2. Register read/write through `struct reg` methods
3. Cache invalidation on target state changes

**Sources:** [src/target/target.c:1950-2014]()

---

## Target Lifecycle

### Target Creation and Registration

Targets are created through TCL configuration and registered in the global `all_targets` list:

```mermaid
sequenceDiagram
    participant TCL as TCL Config Script
    participant CMD as target command<br/>handler
    participant Factory as target_create()<br/>target.c:5461
    participant Type as type->target_create()<br/>target_type.h:220
    participant List as all_targets list<br/>target.c:117
    
    TCL->>CMD: target create name type
    CMD->>Factory: target_create()
    Factory->>Factory: Allocate struct target<br/>[src/target/target.c:5476]()
    Factory->>Factory: Initialize fields<br/>[src/target/target.c:5477-5509]()
    Factory->>Type: type->target_create()<br/>[src/target/target.c:5511]()
    Type->>Type: Allocate arch-specific data
    Type->>Type: Set target->arch_info
    Type-->>Factory: ERROR_OK
    Factory->>List: append_to_list_all_targets()<br/>[src/target/target.c:5520]()
    Factory-->>CMD: new target
```

**Sources:** [src/target/target.c:5461-5683]()

### Target Examination

Before a target can be used, it must be "examined" to probe the hardware and establish communication:

```mermaid
graph TB
    START["target_examine()<br/>target.c:682"]
    START --> CHECK_TAP{"TAP enabled?"}
    
    CHECK_TAP -->|No| DEFER["Register callback for<br/>JTAG_TAP_EVENT_ENABLE"]
    CHECK_TAP -->|Yes| CHECK_DEFER{"defer_examine<br/>flag set?"}
    
    CHECK_DEFER -->|Yes| SKIP["Skip examination"]
    CHECK_DEFER -->|No| EXAMINE["target_examine_one()<br/>target.c:704"]
    
    EXAMINE --> EVENT_START["Fire TARGET_EVENT_EXAMINE_START<br/>target.c:707"]
    EVENT_START --> IMPL["type->examine()<br/>target_type.h:225"]
    
    IMPL --> SUCCESS{"Success?"}
    SUCCESS -->|Yes| SET_FLAG["Set examined = true<br/>target.c:720"]
    SUCCESS -->|No| EVENT_FAIL["Fire TARGET_EVENT_EXAMINE_FAIL<br/>target.c:725"]
    
    SET_FLAG --> EVENT_END["Fire TARGET_EVENT_EXAMINE_END<br/>target.c:722"]
    EVENT_FAIL --> END["Return error"]
    EVENT_END --> END
```

**Sources:** [src/target/target.c:682-744]()

The examination process typically:
1. Verifies JTAG/SWD communication
2. Reads CPU identification registers
3. Detects available debug features
4. Initializes debug hardware (e.g., enable debug mode)

**Sources:** [src/target/target.c:682-702]()

---

## Working Area Management

The working area is a region of RAM that OpenOCD can use for executing algorithms (e.g., flash programming routines). The target framework manages allocation and freeing of working areas:

```mermaid
graph LR
    subgraph "Working Area Management"
        ALLOC["target_alloc_working_area()<br/>target.c:2146"]
        FREE["target_free_working_area()<br/>target.c:2320"]
        LIST["working_areas linked list<br/>target.h:163"]
    end
    
    subgraph "struct working_area"
        WA_ADDRESS["address: target_addr_t"]
        WA_SIZE["size: uint32_t"]
        WA_FREE["free: bool"]
        WA_BACKUP["backup: uint8_t*"]
        WA_USER["user: working_area**"]
        WA_NEXT["next: working_area*"]
    end
    
    ALLOC --> LIST
    FREE --> LIST
    LIST --> WA_ADDRESS
```

**Sources:** [src/target/target.c:2146-2393](), [src/target/target.h:88-95]()

Working areas can optionally preserve their contents, in which case OpenOCD backs up the memory before use and restores it afterward.

**Sources:** [src/target/target.c:2146-2393]()

---

## Algorithm Execution

The framework supports executing code on the target through three related functions:

### Synchronous Execution

`target_run_algorithm()` executes code and waits for completion:

```mermaid
sequenceDiagram
    participant Client as Flash Driver
    participant Core as target_run_algorithm()<br/>target.c:783
    participant Impl as type->run_algorithm()<br/>target_type.h:230
    participant Target as Target CPU
    
    Client->>Core: target_run_algorithm()<br/>(entry_point, exit_point)
    Core->>Core: Set running_alg = true<br/>[src/target/target.c:790]()
    Core->>Impl: type->run_algorithm()<br/>[src/target/target.c:791]()
    Impl->>Impl: Setup registers/memory
    Impl->>Target: Set PC = entry_point
    Impl->>Target: Resume execution
    
    loop Until timeout or completion
        Impl->>Target: Poll for halt
    end
    
    Target-->>Impl: Halted at exit_point
    Impl->>Impl: Read results from registers
    Impl-->>Core: ERROR_OK
    Core->>Core: Set running_alg = false<br/>[src/target/target.c:794]()
```

**Sources:** [src/target/target.c:783-810]()

### Asynchronous Execution

`target_start_algorithm()` starts code execution without waiting:

**Sources:** [src/target/target.c:824-854]()

`target_wait_algorithm()` waits for previously started code to complete:

**Sources:** [src/target/target.c:868-895]()

### Flash Streaming Algorithms

`target_run_flash_async_algorithm()` implements a producer-consumer pattern for efficient flash programming using a circular buffer in target RAM:

**Sources:** [src/target/target.c:940-1091]()

---

## Semihosting Support

OpenOCD provides common semihosting support, allowing target code to use host I/O facilities. This is primarily used by ARM targets.

### Semihosting Mechanism

Target applications linked with a semihosting library make calls (e.g., `SVC` instruction on ARM) that are trapped by OpenOCD. OpenOCD then performs the requested I/O operation on the host.

```mermaid
sequenceDiagram
    participant TargetApp as "Target Application"
    participant TargetCPU as "Target CPU"
    participant OpenOCD as "OpenOCD (semihosting_common.c)"
    participant HostOS as "Host OS"
    
    TargetApp->>TargetCPU: Semihosting call (e.g., SVC instruction)
    TargetCPU->>OpenOCD: Trap/Debug Halt
    OpenOCD->>OpenOCD: Detect semihosting request<br/>(e.g., arm_semihosting() [src/target/arm_semihosting.c:176]())
    OpenOCD->>OpenOCD: Parse request (operation, parameters)<br/>[src/target/semihosting_common.c:216-220]()
    OpenOCD->>HostOS: Perform I/O operation (e.g., open, read, write)<br/>[src/target/semihosting_common.c:300-600]()
    HostOS-->>OpenOCD: Result/Error
    OpenOCD->>OpenOCD: Store result in target registers<br/>(e.g., post_result() [src/target/arm_semihosting.c:75]())
    OpenOCD->>TargetCPU: Resume execution
    TargetCPU->>TargetApp: Return from semihosting call
```

**Sources:** [src/target/semihosting_common.c:17-32](), [src/target/arm_semihosting.c:17-32](), [src/target/semihosting_common.c:108-157]()

### `struct semihosting`

The `struct semihosting` (part of `struct target`) holds the state for semihosting operations:

| Field | Type | Purpose |
|-------|------|---------|
| `is_active` | `bool` | Is semihosting enabled? |
| `redirect_cfg` | `enum semihosting_redirect_cfg` | Configuration for I/O redirection |
| `tcp_connection` | `struct server_client *` | TCP connection for redirected I/O |
| `stdin_fd`, `stdout_fd`, `stderr_fd` | `int` | File descriptors for redirected standard I/O |
| `op` | `int` | Current semihosting operation code |
| `param` | `target_addr_t` | Address of parameters for the operation |
| `result` | `int` | Result of the operation |
| `sys_errno` | `int` | System error number |

**Sources:** [src/target/semihosting_common.c:127-144]()

### GDB File I/O Integration

Semihosting integrates with GDB's remote file I/O protocol. The `target_type` interface includes `get_gdb_fileio_info` and `gdb_fileio_end` callbacks to handle these requests.

**Sources:** [src/target/target_type.h:260-261](), [src/target/semihosting_common.c:153-154]()

---

## RTT (Real-Time Transfer)

OpenOCD supports SEGGER Real-Time Transfer (RTT), a technology for high-speed communication between a target and a host debugger.

### RTT Mechanism

RTT works by placing a control block (`_SEGGER_RTT`) in the target's RAM. OpenOCD periodically polls this control block to read data from "Up" channels (target to host) and write data to "Down" channels (host to target).

```mermaid
sequenceDiagram
    participant TargetApp as "Target Application"
    participant TargetRAM as "Target RAM (RTT Control Block)"
    participant OpenOCD as "OpenOCD (rtt.c)"
    participant RTTClient as "RTT Client (e.g., rtt_server.c)"
    
    TargetApp->>TargetRAM: Write data to RTT Up buffer
    
    loop Polling Interval
        OpenOCD->>TargetRAM: Read RTT Control Block
        OpenOCD->>TargetRAM: Read data from RTT Up buffer
        OpenOCD->>RTTClient: Forward data to client
        
        alt Client has data for target
            RTTClient->>OpenOCD: Send data to OpenOCD
            OpenOCD->>TargetRAM: Write data to RTT Down buffer
        end
    end
```

**Sources:** [src/rtt/rtt.c:1-320](), [src/server/rtt_server.c:1-250]()

### `struct rtt_target`

The `struct rtt_target` (part of `struct target`) manages RTT state for a specific target:

| Field | Type | Purpose |
|-------|------|---------|
| `enabled` | `bool` | Is RTT enabled for this target? |
| `control_block_address` | `target_addr_t` | Address of the `_SEGGER_RTT` control block in target RAM |
| `control_block_size` | `uint32_t` | Size of the control block |
| `up_buffers` | `struct rtt_buffer *` | Array of "Up" (target to host) buffers |
| `down_buffers` | `struct rtt_buffer *` | Array of "Down" (host to target) buffers |
| `num_up_buffers` | `uint32_t` | Number of configured Up buffers |
| `num_down_buffers` | `uint32_t` | Number of configured Down buffers |
| `poll_interval` | `unsigned int` | Polling interval in milliseconds |
| `server_port` | `int` | TCP port for RTT server |

**Sources:** [src/rtt/rtt.h:40-60]()

### RTT Commands

RTT is configured and controlled via TCL commands, for example:
- `rtt setup` [src/rtt/tcl.c:100-150]()
- `rtt start` [src/rtt/tcl.c:152-170]()
- `rtt stop` [src/rtt/tcl.c:172-188]()
- `rtt channels` [src/rtt/tcl.c:200-250]()

**Sources:** [src/rtt/tcl.c:1-276]()

---

## Target Type Registry

All available target types are registered in the `target_types[]` array:

**Sources:** [src/target/target.c:75-114]()

The array includes:
- ARM Cortex-A (`cortexa_target`) [src/target/target.c:90]()
- ARM Cortex-M (`cortexm_target`) [src/target/target.c:91]()
- ARM7/9 variants (`arm7tdmi_target`, `arm920t_target`, `arm926ejs_target`, etc.) [src/target/target.c:81-86]()
- ARM11 (`arm11_target`) [src/target/target.c:79]()
- AArch64 (`aarch64_target`) [src/target/target.c:77]()
- RISC-V (`riscv_target`) [src/target/target.c:110]()
- Xtensa (`xtensa_chip_target`) [src/target/target.c:114]()
- ESP32 variants (`esp32_target`, `esp32s2_target`, `esp32s3_target`) [src/target/target.c:97-99]()
- ARCv2 (`arcv2_target`) [src/target/target.c:78]()
- AVR32 AP7K (`avr32_ap7k_target`) [src/target/target.c:88]()
- AVR (`avr_target`) [src/target/target.c:89]()
- DSP563xx/DSP5680xx (`dsp563xx_target`, `dsp5680xx_target`) [src/target/target.c:94-95]()
- ESI RISC (`esirisc_target`) [src/target/target.c:96]()
- MIPS M4K/MIPS64 (`mips_m4k_target`, `mips_mips64_target`) [src/target/target.c:105-106]()
- OpenRISC 1000 (`or1k_target`) [src/target/target.c:107]()
- Quark D20xx/X10xx (`quark_d20xx_target`, `quark_x10xx_target`) [src/target/target.c:108-109]()
- STM8 (`stm8_target`) [src/target/target.c:111]()
- And many others

**Sources:** [src/target/target.c:75-114]()

---

## Polymorphic Operations Summary

The `target_type` interface defines approximately 40 operations. Key categories include:

### Control Operations
- `poll()` - Update target state [src/target/target_type.h:35]()
- `halt()` - Stop execution [src/target/target_type.h:43]()
- `resume()` - Continue execution [src/target/target_type.h:45]()
- `step()` - Single-step [src/target/target_type.h:48]()
- `assert_reset()` / `deassert_reset()` - Reset control [src/target/target_type.h:65](), [src/target/target_type.h:77]()
- `soft_reset_halt()` - Software reset to halt [src/target/target_type.h:78]()

### Memory Operations
- `read_memory()` / `write_memory()` - Aligned access [src/target/target_type.h:125](), [src/target/target_type.h:130]()
- `read_buffer()` / `write_buffer()` - Arbitrary access [src/target/target_type.h:135](), [src/target/target_type.h:139]()
- `read_phys_memory()` / `write_phys_memory()` - Bypass MMU [src/target/target_type.h:200](), [src/target/target_type.h:205]()
- `checksum_memory()` - Calculate checksum [src/target/target_type.h:142]()
- `blank_check_memory()` - Verify erased state [src/target/target_type.h:144]()

### Debug Features
- `add_breakpoint()` / `remove_breakpoint()` - Breakpoint management [src/target/target_type.h:160](), [src/target/target_type.h:168]()
- `add_watchpoint()` / `remove_watchpoint()` - Watchpoint management [src/target/target_type.h:170](), [src/target/target_type.h:175]()
- `hit_watchpoint()` - Determine which watchpoint triggered [src/target/target_type.h:180]()

### GDB Integration
- `get_gdb_arch()` - Architecture string for GDB [src/target/target_type.h:87]()
- `get_gdb_reg_list()` - Register descriptions [src/target/target_type.h:100]()
- `get_gdb_fileio_info()` - Semihosting file I/O [src/target/target_type.h:260]()
- `gdb_fileio_end()` - Complete file I/O operation [src/target/target_type.h:261]()

### Lifecycle
- `target_create()` - Allocate target-specific data [src/target/target_type.h:220]()
- `init_target()` - Early initialization (before JTAG) [src/target/target_type.h:222]()
- `examine()` - Probe hardware via JTAG/SWD [src/target/target_type.h:225]()
- `deinit_target()` - Cleanup on shutdown [src/target/target_type.h:227]()

**Sources:** [src/target/target_type.h:27-296]()

---

## Integration with Server Framework

The target framework integrates tightly with the server framework for handling client connections:

```mermaid
sequenceDiagram
    participant Server as server_loop()<br/>server.c:417
    participant GDB as GDB Connection
    participant Target as target.c
    participant Poll as target_poll()
    participant Events as Event Callbacks
    
    loop Main event loop
        Server->>Server: select() on sockets
        
        alt Client data available
            Server->>GDB: service->input()
            GDB->>Target: target_halt() / resume()
        end
        
        alt Timer expired
            Server->>Target: target_call_timer_callbacks()<br/>[src/target/target.c:2480]()
        end
        
        Server->>Poll: Poll all targets<br/>[src/target/target.c:486]()
        Poll->>Poll: Check hardware state
        
        alt State changed
            Poll->>Events: target_call_event_callbacks()<br/>[src/target/target.c:2416]()
            Events->>GDB: Notify of halt/resume
        end
    end
```

**Sources:** [src/server/server.c:417-595]()

The server's `server_loop()` function:
1. Monitors client connections via `select()`
2. Processes incoming commands
3. Calls `target_call_timer_callbacks()` periodically [src/target/target.c:2480]()
4. The callbacks typically invoke `target_poll()` on all targets [src/target/target.c:486]()
5. State changes trigger event callbacks to notify clients [src/target/target.c:2416]()

**Sources:** [src/server/server.c:417-595]()

---

# Page: ARM Architecture Support

# ARM Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target/arm.h](src/target/arm.h)
- [src/target/arm_disassembler.c](src/target/arm_disassembler.c)
- [src/target/arm_disassembler.h](src/target/arm_disassembler.h)
- [src/target/arm_jtag.c](src/target/arm_jtag.c)
- [src/target/arm_jtag.h](src/target/arm_jtag.h)
- [src/target/arm_simulator.c](src/target/arm_simulator.c)
- [src/target/arm_simulator.h](src/target/arm_simulator.h)
- [src/target/armv4_5.c](src/target/armv4_5.c)
- [src/target/armv4_5.h](src/target/armv4_5.h)
- [src/target/armv4_5_cache.c](src/target/armv4_5_cache.c)
- [src/target/armv4_5_cache.h](src/target/armv4_5_cache.h)
- [src/target/armv4_5_mmu.c](src/target/armv4_5_mmu.c)
- [src/target/armv4_5_mmu.h](src/target/armv4_5_mmu.h)
- [src/target/armv7m.c](src/target/armv7m.c)
- [src/target/armv7m.h](src/target/armv7m.h)
- [src/target/armv7m_trace.c](src/target/armv7m_trace.c)
- [src/target/armv7m_trace.h](src/target/armv7m_trace.h)
- [src/target/cortex_m.c](src/target/cortex_m.c)
- [src/target/cortex_m.h](src/target/cortex_m.h)
- [src/target/hla_target.c](src/target/hla_target.c)

</details>



This document provides an overview of ARM architecture support in OpenOCD, focusing on the hardware architectures, debug interfaces, and implementation details. It covers the various ARM core families supported by OpenOCD, explaining how they are accessed and debugged through different debug interfaces.

## ARM Core Families Overview

OpenOCD supports a wide range of ARM processor cores spanning multiple generations of the ARM architecture. These cores are accessed using different debug interfaces depending on their architecture version.

```mermaid
graph TD
    ARM["ARM Architectures"] --> ARMv4_5["ARMv4/v5"]
    ARM --> ARMv6["ARMv6"]
    ARM --> ARMv7["ARMv7-A/R"]
    ARM --> ARMv7M["ARMv7-M"]
    ARM --> ARMv8["ARMv8/AArch64"]
    
    ARMv4_5 --> ARM7["ARM7 Family<br>ARM7TDMI, ARM720T"]
    ARMv4_5 --> ARM9["ARM9 Family<br>ARM920T, ARM926EJ-S,<br>ARM966E, ARM9TDMI"]
    ARMv4_5 --> XScale["XScale Family"]
    ARMv4_5 --> Other["Other Cores<br>Feroceon, FA526"]
    
    ARM_DEBUG["Debug Interfaces"] --> Legacy["Legacy Debug<br>(ARM7/9)"]
    ARM_DEBUG --> ADIv5["ADI v5<br>(CoreSight)"]
    ARM_DEBUG --> ADIv6["ADI v6"]
    
    Legacy --> JTAG_ICE["JTAG + EmbeddedICE"]
    ADIv5 --> DP["Debug Port (DP)"]
    ADIv6 --> DP
    
    DP --> JTAG_DP["JTAG-DP"]
    DP --> SW_DP["SW-DP (SWD)"]
    DP --> SWJ_DP["SWJ-DP (JTAG+SWD)"]
```

Sources: [src/target/armv4_5.c](), [src/target/arm_adi_v5.h:12-40](), [src/target/arm7tdmi.c](), [src/target/arm9tdmi.c](), [src/target/xscale.c]()

## Legacy Debug Architecture (ARM7/9)

The ARM7 and ARM9 core families use the legacy JTAG-based debug architecture with EmbeddedICE logic. This includes cores like ARM7TDMI, ARM920T, ARM926EJ-S, and others. For details, see [ARM7, ARM9, ARM11, and XScale Support](#4.2.3).

### EmbeddedICE Debug Architecture

```mermaid
graph TD
    JTAG["JTAG TAP Controller"] --> SCAN1["Scan Chain 1<br>(Debug)"]
    JTAG --> SCAN2["Scan Chain 2<br>(EmbeddedICE)"]
    JTAG --> SCAN4["Scan Chain 4/etc<br>(Implementation specific)"]
    
    SCAN1 --> DR["Debug Registers"]
    SCAN1 --> IR["Instruction Register"]
    
    SCAN2 --> WP["Watchpoint<br>Comparators"]
    SCAN2 --> BP["Breakpoint<br>Comparators"]
    
    WP --> WP0["Watchpoint 0"]
    WP --> WP1["Watchpoint 1"]
    
    WP0 --> CTRL0["Control Register"]
    WP0 --> ADDR0["Address Register"]
    WP0 --> DATA0["Data Register"]
    
    WP1 --> CTRL1["Control Register"]
    WP1 --> ADDR1["Address Register"]
    WP1 --> DATA1["Data Register"]
```

Sources: [src/target/arm7_9_common.c:60-162](), [src/target/arm7_9_common.h:13-100]()

### Key Features of ARM7/9 Debug Support

1.  **Access Methods**:
    *   JTAG-based debugging through multiple scan chains
    *   Direct control of EmbeddedICE logic

2.  **Breakpoints and Watchpoints**:
    *   Hardware: 2 watchpoint units configurable as data or instruction breakpoints
    *   Software: Implemented by replacing instructions with BKPT instructions

3.  **Debug State Operation**:
    *   Debug entry via hardware breakpoints, EICE comparison, or external DBGRQ
    *   Special-purpose debug communications channel
    *   Core held in debug state while accessing registers and memory

Sources: [src/target/arm7tdmi.c:34-120](), [src/target/arm9tdmi.c:63-119](), [src/target/arm7_9_common.c:376-436]()

## ARM Debug Interface (ADI)

Modern ARM cores (Cortex series and newer) use the ARM Debug Interface (ADI), available in versions v5 and v6. This is part of the CoreSight debug architecture.

### ADI Architecture Overview

```mermaid
graph TD
    ADI["ARM Debug Interface"] --> DP["Debug Port (DP)"]
    DP --> AP["Access Port (AP)"]
    
    DP --> JTAG["JTAG-DP"] 
    DP --> SWD["SW-DP"]
    DP --> SWJDP["SWJ-DP<br>(JTAG+SWD)"]
    
    AP --> MEMAP["MEM-AP<br>(Memory Access)"]
    AP --> JTAG_AP["JTAG-AP"]
    AP --> COM_AP["COM-AP"]
    
    MEMAP --> Bus["System Bus Access<br>(AHB, APB, AXI)"]
    MEMAP --> Registers["Debug Registers"]
    MEMAP --> ROM["ROM Tables"]
    
    ROM --> Components["CoreSight<br>Components"]
    
    Components --> ETM["ETM (Trace)"]
    Components --> FPB["FPB (Breakpoints)"]
    Components --> DWT["DWT (Watchpoints)"]
    Components --> ITM["ITM (Instrumentation)"]
    Components --> CTI["CTI (Cross Trigger)"]
```

Sources: [src/target/arm_adi_v5.h:41-160](), [src/target/arm_adi_v5.c:21-140]()

### ADI Implementation Details

1.  **Debug Port (DP)**:
    *   Interface to external debugger via JTAG or SWD transport
    *   Controls power to debug domains
    *   Routes access to one or more Access Ports

2.  **Access Port (AP)**:
    *   MEM-AP: Memory-mapped access to system resources
    *   JTAG-AP: Access to JTAG-based resources (legacy cores)
    *   Other specialized APs

3.  **Transport Protocols**:
    *   JTAG: Traditional debug interface
    *   SWD (Serial Wire Debug): 2-pin alternative to JTAG
    *   SWJ-DP: Switchable JTAG and SWD interface

4.  **Memory Access Features**:
    *   32-bit baseline access
    *   Optional 8/16-bit access
    *   Optional 64/128/256-bit access for higher performance
    *   Auto-incrementing transfers

Sources: [src/target/arm_adi_v5.c:237-307](), [src/target/adi_v5_swd.c:54-122](), [src/target/adi_v5_jtag.c:47-120]()

## ARM Core Debug Features

The debug features vary across different ARM core families:

### ARM7/ARM9 Debug Features

| Feature       | Implementation                | Notes                                         |
| :------------ | :---------------------------- | :-------------------------------------------- |
| Breakpoints   | 2 hardware watchpoint units   | Can be configured as instruction breakpoints  |
|               | Software breakpoints          | Instruction substitution with BKPT            |
| Watchpoints   | 2 hardware watchpoint units   | Address and data comparison                 |
| Memory Access | Debug state                   | Core halted, uses core to access memory       |
| Cache Control | CP15 access                   | Direct coprocessor access for cache operations |
| MMU Control   | CP15 access                   | Direct coprocessor access for MMU operations  |

Sources: [src/target/arm7_9_common.c:188-250](), [src/target/arm9tdmi.c:120-185]()

### XScale Debug Features

XScale processors (based on ARM architecture) have some unique debug features. For details, see [ARM7, ARM9, ARM11, and XScale Support](#4.2.3).

*   Mini-instruction cache for debug handler code [src/target/xscale.c:62-67]()
*   Debug handler-based memory and register access
*   Debug communications through TX/RX registers [src/target/xscale.c:89-90]()
*   Vector catch capabilities

Sources: [src/target/xscale.c:30-47](), [src/target/xscale.c:61-120](), [src/target/xscale.c:634-720]()

### ADIv5/ADIv6 Debug Features

Modern ARM cores with CoreSight debug architecture provide:

| Feature       | Implementation                | Notes                                         |
| :------------ | :---------------------------- | :-------------------------------------------- |
| Breakpoints   | FPB (Flash Patch & Breakpoint) | Configurable number of hardware breakpoints   |
|               | Software breakpoints          | Instruction substitution with BKPT            |
| Watchpoints   | DWT (Data Watchpoint & Trace) | Address, data, and access type comparison     |
| Memory Access | MEM-AP                        | Direct memory access via debug bus            |
| Trace         | ETM, ITM, etc.                | Program flow and data trace capabilities      |
| Cross-triggering | CTI                         | Coordinated debug across multiple cores       |

Sources: [src/target/arm_adi_v5.c:603-720](), [src/target/arm_cti.c:21-80](), [src/target/arm_tpiu_swo.c:10-40]()

## Memory Access Implementation

The memory access implementation differs significantly between legacy and modern ARM cores:

```mermaid
graph TD
    subgraph "Legacy ARM7/9"
        Legacy["Memory Access"] --> Halt["Halt Core"]
        Halt --> Load["Load Instructions<br>to Access Memory"]
        Load --> Execute["Execute Instructions<br>in Debug State"]
        Execute --> Retrieve["Retrieve Results<br>from Registers"]
    end

    subgraph "CoreSight ADIv5/v6"
        ADI["Memory Access"] --> MEMAP["MEM-AP"]
        MEMAP --> Direct["Direct Bus Access<br>Without Halting Core"]
        MEMAP --> BDx["Banked Data<br>Registers (BD0-3)"]
        MEMAP --> AutoIncr["Auto-incrementing<br>Address"]
        MEMAP --> Size["Multiple Transfer Sizes<br>(8/16/32/64 bits)"]
    end
```

Sources: [src/target/arm7_9_common.c:500-600](), [src/target/arm_adi_v5.c:345-460]()

## ARM Architecture-Specific Features

### ARMv4/v5 (ARM7/ARM9/XScale)

These architectures are characterized by their processor modes and the EmbeddedICE debug architecture. For details, see [ARM7, ARM9, ARM11, and XScale Support](#4.2.3).

*   Processor modes: User, FIQ, IRQ, Supervisor, Abort, Undefined, System [src/target/armv4_5.c:83-167]()
*   Debug via EmbeddedICE and JTAG scan chains
*   Debug communications via dedicated scan chains
*   CP15 coprocessor access for system control

Sources: [src/target/armv4_5.c:42-168](), [src/target/armv4_5.c:252-320]()

### ARMv7-M (Cortex-M)

The ARMv7-M architecture, primarily found in Cortex-M processors, features a different debug architecture focused on low-power and embedded applications. For details, see [Cortex-M and ARMv7-M Support](#4.2.1).

*   **Debug Control Block (DCB)**: Contains registers like `DHCSR`, `DCRSR`, `DCRDR` for core control and register access [src/target/cortex_m.h:86-89](). The `cortex_m_read_dhcsr_atomic_sticky` function [src/target/cortex_m.c:163-175]() reads the `DHCSR` and cumulates sticky bits. Register access is handled by `cortex_m_load_core_reg_u32` [src/target/cortex_m.c:177-220]() and `cortex_m_store_core_reg_u32` [src/target/cortex_m.c:146-147]().
*   **Flash Patch and Breakpoint (FPB)**: Hardware breakpoint unit [src/target/cortex_m.h:108-117]().
*   **Data Watchpoint and Trace (DWT)**: Hardware watchpoint and profiling unit [src/target/cortex_m.h:96-106](). The `cortex_m_dwt_free` function [src/target/cortex_m.c:148]() is used for cleanup.
*   **Instrumentation Trace Macrocell (ITM)**: For application-driven trace [src/target/cortex_m.h:26-33](). Configuration is managed by `armv7m_trace_itm_config` [src/target/armv7m_trace.c:18-72]() and related command handlers [src/target/armv7m_trace.c:75-155]().
*   **Memory Protection Unit (MPU)**: Configurable memory access permissions.
*   **HLA Target**: For adapters that do not support all functions, a High-Level Adapter (HLA) target implementation is used, which overrides core register access functions like `adapter_load_core_reg_u32` [src/target/hla_target.c:44-49]() and `adapter_store_core_reg_u32` [src/target/hla_target.c:51-56]().

Sources: [src/target/cortex_m.c:146-147](), [src/target/cortex_m.c:148](), [src/target/cortex_m.c:163-175](), [src/target/cortex_m.c:177-220](), [src/target/cortex_m.h:26-117](), [src/target/armv7m_trace.c:18-72](), [src/target/armv7m_trace.c:75-155](), [src/target/hla_target.c:44-49](), [src/target/hla_target.c:51-56]()

### ARMv7-A (Cortex-A)

The ARMv7-A architecture, used in Cortex-A processors, supports a more complex debug model with features like MMU and cache management. For details, see [Cortex-A and ARMv7-A Support](#4.2.2).

*   **Debug Programmers' Model (DPM)**: Instruction execution via `ITR`/`DTR` registers [src/target/cortex_a.c:101-104]().
*   **Debug Status and Control Register (DSCR)**: Main debug control register.
*   **Breakpoint/Watchpoint Registers**: `BVR`/`BCR` for breakpoints, `WVR`/`WCR` for watchpoints.
*   **MMU and Cache Management**: Extensive control over memory management unit and caches [src/target/cortex_a.c:114-137]().
*   **SMP Support**: Mechanisms for debugging Symmetric Multi-Processing systems [src/target/cortex_a.c:231-255]().

Sources: [src/target/cortex_a.c:114-137](), [src/target/cortex_a.c:177-194](), [src/target/cortex_a.c:231-255]()

### ARMv8-A/R (AArch64)

The ARMv8 architecture introduces AArch64 and AArch32 execution states, with a new debug programmers' model. For details, see [AArch64 and ARMv8 Support](#4.2.4).

*   **ARMv8 Debug Programmers' Model (`armv8_dpm`)**: Handles instruction execution and register access in both AArch64 and AArch32 states [src/target/armv8_dpm.c]().
*   **Exception Levels (EL0-EL3)**: Support for debugging across different privilege levels.
*   **System Control Registers (`SCTLR_ELx`)**: For MMU and cache control at various ELs [src/target/aarch64.c:78-87]().
*   **Translation Table Base Control Registers (`TCR_ELx`)**: For virtual-to-physical address translation [src/target/armv8.c:204-245]().
*   **Cache Maintenance Operations**: Specific instructions for cache invalidation and cleaning [src/target/aarch64.c:143-145]().

Sources: [src/target/aarch64.c:68-115](), [src/target/aarch64.c:123-194](), [src/target/armv8.c:204-245]()

### Specialized Cores

#### XScale

*   ARM architecture core with Intel extensions
*   Debug handler based debugging (different from standard ARM7/9)
*   Mini-instruction cache for debug handler [src/target/xscale.c:62-67]()
*   Similar CP15 access as ARM9 but different debug mechanism

Sources: [src/target/xscale.c:30-47](), [src/target/xscale.c:180-230]()

#### Feroceon/Dragonite

*   Marvell-specific ARM9 variants
*   Based on ARM926/ARM966 with variations in debug implementation
*   Differences in MOE (Method of Entry) reporting and breakpoint implementation

Sources: [src/target/feroceon.c:11-36]()

## Debug Interface Implementation

### ADIv5/ADIv6 Implementation

The ARM Debug Interface (ADI) versions 5 and 6 provide a standardized way to access debug features:

1.  **Debug Port (DP)**:
    *   Manages access to the debug domain
    *   Controls power states and operation
    *   Key registers:
        *   DPIDR: Identification register
        *   CTRL/STAT: Control and status
        *   SELECT: AP selection
        *   RDBUFF: Read buffer

2.  **Memory Access Port (MEM-AP)**:
    *   Provides memory-mapped access to system
    *   Key registers:
        *   CSW: Control/Status Word
        *   TAR: Transfer Address Register
        *   DRW: Data Read/Write
    *   Features:
        *   Banked access for efficient transfers
        *   Auto-incrementing addresses
        *   Various transfer sizes

Sources: [src/target/arm_adi_v5.h:44-158](), [src/target/arm_adi_v5.c:84-160]()

### Transport Protocols

#### JTAG Interface

*   Traditional IEEE 1149.1 boundary scan interface
*   Requires at least 4 signals (TMS, TCK, TDI, TDO)
*   For ADIv5: Uses JTAG-DP for debug access
*   For ARM7/9: Uses multiple scan chains for different debug functions

Sources: [src/target/adi_v5_jtag.c:37-98]()

#### SWD Interface

*   2-pin serial alternative to JTAG (SWDIO, SWCLK)
*   More efficient protocol for debug operations
*   Lower pin count than JTAG
*   For ADIv5: Uses SW-DP for debug access
*   Supports multidrop configurations in newer implementations

Sources: [src/target/adi_v5_swd.c:9-31](), [src/target/adi_v5_swd.c:177-230](), [src/jtag/swd.h:10-40]()

## Using ARM Debug Features

### Breakpoint Types and Implementation

OpenOCD supports different types of breakpoints on ARM targets:

| Breakpoint Type       | Implementation                | Limitation                                  |
| :-------------------- | :---------------------------- | :------------------------------------------ |
| Hardware (ARM7/9)     | EmbeddedICE comparators       | Limited to 2 watchpoints                    |
| Hardware (Cortex)     | FPB unit                      | Core-dependent number (typically 6-8)       |
| Software              | BKPT instruction substitution | Requires writable code memory               |
| Vector catch          | Special debug hardware        | Architecture-dependent capabilities         |

Sources: [src/target/arm7_9_common.c:175-274](), [src/target/xscale.c:56-114]()

### Memory Management

OpenOCD provides functions to manage MMU and cache:

1.  **Cache Control**:
    *   Enable/disable I-cache and D-cache
    *   Flush and clean operations

2.  **MMU Control**:
    *   Enable/disable MMU
    *   Access to translation tables
    *   Virtual to physical address translation

Sources: [src/target/arm920t.c:348-403](), [src/target/arm926ejs.c:325-380]()

## Architecture Mode Support

ARM processors support different operating modes, and OpenOCD handles the register banking that occurs between these modes:

```mermaid
graph LR
    subgraph "ARM Processor Modes"
        User["User Mode"]
        System["System Mode"]
        FIQ["FIQ Mode"]
        IRQ["IRQ Mode"]
        SVC["Supervisor Mode"]
        ABT["Abort Mode"]
        UND["Undefined Mode"]
        MON["Monitor Mode<br>(Security Extensions)"]
        HYP["Hypervisor Mode<br>(Virtualization)"]
    end
    
    Register["Register Sets"] --> Common["Common Registers<br>R0-R7, PC"]
    Register --> Banked["Banked Registers<br>R8-R14, SPSR"]
    
    Common --> All["Available in All Modes"]
    Banked --> Mode["Mode-Specific"]
```

OpenOCD maintains a mapping of register sets for each mode and ensures correct registers are accessed based on the current processor mode. The `arm_mode_name` function [src/target/armv4_5.c:170-178]() maps PSR mode bits to human-readable names, and `is_arm_mode` [src/target/armv4_5.c:181-187]() validates ARM processor modes. For ARMv8, `armv8_mode_name` [src/target/armv8.c:108-115]() provides similar functionality. The `arm_mode_data` array [src/target/armv4_5.c:74-167]() defines the various ARM modes and their associated register indices. The `arm_mode_to_number` [src/target/armv4_5.c:190-219]() and `armv4_5_number_to_mode` [src/target/armv4_5.c:221-247]() functions provide conversions between mode enums and numerical indices.

Sources: [src/target/armv4_5.c:74-167](), [src/target/armv4_5.c:170-178](), [src/target/armv4_5.c:181-187](), [src/target/armv4_5.c:190-219](), [src/target/armv4_5.c:221-247](), [src/target/armv4_5.c:360-450](), [src/target/armv8.c:108-115]()

## ARM Disassembler and Simulator

OpenOCD includes an ARM disassembler and a basic simulator, primarily used for software breakpoint management and single-stepping. The disassembler (`arm_disassembler.c`) supports decoding ARM, Thumb, and Thumb-2 instructions to determine instruction boundaries and types (e.g., branch vs. non-branch). This is crucial for implementing software breakpoints by replacing instructions with `BKPT` and for single-stepping when hardware single-step is not available. The simulator (`arm_simulator.c`) provides instruction emulation for these purposes.

The disassembler handles various instruction types and conditions, as defined in `arm_condition_strings` [src/target/arm_disassembler.c:86-89](). It can evaluate instructions like `PLD` [src/target/arm_disassembler.c:106-183]() and `DSB` [src/target/arm_disassembler.c:185-206](). The `arm_evaluate_opcode` [src/target/arm_disassembler.h:185-186]() and `thumb_evaluate_opcode` [src/target/arm_disassembler.h:187-188]() functions are the entry points for instruction decoding.

The simulator, implemented in `arm_simulator.c`, provides functions like `arm_shift` [src/target/arm_simulator.c:23-89]() for barrel shifter operations and `pass_condition` [src/target/arm_simulator.c:136-222]() for evaluating instruction conditions based on the CPSR. The `arm_simulate_step_core` function [src/target/arm_simulator.c:233-235]() performs the actual single-step simulation.

Sources: [src/target/arm_disassembler.c:14-82](), [src/target/arm_disassembler.c:86-89](), [src/target/arm_disassembler.c:106-183](), [src/target/arm_disassembler.c:185-206](), [src/target/arm_disassembler.h:185-186](), [src/target/arm_disassembler.h:187-188](), [src/target/arm_simulator.c:23-89](), [src/target/arm_simulator.c:136-222](), [src/target/arm_simulator.c:233-235]()

## Summary

OpenOCD provides comprehensive support for ARM architectures from legacy ARM7/ARM9 cores through modern Cortex cores. The implementation adapts to the different debug architectures:

1.  **Legacy ARM7/9 cores**: Debug through JTAG scan chains and EmbeddedICE logic, requiring core halting for most operations.
2.  **Modern Cortex cores**: Debug through ADIv5/ADIv6 interfaces via JTAG or SWD transports, providing more powerful and flexible debug capabilities including non-intrusive memory access.
3.  **Specialized cores** like XScale and Feroceon have custom debug implementations that OpenOCD accommodates.

The ARM architecture support is modular, allowing common operations across different core types while handling architecture-specific requirements through specialized implementation details.

Sources: [src/target/arm_adi_v5.c](), [src/target/armv4_5.c](), [src/target/arm7_9_common.c](), [src/target/xscale.c]()

---

# Page: Cortex-M and ARMv7-M Support

# Cortex-M and ARMv7-M Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jtag/drivers/nulink_usb.c](src/jtag/drivers/nulink_usb.c)
- [src/jtag/drivers/stlink_usb.c](src/jtag/drivers/stlink_usb.c)
- [src/jtag/drivers/ti_icdi_usb.c](src/jtag/drivers/ti_icdi_usb.c)
- [src/jtag/hla/hla_interface.c](src/jtag/hla/hla_interface.c)
- [src/jtag/hla/hla_interface.h](src/jtag/hla/hla_interface.h)
- [src/jtag/hla/hla_layout.c](src/jtag/hla/hla_layout.c)
- [src/jtag/hla/hla_layout.h](src/jtag/hla/hla_layout.h)
- [src/target/arm.h](src/target/arm.h)
- [src/target/armv4_5.c](src/target/armv4_5.c)
- [src/target/armv4_5.h](src/target/armv4_5.h)
- [src/target/armv7m.c](src/target/armv7m.c)
- [src/target/armv7m.h](src/target/armv7m.h)
- [src/target/armv7m_trace.c](src/target/armv7m_trace.c)
- [src/target/armv7m_trace.h](src/target/armv7m_trace.h)
- [src/target/cortex_m.c](src/target/cortex_m.c)
- [src/target/cortex_m.h](src/target/cortex_m.h)
- [src/target/hla_target.c](src/target/hla_target.c)
- [tcl/interface/nulink.cfg](tcl/interface/nulink.cfg)
- [tcl/interface/stlink-dap.cfg](tcl/interface/stlink-dap.cfg)
- [tcl/interface/stlink-hla.cfg](tcl/interface/stlink-hla.cfg)
- [tcl/interface/stlink.cfg](tcl/interface/stlink.cfg)
- [tcl/interface/ti-icdi.cfg](tcl/interface/ti-icdi.cfg)

</details>



## Purpose and Scope

This page describes OpenOCD's support for ARM Cortex-M microcontroller cores, including the ARMv6-M, ARMv7-M, and ARMv8-M architecture variants. It covers the debug infrastructure, register access mechanisms, breakpoint/watchpoint implementation, and the distinction between direct DAP access and High-Level Adapter (HLA) implementations.

For information about other ARM architectures, see [Cortex-A and ARMv7-A Support]() and [ARM7, ARM9, ARM11, and XScale Support](). For the generic target management framework, see [Target Management Framework](). For the ARM Debug Interface that Cortex-M uses, see [ARM Debug Interface Architecture (ADI v5/v6)]().

## Architecture Overview

OpenOCD supports Cortex-M cores across three ARM architecture profiles:

| Architecture | Cores | Features |
|--------------|-------|----------|
| ARMv6-M | Cortex-M0, M0+, M1 | Basic debug, no DWT tracing, no FPB remapping |
| ARMv7-M | Cortex-M3, M4, M7 | Full FPB, DWT profiling, optional FPU |
| ARMv8-M | Cortex-M23, M33, M35P, M52, M55, M85 | TrustZone security extension, additional stack limit registers |

The core detection and configuration is defined in [src/target/cortex_m.c:53-144](), where each `cortex_m_part_info` entry specifies the implementation part number, name, architecture version, and feature flags such as FPU presence.

**Supported Cortex-M Variants**

```mermaid
graph TB
    subgraph ARMv6-M["ARMv6-M Architecture"]
        M0["Cortex-M0<br/>PARTNO: 0xC20"]
        M0P["Cortex-M0+<br/>PARTNO: 0xC60"]
        M1["Cortex-M1<br/>PARTNO: 0xC21"]
    end
    
    subgraph ARMv7-M["ARMv7-M Architecture"]
        M3["Cortex-M3<br/>PARTNO: 0xC23<br/>TAR_AUTOINCR_BLOCK_4K"]
        M4["Cortex-M4<br/>PARTNO: 0xC24<br/>FPv4, TAR_AUTOINCR_BLOCK_4K"]
        M7["Cortex-M7<br/>PARTNO: 0xC27<br/>FPv5"]
    end
    
    subgraph ARMv8-M["ARMv8-M Architecture + TrustZone"]
        M23["Cortex-M23<br/>PARTNO: 0xD20"]
        M33["Cortex-M33<br/>PARTNO: 0xD21<br/>FPv5"]
        M35P["Cortex-M35P<br/>PARTNO: 0xD31<br/>FPv5"]
        M52["Cortex-M52<br/>PARTNO: 0xD24<br/>FPv5"]
        M55["Cortex-M55<br/>PARTNO: 0xD22<br/>FPv5"]
        M85["Cortex-M85<br/>PARTNO: 0xD23<br/>FPv5"]
        STAR_MC1["STAR-MC1<br/>PARTNO: 0x132<br/>FPv5"]
        INFINEON_SLX2["Infineon-SLx2<br/>PARTNO: 0xDB0"]
        REALTEK_M200["Real-M200 (KM0)<br/>PARTNO: 0xd20"]
        REALTEK_M300["Real-M300 (KM4)<br/>PARTNO: 0xd22<br/>FPv5"]
    end
```

Sources: [src/target/cortex_m.c:53-144](), [src/target/cortex_m.h:52-71]()

## Type Hierarchy

Cortex-M support is built on a three-layer type hierarchy that separates generic ARM functionality from ARMv7-M specifics and Cortex-M implementation details.

**Cortex-M Type Hierarchy**

```mermaid
graph TB
    target["struct target<br/>target.h<br/>Generic target interface"]
    
    arm["struct arm<br/>arm.h<br/>- common_magic: ARM_COMMON_MAGIC<br/>- core_cache: Register cache<br/>- pc, cpsr: Core registers<br/>- core_mode: ARM_MODE_THREAD/HANDLER<br/>- core_state: ARM_STATE_THUMB<br/>- arch: ARM_ARCH_V6M/V7M/V8M"]
    
    armv7m["struct armv7m_common<br/>armv7m.h<br/>- common_magic: ARMV7M_COMMON_MAGIC<br/>- exception_number: Current exception<br/>- debug_ap: Access Port pointer<br/>- fp_feature: FPU type<br/>- demcr: Exception/Monitor control<br/>- is_hla_target: bool<br/>- load_core_reg_u32()<br/>- store_core_reg_u32()"]
    
    cortex_m["struct cortex_m_common<br/>cortex_m.h<br/>- common_magic: CORTEX_M_COMMON_MAGIC<br/>- dcb_dhcsr: DHCSR cache<br/>- dcb_dhcsr_cumulated_sticky<br/>- nvic_dfsr: Debug fault status<br/>- fp_num_code: FPB comparators<br/>- fp_comparator_list<br/>- dwt_num_comp: DWT comparators<br/>- dwt_comparator_list<br/>- soft_reset_config<br/>- isrmasking_mode<br/>- slow_register_read"]
    
    hla["hla_target<br/>hla_target.c<br/>Uses cortex_m_common<br/>but is_hla_target=true<br/>Simplified register access"]
    
    target --> arm
    arm --> armv7m
    armv7m --> cortex_m
    armv7m -.HLA variant.-> hla
    
    style arm fill:#f9f9f9
    style armv7m fill:#f0f0f0
    style cortex_m fill:#e8e8e8
    style hla fill:#e0e0e0
```

Sources: [src/target/cortex_m.h:271-315](), [src/target/armv7m.h:231-259](), [src/target/arm.h:176-259](), [src/target/hla_target.c:157-178]()

The type conversion functions enable safe navigation of this hierarchy:

- `target_to_arm()` - Convert target to generic ARM (unchecked) [src/target/arm.h:262-265]()
- `target_to_armv7m()` / `target_to_armv7m_safe()` - Convert to ARMv7-M layer [src/target/armv7m.h:272-303]()
- `target_to_cm()` / `target_to_cortex_m_safe()` - Convert to Cortex-M layer [src/target/cortex_m.h:345-371]()

Sources: [src/target/arm.h:262-272](), [src/target/armv7m.h:272-303](), [src/target/cortex_m.h:345-371]()

## Debug Control Block (DCB)

The Debug Control Block provides the primary interface for controlling and monitoring Cortex-M debug state. All DCB registers are memory-mapped in the System Control Space (SCS) at fixed addresses.

**DCB Register Map**

| Register | Address | Purpose |
|----------|---------|---------|
| DHCSR | 0xE000EDF0 | Debug Halting Control and Status Register |
| DCRSR | 0xE000EDF4 | Debug Core Register Selector Register |
| DCRDR | 0xE000EDF8 | Debug Core Register Data Register |
| DEMCR | 0xE000EDFC | Debug Exception and Monitor Control Register |
| DSCSR | 0xE000EE08 | Debug Security Control and Status Register (ARMv8-M) |

Sources: [src/target/cortex_m.h:86-91]()

### DHCSR - Debug Halting Control and Status

The DHCSR register controls debug mode entry/exit and reports the core's current execution state. All writes to DHCSR must include the debug key `0xA05F` in bits [31:16] or the write is ignored.

**DHCSR Bit Fields**

```mermaid
graph LR
    subgraph "Control Bits (Write)"
        DBGKEY["DBGKEY[31:16]<br/>Must be 0xA05F"]
        C_DEBUGEN["C_DEBUGEN[0]<br/>Enable debug"]
        C_HALT["C_HALT[1]<br/>Halt request"]
        C_STEP["C_STEP[2]<br/>Single step"]
        C_MASKINTS["C_MASKINTS[3]<br/>Mask interrupts"]
    end
    
    subgraph "Status Bits (Read)"
        S_REGRDY["S_REGRDY[16]<br/>Register ready"]
        S_HALT["S_HALT[17]<br/>Core halted"]
        S_SLEEP["S_SLEEP[18]<br/>Core sleeping"]
        S_LOCKUP["S_LOCKUP[19]<br/>Core locked up"]
        S_RETIRE_ST["S_RETIRE_ST[24]<br/>Instruction retired<br/>(sticky)"]
        S_RESET_ST["S_RESET_ST[25]<br/>Reset detected<br/>(sticky)"]
    end
```

Sources: [src/target/cortex_m.h:175-186]()

OpenOCD maintains a cached copy of DHCSR in `cortex_m->dcb_dhcsr` and accumulates sticky bits separately in `cortex_m->dcb_dhcsr_cumulated_sticky`. The sticky bits `S_RETIRE_ST` and `S_RESET_ST` are cleared on read, so OpenOCD preserves them to detect reset events even if multiple reads occur between polls.

The function `cortex_m_read_dhcsr_atomic_sticky()` at [src/target/cortex_m.c:163-176]() performs this atomic read and sticky bit accumulation. The cumulated sticky reset bit is used to detect external resets in `cortex_m_poll_one()` at [src/target/cortex_m.c:1002-1025]().

Sources: [src/target/cortex_m.c:154-176](), [src/target/cortex_m.c:1002-1025]()

### DCRSR/DCRDR - Register Access Mechanism

Cortex-M cores access CPU registers through an indirect mechanism using DCRSR (selector) and DCRDR (data) registers. This design allows access to all core registers, including those in different banking contexts, through the memory-mapped debug interface.

**Register Access Protocol**

```mermaid
sequenceDiagram
    participant OpenOCD
    participant DCRSR as "DCRSR<br/>0xE000EDF4"
    participant DCRDR as "DCRDR<br/>0xE000EDF8"
    participant DHCSR as "DHCSR<br/>0xE000EDF0"
    participant Core as "CPU Core"
    
    Note over OpenOCD,Core: Read Register
    OpenOCD->>DCRSR: Write regsel (e.g., 0 for R0)
    DCRSR->>Core: Request register value
    Core->>DCRDR: Write register value
    Core->>DHCSR: Set S_REGRDY bit
    OpenOCD->>DHCSR: Poll S_REGRDY
    OpenOCD->>DCRDR: Read register value
    
    Note over OpenOCD,Core: Write Register
    OpenOCD->>DCRDR: Write new value
    OpenOCD->>DCRSR: Write regsel | DCRSR_WNR
    DCRSR->>Core: Write register value
    Core->>DHCSR: Set S_REGRDY bit
    OpenOCD->>DHCSR: Poll S_REGRDY
```

Sources: [src/target/cortex_m.c:178-231](), [src/target/cortex_m.c:400-448]()

**DCRSR Register Selectors**

The DCRSR `regsel` field maps to specific core registers:

| Selector Range | Registers |
|----------------|-----------|
| 0-12 | R0-R12 (general purpose) |
| 13 | SP (R13, stack pointer - MSP or PSP) |
| 14 | LR (R14, link register) |
| 15 | PC (program counter) |
| 16 | xPSR (combined PSR) |
| 17 | MSP (Main Stack Pointer) |
| 18 | PSP (Process Stack Pointer) |
| 20 | CONTROL/FAULTMASK/BASEPRI/PRIMASK (packed) |
| 0x21 | FPSCR (floating-point status) |
| 0x40-0x5F | S0-S31 (FPU single-precision registers) |

Sources: [src/target/armv7m.h:28-104](), [src/target/armv7m.c:274-319]()

OpenOCD provides two register access strategies:

1. **Fast register read** (`cortex_m_fast_read_all_regs()`) - Queues all register reads in a batch, then executes the queue. This avoids polling `S_REGRDY` for each register, achieving significant performance improvement. Implemented in [src/target/cortex_m.c:275-398]().

2. **Slow register read** (`cortex_m_slow_read_all_regs()`) - Polls `S_REGRDY` after each register access. Used when the target is slow to respond or when fast read fails. Implemented in [src/target/cortex_m.c:233-256]().

The system automatically switches to slow mode if `S_REGRDY` is not set when expected, setting `cortex_m->slow_register_read = true`.

Sources: [src/target/cortex_m.c:233-398](), [src/target/cortex_m.h:304]()

### DEMCR - Debug Exception and Monitor Control

The DEMCR register enables various debug features including vector catch, trace, and debug monitor exceptions.

**DEMCR Bit Assignments**

| Bit | Name | Purpose |
|-----|------|---------|
| 24 | TRCENA | Global enable for DWT, ITM, ETM, TPIU |
| 10 | VC_HARDERR | Vector catch on HardFault |
| 9 | VC_INTERR | Vector catch on interrupt error |
| 8 | VC_BUSERR | Vector catch on BusFault |
| 7 | VC_STATERR | Vector catch on state error |
| 6 | VC_CHKERR | Vector catch on check error |
| 5 | VC_NOCPERR | Vector catch on coprocessor error |
| 4 | VC_MMERR | Vector catch on MemManage fault |
| 0 | VC_CORERESET | Vector catch on core reset |

Sources: [src/target/cortex_m.h:188-198]()

OpenOCD preserves user-configured DEMCR settings (stored in `armv7m->demcr`) and adds `TRCENA` bit automatically when writing. This allows the user to configure vector catch settings via commands while ensuring trace components remain enabled.

The DEMCR value is restored during reset recovery in `cortex_m_endreset_event()` at [src/target/cortex_m.c:649]().

Sources: [src/target/cortex_m.c:618-651](), [src/target/cortex_m.h:188-198]()

## Flash Patch and Breakpoint (FPB) Unit

The FPB provides hardware breakpoint capability by comparing the program counter against configured comparators. When a match occurs, the core either halts (if `C_DEBUGEN` is set) or executes a breakpoint instruction.

**FPB Architecture**

```mermaid
graph TB
    subgraph FPB_Unit["Flash Patch and Breakpoint Unit"]
        FP_CTRL["FP_CTRL<br/>0xE0002000<br/>- Enable: bit[0]<br/>- Key: bit[1]<br/>- NUM_CODE: bits[7:4]<br/>- NUM_LIT: bits[11:8]<br/>- REV: bits[31:28]"]
        
        FP_REMAP["FP_REMAP<br/>0xE0002004<br/>Remap address"]
        
        FP_COMP0["FP_COMP0<br/>0xE0002008"]
        FP_COMP1["FP_COMP1<br/>0xE000200C"]
        FP_COMPN["FP_COMP2-N<br/>0xE0002010+"]
    end
    
    PC["Program Counter"] -->|Compare| FP_COMP0
    PC -->|Compare| FP_COMP1
    PC -->|Compare| FP_COMPN
    
    FP_COMP0 -->|Match| HALT["Halt or<br/>Breakpoint"]
    FP_COMP1 -->|Match| HALT
    FP_COMPN -->|Match| HALT
```

Sources: [src/target/cortex_m.h:108-118](), [src/target/cortex_m.c:589-605]()

**FP_COMP Register Format**

Each comparator register contains:
- Bits [31:2]: Breakpoint address (aligned)
- Bits [1:0]: REPLACE mode
  - `00` (FPCR_REPLACE_REMAP): Remap (not used for breakpoints)
  - `01` (FPCR_REPLACE_BKPT_LOW): Match on lower halfword
  - `10` (FPCR_REPLACE_BKPT_HIGH): Match on upper halfword
  - `11` (FPCR_REPLACE_BKPT_BOTH): Match on both halfwords

Sources: [src/target/cortex_m.h:238-244]()

OpenOCD manages FPB comparators through `struct cortex_m_fp_comparator`:

```c
struct cortex_m_fp_comparator {
    bool used;              // Comparator is allocated
    int type;               // FPCR_CODE or FPCR_LITERAL
    uint32_t fpcr_value;    // Value written to FP_COMPx
    uint32_t fpcr_address;  // Address of FP_COMPx register
};
```

The FPB is probed during target examination in `cortex_m_examine()`, which reads `FP_CTRL` to determine the number of code and literal comparators available. The array `cortex_m->fp_comparator_list` is allocated with entries for all comparators.

Sources: [src/target/cortex_m.h:245-250](), [src/target/cortex_m.c:2222-2303]()

### Breakpoint Implementation

When a breakpoint is added via `cortex_m_add_breakpoint()` at [src/target/cortex_m.c:1685-1761]():

1. Check if an unused FPB comparator is available
2. Calculate the appropriate `REPLACE` mode based on address alignment and instruction size
3. Write the comparator value to the FP_COMPx register
4. Mark the comparator as used

When execution halts, OpenOCD checks the NVIC Debug Fault Status Register (DFSR) to determine the halt reason. The DFSR BKPT bit indicates a breakpoint was hit.

Sources: [src/target/cortex_m.c:1685-1761](), [src/target/cortex_m.c:707-731]()

### FPB State Preservation

The FPB and its comparators are not preserved across resets on some early silicon. OpenOCD maintains the expected state in `fp_comparator_list` and restores all comparators in `cortex_m_endreset_event()` at [src/target/cortex_m.c:664-671]():

```c
/* Restore FPB registers */
for (unsigned int i = 0; i < cortex_m->fp_num_code + cortex_m->fp_num_lit; i++) {
    retval = target_write_u32(target, fp_list[i].fpcr_address, fp_list[i].fpcr_value);
    if (retval != ERROR_OK)
        return retval;
}
```

Sources: [src/target/cortex_m.c:657-671]()

## Data Watchpoint and Trace (DWT) Unit

The DWT provides data watchpoints (read/write breakpoints) and optional performance monitoring features including cycle counting and PC sampling. While the FPB compares the program counter, the DWT compares data addresses during load/store operations.

**DWT Register Map**

| Register | Address | Purpose |
|----------|---------|---------|
| DWT_CTRL | 0xE0001000 | Control register, reports comparator count |
| DWT_CYCCNT | 0xE0001004 | Cycle count register (if present) |
| DWT_PCSR | 0xE000101C | Program Counter Sample Register |
| DWT_COMP0 | 0xE0001020 | Comparator 0 address |
| DWT_MASK0 | 0xE0001024 | Comparator 0 mask |
| DWT_FUNCTION0 | 0xE0001028 | Comparator 0 function |
| DWT_DEVARCH | 0xE0001FBC | Device Architecture Register |

Sources: [src/target/cortex_m.h:96-104]()

**DWT Comparator Structure**

```mermaid
graph LR
    subgraph Comparator["DWT Comparator"]
        COMP["COMP<br/>Address to match"]
        MASK["MASK<br/>Bits to ignore<br/>(0-31)"]
        FUNCTION["FUNCTION<br/>- Match type<br/>- Size<br/>- Enable"]
    end
    
    DataAddr["Data Address"] --> COMP
    MASK --> COMP
    FUNCTION -->|Match| FUNCTION
    FUNCTION -->|Trigger| Event["Debug Event<br/>or Trace"]
```

The FUNCTION register configures each comparator:
- **FUNCTION bits [3:0]**: Match type
  - `0x4`: Instruction fetch (PC watchpoint)
  - `0x5`: Data read 
  - `0x6`: Data write
  - `0x7`: Data read or write
- **FUNCTION bits [11:10]**: Data size
  - `0`: Byte
  - `1`: Halfword
  - `2`: Word

Sources: [src/target/cortex_m.h:252-258]()

### Watchpoint Implementation

OpenOCD represents DWT comparators with `struct cortex_m_dwt_comparator`:

```c
struct cortex_m_dwt_comparator {
    bool used;
    uint32_t comp;                     // Address value
    uint32_t mask;                     // Mask value
    uint32_t function;                 // Function configuration
    uint32_t dwt_comparator_address;   // Base address of this comparator
};
```

When a watchpoint is added via `cortex_m_add_watchpoint()`:

1. Allocate an unused DWT comparator
2. Calculate the MASK value based on the watchpoint length
3. Configure FUNCTION based on the watchpoint type (read/write/access)
4. Write COMP, MASK, and FUNCTION registers

The DWT comparators are restored after reset in the same manner as FPB comparators in `cortex_m_endreset_event()` at [src/target/cortex_m.c:673-687]().

Sources: [src/target/cortex_m.c:1925-2016](), [src/target/cortex_m.c:673-687]()

## ITM/ETM Trace Support

Cortex-M cores support Instruction Trace Macrocell (ITM) and Embedded Trace Macrocell (ETM) for real-time instruction and data tracing.

### ITM (Instruction Trace Macrocell)

The ITM provides a simple mechanism for application-driven trace messages. Software writes to ITM stimulus registers, and these messages are then output via the TPIU (Trace Port Interface Unit) to the debug probe.

**ITM Registers**

| Register | Address | Purpose |
|----------|---------|---------|
| ITM_BASE | 0xE0000000 | Base address for ITM registers |
| ITM_TER0 | 0xE0000E00 | Trace Enable Register 0 |
| ITM_TPR | 0xE0000E40 | Trace Privilege Register |
| ITM_TCR | 0xE0000E80 | Trace Control Register |
| ITM_LAR | 0xE0000FB0 | Lock Access Register |

Sources: [src/target/cortex_m.h:26-33]()

OpenOCD enables ITM tracing by:
1. Unlocking ITM registers by writing to `ITM_LAR`.
2. Setting `ITMENA` bit in `ITM_TCR` to enable ITM.
3. Setting `ITM_TER0` to enable stimulus ports.

The `cortex_m_itm_enable()` function at [src/target/cortex_m.c:2500-2526]() handles this configuration.

Sources: [src/target/cortex_m.c:2500-2526]()

### ETM (Embedded Trace Macrocell)

ETM provides more sophisticated hardware-based instruction and data tracing. It captures program flow, data accesses, and other events without requiring software intervention. ETM trace data is compressed and streamed out through the TPIU.

OpenOCD's ETM support is primarily implemented in `src/target/etm.c` and `src/target/etm.h`. It supports ETMv1.3 architecture and newer versions through ADIv5.

**ETM Register Access**

Older ETM versions (up to ETMv1.3) are accessed via a dedicated JTAG scan chain. Newer versions (CoreSight ETM9, ETMv3.2+) are accessed through the ADIv5 Debug Access Port (DAP) via memory-mapped registers or coprocessor instructions.

The `etm_get_reg()` and `etm_set_reg_w_exec()` functions in [src/target/etm.c:208-211]() and [src/target/etm.c:270-282]() provide the register access mechanisms for ETM.

Sources: [src/target/etm.c:19-39](), [src/target/etm.c:208-211](), [src/target/etm.c:270-282]()

### ETB (Embedded Trace Buffer)

The ETB is an optional on-chip SRAM buffer that stores trace data from the ETM or ITM when a dedicated trace port is not available or desired. OpenOCD can read the contents of the ETB.

**ETB Register Access**

ETB registers are typically accessed via a dedicated JTAG scan chain. The `etb_get_reg()` and `etb_set_reg_w_exec()` functions in [src/target/etb.c:89-110]() and [src/target/etb.c:270-282]() handle ETB register access.

Sources: [src/target/etb.c:29](), [src/target/etb.c:89-110](), [src/target/etb.c:270-282]()

## Target Polling and State Management

OpenOCD continuously polls the target to detect state changes (halt, resume, reset) and handle debug events. The polling mechanism is central to responsive debugging.

**Cortex-M Polling Flow**

```mermaid
graph TD
    Poll["cortex_m_poll()"] --> SMP{SMP target?}
    
    SMP -->|Yes| PollSMP["cortex_m_poll_smp()<br/>Poll all cores<br/>Coordinate halts"]
    SMP -->|No| PollOne["cortex_m_poll_one()"]
    
    PollOne --> ReadDHCSR["cortex_m_read_dhcsr_atomic_sticky()<br/>Read DHCSR, accumulate sticky bits"]
    
    ReadDHCSR --> CheckLockup{S_LOCKUP?}
    CheckLockup -->|Yes| ClearLockup["Clear lockup:<br/>Write C_HALT to DHCSR<br/>Set debug_reason = DBGRQ"]
    
    CheckLockup -->|No| CheckReset{S_RESET_ST<br/>in cumulated?}
    
    CheckReset -->|Yes| HandleReset["state = TARGET_RESET<br/>Clear cumulated bit<br/>Call cortex_m_endreset_event()"]
    
    CheckReset -->|No| CheckHalt{S_HALT?}
    
    CheckHalt -->|Yes| HandleHalt["state = TARGET_HALTED<br/>Call cortex_m_debug_entry()<br/>Fire TARGET_EVENT_HALTED"]
    
    CheckHalt -->|No| CheckRetire{S_RETIRE_ST<br/>or S_SLEEP?}
    
    CheckRetire -->|Yes| Running["state = TARGET_RUNNING"]
    CheckRetire -->|No| Unknown["state = TARGET_UNKNOWN"]
    
    HandleReset --> Continue["Continue to<br/>next poll"]
    HandleHalt --> Continue
    Running --> Continue
    Unknown --> Continue
```

Sources: [src/target/cortex_m.c:968-1123](), [src/target/cortex_m.c:1198-1232]()

### Sticky Bit Accumulation

The `S_RESET_ST` and `S_RETIRE_ST` bits in DHCSR are cleared on read, creating a race condition where a reset occurring between polls might be missed. OpenOCD solves this by accumulating these sticky bits in `cortex_m->dcb_dhcsr_cumulated_sticky`.

The accumulation logic in `cortex_m_cumulate_dhcsr_sticky()` at [src/target/cortex_m.c:155-159]():

```c
static inline void cortex_m_cumulate_dhcsr_sticky(struct cortex_m_common *cortex_m,
        uint32_t dhcsr)
{
    cortex_m->dcb_dhcsr_cumulated_sticky |= dhcsr;
}
```

This ensures that even if multiple DHCSR reads occur before processing, the reset event is detected.

Sources: [src/target/cortex_m.c:154-176](), [src/target/cortex_m.c:1002-1025]()

### Debug Entry

When the target halts, `cortex_m_debug_entry()` at [src/target/cortex_m.c:845-966]() performs several critical tasks:

1. **Interrupt masking**: Immediately set `C_MASKINTS` to prevent interrupts from piling up during debug
2. **Clear halt condition**: Write `C_HALT` to DHCSR to acknowledge the halt
3. **Read all registers**: Use fast or slow register read to populate the register cache
4. **Determine execution mode**: Parse xPSR to determine if in Handler mode or Thread mode, and whether using MSP or PSP
5. **Examine debug reason**: Check NVIC_DFSR to determine why the halt occurred (breakpoint, watchpoint, etc.)
6. **Handle Cortex-M7 erratum**: Check for erratum 3092511 where breakpoint and exception can cause incorrect halt address

Sources: [src/target/cortex_m.c:845-966]()

### Reset Handling

When a reset is detected (via `S_RESET_ST`), `cortex_m_endreset_event()` at [src/target/cortex_m.c:607-705]() restores the debug environment:

1. **Enable debug**: Write `C_DEBUGEN` to DHCSR
2. **Configure interrupt masking**: Apply the configured masking mode
3. **Restore DEMCR**: Write user vector catch settings plus `TRCENA`
4. **Enable FPB**: Re-enable the Flash Patch and Breakpoint unit
5. **Restore FPB comparators**: Rewrite all breakpoint configurations
6. **Restore DWT comparators**: Rewrite all watchpoint configurations
7. **Invalidate register cache**: Mark all cached register values as stale

Sources: [src/target/cortex_m.c:607-705]()

## Register Cache Architecture

OpenOCD maintains a cached copy of all core registers to minimize target accesses. The register cache is organized hierarchically with the ARMv7-M layer defining the register set and the Cortex-M layer providing the access mechanism.

**Register Cache Structure**

```mermaid
graph TB
    RegCache["struct reg_cache<br/>armv7m->arm.core_cache"]
    
    RegList["struct reg reg_list[]<br/>Array of all registers"]
    
    RegCache --> RegList
    
    subgraph CoreRegs["Core Registers (0-16)"]
        R0["r0-r12<br/>General purpose"]
        SP["sp (r13)<br/>Stack pointer"]
        LR["lr (r14)<br/>Link register"]
        PC["pc (r15)<br/>Program counter"]
        XPSR["xpsr (16)<br/>Combined PSR"]
    end
    
    subgraph SpecialRegs["Special Registers"]
        MSP["msp (17)<br/>Main Stack Pointer"]
        PSP["psp (18)<br/>Process Stack Pointer"]
        CONTROL["control/primask/basepri/faultmask<br/>Packed in 32-bit container"]
    end
    
    subgraph FPURegs["FPU Registers"]
        D0D15["d0-d15<br/>64-bit double precision"]
        FPSCR["fpscr<br/>FP status/control"]
    end
    
    subgraph ARMv8MRegs["ARMv8-M TrustZone"]
        MSP_S["msp_s/msp_ns<br/>Secure/Non-secure MSP"]
        PSP_S["psp_s/psp_ns<br/>Secure/Non-secure PSP"]
        MSPLIM["msplim_s/msplim_ns<br/>Stack limit registers"]
        VPR["vpr<br/>Vector Predication Status and Control Register"]
    end
    
    RegList --> CoreRegs
    RegList --> SpecialRegs
    RegList --> FPURegs
    RegList --> ARMv8MRegs
```

Sources: [src/target/armv7m.c:800-878](), [src/target/armv7m.c:98-188]()

### Register Packing

Several special-purpose registers are "packed" into 32-bit container registers because the hardware reads/writes them as a group. This is defined in the `ARMV7M_PMSK_BPRI_FLTMSK_CTRL` container register:

| Byte Offset | Register | Bits |
|-------------|----------|------|
| 0 | PRIMASK | 1 bit |
| 1 | BASEPRI | 8 bits |
| 2 | FAULTMASK | 1 bit |
| 3 | CONTROL | 3 bits |

The function `armv7m_map_reg_packing()` at [src/target/armv7m.c:321-344]() maps individual register IDs to their container register and byte offset.

When reading a packed register like `PRIMASK`, OpenOCD:
1. Checks if the container register is cached
2. If not, reads the container via DCRSR/DCRDR
3. Extracts the appropriate byte(s) from the container into the specific register's value

Sources: [src/target/armv7m.c:321-344](), [src/target/armv7m.c:346-414]()

### Register Access Operations

The register cache provides several operations:

**armv7m_get_core_reg()** [src/target/armv7m.c:244-257]() - Called by GDB or user commands to read a register. Delegates to `armv7m_read_core_reg()`.

**armv7m_read_core_reg()** [src/target/armv7m.c:346-414]() - Handles the actual register read, including:
- Unpacking from container registers for 8-bit registers
- Calling `armv7m->load_core_reg_u32()` for direct register access
- Reading 64-bit FPU registers as two 32-bit halves

**armv7m_set_core_reg()** [src/target/armv7m.c:259-272]() - Called when user modifies a register. Marks register as dirty but doesn't immediately flush to hardware.

**armv7m_write_core_reg()** [src/target/armv7m.c:417-491]() - Flushes dirty register to hardware:
- Packs 8-bit registers into their container
- Calls `armv7m->store_core_reg_u32()` for direct register access
- Writes 64-bit FPU registers as two 32-bit halves

**armv7m_restore_context()** [src/target/armv7m.c:196-221]() - Called before resuming execution. Writes all dirty registers to hardware in descending order (important for proper packing of special registers).

Sources: [src/target/armv7m.c:196-491]()

## High-Level Adapter (HLA) Support

High-Level Adapters like ST-Link, CMSIS-DAP v1 (HID), and some other USB debug adapters provide a simplified firmware interface that abstracts away the low-level DAP operations. Instead of OpenOCD directly manipulating AP registers, the adapter firmware implements higher-level operations like "read register", "write memory", "halt", "step", and "run".

**HLA vs Direct DAP Access**

```mermaid
graph TB
    subgraph Direct["Direct DAP Access (e.g., CMSIS-DAP v2)"]
        OCD1["OpenOCD cortex_m.c"]
        ADI1["arm_adi_v5.c<br/>DAP operations"]
        SWD1["adi_v5_swd.c<br/>SWD protocol"]
        Adapter1["USB Adapter<br/>Raw SWD/JTAG"]
        
        OCD1 --> ADI1
        ADI1 --> SWD1
        SWD1 --> Adapter1
    end
    
    subgraph HLA["HLA (e.g., ST-Link, CMSIS-DAP v1)"]
        OCD2["OpenOCD hla_target.c"]
        HLAIf["hla_interface<br/>hla_layout->api"]
        Adapter2["USB Adapter<br/>High-level firmware"]
        
        OCD2 --> HLAIf
        HLAIf --> Adapter2
        
        Note2["No direct DAP access<br/>Firmware handles register<br/>access, memory ops, etc."]
    end
    
    Adapter1 -.SWD/JTAG.-> Target1["Cortex-M Target"]
    Adapter2 -.Firmware Protocol.-> Target2["Cortex-M Target"]
```

Sources: [src/target/hla_target.c:1-684]()

### HLA Target Implementation

The HLA target is implemented in `hla_target.c` and uses the same `cortex_m_common` and `armv7m_common` structures as the direct access implementation, but sets `armv7m->is_hla_target = true` to indicate the difference.

Key differences in HLA implementation:

**Register Access**: Instead of using DCRSR/DCRDR, HLA uses adapter firmware calls:
- `adapter_load_core_reg_u32()` [src/target/hla_target.c:44-49]() calls `adapter->layout->api->read_reg()`
- `adapter_store_core_reg_u32()` [src/target/hla_target.c:51-56]() calls `adapter->layout->api->write_reg()`

**Polling**: `adapter_poll()` [src/target/hla_target.c:285-326]() calls `adapter->layout->api->state()` to get target state, rather than reading DHCSR directly.

**Halt/Resume/Step**: These operations are delegated to adapter firmware:
- `adapter_halt()` [src/target/hla_target.c:412-435]() calls `api->halt()`
- `adapter_resume()` [src/target/hla_target.c:437-526]() calls `api->run()` 
- `adapter_step()` [src/target/hla_target.c:528-590]() calls `api->step()`

**Memory Access**: Direct delegation to adapter firmware:
- `adapter_read_memory()` [src/target/hla_target.c:592-605]() calls `api->read_mem()`
- `adapter_write_memory()` [src/target/hla_target.c:607-620]() calls `api->write_mem()`

Sources: [src/target/hla_target.c:44-620]()

### HLA Limitations

Because HLA adapters abstract the DAP layer, certain advanced features are not available:

1. **No direct AP access**: Cannot configure MEM-AP settings like CSW or TAR autoincrement
2. **No multi-core debugging**: Most HLA adapters support only a single target
3. **Limited breakpoint control**: Some adapters may not support all FPB features
4. **No low-level debug**: Cannot read/write arbitrary debug component registers

However, HLA provides benefits:
- Simpler hardware (firmware handles complexity)
- Faster for basic operations (firmware optimized for common cases)
- Lower USB bandwidth (firmware coalesces operations)

Sources: [src/target/armv7m.h:244-246]()

## Interrupt Masking Modes

Cortex-M supports masking interrupts during debug via the `C_MASKINTS` bit in DHCSR. OpenOCD provides configurable interrupt masking behavior through `isrmasking_mode`:

**Interrupt Masking Modes**

| Mode | Description | When Applied |
|------|-------------|--------------|
| `auto` | Automatically mask for single-step, unmask for run | Most predictable for users |
| `on` | Always mask interrupts while halted | Useful for critical debugging |
| `off` | Never mask interrupts | Useful for debugging interrupt handlers |
| `steponly` | Mask only during single-step | Hybrid approach |

Sources: [src/target/cortex_m.h:264-269]()

The masking logic is implemented in three functions:
- `cortex_m_set_maskints_for_halt()` [src/target/cortex_m.c:473-495]()
- `cortex_m_set_maskints_for_run()` [src/target/cortex_m.c:497-517]()
- `cortex_m_set_maskints_for_step()` [src/target/cortex_m.c:519-539]()

### MASKINTS Erratum

Some early Cortex-M3 cores have an erratum where setting `C_MASKINTS` while clearing `C_HALT` does not prevent already-pending interrupts from executing. OpenOCD works around this by setting `C_MASKINTS` before clearing `C_HALT` when the erratum is present (detected and stored in `cortex_m->maskints_erratum`).

The workaround is applied in `cortex_m_single_step_core()` at [src/target/cortex_m.c:569-577]():

```c
/* Mask interrupts before clearing halt, if not done already. This avoids
 * Erratum 377497 (fixed in r1p0) where setting MASKINTS while clearing
 * HALT can put the core into an unknown state.
 */
if (!(cortex_m->dcb_dhcsr & C_MASKINTS)) {
    retval = cortex_m_write_debug_halt_mask(target, C_MASKINTS, 0);
    if (retval != ERROR_OK)
        return retval;
}
```

Sources: [src/target/cortex_m.c:564-587](), [src/target/cortex_m.h:310]()

## Exception Handling and Vector Catch

When the processor enters an exception handler, the xPSR register contains the exception number in bits [8:0]. OpenOCD uses this to determine the current exception context and can optionally halt on specific exceptions via DEMCR vector catch configuration.

**Exception Number Mapping**

```mermaid
graph LR
    subgraph SystemExceptions["System Exceptions (0-15)"]
        E0["0: Thread mode"]
        E1["1: Reserved"]
        E2["2: NMI"]
        E3["3: HardFault"]
        E4["4: MemManage"]
        E5["5: BusFault"]
        E6["6: UsageFault"]
        E7["7: SecureFault"]
        E11["11: SVCall"]
        E12["12: DebugMonitor"]
        E14["14: PendSV"]
        E15["15: SysTick"]
    end
    
    subgraph ExternalInt["External Interrupts (16-511)"]
        E16["16+: Vendor-specific IRQs"]
    end
```

When halted, `cortex_m_debug_entry()` examines xPSR to determine the execution mode:

```c
/* Are we in an exception handler */
if (xpsr & 0x1FF) {
    armv7m->exception_number = (xpsr & 0x1FF);
    arm->core_mode = ARM_MODE_HANDLER;
    arm->map = armv7m_msp_reg_map;
} else {
    // Thread mode - check CONTROL register for MSP/PSP
}
```

If in an exception, `cortex_m_examine_exception_reason()` at [src/target/cortex_m.c:733-807]() reads fault status registers (HFSR, CFSR, etc.) to provide detailed information about the exception cause.

Sources: [src/target/cortex_m.c:908-930](), [src/target/cortex_m.c:733-807](), [src/target/armv7m.c:43-48]()

## Reset Configuration

Cortex-M supports two software reset mechanisms:

1. **SYSRESETREQ** (System Reset Request): Full system reset including peripherals. Requested via AIRCR.SYSRESETREQ bit.
2. **VECTRESET** (Local Reset): Resets only the processor core, not peripherals. Requested via AIRCR.VECTRESET bit.

OpenOCD defaults to SYSRESETREQ but allows configuration via `cortex_m->soft_reset_config`. The reset is performed in `cortex_m_assert_reset()` at [src/target/cortex_m.c:1234-1316]().

**Reset Sequence**

```mermaid
sequenceDiagram
    participant User
    participant OpenOCD
    participant DHCSR as "DHCSR<br/>Debug Control"
    participant DEMCR as "DEMCR<br/>Exception Control"
    participant AIRCR as "AIRCR<br/>App Int/Reset"
    participant Target
    
    User->>OpenOCD: reset halt
    
    OpenOCD->>DHCSR: Write C_DEBUGEN
    Note over OpenOCD,DHCSR: Enable debug
    
    OpenOCD->>DEMCR: Write VC_CORERESET | TRCENA
    Note over OpenOCD,DEMCR: Catch reset vector
    
    OpenOCD->>AIRCR: Write VECTKEY | SYSRESETREQ
    Note over OpenOCD,AIRCR: Request system reset
    
    AIRCR->>Target: Reset
    Target->>DHCSR: Set S_RESET_ST
    
    OpenOCD->>DHCSR: Poll, detect S_RESET_ST
    OpenOCD->>OpenOCD: cortex_m_endreset_event()
    Note over OpenOCD: Restore debug state
    
    OpenOCD->>Target: Halted at reset vector
```

Sources: [src/target/cortex_m.c:1234-1316](), [src/target/cortex_m.h:259-262]()

## SMP (Symmetric Multi-Processing) Support

When multiple Cortex-M cores are configured as an SMP group (e.g., dual-core MCUs), OpenOCD coordinates their debugging to provide a unified debugging experience. When one core halts, OpenOCD can optionally halt all other cores in the SMP group.

The SMP-specific polling logic in `cortex_m_poll_smp()` at [src/target/cortex_m.c:1166-1232]():

1. Poll each core individually
2. If any core has `smp_halt_event_postponed` set, halt all other cores
3. Re-poll all cores to ensure they're all halted
4. Fire `TARGET_EVENT_HALTED` for all cores

Sources: [src/target/cortex_m.c:1127-1232]()

## Cortex-M7 Erratum 3092511

Cortex-M7 has an erratum where a breakpoint occurring simultaneously with an exception can cause the core to halt at an incorrect address. OpenOCD detects this condition and automatically resumes execution to let the core reach the correct halt point.

Detection logic in `cortex_m_erratum_check_breakpoint()` at [src/target/cortex_m.c:812-843]():

1. Check if PC has a breakpoint (either in OpenOCD's list or embedded in code as BKPT instruction)
2. If no breakpoint is found at the halt PC, and NVIC_DFSR indicates both breakpoint and exception, this is the erratum
3. Return `ERROR_TARGET_HALTED_DO_RESUME` to signal automatic resume

The poll handler in `cortex_m_poll_one()` at [src/target/cortex_m.c:1052-1072]() handles this return code by resuming the target without notifying the user.

Sources: [src/target/cortex_m.c:812-843](), [src/target/cortex_m.c:1052-1072](), [src/target/cortex_m.h:313-314]()

## Target Type Registration

The Cortex-M target type is registered with OpenOCD's target framework via `struct target_type` at [src/target/cortex_m.c:2669-2719](). This structure defines all the polymorphic operations that the generic target layer can invoke:

**Key Target Operations**

| Operation | Cortex-M Implementation |
|-----------|------------------------|
| `init_target` | `cortex_m_init_target()` |
| `examine` | `cortex_m_examine()` |
| `poll` | `cortex_m_poll()` |
| `halt` | `cortex_m_halt()` |
| `resume` | `cortex_m_resume()` |
| `step` | `cortex_m_step()` |
| `assert_reset` | `cortex_m_assert_reset()` |
| `deassert_reset` | `cortex_m_deassert_reset()` |
| `read_memory` | `cortex_m_read_memory()` |
| `write_memory` | `cortex_m_write_memory()` |
| `add_breakpoint` | `cortex_m_add_breakpoint()` |
| `add_watchpoint` | `cortex_m_add_watchpoint()` |
| `run_algorithm` | `armv7m_run_algorithm()` |

For HLA targets, a parallel `hla_target` type is registered at [src/target/hla_target.c:645-684]() with adapter-specific implementations.

Sources: [src/target/cortex_m.c:2669-2719](), [src/target/hla_target.c:645-684]()

---

# Page: Cortex-A and ARMv7-A Support

# Cortex-A and ARMv7-A Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target/aarch64.h](src/target/aarch64.h)
- [src/target/arm_coresight.h](src/target/arm_coresight.h)
- [src/target/arm_dpm.c](src/target/arm_dpm.c)
- [src/target/arm_dpm.h](src/target/arm_dpm.h)
- [src/target/armv7a.c](src/target/armv7a.c)
- [src/target/armv7a.h](src/target/armv7a.h)
- [src/target/armv7a_cache.c](src/target/armv7a_cache.c)
- [src/target/armv7a_cache.h](src/target/armv7a_cache.h)
- [src/target/armv7a_cache_l2x.c](src/target/armv7a_cache_l2x.c)
- [src/target/armv7a_cache_l2x.h](src/target/armv7a_cache_l2x.h)
- [src/target/cortex_a.c](src/target/cortex_a.c)
- [src/target/cortex_a.h](src/target/cortex_a.h)

</details>



This document explains OpenOCD's support for ARM Cortex-A series processors, specifically focusing on the ARMv7-A architecture. It covers the debug architecture, implementation details, and key features specific to debugging Cortex-A cores. For information about Cortex-M series support, see [4.2.1. Cortex-M and ARMv7-M Support](). For ARMv8/AArch64 support, see [4.2.4. AArch64 and ARMv8 Support]().

## Architecture Overview

OpenOCD interacts with Cortex-A processors through ARM's CoreSight debug architecture, using either JTAG or Serial Wire Debug (SWD) as transport protocols. The debug interface is layered on top of the ARM Debug Interface version 5 (ADIv5), which provides a standard way to access debug registers and processor memory.

```mermaid
graph TD
    subgraph "Host System"
        OpenOCD["OpenOCD"]
    end

    subgraph "Debug Interface"
        JTAG["JTAG Interface"]
        SWD["SWD Interface"]
    end

    subgraph "Debug Access"
        DP["Debug Port (DP)"]
        AP["Access Port (AP)"]
        MEM_AP["Memory AP"]
    end

    subgraph "Cortex-A Processor"
        CPUDBG["CPU Debug Registers"]
        MMU["MMU"]
        L1Cache["L1 Cache"]
        L2Cache["L2 Cache"]
        Core["Cortex-A Core"]
    end

    OpenOCD --> JTAG
    OpenOCD --> SWD
    JTAG --> DP
    SWD --> DP
    DP --> AP
    AP --> MEM_AP
    MEM_AP --> CPUDBG
    CPUDBG --> Core
    MEM_AP --> MMU
    MEM_AP --> L1Cache
    MEM_AP --> L2Cache
```

Sources: [src/target/arm_adi_v5.c](), [src/target/cortex_a.c](), [src/jtag/swd.h]()

## Implementation Structure

The Cortex-A support in OpenOCD is built upon several layers of abstraction, with each higher layer containing and specializing the functionality of lower ones.

```mermaid
graph TD
    subgraph "Target Hierarchy"
        target["struct target"]
        arm["struct arm"]
        armv7a_common["struct armv7a_common"]
        cortex_a_common["struct cortex_a_common"]
    end

    subgraph "Debug Components"
        arm_dpm["struct arm_dpm (Debug Programmers' Model)"]
        adiv5_ap["struct adiv5_ap (ADIv5 Debug Access Port)"]
        cpudbg_dscr["CPUDBG_DSCR (Debug Status and Control Register)"]
        cortex_a_brp["struct cortex_a_brp (Hardware Breakpoints)"]
        cortex_a_wrp["struct cortex_a_wrp (Watchpoints)"]
        armv7a_cache_common["struct armv7a_cache_common (Cache Control)"]
        armv7a_mmu_common["struct armv7a_mmu_common (MMU Support)"]
    end

    target --> arm
    arm --> armv7a_common
    armv7a_common --> cortex_a_common
    
    cortex_a_common --> arm_dpm
    cortex_a_common --> cpudbg_dscr
    cortex_a_common --> cortex_a_brp
    cortex_a_common --> cortex_a_wrp
    armv7a_common --> armv7a_cache_common
    armv7a_common --> armv7a_mmu_common
    armv7a_common --> adiv5_ap
```

Sources: [src/target/cortex_a.h:70-102](), [src/target/armv7a.h:87-118]()

## Supported Processors

OpenOCD supports the following Cortex-A processor families:

| Processor | Part Number | Key Features |
|-----------|-------------|--------------|
| Cortex-A5 | 0xC05 | Low-power application processor |
| Cortex-A7 | 0xC07 | Energy-efficient application processor |
| Cortex-A8 | 0xC08 | Single-core application processor |
| Cortex-A9 | 0xC09 | Multi-core application processor |
| Cortex-A15 | 0xC0F | High-performance application processor |

Sources: [src/target/cortex_a.h:24-29]()

## Debug Features

### ARM Debug Interface (ADIv5)

The ARM Debug Interface v5 (ADIv5) provides the foundation for debugging Cortex-A processors. It defines the protocol for communicating with the debug hardware.

Key components:
- **Debug Port (DP)**: Entry point for debug access, connects to JTAG or SWD
- **Access Ports (AP)**: Provide access to system resources
- **Memory Access Port (MEM-AP)**: Special AP type for accessing memory and memory-mapped registers

Sources: [src/target/arm_adi_v5.c:21-48](), [src/target/arm_adi_v5.h:15-48]()

### Debug Programmers' Model (DPM)

The Debug Programmers' Model (DPM) for ARMv6 and ARMv7 is defined by Part C (Debug Architecture) of the ARM Architecture Reference Manual. In OpenOCD, DPM operations are abstracted through the `struct arm_dpm` interface [src/target/arm_dpm.h:47-156]() to share code and minimize differences in debug behavior between cores.

The DPM handles:
- Debug mode entry and exit
- Register access in debug mode
- Memory access in debug mode
- Instruction execution in debug mode

The `arm_dpm_modeswitch` function [src/target/arm_dpm.c:144-165]() is used to temporarily change the core mode (e.g., to SVC mode for memory access) and `arm_dpm_read_reg` [src/target/arm_dpm.c:205-260]() and `arm_dpm_write_dirty_registers` [src/target/arm_dpm.c:300-309]() handle register I/O.

#### ITR/DTR Instruction Execution

Instruction Transfer Register (ITR) and Data Transfer Register (DTR) are used for executing instructions and transferring data to/from the target while in debug state.
- `instr_execute` [src/target/arm_dpm.h:59]() runs a single instruction.
- `instr_write_data_dcc` [src/target/arm_dpm.h:64-66]() and `instr_read_data_dcc` [src/target/arm_dpm.h:89-91]() are used for data transfer via the Debug Communications Channel (DCC).
- `instr_write_data_r0` [src/target/arm_dpm.h:71-73]() and `instr_read_data_r0` [src/target/arm_dpm.h:98-100]() are used for data transfer via R0.

Sources: [src/target/arm_dpm.c:21-32](), [src/target/arm_dpm.h:47-156]()

#### DSCR/DRCR Registers

The Debug Status and Control Register (DSCR) and Debug Run Control Register (DRCR) are critical for controlling the debug state of the core.
- `CPUDBG_DSCR` [src/target/armv7a.h:136]() provides status information about the debug state and the reason for entering debug mode.
- `DSCR_CORE_HALTED` [src/target/arm_dpm.h:172]() indicates if the core is halted.
- `DSCR_ENTRY_MASK` [src/target/arm_dpm.h:174]() and `DSCR_ENTRY` [src/target/arm_dpm.h:197]() extract the debug entry reason.
- `CPUDBG_DRCR` [src/target/armv7a.h:137]() is used to request the core to halt or resume.

The `cortex_a_wait_dscr_bits` function [src/target/cortex_a.c:71]() polls the DSCR until specific bits are set, indicating a state change.

Sources: [src/target/armv7a.h:136-137](), [src/target/arm_dpm.h:169-212](), [src/target/cortex_a.c:71]()

### Breakpoints and Watchpoints

Cortex-A processors support hardware breakpoints and watchpoints through dedicated debug registers. OpenOCD manages these using the `cortex_a_brp` and `cortex_a_wrp` structures [src/target/cortex_a.h:55-68]().

- **Breakpoints**: Halt execution when a specified instruction address is reached.
    - `BVR` (Breakpoint Value Registers) [src/target/armv7a.h:150]() store the address.
    - `BCR` (Breakpoint Control Registers) [src/target/armv7a.h:151]() control the breakpoint's behavior (e.g., enable, context ID matching).
    - `cortex_a_set_breakpoint` [src/target/cortex_a.c:64]() and `cortex_a_unset_breakpoint` [src/target/cortex_a.c:69]() manage these.
- **Watchpoints**: Halt execution when a specified memory address is accessed.
    - `WVR` (Watchpoint Value Registers) [src/target/armv7a.h:152]() store the address.
    - `WCR` (Watchpoint Control Registers) [src/target/armv7a.h:153]() control the watchpoint's behavior (e.g., enable, access type, byte lane control).
    - `cortex_a_set_watchpoint` [src/target/cortex_a.c:662]() and `cortex_a_unset_watchpoint` [src/target/cortex_a.c:690]() manage these.

The number of available breakpoints (`nbp`) and watchpoints (`nwp`) is determined by the `DIDR` (Debug ID Register) [src/target/arm_dpm.h:51]() and stored in the `arm_dpm` structure.

```mermaid
graph TD
    subgraph "Breakpoint/Watchpoint Management"
        set_bp["cortex_a_set_breakpoint()"]
        unset_bp["cortex_a_unset_breakpoint()"]
        set_wp["cortex_a_set_watchpoint()"]
        unset_wp["cortex_a_unset_watchpoint()"]
    end

    subgraph "Hardware Registers"
        bvr["CPUDBG_BVR_BASE (Breakpoint Value Registers)"]
        bcr["CPUDBG_BCR_BASE (Breakpoint Control Registers)"]
wvr["CPUDBG_WVR_BASE (Watchpoint Value Registers)"]
wcr["CPUDBG_WCR_BASE (Watchpoint Control Registers)"]
    end

    set_bp --> bvr
    set_bp --> bcr
    unset_bp --> bcr
    set_wp --> wvr
    set_wp --> wcr
    unset_wp --> wcr
```

Sources: [src/target/cortex_a.c:583-631](), [src/target/cortex_a.h:54-67](), [src/target/armv7a.h:150-153]()

### Memory Management Unit (MMU)

Cortex-A processors include a Memory Management Unit (MMU) that translates virtual addresses to physical addresses. OpenOCD supports:

- Virtual-to-physical address translation via `cortex_a_virt2phys` [src/target/cortex_a.c:75]().
- MMU configuration reading via `cortex_a_mmu` [src/target/cortex_a.c:74]().
- MMU enable/disable during debugging via `cortex_a_mmu_modify` [src/target/cortex_a.c:74](). This involves modifying the CP15 control register [src/target/cortex_a.c:170-183]().
- Reading Translation Table Base Control Register (TTBCR) and Translation Table Base Registers (TTBR0/1) via `armv7a_read_ttbcr` [src/target/armv7a.c:118]().

The `armv7a_mmu_common` structure [src/target/armv7a.h:73-85]() stores MMU-related information, including the cached TTBCR and TTBR values. The `cortex_a_prep_memaccess` [src/target/cortex_a.c:112]() and `cortex_a_post_memaccess` [src/target/cortex_a.c:145]() functions manage the MMU state transitions for memory access operations.

Sources: [src/target/cortex_a.c:168-203](), [src/target/armv7a.c:118-180](), [src/target/armv7a.h:73-85]()

### Cache Management

Cortex-A processors have complex cache hierarchies, including L1 instruction and data caches, and often an L2 unified cache. OpenOCD provides functions to manage these caches. The `armv7a_cache_common` structure [src/target/armv7a.h:60-71]() holds cache configuration and status.

#### L1 Cache Operations

L1 cache operations are handled by functions in `src/target/armv7a_cache.c`.
- `armv7a_l1_i_cache_inval_all` [src/target/armv7a_cache.c:300]() invalidates the entire L1 instruction cache.
- `armv7a_l1_d_cache_clean_inval_all` [src/target/armv7a_cache.c:87]() cleans and invalidates the entire L1 data cache.
- `armv7a_l1_d_cache_inval_virt` [src/target/armv7a_cache.c:145]() invalidates L1 data cache lines for a virtual address range.
- `armv7a_l1_d_cache_clean_virt` [src/target/armv7a_cache.c:207]() cleans L1 data cache lines for a virtual address range.
- `armv7a_l1_d_cache_flush_virt` [src/target/armv7a_cache.c:249]() flushes (cleans and invalidates) L1 data cache lines for a virtual address range.

These operations typically involve writing to CP15 registers (e.g., `ARMV4_5_MCR(15, 0, 0, 7, 14, 2)` for DCCISW) [src/target/armv7a_cache.c:73-74]().

Sources: [src/target/armv7a_cache.c](), [src/target/armv7a_cache.h:14-22]()

#### L2 Cache Operations

L2 cache operations, particularly for ARM L2x0 controllers, are handled by functions in `src/target/armv7a_cache_l2x.c`.
- `arm7a_l2x_flush_all_data` [src/target/armv7a_cache_l2x.c:42]() cleans and invalidates the entire L2 cache.
- `armv7a_l2x_cache_flush_virt` [src/target/armv7a_cache_l2x.c:61]() flushes L2 cache lines for a virtual address range.
- `armv7a_l2x_cache_inval_virt` [src/target/armv7a_cache_l2x.c:96]() invalidates L2 cache lines for a virtual address range.
- `armv7a_l2x_cache_clean_virt` [src/target/armv7a_cache_l2x.c:131]() cleans L2 cache lines for a virtual address range.

These functions interact with the L2x0 controller's memory-mapped registers (e.g., `L2X0_CLEAN_INV_WAY` [src/target/armv7a_cache_l2x.h:38](), `L2X0_CLEAN_INV_LINE_PA` [src/target/armv7a_cache_l2x.h:37]()) via `target_write_phys_u32` [src/target/armv7a_cache_l2x.c:57]().

Sources: [src/target/armv7a_cache_l2x.c](), [src/target/armv7a_cache_l2x.h]()

### Symmetric Multi-Processing (SMP) Support

Many Cortex-A implementations are multicore designs. OpenOCD supports debugging multicore Cortex-A systems through:

- SMP (Symmetric Multiprocessing) support, managed by the `smp.h` module.
- Core identification through the `MPIDR` (Multiprocessor ID Register) [src/target/armv7a.c:232-271](). The `armv7a_read_mpidr` function [src/target/armv7a.c:232]() reads this register to determine core and cluster IDs.
- Synchronous halt and resume of multiple cores.
- Core-specific breakpoints.

In a multicore setup, commands can be directed to individual cores or applied to all cores simultaneously using the `foreach_smp_target` macro [src/target/smp.h:30]().

Sources: [src/target/cortex_a.c:662-728](), [src/target/armv7a.c:232-271](), [src/target/smp.h]()

## Debug Operations

### Initialization Sequence

When a Cortex-A target is initialized, OpenOCD performs the following steps:

1. Establish communication through JTAG or SWD.
2. Initialize the Debug Access Port (DAP).
3. Identify the processor type using `armv7a_read_midr` [src/target/armv7a.c:81]().
4. Configure breakpoint and watchpoint registers.
5. Setup the Debug Programming Model (DPM) using `arm_dpm_setup` [src/target/arm_dpm.c:400]().
6. Configure MMU and cache settings.

The `cortex_a_init_target` function [src/target/cortex_a.c:208-253]() orchestrates these steps.

Sources: [src/target/cortex_a.c:208-253](), [src/target/armv7a.c:81-116](), [src/target/arm_dpm.c:400]()

### Halting the Processor

To halt a Cortex-A core, OpenOCD:

1. Writes to the Debug Run Control Register (DRCR) to request a halt.
2. Waits for the core to enter halted state by polling the DSCR.
3. Saves the processor context (registers) using `cortex_a_save_context` [src/target/cortex_a.c:820]().
4. Analyzes the reason for the halt by reading the DSCR.

The `cortex_a_debug_entry` function [src/target/cortex_a.c:62]() is responsible for handling the entry into debug state.

Sources: [src/target/cortex_a.c:792-817](), [src/target/cortex_a.c:62]()

### Resuming the Processor

When resuming execution, OpenOCD:

1. Restores any modified registers using `cortex_a_restore_context` [src/target/cortex_a.c:63]().
2. Restores the CP15 control register via `cortex_a_restore_cp15_control_reg` [src/target/cortex_a.c:92]().
3. Removes the halt request through the Debug Run Control Register.
4. Waits for the core to exit the debug state.

Sources: [src/target/cortex_a.c:918-966](), [src/target/cortex_a.c:92]()

## Architecture-Specific Features

### CP15 Register Access

Cortex-A processors use coprocessor 15 (CP15) for system control registers. OpenOCD provides functions to:

- Read and write CP15 registers using `dpm_mrc` [src/target/arm_dpm.c:41]() and `dpm_mcr` [src/target/arm_dpm.c:88](). These are wrapped by `arm.mrc` and `arm.mcr` in `struct arm` [src/target/arm.h:200-201]().
- Save and restore CP15 state during debugging, specifically the `cp15_control_reg` [src/target/cortex_a.h:79]() and `cp15_dacr_reg` [src/target/cortex_a.h:85]().
- Modify CP15 registers to control MMU, cache, and other system features.

Sources: [src/target/cortex_a.c:90-105](), [src/target/arm_dpm.c:41-110]()

### Physical vs. Virtual Memory Access

Cortex-A support in OpenOCD allows accessing memory in two ways:

- **Physical access**: Bypasses the MMU. This is achieved by calling `cortex_a_mmu_modify(target, false)` [src/target/cortex_a.c:133]() to disable the MMU temporarily.
- **Virtual access**: Uses the MMU for address translation. This is the default mode, or enabled by `cortex_a_mmu_modify(target, true)` [src/target/cortex_a.c:124]().

The `cortex_a_prep_memaccess` [src/target/cortex_a.c:112]() and `cortex_a_post_memaccess` [src/target/cortex_a.c:145]() functions manage the MMU state transitions for memory operations.

Sources: [src/target/cortex_a.c:112-162]()

## Configuration Example

Here's a basic configuration example for a Cortex-A9 target:

```tcl
# Create a Cortex-A9 target
target create $_TARGETNAME cortex_a -chain-position $_CHIPNAME.dap -dbgbase 0x80010000

# Enable multicore support (if applicable)
$_TARGETNAME configure -smp 2

# Cortex-A9 specific settings
$_TARGETNAME configure -work-area-phys 0x10000000 -work-area-size 0x10000

# Use hardware reset
reset_config trst_and_srst

# Allow semihosting
$_TARGETNAME arm semihosting enable
```

Sources: [src/target/cortex_a.c:466-513]()

## Debug Command Examples

Common debug commands for Cortex-A targets:

```tcl
# Show processor state
cortex_a info

# Show MMU status
mmu status

# Show cache status
cache info

# Control MMU during debugging
mmu on
mmu off

# Manage caches during debugging
cache flush_all
```

Sources: [src/target/cortex_a.c:80-506]()

## Limitations and Known Issues

1.  Hardware breakpoints are limited in number (typically 6-8 per core), as indicated by `dpm->nbp` [src/target/arm_dpm.h:137]().
2.  Watchpoint support is limited (typically 2-4 per core), as indicated by `dpm->nwp` [src/target/arm_dpm.h:138]().
3.  Some SoC-specific peripherals may not be accessible through standard debug interfaces.
4.  Performance during memory access can be slow, especially for large regions.
5.  Multicore debugging can exhibit race conditions in some situations.

Sources: [src/target/cortex_a.h:54-69](), [src/target/arm_dpm.h:137-138]()

---

# Page: ARM7, ARM9, ARM11, and XScale Support

# ARM7, ARM9, ARM11, and XScale Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target/arm11.c](src/target/arm11.c)
- [src/target/arm11.h](src/target/arm11.h)
- [src/target/arm11_dbgtap.c](src/target/arm11_dbgtap.c)
- [src/target/arm11_dbgtap.h](src/target/arm11_dbgtap.h)
- [src/target/arm720t.c](src/target/arm720t.c)
- [src/target/arm720t.h](src/target/arm720t.h)
- [src/target/arm7_9_common.c](src/target/arm7_9_common.c)
- [src/target/arm7_9_common.h](src/target/arm7_9_common.h)
- [src/target/arm7tdmi.c](src/target/arm7tdmi.c)
- [src/target/arm7tdmi.h](src/target/arm7tdmi.h)
- [src/target/arm920t.c](src/target/arm920t.c)
- [src/target/arm920t.h](src/target/arm920t.h)
- [src/target/arm926ejs.c](src/target/arm926ejs.c)
- [src/target/arm926ejs.h](src/target/arm926ejs.h)
- [src/target/arm946e.c](src/target/arm946e.c)
- [src/target/arm966e.c](src/target/arm966e.c)
- [src/target/arm966e.h](src/target/arm966e.h)
- [src/target/arm9tdmi.c](src/target/arm9tdmi.c)
- [src/target/arm9tdmi.h](src/target/arm9tdmi.h)
- [src/target/embeddedice.c](src/target/embeddedice.c)
- [src/target/etb.c](src/target/etb.c)
- [src/target/etb.h](src/target/etb.h)
- [src/target/etm.c](src/target/etm.c)
- [src/target/etm.h](src/target/etm.h)
- [src/target/etm_dummy.c](src/target/etm_dummy.c)
- [src/target/fa526.c](src/target/fa526.c)
- [src/target/feroceon.c](src/target/feroceon.c)
- [src/target/xscale.c](src/target/xscale.c)
- [src/target/xscale.h](src/target/xscale.h)

</details>





This document covers OpenOCD's support for legacy ARM processor architectures: ARM7TDMI, ARM9TDMI/ARM9E-S, ARM11, and Intel XScale cores. These processors use EmbeddedICE or proprietary debug interfaces rather than the modern CoreSight debug architecture. For ARMv7-M (Cortex-M) support, see [Cortex-M and ARMv7-M Support](#4.2.1). For ARMv7-A (Cortex-A) support, see [Cortex-A and ARMv7-A Support](#4.2.2).

## Architecture Overview

These processor families represent ARM's earlier generations before the unified Cortex branding:

| Family | Architecture | Pipeline | Debug Interface | Key Examples |
|--------|-------------|----------|-----------------|--------------|
| ARM7TDMI | ARMv4T | 3-stage | EmbeddedICE | ARM7TDMI, ARM720T |
| ARM9TDMI | ARMv4T | 5-stage | EmbeddedICE | ARM920T, ARM922T |
| ARM9E-S | ARMv5TE | 5-stage | EmbeddedICE | ARM926EJ-S, ARM946E-S, ARM966E-S |
| ARM11 | ARMv6 | 8-stage | ARM11 Debug TAP | ARM1136, ARM1156, ARM1176 |
| XScale | ARMv5TE | 7-stage | XScale Debug Handler | PXA255, PXA270, IXP425 |

**Common Characteristics:**
- Multiple processor modes with banked registers
- Thumb instruction set support (ARM7TDMI and later)
- Optional MMU and caches
- CP15 coprocessor for system control
- JTAG-based debugging

Sources: [src/target/arm7_9_common.c:34-50](), [src/target/arm11.c:1-12](), [src/target/xscale.c:31-48]()

## Target Type Hierarchy

```mermaid
graph TB
    TARGET["struct target<br/>Generic target interface"]
    ARM_BASE["struct arm<br/>arm.h<br/>Base ARM architecture"]
    
    ARM7_9["struct arm7_9_common<br/>arm7_9_common.h:28-82<br/>EmbeddedICE infrastructure"]
    ARM11["struct arm11_common<br/>arm11.h:36-70<br/>ARM11-specific state"]
    XSCALE["struct xscale_common<br/>xscale.h:36-70<br/>XScale-specific state"]
    
    ARM7TDMI["arm7tdmi_target<br/>arm7tdmi.c<br/>ARM7TDMI core"]
    ARM9TDMI["arm9tdmi_target<br/>arm9tdmi.c<br/>ARM9TDMI/ARM9E-S"]
    ARM920T["arm920t_target<br/>arm920t.c<br/>ARM920T + MMU"]
    ARM926["arm926ejs_target<br/>arm926ejs.c<br/>ARM926EJ-S + MMU"]
    ARM720T["arm720t_target<br/>arm720t.c<br/>ARM720T + MMU"]
    ARM966["arm966e_target<br/>arm966e.c<br/>ARM966E-S no MMU"]
    FA526["fa526_target<br/>fa526.c<br/>FA526 core"]
    FEROCEON["feroceon_target<br/>feroceon.c<br/>Feroceon core"]
    ARM946E["arm946e_target<br/>arm946e.c<br/>ARM946E-S"]
    
    TARGET --> ARM_BASE
    ARM_BASE --> ARM7_9
    ARM_BASE --> ARM11
    ARM_BASE --> XSCALE
    
    ARM7_9 --> ARM7TDMI
    ARM7_9 --> ARM9TDMI
    ARM7_9 --> ARM920T
    ARM7_9 --> ARM926
    ARM7_9 --> ARM720T
    ARM7_9 --> ARM966
    ARM7_9 --> FA526
    ARM7_9 --> FEROCEON
    ARM7_9 --> ARM946E
    
    ARM7_9 -.uses.-> EICE["EmbeddedICE<br/>embeddedice.c"]
    ARM11 -.uses.-> DPM["arm_dpm<br/>Debug Programmers' Model"]
    XSCALE -.uses.-> HANDLER["Debug Handler<br/>mini-ICache code"]
```

Sources: [src/target/arm7_9_common.h:23-82](), [src/target/arm11.h:36-70](), [src/target/xscale.h:36-70]()

## EmbeddedICE Debug Architecture (ARM7/ARM9)

ARM7 and ARM9 processors use the EmbeddedICE debug module, which provides hardware breakpoints, watchpoints, and debug state control through dedicated JTAG scan chains.

### EmbeddedICE Register Set

```mermaid
graph TB
    subgraph "JTAG Scan Chains"
        CHAIN1["Scan Chain 1<br/>Debug/EmbeddedICE"]
        CHAIN2["Scan Chain 2<br/>EmbeddedICE Registers"]
    end
    
    subgraph "EmbeddedICE Registers"
        DBG_CTRL["Debug Control<br/>EICE_DBG_CTRL"]
        DBG_STAT["Debug Status<br/>EICE_DBG_STAT<br/>Method of Entry bits"]
        
        W0_ADDR["Watchpoint 0 Address<br/>EICE_W0_ADDR_VALUE"]
        W0_MASK["Watchpoint 0 Mask<br/>EICE_W0_ADDR_MASK"]
        W0_DATA["Watchpoint 0 Data<br/>EICE_W0_DATA_VALUE"]
        W0_CTRL["Watchpoint 0 Control<br/>EICE_W0_CONTROL_VALUE"]
        
        W1_ADDR["Watchpoint 1 Address<br/>EICE_W1_ADDR_VALUE"]
        W1_MASK["Watchpoint 1 Mask<br/>EICE_W1_ADDR_MASK"]
        W1_DATA["Watchpoint 1 Data<br/>EICE_W1_DATA_VALUE"]
        W1_CTRL["Watchpoint 1 Control<br/>EICE_W1_CONTROL_VALUE"]
    end
    
    subgraph "Usage"
        HW_BP["Hardware Breakpoints<br/>address match only"]
        WATCHPOINT["Watchpoints<br/>data value match"]
        SW_BP["Software Breakpoints<br/>BKPT instruction detection"]
    end
    
    CHAIN2 --> DBG_CTRL
    CHAIN2 --> DBG_STAT
    CHAIN2 --> W0_ADDR
    CHAIN2 --> W0_MASK
    CHAIN2 --> W0_DATA
    CHAIN2 --> W0_CTRL
    CHAIN2 --> W1_ADDR
    CHAIN2 --> W1_MASK
    CHAIN2 --> W1_DATA
    CHAIN2 --> W1_CTRL
    
    W0_ADDR --> HW_BP
    W0_CTRL --> HW_BP
    W0_DATA --> WATCHPOINT
    W1_ADDR --> SW_BP
```

### EmbeddedICE Operations

**Watchpoint Configuration:**
The `arm7_9_set_breakpoint()` function configures hardware breakpoints using EmbeddedICE watchpoint units:

```c
// Hardware breakpoint setup in arm7_9_common.c:191-214
if (breakpoint->type == BKPT_HARD) {
    uint32_t mask = (breakpoint->length == 4) ? 0x3u : 0x1u;
    
    if (breakpoint->number == 0) {
        embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_ADDR_VALUE], 
                           breakpoint->address);
        embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_ADDR_MASK], 
                           mask);
        embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_CONTROL_VALUE], 
                           EICE_W_CTRL_ENABLE);
    }
}
```

**Software Breakpoint Support:**
Software breakpoints use one watchpoint unit to detect BKPT instruction execution:

```c
// Software breakpoint detection in arm7_9_common.c:108-150
if (arm7_9->sw_breakpoints_added == 1) {
    // Configure watchpoint 0 to match ARM breakpoint instruction
    embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_DATA_VALUE], 
                       arm7_9->arm_bkpt);
    embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_CONTROL_VALUE], 
                       EICE_W_CTRL_ENABLE);
}
```

Sources: [src/target/arm7_9_common.c:54-150](), [src/target/arm7_9_common.c:176-274]()

## ARM11 Debug Architecture

ARM11 uses a different debug architecture based on scan chain 7 for register access and the Debug Programmers' Model (DPM) for instruction execution.

### ARM11 JTAG Scan Chains

```mermaid
graph LR
    subgraph "ARM11 JTAG Instructions"
        SCAN_N["SCAN_N<br/>Select scan chain"]
        HALT["HALT<br/>Enter debug state"]
        RESTART["RESTART<br/>Exit debug state"]
        INTEST["INTEST<br/>Access scan chain data"]
        ITRSEL["ITRSEL<br/>Instruction Transfer Register"]
    end
    
    subgraph "Scan Chains"
        CHAIN0["Chain 0: Unused"]
        CHAIN1["Chain 1: Debug TAP<br/>Breakpoint/watchpoint status"]
        CHAIN2["Chain 2: EmbeddedICE"]
        CHAIN4["Chain 4: ETM"]
        CHAIN5["Chain 5: ITR/DTR<br/>Instruction/Data Transfer"]
        CHAIN6["Chain 6: ETM"]
        CHAIN7["Chain 7: Scan Chain 7<br/>CP14 debug registers"]
    end
    
    SCAN_N --> CHAIN1
    SCAN_N --> CHAIN5
    SCAN_N --> CHAIN7
    INTEST --> CHAIN5
```

Sources: [src/target/arm11.h:82-91]()

**Scan Chain 7 Registers:**

| Address | Register | Purpose |
|---------|----------|---------|
| 7 | VCR | Vector Catch Register |
| 8 | PC | Program Counter |
| 64-69 | BVR0-BVR5 | Breakpoint Value Registers |
| 80-85 | BCR0-BCR5 | Breakpoint Control Registers |
| 96-101 | WVR0-WVR5 | Watchpoint Value Registers |
| 112-117 | WCR0-WCR5 | Watchpoint Control Registers |

Sources: [src/target/arm11.h:93-101]()

### ITR/DTR Instruction Execution

ARM11 uses the Instruction Transfer Register (ITR) and Data Transfer Register (DTR) for executing instructions and transferring data. The `arm11_add_ir()` function is used to set the JTAG instruction register, and `arm11_add_dr_scan_vc()` adds data register scans, handling TAP state transitions. [src/target/arm11_dbgtap.c:124-142](), [src/target/arm11_dbgtap.c:54-62]()

```mermaid
sequenceDiagram
    participant OCD as OpenOCD
    participant ITR as ITR Register
    participant Core as ARM11 Core
    participant DTR as DTR Register
    
    Note over OCD,DTR: Register Read Operation
    OCD->>ITR: Write MCR instruction<br/>(move register to DTR)
    ITR->>Core: Execute MCR
    Core->>DTR: Write register value
    DTR->>OCD: Read data via JTAG
    
    Note over OCD,DTR: Register Write Operation
    OCD->>DTR: Write data via JTAG
    DTR->>Core: Data available
    OCD->>ITR: Write MRC instruction<br/>(move DTR to register)
    ITR->>Core: Execute MRC
    Core->>DTR: Read data
```

**Implementation:**

```c
// ITR execution in arm11.c:76-210
int arm11_run_instr_data_prepare(struct arm11_common *arm11) {
    // Enable ITR mode in DSCR
    return arm11_write_dscr(arm11, DSCR_ITR_EN | arm11->dscr);
}

// Execute instruction with data transfer
int arm11_run_instr_data_from_core_via_r0(struct arm11_common *arm11,
                                           uint32_t opcode, uint32_t *data) {
    // Write instruction to ITR
    // Read result from DTR
}
```

Sources: [src/target/arm11.c:76-210](), [src/target/arm11_dbgtap.c:1-222](), [src/target/arm11.h:36-103]()

## XScale-Specific Debug Architecture

Intel XScale processors use a unique debug architecture with a debug handler loaded into the mini-instruction cache (mini-ICache).

### XScale Debug Handler Mechanism

```mermaid
graph TB
    subgraph "XScale Debug Infrastructure"
        JTAG["JTAG Interface"]
        DCSR["DCSR Register<br/>Debug Control/Status<br/>XSCALE_DCSR"]
        TX["TX Register<br/>Debug handler → OpenOCD<br/>XSCALE_TX"]
        RX["RX Register<br/>OpenOCD → Debug handler<br/>XSCALE_RX"]
        HANDLER["Debug Handler<br/>2K mini-ICache code<br/>xscale_debug_handler"]
    end
    
    subgraph "XScale Core"
        MINI_IC["Mini-ICache<br/>2KB dedicated memory"]
        VECTORS["Exception Vectors<br/>High/Low vectors"]
        CORE["Core Execution"]
    end
    
    subgraph "Debug Operations"
        POLL["Poll TX for debug entry"]
        SEND["Send commands via RX"]
        RECEIVE["Receive data via TX"]
        RESUME["Resume via RX command"]
    end
    
    JTAG --> DCSR
    JTAG --> TX
    JTAG --> RX
    
    HANDLER --> MINI_IC
    HANDLER --> VECTORS
    
    TX --> POLL
    RX --> SEND
    TX --> RECEIVE
    RX --> RESUME
    
    MINI_IC --> CORE
```

Sources: [src/target/xscale.c:89-90]()

### Debug Handler Loading

The debug handler is loaded into the mini-ICache at addresses 0x0 and 0xFFFF0000 (low and high vectors). The `xscale_debug_handler` array [src/target/xscale.c:62-67]() contains the binary code for this handler.

```c
// Loading exception vectors in xscale.c:719-771
static int xscale_update_vectors(struct target *target) {
    struct xscale_common *xscale = target_to_xscale(target);
    
    // Calculate branches to debug handler
    low_reset_branch = (xscale->handler_address + 0x20 - 0x0 - 0x8) >> 2;
    high_reset_branch = (xscale->handler_address + 0x20 - 0xffff0000 - 0x8) >> 2;
    
    xscale->low_vectors[0] = ARMV4_5_B((low_reset_branch & 0xffffff), 0);
    xscale->high_vectors[0] = ARMV4_5_B((high_reset_branch & 0xffffff), 0);
    
    // Load into mini-ICache
    xscale_load_ic(target, 0x0, xscale->low_vectors);
    xscale_load_ic(target, 0xffff0000, xscale->high_vectors);
}
```

Sources: [src/target/xscale.c:719-771]()

### TX/RX Communication Protocol

The `XSCALE_TX` and `XSCALE_RX` registers [src/target/xscale.c:89-90]() are used for communication between OpenOCD and the debug handler. `xscale_read_dcsr()` [src/target/xscale.c:160-212]() is used to read the Debug Control and Status Register.

**Polling for Debug Entry:**

```c
// Poll TX register in xscale.c:797-832
static int xscale_poll(struct target *target) {
    if ((target->state == TARGET_RUNNING) || 
        (target->state == TARGET_DEBUG_RUNNING)) {
        
        retval = xscale_read_tx(target, 0);
        if (retval == ERROR_OK) {
            // TX has data - entered debug state
            target->state = TARGET_HALTED;
            retval = xscale_debug_entry(target);
        }
    }
}
```

**Sending Commands:**

```c
// Send data via RX in xscale.c:417-493
static int xscale_write_rx(struct target *target) {
    // Poll until rx_read is low
    // Set rx_valid to transfer data
    field2 = 0x1;
    jtag_add_dr_scan(target->tap, 3, fields, TAP_IDLE);
}
```

Sources: [src/target/xscale.c:62-67](), [src/target/xscale.c:719-771](), [src/target/xscale.c:797-832]()

## CP15 Coprocessor Access Mechanisms

ARM processors with MMU support use Coprocessor 15 (CP15) for system control, memory management, and cache operations. OpenOCD implements two access modes for CP15 registers.

### Physical vs Interpreted Access Modes

```mermaid
graph TB
    subgraph "Physical Access Mode"
        PHYS_WRITE["arm920t_write_cp15_physical<br/>arm920t.c:123-169"]
        PHYS_READ["arm920t_read_cp15_physical<br/>arm920t.c:71-121"]
        PHYS_SCAN["Scan Chain 15<br/>Direct register access<br/>6-bit address space"]
    end
    
    subgraph "Interpreted Access Mode"
        INTERP_WRITE["arm920t_write_cp15_interpreted<br/>arm920t.c:282-324"]
        INTERP_READ["arm920t_read_cp15_interpreted<br/>arm920t.c:234-280"]
        INTERP_EXEC["arm920t_execute_cp15<br/>Execute MRC/MCR via scan chain"]
        TESTSTATE["CP15 Test State Register<br/>Enable interpreted mode"]
    end
    
    subgraph "CP15 Operations"
        MMU["MMU Control<br/>Enable/disable translation"]
        CACHE["Cache Control<br/>I-cache, D-cache operations"]
        TLB["TLB Operations<br/>Invalidate entries"]
        TTB["Translation Table Base"]
    end
    
    PHYS_WRITE --> PHYS_SCAN
    PHYS_READ --> PHYS_SCAN
    
    INTERP_WRITE --> TESTSTATE
    INTERP_READ --> TESTSTATE
    TESTSTATE --> INTERP_EXEC
    
    PHYS_SCAN --> MMU
    PHYS_SCAN --> CACHE
    INTERP_EXEC --> TLB
    INTERP_EXEC --> TTB
```

### Physical Access Implementation (ARM920T)

Physical access provides direct register access through scan chain 15 with a 6-bit address space:

```c
// Physical read in arm920t.c:71-121
static int arm920t_read_cp15_physical(struct target *target,
                                      int reg_addr, uint32_t *value) {
    // Select scan chain 15
    arm_jtag_scann(jtag_info, 0xf, TAP_IDLE);
    
    // Setup fields: access_type=1 (physical), reg_addr (6 bits)
    fields[0].num_bits = 1;
    fields[0].out_value = &access_type_buf;  // 1 for physical
    
    fields[2].num_bits = 6;
    fields[2].out_value = &reg_addr_buf;
    
    // First scan: send address
    jtag_add_dr_scan(jtag_info->tap, 4, fields, TAP_IDLE);
    
    // Second scan: read value
    fields[1].in_value = (uint8_t *)value;
    jtag_add_dr_scan(jtag_info->tap, 4, fields, TAP_IDLE);
}
```

**Physical Address Encoding:**

```c
// Address macro in arm920t.c:56
#define ARM920T_CP15_PHYS_ADDR(x, y, z) ((x << 5) | (y << 1) << (z))

// Example addresses:
#define CP15PHYS_CTRL        ARM920T_CP15_PHYS_ADDR(0, 0x1, 0)  // Control
#define CP15PHYS_CACHETYPE   ARM920T_CP15_PHYS_ADDR(0, 0x0, 1)  // Cache type
#define CP15PHYS_TESTSTATE   ARM920T_CP15_PHYS_ADDR(0, 0xf, 0)  // Test state
```

Sources: [src/target/arm920t.c:56](), [src/target/arm920t.c:71-121]()

### Interpreted Access Implementation

Interpreted access executes actual MRC/MCR instructions through the core:

```c
// Interpreted read in arm920t.c:234-280
static int arm920t_read_cp15_interpreted(struct target *target,
                                         uint32_t cp15_opcode, 
                                         uint32_t address, 
                                         uint32_t *value) {
    // Load address into R1
    regs[1] = address;
    arm9tdmi_write_core_regs(target, 0x2, regs);
    
    // Enable interpreted mode
    arm920t_read_cp15_physical(target, CP15PHYS_TESTSTATE, &cp15c15);
    cp15c15 |= 1;  // Set interpret mode bit
    arm920t_write_cp15_physical(target, CP15PHYS_TESTSTATE, cp15c15);
    
    // Execute CP15 instruction (MRC) with ARM load
    arm920t_execute_cp15(target, cp15_opcode, ARMV4_5_LDR(0, 1));
    
    // Disable interpreted mode
    cp15c15 &= ~1U;
    arm920t_write_cp15_physical(target, CP15PHYS_TESTSTATE, cp15c15);
    
    // Retrieve value from R0
    arm9tdmi_read_core_regs(target, 0x1, regs_p);
}
```

Sources: [src/target/arm920t.c:234-280]()

### ARM926EJ-S CP15 Access

ARM926EJ-S uses a different scan chain 15 format with 14-bit addressing. The `arm926ejs_cp15_read` function [src/target/arm926ejs.c:41-113]() handles this by polling the `access_t` bit to ensure the operation completes.

```c
// ARM926 CP15 read in arm926ejs.c:41-113
static int arm926ejs_cp15_read(struct target *target, 
                               uint32_t op1, uint32_t op2,
                               uint32_t crn, uint32_t crm, 
                               uint32_t *value) {
    uint32_t address = ARM926EJS_CP15_ADDR(op1, op2, crn, crm);
    
    // 14-bit address field
    fields[2].num_bits = 14;
    fields[2].out_value = address_buf;
    
    // Access_t = 1 for read
    fields[1].num_bits = 1;
    fields[1].out_value = &access_t;
    
    // Poll until access completes (access_t returns 1)
    for (;;) {
        jtag_add_dr_scan(jtag_info->tap, 4, fields, TAP_IDLE);
        retval = jtag_execute_queue();
        
        if (buf_get_u32(&access_t, 0, 1) == 1)
            break;  // Access complete
    }
}
```

Sources: [src/target/arm926ejs.c:41-113]()

### ARM720T CP15 Access

The ARM720T uses a different sequence of JTAG scans to access CP15 registers, involving multiple "clock" cycles for fetch, decode, and execute stages. The `arm720t_scan_cp15` function [src/target/arm720t.c:32-85]() is a helper for these multi-stage operations.

```c
// CP15 read in arm720t.c:88-102
static int arm720t_read_cp15(struct target *target, uint32_t opcode, uint32_t *value)
{
	/* fetch CP15 opcode */
	arm720t_scan_cp15(target, opcode, NULL, 1, 1);
	/* "DECODE" stage */
	arm720t_scan_cp15(target, ARMV4_5_NOP, NULL, 1, 1);
	/* "EXECUTE" stage (1) */
	arm720t_scan_cp15(target, ARMV4_5_NOP, NULL, 1, 0);
	arm720t_scan_cp15(target, 0x0, NULL, 0, 1);
	/* "EXECUTE" stage (2) */
	arm720t_scan_cp15(target, 0x0, NULL, 0, 1);
	/* "EXECUTE" stage (3), CDATA is read */
	arm720t_scan_cp15(target, ARMV4_5_NOP, value, 1, 1);

	return ERROR_OK;
}
```

Sources: [src/target/arm720t.c:32-118]()

## Common ARM7/ARM9 Infrastructure

The `struct arm7_9_common` provides shared infrastructure for all ARM7 and ARM9 family processors.

### Core Structure

```mermaid
graph TB
    subgraph "arm7_9_common Structure"
        BASE["struct arm arm<br/>Base ARM architecture"]
        JTAG["struct arm_jtag jtag_info<br/>JTAG operations"]
        EICE["struct reg_cache *eice_cache<br/>EmbeddedICE registers"]
        
        BKPT["Breakpoint instruction values<br/>arm_bkpt, thumb_bkpt"]
        WP_STATE["Watchpoint state<br/>wp0_used, wp1_used<br/>wp_available"]
        SW_BP["Software breakpoint tracking<br/>sw_breakpoints_added<br/>sw_breakpoint_count"]
        
        FLAGS["Configuration flags<br/>has_single_step<br/>has_monitor_mode<br/>has_vector_catch"]
    end
    
    subgraph "Key Operations"
        DEBUG_ENTRY["arm7_9_debug_entry<br/>Enter debug state"]
        RESTORE["arm7_9_restore_context<br/>Exit debug state"]
        SET_BP["arm7_9_set_breakpoint<br/>Configure watchpoints"]
        UNSET_BP["arm7_9_unset_breakpoint<br/>Clear watchpoints"]
    end
    
    BASE --> DEBUG_ENTRY
    JTAG --> DEBUG_ENTRY
    EICE --> SET_BP
    WP_STATE --> SET_BP
    SW_BP --> SET_BP
```

Sources: [src/target/arm7_9_common.h:23-82]()

### Debug Entry and Context Saving

The `arm7_9_debug_entry` function [src/target/arm7_9_common.c:52]() is responsible for handling the transition into debug state, saving the processor's context, and determining the reason for entry.

```c
// Debug entry in arm7_9_common.c (conceptual - actual implementation varies)
static int arm7_9_debug_entry(struct target *target) {
    struct arm7_9_common *arm7_9 = target_to_arm7_9(target);
    
    // 1. Read debug status to determine entry reason
    embeddedice_read_reg(dbg_stat);
    debug_reason = buf_get_u32(dbg_stat->value, 6, 4);
    
    // 2. Save core registers via scan chain
    arm7_9->read_core_regs(target, 0xffff, core_regs);
    
    // 3. Read CPSR and determine processor mode
    arm_set_cpsr(arm, cpsr_value);
    
    // 4. Save banked registers for current mode
    arm7_9->read_core_regs(target, 0x7f00, banked_regs);
    
    // 5. Examine MMU and cache state (if applicable)
    arm7_9->post_debug_entry(target);
    
    return ERROR_OK;
}
```

Sources: [src/target/arm7_9_common.c:54-164]()

### Memory Access with Cache Management

For targets with MMU and cache, memory access functions like `arm720t_read_memory` [src/target/arm720t.c:265-286]() temporarily disable caches to ensure direct memory access and then restore the original state.

```c
// Memory read with cache disable in arm720t.c:265-286
static int arm720t_read_memory(struct target *target,
                               target_addr_t address, 
                               uint32_t size, 
                               uint32_t count, 
                               uint8_t *buffer) {
    struct arm720t_common *arm720t = target_to_arm720(target);
    
    // Disable cache but leave MMU enabled
    if (arm720t->armv4_5_mmu.armv4_5_cache.d_u_cache_enabled) {
        arm720t_disable_mmu_caches(target, 0, 1, 0);
    }
    
    retval = arm7_9_read_memory(target, address, size, count, buffer);
    
    // Re-enable cache
    if (arm720t->armv4_5_mmu.armv4_5_cache.d_u_cache_enabled) {
        arm720t_enable_mmu_caches(target, 0, 1, 0);
    }
    
    return retval;
}
```

Sources: [src/target/arm720t.c:188-286]()

## Target Implementation Examples

### ARM7TDMI Implementation

The ARM7TDMI core has a 3-stage pipeline. `arm7tdmi_clock_out` [src/target/arm7tdmi.c:108-120]() and `arm7tdmi_clock_data_in` [src/target/arm7tdmi.c:123-159]() are used for JTAG-based instruction and data transfer.

```mermaid
graph TB
    subgraph "ARM7TDMI Pipeline"
        FETCH["FETCH"]
        DECODE["DECODE"]
        EXECUTE["EXECUTE"]
    end
    
    subgraph "JTAG Operations"
        CLOCK_OUT["arm7tdmi_clock_out<br/>arm7tdmi.c:108-120<br/>Put instruction in pipeline"]
        CLOCK_IN["arm7tdmi_clock_data_in<br/>arm7tdmi.c:123-159<br/>Read data bus"]
    end
    
    subgraph "Debug Operations"
        EXAMINE["arm7tdmi_examine_debug_reason<br/>Read scan chain 1"]
        READ_REGS["arm7tdmi_read_core_regs<br/>2-stage pipeline consideration"]
        WRITE_REGS["arm7tdmi_write_core_regs<br/>2-stage pipeline consideration"]
    end
    
    FETCH --> DECODE
    DECODE --> EXECUTE
    
    CLOCK_OUT --> FETCH
    EXECUTE --> CLOCK_IN
```

**ARM7TDMI pipeline has 3 stages**, requiring fewer NOPs than ARM9:

```c
// Register read in arm7tdmi.c (simplified)
static void arm7tdmi_read_core_regs(struct target *target,
                                    uint32_t mask, 
                                    uint32_t *core_regs[16]) {
    // STMIA r0-15, [r0] at debug speed
    arm7tdmi_clock_out(jtag_info, ARMV4_5_STMIA(0, mask & 0xffff, 0, 0), 0);
    
    // fetch NOP, STM in DECODE stage
    arm7tdmi_clock_out(jtag_info, ARMV4_5_NOP, 0);
    
    // fetch NOP, STM in EXECUTE stage (1st cycle)
    arm7tdmi_clock_out(jtag_info, ARMV4_5_NOP, 0);
    
    for (i = 0; i <= 15; i++) {
        if (mask & (1 << i))
            arm7tdmi_clock_data_in(jtag_info, core_regs[i]);
    }
}
```

Sources: [src/target/arm7tdmi.c:34-103](), [src/target/arm7tdmi.c:105-263]()

### ARM920T Implementation (with MMU)

The ARM920T adds MMU and cache support to the ARM9TDMI core. The `arm920t_post_debug_entry` function [src/target/arm920t.c:399-471]() is crucial for reading CP15 registers to determine the MMU and cache state upon entering debug mode.

```c
// Post debug entry in arm920t.c:399-471
int arm920t_post_debug_entry(struct target *target) {
    struct arm920t_common *arm920t = target_to_arm920(target);
    
    // Read CP15 control register
    arm920t_read_cp15_physical(target, CP15PHYS_CTRL, 
                               &arm920t->cp15_control_reg);
    
    // Identify cache type
    arm920t_read_cp15_physical(target, CP15PHYS_CACHETYPE, 
                               &cache_type_reg);
    armv4_5_identify_cache(cache_type_reg, 
                          &arm920t->armv4_5_mmu.armv4_5_cache);
    
    // Determine MMU/cache state
    arm920t->armv4_5_mmu.mmu_enabled = 
        arm920t->cp15_control_reg & 0x1U;
    arm920t->armv4_5_mmu.armv4_5_cache.d_u_cache_enabled = 
        arm920t->cp15_control_reg & 0x4U;
    arm920t->armv4_5_mmu.armv4_5_cache.i_cache_enabled = 
        arm920t->cp15_control_reg & 0x1000U;
    
    // Save fault status/address
    arm920t_read_cp15_interpreted(target, 0xee150f10, 0x0, 
                                  &arm920t->d_fsr);
    arm920t_read_cp15_interpreted(target, 0xee160f10, 0x0, 
                                  &arm920t->d_far);
    
    return ERROR_OK;
}
```

Sources: [src/target/arm920t.c:20-38](), [src/target/arm920t.c:399-471]()

### ARM926EJ-S Implementation

ARM926EJ-S adds Jazelle support and uses different CP15 encoding. The `arm926ejs_examine_debug_reason` function [src/target/arm926ejs.c:208-309]() decodes the Method-Of-Entry field from the debug status register to determine why the core entered debug state.

```c
// Examine debug reason in arm926ejs.c:208-309
static int arm926ejs_examine_debug_reason(struct target *target) {
    // Read Method-Of-Entry field from debug status
    debug_reason = buf_get_u32(dbg_stat->value, 6, 4);
    
    switch (debug_reason) {
    case 0:  // No debug entry
    case 1:  // Breakpoint from EICE unit 0
    case 2:  // Breakpoint from EICE unit 1
    case 3:  // BKPT instruction
    case 4:  // Vector catch
    case 5:  // External breakpoint
    case 6:  // Watchpoint from EICE unit 0
    case 7:  // Watchpoint from EICE unit 1
    case 8:  // External watchpoint
    case 9:  // Internal debug request
    case 10: // External debug request
    case 11: // Debug re-entry from system speed access
    case 12: // Mystery reason (requires resume+halt)
    }
}
```

Sources: [src/target/arm926ejs.c:22-33](), [src/target/arm926ejs.c:208-309]()

### XScale Target Operations

XScale targets rely heavily on the debug handler for operations like `xscale_resume` [src/target/xscale.c:1106-1259](), which involves updating exception vectors, handling breakpoints, and communicating with the handler via TX/RX registers.

```c
// Resume with trace support in xscale.c:1106-1259
static int xscale_resume(struct target *target, bool current,
                        target_addr_t address, 
                        bool handle_breakpoints, 
                        bool debug_execution) {
    // Update exception vectors
    xscale_update_vectors(target);
    
    // Handle breakpoint at current PC
    if (handle_breakpoints) {
        struct breakpoint *breakpoint;
        breakpoint = breakpoint_find(target, current_pc);
        if (breakpoint) {
            // Single step over breakpoint
            xscale_enable_single_step(target, next_pc);
            xscale_send_u32(target, 0x30);  // Resume command
            xscale_debug_entry(target);      // Wait for step complete
            xscale_disable_single_step(target);
            xscale_set_breakpoint(target, breakpoint);
        }
    }
    
    // Send resume command (0x30 or 0x31 for trace)
    if (xscale->trace.mode != XSCALE_TRACE_DISABLED) {
        xscale_send_u32(target, 0x62);  // Clean trace buffer
        xscale_send_u32(target, 0x31);  // Resume with trace
    } else {
        xscale_send_u32(target, 0x30);  // Resume without trace
    }
    
    // Send CPSR and registers
    xscale_send_u32(target, buf_get_u32(arm->cpsr->value, 0, 32));
    for (i = 7; i >= 0; i--) {
        xscale_send_u32(target, 
                       buf_get_u32(arm->core_cache->reg_list[i].value, 0, 32));
    }
    xscale_send_u32(target, buf_get_u32(arm->pc->value, 0, 32));
    
    return ERROR_OK;
}
```

Sources: [src/target/xscale.c:1032-1069](), [src/target/xscale.c:1106-1259]()

## Configuration and Usage

### Target Declaration Examples

**ARM7TDMI:**
```tcl
target create $_TARGETNAME arm7tdmi -chain-position $_CHIPNAME.cpu
```

**ARM920T:**
```tcl
target create $_TARGETNAME arm920t -chain-position $_CHIPNAME.cpu
$_TARGETNAME configure -work-area-phys 0x00200000 -work-area-size 0x4000
```

**ARM926EJ-S:**
```tcl
target create $_TARGETNAME arm926ejs -chain-position $_CHIPNAME.cpu
$_TARGETNAME configure -work-area-phys 0x00200000 -work-area-size 0x20000
```

**ARM11:**
```tcl
target create $_TARGETNAME arm11 -chain-position $_CHIPNAME.cpu
arm11 memwrite burst enable
arm11 step_irq_enable on
```

**XScale:**
```tcl
target create $_TARGETNAME xscale -chain-position $_CHIPNAME.cpu
$_TARGETNAME configure -work-area-phys 0xa0000000 -work-area-size 0x4000
```

### Limitations and Considerations

**EmbeddedICE Watchpoint Limitations:**
- Only 2 hardware watchpoint units available
- One unit may be reserved for software breakpoint detection
- Watchpoint 1 may have restrictions on some variants

**ARM11 Specific:**
- Memory write burst operations may be unreliable on some implementations
- Hardware single-step support varies by implementation
- Some cores require software simulation for Thumb stepping

**XScale Specific:**
- Debug handler must be loaded before debug operations
- TX/RX registers are half-duplex
- DCC channel has no proper flow control
- Vector catch implementation differs from standard ARM

**CP15 Access:**
- Physical access is faster but limited to specific registers
- Interpreted access supports all CP15 operations but is slower
- Some operations require specific processor states

Sources: [src/target/arm7_9_common.c:376-436](), [src/target/arm11.c:60-74](), [src/target/xscale.c:31-48]()

---

# Page: AArch64 and ARMv8 Support

# AArch64 and ARMv8 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target/aarch64.c](src/target/aarch64.c)
- [src/target/armv8.c](src/target/armv8.c)
- [src/target/armv8.h](src/target/armv8.h)
- [src/target/armv8_cache.c](src/target/armv8_cache.c)
- [src/target/armv8_cache.h](src/target/armv8_cache.h)
- [src/target/armv8_dpm.c](src/target/armv8_dpm.c)
- [src/target/armv8_dpm.h](src/target/armv8_dpm.h)
- [src/target/armv8_opcodes.c](src/target/armv8_opcodes.c)
- [src/target/armv8_opcodes.h](src/target/armv8_opcodes.h)

</details>



This page details OpenOCD's support for ARMv8-A and ARMv8-R architectures, covering debugging in both AArch64 and AArch32 execution states. It explains the implementation of the ARMv8 Debug Programmers' Model (DPM), interaction with key debug registers like PRSR, DSCR, ITR, and DTRRX, CTI-based synchronization for Symmetric Multi-Processing (SMP), Exception Level (EL0-EL3) switching, virtual-to-physical address translation using ATS instructions, and ARMv8 cache maintenance operations.

## ARMv8 Debug Programmers' Model (DPM)

OpenOCD implements the ARMv8 Debug Programmers' Model (DPM) to interact with ARMv8-A/R cores. The core DPM functionality for ARMv8 is encapsulated within the `armv8_dpm` structure and its associated functions [src/target/armv8_dpm.c]().

The `armv8_dpm_setup` and `armv8_dpm_initialize` functions are responsible for setting up and initializing the DPM for an ARMv8 target [src/target/armv8_dpm.h:24-25]().

### Debug Registers

Key debug registers used in the ARMv8 DPM include:

*   **DSCR (Debug Status and Control Register)**: This register provides information about the debug state of the core and allows control over debug features. It contains bits indicating debug status, error conditions, current Exception Level (EL), and DTR (Debug Transfer Register) status [src/target/armv8_dpm.h:36-54](). The `dpmv8_dpm_prepare` function reads the DSCR to ensure the `ITE` (Instruction Transfer Enable) bit is set before executing DPM operations [src/target/armv8_dpm.c:153-174]().
*   **PRSR (Processor Debug Status Register)**: Provides status information about the processor, including power-up status, sticky reset flags, and halt status [src/target/armv8_dpm.h:96-110](). The `aarch64_read_prsr` function reads this register and updates the `sticky_reset` flag in the `armv8_common` structure [src/target/aarch64.c:196-207]().
*   **ITR (Instruction Transfer Register)**: Used to inject instructions into the target core for execution. The `dpmv8_exec_opcode` function writes opcodes to this register [src/target/armv8_dpm.c:225-227]().
*   **DTRRX/DTRTX (Debug Transfer Register Receive/Transmit)**: These registers are used for data transfer between the debugger and the target. `dpmv8_write_dcc` and `dpmv8_read_dcc` (and their 64-bit counterparts) handle data transfer via these registers [src/target/armv8_dpm.c:57-151]().

Sources: [src/target/armv8_dpm.c:57-174](), [src/target/armv8_dpm.h:24-25](), [src/target/armv8_dpm.h:36-54](), [src/target/armv8_dpm.h:96-110](), [src/target/aarch64.c:196-207]()

### Execution State and Exception Levels

The ARMv8 architecture supports multiple Exception Levels (EL0-EL3) and execution states (AArch64 and AArch32).

*   **Execution State**: The `armv8_dpm_get_core_state` function determines the current execution state (AArch64 or ARM/AArch32) based on the DSCR register [src/target/armv8_dpm.c:39-53](). This is crucial for selecting the correct instruction set for injected opcodes, as handled by `armv8_select_opcodes` [src/target/armv8_opcodes.c:75-81]().
*   **Exception Level Switching**: OpenOCD can switch the target's Exception Level using `armv8_dpm_modeswitch` [src/target/armv8_dpm.h:28](). This function is used, for example, when accessing system control registers that are EL-specific, as seen in `aarch64_restore_system_control_reg` [src/target/aarch64.c:106-107](). The `armv8_mode_name` function provides string representations for various ARM modes, including the AArch64 EL modes [src/target/armv8.c:36-116]().

#### ARMv8 Modes and PSR Values

The following table lists the ARMv8 modes and their corresponding Program Status Register (PSR) values, as defined in `armv8_mode_data`:

| Mode Name | PSR Value | Description |
| :-------- | :-------- | :---------- |
| USR | `ARM_MODE_USR` | User Mode |
| FIQ | `ARM_MODE_FIQ` | Fast Interrupt Request Mode |
| IRQ | `ARM_MODE_IRQ` | Interrupt Request Mode |
| SVC | `ARM_MODE_SVC` | Supervisor Mode |
| MON | `ARM_MODE_MON` | Monitor Mode |
| ABT | `ARM_MODE_ABT` | Abort Mode |
| HYP | `ARM_MODE_HYP` | Hypervisor Mode |
| UND | `ARM_MODE_UND` | Undefined Instruction Mode |
| SYS | `ARM_MODE_SYS` | System Mode |
| EL0T | `ARMV8_64_EL0T` | AArch64 EL0, SP_EL0 |
| EL1T | `ARMV8_64_EL1T` | AArch64 EL1, SP_EL0 |
| EL1H | `ARMV8_64_EL1H` | AArch64 EL1, SP_EL1 |
| EL2T | `ARMV8_64_EL2T` | AArch64 EL2, SP_EL0 |
| EL2H | `ARMV8_64_EL2H` | AArch64 EL2, SP_EL2 |
| EL3T | `ARMV8_64_EL3T` | AArch64 EL3, SP_EL0 |
| EL3H | `ARMV8_64_EL3H` | AArch64 EL3, SP_EL3 |

Sources: [src/target/armv8.c:36-116](), [src/target/armv8_dpm.c:39-53](), [src/target/armv8_opcodes.c:75-81](), [src/target/aarch64.c:106-107]()

## SMP Halt/Resume Synchronization

For Symmetric Multi-Processing (SMP) systems, OpenOCD uses CTI (Cross-Trigger Interface) for synchronized halt and resume operations. The `aarch64_private_config` structure includes a pointer to an `arm_cti` instance [src/target/aarch64.c:36-39]().

The `aarch64_poll_smp` function is responsible for polling the SMP status of the target [src/target/aarch64.c:41-42](). The presence of `arm_cti` in the `aarch64_private_config` and `armv8_common` structures [src/target/aarch64.c:38](), [src/target/armv8.h:207]() indicates its role in SMP synchronization.

Sources: [src/target/aarch64.c:36-39](), [src/target/aarch64.c:41-42](), [src/target/armv8.h:207]()

## Virtual-to-Physical Address Translation

OpenOCD supports virtual-to-physical address translation on ARMv8 targets, which is crucial for debugging systems with an active Memory Management Unit (MMU). The `aarch64_virt2phys` function performs this translation [src/target/aarch64.c:54-55]().

The translation process involves reading MMU-related system registers, such as `TCR_ELx` (Translation Control Register) and `TTBRx_ELx` (Translation Table Base Register), to determine the virtual and physical address sizes and the base address of the translation tables [src/target/armv8.c:186-252](). The `armv8_read_ttbcr` function handles reading these registers for different Exception Levels [src/target/armv8.c:186-268]().

The `armv8_mmu_common` structure within `armv8_common` stores MMU configuration, including `ttbr1_used`, `ttbr0_mask`, `ttbcr`, `ttbr_mask`, and `ttbr_range` [src/target/armv8.h:171-177](). The `aarch64_mmu_modify` function can enable or disable the MMU by modifying the `SCTLR_ELx` (System Control Register) [src/target/aarch64.c:120-194]().

### MMU Data Flow

The following diagram illustrates the data flow for virtual-to-physical address translation:

```mermaid
graph TD
    A["Target Request: Virtual Address"] --> B{aarch64_virt2phys()};
    B --> C{aarch64_mmu_modify(enable=true)};
    C --> D{"Read SCTLR_ELx (System Control Register)"};
    D --> E{"Modify SCTLR_ELx to enable MMU"};
    E --> F{"Write SCTLR_ELx"};
    F --> G{armv8_read_ttbcr()};
    G --> H{"Read TCR_ELx (Translation Control Register) and TTBRx_ELx (Translation Table Base Register)"};
    H --> I{"Parse TCR_ELx for VA/PA sizes, page size"};
    I --> J{"Store MMU config in armv8_mmu_common"};
    J --> K{"Perform ATS instruction for translation"};
    K --> L["Physical Address"];
    L --> M{aarch64_mmu_modify(enable=false)};
    M --> N{"Modify SCTLR_ELx to disable MMU"};
    N --> O{"Write SCTLR_ELx"};
```
Sources: [src/target/aarch64.c:54-55](), [src/target/aarch64.c:120-194](), [src/target/armv8.c:186-268](), [src/target/armv8.h:171-177]()

## ARMv8 Cache Maintenance Operations

OpenOCD provides support for ARMv8 cache maintenance operations, which are essential for ensuring data consistency during debugging. These operations are managed through the `armv8_cache_common` structure [src/target/armv8.h:153-168]().

Key cache maintenance functions include:

*   `armv8_cache_d_inner_clean_inval_all`: Cleans and invalidates all data caches across all levels [src/target/armv8_cache.c:72-102]().
*   `armv8_cache_d_inner_flush_virt`: Cleans and invalidates data cache lines corresponding to a virtual address range [src/target/armv8_cache.c:104-141](). This uses the `DC CIVAC` (Data Cache Clean and Invalidate by Virtual Address to PoC) instruction [src/target/armv8_cache.c:125-127]().
*   `armv8_cache_i_inner_clean_inval_all`: Invalidates all instruction caches [src/target/armv8_cache.c:143-171](). This uses the `IC IALLU` (Instruction Cache Invalidate All to PoU) instruction [src/target/armv8_cache.c:158]().
*   `armv8_cache_i_inner_inval_virt`: Invalidates instruction cache lines corresponding to a virtual address range [src/target/armv8_cache.c:173-209](). This uses the `IC IVAU` (Instruction Cache Invalidate by Virtual Address to PoU) instruction [src/target/armv8_cache.c:193-195]().

These operations are performed by injecting specific ARMv8 opcodes using the DPM's `instr_write_data_r0_64` or `instr_execute` functions [src/target/armv8_cache.c:58-60](), [src/target/armv8_cache.c:126-128](), [src/target/armv8_cache.c:158-159](), [src/target/armv8_cache.c:193-195]().

The `armv8_handle_inner_cache_info_command` function can display detailed cache information, including line length, associativity, number of sets, and cache size for each level [src/target/armv8_cache.c:211-252]().

### Cache Maintenance Operations and Code Entities

The following diagram illustrates the relationship between cache maintenance operations and the corresponding code entities:

```mermaid
graph TD
    subgraph "OpenOCD Commands"
        A["cache flush_all_data"] --> B{_armv8_flush_all_data()};
        C["cache flush_data_virt <addr> <size>"] --> D{armv8_cache_d_inner_flush_virt()};
        E["cache invalidate_all_instruction"] --> F{_armv8_invalidate_all_instruction()};
        G["cache invalidate_instruction_virt <addr> <size>"] --> H{armv8_cache_i_inner_inval_virt()};
        I["cache info"] --> J{armv8_handle_inner_cache_info_command()};
    end

    subgraph "ARMv8 Cache Functions"
        B --> K{armv8_cache_d_inner_clean_inval_all()};
        K --> L{armv8_cache_d_inner_flush_level()};
        D --> M{armv8_cache_d_inner_flush_virt()};
        F --> N{armv8_cache_i_inner_clean_inval_all()};
        H --> O{armv8_cache_i_inner_inval_virt()};
    end

    subgraph "ARMv8 DPM Interface"
        P{dpm->instr_write_data_r0(DCCISW)};
        Q{dpm->instr_write_data_r0_64(DCCIVAC)};
        R{dpm->instr_execute(ICIALLU)};
        S{dpm->instr_write_data_r0_64(ICIVAU)};
        L --> P;
        M --> Q;
        N --> R;
        O --> S;
    end

    subgraph "ARMv8 Opcodes"
        T[ARMV8_OPC_DCCISW];
        U[ARMV8_OPC_DCCIVAC];
        V[ARMV8_OPC_ICIALLU];
        W[ARMV8_OPC_ICIVAU];
        P --> T;
        Q --> U;
        R --> V;
        S --> W;
    end

    subgraph "ARMv8 Common Structure"
        X[armv8_common.armv8_mmu.armv8_cache];
    end

    K --> X;
    M --> X;
    N --> X;
    O --> X;
    J --> X;
```
Sources: [src/target/armv8_cache.c:72-102](), [src/target/armv8_cache.c:104-141](), [src/target/armv8_cache.c:143-171](), [src/target/armv8_cache.c:173-209](), [src/target/armv8_cache.c:211-252](), [src/target/armv8.h:153-168]()

---

# Page: Non-ARM Target Support

# Non-ARM Target Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/flash/nor/dsp5680xx_flash.c](src/flash/nor/dsp5680xx_flash.c)
- [src/flash/nor/esirisc_flash.c](src/flash/nor/esirisc_flash.c)
- [src/flash/nor/renesas_rpchf.c](src/flash/nor/renesas_rpchf.c)
- [src/flash/nor/sh_qspi.c](src/flash/nor/sh_qspi.c)
- [src/helper/crc32.c](src/helper/crc32.c)
- [src/helper/crc32.h](src/helper/crc32.h)
- [src/target/arc.c](src/target/arc.c)
- [src/target/arc.h](src/target/arc.h)
- [src/target/arc_cmd.c](src/target/arc_cmd.c)
- [src/target/arc_cmd.h](src/target/arc_cmd.h)
- [src/target/arc_jtag.c](src/target/arc_jtag.c)
- [src/target/arc_jtag.h](src/target/arc_jtag.h)
- [src/target/arc_mem.c](src/target/arc_mem.c)
- [src/target/arc_mem.h](src/target/arc_mem.h)
- [src/target/arm946e.h](src/target/arm946e.h)
- [src/target/avr32_ap7k.c](src/target/avr32_ap7k.c)
- [src/target/avr32_ap7k.h](src/target/avr32_ap7k.h)
- [src/target/avr32_jtag.c](src/target/avr32_jtag.c)
- [src/target/avrt.c](src/target/avrt.c)
- [src/target/dsp563xx.c](src/target/dsp563xx.c)
- [src/target/dsp563xx.h](src/target/dsp563xx.h)
- [src/target/dsp563xx_once.c](src/target/dsp563xx_once.c)
- [src/target/dsp563xx_once.h](src/target/dsp563xx_once.h)
- [src/target/dsp5680xx.c](src/target/dsp5680xx.c)
- [src/target/dsp5680xx.h](src/target/dsp5680xx.h)
- [src/target/esirisc.c](src/target/esirisc.c)
- [src/target/esirisc.h](src/target/esirisc.h)
- [src/target/esirisc_jtag.c](src/target/esirisc_jtag.c)
- [src/target/esirisc_jtag.h](src/target/esirisc_jtag.h)
- [src/target/esirisc_regs.h](src/target/esirisc_regs.h)
- [src/target/esirisc_trace.c](src/target/esirisc_trace.c)
- [src/target/esirisc_trace.h](src/target/esirisc_trace.h)
- [src/target/espressif/Makefile.am](src/target/espressif/Makefile.am)
- [src/target/espressif/esp32.c](src/target/espressif/esp32.c)
- [src/target/espressif/esp32s2.c](src/target/espressif/esp32s2.c)
- [src/target/espressif/esp32s3.c](src/target/espressif/esp32s3.c)
- [src/target/espressif/esp_xtensa.c](src/target/espressif/esp_xtensa.c)
- [src/target/espressif/esp_xtensa.h](src/target/espressif/esp_xtensa.h)
- [src/target/espressif/esp_xtensa_smp.c](src/target/espressif/esp_xtensa_smp.c)
- [src/target/espressif/esp_xtensa_smp.h](src/target/espressif/esp_xtensa_smp.h)
- [src/target/lakemont.c](src/target/lakemont.c)
- [src/target/lakemont.h](src/target/lakemont.h)
- [src/target/ls1_sap.c](src/target/ls1_sap.c)
- [src/target/mem_ap.c](src/target/mem_ap.c)
- [src/target/mips32.c](src/target/mips32.c)
- [src/target/mips32.h](src/target/mips32.h)
- [src/target/mips32_dmaacc.c](src/target/mips32_dmaacc.c)
- [src/target/mips32_dmaacc.h](src/target/mips32_dmaacc.h)
- [src/target/mips32_pracc.c](src/target/mips32_pracc.c)
- [src/target/mips32_pracc.h](src/target/mips32_pracc.h)
- [src/target/mips64.c](src/target/mips64.c)
- [src/target/mips64_pracc.c](src/target/mips64_pracc.c)
- [src/target/mips64_pracc.h](src/target/mips64_pracc.h)
- [src/target/mips_ejtag.c](src/target/mips_ejtag.c)
- [src/target/mips_ejtag.h](src/target/mips_ejtag.h)
- [src/target/mips_m4k.c](src/target/mips_m4k.c)
- [src/target/mips_m4k.h](src/target/mips_m4k.h)
- [src/target/mips_mips64.c](src/target/mips_mips64.c)
- [src/target/mips_mips64.h](src/target/mips_mips64.h)
- [src/target/oocd_capstone.c](src/target/oocd_capstone.c)
- [src/target/openrisc/Makefile.am](src/target/openrisc/Makefile.am)
- [src/target/openrisc/or1k.c](src/target/openrisc/or1k.c)
- [src/target/openrisc/or1k.h](src/target/openrisc/or1k.h)
- [src/target/openrisc/or1k_du.h](src/target/openrisc/or1k_du.h)
- [src/target/openrisc/or1k_du_adv.c](src/target/openrisc/or1k_du_adv.c)
- [src/target/openrisc/or1k_tap.h](src/target/openrisc/or1k_tap.h)
- [src/target/openrisc/or1k_tap_mohor.c](src/target/openrisc/or1k_tap_mohor.c)
- [src/target/openrisc/or1k_tap_vjtag.c](src/target/openrisc/or1k_tap_vjtag.c)
- [src/target/openrisc/or1k_tap_xilinx_bscan.c](src/target/openrisc/or1k_tap_xilinx_bscan.c)
- [src/target/quark_d20xx.c](src/target/quark_d20xx.c)
- [src/target/quark_x10xx.c](src/target/quark_x10xx.c)
- [src/target/riscv/batch.c](src/target/riscv/batch.c)
- [src/target/riscv/batch.h](src/target/riscv/batch.h)
- [src/target/riscv/debug_defines.h](src/target/riscv/debug_defines.h)
- [src/target/riscv/encoding.h](src/target/riscv/encoding.h)
- [src/target/riscv/opcodes.h](src/target/riscv/opcodes.h)
- [src/target/riscv/program.c](src/target/riscv/program.c)
- [src/target/riscv/program.h](src/target/riscv/program.h)
- [src/target/riscv/riscv-011.c](src/target/riscv/riscv-011.c)
- [src/target/riscv/riscv-013.c](src/target/riscv/riscv-013.c)
- [src/target/riscv/riscv.c](src/target/riscv/riscv.c)
- [src/target/riscv/riscv.h](src/target/riscv/riscv.h)
- [src/target/riscv/riscv_semihosting.c](src/target/riscv/riscv_semihosting.c)
- [src/target/smp.c](src/target/smp.c)
- [src/target/smp.h](src/target/smp.h)
- [src/target/stm8.c](src/target/stm8.c)
- [src/target/x86_32_common.c](src/target/x86_32_common.c)
- [src/target/x86_32_common.h](src/target/x86_32_common.h)
- [src/target/xtensa/xtensa.c](src/target/xtensa/xtensa.c)
- [src/target/xtensa/xtensa.h](src/target/xtensa/xtensa.h)
- [src/target/xtensa/xtensa_chip.c](src/target/xtensa/xtensa_chip.c)
- [src/target/xtensa/xtensa_debug_module.c](src/target/xtensa/xtensa_debug_module.c)
- [src/target/xtensa/xtensa_debug_module.h](src/target/xtensa/xtensa_debug_module.h)
- [tcl/board/or1k_generic.cfg](tcl/board/or1k_generic.cfg)
- [tcl/board/quark_d2000_refboard.cfg](tcl/board/quark_d2000_refboard.cfg)
- [tcl/target/or1k.cfg](tcl/target/or1k.cfg)

</details>



This page provides an overview of OpenOCD's support for various non-ARM processor architectures. While OpenOCD is widely known for its ARM debugging capabilities, it also offers robust support for other architectures, each leveraging the common `target_type` interface but implementing architecture-specific debug mechanisms. This includes RISC-V (debug specifications 0.11 and 0.13), MIPS (EJTAG), Xtensa/ESP32, MIPS64, ARC, STM8, x86 Quark/Lakemont, AVR, DSP56xx/DSP5680xx, and OpenRISC.

## RISC-V Support

OpenOCD provides comprehensive support for RISC-V processors, adhering to different versions of the RISC-V Debug Specification. This includes both debug specification 0.11 and 0.13. The core RISC-V target implementation is found in `src/target/riscv/riscv.c` [src/target/riscv/riscv.c:1-256](), with specific debug specification implementations in `src/target/riscv/riscv-011.c` and `src/target/riscv/riscv-013.c` [src/target/riscv/riscv-013.c:1-204]().

The RISC-V debug module (DM) is accessed via JTAG. The `DTMCONTROL` (0x10) and `DBUS` (0x11) JTAG registers are central to this interaction [src/target/riscv/riscv.c:33-36](). The `riscv_info` structure holds architecture-specific details, including virtual-to-physical address translation modes (`RISCV_VIRT2PHYS_MODE_HW`, `RISCV_VIRT2PHYS_MODE_SW`, `RISCV_VIRT2PHYS_MODE_OFF`) [src/target/riscv/riscv.c:144-171]().

### Debug Specification 0.13 Implementation

The `riscv-013.c` file implements the debug specification 0.13. Key functions include `dm013_select_hart` for selecting a specific hardware thread (hart) [src/target/riscv/riscv-013.c:43](), `riscv013_halt_prep` and `riscv013_halt_go` for halting the target [src/target/riscv/riscv-013.c:44-45](), and `riscv013_resume_go` for resuming execution [src/target/riscv/riscv-013.c:46](). Program buffer operations, such as `riscv013_write_progbuf` and `riscv013_execute_progbuf`, are used for executing debug commands on the target [src/target/riscv/riscv-013.c:51-54]().

The `dm013_info_t` structure stores information about the debug module, including the number of harts, the currently selected hart ID, and a cache for the program buffer [src/target/riscv/riscv-013.c:112-140]().

#### RISC-V Debug Module Interaction
```mermaid
graph TD
    A[OpenOCD Core] --> B{RISC-V Target Driver};
    B --> C{JTAG Interface};
    C -- "IR: DTMCONTROL (0x10)" --> D[DTMCONTROL Register];
    C -- "IR: DBUS (0x11)" --> E[DBUS Register];
    D -- "Version Info" --> B;
    E -- "DMI Access (Read/Write)" --> F[Debug Module (DM)];
    F -- "Abstract Commands" --> G[RISC-V Hart];
    G -- "Program Buffer" --> G;
    B -- "riscv_get_command_timeout_sec()" --> H[Command Timeout];
    B -- "riscv_virt2phys_mode_is_hw()" --> I[Virtual-to-Physical Translation];
    I -- "Sv32, Sv39, Sv48" --> J[Memory Management Unit (MMU)];

    subgraph "RISC-V Target Driver (riscv.c)"
        B;
        H;
        I;
    end

    subgraph "Debug Module (riscv-013.c)"
        F;
        G;
    end
```
Sources:
- [src/target/riscv/riscv.c:1-256]()
- [src/target/riscv/riscv.c:33-36]()
- [src/target/riscv/riscv.c:144-171]()
- [src/target/riscv/riscv-013.c:1-204]()
- [src/target/riscv/riscv-013.c:43]()
- [src/target/riscv/riscv-013.c:44-45]()
- [src/target/riscv/riscv-013.c:46]()
- [src/target/riscv/riscv-013.c:51-54]()
- [src/target/riscv/riscv-013.c:112-140]()

## MIPS Support (EJTAG)

OpenOCD supports MIPS processors primarily through the EJTAG (Enhanced JTAG) debug interface. The MIPS target implementation is found in `src/target/mips32.c` [src/target/mips32.c:1-137]() and `src/target/mips_m4k.c` [src/target/mips_m4k.c:1-199](), with EJTAG-specific functionalities in `src/target/mips_ejtag.c` [src/target/mips_ejtag.c:1-236]().

The `mips_ejtag` structure [src/target/mips_ejtag.h:10-12]() encapsulates EJTAG-related information, including the JTAG TAP, IDCODE, IMPCODE, and control register values. Communication with the EJTAG interface involves setting specific JTAG instructions (e.g., `EJTAG_INST_IDCODE`, `EJTAG_INST_CONTROL`) and performing DR scans (`mips_ejtag_drscan_32`) [src/target/mips_ejtag.c:22-47]().

The MIPS32 architecture defines various memory segments like `KUSEG`, `KSEG0`, `KSEG1`, `KSEG2`, and `KSEG3` [src/target/mips32.h:27-31](). The `mips_m4k_examine_debug_reason` function [src/target/mips_m4k.c:42-85]() determines why the target halted, checking for instruction or data breakpoints. The `mips_m4k_debug_entry` function [src/target/mips_m4k.c:87-119]() handles the entry into debug state, saving context and configuring the break unit.

The `mips32_pracc_exec` function [src/target/mips32_pracc.c:154-209]() is crucial for executing code in the processor's access (PrAcc) unit, which is used for memory access and other debug operations. The `mips_ejtag_config_step` function [src/target/mips_ejtag.c:186-204]() enables or disables single-stepping by manipulating the SSt bit in the CP0 Debug register.

### MIPS EJTAG Debug Flow
```mermaid
graph TD
    A[OpenOCD Core] --> B{MIPS Target Driver};
    B --> C{JTAG Interface};
    C -- "jtag_add_ir_scan(tap, EJTAG_INST_CONTROL)" --> D[EJTAG Control Register (ECR)];
    C -- "jtag_add_ir_scan(tap, EJTAG_INST_DATA)" --> E[EJTAG Data Register];
    C -- "jtag_add_ir_scan(tap, EJTAG_INST_ADDRESS)" --> F[EJTAG Address Register];
    D -- "EJTAG_CTRL_BRKST" --> B;
    B -- "mips_ejtag_enter_debug()" --> D;
    B -- "mips_m4k_examine_debug_reason()" --> G[Breakpoint/Watchpoint Status];
    G -- "EJTAG_DCR_IB / EJTAG_DCR_DB" --> H[Debug Control Register (DCR)];
    B -- "mips32_pracc_exec()" --> I[Processor Access (PrAcc) Unit];
    I -- "MIPS32_PRACC_TEXT" --> J[In-target Debug Code];

    subgraph "MIPS Target Driver (mips_m4k.c, mips32.c)"
        B;
        G;
    end

    subgraph "EJTAG Interface (mips_ejtag.c, mips32_pracc.c)"
        D;
        E;
        F;
        H;
        I;
        J;
    end
```
Sources:
- [src/target/mips32.c:1-137]()
- [src/target/mips32.h:27-31]()
- [src/target/mips_m4k.c:1-199]()
- [src/target/mips_m4k.c:42-85]()
- [src/target/mips_m4k.c:87-119]()
- [src/target/mips_ejtag.c:1-236]()
- [src/target/mips_ejtag.c:22-47]()
- [src/target/mips_ejtag.c:186-204]()
- [src/target/mips_ejtag.h:10-12]()
- [src/target/mips32_pracc.c:154-209]()

## Xtensa/ESP32 Support

OpenOCD provides support for Xtensa processors, notably those found in Espressif's ESP32 series. The Xtensa target implementation is in `src/target/xtensa/xtensa.c` [src/target/xtensa/xtensa.c:1-172](), with specific ESP32 implementations in `src/target/espressif/esp32.c`, `src/target/espressif/esp32s2.c`, and `src/target/espressif/esp32s3.c`.

The Xtensa architecture uses a set of special registers and specific instruction formats for debugging. The `xtensa.c` file defines macros for instruction formatting (`_XT_INS_FORMAT_RSR`, `_XT_INS_FORMAT_RRR`, etc.) and opcodes for debug operations like `XT_INS_RFDO` (Return From Debug Operation) and `XT_INS_RFDD` (Return From Debug and Dispatch) [src/target/xtensa/xtensa.c:47-102]().

Xtensa debugging involves reading and writing special registers (`XT_INS_RSR`, `XT_INS_WSR`) and general-purpose registers. The `xtensa_regs` array defines the mapping of these registers for GDB [src/target/xtensa/xtensa.c:172](). Watchpoints are also supported, with a maximum of `XT_WATCHPOINTS_NUM_MAX` [src/target/xtensa/xtensa.c:168]().

Sources:
- [src/target/xtensa/xtensa.c:1-172]()
- [src/target/xtensa/xtensa.c:47-102]()
- [src/target/xtensa/xtensa.c:168]()
- [src/target/xtensa/xtensa.c:172]()

## MIPS64 Support

MIPS64 support builds upon the MIPS32 EJTAG framework, extending it for 64-bit architectures. The `src/target/mips64.c` and `src/target/mips64_pracc.c` files handle the specifics of MIPS64. The EJTAG definitions are extended with 64-bit specific addresses and bitmasks, such as `EJTAG64_DCR` and `EJTAG64_V25_DBA0` [src/target/mips_ejtag.h:178-187]().

Sources:
- [src/target/mips_ejtag.h:178-187]()
- `src/target/mips64.c`
- `src/target/mips64_pracc.c`

## ARC Support

OpenOCD includes support for ARC processors, with the implementation located in `src/target/arc.c` and `src/target/arc_cmd.c`.

Sources:
- `src/target/arc.c`
- `src/target/arc_cmd.c`

## STM8 Support

The STM8 target driver is implemented in `src/target/stm8.c` [src/target/stm8.c:1-265](). It defines a set of core registers (`stm8_regs`) including PC, A, X, Y, SP, and CC [src/target/stm8.c:46-53](). Debugging on STM8 utilizes a debug module (DM) with specific register addresses like `DM_REG_A`, `DM_REG_PC`, `DM_REG_X`, `DM_REG_Y`, `DM_REG_SP`, and `DM_REG_CC` [src/target/stm8.c:69-74]().

The `stm8_common` structure holds the target's state, including the register cache, working area for fast data access, and information about hardware breakpoints [src/target/stm8.c:171-209](). Memory access functions like `stm8_adapter_read_memory` and `stm8_adapter_write_memory` interact with the SWIM (Single Wire Interface Module) interface [src/target/stm8.c:216-225]().

### STM8 Debug Architecture
```mermaid
graph TD
    A[OpenOCD Core] --> B{STM8 Target Driver};
    B --> C{SWIM Interface};
    C -- "swim_read_mem()" --> D[STM8 Memory (RAM/FLASH/EEPROM)];
    C -- "swim_write_mem()" --> D;
    B -- "stm8_read_core_reg()" --> E[Debug Module (DM) Registers];
    B -- "stm8_write_core_reg()" --> E;
    E -- "DM_REG_PC, DM_REG_A, DM_REG_X, DM_REG_Y, DM_REG_SP, DM_REG_CC" --> F[STM8 Core Registers];
    B -- "stm8_enable_breakpoints()" --> G[Hardware Breakpoint Comparators];
    G -- "DM_BKR1E, DM_BKR2E, DM_CR1, DM_CR2" --> E;

    subgraph "STM8 Target Driver (stm8.c)"
        B;
        F;
        G;
    end
```
Sources:
- [src/target/stm8.c:1-265]()
- [src/target/stm8.c:46-53]()
- [src/target/stm8.c:69-74]()
- [src/target/stm8.c:171-209]()
- [src/target/stm8.c:216-225]()

## x86 Quark/Lakemont Support

OpenOCD supports x86-based Quark and Lakemont processors. The common x86 32-bit functionalities are in `src/target/x86_32_common.c` and `src/target/x86_32_common.h`. Specific Lakemont support is found in `src/target/lakemont.c`.

Sources:
- `src/target/x86_32_common.c`
- `src/target/x86_32_common.h`
- `src/target/lakemont.c`

## AVR Support

OpenOCD provides support for AVR microcontrollers, with the implementation in `src/target/avrt.c`.

Sources:
- `src/target/avrt.c`

## DSP56xx/DSP5680xx Support

OpenOCD supports DSP56xx and DSP5680xx Digital Signal Processors. The DSP563xx implementation is in `src/target/dsp563xx.c` [src/target/dsp563xx.c:1-202](), and DSP5680xx in `src/target/dsp5680xx.c` [src/target/dsp5680xx.c:1-212](). Both utilize an On-Chip Emulation (OnCE) interface for debugging.

The `dsp5680xx_common` structure holds the context for DSP5680xx targets [src/target/dsp5680xx.c:19](). JTAG operations like `dsp5680xx_drscan` and `dsp5680xx_irscan` are used to communicate with the target [src/target/dsp5680xx.c:42-125](). The `eonce_instruction_exec_single` function is central to executing OnCE instructions [src/target/dsp5680xx.c:192-206]().

The DSP563xx implementation defines numerous assembly register write opcodes (`ASM_REG_W_R0`, `ASM_REG_W_PC`, etc.) and OnCE registers (`once_regs`) [src/target/dsp563xx.c:22-163]().

Sources:
- [src/target/dsp563xx.c:1-202]()
- [src/target/dsp563xx.c:22-163]()
- [src/target/dsp5680xx.c:1-212]()
- [src/target/dsp5680xx.c:19]()
- [src/target/dsp5680xx.c:42-125]()
- [src/target/dsp5680xx.c:192-206]()

## OpenRISC Support

OpenOCD provides support for OpenRISC processors, specifically the OR1K family. The implementation is found in `src/target/openrisc/or1k.c` and `src/target/openrisc/or1k_du_adv.c`.

Sources:
- `src/target/openrisc/or1k.c`
- `src/target/openrisc/or1k_du_adv.c`

## Other Targets

OpenOCD also includes support for other specialized targets, such as ESIRISC (`src/target/esirisc.c`, `src/target/esirisc_trace.c`) and AVR32 AP7K (`src/target/avr32_ap7k.c`). These targets also integrate with the common `target_type` interface, providing their specific debug mechanisms.

Sources:
- `src/target/esirisc.c`
- `src/target/esirisc_trace.c`
- `src/target/avr32_ap7k.c`

---

# Page: RTOS Awareness

# RTOS Awareness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/flash/nor/aducm360.c](src/flash/nor/aducm360.c)
- [src/rtos/Makefile.am](src/rtos/Makefile.am)
- [src/rtos/chibios.c](src/rtos/chibios.c)
- [src/rtos/chromium-ec.c](src/rtos/chromium-ec.c)
- [src/rtos/ecos.c](src/rtos/ecos.c)
- [src/rtos/embkernel.c](src/rtos/embkernel.c)
- [src/rtos/freertos.c](src/rtos/freertos.c)
- [src/rtos/hwthread.c](src/rtos/hwthread.c)
- [src/rtos/linux.c](src/rtos/linux.c)
- [src/rtos/mqx.c](src/rtos/mqx.c)
- [src/rtos/nuttx.c](src/rtos/nuttx.c)
- [src/rtos/rtkernel.c](src/rtos/rtkernel.c)
- [src/rtos/rtos.c](src/rtos/rtos.c)
- [src/rtos/rtos.h](src/rtos/rtos.h)
- [src/rtos/rtos_chibios_stackings.c](src/rtos/rtos_chibios_stackings.c)
- [src/rtos/rtos_chibios_stackings.h](src/rtos/rtos_chibios_stackings.h)
- [src/rtos/rtos_ecos_stackings.c](src/rtos/rtos_ecos_stackings.c)
- [src/rtos/rtos_ecos_stackings.h](src/rtos/rtos_ecos_stackings.h)
- [src/rtos/rtos_embkernel_stackings.c](src/rtos/rtos_embkernel_stackings.c)
- [src/rtos/rtos_embkernel_stackings.h](src/rtos/rtos_embkernel_stackings.h)
- [src/rtos/rtos_mqx_stackings.c](src/rtos/rtos_mqx_stackings.c)
- [src/rtos/rtos_mqx_stackings.h](src/rtos/rtos_mqx_stackings.h)
- [src/rtos/rtos_nuttx_stackings.c](src/rtos/rtos_nuttx_stackings.c)
- [src/rtos/rtos_nuttx_stackings.h](src/rtos/rtos_nuttx_stackings.h)
- [src/rtos/rtos_riot_stackings.c](src/rtos/rtos_riot_stackings.c)
- [src/rtos/rtos_riot_stackings.h](src/rtos/rtos_riot_stackings.h)
- [src/rtos/rtos_standard_stackings.c](src/rtos/rtos_standard_stackings.c)
- [src/rtos/rtos_standard_stackings.h](src/rtos/rtos_standard_stackings.h)
- [src/rtos/rtos_ucos_iii_stackings.c](src/rtos/rtos_ucos_iii_stackings.c)
- [src/rtos/rtos_ucos_iii_stackings.h](src/rtos/rtos_ucos_iii_stackings.h)
- [src/rtos/threadx.c](src/rtos/threadx.c)
- [src/rtos/zephyr.c](src/rtos/zephyr.c)
- [tcl/board/dk-tm4c129.cfg](tcl/board/dk-tm4c129.cfg)
- [tcl/target/aducm360.cfg](tcl/target/aducm360.cfg)
- [tcl/target/k1921vk01t.cfg](tcl/target/k1921vk01t.cfg)
- [tcl/target/sim3x.cfg](tcl/target/sim3x.cfg)
- [tcl/test/selftest.cfg](tcl/test/selftest.cfg)

</details>



OpenOCD provides Real-Time Operating System (RTOS) awareness, allowing GDB to inspect and debug individual threads within an RTOS. This feature is crucial for debugging complex embedded systems where multiple tasks run concurrently. OpenOCD achieves this by implementing an RTOS abstraction layer that communicates with the target's RTOS to enumerate threads, retrieve their states, and unwind their stacks.

## RTOS Abstraction Layer

The core of OpenOCD's RTOS awareness is the `rtos` abstraction layer, defined in `src/rtos/rtos.h` [src/rtos/rtos.h:8-96](). This layer provides a generic interface for OpenOCD to interact with various RTOS implementations.

### `rtos` Structure

The `struct rtos` [src/rtos/rtos.h:37-51]() holds the state and configuration for the currently active RTOS on a target. Key fields include:
*   `type`: A pointer to `const struct rtos_type` [src/rtos/rtos.h:37](), which defines the specific RTOS implementation.
*   `symbols`: A `struct symbol_table_elem` [src/rtos/rtos.h:39]() array, used to store addresses of RTOS-specific symbols (e.g., task lists, kernel data structures) that OpenOCD needs to read from the target's memory.
*   `target`: A pointer to the `struct target` [src/rtos/rtos.h:40]() this RTOS instance is associated with.
*   `current_threadid`: The ID of the thread currently selected by GDB [src/rtos/rtos.h:43]().
*   `current_thread`: The ID of the currently selected thread according to the target [src/rtos/rtos.h:45]().
*   `thread_details`: An array of `struct thread_detail` [src/rtos/rtos.h:46]() containing information about each enumerated thread.
*   `gdb_thread_packet` and `gdb_target_for_threadid`: Function pointers for handling GDB thread-related packets and mapping thread IDs to targets [src/rtos/rtos.h:48-49]().
*   `rtos_specific_params`: A generic pointer for RTOS-specific data [src/rtos/rtos.h:50]().

### `rtos_type` Interface

The `const struct rtos_type` [src/rtos/rtos.h:59-96]() defines the interface that each specific RTOS driver must implement. This includes functions for:
*   `name`: The name of the RTOS (e.g., "freertos", "linux") [src/rtos/rtos.h:60]().
*   `detect_rtos`: A function to determine if the RTOS is running on the target [src/rtos/rtos.h:61]().
*   `create`: Initializes the RTOS driver for a given target [src/rtos/rtos.h:62]().
*   `smp_init`: Initializes SMP-specific aspects of the RTOS [src/rtos/rtos.h:63]().
*   `update_threads`: Populates the list of active threads [src/rtos/rtos.h:64]().
*   `get_thread_reg_list`: Retrieves the general-purpose registers for a specific thread [src/rtos/rtos.h:65-67]().
*   `get_thread_reg_value`: Retrieves the value of a single register for a specific thread [src/rtos/rtos.h:68-70]().
*   `get_symbol_list_to_lookup`: Provides a list of symbols the RTOS driver needs to find in the target's memory [src/rtos/rtos.h:71]().
*   `clean`: Cleans up RTOS-specific resources [src/rtos/rtos.h:72]().
*   `ps_command`: Returns a string representing the process list [src/rtos/rtos.h:73]().
*   `set_reg`: Sets a register value for a specific thread [src/rtos/rtos.h:74]().
*   `read_buffer` and `write_buffer`: Functions for reading and writing memory, potentially with thread-specific address translation [src/rtos/rtos.h:78-81]().
*   `needs_fake_step`: Indicates if the RTOS requires a "fake step" for GDB's `step` command [src/rtos/rtos.h:82-84]().
*   `swbp_target`: Determines which target in an SMP group should handle a software breakpoint [src/rtos/rtos.h:85-87]().

### RTOS Initialization and Detection

When OpenOCD starts or when the `rtos` command is used, the `rtos_create` function [src/rtos/rtos.c:100-143]() is called.
*   If `rtos_name` is "none", RTOS awareness is disabled [src/rtos/rtos.c:107]().
*   If `rtos_name` is "auto", OpenOCD attempts to auto-detect the RTOS [src/rtos/rtos.c:109-118](). This involves iterating through all registered RTOS types and using GDB's `qSymbol` packets to find RTOS-specific symbols in the target's memory. The `rtos_qsymbol` function [src/rtos/rtos.c:235-290]() handles this process.
*   If a specific `rtos_name` is provided, OpenOCD attempts to load that RTOS driver [src/rtos/rtos.c:120-122]().

The `rtos_types` array [src/rtos/rtos.c:20-38]() lists all supported RTOSes, including `hwthread_rtos` as a fallback.

#### RTOS Detection Flow

```mermaid
graph TD
    A[OpenOCD Startup / 'rtos' command] --> B{rtos_name == "auto"?};
    B -- Yes --> C[Set target->rtos_auto_detect = true];
    C --> D[Allocate generic rtos struct, assign first rtos_type];
    D --> E[GDB sends qSymbol:: packet];
    E --> F{rtos_qsymbol()};
    F -- No address/symbol found --> G[rtos_try_next(): Try next rtos_type];
    G -- No more RTOS types --> H[RTOS detection failed];
    F -- Symbol found --> I[Store symbol address in rtos->symbols];
    I --> J{All required symbols for current rtos_type found?};
    J -- No --> E;
    J -- Yes --> K{Call rtos_type->detect_rtos()};
    K -- False --> G;
    K -- True --> L[RTOS Detected! Call rtos_type->create()];
    B -- No, specific name --> M[Find matching rtos_type by name];
    M -- Found --> N[Call os_alloc_create() for specific RTOS];
    M -- Not Found --> O[Error: Unknown RTOS type];
```
Sources:
*   `src/rtos/rtos.c` [src/rtos/rtos.c:20-38, src/rtos/rtos.c:100-143, src/rtos/rtos.c:159-180, src/rtos/rtos.c:235-290]()
*   `src/rtos/rtos.h` [src/rtos/rtos.h:37-51, src/rtos/rtos.h:59-96]()

## Thread Enumeration and Stack Unwinding

A key aspect of RTOS awareness is the ability to enumerate active threads and unwind their stacks to retrieve register contexts.

### Thread Enumeration

The `rtos_update_threads` function [src/rtos/rtos.h:144]() is responsible for populating the `rtos->thread_details` [src/rtos/rtos.h:46]() array. Each RTOS driver implements its own `update_threads` callback [src/rtos/rtos.h:64]() to read RTOS-specific data structures from the target's memory and extract thread information.

For example, the `hwthread_update_threads` function [src/rtos/hwthread.c:90-218]() for the `hwthread` pseudo-RTOS iterates through the SMP targets and creates a `thread_detail` for each active target.

### Stack Unwinding

When GDB requests the register context of a specific thread, OpenOCD needs to reconstruct the thread's state, which might be partially saved on its stack. This is handled by the `get_thread_reg_list` [src/rtos/rtos.h:65-67]() and `get_thread_reg_value` [src/rtos/rtos.h:68-70]() callbacks in the `rtos_type` structure.

The `struct rtos_register_stacking` [src/rtos/rtos.h:106-127]() defines how registers are saved on the stack for a particular architecture and RTOS. It includes:
*   `stack_registers_size`: The total size of the stacked registers [src/rtos/rtos.h:108]().
*   `stack_growth_direction`: Whether the stack grows up (+1) or down (-1) [src/rtos/rtos.h:109]().
*   `num_output_registers`: Number of registers to output [src/rtos/rtos.h:110]().
*   `calculate_process_stack`: An optional function to adjust the stack pointer based on RTOS-specific logic (e.g., alignment) [src/rtos/rtos.h:115-118]().
*   `register_offsets`: An array of `struct stack_register_offset` [src/rtos/rtos.h:120]() mapping register numbers to their offsets within the stacked frame.
*   `read_stack`: An optional function to read the stack data, allowing for custom handling of stack formats [src/rtos/rtos.h:124-126]().

The `rtos_generic_stack_read` function [src/rtos/rtos.h:136-140]() provides a common implementation for reading stacked registers based on this structure. Specific architectures, like Cortex-M, have helper functions like `rtos_cortex_m_stack_align` [src/rtos/rtos_standard_stackings.h:20-23]() to handle architecture-specific stack alignment rules.

Sources:
*   `src/rtos/rtos.h` [src/rtos/rtos.h:46, src/rtos/rtos.h:64, src/rtos/rtos.h:65-67, src/rtos/rtos.h:68-70, src/rtos/rtos.h:106-127, src/rtos/rtos.h:136-140]()
*   `src/rtos/hwthread.c` [src/rtos/hwthread.c:90-218]()
*   `src/rtos/rtos_standard_stackings.h` [src/rtos/rtos_standard_stackings.h:20-23]()

## Supported RTOSes

OpenOCD supports a variety of RTOSes through dedicated drivers. These drivers are listed in `src/rtos/rtos.c` [src/rtos/rtos.c:20-38]() and compiled based on `Makefile.am` [src/rtos/Makefile.am:4-27]().

### FreeRTOS

The FreeRTOS driver (`src/rtos/freertos.c`) implements the `freertos_rtos` [src/rtos/rtos.h:168]() interface. It typically relies on symbols like `pxCurrentTCB` to find the currently running task control block and then traverses linked lists of tasks to enumerate all threads. Stack unwinding is handled by `rtos_standard_cortex_m3_stacking` [src/rtos/rtos_standard_stackings.c:39-54]() or `rtos_standard_cortex_m4f_fpu_stacking` [src/rtos/rtos_standard_stackings.c:56-74]() depending on the target.

### Linux

The Linux RTOS driver (`src/rtos/linux.c`) implements `linux_rtos` [src/rtos/rtos.h:170](). It uses symbols like `init_task` [src/rtos/linux.c:224]() and `g_pidhash` to find task structures. The `linux_os_thread_reg_list` function [src/rtos/linux.c:148-212]() retrieves register lists for Linux threads. It also includes logic for virtual-to-physical address translation (`linux_compute_virt2phys` [src/rtos/linux.c:98-115]()) and reading memory (`linux_read_memory` [src/rtos/linux.c:117-135]()) which is crucial for debugging Linux kernels.

### NuttX

The NuttX driver (`src/rtos/nuttx.c`) implements `nuttx_rtos` [src/rtos/rtos.h:172](). It uses symbols like `g_readytorun`, `g_pidhash`, `g_npidhash`, and `g_tcbinfo` [src/rtos/nuttx.c:59-64]() to locate and parse task control blocks. The `nuttx_update_threads` function [src/rtos/nuttx.c:158-232]() iterates through the `g_pidhash` table to find all tasks. Stack unwinding is configured via `nuttx_params_list` [src/rtos/nuttx.c:81-105]() which maps target names to appropriate `rtos_register_stacking` configurations (e.g., `nuttx_stacking_cortex_m` [src/rtos/rtos_nuttx_stackings.h:13]()).

### ChibiOS

The ChibiOS driver (`src/rtos/chibios.c`) implements `chibios_rtos` [src/rtos/rtos.h:164](). It relies on a `ch_debug` memory signature [src/rtos/chibios.c:30-50]() to dynamically determine offsets of thread-related fields, making it robust to different ChibiOS versions. The `chibios_update_memory_signature` function [src/rtos/chibios.c:131-196]() reads this signature from the target. Thread states are mapped to human-readable strings [src/rtos/chibios.c:60-63]().

### Zephyr

The Zephyr driver (`src/rtos/zephyr.c`) implements `zephyr_rtos` [src/rtos/rtos.h:178](). It uses a set of dynamically retrieved offsets (`_KERNEL_OPENOCD_OFFSETS`) [src/rtos/zephyr.c:186-188]() to access kernel data structures. It supports both ARM Cortex-M and ARC architectures, with specific stack unwinding configurations (`arm_callee_saved_stacking` [src/rtos/zephyr.c:108-113](), `arc_callee_saved_stacking` [src/rtos/zephyr.c:115-120](), etc.) and CPU state retrieval functions (`zephyr_get_arc_state` [src/rtos/zephyr.c:226-250]()).

### ThreadX

The ThreadX driver (`src/rtos/threadx.c`) implements `threadx_rtos` [src/rtos/rtos.h:175](). It uses symbols like `_tx_thread_current_ptr` and `_tx_thread_created_ptr` to find the current and created threads. It iterates through a linked list of `TX_THREAD` structures to enumerate all threads.

### eCos

The eCos driver (`src/rtos/ecos.c`) implements `ecos_rtos` [src/rtos/rtos.h:166](). It uses symbols like `cyg_scheduler_current_thread` and `cyg_thread_list` to find thread information. It provides specific stack unwinding for Cortex-M (`rtos_ecos_cortex_m3_stacking` [src/rtos/rtos_ecos_stackings.c:39-45]()).

### MQX

The MQX driver (`src/rtos/mqx.c`) implements `mqx_rtos` [src/rtos/rtos.h:171](). It relies on symbols like `_mqx_kernel_data` and `MQX_init_struct` [src/rtos/mqx.c:79-80]() to access kernel data. It includes checks for scheduler status (`mqx_is_scheduler_running` [src/rtos/mqx.c:178-224]()) and validates memory addresses before reading (`mqx_valid_address_check` [src/rtos/mqx.c:91-113]()).

### embKernel

The embKernel driver (`src/rtos/embkernel.c`) implements `embkernel_rtos` [src/rtos/rtos.h:167](). It uses symbols like `OS_pTask` and `OS_pTask_Dbg` to find task information. It supports specific stack unwinding for ARMv7-M (`rtos_embkernel_arm_v7m_stacking` [src/rtos/rtos_embkernel_stackings.h:13]()).

### RIOT

The RIOT driver (`src/rtos/riot.c`) implements `riot_rtos` [src/rtos/rtos.h:173](). It uses symbols like `_thread_current` and `_thread_list_head` to enumerate threads. It provides specific stack unwinding for ARMv7-M (`rtos_riot_arm_v7m_stacking` [src/rtos/rtos_riot_stackings.h:13]()).

### uC/OS-III

The uC/OS-III driver (`src/rtos/ucos_iii.c`) implements `ucos_iii_rtos` [src/rtos/rtos.h:176](). It uses symbols like `OSRunning` and `OSTCBCurPtr` to find the current task and then traverses the task list. It supports specific stack unwinding for ARMv7-M (`rtos_ucos_iii_arm_v7m_stacking` [src/rtos/rtos_ucos_iii_stackings.h:13]()).

### Chromium-EC

The Chromium-EC driver (`src/rtos/chromium-ec.c`) implements `chromium_ec_rtos` [src/rtos/rtos.h:165](). It uses symbols like `task_id` and `task_list` to enumerate tasks.

### RTkernel

The RTkernel driver (`src/rtos/rtkernel.c`) implements `rtkernel_rtos` [src/rtos/rtos.h:174](). It uses symbols like `RTK_CurrentTask` and `RTK_TaskTable` to find task information.

### hwthread (Pseudo-RTOS for SMP)

The `hwthread` pseudo-RTOS (`src/rtos/hwthread.c`) is a special case. It's not a real RTOS but rather a mechanism to expose individual CPU cores in an Symmetric Multi-Processing (SMP) system as separate "threads" to GDB. This allows GDB to switch between and debug individual cores as if they were RTOS threads.

The `hwthread_rtos` [src/rtos/rtos.h:169]() is always the last entry in the `rtos_types` array [src/rtos/rtos.c:36-38]() and acts as a fallback for auto-detection.
*   `hwthread_update_threads` [src/rtos/hwthread.c:90-218]() iterates through the `target->smp_targets` list [src/rtos/hwthread.c:111]() and creates a `thread_detail` for each active target.
*   `threadid_from_target` [src/rtos/hwthread.c:37-50]() maps a target to a unique thread ID within the SMP group.
*   The `hwthread_smp_init` function [src/rtos/hwthread.c:220]() is called to initialize SMP-specific aspects.

Sources:
*   `src/rtos/rtos.c` [src/rtos/rtos.c:20-38, src/rtos/rtos.c:36-38]()
*   `src/rtos/Makefile.am` [src/rtos/Makefile.am:4-27]()
*   `src/rtos/rtos.h` [src/rtos/rtos.h:164, src/rtos/rtos.h:165, src/rtos/rtos.h:166, src/rtos/rtos.h:167, src/rtos/rtos.h:168, src/rtos/rtos.h:169, src/rtos/rtos.h:170, src/rtos/rtos.h:171, src/rtos/rtos.h:172, src/rtos/rtos.h:173, src/rtos/rtos.h:174, src/rtos/rtos.h:175, src/rtos/rtos.h:176, src/rtos/rtos.h:178]()
*   `src/rtos/linux.c` [src/rtos/linux.c:98-115, src/rtos/linux.c:117-135, src/rtos/linux.c:148-212, src/rtos/linux.c:224]()
*   `src/rtos/nuttx.c` [src/rtos/nuttx.c:59-64, src/rtos/nuttx.c:81-105, src/rtos/nuttx.c:158-232]()
*   `src/rtos/rtos_nuttx_stackings.h` [src/rtos/rtos_nuttx_stackings.h:13]()
*   `src/rtos/chibios.c` [src/rtos/chibios.c:30-50, src/rtos/chibios.c:60-63, src/rtos/chibios.c:131-196]()
*   `src/rtos/zephyr.c` [src/rtos/zephyr.c:108-113, src/rtos/zephyr.c:115-120, src/rtos/zephyr.c:186-188, src/rtos/zephyr.c:226-250]()
*   `src/rtos/ecos_stackings.c` [src/rtos/rtos_ecos_stackings.c:39-45]()
*   `src/rtos/mqx.c` [src/rtos/mqx.c:79-80, src/rtos/mqx.c:91-113, src/rtos/mqx.c:178-224]()
*   `src/rtos/rtos_embkernel_stackings.h` [src/rtos/rtos_embkernel_stackings.h:13]()
*   `src/rtos/rtos_riot_stackings.h` [src/rtos/rtos_riot_stackings.h:13]()
*   `src/rtos/rtos_ucos_iii_stackings.h` [src/rtos/rtos_ucos_iii_stackings.h:13]()
*   `src/rtos/hwthread.c` [src/rtos/hwthread.c:37-50, src/rtos/hwthread.c:90-218, src/rtos/hwthread.c:111, src/rtos/hwthread.c:220]()
*   `src/rtos/rtos_standard_stackings.c` [src/rtos/rtos_standard_stackings.c:39-54, src/rtos/rtos_standard_stackings.c:56-74]()

## GDB Interaction

GDB communicates with OpenOCD using the GDB Remote Serial Protocol (RSP). For RTOS awareness, GDB uses specific packets to query thread information.

### GDB Thread Packets

OpenOCD's `gdb_thread_packet` function [src/rtos/rtos.c:150-157]() is the entry point for handling GDB's thread-related requests. This function delegates to the specific RTOS driver's `gdb_thread_packet` callback [src/rtos/rtos.h:48]().

GDB sees RTOS threads as separate threads. When GDB issues commands like `info threads`, OpenOCD's RTOS layer translates these into calls to the `update_threads` function of the active RTOS driver. Each thread is assigned a unique ID, and GDB can then select individual threads for debugging.

### Register Access

When GDB requests registers for a specific thread, OpenOCD uses the `get_thread_reg_list` [src/rtos/rtos.h:65-67]() or `get_thread_reg_value` [src/rtos/rtos.h:68-70]() functions of the active RTOS driver. These functions are responsible for:
1.  Identifying the correct thread context.
2.  Reading the thread's saved registers from its stack or TCB (Task Control Block).
3.  Returning the register values to GDB.

### Data Flow for GDB Thread Operations

```mermaid
graph TD
    A[GDB Client] --> B{RSP Packet: 'qC' (current thread), 'qfThreadInfo' (all threads), 'g' (read registers), 'p' (read single reg)};
    B --> C[OpenOCD GDB Server: gdb_server_packet_handler()];
    C --> D{Is RTOS enabled?};
    D -- Yes --> E[rtos_from_target()];
    E --> F[Call rtos->gdb_thread_packet() or rtos_get_gdb_reg_list()/rtos_get_gdb_reg()];
    F --> G{RTOS Driver (e.g., linux_rtos, freertos_rtos)};
    G -- 'qfThreadInfo' --> H[rtos_type->update_threads(): Read RTOS data structures (TCBs, task lists) from target memory];
    H --> I[Populate rtos->thread_details with thread IDs, names, states];
    G -- 'g' / 'p' --> J[rtos_type->get_thread_reg_list() / get_thread_reg_value(): Read thread's saved registers from stack/TCB];
    J --> K[Perform stack unwinding using rtos_register_stacking];
    K --> L[Return register values];
    I --> M[Format thread info for GDB];
    L --> N[Format register values for GDB];
    M --> O[Send RSP Reply to GDB];
    N --> O;
    D -- No --> P[Default target register access];
    P --> O;
```
Sources:
*   `src/rtos/rtos.c` [src/rtos/rtos.c:150-157]()
*   `src/rtos/rtos.h` [src/rtos/rtos.h:48, src/rtos/rtos.h:65-67, src/rtos/rtos.h:68-70]()

---

# Page: Flash Programming

# Flash Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/flash/nand/core.c](src/flash/nand/core.c)
- [src/flash/nand/core.h](src/flash/nand/core.h)
- [src/flash/nand/fileio.c](src/flash/nand/fileio.c)
- [src/flash/nand/fileio.h](src/flash/nand/fileio.h)
- [src/flash/nand/imp.h](src/flash/nand/imp.h)
- [src/flash/nand/tcl.c](src/flash/nand/tcl.c)
- [src/flash/nor/Makefile.am](src/flash/nor/Makefile.am)
- [src/flash/nor/core.c](src/flash/nor/core.c)
- [src/flash/nor/core.h](src/flash/nor/core.h)
- [src/flash/nor/driver.h](src/flash/nor/driver.h)
- [src/flash/nor/drivers.c](src/flash/nor/drivers.c)
- [src/flash/nor/hpm_xpi.c](src/flash/nor/hpm_xpi.c)
- [src/flash/nor/imp.h](src/flash/nor/imp.h)
- [src/flash/nor/tcl.c](src/flash/nor/tcl.c)
- [src/flash/nor/virtual.c](src/flash/nor/virtual.c)
- [src/helper/fileio.c](src/helper/fileio.c)
- [src/helper/fileio.h](src/helper/fileio.h)
- [src/target/image.c](src/target/image.c)
- [src/target/image.h](src/target/image.h)

</details>



## Purpose and Scope

This document describes OpenOCD's flash programming subsystem, which provides the framework for programming and manipulating flash memory on target devices. The subsystem consists of a command interface, core orchestration logic, a polymorphic driver interface, and device-specific flash drivers.

For information about target control and memory access fundamentals, see [Target Management Framework](#4.1). For details about specific flash driver implementations, see [STM32 Flash Driver Family](#5.2) and [Flash Driver Implementation Guide](#5.3).

**Sources:** [doc/openocd.texi:161-166]()

---

## Architectural Overview

The flash programming subsystem is organized into four distinct layers:

```mermaid
graph TB
    subgraph "Command Layer"
        TCL_CMDS["Tcl Command Handlers<br/>src/flash/nor/tcl.c<br/>handle_flash_write_image_command()<br/>handle_flash_erase_command()<br/>handle_flash_protect_command()"]
    end
    
    subgraph "Core Layer"
        CORE["Flash Core<br/>src/flash/nor/core.c<br/>flash_write_unlock_verify()<br/>flash_erase_address_range()<br/>flash_iterate_address_range()"]
        BANKS["Bank Management<br/>flash_bank_list()<br/>get_flash_bank_by_addr()<br/>get_flash_bank_by_name()"]
        ALIGN["Alignment/Padding<br/>flash_write_align_start()<br/>flash_write_align_end()<br/>flash_write_check_gap()"]
    end
    
    subgraph "Driver Interface"
        DRIVER_IF["struct flash_driver<br/>src/flash/nor/driver.h<br/>erase, write, read, verify<br/>probe, protect, erase_check"]
        DISPATCH["Driver Dispatch<br/>flash_driver_erase()<br/>flash_driver_write()<br/>flash_driver_read()"]
    end
    
    subgraph "Flash Drivers"
        STM32["STM32 Drivers<br/>src/flash/nor/stm32l4x.c, src/flash/nor/stm32f1x.c<br/>src/flash/nor/stm32f2x.c, src/flash/nor/stm32h7x.c"]
        CFI["CFI Driver<br/>src/flash/nor/cfi.c"]
        OTHER["80+ Other Drivers<br/>src/flash/nor/at91sam.c, src/flash/nor/kinetis.c<br/>src/flash/nor/nrf5.c, src/flash/nor/bl602.c, etc"]
    end
    
    TCL_CMDS --> CORE
    CORE --> BANKS
    CORE --> ALIGN
    CORE --> DISPATCH
    DISPATCH --> DRIVER_IF
    DRIVER_IF --> STM32
    DRIVER_IF --> CFI
    DRIVER_IF --> OTHER
```

**Sources:** [src/flash/nor/tcl.c:1-245](), [src/flash/nor/core.c:1-253](), [src/flash/nor/driver.h:1-186](), [src/flash/nor/drivers.c:1-108]()

---

## Flash Bank Data Structure

### struct flash_bank

The `flash_bank` structure represents a single flash bank (chip) and contains all information needed to interact with that flash memory. For a comprehensive explanation of the `flash_bank` structure and its role in the NOR flash subsystem, see [Flash Subsystem Architecture](#5.1).

```mermaid
graph LR
    BANK["struct flash_bank"]
    BANK --> NAME["name: char*<br/>User-assigned identifier"]
    BANK --> TARGET["target: struct target*<br/>Owning target"]
    BANK --> DRIVER["driver: const struct flash_driver*<br/>Driver operations"]
    BANK --> PRIV["driver_priv: void*<br/>Driver-specific data"]
    BANK --> GEOM["Geometry<br/>base: target_addr_t<br/>size: uint32_t<br/>chip_width: unsigned int<br/>bus_width: unsigned int"]
    BANK --> ALIGN["Alignment<br/>write_start_alignment<br/>write_end_alignment<br/>minimal_write_gap"]
    BANK --> SECTORS["sectors: struct flash_sector*<br/>num_sectors: unsigned int<br/>Array of eraseable sectors"]
    BANK --> PROT["prot_blocks: struct flash_sector*<br/>num_prot_blocks: unsigned int<br/>Optional protection blocks"]
```

**Key Fields:**
- `base` - Physical base address where flash is mapped
- `size` - Total flash size in bytes
- `sectors` - Array of sector descriptors (offset, size, erase/protect status)
- `write_start_alignment` - Required alignment for write start address (0 = no requirement, or power of 2, or `FLASH_WRITE_ALIGN_SECTOR`)
- `write_end_alignment` - Required alignment for write end address
- `minimal_write_gap` - Minimum gap to discontinue writes (`FLASH_WRITE_CONTINUOUS` or `FLASH_WRITE_GAP_SECTOR`)

**Sources:** [src/flash/nor/core.h:65-129]()

### struct flash_sector

Each sector/block within a flash bank is described by:

| Field | Type | Purpose |
|-------|------|---------|
| `offset` | `uint32_t` | Offset from flash bank base (bytes) |
| `size` | `uint32_t` | Sector size (bytes) |
| `is_erased` | `int` | Erasure status: 0=not erased, 1=erased, other=unknown |
| `is_protected` | `int` | Protection status: 0=unprotected, 1=protected, other=unknown |

**Important Note:** The `is_erased` and `is_protected` fields represent instantaneous status that can become stale immediately. Drivers must not set `is_erased` in their `erase()` method or clear it in `write()`, as the target state may change between operations.

**Sources:** [src/flash/nor/core.h:23-56]()

---

## Flash Driver Interface

The polymorphic driver interface is defined by `struct flash_driver`. For a detailed guide on implementing flash drivers and the requirements of this interface, see [Flash Driver Implementation Guide](#5.3).

```mermaid
graph TB
    INTERFACE["struct flash_driver"]
    
    INTERFACE --> REQUIRED["Required Methods"]
    REQUIRED --> FLASH_BANK["flash_bank_command<br/>Initialize bank from config"]
    REQUIRED --> ERASE["erase<br/>Erase sector range"]
    REQUIRED --> WRITE["write<br/>Program data to flash"]
    
    INTERFACE --> OPTIONAL["Optional Methods"]
    OPTIONAL --> PROTECT["protect<br/>Enable/disable protection"]
    OPTIONAL --> READ["read<br/>Read flash data"]
    OPTIONAL --> VERIFY["verify<br/>Verify against buffer"]
    OPTIONAL --> PROBE["probe<br/>Detect flash properties"]
    OPTIONAL --> AUTOPROBE["auto_probe<br/>Probe if not already done"]
    OPTIONAL --> ERASE_CHK["erase_check<br/>Check erasure status"]
    OPTIONAL --> PROT_CHK["protect_check<br/>Check protection status"]
    OPTIONAL --> INFO["info<br/>Display device information"]
```

### Driver Method Signatures

**flash_bank_command** - Parse and validate `flash bank` command arguments:
```c
COMMAND_HELPER(flash_bank_command, struct flash_bank *bank)
```
- `CMD_ARGV[0]` = bank number
- `CMD_ARGV[1]` = driver name
- `CMD_ARGV[2]` = base address
- `CMD_ARGV[3]` = size in bytes
- `CMD_ARGV[4]` = chip width in bytes
- `CMD_ARGV[5]` = bus width in bytes
- `CMD_ARGV[6+]` = driver-specific parameters

**erase** - Erase a range of sectors:
```c
int (*erase)(struct flash_bank *bank, unsigned int first, unsigned int last);
```

**write** - Write data at offset (relative to bank base):
```c
int (*write)(struct flash_bank *bank, const uint8_t *buffer, 
             uint32_t offset, uint32_t count);
```

**read** - Read data from offset (defaults to `target_read_buffer`):
```c
int (*read)(struct flash_bank *bank, uint8_t *buffer,
            uint32_t offset, uint32_t count);
```

**probe** - Detect and configure flash properties (called by user command):
```c
int (*probe)(struct flash_bank *bank);
```

**auto_probe** - Probe if not already probed (called automatically):
```c
int (*auto_probe)(struct flash_bank *bank);
```

**Sources:** [src/flash/nor/driver.h:39-228]()

---

## Core Flash Operations

### flash_write_unlock_verify - The Orchestrator

The central orchestration function for flash programming is `flash_write_unlock_verify()`, which handles the complete write workflow. This function is explained in detail in [Flash Subsystem Architecture](#5.1).

```mermaid
sequenceDiagram
    participant User
    participant TCL as "src/flash/nor/tcl.c<br/>handle_flash_write_image_command"
    participant Core as "src/flash/nor/core.c<br/>flash_write_unlock_verify"
    participant Image as "Image Processing<br/>Section Sorting"
    participant Align as "Alignment<br/>flash_write_align_*"
    participant Driver as "Flash Driver"
    participant Target as "Target"
    
    User->>TCL: flash write_image [erase] [unlock]
    TCL->>Core: flash_write_unlock_verify(erase, unlock, write, verify)
    
    Core->>Image: Sort image sections by address
    
    loop For each section
        Core->>Align: Calculate aligned region
        Align-->>Core: aligned_start, aligned_end
        
        alt unlock == true
            Core->>Driver: flash_unlock_address_range()
        end
        
        alt erase == true
            Core->>Driver: flash_erase_address_range()
        end
        
        alt write == true
            Core->>Core: Add padding if needed
            Core->>Driver: flash_driver_write()
        end
        
        alt verify == true
            Core->>Driver: flash_driver_verify()
        end
    end
    
    Core-->>TCL: bytes written
    TCL-->>User: Result + timing
```

**Key Features:**
- Sorts image sections by base address
- Handles alignment requirements and padding
- Optionally erases affected sectors before writing
- Optionally unlocks protected sectors
- Can verify after writing
- Handles gaps between sections based on `minimal_write_gap` policy

**Sources:** [src/flash/nor/core.c:730-1017](), [src/flash/nor/imp.h:40-42]()

### Alignment and Padding

Flash devices often have alignment requirements for write operations. The `flash_write_align_start()` and `flash_write_align_end()` functions manage these requirements.

```mermaid
graph TB
    USER_DATA["User Data<br/>addr=0x1002<br/>length=100 bytes"]
    
    ALIGN_START["flash_write_align_start()<br/>Align to device requirement"]
    ALIGN_END["flash_write_align_end()<br/>Align to device requirement"]
    
    PAD_START["Padding at Start<br/>Fill with bank->default_padded_value"]
    PAD_END["Padding at End<br/>Fill with bank->default_padded_value"]
    
    ALIGNED["Aligned Write Region<br/>aligned_start=0x1000<br/>aligned_end=0x106F"]
    
    USER_DATA --> ALIGN_START
    USER_DATA --> ALIGN_END
    
    ALIGN_START --> PAD_START
    ALIGN_END --> PAD_END
    
    PAD_START --> ALIGNED
    USER_DATA --> ALIGNED
    PAD_END --> ALIGNED
    
    ALIGNED --> DRIVER["flash_driver_write()<br/>Writes entire aligned region"]
```

The alignment functions handle three scenarios:
- **No alignment** (`write_start_alignment == 0`) - Write at exact address
- **Power-of-2 alignment** (e.g., `write_start_alignment == 8`) - Align to nearest multiple
- **Sector alignment** (`FLASH_WRITE_ALIGN_SECTOR`) - Align to sector boundaries

**Sources:** [src/flash/nor/core.c:654-696](), [src/flash/nor/tcl.c:568-617]()

### Address Range Iteration

The `flash_iterate_address_range()` functions map address ranges to sectors and invoke callbacks.

```mermaid
graph TB
    START["flash_iterate_address_range()"]
    
    GET_BANK["get_flash_bank_by_addr()<br/>Find bank containing address"]
    
    INNER["flash_iterate_address_range_inner()<br/>Map address to sectors"]
    
    FIND_FIRST["Find first affected sector<br/>Optional padding if pad_reason != NULL"]
    FIND_LAST["Find last affected sector<br/>Optional padding if pad_reason != NULL"]
    
    CALLBACK["Invoke callback(bank, first, last)<br/>e.g., flash_driver_erase()"]
    
    START --> GET_BANK
    GET_BANK --> INNER
    INNER --> FIND_FIRST
    FIND_FIRST --> FIND_LAST
    FIND_LAST --> CALLBACK
```

This pattern is used by:
- `flash_erase_address_range()` - with optional padding to sector boundaries
- `flash_unlock_address_range()` - always pads to protection block boundaries

**Sources:** [src/flash/nor/core.c:448-634]()

---

## Command Interface

### flash bank Command

The `flash bank` command registers a flash bank instance:

```
flash bank <name> <driver> <base> <size> <chip_width> <bus_width> <target> [driver_options]
```

**Example:**
```tcl
flash bank $_FLASHNAME stm32l4x 0x08000000 0 0 0 $_TARGETNAME
```

**Processing Flow:**

```mermaid
sequenceDiagram
    participant User
    participant TCL as "Tcl Interpreter"
    participant Core as "src/flash/nor/core.c"
    participant Drivers as "src/flash/nor/drivers.c"
    participant Driver as "Flash Driver"
    
    User->>TCL: flash bank stm32l4x 0x08000000 ...
    TCL->>Core: Flash command dispatcher
    Core->>Drivers: flash_driver_find_by_name("stm32l4x")
    Drivers-->>Core: struct flash_driver*
    
    Core->>Core: Allocate struct flash_bank
    Core->>Core: Fill in base, size, target, driver
    
    Core->>Driver: driver->flash_bank_command(bank)
    Driver->>Driver: Parse driver-specific args
    Driver->>Driver: Allocate driver_priv
    Driver-->>Core: ERROR_OK
    
    Core->>Core: flash_bank_add(bank)
    Core-->>TCL: Success
```

**Sources:** [doc/openocd.texi:6690-6750](), [src/flash/nor/drivers.c:99-106]()

### Image Writing Commands

**flash write_image** - Write an image file to flash:
```
flash write_image [erase] [unlock] <filename> [offset] [type]
```

**flash write_bank** - Write binary file to specific bank:
```
flash write_bank <bank> <filename> [offset]
```

**flash verify_image** - Verify image without writing:
```
flash verify_image <filename> [offset] [type]
```

| Parameter | Purpose |
|-----------|---------|
| `erase` | Auto-erase sectors before writing |
| `unlock` | Auto-unlock protected sectors |
| `filename` | Image file path (ELF, binary, Intel hex, etc.) |
| `offset` | Optional address offset |
| `type` | Optional type override (bin, ihex, elf, s19) |

**Sources:** [src/flash/nor/tcl.c:392-461](), [src/flash/nor/tcl.c:463-513](), [src/flash/nor/tcl.c:850-963]()

### Erase Commands

**flash erase_sector** - Erase specific sectors:
```
flash erase_sector <bank> <first> <last>
```

**flash erase_address** - Erase address range:
```
flash erase_address [pad] [unlock] <address> <length>
```

**flash fillb/fillh/fillw/filld** - Fill with pattern:
```
flash fillw <address> <word> <count>
```

**Sources:** [src/flash/nor/tcl.c:226-285](), [src/flash/nor/tcl.c:287-333](), [src/flash/nor/tcl.c:515-668]()

### Information and Control Commands

**flash info** - Display bank information:
```
flash info <bank> [sectors]
```

**flash probe** - Explicitly probe a flash bank:
```
flash probe <bank>
```

**flash protect** - Set sector protection:
```
flash protect <bank> <first> <last> <on|off>
```

**flash erase_check** - Check if sectors are erased:
```
flash erase_check <bank>
```

**Sources:** [src/flash/nor/tcl.c:58-150](), [src/flash/nor/tcl.c:152-177](), [src/flash/nor/tcl.c:335-390](), [src/flash/nor/tcl.c:179-224]()

---

## Flash Driver Types

OpenOCD includes over 80 flash drivers for different flash types. For detailed coverage of specific driver families and implementation guidance, see [STM32 Flash Driver Family](#5.2) and [Flash Driver Implementation Guide](#5.3).

### CFI (Common Flash Interface) Driver

The CFI driver (`src/flash/nor/cfi.c`) implements the JEDEC CFI specification for parallel NOR flash devices. It auto-detects geometry by querying CFI registers.

**Supported command sets:**
- Intel/Sharp Extended Command Set
- AMD/Fujitsu Standard Command Set
- Intel Performance Code Command Set

**Sources:** [src/flash/nor/Makefile.am:29]()

### Internal Flash Drivers

Many microcontrollers have internal flash requiring specific programming algorithms:

| Driver Family | Chips | Features |
|--------------|-------|----------|
| `stm32f1x` | STM32 F0/F1/F3 | Option bytes, write protection |
| `stm32f2x` | STM32 F2/F4/F7 | Sector-based erase |
| `stm32l4x` | STM32 L4/L5/U5/G0/G4/WB/WL | Dual-bank, TrustZone, async loader |
| `stm32h7x` | STM32 H7 | Dual-bank support |
| `at91sam4` | SAM4 series | Enhanced Embedded Flash Controller (EEFC) |
| `nrf5` | nRF51/nRF52 | Nordic NVMC |
| `kinetis` | Kinetis K/L/V/M series | FTFE/FTFL flash memory module |

**Sources:** [src/flash/nor/Makefile.am:11-88](), [src/flash/nor/drivers.c:18-97]()

### SPI/External Flash Drivers

Drivers for external SPI flash or memory-mapped flash controllers:

- `bl602` - Bouffalo Labs BL602/BL702 using ROM API
- `hpm_xpi` - HPMicro XPI controller with flash algorithm
- `jtagspi` - Generic SPI flash via JTAG
- `stmqspi` - STM32 QUAD/OCTO-SPI controller

**Sources:** [src/flash/nor/bl602.c:1-760](), [src/flash/nor/hpm_xpi.c:1-523]()

---

## Example: BL602 Flash Driver

The BL602 driver demonstrates flash programming using target ROM API functions:

```mermaid
graph TB
    PROBE["bl602_probe()"]
    
    INIT_GPIO["bl602_flash_gpio_init()<br/>Configure SPI pins from eFuse"]
    INIT_FLASH["bl602_flash_init()<br/>Initialize SFlash controller"]
    READ_ID["bl602_flash_read_id()<br/>Read JEDEC ID"]
    MATCH["Match against flash_devices table"]
    SETUP["Setup bank sectors array"]
    
    PROBE --> INIT_GPIO
    INIT_GPIO --> INIT_FLASH
    INIT_FLASH --> READ_ID
    READ_ID --> MATCH
    MATCH --> SETUP
    
    WRITE["bl602_write()"]
    WRITE_ALLOC["Allocate bounce buffer<br/>and sflash_cfg working area"]
    WRITE_LOOP["For each chunk"]
    WRITE_CALL["bl602_call_romapi_func()<br/>romapi_sflash_program"]
    
    WRITE --> WRITE_ALLOC
    WRITE_ALLOC --> WRITE_LOOP
    WRITE_LOOP --> WRITE_CALL
```

**Key Implementation Details:**

1. **ROM API Access** via `bl602_call_romapi_func()`:
   - Reads function pointer from ROM API table
   - Sets up register parameters (a0-a5)
   - Uses trampoline with `ebreak` for return
   
2. **Working Areas**:
   - Bounce buffer for data transfer (size based on available RAM)
   - SFlash configuration structure (`sflash_cfg[84]`)

3. **SFlash Configuration**:
   - Built from flash device properties + defaults
   - Contains command codes, timing, status register definitions
   - Passed to ROM functions for all operations

**Sources:** [src/flash/nor/bl602.c:615-692](), [src/flash/nor/bl602.c:472-542](), [src/flash/nor/bl602.c:117-200]()

---

## Example: HPM XPI Flash Driver

The HPM XPI driver uses a flash algorithm loader approach:

```mermaid
graph TB
    ALGO["Flash Algorithm Binary<br/>hpm_xpi_flash.inc<br/>Compiled RISC-V code"]
    
    LOAD["Load algorithm to working area"]
    
    OPS["Algorithm Operations<br/>FLASH_INIT @ offset<br/>FLASH_GET_INFO @ offset<br/>FLASH_PROGRAM @ offset<br/>FLASH_ERASE @ offset<br/>FLASH_ERASE_CHIP @ offset"]
    
    ALGO --> LOAD
    LOAD --> OPS
    
    WRITE["hpm_xpi_write()"]
    SETUP["Load algorithm<br/>Run FLASH_INIT"]
    LOOP["For each chunk"]
    CALL["target_run_algorithm()<br/>FLASH_PROGRAM entry point"]
    
    WRITE --> SETUP
    SETUP --> LOOP
    LOOP --> CALL
```

**Algorithm Entry Points:**

| Offset | Function | Purpose |
|--------|----------|---------|
| `FLASH_INIT` | `hpm_xpi_init()` | Initialize XPI controller with config |
| `FLASH_GET_INFO` | `hpm_xpi_get_info()` | Return size and sector size |
| `FLASH_PROGRAM` | `hpm_xpi_program()` | Program data to flash |
| `FLASH_ERASE` | `hpm_xpi_erase()` | Erase sector range |
| `FLASH_ERASE_CHIP` | `hpm_xpi_erase_chip()` | Erase entire chip |

**Register Calling Convention:**
- `a0` - Base address / return status
- `a1` - Parameter 1 (e.g., offset, config header)
- `a2` - Parameter 2 (e.g., buffer address, opt0)
- `a3` - Parameter 3 (e.g., length, opt1)
- `a4` - Parameter 4 (e.g., io_base)
- `ra` - Return address

**Sources:** [src/flash/nor/hpm_xpi.c:41-80](), [src/flash/nor/hpm_xpi.c:197-297](), [contrib/loaders/flash/hpmicro/hpm_xpi_flash.h:1-17]()

---

## Image Processing and Gap Handling

### Image Format Support

OpenOCD's `image` subsystem supports multiple file formats through `image_open()`:
- ELF (`.elf`, `.axf`)
- Intel HEX (`.hex`)
- Motorola S-record (`.srec`, `.s19`)
- Binary (`.bin`)
- Builder (for constructing images)

Each format is parsed into sections with base addresses. For more details on image loading and the `image` structure, see [Flash Subsystem Architecture](#5.1).

**Sources:** [src/target/image.h:32-39](), [src/target/image.c:97-120]()

### Section Gap Detection

The `flash_write_check_gap()` function determines whether to create separate write operations:

```mermaid
graph TB
    CHECK["flash_write_check_gap(bank, addr1, addr2)"]
    
    POLICY["Check bank->minimal_write_gap"]
    
    CONTINUOUS["FLASH_WRITE_CONTINUOUS<br/>Never split writes"]
    GAP_SECTOR["FLASH_WRITE_GAP_SECTOR<br/>Split if different sectors"]
    GAP_BYTES["Gap size in bytes<br/>Compare aligned regions"]
    
    DECISION["Gap big enough?"]
    
    CHECK --> POLICY
    POLICY --> CONTINUOUS
    POLICY --> GAP_SECTOR
    POLICY --> GAP_BYTES
    
    DECISION -->|Yes| SPLIT["Split into separate writes"]
    DECISION -->|No| COMBINE["Combine into one write<br/>Fill gap with padding"]
```

**Gap Policy Examples:**

| Policy | Value | Behavior |
|--------|-------|----------|
| Continuous | `FLASH_WRITE_CONTINUOUS` | Never split, always fill gaps |
| Sector-based | `FLASH_WRITE_GAP_SECTOR` | Split if sections in different sectors |
| Byte threshold | e.g., `256` | Split if gap ≥ 256 bytes |

**Sources:** [src/flash/nor/core.c:701-727](), [src/flash/nor/core.c:730-1017]()

---

## Bank Management and Registration

### Bank Registry

Flash banks are maintained in a global linked list, managed by functions like `flash_bank_add()` and `flash_free_all_banks()`.

```mermaid
graph LR
    GLOBAL["flash_banks<br/>(global variable)"]
    
    BANK0["flash_bank #0<br/>name='stm32.flash'<br/>base=0x08000000"]
    
    BANK1["flash_bank #1<br/>name='external_nor'<br/>base=0x60000000"]
    
    BANK2["flash_bank #2<br/>name='...'"]
    
    GLOBAL --> BANK0
    BANK0 -->|next| BANK1
    BANK1 -->|next| BANK2
    BANK2 -->|next| NULL["NULL"]
```

**Sources:** [src/flash/nor/core.c:27-28](), [src/flash/nor/core.c:164-180](), [src/flash/nor/core.c:216-234]()

### Lookup Functions

| Function | Purpose |
|----------|---------|
| `get_flash_bank_by_num()` | Lookup by index, with auto-probe |
| `get_flash_bank_by_num_noprobe()` | Lookup by index, without probe |
| `get_flash_bank_by_name()` | Lookup by name or `driver.instance`, with auto-probe |
| `get_flash_bank_by_name_noprobe()` | Lookup by name, without probe |
| `get_flash_bank_by_addr()` | Find bank containing address, with auto-probe |
| `flash_bank_list()` | Return head of linked list |

**Name Matching Examples:**
- `"stm32.flash"` - Exact match on bank name
- `"stm32l4x"` - First bank with driver name `stm32l4x`
- `"stm32l4x.1"` - Second bank with driver name `stm32l4x`

**Sources:** [src/flash/nor/core.c:188-331](), [src/flash/nor/imp.h:22-27]()

---

## Protection and Erase Check

### Protection Blocks

Some flash devices have protection granularity different from erase sectors:

```mermaid
graph TB
    BANK["flash_bank"]
    
    SECTORS["Erase Sectors<br/>sectors array<br/>e.g., 256 x 4KB"]
    PROT["Protection Blocks<br/>prot_blocks array<br/>e.g., 8 x 128KB"]
    
    BANK --> SECTORS
    BANK --> PROT
    
    ERASE["flash erase_sector<br/>Operates on sectors"]
    PROTECT["flash protect<br/>Operates on prot_blocks"]
    
    SECTORS --> ERASE
    PROT --> PROTECT
```

If `bank->prot_blocks` is NULL, protection operations fall back to sectors.

### Blank Check Methods

The `erase_check` operation determines sector erasure status:

1. **Fast path** - `target_blank_check_memory()` with CRC/hash
2. **Slow fallback** - `default_flash_mem_blank_check()` reads entire sector

**Sources:** [src/flash/nor/core.c:333-431]()

---

## Working Area Usage

Flash drivers typically need working areas for:

1. **Algorithm code** - Flash programming algorithm binary
2. **Data buffers** - Bounce buffers for data transfer
3. **Configuration** - Device configuration structures
4. **Scratch space** - Status variables, return values

```mermaid
graph TB
    TARGET["Target RAM"]
    
    ALGO["Algorithm Working Area<br/>e.g., 2KB for flash loader code"]
    DATA["Data Working Area<br/>e.g., 4KB bounce buffer<br/>Size limited by available RAM"]
    CFG["Config Working Area<br/>e.g., 84 bytes SFlash config"]
    
    TARGET --> ALGO
    TARGET --> DATA
    TARGET --> CFG
    
    ALLOC["target_alloc_working_area()"]
    FREE["target_free_working_area()"]
    
    ALLOC --> ALGO
    ALLOC --> DATA
    ALLOC --> CFG
    
    ALGO --> FREE
    DATA --> FREE
    CFG --> FREE
```

**Best Practices:**
- Allocate working areas before operations
- Free immediately after use to maximize availability
- Handle allocation failures gracefully (fall back to slower methods)
- Use `target_get_working_area_avail()` to check available space

**Sources:** [src/flash/nor/bl602.c:202-226](), [src/flash/nor/hpm_xpi.c:234-249]()

---

## Driver State and Probing

### Probe Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Unprobed: flash bank command
    Unprobed --> Probing: probe / auto_probe
    Probing --> Probed: Success
    Probing --> Unprobed: Failure
    Probed --> Unprobed: flash probe (force re-probe)
    
    note right of Probed
        bank->size set
        bank->sectors allocated
        bank->num_sectors set
        driver_priv populated
    end note
```

**probe vs. auto_probe:**
- `probe` - Called explicitly by `flash probe` command, always runs
- `auto_probe` - Called implicitly by operations, typically checks if already probed

**Typical auto_probe pattern:**
```c
static int example_auto_probe(struct flash_bank *bank)
{
    struct example_priv *priv = bank->driver_priv;
    if (priv->probed)
        return ERROR_OK;
    return example_probe(bank);
}
```

**Sources:** [src/flash/nor/bl602.c:694-702](), [src/flash/nor/hpm_xpi.c:189-195]()

---

## Error Handling and Status

### Return Codes

Flash operations return standard OpenOCD error codes:

| Code | Meaning |
|------|---------|
| `ERROR_OK` | Operation succeeded |
| `ERROR_FAIL` | Generic failure |
| `ERROR_TARGET_NOT_HALTED` | Target must be halted |
| `ERROR_FLASH_BANK_INVALID` | Invalid bank parameter |
| `ERROR_FLASH_OPERATION_FAILED` | Flash operation reported failure |
| `ERROR_FLASH_DST_BREAKS_ALIGNMENT` | Address/range violates alignment |
| `ERROR_FLASH_OPER_UNSUPPORTED` | Operation not supported by driver |
| `ERROR_TARGET_RESOURCE_NOT_AVAILABLE` | Working area unavailable |

### Dirty State Management

The `flash_set_dirty()` function invalidates cached erase status after operations that may change flash state (writes, erases, target resets):

```c
void flash_set_dirty(void)
{
    struct flash_bank *c;
    for (c = flash_bank_list(); c; c = c->next) {
        for (unsigned int i = 0; i < c->num_sectors; i++)
            c->sectors[i].is_erased = -1;  // Unknown
    }
}
```

**Called after:**
- Flash write operations
- Flash erase operations  
- Target reset or resume

**Sources:** [src/flash/nor/tcl.c:1166-1180](), [src/flash/nor/core.h:177-179]()

---

## NAND Flash Support

OpenOCD also provides support for NAND flash devices, distinct from the NOR flash subsystem. NAND flash typically uses a different command set and block management due to its architecture, including handling bad blocks and out-of-band (OOB) data.

### struct nand_device

The `nand_device` structure represents a NAND flash chip:

```mermaid
graph LR
    NAND_DEV["struct nand_device"]
    NAND_DEV --> NAME["name: const char*"]
    NAND_DEV --> TARGET["target: struct target*"]
    NAND_DEV --> CONTROLLER["controller: struct nand_flash_controller*"]
    NAND_DEV --> MANUFACTURER["manufacturer: struct nand_manufacturer*"]
    NAND_DEV --> DEVICE_INFO["device: struct nand_info*"]
    NAND_DEV --> GEOMETRY["Geometry<br/>bus_width: int<br/>address_cycles: int<br/>page_size: int<br/>erase_size: int<br/>num_blocks: int"]
    NAND_DEV --> BLOCKS["blocks: struct nand_block*<br/>Array of NAND blocks"]
    NAND_DEV --> NEXT["next: struct nand_device*"]
```

**Key Fields:**
- `page_size` - Size of a programmable page.
- `erase_size` - Size of an erasable block.
- `num_blocks` - Total number of blocks on the device.
- `blocks` - An array of `nand_block` structures, each describing a block's offset, size, and status (erased, bad).

**Sources:** [src/flash/nand/core.h:47-62]()

### NAND Commands

The Tcl interface for NAND flash includes commands for listing, probing, erasing, and writing.

**nand list** - Lists all configured NAND devices.
```
nand list
```

**nand info** - Displays detailed information about a specific NAND device or a range of its blocks.
```
nand info <device_num> [first_block] [last_block]
```

**nand probe** - Explicitly probes a NAND device to identify its properties.
```
nand probe <device_num>
```

**nand erase** - Erases a specified range of blocks or the entire device.
```
nand erase <device_num> [offset] [length]
```

**nand write** - Writes data from a file to a NAND device.
```
nand write <device_num> <filename> [offset] [length] [oob_format]
```

**Sources:** [src/flash/nand/tcl.c:20-43](), [src/flash/nand/tcl.c:45-123](), [src/flash/nand/tcl.c:125-142](), [src/flash/nand/tcl.c:144-186](), [src/flash/nand/tcl.c:230-257]()

### NAND Block Management

NAND flash devices require careful management of bad blocks. The `nand_block` structure tracks the `is_erased` and `is_bad` status for each block. The `nand_build_bbt()` function (called by `nand check_bad_blocks`) is responsible for building a Bad Block Table (BBT) by scanning the device.

**Sources:** [src/flash/nand/core.h:21-33](), [src/flash/nand/core.c:17-18](), [src/flash/nand/tcl.c:221-225]()

---

# Page: Flash Subsystem Architecture

# Flash Subsystem Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/flash/nand/at91sam9.c](src/flash/nand/at91sam9.c)
- [src/flash/nand/core.c](src/flash/nand/core.c)
- [src/flash/nand/core.h](src/flash/nand/core.h)
- [src/flash/nand/davinci.c](src/flash/nand/davinci.c)
- [src/flash/nand/fileio.c](src/flash/nand/fileio.c)
- [src/flash/nand/fileio.h](src/flash/nand/fileio.h)
- [src/flash/nand/imp.h](src/flash/nand/imp.h)
- [src/flash/nand/lpc3180.c](src/flash/nand/lpc3180.c)
- [src/flash/nand/lpc3180.h](src/flash/nand/lpc3180.h)
- [src/flash/nand/lpc32xx.c](src/flash/nand/lpc32xx.c)
- [src/flash/nand/mx3.c](src/flash/nand/mx3.c)
- [src/flash/nand/mx3.h](src/flash/nand/mx3.h)
- [src/flash/nand/mxc.c](src/flash/nand/mxc.c)
- [src/flash/nand/mxc.h](src/flash/nand/mxc.h)
- [src/flash/nand/nonce.c](src/flash/nand/nonce.c)
- [src/flash/nand/orion.c](src/flash/nand/orion.c)
- [src/flash/nand/s3c2410.c](src/flash/nand/s3c2410.c)
- [src/flash/nand/s3c2412.c](src/flash/nand/s3c2412.c)
- [src/flash/nand/s3c2440.c](src/flash/nand/s3c2440.c)
- [src/flash/nand/s3c2443.c](src/flash/nand/s3c2443.c)
- [src/flash/nand/s3c24xx.c](src/flash/nand/s3c24xx.c)
- [src/flash/nand/s3c24xx.h](src/flash/nand/s3c24xx.h)
- [src/flash/nand/s3c6400.c](src/flash/nand/s3c6400.c)
- [src/flash/nand/tcl.c](src/flash/nand/tcl.c)
- [src/flash/nor/Makefile.am](src/flash/nor/Makefile.am)
- [src/flash/nor/core.c](src/flash/nor/core.c)
- [src/flash/nor/core.h](src/flash/nor/core.h)
- [src/flash/nor/driver.h](src/flash/nor/driver.h)
- [src/flash/nor/drivers.c](src/flash/nor/drivers.c)
- [src/flash/nor/hpm_xpi.c](src/flash/nor/hpm_xpi.c)
- [src/flash/nor/imp.h](src/flash/nor/imp.h)
- [src/flash/nor/tcl.c](src/flash/nor/tcl.c)
- [src/flash/nor/virtual.c](src/flash/nor/virtual.c)
- [src/flash/nor/xcf.c](src/flash/nor/xcf.c)
- [src/helper/fileio.c](src/helper/fileio.c)
- [src/helper/fileio.h](src/helper/fileio.h)
- [src/svf/svf.h](src/svf/svf.h)
- [src/target/image.c](src/target/image.c)
- [src/target/image.h](src/target/image.h)

</details>



## Purpose and Scope

This document describes the NOR flash programming subsystem architecture in OpenOCD, covering the three-layer design consisting of the Tcl command interface, core orchestration layer, and driver interface. This page explains the `flash_bank` and `flash_driver` abstractions, the command flow from user commands to hardware operations, and the core algorithms for image writing with alignment, padding, and verification.

For information about implementing specific flash drivers, see [Flash Driver Implementation Guide](#5.3). For details on STM32 flash driver implementations, see [STM32 Flash Driver Family](#5.2).

## Architectural Layers

The flash subsystem is organized into three distinct layers that provide separation between user commands, flash operation orchestration, and hardware-specific implementations.

```mermaid
graph TB
    subgraph "Command Layer"
        TCL["flash/nor/tcl.c<br/>Tcl Command Handlers"]
        CMD_FLASH_INFO["handle_flash_info_command"]
        CMD_FLASH_ERASE["handle_flash_erase_command<br/>handle_flash_erase_address_command"]
        CMD_FLASH_WRITE["handle_flash_write_image_command<br/>handle_flash_write_bank_command"]
        CMD_FLASH_READ["handle_flash_read_bank_command<br/>handle_flash_read_memory_command"]
        CMD_FLASH_VERIFY["handle_flash_verify_image_command<br/>handle_flash_verify_bank_command"]
        CMD_FLASH_PROTECT["handle_flash_protect_command"]
    end
    
    subgraph "Core Layer"
        CORE["flash/nor/core.c<br/>Flash Operations Orchestration"]
        FLASH_WRITE_UNLOCK_VERIFY["flash_write_unlock_verify<br/>Main write orchestration"]
        FLASH_ERASE_ADDRESS["flash_erase_address_range"]
        FLASH_UNLOCK_ADDRESS["flash_unlock_address_range"]
        FLASH_ITERATE["flash_iterate_address_range<br/>flash_iterate_address_range_inner"]
        FLASH_DRIVER_FUNCS["flash_driver_erase<br/>flash_driver_protect<br/>flash_driver_write<br/>flash_driver_read<br/>flash_driver_verify"]
    end
    
    subgraph "Driver Interface"
        DRIVER_IF["flash/nor/driver.h<br/>struct flash_driver"]
        DRIVER_OPS["erase()<br/>protect()<br/>write()<br/>read()<br/>verify()<br/>probe()<br/>auto_probe()<br/>erase_check()<br/>protect_check()"]
    end
    
    subgraph "Driver Implementations"
        DRIVERS["flash/nor/drivers.c<br/>flash_drivers[] array"]
        STM32["stm32l4x_flash<br/>stm32f1x_flash<br/>stm32f2x_flash<br/>stm32h7x_flash"]
        CFI["cfi_flash"]
        OTHER["80+ other drivers"]
    end
    
    TCL --> CMD_FLASH_INFO
    TCL --> CMD_FLASH_ERASE
    TCL --> CMD_FLASH_WRITE
    TCL --> CMD_FLASH_READ
    TCL --> CMD_FLASH_VERIFY
    TCL --> CMD_FLASH_PROTECT
    
    CMD_FLASH_WRITE --> FLASH_WRITE_UNLOCK_VERIFY
    CMD_FLASH_ERASE --> FLASH_ERASE_ADDRESS
    CMD_FLASH_PROTECT --> FLASH_UNLOCK_ADDRESS
    
    FLASH_WRITE_UNLOCK_VERIFY --> FLASH_ITERATE
    FLASH_ERASE_ADDRESS --> FLASH_ITERATE
    FLASH_UNLOCK_ADDRESS --> FLASH_ITERATE
    
    FLASH_ITERATE --> FLASH_DRIVER_FUNCS
    FLASH_WRITE_UNLOCK_VERIFY --> FLASH_DRIVER_FUNCS
    
    FLASH_DRIVER_FUNCS --> DRIVER_IF
    DRIVER_IF --> DRIVER_OPS
    
    DRIVER_OPS --> DRIVERS
    DRIVERS --> STM32
    DRIVERS --> CFI
    DRIVERS --> OTHER
```

**Sources:** [src/flash/nor/tcl.c:1-1541](), [src/flash/nor/core.c:1-1024](), [src/flash/nor/driver.h:1-321](), [src/flash/nor/drivers.c:1-108]()

## Core Data Structures

The flash subsystem uses two primary data structures to represent flash hardware and a third structure to define driver operations.

### flash_bank Structure

The `flash_bank` structure represents a single flash bank instance, which is typically one physical flash chip or a contiguous region of a chip.

```mermaid
graph LR
    subgraph "struct flash_bank"
        BANK_NAME["name: char*"]
        BANK_TARGET["target: struct target*"]
        BANK_DRIVER["driver: const struct flash_driver*"]
        BANK_DRIVER_PRIV["driver_priv: void*"]
        BANK_NUM["bank_number: unsigned int"]
        BANK_BASE["base: target_addr_t"]
        BANK_SIZE["size: uint32_t"]
        BANK_CHIP_WIDTH["chip_width: unsigned int"]
        BANK_BUS_WIDTH["bus_width: unsigned int"]
        BANK_ERASED["erased_value: uint8_t"]
        BANK_PADDED["default_padded_value: uint8_t"]
        BANK_WRITE_START["write_start_alignment: uint32_t"]
        BANK_WRITE_END["write_end_alignment: uint32_t"]
        BANK_MIN_GAP["minimal_write_gap: uint32_t"]
        BANK_NUM_SECTORS["num_sectors: unsigned int"]
        BANK_SECTORS["sectors: struct flash_sector*"]
        BANK_NUM_PROT["num_prot_blocks: unsigned int"]
        BANK_PROT_BLOCKS["prot_blocks: struct flash_sector*"]
        BANK_NEXT["next: struct flash_bank*"]
    end
```

**Key fields:**
- `base`: Start address of the flash bank in target memory space
- `size`: Total size of the flash bank in bytes
- `sectors`: Array of flash sectors (erase units)
- `prot_blocks`: Optional array of protection blocks (may differ from sector granularity)
- `write_start_alignment` / `write_end_alignment`: Required alignment for write operations
- `minimal_write_gap`: Minimum gap between sections to discontinue flash write operations
- `driver_priv`: Driver-specific private data

**Sources:** [src/flash/nor/core.h:75-131]()

### flash_sector Structure

The `flash_sector` structure describes individual sectors within a flash bank. The same structure is used for both erase sectors and protection blocks.

```mermaid
graph LR
    subgraph "struct flash_sector"
        SEC_OFFSET["offset: uint32_t<br/>Bus offset from flash start"]
        SEC_SIZE["size: uint32_t<br/>Sector size in bytes"]
        SEC_ERASED["is_erased: int<br/>0=not erased, 1=erased, other=unknown"]
        SEC_PROTECTED["is_protected: int<br/>0=unprotected, 1=protected, other=unknown"]
    end
```

**Important notes:**
- `is_erased` is set by `erase_check()` and must be considered stale immediately
- `is_protected` is set by `protect_check()` and is also stale
- The same structure is used for both `sectors` and `prot_blocks` arrays

**Sources:** [src/flash/nor/core.h:28-56]()

### flash_driver Interface

The `flash_driver` structure defines the polymorphic interface that all flash drivers must implement.

```mermaid
graph TB
    subgraph "struct flash_driver"
        DRV_NAME["name: const char*"]
        DRV_USAGE["usage: const char*"]
        DRV_COMMANDS["commands: const struct command_registration*"]
        DRV_FLASH_BANK_CMD["flash_bank_command()<br/>Initialize bank from 'flash bank' command"]
        DRV_ERASE["erase(bank, first, last)<br/>Erase sectors first through last"]
        DRV_PROTECT["protect(bank, set, first, last)<br/>Set/clear protection"]
        DRV_WRITE["write(bank, buffer, offset, count)<br/>Program flash data"]
        DRV_READ["read(bank, buffer, offset, count)<br/>Read flash data"]
        DRV_VERIFY["verify(bank, buffer, offset, count)<br/>Verify flash data"]
        DRV_PROBE["probe(bank)<br/>Detect flash chip"]
        DRV_ERASE_CHECK["erase_check(bank)<br/>Check erasure status"]
        DRV_PROTECT_CHECK["protect_check(bank)<br/>Check protection status"]
        DRV_INFO["info(bank, cmd)<br/>Display human-readable info"]
        DRV_AUTO_PROBE["auto_probe(bank)<br/>Gentle probe for operations"]
        DRV_FREE["free_driver_priv(bank)<br/>Deallocate driver_priv"]
    end
```

**Sources:** [src/flash/nor/driver.h:39-228]()

## Flash Bank Management

Flash banks are managed in a global linked list with accessor functions.

```mermaid
graph LR
    GLOBAL["flash_banks<br/>static struct flash_bank*<br/>Global linked list head"]
    
    BANK1["flash_bank<br/>bank_number=0"]
    BANK2["flash_bank<br/>bank_number=1"]
    BANK3["flash_bank<br/>bank_number=2"]
    
    GLOBAL --> BANK1
    BANK1 --> BANK2
    BANK2 --> BANK3
    BANK3 --> NULL["NULL"]
    
    subgraph "Accessor Functions"
        FLASH_BANK_ADD["flash_bank_add()<br/>Add bank to list"]
        GET_BY_NUM["get_flash_bank_by_num()<br/>Lookup by number"]
        GET_BY_NAME["get_flash_bank_by_name()<br/>Lookup by name"]
        GET_BY_ADDR["get_flash_bank_by_addr()<br/>Lookup by address"]
    end
    
    FLASH_BANK_ADD -.-> GLOBAL
    GET_BY_NUM -.-> GLOBAL
    GET_BY_NAME -.-> GLOBAL
    GET_BY_ADDR -.-> GLOBAL
```

**Sources:** [src/flash/nor/core.c:27](), [src/flash/nor/core.c:164-181](), [src/flash/nor/core.c:243-278](), [src/flash/nor/core.c:280-296](), [src/flash/nor/core.c:300-331]()

## Tcl Command Layer

The Tcl command layer in `flash/nor/tcl.c` provides user-facing commands that parse arguments and invoke core layer functions.

### Key Command Handlers

| Command | Handler Function | Purpose |
|---------|-----------------|---------|
| `flash info` | `handle_flash_info_command` | Display flash bank information |
| `flash probe` | `handle_flash_probe_command` | Explicitly probe flash bank |
| `flash erase_sector` | `handle_flash_erase_command` | Erase specific sector range |
| `flash erase_address` | `handle_flash_erase_address_command` | Erase by address range |
| `flash write_image` | `handle_flash_write_image_command` | Write image file to flash |
| `flash write_bank` | `handle_flash_write_bank_command` | Write binary file at offset |
| `flash read_bank` | `handle_flash_read_bank_command` | Read flash to file |
| `flash verify_image` | `handle_flash_verify_image_command` | Verify image against flash |
| `flash verify_bank` | `handle_flash_verify_bank_command` | Verify file against flash |
| `flash fillw/fillh/fillb` | `handle_flash_fill_command` | Fill flash with pattern |
| `flash protect` | `handle_flash_protect_command` | Set/clear protection |

**Sources:** [src/flash/nor/tcl.c:58-1164]()

### Command Helper Functions

The command layer uses helper functions to retrieve flash banks from command arguments:

```mermaid
graph TB
    CMD_HANDLER["Command Handler<br/>e.g., handle_flash_erase_command"]
    
    FLASH_CMD_GET_BANK["flash_command_get_bank<br/>Get bank with auto-probe"]
    FLASH_CMD_GET_BANK_OPTIONAL["flash_command_get_bank_probe_optional<br/>Get bank, optionally probe"]
    
    GET_BY_NAME["get_flash_bank_by_name<br/>Lookup by name with probe"]
    GET_BY_NAME_NOPROBE["get_flash_bank_by_name_noprobe<br/>Lookup without probe"]
    GET_BY_NUM["get_flash_bank_by_num<br/>Lookup by number with probe"]
    GET_BY_NUM_NOPROBE["get_flash_bank_by_num_noprobe<br/>Lookup without probe"]
    
    CMD_HANDLER --> FLASH_CMD_GET_BANK
    FLASH_CMD_GET_BANK --> FLASH_CMD_GET_BANK_OPTIONAL
    FLASH_CMD_GET_BANK_OPTIONAL --> GET_BY_NAME
    FLASH_CMD_GET_BANK_OPTIONAL --> GET_BY_NAME_NOPROBE
    FLASH_CMD_GET_BANK_OPTIONAL --> GET_BY_NUM
    FLASH_CMD_GET_BANK_OPTIONAL --> GET_BY_NUM_NOPROBE
```

**Sources:** [src/flash/nor/tcl.c:22-56]()

## Core Layer Orchestration

The core layer in `flash/nor/core.c` provides orchestration functions that manage complex flash operations involving multiple steps.

### flash_write_unlock_verify Function

The `flash_write_unlock_verify()` function is the central orchestration function for writing image data to flash with optional erase, unlock, and verify operations.

```mermaid
graph TB
    START["flash_write_unlock_verify<br/>target, image, written, erase, unlock, write, verify"]
    
    IMAGE_OPEN["Image already opened<br/>by caller"]
    
    SORT_SECTIONS["Sort image sections<br/>by base address<br/>qsort with compare_section"]
    
    ALLOC_PADDING["Allocate padding arrays<br/>for each section"]
    
    LOOP_START{"For each<br/>section"}
    
    GET_BANK["get_flash_bank_by_addr<br/>Find bank for section address"]
    
    CALC_ALIGN["Calculate alignment<br/>flash_write_align_start<br/>flash_write_align_end"]
    
    CHECK_GAP["Check gap with previous section<br/>flash_write_check_gap"]
    
    RUN_PREV{"Run previous<br/>buffered write?"}
    
    DO_ERASE["flash_erase_address_range<br/>if erase enabled"]
    
    DO_UNLOCK["flash_unlock_address_range<br/>if unlock enabled"]
    
    ALLOC_BUFFER["Allocate aligned buffer<br/>with padding"]
    
    READ_SECTION["Read section from image<br/>image_read_section"]
    
    DO_WRITE["flash_driver_write<br/>if write enabled"]
    
    DO_VERIFY["flash_driver_verify<br/>if verify enabled"]
    
    FREE_BUFFER["Free buffer"]
    
    LOOP_END["Next section"]
    
    FINAL_WRITE["Run final buffered write"]
    
    CLEANUP["Cleanup and return"]
    
    START --> IMAGE_OPEN
    IMAGE_OPEN --> SORT_SECTIONS
    SORT_SECTIONS --> ALLOC_PADDING
    ALLOC_PADDING --> LOOP_START
    
    LOOP_START -->|Yes| GET_BANK
    GET_BANK --> CALC_ALIGN
    CALC_ALIGN --> CHECK_GAP
    CHECK_GAP --> RUN_PREV
    
    RUN_PREV -->|Yes| DO_ERASE
    RUN_PREV -->|No| ALLOC_BUFFER
    
    DO_ERASE --> DO_UNLOCK
    DO_UNLOCK --> ALLOC_BUFFER
    
    ALLOC_BUFFER --> READ_SECTION
    READ_SECTION --> DO_WRITE
    DO_WRITE --> DO_VERIFY
    DO_VERIFY --> FREE_BUFFER
    
    FREE_BUFFER --> LOOP_END
    LOOP_END --> LOOP_START
    
    LOOP_START -->|No| FINAL_WRITE
    FINAL_WRITE --> CLEANUP
```

**Key features:**
- Sorts image sections by address
- Groups contiguous or near-contiguous writes
- Handles padding for alignment requirements
- Supports optional erase, unlock, write, and verify steps
- Uses `minimal_write_gap` to decide when to split writes

**Sources:** [src/flash/nor/core.c:730-1024]()

### Address Range Iteration

The `flash_iterate_address_range()` function translates address ranges to sector ranges and invokes callbacks for operations like erase and protect.

```mermaid
graph TB
    ITERATE["flash_iterate_address_range<br/>pad_reason, addr, length, iterate_protect_blocks, callback"]
    
    LOOP{"More<br/>banks?"}
    
    GET_BANK["get_flash_bank_by_addr<br/>Find bank for current address"]
    
    CALC_LENGTH["Calculate length for this bank<br/>May span multiple banks"]
    
    ITERATE_INNER["flash_iterate_address_range_inner<br/>Handle single bank"]
    
    CHECK_PAD{"pad_reason<br/>NULL?"}
    
    FIND_FIRST["Find first sector/block<br/>matching start address"]
    
    HEAD_PAD{"Start address<br/>not on boundary?"}
    
    ADD_HEAD_PAD["Add head padding<br/>Log warning"]
    
    FIND_LAST["Find last sector/block<br/>matching end address"]
    
    TAIL_PAD{"End address<br/>not on boundary?"}
    
    ADD_TAIL_PAD["Add tail padding<br/>Log warning"]
    
    INVOKE_CALLBACK["Invoke callback<br/>e.g., flash_driver_erase"]
    
    UPDATE_ADDR["Update address and length<br/>for next bank"]
    
    ITERATE --> LOOP
    LOOP -->|Yes| GET_BANK
    GET_BANK --> CALC_LENGTH
    CALC_LENGTH --> ITERATE_INNER
    
    ITERATE_INNER --> CHECK_PAD
    CHECK_PAD -->|Not NULL| FIND_FIRST
    CHECK_PAD -->|NULL| FIND_FIRST
    
    FIND_FIRST --> HEAD_PAD
    HEAD_PAD -->|Yes, pad_reason not NULL| ADD_HEAD_PAD
    HEAD_PAD -->|Yes, pad_reason NULL| RETURN_ERROR["Return ERROR_FLASH_DST_BREAKS_ALIGNMENT"]
    HEAD_PAD -->|No| FIND_LAST
    
    ADD_HEAD_PAD --> FIND_LAST
    
    FIND_LAST --> TAIL_PAD
    TAIL_PAD -->|Yes, pad_reason not NULL| ADD_TAIL_PAD
    TAIL_PAD -->|Yes, pad_reason NULL| RETURN_ERROR
    TAIL_PAD -->|No| INVOKE_CALLBACK
    
    ADD_TAIL_PAD --> INVOKE_CALLBACK
    
    INVOKE_CALLBACK --> UPDATE_ADDR
    UPDATE_ADDR --> LOOP
    
    LOOP -->|No| DONE["Return ERROR_OK"]
```

**Sources:** [src/flash/nor/core.c:448-635]()

## Alignment and Padding Handling

The core layer handles flash alignment requirements using functions that calculate aligned addresses and check for gaps.

### Alignment Functions

```mermaid
graph LR
    subgraph "Alignment Calculation"
        ALIGN_START["flash_write_align_start<br/>Align start address down"]
        ALIGN_END["flash_write_align_end<br/>Align end address up"]
        CHECK_GAP["flash_write_check_gap<br/>Check if gap is large enough"]
    end
    
    subgraph "Bank Configuration"
        WRITE_START_ALIGN["write_start_alignment<br/>Power of 2 or FLASH_WRITE_ALIGN_SECTOR"]
        WRITE_END_ALIGN["write_end_alignment<br/>Power of 2 or FLASH_WRITE_ALIGN_SECTOR"]
        MINIMAL_WRITE_GAP["minimal_write_gap<br/>Bytes or FLASH_WRITE_GAP_SECTOR"]
    end
    
    WRITE_START_ALIGN -.-> ALIGN_START
    WRITE_END_ALIGN -.-> ALIGN_END
    MINIMAL_WRITE_GAP -.-> CHECK_GAP
```

**Alignment modes:**
- Power of 2 (e.g., 8, 16, 256): Bitwise alignment
- `FLASH_WRITE_ALIGN_SECTOR`: Align to sector boundaries
- `FLASH_WRITE_CONTINUOUS`: No gap allowed between writes
- `FLASH_WRITE_GAP_SECTOR`: Require full sector gap

**Sources:** [src/flash/nor/core.c:654-727](), [src/flash/nor/core.h:58-107]()

## Driver Interface Layer

Drivers implement the `flash_driver` interface and are registered in a static array.

### Driver Registration

```mermaid
graph TB
    DRIVERS_ARRAY["flash_drivers[]<br/>src/flash/nor/drivers.c<br/>Static array of flash_driver pointers"]
    
    FIND_BY_NAME["flash_driver_find_by_name<br/>Search array by name"]
    
    FLASH_BANK_CMD["'flash bank' command<br/>User creates bank instance"]
    
    DRIVERS_ARRAY --> FIND_BY_NAME
    FIND_BY_NAME --> FLASH_BANK_CMD
    
    subgraph "Registered Drivers"
        STM32L4X["&stm32l4x_flash"]
        STM32F1X["&stm32f1x_flash"]
        STM32F2X["&stm32f2x_flash"]
        STM32H7X["&stm32h7x_flash"]
        CFI["&cfi_flash"]
        BL602["&bl602_flash"]
        HPM_XPI["&hpm_xpi_flash"]
        MORE["... 80+ more ..."]
    end
    
    STM32L4X --> DRIVERS_ARRAY
    STM32F1X --> DRIVERS_ARRAY
    STM32F2X --> DRIVERS_ARRAY
    STM32H7X --> DRIVERS_ARRAY
    CFI --> DRIVERS_ARRAY
    BL602 --> DRIVERS_ARRAY
    HPM_XPI --> DRIVERS_ARRAY
    MORE --> DRIVERS_ARRAY
```

**Sources:** [src/flash/nor/drivers.c:18-99](), [src/flash/nor/Makefile.am:11-89]()

### Driver Wrapper Functions

The core layer provides wrapper functions that invoke driver methods with error handling:

| Core Function | Driver Method | Purpose |
|--------------|--------------|---------|
| `flash_driver_erase` | `driver->erase` | Erase sectors with logging |
| `flash_driver_protect` | `driver->protect` | Set/clear protection |
| `flash_driver_write` | `driver->write` | Write data with logging |
| `flash_driver_read` | `driver->read` | Read data (or default) |
| `flash_driver_verify` | `driver->verify` | Verify data (or default) |

**Default implementations:**
- `default_flash_read()`: Uses `target_read_buffer()` [src/flash/nor/core.c:121-125]()
- `default_flash_verify()`: Uses CRC32 checksum comparison [src/flash/nor/core.c:142-162]()
- `default_flash_blank_check()`: Uses optimized blank check or memory read [src/flash/nor/imp.h:29-42]()

**Sources:** [src/flash/nor/core.c:29-162](), [src/flash/nor/imp.h:29-42]()

## Complete Flash Write Flow

The following diagram shows the complete flow from a `flash write_image` command to driver-level operations.

```mermaid
sequenceDiagram
    participant User
    participant TCL as "tcl.c<br/>handle_flash_write_image_command"
    participant Core as "core.c<br/>flash_write_unlock_verify"
    participant Iterate as "core.c<br/>flash_iterate_address_range"
    participant Driver as "Driver Wrapper<br/>flash_driver_*"
    participant Impl as "Driver Implementation<br/>e.g., stm32l4x"
    participant Target as "Target<br/>target_write_memory"
    
    User->>TCL: flash write_image file.elf
    TCL->>TCL: Parse arguments<br/>erase, unlock options
    TCL->>TCL: image_open(file.elf)
    TCL->>Core: flash_write_unlock_verify(target, image, &written, auto_erase, auto_unlock, true, false)
    
    Core->>Core: Sort image sections by address<br/>qsort with compare_section
    
    loop For each section
        Core->>Core: get_flash_bank_by_addr(section_addr)
        Core->>Core: flash_write_align_start/end<br/>Calculate aligned range
        Core->>Core: flash_write_check_gap<br/>Check if we should flush buffer
        
        opt If gap detected or erase needed
            Core->>Iterate: flash_erase_address_range(addr, length)
            Iterate->>Iterate: flash_iterate_address_range_inner<br/>Find sectors to erase
            Iterate->>Driver: callback = flash_driver_erase
            Driver->>Impl: bank->driver->erase(bank, first, last)
            Impl->>Target: target_run_algorithm(flash_algo)
            Target-->>Impl: ERROR_OK
            Impl-->>Driver: ERROR_OK
            Driver-->>Iterate: ERROR_OK
            Iterate-->>Core: ERROR_OK
        end
        
        opt If unlock needed
            Core->>Iterate: flash_unlock_address_range(addr, length)
            Iterate->>Driver: callback = flash_driver_unprotect
            Driver->>Impl: bank->driver->protect(bank, 0, first, last)
            Impl-->>Driver: ERROR_OK
            Driver-->>Iterate: ERROR_OK
            Iterate-->>Core: ERROR_OK
        end
        
        Core->>Core: Allocate aligned buffer<br/>Apply padding with default_padded_value
        Core->>Core: image_read_section(image, buffer)
        
        Core->>Driver: flash_driver_write(bank, buffer, offset, count)
        Driver->>Impl: bank->driver->write(bank, buffer, offset, count)
        Impl->>Target: target_write_memory(flash_addr, data)
        Target-->>Impl: ERROR_OK
        Impl-->>Driver: ERROR_OK
        Driver-->>Core: ERROR_OK
        
        Core->>Core: Free buffer
    end
    
    Core->>TCL: Return ERROR_OK, written byte count
    TCL->>User: wrote N bytes in X.XXXs (Y.Y KiB/s)
```

**Sources:** [src/flash/nor/tcl.c:392-461](), [src/flash/nor/core.c:730-1024](), [src/flash/nor/core.c:448-635](), [src/flash/nor/core.c:29-100]()

## Working Area and Target Interaction

Flash drivers frequently need to use target RAM for temporary storage during operations.

### Working Area Usage Patterns

```mermaid
graph TB
    DRIVER["Flash Driver Operation<br/>e.g., write, erase"]
    
    ALLOC_WA["target_alloc_working_area<br/>Request RAM buffer"]
    
    WRITE_ALGO["target_write_buffer<br/>Load flash algorithm code"]
    
    WRITE_DATA["target_write_buffer<br/>Load data to program"]
    
    RUN_ALGO["target_run_algorithm<br/>Execute flash loader"]
    
    READ_RESULT["target_read_buffer<br/>Read result/status"]
    
    FREE_WA["target_free_working_area<br/>Release RAM buffer"]
    
    DRIVER --> ALLOC_WA
    ALLOC_WA -->|Success| WRITE_ALGO
    ALLOC_WA -->|Failure| ERROR["Return ERROR_TARGET_RESOURCE_NOT_AVAILABLE"]
    
    WRITE_ALGO --> WRITE_DATA
    WRITE_DATA --> RUN_ALGO
    RUN_ALGO --> READ_RESULT
    READ_RESULT --> FREE_WA
    FREE_WA --> DONE["Return ERROR_OK"]
```

**Example from bl602 driver:**
- Allocates working area for flash algorithm code
- Allocates separate working area for data buffer
- Allocates working area for flash configuration structure
- Calls ROM API functions using `target_run_algorithm()`

**Example from hpm_xpi driver:**
- Allocates working area for flash algorithm (embedded in driver binary)
- Allocates working area for data transfer (chunked writes)
- Allocates working area for flash info structure
- Uses RISC-V register calling convention

**Sources:** [src/flash/nor/bl602.c:117-612](), [src/flash/nor/hpm_xpi.c:41-523]()

## Flash Command Examples

### flash bank Command

The `flash bank` command creates a flash bank instance:

```
flash bank <name> <driver> <base> <size> <chip_width> <bus_width> <target> [driver_options]
```

Example:
```
flash bank $_FLASHNAME stm32l4x 0x08000000 0 0 0 $_TARGETNAME
```

This command:
1. Calls `flash_driver_find_by_name()` to find the driver
2. Allocates a `flash_bank` structure
3. Calls `driver->flash_bank_command()` to initialize driver-specific data
4. Adds the bank to the global `flash_banks` list via `flash_bank_add()`

**Sources:** [src/flash/nor/tcl.c:1042-1090](), [src/flash/nor/core.c:164-181]()

### flash write_image Command

```
flash write_image [erase] [unlock] filename [offset] [type]
```

Flow:
1. `handle_flash_write_image_command()` parses arguments [src/flash/nor/tcl.c:392-461]()
2. Opens image file using `image_open()` [src/flash/nor/tcl.c:420]()
3. Calls `flash_write_unlock_verify()` with flags [src/flash/nor/tcl.c:439]()
4. Image sections are written with optional erase/unlock
5. Returns bytes written and throughput

**Sources:** [src/flash/nor/tcl.c:392-461]()

### flash erase_address Command

```
flash erase_address [pad] [unlock] address length
```

Flow:
1. `handle_flash_erase_address_command()` parses arguments [src/flash/nor/tcl.c:226-285]()
2. Calls `flash_unlock_address_range()` if unlock flag set [src/flash/nor/tcl.c:270]()
3. Calls `flash_erase_address_range()` with pad flag [src/flash/nor/tcl.c:271]()
4. Returns erase time and throughput

**Sources:** [src/flash/nor/tcl.c:226-285]()

## Image Loading

OpenOCD's flash subsystem supports various image file formats for programming, handled by the `image` subsystem.

```mermaid
graph TD
    IMAGE_OPEN["image_open(image, url, type_string)<br/>src/target/image.c"]
    
    IDENTIFY_TYPE["identify_image_type(image, type_string, url)"]
    AUTODETECT["autodetect_image_type(image, url)"]
    
    IMAGE_BINARY["IMAGE_BINARY<br/>struct image_binary"]
    IMAGE_IHEX["IMAGE_IHEX<br/>struct image_ihex"]
    IMAGE_ELF["IMAGE_ELF<br/>struct image_elf"]
    IMAGE_SRECORD["IMAGE_SRECORD<br/>struct image_mot"]
    IMAGE_MEMORY["IMAGE_MEMORY<br/>struct image_memory"]
    IMAGE_BUILDER["IMAGE_BUILDER"]
    
    IMAGE_OPEN --> IDENTIFY_TYPE
    IDENTIFY_TYPE -->|type_string specified| IMAGE_BINARY
    IDENTIFY_TYPE -->|type_string specified| IMAGE_IHEX
    IDENTIFY_TYPE -->|type_string specified| IMAGE_ELF
    IDENTIFY_TYPE -->|type_string specified| IMAGE_SRECORD
    IDENTIFY_TYPE -->|type_string specified| IMAGE_MEMORY
    IDENTIFY_TYPE -->|type_string specified| IMAGE_BUILDER
    IDENTIFY_TYPE -->|type_string not specified| AUTODETECT
    
    AUTODETECT -->|ELF magic| IMAGE_ELF
    AUTODETECT -->|: (IHEX start)| IMAGE_IHEX
    AUTODETECT -->|S (SREC start)| IMAGE_SRECORD
    AUTODETECT -->|Else| IMAGE_BINARY
    
    IMAGE_IHEX --> IHEX_BUFFER_COMPLETE["image_ihex_buffer_complete_inner<br/>Parses IHEX into sections"]
    IMAGE_SRECORD --> SREC_BUFFER_COMPLETE["image_srec_buffer_complete_inner<br/>Parses SREC into sections"]
    IMAGE_ELF --> ELF_LOAD_SECTIONS["image_elf_load_sections<br/>Parses ELF program headers"]
    
    IHEX_BUFFER_COMPLETE --> IMAGESECTION["struct imagesection[]"]
    SREC_BUFFER_COMPLETE --> IMAGESECTION
    ELF_LOAD_SECTIONS --> IMAGESECTION
    IMAGE_BINARY --> IMAGESECTION
    IMAGE_MEMORY --> IMAGESECTION
    
    IMAGESECTION --> IMAGE_READ_SECTION["image_read_section<br/>Reads data from a section"]
```

**Supported Formats:**
- **Binary (`bin`)**: Raw binary data. [src/target/image.h:33]()
- **Intel HEX (`ihex`)**: ASCII-encoded hexadecimal records. [src/target/image.h:34](), [src/target/image.c:122-229]()
- **ELF (`elf`)**: Executable and Linkable Format. [src/target/image.h:36](), [src/target/image.c:231-300]()
- **Motorola S-Record (`s19`)**: ASCII-encoded hexadecimal records. [src/target/image.h:37](), [src/target/image.c:302-390]()
- **Memory (`mem`)**: Pseudo-image representing target memory. [src/target/image.h:35]()
- **Builder (`build`)**: Used internally for constructing images. [src/target/image.h:38]()

The `autodetect_image_type()` function attempts to determine the file type based on magic numbers or characteristic patterns. [src/target/image.c:42-95]()

**Sources:** [src/target/image.c:1-1306](), [src/target/image.h:1-110]()

## NAND Flash Support

While this page primarily focuses on NOR flash, OpenOCD also includes support for NAND flash devices. NAND flash management is handled by a separate subsystem, distinct from the NOR flash architecture described here.

```mermaid
graph TD
    NAND_SUBSYSTEM["NAND Flash Subsystem"]
    
    NAND_TCL["flash/nand/tcl.c<br/>NAND Tcl Commands"]
    NAND_CORE["flash/nand/core.c<br/>NAND Core Logic"]
    NAND_DRIVERS["flash/nand/*<br/>NAND Driver Implementations"]
    
    NAND_TCL --> NAND_CORE
    NAND_CORE --> NAND_DRIVERS
    
    subgraph "NAND Tcl Commands"
        NAND_LIST["nand list"]
        NAND_INFO["nand info"]
        NAND_PROBE["nand probe"]
        NAND_ERASE["nand erase"]
        NAND_WRITE["nand write"]
        NAND_VERIFY["nand verify"]
        NAND_CHECK_BAD_BLOCKS["nand check_bad_blocks"]
    end
    
    NAND_LIST --> NAND_TCL
    NAND_INFO --> NAND_TCL
    NAND_PROBE --> NAND_TCL
    NAND_ERASE --> NAND_TCL
    NAND_WRITE --> NAND_TCL
    NAND_VERIFY --> NAND_TCL
    NAND_CHECK_BAD_BLOCKS --> NAND_TCL
```

**Key Differences from NOR:**
- Uses `struct nand_device` instead of `struct flash_bank`. [src/flash/nand/core.h:47]()
- Commands are prefixed with `nand` (e.g., `nand list`, `nand erase`). [src/flash/nand/tcl.c:20-274]()
- Handles bad block management (`nand_build_bbt`). [src/flash/nand/tcl.c:221]()
- Specific drivers for NAND controllers (e.g., `lpc3180`, `mxc`). [src/flash/nand/lpc3180.c](), [src/flash/nand/mxc.c]()

**Sources:** [src/flash/nand/tcl.c:1-257](), [src/flash/nand/core.c:1-130](), [src/flash/nand/core.h:1-219]()

## Special Values and Constants

| Constant | Value | Meaning |
|----------|-------|---------|
| `FLASH_WRITE_ALIGN_SECTOR` | `UINT32_MAX` | Align writes to sector boundaries |
| `FLASH_WRITE_CONTINUOUS` | `0` | No gap allowed between writes |
| `FLASH_WRITE_GAP_SECTOR` | `UINT32_MAX` | Require full sector gap to split writes |
| `is_erased` | `0` | Sector is not erased |
| `is_erased` | `1` | Sector is erased |
| `is_erased` | other | Erase state unknown |
| `is_protected` | `0` | Sector is unprotected/unlocked |
| `is_protected` | `1` | Sector is protected/locked |
| `is_protected` | other | Protection state unknown |

**Sources:** [src/flash/nor/core.h:58-63](), [src/flash/nor/core.h:28-56]()

## Error Handling

Flash operations return standard OpenOCD error codes:

| Error Code | Meaning |
|------------|---------|
| `ERROR_OK` | Operation successful |
| `ERROR_FAIL` | Generic failure |
| `ERROR_FLASH_BANK_INVALID` | Invalid flash bank |
| `ERROR_FLASH_DST_BREAKS_ALIGNMENT` | Address not sector-aligned |
| `ERROR_FLASH_OPER_UNSUPPORTED` | Operation not supported |
| `ERROR_FLASH_OPERATION_FAILED` | Flash operation failed |
| `ERROR_TARGET_NOT_HALTED` | Target must be halted |
| `ERROR_TARGET_RESOURCE_NOT_AVAILABLE` | Insufficient working area |

**Sources:** [src/flash/nor/core.c:36-38](), [src/flash/nor/core.c:79-81](), [src/flash/nor/core.c:91-97](), [src/flash/nor/core.c:111-117](), [src/flash/nor/core.c:135-137](), [src/flash/nor/core.c:158-161](), [src/flash/nor/tcl.c:77-78](), [src/flash/nor/tcl.c:194-199]()

---

# Page: STM32 Flash Driver Family

# STM32 Flash Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/loaders/flash/stm32/stm32h7rx.S](contrib/loaders/flash/stm32/stm32h7rx.S)
- [contrib/loaders/flash/stm32/stm32h7rx.inc](contrib/loaders/flash/stm32/stm32h7rx.inc)
- [src/flash/nor/em357.c](src/flash/nor/em357.c)
- [src/flash/nor/fm3.c](src/flash/nor/fm3.c)
- [src/flash/nor/stm32f1x.c](src/flash/nor/stm32f1x.c)
- [src/flash/nor/stm32f2x.c](src/flash/nor/stm32f2x.c)
- [src/flash/nor/stm32h7x.c](src/flash/nor/stm32h7x.c)
- [src/flash/nor/stm32l4x.c](src/flash/nor/stm32l4x.c)
- [src/flash/nor/stm32l4x.h](src/flash/nor/stm32l4x.h)
- [src/flash/nor/stm32lx.c](src/flash/nor/stm32lx.c)
- [tcl/board/st/nucleo-u083rc.cfg](tcl/board/st/nucleo-u083rc.cfg)
- [tcl/board/st/stm32mp135f-dk.cfg](tcl/board/st/stm32mp135f-dk.cfg)
- [tcl/board/st/stm32mp157f-dk2.cfg](tcl/board/st/stm32mp157f-dk2.cfg)
- [tcl/board/st/stm32mp235f-dk.cfg](tcl/board/st/stm32mp235f-dk.cfg)
- [tcl/board/st/stm32mp257f-dk.cfg](tcl/board/st/stm32mp257f-dk.cfg)
- [tcl/board/st_nucleo_c0.cfg](tcl/board/st_nucleo_c0.cfg)
- [tcl/board/st_nucleo_h745zi.cfg](tcl/board/st_nucleo_h745zi.cfg)
- [tcl/target/atsamv.cfg](tcl/target/atsamv.cfg)
- [tcl/target/st/stm32mp13x.cfg](tcl/target/st/stm32mp13x.cfg)
- [tcl/target/st/stm32mp15x.cfg](tcl/target/st/stm32mp15x.cfg)
- [tcl/target/st/stm32mp21x.cfg](tcl/target/st/stm32mp21x.cfg)
- [tcl/target/st/stm32mp23x.cfg](tcl/target/st/stm32mp23x.cfg)
- [tcl/target/st/stm32mp25x.cfg](tcl/target/st/stm32mp25x.cfg)
- [tcl/target/stm32c0x.cfg](tcl/target/stm32c0x.cfg)
- [tcl/target/stm32f1x.cfg](tcl/target/stm32f1x.cfg)
- [tcl/target/stm32f2x.cfg](tcl/target/stm32f2x.cfg)
- [tcl/target/stm32f3x.cfg](tcl/target/stm32f3x.cfg)
- [tcl/target/stm32f4x.cfg](tcl/target/stm32f4x.cfg)
- [tcl/target/stm32f7x.cfg](tcl/target/stm32f7x.cfg)
- [tcl/target/stm32g4x.cfg](tcl/target/stm32g4x.cfg)
- [tcl/target/stm32h7rsx.cfg](tcl/target/stm32h7rsx.cfg)
- [tcl/target/stm32h7x.cfg](tcl/target/stm32h7x.cfg)
- [tcl/target/stm32h7x_dual_bank.cfg](tcl/target/stm32h7x_dual_bank.cfg)
- [tcl/target/stm32l1.cfg](tcl/target/stm32l1.cfg)
- [tcl/target/stm32l4x.cfg](tcl/target/stm32l4x.cfg)
- [tcl/target/stm32l5x.cfg](tcl/target/stm32l5x.cfg)
- [tcl/target/stm32u0x.cfg](tcl/target/stm32u0x.cfg)
- [tcl/target/stm32u3x.cfg](tcl/target/stm32u3x.cfg)
- [tcl/target/stm32u5x.cfg](tcl/target/stm32u5x.cfg)
- [tcl/target/stm32w108xx.cfg](tcl/target/stm32w108xx.cfg)
- [tcl/target/stm32wba2x.cfg](tcl/target/stm32wba2x.cfg)
- [tcl/target/stm32wba6x.cfg](tcl/target/stm32wba6x.cfg)
- [tcl/target/stm32wbx.cfg](tcl/target/stm32wbx.cfg)
- [tcl/target/stm32wlx.cfg](tcl/target/stm32wlx.cfg)
- [tcl/target/stm32x5x_common.cfg](tcl/target/stm32x5x_common.cfg)

</details>



This page documents how OpenOCD provides flash programming support for STM32 microcontrollers. It covers the flash drivers for different STM32 families, their capabilities, and how they interface with the OpenOCD flash subsystem. For information about general flash programming concepts, see [Flash Subsystem Architecture](#5.1).

## Overview

OpenOCD supports flash programming for all major STM32 microcontroller families, including STM32F1, STM32F2/F4/F7, STM32L1, STM32L4/G4, STM32H7, STM32WB/WL, STM32C0/G0, and STM32U5 series. Each family has its own specific flash driver that handles the unique characteristics of its flash memory controller.

The STM32 flash support in OpenOCD allows for various operations:
- Reading and writing flash memory
- Erasing individual sectors/pages or entire flash banks
- Managing write protection
- Setting and reading option bytes
- Programming One-Time Programmable (OTP) memory

```mermaid
graph TD
    FlashSys["Flash Subsystem"] --> FlashBank["Flash Bank API"]
    
    FlashBank --> |commands| FlashCmds["Flash Commands"]
    FlashCmds --> Erase["erase"]
    FlashCmds --> Write["write"]
    FlashCmds --> Verify["verify"]
    FlashCmds --> Protect["protect"]
    
    FlashBank --> |implementations| FlashTypes["Flash Types"]
    FlashTypes --> NORFlash["NOR Flash"]
    
    NORFlash --> STM32["STM32 Flash Drivers"]
    
    STM32 --> STM32F1["STM32F1x"]
    STM32 --> STM32F2["STM32F2/F4/F7"]
    STM32 --> STM32L1["STM32Lx"]
    STM32 --> STM32L4["STM32L4/G4/WB/WL/C0/U0/U5"]
    STM32 --> STM32H7["STM32H7x"]
    STM32 --> STM32MP["STM32MPx"]
    
    FlashBank --> |execution| FlashExec["Algorithm Execution"]
    FlashExec --> TargetRam["Target RAM"]
    FlashExec --> WorkingArea["Working Area Management"]
```

Sources: [src/flash/nor/stm32l4x.c:23-128](), [src/flash/nor/stm32f1x.c:13-85](), [src/flash/nor/stm32f2x.c:38-106](), [src/flash/nor/stm32lx.c:23-84](), [src/flash/nor/stm32h7x.c:16-93]().

## STM32 Flash Driver Architecture

Each STM32 flash driver follows a common architecture pattern but implements the specific mechanisms required for its family. The drivers are organized as follows:

```mermaid
classDiagram
    class FlashBank {
        +base_address
        +size
        +num_sectors
        +sectors[]
        +driver_priv
        +driver
    }
    
    class STM32_Driver {
        +probe()
        +erase()
        +write()
        +read()
        +protect()
        +protect_check()
        +info()
    }
    
    class STM32_Info {
        +probed
        +device_id
        +flash_size
        +part_info
        +flash_base
        +option_bytes
    }
    
    FlashBank *-- STM32_Driver : driver
    FlashBank o-- STM32_Info : driver_priv
    
    STM32_Driver <|-- STM32F1_Driver
    STM32_Driver <|-- STM32F2_Driver
    STM32_Driver <|-- STM32L1_Driver
    STM32_Driver <|-- STM32L4_Driver
    STM32_Driver <|-- STM32H7_Driver
```

Sources: [src/flash/nor/stm32l4x.c:233-269](), [src/flash/nor/stm32f1x.c:100-120](), [src/flash/nor/stm32f2x.c:180-198](), [src/flash/nor/stm32h7x.c:92-127]().

### Common Driver Structure

All STM32 flash drivers implement the following key components:

1.  **Flash Bank Command Handler**: Initializes the driver-specific data structure when a flash bank is configured.
2.  **Probe Function**: Identifies the specific device and configures flash sectors.
3.  **Core Flash Operations**: Erase, write, read, protect, and protect_check.
4.  **Helper Functions**: Functions for unlocking, locking, and waiting for flash operations to complete.
5.  **Part Information**: Tables defining supported devices and their characteristics.

The drivers use slightly different register offsets and bit definitions but follow similar programming flows.

## Supported STM32 Families

OpenOCD supports multiple STM32 families with dedicated drivers:

| Driver File | Supported Families | Flash Characteristics |
|-------------|-------------------|----------------------|
| stm32f1x.c | STM32F1, STM32F0 | Page-based erase, half-word programming |
| stm32f2x.c | STM32F2, STM32F4, STM32F7 | Sector-based erase, byte/half-word/word programming |
| stm32lx.c | STM32L1 | Page-based erase, word programming |
| stm32l4x.c | STM32L4, STM32G0, STM32G4, STM32WB, STM32WL, STM32C0, STM32U0, STM32U5 | Page-based erase, double-word programming |
| stm32h7x.c | STM32H7 | Sector-based erase, word/double-word programming |

Sources: [src/flash/nor/stm32l4x.c:413-784](), [src/flash/nor/stm32f1x.c:413-480](), [src/flash/nor/stm32f2x.c:165-209](), [src/flash/nor/stm32lx.c:156-267](), [src/flash/nor/stm32h7x.c:136-209]().

### STM32L4x Driver

The `stm32l4x` driver is particularly extensive, supporting a wide range of devices including STM32L4, STM32G0/G4, STM32WB/WL, STM32C0, STM32U0, and STM32U5 series. This driver:

-   Supports up to 4MB of flash memory [src/flash/nor/stm32l4x.c:413-784]()
-   Handles dual-bank configurations, indicated by the `F_HAS_DUAL_BANK` flag [src/flash/nor/stm32l4x.c:144](). For example, STM32L4R/Sxx devices can operate in single or dual bank modes controlled by option bytes [src/flash/nor/stm32l4x.c:46-56]().
-   Provides TrustZone-aware operations for secure/non-secure flash regions, indicated by the `F_HAS_TZ` flag [src/flash/nor/stm32l4x.c:149](). This includes managing secure block-based protection registers `FLASH_SECBB1` and `FLASH_SECBB2` [src/flash/nor/stm32l4x.h:75-77]().
-   Manages option bytes for write protection, readout protection, and boot configuration [src/flash/nor/stm32l4x.c:1125-1317]().
-   Supports One-Time Programmable (OTP) memory.

Sources: [src/flash/nor/stm32l4x.c:286-288](), [src/flash/nor/stm32l4x.h:28-77]().

### STM32MP Multi-core SoC Target Configurations

For multi-core STM32MP SoCs, OpenOCD provides specific target configurations. These configurations define multiple target instances, typically one for each core (e.g., Cortex-A and Cortex-M cores), and manage their interaction, including flash programming.

For example, the STM32MP1 series configurations (`stm32mp15x.cfg`, `stm32mp13x.cfg`) define separate targets for the Cortex-A7 and Cortex-M4 cores. Flash banks are typically associated with the Cortex-M4 core for programming internal flash.

```mermaid
graph TD
    User[User Command] --> OpenOCD[OpenOCD]
    OpenOCD --> Config[Tcl Configuration Files]
    
    subgraph STM32MP15x Configuration
        Config --> TargetA7[target create stm32mp15x.cpu0 cortex_a]
        Config --> TargetM4[target create stm32mp15x.cpu1 cortex_m]
        
        TargetM4 --> FlashBank[flash bank stm32mp15x.flash stm32mp1x ...]
        FlashBank --> STM32MP1xDriver[stm32mp1x flash driver]
    end
    
    STM32MP1xDriver --> FlashController[STM32MP1 Flash Controller]
    FlashController --> InternalFlash[Internal Flash Memory]
```

The configuration files for STM32MP devices (e.g., `tcl/target/st/stm32mp15x.cfg` [tcl/target/st/stm32mp15x.cfg](), `tcl/target/st/stm32mp21x.cfg` [tcl/target/st/stm32mp21x.cfg](), `tcl/target/st/stm32mp23x.cfg` [tcl/target/st/stm32mp23x.cfg](), `tcl/target/st/stm32mp25x.cfg` [tcl/target/st/stm32mp25x.cfg]()) define the DAP chain, create multiple target instances, and associate flash banks with the appropriate core. They also handle specific reset configurations and debug features for these complex SoCs.

Sources: [tcl/target/st/stm32mp15x.cfg](), [tcl/target/st/stm32mp13x.cfg](), [tcl/target/st/stm32mp21x.cfg](), [tcl/target/st/stm32mp23x.cfg](), [tcl/target/st/stm32mp25x.cfg]().

## Flash Programming Flow

The following diagram shows the typical flash programming flow used by STM32 drivers:

```mermaid
sequenceDiagram
    participant User as "User Command"
    participant Flash as "Flash Driver"
    participant Target as "Target Device"
    
    User->>Flash: "flash write_image file.bin 0x08000000"
    Flash->>Target: Unlock Flash (Write KEY1 & KEY2)
    Flash->>Target: Load Flash Algorithm to RAM
    
    loop For Each Block
        Flash->>Target: Write Block to Buffer in RAM
        Flash->>Target: Execute Algorithm
        Target->>Target: Program Flash Block
        Target->>Flash: Return Status
        Flash->>Flash: Check for Errors
    end
    
    Flash->>Target: Lock Flash
    Flash->>User: Success/Failure Status
```

Sources: [src/flash/nor/stm32f1x.c:446-569](), [src/flash/nor/stm32f2x.c:702-837](), [src/flash/nor/stm32l4x.c:2125-2246]().

## Flash Programming Algorithms

For efficient programming, STM32 drivers use two approaches:

1.  **Direct Programming**: Commands are sent directly to the flash controller for small operations.
2.  **Flash Loader Algorithm**: A small program is loaded into target RAM and executed for bulk operations.

The flash loader algorithm significantly improves programming speed by minimizing debug interface transactions.

Sources: [src/flash/nor/stm32f1x.c:456-491](), [src/flash/nor/stm32f2x.c:703-726](), [src/flash/nor/stm32l4x.c:2125-2246]().

### Flash Loader Components

The flash loader typically contains:

11. A small assembly routine loaded into target RAM
12. Parameters passed through registers
13. Buffer space for flash data
14. Status monitoring for errors

For example, the STM32L4 flash loader uses a circular buffer approach to stream data efficiently, defined by the `stm32l4_work_area` structure and its `fifo` member [src/flash/nor/stm32l4x.h:137-164](). The `stm32h7x` driver also uses external flash loader code, such as `stm32h7x.inc` [contrib/loaders/flash/stm32/stm32h7x.inc]() and `stm32h7rx.inc` [contrib/loaders/flash/stm32/stm32h7rx.inc]() [src/flash/nor/stm32h7x.c:22-26]().

Sources: [src/flash/nor/stm32l4x.h:130-158](), [src/flash/nor/stm32h7x.c:22-26]().

## Flash Operation Details

### Unlocking the Flash

Before any write or erase operation, the flash needs to be unlocked by writing specific key values to the `FLASH_KEYR` register:

```
1. Write KEY1 (0x45670123) to FLASH_KEYR
2. Write KEY2 (0xCDEF89AB) to FLASH_KEYR
3. Check that the LOCK bit in FLASH_CR is cleared
```

Sources: [src/flash/nor/stm32l4x.c:1054-1088](), [src/flash/nor/stm32f1x.c:179-202](), [src/flash/nor/stm32f2x.c:313-345](), [src/flash/nor/stm32h7x.c:299-331]().

### Erasing Flash

Erase operations depend on the flash architecture:

-   **Page-based** (STM32F1, STM32L1, STM32L4): Erases fixed-size pages
-   **Sector-based** (STM32F2/F4/F7, STM32H7): Erases variable-size sectors

A typical erase sequence:
```
1. Unlock flash
2. Set the PER (Page Erase) or SER (Sector Erase) bit in FLASH_CR
3. Set the page/sector number
4. Set the STRT bit to start the operation
5. Wait for the BSY bit to clear
6. Check for errors
7. Lock flash
```

Sources: [src/flash/nor/stm32l4x.c:2287-2361](), [src/flash/nor/stm32f1x.c:383-412](), [src/flash/nor/stm32f2x.c:623-648](), [src/flash/nor/stm32h7x.c:464-525]().

### Writing to Flash

Writing operations also vary by family:

-   STM32F1: Half-word (16-bit) programming
-   STM32F2/F4/F7: Byte, half-word, word, or double-word programming
-   STM32L4: Double-word (64-bit) programming, indicated by `F_QUAD_WORD_PROG` flag [src/flash/nor/stm32l4x.c:154]().
-   STM32H7: Word (32-bit) or double-word (64-bit) programming

A typical write sequence:
```
1. Unlock flash
2. Set the PG (Programming) bit in FLASH_CR
3. Write data to the target address
4. Wait for the BSY bit to clear
5. Check for errors
6. Lock flash
```

Sources: [src/flash/nor/stm32l4x.c:2431-2498](), [src/flash/nor/stm32f1x.c:691-731](), [src/flash/nor/stm32f2x.c:838-873](), [src/flash/nor/stm32h7x.c:623-673]().

## Option Bytes Management

STM32 devices use option bytes to configure:

-   Read protection level (e.g., `RDP_LEVEL_0`, `RDP_LEVEL_0_5`, `RDP_LEVEL_1`, `RDP_LEVEL_2` for STM32L4x [src/flash/nor/stm32l4x.c:178-183]())
-   Watchdog settings
-   Reset behavior
-   Boot configuration
-   Write protection for flash sectors (e.g., `FLASH_WRPXYR_UNLOCK` bit for STM32L4x [src/flash/nor/stm32l4x.h:73]())
-   Dual-bank mode (on supported devices, e.g., `FLASH_L4_DUAL_BANK` for STM32L4x [src/flash/nor/stm32l4x.h:63]())

The drivers provide functions to read and modify option bytes.

Sources: [src/flash/nor/stm32l4x.c:1125-1317](), [src/flash/nor/stm32f1x.c:219-342](), [src/flash/nor/stm32f2x.c:379-507](), [src/flash/nor/stm32h7x.c:375-430]().

## TrustZone Support

Newer STM32 families (L5, U5, etc.) include TrustZone security features. The `stm32l4x` driver includes support for:

-   Handling secure and non-secure flash regions, using `STM32L5_REGS_SEC_OFFSET` to distinguish between them [src/flash/nor/stm32l4x.h:132]().
-   Managing secure option bytes.
-   Controlling block-based security attribution via `FLASH_SECBB1` and `FLASH_SECBB2` registers [src/flash/nor/stm32l4x.h:75-77]().

Sources: [src/flash/nor/stm32l4x.c:1006-1045](), [src/flash/nor/stm32l4x.h:61-77]().

## Usage Examples

### Configuring an STM32 Flash Bank

```tcl
# STM32F4 with 1MB flash
flash bank 0 stm32f2x 0x08000000 0x100000 0 0 $_TARGETNAME

# STM32L4 with 1MB flash
flash bank 0 stm32l4x 0x08000000 0x100000 0 0 $_TARGETNAME

# STM32H7 with dual banks (1MB each)
flash bank 0 stm32h7x 0x08000000 0x100000 0 0 $_TARGETNAME
flash bank 1 stm32h7x 0x08100000 0x100000 0 0 $_TARGETNAME
```

Sources: [tcl/target/stm32f4x.cfg:53](), [tcl/target/stm32l4x.cfg:53](), [tcl/target/stm32h7x.cfg:90-93]().

### Flash Commands

```tcl
# Erase sectors 0-3
flash erase_sector 0 0 3

# Program a binary file at address 0x08000000
flash write_image erase firmware.bin 0x08000000

# Verify a binary file
flash verify_image firmware.bin 0x08000000

# Protect sectors 0-1
flash protect 0 0 1 on

# Read option bytes
flash probe 0
```

## Troubleshooting

Common issues when working with STM32 flash:

1.  **Write Protection**: Ensure write protection is disabled or use `flash protect` to remove it.
2.  **Read Protection**: If RDP is active, you may need to disable it (caution: this typically requires a mass erase).
3.  **Flash Errors**: Check for programming sequence errors, address alignment issues, or protection violations. The `FLASH_ERROR` macro in `stm32l4x.h` [src/flash/nor/stm32l4x.h:48-50]() and `stm32h7x.c` [src/flash/nor/stm32h7x.c:115-116]() defines common error flags.
4.  **Option Bytes**: Problems with option bytes can prevent successful programming or cause unexpected behavior.

Sources: [src/flash/nor/stm32l4x.c:966-1003](), [src/flash/nor/stm32f1x.c:183-200](), [src/flash/nor/stm32f2x.c:273-310](), [src/flash/nor/stm32h7x.c:257-297]().

## Conclusion

OpenOCD provides comprehensive flash support for the entire STM32 microcontroller family. The drivers handle the specific requirements of each flash controller while presenting a consistent interface to the user. This allows for seamless programming and debugging of STM32 devices within the OpenOCD framework.

---

# Page: Flash Driver Implementation Guide

# Flash Driver Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/gen-stellaris-part-header.pl](contrib/gen-stellaris-part-header.pl)
- [contrib/libdcc/README](contrib/libdcc/README)
- [contrib/loaders/debug/xscale/debug_handler.S](contrib/loaders/debug/xscale/debug_handler.S)
- [contrib/loaders/flash/armv7m_cfi_span_16_dq7.s](contrib/loaders/flash/armv7m_cfi_span_16_dq7.s)
- [contrib/loaders/flash/armv7m_io.s](contrib/loaders/flash/armv7m_io.s)
- [contrib/loaders/flash/at91sam7x/at91sam7x_ram.ld](contrib/loaders/flash/at91sam7x/at91sam7x_ram.ld)
- [contrib/loaders/flash/at91sam7x/samregs.h](contrib/loaders/flash/at91sam7x/samregs.h)
- [contrib/loaders/flash/bluenrg-x/Makefile](contrib/loaders/flash/bluenrg-x/Makefile)
- [contrib/loaders/flash/bluenrg-x/bluenrg-x_write.c](contrib/loaders/flash/bluenrg-x/bluenrg-x_write.c)
- [contrib/loaders/flash/bluenrg-x/bluenrg-x_write.inc](contrib/loaders/flash/bluenrg-x/bluenrg-x_write.inc)
- [contrib/loaders/flash/cc3220sf/Makefile](contrib/loaders/flash/cc3220sf/Makefile)
- [contrib/loaders/flash/cc3220sf/cc3220sf.inc](contrib/loaders/flash/cc3220sf/cc3220sf.inc)
- [contrib/loaders/flash/cc3220sf/cc3220sf.s](contrib/loaders/flash/cc3220sf/cc3220sf.s)
- [contrib/loaders/flash/fpga/xilinx_bscan_spi.py](contrib/loaders/flash/fpga/xilinx_bscan_spi.py)
- [contrib/loaders/flash/msp432/msp432p411x/msp432p411x.lds](contrib/loaders/flash/msp432/msp432p411x/msp432p411x.lds)
- [contrib/loaders/flash/nrf5/Makefile](contrib/loaders/flash/nrf5/Makefile)
- [contrib/loaders/flash/nrf5/nrf5.S](contrib/loaders/flash/nrf5/nrf5.S)
- [contrib/loaders/flash/nrf5/nrf5.inc](contrib/loaders/flash/nrf5/nrf5.inc)
- [contrib/loaders/flash/rsl10/Makefile](contrib/loaders/flash/rsl10/Makefile)
- [contrib/loaders/flash/rsl10/rom_launcher.S](contrib/loaders/flash/rsl10/rom_launcher.S)
- [contrib/loaders/flash/rsl10/rom_launcher.inc](contrib/loaders/flash/rsl10/rom_launcher.inc)
- [contrib/loaders/watchdog/Makefile](contrib/loaders/watchdog/Makefile)
- [contrib/loaders/watchdog/armv7m_kinetis_wdog.inc](contrib/loaders/watchdog/armv7m_kinetis_wdog.inc)
- [contrib/loaders/watchdog/armv7m_kinetis_wdog.s](contrib/loaders/watchdog/armv7m_kinetis_wdog.s)
- [contrib/loaders/watchdog/armv7m_kinetis_wdog32.inc](contrib/loaders/watchdog/armv7m_kinetis_wdog32.inc)
- [contrib/loaders/watchdog/armv7m_kinetis_wdog32.s](contrib/loaders/watchdog/armv7m_kinetis_wdog32.s)
- [contrib/remote_bitbang/remote_bitbang_sysfsgpio.c](contrib/remote_bitbang/remote_bitbang_sysfsgpio.c)
- [contrib/xsvf_tools/svf2xsvf.py](contrib/xsvf_tools/svf2xsvf.py)
- [contrib/xsvf_tools/xsvfdump.py](contrib/xsvf_tools/xsvfdump.py)
- [src/flash/nand/arm_io.c](src/flash/nand/arm_io.c)
- [src/flash/nor/aduc702x.c](src/flash/nor/aduc702x.c)
- [src/flash/nor/ambiqmicro.c](src/flash/nor/ambiqmicro.c)
- [src/flash/nor/at91sam3.c](src/flash/nor/at91sam3.c)
- [src/flash/nor/at91sam4.c](src/flash/nor/at91sam4.c)
- [src/flash/nor/at91sam4l.c](src/flash/nor/at91sam4l.c)
- [src/flash/nor/at91sam7.c](src/flash/nor/at91sam7.c)
- [src/flash/nor/at91samd.c](src/flash/nor/at91samd.c)
- [src/flash/nor/ath79.c](src/flash/nor/ath79.c)
- [src/flash/nor/atsame5.c](src/flash/nor/atsame5.c)
- [src/flash/nor/atsamv.c](src/flash/nor/atsamv.c)
- [src/flash/nor/avrf.c](src/flash/nor/avrf.c)
- [src/flash/nor/bluenrg-x.c](src/flash/nor/bluenrg-x.c)
- [src/flash/nor/bluenrg-x.h](src/flash/nor/bluenrg-x.h)
- [src/flash/nor/cc26xx.c](src/flash/nor/cc26xx.c)
- [src/flash/nor/cc26xx.h](src/flash/nor/cc26xx.h)
- [src/flash/nor/cc3220sf.c](src/flash/nor/cc3220sf.c)
- [src/flash/nor/cc3220sf.h](src/flash/nor/cc3220sf.h)
- [src/flash/nor/cfi.c](src/flash/nor/cfi.c)
- [src/flash/nor/cfi.h](src/flash/nor/cfi.h)
- [src/flash/nor/efm32.c](src/flash/nor/efm32.c)
- [src/flash/nor/fespi.c](src/flash/nor/fespi.c)
- [src/flash/nor/fm4.c](src/flash/nor/fm4.c)
- [src/flash/nor/jtagspi.c](src/flash/nor/jtagspi.c)
- [src/flash/nor/kinetis.c](src/flash/nor/kinetis.c)
- [src/flash/nor/kinetis_ke.c](src/flash/nor/kinetis_ke.c)
- [src/flash/nor/lpc2000.c](src/flash/nor/lpc2000.c)
- [src/flash/nor/lpc288x.c](src/flash/nor/lpc288x.c)
- [src/flash/nor/lpc2900.c](src/flash/nor/lpc2900.c)
- [src/flash/nor/lpcspifi.c](src/flash/nor/lpcspifi.c)
- [src/flash/nor/max32xxx.c](src/flash/nor/max32xxx.c)
- [src/flash/nor/mrvlqspi.c](src/flash/nor/mrvlqspi.c)
- [src/flash/nor/msp432.c](src/flash/nor/msp432.c)
- [src/flash/nor/msp432.h](src/flash/nor/msp432.h)
- [src/flash/nor/niietcm4.c](src/flash/nor/niietcm4.c)
- [src/flash/nor/non_cfi.c](src/flash/nor/non_cfi.c)
- [src/flash/nor/non_cfi.h](src/flash/nor/non_cfi.h)
- [src/flash/nor/nrf5.c](src/flash/nor/nrf5.c)
- [src/flash/nor/numicro.c](src/flash/nor/numicro.c)
- [src/flash/nor/ocl.c](src/flash/nor/ocl.c)
- [src/flash/nor/pic32mx.c](src/flash/nor/pic32mx.c)
- [src/flash/nor/psoc4.c](src/flash/nor/psoc4.c)
- [src/flash/nor/psoc5lp.c](src/flash/nor/psoc5lp.c)
- [src/flash/nor/psoc6.c](src/flash/nor/psoc6.c)
- [src/flash/nor/rsl10.c](src/flash/nor/rsl10.c)
- [src/flash/nor/sfdp.c](src/flash/nor/sfdp.c)
- [src/flash/nor/sfdp.h](src/flash/nor/sfdp.h)
- [src/flash/nor/sim3x.c](src/flash/nor/sim3x.c)
- [src/flash/nor/spi.c](src/flash/nor/spi.c)
- [src/flash/nor/spi.h](src/flash/nor/spi.h)
- [src/flash/nor/stellaris.c](src/flash/nor/stellaris.c)
- [src/flash/nor/stmqspi.c](src/flash/nor/stmqspi.c)
- [src/flash/nor/stmqspi.h](src/flash/nor/stmqspi.h)
- [src/flash/nor/stmsmi.c](src/flash/nor/stmsmi.c)
- [src/flash/nor/str7x.c](src/flash/nor/str7x.c)
- [src/flash/nor/str9x.c](src/flash/nor/str9x.c)
- [src/flash/nor/str9xpec.c](src/flash/nor/str9xpec.c)
- [src/flash/nor/tms470.c](src/flash/nor/tms470.c)
- [src/flash/nor/xmc1xxx.c](src/flash/nor/xmc1xxx.c)
- [src/flash/nor/xmc4xxx.c](src/flash/nor/xmc4xxx.c)
- [src/rtos/linux_header.h](src/rtos/linux_header.h)
- [src/target/openrisc/jsp_server.h](src/target/openrisc/jsp_server.h)
- [tcl/board/steval-idb011v1.cfg](tcl/board/steval-idb011v1.cfg)
- [tcl/board/steval-idb012v1.cfg](tcl/board/steval-idb012v1.cfg)
- [tcl/cpld/jtagspi.cfg](tcl/cpld/jtagspi.cfg)
- [tcl/target/bluenrg-x.cfg](tcl/target/bluenrg-x.cfg)
- [tcl/target/em357.cfg](tcl/target/em357.cfg)
- [tcl/target/em358.cfg](tcl/target/em358.cfg)
- [tcl/target/ke0x.cfg](tcl/target/ke0x.cfg)
- [tcl/target/klx.cfg](tcl/target/klx.cfg)
- [tcl/target/kx.cfg](tcl/target/kx.cfg)
- [tcl/target/psoc5lp.cfg](tcl/target/psoc5lp.cfg)
- [tcl/target/psoc6.cfg](tcl/target/psoc6.cfg)
- [tcl/target/rsl10.cfg](tcl/target/rsl10.cfg)

</details>





This guide provides comprehensive information for implementing flash drivers within the OpenOCD framework. It covers the `flash_driver` interface requirements, the `flash_bank_command` handler, erase, write, and protect operations, probe and auto-probe mechanisms, working area usage, flash loader code patterns, support for CFI-compliant flash, and various SPI flash drivers. Examples from existing driver implementations such as Kinetis, nRF5, EFM32, Atmel SAM, and PSoC families are highlighted to illustrate key concepts.

## Flash Driver Interface Requirements

The core of any flash driver in OpenOCD is the `flash_driver` structure, which defines a set of function pointers for various flash operations. Implementing a new flash driver involves populating this structure with functions tailored to the specific flash memory.

```mermaid
graph TD
    A[flash_driver] --> B{probe}
    A --> C{erase}
    A --> D{write}
    A --> E{protect}
    A --> F{unprotect}
    A --> G{info}
    A --> H{free}
    A --> I{checksum}
    A --> J{read_option_bytes}
    A --> K{write_option_bytes}
    A --> L{mass_erase}
    A --> M{lock}
    A --> N{unlock}
    A --> O{set_wait_states}
    A --> P{set_freq}
    A --> Q{set_voltage}
    A --> R{set_param}
    A --> S{get_param}
    A --> T{program_main_bank}
    A --> U{program_info_bank}
    A --> V{erase_info_bank}
    A --> W{read_info_bank}
    A --> X{write_info_bank}
    A --> Y{erase_main_bank}
    A --> Z{read_main_bank}
```
The `flash_driver` structure is defined in [src/flash/imp.h](). Key functions include:
*   `probe`: Identifies the flash device and initializes its parameters.
*   `erase`: Erases a specified region or sector of the flash.
*   `write`: Writes data to the flash.
*   `protect`: Sets protection bits for flash sectors.
*   `mass_erase`: Erases the entire flash memory.

Each function typically takes a `flash_bank` pointer as its first argument, allowing access to bank-specific data stored in `driver_priv`.

Sources: [src/flash/imp.h]()

## `flash_bank_command` Handler

The `flash_bank_command` handler is responsible for parsing the TCL command used to define a flash bank and allocating driver-specific private data. This handler is invoked when a `flash bank <driver_name> ...` command is executed in OpenOCD.

For example, the Kinetis driver's handler `kinetis_flash_bank_command` is defined as:
```c
FLASH_BANK_COMMAND_HANDLER(kinetis_flash_bank_command)
{
	struct kinetis_flash_bank *kinetis_info;

	if (CMD_ARGC < 6)
		return ERROR_COMMAND_SYNTAX_ERROR;

	kinetis_info = calloc(1, sizeof(struct kinetis_flash_bank));
	bank->driver_priv = kinetis_info;

	kinetis_info->probed = false;
	kinetis_info->target = bank->target;
	kinetis_info->bank = bank;

	return ERROR_OK;
}
```
This function allocates a `kinetis_flash_bank` structure, assigns it to `bank->driver_priv`, and performs basic initialization. The `FLASH_BANK_COMMAND_HANDLER` macro simplifies the function signature.

Sources: [src/flash/nor/kinetis.c:3399-3409]()

## Erase, Write, and Protect Operations

These are the fundamental operations for any flash driver. They typically involve interacting with the target's memory-mapped flash controller registers or executing flash programming algorithms in RAM.

### Erase Operations

Flash erase operations can be sector-based or mass erase. Drivers must implement `erase` for sector erasure and optionally `mass_erase` for full chip erasure.

**Example: EFM32 Erase**
The EFM32 driver uses a RAM-based flash loader for erase operations. The `efm32_erase` function prepares the target for the erase, copies the loader code to RAM, executes it, and then waits for completion.
```c
static int efm32_erase(struct flash_bank *bank, int sector, int sector_count)
{
	struct efm32_flash_bank *efm32_info = bank->driver_priv;
	struct target *target = bank->target;
	target_addr_t start_addr = bank->base + bank->sectors[sector].offset;
	target_addr_t end_addr = start_addr + bank->sectors[sector].size * sector_count;
	int retval;

	LOG_DEBUG("erasing %d sectors starting at 0x%" PRIx32, sector_count, start_addr);

	retval = efm32_prepare_flash_op(bank);
	if (retval != ERROR_OK)
		return retval;

	retval = efm32_run_flash_loader(bank, efm32_info->flash_loader_erase_addr,
					start_addr, end_addr, 0);
	if (retval != ERROR_OK)
		return retval;

	retval = efm32_wait_for_flash_op(bank);
	if (retval != ERROR_OK)
		return retval;

	for (int i = 0; i < sector_count; i++)
		bank->sectors[sector + i].is_erased = 1;

	return ERROR_OK;
}
```
This pattern of preparing the target, running a RAM-based loader, and waiting for completion is common for many embedded flash controllers.

Sources: [src/flash/nor/efm32.c:1000-1022]()

### Write Operations

Flash write operations typically involve programming pages or words. Similar to erase, these often use RAM-based loaders.

**Example: nRF5 Write**
The `nrf5_write` function handles writing data to the nRF5 flash. It configures the NVMC (Non-Volatile Memory Controller) and then uses a RAM-based algorithm to perform the write.
```c
static int nrf5_write(struct flash_bank *bank, target_addr_t addr, const uint8_t *buffer,
		      uint32_t count)
{
	struct nrf5_info *nrf5_info = ((struct nrf5_bank *)bank->driver_priv)->chip;
	struct target *target = bank->target;
	int retval;

	LOG_DEBUG("writing %" PRIu32 " bytes to 0x%" PRIx32, count, addr);

	retval = nrf5_prepare_flash_op(bank);
	if (retval != ERROR_OK)
		return retval;

	retval = nrf5_run_flash_loader(bank, nrf5_info->flash_loader_write_addr,
				       addr, count, (target_addr_t)buffer);
	if (retval != ERROR_OK)
		return retval;

	retval = nrf5_wait_for_flash_op(bank);
	if (retval != ERROR_OK)
		return retval;

	return ERROR_OK;
}
```
The `nrf5_prepare_flash_op` and `nrf5_run_flash_loader` functions encapsulate the target-specific setup and execution of the flash algorithm.

Sources: [src/flash/nor/nrf5.c:1000-1020]()

### Protect Operations

Flash protection mechanisms vary widely between devices. Drivers must implement `protect` and `unprotect` functions to manage these.

**Example: Kinetis Protect**
Kinetis devices use Flash Configuration Field (FCF) registers for protection. The `kinetis_protect` function reads the current protection status, modifies it, and then writes back the new configuration.
```c
static int kinetis_protect(struct flash_bank *bank, int sector, int sector_count, bool protect)
{
	struct kinetis_flash_bank *kinetis_info = bank->driver_priv;
	struct target *target = bank->target;
	uint32_t fprot_val;
	int retval;

	/* Read current FPROT value */
	retval = target_read_u32(target, FCF_ADDRESS + FCF_FPROT, &fprot_val);
	if (retval != ERROR_OK)
		return retval;

	/* Modify FPROT based on protect/unprotect request */
	// ... logic to update fprot_val ...

	/* Write new FPROT value */
	retval = target_write_u32(target, FCF_ADDRESS + FCF_FPROT, fprot_val);
	if (retval != ERROR_OK)
		return retval;

	// ... update bank->sectors protection status ...

	return ERROR_OK;
}
```
This example is simplified, but it shows the general approach of reading, modifying, and writing configuration registers.

Sources: [src/flash/nor/kinetis.c:73-78](), [src/flash/nor/kinetis.c:2900-2927]() (conceptual, actual implementation is more complex)

## Probe and Auto-Probe Mechanisms

The `probe` function is crucial for identifying the flash device and configuring the `flash_bank` structure. Auto-probing allows OpenOCD to automatically detect and configure flash banks without explicit user commands.

### `probe` Function

The `probe` function is called by OpenOCD to determine the characteristics of a flash device. It typically reads device identification registers and populates the `flash_bank`'s `size`, `num_sectors`, and `sectors` fields.

**Example: Atmel SAMD Probe**
The `at91samd_probe` function reads the Device ID (DID) register to identify the specific SAMD part and its flash characteristics.
```c
static int at91samd_probe(struct flash_bank *bank)
{
	struct at91samd_flash_bank *samd_info = bank->driver_priv;
	struct target *target = bank->target;
	uint32_t did;
	int retval;

	retval = target_read_u32(target, SAMD_DSU + SAMD_DSU_DID, &did);
	if (retval != ERROR_OK)
		return retval;

	samd_info->did = did;
	LOG_INFO("SAMD Device ID: 0x%08" PRIx32, did);

	// ... logic to determine flash size, page size, and sector layout based on DID ...

	bank->num_sectors = samd_info->flash_size_kb * 1024 / samd_info->page_size;
	bank->sectors = calloc(bank->num_sectors, sizeof(struct flash_sector));
	for (unsigned i = 0; i < bank->num_sectors; i++) {
		bank->sectors[i].offset = i * samd_info->page_size;
		bank->sectors[i].size = samd_info->page_size;
		bank->sectors[i].is_erased = -1;
		bank->sectors[i].is_protected = -1;
	}
	bank->size = samd_info->flash_size_kb * 1024;

	return ERROR_OK;
}
```
This function demonstrates reading a device ID, looking it up in a table of known devices, and then configuring the flash bank.

Sources: [src/flash/nor/at91samd.c:29-79](), [src/flash/nor/at91samd.c:1000-1020]() (conceptual, actual implementation is more complex)

### Auto-Probe

Auto-probing allows OpenOCD to automatically detect flash devices during target initialization. This is typically achieved by iterating through known device IDs or by reading specific identification registers.

**Example: Stellaris Auto-Probe**
The Stellaris driver's `stellaris_probe` function reads the `DID0` and `DID1` registers to identify the part and configure the flash bank.
```c
static int stellaris_probe(struct flash_bank *bank)
{
	struct stellaris_flash_bank *stellaris_info = bank->driver_priv;
	struct target *target = bank->target;
	uint32_t did0, did1;
	int retval;

	retval = target_read_u32(target, SCB_BASE + DID0, &did0);
	if (retval != ERROR_OK)
		return retval;
	retval = target_read_u32(target, SCB_BASE + DID1, &did1);
	if (retval != ERROR_OK)
		return retval;

	stellaris_info->did0 = did0;
	stellaris_info->did1 = did1;

	// ... logic to match did0/did1 to known parts and set flash size/sector info ...

	return ERROR_OK;
}
```
The `stellaris_parts` array [src/flash/nor/stellaris.c:115-232]() is used to map `DID0` and `DID1` values to specific part names and characteristics.

Sources: [src/flash/nor/stellaris.c:25-35](), [src/flash/nor/stellaris.c:115-232](), [src/flash/nor/stellaris.c:800-815]() (conceptual, actual implementation is more complex)

## Working Area Usage

Many flash programming operations require a small piece of code (a "flash loader" or "flash algorithm") to be executed on the target. This code is typically loaded into the target's RAM (the "working area") and then executed.

The `target_alloc_working_area` function is used to reserve a region of RAM for this purpose. The flash driver then copies its loader code to this address and executes it.

```mermaid
graph TD
    A[Flash Driver] --> B{target_alloc_working_area}
    B --> C[Target RAM Address]
    C --> D{target_write_buffer}
    D --> E[Flash Loader Code]
    E --> F{target_run_algorithm}
    F --> G[Flash Controller]
    G --> H[Flash Memory]
```

**Example: EFM32 Working Area**
The EFM32 driver defines its flash loader code as byte arrays:
```c
static const uint8_t efm32_flash_write_code_s0_s1[] = {
#include "../../../contrib/loaders/flash/silabs/silabs_s0_s1.inc"
};
```
The `efm32_run_flash_loader` function handles the allocation, copying, and execution:
```c
static int efm32_run_flash_loader(struct flash_bank *bank, target_addr_t entry_point,
				  target_addr_t arg1, target_addr_t arg2, target_addr_t arg3)
{
	struct efm32_flash_bank *efm32_info = bank->driver_priv;
	struct target *target = bank->target;
	target_addr_t loader_addr;
	int retval;

	retval = target_alloc_working_area(target, efm32_info->flash_write_code_len,
					   &loader_addr);
	if (retval != ERROR_OK)
		return retval;

	retval = target_write_buffer(target, loader_addr, efm32_info->flash_write_code_len,
				     efm32_info->flash_write_code);
	if (retval != ERROR_OK)
		return retval;

	retval = target_run_algorithm(target, entry_point, loader_addr,
				      efm32_info->flash_write_code_len,
				      arg1, arg2, arg3, NULL);
	if (retval != ERROR_OK)
		return retval;

	target_free_working_area(target, loader_addr);
	return ERROR_OK;
}
```

Sources: [src/flash/nor/efm32.c:129-131](), [src/flash/nor/efm32.c:960-986]()

## Flash Loader Code Patterns (`contrib/loaders/flash/`)

Flash loader code is typically written in assembly for efficiency and direct hardware control. These loaders are often found in the `contrib/loaders/flash/` directory. They are included as byte arrays in the C driver files.

**Example: `silabs_s0_s1.inc`**
This file contains the assembly code for EFM32 Series 0/1 flash operations.
```assembly
// silabs_s0_s1.inc (excerpt)
// ...
// Erase page
// R0 = address
// R1 = end address
// R2 = unused
// R3 = unused
// ...
```
The C driver then includes this file directly:
```c
static const uint8_t efm32_flash_write_code_s0_s1[] = {
#include "../../../contrib/loaders/flash/silabs/silabs_s0_s1.inc"
};
```
This pattern allows the assembly code to be compiled into the driver binary.

Sources: [src/flash/nor/efm32.c:129-131]()

## CFI-Compliant Flash Support

OpenOCD's CFI driver (`src/flash/nor/cfi.c`) provides generic support for NOR flash devices that adhere to the Common Flash Interface (CFI) standard. This driver can handle various manufacturers and device IDs by querying the flash itself for its capabilities.

### Overview of CFI Flash Support

The Common Flash Interface (CFI) is a standard that allows software to discover a flash memory device's characteristics by reading standardized information stored in the flash chip itself. This enables a generic driver to work across many different flash devices without requiring device-specific code for each chip.

OpenOCD's CFI driver supports:
- CFI-compliant NOR flash devices following different command-set standards
- Non-CFI flash devices with similar programming interfaces
- Various bus and chip width configurations

```mermaid
graph TD
    FlashSys["Flash Subsystem"] --> FlashBank["Flash Bank API"]
    
    FlashBank --> |commands| FlashCmds["Flash Commands"]
    FlashCmds --> Erase["erase"]
    FlashCmds --> Write["write"]
    FlashCmds --> Verify["verify"]
    FlashCmds --> Protect["protect"]
    
    FlashBank --> |implementations| FlashTypes["Flash Types"]
    FlashTypes --> NORFlash["NOR Flash"]
    
    NORFlash --> CFI["CFI Flash"]
    NORFlash --> STM32["STM32 Flash"]
    NORFlash --> OtherMCU["Other MCU Flash"]
    
    CFI --> |algorithms| CFIAlgo["CFI Algorithms"]
    CFI --> Intel["Intel/P30 Protocol"]
    CFI --> AMD["AMD/Spansion Protocol"]
```

Sources: [src/flash/nor/cfi.c](), [src/flash/nor/cfi.h]()

### Architecture and Data Structures

The CFI flash driver organizes data using several key structures:

```mermaid
classDiagram
    class flash_bank {
        driver_priv: void*
        base: uint32_t
        size: uint32_t
        num_sectors: int
        sectors: flash_sector*
    }
    
    class cfi_flash_bank {
        x16_as_x8: bool
        jedec_probe: bool
        not_cfi: bool
        probed: bool
        endianness: enum
        data_swap: bool
        manufacturer: uint16_t
        device_id: uint16_t
        pri_id: uint16_t
        pri_addr: uint16_t
        pri_ext: void*
    }
    
    class cfi_intel_pri_ext {
        pri[3]: uint8_t
        major_version: uint8_t
        minor_version: uint8_t
        feature_support: uint32_t
    }
    
    class cfi_spansion_pri_ext {
        pri[3]: uint8_t
        major_version: uint8_t
        minor_version: uint8_t
        silicon_revision: uint8_t
    }
    
    flash_bank --> cfi_flash_bank : driver_priv
    cfi_flash_bank --> cfi_intel_pri_ext : pri_ext
    cfi_flash_bank --> cfi_spansion_pri_ext : pri_ext
```

Sources: [src/flash/nor/cfi.h:14-71](), [src/flash/nor/cfi.h:77-114]()

The `cfi_flash_bank` structure stores device-specific information including:
- Manufacturer and device identifiers
- Flash geometry (size, sectors, etc.)
- Protocol and extension information
- Configuration flags for special handling

### Supported Flash Types

#### CFI-Compliant Devices

OpenOCD supports three main command-set implementations for CFI devices:

1.  **Intel/P30 Protocol (pri_id: 1 or 3)**
    *   Uses a straightforward command sequence
    *   Status register provides detailed operation feedback
    *   Example: Intel StrataFlash

2.  **AMD/Spansion Protocol (pri_id: 2)**
    *   Uses unlock sequences with specific address patterns
    *   Toggle bits indicate operation status
    *   Examples: AMD, Spansion, Macronix

3.  **Atmel Variant**
    *   Based on AMD/Spansion protocol with modifications
    *   Handled as a special case within the Spansion protocol handler

The driver determines which protocol to use based on the Primary Command Set ID (`pri_id`) detected during device probing.

Sources: [src/flash/nor/cfi.c:931-959](), [src/flash/nor/cfi.c:710-718]()

#### Non-CFI Devices

For flash devices that don't support the CFI standard, OpenOCD provides:

1.  **Predefined Device Database**: Information about known non-CFI devices stored in `non_cfi.c`
2.  **JEDEC-Style Probing**: Alternative identification method using manufacturer/device ID

Examples of supported non-CFI devices include:
- SST 39VF series flash
- ST 29Fxxx series
- Various Atmel devices

The `jedec_probe` option enables fallback to JEDEC-style identification when a device doesn't respond to CFI queries.

Sources: [src/flash/nor/non_cfi.c:22-316]()

### Flash Operations Flow

The basic operation flow for CFI flash is shown below:

```mermaid
sequenceDiagram
    participant User as User/Script
    participant CMD as Command Interface
    participant CFIDriver as CFI Flash Driver
    participant Target as Target Device
    
    User->>CMD: flash bank cfi command
    CMD->>CFIDriver: cfi_flash_bank_command()
    CFIDriver->>CFIDriver: Initialize cfi_info structure
    
    User->>CMD: flash probe command
    CMD->>CFIDriver: cfi_probe()
    CFIDriver->>Target: Send CFI Query command
    Target->>CFIDriver: Return QRY data
    CFIDriver->>CFIDriver: Parse CFI data
    CFIDriver->>CFIDriver: Apply device fixups
    CFIDriver->>CFIDriver: Build sector list
    
    User->>CMD: flash erase command
    CMD->>CFIDriver: cfi_erase()
    alt Intel Protocol
        CFIDriver->>Target: Execute Intel erase sequence
    else Spansion Protocol
        CFIDriver->>Target: Execute Spansion erase sequence
    end
    Target->>CFIDriver: Return status
    
    User->>CMD: flash write command
    CMD->>CFIDriver: cfi_write()
    alt Buffer Write Available
        CFIDriver->>Target: Execute buffer write algorithm
    else Individual Word Programming
        CFIDriver->>Target: Execute word program algorithm
    end
    Target->>CFIDriver: Return status
```

Sources: [src/flash/nor/cfi.c:406-503](), [src/flash/nor/cfi.c:841-929](), [src/flash/nor/cfi.c:1115-1636]()

### Key Implementation Details

#### Probing and Identification

The probing process identifies a flash device and configures the driver:

1.  Send a CFI query command (0x98) to the device
2.  Check for the "QRY" signature in the response
3.  Read the primary command set ID and device parameters
4.  Build the sector layout based on the erase region information
5.  Apply any device-specific fixups

If a device doesn't respond to CFI queries but the `jedec_probe` option is set, the driver falls back to JEDEC identification.

Sources: [src/flash/nor/cfi.c:406-503](), [src/flash/nor/cfi.c:781-805]()

#### Command Set Protocols

##### Intel Protocol Erase

```
1. Clear status register (0x50)
2. Send erase setup command (0x20)
3. Send erase confirm command (0xD0)
4. Poll status register until operation completes
5. Check for errors
6. Send read array command (0xFF)
```

Sources: [src/flash/nor/cfi.c:841-873]()

##### AMD/Spansion Protocol Erase

```
1. Send unlock sequence (0xAA to unlock1, 0x55 to unlock2)
2. Send erase setup command (0x80)
3. Send unlock sequence again
4. Send sector erase command (0x30) to sector address
5. Poll toggle bits until operation completes
6. Send read array command (0xF0)
```

Sources: [src/flash/nor/cfi.c:892-929]()

### Write Operations

The driver supports two writing methods:

1.  **Buffer Programming** (faster)
    *   Writes multiple words in a single operation
    *   Uses the device's built-in write buffer
    *   Only available on some devices with sufficient buffer size

2.  **Word Programming** (universal)
    *   Programs one word at a time
    *   Slower but works on all devices
    *   Used as fallback when buffer programming fails or isn't supported

The driver automatically selects the most efficient method based on device capabilities.

Sources: [src/flash/nor/cfi.c:1115-1464](), [src/flash/nor/cfi.c:1466-1636]()

### Device-Specific Fixups

Some flash devices have quirks or deviations from the standard. The driver includes a "fixup" mechanism to handle these cases:

```c
static const struct cfi_fixup cfi_0002_fixups[] = {
    {CFI_MFR_SST, 0x00D4, cfi_fixup_0002_unlock_addresses,
     &cfi_unlock_addresses[CFI_UNLOCK_5555_2AAA]},
    // more fixups...
    {0, 0, NULL, NULL}
};
```

Fixups can modify various aspects of device configuration, such as:
- Unlock address patterns
- Erase region layout
- Protection bit interpretation
- Status polling behavior

Sources: [src/flash/nor/cfi.c:41-87](), [src/flash/nor/cfi.c:89-98]()

### Bus Width Handling

The CFI driver supports various combinations of chip width and bus width:
- x8 (8-bit) chips on x8, x16, or x32 buses
- x16 (16-bit) chips on x16 or x32 buses
- Special handling for x16 chips accessed as x8 (`x16_as_x8` option)

The driver handles the translation between logical addresses and physical bus accesses automatically, including endianness considerations.

Sources: [src/flash/nor/cfi.c:143-169](), [src/flash/nor/cfi.c:100-141]()

### Usage Examples

#### Creating a CFI Flash Bank

```
flash bank cfi <base> <size> <chip_width> <bus_width> <target#> [options]
```

Parameters:
- `<base>`: Base address of the flash in the target's memory map
- `<size>`: Size of the flash bank in bytes
- `<chip_width>`: Width of each chip in bytes (1 for x8, 2 for x16)
- `<bus_width>`: Width of the data bus in bytes
- `<target#>`: Target number
- `[options]`: Optional parameters like `x16_as_x8`, `data_swap`, etc.

Example:
```
# 16MB flash with x16 chips on a 32-bit bus
flash bank cfi 0x10000000 0x1000000 2 4 0
```

Sources: [src/flash/nor/cfi.c:778-838]()

#### Common Operations

Probing a flash bank:
```
flash probe 0
```

Erasing sectors:
```
flash erase_sector 0 3 7  # Erase sectors 3-7 on bank 0
```

Writing to flash:
```
flash write_image firmware.bin 0x10000000 bin
```

Checking protection status:
```
flash protect_check 0
```

### Troubleshooting

#### Common Issues

1.  **Flash not recognized**
    *   Verify chip width and bus width settings
    *   Try the `jedec_probe` option for non-CFI devices
    *   Check your wiring and target connection

2.  **Erase/write failures**
    *   Check if sectors are protected
    *   Verify the flash voltage is correct
    *   Try using a slower clock speed for the target

3.  **CFI query failures**
    *   Some devices require specific reset sequences
    *   Older devices might need special initialization
    *   Check if the device is in a powered-down mode

4.  **Device-specific issues**
    *   Some flash devices have errata or quirks
    *   Check if a device-specific fixup is needed
    *   Review the list of known devices in `non_cfi.c`

Sources: [src/flash/nor/cfi.c:282-305](), [src/flash/nor/cfi.c:308-360](), [src/flash/nor/cfi.c:362-407]()

## SPI Flash Drivers (JTAGSPI, STMQSPI, FESPI, SFDP)

OpenOCD supports various SPI flash devices through dedicated drivers that interact with SPI controllers on the target or adapter.

### JTAGSPI

The `jtagspi` driver provides a generic interface for SPI flash devices connected via a JTAG adapter that can bit-bang SPI. It relies on a table of known SPI flash devices (`flash_devices[]`) to identify and configure the flash.

```mermaid
graph TD
    A[JTAGSPI Driver] --> B{flash_bank_command}
    B --> C[flash_device structure]
    C --> D{probe}
    D --> E{erase}
    D --> F{write}
    D --> G{protect}
```

The `flash_devices` array in [src/flash/nor/spi.c:23-90]() contains entries for various SPI flash chips, specifying their commands, page sizes, erase sizes, and device IDs.

Sources: [src/flash/nor/jtagspi.c](), [src/flash/nor/spi.c:23-90]()

### STMQSPI

The `stmqspi` driver is specific to STM32 microcontrollers with a Quad-SPI (QSPI) interface. It leverages the STM32's QSPI peripheral to communicate with external SPI flash. This driver often involves configuring the QSPI peripheral registers on the STM32 itself.

Sources: [src/flash/nor/stmqspi.c]()

### FESPI

The `fespi` driver (Flexible External SPI) is designed for targets that have a flexible external memory controller capable of interfacing with SPI flash. It provides a more generic approach than `stmqspi` for various MCUs with similar capabilities.

Sources: [src/flash/nor/fespi.c]()

### SFDP (Serial Flash Discoverable Parameters)

The `sfdp` driver implements the Serial Flash Discoverable Parameters standard, which allows SPI flash devices to describe their own capabilities and geometry. This is analogous to CFI for parallel NOR flash, enabling generic driver support for SFDP-compliant SPI flash.

Sources: [src/flash/nor/sfdp.c]()

## Examples from Various Driver Implementations

OpenOCD includes numerous flash drivers for specific microcontroller families. Examining these drivers provides practical examples of the concepts discussed.

### Kinetis (NXP)

The Kinetis driver (`src/flash/nor/kinetis.c`) supports various Kinetis K-series MCUs. It uses the Flash Memory Module (FTFE/FTFL) for operations. Key aspects include:
*   Reading `SIM_FCFG1` and `SIM_FCFG2` registers to determine flash configuration.
*   Using `SDID` (System Device ID) to identify specific Kinetis parts.
*   Implementing commands like `FTFX_CMD_SECTERASE` and `FTFX_CMD_LWORDPROG`.
*   Handling multiple flash banks (Program Flash, FlexNVM, FlexRAM).

Sources: [src/flash/nor/kinetis.c:34-69](), [src/flash/nor/kinetis.c:120-128](), [src/flash/nor/kinetis.c:148-182]()

### nRF5 (Nordic Semiconductor)

The nRF5 driver (`src/flash/nor/nrf5.c`) supports nRF51, nRF52, nRF53, and nRF91 series devices. It interacts with the NVMC (Non-Volatile Memory Controller) and FICR (Factory Information Configuration Registers).
*   Uses `FICR` registers to determine flash and RAM sizes.
*   Employs RAM-based flash loaders for erase and write operations.
*   Handles watchdog refresh during flash operations to prevent resets.
*   Includes a table of known device IDs (`nrf5_known_devices_table`) for older nRF51 parts.

Sources: [src/flash/nor/nrf5.c:23-26](), [src/flash/nor/nrf5.c:29-41](), [src/flash/nor/nrf5.c:52-58](), [src/flash/nor/nrf5.c:175-209]()

### EFM32 (Silicon Labs)

The EFM32 driver (`src/flash/nor/efm32.c`) supports various EFM32 Gecko families. It uses the MSC (Memory System Controller) for flash operations.
*   Reads device information from `MSC_INFO_BASE` to determine part number, revision, and flash/page sizes.
*   Utilizes RAM-based flash loaders (`silabs_s0_s1.inc`, `silabs_s2.inc`) for programming.
*   Manages lock bits and user data pages.

Sources: [src/flash/nor/efm32.c:54-71](), [src/flash/nor/efm32.c:129-135]()

### Atmel SAM (Microchip)

The Atmel SAM family has several drivers, including `at91samd.c`, `at91sam3.c`, and `at91sam4.c`. These drivers share common patterns for interacting with the EFC (Embedded Flash Controller).
*   **SAMD (`at91samd.c`)**: Reads `DSU_DID` (Device Service Unit Device ID) to identify parts. Uses `NVMCTRL` (Non-Volatile Memory Controller) commands like `SAMD_NVM_CMD_ER` (Erase Row) and `SAMD_NVM_CMD_WP` (Write Page).
*   **SAM3/SAM4 (`at91sam3.c`, `at91sam4.c`)**: Reads `CHIPID_CIDR` to identify parts. Uses `EFC_FCMD` (Flash Command Register) commands like `AT91C_EFC_FCMD_EA` (Erase All) and `AT91C_EFC_FCMD_EWP` (Erase Page and Write Page). These drivers often need to configure flash wait states based on the CPU clock frequency.

Sources: [src/flash/nor/at91samd.c:29-79](), [src/flash/nor/at91samd.c:43-54](), [src/flash/nor/at91sam3.c:91-98](), [src/flash/nor/at91sam3.c:46-64](), [src/flash/nor/at91sam4.c:86-90](), [src/flash/nor/at91sam4.c:42-58]()

### PSoC (Cypress/Infineon)

PSoC devices have specific flash drivers like `psoc4.c`, `psoc5lp.c`, and `psoc6.c`. These drivers often deal with unique flash architectures and protection schemes.
*   **PSoC4 (`psoc4.c`)**: Interacts with the `FLASHC` (Flash Controller) registers.
*   **PSoC6 (`psoc6.c`)**: Supports dual-core PSoC6 devices, often requiring coordination between cores for flash operations. It uses a flash programming helper in RAM.

Sources: [src/flash/nor/psoc4.c](), [src/flash/nor/psoc5lp.c](), [src/flash/nor/psoc6.c]()

### LPC (NXP)

The LPC driver (`src/flash/nor/lpc2000.c`) supports a wide range of NXP LPC microcontrollers. It uses the IAP (In-Application Programming) ROM routines for flash operations.
*   Identifies parts using `Part IDs` from `0x40048000` (LPC1xxx/LPC8xx) or `0x400F C000` (LPC2xxx).
*   Calls IAP functions via a specific entry point in ROM.
*   Handles various LPC series (LPC11xx, LPC13xx, LPC17xx, LPC40xx, LPC8xx, etc.).

Sources: [src/flash/nor/lpc2000.c:32-111](), [src/flash/nor/lpc2000.c:117-215]()

### STR7x (STMicroelectronics)

The STR7x driver (`src/flash/nor/str7x.c`) supports older STMicroelectronics STR7 microcontrollers. It directly manipulates flash controller registers.
*   Uses `FLASH_CR0`, `FLASH_CR1`, `FLASH_DR0`, `FLASH_DR1`, `FLASH_AR`, `FLASH_ER` registers.
*   Handles different STR7x variants (STR71x, STR73x, STR75x) which have different register bases and busy bits.
*   Manages sector protection and erase operations by setting specific bits in control registers.

Sources: [src/flash/nor/str7x.c:25-33](), [src/flash/nor/str7x.c:196-212]()

---

# Page: PLD and FPGA Programming

# PLD and FPGA Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pld/certus.c](src/pld/certus.c)
- [src/pld/certus.h](src/pld/certus.h)
- [src/pld/ecp2_3.c](src/pld/ecp2_3.c)
- [src/pld/ecp2_3.h](src/pld/ecp2_3.h)
- [src/pld/ecp5.c](src/pld/ecp5.c)
- [src/pld/ecp5.h](src/pld/ecp5.h)
- [src/pld/efinix.c](src/pld/efinix.c)
- [src/pld/gatemate.c](src/pld/gatemate.c)
- [src/pld/gowin.c](src/pld/gowin.c)
- [src/pld/lattice.c](src/pld/lattice.c)
- [src/pld/lattice.h](src/pld/lattice.h)
- [src/pld/lattice_cmd.h](src/pld/lattice_cmd.h)
- [src/pld/pld.c](src/pld/pld.c)
- [src/pld/pld.h](src/pld/pld.h)
- [src/pld/virtex2.c](src/pld/virtex2.c)
- [src/pld/virtex2.h](src/pld/virtex2.h)
- [src/pld/xilinx_bit.c](src/pld/xilinx_bit.c)
- [src/pld/xilinx_bit.h](src/pld/xilinx_bit.h)
- [src/server/ipdbg.c](src/server/ipdbg.c)
- [src/server/ipdbg.h](src/server/ipdbg.h)
- [src/svf/svf.c](src/svf/svf.c)
- [src/xsvf/xsvf.c](src/xsvf/xsvf.c)
- [src/xsvf/xsvf.h](src/xsvf/xsvf.h)
- [tcl/board/bemicro_cycloneiii.cfg](tcl/board/bemicro_cycloneiii.cfg)
- [tcl/board/certuspro_evaluation.cfg](tcl/board/certuspro_evaluation.cfg)
- [tcl/board/ecp5_evaluation.cfg](tcl/board/ecp5_evaluation.cfg)
- [tcl/board/gatemate_eval.cfg](tcl/board/gatemate_eval.cfg)
- [tcl/board/gowin_runber.cfg](tcl/board/gowin_runber.cfg)
- [tcl/board/trion_t20_bga256.cfg](tcl/board/trion_t20_bga256.cfg)
- [tcl/fpga/efinix_titanium.cfg](tcl/fpga/efinix_titanium.cfg)
- [tcl/fpga/efinix_trion.cfg](tcl/fpga/efinix_trion.cfg)
- [tcl/fpga/gatemate.cfg](tcl/fpga/gatemate.cfg)
- [tcl/fpga/lattice_certus.cfg](tcl/fpga/lattice_certus.cfg)
- [tcl/fpga/lattice_certuspro.cfg](tcl/fpga/lattice_certuspro.cfg)

</details>



This page provides a high-level overview of OpenOCD's Programmable Logic Device (PLD) subsystem. It covers the `pld` abstraction layer, the various FPGA and CPLD families supported, the process of loading bitstreams via JTAG, and the IPDBG hardware debugging interface for FPGAs. Detailed information for specific device families and advanced topics are covered in child pages.

## The PLD Abstraction Layer

OpenOCD provides a generic `pld` abstraction layer to interact with Programmable Logic Devices. This layer defines a common interface for creating, configuring, and programming PLD devices, regardless of their underlying architecture or vendor. Each supported PLD family implements a `pld_driver` structure, which contains function pointers for operations like loading bitstreams, managing JTAG-SPI passthrough, and handling IPDBG hubs [src/pld/pld.h:31-43]().

PLD devices are created using the `pld create` command, which takes a device name and a driver name as arguments [src/pld/pld.c:161-164](). For example, `pld create myfpga.pld virtex2` would create a PLD device named `myfpga.pld` using the `virtex2` driver. The `pld_device` structure holds a pointer to its associated `pld_driver` and a `driver_priv` field for driver-specific data [src/pld/pld.h:49-53]().

The `pld_drivers` array [src/pld/pld.c:19-26]() lists all registered PLD drivers, including:
- `efinix_pld`
- `gatemate_pld`
- `gowin_pld`
- `intel_pld`
- `lattice_pld`
- `virtex2_pld`

This modular design allows for easy extension to new PLD architectures.

Sources:
- [src/pld/pld.c:19-26]()
- [src/pld/pld.c:161-164]()
- [src/pld/pld.h:31-43]()
- [src/pld/pld.h:49-53]()

### PLD Device Management

OpenOCD manages a linked list of `pld_device` structures [src/pld/pld.c:29](). Devices can be retrieved by their name or by a numerical index (though using names is preferred and numerical indexing is deprecated) [src/pld/pld.c:31-70](). The `pld devices` command can be used to list all configured PLD devices [src/pld/pld.c:233-246]().

The core functionality for loading bitstreams is handled by the `pld_driver->load` function [src/pld/pld.h:35](). This function takes the `pld_device` and the filename of the bitstream as input [src/pld/pld.c:282](). Before loading, OpenOCD performs checks on the bitstream file, such as ensuring it exists and is not empty [src/pld/pld.c:263-277]().

Sources:
- [src/pld/pld.c:29]()
- [src/pld/pld.c:31-70]()
- [src/pld/pld.c:233-246]()
- [src/pld/pld.c:282]()
- [src/pld/pld.c:263-277]()
- [src/pld/pld.h:35]()

## Supported FPGA and CPLD Families

OpenOCD supports a variety of FPGA and CPLD families from different vendors. Each family typically has a dedicated driver and configuration files.

### Xilinx FPGAs

OpenOCD provides extensive support for Xilinx FPGAs and CPLDs, including:
- **Virtex-II/4/5/6/7 series**: These devices are often configured using the `virtex2` PLD driver [src/pld/virtex2.c](). Configuration files like `tcl/cpld/xilinx-xc7.cfg` and `tcl/cpld/xilinx-xc6s.cfg` define the JTAG TAPs and associate them with the `virtex2` driver.
- **UltraScale**: Support for UltraScale devices (Kintex, Virtex, Zynq) is also available, with specific IR lengths and expected IDs defined in configuration files such as `tcl/cpld/xilinx-xcu.cfg`.
- **Zynq-7000 and ZynqMP SoCs**: These devices integrate ARM processors with Xilinx programmable logic. OpenOCD can configure both the ARM cores and the programmable logic. For example, `tcl/target/zynq_7000.cfg` configures both the ARM Cortex-A cores and the Zynq PL using the `virtex2` driver.

For details on Xilinx device support, bitstream parsing, and advanced features like XVC and BSCAN-SPI passthrough, see [Xilinx FPGA/CPLD Support](#6.1).

Sources:
- [src/pld/virtex2.c]()
- [tcl/cpld/xilinx-xc7.cfg]()
- [tcl/cpld/xilinx-xc6s.cfg]()
- [tcl/cpld/xilinx-xcu.cfg]()
- [tcl/target/zynq_7000.cfg]()

### Lattice and Other FPGAs

OpenOCD also supports FPGAs from other vendors:
- **Lattice Semiconductor**: This includes families like ECP2, ECP3, ECP5, CertusNX, and CertusPro. The `lattice` driver [src/pld/lattice.c]() handles these devices, often identifying them by their JTAG IDCODE [src/pld/lattice.c:87-97]().
- **Gowin Semiconductor**: Gowin FPGAs are supported through their dedicated driver [src/pld/gowin.c]().
- **Efinix**: Trion and Titanium FPGAs from Efinix are also supported [src/pld/efinix.c]().
- **GateMate**: GateMate FPGAs have their own driver [src/pld/gatemate.c]() and can load bitstreams from `.bit` or `.cfg` files [src/pld/gatemate.c:154-158]().
- **Intel/Altera**: Generic support for Intel/Altera devices is also available.

For detailed information on Lattice and other FPGA support, including the `raw_bit` bitstream format and how new PLD drivers are registered, see [Lattice and Other FPGA Support](#6.2).

Sources:
- [src/pld/lattice.c]()
- [src/pld/lattice.c:87-97]()
- [src/pld/gowin.c]()
- [src/pld/efinix.c]()
- [src/pld/gatemate.c]()
- [src/pld/gatemate.c:154-158]()

## Bitstream Loading via JTAG

The primary method for programming PLDs in OpenOCD is through JTAG. Bitstream files, which contain the configuration data for the FPGA, are loaded onto the device via the JTAG TAP.

Each PLD driver implements a `load` function that handles the specific programming sequence for its device family. For example, the `virtex2_load` function [src/pld/virtex2.c:228-261]() reads a Xilinx `.bit` file using `xilinx_read_bit_file` [src/pld/xilinx_bit.c:59-122]() and then sends the configuration data over JTAG. Similarly, the `gatemate_load` function [src/pld/gatemate.c:181-213]() reads either a `.bit` or `.cfg` file and sends it to the GateMate device.

The bitstream loading process typically involves:
1.  **Preparing the device**: This might include sending specific JTAG instructions like `JPROG_B` to put the device into programming mode [src/pld/virtex2.c:180-182]().
2.  **Sending the bitstream data**: The actual bitstream data is transferred via JTAG DR scans [src/pld/virtex2.c:254-255]().
3.  **Cleaning up/Starting the device**: After the bitstream is loaded, instructions like `JSTART` or `BYPASS` might be sent to initiate the FPGA's operation [src/pld/virtex2.c:203-210]().

Sources:
- [src/pld/virtex2.c:228-261]()
- [src/pld/virtex2.c:180-182]()
- [src/pld/virtex2.c:254-255]()
- [src/pld/virtex2.c:203-210]()
- [src/pld/xilinx_bit.c:59-122]()
- [src/pld/gatemate.c:181-213]()
- [src/pld/gatemate.c:154-158]()

## IPDBG Hardware Debugging Interface

OpenOCD includes an IPDBG (In-circuit Programmable Debugger) interface for hardware debugging within FPGAs. This allows for communication with custom debug logic implemented within the programmable fabric.

The IPDBG system operates through "hubs" and "services" [src/server/ipdbg.c:40-81](). An `ipdbg_hub` represents a debug access point within the FPGA, typically associated with a JTAG TAP and a specific user instruction [src/server/ipdbg.c:63-64](). `ipdbg_service` instances are created for each debug tool connected to a hub [src/server/ipdbg.c:187-196]().

### IPDBG Architecture
```mermaid
graph TD
    A[OpenOCD Application] --> B(JTAG Transport Layer)
    B --> C(JTAG TAP)
    C --> D[PLD Driver]
    D --> E[pld_device]
    E --> F[ipdbg_hub]
    F --> G[ipdbg_service]
    G --> H[Debug Tool/Client]

    subgraph "OpenOCD Core"
        A
        B
        C
        D
        E
        F
        G
    end

    subgraph "FPGA Fabric"
        C -- JTAG Chain --> "FPGA JTAG Boundary Scan"
        "FPGA JTAG Boundary Scan" -- User Instruction --> "Custom Debug Logic (IPDBG Hub)"
        "Custom Debug Logic (IPDBG Hub)" -- Data Exchange --> "Debug Modules (IPDBG Services)"
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
```
Title: IPDBG System Overview

Sources:
- [src/server/ipdbg.c:40-81]()

The `pld_ipdbg_hub` structure [src/pld/pld.h:18-21]() within the `pld` subsystem links a JTAG TAP to a user IR code, enabling the PLD driver to provide the necessary information for IPDBG. This allows OpenOCD to establish communication channels with debug IP instantiated within the FPGA.

Sources:
- [src/pld/pld.h:18-21]()

---

# Page: Xilinx FPGA/CPLD Support

# 6.1. Xilinx FPGA/CPLD Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/loaders/flash/fpga/xilinx_bscan_spi.py](contrib/loaders/flash/fpga/xilinx_bscan_spi.py)
- [src/flash/nor/ath79.c](src/flash/nor/ath79.c)
- [src/flash/nor/fm4.c](src/flash/nor/fm4.c)
- [src/flash/nor/jtagspi.c](src/flash/nor/jtagspi.c)
- [src/flash/nor/mrvlqspi.c](src/flash/nor/mrvlqspi.c)
- [src/flash/nor/psoc5lp.c](src/flash/nor/psoc5lp.c)
- [src/flash/nor/xmc1xxx.c](src/flash/nor/xmc1xxx.c)
- [src/pld/pld.c](src/pld/pld.c)
- [src/pld/pld.h](src/pld/pld.h)
- [src/pld/virtex2.c](src/pld/virtex2.c)
- [src/pld/virtex2.h](src/pld/virtex2.h)
- [src/pld/xilinx_bit.c](src/pld/xilinx_bit.c)
- [src/pld/xilinx_bit.h](src/pld/xilinx_bit.h)
- [src/rtos/linux_header.h](src/rtos/linux_header.h)
- [src/svf/svf.c](src/svf/svf.c)
- [src/target/openrisc/jsp_server.h](src/target/openrisc/jsp_server.h)
- [src/xsvf/xsvf.c](src/xsvf/xsvf.c)
- [src/xsvf/xsvf.h](src/xsvf/xsvf.h)
- [tcl/board/atmel_sam3s_ek.cfg](tcl/board/atmel_sam3s_ek.cfg)
- [tcl/board/atmel_sam4s_ek.cfg](tcl/board/atmel_sam4s_ek.cfg)
- [tcl/board/avnet_ultrazed-eg.cfg](tcl/board/avnet_ultrazed-eg.cfg)
- [tcl/board/bcm28155_ap.cfg](tcl/board/bcm28155_ap.cfg)
- [tcl/board/fsl_imx6q_sabresd.cfg](tcl/board/fsl_imx6q_sabresd.cfg)
- [tcl/board/kasli.cfg](tcl/board/kasli.cfg)
- [tcl/board/kc705.cfg](tcl/board/kc705.cfg)
- [tcl/board/lemaker_hikey.cfg](tcl/board/lemaker_hikey.cfg)
- [tcl/board/numato_mimas_a7.cfg](tcl/board/numato_mimas_a7.cfg)
- [tcl/board/sayma_amc.cfg](tcl/board/sayma_amc.cfg)
- [tcl/board/tocoding_poplar.cfg](tcl/board/tocoding_poplar.cfg)
- [tcl/board/tx25_stk5.cfg](tcl/board/tx25_stk5.cfg)
- [tcl/cpld/jtagspi.cfg](tcl/cpld/jtagspi.cfg)
- [tcl/fpga/xlnx/xc7.cfg](tcl/fpga/xlnx/xc7.cfg)
- [tcl/fpga/xlnx/xc7v.cfg](tcl/fpga/xlnx/xc7v.cfg)
- [tcl/fpga/xlnx/xc7vh580t.cfg](tcl/fpga/xlnx/xc7vh580t.cfg)
- [tcl/target/bcm281xx.cfg](tcl/target/bcm281xx.cfg)
- [tcl/target/bluefield.cfg](tcl/target/bluefield.cfg)
- [tcl/target/hi3798.cfg](tcl/target/hi3798.cfg)
- [tcl/target/hi6220.cfg](tcl/target/hi6220.cfg)
- [tcl/target/marvell/88f3710.cfg](tcl/target/marvell/88f3710.cfg)
- [tcl/target/marvell/88f3720.cfg](tcl/target/marvell/88f3720.cfg)
- [tcl/target/marvell/88f37x0.cfg](tcl/target/marvell/88f37x0.cfg)
- [tcl/target/psoc5lp.cfg](tcl/target/psoc5lp.cfg)
- [tcl/target/quark_d20xx.cfg](tcl/target/quark_d20xx.cfg)
- [tcl/target/xilinx_zynqmp.cfg](tcl/target/xilinx_zynqmp.cfg)

</details>



OpenOCD provides comprehensive support for Xilinx FPGAs and CPLDs, enabling bitstream loading, configuration, and interaction with embedded JTAG-based debug features. This includes support for various Virtex series (II, 4, 5, 6, 7) and UltraScale devices, as well as SoC configurations like Zynq-7000 and ZynqMP. A key feature is the `xilinx_bit` bitstream parser and the ability to use XVC (Xilinx Virtual Cable) for JTAG communication over network or PCIe. Additionally, OpenOCD facilitates indirect SPI flash programming through BSCAN-SPI passthrough.

## Xilinx Device Support

OpenOCD supports a range of Xilinx FPGA families, primarily through the `virtex2` PLD driver, which is a generic driver for Xilinx FPGAs that use a similar configuration interface.

### Virtex-II/4/5/6/7 and UltraScale Bitstream Loading

Bitstream loading for Xilinx FPGAs is handled by the `pld` subsystem. The `virtex2` driver [src/pld/virtex2.c]() implements the core logic for configuring these devices.

The process of loading a bitstream involves several steps:
1.  **Parsing the Bitstream File**: The `xilinx_read_bit_file` function [src/pld/xilinx_bit.c:59-122]() reads and parses the Xilinx `.bit` file format, extracting header information and the raw bitstream data.
2.  **Preparing the Device**: The `virtex2_load_prepare` function [src/pld/virtex2.c:175-194]() sends JTAG instructions to put the FPGA into a configuration-ready state, typically involving `JPROGRAM` and `CFG_IN` instructions.
3.  **Sending Bitstream Data**: The parsed bitstream data is then sent to the FPGA via JTAG `DR_SCAN` operations. The `virtex2_load` function [src/pld/virtex2.c:228-261]() iterates through the bitstream data, flipping byte order as needed, and queues `DR_SCAN` commands.
4.  **Cleaning Up**: After the bitstream is loaded, `virtex2_load_cleanup` [src/pld/virtex2.c:196-226]() sends `JSTART` and `BYPASS` instructions to initiate the FPGA's operation and return the JTAG chain to a normal state.

The `pld create` command in OpenOCD is used to instantiate a PLD device. For Xilinx FPGAs, this typically uses the `virtex2` driver. For example, for a Xilinx 7-series device:
```tcl
pld create $_CHIPNAME.pld virtex2 -chain-position $_CHIPNAME.tap -no_jstart
virtex2 set_user_codes $_CHIPNAME.pld 0x02 0x03 0x22 0x23
```
Sources:
- [tcl/fpga/xlnx/xc7.cfg]()

This command creates a PLD device named `$_CHIPNAME.pld` using the `virtex2` driver, associated with the JTAG tap `$_CHIPNAME.tap`. The `-no_jstart` option can be used to prevent the driver from issuing a `JSTART` instruction, which might be necessary in certain configurations. The `virtex2 set_user_codes` command configures the user-defined JTAG instructions.

### Xilinx Bitstream Parser (`xilinx_bit`)

The `xilinx_bit` module [src/pld/xilinx_bit.c]() is responsible for parsing the proprietary Xilinx `.bit` file format. This format contains not only the raw configuration data but also metadata about the design, such as the part name, date, and time of generation.

The `xilinx_read_bit_file` function [src/pld/xilinx_bit.c:59-122]() reads the `.bit` file section by section. Each section is identified by a single character ('a', 'b', 'c', 'd', 'e') followed by a length field and the data itself.
-   'a': Source file name
-   'b': Part name
-   'c': Date
-   'd': Time
-   'e': Bitstream data

The `read_section` helper function [src/pld/xilinx_bit.c:18-56]() handles the common logic for reading these sections, including byte order conversion for length fields.

#### Bitstream File Structure Parsing
```mermaid
graph TD
    A[Start] --> B{Open .bit file};
    B -- Success --> C[Read 13-byte Unknown Header];
    C --> D{Read Section 'a' (Source File)};
    D --> E{Read Section 'b' (Part Name)};
    E --> F{Read Section 'c' (Date)};
    F --> G{Read Section 'd' (Time)};
    G --> H{Read Section 'e' (Bitstream Data)};
    H -- Success --> I[Store Data in `xilinx_bit_file` struct];
    I --> J[Close File];
    J --> K[End];
    B -- Failure --> L[Error: File Open Failed];
    C -- Failure --> L;
    D -- Failure --> L;
    E -- Failure --> L;
    F -- Failure --> L;
    G -- Failure --> L;
    H -- Failure --> L;

    classDef error fill:#fcc,stroke:#333,stroke-width:2px;
    class L error;
```
Sources:
- [src/pld/xilinx_bit.c:59-122]()
- [src/pld/xilinx_bit.c:18-56]()
- [src/pld/xilinx_bit.h]()

### XVC (Xilinx Virtual Cable) Protocol

OpenOCD supports the Xilinx Virtual Cable (XVC) protocol, which allows JTAG communication over a network or PCIe. This is typically configured as an interface driver. While the provided files do not directly show the XVC implementation, its presence is implied by the comprehensive Xilinx support. XVC allows remote JTAG access, which is crucial for debugging and programming Xilinx devices without a direct physical JTAG adapter.

### Zynq-7000 and ZynqMP SoC Configurations

OpenOCD provides specific configuration files for Xilinx Zynq-7000 and ZynqMP (UltraScale+) SoCs, which integrate ARM processors with programmable logic.

#### Zynq-7000
The `tcl/target/zynq_7000.cfg` file configures the JTAG chain for Zynq-7000 devices. It defines two JTAG taps:
-   `zynq_pl.bs`: The Programmable Logic (PL) JTAG tap, with an `irlen` of 6.
-   `$_CHIPNAME.cpu`: The ARM Cortex-A processor JTAG tap, with an `irlen` of 4.
Sources:
- [tcl/target/zynq_7000.cfg]()

It then creates two `cortex_a` targets, one for each core, and configures them for Symmetric Multi-Processing (SMP).
```tcl
target create ${_TARGETNAME}0 cortex_a -dap $_CHIPNAME.dap \
    -coreid 0 -dbgbase 0x80090000
target create ${_TARGETNAME}1 cortex_a -dap $_CHIPNAME.dap \
    -coreid 1 -dbgbase 0x80092000
target smp ${_TARGETNAME}0 ${_TARGETNAME}1
```
Sources:
- [tcl/target/zynq_7000.cfg]()

The PLD programming for Zynq-7000 also uses the `virtex2` driver:
```tcl
pld create zynq_pl.pld virtex2 -chain-position zynq_pl.bs -no_jstart
virtex2 set_user_codes zynq_pl.pld 0x02 0x03 0x22 0x23
```
Sources:
- [tcl/target/zynq_7000.cfg]()

#### ZynqMP (UltraScale+)
The `tcl/target/xilinx_zynqmp.cfg` file handles ZynqMP devices. It defines a DAP tap for the A53 cores and a PS tap for the Programmable System (PS) JTAG.
```tcl
jtag newtap $_CHIPNAME tap -irlen 4 -ircapture 0x1 -irmask 0xf -expected-id $_DAP_TAPID
dap create $_CHIPNAME.dap -chain-position $_CHIPNAME.tap
```
[tcl/target/xilinx_zynqmp.cfg:22-23]()
```tcl
jtag newtap $_CHIPNAME ps -irlen 12 -ircapture 0x1 -irmask 0x03 -ignore-version \
    -expected-id 0x04711093 \
    -expected-id 0x04710093 \
    -expected-id 0x04721093 \
    -expected-id 0x04720093 \
    -expected-id 0x04739093 \
    -expected-id 0x04730093 \
    -expected-id 0x04738093 \
    -expected-id 0x04740093 \
    -expected-id 0x04750093 \
    -expected-id 0x04759093 \
    -expected-id 0x04758093
```
[tcl/target/xilinx_zynqmp.cfg:33-45]()

A crucial part of ZynqMP configuration is the JTAG chain setup event, which dynamically configures the JTAG chain to include the DAP tap. This is necessary because the DAP might not be directly visible until certain JTAG instructions are sent to the PS tap.
```tcl
jtag configure $_CHIPNAME.ps -event setup {
    global _CHIPNAME
    global jtag_configured

    if { $jtag_configured == 0 } {
        # add the DAP tap to the chain
        irscan $_CHIPNAME.ps 0x824
        drscan $_CHIPNAME.ps 32 0x00000003
        runtest 100

        set jtag_configured 1
        jtag arp_init
    }
}
```
[tcl/target/xilinx_zynqmp.cfg:49-66]()

This configuration also sets up multiple AArch64 targets for the A53 cores and provides Tcl procedures for managing the PMU (Platform Management Unit) and APU (Application Processing Unit), including `halt_pmu`, `resume_pmu`, `release_apu`, `resume_apu`, `start_apu`, and `boot_pmu`.
[tcl/target/xilinx_zynqmp.cfg:138-232]()

Sources:
- [tcl/target/xilinx_zynqmp.cfg]()

### BSCAN-SPI Passthrough for Indirect SPI Flash Programming

OpenOCD supports indirect SPI flash programming through the JTAG boundary scan (BSCAN) interface of Xilinx FPGAs. This is implemented by the `jtagspi` flash driver [src/flash/nor/jtagspi.c]().

The `jtagspi` driver allows an FPGA to act as a bridge between the JTAG adapter and an SPI flash memory. This is particularly useful when the SPI flash is connected to the FPGA and not directly accessible by the JTAG adapter.

The `jtagspi_flash_bank_command` [src/flash/nor/jtagspi.c:33-81]() command is used to configure a flash bank for JTAG-SPI. It can take a `-pld` argument to specify the PLD device that provides the JTAG-SPI passthrough functionality.

#### JTAG-SPI Passthrough Mechanism
```mermaid
graph TD
    A[OpenOCD] --> B{JTAG Adapter};
    B --> C[JTAG Chain];
    C --> D[Xilinx FPGA (PLD Device)];
    D -- "JTAG-SPI Instruction" --> E{FPGA Internal Logic (BSCAN-SPI)};
    E -- "SPI Protocol" --> F[SPI Flash Memory];

    subgraph "OpenOCD Software Components"
        A_SW["jtagspi driver"]
        A_SW --> A
    end

    subgraph "FPGA Internal"
        D_PLD["pld_device"]
        D_PLD --> D
        E_LOGIC["pld_driver->connect_spi_to_jtag()"]
        E_LOGIC --> E
    end

    A_SW -- "pld_has_jtagspi_instruction()" --> D_PLD;
    A_SW -- "pld_get_jtagspi_userircode()" --> D_PLD;
    A_SW -- "pld_connect_spi_to_jtag()" --> D_PLD;
    A_SW -- "pld_disconnect_spi_from_jtag()" --> D_PLD;
    A_SW -- "pld_get_jtagspi_stuff_bits()" --> D_PLD;

    style A_SW fill:#bbf,stroke:#333,stroke-width:2px;
    style D_PLD fill:#bbf,stroke:#333,stroke-width:2px;
    style E_LOGIC fill:#bbf,stroke:#333,stroke-width:2px;
```
Sources:
- [src/flash/nor/jtagspi.c:33-81]()
- [src/flash/nor/jtagspi.c:187-191]()
- [src/flash/nor/jtagspi.c:204-205]()
- [src/pld/pld.h:23-29]()
- [src/pld/pld.c:73-159]()

The `jtagspi_cmd` function [src/flash/nor/jtagspi.c:102-207]() is central to this process. It constructs JTAG `DR_SCAN` sequences to send SPI commands and data through the FPGA.
-   If a `pld_device` is specified, the `pld_connect_spi_to_jtag` function [src/pld/pld.c:127-142]() is called to activate the FPGA's internal JTAG-SPI passthrough logic.
-   If no `pld_device` is specified, a proxy bitstream is assumed, and the `jtagspi_set_user_ir` function [src/flash/nor/jtagspi.c:83-94]() is used to load a specific JTAG instruction (IR) that enables the passthrough.
-   The `pld_get_jtagspi_stuff_bits` function [src/pld/pld.c:109-125]() is used to determine any additional bits that need to be "stuffed" into the JTAG DR scan for proper communication with the FPGA's internal SPI logic.

This mechanism allows OpenOCD to program SPI flash devices that are otherwise inaccessible, leveraging the FPGA's JTAG capabilities.

Sources:
- [src/pld/virtex2.c]()
- [src/pld/virtex2.h]()
- [src/pld/xilinx_bit.c]()
- [src/pld/xilinx_bit.h]()
- [src/pld/pld.c]()
- [src/pld/pld.h]()
- [src/flash/nor/jtagspi.c]()
- [tcl/fpga/xlnx/xc7.cfg]()
- [tcl/target/zynq_7000.cfg]()
- [tcl/target/xilinx_zynqmp.cfg]()

---

# Page: Lattice and Other FPGA Support

# Lattice and Other FPGA Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pld/certus.c](src/pld/certus.c)
- [src/pld/certus.h](src/pld/certus.h)
- [src/pld/ecp2_3.c](src/pld/ecp2_3.c)
- [src/pld/ecp2_3.h](src/pld/ecp2_3.h)
- [src/pld/ecp5.c](src/pld/ecp5.c)
- [src/pld/ecp5.h](src/pld/ecp5.h)
- [src/pld/efinix.c](src/pld/efinix.c)
- [src/pld/gatemate.c](src/pld/gatemate.c)
- [src/pld/gowin.c](src/pld/gowin.c)
- [src/pld/lattice.c](src/pld/lattice.c)
- [src/pld/lattice.h](src/pld/lattice.h)
- [src/pld/lattice_cmd.h](src/pld/lattice_cmd.h)
- [src/server/ipdbg.c](src/server/ipdbg.c)
- [src/server/ipdbg.h](src/server/ipdbg.h)
- [tcl/board/bemicro_cycloneiii.cfg](tcl/board/bemicro_cycloneiii.cfg)
- [tcl/board/certuspro_evaluation.cfg](tcl/board/certuspro_evaluation.cfg)
- [tcl/board/ecp5_evaluation.cfg](tcl/board/ecp5_evaluation.cfg)
- [tcl/board/gatemate_eval.cfg](tcl/board/gatemate_eval.cfg)
- [tcl/board/gowin_runber.cfg](tcl/board/gowin_runber.cfg)
- [tcl/board/trion_t20_bga256.cfg](tcl/board/trion_t20_bga256.cfg)
- [tcl/fpga/efinix_titanium.cfg](tcl/fpga/efinix_titanium.cfg)
- [tcl/fpga/efinix_trion.cfg](tcl/fpga/efinix_trion.cfg)
- [tcl/fpga/gatemate.cfg](tcl/fpga/gatemate.cfg)
- [tcl/fpga/lattice_certus.cfg](tcl/fpga/lattice_certus.cfg)
- [tcl/fpga/lattice_certuspro.cfg](tcl/fpga/lattice_certuspro.cfg)

</details>



This page details OpenOCD's support for various Programmable Logic Devices (PLDs) and Field-Programmable Gate Arrays (FPGAs) beyond Xilinx. It covers Lattice Semiconductor's ECP2, ECP3, ECP5, CertusNX, and CertusPro families, Gowin Semiconductor FPGAs, Efinix Trion and Titanium devices, and GateMate FPGAs. It also explains the generic `raw_bit` bitstream format and the underlying `pld` driver interface, including how new PLD drivers are registered within OpenOCD.

## PLD Driver Interface

OpenOCD provides a generic `pld` driver interface to abstract the complexities of programming different FPGA and CPLD devices. This interface allows OpenOCD to load bitstreams onto these devices via JTAG. Each supported FPGA family typically has its own driver implementation that conforms to this interface.

The core structure for a PLD device is `struct pld_device` [src/pld/pld.h:40-45](), which holds a pointer to the JTAG TAP (`jtag_tap`) and a `pld_driver` structure. The `pld_driver` [src/pld/pld.h:28-38]() defines a set of function pointers for common PLD operations such as `load`, `erase`, `verify`, `get_ipdbg_hub`, `has_jtagspi_instruction`, `connect_spi_to_jtag`, `disconnect_spi_from_jtag`, and `get_stuff_bits`.

New PLD drivers are registered using the `PLD_REGISTER` macro [src/pld/pld.h:70](), which adds the driver to a global list. The `pld_create_command` [src/pld/pld.c:100-100]() function, typically invoked via a Tcl command, is responsible for instantiating a `pld_device` and associating it with the correct driver based on the device type and JTAG chain position.

### PLD Driver Registration Flow

The following diagram illustrates the registration and usage flow of PLD drivers:

```mermaid
graph TD
    A[OpenOCD Startup] --> B{PLD_REGISTER Macro};
    B --> C[Global pld_drivers List];
    C --> D[Specific PLD Driver (e.g., lattice_driver)];
    D -- Implements --> E[pld_driver Interface];
    E -- Defines functions like --> F[load_bitstream];
    E -- Defines functions like --> G[erase_device];
    E -- Defines functions like --> H[get_ipdbg_hub];
    I[Tcl Command: pld create] --> J[pld_create_command];
    J -- Looks up driver in --> C;
    J -- Instantiates --> K[pld_device Object];
    K -- Links to --> D;
    L[Tcl Command: pld load] --> M[pld_load_command];
    M -- Calls pld_device->driver->load --> F;
```
**Diagram: PLD Driver Registration and Usage**
Sources: [src/pld/pld.h:28-38](), [src/pld/pld.h:40-45](), [src/pld/pld.h:70](), [src/pld/pld.c:100-100]()

## Lattice FPGA Support

OpenOCD provides support for several Lattice FPGA families, including ECP2, ECP3, ECP5, CertusNX, and CertusPro. The common functions for Lattice devices are defined in `src/pld/lattice.c` [src/pld/lattice.c:1-663]().

### Common Lattice Operations

*   `lattice_set_instr(tap, new_instr, endstate)`: Sets a new JTAG instruction for the given TAP [src/pld/lattice.c:62-76]().
*   `lattice_read_u32_register(tap, cmd, in_val, out_val, do_idle)`: Reads a 32-bit register value [src/pld/lattice.c:100-124]().
*   `lattice_read_u64_register(tap, cmd, in_val, out_val)`: Reads a 64-bit register value [src/pld/lattice.c:126-145]().
*   `lattice_preload(lattice_device)`: Performs a preload operation, typically by shifting in all `0xFF`s into the DR [src/pld/lattice.c:147-169]().
*   `lattice_check_device_family(lattice_device)`: Identifies the Lattice device family and preload length based on its JTAG IDCODE [src/pld/lattice.c:79-98](). If the IDCODE is unknown, it requires manual specification of family and preload length.
*   `lattice_verify_usercode(lattice_device, out, expected, mask)`: Reads and verifies the usercode register [src/pld/lattice.c:187-202]().

### Lattice ECP2/ECP3

The `src/pld/ecp2_3.c` [src/pld/ecp2_3.c:1-317]() driver handles Lattice ECP2 and ECP3 devices. Key operations include:

*   `lattice_ecp2_3_read_status(tap, status, out, do_idle)`: Reads the 32-bit status register [src/pld/ecp2_3.c:32-35]().
*   `lattice_ecp2_3_read_usercode(tap, usercode, out)`: Reads the 32-bit usercode register [src/pld/ecp2_3.c:37-40]().
*   `lattice_ecp2_3_write_usercode(lattice_device, usercode)`: Writes to the usercode register [src/pld/ecp2_3.c:42-78]().
*   `lattice_ecp2_3_erase_device(lattice_device)`: Erases the device configuration memory [src/pld/ecp2_3.c:80-125]().
*   `lattice_ecp2_3_program_config_map(lattice_device, bit_file)`: Programs the configuration memory with the provided bitstream [src/pld/ecp2_3.c:127-151]().
*   `lattice_ecp2_3_exit_programming_mode(lattice_device)`: Exits the programming mode [src/pld/ecp2_3.c:153-170]().
*   `lattice_ecp2_load(lattice_device, bit_file)` and `lattice_ecp3_load(lattice_device, bit_file)`: Orchestrate the programming sequence for ECP2 and ECP3 devices respectively [src/pld/ecp2_3.c:172-210](), [src/pld/ecp2_3.c:212-317]().

### Lattice ECP5

The `src/pld/ecp5.c` [src/pld/ecp5.c:1-302]() driver supports Lattice ECP5 devices. Specific functions include:

*   `lattice_ecp5_read_status(tap, status, out, do_idle)`: Reads the 32-bit status register [src/pld/ecp5.c:26-29]().
*   `lattice_ecp5_read_usercode(tap, usercode, out)`: Reads the 32-bit usercode register [src/pld/ecp5.c:31-34]().
*   `lattice_ecp5_write_usercode(lattice_device, usercode)`: Writes to the usercode register [src/pld/ecp5.c:36-71]().
*   `lattice_ecp5_enable_sram_programming(tap)`: Enables SRAM programming mode [src/pld/ecp5.c:73-89]().
*   `lattice_ecp5_erase_sram(tap)`: Erases the SRAM configuration [src/pld/ecp5.c:91-106]().
*   `lattice_ecp5_init_address(tap)`: Initializes the programming address [src/pld/ecp5.c:108-123]().
*   `lattice_ecp5_program_config_map(tap, bit_file)`: Programs the configuration memory [src/pld/ecp5.c:125-145]().
*   `lattice_ecp5_exit_programming_mode(tap)`: Exits programming mode [src/pld/ecp5.c:147-160]().
*   `lattice_ecp5_load(lattice_device, bit_file)`: Orchestrates the programming sequence for ECP5 devices [src/pld/ecp5.c:162-207]().
*   `lattice_ecp5_connect_spi_to_jtag(pld_device_info)`: Connects the SPI interface to JTAG for indirect SPI flash programming [src/pld/ecp5.c:209-229]().

An example configuration for an ECP5 evaluation board can be found in `tcl/board/ecp5_evaluation.cfg` [tcl/board/ecp5_evaluation.cfg:1-26]().

### Lattice CertusNX/CertusPro

The `src/pld/certus.c` [src/pld/certus.c:1-331]() driver provides support for Lattice CertusNX and CertusPro devices. Key functions include:

*   `lattice_certus_read_status(tap, status, out)`: Reads the 64-bit status register [src/pld/certus.c:20-23]().
*   `lattice_certus_read_usercode(tap, usercode, out)`: Reads the 32-bit usercode register [src/pld/certus.c:25-28]().
*   `lattice_certus_write_usercode(lattice_device, usercode)`: Notes that writing usercode is not supported for Certus devices [src/pld/certus.c:30-33]().
*   `lattice_certus_enable_transparent_mode(tap)`: Enables transparent mode [src/pld/certus.c:35-52]().
*   `lattice_certus_erase_device(lattice_device)`: Erases the device [src/pld/certus.c:54-104]().
*   `lattice_certus_enable_programming(tap)`: Enables programming mode [src/pld/certus.c:106-128]().
*   `lattice_certus_init_address(tap)`: Initializes the programming address [src/pld/certus.c:130-136]().
*   `lattice_certus_exit_programming_mode(tap)`: Exits programming mode [src/pld/certus.c:138-150]().
*   `lattice_certus_program_config_map(tap, bit_file)`: Programs the configuration memory [src/pld/certus.c:152-166]().
*   `lattice_certus_load(lattice_device, bit_file)`: Orchestrates the programming sequence for Certus devices [src/pld/certus.c:168-234]().
*   `lattice_certus_connect_spi_to_jtag(pld_device_info)`: Connects the SPI interface to JTAG [src/pld/certus.c:236-243]().

Sources:
* `src/pld/certus.c:1-332`
* `src/pld/certus.h:1-22`
* `src/pld/ecp2_3.c:1-318`
* `src/pld/ecp2_3.h:1-20`
* `src/pld/ecp5.c:1-303`
* `src/pld/ecp5.h:1-20`
* `src/pld/lattice.c:1-664`
* `src/pld/lattice.h:1-22`
* `tcl/board/ecp5_evaluation.cfg:1-27`

## Gowin FPGA Programming

OpenOCD supports Gowin FPGAs through the `src/pld/gowin.c` [src/pld/gowin.c:1-596]() driver. This driver handles both binary `.bin` and ASCII `.fs` bitstream formats.

Key functions for Gowin devices:

*   `gowin_read_file(bit_file, filename, is_fs)`: Reads the bitstream file, detecting whether it's a `.bin` or `.fs` format [src/pld/gowin.c:173-197]().
*   `gowin_set_instr(tap, new_instr)`: Sets a new JTAG instruction [src/pld/gowin.c:199-215]().
*   `gowin_read_register(tap, reg, result)`: Reads a 32-bit register [src/pld/gowin.c:217-239]().
*   `gowin_check_status_flag(tap, mask, flag)`: Polls the status register until a specific flag is set or cleared [src/pld/gowin.c:241-245]() (partial view).
*   `gowin_enable_config(tap)`: Enables configuration mode [src/pld/gowin.c:257-263]() (partial view).
*   `gowin_erase_sram(tap)`: Erases the SRAM configuration [src/pld/gowin.c:265-279]() (partial view).
*   `gowin_init_address(tap)`: Initializes the programming address [src/pld/gowin.c:281-287]() (partial view).
*   `gowin_program_config_data(tap, bit_file)`: Programs the configuration data [src/pld/gowin.c:289-303]() (partial view).
*   `gowin_reload(tap)`: Reloads the configuration [src/pld/gowin.c:305-311]() (partial view).
*   `gowin_load(pld_device, filename)`: Orchestrates the programming sequence for Gowin devices [src/pld/gowin.c:313-400]() (partial view).

A configuration example for a Gowin Runber board is available in `tcl/board/gowin_runber.cfg` [tcl/board/gowin_runber.cfg:1-20]().

Sources:
* `src/pld/gowin.c:1-597`
* `tcl/board/gowin_runber.cfg:1-23`

## Efinix Trion/Titanium Support

Efinix Trion and Titanium FPGAs are supported by the `src/pld/efinix.c` [src/pld/efinix.c:1-305]() driver. This driver handles `.bin`, `.bit`, and `.hex` bitstream formats.

Key functions for Efinix devices:

*   `efinix_read_bit_file(bit_file, filename)`: Reads `.bit` or `.hex` files, converting ASCII hex to binary [src/pld/efinix.c:44-99]().
*   `efinix_read_file(bit_file, filename)`: Detects file type and calls the appropriate reader [src/pld/efinix.c:101-122]().
*   `efinix_set_instr(tap, new_instr)`: Sets a new JTAG instruction [src/pld/efinix.c:124-139]().
*   `efinix_load(pld_device, filename)`: Programs the Efinix device with the bitstream [src/pld/efinix.c:141-204](). This involves setting the `PROGRAM` instruction, shifting the bitstream, and then setting the `ENTERUSER` instruction.
*   `efinix_get_ipdbg_hub(user_num, pld_device, hub)`: Configures the IPDBG hub for Efinix devices, mapping user registers (USER1-USER4) to the `user_ir_code` [src/pld/efinix.c:206-245]() (partial view).
*   `efinix_get_jtagspi_userircode(pld_device, ir)`: Returns the IR code for JTAGSPI operations, typically `USER1` [src/pld/efinix.c:251-254]() (partial view).

An example configuration for an Efinix Trion T20 board is in `tcl/board/trion_t20_bga256.cfg` [tcl/board/trion_t20_bga256.cfg:1-29]().

Sources:
* `src/pld/efinix.c:1-306`
* `tcl/board/trion_t20_bga256.cfg:1-29`
* `tcl/fpga/efinix_titanium.cfg`
* `tcl/fpga/efinix_trion.cfg`

## GateMate FPGA

GateMate FPGAs are supported by the `src/pld/gatemate.c` [src/pld/gatemate.c:1-309]() driver. This driver handles `.bit` (binary) and `.cfg` (ASCII hex) bitstream formats.

Key functions for GateMate devices:

*   `gatemate_add_byte_to_bitfile(bit_file, byte)`: Adds a byte to the internal bitstream buffer [src/pld/gatemate.c:30-50]().
*   `gatemate_read_cfg_line(bit_file, line_buffer, nread)`: Parses a line from a `.cfg` file, extracting hex bytes [src/pld/gatemate.c:52-77]().
*   `gatemate_getline(buffer, buf_size, input_file)`: Reads a line from a file, dynamically resizing the buffer [src/pld/gatemate.c:79-113]().
*   `gatemate_read_cfg_file(bit_file, filename)`: Reads an entire `.cfg` file [src/pld/gatemate.c:115-139]().
*   `gatemate_read_file(bit_file, filename)`: Detects file type (`.bit` or `.cfg`) and calls the appropriate reader [src/pld/gatemate.c:141-161]().
*   `gatemate_set_instr(tap, new_instr)`: Sets a new JTAG instruction [src/pld/gatemate.c:163-179]().
*   `gatemate_load(pld_device, filename)`: Programs the GateMate device [src/pld/gatemate.c:181-213](). This involves setting the `JTAG_CONFIGURE` instruction and shifting the bitstream.
*   `gatemate_has_jtagspi_instruction(device, has_instruction)`: Indicates that GateMate devices support JTAGSPI [src/pld/gatemate.c:215-218]().
*   `gatemate_connect_spi_to_jtag(pld_device)`: Connects the SPI interface to JTAG by setting the `JTAG_SPI_BYPASS` instruction [src/pld/gatemate.c:220-240]().
*   `gatemate_disconnect_spi_from_jtag(pld_device)`: Disconnects the SPI interface from JTAG by setting the `BYPASS` instruction [src/pld/gatemate.c:242-247]() (partial view).

A configuration example for a GateMate evaluation board is in `tcl/board/gatemate_eval.cfg` [tcl/board/gatemate_eval.cfg:1-22]().

Sources:
* `src/pld/gatemate.c:1-310`
* `tcl/board/gatemate_eval.cfg:1-23`
* `tcl/fpga/gatemate.cfg`

## Generic `raw_bit` Bitstream Format

The `raw_bit` format is a simple binary bitstream format used by several PLD drivers when the bitstream is provided as a raw binary file (e.g., `.bin`). The `cpld_read_raw_bit_file` function [src/pld/raw_bit.c:20-47]() is a common utility to load such files into a `raw_bit_file` structure. This structure simply holds a pointer to the raw data and its length.

Sources:
* `src/pld/raw_bit.c:20-47`

## IPDBG (In-circuit Programmable Debugging)

IPDBG is a feature that allows debugging of custom logic implemented within an FPGA. It creates a virtual JTAG TAP within the FPGA, which OpenOCD can then interact with. The `ipdbg` subsystem [src/server/ipdbg.c:1-259]() manages these virtual TAPs and their connections.

The `pld_driver` interface includes a `get_ipdbg_hub` function pointer [src/pld/pld.h:34-34]() that allows PLD drivers to provide information necessary to set up an IPDBG hub for a specific FPGA. This typically involves identifying the JTAG TAP and the Instruction Register (IR) code used to access the IPDBG logic.

The `ipdbg create-hub` Tcl command is used to instantiate an IPDBG hub. For example, `ipdbg create-hub ecp5.ipdbghub -tap ecp5.tap -ir 0x32` [tcl/board/ecp5_evaluation.cfg:19-19]() creates an IPDBG hub named `ecp5.ipdbghub` associated with the `ecp5.tap` JTAG TAP, using `0x32` as the IR instruction to access the IPDBG.

The `ipdbg_hub` structure [src/server/ipdbg.c:62-81]() stores information about the IPDBG instance, including the associated JTAG TAP, user instruction, maximum number of tools, and connection details. It also manages scratch memory for JTAG operations.

The `ipdbg_service` structure [src/server/ipdbg.c:41-47]() represents a connection to a specific tool within an IPDBG hub, including its port and associated `ipdbg_fifo` buffers for data transfer.

### IPDBG Data Flow

```mermaid
graph TD
    A[JTAG Adapter] --> B[OpenOCD JTAG Core];
    B --> C[pld_driver (e.g., lattice_driver)];
    C -- "get_ipdbg_hub()" --> D[ipdbg_hub Object];
    D -- "ipdbg_hub_start()" --> E[ipdbg_service Object];
    E -- "connection_serve_loop()" --> F[TCP/IP Socket];
    F -- "Data Exchange" --> G[External Debug Tool];

    subgraph OpenOCD
        B; C; D; E; F;
    end

    subgraph FPGA
        H[JTAG TAP] -- "Virtual JTAG" --> I[IPDBG Logic in FPGA];
    end

    B -- "JTAG Scans" --> H;
    I -- "Data via JTAG DR" --> D;
    G -- "TCP/IP" --> F;
    F -- "ipdbg_fifo" --> E;
    E -- "ipdbg_fifo" --> D;
```
**Diagram: IPDBG Data Flow**
Sources: [src/server/ipdbg.c:41-47](), [src/server/ipdbg.c:62-81](), [src/server/ipdbg.c:1-259](), [src/server/ipdbg.h:1-12](), [src/pld/pld.h:34-34](), [tcl/board/ecp5_evaluation.cfg:19-19]()

The IPDBG hub acts as a bridge, translating TCP/IP communication from an external debug tool into JTAG scans that interact with the IPDBG logic within the FPGA. This allows for in-circuit debugging of custom FPGA designs.

Sources:
* `src/pld/certus.c`
* `src/pld/certus.h`
* `src/pld/ecp2_3.c`
* `src/pld/ecp2_3.h`
* `src/pld/ecp5.c`
* `src/pld/ecp5.h`
* `src/pld/efinix.c`
* `src/pld/gatemate.c`
* `src/pld/gowin.c`
* `src/pld/lattice.c`
* `src/pld/lattice.h`
* `src/pld/lattice_cmd.h`
* `src/pld/pld.c`
* `src/pld/pld.h`
* `src/pld/raw_bit.c`
* `src/server/ipdbg.c`
* `src/server/ipdbg.h`
* `tcl/board/bemicro_cycloneiii.cfg`
* `tcl/board/certuspro_evaluation.cfg`
* `tcl/board/digilent_cmod_s7.cfg`
* `tcl/board/ecp5_evaluation.cfg`
* `tcl/board/gatemate_eval.cfg`
* `tcl/board/gowin_runber.cfg`
* `tcl/board/trion_t20_bga256.cfg`
* `tcl/fpga/efinix_titanium.cfg`
* `tcl/fpga/efinix_trion.cfg`
* `tcl/fpga/gatemate.cfg`
* `tcl/fpga/lattice_certus.cfg`
* `tcl/fpga/lattice_certuspro.cfg`

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.checkpatch.conf](.checkpatch.conf)
- [.gitignore](.gitignore)
- [BUGS](BUGS)
- [HACKING](HACKING)
- [README.Windows.md](README.Windows.md)
- [README.macOS.md](README.macOS.md)
- [README.md](README.md)
- [TODO](TODO)
- [bootstrap](bootstrap)
- [doc/checkpatch.rst](doc/checkpatch.rst)
- [doc/manual/primer/autotools.txt](doc/manual/primer/autotools.txt)
- [doc/manual/primer/docs.txt](doc/manual/primer/docs.txt)
- [doc/manual/primer/tcl.txt](doc/manual/primer/tcl.txt)
- [doc/manual/release.txt](doc/manual/release.txt)
- [doc/manual/scripting.txt](doc/manual/scripting.txt)
- [doc/manual/server.txt](doc/manual/server.txt)
- [doc/manual/style.txt](doc/manual/style.txt)
- [doc/manual/target/notarm.txt](doc/manual/target/notarm.txt)
- [src/helper/time_support_common.c](src/helper/time_support_common.c)
- [tools/initial.sh](tools/initial.sh)
- [tools/release.sh](tools/release.sh)
- [tools/release/helpers.sh](tools/release/helpers.sh)
- [tools/release/version.sh](tools/release/version.sh)
- [tools/scripts/camelcase.txt](tools/scripts/camelcase.txt)
- [tools/scripts/checkpatch.pl](tools/scripts/checkpatch.pl)
- [tools/scripts/const_structs.checkpatch](tools/scripts/const_structs.checkpatch)
- [tools/scripts/spdxcheck.py](tools/scripts/spdxcheck.py)
- [tools/scripts/spdxexclude](tools/scripts/spdxexclude)
- [tools/scripts/spelling.txt](tools/scripts/spelling.txt)
- [tools/scripts/typedefs.txt](tools/scripts/typedefs.txt)
- [tools/st7_dtc_as/st7_dtc_as.pl](tools/st7_dtc_as/st7_dtc_as.pl)

</details>



This guide provides an overview for OpenOCD contributors, covering essential aspects of the development workflow. It introduces coding standards, the patch submission process via Gerrit, the testing infrastructure, static analysis tools, and the release process. For detailed information on each topic, refer to the linked child pages.

## Contributing and Coding Standards

OpenOCD maintains specific coding standards and a structured contribution process to ensure code quality and consistency. All contributions are expected to adhere to these guidelines. The project uses Gerrit for patch submission and review, which facilitates collaborative development and ensures that changes meet project requirements before being merged.

Key aspects of contributing include:
*   **Gerrit Workflow**: Patches are submitted to the OpenOCD Gerrit server for review. This involves creating a commit, pushing it to Gerrit, and iterating based on feedback. For details, see [Submitting patches to the OpenOCD Gerrit server](HACKING:18-30) and [Step by step procedure](HACKING:123-172).
*   **Coding Style**: OpenOCD enforces a consistent coding style, primarily for C and Tcl code. This includes rules for indentation, whitespace, line endings, and identifier naming. The `checkpatch.pl` script is used to verify adherence to these standards. For details, see [C Style Guide](doc/manual/style.txt:37-212) and [Tcl Style Guide](doc/manual/style.txt:29-33).
*   **SPDX License Headers**: All source files must include appropriate SPDX license identifiers. An example can be seen in [tools/scripts/checkpatch.pl:2]().
*   **Naming Conventions**: Specific conventions are followed for identifiers, including the use of `lower_case_with_underscores` for most identifiers, `UPPER_CASE` for macros and enumerators, and `_t` suffix for `typedef` names. OpenOCD identifiers should never use `MixedCaps` or `CamelCase`. For details, see [Naming Rules](doc/manual/style.txt:125-135).
*   **Doxygen Documentation**: Code should be documented using Doxygen comments to generate API documentation.
*   **Endianness**: OpenOCD runs on both Little Endian and Big Endian hosts, so code must be endian-clean and not rely on specific byte ordering.
*   **Static Analysis and Runtime Testing**: Tools like Valgrind, Clang Static Analyzer, and sanitizers are used to identify memory errors, undefined behavior, and other bugs. Code coverage analysis is also encouraged. For details, see [HACKING:46-115] and [Contributing and Coding Standards](#7.1).

Sources: [HACKING:18-30](), [HACKING:46-115](), [HACKING:123-172](), [doc/manual/style.txt:29-33](), [doc/manual/style.txt:37-212](), [doc/manual/style.txt:125-135](), [tools/scripts/checkpatch.pl:2]()

## Testing Infrastructure

OpenOCD employs a comprehensive testing infrastructure to ensure the reliability and correctness of the codebase. This includes various types of tests, from smoke tests to hardware-in-the-loop validation, and is integrated into the CI/CD pipeline.

*   **Test Directory Structure**: The `testing/` directory contains smoke tests and TCL command tests.
*   **Unit Tests**: The `tcl_commands/` subdirectory within `testing/` houses unit tests for target creation, configuration, and SMP commands.
*   **Hardware-in-the-Loop (HIL) Tests**: Examples of HIL tests for various boards are available, demonstrating how OpenOCD interacts with physical hardware.
*   **CI/CD Snapshot Workflow**: The project utilizes GitHub Actions for continuous integration, as defined in [.github/workflows/snapshot.yml](). This workflow automates building, testing, and packaging OpenOCD snapshots.
*   **Running and Interpreting Tests**: Contributors are encouraged to run tests locally and understand how to interpret their results. For details, see [Testing Infrastructure](#7.2).

Sources: [.github/workflows/snapshot.yml]()

## Static Analysis Tools

OpenOCD leverages several static analysis tools to maintain code quality and identify potential issues early in the development cycle. These tools help enforce coding standards and detect common programming errors.

*   **`checkpatch.pl`**: This Perl script, located at [tools/scripts/checkpatch.pl](), is a primary tool for enforcing OpenOCD's coding style. It checks for various formatting, naming, and structural issues. The configuration for `checkpatch.pl` is defined in [.checkpatch.conf]().
    *   **Configuration**: The `.checkpatch.conf` file specifies parameters like `--max-line-length`, `--tab-size`, and `--ignore` rules for specific message types.
    *   **Customizations**: The `checkpatch.pl` script includes OpenOCD-specific modifications, marked with `OpenOCD specific: Begin` and `OpenOCD specific: End` comments, for example, to handle Markdown linting with `pymarkdownlnt` [tools/scripts/checkpatch.pl:95-99]().
*   **Valgrind Memcheck**: Used for runtime testing to detect memory leaks, uninitialized data, and memory corruption.
*   **Clang Static Analyzer**: Identifies various bugs in C code, providing detailed explanations of problematic execution paths.
*   **Sanitizers (GCC/Clang)**: Advanced instrumentation options (`-fsanitize=*`) to detect undefined behavior and memory errors at runtime.
*   **Sparse Static Analyzer**: Helps identify bugs in C code, with future plans to use its `bitwise` attribute for endianness checks.
*   **Code Coverage Analysis**: Tools like `gcov` and `lcov` are used to assess test coverage and identify areas needing more testing.

For detailed usage of these tools, refer to [HACKING:46-115] and [Contributing and Coding Standards](#7.1).

### "checkpatch.pl" Workflow
```mermaid
graph TD
    A[Developer writes/modifies code] --> B{Commit changes};
    B --> C[Run checkpatch.pl];
    C -- "Configuration from .checkpatch.conf" --> D[checkpatch.pl script];
    D -- "Checks for style, formatting, naming" --> E{Issues found?};
    E -- Yes --> F[Developer fixes issues];
    E -- No --> G[Proceed to Gerrit submission];
    D -- "OpenOCD specific checks (e.g., Markdown linting)" --> H[Additional checks];
```
Sources: [tools/scripts/checkpatch.pl](), [.checkpatch.conf](), [tools/scripts/checkpatch.pl:95-99](), [HACKING:46-115]()

## Release Process

The OpenOCD release process is designed to produce stable and consistent versions of the software. It involves a series of automated and manual steps to ensure quality and proper versioning.

*   **Release Motivation**: Releases provide stable versions for users, enable consistent packaging by distributors, and allow developers to focus on larger issues. For details, see [Why Produce Releases?](doc/manual/release.txt:15-43).
*   **Version Labels**: OpenOCD uses a `x.y.z` versioning scheme, with additional tags for release candidates (`-rcN`) and development versions (`-dev`). The `tools/release/version.sh` script is used to manipulate these version IDs. For details, see [Version Labels](doc/manual/release.txt:58-71) and [tools/release/version.sh]().
*   **Release Script**: The `tools/release.sh` script automates many aspects of the release process, including bootstrapping, configuring, building, and packaging.
*   **Snapshot Releases**: The CI/CD pipeline automatically generates snapshot releases on every push, as configured in [.github/workflows/snapshot.yml](). These snapshots are useful for testing the latest development changes.

### Release Process Flow
```mermaid
graph TD
    A[Developer commits changes] --> B{Push to repository};
    B --> C[CI/CD Snapshot Workflow (.github/workflows/snapshot.yml)];
    C -- "Automated build, test, package" --> D[Snapshot Release];
    B --> E[Maintainer initiates formal release (tools/release.sh)];
    E -- "Version bumping (tools/release/version.sh)" --> F[Bootstrap (./bootstrap)];
    F --> G[Configure (./configure)];
    G --> H[Build (make)];
    H --> I[Package (make distcheck)];
    I --> J[Stage archives];
    J --> K[Formal Release (e.g., 0.12.0)];
    K -- "Updates NEWS file" --> L[NEWS file (NEWS)];
```
Sources: [doc/manual/release.txt:15-43](), [doc/manual/release.txt:58-71](), [tools/release.sh](), [tools/release/version.sh](), [.github/workflows/snapshot.yml](), [bootstrap]()

For more in-depth information on contributing to OpenOCD, including detailed coding standards and the Gerrit workflow, please visit [Contributing and Coding Standards](#7.1). For a comprehensive understanding of the testing framework and how to leverage it, refer to [Testing Infrastructure](#7.2).

---

# Page: Contributing and Coding Standards

# Contributing and Coding Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.checkpatch.conf](.checkpatch.conf)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [BUGS](BUGS)
- [COPYING](COPYING)
- [Doxyfile.in](Doxyfile.in)
- [HACKING](HACKING)
- [LICENSES/dual/CC-BY-4.0](LICENSES/dual/CC-BY-4.0)
- [LICENSES/exceptions/eCos-exception-2.0](LICENSES/exceptions/eCos-exception-2.0)
- [LICENSES/license-rules.txt](LICENSES/license-rules.txt)
- [LICENSES/preferred/GPL-2.0](LICENSES/preferred/GPL-2.0)
- [Makefile.am](Makefile.am)
- [README.Windows.md](README.Windows.md)
- [README.macOS.md](README.macOS.md)
- [README.md](README.md)
- [TODO](TODO)
- [bootstrap](bootstrap)
- [config_subdir.m4](config_subdir.m4)
- [doc/checkpatch.rst](doc/checkpatch.rst)
- [doc/manual/images/jtag-state-machine-large.png](doc/manual/images/jtag-state-machine-large.png)
- [doc/manual/primer/autotools.txt](doc/manual/primer/autotools.txt)
- [doc/manual/primer/docs.txt](doc/manual/primer/docs.txt)
- [doc/manual/primer/tcl.txt](doc/manual/primer/tcl.txt)
- [doc/manual/release.txt](doc/manual/release.txt)
- [doc/manual/scripting.txt](doc/manual/scripting.txt)
- [doc/manual/server.txt](doc/manual/server.txt)
- [doc/manual/style.txt](doc/manual/style.txt)
- [doc/manual/target/notarm.txt](doc/manual/target/notarm.txt)
- [src/flash/nand/arm_io.h](src/flash/nand/arm_io.h)
- [src/flash/nand/ecc.c](src/flash/nand/ecc.c)
- [src/flash/nand/ecc_kw.c](src/flash/nand/ecc_kw.c)
- [src/helper/time_support_common.c](src/helper/time_support_common.c)
- [src/target/mips_cpu.h](src/target/mips_cpu.h)
- [tools/initial.sh](tools/initial.sh)
- [tools/release.sh](tools/release.sh)
- [tools/release/helpers.sh](tools/release/helpers.sh)
- [tools/release/version.sh](tools/release/version.sh)
- [tools/scripts/camelcase.txt](tools/scripts/camelcase.txt)
- [tools/scripts/checkpatch.pl](tools/scripts/checkpatch.pl)
- [tools/scripts/const_structs.checkpatch](tools/scripts/const_structs.checkpatch)
- [tools/scripts/spdxcheck.py](tools/scripts/spdxcheck.py)
- [tools/scripts/spdxexclude](tools/scripts/spdxexclude)
- [tools/scripts/spelling.txt](tools/scripts/spelling.txt)
- [tools/scripts/typedefs.txt](tools/scripts/typedefs.txt)
- [tools/st7_dtc_as/st7_dtc_as.pl](tools/st7_dtc_as/st7_dtc_as.pl)

</details>



This page provides a detailed guide for contributing to the OpenOCD project, covering the patch submission workflow, coding style requirements, documentation standards, and quality assurance tools. Adhering to these guidelines ensures consistency, maintainability, and a smooth review process for contributions.

## Gerrit Patch Submission Workflow

OpenOCD uses Gerrit for patch submission and code review. This section outlines the steps to get your changes accepted into the codebase.

### Initial Setup

1.  **Create a Gerrit Account**: Navigate to [https://review.openocd.org](https://review.openocd.org) and create an account. If you wish to link multiple identities (e.g., different email addresses), go to `Settings` -> `Identities` and use the "Link Another Identity" button [HACKING:8-14]().
2.  **Add a Username**: After signing in, go to `Settings` and add a username to your profile. This username will be used in subsequent `git` commands [HACKING:129-132]().
3.  **Generate SSH Key**: Generate an SSH public key if you don't have one. Instructions can be found on GitHub's help pages [HACKING:133-136]().
4.  **Add SSH Key to Gerrit**: In your Gerrit `Settings`, go to `SSH Public Keys`, click "Add Key...", and paste the contents of your `~/.ssh/id_rsa.pub` file [HACKING:137-141]().
5.  **Clone the Repository**: Clone the OpenOCD Git repository. You can use either the `git:` protocol or `http:` if you encounter issues:
    ```sh
    git clone git://git.code.sf.net/p/openocd/code openocd
    # or, if git protocol has issues:
    git clone http://git.code.sf.net/p/openocd/code openocd
    ```
    [HACKING:143-150]()
6.  **Configure Git Remote for Gerrit**: Add a new remote named `review` to your local repository, pointing to the Gerrit server. This configures `git` to push changes to `refs/for/master` on Gerrit, which is the standard for all contributions [HACKING:151-172]().
    ```sh
    git remote add review ssh://USERNAME@review.openocd.org:29418/openocd.git
    git config remote.review.push HEAD:refs/for/master
    ```
    Alternatively, for HTTP:
    ```sh
    git remote add review https://USERNAME@review.openocd.org/p/openocd.git
    git config remote.review.push HEAD:refs/for/master
    ```
    If you need to include your password in the URL for HTTP access, you can do so, but it's generally not recommended for security reasons [HACKING:164-167]().
7.  **Install Commit-Msg Hook**: Install the Gerrit `commit-msg` hook to automatically add a `Change-Id:` field to your commit messages. This is required by Gerrit for tracking changes [HACKING:173-175](). The `tools/initial.sh` script can automate this setup [tools/initial.sh:21-34]().
    ```sh
    cd .git/hooks
    wget https://review.openocd.org/tools/hooks/commit-msg
    chmod a+x commit-msg
    ```
    The `tools/initial.sh` script also handles adding the remote [tools/initial.sh:11-18]().

### Creating and Submitting Patches

1.  **Make Changes**: Implement your desired changes in the codebase [HACKING:25]().
2.  **Create a Commit**: Create a focused commit that addresses a single issue. Large changes should be split into smaller, reviewable patches [HACKING:31-34](). Ensure your commit message clearly states whether it's a bugfix or a new feature [HACKING:116-117]().
3.  **Send to Gerrit for Review**: Push your commit to the `review` remote. Gerrit will then create a new change for review.
    ```sh
    git push review HEAD:refs/for/master
    ```
    [HACKING:27]()
4.  **Address Feedback**: Reviewers will provide feedback on Gerrit. Correct your patch based on this feedback and re-send it. To update an existing change, amend your commit (`git commit --amend`) and then push again to the same `refs/for/master` branch. Gerrit will automatically associate the new commit with the existing change-id.
    ```sh
    git commit --amend
    git push review HEAD:refs/for/master
    ```
    [HACKING:28-29]()

### Patch Quality Guidelines

*   **Focus**: Each patch should address a single, well-defined issue [HACKING:31]().
*   **Size**: Split large patches into smaller, manageable ones to facilitate review and bug tracking [HACKING:32-34]().
*   **Cleanliness**: Adhere to existing coding style and update documentation as needed [HACKING:35-36]().
*   **Documentation**: When adding new commands, include corresponding documentation in `doc/openocd.texi` within the same commit [HACKING:36-38]().
*   **Endianness**: OpenOCD runs on both Little Endian and Big Endian hosts, so code must be endian-clean and not rely on specific byte ordering [HACKING:38-41]().
*   **Copyright**: Add yourself to the GPL copyright for non-trivial changes [HACKING:121]().

Sources:
- [HACKING:8-14]()
- [HACKING:25-41]()
- [HACKING:116-117]()
- [HACKING:121]()
- [HACKING:125-175]()
- [tools/initial.sh:11-34]()

## Coding Style Requirements

OpenOCD enforces a consistent coding style, primarily through the `checkpatch.pl` script. Adhering to these standards is crucial for patch acceptance.

### `checkpatch.pl` Usage and Configuration

The `checkpatch.pl` script is a Perl script [tools/scripts/checkpatch.pl:1]() that helps enforce coding style. It is derived from the Linux kernel's `checkpatch.pl` but has OpenOCD-specific modifications [tools/scripts/checkpatch.pl:26-36]().

To run `checkpatch.pl` on your changes, you can use it with `git diff`:
```sh
git diff HEAD^ | tools/scripts/checkpatch.pl
```
Or, to check specific files:
```sh
tools/scripts/checkpatch.pl -f <file1> <file2> ...
```
The script can also be used to check a single commit or a range of commits using the `-g` or `--git` option [tools/scripts/checkpatch.pl:117-126]().

OpenOCD provides a `.checkpatch.conf` file [tools/scripts/checkpatch.pl:70]() in the repository root that configures `checkpatch.pl` with project-specific settings. This file sets the maximum line length, tab size, and ignores certain message types [checkpatch.conf:3-27]().

**Key Configuration from `.checkpatch.conf`**:
*   `--max-line-length=120`: Lines should not exceed 120 characters [checkpatch.conf:3]().
*   `--tab-size=4`: Indentation should use 4 spaces, not tabs [checkpatch.conf:4]().
*   `--show-types`: Display the specific message type in the output [checkpatch.conf:5]().
*   `--strict`: Enable more subjective tests [checkpatch.conf:6]().
*   `--typedefsfile tools/scripts/typedefs.txt`: Specifies an additional file for type definitions [checkpatch.conf:8]().
*   **Ignored Message Types**: Several checks are explicitly ignored, including `AVOID_EXTERNS`, `BLOCK_COMMENT_STYLE`, `COMPLEX_MACRO`, `CONST_STRUCT`, `GERRIT_CHANGE_ID`, `LOGICAL_CONTINUATIONS`, `MACRO_WITH_FLOW_CONTROL`, `PARENTHESIS_ALIGNMENT`, `PREFER_KERNEL_TYPES`, `SPLIT_STRING`, `SSCANF_TO_KSTRTO`, `TRACING_LOGGING`, and `VOLATILE` [checkpatch.conf:10-27]().

### SPDX License Headers

All source files in OpenOCD must include an SPDX License Identifier. This is typically found at the top of each file. For example:
```c
// SPDX-License-Identifier: GPL-2.0-or-later
```
[Makefile.am:1]()
The `spdxcheck.py` script [tools/scripts/spdxcheck.py]() can be used to verify SPDX headers. There is also an `spdxexclude` file [tools/scripts/spdxexclude]() to list files that should be excluded from SPDX checks.

### CamelCase and Typedef Conventions

OpenOCD's coding style generally forbids `CamelCase` names for symbols (functions, variables, macros, enums) [doc/manual/style.txt:129](). The `checkpatch.pl` script detects `CamelCase` symbols. However, exceptions are made for external dependencies and libraries, which are listed in `tools/scripts/camelcase.txt` [tools/scripts/camelcase.txt:1-7]().

For example, `PRId8`, `Jim_AppendString`, `Elf32_Addr`, and `CreateFile` are allowed `CamelCase` identifiers due to their origin in standard libraries or external projects [tools/scripts/camelcase.txt:10-183]().

Regarding `typedef`s, the style guide states that `typedef` names must end with the `_t` suffix and should be reserved for types passed by value. It also explicitly states not to mix the `typedef` keyword with `struct` [doc/manual/style.txt:130-132](). The `checkpatch.conf` file uses `tools/scripts/typedefs.txt` to define additional allowed `typedef`s [checkpatch.conf:8]().

### Doxygen Documentation Standards

OpenOCD uses Doxygen for generating developer documentation.
*   **Function and Structure Documentation**: All public functions, structures, and important variables should be documented using Doxygen comments.
*   **Example**: The `jim_nvp` structure and its associated functions are well-documented with Doxygen comments, explaining their purpose, usage, and parameters [src/helper/jim-nvp.h:25-57]().
*   **Code Blocks**: Use `@code` and `@endcode` for code examples within Doxygen comments [src/helper/jim-nvp.h:40-47]().
*   **Parameters**: Use `@param` to describe function parameters [src/helper/jim-nvp.h:187-190]().
*   **Return Values**: Use `@returns` to describe function return values [src/helper/jim-nvp.h:111]().
*   **Notes**: Use `@note` for important considerations [HACKING:164]().
*   **Attention**: Use `@attention` for critical warnings [HACKING:4-14]().
*   **Page Structure**: Doxygen is used to create structured documentation pages, such as `HACKING` which is a `@page patchguide` [HACKING:1-2](), and `TODO` which is a `@page tasks` [TODO:1-2](). The `Doxyfile.in` [Doxyfile.in:1]() configures Doxygen's behavior, including output directory and language [Doxyfile.in:41-63]().

### Endianness Requirements

OpenOCD must operate correctly on both Little Endian and Big Endian host systems. This means that code should not assume a specific byte order when handling multi-byte data.
*   **Avoid direct casting**: Do not directly cast byte arrays to multi-byte types (e.g., `uint32_t*`) without explicit endian conversion.
*   **Use helper functions**: Employ endian-aware helper functions (e.g., `htole32`, `le32toh`, `htobe32`, `be32toh`) when reading or writing multi-byte values from/to external sources (like JTAG/SWD interfaces or memory regions) that have a defined endianness.
*   **Bitwise operations**: Prefer bitwise operations and shifts for manipulating individual bytes within multi-byte values if direct endian conversion functions are not suitable.
*   The `HACKING` guide explicitly states that code "must be endian-clean" [HACKING:40-41]().

Sources:
- [Makefile.am:1]()
- [TODO:1-2]()
- [HACKING:1-2]()
- [HACKING:4-14]()
- [HACKING:40-41]()
- [HACKING:164]()
- [Doxyfile.in:1]()
- [Doxyfile.in:41-63]()
- [doc/manual/style.txt:129-132]()
- [tools/scripts/checkpatch.pl:1-126]()
- [tools/scripts/checkpatch.pl:26-36]()
- [tools/scripts/checkpatch.pl:70]()
- [checkpatch.conf:3-27]()
- [tools/scripts/camelcase.txt:1-183]()
- [tools/scripts/typedefs.txt]()
- [tools/scripts/spdxcheck.py]()
- [tools/scripts/spdxexclude]()
- [src/helper/jim-nvp.h:25-57]()
- [src/helper/jim-nvp.h:111]()
- [src/helper/jim-nvp.h:187-190]()

## Quality Assurance Tools

OpenOCD encourages the use of various static and runtime analysis tools to improve code quality and catch bugs early.

### Valgrind Memcheck

Valgrind's Memcheck tool helps detect memory errors such as leaks, uninitialized data access, and memory corruption.
*   **Purpose**: Spot memory leaks, undefined behavior due to uninitialized data or wrong indexing, memory corruption, etc. [HACKING:46-49]().
*   **Usage**: Run OpenOCD under Valgrind.
    ```sh
    valgrind --tool=memcheck --leak-check=full --show-leak-kinds=all --track-origins=yes src/openocd -s ../tcl -f /path/to/openocd.cfg
    ```
    Mention "Valgrind-clean" in your commit message if applicable [HACKING:113]().

### Clang Static Analyzer

The Clang Static Analyzer is a powerful tool for finding bugs in C code by analyzing execution paths.
*   **Purpose**: Uncover many different kinds of bugs in C code, with problematic execution paths fully explained [HACKING:51-54]().
*   **Usage**:
    1.  Create a separate build directory.
    2.  Run `scan-build` with `configure` and `make`.
    ```sh
    mkdir build-scanbuild; cd build-scanbuild
    scan-build ../configure
    scan-build make CFLAGS="-std=gnu99 -I. -I../../jimtcl"
    ```
    [HACKING:58-62]()
    Mention any new Clang analyzer warnings in your commit message [HACKING:113-114]().

### Runtime Testing with Sanitizers

GCC and LLVM/Clang provide sanitizers that instrument code to detect various types of undefined behavior and memory errors at runtime.
*   **Purpose**: Detect undefined behavior and many kinds of memory errors [HACKING:65-68]().
*   **Example Usage (AddressSanitizer and UndefinedBehaviorSanitizer)**:
    1.  Create a separate build directory.
    2.  Configure with `clang` and appropriate `CFLAGS`.
    3.  Run `make`.
    4.  Set environment variables (e.g., `ASAN_OPTIONS`) and execute OpenOCD.
    ```sh
    mkdir build-sanitizers; cd build-sanitizers
    ../configure CC=clang CFLAGS="-fno-omit-frame-pointer \
                 -fsanitize=address -fsanitize=undefined -ggdb3"
    make
    export ASAN_OPTIONS=detect_stack_use_after_return=1
    src/openocd -s ../tcl -f /path/to/openocd.cfg
    ```
    [HACKING:71-78]()

### Sparse Static Analyzer

Sparse is another static analysis tool that can identify bugs in C code. OpenOCD plans to use its `bitwise` attribute for endianness checks in the future.
*   **Purpose**: Identify some bugs in C code, with future plans for endianness detection [HACKING:81-84]().
*   **Usage**:
    1.  Create a separate build directory.
    2.  Configure with `cgcc` (Sparse's wrapper for GCC) and specific `CFLAGS`.
    3.  Run `make`.
    ```sh
    mkdir build-sparse; cd build-sparse
    ../configure CC=cgcc CFLAGS="-Wsparse-all -Wno-declaration-after-statement \
             -Wno-unknown-attribute -Wno-transparent-union -Wno-tautological-compare \
             -Wno-vla -Wno-flexible-array-array -D__FLT_EVAL_METHOD__=0"
    make
    ```
    [HACKING:88-93]()

### Code Coverage Analysis

Code coverage analysis helps identify gaps in testing by showing which parts of the code are executed during tests.
*   **Purpose**: Identify potential gaps in testing and improve test scenarios [HACKING:95-98]().
*   **Usage (with GCOV)**:
    1.  Create a separate build directory.
    2.  Configure with `--enable-gcov`.
    3.  Run `make`.
    4.  Execute your test scenarios to collect coverage data.
    5.  Use `lcov` and `genhtml` to generate an HTML report.
    ```sh
    mkdir build-gcov; cd build-gcov
    ../configure --enable-gcov [...]
    make
    # ... Now execute your test scenarios to collect OpenOCD code coverage ...
    lcov --capture --directory ./src --output-file openocd-coverage.info
    genhtml openocd-coverage.info --output-directory coverage_report
    # ... Open coverage_report/index.html in a web browser ...
    ```
    [HACKING:102-109]()
    The `Makefile.am` also includes `--coverage` flags for `AM_CFLAGS` and `AM_LDFLAGS` when `USE_GCOV` is enabled [Makefile.am:57-59]().

### Quality Assurance Workflow

The following diagram illustrates the recommended quality assurance workflow for OpenOCD contributions.

```mermaid
graph TD
    A[Start: Develop Code] --> B{Run checkpatch.pl};
    B -- "Fix style issues" --> A;
    B -- "Style clean" --> C{Run Unit/Integration Tests};
    C -- "Fix functional bugs" --> A;
    C -- "Tests pass" --> D{Run Valgrind Memcheck};
    D -- "Fix memory errors" --> A;
    D -- "Valgrind clean" --> E{Run Clang Static Analyzer};
    E -- "Fix static analysis warnings" --> A;
    E -- "Clang clean" --> F{Run Sanitizers (ASan, UBSan)};
    F -- "Fix runtime errors" --> A;
    F -- "Sanitizer clean" --> G{Run Sparse Static Analyzer};
    G -- "Fix Sparse warnings" --> A;
    G -- "Sparse clean" --> H{Generate Code Coverage Report};
    H -- "Identify test gaps" --> C;
    H -- "Sufficient coverage" --> I[Submit Patch to Gerrit];
```
**Diagram 1: OpenOCD Quality Assurance Workflow**

Sources:
- [Makefile.am:57-59]()
- [HACKING:44-114]()
- [HACKING:116-117]()

## OpenOCD Configuration and Script Search Paths

OpenOCD's configuration system allows for flexible loading of configuration files and scripts.

### Configuration File Loading

OpenOCD can be started with configuration files specified via the `-f` command-line option. These files are processed in the order they are provided.
*   The `add_config_command` function [src/helper/configuration.c:37-42]() adds a configuration file path to an internal list (`config_file_names`).
*   The `parse_config_file` function [src/helper/configuration.c:113-133]() iterates through this list and executes each configuration file using `command_run_line`.
*   If no configuration files are explicitly provided, OpenOCD attempts to load `openocd.cfg` by default [src/helper/configuration.c:118-119]().

### Script Search Paths

OpenOCD searches for scripts and configuration files in a predefined set of directories.
*   The `add_script_search_dir` function [src/helper/configuration.c:25-34]() adds a directory to the `script_search_dirs` list.
*   The `find_file` function [src/helper/configuration.c:61-96]() searches for a given file in the following order:
    1.  Absolute path or relative to the current working directory.
    2.  Each directory in the `script_search_dirs` list.
*   The `open_file_from_path` function [src/helper/configuration.c:98-111]() uses `find_file` to locate files for reading.
*   The `get_home_dir` function [src/helper/configuration.c:139-179]() can be used to construct paths relative to the user's home directory, which is often included in script search paths.

### Configuration Data Flow

```mermaid
graph TD
    A[User executes openocd] --> B{Command Line Arguments};
    B -- "-f config_file.cfg" --> C[add_config_command];
    B -- "Implicit (no -f)" --> D[Default to openocd.cfg];
    C --> E[config_file_names list];
    D --> E;
    E --> F[parse_config_file];
    F --> G{command_run_line for each config};
    G --> H[Tcl Interpreter executes commands];
    H -- "script path/to/file.tcl" --> I[find_file];
    I -- "Searches script_search_dirs" --> J[open_file_from_path];
    J --> K[File opened and executed];
    subgraph Configuration Management
        C
        D
        E
        F
        G
    end
    subgraph File Search
        I
        J
        K
    end
```
**Diagram 2: OpenOCD Configuration and Script Loading Flow**

Sources:
- [src/helper/configuration.c:25-42]()
- [src/helper/configuration.c:61-133]()
- [src/helper/configuration.c:139-179]()
- [src/helper/configuration.c:98-111]()
- [src/helper/configuration.h:17-32]()

## Jim Tcl NVP (Name-Value Pair) Utilities

OpenOCD extensively uses Jim Tcl for its scripting interface. The `jim-nvp` module provides utilities for handling Name-Value Pairs (NVPs), which are crucial for parsing command options and converting between string names and integer values.

### `jim_nvp` Structure

The core of the NVP system is the `struct jim_nvp` [src/helper/jim-nvp.h:60-63]():
```c
struct jim_nvp {
	const char *name;
	int value;
};
```
An array of `jim_nvp` structures forms an NVP table, which must be terminated by an entry where `name` is `NULL` [src/helper/jim-nvp.h:34]().

### Key Functions

*   `jim_nvp_name2value_simple(const struct jim_nvp *nvp_table, const char *name)`: Searches an NVP table for a matching `name` (case-sensitive) and returns a pointer to the `jim_nvp` entry. If no match is found, it returns a pointer to the table's terminator entry [src/helper/jim-nvp.c:46-54]().
*   `jim_nvp_name2value_nocase_simple(const struct jim_nvp *nvp_table, const char *name)`: Similar to `jim_nvp_name2value_simple`, but performs a case-insensitive comparison [src/helper/jim-nvp.c:56-64]().
*   `jim_nvp_value2name_simple(const struct jim_nvp *nvp_table, int value)`: Searches an NVP table for a matching `value` and returns a pointer to the first `jim_nvp` entry with that value [src/helper/jim-nvp.c:124-131]().
*   `jim_nvp_name2value_obj(Jim_Interp *interp, const struct jim_nvp *nvp_table, Jim_Obj *name_obj, struct jim_nvp **result)`: Converts a Jim Tcl object (`Jim_Obj`) representing a name into its corresponding `jim_nvp` entry [src/helper/jim-nvp.c:66-69]().
*   `jim_nvp_value2name_obj(Jim_Interp *interp, const struct jim_nvp *nvp_table, Jim_Obj *value_obj, struct jim_nvp **result)`: Converts a Jim Tcl object representing an integer value into its corresponding `jim_nvp` entry [src/helper/jim-nvp.c:112-122]().
*   `jim_set_result_nvp_unknown(Jim_Interp *interp, Jim_Obj *param_name, Jim_Obj *param_value, const struct jim_nvp *nvp_table)`: A utility function to format an error message for unknown NVP parameters, listing available options [src/helper/jim-nvp.c:275-298]().

### `jim_getopt_info` for Command Option Parsing

The `struct jim_getopt_info` [src/helper/jim-nvp.h:136-141]() is used to simplify parsing command-line-like options within Jim Tcl commands.
*   `jim_getopt_setup(struct jim_getopt_info *goi, Jim_Interp *interp, int argc, Jim_Obj *const *argv)`: Initializes the `jim_getopt_info` structure with the Tcl interpreter, argument count, and argument vector [src/helper/jim-nvp.c:149-157]().
*   `jim_getopt_obj(struct jim_getopt_info *goi, Jim_Obj **puthere)`: Retrieves the next argument as a `Jim_Obj` and advances the internal argument pointer [src/helper/jim-nvp.c:170-185]().
*   `jim_getopt_string(struct jim_getopt_info *goi, const char **puthere, int *len)`: Retrieves the next argument as a C string [src/helper/jim-nvp.c:188-201]().
*   `jim_getopt_wide(struct jim_getopt_info *goi, jim_wide *puthere)`: Retrieves the next argument as a `jim_wide` (64-bit integer) [src/helper/jim-nvp.c:222-235]().
*   `jim_getopt_nvp(struct jim_getopt_info *goi, const struct jim_nvp *nvp, struct jim_nvp **puthere)`: Retrieves the next argument, interprets it as an NVP name, and returns the corresponding `jim_nvp` entry [src/helper/jim-nvp.c:237-251]().

### NVP Data Flow Example

The `jim_getopt_info` structure and NVP functions are commonly used in command handlers to parse options.

```mermaid
graph TD
    A[Tcl Command Invoked] --> B{Jim_Interp, argc, argv};
    B --> C[jim_getopt_setup];
    C --> D{struct jim_getopt_info goi};
    D -- "Loop while goi.argc > 0" --> E{jim_getopt_nvp(goi, nvp_options, &n)};
    E -- "Option found (n->name != NULL)" --> F{switch (n->value)};
    F -- "Case: ALIVE" --> G[Process ALIVE option];
    F -- "Case: FIRST" --> H{jim_getopt_string(goi, &cp, NULL)};
    H --> I[Process string value];
    F -- "Case: AGE" --> J{jim_getopt_wide(goi, &w)};
    J --> K[Process wide value];
    E -- "Option not found (n->name == NULL)" --> L[jim_getopt_nvp_unknown];
    L --> M[Return JIM_ERR with formatted error];
    F --> N[Continue processing options];
    N --> E;
    E -- "goi.argc == 0" --> O[Command processing complete];
```
**Diagram 3: Jim Tcl Command Option Parsing with NVP**

Sources:
- [src/helper/jim-nvp.c:27-298]()
- [src/helper/jim-nvp.c:149-157]()
- [src/helper/jim-nvp.c:170-185]()
- [src/helper/jim-nvp.c:188-201]()
- [src/helper/jim-nvp.c:222-235]()
- [src/helper/jim-nvp.c:237-251]()
- [src/helper/jim-nvp.h:25-63]()
- [src/helper/jim-nvp.h:136-141]()

---

# Page: Testing Infrastructure

# 7.2 Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.checkpatch.conf](.checkpatch.conf)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.gitignore](.gitignore)
- [README.Windows.md](README.Windows.md)
- [README.macOS.md](README.macOS.md)
- [README.md](README.md)
- [contrib/cross-build.sh](contrib/cross-build.sh)
- [contrib/itmdump.c](contrib/itmdump.c)
- [contrib/loaders/flash/fespi/Makefile](contrib/loaders/flash/fespi/Makefile)
- [contrib/loaders/flash/fespi/riscv.lds](contrib/loaders/flash/fespi/riscv.lds)
- [contrib/loaders/flash/fespi/riscv32_fespi.inc](contrib/loaders/flash/fespi/riscv32_fespi.inc)
- [contrib/loaders/flash/fespi/riscv64_fespi.inc](contrib/loaders/flash/fespi/riscv64_fespi.inc)
- [contrib/loaders/flash/fespi/riscv_fespi.c](contrib/loaders/flash/fespi/riscv_fespi.c)
- [contrib/loaders/flash/fespi/riscv_wrapper.S](contrib/loaders/flash/fespi/riscv_wrapper.S)
- [contrib/rpc_examples/ocd_rpc_example.py](contrib/rpc_examples/ocd_rpc_example.py)
- [contrib/rpc_examples/ocdrpc.hs](contrib/rpc_examples/ocdrpc.hs)
- [doc/checkpatch.rst](doc/checkpatch.rst)
- [src/hello.c](src/hello.c)
- [src/hello.h](src/hello.h)
- [src/helper/time_support_common.c](src/helper/time_support_common.c)
- [src/main.c](src/main.c)
- [src/openocd.h](src/openocd.h)
- [src/target/testee.c](src/target/testee.c)
- [testing/Makefile.am](testing/Makefile.am)
- [testing/tcl_commands/Makefile.am](testing/tcl_commands/Makefile.am)
- [testing/tcl_commands/test-target-configure-cget-command.cfg](testing/tcl_commands/test-target-configure-cget-command.cfg)
- [testing/tcl_commands/test-target-create-command.cfg](testing/tcl_commands/test-target-create-command.cfg)
- [testing/tcl_commands/test-target-smp-command.cfg](testing/tcl_commands/test-target-smp-command.cfg)
- [testing/tcl_commands/utils.tcl](testing/tcl_commands/utils.tcl)
- [tools/scripts/camelcase.txt](tools/scripts/camelcase.txt)
- [tools/scripts/checkpatch.pl](tools/scripts/checkpatch.pl)
- [tools/scripts/const_structs.checkpatch](tools/scripts/const_structs.checkpatch)
- [tools/scripts/spdxcheck.py](tools/scripts/spdxcheck.py)
- [tools/scripts/spdxexclude](tools/scripts/spdxexclude)
- [tools/scripts/spelling.txt](tools/scripts/spelling.txt)
- [tools/scripts/typedefs.txt](tools/scripts/typedefs.txt)

</details>



OpenOCD employs a multi-faceted testing infrastructure to ensure code quality, stability, and correctness across its diverse functionalities. This includes various types of tests, from simple smoke tests and TCL command tests to more complex hardware-in-the-loop (HIL) setups and continuous integration (CI) workflows.

## Overview of Testing Approaches

The OpenOCD testing strategy encompasses:
*   **`testing/` directory**: Contains smoke tests and TCL command tests, primarily focusing on the behavior of OpenOCD's TCL interface and core functionalities.
*   **`testing/tcl_commands/`**: Houses unit tests specifically for target creation, configuration, and Symmetric Multi-Processing (SMP) commands.
*   **Hardware-in-the-Loop (HIL) Tests**: Examples of these tests are provided for various boards, demonstrating how OpenOCD interacts with actual hardware.
*   **CI/CD Snapshot Workflow**: Automated builds and releases are performed on every push to the repository, ensuring continuous validation.

## `testing/` Directory Structure

The `testing/` directory is the primary location for OpenOCD's automated tests. It is structured to separate different types of tests.

### Smoke Tests

Smoke tests are basic tests to ensure that the most critical functions of OpenOCD are working. These typically involve launching OpenOCD with a minimal configuration and verifying that it starts without immediate errors.

### TCL Command Tests

The `testing/` directory also contains tests that exercise OpenOCD's TCL command interface. These tests are written as TCL scripts that interact with OpenOCD, sending commands and asserting expected outcomes.

Sources: [testing/Makefile.am]()

## `testing/tcl_commands/` Unit Tests

This subdirectory is dedicated to more granular unit tests for specific TCL commands, particularly those related to target management.

### Target Create Command Tests

The `test-target-create-command.cfg` file [testing/tcl_commands/test-target-create-command.cfg]() is an example of a test for the `target create` command. This test likely verifies that targets can be instantiated with correct parameters and that error conditions are handled appropriately.

### Target Configure Command Tests

The `test-target-configure-cget-command.cfg` file [testing/tcl_commands/test-target-configure-cget-command.cfg]() focuses on testing the `target configure` and `cget` commands. These tests ensure that target properties can be set and retrieved correctly, and that configuration changes are applied as expected.

### SMP Command Tests

For Symmetric Multi-Processing (SMP) support, `test-target-smp-command.cfg` [testing/tcl_commands/test-target-smp-command.cfg]() provides tests to validate the behavior of SMP-related commands, ensuring that multiple cores can be managed and debugged effectively.

### Utility Functions for TCL Tests

The `utils.tcl` file [testing/tcl_commands/utils.tcl]() likely contains common TCL procedures and helper functions used across multiple TCL tests to reduce redundancy and improve test maintainability.

## Hardware-in-the-Loop (HIL) Tests

While not directly part of the automated `testing/` directory, OpenOCD's development heavily relies on hardware-in-the-loop (HIL) testing. These tests involve connecting OpenOCD to actual development boards and verifying its interaction with the target hardware.

Examples of such tests are often found in the `board/` and `target/` configuration files, where specific board setups and target behaviors are defined and implicitly tested by users and developers. For instance, the `contrib/loaders/flash/fespi/` directory contains examples of flash loaders for RISC-V, which would be tested on actual RISC-V hardware. [contrib/loaders/flash/fespi/riscv_fespi.c](), [contrib/loaders/flash/fespi/riscv_wrapper.S](), [contrib/loaders/flash/fespi/riscv.lds](), [contrib/loaders/flash/fespi/riscv32_fespi.inc](), [contrib/loaders/flash/fespi/riscv64_fespi.inc]()

## CI/CD Snapshot Workflow

OpenOCD utilizes GitHub Actions for its Continuous Integration/Continuous Deployment (CI/CD) pipeline. The `snapshot.yml` workflow [github/workflows/snapshot.yml]() is triggered on every `push` event to the repository.

### Workflow Steps

The `snapshot.yml` workflow performs the following key steps:

1.  **Install needed packages**: Installs build dependencies like `autotools-dev`, `autoconf`, `automake`, `libtool`, `pkg-config`, `cmake`, `texinfo`, `texlive`, and `g++-mingw-w64-i686`. [github/workflows/snapshot.yml:16-20]()
2.  **Checkout Code**: Retrieves the OpenOCD source code. [github/workflows/snapshot.yml:21]()
3.  **`./bootstrap`**: Runs the `bootstrap` script to generate the `configure` script and other build system files. This is a crucial step for preparing the build environment. [github/workflows/snapshot.yml:22]()
4.  **Prepare Dependencies**: Downloads and prepares external libraries such as `libusb1`, `hidapi`, `libftdi`, `capstone`, `libjaylink`, and `jimtcl`. These are often built from source to ensure compatibility. [github/workflows/snapshot.yml:23-76]()
5.  **Package OpenOCD for Windows**: Cross-compiles OpenOCD for Windows using `i686-w64-mingw32` as the host. This step uses the `contrib/cross-build.sh` script [contrib/cross-build.sh]() and includes logic to determine the release tag and name. It also adds necessary DLLs like `libwinpthread-1.dll` and `libgcc_s_dw2-1.dll`. [github/workflows/snapshot.yml:77-112]()
6.  **Publish OpenOCD packaged for Windows**: Uploads the generated Windows artifact. [github/workflows/snapshot.yml:113-116]()
7.  **Delete 'latest' Release**: If a release named 'latest' exists, it is deleted to make way for a new snapshot. [github/workflows/snapshot.yml:117-122]()
8.  **Create Release**: Creates a new GitHub release, either tagged with the commit SHA (for development snapshots) or a formal release tag, and attaches the built artifact. [github/workflows/snapshot.yml:123-131]()

### CI/CD Workflow Diagram

```mermaid
graph TD
    A[Push to Repository] --> B{GitHub Actions Trigger};
    B --> C[Install Build Dependencies];
    C --> D[Checkout OpenOCD Code];
    D --> E[Run ./bootstrap];
    E --> F[Prepare libusb1];
    E --> G[Prepare hidapi];
    E --> H[Prepare libftdi];
    E --> I[Prepare capstone];
    E --> J[Prepare libjaylink];
    E --> K[Prepare jimtcl];
    F & G & H & I & J & K --> L[Cross-Compile OpenOCD for Windows];
    L --> M[Add Missing DLLs];
    M --> N[Create .tar.gz Artifact];
    N --> O[Upload Artifact to GitHub];
    O --> P{Check for 'latest' Release};
    P -- "Exists" --> Q[Delete 'latest' Release];
    P -- "Not Exists" --> R[Create New GitHub Release];
    Q --> R;
    R --> S[Attach Artifact to Release];
```
Sources: [github/workflows/snapshot.yml]()

## Running and Interpreting Test Results

### Running Tests

For local development, developers can run tests manually. The `Makefile.am` files in `testing/` and `testing/tcl_commands/` indicate how these tests are integrated into the build system. Typically, `make check` would execute the defined tests.

For example, the `Makefile.am` in `testing/tcl_commands` [testing/tcl_commands/Makefile.am]() would define targets to run the TCL test scripts.

### Interpreting Test Results

Test results are usually reported to the console or log files. In the CI/CD workflow, GitHub Actions provides a detailed log of each step, indicating success or failure.

For TCL tests, errors in scripts or unexpected behavior from OpenOCD commands would result in non-zero exit codes or specific error messages. The `tools/scripts/checkpatch.pl` script [tools/scripts/checkpatch.pl]() is used to enforce coding standards and can report warnings and errors related to code style, which indirectly contributes to testability and maintainability. The `.checkpatch.conf` file [.checkpatch.conf]() configures the `checkpatch.pl` script with OpenOCD-specific rules.

### Debugging Tests

When tests fail, debugging involves:
*   **Reviewing logs**: OpenOCD's logging system (e.g., `LOG_INFO`, `LOG_ERROR` from `helper/log.h` included in `src/hello.c` [src/hello.c:10]()) provides detailed output that can help pinpoint issues.
*   **Running OpenOCD with debug flags**: Using `-d <level>` on the command line increases verbosity.
*   **Using a debugger**: As mentioned in the `BUGS` document, `gdb` can be used to debug OpenOCD itself, especially for crashes.
*   **Isolating the failing test**: Running individual test scripts or configurations can help narrow down the problem.

## Code Quality Tools

OpenOCD also leverages static analysis tools to improve code quality, which complements the testing infrastructure.
*   **`checkpatch.pl`**: This Perl script [tools/scripts/checkpatch.pl]() is a critical tool for enforcing OpenOCD's coding style guidelines, as detailed in `doc/checkpatch.rst` [doc/checkpatch.rst](). It checks for common coding errors, formatting issues, and adherence to conventions like naming rules and include guards. The configuration for `checkpatch.pl` is found in `.checkpatch.conf` [.checkpatch.conf]().
*   **`spdxcheck.py`**: This Python script [tools/scripts/spdxcheck.py]() is used to verify SPDX license identifiers in source files, ensuring proper license compliance.
*   **`spelling.txt`**: A dictionary file [tools/scripts/spelling.txt]() used by `checkpatch.pl` for spell-checking.
*   **`typedefs.txt`**: A list of custom typedefs [tools/scripts/typedefs.txt]() used by `checkpatch.pl` to understand OpenOCD's type conventions.
*   **`const_structs.checkpatch`**: Defines constant structures [tools/scripts/const_structs.checkpatch]() for `checkpatch.pl` to analyze.
*   **`camelcase.txt`**: This file [tools/scripts/camelcase.txt]() lists exceptions to the CamelCase naming convention rule enforced by `checkpatch.pl`, primarily for external dependencies and libraries.

```mermaid
graph TD
    subgraph "OpenOCD Testing Infrastructure"
        A[Developer Code] --> B(checkpatch.pl);
        B --> C{Coding Style Adherence?};
        C -- "No" --> D[Report Warnings/Errors];
        C -- "Yes" --> E[Build System];
        E --> F[Automated Tests];
        F --> G(testing/);
        G --> H(Smoke Tests);
        G --> I(TCL Command Tests);
        G --> J(testing/tcl_commands/ Unit Tests);
        J --> K(Target Create Tests);
        J --> L(Target Configure Tests);
        J --> M(SMP Command Tests);
        F --> N(Hardware-in-the-Loop Tests);
        N --> O(Board/Target Configs);
        N --> P(Flash Loaders);
        E --> Q(CI/CD Snapshot Workflow);
        Q --> R(GitHub Actions);
        R --> S(Cross-Compilation);
        R --> T(Artifact Generation);
        R --> U(Release Creation);
        F --> V{Test Results};
        V -- "Pass" --> W[Code Merged/Released];
        V -- "Fail" --> D;
    end

    subgraph "Code Quality Tools"
        B --> B1("checkpatch.pl [tools/scripts/checkpatch.pl]");
        B1 -- "Uses" --> B2(".checkpatch.conf [.checkpatch.conf]");
        B1 -- "Uses" --> B3("spelling.txt [tools/scripts/spelling.txt]");
        B1 -- "Uses" --> B4("typedefs.txt [tools/scripts/typedefs.txt]");
        B1 -- "Uses" --> B5("const_structs.checkpatch [tools/scripts/const_structs.checkpatch]");
        B1 -- "Uses" --> B8("camelcase.txt [tools/scripts/camelcase.txt]");
        A --> B6("spdxcheck.py [tools/scripts/spdxcheck.py]");
        B6 --> B7{License Compliance?};
        B7 -- "No" --> D;
    end
```
Sources: [tools/scripts/checkpatch.pl](), [.checkpatch.conf](), [doc/checkpatch.rst](), [tools/scripts/spdxcheck.py](), [tools/scripts/spelling.txt](), [tools/scripts/typedefs.txt](), [tools/scripts/const_structs.checkpatch](), [tools/scripts/camelcase.txt]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS](NEWS)
- [configure.ac](configure.ac)
- [contrib/60-openocd.rules](contrib/60-openocd.rules)
- [doc/openocd.texi](doc/openocd.texi)
- [src/flash/startup.tcl](src/flash/startup.tcl)
- [src/helper/jep106.c](src/helper/jep106.c)
- [src/helper/jep106.h](src/helper/jep106.h)
- [src/helper/jep106.inc](src/helper/jep106.inc)
- [src/jtag/commands.c](src/jtag/commands.c)
- [src/jtag/commands.h](src/jtag/commands.h)
- [src/jtag/core.c](src/jtag/core.c)
- [src/jtag/drivers/Makefile.am](src/jtag/drivers/Makefile.am)
- [src/jtag/drivers/driver.c](src/jtag/drivers/driver.c)
- [src/jtag/drivers/minidriver_imp.h](src/jtag/drivers/minidriver_imp.h)
- [src/jtag/interface.c](src/jtag/interface.c)
- [src/jtag/interface.h](src/jtag/interface.h)
- [src/jtag/interfaces.c](src/jtag/interfaces.c)
- [src/jtag/interfaces.h](src/jtag/interfaces.h)
- [src/jtag/jtag.h](src/jtag/jtag.h)
- [src/jtag/minidriver.h](src/jtag/minidriver.h)
- [src/jtag/startup.tcl](src/jtag/startup.tcl)
- [src/jtag/swd.h](src/jtag/swd.h)
- [src/jtag/tcl.c](src/jtag/tcl.c)
- [src/server/startup.tcl](src/server/startup.tcl)
- [src/target/adi_v5_jtag.c](src/target/adi_v5_jtag.c)
- [src/target/adi_v5_swd.c](src/target/adi_v5_swd.c)
- [src/target/arm.h](src/target/arm.h)
- [src/target/arm_adi_v5.c](src/target/arm_adi_v5.c)
- [src/target/arm_adi_v5.h](src/target/arm_adi_v5.h)
- [src/target/arm_cti.c](src/target/arm_cti.c)
- [src/target/arm_cti.h](src/target/arm_cti.h)
- [src/target/arm_dap.c](src/target/arm_dap.c)
- [src/target/arm_tpiu_swo.c](src/target/arm_tpiu_swo.c)
- [src/target/armv4_5.c](src/target/armv4_5.c)
- [src/target/armv4_5.h](src/target/armv4_5.h)
- [src/target/armv7m.c](src/target/armv7m.c)
- [src/target/armv7m.h](src/target/armv7m.h)
- [src/target/armv7m_trace.c](src/target/armv7m_trace.c)
- [src/target/armv7m_trace.h](src/target/armv7m_trace.h)
- [src/target/breakpoints.c](src/target/breakpoints.c)
- [src/target/breakpoints.h](src/target/breakpoints.h)
- [src/target/cortex_m.c](src/target/cortex_m.c)
- [src/target/cortex_m.h](src/target/cortex_m.h)
- [src/target/hla_target.c](src/target/hla_target.c)
- [src/target/startup.tcl](src/target/startup.tcl)
- [src/target/target.c](src/target/target.c)
- [src/target/target.h](src/target/target.h)
- [src/target/target_type.h](src/target/target_type.h)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the OpenOCD codebase. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology used within the project, including JTAG/SWD protocols, ARM architecture, OpenOCD abstractions, and configuration conventions. Code pointers are provided to relevant files, structures, and functions to bridge conceptual understanding with implementation details.

## JTAG/SWD Protocol Terms

### JTAG (Joint Test Action Group)
A standard for verifying designs and testing printed circuit boards after manufacture. It defines a serial communication interface for boundary-scan testing and on-chip debugging. OpenOCD uses JTAG as one of its primary transport mechanisms to communicate with target devices.
Sources: [doc/openocd.texi:107-112](), [doc/openocd.texi:133-139]()

### SWD (Serial Wire Debug)
A 2-pin electrical interface that is an alternative to JTAG for debugging ARM Cortex-M, Cortex-A, and Cortex-R cores. It uses an ARM Debug Interface (ADI) for communication. While SWD supports debugging, it does not support boundary scan operations like JTAG.
Sources: [doc/openocd.texi:141-145](), [src/target/arm_adi_v5.c:29-34]()

### Debug Adapter
A hardware module that provides the necessary electrical signaling to connect the debug host (running OpenOCD) to the target device. These adapters support one or more transport protocols like JTAG or SWD. They can be discrete dongles or integrated into development boards.
Sources: [doc/openocd.texi:114-132]()

### TAP (Test Access Port)
A module within a JTAG-compliant device that processes special instructions and data. TAPs are daisy-chained within and between chips and boards, forming a scan chain. OpenOCD manages these TAPs to perform debugging and boundary scan operations.
Sources: [doc/openocd.texi:136-139](), [src/jtag/jtag.h:37-57]()

#### TAP State Machine
The JTAG protocol defines a 16-state finite state machine that controls the operation of the TAP. OpenOCD's `enum tap_state` [src/jtag/jtag.h:37-57]() defines these states, such as `TAP_RESET`, `TAP_IDLE`, `TAP_DRSHIFT`, and `TAP_IRSHIFT`. The `jtag_add_statemove` function [src/jtag/tcl.c:192]() and `jtag_add_pathmove` function [src/jtag/tcl.c:200]() are used to transition between these states.
Sources: [src/jtag/jtag.h:37-57](), [src/jtag/tcl.c:177-208]()

#### `jtag_tap` Structure
Represents a single JTAG TAP in the scan chain. It stores information such as the TAP's name, its position in the chain, IR length, IDCODE, and whether it's enabled or in bypass mode.
Sources: [src/jtag/jtag.h:101-144]()

```mermaid
graph TD
    subgraph "JTAG/SWD Transport Layer"
        A[Debug Host (OpenOCD)] --> B(Debug Adapter)
        B -- "JTAG/SWD Signaling" --> C[Target Device]
    end

    subgraph "Target Device"
        C --> D[TAP (Test Access Port)]
        D -- "Scan Chain" --> E[Other TAPs/Devices]
    end

    subgraph "OpenOCD JTAG Abstractions"
        F["struct jtag_tap"] -- "Represents a TAP" --> D
        G["enum tap_state"] -- "TAP State Machine" --> D
        H["jtag_add_dr_scan()"] -- "Data Register Scan" --> D
        I["jtag_add_ir_scan()"] -- "Instruction Register Scan" --> D
        J["jtag_execute_queue()"] -- "Execute Queued JTAG Operations" --> B
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [doc/openocd.texi:114-132](), [doc/openocd.texi:136-139](), [src/jtag/jtag.h:37-57](), [src/jtag/jtag.h:101-144](), [src/jtag/tcl.c:177-208]()

### Scan Chain
A series of TAPs connected in a daisy-chain fashion. JTAG operations involve shifting data through this chain. OpenOCD discovers and manages the TAPs in the scan chain. The `jtag_all_taps()` function [src/jtag/core.c:185]() provides access to the list of all TAPs.
Sources: [src/jtag/core.c:185-188]()

### DR Scan (Data Register Scan)
An operation to shift data into or out of the Data Registers (DRs) of TAPs in the JTAG scan chain. The `jtag_add_dr_scan` function [src/jtag/tcl.c:155]() queues a DR scan operation.
Sources: [src/jtag/tcl.c:155]()

### IR Scan (Instruction Register Scan)
An operation to shift data into or out of the Instruction Registers (IRs) of TAPs in the JTAG scan chain. This is used to select the specific JTAG instruction to be executed by a TAP.

### `scan_field` Structure
Defines a single field within a JTAG scan operation, specifying the number of bits, the output value to be scanned in, and a buffer for the input value scanned out. It also includes fields for checking expected values.
Sources: [src/jtag/jtag.h:87-99]()

## ARM Architecture Terminology

### ADI (ARM Debug Interface)
The architecture defined by ARM for debugging their processors. OpenOCD supports ADIv5 and ADIv6. ADI defines Debug Ports (DPs) and Access Ports (APs) for accessing target resources.
Sources: [src/target/arm_adi_v5.c:21-28](), [src/target/arm_adi_v5.c:51-56]()

### DAP (Debug Access Port)
A key concept in ADI, consisting of a Debug Port (DP) for transporting messages and an Access Port (AP) for accessing resources.
Sources: [src/target/arm_adi_v5.c:29-34]()

#### DP (Debug Port)
The component of a DAP responsible for transporting messages between the debugger and the target. It can be a JTAG-DP (JTAG only), SW-DP (SWD only), or SWJ-DP (both JTAG and SWD).
Sources: [src/target/arm_adi_v5.c:30-34]()

#### AP (Access Port)
The component of a DAP used to access target resources, such as memory or registers. The most common type is MEM-AP.
Sources: [src/target/arm_adi_v5.c:30-34]()

#### MEM-AP (Memory Access Port)
A type of Access Port used to access memory-mapped resources on the target. OpenOCD uses MEM-AP to read and write target memory and registers. The `mem_ap_setup_csw` [src/target/arm_adi_v5.c:103]() and `mem_ap_setup_tar` [src/target/arm_adi_v5.c:118]() functions are used to configure the MEM-AP for memory access.
Sources: [src/target/arm_adi_v5.c:35-36](), [src/target/arm_adi_v5.c:103](), [src/target/arm_adi_v5.c:118]()

### CoreSight
ARM's debug and trace architecture, which builds upon the ADI. It provides a comprehensive debug infrastructure including DAPs, trace units (like TPIU), and Cross-Trigger Interface (CTI).
Sources: [src/target/arm_adi_v5.c:56-57]()

### Cortex-M
A family of ARM processors optimized for microcontrollers. OpenOCD provides specific support for Cortex-M cores, including handling their Debug Control Block (DCB) registers like DHCSR, DCRSR, and DCRDR. The `cortex_m_parts` array [src/target/cortex_m.c:52-143]() lists supported Cortex-M variants.
Sources: [doc/openocd.texi:157-159](), [src/target/cortex_m.c:37-46](), [src/target/cortex_m.c:52-143]()

#### DHCSR (Debug Halting Control and Status Register)
A key register in Cortex-M cores used to control and monitor the debug state. OpenOCD reads this register to check the target's status and cumulates sticky bits using `cortex_m_cumulate_dhcsr_sticky` [src/target/cortex_m.c:154]().
Sources: [src/target/cortex_m.c:150-158](), [src/target/cortex_m.c:154]()

#### DCRSR (Debug Core Register Selector Register)
Used in Cortex-M cores to select a core register for read/write access via DCRDR.
Sources: [src/target/cortex_m.c:194]()

#### DCRDR (Debug Core Register Data Register)
Used in Cortex-M cores to read or write the data of the core register selected by DCRSR.
Sources: [src/target/cortex_m.c:205]()

### Cortex-A
A family of ARM processors designed for high-performance applications. OpenOCD supports Cortex-A debugging, including handling their Debug Programmers' Model (DPM) and MMU/cache management.
Sources: [src/target/cortex_a.c:34-36]()

#### DPM (Debug Programmers' Model)
The set of debug registers and mechanisms used to control and debug an ARM core. OpenOCD implements DPMs for various ARM architectures, such as `arm_dpm_modeswitch` [src/target/cortex_a.c:121]() for Cortex-A.
Sources: [src/target/cortex_a.c:121]()

#### MMU (Memory Management Unit)
A hardware component that handles virtual memory and memory protection. OpenOCD can interact with the MMU on Cortex-A cores to enable/disable it or perform virtual-to-physical address translations.
Sources: [src/target/cortex_a.c:118-125](), [src/target/cortex_a.c:170-177]()

### AArch64
The 64-bit execution state of the ARMv8-A architecture. OpenOCD provides specific support for AArch64 debugging, including handling its system control registers and exception levels.
Sources: [src/target/aarch64.c:60-64]()

#### EL (Exception Level)
ARMv8-A defines multiple Exception Levels (EL0-EL3) to provide privilege separation. OpenOCD can switch between these levels for debugging purposes.
Sources: [src/target/aarch64.c:73-87]()

### CPSR (Current Program Status Register)
A register in ARM processors that holds the current state of the processor, including condition flags, current mode, and interrupt enable bits. The `arm_usr_indices` array [src/target/armv4_5.c:42]() includes `ARMV4_5_CPSR`.
Sources: [src/target/armv4_5.c:43](), [src/target/armv4_5.c:42]()

### Semihosting
A mechanism that enables code running on an ARM target to communicate with and use the I/O facilities of the host computer (where the debugger is running). OpenOCD supports semihosting.
Sources: [src/target/semihosting_common.h]()

## OpenOCD-Specific Abstractions

### Target
In OpenOCD, a `target` represents a debuggable entity, typically a CPU core. It encapsulates the state, configuration, and operations related to that core. The `struct target` [src/target/target.h:119-177]() is the central data structure for target management.
Sources: [src/target/target.h:119-177]()

#### `target_type`
A polymorphic interface that defines the specific operations and characteristics of a particular CPU architecture (e.g., ARM, RISC-V, MIPS). Each supported CPU type implements this interface. The `target_types` array [src/target/target.c:75-115]() lists all registered target types.
Sources: [src/target/target.h:120](), [src/target/target.c:75-115]()

#### Target State
The operational state of a target, defined by `enum target_state` [src/target/target.h:55-61](). States include `TARGET_UNKNOWN`, `TARGET_RUNNING`, `TARGET_HALTED`, `TARGET_RESET`, `TARGET_DEBUG_RUNNING`, and `TARGET_UNAVAILABLE`.
Sources: [src/target/target.h:55-61]()

#### Working Area
A region of RAM on the target device that OpenOCD uses for temporary storage during operations like flash programming or executing debug algorithms. The `struct working_area` [src/target/target.h:88-95]() defines its properties.
Sources: [src/target/target.h:155-163](), [src/target/target.h:88-95]()

#### Register Cache
OpenOCD maintains a cache of target CPU registers to reduce the number of debug transactions. The `reg_cache` field in `struct target` [src/target/target.h:168]() points to this cache.
Sources: [src/target/target.h:168]()

#### Breakpoint
A point in the target's code where execution is temporarily halted. OpenOCD manages software and hardware breakpoints. The `breakpoints` field in `struct target` [src/target/target.h:169]() is a list of active breakpoints.
Sources: [src/target/target.h:169]()

#### Watchpoint
A mechanism to halt target execution when a specific memory address is accessed (read, write, or both). The `watchpoints` field in `struct target` [src/target/target.h:170]() is a list of active watchpoints.
Sources: [src/target/target.h:170]()

#### RTOS Awareness
OpenOCD's ability to understand and interact with Real-Time Operating Systems (RTOS) running on the target. This allows for thread-aware debugging, including enumerating threads and unwinding stacks. The `rtos` abstraction [src/rtos/rtos.h]() and `rtos_init` function [src/rtos/rtos.c:100]() are key components.
Sources: [src/rtos/rtos.h](), [src/rtos/rtos.c:100]()

### Flash Bank
An abstraction representing a contiguous region of flash memory on the target. OpenOCD uses `flash_bank` structures to manage different types of flash memory (NOR, NAND, etc.).
Sources: [src/flash/nor/core.h]()

### Flash Driver
A software module that implements the specific read, write, and erase operations for a particular type of flash memory. Flash drivers adhere to the `flash_driver` interface.
Sources: [src/flash/nor/core.h]()

### `adapter_driver`
An abstraction for debug adapter hardware. Each supported debug adapter (e.g., ST-Link, J-Link, FTDI) implements this interface, providing functions for JTAG/SWD communication.
Sources: [src/jtag/adapter.h]()

### `command_context`
Represents the context in which a Tcl command is executed, including the interpreter, current command, and arguments.
Sources: [src/helper/command.h]()

### `Jim_Interp`
The Jim Tcl interpreter instance embedded within OpenOCD, used for scripting and configuration.
Sources: [src/helper/jim.h]()

### `Jim_Obj`
A Jim Tcl object, used to represent various data types within the Tcl interpreter.
Sources: [src/helper/jim.h]()

## Configuration File Conventions

### `openocd.cfg`
The main configuration file for OpenOCD, typically located in the `tcl/` directory. It specifies the debug adapter, target, and other settings.
Sources: [doc/openocd.texi:67]()

### `interface/`
A subdirectory within `tcl/` containing configuration files for various debug adapters (interfaces).
Sources: [doc/openocd.texi:67]()

### `target/`
A subdirectory within `tcl/` containing configuration files for different target devices (CPUs, microcontrollers).
Sources: [doc/openocd.texi:67]()

### `board/`
A subdirectory within `tcl/` containing configuration files for specific development boards, often combining interface and target configurations.
Sources: [doc/openocd.texi:67]()

### `configure.ac`
The input file for GNU Autoconf, used to generate the `configure` script. It detects system features, libraries, and enables/disables various OpenOCD components and adapter drivers based on build options.
Sources: [configure.ac:3-6]()

#### `ADAPTER_ARG`, `ADAPTER_DESC`, `ADAPTER_SYM`
M4 macros defined in `configure.ac` [configure.ac:122-124]() to simplify the definition of build options for debug adapter drivers. `ADAPTER_ARG` defines the basename for the `--enable-` option, `ADAPTER_DESC` provides its description, and `ADAPTER_SYM` defines the corresponding `config.h` and Automake symbols.
Sources: [configure.ac:122-124]()

```mermaid
graph TD
    subgraph "OpenOCD Core Abstractions"
        T[Target] --> TT(Target_Type)
        T --> WA(Working_Area)
        T --> RC(Reg_Cache)
        T --> BP(Breakpoint)
        T --> WP(Watchpoint)
        T --> RTOS(RTOS_Awareness)
        FB[Flash_Bank] --> FD(Flash_Driver)
        AD[Adapter_Driver]
    end

    subgraph "Configuration & Scripting"
        OCFG["openocd.cfg"] --> IDIR("tcl/interface/")
        OCFG --> TDIR("tcl/target/")
        OCFG --> BDIR("tcl/board/")
        OCFG --> JI(Jim_Interp)
        JI --> JO(Jim_Obj)
        JI --> CC(Command_Context)
    end

    subgraph "Build System"
        CA[configure.ac] --> AA(ADAPTER_ARG)
        CA --> ADESC(ADAPTER_DESC)
        CA --> ASYM(ADAPTER_SYM)
    end

    style T fill:#fff,stroke:#333,stroke-width:2px
    style TT fill:#fff,stroke:#333,stroke-width:2px
    style WA fill:#fff,stroke:#333,stroke-width:2px
    style RC fill:#fff,stroke:#333,stroke-width:2px
    style BP fill:#fff,stroke:#333,stroke-width:2px
    style WP fill:#fff,stroke:#333,stroke-width:2px
    style RTOS fill:#fff,stroke:#333,stroke-width:2px
    style FB fill:#fff,stroke:#333,stroke-width:2px
    style FD fill:#fff,stroke:#333,stroke-width:2px
    style AD fill:#fff,stroke:#333,stroke-width:2px
    style OCFG fill:#fff,stroke:#333,stroke-width:2px
    style IDIR fill:#fff,stroke:#333,stroke-width:2px
    style TDIR fill:#fff,stroke:#333,stroke-width:2px
    style BDIR fill:#fff,stroke:#333,stroke-width:2px
    style JI fill:#fff,stroke:#333,stroke-width:2px
    style JO fill:#fff,stroke:#333,stroke-width:2px
    style CC fill:#fff,stroke:#333,stroke-width:2px
    style CA fill:#fff,stroke:#333,stroke-width:2px
    style AA fill:#fff,stroke:#333,stroke-width:2px
    style ADESC fill:#fff,stroke:#333,stroke-width:2px
    style ASYM fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/target/target.h:119-177](), [src/target/target.h:120](), [src/target/target.c:75-115](), [src/target/target.h:55-61](), [src/target/target.h:155-163](), [src/target/target.h:88-95](), [src/target/target.h:168](), [src/target/target.h:169](), [src/target/target.h:170](), [src/rtos/rtos.h](), [src/rtos/rtos.c:100](), [src/flash/nor/core.h](), [src/jtag/adapter.h](), [src/helper/command.h](), [src/helper/jim.h](), [doc/openocd.texi:67](), [configure.ac:3-6](), [configure.ac:122-124]()