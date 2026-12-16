<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · extra page Analysis Strategies · fetched 2026-11-16 -->

# Analysis Strategies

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

This page documents specialized analysis strategies that integrate with B2R2's CFG recovery system to support advanced program analysis scenarios. These analyses solve specific challenges in binary analysis such as:

- **Non-returning function detection** (conditionally and unconditionally)
- **Jump table recovery** for indirect control flow
- **Parameter tracking** through function calls
- **Stack frame analysis** for local variable identification

For general dataflow analysis concepts and the `LowUIRSparseDataFlow` framework, see [DataFlow Analysis Framework](#4.3). For constant propagation specifically, see [Constant Propagation](#4.3.1). For SSA transformation details, see [SSA Transformation](#4.3.2).

These analyses implement the `ICFGAnalysis<'T>` or `IDataFlowComputable<...>` interfaces and are invoked by the CFG recovery system (see [CFG Recovery Strategies](#4.1.3)) to resolve indirect jumps, detect function boundaries, and compute inter-procedural summaries.

---

## Analysis Strategy Architecture

**High-Level Analysis Integration Pattern**

```mermaid
graph TB
    subgraph "CFG Recovery Context"
        CFGBuilder["CFGBuilder<br/>Building Strategy"]
        CFG["LowUIRCFG<br/>Current CFG"]
        IntraCallTable["IntraCallTable<br/>Call site tracking"]
    end
    
    subgraph "Analysis Strategies"
        CondNoRet["CondAwareNoretAnalysis<br/>Non-return detection"]
        JmpTable["JmpTableAnalysis<br/>Indirect jump recovery"]
        UntouchedVal["UntouchedValueAnalysis<br/>Parameter tracking"]
        StackPtr["StackPointerPropagation<br/>Stack frame analysis"]
    end
    
    subgraph "Dataflow Infrastructure"
        LowUIRDF["LowUIRSparseDataFlow<br/>Sparse computation"]
        SSALifter["SSALifter<br/>SSA transformation"]
        ConstProp["ConstantPropagation<br/>Value propagation"]
    end
    
    subgraph "Results"
        NoRetStatus["NonReturningStatus<br/>NoRet | ConditionalNoRet | NotNoRet"]
        JumpTargets["Jump Table Info<br/>Base, entries, targets"]
        FrameDistance["Frame Distance<br/>Stack offset tracking"]
    end
    
    CFGBuilder --> CondNoRet
    CFGBuilder --> JmpTable
    
    CondNoRet --> UntouchedVal
    CondNoRet --> SSALifter
    
    JmpTable --> ConstProp
    JmpTable --> SSALifter
    
    UntouchedVal --> LowUIRDF
    StackPtr --> LowUIRDF
    
    CondNoRet --> NoRetStatus
    JmpTable --> JumpTargets
    StackPtr --> FrameDistance
    
    NoRetStatus --> IntraCallTable
    JumpTargets --> CFG
    FrameDistance --> IntraCallTable
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:1-291](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:1-342](), [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs:1-100](), [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:1-110]()

---

## Conditional Non-Return Analysis

The `CondAwareNoretAnalysis` class detects functions that never return control to their callers, including functions that conditionally return based on parameter values. This analysis is critical for accurate CFG construction because non-returning calls do not have fall-through edges.

### Non-Return Status Types

B2R2 represents non-return status with the following lattice:

| Status | Meaning | Example |
|--------|---------|---------|
| `NoRet` | Function never returns | `exit()`, `abort()` |
| `ConditionalNoRet nth` | Returns only if `nth` parameter is non-zero | `error_exit(code)` |
| `NotNoRet` | Function always returns | Normal functions |
| `UnknownNoRet` | Status not yet determined | During analysis |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:41-56]()

### Analysis Algorithm

**CondAwareNoretAnalysis Processing Flow**

```mermaid
graph TB
    Start["ICFGAnalysis.Unwrap<br/>Called by CFG builder"]
    
    subgraph "Call Site Analysis"
        CollectCalls["collectReturningAbsPPs<br/>Find call sites with fallthrough"]
        FilterCond["Filter ConditionalNoRet callees"]
        AnalyzeArgs["tryGetConnectedArgument<br/>Track parameter flow"]
    end
    
    subgraph "IR-Based Analysis"
        IRCFG["LowUIRCFG"]
        UVA_IR["UntouchedValueAnalysis<br/>Track parameter usage"]
        CheckArg_IR["untouchedArgIndexX86/X64<br/>Check if arg is untouched"]
    end
    
    subgraph "SSA-Based Analysis"
        SSACFG["SSACFG<br/>SSA form CFG"]
        UVA_SSA["SSAUntouchedValueAnalysis<br/>SSA parameter tracking"]
        CheckArg_SSA["untouchedArgIndexX86/X64FromSSACFG<br/>Check SSA variable"]
    end
    
    subgraph "Dominance Analysis"
        BuildDom["LengauerTarjanDominance.create<br/>Compute dominators"]
        CheckExits["For each exit vertex"]
        FindDomCall["tryFindCondNoRetDom<br/>Find dominating call"]
        MeetStatus["meet status from exits"]
    end
    
    Result["Update ctx.NonReturningStatus"]
    
    Start --> CollectCalls
    CollectCalls --> FilterCond
    
    FilterCond -->|"IR Analysis"| IRCFG
    FilterCond -->|"SSA Analysis"| SSACFG
    
    IRCFG --> UVA_IR
    UVA_IR --> AnalyzeArgs
    AnalyzeArgs --> CheckArg_IR
    
    SSACFG --> UVA_SSA
    UVA_SSA --> AnalyzeArgs
    AnalyzeArgs --> CheckArg_SSA
    
    CheckArg_IR --> BuildDom
    CheckArg_SSA --> BuildDom
    
    BuildDom --> CheckExits
    CheckExits --> FindDomCall
    FindDomCall --> MeetStatus
    
    MeetStatus --> Result
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:236-261](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:208-233]()

### Parameter Tracking Implementation

The analysis tracks whether function parameters remain untouched, indicating that a conditional non-return depends on that parameter:

**For x86 (stack-based calling convention):**
```
untouchedArgIndexX86FromIRCFG:
  1. Calculate argument offset: frameDist - 4 * nth
  2. Check if memory at SP+offset is untouched
  3. If untouched and tagged as StackLocal, return argument index
```

**For x64 (register-based calling convention):**
```
untouchedArgIndexX64FromIRCFG:
  1. Get nth argument register (RDI, RSI, RDX, RCX, R8, R9)
  2. Check if register value is untouched
  3. If untouched, return argument index
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:63-88](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:133-159]()

### Dominance-Based Exit Analysis

The analysis examines CFG exit vertices to determine the overall non-return status. For each exit:

1. **Return instruction exits**: Check if dominated by a conditional non-return call
2. **Indirect branch exits**: Conservatively mark as `NotNoRet`
3. **Abstract vertex exits**: Use the callee's returning status

The final status is computed by meeting all exit statuses, where the `meet` operation combines statuses conservatively.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:45-55](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:192-233]()

---

## Jump Table Analysis

The `JmpTableAnalysis<'FnCtx, 'GlCtx>` class detects and recovers jump tables used for switch statements and computed jumps. It uses symbolic expansion and constant propagation to identify the structure of jump tables.

### Jump Table Structure

**Jump Table Information Record**

```mermaid
graph LR
    subgraph "Jump Table Info"
        InsAddr["InsAddr<br/>Indirect jump instruction"]
        JumpBase["JumpBase<br/>Base address for targets"]
        TableAddr["TableAddress<br/>Location of table in memory"]
        EntrySize["EntrySize<br/>Bytes per entry (4 or 8)"]
        NumEntries["NumEntries<br/>Number of table entries"]
    end
    
    subgraph "Memory Layout"
        Table["Jump Table<br/>@TableAddress"]
        Entry1["offset₁"]
        Entry2["offset₂"]
        EntryN["offset_n"]
    end
    
    subgraph "Target Calculation"
        Target["target = JumpBase + table[index * EntrySize]"]
    end
    
    InsAddr -.->|"reads from"| TableAddr
    TableAddr --> Table
    Table --> Entry1
    Table --> Entry2
    Table --> EntryN
    
    Entry1 -.-> Target
    JumpBase -.-> Target
    EntrySize -.-> Target
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:169-174]()

### Detection Pattern Matching

Jump tables are detected by pattern matching on the indirect jump expression. The analysis looks for expressions of the form:

```
ADD(base_expr, LOAD(_, t, MUL/SHL(index_expr, entry_size)))
```

Where:
- `base_expr` evaluates to a constant (jump base address)
- `MUL` or `SHL` scales the index by entry size (4 or 8 bytes)
- `LOAD` reads from the jump table in memory

**Pattern Detection Function Hierarchy**

```mermaid
graph TB
    Identify["IJmpTableAnalyzable.Identify<br/>Entry point"]
    
    subgraph "Expression Retrieval"
        FindIR["findIndBranchExprFromIRCFG<br/>Find jump expr in LowUIRCFG"]
        FindSSA["findIndBranchExprFromSSACFG<br/>Find jump expr in SSACFG"]
        FindJmp["findJumpExpr<br/>Recursive search in CFG"]
    end
    
    subgraph "Analysis Path Selection"
        CheckSSA{"SSA Lifter<br/>available?"}
        IRPath["analyzeSymbolicallyWithIRCFG"]
        SSAPath["analyzeSymbolicallyWithSSACFG"]
    end
    
    subgraph "Symbolic Expansion"
        SymbPattern["findSymbPattern<br/>Max depth = 7"]
        SymbExpand["symbExpand<br/>Substitute definitions"]
        ConstFold["constantFold<br/>Fold constant subexpressions"]
        Simplify["simplify<br/>Algebraic simplification"]
    end
    
    subgraph "Pattern Detection"
        Detect["detect<br/>Match jump table patterns"]
        IsJmpTable["isJmpTable<br/>Check for MUL/SHL pattern"]
        ExtractBase["extractBaseAddr<br/>Get base address"]
        ExtractTable["extractTableAddr<br/>Get table address"]
    end
    
    Result["JumpTableInfo<br/>or Error"]
    
    Identify --> CheckSSA
    CheckSSA -->|"Yes"| SSAPath
    CheckSSA -->|"No"| IRPath
    
    SSAPath --> FindSSA
    IRPath --> FindIR
    
    FindSSA --> FindJmp
    FindIR --> FindJmp
    
    FindJmp --> SymbPattern
    SymbPattern --> SymbExpand
    SymbExpand --> ConstFold
    ConstFold --> Simplify
    
    Simplify --> Detect
    Detect --> IsJmpTable
    IsJmpTable --> ExtractBase
    IsJmpTable --> ExtractTable
    
    ExtractBase --> Result
    ExtractTable --> Result
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:326-341](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:250-266](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:176-202]()

### Symbolic Expansion Algorithm

The `symbExpand` function recursively substitutes variable definitions to expose jump table patterns:

**Expansion Rules:**
- **Constants and PC**: Keep as-is or resolve to constant value
- **Variables with identifier ≠ 0**: Substitute with definition if `doNext = true`
- **Phi nodes**: Call `expandPhi` to handle merge points
- **Operations**: Recursively expand subexpressions

The recursion is limited to 1 level (`doNext` parameter) to prevent infinite expansion while still revealing most patterns.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:207-245]()

### Constant Folding and Simplification

After expansion, the analysis performs aggressive constant folding and algebraic simplification:

**Simplification Examples:**
```
ADD(ADD(e, Num v1), Num v2) → ADD(e, Num(v1 + v2))
ADD(Num v1, Num v2) → Num(v1 + v2)
Extract(ZeroExt(e, rt), rt, 0) → e
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:68-94](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:96-126]()

