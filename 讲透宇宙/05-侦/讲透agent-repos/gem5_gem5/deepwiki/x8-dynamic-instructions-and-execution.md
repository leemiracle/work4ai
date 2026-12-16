<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page Dynamic Instructions and Execution · fetched 2026-11-19 -->

# Dynamic Instructions and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/amdgpu/vega/gpu_registers.cc](src/arch/amdgpu/vega/gpu_registers.cc)
- [src/arch/amdgpu/vega/gpu_registers.hh](src/arch/amdgpu/vega/gpu_registers.hh)
- [src/arch/amdgpu/vega/insts/gpu_static_inst.cc](src/arch/amdgpu/vega/insts/gpu_static_inst.cc)
- [src/arch/amdgpu/vega/operand.hh](src/arch/amdgpu/vega/operand.hh)
- [src/arch/generic/vec_pred_reg.hh](src/arch/generic/vec_pred_reg.hh)
- [src/arch/generic/vec_reg.hh](src/arch/generic/vec_reg.hh)
- [src/arch/power/insts/static_inst.cc](src/arch/power/insts/static_inst.cc)
- [src/base/coroutine.hh](src/base/coroutine.hh)
- [src/base/coroutine.test.cc](src/base/coroutine.test.cc)
- [src/base/refcnt.hh](src/base/refcnt.hh)
- [src/base/refcnt.test.cc](src/base/refcnt.test.cc)
- [src/cpu/BaseCPU.py](src/cpu/BaseCPU.py)
- [src/cpu/base.cc](src/cpu/base.cc)
- [src/cpu/base.hh](src/cpu/base.hh)
- [src/cpu/checker/cpu.hh](src/cpu/checker/cpu.hh)
- [src/cpu/checker/cpu_impl.hh](src/cpu/checker/cpu_impl.hh)
- [src/cpu/exec_context.hh](src/cpu/exec_context.hh)
- [src/cpu/inst_res.hh](src/cpu/inst_res.hh)
- [src/cpu/minor/exec_context.hh](src/cpu/minor/exec_context.hh)
- [src/cpu/minor/execute.cc](src/cpu/minor/execute.cc)
- [src/cpu/minor/stats.cc](src/cpu/minor/stats.cc)
- [src/cpu/minor/stats.hh](src/cpu/minor/stats.hh)
- [src/cpu/o3/O3CPU.py](src/cpu/o3/O3CPU.py)
- [src/cpu/o3/comm.hh](src/cpu/o3/comm.hh)
- [src/cpu/o3/commit.cc](src/cpu/o3/commit.cc)
- [src/cpu/o3/commit.hh](src/cpu/o3/commit.hh)
- [src/cpu/o3/cpu.cc](src/cpu/o3/cpu.cc)
- [src/cpu/o3/cpu.hh](src/cpu/o3/cpu.hh)
- [src/cpu/o3/decode.cc](src/cpu/o3/decode.cc)
- [src/cpu/o3/decode.hh](src/cpu/o3/decode.hh)
- [src/cpu/o3/dyn_inst.cc](src/cpu/o3/dyn_inst.cc)
- [src/cpu/o3/dyn_inst.hh](src/cpu/o3/dyn_inst.hh)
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
- [src/cpu/o3/rob.cc](src/cpu/o3/rob.cc)
- [src/cpu/o3/rob.hh](src/cpu/o3/rob.hh)
- [src/cpu/o3/scoreboard.cc](src/cpu/o3/scoreboard.cc)
- [src/cpu/o3/scoreboard.hh](src/cpu/o3/scoreboard.hh)
- [src/cpu/reg_class.cc](src/cpu/reg_class.cc)
- [src/cpu/reg_class.hh](src/cpu/reg_class.hh)
- [src/cpu/simple/atomic.cc](src/cpu/simple/atomic.cc)
- [src/cpu/simple/atomic.hh](src/cpu/simple/atomic.hh)
- [src/cpu/simple/base.cc](src/cpu/simple/base.cc)
- [src/cpu/simple/base.hh](src/cpu/simple/base.hh)
- [src/cpu/simple/exec_context.hh](src/cpu/simple/exec_context.hh)
- [src/cpu/simple/timing.cc](src/cpu/simple/timing.cc)
- [src/cpu/simple/timing.hh](src/cpu/simple/timing.hh)
- [src/cpu/utils.hh](src/cpu/utils.hh)
- [src/dev/arm/gic_v3_its.cc](src/dev/arm/gic_v3_its.cc)
- [src/dev/arm/gic_v3_its.hh](src/dev/arm/gic_v3_its.hh)
- [src/dev/arm/smmu_v3_ports.cc](src/dev/arm/smmu_v3_ports.cc)
- [src/dev/arm/smmu_v3_ports.hh](src/dev/arm/smmu_v3_ports.hh)
- [src/dev/arm/smmu_v3_proc.cc](src/dev/arm/smmu_v3_proc.cc)
- [src/dev/arm/smmu_v3_proc.hh](src/dev/arm/smmu_v3_proc.hh)
- [src/mem/ruby/common/SubBlock.cc](src/mem/ruby/common/SubBlock.cc)
- [src/mem/ruby/common/SubBlock.hh](src/mem/ruby/common/SubBlock.hh)

