<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · extra page Builder System · fetched 2026-11-16 -->

# Builder System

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

The Builder System is responsible for constructing Control Flow Graphs (CFGs) for individual functions within a binary. Each function has its own builder instance that manages the incremental discovery and construction of basic blocks, edges, and inter-function dependencies. This page documents the builder interface, implementations, state management, and lifecycle.

For information about how builders are scheduled and coordinated across multiple threads, see [Task Management Architecture](#4.1.1). For details on the specific strategies used to build CFGs, see [CFG Recovery Strategies](#4.1.3). For inter-function dependency tracking, see [Inter-Function Dependencies](#4.1.4).

## Overview

The Builder System provides a state-machine-based architecture where each function is assigned a builder instance (`ICFGBuildable`) that progresses through well-defined states. Builders come in two flavors: `InternalFnCFGBuilder` for functions defined in the binary, and `ExternalFnCFGBuilder` for external library functions. All builders are managed by a `CFGBuilderTable` which maintains ordering and handles creation/retrieval.

```mermaid
graph TB
    subgraph "Builder Interface"
        ICFGBuildable["ICFGBuildable&lt;'FnCtx, 'GlCtx&gt;<br/>interface"]
    end
    
    subgraph "Builder Implementations"
        InternalFnCFGBuilder["InternalFnCFGBuilder<br/>Internal function builder"]
        ExternalFnCFGBuilder["ExternalFnCFGBuilder<br/>External function builder"]
    end
    
    subgraph "Builder Management"
        CFGBuilderTable["CFGBuilderTable<br/>SortedList of builders"]
        CFGBuildingContext["CFGBuildingContext<br/>Per-function state"]
    end
    
    subgraph "State Management"
        CFGBuilderState["CFGBuilderState<br/>Initialized | InProgress |<br/>Stopped | Verifying |<br/>Finished | ForceFinished |<br/>Invalid"]
        DelayedBuilderRequest["DelayedBuilderRequest<br/>NotifyCalleeSuccess |<br/>Rollback | NotifyCalleeChange |<br/>ResetBuilder"]
    end
    
    subgraph "External Systems"
        TaskScheduler["TaskScheduler<br/>Coordinates builder execution"]
        ICFGBuildingStrategy["ICFGBuildingStrategy<br/>Defines build actions"]
    end
    
    ICFGBuildable --> InternalFnCFGBuilder
    ICFGBuildable --> ExternalFnCFGBuilder
    
    CFGBuilderTable --> ICFGBuildable
    InternalFnCFGBuilder --> CFGBuildingContext
    InternalFnCFGBuilder --> CFGBuilderState
    InternalFnCFGBuilder --> DelayedBuilderRequest
    
    TaskScheduler --> CFGBuilderTable
    TaskScheduler --> DelayedBuilderRequest
    InternalFnCFGBuilder --> ICFGBuildingStrategy
```

**Diagram: Builder System Architecture**

Sources: [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:30-104](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:38-209](), [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs:33-105](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:33-140]()

## Builder Interface: ICFGBuildable

The `ICFGBuildable` interface defines the contract for all function builders. It extends `ILinkage` and provides methods for state transitions, CFG construction, and context access.

| Member | Type | Purpose |
|--------|------|---------|
| `BuilderState` | `CFGBuilderState` | Current state in the builder state machine |
| `EntryPoint` | `Addr` | Function entry address |
| `NextFunctionAddress` | `Addr option` | Address of the next function in memory |
| `Context` | `CFGBuildingContext` | Building context with all function state |
| `DelayedBuilderRequests` | `Queue<DelayedBuilderRequest>` | Pending async updates |
| `HasJumpTable` | `bool` | Whether function contains jump tables |
| `IsExternal` | `bool` | Whether function is external/library |

**Table: Key ICFGBuildable Properties**

### State Transition Methods

The builder state machine is controlled by these methods:

- **`Authorize()`**: Transition from `Initialized` to `InProgress`. Called by `TaskScheduler` when assigning work to a worker thread.
- **`Stop()`**: Transition from `InProgress` to `Stopped`. Called when builder is waiting for dependencies.
- **`StartVerifying()`**: Transition from `InProgress` to `Verifying`. Called when action queue is empty and verification begins.
- **`Finalize()`**: Transition from `Verifying` to `Finished`. Called when verification completes successfully.
- **`ForceFinish()`**: Transition to `ForceFinished`. Called when cyclic dependencies are resolved by under-approximating the function as non-returning.
- **`ReInitialize()`**: Transition from `Finished`/`ForceFinished` to `Initialized`. Used in post-processing phase.
- **`Invalidate()`**: Transition to `Invalid`. Called when a fatal error occurs during building.

Sources: [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:58-90]()

### Core Building Methods

- **`Build(strategy)`**: Main building method that processes the action queue using the provided `ICFGBuildingStrategy`. Returns a `CFGResult` indicating success, wait, or failure.
- **`Reset()`**: Clear all state and prepare for rebuild. Called before restarting a builder.
- **`MakeNew(manager)`**: Create a copy of the builder with a new manager agent. Used when reloading builders.
- **`ToFunction()`**: Convert the builder to a `Function` object after successful completion.

Sources: [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:92-104]()

## Builder State Machine

Builders transition through a well-defined set of states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Initialized
    
    Initialized --> InProgress: Authorize()
    
    InProgress --> Stopped: Stop()<br/>(waiting for dependencies)
    InProgress --> Verifying: StartVerifying()<br/>(action queue empty)
    InProgress --> Invalid: Invalidate()<br/>(fatal error)
    InProgress --> ForceFinished: ForceFinish()<br/>(cyclic dependency)
    
    Stopped --> InProgress: Authorize()<br/>(dependencies resolved)
    
    Verifying --> Finished: Finalize()<br/>(verification success)
    
    Finished --> Initialized: ReInitialize()<br/>(post-processing)
    ForceFinished --> Initialized: ReInitialize()<br/>(post-processing)
    
    Invalid --> Initialized: Reset() + schedule
    
    Finished --> [*]
    Invalid --> [*]
```

**Diagram: Builder State Transitions**

| State | Description | Can Transition To |
|-------|-------------|-------------------|
| `Initialized` | Builder created but not started | `InProgress` |
| `InProgress` | Worker thread actively building CFG | `Stopped`, `Verifying`, `Invalid`, `ForceFinished` |
| `Stopped` | Temporarily paused, waiting for dependencies | `InProgress` |
| `Verifying` | Action queue empty, performing verification | `Finished` |
| `Finished` | Successfully completed with valid CFG | `Initialized` (post-processing) |
| `ForceFinished` | Under-approximated due to cyclic dependency | `Initialized` (post-processing) |
| `Invalid` | Fatal error occurred, needs rebuild | `Initialized` (after reset) |

**Table: Builder States**

Sources: [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:106-124](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:161-194]()

## Internal Function Builder

`InternalFnCFGBuilder` is the primary builder implementation for functions defined within the binary. It maintains extensive state in a `CFGBuildingContext` and coordinates with the `TaskScheduler` through an `IManagerAccessible` channel.

### Manager Channel

The builder creates an `IManagerAccessible` channel to communicate with the `TaskScheduler`:

```mermaid
graph LR
    InternalFnCFGBuilder["InternalFnCFGBuilder"]
    IManagerAccessible["IManagerAccessible<br/>channel"]
    TaskScheduler["TaskScheduler<br/>Agent mailbox"]
    
    InternalFnCFGBuilder -->|"creates"| IManagerAccessible
    IManagerAccessible -->|"Post / PostAndReply"| TaskScheduler
    TaskScheduler -->|"replies"| IManagerAccessible
    
    subgraph "Channel Operations"
        StartBuilding["StartBuilding(addr)"]
        AddDependency["AddDependency(caller, callee)"]
        GetBuildingContext["GetBuildingContext(addr)"]
        NotifyJumpTable["NotifyJumpTableRecovery(...)"]
        GetGlobalContext["GetGlobalContext(accessor)"]
    end
    
    IManagerAccessible --> StartBuilding
    IManagerAccessible --> AddDependency
    IManagerAccessible --> GetBuildingContext
    IManagerAccessible --> NotifyJumpTable
    IManagerAccessible --> GetGlobalContext
```

**Diagram: Manager Channel Communication**

The channel provides these operations:
- **`StartBuilding(addr)`**: Request building of another function
- **`AddDependency(caller, callee)`**: Register dependency and get callee context
- **`GetNonReturningStatus(addr)`**: Query if function returns
- **`GetBuildingContext(addr)`**: Get current context of another builder
- **`GetNextFunctionAddress(addr)`**: Get boundary of function in memory
- **`NotifyJumpTableRecovery(...)`**: Coordinate jump table analysis
- **`NotifyBogusJumpTableEntry(...)`**: Report jump table errors
- **`CancelJumpTableRecovery(...)`**: Cancel jump table analysis
- **`ReportJumpTableSuccess(...)`**: Report successful jump table entry
- **`GetGlobalContext(accessor)`**: Access global analysis state
- **`UpdateGlobalContext(updater)`**: Modify global analysis state

Sources: [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:53-95](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:236-302]()

### Build Loop

The main build loop processes actions from the `CFGActionQueue`:

```mermaid
flowchart TD
    Start["Build(strategy)"] --> CheckQueue{"ActionQueue<br/>empty?"}
    
    CheckQueue -->|"Yes"| OnFinish["strategy.OnFinish(ctx)"]
    CheckQueue -->|"No"| CheckState{"State<br/>Invalid?"}
    
    CheckState -->|"Yes"| FailStop["Return FailStop"]
    CheckState -->|"No"| PopAction["action = queue.Pop()"]
    
    PopAction --> OnAction["result = strategy.OnAction(ctx, queue, action)"]
    
    OnAction --> CheckResult{"Check<br/>result"}
    
    CheckResult -->|"MoveOn"| CheckQueue
    CheckResult -->|"Wait"| PushBack["queue.Push(action)"]
    CheckResult -->|"StopAndReload"| ReturnStop["Return StopAndReload"]
    CheckResult -->|"FailStop"| ReturnFail["Return FailStop"]
    
    PushBack --> ReturnWait["Return Wait"]
    
    OnFinish --> End["Return result"]
    FailStop --> End
    ReturnStop --> End
    ReturnFail --> End
    ReturnWait --> End
```

**Diagram: Builder Build Loop**

Sources: [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-107]()

### Construction and Initialization

The constructor creates all necessary components:

| Component | Type | Purpose |
|-----------|------|---------|
| `cfg` | `LowUIRCFG` | Control flow graph being built |
| `bblFactory` | `BBLFactory` | Creates and manages basic blocks |
| `CP` | `ConstantPropagation` | Dataflow analysis for constant values |
| `fnCtx` | `'FnCtx` | User-defined per-function context |
| `Vertices` | `Dictionary<ProgramPoint, IVertex>` | Maps program points to CFG vertices |
| `ActionQueue` | `CFGActionQueue` | Prioritized queue of actions to process |
| `PendingCallActions` | `Dictionary<Addr, List<CFGAction>>` | Actions waiting on callee resolution |

**Table: Internal Builder Components**

Sources: [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:111-142]()

## External Function Builder

`ExternalFnCFGBuilder` handles external library functions (e.g., from PLT/GOT in ELF binaries). These builders are much simpler because external functions don't have CFGs to build.

### Differences from Internal Builder

| Aspect | InternalFnCFGBuilder | ExternalFnCFGBuilder |
|--------|---------------------|---------------------|
| CFG Construction | Full CFG with basic blocks and edges | No CFG (null) |
| State Machine | Full state transitions | Always `Finished` |
| Build Method | Processes action queue | Not callable |
| Context | Full `CFGBuildingContext` | Minimal context (most fields null) |
| Manager Channel | Full `IManagerAccessible` | Not applicable |
| Callers Tracking | Tracks callers via context | Tracks callers via context |

**Table: Internal vs External Builders**

The external builder maintains only:
- Function address (`entryPoint`)
- Function name (`name`)
- Non-returning status (`noretStatus`)
- Caller set (`Callers`)
- User context (`UserContext`)

When converted to a `Function`, it sets the `IsExternal` flag to `true`.

Sources: [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs:37-105]()

## Building Context: CFGBuildingContext

The `CFGBuildingContext` contains all state needed to build a function's CFG. It is created per-function and accessed only by a single worker thread.

```mermaid
graph TB
    subgraph "CFGBuildingContext Structure"
        BasicInfo["Basic Information<br/>FunctionAddress: Addr<br/>FunctionName: string<br/>BinHandle: BinHandle<br/>ExnInfo: ExceptionInfo<br/>ThreadID: int"]
        
        CFGState["CFG State<br/>Vertices: Dictionary<br/>CFG: LowUIRCFG<br/>BBLFactory: BBLFactory<br/>VisitedPPoints: HashSet"]
        
        Analysis["Analysis State<br/>CP: ConstantPropagation<br/>NonReturningStatus<br/>UnwindingBytes: int"]
        
        JumpTables["Jump Table State<br/>JumpTableRecoveryStatus: Stack<br/>JumpTables: List"]
        
        CallInfo["Call Information<br/>IntraCallTable<br/>Callers: HashSet<br/>CallerVertices: Dictionary<br/>PendingCallActions: Dictionary"]
        
        ActionMgmt["Action Management<br/>ActionQueue: CFGActionQueue<br/>ManagerChannel"]
        
        UserCtx["User Context<br/>UserContext: 'FnCtx<br/>IsExternal: bool"]
    end
    
    CFGBuildingContext --> BasicInfo
    CFGBuildingContext --> CFGState
    CFGBuildingContext --> Analysis
    CFGBuildingContext --> JumpTables
    CFGBuildingContext --> CallInfo
    CFGBuildingContext --> ActionMgmt
    CFGBuildingContext --> UserCtx
```

**Diagram: CFGBuildingContext Components**

### Key Context Fields

| Field | Type | Purpose |
|-------|------|---------|
| `FunctionAddress` | `Addr` | Entry point of the function being built |
| `Vertices` | `Dictionary<ProgramPoint, IVertex>` | Maps program points to CFG vertices |
| `CFG` | `LowUIRCFG` | The control flow graph being constructed |
| `CP` | `ConstantPropagation` | Dataflow analysis updated incrementally |
| `BBLFactory` | `BBLFactory` | Factory for creating basic blocks |
| `NonReturningStatus` | `NonReturningStatus` | Whether function returns (UnknownNoRet, NoRet, Returning, CondNoRet) |
| `JumpTableRecoveryStatus` | `Stack<Addr * int>` | Stack of (table addr, index) for nested jump table recovery |
| `JumpTables` | `List<JmpTableInfo>` | Jump tables found in this function |
| `IntraCallTable` | `IntraCallTable` | Tracks intra-function calls |
| `Callers` | `HashSet<Addr>` | Set of caller function addresses |
| `VisitedPPoints` | `HashSet<ProgramPoint>` | Prevents revisiting same basic blocks |
| `ActionQueue` | `CFGActionQueue` | Prioritized queue of CFGActions |
| `PendingCallActions` | `Dictionary<Addr, List<CFGAction>>` | Actions waiting for callee to be built |
| `CallerVertices` | `Dictionary<CallSite, IVertex>` | Maps call sites to caller vertices |
| `ManagerChannel` | `IManagerAccessible` | Channel to communicate with TaskScheduler |
| `UserContext` | `'FnCtx` | User-defined per-function context |

**Table: CFGBuildingContext Fields**

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-88]()

