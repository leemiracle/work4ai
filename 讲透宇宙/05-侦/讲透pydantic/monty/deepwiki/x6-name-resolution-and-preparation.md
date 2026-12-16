<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Name Resolution and Preparation · fetched 2026-11-25 -->

# Name Resolution and Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty/src/bytecode/builder.rs](crates/monty/src/bytecode/builder.rs)
- [crates/monty/src/bytecode/compiler.rs](crates/monty/src/bytecode/compiler.rs)
- [crates/monty/src/bytecode/op.rs](crates/monty/src/bytecode/op.rs)
- [crates/monty/src/expressions.rs](crates/monty/src/expressions.rs)
- [crates/monty/src/namespace.rs](crates/monty/src/namespace.rs)
- [crates/monty/src/parse.rs](crates/monty/src/parse.rs)
- [crates/monty/src/prepare.rs](crates/monty/src/prepare.rs)
- [crates/monty/tests/parse_errors.rs](crates/monty/tests/parse_errors.rs)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the **prepare phase** of the compilation pipeline: the step that transforms a parsed AST (`ParseNode` tree) into a fully scope-resolved `PreparedNode` tree, assigning every variable reference an integer namespace slot index and a `NameScope` classification. For the preceding parse phase, see [Parser (3.2.1)](). For the subsequent compilation phase, see [Bytecode Compiler (3.2.3)](). For how namespace slots are utilized at runtime, see [Namespaces and Scoping (3.3.4)]().

---

## Position in the Compilation Pipeline

The prepare phase follows parsing and precedes compilation. It acts as a pure transformation step, converting parsing output into a scoped AST enriched with metadata necessary for efficient bytecode generation and runtime execution.

```mermaid
flowchart LR
    A["parse()\n(crates/monty/src/parse.rs)"]
    B["ParseResult\n(nodes: Vec&lt;ParseNode&gt;\ninterner: InternerBuilder)"]
    C["prepare()\nprepare_with_existing_names()\n(crates/monty/src/prepare.rs)"]
    D["PrepareResult\n(nodes: Vec&lt;PreparedNode&gt;\nglobals: NameMap\ninterner: InternerBuilder)"]
    E["Compiler::compile_module()\n(crates/monty/src/bytecode/compiler.rs)"]

    A --> B --> C --> D --> E
```
Sources: [crates/monty/src/prepare.rs:52-117](), [crates/monty/src/bytecode/compiler.rs:1-9]()

---

## Key Data Structures

### `ParseNode` vs `PreparedNode`

Both `ParseNode` and `PreparedNode` are specializations of the generic `Node<F>` enum defined in `crates/monty/src/expressions.rs`. The key difference lies in the payload type associated with function definitions:

| Form           | Type alias         | Function Payload           | Name Resolution State                                                |
|----------------|--------------------|----------------------------|--------------------------------------------------------------------|
| After Parsing  | `ParseNode`      | `RawFunctionDef`            | Identifiers have unresolved `name_id`s, no `NamespaceId` assigned |
| After Preparation | `PreparedNode` | `PreparedFunctionDef`        | Identifiers have resolved `NamespaceId` and scoped `NameScope`    |

Sources: [crates/monty/src/parse.rs:141-156](), [crates/monty/src/expressions.rs:527-531]()

### `NameScope`

The `NameScope` enum characterizes variable references at compile-time based on Python's scoping rules, assigned during the prepare phase:

| Variant          | Meaning                                                           | Usage Context                      |
|------------------|-------------------------------------------------------------------|--------------------------------------------|
| `Local`          | Variable assigned within current function scope                   | `LoadLocal` / `StoreLocal`                  |
| `Global`         | Module-level variable                                              | `LoadGlobal` / `StoreGlobal`                |
| `Cell`           | Variable captured by an inner closure or owned for a nested one    | `LoadCell` / `StoreCell`                     |
| `CompVar`        | Comprehension target in the frame's anonymous region               | Inlined comprehensions     |
| `Name`           | Top-level name of an `eval()` / `exec()` snippet with dict namespace | Scratch slot lookup via `LoadGlobal` |

