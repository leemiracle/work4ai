<!-- source: DeepWiki mcp.deepwiki.com · repo gopherjs/gopherjs · page 2 Compiler Core · fetched 2026-11-17 -->

# Compiler Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/compiler_test.go](compiler/compiler_test.go)
- [compiler/expressions.go](compiler/expressions.go)
- [compiler/internal/symbol/symbol.go](compiler/internal/symbol/symbol.go)
- [compiler/linkname/linkname.go](compiler/linkname/linkname.go)
- [compiler/linkname/linkname_test.go](compiler/linkname/linkname_test.go)
- [compiler/package.go](compiler/package.go)
- [compiler/sources/sources.go](compiler/sources/sources.go)
- [compiler/statements.go](compiler/statements.go)
- [compiler/utils.go](compiler/utils.go)
- [internal/errorList/errorList.go](internal/errorList/errorList.go)

</details>



This document provides a high-level overview of the GopherJS compiler core architecture, which is responsible for translating Go code into JavaScript. The compiler core sits at the heart of the GopherJS system, handling the transformation of Go source code through various stages until it produces executable JavaScript.

For information about the build system that manages package loading and dependency resolution, see [Build System](#3). For details about the runtime system that supports the compiled Go code, see [Runtime System](#4).

## Compiler Architecture Overview

The GopherJS compiler transforms Go source code into JavaScript through a multi-stage process. At its core, it maintains separate contexts for packages and functions, and processes Go code at both the expression and statement level.

```mermaid
flowchart TD
    subgraph "Input"
        GoSources["Go Source Files"]
    end

    subgraph "Compiler Core"
        Prep["PrepareAllSources\nParsing & Analysis"]
        Comp["Compile\nTranslation"]
        
        subgraph "Translation Components"
            ExpTrans["Expression Translation"]
            StmtTrans["Statement Translation"]
            TypeTrans["Type Translation"]
            DCE["Dead Code Elimination"]
        end
    end

    subgraph "Output"
        JSOutput["JavaScript Output"]
    end

    GoSources --> Prep
    Prep --> Comp
    
    Comp --> ExpTrans
    Comp --> StmtTrans
    Comp --> TypeTrans
    Comp --> DCE
    
    ExpTrans --> JSOutput
    StmtTrans --> JSOutput
    TypeTrans --> JSOutput
    DCE --> JSOutput
```

Sources: [compiler/package.go:153-225](), [compiler/expressions.go:36-831](), [compiler/statements.go:18-834]()

## Core Data Structures

The compiler uses several primary data structures to maintain state and context during compilation:

### Package and Function Contexts

```mermaid
classDiagram
    class pkgContext {
        +Info: analysis.Info
        +Collector: dce.Collector
        +additionalSelections: map
        +typesCtx: *types.Context
        +typeNames: typesutil.TypeNames
        +pkgVars: map[string]string
        +anonTypes: []*types.TypeName
        +escapingVars: map[*types.Var]bool
        +fileSet: *token.FileSet
        +errList: errorList.ErrorList
        +instanceSet: *typeparams.PackageInstanceSets
    }
    
    class funcContext {
        +FuncInfo: *analysis.FuncInfo
        +instance: typeparams.Instance
        +funcRef: string
        +pkgCtx: *pkgContext
        +parent: *funcContext
        +sig: *typesutil.Signature
        +allVars: map[string]int
        +localVars: []string
        +flowDatas: map[*types.Label]*flowData
        +output: []byte
        +objectNames: map[types.Object]string
    }
    
    pkgContext <-- funcContext : contains
    funcContext <-- funcContext : parent-child 
```

- **pkgContext**: Maintains compiler context for a specific package including type information, dependencies, and the package's environment.
- **funcContext**: Represents a lexical scope for generated JavaScript code, maintaining information about a function's variables, flow control, and generated code.

Sources: [compiler/package.go:20-47](), [compiler/package.go:49-117]()

### Archive Structure

The resulting output of compilation is an `Archive` containing the JavaScript representation of the Go package:

```mermaid
classDiagram
    class Archive {
        +ImportPath: string
        +Name: string
        +Imports: []string
        +Package: *types.Package
        +Declarations: []*Decl
        +FileSet: *token.FileSet
        +Minified: bool
        +GoLinknames: []linkname.GoLinkname
    }
```

Sources: [compiler/package.go:215-224]()

## Compilation Process

The compilation process involves several key phases:

### 1. Source Preparation

Before translation begins, the compiler prepares all source files:

```mermaid
flowchart TD
    Start(["Start"]) --> Sort["Sort Files\nEnsure Reproducible Order"]
    Sort --> TypeCheck["Type Checking\nGo Source Files"]
    TypeCheck --> GLN["Parse Go Linknames\nCompiler Directives"]
    GLN --> Simplify["Simplify AST\nReduce Complexity"]
    Simplify --> Collect["Collect Generic Instances\nResolve Type Parameters"]
    Collect --> Analyze["Static Analysis\nBlocking & Escaping"]
    Analyze --> Propagate["Propagate Analysis\nAcross Packages"]
    Propagate --> Ready(["Ready for Compilation"])
```

Sources: [compiler/package.go:227-283](), [compiler/sources/sources.go:66-194]()

### 2. Translation Process

The main `Compile` function orchestrates the translation of Go code to JavaScript:

```mermaid
flowchart TD
    Start(["Start Compilation"]) --> Root["Create Root Context"]
    Root --> ImportDecls["Process Import Declarations"]
    ImportDecls --> TopLevel["Identify Top-Level Objects\nVars, Functions, Types"]
    TopLevel --> VarDecls["Translate Variable Declarations"]
    VarDecls --> FuncDecls["Translate Function Declarations"]
    FuncDecls --> TypeDecls["Translate Named Type Declarations"]
    TypeDecls --> AnonTypeDecls["Translate Anonymous Types"]
    AnonTypeDecls --> Combine["Combine All Declarations"]
    Combine --> Archive["Generate JavaScript Archive"]
    Archive --> End(["End Compilation"])
```

Sources: [compiler/package.go:153-225]()

## Expression Translation

Expression translation is a critical part of the compiler, responsible for converting Go expressions to their JavaScript equivalents. This is handled by the `translateExpr` function.

```mermaid
flowchart TD
    subgraph "Expression Types"
        Literals["Literals\nStrings, Numbers, etc."]
        Identifiers["Identifiers\nVariables, Constants"]
        Operators["Operators\n+, -, *, /, etc."]
        FuncCalls["Function Calls"]
        Selectors["Selectors\nField Access"]
        Indexing["Indexing\nArrays, Slices, Maps"]
        TypeAssert["Type Assertions"]
        ComposLit["Composite Literals"]
    end

    Input["Go Expression"] --> Analyze["Analyze Expression Type"]
    Analyze --> Const{"Is Constant?"}
    
    Const -->|Yes| ConstVal["Translate Constant Value"]
    Const -->|No| ExprType["Determine Expression Type"]
    
    ExprType --> Literals
    ExprType --> Identifiers
    ExprType --> Operators
    ExprType --> FuncCalls
    ExprType --> Selectors
    ExprType --> Indexing
    ExprType --> TypeAssert
    ExprType --> ComposLit
    
    Literals --> GenerateJS["Generate JavaScript Expression"]
    Identifiers --> GenerateJS
    Operators --> GenerateJS
    FuncCalls --> GenerateJS
    Selectors --> GenerateJS
    Indexing --> GenerateJS
    TypeAssert --> GenerateJS
    ComposLit --> GenerateJS
    ConstVal --> GenerateJS
```

Sources: [compiler/expressions.go:36-831]()

## Statement Translation

The `translateStmt` function handles conversion of Go statements to JavaScript:

```mermaid
flowchart TD
    subgraph "Statement Types"
        Block["Block Statements"]
        If["If Statements"]
        Switch["Switch Statements"]
        For["For Statements"]
        Range["Range Statements"]
        Return["Return Statements"]
        Defer["Defer Statements"]
        Go["Go Statements"]
        Assign["Assignment Statements"]
        Decl["Declaration Statements"]
        Send["Channel Send"]
        Select["Select Statements"]
    end

    Input["Go Statement"] --> Filter["Apply Statement Filters"]
    Filter --> Pos["Record Source Position"]
    
    Pos --> StmtType["Determine Statement Type"]
    
    StmtType --> Block
    StmtType --> If
    StmtType --> Switch
    StmtType --> For
    StmtType --> Range
    StmtType --> Return
    StmtType --> Defer
    StmtType --> Go
    StmtType --> Assign
    StmtType --> Decl
    StmtType --> Send
    StmtType --> Select
    
    Block --> Emit["Emit JavaScript Code"]
    If --> Emit
    Switch --> Emit
    For --> Emit
    Range --> Emit
    Return --> Emit
    Defer --> Emit
    Go --> Emit
    Assign --> Emit
    Decl --> Emit
    Send --> Emit
    Select --> Emit
```

Sources: [compiler/statements.go:18-547]()

## Dead Code Elimination

Dead code elimination (DCE) is a key optimization step in the compiler. It identifies and removes code that is never executed, reducing the size of the generated JavaScript.

```mermaid
flowchart TD
    Start(["Start DCE"]) --> Collect["Collect Program Dependencies"]
    Collect --> MarkRoot["Mark Root Functions\nmain(), init()"]
    MarkRoot --> Traverse["Traverse Dependency Graph"]
    Traverse --> Remove["Remove Unused Code"]
    Remove --> End(["End DCE"])
```

Sources: [compiler/package.go:173-199]()

## Type System and Generic Support

The compiler includes robust support for Go's type system, including generics (type parameters):

```mermaid
flowchart TD
    subgraph "Type Handling"
        Basic["Basic Types\nint, string, etc."]
        Composite["Composite Types\nslice, map, etc."]
        Named["Named Types\nstructs, interfaces"]
        Generic["Generic Types\ntype parameters"]
    end
    
    Input["Go Type"] --> TypeName["Get JavaScript Type Name"]
    TypeName --> IsGeneric{"Has Type Parameters?"}
    
    IsGeneric -->|Yes| Instances["Collect Type Instances"]
    Instances --> Substitute["Substitute Type Parameters"]
    Substitute --> JSType["Generate JavaScript Type"]
    
    IsGeneric -->|No| JSType
    
    Basic --> JSType
    Composite --> JSType
    Named --> JSType
    Generic --> JSType
```

Sources: [compiler/utils.go:492-531](), [compiler/package.go:284-336]()

## Key Functions

The compiler core is built around several critical functions:

| Function | Description | File |
|----------|-------------|------|
| `Compile` | Main entry point for compiling a package | compiler/package.go |
| `PrepareAllSources` | Prepares sources for compilation | compiler/package.go |
| `translateExpr` | Translates Go expressions to JavaScript | compiler/expressions.go |
| `translateStmt` | Translates Go statements to JavaScript | compiler/statements.go |
| `typeName` | Returns JavaScript name for a Go type | compiler/utils.go |
| `objectName` | Returns JavaScript name for a Go object | compiler/utils.go |
| `translateCall` | Handles function call translation | compiler/expressions.go |
| `translateLoopingStmt` | Translates loop statements | compiler/statements.go |

Sources: [compiler/package.go:153-225](), [compiler/package.go:227-283](), [compiler/expressions.go:36-831](), [compiler/statements.go:18-547](), [compiler/utils.go:492-531](), [compiler/utils.go:411-440](), [compiler/expressions.go:833-849](), [compiler/statements.go:637-695]()

## Workflow Integration

The compiler core interacts with other components of the GopherJS system:

```mermaid
flowchart LR
    subgraph "Input"
        CLI["Command-line Interface"]
        GoFiles["Go Source Files"]
    end
    
    subgraph "Compiler Core"
        Prepare["Source Preparation"]
        Compile["Compilation"]
        Translate["Translation"]
    end
    
    subgraph "Output"
        Runtime["Runtime Environment"]
        JSFiles["JavaScript Files"]
    end
    
    CLI --> Prepare
    GoFiles --> Prepare
    
    Prepare --> Compile
    Compile --> Translate
    
    Translate --> Runtime
    Translate --> JSFiles
```

Sources: [compiler/package.go:153-225](), [compiler/package.go:227-283]()

## Error Handling

The compiler implements robust error handling to provide meaningful feedback:

```mermaid
flowchart TD
    Error["Error Detected"] -->|Panic Recovery| Classify{"Error Type?"}
    
    Classify -->|Compilation Error| Format["Format Error Message\nwith Source Position"]
    Classify -->|Import Error| FormatImport["Format Import Error"]
    Classify -->|Type Error| FormatType["Format Type Error"]
    
    Format --> Return["Return Error Message"]
    FormatImport --> Return
    FormatType --> Return
```

Sources: [compiler/package.go:158-172](), [compiler/statements.go:26-47](), [internal/errorList/errorList.go:12-68]()

The Compiler Core forms the foundation of GopherJS, enabling the translation of Go programs into JavaScript. It carefully handles the complexities of Go's type system, control flow mechanisms, and concurrency model, producing JavaScript code that faithfully represents the original Go program's behavior.

---

