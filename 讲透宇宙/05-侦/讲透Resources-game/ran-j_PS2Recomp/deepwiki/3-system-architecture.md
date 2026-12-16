<!-- source: DeepWiki mcp.deepwiki.com · repo ran-j/PS2Recomp · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xAnalyzer/src/elf_analyzer.cpp](ps2xAnalyzer/src/elf_analyzer.cpp)
- [ps2xRecomp/src/lib/ps2_recompiler.cpp](ps2xRecomp/src/lib/ps2_recompiler.cpp)
- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)

</details>



This document describes the complete system architecture of PS2Recomp, including the three major components (analyzer, recompiler, runtime), their interactions, data flow through the pipeline, and key classes responsible for transforming PS2 ELF binaries into executable host code.

For details on building and using the tools, see [Getting Started](#2). For implementation details of individual components, see [ps2xAnalyzer](#4), [ps2xRecomp](#5), and [ps2xRuntime](#6).

---

## System Overview

PS2Recomp implements a three-stage pipeline for static recompilation of PlayStation 2 executables:

1. **Analysis Stage**: `ElfAnalyzer` scans the PS2 ELF binary to identify functions, detect patterns, and generate initial configuration
2. **Recompilation Stage**: `PS2Recompiler` translates R5900 machine code to C++ source files using configuration guidance
3. **Execution Stage**: `PS2Runtime` provides the execution environment for recompiled code, including CPU state, memory management, and system services

The configuration layer (TOML files) serves as the control interface between stages, allowing manual refinement of recompilation strategy.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-850](), [ps2xAnalyzer/src/elf_analyzer.cpp:30-91](), [ps2xRuntime/include/ps2_runtime.h:345-504]()

---

## Component Architecture

