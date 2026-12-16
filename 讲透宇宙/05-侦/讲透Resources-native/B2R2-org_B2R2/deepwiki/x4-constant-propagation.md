<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · extra page Constant Propagation · fetched 2026-11-16 -->

# Constant Propagation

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

This document describes the constant propagation analysis system in B2R2, which tracks constant values through control flow graphs to enable indirect jump resolution, jump table detection, and other program analyses. Constant propagation operates on both LowUIR and SSA forms of the intermediate representation.

For information about the broader dataflow analysis framework, see [DataFlow Analysis Framework](#4.3). For SSA transformation, see [SSA Transformation](#4.3.2). For applications of constant propagation in jump table detection, see [Analysis Strategies](#4.3.3).

## Overview

Constant propagation is a sparse dataflow analysis that tracks constant values of variables and expressions throughout a function's control flow graph. B2R2 implements two variants:

1. **`ConstantPropagation`** - Operates on `LowUIRCFG`, using `VarPoint` as the analysis unit
2. **`SSAConstantPropagation`** - Operates on `SSACFG`, using `SSAVarPoint` with explicit variable versioning

Both implementations use the `ConstantDomain` abstract lattice to represent constant values, with three states: `Undef` (bottom), `Const` (constant value), and `NotAConst` (top). The analysis is **sparse**, meaning it only tracks variables that are actually defined, and **conditional**, meaning it respects control flow feasibility when computing values at Phi nodes.

**Key Applications:**
- Resolving indirect jumps during CFG recovery
- Detecting jump table patterns for switch statement analysis
- Supporting conditional non-returning function analysis
- Enabling stack pointer propagation and stack variable identification

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:1-164](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:1-128]()

## System Architecture

### Component Relationships

```mermaid
graph TB
    subgraph "Abstract Domains"
        ConstantDomain["ConstantDomain<br/>Undef | Const bv | NotAConst"]
        StackPointerDomain["StackPointerDomain<br/>For address computation"]
    end
    
    subgraph "LowUIR Analysis"
        CP["ConstantPropagation<br/>hdl, vertices"]
        CPState["ConstantPropagationState<br/>extends LowUIRSparseDataFlow.State"]
        CPScheme["IScheme implementation<br/>EvalExpr"]
        
        CP --> CPState
        CP --> CPScheme
        CPState --> ConstantDomain
        CPScheme --> CPState
    end
    
    subgraph "SSA Analysis"
        SSACP["SSAConstantPropagation<br/>hdl"]
        SSACPState["State<ConstantDomain.Lattice><br/>extends SSASparseDataFlow.State"]
        SSACPScheme["IScheme implementation<br/>Transfer, EvalExpr"]
        
        SSACP --> SSACPState
        SSACP --> SSACPScheme
        SSACPState --> ConstantDomain
        SSACPScheme --> SSACPState
    end
    
    subgraph "Dataflow Framework"
        LowUIRSDF["LowUIRSparseDataFlow<br/>compute function"]
        SSASDF["SSASparseDataFlow<br/>compute function"]
        IDataFlowComputable["IDataFlowComputable<br/>interface"]
        
        CP -.->|implements| IDataFlowComputable
        SSACP -.->|implements| IDataFlowComputable
        LowUIRSDF --> CPState
        SSASDF --> SSACPState
    end
    
    subgraph "Clients"
        CFGRecovery["CFGRecovery Strategy<br/>Resolves indirect jumps"]
        JmpTableAnalysis["JmpTableAnalysis<br/>Detects jump tables"]
        CondAwareNoret["CondAwareNoretAnalysis<br/>Tracks function arguments"]
        SSALifter["SSALifterFactory<br/>Stack promotion"]
    end
    
    CFGRecovery --> CP
    JmpTableAnalysis --> CP
    JmpTableAnalysis --> SSACP
    CondAwareNoret --> SSACP
    SSALifter --> SSACP
    
    CPState --> StackPointerDomain
```

**Diagram: Constant Propagation Architecture** - Shows the relationship between constant propagation implementations, abstract domains, the dataflow framework, and client analyses.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:35-128](), [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj:1-44]()

### Analysis Interface

Both constant propagation variants implement the `IDataFlowComputable` interface:

