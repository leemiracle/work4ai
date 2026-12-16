<!-- source: DeepWiki mcp.deepwiki.com · repo tensor-compiler/taco · page 3 Index Notation · fetched 2026-11-17 -->

# Index Notation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/index_notation/index_notation.h](include/taco/index_notation/index_notation.h)
- [include/taco/index_notation/index_notation_nodes.h](include/taco/index_notation/index_notation_nodes.h)
- [include/taco/index_notation/index_notation_printer.h](include/taco/index_notation/index_notation_printer.h)
- [include/taco/index_notation/index_notation_rewriter.h](include/taco/index_notation/index_notation_rewriter.h)
- [include/taco/index_notation/index_notation_visitor.h](include/taco/index_notation/index_notation_visitor.h)
- [include/taco/index_notation/kernel.h](include/taco/index_notation/kernel.h)
- [include/taco/lower/lowerer_impl.h](include/taco/lower/lowerer_impl.h)
- [src/index_notation/index_notation.cpp](src/index_notation/index_notation.cpp)
- [src/index_notation/index_notation_printer.cpp](src/index_notation/index_notation_printer.cpp)
- [src/index_notation/index_notation_rewriter.cpp](src/index_notation/index_notation_rewriter.cpp)
- [src/index_notation/index_notation_visitor.cpp](src/index_notation/index_notation_visitor.cpp)
- [src/index_notation/kernel.cpp](src/index_notation/kernel.cpp)
- [src/index_notation/transformations.cpp](src/index_notation/transformations.cpp)
- [src/lower/lowerer_impl.cpp](src/lower/lowerer_impl.cpp)
- [test/tests-lower.cpp](test/tests-lower.cpp)
- [test/tests-scheduling-eval.cpp](test/tests-scheduling-eval.cpp)
- [test/tests-scheduling.cpp](test/tests-scheduling.cpp)

</details>



Index Notation is the core representation system in TACO (Tensor Algebra Compiler) that allows users to express tensor computations in a mathematical notation similar to Einstein summation convention. This page explains the structure and components of Index Notation, how to use it to express tensor computations, and how it serves as the foundation for TACO's transformation and lowering systems.

