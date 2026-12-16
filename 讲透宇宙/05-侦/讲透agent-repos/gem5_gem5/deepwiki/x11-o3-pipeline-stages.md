<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page O3 Pipeline Stages · fetched 2026-11-19 -->

# O3 Pipeline Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/common/cores/arm/HPI.py](configs/common/cores/arm/HPI.py)
- [configs/common/cores/arm/O3_ARM_v7a.py](configs/common/cores/arm/O3_ARM_v7a.py)
- [configs/common/cores/arm/ex5_LITTLE.py](configs/common/cores/arm/ex5_LITTLE.py)
- [configs/common/cores/arm/ex5_big.py](configs/common/cores/arm/ex5_big.py)
- [src/arch/power/insts/static_inst.cc](src/arch/power/insts/static_inst.cc)
- [src/arch/x86/X86CPU.py](src/arch/x86/X86CPU.py)
- [src/cpu/FuncUnit.py](src/cpu/FuncUnit.py)
- [src/cpu/minor/BaseMinorCPU.py](src/cpu/minor/BaseMinorCPU.py)
- [src/cpu/o3/BaseO3CPU.py](src/cpu/o3/BaseO3CPU.py)
- [src/cpu/o3/FUPool.py](src/cpu/o3/FUPool.py)
- [src/cpu/o3/FuncUnitConfig.py](src/cpu/o3/FuncUnitConfig.py)
- [src/cpu/o3/IQUnit.py](src/cpu/o3/IQUnit.py)
- [src/cpu/o3/SConscript](src/cpu/o3/SConscript)
- [src/cpu/o3/SMT.py](src/cpu/o3/SMT.py)
- [src/cpu/o3/comm.hh](src/cpu/o3/comm.hh)
- [src/cpu/o3/commit.cc](src/cpu/o3/commit.cc)
- [src/cpu/o3/commit.hh](src/cpu/o3/commit.hh)
- [src/cpu/o3/decode.cc](src/cpu/o3/decode.cc)
- [src/cpu/o3/decode.hh](src/cpu/o3/decode.hh)
- [src/cpu/o3/fetch.cc](src/cpu/o3/fetch.cc)
- [src/cpu/o3/fetch.hh](src/cpu/o3/fetch.hh)
- [src/cpu/o3/free_list.hh](src/cpu/o3/free_list.hh)
- [src/cpu/o3/fu_pool.cc](src/cpu/o3/fu_pool.cc)
- [src/cpu/o3/fu_pool.hh](src/cpu/o3/fu_pool.hh)
- [src/cpu/o3/iew.cc](src/cpu/o3/iew.cc)
- [src/cpu/o3/iew.hh](src/cpu/o3/iew.hh)
- [src/cpu/o3/inst_queue.cc](src/cpu/o3/inst_queue.cc)
- [src/cpu/o3/inst_queue.hh](src/cpu/o3/inst_queue.hh)
- [src/cpu/o3/lsq.cc](src/cpu/o3/lsq.cc)
- [src/cpu/o3/lsq.hh](src/cpu/o3/lsq.hh)
- [src/cpu/o3/lsq_unit.cc](src/cpu/o3/lsq_unit.cc)
- [src/cpu/o3/lsq_unit.hh](src/cpu/o3/lsq_unit.hh)
- [src/cpu/o3/mem_dep_unit.cc](src/cpu/o3/mem_dep_unit.cc)
- [src/cpu/o3/mem_dep_unit.hh](src/cpu/o3/mem_dep_unit.hh)
- [src/cpu/o3/regfile.cc](src/cpu/o3/regfile.cc)
- [src/cpu/o3/regfile.hh](src/cpu/o3/regfile.hh)
- [src/cpu/o3/rename.cc](src/cpu/o3/rename.cc)
- [src/cpu/o3/rename.hh](src/cpu/o3/rename.hh)
- [src/cpu/o3/rename_map.cc](src/cpu/o3/rename_map.cc)
- [src/cpu/o3/rename_map.hh](src/cpu/o3/rename_map.hh)
- [src/cpu/o3/scoreboard.cc](src/cpu/o3/scoreboard.cc)
- [src/cpu/o3/scoreboard.hh](src/cpu/o3/scoreboard.hh)
- [src/cpu/op_class.hh](src/cpu/op_class.hh)
- [src/cpu/reg_class.cc](src/cpu/reg_class.cc)
- [src/cpu/reg_class.hh](src/cpu/reg_class.hh)
- [src/cpu/utils.hh](src/cpu/utils.hh)

</details>



