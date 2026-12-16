<!-- source: DeepWiki mcp.deepwiki.com · repo alangpierce/sucrase · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TokenProcessor.ts](src/TokenProcessor.ts)
- [src/index.ts](src/index.ts)
- [src/parser/plugins/flow.ts](src/parser/plugins/flow.ts)
- [src/parser/tokenizer/index.ts](src/parser/tokenizer/index.ts)
- [src/parser/traverser/expression.ts](src/parser/traverser/expression.ts)
- [src/parser/traverser/lval.ts](src/parser/traverser/lval.ts)
- [src/parser/traverser/statement.ts](src/parser/traverser/statement.ts)
- [src/transformers/FlowTransformer.ts](src/transformers/FlowTransformer.ts)
- [src/transformers/RootTransformer.ts](src/transformers/RootTransformer.ts)
- [src/util/formatTokens.ts](src/util/formatTokens.ts)
- [test/flow-test.ts](test/flow-test.ts)
- [test/index-test.ts](test/index-test.ts)
- [test/tokens-test.ts](test/tokens-test.ts)

</details>



This document provides a high-level overview of Sucrase's architecture, explaining its key components and design philosophy. For specific details on how to use Sucrase, see [Installation & Usage](#1.1), and for information about how each transformation works, see [Language Transformations](#3).

Sucrase is designed around a token-based transformation approach, in contrast to traditional compilers that build a complete Abstract Syntax Tree (AST). This design choice prioritizes speed and focuses on a specific set of transformations rather than being a general-purpose JavaScript compiler.

## High-Level Architecture

```mermaid
flowchart TD
    Code["Source Code"] --> Parser["Parser System"]
    Parser --> Tokens["Token Stream"]
    Tokens --> TransformPipeline["Transformation Pipeline"]
    
    TransformPipeline --> RootTransformer["RootTransformer"]
    
    RootTransformer --> |orchestrates| TSTransformer["TypeScript Transformer"]
    RootTransformer --> |orchestrates| FlowTransformer["Flow Transformer"]
    RootTransformer --> |orchestrates| JSXTransformer["JSX Transformer"]
    RootTransformer --> |orchestrates| ImportTransformer["Import/Export Transformer"]
    RootTransformer --> |orchestrates| OCTransformer["Optional Chaining Transformer"]
    
    TSTransformer & FlowTransformer & JSXTransformer & ImportTransformer & OCTransformer --> TransformedCode["Transformed JavaScript"]
    
    HelperManager["Helper Manager"] --> TSTransformer
    HelperManager --> JSXTransformer
    HelperManager --> OCTransformer
    HelperManager --> ImportTransformer
    
    subgraph "External Interfaces"
        CLI["Command Line Interface"] 
        API["JavaScript API"]
        RequireHook["Node.js Require Hook"]
    end
    
    CLI & API & RequireHook --> TransformPipeline
```

Sources: [src/index.ts:30-70](), [src/transformers/RootTransformer.ts:1-60]()

## Token-Based Transformation

Sucrase uses a fundamentally different approach compared to most JavaScript transpilers:

```mermaid
flowchart LR
    subgraph "Traditional Compiler Pipeline"
        Code1["Source Code"] --> Parser1["Parser"] 
        Parser1 --> AST["Full AST"] 
        AST --> Transforms["AST Transformations"]
        Transforms --> CodeGen["Code Generation"]
        CodeGen --> Output1["Output Code"]
    end
    
    subgraph "Sucrase Pipeline"
        Code2["Source Code"] --> TokenGeneration["Tokenization"] 
        TokenGeneration --> TokenStream["Token Stream"] 
        TokenStream --> TokenTransform["Token Transformations"]
        TokenTransform --> Output2["Output Code"]
    end
```

Instead of building a complete Abstract Syntax Tree (AST), Sucrase works directly with a token stream. This approach allows for:

1. **Speed**: Processing tokens is faster than building and traversing a full AST
2. **Focused Transformations**: Each transformer only needs to handle specific token patterns
3. **Simplified Logic**: Without the need to maintain a full AST, the code is more straightforward

Sources: [src/TokenProcessor.ts:1-50](), [src/index.ts:35-70]()

## Core Components

### SucraseContext

The `SucraseContext` serves as the central container for all information needed during transformation:

```mermaid
classDiagram
    class SucraseContext {
        tokenProcessor: TokenProcessor
        scopes: Array~Scope~
        nameManager: NameManager
        importProcessor: CJSImportProcessor | null
        helperManager: HelperManager
    }
    
    SucraseContext --> TokenProcessor
    SucraseContext --> Scope
    SucraseContext --> NameManager
    SucraseContext --> CJSImportProcessor
    SucraseContext --> HelperManager
```

All transformers operate on this shared context, which is created at the beginning of the transformation process.

Sources: [src/index.ts:20-26]()

### TokenProcessor

The `TokenProcessor` is responsible for manipulating the token stream during transformation. It provides methods to:

