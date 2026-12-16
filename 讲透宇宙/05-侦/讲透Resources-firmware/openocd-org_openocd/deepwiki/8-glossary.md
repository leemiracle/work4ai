<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · page 8 Glossary · fetched 2026-11-16 -->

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