### Context Operations

The context provides these key operations:

- **`Reset()`**: Clear all mutable state for rebuild. Preserves `NonReturningStatus` for comparison before/after rebuild.
- **`ScanBBLs(entryPoints)`**: Delegate to `BBLFactory.ScanBBLs` to discover new basic blocks.
- **`FindOverlap(nextFnAddrOpt)`**: Detect overlapping vertices, either within the same function or beyond function boundary.
- **`AnalyzeGap(nextFnAddrOpt)`**: Find gaps in coverage between current and next function.

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:90-228]()

## Builder Table: CFGBuilderTable

`CFGBuilderTable` manages all function builders in a sorted collection by address. It handles creation, retrieval, and lifecycle management.

### Structure

```mermaid
graph TB
    CFGBuilderTable["CFGBuilderTable<br/>SortedList&lt;Addr, ICFGBuildable&gt;"]
    
    subgraph "Builder Creation"
        GetOrCreate["GetOrCreateBuilder(msgbox, addr)"]
        LoadPLT["loadFromPLT(elf)"]
    end
    
    subgraph "Builder Access"
        Item["Item[addr]<br/>Direct access"]
        TryGet["TryGetBuilder(addr)<br/>Safe access"]
        Values["Values<br/>All builders"]
    end
    
    subgraph "State Management"
        Reload["Reload(builder, msgbox)<br/>Update manager"]
        GetTermStatus["GetTerminationStatus()<br/>AllDone | ForceTerminated | YetDone"]
    end
    
    CFGBuilderTable --> GetOrCreate
    CFGBuilderTable --> LoadPLT
    CFGBuilderTable --> Item
    CFGBuilderTable --> TryGet
    CFGBuilderTable --> Values
    CFGBuilderTable --> Reload
    CFGBuilderTable --> GetTermStatus
    
    GetOrCreate -->|"creates"| InternalBuilder["InternalFnCFGBuilder"]
    LoadPLT -->|"creates"| ExternalBuilder["ExternalFnCFGBuilder"]
```

