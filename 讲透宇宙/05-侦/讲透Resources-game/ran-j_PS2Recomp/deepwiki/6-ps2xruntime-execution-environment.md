<!-- source: DeepWiki mcp.deepwiki.com · repo ran-j/PS2Recomp · page 6 ps2xRuntime: Execution Environment · fetched 2026-11-16 -->

# ps2xRuntime: Execution Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)
- [ps2xRuntime/src/lib/ps2_runtime.cpp](ps2xRuntime/src/lib/ps2_runtime.cpp)

</details>



The ps2xRuntime component provides the execution environment for running recompiled PlayStation 2 code on native x86/x64 and ARM64 platforms. This runtime system acts as the bridge between generated C++ code (produced by ps2xRecomp) and the PlayStation 2 hardware abstraction, managing CPU state, memory, system services, and hardware emulation.

## Overview

The runtime system consists of several integrated subsystems, each documented in detail in the following child pages:

- **[6.1 Runtime Core and R5900Context](#6.1)** - CPU state management and main dispatch loop
- **[6.2 Memory Management](#6.2)** - RDRAM, scratchpad, guest heap allocation
- **[6.3 System Services and Syscalls](#6.3)** - Thread management, I/O, semaphores
- **[6.4 Stub Handlers](#6.4)** - Library function stubs and unimplemented function handling
- **[6.5 ELF Loading and Function Registration](#6.5)** - Binary loading and function dispatch table
- **[6.6 Exception Handling](#6.6)** - TLB, address errors, integer overflow
- **[6.7 Graphics and Frame Rendering](#6.7)** - GS emulation and Raylib integration

This page provides an architectural overview of how these subsystems work together to enable PS2 code execution.

## Runtime System Architecture

The ps2xRuntime provides a complete PlayStation 2 hardware abstraction layer centered around the `PS2Runtime` class. This class orchestrates all execution activities by managing the CPU context (`R5900Context`), memory subsystem (`PS2Memory`), and the function dispatch table (`m_functionTable`).

**PS2Runtime Core Architecture**

```mermaid
graph TB
    subgraph Generated["Generated Code Layer"]
        GenFunc["RecompiledFunction<br/>(rdram, ctx, runtime)"]
        RegFunc["registerAllFunctions()"]
    end
    
    subgraph Runtime["PS2Runtime Class"]
        PS2RT["PS2Runtime"]
        FuncTable["m_functionTable<br/>unordered_map<uint32_t, RecompiledFunction>"]
        DispatchLoop["dispatchLoop()"]
        SysHandler["handleSyscall()<br/>handleBreak()<br/>SignalException()"]
    end
    
    subgraph State["CPU State"]
        Context["R5900Context<br/>m_cpuContext"]
        GPR["r[32]: __m128i"]
        PC["pc: uint32_t"]
        COP0["cop0_status<br/>cop0_cause<br/>cop0_epc"]
        VU0["vu0_vf[32]: __m128"]
    end
    
    subgraph Memory["Memory Subsystem"]
        PS2Mem["PS2Memory<br/>m_memory"]
        RDRAM["RDRAM: 32MB"]
        Scratch["Scratchpad: 16KB"]
        GSVRAM["GS VRAM: 4MB"]
        Heap["GuestHeapBlock[]<br/>m_guestHeapBlocks"]
    end
    
    subgraph Hardware["Hardware Emulation"]
        GS["GSRegisters"]
        VIF["VIFRegisters"]
        DMA["DMARegisters"]
    end
    
    RegFunc --> FuncTable
    GenFunc --> DispatchLoop
    DispatchLoop --> FuncTable
    DispatchLoop --> Context
    GenFunc --> Context
    GenFunc --> PS2Mem
    GenFunc --> SysHandler
    
    PS2RT --> Context
    PS2RT --> PS2Mem
    PS2RT --> FuncTable
    PS2RT --> DispatchLoop
    PS2RT --> SysHandler
    
    Context --> GPR
    Context --> PC
    Context --> COP0
    Context --> VU0
    
    PS2Mem --> RDRAM
    PS2Mem --> Scratch
    PS2Mem --> GSVRAM
    PS2Mem --> Heap
    PS2Mem --> GS
    PS2Mem --> VIF
    PS2Mem --> DMA
```

Sources: [ps2xRuntime/include/ps2_runtime.h:345-504](), [ps2xRuntime/include/ps2_runtime.h:39-160](), [ps2xRuntime/src/lib/ps2_runtime.cpp:242-273]()

## Core Components

The runtime is implemented through three primary components, each with distinct responsibilities:

### PS2Runtime Class

The `PS2Runtime` class is the central orchestrator that manages all aspects of PS2 program execution. It maintains ownership of the CPU context, memory subsystem, and function dispatch table.

**Key Member Variables:**

| Member | Type | Purpose |
|--------|------|---------|
| `m_cpuContext` | `R5900Context` | Complete CPU state including registers |
| `m_memory` | `PS2Memory` | Memory subsystem and hardware registers |
| `m_functionTable` | `unordered_map<uint32_t, RecompiledFunction>` | Function dispatch by address |
| `m_guestHeapBlocks` | `vector<GuestHeapBlock>` | Guest heap allocation tracking |
| `m_loadedModules` | `vector<LoadedModule>` | Loaded ELF module metadata |
| `m_stopRequested` | `atomic<bool>` | Execution control flag |

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `initialize()` | Initialize memory and Raylib window |
| `loadELF()` | Load PS2 ELF binary into memory |
| `registerFunction()` | Register recompiled function by address |
| `lookupFunction()` | Retrieve function pointer for execution |
| `dispatchLoop()` | Main execution loop (see [6.1](#6.1)) |
| `handleSyscall()` | System call dispatcher (see [6.3](#6.3)) |
| `Load8/16/32/64/128()` | Memory read operations with exception handling |
| `Store8/16/32/64/128()` | Memory write operations with exception handling |
| `guestMalloc/Free()` | Guest heap management (see [6.2](#6.2)) |

Sources: [ps2xRuntime/include/ps2_runtime.h:345-504](), [ps2xRuntime/src/lib/ps2_runtime.cpp:242-273]()

### R5900Context Structure

The `R5900Context` structure maintains the complete CPU state for the PlayStation 2's R5900 processor. This includes 128-bit general-purpose registers, floating-point unit state, VU0 macro mode registers, and COP0 system control registers. See [6.1 Runtime Core and R5900Context](#6.1) for detailed documentation.

**Register Categories:**

| Category | Count | Type | Purpose |
|----------|-------|------|---------|
| `r[32]` | 32 | `__m128i` | 128-bit general purpose registers |
| `f[32]` | 32 | `float` | FPU floating-point registers |
| `vu0_vf[32]` | 32 | `__m128` | VU0 vector float registers |
| `vi[16]` | 16 | `uint16_t` | VU0 vector integer registers |
| `cop0_*` | 20+ | `uint32_t` | System control and TLB registers |
| Control regs | 6 | Various | `pc`, `hi`, `lo`, `hi1`, `lo1`, `sa` |

Sources: [ps2xRuntime/include/ps2_runtime.h:39-160]()

### PS2Memory Class

The `PS2Memory` class provides the memory abstraction layer, managing RDRAM, scratchpad, hardware registers, and address translation. See [6.2 Memory Management](#6.2) for detailed documentation on memory layout, guest heap allocation, and MMIO handling.

Sources: [ps2xRuntime/include/ps2_memory.h]() (referenced but not provided in files)

## Execution Model

The runtime uses a function table-based dispatch model where each recompiled function is registered by its original PS2 address. During execution, the `dispatchLoop()` continuously fetches the program counter, looks up the corresponding recompiled function, and executes it. This model maintains the original program structure while enabling native execution speeds.

**Execution Flow**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant RT as "PS2Runtime"
    participant RegFuncs as "registerAllFunctions()"
    participant Loop as "dispatchLoop()"
    participant FTable as "m_functionTable"
    participant Func as "RecompiledFunction"
    participant CTX as "R5900Context"
    
    Main->>RT: initialize()
    Main->>RT: loadELF(elfPath)
    RT->>CTX: pc = header.entry
    
    Main->>RegFuncs: Register all functions
    loop For each function
        RegFuncs->>RT: registerFunction(addr, func)
        RT->>FTable: m_functionTable[addr] = func
    end
    
    Main->>RT: run()
    RT->>Loop: dispatchLoop(rdram, ctx)
    
    loop Until stop requested
        Loop->>CTX: Read pc
        Loop->>FTable: lookupFunction(pc)
        FTable-->>Loop: Return func pointer
        Loop->>Func: func(rdram, ctx, runtime)
        Func->>CTX: Update pc (jump/branch)
        Func->>CTX: Modify registers
        Func-->>Loop: Return
    end
    
    Loop-->>RT: Exit loop
    RT-->>Main: Execution complete
```

**Function Dispatch Mechanism**

The `lookupFunction()` method performs address-based dispatch:

```cpp
// ps2xRuntime/src/lib/ps2_runtime.cpp:582-600
RecompiledFunction lookupFunction(uint32_t address) {
    auto it = m_functionTable.find(address);
    if (it != m_functionTable.end()) {
        return it->second;
    }
    // Returns default error handler if function not found
}
```

The `dispatchLoop()` is documented in detail in [6.1 Runtime Core and R5900Context](#6.1).

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:1151-1191](), [ps2xRuntime/src/lib/ps2_runtime.cpp:572-600](), [ps2xRuntime/src/lib/ps2_runtime.cpp:1344-1476]()

## PS2 Address Space and Memory Regions

The runtime implements the complete PS2 memory map, including RDRAM, scratchpad, hardware registers, and memory-mapped I/O. The `PS2Memory` class handles address translation and provides transparent access to all memory regions. See [6.2 Memory Management](#6.2) for complete documentation.

**PS2 Memory Map**

| Address Range | Region | Size | Purpose |
|---------------|--------|------|---------|
| `0x00000000 - 0x01FFFFFF` | RDRAM | 32 MB | Main system memory |
| `0x70000000 - 0x70003FFF` | Scratchpad | 16 KB | Fast local memory |
| `0x10000000 - 0x1000FFFF` | EE I/O | 64 KB | Timers, DMAC, INTC |
| `0x11000000 - 0x11001FFF` | VU0 Code | 8 KB | VU0 microcode memory |
| `0x11004000 - 0x11004FFF` | VU0 Data | 4 KB | VU0 data memory |
| `0x11008000 - 0x1100BFFF` | VU1 Code | 16 KB | VU1 microcode memory |
| `0x1100C000 - 0x1100FFFF` | VU1 Data | 16 KB | VU1 data memory |
| `0x12000000 - 0x12001FFF` | GS Privileged | 8 KB | Graphics Synthesizer registers |
| `0x1FC00000 - 0x1FFFFFFF` | BIOS | 4 MB | System BIOS ROM |

**Special Address Detection**

The `isSpecialAddress()` method identifies addresses requiring special handling:

```cpp
// ps2xRuntime/include/ps2_runtime.h:414-444
static inline bool isSpecialAddress(uint32_t addr) {
    // BIOS, Scratchpad, EE MMIO, GS registers, VU memory, etc.
}
```

The Graphics Synthesizer, VIF, and DMA register emulation is documented in [6.7 Graphics and Frame Rendering](#6.7).

Sources: [ps2xRuntime/include/ps2_runtime.h:414-444](), [ps2xRuntime/include/ps2_memory.h]() (definitions referenced)

## ELF Loading and Initialization

The runtime loads PS2 ELF executables using the `loadELF()` method, which parses the ELF structure, loads program segments into memory, and initializes the CPU context. This process is documented in detail in [6.5 ELF Loading and Function Registration](#6.5).

**ELF Loading Process**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant RT as "PS2Runtime"
    participant ELF as "ELF File"
    participant MEM as "PS2Memory"
    participant CTX as "R5900Context"
    
    Main->>RT: loadELF(elfPath)
    RT->>RT: configureIoPathsFromElf()
    RT->>ELF: Open and read ElfHeader
    
    alt Valid ELF
        RT->>CTX: Set pc = header.entry
        
        loop For each PT_LOAD segment
            RT->>ELF: Read ProgramHeader
            RT->>MEM: translateAddress(ph.vaddr)
            RT->>MEM: Copy segment data to RDRAM/Scratchpad
            
            alt Executable segment
                RT->>MEM: registerCodeRegion(vaddr, end)
            end
        end
        
        RT->>RT: Calculate suggested heap base
        RT->>RT: Apply game-specific overrides
        RT-->>Main: Return success
    else Invalid ELF
        RT-->>Main: Return failure
    end
```

**Program Segment Loading**

The loader handles multiple segment types and memory regions:

```cpp
// ps2xRuntime/src/lib/ps2_runtime.cpp:358-474
for (uint16_t i = 0; i < header.phnum; i++) {
    if (ph.type != PT_LOAD || ph.memsz == 0u) continue;
    
    // Translate virtual address to physical
    uint32_t physAddr = m_memory.translateAddress(ph.vaddr);
    
    // Determine destination (RDRAM or Scratchpad)
    uint8_t *dest = scratch ? m_memory.getScratchpad() 
                            : m_memory.getRDRAM();
    
    // Load file data and zero BSS
    // Register executable regions for code execution
}
```

Sources: [ps2xRuntime/src/lib/ps2_runtime.cpp:290-515](), [ps2xRuntime/src/lib/ps2_runtime.cpp:358-474]()

## Integration with Generated Code

The runtime provides the execution environment for C++ code generated by the ps2xRecomp static recompiler. Generated functions follow a specific calling convention and interact with the runtime through well-defined interfaces.

**Generated Code Integration Pattern**

```mermaid
graph TB
    subgraph "Generated C++ Function"
        A["RecompiledFunction"] --> B["(uint8_t* rdram,<br/>R5900Context* ctx,<br/>PS2Runtime* runtime)"]
        B --> C["Access CPU registers<br/>via ctx->r[n]"]
        B --> D["Memory operations<br/>via rdram pointer"]
        B --> E["System calls<br/>via runtime methods"]
    end
    
    subgraph "Runtime Interface Methods"
        F["handleSyscall()"] --> G["System call dispatch"]
        H["handleBreak()"] --> I["Debug breakpoints"]
        J["SignalException()"] --> K["Exception handling"]
        L["executeVU0Microprogram()"] --> M["VU0 execution"]
    end
    
    subgraph "Helper Functions"
        N["getRegU32(ctx, reg)"] --> O["Register value extraction"]
        P["setReturnU32(ctx, val)"] --> Q["Return value setting"]
        R["getMemPtr(rdram, addr)"] --> S["Memory pointer calculation"]
    end
    
    C --> N
    C --> P
    D --> R
    E --> F
    E --> H
    E --> J
    E --> L
```

Sources: [ps2xRuntime/include/ps2_runtime.h:387](), [ps2xRuntime/include/ps2_runtime.h:201-229](), [ps2xRuntime/src/ps2_runtime.cpp:200-253]()

---