### Integration with Constant Propagation

Jump table analysis requires accurate constant propagation to resolve base addresses and table addresses:

**For IR-based analysis:**
- Uses `ConstantPropagation` on `LowUIRCFG`
- Calls `findConstFromIRCFG` and `findDefFromIRCFG` to get values

**For SSA-based analysis:**
- Uses `SSAConstantPropagation` on `SSACFG`
- Calls `findConstFromSSACFG` and `findDefFromSSACFG` to get values
- Phi nodes are expanded by checking if all incoming values are equal

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:267-285](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:287-316]()

---

## Untouched Value Analysis

The `UntouchedValueAnalysis` class tracks which variables maintain their initial values (are "untouched") throughout execution. This is primarily used by `CondAwareNoretAnalysis` to determine if function parameters are passed through unchanged to callees.

### Untouched Value Domain

**Domain Lattice:**

```
        NotAConst (Top)
              ▲
              |
        Untouched(tag)
              |
              ▼
          Undef (Bottom)
```

Where `tag` can be:
- `RegisterTag(Regular rid)` - Original register
- `RegisterTag(StackLocal offset)` - Stack variable
- Other variant kinds

**Sources:** [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs:34-48]()

### Analysis Scheme

The analysis evaluates expressions to determine if they represent untouched values:

**Expression Evaluation Rules:**

| Expression | Result |
|------------|--------|
| `Var(rid)` where `rid = SP` | `Touched` (stack pointer is modified) |
| `Var(rid)` (other registers) | `Untouched(RegisterTag(Regular rid))` |
| `Load(_, _, addr)` where `addr = SP + offset` | Look up `StackLocal(offset)` |
| `Extract(e)`, `ZeroExt(e)`, `SignExt(e)` | Propagate from `e` |
| Other expressions | `Touched` |

**Sources:** [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs:50-69]()

### SSA Variant

The `SSAUntouchedValueAnalysis` performs the same analysis on `SSACFG`:

**Initialization:**
1. Mark all general-purpose registers as `Untouched(RegisterTag(Regular rid))`
2. Mark stack pointer as `Touched`
3. Variables with `Identifier = 0` are initialized as untouched on first access

**Phi Handling:**
- Join all executed incoming values
- Result is untouched only if all inputs are untouched with same tag

**Sources:** [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs:35-54](), [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs:78-89]()

---

## Stack Pointer Propagation

The `StackPointerPropagation` class tracks stack pointer values through the CFG to identify stack-based local variables and compute frame distances for function calls.

### Stack Pointer Domain

**Domain Lattice:**

```
      NotConstSP (Top)
           ▲
           |
      ConstSP(bv)
           |
           ▼
       Undef (Bottom)
```

