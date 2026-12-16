<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · extra page Effects and Data Flow Analysis · fetched 2026-11-17 -->

# Effects and Data Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/dfa.nim](compiler/dfa.nim)
- [compiler/injectdestructors.nim](compiler/injectdestructors.nim)
- [compiler/liftdestructors.nim](compiler/liftdestructors.nim)
- [compiler/sempass2.nim](compiler/sempass2.nim)
- [compiler/typeallowed.nim](compiler/typeallowed.nim)
- [compiler/varpartitions.nim](compiler/varpartitions.nim)
- [tests/arc/tarcmisc.nim](tests/arc/tarcmisc.nim)
- [tests/arc/tmovebug.nim](tests/arc/tmovebug.nim)
- [tests/arc/topt_no_cursor.nim](tests/arc/topt_no_cursor.nim)
- [tests/arc/trtree.nim](tests/arc/trtree.nim)
- [tests/destructor/t7346.nim](tests/destructor/t7346.nim)
- [tests/destructor/tmove_objconstr.nim](tests/destructor/tmove_objconstr.nim)
- [tests/destructor/tobjfield_analysis.nim](tests/destructor/tobjfield_analysis.nim)
- [tests/destructor/tuse_result_prevents_sinks.nim](tests/destructor/tuse_result_prevents_sinks.nim)
- [tests/views/tcan_compile_nim.nim](tests/views/tcan_compile_nim.nim)
- [tests/views/tdont_mutate.nim](tests/views/tdont_mutate.nim)

</details>



