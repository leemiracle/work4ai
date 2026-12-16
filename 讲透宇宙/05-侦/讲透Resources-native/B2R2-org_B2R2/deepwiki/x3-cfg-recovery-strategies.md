<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · extra page CFG Recovery Strategies · fetched 2026-11-16 -->

# CFG Recovery Strategies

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

This document details the **strategy pattern** used in B2R2's CFG recovery system. It explains the `ICFGBuildingStrategy` interface, the default `CFGRecovery` implementation, and how `CFGAction`s are processed to incrementally build control flow graphs. The strategy pattern allows customizable recovery behavior while maintaining a consistent framework for multi-threaded CFG construction.

For information about the task management infrastructure that executes these strategies, see [Task Management Architecture](#4.1.1). For details on the builder state machine and lifecycle, see [Builder System](#4.1.2). For inter-function dependency tracking, see [Inter-Function Dependencies](#4.1.4).

---

## ICFGBuildingStrategy Interface

The `ICFGBuildingStrategy` interface defines the contract that all CFG recovery strategies must implement. It provides callbacks at key points in the CFG building process and allows customization of action prioritization, candidate selection, and dependency resolution.

```mermaid
graph TB
    Strategy["ICFGBuildingStrategy<'FnCtx, 'GlCtx>"]
    
    Strategy --> ActionPrioritizer["ActionPrioritizer: IPrioritizable"]
    Strategy --> AllowBBLOverlap["AllowBBLOverlap: bool"]
    Strategy --> FindCandidates["FindCandidates(builders) → Addr[]"]
    Strategy --> OnAction["OnAction(ctx, queue, action) → CFGResult"]
    Strategy --> OnCreate["OnCreate(ctx) → unit"]
    Strategy --> OnFinish["OnFinish(ctx) → CFGResult"]
    Strategy --> OnCyclicDependency["OnCyclicDependency(deps) → ICFGBuildable"]
    Strategy --> FindCandidatesPost["FindCandidatesForPostProcessing(builders) → Addr[]"]
    
    subgraph "Lifecycle Callbacks"
        OnCreate
        OnAction
        OnFinish
    end
    
    subgraph "Selection Methods"
        FindCandidates
        FindCandidatesPost
        OnCyclicDependency
    end
    
    subgraph "Configuration"
        ActionPrioritizer
        AllowBBLOverlap
    end
```

**Diagram: ICFGBuildingStrategy Interface Structure**

### Core Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `ActionPrioritizer` | Provides prioritization logic for CFGAction queue | `IPrioritizable` |
| `AllowBBLOverlap` | Controls whether basic blocks can overlap across functions | `bool` |
| `FindCandidates` | Identifies initial function entry points to analyze | `Addr[]` |
| `OnAction` | Processes each CFGAction and returns continuation decision | `CFGResult` |
| `OnCreate` | Called when a new builder is created | `unit` |
| `OnFinish` | Called when action queue is empty | `CFGResult` |
| `OnCyclicDependency` | Resolves which function to force-finish in a cycle | `ICFGBuildable` |
| `FindCandidatesForPostProcessing` | Identifies functions for post-recovery analysis | `Addr[]` |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

---

## CFGAction Types

CFG recovery progresses through a queue of **actions** that represent incremental building steps. Each action type handles a specific aspect of CFG construction.

```mermaid
graph LR
    subgraph "Initialization Actions"
        InitiateCFG["InitiateCFG<br/>Start building function"]
        ExpandCFG["ExpandCFG(pps)<br/>Add program points to CFG"]
    end
    
    subgraph "Call Edge Actions"
        MakeCall["MakeCall(callSite, callee, info)<br/>Direct call"]
        MakeTlCall["MakeTlCall(callSite, callee, info)<br/>Tail call"]
        MakeIndCall["MakeIndCall(callsite)<br/>Indirect call"]
        MakeSyscall["MakeSyscall(callsite, isExit)<br/>System call"]
    end
    
    subgraph "Indirect Branch Actions"
        MakeIndEdges["MakeIndEdges(bblAddr, insAddr)<br/>Resolve indirect jump"]
    end
    
    subgraph "Synchronization Actions"
        WaitForCallee["WaitForCallee(calleeAddr)<br/>Wait for callee to finish"]
    end
    
    subgraph "Jump Table Actions"
        StartTblRec["StartTblRec(jmptbl, idx, src, dst)<br/>Begin table entry recovery"]
        EndTblRec["EndTblRec(jmptbl, idx)<br/>Finalize table"]
    end
    
    subgraph "Update Actions"
        UpdateCallEdges["UpdateCallEdges(callee, info)<br/>Update after callee changes"]
    end
```

**Diagram: CFGAction Type Hierarchy**

### Action Processing Flow

Each action is processed by the `OnAction` callback, which returns a `CFGResult`:

| CFGResult | Meaning | Next Step |
|-----------|---------|-----------|
| `MoveOn` | Action processed successfully | Process next action |
| `Wait` | Waiting for dependency | Push action back, stop processing |
| `StopAndReload` | Need to restart from scratch | Reset builder and reschedule |
| `FailStop` | Fatal error occurred | Invalidate builder |
| `MoveOnButReloadCallers` | Changed callee info | Notify callers to update |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs:30-44]()

