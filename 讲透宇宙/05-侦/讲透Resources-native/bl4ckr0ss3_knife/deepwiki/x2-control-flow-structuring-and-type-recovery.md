<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · extra page Control-Flow Structuring and Type Recovery · fetched 2026-11-16 -->

# Control-Flow Structuring and Type Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/ir.rs](src/analysis/ir.rs)

</details>



This page details the control-flow structuring and type recovery mechanisms within the decompiler. The primary goal is to transform the lifted intermediate representation (IR) into a more human-readable pseudocode, resembling C. This involves reconstructing high-level control structures like `if`/`else`, `while`, and `switch` statements based on dominator and post-dominator analysis. For irreducible control flow, a `goto` fallback is provided. Additionally, the page covers the `CType` lattice and prototype-driven type inference, which aim to assign meaningful types to variables and expressions.

Sources:
* [src/analysis/ir.rs:1-20]()

## Control-Flow Structuring

The decompiler employs dominator and post-dominator analysis to reconstruct structured control flow. This process aims to identify and represent common programming constructs like `if`/`else` and `while` loops from the raw control-flow graph (CFG).

The core idea is to recursively emit structured code. For reducible control flow, nested C-like structures are generated. In cases where the control flow is irreducible (e.g., shared `switch` tails or jumps into common handlers), an explicit `goto` statement to a labelled block is used to preserve the exact flow. This ensures that the decompiled output accurately reflects the original program's logic without making approximations.

The `decompile` function [src/analysis/ir.rs:148-155]() serves as the entry point for the decompilation process, which includes control-flow structuring.

### Intermediate Representation (IR) for Control Flow

The IR defines several statement types (`Stmt`) that are crucial for representing control flow:

*   `Branch(Expr, u64)`: Represents a conditional branch to a target address.
*   `Goto(u64)`: Represents an unconditional jump to a target address.
*   `Switch(Expr)`: Represents an indexed indirect jump, typically a jump table. The `Expr` is the selector, and the case targets are the block's successors.

These `Stmt` variants are used during the lifting phase and then manipulated by the structuring passes to form higher-level constructs.

Sources:
* [src/analysis/ir.rs:100-128]()
* [src/analysis/ir.rs:148-155]()

### Control Flow Structuring Process

The control flow structuring process can be visualized as follows:

```mermaid
graph TD
    A[CFG from Disassembly] --> B{Dominator/Post-Dominator Analysis};
    B --> C{Identify Structured Regions};
    C --> D{Recursive Emission};
    D -- "Reducible Flow" --> E[If/Else/While Statements];
    D -- "Irreducible Flow" --> F[Goto Statements];
    E --> G[Structured Pseudocode];
    F --> G;
```
**Diagram 1: Control Flow Structuring Process**

Sources:
* [src/analysis/ir.rs:12-15]()

## Type Recovery

Type recovery in the decompiler is deliberately conservative. It focuses on inferring types for ABI parameters, return values, literal constants, and known library prototypes. The system uses a `CType` lattice and prototype-driven inference to achieve this.

The `Rx` struct [src/analysis/ir.rs:36-43]() provides context for rendering, including access to the `Analysis` (for symbols and imports) and `Db` (for type bindings). The `function` field within `Rx` is used to scope type bindings to the current function.

Sources:
* [src/analysis/ir.rs:17-19]()
* [src/analysis/ir.rs:36-43]()

### `CType` Lattice

The `CType` lattice is a fundamental component of type recovery. It defines a hierarchy of types and rules for combining them (e.g., through meet operations) to infer more precise types. While the specific implementation details of the `CType` lattice are not fully visible in the provided snippet, its role is to provide a structured way to represent and refine type information.

### Prototype-Driven Type Inference

Prototype-driven type inference leverages known function signatures (prototypes) from libraries or user-defined annotations to infer types for function arguments and return values. When a `Call` expression [src/analysis/ir.rs:95-95]() is encountered, the decompiler attempts to match the called function against known prototypes. If a match is found, the types specified in the prototype are used to type the arguments and the return value.

The `Call` expression in the IR includes a `String` for the function name and a `Vec<Expr>` for its recovered arguments. This structure facilitates the application of prototypes.

```mermaid
graph TD
    A[Call(FunctionName, Args)] --> B{Lookup FunctionName in Prototypes};
    B -- "Prototype Found" --> C[Apply Prototype to Args and Return Value];
    B -- "No Prototype" --> D[Default Type Inference / Opaque];
    C --> E[Typed IR];
    D --> E;
```
**Diagram 2: Prototype-Driven Type Inference**

Sources:
* [src/analysis/ir.rs:95-95]()

### `Expr` and `Stmt` for Type Information

The `Expr` and `Stmt` enums in the IR carry type-relevant information:

*   `Expr::Const(u64)`: Represents a constant value, implicitly typed by its size.
*   `Expr::Reg(Register, Register)`: Represents a register, where the second `Register` indicates the width, which is type-relevant.
*   `Expr::Mem(Box<Expr>)`: Represents a memory access, implying a dereference operation.
*   `Expr::Stack(i64)`: Represents a stack slot, which can hold various types.
*   `Expr::Global(u64)`: Represents a global variable at a fixed address.
*   `Expr::Bin(&'static str, Box<Expr>, Box<Expr>)`: Binary operations, where operand types influence the result type.
*   `Expr::Un(&'static str, Box<Expr>)`: Unary operations.
*   `Expr::Call(String, Vec<Expr>)`: Function calls, where prototypes are applied.
*   `Stmt::Set(Expr, Expr)`: Assignment statements, where the type of the source `Expr` can propagate to the destination `Expr`.

The type recovery process analyzes these IR elements to propagate and infer types throughout the function.

Sources:
* [src/analysis/ir.rs:64-98]()
* [src/analysis/ir.rs:102-102]()

---