**Diagram: CFGBuilderTable Operations**

### Builder Creation and Ordering

When a builder is added to the table:

1. **Insert into sorted list** by address
2. **Update `NextFunctionAddress`** of previous builder to point to this address
3. **Set `NextFunctionAddress`** of new builder to next function (or `None` if last)

This maintains an ordered chain of functions in memory, enabling:
- Detection of function overlaps
- Analysis of gaps between functions
- Memory boundary checking during CFG expansion

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:42-69]()

### External Function Loading

For ELF binaries, the table pre-populates external function builders from the PLT (Procedure Linkage Table):

1. Iterate over `elf.PLT` entries
2. For each entry, check if it's an internal function (static binary PLT entries)
   - If internal: create `InternalFnCFGBuilder` and map PLT address to it
   - If external: create `ExternalFnCFGBuilder` with name and NoRet status from known functions
3. Add to builder table

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:72-87]()

### Termination Status

The table tracks overall termination status:

- **`AllDone`**: All builders are `Finished` or `Invalid`
- **`ForceTerminated`**: All builders finished, but some are `ForceFinished` (need reanalysis)
- **`YetDone`**: Some builders still in progress

This enables the scheduler to determine when CFG recovery is complete or when post-processing is needed.

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:89-113]()

## Delayed Builder Requests