---

## CFGRecovery Implementation

The default `CFGRecovery` strategy implements comprehensive CFG recovery with support for jump tables, syscalls, and SSA transformation.

```mermaid
graph TB
    CFGRecovery["CFGRecovery<'FnCtx, 'GlCtx>"]
    
    CFGRecovery --> Summarizer["Summarizer: IFunctionSummarizable<br/>Inter-procedural analysis"]
    CFGRecovery --> JmpTblAnalysis["JmpTableAnalysis: IJmpTableAnalyzable<br/>Switch statement detection"]
    CFGRecovery --> SyscallAnalysis["SyscallAnalysis: ISyscallAnalyzable<br/>System call handling"]
    CFGRecovery --> PostAnalysis["PostAnalysis: ICFGAnalysis<br/>SSA + NoRet analysis"]
    CFGRecovery --> UseTailcall["UseTailcallHeuristic: bool"]
    CFGRecovery --> AllowOverlap["AllowBBLOverlap: bool"]
    CFGRecovery --> UseSSA["UseSSA: bool"]
    
    subgraph "Constructors"
        DefaultCtor["new() → CFGRecovery<br/>allowBBLOverlap=false, useSSA=false"]
        OverlapCtor["new(allowBBLOverlap) → CFGRecovery<br/>useSSA=false"]
        CustomCtor["new(summarizer, jmptblAnalysis, ...) → CFGRecovery<br/>Full customization"]
    end
    
    PostAnalysis --> SSALifter["SSALifter<br/>If useSSA=true"]
    PostAnalysis --> CondAwareNoret["CondAwareNoretAnalysis<br/>Always included"]
```

**Diagram: CFGRecovery Component Structure**

### Action Handlers

The core action processing logic is in the `onAction` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134]():

#### InitiateCFG Handler

```
InitiateCFG → scanBBLs(fnAddr) → buildCFG(startPP)
```

Scans the initial basic block at the function entry point and initiates CFG construction.

#### ExpandCFG Handler

```
ExpandCFG(pps) → buildCFG(pps)
```

Continues CFG expansion from the given program points. This is used when new basic blocks are discovered during analysis.

#### MakeCall / MakeTlCall Handlers

```
MakeCall(callSite, calleeAddr, calleeInfo) → connectCallEdge(isTailCall=false)
MakeTlCall(callSite, calleeAddr, calleeInfo) → connectCallEdge(isTailCall=true)
```

Creates call edges between caller and callee. The `calleeInfo` contains the callee's non-returning status and unwinding bytes.

#### MakeIndCall Handler

