<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · extra page Task Management Architecture · fetched 2026-11-16 -->

# Task Management Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs](src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs)
- [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs](src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs](src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs](src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs)
- [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs)

</details>



## Purpose and Scope

This document describes the multi-threaded task management architecture used in B2R2's CFG recovery system. The architecture coordinates parallel analysis of multiple functions through an agent-based mailbox pattern, managing dependencies between function builders, and handling various recovery scenarios including cyclic dependencies and jump table analysis.

For details on the CFG building strategies that run within this architecture, see [4.1.3](#4.1.3). For information on how builders manage their internal state, see [4.1.2](#4.1.2). For dependency tracking mechanisms, see [4.1.4](#4.1.4).

## Architecture Overview

The task management system implements a hierarchical multi-threaded architecture where a central scheduler coordinates multiple worker threads through message passing. The design separates concerns between orchestration (scheduling and coordination), execution (workers processing builders), and state management (tracking dependencies and builder states).

### High-Level Component Diagram

```mermaid
graph TB
    RM["RecoveryMission<br/>(Entry Point)"]
    TM["TaskManager<br/>(Coordinator)"]
    TS["TaskScheduler<br/>(Agent-based State Manager)"]
    Stream["TaskWorkerCommandStream<br/>(Thread-safe Queue)"]
    
    subgraph Workers["Worker Pool"]
        W1["TaskWorker[0]"]
        W2["TaskWorker[1]"]
        WN["TaskWorker[n-1]"]
    end
    
    subgraph State["Shared State"]
        CBT["CFGBuilderTable<br/>(All Builders)"]
        FDM["FunctionDependenceMap<br/>(Dependency Graph)"]
        JTRN["JmpTableRecoveryNotebook<br/>(Jump Table State)"]
    end
    
    RM --> TM
    TM --> TS
    TM --> W1
    TM --> W2
    TM --> WN
    
    TS --> CBT
    TS --> FDM
    TS --> JTRN
    
    W1 --> Stream
    W2 --> Stream
    WN --> Stream
    
    Stream --> TS
    
    TS -.->|"Assigns Tasks"| Stream
    TS -.->|"Reports Results"| TS
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:32-91](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-566]()

## RecoveryMission

`RecoveryMission` is the entry point for the entire CFG recovery process. It initializes the multi-threaded infrastructure and blocks until all workers complete.

### Initialization Process

```mermaid
graph LR
    Start["RecoveryMission.Execute"]
    NumThreads["Calculate Thread Count<br/>(CPU Count / 2)"]
    CreateMgr["Create TaskManager"]
    InitLog["Initialize Debug Logger"]
    StartMgr["TaskManager.Start()"]
    Wait["Wait for All Workers"]
    Return["Return CFGBuilderTable"]
    
    Start --> NumThreads
    NumThreads --> CreateMgr
    CreateMgr --> InitLog
    InitLog --> StartMgr
    StartMgr --> Wait
    Wait --> Return
```

The thread count is computed as `Environment.ProcessorCount / 2` to avoid over-subscription and allow other system processes to run efficiently.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:38-44]()

### Key Responsibilities

| Responsibility | Implementation |
|----------------|----------------|
| Thread Pool Size | Computes `numThreads = Environment.ProcessorCount / 2` |
| Manager Creation | Instantiates `TaskManager` with builders, strategy, and thread count |
| Debug Logging | Initializes per-thread loggers when `CFGDEBUG` is defined |
| Synchronization | Blocks on `Task.WhenAll` waiting for worker completion |
| Result Collection | Returns the populated `CFGBuilderTable` |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:32-91]()

## TaskManager

`TaskManager` orchestrates the entire recovery process by creating the scheduler, worker threads, and managing the initial task distribution.

### Component Creation and Startup

```mermaid
sequenceDiagram
    participant TM as TaskManager
    participant Stream as TaskWorkerCommandStream
    participant TS as TaskScheduler
    participant Workers as Worker Threads
    participant Builders as CFGBuilderTable
    
    TM->>Stream: Create command stream
    TM->>TS: Create scheduler(builders, strategy, stream, depMap)
    TM->>TS: Start(cancellationToken)
    TS-->>TM: Return msgbox
    
    loop For each thread
        TM->>Workers: Create TaskWorker(idx, scheduler, strategy, stream, token)
    end
    
    TM->>TS: Find candidate functions
    
    loop For each candidate
        TM->>Builders: GetOrCreateBuilder(msgbox, addr)
        alt Not external
            TM->>Builders: Reload(builder, msgbox)
        end
    end
    
    loop For each candidate
        TM->>TS: StartBuilding(addr)
    end
    
    TM->>Workers: Wait for all workers
    Workers-->>TM: All complete
    
    TM->>Builders: Update callers from depMap
    TM-->>TM: Return builders
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:46-91]()

