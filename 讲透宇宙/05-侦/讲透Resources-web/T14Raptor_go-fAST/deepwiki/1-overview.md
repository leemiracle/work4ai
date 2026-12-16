<!-- source: DeepWiki mcp.deepwiki.com · repo T14Raptor/go-fAST · page 1 Overview · fetched 2026-11-16 -->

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

