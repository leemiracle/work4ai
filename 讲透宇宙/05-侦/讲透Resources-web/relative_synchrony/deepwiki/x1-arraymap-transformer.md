<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · extra page ArrayMap Transformer · fetched 2026-11-16 -->

# ArrayMap Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/transformers/arraymap.ts](src/transformers/arraymap.ts)
- [src/transformers/demangle.ts](src/transformers/demangle.ts)

</details>



## Purpose and Scope

The ArrayMap transformer performs array literal demapping and element access replacement. It identifies array literals used as lookup tables within function scopes, inlines their constant values at access sites, and removes the original array declarations. This transformation simplifies code by eliminating intermediate array data structures that serve only as constant value containers.

For object literal demapping and constant propagation, see [LiteralMap Transformer](#4.5). For general expression simplification, see [Simplify Transformer](#4.4).

## Overview

Array demapping is a code simplification technique that eliminates arrays used purely for storing constant values. Obfuscators often create arrays at the beginning of functions to store string or numeric literals, then access these arrays via index throughout the function body. The ArrayMap transformer recognizes this pattern, extracts the constant values, replaces all member access expressions with the corresponding literals, and removes the now-unused array declaration.

**Sources:** [src/transformers/arraymap.ts:1-71]()

## Architecture

### Transformer Structure

```mermaid
graph TB
    Transformer["Transformer&lt;TOptions&gt;<br/>Abstract Base Class"]
    ArrayMap["ArrayMap<br/>class ArrayMap extends Transformer"]
    TransformerOptions["ArrayMapOptions<br/>interface extends TransformerOptions"]
    
    Transformer -->|"extends"| ArrayMap
    TransformerOptions -->|"generic type"| ArrayMap
    
    ArrayMap -->|"constructor(options)"| Init["Initialize with name 'ArrayMap'"]
    ArrayMap -->|"transform(context)"| Transform["async transform method"]
    Transform -->|"calls"| Demap["demap(context)<br/>Core demapping logic"]
    
    Demap -->|"walks AST"| Functions["FunctionDeclaration<br/>FunctionExpression<br/>ArrowFunctionExpression"]
    Functions -->|"analyzes"| VariableDecl["First statement<br/>VariableDeclaration check"]
    VariableDecl -->|"validates"| ArrayPattern["Array starts with null<br/>Contains literals"]
    ArrayPattern -->|"extracts"| Values["Array values<br/>(string | number)[]"]
    Values -->|"walks function"| MemberExpr["MemberExpression nodes"]
    MemberExpr -->|"replaces with"| Literals["Literal nodes"]
    Literals -->|"cleanup"| RemoveDecl["Remove original array declaration"]
```

**Sources:** [src/transformers/arraymap.ts:19-71]()

### Integration in Context

```mermaid
graph LR
    Context["Context<br/>context.ts"]
    BuildList["buildTransformerList()<br/>line 130-179"]
    CaseSwitch["switch(name.toLowerCase())"]
    ArrayMapCase["case 'arraymap':<br/>line 160-162"]
    ArrayMapInstance["new ArrayMap(opt)"]
    TransformerArray["transformers: Transformer[]"]
    
    Context -->|"contains"| BuildList
    BuildList -->|"processes"| CaseSwitch
    CaseSwitch -->|"matches"| ArrayMapCase
    ArrayMapCase -->|"instantiates"| ArrayMapInstance
    ArrayMapInstance -->|"pushed to"| TransformerArray
```

**Sources:** [src/context.ts:20](), [src/context.ts:130-179](), [src/context.ts:160-162]()

## Array Identification Pattern

The ArrayMap transformer targets a specific pattern of array declarations that obfuscators commonly use:

| Criterion | Requirement | Location in Code |
|-----------|-------------|------------------|
| Function scope | Must be within a function body | [src/transformers/arraymap.ts:27-28]() |
| Position | First statement after filtering empty statements | [src/transformers/arraymap.ts:29-31]() |
| Declaration type | `VariableDeclaration` | [src/transformers/arraymap.ts:31]() |
| Declaration count | Exactly one declarator | [src/transformers/arraymap.ts:33]() |
| Initializer | Must be an `ArrayExpression` | [src/transformers/arraymap.ts:35]() |
| First element | Must be `null` | [src/transformers/arraymap.ts:36]() |
| Identifier | Must be a simple `Identifier` | [src/transformers/arraymap.ts:37-38]() |

### Pattern Detection Flow

```mermaid
flowchart TD
    Start["Function visitor invoked"]
    CheckBlock{"Is BlockStatement?"}
    FilterEmpty["filterEmptyStatements(body)"]
    CheckFirst{"First statement exists?"}
    CheckVarDecl{"Is VariableDeclaration?"}
    CheckDeclCount{"Exactly 1 declarator?"}
    CheckInit{"Has init?"}
    CheckArray{"Is ArrayExpression?"}
    CheckNull{"First element is null?"}
    CheckId{"Is Identifier?"}
    ExtractName["Extract identifier name"]
    ExtractValues["Extract array values<br/>(string | number)[]"]
    Process["Process member expressions"]
    Return["Return (skip this function)"]
    
    Start --> CheckBlock
    CheckBlock -->|"No"| Return
    CheckBlock -->|"Yes"| FilterEmpty
    FilterEmpty --> CheckFirst
    CheckFirst -->|"No"| Return
    CheckFirst -->|"Yes"| CheckVarDecl
    CheckVarDecl -->|"No"| Return
    CheckVarDecl -->|"Yes"| CheckDeclCount
    CheckDeclCount -->|"No"| Return
    CheckDeclCount -->|"Yes"| CheckInit
    CheckInit -->|"No"| Return
    CheckInit -->|"Yes"| CheckArray
    CheckArray -->|"No"| Return
    CheckArray -->|"Yes"| CheckNull
    CheckNull -->|"No"| Return
    CheckNull -->|"Yes"| CheckId
    CheckId -->|"No"| Return
    CheckId -->|"Yes"| ExtractName
    ExtractName --> ExtractValues
    ExtractValues --> Process
```

**Sources:** [src/transformers/arraymap.ts:27-41]()

## Value Extraction and Mapping

Once a valid array pattern is identified, the transformer extracts values from the array elements:

```mermaid
graph TB
    ArrayExpr["ArrayExpression<br/>decl.init.elements"]
    MapOperation["Map each element"]
    CheckElement{"Element is non-null?"}
    CheckLiteral{"Is Literal?"}
    ExtractValue["Extract el.value<br/>(string | number)"]
    KeepNull["Keep as null"]
    Values["values: (string | number)[]"]
    
    ArrayExpr -->|"iterate"| MapOperation
    MapOperation --> CheckElement
    CheckElement -->|"Yes"| CheckLiteral
    CheckElement -->|"No"| KeepNull
    CheckLiteral -->|"Yes"| ExtractValue
    CheckLiteral -->|"No"| KeepNull
    ExtractValue --> Values
    KeepNull --> Values
```

The mapping logic at [src/transformers/arraymap.ts:39-41]() creates an array where each position contains either:
- The literal value (`string` or `number`) if the element is a `Literal` node
- `null` if the element is null or not a literal

**Sources:** [src/transformers/arraymap.ts:39-41]()

## Member Expression Replacement

After extracting array values, the transformer walks the function body to find and replace member expressions:

### Replacement Logic

```mermaid
graph TB
    WalkFunc["walk(func, visitors)"]
    MemberExprVisitor["MemberExpression visitor"]
    CheckObject{"Is object Identifier?"}
    CheckProperty{"Is property LiteralNumeric?"}
    CheckName{"object.name === array name?"}
    CheckBounds{"index < values.length?"}
    GetValue["val = values[index]"]
    ReplaceNode["sp&lt;Literal&gt;(mx, {<br/>  type: 'Literal',<br/>  value: val<br/>})"]
    Skip["Skip (do not replace)"]
    
    WalkFunc -->|"enters"| MemberExprVisitor
    MemberExprVisitor --> CheckObject
    CheckObject -->|"No"| Skip
    CheckObject -->|"Yes"| CheckProperty
    CheckProperty -->|"No"| Skip
    CheckProperty -->|"Yes"| CheckName
    CheckName -->|"No"| Skip
    CheckName -->|"Yes"| CheckBounds
    CheckBounds -->|"No"| Skip
    CheckBounds -->|"Yes"| GetValue
    GetValue --> ReplaceNode
```

### Replacement Conditions

| Check | Purpose | Code Reference |
|-------|---------|----------------|
| `Guard.isIdentifier(mx.object)` | Ensure access is on an identifier | [src/transformers/arraymap.ts:45]() |
| `Guard.isLiteralNumeric(mx.property)` | Ensure index is a numeric literal | [src/transformers/arraymap.ts:46]() |
| `mx.object.name !== name` | Ensure identifier matches target array | [src/transformers/arraymap.ts:47]() |
| `index >= values.length` | Prevent out-of-bounds access | [src/transformers/arraymap.ts:49]() |

The `sp` (swap/replace) function at [src/transformers/arraymap.ts:51]() performs the actual AST node replacement, transforming `MemberExpression` nodes into `Literal` nodes.

**Sources:** [src/transformers/arraymap.ts:43-53]()

## Array Declaration Cleanup

After all member expressions are replaced, the transformer removes the original array declaration from the function body:

```mermaid
graph LR
    FuncBody["func.body.body<br/>Statement[]"]
    Filter["filter(statement)"]
    CheckStart{"statement.start === vd.start?"}
    CheckEnd{"statement.end === vd.end?"}
    Keep["Keep statement"]
    Remove["Remove statement"]
    NewBody["Updated function body"]
    
    FuncBody -->|"each statement"| Filter
    Filter --> CheckStart
    CheckStart -->|"Yes"| CheckEnd
    CheckStart -->|"No"| Keep
    CheckEnd -->|"Yes"| Remove
    CheckEnd -->|"No"| Keep
    Keep --> NewBody
```

The filter operation at [src/transformers/arraymap.ts:54-56]() removes statements that match both the start and end positions of the original variable declaration, ensuring the array declaration is eliminated while preserving all other statements.

**Sources:** [src/transformers/arraymap.ts:54-56]()

## Function Scope Traversal

The ArrayMap transformer applies its demapping logic to all function types in the AST:

### Visitor Configuration

```mermaid
graph TB
    Walk["walk(context.ast, visitors)"]
    
    subgraph "Visitor Map"
        FD["FunctionDeclaration:<br/>visitor"]
        FE["FunctionExpression:<br/>visitor"]
        AF["ArrowFunctionExpression:<br/>visitor"]
    end
    
    SharedVisitor["function visitor(func: Function)<br/>Shared demapping logic"]
    
    Walk -->|"traverses"| FD
    Walk -->|"traverses"| FE
    Walk -->|"traverses"| AF
    
    FD -->|"invokes"| SharedVisitor
    FE -->|"invokes"| SharedVisitor
    AF -->|"invokes"| SharedVisitor
```

All three function types (`FunctionDeclaration`, `FunctionExpression`, `ArrowFunctionExpression`) use the same visitor function, ensuring consistent demapping behavior across different function declaration styles.

**Sources:** [src/transformers/arraymap.ts:58-62]()

## Transform Method

The public `transform` method serves as the entry point for the ArrayMap transformer:

```mermaid
graph LR
    TransformMethod["transform(context: Context)<br/>async method"]
    DemanpCall["this.demap(context)"]
    Complete["Promise&lt;void&gt; resolved"]
    
    TransformMethod -->|"invokes"| DemanpCall
    DemanpCall -->|"completes"| Complete
```

The method signature at [src/transformers/arraymap.ts:67-69]() follows the `Transformer` interface contract, accepting a `Context` parameter and returning a `Promise<void>`. The implementation is straightforward, delegating all work to the `demap` method.

**Sources:** [src/transformers/arraymap.ts:67-69]()

## Example Transformation

Consider an obfuscated function containing an array lookup table:

**Before ArrayMap:**
```
function example() {
  var _0x1234 = [null, "hello", "world", 42];
  console.log(_0x1234[1]);
  console.log(_0x1234[2]);
  return _0x1234[3];
}
```

**After ArrayMap:**
```
function example() {
  console.log("hello");
  console.log("world");
  return 42;
}
```

The transformer:
1. Identifies `_0x1234` as a valid array pattern (starts with `null`)
2. Extracts values: `[null, "hello", "world", 42]`
3. Replaces `_0x1234[1]` with `"hello"`, `_0x1234[2]` with `"world"`, `_0x1234[3]` with `42`
4. Removes the `var _0x1234 = [...]` declaration

## Dependencies and Imports

The ArrayMap transformer relies on several utility modules:

| Import | Purpose | Usage Location |
|--------|---------|----------------|
| `sp` | AST node replacement | [src/transformers/arraymap.ts:51]() |
| `walk` | AST traversal | [src/transformers/arraymap.ts:58]() |
| `findNodeAt` | Range-based node search | Imported but not used |
| `Guard.*` | Type checking functions | [src/transformers/arraymap.ts:28,31,35,37,40,45-46]() |
| `filterEmptyStatements` | Statement filtering | [src/transformers/arraymap.ts:29]() |

**Type Guard Usage:**
- `Guard.isBlockStatement`: Validate function body structure
- `Guard.isVariableDeclaration`: Identify variable declarations
- `Guard.isArrayExpression`: Validate array initializer
- `Guard.isIdentifier`: Check identifier nodes
- `Guard.isLiteral`: Check literal elements
- `Guard.isLiteralNumeric`: Validate numeric indices

**Sources:** [src/transformers/arraymap.ts:1-17]()

## Relationship to Other Transformers

ArrayMap is part of the "Code Cleanup Transformers" group and works in coordination with:

```mermaid
graph TB
    LiteralMap["LiteralMap<br/>Object literal demapping"]
    ArrayMap["ArrayMap<br/>Array literal demapping"]
    Simplify["Simplify<br/>Expression simplification"]
    DeadCode["DeadCode<br/>Unreachable code removal"]
    MEC["MemberExpressionCleaner<br/>Computed to dot notation"]
    
    LiteralMap -.->|"similar strategy"| ArrayMap
    ArrayMap -->|"exposes dead code"| DeadCode
    ArrayMap -->|"creates simpler expressions"| Simplify
    MEC -->|"may create opportunities for"| ArrayMap
```

**Key relationships:**
- **LiteralMap**: Performs similar demapping but for object literals instead of arrays
- **DeadCode**: Removes the unused array declarations after ArrayMap replaces all references
- **Simplify**: Further simplifies the literal values that ArrayMap inlines
- **MemberExpressionCleaner**: May normalize member expressions before ArrayMap processes them

The transformer is typically executed in Phase 1 or Phase 3 of the deobfuscation pipeline, where cleanup transformers prepare code for or consolidate results after major transformations.

**Sources:** [src/context.ts:12-23](), High-Level System Architecture Diagram 3

---

