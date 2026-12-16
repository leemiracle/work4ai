<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · extra page Inter-Function Dependencies · fetched 2026-11-16 -->

# Inter-Function Dependencies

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



## Overview

This document describes the inter-function dependency management system in B2R2's CFG recovery engine. The system tracks call relationships between functions, detects cyclic dependencies, and coordinates the parallel building of interdependent functions to ensure correct analysis results.

For information about the overall CFG recovery architecture, see [CFG Recovery System](#4.1). For details on how individual functions are built, see [Builder System](#4.1.2) and [CFG Recovery Strategies](#4.1.3).

## Purpose and Key Challenges

During CFG recovery, functions often call other functions that have not yet been analyzed. The dependency management system addresses three critical challenges:

1. **Ordering Constraint**: A caller function needs information about its callee (e.g., whether it returns) to build accurate control flow
2. **Cyclic Dependencies**: Mutually recursive functions create cycles that must be detected and resolved
3. **Parallel Coordination**: Multiple threads building different functions must coordinate when dependencies are discovered

The `FunctionDependenceMap` class [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:33]() is the central component managing these relationships.

## Two-Graph Architecture

The dependency system maintains two separate directed graphs to track function call relationships at different confidence levels:

```mermaid
graph TB
    subgraph "Temporary Graph (tg)"
        TG["ImperativeDiGraph&lt;Addr, unit&gt;"]
        TGVertices["Dictionary&lt;Addr, IVertex&lt;Addr&gt;&gt;<br/>tgVertices"]
        TG --> TGVertices
    end
    
    subgraph "Confirmed Call Graph (cg)"
        CG["ImperativeDiGraph&lt;Addr, uint&gt;"]
        CGVertices["Dictionary&lt;Addr, IVertex&lt;Addr&gt;&gt;<br/>cgVertices"]
        CG --> CGVertices
    end
    
    subgraph "Operations"
        AddDep["AddDependency(caller, callee, isTemp)"]
        Confirm["Confirm(callee)"]
        Remove["RemoveTemporary(callee)<br/>RemoveConfirmed(callee)"]
    end
    
    AddDep -->|"isTemp=true"| TG
    AddDep -->|"isTemp=false"| CG
    Confirm -->|"shift edges"| CG
    Remove --> TG
    Remove --> CG
    
    TG -.->|"Tarjan's SCC"| CycleDet["GetCyclicDependencies()"]
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:33-60]()

### Temporary Graph (tg)

Tracks **unconfirmed** call edges discovered during initial CFG building:
- Created when a caller discovers a call to an unfinished callee [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:513-516]()
- Edges represent "Function A calls Function B, but B is not fully analyzed yet"
- Used for cyclic dependency detection via Tarjan's strongly connected components algorithm [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:142-150]()
- Edges are removed when shifted to confirmed graph or when builders fail

### Confirmed Call Graph (cg)

Tracks **confirmed** call edges after callee analysis completes:
- Edges shifted from temporary graph when callee building succeeds [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:124-131]()
- Represents reliable inter-procedural call relationships
- Used to propagate analysis updates (e.g., non-returning status changes) to callers [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:337-338]()
- Persistent throughout the recovery process

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:33-60]()

## Dependency State Machine

Function dependencies transition through distinct states as CFG building progresses:

```mermaid
stateDiagram-v2
    [*] --> Discovered: "Caller finds call to<br/>unanalyzed function"
    
    Discovered --> TemporaryEdge: "AddDependency(caller, callee, isTemp=true)"
    
    TemporaryEdge --> WaitingForCallee: "Builder encounters<br/>WaitForCallee action"
    
    WaitingForCallee --> PendingActions: "Store MakeCall/MakeTlCall<br/>in PendingCallActions"
    
    PendingActions --> Confirmed: "Callee finishes:<br/>Confirm(callee)"
    
    PendingActions --> Rollback: "Callee fails:<br/>InvalidateBuilder"
    
    Confirmed --> [*]: "Call edge established<br/>in CFG"
    
    Rollback --> [*]: "Retry from scratch"
    
    TemporaryEdge --> CycleDetected: "Tarjan's SCC finds<br/>mutual recursion"
    
    CycleDetected --> ForceFinished: "OnCyclicDependency<br/>picks victim"
    
    ForceFinished --> Confirmed: "Under-approximate<br/>as NoRet"
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:99-161](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:345-384]()

