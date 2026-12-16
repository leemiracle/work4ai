<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · extra page IR Lifting and Dataflow · fetched 2026-11-16 -->

# IR Lifting and Dataflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/ir.rs](src/analysis/ir.rs)

</details>



This page details the Intermediate Representation (IR) used by the decompiler in `knife`, focusing on how machine instructions are lifted into this IR, how dataflow analysis tracks register and stack state, and the optimization passes applied. It covers the `Expr` and `Stmt` types, the role of meet functions and phi nodes, expression propagation, dead-store elimination, and constant folding.

The decompiler engine, located in [src/analysis/ir.rs](), transforms a stream of disassembled instructions into a more abstract, C-like representation. The process begins by lifting each instruction into a typed IR. Subsequent passes optimize this IR, including expression propagation, dead-store elimination, and constant folding, to produce a concise set of statements representing the program's actions [src/analysis/ir.rs:1-10]().

## Intermediate Representation (IR) Types

The core of the IR consists of two primary enum types: `Expr` for expressions and `Stmt` for statements. These types allow for a structured representation of program logic, abstracting away from the low-level details of machine instructions.

### Expressions (`Expr`)

The `Expr` enum represents values and computations. It includes constants, register values, memory accesses, stack variables, global addresses, binary and unary operations, and special constructs for control flow and function calls.

```rust
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Expr {
    Const(u64),
    Reg(Register, Register),
    Mem(Box<Expr>),
    Addr(Box<Expr>),
    Stack(i64),
    Global(u64),
    Bin(&'static str, Box<Expr>, Box<Expr>),
    Un(&'static str, Box<Expr>),
    Phi(Register, Vec<Expr>),
    Ternary(Box<Expr>, Box<Expr>, Box<Expr>),
    Call(String, Vec<Expr>),
    Opaque(String),
}
```

[src/analysis/ir.rs:63-98]()

*   `Const(u64)`: Represents a 64-bit constant value.
*   `Reg(Register, Register)`: Represents a register. The first `Register` indicates the 64-bit root register (e.g., `RAX`), and the second indicates the specific register used (e.g., `EAX`) to preserve width information for rendering [src/analysis/ir.rs:67-69]().
*   `Mem(Box<Expr>)`: Represents a memory access, where the inner `Expr` is the address being dereferenced (e.g., `*(addr)`).
*   `Addr(Box<Expr>)`: Represents the address of a memory operand, typically derived from `lea` instructions (e.g., `&(operand)`).
*   `Stack(i64)`: Represents a stack slot, identified by its signed offset from the frame pointer. Negative offsets indicate local variables, while positive offsets indicate arguments [src/analysis/ir.rs:74-77]().
*   `Global(u64)`: Represents a global variable at a fixed address. It can be rendered by its symbol name or as `g_<addr>` [src/analysis/ir.rs:78-80]().
*   `Bin(&'static str, Box<Expr>, Box<Expr>)`: Represents a binary operation (e.g., `+`, `-`, `*`).
*   `Un(&'static str, Box<Expr>)`: Represents a unary operation (e.g., `-`, `~`).
*   `Phi(Register, Vec<Expr>)`: Represents a value selected by control flow at a Control Flow Graph (CFG) join point. This is crucial for dataflow analysis, as it merges values from different predecessor paths [src/analysis/ir.rs:87-91]().
*   `Ternary(Box<Expr>, Box<Expr>, Box<Expr>)`: Represents a conditional expression (e.g., `cond ? a : b`), typically from `cmov` instructions.
*   `Call(String, Vec<Expr>)`: Represents a function call with its resolved name and recovered arguments.
*   `Opaque(String)`: Represents an expression that the lifter chose not to model, rendered as an opaque string [src/analysis/ir.rs:97-98]().

### Statements (`Stmt`)

The `Stmt` enum represents actions or operations that modify program state or control flow.

```rust
#[derive(Debug, Clone)]
pub enum Stmt {
    Set(Expr, Expr),
    CallVoid(Expr),
    Ret(Option<Expr>),
    Branch(Expr, u64),
    Goto(u64),
    Switch(Expr),
    Asm {
        text: String,
        defs: Vec<Register>,
        uses: Vec<Register>,
    },
}
```

[src/analysis/ir.rs:100-128]()