</details>



## Purpose and Scope

This page provides a detailed technical explanation of how gem5's out-of-order CPU model (O3CPU) manages dynamic instructions (`DynInst`), from their creation to retirement. It covers the lifecycle of dynamic instructions, the register renaming mechanism, instruction queuing, reorder buffer (ROB) management, and the execution mechanism that enables out-of-order processing with correct in-order commit. Implementation details, key data flow, and primary classes/functions are explained, including mermaid diagrams that bridge conceptual understanding with code entities.

---

## DynInst: Dynamic Instruction Representation

The `DynInst` class encapsulates the state of a single dynamic instruction as it flows through the O3CPU pipeline. It tracks the instruction’s architectural and physical register mappings, execution status, exceptions, and placement in processor queues.

### Core Structure

The `DynInst` class inherits from `ExecContext` and `RefCounted` and contains:

- **Sequence number (`seqNum`)**: Unique per instruction dynamic instance, used to maintain program order.
- **Static instruction pointer (`staticInst`)**: Points to the decoded static instruction template for this dynamic instance.
- **CPU pointer (`cpu`)**: Reference back to the O3CPU instance.
- **Thread state pointer (`thread`)**: Maintains thread-specific state.
- **Instruction status bits** and **flags** track its current life cycle state.
- **Register mappings**: Arrays holding architectural and physical register identifiers.
- **Fault information**, execution trace data, and result queues.

```mermaid
classDiagram
    class "DynInst" {
        +InstSeqNum seqNum
        +StaticInstPtr staticInst
        +CPU* cpu
        +ThreadState* thread
        +Fault fault
        +trace::InstRecord* traceData
        -bitset~Status~ status
        -bitset~Flags~ instFlags
        -queue~InstResult~ instResult
        -PCStateBase* pc
        +execute() Fault
        +initiateAcc() Fault
        +completeAcc(PacketPtr) Fault
    }
    
    class "Arrays" {
        +size_t numSrcs
        +size_t numDests
        +RegId* flatDestIdx
        +PhysRegIdPtr* destIdx
        +PhysRegIdPtr* prevDestIdx
        +PhysRegIdPtr* srcIdx
        +uint8_t* readySrcIdx
    }
    
    class "ExecContext" {
        <<interface>>
    }
    
    class "RefCounted" {
        <<interface>>
    }
    
    "DynInst" --|> "ExecContext"
    "DynInst" --|> "RefCounted"
    "DynInst" *-- "Arrays" : "embedded"
```

**Sources:** [src/cpu/o3/dyn_inst.hh:75-232]()

---

### Memory Layout and Allocation

`DynInst` objects allocate arrays for source and destination registers inline within the same memory block using a custom allocator. This packed memory layout improves cache performance and reduces allocation overhead.

```mermaid
graph LR
    subgraph DynInst_Memory_Layout
        A["DynInst_Object"] --> B["Arrays_Structure"]
        B --> C["flatDestIdx_array"]
        B --> D["destIdx_array"]
        B --> E["prevDestIdx_array"]
        B --> F["srcIdx_array"]
        B --> G["readySrcIdx_array"]
    end
```

- The `operator new(size_t, Arrays &)` allocates space for the object and its internal arrays.
- The corresponding `operator delete(void*)` frees the whole block.

**Sources:** [src/cpu/o3/dyn_inst.hh:97-98](), [src/cpu/o3/dyn_inst.cc:51-76]()

---

## Instruction Lifecycle and Status Tracking

`DynInst` tracks each dynamic instruction’s progress through distinct pipeline events using a bitset of statuses. Multiple status bits may be set simultaneously.

