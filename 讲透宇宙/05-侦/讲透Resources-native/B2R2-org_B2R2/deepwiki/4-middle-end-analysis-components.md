<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · page 4 Middle-End: Analysis Components · fetched 2026-11-16 -->

# Middle-End: Analysis Components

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
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs)
- [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs)
- [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj](src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj)
- [src/MiddleEnd/DataFlow/ConstantPropagation.fs](src/MiddleEnd/DataFlow/ConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs](src/MiddleEnd/DataFlow/SSAConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs](src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/StackPointerPropagation.fs](src/MiddleEnd/DataFlow/StackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/VarPoint.fs](src/MiddleEnd/DataFlow/VarPoint.fs)
- [src/MiddleEnd/SSA/ISSAVertexCallback.fs](src/MiddleEnd/SSA/ISSAVertexCallback.fs)
- [src/MiddleEnd/SSA/SSALifterFactory.fs](src/MiddleEnd/SSA/SSALifterFactory.fs)

</details>



## Purpose and Scope

The Middle-End provides sophisticated program analysis capabilities that operate on the intermediate representation (BinIR) produced by the Front-End. This layer transforms low-level binary code into analyzable structures and performs various analyses to understand program behavior. The Middle-End consists of:

- **CFG Recovery** - Reconstructing control flow graphs from binary code
- **DataFlow Analysis** - Tracking value propagation through programs
- **SSA Transformation** - Converting to Static Single Assignment form
- **Dominance Analysis** - Computing dominance relationships in control flow

