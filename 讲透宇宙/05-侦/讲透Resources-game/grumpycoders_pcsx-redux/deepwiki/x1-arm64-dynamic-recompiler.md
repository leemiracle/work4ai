<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · extra page ARM64 Dynamic Recompiler · fetched 2026-11-16 -->

# ARM64 Dynamic Recompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/DynaRec_aa64/emitter.h](src/core/DynaRec_aa64/emitter.h)
- [src/core/DynaRec_aa64/gte_aa64.cc](src/core/DynaRec_aa64/gte_aa64.cc)
- [src/core/DynaRec_aa64/instructions.cc](src/core/DynaRec_aa64/instructions.cc)
- [src/core/DynaRec_aa64/recompiler.cc](src/core/DynaRec_aa64/recompiler.cc)
- [src/core/DynaRec_aa64/recompiler.h](src/core/DynaRec_aa64/recompiler.h)
- [src/core/DynaRec_aa64/regAllocation.cc](src/core/DynaRec_aa64/regAllocation.cc)
- [src/core/DynaRec_aa64/regAllocation.h](src/core/DynaRec_aa64/regAllocation.h)

</details>



This document covers the ARM64 dynamic recompiler implementation in PCSX-Redux, which provides Just-In-Time (JIT) compilation of MIPS R3000A instructions to ARM64 machine code for improved emulation performance on ARM64 platforms like Apple Silicon Macs.