Sources: [crates/monty/src/expressions.rs:14-56]()

### `Identifier`

An `Identifier` represents a variable or function name along with its position and scoping metadata:

```rust
pub struct Identifier {
    pub position: CodeRange,
    pub name_id: StringId,
    opt_namespace_id: Option<NamespaceId>,
    pub scope: NameScope,
}
```

- `name_id` indexes into the string interner.
- `opt_namespace_id` is assigned during preparation via `NamespaceId`.
- `scope` is determined during the analysis of the enclosing scope.

Sources: [crates/monty/src/expressions.rs:67-110](), [crates/monty/src/namespace.rs:1-12]()

### `PreparedFunctionDef`

After preparation, each function definition is represented as `PreparedFunctionDef`, capturing name resolution and closure metadata:

| Field                        | Type                      | Purpose                                              |
|------------------------------|---------------------------|------------------------------------------------------|
| `name`                       | `Identifier`              | Function name with resolved scope and namespace slot |
| `signature`                  | `Signature`               | Parameter layout with default counts                  |
| `body`                       | `Vec<PreparedNode>`       | Function body nodes, fully resolved                   |
| `namespace_size`             | `usize`                   | Number of local variable slots needed                 |
| `free_var_enclosing_slots`   | `Vec<NamespaceId>`        | Enclosing scope slots for captured cells              |
| `cell_var_slots`             | `Vec<NamespaceId>`        | Slots for owned cells in this frame                  |
| `is_async`                   | `bool`                    | Whether the function is `async def`                  |

Sources: [crates/monty/src/expressions.rs:527-565](), [crates/monty/src/function.rs:35-72]()

### `PrepareResult`

The result returned by the prepare phase holds the fully resolved AST and namespace metadata:

| Field           | Purpose                                                        |
|-----------------|----------------------------------------------------------------|
| `globals`       | `NameMap` containing module-level name-to-slot assignments     |
| `nodes`          | Transformed AST nodes (`PreparedNode`) ready for compilation   |
| `interner`       | Ownership of the string interner containing all interned names |

Sources: [crates/monty/src/prepare.rs:52-71]()

---

## The `Prepare` State Machine

The core component of the prepare phase is the `Prepare` struct. It acts as a state machine holding the current scope's name map and analysis sets.

```mermaid
classDiagram
    class Prepare {
        +interner: InternerBuilder
        +globals: GlobalsRef
        +state: PrepareState
        +names_assigned_in_order: AHashSet~StringId~
    }
    class PrepareState {
        +name_map: NameMap
        +global_names: AHashSet~StringId~
        +nonlocal_names: AHashSet~StringId~
        +assigned_names: AHashSet~StringId~
        +enclosing_locals: Option~AHashSet~StringId~~
        +cell_var_map: AHashMap~StringId, NamespaceId~
        +free_var_map: AHashMap~StringId, NamespaceId~
    }
```
Sources: [crates/monty/src/prepare.rs:129-155](), [crates/monty/src/prepare.rs:170-202]()

### Closure Detection and Cell Allocation

Monty performs closure analysis during function preparation. It identifies:
1. **Free Variables**: Names used in the function but defined in an enclosing function scope.
2. **Cell Variables**: Names defined in the current function that are captured by nested functions.

The name allocation uses `GlobalsRef` and local `NameMap` instances to route slot assignments correctly across nested scopes.

Sources: [crates/monty/src/prepare.rs:30-44](), [crates/monty/src/prepare.rs:374-444]()

---

## Name Resolution Logic

### The `get_id` Resolution Decision

The resolution of a name to a `NamespaceId` and `NameScope` follows Python's execution model rules.

