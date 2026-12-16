<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · extra page Destructor Injection and Move Optimization · fetched 2026-11-17 -->

# Destructor Injection and Move Optimization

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



This document describes the AST transformation pass that implements Nim's ARC (Automatic Reference Counting) and ORC (Owned References Counting) memory management through destructor injection and copy-to-move optimization. For information about the semantic analysis that determines which types need memory management operations, see [Effects and Data Flow Analysis](#2.3.2). For details on how type-bound operations are invoked in generated code, see [C/C++ Code Generation](#2.5.1).

## Purpose and Scope

The destructor injection system transforms Nim's AST to insert explicit memory management operations (`=destroy`, `=copy`, `=sink`, `=wasMoved`) for types with custom destructors. It optimizes away unnecessary copies by detecting when variables can be moved instead, based on liveness analysis. This transformation occurs after all semantic analysis and before code generation, ensuring that memory management is explicit and predictable.

The system operates through three main components:
1. **Type-bound operation generation** - Creates default implementations of memory management operations
2. **Data flow analysis** - Constructs control flow graphs to determine variable lifetimes
3. **Destructor injection** - Inserts explicit operation calls and performs move optimization

## System Architecture

```mermaid
graph TB
    subgraph "Input: Typed AST"
        TypedAST["Typed AST<br/>with type info"]
        TypeInfo["Type metadata<br/>hasDestructor flags"]
    end
    
    subgraph "Phase 1: Type-Bound Operation Generation"
        CreateOps["createTypeBoundOps<br/>sempass2.nim:128"]
        LiftDest["produceSym + fillBody<br/>liftdestructors.nim:42-41"]
        
        GenDestroy["Generate =destroy"]
        GenCopy["Generate =copy"]
        GenSink["Generate =sink"]
        GenWasMoved["Generate =wasMoved"]
        
        CreateOps --> LiftDest
        LiftDest --> GenDestroy
        LiftDest --> GenCopy
        LiftDest --> GenSink
        LiftDest --> GenWasMoved
    end
    
    subgraph "Phase 2: Data Flow Analysis"
        ConstructCfg["constructCfg<br/>dfa.nim:479"]
        CFG["Control Flow Graph<br/>seq[Instr]"]
        IsLastRead["isLastRead analysis<br/>injectdestructors.nim:100"]
        
        ConstructCfg --> CFG
        CFG --> IsLastRead
    end
    
    subgraph "Phase 3: Destructor Injection"
        InjectPass["p(n, c, s, mode)<br/>injectdestructors.nim:84"]
        
        Decision{"Copy or Move?"}
        MoveOrCopy["moveOrCopy<br/>injectdestructors.nim:90"]
        
        GenSinkCall["genSink<br/>injectdestructors.nim:288"]
        GenCopyCall["genCopy<br/>injectdestructors.nim:354"]
        GenDestroyCall["genDestroy<br/>injectdestructors.nim:264"]
        GenWasMovedCall["genWasMoved<br/>injectdestructors.nim:405"]
        
        InjectPass --> MoveOrCopy
        MoveOrCopy --> Decision
        Decision -->|"Last read"| GenSinkCall
        Decision -->|"Not last read"| GenCopyCall
        GenSinkCall --> GenWasMovedCall
        GenDestroyCall
    end
    
    subgraph "Phase 4: Scope Management"
        ScopeObj["Scope object<br/>injectdestructors.nim:43-52"]
        VarsList["vars: seq[PSym]<br/>Temporaries to declare"]
        WasMovedList["wasMoved: seq[PNode]<br/>Reset calls"]
        FinalList["final: seq[PNode]<br/>Destructors (LIFO)"]
        
        ScopeObj --> VarsList
        ScopeObj --> WasMovedList
        ScopeObj --> FinalList
    end
    
    subgraph "Output"
        TransformedAST["Transformed AST<br/>with explicit ops"]
    end
    
    TypedAST --> CreateOps
    TypeInfo --> CreateOps
    TypedAST --> InjectPass
    IsLastRead --> Decision
    InjectPass --> ScopeObj
    ScopeObj --> TransformedAST
```

**Sources:** [compiler/injectdestructors.nim:1-100](), [compiler/sempass2.nim:1-145](), [compiler/liftdestructors.nim:1-50](), [compiler/dfa.nim:1-100]()

## Type-Bound Operation Generation

The `liftdestructors` module generates default implementations of memory management operations for types that need them. This happens during semantic analysis when a type is first marked as requiring destructor support.

### Generation Process

