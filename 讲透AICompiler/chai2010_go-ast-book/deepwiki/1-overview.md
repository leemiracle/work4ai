<!-- source: DeepWiki mcp.deepwiki.com · repo chai2010/go-ast-book · page 1 Overview · fetched 2026-11-17 -->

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