| Status             | Description                              |
|--------------------|------------------------------------------|
| IqEntry            | Instruction is in the Instruction Queue (IQ)          |
| RobEntry           | Instruction is in the Reorder Buffer (ROB)             |
| LsqEntry           | Memory instruction is in the Load/Store Queue (LSQ)   |
| Completed          | Instruction has finished execution                     |
| ResultReady        | Instruction’s result is ready                           |
| CanIssue           | Instruction is ready for issue                          |
| Issued             | Instruction has been issued to FU                       |
| Executed           | Instruction has executed                                |
| CanCommit          | Instruction is ready to commit                          |
| AtCommit           | Instruction has reached the commit stage                |
| Committed          | Instruction has retired (committed)                     |
| Squashed           | Instruction is squashed due to branch misprediction or exception |

### Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Created: "Constructor"
    Created --> IqEntry: "Insert into IQ"
    IqEntry --> CanIssue: "Operands Ready"
    CanIssue --> Issued: "Issue to FU"
    Issued --> Executed: "Executed"
    Executed --> ResultReady: "Result available"
    Executed --> Completed: "Complete"
    
    state MemInst {
        Executed --> LsqEntry: "Memory op request"
        LsqEntry --> Completed: "Memory access done"
    }
    
    Completed --> CanCommit: "At ROB head"
    CanCommit --> AtCommit: "Commit processing"
    AtCommit --> Committed: "Retire"
    Committed --> [*]
    
    IqEntry --> Squashed: "Branch mispredict"
    RobEntry --> Squashed: "Exception"
    Squashed --> [*]
```

**Sources:** [src/cpu/o3/dyn_inst.hh:144-172](), [src/cpu/o3/cpu.cc:1132-1148]()

---

## Register Renaming

Renaming transforms architectural registers into physical registers to remove WAR and WAW hazards.

### Renaming Data Structures in DynInst

```mermaid
graph TB
    subgraph DynInst_Register_Arrays
        FD["_flatDestIdx (Architectural)"] 
        D["_destIdx (Physical)"]
        PD["_prevDestIdx (Physical)"]
        S["_srcIdx (Physical)"]
        R["_readySrcIdx (Source ready flags)"]
    end
    
    subgraph CPU_Rename_Maps
        RM["renameMap[tid] (Speculative Mapping)"]
        CRM["commitRenameMap[tid] (Committed Mapping)"]
    end
    
    RM -.-> D
    CRM -.-> PD
```

- `_flatDestIdx`: Architectural destination registers
- `_destIdx`: Current speculative physical destination registers for this instruction
- `_prevDestIdx`: Physical registers mapped at previous rename (for recovery)
- `_srcIdx`: Physical source registers mapped at rename stage
- `_readySrcIdx`: Ready flags for each source operand

### Renaming Process Highlights

1. When instructions enter the Rename stage, the speculative `renameMap` translates architectural source registers to physical source registers, recorded in the instruction’s `_srcIdx`.
2. For destinations, the processor allocates new physical registers from a free list, storing old physical mappings into `_prevDestIdx` for potential recovery.
3. The speculative `renameMap` is updated with the new physical mappings.
4. The committed architectural to physical map is stored separately in `commitRenameMap`.
5. The scoreboard tracks the readiness of physical registers to avoid hazards.

### Auxiliary Structures

| Structure       | Role                                             | Location                      |
|-----------------|-------------------------------------------------|-------------------------------|
| `renameMap`     | Speculative rename map per thread                | `src/cpu/o3/rename_map.hh`    |
| `commitRenameMap`| Committed architectural-to-physical map          | `src/cpu/o3/rename_map.hh`    |
| `FreeList`      | Pool of free physical registers                   | `src/cpu/o3/free_list.hh`     |
| `Scoreboard`    | Bits indicating readiness of physical registers  | `src/cpu/o3/scoreboard.hh`    |

### Physical Register File

The O3CPU's physical register file is unified, covering several register classes:

```mermaid
graph LR
    subgraph Physical_Register_File
        IntRegs["Integer Registers (numPhysIntRegs)"]
        FloatRegs["Float Registers (numPhysFloatRegs)"]
        VecRegs["Vector Registers (numPhysVecRegs)"]
        VecPredRegs["Vector Pred Registers (numPhysVecPredRegs)"]
        MatRegs["Matrix Registers (numPhysMatRegs)"]
        CCRegs["Condition Code Registers (numPhysCCRegs)"]
    end
    
    PhysRegIdPtr --> IntRegs
    PhysRegIdPtr --> FloatRegs
    PhysRegIdPtr --> VecRegs
    PhysRegIdPtr --> VecPredRegs
    PhysRegIdPtr --> MatRegs
    PhysRegIdPtr --> CCRegs
