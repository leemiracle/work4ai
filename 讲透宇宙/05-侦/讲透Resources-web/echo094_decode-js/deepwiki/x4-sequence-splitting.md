<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · extra page Sequence Splitting · fetched 2026-11-16 -->

# Sequence Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/split-sequence.js](src/visitor/split-sequence.js)

</details>



## Purpose and Overview

Sequence Splitting is a code transformation technique used in the decode-js deobfuscation framework that improves code readability by breaking down JavaScript sequence expressions into separate statements. This transformation is particularly helpful when dealing with obfuscated code that uses sequence expressions extensively to hide the program's logic flow.

For related code structure transformations, see [Control Flow Parsing](#4.3.1) and [Assignment Splitting](#4.3.3).

Sources: [src/visitor/split-sequence.js:1-54]()

## What are Sequence Expressions?

In JavaScript, sequence expressions (denoted by comma operators) allow multiple expressions to be evaluated in a single statement, with the result of the sequence being the value of the last expression. Obfuscators often use sequence expressions to condense multiple operations into a single line, making the code harder to follow.

For example, a sequence expression might look like:
```javascript
(doSomething(), calculateValue(), returnResult());
```

The Sequence Splitting visitor transforms this into separate statements:
```javascript
doSomething();
calculateValue();
returnResult();
```

Sources: [src/visitor/split-sequence.js:44-50]()

## Implementation Details

The Sequence Splitting functionality is implemented as an AST (Abstract Syntax Tree) visitor that operates on `SequenceExpression` nodes during the deobfuscation process.

```mermaid
flowchart TD
    subgraph "Sequence Splitting Implementation"
        SE["SequenceExpression node"] --> |"Visited by"| SV["splitSequence() visitor"]
        SV --> PC{"Parent Check"}
        PC -->|"VariableDeclarator"| VD["Process Variable Declarator"]
        PC -->|"ReturnStatement"| RS["Process Return Statement"]
        PC -->|"ExpressionStatement"| ES["Process Expression Statement"]
        VD & RS & ES --> |"Call"| DS["doSplit()"]
    end
```

Sources: [src/visitor/split-sequence.js:13-42]()

### splitSequence Function

The `splitSequence` function analyzes the parent of the sequence expression and determines if and how to split it. It handles three types of parent nodes:

1. **VariableDeclarator** - When a sequence expression is part of a variable declaration
2. **ReturnStatement** - When a sequence expression is inside a return statement
3. **ExpressionStatement** - When a sequence expression forms an expression statement

For each case, the function verifies whether splitting is possible (checking if the parent is part of a statement list) and then calls the `doSplit` function to perform the actual transformation.

Sources: [src/visitor/split-sequence.js:13-42]()

### doSplit Function

The `doSplit` function performs the actual transformation:

1. It removes the last expression from the sequence
2. It inserts each of the remaining expressions as separate expression statements before the parent node
3. It replaces the original sequence expression with just the last expression
4. It refreshes the scope to account for the structural changes

```mermaid
flowchart LR
    subgraph "doSplit() Function"
        direction TB
        I["Input: insertPath, path"] --> E["Extract expressions array"]
        E --> P["Pop last expression"]
        P --> L["Loop through remaining expressions"]
        L --> IS["Insert as separate statements"]
        IS --> R["Replace sequence with last expression"]
        R --> S["Update scope"]
    end
```

Sources: [src/visitor/split-sequence.js:3-11]()

## Transformation Process

The sequence splitting transformation can be visualized as follows:

```mermaid
flowchart LR
    subgraph "Before Splitting"
        O["Original Code"] --> |"Parsed into AST"| SE["SequenceExpression
        (a, b, c, d)"]
    end
    
    subgraph "After Splitting"
        SE --> |"Transformed"| R["Resulting Code"]
        R --> S1["Statement a;"]
        R --> S2["Statement b;"]
        R --> S3["Statement c;"]
        R --> S4["Statement d;"]
    end
```

### Examples for Different Parent Types

```mermaid
flowchart TB
    subgraph "Variable Declarator"
        VDB["var x = (a, b, c);"] --> |"Transformed to"| VDA["a;
b;
var x = c;"]
    end
    
    subgraph "Return Statement"
        RSB["return (a, b, c);"] --> |"Transformed to"| RSA["a;
b;
return c;"]
    end
    
    subgraph "Expression Statement"
        ESB["(a, b, c);"] --> |"Transformed to"| ESA["a;
b;
c;"]
    end
```

Sources: [src/visitor/split-sequence.js:15-41]()

## Integration with the Deobfuscation Pipeline

Sequence Splitting is one of the many AST transformation visitors in the decode-js framework. It fits into the broader AST Visitor hierarchy and the code structure transformation category.

```mermaid
flowchart TD
    subgraph "AST Visitor Hierarchy"
        BV["BabelVisitor Interface"]
        CST["Code Structure Transformation"]
        SS["SplitSequence Visitor"]
        
        BV --> CST
        CST --> SS
        CST --> CP["Control Flow Parsing"]
        CST --> AS["Assignment Splitting"]
    end
    
    subgraph "Deobfuscation Pipeline Integration"
        IC["Input Code"] --> P["Parser"]
        P --> AST["AST"]
        AST --> V["Visitors"]
        V --> SSV["Sequence Splitting"]
        V --> OV["Other Visitors"]
        SSV & OV --> TAST["Transformed AST"]
        TAST --> G["Generator"]
        G --> OC["Output Code"]
    end
```

Sources: [src/visitor/split-sequence.js:51-53]()

## Limitations and Considerations

The Sequence Splitting visitor is selective about which sequence expressions it transforms:

1. It only processes sequence expressions in specific contexts (variable declarations, return statements, expression statements)
2. It verifies that the parent node is part of a statement list before performing the transformation
3. For variable declarations, it only processes the first declarator in a declaration list

These constraints ensure that the transformation is applied only where it's safe and beneficial for code readability.

Sources: [src/visitor/split-sequence.js:16-26](), [src/visitor/split-sequence.js:28-41]()

---

