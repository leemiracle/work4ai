<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · extra page Closure Iterators · fetched 2026-11-17 -->

# Closure Iterators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/closureiters.nim](compiler/closureiters.nim)
- [compiler/guards.nim](compiler/guards.nim)
- [compiler/lambdalifting.nim](compiler/lambdalifting.nim)
- [compiler/lowerings.nim](compiler/lowerings.nim)
- [compiler/semparallel.nim](compiler/semparallel.nim)
- [compiler/transf.nim](compiler/transf.nim)
- [lib/pure/concurrency/threadpool.nim](lib/pure/concurrency/threadpool.nim)
- [lib/system/embedded.nim](lib/system/embedded.nim)
- [tests/async/t23602.nim](tests/async/t23602.nim)
- [tests/destructor/tuse_ownedref_after_move.nim](tests/destructor/tuse_ownedref_after_move.nim)
- [tests/iter/titer_issues.nim](tests/iter/titer_issues.nim)
- [tests/iter/tyieldintry.nim](tests/iter/tyieldintry.nim)

</details>



## Purpose and Scope

This page describes the closure iterator transformation pass in the Nim compiler, which converts iterators with `{.closure.}` calling convention into state machines. This transformation enables iterators to be paused and resumed, supporting the `yield` statement and exception handling within iterators. For general closure creation and environment management, see [Lambda Lifting and Closures](#2.4.1). For memory management in transformed code, see [Destructor Injection and Move Optimization](#2.4.3).

**Sources:** [compiler/closureiters.nim:1-139]()

## Overview

Closure iterators in Nim are iterators that can be stored, passed around, and resumed later. The compiler transforms these iterators by splitting their body into multiple states at each `yield` statement, creating a state machine controlled by a `:state` field in the closure environment.

```mermaid
graph TB
    Source["Source: Closure Iterator<br/>with yield statements"]
    Transform["closureiters.nim<br/>State Splitting"]
    StateMachine["State Machine Code<br/>case :state of..."]
    LambdaLift["lambdalifting.nim<br/>Environment Creation"]
    CodeGen["Code Generation<br/>(cgen.nim/jsgen.nim)"]
    
    Source --> Transform
    Transform --> StateMachine
    StateMachine --> LambdaLift
    LambdaLift --> CodeGen
    
    Transform -.-> StateVar[":state field<br/>(first in env)"]
    Transform -.-> ExcSupport[":curExcLevel<br/>:finallyPath<br/>exception table"]
```

**Sources:** [compiler/closureiters.nim:1-139](), [compiler/transf.nim:39](), [compiler/lambdalifting.nim:134-165]()

## Basic State Machine Transformation

The core transformation splits the iterator body at each `yield` statement, creating a separate state for each segment of code. Each state is assigned a numeric label starting from 0, and execution flow is controlled by the `:state` variable.

### Transformation Example

Given this closure iterator:

```nim
iterator example(): int {.closure.} =
  echo "start"
  yield 1
  echo "middle"
  yield 2
  echo "end"
```

The transformer creates this structure:

```mermaid
graph TB
    Entry["Entry: :state = 0"]
    State0["State 0:<br/>echo 'start'<br/>:state = 1<br/>return 1"]
    State1["State 1:<br/>echo 'middle'<br/>:state = 2<br/>return 2"]
    State2["State 2:<br/>echo 'end'<br/>:state = -1"]
    StateNeg1["State -1:<br/>Finished<br/>return"]
    
    Entry --> State0
    State0 -->|next call| State1
    State1 -->|next call| State2
    State2 -->|next call| StateNeg1
```

**Sources:** [compiler/closureiters.nim:14-38]()

## Key Data Structures

### Context (Ctx)

The transformation context tracks all information needed during the state splitting process:

| Field | Type | Purpose |
|-------|------|---------|
| `g` | `ModuleGraph` | Access to compiler graph |
| `fn` | `PSym` | The iterator being transformed |
| `states` | `seq[State]` | Accumulated states during transformation |
| `stateLoopLabel` | `PSym` | Label for breaking between states |
| `hasExceptions` | `bool` | Whether iterator contains yield in try |
| `curExcLandingState` | `PNode` | Current exception handler state |
| `finallyPathStack` | `seq[FinallyTarget]` | Stack of finally blocks |
| `tmpResultSym` | `PSym` | Temp for return values in finally |
| `curExcLevelSym` | `PSym` | Current exception nesting level |
| `finallyPathSym` | `PSym` | Array controlling finally exit paths |

**Sources:** [compiler/closureiters.nim:163-180]()

### State Object

Each state represents a code segment between yields:

| Field | Type | Purpose |
|-------|------|---------|
| `label` | `PNode` | Integer literal state index |
| `body` | `PNode` | Code to execute in this state |
| `excLandingState` | `PNode` | Exception handler for this state |
| `inlinable` | `bool` | Whether state can be inlined |
| `deletable` | `bool` | Whether state can be eliminated |

**Sources:** [compiler/closureiters.nim:156-162]()

## Exception Handling

When a closure iterator contains a `yield` inside a `try` block, the transformation becomes significantly more complex. The system generates exception tables, tracks exception levels, and manages finally block execution paths.

```mermaid
graph TB
    subgraph "Exception Support Infrastructure"
        ExcTable["Exception Table<br/>exceptionTable[stateIdx] = handlerStateIdx"]
        CurExcLevel[":curExcLevel env field<br/>tracks exception nesting"]
        FinallyPath[":finallyPath env field<br/>array of exit states"]
        TmpResult[":tmpResult env field<br/>stores return value"]
    end
    
    subgraph "State Wrapping"
        OuterTry["Outer try block<br/>wraps entire state machine"]
        CatchBlock["Catch block<br/>:state = exceptionTable[:state]<br/>:tmp = getCurrentException()"]
        PushExc["pushCurrentException(:tmp)"]
    end
    
    ExcTable --> CatchBlock
    CurExcLevel --> FinallyExit["Finally exit logic"]
    FinallyPath --> FinallyExit
    TmpResult --> ReturnInFinally["Return in finally"]
    
    OuterTry --> CatchBlock
    CatchBlock --> PushExc
```

**Sources:** [compiler/closureiters.nim:58-139]()

### Exception Table

The exception table is a compile-time constant array mapping each state index to its exception landing state. This allows the runtime exception handler to jump to the correct `except` or `finally` block.

- States in `try` blocks → exception table points to `except` or `finally` state
- States in `except` blocks → exception table points to `finally` state  
- States in `finally` blocks → exception table points to next finally or 0
- Other states → exception table entry is 0 (no handler)

**Sources:** [compiler/closureiters.nim:59-66]()

### Finally Path Management

The `:finallyPath` array controls how finally blocks exit. Each entry corresponds to a finally nesting level and stores the state to jump to after the finally completes:

| Situation | `:finallyPath[level]` Value |
|-----------|---------------------------|
| Normal flow | State after finally |
| Exception caught in except | State after finally |
| Return statement | 0 (special exit marker) |
| Break statement | Target block's exit state |

**Sources:** [compiler/closureiters.nim:67-70](), [compiler/closureiters.nim:229-243]()

### Exception Level Tracking

The `:curExcLevel` field tracks exception nesting depth:

```mermaid
graph LR
    A["Enter try block<br/>set :finallyPath"] --> B["Exception raised"]
    B --> C["Catch handler<br/>dec :curExcLevel"]
    C --> D{":curExcLevel == 0?"}
    D -->|Yes| E["No outer exception<br/>can proceed normally"]
    D -->|No| F["Outer exception active<br/>must re-raise"]
```

**Sources:** [compiler/closureiters.nim:68](), [compiler/closureiters.nim:245-249](), [compiler/closureiters.nim:301-314]()

## Return Statement Transformation

Return statements within try/except/finally blocks require special handling to ensure all finally blocks execute before exiting:

### Return in Try/Except/Finally

Original code:
```nim
iterator example(): int {.closure.} =
  try:
    yield 1
    return 5
  finally:
    echo "cleanup"
```

Transformed to:
1. Store return value: `:tmpResult = 5`
2. Set finally paths: `:finallyPath[0] = 0` (bottom finally exits)
3. Jump to innermost finally state
4. Finally checks `:finallyPath` and exits or continues

**Sources:** [compiler/closureiters.nim:82-88](), [compiler/closureiters.nim:211-214]()

## Statement List Expression Lowering

When a `nkStmtListExpr` contains a `yield`, it must be lowered into separate statements before state splitting can proceed:

Before lowering:
```nim
let x = (yield 1; 2)
if x == 2:
  yield 3
```

After lowering:
```nim
yield 1
:tmpSlLower = 2
let x = :tmpSlLower
if x == 2:
  yield 3
```

**Sources:** [compiler/closureiters.nim:42-57](), [compiler/closureiters.nim:280-286](), [compiler/closureiters.nim:461-560]()

## Implementation Details

### State Creation and Management

```mermaid
graph TB
    NewState["newState(ctx, body, label)<br/>Creates State object"]
    AddToSeq["Add to ctx.states seq"]
    SetExcLanding["Set excLandingState<br/>from ctx.curExcLandingState"]
    
    NewState --> AddToSeq
    NewState --> SetExcLanding
    
    StateAccess["newStateAccess(ctx)<br/>Generates :state field access"]
    StateAssign["newStateAssgn(ctx, toValue)<br/>Generates :state = X"]
    
    StateAccess -.->|used by| StateAssign
```

**Sources:** [compiler/closureiters.nim:187-194](), [compiler/closureiters.nim:253-261]()

### Environment Variable Management

The transformation creates several special environment variables when needed:

| Variable | Created When | Purpose |
|----------|--------------|---------|
| `:state` | Always | Current state index (first field in env) |
| `:tmpResult` | Return in try/finally | Store return value |
| `:curExcLevel` | Yield in try | Track exception depth |
| `:finallyPath` | Finally with yield | Control finally exit paths |
| `:tmpSlLowerN` | StmtListExpr with yield | Temporary for expression results |

**Sources:** [compiler/closureiters.nim:196-248]()

### State Loop Structure

The final transformed iterator body is wrapped in a labeled loop that allows jumping between states:

```mermaid
graph TB
    EnterIter["Enter Iterator"]
    StateLoop["while true:<br/>:stateLoop"]
    CaseStmt["case :state"]
    State0["of 0: ..."]
    State1["of 1: ..."]
    StateN["of N: ..."]
    ElseReturn["else: return"]
    BreakLoop["break :stateLoop"]
    
    EnterIter --> StateLoop
    StateLoop --> CaseStmt
    CaseStmt --> State0
    CaseStmt --> State1
    CaseStmt --> StateN
    CaseStmt --> ElseReturn
    
    State0 -.->|may contain| BreakLoop
    State1 -.->|may contain| BreakLoop
    StateN -.->|may contain| BreakLoop
    
    BreakLoop --> StateLoop
```

**Sources:** [compiler/closureiters.nim:1012-1106]()

## Integration with Compiler Pipeline

Closure iterator transformation is called from the general AST transformer (`transf.nim`) and integrates with lambda lifting:

```mermaid
graph TB
    subgraph "Semantic Analysis (sempass2.nim)"
        SemPass["Type checking<br/>Effect analysis"]
        CreateOps["createTypeBoundOps<br/>for closure types"]
    end
    
    subgraph "AST Transformation (transf.nim)"
        TransformSym["transformSym checks<br/>if s.kind == skIterator"]
        CheckCC["if s.typ.callConv == ccClosure"]
        LiftIter["liftIterSym"]
    end
    
    subgraph "Closure Iterator Transform (closureiters.nim)"
        TransformBody["transformBody<br/>with {useCache}"]
        SplitStates["Split body at yields"]
        GenStates["Generate state machine"]
        WrapException["Wrap in exception handler<br/>if hasExceptions"]
    end
    
    subgraph "Lambda Lifting (lambdalifting.nim)"
        CreateEnv["createEnvObj<br/>adds :state field first"]
        AddEnvParam["addHiddenParam<br/>:envP parameter"]
        CreateClosure["makeClosure<br/>(proc, env) tuple"]
    end
    
    SemPass --> CreateOps
    CreateOps --> TransformSym
    TransformSym --> CheckCC
    CheckCC -->|Yes| LiftIter
    LiftIter --> TransformBody
    
    TransformBody --> SplitStates
    SplitStates --> GenStates
    GenStates --> WrapException
    
    WrapException --> CreateEnv
    CreateEnv --> AddEnvParam
    AddEnvParam --> CreateClosure
```

**Sources:** [compiler/transf.nim:123-133](), [compiler/lambdalifting.nim:134-165](), [compiler/lambdalifting.nim:252-277](), [compiler/closureiters.nim:951-1106]()

### State Field Position

The `:state` field is always the first field in the closure environment object. This is a requirement that the C code generator depends on for correct closure iterator operation:

**Sources:** [compiler/closureiters.nim:39-40](), [compiler/lambdalifting.nim:144-156]()

## Special Cases and Optimizations

### Control Flow Statements

Break and continue statements within loops that contain yields require special handling:

- **Break**: Must check if breaking out of a loop or block, may need to trigger finally blocks
- **Continue**: Converted to break with appropriate state transitions
- **Return**: Must execute all finally blocks in reverse order before exiting

**Sources:** [compiler/closureiters.nim:749-824]()

### Nested Iterators

When a closure iterator calls another closure iterator, each maintains its own state:

```mermaid
graph TB
    OuterIter["Outer Iterator<br/>:state in outer :env"]
    InnerIter["Inner Iterator<br/>:state in inner :env"]
    OuterCallsInner["Outer yields from inner"]
    
    OuterIter --> OuterCallsInner
    OuterCallsInner --> InnerIter
    InnerIter -.->|separate state| OuterIter
```

**Sources:** [tests/iter/titer_issues.nim:215-224]()

### Inlining and Deletion

Some states can be optimized away:

- **Inlinable states**: Simple states with no branches that can be merged with previous state
- **Deletable states**: Empty states that just jump to next state

**Sources:** [compiler/closureiters.nim:156-162]()

## Testing and Validation

Key test cases demonstrate the transformation correctness:

| Test File | Coverage |
|-----------|----------|
| `tests/iter/tyieldintry.nim` | Exception handling with yields |
| `tests/iter/titer_issues.nim` | Various iterator patterns and edge cases |
| `tests/async/t23602.nim` | Async/await interaction with exceptions |

**Sources:** [tests/iter/tyieldintry.nim:1-47](), [tests/iter/titer_issues.nim:1-47]()

---

