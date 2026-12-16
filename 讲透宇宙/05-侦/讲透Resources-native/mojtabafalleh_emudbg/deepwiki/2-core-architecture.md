<!-- source: DeepWiki mcp.deepwiki.com · repo mojtabafalleh/emudbg · page 2 Core Architecture · fetched 2026-11-16 -->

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

