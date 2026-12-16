<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · extra page Emulation Engine · fetched 2026-11-16 -->

# Emulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bdshemu/Makefile](bdshemu/Makefile)
- [bdshemu/bdshemu.c](bdshemu/bdshemu.c)
- [bdshemu/bdshemu.vcxproj](bdshemu/bdshemu.vcxproj)
- [bdshemu/bdshemu.vcxproj.filters](bdshemu/bdshemu.vcxproj.filters)
- [bdshemu/include/bdshemu_common.h](bdshemu/include/bdshemu_common.h)
- [inc/bdshemu.h](inc/bdshemu.h)

</details>



The emulation engine is the core component of the bdshemu library that provides controlled execution of x86/x64 shellcode for malware analysis. This page documents the `ShemuEmulate` function, the `SHEMU_CONTEXT` structure, and the fundamental emulation architecture that drives shellcode emulation.

For detailed memory handling operations, see [Memory Management](#2.2.2). For the complete bdshemu library overview, see [bdshemu Library](#2.2).

## Core Emulation Architecture

The emulation engine follows a straightforward dispatch model where the main `ShemuEmulate` function delegates to architecture-specific implementations based on the context configuration.

```mermaid
graph TD
    ShemuEmulate["ShemuEmulate()"] --> ArchCheck{"Context.ArchType"}
    ArchCheck -->|"SHEMU_ARCH_TYPE_X86"| ShemuX86["ShemuX86Emulate()"]
    ArchCheck -->|"Other"| InvalidParam["SHEMU_ABORT_INVALID_PARAMETER"]
    
    ShemuX86 --> DecodeLoop["Instruction Decode Loop"]
    DecodeLoop --> MemFetch["ShemuMemFetch()"]
    MemFetch --> BddisasmDecode["bddisasm NdDecodeEx()"]
    BddisasmDecode --> ExecuteInstr["Execute Instruction"]
    ExecuteInstr --> UpdateState["Update CPU State"]
    UpdateState --> CheckLimits{"Check Limits"}
    CheckLimits -->|"Continue"| DecodeLoop
    CheckLimits -->|"Max Instructions"| Success["SHEMU_SUCCESS"]
    CheckLimits -->|"Shellcode Detected"| ShellcodeDetected["SHEMU_ABORT_SHELLCODE_DETECTED"]
    CheckLimits -->|"Error"| ErrorStatus["SHEMU_ABORT_*"]
```

**Sources:** [bdshemu/bdshemu.c:534-547](), [inc/bdshemu.h:470-478]()

## SHEMU_CONTEXT Structure

The `SHEMU_CONTEXT` structure serves as the central state container for all emulation operations. It contains CPU state, memory regions, configuration options, and tracking information.

```mermaid
graph TB
    subgraph "SHEMU_CONTEXT Core Components"
        ArchUnion["Arch Union"]
        ArchType["ArchType"]
        Icache["Icache: SHEMU_ICACHE"]
        LoopTrack["LoopTrack: SHEMU_LOOP_TRACK"]
    end
    
    subgraph "Memory Layout"
        Shellcode["Shellcode Buffer"]
        Stack["Stack Buffer"]
        Intbuf["Internal Buffer"]
        ShellcodeBase["ShellcodeBase Address"]
        StackBase["StackBase Address"]
        TibBase["TibBase Address"]
    end
    
    subgraph "Tracking & Limits"
        InstructionsCount["InstructionsCount"]
        MaxInstructionsCount["MaxInstructionsCount"]
        UniqueCount["UniqueCount"]
        ExtMemAccess["ExtMemAccess"]
        Flags["Flags (Shellcode Indicators)"]
    end
    
    subgraph "Configuration"
        Options["Options (SHEMU_OPT_*)"]
        NopThreshold["NopThreshold"]
        StrThreshold["StrThreshold"]
        MemThreshold["MemThreshold"]
    end
    
    subgraph "Callbacks"
        Log["Log: ShemuPrint"]
        AccessMemory["AccessMemory: ShemuMemAccess"]
        AccessShellcode["AccessShellcode: ShemuMemAccess"]
    end
    
    ArchUnion --> X86Ctx["X86: SHEMU_X86_CTX"]
    X86Ctx --> Registers["Registers: GPR/SEG/MMX/SSE"]
    X86Ctx --> GprTracker["GprTracker[]"]
    X86Ctx --> CurrentInstr["Instruction: INSTRUX"]
```

**Sources:** [inc/bdshemu.h:121-244](), [inc/bdshemu.h:53-82]()

## Memory Management Integration

The emulation engine integrates with a sophisticated memory management system that handles different memory regions with specific access patterns and caching strategies.

```mermaid
graph TD
    subgraph "Memory Access Functions"
        ShemuMemFetch["ShemuMemFetch()"]
        ShemuMemLoad["ShemuMemLoad()"]
        ShemuMemStore["ShemuMemStore()"]
    end
    
    subgraph "Memory Region Checkers"
        IsShellcodePtr["ShemuIsShellcodePtr()"]
        IsStackPtr["ShemuIsStackPtr()"]
        IsIcachePtr["ShemuIsIcachePtr()"]
    end
    
    subgraph "Memory Regions"
        ShellcodeRegion["Shellcode Region<br/>Context->Shellcode<br/>Context->ShellcodeBase"]
        StackRegion["Stack Region<br/>Context->Stack<br/>Context->StackBase"]
        IcacheRegion["Instruction Cache<br/>Context->Icache.Icache<br/>SHEMU_ICACHE_SIZE (0x100)"]
        ExternalMem["External Memory<br/>via AccessMemory callback"]
    end
    
    subgraph "State Tracking Bitmaps"
        SHELLBMP["SHELLBMP(ctx)<br/>SHELL_BYTE_DIRTY<br/>SHELL_BYTE_FETCHED<br/>SHELL_BYTE_IBYTES"]
        STACKBMP["STACKBMP(ctx)<br/>STACK_BYTE_RIP"]
    end
    
    ShemuMemFetch --> IsShellcodePtr
    ShemuMemLoad --> IsShellcodePtr
    ShemuMemLoad --> IsStackPtr
    ShemuMemStore --> IsShellcodePtr
    ShemuMemStore --> IsStackPtr
    
    IsShellcodePtr --> ShellcodeRegion
    IsStackPtr --> StackRegion
    IsIcachePtr --> IcacheRegion
    
    ShemuMemLoad --> ExternalMem
    ShemuMemStore --> ExternalMem
    
    ShellcodeRegion --> SHELLBMP
    StackRegion --> STACKBMP
```

**Sources:** [bdshemu/bdshemu.c:256-433](), [bdshemu/bdshemu.c:439-491](), [bdshemu/include/bdshemu_common.h:21-68]()

## Core API Functions

| Function | Purpose | Return Type | Key Parameters |
|----------|---------|-------------|----------------|
| `ShemuEmulate` | Main emulation entry point | `SHEMU_STATUS` | `SHEMU_CONTEXT *Context` |
| `ShemuX86Emulate` | X86-specific emulation implementation | `SHEMU_STATUS` | `SHEMU_CONTEXT *Context` |
| `ShemuMemFetch` | Fetch instruction bytes from shellcode | `SHEMU_STATUS` | `Context, Gla, Size, Bytes` |
| `ShemuMemLoad` | Load data from memory (any region) | `SHEMU_STATUS` | `Context, Gla, Size, Value` |
| `ShemuMemStore` | Store data to memory (any region) | `SHEMU_STATUS` | `Context, Gla, Size, Value` |
| `ShemuFlushIcache` | Invalidate instruction cache | `void` | `SHEMU_CONTEXT *Context` |

**Sources:** [inc/bdshemu.h:470-478](), [bdshemu/bdshemu.c:534-547]()

## Status Codes and Error Handling

The emulation engine uses a comprehensive set of status codes to indicate successful completion or specific failure conditions:

| Status Code | Value | Description |
|-------------|-------|-------------|
| `SHEMU_SUCCESS` | 0 | Successfully emulated up to MaxInstructions |
| `SHEMU_ABORT_GLA_OUTSIDE` | 1 | Load/store outside shellcode or stack |
| `SHEMU_ABORT_RIP_OUTSIDE` | 2 | Instruction lies outside shellcode |
| `SHEMU_ABORT_INSTRUX_NOT_SUPPORTED` | 3 | Unsupported instruction encountered |
| `SHEMU_ABORT_OPERAND_NOT_SUPPORTED` | 4 | Unsupported operand encountered |
| `SHEMU_ABORT_ADDRESSING_NOT_SUPPORTED` | 5 | Unsupported addressing scheme (VSIB) |
| `SHEMU_ABORT_REGISTER_NOT_SUPPORTED` | 6 | Unsupported register (debug registers) |
| `SHEMU_ABORT_INVALID_PARAMETER` | 7 | Invalid parameter supplied |
| `SHEMU_ABORT_FETCH_ERROR` | 15 | Could not fetch instruction bytes |
| `SHEMU_ABORT_DECODE_ERROR` | 16 | Could not decode instruction |
| `SHEMU_ABORT_SHELLCODE_DETECTED` | 0xFFFFFFFF | Shellcode criteria met (with `SHEMU_OPT_STOP_ON_EXPLOIT`) |

The emulation engine handles errors gracefully by returning specific status codes that indicate the exact failure condition, enabling integrators to take appropriate action based on the type of error encountered.

**Sources:** [inc/bdshemu.h:254-273](), [bdshemu/bdshemu.c:534-547]()

## Architecture Support

Currently, the emulation engine supports the X86 architecture family (both IA-32 and x86-64):

```mermaid
graph LR
    ShemuEmulate --> ArchCheck{"Context->ArchType"}
    ArchCheck -->|"SHEMU_ARCH_TYPE_X86"| ShemuX86Emulate
    ArchCheck -->|"SHEMU_ARCH_TYPE_NONE"| InvalidParam["SHEMU_ABORT_INVALID_PARAMETER"]
    ArchCheck -->|"Other"| InvalidParam
    
    ShemuX86Emulate --> Mode16["16-bit Mode<br/>ND_CODE_16"]
    ShemuX86Emulate --> Mode32["32-bit Mode<br/>ND_CODE_32"]  
    ShemuX86Emulate --> Mode64["64-bit Mode<br/>ND_CODE_64"]
```

The `SHEMU_ARCH_TYPE_X86` encompasses all Intel/AMD x86 variants, with the specific operating mode (16/32/64-bit) determined by the `Mode` field in the `SHEMU_X86_CTX` structure.

**Sources:** [inc/bdshemu.h:42-50](), [inc/bdshemu.h:76-77](), [bdshemu/bdshemu.c:539-546]()

---