## Purpose and Scope

This document provides a detailed technical description of the five main pipeline stages in gem5's Out-of-Order (O3) CPU model:

- **Fetch**
- **Decode**
- **Rename**
- **IEW (Issue/Execute/Writeback)**
- **Commit**

It explains the internal structure of each stage, their communication via queues and buffers, and outlines the data flow and control flow mechanisms, including squash signals for pipeline flushing. The page bridges the conceptual understanding with the implementation by linking natural language pipeline terms to gem5 code entities.

For related details about the dynamic instruction lifecycle and execution machinery, see the companion page **4.3.2 Dynamic Instructions and Execution**.

---

## Pipeline Overview

The O3CPU pipeline comprises five stages arranged in series, with between-stage queues for instructions and backward communication paths for control signals like squashes.

```mermaid
graph LR
    Fetch["Fetch Stage<br/>(`gem5::o3::Fetch`)"]
    Decode["Decode Stage<br/>(`gem5::o3::Decode`)"]
    Rename["Rename Stage<br/>(`gem5::o3::Rename`)"]
    IEW["IEW Stage<br/>(`gem5::o3::IEW`)"]
    Commit["Commit Stage<br/>(`gem5::o3::Commit`)"]

    Fetch -->|"fetchQueue (TimeBuffer)"| Decode
    Decode -->|"decodeQueue (TimeBuffer)"| Rename
    Rename -->|"renameQueue (TimeBuffer)"| IEW
    IEW -->|"iewQueue (TimeBuffer)"| Commit

    Commit -.->|"Squash signals (TimeBuffer)"| IEW
    IEW -.->|"Squash signals"| Rename
    Rename -.->|"Squash signals"| Decode
    Decode -.->|"Squash signals"| Fetch
```

- Forward queues (`fetchQueue`, `decodeQueue`, etc.) carry `DynInstPtr` objects representing dynamic instructions advancing through the pipeline.
- Backward communication propagates squashes and flushes from the Commit stage back to Fetch.

**Sources:** [src/cpu/o3/cpu.cc:85-89](), [src/cpu/o3/cpu.hh:59-67]()

---

## Pipeline Stage Instantiation and Interconnections

The `gem5::o3::CPU` class constructor creates instances of each stage and the communication buffers. It wires up their interaction using `TimeBuffer` objects:

```mermaid
graph TB
    CPU["gem5::o3::CPU::CPU() Constructor"]

    subgraph PipelineStages
        Fetch["o3::Fetch fetch"]
        Decode["o3::Decode decode"]
        Rename["o3::Rename rename"]
        IEW["o3::IEW iew"]
        Commit["o3::Commit commit"]
    end

    subgraph CommunicationBuffers
        TimeBuffer["`timeBuffer` (TimeBuffer)"]
        FetchQueue["`fetchQueue` (TimeBuffer)"]
        DecodeQueue["`decodeQueue` (TimeBuffer)"]
        RenameQueue["`renameQueue` (TimeBuffer)"]
        IEWQueue["`iewQueue` (TimeBuffer)"]
    end

    CPU --> Fetch
    CPU --> Decode
    CPU --> Rename
    CPU --> IEW
    CPU --> Commit

    CPU --> TimeBuffer
    CPU --> FetchQueue
    CPU --> DecodeQueue
    CPU --> RenameQueue
    CPU --> IEWQueue
```

- The time buffers are sized by parameters (`backComSize`, `forwardComSize`), handled in the `CPU` constructor.
- Each stage is given references to relevant time buffers and queues via respective `set*` methods.

**Sources:** [src/cpu/o3/cpu.cc:73-117]() 

---

## Inter-Stage Communication via TimeBuffers

### TimeBuffer Mechanism

`TimeBuffer` is a core synchronization data structure used to handle inter-stage communication in the O3CPU pipeline, supporting:

- **Forward communication**: Instructions passing to the next pipeline stage.
- **Backward communication**: Control signals such as squashes, flushes, or redirections flowing back to previous stages.

The `CPU` instantiates several `TimeBuffer` instances for different inter-stage interfaces:

| Buffer         | Direction                  | Connected Stages                | Purpose                                         |
|----------------|----------------------------|--------------------------------|-------------------------------------------------|
| `timeBuffer`   | Bidirectional               | All stages (general)            | Handles control signals like squashes           |
| `fetchQueue`   | Forward                    | Fetch → Decode                  | Instruction packets from fetch stage             |
| `decodeQueue`  | Forward                    | Decode → Rename                 | Decoded instructions to rename                   |
| `renameQueue`  | Forward                    | Rename → IEW                    | Renamed instructions to issue stage              |
| `iewQueue`     | Forward                    | IEW → Commit                   | Executed instruction results sent to commit     |