```

**Sources:**   
- Register renaming details: [src/cpu/o3/dyn_inst.hh:220-236](), [src/cpu/o3/cpu.cc:89-100](), [src/cpu/o3/cpu.cc:238-261]()  
- Physical register file: [src/cpu/o3/cpu.cc:89-95](), [src/cpu/o3/regfile.hh:68-85]()

---

## Instruction Execution Flow

### Execution Overview

After instructions are renamed and placed in the IQ, the Issue, Execute, and Writeback stages process them:

```mermaid
sequenceDiagram
    participant IEW as "IEW Stage"
    participant DynInst
    participant FU as "Functional Unit"
    participant RegFile as "Register File"
    participant LSQ as "Load/Store Queue"
    
    IEW->>DynInst: Issue to FU
    DynInst->>DynInst: setIssued()
    
    alt Non-memory instruction
        DynInst->>RegFile: Read sources
        DynInst->>FU: execute()
        FU-->>DynInst: Result
        DynInst->>RegFile: Write result to destIdx
        DynInst->>DynInst: setResultReady(), setCompleted()
    else Memory instruction
        DynInst->>RegFile: Read sources
        DynInst->>FU: initiateAcc()
        DynInst->>LSQ: Send memory request
        loop Wait for memory response
        LSQ-->>DynInst: completeAcc(pkt)
        DynInst->>RegFile: Write result (loads)
        DynInst->>DynInst: setCompleted()
        end
    end
```

### Execution Functions in DynInst

- `execute()`: Executes non-memory operations or initiates memory accesses. Calls the static instruction's `execute()` method.  
- `initiateAcc()`: For loads/stores, initiates the memory request via LSQ.  
- `completeAcc(PacketPtr pkt)`: Completes a memory operation once the memory response arrives.

```cpp
// execute, initiateAcc, completeAcc public interfaces in DynInst
Fault execute();
Fault initiateAcc();
Fault completeAcc(PacketPtr pkt);
```

**Sources:** [src/cpu/o3/dyn_inst.hh:114-121](), [src/cpu/o3/dyn_inst.cc:135-189]()

---

## Instruction Results and Completion

### Result Storage

`DynInst` keeps a queue of `InstResult` objects, each holding a single destination register's committed result:

```mermaid
classDiagram
    class DynInst {
        -queue~InstResult~ instResult
        +setIntRegOperand(idx, val)
        +setFloatRegOperand(idx, val)
        +setVecRegOperand(idx, val)
    }
    class InstResult {
        +ResultType type
        +RegVal data
        +vector~uint8_t~ vecData
    }
    DynInst *-- InstResult
```

### Commit Process

Instructions are committed in order at the head of the ROB once they have:

- Completed execution
- No faults remaining
- All dependencies satisfied

The commit stage:

- Updates the committed rename map
- Frees previous physical registers associated with destination architectural registers back to the free list
- Updates statistics
- Calls the instruction's `instDone()` method to signal completion and remove from in-flight lists.

```mermaid
graph TD
    A["Instruction at ROB Head"] --> B{"Completed?"}
    B -->|No| Z["Wait until completion"]
    B -->|Yes| C{"Fault?"}
    C -->|Yes| D["Trap to handler and squash younger instructions"]
    C -->|No| E{"Store instruction?"}
    E -->|Yes| F["Write data to memory through LSQ"]
    E -->|No| G["Update commitRenameMap"]
    F --> G
    G --> H["Free previous destination physregs to FreeList"]
    H --> I["Update statistics"]
    I --> J["Remove instruction from ROB"]
    J --> K["Call instDone()"]
    K --> L["Remove instruction from instList"]