- Navigate the token stream (`next()`, `prev()`, etc.)
- Match token patterns (`matches1()`, `matches2()`, etc.)
- Modify tokens (`replaceToken()`, `removeToken()`, etc.)
- Track token context and metadata

```typescript
// Core token manipulation methods
replaceToken(newCode: string): void;
removeToken(): void;
copyToken(): void;
```

Sources: [src/TokenProcessor.ts:1-100](), [src/TokenProcessor.ts:184-208]()

### RootTransformer

The `RootTransformer` is the orchestrator of the transformation process. It:

1. Sets up and manages all other transformers
2. Processes each token, delegating to the appropriate transformer
3. Handles class transformations and special cases
4. Combines outputs from all transformers

```mermaid
flowchart TD
    subgraph "RootTransformer"
        Init["Initialize Transformers"] --> Process["Process Tokens"]
        Process --> Combine["Combine Results"]
    end
    
    Process --> |"for each token"| Match["Match Token Type"]
    Match --> |"delegate to"| Transformer["Appropriate Transformer"]
    Match --> |"class declaration?"| ProcessClass["Process Class"]
    
    Transformer --> |"processed"| NextToken["Next Token"]
    ProcessClass --> NextToken
    NextToken --> |"more tokens?"| Match
```

Sources: [src/transformers/RootTransformer.ts:28-173](), [src/transformers/RootTransformer.ts:199-212]()

## Transformation Pipeline

The transformation pipeline is the core of Sucrase's operation. It takes source code as input and produces transformed code as output.

```mermaid
flowchart TD
    InputCode["Input Code"] --> Parse["Parse"]
    Parse --> Tokens["Token Stream"]
    Tokens --> CreateContext["Create SucraseContext"]
    
    CreateContext --> RootTransformer["Create RootTransformer"]
    RootTransformer --> ProcessTokens["Process Each Token"]
    
    ProcessTokens --> |"TypeScript token?"| TSTransformer["TypeScriptTransformer"]
    ProcessTokens --> |"Flow token?"| FlowTransformer["FlowTransformer"]
    ProcessTokens --> |"JSX token?"| JSXTransformer["JSXTransformer"]
    ProcessTokens --> |"Import/Export token?"| ImportTransformer["Import Transformer"]
    ProcessTokens --> |"Optional chaining?"| OCTransformer["OptionalChainingTransformer"]
    
    TSTransformer & FlowTransformer & JSXTransformer & ImportTransformer & OCTransformer --> ProcessedTokens["Processed Tokens"]
    
    ProcessedTokens --> GenerateResult["Generate Result"]
    GenerateResult --> OutputCode["Output Code"]
    
    CreateContext --> HelperManager["Helper Manager"]
    HelperManager --> |"provides runtime helpers"| GenerateResult
```

The pipeline consists of these key steps:

1. **Parsing**: The source code is tokenized into a stream of tokens
2. **Context Creation**: A `SucraseContext` is created with all necessary components
3. **Transformation**: Each token is processed by the appropriate transformer
4. **Result Generation**: The transformed tokens are combined into the final output code

Sources: [src/index.ts:35-70](), [src/transformers/RootTransformer.ts:135-173]()

## Parser System

Sucrase's parser is based on a modified version of Babel's parser, but streamlined to focus on tokenization rather than full AST generation.

```mermaid
flowchart TD
    Code["Source Code"] --> Tokenizer["Tokenizer"]
    Tokenizer --> TokenStream["Token Stream"]
    
    subgraph "Token Information"
        Type["Token Type"]
        Value["Raw Value"]
        Start["Start Position"]
        End["End Position"]
        Metadata["Extra Metadata"]
    end
    
    TokenStream --> Type & Value & Start & End & Metadata
    
    subgraph "Parser Plugins"
        TSPlugin["TypeScript Plugin"]
        FlowPlugin["Flow Plugin"]
        JSXPlugin["JSX Plugin"]
    end
    
    Tokenizer <--> TSPlugin & FlowPlugin & JSXPlugin
```

Key components of the parser:

1. **Tokenizer**: Breaks down code into a stream of tokens
2. **Scope Tracking**: Tracks variable scope to inform transformations
3. **Language Plugins**: Extensions for TypeScript, Flow, and JSX syntax

Sources: [src/parser/tokenizer/index.ts:111-166](), [src/parser/traverser/statement.ts:90-100](), [src/parser/traverser/expression.ts:95-110]()

## Transformers

Sucrase uses a set of specialized transformers, each focused on a specific language feature:

```mermaid
classDiagram
    class Transformer {
        <<abstract>>
        +process(): boolean
        +getPrefixCode(): string
        +getHoistedCode(): string
        +getSuffixCode(): string
    }
    
    Transformer <|-- TypeScriptTransformer
    Transformer <|-- FlowTransformer
    Transformer <|-- JSXTransformer
    Transformer <|-- CJSImportTransformer
    Transformer <|-- ESMImportTransformer
    Transformer <|-- OptionalChainingNullishTransformer
    Transformer <|-- ReactDisplayNameTransformer
    
    class RootTransformer {
        -transformers: Array~Transformer~
        +transform(): RootTransformerResult
        +processToken(): void
        +processClass(): void
    }
    
    RootTransformer o--> Transformer : contains
```