`DelayedBuilderRequest` provides a mechanism for asynchronous updates to builders that are currently running. When a builder is in `InProgress` state and another component needs to update it, the update is queued in `DelayedBuilderRequests` and processed after the current build completes.

### Request Types

```mermaid
graph TB
    DelayedBuilderRequest["DelayedBuilderRequest"]
    
    NotifySuccess["NotifyCalleeSuccess<br/>callee: Addr<br/>calleeInfo: CalleeInfo"]
    Rollback["Rollback<br/>Undo current work"]
    NotifyChange["NotifyCalleeChange<br/>callee: Addr<br/>calleeInfo: CalleeInfo"]
    ResetBuilder["ResetBuilder<br/>Full reset"]
    
    DelayedBuilderRequest --> NotifySuccess
    DelayedBuilderRequest --> Rollback
    DelayedBuilderRequest --> NotifyChange
    DelayedBuilderRequest --> ResetBuilder
    
    NotifySuccess -->|"recharges"| ActionQueue["ActionQueue<br/>Resume waiting actions"]
    Rollback -->|"triggers"| RestartBuilder["Restart builder<br/>from beginning"]
    NotifyChange -->|"pushes"| UpdateAction["UpdateCallEdges action"]
    ResetBuilder -->|"triggers"| RestartBuilder
```