Below is a simplified communication flow for time buffers:

```mermaid
graph LR
    Fetch["Fetch Stage"]
    Decode["Decode Stage"]
    Rename["Rename Stage"]
    IEW["IEW Stage"]
    Commit["Commit Stage"]

    Fetch -- "fetchQueue" --> Decode
    Decode -- "decodeQueue" --> Rename
    Rename -- "renameQueue" --> IEW
    IEW -- "iewQueue" --> Commit

    Commit -. BackwardSquash .-> IEW
    IEW -. BackwardSquash .-> Rename
    Rename -. BackwardSquash .-> Decode
    Decode -. BackwardSquash .-> Fetch
```

**Sources:** [src/cpu/o3/cpu.cc:104-108](), [src/cpu/o3/cpu.cc:158-177]()

---

## CPU Tick Cycle and Pipeline Execution Order

The O3CPU's `tick()` function orchestrates a single cycle advancement of all the stages and the buffers. The function calls the `tick()` method of each stage in the order from Fetch to Commit, and finally advances each time buffer.

```mermaid
graph TD
    CPU_Tick["gem5::o3::CPU::tick()"]

    CPU_Tick --> Fetch_Tick["fetch.tick()"]
    Fetch_Tick --> Decode_Tick["decode.tick()"]
    Decode_Tick --> Rename_Tick["rename.tick()"]
    Rename_Tick --> IEW_Tick["iew.tick()"]
    IEW_Tick --> Commit_Tick["commit.tick()"]

    Commit_Tick --> TimeBuffers_Advance["Advance all TimeBuffers"]

    TimeBuffers_Advance --> Activity_Advance["activityRec.advance()"]
```

- This sequence ensures instructions are processed in the correct order each cycle.
- After all stages process their current states, the time buffers advance to propagate instructions and control signals for the next cycle.

**Sources:** [src/cpu/o3/cpu.cc:375-430]()

---

## Stage-by-Stage Detailed Description

### Fetch Stage (`gem5::o3::Fetch`)

The Fetch stage retrieves instructions from the instruction cache and supplies them onward to the Decode stage.

- Maintains branch prediction state via `BPredUnit`.
- Manages the fetch target queue (`FTQ`) tracking instruction fetch addresses and branch targets.
- Handles SMT thread selection for fetching.
- Uses an Icache port (`IcachePort`) to interface with the cache system.
- Outputs fetched instructions as `DynInstPtr` queued in the `fetchQueue`.

```mermaid
graph LR
    IcachePort["IcachePort (Request Port)"]
    Fetch["Fetch Stage (gem5::o3::Fetch)"]
    BPred["Branch Predictor (BPredUnit)"]
    FTQ["Fetch Target Queue (FTQ)"]
    fetchQueue["fetchQueue (TimeBuffer)"]

    Fetch --> fetchQueue
    Fetch --> IcachePort
    Fetch --> BPred
    Fetch --> FTQ
```

**Sources:** [src/cpu/o3/fetch.hh:60-80](), [src/cpu/o3/cpu.cc:85]()

---

### Decode Stage (`gem5::o3::Decode`)

The Decode stage transforms fetched instruction bytes into decoded ISA instruction objects:

- Decodes machine instructions using an ISA-specific decoder.
- Expands macro-operations into micro-ops as necessary.
- Organizes decoded instructions for the Rename stage via the `decodeQueue` time buffer.
- Responds to squash signals by clearing fetched instructions.

```mermaid
graph LR
    fetchQueue["fetchQueue (TimeBuffer)"]
    Decode["Decode Stage (gem5::o3::Decode)"]
    decodeQueue["decodeQueue (TimeBuffer)"]

    fetchQueue --> Decode
    Decode --> decodeQueue
```

**Sources:** [src/cpu/o3/cpu.cc:86](), [src/cpu/o3/decode.hh:55-70]()

---

### Rename Stage (`gem5::o3::Rename`)

The Rename stage breaks false dependencies by mapping architectural registers to physical registers:

- Uses the `RenameMap` for arch->phys register translation.
- Allocates physical registers from a free list (`FreeList`).
- Allocates entries in the Reorder Buffer (`ROB`) for tracking in-flight instructions.
- Maintains the scoreboard for register readiness status.
- Passes instructions downstream via `renameQueue`.

Diagram showing key internal components connected to Rename stage:

