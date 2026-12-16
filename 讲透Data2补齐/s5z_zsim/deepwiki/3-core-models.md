<!-- source: DeepWiki mcp.deepwiki.com · repo s5z/zsim · page 3 Core Models · fetched 2026-11-22 -->

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_recorder.cpp](src/core_recorder.cpp)
- [src/core_recorder.h](src/core_recorder.h)
- [src/ooo_core.cpp](src/ooo_core.cpp)
- [src/ooo_core.h](src/ooo_core.h)
- [src/ooo_core_recorder.cpp](src/ooo_core_recorder.cpp)
- [src/ooo_core_recorder.h](src/ooo_core_recorder.h)
- [src/timing_cache.cpp](src/timing_cache.cpp)

</details>



Core models in zsim simulate processor cores with varying levels of detail and complexity. This page provides an overview of the core model architecture, the available core types, and how they simulate processor execution in the zsim simulator. For information about how cores interact with the memory hierarchy, see [Memory Hierarchy](#4).

## Core Model Architecture Overview

In zsim, core models handle the simulation of instruction execution while maintaining accurate timing information. The core models use PIN instrumentation to intercept application instructions and simulate their execution within the architectural model.

```mermaid
flowchart TD
    subgraph "Core Base Architecture"
        Core["Core<br>(Abstract Base Class)"]
        Core -->|extends| SimpleCore["SimpleCore<br>In-order execution"]
        Core -->|extends| OOOCore["OOOCore<br>Out-of-order execution"]
        
        CoreRecorder["CoreRecorder<br>(Event timing for simple cores)"]
        OOOCoreRecorder["OOOCoreRecorder<br>(Event timing for OOO cores)"]
        
        SimpleCore -->|uses| CoreRecorder
        OOOCore -->|uses| OOOCoreRecorder
    end
    
    subgraph "Simulation Components"
        PIN["PIN Tool"]
        FilterCache["FilterCache<br>(L1 Cache)"]
        EventRec["EventRecorder"]
        
        PIN -->|instruments| Core
        Core -->|accesses| FilterCache
        CoreRecorder -->|records to| EventRec
        OOOCoreRecorder -->|records to| EventRec
    end
    
    subgraph "Core Instrumentation Functions"
        LoadFunc["LoadFunc()"]
        StoreFunc["StoreFunc()"] 
        BblFunc["BblFunc()"]
        BranchFunc["BranchFunc()"]
        
        PIN -->|calls| LoadFunc & StoreFunc & BblFunc & BranchFunc
        LoadFunc & StoreFunc & BblFunc & BranchFunc -->|invoke methods on| Core
    end
```

Sources: [src/ooo_core.h:362-486](), [src/core_recorder.h:34-97](), [src/ooo_core_recorder.h:38-122]()

Core models in zsim serve two primary roles:
1. **Functional Simulation**: Executing the application's instructions correctly
2. **Timing Simulation**: Recording and tracking events to model performance accurately

Each core model follows zsim's two-phase simulation approach:
1. **Bound Phase**: Fast functional simulation without contention
2. **Weave Phase**: Detailed timing simulation with contention

## Simple Core Model

The simple core model represents an in-order processor with a straightforward pipeline. While it has less detailed modeling than the out-of-order model, it offers faster simulation speeds.

Key characteristics:
- Single-issue in-order execution
- Sequential instruction processing
- Basic cache interaction
- Uses `CoreRecorder` for tracking timing events

### Core Recorder

The `CoreRecorder` manages timing events for simple cores through the following states:

```mermaid
stateDiagram-v2
    HALTED --> RUNNING: notifyJoin()
    RUNNING --> DRAINING: notifyLeave()
    DRAINING --> HALTED: last event simulated
    RUNNING --> RUNNING: record()
```

Sources: [src/core_recorder.h:36-40](), [src/core_recorder.cpp:52-241]()

The core recorder tracks:
- Core state (HALTED, RUNNING, DRAINING)
- Timing events for memory accesses
- Cycle accounting for accurate performance simulation
- Gap cycles between bound and weave phases

## Out-of-Order Core Model

The out-of-order core model (`OOOCore`) provides a detailed simulation of modern superscalar, out-of-order processors. It models key components like instruction scheduling, register renaming, and speculative execution.

```mermaid
flowchart TD
    subgraph "OOOCore Pipeline Model"
        Fetch["Fetch Stage<br>FETCH_BYTES_PER_CYCLE=16"]
        Decode["Decode Stage<br>DECODE_STAGE=4"]
        Issue["Issue Stage<br>ISSUES_PER_CYCLE=4<br>ISSUE_STAGE=7"]
        Dispatch["Dispatch Stage<br>DISPATCH_STAGE=13"]
        Execute["Execute Stage"]
        Memory["Memory Access<br>L1D_LAT=4"]
        Complete["Completion/Writeback"]
        Retire["Retire Stage"]
        
        Fetch -->|instruction bytes| Decode
        Decode -->|decoded uops| Issue
        Issue -->|scheduled uops| Dispatch
        Dispatch -->|dispatched uops| Execute
        Execute -->|executed uops| Complete
        Execute -.->|loads/stores| Memory
        Memory -.->|data| Complete
        Complete -->|completed uops| Retire
    end
    
    subgraph "OOOCore Components"
        BranchPred["BranchPredictorPAg<br>(Branch Prediction)"]
        InsWindow["WindowStructure<br>(Instruction Window)"]
        ROB["ReorderBuffer<br>(128 entries, width 4)"]
        LoadQ["Load Queue<br>(32 entries)"]
        StoreQ["Store Queue<br>(32 entries)"]
        RegScoreboard["Register Scoreboard"]
        
        Fetch -.->|predictions| BranchPred
        Issue -.->|scheduling| InsWindow
        Dispatch -.->|register tracking| RegScoreboard
        Memory -.->|load tracking| LoadQ
        Memory -.->|store tracking| StoreQ
        Complete -.->|reorder buffer| ROB
    end
```

Sources: [src/ooo_core.h:362-486](), [src/ooo_core.cpp:47-52](), [src/ooo_core.cpp:58-77]()

The OOO core model includes several key components:

### Branch Predictor

The branch predictor uses a two-level predictor with:
- Branch history shift registers (BHSR)
- Pattern history table (PHT) with 2-bit saturating counters
- XOR-based indexing for improved accuracy

### Instruction Window and Scheduling

The instruction window (`WindowStructure`) manages:
- Resource allocation for instructions
- Port-based scheduling (similar to real processors)
- Out-of-order issue while respecting dependencies

### Reorder Buffer and Queues

- `ReorderBuffer`: Tracks in-flight instructions (128 entries, retire width of 4)
- Load Queue: Manages pending loads (32 entries)
- Store Queue: Manages pending stores (32 entries)

### Register Dependency Tracking

The register scoreboard tracks register dependencies by storing the cycle when each register will be available:
- `regScoreboard`: Array of timestamps when registers will be available
- Used to enforce data dependencies between instructions

### Basic Block Processing

The core processes instructions in basic blocks (BBLs), which are straight-line code sequences:

```mermaid
flowchart LR
    PIN["PIN Tool"] -->|"BblFunc()"| OOOCore["OOOCore"]
    OOOCore -->|"bbl()"| SimulateBBL["Simulate previous BBL"]
    SimulateBBL -->|"for each uop"| ProcessUop["Process uop<br>- Calculate dependencies<br>- Schedule execution<br>- Update scoreboard"]
    OOOCore -->|"record()"| Recorder["OOOCoreRecorder"]
```

Sources: [src/ooo_core.cpp:161-446]()

## OOO Core Recorder

The `OOOCoreRecorder` is a specialized event recorder for out-of-order cores that manages more complex timing events:

```mermaid
flowchart TD
    subgraph "OOOCoreRecorder Events"
        OOOIssueEvent["OOOIssueEvent<br>(Beginning of instruction execution)"]
        OOODispatchEvent["OOODispatchEvent<br>(Dispatch to execution units)"]
        OOORespEvent["OOORespEvent<br>(Memory response events)"]
        FutureResponses["Future Responses Queue<br>(Pending memory operations)"]
        
        OOOIssueEvent -->|parent/child| OOODispatchEvent
        OOODispatchEvent -->|memory access| OOORespEvent
        OOORespEvent -->|tracks in| FutureResponses
    end
    
    subgraph "Core State Management"
        CoreState["Core State<br>(HALTED/RUNNING/DRAINING)"]
        SimPhases["Simulation Phases<br>(Bound/Weave)"]
        
        notifyJoin["notifyJoin()"]
        notifyLeave["notifyLeave()"]
        recordAccess["recordAccess()"]
        cSimStart["cSimStart()"]
        cSimEnd["cSimEnd()"]
        
        notifyJoin & notifyLeave -->|updates| CoreState
        recordAccess -->|creates events| OOOIssueEvent & OOODispatchEvent & OOORespEvent
        cSimStart & cSimEnd -->|synchronize| SimPhases
    end
```

Sources: [src/ooo_core_recorder.h:38-122](), [src/ooo_core_recorder.cpp:37-98](), [src/ooo_core_recorder.cpp:102-366]()

The OOO Core Recorder manages:
- Complex event dependencies for out-of-order execution
- Dispatch and response events for memory operations
- Event prioritization and scheduling
- Timing adjustments between simulation phases

### Event Recording and Timing Simulation

When a core performs operations (especially memory accesses), it creates timing records that are managed by the recorder:

1. `recordAccess()` captures memory operations
2. Events are created to model instruction issue, dispatch, and completion
3. Parent-child relationships between events are established
4. During weave phase, events are simulated to account for contention

## Core Model Configuration

Core models are configured through zsim's configuration file. Below is a sample configuration for an out-of-order core:

```
// Example OOO core configuration
sys = {
    cores = {
        nehalem = {
            type = "OOO";
            cores = 4;
            icache = "l1i";
            dcache = "l1d";
        };
    };
    
    l1d = {
        caches = 4;
        size = 32768;
        array = {
            type = "SetAssoc";
            ways = 8;
        };
    };
    
    l1i = {
        caches = 4;
        size = 32768;
        array = {
            type = "SetAssoc";
            ways = 4;
        };
    };
};
```

## Core Model Statistics

Core models collect detailed performance statistics:

| Statistic | Description |
|-----------|-------------|
| cycles | Unhalted cycles during simulation |
| cCycles | Cycles due to contention stalls |
| instrs | Total simulated instructions |
| uops | Total retired micro-operations |
| bbls | Basic blocks simulated |
| mispredBranches | Mispredicted branches |
| fetchStalls | Cycles stalled in fetch stage |
| decodeStalls | Cycles stalled in decode stage |
| issueStalls | Cycles stalled in issue stage |

Sources: [src/ooo_core.cpp:79-116]()

## Interaction with Memory Hierarchy

The core models interact with the memory hierarchy through L1 instruction and data caches:

```mermaid
flowchart TD
    Core["Core Model"] -->|"load(addr)"| L1D["L1 Data Cache"]
    Core -->|"bbl(addr)"| L1I["L1 Instruction Cache"]
    
    L1D -->|"miss"| L2["L2 Cache"]
    L1I -->|"miss"| L2
    
    L1D & L1I -->|"FilterCache::load()/store()"| Recorder["CoreRecorder"]
    Recorder -->|"record()"| Events["Timing Events"]
```

Sources: [src/ooo_core.cpp:136-148](), [src/ooo_core.cpp:254-294]()

When accessing memory:
1. Core calls `load()` or `store()` with memory address
2. `FilterCache` handles the access and reports timing
3. Core recorder creates timing events
4. Events are simulated during weave phase to model contention

For more details on memory hierarchy modeling, see [Cache System](#4.1).

---

