<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/context.ts](src/context.ts)
- [src/deobfuscator.ts](src/deobfuscator.ts)

</details>



## Purpose and Scope

This document describes the fundamental architecture of the synchrony deobfuscation system. It covers the core components that orchestrate the deobfuscation process: the `Deobfuscator` class that serves as the main entry point, the `Context` object that manages shared state, the multi-phase transformation pipeline, and the underlying AST processing infrastructure.

For details on specific transformers and their algorithms, see [Transformer System](#4). For information on installation and usage, see [Getting Started](#2). For utility functions and helper modules, see [Utility Modules](#5).

---

## System Architecture Overview

The deobfuscation system is built around three core architectural components that work together to transform obfuscated JavaScript into readable code.

### Core Components Diagram

```mermaid
graph TB
    subgraph "Entry Point"
        Deobfuscator["Deobfuscator<br/>src/deobfuscator.ts"]
    end
    
    subgraph "Parsing Layer"
        acorn["acorn.parse()"]
        acornLoose["acornLoose.parse()"]
    end
    
    subgraph "State Management"
        Context["Context<br/>src/context.ts"]
        AST["ast: Program"]
        ScopeManager["scopeManager: ScopeManager"]
        StringState["String Decoding State<br/>stringArrays, stringDecoders"]
        CFState["Control Flow State<br/>controlFlowStorageNodes"]
    end
    
    subgraph "Transformation Pipeline"
        Phase1["Phase 1: Initial Cleanup"]
        Phase2["Phase 2: String Decoding"]
        Phase3["Phase 3: Control Flow"]
        Phase4["Phase 4: Optimization"]
        RenamePhase["Optional: Rename Phase"]
    end
    
    subgraph "Code Generation"
        escodegen["escodegen.generate()"]
    end
    
    Deobfuscator -->|"parse()"| acorn
    Deobfuscator -->|"loose mode"| acornLoose
    acorn -->|"creates"| AST
    acornLoose -->|"creates"| AST
    
    Deobfuscator -->|"new Context()"| Context
    Context --> AST
    Context --> ScopeManager
    Context --> StringState
    Context --> CFState
    
    Context -->|"flows through"| Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> RenamePhase
    
    RenamePhase -->|"generates"| escodegen
    Phase4 -->|"generates"| escodegen
    escodegen -->|"returns"| Deobfuscator
```

**Sources:** [src/deobfuscator.ts:1-212](), [src/context.ts:1-181]()

---

## Component Responsibilities

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| `Deobfuscator` | [src/deobfuscator.ts]() | Pipeline orchestration, parsing, code generation |
| `Context` | [src/context.ts]() | Shared state container, transformer registry |
| `acorn` / `acorn-loose` | External dependency | JavaScript parsing to AST |
| `eslint-scope` | External dependency | Variable scope analysis |
| `escodegen` | External dependency | AST to JavaScript code generation |
| `Transformer` instances | [src/transformers/]() | Individual AST transformations |

**Sources:** [src/deobfuscator.ts:85-212](), [src/context.ts:90-180]()

---

## Deobfuscator Class

The `Deobfuscator` class in [src/deobfuscator.ts]() is the main entry point and orchestrator for the entire deobfuscation process. It manages the high-level workflow: parsing, transformation, and code generation.

### Class Structure

```mermaid
classDiagram
    class Deobfuscator {
        +DeobfuscateOptions defaultOptions
        -buildOptions(options) DeobfuscateOptions
        -buildAcornOptions(options) SAcornOptions
        -parse(input, options, deobfOptions) Node
        +deobfuscateNode(node, options) Promise~Program~
        +deobfuscateSource(source, options) Promise~string~
    }
    
    class DeobfuscateOptions {
        +ecmaVersion: ecmaVersion
        +transformChainExpressions: boolean
        +customTransformers: TransformerArray
        +rename: boolean
        +sourceType: "both" | "module" | "script"
        +loose: boolean
    }
    
    Deobfuscator --> DeobfuscateOptions
```

**Sources:** [src/deobfuscator.ts:85-99]()

### Parsing Strategy

The `Deobfuscator` implements a flexible parsing strategy that handles both strict and loose parsing modes, as well as automatic detection of module vs. script source types.

```mermaid
flowchart TD
    Start["deobfuscateSource(source, options)"]
    CheckLoose{"options.loose?"}
    CheckSourceType{"options.sourceType"}
    
    Start --> CheckLoose
    CheckLoose -->|"false"| UseAcorn["Use acorn.parse()"]
    CheckLoose -->|"true"| UseLoose["Use acornLoose.parse()"]
    
    UseAcorn --> CheckSourceType
    UseLoose --> CheckSourceType
    
    CheckSourceType -->|"'both'"| TryModule["Try parse as module"]
    CheckSourceType -->|"'module'"| ParseModule["Parse as module"]
    CheckSourceType -->|"'script'"| ParseScript["Parse as script"]
    
    TryModule -->|"success"| CreateContext
    TryModule -->|"error"| ParseScript
    ParseModule --> CreateContext
    ParseScript --> CreateContext
    
    CreateContext["new Context(ast, transformers, isModule)"]
    CreateContext --> TransformLoop["Iterate through transformers"]
    TransformLoop --> CheckRename{"options.rename?"}
    
    CheckRename -->|"false"| Generate["escodegen.generate(ast)"]
    CheckRename -->|"true"| Regenerate["Generate intermediate code"]
    Regenerate --> Reparse["Re-parse with acorn"]
    Reparse --> RenameContext["new Context(ast, [Rename])"]
    RenameContext --> RenameTransform["Execute Rename transformer"]
    RenameTransform --> Generate
    
    Generate --> Return["Return deobfuscated code"]
```

**Sources:** [src/deobfuscator.ts:110-126](), [src/deobfuscator.ts:195-211]()

### Method Overview

| Method | Parameters | Return Type | Description |
|--------|-----------|-------------|-------------|
| `deobfuscateSource()` | `source: string`, `options?: Partial<DeobfuscateOptions>` | `Promise<string>` | Main entry point: parses source, transforms, generates code |
| `deobfuscateNode()` | `node: Program`, `options?: Partial<DeobfuscateOptions>` | `Promise<Program>` | Transforms a pre-parsed AST |
| `parse()` | `input: string`, `options: SAcornOptions`, `deobfOptions: DeobfuscateOptions` | `acorn.Node` | Internal: parses JavaScript with fallback logic |

**Sources:** [src/deobfuscator.ts:128-211]()

---

## Context and State Management

The `Context` class serves as a central state container that flows through all transformers. It holds the AST being transformed, scope information, and transformer-specific state accumulated during execution.

### Context Class Structure

```mermaid
classDiagram
    class Context {
        +Program ast
        +string source
        +ScopeManager scopeManager
        +number hash
        +boolean isModule
        +Transformer[] transformers
        +boolean removeGarbage
        +boolean enableLog
        +number shiftedArrays
        +StringArray[] stringArrays
        +DecoderFunction[] stringDecoders
        +DecoderReference[] stringDecoderReferences
        +Map~BlockId,ControlFlowStorage~ controlFlowStorageNodes
        +constructor(ast, transformers, isModule, source)
        +log(message, ...params)
        -buildTransformerList(list) Transformer[]
    }
    
    class StringArray {
        +string identifier
        +StringArrayType type
        +string[] strings
    }
    
    class DecoderFunction {
        +string identifier
        +string stringArrayIdentifier
        +DecoderFunctionType type
        +number offset
        +number indexArgument
        +number keyArgument
    }
    
    class ControlFlowStorage {
        +string identifier
        +string[] aliases
        +ControlFlowFunction[] functions
        +ControlFlowLiteral[] literals
    }
    
    Context --> StringArray
    Context --> DecoderFunction
    Context --> ControlFlowStorage
```

**Sources:** [src/context.ts:90-123]()

### State Categories

The `Context` maintains several categories of state that transformers read from and write to:

#### AST and Scope State
- `ast`: The `Program` node being transformed
- `scopeManager`: ESLint scope analyzer instance for variable binding information
- `isModule`: Whether the code is an ES module or script
- `source`: Optional original source code

**Sources:** [src/context.ts:91-92](), [src/context.ts:106-122]()

#### String Decoding State
Populated by the `StringDecoder` transformer and consumed by subsequent transformers:

- `stringArrays`: Array of identified string arrays/functions
- `stringDecoders`: Decoder function metadata (type, offsets, arguments)
- `stringDecoderReferences`: Aliases and wrappers for decoder functions
- `shiftedArrays`: Counter for array rotation operations

**Sources:** [src/context.ts:94-97](), [src/context.ts:25-88]()

#### Control Flow State
Populated by the `ControlFlow` transformer:

- `controlFlowStorageNodes`: Map of block IDs to control flow storage objects containing functions and literals used in switch cases

**Sources:** [src/context.ts:99](), [src/context.ts:64-77]()

#### Configuration State
- `transformers`: Array of transformer instances to execute
- `removeGarbage`: Whether to clean up artifacts
- `enableLog`: Logging control
- `hash`: Source hash for deterministic operations

**Sources:** [src/context.ts:101-107]()

### Transformer Registry

The `Context` constructor builds transformer instances from a configuration array using a factory pattern:

```mermaid
flowchart LR
    Config["[['Simplify', {}],<br/>['StringDecoder', {}],<br/>['ControlFlow', {}]]"]
    BuildList["buildTransformerList()"]
    
    Config --> BuildList
    
    BuildList --> Check{"Switch on<br/>name.toLowerCase()"}
    Check -->|"'simplify'"| CreateSimplify["new Simplify(options)"]
    Check -->|"'stringdecoder'"| CreateSD["new StringDecoder(options)"]
    Check -->|"'controlflow'"| CreateCF["new ControlFlow(options)"]
    Check -->|"'deadcode'"| CreateDC["new DeadCode(options)"]
    Check -->|"other names"| CreateOther["new {TransformerClass}(options)"]
    Check -->|"unknown"| Throw["throw TypeError"]
    
    CreateSimplify --> Array["Transformer[]"]
    CreateSD --> Array
    CreateCF --> Array
    CreateDC --> Array
    CreateOther --> Array
```

**Sources:** [src/context.ts:130-179]()

---

## Deobfuscation Pipeline

The deobfuscation process follows a carefully ordered multi-phase pipeline. Transformer execution order is critical because later transformers depend on the work of earlier ones.

### Default Pipeline Configuration

The default transformer pipeline defined in `deobfuscateNode()`:

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Initial Cleanup"]
        T1["Simplify"]
        T2["MemberExpressionCleaner"]
        T3["LiteralMap"]
        T4["DeadCode"]
        T5["Demangle"]
        
        T1 --> T2 --> T3 --> T4 --> T5
    end
    
    subgraph Phase2["Phase 2: String Decoding (CRITICAL)"]
        T6["StringDecoder"]
    end
    
    subgraph Phase3["Phase 3: Post-String Processing"]
        T7["Simplify"]
        T8["MemberExpressionCleaner"]
        T9["Desequence"]
        T10["ControlFlow"]
        T11["Desequence"]
        T12["MemberExpressionCleaner"]
        
        T7 --> T8 --> T9 --> T10 --> T11 --> T12
    end
    
    subgraph Phase4["Phase 4: Final Optimization"]
        T13["Simplify"]
        T14["DeadCode"]
        T15["Simplify"]
        T16["DeadCode"]
        
        T13 --> T14 --> T15 --> T16
    end
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
```

**Sources:** [src/deobfuscator.ts:134-156]()

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant D as Deobfuscator
    participant C as Context
    participant T1 as Transformer 1
    participant T2 as Transformer 2
    participant TN as Transformer N
    
    D->>+C: new Context(ast, transformers, isModule)
    C->>C: buildTransformerList()
    C->>C: eslintScope.analyze(ast)
    C-->>-D: context instance
    
    loop for each transformer in context.transformers
        D->>D: console.log('Running', t.name)
        D->>+T1: transform(context)
        T1->>T1: walk(context.ast, ...)
        T1->>C: read/modify context.ast
        T1->>C: write to state (e.g., stringArrays)
        T1-->>-D: Promise<void>
    end
    
    D->>+T2: transform(context)
    T2->>C: read state from previous transformers
    T2->>C: modify context.ast
    T2-->>-D: Promise<void>
    
    D->>+TN: transform(context)
    TN->>C: read/modify context.ast
    TN-->>-D: Promise<void>
    
    D->>D: escodegen.generate(context.ast)
```

**Sources:** [src/deobfuscator.ts:158-169]()

### Phase Rationale

| Phase | Purpose | Why This Order |
|-------|---------|----------------|
| Phase 1 | Initial cleanup | Simplifies expressions and removes dead code to prepare for string decoding |
| Phase 2 | String decoding | Must happen early as decoded strings enable further simplifications |
| Phase 3 | Control flow restoration | Requires decoded strings to understand control flow predicates |
| Phase 4 | Final optimization | Removes artifacts exposed by earlier transformations |

**Sources:** [src/deobfuscator.ts:134-156]()

### Optional Rename Phase

When `options.rename` is enabled, the pipeline includes an additional two-pass process:

```mermaid
flowchart TD
    AfterPhase4["After Phase 4 complete"]
    Generate1["escodegen.generate(context.ast)"]
    Reparse["acorn.parse(generated code)"]
    NewContext["new Context(ast, [['Rename', {}]])"]
    SetHash["context.hash = sourceHash(source)"]
    RenameTransform["Rename.transform(context)"]
    Generate2["escodegen.generate(context.ast)"]
    Return["Return final code"]
    
    AfterPhase4 --> Generate1
    Generate1 --> Reparse
    Reparse --> NewContext
    NewContext --> SetHash
    SetHash --> RenameTransform
    RenameTransform --> Generate2
    Generate2 --> Return
```

This two-pass approach is necessary because the `Rename` transformer requires a clean AST without obfuscation artifacts to generate meaningful variable names.

**Sources:** [src/deobfuscator.ts:171-190]()

---

## AST Processing Infrastructure

The deobfuscation system relies on three external libraries for AST processing: `acorn` for parsing, `eslint-scope` for scope analysis, and `escodegen` for code generation.

### Parsing with Acorn

```mermaid
graph LR
    Input["JavaScript<br/>source string"]
    
    subgraph Parsing["Parsing Options"]
        EcmaVersion["ecmaVersion: 'latest'"]
        SourceType["sourceType: 'module'|'script'|'both'"]
        Ranges["ranges: true<br/>(required for eslint-scope)"]
        Loose["loose: false<br/>(use acorn-loose if true)"]
    end
    
    subgraph Parsers
        Acorn["acorn.parse()"]
        AcornLoose["acornLoose.parse()"]
    end
    
    Output["Program<br/>AST node"]
    
    Input --> Parsing
    Parsing -->|"loose=false"| Acorn
    Parsing -->|"loose=true"| AcornLoose
    Acorn --> Output
    AcornLoose --> Output
```

**Key Configuration:**
- `ecmaVersion`: Default is `'latest'`, configurable via options
- `sourceType`: Supports `'both'` which tries module first, falls back to script
- `ranges: true`: Required for `eslint-scope` to function correctly
- `loose`: When true, uses `acorn-loose` for fault-tolerant parsing of malformed code

**Sources:** [src/deobfuscator.ts:101-126](), [pnpm-lock.yaml:11-22]()

### Scope Analysis with eslint-scope

The `Context` constructor initializes scope analysis immediately after receiving the AST:

```typescript
this.scopeManager = eslintScope.analyze(this.ast, {
  sourceType: isModule ? 'module' : 'script',
})
```

The `ScopeManager` provides:
- Variable binding information (which identifiers refer to which declarations)
- Scope hierarchy (global, function, block scopes)
- Reference tracking (where variables are read/written)

This information is critical for transformers like `LiteralMap`, `Rename`, and `DeadCode` that need to understand variable scope to safely perform transformations.

**Sources:** [src/context.ts:120-122](), [pnpm-lock.yaml:20-22]()

### Code Generation with escodegen

After all transformations complete, `escodegen` converts the modified AST back to JavaScript:

```typescript
source = escodegen.generate(ast, {
  sourceMapWithCode: true,
}).code
```

The `sourceMapWithCode: true` option generates both code and a source map, though only the code is used in the final output.

**Sources:** [src/deobfuscator.ts:206-208](), [pnpm-lock.yaml:8-10]()

### Infrastructure Dependencies Map

```mermaid
graph TB
    subgraph External["External Libraries"]
        acorn["acorn@8.7.0<br/>Standard parser"]
        acornLoose["acorn-loose@8.3.0<br/>Fault-tolerant parser"]
        acornWalk["acorn-walk@8.2.0<br/>Base AST traversal"]
        eslintScope["eslint-scope@7.1.1<br/>Scope analyzer"]
        escodegen["@javascript-obfuscator/escodegen@2.3.0<br/>Code generator"]
    end
    
    subgraph Internal["Internal Utilities"]
        walk["walk()<br/>src/util/walk.ts"]
        guards["Type guards<br/>src/util/guards.ts"]
        translator["Translator utilities<br/>src/util/translator.ts"]
    end
    
    subgraph Core["Core Components"]
        Deobfuscator["Deobfuscator"]
        Context["Context"]
        Transformers["Transformers"]
    end
    
    Deobfuscator -->|"uses"| acorn
    Deobfuscator -->|"uses"| acornLoose
    Deobfuscator -->|"uses"| escodegen
    Context -->|"uses"| eslintScope
    
    walk -->|"extends"| acornWalk
    Transformers -->|"uses"| walk
    Transformers -->|"uses"| guards
    Transformers -->|"uses"| translator
    
    Deobfuscator --> Context
    Context --> Transformers
```

**Sources:** [pnpm-lock.yaml:7-28](), [src/deobfuscator.ts:1-7](), [src/context.ts:1-10]()

---

## Source Hash for Determinism

The `Deobfuscator` includes a hash function to generate deterministic identifiers during the rename phase:

```typescript
function sourceHash(str: string) {
  let key = 0x94a3fa21
  let length = str.length
  while (length) key = (key * 33) ^ str.charCodeAt(--length)
  return key >>> 0
}
```

This hash is computed from the intermediate code before the rename phase and stored in `context.hash`, allowing the `Rename` transformer to generate consistent variable names across multiple runs on the same input.

**Sources:** [src/deobfuscator.ts:74-79](), [src/deobfuscator.ts:185]()

---

