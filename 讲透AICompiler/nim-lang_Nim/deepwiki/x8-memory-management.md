<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · extra page Memory Management · fetched 2026-11-17 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/dfa.nim](compiler/dfa.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/injectdestructors.nim](compiler/injectdestructors.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/liftdestructors.nim](compiler/liftdestructors.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [compiler/sempass2.nim](compiler/sempass2.nim)
- [compiler/typeallowed.nim](compiler/typeallowed.nim)
- [compiler/varpartitions.nim](compiler/varpartitions.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/system.nim](lib/system.nim)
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



## Purpose and Scope

This document describes Nim's memory management system, specifically the implementation of ARC (Automatic Reference Counting) and ORC (Owned References Counting). These memory management strategies are implemented through a sophisticated system of type-bound operations and compile-time analysis that automatically inserts memory management calls into the generated code.

The system operates at compile time, analyzing code to determine optimal placement of destructor calls, copy operations, and move operations. For information about the general compilation pipeline, see [Compilation Pipeline](#1.1). For details about AST transformations more broadly, see [AST Transformation](#2.4).

## Type-Bound Operations

Nim's memory management is based on five core type-bound operations that can be defined for any type. These operations are stored as attached operations on the type itself and are invoked automatically by the compiler.

```mermaid
graph TB
    Type["PType<br/>(any user type)"]
    
    Destroy["=destroy<br/>attachedDestructor<br/>Frees resources"]
    Copy["=copy<br/>attachedAsgn<br/>Deep copy"]
    Sink["=sink<br/>attachedSink<br/>Move with destroy source"]
    WasMoved["=wasMoved<br/>attachedWasMoved<br/>Reset moved-from state"]
    Dup["=dup<br/>attachedDup<br/>Duplicate value"]
    
    Type --> Destroy
    Type --> Copy
    Type --> Sink
    Type --> WasMoved
    Type --> Dup
    
    Destroy -.calls.-> WasMoved
    Sink -.calls.-> Destroy
```

**Type-Bound Operation Hooks in System Module**

The `=destroy`, `=copy`, `=sink`, `=wasMoved`, and `=dup` operations are declared in the system module with special compiler magic. These declarations provide the interface that user code can override to customize memory management behavior for specific types.

| Operation | Purpose | When Invoked |
|-----------|---------|--------------|
| `=destroy` | Free resources | End of scope, before reassignment |
| `=copy` | Deep copy | Assignment when not last read |
| `=sink` | Move with destroy | Assignment from temporary or last read |
| `=wasMoved` | Reset state | After value has been moved out |
| `=dup` | Duplicate | Explicit duplication requests |

**Sources:** [lib/system.nim:161-184](), [lib/system.nim:384-418](), [compiler/ast.nim:TTypeAttachedOp](), [compiler/sempass2.nim:128-144]()

## Operation Generation

When a type requires memory management (contains managed memory, has custom destructors, etc.), the compiler automatically generates implementations for the type-bound operations. This process is called "lifting" and is handled by the `liftdestructors` module.

```mermaid
graph TB
    sempass2["sempass2.nim<br/>createTypeBoundOps"]
    
    liftdestructors["liftdestructors.nim<br/>createTypeBoundOps"]
    
    produceSym["produceSym<br/>Create operation symbol"]
    
    fillBody["fillBody<br/>Generate operation body"]
    
    attachedOp["Attached to PType<br/>via TTypeAttachedOp"]
    
    sempass2 -->|"Type needs ops"| liftdestructors
    liftdestructors --> produceSym
    produceSym --> fillBody
    fillBody --> attachedOp
    
    fillBody -->|"For objects"| fillBodyObjTImpl["fillBodyObjTImpl<br/>Handle object fields"]
    fillBody -->|"For tuples"| fillBodyTup["fillBodyTup<br/>Handle tuple elements"]
    fillBody -->|"For sequences"| considerAsgnOrSink["considerAsgnOrSink<br/>Generate sequence ops"]
```

**Operation Lifting Process**

The lifting process examines the type structure recursively:

1. **Detection Phase**: `sempass2.nim` identifies types needing operations when they appear in assignments, parameter passing, or local variable declarations
2. **Symbol Creation**: `produceSym` creates a new symbol for the operation with appropriate signature
3. **Body Generation**: `fillBody` recursively generates the operation body by handling each field/element
4. **Attachment**: The generated operation is attached to the type via `setAttachedOp`

For object types, the destructor calls field destructors in reverse declaration order. For inherited types, the base destructor is called after derived fields are destroyed. The `fillBodyObjTImpl` function handles this logic.

**Sources:** [compiler/sempass2.nim:128-144](), [compiler/liftdestructors.nim:42-46](), [compiler/liftdestructors.nim:58-62](), [compiler/liftdestructors.nim:189-267]()

## Data Flow Analysis

To optimize memory operations, the compiler performs data flow analysis to determine when a variable usage is its "last read". If a usage is provably the last read, the compiler can emit a move operation instead of a copy, avoiding unnecessary duplication.

```mermaid
graph TB
    constructCfg["constructCfg<br/>dfa.nim<br/>Build control flow graph"]
    
    CFG["ControlFlowGraph<br/>seq[Instr]"]
    
    InstrKind["InstrKind<br/>goto, fork, loop, def, use"]
    
    isLastReadImpl["isLastReadImpl<br/>injectdestructors.nim<br/>Analyze variable lifetime"]
    
    Result["Last read decision:<br/>move vs copy"]
    
    constructCfg --> CFG
    CFG --> InstrKind
    InstrKind --> isLastReadImpl
    isLastReadImpl --> Result
    
    use["use instruction<br/>Variable is read"]
    def["def instruction<br/>Variable is written"]
    
    InstrKind --> use
    InstrKind --> def
    
    isLastReadImpl -->|"No more uses"| CanMove["Can move:<br/>genWasMoved"]
    isLastReadImpl -->|"Used again"| MustCopy["Must copy:<br/>genCopy"]
```

**Control Flow Graph Structure**

The control flow graph linearizes the AST into a sequence of instructions that can be analyzed efficiently:

- `goto`: Unconditional jump to destination
- `fork`: Conditional branch (if/case statement)
- `loop`: Backward jump for loops
- `def`: Variable definition/write
- `use`: Variable read/usage

The analysis walks forward from a `use` instruction to determine if any subsequent code path contains another `use` of the same variable. If no path leads to another use before a `def` (redefinition), the usage is a last read.

**Sources:** [compiler/dfa.nim:32-42](), [compiler/injectdestructors.nim:100-164](), [compiler/injectdestructors.nim:171-175]()

## Destructor Injection and Move Optimization

The `injectdestructors` module performs an AST-to-AST transformation that inserts explicit calls to the type-bound operations. This pass runs after semantic analysis but before code generation.

```mermaid
graph TB
    p["p proc<br/>injectdestructors.nim<br/>Main AST traversal"]
    
    moveOrCopy["moveOrCopy<br/>Decide move vs copy"]
    
    isLastRead["isLastRead<br/>Check via DFA"]
    
    genSink["genSink<br/>Generate wasMoved call"]
    genCopy["genCopy<br/>Generate copy call"]
    
    Scope["Scope object<br/>Track locals & cleanup"]
    
    p --> moveOrCopy
    moveOrCopy --> isLastRead
    
    isLastRead -->|"Yes: last read"| genSink
    isLastRead -->|"No: used again"| genCopy
    
    p --> Scope
    
    Scope --> vars["vars: seq[PSym]<br/>Local variables"]
    Scope --> wasMoved["wasMoved: seq[PNode]<br/>Reset calls"]
    Scope --> final["final: seq[PNode]<br/>Destructors"]
```

**Move-to-Copy Decision Process**

At each assignment `x = expr`:

1. Analyze `expr` to determine if it's the last read of its source variable
2. If last read and source is movable: emit `=sink` operation (which calls `=wasMoved` on source)
3. If not last read: emit `=copy` operation
4. Special case for `sink` parameters: always move
5. First writes (detected by `nfFirstWrite` flag): can skip destructor on destination

**Sources:** [compiler/injectdestructors.nim:84-90](), [compiler/injectdestructors.nim:100-175](), [compiler/injectdestructors.nim:237-358]()

## Scope Management

The destructor injection system uses a scope-based approach to manage variable lifetimes. Each lexical scope tracks its local variables and ensures proper cleanup at scope exit.

```mermaid
graph TB
    Scope["Scope<br/>injectdestructors.nim"]
    
    vars["vars: seq[PSym]<br/>Variables declared in scope"]
    wasMoved["wasMoved: seq[PNode]<br/>wasMoved calls to emit"]
    final["final: seq[PNode]<br/>Destructor calls to emit"]
    locals["locals: seq[PSym]<br/>All locals in tree"]
    needsTry["needsTry: bool<br/>Wrap in try-finally"]
    parent["parent: ptr Scope<br/>Enclosing scope"]
    
    Scope --> vars
    Scope --> wasMoved
    Scope --> final
    Scope --> locals
    Scope --> needsTry
    Scope --> parent
    
    ExitScope["Scope Exit Processing"]
    
    ExitScope -->|"1"| DeclareTemps["Declare temporaries"]
    ExitScope -->|"2"| ExecuteBody["Execute scope body"]
    ExitScope -->|"3"| EmitWasMoved["Emit wasMoved calls"]
    ExitScope -->|"4"| EmitDestructors["Emit destructors<br/>reverse order"]
    
    needsTry -->|"true"| TryFinally["Wrap in try-finally"]
```

**Scope Cleanup Order**

When a scope exits, cleanup happens in a specific order:

1. **Temporary Declaration**: Any temporaries created during scope are declared
2. **Body Execution**: The scope's code executes normally
3. **WasMoved Calls**: Variables that were moved-from are reset via `=wasMoved`
4. **Destructor Calls**: Destructors run in reverse order of variable declaration (LIFO)

If `needsTry` is true (because the scope contains operations that might raise exceptions), the destructor calls are wrapped in a `finally` clause to ensure cleanup even on exception paths.

**Sources:** [compiler/injectdestructors.nim:43-52](), [compiler/injectdestructors.nim:669-718]()

## Memory Safety Features

### Cursor Inference

Variables marked with the `{.cursor.}` pragma are excluded from automatic memory management. The compiler tracks cursor variables to prevent accidental use-after-free.

### Uninitialized Variable Tracking

The compiler tracks which variables have been initialized using the `init` field in the `TEffects` object during semantic analysis. Variables must be initialized before use.

### First Write Detection

The `nfFirstWrite` flag marks assignments that are guaranteed to be the first write to a variable in its scope. This allows the compiler to skip destructor calls on the destination, as it contains no valid data yet.

```mermaid
graph TB
    VarDecl["Variable Declaration<br/>var x: T"]
    
    ScopeTracking["scopes: Table[int, int]<br/>sempass2.TEffects<br/>Map var ID to scope"]
    
    FirstWrite["Assignment in same scope<br/>Set nfFirstWrite flag"]
    
    SkipDestructor["Skip =destroy on dest<br/>No valid data yet"]
    
    VarDecl --> ScopeTracking
    ScopeTracking --> FirstWrite
    FirstWrite --> SkipDestructor
    
    InitTracking["init: seq[int]<br/>sempass2.TEffects<br/>Track initialized vars"]
    
    CheckInit["initVar<br/>sempass2.nim<br/>Mark as initialized"]
    
    VarDecl --> InitTracking
    CheckInit --> InitTracking
```

**Sources:** [compiler/sempass2.nim:71-94](), [compiler/sempass2.nim:219-249](), [compiler/injectdestructors.nim:177-179]()

## Configuration and Control

Memory management behavior can be controlled through several mechanisms:

| Mechanism | Effect |
|-----------|--------|
| `--mm:arc` | Enable ARC (Automatic Reference Counting) |
| `--mm:orc` | Enable ORC (adds cycle detection to ARC) |
| `--mm:atomicArc` | Thread-safe variant of ARC |
| `{.cursor.}` pragma | Exclude variable from memory management |
| `sfGeneratedOp` flag | Skip operation generation in procedures with `nodestroy` |
| `nfFirstWrite` flag | Mark first write to optimize away destination destructor |

The memory management mode is stored in `ConfigRef.selectedGC` and checked throughout the compiler to enable or disable memory management features.

**Sources:** [compiler/options.nim:185-198](), [compiler/sempass2.nim:128-144](), [lib/system.nim:128]()

---

