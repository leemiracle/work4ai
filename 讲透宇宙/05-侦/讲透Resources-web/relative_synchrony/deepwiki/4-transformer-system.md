<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · page 4 Transformer System · fetched 2026-11-16 -->

# Transformer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/deobfuscator.ts](src/deobfuscator.ts)

</details>



The Transformer System is the core transformation engine of synchrony, implementing a plugin-based architecture where individual transformers process and modify the Abstract Syntax Tree (AST) to reverse various obfuscation techniques. This document provides an overview of the transformer architecture, how transformers are instantiated, executed, and interact with shared state.

For detailed documentation of the abstract base class, see [Transformer Base Class](#4.1). For documentation of individual transformers, see sections [4.2](#4.2) through [4.6](#4.6).

## Architecture Overview

The transformer system is built on an abstract base class pattern where all transformers extend a common `Transformer` base class and implement a standard `transform` method interface. Transformers are instantiated through a factory pattern in the `Context` class and executed sequentially by the `Deobfuscator` orchestrator.

### Transformer Class Hierarchy

```mermaid
graph TB
    TransformerBase["Transformer&lt;TOptions&gt;<br/>(Abstract Base Class)"]
    
    StringDecoder["StringDecoder"]
    ControlFlow["ControlFlow"]
    Simplify["Simplify"]
    LiteralMap["LiteralMap"]
    DeadCode["DeadCode"]
    Desequence["Desequence"]
    Demangle["Demangle"]
    MemberExpressionCleaner["MemberExpressionCleaner"]
    ArrayMap["ArrayMap"]
    Rename["Rename"]
    JSCCalculator["JSCCalculator"]
    JSCControlFlow["JSCControlFlow"]
    
    TransformerBase --> StringDecoder
    TransformerBase --> ControlFlow
    TransformerBase --> Simplify
    TransformerBase --> LiteralMap
    TransformerBase --> DeadCode
    TransformerBase --> Desequence
    TransformerBase --> Demangle
    TransformerBase --> MemberExpressionCleaner
    TransformerBase --> ArrayMap
    TransformerBase --> Rename
    TransformerBase --> JSCCalculator
    TransformerBase --> JSCControlFlow
```

**Sources:** [src/context.ts:1-23](), [src/transformers/transformer.ts:4]()

### Transformer Categories

Transformers are grouped into functional categories based on their deobfuscation purpose:

| Category | Transformers | Purpose |
|----------|-------------|---------|
| **String Processing** | `StringDecoder`, `Demangle` | Decode obfuscated string arrays and normalize string functions |
| **Control Flow** | `ControlFlow`, `JSCControlFlow` | Reverse control flow flattening and restore program structure |
| **Expression Simplification** | `Simplify`, `JSCCalculator` | Evaluate constant expressions and simplify complex patterns |
| **Constant Propagation** | `LiteralMap`, `ArrayMap` | Replace constant references with literal values |
| **Code Cleanup** | `DeadCode`, `Desequence`, `MemberExpressionCleaner` | Remove artifacts and normalize syntax |
| **Identifier Processing** | `Rename` | Generate readable variable names |

**Sources:** [src/context.ts:12-23]()

## Transformer Instantiation and Registration

Transformers are instantiated through a factory pattern implemented in the `Context.buildTransformerList` method. This method maps transformer names (case-insensitive strings) to concrete transformer instances.

### Factory Pattern Implementation

```mermaid
graph LR
    Input["Transformer Array<br/>['StringDecoder', {}]<br/>['Simplify', {}]<br/>['ControlFlow', {}]"]
    Factory["Context.buildTransformerList()<br/>Factory Method"]
    
    StringDecoderClass["new StringDecoder(opt)"]
    SimplifyClass["new Simplify(opt)"]
    ControlFlowClass["new ControlFlow(opt)"]
    
    Output["Transformer Instances<br/>Array"]
    
    Input --> Factory
    Factory --> StringDecoderClass
    Factory --> SimplifyClass
    Factory --> ControlFlowClass
    StringDecoderClass --> Output
    SimplifyClass --> Output
    ControlFlowClass --> Output
```

The factory method performs case-insensitive string matching and instantiates the appropriate transformer class with the provided options:

| Transformer Name (case-insensitive) | Instantiated Class | Location |
|-------------------------------------|-------------------|----------|
| `controlflow` | `ControlFlow` | [src/context.ts:136-138]() |
| `desequence` | `Desequence` | [src/context.ts:139-141]() |
| `literalmap` | `LiteralMap` | [src/context.ts:142-144]() |
| `memberexpressioncleaner` | `MemberExpressionCleaner` | [src/context.ts:145-147]() |
| `simplify` | `Simplify` | [src/context.ts:148-150]() |
| `stringdecoder` | `StringDecoder` | [src/context.ts:151-153]() |
| `deadcode` | `DeadCode` | [src/context.ts:154-156]() |
| `demangle` | `Demangle` | [src/context.ts:157-159]() |
| `arraymap` | `ArrayMap` | [src/context.ts:160-162]() |
| `rename` | `Rename` | [src/context.ts:163-165]() |
| `jsc-calculator` | `JSCCalculator` | [src/context.ts:166-168]() |
| `jsc-controlflow` | `JSCControlFlow` | [src/context.ts:169-171]() |

Invalid transformer names throw a `TypeError` with the message "Transformer "{name}" is invalid, it does not exist".

**Sources:** [src/context.ts:130-179]()

## Transformer Execution Flow

Transformers are executed sequentially by the `Deobfuscator` class, which passes the shared `Context` object to each transformer's `transform` method. The execution follows a single-pass architecture where each transformer runs to completion before the next begins.

### Execution Pipeline

```mermaid
sequenceDiagram
    participant Deobfuscator
    participant Context
    participant Transformer1
    participant Transformer2
    participant TransformerN
    participant AST
    
    Deobfuscator->>Context: new Context(ast, transformers, isModule)
    Context->>Context: buildTransformerList()
    Context-->>Deobfuscator: context instance
    
    loop For each transformer in context.transformers
        Deobfuscator->>Deobfuscator: console.log('Running', t.name)
        Deobfuscator->>Transformer1: await t.transform(context)
        Transformer1->>AST: Read and modify nodes
        Transformer1->>Context: Read/write state
        Transformer1-->>Deobfuscator: Promise<void>
        
        Deobfuscator->>Transformer2: await t.transform(context)
        Transformer2->>AST: Read and modify nodes
        Transformer2->>Context: Read/write state
        Transformer2-->>Deobfuscator: Promise<void>
        
        Deobfuscator->>TransformerN: await t.transform(context)
        TransformerN->>AST: Read and modify nodes
        TransformerN->>Context: Read/write state
        TransformerN-->>Deobfuscator: Promise<void>
    end
    
    Deobfuscator->>Context: context.ast
```

The execution loop is implemented at [src/deobfuscator.ts:166-169]():

```
for (const t of context.transformers) {
  console.log('Running', t.name, 'transformer')
  await t.transform(context)
}
```

**Sources:** [src/deobfuscator.ts:128-193](), [src/context.ts:109-123]()

## Interaction with Context

Transformers interact with the `Context` object to access the AST, read/write shared state, and coordinate with other transformers. The `Context` serves as a shared state container that flows through the entire pipeline.

### Context State Access Patterns

```mermaid
graph TB
    subgraph "Context Object"
        AST["context.ast<br/>(Program node)"]
        ScopeManager["context.scopeManager<br/>(eslint-scope)"]
        StringState["String Decoding State<br/>stringArrays<br/>stringDecoders<br/>stringDecoderReferences<br/>shiftedArrays"]
        CFState["Control Flow State<br/>controlFlowStorageNodes<br/>Map&lt;BlockId, ControlFlowStorage&gt;"]
        Config["Configuration<br/>removeGarbage<br/>enableLog<br/>hash"]
    end
    
    StringDecoder["StringDecoder<br/>transformer"]
    ControlFlow["ControlFlow<br/>transformer"]
    Simplify["Simplify<br/>transformer"]
    OtherTransformers["Other<br/>transformers"]
    
    StringDecoder -->|"Writes"| StringState
    StringDecoder -->|"Reads/Modifies"| AST
    StringDecoder -->|"Reads"| ScopeManager
    
    ControlFlow -->|"Writes"| CFState
    ControlFlow -->|"Reads/Modifies"| AST
    ControlFlow -->|"Reads"| ScopeManager
    
    Simplify -->|"Reads/Modifies"| AST
    Simplify -->|"Reads"| ScopeManager
    Simplify -->|"Reads"| StringState
    
    OtherTransformers -->|"Reads"| StringState
    OtherTransformers -->|"Reads"| CFState
    OtherTransformers -->|"Reads/Modifies"| AST
    OtherTransformers -->|"Reads"| ScopeManager
```

### State Fields by Transformer

| Context Field | Type | Written By | Read By | Purpose |
|--------------|------|------------|---------|---------|
| `ast` | `Program` | All transformers | All transformers | The AST being transformed |
| `scopeManager` | `ScopeManager` | Context constructor | All transformers | Variable scope information |
| `stringArrays` | `StringArray[]` | `StringDecoder` | Post-decoding transformers | Identified string collections |
| `stringDecoders` | `DecoderFunction[]` | `StringDecoder` | Post-decoding transformers | Decoder function metadata |
| `stringDecoderReferences` | `DecoderReference[]` | `StringDecoder` | Post-decoding transformers | Aliases to decoder functions |
| `shiftedArrays` | `number` | `StringDecoder` | Logging/debugging | Counter for array shifting operations |
| `controlFlowStorageNodes` | `Map<BlockId, ControlFlowStorage>` | `ControlFlow` | `ControlFlow` | Storage objects populated by control flow |
| `removeGarbage` | `boolean` | Context constructor | Cleanup transformers | Enable/disable artifact removal |
| `enableLog` | `boolean` | Context constructor | All transformers | Logging control |
| `hash` | `number` | Deobfuscator | `Rename` | Source hash for deterministic naming |

**Sources:** [src/context.ts:90-108](), [src/deobfuscator.ts:158-164]()

## Default Transformer Pipeline

The `Deobfuscator` class defines a default transformer pipeline that executes transformers in a carefully orchestrated order. This pipeline is used when no custom transformers are specified.

### Pipeline Phases

The default pipeline consists of four distinct phases:

```mermaid
graph TD
    Start["Input AST"]
    
    subgraph "Phase 1: Initial Cleanup"
        P1_Simplify["Simplify"]
        P1_MEC["MemberExpressionCleaner"]
        P1_LiteralMap["LiteralMap"]
        P1_DeadCode["DeadCode"]
        P1_Demangle["Demangle"]
    end
    
    subgraph "Phase 2: String Decoding"
        StringDecoder["StringDecoder<br/>(Critical Phase)"]
    end
    
    subgraph "Phase 3: Post-String Processing"
        P3_Simplify["Simplify"]
        P3_MEC1["MemberExpressionCleaner"]
        P3_Desequence1["Desequence"]
        ControlFlow["ControlFlow"]
        P3_Desequence2["Desequence"]
        P3_MEC2["MemberExpressionCleaner"]
    end
    
    subgraph "Phase 4: Final Optimization"
        P4_Simplify1["Simplify"]
        P4_DeadCode1["DeadCode"]
        P4_Simplify2["Simplify"]
        P4_DeadCode2["DeadCode"]
    end
    
    Start --> P1_Simplify
    P1_Simplify --> P1_MEC
    P1_MEC --> P1_LiteralMap
    P1_LiteralMap --> P1_DeadCode
    P1_DeadCode --> P1_Demangle
    
    P1_Demangle --> StringDecoder
    
    StringDecoder --> P3_Simplify
    P3_Simplify --> P3_MEC1
    P3_MEC1 --> P3_Desequence1
    P3_Desequence1 --> ControlFlow
    ControlFlow --> P3_Desequence2
    P3_Desequence2 --> P3_MEC2
    
    P3_MEC2 --> P4_Simplify1
    P4_Simplify1 --> P4_DeadCode1
    P4_DeadCode1 --> P4_Simplify2
    P4_Simplify2 --> P4_DeadCode2
    
    P4_DeadCode2 --> End["Output AST"]
```

The pipeline definition is located at [src/deobfuscator.ts:134-156]():

**Phase 1** (lines 135-139): Initial cleanup to prepare for string decoding
- `Simplify`: Evaluate constant expressions
- `MemberExpressionCleaner`: Normalize property access
- `LiteralMap`: Propagate constants
- `DeadCode`: Remove unreachable code
- `Demangle`: Normalize proxy functions

**Phase 2** (line 141): String decoding (critical phase)
- `StringDecoder`: Decode string arrays and replace string calls

**Phase 3** (lines 143-149): Post-string processing and control flow restoration
- `Simplify`: Re-simplify with decoded strings
- `MemberExpressionCleaner`: Clean up property access
- `Desequence`: Expand sequence expressions
- `ControlFlow`: Deflatten control flow
- `Desequence`: Expand sequences again
- `MemberExpressionCleaner`: Final property normalization

**Phase 4** (lines 152-155): Final optimization passes
- `Simplify` + `DeadCode` (repeated twice): Iterative refinement loop

**Sources:** [src/deobfuscator.ts:134-156]()

## Custom Transformer Configuration

Users can override the default pipeline by specifying custom transformers through the `customTransformers` option. This allows for specialized deobfuscation workflows or selective transformer application.

### Custom Transformer Array Format

Custom transformers are specified as an array of tuples, where each tuple contains:
1. Transformer name (string, case-insensitive)
2. Transformer options (partial object)

Example structure:
```typescript
customTransformers: [
  ['StringDecoder', {}],
  ['Simplify', {}],
  ['ControlFlow', {}]
]
```

The `Deobfuscator` checks whether custom transformers are provided at [src/deobfuscator.ts:160-162]():

```
options.customTransformers.length > 0
  ? options.customTransformers
  : defaultTransformers
```

**Sources:** [src/deobfuscator.ts:33-54](), [src/deobfuscator.ts:158-164]()

## Optional Rename Phase

The transformer system supports an optional two-pass architecture where a `Rename` transformer executes in a separate phase after the main pipeline. This requires regenerating and re-parsing the AST.

### Rename Phase Execution Flow

```mermaid
sequenceDiagram
    participant Deobfuscator
    participant MainPipeline
    participant Escodegen
    participant AcornParser
    participant RenamePhase
    
    Deobfuscator->>MainPipeline: Execute default pipeline
    MainPipeline-->>Deobfuscator: Transformed AST
    
    alt options.rename === true
        Deobfuscator->>Escodegen: generate(context.ast)
        Escodegen-->>Deobfuscator: Intermediate source code
        
        Deobfuscator->>Deobfuscator: sourceHash(source)
        
        Deobfuscator->>AcornParser: parse(source)
        AcornParser-->>Deobfuscator: Fresh AST
        
        Deobfuscator->>Deobfuscator: new Context(ast, [['Rename', {}]])
        Deobfuscator->>Deobfuscator: context.hash = sourceHash
        
        Deobfuscator->>RenamePhase: Rename.transform(context)
        RenamePhase-->>Deobfuscator: Renamed AST
    end
    
    Deobfuscator->>Escodegen: generate(context.ast)
    Escodegen-->>Deobfuscator: Final deobfuscated code
```

The rename phase implementation is at [src/deobfuscator.ts:171-190]():

1. Generate intermediate code from transformed AST (lines 172-174)
2. Re-parse the generated code into a fresh AST (lines 175-179)
3. Create new Context with only the `Rename` transformer (lines 180-184)
4. Set deterministic hash for consistent naming (line 185)
5. Execute `Rename` transformer (lines 186-189)

This two-pass architecture ensures that the `Rename` transformer operates on normalized, deobfuscated code where scope analysis is reliable.

**Sources:** [src/deobfuscator.ts:171-190](), [src/deobfuscator.ts:74-79]()

## Transformer Coordination

Transformers coordinate through the shared `Context` object, with some transformers producing state that others consume. This creates implicit dependencies between transformers.

### State Producer-Consumer Relationships

| Producer Transformer | State Written | Consumer Transformers | Usage |
|---------------------|---------------|----------------------|--------|
| `StringDecoder` | `stringArrays`, `stringDecoders`, `stringDecoderReferences` | All subsequent transformers | Reference string decoding results |
| `ControlFlow` | `controlFlowStorageNodes` | `ControlFlow` (internal) | Track control flow storage objects |
| Context constructor | `scopeManager` | All transformers | Scope-aware transformations |
| Context constructor | `hash` | `Rename` | Deterministic variable naming |

This coordination pattern allows transformers to be modular (each focuses on one transformation type) while remaining collaborative (each can leverage discoveries from previous transformers).

**Sources:** [src/context.ts:90-108](), [src/deobfuscator.ts:158-190]()

---