Each transformer implements the `process()` method, which is called for each token. It returns `true` if it processed the token, or `false` if it did not handle the token.

### TypeScript Transformer

Removes TypeScript-specific syntax:
- Type annotations and interfaces
- Type assertions
- Enum declarations
- Access modifiers

### Flow Transformer

Similar to the TypeScript transformer, but handles Flow syntax:
- Flow type annotations
- Type imports/exports
- Flow-specific syntax like opaque types

```typescript
// Sample Flow transformation
// Before: function foo(x: string): number { return x.length; }
// After:  function foo(x) { return x.length; }
```

Sources: [src/transformers/FlowTransformer.ts:1-20](), [test/flow-test.ts:1-25]()

### JSX Transformer

Transforms JSX syntax into function calls:
- Classic React.createElement calls
- Newer jsxRuntime/jsx-dev-runtime format
- Handles fragments, props, and children

### Import/Export Transformer

Transforms ES module syntax to CommonJS:
- import → require()
- export → module.exports/exports
- Dynamic imports
- Import/export type removal

Sources: [src/transformers/RootTransformer.ts:78-116]()

## Helper System

Some transformations require runtime helper functions to be injected into the output code. The `HelperManager` manages these helpers:

```mermaid
flowchart LR
    Transformer["Transformer"] --> |"requests helper"| HelperManager["HelperManager"]
    HelperManager --> |"manages"| HelperNames["Helper Name Registry"]
    HelperNames --> |"deduplicate"| UniqueHelpers["Unique Helper Functions"]
    UniqueHelpers --> |"inject"| OutputCode["Output Code"]
    
    subgraph "Helper Types"
        OptionalChaining["Optional Chaining"]
        NullishCoalescing["Nullish Coalescing"]
        JSXHelpers["JSX Helpers"]
    end
    
    HelperManager --> OptionalChaining & NullishCoalescing & JSXHelpers
```

The helper system:
1. Allows transformers to request helper functions by name
2. Deduplicates helpers to avoid code duplication
3. Injects helper code into the output at the appropriate location

Sources: [src/index.ts:23-26](), [src/transformers/RootTransformer.ts:36-36]()

## Token Processing

Sucrase's transformation is centered around token processing:

```mermaid
flowchart TD
    start["Start Processing"] --> reset["Reset TokenProcessor"]
    reset --> processBalanced["Process Balanced Code"]
    processBalanced --> addPrefixes["Add Transformer Prefixes"]
    addPrefixes --> addHelpers["Add Helper Functions"]
    addHelpers --> addSuffixes["Add Transformer Suffixes"]
    addSuffixes --> finish["Finish Processing"]
    
    subgraph "Process Balanced Code"
        nextToken["Get Next Token"] --> checkClass["Check for Class"]
        checkClass --> |"Is Class"| processClass["Process Class"]
        checkClass --> |"Not Class"| delegateTransformer["Delegate to Transformer"]
        delegateTransformer --> |"Not Processed"| copyToken["Copy Token"]
        processClass & copyToken --> nextToken
    end
```

Key methods in token processing:
- `processToken()`: Processes a single token
- `processClass()`: Handles class declarations and transformations
- `processBalancedCode()`: Processes tokens while maintaining balanced brackets/braces

Sources: [src/transformers/RootTransformer.ts:175-197](), [src/transformers/RootTransformer.ts:199-212]()

## Class Transformation

Class transformations are handled specially to support features like class fields:

```mermaid
flowchart TD
    classDecl["Class Declaration"] --> getInfo["Get Class Info"]
    getInfo --> checkInit["Check Initializers"]
    
    checkInit --> |"Has Initializers"| transformInit["Transform Initializers"]
    transformInit --> processBody["Process Class Body"]
    
    checkInit --> |"No Initializers"| processBody
    
    processBody --> transformFields["Transform Class Fields"]
    transformFields --> addMethods["Add Class Methods"]
    addMethods --> result["Transformed Class"]
```

The class transformation process:
1. Collects information about the class (fields, constructors, etc.)
2. Transforms class fields into initializer methods
3. Adds constructor initialization code if needed
4. Removes TypeScript/Flow-specific syntax

Sources: [src/transformers/RootTransformer.ts:225-263](), [src/transformers/RootTransformer.ts:269-357]()

## Summary

Sucrase's architecture is designed for speed and focused transformations. By working directly with tokens rather than an AST, it achieves significantly faster transformation times than traditional compilers. The modular transformer system allows for clean separation of concerns, with each transformer handling a specific language feature.

This token-based approach, combined with the focused set of supported transformations, is what allows Sucrase to achieve its primary goal: providing fast compilation for modern JavaScript development.

---