### Key State Transitions

| Transition | Trigger | Action | File Reference |
|------------|---------|--------|----------------|
| **Discovered → TemporaryEdge** | Caller identifies call to `callee` | `depMap.AddDependency(caller, callee, isTemp=true)` | [TaskScheduler.fs:513-516]() |
| **TemporaryEdge → WaitingForCallee** | `WaitForCallee` action processed | Builder state changes to `Stopped` | [CFGRecovery.fs:85-104]() |
| **WaitingForCallee → PendingActions** | Action requires callee info | Store in `ctx.PendingCallActions[callee]` | [TaskScheduler.fs:97-111]() |
| **PendingActions → Confirmed** | Callee building succeeds | `depMap.Confirm(callee)` shifts edges | [TaskScheduler.fs:124-127](), [FunctionDependenceMap.fs:124-131]() |
| **PendingActions → Rollback** | Callee building fails | `rollback()` invalidates caller | [TaskScheduler.fs:132-157]() |
| **TemporaryEdge → CycleDetected** | Tarjan's SCC detects cycle | `depMap.GetCyclicDependencies()` | [FunctionDependenceMap.fs:142-150](), [TaskScheduler.fs:191-216]() |

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:191-384](), [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:99-161]()

## Cyclic Dependency Detection and Resolution

The system detects mutual recursion using **Tarjan's strongly connected components (SCC) algorithm** and resolves cycles by under-approximating one function as non-returning.

### Detection Algorithm

```mermaid
graph LR
    subgraph "Detection Phase"
        TempGraph["Temporary Graph<br/>(tg)"]
        Tarjan["SCC.Tarjan.compute(tg)"]
        SCCs["Strongly Connected<br/>Components"]
        
        TempGraph --> Tarjan
        Tarjan --> SCCs
    end
    
    subgraph "Resolution Phase"
        Filter["Filter SCCs with<br/>size > 1"]
        Check["getAllStoppedCycle:<br/>All builders in Stopped state?"]
        OnCyclic["strategy.OnCyclicDependency:<br/>Pick victim builder"]
        ForceFinish["forceFinish(victim):<br/>Set NoRet, reset builder"]
        Notify["notifySuccessToCaller:<br/>Propagate to callers"]
        
        SCCs --> Filter
        Filter -->|"Multiple nodes"| Check
        Check -->|"All stopped"| OnCyclic
        OnCyclic --> ForceFinish
        ForceFinish --> Notify
        Check -->|"Not all stopped"| Wait["Wait for more<br/>builders to stop"]
    end
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:142-150](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:159-216]()

### Resolution Strategy

When a cycle is detected:

1. **Wait for Stopped State**: All builders in the cycle must reach `Stopped` state [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:159-169]()
2. **Select Victim**: The strategy's `OnCyclicDependency` callback chooses which function to under-approximate [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:177-178]()
3. **Force Finish**: The victim builder is forcefully completed by treating all unknown callees as non-returning [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:173-189]()
4. **Confirm Dependencies**: Shift victim's temporary edges to confirmed graph [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:187]()
5. **Notify Callers**: Alert all callers of the victim that it's now available with `NoRet` status [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:188-189]()

```fsharp
// Example cycle: A calls B, B calls C, C calls A
// Cycle detected: [A, B, C]
// Strategy picks A as victim
// A is force-finished with NoRet status
// B and C can now complete, treating their calls to A as non-returning
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:191-216](), [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:172-174]()

## Inter-Function Call Actions

The CFG recovery system handles inter-function calls through specialized `CFGAction` types that coordinate between dependent builders.

### Call Action Types

