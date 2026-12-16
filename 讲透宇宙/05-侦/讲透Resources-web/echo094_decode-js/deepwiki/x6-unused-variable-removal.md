<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · extra page Unused Variable Removal · fetched 2026-11-16 -->

# Unused Variable Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/delete-unused-var.js](src/visitor/delete-unused-var.js)

</details>



This document covers the "Unused Variable Removal" visitor, which analyzes JavaScript code to identify and eliminate unused variable declarations during the deobfuscation process. This is part of the code cleanup phase that improves readability and reduces clutter in the transformed code.

For information about related code cleanup techniques, see [Unreachable Code Removal](#4.2.2) and [Conditional Branch Pruning](#4.2.3).

## Purpose and Context

The Unused Variable Removal visitor is designed to detect variables that are declared but never used throughout their scope, and safely remove them from the code. This results in cleaner, more maintainable code by eliminating unnecessary declarations.

```mermaid
flowchart TB
    subgraph "AST Transformation Pipeline"
        direction LR
        Parser["Babel Parser"] --> AST["JavaScript AST"]
        AST --> TransformPhase["Transformation Phase"]
        
        subgraph "Code Cleanup Phase"
            direction TB
            DeleteUnusedVar["DeleteUnusedVar Visitor"] 
            DeleteUnreachableCode["DeleteUnreachableCode Visitor"]
            PruneIfBranch["PruneIfBranch Visitor"]
        end
        
        TransformPhase --> CodeCleanupPhase["Code Cleanup Phase"]
        CodeCleanupPhase --> DeleteUnusedVar
        CodeCleanupPhase --> DeleteUnreachableCode
        CodeCleanupPhase --> PruneIfBranch
        DeleteUnusedVar & DeleteUnreachableCode & PruneIfBranch --> FinalAST["Transformed AST"]
        
        FinalAST --> Generator["Babel Generator"]
        Generator --> Output["Deobfuscated JS"]
    end
```

*Sources: [src/visitor/delete-unused-var.js:3-9]()*

## Implementation Details

The Unused Variable Removal visitor is implemented as a Babel AST visitor that specifically targets `VariableDeclarator` nodes. It is exported as an object with a single visitor method.

```mermaid
classDiagram
    class DeleteUnusedVar {
        +VariableDeclarator(path)
    }
    
    class VariableDeclarator {
        +id: Identifier
        +init: Expression
    }
    
    class Binding {
        +referenced: boolean
        +constant: boolean
    }
    
    class Scope {
        +getBinding(name): Binding
        +crawl(): void
    }
    
    DeleteUnusedVar --> VariableDeclarator: "processes"
    VariableDeclarator --> Binding: "has binding"
    Binding --> Scope: "belongs to"
```

*Sources: [src/visitor/delete-unused-var.js:10-38]()*

### Variable Eligibility Criteria

For a variable to be considered safely removable, it must meet all of the following criteria:

1. The variable must not be referenced anywhere in its scope
2. The variable must be constant (never reassigned)
3. The variable must either:
   - Have no initializer, or
   - Have a literal value initializer (e.g., strings, numbers, booleans)
4. The variable must not be used in a for-of or for-in loop

These criteria ensure that removing the variable won't affect program behavior by eliminating expressions with potential side effects.

*Sources: [src/visitor/delete-unused-var.js:11-27]()*

### Decision Flow

The following diagram illustrates the decision-making process for determining whether a variable should be removed:

```mermaid
flowchart TD
    Start["Variable Declarator"] --> HasBinding{"Binding exists?"}
    HasBinding -->|"No"| Keep["Keep Variable"]
    HasBinding -->|"Yes"| IsReferenced{"Is Referenced?"}
    
    IsReferenced -->|"Yes"| Keep
    IsReferenced -->|"No"| IsConstant{"Is Constant?"}
    
    IsConstant -->|"No"| Keep
    IsConstant -->|"Yes"| CheckInit{"Has Initializer?"}
    
    CheckInit -->|"No"| CheckLoop["Check Loop Context"]
    CheckInit -->|"Yes"| IsLiteral{"Is Initializer a Literal?"}
    
    IsLiteral -->|"No"| Keep
    IsLiteral -->|"Yes"| CheckLoop
    
    CheckLoop --> ForOfLoop{"In ForOf Loop?"}
    ForOfLoop -->|"Yes"| Keep
    ForOfLoop -->|"No"| ForInLoop{"In ForIn Loop?"}
    
    ForInLoop -->|"Yes"| Keep
    ForInLoop -->|"No"| LogRemoval["Log Removal"]
    
    LogRemoval --> IsSingleDecl{"Only Declaration?"}
    IsSingleDecl -->|"Yes"| RemoveStatement["Remove Entire Statement"]
    IsSingleDecl -->|"No"| RemoveDeclarator["Remove Only This Declarator"]
    
    RemoveStatement --> UpdateScope["Update Scope"]
    RemoveDeclarator --> UpdateScope
```

*Sources: [src/visitor/delete-unused-var.js:11-36]()*

### Removal Process

When a variable is identified as unused and safe to remove, the visitor takes one of two approaches:

1. If the variable is the only declaration in a variable declaration statement:
   - The entire statement is removed using `up1.remove()`
   - The parent scope is updated with `up1.scope.crawl()`

2. If the variable is one of multiple declarations in a statement:
   - Only that specific variable declarator is removed using `path.remove()`
   - The current scope is updated with `scope.crawl()`

This ensures that the AST remains valid and that scope information is correctly maintained after the removal.

*Sources: [src/visitor/delete-unused-var.js:29-36]()*

## Loop Protection Mechanisms

The visitor specifically avoids removing variables that are used in loop constructs, even if they appear unused in the loop body:

```mermaid
flowchart LR
    VariableDeclaration["VariableDeclaration"] --> VariableDeclarator["VariableDeclarator"]
    VariableDeclarator --> ParentCheck{"Check Parent"}
    
    ParentCheck -->|"ForOfStatement"| Keep["Keep Variable"]
    ParentCheck -->|"ForInStatement"| Keep
    ParentCheck -->|"Other"| Evaluate["Evaluate for Removal"]
```

This protection prevents the elimination of variables that are necessary for the iteration mechanism in for-of and for-in loops, which could lead to broken code.

*Sources: [src/visitor/delete-unused-var.js:22-28]()*

## Example Transformations

### Example 1: Simple Unused Variable

Before:
```javascript
function calculate() {
    var x = 5;     // Unused literal value
    var result = 10;
    return result * 2;
}
```

After:
```javascript
function calculate() {
    var result = 10;
    return result * 2;
}
```

### Example 2: Multiple Declarations

Before:
```javascript
function process() {
    var a = 1, b = 2, c = 3;  // Only 'b' is used
    return b * 10;
}
```

After:
```javascript
function process() {
    var b = 2;
    return b * 10;
}
```

### Example 3: Protected Variables

Before:
```javascript
function iterateObject(obj) {
    for(var key in obj) {  // 'key' is protected even if not used in body
        console.log("Found a key");
    }
}
```

After (remains unchanged):
```javascript
function iterateObject(obj) {
    for(var key in obj) {
        console.log("Found a key");
    }
}
```

## Technical Implementation

The DeleteUnusedVar visitor relies on Babel's binding and scope tracking mechanisms to identify unused variables. When a variable is removed, the scope must be re-analyzed (via `scope.crawl()`) to ensure all binding references remain correct.

The implementation makes conservative decisions, particularly when dealing with non-literal initializers, to avoid removing code that might have side effects. This ensures the transformation preserves the original program's behavior while still cleaning up obvious dead code.

*Sources: [src/visitor/delete-unused-var.js:1-38]()*

---