```mermaid
graph TB
    subgraph Input["Input Files"]
        ELF["PS2 ELF Binary<br/>(game.elf)"]
        GhidraCSV["Ghidra Function Map<br/>(optional CSV)"]
    end
    
    subgraph AnalyzerComp["ps2xAnalyzer Component"]
        ElfAnalyzer["ElfAnalyzer"]
        AnalyzerParser["ElfParser"]
        AnalyzerDecoder["R5900Decoder"]
        
        ElfAnalyzer -->|"parse()"| AnalyzerParser
        ElfAnalyzer -->|"decodeInstruction()"| AnalyzerDecoder
    end
    
    subgraph ConfigLayer["Configuration Layer"]
        ConfigTOML["config.toml<br/>- general.input/output<br/>- stubs array<br/>- skip array<br/>- patches.instructions<br/>- mmio table<br/>- jump_tables"]
        ConfigMgr["ConfigManager<br/>loadConfig()"]
        
        ConfigMgr -->|"reads"| ConfigTOML
    end
    
    subgraph RecompComp["ps2xRecomp Component"]
        PS2Recomp["PS2Recompiler"]
        RecompParser["ElfParser"]
        RecompDecoder["R5900Decoder"]
        CodeGen["CodeGenerator"]
        
        PS2Recomp -->|"parse()"| RecompParser
        PS2Recomp -->|"decodeInstruction()"| RecompDecoder
        PS2Recomp -->|"generateFunction()"| CodeGen
        PS2Recomp -->|"initialize()"| ConfigMgr
    end
    
    subgraph GenArtifacts["Generated C++ Files"]
        FuncH["ps2_recompiled_functions.h<br/>Function declarations"]
        FuncCPP["ps2_recompiled_functions.cpp<br/>Function implementations"]
        StubsH["ps2_recompiled_stubs.h<br/>Stub declarations"]
        RegCPP["register_functions.cpp<br/>registerAllFunctions()"]
    end
    
    subgraph RuntimeComp["ps2xRuntime Component"]
        PS2Runtime["PS2Runtime<br/>- m_cpuContext: R5900Context<br/>- m_memory: PS2Memory<br/>- m_functionTable"]
        R5900Ctx["R5900Context<br/>- r[32]: __m128i<br/>- pc, hi, lo<br/>- cop0/cop1/cop2 state"]
        PS2Mem["PS2Memory<br/>- rdram[PS2_RAM_SIZE]<br/>- scratchpad<br/>- gs_vram"]
        
        PS2Runtime -->|"contains"| R5900Ctx
        PS2Runtime -->|"contains"| PS2Mem
    end
    
    subgraph HostExec["Host Compilation & Execution"]
        CppCompiler["C++ Compiler<br/>(GCC/Clang/MSVC)"]
        Executable["Native Executable"]
        
        CppCompiler -->|"links"| Executable
    end
    
    ELF --> ElfAnalyzer
    GhidraCSV -.->|"optional"| ElfAnalyzer
    ElfAnalyzer -->|"generateToml()"| ConfigTOML
    
    ConfigMgr --> PS2Recomp
    ELF --> PS2Recomp
    
    PS2Recomp -->|"generateOutput()"| FuncH
    PS2Recomp -->|"generateOutput()"| FuncCPP
    PS2Recomp -->|"generateStubHeader()"| StubsH
    PS2Recomp -->|"generateOutput()"| RegCPP
    
    FuncH --> CppCompiler
    FuncCPP --> CppCompiler
    StubsH --> CppCompiler
    RegCPP --> CppCompiler
    PS2Runtime --> CppCompiler
    
    Executable -->|"calls"| PS2Runtime
    
    style ElfAnalyzer fill:#e1f5ff,stroke:#333,stroke-width:2px
    style PS2Recomp fill:#ffe1e1,stroke:#333,stroke-width:2px
    style PS2Runtime fill:#e1ffe1,stroke:#333,stroke-width:2px
    style ConfigTOML fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Component Architecture with Key Classes**

This diagram shows the actual classes involved in each component and their interactions. The analyzer produces configuration, the recompiler generates C++ code guided by that configuration, and the runtime provides the execution environment after host compilation.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-686](), [ps2xAnalyzer/src/elf_analyzer.cpp:30-38](), [ps2xRuntime/include/ps2_runtime.h:345-358]()

---

## ps2xAnalyzer Component

The `ElfAnalyzer` class orchestrates the analysis phase. It performs:

| Analysis Pass | Purpose | Key Methods |
|---------------|---------|-------------|
| Entry Point Analysis | Identifies execution entry and called functions | `analyzeEntryPoint()` |
| Library Detection | Identifies standard library and PS2 API functions | `analyzeLibraryFunctions()`, `isLibraryFunction()` |
| Control Flow | Builds CFGs and identifies call graphs | `analyzeControlFlow()`, `buildCFG()` |
| Jump Table Detection | Detects switch statement jump tables | `detectJumpTables()`, `detectJumpTablesForHeuristics()` |
| Data Usage | Tracks global pointer and MMIO accesses | `analyzeDataUsage()` |
| Pattern Recognition | Identifies memcpy/memset patterns | `identifyMemcpyPattern()`, `identifyMemsetPattern()` |
| Patch Identification | Detects self-modifying code | `identifyPotentialPatches()`, `tryPatchSelfModifyingStore()` |

The analyzer maintains several internal data structures:

- `m_libFunctions`: Functions to stub (e.g., standard library calls)
- `m_skipFunctions`: Functions to skip (e.g., hardware I/O, BIOS calls)
- `m_patches`: Instruction-level patches (address → replacement)
- `m_jumpTables`: Detected jump table structures
- `m_mmioByInstructionAddress`: MMIO access locations

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:41-91](), [ps2xAnalyzer/src/elf_analyzer.cpp:93-300]()

---

## ps2xRecomp Component

The `PS2Recompiler` class coordinates the recompilation process:

```mermaid
graph TB
    Init["initialize()<br/>Load config & ELF"]
    Decode["recompile()<br/>Decode all functions"]
    Discovery["discoverAdditionalEntryPoints()<br/>Find mid-function targets"]
    Reslice["resliceEntryFunctionsImpl()<br/>Adjust function boundaries"]
    Generate["generateOutput()<br/>Produce C++ files"]
    
    Init --> Decode
    Decode --> Discovery
    Discovery --> Reslice
    Reslice --> Generate
    
    subgraph FunctionProcessing["Function Processing Loop"]
        CheckStub{"isStubFunction()"}
        CheckSkip{"shouldSkipFunction()"}
        DecodeFunc["decodeFunction()<br/>R5900Decoder"]
        
        CheckStub -->|"yes"| MarkStub["function.isStub = true"]
        CheckStub -->|"no"| CheckSkip
        CheckSkip -->|"yes"| MarkSkip["function.isSkipped = true"]
        CheckSkip -->|"no"| DecodeFunc
        DecodeFunc --> MarkRecomp["function.isRecompiled = true"]
    end
    
    Decode --> FunctionProcessing
    
    subgraph CodeGeneration["Code Generation Phase"]
        GenHeader["generateFunctionHeader()<br/>ps2_recompiled_functions.h"]
        GenStubs["Generate stub wrappers<br/>ps2_syscalls/ps2_stubs dispatch"]
        GenCode["CodeGenerator::generateFunction()<br/>MIPS → C++ translation"]
        GenReg["generateFunctionRegistration()<br/>register_functions.cpp"]
    end
    
    Generate --> GenHeader
    Generate --> GenStubs
    Generate --> GenCode
    Generate --> GenReg
    
    style Init fill:#e1f5ff,stroke:#333,stroke-width:2px
    style DecodeFunc fill:#ffcccc,stroke:#333,stroke-width:2px
    style GenCode fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**PS2Recompiler Processing Pipeline**