```mermaid
graph TB
    subgraph "Direct Call Actions"
        MakeCall["MakeCall(callSite, calleeAddr, calleeInfo)"]
        MakeTlCall["MakeTlCall(callSite, calleeAddr, calleeInfo)"]
        MakeIndCall["MakeIndCall(callsiteAddr)"]
    end
    
    subgraph "Coordination Actions"
        WaitForCallee["WaitForCallee(calleeAddr)"]
        UpdateCallEdges["UpdateCallEdges(calleeAddr, calleeInfo)"]
    end
    
    subgraph "Dependency Operations"
        AddDep["AddDependency(caller, callee)"]
        GetBuildingCtx["GetBuildingContext(calleeAddr)"]
        PendingStore["Store in PendingCallActions"]
    end
    
    MakeCall -->|"Callee not ready"| WaitForCallee
    MakeTlCall -->|"Callee not ready"| WaitForCallee
    WaitForCallee --> AddDep
    AddDep --> GetBuildingCtx
    GetBuildingCtx -->|"StillBuilding"| PendingStore
    GetBuildingCtx -->|"FinalCtx"| MakeCall
    UpdateCallEdges -->|"Callee changed"| UpdateEdges["Update all call edges<br/>to callee in CFG"]
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/CFGAction.fs:30-50](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:56-129]()

### MakeCall and MakeTlCall Processing

When a function discovers a call instruction:

1. **Initiate Callee Building**: Request callee builder from `ManagerChannel` [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:54-60]()
2. **Add Dependency**: `AddDependency(caller, callee)` returns `BuildingCtxMsg` [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:513-517]()
3. **Check Callee Status** [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:315-325]():
   - `FinalCtx`: Callee finished, connect edge immediately
   - `StillBuilding`: Callee in progress, store action in `PendingCallActions`
   - `FailedBuilding`: Callee failed, initiate rollback

4. **Connect Edge**: If callee available, call `connectCallEdge` [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs:250-280]()

**Tail Call Handling**: `MakeTlCall` differs from `MakeCall` by treating the call as a control flow transfer without return, similar to a jump [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:62-67]()

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:56-67](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs:250-320]()

### WaitForCallee Action

The `WaitForCallee` action implements the waiting mechanism:

```fsharp
// From CFGRecovery.fs:85-104
| WaitForCallee calleeAddr ->
  if not (ctx.PendingCallActions.ContainsKey calleeAddr) then
    MoveOn  // No pending actions, callee already processed
  elif isFailedBuilding ctx calleeAddr then
    FailStop ErrorCase.FailedToRecoverCFG  // Callee failed
  else
    Wait  // Callee still building, defer this action
```

The action returns:
- `MoveOn`: No actions pending for this callee (already consumed)
- `FailStop`: Callee building failed, cannot proceed
- `Wait`: Callee still building, requeue this action

When `Wait` is returned, the builder's state changes to `Stopped` [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:366-371]() and the action is preserved for future processing.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:85-104](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:366-371]()

### UpdateCallEdges Action

When a callee's analysis completes and its non-returning status or unwinding bytes change, callers must update their CFGs:

```mermaid
sequenceDiagram
    participant Callee as "Callee Builder"
    participant Manager as "TaskScheduler"
    participant FuncDepMap as "FunctionDependenceMap"
    participant Caller as "Caller Builder"
    
    Callee->>Manager: "Building finished"
    Manager->>FuncDepMap: "Confirm(calleeAddr)"
    FuncDepMap->>Manager: "Return confirmed callers[]"
    
    loop For each confirmed caller
        Manager->>Caller: "Check BuilderState"
        alt Caller InProgress
            Manager->>Caller: "Enqueue NotifyCalleeChange<br/>in DelayedBuilderRequests"
        else Caller Finished/Stopped
            Manager->>Caller: "ReInitialize if needed"
            Manager->>Caller: "Push UpdateCallEdges action"
            Manager->>Caller: "Schedule building"
        end
    end