### Startup Sequence Details

The `Start()` method follows a careful sequence to avoid race conditions:

1. **Find Candidates:** Uses `strategy.FindCandidates` to identify initial functions
2. **Create Builders:** For each candidate, creates or retrieves builders through `CFGBuilderTable`
3. **Reload Non-External:** External function builders skip reloading since they're already complete
4. **Schedule Tasks:** Posts `StartBuilding` commands only after all builders are ready
5. **Wait for Completion:** Blocks on `Task.WhenAll` until all workers finish
6. **Update Callers:** Populates each builder's caller set from the `FunctionDependenceMap`

**Key Implementation Detail:** Tasks are scheduled last (line 83) to prevent workers from accessing builders that haven't been fully initialized yet.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:74-91]()

## TaskScheduler

`TaskScheduler` is the central coordinator implemented as an F# `Agent` (mailbox processor). It maintains global state and handles all synchronization between workers.

### Agent Architecture

The scheduler runs in its own thread processing messages from a mailbox. This agent-based pattern provides thread-safe state management without explicit locking.

```mermaid
graph TB
    subgraph External["External Threads"]
        W1["Worker 1"]
        W2["Worker 2"]
        Builder["CFGBuilder"]
    end
    
    subgraph Agent["TaskScheduler Agent Thread"]
        Msgbox["Agent Mailbox<br/>(FIFO Queue)"]
        Schedule["schedule() Loop"]
        
        Msgbox --> Schedule
    end
    
    subgraph State["Scheduler State"]
        GlobalCtx["'GlCtx<br/>(Global Context)"]
        JTNotes["JmpTableRecoveryNotebook"]
        WorkingSet["HashSet&lt;Addr&gt;<br/>(Active Functions)"]
    end
    
    W1 -->|"Post Command"| Msgbox
    W2 -->|"Post Command"| Msgbox
    Builder -->|"PostAndReply"| Msgbox
    
    Schedule --> State
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-566]()

### Command Types

The scheduler processes various command types defined in `TaskManagerCommand`:

| Command | Purpose | Synchronous |
|---------|---------|-------------|
| `StartBuilding` | Schedule a function for analysis | No |
| `AddDependency` | Record caller-callee dependency | Yes (replies with context) |
| `ReportCFGResult` | Worker reports completion status | No |
| `GetNonReturningStatus` | Query if function returns | Yes |
| `GetBuildingContext` | Retrieve current builder context | Yes |
| `GetNextFunctionAddress` | Get address of next function | Yes |
| `NotifyJumpTableRecovery` | Register jump table recovery | Yes |
| `NotifyBogusJumpTableEntry` | Report invalid table entry | Yes |
| `CancelJumpTableRecovery` | Cancel table recovery | No |
| `ReportJumpTableSuccess` | Confirm table entry | Yes |
| `AccessGlobalContext` | Read global state | Yes |
| `UpdateGlobalContext` | Modify global state | No |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskManagerCommand.fs]() (referenced), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:500-549]()

### State Management

The scheduler maintains three critical pieces of state:

```mermaid
graph LR
    subgraph GlobalState["Scheduler State (Non-thread-safe)"]
        GC["globalCtx: 'GlCtx<br/>(User-defined global state)"]
        JN["jmptblNotes: JmpTableRecoveryNotebook<br/>(Jump table tracking)"]
        WS["workingSet: HashSet&lt;Addr&gt;<br/>(Functions currently building)"]
        MB["msgbox: Agent&lt;TaskManagerCommand&gt;<br/>(Message handler)"]
    end
    
    GC -.->|"Accessed via"| MB
    JN -.->|"Accessed via"| MB
    WS -.->|"Accessed via"| MB
