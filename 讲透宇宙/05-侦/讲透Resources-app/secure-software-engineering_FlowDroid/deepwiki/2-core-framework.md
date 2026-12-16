<!-- source: DeepWiki mcp.deepwiki.com · repo secure-software-engineering/FlowDroid · page 2 Core Framework · fetched 2026-11-16 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java](soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java)
- [soot-infoflow/src/soot/jimple/infoflow/BackwardsInfoflow.java](soot-infoflow/src/soot/jimple/infoflow/BackwardsInfoflow.java)
- [soot-infoflow/src/soot/jimple/infoflow/Infoflow.java](soot-infoflow/src/soot/jimple/infoflow/Infoflow.java)
- [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java](soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java)
- [soot-infoflow/src/soot/jimple/infoflow/data/accessPaths/IAccessPathReductionStrategy.java](soot-infoflow/src/soot/jimple/infoflow/data/accessPaths/IAccessPathReductionStrategy.java)
- [soot-infoflow/src/soot/jimple/infoflow/data/accessPaths/SameFieldReductionStrategy.java](soot-infoflow/src/soot/jimple/infoflow/data/accessPaths/SameFieldReductionStrategy.java)
- [soot-infoflow/src/soot/jimple/infoflow/data/accessPaths/This0ReductionStrategy.java](soot-infoflow/src/soot/jimple/infoflow/data/accessPaths/This0ReductionStrategy.java)
- [soot-infoflow/src/soot/jimple/infoflow/solver/fastSolver/IFDSSolver.java](soot-infoflow/src/soot/jimple/infoflow/solver/fastSolver/IFDSSolver.java)
- [soot-infoflow/src/soot/jimple/infoflow/solver/gcSolver/fpc/IFDSSolver.java](soot-infoflow/src/soot/jimple/infoflow/solver/gcSolver/fpc/IFDSSolver.java)

</details>



The Core Framework forms the foundation of FlowDroid's static taint analysis capabilities. This module contains the primary analysis engine that orchestrates IFDS-based data flow tracking, manages configuration options, and coordinates the propagation of taint abstractions through the program. The core framework is language-agnostic and handles both Java applications and Android-specific features (for Android-specific components, see [5](#5)).