*   `Set(Expr, Expr)`: Represents an assignment, where the first `Expr` is the destination (a `Reg` or `Mem`) and the second is the source value [src/analysis/ir.rs:102-102]().
*   `CallVoid(Expr)`: Represents a function call whose return value is not used.
*   `Ret(Option<Expr>)`: Represents a function return, optionally with a return value.
*   `Branch(Expr, u64)`: Represents a conditional branch to a target address.
*   `Goto(u64)`: Represents an unconditional jump to a target address.
*   `Switch(Expr)`: Represents an indexed indirect jump (jump table), where the `Expr` is the selector. The case targets are resolved by the engine as the block's successors [src/analysis/ir.rs:111-112]().
*   `Asm { text: String, defs: Vec<Register>, uses: Vec<Register> }`: Represents verbatim assembly for an unmodelled instruction. It explicitly lists the registers defined (`defs`) and used (`uses`) by the instruction, which is critical for dataflow analysis to maintain correctness even for unmodelled operations [src/analysis/ir.rs:113-127]().

Sources:
- [src/analysis/ir.rs:63-98]()
- [src/analysis/ir.rs:100-128]()

## IR Lifting Process

The lifting process transforms machine instructions into the `Expr` and `Stmt` IR types. This involves decoding instructions and mapping their operands and operations to the IR. The `decompile` function [src/analysis/ir.rs:148-154]() is the entry point for this process.

The `Lifter` struct [src/analysis/ir.rs:200-200]() is responsible for this transformation. It maintains the current register and stack state, which is crucial for tracking dataflow.

### Lifter State

The `Lifter` uses a `BTreeMap` to track the state of registers and stack slots.
*   `reg_state: BTreeMap<Register, Expr>`: Maps `Register` (e.g., `RAX`) to its current `Expr` value.
*   `stack_state: BTreeMap<i64, Expr>`: Maps stack offsets (relative to `RBP`) to their current `Expr` values.

These maps are essential for propagating expressions and identifying dead stores.

```mermaid
graph TD
    subgraph "IR Lifting Process"
        A[Instruction Stream] --> B{Decode Instruction};
        B --> C{Identify Operands and Operation};
        C --> D{Map to IR Expr/Stmt};
        D -- Updates --> E[Lifter State (reg_state, stack_state)];
        E -- Reads --> D;
        D --> F[Lifted IR Statements];
    end
```
Sources:
- [src/analysis/ir.rs:148-154]()
- [src/analysis/ir.rs:200-200]()

## Dataflow Analysis: Register/Stack State Tracking, Meet Functions, and Phi Nodes

Dataflow analysis is central to optimizing the IR. It tracks the values of registers and stack slots across basic blocks and merges these values at control flow joins.

### Register and Stack State Tracking

The `Lifter`'s `reg_state` and `stack_state` are continuously updated as instructions are processed. When an instruction writes to a register or memory location, the corresponding entry in the state map is updated with the new `Expr`. When an instruction reads from a register or memory, the `Expr` from the state map is used.

### Meet Functions and Phi Nodes

At control flow join points (where multiple basic blocks converge), the `Lifter` needs to reconcile the different states that could arrive from each predecessor path. This is where meet functions and phi nodes come into play.

A "meet function" conceptually merges the states from incoming paths. In `knife`'s IR, this is explicitly represented by the `Phi` expression [src/analysis/ir.rs:87-91]().

```rust
pub enum Expr {
    // ...
    /// A value selected by control flow at a CFG join. Inputs are deduplicated
    /// and ordered by predecessor block, making the IR deterministic.
    ///
    /// The register carries which value this is, so a join that cannot be turned
    /// into a conditional still has something true to say. `phi` is a word about
    /// how the analysis works, not about the program; printing it puts a term
    /// from the middle of the compiler in front of someone reading C.
    Phi(Register, Vec<Expr>),
    // ...
}
```

[src/analysis/ir.rs:63-91]()

