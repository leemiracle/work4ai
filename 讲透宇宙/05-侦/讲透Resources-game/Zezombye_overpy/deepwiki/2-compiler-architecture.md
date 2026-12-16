<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 2 Compiler Architecture · fetched 2026-11-16 -->

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [out/overpy_standalone.js](out/overpy_standalone.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/compiler/astParser.ts](src/compiler/astParser.ts)
- [src/compiler/astToWorkshop.ts](src/compiler/astToWorkshop.ts)
- [src/compiler/compiler.ts](src/compiler/compiler.ts)
- [src/compiler/parser.ts](src/compiler/parser.ts)
- [src/compiler/tokenizer.ts](src/compiler/tokenizer.ts)
- [src/data/opy/functions.ts](src/data/opy/functions.ts)
- [src/data/opy/preprocessing.ts](src/data/opy/preprocessing.ts)
- [src/globalVars.ts](src/globalVars.ts)
- [src/utils/ast.ts](src/utils/ast.ts)
- [src/utils/file.ts](src/utils/file.ts)

</details>



The OverPy compiler architecture defines how the system transforms Python-like code into Overwatch Workshop code. This document explains the core components of the compiler and how they interact to convert OverPy code to Workshop format. For information about how to use OverPy, see [Quick Start](#1.2).

## Overview

The OverPy compiler transforms source code through a series of well-defined stages, following a traditional compiler design pattern but specialized for Overwatch Workshop code generation. The compiler converts human-readable OverPy syntax into a format that can be directly used in the Overwatch Workshop editor.

```mermaid
flowchart LR
    Source["OverPy Source Code"] --> Tokenizer
    Tokenizer --> Parser
    Parser --> AST["Abstract Syntax Tree"]
    AST --> AstParser["AST Transformations"]
    AstParser --> CodeGen["Code Generation"]
    CodeGen --> Output["Workshop Code"]
```

Sources: [src/compiler/compiler.ts:47-69](). [src/compiler/tokenizer.ts:74-627](). [src/compiler/parser.ts:65-485](). [src/compiler/astParser.ts:154-332](). [src/compiler/astToWorkshop.ts:35-93]().

## Compilation Pipeline

The compilation process consists of five main stages:

1. **Tokenization**: Breaks the source code into tokens, handling comments, strings, and preprocessor directives
2. **Parsing**: Converts tokens into an abstract syntax tree (AST)
3. **AST Transformation**: Applies semantic analysis and transformations to the AST
4. **Code Generation**: Converts the AST into Workshop code format
5. **Output**: Produces the final Workshop code that can be pasted into Overwatch

```mermaid
flowchart TD
    Input["OverPy Source Code"] --> PreProcess["Preprocessor
    - Handle #!directives
    - Process imports
    - Setup translations"]
    
    PreProcess --> Tokenize["Tokenizer
    - Break code into tokens
    - Handle logical lines
    - Process macros"]
    
    Tokenize --> Parse["Parser
    - Process tokens into AST
    - Handle variable declarations
    - Process rule structures"]
    
    Parse --> AstTransform["AST Transformer
    - Apply semantic analysis
    - Transform control structures
    - Handle annotations"]
    
    AstTransform --> CodeGen["Code Generator
    - Convert AST to Workshop format
    - Apply optimizations
    - Format output"]
    
    CodeGen --> Output["Workshop Code"]
```

Sources: [src/compiler/compiler.ts:47-317](). [src/globalVars.ts:245-296]().

### Initialization and State Management

The compiler maintains global state during compilation, which is initialized at the start of the process:

```mermaid
flowchart LR
    subgraph "Compiler State"
        Variables["Variables
        - Global/Player vars
        - Subroutines"]
        
        TranslationState["Translation State
        - Languages
        - Translated strings"]
        
        Macros["Macros & Constants
        - Preprocessor macros
        - AST macros"]
        
        Optimizations["Optimization Settings
        - Enable optimization
        - Size optimization"]
        
        FileTracking["File Tracking
        - File stack
        - Imported files"]
    end
```

Sources: [src/globalVars.ts:245-296](). [src/compiler/compiler.ts:71-179]().

## Core Components

### Tokenizer

The tokenizer breaks down the OverPy source code into a series of tokens that can be processed by the parser. It handles:

- Splitting code into logical lines
- Processing string literals
- Identifying operators and keywords
- Handling comments
- Processing preprocessor directives
- Resolving macros

```mermaid
flowchart TD
    Content["Source Code Content"] --> Tokenize["tokenize()"]
    Tokenize --> LogicalLines["Logical Lines"]
    
    subgraph "Token Processing"
        HandleDirectives["Process #! directives"]
        HandleMacros["Resolve macros"]
        HandleStrings["Process string literals"]
        HandleComments["Handle comments"]
        GroupByIndent["Group by indentation"]
    end
    
    Tokenize --> HandleDirectives
    HandleDirectives --> HandleMacros
    HandleMacros --> HandleStrings
    HandleStrings --> HandleComments
    HandleComments --> GroupByIndent
    
    GroupByIndent --> Token["Token Objects
    {text, fileStack}"]
```

Sources: [src/compiler/tokenizer.ts:74-627](). [src/compiler/tokenizer.ts:28-68]().

### Parser

The parser converts token streams into an abstract syntax tree (AST) that represents the semantic structure of the code. It handles:

- Rule definitions
- Variable declarations
- Expressions and operators
- Control flow structures
- Function calls
- Custom game settings

```mermaid
flowchart TD
    LogicalLines["Logical Lines"] --> ParseLines["parseLines()"]
    ParseLines --> AST["Abstract Syntax Tree"]
    
    subgraph "Parsing Steps"
        HandleDirectives["Process directives"]
        HandleDeclarations["Parse declarations"]
        HandleRules["Parse rules"]
        ParseExpressions["Parse expressions"]
        HandleControlFlow["Handle control flow"]
    end
    
    ParseLines --> HandleDirectives
    HandleDirectives --> HandleDeclarations
    HandleDeclarations --> HandleRules
    HandleRules --> ParseExpressions
    ParseExpressions --> HandleControlFlow
    
    HandleControlFlow --> AstNode["AST Nodes"]
```

Sources: [src/compiler/parser.ts:65-485](). [src/compiler/parser.ts:549-603]().

### AST Parser

The AST Parser applies transformations to the AST, performing semantic analysis and optimizations. It handles:

- Rule annotations (@Event, @Condition, etc.)
- Type checking
- Control flow transformations
- Macro expansion
- Optimization passes

```mermaid
flowchart TD
    AST["AST from Parser"] --> ParseAstRules["parseAstRules()"]
    ParseAstRules --> TransformedAST["Transformed AST"]
    
    subgraph "AST Transformation"
        ProcessAnnotations["Process annotations"]
        ExpandMacros["Expand macros"]
        TypeCheck["Type checking"]
        TransformControlFlow["Transform control flow"]
        ApplyOptimizations["Apply optimizations"]
    end
    
    ParseAstRules --> ProcessAnnotations
    ProcessAnnotations --> ExpandMacros
    ExpandMacros --> TypeCheck
    TypeCheck --> TransformControlFlow
    TransformControlFlow --> ApplyOptimizations
    
    ApplyOptimizations --> CompletedAst["Optimized AST"]
```

Sources: [src/compiler/astParser.ts:154-332](). [src/compiler/astParser.ts:334-396]().

### AST to Workshop Converter

The final stage converts the transformed AST into Overwatch Workshop code. It handles:

- Rule generation
- Condition generation
- Action generation
- Variable references
- String formatting
- Workshop syntax formatting

```mermaid
flowchart TD
    TransformedAST["Transformed AST"] --> AstRulesToWs["astRulesToWs()"]
    AstRulesToWs --> WorkshopCode["Workshop Code"]
    
    subgraph "Code Generation"
        GenerateRules["Generate rule headers"]
        GenerateConditions["Generate rule conditions"]
        GenerateActions["Generate rule actions"]
        FormatOutput["Format Workshop output"]
    end
    
    AstRulesToWs --> GenerateRules
    GenerateRules --> GenerateConditions
    GenerateConditions --> GenerateActions
    GenerateActions --> FormatOutput
    
    FormatOutput --> CompiledRules["Compiled Rules"]
```

Sources: [src/compiler/astToWorkshop.ts:35-93](). [src/compiler/astToWorkshop.ts:196-617]().

## Abstract Syntax Tree Structure

The AST is the core data structure in the compiler. Each node in the AST represents a language construct and is implemented as an instance of the `Ast` class.

```mermaid
classDiagram
    class Ast {
        +string name
        +Ast[] args
        +Ast[] children
        +Type type
        +number numValue
        +FileStackMember[] fileStack
        +Record~string,any~ ruleAttributes
        +boolean wasParsed
        +boolean doNotOptimize
        +string? originalName
        +Ast? parent
        +Type? expectedType
        +string? comment
        +boolean isDisabled
        +number[] clientSideReevaluatedArgIndexes
        +clone() Ast
    }
    
    Ast --> Ast : parent
    Ast --> "0..*" Ast : args
    Ast --> "0..*" Ast : children
```

Sources: [src/utils/ast.ts:42-131]().

### AST Node Types

AST nodes represent different code constructs:

| Node Category | Examples | Purpose |
|---------------|----------|---------|
| Rules | `__rule__`, `__def__` | Represents Workshop rules or subroutines |
| Control Flow | `__if__`, `__for__`, `__while__` | Represents control flow structures |
| Operators | `__add__`, `__equals__`, `__and__` | Represents operators like +, ==, and |
| Values | `__number__`, `__array__`, `__hero__` | Represents literals or values |
| Variables | `__globalVar__`, `__playerVar__` | Represents variable references |
| Actions | `wait`, `createEffect`, `teleport` | Represents Workshop actions |

Sources: [src/compiler/parser.ts:202-216](). [src/utils/ast.ts:42-131]().

## Key Transformations

### Macro Processing

Macros allow for code reuse and are processed during the tokenization and AST parsing stages:

```mermaid
flowchart TD
    subgraph "Macro Types"
        TextMacros["Text Macros
        #!define"]
        
        AstMacros["AST Macros
        macro keyword"]
        
        Constants["Constants
        macro NAME = VALUE"]
    end
    
    TextMacros --> TokenizerProcess["Processed during tokenization"]
    AstMacros --> AstProcess["Processed during AST parsing"]
    Constants --> CompileProcess["Processed during compilation"]
    
    TokenizerProcess --> ReplacedText["Text replacement"]
    AstProcess --> MacroExpansion["AST node expansion"]
    CompileProcess --> ConstantInlining["Constant inlining"]
```

Sources: [src/compiler/tokenizer.ts:160-393](). [src/compiler/parser.ts:123-144](). [src/compiler/astParser.ts:154-332]().

### Rule Transformations

Rules are transformed from OverPy syntax to Workshop syntax:

```mermaid
flowchart TD
    OpyRule["OverPy Rule 
    rule 'name':
      @Event ...
      @Condition ...
      actions..."] --> Parser["Rule Parser"]
    
    Parser --> AstRule["AST Rule"]
    
    AstRule --> AstToWs["AST to Workshop"]
    
    AstToWs --> WsRule["Workshop Rule
    rule('name') {
      event { ... }
      conditions { ... }
      actions { ... }
    }"]
```

Sources: [src/compiler/parser.ts:201-217](). [src/compiler/astToWorkshop.ts:35-93]().

### Type System

OverPy employs a type system to ensure type safety and provide better error messages:

```mermaid
flowchart TD
    subgraph "Basic Types"
        Number["Number"]
        String["String"]
        Boolean["Boolean"]
        Vector["Vector"]
        Array["Array"]
        Hero["Hero"]
        Team["Team"]
    end
    
    subgraph "Type Checking"
        TypeChecker["Type Checker"]
        TypeCoercion["Type Coercion"]
        TypeError["Type Error"]
    end
    
    AstNode["AST Node"] --> TypeChecker
    TypeChecker --> IsTypeValid{"Is type valid?"}
    IsTypeValid -- Yes --> ValidAst["Valid AST"]
    IsTypeValid -- No --> TypeCoercion
    TypeCoercion --> CanCoerce{"Can coerce?"}
    CanCoerce -- Yes --> CoercedAst["Coerced AST"]
    CanCoerce -- No --> TypeError
```

Sources: [src/utils/types.ts](). [src/compiler/astParser.ts:334-396]().

## Optimizations

The compiler applies various optimizations to reduce the element count and improve performance:

```mermaid
flowchart TD
    subgraph "Optimization Types"
        ConstantFolding["Constant Folding"]
        DeadCodeElimination["Dead Code Elimination"]
        ValueReplacement["Value Replacement"]
        StringOptimization["String Optimization"]
    end
    
    AST["AST"] --> OptimizationEnabled{"Optimization Enabled?"}
    OptimizationEnabled -- Yes --> ApplyOptimizations["Apply Optimizations"]
    OptimizationEnabled -- No --> SkipOptimizations["Skip Optimizations"]
    
    ApplyOptimizations --> ConstantFolding
    ConstantFolding --> DeadCodeElimination
    DeadCodeElimination --> ValueReplacement
    ValueReplacement --> StringOptimization
    
    StringOptimization --> OptimizedAST["Optimized AST"]
    SkipOptimizations --> UnoptimizedAST["Unoptimized AST"]
```

Sources: [src/compiler/compiler.ts:92-394](). [src/globalVars.ts:103-105](). [src/compiler/astToWorkshop.ts:116-130]().

## Translation System

OverPy supports multiple languages through its translation system:

```mermaid
flowchart TD
    subgraph "Translation Setup"
        TranslationDirective["#!translations directive"]
        TranslationFunc["_() function"]
        StringModifier["t string modifier"]
    end
    
    TranslationDirective --> SetupTranslation["Setup Translation"]
    SetupTranslation --> InitLanguages["Initialize Languages"]
    
    InitLanguages --> Compile["Compile With Translations"]
    
    Compile --> GeneratePoFiles["Generate .po Files"]
    GeneratePoFiles --> ImportPoFiles["Import Translated Strings"]
    
    ImportPoFiles --> TranslatedOutput["Translated Output"]
```

Sources: [src/compiler/compiler.ts:122-226](). [src/compiler/translations.ts](). [src/globalVars.ts:191-207]().

## Complete Compilation Pipeline

The following diagram shows the complete compilation pipeline from OverPy code to Workshop code:

```mermaid
flowchart TD
    Input["OverPy Code"] --> Compiler["compile()"]
    
    subgraph "Compilation Process"
        ResetState["Reset Global State"]
        ParseMainFile["Parse Main File"]
        SetupTranslation["Setup Translation"]
        Tokenization["Tokenize Content"]
        Parsing["Parse Tokens to AST"]
        RuleTransformation["Transform Rules AST"]
        OptimizeAST["Optimize AST"]
        GenerateWorkshop["Generate Workshop Code"]
    end
    
    Compiler --> ResetState
    ResetState --> ParseMainFile
    ParseMainFile --> SetupTranslation
    SetupTranslation --> Tokenization
    Tokenization --> Parsing
    Parsing --> RuleTransformation
    RuleTransformation --> OptimizeAST
    OptimizeAST --> GenerateWorkshop
    
    GenerateWorkshop --> Result["Compilation Result"]
```

Sources: [src/compiler/compiler.ts:47-317]().

## Conclusion

The OverPy compiler architecture follows a well-structured design that enables efficient transformation from OverPy code to Overwatch Workshop code. By using a multi-stage pipeline with tokenization, parsing, AST transformation, and code generation, it provides a powerful and flexible system for developing Overwatch game modes.

The compiler's modular design allows for easy extension and maintenance, while its optimization capabilities help developers create complex game modes within the Workshop's element limits.

---

