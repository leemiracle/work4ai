<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · page 5 Utility Modules · fetched 2026-11-16 -->

# Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/transformers/controlflow.ts](src/transformers/controlflow.ts)
- [src/util/guard.ts](src/util/guard.ts)
- [src/util/helpers.ts](src/util/helpers.ts)
- [src/util/walk.ts](src/util/walk.ts)

</details>



This document provides an overview of the shared utility modules that support the transformer infrastructure in Synchrony. These utilities provide fundamental operations for AST manipulation, type checking, node traversal, and common helper functions used throughout the deobfuscation pipeline.

The utility modules are organized in the `src/util/` directory and provide a stable foundation upon which all transformers depend. Detailed documentation for specific utility categories can be found in the child pages: [AST Walking and Traversal](#5.1), [Type Guards](#5.2), and [Helper Functions and Utilities](#5.3).

For information about the transformer system that consumes these utilities, see [Transformer System](#4). For details about AST processing infrastructure including external dependencies, see [AST Processing Infrastructure](#3.4).

## Utility Module Architecture

The utility modules form a layered infrastructure that extends external dependencies (acorn, eslint-scope) with Synchrony-specific functionality. All transformers depend on these utilities for safe, consistent AST manipulation.

```mermaid
graph TB
    subgraph ExternalDeps["External Dependencies"]
        acorn["acorn<br/>Parser"]
        acornWalk["acorn-walk<br/>Base Visitors"]
        eslintScope["eslint-scope<br/>Scope Analysis"]
        estree["estree<br/>Type Definitions"]
    end
    
    subgraph UtilModules["Utility Modules (src/util/)"]
        types["types.ts<br/>Type Definitions<br/>- Node union types<br/>- Custom AST interfaces<br/>- Helper type aliases"]
        walk["walk.ts<br/>IMPORTANCE: 7.84<br/>- walk&lt;TState&gt;<br/>- findNodeAt&lt;TNode&gt;<br/>- Ancestor tracking<br/>- Error handling"]
        guard["guard.ts<br/>IMPORTANCE: 10.24<br/>- 26+ type guards<br/>- isLiteral variants<br/>- isExpression variants<br/>- Type narrowing"]
        helpers["helpers.ts<br/>IMPORTANCE: 2.43<br/>- immutate<br/>- literalOrIdentifierToString<br/>- filterEmptyStatements"]
        translator["translator.ts<br/>- literalOrUnaryExpressionToNumber<br/>- createLiteral<br/>- unaryExpressionToNumber"]
    end
    
    subgraph Transformers["All Transformers"]
        StringDecoder["StringDecoder"]
        ControlFlow["ControlFlow"]
        Simplify["Simplify"]
        LiteralMap["LiteralMap"]
        OtherTransformers["8+ Other Transformers"]
    end
    
    estree -.->|extends| types
    acornWalk -.->|extends| walk
    acorn -.->|provides nodes to| walk
    
    types --> walk
    types --> guard
    types --> helpers
    types --> translator
    
    walk --> StringDecoder
    walk --> ControlFlow
    walk --> Simplify
    walk --> LiteralMap
    walk --> OtherTransformers
    
    guard --> StringDecoder
    guard --> ControlFlow
    guard --> Simplify
    guard --> LiteralMap
    guard --> OtherTransformers
    
    helpers --> ControlFlow
    helpers --> Simplify
    helpers --> LiteralMap
    
    translator --> Simplify
    translator --> StringDecoder
    
    eslintScope -.->|scope info| Transformers
```

**Diagram: Utility Module Dependencies and Consumer Relationships**

Sources: [src/util/walk.ts:1-126](), [src/util/guard.ts:1-151](), [src/util/helpers.ts:1-18](), [src/transformers/controlflow.ts:1-23]()

## Module Organization

The utility modules are located in `src/util/` and organized by functional category:

| Module | Purpose | Key Exports | Importance |
|--------|---------|-------------|------------|
| `walk.ts` | AST traversal with visitor pattern, range-based node search | `walk<TState>`, `findNodeAt<TNode>` | 7.84 |
| `guard.ts` | Type-safe AST node validation with TypeScript type narrowing | 26+ type guard functions (e.g., `isLiteral`, `isIdentifier`) | 10.24 |
| `helpers.ts` | Common helper utilities for node manipulation | `immutate`, `literalOrIdentifierToString`, `filterEmptyStatements` | 2.43 |
| `translator.ts` | Numeric literal conversion and node creation | `literalOrUnaryExpressionToNumber`, `createLiteral` | N/A |
| `types.ts` | TypeScript type definitions extending estree | Custom node types, union types, helper aliases | N/A |

Sources: [src/util/walk.ts:1-126](), [src/util/guard.ts:1-151](), [src/util/helpers.ts:1-18]()

## Core Utility Categories

### 1. AST Traversal Utilities

The `walk` module provides depth-first AST traversal with custom visitor support and ancestor tracking. It extends `acorn-walk` with error handling and state management.

**Primary Function**: `walk<TState>(node, visitors, base?, state?, override?)`

The `walk` function accepts a visitor object where keys are node types and values are callback functions. Each visitor receives:
- `node`: The current AST node (typed according to the visitor key)
- `state`: Custom state (or ancestor array if no state provided)
- `ancestors`: Array of ancestor nodes from root to current node

**Example Usage from ControlFlow Transformer**:

[src/transformers/controlflow.ts:71-126]() demonstrates using `walk` with nested traversals to find and populate empty object declarations:

```typescript
walk(context.ast, {
  BlockStatement(node) {
    walk(node, {
      VariableDeclarator(decl) {
        // Process declarators
        walk(node, {
          ExpressionStatement(expr) {
            // Process expressions
          }
        })
      }
    })
  }
})
```

Sources: [src/util/walk.ts:54-86](), [src/transformers/controlflow.ts:71-126]()

### 2. Type Guard Functions

The `guard` module provides 26+ type guard functions that enable TypeScript type narrowing. Each function returns a boolean and acts as a type predicate, allowing safe access to type-specific properties.

```mermaid
graph LR
    subgraph GuardCategories["Type Guard Categories"]
        Literals["Literal Guards<br/>- isLiteral<br/>- isLiteralString<br/>- isLiteralNumeric<br/>- isLiteralBoolean"]
        Expressions["Expression Guards<br/>- isUnaryExpression<br/>- isSequenceExpression<br/>- isAssignmentExpression<br/>- isBinaryExpression<br/>- isCallExpression<br/>- isMemberExpression<br/>- isLogicalExpression"]
        Statements["Statement Guards<br/>- isExpressionStatement<br/>- isReturnStatement<br/>- isVariableDeclaration<br/>- isBlockStatement<br/>- isSwitchStatement<br/>- isIfStatement<br/>- isForStatement"]
        Functions["Function Guards<br/>- isFunctionExpression<br/>- isFunctionDeclaration<br/>- isArrowFunctionExpression"]
        Other["Other Guards<br/>- isIdentifier<br/>- isArrayExpression<br/>- isObjectExpression<br/>- isUpdateExpression<br/>- isPrivateIdentifier"]
    end
    
    Usage["Usage Pattern:<br/>if (isLiteral(node)) {<br/>  // node.value available<br/>}<br/>if (isIdentifier(node)) {<br/>  // node.name available<br/>}"]
    
    Literals --> Usage
    Expressions --> Usage
    Statements --> Usage
    Functions --> Usage
    Other --> Usage
```

**Diagram: Type Guard Function Categories**

Sources: [src/util/guard.ts:1-151]()

**Example Usage Pattern from ControlFlow**:

[src/transformers/controlflow.ts:73-99]() shows typical guard usage with nested type checks:

```typescript
if (!Guard.isIdentifier(decl.id)) return
if (!decl.init || !Guard.isObjectExpresesion(decl.init)) return
// Now TypeScript knows decl.id.name and decl.init.properties exist

if (!Guard.isAssignmentExpression(expr.expression)) return
if (!Guard.isMemberExpression(ae.left)) return
if (!Guard.isIdentifier(ae.left.object) || 
    !Guard.isIdentifier(ae.left.property)) return
// Now all nested properties are safely accessible
```

Sources: [src/util/guard.ts:39-150](), [src/transformers/controlflow.ts:73-99]()

### 3. Helper Functions

The `helpers` module provides common operations used across transformers:

| Function | Signature | Purpose |
|----------|-----------|---------|
| `immutate` | `(item: any) => any` | Deep copy via JSON serialization for AST node cloning |
| `literalOrIdentifierToString` | `(node: Node) => string` | Extract string value from Literal or Identifier node |
| `filterEmptyStatements` | `(nodes: Node[]) => Node[]` | Remove EmptyStatement nodes from arrays |

**Example Usage from ControlFlow**:

[src/transformers/controlflow.ts:49-56]() demonstrates `immutate` for safe node cloning:

```typescript
let immRtn = immutate(fx.body.body[0].argument)
walk(immRtn, {
  Identifier(id) {
    const node = paramMap.get(id.name)
    if (!node) return
    sp<Node>(id, node)  // sp from types.ts replaces node
  }
})
```

[src/transformers/controlflow.ts:155]() uses `literalOrIdentifierToString` to extract property keys:

```typescript
literalOrIdentifierToString((p as any).key).length === 5
```

Sources: [src/util/helpers.ts:1-18](), [src/transformers/controlflow.ts:49-56]()

## Utility Import Patterns

The following diagram illustrates the typical import pattern used by transformers:

```mermaid
graph TB
    Transformer["Transformer Implementation<br/>(e.g., ControlFlow)"]
    
    TypesImport["import {<br/>  Node, Literal, Property,<br/>  sp, getBlockId,<br/>  CallExpression, Identifier<br/>} from '../util/types'"]
    
    WalkImport["import { walk }<br/>from '../util/walk'"]
    
    GuardImport["import * as Guard<br/>from '../util/guard'"]
    
    HelpersImport["import {<br/>  immutate,<br/>  literalOrIdentifierToString,<br/>  filterEmptyStatements<br/>} from '../util/helpers'"]
    
    Transformer --> TypesImport
    Transformer --> WalkImport
    Transformer --> GuardImport
    Transformer --> HelpersImport
    
    TypesImport -.->|provides types & sp| Transformer
    WalkImport -.->|provides traversal| Transformer
    GuardImport -.->|provides type checks| Transformer
    HelpersImport -.->|provides utilities| Transformer
```

**Diagram: Standard Utility Import Pattern**

Sources: [src/transformers/controlflow.ts:1-23]()

## Usage Example: Control Flow Transformer

The ControlFlow transformer demonstrates comprehensive utility usage across all categories:

```mermaid
graph TD
    Start["ControlFlow.transform()"]
    
    Start --> PopulateObjects["populateEmptyObjects(context)"]
    Start --> FindStorage["findStorageNode(context)"]
    Start --> Deflatten["deflatten(context)"]
    
    PopulateObjects --> WalkAST1["walk(context.ast, {<br/>BlockStatement: ...})"]
    WalkAST1 --> GuardChecks1["Guard.isIdentifier(decl.id)<br/>Guard.isObjectExpression(decl.init)<br/>Guard.isAssignmentExpression(...)"]
    GuardChecks1 --> Helper1["literalOrIdentifierToString()<br/>to extract property names"]
    
    FindStorage --> WalkAST2["walk(context.ast, {<br/>BlockStatement: ...})"]
    WalkAST2 --> GuardChecks2["Guard.isLiteral(prop.value)<br/>Guard.isFunctionExpression(prop.value)<br/>Guard.isReturnStatement(...)"]
    GuardChecks2 --> Helper2["immutate(prop.value)<br/>filterEmptyStatements(body)"]
    Helper2 --> TypesUtil["sp&lt;Node&gt;(id, node)<br/>getBlockId(node)"]
    
    Deflatten --> WalkAST3["walk(context.ast, {<br/>WhileStatement: ...})"]
    WalkAST3 --> GuardChecks3["Guard.isLiteralBoolean(node.test)<br/>Guard.isSwitchStatement(...)<br/>Guard.isMemberExpression(...)"]
```

**Diagram: Utility Usage Flow in ControlFlow Transformer**

Sources: [src/transformers/controlflow.ts:70-438]()

## Node Replacement and Mutation

A critical utility pattern is the `sp` function from `types.ts`, which replaces AST nodes in-place. This function is imported and used extensively:

**Usage Pattern**:
```typescript
import { sp } from '../util/types'

// Replace a MemberExpression with a Literal
sp<Literal>(memberExpression, {
  type: 'Literal',
  value: 'decoded string'
})

// Replace a CallExpression with its computed result
sp<Node>(callExpression, computedNode)
```

This pattern allows transformers to modify the AST during traversal without breaking the visitor pattern or requiring AST regeneration.

Sources: [src/transformers/controlflow.ts:54](), [src/transformers/controlflow.ts:299](), [src/transformers/controlflow.ts:320]()

## Error Handling in Utilities

The `walk` function includes built-in error handling to prevent visitor failures from crashing the entire deobfuscation process:

[src/util/walk.ts:69-82]() wraps visitor execution in try-catch:

```typescript
if (found) {
  try {
    found(node as any, st || ancestors, ancestors)
  } catch (err: any) {
    console.error(
      'Caught an error while attempting to run AST visitor!\n\nnode =',
      node,
      '\nerr =',
      err
    )
  }
}
```

This design allows partial deobfuscation even when individual transformer operations fail on specific nodes.

Sources: [src/util/walk.ts:69-82]()

## Utility Dependencies

The utility modules have minimal external dependencies and form a clean abstraction layer:

| Utility | External Dependencies | Purpose |
|---------|----------------------|---------|
| `walk.ts` | `acorn-walk` (base visitors), `estree` (types) | AST traversal foundation |
| `guard.ts` | `estree` (types) | Type definition source |
| `helpers.ts` | None (pure utility functions) | Self-contained helpers |
| `translator.ts` | References `guard.ts` | Type-checked conversions |
| `types.ts` | `estree`, custom extensions | Type system foundation |

Sources: [src/util/walk.ts:30-31](), [src/util/guard.ts:1-2](), [src/util/helpers.ts:1-2]()

---