```mermaid
graph TB
    Start["createTypeBoundOps<br/>sempass2.nim:128"]
    CheckOp{"Op already<br/>generated?"}
    ProduceSym["produceSym<br/>liftdestructors.nim:42"]
    
    CreateCtx["Create TLiftCtx<br/>liftdestructors.nim:23-34"]
    FillBody["fillBody<br/>liftdestructors.nim:41"]
    
    RecurseFields["Process type structure"]
    
    subgraph "Type Structure Handlers"
        FillTuple["fillBodyTup<br/>For tuples"]
        FillObj["fillBodyObjT<br/>For objects"]
        FillSeq["fillSeqOp<br/>For sequences"]
    end
    
    GenOp["genOp/newHookCall<br/>Generate operation call"]
    SetAttached["setAttachedOp<br/>Store in type metadata"]
    
    Start --> CheckOp
    CheckOp -->|"No"| ProduceSym
    CheckOp -->|"Yes"| End["Return existing"]
    ProduceSym --> CreateCtx
    CreateCtx --> FillBody
    FillBody --> RecurseFields
    RecurseFields --> FillTuple
    RecurseFields --> FillObj
    RecurseFields --> FillSeq
    FillTuple --> GenOp
    FillObj --> GenOp
    FillSeq --> GenOp
    GenOp --> SetAttached
    SetAttached --> End
```

### Operation Types

| Operation | Purpose | Signature |
|-----------|---------|-----------|
| `=destroy` | Free resources | `proc(x: var T)` or `proc(x: sink T)` |
| `=copy` / `=` | Deep copy | `proc(x: var T, y: T)` |
| `=sink` | Move with destruction | `proc(x: var T, y: T)` |
| `=wasMoved` | Reset moved-from object | `proc(x: var T)` |
| `=dup` | Duplicate for sink param | `proc(x: T): T` |

The generation logic recursively processes type structure:

- **Tuples**: Generate operations for each element at compile-time indices
- **Objects**: Process fields in order (reverse order for destructors per [liftdestructors.nim:221-226]())
- **Object variants (case objects)**: Generate case statements to handle active branch
- **Sequences/strings**: Use built-in memory management operations
- **Refs**: Integrate with cycle collector for ORC

**Sources:** [compiler/liftdestructors.nim:1-100](), [compiler/liftdestructors.nim:221-312](), [compiler/liftdestructors.nim:600-632]()

## Data Flow Analysis and Control Flow Graphs

The `dfa` module constructs control flow graphs (CFGs) that linearize the AST into a sequence of instructions, enabling liveness analysis for move optimization.

### Control Flow Graph Structure

```mermaid
graph LR
    subgraph "Instruction Types"
        Goto["goto<br/>Unconditional jump<br/>dest: int"]
        Fork["fork<br/>Conditional jump<br/>dest: int"]
        Loop["loop<br/>Backward jump<br/>dest: int"]
        Def["def<br/>Variable definition<br/>n: PNode"]
        Use["use<br/>Variable use<br/>n: PNode"]
    end
    
    subgraph "CFG Construction"
        Gen["gen(c, n)<br/>dfa.nim:411"]
        GenIf["genIf - if statements"]
        GenWhile["genWhile - loops"]
        GenCase["genCase - case statements"]
        GenTry["genTry - exception handling"]
    end
    
    subgraph "Liveness Analysis"
        IsLastRead["isLastReadImpl<br/>injectdestructors.nim:100"]
        TraverseCFG["Traverse from use site"]
        CheckAliases["Check for aliases"]
        CheckDefs["Check for redefinitions"]
    end
    
    Gen --> GenIf
    Gen --> GenWhile
    Gen --> GenCase
    Gen --> GenTry
    
    GenIf --> Fork
    GenWhile --> Loop
    GenCase --> Fork
    GenTry --> Fork
    
    Fork --> IsLastRead
    Loop --> IsLastRead
    Def --> IsLastRead
    Use --> IsLastRead
```

### Last Read Detection Algorithm

The `isLastRead` analysis determines if a variable usage is its final read before destruction or reassignment. The algorithm:

1. **Construct CFG**: Build linearized instruction sequence for the procedure ([dfa.nim:479-491]())
2. **Find use instruction**: Locate the specific variable usage in the CFG
3. **Traverse forward paths**: Follow all possible execution paths from the use site
4. **Check each instruction**:
   - `use`: If aliases with target variable → not last read
   - `def`: If overwrites target → last read on this path
   - `def`: If partially overwrites → not last read
   - `loop`: Handle backward jumps with cycle detection
   - `fork`: Recursively check both branches
5. **Return result**: Last read only if true on all paths

**Sources:** [compiler/dfa.nim:1-100](), [compiler/dfa.nim:411-461](), [compiler/injectdestructors.nim:100-176]()

## Destructor Injection and Move Optimization

The `injectdestructors` module performs the main AST transformation pass, inserting explicit memory management operations and optimizing copies to moves.

### Core Data Structures