**Diagram: Delayed Request Types and Effects**

| Request | When Used | Effect |
|---------|-----------|--------|
| `NotifyCalleeSuccess` | Callee finished building | Recharge pending call actions in ActionQueue |
| `Rollback` | Callee failed or needs rebuild | Restart builder from scratch |
| `NotifyCalleeChange` | Callee's NoRet status changed | Push `UpdateCallEdges` action to queue |
| `ResetBuilder` | Another builder needs this one reset | Full reset and reschedule |

**Table: Delayed Request Types**

Sources: [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:29-42]()

### Request Processing

The `TaskScheduler` processes delayed requests through `consumeUntilPendingReset`:

1. **Dequeue request** from `DelayedBuilderRequests`
2. **Handle request** based on type:
   - `NotifyCalleeSuccess`: Call `rechargeActionQueue` to move pending actions to main queue
   - `Rollback`: Call `rollback` to restart builder (clears remaining requests)
   - `NotifyCalleeChange`: Push `UpdateCallEdges` action
   - `ResetBuilder`: Restart builder
3. **Continue processing** until queue empty or `Rollback`/`ResetBuilder` encountered

If builder has jump tables, it always restarts fully instead of incrementally updating, to avoid bogus edges from under-approximated CFGs.

Sources: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-277]()

