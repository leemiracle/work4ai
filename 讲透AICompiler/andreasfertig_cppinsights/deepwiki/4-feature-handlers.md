<!-- source: DeepWiki mcp.deepwiki.com · repo andreasfertig/cppinsights · page 4 Feature Handlers · fetched 2026-11-17 -->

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

