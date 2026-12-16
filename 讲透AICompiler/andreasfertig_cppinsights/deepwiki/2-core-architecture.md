<!-- source: DeepWiki mcp.deepwiki.com · repo andreasfertig/cppinsights · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [Insights.h](Insights.h)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStaticStrings.h](InsightsStaticStrings.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [tests/EduCoroutineFunctionTemplateTest.cpp](tests/EduCoroutineFunctionTemplateTest.cpp)
- [tests/EduCoroutineFunctionTemplateTest.expect](tests/EduCoroutineFunctionTemplateTest.expect)
- [tests/ForStmtMultipleInitsTest.expect](tests/ForStmtMultipleInitsTest.expect)
- [tests/ForStmtWithLambdaInInitTest.expect](tests/ForStmtWithLambdaInInitTest.expect)
- [tests/Issue45Example.expect](tests/Issue45Example.expect)
- [tests/Issue45Example11.expect](tests/Issue45Example11.expect)
- [tests/Issue45ExampleFor2While.expect](tests/Issue45ExampleFor2While.expect)
- [tests/Issue682.cpp](tests/Issue682.cpp)
- [tests/Issue682.expect](tests/Issue682.expect)
- [tests/RangeForStmtHandler6Test.expect](tests/RangeForStmtHandler6Test.expect)
- [tests/p1938.cpp](tests/p1938.cpp)
- [tests/p1938.expect](tests/p1938.expect)
- [tests/p2573Test.cpp](tests/p2573Test.cpp)
- [tests/p2573Test.expect](tests/p2573Test.expect)

</details>



This page provides a comprehensive overview of C++ Insights' core architecture, explaining how the different components work together to transform C++ code. We'll examine the transformation pipeline, the key components, and their interactions within the system.

## Overview

C++ Insights is a tool that transforms C++ source code to expose compiler-implicit operations. Its architecture centers around traversing Clang's Abstract Syntax Tree (AST) and generating transformed code that makes implicit code constructs explicit.

```mermaid
flowchart TB
    subgraph "Transformation Pipeline"
        SourceCode["C++ Source Code"] --> Clang["Clang Tooling"]
        Clang --> AST["Abstract Syntax Tree (AST)"]
        AST --> CodeGen["Code Generator"]
        CodeGen --> OutputCode["Transformed Code"]
    end

    subgraph "Core Components"
        CodeGenerator["CodeGenerator"] --> |uses| InsightsHelpers["InsightsHelpers"]
        CodeGenerator --> |uses| OutputFormatHelper["OutputFormatHelper"]
        CodeGenerator --> |has variants| CGVariants["CodeGenerator Variants"]
        CGVariants --> CfrontCodeGenerator["CfrontCodeGenerator"]
        CGVariants --> CoroutinesCodeGenerator["CoroutinesCodeGenerator"]
    end

    CodeGen --> CodeGenerator
```

Sources: [Insights.cpp:174-215](), [CodeGenerator.h:86-461]()

## Transformation Pipeline

The transformation pipeline is the core of C++ Insights and follows these steps:

1. **Input Processing**: C++ source code is read as input.
2. **Clang Parsing**: Clang parses the input code into an AST.
3. **AST Traversal**: C++ Insights traverses the AST using the CodeGenerator.
4. **Transformation**: The CodeGenerator transforms each AST node into explicit code.
5. **Output Generation**: The transformed code is formatted and written to output.

```mermaid
sequenceDiagram
    participant Source as "Source Code"
    participant CI as "CompilerInstance"
    participant AST as "ASTContext"
    participant CG as "CodeGenerator"
    participant Output as "Transformed Output"
    
    Source->>CI: Parse source
    CI->>AST: Build AST
    
    loop For each declaration
        AST->>CG: Process Decl
        CG->>CG: Process child nodes
        CG->>Output: Generate code
    end
```

Sources: [Insights.cpp:197-303](), [CodeGenerator.cpp:74-136]()

## Core Components

### CompilerInstance and ASTContext

The entry point to C++ Insights' transformation is the Clang infrastructure, particularly:

- `CompilerInstance`: Manages the compilation process
- `ASTContext`: Provides access to the AST created by Clang

These are made globally accessible through `GetGlobalCI()` and `GetGlobalAST()` functions.

Sources: [Insights.cpp:80-91](), [Insights.h:31-37]()

### CodeGenerator

The `CodeGenerator` class is the heart of C++ Insights. It traverses the AST and generates explicit code for each construct. It contains methods for handling different types of AST nodes (declarations, statements, expressions, etc.).

```mermaid
classDiagram
    class CodeGenerator {
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Decl* decl)
        +InsertArg(const Stmt* stmt)
        +InsertTemplateArgs(const T& t)
        #HandleCompoundStmt(const CompoundStmt*)
        #FormatCast(castName, destType, subExpr, castKind)
    }
    
    class CfrontCodeGenerator {
        +InsertArg(const CXXThisExpr*)
        +InsertArg(const CXXDeleteExpr*)
        +FormatCast()
    }
    
    class CoroutinesCodeGenerator {
        +InsertArg(const CoroutineBodyStmt*)
        +InsertCoroutine()
    }
    
    class CodeGeneratorVariant {
        -CodeGenerators cgs
        -GeneratorBase* cg
    }
    
    CodeGenerator <|-- CfrontCodeGenerator
    CodeGenerator <|-- CoroutinesCodeGenerator
    CodeGenerator <|-- LambdaCodeGenerator
    CodeGeneratorVariant o-- CodeGenerator
    CodeGeneratorVariant o-- CfrontCodeGenerator
    CodeGeneratorVariant o-- CoroutinesCodeGenerator
```

The `CodeGenerator` class handles most C++ constructs, while specialized generators handle specific features:

- **CfrontCodeGenerator**: Transforms C++ code to C-like code with explicit vtables
- **CoroutinesCodeGenerator**: Handles C++20 coroutines
- **LambdaCodeGenerator**: Specializes in lambda expressions

Sources: [CodeGenerator.h:86-461](), [CodeGenerator.cpp:120-136](), [CoroutinesCodeGenerator.cpp:34-62]()

### InsightsHelpers

The `InsightsHelpers` module provides utility functions for:

- Type manipulation and name resolution
- Scope handling
- Template parameter handling
- String operations

It includes classes like `ScopeHandler` which tracks the current scope during code generation.

Sources: [InsightsHelpers.h:18-446](), [InsightsHelpers.cpp:22-54]()

### OutputFormatHelper

`OutputFormatHelper` is responsible for:
- Code formatting and indentation
- Managing scopes (open/close)
- Handling parameter lists
- Managing output buffers

It ensures the transformed code is correctly formatted with proper indentation and spacing.

Sources: [OutputFormatHelper.h:24-250]()

## Processing Flow

The main processing flow in C++ Insights involves:

1. **Initialization**: Setting up the code generator with an output buffer
2. **AST Traversal**: Recursively visiting AST nodes
3. **Code Generation**: Transforming each node into explicit code
4. **Scope Management**: Tracking scopes for proper code structure
5. **Output Production**: Generating the final transformed code

```mermaid
flowchart TB
    subgraph "AST Traversal"
        direction TB
        Start["Start with TranslationUnitDecl"] --> TraverseDecl["Traverse Decl"]
        TraverseDecl --> |For each declaration| ProcessDecl["Process Declaration"]
        ProcessDecl --> |Call InsertArg| HandleDecl["Handle specific Decl type"]
        HandleDecl --> |If has body| TraverseBody["Traverse body"]
        TraverseBody --> |For each statement| ProcessStmt["Process Statement"]
        ProcessStmt --> |Call InsertArg| HandleStmt["Handle specific Stmt type"]
        HandleStmt --> |Recursive| ProcessChildNodes["Process child nodes"]
        ProcessChildNodes --> |Loop back| TraverseDecl
    end

    subgraph "Code Generation"
        direction TB
        CallInsertArg["Call InsertArg(node)"] --> Dispatch["Dispatch to specific handler"]
        Dispatch --> |Based on node type| SpecificHandler["Type-specific handler"]
        SpecificHandler --> FormatOutput["Format and add to output"]
        SpecificHandler --> |For complex nodes| ProcessChildren["Process child nodes"]
        ProcessChildren --> |Recursive| CallInsertArg
    end
```

Sources: [Insights.cpp:197-303](), [CodeGenerator.cpp:136-230]()

## Command Line Options

C++ Insights' behavior is configurable through command-line options, which are stored in the `InsightsOptions` structure. These options control which transformations are applied and how the output is presented.

Key options include:
- Standard transformations (show Lambda to closure conversion, etc.)
- Educational transformations (show coroutine transformation, etc.)
- Output formatting options

Sources: [Insights.h:19-23](), [Insights.cpp:33-46](), [Insights.cpp:67-76]()

## Handling Special C++ Features

C++ Insights provides specialized handlers for modern C++ features:

### Lambda Expressions

Lambdas are transformed into closure types with function call operators and captured variables as member variables.

Sources: [CodeGenerator.cpp:197-239](), [CodeGenerator.cpp:423-446]()

### Coroutines

Coroutines are transformed into state machines with explicit suspend/resume points.

Sources: [CoroutinesCodeGenerator.cpp:34-96](), [CoroutinesCodeGenerator.cpp:410-475]()

### Templates

Template instantiations are made explicit, showing the substituted types and values.

Sources: [CodeGenerator.cpp:427-446](), [InsightsHelpers.cpp:434-541]()

### Structured Bindings

Structured bindings are translated into explicitly named variables.

Sources: [CodeGenerator.cpp:136-161]()

## Extension Mechanism

C++ Insights can be extended to support new C++ features by:

1. Adding new derived classes from `CodeGenerator` for specialized handling
2. Implementing `InsertArg` methods for new AST node types
3. Registering new command-line options for controlling the new features

This modular design allows the system to evolve as the C++ language adds new features.

Sources: [CodeGenerator.h:205-210](), [Insights.cpp:67-76]()

## Conclusion

The core architecture of C++ Insights centers around the AST traversal and transformation process. The `CodeGenerator` hierarchy, along with helper components like `InsightsHelpers` and `OutputFormatHelper`, provides a flexible framework for transforming C++ code to make implicit operations explicit.

This architecture enables C++ Insights to demystify complex language features and serve as both an educational tool and a debugging aid for C++ developers.

---