```mermaid
graph TB
    Rename["Rename Stage (gem5::o3::Rename)"]

    FreeList["FreeList (Physical Register Pool)"]
    RenameMap["UnifiedRenameMap (Arch->Phys mapping)"]
    ROB["ROB (Reorder Buffer)"]
    Scoreboard["Scoreboard (Register ready status)"]
    renameQueue["renameQueue (TimeBuffer)"]

    Rename --> FreeList
    Rename --> RenameMap
    Rename --> ROB
    Rename --> Scoreboard
    Rename --> renameQueue
```

**Sources:** [src/cpu/o3/cpu.cc:96-100](), [src/cpu/o3/rename.hh:60-80]()

---

### IEW Stage: Issue / Execute / Writeback (`gem5::o3::IEW`)

The IEW stage implements out-of-order instruction issue, execution, and writeback:

- Contains the **Instruction Queue (IQ)** for scheduling ready instructions.
- Contains the **Load/Store Queue (LSQ)** to handle memory operations, dependencies, and ordering.
- Interfaces with the Functional Unit Pool (`FUPool`) to execute instructions.
- Manages scoreboard updates and register wake-ups.
- Sends instruction completion information downstream through the `iewQueue`.

```mermaid
graph LR
    renameQueue["renameQueue (TimeBuffer)"]
    IEW["IEW Stage (gem5::o3::IEW)"]
    iewQueue["iewQueue (TimeBuffer)"]

    IQ["Instruction Queue (IQ)"]
    LSQ["Load/Store Queue (LSQ)"]
    FUPool["Functional Unit Pool (FUPool)"]
    Scoreboard["Scoreboard"]

    renameQueue --> IEW
    IEW --> iewQueue

    IEW --> IQ
    IEW --> LSQ
    IEW --> FUPool
    IEW --> Scoreboard
```

- The IQ schedules instructions based on operand readiness and functional unit availability.
- LSQ tracks memory ordering and dependencies, forwarding stores to loads as needed.
- Functional units provide execution latencies and pipelining constraints.
- Writeback stage notifies dependent instructions and updates the scoreboard.

**Sources:** [src/cpu/o3/cpu.cc:88](), [src/cpu/o3/iew.hh:65-90](), [src/cpu/o3/inst_queue.hh:60-80](), [src/cpu/o3/lsq.hh:60-80](), [src/cpu/o3/fu_pool.hh:50-70]()

---

### Commit Stage (`gem5::o3::Commit`)

The Commit stage retires instructions in program order, updating architectural state and freeing resources:

- Commits instructions from the head of the `ROB`.
- Detects exceptions, branch mispredictions, and initiates squashes when needed.
- Returns physical registers to the free list after commit.
- Propagates squash signals backward through stages on exceptions or mispredictions.
- Provides probe points for commit statistics and debug.

```mermaid
graph LR
    iewQueue["iewQueue (TimeBuffer)"]
    Commit["Commit Stage (gem5::o3::Commit)"]
    timeBuffer["timeBuffer (TimeBuffer)"]

    iewQueue --> Commit
    Commit -.->|Squash signal| timeBuffer
```

- Commit uses SMT policies to decide which thread(s) to commit per cycle.
- It tracks various thread statuses, such as running, idling, or squashing.
- The commit width limits how many instructions can retire each cycle.

**Sources:** [src/cpu/o3/cpu.cc:89](), [src/cpu/o3/commit.hh:60-85]()

---

## Pipeline Squashing and Exception Handling

Squashing is the process of flushing pipeline instructions behind a mispredicted branch or exception to maintain precise architecture state.

- When `Commit` detects an exception or misprediction, it broadcasts squash signals backward via the `timeBuffer`.
- Each stage on receiving a squash signal kills instructions younger than the offending instruction.
- The pipeline then redirects fetch to the correct PC and resumes instruction flow.

Squash signal flow diagram:

```mermaid
graph RL
    Commit["Commit Stage<br/>(detects misprediction or trap)"]
    IEW["IEW Stage<br/>(squashes younger instructions)"]
    Rename["Rename Stage<br/>(rolls back rename maps)"]
    Decode["Decode Stage<br/>(clears queued instructions)"]
    Fetch["Fetch Stage<br/>(redirects PC)"]

    Commit -->|"Squash signal"| IEW
    IEW -->|"Squash signal"| Rename
    Rename -->|"Squash signal"| Decode
    Decode -->|"Squash signal"| Fetch
```