```

The `UpdateCallEdges` action iterates through all call sites to the callee and updates edge properties based on the new `calleeInfo` (non-returning status, unwinding bytes) [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs:560-595]()

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:122-129](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:291-315]()

## Pending Actions and Delayed Requests

The system uses two mechanisms to defer operations when dependencies are not ready:

### PendingCallActions

Stored in `CFGBuildingContext.PendingCallActions: Dictionary<Addr, List<CFGAction>>` [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:72-75]()

**Purpose**: Queue `MakeCall`/`MakeTlCall` actions for callees that are still building.

**Lifecycle**:
1. **Store**: When `AddDependency` returns `StillBuilding`, action stored by callee address
2. **Retrieve**: When callee completes, `rechargeActionQueue` retrieves all pending actions [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:97-111]()
3. **Process**: Actions pushed back to `ActionQueue` with updated `calleeInfo`
4. **Remove**: Key removed from dictionary after all actions processed

### DelayedBuilderRequests

Stored in `ICFGBuildable.DelayedBuilderRequests: Queue<DelayedBuilderRequest>` [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:49-53]()

**Purpose**: Queue notifications for builders that are currently `InProgress` (actively building on a worker thread).

**Request Types** [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:32-42]():

| Type | Trigger | Action |
|------|---------|--------|
| `NotifyCalleeSuccess` | Callee finished | Recharge `PendingCallActions` for this callee |
| `NotifyCalleeChange` | Callee status changed | Push `UpdateCallEdges` action |
| `Rollback` | Callee failed | Rollback builder and its callers |
| `ResetBuilder` | External request | Reset builder to initial state |

**Processing**: Requests consumed by `consumeUntilPendingReset` after regular CFG actions are exhausted [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-282]()

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:72-77](), [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:32-42](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-282]()

## Function Overlap and Jump Table Coordination

Inter-function dependencies become complex when functions overlap or share jump tables, requiring special coordination mechanisms.

### Overlap Detection

Functions may overlap when:
- A function's CFG extends beyond its expected boundary into the next function's address space
- Two functions share basic blocks (e.g., through jump tables or shared epilogue code)

The `FindOverlap` method detects overlaps [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:163-190]():

```mermaid
graph TB
    Start["FindOverlap(nextFnAddrOpt)"]
    
    BuildDict["Build address-to-vertex<br/>dictionary with ranges"]
    SortList["Create SortedList<br/>by address"]
    
    ScanOverlap["Scan for address with<br/>sum > 1 (multiple vertices)"]
    
    CheckBoundary["Check if any vertex<br/>exceeds nextFnAddr"]
    
    Start --> BuildDict
    BuildDict --> SortList
    SortList --> ScanOverlap
    ScanOverlap -->|"Found overlap"| ReturnVertex["Return overlapping<br/>vertex"]
    ScanOverlap -->|"No overlap"| CheckBoundary
    CheckBoundary -->|"Vertex beyond boundary"| ReturnVertex
    CheckBoundary -->|"All within bounds"| ReturnNone["Return None"]
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:163-190]()

### Jump Table Coordination

Jump tables can be shared across functions or involve overlapping address ranges, requiring coordination through `JmpTableRecoveryNotebook` [src/MiddleEnd/ControlFlowAnalysis/JmpTableRecoveryNotebook.fs]()

**Registration Process** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:386-461]():

```mermaid
graph TB
    Register["NotifyJumpTableRecovery<br/>(fnAddr, jmptbl)"]
    
    Check1["Registration<br/>Succeeded?"]
    Check2["Shared by<br/>Functions?"]
    Check3["Shared by<br/>Instructions?"]
    Check4["Overlapping<br/>Note?"]
    
    Register --> Check1
    Check1 -->|"Success"| GoRecovery["GoRecovery:<br/>Continue normally"]
    Check1 -->|"Conflict"| Check2
    
    Check2 -->|"Yes"| CompareAddr["Compare oldFnAddr<br/>vs fnAddr"]
    CompareAddr -->|"oldFnAddr < fnAddr"| ReloadOld["Reload old function<br/>StopRecoveryButReload for new"]
    CompareAddr -->|"fnAddr < oldFnAddr"| StopReload["StopRecoveryButReload:<br/>Reload this function"]
    
    Check2 -->|"No"| Check3
    Check3 -->|"Yes"| StopContinue["StopRecoveryAndContinue:<br/>Ignore later instruction"]
    
    Check3 -->|"No"| Check4
    Check4 -->|"Yes"| HandleOverlap["Adjust potential endpoint<br/>Possibly reload host function"]
```

