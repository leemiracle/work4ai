<!-- source: DeepWiki mcp.deepwiki.com · repo sdiehl/write-you-a-haskell · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [000_introduction.md](000_introduction.md)
- [img/titles/extended_parser.png](img/titles/extended_parser.png)
- [index.md](index.md)
- [js/nav.js](js/nav.js)

</details>



## Purpose and Scope

This document provides a high-level overview of the Write You a Haskell repository, which contains a comprehensive tutorial for building a modern functional compiler from first principles. The repository includes both educational content and complete working implementations of functional programming language compilers.

The material covers the construction of multiple language implementations: a basic calculator language, a Poly language with Hindley-Milner type inference, ProtoHaskell with advanced features, and ultimately a Fun language that implements a substantial subset of Haskell 2010.

For specific implementation details of the compiler pipeline, see [Compiler Pipeline Overview](#4.1). For information about the theoretical foundations, see [Theoretical Foundations](#3).

## Repository Architecture

The repository is structured as both a tutorial system and a collection of working compiler implementations:

### Repository Structure

```mermaid
graph TD
    subgraph "Documentation System"
        A["index.md"] --> B["000_introduction.md"]
        A --> C["001_basics.md"]
        A --> D["002_parsers.md"]
        A --> E["003_lambda_calculus.md"]
        B --> F["Makefile"]
        F --> G["template.html"]
        F --> H["template.latex"]
    end
    
    subgraph "Implementation Directories"
        I["chapter3/calc/"] --> J["Main.hs"]
        I --> K["Lexer.x"]
        I --> L["Parser.y"]
        
        M["chapter7/poly/"] --> N["Infer.hs"]
        M --> O["Type.hs"]
        M --> P["Env.hs"]
        
        Q["chapter26/llvm/"] --> R["Codegen.hs"]
        Q --> S["JIT.hs"]
        Q --> T["Emit.hs"]
    end
    
    subgraph "Build Artifacts"
        U["WYAH.pdf"]
        V["tutorial.html"]
        W["*.html files"]
    end
    
    F --> U
    F --> V
    F --> W
    
    style A fill:#f9f9f9
    style I fill:#e8f5e8
    style M fill:#e8f5e8
    style Q fill:#e8f5e8
```

Sources: [index.md:1-105](), [000_introduction.md:1-421]()

### Tutorial Progression and Implementation Mapping

```mermaid
graph LR
    subgraph "Theoretical Chapters"
        A["003_lambda_calculus.md"]
        B["002_parsers.md"]
        C["004_type_systems.md"]
        D["006_hindley_milner.md"]
    end
    
    subgraph "Implementation Chapters"
        E["chapter3/calc/"]
        F["chapter7/poly/"]
        G["ProtoHaskell Implementation"]
        H["chapter26/llvm/"]
    end
    
    subgraph "Core Modules"
        I["Frontend.Expr"]
        J["Core.Expr"]
        K["Infer.hs"]
        L["Codegen.hs"]
        M["STG.Expr"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> F
    
    E --> I
    F --> K
    G --> J
    G --> M
    H --> L
    
    style A fill:#fff3e0
    style E fill:#e8f5e8
    style I fill:#e1f5fe
```

Sources: [index.md:60-87](), [000_introduction.md:219-242]()

## Compiler Pipeline Architecture

The repository implements a multi-stage compiler pipeline that transforms source code through several intermediate representations:

### ProtoHaskell Compiler Pipeline

```mermaid
graph TD
    A["Source Code"] --> B["Lexer.x<br/>Alex Generated"]
    B --> C["Parser.y<br/>Happy Generated"] 
    C --> D["Frontend.Expr<br/>Frontend AST"]
    
    D --> E["Renamer<br/>Variable Resolution"]
    E --> F["Desugar<br/>Pattern Match Compilation"]
    F --> G["Infer.hs<br/>Type Inference"]
    G --> H["Core.Expr<br/>Core Language"]
    
    H --> I["CoreEval.ExprP<br/>PHOAS Transform"]
    I --> J["Direct Evaluation"]
    
    H --> K["STG.Expr<br/>STG Machine"]
    K --> L["Codegen.hs<br/>LLVM Backend"]
    L --> M["Native Binary"]
    
    subgraph "Type System Components"
        N["Type.hs<br/>Type Definitions"]
        O["Env.hs<br/>Type Environment"]
        P["Unify.hs<br/>Constraint Solver"]
    end
    
    G --> N
    G --> O
    G --> P
    
    style D fill:#f9f9f9
    style H fill:#fff3e0
    style J fill:#e8f5e8
    style M fill:#c8e6c9
```

Sources: [000_introduction.md:219-242](), [000_introduction.md:276-354]()

## Key Implementation Components

### Language Implementations by Complexity

| Implementation | Directory | Key Modules | Features |
|----------------|-----------|-------------|----------|
| Calculator | `chapter3/calc/` | `Main.hs`, `Lexer.x`, `Parser.y` | Basic arithmetic, parsing |
| Poly Language | `chapter7/poly/` | `Infer.hs`, `Type.hs`, `Env.hs` | Let polymorphism, HM inference |
| ProtoHaskell | Multiple chapters | `Frontend.Expr`, `Core.Expr`, `Infer.hs` | Advanced features, desugaring |
| Fun Language | Advanced chapters | `STG.Expr`, `Codegen.hs`, `Runtime` | Full Haskell subset |

### Core Module Relationships

```mermaid
graph TB
    subgraph "Frontend Processing"
        A["Lexer.x"]
        B["Parser.y"] 
        C["Frontend.Expr"]
    end
    
    subgraph "Semantic Analysis"
        D["Infer.hs"]
        E["Type.hs"]
        F["Env.hs"]
        G["Unify.hs"]
    end
    
    subgraph "Core Language"
        H["Core.Expr"]
        I["CoreEval.ExprP"]
        J["Pretty.hs"]
    end
    
    subgraph "Backend Generation"
        K["STG.Expr"]
        L["Codegen.hs"]
        M["JIT.hs"]
        N["Emit.hs"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    H --> I
    H --> J
    H --> K
    K --> L
    L --> M
    L --> N
    
    style C fill:#f9f9f9
    style H fill:#fff3e0
    style K fill:#e8f5e8
```

Sources: [000_introduction.md:244-418](), [index.md:60-87]()

## Documentation and Build System

The repository includes a sophisticated documentation generation system that produces multiple output formats:

### Build Pipeline

```mermaid
graph LR
    subgraph "Source Content"
        A["*.md files"]
        B["chapter*/"]
        C["img/"]
        D["template.html"]
        E["template.latex"]
    end
    
    subgraph "Build Tools"
        F["Makefile"]
        G["pandoc"]
        H["stack build"]
        I["deploy.sh"]
    end
    
    subgraph "Output Formats"
        J["WYAH.pdf"]
        K["tutorial.html"]
        L["Individual *.html"]
        M["WYAH.epub"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    F --> H
    
    G --> J
    G --> K
    G --> L
    G --> M
    
    I --> N["Published Site"]
    J --> I
    K --> I
    L --> I
    
    style F fill:#e1f5fe
    style G fill:#fff3e0
    style N fill:#e8f5e8
```

Sources: [000_introduction.md:1-105](), [js/nav.js:1-132]()

## Learning Path and Dependencies

The repository is designed as a progressive learning experience where each chapter builds upon previous concepts:

### Chapter Dependencies

```mermaid
graph TD
    A["000_introduction.md<br/>Compiler Principles"] --> B["003_lambda_calculus.md<br/>Theoretical Foundation"]
    A --> C["002_parsers.md<br/>Parser Combinators"]
    
    B --> D["004_type_systems.md<br/>Static Typing"]
    C --> D
    
    D --> E["005_evaluation.md<br/>Evaluation Strategies"]
    E --> F["006_hindley_milner.md<br/>Type Inference"]
    
    F --> G["007_path.md<br/>ProtoHaskell Design"]
    G --> H["008_extended_parser.md<br/>Alex/Happy Tools"]
    H --> I["009_datatypes.md<br/>ADTs"]
    
    I --> J["Core Language Implementation"]
    J --> K["STG Machine"]
    K --> L["Code Generation"]
    
    subgraph "Working Examples"
        M["chapter3/calc/Main.hs"]
        N["chapter7/poly/Infer.hs"]
        O["chapter26/llvm/Codegen.hs"]
    end
    
    C -.-> M
    F -.-> N
    L -.-> O
    
    style A fill:#e1f5fe
    style G fill:#fff3e0
    style J fill:#e8f5e8
    style L fill:#c8e6c9
```

Sources: [index.md:60-87](), [000_introduction.md:101-208]()

The repository serves as both an educational resource and a practical reference implementation, providing readers with a complete path from theoretical foundations to working compiler implementations.

---

