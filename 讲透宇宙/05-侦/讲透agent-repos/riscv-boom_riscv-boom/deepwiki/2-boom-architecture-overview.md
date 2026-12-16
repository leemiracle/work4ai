<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-boom/riscv-boom · page 2 BOOM Architecture Overview · fetched 2026-11-19 -->

# BOOM Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/sections/bibliography/bibliography.bib](docs/sections/bibliography/bibliography.bib)
- [docs/sections/decode-stage.rst](docs/sections/decode-stage.rst)
- [docs/sections/execution-stages.rst](docs/sections/execution-stages.rst)
- [docs/sections/future-work.rst](docs/sections/future-work.rst)
- [docs/sections/intro-overview/boom.rst](docs/sections/intro-overview/boom.rst)
- [docs/sections/issue-units.rst](docs/sections/issue-units.rst)
- [docs/sections/load-store-unit.rst](docs/sections/load-store-unit.rst)
- [docs/sections/memory-system.rst](docs/sections/memory-system.rst)
- [docs/sections/physical-realization.rst](docs/sections/physical-realization.rst)
- [docs/sections/reg-file-bypass-network.rst](docs/sections/reg-file-bypass-network.rst)
- [docs/sections/rename-stage.rst](docs/sections/rename-stage.rst)
- [docs/sections/reorder-buffer.rst](docs/sections/reorder-buffer.rst)
- [src/main/scala/v4/common/parameters.scala](src/main/scala/v4/common/parameters.scala)
- [src/main/scala/v4/exu/core.scala](src/main/scala/v4/exu/core.scala)
- [src/main/scala/v4/exu/fp-pipeline.scala](src/main/scala/v4/exu/fp-pipeline.scala)

</details>



