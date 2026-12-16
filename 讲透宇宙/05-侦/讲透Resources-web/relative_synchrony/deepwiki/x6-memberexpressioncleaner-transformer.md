<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · extra page MemberExpressionCleaner Transformer · fetched 2026-11-16 -->

# MemberExpressionCleaner Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.ts](src/index.ts)
- [src/transformers/desequence.ts](src/transformers/desequence.ts)
- [src/transformers/memberexpressioncleaner.ts](src/transformers/memberexpressioncleaner.ts)
- [src/transformers/transformer.ts](src/transformers/transformer.ts)

</details>



## Purpose and Scope

The MemberExpressionCleaner transformer converts computed member expressions with string literal properties into dot notation, improving code readability. This transformer specifically targets patterns like `obj["property"]` and converts them to `obj.property` when the property name is a valid JavaScript identifier.

This document covers the implementation and behavior of the MemberExpressionCleaner transformer. For information about the broader transformer architecture, see [Transformer System](#4). For other code cleanup transformers, see [Supporting Transformers](#4.6).

## Overview

The MemberExpressionCleaner transformer performs a focused optimization: normalizing property access patterns to their most readable form. JavaScript allows two syntaxes for accessing object properties:
- Dot notation: `obj.property`
- Computed notation: `obj["property"]`

Obfuscators often use computed notation unnecessarily, making code harder to read. This transformer reverses that pattern by converting computed member expressions back to dot notation wherever syntactically valid.

**Sources:** [src/transformers/memberexpressioncleaner.ts:1-42]()

## Class Structure

```mermaid
classDiagram
    class Transformer~TOptions~ {
        <<abstract>>
        +string name
        +TOptions options
        +transform(context: Context) Promise~void~
        #buildOptions(options: Partial~TOptions~) TOptions
    }
    
    class MemberExpressionCleaner {
        +constructor(options: Partial~MemberExpressionCleanerOptions~)
        +clean(ast: Program) this
        +transform(context: Context) Promise~void~
    }
    
    class TransformerOptions {
        <<interface>>
    }
    
    class MemberExpressionCleanerOptions {
        <<interface>>
        extends TransformerOptions
    }
    
    class Context {
        +Program ast
        +ScopeManager scopeManager
        +boolean isModule
    }
    
    Transformer <|-- MemberExpressionCleaner
    TransformerOptions <|-- MemberExpressionCleanerOptions
    MemberExpressionCleaner ..> MemberExpressionCleanerOptions : uses
    MemberExpressionCleaner ..> Context : receives
```

The MemberExpressionCleaner extends the abstract `Transformer` base class with no additional configuration options beyond the base `TransformerOptions` interface.

**Sources:** [src/transformers/memberexpressioncleaner.ts:11-15](), [src/transformers/transformer.ts:1-17]()

## Implementation Details

### Core Transformation Method

The transformer implements two key methods:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `clean()` | `clean(ast: Program): this` | Main transformation logic that walks the AST and converts computed member expressions |
| `transform()` | `async transform(context: Context): Promise<void>` | Public interface required by Transformer base class |

The `transform()` method serves as the entry point, extracting the AST from the context and delegating to `clean()`:

[src/transformers/memberexpressioncleaner.ts:39-41]()

**Sources:** [src/transformers/memberexpressioncleaner.ts:17-41]()

### Property Name Validation

```mermaid
flowchart TD
    Start["MemberExpression node"] --> CheckPrivate{"Is property<br/>PrivateIdentifier?"}
    CheckPrivate -->|Yes| Reject["Skip transformation"]
    CheckPrivate -->|No| CheckString{"Is property<br/>string Literal?"}
    CheckString -->|No| Reject
    CheckString -->|Yes| ValidateRegex{"Does property value<br/>match VALID_DOT_REGEX?"}
    ValidateRegex -->|No| Reject
    ValidateRegex -->|Yes| Transform["Convert to dot notation:<br/>1. Set computed = false<br/>2. Replace Literal with Identifier"]
    
    Transform --> Success["Transformation complete"]
    Reject --> End["No change"]
    Success --> End
```

The transformer uses a strict validation regex to determine if a property name can be safely converted to dot notation:

```
/^[a-z][\w]*$/i
```

This pattern ensures:
- First character is alphabetic (`[a-z]` with case-insensitive flag)
- Subsequent characters are word characters (`[\w]*` - letters, digits, underscore)
- No special characters like hyphens that would require computed notation (e.g., `content-type`)

**Sources:** [src/transformers/memberexpressioncleaner.ts:7-28]()

## Transformation Process

```mermaid
sequenceDiagram
    participant Pipeline as "Deobfuscation Pipeline"
    participant MEC as "MemberExpressionCleaner"
    participant Walk as "walk()"
    participant Node as "MemberExpression Node"
    
    Pipeline->>MEC: transform(context)
    MEC->>MEC: clean(context.ast)
    MEC->>Walk: walk(ast, visitor)
    
    loop For each MemberExpression
        Walk->>Node: Visit MemberExpression
        Node->>MEC: Check property type
        
        alt Property is PrivateIdentifier
            MEC->>Walk: Skip (return early)
        else Property is not string Literal
            MEC->>Walk: Skip (return early)
        else Property doesn't match VALID_DOT_REGEX
            MEC->>Walk: Skip (return early)
        else Valid transformation candidate
            MEC->>Node: Set node.computed = false
            MEC->>Node: Replace Literal with Identifier
            Node-->>MEC: Transformation complete
        end
    end
    
    Walk-->>MEC: Traversal complete
    MEC-->>Pipeline: Transformation complete
```

The transformation process follows these steps:

1. **AST Traversal**: Uses the `walk()` utility to traverse all nodes in the AST [src/transformers/memberexpressioncleaner.ts:18]()
2. **Node Filtering**: Visits only `MemberExpression` nodes [src/transformers/memberexpressioncleaner.ts:19]()
3. **Validation Checks**:
   - Rejects `PrivateIdentifier` properties (e.g., `#privateField`) [src/transformers/memberexpressioncleaner.ts:22]()
   - Requires string literal property [src/transformers/memberexpressioncleaner.ts:23]()
   - Validates property name against `VALID_DOT_REGEX` [src/transformers/memberexpressioncleaner.ts:27]()
4. **Node Mutation**:
   - Sets `node.computed = false` to indicate dot notation [src/transformers/memberexpressioncleaner.ts:29]()
   - Uses `sp()` helper to replace the `Literal` property with an `Identifier` [src/transformers/memberexpressioncleaner.ts:30-33]()

**Sources:** [src/transformers/memberexpressioncleaner.ts:17-36]()

## Transformation Examples

| Before | After | Notes |
|--------|-------|-------|
| `obj["property"]` | `obj.property` | Standard case - valid identifier |
| `obj["myVar123"]` | `obj.myVar123` | Alphanumeric property name |
| `obj["_private"]` | `obj._private` | Underscore is valid |
| `obj["content-type"]` | `obj["content-type"]` | Not transformed - hyphen requires computed notation |
| `obj["123invalid"]` | `obj["123invalid"]` | Not transformed - starts with digit |
| `obj["my var"]` | `obj["my var"]` | Not transformed - contains space |
| `obj[#privateField]` | `obj[#privateField]` | Not transformed - private identifier |
| `obj[variable]` | `obj[variable]` | Not transformed - not a string literal |

## Pipeline Integration

```mermaid
flowchart LR
    subgraph "Phase 1: Initial Cleanup"
        S1["Simplify"]
        MEC1["MemberExpressionCleaner"]
        LM["LiteralMap"]
    end
    
    subgraph "Phase 3: Post-String Cleanup"
        DS1["Desequence"]
        MEC2["MemberExpressionCleaner"]
        CF["ControlFlow"]
        DS2["Desequence"]
        MEC3["MemberExpressionCleaner"]
    end
    
    S1 --> MEC1
    MEC1 --> LM
    
    DS1 --> MEC2
    MEC2 --> CF
    CF --> DS2
    DS2 --> MEC3
```

The MemberExpressionCleaner appears **three times** in the deobfuscation pipeline:

1. **Phase 1** (After initial Simplify): Cleans up obvious computed property access early [src/transformers/memberexpressioncleaner.ts:1-42]()
2. **Phase 3** (Before ControlFlow): Normalizes property access after string decoding exposes more patterns
3. **Phase 3** (After ControlFlow): Final cleanup after control flow deflattening may have introduced new member expressions

This multi-pass approach ensures that property access patterns introduced or exposed by other transformers are normalized to their most readable form.

**Sources:** [src/transformers/memberexpressioncleaner.ts:1-42](), Referenced from Pipeline documentation

## Code Entity Mapping

```mermaid
graph TB
    subgraph "File: src/transformers/memberexpressioncleaner.ts"
        Class["MemberExpressionCleaner<br/>(lines 12-42)"]
        Constructor["constructor()<br/>(lines 13-15)"]
        Clean["clean(ast: Program)<br/>(lines 17-37)"]
        Transform["transform(context: Context)<br/>(lines 39-41)"]
        Regex["VALID_DOT_REGEX<br/>(line 9)"]
        Interface["MemberExpressionCleanerOptions<br/>(line 11)"]
    end
    
    subgraph "Imported Utilities"
        Walk["walk() from util/walk"]
        Guard["Guard from util/guard"]
        SP["sp() from util/types"]
        Types["Identifier, Program from util/types"]
    end
    
    subgraph "Base Classes"
        TransformerBase["Transformer<TOptions><br/>from transformer.ts"]
        TransformerOpts["TransformerOptions<br/>from transformer.ts"]
    end
    
    Class --> Constructor
    Class --> Clean
    Class --> Transform
    Class --> Interface
    
    Clean --> Regex
    Clean --> Walk
    Clean --> Guard
    Clean --> SP
    Clean --> Types
    
    Interface -.->|extends| TransformerOpts
    Class -.->|extends| TransformerBase
    
    Transform --> Clean
```

**Key Code Entities:**

- **Class**: `MemberExpressionCleaner` [src/transformers/memberexpressioncleaner.ts:12]()
- **Validation Pattern**: `VALID_DOT_REGEX` constant [src/transformers/memberexpressioncleaner.ts:9]()
- **Main Logic**: `clean()` method [src/transformers/memberexpressioncleaner.ts:17]()
- **Public Interface**: `transform()` method [src/transformers/memberexpressioncleaner.ts:39]()
- **Node Replacement**: `sp<Identifier>()` utility [src/transformers/memberexpressioncleaner.ts:30]()
- **Type Guards**: `Guard.isPrivateIdentifier()`, `Guard.isLiteralString()` [src/transformers/memberexpressioncleaner.ts:22-23]()

**Sources:** [src/transformers/memberexpressioncleaner.ts:1-42](), [src/util/types:1](), [src/util/guard:1](), [src/util/walk:1]()

## Dependencies

The transformer relies on several utility modules:

| Module | Imported Entities | Purpose |
|--------|------------------|---------|
| `../util/types` | `Program`, `Identifier`, `sp` | AST type definitions and node replacement helper |
| `../util/walk` | `walk` | AST traversal utility for visiting nodes |
| `../util/guard` | `Guard.*` | Type guard functions for safe node type checking |
| `../context` | `Context` | Shared state container passed between transformers |
| `./transformer` | `Transformer`, `TransformerOptions` | Base class and options interface |

**Sources:** [src/transformers/memberexpressioncleaner.ts:1-5]()

## Configuration

The `MemberExpressionCleanerOptions` interface currently extends `TransformerOptions` with no additional properties. The transformer operates with zero configuration, applying its transformation deterministically based on property name validation.

Future enhancements could add options such as:
- Custom validation patterns
- Whitelist/blacklist of property names
- Option to disable certain transformations

**Sources:** [src/transformers/memberexpressioncleaner.ts:11]()

## Performance Characteristics

The transformer performs a single-pass traversal of the AST with O(n) time complexity where n is the number of nodes. Each `MemberExpression` node undergoes constant-time validation checks:

1. Type guard checks: O(1)
2. Regex matching: O(m) where m is property name length (typically small)
3. Node mutation: O(1)

The transformation is non-recursive and does not maintain additional state, making it memory-efficient.

**Sources:** [src/transformers/memberexpressioncleaner.ts:17-36]()

---

