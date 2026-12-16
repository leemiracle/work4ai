# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hm.png](.github/hm.png)
- [README.md](README.md)
- [package.json](package.json)
- [src/cli.js](src/cli.js)
- [src/declarations/acorn-loose.d.ts](src/declarations/acorn-loose.d.ts)
- [src/transformers/rename.ts](src/transformers/rename.ts)
- [src/util/words.ts](src/util/words.ts)

</details>



This page provides an introduction to installing and using the synchrony deobfuscator. It covers the basic steps needed to deobfuscate JavaScript files using either the command-line interface or the programmatic API. For detailed information about the core deobfuscation pipeline and transformer architecture, see [Core Architecture](#3).

**Child Pages:**
- [Installation](#2.1) - Detailed installation methods via NPM, Yarn, pnpm, or Git
- [CLI Usage](#2.2) - Complete CLI command reference and options
- [Programmatic API](#2.3) - Using the `Deobfuscator` class in code
- [Configuration Options](#2.4) - All available configuration parameters

## Quick Start

The fastest way to get started with synchrony:

```bash
# Install globally
npm install --global deobfuscator

# Deobfuscate a file
synchrony deobfuscate obfuscated.js

# Output appears in obfuscated.cleaned.js
```

The deobfuscator will automatically detect and reverse common obfuscation patterns from javascript-obfuscator and obfuscator.io, including string array decoding, control flow flattening, and expression simplification.

Sources: [README.md:19-34]()

## Installation Overview

The synchrony deobfuscator is distributed as an NPM package under the name `deobfuscator`. When installed, it provides a global command `synchrony` that serves as the primary CLI interface.

```mermaid
graph LR
    NPM["NPM Registry<br/>package: deobfuscator"]
    Git["GitHub Repository<br/>relative/synchrony"]
    
    NPM --> Install1["npm install --global deobfuscator"]
    Git --> Install2["npm install --global relative/synchrony#master"]
    
    Install1 --> Binary["Binary Command<br/>synchrony"]
    Install2 --> Binary
    
    Binary --> DistCLI["dist/cli.js<br/>CLI Entry Point"]
    Binary --> DistIndex["dist/index.js<br/>Deobfuscator Class"]
```

**Installation Methods**

| Method | Command | Use Case |
|--------|---------|----------|
| NPM | `npm install --global deobfuscator` | Stable releases |
| Yarn | `yarn global add deobfuscator` | Stable releases |
| pnpm | `pnpm install --global deobfuscator` | Stable releases |
| Git | `npm install --global relative/synchrony#master` | Latest development version |

The package exports both a CLI interface ([src/cli.js:1-95]()) and a programmatic API ([dist/index.js]()) that can be imported into Node.js applications. See [Installation](#2.1) for detailed setup instructions.

Sources: [package.json:1-51](), [README.md:19-24]()

## Usage Patterns

Synchrony provides two primary interfaces for deobfuscation: a command-line interface for quick file processing and a programmatic API for integration into build pipelines or custom tooling.

```mermaid
graph TB
    User["User"]
    
    subgraph "CLI Interface"
        CLI["synchrony command<br/>src/cli.js"]
        Yargs["yargs<br/>Argument Parser"]
        FileSystem["fs.readFile()<br/>fs.writeFile()"]
    end
    
    subgraph "Programmatic API"
        API["require('deobfuscator')<br/>or<br/>import { Deobfuscator }"]
        DeobClass["Deobfuscator class<br/>dist/index.js"]
    end
    
    subgraph "Core Engine"
        DeobMethod["deobfuscateSource()<br/>method"]
        Parser["acorn / acorn-loose<br/>AST Parser"]
        Transformers["Transformer Pipeline<br/>StringDecoder, ControlFlow, etc."]
        Generator["escodegen<br/>Code Generator"]
    end
    
    User --> CLI
    User --> API
    
    CLI --> Yargs
    Yargs --> FileSystem
    FileSystem --> DeobMethod
    
    API --> DeobClass
    DeobClass --> DeobMethod
    
    DeobMethod --> Parser
    Parser --> Transformers
    Transformers --> Generator
    Generator --> Output["Deobfuscated Code"]
```

**CLI Usage Example**

The CLI accepts a file path and optional configuration flags:

```bash
# Basic deobfuscation
synchrony deobfuscate obfuscated.js

# With options
synchrony deobfuscate obfuscated.js --rename --output cleaned.js

# With custom ECMA version
synchrony deobfuscate obfuscated.js --ecma-version 2015

# Enable loose parsing for malformed code
synchrony deobfuscate obfuscated.js --loose
```

The CLI implementation ([src/cli.js:10-94]()) uses `yargs` for argument parsing and handles file I/O automatically. See [CLI Usage](#2.2) for complete command reference.

**Programmatic API Example**

The API provides direct access to the `Deobfuscator` class:

```javascript
const { Deobfuscator } = require('deobfuscator');

const deobfuscator = new Deobfuscator();
const source = fs.readFileSync('obfuscated.js', 'utf8');

deobfuscator.deobfuscateSource(source, {
  rename: true,
  ecmaVersion: 'latest',
  loose: false
}).then(cleanedSource => {
  fs.writeFileSync('cleaned.js', cleanedSource, 'utf8');
});
```

The `Deobfuscator` class provides the `deobfuscateSource()` method that accepts source code and options, returning a Promise that resolves to the deobfuscated code. See [Programmatic API](#2.3) for detailed usage patterns.

Sources: [src/cli.js:1-95](), [README.md:19-34]()

## Configuration Options

Both the CLI and programmatic API accept the same configuration options to control the deobfuscation process:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `rename` | boolean | `false` | Enable automatic identifier renaming with readable names |
| `ecmaVersion` | string/number | `'latest'` | ECMAScript version for AST parser (see acorn docs) |
| `loose` | boolean | `false` | Enable fault-tolerant parsing for malformed code |
| `sourceType` | string | `'both'` | Parse as 'script', 'module', or try 'both' |
| `output` | string | `undefined` | Output file path (CLI only) |

**CLI Option Syntax**

```bash
# Long form
synchrony deobfuscate file.js --rename --loose --ecma-version 2020

# Short form aliases
synchrony deobfuscate file.js --es 2015 -l -o output.js

# Config file
synchrony deobfuscate file.js --config ./deobfuscate.config.js
```

**Rename Option**

The `rename` option enables the Rename transformer ([src/transformers/rename.ts:33-112]()) which generates deterministic, readable variable names using a Mersenne Twister PRNG seeded with the source code hash. Variable names are generated from a word list ([src/util/words.ts:2-1968]()) and prefixed by type:

- `funcRandomWord` - Function names
- `argRandomWord` - Function parameters  
- `varRandomWord` - Variables

**Loose Parsing**

When `loose: true`, the deobfuscator uses `acorn-loose` instead of standard `acorn`. This allows processing of syntactically invalid JavaScript that may result from aggressive obfuscation or incomplete deobfuscation.

**Source Type**

The `sourceType` option controls how the parser interprets the code:

- `'script'` - Parse as a script (no imports/exports)
- `'module'` - Parse as an ES module (allows imports/exports)
- `'both'` - Try module first, fallback to script if parsing fails

See [Configuration Options](#2.4) for detailed documentation of all options including custom transformer configuration.

Sources: [src/cli.js:19-51](), [src/transformers/rename.ts:1-112]()

## Execution Flow

The following diagram shows the high-level flow from user input to deobfuscated output, including the key code entities involved:

```mermaid
flowchart TD
    Input["Input:<br/>Obfuscated JS File"]
    
    CLI["CLI Entry<br/>src/cli.js<br/>yargs command handler"]
    API["API Entry<br/>new Deobfuscator()"]
    
    ReadFile["fs.readFile()<br/>Read source code"]
    
    DeobfuscateSource["deobfuscateSource(source, opts)<br/>Main method"]
    
    ParseStep["Parse Step<br/>acorn.parse() or<br/>acorn-loose.parse()"]
    
    CreateContext["Create Context<br/>new Context(ast, options)<br/>Initialize scopeManager"]
    
    TransformPipeline["Transform Pipeline<br/>Execute each transformer:<br/>- StringDecoder<br/>- ControlFlow<br/>- Simplify<br/>- LiteralMap<br/>- etc."]
    
    OptionalRename{"rename option?"}
    
    RenameStep["Rename Transform<br/>- Generate code<br/>- Re-parse AST<br/>- Rename variables<br/>with readable names"]
    
    GenerateCode["Generate Code<br/>escodegen.generate(ast)"]
    
    WriteFile["fs.writeFile()<br/>or return Promise"]
    
    Output["Output:<br/>Deobfuscated JS"]
    
    Input --> CLI
    Input --> API
    
    CLI --> ReadFile
    ReadFile --> DeobfuscateSource
    API --> DeobfuscateSource
    
    DeobfuscateSource --> ParseStep
    ParseStep --> CreateContext
    CreateContext --> TransformPipeline
    
    TransformPipeline --> OptionalRename
    
    OptionalRename -->|Yes| RenameStep
    OptionalRename -->|No| GenerateCode
    
    RenameStep --> GenerateCode
    GenerateCode --> WriteFile
    WriteFile --> Output
```

**Key Components**

- **CLI Handler** ([src/cli.js:52-93]()): Handles argument parsing, file I/O, and invokes `deobfuscateSource()`
- **Deobfuscator Class**: Main orchestrator that manages the deobfuscation pipeline
- **deobfuscateSource() Method**: Core method that accepts source code and options, returns Promise of deobfuscated code
- **Context Object**: Shared state container holding the AST, scope manager, and transformer metadata (see [Context and State Management](#3.2))
- **Transformer Pipeline**: Sequential execution of transformers that modify the AST (see [Deobfuscation Pipeline](#3.3))
- **escodegen Generator**: Converts the transformed AST back to JavaScript source code

For detailed information about the multi-phase transformation pipeline and how transformers collaborate, see [Deobfuscation Pipeline](#3.3). For information about individual transformers and their capabilities, see [Transformer System](#4).

Sources: [src/cli.js:1-95](), [package.json:1-51]()

## Error Handling

If deobfuscation fails or produces unexpected results, the following troubleshooting steps apply:

**Transformer Errors**

When a transformer encounters an error, synchrony outputs detailed diagnostic information:

```
Caught an error while attempting to run AST visitor!
node = Node {...}
err = ...
```

This output includes the AST node that caused the error and the exception details. When reporting issues, include the complete terminal output (not screenshots or partial output) along with the obfuscated source file. See [Error Messages](#7.1) for common error patterns.

**Version Compatibility**

Artifacts from old versions of javascript-obfuscator may not deobfuscate correctly. If deobfuscation fails, try:
1. Previous versions of synchrony
2. Alternative deobfuscators
3. Manual analysis

The deobfuscator is primarily tested against current versions of javascript-obfuscator and obfuscator.io. See [Compatibility Issues](#7.2) for known limitations.

**Parse Errors**

If the source code fails to parse, enable loose mode:

```bash
synchrony deobfuscate file.js --loose
```

This uses `acorn-loose` ([src/declarations/acorn-loose.d.ts:1-5]()) which can parse malformed JavaScript that may result from incomplete deobfuscation or aggressive obfuscation patterns.

Sources: [README.md:36-51](), [src/cli.js:40-45]()

## Next Steps

After completing basic setup:

1. **Explore CLI Options** - See [CLI Usage](#2.2) for complete command reference including config files and all flags
2. **Integrate into Build Process** - See [Programmatic API](#2.3) for examples of using the `Deobfuscator` class in scripts
3. **Understand Transformers** - See [Transformer System](#4) to learn about the deobfuscation techniques applied
4. **Advanced Configuration** - See [Configuration Options](#2.4) for custom transformer pipelines and advanced options

Sources: [README.md:1-52](), [package.json:1-51]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hm.png](.github/hm.png)
- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This page documents the installation of synchrony, the JavaScript deobfuscator package. It covers installation methods via NPM registry and Git repository, package structure, and verification steps. For information about using the installed package via command line, see [CLI Usage](#2.2). For programmatic integration, see [Programmatic API](#2.3).

## Installation Methods

The `deobfuscator` package can be installed through multiple package managers or directly from the Git repository. All installation methods provide both the `synchrony` CLI command and the programmatic API through the `deobfuscator` package name.

### Installation via NPM Registry

The package is published to the NPM registry as `deobfuscator` and should be installed globally to make the `synchrony` command available system-wide.

**NPM:**
```shell
npm install --global deobfuscator
```

**Yarn:**
```shell
yarn global add deobfuscator
```

**PNPM:**
```shell
pnpm install --global deobfuscator
```

### Installation from Git Repository

For development versions or unreleased features, install directly from the GitHub repository:

**NPM:**
```shell
npm install --global relative/synchrony#master
```

**Yarn:**
```shell
yarn global add relative/synchrony#master
```

**PNPM:**
```shell
pnpm install --global relative/synchrony#master
```

This method installs from the `master` branch of `github.com/relative/synchrony`. The package will be built from source during installation.

**Sources:** [package.json:1-51](), [README.md:19-24]()

## Package Structure

The following diagram shows the structure of the installed package and its entry points:

**Diagram: Installed Package Structure**

```mermaid
graph TB
    subgraph "NPM Package: deobfuscator"
        PackageJSON["package.json<br/>name: deobfuscator<br/>version: 2.4.5"]
        
        subgraph "Distribution Files (dist/)"
            IndexJS["dist/index.js<br/>Main entry point<br/>Programmatic API"]
            CLIJS["dist/cli.js<br/>CLI entry point<br/>Command handler"]
            TypeDefs["dist/**/*.d.ts<br/>TypeScript declarations"]
        end
        
        subgraph "Node Modules"
            Acorn["acorn<br/>JavaScript parser"]
            Escodegen["@javascript-obfuscator/escodegen<br/>Code generator"]
            ESLintScope["eslint-scope<br/>Scope analyzer"]
            Yargs["yargs<br/>CLI argument parser"]
            OtherDeps["Other dependencies"]
        end
    end
    
    subgraph "System Installation"
        GlobalBin["Global bin directory<br/>/usr/local/bin/synchrony"]
        NodeModules["Global node_modules<br/>deobfuscator/"]
    end
    
    PackageJSON --> IndexJS
    PackageJSON --> CLIJS
    PackageJSON --> TypeDefs
    
    IndexJS --> Acorn
    IndexJS --> Escodegen
    IndexJS --> ESLintScope
    CLIJS --> Yargs
    CLIJS --> IndexJS
    
    CLIJS -.->|symlinked as| GlobalBin
    PackageJSON -.->|installed to| NodeModules
```

**Sources:** [package.json:1-51]()

## Entry Points and Package Metadata

The package provides two primary entry points configured in `package.json`:

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `name` | `deobfuscator` | NPM package name for programmatic imports |
| `main` | `dist/index.js` | Entry point for `require('deobfuscator')` or `import` statements |
| `bin.synchrony` | `dist/cli.js` | Entry point for the `synchrony` CLI command |
| `version` | `2.4.5` | Current package version |

### CLI Entry Point

The `bin` field in [package.json:6-8]() defines the `synchrony` command, which maps to [dist/cli.js](). When installed globally, package managers create a symlink in the global bin directory that points to this file.

### Programmatic Entry Point

The `main` field in [package.json:5]() specifies [dist/index.js]() as the entry point for programmatic usage. This file exports the `Deobfuscator` class and related utilities.

**Sources:** [package.json:2-8]()

## Runtime Dependencies

The package requires the following runtime dependencies, which are automatically installed:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `acorn` | 8.7.0 | JavaScript parser for standard ECMAScript code |
| `acorn-loose` | 8.3.0 | Fault-tolerant parser for malformed JavaScript |
| `acorn-walk` | 8.2.0 | AST traversal utilities |
| `@javascript-obfuscator/escodegen` | 2.3.0 | Code generator for producing JavaScript from AST |
| `eslint-scope` | 7.1.1 | Variable scope analysis |
| `mersenne-twister` | 1.1.0 | PRNG for deterministic identifier renaming |
| `yargs` | 17.3.1 | CLI argument parsing |

**Sources:** [package.json:42-50]()

## Installation Verification

After installation, verify the package is correctly installed:

**Diagram: Installation Verification Flow**

```mermaid
flowchart LR
    Install["Run installation command"] --> CheckCLI["Check CLI availability"]
    CheckCLI --> RunVersion["synchrony --version"]
    RunVersion --> VerifyOutput["Verify version output<br/>Expected: 2.4.5"]
    
    Install --> CheckModule["Check module availability"]
    CheckModule --> NodeResolve["node -e 'require.resolve(\"deobfuscator\")'"]
    NodeResolve --> VerifyPath["Verify module path<br/>in node_modules"]
```

### Verify CLI Installation

```shell
# Check if the synchrony command is available
synchrony --version

# Expected output: Version number (e.g., 2.4.5)
```

### Verify Programmatic API

```shell
# Verify the module can be resolved
node -e "console.log(require.resolve('deobfuscator'))"

# Expected output: Path to dist/index.js in global node_modules
```

### Test Basic Functionality

```shell
# Create a simple test file
echo "console.log('test');" > test.js

# Run deobfuscation
synchrony deobfuscate test.js

# Verify output file exists
ls test.cleaned.js
```

**Sources:** [README.md:29-34](), [package.json:5-8]()

## Alternative: Web Interface

For users who prefer not to install the package locally, a web-based version is available at `https://deobfuscate.relative.im`. This interface provides the same deobfuscation capabilities without requiring local installation.

**Sources:** [README.md:17]()

## Installation Locations

The following diagram shows where files are installed based on the installation method:

**Diagram: File Installation Locations**

```mermaid
graph TB
    subgraph "Global Installation"
        GlobalNodeModules["Global node_modules/<br/>deobfuscator/"]
        GlobalBin["Global bin/<br/>synchrony symlink"]
        
        GlobalNodeModules --> DistIndex["dist/index.js"]
        GlobalNodeModules --> DistCLI["dist/cli.js"]
        GlobalNodeModules --> DistTypes["dist/**/*.d.ts"]
        GlobalNodeModules --> PackageJSON["package.json"]
        GlobalNodeModules --> Dependencies["node_modules/<br/>dependencies/"]
        
        GlobalBin -.->|points to| DistCLI
    end
    
    subgraph "Typical Global Paths"
        UnixPath["/usr/local/lib/node_modules/<br/>(Linux/macOS)"]
        WindowsPath["%APPDATA%/npm/node_modules/<br/>(Windows)"]
    end
    
    GlobalNodeModules -.->|usually at| UnixPath
    GlobalNodeModules -.->|usually at| WindowsPath
```

The exact global installation path depends on the package manager and operating system:

| Package Manager | Typical Global Path |
|----------------|---------------------|
| npm (Unix) | `/usr/local/lib/node_modules/deobfuscator/` |
| npm (Windows) | `%APPDATA%\npm\node_modules\deobfuscator\` |
| yarn | `~/.config/yarn/global/node_modules/deobfuscator/` |
| pnpm | `~/.local/share/pnpm/global/5/node_modules/deobfuscator/` |

**Sources:** [package.json:1-51]()

## Next Steps

After successful installation:
- For CLI usage instructions, see [CLI Usage](#2.2)
- For programmatic integration, see [Programmatic API](#2.3)
- For configuration options, see [Configuration Options](#2.4)

**Sources:** [README.md:1-52](), [package.json:1-51]()

---

# Page: CLI Usage

# CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hm.png](.github/hm.png)
- [README.md](README.md)
- [src/cli.js](src/cli.js)
- [src/declarations/acorn-loose.d.ts](src/declarations/acorn-loose.d.ts)
- [src/transformers/rename.ts](src/transformers/rename.ts)
- [src/util/words.ts](src/util/words.ts)

</details>



This document describes the command-line interface (CLI) for synchrony, including all available commands, options, and usage patterns. The CLI provides a straightforward way to deobfuscate JavaScript files from the terminal without writing any code.

For programmatic usage of the deobfuscator from Node.js applications, see [Programmatic API](#2.3). For detailed information about configuration options and their effects, see [Configuration Options](#2.4).

## Command Structure

The synchrony CLI is invoked using the `synchrony` command, which is registered as a global binary when the package is installed. The primary command is `deobfuscate`, though it can be omitted as it is the default command.

**Basic Syntax:**
```bash
synchrony deobfuscate <file> [options]
# or simply
synchrony <file> [options]
```

Sources: [src/cli.js:7-11]()

### CLI Command Flow

```mermaid
flowchart TD
    Start["User invokes 'synchrony <file>'"] --> Parse["yargs parses command line<br/>[src/cli.js:7-51]"]
    Parse --> Validate["Validate file path<br/>[src/cli.js:53-55]"]
    Validate -->|Error| ErrorStat["Log error: 'Failed to stat'<br/>[src/cli.js:55]"]
    Validate -->|Success| Read["Read file contents<br/>[src/cli.js:56-57]"]
    Read -->|Error| ErrorRead["Log error: 'Failed to read file'<br/>[src/cli.js:57]"]
    Read -->|Success| LoadConfig{"Config file<br/>specified?<br/>[src/cli.js:67]"}
    LoadConfig -->|Yes| CheckConfig["Check config file exists<br/>[src/cli.js:69]"]
    CheckConfig -->|Missing| ErrorConfig["Exit with error<br/>[src/cli.js:70-75]"]
    CheckConfig -->|Exists| MergeConfig["Merge config into options<br/>[src/cli.js:77-78]"]
    LoadConfig -->|No| CreateDeob["Create Deobfuscator instance<br/>[src/cli.js:58]"]
    MergeConfig --> CreateDeob
    CreateDeob --> Deobfuscate["Call deobfuscateSource<br/>[src/cli.js:82]"]
    Deobfuscate --> DetermineOutput["Determine output filename<br/>[src/cli.js:84-86]"]
    DetermineOutput --> Write["Write deobfuscated code<br/>[src/cli.js:87-89]"]
    Write -->|Error| ErrorWrite["Log error: 'Failed to write file'<br/>[src/cli.js:88]"]
    Write -->|Success| Done["Complete"]
    ErrorStat --> Done
    ErrorRead --> Done
    ErrorConfig --> Done
    ErrorWrite --> Done
```

Sources: [src/cli.js:52-93]()

## Required Arguments

### `<file>`

The path to the JavaScript file to deobfuscate. This is the only required argument.

**Type:** `string`  
**Position:** First positional argument  
**Description:** File to deobfuscate (include extension)

**Example:**
```bash
synchrony ./obfuscated.js
synchrony /path/to/script.js
```

The file path is resolved to an absolute path using Node.js `path.resolve()`, so both relative and absolute paths are supported.

Sources: [src/cli.js:15-18](), [src/cli.js:53]()

## Optional Flags

### `--rename`

Automatically rename variables, functions, and parameters to human-readable names using a deterministic random word generator.

**Type:** `boolean`  
**Default:** `false`  
**Aliases:** None

When enabled, the rename transformer generates readable variable names using a Mersenne Twister PRNG seeded with the source code hash, ensuring consistent results across runs. Names follow patterns like `funcAbilityAble`, `argAcceptAccident`, and `varActionActive`.

**Example:**
```bash
synchrony obfuscated.js --rename
```

Sources: [src/cli.js:19-23](), [src/transformers/rename.ts:58-112](), [src/util/words.ts:1957-1968]()

### `--ecma-version`, `--esversion`, `--es`

Specifies the ECMAScript version for the AST parser (acorn). This controls which JavaScript syntax features are recognized during parsing.

**Type:** `string`  
**Default:** `'latest'`  
**Aliases:** `--esversion`, `--es`

**Valid Values:**
- `'latest'` - Latest supported ECMAScript version
- `3`, `5`, `6`, `7`, `8`, `9`, `10`, `11`, `12`, `13`, `14`, `15` - Specific ECMAScript versions
- `2015`, `2016`, `2017`, `2018`, `2019`, `2020`, `2021`, `2022`, `2023`, `2024` - Year-based versions

**Example:**
```bash
synchrony obfuscated.js --ecma-version 2020
synchrony obfuscated.js --es 11
```

This option is passed directly to the acorn parser configuration. See the acorn documentation for complete details on version-specific parsing behavior.

Sources: [src/cli.js:24-29]()

### `--config`, `-c`

Path to a custom JavaScript configuration file that exports deobfuscation options.

**Type:** `string`  
**Default:** None  
**Aliases:** `-c`

The configuration file should be a CommonJS module that exports an object with deobfuscation options. These options are merged with command-line options, with the configuration file taking precedence.

**Example:**
```bash
synchrony obfuscated.js --config ./deobfuscate.config.js
synchrony obfuscated.js -c custom-config.js
```

**Configuration File Structure:**
```javascript
// deobfuscate.config.js
module.exports = {
  rename: true,
  ecmaVersion: 2020,
  loose: false,
  sourceType: 'module'
}
```

If the configuration file does not exist on disk, the CLI will exit with error code 1 and print an error message.

Sources: [src/cli.js:30-34](), [src/cli.js:67-79]()

### `--output`, `-o`

Specifies the output file path for the deobfuscated code.

**Type:** `string`  
**Default:** `<input-filename>.cleaned<ext>`  
**Aliases:** `-o`

**Example:**
```bash
synchrony obfuscated.js --output deobfuscated.js
synchrony obfuscated.js -o clean.js
```

If not specified, the output filename is generated by inserting `.cleaned` before the file extension. For example:
- `obfuscated.js` → `obfuscated.cleaned.js`
- `script.min.js` → `script.min.cleaned.js`

Sources: [src/cli.js:35-39](), [src/cli.js:83-86]()

### `--loose`, `-l`

Enables loose (fault-tolerant) parsing mode using acorn-loose instead of standard acorn.

**Type:** `boolean`  
**Default:** `false`  
**Aliases:** `-l`

Loose parsing attempts to parse malformed or syntactically invalid JavaScript by making assumptions about intended structure. This is useful when dealing with heavily obfuscated code that may contain syntax edge cases or when the obfuscator has introduced parsing ambiguities.

**Example:**
```bash
synchrony obfuscated.js --loose
synchrony obfuscated.js -l
```

Sources: [src/cli.js:40-45]()

### `--sourceType`, `--type`

Specifies the source type for parsing the JavaScript file.

**Type:** `string`  
**Default:** `'both'`  
**Aliases:** `--type`

**Valid Values:**

| Value | Description |
|-------|-------------|
| `'script'` | Parse as a script (traditional JavaScript) |
| `'module'` | Parse as an ES6 module (with import/export) |
| `'both'` | Attempt both, using whichever succeeds |

**Example:**
```bash
synchrony obfuscated.js --sourceType module
synchrony obfuscated.js --type script
```

The `'both'` option (default) tries parsing as a module first, then falls back to script mode if that fails. This provides maximum compatibility with different code structures.

Sources: [src/cli.js:46-51]()

## CLI Options Summary Table

| Option | Aliases | Type | Default | Description |
|--------|---------|------|---------|-------------|
| `<file>` | - | `string` | *required* | Path to file to deobfuscate |
| `--rename` | - | `boolean` | `false` | Rename symbols to readable names |
| `--ecma-version` | `--esversion`, `--es` | `string` | `'latest'` | ECMAScript version for parser |
| `--config` | `-c` | `string` | - | Path to configuration file |
| `--output` | `-o` | `string` | `<name>.cleaned<ext>` | Output file path |
| `--loose` | `-l` | `boolean` | `false` | Enable loose parsing mode |
| `--sourceType` | `--type` | `string` | `'both'` | Source type: script, module, or both |

Sources: [src/cli.js:13-51]()

## Usage Examples

### Basic Deobfuscation

Deobfuscate a file with default settings:

```bash
synchrony obfuscated.js
```

Output: `obfuscated.cleaned.js`

### With Variable Renaming

Deobfuscate and rename variables to readable names:

```bash
synchrony obfuscated.js --rename
```

### Custom Output Location

Specify where to write the output:

```bash
synchrony obfuscated.js --output ./clean/deobfuscated.js
```

### Using Configuration File

Use a configuration file for complex setups:

```bash
synchrony obfuscated.js --config deobfuscate.config.js
```

### Modern JavaScript (ES2020+)

Deobfuscate code using modern JavaScript features:

```bash
synchrony obfuscated.js --ecma-version 2022
```

### ES6 Module

Deobfuscate an ES6 module with imports/exports:

```bash
synchrony obfuscated.js --sourceType module
```

### Loose Parsing for Malformed Code

Handle edge cases with loose parsing:

```bash
synchrony obfuscated.js --loose
```

### Combined Options

Combine multiple options for a complete workflow:

```bash
synchrony obfuscated.js \
  --rename \
  --output cleaned.js \
  --ecma-version 2020 \
  --sourceType module
```

Sources: [README.md:19-34](), [src/cli.js:52-93]()

## Option Processing Flow

```mermaid
flowchart TD
    CLI["Command line invocation"] --> YargsInit["yargs initialization<br/>[src/cli.js:7-8]"]
    YargsInit --> CmdDef["Define 'deobfuscate' command<br/>[src/cli.js:10-51]"]
    CmdDef --> ParseArgs["Parse arguments<br/>[src/cli.js:52]"]
    
    ParseArgs --> BuildOpts["Build options object<br/>[src/cli.js:59-65]"]
    
    BuildOpts --> rename["opts.rename = args.rename"]
    BuildOpts --> ecma["opts.ecmaVersion = args.ecmaVersion"]
    BuildOpts --> output["opts.output = args.output"]
    BuildOpts --> loose["opts.loose = args.loose"]
    BuildOpts --> sourceType["opts.sourceType = args.sourceType"]
    
    rename --> ConfigCheck{"args.config<br/>specified?"}
    ecma --> ConfigCheck
    output --> ConfigCheck
    loose --> ConfigCheck
    sourceType --> ConfigCheck
    
    ConfigCheck -->|No| PassToDeob["Pass options to<br/>deobfuscateSource()<br/>[src/cli.js:82]"]
    ConfigCheck -->|Yes| LoadCfg["Load config file<br/>[src/cli.js:77]"]
    LoadCfg --> Merge["Object.assign(opts, config)<br/>[src/cli.js:77]"]
    Merge --> PassToDeob
    
    PassToDeob --> Deobfuscator["Deobfuscator.deobfuscateSource()"]
```

Sources: [src/cli.js:52-82]()

## Output Behavior

The CLI writes deobfuscated code to a file rather than stdout, making it easy to process multiple files and preserve the original obfuscated code.

### Default Output Naming

When `--output` is not specified, the output filename follows this pattern:

```
<basename>.cleaned<extension>
```

**Examples:**

| Input File | Output File |
|------------|-------------|
| `obfuscated.js` | `obfuscated.cleaned.js` |
| `script.min.js` | `script.min.cleaned.js` |
| `/path/to/code.js` | `/path/to/code.cleaned.js` |

The output file is created in the same directory as the input file unless an absolute path is provided with `--output`.

### Output File Creation Process

```mermaid
flowchart LR
    Deobfuscate["Deobfuscation complete"] --> CheckOutput{"--output<br/>specified?"}
    CheckOutput -->|Yes| UseOutput["Use specified path<br/>[src/cli.js:84]"]
    CheckOutput -->|No| GenName["Generate name:<br/>base + '.cleaned' + ext<br/>[src/cli.js:86]"]
    UseOutput --> Write["fs.writeFile()<br/>[src/cli.js:87]"]
    GenName --> Write
    Write -->|Success| Done["File written"]
    Write -->|Error| LogError["Log 'Failed to write file'<br/>[src/cli.js:88]"]
```

Sources: [src/cli.js:83-89]()

## Error Handling

The CLI implements error handling at multiple stages of the deobfuscation process.

### Error Types

| Error Type | When It Occurs | Message Pattern | Exit Code |
|------------|----------------|-----------------|-----------|
| File stat error | File doesn't exist or isn't accessible | `Failed to stat <code>` | 0 (continues) |
| File read error | Cannot read file contents | `Failed to read file <code>` | 0 (continues) |
| Config file missing | `--config` path doesn't exist | `Configuration file "<path>" does not exist on disk` | 1 |
| File write error | Cannot write output file | `Failed to write file <code>` | 0 (continues) |
| Transformer error | Error during deobfuscation | Varies by transformer | Varies |

Note: Most errors don't call `process.exit()` explicitly, allowing the process to terminate naturally. The config file error is an exception, explicitly exiting with code 1.

### Transformer Error Output

When transformers encounter errors during AST processing, error information is displayed as described in the README:

```
Caught an error while attempting to run AST visitor!
node = Node {...}
err = ...
```

Users experiencing transformer errors should provide the complete terminal output and the obfuscated file when reporting issues.

Sources: [src/cli.js:54-89](), [README.md:36-47]()

## Integration with Deobfuscator Class

The CLI serves as a thin wrapper around the `Deobfuscator` class, mapping command-line options to the programmatic API.

### CLI to API Mapping

```mermaid
flowchart LR
    subgraph CLI["CLI Layer [src/cli.js]"]
        Args["Command line arguments"]
        Yargs["yargs parser"]
    end
    
    subgraph Mapping["Options Mapping"]
        CLIOpts["CLI Options Object"]
    end
    
    subgraph API["Deobfuscator API"]
        Constructor["new Deobfuscator()"]
        Method["deobfuscateSource(source, opts)"]
    end
    
    Args --> Yargs
    Yargs --> CLIOpts
    CLIOpts --> Constructor
    Constructor --> Method
    Method --> Result["Deobfuscated code string"]
```

The CLI performs these steps:

1. Parse command-line arguments using yargs [src/cli.js:7-51]()
2. Create a `Deobfuscator` instance [src/cli.js:58]()
3. Build options object from parsed arguments [src/cli.js:59-65]()
4. Merge configuration file if specified [src/cli.js:67-79]()
5. Call `deobfuscateSource(source, options)` [src/cli.js:82]()
6. Write result to file [src/cli.js:87-89]()

All transformation logic resides in the `Deobfuscator` class and its transformers. The CLI only handles I/O operations and option parsing.

Sources: [src/cli.js:52-93]()

## Binary Registration

The `synchrony` command is registered as a global binary through the `package.json` configuration:

```json
{
  "bin": {
    "synchrony": "./dist/cli.js"
  }
}
```

When the package is installed globally or linked, npm/yarn/pnpm create a symlink from the `synchrony` command to `dist/cli.js`. The shebang line at the top of the CLI file ensures it executes with Node.js:

```javascript
#!/usr/bin/env node
```

Sources: [src/cli.js:1](), [package.json]() (referenced in diagrams)

---

# Page: Programmatic API

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/deobfuscator.ts](src/deobfuscator.ts)

</details>



This page documents the programmatic API for integrating the deobfuscator into JavaScript/TypeScript applications. The primary interface is the `Deobfuscator` class, which provides methods for deobfuscating JavaScript source code or AST nodes.

For command-line usage, see [CLI Usage](#2.2). For detailed configuration options, see [Configuration Options](#2.4).

## Overview

The programmatic API allows developers to:
- Deobfuscate JavaScript source strings
- Deobfuscate pre-parsed AST nodes
- Configure the deobfuscation pipeline
- Access intermediate AST representations
- Integrate deobfuscation into build tools or automation workflows

The package exports the `Deobfuscator` class as its main entry point, as defined in [package.json:5](). The class provides two primary methods: `deobfuscateSource()` for string-based input and `deobfuscateNode()` for AST-based input.

Sources: [src/deobfuscator.ts:1-213](), [package.json:1-51]()

## Deobfuscator Class Interface

```mermaid
classDiagram
    class Deobfuscator {
        +defaultOptions: DeobfuscateOptions
        +deobfuscateSource(source: string, options?: Partial~DeobfuscateOptions~): Promise~string~
        +deobfuscateNode(node: Program, options?: Partial~DeobfuscateOptions~): Promise~Program~
        -buildOptions(options: Partial~DeobfuscateOptions~): DeobfuscateOptions
        -buildAcornOptions(options: DeobfuscateOptions): SAcornOptions
        -parse(input: string, options: SAcornOptions, deobfOptions: DeobfuscateOptions): Node
    }
    
    class DeobfuscateOptions {
        +ecmaVersion: ecmaVersion
        +transformChainExpressions: boolean
        +customTransformers: TransformerArray
        +rename: boolean
        +sourceType: 'both' | 'module' | 'script'
        +loose: boolean
    }
    
    class Context {
        +ast: Program
        +transformers: Transformer[]
        +scopeManager: ScopeManager
        +stringArrays: StringArray[]
        +stringDecoders: DecoderFunction[]
        +controlFlowStorageNodes: Map
        +hash: number
    }
    
    class Transformer {
        <<abstract>>
        +name: string
        +transform(context: Context): Promise~void~
    }
    
    Deobfuscator ..> DeobfuscateOptions : uses
    Deobfuscator ..> Context : creates
    Context o-- Transformer : contains
```

Sources: [src/deobfuscator.ts:35-72](), [src/deobfuscator.ts:85-212](), [src/context.ts:1-50]()

## Import and Instantiation

The package is named `deobfuscator` as defined in [package.json:2](). The main entry point exports the `Deobfuscator` class at [dist/index.js]() as specified in [package.json:5]().

**TypeScript/ES6 Import Pattern:**
The `Deobfuscator` class should be imported as a named export. An instance must be created before calling deobfuscation methods.

**JavaScript CommonJS Import Pattern:**
The package can also be imported using `require()` syntax for Node.js environments.

The class is instantiated without constructor parameters. All configuration is passed to individual method calls through the `options` parameter.

Sources: [src/deobfuscator.ts:85-93](), [package.json:2-5]()

## Public Methods

### deobfuscateSource Method

```mermaid
flowchart TD
    Start["deobfuscateSource(source, options)"] --> BuildOpts["buildOptions():<br/>Merge with defaultOptions"]
    BuildOpts --> BuildAcorn["buildAcornOptions():<br/>Create acorn parser config"]
    BuildAcorn --> Parse["parse():<br/>Convert source to AST<br/>Try 'module' then 'script' if 'both'"]
    Parse --> DeobNode["deobfuscateNode():<br/>Apply transformer pipeline"]
    DeobNode --> Generate["escodegen.generate():<br/>Convert AST back to source"]
    Generate --> Return["Return deobfuscated source string"]
    
    style Start fill:#e1f5ff
    style Return fill:#e1f5ff
```

The `deobfuscateSource()` method at [src/deobfuscator.ts:195-211]() is the primary entry point for deobfuscating JavaScript source code provided as a string. It performs the following steps:

1. **Options Building** [src/deobfuscator.ts:199](): Merges provided options with `defaultOptions` using the `buildOptions()` helper
2. **Parser Configuration** [src/deobfuscator.ts:200](): Creates acorn parser options with `buildAcornOptions()`, ensuring `ranges: true` for eslint-scope compatibility
3. **Parsing** [src/deobfuscator.ts:201](): Parses the source string into an AST using the `parse()` method, which handles the `sourceType` resolution
4. **Transformation** [src/deobfuscator.ts:204](): Delegates to `deobfuscateNode()` to apply the transformer pipeline
5. **Code Generation** [src/deobfuscator.ts:206-208](): Uses `escodegen.generate()` to convert the transformed AST back to source code with source map generation enabled

**Parameters:**
- `source: string` - The obfuscated JavaScript source code
- `_options?: Partial<DeobfuscateOptions>` - Optional configuration overrides

**Returns:**
- `Promise<string>` - The deobfuscated JavaScript source code

Sources: [src/deobfuscator.ts:195-211]()

### deobfuscateNode Method

```mermaid
flowchart TD
    Start["deobfuscateNode(node, options)"] --> BuildOpts["buildOptions():<br/>Merge options"]
    BuildOpts --> CheckCustom{"customTransformers<br/>provided?"}
    
    CheckCustom -->|Yes| UseCustom["Use customTransformers"]
    CheckCustom -->|No| UseDefault["Use defaultTransformers:<br/>16-step pipeline"]
    
    UseCustom --> CreateContext["new Context():<br/>Create context with transformers"]
    UseDefault --> CreateContext
    
    CreateContext --> LoopTransformers["For each transformer in context.transformers"]
    LoopTransformers --> LogRun["console.log 'Running {name} transformer'"]
    LogRun --> Transform["await t.transform(context)"]
    Transform --> NextTransformer{"More<br/>transformers?"}
    NextTransformer -->|Yes| LoopTransformers
    NextTransformer -->|No| CheckRename{"options.rename<br/>enabled?"}
    
    CheckRename -->|Yes| GenIntermediate["escodegen.generate():<br/>Generate intermediate code"]
    GenIntermediate --> Reparse["parse():<br/>Re-parse AST"]
    Reparse --> CreateRenameCtx["new Context() with<br/>Rename transformer only"]
    CreateRenameCtx --> CalcHash["sourceHash():<br/>Set context.hash for PRNG seed"]
    CalcHash --> RunRename["await Rename.transform()"]
    RunRename --> ReturnAst
    
    CheckRename -->|No| ReturnAst["Return context.ast"]
    
    style Start fill:#e1f5ff
    style ReturnAst fill:#e1f5ff
```

The `deobfuscateNode()` method at [src/deobfuscator.ts:128-193]() operates on pre-parsed AST nodes, providing more control for advanced use cases. This method is also called internally by `deobfuscateSource()`.

**Core Transformation Pipeline** [src/deobfuscator.ts:134-156]():
The default transformer array defines a 16-step pipeline:
1. Phase 1 - Initial Cleanup: Simplify, MemberExpressionCleaner, LiteralMap, DeadCode, Demangle
2. Phase 2 - String Decoding: StringDecoder (critical transformation)
3. Phase 3 - Post-String Cleanup: Simplify, MemberExpressionCleaner, Desequence, ControlFlow, Desequence, MemberExpressionCleaner
4. Phase 4 - Final Optimization: Simplify, DeadCode, Simplify, DeadCode

**Context Creation** [src/deobfuscator.ts:158-164]():
Creates a `Context` object that holds the AST and transformer instances, with `isModule` determined by the `sourceType` option.

**Transformer Execution Loop** [src/deobfuscator.ts:166-169]():
Iterates through each transformer, logging its name and awaiting its `transform()` method. Each transformer receives the shared context and can modify the AST or populate metadata.

**Optional Rename Pass** [src/deobfuscator.ts:171-190]():
If `options.rename` is enabled:
- Generates intermediate code with `escodegen.generate()`
- Re-parses the code to get a clean AST
- Creates a new context with only the `Rename` transformer
- Calculates a hash of the source using `sourceHash()` [src/deobfuscator.ts:74-79]() to seed the PRNG for deterministic renaming
- Runs the Rename transformer

**Parameters:**
- `node: Program` - An acorn AST Program node
- `_options?: Partial<DeobfuscateOptions>` - Optional configuration overrides

**Returns:**
- `Promise<Program>` - The transformed AST Program node

Sources: [src/deobfuscator.ts:128-193](), [src/deobfuscator.ts:74-79]()

## Configuration Options

The `DeobfuscateOptions` interface at [src/deobfuscator.ts:35-72]() defines all available configuration parameters:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `ecmaVersion` | `ecmaVersion` | `'latest'` | ECMA version for acorn parser (3, 5, 6-13, 2015-2022, or 'latest') |
| `transformChainExpressions` | `boolean` | `true` | Deprecated - was used for Prettier compatibility |
| `customTransformers` | `TransformerArray` | `[]` | Custom transformer pipeline (replaces default if provided) |
| `rename` | `boolean` | `false` | Enable identifier renaming for improved readability |
| `sourceType` | `'both' \| 'module' \| 'script'` | `'both'` | Module type - 'both' tries 'module' first, falls back to 'script' |
| `loose` | `boolean` | `false` | Enable loose parsing mode using acorn-loose for malformed code |

**Default Options** [src/deobfuscator.ts:86-93]():
The `defaultOptions` property contains the base configuration that is merged with user-provided options.

**ecmaVersion Type** [src/deobfuscator.ts:12-31]():
A union type supporting acorn's ECMA version values, including both numeric (3, 5, 6-13) and year-based (2015-2022) formats.

**TransformerArray Type** [src/deobfuscator.ts:33]():
Defined as `[string, Partial<TransformerOptions>][]`, this represents an array of transformer specifications where each element is a tuple of transformer name and options object.

Sources: [src/deobfuscator.ts:35-72](), [src/deobfuscator.ts:12-33](), [src/deobfuscator.ts:86-93]()

## Source Type Resolution

```mermaid
flowchart LR
    Start["sourceType option"] --> CheckBoth{"sourceType === 'both'?"}
    
    CheckBoth -->|No| ParseDirect["Parse with specified type<br/>(module or script)"]
    ParseDirect --> Done["Return parsed AST"]
    
    CheckBoth -->|Yes| TryModule["Try: parse as 'module'"]
    TryModule --> ModuleSuccess{"Parse<br/>successful?"}
    
    ModuleSuccess -->|Yes| SetModule["Set sourceType = 'module'"]
    SetModule --> Done
    
    ModuleSuccess -->|No| Catch["Catch parse error"]
    Catch --> TryScript["Fallback: parse as 'script'"]
    TryScript --> SetScript["Set sourceType = 'script'"]
    SetScript --> Done
```

The `parse()` method at [src/deobfuscator.ts:110-126]() implements intelligent source type resolution:

**Loose Parsing Mode** [src/deobfuscator.ts:115]():
Selects between `acorn` and `acorn-loose` parsers based on the `loose` option. The loose parser tolerates syntax errors, useful for partially corrupted obfuscated code.

**'both' Source Type Handling** [src/deobfuscator.ts:116-125]():
When `sourceType` is set to `'both'`:
1. First attempts parsing as `'module'` [src/deobfuscator.ts:119-121]()
2. If parsing fails, catches the error and retries as `'script'` [src/deobfuscator.ts:122-125]()
3. Updates the `sourceType` in both `options` and `deobfOptions` to reflect the successful parse type

This automatic detection handles code that may use ES6 import/export syntax or traditional script-style code without requiring the user to know in advance.

**Range Information** [src/deobfuscator.ts:101-107]():
The `buildAcornOptions()` method ensures `ranges: true` is set, which is critical for eslint-scope to function correctly. The comment at [src/deobfuscator.ts:105]() emphasizes this requirement.

Sources: [src/deobfuscator.ts:110-126](), [src/deobfuscator.ts:101-108]()

## Transformer Pipeline Customization

```mermaid
flowchart TD
    Input["User provides options"] --> CheckCustom{"customTransformers<br/>specified?"}
    
    CheckCustom -->|No| LoadDefault["Load defaultTransformers<br/>16-step pipeline"]
    LoadDefault --> BuildDefault["Build transformers:<br/>Simplify, MemberExpressionCleaner,<br/>LiteralMap, DeadCode, Demangle,<br/>StringDecoder, Simplify,<br/>MemberExpressionCleaner, Desequence,<br/>ControlFlow, Desequence,<br/>MemberExpressionCleaner, Simplify,<br/>DeadCode, Simplify, DeadCode"]
    BuildDefault --> CreateContext
    
    CheckCustom -->|Yes| LoadCustom["Load customTransformers<br/>from options"]
    LoadCustom --> BuildCustom["Build user-specified<br/>transformer instances"]
    BuildCustom --> CreateContext["new Context(ast, transformers, isModule)"]
    
    CreateContext --> Execute["Execute pipeline:<br/>for (t of context.transformers)<br/>await t.transform(context)"]
```

**Custom Transformer Specification** [src/deobfuscator.ts:54]():
The `customTransformers` option accepts a `TransformerArray`, which is a list of tuples containing transformer names and their configuration options.

**Default Pipeline** [src/deobfuscator.ts:134-156]():
When no custom transformers are provided, the default 16-step pipeline is used. This pipeline is carefully ordered to maximize deobfuscation effectiveness:
- Early `Simplify` and cleanup passes prepare the AST
- `StringDecoder` in the middle resolves obfuscated strings (critical)
- `ControlFlow` after string decoding deflattens control structures
- Multiple `Simplify`/`DeadCode` passes at the end refine the output

**Pipeline Selection Logic** [src/deobfuscator.ts:158-164]():
The Context constructor receives either `options.customTransformers` or `defaultTransformers` depending on whether custom transformers were provided (checked by `options.customTransformers.length > 0`).

**Transformer Instantiation**:
The Context class is responsible for instantiating transformer instances from the transformer array specifications. For details on transformer construction, see [Context and State Management](#3.2) and [Transformer Base Class](#4.1).

Sources: [src/deobfuscator.ts:134-164](), [src/deobfuscator.ts:33]()

## Usage Patterns

### String Deobfuscation Pattern

The typical workflow for deobfuscating a JavaScript string involves:

1. **Create Deobfuscator Instance**: Instantiate the `Deobfuscator` class
2. **Call deobfuscateSource**: Pass the obfuscated source string and optional configuration
3. **Await Result**: The method returns a Promise resolving to the deobfuscated code
4. **Handle Output**: Process or write the deobfuscated source

This pattern is demonstrated by the CLI implementation at [src/cli.js]() which creates a `Deobfuscator` instance and calls `deobfuscateSource()`.

Sources: [src/deobfuscator.ts:195-211]()

### AST Node Deobfuscation Pattern

For advanced use cases requiring AST manipulation:

1. **Parse Source Manually**: Use acorn to parse JavaScript into an AST
2. **Create Deobfuscator Instance**: Instantiate the `Deobfuscator` class
3. **Call deobfuscateNode**: Pass the Program node and optional configuration
4. **Await Transformed AST**: The method returns the transformed Program node
5. **Generate or Process**: Use escodegen or other tools to process the AST

This pattern provides access to the intermediate AST representation, useful for:
- Build tool integration requiring AST manipulation
- Custom post-processing transformations
- Analyzing the deobfuscation results programmatically
- Integrating with other AST-based tools

**AST Requirements**:
- The node must be a `Program` type (root of an AST)
- The AST must be compatible with acorn/ESTree format
- For proper scope analysis, the AST should include range information

Sources: [src/deobfuscator.ts:128-193]()

### Configuration Pattern

Configuration can be provided per-call or stored for reuse:

**Inline Configuration**:
Options can be passed directly to `deobfuscateSource()` or `deobfuscateNode()` as the second parameter. The options object is typed as `Partial<DeobfuscateOptions>`, allowing any subset of configuration properties.

**Option Merging** [src/deobfuscator.ts:95-99]():
The `buildOptions()` method merges user-provided options with `defaultOptions` using spread syntax, ensuring all required properties have values.

**Common Configuration Scenarios**:

| Scenario | Configuration |
|----------|--------------|
| Modern JavaScript | `{ ecmaVersion: 'latest', sourceType: 'module' }` |
| Legacy Code | `{ ecmaVersion: 5, sourceType: 'script' }` |
| Readable Output | `{ rename: true }` |
| Malformed Input | `{ loose: true }` |
| Custom Pipeline | `{ customTransformers: [['Simplify', {}], ['DeadCode', {}]] }` |

Sources: [src/deobfuscator.ts:86-99]()

## Error Handling

The `Deobfuscator` class does not catch exceptions internally. Parsing errors, transformer errors, and code generation errors will propagate to the caller.

**Common Error Sources**:
- **Parse Errors**: Invalid JavaScript syntax that even loose parsing cannot handle
- **Transformer Errors**: Exceptions during AST transformation (see [Transformer System](#4))
- **Memory Errors**: Extremely large ASTs may cause out-of-memory conditions
- **Type Errors**: Malformed AST nodes that violate ESTree specifications

**Error Handling Pattern**:
Callers should wrap deobfuscation calls in try-catch blocks to handle these potential failures. The CLI implementation demonstrates this pattern in [src/cli.js]().

For troubleshooting specific error messages, see [Error Messages](#7.1).

Sources: [src/deobfuscator.ts:1-213]()

## Integration with Context

```mermaid
graph TB
    Deobfuscator["Deobfuscator Class"] --> CreateContext["new Context(ast, transformers, isModule)"]
    CreateContext --> ContextObj["Context Instance"]
    
    ContextObj --> AST["ast: Program<br/>ESTree AST node"]
    ContextObj --> ScopeManager["scopeManager: ScopeManager<br/>from eslint-scope.analyze()"]
    ContextObj --> TransformerList["transformers: Transformer[]<br/>Instantiated from transformer specs"]
    ContextObj --> State["Transformer State:<br/>stringArrays, stringDecoders,<br/>controlFlowStorageNodes, etc."]
    
    Deobfuscator --> Loop["for (t of context.transformers)"]
    Loop --> TransformCall["await t.transform(context)"]
    TransformCall --> TransformerAccess["Transformer accesses:<br/>context.ast (read/write)<br/>context.scopeManager (read)<br/>context state (read/write)"]
    TransformerAccess --> NextT{"More transformers?"}
    NextT -->|Yes| Loop
    NextT -->|No| ReturnAST["Return context.ast"]
```

The `Deobfuscator` class creates and manages `Context` instances, which serve as the shared state container for the transformation pipeline:

**Context Creation** [src/deobfuscator.ts:158-164]():
- Instantiates `Context` with the AST, transformer specifications, and module type flag
- The Context constructor instantiates all transformers and initializes the scope manager

**Context Flow** [src/deobfuscator.ts:166-169]():
- Each transformer receives the same context instance
- Transformers can read/modify `context.ast` directly
- Transformers can populate metadata (e.g., `stringArrays`, `controlFlowStorageNodes`)
- Subsequent transformers benefit from metadata discovered by earlier transformers

**Rename Pass Context** [src/deobfuscator.ts:180-189]():
- A fresh Context is created for the rename pass with a clean AST
- The `context.hash` is set using `sourceHash()` to provide a deterministic seed for the PRNG used in name generation

For detailed information on Context structure and transformer state management, see [Context and State Management](#3.2).

Sources: [src/deobfuscator.ts:158-169](), [src/deobfuscator.ts:180-189]()

## Dependencies

The `Deobfuscator` class relies on several external libraries:

| Dependency | Purpose | Import Location |
|------------|---------|-----------------|
| `@javascript-obfuscator/escodegen` | Code generation from AST | [src/deobfuscator.ts:1]() |
| `acorn` | JavaScript parser (standard mode) | [src/deobfuscator.ts:2]() |
| `acorn-loose` | Fault-tolerant parser | [src/deobfuscator.ts:3]() |

**Import Note** [src/deobfuscator.ts:2]():
The comment "no, it cannot be a default import" indicates that acorn must be imported as a namespace to maintain compatibility with both CommonJS and ES6 module systems.

**Parser Selection** [src/deobfuscator.ts:115]():
The parser is selected at runtime based on the `loose` option: `const a = deobfOptions.loose ? acornLoose : acorn`

For information on all project dependencies, see [Dependencies](#6.4).

Sources: [src/deobfuscator.ts:1-7](), [package.json:42-50]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.js](src/cli.js)
- [src/declarations/acorn-loose.d.ts](src/declarations/acorn-loose.d.ts)
- [src/deobfuscator.ts](src/deobfuscator.ts)
- [src/transformers/rename.ts](src/transformers/rename.ts)
- [src/util/words.ts](src/util/words.ts)

</details>



This page documents all configuration options available in synchrony for controlling the deobfuscation process. These options control AST parsing behavior, transformer execution, and output formatting. For information about the transformer pipeline structure, see [Deobfuscation Pipeline](#3.3). For details on implementing custom transformers, see [Transformer Base Class](#4.1).

## Overview of Configuration System

The `DeobfuscateOptions` interface defines all available configuration parameters that can be passed to the `Deobfuscator` class. Configuration can be provided programmatically, via CLI flags, or through a configuration file.

```mermaid
graph LR
    User["User Input"]
    CLI["CLI Arguments<br/>yargs parser"]
    API["Deobfuscator API<br/>deobfuscateSource"]
    ConfigFile["Config File<br/>require(path)"]
    
    BuildOpts["buildOptions()<br/>Merge with defaults"]
    DeobfOpts["DeobfuscateOptions<br/>Interface"]
    
    AcornOpts["buildAcornOptions()<br/>Convert to acorn format"]
    Parse["parse()<br/>acorn/acorn-loose"]
    Transform["deobfuscateNode()<br/>Apply transformers"]
    
    User --> CLI
    User --> API
    User --> ConfigFile
    
    CLI --> BuildOpts
    API --> BuildOpts
    ConfigFile --> BuildOpts
    
    BuildOpts --> DeobfOpts
    DeobfOpts --> AcornOpts
    DeobfOpts --> Transform
    AcornOpts --> Parse
    Parse --> Transform
```

**Diagram: Configuration Flow Through Deobfuscation Pipeline**

Sources: [src/deobfuscator.ts:35-72](), [src/deobfuscator.ts:95-108](), [src/cli.js:59-79]()

## Configuration Options Reference

### ecmaVersion

Controls the ECMAScript version used by the acorn parser when parsing the input JavaScript.

| Property | Value |
|----------|-------|
| Type | `3 \| 5 \| 6 \| 7 \| 8 \| 9 \| 10 \| 11 \| 12 \| 13 \| 2015 \| 2016 \| 2017 \| 2018 \| 2019 \| 2020 \| 2021 \| 2022 \| 'latest'` |
| Default | `'latest'` |
| CLI Flag | `--ecma-version`, `--esversion`, `--es` |

The `ecmaVersion` option determines which JavaScript language features the parser will recognize. Using `'latest'` ensures compatibility with the newest JavaScript syntax. Year-based values (e.g., `2015`, `2016`) correspond to specific ECMAScript editions.

**Usage in code**: The option is passed directly to acorn's parser configuration at [src/deobfuscator.ts:101-107]().

**Impact**: If the obfuscated code uses features not supported by the specified version, parsing will fail. Conversely, using too new a version may allow syntax that wasn't in the original code.

Sources: [src/deobfuscator.ts:12-31](), [src/deobfuscator.ts:36-39](), [src/cli.js:24-29]()

### sourceType

Specifies whether the input code should be parsed as a module, script, or automatically detected.

| Property | Value |
|----------|-------|
| Type | `'both' \| 'module' \| 'script'` |
| Default | `'both'` |
| CLI Flag | `--sourceType`, `--type` |

When set to:
- **`'module'`**: Parse as ES6 module (allows `import`/`export` statements)
- **`'script'`**: Parse as traditional script (no module features)
- **`'both'`**: Attempt module parsing first, fall back to script if parsing fails

The `'both'` mode is implemented in the `parse()` method, which catches parsing errors and retries with the alternative source type.

Sources: [src/deobfuscator.ts:61-66](), [src/deobfuscator.ts:110-126](), [src/cli.js:46-51]()

### loose

Enables fault-tolerant parsing mode that attempts to parse syntactically incorrect JavaScript.

| Property | Value |
|----------|-------|
| Type | `boolean` |
| Default | `false` |
| CLI Flag | `--loose`, `-l` |

When `true`, synchrony uses `acorn-loose` instead of standard `acorn` for parsing. The loose parser attempts to construct a valid AST even from malformed code by inserting placeholder nodes and skipping syntax errors.

**Use case**: Some obfuscators produce code that is technically invalid JavaScript but executes in browsers due to error recovery. Loose parsing allows deobfuscation of such code.

**Trade-off**: Loose parsing may produce incorrect ASTs for some code patterns, potentially leading to incorrect deobfuscation results.

Sources: [src/deobfuscator.ts:69-71](), [src/deobfuscator.ts:115](), [src/cli.js:40-45](), [src/declarations/acorn-loose.d.ts:1-6]()

### rename

Enables automatic identifier renaming to generate human-readable variable names.

| Property | Value |
|----------|-------|
| Type | `boolean` |
| Default | `false` |
| CLI Flag | `--rename` |

When enabled, synchrony performs a second pass after deobfuscation to rename all identifiers using deterministic random words. The renaming process:

1. Generates intermediate code from the deobfuscated AST
2. Re-parses the code to create a fresh AST
3. Applies the `Rename` transformer using scope analysis
4. Generates names like `funcAbilityAble`, `argAccidentAccount`, `varActionActive`

The random name generation is seeded with a hash of the source code for deterministic results across multiple runs.

```mermaid
graph TB
    DeobDone["Deobfuscation Complete<br/>context.ast"]
    CheckRename{"options.rename<br/>enabled?"}
    
    GenCode["escodegen.generate()<br/>Produce intermediate code"]
    Reparse["parse()<br/>Create fresh AST"]
    CreateCtx["new Context()<br/>with Rename transformer"]
    HashSrc["sourceHash()<br/>Calculate hash"]
    
    MTInit["new MersenneTwister(hash)<br/>Initialize PRNG"]
    GenWords["generateRandomWords()<br/>Create readable names"]
    ScopeRename["Rename.transform()<br/>Scope-aware renaming"]
    
    Output["Final renamed AST"]
    
    DeobDone --> CheckRename
    CheckRename -->|Yes| GenCode
    CheckRename -->|No| Output
    GenCode --> Reparse
    GenCode --> HashSrc
    Reparse --> CreateCtx
    HashSrc --> CreateCtx
    CreateCtx --> MTInit
    MTInit --> GenWords
    GenWords --> ScopeRename
    ScopeRename --> Output
```

**Diagram: Rename Option Processing Flow**

Sources: [src/deobfuscator.ts:57-59](), [src/deobfuscator.ts:171-190](), [src/transformers/rename.ts:33-112](), [src/util/words.ts:1957-1968](), [src/cli.js:19-23]()

### customTransformers

Allows specification of a custom transformer pipeline to replace the default transformer sequence.

| Property | Value |
|----------|-------|
| Type | `[string, Partial<TransformerOptions>][]` |
| Default | `[]` (use default transformers) |
| CLI Flag | N/A (config file only) |

Format: Array of tuples where each tuple contains:
1. Transformer name (string)
2. Transformer options object (can be empty `{}`)

**Default transformer pipeline** (when `customTransformers` is empty):

```typescript
[
  ['Simplify', {}],
  ['MemberExpressionCleaner', {}],
  ['LiteralMap', {}],
  ['DeadCode', {}],
  ['Demangle', {}],
  
  ['StringDecoder', {}],        // Critical phase
  
  ['Simplify', {}],
  ['MemberExpressionCleaner', {}],
  
  ['Desequence', {}],
  ['ControlFlow', {}],           // Control flow restoration
  ['Desequence', {}],
  ['MemberExpressionCleaner', {}],
  
  ['Simplify', {}],
  ['DeadCode', {}],
  ['Simplify', {}],
  ['DeadCode', {}],
]
```

**Custom pipeline example**:
```javascript
{
  customTransformers: [
    ['StringDecoder', {}],
    ['Simplify', {}],
    ['DeadCode', {}]
  ]
}
```

When custom transformers are specified, they completely replace the default pipeline. The `Context` object is created with the custom transformer array at [src/deobfuscator.ts:158-164]().

Sources: [src/deobfuscator.ts:52-54](), [src/deobfuscator.ts:134-164]()

### transformChainExpressions

**DEPRECATED**: Legacy option for Prettier compatibility.

| Property | Value |
|----------|-------|
| Type | `boolean` |
| Default | `true` |
| CLI Flag | N/A |

This option was designed to convert ChainExpressions to Optional{X}Expressions for compatibility with older Prettier versions. It is no longer used in the deobfuscator and exists only for backward compatibility.

Sources: [src/deobfuscator.ts:41-49]()

## Configuration in Practice

### Programmatic Usage

The `Deobfuscator` class accepts a `Partial<DeobfuscateOptions>` object, merging provided options with defaults:

```javascript
const { Deobfuscator } = require('deobfuscator');

const deobfuscator = new Deobfuscator();
const result = await deobfuscator.deobfuscateSource(obfuscatedCode, {
  ecmaVersion: 2020,
  sourceType: 'module',
  rename: true,
  loose: false
});
```

The `buildOptions()` method at [src/deobfuscator.ts:95-99]() merges user options with defaults using object spread.

Sources: [src/deobfuscator.ts:195-211]()

### CLI Usage

All boolean and string options can be specified as command-line flags:

```bash
# Basic deobfuscation with rename
synchrony input.js --rename

# Specify ECMA version and source type
synchrony input.js --ecma-version 2018 --sourceType script

# Enable loose parsing
synchrony input.js --loose

# Combine multiple options
synchrony input.js --rename --loose --es latest --output cleaned.js
```

The CLI implementation uses `yargs` to parse arguments and constructs an options object at [src/cli.js:59-65]().

Sources: [src/cli.js:10-94]()

### Configuration File

For complex configurations (especially custom transformers), use a configuration file:

**deobfuscator.config.js**:
```javascript
module.exports = {
  ecmaVersion: 'latest',
  sourceType: 'both',
  rename: true,
  loose: false,
  customTransformers: [
    ['Simplify', {}],
    ['StringDecoder', {}],
    ['Simplify', {}],
    ['ControlFlow', {}],
    ['DeadCode', {}]
  ]
};
```

**Usage**:
```bash
synchrony input.js --config deobfuscator.config.js
```

The CLI loads the config file at [src/cli.js:67-79]() using `require()` and merges it with CLI arguments.

Sources: [src/cli.js:30-34](), [src/cli.js:67-79]()

## Configuration Option Interactions

```mermaid
graph TB
    subgraph "Parsing Phase"
        EcmaVer["ecmaVersion<br/>Determines language features"]
        SourceT["sourceType<br/>Module vs script"]
        Loose["loose<br/>Error tolerance"]
        
        EcmaVer --> Parser
        SourceT --> Parser
        Loose --> ParserChoice{"acorn-loose?"}
        ParserChoice -->|true| LooseParser["acorn-loose.parse()"]
        ParserChoice -->|false| StrictParser["acorn.parse()"]
        LooseParser --> Parser["AST Output"]
        StrictParser --> Parser
    end
    
    subgraph "Transformation Phase"
        Custom["customTransformers<br/>Pipeline override"]
        Default["defaultTransformers<br/>Standard pipeline"]
        
        Custom --> PipeChoice{"customTransformers<br/>length > 0?"}
        Default --> PipeChoice
        PipeChoice -->|Yes| CustomPipe["Use custom pipeline"]
        PipeChoice -->|No| DefaultPipe["Use default pipeline"]
        
        CustomPipe --> TransExec["Execute transformers"]
        DefaultPipe --> TransExec
    end
    
    subgraph "Post-Processing"
        Rename["rename option"]
        Rename --> RenameCheck{"rename enabled?"}
        RenameCheck -->|Yes| RegenCode["Regenerate code"]
        RegenCode --> Reparse["Re-parse AST"]
        Reparse --> RenameTransform["Apply Rename transformer"]
        RenameCheck -->|No| FinalOutput["Final output"]
        RenameTransform --> FinalOutput
    end
    
    Parser --> TransExec
    TransExec --> Rename
```

**Diagram: Configuration Option Dependencies and Processing Order**

Key interactions:

1. **`loose` affects `ecmaVersion` and `sourceType`**: The loose parser still respects these settings but is more forgiving of syntax errors.

2. **`customTransformers` overrides default pipeline**: When specified, the entire default transformer sequence is replaced. Users must manually include all needed transformers.

3. **`rename` requires code regeneration**: The rename pass operates on a freshly parsed AST, so intermediate code generation is necessary. This means the `sourceType` detected during initial parsing is preserved.

4. **`sourceType: 'both'` finalizes to 'module' or 'script'**: After the initial parse attempt, the value is set to whichever mode succeeded at [src/deobfuscator.ts:120-124]().

Sources: [src/deobfuscator.ts:110-126](), [src/deobfuscator.ts:128-193]()

## Configuration Defaults Table

| Option | Type | Default | Modifiable via CLI | Modifiable via Config File |
|--------|------|---------|-------------------|---------------------------|
| `ecmaVersion` | `ecmaVersion` | `'latest'` | ✓ (`--ecma-version`) | ✓ |
| `sourceType` | `'both' \| 'module' \| 'script'` | `'both'` | ✓ (`--sourceType`) | ✓ |
| `loose` | `boolean` | `false` | ✓ (`--loose`) | ✓ |
| `rename` | `boolean` | `false` | ✓ (`--rename`) | ✓ |
| `customTransformers` | `TransformerArray` | `[]` | ✗ | ✓ |
| `transformChainExpressions` | `boolean` | `true` | ✗ | ✓ (deprecated) |

Sources: [src/deobfuscator.ts:86-93](), [src/cli.js:14-51]()

---

# Page: Core Architecture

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

# Page: Deobfuscator Class

# Deobfuscator Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/deobfuscator.ts](src/deobfuscator.ts)

</details>



## Purpose and Scope

The `Deobfuscator` class is the main orchestrator for the deobfuscation pipeline in Synchrony. It manages the complete deobfuscation lifecycle: parsing obfuscated JavaScript into an AST, applying transformer sequences, and generating clean output code. This class provides both source-string and AST-node interfaces for deobfuscation operations.

For information about the Context object that flows through the pipeline, see [Context and State Management](#3.2). For details about the transformer execution order and phases, see [Deobfuscation Pipeline](#3.3). For information about individual transformers, see [Transformer System](#4).

---

## Class Structure

The `Deobfuscator` class is defined in [src/deobfuscator.ts:85-212]() and serves as the primary entry point for deobfuscation operations.

### Class Overview

```mermaid
classDiagram
    class Deobfuscator {
        +defaultOptions: DeobfuscateOptions
        +buildOptions(options) DeobfuscateOptions
        -buildAcornOptions(options) SAcornOptions
        -parse(input, options, deobfOptions) acorn.Node
        +deobfuscateNode(node, options) Promise~Program~
        +deobfuscateSource(source, options) Promise~string~
    }
    
    class DeobfuscateOptions {
        +ecmaVersion: ecmaVersion
        +transformChainExpressions: boolean
        +customTransformers: TransformerArray
        +rename: boolean
        +sourceType: string
        +loose: boolean
    }
    
    class Context {
        +ast: Program
        +transformers: Transformer[]
        +scopeManager: ScopeManager
        +hash: number
    }
    
    Deobfuscator --> DeobfuscateOptions : uses
    Deobfuscator --> Context : creates
    Deobfuscator --> acorn : parses with
    Deobfuscator --> escodegen : generates with
```

**Sources:** [src/deobfuscator.ts:85-212]()

### Key Methods

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `deobfuscateSource` | `source: string`, `options?: Partial<DeobfuscateOptions>` | `Promise<string>` | Main entry point for string-based deobfuscation |
| `deobfuscateNode` | `node: Program`, `options?: Partial<DeobfuscateOptions>` | `Promise<Program>` | Deobfuscates an existing AST node |
| `parse` | `input: string`, `options: SAcornOptions`, `deobfOptions: DeobfuscateOptions` | `acorn.Node` | Parses JavaScript source into AST |
| `buildOptions` | `options?: Partial<DeobfuscateOptions>` | `DeobfuscateOptions` | Merges user options with defaults |
| `buildAcornOptions` | `options: DeobfuscateOptions` | `SAcornOptions` | Converts to acorn-specific options |

**Sources:** [src/deobfuscator.ts:95-211]()

---

## Deobfuscation Lifecycle

The deobfuscation process follows a well-defined sequence from source code to deobfuscated output.

### Primary Flow

```mermaid
sequenceDiagram
    participant User
    participant Deobfuscator
    participant acorn/acorn-loose
    participant Context
    participant Transformers
    participant escodegen

    User->>Deobfuscator: deobfuscateSource(source, options)
    Deobfuscator->>Deobfuscator: buildOptions(options)
    Deobfuscator->>Deobfuscator: buildAcornOptions(options)
    
    Deobfuscator->>acorn/acorn-loose: parse(source)
    acorn/acorn-loose-->>Deobfuscator: AST (Program node)
    
    Deobfuscator->>Deobfuscator: deobfuscateNode(ast, options)
    Deobfuscator->>Context: new Context(ast, transformers, isModule)
    
    loop For each transformer
        Deobfuscator->>Transformers: transform(context)
        Transformers->>Context: modify ast
    end
    
    alt rename option enabled
        Deobfuscator->>escodegen: generate(context.ast)
        escodegen-->>Deobfuscator: intermediate code
        Deobfuscator->>acorn/acorn-loose: parse(intermediate)
        acorn/acorn-loose-->>Deobfuscator: new AST
        Deobfuscator->>Context: new Context(ast, [Rename], isModule)
        Deobfuscator->>Context: set hash = sourceHash(intermediate)
        Deobfuscator->>Transformers: Rename.transform(context)
    end
    
    Deobfuscator->>escodegen: generate(context.ast)
    escodegen-->>Deobfuscator: final code
    Deobfuscator-->>User: deobfuscated string
```

**Sources:** [src/deobfuscator.ts:195-211](), [src/deobfuscator.ts:128-193]()

### Execution Phases

The deobfuscation process consists of distinct phases:

1. **Options Processing** ([src/deobfuscator.ts:95-108]())
   - Merge user options with `defaultOptions`
   - Convert to acorn-compatible format
   - Set required flags (e.g., `ranges: true` for eslint-scope)

2. **Parsing** ([src/deobfuscator.ts:110-126]())
   - Select parser (`acorn` or `acorn-loose`)
   - Detect source type (`module` vs `script`)
   - Generate AST with range information

3. **Transform Execution** ([src/deobfuscator.ts:158-169]())
   - Create Context with AST and transformers
   - Execute transformers sequentially
   - Each transformer modifies shared Context

4. **Optional Rename Pass** ([src/deobfuscator.ts:171-190]())
   - Generate intermediate code
   - Re-parse to fresh AST
   - Apply Rename transformer with source hash

5. **Code Generation** ([src/deobfuscator.ts:206-208]())
   - Use escodegen to generate JavaScript
   - Include source maps

**Sources:** [src/deobfuscator.ts:95-211]()

---

## Parsing Phase

The parsing phase converts obfuscated JavaScript source code into an Abstract Syntax Tree (AST) that transformers can manipulate.

### Parser Selection

The `Deobfuscator` supports two parsers based on the `loose` option:

| Parser | Condition | Purpose | Source |
|--------|-----------|---------|--------|
| `acorn` | `loose: false` (default) | Standard compliant parsing | [src/deobfuscator.ts:2]() |
| `acorn-loose` | `loose: true` | Fault-tolerant parsing for malformed code | [src/deobfuscator.ts:3]() |

```mermaid
flowchart TD
    Start["parse(input, options, deobfOptions)"]
    
    CheckLoose{"deobfOptions.loose?"}
    SetAcorn["parser = acorn"]
    SetAcornLoose["parser = acorn-loose"]
    
    CheckSourceType{"options.sourceType === 'both'?"}
    DirectParse["return parser.parse(input, options)"]
    
    TryModule["Try: options.sourceType = 'module'<br/>return parser.parse(input, options)"]
    CatchScript["Catch: options.sourceType = 'script'<br/>return parser.parse(input, options)"]
    
    Start --> CheckLoose
    CheckLoose -->|false| SetAcorn
    CheckLoose -->|true| SetAcornLoose
    
    SetAcorn --> CheckSourceType
    SetAcornLoose --> CheckSourceType
    
    CheckSourceType -->|false| DirectParse
    CheckSourceType -->|true| TryModule
    TryModule -->|error| CatchScript
```

**Sources:** [src/deobfuscator.ts:110-126]()

### Source Type Detection

When `sourceType` is set to `'both'`, the parser attempts to parse as a module first, falling back to script mode on error. This automatic detection handles code that may use ES6 module syntax or traditional script syntax.

**Implementation:**
- Try parsing with `sourceType: 'module'` ([src/deobfuscator.ts:120-121]())
- On error, retry with `sourceType: 'script'` ([src/deobfuscator.ts:122-124]())
- Selected type is stored in `deobfOptions.sourceType` for Context creation

### Critical Parse Options

The `buildAcornOptions` method sets specific options required by downstream components:

```typescript
{
  ecmaVersion: options.ecmaVersion,
  sourceType: options.sourceType,
  ranges: true  // Required for eslint-scope
}
```

The `ranges: true` flag is critical ([src/deobfuscator.ts:105-106]()) as it enables eslint-scope to perform scope analysis on the AST.

**Sources:** [src/deobfuscator.ts:101-108]()

---

## Transformer Execution

Once the AST is parsed, the `Deobfuscator` creates a `Context` object and sequentially executes transformers.

### Default Transformer Pipeline

The default transformer sequence is defined at [src/deobfuscator.ts:134-156]():

```mermaid
flowchart LR
    subgraph "Phase 1: Initial Cleanup"
        T1["Simplify"]
        T2["MemberExpressionCleaner"]
        T3["LiteralMap"]
        T4["DeadCode"]
        T5["Demangle"]
    end
    
    subgraph "Phase 2: String Decoding"
        T6["StringDecoder"]
    end
    
    subgraph "Phase 3: Control Flow"
        T7["Simplify"]
        T8["MemberExpressionCleaner"]
        T9["Desequence"]
        T10["ControlFlow"]
        T11["Desequence"]
        T12["MemberExpressionCleaner"]
    end
    
    subgraph "Phase 4: Final Cleanup"
        T13["Simplify"]
        T14["DeadCode"]
        T15["Simplify"]
        T16["DeadCode"]
    end
    
    T1 --> T2 --> T3 --> T4 --> T5 --> T6
    T6 --> T7 --> T8 --> T9 --> T10 --> T11 --> T12
    T12 --> T13 --> T14 --> T15 --> T16
```

**Sources:** [src/deobfuscator.ts:134-156]()

### Context Creation and Execution

The execution loop is straightforward:

1. **Create Context** ([src/deobfuscator.ts:158-164]())
   - Pass AST `node` (Program)
   - Pass transformer array (default or custom)
   - Pass `isModule` flag based on sourceType

2. **Execute Loop** ([src/deobfuscator.ts:166-169]())
   ```typescript
   for (const t of context.transformers) {
     console.log('Running', t.name, 'transformer')
     await t.transform(context)
   }
   ```

Each transformer receives the shared `context` and modifies `context.ast` in place. Transformers may also populate context state like `stringArrays`, `stringDecoders`, or `controlFlowStorageNodes`.

**Sources:** [src/deobfuscator.ts:158-169]()

### Custom Transformers

Users can provide custom transformers via the `customTransformers` option ([src/deobfuscator.ts:54]()). When custom transformers are provided, they completely replace the default pipeline ([src/deobfuscator.ts:160-162]()).

**Format:**
```typescript
customTransformers: [
  ['TransformerName', { option1: value1 }],
  ['AnotherTransformer', {}]
]
```

**Sources:** [src/deobfuscator.ts:54](), [src/deobfuscator.ts:160-162]()

---

## Rename Pass

The rename pass is an optional secondary transformation that generates readable identifier names.

### Two-Pass Architecture

When `rename: true` is set, the deobfuscation uses a two-pass approach:

```mermaid
flowchart TD
    FirstPass["First Pass:<br/>Default transformers"]
    Generate1["Generate intermediate code<br/>escodegen.generate(context.ast)"]
    Reparse["Re-parse intermediate code<br/>parse(source, acornOptions)"]
    CreateContext2["Create new Context<br/>with [['Rename', {}]]"]
    HashSet["Set context.hash =<br/>sourceHash(source)"]
    SecondPass["Second Pass:<br/>Rename transformer"]
    
    FirstPass --> Generate1
    Generate1 --> Reparse
    Reparse --> CreateContext2
    CreateContext2 --> HashSet
    HashSet --> SecondPass
```

**Sources:** [src/deobfuscator.ts:171-190]()

### Why Re-parse?

The rename pass requires a fresh AST because:
1. The Rename transformer needs clean scope information from eslint-scope
2. Previous transformations may have invalidated scope references
3. A fresh parse with `ranges: true` ensures accurate scope analysis

### Source Hash for Determinism

The `sourceHash` function ([src/deobfuscator.ts:74-79]()) generates a deterministic hash from the intermediate source:

```typescript
function sourceHash(str: string) {
  let key = 0x94a3fa21
  let length = str.length
  while (length) key = (key * 33) ^ str.charCodeAt(--length)
  return key >>> 0
}
```

This hash is stored in `context.hash` ([src/deobfuscator.ts:185]()) and used by the Rename transformer to seed its pseudo-random name generator, ensuring consistent output for the same input.

**Sources:** [src/deobfuscator.ts:74-79](), [src/deobfuscator.ts:171-190]()

---

## Code Generation

The final phase converts the transformed AST back into JavaScript source code using escodegen.

### Generation Process

Code generation occurs at two points:

1. **After Main Transformers** (always)
   - Generate final output if rename is disabled
   - Generate intermediate code if rename is enabled

2. **After Rename Pass** (optional)
   - Generate final output with renamed identifiers

### escodegen Configuration

The generator is called with source map support:

```typescript
escodegen.generate(ast, {
  sourceMapWithCode: true,
}).code
```

This configuration:
- Uses `@javascript-obfuscator/escodegen` ([src/deobfuscator.ts:1]())
- Generates source maps for debugging
- Returns both code and source map (`.code` property extracted)

**Sources:** [src/deobfuscator.ts:172-174](), [src/deobfuscator.ts:206-208]()

### Generation Flow

```mermaid
flowchart TD
    TransformComplete["Transformers Complete<br/>context.ast modified"]
    
    CheckRename{"options.rename?"}
    
    GenIntermediate["Generate intermediate code:<br/>escodegen.generate(context.ast)"]
    RenamePipeline["Execute rename pipeline"]
    
    GenFinal["Generate final code:<br/>escodegen.generate(context.ast)"]
    
    Return["Return deobfuscated source"]
    
    TransformComplete --> CheckRename
    CheckRename -->|true| GenIntermediate
    GenIntermediate --> RenamePipeline
    RenamePipeline --> GenFinal
    
    CheckRename -->|false| GenFinal
    GenFinal --> Return
```

**Sources:** [src/deobfuscator.ts:171-211]()

---

## Configuration Options

The `DeobfuscateOptions` interface provides fine-grained control over the deobfuscation process.

### Options Reference

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `ecmaVersion` | `ecmaVersion` | `'latest'` | ECMA version for AST parsing (3, 5, 6-13, 2015-2022, or 'latest') |
| `transformChainExpressions` | `boolean` | `true` | Deprecated: Replace ChainExpressions with Optional*Expressions |
| `customTransformers` | `TransformerArray` | `[]` | Custom transformer pipeline (replaces defaults if provided) |
| `rename` | `boolean` | `false` | Enable identifier renaming for improved readability |
| `sourceType` | `'both' \| 'module' \| 'script'` | `'both'` | JavaScript module type |
| `loose` | `boolean` | `false` | Use acorn-loose for fault-tolerant parsing |

**Sources:** [src/deobfuscator.ts:35-72](), [src/deobfuscator.ts:86-93]()

### Option Details

#### ecmaVersion

Specifies the ECMAScript version for the acorn parser. Supports:
- Legacy versions: `3`, `5`
- ES6+: `6`, `7`, `8`, `9`, `10`, `11`, `12`, `13`
- Year format: `2015`, `2016`, `2017`, `2018`, `2019`, `2020`, `2021`, `2022`
- Latest: `'latest'` (recommended)

**Type Definition:** [src/deobfuscator.ts:12-31]()

#### sourceType

Controls JavaScript module type detection:
- `'both'`: Try module first, fall back to script (default)
- `'module'`: Force ES6 module parsing
- `'script'`: Force classic script parsing

The detected/forced type affects Context creation and scope analysis.

**Implementation:** [src/deobfuscator.ts:66](), [src/deobfuscator.ts:116-125]()

#### customTransformers

Allows complete replacement of the default transformer pipeline. Format:

```typescript
[
  ['TransformerName', { option1: value1, option2: value2 }],
  ['AnotherTransformer', {}]
]
```

When non-empty, the default pipeline is completely bypassed ([src/deobfuscator.ts:160-162]()).

**Type:** [src/deobfuscator.ts:33]()

#### loose

Enables fault-tolerant parsing for malformed JavaScript:
- `false`: Use standard `acorn` parser (strict)
- `true`: Use `acorn-loose` parser (tolerant)

Useful for partially corrupted or syntax-error-laden obfuscated code.

**Selection Logic:** [src/deobfuscator.ts:115]()

#### rename

Triggers a two-pass deobfuscation with identifier renaming:
- First pass: Standard deobfuscation
- Generate intermediate code
- Re-parse to fresh AST
- Second pass: Rename transformer with deterministic name generation
- Final code generation

**Implementation:** [src/deobfuscator.ts:171-190]()

### Default Options

The `defaultOptions` property ([src/deobfuscator.ts:86-93]()) provides sensible defaults:

```typescript
{
  ecmaVersion: 'latest',
  transformChainExpressions: true,
  customTransformers: [],
  rename: false,
  sourceType: 'both',
  loose: false,
}
```

These defaults are merged with user-provided options in `buildOptions` ([src/deobfuscator.ts:95-99]()).

**Sources:** [src/deobfuscator.ts:86-93](), [src/deobfuscator.ts:95-99]()

---

## Integration Points

The `Deobfuscator` class integrates with several key external and internal systems:

```mermaid
graph TB
    Deobfuscator["Deobfuscator"]
    
    subgraph "External Dependencies"
        acorn["acorn<br/>(standard parser)"]
        acornLoose["acorn-loose<br/>(fault-tolerant)"]
        escodegen["@javascript-obfuscator/escodegen<br/>(code generator)"]
    end
    
    subgraph "Internal Systems"
        Context["Context<br/>(state container)"]
        Transformers["Transformer[]<br/>(pipeline)"]
    end
    
    Deobfuscator -->|parses with| acorn
    Deobfuscator -->|parses with| acornLoose
    Deobfuscator -->|generates with| escodegen
    Deobfuscator -->|creates| Context
    Context -->|contains| Transformers
```

**Dependencies:**
- `acorn@8.7.0`: Standard JavaScript parser ([pnpm-lock.yaml:11-13]())
- `acorn-loose@8.3.0`: Fault-tolerant parser ([pnpm-lock.yaml:14-16]())
- `@javascript-obfuscator/escodegen@2.3.0`: Code generator ([pnpm-lock.yaml:8-10]())

**Sources:** [src/deobfuscator.ts:1-7](), [pnpm-lock.yaml:8-16]()

---

# Page: Context and State Management

# Context and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/deobfuscator.ts](src/deobfuscator.ts)

</details>



The `Context` class serves as the central state container that flows through the entire deobfuscation pipeline. It holds the evolving AST, scope information, and transformer-specific metadata that accumulates as each transformer executes. This document explains the Context architecture, its properties, and how transformers interact with shared state.

For information about how Context is created and managed within the overall pipeline, see [Deobfuscation Pipeline](#3.3). For details about individual transformers that populate Context state, see [Transformer System](#4).

## Context Class Structure

The `Context` class is defined in [src/context.ts:90-123]() and contains all state needed during deobfuscation.

```mermaid
classDiagram
    class Context {
        +Program ast
        +string source
        +ScopeManager scopeManager
        +number hash
        +number shiftedArrays
        +StringArray[] stringArrays
        +DecoderFunction[] stringDecoders
        +DecoderReference[] stringDecoderReferences
        +Map controlFlowStorageNodes
        +boolean removeGarbage
        +boolean enableLog
        +Transformer[] transformers
        +constructor(ast, transformers, isModule, source)
        +log(message, params)
        -buildTransformerList(list)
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
    
    class DecoderReference {
        +string identifier
        +string realIdentifier
        +number additionalOffset
        +number indexArgument
        +number keyArgument
    }
    
    class ControlFlowStorage {
        +string identifier
        +string[] aliases
        +ControlFlowFunction[] functions
        +ControlFlowLiteral[] literals
    }
    
    Context "1" --> "*" StringArray : stringArrays
    Context "1" --> "*" DecoderFunction : stringDecoders
    Context "1" --> "*" DecoderReference : stringDecoderReferences
    Context "1" --> "*" ControlFlowStorage : controlFlowStorageNodes
```

**Context Class Architecture**

*Sources: [src/context.ts:90-123]()*

## Core Components

### AST Storage

The `ast` property [src/context.ts:91]() holds the `Program` node representing the entire JavaScript AST. All transformers read and modify this shared AST reference. The AST is initially parsed by the `Deobfuscator` class [src/deobfuscator.ts:201]() and passed to the Context constructor.

| Property | Type | Description |
|----------|------|-------------|
| `ast` | `Program` | The root AST node being transformed |
| `source` | `string?` | Optional original source code reference |

*Sources: [src/context.ts:91-92](), [src/deobfuscator.ts:158-164]()*

### Scope Manager

The `scopeManager` property [src/context.ts:106]() provides variable binding and scope analysis via `eslint-scope`. It is initialized in the constructor [src/context.ts:120-122]() and remains immutable throughout the transformation pipeline.

```typescript
// From src/context.ts:120-122
this.scopeManager = eslintScope.analyze(this.ast, {
  sourceType: isModule ? 'module' : 'script',
})
```

The scope manager enables transformers to:
- Resolve variable references to their declarations
- Determine variable scope boundaries
- Detect shadowed variables
- Identify global vs local bindings

*Sources: [src/context.ts:106](), [src/context.ts:120-122]()*

### Source Type and Module Detection

The `isModule` parameter [src/context.ts:112]() passed to the constructor determines whether the code is analyzed as an ES module or a script. This affects scope analysis behavior. The `Deobfuscator` class determines this during parsing [src/deobfuscator.ts:163]() based on the `sourceType` option.

*Sources: [src/context.ts:109-123](), [src/deobfuscator.ts:163]()*

## Transformer-Specific State

Context accumulates metadata discovered by specific transformers. This shared state enables later transformers to benefit from earlier discoveries.

### String Decoder State

Four properties track string array deobfuscation state, populated primarily by the `StringDecoder` transformer:

```mermaid
graph TB
    subgraph "String Decoder State Properties"
        SA["stringArrays: StringArray[]<br/>[src/context.ts:95]"]
        SD["stringDecoders: DecoderFunction[]<br/>[src/context.ts:96]"]
        SDR["stringDecoderReferences: DecoderReference[]<br/>[src/context.ts:97]"]
        Shifted["shiftedArrays: number<br/>[src/context.ts:94]"]
    end
    
    subgraph "State Object Definitions"
        SADef["StringArray {<br/>identifier, type, strings<br/>}<br/>[src/context.ts:84-88]"]
        SDDef["DecoderFunction {<br/>identifier, stringArrayIdentifier,<br/>type, offset, indexArgument, keyArgument<br/>}<br/>[src/context.ts:31-38]"]
        SDRDef["DecoderReference {<br/>identifier, realIdentifier,<br/>additionalOffset, indexArgument, keyArgument<br/>}<br/>[src/context.ts:54-62]"]
    end
    
    SA -.->|"structure"| SADef
    SD -.->|"structure"| SDDef
    SDR -.->|"structure"| SDRDef
```

**String Decoder State Properties and Definitions**

| Property | Type | Purpose |
|----------|------|---------|
| `stringArrays` | `StringArray[]` | Identified string arrays (literal arrays or function-based) |
| `stringDecoders` | `DecoderFunction[]` | Decoder functions with their types (SIMPLE, BASE64, RC4) |
| `stringDecoderReferences` | `DecoderReference[]` | Aliases to decoder functions with offsets |
| `shiftedArrays` | `number` | Counter tracking how many arrays have been rotated |

#### DecoderFunctionType Enumeration

Three decoder types are supported [src/context.ts:25-29]():

```typescript
enum DecoderFunctionType {
  SIMPLE,   // Direct array access
  BASE64,   // Base64 decoding with custom charset
  RC4,      // RC4 encryption with custom charset
}
```

*Sources: [src/context.ts:25-88](), [src/context.ts:94-97]()*

### Control Flow State

The `controlFlowStorageNodes` property [src/context.ts:99]() maps block identifiers to control flow storage objects. The `ControlFlow` transformer populates this map when discovering control flow flattening patterns.

```typescript
// Type definition from src/context.ts:64-77
interface ControlFlowStorage {
  identifier: string        // Storage object identifier
  aliases: string[]        // Alternative names for the storage
  functions: ControlFlowFunction[]  // Function properties
  literals: ControlFlowLiteral[]    // Literal values
}
```

The `Map<BlockId, ControlFlowStorage>` structure enables O(1) lookup of storage nodes by block identifier, critical for efficient control flow deflattening.

*Sources: [src/context.ts:64-77](), [src/context.ts:99]()*

## Configuration and Metadata

### Configuration Properties

Two boolean flags control transformer behavior:

| Property | Default | Description |
|----------|---------|-------------|
| `removeGarbage` | `true` | Whether transformers should clean up artifacts after transformation |
| `enableLog` | `true` | Whether the `log()` method outputs to console |

The `log()` method [src/context.ts:125-128]() provides logging that respects the `enableLog` flag:

```typescript
public log(message?: any, ...optionalParams: any[]) {
  if (!this.enableLog) return
  console.log(message, ...optionalParams)
}
```

*Sources: [src/context.ts:101](), [src/context.ts:104](), [src/context.ts:125-128]()*

### Hash-based Determinism

The `hash` property [src/context.ts:107]() stores a numeric hash of the source code, used by the `Rename` transformer to generate deterministic pseudo-random identifiers. The hash is computed using a simple string hash function [src/deobfuscator.ts:74-79]() and set before the rename phase [src/deobfuscator.ts:185]().

```typescript
// From src/deobfuscator.ts:74-79
function sourceHash(str: string) {
  let key = 0x94a3fa21
  let length = str.length
  while (length) key = (key * 33) ^ str.charCodeAt(--length)
  return key >>> 0
}
```

*Sources: [src/context.ts:107](), [src/deobfuscator.ts:74-79](), [src/deobfuscator.ts:185]()*

## Context Lifecycle

### Context Creation

Context instances are created by the `Deobfuscator` class at two points in the pipeline:

1. **Main deobfuscation phase** [src/deobfuscator.ts:158-164]():
```typescript
let context = new Context(
  node,
  options.customTransformers.length > 0
    ? options.customTransformers
    : defaultTransformers,
  options.sourceType === 'module'
)
```

2. **Optional rename phase** [src/deobfuscator.ts:180-185]():
```typescript
context = new Context(
  parsed,
  [['Rename', {}]],
  options.sourceType === 'module'
)
context.hash = sourceHash(source)
```

The constructor [src/context.ts:109-123]() performs three key operations:
1. Stores the AST reference
2. Builds the transformer list via `buildTransformerList()` [src/context.ts:130-179]()
3. Initializes the scope manager via `eslint-scope.analyze()`

*Sources: [src/deobfuscator.ts:158-164](), [src/deobfuscator.ts:180-185](), [src/context.ts:109-123]()*

### State Flow Through Pipeline

```mermaid
sequenceDiagram
    participant D as Deobfuscator
    participant C as Context
    participant T1 as Transformer 1
    participant T2 as Transformer 2
    participant TN as Transformer N
    
    D->>C: new Context(ast, transformers, isModule)
    C->>C: analyze(ast) → scopeManager
    
    loop For each transformer
        D->>T1: transform(context)
        T1->>C: Read: ast, scopeManager
        T1->>C: Write: stringArrays, stringDecoders
        T1->>C: Modify: ast
        
        D->>T2: transform(context)
        T2->>C: Read: ast, scopeManager, stringArrays
        T2->>C: Write: controlFlowStorageNodes
        T2->>C: Modify: ast
        
        D->>TN: transform(context)
        TN->>C: Read: ast, all accumulated state
        TN->>C: Modify: ast
    end
    
    D->>C: Return: context.ast
```

**Context Flow Through Transformer Pipeline**

Each transformer receives the same Context reference [src/deobfuscator.ts:166-169]():

```typescript
for (const t of context.transformers) {
  console.log('Running', t.name, 'transformer')
  await t.transform(context)
}
```

*Sources: [src/deobfuscator.ts:166-169]()*

### State Accumulation Pattern

Transformers follow a consistent pattern for Context interaction:

```mermaid
graph LR
    subgraph "Early Transformer: StringDecoder"
        SD_Read["Read:<br/>context.ast<br/>context.scopeManager"]
        SD_Write["Populate:<br/>context.stringArrays<br/>context.stringDecoders<br/>context.stringDecoderReferences"]
        SD_Modify["Modify:<br/>context.ast"]
    end
    
    subgraph "Middle Transformer: ControlFlow"
        CF_Read["Read:<br/>context.ast<br/>context.scopeManager<br/>context.stringDecoders"]
        CF_Write["Populate:<br/>context.controlFlowStorageNodes"]
        CF_Modify["Modify:<br/>context.ast"]
    end
    
    subgraph "Later Transformer: Simplify"
        S_Read["Read:<br/>context.ast<br/>context.scopeManager"]
        S_Write["No State Written"]
        S_Modify["Modify:<br/>context.ast"]
    end
    
    SD_Read --> SD_Write
    SD_Write --> SD_Modify
    SD_Modify --> CF_Read
    
    CF_Read --> CF_Write
    CF_Write --> CF_Modify
    CF_Modify --> S_Read
    
    S_Read --> S_Modify
```

**State Accumulation Across Transformers**

This pattern enables:
- **Early transformers** discover patterns and populate Context state
- **Middle transformers** use earlier discoveries and add their own metadata
- **Later transformers** benefit from all accumulated state without re-analyzing

*Sources: [src/deobfuscator.ts:166-169]()*

## Transformer Integration

### Accessing Context in Transformers

All transformers extend the abstract `Transformer` base class and receive Context via the `transform()` method. Transformers access Context properties directly:

```typescript
// Example pattern used in transformers
async transform(context: Context): Promise<void> {
  // Read AST and scope information
  const ast = context.ast
  const scopeManager = context.scopeManager
  
  // Read transformer-specific state
  const stringDecoders = context.stringDecoders
  
  // Modify AST and populate state
  // ...
}
```

*Sources: [src/context.ts:90-123]()*

### Modifying Context State

Transformers modify Context through direct property assignment:

| Operation | Example Code | Used By |
|-----------|--------------|---------|
| Populate arrays | `context.stringArrays.push({...})` | StringDecoder |
| Populate decoders | `context.stringDecoders.push({...})` | StringDecoder |
| Populate references | `context.stringDecoderReferences.push({...})` | StringDecoder |
| Increment counters | `context.shiftedArrays++` | StringDecoder |
| Populate map | `context.controlFlowStorageNodes.set(blockId, {...})` | ControlFlow |
| Modify AST | `sp(node, replacement, parent)` | All transformers |

The `transformers` array [src/context.ts:102]() is built once during construction [src/context.ts:116]() and remains immutable.

*Sources: [src/context.ts:94-99](), [src/context.ts:102](), [src/context.ts:116]()*

### Transformer List Construction

The `buildTransformerList()` method [src/context.ts:130-179]() converts string transformer names to instantiated transformer objects:

```typescript
private buildTransformerList(
  list: [string, Partial<TransformerOptions>][]
): InstanceType<typeof Transformer>[] {
  let transformers: InstanceType<typeof Transformer>[] = []
  for (let [name, opt] of list) {
    switch (name.toLowerCase()) {
      case 'controlflow':
        transformers.push(new ControlFlow(opt))
        break
      case 'stringdecoder':
        transformers.push(new StringDecoder(opt))
        break
      // ... other transformers
    }
  }
  return transformers
}
```

Supported transformer names [src/context.ts:135-171]():

| String Name | Class | Purpose |
|-------------|-------|---------|
| `'controlflow'` | `ControlFlow` | Control flow deflattening |
| `'desequence'` | `Desequence` | Sequence expression expansion |
| `'literalmap'` | `LiteralMap` | Constant propagation |
| `'memberexpressioncleaner'` | `MemberExpressionCleaner` | Property access normalization |
| `'simplify'` | `Simplify` | Expression simplification |
| `'stringdecoder'` | `StringDecoder` | String array decoding |
| `'deadcode'` | `DeadCode` | Dead code elimination |
| `'demangle'` | `Demangle` | Proxy function restructuring |
| `'arraymap'` | `ArrayMap` | Array literal demapping |
| `'rename'` | `Rename` | Identifier renaming |
| `'jsc-calculator'` | `JSCCalculator` | JSConfuser calculator patterns |
| `'jsc-controlflow'` | `JSCControlFlow` | JSConfuser control flow patterns |

An invalid transformer name throws a `TypeError` [src/context.ts:173-175]().

*Sources: [src/context.ts:130-179]()*

---

# Page: Deobfuscation Pipeline

# Deobfuscation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/deobfuscator.ts](src/deobfuscator.ts)
- [src/transformers/stringdecoder.ts](src/transformers/stringdecoder.ts)

</details>



## Purpose and Scope

This document describes the multi-phase transformation pipeline that executes when deobfuscating JavaScript code. It covers the four main phases of transformation, the specific order in which transformers execute, and the critical dependencies between phases that make the pipeline effective. The pipeline is orchestrated by the `Deobfuscator` class and processes the AST through multiple passes to progressively reverse obfuscation patterns.

For information about the orchestrator class itself, see [Deobfuscator Class](#3.1). For details on individual transformers, see [Transformer System](#4). For information on the shared state that flows through the pipeline, see [Context and State Management](#3.2).

---

## Pipeline Definition

The deobfuscation pipeline is defined as an ordered array of transformers in the `deobfuscateNode` method. The default pipeline consists of 16 transformer invocations organized into 4 distinct phases, with some transformers appearing multiple times at strategic points.

**Pipeline Declaration Location:** [src/deobfuscator.ts:134-156]()

```mermaid
graph TB
    subgraph Input
        ObfuscatedAST["Obfuscated AST<br/>(Program node)"]
    end
    
    subgraph Pipeline["defaultTransformers Array"]
        Phase1["Phase 1: Initial Cleanup"]
        Phase2["Phase 2: String Decoding"]
        Phase3["Phase 3: Control Flow"]
        Phase4["Phase 4: Final Optimization"]
    end
    
    subgraph Execution["Pipeline Execution"]
        Loop["for (const t of context.transformers)<br/>await t.transform(context)"]
    end
    
    subgraph Output
        DeobfuscatedAST["Deobfuscated AST<br/>(Program node)"]
    end
    
    ObfuscatedAST --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Loop
    Loop --> DeobfuscatedAST
```

**Sources:** [src/deobfuscator.ts:128-193](), [src/context.ts:109-123]()

---

## Phase 1: Initial Cleanup

The first phase prepares the AST for the critical string decoding phase by simplifying expressions, normalizing member access patterns, demapping literal objects, removing dead code, and demangling proxy functions.

```mermaid
graph LR
    Input["AST Input"] --> S1["Simplify"]
    S1 --> MEC1["MemberExpressionCleaner"]
    MEC1 --> LM["LiteralMap"]
    LM --> DC1["DeadCode"]
    DC1 --> DM["Demangle"]
    DM --> Output["To Phase 2"]
```

### Phase 1 Transformers

| Order | Transformer | Purpose |
|-------|-------------|---------|
| 1 | `Simplify` | Evaluate constant expressions, concatenate strings, reduce truthy/falsy values |
| 2 | `MemberExpressionCleaner` | Convert computed member expressions to dot notation |
| 3 | `LiteralMap` | Demap object literals and propagate constants |
| 4 | `DeadCode` | Remove unreachable code and unused variables |
| 5 | `Demangle` | Restructure proxy functions and normalize string functions |

**Rationale:** This phase exposes string decoder patterns by simplifying the code structure. `Simplify` makes constant values explicit, `LiteralMap` inlines object properties, and `DeadCode` removes obfuscation artifacts. `Demangle` normalizes proxy patterns that might hide decoder functions.

**Sources:** [src/deobfuscator.ts:134-139](), [src/transformers/simplify.ts](), [src/transformers/literalmap.ts](), [src/transformers/demangle.ts]()

---

## Phase 2: String Decoding (Critical Phase)

The second phase is the most critical transformation in the entire pipeline. It identifies obfuscated string arrays, locates decoder functions, resolves all references to those decoders, handles array shifting/rotation, and replaces all decoder calls with their decoded string literals.

```mermaid
graph TB
    Input["From Phase 1"] --> SD["StringDecoder"]
    
    subgraph StringDecoder["StringDecoder.transform()"]
        SF1["stringsFinder()"]
        FF["funcFinder()"]
        SF2["stringsFinder() again"]
        VRF["varReferenceFinder() loop"]
        FRF["fnReferenceFinder() loop"]
        ShF1["shiftFinder()"]
        ShF2["shiftFinder2()"]
        Dec["decoder()"]
    end
    
    SD --> SF1
    SF1 --> FF
    FF --> SF2
    SF2 --> VRF
    VRF --> FRF
    FRF --> ShF1
    ShF1 --> ShF2
    ShF2 --> Dec
    Dec --> Output["To Phase 3"]
```

### StringDecoder Internal Pipeline

The `StringDecoder` transformer itself executes a multi-step pipeline:

1. **`stringsFinder()`** - Locates string arrays (both `FUNCTION` and `ARRAY` types) [src/transformers/stringdecoder.ts:229-326]()
2. **`funcFinder()`** - Identifies decoder functions (Simple, Base64, RC4 types) [src/transformers/stringdecoder.ts:328-579]()
3. **`stringsFinder()`** (repeat) - Finds remaining string arrays now that decoders are known [src/transformers/stringdecoder.ts:1107]()
4. **`varReferenceFinder()`** (loop until no more found) - Discovers variable aliases to decoders [src/transformers/stringdecoder.ts:898-937]()
5. **`fnReferenceFinder()`** (loop until no more found) - Discovers function wrappers around decoders [src/transformers/stringdecoder.ts:940-1052]()
6. **`shiftFinder()`** - Detects and calculates array rotation from push/shift IIFEs [src/transformers/stringdecoder.ts:675-773]()
7. **`shiftFinder2()`** - Alternative pattern for array rotation detection [src/transformers/stringdecoder.ts:775-895]()
8. **`decoder()`** - Replaces all decoder calls with decoded strings [src/transformers/stringdecoder.ts:1055-1104]()

### Context State Populated

During Phase 2, the `StringDecoder` populates critical state in the `Context` object:

| State Property | Type | Purpose |
|----------------|------|---------|
| `stringArrays` | `StringArray[]` | Collections of obfuscated strings |
| `stringDecoders` | `DecoderFunction[]` | Decoder function metadata |
| `stringDecoderReferences` | `DecoderReference[]` | Aliases and wrappers to decoders |
| `shiftedArrays` | `number` | Count of rotated arrays |

**Why This Phase is Critical:** String decoding has an importance score of 32.81 (highest in the system). Most obfuscated code uses string concealment as the primary obfuscation technique. Once strings are decoded, subsequent transformers can recognize and reverse other patterns. Control flow deflattening particularly depends on having access to the original string literals.

**Sources:** [src/transformers/stringdecoder.ts:1106-1124](), [src/context.ts:94-97](), [src/deobfuscator.ts:141]()

---

## Phase 3: Post-String Cleanup and Control Flow

After strings are decoded, Phase 3 leverages the exposed literals to deflatten control flow, expand sequence expressions, and clean up the resulting structure.

```mermaid
graph LR
    Input["From Phase 2"] --> S2["Simplify"]
    S2 --> MEC2["MemberExpressionCleaner"]
    MEC2 --> DS1["Desequence"]
    DS1 --> CF["ControlFlow"]
    CF --> DS2["Desequence"]
    DS2 --> MEC3["MemberExpressionCleaner"]
    MEC3 --> Output["To Phase 4"]
```

### Phase 3 Transformers

| Order | Transformer | Purpose |
|-------|-------------|---------|
| 6 | `Simplify` | Re-simplify with decoded strings now available |
| 7 | `MemberExpressionCleaner` | Clean up member expressions revealed by string decoding |
| 8 | `Desequence` | Expand sequence expressions before control flow analysis |
| 9 | `ControlFlow` | Deflatten switch/while control flow obfuscation |
| 10 | `Desequence` | Expand sequences created during deflattening |
| 11 | `MemberExpressionCleaner` | Clean up member expressions from deflattened code |

**Rationale:** The `ControlFlow` transformer (importance: 16.15) requires decoded strings to match against control flow storage objects. Running `Desequence` before control flow deflattening ensures that compound expressions are split into individual statements that can be properly reordered. The second `Desequence` and `MemberExpressionCleaner` pass handles artifacts created during deflattening.

**Sources:** [src/deobfuscator.ts:143-149](), [src/transformers/controlflow.ts](), [src/transformers/desequence.ts]()

---

## Phase 4: Final Optimization

The final phase performs iterative refinement through alternating simplification and dead code elimination passes, creating a refinement loop where each simplification exposes more opportunities for dead code removal.

```mermaid
graph LR
    Input["From Phase 3"] --> S3["Simplify"]
    S3 --> DC2["DeadCode"]
    DC2 --> S4["Simplify"]
    S4 --> DC3["DeadCode"]
    DC3 --> Output["Clean AST"]
```

### Phase 4 Transformers

| Order | Transformer | Purpose |
|-------|-------------|---------|
| 12 | `Simplify` | Simplify expressions with all obfuscation removed |
| 13 | `DeadCode` | Remove dead code exposed by simplification |
| 14 | `Simplify` | Second simplification pass |
| 15 | `DeadCode` | Final dead code removal |

**Rationale:** The alternating pattern creates a convergence effect. Each `Simplify` pass may reduce expressions to constants or reveal unreachable branches. Each `DeadCode` pass removes those artifacts, potentially enabling further simplification. Two iterations are sufficient for most obfuscated code.

**Sources:** [src/deobfuscator.ts:152-156]()

---

## Pipeline Execution Mechanism

The pipeline executes synchronously through the transformer array, with each transformer receiving the shared `Context` object and modifying the AST in place.

```mermaid
sequenceDiagram
    participant D as Deobfuscator
    participant C as Context
    participant T1 as Transformer 1
    participant T2 as Transformer 2
    participant TN as Transformer N
    
    D->>C: new Context(ast, transformers, isModule)
    C->>C: buildTransformerList()
    C->>C: eslintScope.analyze(ast)
    
    loop for each transformer
        D->>T1: await transform(context)
        T1->>C: read/write ast
        T1->>C: read/write state
        T1-->>D: complete
        
        D->>T2: await transform(context)
        T2->>C: read/write ast
        T2->>C: read/write state
        T2-->>D: complete
        
        D->>TN: await transform(context)
        TN->>C: read/write ast
        TN->>C: read/write state
        TN-->>D: complete
    end
    
    D->>D: return context.ast
```

### Execution Code

The pipeline executes in [src/deobfuscator.ts:166-169]():

```typescript
for (const t of context.transformers) {
  console.log('Running', t.name, 'transformer')
  await t.transform(context)
}
```

Each transformer's `transform` method receives the `Context`, modifies `context.ast`, and may populate or read state properties like `stringArrays`, `stringDecoders`, or `controlFlowStorageNodes`.

**Sources:** [src/deobfuscator.ts:158-169](), [src/context.ts:109-123]()

---

## Order Dependencies and Rationale

The pipeline order is not arbitrary. Several critical dependencies dictate the sequence:

### Dependency 1: String Decoding Before Control Flow

**Dependency:** `ControlFlow` (Phase 3) depends on decoded strings from `StringDecoder` (Phase 2)

**Reason:** Control flow deflattening requires matching string literals against storage objects. If strings are still encoded as `decoder(123)` calls, pattern matching fails.

**Code Evidence:** [src/transformers/controlflow.ts]() searches for specific string literals that identify control flow blocks. These must be decoded first.

### Dependency 2: Initial Simplification Before String Decoding

**Dependency:** `StringDecoder` (Phase 2) benefits from `Simplify`, `LiteralMap`, and `Demangle` (Phase 1)

**Reason:** String decoder patterns are more recognizable when:
- Constants are evaluated (`Simplify`)
- Object properties are inlined (`LiteralMap`)
- Proxy functions are normalized (`Demangle`)

**Example:** A decoder might be hidden behind `var x = obj.prop; x(123)`. After `LiteralMap` inlines `obj.prop`, the pattern becomes `decoderFunc(123)`, which is recognizable.

### Dependency 3: Desequence Before and After Control Flow

**Dependency:** `ControlFlow` requires `Desequence` before and after

**Reason:** Control flow deflattening needs individual statements to reorder. Sequence expressions `(a, b, c)` must be split into separate statements first. After deflattening, new sequences may be created that need expansion.

### Dependency 4: Multiple Dead Code Passes

**Dependency:** `DeadCode` appears in Phase 1, then twice in Phase 4

**Reason:** Each transformation phase may create dead code:
- Phase 1 dead code: Initial cleanup artifacts
- Phase 4 dead code: Artifacts from string decoding and control flow deflattening

Running `DeadCode` after all transformations ensures a clean final output.

### Dependency 5: Member Expression Cleaning

**Dependency:** `MemberExpressionCleaner` appears in Phases 1, 3 (twice)

**Reason:** Different transformations expose computed member expressions that can be normalized:
- Phase 1: After literal mapping
- Phase 3: After string decoding (twice - before and after control flow)

**Sources:** [src/deobfuscator.ts:134-156](), [src/transformers/controlflow.ts](), [src/transformers/stringdecoder.ts]()

---

## Optional Rename Phase

After the main pipeline completes, an optional rename phase can execute if `options.rename` is `true`. This phase requires regenerating and re-parsing the code.

```mermaid
graph TB
    MainPipeline["Main Pipeline Complete"] --> CheckRename{"options.rename?"}
    
    CheckRename -->|false| Return["return context.ast"]
    
    CheckRename -->|true| Generate["escodegen.generate(context.ast)"]
    Generate --> Parse["acorn.parse(source)"]
    Parse --> NewContext["new Context(parsed, [['Rename', {}]])"]
    NewContext --> Hash["context.hash = sourceHash(source)"]
    Hash --> RenameTransform["Rename.transform(context)"]
    RenameTransform --> Return2["return context.ast"]
```

### Why Re-parse is Required

The `Rename` transformer uses scope analysis to generate readable identifier names. However, the scope information (`context.scopeManager`) becomes stale after extensive AST modifications. Re-parsing ensures accurate scope chains.

### Rename Phase Code

[src/deobfuscator.ts:171-191]():

```typescript
if (options.rename) {
  let source = escodegen.generate(context.ast, {
      sourceMapWithCode: true,
    }).code,
    parsed = this.parse(source, this.buildAcornOptions(options), options) as Program
  context = new Context(
    parsed,
    [['Rename', {}]],
    options.sourceType === 'module'
  )
  context.hash = sourceHash(source)
  for (const t of context.transformers) {
    console.log('(rename) Running', t.name, 'transformer')
    await t.transform(context)
  }
}
```

**Hash Purpose:** The `sourceHash(source)` creates a deterministic seed for the PRNG used in name generation, ensuring consistent results for the same input.

**Sources:** [src/deobfuscator.ts:171-191](), [src/deobfuscator.ts:74-79]()

---

## Custom Transformer Support

The pipeline supports custom transformers via the `customTransformers` option. When provided, custom transformers completely replace the default pipeline.

### Custom Pipeline Usage

```typescript
const deobfuscator = new Deobfuscator()
await deobfuscator.deobfuscateSource(code, {
  customTransformers: [
    ['Simplify', {}],
    ['StringDecoder', {}],
    ['ControlFlow', {}]
  ]
})
```

### Custom vs Default Selection

[src/deobfuscator.ts:158-164]():

```typescript
let context = new Context(
  node,
  options.customTransformers.length > 0
    ? options.customTransformers  // Use custom if provided
    : defaultTransformers,        // Otherwise use default
  options.sourceType === 'module'
)
```

**Warning:** Custom pipelines must respect phase dependencies. Skipping `StringDecoder` or running `ControlFlow` before string decoding will produce poor results.

**Sources:** [src/deobfuscator.ts:158-164](), [src/deobfuscator.ts:35-54]()

---

## Pipeline Performance Characteristics

The pipeline is designed for correctness over speed, with multiple passes ensuring thorough deobfuscation:

| Characteristic | Value | Reason |
|----------------|-------|--------|
| Total Passes | 16 (default) | Iterative refinement for thoroughness |
| Most Expensive | `StringDecoder` | Complex pattern matching and reference resolution |
| Fastest | `MemberExpressionCleaner` | Simple syntax transformation |
| Convergence | 2-3 iterations | Most obfuscation resolved in Phase 2-3 |

### Why Multiple Simplify Passes

`Simplify` appears 4 times in the default pipeline. Each occurrence serves a different purpose:

1. **Phase 1:** Prepare for string decoding by exposing constants
2. **Phase 3:** Leverage decoded strings for further simplification
3. **Phase 4 (1st):** Simplify after control flow deflattening
4. **Phase 4 (2nd):** Final simplification after dead code removal

Each pass may reveal new opportunities as the AST becomes progressively cleaner.

**Sources:** [src/deobfuscator.ts:134-156](), [src/transformers/simplify.ts]()

---

## Pipeline State Flow

The `Context` object flows through all phases, accumulating state and modifications:

```mermaid
graph TB
    subgraph "Context State Evolution"
        C1["Initial Context<br/>- ast: Program<br/>- scopeManager<br/>- transformers[]"]
        
        C2["After Phase 1<br/>+ Simplified AST<br/>+ Demapped literals"]
        
        C3["After Phase 2<br/>+ stringArrays[]<br/>+ stringDecoders[]<br/>+ stringDecoderReferences[]<br/>+ Decoded strings"]
        
        C4["After Phase 3<br/>+ controlFlowStorageNodes<br/>+ Deflattened control flow"]
        
        C5["After Phase 4<br/>+ Clean AST<br/>+ Removed dead code"]
    end
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
```

**State Accumulation:** Unlike a pure functional pipeline, the `Context` maintains state that later transformers can query. For example, `ControlFlow` can check if `stringDecoders` is populated to determine if string decoding succeeded.

**AST Mutation:** All transformers mutate `context.ast` in place using the `sp()` helper function from [src/util/types.ts]() to replace nodes.

**Sources:** [src/context.ts:90-108](), [src/deobfuscator.ts:158-169]()

---

# Page: AST Processing Infrastructure

# AST Processing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/deobfuscator.ts](src/deobfuscator.ts)
- [src/util/walk.ts](src/util/walk.ts)

</details>



This document describes the external dependencies and foundational systems that enable AST (Abstract Syntax Tree) manipulation in the deobfuscator. The infrastructure consists of parsing (acorn), code generation (escodegen), scope analysis (eslint-scope), and AST traversal (acorn-walk). For information about the internal utilities built on this infrastructure, see [AST Walking and Traversal](#5.1), [Type Guards](#5.2), and [Helper Functions and Utilities](#5.3).

## External Dependencies

The deobfuscator relies on four primary external libraries for AST processing:

| Library | Version | Purpose | Import Location |
|---------|---------|---------|-----------------|
| `acorn` | 8.7.0 | Standard JavaScript parser | [src/deobfuscator.ts:2]() |
| `acorn-loose` | 8.3.0 | Fault-tolerant parser for malformed code | [src/deobfuscator.ts:3]() |
| `acorn-walk` | 8.2.0 | Base AST visitor patterns | [src/util/walk.ts:30]() |
| `eslint-scope` | 7.1.1 | Variable scope analysis | [pnpm-lock.yaml:20-22]() |
| `@javascript-obfuscator/escodegen` | 2.3.0 | AST to code generator | [src/deobfuscator.ts:1]() |

Sources: [pnpm-lock.yaml:8-28](), [src/deobfuscator.ts:1-7]()

## Parsing Infrastructure

### Acorn Parser Configuration

The `Deobfuscator` class configures acorn with specific options to ensure compatibility with the scope analyzer:

```mermaid
graph TB
    DeobfuscateOptions["DeobfuscateOptions"]
    buildAcornOptions["buildAcornOptions()"]
    SAcornOptions["SAcornOptions"]
    parse["parse()"]
    acorn["acorn.parse"]
    acornLoose["acorn-loose.parse"]
    
    DeobfuscateOptions -->|input| buildAcornOptions
    buildAcornOptions -->|returns| SAcornOptions
    SAcornOptions -->|"ecmaVersion"| parse
    SAcornOptions -->|"sourceType"| parse
    SAcornOptions -->|"ranges: true"| parse
    
    parse -->|"loose: false"| acorn
    parse -->|"loose: true"| acornLoose
    
    acorn -->|"Program node"| Output
    acornLoose -->|"Program node"| Output
```

**Acorn Options in buildAcornOptions()**

The method [src/deobfuscator.ts:101-108]() constructs acorn options with three critical settings:

- `ecmaVersion`: Configurable parser target (default: 'latest')
- `sourceType`: Module detection strategy ('both', 'module', or 'script')
- `ranges: true`: **Required for eslint-scope** (see comment at line 105)

Sources: [src/deobfuscator.ts:35-72](), [src/deobfuscator.ts:101-108]()

### Loose vs Standard Parsing

The `parse()` method [src/deobfuscator.ts:110-126]() selects between standard and fault-tolerant parsers:

```mermaid
graph LR
    input["Input Code"]
    checkLoose{"options.loose?"}
    acorn["acorn.parse()"]
    acornLoose["acorn-loose.parse()"]
    checkSourceType{"sourceType === 'both'?"}
    tryModule["Try sourceType='module'"]
    catchError{"Parse Error?"}
    useScript["Set sourceType='script'"]
    output["Program AST"]
    
    input --> checkLoose
    checkLoose -->|false| checkSourceType
    checkLoose -->|true| acornLoose
    checkSourceType -->|no| acorn
    checkSourceType -->|yes| tryModule
    tryModule --> catchError
    catchError -->|success| output
    catchError -->|error| useScript
    useScript --> acorn
    acorn --> output
    acornLoose --> output
```

The conditional at [src/deobfuscator.ts:115]() chooses `acornLoose` when `deobfOptions.loose` is true, allowing processing of syntactically invalid obfuscated code. The `sourceType: 'both'` logic [src/deobfuscator.ts:116-125]() attempts module parsing first, falling back to script mode on failure.

Sources: [src/deobfuscator.ts:110-126]()

### ECMA Version Types

The codebase defines its own `ecmaVersion` type [src/deobfuscator.ts:12-31]() to work around upstream acorn typing issues (see comment at line 11):

```typescript
type ecmaVersion = 3 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 
  | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 'latest'
```

Sources: [src/deobfuscator.ts:11-31]()

## Code Generation

### Escodegen Integration

The deobfuscator uses a forked version of escodegen: `@javascript-obfuscator/escodegen` [pnpm-lock.yaml:8-10](). Code generation occurs at two points in the pipeline:

**1. Post-transformation generation** [src/deobfuscator.ts:206-208]()
```typescript
source = escodegen.generate(ast, {
  sourceMapWithCode: true,
}).code
```

**2. Pre-rename generation** [src/deobfuscator.ts:172-174]()
```typescript
let source = escodegen.generate(context.ast, {
    sourceMapWithCode: true,
  }).code
```

Both invocations request source maps for debugging support, though only the `.code` property is used.

```mermaid
graph LR
    ast1["Transformed AST"]
    escodegen1["escodegen.generate()"]
    code1["JavaScript Code"]
    reparse["acorn.parse()"]
    ast2["Re-parsed AST"]
    rename["Rename Transformer"]
    escodegen2["escodegen.generate()"]
    code2["Final Code"]
    
    ast1 -->|"without rename"| escodegen1
    escodegen1 --> code1
    
    ast1 -->|"with rename"| escodegen2a["escodegen.generate()"]
    escodegen2a --> code1a["Intermediate Code"]
    code1a --> reparse
    reparse --> ast2
    ast2 --> rename
    rename --> escodegen2
    escodegen2 --> code2
```

The rename option necessitates a regenerate-reparse cycle [src/deobfuscator.ts:171-189]() to create a clean AST for identifier analysis.

Sources: [src/deobfuscator.ts:171-189](), [src/deobfuscator.ts:206-208](), [pnpm-lock.yaml:70-79]()

## Scope Analysis

### ESLint-Scope Integration

The `eslint-scope` library provides variable binding analysis through the `ScopeManager` interface. The Context constructor initializes scope analysis immediately after receiving the AST:

```mermaid
graph TB
    Program["Program AST"]
    analyze["eslint-scope.analyze()"]
    ScopeManager["context.scopeManager"]
    isModule["context.isModule"]
    
    Program --> analyze
    isModule -->|"sourceType"| analyze
    analyze --> ScopeManager
    
    subgraph "ScopeManager API"
        acquire["acquire(node)"]
        scopes["scopes[]"]
        globalScope["globalScope"]
    end
    
    ScopeManager --> acquire
    ScopeManager --> scopes
    ScopeManager --> globalScope
```

The scope manager is created in the Context class (not shown in provided files but referenced at [src/deobfuscator.ts:158-164]()) and requires the `ranges: true` option from acorn to function correctly (critical comment at [src/deobfuscator.ts:105]()).

### Critical Configuration Requirement

The comment at [src/deobfuscator.ts:105-106]() explicitly states:
```typescript
// this is important for eslint-scope !!!!!!
ranges: true,
```

Without range information, `eslint-scope` cannot properly analyze variable scopes, causing transformer failures.

Sources: [src/deobfuscator.ts:101-108](), [pnpm-lock.yaml:20-22]()

## AST Traversal

### Extended Walk Implementation

The codebase extends `acorn-walk` with custom error handling and ancestor tracking. The `walk()` function [src/util/walk.ts:54-86]() wraps acorn-walk's base visitors:

```mermaid
graph TB
    walk["walk&lt;TState&gt;()"]
    visitors["Visitors&lt;TState&gt;"]
    base["acorn-walk base"]
    state["TState"]
    ancestors["ancestors: Node[]"]
    
    subgraph "Walk Parameters"
        node["node: Node"]
        visitors
        base
        state
    end
    
    subgraph "Walk State"
        ancestors
        override["override?: NodeType"]
    end
    
    subgraph "Visitor Execution"
        baseCall["baseVisitors[type]()"]
        found{"visitors[type]?"}
        tryCatch["try/catch wrapper"]
        userCallback["found(node, st, ancestors)"]
    end
    
    walk --> node
    walk --> visitors
    walk --> base
    walk --> state
    
    node --> baseCall
    baseCall --> found
    found -->|exists| tryCatch
    tryCatch --> userCallback
    
    ancestors -->|"push/pop"| userCallback
```

**Key enhancements over acorn-walk:**

1. **Ancestor tracking** [src/util/walk.ts:61](): Maintains array of parent nodes
2. **Error handling** [src/util/walk.ts:70-81](): Catches visitor exceptions without aborting traversal
3. **State threading** [src/util/walk.ts:72](): Passes custom state to visitors

The error handler logs detailed diagnostic information [src/util/walk.ts:75-80]() rather than crashing, allowing transformers to continue even if one node fails.

Sources: [src/util/walk.ts:1-86]()

### Type System Integration

The walk function uses TypeScript generics to provide type-safe visitor callbacks:

```typescript
type WalkerFn<T extends NodeType, TState> = (
  node: NodeByType<T>,
  state: TState | Node[],
  ancestors: Node[]
) => any
```

This ensures visitors receive correctly-typed nodes for each `NodeType` they handle.

Sources: [src/util/walk.ts:36-43]()

### FindNodeAt Utility

The `findNodeAt()` function [src/util/walk.ts:96-125]() provides range-based node lookup for scope analysis:

```mermaid
graph LR
    findNodeAt["findNodeAt&lt;TNode&gt;()"]
    params["node, range, test"]
    traverse["Traverse AST"]
    check{"node matches<br/>range + type?"}
    Found["throw Found&lt;TNode&gt;"]
    catch["catch Found"]
    return["return TNode"]
    
    findNodeAt --> params
    params --> traverse
    traverse --> check
    check -->|yes| Found
    check -->|no| traverse
    Found --> catch
    catch --> return
```

The function uses exception-based early exit via a custom `Found` class [src/util/walk.ts:88-93]() to immediately return when the target node is located. This pattern avoids traversing the entire tree after finding the desired node.

Sources: [src/util/walk.ts:88-125]()

## Integration Architecture

### Parsing-to-Generation Flow

The complete AST lifecycle through the deobfuscation pipeline:

```mermaid
graph TB
    subgraph "Input Processing"
        source["JavaScript Source"]
        acornOptions["Build Acorn Options"]
        parseMethod["parse() method"]
    end
    
    subgraph "AST Parsing"
        acorn["acorn/acorn-loose"]
        programAST["Program AST<br/>(with ranges)"]
    end
    
    subgraph "Scope Analysis"
        eslintScope["eslint-scope.analyze()"]
        scopeManager["ScopeManager"]
    end
    
    subgraph "Transformation"
        context["Context"]
        transformers["Transformer[]"]
        walk["walk() + visitors"]
    end
    
    subgraph "Code Generation"
        escodegen["escodegen.generate()"]
        output["Deobfuscated Source"]
    end
    
    source --> acornOptions
    acornOptions --> parseMethod
    parseMethod --> acorn
    acorn --> programAST
    programAST --> eslintScope
    eslintScope --> scopeManager
    programAST --> context
    scopeManager --> context
    context --> transformers
    transformers --> walk
    walk --> context
    context --> escodegen
    escodegen --> output
```

**Critical dependencies:**
1. Acorn must emit `ranges` for eslint-scope [src/deobfuscator.ts:106]()
2. ScopeManager must be initialized before transformers run
3. Walk function must catch errors to prevent single-node failures from aborting transformation
4. Escodegen regenerates code after transformations

Sources: [src/deobfuscator.ts:110-211](), [src/util/walk.ts:54-86]()

### Dependency Version Constraints

```mermaid
graph TB
    subgraph "Core Parser Stack"
        acorn["acorn 8.7.0"]
        acornLoose["acorn-loose 8.3.0"]
        acornWalk["acorn-walk 8.2.0"]
    end
    
    subgraph "Analysis & Generation"
        eslintScope["eslint-scope 7.1.1"]
        escodegen["@javascript-obfuscator/escodegen 2.3.0"]
    end
    
    subgraph "Compatibility Requirements"
        ranges["AST nodes must have<br/>range: [start, end]"]
        estree["ESTree-compatible AST"]
    end
    
    acorn --> ranges
    acornLoose --> ranges
    acornWalk --> estree
    ranges --> eslintScope
    estree --> escodegen
    estree --> eslintScope
```

The forked escodegen (`@javascript-obfuscator/escodegen`) is used instead of the standard package, likely for compatibility with specific obfuscator patterns or AST extensions.

Sources: [pnpm-lock.yaml:8-28](), [pnpm-lock.yaml:70-79]()

## License and Attribution

The `walk()` implementation extends code from acorn-walk, licensed under MIT. The original license and attribution are preserved at [src/util/walk.ts:5-28](), crediting contributors listed in the acorn repository's AUTHORS file.

Sources: [src/util/walk.ts:1-28]()

---

# Page: Transformer System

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

# Page: Transformer Base Class

# Transformer Base Class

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

This document describes the abstract `Transformer` base class that serves as the foundation for all transformation operations in the deobfuscation pipeline. The `Transformer` class defines a consistent interface that all concrete transformers must implement, ensuring uniform integration with the Context and pipeline orchestration system.

For information about the complete transformer pipeline and execution order, see [Deobfuscation Pipeline](#3.3). For documentation of specific transformer implementations, see [StringDecoder Transformer](#4.2), [ControlFlow Transformer](#4.3), [Simplify Transformer](#4.4), [LiteralMap Transformer](#4.5), and [Supporting Transformers](#4.6).

## Class Definition

The `Transformer` class is an abstract generic class defined in [src/transformers/transformer.ts:4-17]() that provides the foundational structure for all AST transformation operations.

### Type Signature

```typescript
export abstract class Transformer<TOptions extends TransformerOptions>
```

The class uses a generic type parameter `TOptions` that must extend `TransformerOptions`, enabling each transformer to define its own configuration schema while maintaining type safety.

**Sources:** [src/transformers/transformer.ts:1-18]()

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `string` | Human-readable identifier for the transformer, used in logging and error reporting |
| `options` | `TOptions` | Strongly-typed configuration object specific to the transformer implementation |

**Sources:** [src/transformers/transformer.ts:5-6]()

### Constructor

The constructor initializes the transformer with a name and partial options object:

```typescript
constructor(name: string, options: Partial<TOptions>)
```

The constructor performs two key operations:
1. Sets the transformer name
2. Invokes `buildOptions()` to merge partial options with defaults

**Sources:** [src/transformers/transformer.ts:8-11]()

## Class Structure Diagram

```mermaid
classDiagram
    class Transformer~TOptions~ {
        <<abstract>>
        +string name
        +TOptions options
        +constructor(name: string, options: Partial~TOptions~)
        #buildOptions(options: Partial~TOptions~) TOptions
        +transform(context: Context) Promise~void~*
    }
    
    class TransformerOptions {
        <<interface>>
    }
    
    class Context {
        +Program ast
        +ScopeManager scopeManager
        +stringArrays StringArray[]
        +stringDecoders DecoderFunction[]
        +controlFlowStorageNodes Map
        +transformers Transformer[]
    }
    
    class Desequence {
        +constructor(options: Partial~DesqeuenceOptions~)
        +transform(context: Context) Promise~void~
        -desequence(ast: Program) void
    }
    
    class MemberExpressionCleaner {
        +constructor(options: Partial~MemberExpressionCleanerOptions~)
        +transform(context: Context) Promise~void~
        -clean(ast: Program) void
    }
    
    class StringDecoder {
        +constructor(options: Partial~StringDecoderOptions~)
        +transform(context: Context) Promise~void~
    }
    
    TransformerOptions <|-- TOptions
    Transformer ..> Context : operates on
    Desequence --|> Transformer
    MemberExpressionCleaner --|> Transformer
    StringDecoder --|> Transformer
```

**Sources:** [src/transformers/transformer.ts:1-18](), [src/transformers/desequence.ts:1-50](), [src/transformers/memberexpressioncleaner.ts:1-43](), [src/context.ts:1-181]()

## Abstract Methods

### transform()

The `transform()` method is the core contract that all concrete transformers must implement:

```typescript
public abstract transform(context: Context): Promise<void>
```

This method receives the shared `Context` object and performs AST modifications in place. The method signature enforces several design principles:

1. **Asynchronous Execution**: Returns a `Promise<void>` to support transformers that may need to perform async operations
2. **Context-Based**: Receives the full `Context` object, granting access to the AST, scope manager, and transformer-specific state
3. **Side-Effect Based**: Returns void because transformations modify the AST in place via the context
4. **Stateless Invocation**: Must be idempotent when called with the same context state

**Sources:** [src/transformers/transformer.ts:16]()

## Options System

### TransformerOptions Interface

The base `TransformerOptions` interface is defined as an empty interface in [src/transformers/transformer.ts:3](), serving as a marker type that concrete transformers extend with their specific configuration properties.

**Sources:** [src/transformers/transformer.ts:3]()

### buildOptions() Method

The protected `buildOptions()` method merges partial options with default values:

```typescript
protected buildOptions(options: Partial<TOptions>): TOptions
```

The default implementation performs a shallow spread of the provided options. Concrete transformers can override this method to provide default values for their specific configuration properties.

**Sources:** [src/transformers/transformer.ts:13-15]()

### Options Pattern Examples

Concrete transformers extend `TransformerOptions` to define their configuration schema:

```typescript
// Desequence transformer
export interface DesqeuenceOptions extends TransformerOptions {}

// MemberExpressionCleaner transformer
export interface MemberExpressionCleanerOptions extends TransformerOptions {}
```

Even when transformers require no additional configuration, they define an explicit options interface to maintain consistency with the architecture.

**Sources:** [src/transformers/desequence.ts:7](), [src/transformers/memberexpressioncleaner.ts:11]()

## Transformer Lifecycle

```mermaid
sequenceDiagram
    participant Deobfuscator
    participant Context
    participant TransformerFactory as "Context.buildTransformerList()"
    participant Transformer
    participant ConcreteTransformer as "ConcreteTransformer"
    
    Deobfuscator->>Context: new Context(ast, transformers, isModule)
    activate Context
    Context->>TransformerFactory: buildTransformerList(transformers)
    activate TransformerFactory
    
    loop For each [name, options] pair
        TransformerFactory->>ConcreteTransformer: new ConcreteTransformer(options)
        activate ConcreteTransformer
        ConcreteTransformer->>Transformer: super(name, options)
        activate Transformer
        Transformer->>Transformer: buildOptions(options)
        Transformer-->>ConcreteTransformer: initialized
        deactivate Transformer
        ConcreteTransformer-->>TransformerFactory: instance
        deactivate ConcreteTransformer
    end
    
    TransformerFactory-->>Context: transformers[]
    deactivate TransformerFactory
    Context-->>Deobfuscator: context
    deactivate Context
    
    loop For each transformer in context.transformers
        Deobfuscator->>ConcreteTransformer: await transform(context)
        activate ConcreteTransformer
        ConcreteTransformer->>Context: read/write ast and state
        ConcreteTransformer-->>Deobfuscator: void
        deactivate ConcreteTransformer
    end
```

**Sources:** [src/context.ts:109-123](), [src/context.ts:130-179]()

## Transformer Instantiation

Transformers are instantiated by the `Context.buildTransformerList()` method, which maps transformer name strings to concrete implementations:

```typescript
private buildTransformerList(
  list: [string, Partial<TransformerOptions>][]
): InstanceType<typeof Transformer>[]
```

The method uses a switch statement to map transformer names (case-insensitive) to their constructor invocations. This pattern enables:

1. **Dynamic Pipeline Configuration**: Callers specify transformers by name without direct imports
2. **Options Passing**: Each transformer receives its specific configuration
3. **Type Safety**: Returns strongly-typed transformer instances
4. **Validation**: Throws `TypeError` for unknown transformer names

### Transformer Name Mapping

| Transformer Name | Class | File |
|-----------------|-------|------|
| `"controlflow"` | `ControlFlow` | [src/transformers/controlflow]() |
| `"desequence"` | `Desequence` | [src/transformers/desequence.ts]() |
| `"literalmap"` | `LiteralMap` | [src/transformers/literalmap]() |
| `"memberexpressioncleaner"` | `MemberExpressionCleaner` | [src/transformers/memberexpressioncleaner.ts]() |
| `"simplify"` | `Simplify` | [src/transformers/simplify]() |
| `"stringdecoder"` | `StringDecoder` | [src/transformers/stringdecoder]() |
| `"deadcode"` | `DeadCode` | [src/transformers/deadcode]() |
| `"demangle"` | `Demangle` | [src/transformers/demangle]() |
| `"arraymap"` | `ArrayMap` | [src/transformers/arraymap]() |
| `"rename"` | `Rename` | [src/transformers/rename]() |
| `"jsc-calculator"` | `JSCCalculator` | [src/transformers/jsconfuser/calculator]() |
| `"jsc-controlflow"` | `JSCControlFlow` | [src/transformers/jsconfuser/controlflow]() |

**Sources:** [src/context.ts:130-179]()

## Transformer Factory Pattern

```mermaid
flowchart TD
    Input["Transformer Configuration<br/>[name: string, options: Partial&lt;TransformerOptions&gt;][]"]
    
    Input --> BuildList["Context.buildTransformerList()"]
    
    BuildList --> Switch{"Switch on name.toLowerCase()"}
    
    Switch -->|"'stringdecoder'"| SD["new StringDecoder(options)"]
    Switch -->|"'controlflow'"| CF["new ControlFlow(options)"]
    Switch -->|"'simplify'"| SP["new Simplify(options)"]
    Switch -->|"'literalmap'"| LM["new LiteralMap(options)"]
    Switch -->|"'desequence'"| DS["new Desequence(options)"]
    Switch -->|"'deadcode'"| DC["new DeadCode(options)"]
    Switch -->|"'demangle'"| DM["new Demangle(options)"]
    Switch -->|"'memberexpressioncleaner'"| MEC["new MemberExpressionCleaner(options)"]
    Switch -->|"'arraymap'"| AM["new ArrayMap(options)"]
    Switch -->|"'rename'"| RN["new Rename(options)"]
    Switch -->|"'jsc-calculator'"| JC["new JSCCalculator(options)"]
    Switch -->|"'jsc-controlflow'"| JCF["new JSCControlFlow(options)"]
    Switch -->|unknown| Error["throw TypeError"]
    
    SD --> Array["Transformer[] array"]
    CF --> Array
    SP --> Array
    LM --> Array
    DS --> Array
    DC --> Array
    DM --> Array
    MEC --> Array
    AM --> Array
    RN --> Array
    JC --> Array
    JCF --> Array
    
    Array --> Store["context.transformers"]
```

**Sources:** [src/context.ts:130-179]()

## Implementation Requirements

Concrete transformer implementations must satisfy the following requirements:

### 1. Extend Transformer with Typed Options

```typescript
export interface ConcreteOptions extends TransformerOptions {
  // Define transformer-specific configuration properties
}

export default class ConcreteTransformer extends Transformer<ConcreteOptions> {
  // Implementation
}
```

### 2. Invoke Super Constructor

The constructor must call the parent constructor with a name and options:

```typescript
constructor(options: Partial<ConcreteOptions>) {
  super('TransformerName', options)
}
```

Examples from the codebase:
- [src/transformers/desequence.ts:9-11](): `super('Desequence', options)`
- [src/transformers/memberexpressioncleaner.ts:13-15](): `super('MemberExpressionCleaner', options)`

### 3. Implement transform() Method

The `transform()` method must accept a `Context` and return `Promise<void>`:

```typescript
public async transform(context: Context): Promise<void> {
  // Perform AST transformations
  // Access: context.ast, context.scopeManager, etc.
  // Modify: context.ast in place
}
```

Examples:
- [src/transformers/desequence.ts:46-48](): Simple synchronous wrapper around `desequence()`
- [src/transformers/memberexpressioncleaner.ts:39-41](): Simple synchronous wrapper around `clean()`

### 4. Modify AST In Place

Transformers operate directly on `context.ast` using mutation-based patterns. Common approaches include:

- **AST Walking**: Use `walk()` utility to traverse and modify nodes in place
- **Node Replacement**: Use `sp()` utility for type-safe node substitution
- **State Updates**: Populate context properties like `stringArrays`, `stringDecoders`, or `controlFlowStorageNodes`

**Sources:** [src/transformers/transformer.ts:1-18](), [src/transformers/desequence.ts:1-50](), [src/transformers/memberexpressioncleaner.ts:1-43]()

## Relationship to Context

The `Context` object serves as the primary data container that flows through all transformers. Key interactions:

### Reading from Context

Transformers access context properties to retrieve:
- `context.ast`: The AST being transformed
- `context.scopeManager`: Variable scope information from eslint-scope
- `context.stringArrays`: String arrays discovered by StringDecoder
- `context.stringDecoders`: Decoder function metadata
- `context.controlFlowStorageNodes`: Control flow storage discovered by ControlFlow
- `context.source`: Original source code (optional)
- `context.hash`: Source hash for deterministic operations

### Writing to Context

Transformers modify:
- `context.ast`: Primary transformation target (in-place modifications)
- `context.stringArrays`: Populated by StringDecoder
- `context.stringDecoders`: Populated by StringDecoder
- `context.stringDecoderReferences`: Populated by StringDecoder
- `context.controlFlowStorageNodes`: Populated by ControlFlow
- `context.shiftedArrays`: Counter incremented by StringDecoder

### Logging

Transformers can use `context.log()` for diagnostic output, which respects `context.enableLog`:

```typescript
context.log(`Processing ${nodeType} at line ${node.loc.start.line}`)
```

**Sources:** [src/context.ts:90-128]()

## Concrete Transformer Examples

### Desequence Transformer

A minimal transformer that expands sequence expressions into individual statements:

**Constructor**: [src/transformers/desequence.ts:9-11]()
- Calls `super('Desequence', options)`

**transform() Method**: [src/transformers/desequence.ts:46-48]()
- Delegates to private `desequence()` method

**Implementation Pattern**: [src/transformers/desequence.ts:13-44]()
- Uses `walk()` to traverse BlockStatement and Program nodes
- Performs in-place mutation of `node.body` arrays
- Converts ExpressionStatement containing SequenceExpression into multiple statements

### MemberExpressionCleaner Transformer

A transformer that converts computed member expressions to dot notation:

**Constructor**: [src/transformers/memberexpressioncleaner.ts:13-15]()
- Calls `super('MemberExpressionCleaner', options)`

**transform() Method**: [src/transformers/memberexpressioncleaner.ts:39-41]()
- Delegates to private `clean()` method

**Implementation Pattern**: [src/transformers/memberexpressioncleaner.ts:17-37]()
- Uses `walk()` to visit MemberExpression nodes
- Validates property accessor against regex pattern
- Uses `sp()` utility to replace literal property with Identifier
- Modifies `node.computed` flag in place

**Sources:** [src/transformers/desequence.ts:1-50](), [src/transformers/memberexpressioncleaner.ts:1-43]()

## Export and Public API

The `Transformer` class and `TransformerOptions` interface are exported from the main package entry point:

[src/index.ts:2](): `import { Transformer, TransformerOptions } from './transformers/transformer'`

[src/index.ts:4](): `export { Deobfuscator, DeobfuscateOptions, Transformer, TransformerOptions }`

This enables external consumers to:
1. Create custom transformer implementations
2. Reference the base types for type checking
3. Extend the deobfuscation pipeline with domain-specific transformations

**Sources:** [src/index.ts:1-5]()

---

# Page: StringDecoder Transformer

# StringDecoder Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/transformers/stringdecoder.ts](src/transformers/stringdecoder.ts)

</details>



## Purpose and Scope

The `StringDecoder` transformer is the most critical component in the deobfuscation pipeline (importance: 32.81). It reverses string obfuscation by identifying string arrays, locating decoder functions, resolving references, handling array rotation, and replacing encoded string calls with their decoded values.

String obfuscation is the primary technique used by javascript-obfuscator and obfuscator.io to hide string literals. The StringDecoder handles three encoding schemes: Simple (direct array access), Base64 (custom charset encoding), and RC4 (encryption with custom charset).

For information about the transformer base class and interface, see [Transformer Base Class](#4.1). For the pipeline execution order, see [Deobfuscation Pipeline](#3.3).

**Sources:** [src/transformers/stringdecoder.ts:1-1125](), [src/context.ts:25-88]()

---

## Architecture Overview

The StringDecoder operates in a multi-phase discovery and replacement process. It populates the `Context` object with metadata about string arrays, decoder functions, and their references, then uses this metadata to replace all decoder calls with decoded string literals.

```mermaid
graph TD
    subgraph "StringDecoder Phases"
        P1["Phase 1: Discovery<br/>stringsFinder()"]
        P2["Phase 2: Function Discovery<br/>funcFinder()"]
        P3["Phase 3: Reference Resolution<br/>varReferenceFinder()<br/>fnReferenceFinder()"]
        P4["Phase 4: Array Shifting<br/>shiftFinder()<br/>shiftFinder2()"]
        P5["Phase 5: Decoding<br/>decoder()"]
    end
    
    subgraph "Context State Population"
        SA["context.stringArrays[]<br/>StringArray objects"]
        SD["context.stringDecoders[]<br/>DecoderFunction objects"]
        SR["context.stringDecoderReferences[]<br/>DecoderReference objects"]
        SC["context.shiftedArrays<br/>counter"]
    end
    
    P1 --> SA
    P2 --> SD
    P2 --> SA
    P3 --> SR
    P4 --> SA
    P4 --> SC
    
    SA --> P5
    SD --> P5
    SR --> P5
    
    P5 --> AST["Modified AST<br/>CallExpressions → StringLiterals"]
    
    P1 --> P2
    P2 --> P1
    P1 --> P3
    P3 --> P3
    P3 --> P4
    P4 --> P5
```

**Sources:** [src/transformers/stringdecoder.ts:1106-1124](), [src/context.ts:94-97]()

---

## Decoder Types and Encoding Schemes

The StringDecoder supports three encoding schemes, each with increasing complexity. The decoder type is stored in the `DecoderFunction` object's `type` field.

### Decoder Type Enum

| Type | Enum Value | Description | Additional Data |
|------|------------|-------------|-----------------|
| SIMPLE | `DecoderFunctionType.SIMPLE` | Direct array indexing with optional offset | None |
| BASE64 | `DecoderFunctionType.BASE64` | Base64 decoding with custom 65-character charset | `charset: string` |
| RC4 | `DecoderFunctionType.RC4` | RC4 decryption with custom charset and key | `charset: string` |

**Sources:** [src/context.ts:25-52]()

### Simple Decoder

Simple decoders directly access the string array with an index and offset calculation:

```
decoded = stringArray[index + offset]
```

The `offset` is extracted from the decoder function's binary expression that modifies the index parameter.

**Sources:** [src/transformers/stringdecoder.ts:187-194](), [src/transformers/stringdecoder.ts:437-443]()

### Base64 Decoder

Base64 decoders first retrieve the encoded string from the array, then decode it using a custom 65-character charset (64 characters + padding):

```
encoded = stringArray[index + offset]
decoded = util_b64_decode(charset, encoded)
```

The charset is extracted from a string literal in the decoder function body.

**Sources:** [src/transformers/stringdecoder.ts:195-209](), [src/transformers/stringdecoder.ts:50-66](), [src/transformers/stringdecoder.ts:519-532]()

### RC4 Decoder

RC4 decoders use symmetric encryption with a key parameter. The encoded string is Base64-decoded first, then RC4-decrypted:

```
encoded = stringArray[index + offset]
base64Decoded = util_b64_decode(charset, encoded)
decoded = util_rc4_decode(charset, base64Decoded, key)
```

**Sources:** [src/transformers/stringdecoder.ts:210-225](), [src/transformers/stringdecoder.ts:67-97](), [src/transformers/stringdecoder.ts:533-558]()

---

## String Array Discovery

String arrays come in two forms: function-wrapped arrays and direct array declarations. The `stringsFinder` method handles both patterns.

```mermaid
graph TB
    subgraph "StringArrayType.FUNCTION Pattern"
        FD["FunctionDeclaration<br/>with specific schema"]
        VD1["VariableDeclaration<br/>array = [...]"]
        AE1["AssignmentExpression<br/>fn = function() { return array }"]
        RS1["ReturnStatement<br/>return array"]
        
        FD --> VD1
        FD --> AE1
        FD --> RS1
    end
    
    subgraph "StringArrayType.ARRAY Pattern"
        VD2["VariableDeclaration<br/>identifier already tracked"]
        INIT["init: ArrayExpression<br/>with string literals"]
        
        VD2 --> INIT
    end
    
    FD --> SA1["StringArray<br/>type: FUNCTION"]
    VD2 --> SA2["StringArray<br/>type: ARRAY"]
    
    SA1 --> CTX["context.stringArrays[]"]
    SA2 --> CTX
```

**Sources:** [src/transformers/stringdecoder.ts:229-326](), [src/context.ts:79-88]()

### Function-Wrapped String Arrays

Function-wrapped arrays follow this pattern (identified in [src/transformers/stringdecoder.ts:274-323]()):

1. A `FunctionDeclaration` with exactly 3 statements in the body
2. First statement: `VariableDeclaration` with an `ArrayExpression` of string literals
3. Second statement: `AssignmentExpression` that assigns the function to itself, returning the array
4. Third statement: `ReturnStatement` returning the array variable

The function identifier becomes the `StringArray.identifier`, and the array elements are extracted as `StringArray.strings`.

**Sources:** [src/transformers/stringdecoder.ts:274-323]()

### Direct Array Declarations

Direct arrays are discovered after decoder functions are identified. The decoder function references a string array identifier, which is then searched for in variable declarations [src/transformers/stringdecoder.ts:231-271]().

The search requires:
1. A `VariableDeclaration` where the identifier matches a tracked `StringArray` with `type: ARRAY`
2. An `init` of type `ArrayExpression`
3. All elements are string literals

**Sources:** [src/transformers/stringdecoder.ts:231-271](), [src/transformers/stringdecoder.ts:413-425]()

---

## Decoder Function Discovery

The `funcFinder` method identifies decoder functions by matching a specific AST pattern. Decoder functions have complex logic for offset calculation and optional Base64/RC4 decoding.

```mermaid
graph TD
    FD["FunctionDeclaration<br/>node.id.name = identifier"]
    
    subgraph "Required Body Structure"
        B1["body[0]: VariableDeclaration<br/>OR length === 1"]
        B2["body[N-1]: ReturnStatement<br/>with SequenceExpression OR CallExpression"]
        AE["AssignmentExpression<br/>fn = FunctionExpression"]
    end
    
    subgraph "FunctionExpression Body"
        FE1["body[0]: ExpressionStatement<br/>AssignmentExpression with BinaryExpression"]
        FE2["body[1]: VariableDeclaration<br/>MemberExpression to string array"]
        FE3["body[2+]: Optional IfStatement<br/>for Base64/RC4 detection"]
    end
    
    subgraph "Offset Calculation"
        BX["BinaryExpression<br/>index +/- offset"]
        CALC["literalOrUnaryExpressionToNumber()"]
        OFF["offset = value<br/>* -1 if operator === '-'"]
    end
    
    FD --> B1
    FD --> B2
    B2 --> AE
    AE --> FE1
    AE --> FE2
    AE --> FE3
    
    FE1 --> BX
    BX --> CALC
    CALC --> OFF
    
    OFF --> DF["DecoderFunction<br/>type: SIMPLE/BASE64/RC4"]
    FE2 --> DF
    FE3 --> DF
    
    DF --> CTX2["context.stringDecoders[]"]
```

**Sources:** [src/transformers/stringdecoder.ts:328-578]()

### Offset Extraction

The offset is calculated from a `BinaryExpression` in the first statement of the decoder's inner function [src/transformers/stringdecoder.ts:427-443]():

```
body[0].expression.right // BinaryExpression: index +/- literal
```

The right operand is converted to a number using `literalOrUnaryExpressionToNumber`. If the operator is `'-'`, the offset is negated.

**Sources:** [src/transformers/stringdecoder.ts:427-443]()

### Base64 and RC4 Detection

If the function body has 3+ statements and contains an `IfStatement` at position 2, the consequent block is examined for encoding logic [src/transformers/stringdecoder.ts:454-560]():

- **Base64**: A single `VariableDeclaration` with a `FunctionExpression` containing a 65-character charset string literal
- **RC4**: Two `VariableDeclaration` statements with `FunctionExpression` values (Base64 + RC4 functions), both containing the same 65-character charset

The charset is extracted from `fxb[0].declarations[0].init.value` where `fxb` is the function expression's body.

**Sources:** [src/transformers/stringdecoder.ts:454-560]()

---

## Reference Resolution

Many obfuscated scripts create wrapper functions or variable aliases to decoder functions. The StringDecoder tracks these references to ensure all decoder calls are resolved.

### Reference Data Structures

```mermaid
graph LR
    subgraph "DecoderFunction"
        DF_ID["identifier: string"]
        DF_SA["stringArrayIdentifier: string"]
        DF_TYPE["type: DecoderFunctionType"]
        DF_OFF["offset: number"]
        DF_IDX["indexArgument: number"]
        DF_KEY["keyArgument: number"]
    end
    
    subgraph "DecoderReference"
        DR_ID["identifier: string<br/>alias name"]
        DR_REAL["realIdentifier: string<br/>points to decoder or another ref"]
        DR_OFF["additionalOffset: number"]
        DR_IDX["indexArgument?: number"]
        DR_KEY["keyArgument?: number"]
    end
    
    DR_REAL -.->|"references"| DF_ID
    DR_REAL -.->|"or references"| DR_ID
```

**Sources:** [src/context.ts:31-62]()

### Variable Reference Pattern

The `varReferenceFinder` method identifies variable aliases [src/transformers/stringdecoder.ts:898-937]():

```
const alias = decoderFunction;
```

This creates a `DecoderReference` with:
- `identifier`: The alias name
- `realIdentifier`: The decoder function identifier
- `additionalOffset`: 0

The method runs iteratively until no new references are found [src/transformers/stringdecoder.ts:1109-1111]().

**Sources:** [src/transformers/stringdecoder.ts:898-937]()

### Function Reference Pattern

The `fnReferenceFinder` method identifies wrapper functions [src/transformers/stringdecoder.ts:940-1052]():

```
function wrapper(a, b) {
  return decoderFunction(a + offset, b);
}
```

This extracts:
- Argument position remapping (`indexArgument`, `keyArgument`)
- Additional offset from `BinaryExpression` in arguments
- Chain resolution through parent references

The method analyzes the `CallExpression` arguments to detect `BinaryExpression` patterns that add/subtract offsets from parameters [src/transformers/stringdecoder.ts:1001-1021]().

**Sources:** [src/transformers/stringdecoder.ts:940-1052]()

### Reference Chain Resolution

During decoding, references can chain multiple levels deep. The `util_decode` method resolves these chains [src/transformers/stringdecoder.ts:99-160]():

1. Look up the identifier in `stringDecoders` array
2. If not found, look up in `stringDecoderReferences` array
3. If reference found, follow the `realIdentifier` chain, accumulating offsets
4. Continue until a `DecoderFunction` is found

**Sources:** [src/transformers/stringdecoder.ts:99-160]()

---

## Array Shifting (Push/Shift IIFEs)

Obfuscators often include an IIFE (Immediately Invoked Function Expression) that rotates the string array using `push` and `shift` operations. This makes static analysis harder by changing array indices.

### Push/Shift Pattern Detection

Two finder methods handle different IIFE patterns:

```mermaid
graph TD
    subgraph "shiftFinder Pattern"
        CE1["CallExpression<br/>callee: FunctionExpression<br/>args: [Identifier, Literal]"]
        LOOP1["ForStatement OR WhileStatement"]
        TRY1["TryStatement<br/>with specific body structure"]
        BC1["breakCond: number<br/>from args[1].value"]
        PIC1["parseIntChain: BinaryExpression<br/>complex calculation"]
    end
    
    subgraph "shiftFinder2 Pattern"
        CE2["CallExpression<br/>callee: FunctionExpression"]
        PUSH["ExpressionStatement<br/>stringArray.push(stringArray.shift())"]
        IF["IfStatement<br/>with BinaryExpression test"]
        BC2["breakCond: number<br/>from test literal"]
        PIC2["BinaryExpression<br/>other side of test"]
    end
    
    CE1 --> CALC["calcShift(context, breakCond,<br/>stringArrayIdent, parseIntChain)"]
    CE2 --> CALC
    
    CALC --> ITER["Iterative Simulation<br/>max = stringArray.length * 2"]
    ITER --> SHIFT["stringArray.push(stringArray.shift())"]
    SHIFT --> EVAL["Evaluate parseIntChain<br/>using Simplify.math()"]
    EVAL --> CHECK{"value === breakCond?"}
    CHECK -->|No| SHIFT
    CHECK -->|Yes| DONE["Array rotation complete"]
```

**Sources:** [src/transformers/stringdecoder.ts:675-773](), [src/transformers/stringdecoder.ts:775-895]()

### Shift Calculation Algorithm

The `calcShift` method simulates the push/shift loop [src/transformers/stringdecoder.ts:581-672]():

1. Clone the `parseIntChain` BinaryExpression
2. Rotate the string array: `push(shift())`
3. Walk the cloned expression, replacing decoder `CallExpression` nodes with their decoded integer values
4. Use `Simplify.math()` to evaluate the expression
5. Check if the result equals `breakCond`
6. Repeat until match or `maxLoops` exceeded (2× array length)

**CallExpression Replacement Logic [src/transformers/stringdecoder.ts:611-656]()**:
- Find `parseInt(decoderCall(...))` patterns
- Convert arguments to array using `literals_to_arg_array`
- Call `util_decode` to get decoded string
- Parse the string to integer
- Replace node with `Literal` or `Identifier: "NaN"`

**Sources:** [src/transformers/stringdecoder.ts:581-672]()

---

## Decoding and Replacement

The `decoder` method is the final phase. It walks the AST, finds all `CallExpression` nodes that match decoder function patterns, decodes them, and replaces them with string `Literal` nodes.

### Decoding Process Flow

```mermaid
graph TD
    WALK["walk(context.ast)"]
    
    WALK --> CE["CallExpression node"]
    
    CE --> CHECK1{"callee is Identifier?"}
    CHECK1 -->|No| SKIP
    
    CHECK1 -->|Yes| CHECK2{"1-5 arguments?"}
    CHECK2 -->|No| SKIP
    
    CHECK2 -->|Yes| CHECK3{"All args are<br/>Literal or UnaryExpression?"}
    CHECK3 -->|No| SKIP
    
    CHECK3 -->|Yes| DECODE["literals_to_arg_array(args)"]
    DECODE --> UTIL["util_decode(context, callee.name, args)"]
    
    UTIL --> LOOKUP["Look up in stringDecoders<br/>OR stringDecoderReferences"]
    LOOKUP --> CHAIN["Resolve reference chain"]
    CHAIN --> DECODE_TYPE{"Decoder Type?"}
    
    DECODE_TYPE -->|SIMPLE| SIMPLE["getString(context, identifier,<br/>index, offset)"]
    DECODE_TYPE -->|BASE64| BASE64["getString() then<br/>util_b64_decode(charset, str)"]
    DECODE_TYPE -->|RC4| RC4["getString() then<br/>util_rc4_decode(charset, str, key)"]
    
    SIMPLE --> REPLACE["sp<Literal>(node, {<br/>type: 'Literal',<br/>value: decodedString<br/>})"]
    BASE64 --> REPLACE
    RC4 --> REPLACE
    
    CHECK1 -->|No| SKIP[Skip node]
    CHECK2 -->|No| SKIP
    CHECK3 -->|No| SKIP
```

**Sources:** [src/transformers/stringdecoder.ts:1055-1104]()

### Call Expression Validation

The decoder validates each `CallExpression` [src/transformers/stringdecoder.ts:1059-1075]():

| Check | Condition |
|-------|-----------|
| Callee Type | Must be `Identifier` |
| Argument Count | 1-5 arguments (0 or >5 rejected) |
| Argument Types | All arguments must be `Literal` or `UnaryExpression` (numeric or string) |
| No Spread | `SpreadElement` arguments are rejected |
| Not parseInt | `parseInt` calls are explicitly skipped |

**Sources:** [src/transformers/stringdecoder.ts:1059-1079]()

### String Retrieval and Decoding

The `getString` method retrieves the string from the array [src/transformers/stringdecoder.ts:162-185]():

```
stringArray.strings[index + offset]
```

For Base64 and RC4 decoders, the retrieved string is passed through the appropriate decoding function:
- **Base64**: `util_b64_decode(charset, encodedString)`
- **RC4**: First Base64 decode, then `util_rc4_decode(charset, base64Decoded, key)`

**Sources:** [src/transformers/stringdecoder.ts:162-225]()

---

## Context State Management

The StringDecoder populates several arrays in the `Context` object, which serve as a knowledge base for the decoding phase.

### Context State Structure

| Field | Type | Purpose |
|-------|------|---------|
| `stringArrays` | `StringArray[]` | All discovered string arrays (function and direct) |
| `stringDecoders` | `DecoderFunction[]` | All discovered decoder functions with metadata |
| `stringDecoderReferences` | `DecoderReference[]` | All variable and function aliases to decoders |
| `shiftedArrays` | `number` | Counter of how many arrays were shifted |

**Sources:** [src/context.ts:94-97]()

### StringArray Interface

```typescript
interface StringArray {
  identifier: string;        // Function or variable name
  type: StringArrayType;     // FUNCTION or ARRAY
  strings: string[];         // The actual string values
}
```

**Sources:** [src/context.ts:84-88]()

### DecoderFunction Interface

```typescript
interface DecoderFunction {
  identifier: string;              // Function name
  stringArrayIdentifier: string;   // Which array this decodes from
  type: DecoderFunctionType;       // SIMPLE, BASE64, or RC4
  offset: number;                  // Offset applied to index
  indexArgument: number;           // Which param is the index (usually 0)
  keyArgument: number;             // Which param is the key (usually 1)
}
```

For Base64 and RC4 types, additional fields exist:
- `DecoderFunctionBase64`: adds `charset: string`
- `DecoderFunctionRC4`: adds `charset: string`

**Sources:** [src/context.ts:31-52]()

### DecoderReference Interface

```typescript
interface DecoderReference {
  identifier: string;          // Alias name
  realIdentifier: string;      // Points to decoder or another reference
  additionalOffset: number;    // Extra offset from wrapper logic
  indexArgument?: number;      // Remapped index param position
  keyArgument?: number;        // Remapped key param position
}
```

**Sources:** [src/context.ts:54-62]()

---

## Transform Method Execution Order

The `transform` method orchestrates all discovery and decoding phases in a specific sequence designed to handle interdependencies.

```mermaid
graph TD
    START["transform(context)"]
    
    START --> SF1["stringsFinder(context)"]
    SF1 --> FF["funcFinder(context)"]
    FF --> SF2["stringsFinder(context)<br/>second pass"]
    
    SF2 --> VRF["varReferenceFinder(context)"]
    VRF --> VRF_LOOP{"New refs found?"}
    VRF_LOOP -->|Yes| VRF
    VRF_LOOP -->|No| FRF
    
    FRF["fnReferenceFinder(context)"]
    FRF --> FRF_LOOP{"New refs found?"}
    FRF_LOOP -->|Yes| FRF
    FRF_LOOP -->|No| SHIFT
    
    SHIFT["shiftFinder(context)"]
    SHIFT --> SHIFT2["shiftFinder2(context)"]
    SHIFT2 --> DEC["decoder(context)"]
    
    DEC --> LOG["Log results:<br/>shiftedArrays count<br/>stringArrays length"]
    LOG --> END["Transform complete"]
```

**Sources:** [src/transformers/stringdecoder.ts:1106-1124]()

### Phase Rationale

1. **stringsFinder → funcFinder → stringsFinder**: The first `stringsFinder` discovers function-wrapped arrays. `funcFinder` then identifies decoders that reference direct arrays (type `ARRAY`). The second `stringsFinder` locates these direct array declarations.

2. **Iterative Reference Finding**: Both `varReferenceFinder` and `fnReferenceFinder` run in loops because references can chain. A wrapper function might reference another wrapper before reaching the actual decoder.

3. **Shift Finders Last**: Array shifting must happen after all decoder metadata is collected, as the shift calculation needs to call `util_decode`.

4. **Decoder Last**: The decoder phase requires complete knowledge of all arrays, decoders, and references to successfully resolve every call.

**Sources:** [src/transformers/stringdecoder.ts:1106-1124]()

---

## Integration with Pipeline

The StringDecoder runs early in the deobfuscation pipeline (Phase 2) because many subsequent transformers depend on decoded strings. Before StringDecoder, simple expression simplification runs. After StringDecoder, more aggressive transformations become possible.

### Pipeline Position

```mermaid
graph LR
    S1["Phase 1:<br/>Simplify<br/>MemberExpressionCleaner<br/>LiteralMap<br/>DeadCode<br/>Demangle"]
    
    SD["Phase 2:<br/>StringDecoder<br/>(THIS TRANSFORMER)"]
    
    S2["Phase 3:<br/>Simplify<br/>MemberExpressionCleaner<br/>Desequence<br/>ControlFlow"]
    
    S1 --> SD
    SD --> S2
    
    style SD fill:#ffffff,stroke:#333333,stroke-width:3px
```

**Sources:** Reference to pipeline described in high-level architecture diagrams

### Enabling Downstream Transformations

String decoding unlocks several critical downstream capabilities:

- **ControlFlow**: Control flow storage objects use string keys. Decoded strings reveal the correct keys for deflattening.
- **LiteralMap**: Object properties accessed via decoded strings can now be inlined.
- **Simplify**: Conditional expressions that compare decoded strings can be evaluated.
- **DeadCode**: Unreachable branches guarded by decoded string comparisons can be removed.

**Sources:** Conceptual understanding from overall system architecture

---

## Garbage Removal

When `context.removeGarbage` is enabled (default: true), the StringDecoder marks discovered AST nodes for removal by setting their `type` to `'EmptyStatement'`.

### Removed Node Types

| Discovery Phase | Removed Nodes |
|----------------|---------------|
| `stringsFinder` | `VariableDeclarator` nodes containing string arrays (function-wrapped) |
| `stringsFinder` | `FunctionDeclaration` nodes containing function-wrapped string arrays |
| `funcFinder` | `FunctionDeclaration` nodes containing decoder functions |
| `varReferenceFinder` | `VariableDeclarator` nodes containing decoder aliases |
| `fnReferenceFinder` | `FunctionDeclaration` nodes containing wrapper functions |
| `shiftFinder` | `ExpressionStatement` nodes containing push/shift IIFEs |
| `shiftFinder2` | `ExpressionStatement` nodes containing push/shift IIFEs |

The `EmptyStatement` nodes are later filtered out by the `filterEmptyStatements` helper function or skipped during code generation.

**Sources:** [src/transformers/stringdecoder.ts:313-315](), [src/transformers/stringdecoder.ts:563-565](), [src/transformers/stringdecoder.ts:748-749](), [src/transformers/stringdecoder.ts:923-933](), [src/transformers/stringdecoder.ts:1034-1036]()

---

## Error Handling

The StringDecoder includes several error handling mechanisms to provide useful diagnostic information when decoding fails.

### Common Error Scenarios

| Error Type | Cause | Thrown By |
|------------|-------|-----------|
| `TypeError: Failed to decode ${identifier}, no decoder` | Identifier not found in decoders or references | `util_decode` [src/transformers/stringdecoder.ts:139]() |
| `Error: Failed to find string decoder` | Decoder identifier not found in context | `getString` [src/transformers/stringdecoder.ts:172-174]() |
| `Error: Failed to find string array` | String array identifier not found in context | `getString` [src/transformers/stringdecoder.ts:179-182]() |
| `TypeError: Invalid decoder function type` | Unknown decoder type enum value | `util_decode` [src/transformers/stringdecoder.ts:158]() |
| `Error: Push/shift calculation failed` | Loop iteration exceeded max without finding break condition | `calcShift` [src/transformers/stringdecoder.ts:600-602]() |
| `Error: Failed to find string array for push/shift calc` | Referenced string array not in context | `shiftFinder` [src/transformers/stringdecoder.ts:742-744]() |

**Sources:** [src/transformers/stringdecoder.ts:99-160](), [src/transformers/stringdecoder.ts:162-185](), [src/transformers/stringdecoder.ts:581-672](), [src/transformers/stringdecoder.ts:675-773]()

### Silent Failures

The decoder phase catches certain errors silently [src/transformers/stringdecoder.ts:1087-1090]():

```typescript
catch (err: any) {
  if (err.toString().includes('no decoder')) return
  throw err
}
```

This allows the transformer to skip `CallExpression` nodes that are not decoder calls without failing the entire transformation.

**Sources:** [src/transformers/stringdecoder.ts:1087-1090]()

---

# Page: ControlFlow Transformer

# ControlFlow Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/transformers/controlflow.ts](src/transformers/controlflow.ts)
- [src/util/helpers.ts](src/util/helpers.ts)

</details>



The ControlFlow transformer reverses control flow flattening obfuscation, a technique where program logic is dispersed across storage objects and switch statements are used to shuffle execution order. This transformer reconstructs the original program structure by identifying Control Flow Storage Nodes (CFSN), replacing proxy function calls with their actual implementations, and deflattening switch/while control flow patterns.

For string-related obfuscation reversal, see [StringDecoder Transformer](#4.2). For expression simplification that often follows control flow restoration, see [Simplify Transformer](#4.4).

## Overview

The ControlFlow transformer operates in four distinct phases:

1. **Empty Object Population**: Consolidates object property assignments into object literal declarations
2. **Storage Node Discovery**: Identifies Control Flow Storage Nodes containing functions and literals
3. **Proxy Replacement**: Replaces member expressions and call expressions with their actual values
4. **Control Flow Deflattening**: Reconstructs original execution order from flattened switch/while patterns

Sources: [src/transformers/controlflow.ts:26-439]()

## Control Flow Storage Nodes (CFSN)

Control Flow Storage Nodes are objects that contain obfuscated functions and literal values, typically with 5-character identifiers as keys. These nodes serve as central storage for program logic that has been extracted and dispersed during obfuscation.

```mermaid
graph TB
    subgraph "CFSN Structure"
        CFSN["ControlFlowStorage"]
        
        Identifier["identifier: string<br/>Original variable name"]
        Aliases["aliases: string[]<br/>All variable names<br/>referencing this CFSN"]
        Functions["functions: ControlFlowFunction[]<br/>Stored function expressions"]
        Literals["literals: ControlFlowLiteral[]<br/>Stored literal values"]
        
        CFSN --> Identifier
        CFSN --> Aliases
        CFSN --> Functions
        CFSN --> Literals
    end
    
    subgraph "Function Entry"
        FuncIdent["identifier: string<br/>5-char key"]
        FuncNode["node: FunctionExpression<br/>Actual function"]
        
        Functions --> FuncIdent
        Functions --> FuncNode
    end
    
    subgraph "Literal Entry"
        LitIdent["identifier: string<br/>5-char key"]
        LitValue["value: string | number<br/>Actual value"]
        
        Literals --> LitIdent
        Literals --> LitValue
    end
```

**CFSN Structure in Context**

The `ControlFlowStorage` interface defines the structure stored in `context.controlFlowStorageNodes`, indexed by block ID:

| Field | Type | Purpose |
|-------|------|---------|
| `identifier` | `string` | Original variable name of the storage object |
| `aliases` | `string[]` | All variable names that reference this storage object |
| `functions` | `ControlFlowFunction[]` | Array of stored function expressions with 5-char keys |
| `literals` | `ControlFlowLiteral[]` | Array of stored literal values with 5-char keys |

Sources: [src/context.ts:64-77](), [src/transformers/controlflow.ts:61-67]()

## Transformation Pipeline

The ControlFlow transformer executes four sequential operations through its `transform` method:

```mermaid
flowchart TD
    Start["transform(context)"] --> PopulateEmpty["populateEmptyObjects(context)<br/>Consolidate object assignments"]
    
    PopulateEmpty --> FindStorage["findStorageNode(context)<br/>Identify CFSN patterns"]
    
    FindStorage --> FindAliases["findStorageNodeAliases(context)<br/>Track all references<br/>(called internally)"]
    
    FindAliases --> Replace["replacer(context)<br/>Replace member expressions<br/>and call expressions"]
    
    Replace --> Deflatten["deflatten(context)<br/>Reconstruct control flow"]
    
    Deflatten --> End["Complete"]
    
    subgraph "State Updates"
        UpdateCFSN["context.controlFlowStorageNodes<br/>populated"]
        UpdateAST["context.ast<br/>modified"]
    end
    
    FindStorage --> UpdateCFSN
    Replace --> UpdateAST
    Deflatten --> UpdateAST
```

Sources: [src/transformers/controlflow.ts:434-438]()

## Phase 1: Empty Object Population

This phase identifies empty object declarations and consolidates subsequent property assignments into the object literal itself, making storage nodes easier to detect.

### Pattern Recognition

```mermaid
graph LR
    Before["var obj = {};<br/>obj.abcde = function() {...};<br/>obj.fghij = 'value';"]
    
    Transform["populateEmptyObjects"]
    
    After["var obj = {<br/>  abcde: function() {...},<br/>  fghij: 'value'<br/>};"]
    
    Before --> Transform
    Transform --> After
```

### Implementation Details

The `populateEmptyObjects` method:

1. Walks all `BlockStatement` nodes in the AST
2. Finds `VariableDeclarator` nodes with empty `ObjectExpression` initializers
3. Searches the same block for `AssignmentExpression` statements that set properties on the object
4. Converts each assignment into a `Property` node added to the object literal
5. Removes the assignment statements by marking them as `EmptyStatement`

**Key Code Structures:**

- Object name identification: [src/transformers/controlflow.ts:76-81]()
- Assignment detection: [src/transformers/controlflow.ts:87-99]()
- Property creation: [src/transformers/controlflow.ts:101-112]()
- Statement removal: [src/transformers/controlflow.ts:115]()

Sources: [src/transformers/controlflow.ts:69-127]()

## Phase 2: Storage Node Discovery

This phase identifies objects that match the CFSN pattern and extracts their functions and literals into the context.

### CFSN Detection Criteria

A valid CFSN must satisfy all conditions:

```mermaid
graph TD
    Start["VariableDeclarator"] --> IsIdent{"id is Identifier?"}
    IsIdent -->|No| Reject[Reject]
    IsIdent -->|Yes| IsObj{"init is ObjectExpression?"}
    
    IsObj -->|No| Reject
    IsObj -->|Yes| HasProps{"properties.length > 0?"}
    
    HasProps -->|No| Reject
    HasProps -->|Yes| CheckProps{"All properties are:<br/>- FunctionExpression or Literal<br/>- Key is Identifier or Literal<br/>- Key length == 5 chars?"}
    
    CheckProps -->|No| Reject
    CheckProps -->|Yes| Accept["Accept as CFSN"]
    
    Accept --> Extract["Extract functions and literals<br/>Store in context.controlFlowStorageNodes"]
```

### Storage Node Structure Mapping

When a CFSN is found, the transformer:

1. Creates a `ControlFlowStorage` object with the identifier name
2. Iterates through all properties in the object
3. For each property:
   - If value is `Literal`: adds to `cfsn.literals` array
   - If value is `FunctionExpression`: validates structure and adds to `cfsn.functions` array
4. Stores the CFSN in `context.controlFlowStorageNodes` keyed by block ID
5. Optionally removes the declaration if `context.removeGarbage` is true

**Function Expression Validation:**

Functions stored in CFSN must:
- Have exactly one statement in the body (after filtering empty statements)
- Be a `ReturnStatement`
- Be a valid `FunctionExpression`

Sources: [src/transformers/controlflow.ts:131-239](), [src/transformers/controlflow.ts:148-158]()

### Alias Discovery

After finding storage nodes, the transformer identifies aliases (variables assigned to reference the CFSN):

```mermaid
graph LR
    Original["var _0x1234 = {<br/>  abcde: function() {...}<br/>};"]
    
    Alias1["var _0x5678 = _0x1234;"]
    Alias2["var _0x9abc = _0x5678;"]
    
    Original --> Alias1
    Alias1 --> Alias2
    
    Storage["cfsn.aliases = [<br/>  '_0x1234',<br/>  '_0x5678',<br/>  '_0x9abc'<br/>]"]
    
    Original -.-> Storage
    Alias1 -.-> Storage
    Alias2 -.-> Storage
```

The `findStorageNodeAliases` method tracks all variable declarations where the initializer is an identifier already in the `aliases` array, expanding the list of valid references to the CFSN.

Sources: [src/transformers/controlflow.ts:241-276]()

## Phase 3: Proxy Replacement

This phase replaces all references to CFSN properties with their actual values or inlined function calls.

### Replacement Strategy

```mermaid
flowchart TD
    Walk["Walk AST for<br/>MemberExpression and<br/>CallExpression nodes"]
    
    CheckBlock["Get CFSN for<br/>current BlockStatement"]
    
    Walk --> CheckBlock
    
    CheckBlock -->|No CFSN| Skip["Skip"]
    CheckBlock -->|CFSN found| CheckMember{"Is MemberExpression?"}
    
    CheckMember -->|Yes| CheckLiteral{"Property key in<br/>cfsn.literals?"}
    CheckMember -->|No| CheckCall{"Is CallExpression with<br/>MemberExpression callee?"}
    
    CheckLiteral -->|Yes| ReplaceLit["Replace with Literal node<br/>containing actual value"]
    CheckLiteral -->|No| Skip
    
    CheckCall -->|Yes| CheckFunc{"Property key in<br/>cfsn.functions?"}
    CheckCall -->|No| Skip
    
    CheckFunc -->|Yes| ReplaceFunc["Call translateCallExp<br/>Inline function body<br/>with arguments substituted"]
    CheckFunc -->|No| Skip
```

### Function Translation Mechanism

The `translateCallExp` method performs inline expansion of stored functions:

**Input Pattern:**
```javascript
_0x1234.abcde(arg1, arg2)
```

Where `_0x1234.abcde` is a stored function:
```javascript
function(p1, p2) {
  return p1 + p2;
}
```

**Translation Process:**

1. Validates function structure (single return statement, identifier parameters)
2. Creates parameter-to-argument mapping
3. Deep copies the return expression
4. Walks the copied expression, replacing parameter identifiers with actual arguments
5. Returns the substituted expression to replace the call expression

Sources: [src/transformers/controlflow.ts:32-59](), [src/transformers/controlflow.ts:278-327]()

## Phase 4: Control Flow Deflattening

This phase reconstructs the original execution order from obfuscated switch/while control flow patterns.

### Flattened Control Flow Pattern

Obfuscators flatten control flow into this structure:

```mermaid
graph TB
    VarDecls["Variable Declarations:<br/>var shuffle = 'a|b|c|d'.split('|');<br/>var index = 0;"]
    
    While["while (true)"]
    Switch["switch (shuffle[index++])"]
    
    VarDecls --> While
    While --> Switch
    
    Switch --> CaseA["case 'a':<br/>  statements...<br/>  continue;"]
    Switch --> CaseB["case 'b':<br/>  statements...<br/>  continue;"]
    Switch --> CaseC["case 'c':<br/>  statements...<br/>  continue;"]
    Switch --> CaseD["case 'd':<br/>  statements...<br/>  continue;"]
    
    CaseA --> While
    CaseB --> While
    CaseC --> While
    CaseD --> While
```

### Deflattening Algorithm

The `deflatten` method reverses this pattern:

1. **Pattern Detection**: Identifies `while(true)` containing `switch` on `shuffleArray[index++]`
2. **Variable Extraction**: 
   - Finds shuffle array declaration (string split into array)
   - Finds index variable declaration (starting index)
3. **Execution Order Reconstruction**:
   - Iterates through shuffle array starting at the initial index
   - For each element, finds the corresponding switch case
   - Extracts consequent statements (excluding `continue`)
4. **Structure Replacement**: Replaces the entire while/switch structure with flattened statements in original order

**Pattern Matching Details:**

| Component | Required Pattern |
|-----------|------------------|
| While Loop | Test: `Literal(true)` |
| Switch Discriminant | `MemberExpression`: `shuffleId[indexId++]` |
| Update Expression | Operator: `++`, Prefix: `false` |
| Shuffle Array Init | `'string'.split('separator')` call |
| Index Init | Numeric literal |

Sources: [src/transformers/controlflow.ts:329-432]()

### Deflattening Example

**Before:**
```javascript
var _0x1a2b = '3|1|0|2'.split('|'), _0x3c4d = 0;
while (true) {
  switch (_0x1a2b[_0x3c4d++]) {
    case '0': console.log('third'); continue;
    case '1': console.log('second'); continue;
    case '2': console.log('fourth'); continue;
    case '3': console.log('first'); continue;
  }
}
```

**After:**
```javascript
console.log('first');
console.log('second');
console.log('third');
console.log('fourth');
```

The algorithm:
1. Extracts `_0x1a2b = ['3', '1', '0', '2']` and `_0x3c4d = 0`
2. Iterates: indices 0→'3', 1→'1', 2→'0', 3→'2'
3. Collects case bodies in execution order
4. Replaces while statement with ordered statements

Sources: [src/transformers/controlflow.ts:356-427]()

## Integration with Context

The ControlFlow transformer interacts with the `Context` object through the `controlFlowStorageNodes` map:

```mermaid
graph TB
    Context["Context"]
    CFSNMap["controlFlowStorageNodes:<br/>Map&lt;BlockId, ControlFlowStorage&gt;"]
    
    Context --> CFSNMap
    
    subgraph "Populated by ControlFlow"
        Find["findStorageNode()<br/>Creates CFSN entries"]
        Alias["findStorageNodeAliases()<br/>Adds aliases"]
    end
    
    subgraph "Consumed by ControlFlow"
        Replace["replacer()<br/>Reads CFSN to replace<br/>proxy calls"]
    end
    
    Find --> CFSNMap
    Alias --> CFSNMap
    CFSNMap --> Replace
    
    subgraph "Block ID Scoping"
        GetBlock["getBlockId(node)<br/>Generates unique block identifier"]
        GetStorage["getStorageNode(context, node)<br/>Retrieves CFSN for block"]
    end
    
    GetBlock --> CFSNMap
    CFSNMap --> GetStorage
```

**Storage Keying Strategy:**

Each CFSN is stored using a block ID generated from the `BlockStatement` node. This ensures that storage nodes are scoped to their containing block, preventing collisions and enabling accurate replacement within the correct scope.

Sources: [src/context.ts:99](), [src/transformers/controlflow.ts:61-67]()

## Key Methods and Their Responsibilities

| Method | Responsibility | AST Modification |
|--------|---------------|------------------|
| `populateEmptyObjects` | Consolidate object property assignments | Yes - converts assignments to object properties |
| `findStorageNode` | Identify and catalog CFSN patterns | Yes - optionally removes declarations |
| `findStorageNodeAliases` | Track variable aliases to storage nodes | Yes - removes alias declarations |
| `replacer` | Replace proxy references with actual values | Yes - replaces member/call expressions |
| `deflatten` | Reconstruct linear control flow | Yes - replaces while/switch with linear statements |
| `translateCallExp` | Inline stored function with arguments | No - helper for creating replacement nodes |
| `getStorageNode` | Retrieve CFSN for a block | No - read-only context access |

Sources: [src/transformers/controlflow.ts:26-439]()

## Usage in Deobfuscation Pipeline

The ControlFlow transformer is typically executed in Phase 3 of the deobfuscation pipeline (Post-String Cleanup), after `StringDecoder` has resolved string references. This ordering is critical because:

1. String decoder often reveals literal values used in CFSN
2. Control flow deflattening may depend on resolved string values in switch cases
3. Subsequent `Simplify` passes benefit from restored control flow structure

The transformer is instantiated in the context build process:

```
case 'controlflow':
  transformers.push(new ControlFlow(opt))
```

Sources: [src/context.ts:136-138]()

## Implementation Notes

**Type Safety:**
- Extensive use of type guards from `Guard` module ensures safe AST manipulation
- Parameter validation in `translateCallExp` prevents malformed substitutions

**Garbage Removal:**
- Controlled by `context.removeGarbage` flag
- Declarations are removed by filtering `VariableDeclaration.declarations` arrays
- Empty `VariableDeclaration` nodes converted to `EmptyStatement` for safe removal

**Error Handling:**
- Function validation throws `TypeError` for invalid CFSN structures
- Early returns prevent partial transformations when patterns don't fully match

**Immutability:**
- Uses `immutate()` helper for deep copying AST nodes before modification
- Prevents unintended side effects during function inlining

Sources: [src/transformers/controlflow.ts:1-439](), [src/util/helpers.ts:4-7]()

---

# Page: Simplify Transformer

# Simplify Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/transformers/simplify.ts](src/transformers/simplify.ts)

</details>



## Purpose and Scope

The Simplify transformer performs expression evaluation and code normalization to reduce obfuscated code complexity. It executes 10+ distinct simplification passes that evaluate constant expressions, normalize code structures, and inline simple proxy functions. This transformer is a critical component of the deobfuscation pipeline with an importance rating of 14.46.

For information about the transformer base architecture, see [Transformer Base Class](#4.1). For control flow transformations (switch/while deflattening), see [ControlFlow Transformer](#4.3). For constant propagation from object literals, see [LiteralMap Transformer](#4.5).

**Sources:** [src/transformers/simplify.ts:1-411](), [src/context.ts:16-16]()

## Transformer Architecture

The `Simplify` class extends `Transformer<SimplifyOptions>` and implements the abstract `transform` method. Unlike transformers that require complex state management (StringDecoder, ControlFlow), Simplify operates statefully by chaining method calls within a single pass.

```mermaid
graph TB
    Transformer["Transformer&lt;SimplifyOptions&gt;<br/>Abstract Base"]
    Simplify["Simplify<br/>src/transformers/simplify.ts"]
    
    TransformMethod["transform(context: Context)<br/>Entry point"]
    
    Pass1["negativeString()<br/>Hex string conversion"]
    Pass2["stringConcat()<br/>String literal concatenation"]
    Pass3["math(node)<br/>Math expression evaluation"]
    Pass4["truthyFalsy()<br/>Boolean simplification"]
    Pass5["literalComparison(node)<br/>Comparison evaluation"]
    Pass6["conditionalExpression(node)<br/>Ternary simplification"]
    Pass7["singleToBlock()<br/>Statement normalization"]
    Pass8["fixup()<br/>Negative literal fixes"]
    Pass9["logicalExpression()<br/>Logical to if-statement"]
    Pass10["fixProxies()<br/>IIFE inlining"]
    
    Transformer -.->|"extends"| Simplify
    Simplify --> TransformMethod
    TransformMethod --> Pass1
    Pass1 --> Pass2
    Pass2 --> Pass3
    Pass3 --> Pass4
    Pass4 --> Pass5
    Pass5 --> Pass6
    Pass6 --> Pass7
    Pass7 --> Pass8
    Pass8 --> Pass9
    Pass9 --> Pass10
```

**Sources:** [src/transformers/simplify.ts:26-29](), [src/transformers/simplify.ts:398-409]()

## Simplification Passes

The transformer executes 10 distinct passes in a specific order. Each pass modifies the AST in place using the `sp()` helper function for node replacement.

### 1. Negative String Conversion (`negativeString`)

Converts unary expressions with negative hex string literals to numeric literals.

**Pattern Recognition:**
- Node type: `UnaryExpression`
- Operator: `-`
- Argument: `Literal` with string value starting with `"0x"`

**Transformation:**
```
-"0xFF"  →  -255
```

**Implementation:** [src/transformers/simplify.ts:45-62]()

| Input Pattern | Output |
|--------------|--------|
| `-"0x10"` | `-16` |
| `-"0xFF"` | `-255` |

**Sources:** [src/transformers/simplify.ts:45-62]()

### 2. String Concatenation (`stringConcat`)

Evaluates binary expressions that concatenate string literals.

**Pattern Recognition:**
- Node type: `BinaryExpression`
- Operator: `+`
- Both operands: String literals

**Transformation:**
```
"Hello" + " " + "World"  →  "Hello World"
```

**Implementation:** [src/transformers/simplify.ts:91-107]()

**Sources:** [src/transformers/simplify.ts:91-107]()

### 3. Mathematical Expression Evaluation (`math`)

Evaluates constant mathematical expressions using allowed operators. This pass is also used internally by StringDecoder for array shift calculations.

**Allowed Operators:** `+`, `-`, `*`, `/`

**Pattern Recognition:**
- Node type: `BinaryExpression`
- Operands: Numeric literals or numeric unary expressions
- Operator: One of the allowed math operators

**Transformation:**
```
5 + 3        →  8
10 * 2       →  20
-5 + 10      →  5
```

**Implementation Detail:**

```mermaid
graph LR
    BinExpr["BinaryExpression"]
    CheckOp["Check operator<br/>in ALLOWED_MATH_OPERS"]
    ConvertUnary["Convert UnaryExpression<br/>to Literal"]
    EvalMath["Call mathEval()<br/>util/math.ts"]
    ReplaceNode["Replace with<br/>Literal result"]
    
    BinExpr --> CheckOp
    CheckOp --> ConvertUnary
    ConvertUnary --> EvalMath
    EvalMath --> ReplaceNode
```

**Sources:** [src/transformers/simplify.ts:110-148](), [src/transformers/simplify.ts:32-32]()

### 4. Truthy/Falsy Simplification (`truthyFalsy`)

Reduces unary `!` expressions applied to literals into boolean literals.

**Pattern Recognition:**
- Node type: `UnaryExpression` with operator `!`
- Argument: Boolean literal, numeric literal (0 or 1), or empty array

**Transformations:**

| Input | Output |
|-------|--------|
| `!0` | `true` |
| `!1` | `false` |
| `![]` | `false` |
| `!true` | `false` |
| `!false` | `true` |

**Implementation:** [src/transformers/simplify.ts:152-184]()

**Sources:** [src/transformers/simplify.ts:152-184]()

### 5. Literal Comparison Evaluation (`literalComparison`)

Evaluates comparison expressions where both operands are constants.

**Allowed Comparison Operators:** `==`, `===`, `!=`, `!==`, `>`, `<`, `<=`, `>=`

**Pattern Recognition:**
- Node type: `BinaryExpression`
- Operands: Numeric literals, numeric unary expressions, or string literals
- Operator: One of the allowed comparison operators

**Transformations:**

| Input | Output |
|-------|--------|
| `5 > 3` | `true` |
| `"abc" === "abc"` | `true` |
| `10 <= 5` | `false` |

**Evaluation Logic:** [src/transformers/simplify.ts:65-89]()

**Sources:** [src/transformers/simplify.ts:186-221](), [src/transformers/simplify.ts:34-43]()

### 6. Conditional Expression Simplification (`conditionalExpression`)

Simplifies ternary expressions when the test is a literal boolean value.

**Pattern Recognition:**
- Node type: `ConditionalExpression`
- Test: Boolean literal

**Transformation:**
```
true ? x : y   →  x
false ? x : y  →  y
```

**Implementation Strategy:**
1. If test is `false`, swap consequent and alternate, set test to `true`
2. Replace alternate with `undefined` (dead branch)
3. Replace entire conditional with consequent

**Sources:** [src/transformers/simplify.ts:257-279]()

### 7. Single Statement to Block Conversion (`singleToBlock`)

Normalizes control flow structures by converting single statements to block statements. This enables subsequent transformers to operate on uniform block structures.

**Affected Structures:**
- `ForStatement`
- `WhileStatement`
- `IfStatement` (consequent and alternate)

**Transformation:**
```
if (x) doSomething();
  →
if (x) { doSomething(); }
```

**Sources:** [src/transformers/simplify.ts:223-255]()

### 8. Logical Expression to If-Statement (`logicalExpression`)

Converts logical expressions with side effects into if-statements for clarity.

**Pattern Recognition:**
- Node type: `ExpressionStatement`
- Expression: `LogicalExpression`
- Left: `BinaryExpression` (test condition)
- Right: `SequenceExpression` (multiple statements)

**Transformation:**
```
(a === b) && (doX(), doY(), doZ())
  →
if (a === b) {
  doX();
  doY();
  doZ();
}
```

**Sources:** [src/transformers/simplify.ts:281-313]()

### 9. Code Generation Fixup (`fixup`)

Performs two critical fixes to ensure generated code is valid JavaScript:

#### Negative Numeric Literals
Converts negative numeric literals to unary expressions to avoid codegen errors.

**Transformation:**
```
-5  →  -(5)
```

#### Empty Variable Declarations
Removes variable declarations with no declarators or with `EmptyStatement` initializers.

**Sources:** [src/transformers/simplify.ts:315-342]()

### 10. IIFE Proxy Inlining (`fixProxies`)

Inlines immediately-invoked function expressions (IIFEs) that act as simple proxies, returning either functions or function calls.

```mermaid
graph TB
    subgraph "Pattern 1: Function Return"
        IIFE1["CallExpression<br/>callee: FunctionExpression"]
        Body1["BlockStatement<br/>Single ReturnStatement"]
        Return1["Returns: Function"]
        Result1["Replace with returned function"]
        
        IIFE1 --> Body1
        Body1 --> Return1
        Return1 --> Result1
    end
    
    subgraph "Pattern 2: Parameterized Call"
        IIFE2["CallExpression<br/>callee: FunctionExpression<br/>arguments: Literals/Identifiers"]
        Body2["BlockStatement<br/>Single ReturnStatement"]
        Return2["Returns: CallExpression"]
        Inline["Inline parameters<br/>into returned call"]
        Result2["Replace with inlined call"]
        
        IIFE2 --> Body2
        Body2 --> Return2
        Return2 --> Inline
        Inline --> Result2
    end
```

**Pattern 1 - Function Return:**
```javascript
// Before
(function() {
  return function(x) { return x * 2; };
})()

// After
function(x) { return x * 2; }
```

**Pattern 2 - Parameterized Call:**
```javascript
// Before
(function(a, b) {
  return b(a());
})(f, h)

// After
h(f())
```

**Scope-Aware Parameter Inlining:**

The transformer uses `eslint-scope` to map parameters to arguments:
1. Acquire scope for the IIFE callee
2. Iterate through scope variables
3. For each parameter definition, get its index
4. Replace all references to the parameter with the corresponding argument

**Implementation:** [src/transformers/simplify.ts:345-396]()

**Sources:** [src/transformers/simplify.ts:345-396]()

## Execution Flow

The `transform` method chains all passes in a specific order designed to maximize simplification opportunities:

```mermaid
graph TD
    Start["transform(context)"]
    
    P1["negativeString(context)<br/>Convert hex strings"]
    P2["stringConcat(context)<br/>Concatenate strings"]
    P3["math(context.ast)<br/>Evaluate math"]
    P4["truthyFalsy(context)<br/>Simplify booleans"]
    P5["literalComparison(context.ast)<br/>Evaluate comparisons"]
    P6["conditionalExpression(context.ast)<br/>Simplify ternaries"]
    P7["singleToBlock(context)<br/>Normalize blocks"]
    P8["fixup(context)<br/>Fix negative literals"]
    P9["logicalExpression(context)<br/>Convert to if-statements"]
    P10["fixProxies(context)<br/>Inline IIFEs"]
    
    End["Return"]
    
    Start --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7
    P7 --> P8
    P8 --> P9
    P9 --> P10
    P10 --> End
```

**Method Chaining:** Each pass returns `this`, enabling fluent API style. [src/transformers/simplify.ts:398-409]()

**Sources:** [src/transformers/simplify.ts:398-409]()

## Dependencies and Utilities

The Simplify transformer relies on several utility modules:

| Utility | Purpose | Location |
|---------|---------|----------|
| `walk()` | AST traversal with visitor pattern | [src/util/walk.ts]() |
| `sp()` | Node replacement helper | [src/util/types.ts]() |
| `Guard.*` | Type guard functions for safe node checking | [src/util/guard.ts]() |
| `unaryExpressionToNumber()` | Convert unary expressions to numbers | [src/util/translator.ts]() |
| `createLiteral()` | Create properly-typed literal nodes | [src/util/translator.ts]() |
| `mathEval()` | Safe mathematical expression evaluation | [src/util/math.ts]() |
| `immutate()` | Deep copy nodes | [src/util/helpers.ts]() |

**Type Guards Used:**

```mermaid
graph LR
    Simplify["Simplify Transformer"]
    
    Guards["Guard Module<br/>Type Checking"]
    
    G1["isLiteralString()"]
    G2["isLiteralNumeric()"]
    G3["isLiteralBoolean()"]
    G4["isUnaryExpressionNumeric()"]
    G5["isArrayExpression()"]
    G6["isBinaryExpression()"]
    G7["isBlockStatement()"]
    G8["isFunctionExpression()"]
    G9["isCallExpression()"]
    G10["isReturnStatement()"]
    
    Simplify --> Guards
    Guards --> G1
    Guards --> G2
    Guards --> G3
    Guards --> G4
    Guards --> G5
    Guards --> G6
    Guards --> G7
    Guards --> G8
    Guards --> G9
    Guards --> G10
```

**Sources:** [src/transformers/simplify.ts:1-23]()

## Integration in Pipeline

The Simplify transformer appears multiple times in the deobfuscation pipeline to maximize effectiveness:

**Pipeline Positions:**
1. **Phase 1:** Initial cleanup before StringDecoder
2. **Phase 3:** After string decoding and before control flow
3. **Phase 4:** Final optimization (appears twice)

```mermaid
graph LR
    Phase1["Phase 1<br/>Initial Cleanup"]
    S1["Simplify (1st)"]
    
    Phase2["Phase 2<br/>String Decoding"]
    SD["StringDecoder"]
    
    Phase3["Phase 3<br/>Control Flow"]
    S2["Simplify (2nd)"]
    CF["ControlFlow"]
    
    Phase4["Phase 4<br/>Final Optimization"]
    S3["Simplify (3rd)"]
    DC2["DeadCode"]
    S4["Simplify (4th)"]
    
    Phase1 --> S1
    S1 --> Phase2
    Phase2 --> SD
    SD --> Phase3
    Phase3 --> S2
    S2 --> CF
    CF --> Phase4
    Phase4 --> S3
    S3 --> DC2
    DC2 --> S4
```

**Rationale for Multiple Passes:**
- **1st pass:** Simplifies expressions before string decoding, making decoder patterns easier to identify
- **2nd pass:** Simplifies newly-revealed expressions after string replacement
- **3rd & 4th passes:** Work in tandem with DeadCode to iteratively simplify and remove unreachable code

**Sources:** [src/context.ts:148-149](), Referenced in pipeline design (Diagram 2 from high-level overview)

## Configuration

The `SimplifyOptions` interface extends `TransformerOptions` but defines no additional options. The transformer is always enabled with its full set of simplification passes.

```typescript
export interface SimplifyOptions extends TransformerOptions {}
```

**Instantiation in Context:**

```
case 'simplify':
  transformers.push(new Simplify(opt))
  break
```

**Sources:** [src/transformers/simplify.ts:25-25](), [src/context.ts:148-150]()

## Performance Considerations

**Single-Pass Design:** Unlike transformers that require multiple iterations (StringDecoder, ControlFlow), Simplify completes all transformations in one pass through the chained method calls.

**Node Replacement Strategy:** Uses `sp()` helper for in-place node replacement, avoiding the need to rebuild the AST.

**Early Returns:** Most passes include early return conditions to skip nodes that don't match patterns, minimizing unnecessary processing.

**Scope Analysis:** Only `fixProxies` requires scope analysis (via `context.scopeManager`), making it the most expensive pass.

**Sources:** [src/transformers/simplify.ts:398-409](), [src/transformers/simplify.ts:379-391]()

---

# Page: LiteralMap Transformer

# LiteralMap Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/declarations/escodegen.d.ts](src/declarations/escodegen.d.ts)
- [src/transformers/literalmap.ts](src/transformers/literalmap.ts)

</details>



## Purpose and Scope

The LiteralMap transformer performs **object literal demapping** and **constant propagation** to simplify obfuscated code by replacing indirect property accesses and variable references with their concrete literal values. This page documents the implementation, algorithms, and integration of the LiteralMap transformer within the deobfuscation pipeline.

For information about other expression simplification techniques, see [Simplify Transformer](#4.4). For variable renaming after demapping, see [Rename Transformer](#4.6.5).

---

## Overview

The LiteralMap transformer executes two distinct operations:

1. **Object Literal Demapping**: Identifies object variables initialized with literal-only properties and replaces member expression accesses to those objects with the corresponding literal values.

2. **Literal Constant Propagation**: Within function scopes, identifies read-only variables initialized with literals and inlines their values at all reference sites.

The transformer operates with an importance score of **15.62** in the deobfuscation pipeline, making it one of the four high-priority transformers alongside StringDecoder, ControlFlow, and Simplify.

**Sources:** [src/transformers/literalmap.ts:1-155](), [src/context.ts:14]()

---

## Class Structure

```mermaid
graph TB
    Transformer["Transformer&lt;TOptions&gt;<br/>(Abstract Base)"]
    LiteralMap["LiteralMap<br/>extends Transformer&lt;LiteralMapOptions&gt;"]
    LiteralMapOptions["LiteralMapOptions<br/>interface"]
    TransformerOptions["TransformerOptions<br/>interface"]
    
    TransformerOptions -.->|"extends"| LiteralMapOptions
    Transformer -.->|"extended by"| LiteralMap
    LiteralMap -.->|"uses"| LiteralMapOptions
    
    subgraph "Public Interface"
        transform["transform(context: Context)<br/>Main entry point"]
    end
    
    subgraph "Internal Methods"
        demap["demap(context: Context)<br/>Object literal demapping"]
        literals["literals(context: Context)<br/>Constant propagation"]
    end
    
    LiteralMap --> transform
    transform --> demap
    transform --> literals
```

**Sources:** [src/transformers/literalmap.ts:18-23](), [src/transformers/literalmap.ts:152-154]()

---

## Two-Phase Transformation Process

The LiteralMap transformer implements a sequential two-phase process:

```mermaid
flowchart TD
    Start(["transform(context) called"])
    Start --> Phase1["Phase 1: demap(context)"]
    
    Phase1 --> Walk1["Walk AST for BlockStatements"]
    Walk1 --> FindObjs["Find VariableDeclarations with<br/>ObjectExpression initializers"]
    FindObjs --> BuildMap["Build Map&lt;objName, Map&lt;propKey, propValue&gt;&gt;"]
    BuildMap --> ReplaceAccess["Replace MemberExpression accesses<br/>with literal values"]
    ReplaceAccess --> RemoveDecls["Optionally remove original<br/>variable declarations"]
    
    RemoveDecls --> Phase2["Phase 2: literals(context)"]
    
    Phase2 --> Walk2["Walk AST for all Function types"]
    Walk2 --> GetScope["Get function scope from<br/>context.scopeManager"]
    GetScope --> IterVars["Iterate scope.variables"]
    IterVars --> CheckReadOnly["Check if variable is<br/>read-only with Literal init"]
    CheckReadOnly --> InlineRefs["Inline literal value at<br/>all reference sites"]
    InlineRefs --> CleanupDecl["Remove original<br/>variable declaration"]
    
    CleanupDecl --> End(["Transformation complete"])
    
    style Phase1 fill:#f9f9f9
    style Phase2 fill:#f9f9f9
```

**Sources:** [src/transformers/literalmap.ts:152-154]()

---

## Object Literal Demapping

### Algorithm

The `demap` method identifies patterns where objects are created with only literal properties and replaces member accesses to those objects with direct literal values.

#### Step 1: Build Object Property Maps

The algorithm walks the AST searching for `BlockStatement` nodes, then within each block searches for `VariableDeclaration` nodes that match specific criteria:

| Criterion | Description | Code Reference |
|-----------|-------------|----------------|
| Has initializer | `decl.init` must exist | [literalmap.ts:34]() |
| Is object expression | `decl.init.type === 'ObjectExpression'` | [literalmap.ts:35]() |
| Has identifier as id | `Guard.isIdentifier(decl.id)` | [literalmap.ts:36]() |
| Non-empty properties | `properties.length > 0` | [literalmap.ts:39]() |
| All properties are literals | Keys and values must be Literal or Identifier | [literalmap.ts:41-48]() |
| No spread elements | `p.type !== 'SpreadElement'` | [literalmap.ts:43]() |

When a matching declaration is found, the algorithm builds a nested map structure:

```
Map<string, Map<string, any>>
    └─ objectName → Map<propertyKey, propertyValue>
```

**Sources:** [src/transformers/literalmap.ts:24-70]()

#### Step 2: Replace Member Expressions

After building the map, the algorithm walks the same `BlockStatement` again, this time looking for `MemberExpression` nodes:

```mermaid
flowchart TD
    FindMember["Find MemberExpression"]
    FindMember --> CheckObject{"Is object an Identifier?"}
    CheckObject -->|No| Skip["Skip"]
    CheckObject -->|Yes| CheckProp{"Is property Literal<br/>or Identifier?"}
    CheckProp -->|No| Skip
    CheckProp -->|Yes| LookupMap["Look up object name in map"]
    LookupMap --> MapExists{"Map exists for object?"}
    MapExists -->|No| Skip
    MapExists -->|Yes| ExtractKey["Extract property key"]
    ExtractKey --> LookupValue["Look up value in property map"]
    LookupValue --> ValueExists{"Value exists?"}
    ValueExists -->|No| Skip
    ValueExists -->|Yes| Replace["Replace MemberExpression<br/>with Literal node using sp()"]
```

The replacement uses the `sp` (substitute/replace) utility function to transform the AST node in-place.

**Sources:** [src/transformers/literalmap.ts:72-93]()

#### Garbage Collection

If `context.removeGarbage` is enabled, the original variable declarations are removed after their properties have been inlined. The removal is tracked using a string-based identifier `${decl.start}!${decl.end}`.

**Sources:** [src/transformers/literalmap.ts:62-68]()

---

## Literal Constant Propagation

### Algorithm

The `literals` method performs scope-based constant propagation for read-only variables initialized with literal values.

```mermaid
flowchart TD
    VisitFunc["Visit Function<br/>(Declaration/Expression/Arrow)"]
    VisitFunc --> AcquireScope["scope = context.scopeManager.acquire(func)"]
    AcquireScope --> HasScope{"scope exists?"}
    HasScope -->|No| Return["Return"]
    HasScope -->|Yes| IterateVars["for v in scope.variables"]
    
    IterateVars --> CheckArguments{"v.name === 'arguments'?"}
    CheckArguments -->|Yes| NextVar["Continue to next variable"]
    CheckArguments -->|No| CheckIdentifiers{"v.identifiers.length === 1?"}
    CheckIdentifiers -->|No| NextVar
    CheckIdentifiers -->|Yes| CheckDefs{"v.defs.length === 1?"}
    CheckDefs -->|No| NextVar
    CheckDefs -->|Yes| CheckDefType{"def.type === 'Variable'?"}
    CheckDefType -->|No| NextVar
    CheckDefType -->|Yes| CheckInit{"vd.init.type === 'Literal'?"}
    CheckInit -->|No| NextVar
    CheckInit -->|Yes| CheckStringLen{"Is string with<br/>length === 65?"}
    CheckStringLen -->|Yes| NextVar
    CheckStringLen -->|No| CheckReadOnly{"All references<br/>read-only?"}
    CheckReadOnly -->|No| NextVar
    CheckReadOnly -->|Yes| InlineRefs["Inline literal at all references"]
    
    InlineRefs --> RemoveDecl["Remove variable declaration<br/>from parent VariableDeclaration"]
    RemoveDecl --> NextVar
    NextVar --> MoreVars{"More variables?"}
    MoreVars -->|Yes| IterateVars
    MoreVars -->|No| Done["Done"]
```

**Sources:** [src/transformers/literalmap.ts:101-150]()

### Scope Analysis Integration

The literal propagation relies heavily on the `eslint-scope` integration through `context.scopeManager`:

```mermaid
graph TB
    subgraph "Context"
        ScopeManager["scopeManager: eslintScope.ScopeManager"]
    end
    
    subgraph "Function Visitor"
        AcquireScope["scope = scopeManager.acquire(func)"]
        Variables["scope.variables: Variable[]"]
    end
    
    subgraph "Variable Analysis"
        VarDefs["v.defs: Definition[]"]
        VarRefs["v.references: Reference[]"]
        VarIds["v.identifiers: Identifier[]"]
    end
    
    subgraph "Reference Analysis"
        RefInit["ref.init: boolean"]
        RefReadOnly["ref.isReadOnly(): boolean"]
        RefIdentifier["ref.identifier: Identifier"]
    end
    
    ScopeManager --> AcquireScope
    AcquireScope --> Variables
    Variables --> VarDefs
    Variables --> VarRefs
    Variables --> VarIds
    VarRefs --> RefInit
    VarRefs --> RefReadOnly
    VarRefs --> RefIdentifier
```

**Sources:** [src/transformers/literalmap.ts:103-143](), [src/context.ts:106]()

### Special Cases

The algorithm includes several special-case filters:

| Filter | Condition | Reason |
|--------|-----------|--------|
| Skip 'arguments' | `v.name === 'arguments'` | Built-in function parameter object |
| Skip multi-identifier | `v.identifiers.length !== 1` | Variable has multiple declaration sites |
| Skip multi-definition | `v.defs.length !== 1` | Variable defined in multiple places |
| Skip non-Variable defs | `def.type !== 'Variable'` | Only handle variable declarations |
| Skip 65-char strings | `value.length === 65` | Likely hash values, not worth inlining |
| Skip mutable variables | `!ref.isReadOnly()` | Variable is written to after initialization |

The 65-character string check is a heuristic to avoid inlining hash values or other long constants that would reduce code readability.

**Sources:** [src/transformers/literalmap.ts:107-120]()

---

## Code Entity Mapping

### Key Functions and Utilities

```mermaid
graph TB
    subgraph "LiteralMap Class"
        Constructor["constructor(options)"]
        Transform["transform(context: Context)"]
        Demap["demap(context: Context)"]
        Literals["literals(context: Context)"]
    end
    
    subgraph "Utilities Used"
        Walk["walk(node, visitors)<br/>from util/walk"]
        FindNodeAt["findNodeAt&lt;T&gt;(node, range, type)<br/>from util/walk"]
        SP["sp&lt;T&gt;(node, replacement)<br/>from util/types"]
        Guards["Guard.isIdentifier()<br/>Guard.isLiteral()<br/>from util/guard"]
    end
    
    subgraph "Type Guards"
        GuardIsIdentifier["Guard.isIdentifier(node)<br/>Type guard for Identifier"]
        GuardIsLiteral["Guard.isLiteral(node)<br/>Type guard for Literal"]
    end
    
    subgraph "Context Integration"
        ContextAST["context.ast: Program"]
        ContextScopeManager["context.scopeManager"]
        ContextRemoveGarbage["context.removeGarbage: boolean"]
    end
    
    Transform --> Demap
    Transform --> Literals
    
    Demap --> Walk
    Demap --> SP
    Demap --> Guards
    Demap --> ContextAST
    Demap --> ContextRemoveGarbage
    
    Literals --> Walk
    Literals --> FindNodeAt
    Literals --> SP
    Literals --> ContextAST
    Literals --> ContextScopeManager
    
    Guards --> GuardIsIdentifier
    Guards --> GuardIsLiteral
```

**Sources:** [src/transformers/literalmap.ts:1-16]()

### AST Node Types Processed

| AST Node Type | Usage Context | Transformation |
|---------------|---------------|----------------|
| `BlockStatement` | demap | Container for variable declarations |
| `VariableDeclaration` | demap | Source of object literal maps |
| `VariableDeclarator` | Both | Individual variable declaration |
| `ObjectExpression` | demap | Object literals to demap |
| `Property` | demap | Properties within object literals |
| `MemberExpression` | demap | Accesses to replace with literals |
| `FunctionDeclaration` | literals | Function scope boundary |
| `FunctionExpression` | literals | Function scope boundary |
| `ArrowFunctionExpression` | literals | Function scope boundary |
| `Identifier` | Both | Variable names and property keys |
| `Literal` | Both | Constant values to propagate |

**Sources:** [src/transformers/literalmap.ts:1-12]()

---

## Integration in Deobfuscation Pipeline

The LiteralMap transformer appears multiple times in the standard pipeline, as defined in the deobfuscator configuration:

```mermaid
flowchart LR
    subgraph "Phase 1: Initial Cleanup"
        S1["Simplify"]
        MEC1["MemberExpressionCleaner"]
        LM1["LiteralMap"]
        DC1["DeadCode"]
    end
    
    subgraph "Phase 2: String Decoding"
        SD["StringDecoder"]
    end
    
    subgraph "Phase 3+: No LiteralMap"
        More["Other transformers..."]
    end
    
    S1 --> MEC1
    MEC1 --> LM1
    LM1 --> DC1
    DC1 --> SD
    SD --> More
    
    style LM1 fill:#f9f9f9
```

LiteralMap runs in **Phase 1** after initial simplification and member expression cleaning. This placement allows it to:

1. Benefit from simplified expressions produced by the Simplify transformer
2. Work with normalized member expressions from MemberExpressionCleaner
3. Expose dead code for the subsequent DeadCode transformer

**Sources:** [src/context.ts:142-143]()

---

## Example Transformation

### Object Literal Demapping

**Before transformation:**
```javascript
var obj = {
  'key1': 'value1',
  'key2': 123,
  prop3: true
};
console.log(obj['key1']);
console.log(obj.key2);
console.log(obj['prop3']);
```

**After transformation:**
```javascript
console.log('value1');
console.log(123);
console.log(true);
```

The object declaration is removed (if `removeGarbage` is enabled), and all member accesses are replaced with their literal values.

### Literal Constant Propagation

**Before transformation:**
```javascript
function example() {
  var x = 42;
  var y = 'hello';
  console.log(x + 10);
  console.log(y + ' world');
  return x * 2;
}
```

**After transformation:**
```javascript
function example() {
  console.log(42 + 10);
  console.log('hello' + ' world');
  return 42 * 2;
}
```

The variable declarations are removed, and all read-only references are replaced with their literal initializer values. Note that subsequent Simplify passes would further reduce these expressions.

**Sources:** [src/transformers/literalmap.ts:24-150]()

---

## Interaction with Other Transformers

```mermaid
graph TB
    subgraph "Before LiteralMap"
        Simplify1["Simplify<br/>Reduces expressions"]
        MEC1["MemberExpressionCleaner<br/>Normalizes property access"]
    end
    
    subgraph "LiteralMap"
        Demap["demap()<br/>Replaces object accesses"]
        Literals["literals()<br/>Inlines constants"]
    end
    
    subgraph "After LiteralMap"
        DeadCode["DeadCode<br/>Removes unused variables"]
        Simplify2["Simplify<br/>Further simplifies inlined literals"]
    end
    
    Simplify1 --> MEC1
    MEC1 --> Demap
    Demap --> Literals
    Literals --> DeadCode
    Literals --> Simplify2
    
    DeadCode -.->|"Removes declarations<br/>LiteralMap marked for removal"| Effect1[" "]
    Simplify2 -.->|"Evaluates expressions<br/>containing inlined literals"| Effect2[" "]
    
    style Demap fill:#f9f9f9
    style Literals fill:#f9f9f9
```

### Dependencies

- **Requires:** Simplify and MemberExpressionCleaner should run first to normalize expressions
- **Enables:** DeadCode can remove unused variable declarations
- **Enables:** Subsequent Simplify passes can evaluate expressions with inlined literals

### Complementary Transformers

- **ArrayMap** ([#4.6.6](#4.6.6)): Similar pattern for array literals
- **Simplify** ([#4.4](#4.4)): Evaluates expressions after constant inlining
- **DeadCode** ([#4.6.1](#4.6.1)): Removes declarations after propagation

**Sources:** [src/context.ts:130-179]()

---

# Page: Supporting Transformers

# Supporting Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.ts](src/index.ts)
- [src/transformers/arraymap.ts](src/transformers/arraymap.ts)
- [src/transformers/deadcode.ts](src/transformers/deadcode.ts)
- [src/transformers/demangle.ts](src/transformers/demangle.ts)
- [src/transformers/desequence.ts](src/transformers/desequence.ts)
- [src/transformers/memberexpressioncleaner.ts](src/transformers/memberexpressioncleaner.ts)
- [src/transformers/transformer.ts](src/transformers/transformer.ts)
- [src/util/types.ts](src/util/types.ts)

</details>



## Purpose and Scope

This document provides an overview of the supporting transformers that complement the four core deobfuscation transformers. While [StringDecoder](#4.2), [ControlFlow](#4.3), [Simplify](#4.4), and [LiteralMap](#4.5) handle the primary obfuscation patterns, the supporting transformers perform essential cleanup, normalization, and readability improvements. These transformers work in conjunction with the core transformers throughout the [deobfuscation pipeline](#3.3) to produce clean, readable output.

For information about the abstract base class that all transformers extend, see [Transformer Base Class](#4.1).

---

## Overview of Supporting Transformers

The supporting transformers are designed to handle specific cleanup tasks and obfuscation patterns that don't fit into the core transformer categories. The table below summarizes each transformer's role:

| Transformer | Primary Function | Key Operations | Pipeline Phase |
|-------------|------------------|----------------|----------------|
| `DeadCode` | Remove unreachable code and unused variables | Conditional branch removal, if/while statement simplification, variable usage analysis | Phases 1, 4 (multiple passes) |
| `Desequence` | Expand sequence expressions | Convert comma operators to individual statements | Phases 3, 4 |
| `Demangle` | Restructure proxy functions | Normalize string decoder proxies, extract decoder metadata | Phase 1 |
| `MemberExpressionCleaner` | Convert computed to dot notation | Replace `obj["prop"]` with `obj.prop` | Phases 1, 3 (multiple passes) |
| `Rename` | Generate readable identifiers | Deterministic name generation using PRNG | Optional final phase |
| `ArrayMap` | Demap array literals | Replace array element access with literal values | Implicit in pipeline |
| JSConfuser-specific | Handle JSConfuser patterns | Calculator functions, control flow variations | As needed |

**Sources:** [src/transformers/deadcode.ts](), [src/transformers/desequence.ts](), [src/transformers/demangle.ts](), [src/transformers/memberexpressioncleaner.ts](), [src/transformers/arraymap.ts]()

---

## Transformer Class Hierarchy

The following diagram shows how the supporting transformers extend the abstract `Transformer` base class and what key methods they implement:

```mermaid
graph TB
    subgraph "Base Class"
        Transformer["Transformer&lt;TOptions&gt;<br/>(abstract)"]
    end
    
    subgraph "Code Cleanup Transformers"
        DeadCode["DeadCode<br/>src/transformers/deadcode.ts"]
        Desequence["Desequence<br/>src/transformers/desequence.ts"]
        MemberExpressionCleaner["MemberExpressionCleaner<br/>src/transformers/memberexpressioncleaner.ts"]
    end
    
    subgraph "Structure Normalization"
        Demangle["Demangle<br/>src/transformers/demangle.ts"]
        ArrayMap["ArrayMap<br/>src/transformers/arraymap.ts"]
    end
    
    subgraph "Readability Enhancement"
        Rename["Rename<br/>(not in provided files)"]
    end
    
    subgraph "JSConfuser-Specific"
        JSCCalc["JSCCalculator<br/>(not in provided files)"]
        JSCFlow["JSCControlFlow<br/>(not in provided files)"]
    end
    
    Transformer -.->|"extends"| DeadCode
    Transformer -.->|"extends"| Desequence
    Transformer -.->|"extends"| MemberExpressionCleaner
    Transformer -.->|"extends"| Demangle
    Transformer -.->|"extends"| ArrayMap
    Transformer -.->|"extends"| Rename
    Transformer -.->|"extends"| JSCCalc
    Transformer -.->|"extends"| JSCFlow
```

**Sources:** [src/transformers/transformer.ts:1-17](), [src/transformers/deadcode.ts:14-17](), [src/transformers/desequence.ts:8-11](), [src/transformers/demangle.ts:22-25](), [src/transformers/memberexpressioncleaner.ts:12-15](), [src/transformers/arraymap.ts:20-23]()

---

## Pipeline Integration

This diagram illustrates when supporting transformers are invoked during the multi-phase deobfuscation pipeline:

```mermaid
flowchart TD
    Start["Phase 1: Initial Cleanup"] --> DM["Demangle.transform()<br/>demangleProxies()<br/>demangleStringFuncs()"]
    DM --> MEC1["MemberExpressionCleaner.transform()<br/>clean()"]
    MEC1 --> DC1["DeadCode.transform()<br/>Multiple cleanup methods"]
    
    DC1 --> Phase2["Phase 2: String Decoding<br/>(Core Transformer)"]
    
    Phase2 --> MEC2["MemberExpressionCleaner.transform()"]
    MEC2 --> DS1["Desequence.transform()<br/>desequence()"]
    DS1 --> Phase3["Phase 3: Control Flow<br/>(Core Transformer)"]
    
    Phase3 --> DS2["Desequence.transform()"]
    DS2 --> MEC3["MemberExpressionCleaner.transform()"]
    
    MEC3 --> DC2["DeadCode.transform()"]
    DC2 --> DC3["DeadCode.transform()<br/>(second pass)"]
    
    DC3 --> OptRename{"Rename enabled?"}
    OptRename -->|Yes| Rename["Rename.transform()<br/>Generate readable names"]
    OptRename -->|No| End["Generate Code"]
    Rename --> End
```

**Sources:** [src/deobfuscator.ts]() (pipeline structure from architecture diagrams), [src/transformers/deadcode.ts:166-172](), [src/transformers/desequence.ts:46-48](), [src/transformers/demangle.ts:328-330](), [src/transformers/memberexpressioncleaner.ts:39-41]()

---

## Transformer Functionality Mapping

The following diagram maps specific AST node types to the transformers that operate on them:

```mermaid
graph LR
    subgraph "AST Node Types"
        IfStmt["IfStatement"]
        WhileStmt["WhileStatement"]
        SeqExpr["SequenceExpression"]
        MemberExpr["MemberExpression"]
        FuncDecl["FunctionDeclaration"]
        VarDecl["VariableDeclaration"]
        ArrayExpr["ArrayExpression"]
    end
    
    subgraph "Transformer Operations"
        DC_flip["DeadCode.flipIfStatements()"]
        DC_remove["DeadCode.removeDead()"]
        DC_vars["DeadCode.removeDeadVariables()"]
        DS_deseq["Desequence.desequence()"]
        MEC_clean["MemberExpressionCleaner.clean()"]
        DM_proxy["Demangle.demangleProxies()"]
        DM_string["Demangle.demangleStringFuncs()"]
        AM_demap["ArrayMap.demap()"]
    end
    
    IfStmt --> DC_flip
    IfStmt --> DC_remove
    WhileStmt --> DC_remove
    VarDecl --> DC_vars
    SeqExpr --> DS_deseq
    MemberExpr --> MEC_clean
    MemberExpr --> AM_demap
    FuncDecl --> DM_proxy
    FuncDecl --> DM_string
    FuncDecl --> AM_demap
    ArrayExpr --> AM_demap
```

**Sources:** [src/transformers/deadcode.ts:20-127](), [src/transformers/desequence.ts:13-43](), [src/transformers/memberexpressioncleaner.ts:17-37](), [src/transformers/demangle.ts:29-326](), [src/transformers/arraymap.ts:26-65]()

---

## Individual Transformer Summaries

### DeadCode

The `DeadCode` transformer removes unreachable code and unused variables. It performs multiple cleanup operations that often expose additional simplification opportunities for subsequent transformers. See [DeadCode Transformer](#4.6.1) for detailed documentation.

**Key methods:**
- `flipIfStatements()` - Inverts if/else branches when test is false [src/transformers/deadcode.ts:20-49]()
- `removeDeadAlternates()` - Removes else branches when test is true [src/transformers/deadcode.ts:52-64]()
- `fixIfStatements()` - Hoists if(true) consequents to parent scope [src/transformers/deadcode.ts:67-89]()
- `removeDead()` - Removes if(false) and while(false) statements [src/transformers/deadcode.ts:92-127]()
- `removeDeadVariables()` - Eliminates variables with no references [src/transformers/deadcode.ts:130-164]()

### Desequence

The `Desequence` transformer expands sequence expressions (comma operators) into individual statements, improving readability and enabling other transformers to operate on the separated statements. See [Desequence Transformer](#4.6.2) for detailed documentation.

**Implementation:** Single method `desequence()` that walks the AST and replaces `ExpressionStatement` nodes containing `SequenceExpression` with multiple individual `ExpressionStatement` nodes [src/transformers/desequence.ts:13-43]().

### Demangle

The `Demangle` transformer restructures proxy functions and normalizes string decoder functions to match the schema expected by `StringDecoder`. It performs critical preprocessing that enables the string decoding phase. See [Demangle Transformer](#4.6.3) for detailed documentation.

**Key methods:**
- `demangleProxies()` - Restructures 2-statement proxy functions [src/transformers/demangle.ts:29-89]()
- `demangleStringFuncs()` - Extracts decoder metadata (offsets, charsets) and normalizes function bodies [src/transformers/demangle.ts:92-326]()

### MemberExpressionCleaner

The `MemberExpressionCleaner` transformer converts computed member expressions to dot notation when the property is a valid identifier, significantly improving code readability. See [MemberExpressionCleaner Transformer](#4.6.4) for detailed documentation.

**Transformation:** Converts `obj["property"]` to `obj.property` when the property matches the regex `/^[a-z][\w]*$/i` [src/transformers/memberexpressioncleaner.ts:9-37]().

### ArrayMap

The `ArrayMap` transformer demaps array literals that are used as lookup tables, replacing array element access with the literal values. This is similar to `LiteralMap` but operates on array patterns. See [ArrayMap Transformer](#4.6.6) for detailed documentation.

**Pattern detected:** Arrays starting with `[null]` followed by literal values, where elements are accessed by numeric index [src/transformers/arraymap.ts:26-65]().

### Rename

The `Rename` transformer generates readable identifier names to replace obfuscated variable names, using a deterministic PRNG for consistency. This is an optional final step that requires code regeneration and re-parsing. See [Rename Transformer](#4.6.5) for detailed documentation.

**Note:** Implementation not provided in source files.

### JSConfuser-Specific Transformers

These transformers handle obfuscation patterns specific to the JSConfuser tool. See [JSConfuser-Specific Transformers](#4.6.7) for detailed documentation.

**Note:** Implementations not provided in source files.

---

## Transformation Pattern Flow

This diagram shows how a typical obfuscated code snippet flows through the supporting transformers:

```mermaid
flowchart TD
    Input["Input: Obfuscated Code<br/>function _0x1a2b(){ return (_0x1a2b = function(){...})() }"]
    
    Input --> Demangle["Demangle<br/>Restructure proxy:<br/>_0x1a2b = function(){...};<br/>return _0x1a2b()"]
    
    Demangle --> MEC1["MemberExpressionCleaner<br/>obj['prop'] → obj.prop"]
    
    MEC1 --> Core["[Core Transformers]<br/>String decoding, control flow, etc."]
    
    Core --> Deseq["Desequence<br/>(a=1, b=2, c=3) →<br/>a=1; b=2; c=3;"]
    
    Deseq --> MEC2["MemberExpressionCleaner<br/>Second pass"]
    
    MEC2 --> Dead1["DeadCode<br/>if(true){ x } → x<br/>if(false){ y } → [removed]"]
    
    Dead1 --> Dead2["DeadCode<br/>Second pass for newly exposed dead code"]
    
    Dead2 --> ArrayM["ArrayMap<br/>arr[0], arr[1] → literal values"]
    
    ArrayM --> Output["Output: Cleaner code"]
```

**Sources:** [src/transformers/demangle.ts:29-326](), [src/transformers/memberexpressioncleaner.ts:17-37](), [src/transformers/desequence.ts:13-43](), [src/transformers/deadcode.ts:166-172](), [src/transformers/arraymap.ts:26-65]()

---

## Interaction with Core Transformers

The following table describes how supporting transformers complement the core deobfuscation transformers:

| Core Transformer | Supporting Transformer | Interaction Pattern |
|------------------|------------------------|---------------------|
| `StringDecoder` | `Demangle` | `Demangle` runs first to normalize proxy functions that `StringDecoder` expects |
| `StringDecoder` | `DeadCode` | `DeadCode` removes decoder functions after `StringDecoder` replaces all calls |
| `ControlFlow` | `Desequence` | `Desequence` separates statements before and after control flow deflattening |
| `Simplify` | `DeadCode` | Alternating passes expose dead code that can be removed, enabling more simplification |
| `LiteralMap` | `MemberExpressionCleaner` | After constant propagation, member expressions can be cleaned to dot notation |
| All core transformers | `MemberExpressionCleaner` | Runs multiple times to clean up member expressions exposed by each phase |

**Sources:** Architecture diagrams, [src/deobfuscator.ts]() (inferred from pipeline structure)

---

## Common Utility Dependencies

All supporting transformers share common dependencies from the utility infrastructure:

| Utility Module | Usage | Examples |
|----------------|-------|----------|
| `walk()` | AST traversal with visitor pattern | [src/transformers/deadcode.ts:21](), [src/transformers/desequence.ts:35](), [src/transformers/demangle.ts:83]() |
| `Guard` functions | Type checking and narrowing | [src/transformers/deadcode.ts:25-26](), [src/transformers/desequence.ts:21-22](), [src/transformers/memberexpressioncleaner.ts:20-24]() |
| `sp()` | Node property replacement | [src/transformers/deadcode.ts:42](), [src/transformers/memberexpressioncleaner.ts:30](), [src/transformers/arraymap.ts:51]() |
| `findNodeAt()` | Range-based node search | [src/transformers/deadcode.ts:144-148]() |
| `Context` | State management and AST access | All transformers via `transform(context)` method |

For detailed information about these utilities, see [AST Walking and Traversal](#5.1), [Type Guards](#5.2), and [Helper Functions and Utilities](#5.3).

**Sources:** [src/transformers/deadcode.ts:1-11](), [src/transformers/desequence.ts:1-5](), [src/transformers/demangle.ts:1-19](), [src/transformers/memberexpressioncleaner.ts:1-5](), [src/transformers/arraymap.ts:1-17]()

---

## Configuration and Extensibility

Supporting transformers follow the same configuration pattern as core transformers:

1. Each extends `Transformer<TOptions>` with a specific options interface [src/transformers/transformer.ts:4-17]()
2. Options interfaces extend `TransformerOptions` [src/transformers/deadcode.ts:13](), [src/transformers/desequence.ts:7]()
3. Constructors accept `Partial<TOptions>` allowing selective configuration [src/transformers/deadcode.ts:15-17]()
4. The `transform(context: Context)` method is the entry point for all transformers [src/transformers/transformer.ts:16]()

Example option interfaces:
- `DeadCodeOptions extends TransformerOptions` [src/transformers/deadcode.ts:13]()
- `DesqeuenceOptions extends TransformerOptions` [src/transformers/desequence.ts:7]()
- `DemangleOptions extends TransformerOptions` [src/transformers/demangle.ts:21]()
- `MemberExpressionCleanerOptions extends TransformerOptions` [src/transformers/memberexpressioncleaner.ts:11]()
- `ArrayMapOptions extends TransformerOptions` [src/transformers/arraymap.ts:19]()

**Sources:** [src/transformers/transformer.ts:1-17](), [src/transformers/deadcode.ts:13-17](), [src/transformers/desequence.ts:7-11](), [src/transformers/demangle.ts:21-25](), [src/transformers/memberexpressioncleaner.ts:11-15](), [src/transformers/arraymap.ts:19-23]()

---

# Page: DeadCode Transformer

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

# Page: Desequence Transformer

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

# Page: Demangle Transformer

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

# Page: MemberExpressionCleaner Transformer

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

# Page: Rename Transformer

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

# Page: ArrayMap Transformer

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

# Page: JSConfuser-Specific Transformers

# JSConfuser-Specific Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.ts](src/context.ts)
- [src/transformers/jsconfuser/calculator.ts](src/transformers/jsconfuser/calculator.ts)
- [src/transformers/jsconfuser/controlflow.ts](src/transformers/jsconfuser/controlflow.ts)
- [src/util/translator.ts](src/util/translator.ts)

</details>



## Purpose and Scope

This page documents the two transformers specifically designed to reverse obfuscation patterns from JSConfuser, a different obfuscator than javascript-obfuscator. These transformers handle unique obfuscation techniques that are not addressed by the standard transformer pipeline.

For general transformer architecture, see [Transformer System](#4). For the main deobfuscation transformers targeting javascript-obfuscator patterns, see [StringDecoder](#4.2), [ControlFlow](#4.3), [Simplify](#4.4), and [LiteralMap](#4.5).

The JSConfuser-specific transformers are:
- **JSCCalculator**: Reverses calculator function obfuscation patterns
- **JSCControlFlow**: Reverses control flow flattening specific to JSConfuser

These transformers are optional and can be included in the pipeline when processing JSConfuser-obfuscated code.

Sources: [src/context.ts:22-23](), [src/context.ts:166-171]()

## Transformer Registration

Both JSConfuser transformers are registered in the Context class's transformer factory using lowercase identifiers:

| Transformer Name | Registration Key | Class |
|-----------------|------------------|-------|
| JSCCalculator | `jsc-calculator` | `JSCCalculator` |
| JSCControlFlow | `jsc-controlflow` | `JSCControlFlow` |

When the Context class builds the transformer list, it matches these keys case-insensitively and instantiates the corresponding transformer classes.

Sources: [src/context.ts:166-171]()

## JSCCalculator Transformer

### Overview

The `JSCCalculator` transformer identifies and reverses a specific obfuscation pattern where arithmetic operations are hidden inside calculator functions. These functions use switch statements to select which operation to perform based on a numeric operator parameter.

### Obfuscation Pattern

JSConfuser creates calculator functions with the following characteristics:
- A function with 3+ parameters: operator index, and operands
- A single switch statement in the function body
- Each case returns a binary expression (addition, subtraction, multiplication, division)
- The switch discriminant is an identifier parameter representing the operator

```mermaid
graph TB
    subgraph "Obfuscated Pattern"
        CalcFunc["Calculator Function<br/>function calc(op, a, b)"]
        Switch["Switch Statement<br/>switch(op)"]
        Case0["case 0:<br/>return a + b"]
        Case1["case 1:<br/>return a - b"]
        Case2["case 2:<br/>return a * b"]
        Case3["case 3:<br/>return a / b"]
        
        CalcFunc --> Switch
        Switch --> Case0
        Switch --> Case1
        Switch --> Case2
        Switch --> Case3
    end
    
    subgraph "Call Site"
        Call["calc(1, x, y)"]
    end
    
    subgraph "After Transformation"
        Direct["x - y"]
    end
    
    Call -.->|"replaced by"| Direct
```

Sources: [src/transformers/jsconfuser/calculator.ts:45-121]()

### Detection Process

The `find` method in `JSCCalculator` traverses function declarations and expressions to identify calculator patterns:

1. **Function Structure Validation** [src/transformers/jsconfuser/calculator.ts:48-50]():
   - Function body must contain exactly one statement
   - That statement must be a switch statement
   - Function must have an identifier (name)

2. **Switch Statement Analysis** [src/transformers/jsconfuser/calculator.ts:54-66]():
   - All cases must have exactly one return statement
   - Each return must contain a binary expression
   - Both operands of the binary expression must be identifiers
   - Only arithmetic operators are allowed: `+`, `-`, `*`, `/`

3. **Parameter Mapping** [src/transformers/jsconfuser/calculator.ts:68-77]():
   - Maps parameter positions to their identifier names
   - Identifies which parameter represents the operator index
   - Records which parameters are the operands

4. **Operator Extraction** [src/transformers/jsconfuser/calculator.ts:79-103]():
   - Extracts the numeric test value for each case
   - Maps test values to their corresponding operators
   - Records the parameter indices for left and right operands

The detected calculator functions are stored in a `CalcFunction` data structure:

```typescript
interface CalcFunction {
  identifier: string      // Function name
  operators: Operator[]   // Array of operator mappings
  operIndex: number       // Parameter position of operator
}

interface Operator {
  test: number           // Case test value
  operator: AllowedOperator  // '+' | '-' | '*' | '/'
  lhsIndex: number       // Left operand parameter position
  rhsIndex: number       // Right operand parameter position
}
```

Sources: [src/transformers/jsconfuser/calculator.ts:23-36](), [src/transformers/jsconfuser/calculator.ts:45-121]()

### Replacement Process

The `fix` method replaces calls to identified calculator functions with direct binary expressions:

```mermaid
graph LR
    subgraph "Transformation Flow"
        Find["find()<br/>Identify calculator functions"]
        Walk["Walk AST<br/>Find CallExpressions"]
        Match["Match callee identifier<br/>to known calculator"]
        Extract["Extract operator test value<br/>from arguments"]
        Lookup["Lookup operator<br/>from test value"]
        Replace["Replace CallExpression<br/>with BinaryExpression"]
        
        Find --> Walk
        Walk --> Match
        Match --> Extract
        Extract --> Lookup
        Lookup --> Replace
    end
```

The replacement algorithm [src/transformers/jsconfuser/calculator.ts:123-153]():

1. Walks the AST looking for `CallExpression` nodes
2. Checks if the callee identifier matches a known calculator function
3. Extracts the operator test value from the arguments at `operIndex`
4. Looks up the corresponding operator configuration
5. Constructs a `BinaryExpression` using:
   - Left operand from `arguments[operator.lhsIndex]`
   - Right operand from `arguments[operator.rhsIndex]`
   - Operator from `operator.operator`
6. Replaces the entire call expression with the binary expression

Sources: [src/transformers/jsconfuser/calculator.ts:123-153]()

### Example Transformation

**Before:**
```javascript
function calc(op, x, y) {
  switch(op) {
    case 5: return x + y;
    case 12: return x - y;
    case 8: return x * y;
    case 3: return x / y;
  }
}

let result = calc(12, a, b);  // Obfuscated subtraction
```

**After:**
```javascript
// Calculator function becomes dead code (removed by DeadCode transformer)
let result = a - b;  // Direct binary expression
```

Sources: [src/transformers/jsconfuser/calculator.ts]()

## JSCControlFlow Transformer

### Overview

The `JSCControlFlow` transformer handles two types of JSConfuser control flow obfuscation:
1. Switch discriminant transformations
2. While-loop-based control flow flattening with variable state simulation

This transformer is significantly more complex than `JSCCalculator` and uses sophisticated state tracking to reverse control flow obfuscation.

Sources: [src/transformers/jsconfuser/controlflow.ts:192-442]()

### Switch Discriminant Fix

#### Pattern Description

JSConfuser obfuscates switch statements by applying mathematical transformations to the discriminant and compensating in the case values. For example:

```javascript
// Original
switch(x) {
  case 1: /* ... */
  case 2: /* ... */
}

// Obfuscated
switch((x * 5) - 3) {
  case 2:  // Corresponds to x=1: (1*5)-3=2
  case 7:  // Corresponds to x=2: (2*5)-3=7
}
```

The `fixSwitch` method reverses this transformation.

Sources: [src/transformers/jsconfuser/controlflow.ts:361-437]()

#### Transformation Algorithm

```mermaid
graph TB
    Find["Find switch statement<br/>with identifier discriminant"]
    Locate["Locate variable definition<br/>using scope analysis"]
    Check["Check if init is<br/>BinaryExpression"]
    Extract["Extract transformation<br/>operators and operands"]
    Parse["Parse: (id op1 val1) op2 val2"]
    Inverse["Calculate inverse operators"]
    Transform["Transform each case value<br/>by applying inverse operations"]
    Update["Update discriminant<br/>to original identifier"]
    
    Find --> Locate
    Locate --> Check
    Check --> Extract
    Extract --> Parse
    Parse --> Inverse
    Inverse --> Transform
    Transform --> Update
```

The algorithm [src/transformers/jsconfuser/controlflow.ts:361-437]():

1. **Pattern Detection** [src/transformers/jsconfuser/controlflow.ts:365-375]():
   - Finds switch statements with identifier discriminants
   - Uses scope analysis to locate variable definitions
   - Checks that the initializer is a binary expression

2. **Transformation Extraction** [src/transformers/jsconfuser/controlflow.ts:386-407]():
   - Parses the nested binary expression: `((id * left) + right)`
   - Extracts the transformation operators and numeric values
   - Verifies all case test values are numeric

3. **Inverse Operator Calculation** [src/transformers/jsconfuser/controlflow.ts:37-50]():
   - Applies the `inverseOperator` function to reverse operations:
     - `+` → `-`
     - `-` → `+`
     - `*` → `/`
     - `/` → `*`

4. **Case Value Transformation** [src/transformers/jsconfuser/controlflow.ts:409-422]():
   - For each case, applies the inverse operations in reverse order
   - Updates case test values with the original values
   - Updates switch discriminant to the original identifier

5. **Cleanup** [src/transformers/jsconfuser/controlflow.ts:425-429]():
   - Removes the obfuscated variable declaration from the AST

Sources: [src/transformers/jsconfuser/controlflow.ts:361-437](), [src/transformers/jsconfuser/controlflow.ts:37-50]()

### Control Flow Deflattening

#### Pattern Description

JSConfuser creates complex control flow obfuscation using:
- While loops with additive binary expressions in the test condition
- Switch statements inside the while body
- Sequence expressions that update variable state
- Variables that act as state machines

The obfuscated pattern looks like:
```javascript
let state = <calculation>;
while ((var1 + var2 + ...) !== endValue) {
  switch(state) {
    case X: !(expr1, expr2, var1 += Y, state = Z); break;
    case Y: !(expr3, expr4, var2 -= A, state = B); break;
    // ...
  }
}
```

Sources: [src/transformers/jsconfuser/controlflow.ts:197-359]()

#### Variable State Simulation

The core of control flow deflattening is simulating variable state through the control flow. This is implemented using a `VarStack` map:

```typescript
type VarStack = Map<string, number>
```

The transformer maintains this stack and updates it as it simulates execution through the switch cases.

Sources: [src/transformers/jsconfuser/controlflow.ts:51]()

#### Key Helper Functions

The deflattening process uses several helper functions:

**1. `evaluateAssignmentExpr`** [src/transformers/jsconfuser/controlflow.ts:64-106]()

Evaluates assignment expressions and updates the variable stack:
- Handles all assignment operators: `=`, `+=`, `-=`, `*=`, `/=`, `%=`, `<<=`, `>>=`, `>>>=`, `&=`, `^=`, `|=`
- Updates the stack with the new variable value

**2. `updateIdentifiers`** [src/transformers/jsconfuser/controlflow.ts:107-119]()

Replaces identifiers in an AST node with their current values from the stack:
- Walks the AST
- Finds identifiers that exist in the stack
- Replaces them with numeric literals using `createLiteral`

**3. `evaluateBinaryExpr`** [src/transformers/jsconfuser/controlflow.ts:121-139]()

Evaluates complex binary expressions to numeric values:
- Updates identifiers using current stack values
- Uses the `Simplify` transformer to evaluate math
- Returns the numeric result

**4. `evaluateSequenceAssignments`** [src/transformers/jsconfuser/controlflow.ts:143-190]()

Processes sequence expressions containing assignments:
- Iterates through each expression in the sequence
- Identifies assignment expressions to tracked variables
- Evaluates the right-hand side using simplification passes
- Updates the variable stack with new values
- Marks evaluated assignments as empty statements

Sources: [src/transformers/jsconfuser/controlflow.ts:64-190]()

#### Deflattening Algorithm

```mermaid
graph TB
    FindWhile["Find while statement<br/>with additive test"]
    BuildStack["Build variable stack<br/>from identifiers in test"]
    InitStack["Initialize stack values<br/>from variable definitions"]
    FindSwitch["Find switch statement<br/>in while body"]
    SimLoop["Simulation Loop"]
    EvalTest["Evaluate while test<br/>against end state"]
    CheckEnd{{"While test == end?"}}
    EvalState["Evaluate state expression"]
    FindCase["Find matching switch case"]
    ExtractSeq["Extract sequence expression"]
    EvalSeq["Evaluate sequence assignments<br/>Update stack"]
    CollectExpr["Collect remaining expressions"]
    IncIter["Increment iteration"]
    ReplaceWhile["Replace while with<br/>flattened SequenceExpression"]
    
    FindWhile --> BuildStack
    BuildStack --> InitStack
    InitStack --> FindSwitch
    FindSwitch --> SimLoop
    SimLoop --> EvalTest
    EvalTest --> CheckEnd
    CheckEnd -->|"Yes"| ReplaceWhile
    CheckEnd -->|"No"| EvalState
    EvalState --> FindCase
    FindCase --> ExtractSeq
    ExtractSeq --> EvalSeq
    EvalSeq --> CollectExpr
    CollectExpr --> IncIter
    IncIter --> EvalTest
```

The `deflatten` method implements this algorithm [src/transformers/jsconfuser/controlflow.ts:197-359]():

1. **Pattern Detection** [src/transformers/jsconfuser/controlflow.ts:202-228]():
   - Finds while statements with binary expression tests
   - Verifies the test is additive (contains `+` operators)
   - Builds a variable stack from identifiers in the test expression

2. **Stack Initialization** [src/transformers/jsconfuser/controlflow.ts:229-253]():
   - Uses scope analysis to find variable definitions
   - Extracts initial numeric values
   - Populates the stack with starting values
   - Removes the variable declarations from the AST

3. **Switch Statement Discovery** [src/transformers/jsconfuser/controlflow.ts:254-276]():
   - Finds the switch statement in the while body
   - Locates the state variable definition
   - Extracts the initial state expression

4. **Simulation Loop** [src/transformers/jsconfuser/controlflow.ts:283-345]():
   - Evaluates the while test condition using the current stack
   - If the condition equals the end state, exits the loop
   - Otherwise:
     - Evaluates the state expression to determine which case to execute
     - Finds the matching switch case
     - Validates the case structure (2 consequents: expression + break)
     - Extracts the sequence expression
     - Evaluates assignments in the sequence, updating the stack
     - Collects the remaining (non-assignment) expressions
     - Increments the iteration counter

5. **Replacement** [src/transformers/jsconfuser/controlflow.ts:347-350]():
   - Replaces the entire while statement with a `SequenceExpression`
   - Flattens all collected expressions into a single sequence

Sources: [src/transformers/jsconfuser/controlflow.ts:197-359]()

#### Safety Mechanisms

The deflattening process includes several safety mechanisms:

1. **Iteration Limit** [src/transformers/jsconfuser/controlflow.ts:273-274]():
   - Maximum iterations set to the number of switch cases
   - Prevents infinite loops if simulation fails
   - Throws an error if limit exceeded

2. **Strict Validation** [src/transformers/jsconfuser/controlflow.ts:307-336]():
   - Validates case structure at each iteration
   - Checks for expected consequent types
   - Provides detailed error messages with current state

3. **Type Checking** [src/transformers/jsconfuser/controlflow.ts:73-76]():
   - Verifies stack values are numeric
   - Throws errors if unexpected types encountered

Sources: [src/transformers/jsconfuser/controlflow.ts:197-359]()

## Integration with Deobfuscation Pipeline

The JSConfuser transformers are not included in the default transformer pipeline. They must be explicitly specified when creating a Context or Deobfuscator instance.

### Pipeline Placement

When included, these transformers are typically placed:
- **JSCCalculator**: After initial simplification, before or alongside standard transformers
- **JSCControlFlow**: After StringDecoder but before final simplification passes

The exact placement depends on the specific obfuscation patterns in the target code.

Sources: [src/context.ts:130-179]()

### Interaction with Other Transformers

```mermaid
graph LR
    subgraph "JSConfuser Pipeline"
        Simplify1["Simplify"]
        JSCCalc["JSCCalculator"]
        JSCFlow["JSCControlFlow"]
        Simplify2["Simplify"]
        DeadCode["DeadCode"]
    end
    
    Simplify1 -->|"Evaluates constants"| JSCCalc
    JSCCalc -->|"Creates BinaryExpression nodes"| JSCFlow
    JSCFlow -->|"Uses Simplify internally"| Simplify2
    Simplify2 -->|"Exposes dead code"| DeadCode
```

**JSCCalculator Dependencies:**
- Uses `walk` utility for AST traversal
- Uses `Guard` type checks for node validation
- Uses `literalOrUnaryExpressionToNumber` for numeric extraction
- Generates `BinaryExpression` nodes that are processed by subsequent `Simplify` passes

**JSCControlFlow Dependencies:**
- Uses `Simplify` transformer internally for expression evaluation
- Uses `walk` and `findNodeAt` for AST traversal
- Uses `Guard` extensively for type checking
- Uses `literalOrUnaryExpressionToNumber` and `createLiteral` for numeric conversions
- Uses `mathEval` for binary operations
- Uses `escodegen` for debugging (code generation in logs)
- Requires scope analysis via `context.scopeManager`

Sources: [src/transformers/jsconfuser/calculator.ts:1-21](), [src/transformers/jsconfuser/controlflow.ts:1-35]()

## Technical Implementation Details

### Class Structure

Both transformers extend the abstract `Transformer` base class:

```typescript
export default class JSCCalculator extends Transformer<JSCCalculatorOptions> {
  functions: CalcFunction[] = []
  constructor(options: Partial<JSCCalculatorOptions>) {
    super('JSCCalculator', options)
  }
  public async transform(context: Context) {
    this.find(context).fix(context)
  }
}

export default class JSCControlFlow extends Transformer<JSCControlFlowOptions> {
  constructor(options: Partial<JSCControlFlowOptions>) {
    super('JSCControlFlow', options)
  }
  public async transform(context: Context) {
    this.fixSwitch(context).deflatten(context)
  }
}
```

Both follow a similar pattern:
- Constructor calls `super()` with transformer name
- `transform` method orchestrates the transformation
- Internal state is stored in instance variables
- Methods are chainable (return `this`)

Sources: [src/transformers/jsconfuser/calculator.ts:39-158](), [src/transformers/jsconfuser/controlflow.ts:192-442]()

### Allowed Operators

`JSCCalculator` restricts operator support to basic arithmetic:

| Operator | Description | Symbol |
|----------|-------------|--------|
| Addition | `+` | `+` |
| Subtraction | `-` | `-` |
| Multiplication | `*` | `*` |
| Division | `/` | `/` |

This limitation is enforced at [src/transformers/jsconfuser/calculator.ts:23]().

Sources: [src/transformers/jsconfuser/calculator.ts:23-24]()

### Debugging Support

`JSCControlFlow` includes extensive debugging capabilities:

- **DEBUG_LOG constant** [src/transformers/jsconfuser/controlflow.ts:59](): Enables verbose logging
- **log function** [src/transformers/jsconfuser/controlflow.ts:60-62](): Conditional logging wrapper
- **generateCode function** [src/transformers/jsconfuser/controlflow.ts:52-56](): Converts AST to string for debugging
- Logs variable stack state, expression evaluation steps, and iteration progress

The debugging output helps developers understand the simulation process and diagnose transformation failures.

Sources: [src/transformers/jsconfuser/controlflow.ts:52-62]()

### Error Handling

Both transformers use different error handling strategies:

**JSCCalculator:**
- Returns early from detection when patterns don't match
- No exceptions thrown during normal operation
- Failed matches simply skip the function

**JSCControlFlow:**
- Throws exceptions when patterns are malformed
- Provides detailed error messages with context
- Includes current state in error messages for debugging
- Example: `"Switch case not found (whileState = X, state = Y, stack = {...})"`

Sources: [src/transformers/jsconfuser/calculator.ts](), [src/transformers/jsconfuser/controlflow.ts:307-336]()

### Performance Considerations

**JSCCalculator:**
- O(n) complexity for finding functions
- O(m) complexity for fixing calls, where m is the number of call expressions
- Minimal memory overhead (only stores function metadata)

**JSCControlFlow:**
- Iterative simulation can be expensive for complex control flows
- Maximum iterations bounded by number of switch cases
- Memory usage includes variable stack and expression collections
- Uses immutable copies of expressions during evaluation [src/transformers/jsconfuser/controlflow.ts:124]()

The use of `immutate` (deep copy) in `JSCControlFlow` prevents side effects during evaluation but increases memory usage.

Sources: [src/transformers/jsconfuser/calculator.ts](), [src/transformers/jsconfuser/controlflow.ts:124]()

---

# Page: Utility Modules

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

# Page: AST Walking and Traversal

# AST Walking and Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/transformers/stringdecoder.ts](src/transformers/stringdecoder.ts)
- [src/util/walk.ts](src/util/walk.ts)

</details>



## Purpose and Scope

This page documents the core AST traversal utilities provided by [src/util/walk.ts](). These utilities enable depth-first traversal of JavaScript Abstract Syntax Trees with type-safe visitor callbacks, ancestor tracking, and range-based node search capabilities. All transformers in the deobfuscation pipeline depend on these utilities for AST manipulation.

For information about AST node type checking, see [Type Guards](#5.2). For general helper functions and node manipulation utilities, see [Helper Functions and Utilities](#5.3).

**Sources:** [src/util/walk.ts:1-126]()

## Core Functions Overview

The walk module exports two primary functions:

| Function | Purpose | Return Type | Key Features |
|----------|---------|-------------|--------------|
| `walk<TState>` | Depth-first AST traversal with visitors | `Node` | Type-safe callbacks, ancestor tracking, error handling |
| `findNodeAt<TNode>` | Range-based node search | `TNode \| undefined` | Type filtering, early exit optimization |

Both functions extend the functionality of `acorn-walk` with enhanced type safety and additional features required by the deobfuscation pipeline.

**Sources:** [src/util/walk.ts:54-86](), [src/util/walk.ts:96-125]()

## The walk Function

### Function Signature

```typescript
function walk<TState>(
  node: Node,
  visitors: Visitors<TState>,
  base?: RecursiveVisitors<TState>,
  state?: TState,
  _override?: NodeType
): Node
```

**Sources:** [src/util/walk.ts:54-60]()

### Walk Function Architecture

```mermaid
graph TD
    Entry["walk(node, visitors, base, state)"]
    Init["Initialize ancestors array<br/>ancestors: Node[] = []"]
    GetBase["Get base visitors<br/>(AcornBaseVisitors or custom)"]
    
    Recursive["Recursive function c(node, st, override)"]
    DetermineType["Determine node type<br/>type = override || node.type"]
    CheckVisitor["Check if custom visitor exists<br/>found = visitors[type]"]
    
    CheckNew["Is new node?<br/>node !== ancestors[last]"]
    PushAncestor["ancestors.push(node)"]
    
    CallBase["Call base visitor<br/>baseVisitors[type](node, st, c)"]
    
    HasCustom{"Custom visitor<br/>exists?"}
    TryCatch["Try-catch block"]
    CallCustom["Call custom visitor<br/>found(node, st || ancestors, ancestors)"]
    LogError["Log error to console<br/>Continue traversal"]
    
    PopAncestor["ancestors.pop()"]
    Return["Return original node"]
    
    Entry --> Init
    Init --> GetBase
    GetBase --> Recursive
    Recursive --> DetermineType
    DetermineType --> CheckVisitor
    CheckVisitor --> CheckNew
    CheckNew -->|Yes| PushAncestor
    CheckNew -->|No| CallBase
    PushAncestor --> CallBase
    CallBase --> HasCustom
    HasCustom -->|Yes| TryCatch
    HasCustom -->|No| PopAncestor
    TryCatch --> CallCustom
    CallCustom -->|Error| LogError
    CallCustom -->|Success| PopAncestor
    LogError --> PopAncestor
    PopAncestor --> Return
```

**Sources:** [src/util/walk.ts:61-86]()

### Visitor Type Definitions

The walk function uses strongly-typed visitor callbacks that provide compile-time safety:

```typescript
type WalkerFn<T extends NodeType, TState> = (
  node: NodeByType<T>,
  state: TState | Node[],
  ancestors: Node[]
) => any

type Visitors<TState> = {
  [type in NodeType]?: WalkerFn<type, TState>
}
```

Each visitor callback receives:
1. **node**: The current AST node, narrowed to the specific type
2. **state**: Either custom state object or the ancestors array
3. **ancestors**: Complete path from root to current node

**Sources:** [src/util/walk.ts:36-43]()

### Ancestor Tracking Mechanism

The walk function maintains an `ancestors` array that tracks the complete path from the root node to the current node being visited. This enables transformers to analyze parent context:

```mermaid
graph LR
    subgraph "Ancestors Array During Traversal"
        A0["Program"]
        A1["FunctionDeclaration"]
        A2["BlockStatement"]
        A3["VariableDeclaration"]
        A4["VariableDeclarator"]
        A5["Current: CallExpression"]
    end
    
    A0 --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A5
    
    Note["ancestors = [Program, FunctionDeclaration,<br/>BlockStatement, VariableDeclaration,<br/>VariableDeclarator, CallExpression]"]
```

The ancestor tracking logic:
- Checks if current node is new: `node !== ancestors[ancestors.length - 1]`
- Pushes node before traversing children: `ancestors.push(node)`
- Pops node after children are processed: `ancestors.pop()`

**Sources:** [src/util/walk.ts:61-67](), [src/util/walk.ts:83]()

## The findNodeAt Function

### Function Signature

```typescript
function findNodeAt<TNode extends Node>(
  node: Node,
  range: [number, number],
  test: TNode['type'],
  base?: RecursiveVisitors<{}>
): TNode | undefined
```

The `findNodeAt` function performs range-based node search with type filtering, returning the first node that matches both the position range and the specified type.

**Sources:** [src/util/walk.ts:96-100]()

### Search Algorithm

```mermaid
graph TD
    Start["findNodeAt(node, [start, end], test, base)"]
    InitBase["Get base visitors<br/>(AcornBaseVisitors or custom)"]
    
    Recursive["Recursive function c(node, _st, override)"]
    GetType["type = override || node.type"]
    
    CheckRange{"node.start <= start &&<br/>node.end >= end?"}
    ContinueTraversal["baseVisitors[type](node, {}, c)"]
    
    CheckExact{"node.start === start &&<br/>node.end === end &&<br/>node.type === test?"}
    ThrowFound["throw new Found<TNode>(node)"]
    
    CatchFound{"Catch Found<br/>exception?"}
    ReturnNode["return ex.node"]
    Rethrow["throw ex"]
    ReturnUndef["return undefined"]
    
    Start --> InitBase
    InitBase --> Recursive
    Recursive --> GetType
    GetType --> CheckRange
    CheckRange -->|Yes| ContinueTraversal
    CheckRange -->|No| ReturnUndef
    ContinueTraversal --> CheckExact
    CheckExact -->|Yes| ThrowFound
    CheckExact -->|No| ReturnUndef
    ThrowFound --> CatchFound
    CatchFound -->|Yes| ReturnNode
    CatchFound -->|No| Rethrow
```

The function uses an exception-based early exit strategy via the `Found` class:

```typescript
class Found<TNode extends Node> {
  node: TNode
  constructor(node: TNode) {
    this.node = node
  }
}
```

This allows the search to terminate immediately upon finding a matching node, avoiding unnecessary traversal.

**Sources:** [src/util/walk.ts:88-93](), [src/util/walk.ts:96-125]()

## Visitor Pattern in Practice

### Basic Visitor Usage

Transformers use the walk function by providing a visitors object with callbacks for specific node types:

```typescript
walk(context.ast, {
  VariableDeclaration(node, _, ancestors) {
    // Process variable declarations
  },
  FunctionDeclaration(node, _, ancestors) {
    // Process function declarations
  },
  CallExpression(node, _, ancestors) {
    // Process call expressions
  }
})
```

**Sources:** [src/transformers/stringdecoder.ts:232-270]()

### Visitor Execution Order

```mermaid
graph TD
    Root["Program Node"]
    
    subgraph "Depth-First Traversal"
        N1["1. Visit Program<br/>(base visitor)"]
        N2["2. Visit Program<br/>(custom visitor if exists)"]
        
        N3["3. Visit Child 1<br/>(recurse)"]
        N4["4. Visit Child 1's children<br/>(recurse)"]
        
        N5["5. Visit Child 2<br/>(recurse)"]
        N6["6. Visit Child 2's children<br/>(recurse)"]
    end
    
    Root --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    
    Note["For each node:<br/>1. Base visitor runs (traverses children)<br/>2. Custom visitor runs (if provided)<br/>3. Process repeats for children"]
```

**Key characteristics:**
- Base visitors from `acorn-walk` always run first to traverse children
- Custom visitors run after base visitors but still during traversal
- Visitors are called in depth-first order

**Sources:** [src/util/walk.ts:68-72]()

### StringDecoder Walk Usage Example

The StringDecoder transformer demonstrates complex multi-phase walking:

```mermaid
graph LR
    subgraph "StringDecoder Transformer Phases"
        P1["stringsFinder()"]
        P2["funcFinder()"]
        P3["shiftFinder()"]
        P4["varReferenceFinder()"]
        P5["fnReferenceFinder()"]
        P6["decoder()"]
    end
    
    P1 -->|"walk(ast, { VariableDeclaration,<br/>FunctionDeclaration })"| P2
    P2 -->|"walk(ast, { FunctionDeclaration })"| P3
    P3 -->|"walk(ast, { ExpressionStatement })"| P4
    P4 -->|"walk(ast, { VariableDeclaration })"| P5
    P5 -->|"walk(ast, { FunctionDeclaration })"| P6
    P6 -->|"walk(ast, { CallExpression })"| Done["Complete"]
```

Each phase uses walk to find specific patterns:
- **stringsFinder**: Locates string arrays in `VariableDeclaration` and `FunctionDeclaration` nodes
- **funcFinder**: Identifies decoder functions
- **shiftFinder**: Finds push/shift IIFE patterns
- **varReferenceFinder**: Tracks variable references to decoders
- **fnReferenceFinder**: Tracks function wrappers around decoders
- **decoder**: Replaces all decoder calls with decoded strings

**Sources:** [src/transformers/stringdecoder.ts:229-325](), [src/transformers/stringdecoder.ts:328-578](), [src/transformers/stringdecoder.ts:675-773](), [src/transformers/stringdecoder.ts:898-937](), [src/transformers/stringdecoder.ts:940-1052](), [src/transformers/stringdecoder.ts:1055-1104]()

## State Management

### State Threading

The walk function supports optional state threading, allowing data to be passed through the traversal:

```typescript
interface MyState {
  counter: number
  found: string[]
}

const state: MyState = { counter: 0, found: [] }

walk(context.ast, {
  CallExpression(node, state: MyState) {
    state.counter++
    state.found.push(node.callee.name)
  }
}, undefined, state)
```

### State vs Ancestors

When no explicit state is provided, the `state` parameter receives the `ancestors` array:

```typescript
walk(context.ast, {
  CallExpression(node, state, ancestors) {
    // state === ancestors (Node[])
    // ancestors === ancestors (Node[])
  }
})
```

This design allows visitors to access ancestor context even when no custom state is needed.

**Sources:** [src/util/walk.ts:72]()

## Error Handling Strategy

### Try-Catch Wrapper

The walk function wraps custom visitor execution in a try-catch block to prevent a single visitor error from crashing the entire traversal:

```mermaid
graph TD
    CallVisitor["found(node, st || ancestors, ancestors)"]
    TryCatch{"Try"}
    Success["Continue traversal"]
    Error["Catch error"]
    LogError["console.error with node and error details"]
    Continue["Continue to next node"]
    
    CallVisitor --> TryCatch
    TryCatch -->|Success| Success
    TryCatch -->|Error| Error
    Error --> LogError
    LogError --> Continue
```

Error output includes:
- Error message: `"Caught an error while attempting to run AST visitor!"`
- Current node being processed
- The caught exception

This defensive approach ensures that a bug in one transformer doesn't prevent other transformers from running.

**Sources:** [src/util/walk.ts:73-82]()

### Exception-Based Early Exit

The `findNodeAt` function uses a custom `Found` exception for early exit optimization:

```typescript
try {
  // Traverse tree
  if (matchesConditions) {
    throw new Found<TNode>(node)
  }
} catch (ex) {
  if (ex instanceof Found) return ex.node as TNode
  throw ex
}
```

This pattern allows the search to terminate immediately without traversing unnecessary subtrees.

**Sources:** [src/util/walk.ts:105-124]()

## Integration with acorn-walk

### Base Visitors

The walk module extends `acorn-walk` rather than reimplementing traversal logic:

```typescript
import { base as AcornBaseVisitors } from 'acorn-walk'

const baseVisitors = base || AcornBaseVisitors
baseVisitors[type]!(node as any, st, c as any)
```

The base visitors from `acorn-walk` handle the actual tree traversal, visiting children in the correct order. The walk function adds:
1. Ancestor tracking
2. Type-safe custom visitor callbacks
3. Error handling
4. State threading

**Sources:** [src/util/walk.ts:30](), [src/util/walk.ts:62](), [src/util/walk.ts:68]()

### Recursive Visitor Types

The module defines types for recursive base visitors:

```typescript
type RecursiveWalkerFn<T extends NodeType, TState> = (
  node: NodeByType<T>,
  state: TState | undefined,
  callback: WalkerCallback<TState>
) => void

type RecursiveVisitors<TState> = {
  [type in NodeType]?: RecursiveWalkerFn<type, TState>
}
```

These types allow custom base visitor implementations to be provided as the `base` parameter, though this is rarely used in practice.

**Sources:** [src/util/walk.ts:45-52]()

## Common Usage Patterns

### Pattern 1: Simple Node Collection

Collecting all nodes of a specific type:

```typescript
const callExpressions: CallExpression[] = []

walk(context.ast, {
  CallExpression(node) {
    callExpressions.push(node)
  }
})
```

### Pattern 2: Conditional Node Removal

Marking nodes for removal during traversal:

```typescript
const nodesToRemove: string[] = []

walk(context.ast, {
  VariableDeclaration(node) {
    for (const decl of node.declarations) {
      if (shouldRemove(decl)) {
        nodesToRemove.push(`${decl.start}!${decl.end}`)
      }
    }
    node.declarations = node.declarations.filter(
      d => !nodesToRemove.includes(`${d.start}!${d.end}`)
    )
  }
})
```

**Sources:** [src/transformers/stringdecoder.ts:234-268]()

### Pattern 3: Nested Walking

Walking within a visitor callback to analyze subtrees:

```typescript
walk(context.ast, {
  FunctionDeclaration(node) {
    let foundPattern = false
    
    walk(node, {
      CallExpression(innerNode) {
        if (matchesPattern(innerNode)) {
          foundPattern = true
        }
      }
    })
    
    if (foundPattern) {
      processNode(node)
    }
  }
})
```

**Sources:** [src/transformers/stringdecoder.ts:793-813]()

### Pattern 4: Ancestor Context Analysis

Using ancestors to check parent node types:

```typescript
walk(context.ast, {
  Identifier(node, _, ancestors) {
    const parent = ancestors[ancestors.length - 2]
    
    if (Guard.isMemberExpression(parent)) {
      // Identifier is part of member expression
    } else if (Guard.isVariableDeclarator(parent)) {
      // Identifier is a variable name
    }
  }
})
```

## Performance Considerations

### Traversal Complexity

- **Time Complexity**: O(n) where n is the number of nodes in the AST
- **Space Complexity**: O(h) for ancestors array where h is tree height

### Optimization Techniques

1. **Early Exit**: Use `findNodeAt` with exceptions when searching for a single node
2. **Visitor Filtering**: Only provide visitors for node types you need to process
3. **Subtree Skipping**: Return early from visitors to avoid processing children when possible
4. **State Reuse**: Pass state objects rather than creating new ones in each visitor

### Walk Call Frequency

The StringDecoder transformer makes multiple walk passes:
- 6+ separate walk calls in `transform()` method
- Additional nested walk calls in specific phases
- Each walk traverses the entire AST

This demonstrates that multiple passes are acceptable and necessary for complex transformations.

**Sources:** [src/transformers/stringdecoder.ts:1106-1124]()

## License and Attribution

The walk module is based on code from the acorn-walk project:

- **License**: MIT License
- **Copyright**: (C) 2012-2020 by various contributors
- **Original Source**: [acorn-walk/src/index.js](https://github.com/acornjs/acorn/blob/49ac049201/acorn-walk/src/index.js)

Enhancements made in this implementation:
- TypeScript type safety with generic state
- Ancestor tracking mechanism
- Error handling wrapper
- `findNodeAt` range-based search function

**Sources:** [src/util/walk.ts:1-28]()

---

# Page: Type Guards

# Type Guards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/transformers/simplify.ts](src/transformers/simplify.ts)
- [src/util/guard.ts](src/util/guard.ts)

</details>



## Purpose and Scope

Type guards are TypeScript utility functions that perform runtime type checking and enable type narrowing for Abstract Syntax Tree (AST) nodes. This document covers the type guard functions provided by the `src/util/guard.ts` module, their categorization, implementation patterns, and usage throughout the transformer system.

For information about AST traversal mechanisms that use these type guards, see [AST Walking and Traversal](#5.1). For general helper utilities, see [Helper Functions and Utilities](#5.3).

Sources: [src/util/guard.ts:1-151]()

## Overview

Type guards provide type-safe node validation during AST traversal. Each guard function accepts a generic `Node` and returns a type predicate that narrows the node to a specific AST node type. This enables TypeScript's type system to understand the structure of the node after validation, providing compile-time safety and IntelliSense support.

The guard module exports 26+ type guard functions covering all major AST node types used during deobfuscation transformations.

Sources: [src/util/guard.ts:1-151]()

## Type Guard Categories

### Literal Type Guards

Literal guards validate and narrow literal value nodes, with specialized functions for different literal types:

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `isLiteral()` | `Literal` | Base literal check for any value type |
| `isLiteralString()` | `StringLiteral` | Validates string literals |
| `isLiteralNumeric()` | `NumericLiteral` | Validates numeric literals |
| `isLiteralBoolean()` | `BooleanLiteral` | Validates boolean literals |

The literal guards check both the node type and the value type, ensuring complete type safety:

```typescript
// isLiteralString validates node.type === 'Literal' AND typeof node.value === 'string'
if (isLiteralString(node)) {
  // TypeScript knows node.value is string
  const length = node.value.length
}
```

Sources: [src/util/guard.ts:43-56]()

### Expression Type Guards

Expression guards validate various expression node types:

| Function | Return Type | Description |
|----------|-------------|-------------|
| `isUnaryExpression()` | `UnaryExpression` | Unary operations like `-x` or `!x` |
| `isUnaryExpressionNumeric()` | `NumericUnaryExpression` | Numeric unary expressions (e.g., `-123`) |
| `isBinaryExpression()` | `BinaryExpression` | Binary operations like `a + b` |
| `isLogicalExpression()` | `LogicalExpression` | Logical operations like `a && b` |
| `isAssignmentExpression()` | `AssignmentExpression` | Assignment operations like `x = y` |
| `isUpdateExpression()` | `UpdateExpression` | Update operations like `x++` |
| `isCallExpression()` | `CallExpression` | Function calls like `fn()` |
| `isMemberExpression()` | `MemberExpression` | Property access like `obj.prop` |
| `isArrayExpression()` | `ArrayExpression` | Array literals like `[1, 2, 3]` |
| `isObjectExpression()` | `ObjectExpression` | Object literals like `{a: 1}` |
| `isSequenceExpression()` | `SequenceExpression` | Comma-separated expressions |
| `isArrowFunctionExpression()` | `ArrowFunctionExpression` | Arrow functions like `() => {}` |
| `isFunctionExpression()` | `FunctionExpression` | Function expressions |

Sources: [src/util/guard.ts:58-150]()

### Statement Type Guards

Statement guards validate various statement node types:

| Function | Return Type | Description |
|----------|-------------|-------------|
| `isExpressionStatement()` | `ExpressionStatement` | Expression wrapped as statement |
| `isReturnStatement()` | `ReturnStatement` | Return statements |
| `isVariableDeclaration()` | `VariableDeclaration` | Variable declarations |
| `isBlockStatement()` | `BlockStatement` | Block statements `{ ... }` |
| `isIfStatement()` | `IfStatement` | If/else statements |
| `isForStatement()` | `ForStatement` | For loops |
| `isSwitchStatement()` | `SwitchStatement` | Switch statements |

Sources: [src/util/guard.ts:68-142]()

### Identifier and Function Guards

Specialized guards for identifiers and function declarations:

| Function | Return Type | Description |
|----------|-------------|-------------|
| `isIdentifier()` | `Identifier` | Variable/function identifiers |
| `isPrivateIdentifier()` | `PrivateIdentifier` | Private class field identifiers |
| `isFunctionDeclaration()` | `FunctionDeclaration` | Function declarations |

Sources: [src/util/guard.ts:39-110]()

## Type Guard Architecture

### Type Guard to AST Node Type Mapping

```mermaid
graph TB
    subgraph "guard.ts Module"
        GuardExports["26+ Type Guard Functions"]
    end
    
    subgraph "Literal Guards"
        isLiteral["isLiteral(node)"]
        isLiteralString["isLiteralString(node)"]
        isLiteralNumeric["isLiteralNumeric(node)"]
        isLiteralBoolean["isLiteralBoolean(node)"]
    end
    
    subgraph "Expression Guards"
        isUnaryExpression["isUnaryExpression(node)"]
        isUnaryExpressionNumeric["isUnaryExpressionNumeric(node)"]
        isBinaryExpression["isBinaryExpression(node)"]
        isCallExpression["isCallExpression(node)"]
        isMemberExpression["isMemberExpression(node)"]
        isSequenceExpression["isSequenceExpression(node)"]
        isArrayExpression["isArrayExpression(node)"]
        isObjectExpression["isObjectExpresesion(node)"]
        isLogicalExpression["isLogicalExpression(node)"]
        isAssignmentExpression["isAssignmentExpression(node)"]
    end
    
    subgraph "Statement Guards"
        isExpressionStatement["isExpressionStatement(node)"]
        isReturnStatement["isReturnStatement(node)"]
        isVariableDeclaration["isVariableDeclaration(node)"]
        isBlockStatement["isBlockStatement(node)"]
        isIfStatement["isIfStatement(node)"]
        isForStatement["isForStatement(node)"]
        isSwitchStatement["isSwitchStatement(node)"]
    end
    
    subgraph "Function Guards"
        isFunctionExpression["isFunctionExpression(node)"]
        isArrowFunctionExpression["isArrowFunctionExpression(node)"]
        isFunctionDeclaration["isFunctionDeclaration(node)"]
    end
    
    subgraph "Identifier Guards"
        isIdentifier["isIdentifier(node)"]
        isPrivateIdentifier["isPrivateIdentifier(node)"]
    end
    
    GuardExports --> isLiteral
    GuardExports --> isLiteralString
    GuardExports --> isLiteralNumeric
    GuardExports --> isLiteralBoolean
    GuardExports --> isUnaryExpression
    GuardExports --> isUnaryExpressionNumeric
    GuardExports --> isBinaryExpression
    GuardExports --> isCallExpression
    GuardExports --> isMemberExpression
    GuardExports --> isSequenceExpression
    GuardExports --> isArrayExpression
    GuardExports --> isObjectExpression
    GuardExports --> isLogicalExpression
    GuardExports --> isAssignmentExpression
    GuardExports --> isExpressionStatement
    GuardExports --> isReturnStatement
    GuardExports --> isVariableDeclaration
    GuardExports --> isBlockStatement
    GuardExports --> isIfStatement
    GuardExports --> isForStatement
    GuardExports --> isSwitchStatement
    GuardExports --> isFunctionExpression
    GuardExports --> isArrowFunctionExpression
    GuardExports --> isFunctionDeclaration
    GuardExports --> isIdentifier
    GuardExports --> isPrivateIdentifier
```

Sources: [src/util/guard.ts:1-151]()

### Implementation Pattern

All type guards follow a consistent implementation pattern:

```mermaid
graph LR
    Input["Input: Node<br/>(generic AST node)"]
    TypeCheck["Type String Check<br/>node.type === 'NodeType'"]
    ValueCheck["Optional Value Check<br/>(for literals)"]
    TypePredicate["Return Type Predicate<br/>node is SpecificType"]
    
    Input --> TypeCheck
    TypeCheck --> ValueCheck
    ValueCheck --> TypePredicate
```

The basic type guard structure checks the `type` property:

```typescript
export function isIdentifier(node: Node): node is Identifier {
  return node.type === 'Identifier'
}
```

Composite guards combine type and value checks:

```typescript
export function isLiteralNumeric(node: Node): node is NumericLiteral {
  return isLiteral(node) && typeof node.value === 'number'
}
```

Complex guards validate nested structures:

```typescript
export function isUnaryExpressionNumeric(
  node: Node
): node is NumericUnaryExpression {
  return isUnaryExpression(node) && isLiteralNumeric(node.argument)
}
```

Sources: [src/util/guard.ts:39-66]()

## Usage in Transformers

### Type Guards in Simplify Transformer

The Simplify transformer demonstrates extensive type guard usage across all transformation passes:

```mermaid
graph TB
    subgraph "Simplify Transformer Methods"
        stringConcat["stringConcat()<br/>String concatenation"]
        math["math()<br/>Math evaluation"]
        truthyFalsy["truthyFalsy()<br/>Boolean reduction"]
        literalComparison["literalComparison()<br/>Comparison evaluation"]
        conditionalExpression["conditionalExpression()<br/>Ternary simplification"]
        fixProxies["fixProxies()<br/>IIFE inlining"]
        logicalExpression["logicalExpression()<br/>Logical to if-statement"]
    end
    
    subgraph "Type Guards Used"
        isLiteralString["isLiteralString()"]
        isLiteralNumeric["isLiteralNumeric()"]
        isLiteralBoolean["isLiteralBoolean()"]
        isUnaryExpressionNumeric["isUnaryExpressionNumeric()"]
        isArrayExpression["isArrayExpression()"]
        isFunctionExpression["isFunctionExpression()"]
        isArrowFunctionExpression["isArrowFunctionExpression()"]
        isBlockStatement["isBlockStatement()"]
        isReturnStatement["isReturnStatement()"]
        isCallExpression["isCallExpression()"]
        isIdentifier["isIdentifier()"]
        isLiteral["isLiteral()"]
        isExpressionStatement["isExpressionStatement()"]
        isLogicalExpression["isLogicalExpression()"]
        isBinaryExpression["isBinaryExpression()"]
        isSequenceExpression["isSequenceExpression()"]
    end
    
    stringConcat --> isLiteralString
    math --> isUnaryExpressionNumeric
    math --> isLiteralNumeric
    truthyFalsy --> isArrayExpression
    truthyFalsy --> isLiteralBoolean
    truthyFalsy --> isLiteralNumeric
    literalComparison --> isLiteralNumeric
    literalComparison --> isUnaryExpressionNumeric
    literalComparison --> isLiteralString
    literalComparison --> isLiteral
    conditionalExpression --> isLiteralBoolean
    fixProxies --> isFunctionExpression
    fixProxies --> isArrowFunctionExpression
    fixProxies --> isBlockStatement
    fixProxies --> isReturnStatement
    fixProxies --> isCallExpression
    fixProxies --> isLiteral
    fixProxies --> isIdentifier
    logicalExpression --> isExpressionStatement
    logicalExpression --> isLogicalExpression
    logicalExpression --> isBinaryExpression
    logicalExpression --> isSequenceExpression
```

Sources: [src/transformers/simplify.ts:1-410](), [src/util/guard.ts:1-151]()

### String Concatenation Example

The `stringConcat()` method uses type guards to safely validate and merge string literals:

```typescript
// From Simplify transformer
BinaryExpression(node) {
  if (
    Guard.isLiteralString(node.left) &&
    Guard.isLiteralString(node.right) &&
    node.operator === '+'
  ) {
    // TypeScript knows node.left.value and node.right.value are strings
    sp<Literal>(node, {
      type: 'Literal',
      value: node.left.value + node.right.value,
    })
  }
}
```

Without type guards, accessing `node.left.value` would require unsafe type assertions or produce TypeScript errors.

Sources: [src/transformers/simplify.ts:91-107]()

### Math Evaluation Example

The `math()` method demonstrates composite guard usage:

```typescript
// First convert unary expressions to numeric literals
if (Guard.isUnaryExpressionNumeric(node.left)) {
  sp<NumericLiteral>(node.left, {
    type: 'Literal',
    value: unaryExpressionToNumber(node.left),
  })
}

// Then evaluate if both sides are numeric
if (
  Guard.isLiteralNumeric(node.left) &&
  Guard.isLiteralNumeric(node.right)
) {
  const val = mathEval(node.left.value, node.operator, node.right.value)
  sp<any>(node, createLiteral(val))
}
```

The guards ensure:
1. `isUnaryExpressionNumeric()` validates the node is a unary expression with a numeric literal argument
2. `isLiteralNumeric()` validates the node is a numeric literal, enabling safe access to `.value` as a number

Sources: [src/transformers/simplify.ts:110-148]()

### Complex Validation in fixProxies

The `fixProxies()` method chains multiple type guards to validate IIFE proxy patterns:

```typescript
CallExpression(cx) {
  // Validate callee is function expression or arrow function
  if (
    !Guard.isFunctionExpression(cx.callee) &&
    !Guard.isArrowFunctionExpression(cx.callee)
  )
    return
  
  // Validate function body is block statement
  if (!Guard.isBlockStatement(cx.callee.body)) return
  
  // Validate single statement in body
  if (cx.callee.body.body.length !== 1) return
  
  // Validate that statement is return statement
  if (!Guard.isReturnStatement(cx.callee.body.body[0])) return
  
  const retn = cx.callee.body.body[0].argument
  if (!retn) return
  
  // Validate return value is function or call expression
  if (Guard.isCallExpression(retn)) {
    if (
      !cx.arguments.every(
        (a) => Guard.isLiteral(a) || Guard.isIdentifier(a)
      )
    )
      return
    // Safe to process...
  }
}
```

Each guard narrows the type, building confidence in the structure before performing transformations.

Sources: [src/transformers/simplify.ts:345-396]()

## Type Guard Dependencies

### Import Pattern in Transformers

Transformers import the entire guard module with a namespace import:

```typescript
import * as Guard from '../util/guard'

// Usage:
if (Guard.isLiteralString(node)) { ... }
if (Guard.isBinaryExpression(node)) { ... }
```

This pattern provides:
- Clear namespace separation (`Guard.` prefix)
- No naming conflicts with other utilities
- Consistent access pattern across all transformers
- Auto-completion support for all guard functions

Sources: [src/transformers/simplify.ts:17]()

### Type Definition Dependencies

Type guards depend on type definitions from `src/util/types`:

```mermaid
graph TB
    TypesModule["src/util/types.ts"]
    GuardModule["src/util/guard.ts"]
    Transformers["All Transformers"]
    
    TypesModule --> GuardModule
    TypesModule --> Transformers
    GuardModule --> Transformers
    
    subgraph "Type Definitions"
        Literal["Literal types:<br/>StringLiteral<br/>NumericLiteral<br/>BooleanLiteral"]
        Expression["Expression types:<br/>UnaryExpression<br/>BinaryExpression<br/>CallExpression"]
        Statement["Statement types:<br/>ExpressionStatement<br/>ReturnStatement<br/>BlockStatement"]
    end
    
    TypesModule --> Literal
    TypesModule --> Expression
    TypesModule --> Statement
    
    GuardModule -.->|"narrows to"| Literal
    GuardModule -.->|"narrows to"| Expression
    GuardModule -.->|"narrows to"| Statement
```

Sources: [src/util/guard.ts:1-35](), [src/transformers/simplify.ts:1-14]()

## Type Narrowing Workflow

### Guard-Based Type Narrowing Flow

```mermaid
flowchart TD
    Start["Receive Generic Node<br/>type: Node"]
    Guard1["Apply Type Guard<br/>Guard.isLiteralString(node)"]
    Check1{Guard Returns<br/>true?}
    Narrowed1["Type Narrowed<br/>type: StringLiteral"]
    Access1["Safe Property Access<br/>node.value is string"]
    
    Guard2["Apply Different Guard<br/>Guard.isCallExpression(node)"]
    Check2{Guard Returns<br/>true?}
    Narrowed2["Type Narrowed<br/>type: CallExpression"]
    Access2["Safe Property Access<br/>node.callee, node.arguments"]
    
    NoMatch["No Type Match<br/>Skip or Return"]
    
    Start --> Guard1
    Guard1 --> Check1
    Check1 -->|Yes| Narrowed1
    Check1 -->|No| Guard2
    Narrowed1 --> Access1
    
    Guard2 --> Check2
    Check2 -->|Yes| Narrowed2
    Check2 -->|No| NoMatch
    Narrowed2 --> Access2
```

Sources: [src/util/guard.ts:1-151](), [src/transformers/simplify.ts:91-148]()

## Guard Function Reference Table

Complete reference of all exported guard functions:

| Category | Function | Type Predicate | Line Range |
|----------|----------|----------------|------------|
| Identifier | `isPrivateIdentifier()` | `PrivateIdentifier` | [39-41]() |
| Literal | `isLiteral()` | `Literal` | [43-45]() |
| Literal | `isLiteralString()` | `StringLiteral` | [46-48]() |
| Literal | `isLiteralNumeric()` | `NumericLiteral` | [50-52]() |
| Literal | `isLiteralBoolean()` | `BooleanLiteral` | [54-56]() |
| Expression | `isUnaryExpression()` | `UnaryExpression` | [58-60]() |
| Expression | `isUnaryExpressionNumeric()` | `NumericUnaryExpression` | [62-66]() |
| Statement | `isExpressionStatement()` | `ExpressionStatement` | [68-70]() |
| Expression | `isSequenceExpression()` | `SequenceExpression` | [72-74]() |
| Expression | `isAssignmentExpression()` | `AssignmentExpression` | [76-79]() |
| Statement | `isReturnStatement()` | `ReturnStatement` | [82-84]() |
| Statement | `isVariableDeclaration()` | `VariableDeclaration` | [86-88]() |
| Expression | `isArrayExpression()` | `ArrayExpression` | [90-92]() |
| Identifier | `isIdentifier()` | `Identifier` | [94-96]() |
| Function | `isArrowFunctionExpression()` | `ArrowFunctionExpression` | [98-102]() |
| Function | `isFunctionExpression()` | `FunctionExpression` | [104-106]() |
| Function | `isFunctionDeclaration()` | `FunctionDeclaration` | [108-110]() |
| Expression | `isUpdateExpression()` | `UpdateExpression` | [112-114]() |
| Expression | `isCallExpression()` | `CallExpression` | [116-118]() |
| Statement | `isBlockStatement()` | `BlockStatement` | [120-122]() |
| Statement | `isSwitchStatement()` | `SwitchStatement` | [124-126]() |
| Expression | `isBinaryExpression()` | `BinaryExpression` | [128-130]() |
| Expression | `isMemberExpression()` | `MemberExpression` | [132-134]() |
| Statement | `isIfStatement()` | `IfStatement` | [136-138]() |
| Statement | `isForStatement()` | `ForStatement` | [140-142]() |
| Expression | `isObjectExpression()` | `ObjectExpression` | [144-146]() |
| Expression | `isLogicalExpression()` | `LogicalExpression` | [148-150]() |

Sources: [src/util/guard.ts:39-150]()

## Benefits and Design Rationale

### Type Safety Benefits

Type guards provide multiple layers of safety:

1. **Compile-time Type Checking**: TypeScript validates that properties accessed after a guard check are valid for the narrowed type
2. **Runtime Validation**: Guards verify the actual node structure at runtime, preventing invalid transformations
3. **IntelliSense Support**: IDE auto-completion suggests valid properties after type narrowing
4. **Refactoring Safety**: Type changes propagate through the codebase, catching incompatibilities

### Performance Considerations

Type guards are lightweight runtime checks:
- Single property comparison for most guards
- Composition through function calls for complex guards
- No reflection or deep inspection required
- Negligible overhead during AST traversal

### Consistency Across Transformers

The centralized guard module ensures:
- Uniform validation logic across all transformers
- Single source of truth for node type checking
- Easier maintenance when type definitions change
- Consistent naming conventions (`is` prefix)

Sources: [src/util/guard.ts:1-151](), [src/transformers/simplify.ts:1-410]()

---

# Page: Helper Functions and Utilities

# Helper Functions and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/transformers/controlflow.ts](src/transformers/controlflow.ts)
- [src/transformers/jsconfuser/calculator.ts](src/transformers/jsconfuser/calculator.ts)
- [src/transformers/jsconfuser/controlflow.ts](src/transformers/jsconfuser/controlflow.ts)
- [src/util/helpers.ts](src/util/helpers.ts)
- [src/util/translator.ts](src/util/translator.ts)

</details>



This page documents the shared utility functions used throughout the synchrony codebase for common operations on AST nodes. These utilities provide essential functionality for node manipulation, type conversion, and AST filtering that transformers rely on heavily.

For AST traversal utilities, see [AST Walking and Traversal](#5.1). For type checking utilities, see [Type Guards](#5.2).

## Overview

The helper utilities fall into four main categories:

1. **Node Manipulation** - Deep copying and in-place node replacement
2. **String/Identifier Conversion** - Extracting string values from AST nodes
3. **Numeric Translation** - Converting AST nodes to JavaScript numbers
4. **AST Filtering** - Removing unwanted statement types

These utilities are located in [src/util/helpers.ts]() and [src/util/translator.ts](), with the `sp` function defined in [src/util/types.ts]().

Sources: [src/util/helpers.ts:1-18](), [src/util/translator.ts:1-59]()

## Utility Function Architecture

```mermaid
graph TB
    subgraph "Node Manipulation"
        immutate["immutate(item: any)<br/>Deep copy via JSON"]
        sp["sp&lt;T&gt;(target, replacement)<br/>In-place node replacement"]
    end
    
    subgraph "String Conversion"
        litOrIdToStr["literalOrIdentifierToString(node)<br/>Extract string from Literal/Identifier"]
    end
    
    subgraph "Numeric Translation"
        litOrUnaryToNum["literalOrUnaryExpressionToNumber(node, pi?)<br/>Convert Literal/UnaryExpression to number"]
        unaryToNum["unaryExpressionToNumber(node, pi?)<br/>Convert UnaryExpression to number"]
        createLit["createLiteral(value)<br/>Create Literal or UnaryExpression"]
    end
    
    subgraph "AST Filtering"
        filterEmpty["filterEmptyStatements(nodes)<br/>Remove EmptyStatement nodes"]
    end
    
    subgraph "Transformers"
        ControlFlow["ControlFlow"]
        JSCControlFlow["JSCControlFlow"]
        JSCCalculator["JSCCalculator"]
        Simplify["Simplify"]
        OtherTransformers["Other Transformers"]
    end
    
    immutate --> ControlFlow
    immutate --> JSCControlFlow
    sp --> ControlFlow
    sp --> JSCControlFlow
    sp --> JSCCalculator
    sp --> Simplify
    litOrIdToStr --> ControlFlow
    litOrUnaryToNum --> JSCControlFlow
    litOrUnaryToNum --> JSCCalculator
    unaryToNum --> litOrUnaryToNum
    createLit --> JSCControlFlow
    filterEmpty --> ControlFlow
    filterEmpty --> JSCControlFlow
    filterEmpty --> JSCCalculator
    
    litOrIdToStr --> OtherTransformers
    sp --> OtherTransformers
```

Sources: [src/util/helpers.ts:1-18](), [src/util/translator.ts:1-59](), [src/transformers/controlflow.ts:1-23](), [src/transformers/jsconfuser/controlflow.ts:1-36](), [src/transformers/jsconfuser/calculator.ts:1-22]()

## Node Manipulation Utilities

### immutate - Deep Copying AST Nodes

The `immutate` function creates a deep copy of any JavaScript object, typically used to clone AST nodes before modification.

**Function Signature:**
```typescript
function immutate(item: any): any
```

**Implementation:** Uses JSON serialization/deserialization for deep copying [src/util/helpers.ts:5-7]()

**Usage Pattern:**
```typescript
// Clone a node before modifying it
let immRtn = immutate(fx.body.body[0].argument)
walk(immRtn, {
  Identifier(id) {
    // Safe to modify the cloned tree
    sp<Node>(id, node)
  }
})
```

**Key Use Cases:**

| Use Case | File | Purpose |
|----------|------|---------|
| Clone function return value | [src/transformers/controlflow.ts:49]() | Create mutable copy for parameter substitution |
| Clone function expression | [src/transformers/controlflow.ts:191]() | Store immutable copy in control flow storage |
| Clone binary expression | [src/transformers/jsconfuser/controlflow.ts:124]() | Evaluate expression without modifying original |
| Clone assignment right-hand side | [src/transformers/jsconfuser/controlflow.ts:159]() | Simplify expression independently |

**Important Notes:**
- Loses function references and non-serializable properties
- Creates new node identity (different object references)
- Efficient for AST nodes which are plain JavaScript objects

Sources: [src/util/helpers.ts:4-7](), [src/transformers/controlflow.ts:49-58](), [src/transformers/jsconfuser/controlflow.ts:124-139]()

### sp - In-Place Node Replacement

The `sp` (substitute/swap) function replaces a node's properties in-place while maintaining its identity. This is critical for AST modification because it preserves parent references.

**Function Signature:**
```typescript
function sp<T>(target: Node, replacement: T): void
```

**Behavior:**
1. Deletes all properties from `target`
2. Copies all properties from `replacement` to `target`
3. Maintains the same object reference

**Usage Examples:**

```typescript
// Replace identifier with literal
sp<Literal>(mx, {
  type: 'Literal',
  value: cfsn.literals[i].value
})

// Replace call expression with evaluated result
sp<Node>(cx, translateCallExp(fx, cx))

// Replace call expression with binary expression
sp<BinaryExpression>(cx, {
  type: 'BinaryExpression',
  left: lhs,
  right: rhs,
  operator: operator.operator
})

// Mark node for removal
(expr as any).type = 'EmptyStatement'
```

Sources: [src/transformers/controlflow.ts:54,299,320](), [src/transformers/jsconfuser/calculator.ts:144-149](), [src/transformers/jsconfuser/controlflow.ts:114,187]()

## Node Replacement Flow

```mermaid
graph LR
    subgraph "Before Replacement"
        Parent1["Parent Node"]
        Target1["Target Node<br/>{type: 'Identifier', name: 'x'}"]
        Parent1 -->|reference| Target1
    end
    
    subgraph "sp Operation"
        sp_func["sp&lt;Literal&gt;(target, {<br/>type: 'Literal',<br/>value: 42<br/>})"]
    end
    
    subgraph "After Replacement"
        Parent2["Parent Node"]
        Target2["Same Object Reference<br/>{type: 'Literal', value: 42}"]
        Parent2 -->|same reference| Target2
    end
    
    Target1 --> sp_func
    sp_func --> Target2
```

Sources: [src/transformers/controlflow.ts:54,299,320]()

## String and Identifier Conversion

### literalOrIdentifierToString

Extracts the string representation from either a `Literal` or `Identifier` node.

**Function Signature:**
```typescript
function literalOrIdentifierToString(node: Node): string
```

**Logic:**
- For `Literal` nodes: returns `node.value.toString()`
- For `Identifier` nodes: returns `node.name`
- Throws `TypeError` for other node types

**Usage in Control Flow Transformer:**

```typescript
// Extract property key name for storage node identification
literalOrIdentifierToString((p as any).key).length === 5

// Get identifier name from literal or identifier key
let key = (Guard.isIdentifier(kn) ? kn.name : kn.value)! as string
```

**Common Use Cases:**

| Context | Purpose | Example |
|---------|---------|---------|
| Property key extraction | Get 5-character keys for CFSN | [src/transformers/controlflow.ts:155]() |
| Object property matching | Compare property names | Used implicitly in many transformers |
| Debug logging | Display node values | [src/transformers/controlflow.ts:118]() |

Sources: [src/util/helpers.ts:9-13](), [src/transformers/controlflow.ts:22,155]()

## Numeric Value Translation

The translator utilities handle conversion between AST numeric representations and JavaScript numbers. JavaScript numbers in AST can be represented as:
- `Literal` nodes with numeric values
- `UnaryExpression` nodes with `-` operator (for negative numbers)

### Numeric Translation Flow

```mermaid
graph TD
    InputNode["AST Node"]
    
    IsLiteral{{"isLiteralNumeric(node)"}}
    IsUnary{{"isUnaryExpression(node)"}}
    
    LiteralNum["Return node.value<br/>(number)"]
    UnaryExpr["UnaryExpression"]
    
    CheckOperator{{"operator === '-'"}}
    GetArgValue["Get argument.value"]
    Negate["Multiply by -1"]
    Positive["Return as-is"]
    
    Result["JavaScript number"]
    
    InputNode --> IsLiteral
    IsLiteral -->|Yes| LiteralNum
    IsLiteral -->|No| IsUnary
    IsUnary -->|Yes| UnaryExpr
    IsUnary -->|No| Error["Throw TypeError"]
    
    LiteralNum --> Result
    UnaryExpr --> CheckOperator
    CheckOperator -->|Yes| GetArgValue
    CheckOperator -->|No| GetArgValue
    GetArgValue --> Negate
    GetArgValue --> Positive
    Negate --> Result
    Positive --> Result
```

Sources: [src/util/translator.ts:9-37]()

### literalOrUnaryExpressionToNumber

Converts a `Literal` or `UnaryExpression` node to a JavaScript number. This is the primary numeric extraction utility.

**Function Signature:**
```typescript
function literalOrUnaryExpressionToNumber(
  node: Literal | UnaryExpression,
  pi: boolean = false
): number
```

**Parameters:**
- `node` - The AST node to convert
- `pi` - If `true`, parses string literals as integers (parse-int mode)

**Implementation Logic:**

```typescript
if (Guard.isLiteralNumeric(node)) {
  return node.value
} else if (Guard.isLiteralString(node) && pi) {
  return parseInt(node.value)
} else if (Guard.isUnaryExpression(node)) {
  return unaryExpressionToNumber(node, pi)
}
throw new TypeError("Couldn't translate node to Number")
```

**Usage Examples:**

| Context | File | Purpose |
|---------|------|---------|
| Evaluate switch case tests | [src/transformers/jsconfuser/controlflow.ts:310]() | Get numeric case value |
| Process calculator function tests | [src/transformers/jsconfuser/calculator.ts:86]() | Extract operator test value |
| Evaluate binary expressions | [src/transformers/jsconfuser/controlflow.ts:136-138]() | Convert result to number |
| Get initial variable values | [src/transformers/jsconfuser/controlflow.ts:252]() | Extract starting state |
| Convert while loop end state | [src/transformers/jsconfuser/controlflow.ts:254]() | Get termination value |

Sources: [src/util/translator.ts:25-37](), [src/transformers/jsconfuser/controlflow.ts:136,252,254,310](), [src/transformers/jsconfuser/calculator.ts:86]()

### unaryExpressionToNumber

Converts a `UnaryExpression` node to a JavaScript number. Called internally by `literalOrUnaryExpressionToNumber`.

**Function Signature:**
```typescript
function unaryExpressionToNumber(
  node: UnaryExpression,
  pi: boolean = false
): number
```

**Implementation:**
1. Validates argument is a `Literal` node
2. Extracts numeric value (or parses string if `pi` is true)
3. Applies `-` operator if present

**Code Logic:** [src/util/translator.ts:9-23]()

```typescript
let num = pi
  ? parseInt(node.argument.value as string)
  : (node.argument.value as number)
if (node.operator === '-') num = num * -1
return num
```

Sources: [src/util/translator.ts:9-23]()

### createLiteral

Creates an AST node representation for a JavaScript number. Handles negative numbers by creating `UnaryExpression` nodes.

**Function Signature:**
```typescript
function createLiteral(value: number): NumericLiteral | NumericUnaryExpression
```

**Return Types:**

| Value Range | Return Type | Structure |
|-------------|-------------|-----------|
| `value >= 0` | `NumericLiteral` | `{ type: 'Literal', value }` |
| `value < 0` | `NumericUnaryExpression` | `{ type: 'UnaryExpression', operator: '-', argument: { type: 'Literal', value: Math.abs(value) } }` |

**Usage:**
```typescript
// Create literal node for stack variable
const node = createLiteral(value)

// Replace identifier with numeric literal
walk(obj, {
  Identifier(id) {
    if (id.name !== vk) return
    sp<any>(id, node)
  }
})
```

**Rationale:** Negative numbers are represented as unary expressions in ESTree AST specification to maintain operator precedence and parsing accuracy.

Sources: [src/util/translator.ts:39-58](), [src/transformers/jsconfuser/controlflow.ts:109-118]()

## Numeric Translation Usage Matrix

```mermaid
graph TB
    subgraph "Creation Direction"
        JSNum["JavaScript Number<br/>e.g., -42"]
        CreateLit["createLiteral(-42)"]
        ASTNode["AST Representation<br/>UnaryExpression or Literal"]
    end
    
    subgraph "Extraction Direction"
        ASTNode2["AST Node<br/>{type: 'UnaryExpression',...}"]
        Extract["literalOrUnaryExpressionToNumber(node)"]
        JSNum2["JavaScript Number<br/>-42"]
    end
    
    JSNum --> CreateLit
    CreateLit --> ASTNode
    
    ASTNode2 --> Extract
    Extract --> JSNum2
    
    subgraph "Common Transformations"
        T1["Switch case value extraction"]
        T2["Variable initialization values"]
        T3["Calculator function tests"]
        T4["Stack variable updates"]
    end
    
    Extract -.->|used in| T1
    Extract -.->|used in| T2
    Extract -.->|used in| T3
    CreateLit -.->|used in| T4
```

Sources: [src/util/translator.ts:1-59](), [src/transformers/jsconfuser/controlflow.ts:109-118,136-138,252,254,310]()

## AST Filtering Utilities

### filterEmptyStatements

Removes `EmptyStatement` nodes from an array of AST nodes. This is essential after marking nodes for deletion by changing their type to `'EmptyStatement'`.

**Function Signature:**
```typescript
function filterEmptyStatements(nodes: Node[]): Node[]
```

**Implementation:**
```typescript
return nodes.filter((i) => i.type !== 'EmptyStatement')
```

**Common Pattern:**

```typescript
// Step 1: Mark node for removal
(vd as any).type = 'EmptyStatement'

// Step 2: Filter empty statements
let fnb = filterEmptyStatements(prop.value.body.body)
```

**Usage Contexts:**

| Transformer | Purpose | Line Reference |
|-------------|---------|----------------|
| ControlFlow | Clean function bodies before storage | [src/transformers/controlflow.ts:188]() |
| ControlFlow | Filter empty statements in control flow | [src/transformers/controlflow.ts:22]() |
| JSCControlFlow | Remove evaluated sequence expressions | [src/transformers/jsconfuser/controlflow.ts:339-341]() |
| JSCCalculator | Process calculator function bodies | [src/transformers/jsconfuser/calculator.ts:48]() |

**Why This Pattern?**
Directly removing nodes from arrays during traversal can cause index issues. Instead, nodes are marked as `EmptyStatement`, then filtered out in a separate pass.

Sources: [src/util/helpers.ts:15-17](), [src/transformers/controlflow.ts:22,188](), [src/transformers/jsconfuser/controlflow.ts:27,339-341](), [src/transformers/jsconfuser/calculator.ts:20,48]()

## Common Usage Patterns

### Pattern 1: Clone, Modify, Replace

Used extensively in control flow transformers to inline function calls:

```typescript
// 1. Clone the function's return expression
let immRtn = immutate(fx.body.body[0].argument)

// 2. Walk and modify the clone
walk(immRtn, {
  Identifier(id) {
    const node = paramMap.get(id.name)
    if (!node) return
    // 3. Replace identifiers with argument values
    sp<Node>(id, node)
  }
})

// 4. Return the modified clone
return immRtn as Node
```

Source: [src/transformers/controlflow.ts:49-58]()

### Pattern 2: Convert, Evaluate, Create

Used in JSConfuser control flow for numeric state management:

```typescript
// 1. Extract numeric value from AST
let stackVal = stack.get(vk)
let value = literalOrUnaryExpressionToNumber(expr.right)

// 2. Perform JavaScript arithmetic
let result = stackVal + value

// 3. Create AST node for result
const node = createLiteral(result)

// 4. Replace identifiers with computed value
sp<any>(id, node)
```

Source: [src/transformers/jsconfuser/controlflow.ts:107-118]()

### Pattern 3: Mark and Filter

Used to safely remove nodes from statement arrays:

```typescript
// 1. Mark nodes for removal
let rm: string[] = []
for (const decl of vd.declarations) {
  if (shouldRemove(decl)) {
    rm.push(`${decl.start}!${decl.end}`)
  }
}

// 2. Filter declarations
vd.declarations = vd.declarations.filter(
  (d) => !rm.includes(`${d.start}!${d.end}`)
)

// 3. Mark entire statement as empty if needed
if (vd.declarations.length === 0) {
  (vd as any).type = 'EmptyStatement'
}
```

Source: [src/transformers/controlflow.ts:144-231]()

## Integration with Transformers

```mermaid
graph TB
    subgraph "StringDecoder"
        SD_immutate["Uses immutate<br/>for array cloning"]
        SD_sp["Uses sp<br/>for call replacement"]
    end
    
    subgraph "ControlFlow"
        CF_immutate["Uses immutate<br/>for function cloning"]
        CF_sp["Uses sp<br/>for inline replacement"]
        CF_litOrId["Uses literalOrIdentifierToString<br/>for key extraction"]
        CF_filter["Uses filterEmptyStatements<br/>for body cleanup"]
    end
    
    subgraph "JSCControlFlow"
        JSC_immutate["Uses immutate<br/>for expression cloning"]
        JSC_sp["Uses sp<br/>for sequence replacement"]
        JSC_trans["Uses literalOrUnaryExpressionToNumber<br/>for state evaluation"]
        JSC_create["Uses createLiteral<br/>for stack updates"]
        JSC_filter["Uses filterEmptyStatements<br/>not used directly"]
    end
    
    subgraph "JSCCalculator"
        JSCC_sp["Uses sp<br/>for call replacement"]
        JSCC_trans["Uses literalOrUnaryExpressionToNumber<br/>for test extraction"]
        JSCC_filter["Uses filterEmptyStatements<br/>for body validation"]
    end
    
    subgraph "Simplify"
        S_sp["Uses sp<br/>for expression replacement"]
        S_trans["Uses translator utilities<br/>for math evaluation"]
    end
    
    immutate["immutate"]
    sp_util["sp"]
    litOrId["literalOrIdentifierToString"]
    trans["Translator utilities"]
    filter["filterEmptyStatements"]
    
    immutate -.-> SD_immutate
    sp_util -.-> SD_sp
    
    immutate -.-> CF_immutate
    sp_util -.-> CF_sp
    litOrId -.-> CF_litOrId
    filter -.-> CF_filter
    
    immutate -.-> JSC_immutate
    sp_util -.-> JSC_sp
    trans -.-> JSC_trans
    trans -.-> JSC_create
    
    sp_util -.-> JSCC_sp
    trans -.-> JSCC_trans
    filter -.-> JSCC_filter
    
    sp_util -.-> S_sp
    trans -.-> S_trans
```

Sources: [src/transformers/controlflow.ts:1-439](), [src/transformers/jsconfuser/controlflow.ts:1-442](), [src/transformers/jsconfuser/calculator.ts:1-158]()

## Performance Considerations

| Utility | Complexity | Performance Impact | Notes |
|---------|-----------|-------------------|-------|
| `immutate` | O(n) size of object | Moderate | JSON serialization overhead, acceptable for AST nodes |
| `sp` | O(n) properties | Low | Simple property copy, very fast |
| `literalOrIdentifierToString` | O(1) | Negligible | Direct property access |
| `literalOrUnaryExpressionToNumber` | O(1) | Negligible | Type check + property access |
| `createLiteral` | O(1) | Negligible | Object creation only |
| `filterEmptyStatements` | O(n) array length | Low | Single pass filter |

**Best Practices:**
1. Use `immutate` only when necessary (cloning for modification)
2. Prefer `sp` over creating new parent references
3. Cache results of `literalOrUnaryExpressionToNumber` for repeated access
4. Batch mark-and-filter operations rather than filtering repeatedly

Sources: [src/util/helpers.ts:1-18](), [src/util/translator.ts:1-59]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmignore](.npmignore)
- [.vscode/launch.json](.vscode/launch.json)
- [package.json](package.json)
- [scripts/build.js](scripts/build.js)
- [typedoc.json](typedoc.json)

</details>



This guide provides information for developers who want to contribute to or modify the synchrony deobfuscator codebase. It covers the build system, project organization, development workflow, and dependency management.

For information about using synchrony as an end-user, see [Getting Started](#2). For information about the internal architecture and how transformers work, see [Core Architecture](#3) and [Transformer System](#4).

---

## Overview

Synchrony uses a modern TypeScript development workflow with the following key components:

- **TypeScript** source code compiled to CommonJS JavaScript
- **esbuild** for fast bundling and minification
- **tsc** for generating type declaration files
- **pnpm** for package management
- **VS Code** launch configurations for debugging

The codebase is structured to separate source code, build artifacts, and development utilities into distinct directories.

**Sources:** [package.json:1-51](), [scripts/build.js:1-97]()

---

## Build System

### Build Script Architecture

The build process is orchestrated by a custom Node.js script that coordinates esbuild and the TypeScript compiler.

```mermaid
graph TD
    Start["npm run build / npm run watch"]
    BuildScript["scripts/build.js"]
    
    subgraph "Environment Setup"
        ParseArgs["Parse CLI arguments<br/>--watch flag"]
        CheckEnv["Check NODE_ENV<br/>production vs development"]
        SetMode["Set production mode<br/>sourcemap & minify flags"]
    end
    
    subgraph "esbuild Phase"
        ESBuildConfig["esbuild.build()<br/>Entry: src/index.ts<br/>Output: dist/index.js"]
        Bundle["Bundle TypeScript code<br/>External: node_modules"]
        Sourcemap["Generate sourcemaps<br/>development only"]
        Minify["Minify output<br/>production only"]
    end
    
    subgraph "Post-Build Phase"
        CopyCLI["copyFileSync()<br/>src/cli.js → dist/cli.js"]
        EmitTypes["emitTypes()<br/>Call tsc programmatically"]
        TSC["typescript/lib/tsc<br/>--emitDeclarationOnly<br/>--declaration"]
        TypeDefs["Generate dist/**/*.d.ts"]
    end
    
    Start --> BuildScript
    BuildScript --> ParseArgs
    ParseArgs --> CheckEnv
    CheckEnv --> SetMode
    SetMode --> ESBuildConfig
    
    ESBuildConfig --> Bundle
    Bundle --> Sourcemap
    Bundle --> Minify
    
    Sourcemap --> CopyCLI
    Minify --> CopyCLI
    
    CopyCLI --> EmitTypes
    EmitTypes --> TSC
    TSC --> TypeDefs
    
    WatchMode{"Watch mode?"}
    Bundle --> WatchMode
    WatchMode -->|"Yes"| WatchRebuild["onRebuild callback<br/>runs postBuild()"]
    WatchRebuild --> CopyCLI
```

**Build Script Structure**

The build script performs the following operations in sequence:

| Phase | Tool | Purpose | Configuration |
|-------|------|---------|---------------|
| Bundling | esbuild | Transpile TypeScript, bundle code | [scripts/build.js:61-92]() |
| CLI Copy | Node.js fs | Copy CLI entry point | [scripts/build.js:47]() |
| Type Emission | tsc | Generate `.d.ts` files | [scripts/build.js:23-43]() |

**Sources:** [scripts/build.js:1-97](), [package.json:9-13]()

### Build Configuration Details

#### esbuild Configuration

The esbuild configuration is defined in [scripts/build.js:62-92]():

- **Entry Point:** `src/index.ts`
- **Output Directory:** `dist/`
- **Format:** CommonJS (`cjs`)
- **Platform:** Node.js
- **Bundle:** `true` (all dependencies bundled except externals)
- **External:** All dependencies from [package.json:42-50]() are marked external
- **Sourcemap:** Generated in development mode only
- **Minify:** Enabled in production mode only

#### TypeScript Compiler Configuration

The TypeScript compiler is invoked programmatically in [scripts/build.js:36]() with the following flags:

- `--emitDeclarationOnly`: Only generate `.d.ts` files, no JavaScript
- `--declaration`: Enable declaration file generation

The base TypeScript configuration is defined in `tsconfig.json` (referenced but not shown in provided files).

**Sources:** [scripts/build.js:61-92](), [scripts/build.js:23-43]()

### Build Modes

The build script supports two operational modes:

#### Development Mode

Triggered by default or when `NODE_ENV != 'production'`:

- Sourcemaps generated: `true`
- Minification: `false`
- Faster rebuild times

#### Production Mode

Triggered by `NODE_ENV=production` or absence of `--watch` flag:

- Sourcemaps generated: `false`
- Minification: `true`
- Optimized for distribution

**Sources:** [scripts/build.js:14](), [scripts/build.js:21](), [scripts/build.js:78-79]()

### Watch Mode

Watch mode enables continuous rebuilding during development. Activate with:

```bash
npm run watch
```

Or directly:

```bash
node scripts/build.js --watch
```

When enabled, the `onRebuild` callback in [scripts/build.js:67-72]() reruns the post-build phase after each successful compilation.

**Sources:** [scripts/build.js:17](), [scripts/build.js:65-74](), [package.json:11]()

### Build Scripts Reference

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `node scripts/build.js` | One-time production build |
| `watch` | `node scripts/build.js --watch` | Continuous development build |
| `clean` | `rimraf dist/` | Remove all build artifacts |
| `docs` | `typedoc --options ./typedoc.json` | Generate API documentation |

**Sources:** [package.json:9-13]()

---

## Project Structure

### Directory Layout

```mermaid
graph TB
    Root["synchrony/<br/>(repository root)"]
    
    subgraph "Source Code"
        Src["src/<br/>TypeScript source files"]
        SrcIndex["src/index.ts<br/>Main export entry point"]
        SrcCLI["src/cli.js<br/>CLI entry point"]
        SrcTransformers["src/transformers/<br/>Transformer implementations"]
        SrcUtils["src/utils/<br/>Utility modules"]
    end
    
    subgraph "Build Output"
        Dist["dist/<br/>Compiled artifacts"]
        DistIndex["dist/index.js<br/>Bundled main module"]
        DistCLI["dist/cli.js<br/>Copied CLI script"]
        DistTypes["dist/**/*.d.ts<br/>Type declarations"]
        DistMaps["dist/**/*.js.map<br/>Source maps (dev only)"]
    end
    
    subgraph "Build Infrastructure"
        Scripts["scripts/<br/>Build tooling"]
        BuildScript["scripts/build.js<br/>Build orchestrator"]
    end
    
    subgraph "Configuration"
        PackageJSON["package.json<br/>Package metadata"]
        TSConfig["tsconfig.json<br/>TypeScript config"]
        TypeDocJSON["typedoc.json<br/>API docs config"]
        NPMIgnore[".npmignore<br/>Distribution filter"]
    end
    
    subgraph "Development"
        VSCode[".vscode/<br/>Editor config"]
        Launch[".vscode/launch.json<br/>Debug config"]
        Scratch["scratch/<br/>Test files (not published)"]
    end
    
    subgraph "Documentation"
        Docs["docs/<br/>Generated API documentation"]
        README["README.md<br/>User documentation"]
    end
    
    Root --> Src
    Root --> Dist
    Root --> Scripts
    Root --> PackageJSON
    Root --> VSCode
    Root --> Docs
    
    Src --> SrcIndex
    Src --> SrcCLI
    Src --> SrcTransformers
    Src --> SrcUtils
    
    Dist --> DistIndex
    Dist --> DistCLI
    Dist --> DistTypes
    Dist --> DistMaps
    
    Scripts --> BuildScript
    
    VSCode --> Launch
```

### Module Organization

The source code is organized into several key modules:

| Directory/File | Purpose | Key Exports |
|----------------|---------|-------------|
| `src/index.ts` | Main package entry point | `Deobfuscator` class, `Context` interface |
| `src/cli.js` | Command-line interface | CLI argument parsing and execution |
| `src/transformers/` | Transformation implementations | `StringDecoder`, `ControlFlow`, `Simplify`, etc. |
| `src/utils/` | Shared utilities | `walk`, type guards, helper functions |

**Sources:** [scripts/build.js:7-9](), [package.json:5]()

### Distribution Package Contents

The npm package includes only the following files (as filtered by [.npmignore:1-11]()):

**Included:**
- `dist/` directory (all compiled artifacts)
- `package.json` (package metadata)
- `README.md` (documentation)
- `LICENSE` (GPL-3.0-only)

**Excluded:**
- `src/` (TypeScript source)
- `scripts/` (build tooling)
- `scratch/` (test files)
- `docs/` (generated API docs)
- `.vscode/` (editor config)
- Configuration files (`.gitignore`, `.prettierrc`, `tsconfig.json`)

**Sources:** [.npmignore:1-11]()

### Package Metadata

The package is identified by the following metadata in [package.json:1-27]():

- **Package Name:** `deobfuscator`
- **Main Entry Point:** `dist/index.js`
- **CLI Binary:** `synchrony` → `dist/cli.js`
- **Repository:** `git+ssh://git@github.com/relative/synchrony.git`
- **License:** GPL-3.0-only

**Sources:** [package.json:1-27]()

---

## Debugging and Development Setup

### VS Code Launch Configuration

A preconfigured debugging setup is available for VS Code in [.vscode/launch.json:1-18]().

```mermaid
graph LR
    VSCode["VS Code Debugger"]
    LaunchJSON[".vscode/launch.json<br/>Debug configuration"]
    
    subgraph "Debug Configuration"
        ConfigName["Launch Program"]
        NodeType["type: node"]
        Program["program: dist/cli.js"]
        Args["args: ['scratch/sample.js']"]
        Console["console: externalTerminal"]
        OutFiles["outFiles: dist/**/*.js"]
    end
    
    subgraph "Debug Target"
        DistCLI["dist/cli.js<br/>Compiled CLI"]
        SampleFile["scratch/sample.js<br/>Test input file"]
    end
    
    VSCode --> LaunchJSON
    LaunchJSON --> ConfigName
    ConfigName --> NodeType
    NodeType --> Program
    Program --> Args
    Args --> Console
    Console --> OutFiles
    
    Program --> DistCLI
    Args --> SampleFile
```

**Configuration Details:**

| Property | Value | Purpose |
|----------|-------|---------|
| `type` | `"node"` | Node.js debugging |
| `request` | `"launch"` | Launch a new process |
| `name` | `"Launch Program"` | Configuration display name |
| `program` | `"${workspaceFolder}\\dist\\cli.js"` | Path to CLI entry point |
| `args` | `["scratch/sample.js"]` | Default test file argument |
| `console` | `"externalTerminal"` | Output to external console |
| `outFiles` | `["${workspaceFolder}/dist/**/*.js"]` | Source map locations |

**Sources:** [.vscode/launch.json:1-18]()

### Development Workflow

The typical development workflow involves:

1. **Initial Setup:**
   ```bash
   pnpm install
   pnpm run build
   ```

2. **Development with Watch Mode:**
   ```bash
   pnpm run watch
   ```
   This automatically rebuilds on file changes.

3. **Debugging:**
   - Place test files in `scratch/` directory
   - Update `args` in [.vscode/launch.json:13]() if needed
   - Press F5 in VS Code to launch debugger
   - Breakpoints in TypeScript source files will work via sourcemaps

4. **Testing Changes:**
   ```bash
   node dist/cli.js path/to/obfuscated.js
   ```

**Sources:** [.vscode/launch.json:13-15](), [package.json:10-11]()

### Debugging Tips

- **Sourcemaps:** Ensure development mode is active (`NODE_ENV != 'production'`) for sourcemap generation
- **External Terminal:** The launch config uses an external terminal to avoid interfering with VS Code's integrated terminal
- **Test Files:** Place test files in `scratch/` directory, which is excluded from git and npm via [.npmignore:2]()
- **Skip Node Internals:** The config skips Node.js internal modules via `skipFiles: ["<node_internals>/**"]` in [.vscode/launch.json:11]()

**Sources:** [.vscode/launch.json:11-15](), [.npmignore:2]()

---

## Dependencies

### Dependency Architecture

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        Acorn["acorn@8.7.0<br/>JavaScript parser<br/>Standard mode"]
        AcornLoose["acorn-loose@8.3.0<br/>Fault-tolerant parser<br/>Malformed code handling"]
        AcornWalk["acorn-walk@8.2.0<br/>AST traversal base"]
        ESLintScope["eslint-scope@7.1.1<br/>Scope analysis<br/>Variable binding"]
        Escodegen["@javascript-obfuscator/escodegen@2.3.0<br/>Code generator<br/>AST to JavaScript"]
        Yargs["yargs@17.3.1<br/>CLI argument parser"]
        MersenneTwister["mersenne-twister@1.1.0<br/>PRNG for rename"]
    end
    
    subgraph "Development Dependencies"
        TypeScript["typescript@4.5.5<br/>Type system & compiler"]
        ESBuild["esbuild@0.14.21<br/>Bundler & minifier"]
        TypesNode["@types/node@17.0.17<br/>Node.js type definitions"]
        TypesESCodegen["@types/escodegen@0.0.7<br/>Escodegen types"]
        TypesESLintScope["@types/eslint-scope@3.7.4<br/>ESLint scope types"]
        TypesEstree["@types/estree@0.0.51<br/>ESTree AST types"]
        TypesMT["@types/mersenne-twister@1.1.2<br/>Mersenne twister types"]
        TypesYargs["@types/yargs@17.0.8<br/>Yargs types"]
        Rimraf["rimraf@3.0.2<br/>Cross-platform rm -rf"]
        TypeDoc["typedoc@0.22.11<br/>API documentation generator"]
        JSObf["javascript-obfuscator@4.0.0<br/>Testing only"]
    end
    
    subgraph "Synchrony Deobfuscator"
        CoreEngine["Core Deobfuscation Engine"]
        CLI["CLI Interface"]
        Transformers["Transformer Pipeline"]
    end
    
    CoreEngine --> Acorn
    CoreEngine --> AcornLoose
    CoreEngine --> ESLintScope
    CoreEngine --> Escodegen
    CoreEngine --> AcornWalk
    
    Transformers --> AcornWalk
    Transformers --> MersenneTwister
    
    CLI --> Yargs
    
    TypeScript -.->|"compiles"| CoreEngine
    TypeScript -.->|"compiles"| CLI
    TypeScript -.->|"compiles"| Transformers
    ESBuild -.->|"bundles"| CoreEngine
```

### Runtime Dependencies

These dependencies are required for synchrony to execute and are listed in [package.json:42-50]():

| Package | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `acorn` | 8.7.0 | Standard JavaScript parsing | Deobfuscator class (strict mode) |
| `acorn-loose` | 8.3.0 | Fault-tolerant JavaScript parsing | Deobfuscator class (loose mode) |
| `acorn-walk` | 8.2.0 | Base AST traversal utilities | Walk utility, all transformers |
| `eslint-scope` | 7.1.1 | Scope analysis and variable binding | Context, all transformers |
| `@javascript-obfuscator/escodegen` | 2.3.0 | JavaScript code generation from AST | Deobfuscator class (output phase) |
| `yargs` | 17.3.1 | CLI argument parsing | `src/cli.js` |
| `mersenne-twister` | 1.1.0 | Deterministic PRNG | Rename transformer |

**Key Dependency Rationale:**

- **acorn vs acorn-loose:** Standard `acorn` is used when possible for strict parsing. `acorn-loose` is used when `loose: true` option is enabled to handle malformed code that may result from obfuscation.
  
- **@javascript-obfuscator/escodegen:** This fork of `escodegen` is used instead of the original to maintain compatibility with the AST structures produced by the obfuscation process.

- **eslint-scope:** Provides scope manager functionality critical for understanding variable bindings, which is essential for safe transformations like `LiteralMap` and `Rename`.

**Sources:** [package.json:42-50]()

### Development Dependencies

These dependencies are used during development and build time, listed in [package.json:28-40]():

| Package | Version | Purpose | Used In |
|---------|---------|---------|---------|
| `typescript` | 4.5.5 | TypeScript compiler and type system | Build script, development |
| `esbuild` | 0.14.21 | Fast bundler and minifier | Build script |
| `@types/node` | 17.0.17 | Node.js API type definitions | All TypeScript files |
| `@types/escodegen` | 0.0.7 | Type definitions for escodegen | Code generation utilities |
| `@types/eslint-scope` | 3.7.4 | Type definitions for eslint-scope | Context, scope utilities |
| `@types/estree` | 0.0.51 | ESTree AST type definitions | All AST manipulation code |
| `@types/mersenne-twister` | 1.1.2 | Type definitions for PRNG | Rename transformer |
| `@types/yargs` | 17.0.8 | Type definitions for yargs | CLI code |
| `rimraf` | 3.0.2 | Cross-platform directory removal | Clean script |
| `typedoc` | 0.22.11 | API documentation generator | Docs script |
| `javascript-obfuscator` | 4.0.0 | Obfuscation tool (testing only) | Test file generation |

**Sources:** [package.json:28-40]()

### Dependency Management

The project uses **pnpm** as the package manager, as evidenced by:

- `pnpm-lock.yaml` file exists in repository
- Lock file tracks exact dependency versions
- pnpm provides efficient disk space usage via content-addressable storage

**Installing Dependencies:**

```bash
pnpm install
```

**Updating Dependencies:**

```bash
pnpm update
```

**Sources:** [package.json:1-51]()

### External Dependencies in Build

The build script marks all runtime dependencies as external in [scripts/build.js:88](). This prevents bundling them into `dist/index.js`, allowing:

1. **Smaller bundle size:** Node modules are not duplicated
2. **Proper dependency resolution:** Users install exact versions from `package.json`
3. **Easier debugging:** Dependency code remains in `node_modules/`

The external list is dynamically generated from `package.json` dependencies:

```javascript
external: Object.keys(require('../package.json').dependencies)
```

**Sources:** [scripts/build.js:88]()

### TypeDoc Configuration

API documentation is generated using TypeDoc with configuration in [typedoc.json:1-8]():

| Option | Value | Purpose |
|--------|-------|---------|
| `entryPoints` | `["src/index.ts"]` | Main entry point for documentation |
| `out` | `"docs"` | Output directory |
| `excludePrivate` | `true` | Hide private members |
| `excludeProtected` | `true` | Hide protected members |
| `excludeInternal` | `true` | Hide `@internal` tagged items |
| `excludeExternals` | `true` | Hide external dependencies |

Generate documentation with:

```bash
pnpm run docs
```

**Sources:** [typedoc.json:1-8](), [package.json:13]()

---

## Summary

This development guide covers the essential information for contributors to the synchrony project:

- **Build System:** Uses esbuild for bundling and tsc for type declarations, with watch mode support
- **Project Structure:** Clear separation between source (`src/`), build output (`dist/`), and tooling (`scripts/`)
- **Debugging:** VS Code launch configuration for interactive debugging with sourcemaps
- **Dependencies:** Seven runtime dependencies (acorn ecosystem, eslint-scope, escodegen) and eleven development dependencies

For information on how to use these components to implement new transformers or modify existing ones, see [Transformer Base Class](#4.1) and [Transformer System](#4).

**Sources:** [package.json:1-51](), [scripts/build.js:1-97](), [.vscode/launch.json:1-18](), [.npmignore:1-11](), [typedoc.json:1-8]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmignore](.npmignore)
- [package.json](package.json)
- [scripts/build.js](scripts/build.js)
- [typedoc.json](typedoc.json)

</details>



## Purpose and Scope

This document describes the build system used to compile, bundle, and package the synchrony deobfuscator. The build system transforms TypeScript source code into distributable JavaScript artifacts using esbuild and the TypeScript compiler. This page covers the build script architecture, build modes, output artifacts, watch mode, and type declaration generation.

For information about the project's directory structure and module organization, see [Project Structure](#6.2). For details about runtime dependencies, see [Dependencies](#6.4).

---

## Build System Overview

The build system is orchestrated by a Node.js script that coordinates two primary tools: **esbuild** for fast bundling and minification, and **tsc** (TypeScript compiler) for type declaration generation. The system supports both one-time builds and watch mode for development.

```mermaid
graph TB
    subgraph "Build Inputs"
        TS["src/**/*.ts<br/>TypeScript source files"]
        CLI["src/cli.js<br/>CLI entry point"]
        TSConfig["tsconfig.json<br/>TypeScript configuration"]
        PkgJSON["package.json<br/>Build scripts & dependencies"]
    end
    
    subgraph "Build Script"
        BuildJS["scripts/build.js<br/>Main orchestrator"]
        EmitTypes["emitTypes()<br/>Function"]
        PostBuild["postBuild()<br/>Function"]
    end
    
    subgraph "Build Tools"
        ESBuild["esbuild<br/>Bundler & Minifier"]
        TSC["tsc<br/>Type declaration generator"]
    end
    
    subgraph "Build Outputs"
        DistJS["dist/index.js<br/>Bundled library code"]
        DistCLI["dist/cli.js<br/>CLI entry point"]
        DistDTS["dist/**/*.d.ts<br/>Type declarations"]
        SourceMaps["dist/**/*.js.map<br/>Source maps (dev only)"]
        TSBuildInfo["dist/tsconfig.tsbuildinfo<br/>Build cache"]
    end
    
    subgraph "Environment Variables"
        NodeEnv["NODE_ENV<br/>production | development"]
    end
    
    TS --> BuildJS
    CLI --> BuildJS
    TSConfig --> BuildJS
    PkgJSON --> BuildJS
    NodeEnv --> BuildJS
    
    BuildJS --> ESBuild
    BuildJS --> PostBuild
    PostBuild --> EmitTypes
    
    ESBuild --> DistJS
    ESBuild --> SourceMaps
    PostBuild --> DistCLI
    EmitTypes --> TSC
    TSC --> DistDTS
    TSC --> TSBuildInfo
```

**Sources:** [scripts/build.js:1-97](), [package.json:1-51]()

---

## Build Script Architecture

The main build orchestrator is located at [scripts/build.js](). It defines several key functions and configuration:

### Core Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `emitTypes()` | Invokes TypeScript compiler to generate `.d.ts` files | [scripts/build.js:23-43]() |
| `postBuild()` | Executes post-build steps: copies CLI and generates types | [scripts/build.js:45-57]() |
| Main build call | Configures and invokes esbuild with appropriate options | [scripts/build.js:61-96]() |

### Path Configuration

The script defines three core path constants:

```
ROOT_PATH   = __dirname/..         (project root)
SRC_PATH    = ROOT_PATH/src        (TypeScript sources)
DIST_PATH   = ROOT_PATH/dist       (build outputs)
```

**Sources:** [scripts/build.js:7-9]()

---

## Build Modes

The build system supports two modes controlled by the `NODE_ENV` environment variable and command-line flags:

```mermaid
graph LR
    subgraph "Mode Detection"
        NodeEnv["NODE_ENV environment variable"]
        WatchFlag["--watch or -w command flag"]
    end
    
    subgraph "Mode Logic"
        EnvCheck["env = NODE_ENV || 'development'"]
        WatchCheck["watch = args match --watch pattern"]
        ProdCheck["production = env === 'production' || !watch"]
    end
    
    subgraph "Development Mode"
        DevSourceMap["sourcemap: true"]
        DevMinify["minify: false"]
        DevWatch["watch mode available"]
    end
    
    subgraph "Production Mode"
        ProdSourceMap["sourcemap: false"]
        ProdMinify["minify: true"]
        ProdWatch["watch mode disabled"]
    end
    
    NodeEnv --> EnvCheck
    WatchFlag --> WatchCheck
    EnvCheck --> ProdCheck
    WatchCheck --> ProdCheck
    
    ProdCheck -->|"production = true"| ProdSourceMap
    ProdCheck -->|"production = true"| ProdMinify
    ProdCheck -->|"production = true"| ProdWatch
    
    ProdCheck -->|"production = false"| DevSourceMap
    ProdCheck -->|"production = false"| DevMinify
    ProdCheck -->|"production = false"| DevWatch
```

### Mode Characteristics

| Aspect | Development Mode | Production Mode |
|--------|-----------------|----------------|
| Source maps | Generated | Omitted |
| Minification | Disabled | Enabled |
| Watch mode | Available | Disabled |
| Trigger | `NODE_ENV=development` or `--watch` flag | `NODE_ENV=production` |

**Sources:** [scripts/build.js:14-21]()

---

## esbuild Configuration

The esbuild bundler is configured with the following options:

```mermaid
graph TB
    subgraph "Entry & Output"
        Entry["entryPoints: ['src/index.ts']"]
        OutDir["outdir: 'dist'"]
    end
    
    subgraph "Bundling Options"
        Bundle["bundle: true<br/>Bundle all dependencies"]
        External["external: package.json dependencies<br/>Exclude runtime deps"]
        Platform["platform: 'node'<br/>Target Node.js"]
        Format["format: 'cjs'<br/>CommonJS output"]
    end
    
    subgraph "Optimization"
        Sourcemap["sourcemap: !production<br/>Dev mode only"]
        Minify["minify: production<br/>Prod mode only"]
        Legal["legalComments: 'inline'<br/>Preserve license headers"]
    end
    
    subgraph "Development Features"
        WatchOpt["watch: { onRebuild: fn }<br/>Auto-rebuild on changes"]
    end
    
    Entry --> Bundle
    OutDir --> Bundle
    Bundle --> External
    External --> Platform
    Platform --> Format
    Format --> Sourcemap
    Sourcemap --> Minify
    Minify --> Legal
    Legal --> WatchOpt
```

### Key Configuration Details

**Entry Point:** The single entry point is `src/index.ts`, which exports the public API of the deobfuscator library. [scripts/build.js:63]()

**External Dependencies:** All dependencies listed in `package.json` are marked as external to prevent bundling. This keeps the output size small and allows npm to manage peer dependencies correctly. [scripts/build.js:88]()

**Output Format:** The bundle uses CommonJS (`cjs`) format for maximum Node.js compatibility. [scripts/build.js:82]()

**Legal Comments:** License headers are preserved inline to maintain GPL-3.0 compliance. [scripts/build.js:84]()

**Sources:** [scripts/build.js:61-92](), [package.json:42-50]()

---

## Watch Mode

Watch mode enables automatic rebuilding when source files change, accelerating the development cycle:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as scripts/build.js
    participant ESBuild as esbuild
    participant FS as File System
    
    Dev->>Script: npm run watch
    Script->>Script: Detect --watch flag
    Script->>ESBuild: build({ watch: { onRebuild } })
    ESBuild->>FS: Monitor src/**/*.ts
    ESBuild-->>Script: Initial build complete
    Script->>Script: postBuild()
    
    loop On file change
        FS->>ESBuild: File modified event
        ESBuild->>ESBuild: Incremental rebuild
        ESBuild->>Script: onRebuild(err)
        alt Build succeeded
            Script->>Script: postBuild()
            Script-->>Dev: Build succeeded
        else Build failed
            Script-->>Dev: Error logged, no postBuild
        end
    end
```

### Watch Mode Configuration

Watch mode is enabled when the `--watch` or `-w` flag is detected in command-line arguments. [scripts/build.js:17]()

The `onRebuild` callback ensures `postBuild()` runs after each successful rebuild, keeping the CLI file and type declarations synchronized. [scripts/build.js:66-73]()

**NPM Script:** `npm run watch` invokes the build script with the watch flag. [package.json:11]()

**Sources:** [scripts/build.js:17-18,65-74](), [package.json:11]()

---

## Build Artifacts

The build process generates multiple artifacts in the `dist/` directory:

| Artifact | Description | Generated By | Conditions |
|----------|-------------|-------------|------------|
| `dist/index.js` | Bundled library code | esbuild | Always |
| `dist/cli.js` | CLI entry point script | File copy | Always |
| `dist/**/*.d.ts` | TypeScript type declarations | tsc | Always |
| `dist/**/*.js.map` | Source maps for debugging | esbuild | Development only |
| `dist/tsconfig.tsbuildinfo` | TypeScript incremental build cache | tsc | Always |

### Artifact Flow Diagram

```mermaid
graph LR
    subgraph "Source Files"
        IndexTS["src/index.ts"]
        OtherTS["src/**/*.ts"]
        CliJS["src/cli.js"]
    end
    
    subgraph "Build Process"
        ESBuildProc["esbuild bundling"]
        CopyProc["copyFileSync()"]
        TSCProc["tsc --emitDeclarationOnly"]
    end
    
    subgraph "Artifacts"
        DistIndexJS["dist/index.js"]
        DistIndexMap["dist/index.js.map"]
        DistCliJS["dist/cli.js"]
        DistDTS["dist/**/*.d.ts"]
        DistBuildInfo["dist/tsconfig.tsbuildinfo"]
    end
    
    IndexTS --> ESBuildProc
    OtherTS --> ESBuildProc
    ESBuildProc --> DistIndexJS
    ESBuildProc --> DistIndexMap
    
    CliJS --> CopyProc
    CopyProc --> DistCliJS
    
    IndexTS --> TSCProc
    OtherTS --> TSCProc
    TSCProc --> DistDTS
    TSCProc --> DistBuildInfo
```

**Sources:** [scripts/build.js:47-56,77](), [package.json:5,7]()

---

## Type Declaration Generation

Type declarations are generated through a novel approach that programmatically invokes the TypeScript compiler from within the build script:

### `emitTypes()` Implementation

The `emitTypes()` function uses a clever technique to run `tsc` without spawning a separate process:

1. **Process Exit Interception:** Temporarily replaces `process.exit` to convert it into a Promise resolution/rejection. [scripts/build.js:28-33]()

2. **Argument Replacement:** Modifies `process.argv` to simulate running `tsc --emitDeclarationOnly --declaration`. [scripts/build.js:36]()

3. **Direct Invocation:** Requires `typescript/lib/tsc` directly, causing the TypeScript compiler to execute in the same process. [scripts/build.js:37]()

4. **Cleanup:** Restores original `process.argv` and `process.exit` after completion. [scripts/build.js:40]()

This approach is faster than spawning a child process and provides better error handling through Promise-based control flow.

**Sources:** [scripts/build.js:23-43]()

---

## NPM Scripts

The build system exposes four NPM scripts defined in `package.json`:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `node scripts/build.js` | One-time production build |
| `watch` | `node scripts/build.js --watch` | Continuous development build |
| `clean` | `rimraf dist/` | Remove all build artifacts |
| `docs` | `typedoc --options ./typedoc.json` | Generate API documentation |

### Usage Examples

```bash
# Production build
npm run build

# Development with auto-rebuild
npm run watch

# Clean build artifacts
npm run clean

# Generate documentation
npm run docs
```

**Sources:** [package.json:9-13]()

---

## Package Distribution

The build system prepares the package for distribution to NPM by carefully controlling which files are included:

### `.npmignore` Configuration

The following directories and files are excluded from the published package:

- `src/` - TypeScript source (users consume `dist/`)
- `scratch/` - Development scratch files
- `scripts/` - Build scripts
- `docs/` - Generated documentation
- `.vscode/` - Editor configuration
- `.github/` - CI/CD configuration
- `tsconfig.json` - TypeScript config
- `.gitignore`, `.prettierrc` - Development tools
- `dist/tsconfig.tsbuildinfo` - Build cache

**Sources:** [.npmignore:1-11]()

### Package Entry Points

The `package.json` defines two entry points for the distributed package:

1. **Library Entry:** `main: "dist/index.js"` - Used when importing as a library. [package.json:5]()
2. **CLI Entry:** `bin: { "synchrony": "dist/cli.js" }` - Creates the `synchrony` command. [package.json:6-8]()

**Sources:** [package.json:5-8]()

---

## Documentation Generation

API documentation is generated using TypeDoc with configuration in `typedoc.json`:

```mermaid
graph LR
    subgraph "TypeDoc Configuration"
        Entry["entryPoints: ['src/index.ts']"]
        Out["out: 'docs'"]
        Excludes["Exclusion flags<br/>Private, Protected, Internal, Externals"]
    end
    
    subgraph "Process"
        TypeDoc["typedoc command"]
    end
    
    subgraph "Output"
        Docs["docs/<br/>Generated HTML docs"]
    end
    
    Entry --> TypeDoc
    Out --> TypeDoc
    Excludes --> TypeDoc
    TypeDoc --> Docs
```

The documentation excludes private, protected, internal, and external symbols to focus on the public API surface. [typedoc.json:4-7]()

**NPM Script:** `npm run docs` generates documentation. [package.json:13]()

**Sources:** [typedoc.json:1-8](), [package.json:13]()

---

## Build Dependencies

The build system relies on several development dependencies:

| Dependency | Purpose | Usage |
|-----------|---------|-------|
| `esbuild` | Fast JavaScript bundler | Main bundling tool |
| `typescript` | TypeScript compiler | Type declaration generation |
| `typedoc` | Documentation generator | API docs |
| `rimraf` | Cross-platform rm -rf | Clean script |
| `@types/*` | Type definitions | TypeScript development |

All runtime dependencies (acorn, escodegen, etc.) are marked as external during bundling to ensure they're installed via npm. [scripts/build.js:88]()

**Sources:** [package.json:28-50]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hm.png](.github/hm.png)
- [.npmignore](.npmignore)
- [README.md](README.md)
- [package.json](package.json)
- [scripts/build.js](scripts/build.js)
- [typedoc.json](typedoc.json)

</details>



This document explains the directory layout and module organization of the synchrony deobfuscator codebase. It describes how source files are organized, how the build system produces distributable artifacts, and how different components relate to each other within the repository structure.

For information about the build process itself, see [Build System](#6.1). For details on specific components, see [Core Architecture](#3) and [Transformer System](#4).

---

## Repository Overview

The synchrony repository follows a standard TypeScript project structure with clear separation between source code, build outputs, and development tooling.

```mermaid
graph TB
    subgraph "Repository Root"
        PackageJSON["package.json<br/>Package metadata"]
        README["README.md<br/>User documentation"]
        TSConfig["tsconfig.json<br/>TypeScript config"]
        NPMIgnore[".npmignore<br/>Publishing filters"]
    end
    
    subgraph "Source Code (src/)"
        SrcIndex["index.ts<br/>Main API entry point"]
        SrcCLI["cli.js<br/>CLI entry point"]
        Deobfuscator["deobfuscator.ts<br/>Orchestrator class"]
        Context["context.ts<br/>State container"]
        TransformersDir["transformers/<br/>Transformer implementations"]
        ASTDir["ast/<br/>AST utilities"]
        TypesDir["types/<br/>Type definitions"]
    end
    
    subgraph "Build Output (dist/)"
        DistIndex["index.js<br/>Bundled library"]
        DistCLI["cli.js<br/>CLI script"]
        DistTypes["*.d.ts<br/>Type declarations"]
        DistMaps["*.js.map<br/>Source maps"]
    end
    
    subgraph "Development"
        BuildScript["scripts/build.js<br/>Build orchestrator"]
        DocsDir["docs/<br/>Generated API docs"]
        VSCodeDir[".vscode/<br/>Editor config"]
    end
    
    PackageJSON --> BuildScript
    SrcIndex --> DistIndex
    SrcCLI --> DistCLI
    SrcIndex --> DistTypes
    BuildScript --> DistIndex
    BuildScript --> DistCLI
    BuildScript --> DistTypes
    NPMIgnore -.->|"excludes"| SrcIndex
    NPMIgnore -.->|"includes"| DistIndex
```

**Sources:** [package.json:1-51](), [.npmignore:1-11](), [scripts/build.js:1-97]()

---

## Directory Structure

### Top-Level Organization

| Directory/File | Purpose | Published to NPM |
|----------------|---------|------------------|
| `src/` | TypeScript source code | No |
| `dist/` | Compiled JavaScript and type declarations | Yes |
| `scripts/` | Build and development scripts | No |
| `docs/` | Generated TypeDoc API documentation | No |
| `.vscode/` | Visual Studio Code configuration | No |
| `.github/` | GitHub workflows and resources | No |
| `package.json` | Package metadata and dependencies | Yes |
| `README.md` | User documentation | Yes |
| `tsconfig.json` | TypeScript compiler configuration | No |
| `.npmignore` | Files excluded from NPM package | Yes |
| `typedoc.json` | API documentation generation config | No |

**Sources:** [.npmignore:1-11](), [package.json:1-51]()

---

## Source Code Organization (`src/`)

The source code is organized into functional modules that align with the system architecture described in [Core Architecture](#3) and [Transformer System](#4).

### Module Structure

```mermaid
graph TB
    subgraph "Entry Points"
        IndexTS["index.ts<br/>Exports: Deobfuscator, Context,<br/>Transformers, utilities"]
        CliJS["cli.js<br/>CLI command handler<br/>Uses: yargs, Deobfuscator"]
    end
    
    subgraph "Core Modules"
        DeobfuscatorTS["deobfuscator.ts<br/>Class: Deobfuscator<br/>Orchestrates pipeline"]
        ContextTS["context.ts<br/>Class: Context<br/>State container"]
    end
    
    subgraph "Transformer Modules"
        TransformerBase["transformer.ts<br/>Abstract class: Transformer<TOptions>"]
        StringDecoderTS["string-decoder.ts<br/>Class: StringDecoder"]
        ControlFlowTS["control-flow.ts<br/>Class: ControlFlow"]
        SimplifyTS["simplify.ts<br/>Class: Simplify"]
        LiteralMapTS["literal-map.ts<br/>Class: LiteralMap"]
        OtherTransformers["dead-code.ts<br/>desequence.ts<br/>demangle.ts<br/>rename.ts<br/>..."]
    end
    
    subgraph "AST Utilities"
        WalkTS["walk.ts<br/>Function: walk<TState><br/>AST traversal"]
        GuardsTS["guards.ts<br/>26+ type guard functions<br/>isLiteral, isExpression, etc"]
        HelpersTS["helpers.ts<br/>immutate, sp,<br/>literalOrIdentifierToString"]
        TranslatorTS["translator.ts<br/>literalOrUnaryExpressionToNumber<br/>createLiteral"]
    end
    
    subgraph "Type Definitions"
        TypesTS["types.ts<br/>AST node types<br/>Union types<br/>Interfaces"]
    end
    
    IndexTS --> DeobfuscatorTS
    IndexTS --> ContextTS
    IndexTS --> TransformerBase
    CliJS --> DeobfuscatorTS
    
    DeobfuscatorTS --> ContextTS
    DeobfuscatorTS --> TransformerBase
    
    StringDecoderTS --> TransformerBase
    ControlFlowTS --> TransformerBase
    SimplifyTS --> TransformerBase
    LiteralMapTS --> TransformerBase
    OtherTransformers --> TransformerBase
    
    StringDecoderTS --> WalkTS
    ControlFlowTS --> WalkTS
    SimplifyTS --> WalkTS
    
    StringDecoderTS --> GuardsTS
    ControlFlowTS --> GuardsTS
    SimplifyTS --> GuardsTS
    
    WalkTS --> GuardsTS
    WalkTS --> HelpersTS
    
    TransformerBase --> TypesTS
    WalkTS --> TypesTS
    GuardsTS --> TypesTS
```

**Sources:** [package.json:5-8](), [scripts/build.js:63](), Inferred from system architecture diagrams

### Core Module Responsibilities

| Module | Exports | Dependencies | Purpose |
|--------|---------|--------------|---------|
| `deobfuscator.ts` | `Deobfuscator` class | acorn, acorn-loose, escodegen, Context, Transformer[] | Parses input, orchestrates transformer pipeline, generates output |
| `context.ts` | `Context` class | eslint-scope, AST types | Stores shared state (AST, scope, string arrays, control flow data) |
| `transformer.ts` | `Transformer<TOptions>` abstract class | Context, AST types | Base class defining transformer interface |

### Transformer Module Organization

All transformer implementations reside in a `transformers/` subdirectory (inferred) and extend the base `Transformer` class:

| Category | Modules | Primary Responsibility |
|----------|---------|----------------------|
| String Processing | `string-decoder.ts`, `demangle.ts` | Decode obfuscated strings, normalize string operations |
| Control Flow | `control-flow.ts`, `jsc-control-flow.ts` | Deflatten switch/while statements, restore original flow |
| Simplification | `simplify.ts`, `jsc-calculator.ts` | Evaluate constant expressions, inline values |
| Cleanup | `literal-map.ts`, `array-map.ts`, `dead-code.ts`, `desequence.ts` | Remove obfuscation artifacts, propagate constants |
| Readability | `member-expression-cleaner.ts`, `rename.ts` | Convert computed access to dot notation, generate readable names |

### AST Utility Module Organization

Shared utilities for AST manipulation are organized by function:

| Module | Key Exports | Usage |
|--------|-------------|-------|
| `walk.ts` | `walk<TState>(ast, visitors)`, `findNodeAt<TNode>(ast, range)` | Primary traversal mechanism for all transformers |
| `guards.ts` | `isLiteral()`, `isExpression()`, `isStatement()`, etc. | Type narrowing and validation throughout codebase |
| `helpers.ts` | `immutate()`, `sp()`, `literalOrIdentifierToString()` | Common operations used by multiple transformers |
| `translator.ts` | `literalOrUnaryExpressionToNumber()`, `createLiteral()` | Convert between AST nodes and JavaScript values |

**Sources:** Inferred from system architecture diagrams and transformer descriptions

---

## Build Output (`dist/`)

The build process transforms TypeScript source into distributable JavaScript artifacts.

### Generated Artifacts

```mermaid
graph LR
    subgraph "Build Inputs"
        SrcIndexTS["src/index.ts"]
        SrcCliJS["src/cli.js"]
        AllSrcTS["src/**/*.ts"]
    end
    
    subgraph "Build Tools"
        ESBuild["esbuild<br/>Bundles index.ts"]
        TSC["tsc<br/>Emits declarations"]
        CopyOp["copyFileSync<br/>Copies cli.js"]
    end
    
    subgraph "Build Outputs"
        DistIndexJS["dist/index.js<br/>Bundled library<br/>CJS format"]
        DistCliJS["dist/cli.js<br/>CLI executable<br/>Shebang: #!/usr/bin/env node"]
        DistDTS["dist/**/*.d.ts<br/>Type declarations<br/>For TypeScript users"]
        DistMaps["dist/**/*.js.map<br/>Source maps<br/>Development only"]
    end
    
    SrcIndexTS --> ESBuild
    ESBuild --> DistIndexJS
    ESBuild -.->|"!production"| DistMaps
    
    SrcCliJS --> CopyOp
    CopyOp --> DistCliJS
    
    AllSrcTS --> TSC
    TSC --> DistDTS
```

**Sources:** [scripts/build.js:61-93](), [scripts/build.js:46-47](), [scripts/build.js:23-43]()

### Package Entry Points

The `package.json` defines how different consumers access the library:

| Entry Type | Field | Path | Usage |
|------------|-------|------|-------|
| Library (CJS) | `main` | `dist/index.js` | `require('deobfuscator')` or `import from 'deobfuscator'` |
| CLI Command | `bin.synchrony` | `dist/cli.js` | `synchrony` command in shell |
| Type Declarations | (auto-discovered) | `dist/**/*.d.ts` | TypeScript IDE support and type checking |

**Sources:** [package.json:5-8]()

### Production vs Development Builds

The build system produces different artifacts based on the `NODE_ENV` environment variable:

| Feature | Production | Development |
|---------|-----------|-------------|
| Minification | Enabled | Disabled |
| Source Maps | Disabled | Enabled |
| Bundle Size | Optimized (~smaller) | Larger (readable) |
| Build Command | `NODE_ENV=production npm run build` | `npm run build` or `npm run watch` |

**Sources:** [scripts/build.js:14](), [scripts/build.js:21](), [scripts/build.js:78-79]()

---

## Module Dependency Flow

### External Dependencies by Layer

The project uses a layered dependency structure to maintain clean separation of concerns:

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["cli.js<br/>yargs"]
        Deobfuscator["Deobfuscator class<br/>No direct external deps"]
    end
    
    subgraph "Core Infrastructure"
        Parser["AST Parsing<br/>acorn, acorn-loose"]
        Generator["Code Generation<br/>@javascript-obfuscator/escodegen"]
        ScopeAnalysis["Scope Analysis<br/>eslint-scope"]
        BaseWalk["Base Traversal<br/>acorn-walk"]
    end
    
    subgraph "Transformers"
        Transformers["All Transformer Classes"]
    end
    
    subgraph "Utilities"
        WalkUtil["walk.ts"]
        Guards["guards.ts"]
        Helpers["helpers.ts"]
        PRNG["Rename PRNG<br/>mersenne-twister"]
    end
    
    CLI --> Deobfuscator
    Deobfuscator --> Parser
    Deobfuscator --> Generator
    Deobfuscator --> ScopeAnalysis
    Deobfuscator --> Transformers
    
    Transformers --> WalkUtil
    Transformers --> Guards
    Transformers --> Helpers
    Transformers --> PRNG
    
    WalkUtil --> BaseWalk
```

**Sources:** [package.json:42-50]()

### Internal Module Dependencies

Key internal dependencies between source modules:

| Module | Direct Dependencies | Reason |
|--------|---------------------|--------|
| `deobfuscator.ts` | `context.ts`, `transformer.ts`, acorn, escodegen | Orchestrates parsing and transformation |
| `transformer.ts` | `context.ts`, type definitions | Accesses shared state and AST |
| All transformer implementations | `walk.ts`, `guards.ts`, `helpers.ts` | Traverse and manipulate AST |
| `walk.ts` | acorn-walk, `guards.ts`, `helpers.ts` | Extends base traversal with utilities |
| `context.ts` | eslint-scope, type definitions | Manages scope analysis |

**Sources:** Inferred from system architecture diagrams

---

## Package Distribution

### Published Package Structure

When published to NPM as `deobfuscator`, the package contains only the necessary runtime files:

```
deobfuscator@2.4.5
├── dist/
│   ├── index.js          # Main entry point
│   ├── cli.js            # CLI executable
│   └── **/*.d.ts         # Type declarations
├── package.json          # Package metadata
├── README.md             # Documentation
└── LICENSE               # GPL-3.0-only
```

The `.npmignore` file explicitly excludes development-only files:

**Excluded from package:**
- `src/` - TypeScript source (users get compiled JS)
- `scripts/` - Build scripts
- `docs/` - Generated documentation
- `.vscode/`, `.github/` - Development tooling
- Configuration files (`tsconfig.json`, `.gitignore`, `.prettierrc`)
- Build artifacts (`dist/tsconfig.tsbuildinfo`)

**Sources:** [.npmignore:1-11](), [package.json:2-3](), [package.json:23]()

### Installation Paths

The package can be installed through multiple channels:

| Method | Command | Source |
|--------|---------|--------|
| NPM Registry | `npm install --global deobfuscator` | Published package |
| Yarn Registry | `yarn global add deobfuscator` | Published package |
| pnpm Registry | `pnpm install --global deobfuscator` | Published package |
| Git Repository | `npm install --global relative/synchrony#master` | GitHub source |

**Sources:** [README.md:20-24](), [package.json:15-18]()

---

## Development Workspace

### Development-Only Files

Files present in the repository but excluded from the published package:

| Directory/File | Purpose | Usage |
|----------------|---------|-------|
| `scripts/build.js` | Build orchestration | `npm run build`, `npm run watch` |
| `typedoc.json` | API documentation config | `npm run docs` |
| `.vscode/` | Editor settings and launch configs | Development debugging |
| `tsconfig.json` | TypeScript compiler settings | Build-time type checking |
| `.prettierrc` | Code formatting rules | Development code quality |

**Sources:** [.npmignore:1-11](), [package.json:9-13](), [typedoc.json:1-8]()

### Build Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `node scripts/build.js` | One-time production build |
| `watch` | `node scripts/build.js --watch` | Continuous development builds |
| `clean` | `rimraf dist/` | Remove build artifacts |
| `docs` | `typedoc --options ./typedoc.json` | Generate API documentation |

**Sources:** [package.json:9-13]()

---

## Type Safety and TypeScript Integration

### Type Declaration Generation

The build system generates TypeScript declaration files for all exported APIs:

1. `tsc` compiler runs with `--emitDeclarationOnly --declaration` flags
2. Generates `.d.ts` files mirroring the structure of bundled JavaScript
3. Enables IDE autocomplete and type checking for library consumers
4. Published alongside JavaScript in the NPM package

**Sources:** [scripts/build.js:23-43](), [scripts/build.js:36]()

### TypeScript Configuration

The project uses TypeScript for source code with the following characteristics:

| Aspect | Configuration | Location |
|--------|---------------|----------|
| Source Files | `src/**/*.ts` (except `cli.js`) | [scripts/build.js:63]() |
| Compiler Config | `tsconfig.json` | Repository root |
| Output | Type declarations only (JS from esbuild) | [scripts/build.js:36]() |
| Type Definitions | `@types/` packages for external libs | [package.json:28-34]() |

**Sources:** [package.json:28-34](), [package.json:40](), [scripts/build.js:36]()

---

# Page: Debugging and Development Setup

# Debugging and Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmignore](.npmignore)
- [.vscode/launch.json](.vscode/launch.json)
- [scripts/build.js](scripts/build.js)
- [typedoc.json](typedoc.json)

</details>



## Purpose and Scope

This document provides guidance for developers working on the synchrony codebase itself, covering development environment setup, debugging configurations, and workflows for testing and iterating on transformers. For information about the build process and output artifacts, see [Build System](#6.1). For the overall project structure, see [Project Structure](#6.2).

## Development Environment Setup

### Prerequisites

The development environment requires:
- **Node.js**: Version 14 or higher
- **Package Manager**: pnpm (recommended), npm, or yarn
- **IDE**: Visual Studio Code (recommended for debugging support)
- **TypeScript**: Installed as a dev dependency

### Initial Setup

Clone the repository and install dependencies:

```bash
git clone https://github.com/relative/synchrony
cd synchrony
pnpm install
```

The project uses TypeScript for development with type checking and declaration generation handled by `tsc`, while bundling is performed by `esbuild` [scripts/build.js:61-96]().

**Sources:** [scripts/build.js:1-97]()

## VS Code Debugging Configuration

### Launch Configuration

The repository includes a pre-configured VS Code debugging setup in [.vscode/launch.json:1-18](). This configuration enables stepping through the deobfuscation pipeline with breakpoints and variable inspection.

```mermaid
graph LR
    subgraph "VS Code Debugger"
        Launch["launch.json<br/>Configuration"]
        VSCode["VS Code<br/>Debug Session"]
    end
    
    subgraph "Debug Target"
        CLI["dist/cli.js<br/>CLI Entry Point"]
        Sample["scratch/sample.js<br/>Input File"]
    end
    
    subgraph "Source Mapping"
        SourceMaps["dist/**/*.js.map<br/>Source Maps"]
        TypeScript["src/**/*.ts<br/>Original Source"]
    end
    
    Launch --> VSCode
    VSCode --> CLI
    CLI --> Sample
    
    VSCode -.->|"maps via"| SourceMaps
    SourceMaps -.->|"points to"| TypeScript
    
    VSCode -.->|"skipFiles"| NodeInternals["<node_internals>/**"]
```

**Diagram:** VS Code Debugging Flow

### Configuration Details

The launch configuration [.vscode/launch.json:7-16]() specifies:

| Property | Value | Purpose |
|----------|-------|---------|
| `type` | `"node"` | Node.js debugger |
| `request` | `"launch"` | Start new debug session |
| `name` | `"Launch Program"` | Display name in UI |
| `skipFiles` | `["<node_internals>/**"]` | Skip Node.js internals |
| `program` | `${workspaceFolder}\\dist\\cli.js` | CLI entry point |
| `args` | `["scratch/sample.js"]` | Input file to deobfuscate |
| `console` | `"externalTerminal"` | Use external terminal |
| `outFiles` | `["${workspaceFolder}/dist/**/*.js"]` | Source map locations |

### Using the Debugger

1. **Prepare test input**: Place obfuscated JavaScript in `scratch/sample.js`
2. **Build the project**: Run `pnpm run build` to compile TypeScript to `dist/`
3. **Set breakpoints**: Open any file in `src/` and click in the gutter to set breakpoints
4. **Start debugging**: Press F5 or select "Launch Program" from the debug dropdown
5. **Step through code**: Use F10 (step over), F11 (step into), or Shift+F11 (step out)

The debugger will pause at breakpoints in the TypeScript source files thanks to source map support [.vscode/launch.json:15]().

**Sources:** [.vscode/launch.json:1-18]()

## Development Build Process

### Watch Mode

Enable continuous rebuilding during development:

```bash
pnpm run build --watch
# or
pnpm run build -w
```

Watch mode [scripts/build.js:17-18]() automatically rebuilds when source files change, running the `postBuild` function [scripts/build.js:67-72]() after each successful rebuild to:
1. Copy the CLI script [scripts/build.js:47]()
2. Generate type declarations [scripts/build.js:49-56]()

### Development vs Production Builds

The build script [scripts/build.js:14-21]() determines the build mode:

| Mode | Trigger | Source Maps | Minification |
|------|---------|-------------|--------------|
| Development | `NODE_ENV=development` or `--watch` | Yes [scripts/build.js:78]() | No [scripts/build.js:79]() |
| Production | `NODE_ENV=production` | No | Yes |

Development builds include source maps in `dist/**/*.js.map`, which map the bundled JavaScript back to the original TypeScript source files. This enables:
- Breakpoint debugging in TypeScript files
- Stack traces showing TypeScript line numbers
- Variable inspection with original names

**Sources:** [scripts/build.js:1-97]()

## Testing Transformations During Development

### Workflow for Testing Individual Transformers

```mermaid
graph TB
    subgraph "Development Workflow"
        Edit["1. Edit Transformer<br/>src/transformers/*.ts"]
        Build["2. Build Project<br/>pnpm run build"]
        Prepare["3. Prepare Test Input<br/>scratch/sample.js"]
        Debug["4. Debug with F5<br/>VS Code Debugger"]
        Breakpoint["5. Set Breakpoints<br/>in transform() method"]
        Inspect["6. Inspect Context<br/>AST, state variables"]
        Iterate["7. Iterate<br/>Modify and rebuild"]
    end
    
    Edit --> Build
    Build --> Prepare
    Prepare --> Debug
    Debug --> Breakpoint
    Breakpoint --> Inspect
    Inspect --> Iterate
    Iterate --> Edit
```

**Diagram:** Transformer Development Iteration Loop

### Setting Up Test Cases

Create test files in the `scratch/` directory (ignored by NPM via [.npmignore:2]()):

```
scratch/
├── sample.js           # Currently configured in launch.json
├── string-array.js     # Test StringDecoder
├── control-flow.js     # Test ControlFlow
└── simplify-test.js    # Test Simplify
```

To test a different file, modify the `args` array in [.vscode/launch.json:13]():

```json
"args": ["scratch/string-array.js"]
```

### Debugging Specific Transformers

To debug a specific transformer:

1. **Set breakpoint in transformer's `transform()` method**
   - Example: `src/transformers/string-decoder.ts` line where arrays are discovered
   - Example: `src/transformers/control-flow.ts` line where storage nodes are populated

2. **Inspect Context state**
   - Check `context.stringArrays` after StringDecoder runs
   - Check `context.controlFlowStorageNodes` after ControlFlow runs
   - View `context.ast` to see AST mutations

3. **Step through AST visitors**
   - Set breakpoints in visitor functions passed to `walk()`
   - Inspect the `node` parameter to see current AST node
   - Check the `ancestors` array to see node context

4. **Verify transformations**
   - Use VS Code's Debug Console to evaluate expressions
   - Example: `generate(context.ast)` to see current code state
   - Example: `context.stringArrays.length` to count discovered arrays

**Sources:** [.vscode/launch.json:1-18](), [.npmignore:1-11](), [scripts/build.js:1-97]()

## Common Development Tasks

### Adding a New Transformer

When developing a new transformer:

1. **Create transformer file**: `src/transformers/my-transformer.ts`
2. **Export from index**: Add to `src/transformers/index.ts`
3. **Register in pipeline**: Add to transformer array in `src/index.ts`
4. **Build and test**: Use watch mode for rapid iteration

### Debugging AST Traversal

When debugging AST walking logic:

```mermaid
graph TB
    subgraph "AST Debugging Strategy"
        SetBP["Set breakpoint in<br/>walk() visitor function"]
        InspectNode["Inspect node parameter<br/>Check node.type"]
        CheckAncestors["Examine ancestors array<br/>Understand context"]
        TestGuards["Test type guards<br/>isLiteral, isIdentifier, etc"]
        VerifyMutation["Verify mutations<br/>Check if sp() replaced node"]
    end
    
    SetBP --> InspectNode
    InspectNode --> CheckAncestors
    CheckAncestors --> TestGuards
    TestGuards --> VerifyMutation
```

**Diagram:** AST Traversal Debugging Steps

Useful expressions to evaluate in Debug Console:
- `node.type` - Current node type (e.g., `"CallExpression"`)
- `node.start` - Start position in source
- `node.end` - End position in source
- `ancestors.map(a => a.type)` - Ancestor type chain
- `context.scopeManager.acquire(node)` - Get scope for node

### Testing with Different Obfuscation Patterns

Create focused test files for specific patterns:

| Pattern | Test File | Focus Area |
|---------|-----------|------------|
| String arrays | `scratch/string-array.js` | StringDecoder transformer |
| Control flow flattening | `scratch/control-flow.js` | ControlFlow transformer |
| Computed properties | `scratch/computed-props.js` | MemberExpressionCleaner |
| Dead code injection | `scratch/dead-code.js` | DeadCode transformer |

### Profiling Transformer Performance

To identify slow transformers:

1. Add timing logs in [src/index.ts]() `transform()` methods
2. Use Node.js `--prof` flag (modify [.vscode/launch.json:13]() to add `"runtimeArgs": ["--prof"]`)
3. Analyze with `node --prof-process isolate-*.log`

### Validating Type Declarations

After making API changes:

```bash
# Generate type declarations only
pnpm run build  # Calls emitTypes() internally

# Check dist/ for .d.ts files
ls dist/**/*.d.ts
```

Type declarations are generated by `tsc --emitDeclarationOnly --declaration` [scripts/build.js:36]() and are configured via [typedoc.json:1-8]() for API documentation.

**Sources:** [scripts/build.js:23-57](), [typedoc.json:1-8]()

## Troubleshooting Development Issues

### Source Maps Not Working

If breakpoints show "unverified" or don't hit:

1. **Verify source maps exist**: Check `dist/**/*.js.map` files are present
2. **Rebuild without minification**: Ensure `NODE_ENV` is not set to `production` [scripts/build.js:21]()
3. **Check outFiles configuration**: Verify [.vscode/launch.json:15]() points to correct path
4. **Clean build**: Delete `dist/` and rebuild

### External Terminal Issues

The launch configuration uses `"externalTerminal"` [.vscode/launch.json:14]() to avoid output buffering issues. If this doesn't work on your system:

- Change to `"integratedTerminal"` for built-in VS Code terminal
- Change to `"internalConsole"` for Debug Console output only

### Build Script Path Separators

The launch configuration uses Windows-style path separators (`\\`) [.vscode/launch.json:12](). On Unix systems, VS Code automatically handles this, but if issues occur, change to:

```json
"program": "${workspaceFolder}/dist/cli.js"
```

### TypeScript Compilation Errors

If type checking fails during build [scripts/build.js:30-31]():

1. Run `pnpm run tsc` separately to see detailed errors
2. Check `tsconfig.json` for configuration issues
3. Ensure all type definitions are installed

**Sources:** [.vscode/launch.json:1-18](), [scripts/build.js:1-97]()

## Integration with CI/CD

While this page focuses on local development, note that the build script respects `process.env.CI` [scripts/build.js:91]() to adjust log limits for continuous integration environments. Production builds deployed via CI will have minification enabled and source maps disabled.

For more information on the build output and packaging, see [Build System](#6.1). For dependency management during development, see [Dependencies](#6.4).

**Sources:** [scripts/build.js:1-97]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents the external dependencies used by the synchrony deobfuscator. It covers both production runtime dependencies required for deobfuscation operations and development dependencies used for building, testing, and documentation. For information about the build system that manages these dependencies, see [Build System](#6.1).

---

## Dependency Overview

The synchrony project uses a focused set of dependencies organized into three primary categories: AST processing libraries for parsing and code generation, CLI tooling for user interaction, and build/development tools for the development workflow.

### Dependency Categories

```mermaid
graph TB
    subgraph "Production Dependencies"
        AST["AST Processing<br/>5 packages"]
        CLI["CLI Framework<br/>1 package"]
        Util["Utilities<br/>1 package"]
    end
    
    subgraph "Development Dependencies"
        Build["Build Tools<br/>3 packages"]
        Types["Type Definitions<br/>5 packages"]
        Testing["Testing Tools<br/>1 package"]
        Docs["Documentation<br/>2 packages"]
    end
    
    AST --> |"acorn, acorn-loose, acorn-walk<br/>escodegen, eslint-scope"| Runtime[Runtime Bundle]
    CLI --> |yargs| Runtime
    Util --> |mersenne-twister| Runtime
    
    Build --> |"esbuild, typescript, rimraf"| DevWorkflow[Development Workflow]
    Types --> |"@types/*"| DevWorkflow
    Testing --> |javascript-obfuscator| DevWorkflow
    Docs --> |"typedoc, escodegen"| DevWorkflow
```

**Dependency Categories Diagram**

Sources: [package.json:42-50](), [package.json:28-41]()

---

## Core AST Processing Dependencies

These dependencies form the foundation of the deobfuscation engine, handling JavaScript parsing, AST traversal, scope analysis, and code generation.

### AST Processing Dependency Flow

```mermaid
graph LR
    Input["Obfuscated<br/>JavaScript"] --> Acorn["acorn<br/>v8.7.0"]
    Input --> AcornLoose["acorn-loose<br/>v8.3.0"]
    
    Acorn --> AST["Abstract<br/>Syntax Tree"]
    AcornLoose --> AST
    
    AST --> Walk["acorn-walk<br/>v8.2.0"]
    AST --> Scope["eslint-scope<br/>v7.1.1"]
    
    Walk --> Transform["Transformer<br/>Operations"]
    Scope --> Transform
    
    Transform --> ModifiedAST["Modified AST"]
    
    ModifiedAST --> Escodegen["@javascript-obfuscator/escodegen<br/>v2.3.0"]
    
    Escodegen --> Output["Deobfuscated<br/>JavaScript"]
```

**AST Processing Pipeline**

Sources: [package.json:43-47]()

### Parsing: acorn and acorn-loose

| Dependency | Version | Purpose | Used By |
|------------|---------|---------|---------|
| `acorn` | 8.7.0 | Standard-compliant JavaScript parser | `Deobfuscator.deobfuscate()` |
| `acorn-loose` | 8.3.0 | Fault-tolerant parser for malformed code | `Deobfuscator.deobfuscate()` with `loose: true` |

The `acorn` parser is the primary JavaScript parser used throughout the codebase. It parses JavaScript source code into an ESTree-compliant AST. When the `loose` option is enabled in the Deobfuscator configuration, `acorn-loose` is used instead, which can parse syntactically invalid or incomplete JavaScript.

**Key configuration options passed to acorn:**
- `ecmaVersion`: Configurable ECMAScript version (default: 2020)
- `sourceType`: Either `"script"` or `"module"` based on detection
- `locations`: Set to `true` for source location tracking

Sources: [package.json:44-45](), [pnpm-lock.yaml:133-148]()

### Traversal: acorn-walk

| Dependency | Version | Purpose | Module |
|------------|---------|---------|--------|
| `acorn-walk` | 8.2.0 | Base AST visitor implementation | Extended by `src/helpers/walk.ts` |

The `acorn-walk` library provides the foundation for AST traversal. Synchrony extends this with custom visitor logic in the `walk` utility function, adding:
- Generic state management
- Ancestor tracking
- Type-safe node filtering
- Error handling and recovery

All transformers rely on this traversal mechanism to locate and modify nodes in the AST.

Sources: [package.json:46](), [pnpm-lock.yaml:140-143]()

### Code Generation: escodegen

| Dependency | Version | Purpose | Location |
|------------|---------|---------|----------|
| `@javascript-obfuscator/escodegen` | 2.3.0 | AST-to-code generator (production) | Runtime code generation |
| `escodegen` | 2.0.0 | Original escodegen (development) | Type definitions and testing |

Synchrony uses a forked version of escodegen (`@javascript-obfuscator/escodegen`) as the production dependency. This fork maintains compatibility with the obfuscation patterns commonly seen in javascript-obfuscator output. The original `escodegen` is retained as a dev dependency for type definitions.

The code generator converts the transformed AST back into JavaScript source code with configurable formatting options.

Sources: [package.json:43](), [package.json:36](), [pnpm-lock.yaml:70-79](), [pnpm-lock.yaml:526-537]()

### Scope Analysis: eslint-scope

| Dependency | Version | Purpose | Usage Context |
|------------|---------|---------|---------------|
| `eslint-scope` | 7.1.1 | Variable scope and binding analysis | Context initialization and transformer operations |

The `eslint-scope` library analyzes variable scopes and bindings in the AST. It creates a `ScopeManager` object that tracks:
- Variable declarations and their scopes
- Variable references and their resolved bindings
- Scope hierarchy (global, function, block scopes)

This information is critical for transformers that perform constant propagation, dead code elimination, and variable renaming. The `ScopeManager` is stored in the `Context` object and accessed by multiple transformers.

**Key scope types tracked:**
- `global`: Global scope
- `function`: Function scopes
- `block`: Block scopes (let/const)
- `module`: ES6 module scope

Sources: [package.json:47](), [pnpm-lock.yaml:547-553]()

---

## Dependency Relationships

```mermaid
graph TB
    subgraph "Parser Layer"
        acorn["acorn"]
        acornLoose["acorn-loose"]
    end
    
    subgraph "Traversal Layer"
        acornWalk["acorn-walk"]
        walkHelper["walk helper<br/>src/helpers/walk.ts"]
    end
    
    subgraph "Analysis Layer"
        eslintScope["eslint-scope"]
        scopeManager["ScopeManager<br/>in Context"]
    end
    
    subgraph "Generation Layer"
        escodegen["@javascript-obfuscator/escodegen"]
    end
    
    subgraph "Transformer Layer"
        transformers["All Transformers<br/>src/transformers/*"]
    end
    
    acorn -.->|"provides parser"| acornLoose
    acorn -->|"creates AST"| acornWalk
    acornLoose -->|"creates AST"| acornWalk
    
    acornWalk -->|"extends"| walkHelper
    
    walkHelper -->|"used by"| transformers
    eslintScope -->|"creates"| scopeManager
    scopeManager -->|"used by"| transformers
    
    transformers -->|"modifies AST for"| escodegen
```

**Dependency Layer Architecture**

Sources: [package.json:42-50]()

---

## CLI Framework

| Dependency | Version | Purpose | Entry Point |
|------------|---------|---------|-------------|
| `yargs` | 17.3.1 | Command-line argument parsing | `src/cli.js` |

The `yargs` library provides the command-line interface for the `synchrony` command. It handles:
- Argument parsing and validation
- Help text generation
- Option type coercion
- Interactive prompts

**Key CLI options parsed by yargs:**
- Input/output file paths
- `--ecma`: ECMAScript version
- `--loose`: Enable loose parsing
- `--rename`: Enable variable renaming
- `--module`: Force module source type

Sources: [package.json:49](), [pnpm-lock.yaml:1161-1172]()

---

## Utility Dependencies

| Dependency | Version | Purpose | Used By |
|------------|---------|---------|---------|
| `mersenne-twister` | 1.1.0 | Deterministic random number generation | `Rename` transformer |

The Mersenne Twister PRNG (Pseudorandom Number Generator) provides deterministic randomness for the Rename transformer. It is seeded with a hash of the input source code, ensuring that:
- The same input always produces the same renamed output
- Different inputs produce different but consistent renamings
- Generated variable names appear random but are reproducible

This is critical for debugging and testing, as it allows renamed code to be regenerated consistently.

Sources: [package.json:48](), [pnpm-lock.yaml:864-866]()

---

## Build and Development Dependencies

### Build Tools

| Dependency | Version | Purpose | Configuration |
|------------|---------|---------|---------------|
| `esbuild` | 0.14.21 | Fast JavaScript bundler | `scripts/build.js` |
| `typescript` | 4.5.5 | TypeScript compiler | `tsconfig.json` |
| `rimraf` | 3.0.2 | Cross-platform file deletion | `package.json:12` |

**esbuild** bundles the TypeScript source into a single `dist/index.js` file with the following configuration:
- Entry point: `src/index.ts`
- Target: `node12`
- Format: CommonJS
- Minification: Disabled (for readability)
- Source maps: Optional (development mode)

**typescript** generates type declaration files (`.d.ts`) for TypeScript consumers:
- Compiler options defined in `tsconfig.json`
- Only emits declarations (JavaScript is built by esbuild)
- Preserves type information for API consumers

**rimraf** provides cross-platform directory deletion for the `clean` script.

Sources: [package.json:35](), [package.json:40](), [package.json:38](), [pnpm-lock.yaml:494-519](), [pnpm-lock.yaml:1073-1077](), [pnpm-lock.yaml:963-968]()

### Build Process Dependency Chain

```mermaid
graph LR
    Source["src/**/*.ts"] --> TSC["typescript<br/>tsc --emitDeclarationOnly"]
    Source --> ESBuild["esbuild<br/>Bundle & Transpile"]
    
    TSC --> Types["dist/**/*.d.ts"]
    ESBuild --> Bundle["dist/index.js"]
    
    Clean["rimraf dist/"] -.->|"clears before"| TSC
    Clean -.->|"clears before"| ESBuild
    
    Bundle --> Package["NPM Package"]
    Types --> Package
```

**Build Tool Flow**

Sources: [package.json:10-13]()

### Documentation Tools

| Dependency | Version | Purpose | Output |
|------------|---------|---------|--------|
| `typedoc` | 0.22.11 | API documentation generator | `docs/` directory |
| `escodegen` | 2.0.0 | Provides type definitions | Used by typedoc |

**typedoc** generates HTML documentation from TypeScript source code comments and type annotations. It is configured via `typedoc.json` and produces comprehensive API documentation for library consumers.

Sources: [package.json:39](), [package.json:36](), [pnpm-lock.yaml:1058-1071]()

### Testing Dependencies

| Dependency | Version | Purpose | Environment |
|------------|---------|---------|-------------|
| `javascript-obfuscator` | 4.0.0 | Generate test cases | Development only |

The `javascript-obfuscator` package is used in development to generate obfuscated test cases for validating deobfuscation logic. It ensures that synchrony can handle the latest obfuscation patterns from the target obfuscator.

Sources: [package.json:37](), [pnpm-lock.yaml:795-824]()

---

## Type Definition Dependencies

All `@types/*` packages provide TypeScript type definitions for JavaScript libraries:

| Package | Version | Provides Types For |
|---------|---------|-------------------|
| `@types/escodegen` | 0.0.7 | escodegen |
| `@types/eslint-scope` | 3.7.4 | eslint-scope |
| `@types/estree` | 0.0.51 | ESTree AST node types |
| `@types/mersenne-twister` | 1.1.2 | mersenne-twister |
| `@types/node` | 17.0.17 | Node.js APIs |
| `@types/yargs` | 17.0.8 | yargs |

These packages enable TypeScript type checking and IntelliSense for dependencies that don't include their own type definitions. The `@types/estree` package is particularly important as it defines the AST node interfaces used throughout the codebase.

Sources: [package.json:29-34]()

---

## Dependency Version Management

### Lock File

The project uses `pnpm-lock.yaml` (lockfile version 6.0) to ensure deterministic dependency resolution. This lock file:
- Pins exact versions of all transitive dependencies
- Ensures consistent installs across environments
- Documents the complete dependency tree
- Enables reproducible builds

**Lock file configuration:**
```yaml
autoInstallPeers: true
excludeLinksFromLockfile: false
```

Sources: [pnpm-lock.yaml:1-5]()

### Version Constraints Summary

```mermaid
graph TB
    subgraph "Exact Versions Production"
        acornVer["acorn: 8.7.0"]
        escodegenVer["@javascript-obfuscator/escodegen: 2.3.0"]
        yargsVer["yargs: 17.3.1"]
    end
    
    subgraph "Exact Versions Development"
        esbuildVer["esbuild: 0.14.21"]
        tsVer["typescript: 4.5.5"]
        obfuscatorVer["javascript-obfuscator: 4.0.0"]
    end
    
    subgraph "Version Ranges"
        note1["All production dependencies<br/>use exact versions"]
        note2["All dev dependencies<br/>use exact versions"]
    end
```

**Dependency Version Strategy**

All dependencies use exact version numbers without ranges (`^` or `~`), ensuring complete reproducibility and preventing unexpected breaking changes from minor or patch updates.

Sources: [package.json:42-50](), [package.json:28-41]()

---

## Dependency Size and Impact

The production dependency footprint is deliberately minimal to keep the package lightweight:

| Category | Package Count | Purpose |
|----------|---------------|---------|
| AST Processing | 5 | Core deobfuscation functionality |
| CLI Framework | 1 | User interface |
| Utilities | 1 | Deterministic randomness |
| **Total Production** | **7** | Runtime bundle |
| Development Tools | 12 | Build, test, documentation |

The focused dependency set minimizes security surface area, reduces bundle size, and simplifies maintenance.

Sources: [package.json:42-50](), [package.json:28-41]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hm.png](.github/hm.png)
- [README.md](README.md)
- [src/deobfuscator.ts](src/deobfuscator.ts)

</details>



This page provides guidance for diagnosing and resolving issues encountered when using synchrony. It covers common failure modes, diagnostic techniques, and best practices for reporting bugs. For detailed information about specific error types and how to interpret them, see [Error Messages](#7.1). For known compatibility limitations with different obfuscators, see [Compatibility Issues](#7.2).

## Understanding Where Failures Occur

The deobfuscation process flows through several distinct stages, each with different potential failure points. Understanding this flow helps identify where problems originate.

**Deobfuscation Stages and Failure Points**

```mermaid
flowchart TD
    Input["Input Source Code"]
    
    Parse["Parse Stage<br/>(acorn/acorn-loose)"]
    ParseError["Parse Failure"]
    
    Transform["Transform Stage<br/>(Transformer pipeline)"]
    TransformError["Transformer Error"]
    
    Generate["Generate Stage<br/>(escodegen)"]
    GenerateError["Generation Failure"]
    
    Output["Output Code"]
    
    Input --> Parse
    Parse -->|Success| Transform
    Parse -->|Failure| ParseError
    
    Transform -->|Success| Generate
    Transform -->|Failure| TransformError
    
    Generate -->|Success| Output
    Generate -->|Failure| GenerateError
    
    ParseError --> Diagnostic1["Check: Syntax validity<br/>Try: loose mode"]
    TransformError --> Diagnostic2["Check: Transformer logs<br/>Try: Custom transformers"]
    GenerateError --> Diagnostic3["Check: AST validity<br/>Report: Bug"]
```

Sources: [src/deobfuscator.ts:110-126](), [src/deobfuscator.ts:195-211]()

## Common Issues and Symptoms

The following table categorizes common problems by their observable symptoms:

| Symptom | Likely Stage | Common Causes | First Steps |
|---------|--------------|---------------|-------------|
| Syntax error on parse | Parse | Malformed input, wrong `ecmaVersion`, invalid JavaScript | Enable `loose: true`, adjust `ecmaVersion` |
| Process hangs indefinitely | Transform | Infinite loop in transformer, circular reference | Check logs for last transformer, interrupt and report |
| "Caught an error while attempting to run AST visitor" | Transform | Unexpected AST structure, transformer bug | Capture full output, identify transformer name |
| Output code is invalid JavaScript | Generate | Corrupted AST from transformer | Test with fewer transformers |
| Output still obfuscated | Transform | Unsupported obfuscation pattern | Check transformer logs, see [Compatibility Issues](#7.2) |
| Memory exhaustion (OOM) | Transform | Extremely large AST, unbounded recursion | Reduce input size, check for pathological patterns |

Sources: [src/deobfuscator.ts](), [README.md:36-52]()

## Diagnostic Workflow

When encountering issues, follow this systematic diagnostic approach:

**Step-by-Step Troubleshooting Process**

```mermaid
flowchart TD
    Start["Issue Encountered"]
    
    Stage1["Identify Failure Stage"]
    
    ParseCheck{"Parse stage?"}
    TransformCheck{"Transform stage?"}
    GenerateCheck{"Generate stage?"}
    
    ParseDiag["Parse Diagnostics:<br/>1. Try loose: true<br/>2. Try different ecmaVersion<br/>3. Try sourceType options<br/>4. Validate input syntax"]
    
    TransformDiag["Transform Diagnostics:<br/>1. Note last transformer from logs<br/>2. Capture error details<br/>3. Try with customTransformers<br/>4. Test with minimal transformers"]
    
    GenerateDiag["Generate Diagnostics:<br/>1. Check AST structure<br/>2. Report as bug"]
    
    TryFix["Apply Recommended Fix"]
    
    Works{"Issue resolved?"}
    
    Report["Report Issue:<br/>1. Full terminal output<br/>2. Obfuscated file<br/>3. Configuration used<br/>4. Minimal reproduction if possible"]
    
    Done["Done"]
    
    Start --> Stage1
    Stage1 --> ParseCheck
    
    ParseCheck -->|Yes| ParseDiag
    ParseCheck -->|No| TransformCheck
    
    TransformCheck -->|Yes| TransformDiag
    TransformCheck -->|No| GenerateCheck
    
    GenerateCheck -->|Yes| GenerateDiag
    
    ParseDiag --> TryFix
    TransformDiag --> TryFix
    GenerateDiag --> Report
    
    TryFix --> Works
    Works -->|Yes| Done
    Works -->|No| Report
```

Sources: [README.md:36-52]()

## Configuration-Based Troubleshooting

Many issues can be resolved by adjusting `DeobfuscateOptions`. The following options are available:

### Parse-Related Options

| Option | Type | Default | Purpose | When to Adjust |
|--------|------|---------|---------|----------------|
| `ecmaVersion` | `3\|5\|6-13\|2015-2022\|'latest'` | `'latest'` | ECMA version for acorn parser | Input uses older JavaScript features |
| `sourceType` | `'both'\|'module'\|'script'` | `'both'` | Parse as module or script | Known module/script type, or parsing fails with 'both' |
| `loose` | `boolean` | `false` | Use acorn-loose for fault-tolerant parsing | Input has syntax errors but should be processed anyway |

**Parse Option Selection Flow**

```mermaid
flowchart LR
    ParseError["Parse Error"]
    
    CheckLoose{"Input has<br/>syntax errors?"}
    CheckModule{"Input is<br/>ES module?"}
    CheckVersion{"Uses modern<br/>JS features?"}
    
    EnableLoose["Set loose: true<br/>Uses acorn-loose"]
    SetModule["Set sourceType: 'module'<br/>or 'script'"]
    SetVersion["Set ecmaVersion<br/>to specific version"]
    
    ParseError --> CheckLoose
    CheckLoose -->|Yes| EnableLoose
    CheckLoose -->|No| CheckModule
    
    CheckModule -->|Known| SetModule
    CheckModule -->|Unknown| CheckVersion
    
    CheckVersion -->|Yes/Unknown| SetVersion
```

Sources: [src/deobfuscator.ts:35-72](), [src/deobfuscator.ts:101-108](), [src/deobfuscator.ts:110-126]()

### Transform-Related Options

| Option | Type | Default | Purpose | When to Adjust |
|--------|------|---------|---------|----------------|
| `customTransformers` | `TransformerArray` | `[]` (uses defaults) | Override transformer pipeline | Need to skip problematic transformers or test specific combinations |
| `rename` | `boolean` | `false` | Enable identifier renaming | Want readable names but may expose issues in `Rename` transformer |

**Example: Using Custom Transformers to Isolate Issues**

To test if a specific transformer is causing problems, you can create a minimal pipeline:

```typescript
// Test only string decoding
const result = await deobfuscator.deobfuscateSource(input, {
  customTransformers: [
    ['StringDecoder', {}]
  ]
});

// Test without control flow
const result = await deobfuscator.deobfuscateSource(input, {
  customTransformers: [
    ['Simplify', {}],
    ['StringDecoder', {}],
    ['Simplify', {}],
    ['DeadCode', {}]
  ]
});
```

The default transformer pipeline is defined at [src/deobfuscator.ts:134-156]() and can be used as a reference for creating custom pipelines.

Sources: [src/deobfuscator.ts:53-54](), [src/deobfuscator.ts:57-59](), [src/deobfuscator.ts:134-156]()

## Logging and Diagnostic Output

The deobfuscator produces console output indicating transformer progress:

```
Running Simplify transformer
Running MemberExpressionCleaner transformer
Running LiteralMap transformer
Running DeadCode transformer
Running Demangle transformer
Running StringDecoder transformer
...
```

**Interpreting Transformer Logs**

```mermaid
flowchart TD
    Start["Start Deobfuscation"]
    
    T1["Log: 'Running Simplify transformer'"]
    T2["Log: 'Running StringDecoder transformer'"]
    T3["Log: 'Running ControlFlow transformer'"]
    Error["Error occurs"]
    
    LastLog["Last logged transformer<br/>is likely the source"]
    
    Start --> T1
    T1 --> T2
    T2 --> T3
    T3 --> Error
    
    Error --> LastLog
```

If an error occurs after "Running ControlFlow transformer" but before the next transformer logs, the issue is likely in the `ControlFlow` transformer. This information is critical for bug reports.

The logging occurs in the transformer execution loop at [src/deobfuscator.ts:166-169]() and [src/deobfuscator.ts:186-189]().

Sources: [src/deobfuscator.ts:166-169](), [src/deobfuscator.ts:186-189]()

## Error Message Patterns

### Transformer AST Visitor Errors

The most common error pattern is the AST visitor error described in the README:

```
Caught an error while attempting to run AST visitor!
node = Node {...}
err = ...
```

This error indicates that a transformer encountered an unexpected AST node structure or a programming error in the transformer itself. The error is typically caught during AST traversal operations using the `walk` utility.

**What to Capture:**
- Complete terminal output (not screenshots or partial output)
- The obfuscated input file
- Configuration options used (if any)
- If possible, a minimal reproduction case

Sources: [README.md:36-52]()

## Reporting Issues Effectively

When reporting issues on the GitHub repository, include the following information:

### Required Information

1. **Complete Terminal Output**
   - Full console output from start to error
   - Do not provide screenshots
   - Do not provide partial output
   - Redirect to file if necessary: `synchrony deobfuscate file.js > output.txt 2>&1`

2. **Input File**
   - The complete obfuscated JavaScript file
   - If file is large, attempt to create a minimal reproduction

3. **Configuration**
   - Command-line flags used
   - Programmatic options if using API
   - Any custom transformers specified

4. **Context**
   - Version of synchrony: `synchrony --version`
   - Node.js version: `node --version`
   - Operating system

### Optional But Helpful

1. **Minimal Reproduction**
   - Smallest possible input file that reproduces the issue
   - javascript-obfuscator configuration if known
   - Steps to reproduce if the issue is intermittent

2. **Expected Behavior**
   - What you expected to happen
   - What actually happened

Sources: [README.md:36-52]()

## Version Compatibility Notes

```mermaid
flowchart LR
    OldObfuscator["Old javascript-obfuscator<br/>versions"]
    
    CurrentSync["Current synchrony<br/>version"]
    
    OldSync["Older synchrony<br/>versions"]
    
    AltDeobf["Alternative<br/>deobfuscators"]
    
    NotSupported["Likely not supported<br/>DO NOT open issue"]
    
    OldObfuscator --> CurrentSync
    CurrentSync --> NotSupported
    
    NotSupported -.->|Try| OldSync
    NotSupported -.->|Or try| AltDeobf
```

Synchrony is designed to work with recent versions of javascript-obfuscator. Artifacts from old versions may not deobfuscate correctly. According to the README, users should **not** open issues for old obfuscator versions and should instead try:
- Previous versions of synchrony
- Alternative deobfuscators

Sources: [README.md:9-13]()

## Common Resolution Strategies

### Issue: Parse Errors

**Symptoms:** Error during initial parsing, before any transformer runs.

**Resolution Steps:**
1. Enable loose parsing: `loose: true`
2. Try explicit sourceType: `sourceType: 'script'` or `'module'`
3. Adjust ecmaVersion if input uses specific language features
4. Validate that input is actually JavaScript (not TypeScript, JSX, etc.)

### Issue: Transformer Hangs

**Symptoms:** Process runs indefinitely without completing, no error message.

**Resolution Steps:**
1. Note which transformer was last logged
2. Interrupt the process (Ctrl+C)
3. Create custom transformer list excluding the problematic transformer
4. Report the issue with the problematic transformer name

### Issue: Output Still Obfuscated

**Symptoms:** Process completes without errors but output remains obfuscated.

**Resolution Steps:**
1. Check if the obfuscation pattern is supported (see [Compatibility Issues](#7.2))
2. Review transformer logs to see which transformers ran
3. Try different transformer combinations
4. The obfuscation may be from an unsupported obfuscator or version

### Issue: Invalid Output

**Symptoms:** Output is syntactically invalid JavaScript.

**Resolution Steps:**
1. This indicates a bug in a transformer or the code generator
2. Test with reduced transformer set to isolate the problematic transformer
3. Report as a bug with full diagnostic information

## Quick Reference: CLI Troubleshooting Commands

```bash
# Test with loose parsing
synchrony deobfuscate input.js --loose

# Test with specific ECMA version
synchrony deobfuscate input.js --ecma-version 2020

# Capture full diagnostic output
synchrony deobfuscate input.js > output.txt 2>&1

# Check version
synchrony --version
```

Note: Exact CLI flag names may vary; consult [CLI Usage](#2.2) for complete documentation.

Sources: [README.md:19-34]()

---

For detailed information about specific error types and their meanings, see [Error Messages](#7.1). For known limitations and compatibility information with different obfuscator versions, see [Compatibility Issues](#7.2).

---

# Page: Error Messages

# Error Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hm.png](.github/hm.png)
- [README.md](README.md)
- [src/deobfuscator.ts](src/deobfuscator.ts)

</details>



This page documents the error messages that can occur during deobfuscation, their meanings, and how to respond to them. Understanding these errors helps users diagnose issues with obfuscated input files and report problems effectively.

For information about compatibility issues with different obfuscator versions, see [Compatibility Issues](#7.2). For development debugging guidance, see [Debugging and Development Setup](#6.3).

## Purpose and Scope

This document covers:
- Parsing errors from acorn/acorn-loose
- Transformer execution errors
- AST visitor failures
- Error message format and interpretation
- Issue reporting guidelines

## Error Types

The deobfuscator can encounter three primary categories of errors during execution:

| Error Category | Source Component | When It Occurs | Recoverable |
|---------------|------------------|----------------|-------------|
| **Parsing Errors** | `acorn` or `acorn-loose` | During initial AST parsing | Sometimes (with loose mode) |
| **Transformer Errors** | Individual `Transformer` classes | During transformer execution | No |
| **AST Visitor Errors** | `walk` utility | During AST traversal | No |

### Error Flow in Deobfuscation Pipeline

```mermaid
flowchart TD
    Input["Input Source Code"] --> Parse["parse()"]
    
    Parse --> ParseError{"Parsing\nSuccessful?"}
    ParseError -->|"No (strict mode)"| TryLoose["Try acorn-loose"]
    ParseError -->|"Yes"| CreateContext["Create Context"]
    
    TryLoose --> LooseSuccess{"Loose Parse\nSuccessful?"}
    LooseSuccess -->|"No"| FatalParse["Fatal Parsing Error\nProcess Terminates"]
    LooseSuccess -->|"Yes"| CreateContext
    
    CreateContext --> TransformerLoop["For each transformer\nin pipeline"]
    
    TransformerLoop --> RunTransform["transformer.transform(context)"]
    
    RunTransform --> TransformError{"Transform\nSuccessful?"}
    TransformError -->|"No"| CatchError["Catch Error\nLog Details"]
    TransformError -->|"Yes"| NextTransform{"More\nTransformers?"}
    
    CatchError --> DisplayError["Display Error Message:\n- Transformer name\n- Node details\n- Stack trace"]
    DisplayError --> Terminate["Process Terminates"]
    
    NextTransform -->|"Yes"| TransformerLoop
    NextTransform -->|"No"| Generate["Generate Output Code"]
    
    Generate --> Success["Deobfuscation Complete"]
    
    FatalParse --> Report["User Reports Issue"]
    Terminate --> Report
```

**Sources:** [src/deobfuscator.ts:110-126](), [src/deobfuscator.ts:166-169](), [README.md:36-52]()

## Parsing Errors

Parsing errors occur when the input JavaScript code cannot be converted to an AST. These errors originate from the acorn parser.

### Strict vs Loose Parsing

The `Deobfuscator` class implements a fallback strategy:

1. **First Attempt:** Parse with standard `acorn.parse()` (unless `loose: true` option is set)
2. **Fallback:** If parsing fails, retry with `acorn-loose.parse()`

The loose parser is more tolerant of malformed JavaScript and can parse code with syntax errors, though the resulting AST may not be fully accurate.

**Configuration:**
- Set `loose: true` in `DeobfuscateOptions` to use `acorn-loose` immediately
- Set `sourceType: 'both'` (default) to try both 'module' and 'script' parsing modes

### Common Parsing Error Scenarios

| Scenario | Error Indication | Solution |
|----------|------------------|----------|
| Invalid ECMAScript syntax | `SyntaxError: Unexpected token` | Enable loose parsing |
| Wrong sourceType | `'import' and 'export' may appear only with 'sourceType: module'` | Use `sourceType: 'both'` |
| Unsupported ECMAScript version | Features not recognized by parser | Set appropriate `ecmaVersion` |
| Corrupted obfuscation | Syntax errors throughout | File may be partially corrupted |

```mermaid
flowchart LR
    Input["source: string"] --> ParseAttempt["acorn.parse()"]
    
    ParseAttempt --> ModuleMode{"Try as\nmodule"}
    ModuleMode -->|"Fail"| ScriptMode["Try as\nscript"]
    ModuleMode -->|"Success"| AST["Return AST\nsourceType='module'"]
    
    ScriptMode -->|"Success"| AST2["Return AST\nsourceType='script'"]
    ScriptMode -->|"Fail"| Throw["Throw\nSyntaxError"]
    
    Throw --> UserSees["User Sees:\nParsing Error"]
```

**Sources:** [src/deobfuscator.ts:110-126](), [src/deobfuscator.ts:35-72]()

## Transformer Errors

Transformer errors occur during the execution of individual transformers in the pipeline. These are the most common errors users encounter.

### Error Message Format

When a transformer encounters an error during AST traversal, the error output follows this format:

```
Caught an error while attempting to run AST visitor!
node = Node { type: '...', ... }
err = Error: ...
    at ...
    at ...
```

This error format includes:
- **Header:** "Caught an error while attempting to run AST visitor!"
- **Node details:** The AST node being processed when the error occurred
- **Error object:** The exception that was thrown, including stack trace

### Transformer Execution Flow

```mermaid
sequenceDiagram
    participant Deobfuscator
    participant Context
    participant Transformer
    participant walk
    participant Visitor
    
    Deobfuscator->>Deobfuscator: console.log("Running", transformer.name)
    Deobfuscator->>Transformer: transform(context)
    activate Transformer
    
    Transformer->>walk: walk(ast, visitor, state)
    activate walk
    
    loop For each AST node
        walk->>Visitor: visitor[node.type](node, state)
        activate Visitor
        
        alt Visitor executes successfully
            Visitor-->>walk: Continue
        else Visitor throws error
            Visitor--xVisitor: throw Error
            walk->>walk: Catch error
            walk->>walk: console.error("Caught an error...")
            walk->>walk: console.error("node =", node)
            walk->>walk: console.error("err =", error)
            walk--xTransformer: Re-throw error
        end
        deactivate Visitor
    end
    
    deactivate walk
    
    alt Transform completes
        Transformer-->>Deobfuscator: Success
    else Transform fails
        Transformer--xDeobfuscator: Error propagates
        Deobfuscator->>Deobfuscator: Process terminates
    end
    deactivate Transformer
```

**Sources:** [src/deobfuscator.ts:166-169](), [README.md:38-44]()

### Which Transformer Failed

To identify which transformer caused the error, look at the console output immediately before the error message. The last line showing `"Running [TransformerName] transformer"` indicates the failing transformer.

Example output sequence:
```
Running Simplify transformer
Running MemberExpressionCleaner transformer
Running LiteralMap transformer
Running DeadCode transformer
Running Demangle transformer
Running StringDecoder transformer
Caught an error while attempting to run AST visitor!
node = Node {...}
err = ...
```

In this example, the `StringDecoder` transformer failed.

### Common Transformer Error Causes

| Transformer | Common Failure Reason | Node Type Often Involved |
|------------|----------------------|--------------------------|
| `StringDecoder` | Cannot resolve string array reference | `CallExpression` |
| `ControlFlow` | Invalid control flow structure | `SwitchStatement`, `WhileStatement` |
| `Simplify` | Cannot evaluate expression | `BinaryExpression`, `UnaryExpression` |
| `LiteralMap` | Scope resolution failure | `MemberExpression`, `Identifier` |
| `Rename` | Scope manager inconsistency | `Identifier` |

**Sources:** [src/deobfuscator.ts:134-156]()

## Reporting Issues

When reporting transformer errors, include the following information to enable effective debugging:

### Required Information

1. **Complete terminal output** (not screenshots or partial output)
2. **The obfuscated input file** that caused the error
3. **Configuration used** (if any custom options were provided)
4. **Synchrony version** (from `npm list deobfuscator` or `synchrony --version`)

### Capturing Complete Output

**Command Line:**
```bash
# Redirect all output to file
synchrony deobfuscate obfuscated.js > output.log 2>&1

# Or use tee to see and save output
synchrony deobfuscate obfuscated.js 2>&1 | tee output.log
```

**Programmatic API:**
```javascript
// Error will be thrown and can be caught
try {
  await deobfuscator.deobfuscateSource(source, options)
} catch (error) {
  console.error('Full error:', error)
  console.error('Stack:', error.stack)
}
```

### Issue Reporting Workflow

```mermaid
flowchart TD
    Error["Encounter Error"] --> CaptureOutput["Capture Complete\nTerminal Output"]
    
    CaptureOutput --> SaveFile["Save Obfuscated\nInput File"]
    
    SaveFile --> CheckReproducible{"Can reproduce\nwith smaller file?"}
    
    CheckReproducible -->|"Yes"| MinimalRepro["Create Minimal\nReproducible Example"]
    CheckReproducible -->|"No"| PrepareIssue["Prepare Issue"]
    
    MinimalRepro --> FindConfig{"Know obfuscator\nconfig used?"}
    FindConfig -->|"Yes"| IncludeConfig["Include Config"]
    FindConfig -->|"No"| PrepareIssue
    
    IncludeConfig --> PrepareIssue
    
    PrepareIssue --> CreateIssue["Create GitHub Issue\nwith:\n- Complete output\n- Input file\n- Config (if known)\n- Version info"]
    
    CreateIssue --> AvoidCommon{"Avoid Common\nMistakes?"}
    
    AvoidCommon --> NoScreenshots["✓ No screenshots"]
    NoScreenshots --> NoPartialOutput["✓ Complete output"]
    NoPartialOutput --> IncludeFile["✓ Include input file"]
    IncludeFile --> Submit["Submit Issue"]
```

**Sources:** [README.md:36-52]()

### What NOT to Include

⚠️ **Do not include:**
- Screenshots of terminal output (copy text instead)
- Partial or truncated output
- Just the error message without the full context
- Just "it doesn't work" without details

### Minimal Reproducible Examples

If possible, create a minimal reproducible example:

1. Start with the full obfuscated file that causes the error
2. Progressively remove code sections until the error disappears
3. Use the smallest file that still reproduces the error
4. If you have access to javascript-obfuscator, provide the configuration used

This significantly helps maintainers debug the issue.

**Sources:** [README.md:48-52]()

## Error Prevention

### Pre-Flight Checks

Before running deobfuscation, validate the input:

| Check | How to Verify | Recommendation |
|-------|--------------|----------------|
| **File is JavaScript** | Check file extension matches `/\.m?js$/` | Use `.js` or `.mjs` files |
| **File is not empty** | Check file size > 0 | Non-empty files only |
| **File is text** | Open in text editor | Should be readable JavaScript |
| **No obvious corruption** | Check for binary data | Should be valid text |

### Version Compatibility

```mermaid
graph LR
    ObfuscatorVersion["javascript-obfuscator\nVersion Used"] --> Recent{"Recent\nVersion?"}
    
    Recent -->|"Yes (v4+)"| HighSuccess["High Success Rate\nwith Synchrony"]
    Recent -->|"No (v2, v3)"| LowSuccess["Lower Success Rate\nTry older Synchrony"]
    Recent -->|"Unknown"| TryLatest["Try Latest Synchrony\nFirst"]
    
    LowSuccess --> CheckDocs["Check README\nUsage Note"]
    TryLatest --> Works{"Works?"}
    
    Works -->|"No"| TryOlder["Try Older Synchrony\nOr Report Issue"]
    Works -->|"Yes"| Success["Success"]
```

Per the README usage note: "Artifacts produced by old versions of javascript-obfuscator will likely not deobfuscate correctly". This is a known limitation, not a bug.

**Sources:** [README.md:9-13]()

## Debugging Tips

### Enable Loose Parsing

For malformed or partially corrupted JavaScript:

**CLI:**
```bash
synchrony deobfuscate --loose obfuscated.js
```

**API:**
```javascript
const result = await deobfuscator.deobfuscateSource(source, {
  loose: true
})
```

### Adjust ECMAScript Version

If parsing fails due to modern syntax:

**API:**
```javascript
const result = await deobfuscator.deobfuscateSource(source, {
  ecmaVersion: 2022  // or 'latest'
})
```

### Try Different Source Types

If module/script detection fails:

**API:**
```javascript
// Explicitly set source type
const result = await deobfuscator.deobfuscateSource(source, {
  sourceType: 'script'  // or 'module', default is 'both'
})
```

**Sources:** [src/deobfuscator.ts:35-72](), [src/deobfuscator.ts:95-108]()

## Error Recovery

The deobfuscator does not implement automatic error recovery. When a transformer fails:

1. **Process terminates immediately** - no partial output is generated
2. **AST remains in intermediate state** - may be partially transformed
3. **No fallback transformers** - the failed transformer must be fixed or skipped

### Custom Transformer Workaround

For advanced users, custom transformers can be used to skip problematic transformations:

**API:**
```javascript
// Skip StringDecoder if it's causing issues
const result = await deobfuscator.deobfuscateSource(source, {
  customTransformers: [
    ['Simplify', {}],
    ['MemberExpressionCleaner', {}],
    ['LiteralMap', {}],
    ['DeadCode', {}],
    // StringDecoder intentionally skipped
    ['ControlFlow', {}],
    ['Simplify', {}],
    ['DeadCode', {}],
  ]
})
```

⚠️ **Warning:** Skipping transformers may result in incomplete deobfuscation. This approach should only be used for debugging or when specific transformers are known to fail on particular input patterns.

**Sources:** [src/deobfuscator.ts:54](), [src/deobfuscator.ts:134-156]()

---

# Page: Compatibility Issues

# Compatibility Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hm.png](.github/hm.png)
- [README.md](README.md)
- [src/transformers/stringdecoder.ts](src/transformers/stringdecoder.ts)

</details>



This page documents known compatibility issues between synchrony and various versions of javascript-obfuscator, as well as limitations in handling different obfuscation patterns. For information about error messages and debugging, see [Error Messages](#7.1).

## Purpose and Scope

Synchrony is designed to deobfuscate code produced by javascript-obfuscator and obfuscator.io, but not all obfuscation patterns are supported. This document covers:

- Known incompatibilities with older javascript-obfuscator versions
- Variations in obfuscation patterns that may cause failures
- Limitations of pattern recognition in transformers
- Recommended approaches when deobfuscation fails

---

## Version-Specific Incompatibilities

### Old javascript-obfuscator Versions

**Issue**: Artifacts produced by old versions of javascript-obfuscator will likely not deobfuscate correctly.

**Reason**: Obfuscation patterns have evolved significantly across javascript-obfuscator versions. Synchrony's transformers are optimized for recent obfuscator patterns, and older patterns may use entirely different code generation strategies that are not recognized.

**Recommendation**: 
- Try previous versions of synchrony
- Use an alternative deobfuscator designed for that specific version
- **Do not open issues for old obfuscator versions** as stated in the project README

Sources: [README.md:11-11]()

---

## String Decoder Pattern Variations

The `StringDecoder` transformer is responsible for 32.81% of deobfuscation work, making it the most critical component. Its effectiveness depends on recognizing specific code patterns.

### Supported String Array Types

```mermaid
graph TB
    StringArray["String Array Storage"]
    
    ArrayType["ARRAY Type<br/>Direct variable declaration"]
    FunctionType["FUNCTION Type<br/>Function-wrapped array"]
    
    StringArray --> ArrayType
    StringArray --> FunctionType
    
    ArrayType --> ArrayPattern["Pattern:<br/>const arr = ['str1', 'str2']"]
    FunctionType --> FuncPattern["Pattern:<br/>function arr() {<br/>  const x = ['str1', 'str2']<br/>  arr = function() { return x }<br/>  return x<br/>}"]
    
    ArrayPattern --> StringsFinder["stringsFinder()"]
    FuncPattern --> StringsFinder
```

**Pattern Requirements**:

| Type | Recognition Pattern | Code Reference |
|------|---------------------|----------------|
| `ARRAY` | Variable declaration with array expression containing only string literals | [src/transformers/stringdecoder.ts:232-270]() |
| `FUNCTION` | Function declaration with 3-statement body: var declaration, assignment expression, return statement | [src/transformers/stringdecoder.ts:274-323]() |

**Failure Conditions**:
- Mixed array elements (non-string literals)
- Unexpected function body structure
- Array wrapped in non-standard patterns

Sources: [src/transformers/stringdecoder.ts:229-326]()

### Decoder Function Type Variations

```mermaid
graph TB
    DecoderFunc["Decoder Function"]
    
    Simple["SIMPLE<br/>Direct array access"]
    Base64["BASE64<br/>Base64 + custom charset"]
    RC4["RC4<br/>RC4 encryption"]
    
    DecoderFunc --> Simple
    DecoderFunc --> Base64
    DecoderFunc --> RC4
    
    Simple --> SimpleLogic["arr[index + offset]"]
    Base64 --> Base64Logic["b64_decode(charset, arr[index + offset])"]
    RC4 --> RC4Logic["rc4_decode(charset, arr[index + offset], key)"]
    
    Base64Logic --> CharsetReq["Requires 65-char charset"]
    RC4Logic --> CharsetReq
```

**Decoder Type Detection**:

The `funcFinder` method identifies decoder types by analyzing function body structure:

| Type | Detection Criteria | Charset Required | Code Location |
|------|-------------------|------------------|---------------|
| `SIMPLE` | Function returns offset calculation only | No | [src/transformers/stringdecoder.ts:445-452]() |
| `BASE64` | Function body contains single decoding function with 65-char charset | Yes | [src/transformers/stringdecoder.ts:519-531]() |
| `RC4` | Function body contains both b64 and rc4 decoding functions | Yes | [src/transformers/stringdecoder.ts:532-558]() |

**Hardcoded Schema Requirement**: 

The function finder comment at [src/transformers/stringdecoder.ts:228]() states:
> `// !! Must match to hardcoded function schema !!`

This means decoder functions must conform to specific structural patterns. Variations in:
- Number of statements in function body
- Order of variable declarations
- Assignment expression structure
- Return statement format

...will cause pattern matching to fail.

**Compatibility Risk**: If javascript-obfuscator changes its decoder function generation logic, synchrony will fail to recognize the decoder, causing all string decoding to fail.

Sources: [src/transformers/stringdecoder.ts:328-579]()

### Array Rotation (Push/Shift) Patterns

Two different push/shift detection methods exist, indicating pattern evolution:

```mermaid
graph LR
    IIFE["Push/Shift IIFE"]
    
    Method1["shiftFinder<br/>Original pattern"]
    Method2["shiftFinder2<br/>Alternative pattern"]
    
    IIFE --> Method1
    IIFE --> Method2
    
    Method1 --> Pattern1["Pattern:<br/>(function(arr, breakCond) {<br/>  for/while(...) {<br/>    try {<br/>      if (calc === breakCond) break<br/>      arr.push(arr.shift())<br/>    } catch(e) {}<br/>  }<br/>)(arrName, 0x123)"]
    
    Method2 --> Pattern2["Pattern:<br/>(function() {<br/>  const x = arrayFunc()<br/>  ...<br/>  x.push(x.shift())<br/>  if (binExp === breakCond) break<br/>})()"]
```

**Detection Differences**:

| Method | IIFE Arguments | Loop Detection | Break Condition | Code Location |
|--------|----------------|----------------|-----------------|---------------|
| `shiftFinder` | Requires 2 args: array identifier + numeric breakCond | Finds ForStatement or WhileStatement with try/catch | Variable declaration or IfStatement comparison | [src/transformers/stringdecoder.ts:675-773]() |
| `shiftFinder2` | No specific argument requirements | Uses scope analysis to find push/shift calls | IfStatement with binary expression comparison | [src/transformers/stringdecoder.ts:775-895]() |

**Why Two Methods Exist**: Different obfuscator versions generate different push/shift wrapper patterns. The presence of two methods indicates:
1. Pattern evolution in javascript-obfuscator
2. Need to support both old and new patterns
3. Potential fragility if new patterns emerge

**Failure Conditions**:
- Loop body structure differs from expected
- Break condition calculated differently
- Push/shift wrapped in unexpected IIFE structure
- Maximum iteration limit exceeded ([src/transformers/stringdecoder.ts:599-602]())

Sources: [src/transformers/stringdecoder.ts:675-895]()

### Decoder Reference Chains

```mermaid
graph TB
    MainDecoder["Main Decoder Function<br/>identifier: _0x1234"]
    
    VarRef["Variable Reference<br/>const _0xabcd = _0x1234"]
    FuncRef["Function Reference<br/>function _0xefgh(a) {<br/>  return _0x1234(a + 5)<br/>}"]
    
    MainDecoder --> VarRef
    MainDecoder --> FuncRef
    VarRef --> ChainedRef["Chained Reference<br/>const _0xijkl = _0xabcd"]
    
    VarRefFinder["varReferenceFinder()"]
    FuncRefFinder["fnReferenceFinder()"]
    
    VarRef --> VarRefFinder
    ChainedRef --> VarRefFinder
    FuncRef --> FuncRefFinder
```

**Reference Resolution**:

The decoder supports multi-level reference chains where proxy functions or variables point to other proxies before reaching the actual decoder:

- **Variable references**: Simple assignment (e.g., `const alias = decoder`)
- **Function references**: Functions that wrap decoder calls with offset modifications
- **Chained references**: References to references (resolved iteratively at [src/transformers/stringdecoder.ts:122-134]())

**Detection Requirements**:

| Reference Type | Pattern | Additional Offset Support | Detection Code |
|----------------|---------|---------------------------|----------------|
| Variable | `const id = decoderId` | Yes (0 by default) | [src/transformers/stringdecoder.ts:898-937]() |
| Function | Single-statement return of decoder call | Yes (extracted from binary expressions) | [src/transformers/stringdecoder.ts:940-1052]() |

**Compatibility Issue**: If function references have multiple statements, complex control flow, or non-standard parameter mapping, the pattern matcher will fail to recognize them.

Sources: [src/transformers/stringdecoder.ts:898-1052]()

---

## Control Flow Pattern Limitations

The `ControlFlow` transformer (16.15% importance) has specific pattern requirements that may not match all obfuscator versions.

### Control Flow Storage Node (CFSN) Structure

**Expected Pattern**: The transformer looks for objects that store functions and literals indexed by specific keys. Different obfuscator versions may:
- Use different object initialization patterns
- Vary the structure of storage objects
- Change how functions are indexed

**Failure Impact**: If the CFSN pattern is not recognized, switch statement deflattening will fail, leaving control flow obfuscation intact.

Sources: Based on transformer architecture from Diagram 3

---

## ECMAScript Version Compatibility

### Parser Configuration

synchrony uses acorn and acorn-loose for parsing:

```mermaid
graph LR
    Input["Obfuscated JavaScript"]
    
    AcornStandard["acorn parser<br/>Standard mode"]
    AcornLoose["acorn-loose parser<br/>Fault-tolerant mode"]
    
    ParseSuccess["Parse Success<br/>Generate AST"]
    ParseFail["Parse Failure"]
    
    Input --> AcornStandard
    AcornStandard -->|"Success"| ParseSuccess
    AcornStandard -->|"Failure"| AcornLoose
    AcornLoose -->|"Success"| ParseSuccess
    AcornLoose -->|"Failure"| ParseFail
```

**ECMAScript Version Issues**:

- Default `ecmaVersion` may not support newer JavaScript syntax
- Obfuscated code using modern features may fail to parse
- Loose mode can parse malformed code but may create incorrect AST nodes

**Configuration**: Users can specify `ecmaVersion` in configuration options, but version mismatches can cause:
- Parse errors before deobfuscation begins
- Incorrect AST generation in loose mode
- Type guard failures when unexpected node types appear

Sources: Based on system architecture from Diagram 5

---

## Pattern Matching Failures

### Type Guard Reliance

The codebase uses 26+ type guard functions for AST node validation:

**Critical Guards in StringDecoder**:
- `Guard.isIdentifier()`
- `Guard.isLiteral()` / `Guard.isLiteralString()` / `Guard.isLiteralNumeric()`
- `Guard.isArrayExpression()`
- `Guard.isFunctionExpression()`
- `Guard.isCallExpression()`
- `Guard.isBinaryExpression()`
- `Guard.isUnaryExpression()`

**Failure Scenario**: If obfuscator wraps patterns in unexpected node types (e.g., wrapping a literal in a sequence expression), type guards will fail and the pattern will not be recognized.

**Example from code**:
```
// At stringdecoder.ts:248-249
if (!vd.init.elements.every((e) => Guard.isLiteralString(e as any)))
  continue
```

If array elements are wrapped in any other node type, this check fails and the string array is not recognized.

Sources: [src/transformers/stringdecoder.ts:248-249]()

### Unexpected AST Structures

**Issue**: Transformers make assumptions about AST structure that may not hold for all obfuscation variants:

| Assumption | Code Location | Failure Impact |
|------------|---------------|----------------|
| Function body has exactly 3 statements | [src/transformers/stringdecoder.ts:276]() | String array not recognized |
| Variable declarations have exactly 1 declarator | [src/transformers/stringdecoder.ts:282]() | Decoder not found |
| Return statement has non-null argument | [src/transformers/stringdecoder.ts:345]() | Function skipped |
| Block body filtered length is 2 | [src/transformers/stringdecoder.ts:702]() | Push/shift not detected |

These hardcoded structural checks mean **any variation in code generation will cause silent failures** where patterns are simply skipped.

Sources: [src/transformers/stringdecoder.ts:276-702]()

---

## Handling Deobfuscation Failures

### Diagnostic Approach

```mermaid
graph TD
    Start["Deobfuscation Fails"]
    
    CheckErrors["Check for transformer errors<br/>in console output"]
    CheckPartial["Check if partially successful"]
    CheckVersion["Identify obfuscator version"]
    
    Start --> CheckErrors
    
    CheckErrors -->|"Errors present"| TransformerError["Transformer Error:<br/>Pattern recognition failed<br/>or AST visitor crashed"]
    CheckErrors -->|"No errors"| CheckPartial
    
    CheckPartial -->|"Some success"| MissingPattern["Some patterns not recognized"]
    CheckPartial -->|"No success"| CheckVersion
    
    CheckVersion --> OldVersion["Old obfuscator version"]
    CheckVersion --> NewPattern["New obfuscation pattern"]
    CheckVersion --> Unsupported["Unsupported configuration"]
    
    TransformerError --> Report["Report issue with full output"]
    MissingPattern --> ManualReview["Manual code review needed"]
    OldVersion --> TryOlder["Try older synchrony version"]
    NewPattern --> Report
    Unsupported --> Alternative["Use alternative tool"]
```

### When to Report Issues

**DO Report**:
- Transformer errors with full console output
- Reproducible failures with specific obfuscator config
- Crashes or hangs during processing

**DO NOT Report**:
- Failures with old obfuscator versions (explicitly unsupported)
- Partial deobfuscation (may be intentional pattern limitations)
- Issues without obfuscated file and full output

Sources: [README.md:36-51]()

### Alternative Approaches

**If synchrony fails**:

1. **Try different synchrony versions**: Patterns evolve, older versions may work for older obfuscator versions
2. **Manual analysis**: Use partially deobfuscated output as starting point
3. **Alternative deobfuscators**: Other tools may support different pattern sets
4. **Update obfuscator**: Generate new obfuscated output with current obfuscator version

---

## Future Compatibility Considerations

### Brittleness of Pattern Matching

The current approach has inherent limitations:

**Hardcoded Patterns**: Every transformer contains hardcoded structural expectations. When javascript-obfuscator updates, patterns break.

**No Fuzzy Matching**: Pattern recognition is binary - either exact match or failure. No tolerance for minor variations.

**Silent Failures**: Most pattern mismatches result in skipped processing with no indication to the user.

### Potential Improvements

**More Flexible Matching**:
- Configurable pattern variants
- Heuristic-based pattern detection
- Warning messages when patterns are skipped

**Version Detection**:
- Automatic obfuscator version identification
- Version-specific transformer selection
- User warnings about version compatibility

**Extensible Transformers**:
- Plugin system for custom patterns
- User-definable pattern rules
- Community-contributed pattern libraries

These improvements would require significant architectural changes but would improve compatibility across obfuscator versions.

---

## Summary Table: Common Compatibility Issues

| Issue | Symptom | Likely Cause | Resolution |
|-------|---------|--------------|------------|
| No strings decoded | Output still has `_0x1234(0x0)` patterns | String array pattern not recognized | Check array/function pattern, verify obfuscator version |
| Partial string decoding | Some strings decoded, others remain | Decoder reference chain broken | Check for unrecognized proxy functions |
| Control flow still obfuscated | Switch statements with numeric cases remain | CFSN pattern mismatch | Likely incompatible obfuscator version |
| Parse error before processing | "Unexpected token" or similar | ECMAScript version mismatch | Set correct `ecmaVersion` in config |
| Transformer error during processing | "Caught an error while attempting to run AST visitor" | Unexpected AST node structure | Report issue with full output |
| Output identical to input | No transformations applied | All patterns failed to match | Old obfuscator version or unsupported config |
| Array rotation failed | Strings partially correct but offset | Push/shift calculation error or iteration limit | Check `shiftedArrays` count in logs |

---

## Related Pages

- [Error Messages](#7.1) - Interpreting transformer errors and debugging
- [StringDecoder Transformer](#4.2) - Detailed string decoding documentation
- [ControlFlow Transformer](#4.3) - Control flow deflattening patterns
- [Configuration Options](#2.4) - Parser and transformer configuration