For information about the x86-64 dynamic recompiler, see [x86-64 Dynamic Recompiler](#2.1.2). For details about the interpreted CPU implementation, see [Interpreted CPU](#2.1.1).

## Overview

The ARM64 dynamic recompiler (`DynaRecCPU`) translates PlayStation MIPS R3000A instructions to native ARM64 code at runtime. It operates on basic blocks of instructions, performing optimizations like constant propagation and register allocation to achieve performance improvements over interpretation.

**Core Architecture**

```mermaid
graph TB
    subgraph "MIPS Guest Code"
        MIPS["MIPS R3000A Instructions"]
    end
    
    subgraph "Dynamic Recompiler Core"
        DynaRecCPU["DynaRecCPU Class"]
        BlockCompiler["Block Compiler"]
        RegAlloc["Register Allocator"] 
        Optimizer["Constant Propagation"]
    end
    
    subgraph "Code Generation"
        Emitter["Emitter (VIXL Wrapper)"]
        CodeCache["JIT Code Cache"]
        Dispatcher["Assembly Dispatcher"]
    end
    
    subgraph "ARM64 Host Code"
        ARM64["Native ARM64 Instructions"]
    end
    
    MIPS --> DynaRecCPU
    DynaRecCPU --> BlockCompiler
    BlockCompiler --> RegAlloc
    BlockCompiler --> Optimizer
    BlockCompiler --> Emitter
    Emitter --> CodeCache
    CodeCache --> Dispatcher
    Dispatcher --> ARM64
```

Sources: [src/core/DynaRec_aa64/recompiler.h:113-153](), [src/core/DynaRec_aa64/recompiler.cc:24-93]()

## Class Structure

The `DynaRecCPU` class inherits from `R3000Acpu` and manages the entire JIT lifecycle, from memory allocation to code emission.

**DynaRecCPU Components**

```mermaid
graph TB
    subgraph "DynaRecCPU Class"
        Core["DynaRecCPU"] 
        
        subgraph "Code Generation"
            Emitter["Emitter gen"]
            Dispatcher["m_dispatcher"]
            ReturnBlock["m_returnFromBlock"]
            UncompiledBlock["m_uncompiledBlock"]
            InvalidBlock["m_invalidBlock"]
        end
        
        subgraph "Memory Management"
            RecompilerLUT["m_recompilerLUT"]
            RAMBlocks["m_ramBlocks"]
            BIOSBlocks["m_biosBlocks"]
            DummyBlocks["m_dummyBlocks"]
        end
        
        subgraph "Register State"
            GPRs["m_gprs[32]"]
            HostCache["m_hostRegisterCache[16]"]
        end
    end
    
    Core --> Emitter
    Core --> RecompilerLUT
    Core --> GPRs
```

Sources: [src/core/DynaRec_aa64/recompiler.h:113-153](), [src/core/DynaRec_aa64/recompiler.cc:24-93]()

## Memory Layout and Block Management

The recompiler divides the 32-bit address space into 64KB pages and maintains lookup tables for compiled code blocks.

| Component | Purpose | Size |
|-----------|---------|------|
| `m_recompilerLUT` | Page-level lookup table | 0x10000 entries |
| `m_ramBlocks` | Compiled RAM blocks | `m_ramSize` / 4 entries |
| `m_biosBlocks` | Compiled BIOS blocks | 0x80000 / 4 entries |
| `m_dummyBlocks` | Invalid page placeholders | 0x10000 / 4 entries |

**Block Lookup Process**

```mermaid
graph LR
    PC["Program Counter"] --> PageIndex["PC >> 16"]
    PC --> BlockOffset["(PC & 0xFFFF) >> 2"]
    PageIndex --> LUT["m_recompilerLUT[page]"]
    LUT --> BasePage["Base Page Pointer"]
    BasePage --> BlockPtr["base[offset]"]
    BlockOffset --> BlockPtr
    BlockPtr --> CompiledCode["Compiled ARM64 Code"]
```

Sources: [src/core/DynaRec_aa64/recompiler.cc:35-63](), [src/core/DynaRec_aa64/recompiler.cc:110-115]()

## Register Allocation System

The ARM64 recompiler uses a register allocation system that maps MIPS guest registers to ARM64 host registers with writeback tracking and constant propagation.

**Register Allocation Strategy**

```mermaid
graph TB
    subgraph "Host Registers"
        NonVol["Non-Volatile Registers<br/>w21-w28 (8 regs)"]
        Vol["Volatile Registers<br/>w9-w15 (7 regs)"]
        Special["Special Registers<br/>x19: contextPointer<br/>x20: runningPointer"]
    end
    
    subgraph "Guest Register States"
        Const["Constant<br/>val + state"]
        Alloc["Allocated<br/>+ writeback flag"]
        Unknown["Unknown<br/>needs loading"]
    end
    
    subgraph "Allocation Process"
        Check["Check if allocated"]
        Overflow["Cache overflow?"]
        Spill["spillRegisterCache()"]
        Reserve["reserveReg()"]
    end
    
    Check --> Overflow
    Overflow --> Spill
    Spill --> Reserve
    Reserve --> NonVol
    NonVol --> Vol
```

Sources: [src/core/DynaRec_aa64/regAllocation.h:32-44](), [src/core/DynaRec_aa64/regAllocation.cc:30-139]()

## Code Generation and Emitter

The `Emitter` class wraps the VIXL ARM64 assembler library and provides helper methods for common code generation patterns, such as optimized immediate handling.

**Emitter Class Features**

| Method | Purpose | Usage |
|--------|---------|-------|
| `moveAndAdd()` | Optimized add with immediate | Address calculations [src/core/DynaRec_aa64/emitter.h:117-123]() |
| `andImm()` | Optimized bitwise AND (Uxtb/Uxth) | Masking operations [src/core/DynaRec_aa64/emitter.h:127-142]() |
| `orImm()` | Optimized bitwise OR | Flag setting [src/core/DynaRec_aa64/emitter.h:145-158]() |
| `reverseSub()` | Reverse subtraction (Neg optimization) | Negation optimization [src/core/DynaRec_aa64/emitter.h:162-169]() |
| `breakpoint()` | Emit ARM64 `Brk(0)` | Debugging [src/core/DynaRec_aa64/emitter.h:172]() |

Sources: [src/core/DynaRec_aa64/emitter.h:40-173]()

## Instruction Recompilation

Individual MIPS instructions are recompiled through dedicated handler functions that emit equivalent ARM64 code sequences.

**Instruction Handler Pattern**

```mermaid
graph LR
    Fetch["Fetch MIPS Instruction"] --> Decode["m_recSPC[code & 0x3F]"]
    Decode --> Handler["recXXX(code)"]
    Handler --> CheckConst["Check constant operands"]
    CheckConst --> Optimize["Apply optimizations"]
    Optimize --> AllocRegs["Allocate registers"]
    AllocRegs --> EmitCode["Emit ARM64 code"]
    EmitCode --> UpdateState["Update register state"]
```

**Example: ADDU Instruction Compilation**
The `recADDU` function demonstrates constant folding and register allocation:
1. **Constant Propagation**: If `Rs` and `Rt` are constant, the result is computed at compile-time using `markConst` [src/core/DynaRec_aa64/instructions.cc:43-44]().
2. **Immediate Optimization**: If only one operand is constant, `gen.moveAndAdd` is used [src/core/DynaRec_aa64/instructions.cc:45-50]().
3. **General Case**: Both registers are allocated and a native `Add` is emitted [src/core/DynaRec_aa64/instructions.cc:52-53]().

Sources: [src/core/DynaRec_aa64/instructions.cc:39-55](), [src/core/DynaRec_aa64/instructions.cc:31-34]()

## Block Compilation Process

**Compilation Workflow**

```mermaid
graph TB
    Start["recompile()"] --> Setup["Initialize block state"]
    Setup --> Loop["Compilation loop"]
    
    subgraph "Per Instruction"
        Fetch["Fetch instruction"]
        DecodeExec["Decode & execute handler"]
        CheckDelay["Check delay slot"]
        CheckStop["Check stop conditions"]
    end
    
    Loop --> Fetch
    Fetch --> DecodeExec
    DecodeExec --> CheckDelay
    CheckDelay --> CheckStop
    CheckStop --> Loop
```

**Block Termination Conditions**
Blocks stop compiling when a branch/jump is encountered (`m_stopCompiling`), when the instruction count reaches `MAX_BLOCK_SIZE` (50), or after a delay slot has been processed.

Sources: [src/core/DynaRec_aa64/recompiler.h:133-142](), [src/core/DynaRec_aa64/instructions.cc:119-154]()

## Dispatcher and Execution Flow

The assembly dispatcher manages the transition between the C++ emulator state and the JIT-compiled code cache.

**Dispatcher Components**

```mermaid
graph TB
    Entry["Dispatcher Entry"] --> SaveRegs["Save ARM64 registers"]
    SaveRegs --> LoadContext["Load context pointer"]
    LoadContext --> BlockLookup["emitBlockLookup()"]
    
    subgraph "Block Execution"
        Execute["Execute compiled block"]
        Return["Return to dispatcher"]
    end
    
    BlockLookup --> Execute
    Execute --> Return
```

The `emitDispatcher` function handles the backup of non-volatile registers and sets up `contextPointer` (`x19`) to point to the `DynaRecCPU` instance.

Sources: [src/core/DynaRec_aa64/recompiler.cc:161-165](), [src/core/DynaRec_aa64/regAllocation.h:32-33]()

## GTE Instruction Support

The Graphics Transform Engine (GTE) instructions are recompiled with specific handling for sign-extension and flag calculations.

**GTE Instruction Handling**
- `recCTC2`: Handles GTE control register writes. Special logic exists for register 31 (FLAG) to calculate the error flag based on overflow conditions [src/core/DynaRec_aa64/gte_aa64.cc:56-117]().
- `recMTC2`: Handles data register writes. For example, writing to register 28 (IRGB) triggers a decomposition into IR1, IR2, and IR3 values [src/core/DynaRec_aa64/gte_aa64.cc:119-160]().

Sources: [src/core/DynaRec_aa64/gte_aa64.cc:27-163]()

## Performance Optimizations

**Constant Propagation**
The register tracking structures check whether a register's value is known at compile time. This allows the recompiler to skip code emission for instructions like `ADDIU` or `ANDI` when operands are known [src/core/DynaRec_aa64/instructions.cc:57-77]().

**Register Allocation Preferences**
The allocator prefers non-volatile registers (`w21-w28`) first to reduce the need for spills during calls to C++ wrappers (like memory reads/writes) [src/core/DynaRec_aa64/regAllocation.h:37-44]().

**Block Linking**
The system supports direct block linking via the recompiler LUT to avoid returning to the dispatcher for sequential blocks [src/core/DynaRec_aa64/recompiler.cc:146-159]().

Sources: [src/core/DynaRec_aa64/recompiler.cc:146-159](), [src/core/DynaRec_aa64/regAllocation.cc:77-114]()

---

