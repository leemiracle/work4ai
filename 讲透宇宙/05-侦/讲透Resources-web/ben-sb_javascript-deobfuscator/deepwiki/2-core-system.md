<!-- source: DeepWiki mcp.deepwiki.com · repo ben-sb/javascript-deobfuscator · page 2 Core System · fetched 2026-11-16 -->

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.ts](src/config.ts)
- [src/index.ts](src/index.ts)
- [src/modification.ts](src/modification.ts)
- [src/modifications/expressions/stringDecoder.ts](src/modifications/expressions/stringDecoder.ts)

</details>



The Core System serves as the central orchestration layer of the JavaScript deobfuscator, providing the main entry points and foundational logic for transforming obfuscated JavaScript into readable code. This page documents the primary components that drive the deobfuscation process.

For information about specific configuration options, see [Configuration System](#2.1). For details about command-line usage, see [CLI Interface](#2.2). For in-depth documentation on specific deobfuscation techniques, see [Deobfuscation Pipeline](#3).

## Main Entry Point: deobfuscate()

The central entry point of the deobfuscator is the `deobfuscate()` function defined in `src/index.ts`. This function accepts obfuscated JavaScript code and returns the deobfuscated result.

```mermaid
flowchart TD
    Input["Input: Obfuscated JS"] --> Deobfuscate["deobfuscate()"]
    Config["Optional Config"] --> Deobfuscate
    Deobfuscate --> Parse["Parse to AST<br>(parseModule/parseScript)"]
    Parse --> BuildPipeline["Build Modification Pipeline"]
    BuildPipeline --> ExecutePipeline["Execute Pipeline<br>(modification.execute())"]
    ExecutePipeline --> Cleanup["Clean AST<br>(CleanupHelper.cleanup())"]
    Cleanup --> Generate["Generate Code<br>(codeGen)"]
    Generate --> Output["Output: Deobfuscated JS"]
```

### Function Signature

```
export function deobfuscate(source: string, parsedConfig?: Partial<Config>): string
```

The function's implementation follows these key steps:

1. Merge the provided configuration with default values
2. Parse the source code into an AST using Shift-parser
3. Construct a modification pipeline based on enabled configuration options
4. Execute each modification in sequence
5. Clean up the AST by removing empty statements
6. Generate and return the deobfuscated code

Sources: [src/index.ts:44-99]()

## Default Configuration

The Core System defines a comprehensive default configuration that enables most deobfuscation techniques while keeping a few optional ones disabled.

```mermaid
classDiagram
    class "defaultConfig" {
        +verbose: false
        +isModule: false
    }
    
    class "arrays" {
        +unpackArrays: true
        +removeArrays: true
    }
    
    class "proxyFunctions" {
        +replaceProxyFunctions: true
        +removeProxyFunctions: true
    }
    
    class "expressions" {
        +simplifyExpressions: true
        +removeDeadBranches: true
        +undoStringOperations: true
    }
    
    class "miscellaneous" {
        +beautify: true
        +simplifyProperties: true
        +renameHexIdentifiers: false
    }
    
    "defaultConfig" *-- "arrays"
    "defaultConfig" *-- "proxyFunctions" 
    "defaultConfig" *-- "expressions"
    "defaultConfig" *-- "miscellaneous"
```

The default configuration values are:

| Category | Option | Default Value | Purpose |
|----------|--------|---------------|---------|
| Root | `verbose` | `false` | Enable detailed logging |
| Root | `isModule` | `false` | Parse input as ES module |
| Arrays | `unpackArrays` | `true` | Unpack array-based obfuscation |
| Arrays | `removeArrays` | `true` | Remove arrays after unpacking |
| ProxyFunctions | `replaceProxyFunctions` | `true` | Replace proxy function calls |
| ProxyFunctions | `removeProxyFunctions` | `true` | Remove proxy functions after replacement |
| Expressions | `simplifyExpressions` | `true` | Simplify complex expressions |
| Expressions | `removeDeadBranches` | `true` | Remove unreachable code branches |
| Expressions | `undoStringOperations` | `true` | Decode obfuscated strings |
| Miscellaneous | `beautify` | `true` | Format output code |
| Miscellaneous | `simplifyProperties` | `true` | Simplify property access |
| Miscellaneous | `renameHexIdentifiers` | `false` | Rename hexadecimal variable names |

Sources: [src/index.ts:15-36](), [src/config.ts:1-30]()

## The Abstract Modification Class

The foundation of the modification pipeline is the abstract `Modification` class. This class provides a common interface that all concrete modifications implement.

```mermaid
classDiagram
    class "Modification" {
        <<abstract>>
        +string name
        +Shift.Script ast
        +constructor(name, ast)
        +execute()* void
    }
    
    "Modification" <|-- "ProxyRemover"
    "Modification" <|-- "ExpressionSimplifier"
    "Modification" <|-- "ArrayUnpacker"
    "Modification" <|-- "DeadBranchRemover"
    "Modification" <|-- "PropertySimplifier"
    "Modification" <|-- "StringDecoder"
    "Modification" <|-- "VariableRenamer"
```

The `Modification` class:
- Stores a `name` property used for logging and identification
- Holds a reference to the `ast` being modified
- Defines an abstract `execute()` method that all concrete modifications must implement

This design allows all modifications to be handled consistently in the pipeline and enables the Core System to execute them in a uniform way.

Sources: [src/modification.ts:3-21]()

## Modification Pipeline Construction

One of the key responsibilities of the Core System is to build the modification pipeline based on the configuration.

```mermaid
flowchart TD
    Config["Configuration"] --> BuildPipeline["Build Pipeline"]
    
    subgraph "Pipeline Construction"
        direction TB
        CheckProxy["config.proxyFunctions.replaceProxyFunctions?"] --> |"true"| AddProxy["Add ProxyRemover"]
        CheckExpr["config.expressions.simplifyExpressions?"] --> |"true"| AddExpr["Add ExpressionSimplifier"]
        CheckArray["config.arrays.unpackArrays?"] --> |"true"| AddArray["Add ArrayUnpacker"]
        CheckExpr2["config.expressions.simplifyExpressions?"] --> |"true"| AddExpr2["Add ExpressionSimplifier (2nd pass)"]
        CheckBranch["config.expressions.removeDeadBranches?"] --> |"true"| AddBranch["Add DeadBranchRemover"]
        CheckProp["config.miscellaneous.simplifyProperties?"] --> |"true"| AddProp["Add PropertySimplifier"]
        CheckString["config.expressions.undoStringOperations?"] --> |"true"| AddString["Add StringDecoder"]
        CheckRename["config.miscellaneous.renameHexIdentifiers?"] --> |"true"| AddRename["Add VariableRenamer"]
    end
    
    BuildPipeline --> Pipeline["modifications array"]
```

The pipeline construction follows a conditional pattern where each modification is added only if its corresponding configuration option is enabled:

```
if (config.proxyFunctions.replaceProxyFunctions) {
    modifications.push(new ProxyRemover(ast, config.proxyFunctions.removeProxyFunctions));
}
```

A notable aspect of the pipeline is that the `ExpressionSimplifier` is added twice when enabled - once before and once after array unpacking. This strategic order is essential because array unpacking often reveals new expressions that can be further simplified.

Sources: [src/index.ts:49-82]()

## Pipeline Execution

After constructing the modification pipeline, the Core System executes each modification in sequence.

```mermaid
sequenceDiagram
    participant "deobfuscate()" as Core
    participant "modifications[]" as Mods
    participant "ProxyRemover" as M1
    participant "ExpressionSimplifier" as M2
    participant "ArrayUnpacker" as M3
    participant "CleanupHelper" as CH
    participant "codeGen()" as CG
    
    Core->>Mods: Build modifications array
    
    loop For each modification
        Core->>Core: Log if verbose mode
        
        alt ProxyRemover
            Core->>M1: execute()
            M1->>M1: findProxyFunctions()
            M1->>M1: findAliases()
            M1->>M1: replaceProxyFunctionUsages()
            M1->>M1: removeProxyFunctions()
            M1-->>Core: AST modified
        else ExpressionSimplifier
            Core->>M2: execute()
            M2->>M2: simplifyExpressions()
            M2-->>Core: AST modified
        else ArrayUnpacker
            Core->>M3: execute()
            M3->>M3: findArrays()
            M3->>M3: unpackArrays()
            M3->>M3: removeArrays()
            M3-->>Core: AST modified
        else Other modifications
            Core->>Mods: execute()
            Mods-->>Core: AST modified
        end
    end
    
    Core->>CH: cleanup(ast)
    CH-->>Core: Empty statements removed
    
    Core->>CG: codeGen(ast, ...)
    CG-->>Core: Return deobfuscated code
```

The execution process:
1. For each modification in the pipeline:
   - If verbose logging is enabled, log which modification is being executed
   - Call the modification's `execute()` method
2. After all modifications are executed, clean up the AST with `CleanupHelper.cleanup(ast)`
3. Generate the final code using the Shift code generator

Sources: [src/index.ts:84-98]()

## Post-Processing and Code Generation

After the modification pipeline has been executed, the Core System performs two final steps:

1. **AST Cleanup**: The `CleanupHelper.cleanup(ast)` method is called to remove empty statements and other artifacts from the AST.

2. **Code Generation**: The modified AST is converted back to JavaScript code using the Shift code generator. If the `beautify` option is enabled, the `FormattedCodeGen` generator is used to produce formatted code.

```
const output = config.miscellaneous.beautify
    ? codeGen(ast, new FormattedCodeGen())
    : codeGen(ast);
```

Sources: [src/index.ts:93-97]()

## String Decoder Example

To illustrate how the Core System interacts with a specific modification, let's look at the `StringDecoder` which is one of the modifications in the pipeline.

```mermaid
flowchart TD
    Core["Core: deobfuscate()"] --> |"creates"| SD["StringDecoder(ast)"]
    Core --> |"calls"| Exec["StringDecoder.execute()"]
    
    subgraph "StringDecoder Execution Flow"
        Exec --> Find["findStringEncodingFunction()"]
        Find --> Undo["undoStringOperations()"]
        
        Undo --> |"traverses AST"| Check["Check string patterns"]
        
        Check --> Rev["isReversedString()<br>\"dlroW olleH\".split(\"\").reverse().join(\"\")"]
        Check --> Char["isCharCodesString()<br>String.fromCharCode(72,101,108,108,111)"]
        Check --> XOR["isStringEncodingFunctionCall()<br>_0x6f26a(\"65.108.101.101.102\")"]
        
        Rev --> |"replace with"| DecRev["\"Hello World\""]
        Char --> |"replace with"| DecChar["\"Hello\""]
        XOR --> |"replace with"| DecXOR["decoded string"]
    end
    
    Exec --> |"AST modified"| Core
```

The `StringDecoder` integrates with the Core System as follows:

1. Core System creates a `StringDecoder` instance when its configuration option is enabled
2. Core System calls the `execute()` method during pipeline execution
3. `StringDecoder` performs its specific logic:
   - Searches for string encoding functions in the AST
   - Traverses the AST to find patterns of obfuscated strings
   - Replaces obfuscated strings with their decoded equivalents
4. The modifications are applied directly to the AST
5. Control returns to the Core System, which proceeds with the next modification

This pattern applies to all modifications in the pipeline, allowing the Core System to orchestrate the deobfuscation process without needing to understand the specific techniques used by each modification.

Sources: [src/modifications/expressions/stringDecoder.ts:26-208]()

## Summary

The Core System is the central orchestration layer of the JavaScript deobfuscator. Its primary responsibilities are:

1. Providing the main entry point (`deobfuscate()` function)
2. Defining the default configuration
3. Building and executing the modification pipeline
4. Cleaning up the AST after modifications
5. Generating the deobfuscated code

The design follows solid software engineering principles:
- Separation of concerns between the core system and the individual modifications
- A common interface for all modifications through the abstract `Modification` class
- Configurability through a comprehensive configuration system
- Pipeline-based processing for applying multiple transformations in sequence

This architecture makes the deobfuscator both flexible and extensible, allowing it to handle a wide variety of obfuscation techniques while providing a consistent interface for users.

Sources: [src/index.ts:1-100](), [src/modification.ts:1-22]()

---

