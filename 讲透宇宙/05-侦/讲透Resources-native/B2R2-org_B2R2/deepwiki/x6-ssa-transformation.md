<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · extra page SSA Transformation · fetched 2026-11-16 -->

# SSA Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs)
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

The SSA (Static Single Assignment) transformation converts B2R2's LowUIR control flow graphs into SSA form, enabling more precise dataflow analysis. This page documents the SSA lifting pipeline, including Phi placement, variable renaming, and stack promotion optimizations. For information about dataflow analyses that operate on LowUIR, see [DataFlow Analysis Framework](#4.3). For SSA-specific analyses like constant propagation, see [Analysis Strategies](#4.3.3).

## Overview

SSA transformation is implemented by the `SSALifterFactory` class, which provides several factory methods to create SSA lifters with different configurations. The transformation takes a `LowUIRCFG` as input and produces an `SSACFG`, performing three main stages:

1. **Initial Conversion**: Lift LowUIR statements to SSA form and compute dominance information
2. **Phi Placement and Renaming**: Insert Phi functions and rename variables to satisfy SSA invariants
3. **Stack Promotion**: Convert memory operations on stack locations to register operations

The transformation is designed to be extensible through callback interfaces that allow custom processing during vertex creation.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:1-425]()

## SSA Transformation Pipeline

The following diagram illustrates the complete SSA transformation pipeline from LowUIR to optimized SSA form:

```mermaid
graph TB
    subgraph "Input"
        LowUIRCFG["LowUIRCFG<br/>(LowUIRBasicBlock vertices)"]
    end
    
    subgraph "Stage 1: Initial Conversion"
        ConvertToSSA["convertToSSA<br/>Lift statements to SSA"]
        LiftStmts["liftStmts<br/>Translate LowUIR.Stmt<br/>to SSA.Stmt"]
        CreateVertices["Create SSABasicBlock<br/>for each vertex"]
        ComputeDom["computeDominatorInfo<br/>Lengauer-Tarjan +<br/>Cooper DF"]
        
        LiftStmts --> CreateVertices
        CreateVertices --> ConvertToSSA
        ConvertToSSA --> ComputeDom
    end
    
    subgraph "Stage 2: Phi Placement & Renaming"
        FindDefVars["findDefVars<br/>Identify all defined<br/>variables"]
        PlacePhis["placePhis<br/>Insert Phi at<br/>dominance frontiers"]
        RenameVars["renameVars<br/>Rename to satisfy<br/>SSA property"]
        
        FindDefVars --> PlacePhis
        PlacePhis --> RenameVars
    end
    
    subgraph "Stage 3: Stack Promotion"
        SSAStackPtrProp["SSAStackPointerPropagation<br/>Analyze stack pointer<br/>values"]
        PromoteStacks["promote<br/>Convert Load/Store<br/>to StackVar"]
        StmtChooser["stmtChooser<br/>Replace memory ops<br/>with register ops"]
        
        SSAStackPtrProp --> StmtChooser
        StmtChooser --> PromoteStacks
    end
    
    subgraph "Output"
        SSACFG["SSACFG<br/>(SSABasicBlock vertices)<br/>with Phi functions"]
    end
    
    LowUIRCFG --> ConvertToSSA
    ComputeDom --> FindDefVars
    RenameVars --> SSAStackPtrProp
    PromoteStacks --> SSACFG
    
    SSAStackPtrProp -.->|"Callback"| ISSAVertexCallback["ISSAVertexCallback<br/>OnVertexCreation"]
```

**SSA Transformation Pipeline Stages**

The pipeline executes in three distinct stages, with an optional second pass after stack promotion to refine the SSA form.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:58-393]()

## Data Structures

SSA transformation relies on several key data structures to manage the conversion process:

| Type | Purpose | Location |
|------|---------|----------|
| `SSAVMap` | Maps LowUIR vertices to SSA vertices | [SSALifterFactory.fs:39]() |
| `AbstractVMap` | Maps abstract call edges to SSA vertices | [SSALifterFactory.fs:47]() |
| `DefSites` | Tracks defining blocks for each variable | [SSALifterFactory.fs:50]() |
| `VarCountMap` | Counters for variable identifiers | [SSALifterFactory.fs:53]() |
| `IDStack` | Stacks of identifiers for renaming | [SSALifterFactory.fs:56]() |
| `SSAVertex` | Vertex type for SSACFG | [SSALifterFactory.fs:36]() |

