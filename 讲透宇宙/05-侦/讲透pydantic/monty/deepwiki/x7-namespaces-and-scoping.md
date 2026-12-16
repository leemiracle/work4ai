<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Namespaces and Scoping · fetched 2026-11-25 -->

# Namespaces and Scoping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty-fixture/src/lib.rs](crates/monty-fixture/src/lib.rs)
- [crates/monty-js/__test__/file_imports.spec.ts](crates/monty-js/__test__/file_imports.spec.ts)
- [crates/monty-types/src/import.rs](crates/monty-types/src/import.rs)
- [crates/monty-types/tests/import.rs](crates/monty-types/tests/import.rs)
- [crates/monty/src/bytecode/vm/module_finder.rs](crates/monty/src/bytecode/vm/module_finder.rs)
- [crates/monty/src/namespace.rs](crates/monty/src/namespace.rs)
- [crates/monty/src/types/module.rs](crates/monty/src/types/module.rs)
- [crates/monty/tests/file_import.rs](crates/monty/tests/file_import.rs)

</details>



This page explains how Monty implements Python's variable scoping rules (LEGB), manages namespaces during execution, supports closures through cell variables, and handles module resolution, discovery, and imports. Namespaces are the runtime storage for variable bindings, while scoping determines which namespace a variable access should use.

For information about the name resolution and preparation phase that analyzes scopes before compilation, see [3.2.2 Name Resolution and Preparation](). For details on how functions define their namespace layout, see [3.5.1 Arguments and Signatures]().

---

## LEGB Scoping Model

Monty implements Python's LEGB (Local-Enclosing-Global-Builtin) scoping rules. Variable lookups follow this order:

1.  **Local (L)**: Variables in the current function's namespace.
2.  **Enclosing (E)**: Variables captured from enclosing function scopes (closures).
3.  **Global (G)**: Module-level variables.
4.  **Builtin (B)**: Built-in functions and types (e.g., `len`, `int`).

The scope for each variable is determined at compile time during the prepare phase [crates/monty/src/prepare.rs:71-79](). The `NameScope` enum tracks which scope category a variable belongs to:

```rust
// NameScope enum from crates/monty/src/expressions.rs
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, serde::Serialize, serde::Deserialize)]
pub enum NameScope {
    /// Variable is in the current frame's local namespace (assigned somewhere in this function).
    #[default]
    Local,
    /// Variable is in the module-level global namespace.
    Global,
    /// Variable accessed through a cell (heap-allocated container).
    Cell,
    /// Comprehension target stored in the frame's anonymous comp-var region.
    CompVar,
}
```

### Variable Scope Resolution

The following diagram shows how the system maps a source-level variable reference to a specific runtime access strategy.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        VarRef["ExprName"]
    end

    subgraph "PreparationSpace"
        PreparePhase["get_id"]
        NameScopeEnum["NameScope"]
        GlobalsRef["GlobalsRef"]
    end

    subgraph "CodeEntitySpace"
        Local["LocalScope"]
        Global["GlobalScope"]
        Cell["CellScope"]
        CompVar["CompVarScope"]
        
        LoadLocal["LoadLocal"]
        StoreLocal["StoreLocal"]
        LoadGlobal["LoadGlobal"]
        StoreGlobal["StoreGlobal"]
        LoadCell["LoadCell"]
        StoreCell["StoreCell"]
    end
    
    VarRef --> PreparePhase
    PreparePhase --> GlobalsRef
    PreparePhase --> NameScopeEnum
    NameScopeEnum --> Local
    NameScopeEnum --> Global
    NameScopeEnum --> Cell
    NameScopeEnum --> CompVar
    
    Local --> LoadLocal
    Local --> StoreLocal
    Global --> LoadGlobal
    Global --> StoreGlobal
    Cell --> LoadCell
    Cell --> StoreCell
```

Sources: [crates/monty/src/expressions.rs:19-47](), [crates/monty/src/prepare.rs:29-43](), [crates/monty/src/prepare.rs:128-150]().

---

## Namespace Storage Model

Monty uses a **stack-based namespace model** where function locals live directly on the VM's operand stack. This design integrates variable storage with the execution stack for cache locality and fast access.

### VM Stack Layout

The `VM` manages a unified stack for operands and local variables. Function invocation pushes a `CallFrame` tracking the `stack_base` for locals. Module-level variables do not reside on the stack but live in a `globals` vector.

```mermaid
graph TB
    subgraph "VMRuntimeState"
        Stack["VMStackVec"]
        Globals["VMGlobalsVec"]
    end
    
    subgraph "StackMemoryLayout"
        Func1Locals["Func1Locals"]
        Func1Operands["Func1Operands"]
        Func2Locals["Func2Locals"]
    end
    
    Stack --> Func1Locals
    Func1Locals --> Func1Operands
    Func1Operands --> Func2Locals
