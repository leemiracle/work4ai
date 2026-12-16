<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSecurity/restringer · page 4 Module System · fetched 2026-11-16 -->

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/index.js](src/modules/safe/index.js)
- [src/modules/safe/simplifyIfStatements.js](src/modules/safe/simplifyIfStatements.js)
- [src/modules/unsafe/resolveBuiltinCalls.js](src/modules/unsafe/resolveBuiltinCalls.js)
- [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js](src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js)

</details>



This document covers REstringer's modular deobfuscation architecture, explaining how individual transformation modules are organized, classified, and executed. For detailed information about specific safe modules, see [Safe Modules](#4.1). For unsafe modules that use sandboxed evaluation, see [Unsafe Modules](#4.2). For implementation examples of key modules, see [Specific Module Examples](#4.3).

## Module System Overview

REstringer implements a modular deobfuscation architecture where individual transformation techniques are encapsulated as separate modules. This design allows for flexible combination of deobfuscation strategies and enables iterative application until no further transformations are possible.

```mermaid
graph TB
    subgraph "Module Categories"
        SafeModules["Safe Modules<br/>(29 modules)"]
        UnsafeModules["Unsafe Modules<br/>(10+ modules)"]
    end
    
    subgraph "Safe Module Examples"
        unwrapSimpleOperations["unwrapSimpleOperations"]
        resolveProxyCalls["resolveProxyCalls"] 
        simplifyIfStatements["simplifyIfStatements"]
        removeDeadNodes["removeDeadNodes"]
        unwrapIIFEs["unwrapIIFEs"]
    end
    
    subgraph "Unsafe Module Examples"
        resolveBuiltinCalls["resolveBuiltinCalls"]
        resolveLocalCalls["resolveLocalCalls"]
        resolveInjectedPrototypeMethodCalls["resolveInjectedPrototypeMethodCalls"]
        resolveEvalCalls["resolveEvalCalls"]
    end
    
    subgraph "Module Interface"
        ArboristInput["Arborist (input)"]
        CandidateFilter["candidateFilter function"]
        ArboristOutput["Arborist (output)"]
    end
    
    subgraph "Execution Context"
        SafeExecution["Direct AST manipulation"]
        UnsafeExecution["Sandbox + evalInVm"]
    end
    
    SafeModules --> unwrapSimpleOperations
    SafeModules --> resolveProxyCalls
    SafeModules --> simplifyIfStatements
    SafeModules --> removeDeadNodes
    SafeModules --> unwrapIIFEs
    
    UnsafeModules --> resolveBuiltinCalls
    UnsafeModules --> resolveLocalCalls
    UnsafeModules --> resolveInjectedPrototypeMethodCalls
    UnsafeModules --> resolveEvalCalls
    
    ArboristInput --> SafeModules
    ArboristInput --> UnsafeModules
    CandidateFilter --> SafeModules
    CandidateFilter --> UnsafeModules
    
    SafeModules --> SafeExecution
    UnsafeModules --> UnsafeExecution
    
    SafeExecution --> ArboristOutput
    UnsafeExecution --> ArboristOutput
```

Sources: [src/modules/safe/index.js:1-30](), [src/modules/unsafe/resolveBuiltinCalls.js:44-75](), [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js:17-48]()

## Module Classification

REstringer modules are classified into two primary categories based on their execution safety and the transformations they perform.

### Safe Modules

Safe modules perform transformations using only static AST analysis and manipulation without executing potentially dangerous code. These modules operate on the Abstract Syntax Tree directly and include transformations such as:

- Constant folding and expression simplification
- Dead code elimination  
- Control flow simplification
- Identifier and reference resolution
- Structural normalization

Safe modules are located in `src/modules/safe/` and are exported through the index file at [src/modules/safe/index.js:1-30]().

### Unsafe Modules

Unsafe modules perform transformations that require dynamic code execution to resolve obfuscated constructs. These modules use the `Sandbox` class and `evalInVm` utility to safely execute code in an isolated environment. Examples include:

- Resolving builtin function calls with literal arguments
- Evaluating mathematical expressions and string operations
- Resolving dynamically constructed function calls
- Processing injected prototype methods

Unsafe modules implement additional safety measures including candidate filtering and error handling to prevent malicious code execution.

Sources: [src/modules/safe/index.js:1-30](), [src/modules/unsafe/resolveBuiltinCalls.js:1-77](), [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js:1-49]()

## Module Execution Flow

The module system follows a standardized execution pattern where modules are applied iteratively until no further changes occur.

