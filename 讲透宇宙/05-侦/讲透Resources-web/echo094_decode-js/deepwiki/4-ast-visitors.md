<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · page 4 AST Visitors · fetched 2026-11-16 -->

# AST Visitors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin/obfuscator.js](src/plugin/obfuscator.js)
- [src/visitor/calculate-constant-exp.js](src/visitor/calculate-constant-exp.js)
- [src/visitor/lint-if-statement.js](src/visitor/lint-if-statement.js)
- [src/visitor/merge-object.js](src/visitor/merge-object.js)

</details>



This page provides a comprehensive overview of the Abstract Syntax Tree (AST) visitor implementations used throughout the decode-js deobfuscation framework. These visitors are the core components that perform transformations on JavaScript code to reverse obfuscation techniques.

For information about how these visitors are used by specific plugins, see [Deobfuscation Plugins](#3).

## Overview

AST visitors in decode-js examine and transform the Abstract Syntax Tree representation of JavaScript code. Each visitor is designed to address specific aspects of obfuscated code, from calculating constant expressions to restructuring control flow.

```mermaid
flowchart TD
    subgraph "AST Visitor System"
        direction TB
        InputAST["Obfuscated Code AST"] --> VisitorPipeline
        VisitorPipeline --> OutputAST["Transformed AST"]
        
        subgraph "VisitorPipeline"
            direction TB
            ConstantFolding["Constant Expression Calculation"] --> CodeStructure["Code Structure Transformation"]
            CodeStructure --> DeadCode["Dead Code Removal"]
            DeadCode --> CodeCleanup["Code Cleanup"]
            CodeCleanup --> EnvUnlocking["Environment Protection Removal"]
        end
    end
```

Sources: [src/plugin/obfuscator.js:619-628](), [src/plugin/obfuscator.js:1076-1087]()

## Visitor Architecture

The AST visitors in decode-js follow Babel's visitor pattern. Each visitor targets specific AST node types and implements transformation logic for those nodes.

```mermaid
classDiagram
    class BabelVisitor {
        <<interface>>
        +visit(path)
    }
    
    class ConstantExpressionVisitors {
        +calculateConstantExp
    }
    
    class CleanupVisitors {
        +deleteUnusedVar
        +lintIfStatement 
        +pruneIfBranch
    }
    
    class StructureVisitors {
        +mergeObject
        +parseControlFlowStorage
    }
    
    class CodeSplittingVisitors {
        +splitSequence
        +splitAssignment
        +splitVarDeclaration
    }
    
    class EnvironmentVisitors {
        +deleteSelfDefendingCode
        +deleteDebugProtectionCode
        +deleteConsoleOutputCode
    }
    
    BabelVisitor <|-- ConstantExpressionVisitors
    BabelVisitor <|-- CleanupVisitors
    BabelVisitor <|-- StructureVisitors
    BabelVisitor <|-- CodeSplittingVisitors
    BabelVisitor <|-- EnvironmentVisitors
```

Sources: [src/plugin/obfuscator.js:14-23](), [src/plugin/obfuscator.js:858-1028]()

## Constant Expression Visitors

These visitors evaluate and simplify static expressions that can be computed at transformation time.

### calculateConstantExp

Simplifies expressions with constant values like binary operations (e.g., `1 + 2`) and unary operations (e.g., `![]`, `-1`).

```mermaid
flowchart LR
    BinaryExpr["BinaryExpression with\nConstant Operands"] -->|"calculateBinaryExpression()"| SimplifiedValue["Literal Value"]
    UnaryExpr["UnaryExpression with\nConstant Argument"] -->|"calculateUnaryExpression()"| SimplifiedValue
```

Key operations:
- Computes results of binary expressions with literal operands
- Simplifies unary expressions like `!`, `-`, `+`, `~`, `void`, and `typeof` when argument is a literal
- Uses JavaScript's own `eval()` to calculate the simplified value

Sources: [src/visitor/calculate-constant-exp.js:1-108]()

## Code Cleanup Visitors

These visitors improve code readability by eliminating unnecessary code constructs and standardizing code patterns.

### lintIfStatement

Standardizes if statements to ensure they use proper block structures.

```mermaid
flowchart LR
    IfWithoutBlock["if(cond) stmt;"] -->|"LintIfStatement"| IfWithBlock["if(cond) { stmt; }"]
    IfWithoutElseBlock["if(cond) { stmt; } else stmt2;"] -->|"LintIfStatement"| IfWithBlock2["if(cond) { stmt; } else { stmt2; }"]
```

Sources: [src/visitor/lint-if-statement.js:1-24]()

### deleteUnusedVar

Removes variable declarations that are never used, reducing code clutter and improving performance.

### pruneIfBranch

Optimizes conditional statements by removing branches with static conditions and replacing them with their predictable outcome.

## Code Structure Transformation Visitors

These visitors reconstruct code structures that were deliberately obfuscated.

### mergeObject

Collects properties of an object defined in separate assignments and merges them back into a single object declaration.

```mermaid
flowchart TD
    subgraph "Before Transformation"
        ObjDecl["var obj = {};"]
        PropAssign1["obj.a = 1;"]
        PropAssign2["obj.b = 'text';"]
        PropAssign3["obj.c = function() {...};"]
    end
    
    subgraph "After Transformation"
        MergedObj["var obj = {
            a: 1,
            b: 'text',
            c: function() {...}
        };"]
    end
    
    ObjDecl --> MergedObj
    PropAssign1 --> MergedObj
    PropAssign2 --> MergedObj
    PropAssign3 --> MergedObj
```

Key features:
- Identifies empty object declarations followed by property assignments
- Verifies all assignments occur before any other usage of the object
- Collects properties and their values
- Rebuilds a consolidated object expression
- Removes individual assignment statements

Sources: [src/visitor/merge-object.js:1-211]()

### parseControlFlowStorage

Handles code obfuscation techniques that split logical blocks of code into separate fragmented functions, reconstructing the original control flow.

## Code Splitting Visitors

These visitors break down complex expressions into simpler, more readable ones.

### splitSequence

Splits JavaScript's sequence expressions (e.g., `a = 1, b = 2, c()`) into separate statements for better readability.

### splitAssignment

Separates assignment expressions within if statements and variable declarations.

### splitVarDeclaration

Splits multi-variable declarations (e.g., `var a = 1, b = 2;`) into separate declarations for each variable.

## Environment Protection Removal Visitors

These visitors identify and remove anti-debugging and self-defending code mechanisms that obfuscators add to prevent analysis.

### deleteSelfDefendingCode

Identifies and removes code patterns that detect and prevent tampering with the script itself.

```mermaid
flowchart TD
    SelfDefendingPattern["Self-defending code pattern detection"] -->|"Identify pattern"| RemoveSelfDefending["Remove self-defending function"]
    RemoveSelfDefending -->|"Remove references"| Cleanup["Cleanup calling functions"]
```

Sources: [src/plugin/obfuscator.js:858-911]()

### deleteDebugProtectionCode

Identifies and removes code designed to crash or make debugging difficult.

Sources: [src/plugin/obfuscator.js:913-984]()

### deleteConsoleOutputCode

Removes code that interferes with or captures console.log output.

Sources: [src/plugin/obfuscator.js:986-1028]()

## Visitor Application Pipeline

The visitors are applied in a specific order to properly deobfuscate code:

```mermaid
flowchart LR
    Start["Input AST"] --> Purification["Code Purification
    - standardize if statements
    - standardize loops
    - remove empty statements"]
    
    Purification --> ConstantExp["Constant Expression Calculation
    - calculate binary expressions
    - calculate unary expressions"]
    
    ConstantExp --> MergeObj["Merge Object Properties
    - consolidate scattered object definitions"]
    
    MergeObj --> ControlFlow["Control Flow Analysis
    - parse control flow storage
    - restore original structure"]
    
    ControlFlow --> ConstantExp2["Constant Expression Recalculation"]
    
    ConstantExp2 --> Cleanup["Code Cleanup
    - remove dead code
    - remove unused variables
    - split complex expressions"]
    
    Cleanup --> EnvUnlock["Environment Unlocking
    - remove self-defending code
    - remove anti-debugging code"]
    
    EnvUnlock --> End["Output AST"]
```

Sources: [src/plugin/obfuscator.js:619-628](), [src/plugin/obfuscator.js:729-734](), [src/plugin/obfuscator.js:781-843](), [src/plugin/obfuscator.js:1030-1036](), [src/plugin/obfuscator.js:1075-1089]()

## Integration with the Deobfuscation System

The AST visitors are integrated into the deobfuscation system and are employed by different plugins to handle specific obfuscation patterns:

```mermaid
flowchart TD
    subgraph "Plugin System"
        ObfuscatorPlugin["obfuscator.js"]
        SojsonV7Plugin["sojsonv7.js"] 
        SojsonPlugin["sojson.js"]
        CommonPlugin["common.js"]
    end
    
    subgraph "AST Visitor System"
        CalculateConstantExp["calculateConstantExp"]
        MergeObject["mergeObject"]
        LintIfStatement["lintIfStatement"]
        ParseControlFlow["parseControlFlowStorage"]
        PruneIfBranch["pruneIfBranch"]
        SplitSequence["splitSequence"]
        DeleteUnusedVar["deleteUnusedVar"]
        SplitAssignment["splitAssignment"]
        DeleteSelfDefendingCode["deleteSelfDefendingCode"]
    end
    
    ObfuscatorPlugin --> CalculateConstantExp & MergeObject & LintIfStatement & ParseControlFlow & PruneIfBranch & SplitSequence & DeleteUnusedVar & SplitAssignment & DeleteSelfDefendingCode
    
    SojsonV7Plugin & SojsonPlugin & CommonPlugin -.-> CalculateConstantExp & MergeObject & LintIfStatement & ParseControlFlow & PruneIfBranch & SplitSequence
```

Sources: [src/plugin/obfuscator.js:14-23](), [src/plugin/obfuscator.js:619-628](), [src/plugin/obfuscator.js:1076-1087]()

## Summary

The AST visitors form the backbone of the decode-js deobfuscation system. They provide a modular approach to code transformation, with each visitor targeting a specific aspect of obfuscated code. By applying these visitors in a carefully designed sequence, the system can systematically transform heavily obfuscated JavaScript into clean, readable code.

For more detailed information about specific types of visitors, see:
- [Constant Expression Calculation](#4.1)
- [Code Cleanup Visitors](#4.2) 
- [Code Structure Transformation](#4.3)
- [AST Node Cleaning](#4.4)

---