These structures are created and maintained internally during the transformation and are not exposed to external clients.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:35-56]()

## Initial Conversion to SSA

The `convertToSSA` function performs the initial lifting from LowUIR to SSA form:

```mermaid
graph LR
    subgraph "For each LowUIR edge"
        CheckAbstract{"Is destination<br/>abstract?"}
        HandleCall["Create abstract vertex<br/>getAbsVertex"]
        HandleRegular["Get/create regular vertex<br/>getVertex"]
        AddEdge["Add edge to SSACFG"]
        
        CheckAbstract -->|"Yes"| HandleCall
        CheckAbstract -->|"No"| HandleRegular
        HandleCall --> AddEdge
        HandleRegular --> AddEdge
    end
    
    subgraph "Vertex Creation"
        LiftedInstructions["LiftedInstruction[]<br/>from LowUIRBasicBlock"]
        TranslateStmts["AST.translateStmts<br/>Convert to SSA.Stmt"]
        CreateBlock["SSABasicBlock.CreateRegular<br/>or CreateAbstract"]
        
        LiftedInstructions --> TranslateStmts
        TranslateStmts --> CreateBlock
    end
```

**Initial Conversion Process**

The conversion iterates through all edges in the LowUIR CFG, creating corresponding SSA vertices and edges. Abstract vertices (representing external function calls) are handled specially to preserve call semantics.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:58-133]()

### Statement Translation

LowUIR statements are translated to SSA form through `AST.translateStmts`, which converts expressions and statements to use SSA variable types:

- **RegVar**: Register variables with register ID and name
- **TempVar**: Temporary variables used within instruction boundaries
- **StackVar**: Stack-local variables at specific offsets
- **MemVar**: Memory variable (singleton for memory state)
- **PCVar**: Program counter variable

Each statement is paired with a `ProgramPoint` to track its location in the original program.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:59-90]()

## Dominance Analysis

After initial conversion, dominance information is computed using the Lengauer-Tarjan algorithm with Cooper's dominance frontier computation:

```mermaid
graph TB
    ComputeDom["computeDominatorInfo"]
    
    subgraph "Dominance Computation"
        LT["Lengauer-Tarjan<br/>Compute dominators"]
        CooperDF["Cooper Dominance Frontier<br/>Compute DF sets"]
        
        LT --> CooperDF
    end
    
    subgraph "Store in Vertices"
        ImmDom["v.ImmDominator<br/>Immediate dominator"]
        DomFront["v.DomFrontier<br/>Dominance frontier set"]
    end
    
    ComputeDom --> LT
    CooperDF --> ImmDom
    CooperDF --> DomFront
```

**Dominance Information Storage**

Each `SSAVertex` stores its immediate dominator and dominance frontier, which are essential for Phi placement.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:135-142]()

## Phi Placement

Phi functions are placed at dominance frontiers using the standard SSA construction algorithm:

```mermaid
graph TB
    FindDef["findDefVars<br/>Find all variables with<br/>definitions"]
    
    subgraph "For each variable"
        InitWorkList["Initialize worklist<br/>with defining blocks"]
        ProcessBlock["Process block from<br/>worklist"]
        CheckDF{"Is DF in<br/>phiSites?"}
        CheckTempVar{"Is variable<br/>TempVar at<br/>Position 0?"}
        InsertPhi["PrependPhi<br/>Insert Phi function"]
        AddToWorkList["Add DF to worklist"]
        
        ProcessBlock --> CheckDF
        CheckDF -->|"No"| CheckTempVar
        CheckTempVar -->|"No"| InsertPhi
        InsertPhi --> AddToWorkList
        AddToWorkList --> ProcessBlock
        CheckDF -->|"Yes"| ProcessBlock
        CheckTempVar -->|"Yes"| ProcessBlock
    end
    
    FindDef --> InitWorkList
    InitWorkList --> ProcessBlock
```

**Phi Placement Algorithm**

The algorithm follows the standard dominance frontier-based approach, with a special case for temporary variables: TempVars are only meaningful within instruction boundaries, so Phi functions are not placed at the start of instructions (Position 0).

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:173-209]()

### Global Variable Detection

Before Phi placement, the algorithm identifies "global" variables—those that are used before being defined in a basic block:

```mermaid
graph LR
    subgraph "For each block"
        VarKill["varKill set<br/>(locally defined)"]
        Globals["globals set<br/>(used before def)"]
        
        ScanStmts["Scan statements<br/>in order"]
        UpdateGlobals["updateGlobals<br/>Record uses"]
        UpdateKill["Add definitions<br/>to varKill"]
        
        ScanStmts --> UpdateGlobals
        ScanStmts --> UpdateKill
        UpdateGlobals --> Globals
        UpdateKill --> VarKill
    end
```

**Global Variable Detection**

Variables used in expressions before they are defined locally are marked as global, requiring Phi functions at join points.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:144-186]()

## Variable Renaming

After Phi placement, variables are renamed to satisfy the SSA property (each variable has exactly one definition):

```mermaid
graph TB
    RenameVars["renameVars<br/>Entry point"]
    
    subgraph "Recursive Renaming"
        RenameStmt["renameStmt<br/>Process statement"]
        IntroduceDef["introduceDef<br/>Create new identifier<br/>and push on stack"]
        RenameExpr["renameExpr<br/>Replace var uses<br/>with current identifier"]
        RenamePhi["renamePhi<br/>Fill Phi arguments<br/>from predecessors"]
        PopStack["popStack<br/>Restore identifier<br/>after processing children"]
    end
    
    subgraph "Dominator Tree Walk"
        ProcessNode["Process current node"]
        VisitSuccs["Visit successors<br/>for Phi args"]
        VisitChildren["Visit dominated<br/>children"]
    end
    
    RenameVars --> ProcessNode
    ProcessNode --> RenameStmt
    RenameStmt --> RenameExpr
    RenameStmt --> IntroduceDef
    ProcessNode --> VisitSuccs
    VisitSuccs --> RenamePhi
    ProcessNode --> VisitChildren
    VisitChildren --> ProcessNode
    VisitChildren --> PopStack
```

**Variable Renaming Algorithm**

The algorithm walks the dominator tree, maintaining a stack of identifiers for each variable. When a definition is encountered, a new identifier is allocated and pushed. When a use is encountered, it is replaced with the top identifier on the stack.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:211-321]()

### Renaming Process Details

The renaming process handles different expression types:

| Expression Type | Renaming Action |
|-----------------|-----------------|
| `Var v` | Replace identifier with stack top |
| `Load(v, _, e)` | Rename both memory var and address expr |
| `Store(v, _, a, e)` | Rename memory var, address, and source expr |
| `BinOp/UnOp/RelOp` | Recursively rename operands |
| `Ite(c, _, t, f)` | Rename condition, true, and false branches |
| `Cast/Extract` | Rename inner expression |

For Phi functions, the renaming fills in the argument array using the identifier from the corresponding predecessor block.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:211-311]()

## Stack Promotion

Stack promotion converts memory operations on stack locations to register operations, enabling better optimization:

```mermaid
graph TB
    Promote["promote<br/>Entry point"]
    
    subgraph "Stack Pointer Analysis"
        SPProp["SSAStackPointerPropagation<br/>Compute stack pointer<br/>values"]
        ComputeState["dfa.Compute<br/>Run dataflow analysis"]
    end
    
    subgraph "For each vertex"
        Callback["callback.OnVertexCreation<br/>Custom processing"]
        StmtChooser["stmtChooser<br/>Transform statements"]
        UpdateStmts["UpdateStatements<br/>Replace with new stmts"]
    end
    
    subgraph "Statement Transformation"
        CheckStore{"Def(MemVar,<br/>Store(...))?"}
        EvalAddr["state.EvalExpr<br/>Evaluate address"]
        CheckConstSP{"ConstSP<br/>address?"}
        MemStore["memStore<br/>Convert to<br/>StackVar def"]
        CheckLoad{"Load in<br/>expression?"}
        ReplaceLoad["replaceLoad<br/>Replace with<br/>StackVar use"]
        
        CheckStore -->|"Yes"| EvalAddr
        EvalAddr --> CheckConstSP
        CheckConstSP -->|"Yes"| MemStore
        CheckLoad -->|"Yes"| ReplaceLoad
    end
    
    Promote --> SPProp
    SPProp --> ComputeState
    ComputeState --> Callback
    ComputeState --> StmtChooser
    StmtChooser --> CheckStore
    StmtChooser --> CheckLoad
    StmtChooser --> UpdateStmts
```

**Stack Promotion Transformation**

Stack promotion identifies memory operations with constant stack offsets and converts them to StackVar operations. This requires stack pointer analysis to determine which addresses are on the stack.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:329-393]()

### Stack Promotion Implementation

The transformation works by:

1. Running `SSAStackPointerPropagation` to compute stack pointer values at each program point
2. For each statement, evaluating addresses to determine if they are constant stack offsets
3. Converting `Store` operations to `StackVar` definitions when the address is a constant stack offset
4. Converting `Load` operations to `StackVar` uses when the address is a constant stack offset

The offset is computed relative to `Constants.InitialStackPointer`, and the resulting `StackVar` includes both the register type and the stack offset.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:329-381]()

## SSA Lifter Factory API

The `SSALifterFactory` provides multiple factory methods for creating SSA lifters:

```mermaid
graph TB
    subgraph "Factory Methods"
        Create1["Create(hdl)<br/>Basic lifter"]
        Create2["Create(hdl, stmtProcessor)<br/>With statement processor"]
        Create3["Create(hdl, callback)<br/>With vertex callback"]
        Create4["Create(hdl, stmtProcessor, callback)<br/>Full customization"]
    end
    
    subgraph "Components"
        BinHandle["BinHandle<br/>Binary file interface"]
        StmtProcessor["IStmtPostProcessor<br/>Custom stmt processing"]
        Callback["ISSAVertexCallback<br/>Vertex creation hook"]
    end
    
    subgraph "Implementation"
        CreateImpl["SSALifterFactory.create<br/>Internal implementation"]
        ISSALiftable["ISSALiftable<br/>Lift method"]
    end
    
    Create1 --> CreateImpl
    Create2 --> CreateImpl
    Create3 --> CreateImpl
    Create4 --> CreateImpl
    
    BinHandle --> CreateImpl
    StmtProcessor --> CreateImpl
    Callback --> CreateImpl
    
    CreateImpl --> ISSALiftable
```

**SSA Lifter Factory Methods**

The factory supports four configurations, allowing customization of statement processing and vertex creation through callback interfaces.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:395-425]()

### Callback Interface

The `ISSAVertexCallback` interface allows custom processing during vertex creation:

```fsharp
type ISSAVertexCallback =
  abstract OnVertexCreation:
      SSACFG
    * SSASparseDataFlow.State<StackPointerDomain.Lattice>
    * IVertex<SSABasicBlock>
    -> unit
```

This callback receives the current SSACFG, the stack pointer propagation state, and the newly created vertex. It is invoked during the stack promotion phase, allowing analyses to extract information about stack frames and local variables.

**Sources**: [src/MiddleEnd/SSA/ISSAVertexCallback.fs:1-42]()

## Integration with Dataflow Analysis

SSA transformation enables a suite of SSA-specific dataflow analyses that operate on the transformed CFG:

```mermaid
graph TB
    subgraph "SSA CFG"
        SSACFG["SSACFG<br/>(SSABasicBlock vertices)"]
    end
    
    subgraph "SSA Dataflow Analyses"
        SSAConst["SSAConstantPropagation<br/>Sparse conditional<br/>constant propagation"]
        SSAStackPtr["SSAStackPointerPropagation<br/>Track stack pointer<br/>through Phis"]
        SSAUntouched["SSAUntouchedValueAnalysis<br/>Identify untouched<br/>parameters"]
    end
    
    subgraph "Dataflow Framework"
        SSASparse["SSASparseDataFlow<br/>Sparse analysis framework"]
        State["State<L><br/>Analysis state with<br/>variable values"]
        IScheme["IScheme<L><br/>Transfer functions"]
        ILattice["ILattice<L><br/>Lattice operations"]
    end
    
    SSACFG --> SSAConst
    SSACFG --> SSAStackPtr
    SSACFG --> SSAUntouched
    
    SSAConst --> SSASparse
    SSAStackPtr --> SSASparse
    SSAUntouched --> SSASparse
    
    SSASparse --> State
    SSASparse --> IScheme
    SSASparse --> ILattice
```

**SSA Dataflow Analysis Architecture**

Each SSA analysis implements `IDataFlowComputable` and uses the `SSASparseDataFlow` framework, which provides sparse analysis with efficient handling of Phi functions.

**Sources**: 
- [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:1-128]()
- [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs:1-119]()
- [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs:1-121]()

### SSA Constant Propagation

`SSAConstantPropagation` performs sparse conditional constant propagation on SSA form:

| Feature | Description |
|---------|-------------|
| **Lattice** | `ConstantDomain.Lattice` (Undef < Const < NotAConst) |
| **Evaluation** | Evaluates expressions using SSA variable values |
| **Phi Handling** | Joins values from executed predecessors only |
| **Conditional** | Tracks executable edges based on branch conditions |