```
MakeIndCall(callsiteAddr) → connectIndirectCallEdge()
```

Handles indirect calls where the target cannot be statically determined.

#### MakeSyscall Handler

```
MakeSyscall(callsiteAddr, isExit) → connectSyscallEdge()
```

Creates edges for system calls, using `SyscallAnalysis` to determine if the syscall is a process exit.

#### MakeIndEdges Handler

```
MakeIndEdges(bblAddr, insAddr) → recoverIndirectBranches()
```

Resolves indirect jumps using jump table analysis or path-sensitive dataflow.

#### WaitForCallee Handler

```
WaitForCallee(calleeAddr) →
  if pending actions exist → Wait
  elif callee failed → FailStop
  else → MoveOn
```

Checks if a callee has been built. Returns `Wait` if still building, allowing the worker to process other functions.

#### Jump Table Handlers

```
StartTblRec(jmptbl, idx, src, dst) →
  push recovery status →
  recoverJumpTableEntry()

EndTblRec(jmptbl, idx) →
  finalize table →
  notify manager
```

Manages incremental jump table entry recovery, maintaining state on a stack to handle nested recovery scenarios.

#### UpdateCallEdges Handler

```
UpdateCallEdges(calleeAddr, calleeInfo) →
  updateCallEdges(calleeAddr, calleeInfo)
```

Updates all call edges to a specific callee when its information (e.g., non-returning status) changes.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134]()

---

## CFGRecovery Strategy Variants

The `CFGRecovery` type provides multiple constructors for different use cases:

### Default Constructor

```fsharp
new() → CFGRecovery<DummyContext, DummyContext>
```

Creates a basic strategy with:
- No custom contexts
- No basic block overlap
- No SSA transformation
- Uses default `FunctionSummarizer`, `JmpTableAnalysis`, `SyscallAnalysis`

[src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:216-217]()

### Overlap-Allowing Constructor

```fsharp
new(allowBBLOverlap: bool) → CFGRecovery<DummyContext, DummyContext>
```

Allows basic blocks to overlap across functions, useful for architectures with shared code regions.

[src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:219-220]()

### Generic Constructor with SSA

```fsharp
new(allowBBLOverlap: bool, useSSA: bool) → CFGRecovery<'FnCtx, 'GlCtx>
```

Optionally enables SSA transformation:
- When `useSSA=true`: Constructs `SSALifter` and performs SSA transformation
- Jump table analysis is configured to use SSA-based constant propagation
- Post-analysis includes both `SSALifter` and `CondAwareNoretAnalysis`

[src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:193-210]()

### Fully Custom Constructor

```fsharp
new(summarizer, jmptblAnalysis, syscallAnalysis, postAnalysis,
    useTailcallHeuristic, allowBBLOverlap) → CFGRecovery
```

Allows complete customization of all analysis components.

[src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:222-234]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:136-235]()

---

## Function Identification Strategy

The `FunctionIdentification` strategy is a minimal implementation that only identifies initial function entry points without performing full CFG recovery.

```mermaid
graph TB
    FunctionID["FunctionIdentification<'FnCtx, 'GlCtx>"]
    
    FunctionID --> GetInitialEPs["getInitialEntryPoints()<br/>Extract from binary"]
    
    GetInitialEPs --> SymbolTable["Symbol Table<br/>file.GetFunctionAddresses()"]
    GetInitialEPs --> ExnInfo["Exception Info<br/>exnInfo.FunctionEntryPoints"]
    GetInitialEPs --> EntryPoint["Binary Entry Point<br/>file.EntryPoint"]
    
    subgraph "Strategy Implementation"
        ActionPrio["ActionPrioritizer → constant(0)"]
        FindCand["FindCandidates → getInitialEntryPoints()"]
        OnAct["OnAction → MoveOn"]
        OnFin["OnFinish → MoveOn"]
        AllowOverlap["AllowBBLOverlap → false"]
    end
    
    FunctionID --> ActionPrio
    FunctionID --> FindCand
    FunctionID --> OnAct
    FunctionID --> OnFin
    FunctionID --> AllowOverlap
```