The recompiler processes functions in multiple passes: initial decoding categorizes functions as stub/skip/recompile, entry point discovery identifies jump targets within functions, and code generation produces appropriate C++ for each category.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:681-850](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

### Function Categorization

Each `Function` object is categorized during recompilation:

- **Recompiled** (`isRecompiled = true`): Regular game code translated to C++
- **Stub** (`isStub = true`): Library functions dispatched to runtime handlers via `ps2_syscalls::` or `ps2_stubs::`
- **Skipped** (`isSkipped = true`): Hardware/system functions wrapped with `ps2_stubs::TODO_NAMED()`

Configuration controls this categorization:

```toml
# config.toml structure
[general]
input = "game.elf"
output = "output/"
single_file_output = false

stubs = ["malloc", "printf", "CreateThread@0x00123456"]
skip = ["FlushCache", "DIntr"]

[patches]
instructions = [
  { address = "0x100234", value = "0x00000000" }  # NOP syscall
]

[mmio]
"0x100580" = "0x10008000"  # Instruction at 0x100580 accesses MMIO 0x10008000
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:688-750](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1347-1355](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:1357-1369]()

### Entry Point Discovery

The `discoverAdditionalEntryPoints()` method identifies mid-function jump targets:

1. Scans all decoded instructions for `J`/`JAL` targets
2. Checks if target address falls within an existing function
3. If so, creates an `entry_` function starting at that address
4. Slices instructions from containing function
5. Repeats until no new entries are found

This handles cases where the linker places multiple entry points within a single symbol, common in PS2 executables.

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1241-1263](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:244-513]()

---

## ps2xRuntime Component

The `PS2Runtime` class provides the execution environment for recompiled code:

```mermaid
graph TB
    subgraph RuntimeCore["PS2Runtime Core"]
        Runtime["PS2Runtime"]
        FuncTable["m_functionTable<br/>unordered_map&lt;uint32_t, RecompiledFunction*&gt;"]
        StopFlag["m_stopRequested<br/>atomic&lt;bool&gt;"]
        
        Runtime -->|"contains"| FuncTable
        Runtime -->|"contains"| StopFlag
    end
    
    subgraph CPUState["CPU State"]
        R5900["R5900Context<br/>m_cpuContext"]
        GPRs["r[32]: __m128i<br/>128-bit GPRs"]
        Control["pc, hi, lo, sa"]
        VU0["vu0_vf[32]: __m128<br/>vu0_q, vu0_acc"]
        COP0["cop0_status, cop0_cause<br/>cop0_epc, cop0_index"]
        COP1["f[32]: float<br/>fcr31"]
        COP2["cop2_ccr[32]"]
        
        R5900 -->|"contains"| GPRs
        R5900 -->|"contains"| Control
        R5900 -->|"contains"| VU0
        R5900 -->|"contains"| COP0
        R5900 -->|"contains"| COP1
        R5900 -->|"contains"| COP2
        
        Runtime -->|"m_cpuContext"| R5900
    end
    
    subgraph MemorySubsys["Memory Subsystem"]
        PS2Mem["PS2Memory<br/>m_memory"]
        RDRAM["rdram: uint8_t[PS2_RAM_SIZE]<br/>32MB main memory"]
        Scratch["scratchpad: uint8_t[16KB]"]
        GSVRAM["gs_vram: uint8_t[4MB]"]
        
        PS2Mem -->|"contains"| RDRAM
        PS2Mem -->|"contains"| Scratch
        PS2Mem -->|"contains"| GSVRAM
        
        Runtime -->|"m_memory"| PS2Mem
    end
    
    subgraph GuestHeap["Guest Heap Manager"]
        HeapBlocks["m_guestHeapBlocks<br/>vector&lt;GuestHeapBlock&gt;"]
        HeapBase["m_guestHeapBase"]
        HeapEnd["m_guestHeapEnd"]
        HeapMutex["m_guestHeapMutex"]
        
        Runtime -->|"manages"| HeapBlocks
        Runtime -->|"tracks"| HeapBase
        Runtime -->|"tracks"| HeapEnd
        Runtime -->|"protects with"| HeapMutex
    end
    
    subgraph Execution["Execution Loop"]
        DispatchLoop["dispatchLoop()"]
        LookupFunc["lookupFunction(pc)"]
        Execute["RecompiledFunction(rdram, ctx, runtime)"]
        
        DispatchLoop -->|"loop"| LookupFunc
        LookupFunc -->|"if found"| Execute
        Execute -->|"updates pc"| DispatchLoop
    end
    
    Runtime -->|"calls"| DispatchLoop
    DispatchLoop -->|"reads"| R5900
    LookupFunc -->|"queries"| FuncTable
    Execute -->|"accesses"| PS2Mem
    Execute -->|"modifies"| R5900
    
    style Runtime fill:#e1ffe1,stroke:#333,stroke-width:2px
    style R5900 fill:#ffcccc,stroke:#333,stroke-width:2px
    style PS2Mem fill:#ccffcc,stroke:#333,stroke-width:2px
```

**PS2Runtime Class Structure**

The runtime maintains CPU state in `R5900Context`, guest memory in `PS2Memory`, and the function dispatch table. The execution loop continuously fetches PC and dispatches to recompiled functions.

Sources: [ps2xRuntime/include/ps2_runtime.h:345-504](), [ps2xRuntime/include/ps2_runtime.h:39-160]()

### R5900Context Structure

The `R5900Context` struct mirrors the PS2's Emotion Engine CPU state:

- **General Purpose Registers**: `r[32]` as 128-bit `__m128i` (supporting PS2's 128-bit GPRs)
- **Program Counter**: `pc` (uint32_t)
- **Multiply/Divide**: `hi`, `lo`, `hi1`, `lo1` (64-bit)
- **VU0 Macro Mode**: `vu0_vf[32]` (vector float), `vi[16]` (vector integer), `vu0_acc`, `vu0_q`
- **COP0 System Control**: `cop0_status`, `cop0_cause`, `cop0_epc`, `cop0_entryhi`, etc.
- **COP1 FPU**: `f[32]` (float), `fcr31` (control/status)
- **COP2 VU0 Control**: `cop2_ccr[32]`

Helper functions provide register access:
- `getRegU32(ctx, reg)` - Read GPR as 32-bit unsigned
- `setReturnU32(ctx, value)` - Set `$v0` return register
- `setReturnU64(ctx, value)` - Set 64-bit return (`$v0`/`$v1`)

Sources: [ps2xRuntime/include/ps2_runtime.h:38-160](), [ps2xRuntime/include/ps2_runtime.h:162-189]()

### Memory Management

The `PS2Memory` class provides:

- **Main RAM**: 32MB `rdram` buffer masked to `PS2_RAM_MASK`
- **Scratchpad**: 16KB fast local memory at `PS2_SCRATCHPAD_BASE`
- **GS VRAM**: 4MB graphics memory at `PS2_GS_VRAM_BASE`
- **MMIO Regions**: I/O registers, timers, DMA controllers

The `PS2Runtime` provides access methods that handle address translation and special regions:

- `Load8/Load16/Load32/Load64/Load128()` - Memory loads with MMIO handling
- `Store8/Store16/Store32/Store64/Store128()` - Memory stores with MMIO handling
- `isSpecialAddress()` - Checks for BIOS, scratchpad, I/O, VU memory regions

Guest heap management supports PS2-side dynamic allocation:

- `configureGuestHeap(base, limit)` - Set heap region in guest address space
- `guestMalloc(size, alignment)` - Allocate guest memory, returns guest address
- `guestFree(guestAddr)` - Free guest memory block
- `guestRealloc(guestAddr, newSize)` - Reallocate guest block

Sources: [ps2xRuntime/include/ps2_runtime.h:24](), [ps2xRuntime/include/ps2_runtime.h:391-412](), [ps2xRuntime/include/ps2_runtime.h:414-444](), [ps2xRuntime/include/ps2_runtime.h:453-484]()

### Function Dispatch

The runtime uses a PC-based dispatch model:

1. **Registration**: `registerFunction(address, func)` populates `m_functionTable`
2. **Lookup**: `lookupFunction(pc)` returns `RecompiledFunction*` from table
3. **Execution**: Function pointer is invoked with signature:
   ```cpp
   using RecompiledFunction = void (*)(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
   ```
4. **Dispatch Loop**: `dispatchLoop()` continuously fetches `ctx->pc` and dispatches

The generated `registerAllFunctions()` function in `register_functions.cpp` populates the dispatch table:

```cpp
void registerAllFunctions(PS2Runtime* runtime) {
    runtime->registerFunction(0x00100000, func_main_0x00100000);
    runtime->registerFunction(0x00100120, func_helper_0x00100120);
    // ... all recompiled, stub, and skip functions
}
```

Sources: [ps2xRuntime/include/ps2_runtime.h:365-369](), [ps2xRuntime/include/ps2_runtime.h:398]()

---

## Configuration Layer

The TOML configuration file bridges the analyzer and recompiler:

| Section | Purpose | Example |
|---------|---------|---------|
| `[general]` | Input/output paths, compilation options | `input = "game.elf"`<br/>`output = "output/"`<br/>`single_file_output = false` |
| `stubs` | Functions to dispatch to runtime handlers | `["malloc", "CreateThread@0x123456"]` |
| `skip` | Functions to wrap with TODO stubs | `["FlushCache", "DIntr"]` |
| `[patches]` | Instruction-level replacements | `{ address = "0x100234", value = "0x0" }` |
| `[mmio]` | MMIO access annotations | `"0x100580" = "0x10008000"` |
| `[jump_tables]` | Switch statement jump tables | `[[jump_tables.table]]`<br/>`address = "0x102000"`<br/>`entries = [...]` |

The `ConfigManager` class loads and validates configuration:

- `loadConfig()` - Parses TOML using toml11 library
- Validates address formats and instruction patches
- Resolves function selectors (`"name@0xADDR"` syntax)
- Builds lookup maps for `m_stubFunctions`, `m_skipFunctions`, `m_patches`

Patch policy flags control automatic transformation:

- `patch_syscalls = false` - Preserve `SYSCALL` instructions for runtime handling
- `patch_cop0 = true` - Replace COP0 privileged instructions with NOPs
- `patch_cache = true` - Replace cache control instructions with NOPs

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:688-750](), [ps2xAnalyzer/src/elf_analyzer.cpp:93-300]()

---

## Data Flow Through System

```mermaid
sequenceDiagram
    participant User
    participant Analyzer as ElfAnalyzer
    participant ConfigFile as config.toml
    participant Recomp as PS2Recompiler
    participant CodeGen as CodeGenerator
    participant CppFiles as Generated C++ Files
    participant Compiler as Host C++ Compiler
    participant Runtime as PS2Runtime
    participant Exec as dispatchLoop()
    
    User->>Analyzer: ./ps2_analyzer game.elf config.toml
    activate Analyzer
    Analyzer->>Analyzer: parse()<br/>extractFunctions()
    Analyzer->>Analyzer: analyzeControlFlow()<br/>detectJumpTables()
    Analyzer->>Analyzer: analyzeLibraryFunctions()<br/>categorizeFunction()
    Analyzer->>ConfigFile: generateToml()
    deactivate Analyzer
    
    User->>ConfigFile: Edit stubs/skip/patches
    
    User->>Recomp: ./ps2_recomp config.toml
    activate Recomp
    Recomp->>ConfigFile: loadConfig()
    Recomp->>Recomp: initialize()<br/>parse ELF
    Recomp->>Recomp: recompile()<br/>decodeFunction() for each
    Recomp->>Recomp: discoverAdditionalEntryPoints()<br/>resliceEntryFunctionsImpl()
    
    loop For each function
        alt isStub
            Recomp->>CodeGen: Generate stub wrapper<br/>ps2_syscalls/stubs dispatch
        else isSkipped
            Recomp->>CodeGen: Generate TODO_NAMED wrapper
        else isRecompiled
            Recomp->>CodeGen: generateFunction()<br/>MIPS → C++ translation
        end
    end
    
    Recomp->>CppFiles: Write ps2_recompiled_functions.h/.cpp
    Recomp->>CppFiles: Write ps2_recompiled_stubs.h
    Recomp->>CppFiles: Write register_functions.cpp
    deactivate Recomp
    
    User->>Compiler: Build generated code + ps2xRuntime
    activate Compiler
    Compiler->>Compiler: Compile C++ files with SSE4.1/-msse4.1
    Compiler->>Compiler: Link with Raylib, ELFIO, etc.
    Compiler->>Runtime: Produce executable
    deactivate Compiler
    
    User->>Runtime: Run executable
    activate Runtime
    Runtime->>Runtime: initialize()<br/>loadELF()<br/>registerAllFunctions()
    Runtime->>Exec: run() → dispatchLoop()
    activate Exec
    
    loop Execution
        Exec->>Exec: pc = ctx->pc
        Exec->>Runtime: lookupFunction(pc)
        Runtime->>Exec: RecompiledFunction*
        Exec->>Exec: func(rdram, ctx, runtime)
        Exec->>Exec: Update ctx->pc
        
        opt Memory Access
            Exec->>Runtime: Load/Store operations
        end
        
        opt Syscall
            Exec->>Runtime: handleSyscall(ctx)
        end
    end
    
    deactivate Exec
    deactivate Runtime
```

**Complete Data Flow from Analysis to Execution**

This sequence shows how the user interacts with each tool in sequence: the analyzer produces configuration, the user refines it, the recompiler generates C++ code, the host compiler builds it, and finally the runtime executes the translated code via the dispatch loop.

Sources: [ps2xAnalyzer/src/elf_analyzer.cpp:41-91](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:852-912](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:914-1148]()

---

## Generated Artifacts

The recompiler produces four primary C++ files:

### ps2_recompiled_functions.h

Contains forward declarations for all recompiled functions:

```cpp
#ifndef PS2_RECOMPILED_FUNCTIONS_H
#define PS2_RECOMPILED_FUNCTIONS_H

#include <cstdint>

struct R5900Context;
class PS2Runtime;

void func_main_0x00100000(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
void func_helper_0x00100120(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
void entry_0x00100240_0x00100280(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
// ... all functions

#endif
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1201-1239]()

### ps2_recompiled_functions.cpp

Contains implementations of recompiled functions. In single-file mode, all functions are combined here. Otherwise, each function gets its own `.cpp` file:

```cpp
#include "ps2_recompiled_functions.h"
#include "ps2_runtime_macros.h"
#include "ps2_runtime.h"

void func_main_0x00100000(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime) {
    // Generated C++ code from R5900 instructions
    // Uses PS2_* macros for operations
    // Handles branch delay slots, jump tables, etc.
}
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1037-1086]()

### ps2_recompiled_stubs.h

Contains declarations for stub and skip function wrappers:

```cpp
#pragma once

#include <cstdint>
#include "ps2_runtime.h"
#include "ps2_syscalls.h"

void func_malloc_0x00101000(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
void func_FlushCache_0x00101020(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
// ... all stubs and skips
```

Each stub/skip function body dispatches to the appropriate runtime handler:

```cpp
void func_malloc_0x00101000(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime) {
    const uint32_t __entryPc = ctx->pc;
    ps2_stubs::malloc(rdram, ctx, runtime);  // or ps2_syscalls::CreateThread, etc.
    if (ctx->pc == __entryPc) {
        ctx->pc = getRegU32(ctx, 31);  // Default return via $ra
    }
}
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1150-1199](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:979-1033]()

### register_functions.cpp

Contains the `registerAllFunctions()` implementation that populates the runtime's dispatch table:

```cpp
#include "ps2_runtime.h"
#include "ps2_recompiled_functions.h"

void registerAllFunctions(PS2Runtime* runtime) {
    runtime->registerFunction(0x00100000, func_main_0x00100000);
    runtime->registerFunction(0x00100120, func_helper_0x00100120);
    runtime->registerFunction(0x00100240, entry_0x00100240_0x00100280);
    runtime->registerFunction(0x00101000, func_malloc_0x00101000);
    // ... all functions (recompiled, stubs, skips)
}
```

Sources: [ps2xRecomp/src/lib/ps2_recompiler.cpp:1133-1141]()

---

## Key Interfaces and Types

### Function Type

The `Function` struct represents a function during analysis and recompilation:

```cpp
struct Function {
    std::string name;              // Symbol name or "func_0xADDR"
    uint32_t start;                // Start address
    uint32_t end;                  // End address (exclusive)
    bool isRecompiled;             // True if generating C++ translation
    bool isStub;                   // True if dispatching to stub handler
    bool isSkipped;                // True if wrapping with TODO_NAMED
    std::vector<Instruction> instructions;  // Decoded instructions (analyzer)
};
```

Sources: Referenced in [ps2xRecomp/src/lib/ps2_recompiler.cpp:75-78](), [ps2xRecomp/src/lib/ps2_recompiler.cpp:860-887]()

### Instruction Type

The `Instruction` struct represents a decoded R5900 instruction:

```cpp
struct Instruction {
    uint32_t address;              // Instruction address
    uint32_t raw;                  // Raw 32-bit instruction word
    uint32_t opcode;               // Primary opcode (bits 26-31)
    uint32_t rs, rt, rd;           // Register fields
    uint32_t sa;                   // Shift amount
    uint32_t function;             // Function field (R-type)
    uint32_t immediate;            // 16-bit immediate
    uint32_t target;               // 26-bit jump target
    
    bool isBranch;                 // Branch instruction
    bool isJump;                   // Jump instruction
    bool isCall;                   // JAL/JALR
    bool isReturn;                 // JR $ra
    bool hasDelaySlot;             // Has branch delay slot
    bool isMMI;                    // MMI extension instruction
    bool isVU;                     // VU0 macro mode instruction
    bool isMultimedia;             // MMI or VU instruction
    bool isMmio;                   // Accesses MMIO (from config)
    uint32_t mmioAddress;          // MMIO target address
};
```

Sources: Referenced in [ps2xRecomp/src/lib/ps2_recompiler.cpp:1309-1319](), [ps2xAnalyzer/src/elf_analyzer.cpp:692-693]()

### RecompiledFunction Type

The function pointer type used for all generated functions:

```cpp
using RecompiledFunction = void (*)(uint8_t* rdram, R5900Context* ctx, PS2Runtime* runtime);
```

All generated functions match this signature:
- `rdram`: Pointer to guest main memory (32MB)
- `ctx`: Pointer to CPU state (registers, PC, coprocessor state)
- `runtime`: Pointer to runtime services (syscalls, memory management, dispatch)

Sources: [ps2xRuntime/include/ps2_runtime.h:365]()

### Section and Symbol Types

The `Section` struct represents ELF sections:

```cpp
struct Section {
    std::string name;              // Section name (.text, .data, etc.)
    uint32_t address;              // Load address
    uint32_t size;                 // Size in bytes
    bool isCode;                   // True for executable sections
    bool isBSS;                    // True for BSS sections
};
```

The `Symbol` struct represents ELF symbols:

```cpp
struct Symbol {
    std::string name;              // Symbol name
    uint32_t address;              // Symbol address
    uint32_t size;                 // Symbol size
    bool isFunction;               // True for function symbols
};
```

Sources: Referenced in [ps2xRecomp/src/lib/ps2_recompiler.cpp:749-752](), [ps2xAnalyzer/src/elf_analyzer.cpp:52-54]()

---

## Summary

The PS2Recomp system architecture implements a three-stage pipeline:

1. **ElfAnalyzer** extracts and analyzes functions, identifying patterns and generating initial configuration
2. **PS2Recompiler** translates R5900 machine code to C++ based on configuration, categorizing functions and discovering entry points
3. **PS2Runtime** executes recompiled code via PC-based dispatch, providing CPU state, memory management, and system services

The configuration layer provides manual control over the recompilation strategy, allowing users to refine stub/skip categorization and apply instruction patches. Generated C++ files link with the runtime to produce a native executable that can run PS2 software on the host platform.

For detailed information on each component, see [ps2xAnalyzer](#4), [ps2xRecomp](#5), and [ps2xRuntime](#6).

---