```mermaid
classDiagram
    class Con {
        +PSym owner
        +ControlFlowGraph g
        +ModuleGraph graph
        +int inLoop
        +int inSpawn
        +IntSet uninit
        +IdGenerator idgen
        +PNode body
    }
    
    class Scope {
        +seq[PSym] vars
        +seq[PNode] wasMoved
        +seq[PNode] final
        +seq[PSym] locals
        +PNode body
        +bool needsTry
        +ptr Scope parent
    }
    
    class ProcessMode {
        <<enumeration>>
        normal
        consumed
        sinkArg
    }
    
    class MoveOrCopyFlag {
        <<enumeration>>
        IsDecl
        IsExplicitSink
        IsReturn
    }
    
    Con --> Scope : manages
    Con --> ProcessMode : uses
    Scope --> MoveOrCopyFlag : affects
```

### Transformation Flow

```mermaid
graph TB
    Start["p(n, c, s, mode)<br/>Process node"]
    
    CheckKind{"Node kind?"}
    
    subgraph "Assignment Handling"
        Asgn["nkAsgn/nkFastAsgn"]
        ProcessRHS["Process RHS<br/>p(n[1], c, s, consumed)"]
        MoveOrCopy["moveOrCopy(dest, ri, c, s)<br/>injectdestructors.nim:90"]
        
        CheckFirst{"isFirstWrite?<br/>nfFirstWrite flag"}
        CheckLast{"isLastRead?<br/>CFG analysis"}
        CheckCursor{"isCursor?<br/>sfCursor flag"}
        
        FastAsgn["nkFastAsgn<br/>Bitwise copy"]
        GenSink["genSink<br/>Move semantics"]
        GenCopy["genCopy<br/>Copy semantics"]
        
        Asgn --> ProcessRHS
        ProcessRHS --> MoveOrCopy
        MoveOrCopy --> CheckFirst
        CheckFirst -->|"Yes"| FastAsgn
        CheckFirst -->|"No"| CheckLast
        CheckLast -->|"Yes"| CheckCursor
        CheckCursor -->|"No cursor"| GenSink
        CheckCursor -->|"Cursor"| GenCopy
        CheckLast -->|"No"| GenCopy
    end
    
    subgraph "Variable Declaration"
        VarDecl["nkVarSection"]
        RegVar["registerVariable<br/>Add to scope"]
        InitValue["Process initializer"]
        PVarTop["pVarTopLevel<br/>Add destructor to scope.final"]
    end
    
    subgraph "Scope Handling"
        Block["nkBlockStmt/nkIfStmt"]
        NestedScope["nestedScope<br/>Create child scope"]
        ProcessScope["processScope<br/>injectdestructors.nim:584"]
        
        DeclVars["Declare temporaries"]
        ExecBody["Execute body"]
        ExecWasMoved["Execute wasMoved calls"]
        ExecDest["Execute destructors<br/>reverse order"]
    end
    
    Start --> CheckKind
    CheckKind --> Asgn
    CheckKind --> VarDecl
    CheckKind --> Block
    
    VarDecl --> RegVar
    RegVar --> InitValue
    InitValue --> PVarTop
    
    Block --> NestedScope
    NestedScope --> ProcessScope
    ProcessScope --> DeclVars
    DeclVars --> ExecBody
    ExecBody --> ExecWasMoved
    ExecWasMoved --> ExecDest
```

### Scope-Based Memory Management

Each lexical scope tracks variables that need cleanup:

1. **vars**: Temporary variables to declare in a `nkVarSection`
2. **wasMoved**: `=wasMoved` calls to reset moved variables
3. **final**: Destructor calls to execute on scope exit (LIFO order)
4. **needsTry**: Whether to wrap in try-finally for exception safety

On scope exit, the transformation generates ([injectdestructors.nim:584-604]()):

```
nkStmtList
  nkVarSection
    # Declare temporaries
  nkTryStmt (if needsTry)
    # Body statements
  nkFinally
    # wasMoved calls
    # Destructor calls (reverse order)
```

**Sources:** [compiler/injectdestructors.nim:43-52](), [compiler/injectdestructors.nim:84-90](), [compiler/injectdestructors.nim:288-310](), [compiler/injectdestructors.nim:584-604]()

## Move vs Copy Decision Logic

The `moveOrCopy` function determines whether to perform a move or copy operation based on several factors:

### Decision Tree