This page provides a comprehensive overview of the Berkeley Out-of-Order Machine (BOOM) architecture, focusing on its core components, pipeline structure, and execution model. For information on setting up and using BOOM, see [Getting Started](#1.1), and for detailed information on individual components, refer to their respective pages.

## Architecture Philosophy

BOOM is a superscalar, out-of-order RISC-V processor implemented in the Chisel hardware construction language. Its design is heavily inspired by the MIPS R10000 and Alpha 21264 processors, following a unified physical register file design (also known as "explicit register renaming").

BOOM is designed as a parameterizable generator, meaning it can produce a range of processors with different performance characteristics based on configuration settings. This allows for a spectrum of designs from small, low-power cores to high-performance superscalar implementations.

Sources: [docs/sections/intro-overview/boom.rst:1-22](docs/sections/intro-overview/boom.rst:1-22), [src/main/scala/v4/common/parameters.scala:22-127]()

## Pipeline Overview

The BOOM pipeline consists of the following conceptual stages:

- **if0-if4**: Instruction Fetch stages (next-PC selection, I$ access, instruction return, fetch buffer enqueue, BPD redirect)
- **dec**: Decode
- **ren**: Rename1
- **dis**: Rename2/Dispatch
- **iss**: Issue
- **rrd**: Register Read
- **exe**: Execute
- **mem**: Memory
- **sxt**: Sign-extend
- **wb**: Writeback
- **com**: Commit

Instructions flow through these stages, with the front-end handling instruction fetch and decode, and the back-end handling execution and commit.

```mermaid
graph LR
    subgraph "Front-end"
        if0["Fetch"] --> if1["I-Cache"]
        if1 --> if2["Fetch Buffer"]
        if2 --> dec["Decode"]
    end
    subgraph "Back-end"
        dec --> ren["Rename"]
        ren --> dis["Dispatch"]
        dis --> iss["Issue"]
        iss --> rrd["Register Read"]
        rrd --> exe["Execute"]
        exe --> wb["Writeback"]
        wb --> com["Commit"]
    end
    
    subgraph "Memory System"
        exe --> mem["Memory"]
        mem --> wb
    end
    
    subgraph "ROB"
        dis --> rob["Reorder Buffer"]
        rob --> com
    end
```

Sources: [src/main/scala/v4/exu/core.scala:11-27](), [docs/sections/execution-stages.rst:1-21]()

## Core Components

The BOOM processor consists of several key components that work together to implement out-of-order execution while maintaining the illusion of in-order execution to the programmer.

```mermaid
graph TB
    subgraph "BOOM Core Architecture"
        frontend["Front-end (IFU)"]
        backend["Back-end"]
        rob["Reorder Buffer (ROB)"]
        lsu["Load/Store Unit (LSU)"]
        FPU["Floating Point Units"]
        
        frontend --> backend
        backend --> rob
        backend --> lsu
        backend --> FPU
        rob --> lsu
    end
    
    subgraph "Front-end"
        BPU["Branch Prediction Unit"]
        ftq["Fetch Target Queue (FTQ)"]
        fetchbuf["Fetch Buffer"]
        decode["Decode Units"]
        
        frontend --> BPU
        frontend --> ftq
        frontend --> fetchbuf
        fetchbuf --> decode
    end
    
    subgraph "Back-end"
        rename["Rename Stage"]
        dispatch["Dispatch"]
        issueunits["Issue Units"]
        exeunits["Execution Units"]
        regfile["Register Files"]
        bypass["Bypass Network"]
        
        backend --> rename
        rename --> dispatch
        dispatch --> issueunits
        issueunits --> exeunits
        exeunits --> regfile
        exeunits --> bypass
        bypass --> exeunits
    end
```

Sources: [src/main/scala/v4/exu/core.scala:72-176]()

## Execution Units

BOOM provides a flexible architecture with different types of execution units:

1. **ALU Execution Units**: Handle basic arithmetic and logical operations
2. **Memory Execution Units**: Handle load and store address generation and data handling
3. **Unique Execution Unit**: Handles special operations like CSR, RoCC, multiply, and divide
4. **FP Pipeline**: Contains floating-point execution units

These execution units connect to the issue units, which schedule instructions when their operands are ready.

```mermaid
graph TD
    subgraph "Execution Units"
        ALUs["ALU Execution Units"]
        MEMs["Memory Execution Units"]
        UNQ["Unique Execution Unit"]
        FP["FP Pipeline"]
    end
    
    subgraph "Issue Units"
        alu_issue["ALU Issue Unit"]
        mem_issue["Memory Issue Unit"]
        unq_issue["Unique Issue Unit"]
        fp_issue["FP Issue Unit"]
    end
    
    alu_issue --> ALUs
    mem_issue --> MEMs
    unq_issue --> UNQ
    fp_issue --> FP
    
    subgraph "Register Files"
        irf["Integer Register File"]
        frf["FP Register File"]
        prf["Predicate Register File"]
        immrf["Immediate Register File"]
        brf["Branch Register File"]
    end
    
    ALUs --> irf
    MEMs --> irf
    MEMs --> frf
    UNQ --> irf
    FP --> frf
```

Sources: [src/main/scala/v4/exu/core.scala:74-100](), [src/main/scala/v4/exu/fp-pipeline.scala:58-84]()

## Reorder Buffer (ROB)

The Reorder Buffer (ROB) is a critical component that provides the illusion of in-order execution while allowing instructions to execute out-of-order. It tracks all in-flight instructions and ensures they commit in program order.

The ROB operates as follows:
- Instructions are dispatched to the ROB after renaming
- As instructions finish execution, they mark themselves as "not busy"
- Instructions at the head of the ROB that are "not busy" can commit
- Exceptions and flushes are handled when they reach the head of the ROB
- The ROB implementation is organized as a circular buffer with multiple banks to support superscalar operation

```mermaid
graph TD
    subgraph "Reorder Buffer Operation"
        dispatch["Dispatch"] --> rob["ROB Entries"]
        rob --> wb["Writeback (Mark Not Busy)"]
        wb --> commit["Commit"]
        commit --> free["Free Physical Registers"]
        
        exception["Exception Detection"] --> flush["Flush Pipeline"]
        rob --> exception
    end
    
    subgraph "ROB Structure"
        head["Commit Head"]
        tail["Dispatch Tail"]
        entries["ROB Entries (Banks x Rows)"]
        
        head --> entries
        entries --> tail
    end
```

Sources: [docs/sections/reorder-buffer.rst:6-24](), [docs/sections/reorder-buffer.rst:30-47]()

## Rename Stage

The Rename Stage maps logical registers (ISA registers) to physical registers to eliminate false dependencies (WAW and WAR hazards). BOOM uses an explicit renaming design with separate Rename Map Tables for integer and floating-point registers.

Key components include:
- **Rename Map Tables**: Track mapping from logical to physical registers
- **Free List**: Tracks available physical registers
- **Busy Table**: Tracks which physical registers have pending writes

```mermaid
graph LR
    subgraph "Rename Stage"
        LogicalRegs["Logical Registers (ISA)"]
        MapTable["Rename Map Tables"]
        PhysicalRegs["Physical Registers"]
        FreeList["Free List"]
        BusyTable["Busy Table"]
        
        LogicalRegs --> MapTable
        MapTable --> PhysicalRegs
        FreeList --> MapTable
        PhysicalRegs --> BusyTable
    end
    
    subgraph "Components"
        rename_stage["RenameStage (Integer)"]
        fp_rename_stage["RenameStage (FP)"]
        pred_rename_stage["PredRenameStage"]
        imm_rename_stage["ImmRenameStage"]
    end
```

Sources: [docs/sections/rename-stage.rst:1-6](), [src/main/scala/v4/exu/core.scala:117-121]()

## Issue Units

Issue Units hold dispatched micro-ops (uops) that are waiting for their operands to become ready. When all operands are ready, the instruction requests to be issued, and the issue select logic chooses which instructions to execute on each cycle.

BOOM uses split issue queues for different types of instructions:
- Integer Issue Queue
- Floating Point Issue Queue
- Memory Issue Queue
- Unique (Special Operations) Issue Queue

```mermaid
graph TB
    subgraph "Issue Units Structure"
        dis["Dispatch"] --> issueQ["Issue Queues"]
        issueQ --> selectLogic["Issue Select Logic"]
        selectLogic --> exeUnits["Execution Units"]
        
        wakeup["Wakeup Logic"] --> issueQ
    end
    
    subgraph "Issue Queue Types"
        intQ["Integer Queue"]
        fpQ["FP Queue"]
        memQ["Memory Queue"]
        unqQ["Unique Ops Queue"]
    end
    
    issueQ --> intQ
    issueQ --> fpQ
    issueQ --> memQ
    issueQ --> unqQ
```

Sources: [docs/sections/issue-units.rst:1-21](), [src/main/scala/v4/exu/core.scala:123-126]()

## Load/Store Unit

The Load/Store Unit (LSU) manages memory operations, including:
- Load Queue (LDQ): Tracks in-flight loads
- Store Queue (STQ): Tracks in-flight stores
- Memory ordering enforcement
- Store-to-load forwarding

Memory operations are tracked and executed carefully to maintain proper ordering as required by the RISC-V memory model (RVWMO).

```mermaid
graph TB
    subgraph "Load/Store Unit"
        ldq["Load Queue (LDQ)"]
        stq["Store Queue (STQ)"]
        memOps["Memory Ops"]
        
        memOps --> ldq
        memOps --> stq
        ldq --> dcache["Data Cache"]
        stq --> dcache
    end
    
    subgraph "Address Generation"
        agen["Address Generation"]
        dgen["Data Generation"]
        
        agen --> ldq
        agen --> stq
        dgen --> stq
    end
```

Sources: [docs/sections/load-store-unit.rst:1-27](), [src/main/scala/v4/exu/core.scala:250-264]()

## Configuration and Parameterization

BOOM is highly configurable through a set of parameters that affect its performance, power, and area. Key parameters include:

- **fetchWidth**: Width of the front-end (instructions fetched per cycle)
- **decodeWidth**: Number of instructions decoded per cycle
- **numRobEntries**: Size of the reorder buffer
- **issueParams**: Configuration of issue units (width, entries, type)
- **numIntPhysRegisters** and **numFpPhysRegisters**: Number of physical registers
- **maxBrCount**: Maximum number of inflight branches
- **enableBranchPrediction**: Enable/disable branch prediction

These parameters allow customizing the processor for different performance/power targets, from small embedded cores to high-performance server processors.

The code defines several standard configurations like Small, Medium, Large, and Mega BOOM.

```mermaid
graph LR
    subgraph "Configuration Parameters"
        FetchWidth["fetchWidth"]
        DecodeWidth["decodeWidth"]
        ROBEntries["numRobEntries"]
        PhysRegs["numIntPhysRegisters / numFpPhysRegisters"]
        IssueParams["issueParams"]
        BrCount["maxBrCount"]
    end
    
    subgraph "Standard Configurations"
        SmallBoom["Small BOOM"]
        MediumBoom["Medium BOOM"]
        LargeBoom["Large BOOM"]
        MegaBoom["Mega BOOM"]
    end
    
    FetchWidth --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    DecodeWidth --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    ROBEntries --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    PhysRegs --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    IssueParams --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    BrCount --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
```

Sources: [src/main/scala/v4/common/parameters.scala:25-127](), [src/main/scala/v4/common/parameters.scala:191-368]()

## Floating Point Support

BOOM includes comprehensive floating-point support through its FP pipeline. The floating-point execution units include:

- FP arithmetic operations
- FP multiply/add (FMA)
- FP divide/square root (if enabled)
- FP-to-Int and Int-to-FP conversion

The FP pipeline is integrated with the rest of the processor, sharing the load/store unit for memory operations and providing conversion to/from integer registers.

```mermaid
graph TB
    subgraph "FP Pipeline"
        fp_issue["FP Issue Unit"]
        fp_exe["FP Execution Units"]
        fp_rf["FP Register File"]
        
        fp_issue --> fp_exe
        fp_exe --> fp_rf
        fp_rf --> fp_exe
    end
    
    subgraph "FP Execution Units"
        fpArith["FP Arithmetic"]
        fpMulAdd["FP Multiply/Add"]
        fpDivSqrt["FP Divide/Sqrt"]
        fpConv["FP Conversion"]
    end
    
    fp_exe --> fpArith
    fp_exe --> fpMulAdd
    fp_exe --> fpDivSqrt
    fp_exe --> fpConv
```

Sources: [src/main/scala/v4/exu/fp-pipeline.scala:27-83](), [docs/sections/execution-stages.rst:176-197]()

## Branch Prediction and Speculation

BOOM uses a sophisticated branch prediction system to speculatively execute instructions beyond branches. Key components include:

- Branch predictor banks (configurable)
- Global history tracking
- Return address stack
- Fetch target queue (FTQ)
- Branch tags for tracking speculative instructions

When a branch is resolved, its result is broadcast to all in-flight instructions. If the branch was mispredicted, the pipeline is flushed and fetch redirected to the correct path.

```mermaid
graph TB
    subgraph "Branch Prediction"
        bpu["Branch Prediction Unit"]
        gHist["Global History"]
        ras["Return Address Stack"]
        ftq["Fetch Target Queue"]
        
        bpu --> gHist
        bpu --> ras
        bpu --> ftq
    end
    
    subgraph "Branch Resolution"
        brUnit["Branch Unit"]
        brMask["Branch Masks"]
        brTag["Branch Tags"]
        
        brUnit --> brMask
        brUnit --> brTag
        brUnit --> redirect["Redirect Logic"]
    end
```

Sources: [src/main/scala/v4/exu/core.scala:203-235](), [docs/sections/execution-stages.rst:128-163]()

## Memory Consistency Model

BOOM implements the RISC-V Weak Memory Ordering (RVWMO) memory consistency model. Key aspects include:

- Loads can execute before older stores (Write -> Read reordering)
- Loads to the same address appear in order (Read -> Read ordering)
- A thread can read its own writes early (store-to-load forwarding)

The LSU enforces this model by detecting and handling memory ordering failures when needed.

Sources: [docs/sections/load-store-unit.rst:76-101]()

---