**Shared by Functions**: Two functions claim the same jump table. The function with the smaller address is reloaded, as the higher address function is likely the correct one [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:394-422]()

**Shared by Instructions**: Two instructions in the same function claim the same jump table. The later instruction's claim is ignored [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:423-432]()

**Overlapping Note**: New jump table overlaps with existing one. Adjust the potential endpoint of the existing table and possibly rollback its host function [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:433-461]()

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:386-498](), [src/MiddleEnd/ControlFlowAnalysis/JmpTableRecoveryNotebook.fs]()

## FunctionDependenceMap API

The complete API for managing inter-function dependencies:

### Core Methods

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `AddDependency` | `caller: Addr`<br/>`callee: Addr`<br/>`isTemp: bool` | `unit` | Add edge to temporary (if `isTemp=true`) or confirmed graph |
| `RemoveTemporary` | `callee: Addr` | `Addr[]` | Remove callee from temporary graph, return its callers |
| `RemoveConfirmed` | `callee: Addr` | `Addr[]` | Remove callee from confirmed graph, return its callers |
| `Confirm` | `callee: Addr` | `Addr[]` | Shift callee's temporary edges to confirmed graph, return callers |
| `GetConfirmedCallers` | `callee: Addr` | `Addr[]` | Get immediate confirmed callers (excluding recursion) |
| `GetCyclicDependencies` | - | `Addr[] seq` | Compute SCCs with size > 1 using Tarjan's algorithm |
| `RemoveCallEdgesFrom` | `entryAddr: Addr` | `unit` | Remove all outgoing edges from function (used in reset) |

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:99-161]()

### Usage Example Flow

```mermaid
sequenceDiagram
    participant Worker as "TaskWorker"
    participant Builder as "InternalFnCFGBuilder"
    participant Scheduler as "TaskScheduler"
    participant DepMap as "FunctionDependenceMap"
    
    Worker->>Builder: "Process MakeCall(caller, callee)"
    Builder->>Scheduler: "AddDependency(caller, callee)"
    Scheduler->>DepMap: "AddDependency(caller, callee, isTemp=true)"
    DepMap->>DepMap: "Add edge to tg"
    Scheduler-->>Builder: "Return StillBuilding"
    Builder->>Builder: "Store in PendingCallActions"
    Builder->>Builder: "Push WaitForCallee action"
    
    Note over Worker,Builder: Later, when callee finishes...
    
    Scheduler->>DepMap: "Confirm(callee)"
    DepMap->>DepMap: "Shift edges from tg to cg"
    DepMap-->>Scheduler: "Return confirmed callers[]"
    
    loop For each caller
        Scheduler->>Builder: "Recharge ActionQueue"
        Builder->>Builder: "Process pending MakeCall actions"
    end
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:99-161](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:513-521]()

## Summary

The inter-function dependency system provides robust coordination for parallel CFG recovery:

- **Two-Graph Architecture**: Separates unconfirmed (temporary) from confirmed dependencies
- **Cyclic Detection**: Uses Tarjan's SCC algorithm to find and resolve mutual recursion
- **Action Queuing**: `PendingCallActions` and `DelayedBuilderRequests` defer operations until dependencies are ready
- **Rollback Mechanism**: Propagates failures through the dependency graph
- **Special Handling**: Jump table conflicts and function overlaps are detected and resolved
- **Thread Safety**: All operations on `FunctionDependenceMap` are single-threaded through `TaskScheduler`'s mailbox

This architecture enables B2R2 to recover accurate CFGs even for binaries with complex inter-function relationships and mutual recursion.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:1-161](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:1-566](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:1-326]()

---