## Builder Lifecycle

The following diagram illustrates the complete lifecycle of a builder from creation to completion:

```mermaid
sequenceDiagram
    participant TM as TaskManager
    participant TS as TaskScheduler
    participant TBL as CFGBuilderTable
    participant BLD as InternalFnCFGBuilder
    participant WKR as TaskWorker
    participant STR as ICFGBuildingStrategy
    
    TM->>TS: FindCandidates()
    TS->>TBL: GetOrCreateBuilder(addr)
    TBL->>BLD: new InternalFnCFGBuilder()
    BLD->>BLD: Create CFGBuildingContext
    BLD->>BLD: Create IManagerAccessible channel
    TBL-->>TS: Return builder
    
    TS->>BLD: Authorize()
    BLD->>BLD: State = InProgress
    TS->>WKR: BuildCFG(builder)
    
    WKR->>BLD: Build(strategy)
    BLD->>BLD: Push InitiateCFG to ActionQueue
    
    loop While ActionQueue not empty
        BLD->>BLD: Pop action
        BLD->>STR: OnAction(ctx, queue, action)
        STR->>STR: Process action<br/>(scan BBLs, add edges, etc)
        STR-->>BLD: Return CFGResult
        
        alt Result is MoveOn
            BLD->>BLD: Continue loop
        else Result is Wait
            BLD->>BLD: Push action back
            BLD-->>WKR: Return Wait
            WKR->>TS: ReportCFGResult(addr, Wait)
            TS->>BLD: Stop()
            BLD->>BLD: State = Stopped
        else Result is FailStop
            BLD-->>WKR: Return FailStop
            WKR->>TS: ReportCFGResult(addr, FailStop)
            TS->>BLD: Invalidate() or rollback()
        end
    end
    
    BLD->>STR: OnFinish(ctx)
    STR-->>BLD: Return MoveOn
    BLD-->>WKR: Return MoveOn
    
    WKR->>TS: ReportCFGResult(addr, MoveOn)
    TS->>BLD: StartVerifying()
    BLD->>BLD: State = Verifying
    
    alt Has DelayedRequests
        TS->>TS: consumeDelayedRequests()
        TS->>BLD: Schedule again
    else No DelayedRequests
        TS->>BLD: Finalize()
        BLD->>BLD: State = Finished
        TS->>TS: Notify callers
    end
    
    TS->>BLD: ToFunction()
    BLD-->>TS: Return Function object
```

