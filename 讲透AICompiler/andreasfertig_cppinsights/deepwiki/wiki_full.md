# Page: Introduction to C++ Insights

# Introduction to C++ Insights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [Insights.h](Insights.h)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [Readme_Windows.md](Readme_Windows.md)
- [TODO.md](TODO.md)
- [artwork/logo.png](artwork/logo.png)
- [docs/DoxygenLayout.xml](docs/DoxygenLayout.xml)
- [docs/Readme.md](docs/Readme.md)
- [docs/footer.html](docs/footer.html)
- [scripts/github-run-make-tidy.sh](scripts/github-run-make-tidy.sh)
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

</details>



C++ Insights is a powerful tool that transforms C++ source code to reveal compiler-generated code and implicit language mechanisms. It acts as a "compiler explorer," making hidden language behaviors visible to help developers understand what happens behind the scenes in modern C++.

This document provides an overview of C++ Insights' architecture, core components, and transformation pipeline. For detailed information about specific components like the template handling system, see [Feature Handlers](#4), or for build system details, see [Build System and CI/CD](#5).

## Purpose and Functionality

C++ Insights takes C++ source code as input and produces transformed code that explicitly shows constructs that are normally implicit in C++. This includes:

- Lambda expressions transformed to anonymous classes
- Automatic type deduction revealed with explicit types
- Template instantiations shown with concrete types
- Range-based for loops transformed to their equivalent iterator-based loops
- Structured bindings decomposed into their underlying variables
- Coroutines transformed into state machines
- And much more...

The tool helps C++ programmers better understand how the language works internally and can serve as a valuable educational resource for learning C++ semantics.

Sources: [Insights.cpp:170-329](), [CodeGenerator.cpp:28-92]()

## System Architecture

### High-Level System Overview

```mermaid
graph TD
    A["C++ Source Code"] -->|"Input to"| B["C++ Insights Tool"]
    B -->|"Transforms using"| C["Clang AST"]
    C -->|"Processed by"| D["Code Generator Variants"]
    
    D -->|"Standard mode"| E["Explicit C++ Code"]
    D -->|"Cfront mode"| F["C-like Code with Vtables"]
    
    subgraph "Core Components"
        G["CodeGenerator"]
        H["CfrontCodeGenerator"]
        I["InsightsHelpers"]
        J["ASTHelpers"]
        K["OutputFormatHelper"]
    end
    
    subgraph "Feature Handlers"
        L["TemplateHandler"]
        M["StructuredBindingsHandler"]
        N["CoroutinesCodeGenerator"]
        O["LambdaCodeGenerator"]
        P["LifetimeTracker"]
        Q["GlobalVariableHandler"]
    end
    
    D --- G
    D --- H
    G --- I
    H --- I
    G --- J
    H --- J
    G --- K
    H --- K
    
    G --> L
    G --> M
    G --> N
    G --> O
    G --> P
    G --> Q
```

This diagram shows the high-level architecture of C++ Insights. The tool takes C++ source code as input, uses Clang to parse it into an AST, and then processes this AST through different code generator variants to produce transformed code that makes implicit behavior explicit.

Sources: [Insights.cpp:213-215](), [Insights.cpp:227-256](), [CodeGenerator.h:86-92]()

### Transformation Pipeline

```mermaid
flowchart LR
    A["Input C++ Code"] -->|"Parsed by Clang"| B["AST"]
    B -->|"Traversed by"| C["C++ Insights"]
    
    C -->|"Configuration"| D["InsightsOptions"]
    
    C -->|"Processes"| E["CodeGenerator"]
    
    E -->|"Uses"| F["InsightsHelpers/OutputFormatHelper"]
    E -->|"Handles"| G["Feature-Specific Transforms"]
    
    G --> G1["Templates"]
    G --> G2["Lambdas"]
    G --> G3["Structured Bindings"]
    G --> G4["Coroutines"]
    G --> G5["Virtual Functions"]
    
    E --> H["Transformed Output"]
    
    subgraph "Testing System"
        Test["runTest.py"]
        CPP["*.cpp test files"]
        Expect["*.expect files"]
        Test -->|"Runs insights on"| CPP
        Test -->|"Compares with"| Expect
    end
```

This diagram illustrates the transformation pipeline. C++ code is parsed into an AST using Clang, which C++ Insights traverses to generate transformed code. The process is configured by `InsightsOptions` and uses various helpers for different language features. The testing system verifies transformations against expected outputs.

Sources: [Insights.cpp:197-256](), [CodeGenerator.cpp:43-92](), [CodeGenerator.h:86-92]()

## Core Components

### CodeGenerator

The heart of C++ Insights is the `CodeGenerator` class, which is responsible for traversing the Clang AST and generating the transformed code. It contains methods for handling various C++ constructs such as:

- Functions and methods
- Classes and structs
- Expressions and statements
- Templates
- Lambdas
- And many more

The `CodeGenerator` class uses a visitor pattern to traverse the AST and generate code for each node. It has specialized methods for handling different types of nodes, such as `InsertArg(const CXXMethodDecl* stmt)` for handling method declarations, or `InsertArg(const LambdaExpr* stmt)` for handling lambda expressions.

Sources: [CodeGenerator.h:86-461](), [CodeGenerator.cpp:86-107]()

### Specialized Code Generators

There are several specialized code generators that extend the base `CodeGenerator` class to handle specific language features:

- `CfrontCodeGenerator`: Transforms C++ code into C-like code with explicit vtable handling
- `CoroutinesCodeGenerator`: Transforms coroutines into state machines
- `LambdaCodeGenerator`: Handles lambda expressions
- `StructuredBindingsCodeGenerator`: Handles structured bindings

These specialized generators override methods from the base class to provide custom handling for their specific features.

```mermaid
classDiagram
    class CodeGenerator {
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Decl* stmt)
        +InsertArg(const Stmt* stmt)
        +InsertTemplateArgs(const T& t)
    }
    
    class CfrontCodeGenerator {
        +InsertArg(const CXXThisExpr*)
        +InsertArg(const CXXDeleteExpr*)
        +InsertCXXMethodDecl()
        +FormatCast()
        +VtableData()
    }
    
    class CoroutinesCodeGenerator {
        +InsertCoroutine()
        +InsertArg(const CoroutineBodyStmt*)
    }
    
    class LambdaCodeGenerator {
        +InsertArg(const CXXThisExpr*)
    }
    
    class StructuredBindingsCodeGenerator {
        +InsertArg(const DeclRefExpr*)
        +InsertArg(const BindingDecl*)
        +InsertDecompositionBindings()
    }
    
    class CodeGeneratorVariant {
        +CodeGenerators cgs
        +GeneratorBase* cg
        +Set()
    }
    
    CodeGenerator <|-- CfrontCodeGenerator
    CodeGenerator <|-- CoroutinesCodeGenerator
    CodeGenerator <|-- LambdaCodeGenerator
    CodeGenerator <|-- StructuredBindingsCodeGenerator
    
    CodeGeneratorVariant o-- CodeGenerator
    CodeGeneratorVariant o-- CfrontCodeGenerator
```

This diagram shows the inheritance hierarchy of code generators in C++ Insights. The base `CodeGenerator` class handles most C++ constructs, while specialized generators handle specific features.

Sources: [CodeGenerator.h:464-474](), [CodeGenerator.h:610-666](), [CodeGenerator.h:531-601](), [CodeGenerator.cpp:121-155]()

### Helper Classes

Several helper classes support the code generation process:

- `OutputFormatHelper`: Helps format the transformed code with proper indentation and style
- `InsightsHelpers`: Provides utility functions for naming, type handling, and scope management
- `LifetimeTracker`: Tracks object lifetimes for showing the lifetime of temporary objects

#### OutputFormatHelper

The `OutputFormatHelper` class is responsible for formatting the transformed code. It provides methods for:

- Appending text with proper indentation
- Opening and closing scopes (adding '{' and '}')
- Adding comments
- Managing indentation levels

This class ensures that the generated code is properly formatted and readable.

Sources: [OutputFormatHelper.h:27-252]()

#### InsightsHelpers

The `InsightsHelpers` namespace contains various utility functions that support the transformation process:

- Getting names for types, variables, and functions
- Handling templates and nested names
- Managing scope and namespace information
- Converting between different type representations

These functions help simplify the code generation process and ensure consistency in the transformed code.

Sources: [InsightsHelpers.h:27-448](), [InsightsHelpers.cpp:20-85]()

## Command-Line Options

C++ Insights supports various command-line options to control its behavior. The options are defined in `InsightsOptions.def` and can be used to:

- Show specific language features (e.g., `-show-template-instantiations`)
- Control the output format (e.g., `-show-all-casts`)
- Enable educational transformation modes (e.g., `-edu-show-coroutine-transformation`)
- And more...

The options are processed in `Insights.cpp` and stored in the global `gInsightsOptions` structure, which is accessible through the `GetInsightsOptions()` function.

| Option | Purpose |
|--------|---------|
| `-show-all` | Show all transformations |
| `-show-template-instantiations` | Show instantiated templates |
| `-show-lambdas` | Show lambdas as implementation classes |
| `-show-lifetime` | Show variable lifetimes |
| `-show-coroutine-transformation` | Show coroutine transformation |

Sources: [Insights.h:19-23](), [Insights.cpp:34-46](), [Insights.cpp:68-74]()

## Example Transformations

C++ Insights transforms various C++ constructs to reveal their underlying implementation. Here are a few examples:

### Lambda Expressions

Lambdas are transformed into anonymous classes with operator() and appropriate capture handling.

### Range-Based For Loops

Range-based for loops are transformed into their equivalent iterator-based for loops.

### Structured Bindings

Structured bindings are decomposed into their underlying variables with appropriate accessors.

### Coroutines

Coroutines are transformed into state machines with explicit suspend points and frame structures.

Sources: [CoroutinesCodeGenerator.cpp:410-467](), [CodeGenerator.cpp:323-380](), [CodeGenerator.cpp:141-155]()

## Integration with Clang

C++ Insights is built on top of Clang and uses Clang's libraries to parse and analyze C++ code. The main integration points are:

1. **Parsing**: Clang parses the input C++ code into an AST.
2. **AST Traversal**: C++ Insights traverses the AST using the visitor pattern.
3. **Source Management**: Clang's `SourceManager` is used to track source locations.
4. **Type System**: Clang's type system is used to understand and manipulate C++ types.

The integration with Clang allows C++ Insights to leverage Clang's sophisticated parsing and analysis capabilities while focusing on the transformation and visualization aspects.

Sources: [Insights.cpp:326-329](), [CodeGenerator.cpp:43-92]()

## Conclusion

C++ Insights is a powerful tool for understanding the hidden mechanisms of C++. By transforming implicit language constructs into explicit code, it helps developers understand how the compiler processes their code and what happens behind the scenes in complex C++ features.

The tool's architecture is centered around the `CodeGenerator` class, which traverses the Clang AST and generates transformed code. Specialized code generators handle specific language features, and helper classes support the transformation process.

