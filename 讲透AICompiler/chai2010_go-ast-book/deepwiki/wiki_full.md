# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.md](index.md)
- [preface.md](preface.md)
- [weixin-guanggu-coder.jpeg](weixin-guanggu-coder.jpeg)

</details>



The Go AST Book repository provides a comprehensive guide to understanding and working with Go's abstract syntax tree (AST) system. This repository contains educational material about Go's syntax tree, parsing, and code analysis capabilities, which form the foundation of many Go development tools like `go fmt` and `go doc`.

## Purpose and Scope

This book introduces readers to Go's syntax tree system and demonstrates how it can be used for code analysis, transformation, and generation. By understanding Go's syntax tree internals, developers can gain insights into how Go tools work and create their own code analysis and transformation tools or even custom programming languages.

For more detailed information about specific components of the Go Syntax Tree system, see [Go Syntax Tree System](#2) and its subpages.

Sources: [README.md:8-8]()

## Go AST System Components

The Go AST system consists of several standard library packages that work together to parse, analyze, and manipulate Go source code:

| Package | Purpose |
|---------|---------|
| `go/token` | Defines token types and source positions |
| `go/scanner` | Performs lexical scanning (tokenization) |
| `go/parser` | Parses Go code into an AST |
| `go/ast` | Defines AST data structures |
| `go/types` | Performs type checking and semantic analysis |

The following diagram illustrates the relationships between these packages:

```mermaid
graph TD
    token["go/token Package"] -->|"provides tokens for"| scanner["go/scanner Package"]
    scanner -->|"produces token stream for"| parser["go/parser Package"]
    parser -->|"builds"| ast["go/ast Package"]
    ast -->|"represents"| tree["Abstract Syntax Tree"]
    types["go/types Package"] -->|"analyzes"| tree
    
    tree --> declarations["Declarations"]
    tree --> statements["Statements"]
    tree --> expressions["Expressions"]
    tree --> typesNodes["Types"]
    
    declarations --> funcDecl["Function Declarations"]
    declarations --> genDecl["General Declarations"]
    genDecl --> importDecl["Import Declarations"]
    genDecl --> typeDecl["Type Declarations"]
    genDecl --> constDecl["Constant Declarations"]
    genDecl --> varDecl["Variable Declarations"]
```

Sources: [README.md:8-8]()

## Code Analysis Workflow

The typical workflow for analyzing Go code involves several stages:

```mermaid
flowchart LR
    sourceCode["Go Source Code"] -->|"1. Tokenization"| tokenStream["Token Stream"]
    tokenStream -->|"2. Parsing"| syntaxTree["Abstract Syntax Tree"]
    syntaxTree -->|"3a. Traversal"| visitors["Node Visitors"]
    syntaxTree -->|"3b. Type Checking"| semantic["Semantic Analysis"]
    
    visitors -->|"4a. Code Transformation"| modifiedAst["Modified AST"]
    semantic -->|"4b. Code Validation"| typeErrors["Type Errors"]
    
    modifiedAst -->|"5a. Code Generation"| generatedCode["Generated Code"]
    typeErrors -->|"5b. Error Reporting"| errorMessages["Error Messages"]
    
    subgraph "go/token & go/scanner"
        tokenStream
    end
    
    subgraph "go/parser & go/ast"
        syntaxTree
        visitors
        modifiedAst
    end
    
    subgraph "go/types"
        semantic
        typeErrors
    end
```

Sources: [README.md:8-8]()

This workflow forms the foundation for many Go development tools and can be customized for specific code analysis and transformation tasks.

## Custom Language Development

One of the unique aspects of this book is its introduction of the "Wa" language (凹语言), a custom language designed specifically for WebAssembly. This language serves as a practical example of how Go's syntax tree technology can be used to create new programming languages.

From the preface:
> 为了真正开启自制编程语言的历程，同时让Go语法树能够真正落地产生生产力，本书的最后一章引入了我们定制的凹语言（凹读音"Wa"）。凹语言的定制过程类似自己组装一台电脑，在语言能够独立工作前并不自己创造新的核心模块，而是基于已有的软件模块进行改造和拼装，但是最终得到的依然是自主可控的语言。

The Wa language demonstrates a modular approach to language development, leveraging existing components rather than building everything from scratch.

Sources: [preface.md:21-23](), [README.md:3-4]()

## Book Publishing System

The book is built and published using waBook, a Markdown-based electronic book construction tool implemented in Go:

```mermaid
graph TD
    markdown["Markdown Files"] --> wabook["waBook Tool"]
    config["book.ini Configuration"] -->|"configures"| wabook
    
    wabook -->|"serve command"| devServer["Development Server"]
    wabook -->|"build command"| html["Static HTML Files"]
    
    html -->|"deploy process"| githubPages["GitHub Pages"]
```

For more information about the waBook publishing system, see [waBook Publishing System](#3).

Sources: [README.md:29-36](), [README.md:3-4]()

## Repository Structure

The repository is organized to provide a systematic exploration of Go's syntax tree system:

| Section | Content |
|---------|---------|
| Lexical Analysis | Tokenization using `go/token` and `go/scanner` |
| Basic Literals and Identifiers | Representation in the AST |
| AST Structure | Overall structure and file representation |
| Declarations | Import, type, constant, and variable declarations |
| Expressions | Basic and composite expressions |
| Statements | Statement representation and control flow |
| Semantic Analysis | Type checking using `go/types` |
| waBook Publishing System | Tools for building and publishing the book |
| Examples and Applications | Practical uses of the Go AST system |
| Parser Generation | Tools for parser generation (goyacc and ANTLR4) |

Sources: [JSON Table of Contents in the system analysis]

## Authors and Contributors

The book is authored by:
- Chai Shushan (柴树杉) - GitHub: [@chai2010](https://github.com/chai2010)
- Shi Bin (史斌) - GitHub: [@benshi001](https://github.com/benshi001)
- Ding Ernan (丁尔男) - GitHub: [@3dgen](https://github.com/3dgen)

The book includes prefaces by Ian Lance Taylor (a key Go contributor) and Xu Shiwei (许式伟), founder and CEO of Qiniu.

Sources: [README.md:12-14](), [preface.md:1-33]()

This overview provides a technical introduction to the Go AST Book repository, focusing on its purpose, content structure, and the Go syntax tree system it covers. The subsequent pages explore each aspect in greater detail, providing practical guidance for working with Go's AST system and developing custom tools and languages.

---

# Page: Go Syntax Tree System

# Go Syntax Tree System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.md](index.md)
- [weixin-guanggu-coder.jpeg](weixin-guanggu-coder.jpeg)

</details>



## Purpose and Scope

This document provides a technical overview of Go's Syntax Tree system, which forms the foundation for code analysis and manipulation in Go. The Go Syntax Tree is a structured representation of Go source code that allows programmatic inspection and modification of Go programs. This system underlies many core Go tools such as `go fmt`, `go doc`, and `go vet`.

This page focuses on the high-level architecture of the Go Syntax Tree system, the relationships between its key components, and how source code flows through these components during analysis. For more detailed information about specific aspects of the system, see [Lexical Analysis](#2.1), [AST Structure](#2.3), or [Semantic Analysis](#2.7).

## Key Components Overview

The Go Syntax Tree system consists of several standard library packages that work together to parse, represent, and analyze Go source code:

| Package | Primary Purpose |
|---------|----------------|
| `go/token` | Defines token types and provides position tracking |
| `go/scanner` | Performs lexical scanning (tokenization) of source code |
| `go/parser` | Parses tokens into an abstract syntax tree |
| `go/ast` | Defines the structure of the abstract syntax tree |
| `go/types` | Provides type checking and semantic analysis |

These packages form a pipeline for processing Go source code, with each package building on the capabilities of the previous ones.

Sources: [README.md:8-8](), [index.md:3-3]()

## Go AST System Architecture

The architecture of the Go Syntax Tree system follows the classic compiler frontend design with distinct phases for tokenization, parsing, and semantic analysis.

```mermaid
flowchart TD
    subgraph "Go AST System"
        Source["Go Source Code"] --> Token["go/token Package"]
        Token --> Scanner["go/scanner Package"]
        Scanner --> Parser["go/parser Package"]
        Parser --> AST["go/ast Package"]
        AST --> TypeChecker["go/types Package"]
        
        Source -. "character stream" .-> Scanner
        Scanner -. "token stream" .-> Parser
        Parser -. "syntax tree" .-> AST
        AST -. "typed syntax tree" .-> TypeChecker
    end
    
    style Source fill:white,stroke:#333,stroke-width:2px
    style Token fill:white,stroke:#333,stroke-width:2px
    style Scanner fill:white,stroke:#333,stroke-width:2px
    style Parser fill:white,stroke:#333,stroke-width:2px
    style AST fill:white,stroke:#333,stroke-width:2px
    style TypeChecker fill:white,stroke:#333,stroke-width:2px
```

**Diagram: Go Syntax Tree System Architecture**

Sources: [README.md:8-8](), [index.md:3-3]()

## Package Relationships and Data Flow

The following diagram illustrates how data flows through the packages and the key types/functions within each package. This shows the connection between the conceptual architecture and the actual code entities.

```mermaid
flowchart LR
    subgraph "Input"
        SourceCode["Source Code String"]
    end

    subgraph "go/token"
        FileSet["token.FileSet"] 
        Position["token.Position"]
        TokenType["token.Token"]
    end

    subgraph "go/scanner"
        Scanner["scanner.Scanner"]
        ErrorHandler["scanner.ErrorHandler"]
        ScanMode["scanner.Mode"]
    end

    subgraph "go/parser"
        ParseFile["parser.ParseFile()"]
        ParseExpr["parser.ParseExpr()"]
        ParseMode["parser.Mode"]
    end

    subgraph "go/ast"
        Node["ast.Node interface"]
        File["ast.File"]
        Ident["ast.Ident"]
        Expr["ast.Expr interface"]
        Stmt["ast.Stmt interface"]
        Decl["ast.Decl interface"]
        Visitor["ast.Visitor interface"]
        Inspect["ast.Inspect()"]
    end

    subgraph "go/types"
        Config["types.Config"]
        Info["types.Info"]
        Package["types.Package"]
        CheckPackage["types.Check()"]
    end

    SourceCode --> FileSet
    FileSet --> Scanner
    Scanner --> TokenType
    Scanner --> Position
    Scanner --> ParseFile
    ParseFile --> File
    File --> Node
    File --> Inspect
    Inspect --> Visitor
    File --> CheckPackage
    ParseExpr --> Expr
    CheckPackage --> Package
    CheckPackage --> Info

    Node --> Ident
    Node --> Expr
    Node --> Stmt
    Node --> Decl
```

**Diagram: Go Syntax Tree Package Relationships and Data Flow**

Sources: [README.md:8-8](), [index.md:3-3]()

## Code Analysis Process

The process of analyzing Go code using the syntax tree system involves several distinct phases:

1. **Tokenization**: The source code is broken down into a sequence of tokens by the scanner.
2. **Parsing**: The token stream is parsed into an abstract syntax tree that represents the syntactic structure.
3. **Tree Traversal**: The AST can be traversed using visitors to inspect or modify the code.
4. **Type Checking**: Semantic analysis verifies type correctness and builds symbol tables.
5. **Code Generation or Transformation**: Tools can generate new code or transform existing code based on the AST.

```mermaid
sequenceDiagram
    participant SourceCode as "Go Source Code"
    participant Scanner as "scanner.Scanner"
    participant Parser as "parser.ParseFile()"
    participant AST as "ast.File"
    participant Visitor as "ast.Visitor"
    participant TypeChecker as "types.Check()"
    
    SourceCode->>Scanner: Character stream
    Scanner->>Parser: Token stream
    Parser->>AST: Creates syntax tree
    AST->>Visitor: Tree traversal
    AST->>TypeChecker: Semantic analysis
    Visitor-->>AST: Modifications (optional)
    TypeChecker-->>AST: Type information
```

**Diagram: Go Code Analysis Process Flow**

Sources: [README.md:8-8](), [index.md:3-3]()

## AST Node Types

The Go abstract syntax tree consists of various node types that represent different syntactic elements of Go code. All these node types implement the `ast.Node` interface.

| Category | Primary Types | Description |
|----------|--------------|-------------|
| **Expressions** | `ast.Ident`, `ast.BasicLit`, `ast.BinaryExpr`, `ast.CallExpr`, etc. | Represent values and operations that yield values |
| **Statements** | `ast.AssignStmt`, `ast.IfStmt`, `ast.ForStmt`, `ast.ReturnStmt`, etc. | Represent actions or control flow |
| **Declarations** | `ast.GenDecl`, `ast.FuncDecl` | Introduce names into the program |
| **Specification** | `ast.ImportSpec`, `ast.TypeSpec`, `ast.ValueSpec` | Provide details for declarations |
| **Top-level** | `ast.File`, `ast.Package` | Represent file and package structure |

These node types collectively form a hierarchical representation of Go source code.

```mermaid
classDiagram
    class Node {
        <<interface>>
        Pos() token.Pos
        End() token.Pos
    }
    
    class Expr {
        <<interface>>
    }
    
    class Stmt {
        <<interface>>
    }
    
    class Decl {
        <<interface>>
    }
    
    class Spec {
        <<interface>>
    }
    
    Node <|-- Expr
    Node <|-- Stmt
    Node <|-- Decl
    Node <|-- Spec
    
    class File {
        Doc *CommentGroup
        Package token.Pos
        Name *Ident
        Decls []Decl
        Scope *Scope
        Imports []*ImportSpec
        Comments []*CommentGroup
    }
    
    Node <|-- File
    
    class Ident {
        NamePos token.Pos
        Name string
        Obj *Object
    }
    
    Expr <|-- Ident
    
    class FuncDecl {
        Doc *CommentGroup
        Recv *FieldList
        Name *Ident
        Type *FuncType
        Body *BlockStmt
    }
    
    Decl <|-- FuncDecl
    
    class GenDecl {
        Doc *CommentGroup
        TokPos token.Pos
        Tok token.Token
        Lparen token.Pos
        Specs []Spec
        Rparen token.Pos
    }
    
    Decl <|-- GenDecl
```

**Diagram: AST Node Type Hierarchy**

Sources: [README.md:8-8](), [index.md:3-3]()

## Tools Built on the Go Syntax Tree

Many standard Go tools leverage the syntax tree system for code analysis and manipulation:

| Tool | Purpose | Primary Packages Used |
|------|---------|------------------------|
| `go fmt` | Code formatting | `go/parser`, `go/ast`, `go/printer` |
| `go doc` | Documentation generator | `go/parser`, `go/ast`, `go/doc` |
| `go vet` | Correctness checker | `go/parser`, `go/ast`, `go/types` |
| `go/types` | Type checker | `go/parser`, `go/ast` |
| `go fix` | Automated code migration | `go/parser`, `go/ast` |

These tools demonstrate the practical applications of the Go syntax tree system in real-world development scenarios.

Sources: [README.md:8-8](), [index.md:3-3]()

## Traversing the AST

The Go syntax tree can be traversed using either the `ast.Inspect` function for simple traversals or by implementing the `ast.Visitor` interface for more complex processing:

```mermaid
flowchart LR
    subgraph "AST Traversal Methods"
        direction TB
        ast.Inspect["ast.Inspect(node, func)"] --> SimpleTraversal["Simple Traversal"]
        ast.Walk["ast.Walk(visitor, node)"] --> VisitorTraversal["Complex Traversal"]
        
        subgraph "Visitor Pattern"
            direction TB
            VisitorInterface["ast.Visitor Interface"] --> Visit["Visit(node) ast.Visitor"]
            Visit --> ReturnSelf["Return self to continue"]
            Visit --> ReturnNil["Return nil to skip children"]
            Visit --> ReturnOther["Return another visitor"]
        end
    end
```

**Diagram: AST Traversal Methods**

Sources: [README.md:8-8](), [index.md:3-3]()

## Position Information

The Go syntax tree system includes position tracking for each node, which is crucial for error reporting and source code manipulation. The `token.FileSet` structure maintains a mapping between AST positions and actual source code locations:

```mermaid
flowchart LR
    subgraph "Position Tracking"
        TokenPos["token.Pos"] --> FileSet["token.FileSet"]
        FileSet --> Position["token.Position"]
        Position --> LineCol["Line:Column information"]
        Position --> Filename["Source filename"]
        Position --> Offset["Byte offset"]
    end
```

**Diagram: Position Tracking in Go AST**

Sources: [README.md:8-8](), [index.md:3-3]()

## Summary

The Go Syntax Tree system provides a comprehensive framework for analyzing and manipulating Go source code. By breaking the process into distinct phases (tokenization, parsing, traversal, and type checking), the system offers flexibility and power for a wide range of code analysis tasks. Understanding this system is essential for developers who want to create tools that work with Go code, such as formatters, linters, refactoring tools, or even alternative compilers.

For more detailed information about specific aspects of the Go Syntax Tree system, refer to the related pages on [Lexical Analysis](#2.1), [AST Structure](#2.3), [Declarations](#2.4), [Expressions](#2.5), [Statements](#2.6), and [Semantic Analysis](#2.7).

Sources: [README.md:8-8](), [index.md:3-3]()

---

# Page: Lexical Analysis

# Lexical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch1/readme.md](ch1/readme.md)

</details>



This document explains the first phase of Go code analysis: the tokenization process using the `go/token` and `go/scanner` packages. Lexical analysis is the foundation for all subsequent parsing and code analysis operations in Go, serving as the initial transformation of raw source code into a structured token stream.

For information about how these tokens are organized into Basic Literals and Identifiers, see [Basic Literals and Identifiers](#2.2). For the overall AST structure that builds upon these tokens, see [AST Structure](#2.3).

## What is Lexical Analysis?

Lexical analysis (also known as tokenization) is the process of converting a sequence of characters into a sequence of tokens. In Go, a token is the smallest independent unit of code that has meaning, such as keywords, identifiers, operators, and literals. The lexical analyzer reads the input source code character by character, identifies tokens according to defined rules, and produces a stream of tokens for further syntactic analysis.

Sources: [ch1/readme.md:1-3]()

## Go Token Categories

Go tokens are categorized into four main types:

| Category | Description | Examples |
|----------|-------------|----------|
| Special Tokens | Tokens that have special meaning in the lexical analysis process | `ILLEGAL`, `EOF`, `COMMENT` |
| Literal Tokens | Tokens representing values in the code | `IDENT`, `INT`, `FLOAT`, `STRING` |
| Operators & Delimiters | Tokens used for operations and structure | `+`, `-`, `{`, `;` |
| Keywords | Reserved words with specific meanings | `if`, `for`, `func`, `return` |

Go defines 25 keywords and 47 operators and delimiters which, combined with user-defined identifiers, literals, comments, and whitespace, form the complete lexical structure of a Go program.

Sources: [ch1/readme.md:16-37](), [ch1/readme.md:47-89]()

## Token Implementation in `go/token`

The `go/token` package defines the `Token` type as an enumeration representing different lexical elements:

```go
type Token int
```

Each token is assigned a specific integer value, with tokens grouped according to their categories. The `Token` type includes constants for all standard Go tokens including special tokens, literals, operators, and keywords.

Here's a visualization of the token organization:

```mermaid
graph TD
    subgraph "Go Tokens"
        A["Token Type (int)"]
        
        subgraph "Special Tokens"
            B1["ILLEGAL (0)"]
            B2["EOF (1)"]
            B3["COMMENT (2)"]
        end
        
        subgraph "Literal Tokens"
            C1["IDENT"]
            C2["INT"]
            C3["FLOAT"]
            C4["IMAG"]
            C5["CHAR"]
            C6["STRING"]
        end
        
        subgraph "Operators & Delimiters"
            D1["Arithmetic (+, -, *, /, %)"]
            D2["Logical (&&, ||, !)"]
            D3["Comparison (==, !=, <, >)"]
            D4["Assignment (=, :=, +=)"]
            D5["Delimiters ({, }, ;, :)"]
        end
        
        subgraph "Keywords"
            E1["Control Flow (if, for, return)"]
            E2["Declaration (var, const, type)"]
            E3["Package (import, package)"]
            E4["Others (func, struct, interface)"]
        end
        
        A --- B1
        A --- B2
        A --- B3
        A --- C1
        A --- D1
        A --- E1
    end
```

Sources: [ch1/readme.md:40-187]()

## FileSet and File Abstractions

The `go/token` package introduces two important abstractions for managing source code position information: `FileSet` and `File`.

```mermaid
graph TD
    subgraph "Position Tracking System"
        FS["FileSet"] --> F1["File 1"]
        FS --> F2["File 2"]
        FS --> F3["File 3"]
        
        F1 --> P1["Base Position"]
        F1 --> S1["Size"]
        F1 --> N1["Filename"]
        
        P["Position Struct"] --> FN["Filename"]
        P --> O["Offset"]
        P --> L["Line"]
        P --> C["Column"]
        
        Pos["Pos (int)"] --- FS
    end
```

- `FileSet`: Represents a collection of source files. It acts as an abstraction over a one-dimensional array where each `File` occupies a non-overlapping range.
- `File`: Represents a single source file with attributes like name, base position, and size.
- `Pos`: An integer type that represents a position within the `FileSet`. It's an index into the conceptual array.
- `Position`: A structure containing the filename, offset, line, and column information for better human-readable position reporting.

When a token is scanned, its position is tracked as a `Pos` value, which can be converted to a `Position` structure for error reporting or displaying to users.

Sources: [ch1/readme.md:192-205](), [ch1/readme.md:286-332]()

## Token Scanning with `go/scanner`

The `go/scanner` package provides the `Scanner` type to perform lexical analysis on Go source code. The scanner reads through the source code character by character and produces a stream of tokens.

Here's how the scanning process works:

```mermaid
flowchart LR
    A["Source Code ([]byte)"] --> B["Scanner.Init()"]
    B --> C["Scanner.Scan()"]
    C --> D{{"Token Stream"}}
    D --> E["Token Position (Pos)"]
    D --> F["Token Type (Token)"]
    D --> G["Token Literal (string)"]
    C -- "Loop until EOF" --> C
```

The `Scanner` struct provides two primary methods:
- `Init`: Initializes the scanner with source code, file information, error handling, and scanning mode
- `Scan`: Performs the actual scanning, returning the next token's position, type, and literal value

When using the scanner, you typically:
1. Create a `FileSet` to manage position information
2. Add a `File` to the `FileSet` representing your source code
3. Initialize a `Scanner` with the `File` and source code
4. Repeatedly call `Scan()` until you reach EOF

Sources: [ch1/readme.md:207-232]()

## Example of Token Scanning

Here's a typical workflow for scanning Go source code:

1. Create a `FileSet` to track position information
2. Add a `File` to the `FileSet` for the source being scanned
3. Initialize a `Scanner` with the source and file
4. Repeatedly call `Scan()` to retrieve tokens

For a simple Go expression like `println("Hello, World")`, the scanner would produce tokens such as:
- `IDENT` ("println")
- `LPAREN` ("(")
- `STRING` ("\"Hello, World\"")
- `RPAREN` (")")
- `SEMICOLON` (";") - often automatically inserted

The scanner also handles comments and can be configured to either include or ignore them in the token stream.

Sources: [ch1/readme.md:237-283]()

## Lexical Analysis in the Go Compilation Pipeline

Lexical analysis is the first phase in Go's compilation process:

```mermaid
flowchart LR
    A["Go Source Code"] --> B["Lexical Analysis (Tokenization)"]
    B --> C["Syntax Analysis (Parsing)"]
    C --> D["Semantic Analysis"]
    D --> E["Code Generation"]
    
    subgraph "Lexical Analysis Components"
        F["go/token.Token"] --- G["go/token.FileSet"]
        G --- H["go/token.File"]
        I["go/scanner.Scanner"] --- F
        I --- G
    end
```

The token stream produced by lexical analysis is the foundation for all subsequent compilation phases. The parser consumes these tokens to build the Abstract Syntax Tree (AST), which then undergoes semantic analysis and ultimately code generation.

The `go/token` and `go/scanner` packages provide a reusable implementation of lexical analysis that is used not only by the Go compiler but also by various tools in the Go ecosystem, including gofmt, go vet, and many static analysis tools.

Sources: [ch1/readme.md:1-3]()

## Position Information for Error Reporting

The `Position` struct in `go/token` provides detailed location information that is essential for error reporting and debugging. It includes:

- `Filename`: The name of the file
- `Offset`: Byte offset from the beginning of the file (0-based)
- `Line`: Line number (1-based)
- `Column`: Column number in bytes (1-based)

When displaying position information, the format varies based on available information:
- With filename, line, and column: "filename:line:column"
- With filename and line: "filename:line"
- With only filename: "filename"
- With line and column: "line:column"
- With only line: "line"
- With insufficient information: "-"

This flexible formatting allows for appropriate error messages regardless of how much position information is available.

Sources: [ch1/readme.md:286-332]()

---

# Page: Basic Literals and Identifiers

# Basic Literals and Identifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch2/readme.md](ch2/readme.md)

</details>



## Purpose and Scope

This document describes how basic literals (integers, floats, complex numbers, characters, and strings) and identifiers are represented in Go's Abstract Syntax Tree (AST). Understanding these fundamental building blocks is essential for working with Go's AST, as they form the leaf nodes from which more complex syntax structures are built. For information about the broader AST structure, see [AST Structure](#2.3), and for lexical analysis that produces tokens, see [Lexical Analysis](#2.1).

## Basic Literals in Go

Basic literals are values directly represented in program code, like `42`, `3.14`, or `"hello"`. In Go, basic literals are precisely defined in the language specification to include integers, floating-point numbers, complex numbers, characters, and strings.

### Types of Basic Literals

```mermaid
graph TD
    subgraph "Basic Literals in Go AST"
        A["BasicLit"] --> B["Integer Literals\n(e.g., 42, 0xFF)"]
        A --> C["Float Literals\n(e.g., 3.14, 1e-9)"]
        A --> D["Complex Number Literals\n(e.g., 2.4i)"]
        A --> E["Character Literals\n(e.g., 'a', '\n')"]
        A --> F["String Literals\n(e.g., \"hello\", `raw`)"]
    end

    subgraph "Token Types"
        G["token.Token"] --> H["token.INT"]
        G --> I["token.FLOAT"]
        G --> J["token.IMAG"]
        G --> K["token.CHAR"]
        G --> L["token.STRING"]
    end

    H -.-> B
    I -.-> C
    J -.-> D
    K -.-> E
    L -.-> F
```

Sources: [ch2/readme.md:12-64]()

#### Integer Literals
Integer literals in Go can be expressed in decimal (base 10), binary (base 2), octal (base 8), or hexadecimal (base 16) formats:
- Decimal: `0`, `42`, `9527`
- Binary: `0b101`, `0B1010`
- Octal: `0o77`, `0O77`, `077`
- Hexadecimal: `0xff`, `0XFF`

Go 1.13 introduced the ability to use underscores as separators in numeric literals for improved readability: `1_000_000`.

#### Floating-Point Literals
Floating-point literals support decimal and hexadecimal representations:
- Decimal: `0.`, `.25`, `3.14`, `1e-9`, `6.67428e-11`
- Hexadecimal: `0x1p-2`, `0X1.921FB54442D18P+1`

The hexadecimal format is particularly useful for precisely representing IEEE 754 binary floating-point values.

#### Complex Number Literals
Complex number literals are formed by adding the suffix `i` to an integer or floating-point literal:
- Examples: `0i`, `123i`, `3.14i`, `1e-9i`

#### Character Literals
Character literals (runes in Go) are enclosed in single quotes and represent Unicode code points:
- Examples: `'a'`, `'本'`, `'\n'`, `'\u4e2d'`, `'\U0001F604'`

#### String Literals
Go supports two types of string literals:
- Interpreted strings (enclosed in double quotes): `"hello\nworld"`
- Raw strings (enclosed in backticks): `` `multiple
  lines and no
  escaping needed` ``

Sources: [ch2/readme.md:13-64]()

### AST Representation of Basic Literals

In Go's AST system, basic literals are represented by the `BasicLit` struct from the `go/ast` package:

```mermaid
classDiagram
    class BasicLit {
        ValuePos token.Pos
        Kind token.Token
        Value string
    }
    note for BasicLit "ValuePos: Position of the literal in source\nKind: Type of the literal (INT, FLOAT, etc.)\nValue: String representation of the literal"
```

The `BasicLit` struct contains three fields:
- `ValuePos`: The position of the literal in the source code (byte offset)
- `Kind`: The type of the literal, represented by a token type (INT, FLOAT, IMAG, CHAR, or STRING)
- `Value`: The literal's string representation exactly as it appears in the source code

Sources: [ch2/readme.md:69-79]()

## Working with Basic Literals

### Constructing Literals in AST

You can manually construct AST nodes for basic literals using the `ast.BasicLit` struct:

```mermaid
flowchart LR
    A["Create &ast.BasicLit{...}"] --> B["Set Kind field\n(token.INT, token.STRING, etc.)"]
    B --> C["Set Value field\n(string representation)"]
    C --> D["Complete AST node"]
```

For example, to create an integer literal with value 9527:

```go
&ast.BasicLit{
    Kind:  token.INT,
    Value: "9527",
}
```

Sources: [ch2/readme.md:82-102]()

### Parsing Literals from Code

The `go/parser` package can automatically parse Go code into AST nodes, including basic literals:

```mermaid
flowchart LR
    A["Source Code\n'9527'"] --> B["parser.ParseExpr()"]
    B --> C["*ast.BasicLit"]
    C --> D["Kind: token.INT"]
    C --> E["Value: \"9527\""]
```

For example, to parse the integer literal "9527":

```go
expr, _ := parser.ParseExpr(`9527`)
// expr is now an *ast.BasicLit node
```

Similarly, to parse a string literal:

```go
expr, _ := parser.ParseExpr(`"hello"`)
// expr is now an *ast.BasicLit node with Kind=token.STRING
```

Sources: [ch2/readme.md:103-148]()

## Identifiers in Go

Identifiers are names used to identify variables, constants, functions, types, etc. While not technically "literals" in the language specification sense, identifiers are treated similarly in the AST system.

### AST Representation of Identifiers

In Go's AST, identifiers are represented by the `Ident` struct:

```mermaid
classDiagram
    class Ident {
        NamePos token.Pos
        Name string
        Obj *Object
    }
    
    class Object {
        Kind ObjKind
        Name string
        Decl interface{}
        Data interface{}
        Type interface{}
    }
    
    Ident --> Object
    
    note for Ident "NamePos: Position of the identifier\nName: The identifier's name\nObj: Points to object information"
    
    note for Object "Kind: Type of object (Pkg, Con, Typ, Var, Fun, Lbl)\nName: Object's name\nOther fields contain type information"
```

The `Ident` struct contains:
- `NamePos`: Position of the identifier in the source
- `Name`: The identifier's name as a string
- `Obj`: Pointer to an `Object` that contains semantic information about the identifier

Sources: [ch2/readme.md:152-159]()

### Object Kinds

The `Object.Kind` field indicates what the identifier represents:

| ObjKind | Description |
|---------|-------------|
| `Bad`   | Unknown or error |
| `Pkg`   | Package |
| `Con`   | Constant |
| `Typ`   | Type |
| `Var`   | Variable |
| `Fun`   | Function or method |
| `Lbl`   | Label |

Sources: [ch2/readme.md:203-217]()

### Working with Identifiers

You can create simple identifiers using `ast.NewIdent`:

```go
ast.NewIdent("x")  // Creates a new identifier named "x"
```

Or parse them from code:

```go
expr, _ := parser.ParseExpr(`x`)
// expr is now an *ast.Ident node
```

When parsing from expressions, the `Obj` field provides additional information about the identifier, though it may be incomplete without full code context.

Sources: [ch2/readme.md:160-200]()

## The Role of Basic Literals and Identifiers in the AST

```mermaid
graph TD
    subgraph "Expressions"
        A["Binary Expression\n(a + b)"]
        B["Call Expression\nfunc(arg)"]
        C["Complex Expressions\n..."]
    end
    
    subgraph "Leaf Nodes"
        D["Basic Literals\n(9527, \"hello\")"]
        E["Identifiers\n(x, myFunc)"]
    end
    
    A --> D
    A --> E
    B --> D
    B --> E
    C --> D
    C --> E
    
    F["More complex syntactic constructs"] --> A
    F --> B
    F --> C
```

Basic literals and identifiers serve as the leaf nodes in Go's AST. They are the fundamental building blocks that cannot be broken down further. More complex constructs like expressions, statements, and declarations are composed by combining these basic elements in different ways.

Understanding how these fundamental components are represented is essential for working effectively with Go's AST, whether for code analysis, transformation, or generation.

Sources: [ch2/readme.md:147-148]()

---

# Page: AST Structure

# AST Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch4/readme.md](ch4/readme.md)
- [ch6/readme.md](ch6/readme.md)

</details>



This document explains the overall structure of Go's Abstract Syntax Tree (AST) and how Go source files are represented within the AST. Understanding this structure is fundamental for anyone working with Go's parser and AST manipulation tools. For specific information about declarations, see [Declarations](#2.4), and for expressions, refer to [Expressions](#2.5).

## Introduction to Go AST Structure

The Abstract Syntax Tree (AST) represents the hierarchical structure of Go programs after parsing. The Go standard library provides the `go/ast` package which defines types that represent elements of the Go AST. The structure follows Go's language specification closely, making it relatively intuitive for Go developers.

At the highest level, Go code is organized by:
1. Directories containing Go packages
2. Packages containing Go files
3. Files containing declarations and statements

Sources: [ch4/readme.md:3-13]()

## Go Source File Structure

A Go source file follows a well-defined structure according to the language specification:

```
SourceFile    = PackageClause ";" { ImportDecl ";" } { TopLevelDecl ";" } .
PackageClause = "package" PackageName .
PackageName   = identifier .
ImportDecl    = "import" ( ImportSpec | "(" { ImportSpec ";" } ")" ) .
TopLevelDecl  = Declaration | FunctionDecl | MethodDecl .
Declaration   = ConstDecl | TypeDecl | VarDecl .
```

This formal definition shows that a Go source file consists of a package clause, followed by optional import declarations, followed by zero or more top-level declarations. Top-level declarations can be general declarations (constants, types, variables), function declarations, or method declarations.

Sources: [ch4/readme.md:16-33]()

## Diagram: Go Source File Structure

```mermaid
graph TD
    subgraph "Go Source File Structure"
        A["SourceFile"] --> B["PackageClause"]
        A --> C["ImportDecl (optional)"]
        A --> D["TopLevelDecl (multiple)"]
        
        D --> E["Declaration"]
        D --> F["FunctionDecl"]
        D --> G["MethodDecl"]
        
        E --> H["ConstDecl"]
        E --> I["TypeDecl"]
        E --> J["VarDecl"]
    end
```

Sources: [ch4/readme.md:16-33]()

## AST Representation of Files

When parsing a Go file using `parser.ParseFile` from the `go/parser` package, an `*ast.File` structure is returned which represents the entire file. This structure contains all the essential components of a Go source file:

```go
type File struct {
    Doc        *CommentGroup   // associated documentation; or nil
    Package    token.Pos       // position of "package" keyword
    Name       *Ident          // package name
    Decls      []Decl          // top-level declarations; or nil
    Scope      *Scope          // package scope (this file only)
    Imports    []*ImportSpec   // imports in this file
    Unresolved []*Ident        // unresolved identifiers in this file
    Comments   []*CommentGroup // list of all comments in the source file
}
```

The most critical fields in this structure are:
- `Name`: The package name for the file
- `Imports`: A list of import specifications
- `Decls`: A slice containing all top-level declarations in the file

Sources: [ch4/readme.md:72-85]()

## Diagram: AST File Structure

```mermaid
graph TD
    subgraph "*ast.File Structure"
        A1["*ast.File"] --> B1["Name (*ast.Ident)"]
        A1 --> C1["Imports ([]*ast.ImportSpec)"]
        A1 --> D1["Decls ([]ast.Decl)"]
        A1 --> E1["Comments ([]*ast.CommentGroup)"]
        A1 --> F1["Scope (*ast.Scope)"]
        
        D1 --> G1["*ast.GenDecl (imports, types, const, var)"]
        D1 --> H1["*ast.FuncDecl (functions, methods)"]
    end
```

Sources: [ch4/readme.md:136-140]()

## Declaration Structure

The top-level declarations in a Go file (`File.Decls`) are represented by two main types:

1. `*ast.GenDecl` - Generic declarations including:
   - Import declarations (`token.IMPORT`)
   - Type declarations (`token.TYPE`)
   - Constant declarations (`token.CONST`)
   - Variable declarations (`token.VAR`)

2. `*ast.FuncDecl` - Function declarations, including methods

When working with `*ast.GenDecl`, you need to check the `Tok` field to determine what kind of declaration it is. Each `*ast.GenDecl` contains a `Specs` field which is a slice of specifications appropriate for that declaration type.

Sources: [ch4/readme.md:102-134]()

## Function Declaration Structure

Functions in Go are represented by the `*ast.FuncDecl` type, which has the following structure:

```go
type FuncDecl struct {
    Doc  *CommentGroup // associated documentation; or nil
    Recv *FieldList    // receiver (methods); or nil (functions)
    Name *Ident        // function/method name
    Type *FuncType     // function signature: parameters, results
    Body *BlockStmt    // function body
}
```

For methods, the `Recv` field contains the receiver parameter. For package-level functions, this field is nil. The `Type` field represents the function's signature, including parameters and return values.

Sources: [ch6/readme.md:42-56]()

## Diagram: Declaration Structure

```mermaid
graph TD
    subgraph "Declaration Structure in AST"
        A2["File.Decls ([]ast.Decl)"]
        
        A2 --> B2["*ast.GenDecl"]
        A2 --> C2["*ast.FuncDecl"]
        
        B2 --> D2["Tok: token.IMPORT"]
        B2 --> E2["Tok: token.TYPE"]
        B2 --> F2["Tok: token.CONST"]
        B2 --> G2["Tok: token.VAR"]
        
        B2 --> H2["Specs ([]ast.Spec)"]
        
        C2 --> I2["Recv (*FieldList)"]
        C2 --> J2["Name (*Ident)"]
        C2 --> K2["Type (*FuncType)"]
        C2 --> L2["Body (*BlockStmt)"]
        
        K2 --> M2["Params (*FieldList)"]
        K2 --> N2["Results (*FieldList)"]
    end
```

Sources: [ch4/readme.md:219-223](), [ch6/readme.md:56-70]()

## Navigating the AST

There are multiple ways to navigate and analyze the AST structure:

1. Using `ast.Print` to output the entire tree or a subtree for debugging:
   ```go
   ast.Print(fset, f) // Print entire AST
   ```

2. Using `ast.Walk` with a custom visitor:
   ```go
   type myVisitor struct{}
   
   func (v *myVisitor) Visit(n ast.Node) ast.Visitor {
       // Process node n
       return v // Return nil to stop the traversal
   }
   
   ast.Walk(&myVisitor{}, f) // Walk the entire AST
   ```

3. Using `ast.Inspect` for a simpler approach:
   ```go
   ast.Inspect(f, func(n ast.Node) bool {
       // Process node n
       return true // Return false to stop the traversal
   })
   ```

These traversal mechanisms allow you to examine and manipulate the AST structure programmatically.

Sources: [ch4/readme.md:143-207]()

## Complete File Structure Diagram

```mermaid
graph TD
    subgraph "Go File AST Structure - Comprehensive View"
        A3["*ast.File"] --> B3["Name (*ast.Ident)"]
        A3 --> C3["Imports ([]*ast.ImportSpec)"]
        A3 --> D3["Decls ([]ast.Decl)"]
        
        D3 --> E3["*ast.GenDecl"]
        D3 --> F3["*ast.FuncDecl"]
        
        E3 --> G3["Tok (token.Token)"]
        E3 --> H3["Specs ([]ast.Spec)"]
        
        G3 --> I3["token.IMPORT"]
        G3 --> J3["token.TYPE"]
        G3 --> K3["token.CONST"]
        G3 --> L3["token.VAR"]
        
        H3 --> M3["*ast.ImportSpec"]
        H3 --> N3["*ast.TypeSpec"]
        H3 --> O3["*ast.ValueSpec"]
        
        F3 --> P3["Recv (*FieldList)"]
        F3 --> Q3["Name (*Ident)"]
        F3 --> R3["Type (*FuncType)"]
        F3 --> S3["Body (*BlockStmt)"]
        
        R3 --> T3["Params (*FieldList)"]
        R3 --> U3["Results (*FieldList)"]
        
        S3 --> V3["List ([]Stmt)"]
    end
```

Sources: [ch4/readme.md:210-223](), [ch6/readme.md:42-70]()

## Field Lists and Parameter Grouping

Parameters in functions, including receivers, input parameters, and return values, are represented by the `ast.FieldList` type:

```go
type FieldList struct {
    Opening token.Pos // position of opening parenthesis/brace
    List    []*Field  // field list; or nil
    Closing token.Pos // position of closing parenthesis/brace
}

type Field struct {
    Doc     *CommentGroup // associated documentation; or nil
    Names   []*Ident      // field/method/parameter names; or nil
    Type    Expr          // field/method/parameter type
    Tag     *BasicLit     // field tag; or nil
    Comment *CommentGroup // line comments; or nil
}
```

A key insight is that parameters with the same type can be grouped in a single `Field` structure, with multiple names. For example, in `func(a, b int, c string)`, parameters `a` and `b` share the same type and are grouped in a single `Field`.

Sources: [ch6/readme.md:74-103]()

## Summary

The Go Abstract Syntax Tree provides a structured representation of Go source code. At the file level, the AST is represented by `*ast.File` structures, which contain package information and declarations. Declarations are divided into generic declarations (`*ast.GenDecl`) for imports, types, constants, and variables, and function declarations (`*ast.FuncDecl`) for functions and methods.

Understanding this structure is essential for programmatically analyzing and manipulating Go code, such as in linters, code generators, and other tools that process Go code.

Sources: [ch4/readme.md:209-223]()

---

# Page: Declarations

# Declarations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch3/readme.md](ch3/readme.md)
- [ch5/readme.md](ch5/readme.md)
- [ch7/readme.md](ch7/readme.md)

</details>



## Purpose and Scope

This document describes how declarations are represented in Go's Abstract Syntax Tree (AST). Declarations are fundamental program constructs that introduce identifiers bound to package imports, types, constants, and variables. This document focuses on these "general declarations," as distinguished from function declarations which have their own distinct representation. For information about function declarations, see [Expressions](#2.5) and [Statements](#2.6).

## Overview of Declaration Types

In Go's AST, most declarations are represented by the `*ast.GenDecl` type, which is a generic declaration container. The `GenDecl` type houses various specific declaration types through its `Specs` field, which differentiates between imports, types, constants, and variables based on the value of the `Tok` field.

```mermaid
graph TD
    subgraph "Declaration Types in Go AST"
        A["ast.Decl Interface"] -->|"implemented by"| B["*ast.GenDecl"]
        A -->|"implemented by"| C["*ast.FuncDecl"]
        
        B -->|"Tok = token.IMPORT"| D["Import Declaration"]
        B -->|"Tok = token.TYPE"| E["Type Declaration"]
        B -->|"Tok = token.CONST"| F["Constant Declaration"]
        B -->|"Tok = token.VAR"| G["Variable Declaration"]
        
        D -->|"Specs contains"| D1["*ast.ImportSpec"]
        E -->|"Specs contains"| E1["*ast.TypeSpec"]
        F -->|"Specs contains"| F1["*ast.ValueSpec"]
        G -->|"Specs contains"| G1["*ast.ValueSpec"]
    end
```

Sources: [ch5/readme.md:259-287](), [ch5/readme.md:52-65]()

## General Declaration Structure

The `*ast.GenDecl` struct is used to represent all non-function declarations in Go. Its structure is relatively simple but powerful:

```mermaid
classDiagram
    class "GenDecl" {
        Doc *CommentGroup
        TokPos token.Pos
        Tok token.Token
        Lparen token.Pos
        Specs []ast.Spec
        Rparen token.Pos
    }
    
    class "Spec Interface" {
        <<interface>>
    }
    
    class "ImportSpec" {
        Name *Ident
        Path *BasicLit
    }
    
    class "TypeSpec" {
        Name *Ident
        Assign token.Pos
        Type Expr
    }
    
    class "ValueSpec" {
        Names []*Ident
        Type Expr
        Values []Expr
    }
    
    "GenDecl" --> "Spec Interface" : contains
    "Spec Interface" <|.. "ImportSpec" : implements
    "Spec Interface" <|.. "TypeSpec" : implements
    "Spec Interface" <|.. "ValueSpec" : implements
```

The key fields in `*ast.GenDecl` are:
- `Tok`: Indicates the type of declaration (IMPORT, TYPE, CONST, or VAR)
- `Specs`: Contains the actual specifications for the declarations
- `Lparen` and `Rparen`: Optional position of parentheses for grouped declarations

Sources: [ch5/readme.md:257-288]()

## Import Declarations

Import declarations allow a Go program to access exported identifiers from other packages. In the AST, they are represented by `*ast.GenDecl` with `Tok` set to `token.IMPORT` and `Specs` containing `*ast.ImportSpec` objects.

### Import Syntax and AST Representation

```
ImportDecl  = "import" ( ImportSpec | "(" { ImportSpec ";" } ")" ) .
ImportSpec  = [ "." | PackageName ] ImportPath .
ImportPath  = string_lit .
```

Each `*ast.ImportSpec` contains:
- `Name`: Optional identifier for the imported package (can be nil, ".", or "_")
- `Path`: The import path as a string literal

### Import Variations

Go supports several import variants:

```go
import "pkg-a"          // Standard import
import pkg_b_v2 "pkg-b" // Named import
import . "pkg-c"        // Dot import (all exported names available without qualification)
import _ "pkg-d"        // Blank import (only runs init functions)
```

```mermaid
graph TD
    subgraph "Import Declaration AST Structure"
        A["*ast.GenDecl\nTok: IMPORT"] --> B["*ast.ImportSpec"]
        
        B -->|"Standard import"| C["Name: nil\nPath: &quot;pkg-a&quot;"]
        B -->|"Named import"| D["Name: pkg_b_v2\nPath: &quot;pkg-b&quot;"]
        B -->|"Dot import"| E["Name: &quot;.&quot;\nPath: &quot;pkg-c&quot;"]
        B -->|"Blank import"| F["Name: &quot;_&quot;\nPath: &quot;pkg-d&quot;"]
    end
```

Sources: [ch5/readme.md:5-64]()

## Type Declarations

Type declarations introduce new types or type aliases. In the AST, they are represented by `*ast.GenDecl` with `Tok` set to `token.TYPE` and `Specs` containing `*ast.TypeSpec` objects.

### Type Declaration Syntax

```
TypeDecl = "type" ( TypeSpec | "(" { TypeSpec ";" } ")" ) .
TypeSpec = AliasDecl | TypeDef .

AliasDecl = identifier "=" Type .
TypeDef   = identifier Type .
```

Each `*ast.TypeSpec` contains:
- `Name`: The identifier for the new type
- `Type`: The underlying type expression
- `Assign`: Position of '=' if this is a type alias (Go 1.9+)

### Basic Type Declarations

The simplest type declarations define new types based on existing ones:

```go
type MyInt1 int     // New type based on int
type MyInt2 = int   // Type alias for int
```

```mermaid
graph TD
    subgraph "Type Declaration AST Structure"
        A["*ast.GenDecl\nTok: TYPE"] --> B["*ast.TypeSpec"]
        
        B -->|"New type"| C["Name: &quot;MyInt1&quot;\nAssign: 0\nType: *ast.Ident{Name: &quot;int&quot;}"]
        B -->|"Type alias"| D["Name: &quot;MyInt2&quot;\nAssign: position of '='\nType: *ast.Ident{Name: &quot;int&quot;}"]
    end
```

### Composite Type Declarations

Go also supports more complex composite types such as structs, interfaces, slices, maps, channels, etc. These are represented in the AST using specialized type expression nodes that extend the basic pattern.

Sources: [ch5/readme.md:72-142](), [ch7/readme.md:7-41]()

## Constant Declarations

Constant declarations introduce compile-time constants. In the AST, they are represented by `*ast.GenDecl` with `Tok` set to `token.CONST` and `Specs` containing `*ast.ValueSpec` objects.

### Constant Declaration Syntax

```
ConstDecl      = "const" ( ConstSpec | "(" { ConstSpec ";" } ")" ) .
ConstSpec      = IdentifierList [ [ Type ] "=" ExpressionList ] .

IdentifierList = identifier { "," identifier } .
ExpressionList = Expression { "," Expression } .
```

Each `*ast.ValueSpec` for constants contains:
- `Names`: List of identifiers being declared
- `Type`: Optional type specification (nil for untyped constants)
- `Values`: List of expression values assigned to the names

### Typed vs Untyped Constants

Constants in Go can be either typed or untyped:

```go
const Pi = 3.14       // Untyped floating-point constant
const E float64 = 2.71828  // Typed constant (float64)
```

```mermaid
graph TD
    subgraph "Constant Declaration AST Structure"
        A["*ast.GenDecl\nTok: CONST"] --> B["*ast.ValueSpec"]
        
        B -->|"Untyped constant"| C["Names: [&quot;Pi&quot;]\nType: nil\nValues: [*ast.BasicLit{Value: &quot;3.14&quot;}]"]
        B -->|"Typed constant"| D["Names: [&quot;E&quot;]\nType: *ast.Ident{Name: &quot;float64&quot;}\nValues: [*ast.BasicLit{Value: &quot;2.71828&quot;}]"]
    end
```

Sources: [ch5/readme.md:142-243]()

## Variable Declarations

Variable declarations introduce run-time variables. In the AST, they are represented by `*ast.GenDecl` with `Tok` set to `token.VAR` and `Specs` containing `*ast.ValueSpec` objects (the same structure used for constants).

### Variable Declaration Syntax

```
VarDecl = "var" ( VarSpec | "(" { VarSpec ";" } ")" ) .
VarSpec = IdentifierList [ [ Type ] "=" ExpressionList ] .
```

Each `*ast.ValueSpec` for variables contains:
- `Names`: List of identifiers being declared
- `Type`: Optional type specification (may be inferred from the value)
- `Values`: Optional list of expression values assigned to the names

```mermaid
graph TD
    subgraph "Variable Declaration AST Structure"
        A["*ast.GenDecl\nTok: VAR"] --> B["*ast.ValueSpec"]
        
        B -->|"With initialization"| C["Names: [&quot;Pi&quot;]\nType: nil\nValues: [*ast.BasicLit{Value: &quot;3.14&quot;}]"]
        B -->|"Without initialization"| D["Names: [&quot;a&quot;]\nType: *ast.Ident{Name: &quot;int&quot;}\nValues: nil"]
    end
```

Sources: [ch5/readme.md:246-307]()

## Group Declarations

Go allows declarations of the same kind to be grouped together using parentheses:

```go
import (
    "fmt"
    "os"
)

const (
    Pi = 3.14
    E  = 2.718
)

var (
    a int
    b bool
)

type (
    MyInt int
    MyFloat float64
)
```

In the AST, grouped declarations are represented by a single `*ast.GenDecl` with its `Lparen` and `Rparen` fields set to valid positions, and multiple entries in the `Specs` slice.

```mermaid
graph TD
    subgraph "Grouped Declaration AST Structure"
        A["*ast.File.Decls"] --> B["*ast.GenDecl\nTok: CONST"]
        A --> C["*ast.GenDecl\nTok: VAR\nLparen: valid position\nRparen: valid position"]
        
        C --> D["Specs[0]: *ast.ValueSpec{Names: [&quot;a&quot;], Type: *ast.Ident{Name: &quot;int&quot;}}"]
        C --> E["Specs[1]: *ast.ValueSpec{Names: [&quot;b&quot;], Type: *ast.Ident{Name: &quot;bool&quot;}}"]
    end
```

Sources: [ch5/readme.md:313-340]()

## Relationship Between Go Code and AST

To better understand how Go declarations are represented in the AST, let's visualize the mapping from Go code to AST for different declaration types:

```mermaid
graph LR
    subgraph "Go Code"
        A1["import &quot;fmt&quot;"]
        A2["type MyInt int"]
        A3["const Pi = 3.14"]
        A4["var x int = 5"]
    end
    
    subgraph "AST Representation"
        B1["*ast.GenDecl{Tok: IMPORT, Specs: [*ast.ImportSpec{Path: &quot;fmt&quot;}]}"]
        B2["*ast.GenDecl{Tok: TYPE, Specs: [*ast.TypeSpec{Name: &quot;MyInt&quot;, Type: &quot;int&quot;}]}"]
        B3["*ast.GenDecl{Tok: CONST, Specs: [*ast.ValueSpec{Names: [&quot;Pi&quot;], Values: [3.14]}]}"]
        B4["*ast.GenDecl{Tok: VAR, Specs: [*ast.ValueSpec{Names: [&quot;x&quot;], Type: &quot;int&quot;, Values: [5]}]}"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
```

Sources: [ch5/readme.md:19-40](), [ch5/readme.md:87-101](), [ch5/readme.md:156-242](), [ch5/readme.md:280-310]()

## Declaration Processing Flow

The following diagram illustrates the process flow for handling declarations in the Go AST system:

```mermaid
flowchart TD
    A["Go Source Code"] -->|"Parser"| B["ast.File"]
    B -->|"Decls field"| C["List of ast.Decl"]
    
    C -->|"Type assertion"| D["*ast.GenDecl"]
    D -->|"Check Tok field"| E{"Declaration Type?"}
    
    E -->|"IMPORT"| F["Import Processing\n(ImportSpec)"]
    E -->|"TYPE"| G["Type Processing\n(TypeSpec)"]
    E -->|"CONST"| H["Constant Processing\n(ValueSpec)"]
    E -->|"VAR"| I["Variable Processing\n(ValueSpec)"]
    
    F --> J["Package Symbol\nResolution"]
    G --> K["Type System\nRegistration"]
    H --> L["Constant\nEvaluation"]
    I --> M["Variable\nAllocation"]
```

Sources: [ch5/readme.md:52-65](), [ch3/readme.md:27-66]()

## Conclusion

In the Go AST system, declarations are primarily represented by the `*ast.GenDecl` type, which serves as a container for various specific declaration types like imports, types, constants, and variables. The distinction between these declaration types is made through the `Tok` field, and the specific details of each declaration are contained in the appropriate `Spec` type within the `Specs` slice.

Understanding the structure of declarations in the AST is fundamental for any code analysis or transformation tool that needs to work with Go code at the syntactic level.

---

# Page: Statements

# Statements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch10/readme.md](ch10/readme.md)
- [ch8/readme.md](ch8/readme.md)

</details>



Statements represent the executable units within a Go program's functions and methods. They define the program's control flow and operations, forming the backbone of a function's implementation. This page explains how statements are represented within Go's Abstract Syntax Tree (AST) system, their syntax structure, and the different types of statements available in the Go language.

For information about declarations which can appear at both package and function level, see [Declarations](#2.4). For details on expressions that can be part of statements, see [Expressions](#2.5).

## Statement Syntax and AST Representation

According to the Go language specification, statements follow this syntax:

```
Statement     = Declaration | LabeledStmt | SimpleStmt
             | GoStmt | ReturnStmt | BreakStmt | ContinueStmt | GotoStmt
             | FallthroughStmt | Block | IfStmt | SwitchStmt | SelectStmt | ForStmt
             | DeferStmt
             .
```

In the Go AST system, all statements implement the `ast.Stmt` interface:

```go
type Stmt interface {
    Node
    // contains filtered or unexported methods
}
```

This interface extends the `ast.Node` interface, which is the base for all AST elements. Each specific statement type has its own structure implementation that satisfies this interface.

Sources: [ch10/readme.md:47-51]()

## Statement Hierarchy

The following diagram illustrates the hierarchy of statement types in Go's AST:

```mermaid
graph TD
    S["ast.Stmt Interface"] --> B["ast.BlockStmt"]
    S --> D["ast.DeclStmt"]
    S --> E["ast.ExprStmt"]
    S --> R["ast.ReturnStmt"]
    S --> I["ast.IfStmt"]
    S --> F1["ast.ForStmt"]
    S --> F2["ast.RangeStmt"]
    S --> G["ast.GoStmt"]
    S --> DF["ast.DeferStmt"]
    S --> AS["ast.AssignStmt"]
    
    B -->|"contains"| S
    
    subgraph "Control Flow"
        I
        F1
        F2
        R
    end
    
    subgraph "Concurrency"
        G
        DF
    end
```

Sources: [ch10/readme.md:14-19](), [ch10/readme.md:47-56]()

## Statement Blocks

Statement blocks are containers for statements, defined by curly braces. A function body itself is a block statement. In the AST, blocks are represented by the `ast.BlockStmt` structure:

```go
type BlockStmt struct {
    Lbrace token.Pos // position of "{"
    List   []Stmt    // statements within the block
    Rbrace token.Pos // position of "}"
}
```

A block statement contains a list of other statements, which can include nested block statements, forming a tree structure.

### Example: Empty Block

The simplest example is an empty function body:

```go
func main() {}
```

In the AST, this is represented as:

```
*ast.BlockStmt {
  Lbrace: 29
  Rbrace: 30
}
```

### Example: Nested Blocks

Blocks can be nested within other blocks:

```go
func main() {
    {}
    {}
}
```

The corresponding AST representation:

```
*ast.BlockStmt {
  Lbrace: 29
  List: []ast.Stmt (len = 2) {
    0: *ast.BlockStmt {
      Lbrace: 32
      Rbrace: 33
    }
    1: *ast.BlockStmt {
      Lbrace: 36
      Rbrace: 37
    }
  }
  Rbrace: 39
}
```

Sources: [ch10/readme.md:22-101]()

## Expression Statements

An expression statement consists of an expression that is evaluated for its side effects (such as function calls). The syntax is simply:

```
ExpressionStmt = Expression .
```

In the AST, expression statements are represented by `ast.ExprStmt`:

```go
type ExprStmt struct {
    X Expr // expression
}
```

### Example: Simple Expression Statement

```go
func main() {
    42  // Expression statement with a literal
}
```

The AST representation:

```
*ast.ExprStmt {
  X: *ast.BasicLit {
    ValuePos: 32
    Kind: INT
    Value: "42"
  }
}
```

Expression statements are commonly used for function calls where the return value is ignored.

Sources: [ch10/readme.md:102-146]()

## Return Statements

Return statements specify the values to be returned from a function. The syntax is:

```
ReturnStmt = "return" [ ExpressionList ] .
```

In the AST, return statements are represented by `ast.ReturnStmt`:

```go
type ReturnStmt struct {
    Return  token.Pos // position of "return" keyword
    Results []Expr    // result expressions; or nil
}
```

### Example: Return Statement

```go
func main() {
    return 42, err
}
```

The AST representation:

```
*ast.ReturnStmt {
  Return: 32
  Results: []ast.Expr (len = 2) {
    0: *ast.BasicLit {
      ValuePos: 39
      Kind: INT
      Value: "42"
    }
    1: *ast.Ident {
      NamePos: 43
      Name: "err"
    }
  }
}
```

Sources: [ch10/readme.md:147-201]()

## Declaration Statements

Declaration statements introduce new variables, constants, or types within a function. In the AST, they are represented by `ast.DeclStmt`:

```go
type DeclStmt struct {
    Decl Decl // *GenDecl with CONST, TYPE, or VAR token
}
```

### Example: Variable Declaration

```go
func main() {
    var a int
}
```

The AST representation:

```
*ast.DeclStmt {
  Decl: *ast.GenDecl {
    TokPos: 32
    Tok: var
    Lparen: 0
    Specs: []ast.Spec (len = 1) {
      0: *ast.ValueSpec {
        Names: []*ast.Ident (len = 1) {
          0: *ast.Ident {
            NamePos: 36
            Name: "a"
            Obj: *ast.Object {...}
          }
        }
        Type: *ast.Ident {
          NamePos: 38
          Name: "int"
        }
      }
    }
    Rparen: 0
  }
}
```

Sources: [ch10/readme.md:202-261]()

## Short Variable Declarations and Assignment Statements

Short variable declarations and assignment statements are represented by `ast.AssignStmt` in the AST:

```go
type AssignStmt struct {
    Lhs    []Expr      // left-hand side expressions
    TokPos token.Pos   // position of token
    Tok    token.Token // assignment token (= or :=)
    Rhs    []Expr      // right-hand side expressions
}
```

### Example: Short Variable Declaration

```go
func main() {
    a, b := 1, 2
}
```

The AST representation:

```
*ast.AssignStmt {
  Lhs: []ast.Expr (len = 2) {
    0: *ast.Ident {
      NamePos: 32
      Name: "a"
      Obj: *ast.Object {
        Kind: var
        Name: "a"
        Decl: *(obj @ 3)
      }
    }
    1: *ast.Ident {
      NamePos: 35
      Name: "b"
      Obj: *ast.Object {
        Kind: var
        Name: "b"
        Decl: *(obj @ 3)
      }
    }
  }
  TokPos: 37
  Tok: :=
  Rhs: []ast.Expr (len = 2) {
    0: *ast.BasicLit {
      ValuePos: 40
      Kind: INT
      Value: "1"
    }
    1: *ast.BasicLit {
      ValuePos: 43
      Kind: INT
      Value: "2"
    }
  }
}
```

The difference between a short declaration and an assignment is in the `Tok` field, which will be `:=` for short declarations and `=` for assignments.

Sources: [ch10/readme.md:262-338]()

## Control Flow Statements

Go provides several control flow statements, including `if`, `for`, `switch`, and `select`. Let's examine the main ones:

### If/Else Statements

If/else statements are represented by `ast.IfStmt`:

```go
type IfStmt struct {
    If   token.Pos  // position of "if" keyword
    Init Stmt       // initialization statement (optional)
    Cond Expr       // condition expression
    Body *BlockStmt // body block
    Else Stmt       // else branch (optional)
}
```

```mermaid
graph TD
    I["ast.IfStmt"] --> Init["Init (optional)"]
    I --> Cond["Condition"]
    I --> B["Body (BlockStmt)"]
    I --> E["Else (optional)"]
    
    Init -->|"can be"| S1["Short Declaration"]
    Init -->|"can be"| S2["Expression"]
    
    E -->|"can be"| B2["BlockStmt"]
    E -->|"can be"| I2["another IfStmt (else if)"]
```

Sources: [ch10/readme.md:339-397]()

### For Loops

Go has a unified `for` loop syntax but with different variations. The basic structure is represented by `ast.ForStmt`:

```go
type ForStmt struct {
    For  token.Pos  // position of "for" keyword
    Init Stmt       // initialization statement (optional)
    Cond Expr       // condition expression (optional)
    Post Stmt       // post-iteration statement (optional)
    Body *BlockStmt // loop body
}
```

For range loops use a different structure, `ast.RangeStmt`:

```go
type RangeStmt struct {
    For        token.Pos   // position of "for" keyword
    Key, Value Expr        // Key, Value may be nil
    TokPos     token.Pos   // position of Tok
    Tok        token.Token // ASSIGN or DEFINE
    X          Expr        // value to range over
    Body       *BlockStmt  // loop body
}
```

```mermaid
graph TD
    subgraph "For Loop Variants"
        F1["ast.ForStmt"] --> FI["Init (optional)"]
        F1 --> FC["Cond (optional)"]
        F1 --> FP["Post (optional)"]
        F1 --> FB["Body (BlockStmt)"]
        
        F2["ast.RangeStmt"] --> RK["Key (optional)"]
        F2 --> RV["Value (optional)"]
        F2 --> RT["Token (:= or =)"]
        F2 --> RX["X (expression to range over)"]
        F2 --> RB["Body (BlockStmt)"]
    end
```

Sources: [ch10/readme.md:398-534]()

## Type Assertions

Type assertions check if an interface value holds a specific type. In the AST, they are represented by `ast.TypeAssertExpr`:

```go
type TypeAssertExpr struct {
    X      Expr      // expression
    Lparen token.Pos // position of "("
    Type   Expr      // asserted type; nil means type switch x.(type)
    Rparen token.Pos // position of ")"
}
```

### Example: Type Assertion

```go
func main() {
    x.(int)
}
```

The AST representation:

```
*ast.ExprStmt {
  X: *ast.TypeAssertExpr {
    X: *ast.Ident {
      NamePos: 32
      Name: "x"
    }
    Lparen: 34
    Type: *ast.Ident {
      NamePos: 35
      Name: "int"
    }
    Rparen: 38
  }
}
```

Sources: [ch10/readme.md:535-591]()

## Go and Defer Statements

Go provides special statements for concurrency and deferred execution:

### Go Statements

Go statements launch a goroutine. In the AST, they are represented by `ast.GoStmt`:

```go
type GoStmt struct {
    Go   token.Pos // position of "go" keyword
    Call *CallExpr // function call
}
```

### Defer Statements

Defer statements schedule a function call to be executed when the surrounding function returns. They are represented by `ast.DeferStmt`:

```go
type DeferStmt struct {
    Defer token.Pos // position of "defer" keyword
    Call  *CallExpr // function call
}
```

```mermaid
graph TD
    subgraph "Concurrency Statements"
        G["ast.GoStmt"] --> GC["Call (CallExpr)"]
        D["ast.DeferStmt"] --> DC["Call (CallExpr)"]
    end
    
    GC -->|"invokes"| F["Function or Method"]
    DC -->|"schedules"| F
```

Sources: [ch10/readme.md:592-652]()

## Statement Processing in the Go AST Pipeline

The following diagram shows how statements fit into the overall Go code analysis process:

```mermaid
flowchart LR
    GO["Go Source Code"] --> TOK["Tokenizer (go/scanner)"]
    TOK --> PARSER["Parser (go/parser)"]
    PARSER --> AST["AST (go/ast)"]
    
    subgraph "AST Components"
        AST --> DECL["Declarations"]
        AST --> STMT["Statements"]
        AST --> EXPR["Expressions"]
        
        STMT --> BLOCK["BlockStmt"]
        STMT --> EXPR_STMT["ExprStmt"]
        STMT --> RETURN["ReturnStmt"]
        STMT --> IF["IfStmt"]
        STMT --> FOR["ForStmt/RangeStmt"]
        STMT --> GO_DEFER["GoStmt/DeferStmt"]
        STMT --> ASSIGN["AssignStmt"]
        STMT --> DECL_STMT["DeclStmt"]
    end
    
    AST --> TYPES["Type Checking (go/types)"]
    AST --> VIS["AST Visitor"]
    
    VIS -->|"visits"| STMT
```

Statements form a critical part of the Go AST, representing the executable actions within functions. Understanding their structure and relationships is essential for effective code analysis and transformation.

Sources: [ch10/readme.md:3-4](), [ch10/readme.md:654-656]()

---

# Page: Semantic Analysis

# Semantic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch11/readme.md](ch11/readme.md)
- [ch12/readme.md](ch12/readme.md)
- [ch9/readme.md](ch9/readme.md)

</details>



Semantic analysis is the process of analyzing source code for meaning beyond its syntactic structure. While lexical analysis (covered in [Lexical Analysis](#2.1)) and syntax parsing produce an Abstract Syntax Tree (AST), semantic analysis further examines this AST to validate type correctness, variable scoping, and other language-specific semantic rules. This page focuses on how Go implements semantic analysis using the `go/types` package, showing how to perform type checking, resolve cross-package dependencies, and detect semantic errors that cannot be identified through syntax parsing alone.

Sources: [ch11/readme.md:1-7]()

## Overview of Semantic Analysis in Go

Semantic analysis in Go occurs after the AST has been constructed and verifies whether code is semantically valid according to the language's rules. While syntactically correct code can be parsed into an AST, it may still contain semantic errors such as type mismatches, undeclared identifiers, or invalid operations.

```mermaid
flowchart TD
    subgraph "Go Compiler Pipeline"
        A["Source Code"] --> B["Lexical Analysis\n(go/scanner)"]
        B --> C["Syntax Parsing\n(go/parser)"]
        C --> D["AST Construction\n(go/ast)"]
        D --> E["Semantic Analysis\n(go/types)"]
        E --> F["Code Generation"]
    end
```

The semantic analysis phase verifies several aspects of Go code:
- Type checking: ensuring operations are performed on compatible types
- Identifier resolution: linking identifiers to their declarations
- Scope validation: checking that variables are used within proper scope
- Interface compliance: verifying types satisfy interfaces they're used with

Sources: [ch11/readme.md:1-7](), [ch11/readme.md:32-33]()

## The `go/types` Package

Semantic analysis in Go is primarily handled by the `go/types` package, which was developed by Robert Griesemer (one of Go's creators) and added to the standard library in Go 1.5. This package provides comprehensive type checking capabilities for Go programs.

```mermaid
classDiagram
    class Config {
        Importer
        Check()
    }
    class Importer {
        <<interface>>
        Import(path string) (*Package, error)
    }
    class Package {
        Name() string
        Path() string
        Scope() *Scope
    }
    class Info {
        Types map[ast.Expr]Type
        Defs map[*ast.Ident]Object
        Uses map[*ast.Ident]Object
    }
    class Checker {
        Check(files, info)
    }
    
    Config --> Importer : uses
    Config --> Checker : creates
    Checker --> Package : produces
    Checker --> Info : populates
```

The `go/types` package is one of the most complex packages in the Go standard library, requiring a solid understanding of Go's AST structure to use effectively.

Sources: [ch11/readme.md:32-33]()

## Detecting Semantic Errors

A key difference between syntax and semantic analysis is that syntax analysis only verifies if code follows the grammatical rules of the language, while semantic analysis verifies if operations make sense according to language semantics.

Consider the following Go code:

```go
func hello() {
    var _ = "a" + 1
}
```

This code is syntactically valid - it follows all the grammar rules of Go. However, it contains a semantic error: in Go, you cannot add a string and an integer together. The `go/types` package can detect this type of error.

Here's how to use the `go/types` package to perform basic type checking:

```mermaid
flowchart TD
    A["Parse Source Code\nusing go/parser"] --> B["Create AST"]
    B --> C["Initialize types.Config"]
    C --> D["Call config.Check()"]
    D --> E{Semantic Error?}
    E -->|Yes| F["Handle Error"]
    E -->|No| G["Continue Processing"]
```

The following code snippet demonstrates basic type checking:

```go
fset := token.NewFileSet()
f, err := parser.ParseFile(fset, "hello.go", src, parser.AllErrors)
if err != nil {
    log.Fatal(err)
}

pkg, err := new(types.Config).Check("hello.go", fset, []*ast.File{f}, nil)
if err != nil {
    log.Fatal(err) // Will report: cannot convert "a" (untyped string constant) to untyped int
}
```

Sources: [ch11/readme.md:5-29](), [ch11/readme.md:35-59](), [ch11/readme.md:61-67]()

## Cross-Package Type Checking

One of the more complex aspects of semantic analysis is dealing with imported packages. The `go/types` package needs to know the types of imported packages to perform complete semantic analysis.

### The Importer Interface

The `types.Config` struct has an `Importer` field that implements the `types.Importer` interface:

```go
type Importer interface {
    Import(path string) (*Package, error)
}
```

This interface is responsible for loading the type information of imported packages.

```mermaid
flowchart TD
    A["AST with import statement"] --> B["types.Config.Check()"]
    B --> C{"Is package\nimported?"}
    C -->|Yes| D["Call config.Importer.Import()"]
    D --> E["Load Package Type Info"]
    E --> F["Continue Type Checking"]
    C -->|No| F
```

### Using Default Importers

For standard library packages, you can use the default importer provided by the `go/importer` package:

```go
conf := types.Config{Importer: importer.Default()}
pkg, err := conf.Check("hello.go", fset, []*ast.File{f}, nil)
```

This allows the type checker to resolve symbols from the standard library, like `math.Pi`.

Sources: [ch11/readme.md:79-125]()

### Implementing Custom Importers

For more complex scenarios, such as checking code with interdependent packages, you might need to implement a custom importer. A common approach is to create a program structure that can load packages recursively:

```go
type Program struct {
    fs   map[string]string        // source code by package path
    ast  map[string]*ast.File     // parsed AST by package path
    pkgs map[string]*types.Package // type-checked packages
    fset *token.FileSet           // file positions
}

func (p *Program) Import(path string) (*types.Package, error) {
    if pkg, ok := p.pkgs[path]; ok {
        return pkg, nil
    }
    pkg, _, err := p.LoadPackage(path)
    return pkg, err
}

func (p *Program) LoadPackage(path string) (pkg *types.Package, f *ast.File, err error) {
    // Parse the file
    f, err = parser.ParseFile(p.fset, path, p.fs[path], parser.AllErrors)
    if err != nil {
        return nil, nil, err
    }
    
    // Configure type checker with this program as the importer
    conf := types.Config{Importer: p}
    pkg, err = conf.Check(path, p.fset, []*ast.File{f}, nil)
    if err != nil {
        return nil, nil, err
    }
    
    // Cache the results
    p.ast[path] = f
    p.pkgs[path] = pkg
    return pkg, f, nil
}
```

This implementation handles recursive dependencies by caching already loaded packages and using itself as the importer for checking new packages.

Sources: [ch11/readme.md:126-247]()

## Advanced Usage: Type Information Collection

Beyond basic type checking, the `go/types` package can also collect detailed type information about your program using the `types.Info` struct.

```mermaid
flowchart LR
    subgraph "Input"
        A["AST Files"]
    end
    
    subgraph "Process"
        B["types.Config.Check()"]
    end
    
    subgraph "Output"
        C["types.Package"]
        D["types.Info"]
    end
    
    subgraph "Info Contents"
        E["Types"]
        F["Defs"]
        G["Uses"]
        H["Implicits"]
        I["Selections"]
    end
    
    A --> B
    B --> C
    B --> D
    D --- E
    D --- F
    D --- G
    D --- H
    D --- I
```

By providing a `types.Info` instance to the `Check` method, you can gather information about:

- Types of all expressions
- Definitions of all identifiers
- Uses of all identifiers
- Implicit type conversions
- Method selections and field accesses

This information is valuable for tools like code analyzers, linters, and IDEs.

Sources: [ch12/readme.md:1-3]()

## Relation to the Compiler Pipeline

Semantic analysis is a critical phase in the Go compiler pipeline. It bridges the gap between syntax understanding and code generation.

| Phase | Handled By | Primary Function |
|-------|------------|------------------|
| Lexical Analysis | `go/scanner` | Convert source code to tokens |
| Syntax Parsing | `go/parser` | Convert tokens to AST |
| Semantic Analysis | `go/types` | Type checking and validation |
| Code Generation | Go compiler | Generate executable code |

The errors caught during semantic analysis provide much more context than syntax errors and help ensure program correctness before runtime.

Sources: [ch11/readme.md:1-7]()

## Conclusion

Semantic analysis is an essential phase in the Go compilation process, ensuring that syntactically correct code also makes semantic sense according to the language specification. The `go/types` package provides powerful tools for performing this analysis, from basic type checking to complex cross-package dependency resolution.

Understanding semantic analysis is crucial for developing Go tools like linters, static analyzers, and code generators that need to work with the deeper meaning of Go programs beyond their syntactic structure.

Sources: [ch11/readme.md:1-7](), [ch12/readme.md:1-3]()

---

# Page: waBook Publishing System

# waBook Publishing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [book.ini](book.ini)
- [weixin-guanggu-coder.jpeg](weixin-guanggu-coder.jpeg)

</details>



The waBook Publishing System is a Go-based tool used to transform Markdown content into a navigable electronic book. In the Go AST Book repository, waBook converts technical documentation about Go's abstract syntax tree into a structured HTML book deployed to GitHub Pages.

For specific configuration details, see [Book Configuration](#3.1). For styling information, see [Styling and Customization](#3.2). For build and deployment procedures, see [Building and Deployment](#3.3).

## System Architecture

The waBook system consists of three primary components that work together to generate and publish the electronic book:

```mermaid
flowchart TD
    subgraph "waBook_System"
        md["Markdown Files"] --> wabook["wabook Tool"]
        ini["book.ini"] -->|configures| wabook
        
        wabook -->|serve| server["Development Server (localhost)"]
        wabook -->|build| html["Static HTML Files (book/)"]
        
        html -->|git push| gh_pages["GitHub Pages Branch (gh-pages)"]
        
        makefile["Makefile"] -->|automates| wabook
        makefile -->|automates| deploy["Deployment Process"]
    end
```

Sources: [README.md:29-36](), [Makefile:10-33]()

### Core Components:

1. **wabook Tool**: A Go application that processes Markdown files and generates HTML output
2. **book.ini**: Configuration file defining book properties and build settings
3. **Makefile**: Automation script for common tasks like building and deployment

## Configuration System

The `book.ini` file is the central configuration mechanism for waBook. It contains several sections that control different aspects of the book:

| Section | Purpose | Key Properties |
|---------|---------|---------------|
| `[book]` | Core book metadata | `title`, `authors`, `description`, `language`, `multilingual`, `src` |
| `[build]` | Build configuration | `build-dir` |
| `[custom]` | Custom HTML content | `content_header`, `content_footer`, `page_footer` |
| `[giscus]` | GitHub discussion integration | `enabled`, `data_repo`, `data_repo_id`, `data_category`, `data_category_id` |
| `[output.html]` | HTML output settings | `git-repository-url`, `edit-url-template`, `git-repository-icon` |

Sources: [book.ini:3-29]()

Example configuration:

```ini
[book]
title = "Go语言定制指南"
authors = ["柴树杉", "史斌", "丁尔男"]
description = "从Go语法树开始定制自己的语言"
language = "zh"
multilingual = false
src = "."

[build]
build-dir = "book"
```

## Command Workflow

waBook provides two primary commands that form the core of its functionality:

```mermaid
flowchart LR
    subgraph "Input_Files"
        md["Markdown (*.md)"]
        ini["book.ini"]
    end
    
    subgraph "wabook_Commands"
        serve["wabook serve"]
        build["wabook build"]
    end
    
    subgraph "Output"
        server["Local Server (http://localhost:xxxx)"]
        html["HTML Files (book/)"]
    end
    
    md --> serve
    ini --> serve
    serve --> server
    
    md --> build
    ini --> build
    build --> html
```

Sources: [README.md:35-36](), [Makefile:10-17]()

1. **serve**: Starts a local development server for preview (`wabook serve`)
2. **build**: Generates static HTML files (`wabook build`)

The build process reads configuration from `book.ini`, processes Markdown files from the source directory, and outputs HTML files to the build directory (`book/` by default).

## Deployment Pipeline

The deployment process is automated through the Makefile and involves several steps to publish the book to GitHub Pages:

```mermaid
flowchart TD
    clean["make clean"] -->|remove| book["book/ directory"]
    build["wabook build"] -->|generate| html["HTML files"]
    html -->|cleanup| remove["Remove .gitignore, .git, examples"]
    remove -->|initialize| git["Git repository in book/"]
    git -->|create branch| branch["gh-pages branch"]
    branch -->|add remote| remote["Origin: github.com/chai2010/go-ast-book.git"]
    remote -->|force push| publish["GitHub Pages (gh-pages branch)"]
```

Sources: [Makefile:19-33]()

The deployment sequence executed by `make deploy`:
1. Clean previous builds
2. Generate HTML files with `wabook build`
3. Remove unnecessary files and directories
4. Initialize a new Git repository in the build directory
5. Create a gh-pages branch
6. Set the remote to the GitHub repository
7. Force push to the gh-pages branch

## Integration Features

### Giscus Comments System

waBook integrates with [Giscus](https://giscus.app), a comments system powered by GitHub Discussions, to enable reader interaction:

```ini
[giscus]
enaled = true
data_repo = "chai2010/go-ast-book"
data_repo_id = "MDEwOlJlcG9zaXRvcnkxNjAyNzI5NDg="
data_category = "General"
data_category_id = "DIC_kwDOCY2SNM4CQUHb"
```

Sources: [book.ini:19-24](), [README.md:31-32]()

### GitHub Repository Integration

waBook integrates with GitHub for version control and content editing:

```ini
[output.html]
git-repository-url = "https://github.com/chai2010/go-ast-book"
edit-url-template = "https://github.com/chai2010/go-ast-book/edit/master/{path}"
git-repository-icon = "fa-github"
```

This configuration enables:
1. Links to the GitHub repository
2. "Edit this page" links that point to the GitHub editor
3. GitHub icon display

Sources: [book.ini:26-29]()

## Role in Go AST Book Project

In the Go AST Book repository, waBook serves as the bridge between technical content and published documentation:

```mermaid
flowchart LR
    subgraph "Repository_Components"
        subgraph "Content"
            ast["Go AST Documentation (*.md)"]
            code["Code Examples"]
        end
        
        subgraph "waBook_System"
            wabook["wabook Tool"]
            ini["book.ini"]
            make["Makefile"]
        end
        
        subgraph "Output"
            html["HTML Book (book/)"]
            gh_pages["GitHub Pages (chai2010.cn/go-ast-book)"]
        end
    end
    
    ast --> wabook
    code --> wabook
    ini --> wabook
    wabook --> html
    make -->|deploy| gh_pages
    html --> gh_pages
```

Sources: [README.md:3-17]()

## Command Reference

| Command | Purpose | Description |
|---------|---------|-------------|
| `wabook serve` | Local development | Starts a development server for preview |
| `wabook build` | Build book | Generates static HTML files in `book/` directory |
| `make` | Default operation | Equivalent to `wabook serve` |
| `make build` | Build book | Cleans and builds the book |
| `make deploy` | Deploy book | Builds and deploys the book to GitHub Pages |
| `make clean` | Clean output | Removes the `book/` directory |

Sources: [Makefile:10-33](), [README.md:35-36]()

---

# Page: Book Configuration

# Book Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [book.ini](book.ini)

</details>



## Purpose and Scope

This document explains how to configure the Go AST Book using the configuration file. The book configuration defines metadata, build settings, customization options, and other parameters that control how the book is generated and displayed. This page focuses specifically on the structure and usage of the configuration file; for information about the actual build process and deployment, see [Building and Deployment](#3.3).

## Configuration File Overview

The waBook publishing system uses a configuration file named `book.ini` in the root directory of the project to define various aspects of the book. This file follows the INI file format with sections denoted by square brackets.

```mermaid
graph TD
    subgraph "book.ini"
        A["[book]"] --> A1["Basic metadata<br>(title, authors, etc.)"]
        B["[build]"] --> B1["Build directory<br>and options"]
        C["[custom]"] --> C1["Custom content<br>headers and footers"]
        D["[giscus]"] --> D1["Comment system<br>configuration"]
        E["[output.html]"] --> E1["Repository links<br>and settings"]
    end
```

Sources: [book.ini:1-30]()

## Book Metadata Section

The `[book]` section defines basic metadata about the book, including:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `title` | The title of the book | `"Go语言定制指南"` |
| `authors` | List of authors | `["柴树杉", "史斌", "丁尔男"]` |
| `description` | Brief description of the book | `"从Go语法树开始定制自己的语言"` |
| `language` | Primary language of the book | `"zh"` |
| `multilingual` | Whether the book supports multiple languages | `false` |
| `src` | Source directory for the book content | `"."` |

Sources: [book.ini:3-9]()

## Build Configuration

The `[build]` section specifies parameters related to the build process:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `build-dir` | Directory where the generated book will be placed | `"book"` |

This configuration is used by the `wabook build` command to determine where to output the generated HTML files.

Sources: [book.ini:11-12](), [Makefile:13-17]()

## Custom Content Configuration

The `[custom]` section allows for adding custom HTML content to the generated book:

| Parameter | Description |
|-----------|-------------|
| `content_header` | HTML content to be inserted at the beginning of each page |
| `content_footer` | HTML content to be inserted at the end of each page's content |
| `page_footer` | HTML content to be inserted at the bottom of each page |

In this repository, the `content_header` is used to add links to related projects (the Wa language and WaBook tool), and the `page_footer` is used to add copyright information.

Sources: [book.ini:14-17]()

## Comment System Configuration

The `[giscus]` section configures the Giscus comment system, which integrates GitHub Discussions into the book pages:

| Parameter | Description |
|-----------|-------------|
| `enabled` | Enable or disable the comment system |
| `data_repo` | GitHub repository for discussions |
| `data_repo_id` | Repository ID |
| `data_category` | Discussion category |
| `data_category_id` | Category ID |

This allows readers to leave comments and questions on each page of the book.

Sources: [book.ini:19-24]()

## Output Configuration

The `[output.html]` section specifies parameters related to HTML output and GitHub repository links:

| Parameter | Description |
|-----------|-------------|
| `git-repository-url` | URL to the GitHub repository |
| `edit-url-template` | Template for "Edit this page" links |
| `git-repository-icon` | Icon to use for repository links |

These settings enhance the generated book by providing links back to the source repository, allowing readers to contribute edits.

Sources: [book.ini:26-29]()

## Configuration Flow in the Build Process

The following diagram illustrates how the configuration file is used in the build and deployment process:

```mermaid
flowchart TD
    A["book.ini"] -->|"provides settings to"| B["wabook tool"]
    
    B -->|"build command"| C["Static HTML Generation"]
    B -->|"serve command"| D["Development Server"]
    
    C -->|"applies configuration"| E["Generated Book<br>(in book-dir)"]
    D -->|"applies configuration"| F["Live Preview"]
    
    subgraph "Configuration Effects"
        G["[book] section"] -->|"sets"| G1["Book Metadata"]
        H["[custom] section"] -->|"adds"| H1["Custom Headers/Footers"]
        I["[giscus] section"] -->|"enables"| I1["Comment System"]
        J["[output.html] section"] -->|"configures"| J1["GitHub Links"]
    end
    
    E -->|"includes"| G1
    E -->|"includes"| H1
    E -->|"includes"| I1
    E -->|"includes"| J1
```

Sources: [book.ini:1-30](), [Makefile:10-31]()

## Configuration Components and File Relationship

This diagram shows the relationship between the configuration components and the actual files and processes they affect:

```mermaid
graph TD
    subgraph "Configuration" 
        A["book.ini"]
    end
    
    subgraph "Build System"
        B["Makefile"]
        C["wabook tool"]
    end
    
    subgraph "Output Files"
        D["HTML Files"]
        E["CSS Styling"]
        F["JavaScript"]
    end
    
    A -->|"configures"| C
    B -->|"invokes"| C
    C -->|"generates"| D
    C -->|"includes"| E
    C -->|"includes"| F
    
    A1["[book] section"] -->|"affects"| A
    A2["[build] section"] -->|"affects"| A
    A3["[custom] section"] -->|"affects"| A
    A4["[giscus] section"] -->|"affects"| A
    A5["[output.html] section"] -->|"affects"| A
```

Sources: [book.ini:1-30](), [Makefile:1-35]()

## Using the Configuration with waBook Commands

The configuration in `book.ini` is automatically loaded when you run waBook commands through the Makefile:

| Command | Description | Configuration Used |
|---------|-------------|-------------------|
| `make` | Runs `wabook serve` for local development | All sections |
| `make build` | Runs `wabook build` to generate static files | All sections, especially `[build]` |
| `make deploy` | Builds and deploys to GitHub Pages | All sections |
| `make clean` | Removes the build directory | `[build]` section for directory name |

Sources: [Makefile:10-34]()

## Customization Example

If you want to modify the book configuration, you would edit the `book.ini` file. For example, to change the title and authors:

```ini
[book]
title = "New Book Title"
authors = ["Author 1", "Author 2"]
```

Or to modify the build directory:

```ini
[build]
build-dir = "custom-output-directory"
```

These changes would then be applied when you run the build or serve commands.

Sources: [book.ini:3-12]()

## Conclusion

The book configuration system provides a flexible way to customize the appearance, behavior, and metadata of the Go AST Book. By modifying the `book.ini` file, you can control various aspects of the generated book without changing the underlying content or build system. This configuration integrates with the waBook tool to generate a polished, navigable book from the repository's Markdown content.

---

# Page: Styling and Customization

# Styling and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [style.css](style.css)

</details>



## Purpose and Scope

This document describes the styling and customization options available in the waBook publishing system used by the Go AST Book repository. It covers the CSS styling framework, responsive design considerations, and layout customization possibilities. For information about configuring the book structure and content, see [Book Configuration](#3.1). For details on building and deploying the styled output, see [Building and Deployment](#3.3).

## Overview of the Styling System

The waBook publishing system uses a CSS-based styling approach to control the appearance and layout of the generated book content. The styling system is responsible for creating a responsive, readable interface for navigating and reading the Go AST documentation.

```mermaid
flowchart TD
    A["Markdown Content"]
    B["wabook Tool"]
    C["style.css"]
    D["Static HTML Output"]
    E["Final Published Book"]
    
    A -->|"processed by"| B
    C -->|"applied to"| D
    B -->|"generates"| D
    D -->|"becomes"| E
```

Sources: [style.css]()

## CSS Structure and Organization

The CSS styling in the waBook system is organized around several key components that control different aspects of the book's appearance.

```mermaid
flowchart TD
    A["style.css"]
    B["Responsive Design Rules"]
    C["Layout Structure"]
    D["Navigation Elements"]
    E["Typography"]
    F["Page Components"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    D --> D1["Side Table of Contents"]
    D --> D2["Page Table of Contents"]
    
    F --> F1["Page Footer"]
```

Sources: [style.css]()

### Responsive Design

The waBook system implements responsive design principles to ensure the book is readable on different device sizes. The stylesheet uses media queries to adapt the layout based on screen width.

For smaller screens (width less than 1080px):
- The side table of contents is hidden to maximize reading space

For larger screens (width 1080px and above):
- The main content is displayed with padding to accommodate the side navigation
- A fixed side table of contents is displayed for easier navigation

Sources: [style.css:1-46]()

### Layout Components

#### Main Content Area

The main content area is structured to provide adequate reading space while accommodating navigation elements on larger screens. On screens wider than 1080px, the main content has a right padding of 170px to make room for the side table of contents.

Sources: [style.css:7-11]()

#### Side Table of Contents (sidetoc)

The side table of contents provides navigation for the current page. On larger screens, it's positioned absolutely to the right of the main content.

Key characteristics:
- Fixed position for scrollable navigation
- Width of 200px
- Height calculated relative to the menu bar height
- Styled links with hover and active states
- Vertical scrolling for longer tables of contents

Sources: [style.css:12-46]()

### Navigation Elements

#### Page Table of Contents (pagetoc)

The page table of contents is a critical navigation component that shows the structure of the current page. Its styling features:

- Fixed position for maintaining visibility during scrolling
- Border styling to visually separate navigation items
- Distinct styling for active and hover states
- Appropriate font sizing and padding for readability

Sources: [style.css:19-45]()

### Page Components

#### Footer

The page footer is styled to provide a visual separation from the main content while maintaining a clean, minimal appearance:

- Top margin of 50px to separate from content
- Border top of 1px to create visual distinction
- Padding of 10px for appropriate spacing
- Gray text color for secondary information

Sources: [style.css:48-54]()

## Customizing the Book Appearance

### Modifying the CSS

To customize the appearance of the waBook, you can modify the `style.css` file. Here are the main areas you might want to customize:

| Component | CSS Selector | Properties to Modify | File Location |
|-----------|--------------|----------------------|---------------|
| Responsive breakpoints | `@media only screen and (max-width:1079px)` | Media query breakpoint | [style.css:1-5]() |
| Main content layout | `main` | Padding, positioning | [style.css:8-11]() |
| Side TOC positioning | `.sidetoc` | Position, width, margins | [style.css:12-18]() |
| Page TOC appearance | `.pagetoc` | Width, height, overflow behavior | [style.css:19-25]() |
| TOC link styling | `.pagetoc a` | Colors, padding, borders | [style.css:26-36]() |
| TOC active state | `.pagetoc a.active` | Background, colors | [style.css:37-41]() |
| Footer styling | `.page-footer` | Margins, borders, colors | [style.css:48-54]() |

Sources: [style.css]()

### CSS Variables

The styling system appears to use CSS variables (custom properties) for consistent theming across the book. These variables are referenced with the `var()` function in the CSS, for example:

- `var(--menu-bar-height)` - Controls menu bar dimensions
- `var(--content-max-width)` - Controls the maximum width of content
- `var(--sidebar-bg)` - Controls sidebar background color
- `var(--fg)` - Controls foreground text color
- `var(--sidebar-fg)` - Controls sidebar foreground color

To modify these variables, you would need to define or override them in the CSS.

Sources: [style.css:22-45]()

## Integration with Build Process

```mermaid
flowchart TD
    A["style.css"]
    B["Markdown Content"]
    C["wabook Tool"]
    D["build Command"]
    E["Static HTML Output"]
    F["GitHub Pages"]
    
    A -->|"applied during build"| D
    B -->|"input to"| C
    C -->|"processes with"| D
    D -->|"generates"| E
    E -->|"deployed to"| F
```

The styling customizations are integrated into the build process for the waBook. The `style.css` file is applied during the build phase when converting the Markdown content to HTML output.

To incorporate styling changes into the published book:

1. Modify the `style.css` file with your customizations
2. Run the build process using the wabook tool
3. The styling changes will be reflected in the generated HTML output
4. When deployed, these changes will appear in the published book

Sources: [style.css]()

## Mobile vs. Desktop View Differences

One of the key aspects of the styling system is handling different viewport sizes. The following diagram illustrates how the layout changes between mobile and desktop views:

```mermaid
flowchart LR
    subgraph "Desktop View (≥1080px)"
        A1["Main Content"] --- B1["Side TOC"]
    end
    
    subgraph "Mobile View (<1080px)"
        A2["Main Content (Full Width)"]
        C2["No Side TOC"]
    end
```

On desktop, the main content area coexists with a side table of contents, while on mobile devices the side table of contents is hidden to maximize the available reading space.

Sources: [style.css:1-46]()

## Relationship to Other System Components

The styling and customization system is one component of the larger waBook publishing framework. It interacts with other components as shown in this diagram:

```mermaid
flowchart TD
    A["Markdown Files"] --> B["wabook Tool"]
    C["book.ini Configuration"] --> B
    D["style.css"] --> B
    
    B --> E["Static HTML Output"]
    
    subgraph "Build Process"
        B
        E
    end
    
    subgraph "Styling System"
        D
        F["CSS Variables"]
        G["Responsive Rules"]
        
        D --> F
        D --> G
    end
    
    E --> H["GitHub Pages"]
```

The styling system provides the visual appearance layer that is applied to the content defined in Markdown files and structured according to the book.ini configuration.

Sources: [style.css]()

## Summary

The styling and customization system for the waBook publishing framework provides a flexible way to control the appearance and layout of the Go AST Book. By modifying the CSS, you can adjust the responsive behavior, change colors and typography, and alter the layout of navigation elements to better suit your needs.

The primary file for customization is `style.css`, which includes media queries for responsive design, styling for navigation components, and layout rules for the main content area. The system uses CSS variables to maintain consistent theming across different components of the book.

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.nojekyll](.nojekyll)
- [Makefile](Makefile)
- [book.ini](book.ini)

</details>



This document explains the process of building and deploying the Go AST Book using the waBook publishing system. It covers how to configure, build, and deploy the book content to GitHub Pages. For information about book configuration options, see [Book Configuration](#3.1). For styling and customization details, see [Styling and Customization](#3.2).

## Build and Deployment Overview

The Go AST Book uses the waBook tool to transform Markdown content into a navigable HTML book structure. The building and deployment processes are automated through a Makefile, allowing for simple commands to serve the content locally, build static HTML files, and deploy to GitHub Pages.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Source Files"
        A["Markdown Files"]
        B["book.ini"]
        C["Makefile"]
    end

    subgraph "Build Process"
        D["wabook CLI"]
        E["Static HTML Output"]
    end

    subgraph "Deployment Process"
        F["Git Repository"]
        G["GitHub Pages"]
    end

    A --> D
    B --> D
    C --> D
    C --> F
    D --> E
    E --> F
    F --> G

    classDef default font-family:sans-serif
```

Sources: [Makefile:10-31](), [book.ini:1-30]()

## Configuration for Building

Before building or deploying the book, you need to configure it using the `book.ini` file. This file contains essential settings that control how the book is built and displayed.

### Key Configuration Components

```mermaid
flowchart LR
    subgraph "book.ini"
        A["[book] Section"]
        B["[build] Section"]
        C["[output.html] Section"]
        D["[custom] Section"]
        E["[giscus] Section"]
    end

    A --> F["Title, Authors, Description"]
    B --> G["Build Directory"]
    C --> H["GitHub Repository Links"]
    D --> I["Custom Headers/Footers"]
    E --> J["Comment System Config"]

    classDef default font-family:sans-serif
```

Sources: [book.ini:3-29]()

### Important Configuration Settings

| Section | Setting | Purpose | Example |
|---------|---------|---------|---------|
| book | title | Defines the book title | "Go语言定制指南" |
| book | authors | List of book authors | ["柴树杉", "史斌", "丁尔男"] |
| book | language | Sets the book language | "zh" |
| build | build-dir | Directory for output files | "book" |
| output.html | git-repository-url | Links to source repo | "https://github.com/chai2010/go-ast-book" |
| custom | content_header | HTML added at top of content | Custom navigation links |
| giscus | data_repo | Repository for comments | "chai2010/go-ast-book" |

Sources: [book.ini:3-29]()

## Build Process

The build process converts Markdown files into a static HTML website structure. There are two primary build modes: development (serve) and production (build).

### Development Build

For local development and preview, the waBook tool provides a serve command that builds the book and starts a local web server:

```
wabook serve
```

This command is the default action when running `make` without arguments. It allows you to preview changes in real-time as you edit the Markdown files.

### Production Build

To generate static HTML files for deployment, use:

```
make build
```

This command:
1. Removes any existing "book" directory
2. Runs `wabook build` to generate HTML files
3. Cleans up git-related files from the output directory

Sources: [Makefile:10-17]()

## Deployment Process

The Go AST Book is deployed to GitHub Pages, making it publicly accessible on the web. The deployment process is automated through the Makefile.

### Deployment Flow

```mermaid
flowchart TD
    A["make deploy"] --> B["Clean existing output"]
    B --> C["Build static HTML files"]
    C --> D["Remove unnecessary files"]
    D --> E["Initialize Git repository in book/"]
    E --> F["Add and commit files"]
    F --> G["Create gh-pages branch"]
    G --> H["Add remote origin"]
    H --> I["Force push to gh-pages branch"]

    classDef default font-family:sans-serif
```

Sources: [Makefile:19-31]()

### Deployment Command

To deploy the book to GitHub Pages, use:

```
make deploy
```

This executes the following steps:
1. Cleans any existing output
2. Builds the book with `wabook build`
3. Removes unneeded files (`.gitignore`, `.git`, `examples`)
4. Initializes a new git repository in the `book` directory
5. Adds and commits all files
6. Creates/switches to the `gh-pages` branch
7. Sets the remote to the GitHub repository
8. Force pushes to the `gh-pages` branch

Sources: [Makefile:19-31]()

## GitHub Pages Configuration

The repository is configured to serve the book from the `gh-pages` branch, with some special considerations:

### GitHub Pages Setup

```mermaid
flowchart LR
    subgraph "Repository Structure"
        A["master branch"] 
        B["gh-pages branch"]
    end

    subgraph "File Purpose"
        C[".nojekyll"]
        D["HTML/CSS/JS Files"]
    end

    A -- "Deployment Process" --> B
    B -- "Contains" --> C
    B -- "Contains" --> D
    C -- "Prevents Jekyll Processing" --> E["Raw HTML Serving"]
    D -- "Served as" --> F["Static Website"]

    classDef default font-family:sans-serif
```

Sources: [.nojekyll:1](), [Makefile:26-31]()

The `.nojekyll` file is essential as it tells GitHub Pages not to process the files with Jekyll, ensuring the HTML files are served exactly as built by waBook.

## Clean-up Process

The repository provides a command to clean up any build artifacts:

```
make clean
```

This removes the `book` directory and all its contents, ensuring a clean slate for future builds.

Sources: [Makefile:33-34]()

## Integration with GitHub Workflows

The repository includes templates for issues and pull requests, which help maintain consistency in contributions:

- Issue template: For reporting problems with specific chapters
- Pull request template: For describing what problem is being solved

These templates facilitate the maintenance and improvement of the book content through community contributions.

Sources: [.github/ISSUE_TEMPLATE.md:1-2](), [.github/PULL_REQUEST_TEMPLATE.md:1-2]()

## Common Issues and Troubleshooting

When building or deploying the book, you might encounter these common issues:

1. **Permission errors when pushing to GitHub**: Ensure you have proper SSH keys set up for GitHub authentication
2. **Missing wabook tool**: Install the waBook tool following the instructions at https://github.com/wa-lang/wabook
3. **Build errors**: Check that all Markdown files are properly formatted and don't contain syntax errors
4. **Deployment not updating**: Verify that the force push to gh-pages succeeded and check GitHub repository settings to ensure Pages is configured to use the gh-pages branch

---

# Page: Parser Generation

# Parser Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix/a-goyacc/calc.y](appendix/a-goyacc/calc.y)
- [appendix/a-goyacc/examples/calculator/Makefile](appendix/a-goyacc/examples/calculator/Makefile)
- [appendix/a-goyacc/examples/calculator/calc.l](appendix/a-goyacc/examples/calculator/calc.l)
- [appendix/b-antlr4/Calc.g4](appendix/b-antlr4/Calc.g4)
- [appendix/b-antlr4/Makefile](appendix/b-antlr4/Makefile)
- [appendix/b-antlr4/calc/Calc.interp](appendix/b-antlr4/calc/Calc.interp)
- [appendix/b-antlr4/calc/Calc.tokens](appendix/b-antlr4/calc/Calc.tokens)
- [appendix/b-antlr4/calc/CalcLexer.interp](appendix/b-antlr4/calc/CalcLexer.interp)
- [appendix/b-antlr4/calc/CalcLexer.tokens](appendix/b-antlr4/calc/CalcLexer.tokens)

</details>



This document provides an overview of parser generation tools included in the appendices of the Go AST Book. While the main content of the book focuses on Go's built-in AST handling (covered in section [Go Syntax Tree System](#2)), this section examines alternative approaches to parsing through dedicated parser generator tools: goyacc and ANTLR4.

## Introduction to Parser Generation

Parser generation is the automated creation of parser code from formal grammar specifications. Rather than manually writing parsing logic, developers define the language grammar in a specialized format, and a parser generator tool converts this specification into executable code that can transform source text into structured data.

```mermaid
flowchart LR
    A["Grammar Definition"] --> B["Parser Generator"]
    B --> C["Generated Code"]
    D["Source Code"] --> E["Lexical Analysis"]
    C --> E
    E --> F["Syntax Analysis"]
    F --> G["Abstract Syntax Tree"]
```

Sources: 

## The Parser Generation Process

The typical parser generation workflow consists of these steps:

1. **Grammar Definition**: Specifying the language syntax in a formal notation
2. **Code Generation**: Running the generator tool to produce lexer/parser code
3. **Integration**: Combining the generated code with application logic
4. **Execution**: Using the generated parser to process input text

This approach has several advantages over manual parser implementation:
- Reduced development time
- Clearer separation of grammar and processing logic
- Use of established parsing algorithms

## goyacc: Go Implementation of Yacc

goyacc is Go's implementation of the classic Yacc (Yet Another Compiler Compiler) parser generator. It generates LALR(1) parsers from grammar specifications.

### Structure of a goyacc Grammar File

A goyacc grammar file (typically with a `.y` extension) consists of three sections separated by `%%`:

```mermaid
flowchart TD
    A["goyacc Grammar File (.y)"] --> B["Preamble (%{ ... %})" ]
    A --> C["Declarations"]
    A --> D["Grammar Rules"]
    
    B --> B1["Go code for imports"]
    B --> B2["Package declaration"]
    B --> B3["Helper functions/variables"]
    
    C --> C1["%union type definition"]
    C --> C2["%token declarations"]
    C --> C3["%type declarations"]
    
    D --> D1["Production rules"]
    D --> D2["Semantic actions in { }"]
```

Sources: [appendix/a-goyacc/calc.y:1-15]()

### Calculator Example with goyacc

The repository includes a calculator implementation using goyacc in the `appendix/a-goyacc` directory. The grammar file `calc.y` defines:

1. **Tokens**: Including numbers, identifiers, operators, and delimiters
2. **Types**: Specifying non-terminal types in the grammar
3. **Rules**: Defining the grammar production rules
4. **Actions**: Go code to execute when rules are matched

Here's an excerpt showing token and type declarations:

```mermaid
flowchart TD
    A["calc.y Grammar Structure"] --> B["Tokens"]
    A --> C["Types"]
    A --> D["Rules"]
    
    B --> B1["NUMBER (numeric value)"]
    B --> B2["ID (variable identifier)"]
    B --> B3["ADD, SUB, MUL, DIV, ABS"]
    B --> B4["LPAREN, RPAREN, ASSIGN"]
    B --> B5["EOL (end of line)"]
    
    C --> C1["exp (expression)"]
    C --> C2["factor"]
    C --> C3["term"]
    
    D --> D1["calclist (program)"]
    D --> D2["exp (expressions)"]
    D --> D3["factor (term groupings)"]
    D --> D4["term (basic elements)"]
```

Sources: [appendix/a-goyacc/calc.y:17-28]()

#### Grammar Rules and Precedence

The grammar enforces operator precedence through its hierarchical structure:

```mermaid
flowchart TD
    A["Expression Hierarchy"] --> B["exp"]
    B --> B1["factor"]
    B --> B2["exp ADD factor"]
    B --> B3["exp SUB factor"]
    
    A --> C["factor"]
    C --> C1["term"]
    C --> C2["factor MUL term"]
    C --> C3["factor DIV term"]
    
    A --> D["term"]
    D --> D1["NUMBER"]
    D --> D2["ID (variable)"]
    D --> D3["ABS term"]
    D --> D4["LPAREN exp RPAREN"]
```

Sources: [appendix/a-goyacc/calc.y:44-61]()

This structure naturally implements the correct precedence where:
- Parenthesized expressions have highest precedence
- Multiplication and division have higher precedence than addition and subtraction

#### Building the goyacc Example

The Makefile shows how to build the calculator:

```mermaid
flowchart LR
    A["calc.y"] --> B["goyacc -o calc.y.go -p calc"]
    C["calc.l"] --> D["flex"]
    B --> E["calc.y.go"]
    D --> F["calc.lex.c"]
    E --> G["go build/run"]
    F --> G
```

Sources: [appendix/a-goyacc/examples/calculator/Makefile:5-16]()

The build process involves:
1. Running goyacc to generate the parser from the grammar
2. Running flex to generate the lexer from token definitions
3. Compiling and running the resulting Go code

### Lexical Analysis with flex

The lexical analyzer defined in `calc.l` breaks the input into tokens:

```mermaid
flowchart TD
    A["calc.l Lexer Rules"] --> B["Patterns"]
    A --> C["Actions"]
    
    B --> B1["[_a-zA-Z]+ (identifiers)"]
    B --> B2["[0-9]+ (numbers)"]
    B --> B3["Operators: +, -, *, /, |"]
    B --> B4["Parentheses and ="]
    B --> B5["Whitespace and EOL"]
    
    C --> C1["return TOKEN_TYPE"]
```

Sources: [appendix/a-goyacc/examples/calculator/calc.l:13-28]()

## ANTLR4: A Modern Parser Generator

ANTLR4 (ANother Tool for Language Recognition) is a more modern parser generator that creates LL(*) parsers. It supports multiple target languages, including Go.

### ANTLR4 Grammar Structure

An ANTLR4 grammar file (with `.g4` extension) combines lexer and parser rules in a single file:

```mermaid
flowchart TD
    A["ANTLR4 Grammar File (.g4)"] --> B["Grammar Declaration"]
    A --> C["Lexer Rules (uppercase)"]
    A --> D["Parser Rules (lowercase)"]
    
    C --> C1["Token definitions"]
    C --> C2["Skip rules"]
    
    D --> D1["Production rules"]
    D --> D2["Labeled alternatives (#name)"]
```

Sources: [appendix/b-antlr4/Calc.g4:1-19]()

### Calculator Example with ANTLR4

The repository includes a calculator implementation using ANTLR4 in the `appendix/b-antlr4` directory. The grammar file `Calc.g4` defines:

1. **Lexer Rules**: Token definitions for operators, numbers, and whitespace
2. **Parser Rules**: Grammar rules for expressions with labeled alternatives

```mermaid
flowchart TD
    A["Calc.g4 Grammar"] --> B["Lexer Rules"]
    A --> C["Parser Rules"]
    
    B --> B1["MUL: '*'"]
    B --> B2["DIV: '/'"]
    B --> B3["ADD: '+'"]
    B --> B4["SUB: '-'"]
    B --> B5["NUMBER: [0-9]+"]
    B --> B6["WHITESPACE: [ \r\n\t]+ -> skip"]
    
    C --> C1["start: expression EOF"]
    C --> C2["expression"]
    C2 --> C2a["expression ('*'|'/') expression #MulDiv"]
    C2 --> C2b["expression ('+'|'-') expression #AddSub"]
    C2 --> C2c["NUMBER #Number"]
```

Sources: [appendix/b-antlr4/Calc.g4:4-19]()

#### Building the ANTLR4 Example

The Makefile shows how to generate Go code from the ANTLR4 grammar:

```mermaid
flowchart LR
    A["Calc.g4"] --> B["antlr4 -Dlanguage=Go -visitor"]
    B --> C["Generated Files"]
    C --> C1["CalcLexer.go"]
    C --> C2["CalcParser.go"]
    C --> C3["CalcVisitor.go"]
    C --> C4["Support files"]
```

Sources: [appendix/b-antlr4/Makefile:1-5]()

The build process involves:
1. Running ANTLR4 with Go as the target language
2. Generating visitor code for traversing the parse tree
3. Outputting the code to the `calc` directory

## Comparison: goyacc vs ANTLR4

Both tools serve the same general purpose but offer different approaches and features:

| Feature | goyacc | ANTLR4 |
|---------|--------|--------|
| Parser Type | LALR(1) | LL(*) with lookahead |
| Grammar Specification | Separate lexer/parser files | Combined in single file |
| Action Code | Embedded in grammar | Visitor/Listener pattern |
| Error Handling | Basic | Advanced with recovery |
| Target Languages | Go only | Multiple (including Go) |
| Learning Curve | Steeper (traditional) | More accessible (modern) |
| Grammar Style | Bottom-up | Top-down |

Sources: [appendix/a-goyacc/calc.y](), [appendix/b-antlr4/Calc.g4]()

## When to Use Each Tool

### goyacc
- When compatibility with existing Yacc/Bison grammars is important
- For traditional bottom-up parsing applications
- When tight integration with Go is required
- For developers familiar with traditional compiler construction techniques

### ANTLR4
- For new grammar development
- When sophisticated error recovery is important
- When you need to target multiple languages
- When you prefer the visitor/listener pattern for tree traversal
- For more complex language parsing needs

## Relationship to Go's AST System

While these parser generators create their own syntax representations, the principles they demonstrate align with Go's built-in AST system:

1. **Lexical Analysis**: Breaking input into tokens (similar to Go's `scanner` package)
2. **Syntax Analysis**: Building a structured representation (similar to Go's `parser` package)
3. **Tree Traversal**: Processing the resulting structure (similar to AST visitors in Go)

Understanding these parser generators provides valuable context for working with Go's native AST packages discussed in the main sections of this book.

Sources: 

## Conclusion

Parser generators like goyacc and ANTLR4 provide powerful tools for creating parsers from grammar specifications. The examples in the appendices demonstrate how these tools can be used to implement parsers for simple languages like calculators, illustrating the fundamental concepts of parsing that apply to more complex languages including Go itself.

These tools offer different approaches to the same problem, with goyacc representing a traditional LALR parsing approach and ANTLR4 offering a more modern LL(*) parsing system. The choice between them depends on specific project requirements and developer preferences.

Sources: [appendix/a-goyacc/calc.y](), [appendix/b-antlr4/Calc.g4]()