```

#### `instDone()` Method

Called upon instruction retirement to update per-thread and global statistics and service any outstanding events related to instruction counts.

```cpp
// src/cpu/o3/cpu.cc:1132-1148
void CPU::instDone(ThreadID tid, const DynInstPtr &inst)
{
    if (!inst->isMicroop() || inst->isLastMicroop()) {
        thread[tid]->numInst++;
        thread[tid]->threadStats.numInsts++;
        commitStats[tid]->numInstsNotNOP++;
        
        thread[tid]->comInstEventQueue.serviceEvents(thread[tid]->numInst);
    }
    thread[tid]->numOp++;
    thread[tid]->threadStats.numOps++;
    commitStats[tid]->numOpsNotNOP++;
    
    probeInstCommit(inst->staticInst, inst->pcState().instAddr());
}
```

**Sources:** [src/cpu/o3/cpu.cc:1132-1161](), [src/cpu/o3/rob.hh:68-85]()

---

## Squashing and Recovery

On mispredictions or exceptions, the pipeline must squash younger instructions and restore register states:

- Squashed instructions are marked with `Squashed*` status bits indicating their location when squashed (ROB, IQ, or LSQ).
- The previous physical register mappings (`prevDestIdx`) are used to restore architectural register mappings in `renameMap` to the last committed state.
- Squashed instructions are removed from the instruction list and their physical registers freed.

```mermaid
graph TD
    A["Squash signal"] --> B["Mark instruction as Squashed"]
    B --> C{"In ROB?"}
    C -->|Yes| D["Set SquashedInROB"]
    C -->|No| E{"In IQ?"}
    E -->|Yes| F["Set SquashedInIQ"]
    E -->|No| G{"In LSQ?"}
    G -->|Yes| H["Set SquashedInLSQ"]
    
    D --> I["Free physical dest registers"]
    F --> I
    H --> I
    
    I --> J["Restore renameMap from commitRenameMap"]
    J --> K["Remove instruction from instList"]
```

**Sources:** [src/cpu/o3/cpu.cc:1164-1233](), [src/cpu/o3/cpu.cc:1236-1253]()

---

## Integration with CPU Components

### CPU Instruction Management

The `o3::CPU` class manages global lists of instructions and coordinates insertion/removal:

- `instList`: List of all dynamic instructions currently in the pipeline.
- `removeList`: Queue of instructions scheduled for removal from `instList`.

Pipeline stages interact as follows:

- Fetch and Decode add instructions via `addInst()` to `instList`.
- Commit and squash logic schedule instruction removal.
- `cleanUpRemovedInsts()` removes instructions from `instList` after commit or squash.

```mermaid
graph LR
    subgraph CPU_Class
        InstList["instList (list<DynInstPtr>)"]
        RemoveList["removeList (queue<ListIt>)"]
    end
    
    Fetch -->|addInst| InstList
    Commit -->|removeFrontInst| RemoveList
    SquashLogic -->|removeInstsNotInROB| RemoveList
    
    CleanUpRemovedInsts -->|process| RemoveList
    CleanUpRemovedInsts -->|erase| InstList
```

**Sources:** [src/cpu/o3/cpu.cc:1123-1271](), [src/cpu/o3/cpu.hh:543-546]()

---

### Reference Counting

The `RefCounted` base class implements reference counting for `DynInst` objects. Each pipeline structure (queues, LSQ, ROB, IQ) holds `DynInstPtr` references.

- When the last reference to a `DynInst` is dropped (usually after commit and removal from all queues), the instruction object is automatically destructed.

This memory management pattern avoids manual deletes and dangling pointers.

**Sources:** [src/cpu/o3/dyn_inst.hh:75](), [src/cpu/o3/dyn_inst_ptr.hh:44-50]()

---

# Summary

This page detailed the management and execution of dynamic instructions within the O3CPU model:

- The `DynInst` class tracks dynamic runtime state.
- Register renaming maps architectural to physical registers speculatively.
- Instructions flow through IQ, ROB, LSQ, IEW, and commit stages, driven by status bits.
- Execution is handled out-of-order, with in-order commit enforced by the ROB.
- Squash and recovery use saved mappings and status bits to restore consistent state.
- The CPU manages instruction lifetime and uses reference-counted smart pointers for safe memory management.

For pipeline stage details and how these components interact step-by-step, see the [O3 Pipeline Stages](4.3.1) and [Out-of-Order CPU Architecture](4.3) pages.

---

**Sources:**  
- [src/cpu/o3/dyn_inst.hh:75-232]()  
- [src/cpu/o3/dyn_inst.cc:40-200]()  
- [src/cpu/o3/cpu.cc:70-179, 1123-1271, 1132-1161, 1164-1253]()  
- [src/cpu/o3/cpu.hh:40-210, 540-570]()  
- [src/cpu/o3/rename_map.hh]()  
- [src/cpu/o3/free_list.hh]()  
- [src/cpu/o3/scoreboard.hh]()  
- [src/cpu/o3/regfile.hh:68-85]()  
- [src/cpu/o3/rob.hh:60-90]()  
- [src/cpu/o3/dyn_inst_ptr.hh:40-60]()

---