```

All state access occurs through the agent's message processing loop, ensuring thread safety without explicit locks.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:43-49]()

### Builder Lifecycle Management

The scheduler implements a complex state machine for builder lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Initialized: GetOrCreateBuilder
    Initialized --> InProgress: Authorize()
    InProgress --> Verifying: StartVerifying()
    InProgress --> Stopped: Stop()
    InProgress --> Invalid: Invalidate()
    
    Verifying --> Finished: Finalize()
    Verifying --> InProgress: Delayed request processed
    
    Stopped --> InProgress: Restart
    Stopped --> Invalid: Rollback
    
    Invalid --> [*]: Removed
    
    Finished --> Initialized: ReInitialize()
    ForceFinished --> Initialized: ReInitialize()
    
    InProgress --> ForceFinished: ForceFinish()
    ForceFinished --> [*]: Complete
    Finished --> [*]: Complete
    
    note right of InProgress
        Worker thread executing
    end note
    
    note right of Stopped
        Waiting for dependency
    end note
    
    note right of ForceFinished
        Cyclic dependency resolved
        by under-approximation
    end note
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:106-124](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:319-385]()

### Cyclic Dependency Resolution

When the working set is empty but builders remain unfinished, the scheduler checks for cyclic dependencies:

```mermaid
sequenceDiagram
    participant TS as TaskScheduler
    participant FDM as FunctionDependenceMap
    participant Tarjan as Tarjan's SCC Algorithm
    participant Strategy as ICFGBuildingStrategy
    
    TS->>TS: terminateIfAllDone()
    alt workingSet.Count = 0
        TS->>TS: checkAndResolveCyclicDependencies()
        TS->>FDM: GetCyclicDependencies()
        FDM->>Tarjan: Compute SCCs
        Tarjan-->>FDM: Return cycles
        FDM-->>TS: Return cycle sets
        
        loop For each cycle
            TS->>TS: getAllStoppedCycle(cycleAddrs)
            alt All stopped
                TS->>Strategy: OnCyclicDependency(deps)
                Strategy-->>TS: Return target builder
                TS->>TS: forceFinish(targetBuilder)
                Note over TS: Mark as NoRet and notify callers
            else Not all stopped
                Note over TS: Wait for more builders to stop
            end
        end
    end
```

The scheduler uses **Tarjan's Strongly Connected Components (SCC)** algorithm to detect cycles in the temporary dependency graph. When a cycle is detected and all functions in the cycle are stopped (waiting), the strategy selects one builder to force-finish as non-returning, breaking the cycle.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:191-217](), [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:142-150]()

### Result Handling

When a worker reports completion, the scheduler processes the result and updates dependent builders:

```mermaid
graph TB
    Report["ReportCFGResult(entryPoint, result)"]
    Remove["Remove from workingSet"]
    
    Report --> Remove
    Remove --> CheckResult
    
    CheckResult{Result Type?}
    
    CheckResult -->|MoveOn| Verify1["StartVerifying()"]
    CheckResult -->|MoveOnButReloadCallers| Verify2["StartVerifying()"]
    CheckResult -->|Wait| Stop["Stop()"]
    CheckResult -->|StopAndReload| Restart["restartBuilder()"]
    CheckResult -->|FailStop| Rollback["rollback()"]
    
    Verify1 --> ConsumeReq1{Delayed<br/>Requests?}
    Verify2 --> ConsumeReq2{Delayed<br/>Requests?}
    Stop --> ConsumeReq3["consumeDelayedRequests()"]
    
    ConsumeReq1 -->|Yes| Done1["Handle requests"]
    ConsumeReq1 -->|No| Finalize1["finalizeBuilder()"]
    
    ConsumeReq2 -->|Yes| RestoreStatus["Restore previous status"]
    ConsumeReq2 -->|No| NotifyCallers["reloadCallersAndFinalizeBuilder()"]
    
    Finalize1 --> Notify["Notify confirmed callers"]
    NotifyCallers --> UpdateCallers["Update all callers"]
    UpdateCallers --> Notify
    
    Notify --> TermCheck["terminateIfAllDone()"]
    RestoreStatus --> TermCheck
    Done1 --> TermCheck
    ConsumeReq3 --> TermCheck
    Restart --> TermCheck
    Rollback --> TermCheck
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:345-385]()

## TaskWorker

Each `TaskWorker` runs in its own thread, consuming builders from the command stream and executing their build strategies.

### Worker Execution Loop

```mermaid
sequenceDiagram
    participant Stream as TaskWorkerCommandStream
    participant Worker as TaskWorker[tid]
    participant Builder as ICFGBuildable
    participant Strategy as ICFGBuildingStrategy
    participant Scheduler as TaskScheduler
    
    loop While not cancelled
        Worker->>Stream: Receive(cancellationToken)
        
        alt NotAvailable
            Stream-->>Worker: No more tasks
            Note over Worker: Exit loop
        else AvailableButNotReceived
            Stream-->>Worker: Try again later
            Note over Worker: Continue loop
        else Received(BuildCFG builder)
            Stream-->>Worker: Builder ready
            Worker->>Builder: Set ThreadID = tid
            
            Worker->>Builder: Build(strategy)
            Builder->>Strategy: Execute building logic
            Strategy-->>Builder: Return CFGResult
            Builder-->>Worker: Return result
            
            Worker->>Scheduler: PostCommand(ReportCFGResult)
            
            alt CFGDEBUG
                Worker->>Worker: flushLog(tid)
            end
        end
    end
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:93-126]()

### Error Handling

Workers wrap builder execution in exception handlers to prevent thread crashes:

```fsharp
try
  let res = builder.Build strategy
  scheduler.PostCommand <| ReportCFGResult(builder.EntryPoint, res)