- This chain ensures all speculative instructions downstream of the faulting instruction are removed.
- The `TimeBuffer` mechanism synchronizes these squash messages with per-cycle pipeline activity.

**Sources:** [src/cpu/o3/cpu.cc:530-580](), [src/cpu/o3/comm.hh:50-70]()

---

## Active Thread Management Across Pipeline Stages

The O3CPU supports Simultaneous Multi-Threading (SMT). To manage this efficiently:

- An `activeThreads` list maintains currently runnable threads.
- Each pipeline stage has a pointer to this list, allowing dynamic thread fetch/issue/commit prioritization.
- SMT policies can vary per stage but must be consistent to avoid starvation.

This active thread list is set in the CPU constructor and passed to stages:

```mermaid
graph LR
    CPU["gem5::o3::CPU"]
    ActiveThreads["std::list<ThreadID> activeThreads"]
    Fetch["Fetch Stage"]
    Decode["Decode Stage"]
    Rename["Rename Stage"]
    IEW["IEW Stage"]
    Commit["Commit Stage"]

    CPU --> ActiveThreads
    ActiveThreads --> Fetch
    ActiveThreads --> Decode
    ActiveThreads --> Rename
    ActiveThreads --> IEW
    ActiveThreads --> Commit
```

**Sources:** [src/cpu/o3/cpu.cc:150-155](), [src/cpu/o3/cpu.cc:209-212]()

---

# Summary Table of Pipeline Stages and Queues

| Pipeline Stage       | Class Name           | Input Queue       | Output Queue       | Key Functions / Roles                          |
|----------------------|----------------------|-------------------|--------------------|-----------------------------------------------|
| Fetch                | `gem5::o3::Fetch`    | None (from Icache) | `fetchQueue` (TimeBuffer) | Fetch instructions, branch prediction, FTQ manage |
| Decode               | `gem5::o3::Decode`   | `fetchQueue`      | `decodeQueue` (TimeBuffer) | Decode instruction bytes to ISA decode objects |
| Rename               | `gem5::o3::Rename`   | `decodeQueue`     | `renameQueue` (TimeBuffer) | Register renaming, allocate ROB entries, scoreboard |
| IEW (Issue/Execute/Writeback) | `gem5::o3::IEW` | `renameQueue`     | `iewQueue` (TimeBuffer)    | Issue to FUs, execute instructions, manage IQ/LSQ |
| Commit               | `gem5::o3::Commit`   | `iewQueue`        | None                | Retire instructions in program order, squash control |

---

# Conclusion

The O3 pipeline in gem5 is a comprehensive, modular design reflecting a classic superscalar out-of-order processor pipeline. Each stage encapsulates a logical portion of the processing, with clearly defined input/output queues and rich interactions for control and data flow. The use of `TimeBuffer` for communication and squash propagation is a key mechanism enabling cycle-accurate simulation of complex CPU microarchitecture behavior.

This page provided the explicit mapping between gem5's O3 pipeline conceptual stages and the corresponding code entities, along with diagrams visualizing data and control flow. It forms a foundation for further understanding dynamic instruction management and execution, as documented in [4.3.2 Dynamic Instructions and Execution].

---

# References

- `gem5::o3::CPU` and constructor: [src/cpu/o3/cpu.cc:73-117]()
- Pipeline tick execution: [src/cpu/o3/cpu.cc:375-430]()
- `TimeBuffer` usage and squash communication: [src/cpu/o3/cpu.cc:104-108](), [src/cpu/o3/comm.hh]()
- `Fetch` stage implementation and interfaces: [src/cpu/o3/fetch.hh:60-80](), [src/cpu/o3/cpu.cc:85]()
- `Decode` stage: [src/cpu/o3/decode.hh:55-70](), [src/cpu/o3/cpu.cc:86]()
- `Rename` stage and register mapping: [src/cpu/o3/rename.hh:60-80](), [src/cpu/o3/cpu.cc:96-100]()
- `IEW` stage and components: [src/cpu/o3/iew.hh:65-90](), [src/cpu/o3/inst_queue.hh:60-80](), [src/cpu/o3/lsq.hh:60-80](), [src/cpu/o3/fu_pool.hh:50-70]()
- `Commit` stage and commit policy: [src/cpu/o3/commit.hh:60-85](), [src/cpu/o3/cpu.cc:89]()
- Squash signal flow: [src/cpu/o3/cpu.cc:530-580](), [src/cpu/o3/comm.hh:50-70]()
- Active threads management: [src/cpu/o3/cpu.cc:150-155](), [src/cpu/o3/cpu.cc:209-212]()

---