**Diagram: FunctionIdentification Strategy Components**

### Entry Point Sources

The `getInitialEntryPoints` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs:44-54]() collects entry points from:

1. **Symbol Table**: `file.GetFunctionAddresses()` - function symbols from ELF, PE, Mach-O
2. **Exception Information**: `exnInfo.FunctionEntryPoints` - from exception handling tables (e.g., .eh_frame, .pdata)
3. **Binary Entry Point**: `file.EntryPoint` - the `_start` or `main` entry point

The function returns a deduplicated array of all entry points. For stripped binaries, this will be incomplete and additional functions will be discovered during CFG recovery (e.g., through call instructions).

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs:33-70]()

---

## Action Prioritization

The `ICFGBuildingStrategy` interface includes an `ActionPrioritizer` property that returns an `IPrioritizable` object. This allows strategies to control the order in which actions are processed from the `CFGActionQueue`.

### Default Priority Strategy

The base `CFGRecovery` strategy uses a simple prioritizer defined in `CFGRecoveryCommon.fs`:

```
prioritizer: IPrioritizable with GetPriority(action) → int
```

Actions are processed using a priority queue, where **lower values** are processed first. The prioritizer typically implements:

- **High priority** (low numeric value): Actions that unblock other builders (e.g., `WaitForCallee`)
- **Normal priority**: Standard actions (e.g., `ExpandCFG`, `MakeCall`)
- **Low priority** (high numeric value): Actions that can be deferred (e.g., cleanup operations)

### Queue Management

The `CFGActionQueue` [src/MiddleEnd/ControlFlowAnalysis/CFGActionQueue.fs]() maintains a priority queue of pending actions for each builder. When an action returns `Wait`, it's pushed back onto the queue:

```
queue.Push(strategy.ActionPrioritizer, action)
```

This allows the strategy to control whether waiting actions should be retried immediately or deferred.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:136-176](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-107]()

---

## Integration with Analysis Components

The `CFGRecovery` strategy orchestrates multiple analysis components during CFG construction:

```mermaid
graph TB
    Strategy["CFGRecovery Strategy"]
    
    Strategy --> Summarizer["IFunctionSummarizable<br/>Function summarization"]
    Strategy --> JmpTbl["IJmpTableAnalyzable<br/>Jump table analysis"]
    Strategy --> Syscall["ISyscallAnalyzable<br/>System call analysis"]
    Strategy --> PostAnalysis["ICFGAnalysis<br/>Post-construction analysis"]
    
    Summarizer --> OnFinish["Called in OnFinish()"]
    
    JmpTbl --> MakeIndEdges["Called in MakeIndEdges handler"]
    JmpTbl --> ConstProp["Uses ConstantPropagation<br/>or SSAConstantPropagation"]
    
    Syscall --> MakeSyscall["Called in MakeSyscall handler"]
    Syscall --> ExitDetect["Detects exit syscalls<br/>(exit, exit_group, etc.)"]
    
    PostAnalysis --> Composite["Composable via <+> operator"]
    PostAnalysis --> SSA["SSALifter (optional)"]
    PostAnalysis --> NoRet["CondAwareNoretAnalysis"]
    
    subgraph "Execution Points"
        OnAction["OnAction<br/>Per-action processing"]
        OnFinishCall["OnFinish<br/>After queue empty"]
    end
    
    OnAction --> MakeIndEdges
    OnAction --> MakeSyscall
    OnFinishCall --> OnFinish
```

**Diagram: Analysis Component Integration Points**

### Component Roles

#### IFunctionSummarizable