For information about transformations and scheduling operations on Index Notation, see [Transformations and Scheduling](#3.3). For details on how Index Notation is lowered to executable code, see [Lowering Process](#4).

## Core Concepts

Index Notation in TACO consists of expressions (IndexExpr) and statements (IndexStmt) that together form a domain-specific language for tensor algebra. This representation allows users to express complex tensor operations concisely and enables the compiler to optimize and generate efficient code.

The key components of Index Notation are:

- **IndexVar**: Index variables that represent dimensions of tensors
- **TensorVar**: Variables that represent tensors in expressions
- **IndexExpr**: Expressions involving tensors and operations
- **IndexStmt**: Statements that assign expressions to tensors or organize computations

Sources: [include/taco/index_notation/index_notation.h:102-220](), [src/index_notation/index_notation.cpp:40-100]()

### Index Notation Hierarchy

```mermaid
classDiagram
    class IndexExprNode {
        +getDataType(): Datatype
        +accept(visitor): void
    }
    
    class AccessNode {
        +tensorVar: TensorVar
        +indexVars: IndexVar[]
        +isAccessingStructure: bool
    }
    
    class LiteralNode {
        +val: void*
        +getVal<T>(): T
    }
    
    class BinaryExprNode {
        +a: IndexExpr
        +b: IndexExpr
    }
    
    class UnaryExprNode {
        +a: IndexExpr
    }
    
    class NegNode
    class SqrtNode
    class AddNode
    class SubNode
    class MulNode
    class DivNode
    class ReductionNode
    
    class IndexStmtNode {
        +accept(visitor): void
    }
    
    class AssignmentNode {
        +lhs: Access
        +rhs: IndexExpr
        +op: IndexExpr
    }
    
    class ForallNode {
        +indexVar: IndexVar
        +stmt: IndexStmt
        +parallel_unit: ParallelUnit
    }
    
    class WhereNode {
        +consumer: IndexStmt
        +producer: IndexStmt
    }
    
    class SequenceNode {
        +definition: IndexStmt
        +mutation: IndexStmt
    }
    
    IndexExprNode <|-- AccessNode
    IndexExprNode <|-- LiteralNode
    IndexExprNode <|-- UnaryExprNode
    IndexExprNode <|-- BinaryExprNode
    IndexExprNode <|-- ReductionNode
    
    UnaryExprNode <|-- NegNode
    UnaryExprNode <|-- SqrtNode
    
    BinaryExprNode <|-- AddNode
    BinaryExprNode <|-- SubNode
    BinaryExprNode <|-- MulNode
    BinaryExprNode <|-- DivNode
    
    IndexStmtNode <|-- AssignmentNode
    IndexStmtNode <|-- ForallNode
    IndexStmtNode <|-- WhereNode
    IndexStmtNode <|-- SequenceNode
```

Sources: [include/taco/index_notation/index_notation_nodes.h:94-272](). [include/taco/index_notation/index_notation.h:133-600]()

## Expressing Tensor Computations

Index Notation allows users to express tensor computations in a natural mathematical notation. For example, matrix multiplication can be expressed as:

```
C(i,j) = A(i,k) * B(k,j);
```

This concise notation specifies that element `(i,j)` of tensor `C` is the sum of the products of elements from row `i` of tensor `A` and column `j` of tensor `B`.

### IndexExpr Hierarchy

Index expressions represent calculations on tensor elements and come in several forms:

1. **Access**: References to tensor elements, e.g., `A(i,j)`
2. **Literal**: Constant values, e.g., `42.0`
3. **Unary operations**: Single-operand operations, e.g., `-A(i,j)` or `sqrt(A(i,j))`
4. **Binary operations**: Two-operand operations, e.g., `A(i,j) + B(i,j)`, `A(i,j) - B(i,j)`, `A(i,j) * B(i,j)`, `A(i,j) / B(i,j)`
5. **Reduction**: Summation over indices, e.g., `sum(k, A(i,k) * B(k,j))`

Sources: [include/taco/index_notation/index_notation.h:135-585](). [src/index_notation/index_notation.cpp:1010-1065]()

### IndexStmt Hierarchy

Index statements represent the structure of computations and come in several forms:

1. **Assignment**: Assigns an expression to a tensor access, e.g., `A(i,j) = B(i,j) + C(i,j)`
2. **Forall**: Iteration over an index, e.g., `forall(i, A(i) = B(i))`
3. **Where**: Producer-consumer relationship, e.g., `where(consumer, producer)`
4. **Sequence**: Ordered sequence of statements, e.g., `sequence(definition, mutation)`
5. **Multi**: Multiple independent statements, e.g., `multi(stmt1, stmt2)`

```mermaid
graph TD
    User["User Code"] -->|"Creates" | Expr["IndexExpr/IndexStmt"]
    Expr -->|"Assignments" | Assign["A(i,j) = B(i,k) * C(k,j)"]
    Expr -->|"Reductions" | Sum["sum(k, A(i,k) * B(k,j))"]
    Expr -->|"Iterations" | Forall["forall(i, ...)"]
    Expr -->|"Producer-Consumer" | Where["where(stmt1, stmt2)"]
    
    Assign -->|"Transformed via" | Schedule["Scheduling Operations"]
    Schedule -->|"split" | Split["Split(i, i0, i1, factor)"]
    Schedule -->|"reorder" | Reorder["Reorder(i, j)"]
    Schedule -->|"parallelize" | Parallel["Parallelize(i, unit, strategy)"]
    
    Expr -->|"processed by" | Lower["Lowering"]
    Lower -->|"produces" | IR["IR Code"]
```

Sources: [include/taco/index_notation/index_notation.h:600-800](). [test/tests-scheduling.cpp:15-190]()

## Operations and Operators

TACO's Index Notation provides a variety of operations for tensor algebra:

### Arithmetic Operators

- Addition: `A(i,j) + B(i,j)`
- Subtraction: `A(i,j) - B(i,j)`
- Multiplication: `A(i,j) * B(i,j)` (element-wise)
- Division: `A(i,j) / B(i,j)` (element-wise)
- Negation: `-A(i,j)`

### Mathematical Functions

- Square root: `sqrt(A(i,j))`
- Type casting: `cast<type>(A(i,j))`
- Other intrinsics: `sin`, `cos`, `exp`, `log`, etc.

### Reductions

Reductions sum over indices that appear in the expression but not in the result:

```
// Matrix-vector multiplication
a(i) = B(i,j) * c(j);  // j is implicitly summed over
```

The system automatically recognizes that `j` is a reduction variable since it appears on the right-hand side but not on the left.

Sources: [include/taco/index_notation/index_notation.h:226-258](). [src/index_notation/index_notation.cpp:1009-1130]()

## Visitors and Rewriters

The Index Notation system includes a comprehensive visitor pattern implementation that allows for traversing and rewriting index expressions and statements. This is the foundation for transformations, optimizations, and code generation.

### Visitors

Visitors traverse the index notation tree without modifying it:

- `IndexNotationVisitor`: Base class for visitors
- `IndexExprVisitorStrict` and `IndexStmtVisitorStrict`: Strict visitor interfaces
- `IndexNotationPrinter`: Visitor for printing expressions and statements

### Rewriters

Rewriters traverse and potentially modify the index notation tree:

- `IndexNotationRewriter`: Base class for rewriters
- `IndexExprRewriterStrict` and `IndexStmtRewriterStrict`: Strict rewriter interfaces

```mermaid
graph TD
    subgraph "Index Notation Traversal"
        Visitor["IndexNotationVisitor"] -->|"visit" | Expr["IndexExpr/IndexStmt"]
        Rewriter["IndexNotationRewriter"] -->|"rewrite" | Expr
    end
    
    subgraph "Traversal Types"
        Visitor --> ExprVisitor["IndexExprVisitorStrict"]
        Visitor --> StmtVisitor["IndexStmtVisitorStrict"]
        Rewriter --> ExprRewriter["IndexExprRewriterStrict"]
        Rewriter --> StmtRewriter["IndexStmtRewriterStrict"]
    end
    
    subgraph "Applications"
        ExprVisitor --> Printer["IndexNotationPrinter"]
        ExprRewriter --> Transform["Transformations"]
        StmtRewriter --> Lower["Lowerer"]
    end
```

Sources: [include/taco/index_notation/index_notation_visitor.h:10-146](). [include/taco/index_notation/index_notation_rewriter.h:10-140]()

## Integration with TACO

Index Notation is a central component in TACO's compilation pipeline. Here's how it fits into the overall architecture:

```mermaid
graph TB
    subgraph "User Interface"
        User["User Code"] --> TensorVar["TensorVar Creation"]
        TensorVar --> IndexVar["IndexVar Definition"]
        IndexVar --> Expr["IndexExpr Creation"]
        Expr --> Stmt["IndexStmt Creation"]
    end
    
    subgraph "Index Notation System"
        Stmt --> Assign["Assignment"]
        Stmt --> ForallStmt["Forall"]
        Stmt --> WhereStmt["Where"]
        
        Assign -->|"uses" | ExprTree["Expression Tree"]
        ExprTree -->|"contains" | Access["Access"]
        ExprTree -->|"contains" | Literal["Literal"]
        ExprTree -->|"contains" | Operations["Operations"]
    end
    
    subgraph "Transformation"
        Stmt -->|"apply" | Transform["Transformations"]
        Transform -->|"produces" | TransformedStmt["Transformed IndexStmt"]
    end
    
    subgraph "Code Generation"
        TransformedStmt -->|"lower" | Lowerer["Lowerer"]
        Lowerer -->|"produces" | IR["IR Code"]
        IR -->|"compiles to" | Module["Executable Code"]
    end
```

Sources: [src/lower/lowerer_impl.cpp:25-80](). [src/index_notation/kernel.cpp:111-128]()

## Example Usage

Here are some examples of how Index Notation is used in TACO to express common tensor operations:

### Matrix Addition

```cpp
// C = A + B
C(i,j) = A(i,j) + B(i,j);
```

### Matrix-Vector Multiplication

```cpp
// a = B * c
a(i) = B(i,j) * c(j);
```

### Matrix Multiplication

```cpp
// C = A * B
C(i,j) = A(i,k) * B(k,j);
```

### Tensor Contraction

```cpp
// A = B * C (where B is order-3 and C is order-2)
A(i,j) = B(i,j,k) * C(k,j);
```

### MTTKRP (Matricized Tensor Times Khatri-Rao Product)

```cpp
// A = B * C * D (specialized tensor operation)
A(i,j) = B(i,k,l) * C(k,j) * D(l,j);
```

Sources: [include/taco/index_notation/index_notation.h:116-132](). [test/tests-scheduling-eval.cpp:397-526]()

## Transformations and Optimizations

Index Notation serves as the foundation for TACO's transformation system. Transformations like `split`, `reorder`, and `parallelize` modify the Index Notation representation to optimize computations for specific hardware or access patterns.

For example, the following code splits an index variable and reorders the computation:

```cpp
IndexVar i0, i1, j0, j1;
IndexStmt stmt = C(i,j) = A(i,k) * B(k,j);
stmt = stmt.split(i, i0, i1, 2)
         .split(j, j0, j1, 2)
         .reorder({i0, j0, i1, j1});
```

This transformations modify the original statement to optimize the computation pattern, potentially improving performance by enhancing locality or enabling parallelism.

Sources: [src/index_notation/transformations.cpp:23-240](). [test/tests-scheduling.cpp:54-123]()

## Lowering to Executable Code

Index Notation is eventually lowered to TACO's Intermediate Representation (IR), which is then compiled to executable code. The lowering process traverses the Index Notation tree and generates corresponding IR operations.

The `LowererImpl` class and its subclasses are responsible for this process:

```mermaid
graph TD
    subgraph "Lowering Process"
        IndexStmt["IndexStmt"] -->|"lower()" | Lowerer["LowererImpl"]
        IndexExpr["IndexExpr"] -->|"lower()" | Lowerer
        
        Lowerer -->|"for each node" | Visitor["Visitor Pattern"]
        Visitor -->|"generates" | IRStmt["IR Statements"]
        
        IRStmt -->|"compiled by" | Module["Module"]
        Module -->|"produces" | Kernel["Executable Kernel"]
    end
```

The lowering process handles details such as:
- Loop generation for index variables
- Memory allocation for result tensors
- Efficient iteration over sparse tensor formats
- Generation of efficient code for specific operations

Sources: [include/taco/lower/lowerer_impl.h:52-130](). [src/lower/lowerer_impl.cpp:25-80]()

## Conclusion

Index Notation is the central representation system in TACO that enables the expression of tensor algebra computations. It provides:

1. A natural syntax for expressing tensor operations
2. A hierarchical structure for representing expressions and statements
3. A foundation for transformations and optimizations
4. A starting point for the lowering process that generates executable code

By understanding Index Notation, users can effectively express complex tensor computations and leverage TACO's optimization capabilities to generate efficient code for various hardware platforms.

---