```mermaid
flowchart TD
    ArboristInput["Arborist Instance"]
    
    subgraph "Module Execution Loop"
        direction TB
        SafePhase["Safe Module Phase"]
        UnsafePhase["Unsafe Module Phase"]
        ChangeDetection["Change Detection"]
        SafePhase --> UnsafePhase
        UnsafePhase --> ChangeDetection
        ChangeDetection -->|"Changes Made"| SafePhase
        ChangeDetection -->|"No Changes"| Complete["Complete"]
    end
    
    subgraph "Safe Module Processing"
        SafeFilter["candidateFilter application"]
        SafeAST["AST node matching"]
        SafeTransform["Direct transformation"]
        SafeMarking["arb.markNode calls"]
        
        SafeFilter --> SafeAST
        SafeAST --> SafeTransform
        SafeTransform --> SafeMarking
    end
    
    subgraph "Unsafe Module Processing"
        UnsafeFilter["candidateFilter application"]
        UnsafeAST["AST node matching"]
        SandboxCreation["Sandbox instantiation"]
        CodeEval["evalInVm execution"]
        SafetyCheck["badValue validation"]
        UnsafeMarking["arb.markNode calls"]
        
        UnsafeFilter --> UnsafeAST
        UnsafeAST --> SandboxCreation
        SandboxCreation --> CodeEval
        CodeEval --> SafetyCheck
        SafetyCheck --> UnsafeMarking
    end
    
    ArboristInput --> SafePhase
    SafePhase --> SafeFilter
    UnsafePhase --> UnsafeFilter
    
    Complete --> ArboristOutput["Modified Arborist"]
```

Sources: [src/modules/unsafe/resolveBuiltinCalls.js:44-75](), [src/modules/safe/simplifyIfStatements.js:7-44]()

## Module Interface and Structure

All REstringer modules follow a standardized interface pattern that ensures consistent integration with the deobfuscation pipeline.

### Standard Module Signature

Each module exports a default function with the following signature:

```javascript
function moduleName(arb, candidateFilter = () => true)
```

Where:
- `arb`: An `Arborist` instance containing the AST to be transformed
- `candidateFilter`: An optional function to filter which nodes should be considered for transformation
- Returns: The modified `Arborist` instance

### Module Implementation Pattern

Modules typically follow this implementation pattern:

1. **Node Selection**: Query the AST for relevant node types using `arb.ast[0].typeMap`
2. **Filtering**: Apply the candidate filter and module-specific criteria  
3. **Transformation**: Perform the deobfuscation transformation
4. **Marking**: Use `arb.markNode()` to register changes
5. **Error Handling**: Wrap transformations in try-catch blocks

Example from `simplifyIfStatements`:

[src/modules/safe/simplifyIfStatements.js:8-16]() demonstrates the standard node selection pattern, while [src/modules/safe/simplifyIfStatements.js:19-29]() shows the transformation and marking logic.

For unsafe modules, additional components include:

- **Sandbox Management**: Creating and reusing `Sandbox` instances [src/modules/unsafe/resolveBuiltinCalls.js:45-65]()
- **Safe Evaluation**: Using `evalInVm` with `badValue` checking [src/modules/unsafe/resolveBuiltinCalls.js:66-68]()
- **Context Handling**: Building execution context for complex evaluations [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js:30-32]()

Sources: [src/modules/safe/simplifyIfStatements.js:7-44](), [src/modules/unsafe/resolveBuiltinCalls.js:44-75](), [src/modules/unsafe/resolveInjectedPrototypeMethodCalls.js:17-48]()

## Module Registration and Discovery

REstringer uses a file-based module discovery system where modules are automatically loaded from the file system structure.

### Safe Module Registration

Safe modules are registered through explicit exports in the index file [src/modules/safe/index.js:1-30](). Each module is imported dynamically using ES6 `import()` syntax and re-exported with its original name.

### Module Categories by Functionality

The safe modules can be categorized by their primary function:

| Category | Modules | Purpose |
|----------|---------|---------|
| **Normalization** | `normalizeComputed`, `normalizeEmptyStatements` | Standardize AST structure |
| **Dead Code** | `removeDeadNodes`, `removeRedundantBlockStatements` | Eliminate unused code |
| **Sequence Processing** | `rearrangeSequences`, `replaceSequencesWithExpressions` | Simplify sequence expressions |
| **Function Unwrapping** | `unwrapFunctionShells`, `unwrapIIFEs`, `unwrapSimpleOperations` | Remove function wrappers |
| **Identifier Resolution** | `replaceIdentifierWithFixedAssignedValue`, `resolveProxyCalls` | Resolve variable references |
| **Control Flow** | `simplifyIfStatements`, `resolveDeterministicIfStatements` | Simplify conditional logic |

### Unsafe Module Organization

Unsafe modules are organized as individual files in `src/modules/unsafe/` and are loaded dynamically by the main deobfuscation engine. Each unsafe module handles specific obfuscation patterns that require dynamic evaluation.

Sources: [src/modules/safe/index.js:1-30]()

---

