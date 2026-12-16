<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · extra page Demangle Transformer · fetched 2026-11-16 -->

# Demangle Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/transformers/arraymap.ts](src/transformers/arraymap.ts)
- [src/transformers/demangle.ts](src/transformers/demangle.ts)

</details>



## Purpose and Scope

The Demangle transformer restructures obfuscated proxy functions and normalizes string decoder functions to match the schema required by the StringDecoder transformer. It operates as a preprocessing step that converts various obfuscated function patterns into standardized forms that subsequent transformers can recognize and process.

This transformer does not perform string decoding itself. For string array deobfuscation, see [StringDecoder Transformer](#4.2). For general code cleanup, see [Supporting Transformers](#4.6).

**Sources:** [src/transformers/demangle.ts:1-331]()

## Overview

The `Demangle` class extends the abstract `Transformer` base class and implements two primary demangling operations:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Proxy Function Restructuring | `demangleProxies()` | Converts complex return patterns into simple assignment-then-call patterns |
| String Function Normalization | `demangleStringFuncs()` | Extracts offset operations and charsets to standardized locations |

The transformer walks the AST and applies pattern-matching logic to identify and restructure specific code constructs introduced by javascript-obfuscator.

**Sources:** [src/transformers/demangle.ts:22-26](), [src/transformers/demangle.ts:328-330]()

## Class Structure

```mermaid
classDiagram
    class Transformer~DemangleOptions~ {
        <<abstract>>
        +name: string
        +options: DemangleOptions
        +transform(context: Context) Promise~void~
    }
    
    class Demangle {
        -demangleProxies(context: Context) Demangle
        -demangleStringFuncs(context: Context) Demangle
        +transform(context: Context) Promise~void~
    }
    
    class Context {
        +ast: Program
        +scopeManager: ScopeManager
        +stringArrays: StringArray[]
        +stringDecoders: DecoderFunction[]
    }
    
    Transformer <|-- Demangle : extends
    Demangle --> Context : operates on
    Demangle ..> walk : uses
    Demangle ..> Guard : uses
```

**Sources:** [src/transformers/demangle.ts:22-26](), [src/transformers/transformer.ts](), [src/context.ts:90-123]()

## Proxy Function Demangling

### Pattern Recognition

The `demangleProxies()` method targets proxy functions with exactly 2 statements in their body where the second statement is a `ReturnStatement` containing an assignment-call pattern.

#### Original Pattern (Obfuscated)
```javascript
function proxy() {
  // statement 1
  return (funcName = function(){return any})()
}
```

#### Target Pattern (Demangled)
```javascript
function proxy() {
  // statement 1
  funcName = function(){return any}
  return funcName(args)
}
```

### Transformation Flow

```mermaid
flowchart TD
    Start["walk AST for Functions"] --> Check1{"Body is BlockStatement?"}
    Check1 -->|No| Skip1[Skip]
    Check1 -->|Yes| Filter["filterEmptyStatements()"]
    
    Filter --> Check2{"Body length == 2?"}
    Check2 -->|No| Skip2[Skip]
    Check2 -->|Yes| Check3{"Last statement is ReturnStatement?"}
    
    Check3 -->|No| Skip3[Skip]
    Check3 -->|Yes| Check4{"Has argument?"}
    
    Check4 -->|No| Skip4[Skip]
    Check4 -->|Yes| Branch{"Argument type?"}
    
    Branch -->|SequenceExpression| CheckSeq{"expressions[0] is AssignmentExpression<br/>expressions[1] is CallExpression?"}
    Branch -->|CallExpression| CheckCall{"callee is AssignmentExpression?"}
    
    CheckSeq -->|Yes| Extract1["Extract AssignmentExpression and CallExpression"]
    CheckCall -->|Yes| Extract2["Extract AssignmentExpression and CallExpression"]
    CheckSeq -->|No| Skip5[Skip]
    CheckCall -->|No| Skip6[Skip]
    
    Extract1 --> Validate["Validate:<br/>ae.left is Identifier<br/>ae.right is FunctionExpression"]
    Extract2 --> Validate
    
    Validate -->|Valid| Transform["Create new body:<br/>[body[0],<br/>ExpressionStatement(ae),<br/>ReturnStatement(CallExpression)]"]
    Validate -->|Invalid| Skip7[Skip]
    
    Transform --> Replace["sp() replaces func.body.body"]
    Replace --> End[Continue]
    
    Skip1 --> End
    Skip2 --> End
    Skip3 --> End
    Skip4 --> End
    Skip5 --> End
    Skip6 --> End
    Skip7 --> End
```

**Sources:** [src/transformers/demangle.ts:29-89]()

### Implementation Details

The method handles two return argument variants:

1. **SequenceExpression variant**: `return (assignment, call)`
2. **CallExpression variant**: `return (assignment)()`

Both patterns are normalized by:
- Extracting the `AssignmentExpression` into a separate `ExpressionStatement`
- Creating a new `ReturnStatement` with a `CallExpression` that references the assigned identifier
- Replacing the function body using `sp()` (splice/replace utility)

The validation checks ensure:
- `ae.left` is an `Identifier`
- `ae.right` is a `FunctionExpression`
- Both assignment and call expressions are present

**Sources:** [src/transformers/demangle.ts:44-56](), [src/transformers/demangle.ts:60-81]()

## String Function Demangling

### Pattern Recognition

The `demangleStringFuncs()` method targets `FunctionDeclaration` nodes with exactly 3 statements where the second statement assigns the function to itself with an inner function expression.

### Target Schema

```mermaid
flowchart LR
    Input["Function with<br/>embedded offset operation"] --> Process["demangleStringFuncs()"]
    Process --> Output1["Offset assignment<br/>extracted to statement"]
    Process --> Output2["Charset extracted<br/>to const declaration"]
    Process --> Output3["Standardized structure<br/>for StringDecoder"]
```

**Sources:** [src/transformers/demangle.ts:92-326]()

### Offset Operation Extraction

The method identifies and transforms offset operations embedded within member expressions:

#### Original Pattern
```javascript
function decoder() {
  var temp = strArray[offset -= value]
  // ... rest of function
}
```

#### Transformed Pattern
```javascript
function decoder() {
  offset = offset - value  // Extracted assignment
  var temp = strArray[offset]  // Simplified access
  // ... rest of function
}
```

The transformation occurs in these steps:

1. **Locate offset pattern**: `strArray[offset -= value]` within first variable declaration [src/transformers/demangle.ts:112-121]()
2. **Extract components**: `offsetId` and `offsetVal` from compound assignment [src/transformers/demangle.ts:123-124]()
3. **Create explicit assignment**: Build `ExpressionStatement` with binary expression [src/transformers/demangle.ts:125-147]()
4. **Replace property**: Use `sp()` to replace compound assignment with identifier [src/transformers/demangle.ts:149-152]()
5. **Rebuild body**: Prepend extracted assignment to function body [src/transformers/demangle.ts:153]()

**Sources:** [src/transformers/demangle.ts:112-153]()

### Charset Extraction

For Base64 and RC4 decoders, the method extracts charset strings from nested control flow:

```mermaid
graph TD
    Start["Scan function body"] --> Check1{"IfStatement at index 2?"}
    Check1 -->|Yes| Check2{"Consequent is BlockStatement<br/>with length > 1?"}
    Check1 -->|No| End[Skip]
    
    Check2 -->|Yes| Check3{"First statement contains<br/>FunctionExpression?"}
    Check2 -->|No| End
    
    Check3 -->|Yes| FindCharset["Locate charset in:<br/>ForStatement init or<br/>MemberExpression object"]
    Check3 -->|No| End
    
    FindCharset --> Validate{"Charset length == 65?"}
    Validate -->|Yes| Extract["Create VariableDeclaration:<br/>const charset = '...'"]
    Validate -->|No| End
    
    Extract --> Insert["dfxb.splice(0, 0, declaration)"]
    Insert --> Continue["Process remaining body"]
    Continue --> End
```

**Sources:** [src/transformers/demangle.ts:158-316]()

#### Charset Detection Patterns

The method checks multiple patterns to locate charset strings:

| Pattern | Location | Validation |
|---------|----------|------------|
| Variable initialization | `ForStatement.init.declarations[0].init` | Must be literal string |
| Member expression object | `CallExpression.callee.object` | Must be literal with `.indexOf` property |

Both patterns require the charset length to equal 65 characters (standard Base64 alphabet plus padding character).

**Sources:** [src/transformers/demangle.ts:219-291]()

#### RC4 Function Extraction

For decoder functions with multiple variable declarations, the method splits them into separate statements:

```javascript
// Before
var decoder = function(){...}, rc4 = function(){...}

// After
var decoder = function(){...}
var rc4 = function(){...}
```

This occurs when `declarations.length === 2` in the first statement of the if-consequent block [src/transformers/demangle.ts:302-313]().

**Sources:** [src/transformers/demangle.ts:302-313]()

## Integration in Pipeline

The Demangle transformer is positioned early in the deobfuscation pipeline, specifically in Phase 1 (Initial Cleanup):

```mermaid
flowchart LR
    S1["Simplify"] --> MEC1["MemberExpressionCleaner"]
    MEC1 --> LM["LiteralMap"]
    LM --> DC1["DeadCode"]
    DC1 --> DM["Demangle"]
    DM --> SD["StringDecoder<br/>(Phase 2)"]
    
    style DM fill:#f9f9f9
    style SD fill:#f9f9f9
```

The placement before StringDecoder is critical because:

1. **Schema Preparation**: StringDecoder expects specific function structures that Demangle normalizes
2. **Offset Extraction**: StringDecoder relies on explicit offset assignments to calculate string array indices
3. **Charset Exposure**: Extracted charset constants allow StringDecoder to identify decoder types (Simple, Base64, RC4)

**Sources:** [src/context.ts:19](), [src/context.ts:157-158]()

## Type Guards and Utilities

The Demangle transformer extensively uses type guard functions to validate AST node types before transformation:

### Primary Guards Used

| Guard Function | Purpose | File Reference |
|----------------|---------|----------------|
| `isBlockStatement()` | Verify function bodies | [src/transformers/demangle.ts:31]() |
| `isReturnStatement()` | Identify return patterns | [src/transformers/demangle.ts:38]() |
| `isSequenceExpression()` | Check comma operators | [src/transformers/demangle.ts:44]() |
| `isAssignmentExpression()` | Validate assignments | [src/transformers/demangle.ts:45]() |
| `isCallExpression()` | Verify function calls | [src/transformers/demangle.ts:46]() |
| `isIdentifier()` | Check variable names | [src/transformers/demangle.ts:57]() |
| `isFunctionExpression()` | Validate function nodes | [src/transformers/demangle.ts:58]() |
| `isVariableDeclaration()` | Check variable declarations | [src/transformers/demangle.ts:112]() |
| `isMemberExpression()` | Identify property access | [src/transformers/demangle.ts:115]() |
| `isLiteralNumeric()` | Validate numeric literals | [src/transformers/demangle.ts:119]() |
| `isLiteralString()` | Validate string literals | [src/transformers/demangle.ts:224]() |
| `isIfStatement()` | Identify conditionals | [src/transformers/demangle.ts:158]() |
| `isForStatement()` | Check loop statements | [src/transformers/demangle.ts:199]() |

For complete type guard documentation, see [Type Guards](#5.2).

**Sources:** [src/transformers/demangle.ts:17](), [src/util/guard.ts]()

### Helper Functions

| Function | Purpose | Usage in Demangle |
|----------|---------|-------------------|
| `walk()` | AST traversal with visitors | Iterate through FunctionDeclaration/Expression nodes |
| `sp()` | Node replacement utility | Update BlockStatement bodies after restructuring |
| `filterEmptyStatements()` | Remove empty statements | Clean up function bodies before analysis |

**Sources:** [src/transformers/demangle.ts:16](), [src/transformers/demangle.ts:19](), [src/transformers/demangle.ts:32]()

## Walk Visitor Pattern

Both demangling methods use the `walk()` utility with visitor functions:

```mermaid
graph LR
    Walk["walk(context.ast, visitors)"] --> FD["FunctionDeclaration<br/>visitor"]
    Walk --> FE["FunctionExpression<br/>visitor"]
    Walk --> AFE["ArrowFunctionExpression<br/>visitor"]
    
    FD --> Check["Pattern matching<br/>and validation"]
    FE --> Check
    AFE --> Check
    
    Check --> Transform["sp() node replacement"]
    Transform --> Continue["Continue traversal"]
```

### demangleProxies Visitors

Applies the same visitor function to all three function types:
- `FunctionDeclaration`
- `FunctionExpression`
- `ArrowFunctionExpression`

**Sources:** [src/transformers/demangle.ts:83-87]()

### demangleStringFuncs Visitors

Only targets `FunctionDeclaration` nodes since string decoder functions are always declared (not anonymous):

**Sources:** [src/transformers/demangle.ts:322-324]()

## Validation Chain

The transformer implements a strict validation chain to avoid false positives:

```mermaid
flowchart TD
    Start["Function Node"] --> V1{"Is BlockStatement?"}
    V1 -->|No| Reject1[Skip]
    V1 -->|Yes| V2{"Correct body length?"}
    
    V2 -->|No| Reject2[Skip]
    V2 -->|Yes| V3{"Expected statement types?"}
    
    V3 -->|No| Reject3[Skip]
    V3 -->|Yes| V4{"Expected expression types?"}
    
    V4 -->|No| Reject4[Skip]
    V4 -->|Yes| V5{"Expected node types?"}
    
    V5 -->|No| Reject5[Skip]
    V5 -->|Yes| V6{"Expected identifiers/literals?"}
    
    V6 -->|No| Reject6[Skip]
    V6 -->|Yes| Transform["Apply transformation"]
    
    Reject1 --> End[No modification]
    Reject2 --> End
    Reject3 --> End
    Reject4 --> End
    Reject5 --> End
    Reject6 --> End
    Transform --> End
```

Each validation failure causes the visitor to return early without modifying the AST. This conservative approach prevents incorrect transformations on code that superficially matches the target patterns.

**Sources:** [src/transformers/demangle.ts:31-55](), [src/transformers/demangle.ts:94-121]()

## Transform Method

The public `transform()` method chains both demangling operations:

```javascript
public async transform(context: Context) {
  this.demangleProxies(context).demangleStringFuncs(context)
}
```

Both methods return `this` to enable method chaining. The operations are applied sequentially:

1. **demangleProxies**: Restructure all proxy functions
2. **demangleStringFuncs**: Normalize string decoder functions

The order matters because proxy restructuring may expose string functions that need normalization.

**Sources:** [src/transformers/demangle.ts:328-330](), [src/transformers/demangle.ts:88](), [src/transformers/demangle.ts:325]()

---