**Diagram: Builder Lifecycle Sequence**

### Key Lifecycle Stages

1. **Creation**: `CFGBuilderTable.GetOrCreateBuilder` creates builder with context and manager channel
2. **Authorization**: `Authorize()` marks builder as `InProgress` and assigns to worker
3. **Building**: Worker calls `Build(strategy)` which processes action queue
4. **Action Processing**: Strategy generates actions (InitiateCFG, ExpandCFG, MakeCall, etc.) until queue empty or Wait/Fail
5. **Waiting**: If dependencies unresolved, builder enters `Stopped` state
6. **Verification**: When queue empty, `StartVerifying()` begins verification phase
7. **Delayed Request Processing**: Process any pending async updates
8. **Finalization**: `Finalize()` marks builder as `Finished`
9. **Conversion**: `ToFunction()` creates final `Function` object

Sources: [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:74-91](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-107](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:345-384]()

### Restart and Rollback

Builders can be restarted in several scenarios:

- **`StopAndReload` result**: Strategy requests reload (e.g., function overlap detected)
- **Rollback during jump table recovery**: Invalid jump table entry causes rollback
- **Callee change propagation**: When callee's NoRet status changes, callers with jump tables restart
- **Post-processing**: `ForceFinished` builders reanalyzed after cyclic dependencies resolved

The restart process:
1. Call `Reset()` on context (clears vertices, CFG, action queue, etc.)
2. Call `RemoveCallEdgesFrom()` on dependence map
3. Mark builder as `Initialized`
4. Post `StartBuilding` message to scheduler

Sources: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:77-95](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:191-194]()

## Integration with Task Management

The Builder System integrates tightly with the Task Management Architecture:

```mermaid
graph TB
    subgraph "Task Management Layer"
        RecoveryMission["RecoveryMission<br/>Entry point"]
        TaskManager["TaskManager<br/>Coordinator"]
        TaskScheduler["TaskScheduler<br/>Agent mailbox"]
        TaskWorker["TaskWorker<br/>Thread pool"]
    end
    
    subgraph "Builder Layer"
        CFGBuilderTable["CFGBuilderTable<br/>Builder registry"]
        ICFGBuildable["ICFGBuildable<br/>Builder interface"]
        IManagerAccessible["IManagerAccessible<br/>Communication channel"]
    end
    
    subgraph "Strategy Layer"
        ICFGBuildingStrategy["ICFGBuildingStrategy<br/>Build logic"]
        CFGAction["CFGAction<br/>Action types"]
    end
    
    RecoveryMission --> TaskManager
    TaskManager --> TaskScheduler
    TaskManager --> CFGBuilderTable
    
    TaskScheduler -->|"assigns work"| TaskWorker
    TaskScheduler -->|"manages"| CFGBuilderTable
    
    CFGBuilderTable --> ICFGBuildable
    ICFGBuildable --> IManagerAccessible
    IManagerAccessible -->|"posts messages"| TaskScheduler
    
    TaskWorker -->|"calls Build()"| ICFGBuildable
    ICFGBuildable -->|"uses"| ICFGBuildingStrategy
    ICFGBuildingStrategy -->|"generates"| CFGAction
```

**Diagram: Builder Integration with Task Management**

The builder system serves as the state-holding component between the task management layer (scheduling, coordination) and the strategy layer (CFG construction logic). Each builder maintains its own context and communicates with the scheduler through the manager channel, enabling decentralized decision-making while maintaining global coordination.

Sources: [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:38-44](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-39](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:53-95]()

---