```mermaid
flowchart TD
    A["name_id (StringId)"] --> B{"Is global_names?"}
    B -- Yes --> C["Lookup in GlobalsRef\nscope = Global"]
    B -- No --> D{"Is nonlocal_names?"}
    D -- Yes --> E["Lookup in free_var_map\nscope = Cell"]
    D -- No --> F{"Is in cell_var_map?"}
    F -- Yes --> G["Use cell_var_map slot\nscope = Cell"]
    F -- No --> H{"Is in local name_map?"}
    H -- Yes --> I["Use local slot\nscope = Local"]
    H -- No --> J{"is_module_scope?"}
    J -- Yes --> K["allocate global slot\nscope = Global"]
    J -- No --> L{"Is in assigned_names?"}
    L -- Yes --> M["allocate local slot\nscope = Local"]
    L -- No --> N{"Lookup GlobalsRef"}
    N -- Found --> O["scope = Global"]
    N -- Not Found --> P["allocate local slot\nscope = Local (Unbound)"]
```
Sources: [crates/monty/src/prepare.rs:310-372](), [crates/monty/src/expressions.rs:14-56]()

---

## Implicit Last-Expression Return

To support REPL behavior, `prepare_with_existing_names` checks if the final node in a module/snippet is an expression. If it is, and it is not `None`, it is transformed into a `Return` node.

Sources: [crates/monty/src/prepare.rs:59-70]()

---

## Bridge: Natural Language to Code Entity Space

This diagram maps conceptual preparation tasks to the specific Rust identifiers and files that implement them.

```mermaid
flowchart TD
    subgraph Concepts ["Natural Language Space"]
        ScopeAnalysis["Analyze Scopes & Closures"]
        SlotAllocation["Allocate Namespace Slots"]
        ASTTransform["Transform AST for Compiler"]
        GlobalReg["Register Module Globals"]
    end

    subgraph Entities ["Code Entity Space"]
        PrepStruct["Prepare struct\n(crates/monty/src/prepare.rs)"]
        NameMap["NameMap::ensure_slot()\n(crates/monty/src/name_map.rs)"]
        GetId["Prepare::get_id()\n(crates/monty/src/prepare.rs)"]
        PrepNodes["Prepare::prepare_nodes()\n(crates/monty/src/prepare.rs)"]
        GlobalsRef["GlobalsRef\n(crates/monty/src/prepare.rs)"]
    end

    ScopeAnalysis --> PrepStruct
    ScopeAnalysis --> GetId
    SlotAllocation --> NameMap
    ASTTransform --> PrepNodes
    GlobalReg --> GlobalsRef
```
Sources: [crates/monty/src/prepare.rs:30-44](), [crates/monty/src/prepare.rs:129-155](), [crates/monty/src/name_map.rs:1-33]()

---

## Scope Conflict Validation

The preparation phase enforces Python's syntax rules regarding name usage. For instance, assigning to a name before declaring it `global` in the same scope triggers a `ParseError`.

| Conflict Type | Description | Code Pointer |
|---------------|-------------|--------------|
| Assignment before Global | `x = 1; global x` is a SyntaxError | `crates/monty/tests/parse_errors.rs:37-43` |
| Assignment before Nonlocal | `x = 1; nonlocal x` is a SyntaxError | `crates/monty/tests/parse_errors.rs:46-52` |
| Namespace Overflow | Exceeding `u16::MAX` names in one scope | `crates/monty/src/bytecode/compiler.rs:55-58` |

Sources: [crates/monty/tests/parse_errors.rs:37-52](), [crates/monty/src/bytecode/compiler.rs:55-58]()

---

## Sources
- [crates/monty/src/prepare.rs:1-154, 170-202, 310-444]()
- [crates/monty/src/name_map.rs:1-33]()
- [crates/monty/src/expressions.rs:14-110, 527-565]()
- [crates/monty/src/namespace.rs:1-12]()
- [crates/monty/src/function.rs:35-72]()
- [crates/monty/src/bytecode/compiler.rs:1-105]()
- [crates/monty/src/parse.rs:141-156]()
- [crates/monty/tests/parse_errors.rs:29-52]()

---

