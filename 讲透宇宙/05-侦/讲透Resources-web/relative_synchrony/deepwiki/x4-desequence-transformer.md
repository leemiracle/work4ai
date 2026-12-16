<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · extra page Desequence Transformer · fetched 2026-11-16 -->

# Desequence Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/index.ts](src/index.ts)
- [src/transformers/desequence.ts](src/transformers/desequence.ts)
- [src/transformers/memberexpressioncleaner.ts](src/transformers/memberexpressioncleaner.ts)
- [src/transformers/transformer.ts](src/transformers/transformer.ts)

</details>



## Purpose and Scope

The Desequence transformer expands sequence expressions (comma operators) into individual expression statements, improving code readability and enabling more effective processing by subsequent transformers. This document covers the implementation and operation of the `Desequence` transformer class.

For information about other code cleanup transformers, see [DeadCode Transformer](#4.6.1), [MemberExpressionCleaner Transformer](#4.6.4), and [Demangle Transformer](#4.6.3). For the overall transformer architecture, see [Transformer Base Class](#4.1).

---

## Overview

Obfuscators frequently combine multiple expressions into sequence expressions using the comma operator to reduce code readability. A sequence expression evaluates all expressions from left to right and returns the value of the rightmost expression.

The Desequence transformer reverses this pattern by:
1. Identifying `ExpressionStatement` nodes containing `SequenceExpression` nodes
2. Extracting individual expressions from the sequence
3. Creating separate `ExpressionStatement` nodes for each expression
4. Replacing the original statement with the expanded statements

**Example Transformation:**

| Before Desequencing | After Desequencing |
|---------------------|-------------------|
| `a = 1, b = 2, c = 3;` | `a = 1;`<br>`b = 2;`<br>`c = 3;` |
| `foo(), bar(), baz();` | `foo();`<br>`bar();`<br>`baz();` |

Sources: [src/transformers/desequence.ts:1-49]()

---

## Class Structure

The `Desequence` class extends the abstract `Transformer` base class with no additional configuration options beyond the base `TransformerOptions`.

```mermaid
classDiagram
    class Transformer~TOptions~ {
        <<abstract>>
        +string name
        +TOptions options
        +constructor(name, options)
        +transform(context)* Promise~void~
    }
    
    class DesqeuenceOptions {
        <<interface>>
    }
    
    class TransformerOptions {
        <<interface>>
    }
    
    class Desequence {
        +constructor(options)
        +desequence(ast) Desequence
        +transform(context) Promise~void~
    }
    
    TransformerOptions <|-- DesqeuenceOptions
    Transformer <|-- Desequence
    Desequence ..> DesqeuenceOptions : uses
```

**Class Hierarchy:**
- `Desequence` extends `Transformer<DesqeuenceOptions>`
- `DesqeuenceOptions` extends `TransformerOptions` (currently empty)
- Constructor accepts `Partial<DesqeuenceOptions>` and passes `'Desequence'` as the transformer name

Sources: [src/transformers/desequence.ts:7-11](), [src/transformers/transformer.ts:3-17]()

---

## Transformation Process

The transformer implements a single-pass algorithm that operates on `BlockStatement` and `Program` nodes.

### Algorithm Flow

```mermaid
flowchart TD
    Start["walk(ast, visitors)"] --> CheckNode{"Node type?"}
    
    CheckNode -->|"BlockStatement"| VisitBlock["visitor(node)"]
    CheckNode -->|"Program"| VisitProgram["visitor(node)"]
    CheckNode -->|"Other"| Skip["Skip node"]
    
    VisitBlock --> IterateBody
    VisitProgram --> IterateBody
    
    IterateBody["Iterate node.body[i]<br/>for i = 0 to length"] --> CheckStmt{"Is ExpressionStatement<br/>with SequenceExpression?"}
    
    CheckStmt -->|"No"| NextStmt["i++"]
    CheckStmt -->|"Yes"| MarkEmpty["node.body[i].type = 'EmptyStatement'"]
    
    MarkEmpty --> ExtractExprs["Extract stmt.expression.expressions[]"]
    ExtractExprs --> MapToStmts["Map each expression to<br/>new ExpressionStatement"]
    MapToStmts --> Splice["node.body.splice(i, 0, ...statements)"]
    Splice --> AdjustIndex["i += statements.length<br/>length = node.body.length"]
    AdjustIndex --> NextStmt
    
    NextStmt --> MoreStmts{"i < length?"}
    MoreStmts -->|"Yes"| CheckStmt
    MoreStmts -->|"No"| End["End"]
    
    Skip --> End
```

**Key Implementation Details:**

1. **Visitor Pattern**: The transformer uses the `walk` utility to traverse the AST
2. **Targeted Nodes**: Only processes `BlockStatement` and `Program` nodes containing statement lists
3. **In-Place Modification**: Uses `splice` to insert new statements at the original position
4. **Index Adjustment**: Increments loop counter by the number of inserted statements to avoid reprocessing
5. **Empty Statement Marker**: Marks original statement as `EmptyStatement` before splicing

Sources: [src/transformers/desequence.ts:13-44]()

---

## Implementation Details

### The visitor Function

The internal `visitor` function processes statement bodies:

```mermaid
graph TB
    subgraph "visitor(node: BlockStatement | Program)"
        Init["length = node.body.length<br/>i = 0"]
        
        Init --> Loop{"i < length?"}
        
        Loop -->|"Yes"| GetStmt["stmt = node.body[i]"]
        
        GetStmt --> Guard1{"Guard.isExpressionStatement(stmt)"}
        Guard1 -->|"No"| Increment
        Guard1 -->|"Yes"| Guard2{"Guard.isSequenceExpression<br/>(stmt.expression)"}
        
        Guard2 -->|"No"| Increment
        Guard2 -->|"Yes"| Transform
        
        Transform --> Step1["node.body[i].type = 'EmptyStatement'"]
        Step1 --> Step2["expr = stmt.expression.expressions.map(...)"]
        Step2 --> Step3["node.body.splice(i, 0, ...expr)"]
        Step3 --> Step4["i += expr.length<br/>length = node.body.length"]
        Step4 --> Loop
        
        Increment["i++"] --> Loop
        Loop -->|"No"| Done["Return"]
    end
```

**Code Flow:**

| Step | Operation | Source Line |
|------|-----------|-------------|
| 1 | Get statement at index `i` | [src/transformers/desequence.ts:19]() |
| 2 | Check if `ExpressionStatement` | [src/transformers/desequence.ts:21]() |
| 3 | Check if contains `SequenceExpression` | [src/transformers/desequence.ts:22]() |
| 4 | Mark as `EmptyStatement` | [src/transformers/desequence.ts:24]() |
| 5 | Map expressions to statements | [src/transformers/desequence.ts:25-28]() |
| 6 | Splice into body | [src/transformers/desequence.ts:29]() |
| 7 | Adjust loop counter and length | [src/transformers/desequence.ts:30-31]() |

Sources: [src/transformers/desequence.ts:14-34]()

---

## Code Entity Mapping

This diagram maps the natural language concepts to specific code entities in the implementation:

```mermaid
graph LR
    subgraph "Desequence Class"
        DesequenceClass["Desequence"]
        DesequenceConstructor["constructor(options)"]
        DesequenceMethod["desequence(ast: Program)"]
        TransformMethod["transform(context: Context)"]
    end
    
    subgraph "Dependencies"
        WalkUtil["walk() from util/walk"]
        GuardModule["Guard.isExpressionStatement()<br/>Guard.isSequenceExpression()<br/>from util/guard"]
        TypesModule["Program, BlockStatement,<br/>ExpressionStatement<br/>from util/types"]
    end
    
    subgraph "AST Node Types"
        SequenceExpr["SequenceExpression<br/>node.expression"]
        ExprArray["expressions[]<br/>array of Expression nodes"]
        NewStmts["ExpressionStatement[]<br/>expanded statements"]
    end
    
    DesequenceClass --> DesequenceConstructor
    DesequenceClass --> DesequenceMethod
    DesequenceClass --> TransformMethod
    
    TransformMethod --> DesequenceMethod
    DesequenceMethod --> WalkUtil
    DesequenceMethod --> GuardModule
    DesequenceMethod --> TypesModule
    
    DesequenceMethod --> SequenceExpr
    SequenceExpr --> ExprArray
    ExprArray --> NewStmts
```

**Key Code Entities:**

| Entity | Type | Purpose | Location |
|--------|------|---------|----------|
| `Desequence` | Class | Main transformer implementation | [src/transformers/desequence.ts:8]() |
| `desequence` | Method | Core transformation logic | [src/transformers/desequence.ts:13]() |
| `transform` | Method | Public API entry point | [src/transformers/desequence.ts:46]() |
| `walk` | Function | AST traversal utility | [src/util/walk]() |
| `Guard.isExpressionStatement` | Function | Type guard for statement checking | [src/util/guard]() |
| `Guard.isSequenceExpression` | Function | Type guard for sequence checking | [src/util/guard]() |

Sources: [src/transformers/desequence.ts:1-49](), [src/util/types:1](), [src/util/walk](), [src/util/guard]()

---

## Integration in Pipeline

The Desequence transformer appears multiple times in the deobfuscation pipeline to handle sequence expressions that may be introduced or exposed by other transformers.

### Pipeline Positions

```mermaid
flowchart LR
    subgraph "Phase 3: Post-String Cleanup"
        S2["Simplify"]
        MEC2["MemberExpressionCleaner"]
        DS1["Desequence #1"]
        CF["ControlFlow"]
        DS2["Desequence #2"]
        MEC3["MemberExpressionCleaner"]
    end
    
    S2 --> MEC2
    MEC2 --> DS1
    DS1 --> CF
    CF --> DS2
    DS2 --> MEC3
```

**Rationale for Multiple Executions:**

1. **First Execution (Post-MemberExpressionCleaner)**: Expands sequence expressions before control flow deflattening, ensuring the ControlFlow transformer processes individual statements
2. **Second Execution (Post-ControlFlow)**: Expands any sequence expressions introduced during control flow deflattening

**Transformer Registration:**

The transformer is registered in the Context's transformer builder using the case-insensitive name `'desequence'`:

Sources: [src/context.ts:139-141](), [Diagram 2 in high-level overview]()

---

## Usage Considerations

### When Desequencing is Applied

The transformer only processes sequence expressions that appear as top-level expressions in expression statements. It does **not** process:

- Sequence expressions within other expressions (e.g., `foo(a, b, c)` - these are arguments, not sequences)
- Sequence expressions in conditional tests (e.g., `if (x = 1, y = 2, z)`)
- Sequence expressions in return statements

### Effects on Subsequent Transformers

Expanding sequence expressions benefits downstream transformers:

| Transformer | Benefit |
|-------------|---------|
| **ControlFlow** | Each statement becomes individually identifiable for control flow analysis |
| **DeadCode** | Unused expressions become isolated statements that can be removed |
| **Simplify** | Individual statements are easier to analyze for simplification opportunities |
| **LiteralMap** | Variable assignments become separate, trackable statements |

### Empty Statement Handling

The transformer marks original statements as `EmptyStatement` before splicing. These empty statements are typically removed by the **DeadCode** transformer in subsequent pipeline phases.

Sources: [src/transformers/desequence.ts:24]()

---

## Example Scenarios

### Scenario 1: Simple Assignment Sequence

**Input AST:**
```
ExpressionStatement {
  expression: SequenceExpression {
    expressions: [
      AssignmentExpression { left: x, right: 1 },
      AssignmentExpression { left: y, right: 2 },
      AssignmentExpression { left: z, right: 3 }
    ]
  }
}
```

**Output AST:**
```
ExpressionStatement { expression: AssignmentExpression { left: x, right: 1 } }
ExpressionStatement { expression: AssignmentExpression { left: y, right: 2 } }
ExpressionStatement { expression: AssignmentExpression { left: z, right: 3 } }
```

### Scenario 2: Function Call Sequence

**Input AST:**
```
ExpressionStatement {
  expression: SequenceExpression {
    expressions: [
      CallExpression { callee: init },
      CallExpression { callee: setup },
      CallExpression { callee: run }
    ]
  }
}
```

**Output AST:**
```
ExpressionStatement { expression: CallExpression { callee: init } }
ExpressionStatement { expression: CallExpression { callee: setup } }
ExpressionStatement { expression: CallExpression { callee: run } }
```

Sources: [src/transformers/desequence.ts:25-28]()

---

## Configuration

The `DesqeuenceOptions` interface currently extends `TransformerOptions` without adding additional configuration properties. The transformer operates with default behavior and does not require configuration.

```mermaid
graph LR
    User["User Code"] -->|"creates"| Context
    Context -->|"buildTransformerList()"| Builder["Transformer Builder"]
    Builder -->|"'desequence' string match"| Create["new Desequence(opt)"]
    Create --> Instance["Desequence instance"]
    Instance -->|"stored in"| TransformerArray["context.transformers[]"]
```

**Configuration Process:**

1. User specifies `'desequence'` in transformer list (or uses default pipeline)
2. Context's `buildTransformerList` method matches the name (case-insensitive)
3. Creates instance: `new Desequence(opt)` where `opt` is `Partial<DesqeuenceOptions>`
4. Instance is added to the transformer array

Sources: [src/context.ts:130-141](), [src/transformers/desequence.ts:7-11]()

---

## Technical Notes

### Type Safety

The transformer uses type guards from the `Guard` module to ensure safe AST node type checking:

- `Guard.isExpressionStatement(stmt)`: Narrows type to `ExpressionStatement`
- `Guard.isSequenceExpression(stmt.expression)`: Narrows type to `SequenceExpression`

This provides compile-time and runtime type safety when accessing node properties.

### Array Manipulation

The implementation uses `Array.prototype.splice` with three critical parameters:
- `i`: Start index (position of original sequence expression statement)
- `0`: Delete count (keeps the original, which is already marked as EmptyStatement)
- `...expr`: Items to insert (expanded expression statements)

This ensures the expanded statements appear at the correct position in the body.

### Loop Counter Management

The algorithm carefully maintains loop invariants:
```
i += expr.length        // Skip newly inserted statements
length = node.body.length  // Update length after splice modifies array
```

This prevents infinite loops and ensures all statements are processed exactly once.

Sources: [src/transformers/desequence.ts:18-32](), [src/util/guard]()

---