Where `ConstSP(bv)` represents a known constant stack pointer value.

**Sources:** [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:42-59]()

### Binary Operation Evaluation

The analysis interprets arithmetic operations on the stack pointer:

**Supported Operations:**

| Operation | Semantics | Example |
|-----------|-----------|---------|
| `ADD` | `ConstSP(sp + offset)` | `SP = SP + 8` (allocate) |
| `SUB` | `ConstSP(sp - offset)` | `SP = SP - 16` (deallocate) |
| `AND` | `ConstSP(sp & mask)` | `SP = SP & ~15` (align) |
| Other ops | `NotConstSP` | Unknown modification |

**Sources:** [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:34-40](), [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:66-83]()

### Stack Variable Identification

When the stack pointer value is constant, memory loads/stores can be converted to stack variables:

**Conversion Process:**
1. Evaluate address expression to get constant stack pointer value
2. Convert to frame offset: `offset = InitialStackPointer - address`
3. Create `VarKind.StackLocal(offset)` or `SSA.StackVar(rt, offset)`

This enables the SSA lifter to promote memory operations to stack variable operations during SSA construction.

**Sources:** [src/MiddleEnd/SSA/SSALifterFactory.fs:329-346]()

### SSA Stack Pointer Propagation

The `SSAStackPointerPropagation` class performs the same analysis on SSA form:

**Special Handling:**
- Tracks both stack pointer (SP) and frame pointer (FP) registers
- Initializes SP to `ConstSP(InitialStackPointer)`
- Only propagates constants through stack-related registers
- Sets non-stack registers to `NotConstSP`

**Frame Distance Calculation:**

The `SSALifter` uses stack pointer propagation to compute frame distances at call sites:

```
updateIfStackValueIsConstant:
  1. Get stack pointer value at abstract vertex (call site)
  2. If ConstSP(bv), compute offset = InitialStackPointer - bv
  3. Update IntraCallTable.FrameDistance for the call site
```

