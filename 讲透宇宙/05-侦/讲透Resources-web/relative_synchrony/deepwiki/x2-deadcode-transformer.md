<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · extra page DeadCode Transformer · fetched 2026-11-16 -->

# DeadCode Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/transformers/deadcode.ts](src/transformers/deadcode.ts)
- [src/util/types.ts](src/util/types.ts)

</details>



## Purpose and Scope

The `DeadCode` transformer eliminates unreachable and redundant code from the AST that results from obfuscation artifacts. After other transformers like [Simplify](#4.4) evaluate constant expressions, many conditional branches become statically determinable (e.g., `if (true)` or `if (false)`). This transformer removes such dead branches, inlines always-true conditions, and eliminates unused variable declarations.

For broader information about the transformer architecture, see [Transformer System](#4). For expression simplification that creates dead code opportunities, see [Simplify Transformer](#4.4).

**Sources:** [src/transformers/deadcode.ts:1-173]()

---

## Transformer Overview

The `DeadCode` class extends the abstract `Transformer` base class and implements five distinct elimination strategies applied in sequence. The transformer operates on boolean literal conditions (`if (true)`, `if (false)`) and variable usage patterns discovered through scope analysis.

```mermaid
graph TD
    Input["AST with<br/>constant conditions"]
    
    Phase1["flipIfStatements()<br/>Normalize false conditions"]
    Phase2["removeDeadAlternates()<br/>Remove never-executed alternates"]
    Phase3["fixIfStatements()<br/>Inline always-true conditions"]
    Phase4["removeDead()<br/>Remove dead statements"]
    Phase5["removeDeadVariables()<br/>Remove unused declarations<br/>(currently disabled)"]
    
    Output["AST with<br/>dead code eliminated"]
    
    Input --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
    Phase5 --> Output
```

**Diagram: DeadCode transformation pipeline showing five sequential phases**

**Sources:** [src/transformers/deadcode.ts:14-173]()

---

## Class Structure and Interface

```mermaid
classDiagram
    class Transformer~DeadCodeOptions~ {
        <<abstract>>
        +name: string
        +transform(context: Context) Promise~void~
    }
    
    class DeadCode {
        -name: "DeadCode"
        +flipIfStatements(context: Context) DeadCode
        +removeDeadAlternates(context: Context) DeadCode
        +fixIfStatements(context: Context) DeadCode
        +removeDead(context: Context) DeadCode
        +removeDeadVariables(context: Context) DeadCode
        +transform(context: Context) Promise~void~
    }
    
    class Context {
        +ast: Program
        +scopeManager: ScopeManager
        +log(message, params)
    }
    
    Transformer~DeadCodeOptions~ <|-- DeadCode
    DeadCode --> Context : uses
```

**Diagram: Class relationships showing DeadCode extending Transformer and operating on Context**

| Component | Type | Purpose |
|-----------|------|---------|
| `DeadCode` | Class | Main transformer implementation |
| `DeadCodeOptions` | Interface | Configuration options (extends `TransformerOptions`) |
| `flipIfStatements` | Method | Normalizes false-condition branches |
| `removeDeadAlternates` | Method | Removes unreachable alternate branches |
| `fixIfStatements` | Method | Inlines always-true condition blocks |
| `removeDead` | Method | Removes dead if/while statements |
| `removeDeadVariables` | Method | Removes unused variable declarations |

**Sources:** [src/transformers/deadcode.ts:13-17](), [src/transformers/transformer.ts]()

---

## Transformation Phases

### Phase 1: Flip False-Condition If Statements

The `flipIfStatements` method normalizes if statements with literal `false` test conditions by swapping the consequent and alternate branches and inverting the test to `true`. This canonicalization simplifies subsequent phases.

```mermaid
graph LR
    Before["if (false) {<br/>  deadCode<br/>} else {<br/>  liveCode<br/>}"]
    
    After["if (true) {<br/>  liveCode<br/>}"]
    
    Before -->|"flipIfStatements()"| After
```

**Diagram: Transformation of false-condition if statement**

**Algorithm:**
1. Walk all `IfStatement` nodes
2. Check if test is literal boolean `false`
3. Verify alternate branch exists
4. Handle nested if-else chains with special logic
5. Swap `node.consequent` and `node.alternate`
6. Set `node.test.value = true`

**Special Case Handling:** If the alternate is itself an `IfStatement` with a non-true test or has its own alternate, the transformation is skipped to avoid creating invalid control flow.

**Sources:** [src/transformers/deadcode.ts:19-49]()

---

### Phase 2: Remove Dead Alternate Branches

The `removeDeadAlternates` method eliminates alternate branches from if statements where the test is literal `true`, as these branches are provably unreachable.

```mermaid
graph LR
    Before["if (true) {<br/>  liveCode<br/>} else {<br/>  deadCode<br/>}"]
    
    After["if (true) {<br/>  liveCode<br/>}"]
    
    Before -->|"removeDeadAlternates()"| After
```

**Diagram: Removal of unreachable alternate branch**

**Algorithm:**
1. Walk all `IfStatement` nodes
2. Check if alternate branch exists
3. Verify test is literal boolean `true`
4. Skip if alternate is an `IfStatement` (handled by next phase)
5. Delete `node.alternate` property

**Sources:** [src/transformers/deadcode.ts:51-64]()

---

### Phase 3: Inline Always-True Conditions

The `fixIfStatements` method inlines the body of if statements with literal `true` test conditions (and no alternate branch) directly into the parent block.

```mermaid
graph TD
    Before["BlockStatement {<br/>  statements...<br/>  if (true) {<br/>    stmt1<br/>    stmt2<br/>  }<br/>  moreStatements...<br/>}"]
    
    After["BlockStatement {<br/>  statements...<br/>  stmt1<br/>  stmt2<br/>  moreStatements...<br/>}"]
    
    Before -->|"fixIfStatements()"| After
```

**Diagram: Inlining of always-true if statement body**

**Algorithm:**
1. Walk all `IfStatement` nodes with ancestor tracking
2. Verify no alternate branch exists
3. Check test is literal boolean `true`
4. Verify parent is `BlockStatement` and consequent is `BlockStatement`
5. Find the if statement's index in parent's body array
6. Replace the if statement with its consequent's body statements using `Array.splice()`

**Sources:** [src/transformers/deadcode.ts:66-89]()

---

### Phase 4: Remove Dead Statements

The `removeDead` method eliminates entire if and while statements that are provably unreachable due to literal `false` test conditions.

```mermaid
graph LR
    BeforeIf["if (false) {<br/>  deadCode<br/>}"]
    
    BeforeWhile["while (false) {<br/>  deadLoop<br/>}"]
    
    Empty["(removed)"]
    
    BeforeIf -->|"removeDead()"| Empty
    BeforeWhile -->|"removeDead()"| Empty
```

**Diagram: Removal of dead if and while statements**

**Algorithm:**
1. **If statements:** Walk all `IfStatement` nodes, verify parent is `BlockStatement`, check test is literal `false` with no alternate, remove from parent body
2. **While statements:** Walk all `WhileStatement` nodes, verify parent is `BlockStatement`, check test is literal `false`, remove from parent body

Both use `Array.findIndex()` to locate the statement within the parent block's body array, matching by type, start, and end positions, then remove it with `Array.splice()`.

**Sources:** [src/transformers/deadcode.ts:91-127]()

---

### Phase 5: Remove Unused Variables

The `removeDeadVariables` method uses scope analysis to identify and remove variable declarations that are never referenced. This phase is **currently disabled** in the `transform` method (line 171 is commented out).

```mermaid
graph TD
    Scope["Context.scopeManager<br/>(eslint-scope)"]
    
    Function["Function scope<br/>(FunctionDeclaration,<br/>FunctionExpression,<br/>ArrowFunctionExpression)"]
    
    Variables["scope.variables[]<br/>Variable metadata"]
    
    Check{"variable.references.length === 0<br/>AND<br/>variable.defs.length === 1<br/>AND<br/>def.type === 'Variable'"}
    
    Find["findNodeAt()<br/>Locate VariableDeclaration"]
    
    Remove["Filter out VariableDeclarator<br/>from declarations array"]
    
    Scope --> Function
    Function --> Variables
    Variables --> Check
    Check -->|"Yes"| Find
    Find --> Remove
```

**Diagram: Variable removal flow using scope analysis**

**Implementation Details:**

| Step | Operation | Purpose |
|------|-----------|---------|
| Visitor pattern | Walk all function types | Each function has its own scope |
| Scope acquisition | `context.scopeManager.acquire(func)` | Get scope for current function |
| Variable filtering | Skip `arguments`, multi-identifier, multi-def | Only handle simple cases |
| Reference check | `v.references.length === 0` | Identify unused variables |
| Node location | `findNodeAt<VariableDeclaration>()` | Find parent declaration |
| Removal | Filter `declarations` array | Remove unused declarator |

**Why Disabled:** The method is commented out in the transform pipeline (line 171), likely due to potential issues with variables that appear unused but are referenced through dynamic access patterns or have side effects in their initializers.

**Sources:** [src/transformers/deadcode.ts:129-173](), [src/context.ts:106]()

---

## Integration with Deobfuscation Pipeline

The `DeadCode` transformer appears multiple times in the standard pipeline to progressively eliminate dead code as other transformers create opportunities:

```mermaid
graph TD
    Phase1["Phase 1: Initial Cleanup<br/>Simplify → MemberExpressionCleaner<br/>→ LiteralMap → DeadCode"]
    
    StringDecoder["Phase 2: String Decoding<br/>StringDecoder"]
    
    Phase3["Phase 3: Post-String Cleanup<br/>Simplify → ... → ControlFlow → ..."]
    
    Phase4["Phase 4: Final Optimization<br/>Simplify → DeadCode → Simplify → DeadCode"]
    
    Phase1 --> StringDecoder
    StringDecoder --> Phase3
    Phase3 --> Phase4
    
    style Phase1 fill:#f9f9f9
    style Phase4 fill:#f9f9f9
```

**Diagram: DeadCode placement in the four-phase deobfuscation pipeline**

### Pipeline Positions

| Position | Phase | Rationale |
|----------|-------|-----------|
| After Phase 1 LiteralMap | Initial Cleanup | Remove dead code exposed by constant propagation |
| Phase 4 (twice) | Final Optimization | Iterative refinement with Simplify creates more dead code opportunities |

The alternating pattern of `Simplify → DeadCode → Simplify → DeadCode` in Phase 4 creates a refinement loop where expression simplification exposes dead branches, removal of those branches simplifies remaining code, which may expose more dead branches.

**Sources:** [src/context.ts:154-156](), [README.md]()

---

## Technical Implementation Details

### AST Walking and Modification

The transformer uses the `walk` utility for AST traversal with specific node type visitors:

```mermaid
graph TD
    Walk["walk(context.ast, visitors)"]
    
    IfVisitor["IfStatement visitor<br/>Accesses node, state, ancestors"]
    WhileVisitor["WhileStatement visitor<br/>Accesses node, state, ancestors"]
    FuncVisitor["Function visitors<br/>FunctionDeclaration<br/>FunctionExpression<br/>ArrowFunctionExpression"]
    
    Walk --> IfVisitor
    Walk --> WhileVisitor
    Walk --> FuncVisitor
```

**Diagram: AST traversal pattern using specialized visitors**

### Node Type Guards

The transformer relies heavily on type guards from `src/util/guard.ts` for safe node type checking:

| Type Guard | Usage | Purpose |
|------------|-------|---------|
| `Guard.isLiteralBoolean(node)` | All phases | Verify test is boolean literal |
| `Guard.isIfStatement(node)` | Phase 1, 2 | Check for nested if statements |
| `Guard.isBlockStatement(node)` | Phase 3, 4 | Verify parent/child block structure |

**Sources:** [src/transformers/deadcode.ts:25-117](), [src/util/guard.ts]()

### Node Replacement Strategy

The `sp` (set properties) utility is used for in-place node modification:

```
sp<IfStatement>(node, {
  consequent: alt as any,
  alternate: cons as any,
})
```

This updates node properties without creating a new node object, maintaining AST integrity and position information (`start`, `end`).

**Sources:** [src/transformers/deadcode.ts:42-45](), [src/util/types.ts:9-17]()

### Array Splicing for Removal

Parent block body arrays are modified using `Array.splice()` for statement removal:

```
parent.body.splice(ourIdx, 1, ...node.consequent.body)  // Replace with statements
parent.body.splice(ourIdx, 1)                           // Remove entirely
```

The index is located using `Array.findIndex()` with matching by `type`, `start`, and `end` properties to ensure correct identification.

**Sources:** [src/transformers/deadcode.ts:85](), [src/transformers/deadcode.ts:110]()

---

## Scope Analysis Infrastructure

The `removeDeadVariables` method demonstrates integration with `eslint-scope` for variable usage analysis:

```mermaid
graph TD
    Context["context.scopeManager<br/>(eslint-scope)"]
    
    Acquire["scopeManager.acquire(func)<br/>Get function scope"]
    
    Variables["scope.variables[]<br/>Array of variable metadata"]
    
    VarData["Variable {<br/>  name: string<br/>  identifiers: Identifier[]<br/>  defs: Definition[]<br/>  references: Reference[]<br/>}"]
    
    Context --> Acquire
    Acquire --> Variables
    Variables --> VarData
```

**Diagram: Scope analysis data flow from Context to variable metadata**

### Variable Definition Structure

Each variable in a scope includes:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `string` | Variable identifier name |
| `identifiers` | `Identifier[]` | Binding identifiers |
| `defs` | `Definition[]` | Variable definitions (declarations) |
| `references` | `Reference[]` | All references to the variable |
| `defs[].type` | `string` | Definition type (e.g., "Variable") |
| `defs[].node` | `VariableDeclarator` | AST node for declaration |
| `defs[].parent` | `VariableDeclaration` | Parent declaration statement |

**Sources:** [src/transformers/deadcode.ts:131-155](), [src/context.ts:106]()

---

## Chaining and Method Design

Each phase method returns `this`, enabling method chaining in the `transform` method:

```
this.flipIfStatements(context)
    .removeDeadAlternates(context)
    .fixIfStatements(context)
    .removeDead(context)
```

This fluent interface pattern provides:
- Clear sequential ordering of transformations
- Concise expression of the pipeline
- Potential for conditional phase execution
- Easy addition/removal of phases during development

**Sources:** [src/transformers/deadcode.ts:167-171]()

---

## Limitations and Known Issues

### Disabled Variable Removal

The `removeDeadVariables` phase is commented out in the production pipeline. Potential issues that may have led to this:

1. **Side Effects:** Variable initializers may have side effects even if the variable is never read
2. **Dynamic Access:** Variables accessed via `eval()` or bracket notation may not appear in static references
3. **Hoisting:** Variable declarations may be required for correct hoisting behavior
4. **Edge Cases:** The filtering logic (single identifier, single definition) may be too restrictive or miss important cases

### Conservative Guards

Several checks include defensive guards that may skip valid transformations:
- Phase 1 skips complex nested if-else chains (lines 28-34)
- Phase 2 skips if alternates that are themselves if statements (line 58)
- Phase 3-4 require parent to be `BlockStatement`, limiting applicability

These conservative checks prevent potential correctness issues at the cost of missing some optimization opportunities.

**Sources:** [src/transformers/deadcode.ts:171](), [src/transformers/deadcode.ts:28-34]()

---

## Usage Examples

### Typical Invocation

The `DeadCode` transformer is instantiated through the Context's transformer list builder:

```
// From context.ts buildTransformerList
case 'deadcode':
  transformers.push(new DeadCode(opt))
  break
```

Configuration is passed through the standard `TransformerOptions` interface, though `DeadCode` currently defines no additional options beyond the base.

**Sources:** [src/context.ts:154-156]()

### Effect on Obfuscated Code

After `Simplify` evaluates:
- `if (5 > 3)` becomes `if (true)`
- `while (0)` becomes `while (false)`

The `DeadCode` transformer then:
- Inlines the true branch
- Removes the false loop entirely

This two-transformer collaboration is why they alternate in the final optimization phase.

**Sources:** Pipeline documentation from high-level diagrams

---

