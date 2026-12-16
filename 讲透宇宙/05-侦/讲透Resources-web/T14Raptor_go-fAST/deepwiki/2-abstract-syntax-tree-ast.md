<!-- source: DeepWiki mcp.deepwiki.com · repo T14Raptor/go-fAST · page 2 Abstract Syntax Tree (AST) · fetched 2026-11-16 -->

# Abstract Syntax Tree (AST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/expr.go](ast/expr.go)
- [ast/node.go](ast/node.go)
- [ast/stmt.go](ast/stmt.go)
- [ast/visit.go](ast/visit.go)

</details>



## Purpose and Scope

The Abstract Syntax Tree (AST) is the core data structure of the go-fAST library. It represents parsed JavaScript/ECMAScript code in a tree structure that can be analyzed and manipulated programmatically. This document provides an overview of the AST system, its structure, and role in the codebase.

For information about how the AST is created from source code, see [Parser System](#3). For details about specific expression nodes, see [AST Expression Nodes](#2.1). For details about statement nodes, see [AST Statement Nodes](#2.2). For information about traversing and manipulating the AST, see [AST Traversal and Manipulation](#2.3).

## What is an Abstract Syntax Tree?

An Abstract Syntax Tree is a tree representation of the syntactic structure of source code. It abstracts away the concrete syntax details (like semicolons, parentheses, whitespace) and captures the essential structure in a form that's easier to analyze and transform programmatically.

In the go-fAST library, the AST serves as the central data structure that:
- Represents the structure of parsed JavaScript code
- Enables static analysis operations (like scope resolution)
- Facilitates code transformations
- Provides the foundation for code generation

```mermaid
graph TD
    subgraph "Processing Pipeline"
        SourceCode["JavaScript Source Code"] --> Parser["Parser"]
        Parser --> AST["Abstract Syntax Tree"]
        AST --> ScopeResolver["Scope Resolver"]
        AST --> CodeGenerator["Code Generator"]
        ScopeResolver --> ResolvedAST["AST with Scope Information"]
        CodeGenerator --> OutputCode["Generated JavaScript Code"]
    end
```

Sources: [ast/node.go](), [ast/expr.go](), [ast/stmt.go]()

## Core AST Structure

The AST in go-fAST is built around a foundational `Node` interface, which all elements in the AST implement. This interface is defined in the `ast` package.

```mermaid
classDiagram
    class Node {
        <<interface>>
        +Idx0() Idx
        +Idx1() Idx
    }
    
    class VisitableNode {
        <<interface>>
        +VisitWith(v Visitor)
        +VisitChildrenWith(v Visitor)
    }
    
    class Expr {
        <<interface>>
        +_expr()
    }
    
    class Stmt {
        <<interface>>
        +_stmt()
    }
    
    Node <|-- VisitableNode
    VisitableNode <|-- Expr
    VisitableNode <|-- Stmt
    
    class Program {
        +Body Statements
    }
    
    Node <|-- Program
```

Sources: [ast/node.go:8-18](), [ast/node.go:20-22]()

### Node Interface

The `Node` interface is the foundation of the AST. It provides methods for determining the source code positions of nodes:

- `Idx0()`: Returns the index of the first character belonging to the node
- `Idx1()`: Returns the index of the first character immediately after the node

This interface is implemented by all AST elements, enabling precise source mapping and location tracking.

Sources: [ast/node.go:8-13]()

### VisitableNode Interface

The `VisitableNode` interface extends `Node` and adds methods for the visitor pattern:

- `VisitWith(v Visitor)`: Accepts a visitor to process the node
- `VisitChildrenWith(v Visitor)`: Visits all children of the node with the visitor

This interface enables traversal and manipulation of the AST.

Sources: [ast/node.go:15-18]()

### Program Structure

The root of any AST is a `Program` node, which contains a list of statements that make up the JavaScript program.

```mermaid
graph TD
    Program --> Statements["Statements[]"]
    Statements --> Statement1["Statement"]
    Statements --> Statement2["Statement"]
    Statements --> StatementN["..."]
```

Sources: [ast/node.go:20-22]()

## Expression and Statement Nodes

The AST consists of two main categories of nodes:

1. **Expressions**: Nodes that represent code that produces a value
2. **Statements**: Nodes that represent code that performs an action

### Expression Nodes

Expressions are represented by types that implement the `Expr` interface. Common expression types include:

| Expression Type | Description | Example in JavaScript |
|-----------------|-------------|----------------------|
| `ArrayLiteral` | Array literal | `[1, 2, 3]` |
| `BinaryExpression` | Binary operation | `a + b` |
| `CallExpression` | Function call | `foo()` |
| `FunctionLiteral` | Function expression | `function() {...}` |
| `Identifier` | Variable name | `myVar` |
| `ObjectLiteral` | Object literal | `{a: 1, b: 2}` |
| `UnaryExpression` | Unary operation | `!condition` |

Sources: [ast/expr.go:13-18](), [ast/expr.go:45-49](), [ast/expr.go:69-73](), [ast/expr.go:222-249]()

### Statement Nodes

Statements are represented by types that implement the `Stmt` interface. Common statement types include:

| Statement Type | Description | Example in JavaScript |
|----------------|-------------|----------------------|
| `BlockStatement` | Code block | `{ statements... }` |
| `IfStatement` | Conditional statement | `if (cond) {...}` |
| `ForStatement` | Loop | `for (init; test; update) {...}` |
| `ReturnStatement` | Function return | `return value;` |
| `VariableDeclaration` | Variable declaration | `const x = 1;` |
| `FunctionDeclaration` | Function declaration | `function foo() {...}` |

Sources: [ast/stmt.go:10-15](), [ast/stmt.go:22-28](), [ast/stmt.go:73-78](), [ast/stmt.go:169-189]()

## AST Node Relationships

The AST forms a hierarchical structure with nodes containing references to their child nodes. Here's a simplified visualization of how nodes relate to each other:

```mermaid
graph TD
    Program --> Statements["Statements[]"]
    
    Statements --> VarDecl["VariableDeclaration"]
    VarDecl --> VarDecls["VariableDeclarators[]"]
    VarDecls --> VarDecl1["VariableDeclarator"]
    VarDecl1 --> IdTarget["Identifier (name)"]
    VarDecl1 --> InitExpr["Expression (initializer)"]
    
    Statements --> FuncDecl["FunctionDeclaration"]
    FuncDecl --> FuncLit["FunctionLiteral"]
    FuncLit --> IdName["Identifier (name)"]
    FuncLit --> Params["ParameterList"]
    FuncLit --> Block["BlockStatement"]
    
    Block --> BlockStmts["Statements[]"]
    BlockStmts --> ReturnStmt["ReturnStatement"]
    ReturnStmt --> ReturnExpr["Expression"]
    ReturnExpr --> BinExpr["BinaryExpression"]
    BinExpr --> LeftExpr["Expression (left)"]
    BinExpr --> RightExpr["Expression (right)"]
```

Sources: [ast/node.go](), [ast/expr.go](), [ast/stmt.go]()

## AST Representation Example

To understand how JavaScript code is represented in the AST, let's examine a simple example:

JavaScript Code:
```javascript
function add(a, b) {
    return a + b;
}

const result = add(1, 2);
```

AST Representation:
```mermaid
graph TD
    Program --> Statements
    
    Statements --> FuncDecl["FunctionDeclaration"]
    FuncDecl --> FuncLit["FunctionLiteral"]
    FuncLit --> IdAdd["Identifier ('add')"]
    FuncLit --> ParamList["ParameterList"]
    FuncLit --> BlockStmt["BlockStatement"]
    
    ParamList --> IdA["Identifier ('a')"]
    ParamList --> IdB["Identifier ('b')"]
    
    BlockStmt --> BlockStmts["Statements[]"]
    BlockStmts --> ReturnStmt["ReturnStatement"]
    ReturnStmt --> ReturnArg["Expression (argument)"]
    ReturnArg --> BinExpr["BinaryExpression (+)"]
    BinExpr --> IdAExpr["Identifier ('a')"]
    BinExpr --> IdBExpr["Identifier ('b')"]
    
    Statements --> VarDecl["VariableDeclaration (const)"]
    VarDecl --> VarDeclList["VariableDeclarators[]"]
    VarDeclList --> Declarator["VariableDeclarator"]
    Declarator --> IdResult["Identifier ('result')"]
    Declarator --> CallExpr["CallExpression"]
    
    CallExpr --> IdAddCall["Identifier ('add')"]
    CallExpr --> Args["Expressions[] (arguments)"]
    Args --> Num1["NumberLiteral (1)"]
    Args --> Num2["NumberLiteral (2)"]
```

Sources: [ast/expr.go](), [ast/stmt.go](), [ast/node.go]()

## Summary

The Abstract Syntax Tree is the central data structure in the go-fAST library. It provides a structured representation of JavaScript code that can be analyzed and transformed. The AST consists of various node types organized in a hierarchical tree structure, with expressions and statements as the main categories of nodes.

Key points about the AST in go-fAST:

1. All AST nodes implement the `Node` interface, providing source position information
2. Most nodes also implement the `VisitableNode` interface for traversal
3. Expressions produce values and implement the `Expr` interface
4. Statements perform actions and implement the `Stmt` interface
5. The AST starts with a `Program` node containing a list of statements

Understanding the AST structure is essential for working with the go-fAST library, as it forms the foundation for all parsing, analysis, and code generation operations.

Sources: [ast/node.go](), [ast/expr.go](), [ast/stmt.go](), [ast/visit.go]()

---

