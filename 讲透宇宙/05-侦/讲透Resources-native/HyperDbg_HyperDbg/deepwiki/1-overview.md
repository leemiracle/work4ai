<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [hyperdbg/hyperdbg.sln](hyperdbg/hyperdbg.sln)
- [hyperdbg/include/SDK/headers/Constants.h](hyperdbg/include/SDK/headers/Constants.h)

</details>



## Purpose and Scope

This document provides a high-level technical overview of the HyperDbg Debugger system. It describes the overall architecture, major components, and operational modes. HyperDbg is a hypervisor-based debugger for Windows that leverages Intel VT-x and Extended Page Tables (EPT) to provide stealthy, hardware-assisted debugging capabilities for both kernel-mode and user-mode targets.

For detailed information about specific subsystems, see:
- System Architecture ([#2](#2)) for component-level design
- Debugging Modes ([#3](#3)) for VMI, Debugger, User-Mode, and Hardware debugging
- Event System ([#5](#5)) for hooking and interception mechanisms
- Script Engine ([#6](#6)) for the kernel-side scripting language
- Transparency ([#8](#8)) for anti-detection techniques

Sources: [README.md:1-179](), [CHANGELOG.md:1-100]()

## What is HyperDbg?

HyperDbg is a hypervisor-assisted debugger that operates by virtualizing an already-running Windows system using Intel VT-x. Unlike traditional debuggers that rely on OS-provided debugging APIs (e.g., `DbgBreakPoint`, debug registers), HyperDbg implements a Virtual Machine Monitor (VMM) that intercepts execution at the hardware level through VM-exits triggered by EPT violations, MSR access, exceptions, and other CPU events.

The system is designed with three core objectives:

1. **Hardware-Level Interception**: Monitor and control execution using EPT hooks, VMCS controls, and Intel VT-x features rather than software breakpoints or debug APIs
2. **Stealth Operation**: Resist detection by anti-debugging and anti-hypervisor techniques through the HyperEvade transparency subsystem
3. **Flexible Debugging**: Support multiple operational modes (VMI, kernel debugging, user-mode debugging) with a unified architecture

Sources: [README.md:9-30](), [README.md:104-154]()

## System Architecture

The following diagram illustrates HyperDbg's layered architecture, showing how components interact across privilege boundaries from user-mode applications down to the VMX-root hypervisor layer.

```mermaid
graph TB
    subgraph "User Mode - Ring 3"
        CLI["hyperdbg-cli.exe<br/>Command Line Interface"]
        LIBHYPERDBG["libhyperdbg.dll<br/>Core SDK Library"]
        SCRIPT_ENGINE["script-engine.lib<br/>Script Parser/Codegen"]
        SYMBOL_PARSER["symbol-parser.lib<br/>PDB Symbol Manager"]
        KDSERIAL["kdserial.lib<br/>Serial/TCP Communication"]
    end
    
    subgraph "Kernel Mode - Ring 0 (VMX Non-Root)"
        HYPERKD["hyperkd.sys<br/>Main Kernel Driver<br/>Debugger Logic"]
        HYPERLOG["hyperlog.sys<br/>Message Tracing/Logging"]
        HYPERTRACE["hypertrace.sys<br/>LBR/BTS Tracing"]
    end
    
    subgraph "Hypervisor - VMX Root Mode"
        HYPERHV["hyperhv.dll<br/>VMM Implementation<br/>Linked into hyperkd.sys"]
        HYPEREVADE["hyperevade.lib<br/>Transparency Module<br/>Linked into hyperhv.dll"]
        EPT["EPT Manager<br/>Page Table Manipulation"]
        VMEXIT["VM-Exit Handlers<br/>Event Dispatch"]
    end
    
    subgraph "Hardware"
        INTEL_VTX["Intel VT-x<br/>VMCS, EPT, VPID"]
    end
    
    CLI --> LIBHYPERDBG
    LIBHYPERDBG --> SCRIPT_ENGINE
    LIBHYPERDBG --> SYMBOL_PARSER
    LIBHYPERDBG --> KDSERIAL
    LIBHYPERDBG -->|IOCTL Requests| HYPERKD
    KDSERIAL -->|Remote Debug Packets| HYPERKD
    
    HYPERKD --> HYPERLOG
    HYPERKD --> HYPERTRACE
    HYPERKD -->|VMCALL Instructions| HYPERHV
    
    HYPERHV --> HYPEREVADE
    HYPERHV --> EPT
    HYPERHV --> VMEXIT
    
    VMEXIT -->|VM-Exit Events| INTEL_VTX
    EPT -->|Page Fault Triggers| INTEL_VTX
    
    style CLI fill:#f9f9f9
    style LIBHYPERDBG fill:#f9f9f9
    style HYPERKD fill:#e8e8e8
    style HYPERHV fill:#d8d8d8
    style INTEL_VTX fill:#c8c8c8
```

**Architecture Overview**: HyperDbg spans four privilege levels. User-mode applications (`hyperdbg-cli.exe`) communicate with the `libhyperdbg.dll` SDK, which sends IOCTL requests or network packets to the `hyperkd.sys` kernel driver. The `hyperkd.sys` driver links against `hyperhv.dll` (the VMM module) and issues VMCALL instructions to transition into VMX-root mode. In VMX-root, the `hyperhv.dll` module handles VM-exits, manipulates EPT page tables, and implements transparency through `hyperevade.lib`. All operations ultimately depend on Intel VT-x hardware features exposed through VMCS fields.

Sources: [hyperdbg/hyperdbg.sln:1-337](), [README.md:20-30](), Diagram 1 from context

## Core Components

The following table maps HyperDbg's major components to their responsibilities and file locations:

| Component | Type | Primary Responsibilities | Key Files |
|-----------|------|-------------------------|-----------|
| `hyperdbg-cli` | User-mode executable | Command-line interface, user interaction, command parsing | [hyperdbg-cli/](hyperdbg/hyperdbg-cli/)() |
| `libhyperdbg` | User-mode DLL | Public SDK API, IOCTL communication, remote debugging protocol | [libhyperdbg/](hyperdbg/libhyperdbg/)() |
| `script-engine` | Static library | Script parsing, code generation to `SYMBOL_BUFFER` IR | [script-engine/](hyperdbg/script-engine/)() |
| `symbol-parser` | Static library | PDB loading, symbol resolution, structure parsing via DbgHelp | [symbol-parser/](hyperdbg/symbol-parser/)() |
| `kdserial` | Static library | Serial/TCP/Named Pipe communication for remote debugging | [kdserial/](hyperdbg/kdserial/)() |
| `hyperkd` | Kernel-mode driver | Main debugger driver, event management, IOCTL handlers | [hyperkd/](hyperdbg/hyperkd/)() |
| `hyperhv` | DLL linked into kernel | VMM implementation, EPT management, VM-exit handlers | [hyperhv/](hyperdbg/hyperhv/)() |
| `hyperlog` | Kernel-mode driver | VMX-root compatible message logging and buffering | [hyperlog/](hyperdbg/hyperlog/)() |
| `hypertrace` | Kernel-mode driver | Intel LBR/BTS-based execution tracing | [hypertrace/](hyperdbg/hypertrace/)() |
| `hyperevade` | Static library | Transparency mechanisms (CPUID masking, TSC offsetting, etc.) | [hyperevade/](hyperdbg/hyperevade/)() |

Sources: [hyperdbg/hyperdbg.sln:6-237](), [README.md:1-179]()

## Debugging Modes

HyperDbg supports four distinct operational modes, each with different use cases and communication patterns. The mode determines how the debugger interacts with the target system.

```mermaid
graph LR
    subgraph "VMI Mode"
        VMI_CLI["hyperdbg-cli<br/>Local Machine"]
        VMI_KD["hyperkd.sys<br/>Same Machine"]
        VMI_TARGET["Windows OS<br/>Being Monitored"]
    end
    
    subgraph "Debugger Mode"
        DBG_CLI["hyperdbg-cli<br/>Debugger Machine"]
        DBG_COMM["Serial/TCP/Pipe<br/>Communication"]
        DBG_KD["hyperkd.sys<br/>Debuggee Machine"]
    end
    
    subgraph "User-Mode Debugging"
        UM_CLI["hyperdbg-cli"]
        UM_KD["hyperkd.sys<br/>MBEC-based Interception"]
        UM_PROC["Target Process<br/>User-Mode Code"]
    end
    
    subgraph "Hardware Debugging"
        HW_CLI["hyperdbg-cli"]
        HW_FPGA["hwdbg FPGA<br/>Hardware Logic"]
        HW_TARGET["Physical Pins<br/>Device Hardware"]
    end
    
    VMI_CLI -->|IOCTL| VMI_KD
    VMI_KD -->|VM-Exit Events| VMI_TARGET
    
    DBG_CLI -->|Packets| DBG_COMM
    DBG_COMM --> DBG_KD
    
    UM_CLI -->|.attach/.start| UM_KD
    UM_KD -->|EPT Execute Trap| UM_PROC
    
    HW_CLI -->|USB/Serial| HW_FPGA
    HW_FPGA -->|Monitor/Control| HW_TARGET
```

**Debugging Modes Overview**: 
- **VMI Mode**: Event-based monitoring on the local system without halting execution. Used for tracing, logging, and analysis.
- **Debugger Mode**: Traditional break/step debugging with a remote debuggee over serial, TCP, or named pipe.
- **User-Mode Debugging**: Attaches to user-mode processes using MBEC (Mode-Based Execution Control) to trap mode transitions without OS debug APIs.
- **Hardware Debugging**: FPGA-based debugging of physical device pins and buses.

For detailed information about each mode, see [Debugging Modes](#3).

Sources: [README.md:104-154](), Diagram 2 from context

## Event-Driven Architecture

HyperDbg's core debugging functionality is built around an event system. Users register events (e.g., `!epthook`, `!syscall`, `!monitor`) with optional conditions and actions. When the corresponding hardware event occurs (EPT violation, VM-exit, etc.), the hypervisor evaluates the condition script and executes the action script if the condition passes.

```mermaid
graph TB
    USER["User Issues Command<br/>e.g., !epthook nt!ExAllocatePool"]
    
    PARSE["Command Parser<br/>interpreter.cpp"]
    EVENT_REG["Event Registration<br/>DEBUGGER_EVENT Structure<br/>Assigned Unique Tag"]
    
    SCRIPT_COMPILE["Script Engine Compilation<br/>Condition + Action → SYMBOL_BUFFER IR"]
    
    INSTALL["Install Event in Kernel<br/>Configure EPT/VMCS/MSR Bitmaps"]
    
    VMEXIT["VM-Exit Occurs<br/>EPT Violation/Exception/MSR Access"]
    
    DISPATCH["Event Dispatcher<br/>VmmCallbackTriggerEvents()<br/>Find Matching Events"]
    
    CONDITION["Evaluate Condition Script<br/>ScriptEngineEval()"]
    
    ACTION["Execute Action Script<br/>Custom Code/Log/Break"]
    
    USER --> PARSE
    PARSE --> EVENT_REG
    EVENT_REG --> SCRIPT_COMPILE
    SCRIPT_COMPILE --> INSTALL
    
    INSTALL -.->|Runtime| VMEXIT
    VMEXIT --> DISPATCH
    DISPATCH --> CONDITION
    CONDITION -->|Pass| ACTION
    CONDITION -->|Fail| VMEXIT
```

**Event Processing Pipeline**: Commands like `!epthook` or `!syscall` are parsed and registered as `DEBUGGER_EVENT` structures with unique tags. Scripts (conditions and actions) are compiled to `SYMBOL_BUFFER` intermediate representation. At runtime, VM-exits trigger the event dispatcher (`VmmCallbackTriggerEvents`), which evaluates conditions and executes actions using the script engine's interpreter (`ScriptEngineEval`).

Sources: [README.md:104-154](), Diagram 3 from context

## Memory Monitoring with EPT

HyperDbg leverages Extended Page Tables (EPT) for stealthy memory monitoring. Unlike traditional breakpoints (0xCC bytes) or debug registers (limited to 4 addresses), EPT-based hooks are invisible to the guest OS and have no practical size limitations.

The system maintains **multiple EPT tables per core** (introduced in v0.6.0), allowing different memory access permissions for different execution contexts. Key EPT-based mechanisms include:

| Mechanism | Command | Description | Use Case |
|-----------|---------|-------------|----------|
| Classic EPT Hook | `!epthook` | Execute-only page, read triggers VM-exit | Hidden breakpoint without 0xCC |
| Inline EPT Hook | `!epthook2` | Modified detour with EPT hiding | Inline hooks invisible to reads |
| Memory Monitor | `!monitor` | R/W/X interception on virtual/physical pages | Watchpoints without DR limitations |
| MBEC Execution Trap | `.attach` / `.start` | Separate execute permissions for user/kernel | User-mode debugging without debug APIs |

Sources: [README.md:104-154](), [CHANGELOG.md:404-420](), Diagram 4 from context

## Script Engine

HyperDbg includes a C-like scripting language that runs entirely in kernel mode (including VMX-root mode). Scripts are compiled to an intermediate representation (`SYMBOL_BUFFER`) and interpreted at runtime. This enables:

- **Conditional Event Evaluation**: Only trigger actions when specific conditions are met (e.g., `code() { if (@rcx == 0x1000) { ... } }`)
- **Automated Actions**: Log data, inject interrupts, manipulate memory (`printf`, `event_inject`, `memcpy`)
- **User-Defined Functions**: Reusable script libraries with `#include` support (v0.18.0)

The script engine supports variables (global/local), pseudo-registers (`$pid`, `$tid`, `$proc`, `$thread`), and over 50 built-in functions for memory operations, string manipulation, and event control.

Sources: [README.md:130-131](), [CHANGELOG.md:10-35](), [include/SDK/headers/Constants.h:561-575]()

## Communication Protocols

HyperDbg supports multiple communication methods depending on the debugging mode:

### Local (VMI Mode)
- **IOCTL Interface**: User-mode `libhyperdbg.dll` sends `DeviceIoControl` requests to `hyperkd.sys`
- **Shared Memory**: Asynchronous message passing from kernel to user-mode
- **Named Pipe**: Optional local debugging within the same machine

### Remote (Debugger Mode)
- **Serial (COM)**: Primary method for physical machines, uses `DEBUGGER_REMOTE_PACKET` protocol
- **TCP Sockets**: Network-based debugging (default port 50000)
- **Named Pipe**: For virtualized environments (VM-to-Host debugging)

All remote packets include checksums and a magic indicator (`0x4859504552444247` = "HYPERDBG") for validation.

Sources: [include/SDK/headers/Constants.h:317-330](), [include/SDK/headers/Constants.h:491-498]()

## Transparency (HyperEvade)

The HyperEvade module implements anti-detection mechanisms to resist anti-debugging and anti-hypervisor techniques. Key transparency features:

- **CPUID Masking**: Clear hypervisor bit (CPUID.01H:ECX[31]) via `TransparentCheckAndModifyCpuid`
- **MSR Filtering**: Emulate reserved hypervisor MSRs (0x40000000-0x400000F0) via `TransparentCheckAndModifyMsr`
- **TSC Offsetting**: Compensate for VM-exit timing overhead to hide time deltas
- **Dynamic Syscalls**: Detect syscall numbers at runtime to avoid hardcoded system-specific values
- **Intel CET Support**: Handle Control-flow Enforcement Technology (IBT + Shadow Stack) during syscall emulation

Transparency is enabled via the `!hide` command and can be measured with the `!measure` command.

Sources: [README.md:99-126](), [CHANGELOG.md:60-81](), Diagram 5 from context

## Build System and Version

HyperDbg is built using Visual Studio with the Windows Driver Kit (WDK). The current version is **0.18.0** (as of February 2026). Key build outputs:

- **User-Mode**: `hyperdbg-cli.exe`, `libhyperdbg.dll`, `script-engine.lib`, `symbol-parser.lib`, `kdserial.lib`
- **Kernel-Mode**: `hyperkd.sys` (includes `hyperhv.dll` linked as library), `hyperlog.sys`, `hypertrace.sys`
- **Examples**: `hyperdbg_driver.sys` (kernel SDK example), `hyperdbg_app.exe` (user SDK example)

The solution structure is defined in [hyperdbg/hyperdbg.sln:1-337]() with project dependencies ensuring proper build order.

Sources: [include/SDK/headers/Constants.h:19-22](), [hyperdbg/hyperdbg.sln:1-337](), [CHANGELOG.md:7-22]()

## Hardware Requirements

HyperDbg requires Intel processors with the following features:

- **Intel VT-x**: Hardware virtualization support (CPUID.01H:ECX[5])
- **EPT**: Extended Page Tables (IA32_VMX_PROCBASED_CTLS2[1])
- **VPID**: Virtual Processor Identifiers (IA32_VMX_PROCBASED_CTLS2[5])
- **INVEPT**: Extended page table invalidation instruction
- **Optional: MBEC**: Mode-Based Execution Control (for user-mode debugging without VMFUNC)

The system checks for these features at driver load time and fails gracefully if requirements are not met.

Sources: [README.md:22-30](), [README.md:43-49]()

## License

HyperDbg and all its submodules are licensed under **GPLv3** unless otherwise specified. Dependencies (Zydis, Keystone, pdbex) are licensed separately by their respective authors.

Sources: [README.md:174-178](), [LICENSE:1-675]()

---

