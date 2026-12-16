# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [010_renamer.md](010_renamer.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [img/cover-kindle.jpg](img/cover-kindle.jpg)
- [stack.yaml](stack.yaml)
- [template.html](template.html)
- [write-you-a-haskell.cabal](write-you-a-haskell.cabal)

</details>



This document explains how to set up, build, and use the Write You a Haskell tutorial repository. It covers installation of dependencies, building documentation in various formats, working with the code examples, and navigating the tutorial structure.

For information about the overall project structure and goals, see [Overview](#1). For details about the theoretical foundations covered in the tutorial, see [Theoretical Foundations](#3).

## Repository Overview

The Write You a Haskell repository is a comprehensive tutorial for building a modern functional compiler from first principles. It combines educational content with a complete working implementation of a Haskell-like compiler called ProtoHaskell.

### Repository Structure

```mermaid
graph TD
    subgraph "Source Content"
        A["Markdown Chapters<br/>000_introduction.md<br/>001_basics.md<br/>002_parsers.md<br/>etc."]
        B["Code Examples<br/>chapter*/"]
        C["Images & Assets<br/>img/"]
        D["Templates<br/>template.html<br/>template.latex"]
    end
    
    subgraph "Build System"
        E["Makefile<br/>Build Orchestration"]
        F["Stack Configuration<br/>stack.yaml<br/>write-you-a-haskell.cabal"]
        G["Pandoc Filter<br/>includes.hs"]
    end
    
    subgraph "Output Formats"
        H["HTML Files<br/>*.html"]
        I["Combined PDF<br/>WYAH.pdf"]
        J["EPUB<br/>WYAH.epub"]
        K["Tutorial Index<br/>tutorial.html"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
    E --> K
```

Sources: [README.md:1-120](), [Makefile:1-56](), [stack.yaml:1-7](), [write-you-a-haskell.cabal:1-22]()

## Prerequisites

### Required Dependencies

The following tools must be installed before building the project:

| Tool | Purpose | Installation |
|------|---------|-------------|
| `stack` or `cabal` | Haskell build system | [Install Stack](https://docs.haskellstack.org/en/stable/README/) |
| `pandoc` | Document converter | Installed via cabal dependencies |
| `alex` | Lexer generator | Installed via build-tools |
| `happy` | Parser generator | Installed via build-tools |

### Optional Dependencies (for PDF generation)

For PDF output, LaTeX packages are required:

```bash
sudo apt-get install texlive-xetex texlive-latex-extra
sudo apt-get install xzdec
sudo tlmgr install zapfding
```

Sources: [README.md:74-82](), [write-you-a-haskell.cabal:20-21]()

## Building the Documentation

### Build System Architecture

```mermaid
graph LR
    subgraph "Input Sources"
        A["SRC Variable<br/>000_introduction.md<br/>001_basics.md<br/>002_parsers.md<br/>003_lambda_calculus.md<br/>etc."]
        B["FILTER<br/>includes.hs"]
        C["TEMPLATE_HTML<br/>template.html"]
        D["TEMPLATE_TEX<br/>template.latex"]
    end
    
    subgraph "Build Process"
        E["PANDOC<br/>pandoc executable"]
        F["FLAGS<br/>--standalone --toc --mathjax"]
        G["MATHJAX<br/>MathJax CDN URL"]
    end
    
    subgraph "Output Targets"
        H["HTML<br/>%.html rule"]
        I["PDF<br/>pdf target"]
        J["EPUB<br/>epub target"]
        K["INDEX<br/>tutorial.html"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    E --> H
    E --> I
    E --> J
    E --> K
```

Sources: [Makefile:1-53]()

### Using Stack (Recommended)

To build all HTML documentation:

```bash
stack exec make
```

To generate PDF output:

```bash
stack exec make pdf
```

To generate EPUB output:

```bash
stack exec make epub
```

To build only the main index page:

```bash
stack exec make index
```

### Using Cabal

```bash
cabal sandbox init
cabal install --only-dependencies
cabal exec bash
make
```

Sources: [README.md:68-98]()

## Build System Details

### Makefile Configuration

The `Makefile` defines several key variables and targets:

| Variable | Value | Purpose |
|----------|-------|---------|
| `PANDOC` | `pandoc` | Document converter executable |
| `IFORMAT` | `markdown` | Input format specification |
| `MATHJAX` | MathJax CDN URL | Mathematical notation rendering |
| `FLAGS` | `--standalone --toc --toc-depth=2` | Pandoc conversion flags |
| `FILTER` | `includes.hs` | Custom pandoc filter |
| `SRC` | List of `.md` files | Source chapter files |

### Build Targets

```mermaid
graph TD
    A["make all"] --> B["Build all HTML + top"]
    A --> C["$(OBJ)<br/>Individual HTML files"]
    A --> D["top target<br/>tutorial.html"]
    
    E["make pdf"] --> F["WYAH.pdf<br/>Combined PDF"]
    G["make epub"] --> H["WYAH.epub<br/>EPUB format"]
    I["make clean"] --> J["Remove *.html *.pdf"]
    
    K["%.html rule"] --> L["pandoc with HTML template"]
    M["%.pdf rule"] --> N["pandoc with LaTeX template"]
    O["%.epub rule"] --> P["pandoc with EPUB settings"]
```

Sources: [Makefile:28-55]()

## Available Output Formats

### Online Documentation

The tutorial is available online in multiple formats:

- **HTML**: http://dev.stephendiehl.com/fun/
- **PDF**: http://dev.stephendiehl.com/fun/WYAH.pdf

### Local Build Outputs

When building locally, the following files are generated:

| Format | Files | Description |
|--------|-------|-------------|
| HTML | `*.html` | Individual chapter pages |
| HTML | `tutorial.html` | Combined tutorial index |
| PDF | `WYAH.pdf` | Complete tutorial as PDF |
| EPUB | `WYAH.epub` | E-book format |

Sources: [README.md:23-27]()

## Chapter Structure and Progress

### Completed Chapters

The tutorial currently includes the following completed chapters:

```mermaid
graph TD
    A["Chapter 1<br/>Introduction<br/>000_introduction.html"] --> B["Chapter 2<br/>Haskell Basics<br/>001_basics.html"]
    B --> C["Chapter 3<br/>Parsing<br/>002_parsers.html"]
    C --> D["Chapter 4<br/>Lambda Calculus<br/>003_lambda_calculus.html"]
    D --> E["Chapter 5<br/>Type Systems<br/>004_type_systems.html"]
    E --> F["Chapter 6<br/>Evaluation<br/>005_evaluation.html"]
    F --> G["Chapter 7<br/>Hindley-Milner<br/>006_hindley_milner.html"]
    G --> H["Chapter 8<br/>ProtoHaskell Design<br/>007_path.html"]
    H --> I["Chapter 9<br/>Extended Parser<br/>008_extended_parser.html"]
    I --> J["Chapter 10<br/>Custom Datatypes<br/>009_datatypes.html"]
    J --> K["Chapter 11<br/>Renamer<br/>010_renamer.html"]
```

### Planned Chapters

Additional chapters are planned but not yet complete:

- Chapter 12: Pattern Matching & Desugaring
- Chapter 13: System-F
- Chapter 14: Type Classes
- Chapters 15-28: Advanced compiler topics

Sources: [README.md:33-61]()

## Working with Code Examples

### Cabal Project Structure

The repository includes a complete Haskell project configured via `write-you-a-haskell.cabal`:

```mermaid
graph LR
    A["write-you-a-haskell.cabal"] --> B["executable<br/>write-you-a-haskell"]
    B --> C["main-is: Main.hs"]
    B --> D["build-depends<br/>base, pretty, containers<br/>transformers, haskeline<br/>pandoc"]
    B --> E["build-tools<br/>alex, happy"]
    B --> F["default-language<br/>Haskell2010"]
```

### Stack Configuration

The `stack.yaml` file configures the project to use LTS 4.2:

- **Resolver**: `lts-4.2`
- **Packages**: Current directory (`.`)
- **Extra dependencies**: None required

Sources: [write-you-a-haskell.cabal:1-22](), [stack.yaml:1-7]()

## Development Workflow

### Building and Testing

1. **Initial setup**:
   ```bash
   git clone https://github.com/sdiehl/write-you-a-haskell.git
   cd write-you-a-haskell
   ```

2. **Build documentation**:
   ```bash
   stack exec make
   ```

3. **View results**:
   - Open `tutorial.html` for the main index
   - Open individual `*.html` files for specific chapters

### File Organization

Generated files are ignored by git as specified in `.gitignore`:

| Pattern | Description |
|---------|-------------|
| `*.html` | Generated HTML documentation |
| `*.hi`, `*.o` | Haskell compilation artifacts |
| `.stack-work/` | Stack build directory |
| `dist/` | Cabal build directory |
| `includes` | Generated pandoc filter |

Sources: [.gitignore:1-15]()

## Contributing and Deployment

For information about contributing to the project, see the contributing guidelines referenced in the README. The project welcomes contributions for grammar corrections, clarifications, and error fixes.

The documentation is automatically built and deployed via Travis CI, with deployment handled by the `deploy.sh` script.

Sources: [README.md:100-108]()

---

# Page: Theoretical Foundations

# Theoretical Foundations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [000_introduction.md](000_introduction.md)
- [img/titles/extended_parser.png](img/titles/extended_parser.png)

</details>



## Purpose and Scope

This document covers the core computer science and mathematical concepts that underpin functional compiler construction in the Write You a Haskell project. These theoretical foundations provide the conceptual framework for understanding how functional programming languages are designed, analyzed, and implemented.

The material here establishes the mathematical and theoretical basis that supports all compiler implementation work. For specific implementation details of the ProtoHaskell compiler, see [Compiler Pipeline Overview](#4.1). For working examples that demonstrate these concepts, see [Examples and Tutorials](#7).

## Core Theoretical Concepts

The theoretical foundations of functional compiler construction rest on several interconnected mathematical and computer science disciplines that work together to enable the design and implementation of statically typed functional programming languages.

### Mathematical Foundations

**Lambda Calculus** serves as the mathematical foundation for functional programming, providing a formal system for expressing computation through function application and abstraction. This calculus forms the theoretical basis for understanding program evaluation, variable binding, and computational equivalence.

**Type Theory** provides the formal mathematical framework for reasoning about program correctness and safety. Static type systems use this theory to analyze programs before execution, catching errors and ensuring certain correctness properties.

**Formal Language Theory** underlies parsing and syntax analysis, providing the mathematical tools for defining language grammars and constructing parsers that can recognize valid program syntax.

Sources: [000_introduction.md:104-207]()

### Computational Models

The compilation process relies on several computational models that bridge the gap between high-level mathematical concepts and executable code.

```mermaid
graph TD
    A["Lambda Calculus"] --> B["Core Language"]
    C["Type Theory"] --> D["Type Inference"]
    E["Formal Languages"] --> F["Parser Combinators"]
    G["Operational Semantics"] --> H["Evaluation Strategies"]
    
    B --> I["Frontend.Expr"]
    D --> J["Type Checking Phase"]
    F --> K["Parsing Phase"]
    H --> L["Core.Expr Evaluation"]
    
    I --> M["Compiler Pipeline"]
    J --> M
    K --> M
    L --> M
```

**Compiler Pipeline Architecture**

Sources: [000_introduction.md:219-243]()

### Language Design Principles

Functional language design is guided by specific theoretical principles that ensure mathematical rigor and computational tractability.

**Referential Transparency** ensures that functions behave like mathematical functions, where replacing a function call with its result does not change program behavior. This property enables equational reasoning about programs.

**Static Type Safety** provides compile-time guarantees about program behavior, preventing entire classes of runtime errors through mathematical analysis of program structure.

**Compositional Semantics** allows complex programs to be understood in terms of their constituent parts, making both formal analysis and practical reasoning more tractable.

Sources: [000_introduction.md:108-150]()

## Compilation Theory Framework

The transformation from source code to executable programs follows a well-established theoretical framework that separates concerns and enables systematic reasoning about program transformations.

### Phase-Based Transformation Pipeline

```mermaid
graph TD
    A["Source Text"] --> B["Lexical Analysis"]
    B --> C["Syntactic Analysis"]  
    C --> D["Semantic Analysis"]
    D --> E["Type Inference"]
    E --> F["Core Transformation"]
    F --> G["Code Generation"]
    
    B --> H["Token Stream"]
    C --> I["Frontend.Expr AST"]
    D --> J["Desugared AST"]
    E --> K["Typed Core.Expr"]
    F --> L["STG.Expr"]
    G --> M["LLVM IR / Native Code"]
    
    subgraph "Frontend Processing"
        B
        C
        D
    end
    
    subgraph "Type System"
        E
    end
    
    subgraph "Backend Processing"
        F
        G
    end
```

**Pipeline Phases and Theoretical Foundations**

Sources: [000_introduction.md:219-243](), [000_introduction.md:244-420]()

### Type System Theory Integration

The type system integrates multiple theoretical concepts to provide static analysis capabilities that ensure program correctness.

```mermaid
graph TD
    A["Hindley-Milner Algorithm"] --> B["Type Inference Engine"]
    C["Unification Theory"] --> D["Constraint Solving"]
    E["Kind System"] --> F["Higher-Order Types"]
    G["System F"] --> H["Polymorphism"]
    
    B --> I["Type Environment _tenv"]
    D --> J["Constraint Solver"]
    F --> K["Kind Environment _kenv"]
    H --> L["Type Classes _cenv"]
    
    I --> M["CompilerM Pipeline"]
    J --> M
    K --> M
    L --> M
    
    subgraph "Type Theory"
        A
        C
        E
        G
    end
    
    subgraph "Implementation"
        B
        D
        F
        H
    end
    
    subgraph "Compiler State"
        I
        J
        K
        L
    end
```

**Type System Architecture**

Sources: [000_introduction.md:315-355]()

## Learning Progression Through Theory

The theoretical foundations build upon each other in a carefully structured progression that moves from basic mathematical concepts to sophisticated compiler implementation techniques.

### Conceptual Dependencies

```mermaid
graph TD
    A["Lambda Calculus Basics"] --> B["Function Application"]
    B --> C["Variable Binding"] 
    C --> D["Substitution Model"]
    
    D --> E["Type Assignment"]
    E --> F["Type Inference"]
    F --> G["Polymorphism"]
    
    A --> H["Parser Combinators"]
    H --> I["Grammar Definition"]
    I --> J["AST Construction"]
    
    J --> K["Semantic Analysis"]
    G --> K
    K --> L["Core Language Design"]
    
    L --> M["Evaluation Strategies"]
    M --> N["Lazy Evaluation"]
    N --> O["STG Machine"]
    
    O --> P["Code Generation"]
    P --> Q["Runtime System"]
    
    subgraph "Mathematical Foundations"
        A
        B
        C
        D
    end
    
    subgraph "Type Theory"
        E
        F
        G
    end
    
    subgraph "Language Processing"
        H
        I
        J
        K
    end
    
    subgraph "Implementation Theory"
        L
        M
        N
        O
        P
        Q
    end
```

**Theoretical Learning Dependencies**

Sources: [000_introduction.md:104-420]()

### Code Entity Mapping

The theoretical concepts map directly to specific code entities and data structures within the compiler implementation.

| Theoretical Concept | Code Entity | File Location | Purpose |
|-------------------|------------|---------------|---------|
| Abstract Syntax | `Frontend.Expr` | Frontend modules | Source language representation |
| Core Language | `Core.Expr` | Core modules | Intermediate representation |
| Type Environment | `_tenv` field | Compiler state | Type variable bindings |
| Kind Environment | `_kenv` field | Compiler state | Kind variable bindings |
| Class Environment | `_cenv` field | Compiler state | Type class instances |
| Parser Combinators | `NanoParsec` library | Parser modules | Syntax analysis tools |
| Evaluation Model | `CoreEval.ExprP` | Evaluation modules | PHOAS representation |
| Code Generation | `STG.Expr` | STG modules | Backend intermediate form |

Sources: [000_introduction.md:276-420]()

## Integration with Implementation

These theoretical foundations directly inform every aspect of the compiler implementation, from the choice of data structures to the design of transformation algorithms.

The `CompilerM` monad encapsulates the stateful computation that threads through all compilation phases, carrying type environments, kind information, and other theoretical constructs that enable sophisticated static analysis.

The progression from `Frontend.Expr` through various intermediate representations to final code generation reflects the theoretical understanding that compilation is best understood as a series of meaning-preserving transformations, each guided by specific theoretical principles.

Sources: [000_introduction.md:219-420]()

---

# Page: Lambda Calculus

# Lambda Calculus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [003_lambda_calculus.md](003_lambda_calculus.md)

</details>



## Purpose and Scope

This page covers the untyped lambda calculus, which serves as the mathematical foundation for functional programming and the core theoretical basis for the compiler implementations in this repository. The lambda calculus provides the minimal computational model from which all functional language features are derived.

For information about typed lambda calculus and type systems, see [Type Systems](#3.2). For practical parsing of lambda expressions, see [Parsing Theory](#3.3). For evaluation strategies and reduction models, see [Evaluation Strategies](#3.4).

## Core Lambda Calculus Terms

The lambda calculus consists of exactly three syntactic constructs that can be composed recursively to express any computation:

```mermaid
graph TD
    subgraph "Lambda Calculus Syntax"
        A["Var"] --> A1["Variable<br/>x, y, z, ..."]
        B["Lam"] --> B1["Lambda Abstraction<br/>λx.e"]  
        C["App"] --> C1["Application<br/>e₁ e₂"]
    end
    
    subgraph "Haskell Implementation"
        D["data Expr"] --> D1["Var Name"]
        D --> D2["Lam Name Expr"] 
        D --> D3["App Expr Expr"]
    end
    
    subgraph "Example Terms"
        E1["Identity: λx.x"]
        E2["Application: (λx.x) y"]
        E3["Composition: λf.λg.λx.f(gx)"]
    end
    
    A1 -.-> D1
    B1 -.-> D2
    C1 -.-> D3
```

**Sources:** [003_lambda_calculus.md:58-62](), [003_lambda_calculus.md:165-173]()

The mathematical notation uses λ (lambda) while the Haskell implementation uses backslash `\` as the lambda symbol. These three constructors form a complete basis for functional computation.

## Data Type Implementation

The core `Expr` data type represents lambda calculus terms with optional literal values for practical examples:

| Constructor | Purpose | Mathematical Form | Haskell Form |
|-------------|---------|-------------------|--------------|
| `Var Name` | Variable reference | x | `Var "x"` |
| `Lam Name Expr` | Lambda abstraction | λx.e | `Lam "x" expr` |
| `App Expr Expr` | Function application | e₁ e₂ | `App expr1 expr2` |
| `Lit Lit` | Literal values | 42, True | `Lit (LInt 42)` |

```mermaid
graph TD
    subgraph "Expression Types"
        A["Expr"]
        B["Lit"]
    end
    
    subgraph "Expr Constructors"
        C["Var Name"]
        D["App Expr Expr"] 
        E["Lam Name Expr"]
        F["Lit Lit"]
    end
    
    subgraph "Lit Constructors"
        G["LInt Int"]
        H["LBool Bool"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    F --> B
    B --> G
    B --> H
```

**Sources:** [003_lambda_calculus.md:165-194]()

## Substitution and Reduction

Evaluation proceeds through β-reduction (beta-reduction), which substitutes bound variables with their arguments. The substitution operation `[x/a]e` replaces all free occurrences of variable `x` with expression `a` in expression `e`.

```mermaid
graph TD
    subgraph "Substitution Rules"
        A["[x/a] x → a"]
        B["[x/a] y → y (if x≠y)"]
        C["[x/a] e₁e₂ → ([x/a]e₁)([x/a]e₂)"]
        D["[x/a] λx.e → λx.e"]
        E["[x/a] λy.e → λy.[x/a]e (if conditions met)"]
    end
    
    subgraph "Evaluation Steps"
        F["(λx.e) a"] --> G["[x/a] e"]
        G --> H["Reduced Expression"]
    end
    
    subgraph "Name Capture Avoidance"
        I["Free Variables: FV(e)"]
        J["Bound Variables: BV(e)"]
        K["Capture-Avoiding Substitution"]
    end
    
    E --> I
    E --> J
    I --> K
    J --> K
```

**Sources:** [003_lambda_calculus.md:196-247]()

The key challenge in substitution is avoiding name capture, where substitution would incorrectly bind free variables to the wrong lambda abstractions.

## Key Combinators

The lambda calculus includes several fundamental combinators that demonstrate its computational completeness:

### SKI Combinators

| Combinator | Lambda Form | Haskell Form | Purpose |
|------------|-------------|--------------|---------|
| **S** | λf.λg.λx.fx(gx) | `s f g x = f x (g x)` | Substitution |
| **K** | λx.λy.x | `k x y = x` | Constant |
| **I** | λx.x | `i x = x` | Identity |

```mermaid
graph TD
    subgraph "SKI Combinator System"
        A["S Combinator<br/>λf.λg.λx.fx(gx)"]
        B["K Combinator<br/>λx.λy.x"]
        C["I Combinator<br/>λx.x"]
    end
    
    subgraph "Completeness Property"
        D["S K K"] --> E["reduces to"]
        E --> F["I"]
        G["All Combinators<br/>Expressible via S,K"]
    end
    
    subgraph "Implementation Test"
        H["SKK Reduction<br/>Sanity Check"]
        I["chapter4/untyped/<br/>Implementation"]
    end
    
    A --> D
    B --> D
    C --> F
    F --> H
    G --> I
```

**Sources:** [003_lambda_calculus.md:123-158]()

### Y Combinator and Recursion

The Y combinator enables recursion in lambda calculus by computing fixed points:

```mermaid
graph TD
    subgraph "Y Combinator Definition"
        A["Y = λR.(λx.(R(xx))λx.(R(xx)))"]
        B["Fixed Point Property<br/>YR = R(YR)"]
    end
    
    subgraph "Recursive Functions"
        C["factorial = Y(λfac.λn.<br/>if n=0 then 1<br/>else n*(fac(n-1)))"]
        D["fibonacci = Y(λfib.λn.<br/>recursive definition)"]
    end
    
    subgraph "Implementation Alternatives"
        E["fix operator<br/>fix v → v(fix v)"]
        F["let rec syntax<br/>syntactic sugar"]
        G["let rec x = e1 in e2<br/>≡<br/>let x = fix(λx.e1) in e2"]
    end
    
    A --> B
    B --> C
    B --> D
    E --> F
    F --> G
```

**Sources:** [003_lambda_calculus.md:400-496]()

## Pretty Printing Implementation

The lambda calculus implementation includes a pretty printer using the `Text.PrettyPrint` library:

```mermaid
graph TD
    subgraph "Pretty Printer Components"
        A["Pretty Typeclass"]
        B["ppr :: Int -> p -> Doc"]
        C["pp :: p -> Doc"]
    end
    
    subgraph "Helper Functions"
        D["viewVars :: Expr -> [Name]<br/>Extract lambda variables"]
        E["viewBody :: Expr -> Expr<br/>Extract lambda body"]
        F["parensIf :: Bool -> Doc -> Doc<br/>Conditional parentheses"]
    end
    
    subgraph "Expression Rendering"
        G["Var x → text x"]
        H["App a b → (ppr a) <+> (ppr b)"]
        I["Lam x a → \\ vars -> body"]
        J["Lit → show literal"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    B --> F
    D --> I
    E --> I
    F --> H
    F --> I
```

**Sources:** [003_lambda_calculus.md:525-603]()

The pretty printer handles precedence through the depth parameter `p` and uses combinators like `<>` (concatenation), `<+>` (spaced concatenation), and `hsep` (horizontal separation).

## Connection to Compiler Pipeline

Lambda calculus serves as the theoretical foundation for the entire compiler implementation:

```mermaid
graph TD
    subgraph "Theoretical Foundation"
        A["Untyped Lambda Calculus<br/>Core computational model"]
        B["Typed Lambda Calculus<br/>Type safety foundation"]
    end
    
    subgraph "ProtoHaskell Implementation"
        C["Frontend.Expr<br/>Surface syntax AST"]
        D["Core.Expr<br/>Desugared lambda terms"]
        E["CoreEval.ExprP<br/>PHOAS representation"]
    end
    
    subgraph "Evaluation Models"
        F["Direct Evaluation<br/>Beta reduction"]
        G["STG Machine<br/>Lazy evaluation"]
        H["LLVM Backend<br/>Native compilation"]
    end
    
    A --> C
    B --> D  
    D --> E
    E --> F
    D --> G
    G --> H
```

**Sources:** [003_lambda_calculus.md:64-69](), [003_lambda_calculus.md:608]()

The untyped lambda calculus provides the "assembly language" for functional programming, with all higher-level constructs ultimately compiled down to combinations of variables, lambda abstractions, and applications. The implementation in `chapter4/untyped/` demonstrates these concepts before they are extended in the full ProtoHaskell compiler.

## Testing and Verification

Several expressions serve as important test cases for lambda calculus implementations:

| Test Case | Expression | Expected Behavior |
|-----------|------------|-------------------|
| Identity | `(\x -> x) 1` | Evaluates to `1` |
| SKK Reduction | `(\x y z -> x z (y z)) (\x y -> x) (\x y -> x)` | Reduces to `\z -> z` |
| Omega Combinator | `(\x -> x x) (\x -> x x)` | Diverges (infinite loop) |
| Y Combinator | `Y (\f n -> if n == 0 then 1 else n * f (n-1)) 5` | Computes factorial |

**Sources:** [003_lambda_calculus.md:307-324](), [003_lambda_calculus.md:497-524]()

These test cases verify correct implementation of substitution, reduction, and the handling of both terminating and non-terminating computations.

---

# Page: Type Systems

# Type Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [004_type_systems.md](004_type_systems.md)
- [chapter5/calc_typed/Check.hs](chapter5/calc_typed/Check.hs)
- [chapter5/stlc/Check.hs](chapter5/stlc/Check.hs)

</details>



This page covers the theoretical foundations of static type systems used in functional programming languages. It introduces the formal mathematical notation for describing type systems, the fundamental properties that ensure type safety, and demonstrates these concepts through the simply typed lambda calculus (STLC).

For information about practical type inference algorithms like Hindley-Milner, see [Type Inference](#4.3). For details about the ProtoHaskell type checker implementation, see [Core Language](#4.4).

## Purpose and Scope

Type systems provide a formal framework for classifying program expressions according to the kinds of values they compute and proving the absence of certain runtime errors. This theoretical foundation underpins all modern statically typed functional languages.

The material covers:
- Formal logical notation for type rules and judgments
- Type safety properties (progress and preservation)  
- Operational semantics using small-step evaluation
- Simply typed lambda calculus as a canonical example
- The relationship between theory and practical implementation

## Formal Foundations

### Type Rules and Judgments

Type systems use formal logical rules to derive facts about program expressions. A type judgment has the form `e : τ`, stating that expression `e` has type `τ`.

```mermaid
graph TD
    A["Axiom<br/>⊢ 0 : Nat"] --> B["Rule Application<br/>n : Nat ⊢ succ(n) : Nat"]
    B --> C["Derivation Tree<br/>⊢ succ(succ(0)) : Nat"]
    D["Typing Context Γ<br/>{x : Int, y : Bool}"] --> E["Contextual Judgment<br/>Γ ⊢ x + 1 : Int"]
```

**Type Rules Structure**
- **Antecedent**: Premises above the line
- **Conclusion**: Result below the line  
- **Axiom**: Rule with no premises
- **Context (Γ)**: Environment mapping variables to types

Sources: [004_type_systems.md:33-122]()

### Typing Contexts and Environments

Typing contexts track variable bindings in scope during type checking. The context `Γ` is extended when entering new scopes and queried when checking variable references.

```mermaid
graph LR
    A["Empty Context<br/>∅"] --> B["Extend Context<br/>Γ, x : τ"]
    B --> C["Lookup Variable<br/>x : τ ∈ Γ"]
    D["Implementation"] --> E["type Env = [(Name, Type)]"]
    E --> F["extend :: (Name, Type) -> Env -> Env"]  
    F --> G["lookupVar :: Name -> Check Type"]
```

The implementation uses a simple association list to represent the typing environment, with lookup and extension operations corresponding directly to the mathematical operations on contexts.

Sources: [004_type_systems.md:95-122](), [chapter5/stlc/Check.hs:11-31]()

## Type Safety Properties

Type safety is characterized by two fundamental properties that relate static types to dynamic evaluation:

```mermaid
graph TB
    A["Type Safety"] --> B["Progress Property"]
    A --> C["Preservation Property"]
    
    B --> D["Well-typed expression is either:<br/>• A value, or<br/>• Can take an evaluation step"]
    C --> E["If e : τ and e → e'<br/>then e' : τ"]
    
    F["Static Semantics<br/>(Types)"] --> G["Type Safety Bridge"]
    H["Dynamic Semantics<br/>(Evaluation)"] --> G
    G --> I["Well-typed programs<br/>don't go wrong"]
```

These properties ensure that well-typed programs cannot become "stuck" during evaluation - they either terminate as values or can continue evaluating according to the operational semantics.

Sources: [004_type_systems.md:124-140]()

## Static vs Dynamic Typing

The tutorial distinguishes between static types (known at compile-time) and dynamic runtime tags used by interpreted languages:

| Aspect | Static Types | Dynamic Tags |
|--------|-------------|--------------|
| **When determined** | Compile-time | Runtime |
| **Representation** | Erased before execution | Present as runtime data |
| **Error detection** | Before program runs | During program execution |
| **Examples** | Haskell, OCaml, Scala | Python, JavaScript, Ruby |

```mermaid
graph LR
    A["Source Program<br/>with Type Annotations"] --> B["Type Checking<br/>Static Analysis"]
    B --> C["Type Erasure<br/>Remove Type Information"]
    C --> D["Runtime Program<br/>Untyped Execution"]
    
    E["Dynamic Language<br/>Runtime Tags"] --> F["Runtime Type Checks<br/>PyObject *ob_type"]
```

Static type systems trade runtime flexibility for compile-time guarantees, allowing the compiler to verify program correctness before execution.

Sources: [004_type_systems.md:141-180]()

## Small-Step Operational Semantics

Small-step semantics describes program evaluation as a sequence of individual reduction steps. Each step transforms an expression according to predefined evaluation rules.

### Evaluation Rules Example

The typed arithmetic language demonstrates small-step evaluation:

```mermaid
graph TD
    A["Expression"] --> B["eval1 :: Expr -> Maybe Expr"]
    B --> C["Single Step Reduction"]
    C --> D["Value or Stuck"]
    
    E["E-Succ:<br/>e1 → e2 ⊢ succ e1 → succ e2"] --> F["Pattern Match:<br/>Succ t -> Succ <$> eval1 t"]
    G["E-PredZero:<br/>pred 0 → 0"] --> H["Pattern Match:<br/>Pred Zero -> Just Zero"]
```

The correspondence between formal evaluation rules and implementation patterns is direct - each mathematical rule maps to a pattern match case in the evaluator.

Sources: [004_type_systems.md:208-314](), [chapter5/calc_typed/Check.hs:19-55]()

## Simply Typed Lambda Calculus (STLC)

The simply typed lambda calculus extends the untyped lambda calculus with explicit type annotations on lambda binders:

### STLC Syntax and Types

```mermaid
graph TB
    subgraph "Expression Syntax"
        A["e ::= x | e1 e2 | λx:τ.e | n | true | false"]
    end
    
    subgraph "Type Syntax" 
        B["τ ::= Int | Bool | τ1 → τ2"]
    end
    
    subgraph "Key Typing Rules"
        C["T-Var: x:τ ∈ Γ ⊢ Γ ⊢ x:τ"]
        D["T-Lam: Γ,x:τ1 ⊢ e:τ2 ⊢ Γ ⊢ λx:τ1.e : τ1→τ2"]  
        E["T-App: Γ⊢e1:τ1→τ2, Γ⊢e2:τ1 ⊢ Γ⊢e1 e2:τ2"]
    end
```

### STLC Type Checker Implementation

The implementation directly follows the typing rules:

```mermaid
graph LR
    A["check :: Expr -> Check Type"] --> B["Pattern Match on Expression"]
    B --> C["Var x -> lookupVar x"]
    B --> D["Lam x t e -> inEnv (x,t) (check e)"]
    B --> E["App e1 e2 -> unify function/argument types"]
    
    F["ExceptT TypeError (Reader Env)"] --> G["Error Handling + Environment"]
    G --> H["Three Error Cases:<br/>• Mismatch<br/>• NotFunction<br/>• NotInScope"]
```

The monad transformer stack `ExceptT TypeError (Reader Env)` provides both error handling for type mismatches and environment management for variable scoping.

Sources: [004_type_systems.md:448-596](), [chapter5/stlc/Check.hs:16-58]()

## Theory to Implementation Mapping

The relationship between formal type theory and practical type checker implementation is systematic:

### Typing Rule to Code Correspondence

```mermaid
graph TB
    subgraph "Mathematical Notation"
        A["Γ ⊢ e : τ"]
        B["Type Rules with<br/>Premises and Conclusions"]
        C["Context Operations<br/>Γ, x:τ"]
    end
    
    subgraph "Haskell Implementation"
        D["check :: Expr -> Check Type"]
        E["Pattern Matching on<br/>Expression Constructors"]
        F["Environment Operations<br/>extend, lookupVar"]
    end
    
    A --> D
    B --> E  
    C --> F
    
    subgraph "Error Handling"
        G["Type Mismatch in Rules"] --> H["throwError $ Mismatch t1 t2"]
        I["Variable Not in Context"] --> J["throwError $ NotInScope x"]
    end
```

### Type System Components

| Theory Concept | Implementation | File Location |
|----------------|----------------|---------------|
| Type Judgment `e : τ` | `check :: Expr -> Check Type` | [chapter5/stlc/Check.hs:33]() |
| Typing Context `Γ` | `type Env = [(Name, Type)]` | [chapter5/stlc/Check.hs:11]() |
| Context Extension | `extend :: (Name, Type) -> Env -> Env` | [chapter5/stlc/Check.hs:13-14]() |
| Variable Lookup | `lookupVar :: Name -> Check Type` | [chapter5/stlc/Check.hs:26-31]() |
| Error Conditions | `data TypeError` | [chapter5/stlc/Check.hs:16-19]() |

The type checker implementation maintains a direct correspondence with the formal typing rules, making the code both theoretically grounded and practically verifiable.

Sources: [004_type_systems.md:570-596](), [chapter5/stlc/Check.hs:1-59](), [chapter5/calc_typed/Check.hs:11-56]()

---

# Page: Parsing Theory

# Parsing Theory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [002_parsers.md](002_parsers.md)
- [chapter3/parsec.hs](chapter3/parsec.hs)

</details>



## Purpose and Scope

This document covers the theoretical foundations of parsing that underpin functional compiler construction, focusing on parser combinator theory and monadic parsing techniques. The material establishes the mathematical and computational principles behind syntactic analysis in functional programming languages.

For practical parsing implementation in the ProtoHaskell compiler, see [Frontend Processing](#4.2). For lambda calculus foundations that inform parser semantics, see [Lambda Calculus](#3.1).

## Parser Combinator Foundations

Parser combinators represent a compositional approach to syntactic analysis where parsers are built by combining smaller parsing functions. The fundamental insight is that parsing can be modeled as a monadic computation over input streams.

### Core Parser Type

The foundational abstraction is the `Parser` type, which encapsulates the transformation from input streams to parsed values:

```mermaid
graph TD
    A["Input Stream"] --> B["Parser a"]
    B --> C["[(a, Remaining Stream)]"]
    C --> D["Success: Parsed Value + Remainder"]
    C --> E["Failure: Empty List"]
    
    F["String \"1+2*3\""] --> G["Parser Expr"] 
    G --> H["[(Add (Lit 1) (Mul (Lit 2) (Lit 3)), \"\")]"]
```

**Core Parser Abstraction**

The `Parser` type represents a function that consumes part of an input stream and produces zero or more possible parse results, each paired with the remaining unconsumed input.

Sources: [chapter3/parsec.hs:9-9]()

### Monadic Structure

Parser combinators derive their composability from monadic structure, providing sequential composition and failure handling:

```mermaid
graph LR
    subgraph "Monad Operations"
        A["return :: a -> Parser a"]
        B[">>= :: Parser a -> (a -> Parser b) -> Parser b"]
        C["fail :: Parser a"]
    end
    
    subgraph "Alternative Operations"  
        D["empty :: Parser a"]
        E["<|> :: Parser a -> Parser a -> Parser a"]
        F["many :: Parser a -> Parser [a]"]
        G["some :: Parser a -> Parser [a]"]
    end
    
    subgraph "Primitive Operations"
        H["item :: Parser Char"]
        I["satisfy :: (Char -> Bool) -> Parser Char"]
    end
    
    H --> A
    I --> B
    D --> E
    E --> F
    F --> G
```

**Monadic Parser Operations**

Sources: [chapter3/parsec.hs:24-28](), [chapter3/parsec.hs:37-43](), [chapter3/parsec.hs:45-59]()

## Fundamental Parsing Abstractions

### Stream Consumption Model

Parser combinators operate on the principle of consuming characters from input streams and producing structured output:

```mermaid
sequenceDiagram
    participant Input as "Input Stream"
    participant Parser as "Parser Logic"
    participant Output as "Parse Result"
    
    Input->>Parser: "item :: Parser Char"
    Parser->>Parser: "Extract head character"
    Parser->>Output: "[(char, remaining_stream)]"
    
    Input->>Parser: "satisfy predicate"
    Parser->>Parser: "Check character against predicate"
    alt Predicate True
        Parser->>Output: "[(char, remaining)]"
    else Predicate False
        Parser->>Output: "[]"
    end
```

**Character-Level Stream Processing**

The `item` function extracts individual characters, while `satisfy` adds predicate-based filtering to character consumption.

Sources: [chapter3/parsec.hs:18-22](), [chapter3/parsec.hs:61-65]()

### Combinator Composition Patterns

Higher-order combinators enable complex parsing logic through composition:

```mermaid
graph TD
    subgraph "Repetition Combinators"
        A["many :: Parser a -> Parser [a]"]
        B["some :: Parser a -> Parser [a]"]
        C["chainl1 :: Parser a -> Parser (a->a->a) -> Parser a"]
    end
    
    subgraph "Choice Combinators"
        D["<|> :: Parser a -> Parser a -> Parser a"]
        E["option :: Parser a -> Parser a -> Parser a"]
    end
    
    subgraph "Primitive Combinators"
        F["char :: Char -> Parser Char"]
        G["string :: String -> Parser String"]
        H["oneOf :: [Char] -> Parser Char"]
    end
    
    F --> D
    G --> D
    H --> D
    D --> A
    D --> B
    A --> C
    E --> C
```

**Combinator Hierarchy and Dependencies**

Sources: [chapter3/parsec.hs:71-82](), [chapter3/parsec.hs:84-117]()

## Theoretical Foundations

### Alternative and MonadPlus Structure

The parser type forms both Alternative and MonadPlus instances, providing principled failure and choice handling:

| Typeclass | Operation | Purpose |
|-----------|-----------|---------|
| `Alternative` | `empty` | Parser that always fails |
| `Alternative` | `<\|>` | Choice between two parsers |
| `MonadPlus` | `mzero` | Failure value |
| `MonadPlus` | `mplus` | Combine multiple parse results |

The mathematical properties ensure that parser composition behaves predictably:
- `empty` is the left and right identity for `<|>`
- `<|>` is associative
- `many` and `some` are defined recursively in terms of `<|>`

Sources: [chapter3/parsec.hs:41-47](), [chapter3/parsec.hs:49-59]()

### Grammar Translation Methodology

Parser combinators provide direct translation from BNF grammar rules to Haskell code:

```mermaid
graph LR
    subgraph "BNF Grammar"
        A["expr = term { addop term }"]
        B["term = factor { mulop factor }"]
        C["factor = '(' expr ')' | number"]
    end
    
    subgraph "Parser Combinators"
        D["expr = term `chainl1` addop"]
        E["term = factor `chainl1` mulop"]
        F["factor = int <|> parens expr"]
    end
    
    A --> D
    B --> E
    C --> F
```

**Grammar-to-Code Translation Pattern**

This direct correspondence enables rapid prototyping of language grammars within the host language.

Sources: [chapter3/parsec.hs:150-168]()

## Implementation Patterns

### Error Handling and Backtracking

Parser combinators handle parse failures through backtracking and alternative selection:

```mermaid
stateDiagram-v2
    [*] --> TryFirst: "Input Stream"
    TryFirst --> Success: "Parse Succeeds"
    TryFirst --> TrySecond: "Parse Fails"
    TrySecond --> Success2: "Alternative Succeeds"
    TrySecond --> Failure: "Alternative Fails"
    Success --> [*]: "Return Result"
    Success2 --> [*]: "Return Result"
    Failure --> [*]: "Return []"
```

**Parser Choice and Backtracking Flow**

The `option` combinator implements this backtracking behavior, trying the first parser and falling back to the second on failure.

Sources: [chapter3/parsec.hs:55-59]()

### Left-Recursive Grammar Handling

The `chainl1` combinator resolves left-recursion in expression grammars by iterative accumulation:

```mermaid
graph TD
    A["1 + 2 * 3 + 4"] --> B["Parse first term: 1"]
    B --> C["Parse operator: +"]
    C --> D["Parse second term: 2*3"]
    D --> E["Apply: Add 1 (Mul 2 3)"]
    E --> F["Parse operator: +"]
    F --> G["Parse third term: 4"]
    G --> H["Apply: Add (Add 1 (Mul 2 3)) 4"]
```

**Left-Associative Expression Parsing**

This pattern transforms left-recursive grammars into iterative parsing that builds left-associative parse trees.

Sources: [chapter3/parsec.hs:77-82]()

## Integration with Compiler Architecture

### NanoParsec to Parsec Evolution

The tutorial demonstrates progression from educational implementation to production library:

| Aspect | NanoParsec | Parsec |
|--------|------------|--------|
| Stream Type | `String` | Polymorphic (`s`) |
| Error Reporting | Minimal | Comprehensive with positions |
| Performance | Educational | Optimized |
| Token Support | Basic | Full lexer integration |

This evolution illustrates the practical considerations in parser library design while maintaining the same theoretical foundations.

Sources: [002_parsers.md:26-202]()

### Compiler Pipeline Integration

Parser combinators integrate into the broader compiler pipeline as the syntax analysis phase:

```mermaid
graph LR
    A["Source Text"] --> B["Lexer (Alex)"]
    B --> C["Token Stream"] 
    C --> D["Parser (Happy/Parsec)"]
    D --> E["Frontend AST"]
    E --> F["Semantic Analysis"]
    
    subgraph "Parser Combinator Layer"
        G["Language Definition"]
        H["Token Parsers"]
        I["Expression Parsers"]
        J["Statement Parsers"]
    end
    
    D --> G
    G --> H
    H --> I
    I --> J
    J --> E
```

**Parser Integration in Compiler Pipeline**

The theoretical foundations established here support both the educational NanoParsec implementation and the production Parsec usage in the complete compiler.

Sources: [002_parsers.md:220-272]()

---

# Page: Evaluation Strategies

# Evaluation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [005_evaluation.md](005_evaluation.md)
- [chapter6/io.hs](chapter6/io.hs)
- [chapter6/phoas.hs](chapter6/phoas.hs)
- [chapter9/.gitkeep](chapter9/.gitkeep)

</details>



## Purpose and Scope

This page covers the theoretical foundations and practical implementations of different evaluation strategies used in functional programming languages. It focuses on how expressions are evaluated in lambda calculus-based languages, with emphasis on strict vs non-strict evaluation models. The material bridges theoretical computer science concepts with concrete Haskell implementations used throughout the compiler construction tutorial.

For the mathematical foundations of lambda calculus, see [Lambda Calculus](#3.1). For the practical application of these strategies in the ProtoHaskell compiler, see [Evaluation and Interpretation](#4.5).

## Evaluation Strategy Classifications

Evaluation strategies determine when and how function arguments are evaluated. The fundamental distinction is between **strict** and **non-strict** evaluation models.

### Theoretical Framework

```mermaid
graph TD
    A["Evaluation Strategies"] --> B["Strict Evaluation"]
    A --> C["Non-Strict Evaluation"]
    
    B --> D["Call-by-value<br/>Arguments evaluated before function entry"]
    
    C --> E["Call-by-name<br/>Arguments passed unevaluated"]
    C --> F["Call-by-need<br/>Arguments evaluated once when needed"]
    
    D --> G["VInt, VClosure<br/>Immediate evaluation"]
    E --> H["Direct substitution<br/>No sharing"]
    F --> I["Thunk, IORef<br/>Memoized evaluation"]
    
    G --> J["eval :: Env -> Expr -> Value"]
    H --> K["Direct lambda substitution"]
    I --> L["force :: IORef Thunk -> IO Value"]
```

Sources: [005_evaluation.md:17-41]()

A function `f` is **non-strict** if `f ⊥ ≠ ⊥`, where ⊥ represents diverging computations. This mathematical definition translates directly into practical evaluation strategies.

## Call-by-Value Implementation

Call-by-value is the most common evaluation strategy, used in languages like ML, Scheme, and most imperative languages. Arguments are fully evaluated before function application.

### Core Data Structures

The implementation uses distinct `Value` and `Expr` types to separate evaluated results from unevaluated expressions:

| Type | Purpose | Constructor Examples |
|------|---------|---------------------|
| `Expr` | Unevaluated expressions | `Var`, `Lam`, `App`, `Lit` |
| `Value` | Evaluated results | `VInt`, `VClosure` |
| `Env` | Variable bindings | `[Value]` |

### Evaluation Rules

```mermaid
graph LR
    A["f x"] --> B["1. Evaluate x to v"]
    B --> C["2. Evaluate f to λy.e"]
    C --> D["3. Evaluate [y/v]e"]
    
    E["App e1 e2"] --> F["eval env e1 → VClosure"]
    F --> G["eval env e2 → Value"]
    G --> H["eval (v : env') body"]
```

The evaluator follows strict left-to-right evaluation order, ensuring arguments reach normal form before substitution.

Sources: [005_evaluation.md:68-152]()

## Call-by-Name Implementation

Call-by-name evaluation substitutes arguments directly without prior evaluation. This strategy is theoretically important but rarely used in practice due to performance implications.

### Substitution Model

```mermaid
graph TD
    A["(λx. λy. y x) (2 + 2) (λx. x + 1)"] --> B["(λy. y (2 + 2)) (λx. x + 1)"]
    B --> C["(λx. x + 1) (2 + 2)"]
    C --> D["(2 + 2) + 1"]
    D --> E["4 + 1"]
    E --> F["5"]
    
    G["Key Property"] --> H["Unevaluated expressions<br/>substituted directly"]
    G --> I["No evaluation<br/>before substitution"]
    G --> J["Potential for<br/>repeated computation"]
```

The critical difference from call-by-value is that `(2 + 2)` is substituted without evaluation, only computed when actually needed.

Sources: [005_evaluation.md:154-181]()

## Call-by-Need Implementation

Call-by-need combines non-strict evaluation with memoization through **thunks** - suspended computations that are evaluated once and cached.

### Thunk Architecture

```mermaid
graph TD
    A["Thunk = () -> IO Value"] --> B["force :: IORef Thunk -> IO Value"]
    B --> C["readIORef ref"]
    C --> D["th ()"]
    D --> E["update ref v"]
    E --> F["return v"]
    
    G["mkThunk :: Env -> String -> Expr -> (Thunk -> IO Value)"] --> H["Creates suspended computation"]
    H --> I["References environment"]
    I --> J["Delays evaluation until forced"]
    
    K["VClosure (Thunk -> IO Value)"] --> L["Function values contain thunk builders"]
    M["IORef Thunk"] --> N["Mutable reference for memoization"]
```

The implementation uses `IORef` to achieve sharing - once a thunk is forced, the result replaces the computation, ensuring no redundant evaluation.

Sources: [005_evaluation.md:183-276]()

## Higher Order Abstract Syntax (HOAS)

HOAS embeds the target language's binding structure directly into Haskell's lambda expressions, eliminating the need for explicit variable handling.

### GADT Structure

```mermaid
graph TD
    A["data Expr a where"] --> B["Lift :: a -> Expr a"]
    A --> C["Lam :: (Expr a -> Expr b) -> Expr (a -> b)"]
    A --> D["App :: Expr (a -> b) -> Expr a -> Expr b"]
    A --> E["Fix :: Expr (a -> a) -> Expr a"]
    
    F["No Variable Constructor"] --> G["Variables are Haskell values"]
    G --> H["Automatic capture avoidance"]
    H --> I["Direct Haskell evaluation"]
    
    J["eval :: Expr a -> a"] --> K["eval (Lam f) = \\x -> eval (f (Lift x))"]
    K --> L["Exploits Haskell's lambda machinery"]
```

HOAS provides elegant evaluation but complicates program transformation since variables are opaque Haskell functions.

Sources: [005_evaluation.md:276-347]()

## Parametric Higher Order Abstract Syntax (PHOAS)

PHOAS addresses HOAS limitations by parameterizing the binding type while maintaining evaluation simplicity.

### Type Structure

```mermaid
graph LR
    A["data ExprP a"] --> B["VarP a"]
    A --> C["LamP (a -> ExprP a)"]
    A --> D["AppP (ExprP a) (ExprP a)"]
    A --> E["LitP Integer"]
    
    F["newtype Expr = Expr { unExpr :: forall a . ExprP a }"] --> G["Existential quantification"]
    G --> H["Parametric in binder type"]
    
    I["eval :: Expr -> Value"] --> J["ev (LamP f) = VFun(ev . f)"]
    J --> K["Direct Haskell function composition"]
    K --> L["Efficient closure creation"]
```

### Implementation Mapping

| PHOAS Constructor | Haskell Mapping | Runtime Value |
|------------------|-----------------|---------------|
| `LamP f` | `\x -> eval (f (Lift x))` | `VFun` |
| `VarP v` | Direct value | Variable content |
| `AppP e1 e2` | `(eval e1) (eval e2)` | Function application |

Sources: [005_evaluation.md:349-441](), [chapter6/phoas.hs:1-46]()

## IO Embedding

The PHOAS model extends naturally to support effectful computations by embedding IO actions as first-class values.

### Effect Architecture

```mermaid
graph TD
    A["data Value"] --> B["VChar Char"]
    A --> C["VFun (Value -> Value)"]
    A --> D["VEffect (IO Value)"]
    A --> E["VUnit"]
    
    F["prim :: Name -> Value"] --> G["putChar# -> unary wrapper"]
    F --> H["getChar# -> VEffect getChar"]
    F --> I["bindIO# -> monadic sequencing"]
    
    J["run :: Expr -> IO ()"] --> K["Extract VEffect"]
    K --> L["Execute in Haskell IO"]
    
    M["bindIO :: Value -> Value -> Value"] --> N["VEffect (f >>= fromVEff . g)"]
    N --> O["Builds composite effect"]
```

The implementation maps target language effects to Haskell's IO monad, providing a clean separation between pure evaluation and effectful execution.

Sources: [005_evaluation.md:442-544](), [chapter6/io.hs:1-105]()

## Evaluation Strategy Comparison

| Strategy | Argument Evaluation | Sharing | Termination | Implementation Complexity |
|----------|-------------------|---------|-------------|--------------------------|
| Call-by-value | Before application | No | May fail on unused infinite data | Low |
| Call-by-name | On each use | No | Better for infinite data | Medium |
| Call-by-need | Once when needed | Yes | Best termination properties | High |

### Performance Characteristics

```mermaid
graph TD
    A["Performance Trade-offs"] --> B["Call-by-value"]
    A --> C["Call-by-name"] 
    A --> D["Call-by-need"]
    
    B --> E["Fast function calls<br/>Predictable memory usage"]
    B --> F["May evaluate unused arguments"]
    
    C --> G["Avoids unused computation"]
    C --> H["Repeated evaluation overhead"]
    
    D --> I["Best of both worlds<br/>Complex implementation"]
    D --> J["Thunk overhead<br/>Unpredictable memory patterns"]
```

Sources: [005_evaluation.md:1-66]()

## Implementation Files

The evaluation strategies are implemented across several example files:

- [005_evaluation.md:550-558]() - Links to complete implementations
- [chapter6/phoas.hs]() - PHOAS evaluation example with SK combinators
- [chapter6/io.hs]() - IO embedding with effect composition

These implementations demonstrate the progression from theoretical models to practical interpreters used in the larger compiler construction tutorial.

---

# Page: Algebraic Data Types

# Algebraic Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [009_datatypes.md](009_datatypes.md)
- [css/style.css](css/style.css)

</details>



## Purpose and Scope

This document covers the theoretical foundations and practical implementation of algebraic data types in functional programming languages. Algebraic data types provide a systematic way to construct complex data structures from two fundamental operations: products (representing multiple values) and sums (representing choice between alternatives). This material forms the mathematical foundation for data type design in the Write You a Haskell compiler.

For information about pattern matching compilation and desugaring, see [Pattern Matching and Desugaring](#5.2). For advanced type system features built on these foundations, see [Type Systems](#3.2).

## Fundamental Algebraic Operations

Algebraic data types arise from two core operations that mirror basic algebra: products and sums. These operations allow construction of arbitrarily complex data structures from simple building blocks.

### Product and Sum Types

```mermaid
graph TD
    subgraph "Algebraic Type Operations"
        A["Product (a * b)"] --> B["Multiple Values"]
        C["Sum (a + b)"] --> D["Choice Between Values"]
        E["Unit (1)"] --> F["No Information"]
        G["Empty (0)"] --> H["No Constructors"]
    end
    
    subgraph "Haskell Representations"
        B --> I["(a,b)"]
        B --> J["Product a b"]
        D --> K["Either a b"]
        D --> L["Inl a | Inr b"]
        F --> M["()"]
        H --> N["Void"]
    end
```

The fundamental algebraic data type constructors provide injection and projection operations:

| Operation | Type Signature | Purpose |
|-----------|----------------|---------|
| `Inl` | `a -> a + b` | Left injection for sums |
| `Inr` | `b -> a + b` | Right injection for sums |
| `fst` | `a * b -> a` | First projection for products |
| `snd` | `a * b -> b` | Second projection for products |

Sources: [009_datatypes.md:10-40]()

### Compositional Structure

Complex algebraic data types can be constructed through composition of products and sums. This compositional property allows any n-ary constructor to be decomposed into binary operations.

```mermaid
graph LR
    subgraph "3-Tuple Decomposition"
        A["Prod3 a b c"] --> B["a*(b*c)"]
        B --> C["Product a (Product b c)"]
    end
    
    subgraph "3-Way Sum Decomposition"
        D["Sum3 a b c"] --> E["(a+b)+c"]
        E --> F["Either (Either a b) c"]
    end
```

Sources: [009_datatypes.md:44-70]()

## Isorecursive Types

Isorecursive types enable the construction of recursive data structures by providing explicit roll and unroll operations. The type `Rec f` represents the fixed point `μα. f(α)`.

### Fixed Point Construction

```mermaid
graph TD
    subgraph "Isorecursive Operations"
        A["Rec f"] --> B["roll"]
        B --> C["f (Rec f)"]
        C --> D["unroll"]
        D --> A
    end
    
    subgraph "Natural Numbers"
        E["Nat"] --> F["Rec NatF"]
        F --> G["NatF s = Zero | Succ s"]
        G --> H["zero = Rec Zero"]
        G --> I["succ x = Rec (Succ x)"]
    end
    
    subgraph "Lists"
        J["List a"] --> K["Rec (ListF a)"]
        K --> L["ListF a b = Nil | Cons a b"]
        L --> M["nil = Rec Nil"]
        L --> N["cons x y = Rec (Cons x y)"]
    end
```

The `roll` and `unroll` functions provide the isomorphism between a recursive type and its one-level unfolding:

- `roll :: f (Rec f) -> Rec f`
- `unroll :: Rec f -> f (Rec f)`

Sources: [009_datatypes.md:97-136]()

## Memory Representation

Algebraic data types have direct correspondence to low-level memory representations using C-style unions and structs.

### C Implementation Mapping

```mermaid
graph LR
    subgraph "Haskell Types"
        A["Product a b"] --> B["struct { a; b; }"]
        C["Sum a b"] --> D["union { a; b; }"]
        E["Tagged Union"] --> F["struct { tag; union {...}; }"]
    end
    
    subgraph "Memory Layout"
        B --> G["Contiguous Fields"]
        D --> H["Overlapping Memory"]
        F --> I["Tag + Union"]
    end
```

The `Option` type demonstrates tagged union implementation:

```cpp
typedef struct T {
  enum { NONE, SOME } tag;
  union {
     void *none;
     int some;
  } value;
} Option;
```

Sources: [009_datatypes.md:139-186]()

## Pattern Matching and Scrutiny

Pattern matching provides the elimination form for algebraic data types, allowing deconstruction and analysis of structured data.

### Expression Tree Example

```mermaid
graph TD
    subgraph "Haskell Pattern Matching"
        A["data T = Add T T | Mul T T | Num Int"]
        A --> B["eval :: T -> Int"]
        B --> C["case x of"]
        C --> D["Add a b -> eval a + eval b"]
        C --> E["Mul a b -> eval a * eval b"]
        C --> F["Num a -> a"]
    end
    
    subgraph "C Switch Implementation"
        G["typedef struct T { enum tag; union {...}; }"]
        G --> H["int eval(Expr t)"]
        H --> I["switch (t.tag)"]
        I --> J["case ADD: return eval(*left) + eval(*right)"]
        I --> K["case MUL: return eval(*left) * eval(*right)"]
        I --> L["case NUM: return t.value"]
    end
```

Sources: [009_datatypes.md:191-246]()

## Generic Programming with GHC.Generics

GHC.Generics provides a systematic way to write generic functions that work across all algebraic data types by representing them in terms of a small set of combinators.

### Generic Representation Combinators

| Constructor | Purpose | Type |
|-------------|---------|------|
| `V1` | Void (no constructors) | `data V1 p` |
| `U1` | Unit (no arguments) | `data U1 p = U1` |
| `K1` | Constants/parameters | `newtype K1 i c p = K1 c` |
| `:*:` | Products | `data (:*:) f g p = f p :*: g p` |
| `:+:` | Sums | `data (:+:) f g p = L1 (f p) | R1 (g p)` |
| `M1` | Meta-information | `newtype M1 i c f p = M1 (f p)` |

### Generic Equality Implementation

```mermaid
graph TD
    subgraph "Generic Class Structure"
        A["Generic a"] --> B["Rep a :: * -> *"]
        A --> C["to :: a -> Rep a x"]
        A --> D["from :: Rep a x -> a"]
    end
    
    subgraph "GEq Implementation"
        E["GEq' f"] --> F["geq' :: f a -> f a -> Bool"]
        F --> G["instance GEq' U1"]
        F --> H["instance GEq' (K1 i c)"]
        F --> I["instance GEq' (f :*: g)"]
        F --> J["instance GEq' (f :+: g)"]
    end
    
    subgraph "Derived Instances"
        K["GEq a"] --> L["default geq implementation"]
        L --> M["geq x y = geq' (from x) (from y)"]
        M --> N["instance GEq (Maybe a)"]
        M --> O["instance GEq (a,b)"]
    end
```

The generic equality class demonstrates how structural recursion over generic representations enables automatic derivation of type class instances:

- Base cases handle primitive types (`K1`) and units (`U1`)
- Recursive cases handle products (`:*:`) and sums (`:+:`)
- Meta-information (`M1`) is transparently handled

Sources: [009_datatypes.md:253-342]()

## Implementation in the Compiler Pipeline

Algebraic data types interact with multiple stages of the Write You a Haskell compiler:

```mermaid
graph LR
    subgraph "Parser Stage"
        A["data declarations"] --> B["Frontend.Expr"]
        C["pattern syntax"] --> D["case expressions"]
    end
    
    subgraph "Type Checker"
        B --> E["constructor type checking"]
        D --> F["pattern exhaustiveness"]
        E --> G["Core.Expr"]
        F --> G
    end
    
    subgraph "Desugarer"
        G --> H["pattern compilation"]
        H --> I["simple case trees"]
    end
    
    subgraph "Code Generation"
        I --> J["tagged union layout"]
        J --> K["switch statements"]
    end
```

The compiler must handle:
- Constructor type checking and arity validation
- Pattern match compilation and exhaustiveness checking  
- Memory layout decisions for efficient representation
- Code generation for pattern matching elimination

Sources: [009_datatypes.md:1-376]()

---

# Page: ProtoHaskell Compiler

# ProtoHaskell Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [001_basics.md](001_basics.md)
- [007_path.md](007_path.md)

</details>



## Purpose and Scope

The ProtoHaskell Compiler is the main compiler implementation that provides a complete pipeline from source code to evaluation. It represents the core system that transforms Haskell-like source code through multiple intermediate representations, ultimately producing evaluated results through an interpreter.

This document covers the overall architecture, compilation pipeline, and key components of the ProtoHaskell compiler. For detailed information about specific subsystems, see [Compiler Pipeline Overview](#4.1), [Frontend Processing](#4.2), [Type Inference](#4.3), [Core Language](#4.4), and [Evaluation and Interpretation](#4.5). For theoretical foundations, see [Theoretical Foundations](#3).

## Compiler Architecture Overview

The ProtoHaskell compiler follows a traditional multi-pass compiler design with four distinct intermediate representations. Unlike production compilers that target machine code, ProtoHaskell evaluates programs through interpretation using Haskell's runtime system.

### Compilation Pipeline

The compiler transforms programs through a series of well-defined passes, each operating on specific intermediate representations:

```mermaid
graph TD
    A["Source Text"] --> B["parseP"]
    B --> C["Frontend AST"]
    C --> D["dataP"]
    D --> E["groupP"] 
    E --> F["renameP"]
    F --> G["desugarP"]
    G --> H["Core AST"]
    H --> I["inferP"]
    I --> J["evalP"]
    J --> K["PHOAS Evaluation"]
    
    subgraph "Frontend Processing"
        B
        D
        E
        F
        G
    end
    
    subgraph "Type System"
        I
    end
    
    subgraph "Evaluation"
        J
        K
    end
```

**ProtoHaskell Compilation Pipeline**

Sources: [007_path.md:137-180]()

The pipeline consists of these transformation functions:

| Pass Function | Input Type | Output Type | Purpose |
|---------------|------------|-------------|---------|
| `parseP` | `Text` | `Syn.Module` | Parse source into AST |
| `dataP` | `Syn.Module` | `Syn.Module` | Process data declarations |
| `groupP` | `Syn.Module` | `Syn.Module` | Group function definitions |
| `renameP` | `Syn.Module` | `Syn.Module` | Resolve and rename variables |
| `desugarP` | `Syn.Module` | `Syn.Module` | Eliminate syntactic sugar |
| `inferP` | `Syn.Module` | `Core.Module` | Type inference and checking |
| `evalP` | `Core.Module` | `()` | Evaluate expressions |

Sources: [007_path.md:218-226]()

## Compiler Monad Structure

The entire compilation pipeline operates within the `CompilerMonad`, which provides error handling, state management, and IO capabilities through a monad transformer stack.

### CompilerMonad Definition

```mermaid
graph TB
    A["CompilerMonad"] --> B["ExceptT Msg"]
    B --> C["StateT CompilerState"]
    C --> D["IO"]
    
    E["CompilerState"] --> F["_fname: Maybe FilePath"]
    E --> G["_imports: [FilePath]"]
    E --> H["_src: Maybe L.Text"]
    E --> I["_ast: Maybe Syn.Module"]
    E --> J["_tenv: Env.Env"]
    E --> K["_kenv: Map Name Kind"]
    E --> L["_cenv: ClassEnv.ClassEnv"]
    E --> M["_cast: Maybe Core.Module"]
    E --> N["_flags: Flags.Flags"]
    E --> O["_venv: CoreEval.ValEnv"]
    E --> P["_denv: DataEnv.DataEnv"]
    E --> Q["_clenv: ClassEnv.ClassHier"]
```

**Compiler Monad and State Structure**

The `CompilerState` maintains all necessary context throughout compilation:

- **_fname, _imports, _src**: Source file management
- **_ast, _cast**: AST storage for different phases
- **_tenv, _kenv**: Type and kind environments
- **_cenv, _clenv**: Typeclass environment and hierarchy
- **_venv**: Core interpreter environment
- **_denv**: Entity dictionary for data constructors
- **_flags**: Compiler configuration flags

Sources: [007_path.md:182-209]()

## Intermediate Representations

The compiler uses four distinct intermediate representations, each serving specific purposes in the compilation pipeline:

```mermaid
graph LR
    A["Source<br/>Text.Text"] --> B["Frontend<br/>Frontend.Expr"]
    B --> C["Core<br/>Core.Expr"] 
    C --> D["PHOAS<br/>CoreEval.ExprP"]
    
    subgraph "Source Processing"
        A
    end
    
    subgraph "Syntactic Analysis"
        B
    end
    
    subgraph "Type System"
        C
    end
    
    subgraph "Evaluation"
        D
    end
```

**Intermediate Representation Flow**

### Representation Characteristics

1. **Source**: Raw textual input requiring parsing
2. **Frontend**: Untyped AST with full syntactic sugar
3. **Core**: Explicitly typed, desugared System-F expressions
4. **PHOAS**: Type-erased expressions mapped to Haskell functions

The Core language serves as the primary intermediate representation, similar to GHC's Core, providing a small, well-defined target for type checking and optimization.

Sources: [007_path.md:134-165]()

## Module Entry Points

The compiler provides two primary entry points for different usage patterns:

### Module Compilation (`modl`)

The `modl` function compiles complete modules by composing all transformation passes using Kleisli composition:

```haskell
modl :: FilePath -> L.Text -> CompilerM ()
modl fname
    = parseP fname
  >=> dataP
  >=> groupP  
  >=> renameP
  >=> desugarP
  >=> inferP
  >=> evalP
```

### Expression Evaluation (`expr`)

The `expr` entry point handles interactive evaluation of individual expressions, integrating results into the accumulated interactive environment.

Sources: [007_path.md:211-248]()

## Key Language Features

ProtoHaskell implements a substantial subset of Haskell functionality:

### Implemented Features
- Indentation sensitive grammar
- Pattern matching with desugaring
- Algebraic datatypes
- Recursive functions and datatypes
- Hindley-Milner type inference
- Typeclasses (single parameter)
- Do-notation
- Custom operators and fixity
- Monadic IO

### Scope Limitations
- No GADTs or advanced type extensions
- No module namespaces
- No overloaded literals
- Single parameter typeclasses only

Sources: [007_path.md:80-122]()

## Interactive Development Environment

The compiler includes a REPL with extensive debugging capabilities, following GHCi conventions:

### Debug Commands
- `:core` - Show Core representation
- `:type` - Display expression types
- `:constraints` - Show type checker reasoning
- `:set`/`:unset` - Configure compiler flags

### Compiler Flags
- `-ddump-parsed`, `-ddump-desugar`, `-ddump-core` - Dump intermediate forms
- `-ddump-infer`, `-ddump-types` - Type system debugging

Sources: [007_path.md:253-339]()

---

# Page: Compiler Pipeline Overview

# Compiler Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [000_introduction.md](000_introduction.md)
- [001_basics.md](001_basics.md)
- [007_path.md](007_path.md)
- [img/titles/extended_parser.png](img/titles/extended_parser.png)

</details>



This document describes the high-level architecture and data flow of the ProtoHaskell compiler pipeline. It covers the intermediate representations, compilation passes, and the monadic framework that coordinates transformations from source code to executable evaluation.

For details about specific language features and syntax, see [Advanced Language Features](#5). For information about the theoretical foundations, see [Theoretical Foundations](#3). For backend code generation specifics, see [Code Generation](#6).

## Purpose and Scope

The ProtoHaskell compiler implements a multi-stage compilation pipeline that transforms source code through several intermediate representations before evaluation. The pipeline is designed to be modular, with each pass responsible for a specific transformation while maintaining referential transparency through a monadic framework.

## Pipeline Architecture

The compilation pipeline consists of seven distinct passes that transform the program through four major intermediate representations:

```mermaid
graph TD
    A["Source Text"] --> B["parseP"]
    B --> C["Frontend AST"]
    C --> D["dataP"]
    D --> E["groupP"] 
    E --> F["renameP"]
    F --> G["desugarP"]
    G --> H["Core AST"]
    H --> I["inferP"]
    I --> J["Typed Core"]
    J --> K["evalP"]
    K --> L["PHOAS Evaluation"]
    
    B -.-> M["Text.Text"]
    D -.-> N["Syn.Module"]
    E -.-> N
    F -.-> N  
    G -.-> N
    I -.-> O["Core.Module"]
    K -.-> P["CoreEval.ExprP"]
```

**Sources:** [007_path.md:159-165](), [007_path.md:218-227]()

## Intermediate Representations

The compiler uses four primary intermediate representations, each optimized for different transformation tasks:

| Stage | Representation | Haskell Type | Description |
|-------|----------------|--------------|-------------|
| Source | Text | `Text.Text` | Raw textual program representation |
| Frontend | Untyped AST | `Frontend.Expr` | Parsed but untyped abstract syntax tree |
| Core | Typed AST | `Core.Expr` | Explicitly typed, desugared intermediate form |
| PHOAS | Haskell Expressions | `CoreEval.ExprP` | Type-erased expressions mapped to Haskell runtime |

**Sources:** [007_path.md:159-165]()

## Compiler Monad Structure

All compilation passes operate within the `CompilerMonad`, which provides error handling, state management, and IO capabilities:

```mermaid
graph TB
    A["CompilerMonad"] --> B["ExceptT Msg"]
    B --> C["StateT CompilerState"] 
    C --> D["IO"]
    
    E["CompilerState"] --> F["_fname: Maybe FilePath"]
    E --> G["_imports: [FilePath]"]
    E --> H["_src: Maybe L.Text"]
    E --> I["_ast: Maybe Syn.Module"]
    E --> J["_tenv: Env.Env"]
    E --> K["_kenv: Map Name Kind"]
    E --> L["_cenv: ClassEnv.ClassEnv"]
    E --> M["_cast: Maybe Core.Module"]
    E --> N["_flags: Flags.Flags"]
    E --> O["_venv: CoreEval.ValEnv"]
    E --> P["_denv: DataEnv.DataEnv"]
    E --> Q["_clenv: ClassEnv.ClassHier"]
```

**Sources:** [007_path.md:184-209]()

## Compilation Passes

### Pass Signatures

Each compilation pass has a specific type signature within the `CompilerM` monad:

```mermaid
graph LR
    A["parseP"] --> B["FilePath -> L.Text -> CompilerM Syn.Module"]
    C["dataP"] --> D["Syn.Module -> CompilerM Syn.Module"] 
    E["groupP"] --> F["Syn.Module -> CompilerM Syn.Module"]
    G["renameP"] --> H["Syn.Module -> CompilerM Syn.Module"]
    I["desugarP"] --> J["Syn.Module -> CompilerM Syn.Module"]
    K["inferP"] --> L["Syn.Module -> CompilerM Core.Module"]
    M["evalP"] --> N["Core.Module -> CompilerM ()"]
```

**Sources:** [007_path.md:218-226]()

### Pipeline Composition

The main module compilation function composes all passes using Kleisli composition:

```mermaid
graph LR
    A["modl"] --> B["parseP"]
    B --> C["dataP"]
    C --> D["groupP"]
    D --> E["renameP"]
    E --> F["desugarP"]  
    F --> G["inferP"]
    G --> H["evalP"]
    
    I["(>=>)"] -.-> J["Kleisli composition operator"]
```

The composition creates a single monadic pipeline: `parseP >=> dataP >=> groupP >=> renameP >=> desugarP >=> inferP >=> evalP`

**Sources:** [007_path.md:238-248]()

## Pass Details

### Frontend Processing

The initial passes operate on the `Frontend.Expr` representation:

- **parseP**: Lexical analysis and parsing from source text to untyped AST
- **dataP**: Data type declaration processing and validation  
- **groupP**: Function definition grouping and organization
- **renameP**: Variable renaming and scope resolution
- **desugarP**: Syntactic sugar elimination and pattern match compilation

### Core Generation

- **inferP**: Type inference and Core language generation using Hindley-Milner algorithm
- Creates explicitly typed `Core.Expr` with all type information resolved

### Evaluation

- **evalP**: Direct evaluation using PHOAS (Parametric Higher-Order Abstract Syntax)
- Maps Core expressions to Haskell expressions for runtime evaluation

**Sources:** [007_path.md:137-165]()

## Data Flow Architecture

The compiler maintains several environments that flow through the compilation state:

```mermaid
graph TB
    A["Source Input"] --> B["Parsing Environment"]
    B --> C["Type Environment (_tenv)"]
    C --> D["Kind Environment (_kenv)"] 
    D --> E["Class Environment (_cenv)"]
    E --> F["Data Environment (_denv)"]
    F --> G["Class Hierarchy (_clenv)"]
    G --> H["Value Environment (_venv)"]
    
    I["Frontend AST (_ast)"] --> J["Core AST (_cast)"]
    J --> K["Evaluation Result"]
    
    L["Compiler Flags (_flags)"] -.-> M["Pass Configuration"]
```

Each environment accumulates information as the program flows through the pipeline, enabling later passes to access the complete program context.

**Sources:** [007_path.md:195-208]()

## Error Handling and State Management

The `ExceptT Msg` layer provides structured error reporting throughout the pipeline, while `StateT CompilerState` maintains the accumulated compilation context. This design ensures that:

1. Errors can be caught and reported at any stage
2. Compilation state is preserved across pass boundaries  
3. Each pass can access the full program context
4. The pipeline can be extended with additional passes

**Sources:** [007_path.md:184-192]()

---

# Page: Frontend Processing

# Frontend Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [001_basics.md](001_basics.md)
- [007_path.md](007_path.md)
- [008_extended_parser.md](008_extended_parser.md)
- [chapter9/provenance/Pretty.hs](chapter9/provenance/Pretty.hs)

</details>



This document describes the first phase of the ProtoHaskell compiler pipeline, which transforms source code text into an untyped Abstract Syntax Tree (AST). Frontend Processing encompasses lexical analysis, parsing, and initial AST construction using the Alex lexer generator and Happy parser generator toolchain.

For information about the overall compiler architecture, see [Compiler Pipeline Overview](#4.1). For subsequent processing phases, see [Type Inference](#4.3) and [Core Language](#4.4).

## Overview

Frontend Processing is the initial stage of the compilation pipeline that converts raw source text into a structured representation. This phase operates on the source code before type checking and produces the `Frontend.Expr` AST that serves as input to later compiler phases.

**Pipeline Position**

```mermaid
graph LR
    A["Source Text<br/>(Text)"] --> B["Frontend Processing"]
    B --> C["Frontend AST<br/>(Frontend.Expr)"]
    C --> D["Type Inference"]
    D --> E["Core Language"]
    E --> F["Evaluation"]
    
    style B fill:#e8f5e8
```

Sources: [007_path.md:160-165]()

## Toolchain Architecture

The frontend processing relies on two specialized code generation tools that work together to create the lexer and parser components.

**Alex and Happy Toolchain**

```mermaid
graph TD
    A["Lexer.x<br/>(Alex Grammar)"] --> B["alex"]
    C["Parser.y<br/>(Happy Grammar)"] --> D["happy"]
    
    B --> E["Lexer.hs<br/>(Generated Haskell)"]
    D --> F["Parser.hs<br/>(Generated Haskell)"]
    
    G["Source Text"] --> E
    E --> H["Token Stream<br/>([Token])"]
    H --> F
    F --> I["Frontend AST<br/>(Syn.Module)"]
```

The toolchain generates Haskell modules from domain-specific language files:
- `Lexer.x` contains Alex grammar rules for tokenization
- `Parser.y` contains Happy production rules for parsing
- Generated `Lexer.hs` and `Parser.hs` modules handle the actual processing

Sources: [008_extended_parser.md:52-102]()

## Lexical Analysis

The lexer transforms source text into a stream of tokens using regular expressions defined in Alex grammar files.

**Token Definition Structure**

```mermaid
graph LR
    A["Source Characters"] --> B["Alex Patterns"]
    B --> C["Token Constructors"]
    C --> D["Token Stream"]
    
    E["TokenLet"] -.-> C
    F["TokenVar"] -.-> C
    G["TokenNum"] -.-> C
    H["TokenSym"] -.-> C
```

**Token Categories**

| Category | Examples | Token Constructor |
|----------|----------|-------------------|
| Keywords | `let`, `in`, `True`, `False` | `TokenLet`, `TokenIn`, `TokenTrue` |
| Literals | `42`, `'a'` | `TokenNum Int`, `TokenChar Char` |
| Identifiers | `foo`, `bar'` | `TokenSym String` |
| Operators | `+`, `->`, `=` | `TokenAdd`, `TokenArrow`, `TokenEq` |
| Delimiters | `(`, `)` | `TokenLParen`, `TokenRParen` |

The lexer handles whitespace sensitivity and comment filtering automatically:

```haskell
tokens :-
  $eol                          ;  -- ignore newlines
  $white+                       ;  -- ignore whitespace
  "#".*                         ;  -- ignore comments
  let                           { \s -> TokenLet }
  $digit+                       { \s -> TokenNum (read s) }
```

Sources: [008_extended_parser.md:160-191]()

## Parsing

The parser uses Happy production rules to transform token streams into AST structures. Happy generates LR parsers that can handle left-recursive grammars efficiently.

**Production Rule Structure**

```mermaid
graph TB
    A["Token Stream"] --> B["Happy Parser"]
    B --> C["Production Rules"]
    C --> D["AST Construction"]
    
    E["Expr : let VAR '=' Expr in Expr"] --> F["App (Lam $2 $6) $4"]
    G["Form : Form '+' Form"] --> H["Op Add $1 $3"]
    I["Atom : NUM"] --> J["Lit (LInt $1)"]
    
    C --> E
    C --> G  
    C --> I
```

**Grammar Hierarchy**

The parser implements a stratified grammar with clear precedence levels:

- **Expr**: Top-level expressions (let bindings, lambdas)
- **Form**: Binary operators with associativity
- **Fact**: Function application
- **Atom**: Atomic expressions (variables, literals, parenthesized expressions)

Sources: [008_extended_parser.md:270-297]()

## AST Construction

The parsing phase constructs a hierarchical AST representation using the `Frontend.Expr` type system.

**Frontend AST Structure**

```mermaid
graph TD
    A["Module"] --> B["[Decl]"]
    B --> C["FunDecl"]
    B --> D["DataDecl"]
    B --> E["TypeDecl"]
    B --> F["ClassDecl"]
    B --> G["InstDecl"]
    B --> H["FixityDecl"]
    
    C --> I["BindGroup"]
    I --> J["[Match]"]
    J --> K["[Pattern]"]
    J --> L["Expr"]
    
    L --> M["EApp"]
    L --> N["EVar"]
    L --> O["ELam"]
    L --> P["ELit"]
    L --> Q["ECase"]
```

**Core Expression Types**

The `Frontend.Expr` type captures the surface syntax of the language:

| Constructor | Purpose | Example |
|-------------|---------|---------|
| `EApp Expr Expr` | Function application | `f x` |
| `EVar Name` | Variable reference | `foo` |
| `ELam Name Expr` | Lambda abstraction | `\x -> x + 1` |
| `ELit Literal` | Literal values | `42`, `'a'` |
| `ECase Expr [Match]` | Pattern matching | `case x of ...` |
| `ELet Name Expr Expr` | Let binding | `let x = 1 in x` |

Sources: [007_path.md:814-826]()

## Compiler Monad Integration

Frontend processing operates within the `CompilerMonad` context, which tracks compilation state and handles errors.

**State Management**

```mermaid
graph LR
    A["CompilerState"] --> B["_src :: Maybe Text"]
    A --> C["_ast :: Maybe Syn.Module"]
    A --> D["_fname :: Maybe FilePath"]
    
    E["parseP :: FilePath -> Text -> CompilerM Syn.Module"] --> F["Updates _ast field"]
    G["Error Handling"] --> H["ExceptT Msg"]
```

The compiler state tracks:
- Source file path (`_fname`)
- Raw source text (`_src`) 
- Parsed AST (`_ast`)
- Compilation flags and environments

**Parse Function Signature**

```haskell
parseP :: FilePath -> L.Text -> CompilerM Syn.Module
```

This function represents the main entry point for frontend processing, taking source text and returning a structured module representation.

Sources: [007_path.md:194-209](), [007_path.md:218-226]()

## Advanced Features

Frontend processing includes several sophisticated features that handle complex language constructs.

**Indentation Sensitivity**

```mermaid
graph TB
    A["IParsec Monad"] --> B["ParseState"]
    B --> C["indents :: Column"]
    
    D["laidout combinator"] --> E["Captures indentation"]
    F["indentCmp function"] --> G["Guards based on column"]
    H["block parser"] --> I["Handles aligned syntax"]
```

The parser implements Haskell's offside rule using:
- Custom parser state tracking current indentation level
- Combinators that enforce indentation constraints
- Support for both braced and indented syntax

**Extensible Operators**

```mermaid
graph LR
    A["FixitySpec"] --> B["Fixity + Name"]
    B --> C["Parser State"]
    C --> D["buildExpressionParser"]
    D --> E["Custom Operator Table"]
    
    F["infixl 6 +"] --> A
    G["infixr 5 :"] --> A
```

The system supports user-defined operators by:
- Storing fixity declarations in parser state
- Dynamically building operator tables
- Supporting precedence and associativity specifications

Sources: [008_extended_parser.md:498-761]()

## Error Handling

Frontend processing includes comprehensive error reporting with source location tracking.

**Error Provenance System**

```mermaid
graph TB
    A["Source Location"] --> B["Loc datatype"]
    B --> C["NoLoc | Located Int"]
    
    D["AST Nodes"] --> E["Carry location info"]
    E --> F["Type error reporting"]
    
    G["parseError function"] --> H["Shows syntax context"]
    I["Position tracking"] --> J["Column/line numbers"]
```

The error system provides:
- Precise source location tracking in AST nodes
- Context-aware syntax error messages
- Integration with type checker for provenance tracking

Sources: [008_extended_parser.md:303-495]()

---

# Page: Type Inference

# Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [006_hindley_milner.md](006_hindley_milner.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [chapter7/poly_constraints/poly.cabal](chapter7/poly_constraints/poly.cabal)
- [chapter7/poly_constraints/src/Infer.hs](chapter7/poly_constraints/src/Infer.hs)
- [chapter7/poly_constraints/test.ml](chapter7/poly_constraints/test.ml)

</details>



## Purpose and Scope

The Type Inference system implements the Hindley-Milner type inference algorithm for the ProtoHaskell compiler. This system automatically deduces the most general (principal) types for expressions without requiring explicit type annotations, using constraint generation and unification. The implementation is split into two phases: constraint generation during AST traversal, and constraint solving via unification.

For information about the broader compiler pipeline, see [Compiler Pipeline Overview](#4.1). For details about the Core language that receives typed expressions, see [Core Language](#4.4).

## System Architecture

The type inference system consists of two primary monads and a constraint solving pipeline:

### Type Inference Pipeline

```mermaid
graph TD
    A["Expr (Frontend AST)"] --> B["infer function"]
    B --> C["Constraint Generation"]
    C --> D["Type + Constraints"]
    D --> E["Constraint Solver"]
    E --> F["Most General Unifier"]
    F --> G["Principal Type Scheme"]
    
    H["Fresh Variable Supply"] --> B
    I["Type Environment"] --> B
    
    J["Substitutable typeclass"] --> E
    K["Unification Algorithm"] --> E
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#e8f5e8
```

Sources: [006_hindley_milner.md:240-260](), [chapter7/poly_constraints/src/Infer.hs:96-118]()

### Monad Architecture

```mermaid
graph TB
    subgraph "Type Inference Monads"
        A["Infer Monad<br/>ReaderT Env (StateT InferState (Except TypeError))"]
        B["Solve Monad<br/>ExceptT TypeError Identity"]
    end
    
    subgraph "Infer Components"
        C["Env (TypeEnv)<br/>Reader Environment"]
        D["InferState<br/>Fresh Variable Counter"]
        E["TypeError<br/>Error Handling"]
    end
    
    subgraph "Solve Components"
        F["Unifier<br/>(Subst, [Constraint])"]
        G["Constraint<br/>(Type, Type) pairs"]
    end
    
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
```

Sources: [chapter7/poly_constraints/src/Infer.hs:30-51]()

## Core Data Types

| Type | Purpose | Definition Location |
|------|---------|-------------------|
| `Constraint` | Type equality constraint | [chapter7/poly_constraints/src/Infer.hs:46]() |
| `Subst` | Type variable substitution | [chapter7/poly_constraints/src/Infer.hs:53]() |
| `Unifier` | Substitution with remaining constraints | [chapter7/poly_constraints/src/Infer.hs:48]() |
| `InferState` | Fresh variable counter | [chapter7/poly_constraints/src/Infer.hs:40]() |
| `TypeError` | Type error variants | [chapter7/poly_constraints/src/Infer.hs:86-91]() |

### Substitutable Typeclass

The `Substitutable` typeclass enables applying type substitutions across different data structures:

```mermaid
graph TD
    A["Substitutable typeclass"] --> B["apply :: Subst -> a -> a"]
    A --> C["ftv :: a -> Set TVar"]
    
    D["Type instance"] --> A
    E["Scheme instance"] --> A
    F["Constraint instance"] --> A
    G["[a] instance"] --> A
    H["Env instance"] --> A
    
    style A fill:#f9f9f9
```

Sources: [chapter7/poly_constraints/src/Infer.hs:56-84]()

## Constraint Generation Process

The `infer` function traverses expressions bottom-up, generating type constraints:

### Expression Type Rules

```mermaid
flowchart TD
    A["infer :: Expr -> Infer (Type, [Constraint])"] --> B["Pattern Match on Expr"]
    
    B --> C["Lit (LInt/LBool)<br/>Return base type, no constraints"]
    B --> D["Var x<br/>Lookup in environment, instantiate scheme"]
    B --> E["Lam x e<br/>Fresh var for parameter, infer body"]
    B --> F["App e1 e2<br/>Infer both, create function constraint"]
    B --> G["Let x e1 e2<br/>Infer e1, generalize, infer e2"]
    B --> H["Op/If/Fix<br/>Create appropriate constraints"]
    
    I["Fresh variable generation"] --> E
    I --> F
    I --> G
    I --> H
    
    style A fill:#f9f9f9
    style I fill:#e8f5e8
```

Sources: [chapter7/poly_constraints/src/Infer.hs:163-211]()

### Key Constraint Generation Examples

- **Application (`App e1 e2`)**: Creates constraint `(t1, t2 `TArr` tv)` where `tv` is fresh
- **Lambda (`Lam x e`)**: Extends environment with `x : tv` where `tv` is fresh
- **Let (`Let x e1 e2`)**: Generalizes `e1`'s type before adding to environment for `e2`

Sources: [chapter7/poly_constraints/src/Infer.hs:177-191]()

## Constraint Solving

The constraint solver uses Robinson's unification algorithm to find the most general unifier:

### Unification Algorithm

```mermaid
graph TD
    A["solver :: Unifier -> Solve Subst"] --> B["Pattern match constraints"]
    
    B --> C["Empty list<br/>Return current substitution"]
    B --> D["(t1, t2) :: rest<br/>Unify t1 with t2"]
    
    D --> E["unifies :: Type -> Type -> Solve Subst"]
    
    E --> F["Both same<br/>Return empty subst"]
    E --> G["TVar v and Type t<br/>bind v t"]
    E --> H["TArr types<br/>unifyMany recursively"]
    E --> I["Different constructors<br/>UnificationFail"]
    
    J["occursCheck"] --> G
    K["compose substitutions"] --> D
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style J fill:#e8f5e8
```

Sources: [chapter7/poly_constraints/src/Infer.hs:267-281]()

### Occurs Check

The occurs check prevents infinite types by ensuring a type variable doesn't occur in the type it's being unified with:

```mermaid
graph LR
    A["occursCheck :: TVar -> Type -> Bool"] --> B["Check if TVar ∈ ftv(Type)"]
    B --> C["True: InfiniteType error"]
    B --> D["False: Safe to bind"]
    
    style A fill:#f9f9f9
    style C fill:#ffebee
    style D fill:#e8f5e8
```

Sources: [chapter7/poly_constraints/src/Infer.hs:280-281](), [006_hindley_milner.md:441-465]()

## Polymorphism Support

### Generalization and Instantiation

```mermaid
graph TD
    A["generalize :: Env -> Type -> Scheme"] --> B["Find free type variables not in environment"]
    B --> C["Create Forall scheme"]
    
    D["instantiate :: Scheme -> Infer Type"] --> E["Create fresh variables for quantified vars"]
    E --> F["Apply substitution to scheme body"]
    
    G["Let binding inference"] --> A
    H["Variable lookup"] --> D
    
    I["closeOver :: Type -> Scheme"] --> J["normalize variable names"]
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [chapter7/poly_constraints/src/Infer.hs:147-156](), [chapter7/poly_constraints/src/Infer.hs:218-232]()

## Top-Level Inference

The `inferTop` function processes multiple declarations sequentially:

```mermaid
graph TD
    A["inferTop :: Env -> [(String, Expr)] -> Either TypeError Env"] --> B["Process declarations sequentially"]
    
    B --> C["inferExpr for each declaration"]
    C --> D["Add inferred scheme to environment"]
    D --> E["Continue with updated environment"]
    
    F["Empty list"] --> G["Return final environment"]
    H["Type error"] --> I["Propagate error"]
    
    style A fill:#f9f9f9
    style C fill:#e8f5e8
```

Sources: [chapter7/poly_constraints/src/Infer.hs:212-216]()

## Error Handling

The `TypeError` data type covers all possible type inference failures:

| Error Type | Cause | Example |
|------------|-------|---------|
| `UnificationFail` | Incompatible types | `Int` vs `Bool` |
| `InfiniteType` | Occurs check violation | `a ~ a -> b` |
| `UnboundVariable` | Variable not in scope | Referencing undefined `x` |
| `UnificationMismatch` | Arity mismatch | Different list lengths |

Sources: [chapter7/poly_constraints/src/Infer.hs:86-91]()

## Integration with Compiler Pipeline

The type inference system integrates with other compiler components:

```mermaid
graph LR
    A["Frontend.Expr<br/>(Untyped AST)"] --> B["Type Inference"]
    B --> C["Typed Expression<br/>+ Principal Type"]
    C --> D["Core Language<br/>Translation"]
    
    E["Type Environment<br/>(from previous declarations)"] --> B
    F["Kind System<br/>(for higher-kinded types)"] --> B
    
    style B fill:#f9f9f9
    style C fill:#e8f5e8
```

Sources: [chapter7/poly_constraints/src/Infer.hs:102-118]()

The system provides both `inferExpr` for single expressions and `constraintsExpr` for debugging, exposing the internal constraint generation and solving process for analysis.

Sources: [chapter7/poly_constraints/src/Infer.hs:109-118]()

---

# Page: Core Language

# Core Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [001_basics.md](001_basics.md)
- [005_evaluation.md](005_evaluation.md)
- [007_path.md](007_path.md)
- [chapter6/io.hs](chapter6/io.hs)
- [chapter6/phoas.hs](chapter6/phoas.hs)
- [chapter9/.gitkeep](chapter9/.gitkeep)

</details>



The Core Language is the intermediate representation used within the ProtoHaskell compiler after desugaring and type checking. It serves as the explicitly typed, simplified form of the program before evaluation or further compilation. For information about the frontend processing that produces Core, see [Frontend Processing](#4.2). For details about type inference that generates the explicit types, see [Type Inference](#4.3). For information about evaluation of Core expressions, see [Evaluation and Interpretation](#4.5).

## System-F Based Representation

The Core Language is based on System-F, a polymorphic lambda calculus that provides the theoretical foundation for the intermediate representation. Unlike GHC's Core which includes many extensions (coercions, equalities, roles), ProtoHaskell uses a simplified System-F variant focused on essential language constructs.

### Core Expression Structure

The Core language consists of a small set of expression constructors that capture all the essential computation patterns after desugaring:

```mermaid
graph TD
    A["Expr"] --> B["App Expr Expr<br/>Function Application"]
    A --> C["Var Var<br/>Variable Reference"]  
    A --> D["Lam Name Type Expr<br/>Lambda Abstraction"]
    A --> E["Case Expr [Alt]<br/>Pattern Matching"]
    A --> F["Let Bind Expr<br/>Let Binding"]
    A --> G["Lit Literal<br/>Literal Values"]
    A --> H["Placeholder Name Type<br/>Typed Holes"]
    
    I["Var"] --> J["Id Name Type<br/>Term Variable"]
    I --> K["TyVar Name Kind<br/>Type Variable"]
    
    C --> I
```

**Core Expression Constructors**

Sources: [007_path.md:554-567]()

### Type System Representation

The Core language includes explicit type annotations and a complete type system representation:

```mermaid
graph TD
    A["Type"] --> B["TVar TVar<br/>Type Variable"]
    A --> C["TCon TyCon<br/>Type Constructor"]
    A --> D["TApp Type Type<br/>Type Application"]
    A --> E["TArr Type Type<br/>Function Type"]
    A --> F["TForall [Pred] [TVar] Type<br/>Polymorphic Type"]
    
    G["Kind"] --> H["KStar<br/>Type of Types"]
    G --> I["KArr Kind Kind<br/>Higher-Kinded Types"]
    G --> J["KPrim<br/>Primitive Kinds"]
    G --> K["KVar Name<br/>Kind Variables"]
```

**Type and Kind Representation**

Sources: [007_path.md:572-584]()

## Position in Compiler Pipeline

The Core Language occupies a central position in the ProtoHaskell compilation pipeline, serving as the bridge between high-level frontend syntax and evaluation:

```mermaid
graph LR
    A["Source Text<br/>Text.Text"] --> B["Frontend AST<br/>Frontend.Expr"]
    B --> C["Core IR<br/>Core.Expr"]
    C --> D["PHOAS<br/>CoreEval.ExprP"]
    D --> E["Evaluation<br/>Haskell Runtime"]
    
    F["Parsing"] --> A
    G["Desugaring<br/>Type Inference"] --> B
    H["Type Elaboration<br/>Dictionary Passing"] --> C
    I["PHOAS Transform"] --> D
    
    B -.-> F
    C -.-> G
    D -.-> H
    E -.-> I
```

**Core Language in Compilation Pipeline**

Sources: [007_path.md:143-165](), [007_path.md:182-248]()

## Transformation from Frontend to Core

The transformation from Frontend expressions to Core involves several key processes:

### Pattern Match Desugaring

Complex pattern matching constructs are transformed into simple case expressions:

**Multiple Equations Example:**
- Frontend: Multiple function definitions for `xor`  
- Core: Nested case expressions with single-level pattern matching

**Constructor Pattern Example:**
- Frontend: Pattern matching in function parameters
- Core: Case expressions in function body

**Nested Pattern Example:**  
- Frontend: `Just (Just y) -> y`
- Core: Two nested case expressions, each scrutinizing one level

Sources: [007_path.md:419-490]()

### Type Elaboration

The Core language makes all type information explicit:

```mermaid
graph LR
    A["Frontend<br/>Implicit Types"] --> B["Type Inference<br/>Constraint Generation"]
    B --> C["Type Checking<br/>Constraint Solving"] 
    C --> D["Core<br/>Explicit Types"]
    
    E["Pattern Match<br/>Desugaring"] --> A
    F["Dictionary Passing<br/>Typeclass Translation"] --> D
    
    A -.-> E
    D -.-> F
```

**Type Elaboration Process**

Sources: [007_path.md:660-674]()

### Typeclass Dictionary Passing

Typeclass constraints are translated into explicit dictionary parameters and applications:

- Typeclass methods become selector functions
- Instance declarations generate dictionary constructors  
- Overloaded functions receive implicit dictionary parameters
- Dictionary passing makes polymorphism explicit

Sources: [007_path.md:595-659]()

## Relationship to Evaluation

The Core language is designed to facilitate evaluation through transformation to PHOAS (Parametric Higher Order Abstract Syntax):

### PHOAS Transformation

Core expressions are transformed into PHOAS form for evaluation:

```mermaid
graph LR
    A["Core.Expr<br/>Explicitly Typed"] --> B["CoreEval.ExprP<br/>PHOAS Form"]
    B --> C["Haskell Functions<br/>Direct Evaluation"]
    
    D["Lambda Expressions<br/>Core.Lam"] --> E["Haskell Lambdas<br/>ExprP.LamP"]
    F["Variable References<br/>Core.Var"] --> G["Haskell Variables<br/>ExprP.VarP"]
    H["Function Application<br/>Core.App"] --> I["Haskell Application<br/>ExprP.AppP"]
    
    A -.-> D
    A -.-> F  
    A -.-> H
    B -.-> E
    B -.-> G
    B -.-> I
```

**Core to PHOAS Transformation**

Sources: [005_evaluation.md:349-441](), [chapter6/phoas.hs:1-46]()

### Evaluation Model

The PHOAS representation allows direct evaluation using Haskell's runtime system, providing lazy evaluation semantics and efficient execution of Core expressions.

Sources: [005_evaluation.md:420-441](), [007_path.md:703-730]()

## Internal Type Checking

The Core language includes an internal type checker that can verify the correctness of generated Core expressions:

- **Type Safety**: Ensures all expressions are well-typed
- **Debugging**: Catches optimization and desugaring bugs  
- **Validation**: Verifies compiler correctness during development
- **Error Detection**: Identifies invalid intermediate code generation

This internal type checker serves as a crucial debugging tool during compiler development and helps ensure the correctness of the transformation passes.

Sources: [007_path.md:585-590]()

---

# Page: Evaluation and Interpretation

# Evaluation and Interpretation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [001_basics.md](001_basics.md)
- [005_evaluation.md](005_evaluation.md)
- [007_path.md](007_path.md)
- [chapter6/io.hs](chapter6/io.hs)
- [chapter6/phoas.hs](chapter6/phoas.hs)
- [chapter9/.gitkeep](chapter9/.gitkeep)

</details>



This page covers the evaluation and interpretation subsystem of the ProtoHaskell compiler, which directly evaluates Core language expressions using Parametric Higher Order Abstract Syntax (PHOAS). This is the final stage of the compiler pipeline that executes the program.

For information about the Core language representation that feeds into this evaluation stage, see [Core Language](#4.4). For details about the overall compiler architecture and pipeline, see [Compiler Pipeline Overview](#4.1).

## Purpose and Scope

The evaluation and interpretation system takes Core expressions (represented as `Core.Expr`) and evaluates them directly using PHOAS transformation. This allows ProtoHaskell programs to be executed interactively without requiring compilation to native code. The evaluator exploits Haskell's own evaluation mechanism and runtime to provide lazy evaluation semantics.

## Compiler Pipeline Integration

The evaluation stage is the final transformation in the ProtoHaskell compiler pipeline:

```mermaid
graph LR
    A["Core.Expr"] --> B["CoreEval.ExprP"]
    B --> C["Direct Evaluation"]
    C --> D["Runtime Values"]
    
    A --> E["PHOAS Transform"]
    E --> B
    B --> F["Haskell Runtime"]
    F --> D
```

Sources: [007_path.md:159-165](), [007_path.md:194-208]()

The compiler state maintains a value environment (`CoreEval.ValEnv`) that tracks runtime values during interactive evaluation:

| Component | Type | Purpose |
|-----------|------|---------|
| Value Environment | `CoreEval.ValEnv Core.Expr` | Stores evaluated expressions for REPL |
| PHOAS Representation | `CoreEval.ExprP` | Parameterized higher-order abstract syntax |
| Evaluation Function | `evalP` | Transforms Core to executable values |

## PHOAS Representation

The evaluation system uses Parametric Higher Order Abstract Syntax (PHOAS) to represent expressions. This encoding maps lambda expressions in the source language directly onto Haskell lambda expressions:

```mermaid
graph TD
    A["ExprP a"] --> B["VarP a"]
    A --> C["AppP (ExprP a) (ExprP a)"]
    A --> D["LamP (a -> ExprP a)"]
    A --> E["LitP Integer"]
    A --> F["GlobalP Name"]
    A --> G["EffectP a"]
    
    H["Expr"] --> I["forall a. ExprP a"]
    I --> A
```

Sources: [chapter6/phoas.hs:3-8](), [chapter6/io.hs:7-14]()

Key characteristics of the PHOAS representation:

- **Parameterized**: The type parameter `a` represents the variable binding type
- **Higher-order**: Lambda expressions are represented as Haskell functions
- **Existential**: The `Expr` newtype wraps the parameterized expression under a universal quantifier
- **Variable-free**: No explicit variable constructor - variables are values in the host language

## Evaluation Mechanism

The evaluation process transforms PHOAS expressions into runtime values by exploiting Haskell's evaluation mechanism:

```mermaid
graph TD
    A["eval :: Expr -> Value"] --> B["unExpr :: forall a. ExprP a"]
    B --> C["ev :: ExprP a -> Value"]
    
    C --> D["LamP f -> VFun(ev . f)"]
    C --> E["VarP v -> v"]
    C --> F["AppP e1 e2 -> fromVFun (ev e1) (ev e2)"]
    C --> G["LitP n -> VLit n"]
    
    H["Value"] --> I["VLit Integer"]
    H --> J["VFun (Value -> Value)"]
    H --> K["VEffect (IO Value)"]
    H --> L["VChar Char"]
    H --> M["VUnit"]
```

Sources: [chapter6/phoas.hs:23-28](), [chapter6/io.hs:78-86]()

The evaluation function delegates to Haskell's runtime:
- **Lambda evaluation**: Creates Haskell closures (`VFun`)
- **Application**: Uses Haskell function application
- **Variables**: Direct value substitution
- **Literals**: Wrapped primitive values

## IO Effects Integration

The evaluation system supports IO effects through effect embedding, allowing ProtoHaskell programs to perform side effects:

```mermaid
graph TD
    A["IO Integration"] --> B["VEffect (IO Value)"]
    B --> C["Primitive Operations"]
    C --> D["putChar#"]
    C --> E["getChar#"]
    C --> F["bindIO#"]
    C --> G["thenIO#"]
    C --> H["returnIO#"]
    
    I["Effect Composition"] --> J["bindIO :: Value -> Value -> Value"]
    I --> K["thenIO :: Value -> Value -> Value"]
    I --> L["returnIO :: Value -> Value"]
    
    M["Execution"] --> N["run :: Expr -> IO ()"]
    N --> O["fromVEff :: Value -> IO Value"]
```

Sources: [chapter6/io.hs:54-76](), [chapter6/io.hs:93-94]()

Effect operations are implemented as primitive functions:
- **Monadic binding**: `bindIO#` sequences computations with value passing
- **Sequencing**: `thenIO#` sequences computations discarding intermediate values  
- **Lifting**: `returnIO#` lifts pure values into IO context
- **Character IO**: `putChar#` and `getChar#` for basic character-based IO

## Evaluation Strategies

The PHOAS evaluation implements call-by-need (lazy) evaluation by leveraging Haskell's lazy evaluation model:

| Strategy | Implementation | Characteristics |
|----------|---------------|-----------------|
| **Call-by-need** | Haskell runtime | Thunks created automatically, shared evaluation |
| **Non-strict** | Lazy evaluation | Diverging terms may not be evaluated |
| **Graph reduction** | GHC runtime | Shared subexpressions, memory efficient |

Sources: [005_evaluation.md:184-206](), [001_basics.md:248-308]()

This allows ProtoHaskell programs to work with infinite data structures and provides the same evaluation semantics as Haskell:

```mermaid
graph LR
    A["Unevaluated Expression"] --> B["Thunk Creation"]
    B --> C["Demand-driven Evaluation"]
    C --> D["Value Sharing"]
    D --> E["Subsequent References"]
    E --> F["No Re-evaluation"]
```

## Interactive Evaluation

The evaluation system integrates with the REPL for interactive program execution:

```mermaid
graph TD
    A["REPL Input"] --> B["Core Expression"]
    B --> C["PHOAS Transform"]
    C --> D["eval :: Expr -> Value"]
    D --> E["Value Display"]
    
    F["CompilerState"] --> G["_venv :: CoreEval.ValEnv"]
    G --> H["Persistent Environment"]
    H --> I["Accumulated Bindings"]
```

Sources: [007_path.md:211-214](), [007_path.md:194-208]()

The interactive evaluation maintains state across REPL sessions, allowing users to:
- Evaluate expressions incrementally
- Build up complex programs interactively
- Inspect intermediate values and types
- Debug evaluation behavior

Sources: [007_path.md:159-165](), [chapter6/phoas.hs:1-46](), [chapter6/io.hs:1-105](), [005_evaluation.md:349-441]()

---

# Page: Advanced Language Features

# Advanced Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [008_extended_parser.md](008_extended_parser.md)
- [009_datatypes.md](009_datatypes.md)
- [chapter9/provenance/Pretty.hs](chapter9/provenance/Pretty.hs)
- [css/style.css](css/style.css)

</details>



This section covers sophisticated language features that extend beyond basic functional programming constructs. These features enable more expressive syntax, better error reporting, and advanced type system capabilities within the ProtoHaskell compiler implementation.

The material includes advanced parsing techniques using Alex and Happy generators, algebraic data type implementations with pattern matching compilation, type error provenance tracking, and extensible operator systems. For basic parsing concepts using parser combinators, see [Parsing Theory](#3.3). For fundamental type system concepts, see [Type Systems](#3.2).

## Parsing Architecture Evolution

The ProtoHaskell compiler implements two distinct parsing approaches: parser combinators for prototyping and LR parsing via Alex/Happy for production use.

### Parser Combinator vs LR Parser Comparison

```mermaid
graph TB
    subgraph "Parser Combinator Approach"
        A[Source Code] --> B["NanoParsec Library"]
        B --> C["Top-Down LL(k)"]
        C --> D["Backtracking with 'try'"]
        D --> E["Direct AST Construction"]
        E --> F["Frontend.Expr"]
    end
    
    subgraph "Alex/Happy Approach"
        G[Source Code] --> H["Alex Lexer Generator"]
        H --> I["Token Stream"]
        I --> J["Happy Parser Generator"]
        J --> K["Bottom-Up LR"]
        K --> L["Production Rules"]
        L --> M["Syntax.Expr"]
    end
    
    subgraph "Capabilities"
        N["Left Recursion Handling"]
        O["Error Recovery"]
        P["Performance"]
        Q["Operator Precedence"]
    end
    
    K --> N
    K --> O
    K --> P
    J --> Q
    
    style A fill:#f9f9f9
    style G fill:#f9f9f9
    style F fill:#e8f5e8
    style M fill:#e8f5e8
```

Sources: [008_extended_parser.md:10-50]()

### Alex Lexer Architecture

The lexer transforms source code into a structured token stream using regular expression patterns defined in Alex syntax.

```mermaid
graph LR
    subgraph "Alex Token Generation"
        A["Source String"] --> B["alexScanTokens"]
        B --> C["Token Stream"]
        C --> D["TokenLet | TokenTrue | TokenNum Int | TokenSym String"]
    end
    
    subgraph "Token Definitions"
        E["$digit = 0-9"]
        F["$alpha = [a-zA-Z]"]
        G["let → TokenLet"]
        H["$digit+ → TokenNum"]
        I["$alpha[$alpha $digit]* → TokenSym"]
    end
    
    E --> B
    F --> B
    G --> B
    H --> B
    I --> B
    
    style A fill:#f9f9f9
    style D fill:#e8f5e8
```

Sources: [008_extended_parser.md:113-191]()

## Type Error Provenance System

Advanced error reporting tracks the flow of type information through the compiler pipeline to provide precise error locations.

### Provenance Tracking Implementation

```mermaid
graph TB
    subgraph "AST with Location Information"
        A["Expr"] --> B["Var Loc Name"]
        A --> C["App Loc Expr Expr"]
        A --> D["Lam Loc Name Expr"]
        A --> E["Lit Loc Int"]
    end
    
    subgraph "Type System Integration"
        F["Type"] --> G["TVar Loc TVar"]
        F --> H["TCon Loc Name"]
        F --> I["TArr Loc Type Type"]
    end
    
    subgraph "Error Generation"
        J["unifies t1 t2"] --> K["UnificationFail t1 (getLoc t1) t2 (getLoc t2)"]
        K --> L["TypeError with precise locations"]
    end
    
    B --> G
    C --> H
    D --> I
    G --> J
    H --> J
    I --> J
    
    style L fill:#ffebee
```

The `Loc` datatype captures position information that flows through type inference:

| Location Type | Purpose | Implementation |
|---------------|---------|----------------|
| `NoLoc` | Default uninitialized location | Used for built-in types |
| `Located Int` | Source line number | Attached during parsing |

Sources: [008_extended_parser.md:368-494](), [chapter9/provenance/Pretty.hs:47-77]()

## Algebraic Data Type System

ProtoHaskell implements a complete algebraic data type system supporting both sum and product types with efficient memory layouts.

### ADT Mathematical Foundation

```mermaid
graph TD
    subgraph "Type Algebra"
        A["Unit = 1"] --> B["Product (a * b)"]
        C["Empty = 0"] --> D["Sum (a + b)"]
        E["Exponential (a^b)"] --> F["Function Types"]
    end
    
    subgraph "Haskell Representations"
        B --> G["(a, b)"]
        D --> H["Either a b"]
        F --> I["a -> b"]
    end
    
    subgraph "Constructor Operations"
        J["Inl :: a -> a + b"] --> K["Left Injection"]
        L["Inr :: b -> a + b"] --> M["Right Injection"]
        N["fst :: a * b -> a"] --> O["Product Projection"]
        P["snd :: a * b -> b"] --> Q["Product Projection"]
    end
    
    G --> N
    G --> P
    H --> J
    H --> L
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
```

Sources: [009_datatypes.md:7-96]()

### Memory Layout and C Representation

The compiler generates efficient C representations for algebraic data types using tagged unions:

```mermaid
graph LR
    subgraph "Haskell ADT"
        A["data Option a = None | Some a"]
    end
    
    subgraph "C Memory Layout"
        B["typedef struct {"] --> C["enum { NONE, SOME } tag;"]
        C --> D["union { void *none; int some; } value;"]
        D --> E["} Option;"]
    end
    
    subgraph "Pattern Matching"
        F["case x of"] --> G["None -> ..."]
        F --> H["Some a -> ..."]
    end
    
    subgraph "C Switch Statement"
        I["switch (t.tag) {"] --> J["case NONE: ..."]
        I --> K["case SOME: ..."]
    end
    
    A --> B
    F --> I
    G --> J
    H --> K
    
    style A fill:#e8f5e8
    style E fill:#fff3e0
```

Sources: [009_datatypes.md:138-186]()

## Pattern Matching Compilation

The compiler transforms high-level pattern matching into efficient low-level code through systematic desugaring.

### Pattern Scrutiny Translation

```mermaid
graph TB
    subgraph "High-Level Pattern Matching"
        A["eval :: T -> Int"] --> B["eval x = case x of"]
        B --> C["Add a b -> eval a + eval b"]
        B --> D["Mul a b -> eval a * eval b"]
        B --> E["Num a -> a"]
    end
    
    subgraph "Generated C Code"
        F["int eval(Expr t)"] --> G["switch (t.tag) {"]
        G --> H["case ADD: return eval(*t.node.left) + eval(*t.node.right);"]
        G --> I["case MUL: return eval(*t.node.left) * eval(*t.node.right);"]
        G --> J["case NUM: return t.value;"]
    end
    
    subgraph "Data Structure"
        K["typedef struct T {"] --> L["enum { ADD, MUL, NUM } tag;"]
        L --> M["union { struct { struct T *left, *right; } node; int value; };"]
        M --> N["} Expr;"]
    end
    
    A --> F
    C --> H
    D --> I
    E --> J
    K --> G
    
    style A fill:#e8f5e8
    style F fill:#fff3e0
    style N fill:#f9f9f9
```

Sources: [009_datatypes.md:191-248]()

## Indentation-Sensitive Parsing

ProtoHaskell implements Haskell's layout rule using Parsec state monads to track indentation levels.

### Layout Rule Implementation

```mermaid
graph TD
    subgraph "Parser State Management"
        A["IParsec a = Parsec Text ParseState a"] --> B["ParseState { indents :: Column }"]
        B --> C["laidout :: Parser a -> Parser a"]
        C --> D["indentCmp :: (Column -> Column -> Bool) -> Parser ()"]
    end
    
    subgraph "Layout Combinators"
        E["indented = indentCmp (>)"] --> F["Block (indented)"]
        G["align = indentCmp (==)"] --> H["Block (same indentation)"]
        I["block p = laidout (many (align >> p))"] --> J["Vertical alignment"]
    end
    
    subgraph "Optional Layout"
        K["maybeBraces p = braces (endBy p semi) <|> block p"] --> L["{ explicit } | implicit"]
    end
    
    D --> E
    D --> G
    F --> I
    H --> I
    I --> K
    
    style B fill:#f9f9f9
    style L fill:#e8f5e8
```

Sources: [008_extended_parser.md:496-614]()

## Extensible Operator System  

The parser supports runtime operator definition with custom precedence and associativity through dynamic parser table generation.

### Operator Definition Pipeline

```mermaid
graph LR
    subgraph "Fixity Specifications"
        A["data FixitySpec"] --> B["fixityFix :: Fixity"]
        A --> C["fixityName :: String"]
        D["data Fixity = Infix Assoc Int | Prefix Int | Postfix Int"]
    end
    
    subgraph "Parser State"
        E["ParseState { fixities :: [FixitySpec] }"] --> F["addOperator :: FixitySpec -> Parser ()"]
        F --> G["modifyState"]
    end
    
    subgraph "Dynamic Table Generation"
        H["mkTable :: [FixitySpec] -> [[Operator]]"] --> I["groupBy fixityPrec"]
        I --> J["sortBy precedence"]
        J --> K["buildExpressionParser"]
    end
    
    subgraph "Default Operators"
        L["defaultOps = [ FixitySpec (Infix L 6) '+' ]"] --> E
    end
    
    B --> E
    C --> E
    E --> H
    L --> H
    K --> M["Dynamic Infix Parsing"]
    
    style M fill:#e8f5e8
```

Sources: [008_extended_parser.md:615-762]()

### Precedence and Associativity Table

| Operator | Precedence | Associativity | Example Usage |
|----------|------------|---------------|---------------|
| `+`, `-` | 6 | Left | `a + b + c ≡ (a + b) + c` |
| `*`, `/` | 7 | Left | `a * b * c ≡ (a * b) * c` |
| `:` | 5 | Right | `a : b : c ≡ a : (b : c)` |
| `==`, `/=` | 4 | Non-associative | `a == b == c` is invalid |

Sources: [008_extended_parser.md:677-693]()

## GHC.Generics Integration

The system provides generic programming capabilities through automatic derivation of type class instances using GHC's generic representation.

### Generic Representation System

```mermaid
graph TB
    subgraph "Generic Type Classes"
        A["class Generic a"] --> B["type family Rep a :: * -> *"]
        A --> C["to :: a -> Rep a x"]
        A --> D["from :: Rep a x -> a"]
    end
    
    subgraph "Representation Types"
        E["V1 -- Void"] --> F["Datatypes without constructors"]
        G["U1 -- Unit"] --> H["Constructors without arguments"]
        I["K1 -- Constants"] --> J["Additional parameters"]
        K[":*: -- Products"] --> L["Multiple arguments"]
        M[":+: -- Sums"] --> N["Choice between constructors"]
    end
    
    subgraph "Automatic Derivation"
        O["instance GEq a => GEq (Maybe a)"] --> P["Derived from (:+:) and (:*:)"]
        Q["geq (Just 'a') (Just 'a') -- True"] --> R["Generic equality"]
    end
    
    B --> E
    B --> G
    B --> I
    B --> K
    B --> M
    O --> Q
    
    style P fill:#e8f5e8
    style R fill:#e8f5e8
```

Sources: [009_datatypes.md:253-343]()

The generic derivation mechanism enables automatic generation of type class instances by analyzing the structure of algebraic data types through their sum-of-products representation.

Sources: [009_datatypes.md:287-343](), [008_extended_parser.md:1-793](), [chapter9/provenance/Pretty.hs:1-90]()

---

# Page: Advanced Parsing

# Advanced Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [008_extended_parser.md](008_extended_parser.md)
- [chapter9/provenance/Pretty.hs](chapter9/provenance/Pretty.hs)

</details>



This document covers sophisticated parsing techniques that extend beyond basic parser combinators, including professional-grade lexer/parser generation tools, enhanced error reporting with source location tracking, indentation-sensitive parsing, and extensible operator systems. These features bridge the gap between toy parsers and production compiler frontends.

For basic parsing concepts and parser combinators, see [3.3](#3.3). For the overall compiler pipeline integration, see [4.2](#4.2).

## Parser Generator Toolchain

The transition from parser combinators to generated parsers addresses fundamental limitations with left-recursive grammars and provides more efficient parsing for complex languages.

### Alex and Happy Integration

The parsing infrastructure uses two complementary tools:

- **Alex**: Lexer generator that produces efficient tokenizers from regex-like specifications
- **Happy**: Parser generator that creates LR parsers from grammar specifications

```mermaid
graph TD
    A["Lexer.x"] --> B["alex"]
    C["Parser.y"] --> D["happy"] 
    B --> E["Lexer.hs"]
    D --> F["Parser.hs"]
    E --> G["scanTokens :: String -> [Token]"]
    F --> H["expr :: [Token] -> Expr"]
    G --> H
    H --> I["Frontend AST"]
    
    J["Haskell Code Blocks"] --> A
    J --> C
    K["Alex Grammar Rules"] --> A
    L["Happy Production Rules"] --> C
```

**Parsing Pipeline Architecture**

The toolchain generates Haskell modules that integrate seamlessly with the compiler pipeline. The `%wrapper "basic"` directive in Alex and `%monad { Except String }` in Happy establish the parsing context.

Sources: [008_extended_parser.md:49-112]()

### Token Stream Processing

Alex generates lexical analyzers that convert source text into structured token streams:

```mermaid
graph LR
    A["Source Text"] --> B["alexScanTokens"]
    B --> C["[Token]"]
    C --> D["Happy Parser"]
    D --> E["AST"]
    
    F["TokenLet"] --> C
    G["TokenNum Int"] --> C
    H["TokenSym String"] --> C
    I["TokenArrow"] --> C
    J["TokenLambda"] --> C
```

**Token Definition System**

The token datatype enumerates all lexical elements, with constructors like `TokenLet`, `TokenNum Int`, and `TokenSym String` corresponding to regex patterns in the Alex specification.

Sources: [008_extended_parser.md:113-191]()

## Enhanced Error Reporting

Professional compilers require sophisticated error reporting that pinpoints exact source locations and provides meaningful diagnostics.

### Source Location Tracking

The system embeds location information directly into AST nodes and type terms:

```mermaid
graph TD
    A["Parser Input"] --> B["getPosition"]
    B --> C["SourcePos"]
    C --> D["Located Int"]
    D --> E["AST Node"]
    
    F["Expr"] --> G["Var Loc Name"]
    F --> H["App Loc Expr Expr"] 
    F --> I["Lam Loc Name Expr"]
    F --> J["Lit Loc Int"]
    
    K["Type"] --> L["TVar Loc TVar"]
    K --> M["TCon Loc Name"]
    K --> N["TArr Loc Type Type"]
```

**Location-Aware AST Construction**

Every AST constructor carries a `Loc` field populated during parsing via `sourceLine <$> getPosition`. The `setLoc` and `getLoc` functions manage location information throughout type inference.

Sources: [008_extended_parser.md:367-419]()

### Type Error Provenance

The type checker propagates location information through unification, enabling precise error reporting:

```mermaid
graph TD
    A["Type Inference"] --> B["Unification Constraint"]
    B --> C["unifies t1 t2"]
    C --> D{"Unification Success?"}
    D -->|No| E["UnificationFail t1 (getLoc t1) t2 (getLoc t2)"]
    D -->|Yes| F["Continue Inference"]
    
    E --> G["Pretty.hs Show TypeError"]
    G --> H["Line/Column Error Message"]
    
    I["fresh :: Loc -> Check Type"] --> J["TVar l (TV name)"]
    K["infer :: Expr -> Check Type"] --> L["setLoc l type"]
```

**Error Message Generation**

The `TypeError` instances in `Pretty.hs` format unification failures with precise source locations, showing both conflicting types and their introduction points.

Sources: [008_extended_parser.md:338-495](), [chapter9/provenance/Pretty.hs:51-74]()

## Indentation-Sensitive Parsing

Haskell's layout rules require stateful parsing that tracks indentation levels and enforces the offside rule.

### Layout State Management

The parser maintains indentation context through a custom state monad:

```mermaid
stateDiagram-v2
    [*] --> ParseState
    ParseState --> laidout: "capture indentation"
    laidout --> indented: "col > current"
    laidout --> align: "col == current"
    indented --> [*]: "success"
    align --> [*]: "success"
    laidout --> [*]: "fail: col < current"
    
    note right of ParseState: "data ParseState = ParseState { indents :: Column }"
    note right of laidout: "modifyState $ \st -> st { indents = pos }"
```

**Indentation Combinators**

The core combinators `indented`, `align`, `block`, and `block1` enforce layout rules by comparing current column position against stored indentation state.

Sources: [008_extended_parser.md:496-614]()

### Block Structure Parsing

Layout-sensitive constructs use specialized combinators that handle both indented blocks and explicit braces:

```mermaid
graph TD
    A["maybeBraces"] --> B["braces (endBy p semi)"]
    A --> C["block p"]
    B --> D["Explicit Delimiters"]
    C --> E["Indentation Rules"]
    
    F["laidout"] --> G["many (align >> p)"]
    H["indentCmp"] --> I["guard (col `cmp` current)"]
    I --> J["sourceColumn <$> getPosition"]
```

**Flexible Layout Support**

The `maybeBraces` combinator allows equivalent syntax with either explicit braces and semicolons or implicit indentation-based layout.

Sources: [008_extended_parser.md:587-614]()

## Extensible Operator Support

The system supports user-defined infix operators with configurable precedence and associativity, essential for domain-specific languages.

### Operator Specification System

Fixity declarations define operator behavior through structured specifications:

```mermaid
graph TD
    A["FixitySpec"] --> B["fixityFix :: Fixity"]
    A --> C["fixityName :: String"]
    
    D["Fixity"] --> E["Infix Assoc Int"]
    D --> F["Prefix Int"]
    D --> G["Postfix Int"]
    
    H["Assoc"] --> I["L | R | N"]
    
    J["Parser State"] --> K["fixities :: [FixitySpec]"]
    K --> L["addOperator :: FixitySpec -> ParsecT"]
```

**Dynamic Operator Registration**

The parser state accumulates fixity specifications as they are encountered, allowing subsequent expressions to use newly defined operators.

Sources: [008_extended_parser.md:616-693]()

### Expression Parser Generation

The system dynamically constructs operator tables for Parsec's `buildExpressionParser`:

```mermaid
graph TD
    A["fixities :: [FixitySpec]"] --> B["sortBy (compare `on` fixityPrec)"]
    B --> C["groupBy ((==) `on` fixityPrec)"]
    C --> D["map (map toParser)"]
    D --> E["Operator Table"]
    
    F["toParser"] --> G["infixOp tok (op (Name tok)) AssocLeft"]
    F --> H["infixOp tok (op (Name tok)) AssocRight"]
    F --> I["infixOp tok (op (Name tok)) AssocNone"]
    
    E --> J["buildExpressionParser customOps"]
```

**Precedence Table Construction**

The `mkTable` function transforms fixity specifications into precedence-ordered operator tables, with higher precedence operators appearing later in the list structure.

Sources: [008_extended_parser.md:695-762]()

## Implementation Architecture

The advanced parsing system integrates multiple sophisticated components into a cohesive parsing infrastructure.

### Module Organization

The parsing system spans several interconnected modules:

| Module | Purpose | Generated |
|--------|---------|-----------|
| `Lexer.hs` | Token stream generation | Yes (Alex) |
| `Parser.hs` | Grammar-based parsing | Yes (Happy) |
| `Syntax.hs` | AST definitions | No |
| `Pretty.hs` | Error formatting | No |

### State Management Integration

```mermaid
graph TD
    A["ParseState"] --> B["indents :: Column"]
    A --> C["fixities :: [FixitySpec]"]
    
    D["Parsec Text ParseState"] --> E["getState"]
    D --> F["modifyState"]
    
    G["laidout combinator"] --> H["indentation tracking"]
    I["addOperator"] --> J["fixity registration"]
    
    E --> K["current indentation"]
    E --> L["active operators"]
    F --> M["updated parser state"]
```

**Stateful Parser Coordination**

The `ParseState` type coordinates indentation tracking and operator management, with combinators that query and modify state during parsing.

Sources: [008_extended_parser.md:522-762]()

---

# Page: Pattern Matching and Desugaring

# Pattern Matching and Desugaring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [001_basics.md](001_basics.md)
- [007_path.md](007_path.md)
- [009_datatypes.md](009_datatypes.md)
- [css/style.css](css/style.css)

</details>



## Purpose and Scope

This document covers the pattern matching compilation and syntactic sugar elimination phase of the ProtoHaskell compiler pipeline. Pattern matching desugaring is responsible for transforming complex pattern matching constructs and syntactic sugar from the Frontend AST into simpler, more explicit Core language constructs.

The desugaring process handles multiple categories of transformations:
- Pattern matching compilation (multiple equations, nested patterns, constructor patterns)
- Syntactic sugar elimination (if/then statements, do-notation, list comprehensions)
- Literal and operator desugaring

For information about the overall compiler pipeline, see [Compiler Pipeline Overview](#4.1). For details about the Core language target, see [Core Language](#4.4).

## Pattern Matching Compilation Pipeline

The pattern matching compiler transforms high-level pattern matching syntax into low-level case expressions through a series of systematic transformations.

### Desugaring Transformation Flow

```mermaid
graph TD
    A["Frontend.Expr"] --> B["Multiple Equation Grouping"]
    B --> C["Pattern Compilation"]
    C --> D["Nested Pattern Expansion"]
    D --> E["Guard Desugaring"]
    E --> F["Syntactic Sugar Elimination"]
    F --> G["Core.Expr"]
    
    H["FunDecl BindGroup"] --> B
    I["ECase Match"] --> C
    J["EIf Expr"] --> F
    K["EDo Stmt"] --> F
    L["ELit Literal"] --> F
```

Sources: [007_path.md:410-537](), [001_basics.md:154-216]()

### Core Pattern Matching Constructs

The desugarer works with several key data structures from the Frontend AST:

```mermaid
graph LR
    A["Match"] --> B["Pattern[]"]
    A --> C["Expr"]
    A --> D["Guard[]"]
    
    B --> E["PVar Name"]
    B --> F["PCon Constr Pattern[]"]
    B --> G["PLit Literal"]
    B --> H["PWild"]
    
    I["BindGroup"] --> J["matchName"]
    I --> K["matchPats Match[]"]
    I --> L["matchType"]
    I --> M["matchWhere"]
```

Sources: [007_path.md:798-844](), [007_path.md:832-854]()

## Pattern Matching Transformations

### Multiple Equation Compilation

The desugarer groups multiple function definitions by name and compiles them into a single case expression tree. This transformation handles the common Haskell pattern of defining functions through multiple equations.

**Transformation Example:**
```haskell
-- Frontend: Multiple equations
xor False False = False
xor False True = True  
xor True False = True
xor True True = False

-- Desugared: Single case tree
xor = \_a _b -> case _a of {
    False -> case _b of {
        False -> False;
        True -> True
    };
    True -> case _b of {
        False -> True;
        True -> False
    }
}
```

Sources: [007_path.md:419-445]()

### Constructor Pattern Expansion

Constructor patterns in function definitions are transformed into case expressions in the function body.

```mermaid
graph TD
    A["f (Left l) = a<br/>f (Right r) = b"] --> B["Pattern Analysis"]
    B --> C["Case Tree Generation"]
    C --> D["f x = case x of<br/>  Left l -> a<br/>  Right r -> b"]
```

Sources: [007_path.md:447-462]()

### Nested Pattern Flattening

Nested constructor patterns are expanded into multiple levels of case expressions, each scrutinizing one level of nesting.

**Transformation Process:**
```haskell
-- Frontend: Nested pattern
f x = case x of
  Just (Just y) -> y

-- Desugared: Flattened cases  
f x = case x of
  Just _a -> case _a of
    Just _b -> _b
```

Sources: [007_path.md:464-479]()

## Syntactic Sugar Elimination

### Control Flow Desugaring

The desugarer transforms high-level control flow constructs into case expressions over the appropriate wired-in types.

```mermaid
graph LR
    A["EIf Expr Expr Expr"] --> B["case expr of<br/>True -> then_branch<br/>False -> else_branch"]
    C["Guard predicates"] --> D["case predicate of<br/>True -> body<br/>False -> next_guard"]
    E["EDo Stmt[]"] --> F["Monadic bind chain"]
```

Sources: [007_path.md:495-503]()

### List and Tuple Sugar

List and tuple syntax is expanded into applications of the appropriate constructors.

**List Sugar Expansion:**
- `[1,2,3]` → `Cons 1 (Cons 2 (Cons 3 Nil))`
- `(x:xs)` patterns → `Cons x xs` patterns
- `[]` → `Nil`

**Tuple Sugar Expansion:**
- `(a,b)` → `Pair a b`  
- `(a,b,c)` → nested product types

Sources: [007_path.md:498-499](), [001_basics.md:126-152]()

## Implementation Architecture

### Desugaring Monad Stack

The desugaring process operates within the main `CompilerMonad` stack, maintaining state for variable generation and environment management.

```mermaid
graph TD
    A["CompilerMonad"] --> B["ExceptT Msg"]
    B --> C["StateT CompilerState"]  
    C --> D["IO"]
    
    E["CompilerState"] --> F["_ast Frontend.Module"]
    E --> G["_cast Core.Module"]
    E --> H["_tenv Env.Env"]
    E --> I["_denv DataEnv.DataEnv"]
```

Sources: [007_path.md:184-209]()

### Desugaring Pipeline Integration

The desugaring phase fits into the overall compiler pipeline as a transformation between parsing and type inference.

```mermaid
graph LR
    A["parseP"] --> B["dataP"]
    B --> C["groupP"]
    C --> D["renameP"]
    D --> E["desugarP"]
    E --> F["inferP"]
    F --> G["evalP"]
    
    H["Frontend.Module"] --> E
    E --> I["Core.Module"]
```

Sources: [007_path.md:218-248]()

## Wired-in Type Integration

### Primitive Type Desugaring

The desugarer transforms literals into applications of wired-in constructors, following GHC's approach of manifesting unboxed types as first-class values.

**Literal Transformations:**
- `1` → `I# 1#` (boxed integer from unboxed)
- `'a'` → `C# 'a'#` (boxed char from unboxed)  
- `"hello"` → `unpackCString# "hello"#`

```mermaid
graph LR
    A["LitInt Int"] --> B["I# Int#"]
    C["LitChar Char"] --> D["C# Char#"]
    E["LitString [Word8]"] --> F["unpackCString# Addr#"]
```

Sources: [007_path.md:520-536]()

### Wired-in Constructor Types

The desugarer must be aware of several wired-in types that are essential for the desugaring process:

| Type | Constructor | Kind | Usage |
|------|-------------|------|-------|
| `Bool` | `True`, `False` | `*` | Guard desugaring |
| `[]` | `Nil`, `Cons` | `* -> *` | List sugar |
| `(,)` | `Pair` | `* -> * -> *` | Tuple sugar |
| `IO` | IO operations | `* -> *` | Monadic desugaring |

Sources: [007_path.md:1137-1152]()

## Error Handling and Edge Cases

### Pattern Matching Completeness

The desugarer must handle several complex pattern matching scenarios:

- **Overlapping patterns**: Earlier patterns shadow later ones
- **Non-exhaustive patterns**: Generate runtime failures
- **Non-linear patterns**: Multiple occurrences of the same variable
- **Conditional equations**: Guard expressions
- **Literal patterns**: Constant matching

```mermaid
graph TD
    A["Pattern Analysis"] --> B{"Exhaustive?"}
    B -->|Yes| C["Generate Case Tree"]
    B -->|No| D["Add EFail Branch"]
    
    E["Pattern Overlap"] --> F["Precedence Ordering"]
    F --> G["First Match Wins"]
    
    H["Non-linear Pattern"] --> I["Generate Equality Checks"]
    I --> J["Transform to Guards"]
```

Sources: [007_path.md:481-491]()

### Desugaring Limitations

The ProtoHaskell desugarer does not implement certain advanced Haskell features:

- **Overloaded literals**: Numeric literals remain monomorphic
- **View patterns**: Not supported
- **Pattern synonyms**: Not implemented
- **Guards in case expressions**: Limited support

Sources: [007_path.md:504-518]()

This desugaring phase is critical for reducing the complexity of the language before type inference, transforming a rich surface syntax into a small, well-defined core language suitable for analysis and optimization.

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [026_llvm.md](026_llvm.md)
- [img/ModRM.png](img/ModRM.png)

</details>



## Purpose and Scope

Code generation is the backend phase of the ProtoHaskell compiler that transforms high-level language constructs into executable machine code. This document covers the compilation pipeline from intermediate representations to native code execution, including just-in-time (JIT) compilation techniques and LLVM-based code generation.

For information about the Core language intermediate representation that feeds into code generation, see [Core Language](#4.4). For details about the LLVM-specific backend implementation, see [LLVM Backend](#6.1).

## Code Generation Pipeline Overview

The code generation system transforms the compiler's intermediate representations through multiple stages before producing executable code:

```mermaid
graph TD
    subgraph "Input Representations"
        A["Core.Expr"]
        B["STG.Expr"] 
        C["PHOAS ExprP"]
    end
    
    subgraph "Code Generation Targets"
        D["JIT Machine Code"]
        E["LLVM IR"]
        F["C Code"]
    end
    
    subgraph "Execution Environments"  
        G["Direct Interpretation"]
        H["JIT Execution"]
        I["Native Binary"]
    end
    
    A --> D
    A --> E
    B --> E
    C --> G
    D --> H
    E --> I
    F --> I
    
    subgraph "Code Generation Components"
        J["X86 Assembler"]
        K["LLVM Backend"] 
        L["Memory Management"]
    end
    
    D --> J
    E --> K
    H --> L
```

**Code Generation Architecture**

Sources: [026_llvm.md:20-50]()

## JIT Compilation System

The Write You a Haskell tutorial implements a complete JIT (Just-In-Time) compilation system that dynamically generates executable machine code at runtime.

### JIT Memory Management

The JIT system manages executable memory through direct system calls:

```mermaid
graph TD
    subgraph "JIT Memory Pipeline"
        A["allocateMemory"] --> B["mmap syscall"]
        B --> C["Executable Memory Block"]
        C --> D["Machine Code Assembly"]
        D --> E["jit function"]
        E --> F["Function Pointer"]
        F --> G["Native Execution"]
    end
    
    subgraph "Memory Permissions"
        H["PROT_READ | PROT_WRITE"]
        I["PROT_EXEC"]
    end
    
    B --> H
    E --> I
```

**JIT Memory Management Flow**

The `JITMem` data structure tracks the compilation state:

| Field | Type | Purpose |
|-------|------|---------|
| `_instrs` | `[Instr]` | High-level instruction sequence |
| `_mach` | `[Word8]` | Assembled machine code bytes |
| `_icount` | `Word32` | Instruction counter |
| `_memptr` | `Word32` | Memory base pointer |
| `_memoff` | `Word32` | Current memory offset |

Sources: [026_llvm.md:228-240](), [026_llvm.md:249-284]()

### X86-64 Assembly Generation

The JIT system provides a domain-specific language for x86-64 assembly generation:

```mermaid
graph TD
    subgraph "Assembly DSL"
        A["Instr ADT"]
        B["Val ADT"] 
        C["Reg ADT"]
    end
    
    subgraph "Machine Code Components"
        D["Opcodes"]
        E["ModR/M Bytes"]
        F["REX Prefixes"]
        G["Immediate Data"]
    end
    
    subgraph "Instruction Types"
        H["mov (R dst) (R src)"]
        I["add (R l) (I r)"]
        J["call (A addr)"]
        K["ret"]
    end
    
    A --> D
    B --> E
    C --> F
    H --> G
    I --> G
    J --> G
```

**X86 Assembly Code Generation**

The `Instr` type defines the available assembly instructions:

- `Ret` - Function return
- `Mov Val Val` - Move data between operands  
- `Add Val Val` - Addition operation
- `Sub Val Val` - Subtraction operation
- `IMul Val Val` - Integer multiplication
- `Call Val` - Function call
- `Loop Val` - Loop with counter

Sources: [026_llvm.md:437-455](), [026_llvm.md:796-804]()

## LLVM Intermediate Representation

The compiler also supports LLVM IR as a more portable intermediate representation for code generation:

### LLVM Type System

```mermaid
graph TD
    subgraph "LLVM Primitive Types"
        A["i1 - Boolean"]
        B["i8 - Byte"] 
        C["i32 - Integer"]
        D["i64 - Long"]
        E["float - 32-bit Float"]
        F["double - 64-bit Float"]
    end
    
    subgraph "LLVM Aggregate Types"
        G["[n x type] - Arrays"]
        H["{type...} - Structs"]
        I["<n x type> - Vectors"]
        J["type* - Pointers"]
    end
    
    subgraph "LLVM Control Flow"
        K["Basic Blocks"]
        L["Phi Nodes"]
        M["Branch Instructions"]
        N["Call Instructions"]
    end
```

**LLVM Type and Control Flow System**

Sources: [026_llvm.md:1162-1236](), [026_llvm.md:1358-1375]()

### LLVM Code Generation Pipeline

The LLVM backend transforms high-level constructs into LLVM IR, which can then be optimized and compiled to native code:

| LLVM Component | Purpose | Example |
|----------------|---------|---------|
| `@global` symbols | Global functions and data | `@add` |
| `%local` symbols | Local variables and temporaries | `%1`, `%result` |
| Basic blocks | Control flow units | `entry:`, `loop:` |
| SSA form | Single static assignment | Each variable assigned once |

Sources: [026_llvm.md:1273-1290](), [026_llvm.md:1391-1394]()

## Machine Code Generation Details

### Instruction Encoding

The x86-64 instruction encoding follows a complex format with multiple components:

```mermaid
graph LR
    subgraph "x86-64 Instruction Format"
        A["REX Prefix<br/>1 byte"] --> B["Opcode<br/>1-3 bytes"]
        B --> C["ModR/M<br/>1 byte"] 
        C --> D["SIB<br/>1 byte"]
        D --> E["Displacement<br/>1-4 bytes"]
        E --> F["Immediate<br/>1-4 bytes"]
    end
    
    subgraph "ModR/M Byte Structure"
        G["mod (2 bits)"]
        H["reg (3 bits)"]
        I["r/m (3 bits)"]
    end
    
    C --> G
    C --> H  
    C --> I
```

**x86-64 Instruction Encoding Structure**

The ModR/M byte encoding determines addressing modes:

| mod value | Meaning |
|-----------|---------|
| `00` | Register indirect memory addressing |
| `01` | Base + displacement addressing |
| `10` | Base + displacement + offset addressing |
| `11` | Register direct addressing |

Sources: [026_llvm.md:612-647](), [026_llvm.md:674-747]()

### Register Management

The x86-64 register system provides 16 general-purpose 64-bit registers:

```mermaid
graph TD
    subgraph "General Purpose Registers"
        A["RAX (0) - Accumulator"]
        B["RBX (1) - Base"]
        C["RCX (2) - Counter"] 
        D["RDX (3) - Data"]
        E["RSP (4) - Stack Pointer"]
        F["RBP (5) - Base Pointer"]
        G["RSI (6) - Source Index"]
        H["RDI (7) - Destination Index"]
    end
    
    subgraph "Register Sizes"
        I["64-bit: rax, rbx, rcx..."]
        J["32-bit: eax, ebx, ecx..."]  
        K["16-bit: ax, bx, cx..."]
    end
```

**x86-64 Register Architecture**

Sources: [026_llvm.md:94-158]()

## Integration with Compiler Pipeline

The code generation phase integrates with the broader compiler pipeline through several interfaces:

```mermaid
graph TD
    subgraph "Compiler Frontend" 
        A["Parser"]
        B["Type Checker"]
        C["Desugarer"]
    end
    
    subgraph "Intermediate Representations"
        D["Frontend.Expr"]
        E["Core.Expr"] 
        F["STG.Expr"]
    end
    
    subgraph "Code Generation Backends"
        G["CoreEval - PHOAS Interpreter"]
        H["JIT Compiler - x86 Assembly"]
        I["LLVM Backend - LLVM IR"]
    end
    
    subgraph "Execution Targets"
        J["Direct Evaluation"]
        K["JIT Native Code"]  
        L["LLVM Optimized Binary"]
    end
    
    A --> D
    B --> D
    C --> E
    E --> F
    E --> G
    E --> H
    F --> I
    G --> J
    H --> K
    I --> L
```

**Compiler Pipeline Integration**

The `X86` monad provides the primary interface for JIT code generation:

```haskell
type X86 a = StateT JITMem (Except String) a
```

This monad manages the assembly process through stateful operations that build machine code incrementally.

Sources: [026_llvm.md:244-246](), [026_llvm.md:462-467]()

## Function Call Conventions

The code generation system implements the System V ABI calling convention for function calls:

| Register | Purpose | Argument Position |
|----------|---------|-------------------|
| `RDI` | First argument | 1 |  
| `RSI` | Second argument | 2 |
| `RDX` | Third argument | 3 |
| `RCX` | Fourth argument | 4 |
| `R8` | Fifth argument | 5 |
| `R9` | Sixth argument | 6 |

The calling convention also defines stack frame management through prologue and epilogue sequences that handle register preservation and stack pointer management.

Sources: [026_llvm.md:1017-1057](), [026_llvm.md:1064-1097]()

---

# Page: LLVM Backend

# LLVM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [026_llvm.md](026_llvm.md)
- [img/ModRM.png](img/ModRM.png)

</details>



## Purpose and Scope

The LLVM Backend provides native code generation capabilities for the ProtoHaskell compiler through two complementary approaches: a custom JIT (Just-In-Time) compilation engine and integration with the LLVM toolchain. This system transforms the compiler's intermediate representations into executable machine code, enabling the execution of compiled ProtoHaskell programs.

This document covers the backend code generation phase of the compiler pipeline. For information about the Core Language intermediate representation that feeds into this backend, see [Core Language](#4.4). For details about the overall compiler architecture, see [Compiler Pipeline Overview](#4.1).

## JIT Compilation Architecture

The custom JIT compilation system provides direct machine code generation for x86-64 architecture, bypassing traditional assemblers and linkers for rapid code execution during development and testing.

### JIT Memory Management

The JIT system manages executable memory regions through system calls to allocate memory pages with execution permissions. The `JITMem` state tracks the compilation process:

```mermaid
graph TD
    subgraph "JIT Memory State"
        A["`JITMem`"] --> B["`_instrs :: [Instr]`"]
        A --> C["`_mach :: [Word8]`"] 
        A --> D["`_icount :: Word32`"]
        A --> E["`_memptr :: Word32`"]
        A --> F["`_memoff :: Word32`"]
    end
    
    subgraph "X86 Monad"
        G["`X86 a = StateT JITMem (Except String) a`"]
    end
    
    subgraph "Memory Operations"
        H["`allocateMemory :: CSize -> IO (Ptr Word8)`"]
        I["`emit :: [Word8] -> X86 ()`"]
        J["`jit :: Ptr Word8 -> [Word8] -> IO (IO Int)`"]
    end
    
    A --> G
    G --> I
    H --> J
```

**JIT Memory Management Components**

Sources: [026_llvm.md:231-247](), [026_llvm.md:279-284]()

### Instruction Set and Assembly DSL

The JIT backend implements a domain-specific language for x86-64 assembly generation, providing type-safe instruction construction and register management:

```mermaid
graph TD
    subgraph "Instruction Types"
        A["`Instr`"] --> B["`Ret`"]
        A --> C["`Mov Val Val`"]
        A --> D["`Add Val Val`"]
        A --> E["`Sub Val Val`"]
        A --> F["`IMul Val Val`"]
        A --> G["`Call Val`"]
        A --> H["`Loop Val`"]
    end
    
    subgraph "Value Types"
        I["`Val`"] --> J["`I Int64`"]
        I --> K["`R Reg`"]
        I --> L["`A Word32`"]
    end
    
    subgraph "Register Types"
        M["`Reg`"] --> N["`RAX`"]
        M --> O["`RCX`"] 
        M --> P["`RDX`"]
        M --> Q["`RBX`"]
        M --> R["`RSP`"]
        M --> S["`RBP`"]
        M --> T["`RSI`"]
        M --> U["`RDI`"]
    end
    
    A --> I
    I --> M
```

**Assembly DSL Components**

Sources: [026_llvm.md:438-455](), [026_llvm.md:132-142](), [026_llvm.md:69-74]()

### Machine Code Generation

The instruction builder functions translate high-level assembly operations into byte sequences following x86-64 encoding specifications:

```mermaid
graph LR
    subgraph "Assembly Operations"
        A["`arith :: X86 ()`"]
        B["`factorial :: Int64 -> X86 ()`"]
        C["`printf :: Word32 -> Word32 -> X86 ()`"]
    end
    
    subgraph "Code Generation"
        D["`mov :: Val -> Val -> X86 ()`"]
        E["`add :: Val -> Val -> X86 ()`"] 
        F["`ret :: X86 ()`"]
        G["`call :: Val -> X86 ()`"]
    end
    
    subgraph "Machine Code Output"
        H["`emit :: [Word8] -> X86 ()`"]
        I["`bytes :: Integral a => a -> [Word8]`"]
        J["`Machine Code Bytes`"]
    end
    
    A --> D
    B --> D
    C --> G
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
```

**Machine Code Generation Pipeline**

Sources: [026_llvm.md:796-804](), [026_llvm.md:831-836](), [026_llvm.md:866-871]()

## LLVM IR Generation

The LLVM integration provides a higher-level approach to code generation through LLVM's intermediate representation, enabling cross-platform compilation and advanced optimizations.

### LLVM Type System

LLVM's type system provides the foundation for representing ProtoHaskell values and operations in a platform-independent manner:

```mermaid
graph TD
    subgraph "Primitive Types"
        A["`i1 - Boolean`"]
        B["`i8 - Char`"] 
        C["`i32 - 32-bit Integer`"]
        D["`i64 - 64-bit Integer`"]
        E["`float - 32-bit Float`"]
        F["`double - 64-bit Float`"]
    end
    
    subgraph "Composite Types"
        G["`[n x type] - Arrays`"]
        H["`{type, type, ...} - Structs`"]
        I["`<n x type> - Vectors`"]
        J["`type* - Pointers`"]
    end
    
    subgraph "Named Types"
        K["`%typename = type definition`"]
        L["`Recursive Type Support`"]
    end
    
    A --> G
    B --> H
    C --> I
    D --> J
    G --> K
    H --> L
```

**LLVM Type System Hierarchy**

Sources: [026_llvm.md:1167-1175](), [026_llvm.md:1177-1236]()

### LLVM Instructions and Control Flow

LLVM provides a rich instruction set for implementing functional language constructs through static single assignment form:

```mermaid
graph TD
    subgraph "Basic Instructions"
        A["`add/fadd`"] 
        B["`sub/fsub`"]
        C["`mul/fmul`"]
        D["`load/store`"]
        E["`alloca`"]
    end
    
    subgraph "Control Flow"
        F["`br - Branch`"]
        G["`ret - Return`"] 
        H["`switch - Multi-way Branch`"]
        I["`phi - Value Selection`"]
        J["`call - Function Call`"]
    end
    
    subgraph "Basic Blocks"
        K["`entry:`"]
        L["`loop:`"]
        M["`merge:`"]
        N["`return:`"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    F --> K
    G --> L
    H --> M
    I --> N
```

**LLVM Control Flow Constructs**

Sources: [026_llvm.md:1295-1322](), [026_llvm.md:1396-1404](), [026_llvm.md:1427-1555]()

## Code Generation Pipeline

The LLVM backend integrates with the compiler pipeline to transform Core Language expressions into executable code through multiple compilation strategies.

### Compilation Strategies

```mermaid
graph TD
    subgraph "Input IR"
        A["`Core.Expr`"]
        B["`CoreEval.ExprP`"]
    end
    
    subgraph "JIT Path"
        C["`Direct JIT Compilation`"]
        D["`X86 Assembly Generation`"]
        E["`Machine Code Bytes`"]
        F["`Executable Memory`"]
    end
    
    subgraph "LLVM Path" 
        G["`LLVM IR Generation`"]
        H["`LLVM Optimization Passes`"]
        I["`Target Code Generation`"]
        J["`Native Binary`"]
    end
    
    subgraph "Development Support"
        K["`Interpreter Fallback`"]
        L["`Direct Evaluation`"]
    end
    
    A --> C
    A --> G
    B --> K
    C --> D
    D --> E
    E --> F
    G --> H
    H --> I
    I --> J
    K --> L
```

**Code Generation Strategy Selection**

Sources: [026_llvm.md:23-36](), [026_llvm.md:1099-1114]()

### LLVM Toolchain Integration

The LLVM backend leverages the complete LLVM toolchain for optimization and cross-platform code generation:

```mermaid
graph LR
    subgraph "LLVM Tools"
        A["`llc - Compiler`"]
        B["`lli - Interpreter`"] 
        C["`opt - Optimizer`"]
        D["`llvm-link - Linker`"]
    end
    
    subgraph "Haskell Bindings"
        E["`llvm-general-pure`"]
        F["`llvm-general`"]
    end
    
    subgraph "Code Generation"
        G["`LLVM IR (.ll)`"]
        H["`LLVM Bitcode (.bc)`"]
        I["`Assembly (.s)`"]
        J["`Object Files (.o)`"]
        K["`Executables`"]
    end
    
    E --> G
    F --> H
    A --> I
    B --> G
    C --> H
    D --> J
    I --> J
    J --> K
```

**LLVM Toolchain Components**

Sources: [026_llvm.md:1646-1668](), [026_llvm.md:1742-1750]()

## Integration with Compiler Pipeline

The LLVM backend serves as the final stage in the ProtoHaskell compilation pipeline, accepting Core Language expressions and producing executable native code.

### Backend Interface

```mermaid
graph TD
    subgraph "Compiler Frontend"
        A["`Frontend.Expr`"]
        B["`Renamer`"]
        C["`Desugarer`"] 
        D["`Type Checker`"]
    end
    
    subgraph "Core Processing"
        E["`Core.Expr`"]
        F["`PHOAS Transform`"]
        G["`STG Transform`"]
    end
    
    subgraph "Backend Selection"
        H["`Interpreter Path`"]
        I["`JIT Path`"]
        J["`LLVM Path`"]
    end
    
    subgraph "Output Generation"
        K["`Direct Evaluation`"]
        L["`Machine Code`"]
        M["`Native Binary`"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    F --> H
    G --> I
    E --> J
    H --> K
    I --> L
    J --> M
```

**Backend Integration in Compiler Pipeline**

Sources: [026_llvm.md:1099-1104](), [026_llvm.md:1763-1764]()

### Performance and Optimization

The dual-backend approach provides flexibility for different use cases: rapid development iteration through JIT compilation and optimized production binaries through LLVM's advanced optimization framework.

The JIT backend excels in interactive development scenarios where compilation speed is critical, while the LLVM backend provides production-quality optimization passes and cross-platform portability for deployment scenarios.

Sources: [026_llvm.md:1150-1161](), [026_llvm.md:1660-1667]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/.gitkeep](chapter1/.gitkeep)
- [chapter2/.gitkeep](chapter2/.gitkeep)
- [chapter3/calc/Eval.hs](chapter3/calc/Eval.hs)
- [chapter3/calc/Main.hs](chapter3/calc/Main.hs)
- [chapter3/calc/Parser.hs](chapter3/calc/Parser.hs)
- [chapter3/calc/Pretty.hs](chapter3/calc/Pretty.hs)
- [chapter3/calc/README.md](chapter3/calc/README.md)
- [chapter3/calc/Syntax.hs](chapter3/calc/Syntax.hs)
- [chapter7/poly/test.ml](chapter7/poly/test.ml)

</details>



This document covers the practical implementations that demonstrate the core concepts taught throughout the Write You a Haskell tutorial. These examples serve as working implementations that illustrate progressively more sophisticated compiler construction techniques, from simple expression evaluation to full type inference systems.

The examples progress from basic arithmetic evaluation to polymorphic type systems, providing hands-on experience with parser combinators, evaluation strategies, and type checking algorithms. For the complete ProtoHaskell compiler implementation, see [Compiler Pipeline Overview](#4.1). For the theoretical foundations underlying these examples, see [Theoretical Foundations](#3).

## Calculator Language Implementation

The Calculator language (`chapter3/calc/`) demonstrates fundamental compiler construction concepts through a simple arithmetic expression evaluator. This implementation showcases the basic compiler pipeline: lexing, parsing, evaluation, and pretty printing.

### Architecture Overview

The Calculator implementation follows a clean modular architecture with distinct phases:

```mermaid
graph TD
    A["Input String"] --> B["parseExpr"]
    B --> C["Expr AST"]
    C --> D["eval"]
    D --> E["Maybe Expr"]
    E --> F["ppexpr"]
    F --> G["Output String"]
    
    H["Parser.hs"] --> B
    I["Syntax.hs"] --> C
    J["Eval.hs"] --> D
    K["Pretty.hs"] --> F
    L["Main.hs"] --> M["REPL Loop"]
    M --> A
    G --> M
```

**Calculator Language Pipeline**

Sources: [chapter3/calc/Parser.hs:1-101](), [chapter3/calc/Eval.hs:1-40](), [chapter3/calc/Pretty.hs:1-31](), [chapter3/calc/Main.hs:1-27]()

### Abstract Syntax Tree Definition

The `Syntax` module defines a simple expression language with boolean and arithmetic operations:

```mermaid
graph TD
    A["Expr"] --> B["Tr | Fl"]
    A --> C["Zero"]
    A --> D["IsZero Expr"]
    A --> E["Succ Expr"]
    A --> F["Pred Expr"]
    A --> G["If Expr Expr Expr"]
    
    B --> H["Boolean Values"]
    C --> I["Natural Number Base"]
    D --> J["Zero Test"]
    E --> K["Successor Function"]
    F --> L["Predecessor Function"]
    G --> M["Conditional Expression"]
```

**Calculator AST Structure**

The AST supports untyped arithmetic expressions with Church-style natural numbers and boolean values. Pattern matching on constructors enables both parsing and evaluation.

Sources: [chapter3/calc/Syntax.hs:3-11]()

### Parser Implementation

The parser uses Parsec with operator precedence parsing through `Text.Parsec.Expr`. The `langDef` configuration establishes lexical conventions:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `langDef` | `Tok.LanguageDef` | Lexical token definitions |
| `table` | `Ex.OperatorTable` | Operator precedence rules |
| `expr` | `Ex.buildExpressionParser` | Expression parser with precedence |
| `factor` | Base parser combinators | Atomic expression parsing |

The parser handles prefix operators (`succ`, `pred`, `iszero`) and control flow (`if-then-else`) through dedicated combinators:

```mermaid
graph LR
    A["parseExpr"] --> B["contents expr"]
    B --> C["Ex.buildExpressionParser table factor"]
    C --> D["factor"]
    D --> E["true | false | zero | ifthen | parens expr"]
    
    F["table"] --> G["prefixOp succ Succ"]
    F --> H["prefixOp pred Pred"] 
    F --> I["prefixOp iszero IsZero"]
```

**Parser Component Relationships**

Sources: [chapter3/calc/Parser.hs:16-29](), [chapter3/calc/Parser.hs:51-58](), [chapter3/calc/Parser.hs:78-87]()

### Evaluation Strategy

The evaluator implements call-by-value evaluation with explicit value checking. The `eval'` function performs single-step reduction, while `nf` computes normal forms:

| Function | Type | Purpose |
|----------|------|---------|
| `isNum` | `Expr -> Bool` | Check if expression is numeric value |
| `isVal` | `Expr -> Bool` | Check if expression is fully evaluated |
| `eval'` | `Expr -> Maybe Expr` | Single-step evaluation |
| `nf` | `Expr -> Expr` | Compute normal form |
| `eval` | `Expr -> Maybe Expr` | Full evaluation with stuck term detection |

The evaluation rules handle arithmetic operations and conditional expressions with proper error handling for "stuck" terms that cannot be reduced further.

Sources: [chapter3/calc/Eval.hs:8-17](), [chapter3/calc/Eval.hs:19-31](), [chapter3/calc/Eval.hs:33-39]()

## Poly Language Demonstrations

The Poly language examples (`chapter7/poly/test.ml`) demonstrate advanced functional programming constructs that require sophisticated type inference. These examples showcase the capabilities of a Hindley-Milner type system with let-polymorphism.

### Language Feature Categories

The test suite covers multiple categories of functional programming constructs:

```mermaid
graph TD
    A["Poly Language Features"] --> B["Boolean Logic"]
    A --> C["Combinators"]
    A --> D["Church Numerals"]
    A --> E["Recursion"]
    A --> F["Polymorphism"]
    
    B --> G["T, F combinators<br/>Boolean operations"]
    C --> H["SKI combinators<br/>B, C, W combinators"]
    D --> I["Church encoding<br/>Arithmetic operations"]
    E --> J["fix combinator<br/>Recursive definitions"]
    F --> K["Let polymorphism<br/>Generic functions"]
```

**Poly Language Construct Categories**

Sources: [chapter7/poly/test.ml:1-114]()

### Combinator Library Implementation

The examples include comprehensive combinator implementations that demonstrate higher-order function composition:

| Category | Examples | Type System Challenge |
|----------|----------|----------------------|
| Basic Combinators | `I`, `K`, `S` | Simple polymorphic types |
| Boolean Logic | `T`, `F`, `not`, `and`, `or` | Church boolean encoding |
| Arithmetic | `zero`, `succ`, `plus`, `mult` | Church numeral operations |
| List Operations | `nil`, `cons`, `head`, `tail` | Polymorphic data structures |
| Control Flow | `fix`, `until`, recursive definitions | Fixed-point types |

The combinator definitions exercise the type inferencer's ability to generalize types and handle complex constraint solving scenarios.

### Polymorphic Type Inference Examples

The test cases specifically target let-polymorphism scenarios that require sophisticated type generalization:

```mermaid
graph TD
    A["poly = I (I I) (I 3)"] --> B["Identity applied to<br/>Identity and Integer"]
    C["self = (\\x -> x) (\\x -> x)"] --> D["Self-application<br/>of Identity"]
    E["innerlet = \\x -> (let y = \\z -> z in y)"] --> F["Nested let binding<br/>with polymorphism"]
    
    B --> G["Tests generalization<br/>of I :: a -> a"]
    D --> H["Tests self-application<br/>type checking"]
    F --> I["Tests scope-sensitive<br/>type generalization"]
```

**Polymorphism Test Cases**

These examples verify that the type inferencer correctly handles:
- Instantiation of polymorphic types at multiple types
- Self-application of polymorphic functions  
- Scope-sensitive generalization in nested let expressions

Sources: [chapter7/poly/test.ml:96-101]()

## Learning Progression Through Examples

The examples follow a carefully designed progression that builds understanding of compiler construction concepts:

```mermaid
graph TD
    A["Calculator Language"] --> B["Basic Parser Combinators"]
    A --> C["Simple Evaluation"]
    A --> D["AST Design"]
    
    B --> E["Poly Language"]
    C --> F["Type Inference"]
    D --> G["Advanced AST"]
    
    E --> H["ProtoHaskell"]
    F --> I["Full Compiler Pipeline"]
    G --> J["Production Features"]
    
    K["Parsing Theory"] --> B
    L["Lambda Calculus"] --> E
    M["Type Systems"] --> F
    N["Evaluation Strategies"] --> C
```

**Example Learning Dependencies**

Each example builds upon concepts established in previous implementations while introducing new compiler construction techniques.

## Integration with Main Compiler

The examples serve as stepping stones toward the full ProtoHaskell implementation by demonstrating isolated aspects of the complete system:

| Example Component | ProtoHaskell Equivalent | Shared Concepts |
|-------------------|-------------------------|-----------------|
| `Parser.hs` (calc) | `Frontend.Parser` | Parsec combinators, operator precedence |
| `Eval.hs` (calc) | `CoreEval` | Pattern matching evaluation |
| `Syntax.hs` (calc) | `Frontend.Expr`, `Core.Expr` | AST design patterns |
| `test.ml` (poly) | Type checker test suite | Polymorphic type examples |

The examples provide focused implementations that can be studied independently before tackling the complexity of the full compiler system.

Sources: [chapter3/calc/Parser.hs:1-101](), [chapter7/poly/test.ml:1-114]()

---

# Page: Calculator Language

# Calculator Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/.gitkeep](chapter1/.gitkeep)
- [chapter2/.gitkeep](chapter2/.gitkeep)
- [chapter3/calc/Eval.hs](chapter3/calc/Eval.hs)
- [chapter3/calc/Main.hs](chapter3/calc/Main.hs)
- [chapter3/calc/Parser.hs](chapter3/calc/Parser.hs)
- [chapter3/calc/Pretty.hs](chapter3/calc/Pretty.hs)
- [chapter3/calc/README.md](chapter3/calc/README.md)
- [chapter3/calc/Syntax.hs](chapter3/calc/Syntax.hs)

</details>



## Purpose and Scope

The Calculator Language is a simple arithmetic expression evaluator that serves as an introductory example for basic parsing and evaluation techniques. It implements a minimal functional language with boolean values, natural numbers, arithmetic operations, and conditional expressions. This system demonstrates fundamental compiler construction concepts including abstract syntax trees, parser combinators, and operational semantics.

For more advanced parsing techniques, see [Advanced Parsing](#5.1). For comprehensive type inference systems, see [Poly Language](#7.2).

## Language Overview

The Calculator Language supports a minimal set of constructs for arithmetic computation and boolean logic:

| Construct | Syntax | Description |
|-----------|---------|-------------|
| Booleans | `true`, `false` | Boolean literals |
| Numbers | `0`, `succ 0`, `succ (succ 0)` | Natural numbers using Peano encoding |
| Arithmetic | `succ expr`, `pred expr` | Successor and predecessor operations |
| Testing | `iszero expr` | Zero predicate |
| Conditionals | `if expr then expr else expr` | Conditional expressions |

### Example Usage

```
Arith> succ (succ 0)
succ (succ 0)

Arith> if false then true else false  
false

Arith> iszero (pred (succ (succ 0)))
false

Arith> pred (succ 0)
0
```

Sources: [chapter3/calc/README.md:14-35]()

## System Architecture

### Calculator Language Components

```mermaid
graph TD
    Input["User Input String"] --> Parser["Parser Module"]
    Parser --> AST["Expr AST"]
    AST --> Evaluator["Eval Module"] 
    Evaluator --> Result["Maybe Expr"]
    Result --> PrettyPrinter["Pretty Module"]
    PrettyPrinter --> Output["Formatted Output"]
    
    subgraph "Core Modules"
        SyntaxMod["Syntax.hs<br/>Expr data type"]
        ParserMod["Parser.hs<br/>parseExpr function"]
        EvalMod["Eval.hs<br/>eval function"]
        PrettyMod["Pretty.hs<br/>ppexpr function"]
        MainMod["Main.hs<br/>REPL loop"]
    end
    
    Parser -.-> ParserMod
    AST -.-> SyntaxMod
    Evaluator -.-> EvalMod
    PrettyPrinter -.-> PrettyMod
    Output -.-> MainMod
```

Sources: [chapter3/calc/Main.hs:10-17](), [chapter3/calc/Parser.hs:99-100](), [chapter3/calc/Eval.hs:36-39](), [chapter3/calc/Pretty.hs:29-30]()

### Data Flow Through REPL

```mermaid
graph LR
    REPL["runInputT loop"] --> GetInput["getInputLine"]
    GetInput --> ProcessInput["process function"]
    ProcessInput --> ParseExpr["parseExpr"]
    ParseExpr --> EvalResult["eval"]
    EvalResult --> PrettyPrint["ppexpr"]
    PrettyPrint --> DisplayOutput["putStrLn"]
    DisplayOutput --> REPL
    
    ParseExpr --> ParseError["Left ParseError"]
    ParseError --> PrintError["print err"]
    PrintError --> REPL
    
    EvalResult --> EvalError["Nothing"]
    EvalError --> CannotEvaluate["Cannot evaluate"]
    CannotEvaluate --> REPL
```

Sources: [chapter3/calc/Main.hs:19-26](), [chapter3/calc/Main.hs:10-17]()

## Abstract Syntax Tree

The core language constructs are represented by the `Expr` data type, which defines a simple AST for arithmetic expressions:

### Expr Data Type Structure

```mermaid
graph TD
    ExprType["data Expr"] --> Tr["Tr<br/>(Boolean true)"]
    ExprType --> Fl["Fl<br/>(Boolean false)"] 
    ExprType --> Zero["Zero<br/>(Natural zero)"]
    ExprType --> IsZero["IsZero Expr<br/>(Zero predicate)"]
    ExprType --> Succ["Succ Expr<br/>(Successor)"]
    ExprType --> Pred["Pred Expr<br/>(Predecessor)"]
    ExprType --> If["If Expr Expr Expr<br/>(Conditional)"]
    
    subgraph "Value Categories"
        BoolVals["Boolean Values<br/>Tr, Fl"]
        NumVals["Numeric Values<br/>Zero, Succ Zero, ..."]
        Operations["Operations<br/>IsZero, Succ, Pred"]
        Control["Control Flow<br/>If-then-else"]
    end
    
    Tr -.-> BoolVals
    Fl -.-> BoolVals
    Zero -.-> NumVals
    Succ -.-> NumVals
    IsZero -.-> Operations
    Pred -.-> Operations
    If -.-> Control
```

Sources: [chapter3/calc/Syntax.hs:3-11]()

## Parser Implementation

The parser uses the Parsec library with operator precedence parsing to construct AST nodes from input strings.

### Parser Architecture

```mermaid
graph TD
    LangDef["langDef<br/>LanguageDef"] --> TokenParser["lexer<br/>TokenParser"]
    TokenParser --> Combinators["Parser Combinators"]
    
    subgraph "Token Recognition"
        Reserved["reserved keywords"]
        ReservedOp["reservedOp operators"] 
        Parens["parens grouping"]
        WhiteSpace["whiteSpace handling"]
    end
    
    subgraph "Expression Parsing"
        Table["table<br/>OperatorTable"]
        Factor["factor parser"]
        Expr["expr parser"]
        BuildExpr["buildExpressionParser"]
    end
    
    subgraph "Top-Level Parsers"
        ParseExpr["parseExpr<br/>String -> Either ParseError Expr"]
        Contents["contents wrapper"]
        Toplevel["toplevel parser"]
    end
    
    Combinators --> Reserved
    Combinators --> ReservedOp
    Combinators --> Parens
    Combinators --> WhiteSpace
    
    Table --> BuildExpr
    Factor --> BuildExpr
    BuildExpr --> Expr
    
    Contents --> ParseExpr
    Expr --> ParseExpr
```

Sources: [chapter3/calc/Parser.hs:16-32](), [chapter3/calc/Parser.hs:51-58](), [chapter3/calc/Parser.hs:78-87](), [chapter3/calc/Parser.hs:99-100]()

### Operator Precedence Table

The parser defines prefix operators with their corresponding AST constructors:

| Operator | Constructor | Precedence Level |
|----------|-------------|------------------|
| `succ` | `Succ` | 0 (highest) |
| `pred` | `Pred` | 0 (highest) |  
| `iszero` | `IsZero` | 0 (highest) |

Sources: [chapter3/calc/Parser.hs:51-58]()

## Evaluation Semantics

The evaluator implements small-step operational semantics with strict evaluation. The evaluation process distinguishes between values and reducible expressions.

### Value Predicate Functions

```mermaid
graph TD
    IsVal["isVal :: Expr -> Bool"] --> CheckTr["Tr -> True"]
    IsVal --> CheckFl["Fl -> True"] 
    IsVal --> CheckNum["isNum t -> True"]
    
    IsNum["isNum :: Expr -> Bool"] --> CheckZero["Zero -> True"]
    IsNum --> CheckSucc["Succ t -> isNum t"]
    IsNum --> CheckOther["_ -> False"]
    
    subgraph "Value Categories"
        BooleanValues["Boolean Values<br/>Tr, Fl"]
        NumericValues["Numeric Values<br/>Zero, Succ Zero, ..."]
    end
    
    CheckTr -.-> BooleanValues
    CheckFl -.-> BooleanValues
    CheckZero -.-> NumericValues
    CheckSucc -.-> NumericValues
```

Sources: [chapter3/calc/Eval.hs:8-17]()

### Evaluation Rules

The `eval'` function implements the core reduction rules:

| Expression | Reduction Rule |
|------------|----------------|
| `IsZero Zero` | `Just Tr` |
| `IsZero (Succ t)` where `isNum t` | `Just Fl` |
| `Pred Zero` | `Just Zero` |
| `Pred (Succ t)` where `isNum t` | `Just t` |
| `If Tr c _` | `Just c` |
| `If Fl _ a` | `Just a` |

Sources: [chapter3/calc/Eval.hs:19-31]()

### Evaluation Strategy

```mermaid
graph TD
    EvalFunc["eval :: Expr -> Maybe Expr"] --> NormalForm["nf :: Expr -> Expr"]
    NormalForm --> IsValCheck["isVal check"]
    IsValCheck --> ReturnValue["Just value"]
    IsValCheck --> StuckTerm["Nothing (stuck)"]
    
    NormalForm --> EvalPrime["eval' :: Expr -> Maybe Expr"]
    EvalPrime --> CaseAnalysis["Pattern matching"]
    
    subgraph "Reduction Cases"
        IsZeroRules["IsZero reduction"]
        PredRules["Pred reduction"] 
        SuccRules["Succ reduction"]
        IfRules["If reduction"]
        RecursiveStep["Recursive evaluation"]
    end
    
    CaseAnalysis --> IsZeroRules
    CaseAnalysis --> PredRules
    CaseAnalysis --> SuccRules
    CaseAnalysis --> IfRules
    CaseAnalysis --> RecursiveStep
```

Sources: [chapter3/calc/Eval.hs:33-39](), [chapter3/calc/Eval.hs:19-31]()

## Pretty Printing

The pretty printer formats expressions for human-readable output using the `Text.PrettyPrint` library.

### Pretty Printing Rules

| Expression Type | Formatting Rule |
|----------------|-----------------|
| `Zero` | `"0"` |
| `Tr` | `"true"` |
| `Fl` | `"false"` |
| `Succ a` | `"succ " + ppr a` (with precedence parens) |
| `Pred a` | `"pred " + ppr a` (with precedence parens) |
| `IsZero a` | `"iszero " + ppr a` (with precedence parens) |
| `If a b c` | `"if " + a + " then " + b + " else " + c` |

Sources: [chapter3/calc/Pretty.hs:17-28]()

## REPL Interface

The Read-Eval-Print Loop provides an interactive interface using the Haskeline library for command-line input handling.

### REPL Flow Control

```mermaid
graph TD
    Main["main :: IO ()"] --> RunInputT["runInputT defaultSettings"]
    RunInputT --> Loop["loop function"]
    Loop --> GetInput["getInputLine \"Arith> \""]
    GetInput --> CheckInput["Pattern match input"]
    
    CheckInput --> Nothing["Nothing<br/>Exit program"]
    CheckInput --> JustInput["Just input<br/>Process expression"]
    
    Nothing --> Goodbye["outputStrLn \"Goodbye.\""]
    JustInput --> Process["liftIO $ process input"]
    Process --> Loop
    
    subgraph "Process Function"
        ParseResult["parseExpr line"]
        ParseError["Left err -> print err"]
        ParseSuccess["Right ex -> eval ex"]
        EvalError["Nothing -> Cannot evaluate"]
        EvalSuccess["Just result -> ppexpr result"]
    end
    
    Process --> ParseResult
    ParseResult --> ParseError
    ParseResult --> ParseSuccess
    ParseSuccess --> EvalError
    ParseSuccess --> EvalSuccess
```

Sources: [chapter3/calc/Main.hs:19-26](), [chapter3/calc/Main.hs:10-17]()

---

# Page: Poly Language

# Poly Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter7/poly/README.md](chapter7/poly/README.md)
- [chapter7/poly/src/Parser.hs](chapter7/poly/src/Parser.hs)
- [chapter7/poly/test.ml](chapter7/poly/test.ml)
- [chapter7/poly_constraints/README.md](chapter7/poly_constraints/README.md)
- [chapter7/poly_constraints/src/Parser.hs](chapter7/poly_constraints/src/Parser.hs)

</details>



## Purpose and Scope

The Poly Language is a practical implementation of an ML-like functional programming language that demonstrates Hindley-Milner type inference with let polymorphism. This language serves as an educational example showing how to implement parametric polymorphism, recursive definitions, and syntax-directed type checking in a functional compiler. 

For basic parsing concepts and simpler expression evaluation, see [Calculator Language](#7.1). For the theoretical foundations of type systems and Hindley-Milner inference, see [Type Systems](#3.2).

## Language Overview

The Poly Language implements a core ML dialect with the following key features:

| Feature | Description | Syntax Example |
|---------|-------------|----------------|
| Let Polymorphism | Polymorphic type inference for let-bound variables | `let id x = x` |
| Recursive Definitions | Recursive functions using fixpoint combinator | `let rec fact n = if (n == 0) then 1 else n * fact (n-1)` |
| Lambda Expressions | Anonymous functions with curried application | `\x y -> x + y` |
| Conditional Expressions | If-then-else branching | `if (x == 0) then 1 else x` |
| Fixpoint Operator | Explicit recursion via `fix` | `fix (\f x -> if (x == 0) then 1 else x * f (x-1))` |

The language uses syntax-directed Hindley-Milner type inference to automatically derive the most general types for expressions without requiring explicit type annotations.

Sources: [chapter7/poly/README.md:1-77](), [chapter7/poly_constraints/README.md:1-77]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Input Processing"
        A["Source Text"] --> B["Lexer"]
        B --> C["Parser"]
        C --> D["AST (Syntax.Expr)"]
    end
    
    subgraph "Type System"
        D --> E["Type Inference"]
        E --> F["Constraint Generation"]
        F --> G["Unification"]
        G --> H["Substitution"]
    end
    
    subgraph "Evaluation"
        D --> I["Interpreter"]
        H --> I
        I --> J["Result Value"]
    end
    
    subgraph "REPL Interface"
        K["User Input"] --> L["Command Parser"]
        L --> M[":type command"]
        L --> N["Expression"]
        M --> E
        N --> A
    end
```

Sources: [chapter7/poly/src/Parser.hs:1-161](), [chapter7/poly_constraints/src/Parser.hs:1-161]()

## Syntax and Grammar

### Expression Types

The core expression types are defined in the AST:

```mermaid
graph TD
    subgraph "Expression Types"
        A["Expr"] --> B["Var String"]
        A --> C["Lit Literal"]
        A --> D["App Expr Expr"]
        A --> E["Lam String Expr"]
        A --> F["Let String Expr Expr"]
        A --> G["If Expr Expr Expr"]
        A --> H["Fix Expr"]
        A --> I["Op Binop Expr Expr"]
    end
    
    subgraph "Literals"
        C --> J["LInt Int"]
        C --> K["LBool Bool"]
    end
    
    subgraph "Binary Operators"
        I --> L["Add (+)"]
        I --> M["Sub (-)"]
        I --> N["Mul (*)"]
        I --> O["Eql (==)"]
    end
```

Sources: [chapter7/poly/src/Parser.hs:22-116](), [chapter7/poly_constraints/src/Parser.hs:22-116]()

### Parser Structure

The parser implements a standard recursive descent parser with operator precedence:

| Parser Function | Purpose | Line Reference |
|----------------|---------|----------------|
| `variable` | Parse variable identifiers | [chapter7/poly/src/Parser.hs:22-25]() |
| `number` | Parse integer literals | [chapter7/poly/src/Parser.hs:27-30]() |
| `bool` | Parse boolean literals | [chapter7/poly/src/Parser.hs:32-34]() |
| `lambda` | Parse lambda expressions | [chapter7/poly/src/Parser.hs:42-48]() |
| `letin` | Parse let expressions | [chapter7/poly/src/Parser.hs:50-58]() |
| `letrecin` | Parse recursive let expressions | [chapter7/poly/src/Parser.hs:60-69]() |
| `ifthen` | Parse conditional expressions | [chapter7/poly/src/Parser.hs:71-79]() |

The parser uses operator precedence parsing for binary operators with the precedence table defined at [chapter7/poly/src/Parser.hs:101-113]().

Sources: [chapter7/poly/src/Parser.hs:19-116]()

### Top-Level Declarations

The language supports several forms of top-level declarations:

```mermaid
graph TD
    subgraph "Declaration Types"
        A["Binding"] --> B["letdecl"]
        A --> C["letrecdecl"]
        A --> D["val"]
    end
    
    subgraph "Desugaring"
        B --> E["let f x y = e"]
        E --> F["(f, \\x -> \\y -> e)"]
        
        C --> G["let rec f x = e"]
        G --> H["(f, fix \\f x -> e)"]
        
        D --> I["expression"]
        I --> J["(it, expression)"]
    end
```

Top-level `let` declarations are syntactic sugar for nested lambda expressions, while `let rec` declarations are desugared using the fixpoint combinator.

Sources: [chapter7/poly/src/Parser.hs:120-145](), [chapter7/poly/README.md:49-71]()

## Type System Features

### Let Polymorphism

The Poly Language implements let polymorphism, which allows let-bound variables to be instantiated at different types in different contexts:

```ocaml
let id x = x;           -- id : forall a. a -> a
id 3;                   -- id instantiated at Int -> Int  
id True;                -- id instantiated at Bool -> Bool
```

This is achieved through the Hindley-Milner type inference algorithm, which generalizes type variables that do not escape their scope.

### Recursive Functions

Recursive functions are supported through two mechanisms:

1. **Let-rec syntax**: `let rec f x = ...` is desugared to use the fixpoint combinator
2. **Explicit fix**: Direct use of the `fix` operator for more complex recursion patterns

The fixpoint operator has type `fix : (a -> a) -> a` and satisfies the equation `fix f = f (fix f)`.

Sources: [chapter7/poly/README.md:61-71](), [chapter7/poly/src/Parser.hs:129-137]()

## Example Programs

### Basic Combinators

The language can express standard combinators and higher-order functions:

```ocaml
-- Identity function
let i x = x;
i : forall a. a -> a

-- K combinator  
let k x y = x;
k : forall a b. a -> b -> a

-- S combinator
let s f g x = f x (g x);
s : forall a b c. ((a -> b) -> c -> a) -> (a -> b) -> c -> b

-- Function composition
let compose f g = \x -> f (g x);
compose : forall a b c. (a -> b) -> (c -> a) -> c -> b
```

### Recursive Definitions

```ocaml
-- Factorial function
let rec factorial n = 
  if (n == 0) 
  then 1 
  else (n * (factorial (n-1)));

-- Fibonacci using explicit fix
let fib = fix (\fib n -> 
  if (n == 0) then 0
  else if (n == 1) then 1  
  else (fib (n-1)) + (fib (n-2)));
```

Sources: [chapter7/poly/README.md:16-44](), [chapter7/poly/test.ml:1-114]()

### Advanced Examples

The test suite includes sophisticated examples demonstrating the language's expressiveness:

| Example Category | Description | File Reference |
|------------------|-------------|----------------|
| Church Encodings | Boolean logic and arithmetic using lambda calculus | [chapter7/poly/test.ml:26-44]() |
| Combinators | SKI combinators and derived functions | [chapter7/poly/test.ml:5-18]() |
| Data Structures | Pairs, lists, and tuple operations | [chapter7/poly/test.ml:65-77]() |
| Higher-Order Functions | Function composition and application | [chapter7/poly/test.ml:89-95]() |

## Implementation Details

### REPL Commands

The language provides a REPL interface with special commands:

| Command | Purpose | Example |
|---------|---------|---------|
| `:type expr` | Show inferred type | `:type let k x y = x` |
| `expr` | Evaluate expression | `let id x = x; id 42` |

### Module System

The parser supports both single expressions and full modules through two main entry points:

- `parseExpr`: Parse a single expression from text
- `parseModule`: Parse a module containing multiple declarations

Sources: [chapter7/poly/src/Parser.hs:156-160]()

### Error Handling

The parser uses Parsec's built-in error handling mechanisms and provides location information for parse errors through the `ParseError` type.

```mermaid
graph LR
    subgraph "Parse Pipeline"
        A["L.Text"] --> B["parseExpr"]
        B --> C["Either ParseError Expr"]
        
        D["FilePath + L.Text"] --> E["parseModule"] 
        E --> F["Either ParseError [(String, Expr)]"]
    end
    
    subgraph "Error Types"
        G["ParseError"] --> H["Location Info"]
        G --> I["Error Message"]
        G --> J["Expected/Unexpected"]
    end
```

Sources: [chapter7/poly/src/Parser.hs:156-160]()

The Poly Language serves as a comprehensive example of implementing ML-style functional programming with sophisticated type inference, making it an excellent stepping stone toward understanding more complex language implementations like the full ProtoHaskell compiler.

---

# Page: Alex and Happy Examples

# Alex and Happy Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter9/happy/Eval.hs](chapter9/happy/Eval.hs)
- [chapter9/happy/Lexer.x](chapter9/happy/Lexer.x)
- [chapter9/happy/Main.hs](chapter9/happy/Main.hs)
- [chapter9/happy/README.md](chapter9/happy/README.md)

</details>



## Purpose and Scope

This section demonstrates practical usage of the Alex lexer generator and Happy parser generator tools through a complete working example. The example implements a simple lambda calculus interpreter that showcases the integration of these parsing tools with evaluation logic. This material focuses on the technical implementation details of using Alex and Happy together to build a functional language processor.

For information about the theoretical foundations of parsing, see [Parsing Theory](#3.3). For advanced parsing techniques and indentation-sensitive parsing, see [Advanced Parsing](#5.1).

## Example Overview

The Alex and Happy example in [chapter9/happy/]() implements a minimal functional language interpreter that supports:

- Lambda expressions with variable binding
- Let expressions for local definitions  
- Boolean and integer literals
- Arithmetic operations (`+`, `-`, `*`, `==`)
- Function application
- Interactive REPL interface

The implementation demonstrates the complete pipeline from source text to evaluated results using industry-standard parsing tools.

### Pipeline Architecture

```mermaid
graph LR
    A["Source Text"] --> B["Alex Lexer<br/>Lexer.x"]
    B --> C["Token Stream<br/>Token"]
    C --> D["Happy Parser<br/>Parser.y"]
    D --> E["AST<br/>Expr"]
    E --> F["Evaluator<br/>Eval.hs"]
    F --> G["Value<br/>VInt | VBool | VClosure"]
```

*Alex and Happy Integration Pipeline*

Sources: [chapter9/happy/Lexer.x:1-77](), [chapter9/happy/Main.hs:8-18](), [chapter9/happy/Eval.hs:56-57]()

## Alex Lexer Implementation

The Alex lexer specification in [chapter9/happy/Lexer.x]() defines the tokenization rules for the language. Alex uses regular expressions to match lexical patterns and produces tokens that the parser can consume.

### Lexical Rules Definition

The lexer defines character classes and tokenization rules:

```
$digit = 0-9
$alpha = [a-zA-Z]  
$eol   = [\n]
```

The main tokenization rules handle keywords, operators, and literals:

| Pattern | Token | Purpose |
|---------|-------|---------|
| `let` | `TokenLet` | Let binding keyword |
| `True`/`False` | `TokenTrue`/`TokenFalse` | Boolean literals |
| `$digit+` | `TokenNum (read s)` | Integer literals |
| `"->"` | `TokenArrow` | Lambda arrow |
| `\\` | `TokenLambda` | Lambda symbol |
| `$alpha [$alpha $digit \_ \']*` | `TokenSym s` | Identifiers |

Sources: [chapter9/happy/Lexer.x:15-42]()

### Token Data Structure

The `Token` datatype defines all possible lexical tokens:

```haskell
data Token 
  = TokenLet | TokenTrue | TokenFalse | TokenIn | TokenLambda
  | TokenNum Int | TokenSym String | TokenArrow | TokenEq
  | TokenAdd | TokenSub | TokenMul | TokenLParen | TokenRParen | TokenEOF
```

The `scanTokens` function provides error handling through the `Except` monad, converting lexical errors into structured error messages.

Sources: [chapter9/happy/Lexer.x:46-76]()

## Happy Parser Integration

While the Happy parser specification file is not included in the provided sources, the integration with the lexer is evident in the main driver code. The parser consumes the token stream produced by Alex and constructs an Abstract Syntax Tree (AST).

### Parser Interface

The parser module provides two key functions:
- `parseTokens :: String -> [Token]` - Exposes the tokenization for debugging
- `parseExpr :: String -> Either String Expr` - Parses complete expressions

The parser handles the language grammar and produces `Expr` values representing the parsed syntax tree.

Sources: [chapter9/happy/Main.hs:10-12]()

## AST and Evaluation Integration

### Expression Types

The AST represents the core language constructs that the parser produces:

```mermaid
graph TD
    A["Expr"] --> B["Lit Literal"]
    A --> C["Var String"] 
    A --> D["Lam String Expr"]
    A --> E["App Expr Expr"]
    A --> F["Op Binop Expr Expr"]
    
    B --> G["LInt Int"]
    B --> H["LBool Bool"]
    
    F --> I["Add | Sub | Mul | Eql"]
```

*AST Expression Structure*

Sources: [chapter9/happy/Eval.hs:24-37]()

### Value Representation

The evaluator defines a `Value` type that represents runtime values:

```haskell
data Value
  = VInt Integer
  | VBool Bool  
  | VClosure String Expr Scope
```

The `VClosure` constructor captures lexical scoping by storing the variable name, body expression, and environment at closure creation time.

Sources: [chapter9/happy/Eval.hs:10-18]()

### Evaluation Environment

The evaluator maintains a `Scope` environment implemented as `Map.Map String Value` for variable lookups. The `eval` function recursively processes the AST while maintaining the lexical environment.

Sources: [chapter9/happy/Eval.hs:22-37]()

## REPL Interface and Usage

### Interactive Processing

The main driver implements a REPL (Read-Eval-Print-Loop) using the Haskeline library:

```mermaid
graph LR
    A["User Input"] --> B["parseTokens<br/>Lexer.x"]
    B --> C["parseExpr<br/>Parser.y"] 
    C --> D["runEval<br/>Eval.hs"]
    D --> E["Display Result"]
    E --> F["Read Next Input"]
    F --> A
```

*REPL Processing Flow*

The `process` function demonstrates the complete pipeline by showing:
1. Token stream from the lexer
2. AST from the parser  
3. Evaluated result from the interpreter

Sources: [chapter9/happy/Main.hs:8-27]()

### Example Sessions

The README demonstrates typical usage:

```
Happy> 42
Tokens: [TokenNum 42]
Syntax: Right (Lit (LInt 42))
42

Happy> (\x -> x) 1  
Tokens: [TokenLParen,TokenLambda,TokenSym "x",TokenArrow,TokenSym "x",TokenRParen,TokenNum 1]
Syntax: Right (App (Lam "x" (Var "x")) (Lit (LInt 1)))
1
```

This output shows the three-stage processing: tokenization, parsing, and evaluation.

Sources: [chapter9/happy/README.md:14-24]()

## Build Configuration and Project Structure

### File Organization

| File | Purpose | Tool |
|------|---------|------|
| `Lexer.x` | Lexical specification | Alex |
| `Parser.y` | Grammar specification | Happy |
| `Syntax.hs` | AST definitions | Haskell |
| `Eval.hs` | Interpreter implementation | Haskell |
| `Main.hs` | REPL driver | Haskell |

### Build Process

The project uses Cabal for build management. The Alex and Happy tools generate Haskell source files during the build process:

- `alex Lexer.x` produces `Lexer.hs`
- `happy Parser.y` produces `Parser.hs`

These generated files are then compiled with the hand-written Haskell modules to produce the final executable.

Sources: [chapter9/happy/README.md:6-10]()

## Error Handling Strategy

### Lexical Error Handling

The Alex lexer uses the `Except` monad to handle invalid input:

```haskell
scanTokens :: String -> Except String [Token]
```

When `alexScan` returns `AlexError`, the lexer throws a descriptive error message.

### Parse and Runtime Errors

The system provides structured error handling at multiple levels:
- Parse errors from malformed syntax
- Runtime errors from type mismatches in operations
- Variable lookup failures

Sources: [chapter9/happy/Lexer.x:64-74](), [chapter9/happy/Eval.hs:44-51](), [chapter9/happy/Main.hs:14-27]()

---

# Page: Development and Maintenance

# Development and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [deploy.sh](deploy.sh)
- [run-tests.sh](run-tests.sh)

</details>



This document covers the development workflow, build systems, testing procedures, and deployment processes for the Write You a Haskell project. It provides essential information for contributors and maintainers who need to understand how the project is structured, built, tested, and deployed.

For detailed information about the documentation generation system, see [Documentation System](#8.1). For contribution guidelines and deployment procedures, see [Contributing and Deployment](#8.2).

## Development Workflow

The Write You a Haskell project follows a documentation-driven development approach where both tutorial content and code examples are maintained in parallel. The project serves dual purposes as an educational resource and a working compiler implementation.

### Project Structure and Maintenance

```mermaid
graph TB
    subgraph "Source_Control"
        A["GitHub Repository<br/>sdiehl/write-you-a-haskell"]
        B["Branch: master<br/>Main development branch"]
        C["Pull Requests<br/>Contribution mechanism"]
    end
    
    subgraph "Content_Types"
        D["Markdown Chapters<br/>000_introduction.md, 001_basics.md"]
        E["Code Examples<br/>chapter*/ directories"]
        F["Build Configuration<br/>Makefile, .travis.yml"]
        G["Assets<br/>img/, template files"]
    end
    
    subgraph "Quality_Assurance"
        H["Travis CI<br/>Automated testing"]
        I["run-tests.sh<br/>Test execution"]
        J["Manual Review<br/>Content validation"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    D --> H
    E --> H
    F --> H
    H --> I
    I --> J
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [.travis.yml:1-13](), [run-tests.sh:1-3]()

## Build and Test System

The project uses a multi-stage build system that handles both code compilation and documentation generation. The primary build orchestration is handled through Make, with additional automation provided by Travis CI.

### Build Pipeline

```mermaid
graph LR
    subgraph "Local_Development"
        A["make<br/>Primary build target"]
        B["Makefile<br/>Build orchestration"]
        C["run-tests.sh<br/>Test runner script"]
    end
    
    subgraph "CI_Environment"
        D["Travis CI<br/>Automated testing"]
        E["cabal install pandoc<br/>Documentation toolchain"]
        F["GHC 7.8<br/>Haskell compiler"]
    end
    
    subgraph "Output_Validation"
        G["Code Compilation<br/>Haskell examples"]
        H["Documentation Build<br/>HTML/PDF generation"]
        I["Test Results<br/>Build status"]
    end
    
    A --> B
    B --> C
    C --> G
    C --> H
    D --> E
    D --> F
    E --> H
    F --> G
    G --> I
    H --> I
    
    style D fill:#f9f9f9
    style A fill:#f9f9f9
```

Sources: [.travis.yml:1-13](), [run-tests.sh:1-3]()

### Testing Configuration

The testing system is configured through several key files:

| Component | File | Purpose |
|-----------|------|---------|
| CI Configuration | `.travis.yml` | Defines build environment and dependencies |
| Test Runner | `run-tests.sh` | Executes build and test commands |
| Build System | `Makefile` | Contains build targets and documentation generation |

The Travis CI configuration specifies:
- **Language**: Haskell
- **GHC Version**: 7.8 (with 7.10 commented out)
- **Dependencies**: Pandoc for documentation generation
- **Test Command**: Executes `run-tests.sh`

Sources: [.travis.yml:3-12]()

## Deployment Process

The deployment system uses a simple but effective approach for publishing the generated documentation to a web server. The deployment is handled through shell scripts that copy files to an EC2 instance.

### Deployment Pipeline

```mermaid
graph TD
    subgraph "Local_Build"
        A["tutorial.html<br/>Generated documentation"]
        B["WYAH.pdf<br/>PDF version"]
        C["deploy.sh<br/>Deployment script"]
    end
    
    subgraph "File_Preparation"
        D["cp tutorial.html index.html<br/>Create index file"]
        E["rsync -v *.html ec2:~<br/>Upload HTML files"]
        F["rsync -v WYAH.pdf ec2:~<br/>Upload PDF"]
    end
    
    subgraph "Server_Deployment"
        G["ssh ec2 'sudo mv *.html /srv/http/fun/'<br/>Move HTML to web directory"]
        H["ssh ec2 'sudo mv WYAH.pdf /srv/http/fun/'<br/>Move PDF to web directory"]
        I["rm -f index.html<br/>Cleanup local files"]
    end
    
    A --> D
    B --> F
    C --> D
    D --> E
    E --> G
    F --> H
    G --> I
    H --> I
    
    style C fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

Sources: [deploy.sh:1-7]()

### Deployment Steps

The deployment process follows these steps:

1. **File Preparation**: Copy `tutorial.html` to `index.html` for web server defaults
2. **Upload**: Use `rsync` to transfer HTML and PDF files to the EC2 server
3. **Server Placement**: SSH into the server and move files to `/srv/http/fun/`
4. **Cleanup**: Remove temporary local files

The deployment script assumes:
- SSH access to an EC2 instance configured with the alias `ec2`
- Web server document root at `/srv/http/fun/`
- Sudo privileges for moving files to the web directory

Sources: [deploy.sh:1-6]()

## Maintenance Procedures

### Regular Maintenance Tasks

| Task | Frequency | Description |
|------|-----------|-------------|
| Dependency Updates | Monthly | Update Haskell dependencies and documentation tools |
| Content Review | Per contribution | Validate tutorial accuracy and code examples |
| Link Checking | Quarterly | Verify external links and references |
| Server Monitoring | Ongoing | Monitor deployment server health |

### Development Environment Setup

Contributors need to set up several components:

1. **Haskell Environment**: GHC 7.8 or compatible version
2. **Documentation Tools**: Pandoc for document generation
3. **Build Tools**: Make for build orchestration
4. **Optional**: LaTeX for PDF generation (commented in Travis config)

### Troubleshooting Common Issues

- **Build Failures**: Check GHC version compatibility and dependency availability
- **Documentation Errors**: Verify Pandoc installation and template file accessibility
- **Deployment Issues**: Confirm SSH access and server permissions
- **Test Failures**: Review `run-tests.sh` output and Make targets

Sources: [.travis.yml:8-12](), [run-tests.sh:1-3]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [010_renamer.md](010_renamer.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [img/cover-kindle.jpg](img/cover-kindle.jpg)
- [template.html](template.html)
- [template.latex](template.latex)

</details>



The documentation system for Write You a Haskell is a sophisticated build pipeline that converts markdown source files into multiple publication formats including HTML, PDF, and EPUB. The system uses Pandoc as the primary document converter with custom templates, filters, and build automation to generate professional-quality tutorial documentation.

For information about contributing content or deploying the documentation, see [Contributing and Deployment](#8.2).

## Build System Architecture

The documentation build system is orchestrated by a comprehensive Makefile that manages dependencies, applies transformations, and generates multiple output formats from the same markdown sources.

```mermaid
graph TD
    subgraph "Source Files"
        A["README.md"] 
        B["index.md"]
        C["000_introduction.md<br/>001_basics.md<br/>002_parsers.md<br/>..."]
        D["img/ directory<br/>Images & Assets"]
    end
    
    subgraph "Build System"
        E["Makefile<br/>Build Orchestration"]
        F["includes.hs<br/>Pandoc Filter"]
        G["Stack/Cabal<br/>Dependency Management"]
    end
    
    subgraph "Templates & Styling"
        H["template.html<br/>HTML Template"]
        I["template.latex<br/>PDF Template"] 
        J["css/style.css<br/>Stylesheet"]
    end
    
    subgraph "Processing Tools"
        K["Pandoc<br/>Document Converter"]
        L["XeLaTeX<br/>PDF Engine"]
        M["ImageMagick<br/>Image Conversion"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    E --> G
    H --> K
    I --> K
    J --> K
    F --> K
    K --> L
    K --> M
    
    style E fill:#f9f9f9
    style K fill:#f9f9f9
```

**Sources:** [Makefile:1-56](), [README.md:62-98]()

## Content Processing Pipeline

The documentation system processes content through a well-defined pipeline that transforms markdown sources into multiple output formats while maintaining consistency and quality.

```mermaid
graph LR
    subgraph "Input Processing"
        A["SRC_markdown_files"]
        B["includes.hs_filter"]
        C["PANDOC_flags_configuration"]
    end
    
    subgraph "Pandoc Processing"
        D["pandoc_converter"]
        E["template_application"]
        F["syntax_highlighting"]
        G["mathjax_integration"]
    end
    
    subgraph "Output Generation"
        H["individual_html_files"]
        I["combined_pdf_WYAH.pdf"]
        J["epub_WYAH.epub"] 
        K["tutorial_html"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    E --> H
    E --> I
    E --> J
    E --> K
    
    style D fill:#f9f9f9
```

The pipeline uses specific Pandoc flags configured in the Makefile:
- `--standalone --toc --toc-depth=2` for document structure
- `--mathjax` for mathematical notation rendering
- `--highlight-style pygments` for syntax highlighting
- Custom filters through `includes.hs` for preprocessing

**Sources:** [Makefile:1-10](), [Makefile:35-42]()

## Template System

The documentation system uses two primary templates to ensure consistent formatting across different output formats.

### HTML Template Structure

The HTML template provides a responsive web interface with navigation and styling integration:

```mermaid
graph TB
    subgraph "HTML Template Components"
        A["template_html_head"]
        B["navigation_sidebar"]  
        C["table_of_contents"]
        D["main_content_body"]
        E["javascript_integration"]
    end
    
    subgraph "External Dependencies"
        F["Google_Fonts_Inconsolata"]
        G["MathJax_CDN"]
        H["Bootstrap_CSS"]
        I["Google_Analytics"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    B --> C
    C --> D
    D --> E
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
```

Key template features include:
- Responsive design with sidebar navigation [template.html:54-62]()
- MathJax integration for mathematical notation [template.html:37-42]()
- Syntax highlighting CSS integration [template.html:29-33]()
- Analytics tracking [template.html:18-27]()

**Sources:** [template.html:1-75]()

### LaTeX Template Structure

The LaTeX template generates professional PDF output with custom typography and layout:

```mermaid
graph TB
    subgraph "LaTeX Template Structure"
        A["document_class_configuration"]
        B["font_specification"]
        C["title_page_design"]
        D["copyright_page"]
        E["table_of_contents"]
        F["content_body"]
    end
    
    subgraph "Typography System"
        G["Adobe_Garamond_Pro"]
        H["Source_Code_Pro"]
        I["custom_geometry"]
        J["hyperref_configuration"]
    end
    
    A --> B
    B --> G
    B --> H
    B --> I
    C --> D
    D --> E
    E --> F
    A --> J
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

The LaTeX template includes sophisticated features:
- Custom title page with branding [template.latex:188-217]()
- Professional typography using Adobe Garamond Pro [template.latex:57-61]()
- Copyright page with Creative Commons licensing [template.latex:238-264]()
- Hyperlink styling and PDF metadata [template.latex:138-147]()

**Sources:** [template.latex:1-315]()

## Build Targets and Output Formats

The Makefile defines multiple build targets for different output formats and use cases:

| Target | Output | Description |
|--------|--------|-------------|
| `all` | `*.html` files | Individual HTML pages for each chapter |
| `pdf` | `WYAH.pdf` | Combined PDF document using XeLaTeX |
| `epub` | `WYAH.epub` | EPUB format for e-readers |
| `top` | `tutorial.html` | Single-page HTML tutorial |
| `index` | `index.html` | Main index page |

### Build Dependencies

```mermaid
graph TD
    subgraph "System Dependencies"
        A["texlive_xetex"]
        B["texlive_latex_extra"] 
        C["ImageMagick_convert"]
        D["Stack_Haskell_toolchain"]
    end
    
    subgraph "Haskell Dependencies"
        E["pandoc_executable"]
        F["includes_hs_filter"]
    end
    
    subgraph "Build Outputs"
        G["html_files"]
        H["pdf_output"]
        I["epub_output"]
    end
    
    A --> H
    B --> H
    C --> G
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    
    style E fill:#f9f9f9
```

The system requires specific LaTeX packages for PDF generation:
- `texlive-xetex` for XeLaTeX engine [README.md:78]()
- `texlive-latex-extra` for additional LaTeX packages [README.md:78]()
- Font packages like `zapfding` [README.md:80]()

**Sources:** [Makefile:28-56](), [README.md:74-82]()

## Content Organization

The documentation system processes chapters in a specific order defined in the Makefile:

```mermaid
graph TD
    subgraph "Chapter Processing Order"
        A["000_introduction_md"]
        B["001_basics_md"]
        C["002_parsers_md"]
        D["003_lambda_calculus_md"]
        E["004_type_systems_md"]
        F["005_evaluation_md"]
        G["006_hindley_milner_md"]
        H["007_path_md"]
        I["008_extended_parser_md"]
        J["009_datatypes_md"]
        K["010_renamer_md"]
        L["026_llvm_md"]
    end
    
    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L
    
    style A fill:#f9f9f9
    style L fill:#f9f9f9
```

The `SRC` variable in the Makefile explicitly defines the chapter order [Makefile:12-23](), ensuring consistent navigation and PDF generation. Some chapters are commented out, indicating work-in-progress content [Makefile:24-25]().

**Sources:** [Makefile:11-26](), [README.md:33-60]()

## Filter System

The documentation system uses a custom Pandoc filter (`includes.hs`) to preprocess content before conversion. This filter likely handles:
- Code inclusion from external files
- Cross-references between chapters  
- Custom markup processing
- Image path resolution

The filter is applied to all conversion targets [Makefile:35-49](), ensuring consistent preprocessing across HTML, PDF, and EPUB outputs.

**Sources:** [Makefile:6](), [Makefile:35-49]()

---

# Page: Contributing and Deployment

# Contributing and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [deploy.sh](deploy.sh)
- [run-tests.sh](run-tests.sh)

</details>



This document covers the contribution workflow and deployment infrastructure for the Write You a Haskell tutorial repository. It explains how community contributions are integrated, how the documentation is built and tested, and how updates are deployed to the live website.

For information about the documentation generation system itself, see [Documentation System](#8.1). For details about the repository structure and getting started with development, see [Getting Started](#2).

## Contribution Workflow

The Write You a Haskell project follows a standard open-source contribution model where contributors fork the repository, make changes, and submit pull requests. All contributions go through automated testing before being merged.

### Build System Integration

The project uses a `Makefile`-based build system that coordinates documentation generation and code compilation. Contributors can test their changes locally using the build scripts.

```mermaid
graph TD
    A["Contributor Fork"] --> B["Local Development"]
    B --> C["run-tests.sh"]
    C --> D["make command"]
    D --> E["Pandoc Generation"]
    E --> F["Local Testing"]
    F --> G["Pull Request"]
    G --> H["Travis CI Build"]
    H --> I["Automated Testing"]
    I --> J["Merge to Main"]
    J --> K["deploy.sh Execution"]
```

**Contribution Workflow Diagram**

Sources: [run-tests.sh:1-3](), [.travis.yml:1-13](), [deploy.sh:1-7]()

### Testing Process

The testing process is automated through the `run-tests.sh` script, which executes the main build process to verify that all documentation can be generated successfully.

| Script | Purpose | Commands |
|--------|---------|----------|
| `run-tests.sh` | Primary test execution | `make` |
| `.travis.yml` | CI configuration | `pandoc` installation, test execution |

The test script primarily focuses on ensuring that the documentation build process completes without errors, which includes:
- Markdown to HTML conversion
- Cross-reference validation
- Asset linking verification

Sources: [run-tests.sh:1-2]()

## Continuous Integration

The project uses Travis CI for automated testing of all pull requests and commits to the main branch.

### Travis CI Configuration

The CI environment is configured to support Haskell development and documentation generation:

```mermaid
graph LR
    A["GitHub Push/PR"] --> B["Travis CI Trigger"]
    B --> C["GHC 7.8 Environment"]
    C --> D["cabal install pandoc"]
    D --> E["./run-tests.sh"]
    E --> F["Build Status"]
    F --> G["Merge Gate"]
```

**Travis CI Pipeline**

The Travis configuration specifies:
- **Language**: Haskell with GHC 7.8 support
- **Dependencies**: Pandoc installation via cabal
- **Test Command**: Execution of `run-tests.sh`

Sources: [.travis.yml:1-13]()

### Build Dependencies

The CI system requires specific tools for documentation generation:

- **Pandoc**: Document converter for multiple output formats
- **GHC 7.8**: Haskell compiler for code examples
- **Standard Unix tools**: For shell script execution

Note that PDF generation components are commented out in the current configuration, indicating that PDF builds may be handled separately from the CI process.

Sources: [.travis.yml:8-9]()

## Deployment Process

The deployment system automatically publishes successful builds to the live website using a custom deployment script.

### Deployment Script Architecture

```mermaid
graph TD
    A["Successful Build"] --> B["deploy.sh Execution"]
    B --> C["tutorial.html → index.html"]
    C --> D["rsync HTML files"]
    D --> E["SSH to ec2 server"]
    E --> F["sudo mv to /srv/http/fun/"]
    F --> G["rsync WYAH.pdf"]
    G --> H["PDF deployment"]
    H --> I["Cleanup index.html"]
```

**Deployment Process Flow**

Sources: [deploy.sh:1-7]()

### Server Infrastructure

The deployment targets a remote server accessible via SSH with the alias `ec2`. The deployment process involves:

1. **File Preparation**: Converting `tutorial.html` to `index.html` for web serving
2. **HTML Deployment**: Using `rsync` to transfer HTML files efficiently
3. **Server Placement**: Moving files to `/srv/http/fun/` with sudo privileges
4. **PDF Deployment**: Separate transfer and placement of the PDF version
5. **Cleanup**: Removing temporary files after deployment

| Step | Command | Purpose |
|------|---------|---------|
| 1 | `cp tutorial.html index.html` | Prepare main page |
| 2 | `rsync -v *.html ec2:~` | Transfer HTML files |
| 3 | `ssh ec2 'sudo mv *.html /srv/http/fun/'` | Deploy to web directory |
| 4 | `rsync -v WYAH.pdf ec2:~` | Transfer PDF |
| 5 | `ssh ec2 'sudo mv WYAH.pdf /srv/http/fun/'` | Deploy PDF |
| 6 | `rm -f index.html` | Clean up temporary files |

Sources: [deploy.sh:1-6]()

## Publication Pipeline

The complete publication process integrates build, test, and deployment phases:

```mermaid
graph TB
    subgraph "Development Phase"
        A["Markdown Sources"] --> B["Local Testing"]
        B --> C["Git Commit"]
    end
    
    subgraph "Integration Phase"
        C --> D["Travis CI Build"]
        D --> E["run-tests.sh"]
        E --> F["make execution"]
        F --> G["Build Validation"]
    end
    
    subgraph "Deployment Phase"
        G --> H["deploy.sh trigger"]
        H --> I["tutorial.html preparation"]
        I --> J["rsync to ec2"]
        J --> K["Live Website Update"]
    end
    
    subgraph "Published Formats"
        K --> L["HTML Tutorial"]
        K --> M["PDF Download"]
        K --> N["dev.stephendiehl.com/fun/"]
    end
```

**Complete Publication Pipeline**

This automated pipeline ensures that:
- All changes are tested before deployment
- Multiple output formats are maintained consistently
- The live website stays synchronized with the repository
- Contributors receive immediate feedback on build status

Sources: [.travis.yml:11-12](), [run-tests.sh:1-2](), [deploy.sh:1-7]()

## Contributing Guidelines

Contributors should be aware of several key aspects when submitting changes:

### Build System Requirements

- Changes must pass the `make` build process
- Documentation must generate without errors
- All cross-references and links must be valid

### Testing Locally

Before submitting pull requests, contributors should run:
```bash
./run-tests.sh
```

This executes the same validation process used in CI, helping catch issues early.

### File Naming Conventions

The deployment system expects specific file naming patterns:
- `tutorial.html` serves as the primary documentation output
- `WYAH.pdf` provides the consolidated PDF version
- Asset files must be properly referenced for deployment

Sources: [deploy.sh:1](), [deploy.sh:4]()