For details on binary parsing and instruction lifting, see [Front-End: Binary Parsing and Lifting](#3). For user-facing tools built on these analyses, see [Rear-End: Tools and Utilities](#5).

This page provides an architectural overview of these components. Detailed documentation for each subsystem is available in:
- [CFG Recovery System](#4.1) - Multi-threaded CFG recovery
- [DataFlow Analysis Framework](#4.3) - Sparse dataflow computation
- [SSA Transformation](#4.3.2) - Phi placement and variable renaming
- [Dominance Analysis](#4.5) - Dominance computation algorithms

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](), [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj]()

## Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        RM["RecoveryMission<br/>Initiates analysis"]
    end
    
    subgraph "CFG Recovery"
        TM["TaskManager<br/>Coordinates workers"]
        TS["TaskScheduler<br/>State machine agent"]
        Workers["TaskWorker[]<br/>Parallel builders"]
        BuilderTable["CFGBuilderTable<br/>All function builders"]
        Strategy["ICFGBuildingStrategy<br/>CFGRecovery implementation"]
    end
    
    subgraph "Builder System"
        InternalBuilder["InternalFnCFGBuilder<br/>Binary functions"]
        ExternalBuilder["ExternalFnCFGBuilder<br/>Library functions"]
        Context["CFGBuildingContext<br/>Per-function state"]
        BBLFactory["BBLFactory<br/>Basic block creation"]
    end
    
    subgraph "DataFlow Analysis"
        ConstProp["ConstantPropagation<br/>Tracks constant values"]
        StackPtrProp["StackPointerPropagation<br/>Frame pointer tracking"]
        UntouchedVal["UntouchedValueAnalysis<br/>Parameter tracking"]
        VarPoint["VarPoint<br/>Variable at program point"]
    end
    
    subgraph "SSA Transformation"
        SSALifter["SSALifterFactory<br/>Creates SSA lifters"]
        PhiPlacement["Phi Placement<br/>Dominance frontier"]
        Renaming["Variable Renaming<br/>ID assignment"]
        Promotion["Stack Promotion<br/>Mem to StackVar"]
    end
    
    subgraph "Analysis Strategies"
        NoRetAnalysis["CondAwareNoretAnalysis<br/>Non-return detection"]
        JmpTblAnalysis["JmpTableAnalysis<br/>Switch tables"]
        FuncSummarizer["FunctionSummarizer<br/>Inter-procedural"]
    end
    
    subgraph "Output"
        Function["Function<br/>CFG + metadata"]
        LowUIRCFG["LowUIRCFG<br/>Control flow graph"]
        SSACFG["SSACFG<br/>SSA control flow graph"]
    end
    
    RM --> TM
    TM --> TS
    TM --> Workers
    TS --> BuilderTable
    Workers --> Strategy
    
    BuilderTable --> InternalBuilder
    BuilderTable --> ExternalBuilder
    InternalBuilder --> Context
    Context --> BBLFactory
    Context --> ConstProp
    
    Strategy --> NoRetAnalysis
    Strategy --> JmpTblAnalysis
    Strategy --> FuncSummarizer
    
    Context --> LowUIRCFG
    ConstProp --> VarPoint
    StackPtrProp --> VarPoint
    UntouchedVal --> VarPoint
    
    LowUIRCFG --> SSALifter
    SSALifter --> PhiPlacement
    PhiPlacement --> Renaming
    Renaming --> Promotion
    Promotion --> SSACFG
    
    InternalBuilder --> Function
    Function --> LowUIRCFG
    Function --> SSACFG
```

**Diagram: Middle-End Component Architecture**

This diagram shows the main classes and their relationships. The analysis proceeds from `RecoveryMission` which initiates the task-based parallel CFG recovery. Each function is built by a builder (`InternalFnCFGBuilder` or `ExternalFnCFGBuilder`) using a strategy (`ICFGBuildingStrategy`). DataFlow analyses operate on `VarPoint` abstractions to track values. SSA transformation converts the CFG to SSA form through phi placement and renaming.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](), [src/MiddleEnd/DataFlow/VarPoint.fs](), [src/MiddleEnd/SSA/SSALifterFactory.fs]()

## CFG Recovery System Overview

The CFG recovery system is the most important Middle-End component (cluster importance: 161.73). It uses a **multi-threaded task-based architecture** to reconstruct control flow graphs from binary code.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `RecoveryMission<'FnCtx, 'GlCtx>` | Entry point | Initiates CFG recovery with configurable contexts |
| `TaskManager<'FnCtx, 'GlCtx>` | Coordinator | Creates worker threads and manages task distribution |
| `TaskScheduler<'FnCtx, 'GlCtx>` | State machine | Agent-based mailbox pattern for coordination |
| `TaskWorker<'FnCtx, 'GlCtx>` | Worker thread | Processes CFG building tasks in parallel |
| `CFGBuilderTable<'FnCtx, 'GlCtx>` | Builder registry | Maps addresses to function builders |
| `ICFGBuildable<'FnCtx, 'GlCtx>` | Builder interface | Defines function building operations |

### Builder Implementations

**InternalFnCFGBuilder**: Builds CFGs for functions defined in the binary. Maintains per-function state including:
- `CFGBuildingContext<'FnCtx, 'GlCtx>` - Function-specific context
- `LowUIRCFG` - Control flow graph in LowUIR form
- `ConstantPropagation` - Incremental dataflow analysis
- `BBLFactory` - Basic block factory
- `CFGActionQueue` - Queue of pending actions

**ExternalFnCFGBuilder**: Represents external library functions. Stores metadata without building a full CFG:
- Entry point address
- Function name
- Non-returning status (`NonReturningStatus`)
- Caller tracking

### Recovery Process

The recovery process follows these steps:

1. **Initialization**: `RecoveryMission.Execute()` creates a `TaskManager` with `Environment.ProcessorCount / 2` worker threads
2. **Candidate Selection**: Strategy's `FindCandidates()` identifies initial function entry points
3. **Task Distribution**: `TaskScheduler` manages builder states via an agent mailbox
4. **Parallel Building**: `TaskWorker` threads process `CFGAction`s concurrently
5. **Dependency Management**: `FunctionDependenceMap` tracks inter-function dependencies using Tarjan's SCC algorithm for cycle detection
6. **Finalization**: Builders transition through states: `Initialized` → `InProgress` → `Verifying` → `Finished`

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:32-91](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-566](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:34-209](), [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs:33-105](), [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs]()

## DataFlow Analysis Framework

The DataFlow Analysis Framework provides **sparse dataflow computation** on both LowUIR and SSA CFGs. All analyses operate on the `VarPoint` abstraction, which represents a variable at a specific program point.

### VarPoint Abstraction

```mermaid
graph LR
    VarPoint["VarPoint<br/>{ProgramPoint, VarKind}"]
    
    subgraph "VarKind Variants"
        Regular["Regular RegisterID<br/>Hardware registers"]
        Temporary["Temporary int<br/>IR temporaries"]
        Memory["Memory Addr option<br/>Memory locations"]
        StackLocal["StackLocal int<br/>Stack frame offsets"]
    end
    
    VarPoint --> Regular
    VarPoint --> Temporary
    VarPoint --> Memory
    VarPoint --> StackLocal
    
    subgraph "Used By"
        CP["ConstantPropagation"]
        SPP["StackPointerPropagation"]
        UVA["UntouchedValueAnalysis"]
    end
    
    Regular --> CP
    Regular --> SPP
    Regular --> UVA
    Temporary --> CP
    Memory --> CP
    StackLocal --> CP
    StackLocal --> SPP
```

**Diagram: VarPoint Type Structure**

The `VarPoint` type [src/MiddleEnd/DataFlow/VarPoint.fs:31-35]() combines a `ProgramPoint` (address + position) with a `VarKind` that categorizes the variable. This abstraction enables precise tracking of value flow through the program.

**Sources:** [src/MiddleEnd/DataFlow/VarPoint.fs]()

### Analysis Implementations

#### LowUIR-Level Analyses

**ConstantPropagation**: Tracks constant values through the CFG to resolve indirect branches and compute expressions. Uses sparse dataflow with incremental updates.

Key methods:
- `evaluateExpr()` - Evaluates expressions to constant domain values
- `MarkVertexAsPending()` - Marks vertices for reanalysis
- `MarkVertexAsRemoval()` - Handles vertex removal during CFG updates

**StackPointerPropagation**: Computes stack pointer values to identify stack frame accesses and local variables. Essential for understanding function calling conventions.

**UntouchedValueAnalysis**: Identifies parameters that are passed through unchanged, used by `CondAwareNoretAnalysis` to detect conditionally non-returning functions.

#### SSA-Level Analyses

Each LowUIR analysis has an SSA counterpart that operates more precisely on SSA form:
- `SSAConstantPropagation` - Conditional constant propagation on SSACFG
- `SSAStackPointerPropagation` - Stack pointer analysis on SSA
- `SSAUntouchedValueAnalysis` - Parameter tracking on SSA

**Sources:** [src/MiddleEnd/DataFlow/ConstantPropagation.fs](), [src/MiddleEnd/DataFlow/StackPointerPropagation.fs](), [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs](), [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs](), [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs]()

### Sparse DataFlow Computation

The framework uses **sparse analysis** rather than dense dataflow, operating only on use-def chains rather than all program points. This provides significant performance improvements for large CFGs.

Key abstractions:
- `LowUIRSparseDataFlow.State<'Lattice>` - State for LowUIR analyses
- `SSASparseDataFlow.State<'Lattice>` - State for SSA analyses
- `ILattice<'T>` - Defines lattice operations (Bottom, Join, Subsume)
- `IDataFlowComputable<'VarPoint, 'Lattice, 'State, 'BasicBlock>` - Common interface

**Sources:** [src/MiddleEnd/DataFlow/VarPoint.fs:31-62](), [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164]()

## SSA Transformation

The SSA transformation converts a `LowUIRCFG` into a `SSACFG` by applying the classical SSA construction algorithm with **phi placement** and **variable renaming**. Additionally, it performs **stack promotion** to convert memory operations on stack locals into SSA variables.

### Transformation Pipeline

```mermaid
graph TB
    Input["LowUIRCFG<br/>Input control flow graph"]
    
    Convert["convertToSSA<br/>Lift statements to SSA form"]
    DomInfo["computeDominatorInfo<br/>Lengauer-Tarjan algorithm"]
    FindDefs["findDefVars<br/>Identify definition sites"]
    PlacePhi["placePhis<br/>Use dominance frontier"]
    Rename["renameVars<br/>Variable renaming with counters"]
    Promote["promote<br/>Stack pointer propagation"]
    UpdatePhi["updatePhis<br/>Second phi placement pass"]
    
    Output["SSACFG<br/>SSA control flow graph"]
    
    Input --> Convert
    Convert --> DomInfo
    DomInfo --> FindDefs
    FindDefs --> PlacePhi
    PlacePhi --> Rename
    Rename --> UpdatePoints1["UpdatePPoints"]
    UpdatePoints1 --> Promote
    Promote --> UpdatePhi
    UpdatePhi --> UpdatePoints2["UpdatePPoints"]
    UpdatePoints2 --> Output
```

**Diagram: SSA Transformation Pipeline**

**Sources:** [src/MiddleEnd/SSA/SSALifterFactory.fs:58-393]()

### Key Steps

**1. Convert to SSA**: The `convertToSSA()` function [src/MiddleEnd/SSA/SSALifterFactory.fs:111-133]() lifts LowUIR statements to SSA form using `AST.translateStmts()`. It maintains mappings:
- `SSAVMap` - Maps LowUIR vertices to SSA vertices
- `AbstractVMap` - Maps call edges to abstract vertices

**2. Compute Dominance**: Uses `LengauerTarjanDominance.create()` to compute dominators and dominance frontiers [src/MiddleEnd/SSA/SSALifterFactory.fs:135-142]().

**3. Place Phis**: The `placePhis()` function [src/MiddleEnd/SSA/SSALifterFactory.fs:188-209]() places phi functions at dominance frontiers using a worklist algorithm. Temporary variables are handled specially - phis are only placed at non-instruction-start positions.

**4. Rename Variables**: The `renameVars()` function [src/MiddleEnd/SSA/SSALifterFactory.fs:313-320]() performs variable renaming using:
- `VarCountMap` - Counter for each variable kind
- `IDStack` - Stack of identifiers for each variable
- Depth-first traversal over the dominator tree

**5. Stack Promotion**: The `promote()` function [src/MiddleEnd/SSA/SSALifterFactory.fs:372-381]() runs `SSAStackPointerPropagation` to identify stack accesses at constant offsets and converts them to `StackVar` SSA variables. This eliminates memory operations where possible.

**Sources:** [src/MiddleEnd/SSA/SSALifterFactory.fs:58-425]()

### SSALifterFactory Usage

The factory provides multiple creation methods:

```
SSALifterFactory.Create(hdl: BinHandle)
SSALifterFactory.Create(hdl, stmtProcessor: IStmtPostProcessor)
SSALifterFactory.Create(hdl, callback: ISSAVertexCallback)
SSALifterFactory.Create(hdl, stmtProcessor, callback)
```

The `ISSAVertexCallback` interface [src/MiddleEnd/SSA/ISSAVertexCallback.fs:32-41]() allows custom processing during SSA vertex creation, used by the `SSALifter` strategy to compute frame distances.

**Sources:** [src/MiddleEnd/SSA/SSALifterFactory.fs:395-425](), [src/MiddleEnd/SSA/ISSAVertexCallback.fs]()

## Analysis Strategies

Analysis strategies implement the `ICFGBuildingStrategy<'FnCtx, 'GlCtx>` interface to customize CFG recovery behavior. They define how `CFGAction`s are processed and coordinate different analyses.

### Strategy Interface

The `ICFGBuildingStrategy` interface [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]() defines:

| Method | Purpose |
|--------|---------|
| `ActionPrioritizer` | Prioritizes CFG actions in the queue |
| `AllowBBLOverlap` | Whether to allow overlapping basic blocks |
| `FindCandidates` | Initial function entry points |
| `OnAction` | Processes each CFG action |
| `OnCreate` | Called when builder is created |
| `OnFinish` | Called when action queue is empty |
| `OnCyclicDependency` | Resolves cyclic dependencies |
| `FindCandidatesForPostProcessing` | Post-recovery candidates |

### CFGRecovery Strategy

The `CFGRecovery<'FnCtx, 'GlCtx>` class [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:137-235]() is the base CFG building strategy. It coordinates multiple sub-analyses:

**Components**:
- `IFunctionSummarizable<'FnCtx, 'GlCtx>` - Function summarization
- `IJmpTableAnalyzable<'FnCtx, 'GlCtx>` - Jump table recovery
- `ISyscallAnalyzable` - System call handling
- `ICFGAnalysis<_>` - Post-analysis (SSA lifting, NoRet analysis)

**Action Processing**: The `OnAction` method [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:168-170]() delegates to `onAction()` [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134]() which handles different `CFGAction` types:

- `InitiateCFG` - Starts CFG building by scanning initial BBLs
- `ExpandCFG` - Expands CFG by processing program points
- `MakeCall` / `MakeTlCall` - Creates call edges
- `MakeIndCall` - Handles indirect calls
- `MakeSyscall` - Connects system call edges
- `MakeIndEdges` - Recovers indirect branches via jump table analysis
- `StartTblRec` / `EndTblRec` - Jump table entry recovery
- `UpdateCallEdges` - Updates call edges when callee changes
- `WaitForCallee` - Suspends until callee is built

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](), [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

### CondAwareNoretAnalysis

The `CondAwareNoretAnalysis` [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:41-262]() identifies non-returning functions, including **conditionally non-returning** functions that only return when certain parameters are non-zero (e.g., `assert()`, `error()`).

**Algorithm**:
1. Collect abstract call sites with fallthrough edges (`collectReturningAbsPPs`)
2. For each returning abstract vertex, check if it's conditionally non-returning
3. Use `UntouchedValueAnalysis` to track which parameter is checked
4. Compute dominance relationships to determine function's overall returning status
5. Assign status: `NoRet`, `ConditionalNoRet(nth)`, `NotNoRet`, or `UnknownNoRet`

The analysis operates on both LowUIR and SSA CFGs through the `ICFGAnalysis` interface, with SSA providing more precise results.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs]()

### JmpTableAnalysis

The `JmpTableAnalysis<'FnCtx, 'GlCtx>` [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:38-342]() identifies switch/jump tables through **symbolic expression analysis**. It performs:

1. **Expression Finding**: Locate indirect jump expression in CFG
2. **Symbolic Expansion**: Recursively substitute definitions up to `MaxDepth = 7`
3. **Pattern Matching**: Detect patterns like `base + Load(table + index * size)`
4. **Constant Folding**: Fold constants to extract table address and base
5. **Validation**: Check if table address is in text/data sections

The analysis uses either SSA-based or LowUIR-based constant propagation depending on configuration.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs]()

### SSALifter Strategy

The `SSALifter` strategy [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:38-92]() wraps SSA transformation as a post-analysis. It implements `ICFGAnalysis<unit -> SSACFG>` to:

1. Create an `SSALifterFactory` with a custom callback
2. The callback computes frame distances for call sites using stack pointer values
3. Lift the LowUIRCFG to SSACFG
4. Store frame distances in `IntraCallTable`

This enables precise parameter tracking for conditional non-returning analysis.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs]()

## Analysis Pipeline Flow

The following diagram shows how data flows through the complete analysis pipeline:

```mermaid
graph TD
    subgraph "1. Binary Input"
        Bytes["Raw Bytes"]
        Parser["Instruction Parser"]
        Lifter["Instruction Lifter"]
    end
    
    subgraph "2. CFG Construction"
        BBLFactory["BBLFactory<br/>Scan and create BBLs"]
        CFGBuilder["ICFGBuildable<br/>Build edges"]
        ActionQueue["CFGActionQueue<br/>Process actions"]
    end
    
    subgraph "3. Incremental DataFlow"
        CP["ConstantPropagation<br/>Resolve indirect jumps"]
        SPP["StackPointerPropagation<br/>Track stack frame"]
        JTA["JmpTableAnalysis<br/>Detect switch tables"]
    end
    
    subgraph "4. CFG Refinement"
        LowUIRCFG["LowUIRCFG<br/>Complete CFG"]
        Overlap["Check overlap with<br/>next function"]
        Rollback["Rollback if necessary"]
    end
    
    subgraph "5. SSA Transformation"
        SSAConvert["Convert to SSA"]
        DomAnalysis["Compute dominance"]
        PhiPlace["Place phi functions"]
        VarRename["Rename variables"]
        StackPromo["Promote stack vars"]
    end
    
    subgraph "6. SSA-Level Analysis"
        SSACFG["SSACFG"]
        SSAConstProp["SSAConstantPropagation<br/>More precise"]
        SSAUVA["SSAUntouchedValueAnalysis<br/>Parameter tracking"]
    end
    
    subgraph "7. Final Analysis"
        NoRetAnalysis["CondAwareNoretAnalysis<br/>Detect non-returning"]
        FuncOutput["Function<br/>CFG + metadata"]
    end
    
    Bytes --> Parser
    Parser --> Lifter
    Lifter --> BBLFactory
    
    BBLFactory --> CFGBuilder
    CFGBuilder --> ActionQueue
    ActionQueue --> CP
    CP -->|"Guides"| ActionQueue
    ActionQueue --> SPP
    ActionQueue --> JTA
    JTA -->|"Adds edges"| CFGBuilder
    
    CFGBuilder --> LowUIRCFG
    LowUIRCFG --> Overlap
    Overlap -->|"Conflict"| Rollback
    Rollback --> BBLFactory
    Overlap -->|"Valid"| SSAConvert
    
    SSAConvert --> DomAnalysis
    DomAnalysis --> PhiPlace
    PhiPlace --> VarRename
    VarRename --> StackPromo
    StackPromo --> SSACFG
    
    SSACFG --> SSAConstProp
    SSACFG --> SSAUVA
    SSAConstProp --> NoRetAnalysis
    SSAUVA --> NoRetAnalysis
    
    NoRetAnalysis --> FuncOutput
    LowUIRCFG --> FuncOutput
    SSACFG --> FuncOutput
```

**Diagram: Complete Analysis Pipeline Flow**

This diagram illustrates the complete data flow from raw bytes to the final `Function` object. The pipeline is iterative - constant propagation guides CFG construction by resolving indirect branches, and overlap detection can trigger rollbacks that restart the process. SSA transformation enables more precise analyses that feed back into the non-returning function detection.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-108](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134](), [src/MiddleEnd/SSA/SSALifterFactory.fs:111-393](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:41-262]()

