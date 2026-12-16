<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · extra page Lambda Lifting and Closures · fetched 2026-11-17 -->

# Lambda Lifting and Closures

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



This document describes the lambda lifting transformation in the Nim compiler, which converts nested procedures that capture variables from their enclosing scopes into top-level procedures with explicit environment parameters. This transformation enables closure support by moving captured variables to heap-allocated environment objects.

For information about closure iterators specifically (which involve state machine transformations with yield statements), see the detailed treatment in [Closure Iterators](#2.4.2). For destructor injection and memory management of closures, see [Destructor Injection and Move Optimization](#2.4.3).

## Purpose and Scope

Lambda lifting solves the problem of nested functions accessing variables from outer scopes. In Nim, when a nested procedure captures variables from its parent, those variables must outlive the parent's stack frame. The lambda lifting pass:

1. Identifies which variables are captured by nested procedures
2. Creates environment objects (heap-allocated records) to hold captured variables
3. Transforms nested procedures to take an explicit environment parameter
4. Converts procedure references into closure pairs `(function, environment)`

This transformation occurs in the AST transformation phase, after semantic analysis and before code generation.

**Sources:** [compiler/lambdalifting.nim:1-110](), [compiler/transf.nim:10-20]()

## Core Concepts

### Closure Representation

A closure in Nim is represented as a pair `(function_pointer, environment_pointer)`. At the AST level, this is an `nkClosure` node with two children: the function symbol and the environment reference.

```mermaid
graph TB
    Closure["nkClosure node"]
    FuncPtr["Function Symbol<br/>(nkSym or nkHiddenSubConv)"]
    EnvPtr["Environment Reference<br/>(nkSym or nkNilLit)"]
    
    Closure --> FuncPtr
    Closure --> EnvPtr
    
    EnvPtr -.-> EnvObj["Environment Object<br/>(tyRef tyObject)"]
    EnvObj --> Field1["Captured Variable 1"]
    EnvObj --> Field2["Captured Variable 2"]
    EnvObj --> UpField[":up field<br/>(link to parent env)"]
```

**Sources:** [compiler/lambdalifting.nim:219-232](), [compiler/transf.nim:530-544]()

### Environment Objects

Environment objects are heap-allocated reference types (`tyRef`) containing fields for each captured variable. They are created using `createEnvObj`:

- **Object Type**: `tyObject` with fields for captured variables
- **Reference Type**: Wrapped in `tyRef` (or `tyOwned` with `--newruntime`)
- **Special Fields**: 
  - `:state` for closure iterators (first field, used by C codegen)
  - `:up` for accessing parent environments in nested closures

**Sources:** [compiler/lambdalifting.nim:151-156](), [compiler/lowerings.nim:146-159]()

### Hidden Environment Parameter

Each closure receives a hidden parameter named `:envP` that provides access to its environment:

| Aspect | Details |
|--------|---------|
| Parameter Name | `:envP` (constant `paramName`) |
| Type | `tyRef tyObject` (the environment type) |
| Position | Last parameter in the parameter list |
| Flags | `sfFromGeneric` flag is set |
| Access Pattern | Dereferenced to access environment fields |

**Sources:** [compiler/lambdalifting.nim:124-127](), [compiler/lambdalifting.nim:167-186]()

## The Lambda Lifting Process

### Overview

```mermaid
graph TB
    Input["AST after<br/>Semantic Analysis"]
    
    subgraph Detection["Detection Pass (DetectionPass)"]
        Analyze["detectCapturedVars<br/>Traverse AST"]
        MarkClosure["markAsClosure<br/>Set tfCapturesEnv"]
        CreateEnvType["getEnvTypeForOwner<br/>Create environment type"]
        AddFields["addField<br/>Add captured vars to env"]
        CreateUpField["createUpField<br/>Link parent environments"]
    end
    
    subgraph Lifting["Lifting Pass (LiftingPass)"]
        CreateEnv["rawClosureCreation<br/>Allocate environment"]
        Transform["liftCapturedVars<br/>Replace var access"]
        GenClosure["symToClosure<br/>Create closure pairs"]
    end
    
    Output["Transformed AST<br/>with closures"]
    
    Input --> Analyze
    Analyze --> MarkClosure
    MarkClosure --> CreateEnvType
    CreateEnvType --> AddFields
    AddFields --> CreateUpField
    CreateUpField --> CreateEnv
    CreateEnv --> Transform
    Transform --> GenClosure
    GenClosure --> Output
```

**Sources:** [compiler/lambdalifting.nim:297-517](), [compiler/lambdalifting.nim:518-795]()

### Detection Pass

The detection pass (`DetectionPass`) analyzes the AST to determine which variables are captured and what environment types are needed. It builds a mapping from owner symbols to environment types.

**Key Data Structure:**

```
DetectionPass:
  - processed: IntSet          # Already processed symbols
  - capturedVars: IntSet       # Variables that need lifting
  - ownerToType: Table[int, PType]  # Owner -> environment type
  - somethingToDo: bool        # Whether lifting is needed
  - graph: ModuleGraph
  - idgen: IdGenerator
```

**Key Functions:**

- `initDetectionPass`: Initialize the detection context
- `detectCapturedVars(n, owner, c)`: Recursively analyze AST node `n`
- `markAsClosure(g, owner, n)`: Mark procedure as closure (set `tfCapturesEnv`)
- `getEnvTypeForOwner(c, owner, info)`: Get or create environment type
- `addClosureParam(c, fn, info)`: Add `:envP` parameter to function

**Algorithm:**

1. Traverse AST looking for symbol references (`nkSym`)
2. For each symbol, check if it's an interesting variable (local, non-global)
3. If variable owner differs from current owner, it's captured
4. Create environment type for owner if not exists
5. Add captured variable as field to environment object
6. Create `:up` fields to link nested environments
7. Add hidden `:envP` parameter to closures

**Sources:** [compiler/lambdalifting.nim:297-517]()

### Lifting Pass

The lifting pass (`LiftingPass`) performs the actual transformation, replacing variable accesses with environment accesses and creating closure values.

**Key Data Structure:**

```
LiftingPass:
  - processed: IntSet                    # Already processed symbols
  - envVars: Table[int, PNode]           # Owner -> env var node
  - inContainer: int                     # Nesting level
  - unownedEnvVars: Table[int, PNode]    # For --newruntime
```

**Key Functions:**

- `rawClosureCreation(owner, d, c, info)`: Create and initialize environment
- `liftCapturedVars(n, owner, d, c)`: Transform AST to use environments
- `accessViaEnvParam(g, n, owner)`: Access captured var via `:envP`
- `accessViaEnvVar(n, owner, d, c)`: Access via local env variable
- `symToClosure(n, owner, d, c)`: Convert proc symbol to closure pair

**Algorithm:**

1. For each function that needs an environment:
   - Create env variable declaration
   - Add `new(env)` or `genCreateEnv(env)` call
   - Assign captured parameters to env fields
   - Set up `:up` field to parent environment
2. Transform variable accesses:
   - Replace captured var with `env.field` access
   - Navigate `:up` chain for nested captures
3. Transform procedure references:
   - Convert `proc_sym` to `(proc_sym, env)`
   - Create `nkClosure` node with environment

**Sources:** [compiler/lambdalifting.nim:518-795]()

## Closure Creation Examples

### Simple Closure

**Original Code:**
```nim
proc outer() =
  var x = 0
  proc inner() = echo x
  inner()
```

**After Lambda Lifting (conceptual):**

```mermaid
graph TB
    subgraph "Transformed outer()"
        EnvDecl["var :env: ref EnvObj<br/>new(:env)<br/>:env.x = 0"]
        InnerCall["inner(:env)"]
    end
    
    subgraph "Transformed inner(:envP)"
        Access["echo :envP.x"]
    end
    
    EnvDecl --> InnerCall
    InnerCall -.calls.-> Access
    
    subgraph "EnvObj Type"
        XField["x: int"]
    end
```

**Sources:** [compiler/lambdalifting.nim:22-73]()

### Nested Closures with Up-Chain

When closures are nested multiple levels deep, the `:up` field creates a chain:

```mermaid
graph TB
    A["outer env"]
    B["middle env"]
    C["inner env"]
    
    B -->|":up"| A
    C -->|":up"| B
    
    A -.-> A1["captured from outer"]
    B -.-> B1["captured from middle"]
    C -.-> C1["captured from inner"]
    
    C -->|"access outer var"| B
    B -->|"via :up chain"| A
```

The compiler generates code to traverse this chain: `envP.up.up.var` to access variables from multiple levels up.

**Sources:** [compiler/lambdalifting.nim:350-380](), [compiler/lambdalifting.nim:529-546]()

## Closure Iterators

Closure iterators are iterators with calling convention `ccClosure`. They require special handling because they must maintain state across calls and support `yield` statements.

### State Field

The environment object for a closure iterator always includes a `:state` field as the first field. This field is of type `tyRange` from -1 to 0 initially, and tracks which state the iterator is in.

| State Value | Meaning |
|-------------|---------|
| -1 | Iterator finished |
| 0 | Initial state / first entry |
| N > 0 | Nth state after a yield |

**Sources:** [compiler/lambdalifting.nim:134-149](), [compiler/closureiters.nim:36-41]()

### Integration with Closure Iterators

Lambda lifting occurs before the closure iterator transformation. The sequence is:

1. **Lambda lifting**: Creates environment with `:state` field placeholder
2. **Closure iterator transformation**: Fills in state machine logic (see [Closure Iterators](#2.4.2))

When an iterator references another iterator, `liftIterSym` creates the nested closure:

**Sources:** [compiler/lambdalifting.nim:252-278]()

## Key Operations and Helpers

### Environment Creation

```mermaid
graph LR
    CreateEnvObj["createEnvObj<br/>(creates tyObject)"]
    NewRef["newType(tyRef)<br/>(wraps in reference)"]
    AddField["addField/addUniqueField<br/>(add captured vars)"]
    CreateState["createStateField<br/>(for iterators)"]
    
    CreateEnvObj --> CreateState
    CreateState --> AddField
    AddField --> NewRef
```

Functions:
- `createEnvObj(g, idgen, owner, info)`: Creates the object type
- `createStateField(g, iter, idgen)`: Adds `:state` field for iterators
- `addField(obj, s, cache, idgen)`: Adds captured variable as field
- `addUniqueField(obj, s, cache, idgen)`: Avoids duplicate fields

**Sources:** [compiler/lambdalifting.nim:151-156](), [compiler/lowerings.nim:213-246]()

### Environment Access

Two patterns for accessing environment fields:

1. **Via Parameter** (`accessViaEnvParam`): Used inside the closure itself
   - Access the `:envP` hidden parameter
   - Dereference and get field
   - Traverse `:up` chain if needed

2. **Via Local Variable** (`accessViaEnvVar`): Used in the owner function
   - Access local `:env` variable
   - Used before closure is called

**Sources:** [compiler/lambdalifting.nim:529-546](), [compiler/lambdalifting.nim:696-707]()

### Closure Pair Construction

The `makeClosure` function creates the `nkClosure` node:

```mermaid
graph TB
    MakeClosure["makeClosure(g, idgen, prc, env, info)"]
    
    CreateNode["newNodeIT(nkClosure, info, prc.typ)"]
    AddProc["add(newSymNode(prc))"]
    AddEnv["add(env or nkNilLit)"]
    CreateOps["createTypeBoundOps<br/>(for =copy, =destroy)"]
    
    MakeClosure --> CreateNode
    CreateNode --> AddProc
    AddProc --> AddEnv
    AddEnv --> CreateOps
```

Special case: If `env` is `nil`, a `nkNilLit` is used (for non-capturing closures).

**Sources:** [compiler/lambdalifting.nim:219-232]()

## Integration with Transformations

### Entry Points

Lambda lifting is invoked from the transformer (`transf.nim`) at several points:

| Call Site | Purpose |
|-----------|---------|
| `transformSymAux` | Handle closure-typed symbols and iterators |
| `transformFor` | Lift for-loop with closure iterator |
| `generateThunk` | Create thunk for proc-to-closure conversion |

**Sources:** [compiler/transf.nim:123-180](), [compiler/transf.nim:757-876]()

### For Loop Lifting

For loops with closure iterators need special handling via `liftForLoop`:

```mermaid
graph TB
    ForStmt["nkForStmt<br/>(for x in iter(): body)"]
    
    CheckIter["Check if iter is closure"]
    NoLift["Regular inline"]
    DoLift["lambdalifting.liftForLoop"]
    
    CreateEnv["Create environment for loop vars"]
    TransformIter["Transform iterator call"]
    TransformBody["Transform loop body"]
    
    ForStmt --> CheckIter
    CheckIter -->|"not closure"| NoLift
    CheckIter -->|"is closure"| DoLift
    DoLift --> CreateEnv
    CreateEnv --> TransformIter
    TransformIter --> TransformBody
```

**Sources:** [compiler/transf.nim:757-776](), [compiler/lambdalifting.nim:796-861]()

## Restrictions and Illegal Captures

Not all variables can be captured. The compiler enforces restrictions through `illegalCapture`:

| Restriction | Reason |
|-------------|--------|
| View types (`tyLent`, `tyVar`, `tySink`, `tyOpenArray`) | Would violate memory safety |
| `skResult` | Result variable has special semantics |

When an illegal capture is detected, an error is reported via `localError`.

**Sources:** [compiler/lambdalifting.nim:195-202](), [compiler/lambdalifting.nim:281-295]()

## Backend Considerations

### C/C++ Backend

The C backend generates:
- Environment structs as C structs
- Closure as a struct with function pointer and env pointer
- Access to captured variables via pointer dereference

The `:state` field for iterators must be the first field (C codegen depends on this).

**Sources:** [compiler/closureiters.nim:36-41]()

### JavaScript Backend

With `jsNoLambdaLifting` legacy feature, lambda lifting is disabled for JavaScript to use native closures. Otherwise, the same transformation applies.

**Sources:** [compiler/lambdalifting.nim:233-236](), [compiler/transf.nim:536]()

## Memory Management

Environment objects are reference types, so they participate in memory management:

- **Reference Counting (ARC/ORC)**: Environments are ref-counted
- **Type-Bound Operations**: `createTypeBoundOps` generates `=destroy`, `=copy`, etc.
- **Owned References**: With `--newruntime`, environments can be `tyOwned`

The `sfInjectDestructors` flag is set when type-bound operations are needed.

**Sources:** [compiler/lambdalifting.nim:229-232](), [compiler/lambdalifting.nim:238-244]()

## Summary Flow

```mermaid
graph TB
    Start["AST after<br/>Semantic Analysis"]
    
    Transform["transformBody<br/>(transf.nim)"]
    
    Detect["Detection Pass<br/>detectCapturedVars"]
    
    Decision{{"Closures<br/>needed?"}}
    
    Lift["Lifting Pass<br/>liftCapturedVars"]
    
    CreateClosure["makeClosure<br/>Create closure pairs"]
    
    Done["Transformed AST<br/>Ready for codegen"]
    
    Start --> Transform
    Transform --> Detect
    Detect --> Decision
    Decision -->|"No"| Done
    Decision -->|"Yes"| Lift
    Lift --> CreateClosure
    CreateClosure --> Done
    
    style Decision fill:#fff
```

**Sources:** [compiler/transf.nim:37-39](), [compiler/lambdalifting.nim:297-861]()

---