```mermaid
graph LR
    subgraph "IDataFlowComputable Interface"
        Interface["IDataFlowComputable<br/>&lt;VarPointType, LatticeType,<br/>StateType, BasicBlockType&gt;"]
        ComputeMethod["Compute: CFG → State"]
    end
    
    subgraph "LowUIR Implementation"
        CPImpl["ConstantPropagation"]
        CPTypes["VarPoint,<br/>ConstantDomain.Lattice,<br/>ConstantPropagationState,<br/>LowUIRBasicBlock"]
        CPCompute["Compute:<br/>LowUIRSparseDataFlow.compute"]
    end
    
    subgraph "SSA Implementation"
        SSACPImpl["SSAConstantPropagation"]
        SSACPTypes["SSAVarPoint,<br/>ConstantDomain.Lattice,<br/>State&lt;ConstantDomain.Lattice&gt;,<br/>SSABasicBlock"]
        SSACPCompute["Compute:<br/>SSASparseDataFlow.compute"]
    end
    
    Interface --> ComputeMethod
    CPImpl -.->|implements| Interface
    SSACPImpl -.->|implements| Interface
    
    CPImpl --> CPTypes
    CPImpl --> CPCompute
    SSACPImpl --> SSACPTypes
    SSACPImpl --> SSACPCompute
```

**Diagram: IDataFlowComputable Implementation** - Shows how both constant propagation variants implement the generic dataflow computation interface with different type parameters.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:155-161](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:123-127](), [src/MiddleEnd/DataFlow/IDataFlowComputable.fs]()

## LowUIR Constant Propagation

### Class Structure

The `ConstantPropagation` class is defined at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164]() with the following structure:

| Component | Type | Purpose |
|-----------|------|---------|
| Constructor parameters | `hdl: BinHandle, vs: vertices` | Binary handle for architecture info, initial vertices to analyze |
| `state` | `ConstantPropagationState` | Maintains VarPoint-to-constant mappings and worklist |
| `lattice` | `ILattice<ConstantDomain.Lattice>` | Defines join, subsumption operations |
| `scheme` | `LowUIRSparseDataFlow.IScheme` | Defines how to evaluate expressions |
| `evaluateExpr` | function | Recursively evaluates IR expressions to constants |

The state is initialized with all vertices marked as pending for analysis. The `MarkVertexAsPending` and `MarkVertexAsRemoval` methods allow incremental updates during CFG construction.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-161]()

### Expression Evaluation

The `evaluateExpr` function at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:86-131]() performs recursive evaluation:

```mermaid
graph TB
    Start["evaluateExpr(state, pp, expr)"]
    
    PCVar["PCVar?<br/>Return program counter"]
    Num["Num?<br/>Return literal value"]
    Var["Var/TempVar?<br/>Look up VarPoint"]
    Load["Load?<br/>Check stack pointer"]
    UnOp["UnOp?<br/>Evaluate operand"]
    BinOp["BinOp?<br/>Evaluate both operands"]
    RelOp["RelOp?<br/>Evaluate comparison"]
    Ite["Ite?<br/>Conditional expression"]
    Cast["Cast?<br/>Sign/Zero extension"]
    Extract["Extract?<br/>Bit extraction"]
    
    Start --> PCVar
    Start --> Num
    Start --> Var
    Start --> Load
    Start --> UnOp
    Start --> BinOp
    Start --> RelOp
    Start --> Ite
    Start --> Cast
    Start --> Extract
    
    Var --> LookupVP["evaluateVarPoint<br/>Check UseDefMap"]
    Load --> CheckSP["EvaluateStackPointerExpr<br/>Resolve stack address"]
    CheckSP --> StackLocal["ConstSP?<br/>Look up StackLocal VarPoint"]
    CheckSP --> NotConst["NotConstSP?<br/>Return NotAConst"]
    
    BinOp --> EvalOps["Evaluate e1, e2<br/>Apply evalBinOp"]
    UnOp --> EvalOp["Evaluate e<br/>Apply evalUnOp"]
    RelOp --> EvalRel["Evaluate e1, e2<br/>Apply evalRelOp"]
    Cast --> EvalCast["Evaluate e<br/>Apply evalCast"]
    
    EvalOps --> ConstResult["ConstantDomain result"]
    EvalOp --> ConstResult
    EvalRel --> ConstResult
    EvalCast --> ConstResult
    LookupVP --> ConstResult
    StackLocal --> ConstResult
    NotConst --> ConstResult
```

**Diagram: Expression Evaluation Flow** - Shows how different expression types are evaluated to constant values, with special handling for memory loads via stack pointer analysis.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:86-131]()