The analysis initializes the stack pointer to `Constants.InitialStackPointer` and propagates constant values through the SSA graph, handling Phi functions by joining only the values from executed predecessors.

**Sources**: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:35-128]()

### SSA Stack Pointer Propagation

`SSAStackPointerPropagation` tracks stack pointer values through SSA form, enabling stack frame size calculation and stack variable identification:

- Initializes stack pointer to `InitialStackPointer`
- Propagates through arithmetic operations (ADD, SUB, AND)
- Handles frame pointers for architectures that use them
- Used during stack promotion to identify stack-relative addresses

The analysis is essential for the stack promotion optimization and for computing frame distances at call sites.

**Sources**: [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs:35-119]()

## Usage in CFG Recovery

SSA transformation is integrated into the CFG recovery system through the `SSALifter` strategy:

```mermaid
graph LR
    subgraph "CFG Recovery Strategy"
        SSALifterStrat["SSALifter<br/>ICFGAnalysis"]
        Unwrap["Unwrap<br/>Return SSACFG factory"]
    end
    
    subgraph "SSA Lifter Creation"
        CreateCallback["createCallback<br/>Frame distance<br/>computation"]
        SSALifterFactory["SSALifterFactory.Create<br/>with callback"]
        Lift["ssaLifter.Lift<br/>Transform CFG"]
    end
    
    subgraph "Context"
        CFGBuildingContext["CFGBuildingContext<br/>Function context"]
        IntraCallTable["IntraCallTable<br/>Call site info"]
        LowUIRCFG["LowUIRCFG<br/>Input CFG"]
    end
    
    SSALifterStrat --> Unwrap
    Unwrap --> CreateCallback
    CreateCallback --> SSALifterFactory
    SSALifterFactory --> Lift
    
    CFGBuildingContext --> CreateCallback
    CFGBuildingContext --> LowUIRCFG
    IntraCallTable --> CreateCallback
```

**SSA Lifter Strategy Integration**

The `SSALifter` strategy creates a callback that computes frame distances at call sites by analyzing stack pointer values at abstract vertices.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:1-92]()

### Frame Distance Computation

The callback computes frame distances (stack frame sizes) at each call site:

1. For each abstract vertex (external function call), find the last SSA definition of the stack pointer
2. Evaluate the stack pointer value using the SSA stack pointer propagation state
3. If the value is a constant, compute the offset from `InitialStackPointer`
4. Record the frame distance in the `IntraCallTable` for the call site

This information is used for accurate analysis of stack-based parameters and local variables.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:38-76]()

## Usage in Other Analyses

Several analyses use SSA CFGs to improve precision:

### Condition-Aware NoRet Analysis

`CondAwareNoretAnalysis` can operate on either LowUIR or SSA CFGs to identify non-returning functions:

- Uses `collectConditionalNoRetCallsFromSSACFG` to find conditionally non-returning calls
- Evaluates function parameters using `SSAConstantPropagation` and `SSAUntouchedValueAnalysis`
- Determines if parameters passed to callees are non-zero or untouched
- More precise than LowUIR-based analysis due to SSA properties

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:178-261]()

### Jump Table Analysis

`JmpTableAnalysis` uses SSA form for more precise jump table detection:

- Creates an `SSACFG` using the optional `ssaLifter` parameter
- Performs symbolic expression expansion using SSA definitions
- Uses `SSAConstantPropagation` to evaluate jump table expressions
- Expands Phi functions by checking if all incoming values are the same constant

The SSA-based approach is more precise than LowUIR-based analysis because it can follow definition chains through Phi functions.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:287-341]()

## Two-Pass Transformation

The SSA lifter performs the transformation in two passes:

1. **First Pass**: Initial conversion, Phi placement, renaming
2. **Stack Promotion**: Convert memory operations to register operations
3. **Second Pass**: Re-run Phi placement and renaming to handle new StackVars

The second pass is necessary because stack promotion introduces new variable kinds (`StackVar`) that may require additional Phi functions at join points. This ensures the final SSA form correctly handles stack variables.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:382-393]()

### UpdatePPoints

After each major transformation step, the lifter calls `UpdatePPoints()` to ensure program points are correctly maintained:

```fsharp
ssaCFG.IterVertex(fun v -> v.VData.Internals.UpdatePPoints())
```

This updates the program point information for all statements in each basic block, ensuring that subsequent analyses have accurate location information.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:389-392]()

---