with e ->
  Console.Error.WriteLine $"Worker ({tid}) failed:\n{e}"
  let failure = FailStop ErrorCase.UnexpectedError
  scheduler.PostCommand <| ReportCFGResult(builder.EntryPoint, failure)
```

This ensures that even if a builder throws an unexpected exception, the worker remains alive and the scheduler is notified of the failure.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:113-119]()

## TaskWorkerCommandStream

The command stream provides thread-safe communication between the scheduler and workers. It implements a mailbox-like interface optimized for the producer-consumer pattern.

### Stream Operations

```mermaid
graph LR
    subgraph Producer["Producer (Scheduler)"]
        Post["Post(BuildCFG builder)"]
        Close["Close()"]
    end
    
    subgraph Stream["TaskWorkerCommandStream"]
        Queue["Internal Queue"]
        State["Stream State"]
    end
    
    subgraph Consumers["Consumers (Workers)"]
        R1["Worker 1: Receive(token)"]
        R2["Worker 2: Receive(token)"]
        RN["Worker N: Receive(token)"]
    end
    
    Post --> Queue
    Close --> State
    
    Queue --> R1
    Queue --> R2
    Queue --> RN
```

The stream returns three possible results:

- **`Received(BuildCFG builder)`**: Successfully dequeued a builder to process
- **`AvailableButNotReceived`**: Another worker got the task, try again
- **`NotAvailable`**: Stream is closed, worker should terminate

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskWorkerCommandStream.fs]() (referenced), [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:55-67]()

## Communication Patterns

### Agent-Based Messaging

The architecture uses F# `Agent` (MailboxProcessor) for asynchronous message passing:

```mermaid
graph TB
    subgraph SyncCalls["Synchronous Calls (PostAndReply)"]
        SC1["AddDependency"]
        SC2["GetBuildingContext"]
        SC3["NotifyJumpTableRecovery"]
    end
    
    subgraph AsyncCalls["Asynchronous Calls (Post)"]
        AC1["StartBuilding"]
        AC2["ReportCFGResult"]
        AC3["CancelJumpTableRecovery"]
    end
    
    subgraph Agent["Agent Mailbox"]
        Queue["Message Queue"]
        Handler["schedule() Handler"]
    end
    
    SyncCalls -->|"Post + Wait"| Queue
    AsyncCalls -->|"Post"| Queue
    
    Queue --> Handler
    
    Handler -.->|"Reply"| SyncCalls
```

**Synchronous operations** use `PostAndReply` to wait for the agent to process the message and return a result. **Asynchronous operations** use `Post` for fire-and-forget messaging.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:54-95](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:500-549]()

### Builder-to-Scheduler Communication

Builders communicate with the scheduler through the `IManagerAccessible` interface:

```mermaid
classDiagram
    class IManagerAccessible {
        <<interface>>
        +StartBuilding(addr)
        +AddDependency(caller, callee) BuildingCtxMsg
        +GetNonReturningStatus(addr) NonReturningStatus
        +GetBuildingContext(addr) BuildingCtxMsg
        +GetNextFunctionAddress(addr) Addr option
        +NotifyJumpTableRecovery(fnAddr, jmptbl) JumpTableRecoveryDecision
        +NotifyBogusJumpTableEntry(fnAddr, tblAddr, idx) bool
        +CancelJumpTableRecovery(fnAddr, insAddr, tblAddr)
        +ReportJumpTableSuccess(fnAddr, tblAddr, idx, potentialNextTarget) bool
        +GetGlobalContext(accessor) 'Res
        +UpdateGlobalContext(updater)
    }
    
    class ManagerChannel {
        -msgbox: Agent~TaskManagerCommand~
        +Post(command)
        +PostAndReply(commandFactory)
    }
    
    class CFGBuildingContext {
        +ManagerChannel: IManagerAccessible
    }
    
    CFGBuildingContext --> IManagerAccessible
    ManagerChannel ..|> IManagerAccessible
    ManagerChannel --> TaskScheduler