### Integration with Stack Pointer Analysis

Constant propagation integrates with `StackPointerPropagation` to resolve memory loads from the stack. When evaluating a `Load` expression at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:94-107]():

1. The address expression is evaluated via `state.EvaluateStackPointerExpr(pp, addr)`
2. If the result is `StackPointerDomain.ConstSP bv`, the address is converted to a stack frame offset
3. The constant value is looked up via `evaluateVarPoint state pp (StackLocal offset)`
4. Size adjustments are applied (zero-extend if result is smaller, extract if larger)

This allows constant propagation to track values stored on the stack, which is essential for analyzing functions that spill registers or pass arguments via the stack.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:94-107](), [src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs]()

### Constant Domain Operations

The `ConstantPropagation` module at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:33-77]() provides evaluation functions for operators:

| Operation Category | Functions | Example Operations |
|-------------------|-----------|-------------------|
| Unary Operations | `evalUnOp` | NEG (negation), NOT (bitwise not) |
| Binary Operations | `evalBinOp` | ADD, SUB, MUL, DIV, SHL, SHR, AND, OR, XOR, CONCAT |
| Relational Operations | `evalRelOp` | EQ, NEQ, GT, GE, SGT, SGE, LT, LE, SLT, SLE |
| Cast Operations | `evalCast` | SignExt (sign extension), ZeroExt (zero extension) |

Each function delegates to the corresponding `ConstantDomain` operation, which implements the actual constant folding logic using `BitVector` operations.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:33-77]()

## SSA Constant Propagation

### Key Differences from LowUIR

The `SSAConstantPropagation` class at [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:35-128]() differs from the LowUIR variant in several ways:

1. **Variable Identification**: Uses SSA variables with explicit identifiers (`Variable.Identifier`)
2. **Phi Node Handling**: Evaluates Phi nodes by joining values from executed predecessors only
3. **Control Flow Awareness**: Uses `GetExecutedSources` to determine which CFG edges are feasible
4. **Memory Model**: Evaluates `Load` expressions by first evaluating the address to a constant, then looking up memory

### Scheme Implementation

```mermaid
graph TB
    subgraph "SSA Scheme Transfer Function"
        Transfer["Transfer(stmt, ssaCFG, blk)"]
        
        DefCase["Def(var, e)?"]
        PhiCase["Phi(var, srcIDs)?"]
        JmpCase["Jmp?"]
        IgnoreCase["LMark/ExternalCall/SideEffect"]
        
        Transfer --> DefCase
        Transfer --> PhiCase
        Transfer --> JmpCase
        Transfer --> IgnoreCase
        
        DefCase --> EvalDef["evalDef:<br/>SetRegValue(var, evalExpr e)"]
        PhiCase --> EvalPhi["evalPhi:<br/>GetExecutedSources<br/>Join values<br/>SetRegValue"]
        JmpCase --> EvalJmp["evalJmp:<br/>MarkSuccessorsExecutable"]
    end
    
    subgraph "State Operations"
        GetRegValue["GetRegValue(var)<br/>Look up constant for variable"]
        SetRegValue["SetRegValue(var, const)<br/>Update variable mapping"]
        GetExecutedSources["GetExecutedSources<br/>Filter by feasible edges"]
    end
    
    EvalDef --> SetRegValue
    EvalPhi --> GetExecutedSources
    EvalPhi --> GetRegValue
    EvalPhi --> SetRegValue
    EvalJmp --> MarkSuccessors["Mark successors as executable<br/>if condition evaluates to const"]
```

**Diagram: SSA Scheme Transfer Function** - Shows how different SSA statement types are processed during constant propagation, with special handling for Phi nodes and control flow.

Sources: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:72-108]()

### Phi Node Evaluation

Phi node evaluation at [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:77-88]() is crucial for SSA constant propagation:

```mermaid
sequenceDiagram
    participant Client as Analysis Client
    participant State as State<ConstantDomain.Lattice>
    participant CFG as SSACFG
    
    Client->>State: evalPhi(ssaCFG, blk, dst, srcIDs)
    State->>State: GetExecutedSources(ssaCFG, blk, srcIDs)
    Note over State: Filters srcIDs to only<br/>predecessors with feasible edges
    
    alt No executed sources
        State->>Client: Return (no update)
    else Has executed sources
        loop For each executed source ID
            State->>State: GetRegValue({dst with Identifier = id})
        end
        State->>State: Array.reduce ConstantDomain.join
        State->>State: SetRegValue(dst, merged)
        State->>Client: Updated
    end
```