```

Sources: [crates/monty/src/namespace.rs:1-11](), [crates/monty/src/prepare.rs:51-69]().

### Variable Access by Scope

Each variable reference uses a `NamespaceId` which wraps a `u16` index for slot-based variable access [crates/monty/src/namespace.rs:7-33]().

| Scope   | Access                         | Location                           | Reference Code |
| ------- | ------------------------------ | -------------------------------- | -------------- |
| Local   | `LoadLocal`/`StoreLocal`       | In current function frame stack   | [crates/monty/src/expressions.rs:21-25]() |
| Global  | `LoadGlobal`/`StoreGlobal`     | Module-level global vector        | [crates/monty/src/expressions.rs:26-27]() |
| Cell    | `LoadCell`/`StoreCell`         | Access through `HeapData::Cell`  | [crates/monty/src/expressions.rs:28-36]() |
| CompVar | `LoadCompVar`/`StoreCompVar`   | Frame's anonymous comp-var region | [crates/monty/src/expressions.rs:37-46]() |

Sources: [crates/monty/src/expressions.rs:49-61](), [crates/monty/src/namespace.rs:1-33]().

---

## Closure Implementation

Closures enable nested functions to capture and use variables from enclosing scopes. Monty implements closures using **cell variables**, which are heap-allocated containers ensuring captured variables have consistent identities shared across scopes [crates/monty/src/expressions.rs:28-36]().

### Cell vs. Free Variables

Closures depend on two complementary concepts:
- **Cell variables**: Slots created by a function for variables that are referenced in nested functions.
- **Free variables**: References inside a nested function that point back to cell variables in the enclosing scope.

### Function Namespace Layout for Closure Support

The layout of local variables and closure cells in the function namespace is managed via explicit slots in the `Function` struct [crates/monty/src/function.rs:35-54]():
- `free_var_enclosing_slots`: Slots in the enclosing frame to read cells from at definition time [crates/monty/src/function.rs:42-46]().
- `free_var_slots`: Slots in this frame where captured cells are installed at call time [crates/monty/src/function.rs:47-50]().
- `cell_var_slots`: Slots in this frame for owned cells (locals captured by nested functions) [crates/monty/src/function.rs:51-54]().

Sources: [crates/monty/src/function.rs:15-33](), [crates/monty/src/function.rs:35-73]().

---

## Runtime Namespace Management

### Limits and Constraints

The bytecode format imposes specific limits on namespace sizes to ensure compact encoding:
- **NamespaceId Storage**: `NamespaceId` uses a `u16` underlying type, capping distinct namespace slots at 65,535 per scope [crates/monty/src/namespace.rs:7-11]().
- **Namespace Overflow**: Exceeding this limit results in a syntax error or compilation failure [crates/monty/src/namespace.rs:14-20]().

### Name Resolution (Prepare Phase)

The `Prepare` state machine transforms parsed AST into a prepared form by resolving identifiers to `NamespaceId` [crates/monty/src/prepare.rs:128-150]().
- **Initial Globals**: Embedder-supplied names are allocated the first contiguous block of global slots [crates/monty/src/prepare.rs:110-126]().
- **GlobalsRef**: A live mutable handle to the module's name map allows inner functions to allocate global slots eagerly when a `global` declaration or implicit global read is discovered [crates/monty/src/prepare.rs:19-31]().

Sources: [crates/monty/src/prepare.rs:19-43](), [crates/monty/src/prepare.rs:109-126](), [crates/monty/src/namespace.rs:7-20]().

---

## Module System, Module Finder, and Imports

Monty manages modules via the `Module` and `FileModule` structures, supporting both bundled built-in modules (e.g., `sys`, `typing`) and dynamically imported `.py` files [crates/monty/src/types/module.rs:16-47]().

### Module Representation

- **Bundled Modules**: Have an interned name and an attribute dictionary managed directly by the runtime [crates/monty/src/types/module.rs:25-33]().
- **File Modules**: Represented by `FileModule`, containing an owned module namespace (`HeapId`) and a virtual origin path (`String`) [crates/monty/src/types/module.rs:40-47]().

### Module Discovery and Import Flow

When executing an `import` statement for a non-bundled module, the VM performs an import resolution process via `PendingImport` [crates/monty/src/bytecode/vm/module_finder.rs:61-86]():
1. **Cache Check**: The VM checks `self.modules` for an existing loaded module [crates/monty/src/bytecode/vm/module_finder.rs:102-105]().
2. **OS Suspension**: If not cached, the VM suspends execution by returning `CallResult::OsCallWithEffect` with an `OsFunctionCall::Import` containing `ImportArgs` (module name and search path directories) [crates/monty/src/bytecode/vm/module_finder.rs:77-86](), [crates/monty-types/src/import.rs:23-36]().
3. **Host Search**: The host evaluates candidate files (`name/__init__.py`, `name.py`) across the search path directories (up to `MAX_SEARCH_DIRS`) using `find_module_file` [crates/monty-types/src/import.rs:17-21](), [crates/monty-types/src/import.rs:76-87]().
4. **Resumption**: The host responds with a `ModuleFile` containing the source text, which is compiled and executed in its own file namespace [crates/monty/src/bytecode/vm/module_finder.rs:9-9](), [crates/monty-types/src/import.rs:111-120]().

Sources: [crates/monty/src/types/module.rs:16-91](), [crates/monty/src/bytecode/vm/module_finder.rs:61-114](), [crates/monty-types/src/import.rs:23-88]().

---

# Summary Diagram: From Source Variable to Runtime Storage

```mermaid
graph TD
    SourceVar["ExprName"]
    Prepare["PreparePhase"]
    IdentifyScope["AssignNameScopeAndNamespaceId"]
    FunctionMeta["FunctionMetadata"]
    BytecodeEmission["BytecodeEmission"]
    
    subgraph "RuntimeStorage"
        VmStack["VmStackLocals"]
        GlobalsVec["GlobalsVector"]
        HeapCells["HeapCells"]
    end
    
    SourceVar --> Prepare
    Prepare --> IdentifyScope
    IdentifyScope --> FunctionMeta
    IdentifyScope --> BytecodeEmission
    
    BytecodeEmission -.-> VmStack
    BytecodeEmission -.-> GlobalsVec
    BytecodeEmission -.-> HeapCells
```

Sources: [crates/monty/src/prepare.rs:71-79](), [crates/monty/src/function.rs:35-73](), [crates/monty/src/expressions.rs:11-47]().

---