When the `Lifter` encounters a basic block that has multiple predecessors, it needs to determine the state of registers and stack variables at the beginning of that block. For each register or stack slot that might have different values from different predecessors, a `Phi` node is introduced. The `Phi` node takes a `Register` (indicating which register's value is being merged) and a `Vec<Expr>` containing the possible values from each predecessor path.

The `Phi` node ensures that the IR accurately reflects the fact that a variable's value depends on the path taken to reach that point. These `Phi` nodes are later resolved or simplified during optimization passes.

```mermaid
graph TD
    subgraph "Dataflow Analysis with Phi Nodes"
        A[Block A] --> C;
        B[Block B] --> C;
        C{Block C (Join Point)};
        C --> D[Phi Node for RAX];
        C --> E[Phi Node for Stack[0x8]];
        D -- Merges values from A, B --> F[RAX = Phi(RAX, [RAX_A, RAX_B])];
        E -- Merges values from A, B --> G[Stack[0x8] = Phi(Stack[0x8], [Stack_A, Stack_B])];
        F --> H[Subsequent Statements in C];
        G --> H;
    end
```
Sources:
- [src/analysis/ir.rs:63-91]()

## Optimization Passes

After initial lifting, several optimization passes are applied to simplify and improve the readability of the IR. These passes include expression propagation, dead-store elimination, and constant folding.

### Expression Propagation

Expression propagation aims to replace uses of variables with the expressions that define them. This folds a sequence of operations (like `mov`, `lea`, `add`) into a single, more complex expression, making the IR more concise and closer to high-level code [src/analysis/ir.rs:6-7]().

The `propagate` function [src/analysis/ir.rs:300-300]() is responsible for this pass. It iterates through the statements, and for each `Set` statement, it attempts to substitute the source expression into subsequent uses of the destination.

```mermaid
graph TD
    subgraph "Expression Propagation"
        A["Original IR:
        1. RAX = 5
        2. RBX = RAX + 2
        3. RCX = RBX * 3"] --> B["Propagate RAX into RBX:
        1. RAX = 5
        2. RBX = (5) + 2
        3. RCX = RBX * 3"];
        B --> C["Propagate RBX into RCX:
        1. RAX = 5
        2. RBX = (5) + 2
        3. RCX = ((5) + 2) * 3"];
        C --> D["Simplified IR:
        1. RAX = 5
        2. RBX = 7
        3. RCX = 21"];
    end
```
Sources:
- [src/analysis/ir.rs:6-7]()
- [src/analysis/ir.rs:300-300]()

### Dead-Store Elimination

Dead-store elimination removes assignments to variables or memory locations whose values are never subsequently read. This pass is particularly effective after expression propagation, which can make intermediate assignments redundant [src/analysis/ir.rs:7-8]().

The `eliminate_dead_stores` function [src/analysis/ir.rs:300-300]() identifies and removes these unnecessary `Set` statements. It typically works by performing a liveness analysis, determining which variables are "live" (their values might be used in the future) at each point in the code. Any store to a variable that is not live is considered dead and can be removed.

```mermaid
graph TD
    subgraph "Dead-Store Elimination"
        A["Original IR:
        1. RAX = 5
        2. RBX = RAX + 2
        3. RAX = 10
        4. RCX = RBX * 3"] --> B["After Propagation:
        1. RAX = 5
        2. RBX = (5) + 2
        3. RAX = 10
        4. RCX = ((5) + 2) * 3"];
        B --> C["Identify Dead Store (RAX=5 is overwritten by RAX=10 before use):
        1. RBX = (5) + 2
        2. RAX = 10
        3. RCX = ((5) + 2) * 3"];
        C --> D["Eliminate Dead Store:
        1. RBX = 7
        2. RAX = 10
        3. RCX = 21"];
    end
```
Sources:
- [src/analysis/ir.rs:7-8]()
- [src/analysis/ir.rs:300-300]()

### Constant Folding

Constant folding evaluates expressions whose operands are all constants at compile time. This simplifies the IR by replacing constant expressions with their computed results [src/analysis/ir.rs:8-9]().

The `fold_constants` function [src/analysis/ir.rs:300-300]() recursively traverses the `Expr` tree, identifying binary and unary operations with constant operands and replacing them with a single `Const` expression.

```mermaid
graph TD
    subgraph "Constant Folding"
        A["Original IR:
        1. RAX = 10 + 5
        2. RBX = RAX * 2
        3. RCX = RBX - (3 * 2)"] --> B["Fold 10 + 5:
        1. RAX = 15
        2. RBX = RAX * 2
        3. RCX = RBX - (3 * 2)"];
        B --> C["Fold 3 * 2:
        1. RAX = 15
        2. RBX = RAX * 2
        3. RCX = RBX - 6"];
        C --> D["Fold 15 * 2 (after propagation):
        1. RAX = 15
        2. RBX = 30
        3. RCX = 30 - 6"];
        D --> E["Fold 30 - 6:
        1. RAX = 15
        2. RBX = 30
        3. RCX = 24"];
    end
```
Sources:
- [src/analysis/ir.rs:8-9]()
- [src/analysis/ir.rs:300-300]()

These optimization passes work together to transform the low-level instruction stream into a more readable and semantically rich intermediate representation, which is then used for control-flow structuring and eventual pseudocode generation.

Sources:
- [src/analysis/ir.rs:1-10]()
- [src/analysis/ir.rs:63-98]()
- [src/analysis/ir.rs:100-128]()
- [src/analysis/ir.rs:148-154]()
- [src/analysis/ir.rs:200-200]()
- [src/analysis/ir.rs:300-300]()

---