Performs inter-procedural analysis to compute function summaries. Called in `OnFinish` after all actions are processed. See [Function Summarizer](#4.3.3).

#### IJmpTableAnalyzable

Analyzes indirect jumps to detect jump tables (switch statements). Called during `MakeIndEdges` action processing. Uses path-sensitive dataflow analysis to resolve jump targets.

#### ISyscallAnalyzable

Handles system call instructions. Called during `MakeSyscall` action processing. Determines if a syscall is a process exit (e.g., `exit`, `exit_group`), which affects the non-returning status.

#### ICFGAnalysis (Post-Analysis)

Performs post-construction analysis on the completed CFG. Multiple analyses can be composed using the `<+>` operator:

```fsharp
let postAnalysis = SSALifter() <+> CondAwareNoretAnalysis()
```

The default configuration includes:
- **SSALifter**: Transforms CFG to SSA form (if enabled)
- **CondAwareNoretAnalysis**: Detects non-returning functions using condition-aware analysis

### Callbacks During CFG Building

The strategy provides callbacks at key lifecycle points:

| Callback | When Called | Purpose |
|----------|-------------|---------|
| `OnCreate` | Builder created | Initialize custom context |
| `OnAction` | Each action processed | Handle specific action types |
| `OnAddVertex` | Vertex added to CFG | Mark for analysis (if not using SSA) |
| `OnAddEdge` | Edge added to CFG | Mark destination for analysis |
| `OnRemoveVertex` | Vertex removed | Mark for removal in analysis |
| `OnFinish` | Action queue empty | Run post-construction analysis |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:136-211](), [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

---

## Strategy Lifecycle

```mermaid
sequenceDiagram
    participant TM as TaskManager
    participant Worker as TaskWorker
    participant Builder as ICFGBuildable
    participant Strategy as ICFGBuildingStrategy
    
    TM->>Strategy: FindCandidates(builders)
    Strategy-->>TM: [entryAddr1, entryAddr2, ...]
    
    loop For each candidate
        TM->>Builder: GetOrCreateBuilder(addr)
        TM->>Strategy: OnCreate(ctx)
        TM->>Worker: Assign BuildCFG task
    end
    
    Worker->>Builder: Build(strategy)
    Builder->>Strategy: Push InitiateCFG action
    
    loop While queue not empty
        Builder->>Strategy: OnAction(ctx, queue, action)
        Strategy-->>Builder: CFGResult
        
        alt Result = MoveOn
            Note over Builder: Continue to next action
        else Result = Wait
            Note over Builder: Push action back, stop
        else Result = StopAndReload
            Note over Builder: Reset and reschedule
        else Result = FailStop
            Note over Builder: Mark invalid
        end
    end
    
    alt Queue empty
        Builder->>Strategy: OnFinish(ctx)
        Strategy-->>Builder: Final CFGResult
    end
    
    Worker->>TM: ReportCFGResult(addr, result)
    
    alt Cyclic dependency detected
        TM->>Strategy: OnCyclicDependency(deps)
        Strategy-->>TM: Builder to force-finish
    end
    
    alt All builders finished
        TM->>Strategy: FindCandidatesForPostProcessing(builders)
        Strategy-->>TM: [addr1, addr2, ...] or []
    end
```

**Diagram: Strategy Lifecycle Sequence**

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:38-91](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-108](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:191-240]()

---

## Summary

The strategy pattern in B2R2's CFG recovery system provides:

- **Extensibility**: Custom strategies can override action processing, candidate selection, and dependency resolution
- **Composability**: Analysis components can be mixed and matched (e.g., SSA transformation, jump table analysis)
- **Modularity**: Strategies encapsulate recovery logic separately from task management infrastructure
- **Customization**: User-defined contexts (`'FnCtx`, `'GlCtx`) allow domain-specific analysis state

The default `CFGRecovery` strategy implements comprehensive CFG recovery with support for direct/indirect calls, syscalls, jump tables, and optional SSA transformation. Specialized strategies like `FunctionIdentification` and `EVMCFGRecovery` demonstrate the flexibility of the strategy pattern for different architectures and analysis goals.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:1-235](), [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

---