**Scope**: This page covers the architecture and key components of the core analysis engine. For detailed information on:
- Configuration options and the analysis lifecycle, see [2.1](#2.1)
- IFDS problem formulation and flow functions, see [2.2](#2.2)  
- Taint abstraction representation, see [2.3](#2.3)
- Path reconstruction algorithms, see [2.4](#2.4)
- Source and sink definitions, see [2.5](#2.5)

## Architecture Overview

The core framework is built around three fundamental layers: the analysis orchestration layer, the IFDS solver layer, and the data representation layer.

### Core Class Hierarchy

```mermaid
classDiagram
    class IInfoflow {
        <<interface>>
        +computeInfoflow()
        +setConfig()
        +setTaintWrapper()
    }
    
    class AbstractInfoflow {
        -InfoflowManager manager
        -InfoflowConfiguration config
        -ITaintPropagationWrapper taintWrapper
        -BiDirICFGFactory icfgFactory
        -IPathBuilderFactory pathBuilderFactory
        +constructCallgraph()
        +runAnalysis()
        +runTaintAnalysis()
    }
    
    class Infoflow {
        +initializeInfoflowManager()
        +createAliasAnalysis()
        +createInfoflowProblem()
    }
    
    class BackwardsInfoflow {
        +initializeInfoflowManager()
        +createInfoflowProblem()
    }
    
    class InfoflowManager {
        -IInfoflowCFG icfg
        -ISourceSinkManager sourceSinkManager
        -ITaintPropagationWrapper taintWrapper
        -Aliasing aliasing
        +getICFG()
        +getSourceSinkManager()
    }
    
    class InfoflowConfiguration {
        +CallgraphAlgorithm
        +AliasingAlgorithm
        +DataFlowSolver
        +PathConfiguration
        +SolverConfiguration
    }
    
    IInfoflow <|.. AbstractInfoflow
    AbstractInfoflow <|-- Infoflow
    AbstractInfoflow <|-- BackwardsInfoflow
    AbstractInfoflow --> InfoflowManager
    AbstractInfoflow --> InfoflowConfiguration
    InfoflowManager --> IInfoflowCFG
    InfoflowManager --> ISourceSinkManager
```

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:167-167](), [soot-infoflow/src/soot/jimple/infoflow/Infoflow.java:48-48](), [soot-infoflow/src/soot/jimple/infoflow/BackwardsInfoflow.java:30-30](), [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java:15-15]()

The `AbstractInfoflow` class serves as the template method pattern implementation that defines the overall analysis workflow. It manages the lifecycle from Soot initialization through callgraph construction, taint analysis, and result generation. Concrete subclasses like `Infoflow` (forward analysis) and `BackwardsInfoflow` (backward analysis) customize specific aspects of the analysis by overriding factory methods.

### Analysis Orchestration Flow

```mermaid
graph TB
    EntryPoint["computeInfoflow()"]
    InitSoot["initializeSoot()"]
    CreateDummy["entryPointCreator.createDummyMain()"]
    RunAnalysis["runAnalysis()"]
    
    ConstructCG["constructCallgraph()"]
    EliminateCode["eliminateDeadCode()"]
    BuildICFG["icfgFactory.buildBiDirICFG()"]
    RunTaint["runTaintAnalysis()"]
    
    InitManager["initializeInfoflowManager()"]
    CreateProblem["createInfoflowProblem()"]
    CreateSolver["createDataFlowSolver()"]
    SolverRun["solver.solve()"]
    PathBuild["pathBuilder.computeTaintPaths()"]
    
    EntryPoint --> InitSoot
    InitSoot --> CreateDummy
    CreateDummy --> RunAnalysis
    
    RunAnalysis --> ConstructCG
    ConstructCG --> EliminateCode
    EliminateCode --> BuildICFG
    BuildICFG --> RunTaint
    
    RunTaint --> InitManager
    InitManager --> CreateProblem
    CreateProblem --> CreateSolver
    CreateSolver --> SolverRun
    SolverRun --> PathBuild
    PathBuild --> Results["InfoflowResults"]
```

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:801-820](), [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:873-961](), [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:1009-1192]()

## Analysis Lifecycle

The core framework follows a well-defined sequence of phases:

### Phase 1: Initialization

| Step | Method | Purpose |
|------|--------|---------|
| Soot Setup | `initializeSoot()` | Configures Soot options, sets classpaths, loads application classes |
| Entry Point Creation | `entryPointCreator.createDummyMain()` | Generates synthetic main method for programs without explicit entry points |
| Scene Configuration | `Scene.v().setEntryPoints()` | Registers entry points with Soot |

The initialization phase prepares the analysis environment. For Android applications, this includes parsing the manifest and discovering callbacks (see [5](#5)).

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:326-447](), [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:801-820]()

### Phase 2: Callgraph Construction

```mermaid
graph LR
    PreProcessor["PreAnalysisHandler.onBeforeCallgraphConstruction()"]
    PatchLibs["LibraryClassPatcher.patchLibraries()"]
    PatchCode["patchCode()"]
    BuildCG["PackManager cg pack"]
    PostProcessor["PreAnalysisHandler.onAfterCallgraphConstruction()"]
    
    PreProcessor --> PatchCode
    PatchCode --> PatchLibs
    PatchLibs --> BuildCG
    BuildCG --> PostProcessor
```

The callgraph construction phase builds the interprocedural control flow structure using algorithms configured via `InfoflowConfiguration.CallgraphAlgorithm`:

| Algorithm | Description | Configuration |
|-----------|-------------|---------------|
| `SPARK` | Subset-based points-to analysis | Default for most analyses |
| `CHA` | Class Hierarchy Analysis | Fast but imprecise |
| `RTA` | Rapid Type Analysis | Balance of speed and precision |
| `VTA` | Variable Type Analysis | More precise than RTA |
| `GEOM` | Geometric points-to analysis | Most precise, slower |
| `OnDemand` | On-demand callgraph construction | For incremental analysis |

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:495-543](), [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java:72-74]()

### Phase 3: Code Optimization

Before taint analysis begins, the framework optionally performs code elimination to improve performance:

```mermaid
graph LR
    Check{"config.getCodeEliminationMode()"}
    PropConst["InterproceduralConstantValuePropagator"]
    DeadCode["DeadCodeEliminator"]
    SideEffect["Remove side-effect-free code"]
    Continue["Continue to taint analysis"]
    
    Check -->|PropagateConstants| PropConst
    Check -->|RemoveSideEffectFreeCode| PropConst
    Check -->|NoCodeElimination| Continue
    PropConst --> DeadCode
    DeadCode --> SideEffect
    SideEffect --> Continue
```

The `CodeEliminationMode` enum defines three strategies:
- `NoCodeElimination`: Skip optimization
- `PropagateConstants`: Perform constant propagation and remove unreachable code
- `RemoveSideEffectFreeCode`: Additionally remove code that cannot influence taint analysis results

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:910-921](), [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java:103-119]()

### Phase 4: ICFG Construction

```mermaid
graph TB
    Factory["BiDirICFGFactory"]
    BuildCall["buildBiDirICFG()"]
    ICFG["IInfoflowCFG"]
    
    CallGraph["Soot CallGraph"]
    UnitGraph["Soot UnitGraph per method"]
    
    Factory --> BuildCall
    BuildCall --> ICFG
    CallGraph --> ICFG
    UnitGraph --> ICFG
    
    ICFG --> GetSuccs["getSuccsOf(unit)"]
    ICFG --> GetCallees["getCalleesOfCallAt(unit)"]
    ICFG --> GetReturnSites["getReturnSitesOfCallAt(unit)"]
```

The ICFG (Interprocedural Control Flow Graph) bridges intraprocedural control flow (unit graphs within methods) with interprocedural control flow (callgraph edges). The `BiDirICFGFactory` creates both forward and backward CFG views.

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:926-927]()

### Phase 5: Taint Propagation

The taint propagation phase is the core of the analysis. It uses an IFDS (Interprocedural Finite Distributive Subset) solver to track how taint flows through the program.

#### Solver Initialization

```mermaid
graph TB
    InitManager["initializeInfoflowManager()"]
    Manager["InfoflowManager"]
    
    CreateProblem["createInfoflowProblem()"]
    Problem["InfoflowProblem / BackwardsInfoflowProblem"]
    
    CreateAlias["createAliasAnalysis()"]
    Aliasing["IAliasingStrategy"]
    
    CreateSolver["createDataFlowSolver()"]
    Solver["IInfoflowSolver"]
    
    InitManager --> Manager
    Manager --> CreateProblem
    CreateProblem --> Problem
    Manager --> CreateAlias
    CreateAlias --> Aliasing
    Problem --> CreateSolver
    CreateSolver --> Solver
    
    Solver --> Solve["solver.solve()"]
    Solve --> PropResults["TaintPropagationResults"]
```

The `InfoflowManager` serves as a coordination hub, providing access to:
- The ICFG for control flow queries
- The source/sink manager for identifying sources and sinks
- The taint wrapper for handling library methods
- The aliasing strategy for alias analysis

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:1009-1192](), [soot-infoflow/src/soot/jimple/infoflow/Infoflow.java:92-95]()