**Diagram: Phi Node Evaluation Sequence** - Shows how Phi nodes are evaluated by joining constant values only from executed (feasible) predecessors.

This conditional evaluation is more precise than naive Phi handling because it avoids joining values from infeasible paths, allowing more constants to be discovered.

Sources: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:77-88]()

### Initialization

Both implementations initialize the stack pointer to a symbolic constant value at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:143-147]() and [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:110-121]():

```
InitialStackPointer = 0x8000_0000_0000_0000
```

This allows constant propagation to reason about stack-relative addresses without knowing the actual runtime stack pointer value.

Sources: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:110-121](), [src/MiddleEnd/DataFlow/Constants.fs]()

## Integration with CFG Recovery

### Jump Resolution Workflow

```mermaid
graph TB
    subgraph "CFG Recovery Process"
        ExpandBBL["ExpandCFG Action<br/>Disassemble block"]
        IndirectJmp["Indirect Jump<br/>Detected"]
        
        ExpandBBL --> IndirectJmp
    end
    
    subgraph "Constant Propagation Analysis"
        RunCP["Run ConstantPropagation<br/>Compute(cfg)"]
        GetState["Get state for block"]
        EvalJmpTarget["Evaluate jump target expression"]
        
        IndirectJmp --> RunCP
        RunCP --> GetState
        GetState --> EvalJmpTarget
    end
    
    subgraph "Target Resolution"
        IsConst{"Target is Const?"}
        ResolveTarget["Add target address<br/>to CFG worklist"]
        FallbackAnalysis["Try JmpTableAnalysis<br/>or mark as unresolved"]
        
        EvalJmpTarget --> IsConst
        IsConst -->|Yes| ResolveTarget
        IsConst -->|No| FallbackAnalysis
    end
    
    ResolveTarget --> ContinueCFG["Continue CFG<br/>construction"]
    FallbackAnalysis --> ContinueCFG
```

**Diagram: Constant Propagation in CFG Recovery** - Shows how constant propagation is invoked during CFG construction to resolve indirect jump targets.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies](), [src/MiddleEnd/DataFlow/ConstantPropagation.fs:155-161]()

### Usage in Jump Table Analysis

The `JmpTableAnalysis` class at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:38-342]() uses constant propagation extensively:

1. **Constant Folding** - The `constantFold` function at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:96-126]() recursively substitutes variables with their constant values
2. **Symbolic Expansion** - The `symbExpand` function at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:207-245]() expands expressions by following definitions up to a depth limit
3. **Pattern Detection** - The `detect` function at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:176-202]() uses constant-folded expressions to identify jump table patterns

```mermaid
graph LR
    subgraph "Jump Table Detection Pipeline"
        IndirectJmp["Indirect Jump<br/>Expression"]
        CPState["ConstantPropagation<br/>or SSAConstantPropagation<br/>State"]
        
        IndirectJmp --> SymbExpand["symbExpand:<br/>Follow definitions,<br/>substitute constants"]
        CPState --> SymbExpand
        
        SymbExpand --> Simplify["simplify:<br/>Fold constant subexprs"]
        Simplify --> Detect["detect:<br/>Match jump table patterns"]
        
        Detect --> Pattern{"Pattern matches?"}
        Pattern -->|Yes| Extract["Extract table info:<br/>base addr, table addr,<br/>entry size"]
        Pattern -->|No| Recurse["Recurse with<br/>expanded expr<br/>up to MaxDepth=7"]
    end
```

**Diagram: Jump Table Detection Using Constant Propagation** - Shows how constant propagation state is used to symbolically expand and simplify indirect jump expressions to detect jump table patterns.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:96-316]()

### Example Pattern Detection

At [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:176-202](), the analysis detects patterns like:

```
ADD(base, LOAD(_, t, MUL(index, scale)))  // Classic jump table
ADD(base, LOAD(_, t, SHL(index, shift)))  // Power-of-2 table
```

The `findConstFromIRCFG` and `findConstFromSSACFG` helper functions at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:267-293]() retrieve constant values from the respective analysis states to support this pattern matching.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:176-202](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:267-293]()

## Integration with Non-Returning Function Analysis

