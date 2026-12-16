<!-- source: DeepWiki mcp.deepwiki.com · repo mojtabafalleh/emudbg · page 3 Implementation Details · fetched 2026-11-16 -->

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

