<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/dewolf · page 4 Intermediate Representation (Pseudo IR) · fetched 2026-11-16 -->

# Intermediate Representation (Pseudo IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/structures/pseudo/__init__.py](decompiler/structures/pseudo/__init__.py)
- [decompiler/structures/pseudo/expressions.py](decompiler/structures/pseudo/expressions.py)
- [decompiler/structures/pseudo/operations.py](decompiler/structures/pseudo/operations.py)
- [decompiler/structures/visitors/ast_dataflowobjectvisitor.py](decompiler/structures/visitors/ast_dataflowobjectvisitor.py)
- [decompiler/structures/visitors/interfaces.py](decompiler/structures/visitors/interfaces.py)
- [decompiler/structures/visitors/substitute_visitor.py](decompiler/structures/visitors/substitute_visitor.py)

</details>



The Pseudo IR is the internal language used by `dewolf` to represent program logic throughout the decompilation pipeline. It is designed to be expressive enough to capture low-level semantics from the frontend while being high-level enough to facilitate control flow restructuring and C code generation.

The IR is primarily centered around the `DataflowObject` hierarchy, which encompasses both executable instructions and the expressions they contain.

### IR Class Hierarchy

The IR is organized into a formal hierarchy where `DataflowObject` serves as the root interface [decompiler/structures/pseudo/expressions.py:56-57]().

```mermaid
classDiagram
    class DataflowObject {
        <<abstract>>
        +complexity int
        +requirements List~Variable~
        +subexpressions() Iterator
        +accept(visitor)
    }
    class Expression {
        <<abstract>>
        +type Type
    }
    class Instruction {
        <<abstract>>
    }
    class Operation {
        <<abstract>>
        +operation OperationType
        +operands List~Expression~
    }

    DataflowObject <|-- Expression
    DataflowObject <|-- Instruction
    Expression <|-- Constant
    Expression <|-- Variable
    Expression <|-- Operation
    Operation <|-- UnaryOperation
    Operation <|-- BinaryOperation
    Operation <|-- Call
    Instruction <|-- Assignment
    Instruction <|-- Branch
    Instruction <|-- Return
    Instruction <|-- Phi
```

**Sources:** [decompiler/structures/pseudo/expressions.py:56-112](), [decompiler/structures/pseudo/operations.py:180-181](), [decompiler/structures/pseudo/instructions.py:27-28]()

---

### Expressions and Operations

Expressions are `DataflowObject`s that evaluate to a value and possess a `Type` [decompiler/structures/pseudo/expressions.py:111-130]().

*   **Terminals:** These include `Variable` (representing SSA labels or registers), `Constant` (numeric, string, or enum values), and `Symbol` (representing functions or intrinsics) [decompiler/structures/pseudo/expressions.py:165-422]().
*   **Operations:** Complex expressions composed of an `OperationType` and one or more operands. This includes `BinaryOperation` (e.g., addition, bitwise AND), `UnaryOperation` (e.g., negate, cast, member access), and `Call` (function invocations) [decompiler/structures/pseudo/operations.py:24-78]().
*   **Complexity:** Every IR object calculates a `complexity` score used by restructuring algorithms to determine if an expression should be simplified or inlined [decompiler/structures/pseudo/expressions.py:72-76]().

For details, see [Expressions and Operations](#4.1).

**Sources:** [decompiler/structures/pseudo/expressions.py:3-28](), [decompiler/structures/pseudo/operations.py:24-78]()

---

### Type System

The `dewolf` type system tracks the data types of all expressions. It supports primitive types, pointers, and complex user-defined types.

*   **Primitives:** `Integer`, `Float`, and `UnknownType` [decompiler/structures/pseudo/typing.py:34]().
*   **Derived Types:** `Pointer` (pointing to other types) and `ArrayType` [decompiler/structures/pseudo/typing.py:34]().
*   **Complex Types:** The `ComplexType` system handles `Struct`, `Union`, and `Enum` definitions. These are managed via a `ComplexTypeMap` that allows the decompiler to resolve field offsets to named members [decompiler/structures/pseudo/complextypes.py:1-10]().

For details, see [Type System](#4.2).

**Sources:** [decompiler/structures/pseudo/typing.py:34](), [decompiler/structures/pseudo/complextypes.py:1-10]()

---

### Visitor Infrastructure

Traversal and transformation of the IR are handled by a robust visitor pattern. This decouples the logic of the pipeline stages (like expression propagation or code generation) from the structure of the IR itself.

*   **DataflowObjectVisitorInterface:** The base interface for traversing expressions and instructions [decompiler/structures/visitors/interfaces.py:58-60]().
*   **AstDataflowObjectVisitor:** A specialized visitor that can traverse an entire `AbstractSyntaxTree`, finding all nested IR objects within code nodes and conditions [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:23-25]().
*   **Substitution:** The `SubstituteVisitor` is a critical utility used throughout the optimization phases to replace variables with their definitions or to simplify expressions in-place [decompiler/structures/visitors/substitute_visitor.py:40-42]().

```mermaid
graph TD
    subgraph "Visitor Infrastructure"
        BaseIF["DataflowObjectVisitorInterface"]
        AstVisitor["AstDataflowObjectVisitor"]
        SubVisitor["SubstituteVisitor"]
        CodeGen["CExpressionGenerator"]
    end

    subgraph "Code Entities"
        DFO["DataflowObject (expressions.py)"]
        Instr["Instruction (instructions.py)"]
        Expr["Expression (expressions.py)"]
    end

    BaseIF -->|defines| visit_methods["visit_variable(), visit_assignment(), etc."]
    DFO -->|accepts| BaseIF
    AstVisitor --|> BaseIF
    SubVisitor --|> BaseIF
    CodeGen --|> BaseIF

    style BaseIF stroke-dasharray: 5 5
```

For details, see [Visitor Infrastructure and Substitution](#4.3).

**Sources:** [decompiler/structures/visitors/interfaces.py:58-144](), [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:23-30](), [decompiler/structures/visitors/substitute_visitor.py:40-55]()

---

### IR Components Overview

| Component | Role | Primary Classes |
| :--- | :--- | :--- |
| **Terminals** | Leaf nodes of expression trees | `Variable`, `Constant`, `GlobalVariable` |
| **Operations** | Transformations of data | `BinaryOperation`, `UnaryOperation`, `Call` |
| **Instructions** | High-level operations with side effects | `Assignment`, `Branch`, `Return`, `Phi` |
| **Types** | Semantic meaning of data | `Integer`, `Pointer`, `Struct`, `Enum` |
| **Visitors** | Logic for analyzing/modifying IR | `SubstituteVisitor`, `CExpressionGenerator` |

**Sources:** [decompiler/structures/pseudo/__init__.py:1-35]()

---