#### IFDS Solver Variants

The framework supports multiple solver implementations configured via `InfoflowConfiguration.DataFlowSolver`:

| Solver | Class | Characteristics |
|--------|-------|-----------------|
| `ContextFlowSensitive` | `InfoflowSolver` | Standard IFDS solver, flow and context-sensitive |
| `SparseContextFlowSensitive` | `SparseInfoflowSolver` | Optimized sparse propagation |
| `GarbageCollecting` | `gcSolver.IFDSSolver` | Garbage collection to reduce memory |
| `FlowInsensitive` | Special configuration | Context-sensitive but flow-insensitive |

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java:124-149](), [soot-infoflow/src/soot/jimple/infoflow/solver/fastSolver/IFDSSolver.java:67-68](), [soot-infoflow/src/soot/jimple/infoflow/solver/gcSolver/fpc/IFDSSolver.java:72-73]()

#### Solver Execution

The IFDS solver operates on path edges `<d1, n, d2>` representing that abstraction `d2` is reachable at statement `n` via abstraction `d1` at the method's start:

```mermaid
graph TB
    Seeds["initialSeeds Map&lt;N, Set&lt;D&gt;&gt;"]
    SubmitSeeds["submitInitialSeeds()"]
    
    Executor["InterruptableExecutor"]
    WorkQueue["PathEdge&lt;N,D&gt; work queue"]
    
    ProcessTask["PathEdgeProcessingTask"]
    
    CheckType{"Statement type?"}
    ProcessCall["processCall()"]
    ProcessNormal["processNormalFlow()"]
    ProcessExit["processExit()"]
    
    Seeds --> SubmitSeeds
    SubmitSeeds --> WorkQueue
    WorkQueue --> Executor
    Executor --> ProcessTask
    ProcessTask --> CheckType
    CheckType -->|Call statement| ProcessCall
    CheckType -->|Normal statement| ProcessNormal
    CheckType -->|Exit statement| ProcessExit
    
    ProcessCall --> Propagate["propagate() new edges"]
    ProcessNormal --> Propagate
    ProcessExit --> Propagate
    Propagate --> WorkQueue
```