```mermaid
graph TD
    Start["moveOrCopy(dest, ri, c, s, flags)"]
    
    CheckUnpacked{"isFullyUnpackedTuple?"}
    CheckDecl{"IsDecl flag?"}
    CheckFirstWrite{"isFirstWrite<br/>&&<br/>isAnalysableFieldAccess?"}
    CheckNoInit{"isNoInit?"}
    CheckReturn{"IsReturn flag?"}
    
    CheckLastRead{"isLastRead(ri, c, s)?"}
    CheckCursor{"isCursor(ri)?"}
    
    FastAsgn["nkFastAsgn<br/>Optimized bitcopy"]
    GenSink["genSink<br/>Call =sink or<br/>destroy+bitcopy"]
    GenCopy["genCopy<br/>Call =copy"]
    
    Start --> CheckUnpacked
    CheckUnpacked -->|"Yes"| FastAsgn
    CheckUnpacked -->|"No"| CheckDecl
    CheckDecl -->|"Yes"| FastAsgn
    CheckDecl -->|"No"| CheckFirstWrite
    CheckFirstWrite -->|"Yes"| FastAsgn
    CheckFirstWrite -->|"No"| CheckNoInit
    CheckNoInit -->|"Yes"| FastAsgn
    CheckNoInit -->|"No"| CheckReturn
    CheckReturn -->|"Yes"| FastAsgn
    CheckReturn -->|"No"| CheckLastRead
    
    CheckLastRead -->|"Yes"| CheckCursor
    CheckCursor -->|"No"| GenSink
    CheckCursor -->|"Yes"| GenCopy
    CheckLastRead -->|"No"| GenCopy
```

### Fast Assignment Conditions

A fast assignment (direct bitcopy without calling `=sink`) occurs when:

- Destination is a fully unpacked tuple temporary ([injectdestructors.nim:192-198]())
- `IsDecl` flag is set (first initialization)
- Destination is an analyzable field access with `nfFirstWrite` flag
- Destination has `sfNoInit` pragma
- Assignment is a return statement

Otherwise, the system checks if the source is its last read to decide between move and copy.

### genSink Implementation

The `genSink` function implements move semantics:

1. **Check for custom =sink**: If type has `attachedSink` operator, call it
2. **Default implementation**: 
   - If destination and source alias: create temporary, assign dest to temp, assign source to dest, destroy temp
   - Otherwise: call `=destroy(dest)`, then bitcopy source to dest
3. **Add cyclic marking**: For ORC, may add cycle detection flag

**Sources:** [compiler/injectdestructors.nim:90-310](), [compiler/injectdestructors.nim:171-176](), [compiler/injectdestructors.nim:288-310]()

## Integration with Code Generation

The transformed AST with explicit operation calls is passed to the code generation backends. The C backend generates corresponding C code for each operation.

### Generated Operation Patterns

| Nim Operation | Generated C Pattern |
|---------------|---------------------|
| `nkFastAsgn` | Direct memory copy |
| `=destroy(x)` | Call to `T__destroy_P(addr(x))` or `T__destroy_V(x)` |
| `=copy(x, y)` | Call to `T__copy_P(addr(x), y)` |
| `=sink(x, y)` | Call to `T__sink_P(addr(x), y)` |
| `=wasMoved(x)` | Call to `T__wasMoved_P(addr(x))` or `wasMoved(addr(x))` |

The backend determines whether to pass parameters by address based on the operation's signature ([injectdestructors.nim:229-236]()).

### Destructor Ordering

Destructors are executed in reverse order of construction (LIFO) to ensure correct destruction of dependent objects:

- Object fields destroyed in reverse order ([liftdestructors.nim:221-226]())
- Scope variables destroyed in reverse order ([injectdestructors.nim:595]())
- Base class destructors called after derived class fields

**Sources:** [compiler/injectdestructors.nim:229-262](), [compiler/liftdestructors.nim:141-153](), [compiler/cgen.nim:1-50]()

## Optimization Examples

### Example 1: Move Optimization

Original code:
```nim
proc foo(x: string): string =
  result = x & "suffix"
  return result
```

CFG analysis shows `result` is last read at return, enabling move:
```nim
proc foo(x: string): string =
  var tmp = x & "suffix"
  result = move(tmp)  # genSink, no =copy needed
  return result
```

### Example 2: Scope Cleanup

Original code:
```nim
proc bar() =
  var x = MyObj()
  doSomething(x)
```

Transformed with scope management:
```nim
proc bar() =
  var x: MyObj
  try:
    x = MyObj()
    doSomething(x)
  finally:
    =destroy(x)
```

### Example 3: Unpacked Tuple Optimization

Original code:
```nim
proc unpack(): (seq[int], seq[int]) =
  let tmp = (newSeq[int](), newSeq[int]())
  result = tmp
```

Since `tmp` is a fully unpacked tuple temporary, direct assignment:
```nim
proc unpack(): (seq[int], seq[int]) =
  let tmp = (newSeq[int](), newSeq[int]())
  result = tmp  # nkFastAsgn, no destructor on tmp
```

**Sources:** [tests/arc/topt_no_cursor.nim:1-100](), [tests/arc/tmovebug.nim:1-200](), [tests/destructor/tmove_objconstr.nim:1-100]()

---

