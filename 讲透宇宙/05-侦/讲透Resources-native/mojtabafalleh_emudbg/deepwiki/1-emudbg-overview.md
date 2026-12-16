<!-- source: DeepWiki mcp.deepwiki.com · repo mojtabafalleh/emudbg · page 1 EmuDbg Overview · fetched 2026-11-16 -->

# EmuDbg Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/Screenshot 2025-07-25 184628.png](doc/Screenshot 2025-07-25 184628.png)

</details>



## Purpose and Scope

This document provides a high-level overview of the EmuDbg system, a lightweight CPU emulator and debugger designed for reverse engineering Windows executables. It covers the system's core purpose, architecture, key capabilities, and basic usage patterns. For detailed implementation information about the CPU emulation engine, see [CPU Emulation Engine](#2.1). For comprehensive usage instructions and configuration options, see [Getting Started](#5.1).

## System Purpose and Capabilities

EmuDbg is a hybrid emulation system that combines instruction-level CPU emulation with Windows debugger integration to provide fast, accurate analysis of Windows executables. Unlike traditional full-system emulators, EmuDbg uses a selective emulation approach where regular assembly instructions are directly emulated while Windows API calls are handled through debugger stepping.

### Core Capabilities

| Feature | Description |
|---------|-------------|
| **Instruction Emulation** | Direct emulation of x86/x64 assembly instructions using Zydis disassembly |
| **API Call Handling** | Windows API functions executed natively via debugger stepping |
| **Breakpoint Management** | Software, hardware, and execution guard breakpoints |
| **Multi-Mode Operation** | Configurable stealth mode, full user mode, and multithreading support |
| **Analysis Features** | TEB/PEB analysis, RVA collection, and comprehensive logging |

The system is primarily targeted at malware analysis, reverse engineering, and low-level research scenarios where both execution speed and emulation accuracy are critical.

Sources: [README.md:3-16](), [README.md:20-23]()

## Architecture Overview

### System Components

```mermaid
graph TB
    subgraph "EmuDbg_System" ["EmuDbg System"]
        CLI["emudbg.exe"]
        CPU["CPU.hpp"]
        ASM["asm_function.asm"]
    end
    
    subgraph "Disassembly" ["Disassembly Subsystem"]
        ZYDIS["Zydis_Integration"]
        ZWRAP["Zydis_Wrapper"]
    end
    
    subgraph "Target_Environment" ["Target Environment"]
        TARGET["Windows_Executable"]
        WINAPI["Windows_API"]
        THREADS["Thread_Contexts"]
    end
    
    subgraph "Debug_Infrastructure" ["Debug Infrastructure"]
        EVENTS["Debug_Events"]
        BREAKPOINTS["Breakpoint_Manager"]
        REGISTERS["Register_Context"]
    end
    
    CLI --> CPU
    CPU --> ASM
    CPU --> ZYDIS
    ZYDIS --> ZWRAP
    
    CLI --> TARGET
    CLI --> EVENTS
    CPU --> REGISTERS
    CPU --> BREAKPOINTS
    
    TARGET --> WINAPI
    TARGET --> THREADS
    EVENTS --> BREAKPOINTS
    REGISTERS --> THREADS
```

The architecture centers around the `CPU.hpp` emulation core, which coordinates with the main `emudbg.exe` debugger process to provide hybrid emulation capabilities. The system integrates Zydis for instruction disassembly and uses Windows debugging APIs for process control.

Sources: [README.md:11-15]()

## Execution Flow

### Hybrid Emulation Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "emudbg.exe"
    participant CPU as "CPU_Core"
    participant Zydis as "Zydis_Disassembler"
    participant Target as "Target_Process"
    participant WinAPI as "Windows_API"
    
    User->>Main: "Launch with target.exe"
    Main->>Target: "CreateProcessW(DEBUG_ONLY_THIS_PROCESS)"
    Main->>Main: "WaitForDebugEvent()"
    
    loop "Debug_Event_Loop"
        Target->>Main: "Debug_Event"
        Main->>CPU: "Get_CPU_for_thread"
        CPU->>Target: "UpdateRegistersFromContext()"
        
        loop "Instruction_Processing"
            CPU->>Zydis: "Disassemble_at_RIP"
            Zydis-->>CPU: "Instruction_Details"
            
            alt "Windows_API_Call"
                CPU->>Main: "Skip_via_debugger"
                Main->>WinAPI: "Execute_natively"
            else "Regular_Instruction"
                CPU->>CPU: "Direct_emulation"
            end
        end
        
        CPU->>Target: "ApplyRegistersToContext()"
        Main->>Target: "ContinueDebugEvent()"
    end
```

The execution flow demonstrates the hybrid approach where the debugger manages process lifecycle while the CPU core handles instruction-level emulation. Windows API calls bypass emulation entirely, allowing for faster execution while maintaining accuracy.

Sources: [README.md:11-15]()

## Configuration and Runtime Modes

EmuDbg supports multiple operational modes controlled through preprocessor flags in `cpu.hpp`. These flags enable different analysis capabilities and execution behaviors.

### Primary Configuration Flags

| Flag | Purpose | Default |
|------|---------|---------|
| `analyze_ENABLED` | Enable comprehensive analysis logging | 1 |
| `LOG_ENABLED` | Enable detailed execution logging | 0 |
| `DB_ENABLED` | Test against real CPU for validation | 0 |
| `Stealth_Mode_ENABLED` | Enable anti-debugging evasion | 1 |
| `FUll_user_MODE` | Emulate all user-mode DLL operations | 1 |
| `Multithread_the_MultiThread` | Enable multithreaded emulation | 0 |
| `AUTO_PATCH_HW` | Auto-patch hardware checks | 0 |

### Operational Modes

- **Pure Emulation Mode**: All flags set to 0, provides basic instruction emulation
- **Analysis Mode**: `analyze_ENABLED=1` with selective logging for reverse engineering
- **Stealth Mode**: `Stealth_Mode_ENABLED=1` for anti-debugging evasion
- **Full User Mode**: `FUll_user_MODE=1` for comprehensive DLL emulation

Sources: [README.md:44-67]()

## Command Line Interface

The `emudbg.exe` executable provides a flexible command-line interface for different debugging scenarios.

### Basic Syntax
```
emudbg.exe <exe_path> [-m target.dll] [-b software|hardware|noexec] [-r rva]
```

### Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `<exe_path>` | Yes | Target executable path |
| `-m <target.dll>` | No | Wait for specific DLL load before breakpoint setup |
| `-b <type>` | No | Breakpoint type: `software` (default), `hardware`, or `noexec` |
| `-r <rva>` | No | Set breakpoint at Relative Virtual Address |

### Usage Examples

**Basic execution with software breakpoints:**
```bash
emudbg.exe C:\Samples\MyApp.exe
```

**Hardware breakpoint on DLL load:**
```bash
emudbg.exe C:\Samples\MyApp.exe -m target.dll -b hardware
```

**RVA-specific breakpoint:**
```bash
emudbg.exe C:\Samples\MyApp.exe -r 0xFAB43
```

The interface supports both entry-point analysis and targeted debugging at specific code locations within executables or loaded modules.

Sources: [README.md:75-117]()

---

