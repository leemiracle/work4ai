<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · extra page x86-64 Dynamic Recompiler · fetched 2026-11-16 -->

# x86-64 Dynamic Recompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/DynaRec_x64/emitter.h](src/core/DynaRec_x64/emitter.h)
- [src/core/DynaRec_x64/gte_x64.cc](src/core/DynaRec_x64/gte_x64.cc)
- [src/core/DynaRec_x64/instructions.cc](src/core/DynaRec_x64/instructions.cc)
- [src/core/DynaRec_x64/recompiler.cc](src/core/DynaRec_x64/recompiler.cc)
- [src/core/DynaRec_x64/recompiler.h](src/core/DynaRec_x64/recompiler.h)
- [src/core/DynaRec_x64/regAllocation.cc](src/core/DynaRec_x64/regAllocation.cc)
- [src/core/DynaRec_x64/regAllocation.h](src/core/DynaRec_x64/regAllocation.h)
- [src/core/DynaRec_x64/symbols.cc](src/core/DynaRec_x64/symbols.cc)

</details>



## Purpose and Scope

The x86-64 dynamic recompiler (`DynaRecCPU`) is a Just-In-Time (JIT) compilation subsystem that translates MIPS R3000A machine code into native x86-64 instructions at runtime [src/core/DynaRec_x64/recompiler.h:114](). By replacing instruction interpretation with direct native execution, it achieves high performance for PlayStation 1 emulation. This page covers its Look-Up Table (LUT) block cache architecture, register allocation strategies, constant propagation, load delay emulation, Geometry Transformation Engine (GTE) integration, and block linking mechanisms.

Sources: [src/core/DynaRec_x64/recompiler.h:114]()

---

## Architecture Overview

The recompiler is implemented as `DynaRecCPU`, inheriting from `PCSX::R3000Acpu` [src/core/DynaRec_x64/recompiler.h:114](). It leverages the `Xbyak` assembler library (`Emitter`) to emit machine code directly into a pre-allocated 32MB executable code cache (`s_codeCache`) [src/core/DynaRec_x64/emitter.h:34-46]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        DynaRecCPU["DynaRecCPU"]
        Emitter["Emitter"]
        CodeCache["s_codeCache"]
        RecompilerLUT["m_recompilerLUT"]
        RamBlocks["m_ramBlocks"]
        BiosBlocks["m_biosBlocks"]
        Dispatcher["m_dispatcher"]
    end

    subgraph "Natural Language Space"
        JITPipeline["JIT Compilation Pipeline"]
        MemoryMapping["64KB Page LUT Mapping"]
        NativeExecution["Native x86-64 Execution"]
    end

    JITPipeline --> DynaRecCPU
    DynaRecCPU --> Emitter
    Emitter --> CodeCache
    MemoryMapping --> RecompilerLUT
    RecompilerLUT --> RamBlocks
    RecompilerLUT --> BiosBlocks
    NativeExecution --> Dispatcher
```

Sources: [src/core/DynaRec_x64/recompiler.h:114-135](), [src/core/DynaRec_x64/emitter.h:34-46](), [src/core/DynaRec_x64/recompiler.cc:36-64]()

---

## Compilation Pipeline and LUT-Based Block Cache

When the emulator encounters an uncompiled PC address, control transfers to the assembly dispatcher (`m_dispatcher`), which resolves the block via the recompiler Look-Up Table (`m_recompilerLUT`) [src/core/DynaRec_x64/recompiler.cc:36-64,155-169]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        LUT["DynaRecCPU::getBlockPointer"]
        Compile["DynaRecCPU::compile"]
        RecLoop["DynaRecCPU::recXXX"]
        Flush["DynaRecCPU::flushRegs"]
        Link["DynaRecCPU::patchBlockLinking"]
    end

    Start["PC Execution"] --> LUT
    LUT -->|Miss| Compile
    Compile --> RecLoop
    RecLoop -->|End of Block| Flush
    Flush --> Link
    Link --> NativeCode["Emitted x86-64 Code"]
```

Sources: [src/core/DynaRec_x64/recompiler.cc:36-64,119-124,319-466,495-532]()

The address space is partitioned into 64KB pages mapped in `m_recompilerLUT`, pointing to arrays of `DynarecCallback` pointers (`m_ramBlocks` and `m_biosBlocks`) [src/core/DynaRec_x64/recompiler.cc:36-64]().

Sources: [src/core/DynaRec_x64/recompiler.cc:36-64]()

---

## Register Allocation

`DynaRecCPU` maps MIPS General Purpose Registers (GPRs) to host x86-64 registers. Non-volatile registers are prioritized to minimize push/pop overhead across block boundaries [src/core/DynaRec_x64/regAllocation.h:31-48]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        ReserveReg["DynaRecCPU::reserveReg"]
        FlushRegs["DynaRecCPU::flushRegs"]
        SpillCache["DynaRecCPU::spillRegisterCache"]
        PrepCall["DynaRecCPU::prepareForCall"]
    end

    subgraph "Natural Language Space"
        NonVolatile["Non-volatile Host Regs First"]
        Volatile["Volatile Host Regs as Needed"]
        SpillSpd["Spill to Guest Context on Overflow"]
    end

    NonVolatile --> ReserveReg
    Volatile --> ReserveReg
    ReserveReg --> SpillCache
    SpillCache --> FlushRegs
    PrepCall --> SpillCache
```

Sources: [src/core/DynaRec_x64/regAllocation.cc:31-122](), [src/core/DynaRec_x64/regAllocation.h:30-77]()

---

## Optimization Features

### Constant Propagation
The recompiler tracks constant states via `RegState::Constant`. Operations with compile-time constants are folded directly during JIT translation [src/core/DynaRec_x64/recompiler.h:156](), [src/core/DynaRec_x64/instructions.cc:32-47]().

### Block Linking
`DynaRecCPU::patchBlockLinking()` patches jump instructions at block terminals to link consecutive basic blocks directly without returning to the dispatcher [src/core/DynaRec_x64/recompiler.cc:495-532]().

Sources: [src/core/DynaRec_x64/recompiler.h:156](), [src/core/DynaRec_x64/instructions.cc:32-47](), [src/core/DynaRec_x64/recompiler.cc:495-532]()

---

## Load Delay Slot Emulation

MIPS load instructions possess a 1-instruction load delay slot. `DynaRecCPU` manages this using `m_runtimeLoadDelay` for cross-block delays and internal state tracking for intra-block hazards [src/core/DynaRec_x64/recompiler.h:146-152]().

Sources: [src/core/DynaRec_x64/recompiler.h:146-152]()

---

## GTE Integration

Geometry Transformation Engine (COP2) instructions are recompiled via `DynaRecCPU::recCOP2` and `gte_x64.cc` [src/core/DynaRec_x64/gte_x64.cc:27-55](). It handles pipeline stalls using `DynaRecCPU::emitStallUntil` referencing `GTE_READY_OFFSET` [src/core/DynaRec_x64/gte_x64.cc:30-41]().

Sources: [src/core/DynaRec_x64/gte_x64.cc:27-55]()

---

## Debugging and Profiling

`DynaRecCPU::makeSymbols` exports register layouts and wrapper pointers (`read32Wrapper`, `write32Wrapper`) to map memory addresses for external debuggers [src/core/DynaRec_x64/symbols.cc:41-116]().

Sources: [src/core/DynaRec_x64/symbols.cc:41-116]()

---