## Integration with CFG Recovery

All analyses integrate with CFG recovery through well-defined interfaces and callbacks. The recovery process maintains an incremental view of the CFG, allowing analyses to guide construction:

### Analysis Integration Points

**1. During CFG Construction**: `ConstantPropagation` is created with the CFG vertices [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:126]() and incrementally updated via `MarkVertexAsPending()` when new vertices are added.

**2. Action Processing**: The `ICFGBuildingStrategy.OnAction()` method processes each action, invoking analyses like `JmpTableAnalysis.Identify()` to recover indirect branches.

**3. Post-Construction**: The `ICFGBuildingStrategy.OnFinish()` callback triggers post-analyses like `SSALifter` and `CondAwareNoretAnalysis` after the action queue is empty.

**4. Cycle Resolution**: The `ICFGBuildingStrategy.OnCyclicDependency()` callback is invoked when cyclic function dependencies are detected, allowing the strategy to choose which function to forcefully finish.

### State Management

The `CFGBuildingContext<'FnCtx, 'GlCtx>` [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-88]() maintains all per-function state:

- `Vertices` - Mapping from `ProgramPoint` to CFG vertices
- `CFG` - The `LowUIRCFG` being constructed
- `CP` - `ConstantPropagation` instance
- `BBLFactory` - Basic block factory
- `ActionQueue` - Queue of pending actions
- `NonReturningStatus` - Current returning status
- `JumpTables` - Discovered jump tables
- `IntraCallTable` - Internal call information
- `UserContext` - User-defined context of type `'FnCtx`

This context is reset via `Reset()` when rebuilding a function, but preserves `NonReturningStatus` to detect changes during iterative refinement.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-229](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-108]()

---