To learn more about specific components of C++ Insights, check out the other pages in this wiki, such as [CodeGenerator](#2.1), [Feature Handlers](#4), or [Build System and CI/CD](#5).

---

# Page: Core Architecture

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

# Page: CodeGenerator

# CodeGenerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CodeGeneratorTypes.h](CodeGeneratorTypes.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [tests/EduCoroutineFunctionTemplateTest.cpp](tests/EduCoroutineFunctionTemplateTest.cpp)
- [tests/EduCoroutineFunctionTemplateTest.expect](tests/EduCoroutineFunctionTemplateTest.expect)
- [tests/PlacemenNew2Test.cpp](tests/PlacemenNew2Test.cpp)
- [tests/PlacemenNew2Test.expect](tests/PlacemenNew2Test.expect)
- [tests/PlacemenNewTest.cpp](tests/PlacemenNewTest.cpp)
- [tests/PlacemenNewTest.expect](tests/PlacemenNewTest.expect)
- [tests/p0960Test.cpp](tests/p0960Test.cpp)
- [tests/p0960Test.expect](tests/p0960Test.expect)

</details>



The CodeGenerator class is the central component of C++ Insights responsible for traversing the Clang Abstract Syntax Tree (AST) and transforming it into readable C++ code that makes implicit compiler behavior explicit. It serves as the transformation engine that converts internal compiler representations into human-readable output.

For information about specialized code generators like CoroutinesCodeGenerator, see [Code Generator Variants](#3).

## Architecture Overview

The CodeGenerator implements a visitor pattern approach to traverse the Clang AST, with specialized overloads for each type of AST node it encounters. It maintains state during traversal and uses an OutputFormatHelper to format and generate the transformed code.

### Class Hierarchy

```mermaid
classDiagram
    class CodeGenerator {
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Decl* stmt)
        +InsertArg(const Stmt* stmt)
        +InsertTemplateArgs(const T& t)
        #LambdaStackType mLambdaStack
        #LifetimeTracker mLifeTimeTracker
        #FormatCast()
    }
    
    class LambdaCodeGenerator {
        +InsertArg(const CXXThisExpr*)
        +mCapturedThisAsCopy
    }
    
    class CoroutinesCodeGenerator {
        +InsertCoroutine()
        +InsertArg(const CoroutineBodyStmt*)
        -mState
        -mFrameName
    }
    
    class CfrontCodeGenerator {
        +InsertArg(const CXXThisExpr*)
        +InsertArg(const CXXDeleteExpr*)
        +FormatCast()
        +VtableData()
    }
    
    class CodeGeneratorVariant {
        +CodeGenerators cgs
        +GeneratorBase* cg
        +operator->()
    }
    
    CodeGenerator <|-- LambdaCodeGenerator
    CodeGenerator <|-- CoroutinesCodeGenerator
    CodeGenerator <|-- CfrontCodeGenerator
    
    CodeGeneratorVariant o-- CodeGenerator
    CodeGeneratorVariant o-- CfrontCodeGenerator
```

Sources: [CodeGenerator.h:90-461](), [CodeGenerator.h:464-473](), [CodeGenerator.h:531-598](), [CodeGenerator.h:611-667]()

## Core Components

The CodeGenerator class consists of several key components:

1. **OutputFormatHelper (mOutputFormatHelper)**: Responsible for code formatting and output generation
2. **LambdaStack (mLambdaStack)**: Tracks nested lambda expressions during AST traversal
3. **LifetimeTracker (mLifeTimeTracker)**: Manages object lifetimes for showing construction/destruction
4. **InsertArg Methods**: Numerous overloaded methods that handle different AST node types
5. **Helper Methods**: Various utilities for formatting specific C++ constructs

```mermaid
flowchart TD
    subgraph "CodeGenerator"
        A["mOutputFormatHelper"] --> B["Formatted Code Output"]
        C["mLambdaStack"] --> D["Lambda Expression Management"]
        E["mLifeTimeTracker"] --> F["Object Lifetime Management"]
        G["InsertArg Methods"] --> A
        H["Helper Methods"] --> A
    end
```

Sources: [CodeGenerator.h:93-104](), [CodeGenerator.h:429-430]()

## AST Traversal Process

The CodeGenerator traverses the Clang AST using a combination of generic and specialized `InsertArg` methods:

```mermaid
flowchart TD
    A["AST Node"] --> B{"Node Type?"}
    B -->|"Generic Decl"| C["InsertArg(const Decl*)"]
    B -->|"Generic Stmt"| D["InsertArg(const Stmt*)"]
    
    C --> E{"Concrete Decl Type"}
    E -->|"VarDecl"| F["InsertArg(const VarDecl*)"]
    E -->|"FunctionDecl"| G["InsertArg(const FunctionDecl*)"]
    E -->|"CXXRecordDecl"| H["InsertArg(const CXXRecordDecl*)"]
    
    D --> I{"Concrete Stmt Type"}
    I -->|"BinaryOperator"| J["InsertArg(const BinaryOperator*)"]
    I -->|"LambdaExpr"| K["InsertArg(const LambdaExpr*)"]
    I -->|"ReturnStmt"| L["InsertArg(const ReturnStmt*)"]
    
    F --> M["OutputFormatHelper"]
    G --> M
    H --> M
    J --> M
    K --> M
    L --> M
```

Sources: [CodeGenerator.h:214-215](), [CodeGenerator.cpp:309-370](), [CodeGenerator.cpp:371-469](), [CodeGenerator.cpp:789-822]()

## Key Method Families

The CodeGenerator class contains several important method families:

### 1. InsertArg Methods

These overloaded methods handle different types of AST nodes and are responsible for transforming them into human-readable code.

```
InsertArg(const Decl* stmt)
InsertArg(const Stmt* stmt)
InsertArg(const VarDecl* stmt)
InsertArg(const FunctionDecl* stmt)
InsertArg(const LambdaExpr* stmt)
... (many more overloads)
```

Sources: [CodeGenerator.h:207-215](), [CodeGeneratorTypes.h:24-139]()

### 2. Template Handling

Methods for handling template-related code generation:

```
InsertTemplateArgs(const T& t)
InsertTemplateArg(const TemplateArgument& arg)
InsertTemplateParameters(const TemplateParameterList& list)
```

Sources: [CodeGenerator.h:217-267](), [CodeGenerator.h:273-277]()

### 3. Formatting Helpers

Methods that assist with code formatting:

```
WrapInParens(void_func_ref lambda)
WrapInCurlys(void_func_ref lambda)
FormatCast(const std::string_view castName, const QualType& CastDestType)
```

Sources: [CodeGenerator.h:387-397](), [CodeGenerator.h:306-308]()

## Special Feature Handling

### Lambda Expression Handling

One of the most complex parts of CodeGenerator is handling lambda expressions, which involves:

1. Creating a `LambdaScopeHandler` to manage the lambda's scope
2. Pushing the lambda onto the lambda stack
3. Generating a class representation of the lambda
4. Processing lambda captures and body
5. Positioning the lambda code correctly in the output

```mermaid
flowchart TD
    A["Lambda Expression"] --> B["LambdaScopeHandler"]
    B --> C["Push to Lambda Stack"]
    C --> D["HandleLambdaExpr"]
    D --> E["Generate Lambda Class"]
    E --> F["Process Captures"]
    F --> G["Process Lambda Body"]
    G --> H["Pop from Lambda Stack"]
    H --> I["Insert at Correct Position"]
```

Sources: [CodeGenerator.h:407-421](), [CodeGenerator.cpp:241-278](), [CodeGenerator.cpp:423-446]()

### Cross-Component Interaction

The CodeGenerator interacts with several other components in the C++ Insights system:

```mermaid
flowchart LR
    A["CodeGenerator"] --> B["InsightsHelpers"]
    A --> C["OutputFormatHelper"]
    D["CppInsightASTConsumer"] --> A
    A --> E["CodeGeneratorVariant"]
    A --> F["Clang AST"]
```

Sources: [CodeGenerator.cpp:11-25](), [Insights.cpp:213-215]()

## Usage Pattern

The typical usage pattern of CodeGenerator is:

1. Create an OutputFormatHelper instance
2. Create a CodeGenerator (or CodeGeneratorVariant) with the OutputFormatHelper
3. Call InsertArg with AST nodes to generate code
4. Retrieve the formatted output from the OutputFormatHelper

```cpp
OutputFormatHelper outputFormatHelper{};
CodeGeneratorVariant codeGenerator{outputFormatHelper};
codeGenerator->InsertArg(astNode);
std::string result = outputFormatHelper.GetString();
```

Sources: [Insights.cpp:213-215](), [Insights.cpp:255-256]()

## Implementation Challenges

The CodeGenerator faces several implementation challenges:

1. **Complex AST Traversal**: Handling nested and interdependent AST nodes correctly
2. **Lambda Scope Management**: Ensuring lambda expressions are placed correctly in the output
3. **Template Instantiation**: Showing explicit template instantiations
4. **Maintaining Readability**: Formatting the output code to be readable and educational
5. **Type System Complexity**: Handling C++'s complex type system and implicit conversions

Sources: [CodeGenerator.cpp:241-278](), [CodeGenerator.cpp:414-446](), [CodeGenerator.cpp:788-822]()

## Summary

The CodeGenerator class is the backbone of C++ Insights, responsible for transforming Clang's AST into educational, human-readable C++ code. Through its extensive set of specialized methods and support classes, it handles a wide range of C++ language features, making implicit compiler behavior explicit for users to understand.

---

# Page: InsightsHelpers

# InsightsHelpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ASTHelpers.cpp](ASTHelpers.cpp)
- [ASTHelpers.h](ASTHelpers.h)
- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStaticStrings.h](InsightsStaticStrings.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [tests/EduCoroutineFunctionTemplateTest.cpp](tests/EduCoroutineFunctionTemplateTest.cpp)
- [tests/EduCoroutineFunctionTemplateTest.expect](tests/EduCoroutineFunctionTemplateTest.expect)
- [tests/Issue369.expect](tests/Issue369.expect)
- [tests/Issue369_1.expect](tests/Issue369_1.expect)
- [tests/Issue369_2.expect](tests/Issue369_2.expect)
- [tests/Issue507.cpp](tests/Issue507.cpp)
- [tests/Issue507.expect](tests/Issue507.expect)
- [tests/p1938.cpp](tests/p1938.cpp)
- [tests/p1938.expect](tests/p1938.expect)
- [tests/p2573Test.cpp](tests/p2573Test.cpp)
- [tests/p2573Test.expect](tests/p2573Test.expect)

</details>



The InsightsHelpers system is a collection of utility functions and classes that support the core transformation process of C++ Insights. It provides fundamental functionality for dealing with C++ AST (Abstract Syntax Tree) elements, type manipulation, name management, and scope tracking. These utilities are used extensively by the [CodeGenerator](#2.1) and other components to handle code transformation tasks.

## Purpose and Scope

The primary purpose of InsightsHelpers is to abstract common operations needed for code transformation, making the main code generator more focused on transformation logic rather than utility functions. InsightsHelpers provides:

1. Scope management (tracking and manipulating namespaces and class scopes)
2. Name handling (resolving qualified names, name formatting)
3. Type manipulation (type printing, type desugarization)
4. String utilities (specialized for code generation)
5. Helper classes for common AST transformation operations

For output formatting and generation, see [Output Formatting](#2.3).

## System Architecture

### Component Relationships

```mermaid
graph TD
    CodeGen["CodeGenerator"]
    CfrontGen["CfrontCodeGenerator"]
    OutputFH["OutputFormatHelper"]
    
    subgraph "InsightsHelpers"
        ScopeH["ScopeHandler"]
        NameH["Name Utilities"]
        TypeH["Type Utilities"]
        StringH["String Utilities"]
        SimplePrinter["SimpleTypePrinter"]
        VisitorH["Visitor Helpers"]
    end
    
    CodeGen -->|uses| ScopeH
    CodeGen -->|uses| NameH
    CodeGen -->|uses| TypeH
    CodeGen -->|uses| StringH
    
    CfrontGen -->|uses| ScopeH
    CfrontGen -->|uses| NameH
    CfrontGen -->|uses| TypeH
    
    OutputFH -->|used by| StringH
    
    ScopeH -->|manipulates| NameH
    TypeH -->|uses| SimplePrinter
    TypeH -->|uses| VisitorH
```

Sources: [InsightsHelpers.h:26-447](), [InsightsHelpers.cpp:20-849](), [CodeGenerator.cpp:20-91]()

### Key Classes and Functions

```mermaid
classDiagram
    class ScopeHandler {
        +mScope: string
        +ScopeHandler(Decl*)
        +~ScopeHandler()
        +RemoveCurrentScope(string): string
    }

    class SimpleTypePrinter {
        -mType: QualType
        -mPrintingPolicy: CppInsightsPrintingPolicy
        -mData: OutputFormatHelper
        +SimpleTypePrinter(QualType, CppInsightsPrintingPolicy)
        +GetString(): string&
        +GetTypeString(): bool
        -HandleType(Type*): bool
    }

    class StringStream {
        +Print(TemplateArgument&)
        +Print(TemplateSpecializationType&)
        +Print(TypeConstraint&)
    }

    class P0315Visitor {
        +Visit(Stmt*)
        +VisitLambdaExpr(LambdaExpr*)
    }

    P0315Visitor ..> SimpleTypePrinter: supports

    class FinalAction~T~ {
        -mAction: T
        +FinalAction(T&&)
        +~FinalAction()
    }

    class BackupAndRestore~T,U~ {
        -mValue: T&
        -mBackup: T
        +BackupAndRestore(T&, U&&)
        +~BackupAndRestore()
    }

    class MyOptional~T~ {
        +and_then(func): MyOptional~Return~
        +and_not(func): MyOptional~Return~
    }
```

Sources: [InsightsHelpers.h:231-445](), [InsightsHelpers.cpp:87-398](), [CodeGenerator.cpp:241-257]()

## Scope Handling

C++ Insights needs to track the current scope (namespace, class, etc.) to properly generate code. The `ScopeHandler` class manages this responsibility.

### ScopeHandler

`ScopeHandler` works by maintaining a global stack of scopes. When a new scope is entered (like a namespace or class), a `ScopeHandler` instance is created that adds the scope to the stack. When the handler goes out of scope, the scope is removed from the stack.

```mermaid
sequenceDiagram
    participant CodeGen as "CodeGenerator"
    participant ScopeH as "ScopeHandler"
    participant ScopeStack as "Global Scope Stack"
    
    CodeGen->>ScopeH: "Create ScopeHandler(decl)"
    ScopeH->>ScopeH: "Extract scope name from decl"
    ScopeH->>ScopeStack: "Push scope"
    Note over ScopeH,ScopeStack: "Scope is now active"
    
    CodeGen->>ScopeH: "RemoveCurrentScope(name)"
    ScopeH->>ScopeStack: "Check current scope"
    ScopeH-->>CodeGen: "Return name without scope prefix"
    
    Note over ScopeH: "ScopeHandler destructor called"
    ScopeH->>ScopeStack: "Pop scope"
    Note over ScopeH,ScopeStack: "Scope is removed"
```

Sources: [InsightsHelpers.h:246-284](), [InsightsHelpers.cpp:22-84]()

The `ScopeHandler` provides a key method:

- `RemoveCurrentScope(string name)`: Removes the current scope prefix from a fully qualified name, which is essential for generating readable code by avoiding redundant scope qualifiers.

A convenience macro `SCOPE_HELPER` is provided to simplify using `ScopeHandler`:

```cpp
// Creates a ScopeHandler for the current declaration and automatically
// cleans up when scope is exited
#define SCOPE_HELPER(d) ScopeHandler _scopeHandler{d}
```

Sources: [InsightsHelpers.h:288-293]()

## Name Management

InsightsHelpers provides various functions for retrieving and manipulating names from AST entities. These functions handle different entity types and special cases.

### Key Name Functions

| Function | Purpose |
|----------|---------|
| `GetName(QualType, Unqualified)` | Gets a string representation of a type |
| `GetName(NamedDecl, QualifiedName)` | Gets the name of a declaration with optional qualification |
| `GetPlainName(DeclRefExpr)` | Gets a simple name from an expression |
| `GetLambdaName(CXXRecordDecl)` | Creates a unique name for a lambda |
| `GetNestedName(NestedNameSpecifier)` | Gets a string representation of a nested name |
| `GetDeclContext(DeclContext)` | Gets the context of a declaration as a string |

Sources: [InsightsHelpers.h:106-175](), [InsightsHelpers.cpp:87-105](), [InsightsHelpers.cpp:201-211](), [InsightsHelpers.cpp:271-275]()

### Name Generation for Special Cases

InsightsHelpers also provides functions to generate names for various compiler-generated constructs:

```mermaid
graph TD
    AST[AST Entity] --> |Lambda| LambdaName["GetLambdaName()"]
    AST --> |Anonymous Struct/Union| AnonName["GetAnonymStructOrUnionName()"]
    AST --> |Return Type| RetName["BuildRetTypeName()"]
    AST --> |Temporary Object| TempName["GetTemporaryName()"]
    AST --> |Line/Column Based| LineColName["MakeLineColumnName()"]
    
    LambdaName --> Generated["Generated Unique Name"]
    AnonName --> Generated
    RetName --> Generated
    TempName --> Generated
    LineColName --> Generated
```

Sources: [InsightsHelpers.cpp:255-289](), [InsightsHelpers.h:126-136]()

## Type Handling

InsightsHelpers provides robust type manipulation functionality, which is crucial for properly transforming C++ code.

### Type Utilities

Key type-related functions include:

- `GetDesugarType(QualType)`: Removes sugar from types (like `auto`, `decltype`)
- `GetTypeNameAsParameter(QualType, string_view, Unqualified)`: Formats type for parameter declarations
- `GetName(QualType)`: Gets a string representation of a type
- `GetUnqualifiedScopelessName(Type)`: Gets name without qualifiers or scope

Sources: [InsightsHelpers.h:162-178](), [InsightsHelpers.cpp:292-309]()

### SimpleTypePrinter

`SimpleTypePrinter` is a specialized class that handles printing types in a human-readable format. It handles many complex type cases:

1. Template types
2. Pointer and reference types
3. Function types
4. Member pointer types
5. Array types
6. Lambda types
7. Template specializations

This class provides a more controlled alternative to Clang's built-in type printing functionality, particularly for cases where Clang's printer doesn't match C++ Insights' needs.

```mermaid
graph TD
    QT["QualType"] --> |Passed to| STP["SimpleTypePrinter"]
    
    subgraph "SimpleTypePrinter Methods"
        Handle["HandleType()"] --> HandlePtr["HandleType(PointerType*)"]
        Handle --> HandleRef["HandleType(ReferenceType*)"]
        Handle --> HandleTmpl["HandleType(TemplateType*)"]
        Handle --> HandleArray["HandleType(ArrayType*)"]
        Handle --> HandleRec["HandleType(RecordType*)"]
    end
    
    STP --> |If success| FormattedType["Formatted Type String"]
    STP --> |If failure| FallbackType["Use Default Type String"]
```

Sources: [InsightsHelpers.cpp:430-848]()

## String Utilities

InsightsHelpers includes several string manipulation utilities essential for code generation.

### Key String Functions

| Function | Purpose |
|----------|---------|
| `ReplaceAll(string&, string_view, string_view)` | Replace all occurrences of a substring |
| `InsertBefore(string&, string_view, string_view)` | Insert text before a substring |
| `Contains(string_view, string_view)` | Check if a string contains a substring |
| `StrCat(...)` | Concatenate multiple strings with type conversion |

Sources: [InsightsHelpers.h:58-74](), [InsightsHelpers.cpp:149-252](), [InsightsStrCat.h:120-126]()

### StringStream

The `StringStream` class extends `llvm::raw_string_ostream` with additional functionality for printing specific AST entities:

```cpp
class StringStream : public ::llvm::raw_string_ostream
{
    // ...
    void Print(const TemplateArgument&);
    void Print(const TemplateSpecializationType&);
    void Print(const TypeConstraint&);
    void Print(const StringLiteral&);
    // ...
};
```

Sources: [InsightsHelpers.h:297-314]()

## Helper Classes and Utilities

InsightsHelpers includes several utility classes that make AST manipulation easier and safer.

### FinalAction

`FinalAction` is a RAII-style utility that executes an action when it goes out of scope:

```cpp
template<typename T>
class FinalAction
{
public:
    explicit FinalAction(T&& action) : mAction{std::forward<T>(action)} {}
    ~FinalAction() { mAction(); }
private:
    T mAction;
};
```

This is useful for ensuring cleanup code is executed even if exceptions are thrown.

Sources: [InsightsHelpers.h:317-331]()

### BackupAndRestore

`BackupAndRestore` is a utility that temporarily changes a value and restores it when the scope ends:

```cpp
template<typename T, typename U>
struct BackupAndRestore
{
    T& mValue;
    T  mBackup{};

    BackupAndRestore(T& value, U&& newVal)
    : mValue(value), mBackup{mValue}
    {
        mValue = std::forward<U>(newVal);
    }

    ~BackupAndRestore() { mValue = mBackup; }
};
```

This pattern is used throughout the codebase to modify state temporarily.

Sources: [InsightsHelpers.h:382-396]()

### MyOptional

`MyOptional` extends `std::optional` with monadic operations:

```cpp
template<class T>
class MyOptional : public std::optional<T>
{
    // ...
    template<class Return>
    MyOptional<Return> and_then(std::function<MyOptional<Return>(T)> func);

    template<class Return>
    MyOptional<Return> and_not(std::function<MyOptional<Return>(T)> func);
    // ...
};
```

This enables functional-style chaining of optional operations, making code more readable and reducing error handling boilerplate.

Sources: [InsightsHelpers.h:399-446]()

## Integration with AST Transformation

A key role of InsightsHelpers is supporting the transformation of C++ AST nodes into readable code. It provides the utilities needed by CodeGenerator to handle complex AST structures.

```mermaid
graph LR
    subgraph "Transformation Pipeline"
        AST["C++ AST Node"] --> CG["CodeGenerator"]
        CG --> Output["Transformed Code"]
    end
    
    subgraph "InsightsHelpers Services"
        SH["ScopeHandler"] --> |Manages Scope| CG
        TypeU["Type Utilities"] --> |Type Formatting| CG
        NameU["Name Utilities"] --> |Name Resolution| CG
        StringU["String Utilities"] --> |Text Manipulation| CG
    end
```

Sources: [CodeGenerator.cpp:45-83](), [InsightsHelpers.cpp:320-384]()

## Examples of Usage

### Scope Management Example

When processing a class member, ScopeHandler is used to avoid redundant qualification:

```cpp
// Without ScopeHandler
void MyNamespace::MyClass::myMethod() { ... }

// Inside MyNamespace::MyClass context with ScopeHandler
void myMethod() { ... }
```

### Type Printing Example

SimpleTypePrinter handles complex template types more cleanly than Clang's default printer:

```cpp
// Default Clang output
std::__1::vector<std::__1::basic_string<char>> 

// SimpleTypePrinter output
std::vector<std::string>
```

### Lambda Naming

InsightsHelpers generates readable names for lambdas based on their source location:

```cpp
// Original code with lambda
auto lambda = [](int x) { return x*2; };

// Transformed code with named lambda class
class __lambda_10_16 {
public:
  inline int operator()(int x) const { return x*2; }
};
```

Sources: [InsightsHelpers.cpp:271-275](), [CodeGenerator.cpp:237-238]()

---

# Page: Output Formatting

# Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.cpp](OutputFormatHelper.cpp)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [tests/EduCoroutineFunctionTemplateTest.cpp](tests/EduCoroutineFunctionTemplateTest.cpp)
- [tests/EduCoroutineFunctionTemplateTest.expect](tests/EduCoroutineFunctionTemplateTest.expect)
- [tests/usingConstructor2Test.cpp](tests/usingConstructor2Test.cpp)
- [tests/usingConstructor2Test.expect](tests/usingConstructor2Test.expect)

</details>



## Purpose and Scope

This page documents the output formatting system of C++ Insights, which is responsible for generating properly formatted, readable C++ code from the transformed AST (Abstract Syntax Tree). The output formatting system handles indentation, whitespace, line breaks, and other formatting concerns to ensure that the generated code is consistent and readable.

The formatting system serves as the final layer in the transformation pipeline, taking the processed code elements from code generators and creating well-structured textual output. It is not concerned with the semantics of the transformations, but rather with their presentation.

## Output Formatting System Architecture

```mermaid
classDiagram
    class OutputFormatHelper {
        -string mOutput
        -unsigned mDefaultIndent
        +Append()
        +AppendNewLine()
        +OpenScope()
        +CloseScope()
        +SetIndent()
        +CurrentPos()
    }
    
    class CodeGenerator {
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg()
    }
    
    class CfrontCodeGenerator {
    }
    
    class CoroutinesCodeGenerator {
    }
    
    class InsightsStrCat {
        +StrCat()
        +Normalize()
    }
    
    CodeGenerator --> OutputFormatHelper : uses
    CfrontCodeGenerator --|> CodeGenerator
    CoroutinesCodeGenerator --|> CodeGenerator
    CodeGenerator --> InsightsStrCat : uses
```

Sources: [CodeGenerator.h:104-104](), [OutputFormatHelper.h:27-250](), [InsightsStrCat.h:120-126]()

## OutputFormatHelper Class

The `OutputFormatHelper` class is the core of the output formatting system. It provides methods for building up formatted C++ code as a string, managing indentation levels, and handling code blocks.

### Key Properties

- `mOutput`: The internal string buffer that stores the generated code
- `mDefaultIndent`: The current indentation level
- `SCOPE_INDENT`: A constant defining the indentation step (2 spaces)

### Key Methods

```mermaid
flowchart TB
    A["OutputFormatHelper"] --> B["Append()"]
    A --> C["AppendNewLine()"]
    A --> D["OpenScope()"]
    A --> E["CloseScope()"]
    A --> F["SetIndent()"]
    A --> G["Indent()"]
    A --> H["NewLine()"]
    A --> I["AppendParameterList()"]
    A --> J["ForEachArg()"]
    A --> K["AppendSemiNewLine()"]
    A --> L["CurrentPos()"]
    A --> M["InsertAt()"]
```

Sources: [OutputFormatHelper.h:80-216](), [OutputFormatHelper.cpp:18-86]()

### Appending Content

The `Append` methods are the primary way to add content to the output buffer:

- `Append(char)`: Append a single character
- `Append(string_view)`: Append a string view
- `Append(args...)`: Append a variable number of arguments using `StrCat`
- `AppendNewLine(...)`: Append content followed by a newline and proper indentation

Example from the codebase:
```
mOutputFormatHelper.Append(kwCppCommentStartSpace);
```

Sources: [OutputFormatHelper.h:84-91](), [CodeGenerator.cpp:176-176]()

### Scope Management

The `OutputFormatHelper` provides methods to handle code scopes with appropriate indentation:

- `OpenScope()`: Opens a new scope with '{', increases indentation, and adds a newline
- `CloseScope()`: Decreases indentation, adds a newline if needed, and closes the scope with '}'
- `CloseScopeWithSemi()`: Same as `CloseScope()` but adds a semicolon after the closing brace

The scope management automatically handles the indentation level changes when entering or exiting a scope.

Sources: [OutputFormatHelper.h:161-179](), [OutputFormatHelper.cpp:58-86]()

### Indentation Management

Indentation is managed through several methods:

- `SetIndent(unsigned)`: Sets the indentation level
- `IncreaseIndent()`: Increases the indentation by `SCOPE_INDENT`
- `DecreaseIndent()`: Decreases the indentation by `SCOPE_INDENT`
- `Indent(unsigned)`: Internal method to add spaces for indentation

Sources: [OutputFormatHelper.h:47-71](), [OutputFormatHelper.cpp:18-21]()

## Formatting Process

```mermaid
sequenceDiagram
    participant CG as "CodeGenerator"
    participant OFH as "OutputFormatHelper"
    participant SC as "InsightsStrCat"
    
    CG->>OFH: InsertArg(stmt)
    OFH->>OFH: Append(...)
    OFH->>SC: StrCat(args...)
    SC-->>OFH: formatted string
    OFH->>OFH: Manage indentation
    OFH->>OFH: Update internal buffer
    CG->>OFH: OpenScope()
    OFH->>OFH: Append('{')<br>IncreaseIndent()<br>NewLine()
    CG->>OFH: CloseScope()
    OFH->>OFH: NewLine()<br>RemoveIndent()<br>Append('}')<br>DecreaseIndent()
```

Sources: [CodeGenerator.cpp:400-402](), [OutputFormatHelper.h:161-179](), [OutputFormatHelper.cpp:58-86]()

## Special Formatting Features

### Parameter List Formatting

The `AppendParameterList` method handles formatting of function parameters:

```mermaid
flowchart LR
    A["AppendParameterList"] --> B["ForEachArg"]
    B --> C["GetName"]
    B --> D["GetType"]
    B --> E["GetTypeNameAsParameter"]
    B --> F["InsertAttributes"]
    B --> G["Append"]
```

This method takes care of correct parameter list formatting, including comma placement, parameter names and types, and handling of template parameters.

Sources: [OutputFormatHelper.h:146-148](), [OutputFormatHelper.cpp:24-55]()

### String Concatenation with StrCat

The `StrCat` function from `InsightsStrCat.h` provides a type-safe way to concatenate multiple arguments into a string:

```mermaid
flowchart TD
    A["StrCat(args...)"] --> B["std::string ret"]
    B --> C["details::StrCat(ret, args...)"]
    C --> D["Normalize(arg1)"]
    C --> E["Normalize(arg2)"]
    C --> F["..."]
    D --> G["ret += normalized arg1"]
    E --> H["ret += normalized arg2"]
    F --> I["ret += normalized argN"]
    G --> J["return ret"]
    H --> J
    I --> J
```

The `Normalize` function handles different types appropriately for string concatenation, including integral types, floating-point types, and string types.

Sources: [InsightsStrCat.h:120-126](), [InsightsStrCat.h:84-109]()

## Integration with Code Generators

The primary interface between `CodeGenerator` and `OutputFormatHelper` is through the `mOutputFormatHelper` reference member:

```mermaid
flowchart TD
    A["CodeGenerator"] --> B["OutputFormatHelper& mOutputFormatHelper"]
    A --> C["InsertArg(const Stmt*)"]
    A --> D["InsertArg(const Decl*)"]
    A --> E["InsertTemplateArgs()"]
    C --> F["mOutputFormatHelper.Append()"]
    D --> F
    E --> F
    A --> G["WrapInParens()"]
    A --> H["WrapInCurlys()"]
    G --> I["mOutputFormatHelper.Append('(')"]
    G --> J["lambda()"]
    G --> K["mOutputFormatHelper.Append(')')"]
    H --> L["mOutputFormatHelper.Append('{')"]
    H --> J
    H --> M["mOutputFormatHelper.Append('}')"]
```

Different types of code generators (standard, cfront, coroutines) all use the common `OutputFormatHelper` facilities but may implement specific formatting methods tailored to their output needs.

Sources: [CodeGenerator.h:104-104](), [CodeGenerator.cpp:387-401]()

## Format Helpers for Specific Cases

### Whitespace Management

The `OutputFormatHelper` provides methods to handle whitespace precisely:

- `AppendComma(OnceFalse& needsComma)`: Adds a comma and space if needed
- `AppendSemiNewLine()`: Adds a semicolon and newline
- `RemoveIndent()`: Removes excessive indentation before closing braces

Sources: [OutputFormatHelper.h:182-207](), [OutputFormatHelper.cpp:72-86]()

### Position Tracking and Insertion

The `OutputFormatHelper` provides methods to track and manipulate positions in the generated code:

- `CurrentPos()`: Returns the current position in the output buffer
- `InsertAt(size_t, string_view)`: Inserts content at a specific position

These methods are particularly useful for handling complex transformations where code needs to be inserted at earlier positions in the output.

```
mOutputFormatHelper.InsertAt(mCurrentVarDeclPos, mLambdaOutputFormatHelper);
```

Sources: [OutputFormatHelper.h:42-45](), [CodeGenerator.cpp:135-135]()

### Debugging and Comments

For adding comments and debug information:

- `AppendComment(string_view)`: Adds a comment with proper delimiters
- `AppendCommentNewLine(string_view)`: Adds a comment followed by a newline

```
mOutputFormatHelper.AppendCommentNewLine("Allocate the frame including the promise");
```

Sources: [OutputFormatHelper.h:118-138](), [CoroutinesCodeGenerator.cpp:472-472]()

## Error Handling and Debugging

The output formatting system also provides capabilities for formatting error messages and debugging information:

```mermaid
flowchart TD
    A["DPrint.h"] --> B["DPrint()"]
    A --> C["Error()"]
    A --> D["ToDo()"]
    B --> E["details::FPrintf()"]
    C --> E
    D --> F["outputFormatHelper.Append()"]
```

The `ToDo` function is particularly useful for generating comments in the output code about unsupported features:

```
outputFormatHelper.Append("/* INSIGHTS-TODO: ", fileName, ":", loc.line(), " stmt: ", name, " */");
```

Sources: [DPrint.h:71-135](), [DPrint.cpp:30-30]()

## Example Output

The output formatting system is capable of generating well-formatted code with proper indentation, whitespace, and structure. For example, it can transform coroutine functions into their equivalent state machine implementation:

```
// Original code
template<typename T, typename U, typename V, auto>
generator<T> fun() {
  co_return 2;
}

// Transformed and formatted output
template<>
generator<int> fun<int, char, unsigned int, 3.1400000000000001>()
{
  /* Allocate the frame including the promise */
  /* Note: The actual parameter new is __builtin_coro_size */
  __fun_int_char_unsignedint_3_1400000000000001Frame * __f = reinterpret_cast<__fun_int_char_unsignedint_3_1400000000000001Frame *>(operator new(sizeof(__fun_int_char_unsignedint_3_1400000000000001Frame)));
  __f->__suspend_index = 0;
  __f->__initial_await_suspend_called = false;
  
  /* Construct the promise. */
  new (&__f->__promise)std::__coroutine_traits_sfinae<generator<int> >::promise_type{};
  
  // ... additional code ...
  
  return __f->__promise.get_return_object();
}
```

Sources: [tests/EduCoroutineFunctionTemplateTest.cpp:42-45](), [tests/EduCoroutineFunctionTemplateTest.expect:162-190]()

---

# Page: Code Generator Variants

# Code Generator Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CfrontCodeGenerator.cpp](CfrontCodeGenerator.cpp)
- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CodeGeneratorTypes.h](CodeGeneratorTypes.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [tests/EduCfrontTest5.expect](tests/EduCfrontTest5.expect)
- [tests/EduCfrontTest7.expect](tests/EduCfrontTest7.expect)
- [tests/EduCfrontVtable2Test.expect](tests/EduCfrontVtable2Test.expect)
- [tests/EduCfrontVtable3Test.expect](tests/EduCfrontVtable3Test.expect)
- [tests/EduCfrontVtable4Test.expect](tests/EduCfrontVtable4Test.expect)
- [tests/EduCfrontVtable5Test.expect](tests/EduCfrontVtable5Test.expect)
- [tests/EduCfrontVtable6Test.expect](tests/EduCfrontVtable6Test.expect)
- [tests/EduCfrontVtable7Test.expect](tests/EduCfrontVtable7Test.expect)
- [tests/EduCfrontVtablePureFuncTest.expect](tests/EduCfrontVtablePureFuncTest.expect)
- [tests/EduCfrontVtableTest.expect](tests/EduCfrontVtableTest.expect)
- [tests/EduCoroutineFunctionTemplateTest.cpp](tests/EduCoroutineFunctionTemplateTest.cpp)
- [tests/EduCoroutineFunctionTemplateTest.expect](tests/EduCoroutineFunctionTemplateTest.expect)
- [tests/Issue701.cpp](tests/Issue701.cpp)
- [tests/Issue701.expect](tests/Issue701.expect)
- [tests/PlacemenNew2Test.cpp](tests/PlacemenNew2Test.cpp)
- [tests/PlacemenNew2Test.expect](tests/PlacemenNew2Test.expect)
- [tests/PlacemenNewTest.cpp](tests/PlacemenNewTest.cpp)
- [tests/PlacemenNewTest.expect](tests/PlacemenNewTest.expect)
- [tests/p0960Test.cpp](tests/p0960Test.cpp)
- [tests/p0960Test.expect](tests/p0960Test.expect)

</details>



This page describes the different code generator variants available in C++ Insights and how they transform C++ code in various ways. Code generator variants are central to C++ Insights' ability to provide different views of the same code, with each variant specializing in revealing different aspects of what the compiler does.

For information about the core architecture, see [Core Architecture](#2). For details about specific feature handlers implemented by the code generators, see [Feature Handlers](#4).

## Overview

C++ Insights includes multiple code generator variants that produce different types of output from the same input code. These variants allow users to see their code transformed in various ways to reveal different aspects of how the compiler processes it.

```mermaid
flowchart TD
    A["C++ Source Code"] --> B["C++ Insights Tool"]
    B --> C{"Generator Selection"}
    C -->|"Default Mode"| D["CodeGenerator"]
    C -->|"-edu-show-cfront"| E["CfrontCodeGenerator"]
    C -->|"-edu-show-coroutine-transformation"| F["CoroutinesCodeGenerator"]
    
    D --> G["Standard C++ Output\n(Explicit Types, Templates, etc.)"]
    E --> H["C-like Output\nwith Explicit VTables"]
    F --> I["Coroutine Transformation\nto State Machine"]
```

The selection of which code generator to use is determined by command-line options provided to C++ Insights.

Sources: [Insights.cpp:184-191](), [CfrontCodeGenerator.cpp:83-93]()

## The CodeGeneratorVariant Class

The `CodeGeneratorVariant` class serves as a wrapper that selects and manages the appropriate code generator based on command-line options.

```mermaid
classDiagram
    class CodeGeneratorVariant {
        -union CodeGenerators cgs
        -CodeGenerator* cg
        -OutputFormatHelper& ofm
        +CodeGeneratorVariant(OutputFormatHelper&)
        +Set()
        +operator->() CodeGenerator*
    }
    
    class "union CodeGenerators" {
        +CodeGenerator cg
        +CfrontCodeGenerator cfcg
        +CodeGenerators(OutputFormatHelper&)
        +~CodeGenerators()
    }
    
    CodeGeneratorVariant *-- "union CodeGenerators"
```

This class uses a union to store either a `CodeGenerator` or a `CfrontCodeGenerator` instance, and provides access to whichever is active through its pointer operators.

### How Generator Selection Works

The generator selection logic is implemented in the `CodeGenerators` constructor:

```cpp
CodeGeneratorVariant::CodeGenerators::CodeGenerators(OutputFormatHelper& _outputFormatHelper,
                                                     CodeGenerator::LambdaStackType& lambdaStack,
                                                     CodeGenerator::ProcessingPrimaryTemplate processingPrimaryTemplate)
{
    if(GetInsightsOptions().UseShow2C) {
        new(&cfcg) CfrontCodeGenerator{...};
    } else {
        new(&cg) CodeGenerator{...};
    }
}
```

For coroutines, the selection happens at usage time in `CppInsightASTConsumer::HandleTranslationUnit`:

```cpp
if(GetInsightsOptions().UseShow2C) {
    if(GetInsightsOptions().ShowCoroutineTransformation) {
        gInsightsOptions.UseShow2C = false;
    } else {
        gInsightsOptions.ShowLifetime = true;
    }
}
```

Sources: [CodeGenerator.h:669-687](), [CfrontCodeGenerator.cpp:81-93](), [Insights.cpp:184-191]()

## Base CodeGenerator

The `CodeGenerator` class is the primary tool that transforms AST nodes into human-readable C++ code. It's designed to make the compiler's implicit operations explicit.

```mermaid
classDiagram
    class CodeGenerator {
        -LifetimeTracker mLifeTimeTracker
        -LambdaStackType mLambdaStack
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Decl*)
        +InsertArg(const Stmt*)
        +InsertTemplateArgs(const T&)
        +InsertFunctionNameWithReturnType(const FunctionDecl&)
        #FormatCast(std::string_view, const QualType&, const Expr*, const CastKind&)
        #InsertCXXMethodDecl(const CXXMethodDecl*, SkipBody)
    }
    
    class OutputFormatHelper {
        -std::string mOutput
        +Append(const auto&...)
        +AppendNewLine(const auto&...)
        +OpenScope()
        +CloseScope()
    }
    
    CodeGenerator --> OutputFormatHelper : uses
```

The base `CodeGenerator` focuses on making implicit C++ language features explicit, such as:
- Showing template instantiations
- Revealing lambda transformations
- Displaying auto type deductions
- Making range-based for loop machinery visible

Sources: [CodeGenerator.h:86-460](), [CodeGenerator.cpp:43-95]()

## Specialized CodeGenerators

### CfrontCodeGenerator

The `CfrontCodeGenerator` transforms modern C++ into C-like code with explicit vtable handling, similar to the old Cfront compiler that translated C++ to C.

```mermaid
classDiagram
    CodeGenerator <|-- CfrontCodeGenerator
    
    class CfrontCodeGenerator {
        -static DenseMap<std::pair<Decl*, std::pair<CXXRecordDecl*, CXXRecordDecl*>>, int> mVirtualFunctions
        -bool mInsertSemi
        +InsertArg(const CXXThisExpr*)
        +InsertArg(const CXXDeleteExpr*)
        +InsertArg(const CXXNewExpr*)
        +FormatCast(const std::string_view, const QualType&, const Expr*, const CastKind&)
        +VtableData()
    }
    
    class CfrontVtableData {
        +QualType vptpTypedef
        +CXXRecordDecl* vtableRecordDecl
        +QualType vtableRecordType
        +VtblArrayVar(int size)
        +VtblPtrField(const CXXRecordDecl*)
    }
    
    CfrontCodeGenerator ..> CfrontVtableData : creates
```

Key features of the CfrontCodeGenerator include:
- Transforming C++ objects into C-style structs
- Converting virtual function calls to explicit vtable lookups
- Replacing constructors and destructors with explicit function calls
- Converting operator overloads to C-style functions
- Handling memory allocations via explicit function calls

Example transformation:
```cpp
// Original C++ code
class Base {
public:
    virtual void fun() { puts("Base::fun"); }
};

void call(Base* b) {
    b->fun();
}

// Transformed by CfrontCodeGenerator
typedef struct Base {
    __mptr* __vptrBase;
} Base;

inline void funBase(Base* __this) {
    puts("Base::fun");
}

inline Base* Constructor_Base(Base* __this) {
    __this->__vptrBase = __vtbl_array[0];
    return __this;
}

void call(Base* b) {
    (*((void (*)(Base*))(b->__vptrBase[0]).f))((((Base*)(char*)(b)) + (b->__vptrBase[0]).d));
}

__mptr __vtbl_Base[1] = {0, 0, (__vptp)funBase};
__mptr* __vtbl_array[1] = {__vtbl_Base};
```

Sources: [CfrontCodeGenerator.cpp:25-227](), [CodeGenerator.h:610-662](), [tests/EduCfrontVtable4Test.expect:18-127]()

### CoroutinesCodeGenerator

The `CoroutinesCodeGenerator` transforms C++20 coroutines into their equivalent state machine implementations, revealing the compiler-generated frame structure and control flow.

```mermaid
classDiagram
    CodeGenerator <|-- CoroutinesCodeGenerator
    
    class CoroutinesCodeGenerator {
        -eState mState
        -size_t mPosBeforeFunc
        -size_t mSuspendsCount
        -std::string mFrameName
        -CoroutineASTData mASTData
        +InsertArg(const CoroutineBodyStmt*)
        +InsertArg(const CoroutineSuspendExpr*)
        +InsertArg(const CoreturnStmt*)
        +InsertCoroutine(const FunctionDecl&, const CoroutineBodyStmt*)
    }
    
    class CoroutineASTData {
        +CXXRecordDecl* mFrameType
        +FieldDecl* mPromiseField
        +FieldDecl* mSuspendIndexField
        +FieldDecl* mInitialAwaitResumeCalledField
        +std::vector<const CXXThisExpr*> mThisExprs
    }
    
    CoroutinesCodeGenerator o-- CoroutineASTData
```

Key features of the CoroutinesCodeGenerator include:
- Creating a frame structure to hold coroutine state
- Transforming co_await, co_yield, and co_return into state machine transitions
- Converting the coroutine body into a resume function with suspend points
- Adding explicit promise object handling
- Implementing final and initial suspend points

Example transformation (simplified):
```cpp
// Original C++ code
generator<int> fun() {
    co_yield 1;
    co_yield 2;
    co_return 3;
}

// Transformed by CoroutinesCodeGenerator
struct __funFrame {
    void (*resume_fn)(__funFrame*);
    void (*destroy_fn)(__funFrame*);
    promise_type __promise;
    int __suspend_index;
    bool __initial_await_suspend_called;
};

generator<int> fun() {
    __funFrame* __f = new __funFrame();
    __f->__suspend_index = 0;
    __f->resume_fn = &__funResume;
    __funResume(__f);
    return __f->__promise.get_return_object();
}

void __funResume(__funFrame* __f) {
    switch(__f->__suspend_index) {
        case 0: break;
        case 1: goto __resume_1;
        case 2: goto __resume_2;
    }
    
    // initial_suspend
    if(!__f->__promise.initial_suspend().await_ready()) {
        __f->__suspend_index = 1;
        return;
    }
    
    __resume_1:
    // co_yield 1
    __f->__promise.yield_value(1);
    __f->__suspend_index = 2;
    return;
    
    __resume_2:
    // co_yield 2
    __f->__promise.yield_value(2);
    __f->__suspend_index = 3;
    return;
    
    // co_return 3
    __f->__promise.return_value(3);
    __f->__promise.final_suspend();
}
```

Sources: [CoroutinesCodeGenerator.cpp:35-407](), [CodeGenerator.h:531-605](), [tests/EduCoroutineFunctionTemplateTest.expect:145-227]()

### Other Specialized Generators

C++ Insights includes several other specialized code generators to handle specific language features:

1. **ArrayInitCodeGenerator**: Handles array initialization expressions by inserting indices explicitly.

2. **StructuredBindingsCodeGenerator**: Transforms structured bindings into their underlying variable declarations.

3. **UsingCodeGenerator**: Handles using declarations and directives.

4. **LambdaCodeGenerator**: Specialized handling for lambdas, particularly capturing this pointers.

5. **LambdaInitCaptureCodeGenerator**: Handles lambda init captures which use `std::move`.

6. **LambdaNameOnlyCodeGenerator**: Simplified generator that just provides the lambda name.

7. **MultiStmtDeclCodeGenerator**: Handles cases where multiple init statements declare variables.

Sources: [CodeGenerator.cpp:121-141](), [CodeGenerator.cpp:141-161](), [CodeGenerator.cpp:165-195](), [CodeGenerator.cpp:199-228](), [CodeGenerator.h:464-473](), [CodeGenerator.h:486-510]()

## CodeGeneratorVariant Usage

The code generator variants are created and used throughout the codebase. The primary creation point is in `CppInsightASTConsumer::HandleTranslationUnit`:

```cpp
OutputFormatHelper outputFormatHelper{};
CodeGeneratorVariant codeGenerator{outputFormatHelper};

// ...

codeGenerator->InsertArg(d);
```

The `CodeGeneratorVariant` automatically selects the appropriate code generator based on command-line options, and the `operator->` forwards calls to the active generator.

Sources: [Insights.cpp:213-214](), [Insights.cpp:255]()

## Configuration Options

The code generator variants are controlled by several command-line options:

| Option | Effect |
|--------|--------|
| `-edu-show-cfront` | Activates the CfrontCodeGenerator to output C-like code with explicit vtables |
| `-edu-show-coroutine-transformation` | Activates the CoroutinesCodeGenerator for coroutine transformations |
| `-edu-show-lifetime` | Shows variable lifetimes (enabled automatically with `-edu-show-cfront`) |
| `-edu-show-initlist` | Shows std::initializer_list usage (enabled automatically with `-edu-show-lifetime`) |

When both `-edu-show-cfront` and `-edu-show-coroutine-transformation` are provided, the coroutine transformation takes precedence.

Sources: [Insights.cpp:184-196]()

---

# Page: Cfront Code Generator

# Cfront Code Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CfrontCodeGenerator.cpp](CfrontCodeGenerator.cpp)
- [tests/EduCfrontReferencesTest.expect](tests/EduCfrontReferencesTest.expect)
- [tests/EduCfrontTest.expect](tests/EduCfrontTest.expect)
- [tests/EduCfrontTest13.expect](tests/EduCfrontTest13.expect)
- [tests/EduCfrontTest14.expect](tests/EduCfrontTest14.expect)
- [tests/EduCfrontTest16.expect](tests/EduCfrontTest16.expect)
- [tests/EduCfrontTest5.expect](tests/EduCfrontTest5.expect)
- [tests/EduCfrontTest7.expect](tests/EduCfrontTest7.expect)
- [tests/EduCfrontTest8.expect](tests/EduCfrontTest8.expect)
- [tests/EduCfrontTestCopyAssign.expect](tests/EduCfrontTestCopyAssign.expect)
- [tests/EduCfrontTestLifeTime2.cerr](tests/EduCfrontTestLifeTime2.cerr)
- [tests/EduCfrontTestLifeTime2.expect](tests/EduCfrontTestLifeTime2.expect)
- [tests/EduCfrontVtable2Test.expect](tests/EduCfrontVtable2Test.expect)
- [tests/EduCfrontVtable3Test.expect](tests/EduCfrontVtable3Test.expect)
- [tests/EduCfrontVtable4Test.expect](tests/EduCfrontVtable4Test.expect)
- [tests/EduCfrontVtable5Test.expect](tests/EduCfrontVtable5Test.expect)
- [tests/EduCfrontVtable6Test.expect](tests/EduCfrontVtable6Test.expect)
- [tests/EduCfrontVtable7Test.expect](tests/EduCfrontVtable7Test.expect)
- [tests/EduCfrontVtablePureFuncTest.expect](tests/EduCfrontVtablePureFuncTest.expect)
- [tests/EduCfrontVtableTest.expect](tests/EduCfrontVtableTest.expect)
- [tests/EduLifeTimeTest.expect](tests/EduLifeTimeTest.expect)
- [tests/Issue701.cpp](tests/Issue701.cpp)
- [tests/Issue701.expect](tests/Issue701.expect)

</details>



The Cfront Code Generator is a specialized component of C++ Insights that transforms modern C++ code into C-like code with explicit handling of C++ features such as virtual function tables (vtables), inheritance, and memory management. This generator mimics the approach used by the original Cfront compiler (the first C++ compiler developed by Bjarne Stroustrup that translated C++ to C).

For information about the standard code generator that produces modern, explicit C++ code, see [CodeGenerator](#2.1).

## Overview and Architecture

The Cfront Code Generator extends the base CodeGenerator class to provide alternative transformations that show how C++ features might be implemented at a lower level, closer to the C language. It's particularly useful for educational purposes, helping C++ developers understand the machinery beneath high-level C++ abstractions.

```mermaid
classDiagram
    class CodeGenerator {
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Decl* stmt)
        +InsertArg(const Stmt* stmt)
        +InsertTemplateArgs()
    }
    
    class CfrontCodeGenerator {
        +CfrontVtableData VtableData()
        +InsertArg(const CXXThisExpr*)
        +InsertArg(const CXXDeleteExpr*)
        +InsertCXXMethodDecl()
        +FormatCast()
    }
    
    class CfrontVtableData {
        +Typedef vptpTypedef
        +RecordDecl* vtableRecorDecl
        +QualType vtableRecordType
        +FieldDecl* d
        +FieldDecl* f
        +VtblArrayVar(int size)
        +VtblPtrField(const CXXRecordDecl* parent)
    }
    
    CodeGenerator <|-- CfrontCodeGenerator
    CfrontCodeGenerator *-- CfrontVtableData
    
    class CodeGeneratorVariant {
        +CodeGenerators cgs
        +GeneratorBase* cg
        +Set()
    }
    
    CodeGeneratorVariant o-- CodeGenerator
    CodeGeneratorVariant o-- CfrontCodeGenerator
```

The Cfront Code Generator is activated through the `-edu-show-cfront` command line option, which sets the `UseShow2C` flag in the `InsightsOptions`. The `CodeGeneratorVariant` class then selects the appropriate generator based on this option.

Sources: [CfrontCodeGenerator.cpp:81-123]()

## Key Transformations

The Cfront Code Generator performs several key transformations to convert modern C++ code to a C-like representation:

1. **Classes to Structs**: C++ classes are transformed into C structures with explicit vtable pointers
2. **Member Functions to Free Functions**: Class methods become free functions with an explicit `this` parameter
3. **Virtual Function Tables**: Explicit vtable structures are generated 
4. **Memory Management**: C++ `new`/`delete` operators are transformed to `malloc`/`free` with appropriate constructor/destructor calls
5. **Inheritance**: Base class members are included in derived class structures

```mermaid
flowchart TD
    A["C++ Source Code"]
    B["Clang AST"]
    C["CfrontCodeGenerator"]
    D["C-like Output"]
    
    subgraph "Transformation Process"
        E["1. Classes → C Structs"]
        F["2. Methods → Free Functions"]
        G["3. Generate Vtable Structures"]
        H["4. transform new/delete"]
        I["5. Handle Inheritance"]
    end
    
    A --> B
    B --> C
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    E --> D
    F --> D
    G --> D
    H --> D
    I --> D
```

Sources: [CfrontCodeGenerator.cpp:176-999]()

## Vtable Management

One of the most important aspects of the Cfront Code Generator is its explicit representation of C++ virtual function tables.

### Vtable Data Structure

The generator defines a C structure called `__mptr` to represent vtable entries:

```mermaid
classDiagram
    class "__mptr" {
        short d  %% Offset for multiple inheritance adjustments
        short i  %% Index
        __vptp f %% Function pointer
    }
```

The `CfrontVtableData` class manages these vtable structures and provides methods for creating and accessing them:

Sources: [CfrontCodeGenerator.cpp:42-78]()

### Vtable Generation and Linking

For each class with virtual functions, the generator:

1. Creates a global array of `__mptr` structures for the class's vtable
2. Adds an `__vptr` field to the class structure to point to this vtable
3. Initializes the vtable pointer in constructors
4. Generates the proper code for virtual function calls

```mermaid
flowchart LR
    A["Class Structure"] -->|"contains"| B["__vptr Field"]
    B -->|"points to"| C["__vtbl_ClassName Array"]
    C -->|"contains"| D["__mptr Entries"]
    D -->|"contain"| E["Function Pointers"]
    E -->|"point to"| F["Transformed Member Functions"]
```

Sources: [CfrontCodeGenerator.cpp:847-999](), [tests/EduCfrontVtable4Test.expect:9-14](), [tests/EduCfrontVtable4Test.expect:125-129]()

## Class Transformation

### Class to Struct Conversion

The Cfront Code Generator transforms C++ classes into C structures with:
- Fields from the original class
- Vtable pointers for classes with virtual functions
- Fields from base classes in derived class structures

```mermaid
flowchart TD
    A["C++ Class"] --> B["typedef struct ClassName {...} ClassName;"]
    A -->|"if has virtual methods"| C["Add __vptr field"]
    A -->|"if has base classes"| D["Include base class fields"]
    A -->|"if empty"| E["Add dummy field to ensure valid struct"]
```

Sources: [CfrontCodeGenerator.cpp:798-827]()

### Multiple Inheritance

For classes with multiple inheritance, the Cfront Code Generator:
1. Includes all base class fields in the derived class structure
2. Calculates and stores offset values for proper `this` pointer adjustment
3. Adds multiple vtable pointers (one for each polymorphic base)

This enables proper virtual function dispatching even with complex inheritance hierarchies.

Sources: [CfrontCodeGenerator.cpp:29-31](), [CfrontCodeGenerator.cpp:830-865](), [tests/EduCfrontTest7.expect:100-107](), [tests/EduCfrontVtable2Test.expect:57-115]()

## Method Transformation

### Member Functions to Free Functions

Class member functions are transformed into free functions with:
- An explicit `__this` parameter (pointer to the class structure)
- Name mangling to include the class name (`ClassName_FunctionName`)
- Special handling for constructors, destructors, and operators

Example transformation pattern:
```
// C++ member function
class A { 
  void method(int x); 
};

// Transformed C-like function
void method_A(A* __this, int x);
```

Sources: [CfrontCodeGenerator.cpp:462-712]()

### Special Member Function Handling

The Cfront Code Generator provides special handling for:

1. **Constructors**: Transformed to functions that return a pointer to the initialized structure
2. **Destructors**: Transformed to void functions that clean up resources
3. **Copy/Move Operations**: Transformed to explicit field-by-field copying
4. **Virtual Functions**: Transformed to use vtable lookup and dispatch

For constructors, the generator produces code that:
- Initializes base class parts (if any)
- Initializes vtable pointers
- Initializes member fields
- Calls member initializers

Sources: [CfrontCodeGenerator.cpp:524-630](), [tests/EduCfrontTest.expect:13-50]()

## Memory Management

### new/delete Transformation

The Cfront Code Generator transforms:
- `new` expressions into `malloc` calls followed by constructor calls
- `delete` expressions into destructor calls followed by `free`
- Array `new[]`/`delete[]` into special helper function calls

```mermaid
flowchart TD
    A["new T()"] --> B["malloc(sizeof(T))"]
    B --> C["Constructor_T(pointer)"]
    
    D["delete ptr"] --> E["Destructor_T(ptr)"]
    E --> F["free(ptr)"]
    
    G["new T[n]"] --> H["malloc(sizeof(T) * n)"]
    H --> I["__cxa_vec_new()"]
    
    J["delete[] ptr"] --> K["__cxa_vec_delete()"]
    K --> L["free(ptr)"]
```

Sources: [CfrontCodeGenerator.cpp:231-419](), [tests/EduCfrontTest14.expect:41-56]()

### Array Handling

For arrays of objects that require construction/destruction, the generator uses helper functions like:
- `__cxa_vec_new`: Constructs multiple objects after allocation
- `__cxa_vec_delete`: Destroys multiple objects before deallocation
- `__cxa_vec_ctor`: Constructs multiple objects in place

These functions handle the complexity of array initialization and cleanup, including proper handling of exceptions during construction.

Sources: [CfrontCodeGenerator.cpp:202-229](), [CfrontCodeGenerator.cpp:280-295](), [tests/EduCfrontTest13.expect:8-11](), [tests/EduCfrontTest14.expect:10-11]()

## Example Transformations

### Simple Class with Virtual Function

The following shows how a simple class hierarchy with virtual functions is transformed:

Original C++:
```cpp
struct Base {
  virtual void fun() { puts("Base fun"); }
};

struct Derived : Base {
  void fun() override { puts("Derived fun"); }
};
```

Transformed C-like code:
```c
typedef struct Base {
  __mptr* __vptrBase;
} Base;

void funBase(Base* __this) { puts("Base fun"); }

Base* Constructor_Base(Base* __this) {
  __this->__vptrBase = __vtbl_array[0];
  return __this;
}

typedef struct Derived {
  __mptr* __vptrBase;
} Derived;

void funDerived(Derived* __this) { puts("Derived fun"); }

Derived* Constructor_Derived(Derived* __this) {
  Constructor_Base((Base*)__this);
  __this->__vptrBase = __vtbl_array[1];
  return __this;
}

// Vtable definitions
__mptr __vtbl_Base[1] = {0, 0, (__vptp)funBase};
__mptr __vtbl_Derived[1] = {0, 0, (__vptp)funDerived};
__mptr* __vtbl_array[2] = {__vtbl_Base, __vtbl_Derived};
```

Sources: [tests/EduCfrontVtable5Test.expect:21-112]()

### Virtual Function Call

The Cfront Code Generator transforms virtual function calls into explicit vtable lookups:

```c
// Original C++ code:
derived.fun();

// Transformed C-like code:
(*((void (*)(Derived*))((&derived)->__vptrBase[0]).f))
  ((((Derived*)(char*)(&derived)) + ((&derived)->__vptrBase[0]).d));
```

This transformation makes explicit:
1. Lookup of the function pointer in the vtable
2. Adjustment of the this pointer (if needed for multiple inheritance)
3. The function call with the correct signature

Sources: [tests/EduCfrontVtable4Test.expect:109-111](), [tests/EduCfrontVtable7Test.expect:101-103]()

## Activation and Configuration

The Cfront Code Generator is activated through the `-edu-show-cfront` command line option to C++ Insights. When this option is enabled, the `CodeGeneratorVariant` class will use the `CfrontCodeGenerator` instead of the standard `CodeGenerator`.

```mermaid
flowchart TD
    A["C++ Insights Command Line"] -->|"-edu-show-cfront"| B["InsightsOptions::UseShow2C = true"]
    B --> C["CodeGeneratorVariant::Set()"]
    C -->|"if UseShow2C"| D["Use CfrontCodeGenerator"]
    C -->|"otherwise"| E["Use standard CodeGenerator"]
```

Sources: [CfrontCodeGenerator.cpp:81-123]()

## Summary

The Cfront Code Generator provides a powerful educational tool for understanding how C++ features are implemented at a lower level. By transforming modern C++ code into C-like code with explicit handling of:

- Vtables and virtual function dispatch
- Class inheritance and member layout
- Constructor and destructor calls
- Memory management and lifetimes

it offers insights into the mechanics of C++ that are normally hidden by the compiler. This can be valuable for educational purposes and for debugging complex C++ behavior.

---

# Page: Feature Handlers

# Feature Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [tests/AlignAsTest.cpp](tests/AlignAsTest.cpp)
- [tests/AlignAsTest.expect](tests/AlignAsTest.expect)
- [tests/AttributesTest.cpp](tests/AttributesTest.cpp)
- [tests/AttributesTest.expect](tests/AttributesTest.expect)
- [tests/AutoHandlerTest.expect](tests/AutoHandlerTest.expect)
- [tests/EduCoroutineFunctionTemplateTest.cpp](tests/EduCoroutineFunctionTemplateTest.cpp)
- [tests/EduCoroutineFunctionTemplateTest.expect](tests/EduCoroutineFunctionTemplateTest.expect)
- [tests/Issue311.cpp](tests/Issue311.cpp)
- [tests/Issue311.expect](tests/Issue311.expect)
- [tests/Issue53.cpp](tests/Issue53.cpp)
- [tests/Issue53.expect](tests/Issue53.expect)
- [tests/Issue596.cpp](tests/Issue596.cpp)
- [tests/Issue596.expect](tests/Issue596.expect)

</details>



Feature Handlers are specialized components within C++ Insights that transform specific C++ language constructs into more explicit representations. These handlers tackle complex language features like templates, lambdas, and coroutines, revealing how the compiler implements these abstractions under the hood.

While the base `CodeGenerator` class handles common code generation tasks, Feature Handlers extend this functionality to deal with specific language features that require specialized transformation logic. This page provides an overview of the Feature Handler architecture and introduces each handler type. For detailed information about individual handlers, see their dedicated wiki pages ([Template Handling](#4.1), [Structured Bindings](#4.2), [Coroutines](#4.3), [Lambda Expressions](#4.4), [Lifetime Management](#4.5), and [Global Variables](#4.6)).

## Feature Handler Architecture

Feature Handlers extend the base `CodeGenerator` class with specialized logic for transforming specific language features. They leverage the same core infrastructure but implement custom behaviors for their target language constructs.

### Feature Handler Class Hierarchy

```mermaid
classDiagram
    class CodeGenerator {
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Decl*)
        +InsertArg(const Stmt*)
        +InsertTemplateArgs()
    }
    
    CodeGenerator <|-- StructuredBindingsCodeGenerator
    CodeGenerator <|-- UsingCodeGenerator
    CodeGenerator <|-- ArrayInitCodeGenerator
    CodeGenerator <|-- LambdaInitCaptureCodeGenerator
    CodeGenerator <|-- LambdaNameOnlyCodeGenerator
    CodeGenerator <|-- LambdaCodeGenerator
    CodeGenerator <|-- CoroutinesCodeGenerator
    CodeGenerator <|-- CfrontCodeGenerator
    CodeGenerator <|-- MultiStmtDeclCodeGenerator
    
    class StructuredBindingsCodeGenerator {
        +InsertArg(const DeclRefExpr*)
        +InsertArg(const BindingDecl*)
        +InsertDecompositionBindings()
    }
    
    class LambdaCodeGenerator {
        +InsertArg(const CXXThisExpr*)
        +mCapturedThisAsCopy
    }
    
    class CoroutinesCodeGenerator {
        +InsertCoroutine()
        +InsertArg(const CoroutineBodyStmt*)
        +InsertArg(const CoroutineSuspendExpr*)
        +InsertArg(const CoreturnStmt*)
    }
    
    class CfrontCodeGenerator {
        +InsertArg(const CXXThisExpr*)
        +InsertArg(const CXXDeleteExpr*)
        +InsertArg(const CXXNewExpr*)
        +FormatCast()
    }
    
    class LifetimeTracker {
        +Add(const VarDecl*)
        +AddExtended()
        +StartScope()
        +EndScope()
    }
    
    CodeGenerator -- LifetimeTracker : uses
```

Sources: [CodeGenerator.h:66-84](), [CodeGenerator.h:86-461](), [CodeGenerator.h:464-473](), [CodeGenerator.h:531-603](), [CodeGenerator.h:610-667]()

## Integration in the Transformation Pipeline

```mermaid
flowchart TD
    A["C++ Source Code"] --> B["Clang AST"]
    B --> C["CodeGenerator"]
    
    C --> D{"Feature Detected?"}
    
    D -->|"Template"| E["TemplateHandler"]
    D -->|"Lambda"| F["LambdaCodeGenerator"]
    D -->|"Structured Binding"| G["StructuredBindingsCodeGenerator"]
    D -->|"Coroutine"| H["CoroutinesCodeGenerator"]
    D -->|"Need Lifetime Tracking"| I["LifetimeTracker"]
    D -->|"Global Variables"| J["GlobalVariableHandler"]
    D -->|"Using Statement"| K["UsingCodeGenerator"]
    D -->|"Array Init"| L["ArrayInitCodeGenerator"]
    D -->|"C-style Output"| M["CfrontCodeGenerator"]
    
    E --> N["Transformed Code"]
    F --> N
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: [CodeGenerator.cpp:121-134](), [CodeGenerator.cpp:137-161](), [CodeGenerator.cpp:164-195](), [CodeGenerator.cpp:198-228](), [CodeGenerator.h:531-603](), [CoroutinesCodeGenerator.cpp:25-41]()

## Core Feature Handlers

### Structured Bindings Handler

The `StructuredBindingsCodeGenerator` transforms C++17 structured bindings (like `auto [x, y] = getPoint()`) into explicit variable declarations, revealing how the compiler implements this feature.

```mermaid
graph TB
    A["auto [x, y] = getPoint()"] --> B["StructuredBindingsCodeGenerator"]
    B --> C["Generated variables and<br>explicit assignments"]
```

Sources: [CodeGenerator.cpp:137-161](), [CodeGenerator.cpp:890-924]()

### Lambda Handler

The `LambdaCodeGenerator` transforms lambda expressions into explicit anonymous class declarations with appropriate capture handling, operator() implementation, and conversion functions.

```mermaid
graph TB
    A["[capture](params) { body }"] --> B["LambdaCodeGenerator"]
    B --> C["Anonymous class with<br>operator() and captures"]
```

Sources: [CodeGenerator.h:464-473](), [CodeGenerator.cpp:198-228](), [CodeGenerator.cpp:231-238]()

### Coroutines Handler

The `CoroutinesCodeGenerator` transforms C++20 coroutines into state machines with explicit suspend/resume points, showing all compiler-generated machinery.

```mermaid
graph TB
    A["async func() { co_await ... }"] --> B["CoroutinesCodeGenerator"]
    B --> C["State machine with<br>resume/suspend points"]
```

Sources: [CodeGenerator.h:531-603](), [CoroutinesCodeGenerator.cpp:25-41](), [CoroutinesCodeGenerator.cpp:410-430]()

### Lifetime Tracker

The `LifetimeTracker` adds explicit lifetime management code to the transformed output, showing when objects are constructed and destroyed.

```mermaid
graph TB
    A["Object Creation/Destruction"] --> B["LifetimeTracker"]
    B --> C["Explicit construction<br>and destruction points"]
```

Sources: [CodeGenerator.h:66-84](), [CodeGenerator.cpp:1054-1064]()

### Other Specialized Handlers

- **UsingCodeGenerator**: Handles C++ `using` declarations and directives
- **ArrayInitCodeGenerator**: Specializes in array initialization
- **LambdaInitCaptureCodeGenerator**: Handles lambda init captures like `[x = std::move(y)]`
- **CfrontCodeGenerator**: Transforms C++ code into C-like code with explicit vtables

Sources: [CodeGenerator.cpp:121-134](), [CodeGenerator.cpp:164-195](), [CodeGenerator.cpp:198-228](), [CodeGenerator.h:610-667]()

## Handler Activation and Selection

Feature handlers are activated based on:

1. The type of AST node being processed
2. Command-line options (e.g., `-show-coroutines-transformation`)
3. Context in the code being transformed

The main C++ Insights transformation pipeline detects which language features are present and delegates to the appropriate handler:

```mermaid
sequenceDiagram
    participant Main as "C++ Insights Tool"
    participant CG as "CodeGenerator"
    participant FH as "Feature Handler"
    participant Out as "OutputFormatHelper"
    
    Main->>CG: InsertArg(stmt/decl)
    CG->>CG: Determine node type
    
    alt is Lambda
        CG->>FH: LambdaCodeGenerator
    else is Structured Binding
        CG->>FH: StructuredBindingsCodeGenerator
    else is Coroutine
        CG->>FH: CoroutinesCodeGenerator
    else is Using Statement
        CG->>FH: UsingCodeGenerator
    else is C-style Output Requested
        CG->>FH: CfrontCodeGenerator
    else
        CG->>CG: Handle with base CodeGenerator
    end
    
    FH->>Out: Generate specialized code
    Out->>Main: Return transformed code
```

Sources: [CodeGenerator.h:86-461](), [Insights.cpp:174-296]()

## Implementation Pattern

Most feature handlers follow this general implementation pattern:

1. Inherit from `CodeGenerator` to gain access to core code generation functionality
2. Override `InsertArg()` methods for the specific AST node types they handle
3. Use `OutputFormatHelper` to generate transformed code
4. Add specialized methods for their specific transformation needs

The overridden `InsertArg()` methods allow the handler to intercept specific AST nodes and apply custom transformation logic while falling back to the base class for other nodes.

```mermaid
graph TD
    A["AST Node"] --> B["CodeGenerator::InsertArg()"]
    B --> C{"Is specialized node?"}
    C -->|"Yes"| D["FeatureHandler::InsertArg()"]
    C -->|"No"| E["CodeGenerator::InsertArg()"]
    D --> F["Apply specialized transformation"]
    E --> G["Apply base transformation"]
    F --> H["Generate transformed code"]
    G --> H
```

Sources: [CodeGenerator.h:205-216](), [CodeGenerator.cpp:309-407](), [CoroutinesCodeGenerator.cpp:554-604]()

## Feature Handler Operation Context

Feature handlers operate within the context of the C++ Insights transformation pipeline, receiving AST nodes from the Clang parser and producing transformed code. They leverage support from utility classes like:

- **OutputFormatHelper**: Manages code formatting and indentation
- **InsightsHelpers**: Provides utility functions for naming, type handling, etc.
- **InsightsStrCat**: Facilitates string concatenation and manipulation

The handlers are instantiated as needed during the transformation process, with the main `CodeGenerator` creating specialized handlers for specific language features.

Sources: [InsightsHelpers.cpp:21-446](), [OutputFormatHelper.h:27-250](), [InsightsStrCat.h:22-130]()

---

# Page: Template Handling

# Template Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/CoroutinesCoReturnPlusTest.expect](tests/CoroutinesCoReturnPlusTest.expect)
- [tests/Issue102.expect](tests/Issue102.expect)
- [tests/Issue15.cpp](tests/Issue15.cpp)
- [tests/Issue15.expect](tests/Issue15.expect)
- [tests/Issue184.expect](tests/Issue184.expect)
- [tests/Issue41.cerr](tests/Issue41.cerr)
- [tests/Issue41.cpp](tests/Issue41.cpp)
- [tests/Issue41.expect](tests/Issue41.expect)
- [tests/Issue53.cpp](tests/Issue53.cpp)
- [tests/Issue53.expect](tests/Issue53.expect)
- [tests/Issue596.cpp](tests/Issue596.cpp)
- [tests/Issue596.expect](tests/Issue596.expect)
- [tests/Issue92.expect](tests/Issue92.expect)
- [tests/TemplateArgumentsTest.expect](tests/TemplateArgumentsTest.expect)
- [tests/TemplateExpansionTest.expect](tests/TemplateExpansionTest.expect)
- [tests/conceptsTest.expect](tests/conceptsTest.expect)

</details>



## Purpose and Scope

The Template Handling component in C++ Insights transforms C++ template code to reveal how templates are instantiated by the compiler. It makes implicit template instantiations explicit, showing the concrete types used and the generated code. This helps developers understand what happens "behind the scenes" when templates are used.

This page focuses specifically on how C++ Insights processes and displays template instantiations. For information about other feature handlers like structured bindings or lambda expressions, see [Structured Bindings](#4.2) and [Lambda Expressions](#4.4).

## Template Transformation Process

The Template Handler component performs the following transformations on template code:

```mermaid
flowchart TD
    A["Template<T> Declaration"] -->|"AST Processing"| B["Template Uses in Code"]
    B -->|"Instantiation Detection"| C["Track Instantiation Points"]
    C -->|"Type Substitution"| D["Generate Explicit Instantiations"]
    D -->|"Code Generation"| E["Format Output with Comments"]
    
    subgraph "TemplateHandler Process"
        C
        D
        E
    end
```

Sources: [tests/TemplateExpansionTest.expect:1-193](), [tests/TemplateArgumentsTest.expect:1-98]()

## Output Format

Template Handler transforms code into a specific format to make instantiations clear:

1. **Instantiation Comments**: Shows the source file and line number where the template was first instantiated
2. **Conditional Blocks**: Wraps instantiations in `#ifdef INSIGHTS_USE_TEMPLATE` blocks
3. **Explicit Instantiations**: Shows the template with concrete types using `template<>` syntax
4. **Generated Code**: Shows the actual code generated for each instantiation

Example transformation:

```mermaid
flowchart LR
    subgraph "Original Code"
        A1["template<typename T>\nstruct Example { T value; };"]
        A2["Example<int> e;"]
    end
    
    subgraph "Transformed Output"
        B1["template<typename T>\nstruct Example { T value; };"]
        B2["/* First instantiated from: file.cpp:5 */\n#ifdef INSIGHTS_USE_TEMPLATE\ntemplate<>\nstruct Example<int> { int value; };\n#endif"]
        B3["Example<int> e;"]
    end
    
    A1 --> B1
    A2 --> B2
    A2 --> B3
```

Sources: [tests/TemplateExpansionTest.expect:6-13](), [tests/TemplateArgumentsTest.expect:15-25]()

## Template Types Handled

The Template Handler supports various types of templates:

| Template Type | Description | Example in Output |
|---------------|-------------|------------------|
| Class Templates | Shows instantiations of class templates with concrete types | `template<> struct template_tuple<identity> { };` |
| Function Templates | Shows instantiations of function templates with concrete argument types | `template<> void Log<int>(const char* fmt, const int& __ts1) { ... }` |
| Variable Templates | Shows instantiations of variable templates | `template<> inline constexpr int operator""_cs<'4','5','6','7'>() { return 0; }` |
| Template Specializations | Shows explicit and implicit specializations | `template<> class testTemplate<A> { };` |

Sources: [tests/TemplateExpansionTest.expect:6-175](), [tests/TemplateArgumentsTest.expect:15-87](), [tests/Issue15.expect:22-45]()

## Template Parameter Handling

The Template Handler reveals how different types of template parameters are processed:

```mermaid
flowchart TD
    A["Template Parameters"] --> B["Type Parameters"]
    A --> C["Non-Type Parameters"]
    A --> D["Template Template Parameters"]
    A --> E["Variadic Parameters"]
    
    B --> B1["typename T → int, std::string, etc."]
    C --> C1["int N → 1, 2, 3, etc."]
    C --> C2["int (*fp)() → &foo, nullptr, etc."]
    D --> D1["template<typename> typename T → std::vector, std::list, etc."]
    E --> E1["typename... Ts → int, char, float, etc."]
    E --> E2["int... Ns → 1, 2, 3, etc."]
```

Sources: [tests/TemplateExpansionTest.expect:40-175](), [tests/Issue15.expect:16-45]()

### Type Parameters

Type parameters (`typename T` or `class T`) are substituted with concrete types:

```
template<typename type_parameter_0_0>
class testType { };

/* First instantiated from: TemplateExpansionTest.cpp:43 */
#ifdef INSIGHTS_USE_TEMPLATE
template<>
class testType<int> { 
  public: 
  // inline constexpr testType() noexcept = default;
};
#endif
```

Sources: [tests/TemplateExpansionTest.expect:62-76]()

### Non-Type Parameters

Non-type parameters (like integers or function pointers) are substituted with concrete values:

```
template<int>
class testIntegral { };

/* First instantiated from: TemplateExpansionTest.cpp:48 */
#ifdef INSIGHTS_USE_TEMPLATE
template<>
class testIntegral<2> { 
  public: 
  // inline constexpr testIntegral() noexcept = default;
};
#endif
```

Sources: [tests/TemplateExpansionTest.expect:100-114]()

### Template Template Parameters

Template template parameters are substituted with concrete template types:

```
template<template <typename> typename>
class testTemplate { };

template<>
class testTemplate<A> { };
```

Sources: [tests/TemplateExpansionTest.expect:116-124]()

### Variadic Templates

Variadic templates and parameter packs are expanded to show concrete types:

```
template<int, int...>
class testPack { };

/* First instantiated from: TemplateExpansionTest.cpp:52 */
#ifdef INSIGHTS_USE_TEMPLATE
template<>
class testPack<0, 1, 2, 4> {
  public: 
  // inline constexpr testPack() noexcept = default;
};
#endif
```

Sources: [tests/TemplateExpansionTest.expect:161-175]()

## Complex Template Features

The Template Handler also handles more complex template features:

### Default Template Arguments

Default template arguments are shown in the instantiations:

```
template<int, int = 0>
class testExpr { };

/* First instantiated from: TemplateExpansionTest.cpp:50 */
#ifdef INSIGHTS_USE_TEMPLATE
template<>
class testExpr<4, 1> {
  public: 
  // inline constexpr testExpr() noexcept = default;
};
#endif
```

Sources: [tests/TemplateExpansionTest.expect:145-159]()

### Template Deduction Guides

C++17 template deduction guides are processed and shown in instantiations:

```
Data(int) -> Data<long>;

int main() {
  Data<long> d1 = Data<long>{5};
  return 0;
}
```

Sources: [tests/Issue596.expect:30-46]()

### Concepts and Requires Clauses

C++20 concepts and requires clauses are properly transformed:

```
template<typename T>
requires default_constructible<T>
class ClsWithRequires { };

/* First instantiated from: conceptsTest.cpp:88 */
#ifdef INSIGHTS_USE_TEMPLATE
template<>
class ClsWithRequires<int> { };
#endif
```

Sources: [tests/conceptsTest.expect:106-126]()

## Integration with C++ Insights

The Template Handler is integrated with the overall C++ Insights system as shown below:

```mermaid
flowchart TD
    A["C++ Source Code"] -->|"Parsed by Clang"| B["AST"]
    B -->|"Traversed by"| C["CodeGenerator"]
    C -->|"Templates Detected"| D["TemplateHandler"]
    D -->|"Process Instantiations"| E["Generate Transformed Code"]
    E -->|"Formatting"| F["Output Code with Instantiations"]
    
    subgraph "Template Processing"
        D
        E
    end
    
    G["InsightsHelpers"] -.-> D
    H["OutputFormatHelper"] -.-> E
```

Sources: The high-level system overview diagram provided

## Controlling Template Output

The `INSIGHTS_USE_TEMPLATE` preprocessor definition controls whether template instantiations are shown in the output. All template instantiations are wrapped in blocks like:

```cpp
#ifdef INSIGHTS_USE_TEMPLATE
// Template instantiation
#endif
```

This allows users to control whether they want to see all the template instantiation details, which can be verbose for complex code.

Sources: [tests/TemplateExpansionTest.expect:6-13](), [tests/TemplateArgumentsTest.expect:15-25](), [tests/Issue15.expect:1-57]()

## Practical Example

Here's how the Template Handler transforms a simple template function:

```mermaid
flowchart LR
    subgraph "Original Code"
        A1["template<typename T>\ninline decltype(auto) Normalize(const T& arg)\n{\n  if constexpr(std::is_same_v<T, std::string>) {\n    return arg.c_str();\n  } else {\n    return arg;\n  }\n}"]
        A2["Log(\"Hello %s\", \"nothing\");"]
    end
    
    subgraph "Transformed Output"
        B1["template<typename T>\ninline decltype(auto) Normalize(const T& arg)\n{\n  if constexpr(std::is_same_v<T, std::string>) {\n    return arg.c_str();\n  } else {\n    return arg;\n  }\n}"]
        B2["#ifdef INSIGHTS_USE_TEMPLATE\ntemplate<>\ninline const char (&Normalize<char[8]>(const char (&arg)[8]))[8]\n{\n  if constexpr(false) {\n  } else {\n    return arg;\n  }\n}\n#endif"]
        B3["Log(\"Hello %s\", \"nothing\");"]
    end
    
    A1 --> B1
    A1 --> B2
    A2 --> B3
```

Sources: [tests/TemplateArgumentsTest.expect:4-25]()

## Summary

The Template Handling component of C++ Insights provides valuable insights into how C++ templates are instantiated by the compiler. By making implicit instantiations explicit, it helps developers understand the concrete types used and the code generated for each template instantiation. This is particularly useful for debugging complex template code and understanding how template metaprogramming works in practice.

---

# Page: Structured Bindings

# Structured Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Issue131.expect](tests/Issue131.expect)
- [tests/Issue20.expect](tests/Issue20.expect)
- [tests/Issue352.expect](tests/Issue352.expect)
- [tests/Issue381.expect](tests/Issue381.expect)
- [tests/StructuredBindingsHandler2Test.cpp](tests/StructuredBindingsHandler2Test.cpp)
- [tests/StructuredBindingsHandler2Test.expect](tests/StructuredBindingsHandler2Test.expect)
- [tests/StructuredBindingsHandler3Test.cpp](tests/StructuredBindingsHandler3Test.cpp)
- [tests/StructuredBindingsHandler3Test.expect](tests/StructuredBindingsHandler3Test.expect)
- [tests/StructuredBindingsHandler4Test.expect](tests/StructuredBindingsHandler4Test.expect)
- [tests/StructuredBindingsHandler5Test.expect](tests/StructuredBindingsHandler5Test.expect)
- [tests/StructuredBindingsHandler6Test.expect](tests/StructuredBindingsHandler6Test.expect)
- [tests/StructuredBindingsHandler7Test.expect](tests/StructuredBindingsHandler7Test.expect)
- [tests/StructuredBindingsHandler9Test.expect](tests/StructuredBindingsHandler9Test.expect)
- [tests/TupeInRangeBasedForTest.expect](tests/TupeInRangeBasedForTest.expect)
- [tests/UnnamedStructuredBindingTest.cpp](tests/UnnamedStructuredBindingTest.cpp)
- [tests/UnnamedStructuredBindingTest.expect](tests/UnnamedStructuredBindingTest.expect)
- [tests/VarTemplateDecl3Test.expect](tests/VarTemplateDecl3Test.expect)

</details>



## Introduction

The Structured Bindings handler in C++ Insights is responsible for transforming C++17 structured binding declarations into equivalent explicit code that shows how the compiler implements this feature. Structured bindings allow developers to decompose objects like tuples, arrays, or classes into individual named variables using a concise syntax. When C++ Insights processes code containing structured bindings, it reveals the temporary variables, references, and individual bindings that the compiler creates behind the scenes.

Sources: [tests/StructuredBindingsHandler2Test.cpp:12-12](), [tests/StructuredBindingsHandler3Test.cpp:17-17]()

## Transformation Process

The Structured Bindings handler transforms structured binding declarations according to the type being decomposed. There are three main categories:

1. **Class/struct members** - Direct member access
2. **Arrays** - Element access via indexing
3. **Tuple-like types** - Access via `std::get<N>()` with tuple protocol support

### Transformation Flow

```mermaid
flowchart TD
    A["Original C++ Code<br>auto [x, y] = expr;"] --> B["Clang AST<br>DecompositionDecl"]
    B --> C["StructuredBindingsHandler"]
    C --> D["Determine Decomposition Type"]
    
    D --> E1["Class/Struct"]
    D --> E2["Array"]
    D --> E3["Tuple-like"]
    
    E1 --> F1["Generate Member Access<br>T __expr = expr;<br>Type1& x = __expr.member1;<br>Type2& y = __expr.member2;"]
    E2 --> F2["Generate Array Access<br>T __expr[N] = {expr[0],...};<br>Type& x = __expr[0];<br>Type& y = __expr[1];"]
    E3 --> F3["Generate get<N> Access<br>T __expr = expr;<br>Type1&& x = get<0>(__expr);<br>Type2&& y = get<1>(__expr);"]
    
    F1 --> G["Transformed Explicit Code"]
    F2 --> G
    F3 --> G
```

Sources: [tests/StructuredBindingsHandler2Test.expect:12-15](), [tests/StructuredBindingsHandler4Test.expect:4-6](), [tests/Issue131.expect:5-7]()

## Handler Integration

The StructuredBindingsHandler fits into the C++ Insights architecture as follows:

```mermaid
classDiagram
    class CodeGenerator {
        +OutputFormatHelper mOutputFormatHelper
        +InsertArg(const Stmt* stmt)
    }
    
    class DecompositionDecl {
        +getBindings()
        +getDecomposedDecl()
    }
    
    class StructuredBindingsHandler {
        +CreateTemporaryOrRef()
        +BindDecomposedVars()
        +HandleDecompositionDecl(DecompositionDecl*)
    }
    
    CodeGenerator --> StructuredBindingsHandler : "uses"
    StructuredBindingsHandler --> DecompositionDecl : "processes"
```

Sources: [tests/StructuredBindingsHandler2Test.expect](), [tests/StructuredBindingsHandler3Test.expect]()

## Decomposition Types Explained

### 1. Class/Struct Member Decomposition

For structs and classes, structured bindings are transformed into direct member access:

Original code:
```cpp
struct Point { int x, y; };
Point p{1, 2};
auto [px, py] = p;
```

C++ Insights transformation:
```cpp
Point __p12 = Point(p);
int & px = __p12.x;
int & py = __p12.y;
```

With references:
```cpp
auto& [c3, c4] = cp;
```

Becomes:
```cpp
CP & __cp30 = cp;
int & c3 = __cp30.x;
int & c4 = __cp30.y;
```

Sources: [tests/StructuredBindingsHandler2Test.expect:12-15](), [tests/StructuredBindingsHandler2Test.expect:33-35]()

### 2. Array Element Decomposition

For arrays, structured bindings access array elements by index:

Original code:
```cpp
char arr[2] = {'a', 'b'};
auto [x, y] = arr;
```

C++ Insights transformation (copy):
```cpp
char __arr[2] = {arr[0], arr[1]};
char & x = __arr[0];
char & y = __arr[1];
```

For array references:
```cpp
auto& [x3, y3] = p3;
```

Becomes:
```cpp
char (&__p311)[2] = p3;
char & x3 = __p311[0];
char & y3 = __p311[1];
```

Sources: [tests/StructuredBindingsHandler4Test.expect:4-6](), [tests/StructuredBindingsHandler4Test.expect:12-14]()

### 3. Tuple-like Type Decomposition

For tuple-like types, structured bindings are transformed using `std::get<N>()`:

Original code:
```cpp
std::tuple<int, float> t{1, 2.0f};
auto [a, b] = t;
```

C++ Insights transformation:
```cpp
std::tuple<int, float> __foo5 = std::tuple<int, float>(foo);
int && a = std::get<0UL>(static_cast<std::tuple<int, float> &&>(__foo5));
float && b = std::get<1UL>(static_cast<std::tuple<int, float> &&>(__foo5));
```

Sources: [tests/Issue131.expect:5-7](), [tests/StructuredBindingsHandler9Test.expect:5-7]()

## Qualifiers and Special Cases

The handler carefully manages qualifiers (const, volatile, references) to ensure the transformed code maintains the same semantics as the original:

### Const Qualifiers

```cpp
const auto& [fa, fb] = Func();
```

Becomes:
```cpp
const std::tuple<int, float> & __Func18 = Func();
const int & fa = std::get<0UL>(__Func18);
const float & fb = std::get<1UL>(__Func18);
```

Sources: [tests/StructuredBindingsHandler9Test.expect:26-28]()

### Custom Tuple-like Types

C++ Insights also handles custom types that follow the tuple protocol by implementing:
- `std::tuple_size<T>`
- `std::tuple_element<N, T>`
- `get<N>()` function (as member or free function)

```cpp
template<>
struct std::tuple_size<Point> : public std::integral_constant<unsigned long, 2> {};

template<>
struct std::tuple_element<0, Point> { using type = double; };

template<>
struct std::tuple_element<1, Point> { using type = double; };
```

Sources: [tests/StructuredBindingsHandler6Test.expect:11-28](), [tests/StructuredBindingsHandler3Test.expect:89-99]()

### Structured Bindings in Range-Based For Loops

When structured bindings are used in range-based for loops, the handler transforms each iteration:

```cpp
for (auto [s, n] : tuples) { ... }
```

Becomes:
```cpp
for(; std::operator!=(__begin1, __end1); __begin1.operator++()) {
  std::tuple<...> __operator15 = std::tuple<...>(__begin1.operator*());
  std::string && s = std::get<0UL>(static_cast<std::tuple<...> &&>(__operator15));
  int && n = std::get<1UL>(static_cast<std::tuple<...> &&>(__operator15));
  // loop body
}
```

Sources: [tests/TupeInRangeBasedForTest.expect:30-36]()

### Unnamed Structured Bindings

C++ Insights handles unnamed structured bindings just like named ones, giving them generated names:

```cpp
const auto& [t, e] = RET{};
```

Becomes:
```cpp
const RET & __11 = RET{nullptr, 0};
const X & t = __11.x;
const int & e = __11.r;
```

Sources: [tests/UnnamedStructuredBindingTest.expect:12-14]()

## Implementation Details

When the C++ Insights code generator encounters a `DecompositionDecl` in the AST, the structured bindings handler:

1. Creates a temporary or reference variable for the decomposed expression
2. Determines the appropriate access method based on the type (member, array, tuple)
3. Generates code for each binding using the correct access method
4. Preserves all qualifiers (const, volatile, reference) from the original declaration

This transformation accurately reflects how compilers implement the structured bindings feature while making the implicit operations explicit to the user.

Sources: [tests/StructuredBindingsHandler2Test.expect](), [tests/StructuredBindingsHandler3Test.expect](), [tests/StructuredBindingsHandler5Test.expect]()

---

# Page: Coroutines

# Coroutines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [tests/EduCoroutineAllocFailureTest.expect](tests/EduCoroutineAllocFailureTest.expect)
- [tests/EduCoroutineBinaryExprTest.expect](tests/EduCoroutineBinaryExprTest.expect)
- [tests/EduCoroutineCaptureConstTest.expect](tests/EduCoroutineCaptureConstTest.expect)
- [tests/EduCoroutineCoreturnWithCoawaitTest.expect](tests/EduCoroutineCoreturnWithCoawaitTest.expect)
- [tests/EduCoroutineCustomYieldTypeTest.expect](tests/EduCoroutineCustomYieldTypeTest.expect)
- [tests/EduCoroutineFunctionTemplateTest.cpp](tests/EduCoroutineFunctionTemplateTest.cpp)
- [tests/EduCoroutineFunctionTemplateTest.expect](tests/EduCoroutineFunctionTemplateTest.expect)
- [tests/EduCoroutineSuspendNeverBoolTest.expect](tests/EduCoroutineSuspendNeverBoolTest.expect)
- [tests/EduCoroutineSuspendNeverTest.expect](tests/EduCoroutineSuspendNeverTest.expect)
- [tests/EduCoroutineTemplateGeneratorTest.expect](tests/EduCoroutineTemplateGeneratorTest.expect)
- [tests/EduCoroutineVoidTest.expect](tests/EduCoroutineVoidTest.expect)
- [tests/EduCoroutineWithDtorTest.expect](tests/EduCoroutineWithDtorTest.expect)
- [tests/EduCoroutineWithExceptionHandlerTest.expect](tests/EduCoroutineWithExceptionHandlerTest.expect)

</details>



This page describes how C++ Insights transforms C++20 coroutines into more explicit code that reveals their underlying implementation. The coroutine transformation feature exposes the compiler-generated state machine, frame structure, and control flow that would normally be implicit in the coroutine syntax.

## Purpose and Scope

The purpose of the coroutine transformation is to help C++ developers understand what happens "under the hood" when they use coroutines with `co_yield`, `co_await`, and `co_return`. Unlike most other C++ Insights transformations, the coroutine transformation is a hand-coded approximation rather than an exact representation of the compiler's internal transformations, as much of the coroutine machinery is not present in the AST.

For information about general code generation in C++ Insights, see [Core Architecture](#2).

## Overview of Coroutine Transformation

When enabled, the coroutine transformation:

1. Creates an explicit frame structure to store the coroutine state
2. Generates resume and destroy functions for the coroutine
3. Implements the state machine that tracks suspend points
4. Shows how variables captured in the coroutine body are stored in the frame
5. Renders explicit control flow through suspend points using `goto` statements

The transformation reveals the complex machinery needed to implement C++20 coroutines, which is normally hidden from the developer.

```mermaid
flowchart TD
    A["Coroutine Function"]
    B["Frame Structure"]
    C["Resume Function"]
    D["Destroy Function"]
    E["State Management"]
    F["Transformed Output"]
    
    A -->|"Creates"| B
    A -->|"Generates"| C
    A -->|"Generates"| D
    A -->|"Implements"| E
    
    B --> F
    C --> F
    D --> F
    E --> F
    
    subgraph "Coroutine Transformation"
        B
        C
        D
        E
    end
```

Sources: [CoroutinesCodeGenerator.cpp:410-459](), [CodeGenerator.h:531-604]()

## Coroutine Frame Structure

A key aspect of the transformation is exposing the coroutine frame, which is a structure that holds:

1. Function pointers for resuming and destroying the coroutine
2. The coroutine promise object
3. A suspension index to track the current state
4. Local variables from the coroutine body
5. Temporary objects for storing co_await expressions

```mermaid
classDiagram
    class "CoroutineFrame" {
        +void (*resume_fn)(CoroutineFrame*)
        +void (*destroy_fn)(CoroutineFrame*)
        +promise_type __promise
        +int __suspend_index
        +bool __initial_await_suspend_called
        +LocalVariables...
        +SuspendObjects...
    }
```

Sources: [CoroutinesCodeGenerator.cpp:145-165](), [tests/EduCoroutineBinaryExprTest.expect:75-99]()

## The CoroutinesCodeGenerator Class

The `CoroutinesCodeGenerator` class is responsible for generating the transformed coroutine code. It extends the base `CodeGenerator` class with specialized handling for coroutine-specific AST nodes.

```mermaid
classDiagram
    CodeGenerator <|-- CoroutinesCodeGenerator
    
    class CodeGenerator {
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Stmt* stmt)
        +InsertArg(const Decl* decl)
    }
    
    class CoroutinesCodeGenerator {
        -size_t mPosBeforeFunc
        -size_t mSuspendsCount
        -size_t mSuspendsCounter
        -std::string mFrameName
        -CoroutineASTData mASTData
        +InsertArg(const CoroutineBodyStmt*)
        +InsertArg(const CoroutineSuspendExpr*)
        +InsertArg(const CoreturnStmt*)
        +InsertCoroutine(const FunctionDecl&, const CoroutineBodyStmt*)
    }
```

Sources: [CodeGenerator.h:531-604](), [CoroutinesCodeGenerator.cpp:35-410]()

The `CoroutineASTData` structure holds data needed during the transformation process:

```mermaid
classDiagram
    class CoroutineASTData {
        +CXXRecordDecl* mFrameType
        +FieldDecl* mResumeFnField
        +FieldDecl* mDestroyFnField
        +FieldDecl* mPromiseField
        +FieldDecl* mSuspendIndexField
        +FieldDecl* mInitialAwaitResumeCalledField
        +MemberExpr* mInitialAwaitResumeCalledAccess
        +DeclRefExpr* mFrameAccessDeclRef
        +MemberExpr* mSuspendIndexAccess
        +bool mDoInsertInDtor
        +std::vector<const CXXThisExpr*> mThisExprs
    }
```

Sources: [CodeGenerator.h:513-526]()

## The Coroutine Transformation Process

### Frame Structure Generation

The transformation begins by creating a custom structure to represent the coroutine frame. This structure contains:

1. The resume and destroy function pointers
2. The promise object
3. A suspend index to track the current state
4. Local variables from the coroutine body
5. Temporary objects for suspend expressions

```cpp
struct __coroutineName_Frame
{
  void (*resume_fn)(__coroutineName_Frame *);
  void (*destroy_fn)(__coroutineName_Frame *);
  promise_type __promise;
  int __suspend_index;
  bool __initial_await_suspend_called;
  // Local variables
  // Suspend expressions
};
```

Sources: [CoroutinesCodeGenerator.cpp:145-165](), [tests/EduCoroutineBinaryExprTest.expect:75-99]()

### Frame Allocation and Initialization

The transformation shows how the coroutine frame is:

1. Allocated using `operator new`
2. Initialized with the coroutine parameters and local variables
3. Set up with function pointers for resume and destroy operations

This allocation code is generated at the beginning of the transformed coroutine function.

Sources: [CoroutinesCodeGenerator.cpp:410-459](), [tests/EduCoroutineBinaryExprTest.expect:101-128]()

### State Machine Implementation

The resume function implements the coroutine state machine with:

1. A switch statement to jump to the appropriate resume point
2. Labels for each suspend point
3. Code to check if a suspension is necessary
4. Error handling for exceptions

```mermaid
stateDiagram-v2
    [*] --> Suspended_0
    Suspended_0 --> Running_initial: resume
    Running_initial --> Suspended_1: co_await initial_suspend
    Suspended_1 --> Running_body: resume
    Running_body --> Suspended_2: co_yield/co_await
    Suspended_2 --> Running_body: resume
    Running_body --> Final_suspend: co_return
    Final_suspend --> Suspended_final: co_await final_suspend
    Suspended_final --> [*]: destroy
```

Sources: [CoroutinesCodeGenerator.cpp:130-189](), [tests/EduCoroutineBinaryExprTest.expect:130-236]()

### Resume Function Generation

The resume function contains:

1. A switch statement to handle different suspend states
2. Error handling through try/catch blocks
3. Code for the initial and final suspend points
4. The transformed coroutine body with explicit suspension handling

Sources: [CoroutinesCodeGenerator.cpp:130-189](), [tests/EduCoroutineBinaryExprTest.expect:130-236]()

### Destroy Function Generation

The destroy function:

1. Destroys objects with destructors in the frame
2. Deallocates the frame memory

Sources: [CoroutinesCodeGenerator.cpp:228-236](), [tests/EduCoroutineBinaryExprTest.expect:228-236]()

## Handling Special Cases

### Capture and This Expression

The transformation handles capture of variables and `this` pointers by:

1. Adding them as member variables to the frame structure
2. Transforming references to these variables in the coroutine body
3. Ensuring proper initialization and lifetime management

Sources: [CoroutinesCodeGenerator.cpp:266-276](), [tests/EduCoroutineCaptureConstTest.expect]()

### co_await Expressions

For `co_await` expressions, the transformation:

1. Creates temporary variables to store the awaitable object
2. Shows the three-phase await sequence: await_ready, await_suspend, await_resume
3. Manages state transitions for suspension

Sources: [CoroutinesCodeGenerator.cpp:320-341](), [tests/EduCoroutineCoreturnWithCoawaitTest.expect:276-298]()

### co_yield Expressions

For `co_yield` expressions, the transformation:

1. Shows the call to promise.yield_value()
2. Implements the suspension using the generated code
3. Sets up the state for resumption

Sources: [tests/EduCoroutineBinaryExprTest.expect:160-169]()

### co_return Statements

For `co_return` statements, the transformation:

1. Shows the call to promise.return_value() or promise.return_void()
2. Jumps to the final suspension point

Sources: [tests/EduCoroutineBinaryExprTest.expect:166-167](), [tests/EduCoroutineVoidTest.expect:242]()

## Enabling Coroutine Transformation

The coroutine transformation can be enabled with the `-edu-show-coroutine-transformation` command-line option. When enabled, a message is displayed at the top of the output indicating that this is a hand-coded transformation that approximates what the compiler does.

```cpp
/*************************************************************************************
 * NOTE: The coroutine transformation you've enabled is a hand coded transformation! *
 *       Most of it is _not_ present in the AST. What you see is an approximation.   *
 *************************************************************************************/
```

Sources: [Insights.cpp:260-267](), [tests/EduCoroutineBinaryExprTest.expect:1-4]()

## Implementation Details

### CoroutineASTTransformer

The `CoroutineASTTransformer` class is responsible for transforming the AST of a coroutine body by:

1. Moving local variables to the coroutine frame
2. Replacing references to these variables with member accesses
3. Handling special expressions like `this` in member coroutines

```mermaid
classDiagram
    class CoroutineASTTransformer {
        -StmtsContainer mBodyStmts
        -Stmt* mPrevStmt
        -CoroutineASTData& mASTData
        -size_t& mSuspendsCount
        -llvm::DenseMap<VarDecl*, MemberExpr*> mVarNamePrefix
        +Visit(Stmt* stmt)
        +VisitDeclRefExpr(DeclRefExpr* stmt)
        +VisitDeclStmt(DeclStmt* stmt)
        +VisitCXXThisExpr(CXXThisExpr* stmt)
        +VisitCoawaitExpr(CoawaitExpr* stmt)
        +VisitCoroutineBodyStmt(CoroutineBodyStmt* stmt)
    }
```

Sources: [CoroutinesCodeGenerator.cpp:108-407]()

### State Tracking

The coroutine transformation keeps track of:

1. The current suspend state using an index
2. Whether the initial_await_suspend was called (for exception handling)
3. Suspend point locations for generating resume labels

These elements are essential for maintaining the coroutine's state across suspensions.

Sources: [CoroutinesCodeGenerator.cpp:130-150](), [tests/EduCoroutineBinaryExprTest.expect:135-144]()

## Examples

The transformation renders different types of coroutines transparently:

1. Generator coroutines using `co_yield`
2. Asynchronous coroutines using `co_await`
3. Simple coroutines with `co_return`

Each is transformed into the underlying state machine representation.

Sources: [tests/EduCoroutineBinaryExprTest.expect](), [tests/EduCoroutineCoreturnWithCoawaitTest.expect](), [tests/EduCoroutineCustomYieldTypeTest.expect]()

## Limitations

As a hand-coded transformation, the coroutine transformation has some limitations:

1. It provides an approximation rather than an exact representation of compiler internals
2. Some compiler-specific optimizations may not be accurately represented
3. It focuses on the conceptual model rather than exact implementation details

The transformation is primarily educational, helping developers understand the coroutine model rather than showing exactly how a specific compiler would implement it.

Sources: [Insights.cpp:260-267](), [tests/EduCoroutineBinaryExprTest.expect:1-4]()

---

# Page: Lambda Expressions

# Lambda Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CodeGenerator.cpp](CodeGenerator.cpp)
- [CodeGenerator.h](CodeGenerator.h)
- [CoroutinesCodeGenerator.cpp](CoroutinesCodeGenerator.cpp)
- [DPrint.cpp](DPrint.cpp)
- [DPrint.h](DPrint.h)
- [Insights.cpp](Insights.cpp)
- [InsightsHelpers.cpp](InsightsHelpers.cpp)
- [InsightsHelpers.h](InsightsHelpers.h)
- [InsightsStrCat.h](InsightsStrCat.h)
- [OutputFormatHelper.h](OutputFormatHelper.h)
- [tests/CharLiteralTest.expect](tests/CharLiteralTest.expect)
- [tests/Class2Test.expect](tests/Class2Test.expect)
- [tests/ClassOperatorHandler2Test.expect](tests/ClassOperatorHandler2Test.expect)
- [tests/ClassOperatorHandler9Test.expect](tests/ClassOperatorHandler9Test.expect)
- [tests/ClassOperatorHandlerTest.expect](tests/ClassOperatorHandlerTest.expect)
- [tests/ClassTest.expect](tests/ClassTest.expect)
- [tests/EduCoroutineFunctionTemplateTest.cpp](tests/EduCoroutineFunctionTemplateTest.cpp)
- [tests/EduCoroutineFunctionTemplateTest.expect](tests/EduCoroutineFunctionTemplateTest.expect)
- [tests/EduLifeTimeTest10.expect](tests/EduLifeTimeTest10.expect)
- [tests/Issue522.cpp](tests/Issue522.cpp)
- [tests/Issue522.expect](tests/Issue522.expect)
- [tests/Issue620.cpp](tests/Issue620.cpp)
- [tests/Issue620.expect](tests/Issue620.expect)
- [tests/NRVOHandlerTest.expect](tests/NRVOHandlerTest.expect)
- [tests/StaticHandler4Test.expect](tests/StaticHandler4Test.expect)
- [tests/StaticHandler5Test.expect](tests/StaticHandler5Test.expect)
- [tests/StaticHandler6Test.expect](tests/StaticHandler6Test.expect)
- [tests/StaticHandlerTest.expect](tests/StaticHandlerTest.expect)
- [tests/StaticInLambdaTest.expect](tests/StaticInLambdaTest.expect)
- [tests/StructuredBindingsHandler3Test.ccerr](tests/StructuredBindingsHandler3Test.ccerr)
- [tests/TypeIdInTemplateTest.cpp](tests/TypeIdInTemplateTest.cpp)
- [tests/TypeIdInTemplateTest.expect](tests/TypeIdInTemplateTest.expect)
- [tests/autoRefAndConstTest.expect](tests/autoRefAndConstTest.expect)

</details>



## Purpose and Scope

This document explains how C++ Insights transforms lambda expressions from their concise C++ syntax into their equivalent expanded form as anonymous classes. This transformation reveals the compiler's internal implementation of lambdas, showing how captures, parameters, and the lambda body are represented in standard C++ constructs. The transformation process is primarily handled by the `LambdaCodeGenerator` and related classes.

For information about the transformation of templates that may contain lambdas, see [Template Handling](#4.1).

## Lambda Transformation Process

### Overview

When C++ Insights encounters a lambda expression in the AST, it transforms it into an anonymous class (closure type) with:
- Member variables for captures
- Constructors to initialize captures
- An `operator()` method containing the lambda's body

The transformation is managed by the `CodeGenerator::HandleLambdaExpr` method.

```mermaid
flowchart TD
    A["Lambda Expression"] --> B["Generate Anonymous Class Name"]
    B --> C["Process Captures"]
    C --> D["Create Member Variables"]
    C --> E["Create Constructor"]
    F["Process Lambda Body"] --> G["Create operator() Method"]
    G --> H["Apply const qualifier"]
    G --> I["Set Return Type"]
    J["Create Lambda Instance"] --> K["Replace Lambda Expression"]
```

Sources: [CodeGenerator.cpp:422-425](), [InsightsHelpers.cpp:271-275]()

### Anonymous Class Generation

For each lambda, C++ Insights:

1. Generates a unique class name based on the lambda's source location using `GetLambdaName`
2. Creates member variables for captured variables
3. Implements constructors to initialize these captures
4. Transforms the lambda body into an `operator()` method
5. Adds appropriate return type and `const` qualification (unless `mutable`)

This transformation reveals the object model that compilers use to implement lambdas internally.

Sources: [InsightsHelpers.cpp:271-275](), [CodeGenerator.cpp:597-619]()

## Capture Transformation

Different types of lambda captures are handled in specific ways:

```mermaid
classDiagram
    class LambdaCapture {
        <<interface>>
    }
    
    class ByValueCapture {
        "Member variable T x"
        "Copy in constructor"
    }
    
    class ByReferenceCapture {
        "Member variable T& x"
        "Reference in constructor"
    }
    
    class InitCapture {
        "Member variable T x"
        "Initialize with expression"
        "Special handling in constructor"
    }
    
    class ThisCapture {
        "Member variable containing_class* __this"
        "Special access to class members"
    }
    
    LambdaCapture <|-- ByValueCapture
    LambdaCapture <|-- ByReferenceCapture
    LambdaCapture <|-- InitCapture
    LambdaCapture <|-- ThisCapture
```

### By Value Captures

Captures like `[x]` become member variables in the lambda class with values copied in the constructor.

### By Reference Captures

Captures like `[&y]` become reference member variables that refer to the original variables.

### Init Captures (C++14)

Init captures like `[z = x + y]` involve special handling through the `LambdaInitCaptureCodeGenerator` class which manages the initialization of the capture.

### `this` Capture

The `this` capture (`[this]` or `[*this]`) is handled specially by `GetFieldDeclNameForLambda`. When `this` is captured, a member variable named `__this` (or similar) is created to provide access to the containing class's members.

Sources: [CodeGenerator.cpp:198-228](), [CodeGenerator.cpp:597-619]()

## Lambda Code Generation Components

### Core Classes

| Class | Purpose |
|-------|---------|
| `LambdaCodeGenerator` | Specialized code generator for lambda expressions |
| `LambdaHelper` | Manages buffering lambda code and tracking state |
| `LambdaScopeHandler` | Manages lambda scopes and nesting |
| `LambdaInitCaptureCodeGenerator` | Handles lambda init captures |
| `LambdaNameOnlyCodeGenerator` | Handles cases where only the lambda name is needed |

Sources: [CodeGenerator.h:121-163](), [CodeGenerator.h:407-421](), [CodeGenerator.h:464-473]()

### Lambda Code Generation Architecture

```mermaid
classDiagram
    class CodeGenerator {
        +HandleLambdaExpr(LambdaExpr*, LambdaHelper&)
        +LambdaStackType mLambdaStack
        +LambdaScopeHandler
    }
    
    class LambdaCodeGenerator {
        +InsertArg(CXXThisExpr*)
        +mCapturedThisAsCopy bool
    }
    
    class LambdaHelper {
        +LambdaCallerType mLambdaCallerType
        +OutputFormatHelper mLambdaOutputFormatHelper
        +finish()
        +buffer()
        +insertInits()
    }
    
    class LambdaScopeHandler {
        +LambdaScopeHandler(stack, helper, type)
        -GetBuffer()
        -LambdaStackType& mStack
    }
    
    class LambdaInitCaptureCodeGenerator {
        +InsertArg(DeclRefExpr*)
        -std::string_view mVarName
    }
    
    CodeGenerator <|-- LambdaCodeGenerator
    CodeGenerator <|-- LambdaInitCaptureCodeGenerator
    CodeGenerator *-- LambdaHelper : "manages"
    CodeGenerator *-- LambdaScopeHandler : "creates via macro"
    LambdaScopeHandler o-- LambdaHelper : "contains"
```

Sources: [CodeGenerator.h:121-163](), [CodeGenerator.h:407-421](), [CodeGenerator.cpp:241-278]()

### Lambda Stack Management

C++ Insights uses a stack of `LambdaHelper` instances to handle nested lambdas properly. The `LAMBDA_SCOPE_HELPER` macro creates a `LambdaScopeHandler` on the stack, which pushes a new `LambdaHelper` onto the lambda stack when created and pops it when destroyed.

This mechanism ensures that:
1. Nested lambdas are properly handled
2. Lambda class definitions are placed at the appropriate scope level
3. Lambda captures work correctly across nested scopes

Sources: [CodeGenerator.cpp:28-38](), [CodeGenerator.cpp:241-278]()

## Special Cases

### Generic Lambdas (C++14)

Generic lambdas with `auto` parameters become templates in the transformed code. C++ Insights makes this explicit by showing the template nature of the `operator()` method.

### Mutable Lambdas

Lambdas marked as `mutable` have non-const `operator()` methods in the transformed code, showing that they're allowed to modify their captures.

### Lambda Return Types

C++ Insights handles both auto-deduced return types and explicitly specified return types (with trailing return syntax). For lambdas within templates, it also handles dependent return types correctly.

### Lambda in Decltype Contexts

The `P0315Visitor` class is used to handle lambdas that appear within `decltype` expressions, which is a special case introduced by C++17 (P0315R4).

Sources: [CodeGenerator.cpp:231-238](), [InsightsHelpers.h:359-379]()

## Lambda Naming Convention

Lambda classes are named according to their source location using `GetLambdaName`:

```cpp
// Example lambda at line 42, column 15
auto lambda = []() { return 42; };

// Transformed to class named:
class __lambda_42_15 {
    // ...
};
```

This naming convention ensures each lambda gets a unique identifier while preserving information about its original location.

Sources: [InsightsHelpers.cpp:271-275]()

## Integration with Other Features

Lambda expressions interact with many other C++ features:

1. **Templates**: Lambdas inside templates are expanded for each template instantiation
2. **Structured Bindings**: Lambdas can capture structured bindings
3. **Coroutines**: Lambdas can be used within coroutines
4. **Decltype**: Special handling for lambdas in `decltype` expressions via `P0315Visitor`

C++ Insights handles these interactions by coordinating between different transformation components.

## Conclusion

C++ Insights' lambda transformation provides valuable insights into:
- How captures are implemented (by value, by reference, initialization captures)
- The lifetime and scope of lambda closures
- The object model compilers use to implement lambdas
- The true cost of different types of lambdas and captures

This transformation helps developers better understand the memory layout, performance implications, and semantics of lambda expressions in C++.

Sources: [CodeGenerator.h:464-473](), [CodeGenerator.cpp:422-425](), [InsightsHelpers.cpp:271-275]()

---

# Page: Lifetime Management

# Lifetime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifetimeTracker.cpp](LifetimeTracker.cpp)
- [tests/EduCfrontOverloadTest.expect](tests/EduCfrontOverloadTest.expect)
- [tests/EduCfrontTest11.expect](tests/EduCfrontTest11.expect)
- [tests/EduCfrontTest12.expect](tests/EduCfrontTest12.expect)
- [tests/EduLifeTimeTest12.cpp](tests/EduLifeTimeTest12.cpp)
- [tests/EduLifeTimeTest12.expect](tests/EduLifeTimeTest12.expect)
- [tests/EduLifeTimeTest13.cpp](tests/EduLifeTimeTest13.cpp)
- [tests/EduLifeTimeTest13.expect](tests/EduLifeTimeTest13.expect)
- [tests/StaticHandler4Test.expect](tests/StaticHandler4Test.expect)
- [tests/StaticHandler5Test.expect](tests/StaticHandler5Test.expect)
- [tests/StaticHandler6Test.expect](tests/StaticHandler6Test.expect)
- [tests/StaticHandlerTest.expect](tests/StaticHandlerTest.expect)
- [tests/StaticInLambdaTest.expect](tests/StaticInLambdaTest.expect)
- [tests/autoRefAndConstTest.expect](tests/autoRefAndConstTest.expect)

</details>



## Purpose and Scope

This document describes the lifecycle tracking and management system in C++ Insights, which makes implicit object destruction and lifetime behavior explicit in the transformed output. The lifetime management system is responsible for tracking when objects enter scope, when they should be destroyed, and inserting appropriate destructor calls in the transformed code.

The system is particularly useful for understanding temporary object lifetimes, static initialization, and the interaction between scope and destruction in C++.

Sources: [LifetimeTracker.cpp:1-169]()

## Core Components

### LifetimeTracker Class

At the heart of the lifetime management system is the `LifetimeTracker` class, which is responsible for:

1. Tracking objects as they enter and exit scope
2. Managing scope hierarchy
3. Inserting destructor calls at appropriate points
4. Handling special cases like arrays and reference lifetime extension

```mermaid
classDiagram
    class LifetimeTracker {
        -std::vector~LifetimeEntry~ objects
        -int scopeCounter
        +StartScope(bool funcStart)
        +EndScope(OutputFormatHelper& ofm, bool coveredByReturn)
        +Add(const VarDecl* decl)
        +AddExtended(const VarDecl* decl, const ValueDecl* extending)
        +Return(OutputFormatHelper& ofm)
        -InsertDtorCall(const VarDecl* vd, OutputFormatHelper& ofm)
        -removeTop()
    }

    class LifetimeEntry {
        +const VarDecl* item
        +FuncStart funcStart
        +int scope
    }

    LifetimeTracker o-- LifetimeEntry : contains
```

Sources: [LifetimeTracker.cpp:22-169]()

### Integration with Code Generator

The lifetime tracker works alongside the main `CodeGenerator` to add destructor calls at appropriate points during code generation. It's part of the feature handlers that enhance the output of C++ Insights.

```mermaid
flowchart TD
    A["C++ Source Code"] -->|"Parsing"| B["Clang AST"]
    B -->|"Processing"| C["CodeGenerator"]
    C -->|"Uses"| D["LifetimeTracker"]
    D -->|"Tracks"| E["Object Lifetimes"]
    D -->|"Outputs"| F["Explicit Destructor Calls"]
    F -->|"Added to"| G["Transformed Code"]
    
    subgraph "Lifetime Management System"
        D
        E
        H["StartScope()"]
        I["Add()"]
        J["EndScope()"]
        K["Return()"]
        
        D --> H
        D --> I
        D --> J
        D --> K
    end
```

Sources: [LifetimeTracker.cpp:1-169]()

## Tracking Object Lifetimes

### Scope Tracking

The lifetime tracker maintains a hierarchical structure of scopes and the objects declared in each scope:

1. When a new scope begins (e.g., entering a block), `StartScope()` is called
2. As variables are declared, they're registered with `Add()`
3. When a scope ends, `EndScope()` inserts appropriate destructor calls

```mermaid
sequenceDiagram
    participant CG as "CodeGenerator"
    participant LT as "LifetimeTracker"
    participant OFH as "OutputFormatHelper"
    
    Note over CG, LT: Beginning of scope
    CG->>LT: StartScope(funcStart)
    
    Note over CG, LT: Variable declaration
    CG->>LT: Add(varDecl)
    
    Note over CG, LT: More variables...
    
    Note over CG, LT: End of scope
    CG->>LT: EndScope(ofm, coveredByReturn)
    LT->>OFH: InsertDtorCall(varDecl, ofm)
    LT->>LT: removeTop()
```

Sources: [LifetimeTracker.cpp:23-31](), [LifetimeTracker.cpp:46-58](), [LifetimeTracker.cpp:142-166]()

### Tracking Extended Lifetimes

Some objects have their lifetimes extended beyond their natural scope. The `AddExtended()` method handles this case, ensuring destructor calls happen at the right time for these objects:

```mermaid
flowchart LR
    A["Add()"] --> B["Regular Variable Tracking"]
    C["AddExtended()"] --> D["Lifetime Extended Objects"]
    D --> E["Find extending VarDecl"]
    E --> F["Insert after extending VarDecl"]
```

Sources: [LifetimeTracker.cpp:34-42]()

## Destructor Call Insertion

The lifetime tracker inserts destructor calls at appropriate points in the transformed code:

### For Regular Objects

For objects with trivial destruction, a comment is inserted:
```
/* objectName // lifetime ends here */
```

For objects with non-trivial destruction, an actual destructor call is inserted.

### For Arrays

The system handles arrays by inserting destructor calls for each element in reverse order.

### Special Handling for Return Statements

The `Return()` method inserts destructor calls for all objects in the current scope when a return statement is encountered.

Sources: [LifetimeTracker.cpp:61-100](), [LifetimeTracker.cpp:103-128]()

## Static Object Handling

C++ Insights shows the implementation details of static object initialization, including:

1. Thread-safe initialization with guards
2. Placement new for object construction
3. Optional exception handling
4. Registration of destructors with `__cxa_atexit`

```mermaid
flowchart TD
    A["Static Variable"] -->|"Transformed to"| B["Guard Variable"]
    A -->|"Transformed to"| C["Storage Array"]
    
    B -->|"Check"| D["Already Initialized?"]
    D -->|"No"| E["Lock Guard"]
    E -->|"Construct"| F["Placement new"]
    F -->|"Set"| G["Guard = true"]
    G -->|"Release"| H["Release Guard"]
    
    D -->|"Yes"| I["Return Object Reference"]
    H --> I
```

Sources: [tests/StaticHandlerTest.expect:38-55](), [tests/StaticHandler4Test.expect:21-43](), [tests/StaticHandler6Test.expect:17-34]()

## Examples

### Regular Object Lifetime

When an object goes out of scope, the lifetime tracker inserts destructor calls:

```cpp
{
  SomeClass obj;
  // ...
} // obj's destructor is called here
```

In C++ Insights, this becomes:

```cpp
{
  SomeClass obj;
  // ...
  obj.~SomeClass(); // or a comment for trivial destruction
}
```

### Temporary Object Lifetime

Temporary objects are given names and their destructors are called at the appropriate points:

```cpp
S a { 1, {2,3} };
```

Becomes:

```cpp
int __temporary10_13 = 2;
int __temporary10_15 = 3;
const std::pair<int, int> __temporary10_16 = std::pair<int, int>{__temporary10_13, __temporary10_15};
S a = {1, __temporary10_16};
/* __temporary10_15 // lifetime ends here */
/* __temporary10_13 // lifetime ends here */
// ...
/* __temporary10_16 // lifetime ends here */
/* a // lifetime ends here */
```

Sources: [tests/EduLifeTimeTest12.expect:16-32](), [tests/EduLifeTimeTest13.expect:52-61]()

### Static Object Lifetime

For static objects, the lifetime tracker shows the thread-safe initialization mechanism:

```cpp
Singleton & Singleton::Instance()
{
  static Singleton instance;
  return instance;
}
```

Becomes:

```cpp
Singleton & Singleton::Instance()
{
  static uint64_t __singletonGuard;
  alignas(Singleton) static char __singleton[sizeof(Singleton)];
  
  if((__singletonGuard & 255) == 0) {
    if(__cxa_guard_acquire(&__singletonGuard)) {
      new (&__singleton)Singleton();
      __singletonGuard = true;
      __cxa_guard_release(&__singletonGuard);
      /* __cxa_atexit(Singleton::~Singleton, &__singleton, &__dso_handle); */
    } 
  } 
  
  return *reinterpret_cast<Singleton*>(__singleton);
}
```

Sources: [tests/StaticHandlerTest.expect:38-55](), [tests/StaticInLambdaTest.expect:38-55]()

## Configuration Options

The lifetime tracking system can be configured through the `InsightsOptions` object, particularly with the `ShowLifetime` option. When enabled, destructor calls are inserted in the transformed code.

There's also an educational mode activated with the `-edu-show-lifetime` command line option, which provides more detailed output about object lifetimes.

Sources: [LifetimeTracker.cpp:24-25](), [LifetimeTracker.cpp:46-47](), [tests/EduLifeTimeTest12.cpp:1](), [tests/EduLifeTimeTest13.cpp:1]()

## Integration with Other C++ Insights Components

The lifetime management system interacts with several other components of C++ Insights:

```mermaid
flowchart TD
    A["CodeGenerator"] -->|"Uses"| B["LifetimeTracker"]
    B -->|"Uses"| C["OutputFormatHelper"]
    B -->|"Examines"| D["VarDecl"]
    B -->|"Calls"| E["InsertArg"]
    
    F["InsightsOptions"] -->|"Configures"| B
    G["ASTHelpers"] -->|"Provides utilities for"| B
    H["CodeGeneratorVariant"] -->|"Created by"| B
    
    subgraph "Feature Handlers"
        B
        I["TemplateHandler"]
        J["LambdaCodeGenerator"]
        K["CoroutinesCodeGenerator"]
    end
```

Sources: [LifetimeTracker.cpp:10-14](), [LifetimeTracker.cpp:61-100]()

## Performance Considerations

The lifetime tracking system adds additional processing to the code generation phase, but most operations are linear in the number of variables in each scope. The only potentially costly operation is searching for extending variables in `AddExtended()`, but this is still expected to be efficient in practice since most functions don't have a large number of variables.

Sources: [LifetimeTracker.cpp:34-42]()

---

# Page: Global Variables

# Global Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Insights.h](Insights.h)
- [tests/AlignAsTest.cpp](tests/AlignAsTest.cpp)
- [tests/AlignAsTest.expect](tests/AlignAsTest.expect)
- [tests/AttributesTest.cpp](tests/AttributesTest.cpp)
- [tests/AttributesTest.expect](tests/AttributesTest.expect)
- [tests/AutoHandlerTest.expect](tests/AutoHandlerTest.expect)
- [tests/ForStmtMultipleInitsTest.expect](tests/ForStmtMultipleInitsTest.expect)
- [tests/ForStmtWithLambdaInInitTest.expect](tests/ForStmtWithLambdaInInitTest.expect)
- [tests/Issue311.cpp](tests/Issue311.cpp)
- [tests/Issue311.expect](tests/Issue311.expect)
- [tests/Issue45Example.expect](tests/Issue45Example.expect)
- [tests/Issue45Example11.expect](tests/Issue45Example11.expect)
- [tests/Issue45ExampleFor2While.expect](tests/Issue45ExampleFor2While.expect)
- [tests/Issue682.cpp](tests/Issue682.cpp)
- [tests/Issue682.expect](tests/Issue682.expect)
- [tests/RangeForStmtHandler6Test.expect](tests/RangeForStmtHandler6Test.expect)

</details>



This page documents how C++ Insights handles and transforms global variables in the source code. The focus is on how the tool represents global variables in its transformed output and the tracking mechanisms used for global state management in the codebase.

## Overview of Global Variable Handling

C++ Insights tracks global variables and related constructs through a global state management system. This system ensures proper header inclusions and function declarations are inserted in the transformed output when specific global constructs are encountered in the source code.

Sources: [Insights.h:38-71]()

## GlobalInserts Enum

The primary mechanism for tracking global variables and related requirements is the `GlobalInserts` enum defined in the `clang::insights` namespace. This enum keeps track of headers that need to be included and functions that need to be forward-declared in the transformed output.

```mermaid
classDiagram
    class "GlobalInserts" {
        +HeaderNew
        +HeaderException
        +HeaderUtility
        +HeaderStddef
        +HeaderAssert
        +HeaderStdlib
        +FuncCxaStart
        +FuncCxaAtExit
        +FuncMalloc
        +FuncFree
        +FuncMemset
        +FuncMemcpy
        +FuncCxaVecNew
        +FuncCxaVecCtor
        +FuncCxaVecDel
        +FuncCxaVecDtor
        +FuncVtableStruct
        +FuncCxaPureVirtual
        +MAX
    }
```

The enum is categorized into two main sections:
1. Headers that need to be included
2. Functions that need to be forward-declared

For example, when a local static variable is detected in the translation unit, the `HeaderNew` flag is set to ensure that the `<new>` header is included in the output for placement-new operations.

Sources: [Insights.h:38-66]()

## Global State Management Functions

The C++ Insights codebase provides functions to access global state and modify the global inserts tracking:

```mermaid
flowchart TD
    A["Client Code"] -->|"Calls"| B["EnableGlobalInsert(GlobalInserts)"]
    B -->|"Marks Required"| C["Global State"]
    D["Code Generator"] -->|"Checks"| C
    D -->|"Inserts Required Headers/Functions"| E["Transformed Output"]
    
    F["GetInsightsOptions()"] -->|"Access"| G["Global Command Line Options"]
    H["GetGlobalAST()"] -->|"Access"| I["Clang AST Context"]
    J["GetGlobalCI()"] -->|"Access"| K["Compiler Instance"]
```

The key functions include:
- `EnableGlobalInsert(GlobalInserts)` - Enables a specific global insert requirement
- `GetInsightsOptions()` - Provides access to global command line options
- `GetGlobalAST()` - Provides access to the Clang AST context
- `GetGlobalCI()` - Provides access to the Compiler Instance

Sources: [Insights.h:26-37](), [Insights.h:69-70]()

## Global Variable Transformation Examples

When C++ Insights transforms code with global variables, it preserves their attributes and initialization details. The following are examples of how global variables are represented in the transformed output:

### Aligned Global Variables

For global variables with alignment requirements, C++ Insights preserves the alignment attributes in the output:

```mermaid
flowchart LR
    A["Source: alignas(128) char alignedArray[128];"] --> B["Transformation Process"]
    B --> C["Output: alignas(128) char alignedArray[128];"]
```

Sources: [tests/AlignAsTest.expect:7-7](), [tests/AlignAsTest.cpp:6-6]()

### Global Variables with Attributes

Attributes applied to global variables are preserved in the transformed output:

```mermaid
flowchart LR
    A["Source Code with Attributes"] --> B["C++ Insights"]
    B --> C["Transformed Code with Preserved Attributes"]
    
    subgraph "Attribute Examples"
        D["[[maybe_unused]]"]
        E["[[nodiscard]]"]
        F["[[deprecated]]"]
        G["[[no_unique_address]]"]
    end
```

Sources: [tests/AttributesTest.cpp:2-57](), [tests/AttributesTest.expect:3-41]()

## Interaction with Command Line Options

The handling of global variables can be influenced by command line options defined in the `InsightsOptions` struct:

```mermaid
classDiagram
    class "InsightsOptions" {
        +bool option1
        +bool option2
        +...
    }
    
    note for InsightsOptions "Defined using the INSIGHTS_OPT macro and InsightsOptions.def"
```

These options control various aspects of the transformation process, including how global variables are represented in the output.

Sources: [Insights.h:19-23]()

## Global Variable Detection in the Code Generator

The Code Generator component of C++ Insights detects global variables during AST traversal and applies transformations according to the variable's characteristics:

```mermaid
sequenceDiagram
    participant "AST Traversal" as AST
    participant "Code Generator" as CG
    participant "Global State" as GS
    participant "Output Format Helper" as OFH
    
    AST->>CG: Visit variable declaration
    CG->>CG: Determine if global
    CG->>GS: EnableGlobalInsert if needed
    CG->>OFH: Format and output variable
```

When a global variable requires special handling (such as a static local variable that uses placement-new), the code generator enables the appropriate GlobalInserts flags to ensure necessary headers and functions are included in the output.

Sources: [Insights.h:69-70]()

## Global Variables in C++ Insights Transformed Examples

Looking at test examples, we can see how C++ Insights handles global variables in various contexts:

1. Simple global variables maintain their original declaration
2. Global variables with attributes preserve those attributes
3. Aligned global variables maintain their alignment specifications

Here's a conceptual representation of how various global variable types are transformed:

```mermaid
flowchart TD
    subgraph "Input Code"
        A["alignas(16) struct {...]"]
        B["static int var = 5;"]
        C["[[nodiscard]] int func();"]
    end
    
    subgraph "C++ Insights Transformation"
        D["alignas(16) struct {...]"]
        E["static int var = 5;"]
        F["[[nodiscard(\"\")]] int func();"]
    end
    
    A --> D
    B --> E
    C --> F
```

Sources: [tests/Issue311.expect:1-4](), [tests/AlignAsTest.expect:7-7](), [tests/AttributesTest.expect:3-14]()

## Relationship to Other C++ Insights Features

Global variables interact with other features of C++ Insights:

```mermaid
flowchart LR
    A["Global Variables"] --> B["Templates"]
    A --> C["Lambdas"]
    A --> D["Lifetime Management"]
    
    subgraph "Key Interactions"
        E["Global Variable Initialization"]
        F["Static Lifetime Variables"]
        G["Thread Local Storage"]
        H["Global Lambda Captures"]
    end
```

For information about how global variables interact with lifetime management, see [Lifetime Management](#4.5).

Sources: [Insights.h:42-44]()

## Conclusion

The Global Variables handling in C++ Insights focuses on preserving the attributes and semantics of global variables while making their behavior explicit in the transformed output. Through the `GlobalInserts` enum and related functions, C++ Insights tracks when additional headers or function declarations are needed to support the transformed code.

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitpod.yml](.gitpod.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [ClangCompat.h](ClangCompat.h)
- [Readme.md](Readme.md)
- [codecov.yml](codecov.yml)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [docs/header.html](docs/header.html)
- [docs/style.css](docs/style.css)
- [scripts/llvm-coverage.py](scripts/llvm-coverage.py)
- [scripts/prepare-release.py](scripts/prepare-release.py)
- [tests/Readme.md](tests/Readme.md)
- [tests/runTest.py](tests/runTest.py)
- [version.h.in](version.h.in)

</details>



This page documents the build system and continuous integration/continuous deployment (CI/CD) pipeline for C++ Insights. It covers how the project is built, tested, and deployed, including the CMake build configuration, GitHub Actions workflows, and testing infrastructure.

## Build System Overview

C++ Insights uses CMake as its build system generator, enabling cross-platform builds. The project can be built either as a standalone project or inside the LLVM source tree.

```mermaid
flowchart TD
    A["Source Code"] -->|"Configured by"| B["CMakeLists.txt"]
    B -->|"Generates"| C["Build System"]
    C -->|"Builds"| D["insights executable"]
    
    subgraph "Build Options"
        E1["INSIGHTS_STRIP - Strip binary"]
        E2["INSIGHTS_STATIC - Static linking"]
        E3["INSIGHTS_COVERAGE - Code coverage"]
        E4["DEBUG - Debug build"]
        E5["INSIGHTS_USE_LIBCPP - Use libc++"]
        E6["INSIGHTS_TIDY - Run clang-tidy"]
    end
    
    subgraph "Build Dependencies"
        F1["LLVM"]
        F2["Clang"]
        F3["clangTooling"]
        F4["clangASTMatchers"]
    end
    
    B --> E1
    B --> E2
    B --> E3
    B --> E4
    B --> E5
    B --> E6
    
    F1 -->|"Required by"| C
    F2 -->|"Required by"| C
    F3 -->|"Required by"| C
    F4 -->|"Required by"| C
```

Sources: [CMakeLists.txt:1-860](), [Readme.md:117-182]()

### Build Configuration

The build is configured through CMake, which handles platform differences, compiler options, and dependencies. The minimum required CMake version is 3.20.

#### Key Build Options

| Option | Description | Default | 
|--------|-------------|---------|
| INSIGHTS_STRIP | Strip insights binary after build | ON |
| INSIGHTS_STATIC | Use static linking | OFF |
| INSIGHTS_COVERAGE | Enable code coverage | OFF |
| DEBUG | Enable debug build | OFF |
| INSIGHTS_TIDY | Run clang-tidy | OFF |
| INSIGHTS_IWYU | Run include-what-you-use | OFF |
| INSIGHTS_USE_LIBCPP | Use libc++ instead of libstdc++ | OFF |
| INSIGHTS_USE_SYSTEM_INCLUDES | Elevate includes to system includes | ON |

Sources: [CMakeLists.txt:15-31](), [CMakeLists.txt:164-174]()

### Building Inside vs. Outside LLVM

C++ Insights can be built either inside the LLVM source tree (as part of the Clang tools) or as a standalone project. The build process differs slightly for each approach.

#### Building Outside LLVM

When building outside the LLVM tree, the build system needs to find a Clang installation in the search path:

```bash
git clone https://github.com/andreasfertig/cppinsights.git
mkdir build && cd build
cmake -G"Ninja" ../cppinsights
ninja
```

The build system will locate the required LLVM/Clang headers and libraries using the `llvm-config` tool, which must be available in the path. It then configures the build accordingly, linking against the necessary LLVM and Clang libraries.

Sources: [CMakeLists.txt:60-265](), [Readme.md:134-144]()

#### Building Inside LLVM

Building inside the LLVM source tree uses the `LLVM_EXTERNAL_PROJECTS` option:

```bash
git clone https://github.com/llvm/llvm-project.git
git clone https://github.com/andreasfertig/cppinsights.git
mkdir build && cd build
cmake -G Ninja -D=CMAKE_BUILD_TYPE=Release -DLLVM_EXTERNAL_PROJECTS=cppinsights -DLLVM_EXTERNAL_CPPINSIGHTS_SOURCE_DIR=<PATH/TO/cppinsights> ../llvm-project/llvm
ninja
```

This approach integrates C++ Insights as an external project within the LLVM build system, simplifying dependency management.

Sources: [CMakeLists.txt:38-54](), [CMakeLists.txt:421-426](), [Readme.md:146-159]()

## Build Targets

The build system defines several targets for building, testing, and maintaining the project.

```mermaid
flowchart LR
    A["insights"] -->|"Main target"| B["C++ Insights executable"]
    
    C1["tests"] -->|"Run all tests"| D["Test suite execution"]
    C2["update-tests"] -->|"Update failing tests"| D
    C3["docker-tests"] -->|"Run tests in Docker"| D
    
    E1["coverage"] -->|"Generate"| F["Coverage data"]
    E2["coverage-html"] -->|"Generate"| G["HTML coverage report"]
    
    H["doc"] -->|"Generate"| I["API documentation"]
    
    J1["docker-build"] -->|"Build in Docker"| K["Docker-based build"]
    J2["docker-coverage"] -->|"Run coverage in Docker"| K
    J3["docker-build-run"] -->|"Open shell in Docker"| K
```

Sources: [CMakeLists.txt:525-537](), [CMakeLists.txt:652-717](), [CMakeLists.txt:612-621](), [CMakeLists.txt:735-829]()

### Main Target

The primary build target is the `insights` executable, which performs the C++ source-to-source transformations. It's built from the core source files and linked with the necessary LLVM and Clang libraries.

Sources: [CMakeLists.txt:525-537](), [CMakeLists.txt:548-557]()

### Test Targets

Several targets are available for running tests:

- `tests` - Runs the full test suite
- `update-tests` - Updates failing tests with new expected output
- `docker-tests` - Runs tests in a Docker container for a consistent environment

The tests are executed using the Python script `tests/runTest.py`, which compares the transformed output against expected results.

Sources: [CMakeLists.txt:652-673](), [CMakeLists.txt:677-682]()

### Documentation Targets

The `doc` target generates API documentation using Doxygen:

Sources: [CMakeLists.txt:608-620](), [docs/Doxyfile.in:1-457]()

### Coverage Targets

For measuring code coverage:

- `coverage` - Generates coverage data
- `coverage-html` - Generates an HTML report of coverage data

These targets work with different coverage tools depending on the platform (gcov/lcov for GCC, llvm-cov for Clang).

Sources: [CMakeLists.txt:721-829](), [scripts/llvm-coverage.py:1-65]()

### Docker Targets

Several targets facilitate building and testing in Docker containers:

- `docker-build` - Builds C++ Insights in a Docker container
- `docker-coverage` - Runs coverage analysis in Docker
- `docker-build-run` - Opens a shell in the Docker container

Sources: [CMakeLists.txt:677-705]()

## CI/CD Pipeline with GitHub Actions

C++ Insights uses GitHub Actions for continuous integration and deployment. The workflow is defined in `.github/workflows/ci.yml`.

```mermaid
flowchart TD
    A["Push/PR to Repository"] -->|"Triggers"| B["GitHub Actions Workflow"]
    
    B -->|"Initial Check"| C["Format Check"]
    C -->|"If Passed"| D["Build Matrix"]
    
    D -->|"Build Platform"| E1["Linux Build (Docker)"]
    D -->|"Build Platform"| E2["macOS Build"]
    D -->|"Build Platform"| E3["Windows Build"]
    D -->|"Special Build"| E4["In-Source LLVM Build"]
    
    E1 -->|"Run Tests"| F1["Linux Tests"]
    E2 -->|"Run Tests"| F2["macOS Tests"]
    E3 -->|"Run Tests"| F3["Windows Tests"]
    
    E1 -->|"Generate"| G1["Linux Coverage"]
    E2 -->|"Generate"| G2["macOS Coverage"]
    E3 -->|"Generate"| G3["Windows Coverage"]
    
    G1 -->|"Upload to"| H["CodeCov"]
    G2 -->|"Upload to"| H
    G3 -->|"Upload to"| H
    
    F1 -->|"If main/tag"| I["Deploy"]
    F2 -->|"If main/tag"| I
    F3 -->|"If main/tag"| I
    
    I -->|"Create"| J1["GitHub Release"]
    I -->|"Generate"| J2["Documentation"]
    I -->|"Publish"| J3["Binary Distributions"]
```

Sources: [.github/workflows/ci.yml:1-785]()

### Workflow Structure

The CI/CD workflow consists of several main jobs:

1. **Format Check** - Verifies code formatting using clang-format
2. **Build** - Compiles on different platforms with various configurations
3. **Docker Build** - Builds in Linux Docker containers (including ARM64)
4. **In-Source Tree Build** - Tests building inside LLVM source tree
5. **Deploy** - Handles release creation and artifact publishing

Sources: [.github/workflows/ci.yml:22-57](), [.github/workflows/ci.yml:60-445](), [.github/workflows/ci.yml:451-635](), [.github/workflows/ci.yml:639-688](), [.github/workflows/ci.yml:692-789]()

### Build Matrix

The workflow uses matrix builds to test multiple configurations:

- **Operating Systems**: Ubuntu, macOS, Windows
- **Compilers**: GCC, Clang, MSVC
- **Build Types**: Release, Debug
- **Features**: Coverage, Static linking, libc++

For Linux builds, there's an additional architecture matrix for amd64 and arm64.

Sources: [.github/workflows/ci.yml:62-179](), [.github/workflows/ci.yml:458-514]()

### Testing in CI

The workflow runs the test suite on each platform, executing `insights` against test cases and comparing against expected output. For coverage builds, it also uploads reports to [codecov.io](https://codecov.io).

Sources: [.github/workflows/ci.yml:382-399](), [.github/workflows/ci.yml:402-426]()

### Deployment Process

When a push is made to the main branch or a tag is created, the workflow:

1. Creates GitHub releases with binary artifacts
2. Generates and publishes documentation to GitHub Pages
3. Notifies other repositories through GitHub repository dispatch events

The release process uses the `tag_name` derived from either the tag name (for tagged releases) or "continuous" (for main branch builds).

Sources: [.github/workflows/ci.yml:692-789]()

## Test Framework

C++ Insights uses a custom testing framework to verify code transformations. The framework is implemented in Python.

```mermaid
flowchart TD
    A["Test Input (.cpp)"] -->|"Processed by"| B["insights binary"]
    B -->|"Produces"| C["Transformed Output"]
    
    C -->|"Compared with"| D["Expected Output (.expect)"]
    D -->|"Match?"| E["Pass/Fail Report"]
    
    C -->|"Compiled by"| F["C++ Compiler"]
    F -->|"Success?"| G["Compile Pass/Fail"]
    
    H["Expected Compiler Error (.cerr)"] -.->|"Optional"| F
    
    subgraph "Test Execution"
        I["runTest.py"]
        I -->|"Executes"| B
        I -->|"Manages"| C
        I -->|"Performs"| D
        I -->|"Invokes"| F
        I -->|"Generates"| E
        I -->|"Checks"| G
    end
```

Sources: [tests/runTest.py:1-268](), [tests/Readme.md:1-61]()

### Test Architecture

Each test consists of a C++ source file (`.cpp`) and an expected output file (`.expect`). Optionally, a `.cerr` file may exist to capture expected compiler errors.

The test system:
1. Runs `insights` on the input file
2. Compares output with the expected file
3. Attempts to compile the transformed output
4. Reports pass/fail status for both transformation and compilation

Sources: [tests/runTest.py:42-116](), [tests/Readme.md:19-36]()

### Running Tests

Tests can be executed using:

```bash
cmake --build . --target tests
```

Or directly with the Python script:

```bash
./runTest.py --insights=PATH-TO-insights --cxx=PATH-TO-COMPILER TestFile.cpp
```

The test system is integrated with CI/CD, running on all platforms as part of the build process.

Sources: [tests/runTest.py:120-263](), [tests/Readme.md:3-16]()

### Updating Tests

When the expected output changes due to intentional changes in transformation behavior, tests can be updated:

```bash
cmake --build . --target update-tests
```

This updates failing tests with new expected output.

Sources: [tests/runTest.py:222-246](), [tests/Readme.md:51-60](), [CMakeLists.txt:664-673]()

## Version Management and Release Process

C++ Insights maintains version information in `version.h.in`, which is configured during the build process.

```mermaid
flowchart TD
    A["version.h.in"] -->|"Configured by"| B["CMake"]
    B -->|"Generates"| C["version.h"]
    
    D["git repository"] -->|"Extract Commit Hash"| B
    D -->|"Extract Repo URL"| B
    
    E["prepare-release.py"] -->|"Updates"| F1["version.h.in"]
    E -->|"Updates"| F2["CMakeLists.txt"]
    E -->|"Updates"| F3[".github/workflows/ci.yml"]
    
    G["Tag Creation"] -->|"Triggers"| H["CI/CD Workflow"]
    H -->|"Creates"| I["GitHub Release"]
    I -->|"Publishes"| J1["Binary Assets"]
    I -->|"Publishes"| J2["Documentation"]
```

Sources: [CMakeLists.txt:458-486](), [version.h.in:1-20](), [scripts/prepare-release.py:1-85]()

### Version Structure

Version numbers follow this pattern:
- `INSIGHTS_VERSION_MAJOR` - Major version (usually aligned with LLVM version)
- `INSIGHTS_VERSION_MINOR` - Minor version
- `INSIGHTS_VERSION_PATCH` - Patch version
- `INSIGHTS_VERSION_SUFFIX` - Version suffix (e.g., "git")

The build system also captures Git commit information and repository URL to include in the binary.

Sources: [CMakeLists.txt:129-144](), [CMakeLists.txt:458-476](), [version.h.in:4-7]()

### Release Preparation

The `prepare-release.py` script automates release preparation by:
1. Updating version numbers
2. Updating LLVM/Clang version requirements
3. Updating CI configuration to use new compiler versions
4. Creating a Git tag

Sources: [scripts/prepare-release.py:14-82]()

### Release Publishing

When a tag starting with `v_` is pushed, the CI/CD workflow:
1. Builds the project on all platforms
2. Runs tests to ensure quality
3. Creates a GitHub release with generated artifacts
4. Updates documentation on GitHub Pages

Sources: [.github/workflows/ci.yml:692-789]()

## Additional Build Configurations

### Building with Docker

Docker can be used for development and testing in a consistent environment:

```bash
cmake --build . --target docker-build
```

This uses the `andreasfertig/cppinsights-builder` Docker image, which contains all required dependencies.

Sources: [CMakeLists.txt:677-705](), [.gitpod.yml:1-6]()

### Building on Windows

Windows builds use MSVC or Clang-CL as the compiler and have special configuration options:

```bash
cmake -G "Visual Studio 16 2019" -A x64 ../cppinsights
```

See [Readme_Windows.md]() for detailed Windows build instructions.

Sources: [CMakeLists.txt:94-107](), [CMakeLists.txt:314-352](), [Readme.md:121-123]()

### Building for ARM on macOS

For ARM-based Macs, an additional configuration is needed:

```bash
cmake -DCMAKE_OSX_ARCHITECTURES=arm64 ../cppinsights
```

Sources: [CMakeLists.txt:175-181](), [.github/workflows/ci.yml:85-85]()

## Summary

The C++ Insights build system and CI/CD pipeline provide a robust infrastructure for developing, testing, and deploying the project across multiple platforms. Key features include:

1. Flexible CMake-based build system supporting various compilers and configurations
2. Comprehensive GitHub Actions workflow for continuous integration and deployment
3. Extensive testing framework to ensure transformation correctness
4. Automated release process with binary distribution and documentation publishing
5. Support for code coverage and static analysis tools

This infrastructure allows contributors to focus on development while ensuring quality and stability across platforms.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [ClangCompat.h](ClangCompat.h)
- [Readme.md](Readme.md)
- [codecov.yml](codecov.yml)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [docs/header.html](docs/header.html)
- [docs/style.css](docs/style.css)
- [scripts/llvm-coverage.py](scripts/llvm-coverage.py)
- [scripts/prepare-release.py](scripts/prepare-release.py)
- [tests/CharLiteralTest.expect](tests/CharLiteralTest.expect)
- [tests/Class2Test.expect](tests/Class2Test.expect)
- [tests/ClassOperatorHandler2Test.expect](tests/ClassOperatorHandler2Test.expect)
- [tests/ClassOperatorHandler9Test.expect](tests/ClassOperatorHandler9Test.expect)
- [tests/ClassOperatorHandlerTest.expect](tests/ClassOperatorHandlerTest.expect)
- [tests/ClassTest.expect](tests/ClassTest.expect)
- [tests/EduLifeTimeTest10.expect](tests/EduLifeTimeTest10.expect)
- [tests/Issue522.cpp](tests/Issue522.cpp)
- [tests/Issue522.expect](tests/Issue522.expect)
- [tests/Issue620.cpp](tests/Issue620.cpp)
- [tests/Issue620.expect](tests/Issue620.expect)
- [tests/NRVOHandlerTest.expect](tests/NRVOHandlerTest.expect)
- [tests/Readme.md](tests/Readme.md)
- [tests/StructuredBindingsHandler3Test.ccerr](tests/StructuredBindingsHandler3Test.ccerr)
- [tests/TypeIdInTemplateTest.cpp](tests/TypeIdInTemplateTest.cpp)
- [tests/TypeIdInTemplateTest.expect](tests/TypeIdInTemplateTest.expect)
- [tests/runTest.py](tests/runTest.py)
- [version.h.in](version.h.in)

</details>



This document describes the testing framework used in C++ Insights. The testing system provides end-to-end verification of the source-to-source transformation capabilities of C++ Insights by validating that the tool correctly transforms C++ code in expected ways. 

## Test System Architecture

The testing framework uses an end-to-end testing approach rather than unit tests. Each test consists of a C++ source file and its expected transformed output. The system verifies that C++ Insights transforms the input file into exactly the expected output.

```mermaid
flowchart TD
    A["Input (.cpp files)"] -->|"Processed by"| B["C++ Insights Binary"]
    B -->|"Transforms"| C["Actual Output"]
    D["Expected Output (.expect files)"] -->|"Compared with"| C
    C -->|"If different"| E["Test Failure"]
    C -->|"If match"| F["Test Success"]
    C -->|"Compiled by"| G["C++ Compiler"]
    G -->|"If compilation fails"| H["Compared with .cerr"]
    H -->|"If error matches"| F
    H -->|"If error differs"| E
    G -->|"If compilation succeeds"| F
```

Sources: [tests/runTest.py:120-153](), [tests/runTest.py:1-27](), [tests/Readme.md:18-29]()

## Test Files Organization

Each test in the system consists of multiple files:

| File Extension | Purpose |
|----------------|---------|
| `.cpp`         | The input C++ source code to be transformed |
| `.expect`      | The expected output after transformation |
| `.cerr` (optional) | Expected compiler error messages if compilation of the transformed code should fail |
| `.ignore` (optional) | Indicates that a test should be skipped |

The test system processes each `.cpp` file in the `tests` directory (unless specific files are provided) and checks if the C++ Insights transformation matches the expected output in the corresponding `.expect` file.

Sources: [tests/Readme.md:24-28](), [tests/runTest.py:142-153]()

## Test Creation and Execution

### Test File Format

Test files can contain special headers that specify compiler options or C++ Insights options:

```cpp
// cmdline:-std=c++17
// cmdlineinsights:--edu-show-lifetime
```

These headers tell the test system which compiler standard to use and which additional C++ Insights options to apply when processing the file.

Sources: [tests/runTest.py:151-170]()

### Running Tests

Tests can be executed using either the `runTest.py` script directly or through the CMake build system.

Using CMake:

```bash
cmake --build . --target tests
```

Using `runTest.py` directly:

```bash
./tests/runTest.py --insights=<path-to-insights> --cxx=<path-to-compiler> [TEST_FILES]
```

The test runner provides the following options:

| Option | Description |
|--------|-------------|
| `--insights` | Path to the C++ Insights binary |
| `--cxx` | Path to the C++ compiler |
| `--failure-is-ok` | Treats failing tests as ok (used for coverage builds) |
| `--update-tests` | Updates failing tests with new expected output |
| `--std` | Specifies C++ standard (default: c++17) |
| `--use-libcpp` | Uses libc++ instead of libstdc++ |

Sources: [tests/Readme.md:3-16](), [tests/runTest.py:120-130](), [CMakeLists.txt:650-663]()

### Test Workflow

```mermaid
sequenceDiagram
    participant User
    participant CMake
    participant runTest.py
    participant Insights as "C++ Insights Binary"
    participant Compiler as "C++ Compiler"
    
    User->>CMake: Build "tests" target
    CMake->>runTest.py: Execute script
    runTest.py->>runTest.py: Find test files
    loop For each test
        runTest.py->>Insights: Transform .cpp file
        Insights-->>runTest.py: Transformed output
        runTest.py->>runTest.py: Compare with .expect
        alt Match
            runTest.py->>Compiler: Compile transformed code
            alt Compilation succeeds
                Compiler-->>runTest.py: Success
                runTest.py->>runTest.py: Mark test passed
            else Compilation fails
                Compiler-->>runTest.py: Compilation error
                runTest.py->>runTest.py: Check for .cerr
                alt Error matches .cerr
                    runTest.py->>runTest.py: Mark test passed
                else Error doesn't match
                    runTest.py->>runTest.py: Mark test failed
                end
            end
        else Doesn't match
            runTest.py->>runTest.py: Mark test failed
        end
    end
    runTest.py-->>CMake: Test results
    CMake-->>User: Build result
```

Sources: [tests/runTest.py:219-249](), [tests/runTest.py:118-263]()

## Test Naming Conventions

Tests follow specific naming conventions:

1. For bugs/issues: `Issue#ISSUE_NUMBER.cpp` (e.g., `Issue522.cpp`)
2. For feature tests: `NAME_OF_THE_TESTTest.cpp` (e.g., `TemplateHandlerTest.cpp`)
3. Multiple tests for the same feature: `NAME_OF_THE_TESTNUMBERTest.cpp` (e.g., `StructuredBindingsHandler2Test.cpp`)

Sources: [tests/Readme.md:38-50](), [tests/Issue522.cpp:1-4](), [tests/TypeIdInTemplateTest.cpp:1-24]()

## CI/CD Integration

The testing framework is integrated with GitHub Actions for continuous integration and testing across multiple platforms and configurations.

```mermaid
flowchart TD
    A["GitHub Push/PR"] -->|"Triggers"| B["GitHub Actions Workflow"]
    B -->|"Runs on"| C1["Linux (Docker)"]
    B -->|"Runs on"| C2["macOS"]
    B -->|"Runs on"| C3["Windows"]
    
    C1 -->|"Executes"| D1["Build Step"]
    C2 -->|"Executes"| D2["Build Step"]
    C3 -->|"Executes"| D3["Build Step"]
    
    D1 -->|"Runs"| E1["Test Step"]
    D2 -->|"Runs"| E2["Test Step"]
    D3 -->|"Runs"| E3["Test Step"]
    
    E1 -->|"Optional"| F1["Coverage Step"]
    E2 -->|"Optional"| F2["Coverage Step"]
    E3 -->|"Optional"| F3["Coverage Step"]
    
    F1 -->|"Reports to"| G["Codecov"]
    F2 -->|"Reports to"| G
    F3 -->|"Reports to"| G
    
    E1 -->|"Success/Failure"| H["Workflow Result"]
    E2 -->|"Success/Failure"| H
    E3 -->|"Success/Failure"| H
```

Sources: [.github/workflows/ci.yml:22-188](), [.github/workflows/ci.yml:400-420]()

## Docker Testing

For consistent testing environments, especially on Linux, tests can be run inside Docker containers. The following CMake targets facilitate Docker-based testing:

| Target | Description |
|--------|-------------|
| `docker-tests` | Runs tests in a Docker container |
| `docker-coverage` | Runs code coverage in a Docker container |
| `docker-build` | Builds C++ Insights in a Docker container |
| `docker-build-run` | Opens a shell in the Docker container |

Running tests in Docker ensures consistent behavior across different environments and isolates the tests from the host system.

Sources: [CMakeLists.txt:677-706]()

## Code Coverage Analysis

The testing framework includes code coverage analysis capabilities to measure how much of the codebase is executed by the tests. Coverage collection tools differ based on the platform:

```mermaid
flowchart TD
    A["Code Coverage Analysis"] -->|"On Windows"| B["grcov"]
    A -->|"On Linux (GCC)"| C["lcov/genhtml"]
    A -->|"On macOS/Linux (Clang)"| D["llvm-cov/llvm-profdata"]
    
    B -->|"Generates"| E["HTML Report"]
    C -->|"Generates"| E
    D -->|"Generates"| E
    
    B -->|"Uploads to"| F["Codecov.io"]
    C -->|"Uploads to"| F
    D -->|"Uploads to"| F
```

Coverage is enabled by setting the `INSIGHTS_COVERAGE` CMake option to `On`. The following targets are available for coverage:

| Target | Description |
|--------|-------------|
| `coverage` | Collects code coverage data |
| `coverage-html` | Generates HTML coverage report |

Sources: [CMakeLists.txt:722-829](), [.github/workflows/ci.yml:400-420](), [codecov.yml:1-7]()

## Updating Tests

When changes to C++ Insights affect the expected output of tests, the tests need to be updated. This can be done using the `update-tests` target:

```bash
cmake --build . --target update-tests
```

This target runs all tests and updates the `.expect` files and `.cerr` files for any failing tests. After running this target, it's important to review the changes to ensure they are correct.

Sources: [tests/Readme.md:51-60](), [CMakeLists.txt:666-674](), [tests/runTest.py:222-245]()

## Handling Test Failures

When a test fails, the difference between the expected and actual output is displayed. This information can be used to understand why the test failed and whether the test needs to be updated.

```mermaid
flowchart TB
    A["Test Failure"] -->|"Check"| B{"Type of Failure"}
    B -->|"Output Mismatch"| C["Review Diff"]
    B -->|"Compilation Error"| D["Review Error Message"]
    
    C -->|"If C++ Insights change is correct"| E["Update Test"]
    C -->|"If C++ Insights change is incorrect"| F["Fix C++ Insights"]
    
    D -->|"If error is expected"| G["Add/Update .cerr"]
    D -->|"If error is unexpected"| F
    
    E -->|"Use"| H["update-tests Target"]
    G -->|"Use"| H
```

Sources: [tests/runTest.py:42-58](), [tests/Readme.md:51-60]()

## Testing System Key Components

The testing framework consists of several key components:

| Component | Description |
|-----------|-------------|
| `runTest.py` | The main Python script that executes tests |
| `testSTDIN.sh` | Script to test standard input handling |
| `testInvalidOption.sh` | Script to test handling of invalid options |
| `llvm-coverage.py` | Script for generating LLVM coverage reports |
| `tests/*.cpp` | Test input files |
| `tests/*.expect` | Expected output files |
| `tests/*.cerr` | Expected compiler error files |

Sources: [CMakeLists.txt:650-663](), [tests/runTest.py:1-267](), [scripts/llvm-coverage.py:1-65]()

## Summary

The C++ Insights testing framework provides comprehensive end-to-end testing of the source-to-source transformation capabilities. It uses a simple yet effective approach of comparing actual outputs to expected outputs and verifying that the transformed code compiles correctly (or fails with the expected errors). The framework is integrated with CI/CD pipelines and includes code coverage analysis to ensure the quality and correctness of C++ Insights.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ClangCompat.h](ClangCompat.h)
- [Readme.md](Readme.md)
- [Readme_Windows.md](Readme_Windows.md)
- [TODO.md](TODO.md)
- [artwork/logo.png](artwork/logo.png)
- [codecov.yml](codecov.yml)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [docs/DoxygenLayout.xml](docs/DoxygenLayout.xml)
- [docs/Readme.md](docs/Readme.md)
- [docs/footer.html](docs/footer.html)
- [docs/header.html](docs/header.html)
- [docs/style.css](docs/style.css)
- [scripts/github-run-make-tidy.sh](scripts/github-run-make-tidy.sh)
- [scripts/llvm-coverage.py](scripts/llvm-coverage.py)
- [scripts/prepare-release.py](scripts/prepare-release.py)
- [tests/Readme.md](tests/Readme.md)
- [tests/runTest.py](tests/runTest.py)
- [version.h.in](version.h.in)

</details>



This guide provides instructions and best practices for developers who want to contribute to C++ Insights. It covers the build process, architecture, testing framework, and contribution workflow to help you get started with development and make meaningful contributions to the project.

## Project Overview

C++ Insights is a Clang-based tool that performs source-to-source transformation to reveal how the compiler "sees" your C++ code. It makes implicit behavior explicit, showing features like template instantiations, lambda conversions, and auto type deduction in an educational and insightful way.

```mermaid
flowchart TB
    subgraph "C++ Insights System"
        Input["C++ Source Code"] --> Transform["Transformation Engine"]
        Transform --> Output["Transformed C++ Code"]
        
        subgraph "Core Components"
            CodeGen["CodeGenerator"]
            CfrontGen["CfrontCodeGenerator"]
            OutputHelper["OutputFormatHelper"]
            Helpers["InsightsHelpers"]
        end
        
        Transform --> CodeGen
        Transform --> CfrontGen
        CodeGen --> OutputHelper
        CfrontGen --> OutputHelper
        CodeGen --> Helpers
        CfrontGen --> Helpers
    end
```

Sources: [CodeGenerator.cpp](), [CfrontCodeGenerator.cpp](), [OutputFormatHelper.cpp](), [InsightsHelpers.cpp]()

## Building C++ Insights

### Prerequisites

- C++ compiler with C++17 support (GCC ≥ 7.3, Clang ≥ 6.0, or MSVC ≥ 19.25)
- CMake ≥ 3.20
- LLVM/Clang libraries (≥ 19.0)
- Ninja build system (recommended)

### Building Outside of LLVM (Recommended for Contributors)

This is the most common setup for contributors:

```bash
git clone https://github.com/andreasfertig/cppinsights.git
mkdir build && cd build
cmake -G "Ninja" ../cppinsights
ninja
```

### Building Inside LLVM

For specialized cases, you can build inside the LLVM source tree:

```bash
git clone https://github.com/llvm/llvm-project.git
git clone https://github.com/andreasfertig/cppinsights.git
mkdir build && cd build
cmake -G Ninja -D=CMAKE_BUILD_TYPE=Release -DLLVM_EXTERNAL_PROJECTS=cppinsights \
      -DLLVM_EXTERNAL_CPPINSIGHTS_SOURCE_DIR=<PATH/TO/cppinsights> ../llvm-project/llvm
ninja
```

### CMake Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `INSIGHTS_STRIP` | Strip the binary after build | ON |
| `INSIGHTS_STATIC` | Use static linking | OFF |
| `INSIGHTS_COVERAGE` | Enable code coverage | OFF |
| `INSIGHTS_USE_LIBCPP` | Use libc++ for tests | OFF |
| `DEBUG` | Enable debug mode | OFF |
| `INSIGHTS_TIDY` | Run clang-tidy during build | OFF |
| `INSIGHTS_IWYU` | Run include-what-you-use | OFF |

Example:
```bash
cmake -DINSIGHTS_STATIC=ON -DDEBUG=ON ../cppinsights
```

Sources: [CMakeLists.txt:15-27](), [CMakeLists.txt:29-31]()

## Project Architecture

### Core Components and Flow

```mermaid
classDiagram
    class CodeGenerator {
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Decl* stmt)
        +InsertArg(const Stmt* stmt)
        +InsertTemplateArgs(const T& t)
    }
    
    class CfrontCodeGenerator {
        +InsertArg(const CXXThisExpr*)
        +InsertArg(const CXXDeleteExpr*)
        +InsertCXXMethodDecl()
        +FormatCast()
        +VtableData()
    }
    
    class OutputFormatHelper {
        +Append(const char*)
        +AppendNewLine()
        +Indent()
        +Unindent()
        +GetString()
    }
    
    class InsightsHelpers {
        +MakeName(...)
        +DPrint(...)
        +GetQualifiedName(...)
    }
    
    class FeatureHandlers {
        +TemplateHandler
        +StructuredBindingsHandler
        +CoroutinesCodeGenerator
        +LambdaCodeGenerator
    }
    
    CodeGenerator <|-- CfrontCodeGenerator
    CodeGenerator --> OutputFormatHelper : uses
    CodeGenerator --> InsightsHelpers : uses
    CodeGenerator --> FeatureHandlers : manages
    CfrontCodeGenerator --> OutputFormatHelper : uses
    CfrontCodeGenerator --> InsightsHelpers : uses
```

The architecture of C++ Insights consists of the following key components:

1. **CodeGenerator** - The base class that traverses the Clang AST and transforms it into readable C++ code. This class handles most standard C++ constructs.

2. **CfrontCodeGenerator** - A specialized generator that produces C-like code with explicit vtable handling, useful for educational purposes.

3. **OutputFormatHelper** - Manages the formatting of the generated code with indentation, spacing, and structure.

4. **InsightsHelpers** - Provides utility functions for name mangling, type handling, and AST manipulation.

5. **Feature Handlers** - Specialized classes that handle specific C++ language features:
   - TemplateHandler - Processes template instantiations
   - StructuredBindingsHandler - Converts structured bindings to explicit variables
   - CoroutinesCodeGenerator - Transforms coroutines into state machines
   - LambdaCodeGenerator - Converts lambdas into function objects

Sources: [CodeGenerator.cpp](), [CfrontCodeGenerator.cpp](), [CoroutinesCodeGenerator.cpp](), [InsightsHelpers.cpp](), [OutputFormatHelper.cpp]()

### Transformation Pipeline

```mermaid
flowchart LR
    A["C++ Source Code"] -->|"Clang Parser"| B["Clang AST"]
    B -->|"AST Traversal"| C["CodeGenerator"]
    C -->|"Process Templates"| D["TemplateHandler"]
    C -->|"Process Lambdas"| E["LambdaCodeGenerator"]
    C -->|"Process Structured Bindings"| F["StructuredBindingsHandler"]
    C -->|"Process Coroutines"| G["CoroutinesCodeGenerator"]
    C -->|"Process Other Nodes"| H["Standard Transforms"]
    D & E & F & G & H -->|"Format"| I["OutputFormatHelper"]
    I -->|"Generate"| J["Transformed C++ Code"]
```

The transformation pipeline consists of these steps:

1. Input C++ code is parsed by Clang to generate an Abstract Syntax Tree (AST)
2. The `CodeGenerator` traverses the AST nodes
3. For each node, the appropriate handler is invoked based on the node type
4. The handler transforms the node into explicit code showing compiler behavior
5. `OutputFormatHelper` formats the output with proper indentation and spacing
6. The final transformed code is generated and returned to the user

Sources: [Insights.cpp](), [CodeGenerator.cpp](), [OutputFormatHelper.cpp]()

## Testing Framework

### Test System Overview

C++ Insights uses an end-to-end testing system that validates transformations and ensures the transformed code compiles correctly.

```mermaid
flowchart TD
    A["Test File (.cpp)"] --> B["runTest.py"]
    C["Expected Output (.expect)"] --> B
    D["Expected Error (.cerr)"] --> B
    
    B -->|"Run"| E["C++ Insights Binary"]
    E -->|"Transform"| F["Actual Output"]
    
    F -->|"Compare"| G{"Output Matches?"}
    G -->|"Yes"| H["Test Passed"]
    G -->|"No"| I["Test Failed"]
    
    F -->|"Compile"| J{"Compiles?"}
    J -->|"Yes"| K["Compilation Passed"]
    J -->|"No"| L["Compilation Failed"]
    
    M["update-tests Target"] -->|"Update"| C
    M -->|"Update"| D
```

Each test consists of:
- A `.cpp` file containing the input code
- An `.expect` file containing the expected transformation output
- Optionally, a `.cerr` file containing expected compiler errors

Sources: [tests/runTest.py:119-263](), [tests/Readme.md:18-39]()

### Running Tests

Tests can be run using the `runTest.py` script directly or via the CMake target:

```bash
# Direct execution
./tests/runTest.py --insights=build/insights --cxx=path/to/compiler

# Using CMake target
cmake --build . --target tests
```

To run a specific test:

```bash
./tests/runTest.py --insights=build/insights --cxx=path/to/compiler TestName.cpp
```

Sources: [tests/runTest.py:3-14](), [CMakeLists.txt:652-663]()

### Creating Tests

When adding a new feature or fixing a bug, you should create a corresponding test:

1. For bug fixes, create `Issue<NUMBER>.cpp` and `Issue<NUMBER>.expect`
2. For features, create `<FeatureName>Test.cpp` and `<FeatureName>Test.expect`

The `.cpp` file should contain a minimal example that demonstrates the feature or bug. The `.expect` file should contain the expected transformed output.

Sources: [tests/Readme.md:38-60](), [CONTRIBUTING.md:22-24]()

### Updating Tests

If a change intentionally modifies the transformation output, you can update all failing tests with:

```bash
cmake --build . --target update-tests
```

This automatically updates the `.expect` files with the new transformation output. Be sure to review the changes to ensure they are correct.

Sources: [tests/Readme.md:52-60](), [CMakeLists.txt:666-673]()

## Continuous Integration

C++ Insights uses GitHub Actions for continuous integration, ensuring code quality and compatibility across platforms.

```mermaid
flowchart TB
    A["Push to Repository"] --> B["GitHub Actions"]
    
    B --> C["Format Check"]
    B --> D["Build Matrix"]
    
    D --> E["Linux (GCC)"]
    D --> F["Linux (Clang)"]
    D --> G["macOS (Clang)"]
    D --> H["Windows (MSVC)"]
    
    E & F & G & H --> I["Run Tests"]
    E --> J["Code Coverage"]
    
    I & J --> K["Success/Failure Notification"]
    
    L["Release Tag"] --> M["Release Build"]
    M --> N["Binary Packages"]
    M --> O["Documentation"]
```

The CI pipeline performs the following tasks:
- Clang format check to ensure consistent code style
- Building on multiple platforms (Linux, macOS, Windows)
- Running the test suite
- Generating code coverage reports
- Building documentation
- Creating release packages for tagged versions

Sources: [.github/workflows/ci.yml:22-788]()

## Contributing to C++ Insights

### Making Changes

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a new branch for your changes
4. Make your changes, following the coding style of the project
5. Add tests for new features or bug fixes
6. Ensure all tests pass
7. Commit your changes with a descriptive message
8. Push your branch to your fork
9. Create a pull request

Sources: [CONTRIBUTING.md:16-30](), [CODE_OF_CONDUCT.md:1-76]()

### Coding Standards

- Follow the existing code style in the project
- Use meaningful variable and function names
- Add comments for complex logic
- Document public APIs

### Pull Request Process

When submitting a pull request:
1. Include a clear description of the changes
2. Reference any related issues
3. Ensure the CI pipeline passes
4. Be responsive to feedback and review comments

For bug fixes, use this format in your commit message:
```
Fixed #<ISSUE_NUMBER>: <SHORT EXPLANATION>

<DETAILED EXPLANATION>
```

Sources: [CONTRIBUTING.md:21-30]()

## Debugging

### Debug Build

To build with debug symbols and additional debugging information:

```bash
cmake -DDEBUG=ON ../cppinsights
ninja
```

With debug mode enabled, C++ Insights will output additional information that can help diagnose issues.

Sources: [CMakeLists.txt:310-314]()

### Common Debugging Points

- `CodeGenerator::InsertArg()` methods - Main entry points for AST node transformation
- `OutputFormatHelper` methods - For debugging formatting issues
- Feature-specific handlers - For debugging transformation of specific language features

## Release Process

C++ Insights follows the LLVM/Clang version it's compatible with. The current minimum LLVM version is 19.0.

The release process is semi-automated using `scripts/prepare-release.py`, which:
1. Updates version numbers in `version.h.in`
2. Updates CI configuration in `.github/workflows/ci.yml`
3. Creates a Git tag for the release

Sources: [scripts/prepare-release.py:14-82](), [version.h.in:1-20]()

## Documentation

API documentation is generated using Doxygen and can be built with:

```bash
cmake --build . --target doc
```

The documentation is available online at [docs.cppinsights.io](https://docs.cppinsights.io).

Sources: [docs/Doxyfile.in:1-1958](), [docs/CMakeLists.txt:1-14](), [CMakeLists.txt:608-620]()

## Troubleshooting

### Common Issues

1. **Missing LLVM/Clang libraries**: Make sure you have the correct version of LLVM/Clang libraries installed.

2. **Include path issues**: If C++ Insights cannot find standard headers, use `scripts/getinclude.py` to determine the correct include paths:
   ```bash
   ./insights <YOUR_CPP_FILE> -- -std=c++17 `./scripts/getinclude.py`
   ```

3. **Test failures on different platforms**: The transformation output may differ between platforms due to differences in standard library implementations (libstdc++ vs libc++).

4. **Build failures with newer LLVM versions**: C++ Insights aims to support the latest LLVM version, but there might be compatibility issues with very recent releases.

## Getting Help

If you encounter issues or have questions:
- Check the existing GitHub issues
- Open a new issue with a detailed description of your problem
- Contact the project maintainer at andy@cppinsights.io