The `CondAwareNoretAnalysis` at [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:1-291]() uses constant propagation indirectly through `UntouchedValueAnalysis` to track function arguments:

1. **Parameter Tracking** - Determines if function parameters remain untouched (not modified)
2. **Call Site Analysis** - For conditionally non-returning functions, checks if arguments are non-zero
3. **Dominance Checking** - Uses dominance analysis to determine which calls affect function return behavior

While `CondAwareNoretAnalysis` doesn't directly instantiate `ConstantPropagation`, it relies on the same sparse dataflow framework and evaluation mechanisms for tracking parameter values through the CFG.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:57-190]()

## Usage Patterns

### Creating and Running Analysis

**LowUIR Variant:**
```
let cp = ConstantPropagation(binHandle, cfg.Vertices)
let state = (cp :> IDataFlowComputable<_, _, _, _>).Compute(cfg)
// Access results via state
```

**SSA Variant:**
```
let ssacp = SSAConstantPropagation(binHandle)
let state = (ssacp :> IDataFlowComputable<_, _, _, _>).Compute(ssaCFG)
// Access results via state.GetRegValue(variable)
```

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:155-161](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:123-127]()

### Querying Results

For **LowUIR**, results are accessed via `VarPoint`:
```
let vp = { ProgramPoint = pp; VarKind = Regular regId }
let constValue = state.GetAbsValue(vp)
```

For **SSA**, results are accessed via SSA variables:
```
let var = { Kind = RegVar(rt, regId, name); Identifier = 3 }
let constValue = state.GetRegValue(var)
```

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:80-84](), [src/MiddleEnd/DataFlow/VarPoint.fs:30-62]()

### Incremental Updates

The LowUIR `ConstantPropagation` class supports incremental analysis during CFG construction:

```
cp.MarkVertexAsPending(newVertex)    // Add vertex to worklist
cp.MarkVertexAsRemoval(oldVertex)    // Mark vertex for removal
cp.Reset()                            // Reset entire state
```

This is used by `CFGRecovery` to efficiently update constant propagation results as new basic blocks are discovered and the CFG evolves.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:149-153]()

## Lattice Properties

The `ConstantDomain` lattice used by both implementations has the following structure:

```mermaid
graph TB
    Top["NotAConst (⊤)<br/>Unknown/variable value"]
    
    ConstVals["Const bv₁<br/>Const bv₂<br/>...<br/>Const bvₙ<br/>(Concrete values)"]
    
    Bottom["Undef (⊥)<br/>Uninitialized"]
    
    Bottom --> ConstVals
    ConstVals --> Top
    
    style Top fill:#f9f9f9
    style Bottom fill:#f9f9f9
    style ConstVals fill:#f9f9f9
```

**Diagram: Constant Domain Lattice** - Shows the three-level lattice with Undef at bottom, concrete constant values in the middle, and NotAConst at top.

**Lattice Operations:**
- `Join(Const a, Const b)` = `if a = b then Const a else NotAConst`
- `Join(Undef, x)` = `x`
- `Join(NotAConst, x)` = `NotAConst`
- `Subsume(a, b)` = `(a = b) || (a = Undef)`

Sources: [src/MiddleEnd/DataFlow/ConstantDomain.fs](), [src/MiddleEnd/DataFlow/ConstantPropagation.fs:133-137]()

## Performance Considerations

### Sparse Dataflow Benefits

Both implementations use **sparse dataflow analysis**, which provides significant performance advantages:

1. **VarPoint-Based Tracking** - Only tracks defined variables at specific program points, not all variables at all points
2. **Incremental Updates** - Changes propagate only through the def-use chain, not the entire CFG
3. **Worklist Algorithm** - Processes only affected vertices, avoiding redundant computation
4. **Early Termination** - Analysis stops when a fixpoint is reached

Sources: [src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs](), [src/MiddleEnd/DataFlow/SSASparseDataFlow.fs]()

### SSA Advantages

The SSA form provides additional precision:

1. **Explicit Versioning** - Each variable definition gets a unique identifier, eliminating aliasing concerns
2. **Conditional Phi Evaluation** - Only joins values from feasible paths, avoiding spurious non-constants
3. **Simplified Def-Use Chains** - Each use has exactly one reaching definition
4. **Better Stack Analysis** - Stack promotion converts memory to variables, enabling more constant discovery

Sources: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:77-88](), [src/MiddleEnd/SSA/SSALifterFactory.fs:329-381]()

---