For each path edge, the solver:
1. Determines the statement type (call, normal, or exit)
2. Computes the appropriate flow function
3. Generates successor abstractions
4. Schedules new path edges for processing

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/solver/fastSolver/IFDSSolver.java:213-220](), [soot-infoflow/src/soot/jimple/infoflow/solver/fastSolver/IFDSSolver.java:730-753](), [soot-infoflow/src/soot/jimple/infoflow/solver/fastSolver/IFDSSolver.java:296-362](), [soot-infoflow/src/soot/jimple/infoflow/solver/fastSolver/IFDSSolver.java:452-541](), [soot-infoflow/src/soot/jimple/infoflow/solver/fastSolver/IFDSSolver.java:565-587]()

### Phase 6: Path Reconstruction

After the solver completes, the framework reconstructs concrete paths from sources to sinks:

```mermaid
graph LR
    Results["TaintPropagationResults"]
    Factory["IPathBuilderFactory"]
    Builder["IAbstractionPathBuilder"]
    
    Batch["Process abstractions in batches"]
    Trace["Trace paths backwards"]
    Reconstruct["Build path from source to sink"]
    
    Results --> Factory
    Factory --> Builder
    Builder --> Batch
    Batch --> Trace
    Trace --> Reconstruct
    Reconstruct --> InfoflowResults["InfoflowResults"]
```

The path building algorithm is configurable via `InfoflowConfiguration.PathConfiguration.PathBuildingAlgorithm`:
- `ContextSensitive`: Precise context-sensitive reconstruction
- `ContextInsensitive`: Faster but less precise
- `Recursive`: Simple recursive algorithm
- `ContextInsensitiveSourceFinder`: Only finds source-sink connections, no paths

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:1151-1186](), [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java:260-286]()

## Core Components

### InfoflowConfiguration

The `InfoflowConfiguration` class centralizes all configuration options. Key configuration categories include:

```mermaid
graph TB
    Config["InfoflowConfiguration"]
    
    CG["CallgraphAlgorithm"]
    Alias["AliasingAlgorithm"]
    Solver["DataFlowSolver"]
    Path["PathConfiguration"]
    SSConfig["SourceSinkConfiguration"]
    SolverConfig["SolverConfiguration"]
    APConfig["AccessPathConfiguration"]
    
    Config --> CG
    Config --> Alias
    Config --> Solver
    Config --> Path
    Config --> SSConfig
    Config --> SolverConfig
    Config --> APConfig
    
    Path --> PathMode["PathReconstructionMode"]
    Path --> PathAlgo["PathBuildingAlgorithm"]
    Path --> MaxPath["maxPathLength"]
    
    SolverConfig --> MaxJoin["maxJoinPointAbstractions"]
    SolverConfig --> MaxCallees["maxCalleesPerCallSite"]
    
    APConfig --> APLength["accessPathLength"]
    APConfig --> UseRecursion["useRecursiveAccessPaths"]
```

**Configuration Enums**:
- `SootIntegrationMode`: How to initialize Soot (create new instance, use existing)
- `CallgraphAlgorithm`: CHA, SPARK, GEOM, OnDemand, etc.
- `AliasingAlgorithm`: FlowSensitive, PtsBased, None, Lazy
- `CodeEliminationMode`: NoCodeElimination, PropagateConstants, RemoveSideEffectFreeCode
- `DataFlowSolver`: ContextFlowSensitive, SparseContextFlowSensitive, GarbageCollecting
- `PathReconstructionMode`: NoPaths, Fast, Precise
- `StaticFieldTrackingMode`: ContextFlowSensitive, ContextFlowInsensitive, None

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java:15-15](), [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java:24-309]()

### InfoflowManager

The `InfoflowManager` acts as a coordination hub during analysis:

| Component | Field | Purpose |
|-----------|-------|---------|
| ICFG | `icfg` | Provides interprocedural control flow queries |
| Source/Sink Manager | `sourceSinkManager` | Identifies sources and sinks during analysis |
| Taint Wrapper | `taintWrapper` | Models library methods without source code |
| Aliasing | `aliasing` | Handles alias queries during propagation |
| Hierarchy | `hierarchy` | Type hierarchy for type checking |
| Main Solver | `mainSolver` | Reference to the forward analysis solver |

The manager is initialized via the factory method `initializeInfoflowManager()` which is overridden by subclasses to customize the manager for different analysis modes (forward, backward, Android-specific).

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/Infoflow.java:92-95](), [soot-infoflow/src/soot/jimple/infoflow/BackwardsInfoflow.java:85-89]()

### Data Flow Direction Support

The framework supports both forward and backward taint analysis:

```mermaid
graph LR
    AbstractInfoflow["AbstractInfoflow"]
    
    Infoflow["Infoflow<br/>(Forward)"]
    BackwardsInfoflow["BackwardsInfoflow<br/>(Backward)"]
    
    AbstractInfoflow --> Infoflow
    AbstractInfoflow --> BackwardsInfoflow
    
    Infoflow --> InfoflowProblem["InfoflowProblem<br/>Forward IFDS"]
    BackwardsInfoflow --> BackwardsProblem["BackwardsInfoflowProblem<br/>Backward IFDS"]
    
    InfoflowProblem --> ForwardCFG["IInfoflowCFG<br/>Forward edges"]
    BackwardsProblem --> BackwardCFG["BackwardsInfoflowCFG<br/>Reversed edges"]
```

In forward analysis, taints propagate from sources to sinks. In backward analysis (used by `BackwardsInfoflow`), the analysis starts at sinks and propagates backward to find sources. The backward analysis uses:
- `BackwardsInfoflowCFG`: Reverses the ICFG edge directions
- `BackwardsInfoflowProblem`: Adapts flow functions for backward propagation
- `BackwardNativeCallHandler`: Handles native calls in reverse

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/BackwardsInfoflow.java:30-125](), [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java:170-180]()

### Extensibility Points

The core framework provides several extension mechanisms:

| Extension Point | Interface/Class | Purpose |
|----------------|-----------------|---------|
| Pre-processors | `PreAnalysisHandler` | Execute code before/after callgraph construction |
| Post-processors | `PostAnalysisHandler` | Execute code after analysis completion |
| Taint Wrappers | `ITaintPropagationWrapper` | Model library methods without source code |
| Path Builders | `IPathBuilderFactory` | Customize path reconstruction algorithm |
| Memory Managers | `IMemoryManagerFactory` | Control memory consumption during analysis |
| Rule Managers | `IPropagationRuleManagerFactory` | Customize taint propagation rules |
| Native Call Handlers | `INativeCallHandler` | Handle native method calls |

These extension points are registered via setter methods on `AbstractInfoflow`:
- `addPreprocessor()` / `addPostProcessor()`
- `setTaintWrapper()`
- `setPathBuilderFactory()`
- `setMemoryManagerFactory()`
- `setNativeCallHandler()`

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:271-278](), [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:256-268](), [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:488-490](), [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:796-798]()

## Summary

The Core Framework provides the foundational infrastructure for FlowDroid's taint analysis:

1. **Orchestration**: `AbstractInfoflow` and its subclasses manage the analysis lifecycle from initialization through result generation
2. **Configuration**: `InfoflowConfiguration` centralizes all algorithmic choices and parameters
3. **IFDS Solving**: Multiple solver implementations provide trade-offs between precision, performance, and memory consumption
4. **Extensibility**: Well-defined extension points allow customization without modifying core logic

The framework is designed to be reusable across different analysis scenarios (Java vs. Android, forward vs. backward) while maintaining a consistent API and analysis pipeline.

For deeper understanding of specific components:
- Analysis execution details: [2.1](#2.1)
- IFDS problem formulation: [2.2](#2.2)
- Taint abstraction model: [2.3](#2.3)
- Path reconstruction: [2.4](#2.4)
- Source/sink identification: [2.5](#2.5)

**Sources**: [soot-infoflow/src/soot/jimple/infoflow/AbstractInfoflow.java:167-167](), [soot-infoflow/src/soot/jimple/infoflow/Infoflow.java:48-48](), [soot-infoflow/src/soot/jimple/infoflow/InfoflowConfiguration.java:15-15](), [soot-infoflow/src/soot/jimple/infoflow/solver/fastSolver/IFDSSolver.java:67-68]()

---

