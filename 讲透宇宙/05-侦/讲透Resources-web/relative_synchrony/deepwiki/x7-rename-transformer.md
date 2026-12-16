<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · extra page Rename Transformer · fetched 2026-11-16 -->

# Rename Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.js](src/cli.js)
- [src/declarations/acorn-loose.d.ts](src/declarations/acorn-loose.d.ts)
- [src/deobfuscator.ts](src/deobfuscator.ts)
- [src/transformers/rename.ts](src/transformers/rename.ts)
- [src/util/words.ts](src/util/words.ts)

</details>



The Rename Transformer provides identifier renaming functionality to improve code readability after deobfuscation. It replaces obfuscated variable names, function names, and parameters with deterministically-generated readable names composed of random English words. Unlike the core deobfuscation transformers, Rename operates in a separate two-pass architecture where the code is regenerated and re-parsed before applying the renaming transformation.

For information about the overall transformer pipeline and execution order, see [Deobfuscation Pipeline](#3.3). For details on other supporting transformers, see [Supporting Transformers](#4.6).

**Sources:** [src/transformers/rename.ts:1-113](), [src/deobfuscator.ts:171-191]()

## Position in the Pipeline

The Rename transformer operates differently from all other transformers in the system. It runs in a dedicated, optional second pass that is only executed when the `rename` option is set to `true`.

```mermaid
flowchart TD
    Input["Input: Obfuscated Code"]
    Parse1["Parse with acorn"]
    MainPipeline["Main Deobfuscation Pipeline<br/>Simplify, StringDecoder, ControlFlow, etc."]
    Generate1["Generate Code<br/>escodegen"]
    
    CheckRename{"rename option<br/>enabled?"}
    
    Reparse["Re-parse Generated Code<br/>acorn"]
    CreateContext2["Create new Context<br/>with Rename transformer"]
    RenameTransform["Rename Transformer<br/>Scope-aware renaming"]
    Generate2["Generate Final Code<br/>escodegen"]
    
    Output["Output: Deobfuscated + Renamed"]
    OutputNoRename["Output: Deobfuscated Only"]
    
    Input --> Parse1
    Parse1 --> MainPipeline
    MainPipeline --> Generate1
    Generate1 --> CheckRename
    
    CheckRename -->|"Yes"| Reparse
    CheckRename -->|"No"| OutputNoRename
    
    Reparse --> CreateContext2
    CreateContext2 --> RenameTransform
    RenameTransform --> Generate2
    Generate2 --> Output
    
    style RenameTransform fill:#ffcccc
    style Reparse fill:#ccccff
```

**Diagram: Rename Transformer in Two-Pass Architecture**

The two-pass architecture is necessary because the Rename transformer requires accurate scope information from `eslint-scope`, which can only be reliably obtained from properly formatted code. The intermediate code generation and re-parsing ensures clean AST structure for scope analysis.

**Sources:** [src/deobfuscator.ts:171-191](), [src/deobfuscator.ts:158-169]()

## Configuration

The Rename transformer is disabled by default and must be explicitly enabled through configuration options.

| Configuration Point | Option Name | Type | Default | Description |
|-------------------|-------------|------|---------|-------------|
| CLI | `--rename` | boolean | `false` | Enable identifier renaming |
| Deobfuscator API | `rename` | boolean | `false` | Enable identifier renaming |
| Context Hash | `hash` | number | computed | Source code hash for PRNG seed |

**Sources:** [src/cli.js:19-23](), [src/deobfuscator.ts:59](), [src/deobfuscator.ts:185]()

## Name Generation Strategy

The Rename transformer uses deterministic pseudo-random name generation based on a Mersenne Twister PRNG seeded with the source code hash. This ensures that the same input code always produces the same renamed output.

```mermaid
flowchart LR
    SourceCode["Source Code"]
    Hash["sourceHash()<br/>32-bit hash"]
    MT["MersenneTwister<br/>PRNG seed"]
    
    DefType["Definition Type<br/>FunctionName/Parameter/Variable"]
    Prefix["Name Prefix<br/>func/arg/var"]
    
    GenWords["generateRandomWords()<br/>2 words from 1955-word list"]
    Concat["Concatenate:<br/>prefix + Word1 + Word2"]
    FinalName["Final Identifier:<br/>e.g., funcBuildCreate"]
    
    SourceCode --> Hash
    Hash --> MT
    
    DefType --> Prefix
    MT --> GenWords
    
    Prefix --> Concat
    GenWords --> Concat
    Concat --> FinalName
    
    style MT fill:#ffcccc
    style GenWords fill:#ccffcc
```

**Diagram: Name Generation Process**

### Prefix Assignment

The transformer assigns prefixes based on the definition type from `eslint-scope`:

```mermaid
graph TD
    DefType["Definition Type<br/>from eslint-scope"]
    
    FunctionName["FunctionName"]
    Parameter["Parameter"]
    Other["CatchClause<br/>ClassName<br/>ImportBinding<br/>Variable<br/>etc."]
    
    FuncPrefix["Prefix: 'func'"]
    ArgPrefix["Prefix: 'arg'"]
    VarPrefix["Prefix: 'var'"]
    
    DefType --> FunctionName
    DefType --> Parameter
    DefType --> Other
    
    FunctionName --> FuncPrefix
    Parameter --> ArgPrefix
    Other --> VarPrefix
```

**Diagram: Prefix Selection Logic**

**Sources:** [src/transformers/rename.ts:39-48](), [src/transformers/rename.ts:22-30]()

### Word Selection Algorithm

The word generation algorithm divides the 1955-word dictionary into segments and selects one word from each segment using the PRNG:

1. Divide word list into `length` (default: 2) equal segments
2. For each segment `i`:
   - Calculate `min = i * (wordList.length / length)`
   - Calculate `max = (i + 1) * (wordList.length / length)`
   - Select random index: `rand = (mt.random() * (max - min) + min) | 0`
   - Extract word and capitalize first letter
3. Concatenate all words

This ensures distribution across the entire vocabulary and reduces naming collisions.

**Sources:** [src/util/words.ts:1957-1968](), [src/transformers/rename.ts:66-67]()

## Scope-Based Renaming Process

The Rename transformer leverages `eslint-scope`'s scope analysis to safely rename identifiers while respecting lexical scoping rules.

```mermaid
flowchart TD
    Start["Start: Context with scopeManager"]
    InitMT["Initialize MersenneTwister<br/>seed = context.hash"]
    
    IterScopes["Iterate scopes:<br/>context.scopeManager.scopes"]
    
    GetUpperScope["getUpperScope()<br/>Find non-global ancestor scope"]
    
    IterVars["Iterate scope.variables"]
    CheckArgs{"variable.name<br/>== 'arguments'?"}
    Skip["Skip (reserved)"]
    
    GenName["Generate new name:<br/>prefix + generateRandomWords()"]
    RenameMap["Add to renamed Map"]
    
    RenameDefs["Rename definitions:<br/>findNodeAt() + update Identifier.name"]
    RenameRefs["Rename references:<br/>findNodeAt() + update Identifier.name"]
    UpdateVar["Update variable.name"]
    
    HandleScopeRefs["Handle scope.references<br/>with renamed map"]
    
    NextScope{"More scopes?"}
    End["End: All identifiers renamed"]
    
    Start --> InitMT
    InitMT --> IterScopes
    IterScopes --> GetUpperScope
    GetUpperScope --> IterVars
    
    IterVars --> CheckArgs
    CheckArgs -->|"Yes"| Skip
    CheckArgs -->|"No"| GenName
    
    GenName --> RenameMap
    RenameMap --> RenameDefs
    RenameDefs --> RenameRefs
    RenameRefs --> UpdateVar
    UpdateVar --> HandleScopeRefs
    
    Skip --> NextScope
    HandleScopeRefs --> NextScope
    NextScope -->|"Yes"| IterVars
    NextScope -->|"No"| End
```

**Diagram: Scope Traversal and Renaming Algorithm**

**Sources:** [src/transformers/rename.ts:101-107](), [src/transformers/rename.ts:58-99]()

## Code Entity Mapping

### Class Structure

```mermaid
classDiagram
    class Transformer~RenameOptions~ {
        <<abstract>>
        +name: string
        +options: RenameOptions
        +transform(context: Context) Promise~void~
    }
    
    class Rename {
        +mt: MersenneTwister
        +constructor(options: Partial~RenameOptions~)
        +getVarPrefix(type: DefinitionType) string
        +getUpperScope(scope: Scope) Scope | undefined
        +scopeVisitor(context: Context, scope: Scope) void
        +rename(context: Context) Promise~Rename~
        +transform(context: Context) Promise~void~
    }
    
    class MersenneTwister {
        +random() number
    }
    
    class Context {
        +ast: Program
        +scopeManager: ScopeManager
        +hash: number
    }
    
    class ScopeManager {
        +scopes: Scope[]
    }
    
    class Scope {
        +variables: Variable[]
        +references: Reference[]
        +upper: Scope | null
        +type: string
    }
    
    Transformer <|-- Rename
    Rename --> MersenneTwister : uses
    Rename --> Context : operates on
    Context --> ScopeManager : contains
    ScopeManager --> Scope : manages
```

**Diagram: Rename Transformer Class Relationships**

**Sources:** [src/transformers/rename.ts:33-37](), [src/transformers/rename.ts:1-20]()

### Key Methods

| Method | File Location | Purpose |
|--------|---------------|---------|
| `transform()` | [src/transformers/rename.ts:109-111]() | Entry point, delegates to `rename()` |
| `rename()` | [src/transformers/rename.ts:101-107]() | Initializes PRNG and iterates all scopes |
| `scopeVisitor()` | [src/transformers/rename.ts:58-99]() | Core renaming logic for a single scope |
| `getVarPrefix()` | [src/transformers/rename.ts:39-48]() | Maps definition types to prefixes |
| `getUpperScope()` | [src/transformers/rename.ts:49-57]() | Finds non-global ancestor scope |
| `generateRandomWords()` | [src/util/words.ts:1957-1968]() | Generates random word sequences |

### Identifier Resolution Process

```mermaid
sequenceDiagram
    participant R as Rename
    participant SM as scopeManager
    participant V as Variable
    participant AST as context.ast
    participant FNA as findNodeAt
    
    R->>SM: Get all scopes
    
    loop For each scope
        R->>SM: Get scope.variables
        
        loop For each variable
            R->>V: Get v.defs (definitions)
            
            loop For each definition
                R->>AST: Get def.name.range
                R->>FNA: findNodeAt(range, 'Identifier')
                FNA-->>R: Return Identifier node
                R->>AST: Update ident.name
            end
            
            R->>V: Get v.references
            
            loop For each reference
                R->>AST: Get ref.identifier.range
                R->>FNA: findNodeAt(range, 'Identifier')
                FNA-->>R: Return Identifier node
                R->>AST: Update ident.name
            end
            
            R->>V: Update v.name
        end
        
        R->>SM: Get scope.references
        
        loop For each reference
            R->>AST: Get ref.identifier.range
            R->>FNA: findNodeAt(range, 'Identifier')
            FNA-->>R: Return Identifier node
            R->>AST: Check renamed map and update
        end
    end
```

**Diagram: Identifier Update Sequence**

The transformer uses `findNodeAt()` with AST ranges to locate and update identifiers. This ensures that both the scope manager's metadata and the AST nodes remain synchronized.

**Sources:** [src/transformers/rename.ts:69-88](), [src/transformers/rename.ts:90-98]()

## Special Cases and Limitations

### Reserved Identifiers

The `arguments` identifier is explicitly skipped during renaming to avoid breaking function semantics:

```
if (v.name === 'arguments') continue
```

**Sources:** [src/transformers/rename.ts:64]()

### Scope Filtering

The `getUpperScope()` method ensures that renaming respects module/function boundaries by finding the highest non-global scope:

```mermaid
flowchart TD
    InputScope["Input: scope"]
    GetUpper["upper = scope.upper"]
    CheckNull{"upper exists?"}
    CheckGlobal{"upper.type<br/>== 'global'?"}
    
    ReturnScope["Return scope"]
    
    TraverseLoop{"upper.upper.type<br/>!= 'global'?"}
    MoveUp["upper = upper.upper"]
    
    InputScope --> GetUpper
    GetUpper --> CheckNull
    CheckNull -->|"No"| ReturnScope
    CheckNull -->|"Yes"| CheckGlobal
    CheckGlobal -->|"Yes"| ReturnScope
    CheckGlobal -->|"No"| TraverseLoop
    
    TraverseLoop -->|"Yes"| MoveUp
    TraverseLoop -->|"No"| ReturnScope
    MoveUp --> TraverseLoop
```

**Diagram: Upper Scope Resolution Logic**

This prevents renaming conflicts across different scopes and maintains proper variable shadowing semantics.

**Sources:** [src/transformers/rename.ts:49-57]()

## Integration Points

### Deobfuscator Integration

The Deobfuscator class handles the two-pass execution:

1. **After Main Pipeline** ([src/deobfuscator.ts:171]()): Check if `options.rename` is true
2. **Code Generation** ([src/deobfuscator.ts:172-174]()): Generate intermediate code with `escodegen.generate()`
3. **Re-parsing** ([src/deobfuscator.ts:175-179]()): Parse generated code with `this.parse()`
4. **New Context** ([src/deobfuscator.ts:180-184]()): Create Context with only Rename transformer
5. **Hash Seeding** ([src/deobfuscator.ts:185]()): Set `context.hash = sourceHash(source)`
6. **Execution** ([src/deobfuscator.ts:186-189]()): Run Rename transformer

**Sources:** [src/deobfuscator.ts:171-191]()

### CLI Integration

The CLI exposes the rename functionality through the `--rename` flag:

```javascript
.option('rename', {
  type: 'boolean',
  default: false,
  description: 'Rename symbols automatically',
})
```

**Sources:** [src/cli.js:19-23](), [src/cli.js:60]()

## Dependencies

| Dependency | Purpose | Usage Location |
|-----------|---------|----------------|
| `eslint-scope` | Scope analysis and variable tracking | [src/transformers/rename.ts:18]() |
| `mersenne-twister` | Deterministic PRNG | [src/transformers/rename.ts:19]() |
| `findNodeAt` | Range-based AST node search | [src/transformers/rename.ts:14]() |
| `generateRandomWords` | Word list and selection | [src/transformers/rename.ts:20]() |

**Sources:** [src/transformers/rename.ts:1-20](), [src/util/words.ts:1-2]()

---

