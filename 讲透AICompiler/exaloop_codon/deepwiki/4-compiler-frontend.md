<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · page 4 Compiler Frontend · fetched 2026-11-17 -->

# Compiler Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/expr.cpp](codon/parser/ast/expr.cpp)
- [codon/parser/ast/expr.h](codon/parser/ast/expr.h)
- [codon/parser/ast/stmt.cpp](codon/parser/ast/stmt.cpp)
- [codon/parser/ast/stmt.h](codon/parser/ast/stmt.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/peg/grammar.peg](codon/parser/peg/grammar.peg)
- [codon/parser/visitors/format/format.cpp](codon/parser/visitors/format/format.cpp)
- [codon/parser/visitors/format/format.h](codon/parser/visitors/format/format.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/error.cpp](codon/parser/visitors/typecheck/error.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [codon/parser/visitors/visitor.h](codon/parser/visitors/visitor.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)
- [test/parser/simplify_stmt.codon](test/parser/simplify_stmt.codon)
- [test/parser/typecheck_stmt.codon](test/parser/typecheck_stmt.codon)
- [test/parser/types.codon](test/parser/types.codon)

</details>



The Compiler Frontend in Codon is responsible for transforming source code into a well-typed Abstract Syntax Tree (AST). It consists of three main components: the PEG Parser, the AST definitions, and the TypecheckVisitor. This page provides an overview of how these components work together to parse, represent, and validate Codon code before it's passed to the [Compiler Middle-end](#4) for further processing.

## Overview and Architecture

The Compiler Frontend serves as the entry point for the Codon compilation pipeline, handling the initial processing of source code. It transforms raw text into a structured representation that can be optimized and eventually translated into machine code.

```mermaid
flowchart TD
    subgraph "Compiler Frontend"
        direction LR
        SourceCode["Source Code"] --> PEGParser["PEG Parser"]
        PEGParser --> AST["Abstract Syntax Tree"]
        AST --> SimplifyVisitor["SimplifyVisitor"]
        SimplifyVisitor --> |"Simplified AST"| TypecheckVisitor["TypecheckVisitor"]
        TypecheckVisitor --> |"Typed AST"| MiddleEnd["Compiler Middle-end"]
    end
    
    class SourceCode,PEGParser,AST,SimplifyVisitor,TypecheckVisitor,MiddleEnd node
```

Sources: [codon/parser/peg/peg.cpp:93-107](), [codon/parser/visitors/typecheck/typecheck.h:40-41]()

## Parsing Process

The parsing process transforms Codon source code into an AST. The parser is implemented using a PEG (Parsing Expression Grammar) library.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Cache as "Cache"
    participant PEGParser as "PEG Parser"
    participant AST as "AST Construction"
    
    User->>Cache: parseFile(file)
    Cache->>PEGParser: initParser()
    Note over PEGParser: Initialize grammar rules
    Cache->>PEGParser: parseCode(cache, file, code)
    PEGParser->>AST: Apply grammar actions
    AST->>Cache: Return AST root (StmtPtr)
    Cache->>User: Return parsed AST
```

The parser is initialized with a set of grammar rules and semantic actions that define how to construct AST nodes from recognized language constructs.

Sources: [codon/parser/peg/peg.cpp:21-53](), [codon/parser/peg/peg.cpp:93-132]()

### Key Parser Functions

The parser provides several functions to handle different parsing scenarios:

| Function | Purpose |
|----------|---------|
| `parseCode` | Parses a string of code into an AST |
| `parseFile` | Reads and parses an entire file |
| `parseExpr` | Parses an expression string (used for f-strings) |
| `parseOpenMP` | Parses OpenMP pragma directives |

Sources: [codon/parser/peg/peg.cpp:93-168]()

## Abstract Syntax Tree

The Abstract Syntax Tree (AST) is the core data structure of the Compiler Frontend. It represents the structure and semantics of the source code in a form that can be easily processed by later stages of compilation.

### AST Node Hierarchy

```mermaid
classDiagram
    Expr <|-- NoneExpr
    Expr <|-- BoolExpr
    Expr <|-- IntExpr
    Expr <|-- FloatExpr
    Expr <|-- StringExpr
    Expr <|-- IdExpr
    Expr <|-- CollectionExpr
    CollectionExpr <|-- TupleExpr
    CollectionExpr <|-- ListExpr
    CollectionExpr <|-- SetExpr
    CollectionExpr <|-- DictExpr
    Expr <|-- OperatorExpr
    OperatorExpr <|-- UnaryExpr
    OperatorExpr <|-- BinaryExpr
    OperatorExpr <|-- PipeExpr
    Expr <|-- AccessExpr
    AccessExpr <|-- IndexExpr
    AccessExpr <|-- DotExpr
    Expr <|-- FunctionExpr
    FunctionExpr <|-- CallExpr
    FunctionExpr <|-- LambdaExpr
    
    class Expr {
        +TypePtr type
        +bool isTypeExpr
        +StaticValue staticValue
        +bool done
        +int attributes
        +toString()
        +validate()
        +clone()
        +accept(ASTVisitor&)
    }
    
    class CollectionExpr {
        +vector~ExprPtr~ items
    }
    
    class OperatorExpr {
        +string op
    }
    
    class AccessExpr {
        +ExprPtr expr
    }
    
    class FunctionExpr {
        +ExprPtr expr
    }
```

Sources: [codon/parser/ast/expr.h:58-145](), [codon/parser/ast/expr.cpp:28-47]()

### Expression Types

The AST includes a wide variety of expression types to represent different language constructs:

| Expression Type | Description | 
|----------------|-------------|
| `NoneExpr` | Represents `None` values |
| `BoolExpr` | Boolean literals (`True`, `False`) |
| `IntExpr` | Integer literals with optional suffixes |
| `FloatExpr` | Floating-point literals |
| `StringExpr` | String literals with optional prefixes |
| `IdExpr` | Identifiers (variable names) |
| `TupleExpr` | Tuple expressions `(a, b, c)` |
| `ListExpr` | List expressions `[a, b, c]` |
| `SetExpr` | Set expressions `{a, b, c}` |
| `DictExpr` | Dictionary expressions `{a: 1, b: 2}` |
| `UnaryExpr` | Unary operations like `-a` or `not b` |
| `BinaryExpr` | Binary operations like `a + b` or `c == d` |
| `PipeExpr` | Pipe expressions like `a \|> b \|> c` |
| `IndexExpr` | Index access expressions like `a[i]` |
| `DotExpr` | Attribute access expressions like `a.b` |
| `CallExpr` | Function call expressions like `f(a, b)` |
| `LambdaExpr` | Lambda expressions like `lambda x: x + 1` |

Each expression type implements the `Expr` interface and provides specific functionality related to its type.

Sources: [codon/parser/ast/expr.h:172-654](), [codon/parser/ast/expr.cpp:108-521]()

### Static Analysis Support

The AST nodes include support for static analysis through features like:

1. **Type information**: Each expression stores its inferred type (`types::TypePtr type`)
2. **Static value tracking**: For expressions that can be evaluated at compile time (`StaticValue staticValue`)
3. **Attributes**: Flags that indicate special properties of expressions (`int attributes`)

Sources: [codon/parser/ast/expr.h:58-87](), [codon/parser/ast/expr.cpp:39-74]()

## Type Checking

The type checking phase is handled by the `TypecheckVisitor`, which visits each node in the AST, infers types, performs type-guided transformations, and validates type correctness.

```mermaid
flowchart TD
    subgraph "Type Checking Process"
        AST["Untyped AST"] --> TV["TypecheckVisitor"]
        TV --> |"Visit Nodes"| Type["Type Inference"]
        Type --> |"For each node"| Check["Type Validation"]
        Check --> |"If needed"| Transform["Type-guided Transformation"]
        Transform --> TypedAST["Typed AST"]
    end
    
    class AST,TV,Type,Check,Transform,TypedAST node
```

Sources: [codon/parser/visitors/typecheck/typecheck.h:20-26]()

### Type Inference Strategy

The type checker implements a sophisticated type inference algorithm that:

1. Infers types for expressions based on their structure and context
2. Propagates type information up and down the AST
3. Resolves generic types based on usage
4. Unifies types when necessary (e.g., in conditional expressions)

```mermaid
sequenceDiagram
    participant TC as "TypecheckVisitor"
    participant Expr as "Expression"
    participant Type as "Type System"
    
    TC->>Expr: transform(expr)
    Expr->>TC: accept(visitor)
    TC->>Type: Infer type
    Type-->>TC: Return inferred type
    TC->>Expr: setType(inferredType)
    TC->>Expr: Apply transformations
    Expr-->>TC: Return transformed expr
```

Sources: [codon/parser/visitors/typecheck/typecheck.h:47-62](), [codon/parser/visitors/typecheck/typecheck.h:198-205]()

### Type Checking Capabilities

The TypecheckVisitor has specialized handling for different language constructs:

| Feature | Handling |
|---------|----------|
| Literals | Direct type assignment |
| Collections | Element type inference and homogenization |
| Operators | Operator overload resolution |
| Function calls | Argument matching and generic instantiation |
| Generics | Type parameter inference and specialization |
| Static expressions | Compile-time evaluation |

Sources: [codon/parser/visitors/typecheck/typecheck.h:69-196]()

## Integration with Other Components

The Compiler Frontend communicates with other parts of the Codon compiler through well-defined interfaces:

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        direction TB
        Source["Source Code"] --> Frontend["Compiler Frontend"]
        Frontend --> |"Typed AST"| MiddleEnd["Compiler Middle-end"]
        MiddleEnd --> |"Codon IR"| Backend["Compiler Backend"]
        Backend --> |"LLVM IR"| LLVM["LLVM Processing"]
        LLVM --> |"Binary"| Output["Executable"]
    end
    
    subgraph "Frontend Components"
        Parser["PEG Parser"] --> ASTNodes["AST Nodes"]
        ASTNodes --> TypeChecker["Type Checker"]
    end
    
    subgraph "Support Systems"
        Cache["Cache"] -.-> Parser
        Cache -.-> TypeChecker
        TypeSystem["Type System"] -.-> TypeChecker
    end
    
    Frontend --- Frontend Components
    
    class Source,Frontend,MiddleEnd,Backend,LLVM,Output,Parser,ASTNodes,TypeChecker,Cache,TypeSystem node
```

The frontend leverages a cache system to store parsed ASTs, type information, and other intermediate results to improve compilation performance across multiple runs.

Sources: [codon/parser/visitors/typecheck/typecheck.h:40-41]()

## Visitor Pattern Implementation

The Compiler Frontend heavily relies on the visitor pattern to process AST nodes. This pattern allows different operations to be performed on the AST without modifying the node classes themselves.

```mermaid
classDiagram
    class ASTVisitor {
        +visit(NoneExpr*)
        +visit(BoolExpr*)
        +visit(IntExpr*)
        +visit(StringExpr*)
        +visit(IdExpr*)
        +visit(CallExpr*)
        +...()
    }
    
    class TypecheckVisitor {
        -TypeContext ctx
        -vector~StmtPtr~ prependStmts
        -ExprPtr resultExpr
        -StmtPtr resultStmt
        +transform(ExprPtr&)
        +transform(StmtPtr&)
        +transformType(ExprPtr&)
    }
    
    class Expr {
        +accept(ASTVisitor&)
    }
    
    class NoneExpr {
        +accept(ASTVisitor&)
    }
    
    class CallExpr {
        +accept(ASTVisitor&)
    }
    
    ASTVisitor <|-- TypecheckVisitor
    Expr <|-- NoneExpr
    Expr <|-- CallExpr
```

Each AST node implements an `accept` method that takes a visitor, and each visitor implements `visit` methods for each node type. This allows visitors like `TypecheckVisitor` to handle each node type appropriately.

Sources: [codon/parser/ast/expr.cpp:20-22](), [codon/parser/visitors/typecheck/typecheck.h:20-26]()

## Conclusion

The Compiler Frontend is a critical component of the Codon compiler, responsible for transforming source code into a well-typed Abstract Syntax Tree. Through its three main components—the PEG Parser, AST definitions, and TypecheckVisitor—it provides a solid foundation for the later stages of compilation.

The frontend's design follows established compiler engineering principles, using the visitor pattern to separate operations from data structures and implementing a robust type system that supports advanced features like generics, overloading, and static evaluation.

---

