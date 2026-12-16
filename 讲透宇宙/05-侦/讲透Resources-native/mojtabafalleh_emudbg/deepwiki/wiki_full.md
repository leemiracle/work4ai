# Page: EmuDbg Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CPU.hpp](CPU.hpp)
- [emudbg.cpp](emudbg.cpp)

</details>



This document provides an overview of EmuDbg's core architectural components and their interactions. EmuDbg is a hybrid instruction-level emulator and debugger that combines Windows debugging APIs with CPU instruction emulation to provide fast analysis of x64 executables.

For specific implementation details of individual components, see [CPU Emulation Engine](#2.1), [Main Debugger Process](#2.2), and [System Integration](#2.3).

## System Overview

EmuDbg employs a unique hybrid architecture that leverages both Windows debugging capabilities and instruction-level emulation. Rather than fully emulating the entire system, it strategically emulates only the target code while delegating system calls and API interactions to the real operating system.

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Main Process (emudbg.cpp)"
        WMAIN["wmain()"]
        EVENT_LOOP["WaitForDebugEvent() loop"]
        CPU_THREADS["cpuThreads map<br/>std::unordered_map<DWORD, CPU>"]
        BP_MAP["breakpoints map<br/>std::unordered_map<uint64_t, BreakpointInfo>"]
    end
    
    subgraph "CPU Emulation Core (CPU.hpp)"
        CPU_CLASS["CPU class"]
        DISPATCH_TABLE["dispatch_table<br/>std::unordered_map<ZydisMnemonic, function>"]
        START_EMULATION["start_emulation()"]
        G_REGS["g_regs (RegState)"]
        REG_LOOKUP["reg_lookup map"]
    end
    
    subgraph "Target Process Control"
        PROCESS_INFO["PROCESS_INFORMATION pi"]
        THREAD_CONTEXTS["CONTEXT structures"]
        PROCESS_MEMORY["ReadProcessMemory/WriteProcessMemory"]
    end
    
    subgraph "Windows XState APIs"
        INIT_CONTEXT["pfnInitializeContext"]
        SET_XSTATE["pfnSetXStateFeaturesMask"] 
        LOCATE_XSTATE["pfnLocateXStateFeature"]
        GET_THREAD_CTX["GetThreadContext/SetThreadContext"]
    end
    
    subgraph "Disassembly (deps/zydis_wrapper.h)"
        ZYDIS_CLASS["Zydis class"]
        DISASSEMBLE["Disassemble()"]
        GET_INSTR["GetInstr()"]
    end
    
    WMAIN --> EVENT_LOOP
    EVENT_LOOP --> CPU_THREADS
    EVENT_LOOP --> BP_MAP
    CPU_THREADS --> CPU_CLASS
    CPU_CLASS --> DISPATCH_TABLE
    CPU_CLASS --> START_EMULATION
    CPU_CLASS --> G_REGS
    CPU_CLASS --> REG_LOOKUP
    CPU_CLASS --> ZYDIS_CLASS
    ZYDIS_CLASS --> DISASSEMBLE
    ZYDIS_CLASS --> GET_INSTR
    
    EVENT_LOOP --> PROCESS_INFO
    CPU_CLASS --> INIT_CONTEXT
    CPU_CLASS --> SET_XSTATE
    CPU_CLASS --> LOCATE_XSTATE
    CPU_CLASS --> GET_THREAD_CTX
    
    START_EMULATION --> PROCESS_MEMORY
    BP_MAP --> PROCESS_MEMORY
```

Sources: [emudbg.cpp:6](), [emudbg.cpp:8](), [emudbg.cpp:130](), [CPU.hpp:820](), [CPU.hpp:841-1037](), [CPU.hpp:1154](), [CPU.hpp:190-200](), [CPU.hpp:2590]()

## Core Components Interaction

The architecture centers around a main event loop that coordinates between Windows debugging events and CPU emulation. Each thread in the target process has an associated `CPU` object that maintains emulated register state and executes instructions.

## Core Execution Flow

```mermaid
sequenceDiagram
    participant wmain as "wmain()"
    participant WinAPI as "Windows Debug API"
    participant cpuThreads as "cpuThreads[tid]"
    participant Target as "Target Process"
    
    wmain->>WinAPI: "CreateProcessW(DEBUG_ONLY_THIS_PROCESS)"
    WinAPI->>Target: "Create debugged process"
    
    loop "WaitForDebugEvent() loop"
        wmain->>WinAPI: "WaitForDebugEvent(&dbgEvent)"
        WinAPI->>wmain: "EXCEPTION_BREAKPOINT"
        
        wmain->>cpuThreads: "cpuThreads.find(dbgEvent.dwThreadId)"
        wmain->>cpuThreads: "cpu.UpdateRegistersFromContext()"
        cpuThreads->>WinAPI: "pfnInitializeContext(), GetThreadContext()"
        
        wmain->>cpuThreads: "cpu.start_emulation()"
        cpuThreads->>cpuThreads: "dispatch_table lookup & emulate_*()"
        cpuThreads->>Target: "ReadProcessMemory/WriteProcessMemory"
        cpuThreads->>wmain: "return next RIP address"
        
        wmain->>cpuThreads: "cpu.ApplyRegistersToContext()"
        cpuThreads->>WinAPI: "SetThreadContext()"
        
        wmain->>Target: "SetBreakpoint() at returned address"
        wmain->>WinAPI: "ContinueDebugEvent()"
    end
```

Sources: [emudbg.cpp:125](), [emudbg.cpp:132-133](), [emudbg.cpp:598-616](), [CPU.hpp:1426](), [CPU.hpp:1154](), [CPU.hpp:1521]()

## Thread Management and CPU Objects

EmuDbg maintains a mapping of thread IDs to CPU emulation objects, allowing it to handle multi-threaded target applications. Each CPU object encapsulates the complete architectural state for its thread.

| Component | Purpose | Key Data Structures | Location |
|-----------|---------|-------------------|----------|
| `cpuThreads` | Maps thread IDs to CPU objects | `std::unordered_map<DWORD, CPU>` | [emudbg.cpp:6]() |
| `CPU` class | Per-thread emulation state | `RegState g_regs`, `dispatch_table` | [CPU.hpp:820]() |
| `RegState` | Complete x64 architectural state | `GPR rax,rbx,rcx...`, `YMM ymm[16]`, `RFlags` | [CPU.hpp:190-200]() |
| `dispatch_table` | Instruction mnemonic handlers | `std::unordered_map<ZydisMnemonic, EmulationFunc>` | [CPU.hpp:841]() |
| `reg_lookup` | Register name to pointer mapping | `std::unordered_map<ZydisRegister, void*>` | [CPU.hpp:2590]() |
| `breakpoints` | Software breakpoint tracking | `std::unordered_map<uint64_t, BreakpointInfo>` | [emudbg.cpp:130]() |

Sources: [emudbg.cpp:6](), [emudbg.cpp:130](), [CPU.hpp:190-200](), [CPU.hpp:820](), [CPU.hpp:841-1037](), [CPU.hpp:2590]()

## Emulation vs. Debugging Boundary

The system employs a sophisticated strategy to determine what to emulate versus what to delegate to the real system. This boundary is managed through several mechanisms:

## Emulation vs. Debugging Boundary

```mermaid
graph TD
    subgraph "start_emulation() Decision Logic"
        DISASM["disasm.Disassemble()"]
        MNEMONIC_CHECK["instr.mnemonic check"]
        RANGE_CHECK["IsInEmulationRange(address)"]
        SYSCALL_CHECK["ZYDIS_MNEMONIC_SYSCALL"]
    end
    
    subgraph "Emulation Path"
        DISPATCH_LOOKUP["dispatch_table.find(instr.mnemonic)"]
        EMULATE_FUNCS["emulate_mov(), emulate_add(), etc."]
        UPDATE_RIP["g_regs.rip += instr.length"]
        MEMORY_OPS["ReadMemory()/WriteMemory()"]
    end
    
    subgraph "Real Execution Path"
        RETURN_RIP["return g_regs.rip + instr.length"]
        SINGLE_STEP["SingleStep() for syscalls"]
        EXEC_GUARD["AddExecutionEx()/RemoveExecutionEx()"]
    end
    
    DISASM --> MNEMONIC_CHECK
    MNEMONIC_CHECK --> SYSCALL_CHECK
    SYSCALL_CHECK -->|"Yes"| SINGLE_STEP
    MNEMONIC_CHECK --> RANGE_CHECK
    RANGE_CHECK -->|"In valid_ranges"| DISPATCH_LOOKUP
    RANGE_CHECK -->|"Out of range"| RETURN_RIP
    
    DISPATCH_LOOKUP --> EMULATE_FUNCS
    EMULATE_FUNCS --> UPDATE_RIP
    EMULATE_FUNCS --> MEMORY_OPS
    
    SINGLE_STEP --> RETURN_RIP
    RETURN_RIP --> EXEC_GUARD
```

Sources: [CPU.hpp:1154-1377](), [CPU.hpp:1640-1655](), [CPU.hpp:2230-2264](), [CPU.hpp:1547-1567]()

## Register State Management

The CPU emulation maintains complete x64 architectural state, including general-purpose registers, vector registers, and flags. The state synchronization between emulated and real contexts is handled through specialized Windows XState APIs.

## Register State Management

```mermaid
graph LR
    subgraph "Emulated State (CPU.hpp)"
        G_REGS["g_regs (RegState)"]
        GPR_UNION["GPR union: rax.q, rax.d, rax.w, rax.l/h"]
        YMM_ARRAY["YMM ymm[16]: xmm[16] + ymmh[16]"]
        RFLAGS_UNION["RFlags: value + flags bitfield"]
        TEB_BASE["gs_base (GetTEBAddress())"]
    end
    
    subgraph "Windows XState Context"
        PCONTEXT["PCONTEXT (extended)"]
        XSTATE_MASK["XSTATE_MASK_AVX"]
        XMM_LOCATE["pfnLocateXStateFeature(XSTATE_LEGACY_SSE)"]
        YMM_LOCATE["pfnLocateXStateFeature(XSTATE_AVX)"]
    end
    
    subgraph "Synchronization Functions"
        UPDATE_FROM["UpdateRegistersFromContext()"]
        APPLY_TO["ApplyRegistersToContext()"]
        REG_LOOKUP_MAP["reg_lookup[ZydisRegister]"]
    end
    
    G_REGS --> GPR_UNION
    G_REGS --> YMM_ARRAY
    G_REGS --> RFLAGS_UNION
    G_REGS --> TEB_BASE
    
    UPDATE_FROM --> G_REGS
    PCONTEXT --> UPDATE_FROM
    XMM_LOCATE --> UPDATE_FROM
    YMM_LOCATE --> UPDATE_FROM
    
    APPLY_TO --> PCONTEXT
    G_REGS --> APPLY_TO
    REG_LOOKUP_MAP --> APPLY_TO
```

Sources: [CPU.hpp:146-200](), [CPU.hpp:1426-1519](), [CPU.hpp:1521-1596](), [CPU.hpp:2590-2750]()

## Instruction Dispatch and Emulation

## Instruction Dispatch and Emulation

The core emulation engine uses `dispatch_table`, an `std::unordered_map<ZydisMnemonic, EmulationFunc>` that maps Zydis instruction mnemonics to member function pointers. The table contains over 100 instruction handlers.

**Dispatch Table Structure**:
```cpp
dispatch_table = {
    { ZYDIS_MNEMONIC_MOV, &CPU::emulate_mov },
    { ZYDIS_MNEMONIC_ADD, &CPU::emulate_add },
    { ZYDIS_MNEMONIC_SYSCALL, &CPU::emulate_syscall },
    // ... 100+ more entries
};
```

**Execution Flow**:
1. `disasm.Disassemble(address, buffer, bytesRead)` - Parse instruction
2. `dispatch_table.find(instr.mnemonic)` - Look up handler
3. `(this->*it->second)(op)` - Call emulation function
4. Update `g_regs` state and flags
5. `g_regs.rip += instr.length` or handle jumps

**Key Instruction Categories**:

| Category | Examples | Function Names |
|----------|----------|----------------|
| Arithmetic | ADD, SUB, MUL, DIV | `emulate_add`, `emulate_sub`, `emulate_mul`, `emulate_div` |
| Logic | AND, OR, XOR, NOT | `emulate_and`, `emulate_or`, `emulate_xor`, `emulate_not` |
| Control Flow | JMP, CALL, RET, Jcc | `emulate_jmp`, `emulate_call`, `emulate_ret`, `emulate_jz` |
| Data Movement | MOV, LEA, PUSH, POP | `emulate_mov`, `emulate_lea`, `emulate_push`, `emulate_pop` |
| Vector/SSE | MOVDQA, VMOVDQU, VZEROUPPER | `emulate_movdqa`, `emulate_vmovdqu`, `emulate_vzeroupper` |
| System | CPUID, RDTSC, XGETBV | `emulate_cpuid`, `emulate_rdtsc`, `emulate_xgetbv` |

Sources: [CPU.hpp:841-1037](), [CPU.hpp:1278-1321](), [CPU.hpp:1154-1189]()

## Memory Access and Analysis

EmuDbg provides comprehensive memory access monitoring and analysis capabilities. All memory operations go through centralized `ReadMemory()` and `WriteMemory()` functions that implement analysis features.

The memory analysis system detects and logs access to:
- **KUSER_SHARED_DATA** (0x7FFE0000): System information structure
- **TEB** (Thread Environment Block): Thread-specific data
- **PEB** (Process Environment Block): Process-specific data  
- **Executable memory**: Self-modifying code detection
- **NTDLL structures**: Windows internal data access

Sources: [CPU.hpp:1692-1802](), [CPU.hpp:316-401](), [CPU.hpp:404-491](), [CPU.hpp:495-518]()

## Breakpoint Management

The system supports both software and hardware breakpoints, configured via command-line options. Breakpoint management is coordinated between the main debugger loop and individual CPU objects.

**Software Breakpoints**:
- Use INT3 (0xCC) instruction replacement via `SetBreakpoint()`/`RemoveBreakpoint()`
- Managed through `breakpoints` map: `std::unordered_map<uint64_t, BreakpointInfo>`
- `BreakpointInfo` contains `originalByte` and `remainingHits`
- Hit counting and automatic removal support

**Hardware Breakpoints**:
- Use debug registers DR0-DR7 via `SetHardwareBreakpointAuto()`/`RemoveHardwareBreakpointByAddress()`
- Support up to 4 concurrent breakpoints per thread
- Automatically find available debug register slots
- Configured via `bpType` variable set by `-b` command line option

**ExecGuard Mode**:
- Uses `VirtualProtectEx()` to remove execute permissions
- Triggers `EXCEPTION_ACCESS_VIOLATION` on code execution
- Managed via `AddExecutionEx()`/`RemoveExecutionEx()` functions

Sources: [emudbg.cpp:44-53](), [emudbg.cpp:130](), [CPU.hpp:240-243](), [CPU.hpp:1477-1513](), [CPU.hpp:1514-1546](), [CPU.hpp:1548-1567]()

This hybrid architecture enables EmuDbg to provide fast, accurate emulation while maintaining the ability to interact with real system services, making it particularly effective for malware analysis and reverse engineering tasks.

---

# Page: CPU Emulation Engine

# CPU Emulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CPU.hpp](CPU.hpp)

</details>



## Purpose and Scope

The CPU Emulation Engine is the core component of EmuDbg responsible for instruction-level emulation of x86-64 assembly code within debugged Windows processes. This document covers the internal architecture, instruction processing pipeline, register state management, and memory access systems that enable precise CPU emulation for analysis and debugging purposes.

For information about the main debugger process that orchestrates CPU emulation, see [Main Debugger Process](#2.2). For details about disassembly integration, see [Disassembly System](#3.1).

## Architecture Overview

The CPU Emulation Engine operates as a self-contained virtual processor that maintains complete x86-64 architectural state and executes instructions through software emulation. The engine integrates tightly with the Windows debugging APIs to provide seamless transitions between emulated and native execution.

```mermaid
graph TD
    subgraph "CPU Emulation Engine"
        CPU["CPU Class<br/>Main Emulation Controller"]
        RegState["RegState<br/>Architectural State"]
        DispatchTable["dispatch_table<br/>Instruction Router"]
        MemAccess["Memory Access<br/>ReadMemory/WriteMemory"]
    end
    
    subgraph "External Interfaces"
        DebugAPI["Windows Debug API<br/>Thread Context"]
        Zydis["Zydis Disassembler<br/>Instruction Decode"]
        TargetProc["Target Process<br/>Memory Space"]
    end
    
    subgraph "Instruction Processing"
        StartEmu["start_emulation()"]
        DecodeLoop["Instruction Decode Loop"]
        Execute["Instruction Execution"]
        StateSync["State Synchronization"]
    end
    
    CPU --> RegState
    CPU --> DispatchTable
    CPU --> MemAccess
    CPU --> StartEmu
    
    StartEmu --> DecodeLoop
    DecodeLoop --> Zydis
    DecodeLoop --> Execute
    Execute --> DispatchTable
    Execute --> StateSync
    
    RegState <--> DebugAPI
    MemAccess <--> TargetProc
    StateSync --> DebugAPI
```

**Core Emulation Flow**
- The `CPU` class orchestrates all emulation activities
- `start_emulation()` runs the main instruction fetch-decode-execute loop
- Each instruction is dispatched through `dispatch_table` to specialized emulation functions
- Register state is synchronized with the actual thread context as needed

Sources: [CPU.hpp:1820-2124](), [CPU.hpp:2154-2378]()

## Core Components

### CPU Class

The `CPU` class serves as the central controller for all emulation activities. Each instance represents a virtual processor core tied to a specific Windows thread.

```mermaid
classDiagram
    class CPU {
        +HANDLE hThread
        +RegState g_regs
        +dispatch_table
        +start_emulation() uint64_t
        +UpdateRegistersFromContext()
        +ApplyRegistersToContext()
        +ReadMemory(address, buffer, size) bool
        +WriteMemory(address, buffer, size) bool
        +emulate_mov(instr)
        +emulate_add(instr)
        +emulate_call(instr)
        +...150+ instruction handlers
    }
    
    class RegState {
        +GPR rax, rbx, rcx, rdx
        +GPR rsi, rdi, rbp, rsp
        +GPR r8-r15
        +uint64_t rip
        +RFlags rflags
        +YMM ymm[16]
        +uint64_t gs_base, fs_base
        +uint64_t peb_address, peb_ldr
    }
    
    class GPR {
        +uint64_t q
        +uint32_t d
        +uint16_t w
        +uint8_t l, h
    }
    
    CPU --> RegState
    RegState --> GPR
```

**Key Responsibilities:**
- Instruction fetch and decode coordination
- Register state management and synchronization
- Memory access virtualization
- Instruction dispatch and execution
- Integration with Windows debugging context

Sources: [CPU.hpp:1820-1838](), [CPU.hpp:146-200]()

### Register State Management

The emulator maintains complete x86-64 architectural state through the `RegState` structure and associated types:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `GPR` union | General-purpose registers with size flexibility | [CPU.hpp:146-151]() |
| `YMM` union | AVX/SSE vector registers | [CPU.hpp:152-158]() |
| `RFlags` union | Status flags with bitfield access | [CPU.hpp:184-187]() |
| `RegState` struct | Complete architectural state | [CPU.hpp:190-200]() |

The register lookup system (`reg_lookup`) provides unified access to all register variants:

```mermaid
graph LR
    subgraph "Register Access"
        RegLookup["reg_lookup<br/>ZydisRegister → void*"]
        GetRegVal["get_register_value<T>()"]
        SetRegVal["set_register_value<T>()"]
    end
    
    subgraph "Register Types"
        GPRRegs["GPR Registers<br/>RAX, RBX, RCX, etc."]
        VecRegs["Vector Registers<br/>XMM0-15, YMM0-15"]
        SpecRegs["Special Registers<br/>RIP, RFLAGS, GS"]
    end
    
    RegLookup --> GetRegVal
    RegLookup --> SetRegVal
    GetRegVal --> GPRRegs
    GetRegVal --> VecRegs
    GetRegVal --> SpecRegs
```

Sources: [CPU.hpp:2529-2647](), [CPU.hpp:3818-3916]()

## Instruction Processing Pipeline

### Fetch-Decode-Execute Cycle

The main emulation loop in `start_emulation()` implements a classic processor pipeline:

```mermaid
sequenceDiagram
    participant Main as "start_emulation()"
    participant Mem as "Memory System"
    participant Zydis as "Zydis Disassembler"
    participant Dispatch as "dispatch_table"
    participant Handler as "Instruction Handler"
    
    loop "Instruction Loop"
        Main->>Mem: ReadProcessMemory(RIP, buffer)
        Mem-->>Main: instruction bytes
        Main->>Zydis: Disassemble(address, buffer)
        Zydis-->>Main: ZydisDisassembledInstruction
        Main->>Dispatch: lookup(mnemonic)
        Dispatch-->>Main: handler function pointer
        Main->>Handler: (this->*handler)(instruction)
        Handler->>Handler: execute instruction logic
        Handler->>Main: update RIP if needed
        
        alt "Branch/Call/Ret"
            Handler->>Main: modify RIP directly
        else "Normal Instruction"
            Main->>Main: RIP += instruction.length
        end
        
        alt "Execution leaves valid range"
            Main-->>Main: return to debugger
        end
    end
```

**Instruction Dispatch Mechanism:**
- Instructions are dispatched via `dispatch_table` mapping `ZydisMnemonic` to member function pointers
- Over 150 instruction handlers cover the core x86-64 instruction set
- Specialized handlers for SIMD, floating-point, and system instructions

Sources: [CPU.hpp:2154-2378](), [CPU.hpp:1841-2120]()

### Memory Access Virtualization

The emulator provides transparent memory access to the target process while maintaining analysis capabilities:

```mermaid
graph TD
    subgraph "Memory Access Layer"
        ReadMem["ReadMemory()"]
        WriteMem["WriteMemory()"]
        AccessEffective["AccessEffectiveMemory<T>()"]
    end
    
    subgraph "Address Translation"
        EffectiveAddr["GetEffectiveAddress()"]
        SegmentBase["Segment Base Addition<br/>FS/GS handling"]
        RIPRelative["RIP-relative Addressing"]
    end
    
    subgraph "Target Process"
        ProcessMem["ReadProcessMemory()<br/>WriteProcessMemory()"]
        MemProtect["VirtualProtectEx()<br/>Access Protection"]
    end
    
    subgraph "Analysis Features"
        TEBAccess["TEB Field Analysis"]
        PEBAccess["PEB Field Analysis"]
        KUserData["KUSER_SHARED_DATA Monitoring"]
        ExportLookup["Exported Function Resolution"]
    end
    
    AccessEffective --> EffectiveAddr
    EffectiveAddr --> SegmentBase
    EffectiveAddr --> RIPRelative
    
    ReadMem --> ProcessMem
    WriteMem --> ProcessMem
    ProcessMem --> MemProtect
    
    ReadMem --> TEBAccess
    ReadMem --> PEBAccess
    ReadMem --> KUserData
    ReadMem --> ExportLookup
```

**Advanced Memory Features:**
- Automatic memory protection handling for inaccessible pages
- TEB/PEB structure field resolution and logging
- KUSER_SHARED_DATA access monitoring
- RVA collection for analysis purposes
- Exported function name resolution

Sources: [CPU.hpp:3294-3581](), [CPU.hpp:3587-3713]()

## Instruction Set Coverage

### Core Instruction Categories

The emulator implements comprehensive x86-64 instruction support organized by functional categories:

| Category | Examples | Handler Count |
|----------|----------|---------------|
| Data Movement | `MOV`, `LEA`, `XCHG`, `MOVQ` | 15+ |
| Arithmetic | `ADD`, `SUB`, `MUL`, `IMUL`, `DIV` | 20+ |
| Logical | `AND`, `OR`, `XOR`, `NOT`, `TEST` | 10+ |
| Control Flow | `JMP`, `CALL`, `RET`, `Jcc` variants | 25+ |
| Stack Operations | `PUSH`, `POP`, `PUSHFQ`, `POPFQ` | 8+ |
| SIMD/AVX | `MOVDQU`, `VZEROUPPER`, `VPAND` | 50+ |
| System | `CPUID`, `RDTSC`, `SYSCALL` | 10+ |

### SIMD and Vector Instruction Support

The emulator provides extensive support for modern vector instruction sets:

```mermaid
graph TB
    subgraph "Vector Register Management"
        YMMState["YMM Register State<br/>256-bit vectors"]
        XMMState["XMM Register State<br/>128-bit vectors"]
        StateSync["Vector State Sync<br/>with Thread Context"]
    end
    
    subgraph "SSE Instructions"
        SSE["SSE Operations<br/>MOVSS, ADDSS, MULSS"]
        SSE2["SSE2 Operations<br/>MOVSD, ADDSD, MULSD"]
        SSSE3["SSSE3 Operations<br/>PSHUFB, PALIGNR"]
    end
    
    subgraph "AVX Instructions"
        AVX1["AVX Operations<br/>VMOVDQU, VADDPS"]
        AVX2["AVX2 Operations<br/>VPAND, VPOR, VPXOR"]
        VEXDecode["VEX Prefix Handling"]
    end
    
    YMMState --> XMMState
    StateSync --> YMMState
    
    SSE --> XMMState
    SSE2 --> XMMState
    SSSE3 --> XMMState
    
    AVX1 --> YMMState
    AVX2 --> YMMState
    VEXDecode --> AVX1
    VEXDecode --> AVX2
```

**Vector Instruction Examples:**
- `emulate_vzeroupper()` - clears upper 128 bits of YMM registers
- `emulate_vpand()` - vectorized bitwise AND operations
- `emulate_vpcmpeqw()` - packed word comparison
- AVX instruction variants with 128/256/512-bit width support

Sources: [CPU.hpp:4223-4228](), [CPU.hpp:4121-4178](), [CPU.hpp:4715-4767]()

## Advanced Features

### Anti-Debugging and Stealth Capabilities

The emulator includes sophisticated anti-debugging evasion mechanisms:

```mermaid
graph TD
    subgraph "Stealth Mode Features"
        PEBPatch["PEB.BeingDebugged Clearing"]
        GlobalFlags["NtGlobalFlag Zeroing"]
        HeapFlags["Heap Flag Manipulation"]
        KernelPatch["Kernel Function Patching"]
    end
    
    subgraph "Hardware Emulation"
        CPUIDEmu["CPUID Instruction Emulation"]
        RDTSCEmu["RDTSC Timestamp Emulation"]
        XGETBVEmu["XGETBV Feature Detection"]
    end
    
    subgraph "Debug Detection Bypass"
        CheckRemote["CheckRemoteDebuggerPresent Patch"]
        TimingAttack["Timing Attack Prevention"]
        HWBreakpoint["Hardware Breakpoint Management"]
    end
    
    PEBPatch --> GlobalFlags
    GlobalFlags --> HeapFlags
    HeapFlags --> KernelPatch
    
    CPUIDEmu --> RDTSCEmu
    RDTSCEmu --> XGETBVEmu
    
    CheckRemote --> TimingAttack
    TimingAttack --> HWBreakpoint
```

**Key Anti-Debugging Features:**
- `EnableStealthMode()` clears debugger detection flags in PEB
- `Patch_CheckRemoteDebuggerPresent()` patches API calls
- Hardware instruction emulation prevents timing-based detection
- Automatic hardware check patching with file modification

Sources: [CPU.hpp:1741-1780](), [CPU.hpp:1807-1817](), [CPU.hpp:262-264]()

### Analysis and Monitoring Capabilities

The emulator provides extensive runtime analysis features:

```mermaid
graph LR
    subgraph "System Structure Analysis"
        TEBMonitor["TEB Field Monitoring<br/>Thread Environment Block"]
        PEBMonitor["PEB Field Monitoring<br/>Process Environment Block"]
        LDRMonitor["LDR Structure Analysis<br/>Module Loading"]
    end
    
    subgraph "API and System Calls"
        SyscallTrace["SYSCALL Instruction Tracing"]
        ExportResolution["Exported Function Resolution"]
        ModuleTracking["System Module Tracking"]
    end
    
    subgraph "Memory and Code Analysis"
        KUserAccess["KUSER_SHARED_DATA Access"]
        RVACollection["RVA Address Collection"]
        ExecutableWrite["Self-Modifying Code Detection"]
    end
    
    TEBMonitor --> PEBMonitor
    PEBMonitor --> LDRMonitor
    
    SyscallTrace --> ExportResolution
    ExportResolution --> ModuleTracking
    
    KUserAccess --> RVACollection
    RVACollection --> ExecutableWrite
```

**Analysis Capabilities:**
- Comprehensive logging of system structure access with field name resolution
- Automatic RVA collection for reverse engineering workflows
- KUSER_SHARED_DATA field monitoring for timing analysis
- Function export resolution across loaded modules

Sources: [CPU.hpp:3312-3424](), [CPU.hpp:616-711](), [CPU.hpp:57-134]()

---

# Page: Main Debugger Process

# Main Debugger Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emudbg.cpp](emudbg.cpp)

</details>



This document covers the main debugger application that orchestrates the debugging session and coordinates with the CPU emulation engine. The main debugger process handles process creation, debug event management, breakpoint coordination, and thread lifecycle management. For details about the CPU instruction emulation itself, see [CPU Emulation Engine](#2.1). For information about how the debugger and emulator coordinate during execution, see [System Integration](#2.3).

## Application Entry Point and Command Line Interface

The main debugger application is implemented in `emudbg.cpp` and serves as the primary entry point for the EmuDbg system. The `wmain` function handles command line argument parsing and initializes the debugging session.

### Command Line Arguments

The application supports several command line options for configuring the debugging session:

| Option | Purpose | Example |
|--------|---------|---------|
| `<exe_path>` | Target executable to debug | `program.exe` |
| `-m <module>` | Wait for specific DLL to load | `-m ntdll.dll` |
| `-r <hex_rva>` | Set breakpoint at RVA | `-r 0x1234` |
| `-b <type>` | Breakpoint type (software/hardware/noexec) | `-b hardware` |

The argument parsing logic initializes key global variables including `exePath`, `targetModuleName`, `targetRVA`, and `bpType`.

Sources: [emudbg.cpp:8-74]()

## Debug Event Loop Architecture

The core of the main debugger process is a continuous event loop that waits for and processes debug events from the target process. This loop coordinates all debugging activities and maintains the overall debugging session state.

```mermaid
flowchart TD
    A["wmain()"] --> B["CreateProcessW()"]
    B --> C["WaitForDebugEvent()"]
    C --> D{"Debug Event Type"}
    D -->|"CREATE_PROCESS_DEBUG_EVENT"| E["Process Creation Handler"]
    D -->|"LOAD_DLL_DEBUG_EVENT"| F["DLL Load Handler"]
    D -->|"CREATE_THREAD_DEBUG_EVENT"| G["Thread Creation Handler"]
    D -->|"EXCEPTION_DEBUG_EVENT"| H["Exception Handler"]
    D -->|"EXIT_THREAD_DEBUG_EVENT"| I["Thread Exit Handler"]
    D -->|"EXIT_PROCESS_DEBUG_EVENT"| J["Process Exit"]
    
    E --> K["ContinueDebugEvent()"]
    F --> K
    G --> K
    H --> K
    I --> K
    K --> C
    J --> L["cleanup"]
```

The main event loop structure uses `WaitForDebugEvent` to receive events and `ContinueDebugEvent` to resume execution, maintaining control over the target process throughout the debugging session.

Sources: [emudbg.cpp:125-771]()

## Debug Event Types and Handlers

### Process and DLL Loading Events

The debugger handles `CREATE_PROCESS_DEBUG_EVENT` and `LOAD_DLL_DEBUG_EVENT` to track module loading and set up initial breakpoints. When a target module loads, the system calculates breakpoint addresses and establishes monitoring.

```mermaid
graph TD
    A["LOAD_DLL_DEBUG_EVENT"] --> B["Read DLL Name"]
    B --> C{"Target Module?"}
    C -->|"Yes"| D["Calculate Breakpoint Address"]
    C -->|"No"| E["Update Module Ranges"]
    D --> F["Set Breakpoint"]
    E --> G["Continue"]
    F --> G
    
    H["CREATE_PROCESS_DEBUG_EVENT"] --> I["Set Base Address"]
    I --> J["Create CPU Object"]
    J --> K["Set Entry Point Breakpoints"]
```

Sources: [emudbg.cpp:137-324](), [emudbg.cpp:407-491]()

### Exception Event Handling

The `EXCEPTION_DEBUG_EVENT` handler processes different exception types, with special handling for breakpoints and access violations:

| Exception Type | Handler Action |
|----------------|----------------|
| `EXCEPTION_BREAKPOINT` | Remove breakpoint, start CPU emulation, set new breakpoint |
| `EXCEPTION_SINGLE_STEP` | Handle hardware breakpoint triggers |
| `EXCEPTION_ACCESS_VIOLATION` | Handle memory protection violations (ExecGuard mode) |
| Other exceptions | Log and continue or terminate |

The breakpoint handling involves complex coordination between the debugger and CPU emulation engine.

Sources: [emudbg.cpp:493-751]()

## Thread and CPU Object Management

The debugger maintains a global map `cpuThreads` that associates thread IDs with `CPU` objects for emulation state management.

```mermaid
graph LR
    A["Thread Creation"] --> B["OpenThread()"]
    B --> C["Create CPU Object"]
    C --> D["cpuThreads.emplace()"]
    D --> E["Set Initial Breakpoint"]
    
    F["Thread Exit"] --> G["cpuThreads.erase()"]
    
    H["Exception Event"] --> I["Find CPU Object"]
    I --> J["CPU.UpdateRegistersFromContext()"]
    J --> K["CPU.start_emulation()"]
    K --> L["CPU.ApplyRegistersToContext()"]
```

The `cpuThreads` map ensures each thread has its own dedicated CPU emulation context, allowing for proper multi-threaded debugging support.

Sources: [emudbg.cpp:6](), [emudbg.cpp:326-405](), [emudbg.cpp:753-756]()

## Breakpoint Management System

The debugger implements a sophisticated breakpoint management system supporting multiple breakpoint types and coordination with the emulation engine.

### Breakpoint Types and Implementation

```mermaid
graph TD
    A["BreakpointType"] --> B["Software (INT3)"]
    A --> C["Hardware (Debug Registers)"]
    A --> D["ExecGuard (Memory Protection)"]
    
    B --> E["SetBreakpoint()"]
    B --> F["RemoveBreakpoint()"]
    
    C --> G["SetHardwareBreakpointAuto()"]
    C --> H["RemoveHardwareBreakpointByAddress()"]
    
    D --> I["RemoveExecutionEx()"]
```

The `breakpoints` map tracks active software breakpoints with their original bytes and remaining hit counts. Hardware breakpoints are managed through thread context manipulation.

### Breakpoint Lifecycle

During exception handling, the debugger:
1. Removes the triggered breakpoint
2. Adjusts the instruction pointer 
3. Starts CPU emulation from the breakpoint location
4. Sets new breakpoints based on emulation results
5. Restores the original breakpoint if needed

Sources: [emudbg.cpp:130](), [emudbg.cpp:582-642](), [emudbg.cpp:647-677]()

## Process Lifecycle Management

The main debugger process manages the complete lifecycle of the target process from creation to termination:

### Process Creation
- Uses `CreateProcessW` with `DEBUG_ONLY_THIS_PROCESS` flag
- Initializes base address tracking
- Sets up initial CPU objects and breakpoints

### Runtime Management
- Continuous debug event processing
- Dynamic thread and module tracking
- Breakpoint maintenance and coordination

### Cleanup and Termination
- Handles `EXIT_PROCESS_DEBUG_EVENT` for graceful shutdown
- Cleans up process and thread handles
- Removes CPU objects and breakpoint state

Sources: [emudbg.cpp:125](), [emudbg.cpp:758-771]()

---

# Page: System Integration

# System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CPU.hpp](CPU.hpp)
- [emudbg.cpp](emudbg.cpp)

</details>



This document covers how the CPU emulator and debugger components work together to provide seamless emulation and debugging capabilities. It explains the coordination mechanisms between emulation and native execution, thread management strategies, and the integration points that enable the system to function as a unified debugging platform.

For details about the CPU emulation engine internals, see [2.1](#2.1). For information about the main debugger process mechanics, see [2.2](#2.2).

## Overview

The EmuDbg system integrates two primary components: the main debugger process (`emudbg.cpp`) and the CPU emulation engine (`CPU.hpp`). The integration occurs through a thread-based architecture where each debugged thread has an associated `CPU` object that handles instruction-level emulation when execution enters designated code regions.

```mermaid
graph TB
    subgraph "Main Debugger Process"
        MainLoop["wmain()" ] 
        DebugEventLoop["Debug Event Loop"]
        ThreadMgmt["cpuThreads map"]
        BreakpointMgmt["breakpoints map"]
    end
    
    subgraph "CPU Emulation Layer"
        CPUClass["CPU Class"]
        RegState["RegState g_regs"]
        DispatchTable["dispatch_table"]
        ContextSync["Context Sync Methods"]
    end
    
    subgraph "Windows Debug API"
        WaitForDebugEvent["WaitForDebugEvent()"]
        ContinueDebugEvent["ContinueDebugEvent()"]
        ThreadContext["Get/SetThreadContext()"]
    end
    
    MainLoop --> DebugEventLoop
    DebugEventLoop --> WaitForDebugEvent
    DebugEventLoop --> ThreadMgmt
    DebugEventLoop --> BreakpointMgmt
    
    ThreadMgmt --> CPUClass
    CPUClass --> RegState
    CPUClass --> DispatchTable
    CPUClass --> ContextSync
    
    ContextSync --> ThreadContext
    DebugEventLoop --> ContinueDebugEvent
```

**Sources:** [emudbg.cpp:1-771](), [CPU.hpp:1820-2124]()

## Thread Management System

The system maintains a global map `cpuThreads` that associates Windows thread IDs with `CPU` objects. This enables per-thread emulation state management and allows multiple threads to be emulated simultaneously.

```mermaid
graph LR
    subgraph "Thread Creation Flow"
        CreateThreadEvent["CREATE_THREAD_DEBUG_EVENT"]
        ThreadCheck["IsInEmulationRange()"]
        CPUCreation["CPU cpu(hThread)"]
        ThreadMap["cpuThreads.emplace()"]
    end
    
    subgraph "Thread Execution Flow"
        BreakpointHit["EXCEPTION_BREAKPOINT"]
        FindCPU["cpuThreads.find()"]
        UpdateContext["UpdateRegistersFromContext()"]
        StartEmulation["start_emulation()"]
        ApplyContext["ApplyRegistersToContext()"]
    end
    
    CreateThreadEvent --> ThreadCheck
    ThreadCheck --> CPUCreation
    CPUCreation --> ThreadMap
    
    BreakpointHit --> FindCPU
    FindCPU --> UpdateContext
    UpdateContext --> StartEmulation
    StartEmulation --> ApplyContext
```

The thread lifecycle is managed through several key points:

- **Thread Creation**: When `CREATE_THREAD_DEBUG_EVENT` occurs, the system checks if the thread's entry point is in an emulation range using `IsInEmulationRange()`
- **CPU Object Creation**: A new `CPU` object is created with the thread handle and stored in `cpuThreads`
- **Thread Exit**: When `EXIT_THREAD_DEBUG_EVENT` occurs, the corresponding `CPU` object is removed from `cpuThreads`

**Sources:** [emudbg.cpp:326-405](), [emudbg.cpp:753-756](), [CPU.hpp:1820-2124]()

## Debug Event Coordination

The integration relies on Windows Debug Events to coordinate transitions between native and emulated execution. The main coordination occurs in the debug event handling switch statement.

```mermaid
sequenceDiagram
    participant WinAPI as "Windows Debug API"
    participant MainLoop as "Debug Event Loop"
    participant CPUObj as "CPU Object"
    participant ThreadCtx as "Thread Context"
    
    WinAPI->>MainLoop: "WaitForDebugEvent()"
    MainLoop->>MainLoop: "Switch on event type"
    
    alt EXCEPTION_BREAKPOINT
        MainLoop->>CPUObj: "Find in cpuThreads"
        MainLoop->>CPUObj: "UpdateRegistersFromContext()"
        CPUObj->>ThreadCtx: "GetThreadContext()"
        CPUObj->>CPUObj: "start_emulation()"
        CPUObj->>ThreadCtx: "SetThreadContext()"
        MainLoop->>CPUObj: "ApplyRegistersToContext()"
    end
    
    MainLoop->>WinAPI: "ContinueDebugEvent()"
```

Key debug events handled:

- **`EXCEPTION_BREAKPOINT`**: Triggers emulation start for software breakpoints
- **`EXCEPTION_SINGLE_STEP`**: Handles hardware breakpoint triggers and single-step debugging
- **`EXCEPTION_ACCESS_VIOLATION`**: Used for execution guard breakpoints in no-execute mode

**Sources:** [emudbg.cpp:493-751](), [emudbg.cpp:580-643](), [emudbg.cpp:647-678]()

## Context Synchronization

The system synchronizes CPU state between the real thread context and the emulated `RegState` through dedicated methods in the `CPU` class.

### Context Transfer Methods

| Method | Purpose | Direction |
|--------|---------|-----------|
| `UpdateRegistersFromContext()` | Copy real CPU state to emulated state | Real → Emulated |
| `ApplyRegistersToContext()` | Copy emulated state back to real CPU | Emulated → Real |

```mermaid
graph TB
    subgraph "Real Thread Context"
        RealRAX["ctx.Rax"]
        RealRBX["ctx.Rbx"] 
        RealRIP["ctx.Rip"]
        RealFlags["ctx.EFlags"]
        RealXMM["XMM/YMM State"]
    end
    
    subgraph "Emulated RegState"
        EmulRAX["g_regs.rax.q"]
        EmulRBX["g_regs.rbx.q"]
        EmulRIP["g_regs.rip"]
        EmulFlags["g_regs.rflags.value"]
        EmulYMM["g_regs.ymm[]"]
    end
    
    RealRAX -.->|"UpdateRegistersFromContext()"| EmulRAX
    RealRBX -.->|"UpdateRegistersFromContext()"| EmulRBX
    RealRIP -.->|"UpdateRegistersFromContext()"| EmulRIP
    RealFlags -.->|"UpdateRegistersFromContext()"| EmulFlags
    RealXMM -.->|"UpdateRegistersFromContext()"| EmulYMM
    
    EmulRAX -->|"ApplyRegistersToContext()"| RealRAX
    EmulRBX -->|"ApplyRegistersToContext()"| RealRBX
    EmulRIP -->|"ApplyRegistersToContext()"| RealRIP
    EmulFlags -->|"ApplyRegistersToContext()"| RealFlags
    EmulYMM -->|"ApplyRegistersToContext()"| RealXMM
```

The synchronization process uses Windows XState APIs for extended processor state including AVX registers:

- `pfnInitializeContext()` - Initialize extended context buffer
- `pfnSetXStateFeaturesMask()` - Enable AVX state access  
- `pfnLocateXStateFeature()` - Locate XMM and YMM register data

**Sources:** [CPU.hpp:2426-2529](), [CPU.hpp:3180-3280](), [emudbg.cpp:77-120]()

## Execution Flow Control

The system controls execution flow through multiple breakpoint types and execution modes, coordinating when to use native execution versus emulation.

### Breakpoint Type Integration

```mermaid
graph TD
    subgraph "Breakpoint Types"
        SoftBP["BreakpointType::Software"]
        HardBP["BreakpointType::Hardware"] 
        ExecGuard["BreakpointType::ExecGuard"]
    end
    
    subgraph "Integration Points"
        SetSoft["SetBreakpoint() + INT3"]
        SetHard["SetHardwareBreakpointAuto()"]
        RemoveExec["RemoveExecutionEx()"]
    end
    
    subgraph "Debug Events"
        BPException["EXCEPTION_BREAKPOINT"]
        SSException["EXCEPTION_SINGLE_STEP"]
        AVException["EXCEPTION_ACCESS_VIOLATION"]
    end
    
    SoftBP --> SetSoft
    SetSoft --> BPException
    
    HardBP --> SetHard
    SetHard --> SSException
    
    ExecGuard --> RemoveExec
    RemoveExec --> AVException
```

### Execution Range Management

The system uses `valid_ranges` and `IsInEmulationRange()` to determine when to transition between emulation and native execution:

- **Inside Range**: Instructions are emulated using the `CPU` class dispatch table
- **Outside Range**: Control returns to native execution via `ContinueDebugEvent()`
- **System Modules**: Special handling for system DLLs when `FUll_user_MODE` is enabled

**Sources:** [CPU.hpp:1640-1646](), [CPU.hpp:2331-2361](), [emudbg.cpp:446-488]()

## Memory Access Coordination

The system coordinates memory access between the debugger process and the target process through Windows debugging APIs.

### Memory Access Methods

| Function | Purpose | Usage |
|----------|---------|-------|
| `ReadProcessMemory()` | Read target process memory | Instruction fetch, data access |
| `WriteProcessMemory()` | Write target process memory | Breakpoint placement, patching |
| `VirtualProtectEx()` | Change memory protection | Execution guard setup |

```mermaid
graph LR
    subgraph "CPU Emulation"
        InstrFetch["Instruction Fetch"]
        MemAccess["Memory Access"]
        DataRead["ReadMemory()"]
        DataWrite["WriteMemory()"]
    end
    
    subgraph "Target Process"
        CodeSection["Code Section"]
        DataSection["Data Section"]  
        StackSection["Stack Section"]
    end
    
    InstrFetch -->|"ReadProcessMemory()"| CodeSection
    MemAccess --> DataRead
    MemAccess --> DataWrite
    DataRead -->|"ReadProcessMemory()"| DataSection
    DataWrite -->|"WriteProcessMemory()"| DataSection
    DataRead --> StackSection
    DataWrite --> StackSection
```

The memory access coordination ensures that:

- Emulated instructions can read/write target process memory transparently
- Memory protection changes work with execution guard breakpoints
- TEB/PEB access provides proper thread and process environment information

**Sources:** [CPU.hpp:2170-2176](), [CPU.hpp:3001-3033](), [CPU.hpp:1548-1567]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CPU.hpp](CPU.hpp)
- [asm_function.asm](asm_function.asm)
- [emudbg.cpp](emudbg.cpp)

</details>



This document covers the technical implementation details of EmuDbg's key subsystems and specialized functionality. It focuses on the core data structures, configuration systems, and low-level implementation mechanisms that enable CPU emulation and debugging capabilities.

For information about the high-level system architecture and component interactions, see [Core Architecture](#2). For practical usage and configuration guidance, see [User Guide](#5).

## Configuration and Compile-Time Controls

EmuDbg uses an extensive set of preprocessor definitions to control system behavior and feature availability. These flags are centrally defined in [CPU.hpp:40-55]() and affect the entire system's operation.

```mermaid
graph TD
    subgraph "Compile-Time Configuration"
        ANALYZE["analyze_ENABLED<br/>Line 40"] --> LOGGING["LOG_analyze macro<br/>Lines 1291-1298"]
        LOG["LOG_ENABLED<br/>Line 42"] --> LOGMACRO["LOG macro<br/>Lines 138-142"]
        STEALTH["Stealth_Mode_ENABLED<br/>Line 46"] --> ANTIDBG["Anti-debugging patches<br/>Lines 1807-1816"]
        FULLMODE["FUll_user_MODE<br/>Line 48"] --> SYSMOD["system_modules_ranges<br/>Lines 247-258"]
        MULTITHREAD["Multithread_the_MultiThread<br/>Line 50"] --> WORKERS["Parallel emulation<br/>emudbg.cpp:530-540"]
        AUTOPATCH["AUTO_PATCH_HW<br/>Line 52"] --> PATCHER["Binary patching system<br/>Lines 1399-1469"]
        SAVERVA["Save_Rva<br/>Line 54"] --> RVATRACK["RVA tracking system<br/>Lines 115-133"]
    end
```

**Configuration Impact Matrix:**

| Flag | Primary Effect | Implementation Location |
|------|---------------|------------------------|
| `analyze_ENABLED` | Enables comprehensive analysis logging | [CPU.hpp:1291-1298]() |
| `Stealth_Mode_ENABLED` | Activates anti-debugging countermeasures | [CPU.hpp:1807-1816]() |
| `FUll_user_MODE` | Enables system module tracking | [CPU.hpp:247-258]() |
| `AUTO_PATCH_HW` | Enables runtime binary patching | [CPU.hpp:1399-1469]() |
| `Save_Rva` | Enables RVA address logging | [CPU.hpp:115-133]() |

Sources: [CPU.hpp:40-55](), [CPU.hpp:138-142](), [CPU.hpp:1291-1298]()

## Register State Management System

The register state management system provides comprehensive CPU context emulation through a hierarchical data structure design.

### Core Data Structures

The `RegState` structure at [CPU.hpp:190-200]() serves as the central register state container:

```mermaid
graph LR
    subgraph "RegState Structure"
        GPR["GPR Union<br/>Lines 146-151"] --> REGSTATE["RegState<br/>Lines 190-200"]
        YMM["YMM Union<br/>Lines 152-158"] --> REGSTATE
        RFLAGS["RFlags Union<br/>Lines 184-187"] --> REGSTATE
        FLAGS["Flags Bitfields<br/>Lines 159-182"] --> RFLAGS
        SEGBASE["Segment Bases<br/>gs_base, fs_base"] --> REGSTATE
        PEBINFO["PEB Information<br/>peb_address, peb_ldr"] --> REGSTATE
    end
```

The `GPR` union provides multi-granularity access to general-purpose registers:

- **64-bit access**: `q` member for full register width
- **32-bit access**: `d` member for DWORD operations  
- **16-bit access**: `w` member for WORD operations
- **8-bit access**: `l` and `h` members for low/high byte access

Sources: [CPU.hpp:146-151](), [CPU.hpp:152-158](), [CPU.hpp:159-182](), [CPU.hpp:184-187](), [CPU.hpp:190-200]()

### Advanced Vector Register Support

EmuDbg implements comprehensive YMM register support through the `YMM` union structure at [CPU.hpp:152-158]():

```mermaid
graph TD
    subgraph "YMM Register Layout"
        YMM_FULL["full[32]<br/>Complete YMM register"] 
        XMM_PART["xmm[16]<br/>Lower XMM portion"]
        YMMH_PART["ymmh[16]<br/>Upper YMM portion"]
        
        YMM_FULL --> XMM_PART
        YMM_FULL --> YMMH_PART
    end
    
    subgraph "XState Integration"
        XSTATE_FUNCS["XState API Functions<br/>Lines 24-37"] --> CONTEXT_INIT["Context Initialization<br/>pfnInitializeContext"]
        XSTATE_FUNCS --> FEATURE_MASK["Feature Masking<br/>pfnGetXStateFeaturesMask"]
        XSTATE_FUNCS --> LOCATE_FEATURE["Feature Location<br/>pfnLocateXStateFeature"]
    end
```

Sources: [CPU.hpp:152-158](), [CPU.hpp:24-37](), [emudbg.cpp:77-119]()

## Instruction Dispatch Architecture

The CPU emulation engine uses a dispatch table mechanism for instruction execution, implemented in the `CPU` class constructor at [CPU.hpp:841-900]().

```mermaid
graph TD
    subgraph "Instruction Dispatch System"
        DISASM["ZydisWrapper<br/>Instruction Disassembly"] --> MNEMONIC["ZYDIS_MNEMONIC<br/>Instruction Type"]
        MNEMONIC --> DISPATCH["dispatch_table<br/>std::map lookup"]
        DISPATCH --> HANDLER["Instruction Handler<br/>e.g., emulate_mov"]
        
        subgraph "Handler Categories"
            ARITHMETIC["Arithmetic Handlers<br/>add, sub, xor, and, or"]
            CONTROL["Control Flow Handlers<br/>jz, jnz, call, ret"]
            MEMORY["Memory Handlers<br/>mov, push, pop"]
            SPECIAL["Special Handlers<br/>cpuid, rdtsc, syscall"]
        end
        
        HANDLER --> ARITHMETIC
        HANDLER --> CONTROL
        HANDLER --> MEMORY
        HANDLER --> SPECIAL
    end
```

### Core Instruction Categories

| Category | Handler Functions | Implementation Range |
|----------|------------------|---------------------|
| Arithmetic | `emulate_add`, `emulate_sub`, `emulate_xor` | [CPU.hpp:844-847]() |
| Bitwise | `emulate_and`, `emulate_or`, `emulate_shl` | [CPU.hpp:848-850]() |
| Control Flow | `emulate_jz`, `emulate_jnz`, `emulate_call` | [CPU.hpp:855-857]() |
| Stack Operations | `emulate_push`, `emulate_pop` | [CPU.hpp:858-859]() |
| Special Instructions | `emulate_cpuid`, `emulate_rdtsc` | [CPU.hpp:860-870]() |

Sources: [CPU.hpp:841-900](), [CPU.hpp:844-870]()

## Memory Analysis and Monitoring Infrastructure

EmuDbg implements comprehensive memory monitoring through multiple specialized subsystems for analyzing Windows internal structures.

### KUSER_SHARED_DATA Monitoring

The system provides detailed monitoring of the `KUSER_SHARED_DATA` structure at virtual address `0x7ffe0000`:

```mermaid
graph LR
    subgraph "KUSER_SHARED_DATA Analysis"
        KUSER_STRUCT["KUSER_SHARED_DATA<br/>Lines 296-423"] --> FIELD_MAPPER["OffsetName mapping<br/>Lines 435-518"]
        FIELD_MAPPER --> GET_FIELD["get_kuser_field_name()<br/>Lines 519-532"]
        
        subgraph "Key Fields Monitored"
            TICKCOUNT["TickCount/TickCountLow<br/>Timing analysis"]
            DEBUGGER["KdDebuggerEnabled<br/>Anti-debug detection"]
            FEATURES["ProcessorFeatures<br/>CPU capabilities"]
            SYSCALL["SystemCall<br/>Syscall number"]
        end
        
        GET_FIELD --> TICKCOUNT
        GET_FIELD --> DEBUGGER
        GET_FIELD --> FEATURES
        GET_FIELD --> SYSCALL
    end
```

Sources: [CPU.hpp:296-423](), [CPU.hpp:435-518](), [CPU.hpp:519-532]()

### TEB/PEB Analysis System

The Thread Environment Block (TEB) and Process Environment Block (PEB) analysis provides insight into process and thread state:

```mermaid
graph TD
    subgraph "TEB Analysis Infrastructure"
        TEB64_STRUCT["_TEB64 Structure<br/>Lines 859-1023"] --> TEB_MAPPER["Teb64FieldMapper<br/>Lines 1026-1164"]
        TEB_MAPPER --> MEMBER_LOOKUP["get_member_name()<br/>Lines 1136-1163"]
        
        subgraph "Critical TEB Fields"
            CLIENTID["ClientId<br/>Process/Thread ID"]
            PEB_PTR["ProcessEnvironmentBlock<br/>PEB pointer"]
            LASTERROR["LastErrorValue<br/>Win32 error state"]
            TLS_SLOTS["TlsSlots<br/>Thread-local storage"]
        end
        
        MEMBER_LOOKUP --> CLIENTID
        MEMBER_LOOKUP --> PEB_PTR
        MEMBER_LOOKUP --> LASTERROR
        MEMBER_LOOKUP --> TLS_SLOTS
    end
    
    subgraph "PEB Analysis Infrastructure"
        PEB_MAPPER["PebFieldMapper<br/>Lines 1210-1261"] --> PEB_FIELDS["Key PEB Fields<br/>BeingDebugged, Ldr, etc."]
        LDR_MAPPER["PebLdrFieldMapper<br/>Lines 1170-1205"] --> LDR_FIELDS["Module Lists<br/>InMemoryOrderModuleList"]
    end
```

Sources: [CPU.hpp:859-1023](), [CPU.hpp:1026-1164](), [CPU.hpp:1170-1205](), [CPU.hpp:1210-1261]()

## Debugging Infrastructure Implementation

### Breakpoint Management System

EmuDbg supports multiple breakpoint types through a unified management interface:

```mermaid
graph TD
    subgraph "Breakpoint Type System"
        BP_ENUM["BreakpointType enum<br/>Lines 235-239"] --> SOFTWARE["Software (INT3)<br/>0xCC instruction"]
        BP_ENUM --> HARDWARE["Hardware<br/>Debug registers DR0-DR3"]
        BP_ENUM --> EXECGUARD["ExecGuard<br/>Memory protection"]
    end
    
    subgraph "Software Breakpoint Implementation"
        SETBP["SetBreakpoint()<br/>Lines 1571-1580"] --> READMEM["ReadProcessMemory<br/>Save original byte"]
        READMEM --> WRITEMEM["WriteProcessMemory<br/>Write INT3 (0xCC)"]
        WRITEMEM --> FLUSH["FlushInstructionCache<br/>Ensure consistency"]
        
        REMOVEBP["RemoveBreakpoint()<br/>Lines 1582-1585"] --> RESTORE["WriteProcessMemory<br/>Restore original byte"]
    end
    
    subgraph "Hardware Breakpoint Implementation"
        HWBP["SetHardwareBreakpointAuto()<br/>Lines 1477-1513"] --> FIND_SLOT["Find available DR slot<br/>Lines 1484-1491"]
        FIND_SLOT --> SET_DR["Set debug register<br/>Lines 1498-1503"]
        SET_DR --> ENABLE_BP["Enable in DR7<br/>Lines 1505-1510"]
    end
```

### Anti-Debugging Implementation

The stealth mode system implements multiple anti-debugging countermeasures:

**PEB Manipulation** ([CPU.hpp:1741-1780]()):
- Clear `BeingDebugged` flag at PEB+0x2
- Clear `NtGlobalFlag` at PEB+0xBC
- Modify heap flags to appear non-debugged

**API Hooking** ([CPU.hpp:1807-1816]()):
- Patch `CheckRemoteDebuggerPresent` to always return false
- Uses `PatchKernelBaseFunction` for runtime modification

Sources: [CPU.hpp:235-239](), [CPU.hpp:1477-1513](), [CPU.hpp:1571-1585](), [CPU.hpp:1741-1780](), [CPU.hpp:1807-1816]()

## Low-Level CPU Access Implementation

EmuDbg provides direct hardware access through assembly language functions defined in [asm_function.asm:1-54]():

### Assembly Function Interface

```mermaid
graph LR
    subgraph "Assembly Functions"
        RDTSC["rdtsc_asm<br/>Lines 38-43"] --> TSC_READ["Read timestamp counter<br/>Returns 64-bit value"]
        XGETBV["xgetbv_asm<br/>Lines 22-32"] --> XSTATE_READ["Read XCR register<br/>Extended state features"]
        FNSTCW["fnstcw_asm<br/>Lines 8-11"] --> FPU_CONTROL["Read FPU control word"]
        MXCSR["read_mxcsr_asm<br/>Lines 14-19"] --> SSE_STATUS["Read SSE status register"]
        GDTR["ReadGDTR<br/>Lines 46-49"] --> GDT_READ["Read Global Descriptor Table"]
    end
    
    subgraph "C++ Interface Declarations"
        EXTERN_DECL["extern C declarations<br/>Lines 229-233"] --> ASM_FUNCS["Assembly function prototypes"]
    end
```

### Hardware State Access Patterns

| Function | Purpose | Return Format | Usage Context |
|----------|---------|---------------|---------------|
| `rdtsc_asm` | CPU cycle counter | 64-bit timestamp | Performance measurement, timing attacks |
| `xgetbv_asm` | Extended CPU features | 64-bit feature mask | AVX/SSE capability detection |
| `fnstcw_asm` | FPU control state | 16-bit control word | Floating-point environment |
| `read_mxcsr_asm` | SSE control state | 32-bit status register | SIMD exception handling |

Sources: [asm_function.asm:1-54](), [CPU.hpp:229-233]()

## Runtime Binary Patching System

When `AUTO_PATCH_HW` is enabled, EmuDbg provides sophisticated binary modification capabilities:

```mermaid
graph TD
    subgraph "Patch Management System"
        PATCH_INFO["PatchInfo struct<br/>Lines 1324-1328"] --> PATCH_ADDR["memoryAddress<br/>Target location"]
        PATCH_INFO --> PATCH_DATA["patchData<br/>Replacement bytes"]
        PATCH_INFO --> PATCH_SIZE["patchSize<br/>Modification length"]
    end
    
    subgraph "File Patching Pipeline"
        RANGE_CHECK["IsInPatchRange()<br/>Lines 1317-1323"] --> RVA_CALC["Calculate RVA<br/>Address - module base"]
        RVA_CALC --> SECTION_FIND["Find target section<br/>Lines 1367-1375"]
        SECTION_FIND --> FILE_OFFSET["Calculate file offset<br/>Lines 1383-1384"]
        FILE_OFFSET --> WRITE_PATCH["Write to disk file<br/>Lines 1386-1388"]
    end
    
    subgraph "Section Management"
        SECTIONS_VEC["std::vector<IMAGE_SECTION_HEADER><br/>Line 1308"] --> SECTION_ITER["Section iteration<br/>Find matching RVA range"]
        PATCH_RANGES["patch_section_ranges<br/>Lines 1307-1314"] --> BOUNDS_CHECK["Address bounds validation"]
    end
```

Sources: [CPU.hpp:1324-1328](), [CPU.hpp:1317-1323](), [CPU.hpp:1367-1394](), [CPU.hpp:1307-1314]()

---

# Page: Disassembly System

# Disassembly System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps/Zydis/Zydis.c](deps/Zydis/Zydis.c)
- [deps/Zydis/Zydis.h](deps/Zydis/Zydis.h)
- [deps/zydis_wrapper.cpp](deps/zydis_wrapper.cpp)
- [deps/zydis_wrapper.h](deps/zydis_wrapper.h)
- [libs/zydis_wrapper.lib](libs/zydis_wrapper.lib)
- [libs/zydis_wrapper_d.lib](libs/zydis_wrapper_d.lib)

</details>



The Disassembly System provides x86/x64 instruction disassembly capabilities for EmuDbg's CPU emulation engine. It wraps the Zydis disassembler library with a C++ interface designed for dynamic analysis and emulation tasks. This system enables the CPU emulator to decode, analyze, and format machine code instructions during execution.

For information about how disassembled instructions are executed, see [CPU Emulation Engine](#2.1). For details about the main debugger process that coordinates instruction analysis, see [Main Debugger Process](#2.2).

## Architecture Overview

The disassembly system is built in layers, with a high-level C++ wrapper providing analysis capabilities over the low-level Zydis library:

```mermaid
graph TD
    CPU["CPU Emulation Engine"] --> ZydisWrapper["Zydis C++ Wrapper Class"]
    ZydisWrapper --> ZydisLib["Zydis Core Library"]
    ZydisWrapper --> StaticLibs["Static Libraries<br/>zydis_wrapper.lib<br/>zydis_wrapper_d.lib"]
    
    ZydisWrapper --> Decoder["ZydisDecoder"]
    ZydisWrapper --> Formatter["ZydisFormatter"]
    
    ZydisLib --> InstrDecoding["Instruction Decoding"]
    ZydisLib --> OpAnalysis["Operand Analysis"]
    ZydisLib --> Formatting["Text Formatting"]
    
    subgraph "Analysis Features"
        BranchDetect["Branch Detection"]
        NOPDetect["NOP Detection"]
        RegAnalysis["Register Analysis"]
        FlagAnalysis["Flag Analysis"]
    end
    
    ZydisWrapper --> BranchDetect
    ZydisWrapper --> NOPDetect
    ZydisWrapper --> RegAnalysis
    ZydisWrapper --> FlagAnalysis
```

Sources: [deps/zydis_wrapper.h:18-135](), [deps/zydis_wrapper.cpp:1-8](), [libs/zydis_wrapper.lib:1-100]()

## Core Components

### Zydis Wrapper Class

The `Zydis` class provides the primary interface for instruction disassembly and analysis:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ZydisDecoder` | Low-level instruction decoding | `ZydisDecoderDecodeFull` |
| `ZydisFormatter` | Human-readable text generation | `ZydisFormatterFormatInstruction` |
| `ZydisDisassembledInstruction` | Decoded instruction storage | Contains `info` and `operands` |
| Analysis Methods | Instruction classification | `IsNop()`, `IsBranchType()`, `IsFilling()` |

```mermaid
graph LR
    subgraph "Zydis Class Members"
        mDecoder["mDecoder<br/>ZydisDecoder"]
        mFormatter["mFormatter<br/>ZydisFormatter"] 
        mInstr["mInstr<br/>ZydisDisassembledInstruction"]
        mInstrText["mInstrText[200]<br/>Formatted Output"]
        mSuccess["mSuccess<br/>Status Flag"]
        mAddr["mAddr<br/>Instruction Address"]
    end
    
    subgraph "Public Interface"
        Disassemble["Disassemble()"]
        OperandText["OperandText()"]
        IsBranchType["IsBranchType()"]
        IsNop["IsNop()"]
        RegInfo["RegInfo()"]
    end
    
    mDecoder --> Disassemble
    mFormatter --> OperandText
    mInstr --> IsBranchType
    mInstr --> IsNop
    mInstr --> RegInfo
```

Sources: [deps/zydis_wrapper.h:127-135](), [deps/zydis_wrapper.cpp:55-73]()

### Platform Detection and Initialization

The wrapper automatically configures itself based on the target architecture:

```mermaid
graph TD
    Init["Zydis Constructor"] --> PlatformCheck{"Platform Check"}
    
    PlatformCheck -->|"_WIN64"| Mode64["64-bit Mode<br/>ZYDIS_MACHINE_MODE_LONG_64<br/>ZYDIS_STACK_WIDTH_64"]
    PlatformCheck -->|"_WIN32"| Mode32["32-bit Mode<br/>ZYDIS_MACHINE_MODE_LEGACY_32<br/>ZYDIS_STACK_WIDTH_32"]
    
    Mode64 --> FormatterInit["ZydisFormatterInit()"]
    Mode32 --> FormatterInit
    
    FormatterInit --> Properties["Set Properties:<br/>FORCE_SIZE = true<br/>FORCE_SEGMENT = true"]
```

Sources: [deps/zydis_wrapper.h:21-25](), [deps/zydis_wrapper.cpp:55-73]()

## Instruction Disassembly Flow

The disassembly process follows a multi-stage pipeline that decodes raw bytes into structured instruction data:

```mermaid
sequenceDiagram
    participant CPU as "CPU Emulator"
    participant Wrapper as "Zydis Wrapper"
    participant Decoder as "ZydisDecoder"
    participant Formatter as "ZydisFormatter"
    
    CPU->>Wrapper: "Disassemble(addr, data, size)"
    Wrapper->>Decoder: "ZydisDecoderDecodeFull()"
    Decoder-->>Wrapper: "ZydisDecodedInstruction + operands"
    
    Wrapper->>Wrapper: "Process operands<br/>(rebase relative addresses)"
    
    Wrapper->>Formatter: "ZydisFormatterFormatInstruction()"
    Formatter-->>Wrapper: "Human-readable text"
    
    Wrapper->>Wrapper: "Set mSuccess = true"
    Wrapper-->>CPU: "Return success status"
```

### Operand Processing

During disassembly, the wrapper performs specialized operand processing to support emulation needs:

```mermaid
graph TD
    DecodeOps["Decode Operands"] --> CheckType{"Operand Type?"}
    
    CheckType -->|"IMMEDIATE + is_relative"| RebaseImm["Rebase Immediate<br/>ZydisCalcAbsoluteAddress()<br/>Set is_relative = false"]
    CheckType -->|"MEMORY + no base/index"| RebaseMem["Rebase Memory Displacement<br/>ZydisCalcAbsoluteAddress()"]
    CheckType -->|"Other"| NoProcess["No Processing"]
    
    RebaseImm --> Complete["Processing Complete"]
    RebaseMem --> Complete
    NoProcess --> Complete
```

Sources: [deps/zydis_wrapper.cpp:104-125]()

## Analysis Capabilities

### Branch Type Detection

The system classifies instructions into semantic branch categories for emulation control:

| Branch Type | Instructions | Semantic Meaning |
|-------------|--------------|------------------|
| `BTRet` | `ret`, `retf` | Function returns |
| `BTCall` | `call`, `callf` | Function calls |
| `BTCondJmp` | `jz`, `jne`, `jg`, etc. | Conditional jumps |
| `BTUncondJmp` | `jmp` | Unconditional jumps |
| `BTSyscall` | `syscall`, `sysenter` | System calls |
| `BTLoop` | `loop`, `loope`, `loopne` | Loop instructions |

```mermaid
graph TD
    IsBranchType["IsBranchType(bt)"] --> GetMnemonic["mInstr.info.mnemonic"]
    
    GetMnemonic --> ClassifyBranch{"Classify Instruction"}
    
    ClassifyBranch -->|"ZYDIS_MNEMONIC_RET"| RetType["BTRet or BTFarRet<br/>(check branch_type)"]
    ClassifyBranch -->|"ZYDIS_MNEMONIC_CALL"| CallType["BTCall or BTFarCall<br/>(check branch_type)"]
    ClassifyBranch -->|"ZYDIS_MNEMONIC_JZ/JNZ/etc"| CondJmpType["BTCondJmp"]
    ClassifyBranch -->|"ZYDIS_MNEMONIC_JMP"| UncondJmpType["BTUncondJmp or BTFarJmp<br/>(check branch_type)"]
    ClassifyBranch -->|"ZYDIS_MNEMONIC_SYSCALL"| SyscallType["BTSyscall"]
    
    RetType --> CheckMatch["(bt & ref) != 0"]
    CallType --> CheckMatch
    CondJmpType --> CheckMatch
    UncondJmpType --> CheckMatch
    SyscallType --> CheckMatch
```

Sources: [deps/zydis_wrapper.cpp:231-313](), [deps/zydis_wrapper.h:72-105]()

### NOP Detection

The system identifies various forms of no-operation instructions beyond basic `nop`:

```mermaid
graph TD
    IsNop["IsNop()"] --> CheckMnemonic{"Instruction Mnemonic"}
    
    CheckMnemonic -->|"NOP/PAUSE/FNOP"| TrueNop["Return true<br/>(True NOPs)"]
    CheckMnemonic -->|"MOV/CMOV variants"| CheckMovNop["Check if mov reg, reg<br/>with same register"]
    CheckMnemonic -->|"LEA"| CheckLeaNop["Check if lea reg, [reg + 0]<br/>with same register"]
    CheckMnemonic -->|"Jump Instructions"| CheckJumpNop["Check if jump to next instruction"]
    
    CheckMovNop --> SafeRegCheck["IsSafeNopRegOp()<br/>(32-bit regs clear high bits)"]
    CheckLeaNop --> SafeRegCheck
    CheckJumpNop --> NextInstrCheck["Check if target == current + size"]
    
    SafeRegCheck --> ReturnResult["Return analysis result"]
    NextInstrCheck --> ReturnResult
```

Sources: [deps/zydis_wrapper.cpp:418-500](), [deps/zydis_wrapper.cpp:387-416]()

## Integration Points

### CPU Emulator Integration

The disassembly system integrates with the CPU emulation engine through well-defined interfaces:

```mermaid
graph LR
    subgraph "CPU Emulator"
        EmulationLoop["Emulation Loop"]
        InstrFetch["Instruction Fetch"]
        DecisionLogic["Branch Decision Logic"]
    end
    
    subgraph "Disassembly System"
        ZydisWrapper["Zydis Wrapper"]
        BranchAnalysis["Branch Analysis"]
        OperandAnalysis["Operand Analysis"]
    end
    
    InstrFetch --> ZydisWrapper
    ZydisWrapper --> OperandAnalysis
    OperandAnalysis --> EmulationLoop
    
    DecisionLogic --> BranchAnalysis
    BranchAnalysis --> DecisionLogic
    
    ZydisWrapper -.-> DecodedInstr["ZydisDisassembledInstruction<br/>Shared Data Structure"]
    EmulationLoop -.-> DecodedInstr
```

### Static Library Distribution

The system is distributed as static libraries for different build configurations:

| Library | Configuration | Usage |
|---------|---------------|-------|
| `zydis_wrapper.lib` | Release build | Production emulation |
| `zydis_wrapper_d.lib` | Debug build | Development and debugging |

Sources: [libs/zydis_wrapper.lib:1-2](), [libs/zydis_wrapper_d.lib:1-2](), [deps/zydis_wrapper.h:3-9]()

The preprocessor definitions `ZYCORE_STATIC_BUILD` and `ZYDIS_STATIC_BUILD` ensure static linking of the Zydis dependencies, avoiding runtime DLL dependencies in the emulator.

Sources: [deps/zydis_wrapper.h:3-9](), [deps/zydis_wrapper.cpp:1-8]()

---

# Page: Low-Level CPU Access

# Low-Level CPU Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asm_function.asm](asm_function.asm)

</details>



## Purpose and Scope

This document covers the assembly-level CPU access functions that provide direct hardware instruction wrappers for EmuDbg. These functions enable the CPU emulation engine to access native CPU capabilities that cannot be directly called from C++ code, specifically the `RDTSC` and `XGETBV` instructions.

For information about the broader CPU emulation system that uses these functions, see [CPU Emulation Engine](#2.1). For debugging and analysis features built on top of these capabilities, see [Memory Analysis and Monitoring](#3.4).

## Assembly Function Overview

EmuDbg implements two critical low-level CPU access functions in x64 assembly to provide direct hardware instruction access:

| Function | Purpose | Return Type | Parameters |
|----------|---------|-------------|------------|
| `rdtsc_asm` | Read time-stamp counter | `uint64_t` | None |
| `xgetbv_asm` | Get extended control register | `uint64_t` | `uint32_t ecx` |

These functions serve as thin wrappers around privileged or specialized CPU instructions that require assembly implementation for proper execution and return value handling.

**Assembly Function Architecture**
```mermaid
graph TB
    subgraph "CPU Emulation Engine"
        EMULATOR["CPU.hpp Core"]
        TIMING["Timing Analysis"]
        XSTATE["Extended State Management"]
    end
    
    subgraph "Low-Level CPU Access (asm_function.asm)"
        RDTSC_ASM["rdtsc_asm()"]
        XGETBV_ASM["xgetbv_asm(uint32_t ecx)"]
    end
    
    subgraph "Hardware Instructions"
        RDTSC_HW["RDTSC Instruction"]
        XGETBV_HW["XGETBV Instruction"]
    end
    
    EMULATOR --> RDTSC_ASM
    EMULATOR --> XGETBV_ASM
    TIMING --> RDTSC_ASM
    XSTATE --> XGETBV_ASM
    
    RDTSC_ASM --> RDTSC_HW
    XGETBV_ASM --> XGETBV_HW
```

Sources: [asm_function.asm:1-35]()

## RDTSC Implementation

The `rdtsc_asm` function provides access to the processor's time-stamp counter through the `RDTSC` instruction. This function returns a 64-bit timestamp representing the number of processor cycles since reset.

**Implementation Details**

The function executes the `RDTSC` instruction and properly combines the 32-bit register outputs into a 64-bit return value:

- `RDTSC` instruction outputs to `EDX:EAX` (high:low 32-bit values)
- The function shifts `RDX` left by 32 bits to position it as the high dword
- Combines the results using `OR` to create the final 64-bit timestamp in `RAX`

**RDTSC Assembly Flow**
```mermaid
graph LR
    START["rdtsc_asm PROC"] --> RDTSC["rdtsc instruction"]
    RDTSC --> SHIFT["shl rdx, 32"]
    SHIFT --> COMBINE["or rax, rdx"]
    COMBINE --> RETURN["ret (64-bit timestamp in rax)"]
    
    subgraph "Register State"
        EDX_EAX["EDX:EAX (32:32 bits)"]
        RDX_RAX["RDX:RAX (64-bit combined)"]
    end
    
    RDTSC --> EDX_EAX
    SHIFT --> RDX_RAX
```

Sources: [asm_function.asm:19-28]()

## XGETBV Implementation

The `xgetbv_asm` function provides access to extended control registers through the `XGETBV` instruction. This function reads the contents of an extended control register specified by the `ECX` parameter.

**Implementation Details**

The function takes a single `uint32_t` parameter in the `ECX` register and returns a 64-bit value:

- Input: `ECX` register contains the extended control register index
- `XGETBV` instruction reads the specified extended control register
- Output is returned in `EDX:EAX` format (similar to `RDTSC`)
- The function performs the same 64-bit combination logic as `rdtsc_asm`

**XGETBV Parameter Handling**
```mermaid
graph TB
    CALL["Function Call: xgetbv_asm(uint32_t ecx)"] --> ECX_INPUT["ECX register (parameter)"]
    ECX_INPUT --> XGETBV_EXEC["xgetbv instruction"]
    XGETBV_EXEC --> EDX_EAX_OUT["EDX:EAX output"]
    EDX_EAX_OUT --> SHIFT_OP["shl rdx, 32"]
    SHIFT_OP --> OR_OP["or rax, rdx"]
    OR_OP --> RESULT["64-bit result in RAX"]
```

Sources: [asm_function.asm:5-17]()

## Assembly Function Integration

Both assembly functions follow the Microsoft x64 calling convention and are declared as `PUBLIC` symbols for external linkage with the C++ codebase. The functions are designed to be called directly from the CPU emulation engine when native CPU instruction access is required.

**Function Linkage and Calling Convention**
```mermaid
graph TB
    subgraph "C++ Integration"
        EXTERN_DECL["extern declarations"]
        CPP_CALLS["C++ function calls"]
    end
    
    subgraph "Assembly Module (asm_function.asm)"
        PUBLIC_RDTSC["PUBLIC rdtsc_asm"]
        PUBLIC_XGETBV["PUBLIC xgetbv_asm"]
        PROC_RDTSC["rdtsc_asm PROC"]
        PROC_XGETBV["xgetbv_asm PROC"]
    end
    
    subgraph "Linker Integration"
        SYMBOL_TABLE["Symbol Table"]
        OBJECT_FILE["asm_function.obj"]
    end
    
    EXTERN_DECL --> CPP_CALLS
    CPP_CALLS --> SYMBOL_TABLE
    
    PUBLIC_RDTSC --> PROC_RDTSC
    PUBLIC_XGETBV --> PROC_XGETBV
    PROC_RDTSC --> OBJECT_FILE
    PROC_XGETBV --> OBJECT_FILE
    OBJECT_FILE --> SYMBOL_TABLE
```

The assembly file structure follows standard MASM syntax with proper procedure definitions and the `.code` section for executable code placement.

Sources: [asm_function.asm:1-4](), [asm_function.asm:32-35]()

---

# Page: Debugging and Anti-Debugging Features

# Debugging and Anti-Debugging Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CPU.hpp](CPU.hpp)
- [emudbg.cpp](emudbg.cpp)

</details>



This document covers EmuDbg's debugging capabilities and anti-debugging evasion techniques. These features enable stealthy analysis of target processes while providing comprehensive breakpoint management and hardware-level debugging support.

For information about the core CPU emulation engine that enables these debugging features, see [2.1](#2.1). For details about memory analysis capabilities, see [3.4](#3.4).

## Breakpoint Management System

EmuDbg implements a sophisticated breakpoint system supporting three distinct breakpoint types: software breakpoints using INT3 instructions, hardware breakpoints using debug registers, and execution guard breakpoints using memory protection.

```mermaid
graph TB
    subgraph "Breakpoint Types"
        SW["`BreakpointType::Software`"]
        HW["`BreakpointType::Hardware`"] 
        EG["`BreakpointType::ExecGuard`"]
    end
    
    subgraph "Software Breakpoint Implementation"
        SB["`SetBreakpoint()`"]
        RB["`RemoveBreakpoint()`"]
        INT3["`0xCC INT3 instruction`"]
        BI["`BreakpointInfo struct`"]
    end
    
    subgraph "Hardware Breakpoint Implementation"
        SHA["`SetHardwareBreakpointAuto()`"]
        RHA["`RemoveHardwareBreakpointByAddress()`"]
        DR["Debug Registers DR0-DR3"]
        DR7["DR7 Control Register"]
    end
    
    subgraph "Execution Guard Implementation"
        REX["`RemoveExecutionEx()`"]
        AEX["`AddExecutionEx()`"]
        MP["Memory Protection"]
        AV["Access Violation Handler"]
    end
    
    SW --> SB
    SW --> RB
    SB --> INT3
    SB --> BI
    
    HW --> SHA
    HW --> RHA
    SHA --> DR
    SHA --> DR7
    
    EG --> REX
    EG --> AEX
    EG --> MP
    MP --> AV
```

Sources: [CPU.hpp:235-246](), [CPU.hpp:1477-1546](), [CPU.hpp:1548-1598](), [emudbg.cpp:44-54]()

The `BreakpointInfo` structure tracks essential breakpoint metadata including the original byte value and remaining hit count. Software breakpoints operate by replacing target instructions with INT3 (0xCC) opcodes, while hardware breakpoints utilize the CPU's four debug registers (DR0-DR3) controlled through DR7.

| Breakpoint Type | Implementation | Advantages | Limitations |
|---|---|---|---|
| Software | INT3 instruction replacement | Unlimited quantity | Detectable, modifies target code |
| Hardware | CPU debug registers | Undetectable, no code modification | Limited to 4 breakpoints |
| Execution Guard | Memory protection removal | Covers entire memory regions | Performance overhead |

## Stealth Mode and Anti-Debugging Evasion

EmuDbg's stealth mode implements comprehensive anti-debugging evasion by manipulating process structures and patching detection APIs. The system targets common debugging detection techniques used by malware and protected software.

```mermaid
graph LR
    subgraph "Stealth Mode Components"
        ESM["`EnableStealthMode()`"]
        PCRDP["`Patch_CheckRemoteDebuggerPresent()`"]
        PEB_PATCH["PEB Structure Manipulation"]
    end
    
    subgraph "PEB Modifications"
        BD["BeingDebugged flag (PEB+0x2)"]
        NGF["NtGlobalFlag (PEB+0xBC)"]
        HF["HeapFlags (ProcessHeap+0x70)"]
        HFF["HeapForceFlags (ProcessHeap+0x74)"]
    end
    
    subgraph "API Patching"
        KBASE["`kernelBase_address`"]
        PATCH_FUNC["`PatchKernelBaseFunction()`"]
        XOR_RET["xor rax, rax; ret patch"]
    end
    
    ESM --> BD
    ESM --> NGF
    ESM --> HF
    ESM --> HFF
    
    PCRDP --> KBASE
    PCRDP --> PATCH_FUNC
    PATCH_FUNC --> XOR_RET
```

Sources: [CPU.hpp:1741-1780](), [CPU.hpp:1808-1817](), [CPU.hpp:1784-1806](), [emudbg.cpp:214-221](), [emudbg.cpp:335-337]()

The stealth mode operates by clearing the `BeingDebugged` flag at PEB+0x2, zeroing the `NtGlobalFlag` at PEB+0xBC, and manipulating heap flags. Additionally, it patches `CheckRemoteDebuggerPresent` by replacing the function body with `xor rax, rax; ret` to always return false.

## Hardware Emulation for Anti-Debugging Bypass

EmuDbg emulates hardware instructions commonly used for debugging detection, providing controlled responses that bypass anti-debugging checks while maintaining execution flow integrity.

```mermaid
graph TB
    subgraph "Emulated Instructions"
        CPUID["`emulate_cpuid()`"]
        RDTSC["`emulate_rdtsc()`"] 
        XGETBV["`emulate_xgetbv()`"]
        RCPSS["`emulate_rcpss()`"]
        CMPXCHG["`emulate_cmpxchg()`"]
    end
    
    subgraph "Hardware Access Functions"
        RDTSC_ASM["`rdtsc_asm()`"]
        XGETBV_ASM["`xgetbv_asm()`"]
        MXCSR["`read_mxcsr_asm()`"]
        FNSTCW["`fnstcw_asm()`"]
        GDTR["`ReadGDTR()`"]
    end
    
    subgraph "Anti-Debug Applications"
        TIME_CHECK["Timing Attack Detection"]
        FEATURE_CHECK["CPU Feature Detection"]
        DEBUG_REG["Debug Register Access"]
        KUSER["KUSER_SHARED_DATA Access"]
    end
    
    CPUID --> FEATURE_CHECK
    RDTSC --> TIME_CHECK
    RDTSC --> RDTSC_ASM
    XGETBV --> XGETBV_ASM
    XGETBV --> FEATURE_CHECK
    CMPXCHG --> DEBUG_REG
    
    CPUID --> KUSER
    RDTSC --> KUSER
```

Sources: [CPU.hpp:229-234](), [CPU.hpp:1864](), [CPU.hpp:1875](), [CPU.hpp:1968](), [CPU.hpp:1974](), [CPU.hpp:1877]()

The hardware emulation system intercepts instructions like `CPUID`, `RDTSC`, and `XGETBV` that malware often uses for environment detection. The emulated responses are carefully crafted to appear legitimate while preventing detection of the debugging environment.

## Debug Event Handling Architecture

The debug event handling system processes various exception types and manages the transition between native execution and emulation. This hybrid approach enables precise control over execution flow while maintaining performance.

```mermaid
graph TD
    subgraph "Debug Event Loop"
        WDE["`WaitForDebugEvent()`"]
        DBG_EVENT["DEBUG_EVENT structure"]
        CONT["`ContinueDebugEvent()`"]
    end
    
    subgraph "Exception Types"
        BP["`EXCEPTION_BREAKPOINT`"]
        SS["`EXCEPTION_SINGLE_STEP`"] 
        AV["`EXCEPTION_ACCESS_VIOLATION`"]
        II["`EXCEPTION_ILLEGAL_INSTRUCTION`"]
    end
    
    subgraph "Breakpoint Handling"
        SW_HANDLE["Software Breakpoint Handler"]
        HW_HANDLE["Hardware Breakpoint Handler"]
        EG_HANDLE["Execution Guard Handler"]
    end
    
    subgraph "CPU Management"
        CPU_MAP["`cpuThreads` map"]
        UPDATE["`UpdateRegistersFromContext()`"]
        EMULATE["`start_emulation()`"]
        APPLY["`ApplyRegistersToContext()`"]
    end
    
    WDE --> DBG_EVENT
    DBG_EVENT --> BP
    DBG_EVENT --> SS
    DBG_EVENT --> AV
    
    BP --> SW_HANDLE
    SS --> HW_HANDLE
    AV --> EG_HANDLE
    
    SW_HANDLE --> CPU_MAP
    HW_HANDLE --> CPU_MAP
    EG_HANDLE --> CPU_MAP
    
    CPU_MAP --> UPDATE
    UPDATE --> EMULATE
    EMULATE --> APPLY
    APPLY --> CONT
```

Sources: [emudbg.cpp:132-765](), [emudbg.cpp:582-642](), [emudbg.cpp:647-678](), [emudbg.cpp:680-703]()

The event handling architecture maintains a `cpuThreads` map associating thread IDs with CPU emulation objects. Each debug event triggers appropriate handler logic that updates register state, performs emulation, and applies results back to the target process context.

## Hardware Debugging Register Management

EmuDbg provides direct control over CPU debug registers, enabling sophisticated breakpoint management that operates at the hardware level without modifying target process memory.

```mermaid
graph LR
    subgraph "Debug Register Layout"
        DR0["DR0: Address 1"]
        DR1["DR1: Address 2"] 
        DR2["DR2: Address 3"]
        DR3["DR3: Address 4"]
        DR7["DR7: Control Register"]
    end
    
    subgraph "Control Functions"
        SET["`SetHardwareBreakpointAuto()`"]
        REMOVE["`RemoveHardwareBreakpointByAddress()`"]
        GETCTX["`GetThreadContext()`"]
        SETCTX["`SetThreadContext()`"]
    end
    
    subgraph "DR7 Configuration"
        LE["Local Enable bits (L0-L3)"]
        LEN["Length bits (LEN0-LEN3)"]
        RW["R/W bits (RW0-RW3)"]
    end
    
    SET --> GETCTX
    SET --> DR0
    SET --> DR1
    SET --> DR2
    SET --> DR3
    SET --> DR7
    SET --> SETCTX
    
    DR7 --> LE
    DR7 --> LEN
    DR7 --> RW
    
    REMOVE --> GETCTX
    REMOVE --> SETCTX
```

Sources: [CPU.hpp:1477-1513](), [CPU.hpp:1514-1546]()

The hardware breakpoint system automatically manages debug register allocation, searching for available slots among DR0-DR3 and configuring DR7 control bits appropriately. Each breakpoint is configured for execution breaks (RW=00) with single-byte length (LEN=00) and local enable flags set.

## Configuration and Runtime Control

EmuDbg provides extensive configuration options for debugging behavior through preprocessor flags and runtime command-line arguments, enabling customization for different analysis scenarios.

| Configuration Flag | Purpose | Default | Impact |
|---|---|---|---|
| `Stealth_Mode_ENABLED` | Enable anti-debugging evasion | 1 | Patches PEB and APIs |
| `DB_ENABLED` | Enable real CPU comparison | 0 | Performance validation |
| `AUTO_PATCH_HW` | Automatic hardware check patching | 0 | File modification |
| `analyze_ENABLED` | Comprehensive logging | 1 | Detailed analysis output |
| `Multithread_the_MultiThread` | Multi-threaded emulation | 0 | Concurrent processing |

Sources: [CPU.hpp:40-55](), [emudbg.cpp:8-75]()

The runtime configuration supports breakpoint type selection via `-b` parameter, target module specification with `-m`, and RVA targeting through `-r`. The system adapts its debugging strategy based on these parameters while maintaining consistent emulation behavior across different configurations.

---

# Page: Memory Analysis and Monitoring

# Memory Analysis and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CPU.hpp](CPU.hpp)

</details>



This document covers EmuDbg's comprehensive memory analysis and monitoring capabilities, including system structure analysis, memory access pattern detection, and memory protection mechanisms. These features enable detailed analysis of target process memory usage, Windows system structures, and dynamic memory behavior during emulation.

For information about the core CPU emulation that drives memory operations, see [2.1](#2.1). For debugging and anti-debugging features that interact with memory protection, see [3.3](#3.3).

## System Structure Analysis

EmuDbg provides detailed analysis of key Windows system structures including the Thread Environment Block (TEB), Process Environment Block (PEB), and kernel user shared data (KUSER_SHARED_DATA). This analysis helps identify when target processes access critical system information.

### KUSER_SHARED_DATA Monitoring

The system monitors access to the kernel user shared data structure at address `0x7FFE0000`, which contains system-wide information accessible to user mode processes.

```mermaid
graph TD
    A["ReadMemory()"] --> B{"Address in KUSER range?"}
    B -->|Yes| C["get_kuser_field_name()"]
    C --> D["OffsetName mapping"]
    D --> E["Field identification"]
    E --> F["LOG_analyze output"]
    B -->|No| G["Standard memory read"]
    
    H["KUSER_SHARED_DATA struct"] --> I["435+ field definitions"]
    I --> J["FIELD_INFO macro mappings"]
    J --> D
```

**KUSER_SHARED_DATA Field Monitoring**

The system maintains a comprehensive mapping of KUSER_SHARED_DATA fields through the `kuser_offsets` array, enabling precise identification of accessed system information:

| Field Category | Examples | Purpose |
|----------------|----------|---------|
| Time/Clock | `SystemTime`, `InterruptTime`, `QpcFrequency` | System timing access |
| System Info | `NtBuildNumber`, `NtMajorVersion`, `ProcessorFeatures` | OS version detection |
| Security | `KdDebuggerEnabled`, `SharedDataFlags` | Anti-debugging checks |
| Hardware | `ActiveProcessorCount`, `NumberOfPhysicalPages` | System resource info |

Sources: [CPU.hpp:295-518]()

### TEB and PEB Analysis

EmuDbg provides detailed monitoring of Thread Environment Block and Process Environment Block access patterns, critical for understanding process behavior and anti-debugging techniques.

```mermaid
graph LR
    A["Memory Access"] --> B{"TEB Range?"}
    B -->|Yes| C["Teb64FieldMapper"]
    C --> D["TEB field identification"]
    
    A --> E{"PEB Range?"}
    E -->|Yes| F["PebFieldMapper"]
    F --> G["PEB field identification"]
    
    A --> H{"PEB LDR Range?"}
    H -->|Yes| I["PebLdrFieldMapper"]
    I --> J["LDR field identification"]
    
    K["g_regs.gs_base"] --> L["TEB base address"]
    M["g_regs.peb_address"] --> N["PEB base address"] 
    O["g_regs.peb_ldr"] --> P["PEB LDR address"]
```

**Structure Field Mappers**

The system uses specialized field mappers to identify specific structure members being accessed:

- `Teb64FieldMapper`: Maps 80+ TEB fields including `ProcessEnvironmentBlock`, `LastErrorValue`, `ThreadLocalStoragePointer`
- `PebFieldMapper`: Maps PEB fields like `BeingDebugged`, `Ldr`, `ProcessParameters`
- `PebLdrFieldMapper`: Maps PEB_LDR_DATA fields for module enumeration detection

Sources: [CPU.hpp:1026-1261]()

## Memory Access Pattern Detection

The system provides comprehensive monitoring of memory access patterns to detect various behaviors including executable memory access, system module interaction, and function resolution.

### Access Pattern Categories

```mermaid
flowchart TD
    A["Memory Access Event"] --> B["Address Classification"]
    
    B --> C["IsInEmulationRange()"]
    C -->|True| D["Executable Memory Access"]
    
    B --> E["IsInSystemRange()"]
    E -->|True| F["System Module Access"]
    
    B --> G["GetExportedFunctionNameByAddress()"]
    G --> H["Function Resolution"]
    
    B --> I["KUSER_SHARED_DATA range"]
    I --> J["System Information Access"]
    
    D --> K["LOG_analyze BRIGHT_BLACK/GREEN"]
    F --> L["LOG_analyze BRIGHT_CYAN"]
    H --> M["LOG_analyze BRIGHT_BLACK"]
    J --> N["LOG_analyze YELLOW"]
```

**System Module Detection**

When `FUll_user_MODE` is enabled, the system maintains ranges and names of system modules:

- `system_modules_ranges`: Address ranges for system DLLs
- `system_modules_names`: Corresponding module names
- `GetSystemModuleNameFromAddress()`: Maps addresses to module names

Sources: [CPU.hpp:247-258](), [CPU.hpp:1647-1655]()

### RVA Collection and Analysis

The system can collect Relative Virtual Addresses (RVAs) of significant operations for later analysis when `Save_Rva` is enabled.

```mermaid
graph TD
    A["Instruction Execution"] --> B{"Save_Rva enabled?"}
    B -->|Yes| C["addRVA()"]
    C --> D["RVA type classification"]
    
    D --> E["RVAType::CPUID"]
    D --> F["RVAType::KUSER_SHARED_DATA"]
    D --> G["RVAType::SYSCALL"]
    D --> H["RVAType::NTDLL"]
    D --> I["RVAType::XGETBV"]
    D --> J["RVAType::RCPSS"]
    D --> K["RVAType::CMPXCHG"]
    
    C --> L["RVAEntry creation"]
    L --> M["File persistence"]
    M --> N["rva_list.txt"]
```

**RVA Entry Structure**

Each collected RVA contains:
- `rva`: Relative virtual address
- `size`: Operation size
- `type`: Classification of the operation
- Serialization methods for persistence

Sources: [CPU.hpp:57-134]()

## Memory Protection and Access Control

EmuDbg implements sophisticated memory protection mechanisms for both analysis and emulation control.

### Memory Access Implementation

```mermaid
graph TD
    A["ReadMemory/WriteMemory"] --> B{"Initial access attempt"}
    B -->|Success| C["Operation complete"]
    B -->|Fail| D{"Error type?"}
    
    D -->|"ERROR_PARTIAL_COPY"| E["VirtualQueryEx"]
    D -->|"ERROR_NOACCESS"| E
    
    E --> F{"Memory committed?"}
    F -->|No| G["VirtualAllocEx MEM_COMMIT"]
    F -->|Yes| H["VirtualProtectEx PAGE_READWRITE"]
    
    G --> H
    H --> I["Retry operation"]
    I --> J["Restore protection"]
    
    K["AccessEffectiveMemory"] --> L["Address calculation"]
    L --> M["Segment handling"]
    M --> N["Memory operation"]
```

**Protection Mechanisms**

The system provides several protection and access utilities:

- `RemoveExecutionEx()`: Removes execute permissions
- `AddExecutionEx()`: Restores execute permissions  
- `VirtualProtectEx()`: Changes memory protection
- `VirtualAllocEx()`: Allocates/commits memory

Sources: [CPU.hpp:1548-1567](), [CPU.hpp:3431-3579]()

### Effective Address Calculation

The system handles complex x86-64 addressing modes including segment overrides and RIP-relative addressing:

```mermaid
flowchart LR
    A["Memory Operand"] --> B["Base Register"]
    A --> C["Index Register"] 
    A --> D["Scale Factor"]
    A --> E["Displacement"]
    A --> F["Segment Override"]
    
    B --> G["Address Calculation"]
    C --> H["Index * Scale"]
    H --> G
    D --> H
    E --> G
    
    F --> I{"Segment Type"}
    I -->|FS| J["+ fs_base"]
    I -->|GS| K["+ gs_base"] 
    I -->|Default| L["No offset"]
    
    J --> G
    K --> G
    L --> G
    
    G --> M["Final Address"]
```

**Special Address Handling**

- RIP-relative: `address = rip + instruction_length + displacement`
- Segment-based: Add segment base for FS/GS overrides
- Absolute: Direct displacement value when no base/index

Sources: [CPU.hpp:3587-3811]()

## Analysis Output and Logging

The system provides detailed logging of memory operations with color-coded output for different access types.

### Memory Analysis Logging

```mermaid
graph LR
    A["Memory Access"] --> B["LOG_analyze macro"]
    B --> C{"Access Type"}
    
    C -->|KUSER_SHARED_DATA| D["YELLOW output"]
    C -->|TEB| E["MAGENTA output"]
    C -->|PEB| F["CYAN output"]
    C -->|LDR| G["GREEN output"]
    C -->|NTDLL| H["BRIGHT_BLUE output"]
    C -->|Executable| I["BRIGHT_BLACK/GREEN output"]
    C -->|System DLL| J["BRIGHT_CYAN output"]
    
    K["SetConsoleColor()"] --> L["Console formatting"]
    B --> K
```

**Analysis Output Format**

Each memory access produces structured output including:
- Operation type and target structure
- Field name resolution for known structures
- Source instruction address (RIP)
- Access classification and context

The logging system uses the `analyze_ENABLED` flag to control detailed analysis output versus basic operation logging.

Sources: [CPU.hpp:1291-1299](), [CPU.hpp:3307-3424]()

---

# Page: Development and Build

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)

</details>



This document provides essential information for developers working on EmuDbg, covering the build system configuration, project structure, and development environment setup. It focuses on the technical aspects of building and maintaining the EmuDbg codebase.

For detailed information about the build system implementation, see [Build System](#4.1). For project configuration and development environment setup, see [Project Configuration](#4.2). For information about the overall architecture and how components integrate, see [Core Architecture](#2).

## Development Environment Overview

EmuDbg is designed as a Windows-native application that requires a multi-language build environment supporting C++, assembly language, and external library integration. The project uses CMake as its primary build system with MSVC as the target compiler.

### Multi-Language Architecture

The EmuDbg project integrates three different language components:

| Language | Purpose | Key Files |
|----------|---------|-----------|
| C++ | Main application logic and CPU emulation | `emudbg.cpp`, `CPU.hpp` |
| Assembly (ASM_MASM) | Low-level CPU instruction access | `asm_function.asm` |
| External Libraries | Disassembly engine | `zydis_wrapper.lib` |

**CMake Build System Architecture**

```mermaid
graph TD
    subgraph "Source_Components"
        EMUDBG_CPP["emudbg.cpp"]
        CPU_HPP["CPU.hpp"]
        ASM_FUNCTION["asm_function.asm"]
    end
    
    subgraph "CMake_Configuration"
        CMAKE_LISTS["CMakeLists.txt<br/>project(emudbg)"]
        CMAKE_PRESETS["CMakePresets.json<br/>windows-base preset"]
        ADD_EXECUTABLE["add_executable(emudbg)"]
        SET_SOURCE_PROPS["set_source_files_properties"]
    end
    
    subgraph "External_Libraries"
        ZYDIS_WRAPPER_LIB["libs/zydis_wrapper.lib"]
        ZYDIS_WRAPPER_D_LIB["libs/zydis_wrapper_d.lib"]
        TARGET_LINK_LIBS["target_link_libraries"]
    end
    
    subgraph "Compiler_Toolchain"
        CL_EXE["cl.exe compiler"]
        ASM_MASM_LANG["ASM_MASM language"]
        NINJA_GENERATOR["Ninja generator"]
    end
    
    subgraph "Build_Output"
        EMUDBG_EXE["emudbg.exe target"]
    end
    
    EMUDBG_CPP --> ADD_EXECUTABLE
    CPU_HPP --> ADD_EXECUTABLE
    ASM_FUNCTION --> SET_SOURCE_PROPS
    SET_SOURCE_PROPS --> ADD_EXECUTABLE
    
    CMAKE_LISTS --> ADD_EXECUTABLE
    CMAKE_PRESETS --> NINJA_GENERATOR
    CMAKE_LISTS --> TARGET_LINK_LIBS
    
    ZYDIS_WRAPPER_LIB --> TARGET_LINK_LIBS
    ZYDIS_WRAPPER_D_LIB --> TARGET_LINK_LIBS
    TARGET_LINK_LIBS --> EMUDBG_EXE
    
    ADD_EXECUTABLE --> CL_EXE
    SET_SOURCE_PROPS --> ASM_MASM_LANG
    NINJA_GENERATOR --> EMUDBG_EXE
    CL_EXE --> EMUDBG_EXE
    ASM_MASM_LANG --> EMUDBG_EXE
```

Sources: [CMakeLists.txt:1-29](), [CMakePresets.json:1-61]()

## Build Configuration System

The project uses CMake with predefined presets to support multiple target architectures and build configurations. The build system is configured to handle the complexity of linking assembly code with C++ and external static libraries.

### Core Build Settings

The main build configuration in [CMakeLists.txt:1-21]() establishes several key requirements:

- **CMake Version**: Minimum 3.8, with enhanced features available for 3.12+
- **Languages**: `C CXX ASM_MASM` for multi-language support
- **C++ Standard**: C++17 baseline, upgrades to C++20 when available
- **Compiler**: MSVC (`cl.exe`) for Windows native compilation

### Assembly Integration

The project requires special CMake configuration for assembly language files due to MSVC's `ASM_MASM` language requirements:

**Assembly File Processing Flow**

```mermaid
graph TB
    subgraph "CMake_Detection"
        MSVC_CONDITIONAL["if(MSVC)"]
        ASM_FILE_INPUT["asm_function.asm"]
    end
    
    subgraph "Property_Configuration"
        SET_SOURCE_FILES["set_source_files_properties()"]
        PROPERTIES_LANG["PROPERTIES LANGUAGE"]
        ASM_MASM_VALUE["ASM_MASM"]
    end
    
    subgraph "Target_Integration"
        ADD_EXECUTABLE_CMD["add_executable(emudbg)"]
        SOURCE_LIST["emudbg.cpp CPU.hpp asm_function.asm"]
    end
    
    subgraph "Compilation_Output"
        MSVC_ASSEMBLER["ml64.exe/ml.exe assembler"]
        OBJECT_FILE["asm_function.obj"]
        LINKED_EXECUTABLE["emudbg.exe"]
    end
    
    ASM_FILE_INPUT --> MSVC_CONDITIONAL
    MSVC_CONDITIONAL --> SET_SOURCE_FILES
    SET_SOURCE_FILES --> PROPERTIES_LANG
    PROPERTIES_LANG --> ASM_MASM_VALUE
    
    ASM_FILE_INPUT --> SOURCE_LIST
    SOURCE_LIST --> ADD_EXECUTABLE_CMD
    ASM_MASM_VALUE --> MSVC_ASSEMBLER
    MSVC_ASSEMBLER --> OBJECT_FILE
    OBJECT_FILE --> LINKED_EXECUTABLE
    ADD_EXECUTABLE_CMD --> LINKED_EXECUTABLE
```

The configuration at [CMakeLists.txt:7-8]() ensures that `asm_function.asm` is processed by the Microsoft Macro Assembler (`ml64.exe` for x64 or `ml.exe` for x86) rather than being treated as a generic source file.

Sources: [CMakeLists.txt:6-17]()

### Build Presets and Configurations

The [CMakePresets.json:1-61]() file defines four standard build configurations:

| Preset Name | Architecture | Build Type | Display Name |
|-------------|-------------|------------|--------------|
| `x64-debug` | x64 | Debug | "x64 Debug" |
| `x64-release` | x64 | Release | "x64 Release" |
| `x86-debug` | x86 | Debug | "x86 Debug" |
| `x86-release` | x86 | Release | "x86 Release" |

All presets inherit from the `windows-base` configuration which establishes:
- **Generator**: Ninja for fast builds
- **Compiler**: `cl.exe` for both C and C++
- **Platform**: Windows-only conditional compilation
- **Output Directories**: Organized under `out/build/` and `out/install/`

## Dependency Management

EmuDbg relies on external dependencies that must be properly integrated into the build process. The primary external dependency is the Zydis disassembly library.

### Static Library Linking

The project uses configuration-specific static library linking for the Zydis disassembler wrapper:

**Conditional Library Linking Architecture**

```mermaid
graph TB
    subgraph "Library_Selection"
        CMAKE_CONFIG["CMAKE_BUILD_TYPE"]
        DEBUG_CONFIG["Debug Configuration"]
        RELEASE_CONFIG["Release Configuration"]
    end
    
    subgraph "Static_Libraries"
        ZYDIS_WRAPPER_D["libs/zydis_wrapper_d.lib"]
        ZYDIS_WRAPPER["libs/zydis_wrapper.lib"]
        CMAKE_SOURCE_DIR_VAR["${CMAKE_SOURCE_DIR}"]
    end
    
    subgraph "CMake_Linking"
        TARGET_LINK_LIBRARIES_CMD["target_link_libraries(emudbg PRIVATE)"]
        CONFIG_DEBUG_EXPR["$<$<CONFIG:Debug>:...>"]
        CONFIG_RELEASE_EXPR["$<$<CONFIG:Release>:...>"]
    end
    
    subgraph "Final_Binary"
        EMUDBG_TARGET["emudbg executable"]
        EMBEDDED_SYMBOLS["Embedded Zydis symbols"]
    end
    
    CMAKE_CONFIG --> DEBUG_CONFIG
    CMAKE_CONFIG --> RELEASE_CONFIG
    
    DEBUG_CONFIG --> CONFIG_DEBUG_EXPR
    RELEASE_CONFIG --> CONFIG_RELEASE_EXPR
    
    CMAKE_SOURCE_DIR_VAR --> ZYDIS_WRAPPER_D
    CMAKE_SOURCE_DIR_VAR --> ZYDIS_WRAPPER
    
    ZYDIS_WRAPPER_D --> CONFIG_DEBUG_EXPR
    ZYDIS_WRAPPER --> CONFIG_RELEASE_EXPR
    
    CONFIG_DEBUG_EXPR --> TARGET_LINK_LIBRARIES_CMD
    CONFIG_RELEASE_EXPR --> TARGET_LINK_LIBRARIES_CMD
    
    TARGET_LINK_LIBRARIES_CMD --> EMUDBG_TARGET
    TARGET_LINK_LIBRARIES_CMD --> EMBEDDED_SYMBOLS
```

The generator expression syntax at [CMakeLists.txt:25-28]() provides configuration-specific library selection:
- **Debug builds**: Links `zydis_wrapper_d.lib` with debug symbols
- **Release builds**: Links optimized `zydis_wrapper.lib` 

The `PRIVATE` linkage ensures Zydis symbols are embedded in `emudbg.exe` without exposing the interface to downstream consumers.

Sources: [CMakeLists.txt:25-28]()

## Development Workflow

### Build Process Steps

1. **Environment Setup**: Ensure MSVC and CMake are available
2. **Configuration**: Choose appropriate preset from [CMakePresets.json:21-59]()
3. **Generation**: CMake generates Ninja build files
4. **Compilation**: Multi-language compilation process
5. **Linking**: Static library integration and executable creation

### Output Structure

The build system organizes outputs in a structured hierarchy:

```
out/
├── build/
│   ├── x64-debug/
│   ├── x64-release/
│   ├── x86-debug/
│   └── x86-release/
└── install/
    ├── x64-debug/
    ├── x64-release/
    ├── x86-debug/
    └── x86-release/
```

This structure is defined by the `binaryDir` and `installDir` settings in [CMakePresets.json:8-9]().

Sources: [CMakeLists.txt:1-21](), [CMakePresets.json:1-61]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)

</details>



## Purpose and Scope

This document covers the CMake-based build system for EmuDbg, including multi-language compilation support, build configurations, and dependency management. The build system handles compilation of C++, C, and MASM assembly code into a single executable. For information about project configuration and development environment setup, see [Project Configuration](#4.2). For details about the external dependencies being linked, see [Disassembly System](#3.1).

## CMake Configuration Overview

EmuDbg uses CMake 3.8+ as its build system with support for multiple languages and architectures. The main configuration is defined in a minimal but comprehensive setup that handles the project's unique requirements.

### Project Declaration and Language Support

The build system declares support for three languages in the project definition:

| Language | Purpose | File Extensions |
|----------|---------|----------------|
| C | Future C compatibility | `.c` |
| CXX | Main application code | `.cpp`, `.hpp` |
| ASM_MASM | Low-level CPU access functions | `.asm` |

The project targets C++17 as the baseline standard, with automatic upgrade to C++20 when CMake 3.12+ is available. The build type defaults to Release if not explicitly specified.

### Executable Target Configuration

The main executable target includes three source files:

```
add_executable(emudbg "emudbg.cpp" "CPU.hpp" "asm_function.asm")
```

Note that `CPU.hpp` is explicitly listed as a source file rather than just a header, indicating it contains template implementations or other code that requires compilation inclusion.

**Build System Architecture**
```mermaid
graph TD
    CMAKE_ROOT["CMakeLists.txt"] --> PROJECT_DECL["project(emudbg LANGUAGES C CXX ASM_MASM)"]
    CMAKE_ROOT --> CXX_STANDARD["set(CMAKE_CXX_STANDARD 17)"]
    CMAKE_ROOT --> TARGET_EXEC["add_executable(emudbg)"]
    
    PROJECT_DECL --> LANG_C["C Language Support"]
    PROJECT_DECL --> LANG_CXX["CXX Language Support"]
    PROJECT_DECL --> LANG_ASM["ASM_MASM Language Support"]
    
    TARGET_EXEC --> SOURCE_CPP["emudbg.cpp"]
    TARGET_EXEC --> SOURCE_ASM["asm_function.asm"]
    
    LANG_ASM --> MSVC_CHECK["if(MSVC)"]
    MSVC_CHECK --> ASM_PROPS["set_source_files_properties()"]
    
    TARGET_EXEC --> LINK_LIBS["target_link_libraries()"]
    LINK_LIBS --> ZYDIS_LIB["libs/zydis_wrapper.lib"]
    
    CXX_STANDARD --> VERSION_CHECK["if (CMAKE_VERSION VERSION_GREATER 3.12)"]
    VERSION_CHECK --> CXX20_UPGRADE["set_property(TARGET emudbg PROPERTY CXX_STANDARD 20)"]
```

Sources: [CMakeLists.txt:1-23](), [CMakeLists.txt:11-17]()

## Multi-Language Compilation Support

The build system's most distinctive feature is its seamless integration of assembly code with C++ sources. This is specifically configured for Microsoft's MASM assembler.

### Assembly Integration

The system explicitly configures MASM properties for assembly files when using the MSVC compiler:

```
if(MSVC)
    set_source_files_properties(asm_function.asm PROPERTIES LANGUAGE ASM_MASM)
endif()
```

This configuration ensures that `asm_function.asm` is properly compiled using Microsoft's macro assembler, which is essential for the low-level CPU access functions documented in [Low-Level CPU Access](#3.2).

**Multi-Language Compilation Flow**
```mermaid
graph LR
    subgraph "Source Files"
        CPP_SRC["emudbg.cpp"]
        ASM_SRC["asm_function.asm"]
    end
    
    subgraph "Compiler Detection"
        MSVC_COMPILER["MSVC Compiler"]
        COMPILER_CHECK["if(MSVC)"]
    end
    
    subgraph "Language Processing"
        CXX_COMPILER["C++ Compiler (cl.exe)"]
        MASM_COMPILER["MASM Assembler"]
    end
    
    subgraph "Object Files"
        CPP_OBJ["emudbg.obj"]
        ASM_OBJ["asm_function.obj"]
    end
    
    subgraph "Final Output"
        EXECUTABLE["emudbg.exe"]
    end
    
    CPP_SRC --> CXX_COMPILER
    ASM_SRC --> COMPILER_CHECK
    COMPILER_CHECK --> MASM_COMPILER
    MSVC_COMPILER --> COMPILER_CHECK
    
    CXX_COMPILER --> CPP_OBJ
    MASM_COMPILER --> ASM_OBJ
    
    CPP_OBJ --> EXECUTABLE
    ASM_OBJ --> EXECUTABLE
```

Sources: [CMakeLists.txt:6-9](), [CMakeLists.txt:17]()

## Build Presets and Targets

The build system provides four distinct build configurations through CMake presets, supporting both x86 and x64 architectures in Debug and Release modes.

### Preset Inheritance Structure

The presets use an inheritance hierarchy with a hidden base preset containing common Windows-specific configuration:

| Preset Name | Architecture | Build Type | Inherits From |
|-------------|-------------|------------|---------------|
| `windows-base` | N/A (hidden) | N/A | None |
| `x64-debug` | x64 | Debug | `windows-base` |
| `x64-release` | x64 | Release | `x64-debug` |
| `x86-debug` | x86 | Debug | `windows-base` |
| `x86-release` | x86 | Release | `x86-debug` |

### Build Configuration Details

Each preset configures specific build parameters:

- **Generator**: Ninja build system for fast compilation
- **Binary Directory**: `${sourceDir}/out/build/${presetName}`
- **Install Directory**: `${sourceDir}/out/install/${presetName}`
- **Compilers**: Microsoft Visual C++ (`cl.exe`) for both C and C++

**Build Preset Inheritance Diagram**
```mermaid
graph TD
    WINDOWS_BASE["windows-base (hidden)"] --> X64_DEBUG["x64-debug"]
    WINDOWS_BASE --> X86_DEBUG["x86-debug"]
    
    X64_DEBUG --> X64_RELEASE["x64-release"]
    X86_DEBUG --> X86_RELEASE["x86-release"]
    
    subgraph "Base Configuration"
        NINJA["generator: Ninja"]
        CL_COMPILER["CMAKE_C_COMPILER: cl.exe"]
        CXX_COMPILER["CMAKE_CXX_COMPILER: cl.exe"]
        WIN_CONDITION["condition: hostSystemName = Windows"]
    end
    
    subgraph "Architecture Variants"
        ARCH_X64["architecture: x64"]
        ARCH_X86["architecture: x86"]
    end
    
    subgraph "Build Types"
        BUILD_DEBUG["CMAKE_BUILD_TYPE: Debug"]
        BUILD_RELEASE["CMAKE_BUILD_TYPE: Release"]
    end
    
    WINDOWS_BASE --> NINJA
    WINDOWS_BASE --> CL_COMPILER
    WINDOWS_BASE --> CXX_COMPILER
    WINDOWS_BASE --> WIN_CONDITION
    
    X64_DEBUG --> ARCH_X64
    X64_DEBUG --> BUILD_DEBUG
    X86_DEBUG --> ARCH_X86
    X86_DEBUG --> BUILD_DEBUG
    
    X64_RELEASE --> BUILD_RELEASE
    X86_RELEASE --> BUILD_RELEASE
```

Sources: [CMakePresets.json:1-61]()

## Dependencies Management

The build system handles external dependencies through static library linking. Currently, the primary external dependency is the Zydis disassembler wrapper.

### Configuration-Specific Library Linking

The system links against configuration-specific pre-compiled static libraries located in the project's `libs` directory:

```
target_link_libraries(emudbg PRIVATE
    $<$<CONFIG:Debug>:${CMAKE_SOURCE_DIR}/libs/zydis_wrapper_d.lib>
    $<$<CONFIG:Release>:${CMAKE_SOURCE_DIR}/libs/zydis_wrapper.lib>
)
```

This configuration-aware linking provides:
- **Debug symbols**: Debug builds link `zydis_wrapper_d.lib` with debugging information
- **Optimized release**: Release builds link `zydis_wrapper.lib` without debug overhead
- **Fast builds**: No need to compile Zydis from source
- **Version control**: Specific library versions are maintained in the repository

**Configuration-Specific Dependency Linking**
```mermaid
graph LR
    subgraph "Source Files"
        CPP_SOURCE["emudbg.cpp"]
        HPP_SOURCE["CPU.hpp"]
        ASM_SOURCE["asm_function.asm"]
    end
    
    subgraph "External Dependencies"
        ZYDIS_DEBUG["libs/zydis_wrapper_d.lib"]
        ZYDIS_RELEASE["libs/zydis_wrapper.lib"]
    end
    
    subgraph "CMake Generator Expressions"
        DEBUG_CONFIG["$<$<CONFIG:Debug>:...>"]
        RELEASE_CONFIG["$<$<CONFIG:Release>:...>"]
    end
    
    subgraph "Build Outputs"
        DEBUG_EXE["emudbg.exe (Debug)"]
        RELEASE_EXE["emudbg.exe (Release)"]
    end
    
    CPP_SOURCE --> DEBUG_EXE
    HPP_SOURCE --> DEBUG_EXE
    ASM_SOURCE --> DEBUG_EXE
    
    CPP_SOURCE --> RELEASE_EXE
    HPP_SOURCE --> RELEASE_EXE
    ASM_SOURCE --> RELEASE_EXE
    
    ZYDIS_DEBUG --> DEBUG_CONFIG
    ZYDIS_RELEASE --> RELEASE_CONFIG
    
    DEBUG_CONFIG --> DEBUG_EXE
    RELEASE_CONFIG --> RELEASE_EXE
```

Sources: [CMakeLists.txt:25-28]()

## Build Output Structure

The build system organizes output files in a structured directory hierarchy based on the selected preset. This organization separates build artifacts by configuration and architecture.

### Output Directory Layout

```
out/
├── build/
│   ├── x64-debug/
│   ├── x64-release/
│   ├── x86-debug/
│   └── x86-release/
└── install/
    ├── x64-debug/
    ├── x64-release/
    ├── x86-debug/
    └── x86-release/
```

Each build directory contains:
- Compiled object files (`.obj`)
- Final executable (`emudbg.exe`)
- CMake build files and cache
- Ninja build files (when using Ninja generator)

### C++ Standard Progression

The build system implements a progressive C++ standard selection:

1. **Default**: C++17 for broad compatibility
2. **Automatic upgrade**: C++20 when CMake 3.12+ is detected
3. **Per-target**: Standard is set on the `emudbg` target specifically

This ensures the project can take advantage of newer C++ features when available while maintaining compatibility with older build environments.

Sources: [CMakeLists.txt:4](), [CMakeLists.txt:14-17](), [CMakePresets.json:8-9]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)

</details>



This page covers the version control setup, Git configuration, and project organization for the EmuDbg repository. This includes Git attributes, ignore patterns, submodule configuration, and development workflow settings that control how the codebase is managed and built across different development environments.

For information about CMake build configuration and compiler settings, see [Build System](#4.1). For runtime configuration options and operational modes, see [Configuration and Runtime Modes](#5.2).

## Git Configuration Overview

The EmuDbg project uses Git with specific configuration for Windows development environments and Visual Studio integration. The configuration addresses line ending normalization, merge behavior for project files, and binary file handling.

### Line Ending and Text Handling

The project enforces automatic line ending normalization across all text files to ensure consistency between Windows and other development environments.

```mermaid
graph TB
    subgraph "Git Configuration Files"
        ATTR[".gitattributes"]
        MOD[".gitmodules"] 
        IGN[".gitignore"]
    end
    
    subgraph "Text Normalization"
        AUTO["* text=auto"]
        CRLF["Windows CRLF handling"]
        UNIX["Unix LF normalization"]
    end
    
    subgraph "File Type Handling"
        PROJ["Project files (.sln, .vcxproj)"]
        BIN["Binary files (images, libs)"]
        DOC["Document formats (.doc, .pdf)"]
    end
    
    subgraph "Build Artifacts"
        VS["Visual Studio temp files"]
        OBJ["Object files (.obj, .pdb)"]
        OUT["Output directories (Debug/, Release/)"]
    end
    
    ATTR --> AUTO
    ATTR --> PROJ
    ATTR --> BIN
    ATTR --> DOC
    
    IGN --> VS
    IGN --> OBJ
    IGN --> OUT
    
    AUTO --> CRLF
    AUTO --> UNIX
```

**Git Attribute Configuration Structure**
*Sources: [.gitattributes:1-64]()*

The [.gitattributes:4]() file sets `* text=auto` as the default behavior, ensuring all text files have their line endings automatically normalized. This prevents issues when the same repository is used across Windows and Unix-based development environments.

### Project File Merge Strategy

The configuration includes commented options for handling Visual Studio project file merges, allowing teams to choose between automatic merging and binary conflict resolution.

| File Extension | Current Setting | Alternative Option |
|---------------|----------------|-------------------|
| `.sln` | Default merge | `merge=binary` (commented) |
| `.vcxproj` | Default merge | `merge=binary` (commented) |
| `.csproj` | Default merge | `merge=binary` (commented) |

*Sources: [.gitattributes:14-36]()*

The commented merge configurations in [.gitattributes:25-36]() can be enabled to treat project files as binary, which forces manual conflict resolution but prevents corruption of project structure during merges.

## Submodule Management

The project uses Git submodules for external dependencies, particularly for the Zydis disassembly library integration.

```mermaid
graph LR
    subgraph "EmuDbg Repository"
        ROOT["emudbg (main repo)"]
        GITMOD[".gitmodules"]
    end
    
    subgraph "External Dependencies"
        ZYDIS["Zydis Disassembler"]
        ZYCORE["Zycore Utilities"] 
        OTHER["Additional libs"]
    end
    
    subgraph "Integration Points"
        CMAKE["CMakeLists.txt"]
        DEPS["deps/ directory"]
        BUILD["Build system"]
    end
    
    ROOT --> GITMOD
    GITMOD --> ZYDIS
    GITMOD --> ZYCORE
    GITMOD --> OTHER
    
    ZYDIS --> DEPS
    ZYCORE --> DEPS
    OTHER --> DEPS
    
    DEPS --> CMAKE
    CMAKE --> BUILD
```

**Submodule Configuration**
*Sources: [.gitmodules:1]()*

The [.gitmodules]() file is currently empty, indicating that while the infrastructure for submodules exists, the specific submodule definitions may be managed dynamically or the dependencies are handled through alternative mechanisms in the current configuration.

## Build Artifact Management

The project implements comprehensive ignore patterns optimized for Visual Studio and Windows development workflows.

### Visual Studio Integration Patterns

The ignore configuration covers the complete Visual Studio build lifecycle, from temporary files to output artifacts:

```mermaid
graph TB
    subgraph "Development Files"
        USER["User-specific files"]
        CACHE["VS cache (.vs/)"]
        TEMP["Temporary files"]
    end
    
    subgraph "Build Outputs"
        DEBUG["Debug/ directories"]
        RELEASE["Release/ directories"] 
        ARCH["Architecture dirs (x64/, x86/)"]
        OBJ["Object files (.obj, .pdb)"]
    end
    
    subgraph "Package Management"
        NUGET["NuGet packages"]
        DEPS["External dependencies"]
        RESTORE["Package restore artifacts"]
    end
    
    subgraph "Project Artifacts"
        PROJ["Project metadata"]
        LOG["Build logs"]
        PROF["Profiler data (.psess, .vsp)"]
    end
    
    USER --> CACHE
    CACHE --> TEMP
    
    DEBUG --> ARCH
    RELEASE --> ARCH
    ARCH --> OBJ
    
    NUGET --> DEPS
    DEPS --> RESTORE
    
    PROJ --> LOG
    LOG --> PROF
```

**Core Ignore Categories**
*Sources: [.gitignore:1-363]()*

The [.gitignore]() file implements a comprehensive strategy covering:

- **User-specific files**: [.gitignore:6-14]() - `*.suo`, `*.user`, `*.userosscache`
- **Build results**: [.gitignore:19-34]() - `Debug/`, `Release/`, `x64/`, `x86/`, `bin/`, `obj/`
- **Visual Studio cache**: [.gitignore:36-42]() - `.vs/`, `Generated\ Files/`
- **Compiler artifacts**: [.gitignore:72-99]() - `*.obj`, `*.pdb`, `*.log`, `*.vspscc`

### Platform-Specific Considerations

The ignore patterns are specifically tailored for Windows development environments and Visual Studio toolchains:

| Category | Pattern Examples | Purpose |
|----------|------------------|---------|
| Windows builds | `[Ww][Ii][Nn]32/`, `[Aa][Rr][Mm]/`, `[Aa][Rr][Mm]64/` | Architecture-specific outputs |
| VS artifacts | `*.VC.db`, `*.VC.VC.opendb`, `ipch/` | IntelliSense and browsing data |
| Debugging | `*.psess`, `*.vsp`, `*.vspx` | Profiler and diagnostic files |
| Deployment | `publish/`, `*.pubxml`, `PublishScripts/` | Web deployment artifacts |

*Sources: [.gitignore:104-193]()*

## Development Workflow Configuration

The configuration supports multiple development scenarios and build environments commonly used in Windows malware analysis and reverse engineering projects.

### Multi-Platform Build Support

Despite being Windows-focused, the Git configuration maintains compatibility with cross-platform development:

- **Line ending normalization**: Ensures consistent file handling across Windows/Unix
- **Binary file detection**: Prevents corruption of executable and library files  
- **Tool-agnostic patterns**: Works with Visual Studio, VS Code, and command-line builds

### Integration with Build System

The Git configuration complements the CMake build system by excluding generated files that would otherwise conflict with the build process:

```mermaid
graph LR
    subgraph "Source Control"
        SRC["Source files (.cpp, .hpp)"]
        CONFIG["Configuration (.cmake, .txt)"]
        DOCS["Documentation (.md)"]
    end
    
    subgraph "Ignored Artifacts"
        BUILD["Build directories"]
        CACHE["CMake cache"]
        GEN["Generated files"]
    end
    
    subgraph "Dependencies"
        EXT["External libs (via submodules)"]
        PKG["Package artifacts"]
        LINK["Linked libraries"]
    end
    
    SRC --> BUILD
    CONFIG --> CACHE
    BUILD --> GEN
    
    EXT --> PKG
    PKG --> LINK
    LINK --> BUILD
    
    style BUILD fill:#f9f
    style CACHE fill:#f9f
    style GEN fill:#f9f
```

**Build Integration Points**
*Sources: [.gitignore:19-34](), [.gitattributes:1-64]()*

The ignore patterns in [.gitignore:19-34]() specifically exclude build output directories (`Debug/`, `Release/`, `bin/`, `obj/`) that are managed by the CMake build system, ensuring clean separation between source-controlled configuration and generated build artifacts.

*Sources: [.gitmodules:1](), [.gitattributes:1-64](), [.gitignore:1-363]()*

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides practical guidance for using EmuDbg, including installation, command-line usage, configuration options, and operational modes. It covers the end-user perspective of running the emulator and debugger system for reverse engineering Windows executables.

For detailed information about the internal architecture and implementation, see [Core Architecture](#2). For build system setup and development environment configuration, see [Development and Build](#4).

## Overview

EmuDbg is a hybrid emulator-debugger that combines fast instruction emulation with Windows debug API integration. The system operates by launching target executables in debug mode, then selectively emulating CPU instructions while allowing Windows API calls to execute natively through debugger stepping.

### Basic Usage Flow

```mermaid
graph TD
    User["User"] --> CLI["emudbg.exe command"]
    CLI --> Parse["Parse Arguments"]
    Parse --> Target["Launch target.exe"]
    Target --> Debug["CreateProcessW with DEBUG_ONLY_THIS_PROCESS"]
    Debug --> Wait["WaitForDebugEvent loop"]
    Wait --> Event["Debug Event Received"]
    Event --> CPU["CPU emulation"]
    CPU --> Zydis["Disassemble instruction"]
    Zydis --> Emulate["Execute instruction"]
    Emulate --> Continue["ContinueDebugEvent"]
    Continue --> Wait
    
    subgraph "Configuration"
        Config["cpu.hpp flags"]
        Config --> Stealth["Stealth_Mode_ENABLED"]
        Config --> Full["FUll_user_MODE"]
        Config --> Multi["Multithread_the_MultiThread"]
        Config --> Log["LOG_ENABLED"]
    end
    
    CLI --> Config
```

**Sources:** [README.md:1-118]()

## Command Line Interface

The `emudbg.exe` executable accepts the following command-line syntax:

```bash
emudbg.exe <exe_path> [-m target.dll] [-b software|hardware|noexec] [-r rva]
```

### Arguments Reference

| Argument | Required | Description |
|----------|----------|-------------|
| `<exe_path>` | ✅ | Path to the target Windows executable |
| `-m <target.dll>` | ❌ | Wait for specific DLL module to load before setting breakpoints |
| `-b <type>` | ❌ | Breakpoint type: `software` (default), `hardware`, or `noexec` |
| `-r <rva>` | ❌ | Set breakpoint at Relative Virtual Address within target module |

### Usage Examples

#### Basic Execution
```bash
# Default software breakpoints on entry point and TLS callbacks
emudbg.exe C:\Samples\MyApp.exe

# Explicit software breakpoint specification
emudbg.exe C:\Samples\MyApp.exe -b software
```

#### Module-Specific Targeting
```bash
# Wait for DLL load, then set hardware breakpoints
emudbg.exe C:\Samples\MyApp.exe -m target.dll -b hardware

# Hardware breakpoint at specific RVA in loaded module
emudbg.exe C:\Games\MyGame.exe -m target.dll -r 0x12A400 -b hardware
```

#### Memory Protection Mode
```bash
# Use memory protection breakpoints (incompatible with RVA)
emudbg.exe C:\Games\MyGame.exe -m target.dll -b noexec
```

### Breakpoint Types Implementation

```mermaid
graph TD
    BreakpointType["Breakpoint Type Selection"]
    BreakpointType --> Software["software breakpoint"]
    BreakpointType --> Hardware["hardware breakpoint"] 
    BreakpointType --> NoExec["noexec breakpoint"]
    
    Software --> INT3["INT3 instruction insertion"]
    Hardware --> DR["Debug register configuration"]
    NoExec --> VirtualProtect["VirtualProtect memory modification"]
    
    INT3 --> TLS["TLS callback interception"]
    INT3 --> EntryPoint["Entry point interception"]
    DR --> RVA["RVA-specific targeting"]
    VirtualProtect --> Module["Module-wide protection"]
```

**Sources:** [README.md:75-117]()

## Configuration System

EmuDbg behavior is controlled through preprocessor flags defined in the CPU emulation core. These flags must be modified before compilation to change runtime behavior.

### Core Configuration Flags

The primary configuration interface is located in `cpu.hpp` with the following control flags:

| Flag | Default | Purpose |
|------|---------|---------|
| `analyze_ENABLED` | 1 | Enable detailed analysis logging |
| `LOG_ENABLED` | 0 | Enable comprehensive instruction logging |
| `DB_ENABLED` | 0 | Enable real CPU testing mode |
| `Stealth_Mode_ENABLED` | 1 | Enable anti-debugging evasion |
| `FUll_user_MODE` | 1 | Emulate all user-mode DLL instructions |
| `Multithread_the_MultiThread` | 0 | Enable multi-threaded emulation |
| `AUTO_PATCH_HW` | 0 | Auto-patch hardware checks (experimental) |

### Configuration Impact Diagram

```mermaid
graph LR
    subgraph "cpu.hpp Configuration"
        AnalyzeFlag["analyze_ENABLED"]
        LogFlag["LOG_ENABLED"]
        DbFlag["DB_ENABLED"]
        StealthFlag["Stealth_Mode_ENABLED"]
        FullModeFlag["FUll_user_MODE"]
        MultiFlag["Multithread_the_MultiThread"]
        PatchFlag["AUTO_PATCH_HW"]
    end
    
    subgraph "Runtime Behavior"
        Analysis["TEB/PEB Analysis"]
        Logging["Instruction Logging"]
        RealCPU["Hardware CPU Access"]
        AntiDebug["Anti-Debug Evasion"]
        DLLEmulation["DLL Emulation"]
        Threading["Thread Management"]
        Patching["Hardware Patching"]
    end
    
    AnalyzeFlag --> Analysis
    LogFlag --> Logging
    DbFlag --> RealCPU
    StealthFlag --> AntiDebug
    FullModeFlag --> DLLEmulation
    MultiFlag --> Threading
    PatchFlag --> Patching
```

**Sources:** [README.md:39-69]()

## Runtime Modes

### Pure Emulation Mode

Setting all configuration flags to `0` enables pure emulation mode:

```cpp
#define analyze_ENABLED 0
#define LOG_ENABLED 0
#define DB_ENABLED 0
#define Stealth_Mode_ENABLED 0
#define FUll_user_MODE 0
#define Multithread_the_MultiThread 0
#define AUTO_PATCH_HW 0
```

This mode provides basic instruction emulation without additional analysis or logging overhead.

### Analysis Mode

Default configuration with `analyze_ENABLED 1` enables:
- TEB (Thread Environment Block) analysis
- PEB (Process Environment Block) analysis  
- RVA collection and mapping
- KUSER_SHARED_DATA monitoring

### Stealth Mode

`Stealth_Mode_ENABLED 1` activates anti-debugging evasion techniques to avoid detection by anti-analysis mechanisms in target executables.

### Full User Mode

`FUll_user_MODE 1` extends emulation to cover all user-mode DLL instructions rather than just the main executable, providing comprehensive coverage for complex applications.

**Sources:** [README.md:42-69]()

## Execution Model

EmuDbg operates using a hybrid execution model that combines emulation and native execution:

```mermaid
graph TD
    Instruction["Instruction at RIP"]
    Instruction --> Disassemble["Zydis disassembly"]
    Disassemble --> Check["Instruction type check"]
    
    Check --> Regular["Regular instruction"]
    Check --> WinAPI["Windows API call"]
    
    Regular --> Emulate["Direct emulation"]
    WinAPI --> Skip["Debugger stepping"]
    
    Emulate --> UpdateRegs["Update CPU registers"]
    Skip --> NativeExec["Native execution"]
    
    UpdateRegs --> Continue["Continue execution"]
    NativeExec --> Continue
    
    Continue --> NextInstruction["Next instruction"]
    NextInstruction --> Instruction
```

This approach provides the speed benefits of selective emulation while maintaining compatibility with Windows API calls and system interactions.

**Sources:** [README.md:7-24]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides installation instructions, basic usage patterns, and initial setup guidance for EmuDbg. It covers the essential steps needed to begin using the CPU emulator and debugger system for analyzing Windows executables.

For detailed configuration options and runtime modes, see [Configuration and Runtime Modes](#5.2). For architectural details about how the system works internally, see [Core Architecture](#2).

## Installation Options

EmuDbg can be installed through two primary methods: building from source or using prebuilt releases.

### Building from Source

The recommended approach for development and customization involves cloning the repository with all submodules and building using CMake:

```mermaid
flowchart TD
    A["git clone --recurse-submodules"] --> B["cd emudbg"]
    B --> C["cmake -B build"]
    C --> D["Build system generates emudbg.exe"]
    
    E["deps/Zydis submodules"] --> C
    F["CMakeLists.txt configuration"] --> C
    
    D --> G["Ready for execution"]
```

**Installation Steps**

The source build process requires proper submodule initialization to include the Zydis disassembly library dependencies.

Sources: [README.md:29-35]()

### Prebuilt Releases

For immediate usage without compilation, prebuilt `emudbg.exe` binaries are available through the project's release distribution system.

Sources: [README.md:37]()

## Command Line Interface

The main executable `emudbg.exe` accepts a target executable path and several optional arguments that control debugging behavior and breakpoint configuration.

### Basic Syntax

```
emudbg.exe <exe_path> [-m target.dll] [-b software|hardware|noexec] [-r rva]
```

### Argument Reference

| Argument | Required | Type | Description |
|----------|----------|------|-------------|
| `<exe_path>` | ✅ | String | Path to target Windows executable |
| `-m <target.dll>` | ❌ | String | Wait for specific DLL load before breakpoint setup |
| `-b <type>` | ❌ | Enum | Breakpoint type: `software`, `hardware`, or `noexec` |
| `-r <rva>` | ❌ | Hex | Relative Virtual Address for breakpoint placement |

```mermaid
flowchart LR
    CLI["emudbg.exe"] --> PARSE["Argument Parser"]
    
    PARSE --> EXE["exe_path validation"]
    PARSE --> MODULE["-m module filtering"]
    PARSE --> BP["-b breakpoint type"]
    PARSE --> RVA["-r address targeting"]
    
    EXE --> LAUNCH["Process Creation"]
    MODULE --> WAIT["DLL Load Wait"]
    BP --> BPSET["Breakpoint Configuration"]
    RVA --> ADDR["Address Resolution"]
    
    WAIT --> BPSET
    ADDR --> BPSET
    BPSET --> DEBUG["Debug Event Loop"]
```

**Breakpoint Type Behavior**
- `software`: Uses INT3 instruction replacement for breakpoints
- `hardware`: Utilizes CPU debug registers for breakpoint implementation  
- `noexec`: Memory protection-based execution guards (incompatible with `-r` flag)

Sources: [README.md:76-117]()

## Runtime Configuration

EmuDbg behavior is controlled through preprocessor definitions in the `cpu.hpp` configuration file. These flags must be set before compilation to modify system operation.

### Core Configuration Flags

```mermaid
graph TD
    CONFIG["cpu.hpp Configuration"] --> ANALYZE["analyze_ENABLED"]
    CONFIG --> LOG["LOG_ENABLED"] 
    CONFIG --> DB["DB_ENABLED"]
    CONFIG --> STEALTH["Stealth_Mode_ENABLED"]
    CONFIG --> FULL["FUll_user_MODE"]
    CONFIG --> MULTI["Multithread_the_MultiThread"]
    CONFIG --> PATCH["AUTO_PATCH_HW"]
    
    ANALYZE --> A1["Enable analysis logging"]
    LOG --> L1["Comprehensive execution logging"]
    DB --> D1["Real CPU testing mode"]
    STEALTH --> S1["Anti-debugging evasion"]
    FULL --> F1["Complete usermode DLL emulation"]
    MULTI --> M1["Multithread processing support"]
    PATCH --> P1["Hardware check patching"]
```

**Configuration Reference**

| Flag | Default | Purpose |
|------|---------|---------|
| `analyze_ENABLED` | 1 | Controls analysis output generation |
| `LOG_ENABLED` | 0 | Enables comprehensive execution logging |
| `DB_ENABLED` | 0 | Enables real CPU testing and validation |
| `Stealth_Mode_ENABLED` | 1 | Activates anti-debugging countermeasures |
| `FUll_user_MODE` | 1 | Enables complete usermode DLL emulation |
| `Multithread_the_MultiThread` | 0 | Enables multithreaded processing |
| `AUTO_PATCH_HW` | 0 | Automatic hardware check patching (experimental) |

Setting all flags to `0` results in pure emulation mode without additional logging or CPU testing features.

Sources: [README.md:41-69]()

## Quick Start Examples

### Basic Executable Analysis

```bash
emudbg.exe C:\Samples\target.exe
```

This launches the target executable with default software breakpoints at the entry point and TLS callbacks.

### Module-Specific Debugging

```bash
emudbg.exe C:\Samples\app.exe -m specific.dll -b hardware
```

Waits for `specific.dll` to load, then sets hardware breakpoints for analysis.

### RVA-Targeted Breakpoints

```bash
emudbg.exe C:\Samples\binary.exe -r 0x1234 -b software
```

Sets a software breakpoint at RVA `0x1234` within the main executable module.

### Combined Module and RVA Targeting

```bash
emudbg.exe C:\Games\game.exe -m engine.dll -r 0xABCD -b hardware
```

Waits for `engine.dll` loading, then places a hardware breakpoint at RVA `0xABCD` within that specific module.

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "emudbg.exe"
    participant Target as "Target Process"
    participant CPU as "CPU Emulator"
    
    User->>CLI: "Launch with arguments"
    CLI->>Target: "CreateProcessW(DEBUG_ONLY_THIS_PROCESS)"
    CLI->>CLI: "Parse -m, -b, -r arguments"
    
    alt Module Specified (-m)
        CLI->>CLI: "Wait for DLL load event"
        Target->>CLI: "LOAD_DLL_DEBUG_EVENT"
        CLI->>CLI: "Check if target module"
    end
    
    CLI->>Target: "Set breakpoints based on -b type"
    
    loop Debug Event Processing
        Target->>CLI: "DEBUG_EVENT"
        CLI->>CPU: "Initialize emulation context"
        CPU->>CPU: "Emulate instructions"
        CPU->>CLI: "Return control"
        CLI->>Target: "ContinueDebugEvent"
    end
```

Sources: [README.md:88-117]()

## Next Steps

After successful installation and basic usage verification, users should explore:

- Advanced configuration options and runtime modes ([Configuration and Runtime Modes](#5.2))
- Understanding the CPU emulation engine architecture ([CPU Emulation Engine](#2.1))
- Debugging and anti-debugging features ([Debugging and Anti-Debugging Features](#3.3))

The system is now ready for reverse engineering, malware analysis, and low-level research tasks on Windows executables.

Sources: [README.md:1-118]()

---

# Page: Configuration and Runtime Modes

# Configuration and Runtime Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CPU.hpp](CPU.hpp)
- [README.md](README.md)

</details>



This document covers the various configuration options and runtime modes available in EmuDbg, including compile-time flags that control system behavior and command-line arguments that modify execution parameters. These configuration options allow users to customize EmuDbg's behavior for different debugging scenarios, from pure emulation to analysis-heavy monitoring.

For basic usage instructions and getting started examples, see [Getting Started](#5.1).

## Compile-Time Configuration Flags

EmuDbg uses preprocessor definitions to control major system features at compile time. These flags are defined in [CPU.hpp:40-50]() and significantly impact the emulator's behavior and performance.

### Core Configuration Flags

| Flag | Default | Purpose | Performance Impact |
|------|---------|---------|-------------------|
| `analyze_ENABLED` | 1 | Enables memory access analysis and logging | High - adds extensive monitoring |
| `LOG_ENABLED` | 0 | Enables detailed instruction logging | Medium - outputs every instruction |
| `DB_ENABLED` | 0 | Enables CPU testing mode with real CPU comparison | Very High - steps through real CPU |
| `Stealth_Mode_ENABLED` | 1 | Enables anti-debugging evasion techniques | Low - minimal overhead |
| `FUll_user_MODE` | 0 | Forces emulation of all user-mode code | High - emulates more instructions |

### Analysis Mode (`analyze_ENABLED`)

When enabled, this mode provides comprehensive memory access monitoring and system structure analysis:

```mermaid
graph TD
    subgraph "Memory Access Analysis"
        ReadMem["ReadMemory()"] --> CheckKUSER["Check KUSER_SHARED_DATA"]
        ReadMem --> CheckTEB["Check TEB Access"]
        ReadMem --> CheckPEB["Check PEB Access"]
        ReadMem --> CheckNTDLL["Check NTDLL Directories"]
        ReadMem --> CheckExec["Check Executable Memory"]
        
        CheckKUSER --> LogKUSER["LOG_analyze(YELLOW)"]
        CheckTEB --> LogTEB["LOG_analyze(MAGENTA)"]
        CheckPEB --> LogPEB["LOG_analyze(CYAN)"]
        CheckNTDLL --> LogNTDLL["LOG_analyze(BLUE)"]
        CheckExec --> LogExec["LOG_analyze(BRIGHT_WHITE)"]
    end
    
    subgraph "Function Detection"
        GetExported["GetExportedFunctionNameByAddress()"] --> CacheCheck["exportsCache_.find()"]
        CacheCheck --> LoadModule["Load PE from disk"]
        LoadModule --> ParseExports["Parse Export Directory"]
    end
    
    subgraph "Syscall Detection"
        InstCheck["Instruction Analysis"] --> DirectSyscall["Direct SYSCALL mnemonic"]
        InstCheck --> IndirectSyscall["Indirect syscall detection"]
        DirectSyscall --> LogSyscall["LOG_analyze(BLUE)"]
        IndirectSyscall --> LogIndirect["LOG_analyze(YELLOW)"]
    end
```

**Sources:** [CPU.hpp:1694-1798](), [CPU.hpp:218-314](), [CPU.hpp:1129-1134]()

### Debug Testing Mode (`DB_ENABLED`)

This mode enables real CPU comparison for instruction emulation validation:

```mermaid
graph TD
    subgraph "CPU Testing Pipeline"
        EmuStart["start_emulation()"] --> SetTrap["g_regs.rflags.flags.TF = 1"]
        SetTrap --> EmuInstr["Emulate Instruction"]
        EmuInstr --> SingleStep["SingleStepAndCompare()"]
        SingleStep --> GetRealCPU["Get Real CPU State"]
        GetRealCPU --> Compare["Compare States"]
        Compare --> LogDiff["Log Differences"]
    end
    
    subgraph "Memory Tracking"
        WriteOp["WriteMemory()"] --> StoreMange["Store in my_mange struct"]
        StoreMange --> TrackAddr["Track address & size"]
        TrackAddr --> StoreBuffer["Store written data"]
    end
```

**Sources:** [CPU.hpp:868-871](), [CPU.hpp:1104-1109](), [CPU.hpp:1179-1181](), [CPU.hpp:815-825]()

### Stealth Mode (`Stealth_Mode_ENABLED`)

Enables anti-debugging evasion techniques to hide the debugger presence:

```mermaid
graph TD
    subgraph "Stealth Techniques"
        EnableStealth["EnableStealthMode()"] --> ClearPEB["Clear PEB.BeingDebugged"]
        ClearPEB --> ClearNtGlobal["Clear NtGlobalFlag"]
        ClearNtGlobal --> ClearHeapFlags["Clear Heap Debug Flags"]
        
        PatchAPI["Patch_CheckRemoteDebuggerPresent()"] --> FindKernel["Locate KernelBase.dll"]
        FindKernel --> PatchFunc["Patch function to return false"]
    end
    
    subgraph "Target Process Modifications"
        GetTEB["GetTEBAddress()"] --> ReadPEB["Read PEB address from TEB+0x60"]
        ReadPEB --> WriteZero["WriteProcessMemory(PEB+0x2, 0)"]
        WriteZero --> WriteNtGlobal["WriteProcessMemory(PEB+0xBC, 0)"]
    end
```

**Sources:** [CPU.hpp:789-828](), [CPU.hpp:830-858](), [CPU.hpp:127-129]()

## Runtime Command-Line Options

EmuDbg accepts several command-line arguments that modify its runtime behavior without requiring recompilation.

### Command Syntax

```bash
EmuDbg.exe <exe_path> [-m target.dll] [-b software|hardware]
```

### Breakpoint Type Selection

```mermaid
graph TD
    subgraph "Breakpoint Type Processing"
        ParseArgs["Command Line Parsing"] --> CheckBFlag["Check -b flag"]
        CheckBFlag --> Software["bpType = BreakpointType::Software"]
        CheckBFlag --> Hardware["bpType = BreakpointType::Hardware"]
        
        Software --> SetSoftBP["SetBreakpoint() with INT3"]
        Hardware --> SetHardBP["SetHardwareBreakpointAuto()"]
        
        SetSoftBP --> UseINT3["Use 0xCC instruction"]
        SetHardBP --> UseDR["Use Debug Registers DR0-DR7"]
    end
    
    subgraph "Breakpoint Management"
        BreakpointInfo["BreakpointInfo struct"] --> OrigByte["originalByte"]
        BreakpointInfo --> RemainHits["remainingHits"]
        
        RemoveAll["RemoveAllBreakpoints()"] --> RestoreOrig["Restore original bytes"]
        RestoreAll["RestoreAllBreakpoints()"] --> ReapplyINT3["Reapply INT3 patches"]
    end
```

**Sources:** [CPU.hpp:115-123](), [CPU.hpp:551-587](), [CPU.hpp:624-650]()

### DLL Loading Synchronization

The `-m target.dll` option controls when breakpoints are set:

```mermaid
graph TD
    subgraph "DLL Loading Pipeline"
        CreateProc["CreateProcess with DEBUG_ONLY_THIS_PROCESS"] --> WaitDebug["WaitForDebugEvent()"]
        WaitDebug --> CheckEvent["Check DEBUG_EVENT type"]
        
        CheckEvent --> LoadDLL["LOAD_DLL_DEBUG_EVENT"]
        CheckEvent --> Exception["EXCEPTION_DEBUG_EVENT"]
        CheckEvent --> CreateThread["CREATE_THREAD_DEBUG_EVENT"]
        
        LoadDLL --> CompareName["Compare with target.dll"]
        CompareName --> SetBreakpoints["Set breakpoints in target"]
        
        Exception --> HandleBP["Handle breakpoint hit"]
        CreateThread --> CreateCPU["Create CPU object for thread"]
    end
```

**Sources:** Referenced from main debugger process architecture in [emudbg.cpp](#2.2)

## Configuration Combinations and Effects

### Performance vs Analysis Trade-offs

| Configuration | Performance | Analysis Depth | Use Case |
|---------------|-------------|----------------|----------|
| All flags disabled | Highest | Minimal | Production debugging |
| `analyze_ENABLED` only | Medium | Memory monitoring | Malware analysis |
| `DB_ENABLED` only | Lowest | Instruction validation | Development testing |
| `analyze_ENABLED` + `Stealth_Mode_ENABLED` | Medium | Anti-evasion analysis | Advanced malware |

### Conditional Compilation Impact

```mermaid
graph TD
    subgraph "Compilation Paths"
        CompileTime["Compile Time"] --> CheckAnalyze["#if analyze_ENABLED"]
        CompileTime --> CheckLog["#if LOG_ENABLED"]
        CompileTime --> CheckDB["#if DB_ENABLED"]
        CompileTime --> CheckStealth["#if Stealth_Mode_ENABLED"]
        
        CheckAnalyze --> IncludeAnalysis["Include memory analysis code"]
        CheckAnalyze --> ExcludeAnalysis["Exclude analysis (no-op macros)"]
        
        CheckLog --> IncludeLogging["Include LOG() statements"]
        CheckLog --> ExcludeLogging["LOG() becomes no-op"]
        
        CheckDB --> IncludeTest["Include CPU testing"]
        CheckDB --> ExcludeTest["Skip real CPU comparison"]
        
        CheckStealth --> IncludeAntiDebug["Include stealth functions"]
        CheckStealth --> ExcludeAntiDebug["Skip anti-debugging"]
    end
```

**Sources:** [CPU.hpp:53-57](), [CPU.hpp:131-148](), [CPU.hpp:540-548]()

### Memory Access Monitoring Detail

When `analyze_ENABLED` is set, the system provides detailed monitoring of specific Windows structures:

| Memory Region | Offset Mappings | Detection Purpose |
|---------------|-----------------|-------------------|
| KUSER_SHARED_DATA | [CPU.hpp:316-401]() | System information access |
| TEB (Thread Environment Block) | [CPU.hpp:404-491]() | Thread-specific data access |
| PEB (Process Environment Block) | [CPU.hpp:495-518]() | Process information access |
| NTDLL Data Directories | [CPU.hpp:150-198]() | PE structure analysis |

## Implementation Details

### Flag Processing Macros

The system uses conditional compilation to include or exclude functionality:

```cpp
#if LOG_ENABLED
#define LOG(x) std::wcout << x << std::endl
#else
#define LOG(x)
#endif

#if analyze_ENABLED
#define LOG_analyze(color, x) /* colored output implementation */
#else
#define LOG_analyze(color, x)
#endif
```

### CPU State Management

Different modes affect how CPU state is handled:

```mermaid
graph TD
    subgraph "CPU State Flow"
        UpdateFromCtx["UpdateRegistersFromContext()"] --> CheckDB{"DB_ENABLED?"}
        CheckDB --> SetTrapFlag["Set Trap Flag (TF=1)"]
        CheckDB --> NormalFlow["Normal execution"]
        
        SetTrapFlag --> Emulate["Emulate instruction"]
        Emulate --> SingleStep["SingleStepAndCompare()"]
        
        ApplyToCtx["ApplyRegistersToContext()"] --> CheckDBApply{"DB_ENABLED?"}
        CheckDBApply --> ClearTrap["Clear Trap Flag (TF=0)"]
        CheckDBApply --> ApplyNormal["Apply without TF modification"]
    end
```

**Sources:** [CPU.hpp:1368-1370](), [CPU.hpp:1502-1504](), [CPU.hpp:1272-1601]()

This configuration system allows EmuDbg to be customized for different debugging scenarios while maintaining optimal performance for each use case.