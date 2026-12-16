<!-- source: DeepWiki mcp.deepwiki.com · repo ben-sb/obfuscator-io-deobfuscator · page 3 Transformation Modules · fetched 2026-11-16 -->

# Transformation Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscator/helpers/variable.ts](src/deobfuscator/helpers/variable.ts)
- [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts](src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts)
- [src/deobfuscator/transformations/strings/stringRevealer.ts](src/deobfuscator/transformations/strings/stringRevealer.ts)
- [src/deobfuscator/transformations/variables/constantPropagator.ts](src/deobfuscator/transformations/variables/constantPropagator.ts)

</details>



This document covers the modular transformation system that implements individual deobfuscation techniques. Each transformation module is responsible for detecting and reversing specific obfuscation patterns applied by obfuscator.io.

For information about how transformations are orchestrated and configured, see [Configuration System](#2.3). For implementation details of specific transformation categories, see [String Transformations](#3.1), [Variable Transformations](#3.2), [Expression Transformations](#3.3), [Object Transformations](#3.4), [Control Flow Transformations](#3.5), and [Security Transformations](#3.6).

## Base Transformation Architecture

All transformation modules inherit from the abstract `Transformation` class and follow a consistent interface pattern. Each transformation defines static properties and implements the core execution logic.

```mermaid
classDiagram
    class Transformation {
        <<abstract>>
        +ast: t.File
        +static properties: TransformationProperties
        +execute(log: LogFunction): boolean*
        +hasChanged(): boolean
        +setChanged(): void
    }
    
    class TransformationProperties {
        +key: string
        +rebuildScopeTree: boolean
    }
    
    class StringRevealer {
        +static properties: TransformationProperties
        +execute(log: LogFunction): boolean
        -isDirectStringArrayDeclarator(node): boolean
        -isStringArrayFunction(node): boolean
        -isBasicStringArrayWrapper(node, arrayName): boolean
    }
    
    class ConstantPropgator {
        +static properties: TransformationProperties  
        +execute(log: LogFunction): boolean
    }
    
    class ProxyFunctionInliner {
        +static properties: TransformationProperties
        +execute(log: LogFunction): boolean
    }
    
    Transformation <|-- StringRevealer
    Transformation <|-- ConstantPropgator
    Transformation <|-- ProxyFunctionInliner
    Transformation --> TransformationProperties
```

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:21-25](), [src/deobfuscator/transformations/variables/constantPropagator.ts:7-11](), [src/deobfuscator/transformations/transformation.ts]()

## Transformation Pipeline Flow

The deobfuscation engine runs transformations in a specific order within iterative passes. Each transformation can create opportunities for subsequent transformations to make additional improvements.

```mermaid
flowchart TD
    START["Iteration Start"] --> UNUSED["UnusedVariableRemover"]
    UNUSED --> CONST["ConstantPropgator"]
    CONST --> REASSIGN["ReassignmentRemover"] 
    REASSIGN --> DEAD["DeadBranchRemover"]
    DEAD --> OBJ_PACK["ObjectPacker"]
    OBJ_PACK --> PROXY_FUNC["ProxyFunctionInliner"]
    PROXY_FUNC --> EXPR_SIMP["ExpressionSimplifier"]
    EXPR_SIMP --> SEQ_SPLIT["SequenceSplitter"]
    SEQ_SPLIT --> CTRL_FLOW["ControlFlowRecoverer"]
    CTRL_FLOW --> PROP_SIMP["PropertySimplifier"]
    PROP_SIMP --> ANTI_TAMP["AntiTamperRemover"]
    ANTI_TAMP --> OBJ_SIMP["ObjectSimplifier"]
    OBJ_SIMP --> STR_REV["StringRevealer"]
    
    STR_REV --> CHECK{"hasChanged() && iterations < 50"}
    CHECK -->|"true"| START
    CHECK -->|"false"| END["Pipeline Complete"]
    
    subgraph "Variable Analysis"
        CONST
        REASSIGN
        UNUSED
    end
    
    subgraph "String Processing"
        STR_REV
        PROXY_FUNC
    end
    
    subgraph "Structure Cleanup"
        EXPR_SIMP
        SEQ_SPLIT
        CTRL_FLOW
        OBJ_SIMP
    end
```

Sources: [src/deobfuscator/deobfuscator.ts]()

## Module Structure and Properties

Each transformation module defines static properties that control its behavior and integration with the deobfuscation engine.

| Property | Type | Purpose | Example Values |
|----------|------|---------|----------------|
| `key` | `string` | Unique identifier for configuration | `'stringRevealing'`, `'constantPropagation'` |
| `rebuildScopeTree` | `boolean` | Whether to rebuild scope after execution | `true` for most transformations |