This document describes the second semantic pass of the Nim compiler (`sempass2`), which performs effect tracking, data flow analysis, and variable initialization checking. For information about type checking and overload resolution performed in the first semantic pass, see [Type Checking and Overload Resolution](#2.3.1). For information about how data flow analysis results are used for destructor injection and move optimization, see [Destructor Injection and Move Optimization](#2.4.3).

## Purpose and Scope

The second semantic pass analyzes the fully typed AST to:
- Track effects: exceptions that can be raised, side effects, and GC safety violations
- Perform data flow analysis to determine variable usage patterns
- Check for "usage before initialization" errors
- Validate that functions marked as `{.noSideEffect.}` or `{.gcsafe.}` satisfy their contracts
- Determine when variables can be safely moved vs. copied (used by destructor injection)
- Generate type-bound operations (`=destroy`, `=copy`, `=sink`) for types that need them

## Second Semantic Pass Architecture

```mermaid
graph TB
    AST["Typed AST<br/>(from sempass1)"]
    TrackProc["track(n: PNode)<br/>Main traversal"]
    
    subgraph "TEffects Context"
        EffCtx["TEffects Object"]
        ExcStack["exc: PNode<br/>Exception stack"]
        Tags["tags/forbids: PNode<br/>Effect tags"]
        Init["init: seq[int]<br/>Initialized vars"]
        Scopes["scopes: Table[int, int]<br/>Var scopes"]
        Guards["guards: TModel<br/>Conditional facts"]
        Flags["Flags: gcUnsafe,<br/>hasSideEffect, etc."]
    end
    
    subgraph "Analysis Types"
        ExcTrack["Exception Tracking<br/>trackTryStmt()"]
        SideEffectTrack["Side Effect Tracking<br/>markSideEffect()"]
        GCSafeTrack["GC Safety Tracking<br/>markGcUnsafe()"]
        VarInit["Variable Initialization<br/>initVar(), useVar()"]
        TypeOps["Type-Bound Ops<br/>createTypeBoundOps()"]
    end
    
    AST --> TrackProc
    TrackProc --> EffCtx
    
    EffCtx --> ExcTrack
    EffCtx --> SideEffectTrack
    EffCtx --> GCSafeTrack
    EffCtx --> VarInit
    EffCtx --> TypeOps
    
    ExcTrack --> Result["Updated AST with<br/>effect information"]
    SideEffectTrack --> Result
    GCSafeTrack --> Result
    VarInit --> Result
    TypeOps --> Result
    
    Result --> InjDest["injectdestructors.nim<br/>Uses results"]
```

**Sources:** [compiler/sempass2.nim:27-45](), [compiler/sempass2.nim:68-94]()

The `TEffects` object maintains the state during analysis:

| Field | Type | Purpose |
|-------|------|---------|
| `exc` | `PNode` | Stack of possible exceptions that can be raised |
| `tags` | `PNode` | List of effect tags (e.g., `ReadIOEffect`) |
| `forbids` | `PNode` | List of forbidden effect tags |
| `init` | `seq[int]` | IDs of variables that have been initialized |
| `scopes` | `Table[int, int]` | Maps variable IDs to their scope level |
| `guards` | `TModel` | Tracks conditional facts for proving properties |
| `gcUnsafe` | `bool` | Whether code accesses GC-unsafe memory |
| `hasSideEffect` | `bool` | Whether code has side effects |
| `owner` | `PSym` | Current procedure being analyzed |

**Sources:** [compiler/sempass2.nim:71-94]()

## Exception Tracking

Exception tracking determines which exceptions a procedure can raise, enabling the compiler to verify `{.raises: [].}` annotations and provide accurate exception information.

```mermaid
graph TB
    ProcCall["Procedure Call<br/>trackCall()"]
    
    RaisesSpec["Check raises<br/>specification"]
    PropExc["propagateEffects()<br/>Merge exceptions"]
    
    AddExc["addRaiseEffect()<br/>Add to exc stack"]
    
    TryStmt["Try Statement<br/>trackTryStmt()"]
    ExceptBranch["Except Branches"]
    Catches["catches(e: PType)<br/>Remove caught exceptions"]
    
    RaiseStmt["Raise Statement"]
    
    ProcCall --> RaisesSpec
    RaisesSpec --> PropExc
    PropExc --> AddExc
    
    TryStmt --> ExceptBranch
    ExceptBranch --> Catches
    
    RaiseStmt --> AddExc
    
    AddExc --> ExcStack["Exception Stack<br/>(bottom..top)"]
    Catches --> ExcStack
```

**Sources:** [compiler/sempass2.nim:416-504](), [compiler/sempass2.nim:519-598]()

### Exception Stack Management

The exception stack (`TEffects.exc`) is a `PNode` containing all exceptions that might be raised from the current position:

- **Adding exceptions:** When a call is made or `raise` statement is encountered, exceptions are added via `addRaiseEffect()` [compiler/sempass2.nim:443-453]()
- **Removing exceptions:** When entering an `except` branch, caught exception types are removed via `catches()` [compiler/sempass2.nim:486-500]()
- **Bottom marker:** `TEffects.bottom` marks the start of the current `try` block's exception scope [compiler/sempass2.nim:520-521]()

### Try-Except Analysis

```mermaid
graph LR
    Try["try:<br/>body"]
    Bottom["Save bottom<br/>position"]
    TrackBody["Track body"]
    RestoreBottom["Restore bottom"]
    
    Except1["except E1:<br/>handler1"]
    Except2["except E2:<br/>handler2"]
    
    Catch1["catches(E1)<br/>Remove E1 from stack"]
    Catch2["catches(E2)<br/>Remove E2 from stack"]
    
    Try --> Bottom
    Bottom --> TrackBody
    TrackBody --> RestoreBottom
    RestoreBottom --> Except1
    Except1 --> Catch1
    Catch1 --> Except2
    Except2 --> Catch2
```

**Sources:** [compiler/sempass2.nim:519-598]()

The analysis tracks initialization state through try-except branches using `TIntersection` - a variable is considered initialized only if it's initialized in all branches that don't break/return [compiler/sempass2.nim:403-414]().

## Side Effect and GC Safety Tracking

Side effects and GC safety are tracked to enforce `{.noSideEffect.}` and `{.gcsafe.}` pragmas.

### Side Effect Detection

A procedure has side effects if it:
- Accesses or modifies global variables [compiler/sempass2.nim:360-372]()
- Calls another procedure marked with side effects [compiler/sempass2.nim:642-656]()
- Performs I/O operations or other externally visible actions

```mermaid
graph TB
    UseVar["useVarNoInitCheck()"]
    CheckGlobal{"Is global var<br/>or thread var?"}
    CheckGCMem{"Has GC'd<br/>memory?"}
    MarkGcUnsafe["markGcUnsafe()"]
    MarkSideEffect["markSideEffect()"]
    
    UseVar --> CheckGlobal
    CheckGlobal -->|Yes| CheckGCMem
    CheckGlobal -->|Yes| MarkSideEffect
    CheckGCMem -->|Yes| MarkGcUnsafe
    
    TrackCall["trackCall()"]
    CheckImportC{"Imported<br/>from C?"}
    CheckProcFlags{"Has noSideEffect<br/>or gcsafe flags?"}
    PropEffects["propagateEffects()"]
    
    TrackCall --> CheckImportC
    CheckImportC -->|No| CheckProcFlags
    CheckProcFlags -->|No| PropEffects
    PropEffects --> MarkSideEffect
    PropEffects --> MarkGcUnsafe
```

**Sources:** [compiler/sempass2.nim:360-372](), [compiler/sempass2.nim:642-656]()

### GC Safety Rules

GC-unsafe code includes:
- Accessing global variables with GC'd memory (seq, string, ref) [compiler/sempass2.nim:364-367]()
- Calling procedures that are not marked `{.gcsafe.}` [compiler/sempass2.nim:652-654]()
- Indirect calls through procedure variables without `{.gcsafe.}` type [compiler/sempass2.nim:738-750]()

The compiler reports the chain of calls that led to GC unsafety via `listGcUnsafety()` [compiler/sempass2.nim:297-333]().

## Data Flow Analysis and Control Flow Graphs

Data flow analysis is performed via control flow graphs (CFG) constructed by `dfa.nim`. This determines liveness information critical for move optimization.

### CFG Instruction Types

```mermaid
graph LR
    subgraph "Control Flow Instructions"
        Goto["goto<br/>Unconditional jump"]
        Fork["fork<br/>Conditional jump"]
        Loop["loop<br/>Backward jump"]
    end
    
    subgraph "Data Flow Instructions"
        Def["def<br/>Variable definition"]
        Use["use<br/>Variable use"]
    end
    
    Instr["InstrKind<br/>enum"]
    
    Instr --> Goto
    Instr --> Fork
    Instr --> Loop
    Instr --> Def
    Instr --> Use
```

**Sources:** [compiler/dfa.nim:33-40]()

| Instruction | Meaning | dest field |
|-------------|---------|------------|
| `goto` | Unconditional jump | Relative offset to target |
| `fork` | Conditional branch | Offset to else branch (then is next) |
| `loop` | Backward jump (loop) | Negative offset to loop start |
| `def` | Variable definition/write | N/A (node stored) |
| `use` | Variable read | N/A (node stored) |

**Sources:** [compiler/dfa.nim:33-40]()

### CFG Construction Example

For a simple if-statement:
```nim
if cond:
  stmt1
else:
  stmt2
```

The CFG is constructed as [compiler/dfa.nim:156-201]():

```mermaid
graph TB
    L0["0: use cond"]
    L1["1: fork +4"]
    L2["2: stmt1 body"]
    L3["3: goto +2"]
    L4["4: stmt2 body"]
    L5["5: continue"]
    
    L0 --> L1
    L1 -->|then| L2
    L1 -->|else| L4
    L2 --> L3
    L3 --> L5
    L4 --> L5
```

**Sources:** [compiler/dfa.nim:156-201]()

### Last Read Analysis

The `isLastRead()` function determines if a variable usage is its last read before destruction or redefinition, enabling move optimization [compiler/injectdestructors.nim:100-165]().

```mermaid
graph TB
    Start["isLastRead(n, c, scope)"]
    BuildCFG["constructCfg(owner, body, root)"]
    FindUse["Find use instruction<br/>matching n"]
    
    Start --> BuildCFG
    BuildCFG --> FindUse
    
    Traverse["Traverse all paths<br/>from use point"]
    CheckInstr{"Check instruction"}
    
    FindUse --> Traverse
    Traverse --> CheckInstr
    
    AnotherUse["Another use<br/>of same var"]
    Def["Definition that<br/>overwrites var"]
    End["Reach end<br/>of function"]
    
    CheckInstr --> AnotherUse
    CheckInstr --> Def
    CheckInstr --> End
    
    AnotherUse --> NotLast["Not last read"]
    Def --> IsLast["Is last read"]
    End --> IsLast
```

**Sources:** [compiler/injectdestructors.nim:100-165](), [compiler/dfa.nim:479-492]()

The algorithm uses path compression and marked sets to efficiently handle loops and complex control flow [compiler/injectdestructors.nim:122-162]().

## Variable Initialization Tracking

The compiler tracks which variables have been initialized to prevent "usage before definition" errors.

### Initialization State Management

```mermaid
graph TB
    VarDecl["Variable Declaration<br/>varDecl(n)"]
    AddScope["scopes[sym.id] = currentBlock"]
    
    Write["Variable Write<br/>initVar(n)"]
    CheckInit{"Already in<br/>init list?"}
    AddInit["init.add(sym.id)"]
    CheckScope{"Same scope as<br/>declaration?"}
    SetFirstWrite["n.flags.incl nfFirstWrite"]
    
    Read["Variable Read<br/>useVar(n)"]
    CheckInitRead{"In init list?"}
    Error["Error: usage before<br/>initialization"]
    OK["OK"]
    
    VarDecl --> AddScope
    
    Write --> CheckInit
    CheckInit -->|No| AddInit
    AddInit --> CheckScope
    CheckScope -->|Yes| SetFirstWrite
    
    Read --> CheckInitRead
    CheckInitRead -->|No| Error
    CheckInitRead -->|Yes| OK
```

**Sources:** [compiler/sempass2.nim:211-250](), [compiler/sempass2.nim:373-394]()

### First Write Optimization

The `nfFirstWrite` flag marks the first write to a variable within its declaration scope. This enables the destructor injection pass to optimize the assignment to a raw `nkFastAsgn` instead of calling `=sink` [compiler/injectdestructors.nim:288-293]():

```nim
var x: T
if cond:
  x = T()  # First write in same scope - can use nkFastAsgn
else:
  x = T()  # First write in same scope - can use nkFastAsgn
use x
```

The analysis must handle control flow carefully - if a variable is written in a loop, subsequent writes are not "first writes" [compiler/sempass2.nim:234-249]().

**Sources:** [compiler/sempass2.nim:234-249](), [compiler/injectdestructors.nim:177-179]()

## Type-Bound Operation Generation

The second semantic pass determines which types need type-bound operations and triggers their generation.

```mermaid
graph TB
    CreateOps["createTypeBoundOps()<br/>sempass2.nim"]
    
    CheckType{"Type needs<br/>operations?"}
    
    LiftDest["liftdestructors.nim<br/>produceSym()"]
    
    subgraph "Generated Operations"
        Destroy["=destroy<br/>Free resources"]
        Copy["=copy<br/>Deep copy"]
        Sink["=sink<br/>Move semantics"]
        WasMoved["=wasMoved<br/>Reset state"]
    end
    
    SetFlag["owner.flags.incl<br/>sfInjectDestructors"]
    
    CreateOps --> CheckType
    CheckType -->|Yes| LiftDest
    LiftDest --> Destroy
    LiftDest --> Copy
    LiftDest --> Sink
    LiftDest --> WasMoved
    
    Destroy --> SetFlag
    Copy --> SetFlag
    Sink --> SetFlag
    WasMoved --> SetFlag
```

**Sources:** [compiler/sempass2.nim:128-144](), [compiler/liftdestructors.nim:42-46]()

Type-bound operations are generated when:
- The type contains fields with destructors [compiler/liftdestructors.nim:54-56]()
- The type is marked with `tfHasAsgn` [compiler/sempass2.nim:141-144]()
- `optSeqDestructors` is enabled for seq/string types [compiler/sempass2.nim:141-142]()

The `sfInjectDestructors` flag on the owner symbol indicates that the destructor injection pass should run [compiler/sempass2.nim:144]().

## Integration with Destructor Injection

The results of data flow analysis are consumed by the destructor injection pass (`injectdestructors.nim`):

```mermaid
graph LR
    subgraph "sempass2 Output"
        FirstWrite["nfFirstWrite flags<br/>on assignment nodes"]
        TypeBoundOps["Type-bound ops<br/>generated"]
        EffectInfo["Effect information<br/>on procedures"]
    end
    
    subgraph "injectdestructors Usage"
        IsFirstWrite["isFirstWrite()<br/>Check flag"]
        IsLastRead["isLastRead()<br/>Build CFG"]
        GenSink["genSink()<br/>Optimize to nkFastAsgn"]
        DestructMove["destructiveMoveVar()<br/>Generate wasMoved"]
    end
    
    FirstWrite --> IsFirstWrite
    IsFirstWrite --> GenSink
    
    TypeBoundOps --> GenSink
    TypeBoundOps --> DestructMove
    
    IsLastRead --> DestructMove
    IsLastRead --> DecideMove["Decide move vs copy"]
```

**Sources:** [compiler/injectdestructors.nim:177-179](), [compiler/injectdestructors.nim:100-165](), [compiler/injectdestructors.nim:288-309]()

The interplay:
1. **First write detection:** `nfFirstWrite` allows skipping `=destroy` calls before initialization [compiler/injectdestructors.nim:288-293]()
2. **Last read detection:** CFG analysis determines when variables can be moved instead of copied [compiler/injectdestructors.nim:171-175]()
3. **Type-bound ops:** Generated operations are called at appropriate points for resource management

## Guard Tracking and Provable Properties

The compiler tracks "guard" conditions to prove properties about code, such as array bounds or not-nil guarantees.

```mermaid
graph TB
    IfStmt["if condition"]
    AddFact["addFact(guards, cond)"]
    ThenBody["then branch:<br/>condition is true"]
    
    AddFactNeg["addFactNeg(guards, cond)"]
    ElseBody["else branch:<br/>condition is false"]
    
    CheckBounds["checkBounds(arr, idx)"]
    ProveLe["proveLe(guards, idx,<br/>high(arr))"]
    
    IfStmt --> AddFact
    AddFact --> ThenBody
    
    IfStmt --> AddFactNeg
    AddFactNeg --> ElseBody
    
    ThenBody --> CheckBounds
    CheckBounds --> ProveLe
    
    Result{"Can prove<br/>idx <= high?"}
    ProveLe --> Result
    Result -->|Yes| OK["OK"]
    Result -->|No| Warn["Warning: cannot<br/>prove bounds"]
```

**Sources:** [compiler/sempass2.nim:847-889](), [compiler/sempass2.nim:932-947]()

Guards are used to:
- Prove array accesses are in bounds [compiler/sempass2.nim:945-947]()
- Prove range constraints [compiler/sempass2.nim:949-957]()
- Prove not-nil conditions [compiler/sempass2.nim:665-691]()
- Ensure guarded field access is safe [compiler/sempass2.nim:171-205]()

Facts are tracked through control flow and cleared at appropriate points using `invalidateFacts()` [compiler/sempass2.nim:753]().

**Sources:** [compiler/sempass2.nim:171-205](), [compiler/sempass2.nim:665-691](), [compiler/sempass2.nim:932-957]()

---

