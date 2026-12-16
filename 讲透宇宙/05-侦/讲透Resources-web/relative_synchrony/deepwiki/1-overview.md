<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hm.png](.github/hm.png)
- [README.md](README.md)
- [package.json](package.json)
- [src/deobfuscator.ts](src/deobfuscator.ts)

</details>



This document provides a high-level introduction to synchrony, explaining its purpose, architecture, and key capabilities. For specific installation and usage instructions, see [Getting Started](#2). For detailed information about individual system components, see [Core Architecture](#3) and [Transformer System](#4).

## What is Synchrony?

Synchrony is a JavaScript deobfuscator designed to reverse obfuscation applied by [javascript-obfuscator](https://github.com/javascript-obfuscator/javascript-obfuscator) and [obfuscator.io](https://obfuscator.io). The system performs AST-based transformations to restore obfuscated JavaScript code to a more readable form.

The project is published to NPM as the `deobfuscator` package and provides a CLI command named `synchrony`. It implements a multi-phase transformation pipeline that addresses common obfuscation patterns including string array encoding, control flow flattening, dead code injection, and identifier mangling.

**Key characteristics:**
- Multi-phase AST transformation pipeline
- Modular transformer architecture with 12+ specialized transformers
- Support for multiple obfuscation patterns (string arrays, control flow, expression complexity)
- Three usage modes: CLI, Web UI, and programmatic API
- Built on acorn parser, escodegen generator, and eslint-scope analyzer

Sources: [package.json:1-51](), [README.md:1-52](), [src/deobfuscator.ts:1-213]()

## Usage Modes

Synchrony provides three interfaces for deobfuscating JavaScript code:

| Mode | Entry Point | Use Case |
|------|-------------|----------|
| **CLI** | `synchrony` command | Command-line batch processing of files |
| **Web UI** | https://deobfuscate.relative.im | Browser-based deobfuscation without installation |
| **Programmatic API** | `Deobfuscator` class | Integration into other tools and scripts |

All three modes use the same underlying deobfuscation engine, ensuring consistent results across different usage patterns.

Sources: [package.json:6-8](), [README.md:17-34]()

## System Architecture

The following diagram shows how the main system components relate to each other, using the actual code entity names from the codebase:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI<br/>(dist/cli.js)"]
        WebUI["Web UI<br/>(deobfuscate.relative.im)"]
        API["Deobfuscator class<br/>(src/deobfuscator.ts)"]
    end
    
    subgraph "Core Engine"
        Deobfuscator["Deobfuscator<br/>deobfuscateSource()<br/>deobfuscateNode()"]
        Context["Context<br/>(src/context.ts)"]
    end
    
    subgraph "AST Processing"
        Acorn["acorn.parse()"]
        AcornLoose["acornLoose.parse()"]
        Escodegen["escodegen.generate()"]
        ESLintScope["eslint-scope<br/>ScopeManager"]
    end
    
    subgraph "Transformer Pipeline"
        Phase1["Phase 1: Initial Cleanup<br/>Simplify, MemberExpressionCleaner,<br/>LiteralMap, DeadCode, Demangle"]
        Phase2["Phase 2: String Decoding<br/>StringDecoder"]
        Phase3["Phase 3: Control Flow<br/>Simplify, Desequence,<br/>ControlFlow"]
        Phase4["Phase 4: Final Optimization<br/>Simplify, DeadCode"]
        PhaseRename["Optional: Rename Phase<br/>Rename"]
    end
    
    CLI --> Deobfuscator
    WebUI -.-> API
    API --> Deobfuscator
    
    Deobfuscator --> Acorn
    Deobfuscator --> AcornLoose
    Deobfuscator --> Context
    
    Context --> ESLintScope
    Context --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> PhaseRename
    
    PhaseRename --> Escodegen
    Phase4 --> Escodegen
    
    Escodegen --> Output["Deobfuscated Code"]
```

**Diagram: High-Level Architecture with Code Entities**

The `Deobfuscator` class orchestrates the entire deobfuscation process. It parses input code using `acorn` or `acorn-loose`, creates a `Context` object to manage state, applies a sequence of `Transformer` instances organized into four phases, and generates output code using `escodegen`.

Sources: [src/deobfuscator.ts:85-213](), [package.json:42-50]()

## Core Components

### Deobfuscator Class

The `Deobfuscator` class serves as the main orchestrator. It provides two public methods:

- `deobfuscateSource(source: string, options?: Partial<DeobfuscateOptions>): Promise<string>` - Deobfuscates a string of JavaScript code
- `deobfuscateNode(node: Program, options?: Partial<DeobfuscateOptions>): Promise<Program>` - Deobfuscates an existing AST

The class handles parsing with configurable options, transformer pipeline execution, and optional identifier renaming.

Sources: [src/deobfuscator.ts:85-213]()

### Context Object

The `Context` object is a state container passed through all transformers. It maintains:

- `ast: Program` - The Abstract Syntax Tree being transformed
- `scopeManager: ScopeManager` - Variable scope information from eslint-scope
- `transformers: Transformer[]` - The pipeline of transformers to execute
- `stringArrays`, `stringDecoders`, `stringDecoderReferences` - String decoding state
- `controlFlowStorageNodes` - Control flow transformation state
- Configuration flags: `removeGarbage`, `enableLog`, `hash`

This design allows transformers to share state and benefit from discoveries made by earlier transformers in the pipeline. For detailed information, see [Context and State Management](#3.2).

Sources: [src/deobfuscator.ts:158-169]()

### Transformer Base Class

All transformers extend an abstract `Transformer<TOptions>` class that defines:

```typescript
abstract class Transformer<TOptions extends TransformerOptions> {
  name: string
  options: TOptions
  abstract transform(context: Context): Promise<void>
}
```

This interface ensures consistency across all transformers. Each transformer receives the `Context` object and can read or modify the AST and state. For more details, see [Transformer Base Class](#4.1).

Sources: [src/deobfuscator.ts:4]()

## Deobfuscation Pipeline

The deobfuscation process follows a four-phase pipeline, with transformers applied in a specific order to maximize effectiveness:

```mermaid
graph LR
    Input["Obfuscated<br/>JavaScript"]
    
    P1["Phase 1:<br/>Initial Cleanup"]
    P2["Phase 2:<br/>String Decoding"]
    P3["Phase 3:<br/>Control Flow"]
    P4["Phase 4:<br/>Optimization"]
    
    Rename["Optional:<br/>Rename Phase"]
    
    Output["Deobfuscated<br/>JavaScript"]
    
    Input --> Parse["acorn.parse()"]
    Parse --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> CheckRename{"options.rename?"}
    CheckRename -->|Yes| Regenerate["escodegen.generate()"]
    Regenerate --> Reparse["acorn.parse()"]
    Reparse --> Rename
    Rename --> Generate["escodegen.generate()"]
    CheckRename -->|No| Generate
    Generate --> Output
```

**Diagram: Deobfuscation Pipeline Flow**

| Phase | Transformers | Purpose |
|-------|-------------|---------|
| **Phase 1** | Simplify, MemberExpressionCleaner, LiteralMap, DeadCode, Demangle | Initial cleanup and preparation |
| **Phase 2** | StringDecoder | Decode string arrays (critical phase) |
| **Phase 3** | Simplify, MemberExpressionCleaner, Desequence, ControlFlow | Control flow deflattening |
| **Phase 4** | Simplify, DeadCode (×2) | Final optimization passes |
| **Optional** | Rename | Generate readable identifier names |

The pipeline order is important because:
1. String decoding must occur before control flow analysis (strings are often used in control flow logic)
2. Control flow deflattening benefits from prior simplification
3. Multiple optimization passes allow each simplification to expose more dead code
4. Rename phase requires regenerating and re-parsing the AST to ensure correct scoping

Sources: [src/deobfuscator.ts:134-156](), [src/deobfuscator.ts:171-190]()

## Key Transformers

The system includes 12+ specialized transformers, with four accounting for the majority of deobfuscation work:

### StringDecoder (32.81% importance)

Handles string array obfuscation patterns including:
- Locating string arrays (often named variations of `_0x...`)
- Identifying decoder functions (Simple, Base64, RC4 encoding schemes)
- Resolving decoder function references and aliases
- Handling array rotation/shifting
- Replacing decoder function calls with decoded string literals

This is the most critical transformer for javascript-obfuscator output. See [StringDecoder Transformer](#4.2) for details.

### ControlFlow (16.15% importance)

Reverses control flow flattening by:
- Discovering Control Flow Storage Nodes (CFSN) - objects that store functions and literals by numeric keys
- Populating empty objects with their actual values
- Deflattening switch/while control flow structures
- Replacing proxy function references

See [ControlFlow Transformer](#4.3) for details.

### LiteralMap (15.62% importance)

Performs constant propagation and object literal demapping:
- Identifies object literals used as lookup tables
- Replaces member expressions with constant values
- Scope-aware literal inlining

See [LiteralMap Transformer](#4.5) for details.

### Simplify (14.46% importance)

Executes 10+ simplification passes including:
- Mathematical expression evaluation
- String concatenation
- Truthy/falsy reduction
- Conditional simplification
- IIFE (Immediately Invoked Function Expression) proxy inlining

See [Simplify Transformer](#4.4) for details.

### Supporting Transformers

Additional transformers handle specialized patterns:
- **DeadCode** - Removes unreachable code and unused variables
- **Desequence** - Expands sequence expressions into statements
- **Demangle** - Restructures proxy functions
- **MemberExpressionCleaner** - Converts computed properties to dot notation
- **Rename** - Generates readable identifier names
- **ArrayMap** - Demaps array literals
- **JSCCalculator, JSCControlFlow** - JSConfuser-specific patterns

See [Supporting Transformers](#4.6) for details on each.

Sources: [src/deobfuscator.ts:134-156]()

## AST Infrastructure

The system builds on standard JavaScript AST tools:

| Component | Package | Purpose |
|-----------|---------|---------|
| **Parser** | `acorn` / `acorn-loose` | Parse JavaScript into AST (loose mode for malformed code) |
| **Generator** | `escodegen` (custom fork) | Generate JavaScript from AST |
| **Scope Analyzer** | `eslint-scope` | Analyze variable scopes and bindings |
| **Walker** | `acorn-walk` (extended) | Traverse AST nodes with custom visitors |

Synchrony extends these with custom utilities:
- **walk()** - Enhanced AST traversal with error handling and ancestor tracking
- **Type guards** - 26+ type-safe node checkers (isLiteral, isExpression, etc.)
- **Helper functions** - immutate (deep copy), sp (node replacement), literal converters

For detailed information on these utilities, see [AST Processing Infrastructure](#3.4) and [Utility Modules](#5).

Sources: [package.json:42-50](), [src/deobfuscator.ts:1-7]()

## Configuration Options

The `DeobfuscateOptions` interface defines available configuration:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `ecmaVersion` | ecmaVersion | `'latest'` | ECMAScript version for parser |
| `sourceType` | `'both'` \| `'module'` \| `'script'` | `'both'` | Module system type (both = auto-detect) |
| `loose` | boolean | `false` | Use acorn-loose for fault-tolerant parsing |
| `rename` | boolean | `false` | Enable identifier renaming phase |
| `customTransformers` | TransformerArray | `[]` | Override default transformer pipeline |

When `sourceType` is set to `'both'`, the parser attempts module mode first, falling back to script mode if parsing fails.

For detailed configuration documentation, see [Configuration Options](#2.4).

Sources: [src/deobfuscator.ts:35-72](), [src/deobfuscator.ts:86-93]()

## Build and Distribution

The project uses a custom build system:

```mermaid
graph LR
    TS["TypeScript Source<br/>(src/**/*.ts)"]
    Build["scripts/build.js<br/>esbuild + tsc"]
    
    DistJS["dist/index.js<br/>(bundled code)"]
    DistCLI["dist/cli.js<br/>(CLI entry)"]
    DistTypes["dist/**/*.d.ts<br/>(type definitions)"]
    
    Package["package.json<br/>name: deobfuscator<br/>bin: synchrony"]
    
    NPM["NPM Registry"]
    Git["Git Repository"]
    
    TS --> Build
    Build --> DistJS
    Build --> DistCLI
    Build --> DistTypes
    
    DistJS --> Package
    DistCLI --> Package
    DistTypes --> Package
    
    Package --> NPM
    Package --> Git
```

**Diagram: Build and Distribution System**

The build script orchestrates:
- `esbuild` for fast bundling and minification
- `tsc` for TypeScript type declaration generation
- File copying for CLI entry point

Output is distributed through:
- **NPM**: `npm install deobfuscator`
- **Git**: `npm install relative/synchrony#master`

For build system details, see [Build System](#6.1).

Sources: [package.json:1-51](), [package.json:9-13]()

## Error Handling

Transformer errors are caught and reported with diagnostic information. When an error occurs during AST traversal, the system outputs:
- The problematic node
- The error message
- The transformer name
- Context information

Users should report errors by providing the complete terminal output and the obfuscated input file. See [Troubleshooting](#7) for common issues and solutions.

Sources: [README.md:36-51]()

## Version Compatibility

Synchrony is designed for modern versions of javascript-obfuscator. Artifacts from old versions may not deobfuscate correctly. The system automatically handles certain version-specific patterns through its transformer pipeline, but very old obfuscation techniques may require older versions of synchrony or alternative tools.

Sources: [README.md:9-12]()

---