```

This interface is implemented as an anonymous object in `InternalFnCFGBuilder` that forwards calls to the scheduler's agent.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:236-302](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:53-95]()

## Thread Safety and Coordination

### Lock-Free Design

The architecture achieves thread safety without explicit locks by:

1. **Isolated Worker State**: Each worker only modifies its assigned builder's context
2. **Agent Serialization**: All shared state modifications go through the scheduler agent
3. **Immutable Messages**: Commands contain immutable data or addresses, not mutable references
4. **Copy-on-Return**: The scheduler returns copies or safe references, never internal state

### Synchronization Points

| Synchronization Point | Mechanism | Purpose |
|----------------------|-----------|---------|
| Builder Assignment | Agent msgbox | Ensures single worker per builder |
| Dependency Registration | Agent msgbox | Serializes dependency graph updates |
| Jump Table Registration | Agent msgbox | Prevents concurrent table modifications |
| Global Context Access | Agent msgbox | Serializes user-defined global state |
| Worker Termination | `Task.WhenAll` | Blocks until all workers complete |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-566]()

### Delayed Request Pattern

When a builder is actively running (`InProgress` state), the scheduler cannot directly modify its state. Instead, it enqueues `DelayedBuilderRequest` messages that are processed after the builder completes:

```mermaid
sequenceDiagram
    participant CallerBldr as Caller Builder
    participant Sched as Scheduler
    participant CalleeBldr as Callee Builder (InProgress)
    participant Queue as DelayedBuilderRequests
    
    CallerBldr->>Sched: Callee finished
    Sched->>CalleeBldr: Check state
    
    alt State = InProgress
        Sched->>Queue: Enqueue(NotifyCalleeSuccess)
        Note over Queue: Will process later
    else State != InProgress
        Sched->>CalleeBldr: Recharge action queue directly
        Sched->>Sched: Schedule builder
    end
    
    Note over CalleeBldr: Later, when result reported...
    
    CalleeBldr->>Sched: ReportCFGResult
    Sched->>Queue: consumeUntilPendingReset()
    
    loop While has requests
        Queue->>Sched: Dequeue request
        
        alt NotifyCalleeSuccess
            Sched->>CalleeBldr: Recharge action queue
        else Rollback
            Sched->>CalleeBldr: Reset and restart
        else NotifyCalleeChange
            Sched->>CalleeBldr: Push UpdateCallEdges action
        else ResetBuilder
            Sched->>CalleeBldr: Restart builder
        end
    end
```

This pattern prevents race conditions where multiple threads might try to modify a builder's action queue simultaneously.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-282](), [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:1-43]()

## Performance Characteristics

### Thread Pool Sizing

The system uses half the available processors (`Environment.ProcessorCount / 2`) to balance:

- **Parallelism**: Enough threads to keep cores busy
- **Memory**: Each worker holds a builder context (can be large with dataflow state)
- **Contention**: More threads mean more scheduler contention

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:39]()

### Load Balancing

Load balancing is implicit through the command stream:

1. Scheduler posts builders to the stream
2. First available worker dequeues and processes
3. Worker reports result and becomes available again

This work-stealing approach ensures even distribution without explicit load tracking.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:65-73](), [src/MiddleEnd/ControlFlowAnalysis/TaskWorkerCommandStream.fs]() (referenced)

### Termination Detection

The scheduler tracks the `workingSet` (functions currently building) and checks termination conditions:

```mermaid
graph TD
    Check["terminateIfAllDone()"]
    WSEmpty{workingSet.Count = 0?}
    
    Check --> WSEmpty
    
    WSEmpty -->|No| Continue["Continue processing"]
    WSEmpty -->|Yes| GetStatus["builders.GetTerminationStatus()"]
    
    GetStatus --> Status{Status?}
    
    Status -->|AllDone| FindPost["FindCandidatesForPostProcessing"]
    Status -->|ForceTerminated| Restart["Restart force-finished builders"]
    Status -->|YetDone| CheckCycles["checkAndResolveCyclicDependencies()"]
    
    FindPost --> PostCand{Has<br/>Candidates?}
    PostCand -->|Yes| Schedule["Schedule post-processing"]
    PostCand -->|No| Terminate["terminateWorkers()"]
    
    CheckCycles --> Continue
    Restart --> Continue
    Schedule --> Continue
```

The system only terminates when:
1. No functions are actively building (`workingSet` is empty)
2. All builders are in a final state (`Finished` or `Invalid`)
3. No post-processing candidates exist

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:218-240]()

---