**Sources:** [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs:35-112](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:48-63]()

---

## Integration with CFG Recovery

These analysis strategies integrate with the CFG recovery system at multiple points:

### Analysis Invocation Points

**CFG Recovery Integration Flow**

```mermaid
graph TB
    subgraph "CFG Building Context"
        CFGContext["CFGBuildingContext<br/>Contains analyses"]
        CP["ctx.CP<br/>ConstantPropagation"]
        SP["StackPointerPropagation<br/>(implicit)"]
    end
    
    subgraph "CFG Actions"
        InitiateCFG["InitiateCFG<br/>Start function analysis"]
        ExpandCFG["ExpandCFG<br/>Discover basic blocks"]
        MakeCall["MakeCall<br/>Process call instruction"]
    end
    
    subgraph "Analysis Usage"
        ResolveJump["Resolve indirect jump"]
        DetectNoRet["Detect non-return status"]
        ComputeFrame["Compute frame distance"]
        CreateAbsVertex["Create abstract vertex"]
    end
    
    InitiateCFG --> DetectNoRet
    DetectNoRet -->|"Use"| UVA["UntouchedValueAnalysis"]
    DetectNoRet -->|"Use"| DomAnalysis["Dominance Analysis"]
    DetectNoRet -.->|"Update"| CFGContext
    
    ExpandCFG --> ResolveJump
    ResolveJump -->|"Use"| JTA["JmpTableAnalysis"]
    JTA -->|"Use"| CP
    ResolveJump -.->|"Add targets"| CFGContext
    
    MakeCall --> CreateAbsVertex
    CreateAbsVertex --> ComputeFrame
    ComputeFrame -->|"Use"| SSALift["SSALifter"]
    SSALift -->|"Use"| SP
    ComputeFrame -.->|"Update"| IntraCallTable["IntraCallTable"]
    
    style DetectNoRet fill:#f9f9f9
    style ResolveJump fill:#f9f9f9
    style ComputeFrame fill:#f9f9f9
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:236-261](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:326-341](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:84-91]()

### Builder Context Access

The `CFGBuildingContext<'FnCtx, 'GlCtx>` provides access to shared analysis instances:

| Context Field | Type | Purpose |
|---------------|------|---------|
| `ctx.CP` | `ConstantPropagation` | Shared constant propagation analysis |
| `ctx.BinHandle` | `BinHandle` | Binary file and ISA information |
| `ctx.CFG` | `LowUIRCFG` | Current control flow graph |
| `ctx.IntraCallTable` | `IntraCallTable` | Call site and frame tracking |
| `ctx.NonReturningStatus` | Mutable field | Function's return status |

**Sources:** Referenced throughout strategy files

### Analysis Callback Interface

The `ISSAVertexCallback` interface allows analyses to hook into SSA vertex creation:

```
OnVertexCreation(ssaCFG, state, v):
  Called when SSA vertex is created during SSA lifting
  
  Parameters:
    - ssaCFG: The current SSACFG being constructed
    - state: Stack pointer propagation state
    - v: The newly created SSA vertex
  
  Use case: Computing frame distances at call sites
```

**Sources:** [src/MiddleEnd/SSA/ISSAVertexCallback.fs:31-41](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:77-82]()

---

## Summary

B2R2's analysis strategies provide sophisticated program analysis capabilities that enable accurate CFG recovery:

**Key Capabilities:**

| Analysis | Input | Output | Primary Use |
|----------|-------|--------|-------------|
| `CondAwareNoretAnalysis` | LowUIRCFG or SSACFG | `NoRet`/`ConditionalNoRet`/`NotNoRet` | Function boundary detection |
| `JmpTableAnalysis` | Indirect jump address | Jump table structure and targets | Switch statement recovery |
| `UntouchedValueAnalysis` | LowUIRCFG | Untouched variable tracking | Parameter flow analysis |
| `StackPointerPropagation` | LowUIRCFG or SSACFG | Stack pointer values | Local variable identification |

These analyses work together through the dataflow framework to provide a comprehensive understanding of binary program behavior, enabling accurate disassembly and CFG construction even in the presence of indirect control flow and complex calling conventions.

**Sources:** All files listed in this document

---

