# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/node.go](ast/node.go)
- [generator/generator.go](generator/generator.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [parser/parser.go](parser/parser.go)

</details>



This page provides an introduction to go-fAST, a JavaScript/ECMAScript parser, analyzer, and code generation system written in Go. This document explains the system's purpose, architecture, and major components to help developers understand how the code is structured and how it works.

For details about specific components, see the dedicated pages for the [Abstract Syntax Tree (AST)](#2), [Parser System](#3), [Scope Resolution](#4), and [Code Generation](#5).

## Purpose

go-fAST provides tools for parsing JavaScript/ECMAScript source code into an Abstract Syntax Tree (AST), analyzing the code through the AST, and generating JavaScript code from the AST. The system is designed to support modern JavaScript features including arrow functions, classes, destructuring, and async/await functionality.

Sources: [go.mod:1-5](), [generator/generator.go:12-17]()

## System Architecture

The go-fAST system follows a clean separation of concerns with distinct phases for parsing, analysis, and code generation. The following diagram illustrates the high-level architecture:

### System Components Diagram

```mermaid
graph TD
    subgraph "Source Input"
        SourceCode["JavaScript Source Code"]
    end

    subgraph "Parser System"
        Parser["Parser (parser.go)"]
        Lexer["Lexical Analysis"]
        Parser --> Lexer
        SourceCode --> Parser
    end

    subgraph "AST System"
        Nodes["Node Interface (node.go)"]
        ExprNodes["Expression Nodes"]
        StmtNodes["Statement Nodes"]
        Visitor["Visitor Pattern"]
        
        Parser --> Nodes
        Nodes --> ExprNodes
        Nodes --> StmtNodes
        Nodes --> Visitor
    end

    subgraph "Semantic Analysis"
        Resolver["Scope Resolver"]
        
        Nodes --> Resolver
    end

    subgraph "Code Generation"
        Generator["Generator (generator.go)"]
        GenVisitor["GenVisitor"]
        
        Nodes --> Generator
        Generator --> GenVisitor
    end

    Generator --> OutputCode["Generated JavaScript Code"]
```

Sources: [parser/parser.go:1-20](), [ast/node.go:1-19](), [generator/generator.go:1-20]()

## Processing Pipeline

The system processes JavaScript code through several stages, each building on the output of the previous stage. The following diagram shows the processing pipeline:

### Processing Pipeline Diagram

```mermaid
flowchart LR
    A["Source Code"] --> B["Parser.ParseFile()"]
    B --> C["AST (Program)"]
    C --> D["Scope Resolution"]
    D --> E["Generator.Generate()"]
    E --> F["Output Code"]
```

Sources: [parser/parser.go:50-54](), [generator/generator.go:12-17]()

## Core Components

### Abstract Syntax Tree (AST)

The AST is the central data structure in go-fAST. It represents the parsed source code as a tree of nodes, each corresponding to a specific language construct.

The AST system defines a `Node` interface that all AST nodes implement:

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
    }
    
    class Stmt {
        <<interface>>
    }
    
    class Program {
        +Body Statements
    }
    
    VisitableNode --|> Node
    Expr --|> Node
    Stmt --|> Node
    
    Program --|> Node
```

The AST uses the Visitor pattern for tree traversal, allowing operations to be performed on nodes without modifying their implementation.

Sources: [ast/node.go:8-18](), [ast/node.go:20-22]()

### Parser System

The Parser is responsible for converting JavaScript source code into an AST. It uses a recursive descent parsing approach with the following key components:

- `parser`: The main parser structure
- `ParseFile`: Entry point function that parses source code into an AST
- Token scanning and lexical analysis
- Expression and statement parsing

The Parser maintains state including the current token, position information, and a scope stack during parsing.

Sources: [parser/parser.go:8-47](), [parser/parser.go:50-63]()

### Code Generation

The Code Generator converts an AST back into JavaScript source code. It implements the Visitor pattern to traverse the AST and generate appropriate code for each node type.

```mermaid
classDiagram
    class GenVisitor {
        +NoopVisitor
        +out strings.Builder
        +indent int
        +p VisitableNode
        +s VisitableNode
        +gen(node VisitableNode)
        +line()
        +lineAndPad()
        +Visit* methods for node types
    }
    
    GenVisitor --|> NoopVisitor
```

The `Generate` function is the entry point to the code generation process, taking a `VisitableNode` (typically the root `Program` node) and returning the generated JavaScript code as a string.

Sources: [generator/generator.go:12-17](), [generator/generator.go:19-37]()

## Code Structure and Data Flow

The following diagram illustrates how data flows through the go-fAST system:

### Data Flow Diagram

```mermaid
graph TD
    SourceCode["JavaScript Source"] --> Parser["parser.ParseFile()"]
    Parser --> AST["AST (Program)"]
    
    subgraph "Abstract Syntax Tree"
        AST --> Expressions["Expression Nodes"]
        AST --> Statements["Statement Nodes"]
        AST --> Declarations["Declaration Nodes"]
    end
    
    AST --> ScopeAnalysis["Scope Analysis"]
    ScopeAnalysis --> ResolvedAST["AST with Scope Info"]
    ResolvedAST --> Generator["generator.Generate()"]
    Generator --> OutputCode["Generated JavaScript"]
```

Sources: [parser/parser.go:50-63](), [generator/generator.go:12-17](), [ast/node.go:20-22]()

## Key Abstractions

The AST system provides specialized node types for all JavaScript language constructs:

| Category | Examples | Description |
|----------|----------|-------------|
| Expressions | `BinaryExpression`, `CallExpression`, `FunctionLiteral` | Represent code that produces a value |
| Statements | `IfStatement`, `ForStatement`, `BlockStatement` | Represent code that performs actions |
| Declarations | `VariableDeclaration`, `FunctionDeclaration`, `ClassDeclaration` | Define identifiers in a scope |
| Literals | `StringLiteral`, `NumberLiteral`, `ObjectLiteral` | Represent literal values |

Sources: [ast/node.go:24-233](), [generator/generator.go:49-739]()

## Visitor Pattern Implementation

The visitor pattern is central to go-fAST's design, used for both traversing the AST and generating code:

```mermaid
classDiagram
    class Visitor {
        <<interface>>
        +VisitProgram(n *Program)
        +VisitExpressionStatement(n *ExpressionStatement)
        +VisitVariableDeclaration(n *VariableDeclaration)
        +... methods for all node types
    }
    
    class VisitableNode {
        <<interface>>
        +VisitWith(v Visitor)
        +VisitChildrenWith(v Visitor)
    }
    
    class GenVisitor {
        +NoopVisitor
        +out strings.Builder
        +gen(node VisitableNode)
        +Visit* methods for node types
    }
    
    GenVisitor ..|> Visitor
    VisitableNode --> Visitor : uses
```

This pattern allows the implementation of operations on the AST (like code generation) without modifying the node classes themselves.

Sources: [ast/node.go:15-18](), [generator/generator.go:12-36]()

## System Requirements

go-fAST requires Go 1.20 or later, as specified in the `go.mod` file. It has a single external dependency on `github.com/nukilabs/unicodeid`.

Sources: [go.mod:1-5](), [go.sum:1-3]()

---

# Page: Abstract Syntax Tree (AST)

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

# Page: AST Expression Nodes

# AST Expression Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/class.go](ast/class.go)
- [ast/expr.go](ast/expr.go)
- [ast/func.go](ast/func.go)
- [ast/ident.go](ast/ident.go)
- [ast/lit.go](ast/lit.go)
- [ast/prop.go](ast/prop.go)

</details>



This document describes the expression node types within the Abstract Syntax Tree (AST) system of go-fAST. Expression nodes represent values, operations, and computations in JavaScript code. These nodes form the building blocks for statements and declarations. For information about statement nodes, see [AST Statement Nodes](#2.2).

## Overview

In the go-fAST system, all expressions in JavaScript code are represented by specialized node types that implement the `Expr` interface. These nodes capture different kinds of language constructs that produce values or execute operations that yield values.

```mermaid
classDiagram
    class Node {
        <<interface>>
    }
    
    class VisitableNode {
        <<interface>>
    }
    
    class Expr {
        <<interface>>
        _expr()
    }
    
    Node <|-- Expr
    VisitableNode <|-- Expr
    
    class Expression {
        Expr Expr
    }
    
    note for Expression "Container/wrapper\nfor Expr instances"
```

Sources: [ast/expr.go:5-18]()

## Expression Interface Hierarchy

The AST system defines a hierarchy of interfaces that expression nodes implement:

```mermaid
classDiagram
    class Node {
        <<interface>>
    }
    
    class VisitableNode {
        <<interface>>
    }
    
    class Expr {
        <<interface>>
        _expr()
    }
    
    class Target {
        <<interface>>
        _bindingTarget()
    }
    
    class Pattern {
        <<interface>>
        _pattern()
    }
    
    Node <|-- Expr
    VisitableNode <|-- Expr
    Expr <|-- Target
    Target <|-- Pattern
    
    note for Target "Used for assignment targets"
    note for Pattern "Used for destructuring patterns"
```

Sources: [ast/expr.go:14-32]()

## Expression Node Types

The go-fAST system defines a wide variety of expression node types to represent different JavaScript expression constructs:

### Literal Expressions

These represent constant values in JavaScript code:

| Node Type | Description | Fields |
|-----------|-------------|--------|
| `BooleanLiteral` | Boolean true/false values | `Idx, Value` |
| `NullLiteral` | JavaScript null value | `Idx` |
| `NumberLiteral` | Numeric literals | `Idx, Value, Raw` |
| `RegExpLiteral` | Regular expression literals | `Idx, Literal, Pattern, Flags` |
| `StringLiteral` | String literals | `Idx, Value, Raw` |

Sources: [ast/lit.go:4-34]()

### Container Expressions

These represent collections of values:

| Node Type | Description | Key Fields |
|-----------|-------------|------------|
| `ArrayLiteral` | Array literals (`[1, 2, 3]`) | `LeftBracket, RightBracket, Value` |
| `ObjectLiteral` | Object literals (`{a: 1}`) | `LeftBrace, RightBrace, Value` |
| `TemplateLiteral` | Template strings (`` `hello ${name}` ``) | `OpenQuote, CloseQuote, Tag, Elements, Expressions` |

Sources: [ast/expr.go:45-49](), [ast/expr.go:145-181]()

### Operator Expressions

These represent operations between expressions:

| Node Type | Description | Key Fields |
|-----------|-------------|------------|
| `AssignExpression` | Assignment operations (`a = b`) | `Operator, Left, Right` |
| `BinaryExpression` | Binary operations (`a + b`) | `Operator, Left, Right` |
| `UnaryExpression` | Unary operations (`!a`) | `Operator, Idx, Operand` |
| `UpdateExpression` | Increment/decrement (`a++`, `--b`) | `Operator, Idx, Operand, Postfix` |
| `ConditionalExpression` | Ternary operator (`a ? b : c`) | `Test, Consequent, Alternate` |
| `SequenceExpression` | Comma-separated expressions (`a, b, c`) | `Sequence` |

Sources: [ast/expr.go:58-73](), [ast/expr.go:96-100](), [ast/expr.go:158-164](), [ast/expr.go:191-202]()

### Function Expressions

These represent function definitions and calls:

| Node Type | Description | Key Fields |
|-----------|-------------|------------|
| `FunctionLiteral` | Function expressions or declarations | `Function, Name, ParameterList, Body, Async, Generator, ScopeContext` |
| `ArrowFunctionLiteral` | Arrow functions (`() => {}`) | `Start, ParameterList, Body, Async, ScopeContext` |
| `CallExpression` | Function invocations (`func()`) | `Callee, LeftParenthesis, ArgumentList, RightParenthesis` |

Sources: [ast/func.go:4-21](), [ast/expr.go:124-131](), [ast/expr.go:89-94]()

### Object-Oriented Expressions

These represent object-oriented operations:

| Node Type | Description | Key Fields |
|-----------|-------------|------------|
| `MemberExpression` | Property access (`obj.prop`, `obj[prop]`) | `Object, Property` |
| `NewExpression` | Constructor calls (`new Class()`) | `New, Callee, LeftParenthesis, ArgumentList, RightParenthesis` |
| `ThisExpression` | The `this` keyword | `Idx` |
| `SuperExpression` | The `super` keyword | `Idx` |
| `ClassLiteral` | Class definitions | `Class, RightBrace, Name, SuperClass, Body` |

Sources: [ast/expr.go:75-87](), [ast/expr.go:137-143](), [ast/expr.go:183-189](), [ast/class.go:4-11]()

### Modern JavaScript Features

These represent features from newer JavaScript versions:

| Node Type | Description | Key Fields |
|-----------|-------------|------------|
| `YieldExpression` | The `yield` keyword | `Yield, Argument, Delegate` |
| `AwaitExpression` | The `await` keyword | `Await, Argument` |
| `SpreadElement` | Spread syntax (`...arr`) | `Expression` |
| `ArrayPattern` | Array destructuring | `LeftBracket, RightBracket, Elements, Rest` |
| `ObjectPattern` | Object destructuring | `LeftBrace, RightBrace, Properties, Rest` |
| `OptionalChain` | Optional chaining (`?.`) | `Base` |
| `PrivateDotExpression` | Private field access (`this.#field`) | `Left, Identifier` |

Sources: [ast/expr.go:34-56](), [ast/expr.go:151-156](), [ast/expr.go:102-116]()

## Expression Node Relationships

The following diagram illustrates how expression nodes relate to each other in a typical AST structure:

```mermaid
graph TD
    subgraph "Expression Hierarchy"
        Expr["Expr Interface"]
        Literals["Literal Expressions"]
        Operators["Operator Expressions"]
        Containers["Container Expressions"]
        Functions["Function Expressions"]
        OOExpr["Object-Oriented Expressions"]
        ModernJS["Modern JS Features"]
        
        Expr --> Literals
        Expr --> Operators
        Expr --> Containers
        Expr --> Functions
        Expr --> OOExpr
        Expr --> ModernJS
        
        Literals --> BoolLit["BooleanLiteral"]
        Literals --> NumLit["NumberLiteral"]
        Literals --> StrLit["StringLiteral"]
        Literals --> RegExpLit["RegExpLiteral"]
        Literals --> NullLit["NullLiteral"]
        
        Operators --> BinExpr["BinaryExpression"]
        Operators --> UnaryExpr["UnaryExpression"]
        Operators --> AssignExpr["AssignExpression"]
        Operators --> UpdateExpr["UpdateExpression"]
        Operators --> CondExpr["ConditionalExpression"]
        
        Containers --> ArrLit["ArrayLiteral"]
        Containers --> ObjLit["ObjectLiteral"]
        Containers --> TempLit["TemplateLiteral"]
        
        Functions --> FuncLit["FunctionLiteral"]
        Functions --> ArrowFunc["ArrowFunctionLiteral"]
        Functions --> CallExpr["CallExpression"]
        
        OOExpr --> MemberExpr["MemberExpression"]
        OOExpr --> NewExpr["NewExpression"]
        OOExpr --> ThisExpr["ThisExpression"]
        OOExpr --> SuperExpr["SuperExpression"]
        OOExpr --> ClassLit["ClassLiteral"]
        
        ModernJS --> YieldExpr["YieldExpression"]
        ModernJS --> AwaitExpr["AwaitExpression"]
        ModernJS --> SpreadElem["SpreadElement"]
        ModernJS --> ArrPat["ArrayPattern"]
        ModernJS --> ObjPat["ObjectPattern"]
        ModernJS --> OptChain["OptionalChain"]
    end
```

Sources: [ast/expr.go:222-248](), [ast/lit.go:36-40](), [ast/func.go:23](), [ast/class.go:46-47]()

## Expression Node Components

Many expression nodes contain references to other expressions, forming a tree structure. Here's an example of how a binary expression is structured:

```mermaid
graph TD
    BinExpr["BinaryExpression\n(a + b)"]
    Left["Left Expression\n(a)"]
    Right["Right Expression\n(b)"]
    Op["Operator\n(+)"]
    
    BinExpr --> Left
    BinExpr --> Op
    BinExpr --> Right
    
    Left --> Id1["Identifier\n(a)"]
    Right --> Id2["Identifier\n(b)"]
```

Sources: [ast/expr.go:69-73]()

## Special Interfaces for Expressions

The AST system defines special interfaces for expressions that can be used in specific contexts:

### Binding Targets

The `Target` interface represents expressions that can appear on the left side of assignments:

```mermaid
classDiagram
    class Target {
        <<interface>>
        _bindingTarget()
    }
    
    class ArrayPattern {
        LeftBracket Idx
        RightBracket Idx
        Elements Expressions
        Rest *Expression
    }
    
    class ObjectPattern {
        LeftBrace Idx
        RightBrace Idx
        Properties Properties
        Rest Expr
    }
    
    class Identifier {
        Idx Idx
        Name string
        ScopeContext ScopeContext
    }
    
    class MemberExpression {
        Object *Expression
        Property *MemberProperty
    }
    
    Target <|-- ArrayPattern
    Target <|-- ObjectPattern
    Target <|-- Identifier
    Target <|-- MemberExpression
```

Sources: [ast/expr.go:20-32](), [ast/expr.go:216-220]()

### Destructuring Patterns

The `Pattern` interface is for destructuring expressions in ES6:

```mermaid
classDiagram
    class Pattern {
        <<interface>>
        _pattern()
    }
    
    class ArrayPattern {
        LeftBracket Idx
        RightBracket Idx
        Elements Expressions
        Rest *Expression
    }
    
    class ObjectPattern {
        LeftBrace Idx
        RightBrace Idx
        Properties Properties
        Rest Expr
    }
    
    Pattern <|-- ArrayPattern
    Pattern <|-- ObjectPattern
```

Sources: [ast/expr.go:29-32](), [ast/expr.go:213-214]()

## Expression Implementation Markers

The expression types implement the `Expr` interface through marker methods. These methods don't contain any logic but serve to establish the type hierarchy:

```go
func (*ArrayLiteral) _expr()         {}
func (*AssignExpression) _expr()     {}
func (*YieldExpression) _expr()      {}
func (*AwaitExpression) _expr()      {}
// ... and so on for all expression types
```

Sources: [ast/expr.go:222-248](), [ast/lit.go:36-40](), [ast/func.go:23](), [ast/class.go:46-47]()

## Conclusion

AST Expression Nodes form a comprehensive system for representing all types of JavaScript expressions. They follow a well-defined interface hierarchy and provide specialized structures for different expression types. These nodes are the building blocks used to construct the AST representation of JavaScript code, which can then be analyzed, transformed, or generated back into source code.

Each expression node type is carefully designed to capture the semantic meaning and syntactic structure of the corresponding JavaScript expression construct, making it possible to accurately represent and process JavaScript code.

---

# Page: AST Statement Nodes

# AST Statement Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/decl.go](ast/decl.go)
- [ast/stmt.go](ast/stmt.go)

</details>



This document describes the statement node types in the Abstract Syntax Tree (AST) of the go-fAST library. Statement nodes represent the executable parts of JavaScript/ECMAScript programs, such as control flow structures, loops, and declarations. For information about expression nodes, which represent values and operations, see [AST Expression Nodes](#2.1).

## The Statement Interface

All statement node types in go-fAST implement the `Stmt` interface, which extends the base `Node` and `VisitableNode` interfaces.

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
    
    class Stmt {
        <<interface>>
        +_stmt()
    }
    
    Node <|-- VisitableNode
    VisitableNode <|-- Stmt
    
    Stmt <|-- ExpressionStatement
    Stmt <|-- BlockStatement
    Stmt <|-- IfStatement
    Stmt <|-- ForStatement
    Stmt <|-- VariableDeclaration
    Stmt <|-- FunctionDeclaration
    Stmt <|-- ReturnStatement
```

Sources: [ast/stmt.go:10-15]()

## Statement Node Structure

The base statement type is a container that can hold any specific statement implementation:

```go
type Statement struct {
    Stmt Stmt `optional:"true"`
}

type Statements []Statement
```

This structure allows statements to be organized in a list, which is used in block statements and other constructs that contain multiple statements.

Sources: [ast/stmt.go:3-8]()

## Categories of Statement Nodes

Statement nodes can be grouped into several functional categories:

```mermaid
graph TD
    StmtInterface["Stmt Interface"] --> BasicStmts["Basic Statements"]
    StmtInterface --> ControlFlow["Control Flow"]
    StmtInterface --> Loops["Loop Statements"]
    StmtInterface --> Declarations["Declaration Statements"]
    StmtInterface --> ErrorHandling["Error Handling"]
    
    BasicStmts --> EmptyStmt["EmptyStatement"]
    BasicStmts --> ExprStmt["ExpressionStatement"]
    BasicStmts --> BlockStmt["BlockStatement"]
    BasicStmts --> DebuggerStmt["DebuggerStatement"]
    
    ControlFlow --> IfStmt["IfStatement"]
    ControlFlow --> SwitchStmt["SwitchStatement"]
    ControlFlow --> ReturnStmt["ReturnStatement"]
    ControlFlow --> BreakStmt["BreakStatement"]
    ControlFlow --> ContinueStmt["ContinueStatement"]
    ControlFlow --> LabelledStmt["LabelledStatement"]
    
    Loops --> WhileStmt["WhileStatement"]
    Loops --> DoWhileStmt["DoWhileStatement"]
    Loops --> ForStmt["ForStatement"]
    Loops --> ForInStmt["ForInStatement"]
    Loops --> ForOfStmt["ForOfStatement"]
    
    Declarations --> FuncDecl["FunctionDeclaration"]
    Declarations --> ClassDecl["ClassDeclaration"]
    Declarations --> VarDecl["VariableDeclaration"]
    
    ErrorHandling --> TryStmt["TryStatement"]
    ErrorHandling --> ThrowStmt["ThrowStatement"]
```

Sources: [ast/stmt.go:17-120](), [ast/decl.go:6-31]()

### Basic Statements

Basic statements represent the simplest executable constructs in JavaScript:

- **EmptyStatement**: Represents an empty statement (a single semicolon)
- **ExpressionStatement**: Contains an expression that produces a side effect
- **BlockStatement**: A sequence of statements enclosed in braces
- **DebuggerStatement**: Corresponds to the `debugger` keyword

```go
type ExpressionStatement struct {
    Expression *Expression
    Comment    string
}

type BlockStatement struct {
    LeftBrace  Idx
    List       Statements
    RightBrace Idx
    ScopeContext ScopeContext
}
```

Sources: [ast/stmt.go:22-28](), [ast/stmt.go:54-56](), [ast/stmt.go:64-66](), [ast/stmt.go:68-71]()

### Control Flow Statements

Control flow statements alter the execution flow of a program:

- **IfStatement**: Conditional execution based on a test expression
- **SwitchStatement**: Multi-way branching based on a discriminant expression
- **ReturnStatement**: Returns a value from a function
- **BreakStatement**: Exits a loop or switch statement
- **ContinueStatement**: Skips to the next iteration of a loop
- **LabelledStatement**: Provides a label for `break` or `continue` to target

```mermaid
classDiagram
    class IfStatement {
        +If Idx
        +Test *Expression
        +Consequent *Statement
        +Alternate *Statement
    }

    class SwitchStatement {
        +Switch Idx
        +Discriminant *Expression
        +Default int
        +Body CaseStatements
    }

    class ReturnStatement {
        +Return Idx
        +Argument *Expression
    }

    class BreakStatement {
        +Idx Idx
        +Label *Identifier
    }

    class ContinueStatement {
        +Idx Idx
        +Label *Identifier
    }
```

Sources: [ast/stmt.go:30-38](), [ast/stmt.go:73-78](), [ast/stmt.go:80-84](), [ast/stmt.go:86-89](), [ast/stmt.go:91-96](), [ast/stmt.go:98-101]()

### Loop Statements

Loop statements execute a block of code repeatedly:

- **WhileStatement**: Executes a statement as long as a condition is true
- **DoWhileStatement**: Executes a statement at least once, then continues while a condition is true
- **ForStatement**: Traditional C-style for loop with initializer, test, and update expressions
- **ForInStatement**: Iterates over the properties of an object
- **ForOfStatement**: Iterates over the values of an iterable object

```go
type ForStatement struct {
    For         Idx
    Initializer *ForLoopInitializer
    Update      *Expression
    Test        *Expression
    Body        *Statement
}

type ForInStatement struct {
    For    Idx
    Into   *ForInto
    Source *Expression
    Body   *Statement
}
```

Sources: [ast/stmt.go:58-62](), [ast/stmt.go:110-114](), [ast/stmt.go:122-128](), [ast/stmt.go:139-144](), [ast/stmt.go:146-151]()

### Declaration Statements

Declaration statements define new entities:

- **FunctionDeclaration**: Defines a named function
- **ClassDeclaration**: Defines a named class
- **VariableDeclaration**: Declares variables or constants with `var`, `let`, or `const`

```mermaid
classDiagram
    class FunctionDeclaration {
        +Function *FunctionLiteral
    }

    class ClassDeclaration {
        +Class *ClassLiteral
    }

    class VariableDeclaration {
        +Idx Idx
        +Token token.Token
        +List VariableDeclarators
        +Comment string
    }

    class VariableDeclarators {
        []VariableDeclarator
    }

    class VariableDeclarator {
        +Target *BindingTarget
        +Initializer *Expression
    }

    VariableDeclaration --> VariableDeclarators
    VariableDeclarators --> VariableDeclarator
```

Sources: [ast/decl.go:6-8](), [ast/decl.go:10-12](), [ast/decl.go:14-19](), [ast/decl.go:21-26]()

### Error Handling Statements

Error handling statements provide mechanisms for exception management:

- **TryStatement**: Defines a block of code to try, with error handling
- **ThrowStatement**: Throws an exception
- **CatchStatement**: Handles exceptions thrown in a try block
- **FinallyBlock**: Executes code after try/catch, regardless of the outcome

```go
type TryStatement struct {
    Try     Idx
    Body    *BlockStatement
    Catch   *CatchStatement
    Finally *BlockStatement
}

type CatchStatement struct {
    Catch     Idx
    Parameter *BindingTarget
    Body      *BlockStatement
}

type ThrowStatement struct {
    Throw    Idx
    Argument *Expression
}
```

Sources: [ast/stmt.go:48-52](), [ast/stmt.go:98-101](), [ast/stmt.go:103-108]()

## Special Node Types

### ForLoop-Related Types

For loops have special helper types to handle their various forms:

```mermaid
classDiagram
    class ForStatement {
        +For Idx
        +Initializer *ForLoopInitializer
        +Update *Expression
        +Test *Expression
        +Body *Statement
    }

    class ForLoopInitializer {
        +Initializer ForLoopInit
    }

    class ForLoopInit {
        <<interface>>
        +_forLoopInitializer()
    }

    class ForInto {
        +Into
    }

    class Into {
        <<interface>>
        +_forInto()
    }

    ForStatement --> ForLoopInitializer
    ForLoopInitializer --> ForLoopInit
    ForInStatement --> ForInto
    ForOfStatement --> ForInto
    Expression ..|> ForLoopInit
    VariableDeclaration ..|> ForLoopInit
    Expression ..|> Into
    VariableDeclaration ..|> Into
```

Note that both `Expression` and `VariableDeclaration` can serve as initializers for a `ForStatement` and as the "into" component for `ForInStatement` and `ForOfStatement`.

Sources: [ast/stmt.go:130-137](), [ast/stmt.go:153-160](), [ast/stmt.go:163-167]()

### Case Statements for Switch

Switch statements use a special `CaseStatement` type:

```go
type CaseStatement struct {
    Case       Idx
    Test       *Expression
    Consequent Statements
}

type CaseStatements []CaseStatement
```

When `Test` is `nil`, the case statement represents a `default` case.

Sources: [ast/stmt.go:40-46]()

## Integration with Other AST Components

Statement nodes frequently contain expressions as their components. For example:

- `IfStatement` has a `Test` expression
- `ReturnStatement` has an `Argument` expression
- `ExpressionStatement` wraps an `Expression`

This relationship demonstrates how statements and expressions work together to form a complete AST:

```mermaid
graph TD
    Program["Program"] --> Statements["Statements[]"]
    Statements --> Statement["Statement"]
    Statement --> Stmt["Stmt (interface)"]

    Stmt --> IfStmt["IfStatement"]
    IfStmt --> TestExpr["Test *Expression"]
    IfStmt --> ConsequentStmt["Consequent *Statement"]
    IfStmt --> AlternateStmt["Alternate *Statement"]

    Stmt --> ExprStmt["ExpressionStatement"]
    ExprStmt --> Expr["Expression"]

    Stmt --> VarDecl["VariableDeclaration"]
    VarDecl --> VarDeclList["VariableDeclarators"]
    VarDeclList --> Target["Target *BindingTarget"]
    VarDeclList --> InitExpr["Initializer *Expression"]

    Stmt --> BlockStmt["BlockStatement"]
    BlockStmt --> NestedStatements["List Statements"]
    NestedStatements --> NestedStmt["Statement"]
```

Sources: [ast/stmt.go:73-78](), [ast/stmt.go:68-71](), [ast/stmt.go:22-28](), [ast/decl.go:14-26]()

## Implementation Details

Each statement type implements the `_stmt()` method to satisfy the `Stmt` interface:

```go
func (*BadStatement) _stmt()        {}
func (*BlockStatement) _stmt()      {}
func (*BreakStatement) _stmt()      {}
// ... and so on for all statement types
```

This pattern is used to enforce type safety while allowing all statement types to be treated uniformly through the `Stmt` interface.

Sources: [ast/stmt.go:169-189](), [ast/decl.go:29-31]()

## Conclusion

Statement nodes form a critical part of the AST in go-fAST, representing all executable constructs in JavaScript code. They work alongside expression nodes to provide a complete representation of JavaScript programs, enabling parsing, analysis, and code generation.

For more information on how statement nodes are traversed and manipulated, see [AST Traversal and Manipulation](#2.3).

---

# Page: AST Traversal and Manipulation

# AST Traversal and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/clone.go](ast/clone.go)
- [ast/gen_clone.go](ast/gen_clone.go)
- [ast/gen_visit.go](ast/gen_visit.go)
- [ast/visit.go](ast/visit.go)

</details>



This document explains the mechanisms for traversing and manipulating Abstract Syntax Tree (AST) nodes in the go-fAST system. These mechanisms form the foundation for many operations in the codebase, including scope resolution (see [Scope Resolution](#4)) and code generation (see [Code Generation](#5)).

## Visitor Pattern Implementation

The go-fAST system implements the Visitor pattern to enable traversal of the AST without modifying node class definitions. This pattern separates the algorithm from the object structure on which it operates, allowing new operations to be added without changing the AST node classes.

### Visitor Interface

The core of the traversal system is the `Visitor` interface, which defines methods for visiting each type of AST node:

```mermaid
classDiagram
    class Visitor {
        <<interface>>
        +VisitProgram(n *Program)
        +VisitIdentifier(n *Identifier)
        +VisitExpressionStatement(n *ExpressionStatement)
        +VisitBinaryExpression(n *BinaryExpression)
        +... additional visit methods for all node types
    }

    class NoopVisitor {
        +V Visitor
        +VisitProgram(n *Program)
        +VisitIdentifier(n *Identifier)
        +... implementation for all node types
    }

    class VisitableNode {
        <<interface>>
        +VisitWith(v Visitor)
        +VisitChildrenWith(v Visitor)
    }

    Visitor <|-- NoopVisitor
    VisitableNode -- Visitor : uses >
```

Each AST node implements two critical methods:

1. `VisitWith(v Visitor)`: Dispatches to the appropriate visitor method based on the node type
2. `VisitChildrenWith(v Visitor)`: Recursively visits all child nodes

Sources: [ast/visit.go:4-89](), [ast/visit.go:346-929]()

### NoopVisitor Pattern

The `NoopVisitor` struct provides a default implementation of the Visitor interface that simply calls `VisitChildrenWith` on each node, enabling depth-first traversal without additional logic:

```mermaid
flowchart TD
    subgraph "AST Traversal Sequence"
        A["Program Node"] -->|"1. v.VisitProgram()"| B["Visit Program"]
        B -->|"2. n.VisitChildrenWith()"| C["Visit Body (Statements)"]
        C -->|"3. Iterate through statements"| D["Visit Statement 1"]
        C -->|"4. Iterate through statements"| E["Visit Statement 2"]
        D -->|"5. Recursive traversal"| F["Visit child nodes of Statement 1"]
        E -->|"6. Recursive traversal"| G["Visit child nodes of Statement 2"]
    end
```

Sources: [ast/visit.go:90-345]()

### Custom Visitor Implementation

To implement a custom visitor, you can either:

1. Implement the full `Visitor` interface
2. Embed `NoopVisitor` and override only the methods you need

Example pattern for creating a custom visitor:

```go
type MyVisitor struct {
    ast.NoopVisitor
}

func NewMyVisitor() *MyVisitor {
    v := &MyVisitor{}
    v.V = v  // Point NoopVisitor's V field to self
    return v
}

// Override only the needed methods
func (v *MyVisitor) VisitIdentifier(n *ast.Identifier) {
    // Custom logic for identifiers
    n.VisitChildrenWith(v)  // Continue traversal
}
```

Sources: [ast/visit.go:90-345]()

## AST Node Cloning

The cloning system provides mechanisms to create deep copies of AST nodes, which is essential for AST transformations that need to preserve the original AST.

### Clone Method Implementation

Each AST node implements a `Clone()` method that creates a deep copy of itself and all its children:

```mermaid
flowchart TD
    A["Clone Program Node"] --> B["1. Create new Program struct"]
    B --> C["2. Clone Body field (Statements)"]
    C --> D["3. Iterate through each Statement"]
    D --> E["4. Clone each Statement recursively"]
    E --> F["5. Clone each Expression recursively"]
    F --> G["6. Return fully cloned Program"]
```

Sources: [ast/clone.go:4-684]()

### Handling Different Node Types

The cloning system handles different types of AST nodes:

1. **Struct Nodes**: Clone all fields, recursively cloning child nodes
2. **Collection Nodes**: Create new collections and clone each element
3. **Interface Fields**: Use type switching to determine the concrete type before cloning
4. **Optional Fields**: Check for nil before attempting to clone

This table shows examples of how different types of nodes are cloned:

| Node Type | Example | Cloning Mechanism |
|-----------|---------|-------------------|
| Simple Node | `BooleanLiteral` | Copy primitive values |
| Container Node | `BlockStatement` | Clone container and all children |
| Collection | `Statements` | Create new collection and clone each element |
| Optional Field | `IfStatement.Alternate` | Check for nil before cloning |
| Interface Field | `Expression.Expr` | Type switch to determine concrete type |

Sources: [ast/clone.go:4-684]()

## Common Usage Patterns

### Traversal with Side Effects

A common pattern is to traverse the AST to collect information or perform side effects:

```mermaid
flowchart LR
    subgraph "Example: Collecting Identifiers"
        A["AST Root"] --> B["Visitor"]
        B --> C["Identifier Collection"]
        D["Custom VisitIdentifier()"] --> C
        B --> D
    end
```

### AST Transformation

To transform an AST while preserving the original:

1. Clone the original AST
2. Apply transformations to the cloned AST
3. Return the modified AST

```mermaid
flowchart TD
    A["Original AST"] -->|"Clone()"| B["Cloned AST"]
    B --> C["Apply Visitor for Transformation"]
    C --> D["Modified AST"]
    A -->|"Original preserved"| E["Further Processing"]
    D -->|"Transformation complete"| F["Code Generation"]
```

### Visitor Implementation Hierarchy

In practice, you'll often see a hierarchy of visitors for different purposes:

```mermaid
classDiagram
    class Visitor {
        <<interface>>
    }
    
    class NoopVisitor {
        +V Visitor
    }
    
    class AnalysisVisitor {
        +collectData()
    }
    
    class TransformVisitor {
        +applyTransformation()
    }
    
    class CodeGenVisitor {
        +generateCode()
    }
    
    Visitor <|-- NoopVisitor
    NoopVisitor <|-- AnalysisVisitor
    NoopVisitor <|-- TransformVisitor
    NoopVisitor <|-- CodeGenVisitor
```

## Implementation Details

### Code Generation

Both the visitor pattern and cloning mechanism are implemented using code generation to ensure consistency and reduce maintenance burden:

1. `gen_visit.go`: Generates the visitor interface and implementation
2. `gen_clone.go`: Generates clone methods for all AST node types

This approach ensures that new AST node types are automatically supported for traversal and cloning.

Sources: [ast/gen_visit.go:1-289](), [ast/gen_clone.go:1-468]()

### Memory Efficiency

Cloned nodes maintain the same structural relationships as the original nodes but are independent instances in memory. This is important when you need to transform the AST without modifying the original.

## Example Use Cases

1. **Scope Resolution**: Traverses the AST to build scope information
2. **Code Generation**: Traverses the AST to generate output code
3. **AST Transformation**: Modifies the AST (e.g., for optimization)
4. **Static Analysis**: Analyzes code without execution
5. **Tree Manipulation**: Restructures the AST (e.g., for compilation)

Each of these use cases leverages the visitor pattern for traversal and often the cloning mechanism for preserving the original AST.

---

# Page: Parser System

# Parser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/expression.go](parser/expression.go)
- [parser/lexer.go](parser/lexer.go)
- [parser/parser.go](parser/parser.go)
- [parser/statement.go](parser/statement.go)

</details>



The Parser System is a core component of go-fAST that converts JavaScript/ECMAScript source code into an Abstract Syntax Tree (AST). It implements a recursive descent parser that handles the complexities of JavaScript syntax, including expressions, statements, lexical declarations, and modern language features such as destructuring, arrow functions, classes, and async/await.

For information about the AST nodes themselves, see [Abstract Syntax Tree (AST)](#2), and for details about scope resolution which operates on the AST, see [Scope Resolution](#4).

## Architecture Overview

The Parser System consists of several tightly integrated components:

1. **Lexer**: Performs lexical analysis, converting source text into a stream of tokens
2. **Parser**: Coordinates the parsing process and manages state
3. **Expression Parser**: Handles parsing of expressions based on precedence rules
4. **Statement Parser**: Processes statements and declarations
5. **Scope Manager**: Tracks lexical scopes during parsing

### Parser System Architecture Diagram

```mermaid
graph TD
    SourceCode["Source Code String"] --> Parser
    
    subgraph "Parser System"
        Parser["parser struct"] -->|scans tokens| Lexer["Lexical Scanner"]
        Parser -->|parses expressions| ExpressionParser["Expression Parser"]
        Parser -->|parses statements| StatementParser["Statement Parser"]
        Parser -->|manages scope| ScopeManager["Scope Manager"]
        
        Lexer -->|produces| Tokens["Token Stream"]
        Tokens -->|consumed by| ExpressionParser
        Tokens -->|consumed by| StatementParser
        
        ExpressionParser <-->|mutual recursion| StatementParser
    end
    
    Parser --> AST["AST (Program Node)"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Parser,Lexer,ExpressionParser,StatementParser,ScopeManager component;
```

Sources: [parser/parser.go:8-120](), [parser/lexer.go:16-95](), [parser/expression.go:10-786](), [parser/statement.go:8-950]()

### Parsing Process Flow

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Parser as Parser
    participant Lexer as Lexer
    participant Expr as Expression Parser
    participant Stmt as Statement Parser
    participant AST as AST

    Client->>Parser: ParseFile(sourceCode)
    activate Parser
    Parser->>Parser: newParser(sourceCode)
    Parser->>Parser: parse()
    Parser->>Parser: openScope()
    Parser->>Lexer: scan() (next token)
    
    Parser->>Parser: parseProgram()
    activate Parser
    
    loop For each statement in program
        Parser->>Stmt: parseStatement()
        activate Stmt
        
        alt Switch on token type
            Stmt->>Stmt: parseBlockStatement()
            Stmt->>Stmt: parseIfStatement()
            Stmt->>Stmt: parseForOrForInStatement()
            Stmt->>Stmt: parseLexicalDeclaration()
            Stmt->>Stmt: parseFunctionDeclaration()
            Stmt->>Stmt: parseClassDeclaration()
            Stmt->>Expr: parseExpression()
            activate Expr
            Expr-->>Stmt: Expression
            deactivate Expr
        end
        
        Stmt-->>Parser: Statement
        deactivate Stmt
    end
    
    Parser-->>AST: Program Node
    deactivate Parser
    
    Parser-->>Client: Program, Error
    deactivate Parser
```

Sources: [parser/parser.go:50-63](), [parser/statement.go:22-828](), [parser/expression.go:360-1378]()

## Lexical Analysis

The lexer converts the source code string into a sequence of tokens. It handles JavaScript tokens including keywords, identifiers, literals, and operators.

### Key Lexer Features

- Unicode support for identifiers
- Template literal parsing
- Regular expression literal detection
- Automatic semicolon insertion
- Comment handling (single and multi-line)
- Number literal parsing (decimal, hex, octal, binary)

### Lexer State Machine

```mermaid
stateDiagram-v2
    [*] --> Scanning
    Scanning --> Identifier: isIdentifierStart
    Scanning --> Number: isDigit
    Scanning --> String: " or '
    Scanning --> Template: `
    Scanning --> RegExp: / (context-dependent)
    Scanning --> Comment: // or /*
    Scanning --> Operator: + - * / etc.
    Scanning --> Punctuator: { } ( ) etc.
    
    Identifier --> Scanning: !isIdentifierPart
    Number --> Scanning: !isDigit && !isExponent
    String --> Scanning: matching quote
    Template --> Scanning: `
    Template --> Expression: ${
    Expression --> Template: }
    RegExp --> Scanning: /
    Comment --> Scanning: newline or */
    Operator --> Scanning
    Punctuator --> Scanning
    
    Scanning --> [*]: EOF
```

Sources: [parser/lexer.go:236-508](), [parser/lexer.go:510-569](), [parser/lexer.go:710-854]()

### Token Processing

The parser's `scan()` method processes characters from the input stream and categorizes them into tokens such as identifiers, keywords, literals, and operators. It handles complex scenarios like:

- Disambiguating division operators (`/`) from regular expression literals
- Handling escaped keywords in identifiers
- Tracking line terminators for automatic semicolon insertion
- Processing multi-character operators with proper precedence

Sources: [parser/lexer.go:236-508](), [parser/lexer.go:178-210]()

## Expression Parsing

Expression parsing is handled through a set of methods implementing the Pratt parsing algorithm (recursive descent with precedence climbing). This enables proper handling of operator precedence without requiring a separate grammar definition.

### Expression Parsing Hierarchy

```mermaid
graph TD
    PE["parseExpression"]
    PAE["parseAssignmentExpression"]
    PCE["parseConditionalExpression"]
    PLO["parseLogicalOrExpression"]
    PLA["parseLogicalAndExpression"]
    PBO["parseBitwiseOrExpression"]
    PBEO["parseBitwiseExclusiveOrExpression"]
    PBA["parseBitwiseAndExpression"]
    PEE["parseEqualityExpression"]
    PRE["parseRelationalExpression"]
    PSE["parseShiftExpression"]
    PAD["parseAdditiveExpression"]
    PM["parseMultiplicativeExpression"]
    PEX["parseExponentiationExpression"]
    PUE["parseUnaryExpression"]
    PUPE["parseUpdateExpression"]
    PLHSE["parseLeftHandSideExpressionAllowCall"]
    PLHS["parseLeftHandSideExpression"]
    PPE["parsePrimaryExpression"]
    
    PE --> PAE
    PAE --> PCE
    PCE --> PLO
    PLO --> PLA
    PLA --> PBO
    PBO --> PBEO
    PBEO --> PBA
    PBA --> PEE
    PEE --> PRE
    PRE --> PSE
    PSE --> PAD
    PAD --> PM
    PM --> PEX
    PEX --> PUE
    PUE --> PUPE
    PUPE --> PLHSE
    PLHSE --> PLHS
    PLHS --> PPE
```

Sources: [parser/expression.go:1200-1378](), [parser/expression.go:1001-1157](), [parser/expression.go:898-991](), [parser/expression.go:735-876]()

### Primary Expressions

Primary expressions are the basic building blocks, parsed by `parsePrimaryExpression()`, and include:

- Identifiers
- Literals (string, number, boolean, null, regex)
- Object literals
- Array literals
- Function expressions
- Class expressions
- Template literals
- Parenthesized expressions

The parser handles nesting and recursion through mutual calls between expression and statement parsing functions.

Sources: [parser/expression.go:20-104](), [parser/expression.go:500-550](), [parser/expression.go:251-441]()

### Advanced Expression Features

The expression parser handles modern JavaScript features including:

- Arrow functions (with various parameter forms)
- Destructuring patterns (array and object)
- Spread/rest operators
- Optional chaining (`?.`)
- Nullish coalescing (`??`)
- Tagged template literals

Sources: [parser/expression.go:1158-1198](), [parser/expression.go:1408-1534](), [parser/expression.go:710-786]()

## Statement Parsing

Statement parsing begins with the `parseStatement()` method, which dispatches to specialized parsers based on the current token. The statement parser creates appropriate AST nodes for various JavaScript statements.

### Statement Type Decision Tree

```mermaid
graph TD
    PS["parseStatement()"] --> |token switch| Decision
    Decision -->|token.Semicolon| Empty["parseEmptyStatement()"]
    Decision -->|token.LeftBrace| Block["parseBlockStatement()"]
    Decision -->|token.If| If["parseIfStatement()"]
    Decision -->|token.Do| Do["parseDoWhileStatement()"]
    Decision -->|token.While| While["parseWhileStatement()"]
    Decision -->|token.For| For["parseForOrForInStatement()"]
    Decision -->|token.Break| Break["parseBreakStatement()"]
    Decision -->|token.Continue| Continue["parseContinueStatement()"]
    Decision -->|token.Return| Return["parseReturnStatement()"]
    Decision -->|token.With| With["parseWithStatement()"]
    Decision -->|token.Switch| Switch["parseSwitchStatement()"]
    Decision -->|token.Throw| Throw["parseThrowStatement()"]
    Decision -->|token.Try| Try["parseTryStatement()"]
    Decision -->|token.Debugger| Debugger["parseDebuggerStatement()"]
    Decision -->|token.Var/Let/Const| VarDec["parseLexicalDeclaration()"]
    Decision -->|token.Function| FuncDec["parseFunctionDeclaration()"]
    Decision -->|token.Class| ClassDec["parseClassDeclaration()"]
    Decision -->|token.Async| Async["parseMaybeAsyncFunction()"]
    Decision -->|default| ExprStmt["parseExpression() + ExpressionStatement"]
    
    ExprStmt -->|identifier + colon| Label["Labelled Statement"]
```

Sources: [parser/statement.go:31-120](), [parser/statement.go:637-728](), [parser/statement.go:741-956]()

### Control Flow Statements

The parser handles a variety of control flow statements:

- If-else statements
- Loops (while, do-while, for, for-in, for-of)
- Switch statements with case clauses
- Try-catch-finally blocks
- Break and continue with optional labels

Sources: [parser/statement.go:758-819](), [parser/statement.go:500-547](), [parser/statement.go:122-155](), [parser/statement.go:836-917]()

### Declarations

The statement parser handles declarations including:

- Function declarations (regular, async, generator)
- Class declarations with methods and fields
- Variable declarations (var, let, const)
- Method definitions within classes and objects

Sources: [parser/statement.go:198-265](), [parser/statement.go:290-441](), [parser/statement.go:741-756]()

## Scope Management

The parser maintains scope information during parsing, which is crucial for implementing JavaScript's scoping rules correctly. The scope tracking affects:

- Let/const handling in different contexts
- Function parameters
- Block scopes
- Function body scopes
- Module scopes

Key scope flags include:
- `allowLet` - Whether let declarations are allowed in the current context
- `allowYield` - Whether yield expressions are allowed (inside generators)
- `allowAwait` - Whether await expressions are allowed (inside async functions)
- `inFunction` - Whether we're parsing inside a function
- `inIteration` - Whether we're inside a loop
- `inAsync` - Whether we're in an async context
- `labels` - Currently active statement labels

Sources: [parser/statement.go:576-583](), [parser/statement.go:256-265](), [parser/statement.go:97-105]()

## Error Handling and Recovery

The parser implements error recovery mechanisms to continue parsing after encountering syntax errors. This allows it to report multiple errors in a single parse and generate a partial AST even when the source has errors.

The main recovery techniques include:

- Synchronization at statement boundaries
- Insertion of missing tokens in common error cases
- Creation of BadStatement and InvalidExpression nodes
- State tracking with mark/restore capabilities
- Limiting maximum recovery attempts to prevent infinite loops

Sources: [parser/statement.go:919-950](), [parser/expression.go:101-104](), [parser/expression.go:1253-1325](), [parser/lexer.go:201-227]()

## API and Usage

The main entry point to the Parser System is the `ParseFile` function, which takes a source string and returns an AST:

```go
func ParseFile(src string) (*ast.Program, error)
```

This function creates a new parser, initializes it with the source, and triggers the parsing process.

### Parsing Process Steps

1. Create a new parser instance with the source code
2. Initialize the parser state (token stream, scope, etc.)
3. Enter the top-level scope
4. Parse the program by processing statements until EOF
5. Return the AST (Program node) and any encountered errors

Sources: [parser/parser.go:50-63](), [parser/statement.go:821-828](), [parser/parser.go:66-120]()

## Conclusion

The Parser System in go-fAST implements a complete JavaScript/ECMAScript parser that converts source code into an Abstract Syntax Tree. It supports modern JavaScript features and provides error recovery for robustness. The recursive descent implementation with precedence climbing allows for a clean translation of the language grammar into code, while the scope tracking ensures correct semantics for JavaScript's variable scoping rules.

---

# Page: Lexical Analysis

# Lexical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/lexer.go](parser/lexer.go)

</details>



This document provides a comprehensive overview of the lexical analysis system in go-fAST, which transforms raw JavaScript/ECMAScript source code into a stream of tokens that can be processed by the parser. Lexical analysis is the first phase of the parsing pipeline, where source code is broken down into its atomic components (tokens) for further syntactic analysis. For information about how these tokens are used to build expressions and statements, see [Expression Parsing](#3.2) and [Statement Parsing](#3.3).

## Lexer Architecture

The lexical analyzer in go-fAST is implemented as part of the parser system and works by scanning source code character by character, identifying tokens, and handling special cases like whitespace, comments, and line terminators.

```mermaid
flowchart LR
    subgraph "Lexical Analysis Process"
        A["Source Code"] --> B["Character Stream"]
        B --> C["Token Recognition"]
        C --> D["Token Stream"]
    end
    
    subgraph "Token Types"
        D --> E["Identifiers"]
        D --> F["Keywords"]
        D --> G["Literals"]
        D --> H["Operators"]
        D --> I["Punctuation"]
    end
    
    subgraph "Special Handling"
        C --> J["Comments"]
        C --> K["Whitespace"]
        C --> L["Line Terminators"]
        C --> M["Semicolon Insertion"]
    end
```

Sources: [parser/lexer.go:236-509]()

### Character Processing

The lexer reads input character-by-character using dedicated methods for character handling:

- `read()`: Advances to the next character in the input
- `_peek()`: Looks ahead one character without advancing
- Special handling for UTF-8 characters ensures proper Unicode support

```mermaid
flowchart TD
    A["read() Method"] --> B{"Is ASCII?"}
    B -->|"Yes"| C["Simple Processing"]
    B -->|"No"| D["UTF-8 Decode"]
    D --> E{"Valid UTF-8?"}
    E -->|"No"| F["Error: Invalid UTF-8"]
    E -->|"Yes"| G["Process UTF-8 Character"]
    A --> H["Update Position"]
    H --> I["Update Current Character"]
```

Sources: [parser/lexer.go:571-594]()

## Token Recognition

The main scanning function `scan()` identifies different token types and returns the token type, literal string, parsed value, and position. It processes the input in a single pass, making it efficient.

```mermaid
flowchart TD
    A["scan() Method"] --> B["Skip Whitespace"]
    B --> C["Record Position"]
    C --> D{"First Character Type?"}
    
    D -->|"Letter, $, _"| E["Scan Identifier"]
    D -->|"Digit"| F["Scan Number"]
    D -->|"Operator, Punctuation"| G["Process Operator/Punctuation"]
    D -->|"Quote"| H["Scan String"]
    D -->|"Backtick"| I["Template Literal"]
    D -->|"Comment Marker"| J["Process Comment"]
    D -->|"EOF"| K["Return EOF Token"]
    
    E --> L["Check for Keywords"]
    
    G --> M{"Compound Operator?"}
    M -->|"Yes"| N["Use switchN Methods"]
    M -->|"No"| O["Simple Token"]
    
    J --> P["Skip to End of Comment"]
    P --> A
    
    E --> Q["Return Token"]
    F --> Q
    N --> Q
    O --> Q
    H --> Q
    I --> Q
    K --> Q
```

Sources: [parser/lexer.go:236-509](), [parser/lexer.go:511-569]()

### Identifiers and Keywords

The lexer recognizes identifiers (variable names, function names, etc.) and keywords using the `scanIdentifier()` method:

- Handles ASCII and Unicode identifiers
- Processes escape sequences in identifiers
- Distinguishes between regular identifiers and JavaScript keywords
- Special handling for contextual keywords like `async`

```mermaid
flowchart TD
    A["scanIdentifier()"] --> B["Record Start Position"]
    B --> C["Process Characters"]
    C --> D{"Is Escape Sequence?"}
    D -->|"Yes"| E["Process Escape"]
    D -->|"No"| F["Add to Identifier"]
    
    E --> G{"Valid Escape?"}
    G -->|"No"| H["Return Error"]
    G -->|"Yes"| I["Add Escaped Character"]
    
    F --> J{"More Characters?"}
    I --> J
    J -->|"Yes"| C
    J -->|"No"| K["Extract Literal String"]
    
    K --> L{"Has Escapes?"}
    L -->|"Yes"| M["Parse Escape Sequences"]
    L -->|"No"| N["Use Literal As-Is"]
    
    M --> O["Return Identifier/Keyword"]
    N --> O
```

Sources: [parser/lexer.go:81-177](), [parser/lexer.go:52-79]()

### Numeric Literals

The lexer handles various numeric formats:
- Decimal: `123`, `123.456`, `123e45`
- Hexadecimal: `0xFF`
- Octal: `0o777`
- Binary: `0b1010`
- Legacy octal: `0777`

The `scanNumericLiteral()` method processes these formats and returns the appropriate token:

```mermaid
flowchart TD
    A["scanNumericLiteral()"] --> B["Record Start Position"]
    B --> C{"Starts with Decimal Point?"}
    
    C -->|"Yes"| D["Scan Mantissa in Base 10"]
    C -->|"No"| E{"Starts with 0?"}
    
    E -->|"Yes"| F{"Followed by x, X, o, O, b, B?"}
    F -->|"Yes"| G["Determine Base"]
    G --> H["Scan Mantissa in That Base"]
    F -->|"No"| I["Legacy Octal or Decimal"]
    E -->|"No"| J["Scan Mantissa in Base 10"]
    
    I --> K{"Followed by Decimal Point?"}
    J --> K
    D --> L{"Followed by Exponent?"}
    K -->|"Yes"| M["Scan Fractional Part"]
    K -->|"No"| L
    
    M --> L
    L -->|"Yes"| N["Scan Exponent"]
    L -->|"No"| O["Validate End of Number"]
    N --> O
    
    H --> O
    O --> P["Return Number Token"]
```

Sources: [parser/lexer.go:1181-1242](), [parser/lexer.go:698-702]()

### String Literals

String literals are handled by the `scanString()` method, which processes:
- Single and double quotes
- Escape sequences
- Unicode characters
- Line terminators in strings

```mermaid
flowchart TD
    A["scanString()"] --> B["Record Quote Character"]
    B --> C["Process Characters"]
    C --> D{"End of String?"}
    D -->|"Yes"| E["Extract Literal"]
    D -->|"No"| F{"Escape Sequence?"}
    
    F -->|"Yes"| G["Process Escape"]
    F -->|"No"| H["Add Character"]
    
    G --> I{"Valid Escape?"}
    I -->|"No"| J["Return Error"]
    I -->|"Yes"| K["Add Escaped Character"]
    
    H --> L{"More Characters?"}
    K --> L
    L -->|"Yes"| C
    L -->|"No"| M["Unterminated String Error"]
    
    E --> N["Parse Escape Sequences"]
    N --> O["Return String Token"]
```

Sources: [parser/lexer.go:778-839](), [parser/lexer.go:704-776]()

## Special Features

### Unicode Support

The lexer provides comprehensive Unicode support, crucial for modern JavaScript:

- Full support for Unicode identifiers (variable names, function names)
- Unicode string literals
- Unicode escape sequences in the form `\uXXXX` and `\u{XXXXX}`
- Proper handling of surrogate pairs for characters beyond the BMP

Sources: [parser/lexer.go:52-79](), [parser/lexer.go:994-1179]()

### Automatic Semicolon Insertion

JavaScript allows omitting semicolons in certain situations. The lexer implements the automatic semicolon insertion (ASI) rules:

- Tracks when a token can end a statement (via `insertSemicolon` flag)
- Detects line terminators and inserts implicit semicolons (via `implicitSemicolon` flag)
- Special handling for tokens that commonly end statements (e.g., `return`, `break`, `continue`)

This table shows examples of tokens and their semicolon insertion behavior:

| Token Type | Can End Statement | Example |
|------------|-------------------|---------|
| Identifier | Yes | `variable` |
| Number | Yes | `123` |
| String | Yes | `"hello"` |
| `this` | Yes | `this` |
| `return` | Yes | `return` |
| `break` | Yes | `break` |
| `)` | Yes | `)` |
| `]` | Yes | `]` |
| `}` | Yes | `}` |
| `++`, `--` | Yes | `i++` |
| Operators | No | `+`, `-`, `*` |
| `,` | No | `,` |

Sources: [parser/lexer.go:236-509]()

### Comments

The lexer handles two types of comments:

1. Single-line comments: `// comment`
2. Multi-line comments: `/* comment */`

Comments are entirely skipped during tokenization and don't produce tokens. However, multi-line comments can affect automatic semicolon insertion when they contain line terminators.

```mermaid
flowchart TD
    A["scan() Method"] --> B{"'/' Character?"}
    B -->|"No"| C["Process Other Characters"]
    B -->|"Yes"| D{"Next is '/'?"}
    
    D -->|"Yes"| E["Single-Line Comment"]
    D -->|"No"| F{"Next is '*'?"}
    
    F -->|"Yes"| G["Multi-Line Comment"]
    F -->|"No"| H["Division Operator"]
    
    E --> I["Skip to End of Line"]
    G --> J["Skip to */"]
    
    I --> K["Continue Scanning"]
    J --> L{"Contains Line Terminator?"}
    L -->|"Yes"| M["Set implicitSemicolon Flag"]
    L -->|"No"| N["No Special Handling"]
    
    M --> K
    N --> K
```

Sources: [parser/lexer.go:596-630]()

### State Management

The lexer includes mechanisms to save and restore its state, which is useful for lookahead and backtracking:

- `mark()`: Saves the current lexer state
- `restore()`: Restores a previously saved state
- `peek()`: Looks ahead to the next token without consuming it

This enables more complex parsing strategies in the parser component.

Sources: [parser/lexer.go:201-234]()

## Integration with Parser

The lexical analyzer is tightly integrated with the parser, forming the first stage of the parsing pipeline:

```mermaid
flowchart LR
    A["Source Code"] --> B["Lexer"]
    B --> C["Token Stream"]
    C --> D["Parser"]
    D --> E["AST"]
    
    subgraph "Lexical Analysis"
        B
    end
    
    subgraph "Syntactic Analysis"
        D
    end
    
    F["scan()"] --> G["Token"]
    G --> H["Parser Methods"]
```

The parser calls `scan()` repeatedly to obtain a stream of tokens, which it then uses to build an Abstract Syntax Tree (AST). For more information on how the parser uses these tokens, see [Expression Parsing](#3.2).

Sources: [parser/lexer.go:229-234]()

---

# Page: Expression Parsing

# Expression Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/expression.go](parser/expression.go)

</details>



This document details the expression parsing subsystem within the go-fast parser. The expression parser is responsible for transforming JavaScript/ECMAScript expressions in source code into an Abstract Syntax Tree (AST) representation, handling all the complexity of operator precedence, associativity, and special expression types found in modern JavaScript.

For information about statement parsing, see [Statement Parsing](#3.3). For information about lexical analysis that transforms source text into tokens before expression parsing, see [Lexical Analysis](#3.1).

## Overview of Expression Parsing Architecture

The expression parser in go-fast uses a recursive descent approach with distinct parsing functions for different expression types. Each function handles a specific level of JavaScript's operator precedence, creating a hierarchical parsing structure that naturally enforces correct precedence relationships.

```mermaid
flowchart TD
    Source["JavaScript Expression Source"] --> Tokens["Token Stream"]
    Tokens --> Parser["Parser"]
    Parser --> ExpressionAST["Expression AST"]

    subgraph "Expression Parser System"
        Parser --> PrimaryExpr["Primary Expression Parser"]
        Parser --> OperatorExpr["Operator Expression Parser"]
        Parser --> SpecialExpr["Special Expression Parser"]

        PrimaryExpr --> Identifiers["Identifiers"]
        PrimaryExpr --> Literals["Literals"]
        PrimaryExpr --> ObjectsArrays["Objects & Arrays"]
        
        OperatorExpr --> Binary["Binary Operators"]
        OperatorExpr --> Unary["Unary Operators"]
        OperatorExpr --> Member["Member Access"]
        
        SpecialExpr --> ArrowFunc["Arrow Functions"]
        SpecialExpr --> TemplateLit["Template Literals"]
        SpecialExpr --> Destructuring["Destructuring Patterns"]
    end
```

Sources: [parser/expression.go:3-1630]()

## Expression Parser Hierarchy

The expression parser establishes a hierarchy of parsing functions that mirror JavaScript's operator precedence rules. Each function processes expressions at its level and delegates to higher-precedence functions for subexpressions.

```mermaid
flowchart TD
    parseExpr["parseExpression\n(Comma)"] --> parseAssign["parseAssignmentExpression\n(=, +=, etc.)"]
    parseAssign --> parseCond["parseConditionalExpression\n(? :)"]
    parseCond --> parseLogOr["parseLogicalOrExpression\n(|| ??)"]
    parseLogOr --> parseLogAnd["parseLogicalAndExpression\n(&&)"]
    parseLogAnd --> parseBitOr["parseBitwiseOrExpression\n(|)"]
    parseBitOr --> parseBitXor["parseBitwiseExclusiveOrExpression\n(^)"]
    parseBitXor --> parseBitAnd["parseBitwiseAndExpression\n(&)"]
    parseBitAnd --> parseEqual["parseEqualityExpression\n(==, !=, ===, !==)"]
    parseEqual --> parseRel["parseRelationalExpression\n(<, >, <=, >=, instanceof, in)"]
    parseRel --> parseShift["parseShiftExpression\n(<<, >>, >>>)"]
    parseShift --> parseAdd["parseAdditiveExpression\n(+, -)"]
    parseAdd --> parseMult["parseMultiplicativeExpression\n(*, /, %)"]
    parseMult --> parseExp["parseExponentiationExpression\n(**)"]
    parseExp --> parseUnary["parseUnaryExpression\n(!, ~, +, -, typeof, etc.)"]
    parseUnary --> parseUpdate["parseUpdateExpression\n(++, --)"]
    parseUpdate --> parseLHS["parseLeftHandSideExpressionAllowCall\n(., [], ())"]
    parseLHS --> parsePrimary["parsePrimaryExpression\n(literals, identifiers, etc.)"]
```

Sources: [parser/expression.go:710-1378]()

## Primary Expressions

Primary expressions are the most basic form of expressions in JavaScript, including literals, identifiers, and various syntactic constructs.

### Literals and Identifiers

The parser handles various literal types including:
- Null literals
- Boolean literals
- String literals
- Number literals
- Regular expression literals
- Array literals
- Object literals
- Template literals

Identifiers are parsed with special handling for reserved words and contextual keywords like `await` and `yield` which depend on the current parsing context.

```mermaid
flowchart LR
    subgraph "parsePrimaryExpression"
        direction TB
        ID["Identifiers\n(variable names)"]
        Null["Null Literals\n(null)"]
        Bool["Boolean Literals\n(true, false)"]
        Str["String Literals\n('text', \"text\")"]
        Num["Number Literals\n(123, 45.67)"]
        Regex["RegExp Literals\n(/pattern/flags)"]
        Obj["Object Literals\n({prop: value})"]
        Arr["Array Literals\n([item1, item2])"]
        Tmpl["Template Literals\n(`template ${expr}`)"]
        This["This Expression\n(this)"]
        Parens["Parenthesized Expressions\n((expr))"]
        Func["Function Expressions\n(function() {})"]
        Class["Class Expressions\n(class {})"]
    end
```

Sources: [parser/expression.go:20-104](), [parser/expression.go:214-249](), [parser/expression.go:500-591]()

### Object and Array Literals

Object literals are parsed as collections of properties which can be:
- Simple key-value properties
- Shorthand properties
- Computed properties
- Method definitions
- Getters and setters
- Spread properties

Array literals are parsed as ordered lists of expressions that may include:
- Regular expressions
- Spread elements
- Elided elements (empty slots)

Sources: [parser/expression.go:325-521](), [parser/expression.go:523-551]()

## Left-Hand Side Expressions

Left-hand side expressions include member expressions, call expressions, and new expressions, which form the basis for accessing properties and invoking functions.

### Member Access

The parser handles various ways to access object properties:
- Dot notation (`object.property`)
- Bracket notation (`object[expression]`)
- Private field access (`object.#privateField`)

Sources: [parser/expression.go:625-676]()

### Function Calls and New Expressions

Call expressions are parsed as:
- A callee expression
- A list of arguments, optionally including spread elements

New expressions follow a similar pattern but create new object instances:
- The `new` keyword
- A constructor expression
- Optional constructor arguments

Sources: [parser/expression.go:593-709]()

## Operators and Expressions

### Update Expressions

Update expressions include increment (`++`) and decrement (`--`) operators, which can be prefix or postfix.

```
a++    // Postfix increment
--b    // Prefix decrement
```

The parser verifies that the operand is a valid assignable expression (identifier or member expression).

Sources: [parser/expression.go:789-833]()

### Unary Expressions

Unary expressions include operators like `+`, `-`, `!`, `~`, `typeof`, `void`, `delete`, and `await`. The parser handles `await` expressions specially, ensuring they are only allowed in appropriate contexts.

Sources: [parser/expression.go:835-870]()

### Binary Expressions

Binary expressions involve two operands with an operator between them. The parser implements JavaScript's operator precedence by structuring the parsing functions hierarchically.

```
a + b * c    // Parsed as a + (b * c) due to precedence
```

The parser handles all standard JavaScript binary operators:
- Arithmetic operators (`+`, `-`, `*`, `/`, `%`, `**`)
- Bitwise operators (`|`, `&`, `^`, `<<`, `>>`, `>>>`)
- Logical operators (`&&`, `||`, `??`)
- Comparison operators (`<`, `>`, `<=`, `>=`, `==`, `!=`, `===`, `!==`)
- Special operators (`in`, `instanceof`)

Sources: [parser/expression.go:871-1137]()

### Conditional (Ternary) Expressions

The conditional operator (`?:`) creates expressions that evaluate one of two expressions based on a condition.

```
condition ? trueExpression : falseExpression
```

Sources: [parser/expression.go:1139-1157]()

### Assignment Expressions

Assignment expressions assign a value to a variable or property. The parser supports all JavaScript assignment operators:
- Simple assignment (`=`)
- Compound assignment (`+=`, `-=`, `*=`, etc.)

It also handles destructuring assignment patterns for both objects and arrays.

Sources: [parser/expression.go:1200-1328]()

## Special Expression Types

### Arrow Functions

Arrow functions are parsed differently from regular functions, with special handling for:
- Single parameter forms without parentheses
- Parameter lists with destructuring patterns
- Concise body (expression) vs. block body
- Special lexical binding for `this`

```javascript
// Various forms of arrow functions
x => x * 2
(x, y) => x + y
async () => await fetch()
({a, b}) => a + b
```

Sources: [parser/expression.go:1158-1198](), [parser/expression.go:1200-1328]()

### Destructuring Patterns

Destructuring patterns allow extracting values from objects and arrays into individual variables. The parser handles:
- Object destructuring
- Array destructuring
- Default values
- Rest elements
- Nested destructuring

The parser must distinguish between:
- Destructuring in assignment contexts (`{a, b} = obj`)
- Destructuring in declaration contexts (`const {a, b} = obj`)
- Destructuring in function parameters (`function f({a, b}) {}`)

This is implemented through a set of reinterpretation functions that convert regular object and array literals into their destructuring pattern equivalents when appropriate.

```mermaid
flowchart TD
    Expr["Expression"] --> DetectContext["Detect Context"]
    DetectContext --> Assignment["Assignment Context"]
    DetectContext --> Declaration["Declaration Context"]
    DetectContext --> Parameter["Parameter Context"]
    
    Assignment --> ReinterpretAssign["Reinterpret as Assignment Pattern"]
    Declaration --> ReinterpretBinding["Reinterpret as Binding Pattern"]
    Parameter --> ReinterpretBinding
    
    ReinterpretAssign --> ArrayAssign["Array Assignment Pattern"]
    ReinterpretAssign --> ObjectAssign["Object Assignment Pattern"]
    
    ReinterpretBinding --> ArrayBinding["Array Binding Pattern"]
    ReinterpretBinding --> ObjectBinding["Object Binding Pattern"]
```

Sources: [parser/expression.go:1383-1629]()

### Template Literals

Template literals are string literals that allow embedded expressions. The parser handles:
- Basic template literals (with backticks)
- Tagged template literals (with a tag function)
- Template expressions (inside `${}`)

The parser creates a series of template elements and expressions that represent the template literal's structure.

Sources: [parser/expression.go:553-591]()

## Expression Parsing Process

The overall expression parsing process involves:
1. Starting with `parseExpression()` for the top-level expression
2. Following the precedence hierarchy down to primary expressions
3. Building expression AST nodes bottom-up as parsing completes at each level
4. Handling special cases for different expression types

```mermaid
sequenceDiagram
    participant Code as "Source Code"
    participant Parser as "Parser"
    participant Expr as "Expression Functions"
    participant AST as "AST Nodes"
    
    Code->>Parser: JavaScript expression source
    Parser->>Expr: Parse expression
    Expr->>Expr: Follow precedence hierarchy
    Expr->>AST: Create expression nodes
    AST->>Parser: Return completed AST
    Parser->>Code: Continue parsing
```

Sources: [parser/expression.go:1359-1378]()

## Integration with the Parser System

The expression parser integrates with the broader parser system through:
- Access to the token stream from the lexer
- Scope management for contextual parsing
- Error handling and reporting
- AST node creation and annotation

Expression parsing is invoked in various contexts:
- Standalone expressions
- Expression statements
- Expressions within control structures
- Expressions within declarations

Sources: [parser/expression.go:3-8]()

---

This document has provided a detailed overview of the expression parsing subsystem in go-fast. The recursive descent approach with precedence-based function hierarchy allows for correct parsing of complex JavaScript expressions while maintaining code clarity and structure.

---

# Page: Statement Parsing

# Statement Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/statement.go](parser/statement.go)

</details>



This document details the statement parsing subsystem within the go-fAST parser, which is responsible for transforming JavaScript/ECMAScript statement tokens into Abstract Syntax Tree (AST) statement nodes. Statement parsing is a critical component of the parser pipeline, handling control flow constructs, declarations, blocks, and other structural elements.

For information about parsing expressions, see [Expression Parsing](#3.2).

## Overview

The statement parser processes the control flow constructs, declarations, and structural elements in JavaScript code. It follows a recursive descent approach, where statements may contain other statements (e.g., the body of an if statement) or expressions (e.g., the test condition in a loop).

```mermaid
flowchart TD
    source["JavaScript Source"] --> lexer["Lexer"]
    lexer -->|"Token Stream"| parser["Parser"]
    
    subgraph "Statement Parser System"
        parseProgram["parseProgram()"] --> parseSourceElements["parseSourceElements()"]
        parseSourceElements --> parseStatementList["parseStatementList()"]
        parseStatementList --> parseStatement["parseStatement()"]
        
        parseStatement --> statementHandlers["Specialized Statement Handlers"]
        statementHandlers --> astNodes["Statement AST Nodes"]
    end
    
    parser -->|"Contains"| parseProgram
    parser --> finalAST["Complete AST"]
```

Sources: [parser/statement.go:30-120](), [parser/statement.go:820-834]()

## Statement Types

The `parseStatement()` function serves as the main dispatcher, examining the current token and routing to specialized parsing functions for different statement types.

```mermaid
classDiagram
    class Stmt {
        <<interface>>
    }
    
    Stmt <|-- EmptyStatement
    Stmt <|-- BlockStatement
    Stmt <|-- ExpressionStatement
    Stmt <|-- IfStatement
    Stmt <|-- LoopStatements
    Stmt <|-- BreakStatement
    Stmt <|-- ContinueStatement
    Stmt <|-- ReturnStatement
    Stmt <|-- WithStatement
    Stmt <|-- SwitchStatement
    Stmt <|-- ThrowStatement
    Stmt <|-- TryStatement
    Stmt <|-- DebuggerStatement
    Stmt <|-- Declarations
    Stmt <|-- LabelledStatement
    
    class LoopStatements {
        <<group>>
    }
    
    LoopStatements <|-- WhileStatement
    LoopStatements <|-- DoWhileStatement
    LoopStatements <|-- ForStatement
    LoopStatements <|-- ForInStatement
    LoopStatements <|-- ForOfStatement
    
    class Declarations {
        <<group>>
    }
    
    Declarations <|-- VariableDeclaration
    Declarations <|-- FunctionDeclaration
    Declarations <|-- ClassDeclaration
```

Sources: [parser/statement.go:31-120]()

### Main Statement Parsing Flow

The `parseStatement()` function identifies the statement type based on the current token and invokes specialized parsers:

```mermaid
flowchart TD
    parseStatement["parseStatement()"] --> checkEOF{"Is token EOF?"}
    checkEOF -->|"Yes"| errorEOF["Error: Unexpected EOF"]
    checkEOF -->|"No"| tokenSwitch{"Switch on token type"}
    
    tokenSwitch -->|"Semicolon"| parseEmptyStatement["parseEmptyStatement()"]
    tokenSwitch -->|"LeftBrace"| parseBlockStatement["parseBlockStatement()"]
    tokenSwitch -->|"If"| parseIfStatement["parseIfStatement()"]
    tokenSwitch -->|"Do"| parseDoWhileStatement["parseDoWhileStatement()"]
    tokenSwitch -->|"While"| parseWhileStatement["parseWhileStatement()"]
    tokenSwitch -->|"For"| parseForOrForInStatement["parseForOrForInStatement()"]
    tokenSwitch -->|"Break"| parseBreakStatement["parseBreakStatement()"]
    tokenSwitch -->|"Continue"| parseContinueStatement["parseContinueStatement()"]
    tokenSwitch -->|"Return"| parseReturnStatement["parseReturnStatement()"]
    tokenSwitch -->|"With"| parseWithStatement["parseWithStatement()"]
    tokenSwitch -->|"Switch"| parseSwitchStatement["parseSwitchStatement()"]
    tokenSwitch -->|"Throw"| parseThrowStatement["parseThrowStatement()"]
    tokenSwitch -->|"Try"| parseTryStatement["parseTryStatement()"]
    tokenSwitch -->|"Var/Let/Const"| parseLexicalDeclaration["parseLexicalDeclaration()"]
    tokenSwitch -->|"Function"| createFunctionDeclaration["Create FunctionDeclaration"]
    tokenSwitch -->|"Class"| createClassDeclaration["Create ClassDeclaration"]
    tokenSwitch -->|"Debugger"| parseDebuggerStatement["parseDebuggerStatement()"]
    tokenSwitch -->|"Other"| parseExpression["Parse Expression"]
    
    parseExpression --> isLabelled{"Identifier + Colon?"}
    isLabelled -->|"Yes"| createLabelledStatement["Create LabelledStatement"]
    isLabelled -->|"No"| createExpressionStatement["Create ExpressionStatement"]
```

Sources: [parser/statement.go:31-120]()

## Block Statements and Statement Lists

Block statements are fundamental to JavaScript, encapsulating groups of statements within curly braces. They're parsed through two key functions:

1. `parseBlockStatement()`: Processes the starting brace, statement list, and closing brace
2. `parseStatementList()`: Iteratively parses statements until reaching a closing brace or EOF

```
func (p *parser) parseBlockStatement() *ast.BlockStatement {
    node := &ast.BlockStatement{}
    node.LeftBrace = p.expect(token.LeftBrace)
    node.List = p.parseStatementList()
    node.RightBrace = p.expect(token.RightBrace)
    return node
}
```

Sources: [parser/statement.go:8-15](), [parser/statement.go:22-29]()

## Control Flow Statements

### If Statements

If statements are parsed by `parseIfStatement()`, handling the test expression, consequent block, and optional alternate branch.

```
func (p *parser) parseIfStatement() ast.Stmt {
    p.expect(token.If)
    p.expect(token.LeftParenthesis)
    node := &ast.IfStatement{
        Test: p.makeExpr(p.parseExpression()),
    }
    p.expect(token.RightParenthesis)

    // Parse consequent and optional alternate
    ...
    return node
}
```

Sources: [parser/statement.go:797-819]()

### Loop Statements

The parser supports multiple loop constructs:

| Loop Type | Parser Function | Structure |
|-----------|-----------------|-----------|
| While | `parseWhileStatement()` | `while (test) statement` |
| Do-While | `parseDoWhileStatement()` | `do statement while (test)` |
| For | `parseForOrForInStatement()` | `for (init; test; update) statement` |
| For-In | `parseForIn()` | `for (variable in object) statement` |
| For-Of | `parseForOf()` | `for (variable of iterable) statement` |

When parsing loops, the parser sets the `inIteration` flag to validate break and continue statements:

```
func (p *parser) parseIterationStatement() ast.Stmt {
    inIteration := p.scope.inIteration
    p.scope.inIteration = true
    defer func() {
        p.scope.inIteration = inIteration
    }()
    // ...
}
```

Sources: [parser/statement.go:575-584](), [parser/statement.go:637-728](), [parser/statement.go:585-635](), [parser/statement.go:758-795]()

### Switch Statements

Switch statements are parsed by `parseSwitchStatement()`, which processes the discriminant expression and case clauses. The parser tracks the default clause position and validates that there's at most one default case:

```
func (p *parser) parseSwitchStatement() ast.Stmt {
    // Parse discriminant
    node := &ast.SwitchStatement{
        Discriminant: p.makeExpr(p.parseExpression()),
        Default:      -1,
    }
    
    // Parse case clauses
    for index := 0; p.token != token.Eof; index++ {
        clause := p.parseCaseStatement()
        if clause.Test == nil {
            if node.Default != -1 {
                p.error("Already saw a default in switch")
            }
            node.Default = index
        }
        node.Body = append(node.Body, clause)
    }
    // ...
}
```

Sources: [parser/statement.go:500-534](), [parser/statement.go:549-573]()

### Break and Continue Statements

Break and continue statements are parsed by `parseBreakStatement()` and `parseContinueStatement()`, which validate:

1. Break appears only within loops or switch statements
2. Continue appears only within loops
3. Labeled statements reference valid labels

Sources: [parser/statement.go:836-917]()

## Declaration Statements

### Variable Declarations

Variable declarations using `var`, `let`, or `const` are parsed by `parseLexicalDeclaration()`:

```
func (p *parser) parseLexicalDeclaration(tok token.Token) *ast.VariableDeclaration {
    idx := p.expect(tok)
    if !p.scope.allowLet && tok != token.Var {
        p.error("Lexical declaration cannot appear in a single-statement context")
    }
    
    list := p.parseVariableDeclarationList()
    p.ensurePatternInit(list)
    p.semicolon()
    
    return &ast.VariableDeclaration{
        Idx:   idx,
        Token: tok,
        List:  list,
    }
}
```

The parser ensures that destructuring patterns in declarations have initializers through the `ensurePatternInit()` function.

Sources: [parser/statement.go:741-756](), [parser/statement.go:730-739]()

### Function and Class Declarations

Function declarations are parsed using `parseFunction()`, which handles regular functions, async functions, and generators. Class declarations use `parseClass()` to process class names, inheritance, methods, and fields.

```mermaid
flowchart TD
    parseFunction["parseFunction()"] --> createFunctionLiteral["Create FunctionLiteral"]
    createFunctionLiteral --> parseIdentifier["Parse Name (if present)"]
    parseIdentifier --> parseParams["parseFunctionParameterList()"]
    parseParams --> parseFunctionBlock["parseFunctionBlock()"]
    
    parseClass["parseClass()"] --> createClassLiteral["Create ClassLiteral"]
    createClassLiteral --> parseClassName["Parse Class Name (if present)"]
    parseClassName --> checkExtends{"extends?"}
    checkExtends -->|"Yes"| parseSuperClass["Parse SuperClass"]
    checkExtends -->|"No"| parseClassBody["Parse Class Body"]
    parseSuperClass --> parseClassBody
    parseClassBody --> parseClassElements["Parse Methods/Fields"]
```

Sources: [parser/statement.go:198-254](), [parser/statement.go:290-441]()

## Exception Handling

### Try-Catch-Finally Statements

The `parseTryStatement()` function handles try-catch-finally blocks:

```
func (p *parser) parseTryStatement() ast.Stmt {
    node := &ast.TryStatement{
        Try:  p.expect(token.Try),
        Body: p.parseBlockStatement(),
    }
    
    // Parse optional catch and finally blocks
    
    if node.Catch == nil && node.Finally == nil {
        p.error("Missing catch or finally after try")
    }
    
    return node
}
```

Sources: [parser/statement.go:122-155]()

### Throw Statements

The `parseThrowStatement()` function validates that there's no newline between 'throw' and its argument:

```
func (p *parser) parseThrowStatement() ast.Stmt {
    idx := p.expect(token.Throw)
    
    if p.implicitSemicolon {
        p.error("Illegal newline after throw")
        // Error recovery
    }
    
    node := &ast.ThrowStatement{
        Throw:    idx,
        Argument: p.makeExpr(p.parseExpression()),
    }
    
    p.semicolon()
    return node
}
```

Sources: [parser/statement.go:477-498]()

## Other Statement Types

### Labeled Statements

Labeled statements are handled in the expression statement branch of `parseStatement()`. When an identifier is followed by a colon, it's treated as a label:

```
if identifier, isIdentifier := expression.(*ast.Identifier); isIdentifier && p.token == token.Colon {
    // Push label to scope, parse the labeled statement, then pop the label
    p.scope.labels = append(p.scope.labels, label)
    statement := p.parseStatement()
    p.scope.labels = p.scope.labels[:len(p.scope.labels)-1]
    
    return &ast.LabelledStatement{
        Label:     identifier,
        Colon:     colon,
        Statement: p.makeStmt(statement),
    }
}
```

Sources: [parser/statement.go:94-113]()

### Expression Statements

When no other statement type matches, the parser treats the code as an expression statement:

```
expression := p.parseExpression()
// Handle labeled statement case
// ...
return &ast.ExpressionStatement{
    Expression: p.makeExpr(expression),
}
```

Sources: [parser/statement.go:92-119]()

## Scope Management and Context Tracking

The statement parser interacts extensively with scope management:

```mermaid
graph TD
    subgraph "Scope Management"
        allowLet["allowLet flag"]
        labels["Label stack"]
        contextFlags["Context flags:<br>inFunction<br>inIteration<br>inSwitch<br>inAsync<br>etc."]
    end
    
    parseStatement["parseStatement()"] -->|"Sets/checks"| allowLet
    parseIfStatement["parseIfStatement()"] -->|"Clears"| allowLet
    parseBlockStatement["parseBlockStatement()"] -->|"Sets"| allowLet
    
    parseLabelledStatement["parseLabelled logic"] -->|"Manages"| labels
    parseBreakStatement["parseBreakStatement()"] -->|"Checks"| labels
    parseContinueStatement["parseContinueStatement()"] -->|"Checks"| labels
    
    parseIterationStatement["parseIterationStatement()"] -->|"Sets"| contextFlags
    parseSwitchStatement["parseSwitchStatement()"] -->|"Sets"| contextFlags
    parseReturnStatement["parseReturnStatement()"] -->|"Checks"| contextFlags
    parseFunctionBlock["parseFunctionBlock()"] -->|"Sets"| contextFlags
```

The scope tracker maintains:

1. `allowLet`: Controls whether `let` is treated as a keyword or identifier
2. `labels`: Tracks active labels for validating break/continue statements
3. Context flags: Track parsing context (loops, functions, etc.)

Sources: [parser/statement.go:24-26](), [parser/statement.go:575-584](), [parser/statement.go:256-265]()

## Error Recovery

The parser includes error recovery mechanisms through the `nextStatement()` function, which skips tokens until it finds a valid statement starting point:

```
func (p *parser) nextStatement() {
    for {
        switch p.token {
        case token.Break, token.Continue, token.For, /* etc. */:
            // Logic to determine if we've made progress
            return
        case token.Eof:
            return
        }
        p.next()
    }
}
```

This approach ensures that a single syntax error doesn't prevent parsing the rest of the file.

Sources: [parser/statement.go:919-950]()

## Top-Level Program Parsing

At the top level, the program is parsed by `parseProgram()` and `parseSourceElements()`:

```
func (p *parser) parseProgram() *ast.Program {
    return &ast.Program{
        Body: p.parseSourceElements(),
    }
}

func (p *parser) parseSourceElements() (body ast.Statements) {
    for p.token != token.Eof {
        p.scope.allowLet = true
        body = append(body, ast.Statement{Stmt: p.parseStatement()})
    }
    return body
}
```

These functions create the overall structure of the AST, with the program containing a list of statements.

Sources: [parser/statement.go:820-834]()

## Integration with Expression Parsing

Statement parsing frequently interacts with expression parsing. For example, in the if statement:

```
node := &ast.IfStatement{
    Test: p.makeExpr(p.parseExpression()),
}
```

The statement parser calls the expression parser to parse sub-expressions, then incorporates them into statement AST nodes.

Sources: [parser/statement.go:92-93](), [parser/statement.go:469-470](), [parser/statement.go:797-803]()

## Summary

The statement parsing subsystem in go-fAST is a comprehensive implementation that handles the complete spectrum of JavaScript statement types. It demonstrates the recursive descent parsing approach using specialized functions for each statement type, careful scope management, and integration with the expression parser. The system balances correctness with error recovery to ensure robust parsing of JavaScript code.

---

# Page: Scope and Error Management

# Scope and Error Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/arena.go](parser/arena.go)
- [parser/error.go](parser/error.go)
- [parser/scope.go](parser/scope.go)

</details>



This page documents the scope management and error handling mechanisms within the parser system of the go-fAST library. These components work together to ensure proper variable scoping and robust error reporting during JavaScript/ECMAScript parsing.

For information about the parser's overall structure and statement parsing, see [Parser System](#3) and [Statement Parsing](#3.3).

## Overview

The go-fAST parser implements scope tracking and error handling to maintain the correct context during parsing and to provide meaningful error messages. These systems enable the parser to:

1. Track lexical scope boundaries and context flags
2. Validate the use of language constructs in their correct context
3. Generate and collect parsing errors with appropriate messages
4. Manage memory allocation during parsing

```mermaid
flowchart TD
    subgraph "Parser System"
        Parser["Parser"]
        subgraph "Scope Management"
            ScopeStack["Scope Stack"]
            ScopeFlags["Context Flags"]
            LabelTracking["Label Tracking"]
        end
        subgraph "Error Management"
            ErrorList["Error Collection"]
            ErrorFormatting["Error Formatting"]
        end
        subgraph "Memory Management"
            MiniArena["Memory Arena"]
        end
        Parser --> ScopeStack
        Parser --> ErrorList
        Parser --> MiniArena
    end
```

Sources: [parser/scope.go:1-40](), [parser/error.go:1-79](), [parser/arena.go:1-39]()

## Scope Management

The parser maintains a chain of scope objects that track various parsing contexts and validate language construct usage.

### Scope Structure

Each scope object encapsulates the contextual information needed during parsing:

```mermaid
classDiagram
    class scope {
        +outer *scope
        +allowIn bool
        +allowLet bool
        +inIteration bool
        +inSwitch bool
        +inFuncParams bool
        +inFunction bool
        +inAsync bool
        +allowAwait bool
        +allowYield bool
        +labels []string
        +hasLabel(name string) bool
    }
    scope --> scope : outer reference
```

Sources: [parser/scope.go:3-16]()

### Scope Context Flags

The scope context flags track the current parsing environment and enforce language constraints:

| Flag | Purpose |
|------|---------|
| `allowIn` | Controls whether `in` expressions are allowed (disabled in certain contexts like `for` loop initializers) |
| `allowLet` | Controls whether `let` is allowed as an identifier |
| `inIteration` | Indicates the parser is within a loop (affects `break`/`continue` validation) |
| `inSwitch` | Indicates the parser is within a switch statement (affects `break` validation) |
| `inFuncParams` | Indicates the parser is within function parameters |
| `inFunction` | Indicates the parser is within a function body |
| `inAsync` | Indicates the parser is within an async function or expression |
| `allowAwait` | Controls whether `await` expressions are allowed |
| `allowYield` | Controls whether `yield` expressions are allowed |

Sources: [parser/scope.go:3-16]()

### Scope Operations

The parser manages scopes through a simple stack-like interface:

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant CurrentScope as "Current Scope"
    participant NewScope as "New Scope"
    participant OuterScope as "Outer Scope"
    
    Parser->>+CurrentScope: Check context flags
    CurrentScope-->>-Parser: Context information
    
    Note over Parser,NewScope: When entering a new block, function, etc.
    Parser->>+NewScope: openScope()
    NewScope->>NewScope: Create new scope
    NewScope->>NewScope: Set outer=CurrentScope
    NewScope->>NewScope: Initialize flags
    NewScope-->>-Parser: Set as current scope
    
    Note over Parser,OuterScope: When exiting a block, function, etc.
    Parser->>+CurrentScope: closeScope()
    CurrentScope->>OuterScope: Get outer scope reference
    OuterScope-->>-Parser: Set as current scope
```

Sources: [parser/scope.go:18-27]()

### Label Tracking

Scope objects also track labeled statements to validate references to labels in `break` and `continue` statements:

```javascript
outerLoop: for (let i = 0; i < 10; i++) {
  innerLoop: for (let j = 0; j < 10; j++) {
    if (condition) break outerLoop; // Requires label tracking across scopes
  }
}
```

The `hasLabel` method searches for labels in the current scope and parent scopes, respecting function boundaries:

```mermaid
flowchart TD
    Start["hasLabel(name)"] --> CheckCurrent["Check labels in current scope"]
    CheckCurrent --> Found{"Label found?"}
    Found -->|Yes| ReturnTrue["Return true"]
    Found -->|No| OuterExists{"Outer scope exists?"}
    OuterExists -->|No| ReturnFalse["Return false"]
    OuterExists -->|Yes| InFunction{"In function scope?"}
    InFunction -->|Yes| ReturnFalse
    InFunction -->|No| CheckOuter["Check outer.hasLabel(name)"]
    CheckOuter --> Return["Return result"]
```

Sources: [parser/scope.go:29-39]()

## Error Management

The parser implements a comprehensive error handling system to collect and report parsing errors.

### Error Collection

Errors are collected in an `ErrorList` type, which is a slice of errors with additional methods:

```mermaid
classDiagram
    class ErrorList {
        []error
        +Add(msg string)
        +Error() string
        +Err() error
    }
```

Sources: [parser/error.go:53-78]()

### Error Generation

The parser has several methods for generating appropriate error messages:

```mermaid
flowchart TD
    subgraph "Error Generation Methods"
        ErrorMethod["error(msg, msgValues...)"]
        UnexpectedChar["errorUnexpected(chr)"]
        UnexpectedToken["errorUnexpectedToken(tkn)"]
    end
    
    ErrorMethod --> FormatMsg["Format message"]
    FormatMsg --> AddError["Add to ErrorList"]
    
    UnexpectedChar --> IsEOF{"Is EOF?"}
    IsEOF -->|Yes| EOFError["End of input error"]
    IsEOF -->|No| IllegalError["Illegal token error"]
    EOFError --> AddError
    IllegalError --> AddError
    
    UnexpectedToken --> TokenType{"Token type?"}
    TokenType -->|Eof| EOFError
    TokenType -->|Identifier| IdentError["Unexpected identifier"]
    TokenType -->|Keyword| KeywordError["Unexpected reserved word"]
    TokenType -->|Number| NumberError["Unexpected number"]
    TokenType -->|String| StringError["Unexpected string"]
    TokenType -->|Other| GenericError["Unexpected token"]
    IdentError --> AddError
    KeywordError --> AddError
    NumberError --> AddError
    StringError --> AddError
    GenericError --> AddError
```

Sources: [parser/error.go:9-51]()

### Common Error Types

The parser generates specific error messages for different types of parsing errors:

| Error Type | Message | Scenario |
|------------|---------|----------|
| Unexpected End of Input | "Unexpected end of input" | Source code ends prematurely |
| Unexpected Token | "Unexpected token %v" | A token appears where it's not allowed |
| Unexpected Identifier | "Unexpected identifier" | An identifier appears in an invalid position |
| Unexpected Reserved Word | "Unexpected reserved word" | A keyword appears in an invalid position |
| Escaped Reserved Word | "Keyword must not contain escaped characters" | Reserved word contains escape sequences |
| Unexpected Number | "Unexpected number" | A number appears in an invalid position |
| Unexpected String | "Unexpected string" | A string appears in an invalid position |

Sources: [parser/error.go:9-51]()

## Memory Management with Mini Arena

The parser uses a generic memory arena system to efficiently allocate parser objects, reducing memory allocation overhead.

```mermaid
classDiagram
    class miniArena~T~ {
        -elementSize uintptr
        -a unsafe.Pointer
        -len uintptr
        -index uintptr
        +make() *T
        -resize()
    }
    
    class newArena~T~ {
        <<function>>
        +returns *miniArena~T~
    }
    
    newArena --> miniArena : creates
```

### Arena Operations

The mini arena works by pre-allocating memory and providing fast allocation of objects:

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant Arena as "miniArena"
    
    Note over Parser,Arena: Initialization
    Parser->>+Arena: newArena[T](startLen)
    Arena->>Arena: Calculate element size
    Arena->>Arena: Allocate initial memory block
    Arena-->>-Parser: Return arena instance
    
    Note over Parser,Arena: Object allocation
    Parser->>+Arena: make()
    Arena->>Arena: Get pointer at current index
    Arena->>Arena: Increment index
    
    alt Index reached length
        Arena->>Arena: resize()
        Arena->>Arena: Increase capacity by 50%
        Arena->>Arena: Allocate new memory block
        Arena->>Arena: Reset index
    end
    
    Arena-->>-Parser: Return object pointer
```

Sources: [parser/arena.go:7-38]()

## Integration with the Parser

The scope and error management systems are tightly integrated with the parser to provide context-aware parsing and error reporting.

```mermaid
flowchart TD
    subgraph "Parser Integration"
        ParseFunc["Parse Function"]
        ParseStmt["Parse Statement"]
        ParseExpr["Parse Expression"]
        
        ScopeSystem["Scope Management"]
        ErrorSystem["Error Management"]
        ArenaSystem["Memory Arena"]
        
        ParseFunc -->|"openScope()"| ScopeSystem
        ParseFunc -->|"Use context flags"| ScopeSystem
        ParseFunc -->|"closeScope()"| ScopeSystem
        
        ParseStmt -->|"Check if in loop/switch"| ScopeSystem
        ParseStmt -->|"Track labels"| ScopeSystem
        
        ParseExpr -->|"Check allow flags"| ScopeSystem
        
        ParseFunc -->|"Report errors"| ErrorSystem
        ParseStmt -->|"Report errors"| ErrorSystem
        ParseExpr -->|"Report errors"| ErrorSystem
        
        ParseFunc -->|"Allocate nodes"| ArenaSystem
        ParseStmt -->|"Allocate nodes"| ArenaSystem
        ParseExpr -->|"Allocate nodes"| ArenaSystem
    end
```

Sources: [parser/scope.go:18-39](), [parser/error.go:14-51](), [parser/arena.go:24-31]()

## Summary

The scope and error management systems in the go-fAST parser work together to provide:

1. **Contextual Parsing**: Maintaining scope information enables the parser to enforce language rules based on the current context (functions, loops, blocks, etc.).

2. **Comprehensive Error Reporting**: The error system generates specific, useful error messages and collects them for reporting.

3. **Efficient Memory Management**: The mini arena system reduces allocation overhead during parsing.

These components are critical for implementing a robust and efficient JavaScript/ECMAScript parser that can handle the complex scoping rules and provide helpful error messages during parsing.

---

# Page: Scope Resolution

# Scope Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resolver/hoister.go](resolver/hoister.go)
- [resolver/resolver.go](resolver/resolver.go)

</details>



## Purpose and Overview

The Scope Resolution system in go-fAST is responsible for analyzing variable and function declarations within JavaScript/ECMAScript code, establishing lexical scoping rules, and resolving identifier references to their proper declarations. It performs semantic analysis on the Abstract Syntax Tree (AST) created by the Parser system, ensuring that variable references are correctly linked to their declarations according to JavaScript scoping rules.

This system handles crucial JavaScript behaviors like variable hoisting, scope chain traversal, and binding resolution, which bridge the gap between syntactic analysis (parsing) and code generation.

For information about the AST system that provides the input to scope resolution, see [Abstract Syntax Tree (AST)](#2).

Sources: [resolver/resolver.go:1-278]()

## Architecture Overview

The Scope Resolution system consists of two main components:

1. **Resolver**: Implements scope creation, traversal, and identifier resolution
2. **Hoister**: Handles JavaScript's hoisting behavior for function and variable declarations

```mermaid
graph TD
    subgraph "Input"
        AST["AST from Parser"]
    end

    subgraph "Scope Resolution System"
        Resolver["Resolver\nTraverse AST and assign scope contexts"]
        Hoister["Hoister\nImplement variable hoisting"]
        ScopeChain["Scope Chain\nHierarchical scope representation"]
        
        Resolver --> Hoister
        Resolver <--> ScopeChain
    end

    subgraph "Output"
        ResolvedAST["AST with Scope Information"]
    end
    
    AST --> Resolver
    Resolver --> ResolvedAST
```

**Key Components Diagram**

```mermaid
classDiagram
    class Resolver {
        +NoopVisitor
        -current *Scope
        -identType IdentType
        -declKind DeclKind
        -nextCtxt ScopeContext
        +Resolve(p *Program) *Resolver
        +pushScope(kind ScopeKind)
        +popScope()
        +modify(id *Identifier, kind DeclKind)
        +lookupContext(sym string) (ScopeContext, *Scope)
    }
    
    class Scope {
        -parent *Scope
        -kind ScopeKind
        -ctx ScopeContext
        -declaredSymbols map[string]DeclKind
        +isDeclared(id string) (DeclKind, bool)
    }
    
    class Hoister {
        +NoopVisitor
        -resolver *Resolver
        -kind DeclKind
        -inBlock bool
        -inCatchBody bool
        -excludedFromCatch map[string]struct{}
        -catchParamDecls map[string]struct{}
        +NewHoister(resolver *Resolver) *Hoister
        +addIdent(id *Identifier)
    }
    
    class "IdentType (enum)" {
        IdentTypeRef
        IdentTypeBinding
    }
    
    class "DeclKind (enum)" {
        DeclKindVar
        DeclKindFunction
    }
    
    class "ScopeKind (enum)" {
        ScopeKindBlock
        ScopeKindFunction
    }
    
    Resolver "1" --> "1" Scope : current
    Resolver "1" --> "1" "IdentType (enum)" : identType
    Resolver "1" --> "1" "DeclKind (enum)" : declKind
    Scope "1" --> "0..1" Scope : parent
    Scope "1" --> "1" "ScopeKind (enum)" : kind
    Hoister "1" --> "1" Resolver : resolver
    Hoister "1" --> "1" "DeclKind (enum)" : kind
```

Sources: [resolver/resolver.go:9-48](), [resolver/resolver.go:49-58](), [resolver/hoister.go:12-26]()

## Key Concepts

### Scope Context

The resolution system assigns a unique numeric "context" to each scope. AST nodes are then tagged with this context value to indicate which scope they belong to. The context values start from a `TopLevelMark` (1) and increment for each new scope.

### Identifier Types and Declaration Kinds

The system distinguishes between different ways identifiers are used in code:

| Type/Kind | Enum Value | Description |
|-----------|------------|-------------|
| **IdentType** | | How an identifier is used |
| `IdentTypeRef` | 0 | An identifier being referenced (read) |
| `IdentTypeBinding` | 1 | An identifier being declared or bound |
| **DeclKind** | | The kind of declaration |
| `DeclKindVar` | 0 | Variable declaration |
| `DeclKindFunction` | 1 | Function declaration |
| **ScopeKind** | | The type of scope |
| `ScopeKindBlock` | 0 | Block-level scope |
| `ScopeKindFunction` | 1 | Function-level scope |

Sources: [resolver/resolver.go:9-28]()

## Resolver Implementation

The `Resolver` is an AST visitor that traverses the AST and performs scope resolution. It maintains a stack of `Scope` objects representing the current scope chain.

### Initialization and Entry Point

The resolver is created and started via the `Resolve` function, which initializes the resolver and begins traversing the AST from the Program node:

```mermaid
sequenceDiagram
    participant Client
    participant ResolveFunc as "Resolve()"
    participant ResolverInst as "Resolver instance"
    participant Program as "AST Program"
    
    Client->>ResolveFunc: Resolve(program)
    ResolveFunc->>ResolverInst: Create with TopLevelMark
    ResolveFunc->>Program: VisitWith(resolver)
    Program->>ResolverInst: VisitProgram(program)
    ResolverInst->>ResolverInst: pushScope(ScopeKindBlock)
    ResolverInst->>Program: VisitChildrenWith(resolver)
    Note over ResolverInst,Program: Process all program statements
    ResolverInst->>ResolverInst: popScope()
    ResolveFunc->>Client: Return resolver
```

Sources: [resolver/resolver.go:65-74](), [resolver/resolver.go:217-221]()

### Scope Management

The resolver maintains a stack of scopes as it traverses the AST. It pushes a new scope when entering blocks and functions, and pops the scope when exiting them.

Key methods:
- `pushScope(kind ScopeKind)`: Creates a new scope and makes it the current scope
- `popScope()`: Restores the parent scope as the current scope
- `modify(id *Identifier, kind DeclKind)`: Records a declaration in the current scope
- `lookupContext(sym string)`: Searches the scope chain for a declaration

Sources: [resolver/resolver.go:76-111]()

### Node Visitors

The resolver implements visitor methods for various AST nodes, including:

1. **Program**: Creates the top-level scope
2. **Block Statement**: Creates a new block scope
3. **Function Declaration/Literal**: Creates a function scope and processes parameters as bindings
4. **Variable Declaration**: Processes variable declarations as bindings
5. **Identifier**: Resolves references or records declarations

Each visitor method handles the specific scoping requirements of its node type:

```mermaid
flowchart TD
    subgraph "AST Traversal"
        Program["VisitProgram()\nCreate top-level scope"]
        Block["VisitBlockStatement()\nCreate block scope"]
        Function["VisitFunctionLiteral()\nCreate function scope\nProcess parameters"]
        Arrow["VisitArrowFunctionLiteral()\nCreate function scope\nProcess parameters"]
        VarDecl["VisitVariableDeclaration()\nProcess declarations as bindings"]
        Ident["VisitIdentifier()\nResolve references or record declarations"]
        
        Program --> Statements
        Statements["VisitStatements()\nApply hoisting first"]
        Statements --> Block
        Statements --> Function
        Statements --> Arrow
        Statements --> VarDecl
        Block --> Statements
        Function --> Statements
        Arrow --> Statements
        VarDecl --> Ident
    end
```

Sources: [resolver/resolver.go:113-277]()

## Variable Hoisting

JavaScript has a behavior called "hoisting" where variable and function declarations are conceptually moved to the top of their containing scope. The `Hoister` class implements this behavior by processing declarations before other statements.

### Hoisting Process

1. When visiting a block of statements, the hoister first processes all variable and function declarations
2. Function declarations are hoisted completely (both declaration and definition)
3. Variable declarations are hoisted, but initializations are left in place
4. Special rules apply for catch clauses and block-scoped declarations (`let`/`const`)

```mermaid
sequenceDiagram
    participant Resolver as "Resolver"
    participant Statements as "Statements"
    participant Hoister as "Hoister"
    participant Declarations as "Declarations"
    participant OtherNodes as "Other Nodes"
    
    Resolver->>Statements: VisitStatements()
    Statements->>Hoister: Create NewHoister(resolver)
    Statements->>Hoister: VisitWith(hoister)
    
    Hoister->>Declarations: Extract variable and function declarations
    Hoister->>Declarations: Process declarations first (hoisting)
    Note over Hoister,Declarations: Variable declarations become bindings
    
    Hoister->>OtherNodes: Process remaining nodes
    
    Statements->>Resolver: VisitChildrenWith(resolver)
    Note over Statements,Resolver: Normal traversal after hoisting
```

### Special Cases in Hoisting

The hoister handles special cases including:

1. **Catch Clause Parameters**: Parameters in catch clauses have special scoping rules
2. **Block-Scoped Declarations**: `let` and `const` declarations aren't hoisted like `var`
3. **Function Declarations in Blocks**: Different behavior based on strict mode

Sources: [resolver/hoister.go:1-168]()

## Resolution Process in Action

When resolving an identifier, the system follows these steps:

1. Determine if the identifier is a binding (declaration) or reference
2. For bindings, record the declaration in the current scope
3. For references, search the scope chain for a matching declaration
4. If a declaration is found, mark the identifier with the scope context of the declaration
5. If no declaration is found (in strict mode), this would be an error

```mermaid
flowchart TD
    Start["Encounter Identifier"]
    IsBinding{"Is binding?"}
    ModifyScope["modify(id, declKind)\nRecord in current scope"]
    LookupContext["lookupContext(name)\nSearch scope chain"]
    Found{"Declaration found?"}
    MarkContext["Mark identifier with\nfound scope context"]
    
    Start --> IsBinding
    IsBinding -->|"Yes"| ModifyScope
    IsBinding -->|"No"| LookupContext
    LookupContext --> Found
    Found -->|"Yes"| MarkContext
    Found -->|"No"| ModifyScope
```

Sources: [resolver/resolver.go:251-277]()

## Integration with Overall System

The Scope Resolution system sits between the Parser and Code Generator in the processing pipeline:

```mermaid
flowchart LR
    Source["Source Code"] --> Parser["Parser System"]
    Parser --> AST["Raw AST"]
    AST --> Resolver["Scope Resolver"]
    Resolver --> ResolvedAST["AST with Scope Information"]
    ResolvedAST --> Generator["Code Generator"]
    Generator --> Output["Generated Code"]
```

The Scope Resolution system takes the raw AST from the Parser and enhances it with scope information, which is then used by the Code Generator to ensure correct variable access and binding.

Sources: [resolver/resolver.go:65-74]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generator/generator.go](generator/generator.go)
- [parser/error.go](parser/error.go)

</details>



This document details the code generation system within go-fAST, which is responsible for converting an Abstract Syntax Tree (AST) back into JavaScript source code. The code generator takes a fully constructed AST (potentially after scope resolution has been performed) and produces readable JavaScript code that preserves the semantics of the original AST.

For information about constructing an AST from source code, see [Parser System](#3). For details on scope resolution, see [Scope Resolution](#4).

## System Overview

The code generation system is implemented using the visitor pattern, similar to the approach used in AST traversal. A dedicated visitor implementation visits each node in the AST and generates the corresponding JavaScript code.

```mermaid
flowchart TD
    subgraph "Input"
        ast["AST"]
    end

    subgraph "Code Generation"
        gen["Generate()"]
        visitor["GenVisitor"]
        gen -->|"creates"| visitor
        visitor -->|"visits"| ast
        visitor -->|"generates"| code
    end

    subgraph "Output"
        code["JavaScript Code"]
    end
```

Sources: [generator/generator.go:12-17]()

## Core Components

The code generation system consists of two primary components:

1. **Generate Function**: The entry point for code generation that initializes the visitor and starts the traversal.
2. **GenVisitor**: A visitor implementation that handles each AST node type and generates the appropriate JavaScript code.

```mermaid
classDiagram
    class Generate {
        <<function>>
        +Generate(node VisitableNode) string
    }

    class GenVisitor {
        -out strings.Builder
        -indent int
        -p VisitableNode
        -s VisitableNode
        +gen(node VisitableNode)
        +line()
        +lineAndPad()
        +VisitXXX(n *ast.XXX)
    }

    Generate --> GenVisitor: creates
```

Sources: [generator/generator.go:12-28]()

## Code Generation Process

### Initialization and Entry Point

The code generation process begins with a call to the `Generate` function, which:

1. Creates a new `GenVisitor` instance
2. Sets up the visitor for traversal
3. Starts traversing the AST from the provided node
4. Returns the generated code as a string

Sources: [generator/generator.go:12-17]()

### AST Traversal

The `GenVisitor` traverses the AST using the visitor pattern. For each node, it:

1. Keeps track of the parent node (for precedence handling)
2. Visits the node to generate its code
3. Processes child nodes recursively

The traversal mechanism maintains a reference to both the current node and its parent, which is crucial for determining when to add parentheses for correct operator precedence.

```mermaid
flowchart TD
    gen["gen()"] --> visit["node.VisitWith()"]
    visit --> methods["Node-specific VisitXXX methods"]
    methods --> handleNode["Handle current node"]
    methods --> recursive["Recursively call gen() for child nodes"]
    recursive --> gen
```

Sources: [generator/generator.go:30-36]()

### Node-Specific Code Generation

The `GenVisitor` implements a method for each AST node type to generate the appropriate JavaScript code. These methods follow a naming pattern of `VisitXXX` where `XXX` is the node type (e.g., `VisitBinaryExpression`, `VisitIfStatement`).

Each method knows how to generate code for its specific node type, including:
- Handling operator precedence
- Adding required punctuation and keywords
- Proper formatting with indentation
- Recursively generating code for child nodes

Sources: [generator/generator.go:49-739]()

## Code Formatting

The generator implements several formatting features to produce readable JavaScript code:

### Indentation

The code generator maintains an indentation level that increases for nested blocks (such as function bodies, if statements, and loops). The `lineAndPad` method adds a newline and the appropriate number of spaces based on the current indentation level.

Sources: [generator/generator.go:42-47](), [generator/generator.go:146-156]()

### Operator Precedence

The generator carefully handles operator precedence by adding parentheses when needed. For example, when a binary expression is nested inside another binary expression with higher precedence, the generator adds parentheses to ensure correct evaluation order.

```mermaid
flowchart TD
    binary["VisitBinaryExpression()"] --> checkParent["Check parent node precedence"]
    checkParent -->|"Lower precedence needed"| addParens["Add parentheses"]
    checkParent -->|"No conflict"| skipParens["Skip parentheses"]
    addParens --> genLeft["Generate left expression"]
    skipParens --> genLeft
    genLeft --> genOperator["Generate operator"]
    genOperator --> genRight["Generate right expression"]
```

Sources: [generator/generator.go:131-143]()

### Comments

The generator preserves comments from the original code, appending them to the appropriate statements.

Sources: [generator/generator.go:296-298](), [generator/generator.go:681-683]()

## Node Type Handling Examples

The following table shows examples of how different node types are handled during code generation:

| Node Type | Description | Generator Function |
|-----------|-------------|-------------------|
| Program | The root node representing a JavaScript program | VisitProgram |
| BinaryExpression | Expressions with binary operators (+, -, *, etc.) | VisitBinaryExpression |
| IfStatement | If-else conditional statements | VisitIfStatement |
| BlockStatement | Code blocks enclosed in { } | VisitBlockStatement |
| FunctionLiteral | Function declarations and expressions | VisitFunctionLiteral |
| VariableDeclaration | Variable declarations (var, let, const) | VisitVariableDeclaration |
| ForStatement | For loops | VisitForStatement |
| CallExpression | Function calls | VisitCallExpression |
| ObjectLiteral | Object literals | VisitObjectLiteral |
| ArrayLiteral | Array literals | VisitArrayLiteral |

Sources: [generator/generator.go:49-739]()

## Comprehensive Node Coverage

The generator includes support for all JavaScript language constructs, including modern features:

```mermaid
graph TD
    subgraph "Program Structure"
        program["Program"]
        block["BlockStatement"]
    end

    subgraph "Declarations"
        variable["VariableDeclaration"]
        function["FunctionDeclaration"]
        class["ClassLiteral"]
    end

    subgraph "Expressions"
        binary["BinaryExpression"]
        unary["UnaryExpression"]
        call["CallExpression"]
        object["ObjectLiteral"]
        array["ArrayLiteral"]
        arrow["ArrowFunctionLiteral"]
        template["TemplateLiteral"]
    end

    subgraph "Statements"
        if["IfStatement"]
        for["ForStatement"]
        while["WhileStatement"]
        switch["SwitchStatement"]
        try["TryStatement"]
        return["ReturnStatement"]
    end

    subgraph "Patterns"
        object_pat["ObjectPattern"]
        array_pat["ArrayPattern"]
        spread["SpreadElement"]
    end
```

Sources: [generator/generator.go:49-739]()

## Control Flow Generation Examples

Code generation for control flow statements requires special handling to maintain correct indentation and block structure:

### If Statement Generation

The `VisitIfStatement` method generates code for if statements, including handling of the else clause and proper indentation for nested statements.

Sources: [generator/generator.go:397-425]()

### Loop Statement Generation

Several methods handle different types of loops:
- `VisitForStatement`: Regular for loops
- `VisitForInStatement`: For-in loops
- `VisitForOfStatement`: For-of loops
- `VisitWhileStatement`: While loops
- `VisitDoWhileStatement`: Do-while loops

Sources: [generator/generator.go:300-350](), [generator/generator.go:637-642](), [generator/generator.go:262-262]()

## Integration with the Overall Pipeline

The code generation system is the final stage in the go-fAST processing pipeline:

```mermaid
flowchart LR
    source["JavaScript Source"] --> parser["Parser"]
    parser --> ast["AST"]
    ast --> resolver["Scope Resolver"]
    resolver --> resolved_ast["Resolved AST"]
    resolved_ast --> generator["Code Generator"]
    generator --> output["Generated JavaScript"]
```

Code generation can be used for various purposes:
1. **Source code transformation**: Modify the AST and then generate code to implement transformations
2. **Code formatting**: Generate formatted code from an unmodified AST
3. **Transpilation**: Generate equivalent code in a different dialect or with polyfills for newer features

Sources: [generator/generator.go:12-17]()

## Implementation Details

### String Building

The generator uses a `strings.Builder` to efficiently construct the output code.

Sources: [generator/generator.go:22]()

### Precedence Handling

The generator carefully tracks parent nodes and applies parentheses when needed to preserve operator precedence.

Sources: [generator/generator.go:131-143](), [generator/generator.go:595-607]()

### Node Context Awareness

Many generator methods check the parent node type to determine how to format the current node. This context awareness is crucial for generating syntactically correct JavaScript.

Sources: [generator/generator.go:72-84](), [generator/generator.go:185-193](), [generator/generator.go:233-237]()

## Conclusion

The code generation system in go-fAST provides a robust way to convert ASTs back into JavaScript code. By using the visitor pattern, it achieves a clean separation of concerns where each node type knows how to generate its own code. The system handles formatting, precedence, and modern JavaScript features, making it suitable for a wide range of applications from code transformation to formatting.