```mermaid
graph LR
    subgraph "String Module"
        STR_PROPS["TransformationProperties<br/>key: 'stringRevealing'<br/>rebuildScopeTree: true"]
        STR_CLASS["StringRevealer"]
        STR_PROPS --> STR_CLASS
    end
    
    subgraph "Variable Module"  
        VAR_PROPS["TransformationProperties<br/>key: 'constantPropagation'<br/>rebuildScopeTree: true"]
        VAR_CLASS["ConstantPropgator"]
        VAR_PROPS --> VAR_CLASS
    end
    
    subgraph "Proxy Module"
        PROXY_HELPER["ProxyFunction<br/>ProxyFunctionVariable<br/>isProxyFunctionExpression()"]
        PROXY_CLASS["ProxyFunctionInliner"]
        PROXY_HELPER --> PROXY_CLASS
    end
    
    subgraph "Helper System"
        VAR_HELPER["ConstantVariable<br/>findConstantVariable()<br/>ConstantDeclarationVariable<br/>ConstantAssignmentVariable"]
        DECODE_HELPER["BasicStringDecoder<br/>Rc4StringDecoder<br/>Base64StringDecoder"]
    end
    
    STR_CLASS --> DECODE_HELPER
    VAR_CLASS --> VAR_HELPER
```

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:22-25](), [src/deobfuscator/transformations/variables/constantPropagator.ts:8-11](), [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:125-135]()

## Variable Analysis Foundation

The transformation system relies heavily on variable analysis to safely identify constants and track usage patterns. The `ConstantVariable` hierarchy provides the foundation for multiple transformations.

```mermaid
classDiagram
    class ConstantVariable~T~ {
        <<abstract>>
        +name: string
        +binding: Binding
        +expression: T
        +remove(): void*
    }
    
    class ConstantDeclarationVariable~T~ {
        -declaratorPath: NodePath~t.Node~
        +remove(): void
    }
    
    class ConstantAssignmentVariable~T~ {
        -declaratorPath: NodePath~t.Node~
        -assignmentPath: NodePath~t.AssignmentExpression~
        +remove(): void
    }
    
    class findConstantVariable {
        <<function>>
        +findConstantVariable~T~(path, isType, canBeFunction): ConstantVariable~T~ | undefined
    }
    
    ConstantVariable <|-- ConstantDeclarationVariable
    ConstantVariable <|-- ConstantAssignmentVariable
    findConstantVariable --> ConstantVariable
```

The `findConstantVariable` function analyzes AST paths to detect three patterns:
- Variable declarators with immediate initialization: `var x = 5;`
- Function declarations (when `canBeFunction` is true): `function f() { ... }`  
- Assignment expressions to uninitialized variables: `x = 5;` where `x` was declared without a value

Sources: [src/deobfuscator/helpers/variable.ts:4-25](), [src/deobfuscator/helpers/variable.ts:100-143](), [src/deobfuscator/transformations/variables/constantPropagator.ts:23-24]()

## Proxy Function System

The proxy function transformation handles function wrappers that simply forward calls to other functions or return simple expressions. The system uses type guards and expression validation to ensure safe inlining.

```mermaid
graph TD
    DETECT["isProxyFunctionExpression()"] --> VALIDATE["isProxyValue()"]
    VALIDATE --> CREATE["ProxyFunction / ProxyFunctionVariable"]
    CREATE --> REPLACE["getReplacement()"]
    REPLACE --> INLINE["replaceParameters()"]
    
    subgraph "Pattern Detection"
        DETECT
        ARROW["Arrow Function:<br/>params => expression"]
        BLOCK["Block Function:<br/>function(params) { return expression; }"]
        ARROW --> DETECT
        BLOCK --> DETECT
    end
    
    subgraph "Safety Validation"
        VALIDATE
        NO_SEQ["No SequenceExpression"]
        NO_ASSIGN["No AssignmentExpression"] 
        NO_FUNC["No nested Functions"]
        NO_SEQ --> VALIDATE
        NO_ASSIGN --> VALIDATE
        NO_FUNC --> VALIDATE
    end
    
    subgraph "Replacement Process"
        REPLACE
        COPY["copyExpression()"]
        PARAM_MAP["Parameter → Argument mapping"]
        COPY --> REPLACE
        PARAM_MAP --> INLINE
    end
```

Sources: [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:20-34](), [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:41-56](), [src/deobfuscator/transformations/proxyFunctions/proxyFunction.ts:76-84]()

## Change Tracking and Iteration Control

Transformations use a change tracking system to determine when the iterative deobfuscation process should continue. Each transformation calls `setChanged()` when it modifies the AST, and the engine checks `hasChanged()` to decide whether to run another iteration.

The transformation execution pattern follows this structure:

1. **AST Traversal**: Use `traverse(this.ast, { ... })` to visit nodes
2. **Pattern Detection**: Apply type guards and structural checks
3. **Safe Modification**: Verify scope and binding constraints  
4. **Change Notification**: Call `this.setChanged()` when modifications occur
5. **Result Reporting**: Return `this.hasChanged()` to indicate success

This pattern ensures transformations can build upon each other's work across multiple iterations while maintaining code correctness.

Sources: [src/deobfuscator/transformations/strings/stringRevealer.ts:34-305](), [src/deobfuscator/transformations/variables/constantPropagator.ts:20-48](), [src/deobfuscator/transformations/transformation.ts]()

---

